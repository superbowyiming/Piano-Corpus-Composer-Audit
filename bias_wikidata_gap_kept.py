"""Purpose A: the usable matches whose Wikidata birth year is still more than 10 years from the MB birth year (2026-11-27).

Same logic as bias_wikidata_recount.py (birth check C on the final usable matches; the Wikidata birth year closest to MB;
saved response out/bias_chapter/wikidata_probe/main.json; no network, no database), but per key instead of counts.

Check: these keys must be exactly the 39 keys of out/bias_chapter/wikidata_birthcheck.md section 3.1 (state before review
round 4) minus the keys rejected in round 4 that are still in the review table (10 until 2026-11-30, 8 since the two rejects
of Wesly, Emile were reversed; rows of validation/stage1_r3_review.csv whose reason says the case was found
by the Wikidata birth-year check). Stops otherwise. Counts must equal the recount: IMSLP 5, GiantMIDI re-run 26 (4 and 25 before 2026-11-30).

Writes only out/bias_chapter/wikidata_gap_kept.csv (key, list, MB name, MB birth year, Wikidata birth year, gap, method).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from bias_nationality_comparison_r3 import NEW_MASTER, frame_from, read
from bias_wikidata_birthcheck import wd_year
from bias_wikidata_probe import RAW_DIR, normalize_p839, qid
from stage1_r3_review import REVIEW_FILE, load_reviewed_map

BASE = Path(__file__).resolve().parent
BIRTHCHECK = BASE / "out" / "bias_chapter" / "wikidata_birthcheck.md"
OUT = BASE / "out" / "bias_chapter" / "wikidata_gap_kept.csv"
LISTS = {"IMSLP": ("imslp", "IMSLP solo piano list", "IMSLP"), "repro": ("giantmidi", "GiantMIDI candidate list (2026 re-run)", "复现表")}
EXPECTED = {"IMSLP": 5, "repro": 26}  # 2026-11-30: Wesly, Emile kept again after the reversal (before: 4, 25)
N_REJECTED = 8  # round-4 rejects still in the review table (10 until 2026-11-30, when the two of Wesly were reversed)


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads((RAW_DIR / "main.json").read_text(encoding="utf-8"))
    item_p839, item_birth = defaultdict(set), defaultdict(set)
    for b in data["results"]["bindings"]:
        it = qid(b["item"]["value"])
        item_p839[it].add(b["imslp"]["value"])
        if "dob" in b and b["dob"]["type"] == "literal":
            y = wd_year(b["dob"]["value"])
            if y is not None:
                item_birth[it].add(y)
    key_items = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            key_items[normalize_p839(v)].add(it)
    master = read(NEW_MASTER).set_index("mb_gid")

    rows = []
    for name, (src, label, _) in LISTS.items():
        f = frame_from(load_reviewed_map(src)[0], master)
        u = f[f["usable"]]
        for key, gid, method in zip(u["source_key"], u["mb_gid"], u["method"]):
            wb = sorted({y for it in key_items.get(key, ()) for y in item_birth[it]})
            mb = master.at[gid, "mb_birth_year"]
            if not wb or not mb:
                continue
            best = min(wb, key=lambda y: (abs(y - int(mb)), y))
            if abs(best - int(mb)) > 10:
                rows.append({"key": key, "list": label, "mb_name": master.at[gid, "mb_name_latin"], "mb_birth_year": mb,
                             "wikidata_birth_year": best, "gap_years": abs(best - int(mb)), "method": method, "_list": name})
    for name, n in EXPECTED.items():
        got = sum(1 for r in rows if r["_list"] == name)
        if got != n:
            stop(f"{name}: {got} keys more than 10 years apart, recount says {n}")

    # the 39 keys of wikidata_birthcheck.md section 3.1, minus the round-4 rejects
    text = BIRTHCHECK.read_text(encoding="utf-8")
    sec = text[text.index("## 3.1 "):text.index("## 3.2 ")]
    listed = set()
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) > 3 and cells[0].isdigit():
            listed.add((cells[1], cells[2]))
    if len(listed) != 39:
        stop(f"wikidata_birthcheck.md section 3.1 has {len(listed)} keys, expected 39")
    src_label = {"imslp": "IMSLP", "giantmidi": "复现表"}
    with open(REVIEW_FILE, encoding="utf-8-sig", newline="") as fh:
        rejected = {(src_label[r["source"]], r["key"]) for r in csv.DictReader(fh)
                    if r["action"] == "reject" and r["source"] in src_label and "Wikidata" in r["reason"]}
    if len(rejected) != N_REJECTED or not rejected <= listed:
        stop(f"round-4 rejects: {len(rejected)}, all in section 3.1: {rejected <= listed}")
    kept = {(LISTS[r["_list"]][2], r["key"]) for r in rows}
    if kept != listed - rejected:
        stop(f"kept keys differ from 39 minus {N_REJECTED}: {kept ^ (listed - rejected)}")

    with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        cols = ["key", "list", "mb_name", "mb_birth_year", "wikidata_birth_year", "gap_years", "method"]
        w.writerow(cols)
        for r in sorted(rows, key=lambda r: (r["_list"], -r["gap_years"], r["key"])):
            w.writerow([r[c] for c in cols])
    print(f"kept keys {len(rows)} (IMSLP {EXPECTED['IMSLP']}, GiantMIDI re-run {EXPECTED['repro']}) = 39 listed - {N_REJECTED} rejected in round 4; wrote {OUT}")


if __name__ == "__main__":
    main()
