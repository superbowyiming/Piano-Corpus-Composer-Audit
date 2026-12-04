# Open points of round v19, handled in round v20 (2026-12-03)

Purpose A. Written by Claude Code. Parts A to I of the author's request; figures and release checks are in `out/checks/figures_check_2026-12-03.md` and `out/checks/release_check_2026-12-03_v20.md`.

## Step 0

HEAD was cdf35d6 and the working tree clean; all 566 rows of `archive/frozen_2026-12-03_v19/MANIFEST.csv` (565 files, 1 removed) matched the project files. Backup before any change: `out/checks/backup_2026-12-03_v20/` (216 files).

## A. METHODS 8.2

"Percentages and averages in the tables and figures are computed" is now "Percentages, ratios and expected counts in the tables and figures are computed".

## B. Figure check

`out/checks/check_figures.py` is not bound to a round: it draws the figures again from the current tables, compares them with the files in `results/figures/` and checks values, texts and names. `--against DIR` also compares with another folder. Tried: it reported figure 9 while the figure still showed the old counts, and 0 problems after figure 9 was redrawn.

## C. Scripts that overwrite reviewed reports

`bias_imslp_nationality_2022.py` now writes `out/checks/imslp_nationality_2022_<date>.md` by default and refuses the path of the report of 2026-11-22 (deb35b66, unchanged).

Other scripts that would by default overwrite a reviewed or accepted file, found by running them in a copy of the repository. They are more than five, so they are listed and not changed:

| Script | File it overwrites | Result in the copy |
|---|---|---|
| `bias_unverified_sample.py` | `out/bias_chapter/unverified_matches_sample.md` | 70 lines replaced |
| `bias_unmatched_audit.py` | `out/bias_chapter/unmatched_audit.md` | one line (fingerprint, time) |
| `stage1_composer_alignment_r2.py` | the r2 maps and `stage1_r2_report.md` | runs through |
| `stage1_composer_alignment_r3.py` | the r3 maps and `stage1_r3_report.md` | runs through |
| `stage2_acceptance_report.py` | `out/stage2_work/acceptance_report_maestro.md` | one line |
| `external/sources_2026-11-30_table7b/scripts/build_sources_v2.py` | `validation/en/table7_classification_sources.csv`, `table7_author_corrections.csv` | cuts them back to round 2 |
| `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py` | `validation/en/table7_classification_sources.csv` | cuts it back to round 3 |
| `external/sources_2026-11-28/scripts/build_maps_wayback.py` | `validation/en/maps_prefixes_sources.csv` | same result |
| `out/checks/table7_round4_2026-11-30.py report` | `out/checks/table7_sourcing_v4_2026-11-30.md` | would write the state of the fifth round |
| `out/checks/validation_names_2026-12-03_v18.py` | `out/checks/validation_names_2026-12-03_v18.md` | overwritten once in this round by a check run and put back from the frozen set of v19 (identical); checked afterwards with the output elsewhere |

The scripts under `external/` may not be changed in this round in any case. These scripts stop before writing: `bias_era_year_mismatch.py`, `bias_risky_matches.py`, `bias_imslp_nationality_full.py`, `bias_pbscr_matching_compare.py` (1,709 against 1,708 in new_corpora.md), `bias_wikidata_birthcheck.py`, `external/sources_2026-11-30_table7/scripts/build_sources.py`.

## D. `bias_imslp_page_dates.py`

It stopped because it compared 14 frozen files with their fingerprints of 2026-11-21, 11 of which were changed later by commits 1f2fe7b, 00224e5, 8688f7e and 0aaca5d. None of these changes concerns what the script reads. It now has its own list of 15 input files, reads the saved answers, writes to `out/checks/` by default and refuses the old path. The rerun (`out/checks/imslp_page_dates_2026-12-03.md`) differs from the report of 2026-11-22 (6d809fc4, unchanged) only in lines with fingerprints and times and in the added table of fingerprints.

Other scripts that held its fingerprint: `bias_authority_probe.py` (9f9fc13e to 72bedf2e, the script is now ed24c1e7) and, because of that, `bias_authority_links.py` (626412dc to ed24c1e7, now 775db236). The reason is noted in each. All fingerprints in their lists `PREVIOUS` agree now; the scripts themselves were not run and still stop at the older list of frozen files.

## E. Table 7: the five rows without a source

See `out/checks/table7_sourcing_v5_2026-12-03.md`. Julius Benedict, Juan Morel Campos and Alba Rosa Viëtor are now supported, George Washbourne Morgan is partly supported, Martín Lazare stays without a source for "active in France". 130 rows: 80 supported, 49 partly, 0 contradicted, 1 without a source (before: 77, 48, 0, 5). Nothing contradicted; no class was changed. Table 7 itself is byte-identical.

## F. Knowledge as a basis

Searched in README.md, the texts that make_release.py writes, docs/ (without docs/history.md, the word-for-word record of old project notes in Chinese), results/README.md and validation/en/: no place gives knowledge as the basis of a judgement. The only hits are the file and folder names `knowledge_labels_*` and the word "acknowledge" in docs/talk_references_2026-12-02.md. Nothing was changed.

## G. Creators of the IMSLP category pages

See `out/bias_chapter/brazil_category_creators_2026-12-03.md` (not in results/ or release/).

1,095 category pages of composers of the GiantMIDI-Piano candidate list (re-created 2026) with Brazilian people, 1,095 requests, all HTTP 200, 1.9 seconds apart on average. 119 users; Lucas-coelho created 860 pages (78.54%), then Rafoio 58, Feduol 19, Caetano de Melo de Jesus 11, Rpatrocinio 5, and ElvisWashington, KGill, Keanur, Massenetique and Sousawelligton 4 each. Before 2020-05-13: 235 pages (75 by Lucas-coelho); on that day 5 (5); after it 855 (780). Check: 80 of the 80 pages saved on 2026-11-22 are among them, and 80 have the same time of the first revision. The creator of a page is not necessarily the uploader of the works.

## H. `bias_new_corpora.py` and `bias_new_corpora_step2.py`

They stopped because the MAPS prefix bk has five composers since 2026-11-29 and because their expected numbers were those of 2026-11-23. Both can be rerun now; the outputs of 2026-12-03 are `out/checks/new_corpora_2026-12-03.md`, `new_corpora_step2_2026-12-03.md` and the folders of the same names. Against the reports of 2026-11-23 and 2026-11-24 only two things change: MAPS (18 composers to 24, 158 pieces, 270 recordings) and Émile Wesly in the borrowed PBSCR matching (matched 1,708 to 1,709, MusicBrainz nationality 1,623 to 1,624, not matched 2,018 to 2,017). Every section that the tables and documents cite is identical (SMD; PBSCR category counts; E.2e selection rates; the columns of the 100 and 9 composers). The old reports and CSV files are unchanged. The documents mention "MAPS 18" and "MAESTRO 44" only as historical numbers of these reports, so they are not affected.

## I. docs/SCRIPTS.md

Rule: Current pipeline = called by make_results_tables.py, make_results_figures.py, make_release.py or the check scripts (directly or by import), or writer of a file they read; Produces reports still cited = not in the first group, report cited in results/, README.md, docs/METHODS.md, the summary or release/README.md; Historical = the rest. Each row now has its basis (file and line). 94 scripts: 68, 11 and 15 (v19: 90 scripts, 35, 42 and 13). Scripts that had been "not tried" were run in a copy of the repository outside the project, without network; results are in the column "Runs as it is". 22 remain "not tried": 21 that fetch from the network and `figures_inventory_2026-12-02_v16.py`, which needs the git history.

Moved (32; the four new scripts are not counted):

| Script | v19 | v20 | Basis |
|---|---|---|---|
| `out/checks/check_figures_2026-12-03_v18.py` | Current pipeline | Historical | not called, read or cited |
| `stage1_giantmidi_authors.py` | Produces reports still cited | Current pipeline | `composer_map_giantmidi_authors2022.csv` is read by `stage1_composer_alignment_r3.py`:66 |
| `external/sources_2026-11-28/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-28/scripts/fetch_wayback.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-28/scripts/parse_wayback.py` | Produces reports still cited | Current pipeline | imported by `external/sources_2026-11-28/scripts/build_maps_wayback.py`:13 |
| `external/sources_2026-11-28/scripts/build_maps_wayback.py` | Produces reports still cited | Current pipeline | `maps_prefixes_sources.csv` is read by `make_results_tables.py`:346 |
| `external/sources_2026-11-29/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/fetch_rda.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_probe.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_lookup.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_lookup2.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_lookup3.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_lookup4.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_records.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_records2.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30/scripts/lc_records3.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_ailau/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_docs/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_table7/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_table7/scripts/mb_query.py` | Produces reports still cited | Current pipeline | `mb_queries.json` is read by `external/sources_2026-11-30_table7/scripts/build_sources.py`:65 |
| `external/sources_2026-11-30_table7/scripts/facts.py` | Produces reports still cited | Current pipeline | imported by `external/sources_2026-11-30_table7/scripts/build_sources.py`:21 |
| `external/sources_2026-11-30_table7/scripts/build_sources.py` | Produces reports still cited | Current pipeline | `table7_classification_sources.csv` is read by `make_results_figures.py`:128 |
| `external/sources_2026-11-30_table7b/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_table7b/scripts/facts_v2.py` | Produces reports still cited | Current pipeline | imported by `external/sources_2026-11-30_table7b/scripts/build_sources_v2.py`:27 |
| `external/sources_2026-11-30_table7b/scripts/build_sources_v2.py` | Produces reports still cited | Current pipeline | `table7_classification_sources.csv` is read by `make_results_figures.py`:128 |
| `external/sources_2026-11-30_table7c/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
| `external/sources_2026-11-30_table7c/scripts/facts_v3.py` | Produces reports still cited | Current pipeline | imported by `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py`:21 |
| `external/sources_2026-11-30_table7c/scripts/mb_area_query.py` | Produces reports still cited | Current pipeline | `mb_area_queries.json` is read by `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py`:117 |
| `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py` | Produces reports still cited | Current pipeline | `table7_classification_sources.csv` is read by `make_results_figures.py`:128 |
| `out/checks/table7_round4_2026-11-30.py` | Produces reports still cited | Current pipeline | `table7_classification_sources.csv` is read by `make_results_figures.py`:128 |
| `external/sources_2026-12-02_names/scripts/fetch.py` | Produces reports still cited | Current pipeline | its manifest is read by `make_release.py`:294 |
