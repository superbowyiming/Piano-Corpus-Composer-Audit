# Round v26 (2026-12-04): downstream reruns, Lazare's last sentence, the index page, his confidence, files that quote the withdrawn reason

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-04_v26.md`, `out/checks/release_check_2026-12-04_v26.md`; sources: `out/checks/table7_sourcing_v9_2026-12-04.md`.

## Step 0

HEAD was 0d0000e, the working tree clean, and all 695 rows of `archive/frozen_2026-12-04_v25/MANIFEST.csv` matched the project files. Backup before any change: `out/checks/backup_2026-12-04_v26/`.

## A. Downstream scripts

| File | Read by (content) | Reports of these scripts, and who reads them |
|---|---|---|
| `out/bias_chapter/giantmidi_error_side.csv` | `make_results_tables.py` (number and names of the error rows), `out/checks/check_outward_numbers.py`; `external/sources_2026-11-30_table7/scripts/build_sources.py` (not to be run) | results/table7 and the check of table 11: `make_results_figures.py`, `check_supervisor_summary_numbers.py`, `check_figures.py` |
| `validation/en/manual_checked_vs_mb_review_r3.csv` | `make_results_tables.py`, `check_outward_numbers.py`, `make_release.py` (copy), `table7_round4` to `table7_round9`; `build_sources.py`, `build_sources_v2.py`, `build_sources_v3.py`, `mb_query.py` (external/, earlier rounds) | results/table7; `table7_sourcing_*.md` (read by `check_supervisor_summary_numbers.py`: v2 only) |
| `validation/manual_checked_vs_mb_review_r3.csv` | `bias_nationality_comparison_r3.py`, `table7_round8`, `table7_round9`, `build_sources.py`; fingerprint only: `bias_nationality_merged.py` (and through it `bias_authority_probe.py`, `bias_authority_links.py`), `bias_imslp_page_dates.py` and `bias_imslp_nationality_2022.py` (through `full.FROZEN`), `bias_imslp_nationality_full.py`, `bias_imslp_nationality_probe.py`, `bias_wikidata_probe.py` | `nationality_comparison_r3*.md`: `make_results_tables.py` (6.1, 7.4), `check_outward_numbers.py` (7.4), `bias_nationality_merged.py` (2.1) |
| `validation/en/table7_classification_sources.csv` | `make_results_figures.py` (caption of figure 9), `check_supervisor_summary_numbers.py`, `check_outward_numbers.py`, `table7_round4` to `table7_round9`, `make_release.py` (copy) | figure 9 |
| reports of the five scripts | `nationality_merged.md`, `nationality_merged_persons.csv`, `imslp_nationality_2022.md`, `imslp_page_dates.md`: `make_results_tables.py`; `nationality_merged_persons.csv` also `bias_era_periods.py`, `bias_era_sources.py`, `check_figures.py`, `nationality_by_source_2026-12-01.py`; `authority_probe.md`: `bias_authority_links.py` (fingerprint), `authority_links.md`: none | |

None of the five scripts uses the class, the confidence or the reason of a row. All five were rerun without network (only the local database allowed). Three needed an option to write elsewhere (`bias_nationality_merged.py`, `bias_authority_probe.py`, `bias_authority_links.py`: new dated file by default, existing files refused); the two authority scripts now compare the files with the current fingerprints (they stopped since 2026-11-25 on those of 2026-11-21).

| New report (out/checks/, `_2026-12-04_v26`) | Against the report read in v25 |
|---|---|
| nationality_merged.md | only the line with script fingerprint and time |
| nationality_merged_persons.csv | byte-identical |
| imslp_page_dates.md | fingerprints, time, and the table of input fingerprints added to the report in v20 |
| imslp_nationality_2022.md | fingerprints, time; MAESTRO 44 -> 43 in three lines (source list, self check, section 3.1), which is the decision of 2026-11-28 and not Lazare; the tables have used 43 since 2026-11-29 |
| authority_probe.md, authority_links.md | fingerprints and time only; saved responses unchanged |

`make_results_tables.py` reads the four new reports (and `nationality_comparison_r3_2026-12-04_v26.md` for the classes); all 18 tables came out byte-identical to v25 before part B. No number changed because of the row added to the side table.

## B. Done

The last sentence is deleted in the original, the English copy and the side table; lines 876 and 885 of the sources table are marked as deleted and kept. Counts with and without these two rows: 82, 48, 0, 0; of the 17 errors 7 and 10.

## C. Done

First page downloaded: scan page n25, printed page XVIII. Line on the image: "170 LAZARE (Martin) . . . . . . 1829-1897 . . . . . Belge." The same as in the OCR text.

## D. Not changed: there is no definition

No file defines the column confidence of the classification: not METHODS, results/README.md, validation/en/README.md (which only translates high, medium and low) nor CLAUDE.md or docs/history.md. (METHODS 3.x uses "confidence" for the matching, which is another column.) What can be seen is use: on 2026-11-25, rows of class error whose facts were checked online went from medium to high (Alberto Williams, Vinzenz Lachner, Ede Poldini, Gustav Saenger), while Eduardo Souto, Enrique Soro and Ernest Bucalossi stayed medium. That fits "how sure the class is", but is not a definition. Lazare stays low. "8 of the 17" counts 2020 Wikipedia pages with the label word, not confidence. The confidence counts are covered by `check_outward_numbers.py` (README and METHODS).

## E. Files that quote the withdrawn reason

| File | In release/ | Linked from README, METHODS or validation/en/README | Treatment |
|---|---|---|---|
| out/bias_chapter/judgement_sources_inventory.md | no | METHODS | note added |
| out/checks/table7_sourcing_v5_2026-12-03.md | no | METHODS, validation/en/README | note added |
| out/checks/table7_sourcing_v6_2026-12-03.md | no | METHODS, validation/en/README | note added |
| out/checks/table7_sourcing_v7_2026-12-04.md | no | METHODS, validation/en/README | note added |
| external/sources_2026-11-30_table7/scripts/facts.py | no | validation/en/README (named as the list of facts) | not changed: files in external/ are not changed |
| out/checks/open_points_2026-12-03_v20.md | no | no | not changed |
| out/checks/open_points_2026-12-04_v24.md | no | no | not changed |
| out/checks/table7_round7_2026-12-04.py | no | no (docs/SCRIPTS.md) | not changed |
| out/checks/table7_round8_2026-12-04.py | no | no (docs/SCRIPTS.md) | not changed |

## Found, not changed

- **METHODS 6.4 (line 458) and limitation 2 (line 689) still have the disagreements of the merged nationality from before the reversal of Émile Wesly (2026-11-30):** 95 of 2,793 (3.40%), 246 of 7,272 (3.38%), 38 of 1,630 (2.33%); on the original labels 287, 888, 154 and 163. `nationality_merged.md` (and its rerun) has 96 of 2,794 (3.44%), 247 of 7,273 (3.40%), 39 of 1,631 (2.39%); 288, 889, 154, 164. The GiantMIDI-Piano composer table (34 of 1,537, 2.21%) is right. "2.2 to 3.4%" in limitation 2 still holds. Outside A to E, so not changed; not covered by `check_outward_numbers.py`.

## Open

1. A definition of confidence for the classification and Lazare's value (D).
2. The METHODS numbers above.
3. The scan images n209, n210 and n25 were not checked by the author; that the title page is undated was seen in the OCR text only.
4. The reason says "settled in Brussels as a teacher"; the book is the only printed source for it.
5. Talk references: C5, C7 and C9 are checked by the author; C3 and C6 are partly supported.
