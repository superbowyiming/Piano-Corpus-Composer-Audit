"""Purpose A: the PBSCR full metadata matched to MusicBrainz on its own (2026-11-26).

Principle (user, 2026-11-18): each source is aligned to MB on its own, with the same rule functions, and gets its own map.
Until 2026-11-25 PBSCR borrowed the reviewed IMSLP and GiantMIDI maps; this script replaces that.

Keys: the top-level keys of raw/PBSCR_all_metadata.json, decoded like an IMSLP P839 value (URL decoding, underscores to
spaces, "Category:" removed; bias_wikidata_probe.normalize_p839). They are IMSLP composer category names, the same form
as the IMSLP list's Composer column, so the source is treated as an IMSLP-type source.

Years: PBSCR has the IMSLP work fields. For each work the year text is the first non-empty of "Year/Date of Composition",
"First Publication", "First Publication." (the same order as the IMSLP crawler's "Year/Date of Composition",
"First Publication", "Year of First Publication"; PBSCR has no "Year of First Publication" and spells part of the
publication fields with a trailing dot; its "Composition Year" always equals "Year/Date of Composition"). The work year is
stage 1's first_year of that text. So the IMSLP year rules apply unchanged:
  stage 1: resolve(key, indexes, "IMSLP") (imslp_url, sort_name, name, alias), apply_flags(..., "IMSLP")
           (alias confirmed by the work years; year conflict flagged);
  r3:      evaluate("IMSLP", ...) for keys not usable after stage 1 (rule 1, rule 2, IMSLP year check), block_duplicates.
No override applies to PBSCR. The manual review for PBSCR is validation/pbscr_review.csv, applied by load_reviewed_pbscr().

Self-check: resolve() does not depend on the years, so for every key that is also a key of the stage-1 IMSLP or GiantMIDI
map, match_step and auto_mb_gid must equal those maps (both use the same steps as source "IMSLP").

Reads: raw/PBSCR_all_metadata.json (read only), out/stage1_composer/composer_map_imslp.csv and composer_map_giantmidi.csv
(only for the self-check), the local MusicBrainz database (read-only session, closed).
Writes only: out/stage1_composer/composer_map_pbscr.csv (--out writes elsewhere for a test).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import psycopg2

from bias_wikidata_probe import normalize_p839
from stage1_composer_alignment import (
    DB_CONFIG,
    MAP_COLUMNS,
    apply_flags,
    assert_normalize_tests,
    build_indexes,
    fetch_mb_data,
    first_year,
    flip_comma_name,
    is_excluded,
    resolve,
    result_row,
    write_csv,
)
from stage1_composer_alignment_r3 import R2_COLUMNS, accepted_fields, block_duplicates, evaluate

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw" / "PBSCR_all_metadata.json"
RAW_SHA = "cc32a24d"
STAGE1 = BASE / "out" / "stage1_composer"
OUT = STAGE1 / "composer_map_pbscr.csv"
REVIEW = BASE / "validation" / "pbscr_review.csv"
REVIEW_COLUMNS = ["source", "key", "mb_gid", "action", "reason", "evidence"]
YEAR_FIELDS = ("Year/Date of Composition", "First Publication", "First Publication.")
EXPECTED = {"raw_keys": 3729, "excluded": 3, "keys": 3726, "works": 17785}
# set after the first run on 2026-11-26 (stop if a rerun differs)
EXPECTED_USABLE = {"before_review": 1762, "after_review": 1751}  # 1,751 with the first 11 rows (2026-11-26)
# 2026-11-27: one reject (Adams, Arthur; validation/pbscr_new_only_judgments.csv) and one accept (Szopski, Felicjan) added
EXPECTED_USABLE["after_review"] = 1751
# 2026-11-30: the reject of Wesly, Emile reversed by the author (validation/en/review_reversals.csv): 13 -> 12 rows, 1,751 -> 1,752
EXPECTED_USABLE["after_review"] = 1752
EXPECTED_REVIEW_ROWS = 12
FROZEN_REVIEW = BASE / "validation" / "stage1_r3_review.csv"
R2_MAPS = {"imslp": STAGE1 / "composer_map_imslp_r2.csv", "giantmidi": STAGE1 / "composer_map_giantmidi_r2.csv"}


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def work_year_text(fields: dict) -> str:
    return next((str(fields[f]) for f in YEAR_FIELDS if fields.get(f)), "")


def read_source() -> tuple[dict[str, int], dict[str, list[int]], int]:
    """decoded key -> number of works, decoded key -> work years, number of works with a year."""
    check(sha8(RAW) == RAW_SHA, f"{RAW.name} has fingerprint {sha8(RAW)}, expected {RAW_SHA}")
    data = json.loads(RAW.read_text(encoding="utf-8"))
    check(len(data) == EXPECTED["raw_keys"], f"PBSCR has {len(data)} keys")
    n_works: dict[str, int] = {}
    years: dict[str, list[int]] = {}
    dated = 0
    for raw_key, works in data.items():
        key = normalize_p839(raw_key)
        check(key not in n_works, f"two raw keys decode to {key!r}")
        n_works[key] = len(works)
        ys = [y for y in (first_year(work_year_text(f)) for f in works.values()) if y is not None]
        dated += len(ys)
        years[key] = ys
    check(sum(n_works.values()) == EXPECTED["works"], "number of works")
    return n_works, years, dated


def read_map(path: Path = OUT) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def read_review() -> list[dict]:
    data = REVIEW.read_bytes()
    check(data[:3] == b"\xef\xbb\xbf", f"{REVIEW.name} is not utf-8-sig")
    rows = list(csv.reader(io.StringIO(data[3:].decode("utf-8"))))
    check(rows[0] == REVIEW_COLUMNS, f"{REVIEW.name} columns {rows[0]}")
    out = []
    for no, r in enumerate(rows[1:], 2):
        check(len(r) == 6, f"{REVIEW.name} line {no} has {len(r)} fields")
        rec = dict(zip(REVIEW_COLUMNS, r))
        check(rec["source"] == "pbscr" and rec["action"] in ("reject", "accept"), f"{REVIEW.name} line {no}: source or action")
        out.append(rec)
    check(len({r["key"] for r in out}) == len(out), f"{REVIEW.name}: a key appears twice")
    return out


MB_COLUMNS = ["mb_artist_id", "mb_gid", "mb_name", "mb_name_latin", "mb_name_latin_source", "mb_sort_name",
              "mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place", "n_composer_works"]


def load_reviewed_pbscr() -> pd.DataFrame:
    """The PBSCR map with validation/pbscr_review.csv applied.

    reject: must hit a usable key with that gid; the key becomes unmatched (method review_reject).
    accept (2026-11-27): carries over an accept of the frozen review table. The evidence must name its row
    ("validation/stage1_r3_review.csv row N"); that row must be an accept of the same key and gid. The PBSCR key must not be
    usable now and no other usable PBSCR key may use the gid. The MB columns are taken from the r2 map row of the frozen
    accept's list (as stage1_r3_review.load_reviewed_map does); method review_accept, confidence manual."""
    m = read_map()
    review = read_review()
    check(len(review) == EXPECTED_REVIEW_ROWS, f"{REVIEW.name} has {len(review)} rows")
    pos = {k: i for i, k in enumerate(m["source_key"])}
    for rec in review:
        check(rec["key"] in pos, f"review key {rec['key']!r} not in the PBSCR map")
        i = pos[rec["key"]]
        if rec["action"] == "accept":
            mt = re.fullmatch(r"validation/stage1_r3_review\.csv row (\d+) \(header is row 1\)", rec["evidence"])
            check(bool(mt), f"accept {rec['key']!r}: evidence must name a row of the frozen review table")
            with open(FROZEN_REVIEW, encoding="utf-8-sig", newline="") as f:
                frozen = list(csv.DictReader(f))
            fr = frozen[int(mt.group(1)) - 2]
            check(fr["action"] == "accept" and fr["key"] == rec["key"] and fr["mb_gid"] == rec["mb_gid"] and fr["source"] in R2_MAPS,
                  f"accept {rec['key']!r}: the frozen row does not match")
            check(m.at[i, "usable_for_corpus"] != "yes", f"accept {rec['key']!r}: the key is already usable")
            check(not ((m["usable_for_corpus"] == "yes") & (m["mb_gid"] == rec["mb_gid"])).any(), f"accept {rec['key']!r}: gid used by another key")
            r2 = read_map(R2_MAPS[fr["source"]]).set_index("source_key")
            check(r2.at[rec["key"], "mb_gid"] == rec["mb_gid"] and r2.at[rec["key"], "usable_for_corpus"] == "yes", f"accept {rec['key']!r}: r2 row")
            for c in MB_COLUMNS:
                m.at[i, c] = r2.at[rec["key"], c]
            m.at[i, "method"], m.at[i, "match_step"] = "review_accept", "review_accept"
            m.at[i, "unmatched_reason"], m.at[i, "confidence"], m.at[i, "usable_for_corpus"] = "", "manual", "yes"
            continue
        check(m.at[i, "usable_for_corpus"] == "yes" and m.at[i, "mb_gid"] == rec["mb_gid"], f"review key {rec['key']!r} is not usable with {rec['mb_gid']}")
        for c in MB_COLUMNS:
            m.at[i, c] = ""
        m.at[i, "method"] = m.at[i, "unmatched_reason"] = "review_reject"
        m.at[i, "confidence"], m.at[i, "usable_for_corpus"] = "", "no"
    check(int((m["usable_for_corpus"] == "yes").sum()) == EXPECTED_USABLE["after_review"], "usable after review")
    return m


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    assert_normalize_tests()
    n_works, years, dated = read_source()
    excluded = [k for k in n_works if is_excluded(k)]
    check(len(excluded) == EXPECTED["excluded"] and len(n_works) - len(excluded) == EXPECTED["keys"], f"excluded {excluded}")
    print(f"PBSCR keys {len(n_works)}, excluded {excluded}, works {sum(n_works.values())}, works with a year {dated}, "
          f"keys with at least one year {sum(1 for k in n_works if years[k] and not is_excluded(k))}")

    link_ids, artists, aliases, imslp_urls = fetch_mb_data()
    indexes = build_indexes(artists, aliases, imslp_urls)
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.artist_type WHERE name = 'Person'")
        person = cur.fetchall()
        check(len(person) == 1, "artist_type Person is not unique")
        cur.execute("SELECT id FROM musicbrainz.artist WHERE type IS NOT NULL AND type <> %s", (person[0][0],))
        non_person = {int(r[0]) for r in cur.fetchall()}
        cur.close()
    finally:
        conn.close()

    rows, evaluations, pending, stage1_step = [], {}, {}, {}
    for key in sorted(n_works):
        result = resolve(key, indexes, "IMSLP")
        result["_src_years"] = years[key]
        apply_flags(result, "IMSLP")
        row = result_row(key, n_works[key], result)
        row.update({"r2_rule": "", "r2_variant": ""})
        stage1_step[key] = row["match_step"]
        if row["usable_for_corpus"] != "yes" and not is_excluded(key):
            src = {"birth": None, "death": None, "years": years[key], "n_rows": n_works[key]}
            evaluations[key] = evaluate("IMSLP", key, [key, flip_comma_name(key)], src, indexes, non_person)
            pending[key] = (row, src)
        rows.append(row)
    used: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["usable_for_corpus"] == "yes":
            used[str(row["mb_gid"])].append(row["source_key"])
    stage1_usable = sum(len(v) for v in used.values())
    block_duplicates(evaluations, used)
    for key, (row, src) in pending.items():
        if evaluations[key]["rule"]:
            accepted_fields(row, evaluations[key], "IMSLP", src)

    # self-check against the stage-1 maps of IMSLP and GiantMIDI (resolve does not depend on years)
    frame = pd.DataFrame(rows, columns=MAP_COLUMNS + R2_COLUMNS)
    n_cmp = 0
    for name in ("composer_map_imslp.csv", "composer_map_giantmidi.csv"):
        old = pd.read_csv(STAGE1 / name, dtype=str, keep_default_na=False, encoding="utf-8-sig").set_index("source_key")
        for key, gid in zip(frame["source_key"], frame["auto_mb_gid"]):
            if key in old.index and old.at[key, "override_decision"] == "":
                check((old.at[key, "match_step"], old.at[key, "auto_mb_gid"]) == (stage1_step[key], gid),
                      f"{key}: stage 1 differs from {name}")
                n_cmp += 1
    write_csv(args.out, rows, MAP_COLUMNS + R2_COLUMNS)
    back = read_map(args.out)
    usable = int((back["usable_for_corpus"] == "yes").sum())
    print(f"self-check: {n_cmp} key comparisons with the stage-1 IMSLP and GiantMIDI maps agree")
    print(f"stage 1 usable {stage1_usable}; r3 accepted {int((back['r2_rule'] != '').sum())} "
          f"({dict(Counter(back.loc[back['r2_rule'] != '', 'r2_rule']))}); usable {usable}")
    print("methods of usable keys:", dict(Counter(back.loc[back["usable_for_corpus"] == "yes", "method"])))
    print("unmatched reasons:", dict(Counter(back.loc[back["usable_for_corpus"] != "yes", "method"])))
    check(usable == EXPECTED_USABLE["before_review"], f"usable {usable}, expected {EXPECTED_USABLE['before_review']}")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
