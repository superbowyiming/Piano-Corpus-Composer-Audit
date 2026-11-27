# Piano repertoire corpus metadata aligned to MusicBrainz

## About this repository

This repository aligns the composers of several piano corpora (the IMSLP solo piano list, GiantMIDI-Piano and its candidate lists, MAESTRO, SMD, MAPS and PBSCR) to MusicBrainz, in order to see how the composers in each corpus are distributed by nationality and by birth year, and how those distributions were produced by the way each corpus was selected. It is part of a PhD research project; the matching is designed to be auditable, so every value can be traced to MusicBrainz or to the source list.

## Key findings

- Only 29.2% of the 10,485 composers in the IMSLP solo piano list could be matched to MusicBrainz, and the rate rises from 19.3% for composers with one work in the list to 67.6% for those with 100 works or more (tables 1 and 3).
- MusicBrainz gives a nationality for 27.0% of the composers in the IMSLP solo piano list; adding IMSLP nationality categories raises this to 79.4%, and Brazil rises from 1.4% of composers with a MusicBrainz nationality to 10.5% of composers with a merged nationality, fourth after the United States, France and Germany (tables 1 and 2).
- Brazilian people make up 1.3% of the composers with an IMSLP nationality category in the GiantMIDI authors' candidate list (2022) but 5.0% in our 2026 re-run, where 82.8% of them are not in the 2022 list; of the 190 Brazilian composers in the 2022 list, 33 (17.4%) entered the GiantMIDI-Piano composer list (the list of 2,786 composers that the GiantMIDI-Piano authors describe as manually checked), against at most 16.8% of all composers with a category (table 4).
- Only 1 of the 44 MAESTRO composers was born in 1900 or later (table 5).
- The PBSCR 100-composer list takes 2.7% of the 3,726 composers in the PBSCR metadata, but 8.8% of the composers in the IMSLP nationality category Russian people and 4.6% of those in German people, against 0.9% of those in American people and none of the 14 composers in Brazilian people (table 6).
- Of the 130 composers whose nationality in the GiantMIDI-Piano composer list disagrees with MusicBrainz, 16 were classified as errors in that list (for example Johannes Brahms and Francis Poulenc listed as British); the classification was drafted by Claude (in chat) and records a reason for each composer (table 7).

**World regions and era.** Composers with a merged nationality by world region (table 10), and the outside-Europe ratio against the IMSLP solo piano list before adjusting for era (table 10) and after (table 14):

| List | Composers with a nationality | Europe % | Outside Europe % | Latin America and the Caribbean % | Outside-Europe ratio | Outside-Europe ratio, era-adjusted |
|---|---|---|---|---|---|---|
| IMSLP solo piano list (reference) | 8,329 | 65.8 | 34.2 | 14.2 | 1 | 1 |
| GiantMIDI-Piano composer list | 2,508 | 78.9 | 21.1 | 3.6 | 0.62 | 0.69 |
| PBSCR 100-composer list | 100 | 97.0 | 3.0 | 0.5 | 0.09 | 0.14 |
| MAESTRO | 44 | 95.5 | 4.5 | 0.0 | 0.13 | 0.11 |
| SMD | 11 | 100.0 | 0.0 | 0.0 | too few | too few |
| MAPS (MUS subset) | 18 | 100.0 | 0.0 | 0.0 | 0.00 | too few |

Regions are the six M49 regions of the United Nations Statistics Division; for example Russia is in Europe, Türkiye and Israel are in Asia, and Mexico is in Latin America and the Caribbean. Among composers in IMSLP's Romantic period category, 23.9% of the IMSLP solo piano list are from outside Europe, against 15.6% of the GiantMIDI-Piano composer list, 3.6% of the PBSCR 100-composer list and none of the 26 in MAESTRO (table 13). Era explains only a small part of the gap: comparing each period of a corpus with the same period in the IMSLP list raises the outside-Europe ratios only to 0.69, 0.14 and 0.11. "Outside Europe" is not the same as "non-Western": nationality is counted, not ethnicity or musical tradition, so composers of settler states such as the United States or Argentina count as outside Europe. The reference is IMSLP as crawled in 2026, and in a sample the IMSLP pages of Brazilian composers missing from the GiantMIDI authors' 2022 candidate list were all created in 2020 or later, so part of the gap of a corpus built from an earlier IMSLP snapshot, such as GiantMIDI-Piano, may come from the snapshot rather than from selection ([`docs/METHODS.md`](docs/METHODS.md), sections 8.4 and 11).

The era-adjusted ratio of MAESTRO leaves out Vladimir Horowitz, who has no IMSLP period category; counted in Early 20th century or in Modern, it would be 0.21. "Too few" means that fewer than 5 composers would be expected, so no ratio is given.

![Nationality coverage by corpus](results/figures/fig1_coverage.png)

![World regions of composers by corpus](results/figures/fig2_regions_by_corpus.png)

![Regional representation relative to the IMSLP solo piano list](results/figures/fig10_representation.png)

## Results

The tables behind these findings are in [`results/`](results/), with a description of each table, its lists, nationality sources, denominators and source reports in [`results/README.md`](results/README.md). They are written by `make_results_tables.py`, which copies the numbers from the reports in `out/bias_chapter/` and checks each one against its source; tables 8 to 10 (world regions) are computed from the per-composer table, table 11 (error checks) from the judgement tables, table 12 (Wikidata birth years) from the saved Wikidata response, and tables 13 and 14 (era by region) from the per-composer table and the IMSLP period categories. The figures are in [`results/figures/`](results/figures/), drawn by `make_results_figures.py` from these tables.

## Data sources and licences

| List | Source | Date |
|---|---|---|
| IMSLP solo piano list | Crawled from IMSLP's Category:For_piano and filtered by the Instrumentation field (`raw/imslp_piano_solo.csv`) | Reflects IMSLP on 2026-10-14 (inferred from the file's last modification time) |
| GiantMIDI candidate list (2026 re-run) | Our re-run of the GiantMIDI-Piano `dataset.py` (`raw/full_music_pieces.tsv`); the candidate list before the YouTube search and the piano-solo check | 2026-09-15 |
| GiantMIDI authors' candidate list (2022) | `resources/full_music_pieces.csv` in the GiantMIDI-Piano authors' repository | Commit 3d22a5d3, 2022-01-21 |
| GiantMIDI-Piano composer list | `composers_manually_checked.csv` from the GiantMIDI-Piano authors' repository (`raw/composers_manually_checked.csv`) | First appeared in commit f00c0723, 2021-11-02 |
| MAESTRO | MAESTRO v3.0.0 metadata (`raw/maestro-v3.0.0.csv`) | Version 3.0.0 |
| SMD | File list compiled by hand from the SMD dataset folder (`raw/SMD_files.csv`) | |
| MAPS (MUS subset) | File list compiled from the MAPS dataset folder (`raw/maps_mus_pieces.csv`); 8 pieces of unknown origin are not counted | |
| PBSCR | The authors' metadata file (`raw/PBSCR_all_metadata.json`) and 100-composer list (`raw/pbscr/100_class_list.txt`, repository HMC-MIR/PBSCR) | 100-composer list downloaded 2026-11-23 from commit 16fbe00f |

Reference data: a local MusicBrainz snapshot (last replication 2026-11-04 00:22:23 UTC); IMSLP nationality categories fetched 2026-11-21; IMSLP period categories fetched 2026-11-22; Wikidata queried 2026-11-20 (used only as a robustness check).

**Licences.** This repository does not set licence terms for any of these datasets; see the original dataset for its licence. The folder `raw/` contains third-party data (copies or extracts of the lists above), and `out/` contains stored responses from IMSLP, Wikidata and other services.

---

## Project overview

This repository supports a PhD project on piano repertoire corpora. Source tables (IMSLP, GiantMIDI, MAESTRO and others) are aligned to a local copy of the MusicBrainz (MB) database, which is used as the reference for composers and works. The work serves two purposes:

- **Purpose A, corpus selection-bias analysis.** Composer level: which composers each source contains, their approximate nationality and birth years, coverage, and why some composers could not be matched. This is for a conference presentation and for the corpus chapter of the PhD thesis.
- **Purpose B, piece selection (later).** Work level: which piece each row is, whether it is an arrangement, and its composition year, keeping each source's own title whether or not MB matched it. MAESTRO is done; an IMSLP plan exists and will be carried out after the conference; GiantMIDI has not started.

The aim is an auditable alignment rather than a cleaned dataset: every value can be traced to MB or to the source table, uncertain matches are left empty, and source values (for example GiantMIDI's own nationality and birth/death years) are kept for comparison.

## Current status

- The Purpose A data were frozen on 2026-11-21 and re-frozen on 2026-11-25. The re-freeze changed only the classification table `validation/manual_checked_vs_mb_review_r3.csv`, the nationality comparison script and its report, after 12 rows of the classification were checked online; no nationality count or share changed. A copy of the 14 frozen files is in `archive/frozen_2026-11-25/` (the 2026-11-21 copy is kept in `archive/frozen_2026-11-21/`).
- Language: files meant for other readers are written in English from 2026-11-25. The original validation tables keep their language because scripts read them; English copies are in `validation/en/`. Most reports in `out/bias_chapter/` are still in Chinese. `CLAUDE.md` and `reorg_progress.md` remain in Chinese.
- The composer master table has 8,288 MusicBrainz composers.
- On 2026-11-24 the project was tidied: an inventory report (`out/cleanup_inventory_2026-11-24.md`), historical sections of CLAUDE.md moved to `docs/history.md`, and the database port restricted to the local machine.
- Next step: the conference presentation.

Coverage of the four main lists (from `out/bias_chapter/presentation_index.md`; the denominator is composer keys, non-person names removed):

| | IMSLP solo piano list | GiantMIDI candidate list (2026 re-run) | GiantMIDI-Piano composer list | MAESTRO |
|---|---|---|---|---|
| Denominator | 10,485 | 27,386 | 2,783 | 44 |
| Matched to MB (usable) | 3,066 (29.24%) | 8,112 (29.62%) | 1,625 | 44 (100.00%) |
| MusicBrainz nationality | 2,830 (26.99%) | 7,454 (27.22%) | 1,557 (55.95%) | 44 (100.00%) |
| MB birth year | 2,900 | 7,330 | 1,589 | 44 |
| IMSLP nationality categories | 8,300 (79.16%) | 21,554 (78.70%) | 2,489 (89.44%) | 44 (100.00%) |

The row "at least one of the three nationality sources" (IMSLP solo piano list 8,372, 79.85%; GiantMIDI candidate list (2026 re-run) 21,907, 79.99%) counts people with at least one label and is a coverage figure. Since 2026-11-24 there is also a merged nationality distribution (`out/bias_chapter/nationality_merged.md`): MusicBrainz nationality where it exists, otherwise the IMSLP nationality categories mapped to MusicBrainz country names; where both exist and disagree, MusicBrainz is used. With this rule 8,329 (79.44%) of the IMSLP solo piano list and 21,717 (79.30%) of the GiantMIDI candidate list (2026 re-run) have a nationality.

## Folders

| Folder | Contents |
|---|---|
| `raw/` | Original source files. Read-only: never overwritten, renamed or deleted. `raw/pbscr/` holds the PBSCR 100-composer list downloaded from the authors' repository. |
| `out/stage1_composer/` | Stage 1, composer-level alignment: one map per source (`composer_map_*.csv`), the r2 and r3 revisions, review queue and logs. |
| `out/stage2_work/` | Stage 2, work-level alignment (MAESTRO only), plans (including the IMSLP plan) and the acceptance report. |
| `out/stage3_composer/` | The old composer master table (7,930 composers). Superseded by `out/stage3_composer_r3/` but still read by several scripts, so it stays. |
| `out/stage3_composer_r3/` | The frozen composer master table, its report and the list of keys not in the table. |
| `out/stage3_composer_authors2022/` | A master table built on the GiantMIDI authors' candidate list (2022). Reference only, not used for thesis numbers. |
| `out/bias_chapter/` | Purpose A analyses: nationality and era comparisons, IMSLP and Wikidata probes, review lists, new corpora, and the index `presentation_index.md`. Stored network responses live in its subfolders. Most of these reports are currently written in Chinese. |
| `out/piece_selection/` | Not created yet; reserved for Purpose B analyses. |
| `validation/` | Judgement and review tables. Most judgements were made by Claude in chat; each table records the reason and evidence for each judgement. Scripts only read them. |
| `validation/en/` | English copies of the validation tables that contain Chinese, with a README listing each original, its fingerprint when translated and the fixed translations. Scripts read the originals; if a copy and its original disagree, the original is authoritative. |
| `overrides/` | Manual decisions read by the scripts: `composer_overrides.csv` (composer level) and `work_overrides.csv` (work level). |
| `archive/` | Backups made before each change, by stage and round, plus the frozen snapshots. Do not modify. Called `V1/` before 2026-11-14. |
| `docs/` | `history.md`: historical sections moved out of CLAUDE.md on 2026-11-24, unchanged. |
| Root `*.py` | `stage1_*`, `stage2_*`, `stage3_*` are the pipeline scripts; `bias_*` are Purpose A analyses. Each script's output location is the `OUT_DIR` or `OUT_FILE` constant at its top. |
| `musicbrainz-docker/` | Docker configuration for the local MusicBrainz database (git-ignored). |

## Files used for the presentation

Based on `out/bias_chapter/presentation_index.md`, which lists each file with key numbers, their sources and fingerprints.

| Path | Contents |
|---|---|
| `out/stage3_composer_r3/composer_master.csv` | Composer master table, one MusicBrainz composer per row (frozen). |
| `out/stage3_composer_r3/composer_master_report.md` | Report on the master table: self-checks, review table, coverage, reasons for exclusion (frozen). |
| `out/stage3_composer_r3/composer_not_in_master.csv` | Source keys not in the master table, with reasons (frozen). |
| `out/bias_chapter/nationality_comparison_r3.md` | The nationality comparison used in the thesis, including the classification of disagreements with the GiantMIDI-Piano composer list (frozen). |
| `out/bias_chapter/era_comparison.md` | Era comparison by MB birth year in 50-year groups (frozen). |
| `validation/stage1_r3_review.csv` | Review table: manual reject and accept decisions applied when reading the r3 maps (frozen). |
| `validation/manual_checked_vs_mb_review_r3.csv` | Classification of the 130 disagreements between the GiantMIDI-Piano composer list and MusicBrainz nationality (frozen): error 16 (high confidence 13, medium 3), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 8. The classification was drafted by Claude in chat; 12 rows were checked online on 2026-11-25 and changed accordingly; each row records its reason. English copy in `validation/en/`. |
| `out/stage1_composer/composer_map_*_r3.csv` | The r3 composer maps for the IMSLP solo piano list, the GiantMIDI candidate list (2026 re-run) and the GiantMIDI-Piano composer list (frozen). |
| `out/bias_chapter/imslp_nationality_probe.md`, `imslp_nationality_full.md` | IMSLP nationality and period categories for the lists. May be used in the presentation if labelled as IMSLP categories. Since 2026-11-24 the nationality categories are also merged with MusicBrainz nationality in `nationality_merged.md` (see below). |
| `out/bias_chapter/imslp_nationality_2022.md` | IMSLP categories in the GiantMIDI authors' candidate list (2022), compared with the other lists. Same condition (labelled as IMSLP categories). |
| `out/bias_chapter/imslp_page_dates.md` | Creation dates of IMSLP composer pages. Same condition (labelled as IMSLP categories). |
| `out/bias_chapter/wikidata_probe.md`, `wikidata_birthcheck.md` | Wikidata citizenship (P27) and birth-year check, used only as a robustness check, not merged into the nationality comparison. |
| `out/bias_chapter/nationality_accuracy_sample.md`, `validation/nationality_accuracy_judgments.csv` | Accuracy sample of the three nationality sources. The judgements were made by Claude in chat. English copy of the judgements in `validation/en/`. |
| `out/bias_chapter/new_corpora.md`, `new_corpora_step2.md` | SMD, MAPS (MUS subset) and PBSCR: inventory, composer lists, nationality and era tables, PBSCR 100-composer list. Probes; the 8 MAPS pieces with prefixes bk and br are of unknown origin and not counted. |
| `out/bias_chapter/nationality_merged.md` | Merged nationality distribution for all seven lists: MusicBrainz nationality where it exists, otherwise mapped IMSLP nationality categories (several categories split 1/n); where both exist and disagree, MusicBrainz is used. Includes the three groups, the merged distribution next to MusicBrainz only, and the disagreements. |
| `out/bias_chapter/nationality_merged_persons.csv` | One row per person per list: MusicBrainz value, IMSLP labels, merged labels, source (MB or IMSLP) and weights. |
| `validation/imslp_category_map.csv` | Mapping of the 130 IMSLP nationality categories to MusicBrainz country names (five rules). Written by Claude in chat under five rules; each row records its rule. |
| `out/bias_chapter/authority_probe.md`, `authority_links.md` | Other authority files (VIAF, GND, Library of Congress, RISM). Numbers are not used in the presentation; one sentence only. |

Method and review records (era mismatches, unverified matches, risky matches, unmatched audit, data provenance) are listed in group (6) of the index.

## Scripts

Order that produced the frozen results:

1. `stage1_composer_alignment.py`: stage 1 composer alignment (also defines the database connection, see below).
2. `stage1_composer_alignment_r2.py`, then `stage1_composer_alignment_r3.py`: revisions r2 and r3, which write the r3 maps.
3. `stage1_r3_review.py`: applies the review table `validation/stage1_r3_review.csv` whenever the r3 maps are read.
4. `stage3_composer_master_r3.py`: the composer master table.
5. `bias_nationality_comparison_r3.py` and `bias_era_comparison.py`: the nationality and era comparisons.

Scripts not to re-run:

- **The frozen scripts and the old stage 1 and stage 3 scripts** (`stage1_composer_alignment.py`, `stage3_composer_master.py`). The data are frozen; ask before re-running or changing anything.
- **`bias_era_year_mismatch.py` and `bias_risky_matches.py`.** Their expected counts (and, for the second, the master-table fingerprint) date from before the review rounds of 2026-11-20, so a re-run would stop.
- **`bias_unverified_sample.py`.** Its expectations are imported from the review script and follow the current maps, so a re-run would not stop and would overwrite the report that has already been reviewed.
- **Probe scripts that went online.** They read their stored responses in `out/bias_chapter/*/` instead of fetching again; do not delete those responses.

## Data sources and dates

| List | File | Origin and date |
|---|---|---|
| IMSLP solo piano list | `raw/imslp_piano_solo.csv` (54,203 rows) | Crawled by the author with `imslp_crawler.py` from IMSLP's Category:For_piano, filtered by the Instrumentation field. File last modified 2026-10-14 18:08:21 (+13:00); inferred to reflect IMSLP on that date. `imslp_piano_solo_with_year.csv` is its subset with a non-empty Year. |
| GiantMIDI candidate list (2026 re-run) | `raw/full_music_pieces.tsv` (213,556 rows) | Re-run by the author on 2026-09-15 with a modified GiantMIDI `dataset.py`. It is the candidate list before the YouTube search and the piano-solo check, not the GiantMIDI-Piano corpus. At most 200 rows per composer, so it is used by composer count. |
| GiantMIDI authors' candidate list (2022) | `resources/full_music_pieces.csv` in the authors' repository, commit 3d22a5d3 (2022-01-21) | Reference only. |
| The GiantMIDI-Piano composer list, which the authors describe as manually checked | `raw/composers_manually_checked.csv` (2,786 rows) | Copied from the authors' repository (first appeared in commit f00c0723, 2021-11-02). This project has not checked it and has found clear errors, for example Brahms and Poulenc marked as British. |
| MAESTRO | `raw/maestro-v3.0.0.csv` (1,276 rows) | MAESTRO v3.0.0. Its `year` column is the performance year, not the composition year. |
| SMD | `raw/SMD_files.csv` (50 rows) | File list compiled by hand by the author from the SMD dataset folder. |
| MAPS (MUS subset) | `raw/maps_mus_pieces.csv` (270 rows) | Compiled by the author from the MAPS dataset folder. Per the MAPS documentation, the MUS pieces come from B. Krueger's piano-midi.de, about 238 pieces were available, and 30 were drawn at random for each recording condition. |
| PBSCR | `raw/PBSCR_all_metadata.json` (3,729 composer keys, 17,785 works); `raw/pbscr/100_class_list.txt` | The metadata file is the authors' release. The 100-composer list was downloaded on 2026-11-23T11:16:41Z from HMC-MIR/PBSCR, commit 16fbe00f530e3651eee4c8779ef271d5f55f20f0. |

Reference data:

- **MusicBrainz:** a local snapshot. Last replication date 2026-11-04 00:22:23 UTC, replication sequence 190240.
- **Wikidata:** queried 2026-11-20 10:32:18 UTC.
- **IMSLP nationality categories:** fetched 2026-11-21 09:25:54 to 09:34:58 UTC.
- **IMSLP period categories:** fetched 2026-11-22.

Stored responses are kept under `out/bias_chapter/`.

Reuse is subject to each dataset's own licence.

## Reproducing

- **Database.** The scripts need the local MusicBrainz database, run with the configuration in `musicbrainz-docker/`. Since 2026-11-24 port 5432 is published on 127.0.0.1 only; scripts connect to localhost and are not affected.
- **Connection settings.** They are in the variable `DB_CONFIG` in `stage1_composer_alignment.py`: PostgreSQL on localhost, port 5432, database `musicbrainz_db`, schema `musicbrainz`. `DB_CONFIG` also holds the credentials. Other scripts import `DB_CONFIG` from that file rather than copying it.
- **Scripts that do not need the database.** Several analysis scripts only read the stored outputs and responses.

## Names

Names used in reports and in the thesis:

- Lists: IMSLP solo piano list; GiantMIDI candidate list (2026 re-run); GiantMIDI authors' candidate list (2022); the GiantMIDI-Piano composer list, which the authors describe as manually checked; MAESTRO; SMD; MAPS (MUS subset); PBSCR.
- Nationality and era sources: MusicBrainz nationality (nationality_approx); Wikidata citizenship (P27); IMSLP nationality categories; IMSLP period categories. Labels from different sources are not renamed or translated into each other, with one exception: in the merged nationality distribution (2026-11-24), IMSLP nationality categories are mapped to MusicBrainz country names through `validation/imslp_category_map.csv` and used where MusicBrainz has no nationality. Wikidata is not merged.
- None of the GiantMIDI files is the GiantMIDI-Piano corpus itself.

Older names that remain in file names, column names and earlier reports:

| Old name | Where | Means |
|---|---|---|
| `imslp`, "IMSLP" | `composer_map_imslp*.csv`, earlier reports | IMSLP solo piano list |
| `giantmidi`, "GiantMIDI", 复现表 | `composer_map_giantmidi*.csv`, master table columns, earlier reports | GiantMIDI candidate list (2026 re-run) |
| `authors2022`, 作者候选表 | `composer_map_giantmidi_authors2022.csv`, `out/stage3_composer_authors2022/` | GiantMIDI authors' candidate list (2022) |
| `manual_checked`, 人工核对表, "GiantMIDI 作者人工核对的作曲家表" | `composer_map_manual_checked*.csv`, `manual_checked_vs_mb_review*.csv`, earlier reports | the GiantMIDI-Piano composer list, which the authors describe as manually checked |
| `maestro` | `composer_map_maestro.csv`, `out/stage2_work/` | MAESTRO |
| `SMD_files`, `maps_mus_pieces`, `PBSCR_all_metadata` | `raw/` | SMD, MAPS (MUS subset), PBSCR |
| `nationality_approx` | master table column | MusicBrainz nationality (nationality_approx) |

## Fingerprints

- **What is recorded.** CLAUDE.md, the index and the reports record the first 8 hex digits of each file's SHA-256, computed on the working copy on this machine.
- **Line endings.** A git checkout may change line endings and therefore the hashes, so check frozen files against the copies in `archive/frozen_2026-11-25/`.

## More detail

| File | What it is |
|---|---|
| `CLAUDE.md` | Detailed working record and rules, written in Chinese for Claude Code: frozen fingerprints, decisions, script notes. |
| `docs/history.md` | Historical sections moved out of CLAUDE.md on 2026-11-24, unchanged. |
| `reorg_progress.md` | Step-by-step progress log. |
| `out/cleanup_inventory_2026-11-24.md` | Inventory of all project files, with categories and which scripts mention them. |
| `out/bias_chapter/presentation_index.md` | Index of the tables and reports for the conference presentation. |
