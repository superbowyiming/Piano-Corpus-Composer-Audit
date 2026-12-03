# Open points of round v20, handled in round v21 (2026-12-03)

Purpose A. Written by Claude Code. Parts A to F of the author's request; figures and release checks are in `out/checks/figures_check_2026-12-03_v21.md` and `out/checks/release_check_2026-12-03_v21.md`.

## Step 0

HEAD was cc44cc0, the working tree clean, and all 627 rows of `archive/frozen_2026-12-03_v20/MANIFEST.csv` (626 files, 1 removed) matched the project files. `external/sources_2026-12-03_manual/` did not exist. Backup before any change: `out/checks/backup_2026-12-03_v21/`.

## A. Scripts that overwrite existing files

| Script | Before | Now |
|---|---|---|
| `bias_unverified_sample.py` | wrote `out/bias_chapter/unverified_matches_sample.md` | writes `out/checks/unverified_matches_sample_<date>.md` |
| `bias_unmatched_audit.py` | wrote `out/bias_chapter/unmatched_audit.md` | writes `out/checks/unmatched_audit_<date>.md` |
| `stage1_composer_alignment_r2.py` | wrote into `out/stage1_composer/` | writes `out/checks/stage1_r2_<date>/` |
| `stage1_composer_alignment_r3.py` | wrote into `out/stage1_composer/` | writes `out/checks/stage1_r3_<date>/`; its fingerprint of the r2 script was brought up to date (3e5e57f0 to 43d766d5) |
| `stage2_acceptance_report.py` | wrote `out/stage2_work/acceptance_report_maestro.md` | writes `out/checks/acceptance_report_maestro_<date>.md`; new option --out |
| `out/checks/table7_round4_2026-11-30.py` | report wrote the v4 report; parts A and B38 write to tables | report writes `table7_sourcing_v4_rerun_<date>.md`; A and B38 refused |
| `out/checks/validation_names_2026-12-03_v18.py` | wrote its v18 report; two comparisons with files of v18 | writes `validation_names_<date>.md`; compares with the current files. Run: 0 differences (306 of 306 occurrences inside a name of the table) |

Not among the seven but changed for the same reason: `out/checks/table7_round5_2026-12-03.py` (report writes `table7_sourcing_v5_rerun_<date>.md`, part append refused), because the table it reads grew in part B.

Every script refuses the existing reports, tables and folders, also other existing files given with --out or --out-dir. Tried in a copy of the repository outside the project, without network: 11 refusals, all with exit code 1, and no file of the copy changed (checksum of paths, sizes and times before and after). The parts that write (stage2, round4 report, round5 report, validation_names) were then run in the copy; the old reports there stayed byte-identical. The long scripts with the database were not run.

The three scripts under `external/` cannot be changed; in `docs/SCRIPTS.md` they are marked **Do not run** with what they would overwrite. `bias_pbscr_matching_compare.py` is not changed; `docs/SCRIPTS.md` says that it is a record of the state of 2026-11-26 and stops because the number is 1,709 since the reversal of the Wesly rejects and 1,708 in new_corpora.md. docs/SCRIPTS.md now lists 97 scripts (70 current pipeline, 11 still cited, 16 historical).

## B. Morgan (row 120)

The Wikisource page *Woman of the Century*, article Maud Morgan (https://en.wikisource.org/wiki/Woman_of_the_Century/Maud_Morgan, HTTP 200, `external/sources_2026-12-03_table7b/pages/001_maud_morgan_wikisource.html`) says: "daughter of the famous organist, George Washbourne Morgan, who was born 9th April, 1822, in Gloucester, England, and settled in New York City in 1853". It supports both facts of the row (born in Gloucester; emigrated to the United States; the latter was already supported). Row 120: partly supported to supported. The year 1822 differs from the GiantMIDI-Piano composer table (1823); the judgement of the row says nothing about the year.

Places changed (80 to 81 supported, 49 to 48 partly supported, unless stated): README.md lines 18 and 146; results/README.md lines 16 and 75 (there also emigration or birthplace 54 to 55 in the counts over the supported rows only; 73 is unchanged); results/figures/README.md line 15; docs/METHODS.md 5.2, 6.2 and a new paragraph "Sixth round" in 4.7 (the numbers 80 and 49 in the paragraph "Fifth round" are the result of that round and stay); the summary, section 5; validation/en/README.md, new section "Sixth round" (those in "Fifth round" stay); the caption of figure 9; two expected values in `out/checks/check_supervisor_summary_numbers.py`. Where these sentences said "saved IMSLP and Wikipedia pages", they now name Wikisource too (also in the caption of figure 9 and in limitation 9 of METHODS). Table 7 itself does not change.

## C. Lazare (row 12)

| Address | Result |
|---|---|
| https://web.archive.org/web/2022/https://archive.org/stream/BSG_8QSUP1226_2 | HTTP 403, "This URL has been excluded from the Wayback Machine." |
| https://web.archive.org/web/2024/https://archive.org/download/musicsack-profiles-20240122/profiles.tar/100055288.html | HTTP 403, the same sentence |

The row keeps "no citable source yet"; line 867 of `validation/en/table7_classification_sources.csv` lists the 13 addresses asked in rounds v20 and v21 with their results. While writing it, a first version listed addresses of other rows too (the text "row 12" also matched "row 120" and "row 126"); the table was put back from the backup and the rows appended again.

## D. Note of Viëtor in the Chinese originals

`validation/manual_checked_vs_mb_review_r3.csv` line 126 and the earlier version `validation/manual_checked_vs_mb_review.csv` line 129 (both have an English copy that was updated in v20; both cells were equal before and are equal now). Column note:

- before: 记得是意大利出生、移居美国，不确定
- after: 生于意大利，移居美国；不确定；事实已对照 validation/en/table7_classification_sources.csv 第 562 到 565 行和第 863 到 864 行所列的来源核对（在意大利出生和移居美国都有来源支持）

One line differs in each file; the class, the confidence and every other row are the same bytes. Fingerprints: 5730c937 to 1f8acdb3 and c0074352 to a467898e. Scripts that compare these fingerprints were brought up to date: `bias_nationality_comparison_r3.py` (971a0289 to 93acf88e), `bias_nationality_merged.py`, `bias_imslp_nationality_2022.py`, `bias_imslp_page_dates.py`, `bias_authority_probe.py`, `bias_authority_links.py`. Run with the output elsewhere: the nationality comparison differs from the report in two lines (time and fingerprints), the merged nationality table is byte-identical, the other two differ in fingerprints and times. The reports in out/ were not written again; they name the fingerprint of the table at the time.

## E. Creators, IMSLP piano list

See `out/bias_chapter/brazil_category_creators_2026-12-03_v21.md`. 882 composers; 853 are among the 1,095 pages of round v20, 29 were asked from imslp.org (29 requests, all HTTP 200, 1.9 seconds apart on average; `external/sources_2026-12-03_brazil_creators_v21/`). Lucas-coelho 799 (90.59%); before 2020-05-13 123 (60 by Lucas-coelho), on that day 5 (5), after it 754 (734). Check: the numbers of round v20 (1,095 pages, 860 by Lucas-coelho) were found again from the saved answers.

## F. C5 and C7

`external/sources_2026-12-03_manual/` does not exist: both papers not supplied ("未提供"). C5 and C7 stay "not retrieved"; `docs/talk_references_2026-12-02.md` says so in the two rows of its summary table. `make_release.py` leaves that folder out of the sources index (SOURCES_NOT_INCLUDED), also when it is added later.
