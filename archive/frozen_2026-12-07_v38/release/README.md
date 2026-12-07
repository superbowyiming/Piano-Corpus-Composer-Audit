# Piano corpus composers aligned to MusicBrainz: files for readers

This folder holds the files of this project that are meant for readers outside it. It is written by `make_release.py` in the repository root and is never edited by hand; each file is a copy of a file elsewhere in the repository (`MANIFEST.csv` gives the source path and SHA-256 of each).

## The lists

The composer lists compared in this project. The first column gives the full names, as used in the results tables; the counts are composer keys after removing non-person names such as Anonymous or Folk Songs.

| List | What it is | Original file | Composers | Source |
|---|---|---|---|---|
| IMSLP piano list (For piano category) | The reference: the works in IMSLP's category For piano, crawled by the author through the IMSLP API (finished 2026-10-14), leaving out pages whose Instrumentation field contains arr, 4 hands, 2 pianos, duet, orchestra or strings; one row per work. | `raw/imslp_piano_solo.csv` (an older file name; the file holds this crawl) | 10,485 (table 1) | The author's crawler `imslp_crawler.py` (functions `get_category_titles` and `parse_wikitext`); IMSLP, https://imslp.org |
| GiantMIDI-Piano candidate list (re-created 2026) | The first list of the GiantMIDI-Piano pipeline: piece and composer names parsed from IMSLP composer pages, of all instrumentations, before the YouTube search and the classification of recordings; re-created by running the authors' `dataset.py` in 2026, with at most 200 rows per composer. | `raw/full_music_pieces.tsv` | 27,386 (table 1) | Kong, Li, Chen and Wang, GiantMIDI-Piano, TISMIR 5(1), published 2022-05-12 (doi 10.5334/tismir.80), section 3.1 (archived: `external/sources_2026-12-02_names/pages/001_giantmidi_tismir_doi.html`); the authors' `dataset.py` |
| GiantMIDI-Piano candidate list (authors' 2022 release) | The same first list as published in the authors' repository; used only for table 4. | not in `raw/` (`resources/full_music_pieces.csv` of the authors' repository, commit 3d22a5d3, 2022-01-21) | not in table 1 | The authors' repository; 18,032 composer keys after removing non-person names (`methods/METHODS.md`, section 2.1) |
| GiantMIDI-Piano composer table | The 2,786 composers of the GiantMIDI-Piano dataset with nationality, birth and death, published in the authors' repository; the authors' paper says that these values were checked by hand. | `raw/composers_manually_checked.csv` | 2,783 (table 1) | Kong, Li, Chen and Wang, GiantMIDI-Piano, TISMIR 5(1), published 2022-05-12 (doi 10.5334/tismir.80), section 3.1: 'As the automatically parsed meta-information of composers from the Internet is incomplete, we manually check the nationalities, births, and deaths for 2,786 composers.' Section 4.3: 'The nationalities of 2,786 composers are initially obtained from Wikipedia and are later manually checked.' (archived: `external/sources_2026-12-02_names/pages/001_giantmidi_tismir_doi.html`; arXiv 2010.07061 v3 has the same content in slightly different words: the sentence of section 3.1 writes 'meta information' and 'internet', and that of section 4.3 reads 'The nationality of 2,786 composers are initially obtained from Wikipedia and are later manually checked'; archived: `external/sources_2026-12-02_names/pages/002_giantmidi_arxiv_v3_abs.html` and `external/sources_2026-12-02_names/pages/003_giantmidi_arxiv_v3_pdf.pdf`). The authors' repository, `manual_labels/composers_manually_checked.csv` (commit f00c0723, 2021-11-02) |
| PBSCR IMSLP piano metadata | The IMSLP metadata released with PBSCR for the works of its unlabelled part (the IMSLP piano bootleg scores, v1.1), one entry per IMSLP composer key. | `raw/PBSCR_all_metadata.json` | 3,726 (table 1) | Jain, Bunn, Pham and Tsai 2024, TISMIR 7(1), sections 3.1 and 3.3; repository HMC-MIR/PBSCR |
| PBSCR 100-composer labelled set | The 100 composers of PBSCR's 100-class labelled set, chosen by the amount of bootleg score data on IMSLP. | `raw/pbscr/100_class_list.txt` | 100 (table 9) | Jain, Bunn, Pham and Tsai 2024, section 4.1; `100_class_list.txt` of HMC-MIR/PBSCR, commit 16fbe00f |
| MAESTRO v3.0.0 | The metadata file of MAESTRO version 3.0.0: one row per recorded performance, with its composer, title, audio and MIDI file names. | `raw/maestro-v3.0.0.csv` | 43 (table 1) | Hawthorne et al., 'Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset', ICLR 2019 (arXiv 1810.12247 v5). Dataset page: 'We partnered with organizers of the International Piano-e-Competition for the raw data used in this dataset.' and 'Repertoire is mostly classical, including composers from the 17th to early 20th century.' (archived: `external/sources_2026-12-02_names/pages/004_maestro_magenta.html`). Zenodo record 4734828 (doi 10.5281/zenodo.4734828), Version 3.0.0, published 2020-11-30 (`external/sources_2026-12-02_names/pages/005_maestro_zenodo_4734828.html`); its maestro-v3.0.0.csv has the same MD5 as `raw/maestro-v3.0.0.csv`. Licence CC BY-NC-SA 4.0 |
| SMD | The file list of the SMD folder SMD-piano_v2 (the MIDI files of SMD version 2.0), compiled by the author; the composer is taken from each file name. | `raw/SMD_files.csv` | 11 (table 1) | Müller, Konz, Bogler and Arifi-Müller, 'Saarland Music Data (SMD)', ISMIR 2011, late-breaking paper: 'one finds audio recordings along with perfectly synchronized MIDI files for 50 pieces or movements from the Western piano music literature' and 'The pieces were performed by students of the Hochschule für Musik Saar on a hybrid acoustic/digital piano (Yamaha Disklavier).' (archived: `external/sources_2026-12-02_names/pages/012_smd_paper_pdf.pdf`). Zenodo record 13753319 (doi 10.5281/zenodo.13753319), Version 2.0, published 2024-09-12, file SMD-piano_v2.zip (`external/sources_2026-12-02_names/pages/011_smd_zenodo_13753319.html`) |
| MAPS MUS part | The MUS part of MAPS (pieces of music); the other three parts are isolated notes and monophonic excerpts (ISOL), random chords (RAND) and usual chords (UCHO). File list compiled by the author. | `raw/maps_mus_pieces.csv` | 24 (table 1) | MAPS documentation (`MAPS_doc.pdf`, distributed with MAPS), sections 3.1 to 3.4: the MUS pieces are MIDI files from B. Krueger's piano-midi.de, 30 drawn at random for each recording condition; Emiya, Badeau and David |

After this table the lists are called the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the authors' 2022 candidate list, the GiantMIDI-Piano composer table, the PBSCR metadata, PBSCR 100, MAESTRO, SMD and MAPS MUS.

## What the project is

Part of a PhD project on selection bias in classical piano corpora. The composers of several piano lists (the IMSLP piano list as the reference, the GiantMIDI-Piano composer table, PBSCR 100, MAESTRO, SMD and MAPS MUS, and two intermediate lists) are matched to a local copy of MusicBrainz, and their nationalities, world regions, birth years and IMSLP periods are counted. Nationality comes from two databases, MusicBrainz and IMSLP's nationality categories, and the main results give them side by side; a merged nationality is a supplement.

One folder serves a second purpose, the later selection of repertoire: `work_alignment/` gives the MusicBrainz work matched to each MAESTRO recording and title, with the author's decisions in `validation/maestro_work_overrides.csv`. These files are not used in the bias analysis or in the results tables; `work_alignment/README.md` describes them.

## Read first

1. `summary/supervisor_summary_2026-12-02.md`: a one-page summary of the findings, the method and the limitations.
2. `results/README.md`: what each results table contains, its denominators and sources.
3. `methods/METHODS.md`: the full method, with every rule, threshold and source.

## Files

| File | Content |
|---|---|
| `README.md` | this file |
| `MANIFEST.csv` | release path, source path and SHA-256 of every file in this folder |
| `summary/supervisor_summary_2026-12-02.md` | summary of the findings, method and limitations |
| `methods/METHODS.md` | methods |
| `results/README.md` | description of the results tables |
| `results/table1_coverage.csv` | composers per list, matched to MusicBrainz, with a MusicBrainz nationality and with a merged nationality |
| `results/table2_nationality.csv` | the 15 largest nationalities of five lists (merged and MusicBrainz-only shares) |
| `results/table3_matching_by_works.csv` | share matched to MusicBrainz by the number of works a composer has in the list |
| `results/table4_brazilian_composers.csv` | Brazilian people: shares, selection rates and IMSLP page creation dates |
| `results/table5_birth_years.csv` | MusicBrainz birth years in 50-year groups |
| `results/table6_pbscr_selection.csv` | selection rate of PBSCR 100 by IMSLP nationality category |
| `results/table7_giantmidi_errors.csv` | classification of the 130 nationality disagreements between the GiantMIDI-Piano composer table and MusicBrainz, and the 17 errors |
| `results/table8_regions.csv` | composers by world region under three nationality sources |
| `results/table9_pbscr100.csv` | PBSCR 100: coverage and nationalities |
| `results/table10_representation.csv` | regional shares of the five corpora against the IMSLP piano list (merged nationality; supplement) |
| `results/table11_error_checks.csv` | checks of the matching, with Wilson 95% intervals |
| `results/table12_wikidata_birthyear.csv` | MusicBrainz birth years compared with Wikidata |
| `results/table13_era_region.csv` | IMSLP period by world region (merged nationality; supplement) |
| `results/table14_era_adjusted.csv` | outside-Europe ratios, overall and era-adjusted (merged nationality; supplement) |
| `results/table15_europe_share_by_source.csv` | regional shares for each nationality source separately (main result) |
| `results/table16_outside_europe_by_source.csv` | outside-Europe ratios, overall and era-adjusted, for each nationality source separately (main result) |
| `results/table17_romantic_by_source.csv` | share from outside Europe among Romantic composers, for each nationality source separately (main result) |
| `results/table18_period_share.csv` | IMSLP period shares of all composers with a period category, whatever their nationality |
| `results/table19_birthyear_region.csv` | composers by birth-year group and world region, for each nationality source and three birth-year sources (IMSLP composer page the main one) |
| `results/table20_birthyear_country.csv` | composers by birth-year group and country (birth year from the IMSLP composer page), with the region of each country |
| `results/table21_birthyear_expected.csv` | observed and expected composers outside Europe and in each region outside Europe, adjusted for birth-year group, with exact 95% intervals |
| `results/fig11_birthyear_country_groups.csv` | data for a figure of birth-year group by country: the countries shown on their own and one item per region for the rest (for drawing only, not another way of counting) |
| `results/fig11_birthyear_country_colors.csv` | colours and stacking order of the items of fig11_birthyear_country_groups.csv (for drawing only) |
| `validation/README.md` | what each file of this folder is, which internal table it translates, and its fingerprints |
| `validation/arrangement_rule_rda.md` | the RDA rule for pieces involving two people (arrangement or adaptation), decided by the author |
| `validation/maestro_work_overrides.csv` | the author's decisions on the MusicBrainz work matched to MAESTRO composers and titles (purpose B, later repertoire selection; not used in the bias analysis) |
| `validation/manual_checked_vs_mb_review.csv` | earlier version of the classification of nationality disagreements (129 rows), kept for comparison |
| `validation/manual_checked_vs_mb_review_r3.csv` | classification of the 130 nationality disagreements behind table 7, with the reason of each row |
| `validation/maps_prefixes.csv` | MAPS piece prefix to MusicBrainz composer, with the author's check |
| `validation/maps_prefixes_sources.csv` | the archived piano-midi.de pages behind each MAPS prefix |
| `validation/nationality_accuracy_judgments.csv` | judgements on a 60-composer sample of the accuracy of three nationality sources |
| `validation/review_reversals.csv` | rejects of matches that the author reversed, with the basis |
| `validation/smd_composers.csv` | SMD composer spelling to MusicBrainz composer, with the author's check |
| `validation/stage1_r3_review.csv` | review table: manual rejects and accepts applied to the matches, each with its reason and evidence |
| `validation/table7_author_corrections.csv` | the author's corrections of reasons in the classification behind table 7 |
| `validation/table7_classification_sources.csv` | each fact stated in the classification reasons, checked against an archived source |
| `validation/two_person_pieces_rda.csv` | every MAESTRO, SMD and MAPS piece involving two people, classified by the RDA rule |
| `validation/unmatched_audit_judgments.csv` | judgements on a random sample of composers not matched to MusicBrainz |
| `validation/web_sources_archive.csv` | web addresses cited by the review judgements, archived afterwards, and whether each page supports the judgement |
| `sources/sources_index.csv` | every web page archived as evidence for this project: address, path of the archived file in the repository, SHA-256, time of retrieval and HTTP status |
| `work_alignment/README.md` | description of the MAESTRO work-level alignment (purpose B, later repertoire selection; not used in the bias analysis) |
| `work_alignment/maestro_aligned.csv` | one row per MAESTRO recording, with the MusicBrainz work matched to it (purpose B, later repertoire selection; not used in the bias analysis) |
| `work_alignment/work_map_maestro.csv` | one row per MAESTRO composer and title, with the MusicBrainz work matched to it (purpose B; not used in the bias analysis) |

## Where the numbers come from

Every number in the summary, the methods and the READMEs that is computed from the data was traced to its source on 2026-12-04 (a results table, a report, a validation table, a raw file or an archived page); the list, with the recomputed value and the status of each number, is `out/checks/number_trace_2026-12-04_v28.csv` (three numbers quoted from the MAPS documentation, which is not in the repository, have no source there). The tables are written by `make_results_tables.py`, which reads the per-composer tables and reports in `out/bias_chapter/` and stops if any copied or computed number differs from its source. Before this folder was written, `make_release.py` ran `out/checks/check_outward_numbers.py`, which compared 669 numbers and statements of the summary, the methods and the READMEs with the current tables and with values recomputed from the data; all agreed (it stops on a difference). The 123 numbers of the summary are checked one by one against their sources by `out/checks/check_supervisor_summary_numbers.py` (latest report: `out/checks/supervisor_summary_numbers_2026-12-07_v38.md`). The counts in `work_alignment/README.md` are not in that list: `make_release.py` computes them from the files each time it writes this folder, and stops if the files do not fit the text.

## Frozen data

The data (matches, nationalities and tables 1 to 14) were first frozen at commit 09e9690 and last changed at commit e0a9407 (the author's reversal of the Émile Wesly rejects). Since 09e9690: the sources of the classification behind table 7 and the author's corrections of its reasons; the class and the confidence of Martín Lazare in table 7 (2026-12-04); the reversal of the Émile Wesly rejects; nationality presented for each source separately (tables 15 to 17), with the merged nationality as a supplement; the period shares of table 18; birth years from the IMSLP composer pages by region and country (tables 19 to 21, 2026-12-07); this folder; judgements described by their basis; the names of the lists, with the archived papers and dataset pages of GiantMIDI-Piano, MAESTRO and SMD; and the numbers of these files traced to their sources and checked against the current tables (2026-12-04). Tables 15 to 21, this folder and the wording by basis were added after e0a9407 without changing any data; the class and the confidence of one row of table 7 (Martín Lazare) were changed by the author on 2026-12-04. The current frozen set is `archive/frozen_2026-12-07_v38/`, created in the commit that adds this version of the folder; its `MANIFEST.csv` lists every frozen file of the repository with its SHA-256, and also one row without a SHA-256 for a file that was removed from `release/` (`release/validation/maps_br_bk_identification_log.md`, marked "removed").

## Not in this folder

- **Figures.** The figures in `results/figures/` are being redesigned and are not part of this release.
- **Internal working reports** (`out/`): the reports written during the analysis, mostly in Chinese; the numbers used here are copied from them into the English tables and checked.
- **Frozen sets and backups** (`archive/`): copies of the repository's own files at each freeze, for checking that nothing changed.
- **Archived web pages** (`external/`): third-party pages saved as evidence. They belong to their publishers and are not copied here; `sources/sources_index.csv` lists each one with its address and SHA-256, so the saved copy can be found and checked in the repository.
- **Source data** (`raw/`): third-party datasets; see each dataset for its licence.
- **Process record** (`validation/en/maps_br_bk_identification_log.md`, kept in the repository): how the composers of the MAPS prefixes br and bk were identified. It is a record of the search, not evidence; the evidence for each MAPS assignment is in `validation/maps_prefixes_sources.csv`.
