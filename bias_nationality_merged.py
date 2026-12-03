"""合并国籍分布（用途 A：会议报告和博士论文的语料库章节）。

用户 2026-11-24 的决定：每位作曲家的国籍，MB 有国籍（nationality_approx）就用 MB；MB 没有、有 IMSLP 国籍分类的，
用对照表 validation/imslp_category_map.csv 对照后的 IMSLP 分类（对照、去重后按 1/n 分摊）；两边都有但不一致的照 MB。
Wikidata 不并进来。

只读：冻结的 r3 对照表（经复核修正表）、MAESTRO 对照表、composer_master.csv、raw/ 里的 SMD、MAPS、PBSCR 文件、
前几轮存盘的 IMSLP 分类成员名单，以及本地 MB 库（只读连接，只做 SELECT；查 MB 作曲家的 IMSLP 链接，
并照 bias_nationality_comparison_r3.py 用 build_mb_part 取 GiantMIDI 作者作曲家表的 MB 国籍）。不联网。
输出：默认 out/checks/nationality_merged_persons_<日期>.csv、out/checks/nationality_merged_<日期>.md（--out-persons、--out-report；拒绝已有文件）；out/bias_chapter/ 的两份是冻结的。
"""
from __future__ import annotations

import contextlib
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import psycopg2

with contextlib.redirect_stdout(io.StringIO()):
    import bias_imslp_nationality_full as full
    import bias_imslp_nationality_probe as nprobe
    import bias_new_corpora as nc
from bias_nationality_comparison import source_frame
from bias_nationality_comparison_r3 import frame_from
from bias_unmatched_check import md_table
from bias_wikidata_probe import normalize_p839
from stage1_composer_alignment import DB_CONFIG, is_excluded
from stage1_composer_alignment_pbscr import load_reviewed_pbscr
from stage1_r3_review import load_reviewed_map
from stage3_composer_master_r3 import build_mb_part

BASE = Path(__file__).resolve().parent
MAP = BASE / "validation" / "imslp_category_map.csv"
MAP_SHA = "76201c4a"  # 2026-11-25: notes in English, Basque people note rewritten (a3459690 before)
# The frozen outputs (read by make_results_tables.py and others) are kept; since 2026-12-04 (v26) the default is new dated files and existing files are refused.
OUT_PERSONS = BASE / "out" / "checks" / f"nationality_merged_persons_{datetime.now():%Y-%m-%d}.csv"
OUT_REPORT = BASE / "out" / "checks" / f"nationality_merged_{datetime.now():%Y-%m-%d}.md"
NATCOMP = BASE / "out" / "bias_chapter" / "nationality_comparison_r3.md"
STEP2 = BASE / "out" / "bias_chapter" / "new_corpora_step2.md"
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
MAESTRO_MAP = BASE / "out" / "stage1_composer" / "composer_map_maestro.csv"
# 2026-11-25 re-freeze (archive/frozen_2026-11-25/): only the classification table, the nationality comparison script and
# its report changed; bias_imslp_nationality_full.FROZEN still has the 2026-11-21 values, so they are replaced here
FROZEN_2026_11_25 = {"validation/manual_checked_vs_mb_review_r3.csv": "84913f4c", "bias_nationality_comparison_r3.py": "f71d5bf9",
                     "out/bias_chapter/nationality_comparison_r3.md": "00b345ac"}
assert set(FROZEN_2026_11_25) <= set(full.FROZEN) and len(full.FROZEN) == 14
# 2026-11-29 data change (MAESTRO row Paganini / Liszt credited to Liszt): the r3 master table, its report, the nationality
# and era comparisons and their three scripts were rewritten; their new fingerprints replace the earlier ones here
FROZEN_2026_11_29 = {
    "out/stage3_composer_r3/composer_master.csv": "324742b5",  # 2026-11-30 RDA change (62bf6292 on 2026-11-29)
    "out/stage3_composer_r3/composer_master_report.md": "22cd2727",  # 2026-11-30 RDA change (e6d5a251 on 2026-11-29)
    "out/bias_chapter/nationality_comparison_r3.md": "3e5eea5c",  # 2026-11-30 RDA change (2455d441 on 2026-11-29)
    "out/bias_chapter/era_comparison.md": "f9c58e86",  # 2026-11-30 RDA change (4103fbae on 2026-11-29)
    "stage3_composer_master_r3.py": "43c5d694",  # 2026-11-30 RDA change (e7f1db3c on 2026-11-29)
    "bias_nationality_comparison_r3.py": "9b25fd39",  # 2026-11-30 RDA change (6ebcbc3f on 2026-11-29)
    "bias_era_comparison.py": "1b408cee",  # 2026-11-30 RDA change (cefff475 on 2026-11-29)
}
assert set(FROZEN_2026_11_29) <= set(full.FROZEN) and len(FROZEN_2026_11_29) == 7
# 2026-11-30 data change (the author reversed the rejects of Wesly, Emile and changed classification row 38): these files
# were rewritten; their new fingerprints replace the earlier ones here
FROZEN_2026_11_30 = {
    "validation/stage1_r3_review.csv": "0873bc2d",
    "out/stage3_composer_r3/composer_master.csv": "1c9c6b27",
    "out/stage3_composer_r3/composer_master_report.md": "5207274a",
    "out/stage3_composer_r3/composer_not_in_master.csv": "e5e05e5f",
    "out/bias_chapter/nationality_comparison_r3.md": "18d59edb",
    "out/bias_chapter/era_comparison.md": "6cb0cce1",
    "validation/manual_checked_vs_mb_review_r3.csv": "5730c937",
    "stage1_r3_review.py": "8ee53f4b",
    "stage3_composer_master_r3.py": "520108a3",
    "bias_nationality_comparison_r3.py": "971a0289",
    "bias_era_comparison.py": "bfe989fe",
}
assert set(FROZEN_2026_11_30) <= set(full.FROZEN)
# 2026-12-03 (v21): only the note of Alba Rosa Viëtor in the classification table and its fingerprint in the script changed
# 2026-12-04 (v25 to v27): row 12 (Martín Lazare) of the classification table (1f8acdb3, 36f4d981, 15d13127 before) and the fingerprints in the script (93acf88e before); no nationality changed
FROZEN_2026_12_03 = {"validation/manual_checked_vs_mb_review_r3.csv": "f3538764", "bias_nationality_comparison_r3.py": "89caa3e4"}
assert set(FROZEN_2026_12_03) <= set(full.FROZEN)
FROZEN = {**full.FROZEN, **FROZEN_2026_11_25, **FROZEN_2026_11_29, **FROZEN_2026_11_30, **FROZEN_2026_12_03}
LISTS = ["IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "MAESTRO", "SMD", "MAPS（MUS 子集）", "PBSCR 元数据全集"]
EXPECTED = {"IMSLP 钢琴曲表": (10485, 2831, 5506, 2148), "GiantMIDI 候选表（2026 年复现）": (27386, 7455, 14280, 5651),
            "GiantMIDI 作者作曲家表": (2783, 1557, 952, 274), "MAESTRO": (43, 43, 0, 0), "SMD": (11, 11, 0, 0),
            "MAPS（MUS 子集）": (24, 21, 2, 1), "PBSCR 元数据全集": (3726, 1655, 1483, 588)}  # 2026-11-30: Wesly reversal, one composer moves from IMSLP-only to MB in the IMSLP list, the GiantMIDI re-run and PBSCR (before: 2830, 5507; 7454, 14281; 1654, 1484); 2026-11-29: MAESTRO (44, 44, 0, 0) -> (43, 43, 0, 0) after Paganini / Liszt was credited to Liszt; MAPS (18, 18, 0, 0) -> (24, 21, 2, 1) with br and bk; 2026-11-27 after the new-only review (2026-11-26: 1654, 1485, 587; borrowed: 1623, 1508, 595)
NATCOMP_COL = {"IMSLP 钢琴曲表": 1, "MAESTRO": 2, "GiantMIDI 候选表（2026 年复现）": 3, "GiantMIDI 作者作曲家表": 4}
TOP = 25
# 图用的分组（用户 2026-11-25）：MB 保留的 9 个 Subdivision 并进今天所属的国家，其余标签不变
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
FIG_LISTS = ["IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "PBSCR 元数据全集"]
FIG_TOP = 15


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def stop(msg: str) -> None:
    print("停止：" + msg)
    sys.exit(1)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def pct(a: float, b: float) -> str:
    return f"{a / b * 100:.2f}%" if b else "n/a"


def num(x: float) -> str:
    return f"{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"{int(round(x)):,}"


def parse_table(md: str, heading: str) -> list[list[str]]:
    """Rows (cells) of the first markdown table after the line starting with heading."""
    lines = md.splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(heading))
    rows, started = [], False
    for l in lines[i + 1:]:
        if l.startswith("|"):
            started = True
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if not set("".join(cells)) <= set("-: "):
                rows.append(cells)
        elif started:
            break
    return rows[1:]


def cell(s: str) -> tuple[int, str]:
    m = re.fullmatch(r"([\d,]+)(?:（([\d.]+%)）)?", s)
    check(bool(m), f"看不懂的格子：{s}")
    return int(m.group(1).replace(",", "")), m.group(2) or ""


def main() -> None:
    global OUT_PERSONS, OUT_REPORT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-persons", type=Path, default=OUT_PERSONS)
    ap.add_argument("--out-report", type=Path, default=OUT_REPORT)
    args = ap.parse_args()
    OUT_PERSONS, OUT_REPORT = args.out_persons, args.out_report
    for p in (OUT_PERSONS, OUT_REPORT):
        if p.exists():
            raise SystemExit(f"refused: {p} exists")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    run_at = datetime.now()
    before = {p: sha8(BASE / p) for p in FROZEN}
    check(before == FROZEN, "冻结文件的指纹和 CLAUDE.md 第 0 节不同")
    check(sha8(MAP) == MAP_SHA, "对照表的指纹变了")

    # ---- map
    with open(MAP, encoding="utf-8-sig", newline="") as f:
        cmap_rows = list(csv.DictReader(f))
    check(len(cmap_rows) == 130, "对照表不是 130 行")
    cmap = {r["imslp_category"]: r["merged_label"] for r in cmap_rows}
    rule = {r["imslp_category"]: r["rule"] for r in cmap_rows}
    rule5 = sorted(c for c, r in rule.items() if r == "5")

    # ---- IMSLP categories (saved responses)
    nmembers, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check({full.short_cat(c) for c in nat_cats} == set(cmap), "对照表的分类和存盘的 130 个分类不一致")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmembers[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    pmembers, _, _ = nprobe.parse(json.loads(full.RESPONSES.read_text(encoding="utf-8")))
    periods = full.match_periods([t for t, m in pmembers[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(bool(periods), "时期分类不是 8 个")
    key_periods = {normalize_p839(t) for c in periods for t, m in pmembers[c].items() if m.get("ns") == 14}
    universe = set(key_cats) | key_uncl | key_periods

    master = pd.read_csv(MASTER, dtype=str, keep_default_na=False).set_index("mb_gid")
    by_name = master.reset_index().groupby("mb_name_latin")["mb_gid"].apply(list).to_dict()

    # people: list -> list of dict(key, gid, mb, cats)
    people: dict[str, list[dict]] = {}
    for name, src in (("IMSLP 钢琴曲表", "imslp"), ("GiantMIDI 候选表（2026 年复现）", "giantmidi")):
        f = frame_from(load_reviewed_map(src)[0], master)
        people[name] = [dict(key=k, gid=g if u else "", mb=n if u else "", cats=sorted(key_cats.get(k, ())))
                        for k, u, g, n in zip(f["source_key"], f["usable"], f["mb_gid"], f["nat"])]

    mm = load_reviewed_map("manual_checked")[0]
    usable_m = mm[mm["usable_for_corpus"] == "yes"]
    names = {g: (l, n, s) for g, l, n, s in zip(usable_m["mb_gid"], usable_m["mb_name_latin"], usable_m["mb_name"], usable_m["mb_sort_name"])}
    with contextlib.redirect_stdout(io.StringIO()):
        man_mb, _ = build_mb_part(names, list(master.index))
    man_nat = man_mb.set_index("mb_gid")["nationality_approx"].to_dict()
    au = mm[mm["method"] != "excluded_non_person"].copy()
    au["usable"] = au["usable_for_corpus"] == "yes"
    maestro = source_frame(MAESTRO_MAP, master)

    # SMD and MAPS: suggested MB composers (checked by Claude in chat 2026-11-23); MAPS without bk, br
    with open(BASE / nc.RAW["SMD"], encoding="utf-8-sig", newline="") as f:
        smd = list(csv.DictReader(f))
    smd_people: dict[str, list] = defaultdict(list)
    for sp in sorted({r["文件名"].split("_", 1)[0] for r in smd}):
        gs = by_name[nc.SMD_SUGGEST[sp][0]]
        check(len(gs) == 1, f"SMD {sp} 的建议作曲家不唯一")
        smd_people[gs[0]].append(sp)
    with open(BASE / nc.RAW["MAPS"], encoding="utf-8-sig", newline="") as f:
        maps = list(csv.DictReader(f))
    maps_people: dict[str, set] = defaultdict(set)
    maps_listed: dict[str, dict] = {}  # 2026-11-29: br and bk, one entry per composer (see bias_new_corpora.MAPS_PREFIX)
    for r in maps:
        p = nc.maps_prefix(r["piece_code"])
        lab, _, conf = nc.MAPS_PREFIX[p]
        if conf == nc.WAIT or not lab:
            continue
        if isinstance(lab, list):
            for spec in lab:
                check(set(spec) == {"key", "mb_gid", "imslp_key"} and spec["key"].startswith(p), f"MAPS {p}: composer entry {spec}")
                maps_listed.setdefault(spec["key"], {**spec, "prefix": p})
            continue
        gs = by_name[lab]
        check(len(gs) == 1, f"MAPS {p} 的建议作曲家不唯一")
        maps_people[gs[0]].add(p)

    listed_gids = [e["mb_gid"] for e in maps_listed.values() if e["mb_gid"]]
    check(len(listed_gids) == len(set(listed_gids)) and not set(listed_gids) & set(maps_people), "MAPS br, bk: a composer is listed twice")
    check(all(g in master.index for g in listed_gids), "MAPS br, bk: an MB id is not in the master table")
    need = sorted(set(au.loc[au["usable"], "mb_gid"]) | set(maestro["mb_gid"]) | set(smd_people) | set(maps_people) | set(listed_gids))
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, "link_type IMSLP（artist→url）不是正好一个")
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link JOIN musicbrainz.url u ON u.id = l.entity1
                       WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt[0][0], need))
        links = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    gid_keys: dict[str, set] = defaultdict(set)
    for g, url in links:
        tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
        if unquote(tail).startswith("Category:"):
            gid_keys[g].add(normalize_p839(tail))

    def via_link(g: str) -> str:
        ks = gid_keys.get(g, set())
        return next(iter(ks)) if len(ks) == 1 else ""

    rows = []
    for name, k1, u, g in zip(au["source_key"], au["source_split_key"], au["usable"], au["mb_gid"]):
        k = k1 if k1 in universe else (via_link(g) if u else "")
        rows.append(dict(key=name, gid=g if u else "", mb=man_nat.get(g, "") if u else "", cats=sorted(key_cats.get(k, ())) if k else []))
    people["GiantMIDI 作者作曲家表"] = rows
    people["MAESTRO"] = [dict(key=k, gid=g, mb=n, cats=sorted(key_cats.get(via_link(g), ())) if via_link(g) else [])
                         for k, g, n in zip(maestro["source_key"], maestro["mb_gid"], maestro["nat"])]
    people["SMD"] = [dict(key="; ".join(sps), gid=g, mb=master.at[g, "nationality_approx"],
                          cats=sorted(key_cats.get(via_link(g), ())) if via_link(g) else []) for g, sps in sorted(smd_people.items())]
    people["MAPS（MUS 子集）"] = [dict(key="; ".join(sorted(ps)), gid=g, mb=master.at[g, "nationality_approx"],
                                   cats=sorted(key_cats.get(via_link(g), ())) if via_link(g) else []) for g, ps in sorted(maps_people.items())]
    # 2026-11-29: br and bk. IMSLP categories through the MB composer's IMSLP link as for the other prefixes; where the MB entry
    # has no IMSLP link (Leonard, Robert) or there is no MB entry (Heller, Max Paul), by the IMSLP key taken from the archived
    # IMSLP category page, looked up letter for letter as for the IMSLP solo piano list
    for k, e in sorted(maps_listed.items()):
        g, ik = e["mb_gid"], e["imslp_key"]
        link = via_link(g) if g else ""
        check(not (link and ik) or link == ik, f"MAPS {k}: the MB IMSLP link {link!r} differs from the IMSLP key {ik!r}")
        check(not ik or ik in universe, f"MAPS {k}: IMSLP key {ik!r} not in the saved IMSLP category data")
        ck = link or ik
        people["MAPS（MUS 子集）"].append(dict(key=k, gid=g, mb=master.at[g, "nationality_approx"] if g else "",
                                            cats=sorted(key_cats.get(ck, ())) if ck else []))
    # PBSCR (2026-11-26): its own MB matching (out/stage1_composer/composer_map_pbscr.csv with validation/pbscr_review.csv),
    # no longer the IMSLP and GiantMIDI maps; MB nationality from the master table, or build_mb_part for composers not in it
    pb = json.loads((BASE / nc.RAW["PBSCR"]).read_text(encoding="utf-8"))
    pmap = load_reviewed_pbscr()
    pmap = pmap[pmap["usable_for_corpus"] == "yes"]
    p_gid = dict(zip(pmap["source_key"], pmap["mb_gid"]))
    p_names = {g: (l, n, s) for g, l, n, s in zip(pmap["mb_gid"], pmap["mb_name_latin"], pmap["mb_name"], pmap["mb_sort_name"])
               if g not in master.index}
    with contextlib.redirect_stdout(io.StringIO()):
        p_mb, _ = build_mb_part(p_names, list(master.index)) if p_names else (pd.DataFrame(columns=["mb_gid", "nationality_approx"]), None)
    p_nat = {**master["nationality_approx"].to_dict(), **p_mb.set_index("mb_gid")["nationality_approx"].to_dict()}
    prow = []
    for raw_key in pb:
        k = normalize_p839(raw_key)
        if is_excluded(k):
            continue
        g = p_gid.get(k, "")
        prow.append(dict(key=k, gid=g, mb=p_nat[g] if g else "", cats=sorted(key_cats.get(k, ()))))
    check(sum(1 for p in prow if p["gid"]) == len(pmap), "PBSCR: usable keys of the PBSCR map not all found")
    people["PBSCR 元数据全集"] = prow
    pbscr_not_in_master = len(p_names)

    # ---- merge
    for name, ps in people.items():
        for p in ps:
            mapped = sorted({cmap[c] for c in p["cats"] if cmap[c]})
            p["mapped"] = mapped
            if p["mb"]:
                p["source"], p["weights"] = "MB", {p["mb"]: 1.0}
            elif mapped:
                p["source"], p["weights"] = "IMSLP", {l: 1 / len(mapped) for l in mapped}
            else:
                p["source"], p["weights"] = "", {}

    # ---- persons CSV
    OUT_PERSONS.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PERSONS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["名单", "key", "mb_gid", "MB 国籍原值", "IMSLP 原标签", "合并后的标签", "来源", "每个标签的权重"])
        for name in LISTS:
            for p in people[name]:
                w.writerow([name, p["key"], p["gid"], p["mb"], "; ".join(p["cats"]), "; ".join(sorted(p["weights"])),
                            p["source"] or "无", "; ".join(f"{l}={num(v) if v == 1 else f'{v:.4f}'}" for l, v in sorted(p["weights"].items()))])

    # ---- checks against earlier reports
    natcomp = NATCOMP.read_text(encoding="utf-8")
    nc_rows = parse_table(natcomp, "### 2.1 ")

    L: list[str] = []
    w = L.append
    w("# 合并国籍分布：MB 国籍为主，MB 没有时用 IMSLP 国籍分类")
    w("")
    w("**服务于用途 A（会议报告和博士论文的语料库章节）。** 不联网，只读存盘结果和本地 MB 库；没有改冻结数据和任何现有文件。")
    w("")
    w(f"- 脚本：bias_nationality_merged.py（SHA-256 前 8 位 {sha8(Path(__file__))}），运行时间 {run_at:%Y-%m-%d %H:%M}（本机时间）。")
    w(f"- 逐人表：out/bias_chapter/nationality_merged_persons.csv。对照表：validation/imslp_category_map.csv（{MAP_SHA}）。")
    w("")
    w("## 用户 2026-11-24 的决定")
    w("")
    w("每位作曲家进分布的国籍：MB 有国籍（nationality_approx）就用 MB；MB 没有、有 IMSLP 国籍分类的，用对照后的 IMSLP 分类；"
      "两边都有但不一致的照 MB，不逐个判断。一人有几个 IMSLP 分类的，先对照、去掉重复，再按 1/n 分摊。Wikidata 不并进来，仍只作稳健性检验。"
      "这条取代 2026-11-23\"IMSLP 国籍分类不和 MB 国籍合并、'至少一个来源有'只作覆盖率\"那条。")
    w("")
    w("## 数据来源说明")
    w("")
    w("- **名单**：IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表（作者论文称人工核对过）、MAESTRO、SMD、"
      "MAPS (MUS subset; since 2026-11-29 including the prefixes br and bk, author's decision of 2026-11-29: br is Brahms, bk counts five composers, Keller unidentified)、PBSCR 元数据全集；分母和去掉非人名的口径和 CLAUDE.md 第 0 节相同。")
    w("- **国籍来源**：MB 国籍（nationality_approx，取自冻结的 composer_master.csv；GiantMIDI 作者作曲家表照 bias_nationality_comparison_r3.py 用 build_mb_part 从 MB 取）；"
      "IMSLP 国籍分类（前几轮存盘的成员名单，130 个分类），经对照表对到合并标签。Wikidata 公民身份（P27）不用。")
    w("- **配对方式**：MB 经本项目的配对（冻结的 r3 对照表套用复核修正表；MAESTRO 用现有对照表；SMD、MAPS 用聊天里的 Claude 2026-11-23 核对过的建议作曲家；"
      "PBSCR 2026-11-26 起用自己的配对：out/stage1_composer/composer_map_pbscr.csv 套用 validation/pbscr_review.csv，"
      f"不在冻结总表里的 {pbscr_not_in_master} 位 MB 作曲家用 build_mb_part 取国籍）。IMSLP 分类逐字对 IMSLP key；"
      "GiantMIDI 作者作曲家表先逐字对 key、再经 MB 作曲家的 IMSLP 链接，MAESTRO、SMD、MAPS 经 MB 作曲家的 IMSLP 链接（只认正好一个分类页），和以前的脚本相同。"
      " Since 2026-11-29 the MAPS composers of br and bk are those confirmed by the author (full MB ids in bias_new_corpora.MAPS_PREFIX);"
      " for MAPS composers with no IMSLP link in MusicBrainz, the IMSLP key is taken from the archived IMSLP category page and IMSLP"
      " categories are looked up by that key (Leonard, Robert; Heller, Max Paul, who has no MB entry). MAESTRO since 2026-11-29: the row"
      " Niccolo Paganini / Franz Liszt is credited to Liszt (author's decision of 2026-11-28).")
    w("- **对照表**：规则 1 对到 MB 的国家名；规则 2 对到 MB 保留的 Subdivision（England、Scotland、Wales、Flanders、Wallonie、Galicia、País Vasco）和 "
      "United Kingdom、Ireland；规则 3 把历史或地区标签并进今天的国家，Soviet people 对到 Soviet Union；规则 4（Unaffiliated people、Other nationality people）算没有国籍；"
      "规则 5 找不到对应 MB 国家名的保留原标签，单列。")
    w("- **不一致**：两边都有时，MB 国籍不在对照后的 IMSLP 标签里就算不一致，按标签逐字比较。England 和 United Kingdom 这类在 nationality_approx 里本来就是不同标签，也算不一致。")
    w("- 百分比从原始分数舍入，两位小数。")
    w("")

    summary = []
    figure: dict[str, tuple] = {}
    present = set(master["nationality_approx"]) | {p["mb"] for ps in people.values() for p in ps} | {l for l in cmap.values() if l}
    check(set(FIG_GROUP) <= present, f"九个地区的写法和 nationality_approx 或对照表不一致：{set(FIG_GROUP) - present}")
    for name in LISTS:
        ps = people[name]
        den = len(ps)
        g1 = sum(1 for p in ps if p["mb"])
        g2 = sum(1 for p in ps if not p["mb"] and p["cats"])
        g3 = den - g1 - g2
        check((den, g1, g2, g3) == EXPECTED[name], f"{name} 三组人数不对：{(den, g1, g2, g3)}")
        g2_empty = sum(1 for p in ps if not p["mb"] and p["cats"] and not p["mapped"])
        has_nat = g1 + g2 - g2_empty
        from_mb, from_im = Counter(), Counter()
        for p in ps:
            for l, v in p["weights"].items():
                (from_mb if p["source"] == "MB" else from_im)[l] += v
        total = Counter(from_mb) + Counter(from_im)
        check(abs(sum(total.values()) - has_nat) < 1e-6, f"{name} 分摊后合计不等于有国籍的人数")
        order = sorted(total, key=lambda l: (-total[l], l))
        mb_only = Counter(p["mb"] for p in ps if p["mb"])

        # part 3 checks
        if name in NATCOMP_COL:
            col = NATCOMP_COL[name]
            lab_rows = [r for r in nc_rows if not r[0].startswith("合计")]
            tot_rows = [r for r in nc_rows if r[0].startswith("合计")]
            check(len(tot_rows) == 1 and cell(tot_rows[0][col])[0] == g1, f"{name} 2.1 节的合计行不等于 MB 有国籍的人数")
            for r in lab_rows:
                n, pc = cell(r[col])
                check(mb_only.get(r[0], 0) == n, f"{name} {r[0]} 只用 MB 的人数和 nationality_comparison_r3.md 2.1 节不同")
                if n:
                    check(pct(n, g1) == pc, f"{name} {r[0]} 只用 MB 的比例和 2.1 节不同：{pct(n, g1)} 对 {pc}")
            check(sum(cell(r[col])[0] for r in lab_rows) == g1, f"{name} 2.1 节各行加起来不等于 MB 有国籍的人数")
            check(set(l for l in mb_only) <= {r[0] for r in lab_rows}, f"{name} 有 MB 国籍不在 2.1 节里")
            src3 = f"和 nationality_comparison_r3.md 2.1 节逐行相同（{len(lab_rows)} 个国籍，加合计行）"
        elif name == "PBSCR 元数据全集":
            src3 = ("来自 PBSCR 自己的 MB 配对（2026-11-26 起；new_corpora_step2.md E.2a 是借用 IMSLP 钢琴曲表、GiantMIDI 候选表配对时的数，"
                    "不再拿来核对）")
        else:
            src3 = "这个名单没有可比的旧表"

        # part 4
        both = [p for p in ps if p["mb"] and p["mapped"]]
        dis = [p for p in both if p["mb"] not in p["mapped"]]
        dis_groups = Counter((p["mb"], "; ".join(p["cats"])) for p in dis)
        # part 5
        r5 = Counter(c for p in ps if p["source"] == "IMSLP" for c in p["cats"] if rule.get(c) == "5")
        r5w = Counter()
        for p in ps:
            if p["source"] == "IMSLP":
                for l, v in p["weights"].items():
                    if l in rule5:
                        r5w[l] += v
        r5_any = Counter(c for p in ps for c in p["cats"] if rule.get(c) == "5")
        summary.append((name, den, g1, g2, g3, has_nat, len(both), len(dis)))
        if name in FIG_LISTS:
            fg = lambda l: FIG_GROUP.get(l, l)
            ftot, fmb = Counter(), Counter()
            for l, v in total.items():
                ftot[fg(l)] += v
            for l, v in mb_only.items():
                fmb[fg(l)] += v
            check(abs(sum(ftot.values()) - has_nat) < 1e-6 and sum(fmb.values()) == g1, f"{name} 分组后合计不对")
            fdis = [p for p in both if fg(p["mb"]) not in {fg(l) for l in p["mapped"]}]
            fdis_groups = Counter((fg(p["mb"]), "; ".join(p["cats"])) for p in fdis)
            figure[name] = (has_nat, g1, ftot, fmb, len(both), len(dis), len(fdis), fdis_groups)

        w(f"## {name}")
        w("")
        w("### 1. 三组人数")
        w("")
        w(md_table(["组", "人数", "占全部作曲家"], [
            ["MB 有国籍", f"{g1:,}", pct(g1, den)],
            ["MB 没有国籍、有至少一个 IMSLP 国籍分类", f"{g2:,}", pct(g2, den)],
            ["两边都没有", f"{g3:,}", pct(g3, den)],
            ["合计", f"{den:,}", "100.00%"]]))
        w("")
        w(f"第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 {g2_empty} 人，对照后算没有国籍。"
          f"所以有国籍的是 {has_nat:,} 人（{pct(has_nat, den)}）：来自 MB {g1:,}，来自 IMSLP {g2 - g2_empty:,}。")
        w("")
        w(f"### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍")
        w("")
        w(f"分母：占全部作曲家用 {den:,}（含两边都没有的）；占有国籍的用 {has_nat:,}；只用 MB 的比例用 MB 有国籍的 {g1:,}。"
          f"只用 MB 的数字{src3}。按合计从多到少，列前 {TOP} 个，其余合成一行。")
        w("")
        rows_t = []
        for l in order[:TOP]:
            rows_t.append([l, num(from_mb[l]), num(from_im[l]), num(total[l]), pct(total[l], den), pct(total[l], has_nat),
                           f"{mb_only.get(l, 0):,}", pct(mb_only.get(l, 0), g1)])
        rest = order[TOP:]
        if rest:
            rm, ri, rt = sum(from_mb[l] for l in rest), sum(from_im[l] for l in rest), sum(total[l] for l in rest)
            ro = sum(mb_only.get(l, 0) for l in rest)
            rows_t.append([f"其余 {len(rest)} 个标签", num(rm), num(ri), num(rt), pct(rt, den), pct(rt, has_nat), f"{ro:,}", pct(ro, g1)])
        rows_t.append(["合计（有国籍）", num(sum(from_mb.values())), num(sum(from_im.values())), num(sum(total.values())),
                       pct(has_nat, den), "100.00%", f"{g1:,}", "100.00%"])
        w(md_table(["合并后的标签", "来自 MB", "来自 IMSLP", "合计", "占全部作曲家", "占有国籍的", "只用 MB：人数", "只用 MB：占 MB 有国籍的"], rows_t))
        w("")
        w("### 4. 两边都有但不一致")
        w("")
        w(f"MB 有国籍、对照后也有 IMSLP 标签的 {len(both):,} 人里，不一致 {len(dis):,} 人（{pct(len(dis), len(both))}）；照决定都用 MB。")
        w("")
        if dis_groups:
            w(md_table(["MB 国籍", "IMSLP 原标签", "人数"], [[a, b, f"{n:,}"] for (a, b), n in
                                                    sorted(dis_groups.items(), key=lambda x: (-x[1], x[0]))[:10]]))
            w("")
        w("### 5. 对照表规则 5 单列的标签")
        w("")
        if r5_any:
            w(md_table(["IMSLP 原标签", "带这个标签的人（全部）", "其中来源是 IMSLP 的人", "进分布的权重"],
                       [[c, r5_any[c], r5.get(c, 0), num(r5w.get(c, 0))] for c in rule5 if r5_any.get(c)]))
        else:
            w("这个名单里没有。")
        w("")

    w("## 总表")
    w("")
    w(md_table(["名单", "分母", "MB 有国籍", "MB 没有、IMSLP 有", "两边都没有", "合并后有国籍", "两边都有", "其中不一致"],
               [[n, f"{d:,}", f"{a:,}", f"{b:,}", f"{c:,}", f"{h:,}（{pct(h, d)}）", f"{bo:,}", f"{di:,}"] for n, d, a, b, c, h, bo, di in summary]))
    w("")
    w("## 图用的分组")
    w("")
    w("**只用于图和讲稿。** 上面各节的表格里各标签照原样，九个地区（MB 保留的 9 个 Subdivision）按用户 2026-11-17 的决定单列。"
      "这一节按用户 2026-11-25 的要求，把九个地区并进今天所属的国家：England、Scotland、Wales、Northern Ireland 并进 United Kingdom；"
      "Flanders、Wallonie 并进 Belgium；Québec 并进 Canada；País Vasco、Galicia 并进 Spain。其余标签不变（Ireland、Soviet Union、Czechoslovakia 等照旧）。")
    w("")
    w("分母和上面相同：合并后占有国籍的用合并后有国籍的人数，只用 MB 的用 MB 有国籍的人数。按合并后从多到少，列前 15 行。"
      "\"两边都有但不一致\"按分组后的标签重算：MB 国籍分组后不在 IMSLP 标签分组后的集合里，才算不一致。")
    w("")
    for name in FIG_LISTS:
        has_nat, g1, ftot, fmb, n_both, n_dis, n_fdis, fdis_groups = figure[name]
        forder = sorted(ftot, key=lambda l: (-ftot[l], l))
        w(f"### {name}")
        w("")
        w(md_table(["分组后的标签", "合并后：占有国籍的", "只用 MB：占 MB 有国籍的"],
                   [[l, pct(ftot[l], has_nat), pct(fmb.get(l, 0), g1)] for l in forder[:FIG_TOP]]))
        w("")
        w(f"分母：合并后有国籍 {has_nat:,}，MB 有国籍 {g1:,}。两边都有的 {n_both:,} 人里，按原标签不一致 {n_dis:,} 人，"
          f"按分组后的标签不一致 {n_fdis:,} 人（{pct(n_fdis, n_both)}）。")
        w("")
        if fdis_groups:
            w(md_table(["MB 国籍（分组后）", "IMSLP 原标签", "人数"], [[a, b, f"{n:,}"] for (a, b), n in
                                                          sorted(fdis_groups.items(), key=lambda x: (-x[1], x[0]))[:10]]))
            w("")
    after = {p: sha8(BASE / p) for p in FROZEN}
    check(after == before, "运行中冻结文件的指纹变了")
    w("## 自检")
    w("")
    w("- 14 个冻结文件开始和结束的指纹和 CLAUDE.md 第 0 节相同；对照表 130 行，和存盘的 130 个 IMSLP 国籍分类一一对应。"
      " Since 2026-11-29, seven of the 14 have the fingerprints of the data change of 2026-11-29 (FROZEN_2026_11_29 in this script).")
    w("- 七个名单的三组人数和预期相同；IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO 只用 MB 的分布和 "
      "nationality_comparison_r3.md 2.1 节逐行相同；PBSCR 2026-11-26 起用自己的配对，不再和 new_corpora_step2.md E.2a 节（借用办法时的数）核对；"
      "每个名单分摊后的合计等于有国籍的人数。")
    OUT_REPORT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("ok", [(s[0], s[5], s[6], s[7]) for s in summary])


if __name__ == "__main__":
    main()
