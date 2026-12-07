# Project record

This file is for maintainers and for readers who want the details: the working record of the project (status, folders, scripts, sources and dates, names, fingerprints) and notes on the key findings. Everything below this paragraph was moved unchanged from `README.md` on 2026-12-06, when the README was rewritten for a general audience; only the heading "Notes on the findings" and the sentence that opens that section are new, and the name of the current frozen set is updated in each round (in "Current status", "Scripts" and "Fingerprints"); the targets of the links were changed to work from `docs/`, and half a sentence was added in "Reproducing". The commit ids of this repository were rewritten on 2026-12-07 (the Claude co-author lines were removed from the commit messages); the commit ids in the files for outside readers (this file, the README, `docs/` and `release/`) now give the new ids, while earlier files such as those in `archive/` and `out/` keep the old ids; `docs/commit_map_2026-12-06.csv` gives the new id for each old one.

Start here: [release/README.md](../release/README.md)

Index of all scripts: [docs/SCRIPTS.md](SCRIPTS.md)

## About this repository

This repository aligns the composers of several piano corpora and reference lists to MusicBrainz: the IMSLP piano list (For piano category), the GiantMIDI-Piano candidate list (re-created 2026), the GiantMIDI-Piano candidate list (authors' 2022 release), the GiantMIDI-Piano composer table, MAESTRO v3.0.0, SMD, the MAPS MUS part, the PBSCR IMSLP piano metadata and the PBSCR 100-composer labelled set. After this paragraph they are called the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the authors' 2022 candidate list, the GiantMIDI-Piano composer table, MAESTRO, SMD, MAPS MUS, the PBSCR metadata and PBSCR 100; what each one is and where it comes from is under "Data sources and licences" below. The aim is to see how the composers in each corpus are distributed by nationality and by birth year, and how those distributions were produced by the way each corpus was selected. It is part of a PhD research project; the matching is designed to be auditable, so every value can be traced to MusicBrainz or to the source list.

## Notes on the findings

The key findings as they were written in the README before 2026-12-06, with the details that the shorter README leaves out: how the table 7 reasons were checked, the world regions and era, Vladimir Horowitz in MAESTRO, the merged nationality, and the coverage of the four main lists.

- Only 29.3% of the 10,485 composers in the IMSLP piano list could be matched to MusicBrainz, and the rate rises from 19.3% for composers with one work in the list to 67.6% for those with 100 works or more (tables 1 and 3).
- MusicBrainz gives a nationality for 2,831 of the 10,485 composers in the IMSLP piano list and IMSLP nationality categories for 8,292 (table 15); the two are different databases and are reported side by side. Brazil is 1.4% of composers with a MusicBrainz nationality, and 10.5% of composers with a merged nationality, fourth after the United States, France and Germany (table 2); Brazilian people are 10.51% of the composers with an IMSLP nationality category (weighted 1/n; table 4).
- Brazilian people make up 1.3% of the composers with an IMSLP nationality category in the authors' 2022 candidate list but 5.0% in the GiantMIDI-Piano candidate list (2026), where 82.8% of them are not in the authors' 2022 candidate list; of the 190 Brazilian composers in the authors' 2022 candidate list, 33 (17.4%) entered the GiantMIDI-Piano composer table (the list of 2,786 composers that the GiantMIDI-Piano authors describe as manually checked), against at most 16.8% of all composers with a category (table 4).
- Only 1 of the 43 MAESTRO composers was born in 1900 or later (table 5).
- PBSCR 100 takes 2.7% of the 3,726 composers in the PBSCR metadata, but 8.8% of the composers in the IMSLP nationality category Russian people and 4.6% of those in German people, against 0.9% of those in American people and none of the 14 composers in Brazilian people (table 6); the authors chose the list by the total amount of bootleg score data available on IMSLP ([`docs/METHODS.md`](METHODS.md), section 3.7).
- Of the 130 composers whose nationality in the GiantMIDI-Piano composer table disagrees with MusicBrainz, 17 were classified as errors in that list (for example Johannes Brahms and Francis Poulenc listed as British); the facts stated in the reasons were checked against saved pages of IMSLP, Wikipedia, (for one fact) *A Woman of the Century* (1893, via Wikisource) and (for one row) Parent 1907 (*Répertoire encyclopédique du pianiste*, via archive.org) (`validation/en/table7_classification_sources.csv`; MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization): 82 rows supported, 48 partly supported, none unsourced and none contradicted, with place names kept as written and assigned to the country they belong to (sourced from the MusicBrainz area hierarchy or the place's Wikipedia article), after the author corrected ten reasons from the saved pages (`validation/en/table7_author_corrections.csv`) and moved Émile Wesly from uncertain to emigration or birthplace and Martín Lazare (row 12) from emigration or birthplace to error (2026-12-04) (table 7; [`docs/METHODS.md`](METHODS.md), section 4.7).

**World regions and era.** MusicBrainz nationality and IMSLP nationality categories are two different databases, so the regional results are given for each source on its own (tables 15 to 17). In each version the reference is the IMSLP piano list restricted to its composers with a nationality from the same source. The outside-Europe ratio divides a corpus's composers from outside Europe by the number expected if the corpus had the reference's regional shares, first overall and then period by period (era-adjusted, table 16):

With either source every corpus has a larger share in Europe than the reference (table 15), and every outside-Europe ratio that can be computed is below 1: for MAESTRO, 0.11 to 0.14 overall and 0.18 to 0.24 era-adjusted; for PBSCR 100, 0.10 to 0.11 and 0.16 to 0.17; and for the GiantMIDI-Piano composer table, 0.61 to 0.76 and 0.69 to 0.87 (table 16). Among composers in IMSLP's Romantic period category, 14.76% (MusicBrainz) to 23.64% (IMSLP categories) of the IMSLP piano list are from outside Europe, against 12.60% to 15.26% of the GiantMIDI-Piano composer table, 2.58% to 4.14% of PBSCR 100 and 0.00% to 2.00% of the 25 in MAESTRO (table 17). Era explains only a small part of the gap: the era-adjusted ratios are only a little higher than the overall ones. Regions are the six M49 regions of the United Nations Statistics Division; for example Russia is in Europe, Türkiye and Israel are in Asia, and Mexico is in Latin America and the Caribbean. "Outside Europe" is not the same as "non-Western": nationality is counted, not ethnicity or musical tradition, so composers of settler states such as the United States or Argentina count as outside Europe. The reference is IMSLP as crawled in 2026, and in a sample the IMSLP pages of Brazilian composers missing from the authors' 2022 candidate list were all created in 2020 or later, so part of the gap of a corpus built from an earlier IMSLP snapshot, such as GiantMIDI-Piano, may come from the snapshot rather than from selection ([`docs/METHODS.md`](METHODS.md), sections 8.4 and 11).

Tables 14 and 16 count only composers with both a nationality and an IMSLP period category, so for MAESTRO they leave out Vladimir Horowitz (United States), whose IMSLP page has no period category: they have 42 MAESTRO composers, against 43 in table 15. "Too few" means that fewer than 5 composers would be expected, so no ratio is given.

**Merged nationality (supplement).** From 2026-11-24 the results used a merged nationality: MusicBrainz where it has one, otherwise IMSLP categories (tables 1, 2, 8 to 10, 13 and 14). By the author's decision of 2026-12-01 it is kept only as a supplement, because the reference and the corpora draw on the two sources in different proportions: of the 8,329 composers of the IMSLP piano list with a merged nationality, 2,831 have a MusicBrainz nationality and 5,498 only IMSLP categories, while all 43 MAESTRO composers have a MusicBrainz nationality (table 1). A merged comparison therefore measures a corpus with one ruler and the reference largely with another, and MAESTRO's merged outside-Europe ratios (0.07 overall, 0.12 era-adjusted) are lower than with either source alone (0.11 and 0.18 with MusicBrainz, 0.14 and 0.24 with IMSLP categories; table 16). With the merged nationality, MAESTRO has 2 of 43 composers from outside Europe (table 10); if Horowitz were counted in Early 20th century, its merged outside-Europe ratio would be 0.14 overall (2 against 14.7 expected) and 0.22 era-adjusted (2 against 9.1 expected); counted in Modern, the era-adjusted ratio would also be 0.22 ([`docs/METHODS.md`](METHODS.md), section 8.4; computed from the same files and formulas, not in a table).

Coverage of the four main lists (`results/table1_coverage.csv`; MB birth year from `results/table5_birth_years.csv`; composers with at least one IMSLP nationality category from `out/bias_chapter/imslp_nationality_full.md` and, for MAESTRO, from `out/bias_chapter/nationality_merged_persons.csv`, the same counts as the denominators of `results/table4_brazilian_composers.csv`; the denominator is composer keys, non-person names removed):

| | IMSLP piano list | GiantMIDI-Piano candidate list (2026) | GiantMIDI-Piano composer table | MAESTRO |
|---|---|---|---|---|
| Denominator | 10,485 | 27,386 | 2,783 | 43 |
| Matched to MB (usable) | 3,067 (29.25%) | 8,113 (29.62%) | 1,625 (58.39%) | 43 (100.00%) |
| MusicBrainz nationality | 2,831 (27.00%) | 7,455 (27.22%) | 1,557 (55.95%) | 43 (100.00%) |
| MB birth year | 2,901 | 7,331 | 1,589 | 43 |
| At least one IMSLP nationality category | 8,300 (79.16%) | 21,554 (78.70%) | 2,489 (89.44%) | 43 (100.00%) |
| Merged nationality | 8,329 (79.44%) | 21,717 (79.30%) | 2,508 (90.12%) | 43 (100.00%) |

The merged nationality uses MusicBrainz nationality where it exists, otherwise the IMSLP nationality categories mapped to MusicBrainz country names; where both exist and disagree, MusicBrainz is used (`out/bias_chapter/nationality_merged.md`). Since 2026-12-01 it is a supplement; the main results give the two sources separately (tables 15 to 17).

The row "At least one IMSLP nationality category" counts every composer with an IMSLP nationality category, including the two categories Unaffiliated people and Other nationality people. Table 15 (version imslp) counts only composers with at least one category that maps to a country, and so has fewer: 8,292 in the IMSLP piano list (8 fewer: 5 whose only IMSLP nationality category is Unaffiliated people and 3 whose only one is Other nationality people), 21,535 in the GiantMIDI-Piano candidate list (2026), 19 fewer (13 and 6 of the same two kinds), 2,488 in the GiantMIDI-Piano composer table (1 fewer: Unaffiliated people) and 43 in MAESTRO (none fewer). These two categories map to no country (rule 4 of `validation/imslp_category_map.csv`).

## Results

The tables behind these findings are in [`results/`](../results/), with a description of each table, its lists, nationality sources, denominators and source reports in [`results/README.md`](../results/README.md). They are written by `make_results_tables.py`, which copies the numbers from the reports in `out/bias_chapter/` and checks each one against its source; tables 8 to 10 (world regions) are computed from the per-composer table, table 11 (error checks) from the judgement tables, table 12 (Wikidata birth years) from the saved Wikidata response, tables 13 and 14 (era by region) from the per-composer table and the IMSLP period categories, tables 15 to 17 (world regions and era for each nationality source separately) from the same files, table 18 (period shares of all composers with an IMSLP period category) from the IMSLP period categories, and tables 19 to 21 (birth year by region and country, with birth-group-adjusted ratios and their exact intervals) from the birth years on the IMSLP composer pages, the MusicBrainz birth years and the saved Wikidata response, checked against the reports `out/bias_chapter/birthyear_region_2026-12-07.md` and `birthyear_country_2026-12-07.md`; the two files `fig11_birthyear_country_groups.csv` and `fig11_birthyear_country_colors.csv` are for drawing a figure only.

## Data sources and licences

| List | Source | Date |
|---|---|---|
| IMSLP piano list (For piano category) | Crawled from IMSLP's Category:For_piano; pages whose Instrumentation field contains arr, 4 hands, 2 pianos, duet, orchestra or strings are left out (`raw/imslp_piano_solo.csv`; despite its file name, the file holds this crawl of Category:For_piano) | Reflects IMSLP on 2026-10-14 (inferred from the file's last modification time) |
| GiantMIDI-Piano candidate list (re-created 2026) | Our re-run of the GiantMIDI-Piano `dataset.py` (`raw/full_music_pieces.tsv`); the candidate list before the YouTube search and the piano-solo check | 2026-09-15 |
| GiantMIDI-Piano candidate list (authors' 2022 release) | `resources/full_music_pieces.csv` in the GiantMIDI-Piano authors' repository | Commit 3d22a5d3, 2022-01-21 |
| GiantMIDI-Piano composer table | `composers_manually_checked.csv` from the GiantMIDI-Piano authors' repository (`raw/composers_manually_checked.csv`). The authors' paper (Kong, Li, Chen and Wang, GiantMIDI-Piano, TISMIR 5(1), published 2022-05-12 (doi 10.5334/tismir.80), section 4.3): 'The nationalities of 2,786 composers are initially obtained from Wikipedia and are later manually checked.' | First appeared in commit f00c0723, 2021-11-02 |
| MAESTRO | MAESTRO v3.0.0 metadata (`raw/maestro-v3.0.0.csv`), the same file as in Zenodo record 4734828 (same MD5). Dataset page: 'We partnered with organizers of the International Piano-e-Competition for the raw data used in this dataset.' and 'Repertoire is mostly classical, including composers from the 17th to early 20th century.' Paper: Hawthorne et al., 'Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset', ICLR 2019 (arXiv 1810.12247 v5). | Version 3.0.0, published on Zenodo 2020-11-30 |
| SMD | File list compiled by hand from the SMD dataset folder SMD-piano_v2 (`raw/SMD_files.csv`). Müller, Konz, Bogler and Arifi-Müller, 'Saarland Music Data (SMD)', ISMIR 2011, late-breaking paper: 'one finds audio recordings along with perfectly synchronized MIDI files for 50 pieces or movements from the Western piano music literature' and 'The pieces were performed by students of the Hochschule für Musik Saar on a hybrid acoustic/digital piano (Yamaha Disklavier).' | The folder corresponds to version 2.0 on Zenodo (record 13753319, file SMD-piano_v2.zip, published 2024-09-12), by its name and its 50 MIDI files |
| MAPS MUS part | File list compiled from the MAPS dataset folder (`raw/maps_mus_pieces.csv`); composers identified from archived piano-midi.de pages, including the prefixes br and bk (2026-11-29) | |
| PBSCR | The PBSCR IMSLP piano metadata, the authors' metadata file `raw/PBSCR_all_metadata.json`, and the PBSCR 100-composer labelled set, `raw/pbscr/100_class_list.txt` from the repository HMC-MIR/PBSCR | The file of PBSCR 100 downloaded 2026-11-23 from commit 16fbe00f |

## Project overview

This repository supports a PhD project on piano repertoire corpora. Source tables (IMSLP, GiantMIDI, MAESTRO and others) are aligned to a local copy of the MusicBrainz (MB) database, which is used as the reference for composers and works. The work serves two purposes:

- **Purpose A, corpus selection-bias analysis.** Composer level: which composers each source contains, their approximate nationality and birth years, coverage, and why some composers could not be matched. This is for a conference presentation and for the corpus chapter of the PhD thesis.
- **Purpose B, piece selection (later).** Work level: which piece each row is, whether it is an arrangement, and its composition year, keeping each source's own title whether or not MB matched it. MAESTRO is done; an IMSLP plan exists and will be carried out after the conference; GiantMIDI has not started.

The aim is an auditable alignment rather than a cleaned dataset: every value can be traced to MB or to the source table, uncertain matches are left empty, and source values (for example GiantMIDI's own nationality and birth/death years) are kept for comparison.

## Current status

- **Frozen data.** The data behind `results/` were first frozen at commit 09e9690 (2026-11-30, `archive/frozen_2026-11-30/`) and last changed at commit e0a9407 (2026-11-30: the author reversed the three rejects of Émile Wesly); the class and the confidence of one row of table 7 (Martín Lazare) were changed by the author on 2026-12-04. The current frozen set is `archive/frozen_2026-12-07_v38/`: copies of the files that the results and the documents depend on (data, judgement and override tables, pipeline scripts, results tables, documents and `release/`) at their original paths, with a `MANIFEST.csv` of their SHA-256 fingerprints. Earlier frozen sets (`archive/frozen_2026-11-20/` to `archive/frozen_2026-12-07_v37/`) are kept unchanged.
- **Changes since commit 09e9690:** the sources of the classification behind table 7 and the author's corrections of its reasons; the class and the confidence of Martín Lazare in table 7 (2026-12-04); the reversal of the Émile Wesly rejects; nationality presented for each source separately (tables 15 to 17), with the merged nationality as a supplement; the period shares of table 18; birth years from the IMSLP composer pages by region and country (tables 19 to 21, 2026-12-07); the folder `release/` for outside readers; judgements described by their basis in the files for outside readers; the names of the lists, with the archived papers and dataset pages of GiantMIDI-Piano, MAESTRO and SMD; and the numbers in the files for outside readers traced to their sources and checked against the current tables (2026-12-04).
- **Completed:**
  - matching of every list to MusicBrainz, the manual review (117 rejects, 2 accepts; PBSCR its own review file; three rejects of Émile Wesly reversed by the author on 2026-11-30, `validation/en/review_reversals.csv`) and the checks of the matching (tables 11 and 12);
  - nationality from MusicBrainz and from IMSLP nationality categories, reported side by side (tables 15 to 17), with the merged nationality (MusicBrainz first, IMSLP nationality categories where MusicBrainz has none) as a supplement; world regions (M49), era by IMSLP period category and the period shares of all composers with a period (table 18); birth year by region and country from the IMSLP composer pages (tables 19 to 21); 21 results tables in all (the figures are being redesigned and are not included in the files for outside readers);
  - sources for the judgements that affect the data (2026-11-28, `external/sources_2026-11-28/`);
  - data change of 2026-11-29: the MAESTRO row "Niccolò Paganini / Franz Liszt" is credited to Liszt (MAESTRO 43 composers), and the MAPS prefixes br (Brahms) and bk (five composers) are assigned (MAPS 24 composers); record `out/bias_chapter/data_change_2026-11-29.md`;
  - data change of 2026-11-30: the RDA rule for pieces that involve two people (`validation/en/arrangement_rule_rda.md`), which re-credits two MAESTRO pieces; record `out/bias_chapter/data_change_2026-11-30.md`;
  - documents brought up to date with the frozen data (2026-12-01), and the files for outside readers collected in `release/` by `make_release.py`; the figures are being redesigned and are not included there;
  - a census of judgements and their sources, with drafting labels replaced by sources or rules where they exist (2026-11-30; `out/checks/knowledge_labels_2026-11-30.md`). No judgement that enters nationality, region, period or composer attribution lacks a source or a rule.
  - the web addresses cited in the review table and in the PBSCR judgements, the PBSCR paper and the Wikipedia article "Polynesia" were saved on 2026-11-30, after the judgements (`external/sources_2026-11-30_docs/`, `validation/en/web_sources_archive.csv`);
  - every number in the files for outside readers (this README, `release/README.md`, the summary, `docs/METHODS.md`, `results/README.md`, `results/figures/README.md` and `validation/en/README.md`) that is computed from the data was traced to its source on 2026-12-04; the list, with the source, the recomputed value and the status of each number, is `out/checks/number_trace_2026-12-04_v28.csv`. `make_release.py` stops if a checked number differs from the current tables or from the value recomputed from the data (`out/checks/check_outward_numbers.py`);
- **Known issues and to-dos:**
  - The reports `new_corpora.md` (2026-11-23) and `new_corpora_step2.md` (2026-11-24) are kept as written and show MAPS with 18 composers and MAESTRO with 44. Their scripts `bias_new_corpora.py` and `bias_new_corpora_step2.py` can be rerun since 2026-12-03 and then write new files to `out/checks/` (`docs/METHODS.md`, section 9.2, item 13). The MAESTRO and MAPS rows of tables 1 and 5 are computed from the person-level and master tables instead.
  - One MAPS composer (Ferd. Keller, prefix bk) is not identified; he is counted among the 24 MAPS composers, without a nationality.
  - The 17 nationality errors of the GiantMIDI-Piano composer table (table 7): 7 are supported and 10 partly supported by saved sources. In the English Wikipedia pages as archived near 2020-03-01 (Wayback Machine), 8 of the 17 have a category containing the label word ("Use British English ..." for Brahms, Poulenc, Messager and Charles-Ferdinand Lenepveu, "Use American English ..." for Rimsky-Korsakov, "Argentine people of Irish descent" for Alberto Williams, "Deaths from Spanish flu" for Parry, and "The American Cyclopaedia" in a category of Vinzenz Lachner; `out/checks/table7_sourcing_v2_2026-11-30.md`).
  - Some review results have no row-level record: the kept matches of two review lists (29 and 107), and the individual judgements behind the random-sample tallies (`docs/METHODS.md`, sections 4.6 and 5.2).
  - Four rows of the original judgement tables in `validation/` (one row of the review table, three rows of the nationality classification) keep their drafting labels, because pipeline scripts compare those cells with archived versions; their English copies in `validation/en/` give the sources instead (`validation/review_extra_sources.csv` line 2; `validation/en/table7_classification_sources.csv`). 7 rows of the unmatched audit have no citable source yet; they are only counted in table 11.
  - Purpose B (work level): the composer review queue is not filled; the IMSLP work-level plan has not been carried out.
- **Language.** Files meant for other readers are in English. The original validation tables keep their language because scripts read them; English copies are in `validation/en/`. Most reports in `out/` are working reports written in Chinese and are not translated; the numbers used in the results are in the English tables in `results/`. `CLAUDE.md`, `reorg_progress.md` and `docs/history.md` are in Chinese.

## Folders

| Folder | Contents |
|---|---|
| `raw/` | Original source files. Read-only: never overwritten, renamed or deleted. `raw/pbscr/` holds PBSCR 100 downloaded from the authors' repository. |
| `out/stage1_composer/` | Stage 1, composer-level alignment: one map per source (`composer_map_*.csv`), the r2 and r3 revisions, review queue and logs. |
| `out/stage2_work/` | Stage 2, work-level alignment (MAESTRO only), plans (including the IMSLP plan) and the acceptance report. |
| `out/stage3_composer/` | The old composer master table (7,930 composers). Superseded by `out/stage3_composer_r3/` but still read by several scripts, so it stays. |
| `out/stage3_composer_r3/` | The frozen composer master table, its report and the list of keys not in the table. |
| `out/stage3_composer_authors2022/` | A master table built on the authors' 2022 candidate list. Reference only, not used for thesis numbers. |
| `out/bias_chapter/` | Purpose A analyses: nationality and era comparisons, IMSLP and Wikidata probes, review lists, new corpora, data change records, and the index `presentation_index.md`. Stored network responses live in its subfolders. Most of these reports are working reports written in Chinese; they are not translated, and the numbers used in the results are in the English tables in `results/`. |
| `out/piece_selection/` | Not created yet; reserved for Purpose B analyses. |
| `validation/` | Judgement and review tables. Each judgement records its reason and its source or rule; judgements without a citable source are listed in `out/checks/knowledge_labels_2026-11-30.md`. Scripts only read them. |
| `validation/en/` | English copies of the validation tables that contain Chinese, and English-only files that record sources and decisions, with a README listing each original, its fingerprint when translated and the fixed translations. The copies describe each judgement by its basis. Scripts read the originals; if a copy and its original disagree, the original is authoritative. |
| `results/` | The 21 English results tables, the two data files for a planned figure (`fig11_*.csv`) and their README, written by `make_results_tables.py`. The figures in `results/figures/` are being redesigned and are not included in the files for outside readers. |
| `release/` | The files for outside readers (summary, methods, results tables, English validation files, an index of the archived sources, and in `work_alignment/` the MAESTRO work-level alignment, kept for later repertoire selection and not used in the bias analysis), written by `make_release.py`; not edited by hand. |
| `external/` | Archived third-party web pages used as sources, with a `manifest.csv` per folder (address, time, HTTP status, SHA-256). |
| `out/checks/` | Checks and records of the documentation rounds, including the number check of the supervisor summary and the check of `release/`. |
| `overrides/` | Manual decisions read by the scripts: `composer_overrides.csv` (composer level) and `work_overrides.csv` (work level). |
| `archive/` | Backups made before each change, by stage and round, plus the frozen snapshots. Do not modify. Called `V1/` before 2026-11-14. |
| `docs/` | `METHODS.md`: the methods, in English, for readers who do not program. `supervisor_summary_2026-12-02.md`: a one-page summary for the supervisor. `history.md`: historical sections moved out of CLAUDE.md on 2026-11-24, unchanged (in Chinese). |
| Root `*.py` | `stage1_*`, `stage2_*`, `stage3_*` are the pipeline scripts; `bias_*` are Purpose A analyses. Each script's output location is the `OUT_DIR` or `OUT_FILE` constant at its top. |
| `musicbrainz-docker/` | Docker configuration for the local MusicBrainz database (git-ignored). |

## Files used for the presentation

This list started from `out/bias_chapter/presentation_index.md`, a working index of 2026-11-25 that lists each file with key numbers, their sources and fingerprints. That index has not been updated since and does not include tables 15 to 21; all current results tables are described in [`results/README.md`](../results/README.md).

| Path | Contents |
|---|---|
| `out/stage3_composer_r3/composer_master.csv` | Composer master table, one MusicBrainz composer per row (frozen). |
| `out/stage3_composer_r3/composer_master_report.md` | Report on the master table: self-checks, review table, coverage, reasons for exclusion (frozen). |
| `out/stage3_composer_r3/composer_not_in_master.csv` | Source keys not in the master table, with reasons (frozen). |
| `out/bias_chapter/nationality_comparison_r3.md` | The nationality comparison used in the thesis, including the classification of disagreements with the GiantMIDI-Piano composer table (frozen, as of 2026-11-30). Its classification section predates the change of Martín Lazare's class on 2026-12-04; the current classification is in `out/checks/nationality_comparison_r3_2026-12-04_v27.md`, section 6, and in table 7. |
| `out/bias_chapter/era_comparison.md` | Era comparison by MB birth year in 50-year groups (frozen). |
| `validation/stage1_r3_review.csv` | Review table: manual reject and accept decisions applied when reading the r3 maps (frozen). |
| `validation/manual_checked_vs_mb_review_r3.csv` | Classification of the 130 disagreements between the GiantMIDI-Piano composer table and MusicBrainz nationality (frozen): error 17 (high confidence 14, medium 3, low 0), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 (row 38, Émile Wesly, moved from uncertain by the author on 2026-11-30; row 12, Martín Lazare, moved from emigration or birthplace to error by the author on 2026-12-04). Each row records its reason; the facts of the reasons were checked against saved sources in `validation/en/table7_classification_sources.csv` (82 rows supported, 48 partly supported, none unsourced and none contradicted; place names are kept as written and assigned to the country they belong to, with the assignment sourced from the MusicBrainz area hierarchy or the place's Wikipedia article; MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization; ten reasons corrected by the author in `validation/en/table7_author_corrections.csv`). 12 rows were checked online on 2026-11-25 and changed by the author's decision of that day, but the pages were not saved. English copy in `validation/en/`. |
| `out/stage1_composer/composer_map_*_r3.csv` | The r3 composer maps for the IMSLP piano list, the GiantMIDI-Piano candidate list (2026) and the GiantMIDI-Piano composer table (frozen). |
| `out/bias_chapter/imslp_nationality_probe.md`, `imslp_nationality_full.md` | IMSLP nationality and period categories for the lists. May be used in the presentation if labelled as IMSLP categories. Since 2026-11-24 the nationality categories are also merged with MusicBrainz nationality in `nationality_merged.md` (see below); since 2026-12-01 the main results give the two sources side by side (tables 15 to 17), and the merged version is a supplement. |
| `out/bias_chapter/imslp_nationality_2022.md` | IMSLP categories in the authors' 2022 candidate list, compared with the other lists. Same condition (labelled as IMSLP categories). |
| `out/bias_chapter/imslp_page_dates.md` | Creation dates of IMSLP composer pages. Same condition (labelled as IMSLP categories). |
| `out/bias_chapter/wikidata_probe.md`, `wikidata_birthcheck.md` | Wikidata citizenship (P27) and birth-year check, used only as a robustness check, not merged into the nationality comparison. |
| `out/bias_chapter/nationality_accuracy_sample.md`, `validation/nationality_accuracy_judgments.csv` | Accuracy sample of the three nationality sources. Each judgement rests on the evidence collected by script for that person; one row (Deppen, Jessie L.) has no citable source yet. English copy of the judgements in `validation/en/`. |
| `out/bias_chapter/new_corpora.md`, `new_corpora_step2.md` | SMD, MAPS MUS and PBSCR: inventory, composer lists, nationality and era tables, PBSCR 100. Historical: they show the state before 2026-11-29 (MAPS 18 composers without the prefixes bk and br, MAESTRO 44, PBSCR with the earlier borrowed matching). A rerun of their scripts writes new files to `out/checks/`. The current numbers are in `results/`. |
| `out/bias_chapter/nationality_merged.md` | A supplement since 2026-12-01. Merged nationality distribution for all seven lists: MusicBrainz nationality where it exists, otherwise mapped IMSLP nationality categories (several categories split 1/n); where both exist and disagree, MusicBrainz is used. Includes the three groups, the merged distribution next to MusicBrainz only, and the disagreements. |
| `out/bias_chapter/nationality_merged_persons.csv` | One row per person per list: MusicBrainz value, IMSLP labels, merged labels, source (MB or IMSLP) and weights. |
| `validation/imslp_category_map.csv` | Mapping of the 130 IMSLP nationality categories to MusicBrainz country names (five rules). Each row records its rule; the source of each row is in `validation/imslp_category_map_sources.csv` (Basque people: rule only). |
| `results/table1_coverage.csv` to `results/table21_birthyear_expected.csv`, `release/` | The 21 English results tables (the main regional results for each nationality source in tables 15 to 17, the period shares in table 18, birth year by region and country in tables 19 to 21) and the files for outside readers. |
| `out/bias_chapter/authority_probe.md`, `authority_links.md` | Other authority files (VIAF, GND, Library of Congress, RISM). Numbers are not used in the presentation; one sentence only. |

Method and review records (era mismatches, unverified matches, risky matches, unmatched audit, data provenance) are listed in group (6) of the index.

## Scripts

The full order that produced the frozen results is in [`docs/METHODS.md`](METHODS.md), section 9.2. In short:

1. `stage1_composer_alignment.py`: stage 1 composer alignment, including the MAESTRO roles from `overrides/composer_overrides.csv` (also defines the database connection, see below).
2. `stage1_composer_alignment_r2.py`, then `stage1_composer_alignment_r3.py`: revisions r2 and r3, which write the r3 maps; `stage1_composer_alignment_pbscr.py`: PBSCR's own matching.
3. `stage1_r3_review.py`: applies the review table `validation/stage1_r3_review.csv` whenever the r3 maps are read.
4. `stage2_work_alignment.py` (MAESTRO work level, read by stage 3 for arranger rows), then `stage3_composer_master_r3.py`: the composer master table.
5. `bias_nationality_comparison_r3.py` and `bias_era_comparison.py`: the nationality and era comparisons.
6. `bias_nationality_merged.py` (merged nationality), `bias_era_periods.py` (IMSLP period groups), then `make_results_tables.py` and `make_release.py --frozen-set NAME` (which writes `release/`; NAME is the frozen set of the same round). (`make_results_figures.py` draws the figures; the figures are being redesigned and are not included in the files for outside readers.)

Scripts not to re-run:

- **The pipeline scripts.** The data were last changed at commit e0a9407 (the class and the confidence of one row of table 7 on 2026-12-04) and are frozen in `archive/frozen_2026-12-07_v38/`; ask the author before re-running or changing any of them.
- **`bias_era_year_mismatch.py` and `bias_risky_matches.py`.** Their expected counts (and, for the second, the master-table fingerprint) date from before the review rounds of 2026-11-20, so a re-run would stop.
- **`bias_unverified_sample.py`.** Its expectations are imported from the review script and follow the current maps, so a re-run would not stop; since 2026-12-03 it writes a new file in `out/checks/` and does not overwrite the report that has already been reviewed.
- **Probe scripts that went online.** They read their stored responses in `out/bias_chapter/*/` instead of fetching again; do not delete those responses.

## Data sources and dates

| List | File | Origin and date |
|---|---|---|
| IMSLP piano list (For piano category) | `raw/imslp_piano_solo.csv` (54,203 rows) | Crawled by the author with `imslp_crawler.py` from IMSLP's Category:For_piano, filtered by the Instrumentation field. File last modified 2026-10-14 18:08:21 (+13:00); inferred to reflect IMSLP on that date. `imslp_piano_solo_with_year.csv` is its subset with a non-empty Year. |
| GiantMIDI-Piano candidate list (re-created 2026) | `raw/full_music_pieces.tsv` (213,556 rows) | Re-run by the author on 2026-09-15 with a modified GiantMIDI `dataset.py`. It is the candidate list before the YouTube search and the piano-solo check, not the GiantMIDI-Piano corpus. At most 200 rows per composer, so it is used by composer count. |
| GiantMIDI-Piano candidate list (authors' 2022 release) | `resources/full_music_pieces.csv` in the authors' repository, commit 3d22a5d3 (2022-01-21) | Reference only. |
| The GiantMIDI-Piano composer table, which the authors describe as manually checked | `raw/composers_manually_checked.csv` (2,786 rows) | Copied from the authors' repository (first appeared in commit f00c0723, 2021-11-02). This project has not checked it and has found clear errors, for example Brahms and Poulenc marked as British. |
| MAESTRO | `raw/maestro-v3.0.0.csv` (1,276 rows) | MAESTRO v3.0.0. Its `year` column is the performance year, not the composition year. |
| SMD | `raw/SMD_files.csv` (50 rows) | File list compiled by hand by the author from the SMD dataset folder. |
| MAPS MUS part | `raw/maps_mus_pieces.csv` (270 rows) | Compiled by the author from the MAPS dataset folder. Per the MAPS documentation, the MUS pieces come from B. Krueger's piano-midi.de, about 238 pieces were available, and 30 were drawn at random for each recording condition. The composers were identified from archived piano-midi.de pages (`validation/en/maps_prefixes_sources.csv`, `validation/en/maps_br_bk_identification_log.md`). |
| PBSCR | `raw/PBSCR_all_metadata.json` (3,729 composer keys, 17,785 works); `raw/pbscr/100_class_list.txt` | The metadata file is the authors' release. The file of PBSCR 100 was downloaded on 2026-11-23T11:16:41Z from HMC-MIR/PBSCR, commit 16fbe00f530e3651eee4c8779ef271d5f55f20f0. |

Reference data:

- **MusicBrainz:** a local snapshot. Last replication date 2026-11-04 00:22:23 UTC, replication sequence 190240.
- **Wikidata:** queried 2026-11-20 10:32:18 UTC.
- **IMSLP nationality categories:** fetched 2026-11-21 09:25:54 to 09:34:58 UTC.
- **IMSLP period categories:** fetched 2026-11-22.

Stored responses are kept under `out/bias_chapter/`.

Reuse is subject to each dataset's own licence.

## Reproducing

- **Database.** The scripts need the local MusicBrainz database, run with the configuration in `musicbrainz-docker/` (kept locally, not part of the repository). Since 2026-11-24 port 5432 is published on 127.0.0.1 only; scripts connect to localhost and are not affected.
- **Connection settings.** They are in the variable `DB_CONFIG` in `stage1_composer_alignment.py`: PostgreSQL on localhost, port 5432, database `musicbrainz_db`, schema `musicbrainz`. `DB_CONFIG` also holds the credentials. Other scripts import `DB_CONFIG` from that file rather than copying it.
- **Scripts that do not need the database.** Several analysis scripts only read the stored outputs and responses.

## Names

Names used in reports and in the thesis:

- Lists: IMSLP piano list (For piano category); GiantMIDI-Piano candidate list (re-created 2026); GiantMIDI-Piano candidate list (authors' 2022 release); the GiantMIDI-Piano composer table, which the authors describe as manually checked; MAESTRO; SMD; MAPS MUS part; PBSCR.
- Nationality and era sources: MusicBrainz nationality (nationality_approx); Wikidata citizenship (P27); IMSLP nationality categories; IMSLP period categories. Labels from different sources are not renamed or translated into each other, with one exception: in the merged nationality distribution (2026-11-24), IMSLP nationality categories are mapped to MusicBrainz country names through `validation/imslp_category_map.csv` and used where MusicBrainz has no nationality; since 2026-12-01 this merged version is a supplement and the main results keep the two sources separate. Wikidata is not merged.
- None of the GiantMIDI files is the GiantMIDI-Piano corpus itself.

Older names that remain in file names, column names and earlier reports:

| Old name | Where | Means |
|---|---|---|
| `imslp`, "IMSLP" | `composer_map_imslp*.csv`, earlier reports | IMSLP piano list (For piano category) |
| `giantmidi`, "GiantMIDI", and the Chinese short name for "re-run list" | `composer_map_giantmidi*.csv`, master table columns, earlier reports | GiantMIDI-Piano candidate list (re-created 2026) |
| `authors2022`, and the Chinese short name for "authors' candidate list" | `composer_map_giantmidi_authors2022.csv`, `out/stage3_composer_authors2022/` | GiantMIDI-Piano candidate list (authors' 2022 release) |
| `manual_checked`, and the Chinese short names for "manually checked list" and "the GiantMIDI authors' manually checked composer list" | `composer_map_manual_checked*.csv`, `manual_checked_vs_mb_review*.csv`, earlier reports | the GiantMIDI-Piano composer table, which the authors describe as manually checked |
| `maestro` | `composer_map_maestro.csv`, `out/stage2_work/` | MAESTRO |
| `SMD_files`, `maps_mus_pieces`, `PBSCR_all_metadata` | `raw/` | SMD, MAPS MUS part, PBSCR |
| `nationality_approx` | master table column | MusicBrainz nationality (nationality_approx) |

## Fingerprints

- **What is recorded.** CLAUDE.md, the index and the reports record the first 8 hex digits of each file's SHA-256, computed on the working copy on this machine.
- **Line endings.** A git checkout may change line endings and therefore the hashes, so check frozen files against the copies and the `MANIFEST.csv` in the current frozen set, `archive/frozen_2026-12-07_v38/`.

## More detail

| File | What it is |
|---|---|
| `CLAUDE.md` | Detailed working record and rules, in Chinese: frozen fingerprints, decisions, script notes. |
| `docs/history.md` | Historical sections moved out of CLAUDE.md on 2026-11-24, unchanged. |
| `reorg_progress.md` | Step-by-step progress log, kept until 2026-11-28; later rounds are recorded in `CLAUDE.md`, section 0, and in the reports in `out/checks/`. |
| `out/cleanup_inventory_2026-11-24.md` | Inventory of all project files as of 2026-11-24, with categories and which scripts mention them; the current scripts are indexed in `docs/SCRIPTS.md`. |
| `out/bias_chapter/presentation_index.md` | Working index of the tables and reports for the conference presentation, as of 2026-11-25; not updated since and without tables 15 to 21. All current results tables: `results/README.md`. |
