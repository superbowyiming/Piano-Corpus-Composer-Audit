"""Purpose A: four kinds of risky composer matches, listed in full for review (lists only, no match is changed).

Maps are the ones of the paper's final version (2026-11-20): the three r3 maps with validation/stage1_r3_review.csv applied
(stage1_r3_review.load_reviewed_map) and MAESTRO's existing map. Only usable_for_corpus = yes; non-person keys excluded.
One row per MB composer (gid); every source that matched this composer (MAESTRO included) is shown on the same row.
Classes (a composer can be in more than one):
1. in the scope of out/bias_chapter/unverified_matches_sample.md (matched by name, years cannot be checked; the scope is
   recomputed here with the same rules and must give the same counts) and the MB birth year is 1930 or later
2. any usable match whose MB artist type is neither Person nor empty
3. nationality_approx is not a European country or Subdivision and not United States, Canada, Quebec, Australia,
   New Zealand, and no key matched to this composer has method = imslp_url (empty nationality_approx is not in the class)
4. two or more keys of the same source matched to the same composer, at least one of them not method = imslp_url
Nationality: the new master out/stage3_composer_r3/composer_master.csv; composers matched only by the manually checked
table get it from stage3_composer_master_r3.build_mb_part (same rules, SELECT only).
Read only: the maps, the new master, raw/imslp_piano_solo.csv, raw/full_music_pieces.tsv,
raw/composers_manually_checked.csv and the local MusicBrainz database (read-only session, SELECT only, closed).
Writes exactly one file: out/bias_chapter/risky_matches.md (--out writes elsewhere for a test).
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg2

from bias_data_provenance import load_tsv, sha8, src_title
from bias_era_comparison import parse_birth
from bias_era_year_mismatch import link_type_id
from bias_unmatched_audit import artist_counts
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import DB_CONFIG, first_year, imslp_key_from_url, normalize
from stage1_r3_review import EXPECTED_USABLE, REVIEW_SHA, load_reviewed_map
from stage3_composer_master_r3 import build_mb_part

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
NEW_MASTER = BASE_DIR / "out" / "stage3_composer_r3" / "composer_master.csv"
NEW_MASTER_SHA = "2a690e30"
RAW_IMSLP = BASE_DIR / "raw" / "imslp_piano_solo.csv"
RAW_REPRO = BASE_DIR / "raw" / "full_music_pieces.tsv"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "risky_matches.md"

SOURCES = ("IMSLP", "MAESTRO", "repro", "manual")
LABELS = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表"}
SHORT = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "复现表", "manual": "人工核对表"}
EXPECTED_DEN = {"IMSLP": 10485, "MAESTRO": 44, "repro": 27386, "manual": 2783}
EXPECTED_USABLE_KEYS = {"IMSLP": EXPECTED_USABLE["imslp"][0], "MAESTRO": 44, "repro": EXPECTED_USABLE["giantmidi"][0],
                        "manual": EXPECTED_USABLE["manual_checked"][0]}

# class 1: the scope of bias_unverified_sample.py (307b6207), same rules; counts from its report section 1
UNVERIFIED_EXCLUDED_METHODS = {"imslp_url", "r3_review_accept"}
EXPECTED_SCOPE = {"IMSLP": {"sort_name": 266, "name": 18, "alias": 1},
                  "repro": {"sort_name": 1077, "name": 57, "imslp_url_ambiguous": 10},
                  "manual": {"sort_name": 26, "name": 1}}
BIRTH_FROM = 1930

# class 3: Europe is the UN M49 region "Europe" (countries as MB names them), plus historical European states and the
# 9 Subdivisions the stage-3 master keeps as they are (Quebec is one of them and is allowed separately).
EUROPE = {
    "Albania", "Andorra", "Austria", "Belarus", "Belgium", "Bosnia and Herzegovina", "Bulgaria", "Croatia", "Czechia",
    "Denmark", "Estonia", "Faroe Islands", "Finland", "France", "Germany", "Gibraltar", "Greece", "Guernsey", "Hungary",
    "Iceland", "Ireland", "Isle of Man", "Italy", "Jersey", "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg",
    "Malta", "Moldova", "Monaco", "Montenegro", "Netherlands", "Kingdom of the Netherlands", "North Macedonia", "Norway",
    "Poland", "Portugal", "Romania", "Russia", "San Marino", "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden",
    "Switzerland", "Ukraine", "United Kingdom", "Vatican City",
    # historical states
    "Soviet Union", "Czechoslovakia", "East Germany", "West Germany", "Yugoslavia", "Serbia and Montenegro",
    # the kept Subdivisions in Europe
    "Flanders", "England", "Scotland", "Wales", "Northern Ireland", "Wallonie", "País Vasco", "Galicia",
}
ALLOWED_OTHER = {"United States", "Canada", "Québec", "Australia", "New Zealand"}
# values in the data that M49 puts outside Europe although they are often counted as (partly) European
BORDERLINE = ["Türkiye", "Azerbaijan", "Armenia", "Georgia", "Kazakhstan", "Greenland", "Cyprus"]

KNOWN_WRONG = ["Carroll, Earl", "Moss, John", "Galilei, Galileo"]  # repro sample, checked in chat on 2026-11-20
N_TITLES, TITLE_LEN = 3, 40


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def cut(text: str) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= TITLE_LEN else text[:TITLE_LEN] + "…"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    started = datetime.now()
    checks: list[list[str]] = []

    # ---- maps
    maps = {"IMSLP": load_reviewed_map("imslp")[0], "MAESTRO": read(STAGE1 / "composer_map_maestro.csv"),
            "repro": load_reviewed_map("giantmidi")[0], "manual": load_reviewed_map("manual_checked")[0]}
    frames = {}
    for s in SOURCES:
        m = maps[s]
        f = m[m["method"] != "excluded_non_person"].copy()
        f["usable"] = f["usable_for_corpus"] == "yes"
        check(len(f) == EXPECTED_DEN[s] and int(f["usable"].sum()) == EXPECTED_USABLE_KEYS[s],
              f"{s} 的分母或 usable 不对：{len(f)}、{int(f['usable'].sum())}")
        check((f.loc[f["usable"], "mb_gid"] != "").all(), f"{s} 有 usable 的 key 没有 gid")
        frames[s] = f
    checks.append(["分母和 usable 的 key（排除非人名）", "；".join(f"{SHORT[s]} {EXPECTED_DEN[s]:,}、{EXPECTED_USABLE_KEYS[s]:,}" for s in SOURCES) + "，和预期相同"])

    # ---- source years and titles
    imslp_raw = pd.read_csv(RAW_IMSLP, dtype=str, encoding="utf-8-sig").fillna("")
    imslp_raw["fy"] = imslp_raw["Year"].map(first_year)
    yrs = imslp_raw.dropna(subset=["fy"]).groupby("Composer")["fy"]
    imf = frames["IMSLP"]
    imf["earliest"], imf["latest"] = imf["source_key"].map(yrs.min()), imf["source_key"].map(yrs.max())
    check((imf["earliest"].fillna(-1).astype(int).astype(str).replace("-1", "") == imf["src_year_first_min"]).all(), "IMSLP 最早作品年份和对照表不同")
    imf["src_years"] = [f"作品 {int(a)}-{int(b)}" if pd.notna(a) else "作品没有年份" for a, b in zip(imf["earliest"], imf["latest"])]
    imslp_raw["title"] = [src_title(u, c)[0] for u, c in zip(imslp_raw["URL"], imslp_raw["Composer"])]
    titles = {"IMSLP": imslp_raw.groupby("Composer", sort=False)["title"].agg(lambda x: list(x[:N_TITLES]))}

    repro_raw = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, encoding="utf-8")
    repro_raw["key"] = repro_raw["surname"].fillna("") + ", " + repro_raw["firstname"].fillna("")
    for col in ("birth", "death"):
        v = repro_raw.groupby("key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((v.map(len) > 1).sum()) == 0, f"复现表同一个 key 的 {col} 不止一个值")
        frames["repro"][f"src_{col}_text"] = frames["repro"]["source_key"].map(v.map(lambda x: x[0]))
    titles["repro"] = repro_raw.groupby("key", sort=False)["music"].agg(lambda x: list(x.fillna("")[:N_TITLES]))
    manual_raw = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda c: c.str.strip())
    check(list(maps["manual"]["source_key"]) == list(manual_raw["composer_name"]), "人工核对表 r3 对照表和原表不是逐行对应")
    by_name = manual_raw.set_index("composer_name")
    for col in ("birth", "death"):
        frames["manual"][f"src_{col}_text"] = frames["manual"]["source_key"].map(by_name[col])
    for s in ("repro", "manual"):
        f = frames[s]
        check(f["src_birth_text"].notna().all(), f"{s} 有 key 在原表里找不到")
        f["src_birth"] = f["src_birth_text"].map(lambda v: parse_birth(v)[0])
        f["src_years"] = f["src_birth_text"] + "-" + f["src_death_text"]
    for s in ("IMSLP", "repro"):
        u = frames[s][frames[s]["usable"]]
        check(u["source_key"].isin(titles[s].index).all(), f"{s} 有 usable 的 key 在原表里找不到作品")
    checks.append(["IMSLP 重算的最早作品年份", "和对照表 src_year_first_min 逐个相同"])

    # ---- usable matches by gid
    usable = {s: frames[s][frames[s]["usable"]] for s in SOURCES}
    by_gid: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for s in SOURCES:
        for _, r in usable[s].iterrows():
            by_gid[r["mb_gid"]][s].append(r)
    all_gids = sorted(by_gid)

    # ---- nationality: master for IMSLP, MAESTRO, repro; build_mb_part for the manual table
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, f"新总表 SHA-256 前 8 位不是 {NEW_MASTER_SHA}")
    master = read(NEW_MASTER).set_index("mb_gid")
    three = set().union(*(set(usable[s]["mb_gid"]) for s in ("IMSLP", "MAESTRO", "repro")))
    check(three == set(master.index), f"新总表的作曲家和 IMSLP、MAESTRO、复现表 usable 的 gid 不同：{len(three)}、{len(master)}")
    um = usable["manual"]
    names = {g: (l, n, so) for g, l, n, so in zip(um["mb_gid"], um["mb_name_latin"], um["mb_name"], um["mb_sort_name"])}
    man_mb, _ = build_mb_part(names, list(master.index))
    man_mb = man_mb.set_index("mb_gid")
    overlap = sorted(set(man_mb.index) & set(master.index))
    for col in ("nationality_approx", "mb_area"):
        check((man_mb.loc[overlap, col].values == master.loc[overlap, col].values).all(), f"人工核对表的作曲家 {col} 和新总表不同")
    nat = {g: master.at[g, "nationality_approx"] for g in master.index}
    area = {g: master.at[g, "mb_area"] for g in master.index}
    for g in man_mb.index:
        nat.setdefault(g, man_mb.at[g, "nationality_approx"])
        area.setdefault(g, man_mb.at[g, "mb_area"])
    check(set(nat) == set(all_gids), "有 usable 的 gid 没有国籍那一列")
    only_manual = len(set(man_mb.index) - set(master.index))
    checks.append([f"新总表（{NEW_MASTER_SHA}）", f"{len(master):,} 位，等于 IMSLP、MAESTRO、复现表 usable 的 gid；人工核对表 usable 的 {len(man_mb):,} 位里 {len(overlap):,} 位也在总表，"
                   f"nationality_approx、mb_area 和总表逐个相同；另 {only_manual} 位用 build_mb_part 取"])

    # ---- class 1: the scope of the sampling report
    scope = {}
    for s in ("IMSLP", "repro", "manual"):
        f = frames[s]
        base = f["usable"] & ~f["method"].isin(UNVERIFIED_EXCLUDED_METHODS)
        no_mb = f["mb_birth_year"] == ""
        no_src = f["earliest"].isna() if s == "IMSLP" else f["src_birth"].isna()
        scope[s] = f[base & (no_mb | no_src)]
        got = dict(Counter(scope[s]["method"]))
        check(got == EXPECTED_SCOPE[s], f"{s} 抽样报告的范围和报告第 1 节不同：{got}")
    checks.append(["抽样报告的范围（重算）", "；".join(f"{SHORT[s]} {len(v):,}" for s, v in scope.items()) + "，按 method 的人数和 unverified_matches_sample.md 第 1 节相同"])

    classes: dict[str, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))  # gid -> class -> sources
    for s, sc in scope.items():
        for _, r in sc.iterrows():
            if r["mb_birth_year"] and int(r["mb_birth_year"]) >= BIRTH_FROM:
                classes[r["mb_gid"]][1].add(s)

    # ---- MB facts for every usable gid (type, comment)
    id_of = {}
    for s in SOURCES:
        for g, a in zip(usable[s]["mb_gid"], usable[s]["mb_artist_id"]):
            check(id_of.setdefault(g, int(a)) == int(a), f"{g} 在不同对照表里的 mb_artist_id 不同")
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        composer_type = link_type_id(cur, "composer", "artist", "work")
        imslp_type = link_type_id(cur, "IMSLP", "artist", "url")
        cur.execute("SELECT a.id, a.gid::text, t.name, a.comment FROM musicbrainz.artist a LEFT JOIN musicbrainz.artist_type t ON t.id = a.type "
                    "WHERE a.id = ANY(%s)", (sorted(id_of.values()),))
        facts = {r[1]: {"id": r[0], "type": r[2], "comment": r[3] or ""} for r in cur.fetchall()}
        check(set(facts) == set(all_gids) and all(facts[g]["id"] == id_of[g] for g in all_gids), "库里的 artist id 和 gid 和对照表对不上")

        # ---- class 2, 3, 4
        for g in all_gids:
            srcs = set(by_gid[g])
            if facts[g]["type"] not in (None, "Person"):
                classes[g][2] |= srcs
            v = nat[g]
            if v and v not in EUROPE and v not in ALLOWED_OTHER and not any(r["method"] == "imslp_url" for s in srcs for r in by_gid[g][s]):
                classes[g][3] |= srcs
            for s in srcs:
                rows = by_gid[g][s]
                if len(rows) >= 2 and any(r["method"] != "imslp_url" for r in rows):
                    classes[g][4].add(s)
        listed = sorted(g for g in classes if classes[g])
        ids = sorted(id_of[g] for g in listed)
        counts = artist_counts(cur, ids, composer_type) if ids else {}
        cur.execute("SELECT la.entity0, u.url FROM musicbrainz.l_artist_url la JOIN musicbrainz.url u ON u.id = la.entity1 "
                    "JOIN musicbrainz.link l ON l.id = la.link WHERE l.link_type = %s AND la.entity0 = ANY(%s)", (imslp_type, ids))
        links = defaultdict(list)
        for a, url in cur.fetchall():
            links[a].append(url)
    finally:
        conn.close()
    checks.append(["数据库", f"只读会话、只做 SELECT，用完关闭；link_type composer（artist→work）id {composer_type}、IMSLP（artist→url）id {imslp_type}，按名字查到唯一"])

    empty_nat_no_url = sum(1 for g in all_gids if not nat[g] and not any(r["method"] == "imslp_url" for s in by_gid[g] for r in by_gid[g][s]))

    # ---- cells
    def link_keys(g: str) -> dict[str, str]:
        out = {}
        for s in SOURCES:
            for r in by_gid[g][s]:
                k = r["source_split_key"] if s == "manual" else r["source_key"]
                out.setdefault(normalize(k), SHORT[s])
        return out

    def imslp_cell(g: str) -> str:
        urls = links.get(id_of[g], [])
        if not urls:
            return "没有"
        keys = link_keys(g)
        parts = []
        for u in urls:
            t = imslp_key_from_url(u) or u
            hit = keys.get(normalize(t)) if t != u else None
            parts.append(f"{t}（{'等于 ' + hit + ' 的 key' if hit else '不等于任何来源的 key'}）")
        return "有：" + "；".join(parts)

    def source_cell(g: str, s: str) -> str:
        rows = by_gid[g][s]
        if not rows:
            return ""
        out = []
        for r in sorted(rows, key=lambda r: r["source_key"]):
            n = "" if s == "manual" else f"；n_rows {r['n_rows']}"
            y = "" if s == "MAESTRO" else f"；{r['src_years']}"
            out.append(f"{r['source_key']}（{r['method']}{y}{n}）")
        return " ‖ ".join(out)

    def title_cell(g: str, s: str) -> str:
        out = []
        for r in sorted(by_gid[g][s], key=lambda r: r["source_key"]):
            out.append("；".join(cut(t) for t in titles[s][r["source_key"]]))
        return " ‖ ".join(out)

    def class_cell(g: str) -> str:
        return "；".join(f"{c}（{'、'.join(SHORT[s] for s in SOURCES if s in classes[g][c])}）" for c in sorted(classes[g]) if classes[g][c])

    def any_row(g: str):
        for s in SOURCES:
            if by_gid[g][s]:
                return by_gid[g][s][0]

    HEADER = ["#", "属于第几类（来源）", "MB 名字", "MB comment", "MB 类型", "MB 生卒年", "MB area", "nationality_approx",
              "MB 作品数（composer）", "MB 录音数", "MB 的 IMSLP 链接", "IMSLP（key；method；作品年份；n_rows）", "MAESTRO（key；method；n_rows）",
              "复现表（key；method；生卒年；n_rows）", "人工核对表（名字；method；生卒年）", "IMSLP 作品标题（前 3 个）", "复现表作品标题（前 3 个）", "gid"]

    def table(gids: list[str]) -> str:
        rows = []
        for i, g in enumerate(gids, 1):
            r = any_row(g)
            _, comp, rec = counts[id_of[g]]
            rows.append([i, class_cell(g), r["mb_name_latin"], facts[g]["comment"], facts[g]["type"] or "（空）", f"{r['mb_birth_year']}-{r['mb_death_year']}",
                         area[g] or "（空）", nat[g] or "（空）", comp, rec, imslp_cell(g), source_cell(g, "IMSLP"), source_cell(g, "MAESTRO"),
                         source_cell(g, "repro"), source_cell(g, "manual"), title_cell(g, "IMSLP"), title_cell(g, "repro"), g])
        return md_table(HEADER, rows)

    def name_of(g: str) -> str:
        return any_row(g)["mb_name_latin"].casefold()

    in_class = {c: [g for g in listed if classes[g][c]] for c in (1, 2, 3, 4)}
    order = {
        1: sorted(in_class[1], key=lambda g: (-int(any_row(g)["mb_birth_year"]), name_of(g))),
        2: sorted(in_class[2], key=lambda g: (facts[g]["type"], name_of(g))),
        3: sorted(in_class[3], key=lambda g: (nat[g], name_of(g))),
        4: sorted(in_class[4], key=lambda g: (min(SOURCES.index(s) for s in classes[g][4]), name_of(g))),
    }
    for g in in_class[1]:
        check(len({r["mb_birth_year"] for s in SOURCES for r in by_gid[g][s]}) == 1, f"{g} 在不同对照表里的 MB 出生年不同")

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 四类有风险的作曲家配对：完整清单")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 只列不改：这份报告不改任何配对，清单给聊天里的 Claude 逐个判断，判断结果下一步再一次性加进复核修正表。"
      "背景：聊天里的 Claude 审了 out/bias_chapter/unverified_matches_sample.md，复现表 30 个样本里有 3 个配错（Carroll, Earl；Moss, John；Galilei, Galileo，已查证），"
      "MB 配到的都是 1930 年以后出生的人或乐队；IMSLP 和人工核对表的样本没发现配错。")
    w("")
    w(f"- 脚本：bias_risky_matches.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M}。复核修正表 SHA-256 前 8 位 {REVIEW_SHA}；新总表 {NEW_MASTER_SHA}。")
    w("- 对照表是论文用的最终版本：三张 r3 对照表套用复核修正表（stage1_r3_review.load_reviewed_map），MAESTRO 用现有对照表；和 nationality_comparison_r3.md、era_comparison.md 相同。"
      "只看 usable_for_corpus = yes 的配对，排除非人名。")
    w("- **单位是 MB 作曲家（gid），每位一行。** 同一位被几个来源配上，各来源的 key 写在同一行的各来源列里，格式是\"key（method；来源的年份；n_rows）\"；"
      "同一来源有几个 key 的用 ‖ 隔开。来源的年份：IMSLP 是最早到最晚的作品年份（阶段 1 的 first_year，不是生卒年）；复现表、人工核对表是原表的 birth-death 原文；MAESTRO 没有作曲家年份。"
      "人工核对表没有 n_rows。")
    w("- \"属于第几类\"列写出这位作曲家落进的每一类，括号里是触发这一类的来源。一位作曲家落进几类，就在每一类的清单里各出现一次。")
    w("- MB 名字是 mb_name_latin；MB comment 是 MB 的消歧义说明（artist.comment），没有就空；MB 类型是 artist_type，空的写（空）。"
      "nationality_approx 来自新总表；只由人工核对表配上、不在新总表里的作曲家，用 stage3_composer_master_r3.py 的 build_mb_part 按同样规则从 MB 取。")
    w("- MB 作品数是 composer 关系下的作品数，录音数是署名或关系里有这位 artist 的录音数（bias_unmatched_audit.artist_counts，和抽样报告的口径相同）。"
      "MB 的 IMSLP 链接列出链接里 Category: 后面的名字，并注明它规范化后等于哪个来源的 key（人工核对表用名字拆成的\"姓, 名\"），还是不等于任何来源的 key。")
    w(f"- 作品标题：IMSLP 和复现表各取原表里这个 key 的前 {N_TITLES} 行（按原表的顺序），每个截到 {TITLE_LEN} 个字符（截断的加 …）。IMSLP 用 URL 解码后去掉末尾\"(作曲家)\"的标题，"
      "和阶段 2 的 src_title 相同；复现表用 music 列。")
    w("")
    w("**四类的定义：**")
    w("")
    w(f"1. **第一类**：抽样报告范围里的配对（usable，method 不是 imslp_url 也不是 r3_review_accept，年份无法核对；这里用同样的规则重算，按 method 的人数必须和抽样报告第 1 节相同），"
      f"而且 MB 出生年在 {BIRTH_FROM} 年或以后。按 MB 出生年从晚到早排。MAESTRO 不在抽样报告的范围里。")
    w("2. **第二类**：所有 usable 配对里，MB 类型不是 Person 也不是空的。按 MB 类型、名字排。")
    w("3. **第三类**：nationality_approx 不是欧洲的国家或 Subdivision，也不是 United States、Canada、Québec、Australia、New Zealand，"
      "而且配到这位 MB 作曲家的 key（四个来源的 usable key）没有一个是 method = imslp_url。按 nationality_approx、名字排。")
    w(f"   - nationality_approx 为空的不算进第三类（\"不是欧洲国家\"按字面也包括空，但空的是 MB 没有 area 或 area 是 Europe，不是\"国籍奇怪\"）。"
      f"为空而且没有 imslp_url 的 key 的作曲家有 {empty_nat_no_url:,} 位，没有列出。")
    w("   - method 按字面判断：imslp_url_ambiguous 和 r3_review_accept 不是 imslp_url，所以只靠它们配上的作曲家留在第三类里。")
    w("   - \"欧洲\"用联合国 M49 的 Europe 区域，加上已不存在的欧洲国家（Soviet Union、Czechoslovakia、East Germany 等）和阶段 3 保留的欧洲 Subdivision（Flanders、England、Scotland、Wales、"
      "Northern Ireland、Wallonie、País Vasco、Galicia）。Russia 算欧洲。M49 把 " + "、".join(BORDERLINE) +
      " 放在欧洲以外，这里照此处理，所以数据里有的这几个取值会落进第三类。完整的欧洲名单见第 6 节。")
    w("4. **第四类**：同一个来源里有两个以上 key 配到同一位 MB 作曲家，而且其中至少一个不是 method = imslp_url。四个来源都查（包括 MAESTRO）。按来源、名字排。")
    w("")
    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], checks))
    w("")

    section_titles = {1: f"第一类：年份无法核对，MB 出生年在 {BIRTH_FROM} 年或以后", 2: "第二类：MB 类型不是 Person 也不是空",
                      3: "第三类：nationality_approx 在欧洲、美加澳新以外，而且没有 imslp_url", 4: "第四类：同一来源有两个以上 key 配到同一位"}
    for c in (1, 2, 3, 4):
        w(f"## {c}. {section_titles[c]}（{len(order[c]):,} 位）")
        w("")
        if c == 1:
            rows = []
            for s, sc in scope.items():
                hit = sc[sc["mb_birth_year"].map(lambda y: bool(y) and int(y) >= BIRTH_FROM)]
                rows.append([LABELS[s], f"{len(sc):,}", f"{len(hit):,}（{pct(len(hit), len(sc))}）"])
            w(md_table(["来源", "抽样报告范围内的 key", f"其中 MB 出生年 >= {BIRTH_FROM}"], rows))
            w("")
        if c == 2:
            w(md_table(["MB 类型", "位"], [[t, n] for t, n in sorted(Counter(facts[g]["type"] for g in order[2]).items(), key=lambda kv: (-kv[1], kv[0]))]))
            w("")
        if c == 3:
            w("### 3.1 落进第三类的 nationality_approx 取值")
            w("")
            w(md_table(["nationality_approx", "位"], [[v, n] for v, n in sorted(Counter(nat[g] for g in order[3]).items(), key=lambda kv: (-kv[1], kv[0]))] + [["合计", len(order[3])]]))
            w("")
            w("### 3.2 名单")
            w("")
        w(table(order[c]) if order[c] else "（没有）")
        w("")

    w("## 5. 汇总")
    w("")
    w("每类几位 MB 作曲家；按来源分的列是触发这一类的来源（第一类是抽样报告范围里那个来源的 key，第二、三类是配到这位作曲家的全部来源，第四类是有两个以上 key 的来源），"
      "一位作曲家可以同时算在几个来源里，所以各来源加起来可以大于\"位\"。")
    w("")
    rows = []
    for c in (1, 2, 3, 4):
        rows.append([f"第{'一二三四'[c - 1]}类", f"{len(order[c]):,}"] + [f"{sum(1 for g in order[c] if s in classes[g][c]):,}" for s in SOURCES])
    rows.append(["四类合计（去重）", f"{len(listed):,}"] + [f"{sum(1 for g in listed if any(s in classes[g][c] for c in classes[g])):,}" for s in SOURCES])
    w(md_table(["类", "位"] + [SHORT[s] for s in SOURCES], rows))
    w("")
    multi = Counter(len([c for c in classes[g] if classes[g][c]]) for g in listed)
    w("落进几类：" + "；".join(f"{k} 类 {v:,} 位" for k, v in sorted(multi.items())) + "。")
    w("")
    w("**抽样里查出的 3 个配错在这份清单里的位置：**")
    w("")
    rows = []
    rk = frames["repro"].set_index("source_key")
    for k in KNOWN_WRONG:
        if k not in rk.index or rk.at[k, "usable_for_corpus"] != "yes":
            rows.append([k, "", "", "现在不是 usable"])
            continue
        g = rk.at[k, "mb_gid"]
        rows.append([k, rk.at[k, "mb_name_latin"], f"{rk.at[k, 'mb_birth_year']}-{rk.at[k, 'mb_death_year']}；{facts[g]['type'] or '（空）'}", class_cell(g) or "不在任何一类"])
    w(md_table(["复现表的 key", "MB 名字", "MB 生卒年；类型", "属于第几类（来源）"], rows))
    w("")

    w("## 6. 第三类用的欧洲名单")
    w("")
    w("这些取值不算进第三类：" + "、".join(sorted(EUROPE)) + "；另外允许的是 " + "、".join(sorted(ALLOWED_OTHER)) + "。")
    w("")
    present = Counter(nat[g] for g in all_gids if nat[g])
    w("数据里出现的 nationality_approx 取值（usable 的作曲家）里，算欧洲的 " + f"{sum(1 for v in present if v in EUROPE)}" + " 个，允许的美加澳新 " +
      f"{sum(1 for v in present if v in ALLOWED_OTHER)}" + " 个，其余 " + f"{sum(1 for v in present if v not in EUROPE and v not in ALLOWED_OTHER)}" + " 个是第三类的候选取值（第三类再去掉有 imslp_url 的作曲家）。")
    w("")

    text = "\n".join(L) + "\n"
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print({c: len(order[c]) for c in order}, "listed", len(listed))


if __name__ == "__main__":
    main()
