"""Purpose A: the r3 composer maps with the review table applied (user decision 2026-11-19).

The user accepted the r3 maps (stage1_composer_alignment_r3.py) together with validation/stage1_r3_review.csv.
This module is the one shared way to read them: stage3_composer_master_r3.py (B) and
bias_nationality_comparison_r3.py (C) both call load_reviewed_map(). No reviewed map is written to disk.

Read only: validation/stage1_r3_review.csv, the three r3 maps and the three r2 maps (out/stage1_composer/).
- reject: the key becomes unmatched (mb_ columns emptied, usable_for_corpus = no, confidence empty),
  method = unmatched_reason = r3_review_reject; r2_rule and r2_variant are kept to show which rule had proposed it.
  Since 2026-11-20 a reject may also hit a key that stage 1 already matched (not only a key accepted by the r3 rules):
  the key must be usable in the r3 map with the given gid. auto_method and auto_mb_gid keep the stage-1 result.
- accept: the key takes its r2 row (where it was accepted with the same gid), method = r3_review_accept,
  confidence = manual (stage 1 convention for a human decision), usable_for_corpus = yes.

The review table is a standard CSV (since 2026-11-19 the four evidence URLs that contain a comma are quoted, at the
user's request) and is read with the standard csv reader: every row must have exactly 6 fields, otherwise the script stops.
Run directly (python stage1_r3_review.py) to print the checks; it writes nothing.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"
REVIEW_FILE = BASE_DIR / "validation" / "stage1_r3_review.csv"
REVIEW_SHA = "0873bc2d"  # 119 rows since 2026-11-30, when the author reversed the two rejects of Wesly, Emile (validation/en/review_reversals.csv); 076255a0 with 121 rows since 2026-11-21 (76042586 with 111 rows; b052d3e4 with 41 rows; 4678022d with 5 rows; 0f822980 before the four URLs were quoted)
REVIEW_COLUMNS = ["source", "key", "mb_gid", "action", "reason", "evidence"]
R3_MAPS = {"imslp": STAGE1_DIR / "composer_map_imslp_r3.csv",
           "giantmidi": STAGE1_DIR / "composer_map_giantmidi_r3.csv",
           "manual_checked": STAGE1_DIR / "composer_map_manual_checked_r3.csv"}
R2_MAPS = {"imslp": STAGE1_DIR / "composer_map_imslp_r2.csv",
           "giantmidi": STAGE1_DIR / "composer_map_giantmidi_r2.csv",
           "manual_checked": STAGE1_DIR / "composer_map_manual_checked.csv"}
MB_COLUMNS = ["mb_artist_id", "mb_gid", "mb_name", "mb_name_latin", "mb_name_latin_source", "mb_sort_name",
              "mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place", "n_composer_works"]
# user's estimate (2026-11-19): usable keys and usable rows after the review table is applied
EXPECTED_USABLE = {"imslp": (3067, 26879), "giantmidi": (8113, 127214), "manual_checked": (1625, 1625)}  # 2026-11-30: Wesly reject reversed (before: 3066, 26877; 8112, 127208); 2026-11-21 (before: 3069, 26888; 8119, 127253; then 3088, 26927; 8170, 127445; first: 3101, 26992; 8192, 127559; 1626, 1626)
NEW_METHODS = {"r2_rule1", "r2_rule2", "r3_review_accept"}  # usable keys added by r3 (rules or review)
GID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def read_map(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def read_review() -> pd.DataFrame:
    """The review table, read as a standard CSV (exactly 6 fields per row)."""
    data = REVIEW_FILE.read_bytes()
    check(data[:3] == b"\xef\xbb\xbf", "复核修正表不是 utf-8-sig")
    check(sha8(REVIEW_FILE) == REVIEW_SHA, f"复核修正表的指纹是 {sha8(REVIEW_FILE)}，应是 {REVIEW_SHA}")
    rows = list(csv.reader(io.StringIO(data[3:].decode("utf-8"))))
    check(rows[0] == REVIEW_COLUMNS, f"复核修正表的列是 {rows[0]}")
    out = []
    for no, row in enumerate(rows[1:], 2):
        check(len(row) == 6, f"复核修正表第 {no} 行有 {len(row)} 列，应是 6 列")
        rec = dict(zip(REVIEW_COLUMNS, row))
        # evidence is an IMSLP URL or, since 2026-11-20, a text reference (e.g. a report section); a URL must be IMSLP's
        check(not rec["evidence"].startswith("http") or rec["evidence"].startswith("https://imslp.org/wiki/"), f"第 {no} 行的 evidence 是网址但不是 IMSLP 的：{rec['evidence']}")
        check(rec["source"] in R3_MAPS, f"第 {no} 行的 source 是 {rec['source']!r}")
        check(rec["action"] in ("accept", "reject"), f"第 {no} 行的 action 是 {rec['action']!r}")
        check(bool(GID.fullmatch(rec["mb_gid"])), f"第 {no} 行的 mb_gid 格式不对")
        out.append(rec)
    review = pd.DataFrame(out)
    check(not review.duplicated(["source", "key"]).any(), "复核修正表里同一个 key 出现了不止一次")
    return review


def load_reviewed_map(source: str) -> tuple[pd.DataFrame, list[dict]]:
    """The r3 map of one source with the review table applied, and one log line per review row of that source."""
    check(source in R3_MAPS, f"没有这个来源：{source}")
    r3, r2 = read_map(R3_MAPS[source]), read_map(R2_MAPS[source])
    check(r3["source_key"].is_unique and list(r3["source_key"]) == list(r2["source_key"]) and list(r3.columns) == list(r2.columns),
          f"{source} 的 r3 和 r2 对照表 key 或列不一致")
    review = read_review()
    review = review[review["source"] == source]
    pos = {k: i for i, k in enumerate(r3["source_key"])}
    out = r3.copy()
    log = []
    for rec in review.to_dict("records"):
        key, gid = rec["key"], rec["mb_gid"]
        check(key in pos, f"{source} 的 r3 对照表里没有 key {key!r}")
        i = pos[key]
        now, old = r3.iloc[i], r2.iloc[i]
        if rec["action"] == "reject":
            check(now["usable_for_corpus"] == "yes" and now["mb_gid"] == gid,
                  f"reject 的 {key!r} 现在不是 usable、配到 {gid}（method={now['method']}, gid={now['mb_gid']}）")
            for col in MB_COLUMNS:
                out.iat[i, out.columns.get_loc(col)] = ""
            for col, value in (("method", "r3_review_reject"), ("unmatched_reason", "r3_review_reject"),
                               ("confidence", ""), ("usable_for_corpus", "no")):
                out.iat[i, out.columns.get_loc(col)] = value
            state = f"{'r3 规则接受' if now['r2_rule'] else '阶段 1 配上'}（{now['method']}，{now['mb_name_latin']} {now['mb_birth_year']}-{now['mb_death_year']}）"
        else:
            check(now["r2_rule"] == "" and now["usable_for_corpus"] != "yes",
                  f"accept 的 {key!r} 现在已经是 r3 接受或 usable（method={now['method']}）")
            check(old["r2_rule"] != "" and old["usable_for_corpus"] == "yes" and old["mb_gid"] == gid,
                  f"accept 的 {key!r} 在 r2 里不是接受、配到 {gid}（method={old['method']}, gid={old['mb_gid']}）")
            new = old.copy()
            new["method"], new["confidence"], new["usable_for_corpus"] = "r3_review_accept", "manual", "yes"
            out.iloc[i] = new
            state = f"r3 不接受（{now['method']}），r2 接受（{old['method']}，{old['mb_name_latin']} {old['mb_birth_year']}-{old['mb_death_year']}）"
        log.append({**rec, "n_rows": now["n_rows"], "before": state})
    usable = out[out["usable_for_corpus"] == "yes"]
    check((usable["mb_gid"] != "").all(), f"{source} 套用后有 usable 但没有 gid 的行")
    added = usable[usable["method"].isin(NEW_METHODS)]
    shared = added["mb_gid"].map(usable["mb_gid"].value_counts()) > 1
    check(not shared.any(), f"{source} 套用后有新接受的 key 和同来源另一个 usable 的 key 配到同一位：{list(added.loc[shared, 'source_key'])}")
    got = (len(usable), int(usable["n_rows"].astype(int).sum()))
    check(got == EXPECTED_USABLE[source], f"{source} 套用后 usable {got[0]:,} 个、行 {got[1]:,}，预期 {EXPECTED_USABLE[source][0]:,}、{EXPECTED_USABLE[source][1]:,}")
    return out, log


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    review = read_review()
    print(f"review table {REVIEW_FILE.name} sha {REVIEW_SHA}; rows {len(review)}; columns {list(review.columns)}")
    for source in R3_MAPS:
        frame, log = load_reviewed_map(source)
        r3 = read_map(R3_MAPS[source])
        before = r3[r3["usable_for_corpus"] == "yes"]
        after = frame[frame["usable_for_corpus"] == "yes"]
        print(f"{source}: usable before {len(before):,} keys / {int(before['n_rows'].astype(int).sum()):,} rows; "
              f"after {len(after):,} / {int(after['n_rows'].astype(int).sum()):,}; methods {after['method'].isin(NEW_METHODS).sum()} new")
        for line in log:
            print(f"   {line['action']} {line['key']} ({line['n_rows']} rows) {line['mb_gid'][:8]} | before: {line['before']}")


if __name__ == "__main__":
    main()
