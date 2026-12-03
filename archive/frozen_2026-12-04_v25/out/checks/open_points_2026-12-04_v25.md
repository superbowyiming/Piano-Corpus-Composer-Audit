# Round v25 (2026-12-04): Martín Lazare changed to error, stale numbers, a check of the numbers in the files for outside readers

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-04_v25.md`, `out/checks/release_check_2026-12-04_v25.md`; search for old values: `out/checks/stale_numbers_2026-12-04_v25.md`; sources: `out/checks/table7_sourcing_v8_2026-12-04.md`, `external/sources_2026-12-04_lazare/README.md`.

## Step 0

HEAD was 46a58e7, the working tree clean, and all 672 rows of `archive/frozen_2026-12-04_v24/MANIFEST.csv` matched the project files. Backup before any change: `out/checks/backup_2026-12-04_v25/` (118 files).

## L. Done

- GiantMIDI-Piano composer table: Martín Lazare, French, 1829, 1897. MusicBrainz 8ddab03b: area Belgium, 1829-10-27 to 1897-08-06, Brussels. Both as expected.
- Source: the OCR text and the two scan pages were saved. The plain OCR file redirected to *.eu.archive.org (not an allowed domain, not followed); the OCR text was saved from the full-text page on archive.org. All six quoted sentences are in the original word for word (the OCR has "sacra" across a line break and a typographic apostrophe). Printed page 170 is scan page n209 (running head "170 - Lange (Notice)"); the entry ends on printed page 171, scan page n210. Volume 2 and Hachette are on the title page in the OCR text; the year 1907 is in the archive.org item metadata, not on the title page of the OCR text.
- Row 12 changed in `validation/manual_checked_vs_mb_review_r3.csv` and its English copy (class error, confidence low, which it already was and which is the lowest value of the column). In the earlier classification (`validation/manual_checked_vs_mb_review.csv` and its copy) the class is kept, because it is the record of 2026-11-18 used only for comparison, and the note points to the current table.
- `out/bias_chapter/giantmidi_error_side.csv` has a 17th row. `bias_nationality_comparison_r3.py` writes a new dated report by default and refuses existing files; the current classification is in `out/checks/nationality_comparison_r3_2026-12-04_v25.md`; it differs from the report of 2026-11-30 in the classification only (no nationality count changed). `out/bias_chapter/nationality_comparison_r3.md` was not rewritten.
- Counts as required: error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7; supported 82, partly 48, contradicted 0, unsourced 0; of the 17 errors 7 supported and 10 partly; emigration or birthplace, supported only, 55.

## A, B, C. Done

A: METHODS 6.2, 54 to 55. B: the list is in `out/checks/stale_numbers_2026-12-04_v25.md`; apart from 54, the numbers changed by L and the name of the frozen set, no stale number was found. C: `out/checks/check_outward_numbers.py`, run by `make_release.py` before release/ is rebuilt.

## Open

1. **The last sentence of the reason of row 12 counts as supported by the author's decision.** "Apart from his studies in Paris, no source found links him to France" is a statement about the search. In the rows of Eduardo Souto, Vinzenz Lachner, Ede Poldini and Gustav Saenger a statement of this kind is unclear. Judged the same way, row 12 would be partly supported, and the counts 81, 49, 0, 0 (errors 6 and 11).
2. **"Links him to France".** Some of his pieces were published in Paris (Schott, Heugel); read literally, the sentence does not cover that.
3. **The scan images were not checked by the author.** They were opened and read against the OCR text in this round.
4. **Index line "Belge".** Read in the OCR text only; the scan of the index page was not saved.
5. **Records that still quote the withdrawn reason** (dated reports and scripts of earlier rounds, kept as records): `out/bias_chapter/judgement_sources_inventory.md` line 140; `out/checks/open_points_2026-12-03_v20.md`, `open_points_2026-12-04_v24.md`; `out/checks/table7_sourcing_v5_2026-12-03.md`, `_v6_2026-12-03.md`, `_v7_2026-12-04.md`; `out/checks/table7_round7_2026-12-04.py`, `table7_round8_2026-12-04.py`; `external/sources_2026-11-30_table7/scripts/facts.py`.
6. **Fingerprints in scripts that were not rerun:** `bias_nationality_merged.py`, `bias_imslp_nationality_2022.py`, `bias_imslp_page_dates.py`, `bias_authority_probe.py` and `bias_authority_links.py` carry the new fingerprints; they were compiled, not run (nothing they compute uses the class of a row).
7. **Talk references:** C5, C7 and C9 are checked by the author; C3 and C6 are partly supported.
8. **Figure 10 and figure 9 numbers** are not in the new check, because they are not written in the text files; `out/checks/check_figures.py` recomputes them.
