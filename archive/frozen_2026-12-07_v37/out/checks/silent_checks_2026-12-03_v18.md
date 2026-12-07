# Checks that were skipped when a list name was not found (round v18, part A, 2026-12-03)

Purpose A. Written by hand from the code and the runs below.

## 0. Start of the round

`git rev-parse HEAD`: e2ae51909e11e03617e584db3a1a91889852efb7 (e2ae519). `git status --porcelain --untracked-files=all`: no output. All 529 files of archive/frozen_2026-12-03_v17/MANIFEST.csv have the SHA-256 given there.

## A1. The check in bias_era_sources.py (line numbers of commit e2ae519)

- What it checks: for each of the eight lists and six regions, the composers with a merged nationality, added up from out/bias_chapter/nationality_merged_persons.csv with 1/n weights, equal the column composers of results/table8_regions.csv, rows with nationality_source = merged (lines 158 to 169).
- Where it looks: t8 is keyed by (column list, column region) (line 160); the name of the list came from the script's own table TABLE8_NAME (lines 80 to 82).
- Why it was skipped: since v14 (2026-12-02) the list column of the results tables has the new names, TABLE8_NAME kept the old ones, and line 167 compared only `if (name, region) in t8`, without an else. Of the 48 cells only the 6 of SMD, whose name did not change, were still compared; with the name of SMD wrong as well, the old script ends with exit code 0 (tried in a temporary copy). Section 4 of the report nevertheless says the totals were checked for every list. The report itself was written on 2026-12-01, before the renaming, when all 48 cells were found; it was not run between v14 and this round.

## A2. Change

- bias_era_sources.py: TABLE8_NAME removed; the new name is LIST_RENAME[name] of make_results_tables.py, read with ast as in make_results_figures.py (line 84). It stops when a list is not in LIST_RENAME, when a row is missing in table 8, when a value differs, when fewer than 48 cells were compared, and when table 8 has other lists (lines 164 to 178); it prints the number of cells compared. The value is rounded with half_up.py, like table 8 (part C).

## A3. Other places

Searched: 87 tracked scripts (30,474 lines; archive/ and out/checks/backup_* left out) with an AST search for membership tests, `.get(`, `continue`/`pass`, and except handlers, then read by eye. Counted is a check that is keyed by a list name (or the script's own code of a list) and is not made, without any message, when the name is not found. There are 4 such places, so they were changed to stop.

| Place (e2ae519) | What it did | Now |
|---|---|---|
| make_results_tables.py:581 | table 5: counts and percentages compared with era_comparison.md section 2 only `if (list, group) in sec2` | lists of section 2 must be found; the lists that are not in it are named (NOT_IN_SEC2), any other list stops; every row of section 2 must have been compared |
| make_results_tables.py:891 | table 13: number of composers with a period compared only for names in EXPECTED_WITH_PERIOD | a list must be in EXPECTED_WITH_PERIOD or in NO_EXPECTED_PERIOD (MAESTRO, SMD, MAPS) |
| make_results_figures.py:369 | figure 4: the stop for a tie that reaches the last listed row was skipped when no 'Other' row of the list was found | stops unless exactly one 'Other' row is found |
| bias_imslp_nationality_2022.py:193 | number of composers with an IMSLP category compared only for codes in EXPECTED_HAS | a code must be in EXPECTED_HAS or in NO_PREVIOUS_HAS (the authors' 2022 list). Its fingerprint b5d27e56 -> 54ca475f, updated in bias_imslp_page_dates.py, which checks it |

Read and not counted:

- Fallbacks that skip no check: make_results_tables.py:267 (a value of a list column that is not in LIST_RENAME is written as it is, because these columns also hold samples and groups); make_results_tables.py:354 (a note that only SMD has); out/checks/check_figures_2026-12-03_v17.py:108-109 (a wrong name leads to a KeyError later).
- Lookups with an explicit other branch or message: bias_nationality_merged.py:377 (the report says that the list has no comparable table), bias_era_periods.py:147-160 (unknown list stops), make_results_tables.py FROM_PERSONS_* (other lists go through the full check).
- make_release.py:266 skips a folder by its folder name, as decided for v17.
- Except handlers: network errors (recorded in the manifest), text encodings, and pages that were not saved (external/sources_2026-11-30_table7/scripts/build_sources.py:150, 212, 216); none looks up a list name.

## A4. Runs

- `python bias_era_sources.py --out out/checks/era_sources_coverage_2026-12-03_v18.md`: "check against table8_regions.csv: 48 cells (8 lists x 6 regions) compared, all equal", exit code 0. Compared with out/bias_chapter/era_sources_coverage.md (736bf6b2, not overwritten): one line differs, line 5 (fingerprint of the script and time of the run: 7511f246, 2026-12-01 03:21 -> 281600be, 2026-12-03 15:58).
- Temporary copies (scratchpad, outside the project), each with one fault; the project scripts were not touched:

| Copy | Fault | Result |
|---|---|---|
| bias_era_sources.py | list name "IMSLP solo piano lists" | STOP: list 'IMSLP solo piano lists' is not in LIST_RENAME of make_results_tables.py; exit code 1 |
| bias_era_sources.py | new name "MAPS MUS parts" | STOP: MAPS: no merged row for 'MAPS MUS parts', 'Europe' in table8_regions.csv; exit code 1 |
| bias_era_sources.py | table 8 value 12 instead of 11 | STOP: SMD Europe: 11 differs from table8 (12); exit code 1 |
| bias_era_sources.py of e2ae519 | every name wrong | no message about the check, the report is written, exit code 0 |
| make_results_tables.py | SMD not in NOT_IN_SEC2 | STOP: table5 SMD: list neither in era_comparison.md section 2 nor in NOT_IN_SEC2; exit code 1 |
| make_results_tables.py | MAESTRO misspelt in section 2 | STOP: table5 MAESTRO before 1600: not found in era_comparison.md section 2; exit code 1 |
| make_results_tables.py | SMD not in NO_EXPECTED_PERIOD | STOP: table13 SMD: no expected number and not in NO_EXPECTED_PERIOD; exit code 1 |
| make_results_figures.py | no 'Other' row of MAESTRO | STOP: fig4: 0 'Other' rows for MAESTRO v3.0.0, expected 1; exit code 1 |

- bias_imslp_nationality_2022.py could not be run: it stops at the fingerprints of the files frozen on 2026-11-21 (as before this round). It compiles, and its new condition was evaluated for its five codes (all accepted) and for a wrong code (refused).
