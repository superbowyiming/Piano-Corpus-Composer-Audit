# Piano repertoire corpus metadata aligned to MusicBrainz

This repository looks at which composers are in widely used piano music datasets (MAESTRO, GiantMIDI-Piano, PBSCR, SMD and the MAPS MUS part) and how they compare with a broad reference: the composers of IMSLP's category For piano. The composers of each list are matched to MusicBrainz, and their nationality, birth years and IMSLP period are compared, to show how the way each corpus was selected shapes who is in it. It is part of a PhD research project, and every value can be traced to MusicBrainz, IMSLP or the source list. A second use, the MAESTRO work-level alignment kept for later repertoire selection, is in [`release/work_alignment/`](release/work_alignment/) and is not used in the bias analysis.

## Key findings

- Only 29.3% of the 10,485 composers in the IMSLP piano list could be matched to MusicBrainz (table 1). The rate rises from 19.3% for composers with one work in the list to 67.6% for those with 100 works or more (table 3).
- MusicBrainz gives a nationality for 2,831 of these composers and IMSLP nationality categories for 8,292; the two are different databases and are reported side by side (table 15). Brazil is 1.4% of composers with a MusicBrainz nationality (table 2), but Brazilian people are 10.51% of composers with an IMSLP nationality category (weighted 1/n; table 4). With the merged nationality, Brazil is 10.5%, fourth after the United States, France and Germany (table 2).
- Brazilian people are 1.3% of the composers with an IMSLP nationality category in the authors' 2022 candidate list but 5.0% in the GiantMIDI-Piano candidate list (2026), where 82.8% of them are not in the authors' 2022 candidate list (table 4). Of the 190 Brazilian composers in the authors' 2022 candidate list, 33 (17.4%) entered the GiantMIDI-Piano composer table, the 2,786 composers that its authors describe as manually checked, against at most 16.8% of all composers with a category (table 4).
- Only 1 of the 43 MAESTRO composers was born in 1900 or later (table 5).
- PBSCR 100 takes 2.7% of the 3,726 composers in the PBSCR metadata, but 8.8% of those in the IMSLP nationality category Russian people and 4.6% of those in German people, against 0.9% of those in American people and none of the 14 in Brazilian people (table 6). Its authors chose it by the total amount of bootleg score data available on IMSLP ([`docs/METHODS.md`](docs/METHODS.md), section 3.7).
- Of the 130 composers whose nationality in the GiantMIDI-Piano composer table disagrees with MusicBrainz, 17 were classified as errors in that table, for example Johannes Brahms and Francis Poulenc listed as British (table 7). Checked against saved pages of IMSLP, Wikipedia and two printed sources, the reasons of 82 rows are supported, 48 partly supported, none unsourced and none contradicted ([`docs/METHODS.md`](docs/METHODS.md), section 4.7).

**World regions and era.** MusicBrainz nationality and IMSLP nationality categories are reported separately (tables 15 to 17). The reference is the IMSLP piano list, restricted to its composers with a nationality from the same source. The outside-Europe ratio divides a corpus's composers from outside Europe by the number expected with the reference's regional shares, first overall and then period by period (era-adjusted, table 16):

| List | Composers with a nationality (MB / IMSLP) | Europe % (MB / IMSLP) | Outside-Europe ratio, overall (MB / IMSLP) | Outside-Europe ratio, era-adjusted (MB / IMSLP) |
|---|---|---|---|---|
| IMSLP piano list, the reference | 2,831 / 8,292 | 78.21 / 66.00 | 1 / 1 | 1 / 1 |
| GiantMIDI-Piano composer table | 1,557 / 2,488 | 83.56 / 79.12 | 0.76 / 0.61 | 0.87 / 0.69 |
| PBSCR 100 | 93 / 100 | 97.85 / 96.25 | 0.10 / 0.11 | 0.16 / 0.17 |
| MAESTRO | 43 / 43 | 95.35 / 94.19 | 0.11 / 0.14 | 0.18 / 0.24 |
| SMD | 11 / 11 | 100.00 / 95.45 | too few / too few | too few / too few |
| MAPS MUS | 21 / 23 | 100.00 / 100.00 | too few / 0.00 | too few / too few |

With either source, every corpus has a larger share in Europe than the reference (table 15), and every outside-Europe ratio that can be computed is below 1; the era-adjusted ratios are only a little higher than the overall ones, so era explains only a small part of the gap (table 16). Among composers in IMSLP's Romantic period category, 14.76% to 23.64% of the IMSLP piano list are from outside Europe, against 12.60% to 15.26% of the GiantMIDI-Piano composer table, 2.58% to 4.14% of PBSCR 100 and 0.00% to 2.00% of the 25 in MAESTRO (table 17). "Too few" means that fewer than 5 composers would be expected; regions are the six M49 regions of the United Nations Statistics Division, and "outside Europe" counts nationality, not ethnicity or musical tradition.

Figures are being redesigned and are not included here.

More on these findings (how the reasons behind table 7 were checked, the merged nationality, Vladimir Horowitz in MAESTRO, and the coverage of the four main lists) is in [`docs/PROJECT_RECORD.md`](docs/PROJECT_RECORD.md), section "Notes on the findings".

## Start here

- [`release/README.md`](release/README.md): the files for readers outside the project (summary, methods, results tables, validation files and an index of the archived sources), in one folder.
- [`results/README.md`](results/README.md): what each of the 18 results tables contains, with its lists, denominators and sources.
- [`docs/METHODS.md`](docs/METHODS.md): the methods, for readers who do not program.

## Data sources and licences

| List | Source | Date | Licence |
|---|---|---|---|
| IMSLP piano list (For piano category) | Crawled by the author from IMSLP's Category:For_piano, leaving out pages whose Instrumentation field contains arr, 4 hands, 2 pianos, duet, orchestra or strings (`raw/imslp_piano_solo.csv`; despite its file name, the file holds this crawl) | Reflects IMSLP on 2026-10-14 (inferred from the file's last modification time) | Not recorded here; see IMSLP |
| GiantMIDI-Piano candidate list (re-created 2026) | Our re-run of the GiantMIDI-Piano `dataset.py` (`raw/full_music_pieces.tsv`): the candidate list before the YouTube search and the piano-solo check | 2026-09-15 | Not recorded here; see the GiantMIDI-Piano repository |
| GiantMIDI-Piano candidate list (authors' 2022 release) | `resources/full_music_pieces.csv` in the GiantMIDI-Piano authors' repository (not copied into `raw/`) | Commit 3d22a5d3, 2022-01-21 | Not recorded here; see the GiantMIDI-Piano repository |
| GiantMIDI-Piano composer table | `composers_manually_checked.csv` from the GiantMIDI-Piano authors' repository (`raw/composers_manually_checked.csv`); the authors' paper (Kong, Li, Chen and Wang, TISMIR 5(1), 2022, doi 10.5334/tismir.80, section 4.3) says that the nationalities of its 2,786 composers were obtained from Wikipedia and later manually checked | First appeared in commit f00c0723, 2021-11-02 | Not recorded here; see the GiantMIDI-Piano repository |
| MAESTRO v3.0.0 | MAESTRO v3.0.0 metadata (`raw/maestro-v3.0.0.csv`), the same file as in Zenodo record 4734828 (same MD5); Hawthorne et al., ICLR 2019 (arXiv 1810.12247 v5) | Version 3.0.0, published on Zenodo 2020-11-30 | CC BY-NC-SA 4.0, as stated on the archived MAESTRO dataset page |
| SMD | File list compiled by hand from the SMD dataset folder SMD-piano_v2 (`raw/SMD_files.csv`); Müller, Konz, Bogler and Arifi-Müller, ISMIR 2011, late-breaking paper | The folder corresponds to version 2.0 on Zenodo (record 13753319, published 2024-09-12), by its name and its 50 MIDI files | Not recorded here; see the dataset |
| MAPS MUS part | File list compiled from the MAPS dataset folder (`raw/maps_mus_pieces.csv`); composers identified from archived piano-midi.de pages | Prefixes br and bk assigned on 2026-11-29 | Not recorded here; see the dataset |
| PBSCR IMSLP piano metadata | The authors' metadata file `raw/PBSCR_all_metadata.json` (Jain, Bunn, Pham and Tsai, TISMIR 7(1), 2024) | Not recorded | Not recorded here; see the dataset |
| PBSCR 100-composer labelled set | `raw/pbscr/100_class_list.txt` from the repository HMC-MIR/PBSCR | Downloaded 2026-11-23 from commit 16fbe00f | Not recorded here; see the dataset |

The papers and dataset pages quoted here are archived in `external/sources_2026-12-02_names/` (`manifest.csv` gives the URL, time and SHA-256 of each).

Reference data: a local MusicBrainz snapshot (last replication 2026-11-04 00:22:23 UTC); IMSLP nationality categories fetched 2026-11-21; IMSLP period categories fetched 2026-11-22; Wikidata queried 2026-11-20 (used only as a robustness check).

**Licences.** This repository does not set licence terms for any of these datasets; see the original dataset for its licence. The folder `raw/` contains third-party data (copies or extracts of the lists above), and `out/` contains stored responses from IMSLP, Wikidata and other services.

## Method in brief

Each list is matched to a local copy of MusicBrainz on its own, with the same rules: through the IMSLP link of a MusicBrainz composer where there is one, otherwise by exact name, sort name or alias, with checks of birth and death years; uncertain matches are left empty. The few composers of SMD and MAPS MUS were assigned by hand and confirmed by the author. A manual review then rejected or accepted individual matches, and its decisions are kept in `validation/`. Nationality comes from two sources that are reported separately: the MusicBrainz area of each composer, traced up to a country where needed, and IMSLP's nationality categories. Regions are the six M49 regions, era is the IMSLP period category, and each corpus is compared with the IMSLP piano list, overall and period by period. The full method is in [`docs/METHODS.md`](docs/METHODS.md). Use of AI: the author designed the study, set the rules for matching and classification and checked the results; the analysis code was written and run by Claude Code (Anthropic), an AI coding assistant, under the author's direction ([`docs/METHODS.md`](docs/METHODS.md), section 4.7).

## Limitations

- Many composers cannot be found in MusicBrainz, and the fewer works a composer has in a list, the less often they are found (tables 1 and 3).
- Nationality has no single answer: MusicBrainz records an area and IMSLP a nationality category, and a composer can have several IMSLP categories. The two sources are therefore reported separately; a merged version is kept only as a supplement.
- The GiantMIDI-Piano composer table, which its authors describe as manually checked, has clear errors, for example Brahms and Poulenc listed as British (table 7). Its own nationality values are compared with MusicBrainz, not used as a source.
- The reference is IMSLP as crawled in October 2026. Composer pages are added to IMSLP over time (in a sample, the pages of Brazilian composers missing from the authors' 2022 candidate list were all created in 2020 or later), so a corpus built from an earlier IMSLP may differ from the reference partly because of the snapshot.

## Reproducing

The scripts need a local MusicBrainz database; the one used here was last replicated on 2026-11-04 and was run with Docker, with the configuration in `musicbrainz-docker/` (kept locally, not part of the repository). Several analysis scripts read only stored outputs and saved responses and do not need the database. The order of the scripts is in [`docs/METHODS.md`](docs/METHODS.md), section 9.2, and the details are in [`docs/PROJECT_RECORD.md`](docs/PROJECT_RECORD.md) (sections "Scripts" and "Reproducing").

## How to cite

Yiming Li. *Piano repertoire corpus metadata aligned to MusicBrainz*. 2026.

---

Maintenance records (status, folders, scripts, sources and dates, names, fingerprints and the frozen sets) are in [`docs/PROJECT_RECORD.md`](docs/PROJECT_RECORD.md); every script is described in [`docs/SCRIPTS.md`](docs/SCRIPTS.md).
