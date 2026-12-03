"""Purpose A: the nationality comparison table on the accepted r3 maps (user decision 2026-11-19).

Same sections as bias_nationality_comparison.py (whose script and report are not touched), plus a section comparing
with the old version. Differences in the inputs:
- IMSLP and the GiantMIDI candidate list (2026 re-run): the r3 maps with the review table applied
  (stage1_r3_review.load_reviewed_map) and the new table out/stage3_composer_r3/composer_master.csv
- MAESTRO: the existing map and the new table (MAESTRO did not change)
- the GiantMIDI authors' manually checked table: its own direct alignment (composer_map_manual_checked_r3.csv with the
  review table applied), no longer the bridge through the authors' 2022 candidate list. Nationality from MB with the
  stage-3 rules: stage3_composer_master_r3.build_mb_part (SELECT only, connection closed by fetch_mb); for composers
  that are also in the new table every MB column must equal the table.
The old numbers are recomputed with the old script's own functions and inputs (old maps, old table, the authors'
bridge) and must equal the counts the old script asserts; nothing old is written.
Classification: the new table validation/manual_checked_vs_mb_review_r3.csv (user 2026-11-19: the old table
validation/manual_checked_vs_mb_review.csv minus 2 rows plus 4 rows) gives the categories; both tables are read only.
The old table's rows are still matched against the old version to explain the difference (sections 6.3 and 6.4).
Sections 2, 3, 4, 5 and 7 must be identical to the report before the new table (archive/nationality_r3_pre/).
Writes exactly one file: out/checks/nationality_comparison_r3_<date>.md (--out writes elsewhere; the frozen report out/bias_chapter/nationality_comparison_r3.md and other existing files are refused, since 2026-12-04, v25).
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

import bias_nationality_comparison as old_nc
from bias_data_provenance import MANUAL_TABLE, UK_IE, load_tsv, sha8
from bias_giantmidi_corpus import connect_manual, load_split, piece_list
from bias_nationality_comparison import EMPTY, TOTAL, UNMATCHED, check, read, source_frame, stop, tally
from bias_unmatched_check import NATIONALITY_MAP, md_table, pct
from stage1_composer_alignment import is_excluded
from stage1_r3_review import REVIEW_SHA, load_reviewed_map
from stage3_composer_master_r3 import MB_COLUMNS, build_mb_part

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
OLD_MASTER = BASE_DIR / "out" / "stage3_composer" / "composer_master.csv"
A2022_MASTER = BASE_DIR / "out" / "stage3_composer_authors2022" / "composer_master.csv"
NEW_MASTER = BASE_DIR / "out" / "stage3_composer_r3" / "composer_master.csv"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OLD_REPORT = BASE_DIR / "out" / "bias_chapter" / "nationality_comparison.md"
REVIEW = old_nc.REVIEW
OUT_FILE = BASE_DIR / "out" / "checks" / f"nationality_comparison_r3_{datetime.now().date().isoformat()}.md"  # v25: the report out/bias_chapter/nationality_comparison_r3.md (18d59edb) is kept as the one of 2026-11-30
REVIEW_R3 = BASE_DIR / "validation" / "manual_checked_vs_mb_review_r3.csv"  # new classification table (user 2026-11-19)
REVIEW_R3_SHA = "f3538764"  # 2026-12-04 (v27): confidence of row 12 low -> high (15d13127 before); 2026-12-04 (v26): last sentence of the note of row 12 deleted (36f4d981 before); 2026-12-04 (v25): row 12 (Martín Lazare) emigration or birthplace -> error by the author (1f8acdb3 before); 2026-12-03 (v21): note of Alba Rosa Viëtor (5730c937 before); 2026-11-30: row 38 (Wesly, Emile) uncertain -> emigration or birthplace by the author (84913f4c before); 2026-11-25: 12 rows changed after the web check (72a9d82d before; 4893f239 before 2026-11-20)
EXPECTED_CATEGORY_R3 = {"错误": 17, "移民或出生地": 73, "历史疆域": 31, "可能不是同一个人": 2, "存疑": 7}  # 2026-12-04: Lazare row (before: 16, 74, 31, 2, 7); 2026-11-30: Wesly row (before: 16, 73, 31, 2, 8); 2026-11-25 (2026-11-20: 19, 70, 31, 2, 8; before: 18, 70, 31, 4, 8)
EXPECTED_ERROR_CONFIDENCE_R3 = {"高": 14, "中": 3}  # 2026-11-25 (2026-11-20: 10, 9; before: 9, 9)
# rows in both tables whose cells the user changed (Gerald Tyrwhitt 2026-11-20; all 11 again 2026-11-25 after the web check)
CHANGED_IN_R3_TABLE = {"Alberto Williams", "Eduardo Souto", "Enrique Soro", "Eugène Lacroix", "Vinzenz Lachner", "Ede Poldini",
                       "Ata Ghavidel", "Jāzeps Vītols", "Ernest Bucalossi", "Gerald Tyrwhitt", "Gustav Saenger"}
CHANGED_IN_R3_TABLE = CHANGED_IN_R3_TABLE | {"Émile Wesly", "Martín Lazare"}  # 2026-11-30: row 38; 2026-12-04: row 12; both changed by the author (class and reason)
EXPECTED_MANUAL_R3 = {"nat": 1557, "agree": 1329, "disagree": 130}  # 2026-11-20, user estimate
# report before the 10 rejects of 2026-11-21 (the round before, with 70 rejects, compared against archive/review_r5_pre/,
# 736bf401). These rounds have no reject of the manually checked table, so the sections that use only that table must
# stay identical: 1, 4, 6.1 to 6.5 (the section-6 intro quotes the master's count of composers lifted to a country,
# which can change with the master), appendices A and B.
# Before: only section 4 against archive/review_r4_pre/ (43665477); until 2026-11-20 sections 2, 3, 4, 5 and 7 against
# archive/nationality_r3_pre/ (21965feb).
# 2026-11-25: the report before the web check of the classification table; only the classification changed, so every
# section that does not use it must stay identical: 1, 2, 3, 4, 5, 7 and appendix B (6 and appendix A carry the classes)
PREVIOUS_REPORT = BASE_DIR / "archive" / "web_check_pre_2026-11-25" / "nationality_comparison_r3.md"
PREVIOUS_REPORT_SHA = "ae9da0e7"
# 2026-11-21: composers with a nationality in the previous version; each source's drop must equal the number of this
# round's rejected keys whose MB composer had a nationality in the previous master
PREVIOUS_NAT_DEN = {"IMSLP": 2833, "MAESTRO": 44, "repro": 7459, "manual": 1557}
PREVIOUS_MASTER = BASE_DIR / "archive" / "review_r6_pre" / "composer_master.csv"
PREVIOUS_MASTER_SHA = "0940acdb"
PREVIOUS_REVIEW = BASE_DIR / "archive" / "review_r6_pre" / "stage1_r3_review.csv"
PREVIOUS_REVIEW_SHA = "76042586"
REVIEW_SOURCE = {"IMSLP": "imslp", "MAESTRO": None, "repro": "giantmidi", "manual": "manual_checked"}
SAME_SECTIONS = ["## 1. 人工核对表怎么连到 MB", "## 2. 主表：按作曲家数", "## 3. 副表：按行数", "## 4. 作者自己写的国籍", "## 5. 重叠",
                 "## 7. 和旧版比", "## 附录 B. 名字栏写成"]  # 2026-11-25 (before: 1, 4, 6.1 to 6.5, A, B against review_r6_pre)
# 2026-11-29 (author's decision of 2026-11-28): the MAESTRO row "Niccolo Paganini / Franz Liszt" is credited to Liszt, so
# MAESTRO has 43 composers (44 before). The report is now also compared with the frozen version of 2026-11-27
# (archive/frozen_2026-11-27/nationality_comparison_r3.md, 00b345ac): sections 1, 4, 6, appendices A and B must be identical;
# in sections 2, 3, 5 and 7 a line may differ only in MAESTRO cells (a table column headed MAESTRO or a row named MAESTRO)
# or, outside tables, only if both versions of the line mention MAESTRO. Sections 2, 3, 5 and 7 are no longer compared
# with the report before 2026-11-25.
FROZEN_REPORT_2026_11_27 = BASE_DIR / "archive" / "frozen_2026-11-27" / "nationality_comparison_r3.md"
FROZEN_REPORT_2026_11_27_SHA = "00b345ac"
SAME_SECTIONS_2026_11_29 = ["## 1. 人工核对表怎么连到 MB", "## 4. 作者自己写的国籍", "## 6. 人工核对表和 MB 不一致的分类", "## 附录 A.", "## 附录 B. 名字栏写成"]
MAESTRO_SECTIONS_2026_11_29 = ["## 2. 主表：按作曲家数", "## 3. 副表：按行数", "## 5. 重叠", "## 7. 和旧版比"]
MAESTRO_DROP_2026_11_29 = {"IMSLP": 0, "MAESTRO": 1, "repro": 0, "manual": 0}  # Paganini's MAESTRO key (MB nationality Italy)

FROZEN_REPORT_V7 = BASE_DIR / "archive" / "frozen_2026-11-30_v7" / "out" / "bias_chapter" / "nationality_comparison_r3.md"
FROZEN_REPORT_V7_SHA = "3e5eea5c"
WESLY_DIFF_2026_11_30 = {"## 0. 自检（对不上脚本会停）": 5, "## 2. 主表：按作曲家数": 11, "## 3. 副表：按行数（只作参考）": 2,
                         "## 5. 重叠（按 MB 作曲家 mb_gid）": 11, "## 6. 人工核对表和 MB 不一致的分类（附录 A 的 130 位）": 6,
                         "## 7. 和旧版比": 9, "## 附录 A. 人工核对表和 MB 不一致的完整名单（130 位）": 2}  # first run of 2026-11-30; every line read and found to follow from Wesly; 2026-12-04 (v25): section 6 4 -> 6 and appendix A 1 -> 2, Lazare
OLD_REPORT_SHA = "6ed4db4c"
NEW_MASTER_SHA = "1c9c6b27"  # 2026-11-30 after the Wesly reversal (324742b5 before); 2026-11-30 after the RDA change (62bf6292 on 2026-11-29); 2026-11-29 after the MAESTRO change (acaf0568 before); 2026-11-21 (0940acdb before the 10 rejects; 2a690e30 before the 70; 8b82291d before the 36)
EXPECTED_NEW_NAT_DEN = {"IMSLP": 2831, "MAESTRO": 43, "repro": 7455}  # 2026-11-30: Wesly reversal (before: 2830, 43, 7454); 2026-11-29: MAESTRO 44 -> 43;  # out/stage3_composer_r3/composer_master_report.md section 6 (before: 2833, 44, 7459; then 2852, 44, 7505; first: 2865, 44, 7527)
EXPECTED_NEW_USABLE = {"IMSLP": 3067, "MAESTRO": 43, "repro": 8113, "manual": 1625}  # 2026-11-30: Wesly reversal (before: 3066, 43, 8112, 1625); 2026-11-29: MAESTRO 44 -> 43;  # 2026-11-21 (before: 3069, 44, 8119, 1625; then 3088, 44, 8170, 1625; first: 3101, 44, 8192, 1626)
COUNTRIES = ["France", "Germany", "United States", "Italy", "Russia", "Poland"]
LABELS = old_nc.LABELS
SHORT = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "复现表", "manual": "人工核对表"}
UNCLASSIFIED = "未分类"
CAT_LABELS = {"not_connected": "名字没连上（只在旧版：名字栏写成 British 的那一行）", "no_mb": "没配上 MB（含 3 个非人名；这一版也含名字栏写成 British 的那一行）",
              "no_nat": "配上了但 MB 没有国籍", "unknown": "人工核对表写 unknown", "outside": "人工核对表的国籍在对照表外",
              "agree": "一致", "disagree": "不一致"}


def frame_from(m: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    """source_frame() of the old script, for a map already in memory."""
    m = m[m["method"] != "excluded_non_person"].copy()
    m["n"] = m["n_rows"].astype(int)
    m["usable"] = m["usable_for_corpus"] == "yes"
    check(m.loc[m["usable"], "mb_gid"].isin(master.index).all(), "有 usable 的 mb_gid 不在新总表里")
    m["nat"] = [master.at[g, "nationality_approx"] if u else "" for g, u in zip(m["mb_gid"], m["usable"])]
    return m


def diff_lines_by_head(new: str, old: str) -> dict:
    """Count, by the nearest section heading above, the lines of the new report that are not in the old one at the same
    place (difflib); the run-time and fingerprint lines of the header are excluded."""
    import difflib
    a, b = old.split(chr(10)), new.split(chr(10))
    out: dict = {}
    head = "(top)"
    heads_b = []
    for line in b:
        if line.startswith("## "):
            head = line
        heads_b.append(head)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        for j in range(j1, j2) if j2 > j1 else [j1 if j1 < len(b) else len(b) - 1]:
            if b[j].startswith("- 脚本：") or "SHA-256 前 8 位" in b[j] or "运行时间" in b[j]:
                continue
            out[heads_b[j]] = out.get(heads_b[j], 0) + 1
    return dict(sorted(out.items()))


def compare(man_all: pd.DataFrame, strict: dict) -> tuple[Counter, list[dict]]:
    """The categories of the old script's manual-vs-MB comparison (same order of tests)."""
    cats: Counter = Counter()
    disagree = []
    for rec in man_all.to_dict("records"):
        if not rec["connected"]:
            cats["not_connected"] += 1
        elif not rec["usable"]:
            cats["no_mb"] += 1
        elif rec["nat"] == "":
            cats["no_nat"] += 1
        elif rec["nationality"] == "unknown":
            cats["unknown"] += 1
        elif rec["nationality"] not in strict:
            cats["outside"] += 1
        elif rec["nat"] in strict[rec["nationality"]]:
            cats["agree"] += 1
        else:
            cats["disagree"] += 1
            disagree.append(rec)
    return cats, disagree


def british_wrong(man_all: pd.DataFrame) -> pd.DataFrame:
    return man_all[(man_all["nationality"] == "British") & man_all["usable"] & (man_all["nat"] != "") & ~man_all["nat"].isin(UK_IE)]


def load_review_r3(disagree: list[dict]) -> pd.DataFrame:
    """The new classification table, checked row by row against the current disagreements; indexed by composer_name."""
    check(REVIEW_R3.read_bytes()[:3] == b"\xef\xbb\xbf", "新分类表不是 utf-8-sig")
    check(sha8(REVIEW_R3) == REVIEW_R3_SHA, f"新分类表的指纹是 {sha8(REVIEW_R3)}，应是 {REVIEW_R3_SHA}")
    rev = read(REVIEW_R3)
    check(list(rev.columns) == old_nc.REVIEW_COLUMNS, f"新分类表的列是 {list(rev.columns)}")
    check(len(rev) == len(disagree) and rev["composer_name"].is_unique, f"新分类表 {len(rev)} 行，现在不一致的是 {len(disagree)} 位，或名字有重复")
    rev = rev.set_index("composer_name", drop=False)
    names = {d["composer_name"] for d in disagree}
    check(set(rev.index) == names, f"新分类表和附录 A 的名字不是一一对应：{sorted(set(rev.index) ^ names)}")
    for d in disagree:
        row = rev.loc[d["composer_name"]]
        check(row["manual_nationality"] == d["nationality"] and row["mb_nationality_approx"] == d["nat"], f"{d['composer_name']} 的国籍和附录 A 不同")
    check(dict(Counter(rev["category"])) == EXPECTED_CATEGORY_R3, f"新分类表的 category 计数 {dict(Counter(rev['category']))}，预期 {EXPECTED_CATEGORY_R3}")
    errors = rev[rev["category"] == "错误"]
    check(dict(Counter(errors["confidence"])) == EXPECTED_ERROR_CONFIDENCE_R3, f"错误的 confidence 计数 {dict(Counter(errors['confidence']))}")
    for col in ("era_entity", "modern_location", "follows_principle"):
        check(((rev[col] != "") == (rev["category"] == old_nc.HISTORY)).all(), f"新分类表的 {col} 不是只在历史疆域的行有值")
    follows = dict(Counter(rev.loc[rev["category"] == old_nc.HISTORY, "follows_principle"]))
    check(follows == old_nc.EXPECTED_FOLLOWS, f"新分类表的 follows_principle 计数 {follows}")
    return rev


def section(text: str, head: str) -> list[str]:
    body = text.split(head, 1)[1]
    return (head + body.split("\n## ", 1)[0]).rstrip("\n").split("\n")


def maestro_only_diff(new: list[str], old: list[str]) -> tuple[bool, int]:
    """2026-11-29: True if two versions of a section differ only in MAESTRO cells; also the number of differing lines."""
    if len(new) != len(old):
        return False, -1
    header: list[str] = []
    n_diff = 0
    for a, b in zip(new, old):
        is_row = a.startswith("|") and b.startswith("|")
        cells_a = [c.strip() for c in a.strip().strip("|").split("|")] if is_row else []
        cells_b = [c.strip() for c in b.strip().strip("|").split("|")] if is_row else []
        if not a.startswith("|"):
            header = []
        elif not header:
            header = cells_a  # first row of a table; the check below requires it to be unchanged or a MAESTRO-only change
        if a == b:
            continue
        n_diff += 1
        if is_row and len(cells_a) == len(cells_b):
            if cells_a[0] == cells_b[0] == "MAESTRO":
                continue
            bad = [i for i, (x, y) in enumerate(zip(cells_a, cells_b)) if x != y and not (i < len(header) and "MAESTRO" in header[i])]
            if bad:
                return False, n_diff
            continue
        if not is_row and "MAESTRO" in a and "MAESTRO" in b:
            continue
        return False, n_diff
    return True, n_diff


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"refused: {args.out} exists")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    strict = {k: v[0] for k, v in NATIONALITY_MAP.items()}

    # ---- inputs
    check(sha8(RAW_MANUAL) == old_nc.MANUAL_SHA and RAW_MANUAL.read_bytes() == MANUAL_TABLE.read_bytes(),
          "raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的那份不是逐字节相同")
    check(sha8(OLD_REPORT) == OLD_REPORT_SHA, f"旧报告的指纹不是 {OLD_REPORT_SHA}")
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, f"新总表的指纹不是 {NEW_MASTER_SHA}")
    manual = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda s: s.str.strip())
    check(list(manual.columns) == ["composer_name", "nationality", "birth", "death"] and len(manual) == 2786, "人工核对表的列或行数不对")
    check(manual["composer_name"].is_unique, "人工核对表的名字有重复，不能按名字比较新旧")

    # ======== old version, recomputed with the old script's functions and inputs
    old_master = read(OLD_MASTER).set_index("mb_gid")
    a_master = read(A2022_MASTER).set_index("mb_gid")
    old_frames = {"IMSLP": source_frame(STAGE1 / "composer_map_imslp.csv", old_master),
                  "MAESTRO": source_frame(STAGE1 / "composer_map_maestro.csv", old_master),
                  "repro": source_frame(STAGE1 / "composer_map_giantmidi.csv", old_master)}
    authors = read(STAGE1 / "composer_map_giantmidi_authors2022.csv").set_index("source_key", drop=False)
    bridge_keys = sorted(set(piece_list(load_split())["key"]))
    conn, steps = connect_manual(bridge_keys, manual)
    check(len(conn) == 2785 and steps == {"step1": 2779, "step2": 6}, "旧版的名字连接结果和旧脚本不同")
    rows = []
    for rec in manual.to_dict("records"):
        key = conn.get(rec["composer_name"], "")
        a = authors.loc[key] if key else None
        usable = bool(key) and a["usable_for_corpus"] == "yes"
        gid = a["mb_gid"] if usable else ""
        rows.append({**rec, "source_key": key, "connected": bool(key), "excluded": bool(key) and is_excluded(key), "usable": usable,
                     "mb_gid": gid, "nat": a_master.at[gid, "nationality_approx"] if usable else ""})
    old_man_all = pd.DataFrame(rows)
    old_frames["manual"] = old_man_all[~old_man_all["excluded"]].copy()
    old_keys = {s: tally(f, None) for s, f in old_frames.items()}
    old_rows = {s: tally(old_frames[s], "n") for s in ("IMSLP", "MAESTRO", "repro")}
    old_cats, old_disagree = compare(old_man_all, strict)
    check(dict(old_cats) == old_nc.EXPECTED_MANUAL_CATS, f"旧版人工核对表和 MB 的比较 {dict(old_cats)}，和旧脚本的断言不同")
    old_nat_den = {s: old_keys[s][TOTAL] - old_keys[s][EMPTY] - old_keys[s][UNMATCHED] for s in LABELS}
    # 2026-11-29: the old version's MAESTRO column is recomputed from the current MAESTRO map, which has 43 composers
    check(old_nat_den == {**old_nc.EXPECTED_NAT_DEN, "MAESTRO": 43}, f"旧版只算有国籍的分母 {old_nat_den}")
    review = old_nc.load_review(old_disagree)  # all checks of the old script on the classification table
    check(sha8(REVIEW) == "18fb56a6", "旧分类表的指纹变了")  # 2026-12-04 (v25): note of Martín Lazare points to the new table (a467898e before); 2026-12-03 (v21): note of Alba Rosa Viëtor, the same text as in the new table (c0074352 before)
    old_by_name = old_man_all.set_index("composer_name")

    # ======== new version
    new_master = read(NEW_MASTER).set_index("mb_gid")
    maps = {"IMSLP": load_reviewed_map("imslp")[0], "repro": load_reviewed_map("giantmidi")[0],
            "manual": load_reviewed_map("manual_checked")[0]}
    frames = {"IMSLP": frame_from(maps["IMSLP"], new_master),
              "MAESTRO": source_frame(STAGE1 / "composer_map_maestro.csv", new_master),
              "repro": frame_from(maps["repro"], new_master)}
    mm = maps["manual"]
    check(list(mm["source_key"]) == list(manual["composer_name"]), "人工核对表 r3 对照表的名字和原表不是逐行相同")
    usable_m = mm[mm["usable_for_corpus"] == "yes"]
    names = {g: (l, n, s) for g, l, n, s in zip(usable_m["mb_gid"], usable_m["mb_name_latin"], usable_m["mb_name"], usable_m["mb_sort_name"])}
    check(len(names) == len(usable_m), "人工核对表里有两个名字配到同一位 MB 作曲家")
    man_mb, man_info = build_mb_part(names, list(new_master.index))
    man_mb = man_mb.set_index("mb_gid")
    in_table = sorted(set(man_mb.index) & set(new_master.index))
    diff = {c: int((man_mb.loc[in_table, c].values != new_master.loc[in_table, c].values).sum()) for c in MB_COLUMNS}
    check(not any(diff.values()), f"人工核对表的作曲家，MB 的列和新总表不同：{diff}")
    for col in ["mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place"]:
        check((usable_m[col].values == man_mb.loc[usable_m["mb_gid"], col].values).all(), f"人工核对表 r3 对照表的 {col} 和库里不一致")
    rows = []
    for rec, (_, r) in zip(manual.to_dict("records"), mm.iterrows()):
        u = r["usable_for_corpus"] == "yes"
        rows.append({**rec, "source_key": r["source_split_key"], "connected": True, "excluded": r["method"] == "excluded_non_person",
                     "usable": u, "mb_gid": r["mb_gid"] if u else "", "nat": man_mb.at[r["mb_gid"], "nationality_approx"] if u else "",
                     "method": r["method"], "unmatched_reason": r["unmatched_reason"]})
    man_all = pd.DataFrame(rows)
    removed = man_all[man_all["excluded"]]
    check(not removed["usable"].any() and len(removed) == 3, "被排除的非人名不是 3 个，或其中有 usable 的")
    frames["manual"] = man_all[~man_all["excluded"]].copy()
    keys_tally = {s: tally(f, None) for s, f in frames.items()}
    rows_tally = {s: tally(frames[s], "n") for s in ("IMSLP", "MAESTRO", "repro")}
    cats, disagree = compare(man_all, strict)
    nat_den = {s: keys_tally[s][TOTAL] - keys_tally[s][EMPTY] - keys_tally[s][UNMATCHED] for s in LABELS}
    # 2026-11-21: the drop since the previous version equals this round's rejected keys whose MB composer had a nationality
    from stage1_r3_review import read_review
    check(sha8(PREVIOUS_MASTER) == PREVIOUS_MASTER_SHA and sha8(PREVIOUS_REVIEW) == PREVIOUS_REVIEW_SHA, "上一版总表或上一版复核修正表的指纹不对")
    prev_master = read(PREVIOUS_MASTER).set_index("mb_gid")
    review_now = read_review()
    prev_review_rows = len(pd.read_csv(PREVIOUS_REVIEW, dtype=str, keep_default_na=False, encoding="utf-8-sig"))
    round_rows = review_now.iloc[prev_review_rows:]
    round_nat = {s: int(sum(1 for _, x in round_rows.iterrows() if x["source"] == REVIEW_SOURCE[s] and x["action"] == "reject"
                            and x["mb_gid"] in prev_master.index and prev_master.at[x["mb_gid"], "nationality_approx"] != "")) for s in LABELS}
    for s in LABELS:
        check(nat_den[s] == PREVIOUS_NAT_DEN[s] - round_nat[s] - MAESTRO_DROP_2026_11_29[s],
              f"{s} 有国籍的作曲家 {nat_den[s]}，不等于上一版 {PREVIOUS_NAT_DEN[s]} 减这一轮 reject 里 MB 有国籍的 {round_nat[s]}")

    # ---- self-checks
    for s, n in EXPECTED_NEW_USABLE.items():
        check(int(frames[s]["usable"].sum()) == n, f"{s} usable {int(frames[s]['usable'].sum())}，预期 {n}")
    for s, n in EXPECTED_NEW_NAT_DEN.items():
        check(nat_den[s] == n, f"{s} 有国籍的作曲家 {nat_den[s]}，和新总表报告第 6 节的 {n} 不同")
    for s in LABELS:
        check(keys_tally[s][TOTAL] == old_keys[s][TOTAL], f"{s} 的分母新旧不同")
    check(keys_tally["MAESTRO"] == old_keys["MAESTRO"] and rows_tally["MAESTRO"] == old_rows["MAESTRO"], "MAESTRO 新旧不同")
    check(sum(cats.values()) == len(manual) == sum(old_cats.values()), "人工核对表比较的合计不是 2,786")

    # ---- old classification table, row by row
    new_by_name = man_all.set_index("composer_name")
    disagree_names = {d["composer_name"] for d in disagree}
    carried, dropped = [], []
    for name, rv in review.iterrows():
        o, n = old_by_name.loc[name], new_by_name.loc[name]
        if not n["usable"]:
            why = f"没配上了（r3：{n['method']}" + (f"，{n['unmatched_reason']}" if n["unmatched_reason"] else "") + "）"
        elif n["mb_gid"] != o["mb_gid"]:
            why = f"配到别人：旧 {a_master.at[o['mb_gid'], 'mb_name_latin']}（{a_master.at[o['mb_gid'], 'mb_birth_year']}-{a_master.at[o['mb_gid'], 'mb_death_year']}），新 {man_mb.at[n['mb_gid'], 'mb_name_latin']}（{man_mb.at[n['mb_gid'], 'mb_birth_year']}-{man_mb.at[n['mb_gid'], 'mb_death_year']}）"
        elif name not in disagree_names:
            why = f"现在一致了（MB 的国家 {n['nat'] or '（空）'}）"
        else:
            check(n["nat"] == rv["mb_nationality_approx"], f"{name} 配到同一位，MB 的国家却变了")
            carried.append(name)
            continue
        dropped.append([name, rv["manual_nationality"], rv["mb_nationality_approx"], rv["category"], why])
    new_only = [d for d in disagree if d["composer_name"] not in set(review.index)]
    check(len(carried) + len(new_only) == len(disagree), "沿用的加新出现的不等于现在不一致的人数")
    # the new classification table (user 2026-11-19): old table minus the dropped rows plus the new disagreements
    review_r3 = load_review_r3(disagree)
    rev_common = sorted(set(review.index) & set(review_r3.index))
    rev_only_old = sorted(set(review.index) - set(review_r3.index))
    rev_only_new = sorted(set(review_r3.index) - set(review.index))
    check(set(rev_common) == set(carried) and set(rev_only_old) == {x[0] for x in dropped} and set(rev_only_new) == {d["composer_name"] for d in new_only},
          "新分类表和旧分类表的差别，和\"沿用、列出、新出现\"的结果不同")
    cell_diff = (review.loc[rev_common, old_nc.REVIEW_COLUMNS].values != review_r3.loc[rev_common, old_nc.REVIEW_COLUMNS].values).any(axis=1)
    rev_changed = sorted(n for n, d in zip(rev_common, cell_diff) if d)
    check(set(rev_changed) == CHANGED_IN_R3_TABLE, f"新旧分类表都有的行里，内容不同的是 {rev_changed}，应只有 {sorted(CHANGED_IN_R3_TABLE)}")
    got_manual = {"nat": nat_den["manual"], "agree": cats["agree"], "disagree": cats["disagree"]}
    check(got_manual == EXPECTED_MANUAL_R3, f"人工核对表有国籍、一致、不一致是 {got_manual}，预期 {EXPECTED_MANUAL_R3}")
    cat_of = {name: review_r3.loc[name, ["category", "confidence", "follows_principle"]].tolist() for name in review_r3.index}

    # principle text with the numbers of the new table
    nm = new_master.reset_index()
    differs = nm[nm["nationality_approx"] != nm["mb_area"]]
    n_blank = int((differs["nationality_approx"] == "").sum())
    n_climb = len(differs) - n_blank
    check(set(differs.loc[differs["nationality_approx"] == "", "mb_area"]) == {"Europe"}, "留空的 area 不只是 Europe")
    examples = {"Wilhelm Posse": "Poland", "August Heinrich von Weyrauch": "Latvia", "Sergei Bortkiewicz": "Ukraine"}
    for name, nat in examples.items():
        hit = [d for d in disagree if d["composer_name"] == name]
        check(len(hit) == 1 and hit[0]["nat"] == nat, f"原则里的例子 {name} 不在本报告附录 A 里，或 MB 的国家不是 {nat}")
    hit = nm[nm["mb_name_latin"] == "Paolo Aretino"]
    check(len(hit) == 1 and hit.iloc[0][["mb_birth_year", "mb_death_year", "mb_area", "nationality_approx"]].tolist() == ["1508", "1584", "Venezia", "Italy"],
          "Paolo Aretino 的记录和原则里写的不同")
    principle = old_nc.PRINCIPLE.replace("（78 位）", f"（{n_climb} 位）").replace("（5 位）", f"（{n_blank} 位）").replace(
        "（见 out/bias_chapter/nationality_comparison.md 附录 A）", "（见本报告附录 A）")
    check(principle.count(f"（{n_climb} 位）") == 1 and "本报告附录 A" in principle, "原则的措辞替换没有生效")

    # ---- overlap
    gid_sets = {s: set(f.loc[f["usable"], "mb_gid"]) for s, f in frames.items()}
    M = gid_sets["manual"]
    repro_by_key = maps["repro"].set_index("source_key")
    m_usable = frames["manual"][frames["manual"]["usable"]]
    missing = m_usable[~m_usable["mb_gid"].isin(gid_sets["repro"])].copy()

    def status(key: str) -> str:
        if key not in repro_by_key.index:
            return "复现表里没有这个 key"
        row = repro_by_key.loc[key]
        if row["usable_for_corpus"] == "yes":
            return f"复现表有这个 key，配到另一位（{row['mb_name_latin']}）"
        return f"复现表有这个 key，没有 usable 的配对（{row['method']}）"

    missing["status"] = missing["source_key"].map(status)
    missing["mb_name"] = [man_mb.at[g, "mb_name_latin"] for g in missing["mb_gid"]]
    missing["years"] = [f"{man_mb.at[g, 'mb_birth_year']}-{man_mb.at[g, 'mb_death_year']}" for g in missing["mb_gid"]]
    missing = missing.sort_values("source_key")
    r = frames["repro"]
    r_u = r[r["usable"]].copy()
    r_u["in_manual"] = r_u["mb_gid"].isin(M)
    split_tally = {True: tally(r_u[r_u["in_manual"]], None), False: tally(r_u[~r_u["in_manual"]], None)}

    # bridge (old) vs direct (new) for the manual table
    ob = old_man_all.set_index("composer_name")
    same_gid = sum(1 for nme, n in new_by_name.iterrows() if n["usable"] and ob.at[nme, "usable"] and ob.at[nme, "mb_gid"] == n["mb_gid"])
    diff_gid = [nme for nme, n in new_by_name.iterrows() if n["usable"] and ob.at[nme, "usable"] and ob.at[nme, "mb_gid"] != n["mb_gid"]]
    only_old = [nme for nme, n in new_by_name.iterrows() if not n["usable"] and ob.at[nme, "usable"]]
    only_new = [nme for nme, n in new_by_name.iterrows() if n["usable"] and not ob.at[nme, "usable"]]

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 论文用的国籍对比表（r3 对照表）")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；"
      "**这份报告是论文用的国籍对比表**，旧版 out/bias_chapter/nationality_comparison.md 保留，只作比较。"
      "用户 2026-11-20 决定复核修正表再加 36 行 reject、新分类表去掉 Nils Larsen 并把 Gerald Tyrwhitt 改成\"错误\"；同一天又加 70 行 reject（IMSLP 19、复现表 51、人工核对表 0，"
      "来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅）；2026-11-21 再加 10 行 reject（IMSLP 3、复现表 7、人工核对表 0，来自 Wikidata 出生年核对后聊天里的 Claude 上 IMSLP 逐个查证的结果）。"
      "重跑后的这一版是论文用的最终版本，重新冻结。"
      "各节和旧版 out/bias_chapter/nationality_comparison.md 相同，另加第 7 节\"和旧版比\"。旧脚本和旧报告没有改动。"
      "依据用户 2026-11-18 下午的决定：论文里 GiantMIDI 这一侧只用两样，"
      "**GiantMIDI 候选表（2026 年复现）**（raw/full_music_pieces.tsv）和 **GiantMIDI 作者人工核对的作曲家表**（raw/composers_manually_checked.csv）。"
      f"作者候选表（2022）和 YouTube 匹配表不作为论文数字的来源。{old_nc.CAP_NEW}，按行数的数字只作参考。")
    w("")
    w(f"- 脚本：bias_nationality_comparison_r3.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。")
    w("- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map），国籍取自新总表 out/stage3_composer_r3/composer_master.csv"
      f"（SHA-256 前 8 位 {NEW_MASTER_SHA}）；MAESTRO 是现有的对照表；人工核对表是它自己直接对齐的结果"
      f"（composer_map_manual_checked_r3.csv 套用复核修正表；复核修正表 {REVIEW_SHA} 里人工核对表只有 1 行：Nils Larsen reject）。")
    w("- 国籍是 MB 的 nationality_approx（阶段 3 的规则），只用 usable_for_corpus = yes 的配对。人工核对表有一部分作曲家不在新总表里，"
      "他们的国籍用 stage3_composer_master_r3.py 的 build_mb_part 从 MB 取（规则和总表相同，只做 SELECT 查询）；也在总表里的，MB 的列和总表逐个相同。")
    w("- 旧版的数字没有从旧报告里抄，是用旧脚本的函数和旧输入（旧对照表、旧总表、作者候选表的桥）重新算的，并断言和旧脚本的计数相同。")
    w(f"- raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的 resources/composers_manually_checked.csv 逐字节相同（SHA-256 前 8 位 {old_nc.MANUAL_SHA}）[已核对]。")
    w("")
    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        ["usable 的作曲家 key（套用复核修正表后）", "；".join(f"{SHORT[s]} {EXPECTED_NEW_USABLE[s]:,}" for s in LABELS) + "，和预期相同"],
        ["IMSLP、MAESTRO、复现表有国籍的作曲家数，和新总表报告第 6 节", "；".join(f"{SHORT[s]} {nat_den[s]:,}" for s in ("IMSLP", "MAESTRO", "repro")) + "，相同"],
        ["各来源的分母（作曲家 key，排除非人名）", "和旧版相同：" + "；".join(f"{SHORT[s]} {keys_tally[s][TOTAL]:,}" for s in LABELS)],
        ["MAESTRO 的作曲家数和行数", "和旧版逐行相同"],
        ["人工核对表 r3 对照表的名字", f"和原表 {len(manual):,} 行逐行相同"],
        ["人工核对表的作曲家也在新总表里的，MB 的 14 列", f"{len(in_table):,} 位，逐个相同"],
        ["旧版重算：人工核对表和 MB 的比较、只算有国籍的分母、分类表的全部检查", "和旧脚本的断言相同"],
        ["第 4 节（作者自己写的国籍，只用原表）", "和旧报告第 4 节逐行相同"],
        ["新分类表", f"{len(review_r3)} 行，和附录 A 一一对应、国籍逐行相同，category 计数和预期相同；和旧分类表比：两表都有 {len(rev_common)} 行（其中 {len(rev_changed)} 行按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）改了，第 6.5 节；其余逐格相同），去掉 {len(rev_only_old)} 行，加上 {len(rev_only_new)} 行（第 6.3、6.4 节）"],
        ["人工核对表有国籍、一致、不一致", f"{nat_den['manual']:,}、{cats['agree']:,}、{cats['disagree']}，和预期相同"],
        ["第 1、4 节和附录 B，和 2026-11-25 改分类表之前的上一版报告（archive/web_check_pre_2026-11-25/nationality_comparison_r3.md，ae9da0e7）",
         "逐字相同（第 6 节和附录 A 写分类，随分类表变，不在比较范围里；第 2、3、5、7 节 2026-11-29 起只和 2026-11-27 的冻结版比，见下面 2026-11-29 一行）"],
        ["2026-11-20 按新数字改了的自检", "usable 3,101、44、8,192、1,626 → 3,088、44、8,170、1,625；有国籍 2,865、44、7,527 → 2,852、44、7,505；"
         "新分类表 category 计数（错误 18 → 19，其中高 9 → 10；可能不是同一个人 4 → 2）和指纹；新总表指纹；"
         "和上一版逐字相同的检查从第 2、3、4、5、7 节缩小到第 4 节（这次 reject 必然改变其余各节）；新旧分类表都有的行允许 Gerald Tyrwhitt 一行不同"],
        ["最后一轮（2026-11-20）按新数字改了的自检", "usable 3,088、44、8,170、1,625 → 3,069、44、8,119、1,625；有国籍 2,852、44、7,505 → 2,833、44、7,459；新总表指纹 2a690e30 → 0940acdb；"
         "上一版报告换成 archive/review_r5_pre/（736bf401），逐字相同的检查从第 4 节扩大到第 1、4 节、第 6.1 到 6.5 节和附录 A、B（这一轮人工核对表没有 reject，只用它的各节不该变）；"
         "人工核对表有国籍、一致、不一致（1,557、1,329、130）、新分类表和它的计数都不变"],
        ["有国籍的作曲家比上一版少的人数", "；".join(f"{SHORT[s]} {PREVIOUS_NAT_DEN[s]:,} → {nat_den[s]:,}（这一轮 reject 里 MB 有国籍的 {round_nat[s]} 个）" for s in LABELS) + "，正好相等"],
        ["2026-11-21 按新数字改了的自检", "usable 3,069、44、8,119、1,625 → 3,066、44、8,112、1,625；有国籍 2,833、44、7,459 → 2,830、44、7,454；新总表指纹 0940acdb → acaf0568；"
         "上一版报告换成 archive/review_r6_pre/（c36297d3），比较的各节不变；新加\"有国籍的人数比上一版少的，正好是这一轮 reject 里 MB 有国籍的 key 数\"一条"],
        ["2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt)",
         "MAESTRO usable and with a nationality 44 -> 43 (the old version's MAESTRO column is recomputed from the current MAESTRO map, so it is 43 too); "
         "master fingerprint acaf0568 -> 62bf6292; the drop since the previous version also subtracts Paganini's MAESTRO key; "
         "against the frozen report of 2026-11-27 (00b345ac): sections 1, 4, 6 and appendices A and B identical, sections 2, 3, 5 and 7 differ only in MAESTRO cells; "
         "sections 2, 3, 5 and 7 are no longer compared with the report before 2026-11-25"],
        ["2026-11-25 按新分类表改了的自检", "分类表 12 行按聊天里的 Claude 上网查证的结果改了 category、confidence、note（用户同意）：新分类表指纹 72a9d82d → 84913f4c；"
         "category 计数 错误 19 → 16（其中高 10 → 13、中 9 → 3）、移民或出生地 70 → 73；新旧分类表都有的行允许 11 行不同（以前只有 Gerald Tyrwhitt）；"
         "上一版报告换成 archive/web_check_pre_2026-11-25/（ae9da0e7），逐字相同的检查改成第 1、2、3、4、5、7 节和附录 B"],
    ]))
    w("")

    # ---- 1 how the manual table reaches MB
    w("## 1. 人工核对表怎么连到 MB")
    w("")
    w("1. **直接对齐（这一版）**：stage1_composer_alignment_r3.py 用人工核对表自己的名字和生卒年对齐 MB（名字按最后一个词拆成\"姓, 名\"，阶段 1 的规则加 r3 的两条规则），"
      "再套用复核修正表。不再借作者候选表（2022）的配对，符合 CLAUDE.md 第 3 节第 9 条。")
    w(f"2. 非人名：阶段 1 的 is_excluded 去掉 **{len(removed)}** 个，所以分母是 {len(manual):,} - {len(removed)} = **{keys_tally['manual'][TOTAL]:,}**（和旧版相同）：")
    w("")
    w(md_table(["人工核对表的名字", "拆成的 key", "nationality"], removed[["composer_name", "source_key", "nationality"]].values.tolist()))
    w("")
    brit = man_all[man_all["composer_name"] == "British"].iloc[0]
    w(f"3. 名字栏写成 \"British\" 的 1 行留在分母里，r3 对照表里是 {brit['method']}（unmatched_reason = {brit['unmatched_reason']}），算\"没配上 MB\"。原文见附录 B。")
    w("4. 和旧版（借作者候选表的桥）比，按人工核对表的名字逐个比：")
    w("")
    w(md_table(["情况", "人数"], [["两版都配上，同一位 MB 作曲家", f"{same_gid:,}"], ["两版都配上，不同的 MB 作曲家", len(diff_gid)],
                                  ["只有旧版配上", len(only_old)], ["只有这一版配上", len(only_new)],
                                  ["usable 合计", f"旧版 {int(old_frames['manual']['usable'].sum()):,}，这一版 {int(frames['manual']['usable'].sum()):,}"]]))
    w("")
    if diff_gid:
        w("两版配到不同 MB 作曲家的（全部）：")
        w("")
        w(md_table(["名字", "人工核对表的生卒年", "旧版", "这一版"],
                   [[nme, f"{new_by_name.at[nme, 'birth']}-{new_by_name.at[nme, 'death']}",
                     f"{a_master.at[ob.at[nme, 'mb_gid'], 'mb_name_latin']}（{a_master.at[ob.at[nme, 'mb_gid'], 'mb_birth_year']}-{a_master.at[ob.at[nme, 'mb_gid'], 'mb_death_year']}）",
                     f"{man_mb.at[new_by_name.at[nme, 'mb_gid'], 'mb_name_latin']}（{man_mb.at[new_by_name.at[nme, 'mb_gid'], 'mb_birth_year']}-{man_mb.at[new_by_name.at[nme, 'mb_gid'], 'mb_death_year']}）"]
                    for nme in diff_gid]))
        w("")
    if only_old:
        w("只有旧版配上的（全部）：")
        w("")
        w(md_table(["名字", "人工核对表的生卒年", "旧版配到", "这一版的 method"],
                   [[nme, f"{new_by_name.at[nme, 'birth']}-{new_by_name.at[nme, 'death']}",
                     f"{a_master.at[ob.at[nme, 'mb_gid'], 'mb_name_latin']}（{a_master.at[ob.at[nme, 'mb_gid'], 'mb_birth_year']}-{a_master.at[ob.at[nme, 'mb_gid'], 'mb_death_year']}）",
                     new_by_name.at[nme, "method"] + (f"，{new_by_name.at[nme, 'unmatched_reason']}" if new_by_name.at[nme, "unmatched_reason"] else "")]
                    for nme in only_old]))
        w("")

    # ---- 2 main table
    den = {s: keys_tally[s][TOTAL] for s in LABELS}
    w("## 2. 主表：按作曲家数")
    w("")
    w("分母（作曲家 key，排除非人名）：" + "；".join(f"{LABELS[s]} **{den[s]:,}**" for s in LABELS) + "。百分比都以各自的分母计算。"
      "排序按人工核对表的人数，其次按复现表的人数。\"没配上 MB\"包括 MB 里没有这个人、候选不唯一、alias 未核实、复核修正表 reject。")
    w("")
    named = sorted({k for t in keys_tally.values() for k in t} - {EMPTY, UNMATCHED, TOTAL},
                   key=lambda k: (-keys_tally["manual"].get(k, 0), -keys_tally["repro"].get(k, 0), k))

    def cell(t: dict[str, int], k: str, d: int) -> str:
        return f"{t.get(k, 0):,}（{pct(t.get(k, 0), d)}）"
    table = [[k] + [cell(keys_tally[s], k, den[s]) for s in LABELS] for k in named + [EMPTY, UNMATCHED]]
    table.append([TOTAL] + [f"{den[s]:,}" for s in LABELS])
    w(md_table(["nationality_approx"] + [LABELS[s] for s in LABELS], table))
    w("")
    w("**读这张表要注意：** 百分比的分母包括没配上 MB 的作曲家，而各来源没配上的比例差别很大（"
      + "、".join(f"{LABELS[s]} {pct(keys_tally[s][UNMATCHED], den[s])}" for s in LABELS)
      + "）。所以不同来源之间同一个国家的百分比，差别有一部分来自配上 MB 的比例不同，不全是选曲偏差。")
    w("**这张表和 2.1 的表要一起看：** 主表的分母包括没配上 MB 的作曲家，2.1 只算配上 MB 且有国籍的作曲家。"
      "2.1 的百分比不受各来源没配上比例的直接影响，但它只代表配上 MB 的作曲家：没配上的作曲家国籍可能不同，不能当作各来源全部作曲家的分布。")
    w("")
    w("### 2.1 只算有国籍的作曲家")
    w("")
    w("分母是各来源配上 MB 且 nationality_approx 有值的作曲家数：" + "；".join(f"{LABELS[s]} **{nat_den[s]:,}**" for s in LABELS)
      + "。百分比都以各自的分母计算，排序和主表相同。")
    w("")
    table = [[k] + [cell(keys_tally[s], k, nat_den[s]) for s in LABELS] for k in named]
    table.append(["合计（分母）"] + [f"{nat_den[s]:,}" for s in LABELS])
    w(md_table(["nationality_approx"] + [LABELS[s] for s in LABELS], table))
    w("")

    # ---- 3 rows table
    repro_all = maps["repro"]
    capped_all = repro_all[repro_all["n_rows"].astype(int) == 200]
    capped_ex = capped_all[capped_all["method"] == "excluded_non_person"]
    check(len(capped_all) == old_nc.EXPECTED_REPRO["capped"], "复现表恰好 200 行的 key 不是 88 个")
    den_r = {s: rows_tally[s][TOTAL] for s in rows_tally}
    w("## 3. 副表：按行数（只作参考）")
    w("")
    w(f"**复现表有 {len(capped_all)} 位作曲家被截在 200 行（其中 {len(capped_ex)} 个是非人名的 key：{'、'.join(capped_ex['source_key'])}，不计入下表），所以复现表的行数是下限，"
      "不代表作曲家的曲目多寡。**（这 88 位恰好 200 行，其中 87 位的 IMSLP 缓存页上有下一页的链接，见 data_provenance.md 第 6.1 节。）人工核对表没有行数，不列。分母（行，排除非人名）：" + "；".join(f"{LABELS[s]} {den_r[s]:,}" for s in den_r) + "。")
    w("")
    named_r = sorted({k for t in rows_tally.values() for k in t} - {EMPTY, UNMATCHED, TOTAL}, key=lambda k: (-rows_tally["repro"].get(k, 0), k))
    table = [[k] + [cell(rows_tally[s], k, den_r[s]) for s in rows_tally] for k in named_r + [EMPTY, UNMATCHED]]
    table.append([TOTAL] + [f"{den_r[s]:,}" for s in rows_tally])
    w(md_table(["nationality_approx", "IMSLP 行", "MAESTRO 行", "复现表行（下限）"], table))
    w("")

    # ---- 4 authors' own nationality (raw table only; must equal the old report)
    start4 = len(L)
    counts = manual["nationality"].value_counts()
    primary = {k: v[0] for k, v in strict.items()}
    merged: Counter = Counter()
    for nat, c in counts.items():
        if nat in primary:
            merged[primary[nat]] += int(c)
    w("## 4. 作者自己写的国籍")
    w("")
    in_map = int(sum(c for n, c in counts.items() if n in primary))
    out_map = {n: int(c) for n, c in counts.items() if n not in primary and n != "unknown"}
    w(f"人工核对表 nationality 列原样计数，全部 {len(manual):,} 行（包括第 1 节去掉的 {len(removed)} 个非人名和名字栏写成 British 的那一行）。"
      "\"换成的国家\"用 out/bias_chapter/unmatched_check.md C.2 节的严格对照表，一个形容词对应几个地区时取第一个（例如 British 取 United Kingdom）；\"换成国家后的人数\"是换成这个国家的全部形容词的人数之和。")
    w("")
    table = []
    for nat, c in counts.items():
        if nat == "unknown":
            continue
        if nat in primary:
            table.append([nat, f"{int(c):,}", pct(int(c), len(manual)), primary[nat], f"{merged[primary[nat]]:,}"])
        else:
            table.append([nat, f"{int(c):,}", pct(int(c), len(manual)), "（对照表外）", ""])
    table.append(["unknown", f"{int(counts['unknown']):,}", pct(int(counts["unknown"]), len(manual)), "（单列）", ""])
    table.append(["合计", f"{len(manual):,}", "100.00%", "", ""])
    w(md_table(["nationality（原样）", "人数", "占比", "换成的国家", "换成国家后的人数"], table))
    w("")
    w(f"对照表内 {in_map:,} 人，对照表外 {sum(out_map.values()):,} 人（{len(out_map)} 种取值），unknown {int(counts['unknown']):,} 人。")
    mine4 = "\n".join(L[start4:]).split("\n")
    old4 = section(OLD_REPORT.read_text(encoding="utf-8"), "## 4. 作者自己写的国籍")
    check(mine4 == old4, "第 4 节和旧报告第 4 节不是逐行相同")
    w("")

    # ---- 5 overlap
    w("## 5. 重叠（按 MB 作曲家 mb_gid）")
    w("")
    w("只算 usable 的配对，因为同一个人在不同年份的 key 拼写可能不同。**没配上 MB 的作曲家无法比较**："
      + "；".join(f"{LABELS[s]} {keys_tally[s][UNMATCHED]:,} 个 key" for s in ("IMSLP", "repro", "manual")) + "。")
    w("")
    table = []
    for s in ("IMSLP", "MAESTRO", "repro"):
        n_both = len(gid_sets[s] & M)
        table.append([LABELS[s], f"{len(gid_sets[s]):,}", f"{n_both:,}", pct(n_both, len(gid_sets[s]))])
    w(md_table(["来源", "usable 的 MB 作曲家", "其中在人工核对表里", "占比"], table))
    w("")
    n_m_r = len(M & gid_sets["repro"])
    w(f"人工核对表 usable 的 MB 作曲家 {len(M):,} 位：在复现表里 {n_m_r:,} 位（{pct(n_m_r, len(M))}），不在复现表里 **{len(M - gid_sets['repro'])}** 位，全部列在 5.2。")
    w("")
    w("### 5.1 主表里的复现表，按在不在人工核对表里拆开")
    w("")
    d_in, d_out = split_tally[True][TOTAL], split_tally[False][TOTAL]
    w(f"分母是复现表 usable 的 key（{len(r_u):,} 个）：在人工核对表里 **{d_in:,}** 个，不在 **{d_out:,}** 个。复现表没配上 MB 的 {keys_tally['repro'][UNMATCHED]:,} 个 key 判断不了在不在，单列一行，不计入这两列的分母。")
    w("")
    named_s = sorted((set(split_tally[True]) | set(split_tally[False])) - {EMPTY, UNMATCHED, TOTAL},
                     key=lambda k: (-split_tally[True].get(k, 0), -split_tally[False].get(k, 0), k))
    table = [[k, cell(split_tally[True], k, d_in), cell(split_tally[False], k, d_out)] for k in named_s + [EMPTY]]
    table.append([f"{TOTAL}", f"{d_in:,}", f"{d_out:,}"])
    table.append([f"（另）{UNMATCHED}，无法判断", f"{keys_tally['repro'][UNMATCHED]:,}", ""])
    w(md_table(["nationality_approx", "复现表：在人工核对表里", "复现表：不在人工核对表里"], table))
    w("")
    w(f"### 5.2 人工核对表 usable 的作曲家里，不在复现表里的 {len(missing)} 位（全部）")
    w("")
    w("\"拆成的 key\" 是人工核对表的名字按最后一个词拆成的\"姓, 名\"（r3 对照表的 source_split_key），用它在复现表里找同一个 key。")
    w("")
    w(md_table(["拆成的 key", "人工核对表的名字", "MB 名字", "MB 生卒年", "复现表里的情况"],
               missing[["source_key", "composer_name", "mb_name", "years", "status"]].values.tolist()))
    w("")

    # ---- 6 classification (new classification table, user 2026-11-19)
    n_rev = len(review)
    w(f"## 6. 人工核对表和 MB 不一致的分类（附录 A 的 {len(disagree)} 位）")
    w("")
    w(f"**分类的来历：** 新分类表 validation/manual_checked_vs_mb_review_r3.csv（SHA-256 前 8 位 {sha8(REVIEW_R3)}）。"
      f"它是旧分类表 validation/manual_checked_vs_mb_review.csv（SHA-256 前 8 位 {sha8(REVIEW)}，只有 Alba Rosa Viëtor 一格说明 2026-12-03 按来源更新、Martín Lazare 一格说明 2026-12-04 改成指向新分类表）去掉 {len(rev_only_old)} 行、加上 {len(rev_only_new)} 行，"
      f"两表都有的 {len(rev_common)} 行里，{len(rev_changed)} 行按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）改了（第 6.5 节），其余和旧分类表逐格相同。旧分类表的来历：{old_nc.REVIEW_ORIGIN}新加的 {len(rev_only_new)} 行也是聊天里的 Claude 判断，没有逐个查证。"
      "其中 Émile Wesly（2026-11-30）和 Martín Lazare（2026-12-04，移民或出生地改为错误，来源 Parent 1907）两行由作者改。2026-11-25 聊天里的 Claude 上网查证了 12 行，按查证结果改了 category、confidence、note（用户同意）（note 写\"已上网查证\"）：两表都有的 11 行见第 6.5 节，新加的 Nodar Gabunia 见第 6.4 节。")
    w("")
    w(f"**新旧分类表为什么不同：** 旧分类表对应旧版（借作者候选表的桥）的 {n_rev} 位不一致。这一版人工核对表直接对齐 MB 后，"
      f"其中 {len(rev_only_old)} 位不再是不一致（6.3 写明原因），另有 {len(rev_only_new)} 位新出现的不一致（6.4）；其余 {len(rev_common)} 位仍配到同一位 MB 作曲家、国籍仍不一致，分类照旧。"
      "\"同一位 MB 作曲家\"指旧版配到的 mb_gid 和这一版直接对齐配到的相同。")
    w("")
    w(f"**判断的原则（用户 2026-11-18 重申）：** {principle}")
    w("")
    w("原则里的人数按新总表重算：上溯到今天所属国家的 " + f"{n_climb} 位（旧版 78 位）、area 是 Europe 留空的 {n_blank} 位（旧版 5 位）；三个例子仍在本报告附录 A，MB 的国家没变；Paolo Aretino 的记录没变。")
    w("")
    w("### 6.1 按 category 计数")
    w("")
    cat_now = Counter(cat_of[d["composer_name"]][0] for d in disagree)
    conf_now = Counter(cat_of[d["composer_name"]][1] for d in disagree if cat_of[d["composer_name"]][0] == "错误")
    table = []
    for cat, n_old in old_nc.EXPECTED_CATEGORY.items():
        table.append([cat, n_old, cat_now.get(cat, 0), pct(cat_now.get(cat, 0), len(disagree))])
        if cat == "错误":
            table += [[f"其中 confidence {c}", v, conf_now.get(c, 0), pct(conf_now.get(c, 0), len(disagree))] for c, v in old_nc.EXPECTED_ERROR_CONFIDENCE.items()]
            table += [[f"其中 confidence {c}", 0, n, pct(n, len(disagree))] for c, n in conf_now.items() if c not in old_nc.EXPECTED_ERROR_CONFIDENCE]
    table.append([UNCLASSIFIED, "", cat_now.get(UNCLASSIFIED, 0), pct(cat_now.get(UNCLASSIFIED, 0), len(disagree))])
    table.append(["合计", n_rev, len(disagree), "100.00%"])
    check(sum(cat_now.values()) == len(disagree), "6.1 的合计不对")
    w(md_table(["category", f"旧分类表（{n_rev} 行）", f"新分类表（{len(review_r3)} 行）", f"占新分类表 {len(disagree)} 位的比例"], table))
    w("")
    hist = review_r3[review_r3["category"] == old_nc.HISTORY].reset_index(drop=True)
    w(f"### 6.2 {old_nc.HISTORY}（{len(hist)} 位）")
    w("")
    order = {k: i for i, k in enumerate(old_nc.EXPECTED_FOLLOWS)}
    hist["o"] = hist["follows_principle"].map(order)
    hist = hist.sort_values(["o", "composer_name"])
    w(md_table(["名字", "人工核对表的国籍", "MB 的国家", "era_entity", "modern_location", "follows_principle", "note"],
               hist[["composer_name", "manual_nationality", "mb_nationality_approx", "era_entity", "modern_location", "follows_principle", "note"]].values.tolist()))
    w("")
    w("按 follows_principle 计数：")
    w("")
    fol = Counter(hist["follows_principle"])
    w(md_table(["follows_principle", "旧分类表", "新分类表"], [[k, v, fol.get(k, 0)] for k, v in old_nc.EXPECTED_FOLLOWS.items()]
               + [["合计", old_nc.EXPECTED_CATEGORY[old_nc.HISTORY], len(hist)]]))
    w("")
    w(f"### 6.3 新分类表和旧分类表的差别：旧分类表有、新分类表去掉的 {len(dropped)} 行（全部）")
    w("")
    w(md_table(["名字", "人工核对表的国籍", "旧版 MB 的国家", "旧分类", "去掉的原因"], sorted(dropped, key=lambda x: (x[4][:4], x[0]))) if dropped else "没有。")
    w("")
    w(f"### 6.4 新分类表和旧分类表的差别：新分类表加上的 {len(new_only)} 行（全部）")
    w("")
    w("这几位是人工核对表直接对齐 MB 后新出现的不一致。category、confidence、note 是聊天里的 Claude 判断，没有逐个查证；其中 Nodar Gabunia 一行 2026-11-25 按聊天里的 Claude 上网查证的结果改了（用户同意）。")
    w("")

    def why_new(d: dict) -> str:
        o = old_by_name.loc[d["composer_name"]]
        if not o["usable"]:
            return "旧版没配上 MB"
        if o["mb_gid"] != d["mb_gid"]:
            return f"旧版配到另一位（{a_master.at[o['mb_gid'], 'mb_name_latin']}，{a_master.at[o['mb_gid'], 'nationality_approx'] or '没有国籍'}）"
        return "旧版配到同一位，比较结果是" + ("一致" if o["nat"] in strict.get(d["nationality"], []) else "其他类别")
    w(md_table(["MB 的 nationality_approx", "人工核对表的名字", "人工核对表的国籍", "人工核对表的生卒年", "MB 名字", "MB 生卒年", "旧版的情况", "category", "confidence", "note"],
               [[d["nat"], d["composer_name"], d["nationality"], f"{d['birth']}-{d['death']}", man_mb.at[d["mb_gid"], "mb_name_latin"],
                 f"{man_mb.at[d['mb_gid'], 'mb_birth_year']}-{man_mb.at[d['mb_gid'], 'mb_death_year']}", why_new(d)]
                + review_r3.loc[d["composer_name"], ["category", "confidence", "note"]].tolist()
                for d in sorted(new_only, key=lambda d: (d["nat"], d["composer_name"]))]) if new_only else "没有。")
    w("")

    w(f"### 6.5 新分类表里改了的行（{len(rev_changed)} 行，按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意））")
    w("")
    w(md_table(["名字", "旧分类表 category、confidence", "新分类表 category、confidence", "新分类表 note"],
               [[n, f"{review.at[n, 'category']}、{review.at[n, 'confidence']}", f"{review_r3.at[n, 'category']}、{review_r3.at[n, 'confidence']}", review_r3.at[n, "note"]]
                for n in rev_changed]) if rev_changed else "没有。")
    w("")

    # ---- 7 compared with the old version
    w("## 7. 和旧版比")
    w("")
    w("旧版是 out/bias_chapter/nationality_comparison.md（借作者候选表的桥、旧对照表、旧总表），这里的旧版数字是重算的（见开头）。分母（作曲家 key，排除非人名）两版相同。")
    w("")
    w("### 7.1 各来源有国籍的作曲家")
    w("")
    table = []
    for s in LABELS:
        table.append([LABELS[s], f"{den[s]:,}", f"{int(old_frames[s]['usable'].sum()):,} → {int(frames[s]['usable'].sum()):,}",
                      f"{old_nat_den[s]:,}（{pct(old_nat_den[s], den[s])}） → {nat_den[s]:,}（{pct(nat_den[s], den[s])}）"])
    w(md_table(["来源", "分母", "配上 MB（usable）的作曲家（旧 → 新）", "有国籍的作曲家（旧 → 新）"], table))
    w("")
    for title, dn_old, dn_new in (("占全部作曲家（主表的分母）", lambda s: den[s], lambda s: den[s]),
                                  ("占有国籍的作曲家（2.1 的分母）", lambda s: old_nat_den[s], lambda s: nat_den[s])):
        w(f"### 7.{2 if '全部' in title else 3} 六个国家的比例，{title}")
        w("")
        table = []
        for c in COUNTRIES:
            table.append([c] + [f"{old_keys[s].get(c, 0) / dn_old(s):.2%} → {keys_tally[s].get(c, 0) / dn_new(s):.2%}（{old_keys[s].get(c, 0):,} → {keys_tally[s].get(c, 0):,}）"
                                for s in LABELS])
        table.append(["分母"] + [f"{dn_old(s):,} → {dn_new(s):,}" for s in LABELS])
        w(md_table(["nationality_approx"] + [f"{LABELS[s]}（旧 → 新）" for s in LABELS], table))
        w("")
    w("### 7.4 人工核对表和 MB 的国籍比较")
    w("")
    w("口径和旧版附录 A 相同（严格对照表）。\"一致的比例\" = 一致 / (一致 + 不一致)，即两边都有可比的国籍的作曲家里一致的比例。")
    w("")
    table = [[CAT_LABELS[k], f"{old_cats.get(k, 0):,}", f"{cats.get(k, 0):,}"] for k in CAT_LABELS]
    table.append(["合计", f"{sum(old_cats.values()):,}", f"{sum(cats.values()):,}"])
    a0, d0, a1, d1 = old_cats["agree"], old_cats["disagree"], cats["agree"], cats["disagree"]
    table.append(["一致的比例", pct(a0, a0 + d0), pct(a1, a1 + d1)])
    w(md_table(["类别", "旧版", "这一版"], table))
    w("")
    bw_old, bw_new = british_wrong(old_man_all), british_wrong(man_all)
    bd_old = old_man_all[(old_man_all["nationality"] == "British") & old_man_all["usable"] & (old_man_all["nat"] != "")]
    bd_new = man_all[(man_all["nationality"] == "British") & man_all["usable"] & (man_all["nat"] != "")]
    w(f"### 7.5 人工核对表标 British、MB 不是英国或爱尔兰的")
    w("")
    w("\"英国或爱尔兰\" 指 nationality_approx 是 " + "、".join(sorted(UK_IE)) + "（和 data_provenance.md 的口径相同）。")
    w("")
    w(md_table(["", "旧版", "这一版"], [
        ["人工核对表标 British、配上 MB 且 MB 有国籍的", len(bd_old), len(bd_new)],
        ["其中 MB 不是英国或爱尔兰的", len(bw_old), len(bw_new)],
        ["占比", pct(len(bw_old), len(bd_old)), pct(len(bw_new), len(bd_new))]]))
    w("")
    gone, came = sorted(set(bw_old["composer_name"]) - set(bw_new["composer_name"])), sorted(set(bw_new["composer_name"]) - set(bw_old["composer_name"]))
    w(f"只在旧版里的 {len(gone)} 位：" + ("、".join(gone) if gone else "没有") + f"。只在这一版里的 {len(came)} 位：" + ("、".join(came) if came else "没有") + "。")
    w("")

    # ---- appendices
    disagree.sort(key=lambda d: (d["nat"], d["source_key"]))
    w(f"## 附录 A. 人工核对表和 MB 不一致的完整名单（{len(disagree)} 位）")
    w("")
    w("和 composer_master_report.md 第 5 节同一个口径（严格对照表）。按 MB 的国家排序，供逐个判断是错误还是移民；不一致不等于人工核对表错了。")
    w("最后三列 category、confidence、follows_principle 来自新分类表（来历见第 6 节）。")
    w("")
    w(md_table(["MB 的 nationality_approx", "人工核对表的名字", "人工核对表的国籍", "人工核对表的生卒年", "MB 名字", "MB 生卒年", "category", "confidence", "follows_principle"],
               [[d["nat"], d["composer_name"], d["nationality"], f"{d['birth']}-{d['death']}", man_mb.at[d["mb_gid"], "mb_name_latin"],
                 f"{man_mb.at[d['mb_gid'], 'mb_birth_year']}-{man_mb.at[d['mb_gid'], 'mb_death_year']}"] + cat_of[d["composer_name"]] for d in disagree]))
    w("")
    raw_lines = RAW_MANUAL.read_text(encoding="utf-8-sig").splitlines()
    hit = [(i, ln) for i, ln in enumerate(raw_lines, 1) if ln.split("\t")[0].strip() == "British"]
    check(len(hit) == 1, "名字栏写成 British 的行不是恰好 1 行")
    w("## 附录 B. 名字栏写成 \"British\" 的那一行（原文）")
    w("")
    w(f"raw/composers_manually_checked.csv 第 {hit[0][0]} 行（表头是第 1 行），tab 分隔：")
    w("")
    w("```")
    w(hit[0][1])
    w("```")
    w("")

    text = "\n".join(L) + "\n"
    # 2026-11-30: the author reversed the rejects of Wesly, Emile (IMSLP list and GiantMIDI re-run) and changed classification
    # row 38; the comparisons with the report before 2026-11-25 and with the frozen report of 2026-11-27 no longer hold.
    # Instead the report is compared with the frozen version of 2026-11-30 (archive/frozen_2026-11-30_v7/, 3e5eea5c): the
    # lines that differ must be exactly those listed in WESLY_DIFF_2026_11_30 (counted by section heading).
    check(sha8(FROZEN_REPORT_V7) == FROZEN_REPORT_V7_SHA, "2026-11-30: the frozen report of v7 changed")
    diff_by_head = diff_lines_by_head(text, FROZEN_REPORT_V7.read_text(encoding="utf-8"))
    print("2026-11-30: lines differing from the frozen report of v7, by section:", diff_by_head)
    check(diff_by_head == WESLY_DIFF_2026_11_30, f"2026-11-30: differences from the frozen report of v7 are {diff_by_head}")
    if False:  # checks before 2026-11-30, kept for the record
      check(sha8(PREVIOUS_REPORT) == PREVIOUS_REPORT_SHA, f"上一版报告的指纹不是 {PREVIOUS_REPORT_SHA}")
      previous = PREVIOUS_REPORT.read_text(encoding="utf-8")
    for head in (SAME_SECTIONS if False else []):
        if head in MAESTRO_SECTIONS_2026_11_29:  # 2026-11-29: the MAESTRO cells of these sections changed
            continue
        check(section(text, head) == section(previous, head), f"{head} 和上一版报告不是逐字相同")
    frozen = FROZEN_REPORT_2026_11_27.read_text(encoding="utf-8")
    for head in (SAME_SECTIONS_2026_11_29 if False else []):  # before 2026-11-30
        check(section(text, head) == section(frozen, head), f"2026-11-29: {head} differs from the frozen report of 2026-11-27")
    maestro_lines = {}
    for head in (MAESTRO_SECTIONS_2026_11_29 if False else []):  # before 2026-11-30
        ok, n_diff = maestro_only_diff(section(text, head), section(frozen, head))
        check(ok, f"2026-11-29: {head} differs from the frozen report of 2026-11-27 outside the MAESTRO cells")
        maestro_lines[head] = n_diff
    print("2026-11-29: lines differing only in MAESTRO cells:", maestro_lines)
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print("with nationality old", old_nat_den, "new", nat_den)
    print("cats old", dict(old_cats), "new", dict(cats))
    print("classification: carried", len(carried), "dropped", len(dropped), "new", len(new_only),
          "| bridge vs direct: same", same_gid, "diff", len(diff_gid), "only old", len(only_old), "only new", len(only_new))


if __name__ == "__main__":
    main()
