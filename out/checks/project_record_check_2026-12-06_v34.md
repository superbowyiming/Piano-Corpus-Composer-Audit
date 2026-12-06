# Check of docs/PROJECT_RECORD.md against the earlier README (2026-12-06, v34)

Purpose A. Each paragraph (block of non-empty lines) of the README before this round (`out/checks/backup_2026-12-06_v34/README.md`) is looked up, character for character, among the paragraphs of the new `README.md` and of `docs/PROJECT_RECORD.md`. Written by a one-off script in the scratchpad.

| Result | Paragraphs |
|---|---|
| kept in README.md, identical | 10 |
| moved to docs/PROJECT_RECORD.md, differs only in the name of the frozen set (v33 to v34, earlier end v32 to v33) | 3 |
| moved to docs/PROJECT_RECORD.md, identical | 46 |

| Paragraph | Begins | Result |
|---|---|---|
| 1 | # Piano repertoire corpus metadata aligned to MusicBrainz | kept in README.md, identical |
| 2 | Start here: [release/README.md](release/README.md) | moved to docs/PROJECT_RECORD.md, identical |
| 3 | Index of all scripts: [docs/SCRIPTS.md](docs/SCRIPTS.md) | moved to docs/PROJECT_RECORD.md, identical |
| 4 | ## About this repository | moved to docs/PROJECT_RECORD.md, identical |
| 5 | This repository aligns the composers of several piano corpora and refe | moved to docs/PROJECT_RECORD.md, identical |
| 6 | ## Key findings | kept in README.md, identical |
| 7 | - Only 29.3% of the 10,485 composers in the IMSLP piano list could be  | moved to docs/PROJECT_RECORD.md, identical |
| 8 | **World regions and era.** MusicBrainz nationality and IMSLP nationali | moved to docs/PROJECT_RECORD.md, identical |
| 9 | / List / Composers with a nationality (MB / IMSLP) / Europe % (MB / IM | kept in README.md, identical |
| 10 | With either source every corpus has a larger share in Europe than the  | moved to docs/PROJECT_RECORD.md, identical |
| 11 | Tables 14 and 16 count only composers with both a nationality and an I | moved to docs/PROJECT_RECORD.md, identical |
| 12 | **Merged nationality (supplement).** From 2026-11-24 the results used  | moved to docs/PROJECT_RECORD.md, identical |
| 13 | Figures are being redesigned and are not included here. | kept in README.md, identical |
| 14 | ## Results | moved to docs/PROJECT_RECORD.md, identical |
| 15 | The tables behind these findings are in [`results/`](results/), with a | moved to docs/PROJECT_RECORD.md, identical |
| 16 | ## Data sources and licences | kept in README.md, identical |
| 17 | / List / Source / Date / | moved to docs/PROJECT_RECORD.md, identical |
| 18 | The papers and dataset pages quoted here are archived in `external/sou | kept in README.md, identical |
| 19 | Reference data: a local MusicBrainz snapshot (last replication 2026-11 | kept in README.md, identical |
| 20 | **Licences.** This repository does not set licence terms for any of th | kept in README.md, identical |
| 21 | --- | kept in README.md, identical |
| 22 | ## Project overview | moved to docs/PROJECT_RECORD.md, identical |
| 23 | This repository supports a PhD project on piano repertoire corpora. So | moved to docs/PROJECT_RECORD.md, identical |
| 24 | - **Purpose A, corpus selection-bias analysis.** Composer level: which | moved to docs/PROJECT_RECORD.md, identical |
| 25 | The aim is an auditable alignment rather than a cleaned dataset: every | moved to docs/PROJECT_RECORD.md, identical |
| 26 | ## Current status | moved to docs/PROJECT_RECORD.md, identical |
| 27 | - **Frozen data.** The data behind `results/` were first frozen at com | moved to docs/PROJECT_RECORD.md, differs only in the name of the frozen set (v33 to v34, earlier end v32 to v33) |
| 28 | Coverage of the four main lists (`results/table1_coverage.csv`; MB bir | moved to docs/PROJECT_RECORD.md, identical |
| 29 | / / IMSLP piano list / GiantMIDI-Piano candidate list (2026) / GiantMI | moved to docs/PROJECT_RECORD.md, identical |
| 30 | The merged nationality uses MusicBrainz nationality where it exists, o | moved to docs/PROJECT_RECORD.md, identical |
| 31 | The row "At least one IMSLP nationality category" counts every compose | moved to docs/PROJECT_RECORD.md, identical |
| 32 | ## Folders | moved to docs/PROJECT_RECORD.md, identical |
| 33 | / Folder / Contents / | moved to docs/PROJECT_RECORD.md, identical |
| 34 | ## Files used for the presentation | moved to docs/PROJECT_RECORD.md, identical |
| 35 | This list started from `out/bias_chapter/presentation_index.md`, a wor | moved to docs/PROJECT_RECORD.md, identical |
| 36 | / Path / Contents / | moved to docs/PROJECT_RECORD.md, identical |
| 37 | Method and review records (era mismatches, unverified matches, risky m | moved to docs/PROJECT_RECORD.md, identical |
| 38 | ## Scripts | moved to docs/PROJECT_RECORD.md, identical |
| 39 | The full order that produced the frozen results is in [`docs/METHODS.m | moved to docs/PROJECT_RECORD.md, identical |
| 40 | 1. `stage1_composer_alignment.py`: stage 1 composer alignment, includi | moved to docs/PROJECT_RECORD.md, identical |
| 41 | Scripts not to re-run: | moved to docs/PROJECT_RECORD.md, identical |
| 42 | - **The pipeline scripts.** The data were last changed at commit 0aaca | moved to docs/PROJECT_RECORD.md, differs only in the name of the frozen set (v33 to v34, earlier end v32 to v33) |
| 43 | ## Data sources and dates | moved to docs/PROJECT_RECORD.md, identical |
| 44 | / List / File / Origin and date / | moved to docs/PROJECT_RECORD.md, identical |
| 45 | Reference data: | moved to docs/PROJECT_RECORD.md, identical |
| 46 | - **MusicBrainz:** a local snapshot. Last replication date 2026-11-04  | moved to docs/PROJECT_RECORD.md, identical |
| 47 | Stored responses are kept under `out/bias_chapter/`. | moved to docs/PROJECT_RECORD.md, identical |
| 48 | Reuse is subject to each dataset's own licence. | moved to docs/PROJECT_RECORD.md, identical |
| 49 | ## Reproducing | kept in README.md, identical |
| 50 | - **Database.** The scripts need the local MusicBrainz database, run w | moved to docs/PROJECT_RECORD.md, identical |
| 51 | ## Names | moved to docs/PROJECT_RECORD.md, identical |
| 52 | Names used in reports and in the thesis: | moved to docs/PROJECT_RECORD.md, identical |
| 53 | - Lists: IMSLP piano list (For piano category); GiantMIDI-Piano candid | moved to docs/PROJECT_RECORD.md, identical |
| 54 | Older names that remain in file names, column names and earlier report | moved to docs/PROJECT_RECORD.md, identical |
| 55 | / Old name / Where / Means / | moved to docs/PROJECT_RECORD.md, identical |
| 56 | ## Fingerprints | moved to docs/PROJECT_RECORD.md, identical |
| 57 | - **What is recorded.** CLAUDE.md, the index and the reports record th | moved to docs/PROJECT_RECORD.md, differs only in the name of the frozen set (v33 to v34, earlier end v32 to v33) |
| 58 | ## More detail | moved to docs/PROJECT_RECORD.md, identical |
| 59 | / File / What it is / | moved to docs/PROJECT_RECORD.md, identical |
