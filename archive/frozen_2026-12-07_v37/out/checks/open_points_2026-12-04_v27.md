# Round v27 (2026-12-04): numbers from before the Wesly reversal, the confidence column, the title page of Parent 1907

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-04_v27.md`, `out/checks/release_check_2026-12-04_v27.md`; search: `out/checks/stale_numbers_2026-12-04_v27.md`; table 7: `out/checks/table7_sourcing_v10_2026-12-04.md`.

## Step 0

HEAD was 8e8886e, the working tree clean, and all 713 rows of `archive/frozen_2026-12-04_v26/MANIFEST.csv` matched the project files. Backup before any change: `out/checks/backup_2026-12-04_v27/`.

## A. Done

Recounted from the per-composer table (and equal to nationality_merged_2026-12-04_v26.md): IMSLP piano list 96 of 2,794 (3.44%), GiantMIDI-Piano candidate list (2026) 247 of 7,273 (3.40%), GiantMIDI-Piano composer table 34 of 1,537 (2.21%), PBSCR 39 of 1,631 (2.39%); original labels 288, 889, 154, 164. METHODS lines 458 and 689 (of v26) changed accordingly. The bounded search found two more values from before the reversal, both changed: METHODS 525, 41.22% -> 41.23% (European composers of the IMSLP piano list with an MB birth year), and METHODS 688, 29.24% -> 29.25% (IMSLP composers matched). `out/checks/check_outward_numbers.py` covers all of these (69 statements; tried in a copy outside the project: 96 -> 95 stops it and make_release.py).

## B. Done

The definition is in METHODS 6.2 and in validation/en/README.md (translation tables). Martín Lazare: low -> high. Error rows: high 14, medium 3, low 0; all 130 rows: high 70 -> 71, medium 47, low 13 -> 12. The report of the classification was written again (`nationality_comparison_r3_2026-12-04_v27.md`); the five downstream scripts were run with the new fingerprints in a temporary folder: nothing differs from v26 but fingerprints and time.

## C. Stopped before changing the sources table

The title page is scan page n10. Printed: PARIS / LIBRAIRIE HACHETTE ET Cie / 79, BOULEVARD SAINT-GERMAIN, 79; no year is printed. A violet, blurred legal-deposit stamp on the page ends in what looks like "1907". The instruction was to stop if the page carries a year, so the 14 year notes still say "title page undated; year taken from the archive.org item record BSG_8QSUP1226_2." The pages are saved (`README_2026-12-04_v27.md`).

## What is left

| # | Point | Changes a number in release/? | Changes a statement the talk may use? |
|---|---|---|---|
| 1 | The year notes of Parent 1907 (14 rows): whether the stamp counts as a year on the title page, and the wording, for example "no year printed on the title page (scan n10); legal-deposit stamp, probably 1907" | no | no |
| 2 | The scan images (n209, n210, n25, n10) were not checked by the author | no | no |
| 3 | `validation/en/README.md` and METHODS (ninth round) say "title page is undated"; right for the printed text, see 1 | no | no |
| 4 | `external/sources_2026-11-30_table7/scripts/facts.py` quotes the withdrawn reason (files in external/ are not changed) | no | no |
| 5 | Talk references: C5, C7 and C9 are checked by the author; C3 and C6 are partly supported | no | yes, if C3, C5, C6, C7 or C9 is used |
| 6 | 48 rows of table 7 are partly supported (known, stated) | no | no |

## Seen in passing, not changed

None beyond the table above.
