"""Purpose A: compare PBSCR's own MB matching (2026-11-26) with the borrowed matching used until 2026-11-25.

Borrowed (old): the decoded PBSCR key looked up letter for letter in the reviewed r3 maps of the IMSLP list, then of the
GiantMIDI candidate list (2026 re-run) (stage1_r3_review.load_reviewed_map; usable keys only), as in bias_new_corpora.py
and bias_nationality_merged.py before 2026-11-26.
New: out/stage1_composer/composer_map_pbscr.csv with validation/pbscr_review.csv applied
(stage1_composer_alignment_pbscr.load_reviewed_pbscr).

Also checks that validation/pbscr_review.csv holds exactly the rejects implied by the frozen review table (a reject of the
IMSLP or GiantMIDI list whose key is a PBSCR key matched, before review, to the same MB entry).

Read only; no database, no network. Writes out/bias_chapter/pbscr_matching_compare.md and
out/bias_chapter/pbscr_new_only_for_review.csv (keys matched only by the new method and in neither the IMSLP list nor the
GiantMIDI re-run, for review by Claude (in chat)).
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from bias_unmatched_check import md_table
from stage1_composer_alignment import is_excluded
from stage1_composer_alignment_pbscr import OUT as PBSCR_MAP, load_reviewed_pbscr, read_map, read_review, sha8
from stage1_r3_review import REVIEW_FILE, load_reviewed_map

BASE = Path(__file__).resolve().parent
REPORT = BASE / "out" / "bias_chapter" / "pbscr_matching_compare.md"
REVIEW_CSV = BASE / "out" / "bias_chapter" / "pbscr_new_only_for_review.csv"
JUDGMENTS = BASE / "validation" / "pbscr_new_only_judgments.csv"
EXPECTED_KEYS = 3726


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def years(r) -> str:
    return f"{r['mb_birth_year']}-{r['mb_death_year']}" if r["mb_gid"] else ""


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raw = read_map()
    new = load_reviewed_pbscr()
    new = new[~new["source_key"].map(is_excluded)].reset_index(drop=True)
    raw = raw[~raw["source_key"].map(is_excluded)].set_index("source_key")
    check(len(new) == EXPECTED_KEYS, f"PBSCR keys {len(new)}")

    # 2026-11-27: every row of validation/pbscr_review.csv must come either from the frozen review table (same key, same
    # mb_gid, same action, list imslp or giantmidi) or from a "wrong" row of validation/pbscr_new_only_judgments.csv
    # (a reject of the key's current match); any other row stops the script. All implied rejects must be present.
    with open(REVIEW_FILE, encoding="utf-8-sig", newline="") as f:
        frozen = [r for r in csv.DictReader(f) if r["source"] in ("imslp", "giantmidi")]
    frozen_rows = {(r["key"], r["mb_gid"], r["action"]) for r in frozen}
    implied = {r["key"]: r["mb_gid"] for r in frozen if r["action"] == "reject" and r["key"] in raw.index
               and raw.loc[r["key"]]["usable_for_corpus"] == "yes" and raw.loc[r["key"]]["mb_gid"] == r["mb_gid"]}
    with open(JUDGMENTS, encoding="utf-8-sig", newline="") as f:
        wrong = {r["key"] for r in csv.DictReader(f) if r["judgement"] == "wrong"}
    review_rows = read_review()
    for r in review_rows:
        from_frozen = (r["key"], r["mb_gid"], r["action"]) in frozen_rows
        from_judgment = (r["action"] == "reject" and r["key"] in wrong and r["key"] in raw.index
                         and raw.loc[r["key"]]["mb_gid"] == r["mb_gid"])
        check(from_frozen or from_judgment, f"validation/pbscr_review.csv row for {r['key']!r} comes from neither source")
    got = {r["key"]: r["mb_gid"] for r in review_rows if r["action"] == "reject"}
    check(set(implied) <= set(got) and all(got[k] == g for k, g in implied.items()), f"implied rejects missing: {set(implied) - set(got)}")

    im, gm = load_reviewed_map("imslp")[0], load_reviewed_map("giantmidi")[0]
    im_keys, gm_keys = set(im["source_key"]), set(gm["source_key"])
    im_u = im[im["usable_for_corpus"] == "yes"].set_index("source_key")
    gm_u = gm[gm["usable_for_corpus"] == "yes"].set_index("source_key")

    rows, cls = [], Counter()
    for r in new.to_dict("records"):
        k = r["source_key"]
        old = im_u.loc[k] if k in im_u.index else (gm_u.loc[k] if k in gm_u.index else None)
        old_list = "IMSLP list" if k in im_u.index else ("GiantMIDI re-run" if k in gm_u.index else "")
        n_ok = r["usable_for_corpus"] == "yes"
        if n_ok and old is not None:
            c = "same MB entry" if r["mb_gid"] == old["mb_gid"] else "different MB entries"
        elif n_ok:
            c = "only the new method"
        elif old is not None:
            c = "only the borrowed method"
        else:
            c = "neither"
        cls[c] += 1
        if c in ("same MB entry", "neither"):
            continue
        rows.append({"class": c, "key": k, "in_imslp_list": "yes" if k in im_keys else "no", "in_giantmidi_rerun": "yes" if k in gm_keys else "no",
                     "new_mb_name": r["mb_name_latin"] if n_ok else "", "new_years": years(r) if n_ok else "",
                     "new_method": r["method"], "old_mb_name": old["mb_name_latin"] if old is not None else "",
                     "old_years": years(old) if old is not None else "", "old_method": f"{old['method']} ({old_list})" if old is not None else "",
                     "pbscr_works": r["n_rows"], "work_years": f"{r['src_year_first_min']}-{r['src_year_first_max']}" if r["src_year_first_min"] else "",
                     "new_mb_gid": r["mb_gid"], "new_mb_area": r["mb_area"], "new_n_composer_works": r["n_composer_works"],
                     "new_variant": r["r2_variant"]})
    check(sum(cls.values()) == EXPECTED_KEYS, "classes do not add up")
    old_usable = cls["same MB entry"] + cls["different MB entries"] + cls["only the borrowed method"]
    new_usable = cls["same MB entry"] + cls["different MB entries"] + cls["only the new method"]
    check(new_usable == int((new["usable_for_corpus"] == "yes").sum()), "new usable")
    check(old_usable == 1708, f"borrowed usable {old_usable}, new_corpora.md says 1,708")

    review = [x for x in rows if x["class"] == "only the new method" and x["in_imslp_list"] == "no" and x["in_giantmidi_rerun"] == "no"]
    cols = ["key", "pbscr_works", "work_years", "new_mb_name", "new_years", "new_mb_area", "new_n_composer_works", "new_method", "new_variant", "new_mb_gid"]
    with open(REVIEW_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols + ["judgement", "note"])
        for x in sorted(review, key=lambda x: x["key"]):
            w.writerow([x[c] for c in cols] + ["", ""])

    L: list[str] = []
    w = L.append
    w("# PBSCR full metadata: own MusicBrainz matching compared with the borrowed matching")
    w("")
    w("Purpose A (conference presentation and thesis corpus chapter). Read only; no database, no network.")
    w("")
    w(f"- Script: bias_pbscr_matching_compare.py (SHA-256 {sha8(Path(__file__))}), run {datetime.now():%Y-%m-%d %H:%M} (local time).")
    w(f"- New: {PBSCR_MAP.relative_to(BASE).as_posix()} ({sha8(PBSCR_MAP)}) with validation/pbscr_review.csv "
      f"({sha8(BASE / 'validation' / 'pbscr_review.csv')}, {len(review_rows)} rows: rejects and accepts) applied.")
    w("- Borrowed (used until 2026-11-25): the decoded key looked up in the reviewed r3 maps of the IMSLP solo piano list, then of the GiantMIDI candidate list (2026 re-run); usable keys only.")
    w(f"- Unit: PBSCR composer keys without the 3 non-person keys ({EXPECTED_KEYS:,}).")
    w("- Check: validation/pbscr_review.csv equals the rejects implied by the frozen review table (same key, same MB entry, PBSCR key usable before review).")
    w("")
    w("## 1. Counts")
    w("")
    w(md_table(["class", "keys"], [[c, f"{cls[c]:,}"] for c in ("same MB entry", "different MB entries", "only the new method", "only the borrowed method", "neither")]
               + [["total", f"{EXPECTED_KEYS:,}"]]))
    w("")
    w(f"Usable: new {new_usable:,} ({new_usable / EXPECTED_KEYS * 100:.2f}%), borrowed {old_usable:,} ({old_usable / EXPECTED_KEYS * 100:.2f}%).")
    w("")
    w("Only the new method, by whether the key is a key of the IMSLP list or the GiantMIDI re-run (any key, matched or not):")
    w("")
    on = Counter((x["in_imslp_list"], x["in_giantmidi_rerun"]) for x in rows if x["class"] == "only the new method")
    w(md_table(["in IMSLP list", "in GiantMIDI re-run", "keys"], [[a, b, n] for (a, b), n in sorted(on.items())]))
    w("")
    w("## 2. Every key that differs")
    w("")
    head = ["class", "key", "new: MB name", "new: years", "new: method", "borrowed: MB name", "borrowed: years", "borrowed: method", "PBSCR works", "work years"]
    w(md_table(head, [[x["class"], x["key"], x["new_mb_name"], x["new_years"], x["new_method"], x["old_mb_name"], x["old_years"], x["old_method"],
                       x["pbscr_works"], x["work_years"]] for x in sorted(rows, key=lambda x: (x["class"], x["key"]))]))
    w("")
    w(f"## 3. Keys for review ({len(review)}): only the new method, and in neither the IMSLP list nor the GiantMIDI re-run")
    w("")
    w(f"Also written to {REVIEW_CSV.relative_to(BASE).as_posix()} with empty judgement and note columns.")
    w("")
    w(md_table(["key", "PBSCR works", "work years", "MB name", "MB years", "MB area", "MB composer works", "method", "variant"],
               [[x[c] for c in cols[:-1]] for x in sorted(review, key=lambda x: x["key"])]))
    w("")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(dict(cls), "new usable", new_usable, "old usable", old_usable, "review", len(review), "on", dict(on))


if __name__ == "__main__":
    main()
