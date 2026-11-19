"""Purpose A: list the matches whose years look wrong, and the share matched to MB by period. Lists and counts only.

No match is changed and no existing file is written; the chat Claude reviews the lists (user 2026-11-20).
Maps and denominators are the same as bias_era_comparison.py / bias_nationality_comparison_r3.py:
IMSLP, the GiantMIDI candidate list (2026 re-run) and the authors' manually checked table use their r3 maps with
validation/stage1_r3_review.csv applied (stage1_r3_review.load_reviewed_map); MAESTRO uses composer_map_maestro.csv
(only to show other sources in item 3). Unit: source key, non-person keys excluded.
Part A: (1) re-run and manual table, usable, both birth years, |difference| > 10; (2) IMSLP usable, method not imslp_url,
MB birth year present, earliest work year < MB birth + 10 or > MB death + 50; (3) other sources on the same MB composer;
(4) counts by source and method. Part B: share matched to MB by the source's own birth year (re-run, manual table) and
by the IMSLP earliest work year.
Read only: the maps, raw/full_music_pieces.tsv, raw/composers_manually_checked.csv, raw/imslp_piano_solo.csv,
out/stage3_composer_r3/composer_master.csv and the local MusicBrainz database (read-only session, SELECT only, closed).
Writes exactly one file: out/bias_chapter/era_year_mismatch.md (--out writes elsewhere for a test).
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

from bias_data_provenance import load_tsv, sha8
from bias_era_comparison import GROUPS, group, parse_birth
from bias_unmatched_audit import artist_counts
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import DB_CONFIG, first_year, imslp_key_from_url, normalize
from stage1_r3_review import REVIEW_SHA, load_reviewed_map
from stage3_composer_master_r3 import build_mb_part

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
NEW_MASTER = BASE_DIR / "out" / "stage3_composer_r3" / "composer_master.csv"
RAW_IMSLP = BASE_DIR / "raw" / "imslp_piano_solo.csv"
RAW_REPRO = BASE_DIR / "raw" / "full_music_pieces.tsv"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "era_year_mismatch.md"

NEW_MASTER_SHA = "8b82291d"
EXPECTED_FAR = {"repro": 98, "manual": 28}  # out/bias_chapter/era_comparison.md section 5
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386, "manual": 2783}
EXPECTED_USABLE = {"IMSLP": 3101, "repro": 8192, "manual": 1626}
BIRTH_GAP = 10          # item 1: |source birth - MB birth| > 10
EARLY_MARGIN = 10       # item 2: earliest work year < MB birth + 10
LATE_MARGIN = 50        # item 2: earliest work year > MB death + 50
MAX_IMSLP_LIST = 100
LABELS = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表"}
SHORT = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "复现表", "manual": "人工核对表"}
NO_SRC_BIRTH, NO_WORK_YEAR = "来源没有出生年", "作品一个年份都解析不出"


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def link_type_id(cur, name: str, t0: str, t1: str) -> int:
    cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = %s AND entity_type0 = %s AND entity_type1 = %s", (name, t0, t1))
    ids = [r[0] for r in cur.fetchall()]
    check(len(ids) == 1, f"link_type {name}（{t0}→{t1}）应唯一，查到 {ids}")
    return ids[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    started = datetime.now()

    # ---- maps (review table applied), frames without non-person keys
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, f"新总表的指纹不是 {NEW_MASTER_SHA}")
    master = read(NEW_MASTER).set_index("mb_gid")
    maps = {"IMSLP": load_reviewed_map("imslp")[0], "repro": load_reviewed_map("giantmidi")[0],
            "manual": load_reviewed_map("manual_checked")[0], "MAESTRO": read(STAGE1 / "composer_map_maestro.csv")}
    frames = {}
    for s, m in maps.items():
        f = m[m["method"] != "excluded_non_person"].copy()
        f["usable"] = f["usable_for_corpus"] == "yes"
        frames[s] = f
    for s in EXPECTED_DEN:
        check(len(frames[s]) == EXPECTED_DEN[s] and int(frames[s]["usable"].sum()) == EXPECTED_USABLE[s],
              f"{s} 的分母或 usable 和年代对比不同：{len(frames[s])}、{int(frames[s]['usable'].sum())}")

    # ---- source years
    repro_raw = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, encoding="utf-8")
    repro_raw["key"] = repro_raw["surname"].fillna("") + ", " + repro_raw["firstname"].fillna("")
    for col in ("birth", "death"):
        v = repro_raw.groupby("key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((v.map(len) > 1).sum()) == 0, f"复现表同一个 key 的 {col} 不止一个值")
        frames["repro"][f"src_{col}_text"] = frames["repro"]["source_key"].map(v.map(lambda x: x[0]))
    manual_raw = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda c: c.str.strip())
    check(list(maps["manual"]["source_key"]) == list(manual_raw["composer_name"]), "人工核对表 r3 对照表和原表不是逐行对应")
    by_name = manual_raw.set_index("composer_name")
    for col in ("birth", "death"):
        frames["manual"][f"src_{col}_text"] = frames["manual"]["source_key"].map(by_name[col])
    for s in ("repro", "manual"):
        f = frames[s]
        check(f["src_birth_text"].notna().all(), f"{s} 有 key 在原表里找不到")
        f["src_birth"] = f["src_birth_text"].map(lambda v: parse_birth(v)[0])
        check(not (f["src_birth_text"].map(lambda v: parse_birth(v)[1]) == "unparsed").any(), f"{s} 有解析不了的出生年")
        f["src_group"] = [group(int(y)) if pd.notna(y) else NO_SRC_BIRTH for y in f["src_birth"]]
    imslp_raw = pd.read_csv(RAW_IMSLP, dtype=str, encoding="utf-8-sig").fillna("")
    imslp_raw["fy"] = imslp_raw["Year"].map(first_year)
    yrs = imslp_raw.dropna(subset=["fy"]).groupby("Composer")["fy"]
    imf = frames["IMSLP"]
    imf["earliest"] = imf["source_key"].map(yrs.min())
    imf["latest"] = imf["source_key"].map(yrs.max())
    check((imf["earliest"].fillna(-1).astype(int).astype(str).replace("-1", "") == imf["src_year_first_min"]).all(), "IMSLP 最早作品年份和对照表不同")
    imf["work_group"] = [group(int(y)) if pd.notna(y) else NO_WORK_YEAR for y in imf["earliest"]]

    # ---- MB facts: nationality (table, or build_mb_part for manual composers not in it), counts, IMSLP links
    m_use = frames["manual"][frames["manual"]["usable"]]
    missing = {g: (l, n, so) for g, l, n, so in zip(m_use["mb_gid"], m_use["mb_name_latin"], m_use["mb_name"], m_use["mb_sort_name"]) if g not in master.index}
    extra = build_mb_part(missing, list(master.index))[0].set_index("mb_gid") if missing else pd.DataFrame()
    nat = {g: master.at[g, "nationality_approx"] for g in master.index}
    nat.update({g: extra.at[g, "nationality_approx"] for g in missing})
    for s in ("IMSLP", "repro", "manual"):
        u = frames[s][frames[s]["usable"]]
        check(u["mb_gid"].isin(set(nat)).all(), f"{s} 有 usable 的 gid 不在总表也没有取到国籍")

    # ---- item 1 and item 2 candidates
    rows1 = {}
    for s in ("repro", "manual"):
        f = frames[s]
        b = f[f["usable"] & (f["mb_birth_year"] != "") & f["src_birth"].notna()].copy()
        b["diff"] = (b["src_birth"].astype(int) - b["mb_birth_year"].astype(int)).abs()
        far = b[b["diff"] > BIRTH_GAP].sort_values(["diff", "source_key"], ascending=[False, True])
        check(len(far) == EXPECTED_FAR[s], f"{s} 出生年相差超过 10 年的有 {len(far)} 位，年代对比第 5 节是 {EXPECTED_FAR[s]}")
        rows1[s] = far
    u = imf[imf["usable"] & (imf["method"] != "imslp_url") & (imf["mb_birth_year"] != "") & imf["earliest"].notna()].copy()
    birth = u["mb_birth_year"].astype(int)
    death = pd.to_numeric(u["mb_death_year"].where(u["mb_death_year"] != ""), errors="raise")
    early_gap = (birth + EARLY_MARGIN) - u["earliest"]
    late_gap = u["earliest"] - (death + LATE_MARGIN)
    u["early"] = early_gap > 0
    u["late"] = late_gap.fillna(-1) > 0
    u["gap"] = early_gap.combine(late_gap.fillna(-10**6), max).astype(int)
    imslp_hits = u[u["early"] | u["late"]].sort_values(["gap", "source_key"], ascending=[False, True])
    n_imslp_scope = len(u)
    n_imslp_no_year = int((imf["usable"] & (imf["method"] != "imslp_url") & (imf["mb_birth_year"] != "") & imf["earliest"].isna()).sum())
    imslp_list = imslp_hits.head(MAX_IMSLP_LIST)

    ids = sorted({int(x) for df in (rows1["repro"], rows1["manual"], imslp_list) for x in df["mb_artist_id"]})  # ids for the DB query only
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        composer_type = link_type_id(cur, "composer", "artist", "work")
        imslp_type = link_type_id(cur, "IMSLP", "artist", "url")
        counts = artist_counts(cur, ids, composer_type) if ids else {}
        cur.execute("SELECT la.entity0, u.url FROM musicbrainz.l_artist_url la JOIN musicbrainz.url u ON u.id = la.entity1 "
                    "JOIN musicbrainz.link l ON l.id = la.link WHERE l.link_type = %s AND la.entity0 = ANY(%s)", (imslp_type, ids))
        links = defaultdict(list)
        for a, url in cur.fetchall():
            links[a].append(url)
    finally:
        conn.close()

    def imslp_cell(artist_id: int, key: str) -> str:
        urls = links.get(artist_id, [])
        if not urls:
            return "没有"
        targets = [imslp_key_from_url(u) for u in urls]
        if any(normalize(t) == normalize(key) for t in targets):
            return "有，指向这个 key"
        return "有，指向别处：" + "；".join(t or u for t, u in zip(targets, urls))

    # ---- item 3: the same MB composer in the other sources
    usable_by_gid = defaultdict(list)
    for s, f in frames.items():
        for _, r in f[f["usable"]].iterrows():
            if s == "IMSLP":
                yr = f"作品 {'' if pd.isna(r['earliest']) else int(r['earliest'])}-{'' if pd.isna(r['latest']) else int(r['latest'])}" if pd.notna(r["earliest"]) else "作品没有年份"
            elif s in ("repro", "manual"):
                yr = f"{r['src_birth_text']}-{r['src_death_text']}"
            else:
                yr = "没有年份"
            usable_by_gid[r["mb_gid"]].append((s, r["source_key"], yr))

    def others(source: str, gid: str) -> str:
        hits = [f"{SHORT[s]}：{k}（{y}）" for s, k, y in usable_by_gid[gid] if s != source]
        return "；".join(hits) if hits else "（没有）"

    def mb_years(r) -> str:
        return f"{r['mb_birth_year']}-{r['mb_death_year']}"

    # ---- part B
    cov = {}
    for s, col, none_label in (("manual", "src_group", NO_SRC_BIRTH), ("repro", "src_group", NO_SRC_BIRTH), ("IMSLP", "work_group", NO_WORK_YEAR)):
        f = frames[s]
        rows, tot, tot_u = [], 0, 0
        for g in GROUPS + [none_label]:
            sel = f[f[col] == g]
            n, nu = len(sel), int(sel["usable"].sum())
            tot, tot_u = tot + n, tot_u + nu
            rows.append([g, f"{n:,}", f"{nu:,}", pct(nu, n) if n else "（没有作曲家）"])
        check(tot == EXPECTED_DEN[s] and tot_u == EXPECTED_USABLE[s], f"{s} 分组后作曲家 {tot}、配上 {tot_u}，应是 {EXPECTED_DEN[s]}、{EXPECTED_USABLE[s]}")
        rows.append(["合计", f"{tot:,}", f"{tot_u:,}", pct(tot_u, tot)])
        cov[s] = rows

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 年份对不上的配对清单，和各年代配上 MB 的比例")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 这份报告只列清单、只做统计，不改任何配对。清单给聊天里的 Claude 逐个看：审完会往复核修正表 validation/stage1_r3_review.csv 加 reject，"
      "然后重跑阶段 3、国籍对比 r3 和年代对比。对照表和分母和论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md、年代对比 out/bias_chapter/era_comparison.md 相同"
      "（三张 r3 对照表都先套用复核修正表；单位是作曲家 key，排除非人名）。")
    w("")
    w(f"- 脚本：bias_era_year_mismatch.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M}。")
    w(f"- 复核修正表 SHA-256 前 8 位 {REVIEW_SHA}；新总表 out/stage3_composer_r3/composer_master.csv，SHA-256 前 8 位 {NEW_MASTER_SHA}。")
    w("- MB 的 nationality_approx 取自新总表；人工核对表里不在新总表的作曲家，照国籍对比 r3 的做法用 build_mb_part 从 MB 取。"
      "MB 作品数是 composer 关系下的作品数，录音数是署名或关系里有这位 artist 的录音数（和 stage1_r3_report.md 的口径相同，函数 bias_unmatched_audit.artist_counts）。"
      "IMSLP 链接是 MB 里这位 artist 的 IMSLP 关系（link_type 按名字查）；\"指向这个 key\" 指链接里 Category: 后面的名字规范化后等于来源的 key"
      "（人工核对表用名字拆成的\"姓, 名\"，即 source_split_key）。数据库只读，用完关闭。")
    w("- \"其他来源\"一列写同一位 MB 作曲家在别的来源里配上的 key 和年份（IMSLP 是作品年份，MAESTRO 没有年份），只列出来，不用来改配对。")
    w("")

    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        ["出生年相差超过 10 年的人数，和年代对比第 5 节", f"复现表 {len(rows1['repro'])}、人工核对表 {len(rows1['manual'])}，相同"],
        ["分母和 usable，和年代对比相同", "；".join(f"{SHORT[s]} {EXPECTED_DEN[s]:,}、{EXPECTED_USABLE[s]:,}" for s in EXPECTED_DEN)],
        ["B 的三张表：作曲家数加起来等于分母，配上的加起来等于 usable", "通过"],
        ["IMSLP 用 first_year 重算的最早作品年份，和对照表的 src_year_first_min", "逐个相同"],
    ]))
    w("")

    head1 = ["#", "来源的名字", "来源生卒年", "MB 名字", "MB 生卒年", "相差", "method", "MB nationality_approx", "MB 作品数（composer）", "MB 录音数"]
    w("## 1. 复现表和人工核对表：出生年相差超过 10 年的配对（全部）")
    w("")
    w("范围：配上 MB（usable）、两边都有出生年、|来源出生年 - MB 出生年| > 10。来源出生年的解析和年代对比第 3 节相同（\"A or B\" 取 A）。")
    w("")
    for i, s in enumerate(("repro", "manual"), 1):
        far = rows1[s]
        w(f"### 1.{i} {LABELS[s]}（{len(far)} 位，按相差从大到小）")
        w("")
        head = head1 + (["n_rows"] if s == "repro" else []) + ["MB 的 IMSLP 链接", "其他来源", "gid"]
        rows = []
        for j, (_, r) in enumerate(far.iterrows(), 1):
            aid = int(r["mb_artist_id"])
            _, comp, rec = counts[aid]
            key_for_link = r["source_key"] if s == "repro" else r["source_split_key"]
            rows.append([j, r["source_key"], f"{r['src_birth_text']}-{r['src_death_text']}", r["mb_name_latin"], mb_years(r), int(r["diff"]), r["method"],
                         nat[r["mb_gid"]] or "（空）", comp, rec] + ([r["n_rows"]] if s == "repro" else [])
                        + [imslp_cell(aid, key_for_link), others(s, r["mb_gid"]), r["mb_gid"]])
        w(md_table(head, rows))
        w("")

    w("## 2. IMSLP：最早作品年份和 MB 生卒年对不上的配对")
    w("")
    w(f"范围：配上 MB（usable）、method 不是 imslp_url、MB 有出生年、作品至少有一个年份的作曲家，共 {n_imslp_scope:,} 位"
      f"（另有 {n_imslp_no_year} 位作品一个年份都解析不出，无法判断）。条件：最早作品年份早于 MB 出生年加 {EARLY_MARGIN}，或者 MB 有卒年而最早作品年份晚于 MB 卒年加 {LATE_MARGIN}。"
      "作品年份用阶段 1 的 first_year（Year 栏里第一个合法年份，混着创作和出版年份），每位作曲家取最早和最晚的一个。"
      "\"差多少\"是最早作品年份超出这个范围的年数，排序按它从大到小。")
    w("")
    w(f"**符合条件的共 {len(imslp_hits)} 位**（早于出生年加 {EARLY_MARGIN} 的 {int(imslp_hits['early'].sum())} 位，晚于卒年加 {LATE_MARGIN} 的 {int(imslp_hits['late'].sum())} 位）"
      + (f"，超过 {MAX_IMSLP_LIST} 位，下表只列差得最多的 {MAX_IMSLP_LIST} 位。" if len(imslp_hits) > MAX_IMSLP_LIST else "，全部列出。"))
    w("")
    rows = []
    for j, (_, r) in enumerate(imslp_list.iterrows(), 1):
        aid = int(r["mb_artist_id"])
        _, comp, rec = counts[aid]
        which = "早" if r["early"] else "晚"
        rows.append([j, r["source_key"], f"{int(r['earliest'])}-{int(r['latest'])}", r["mb_name_latin"], mb_years(r), f"{int(r['gap'])}（{which}）", r["method"],
                     nat[r["mb_gid"]] or "（空）", comp, rec, r["n_rows"], imslp_cell(aid, r["source_key"]), others("IMSLP", r["mb_gid"]), r["mb_gid"]])
    w(md_table(["#", "来源的名字", "最早-最晚作品年份", "MB 名字", "MB 生卒年", "差多少（早或晚）", "method", "MB nationality_approx", "MB 作品数（composer）", "MB 录音数",
                "n_rows", "MB 的 IMSLP 链接", "其他来源", "gid"], rows))
    w("")

    w("## 3. 同一位 MB 作曲家也被另一个来源配上的")
    w("")
    w("第 1、2 节每一行的\"其他来源\"一列就是这一项。下表只数有几行在别的来源里也有配对。")
    w("")
    rows = []
    for s, df in (("repro", rows1["repro"]), ("manual", rows1["manual"]), ("IMSLP", imslp_list)):
        n_other = sum(1 for g in df["mb_gid"] if any(x[0] != s for x in usable_by_gid[g]))
        rows.append([LABELS[s], len(df), n_other])
    w(md_table(["来源", "列出的配对", "其中别的来源也配上同一位"], rows))
    w("")

    w("## 4. 按来源和 method 汇总（第 1、2 项）")
    w("")
    w("IMSLP 按符合条件的全部人数算（不只是列出的前 100 位）。")
    w("")
    summary = []
    for s, df in (("repro", rows1["repro"]), ("manual", rows1["manual"]), ("IMSLP", imslp_hits)):
        c = Counter(df["method"])
        for method, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
            summary.append([LABELS[s], method, n])
        summary.append([LABELS[s], "合计", len(df)])
    w(md_table(["来源", "method", "人数"], summary))
    w("")

    w("## 5. 各年代配上 MB 的比例")
    w("")
    w("组和年代对比相同。来源的年份全部作曲家都有（包括没配上 MB 的），所以这里能看出配上 MB 的比例是否随年代变化。\"配上\"指 usable。")
    w("")
    w(f"### 5.1 {LABELS['manual']}：按它自己的出生年")
    w("")
    w(md_table(["来源的出生年", "作曲家", "配上 MB", "比例"], cov["manual"]))
    w("")
    w(f"### 5.2 {LABELS['repro']}：按它自己的出生年")
    w("")
    w(md_table(["来源的出生年", "作曲家", "配上 MB", "比例"], cov["repro"]))
    w("")
    w(f"### 5.3 {LABELS['IMSLP']}：按最早作品年份（不是出生年，年代对比第 4 节的口径）")
    w("")
    w(md_table(["最早作品年份", "作曲家", "配上 MB", "比例"], cov["IMSLP"]))
    w("")

    text = "\n".join(L) + "\n"
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print("item1", {s: len(v) for s, v in rows1.items()}, "imslp scope", n_imslp_scope, "hits", len(imslp_hits),
          "early", int(imslp_hits["early"].sum()), "late", int(imslp_hits["late"].sum()))


if __name__ == "__main__":
    main()
