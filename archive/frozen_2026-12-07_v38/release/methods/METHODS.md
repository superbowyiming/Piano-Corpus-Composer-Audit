# Methods: composer metadata for seven piano lists, aligned to MusicBrainz

This document describes how the composer data behind the results in `results/` were produced. It is written for readers who do not program. Every rule, threshold and number below was copied from the code or from an existing report in this repository, and each section says where. "Script `x.py`, function `f`" means the rule is in that function of that file; "report `y.md`, section N" means the number is printed there. Most reports under `out/` are written in Chinese; the result tables in `results/` and the English copies of the judgement tables in `validation/en/` are in English.

Status: the data were first frozen at commit 09e9690 and last changed at commit e0a9407 (2026-11-30, the author's reversal of the Émile Wesly rejects); the class and the confidence of one row of table 7 (Martín Lazare) were changed by the author on 2026-12-04 (section 4.7); the current frozen set is `archive/frozen_2026-12-07_v38/` (section 9.5). "The author" is the person who carried out this study and directed the work. Judgements are described by their basis (a source, a stated rule, or "no citable source yet"); checks by the author are given with their dates, and the use of AI is described in section 4.7.

Terms used throughout:

- **MB**: MusicBrainz, an open music encyclopedia. We use a local copy of its database.
- **key**: one composer name exactly as written in a source list, after removing entries that are not people. All counts in this document are counts of keys or of MB composers, never of works, unless a row count is named explicitly.

---

## 1. Overview

The project asks which composers appear in widely used classical piano datasets, and how their nationalities and birth years compare with a broad reference list of piano works on IMSLP (the works in IMSLP's category For piano, with some instrumentations left out; section 2.1). For each composer in seven lists we try to find the same person in MusicBrainz, take a nationality and a birth year from there (with a second nationality source, IMSLP's own nationality categories), and then count composers by nationality, world region and birth period.

The workflow, in order:

1. **Sources.** Seven composer lists: the IMSLP piano list (For piano category), the GiantMIDI-Piano candidate list (re-created 2026), the GiantMIDI-Piano composer table, MAESTRO v3.0.0, SMD, the MAPS MUS part and the PBSCR IMSLP piano metadata, with the PBSCR 100-composer labelled set as a subset of the last; the GiantMIDI-Piano candidate list (authors' 2022 release) is used for one comparison. After this list they are called the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the authors' 2022 candidate list, the GiantMIDI-Piano composer table, MAESTRO, SMD, MAPS MUS, the PBSCR metadata and PBSCR 100. Three reference sources: the local MusicBrainz database, IMSLP categories and Wikidata. Section 2.
2. **Matching to MusicBrainz.** Each list is matched to MB composers separately, with the same exact-name rules. No fuzzy matching or machine learning decides a match. Section 3.
3. **Manual review.** Suspicious matches (birth years that disagree, matches whose years cannot be checked, matches with risky features) were reviewed against the evidence recorded for each case (IMSLP pages or the report section that listed it); 117 matches were removed and 2 were added (two further rejects were reversed on 2026-11-30, section 4.5). Section 4.
4. **Checks.** Birth years from Wikidata and random samples measure how often matches are right, with 95% Wilson intervals. Section 5.
5. **Nationality and birth year.** Nationality comes from two sources, reported side by side: the MB area of the matched person, mapped to a country, and IMSLP's own nationality categories. A merged version (MB where it has one, otherwise IMSLP) is reported only as a supplement (section 6.4). Birth year comes from MB. Sections 6 and 7.
6. **Statistics.** Descriptive counts and percentages by country, world region, 50-year birth period and IMSLP period category, ratios against the IMSLP piano list (also adjusted for era or for birth-year group, the latter with exact 95% intervals), and selection rates. Sections 7.1 and 8; the result tables are `results/table1_coverage.csv` to `results/table21_birthyear_expected.csv`.

---

## 2. Data sources

### 2.1 The composer lists

Source for the row and key counts in this section: a read-only count of the files in `raw/` made for this document with the project's own exclusion function (`stage1_composer_alignment.py`, function `is_excluded`), checked against the expected values written in `stage1_composer_alignment_r3.py` (constant `EXPECTED`) and `stage3_composer_master.py` (constant `EXPECTED_EXCLUDED`).

**Non-person entries.** `is_excluded` removes a name when, ignoring case, it is "anonymous", "various" or "traditional", ends with " - pseudonym", or starts with "folk songs,". This removes 7 IMSLP keys (378 rows: Anonymous, Various, Cramer - Pseudonym, Ottaviano - Pseudonym, and three "Folk Songs, ..." entries) and 41 GiantMIDI-Piano candidate list (2026) keys (942 rows, all "Folk Songs, ...").

| List | File in `raw/` | How it was obtained | Date | Fields used | Composers (keys) after removing non-persons |
|---|---|---|---|---|---|
| IMSLP piano list (For piano category) | `imslp_piano_solo.csv` (despite its file name, the file holds this crawl of Category:For_piano) | Crawled from the IMSLP wiki API with a crawler provided by the author (`imslp_crawler.py`, function `get_category_titles`: the members of Category:For_piano; function `parse_wikitext`: pages whose Instrumentation field contains arr, 4 hands, 2 pianos, duet, orchestra or strings are left out). | Crawl finished about 2026-10-14 (file modification time) | Composer, Year, URL | 10,485 (10,492 before; 53,825 rows) |
| GiantMIDI-Piano candidate list (re-created 2026) | `full_music_pieces.tsv` | Produced on 2026-09-15 by re-running the GiantMIDI authors' `dataset.py` in a lightly modified version provided by the author. It is the list of candidate pieces made before the GiantMIDI YouTube search and piano-solo filtering, so it is not the GiantMIDI-Piano corpus itself. | File written 2026-09-15 | surname, firstname (key "surname, firstname"), birth, death; nationality kept for comparison only | 27,386 (27,427 before; 212,614 rows) |
| GiantMIDI-Piano composer table | `composers_manually_checked.csv` | Published by the GiantMIDI authors in their repository (first in commit f00c0723, 2021-11-02). Their paper (Kong, Li, Chen and Wang, GiantMIDI-Piano, TISMIR 5(1), published 2022-05-12 (doi 10.5334/tismir.80)), section 3.1: 'As the automatically parsed meta-information of composers from the Internet is incomplete, we manually check the nationalities, births, and deaths for 2,786 composers.' Section 4.3: 'The nationalities of 2,786 composers are initially obtained from Wikipedia and are later manually checked.' | 2021 | composer_name, birth, death; nationality kept for comparison | 2,783 (2,786 rows minus Malay, French and Czech Folk Songs) |
| MAESTRO v3.0.0 | `maestro-v3.0.0.csv` | Public dataset release, the same file as in Zenodo record 4734828 (doi 10.5281/zenodo.4734828; same MD5). Dataset page: 'We partnered with organizers of the International Piano-e-Competition for the raw data used in this dataset.' and 'Repertoire is mostly classical, including composers from the 17th to early 20th century.' Paper: Hawthorne et al., 'Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset', ICLR 2019 (arXiv 1810.12247 v5). | v3.0.0, published on Zenodo 2020-11-30 | canonical_composer | 43 MB composers (1,276 rows, 60 composer strings) |
| SMD | `SMD_files.csv` | File list compiled by hand by the author from the SMD dataset folder SMD-piano_v2. Müller, Konz, Bogler and Arifi-Müller, 'Saarland Music Data (SMD)', ISMIR 2011, late-breaking paper: 'one finds audio recordings along with perfectly synchronized MIDI files for 50 pieces or movements from the Western piano music literature' and 'The pieces were performed by students of the Hochschule für Musik Saar on a hybrid acoustic/digital piano (Yamaha Disklavier).' The folder is taken to be version 2.0 on Zenodo (record 13753319, doi 10.5281/zenodo.13753319, file SMD-piano_v2.zip, published 2024-09-12): it has the same name and 50 MIDI files; the zip itself was not compared. | 2026-11-23 | file name (composer = text before the first underscore) | 11 |
| MAPS MUS part | `maps_mus_pieces.csv` | Compiled by the author from the MAPS dataset folder. | 2026-11-23 | piece_code (composer prefix) | 24 (158 pieces, 270 recording rows) |
| PBSCR IMSLP piano metadata | `PBSCR_all_metadata.json` | The authors' released metadata file. | file dated 2024-09-13 | top-level composer keys | 3,726 (3,729 minus 3 non-persons) |
| PBSCR 100-composer labelled set | `pbscr/100_class_list.txt` | Downloaded unchanged from the authors' repository HMC-MIR/PBSCR, commit 16fbe00f. The authors chose the 100 composers by the amount of bootleg score data on IMSLP (section 3.7). | 2026-11-23 | composer keys | 100 (all found in the PBSCR IMSLP piano metadata) |
| GiantMIDI-Piano candidate list (authors' 2022 release) | not in `raw/`; composer keys in `out/stage1_composer/composer_map_giantmidi_authors2022.csv` | The authors' `resources/full_music_pieces.csv` (commit 3d22a5d3, 2022-01-21). Used only for the analysis of which IMSLP composers entered the GiantMIDI-Piano composer table (section 8.6). | 2022 | composer keys | 18,032 (35 non-persons removed) |

Sources for the descriptions: report `out/bias_chapter/data_provenance.md`, sections 1 and 6, on the IMSLP crawler and the GiantMIDI-Piano candidate list (2026); `out/bias_chapter/nationality_comparison_r3.md`, section 1 (non-persons of the composer table); `out/bias_chapter/new_corpora.md`, "data sources" and section B (SMD, MAPS, PBSCR); `out/bias_chapter/new_corpora_step2.md`, "data sources", sections C.2 and D (MAPS piece counts, PBSCR 100); `out/bias_chapter/data_change_2026-11-29.md`, section 1 (the 24 MAPS composers); `out/bias_chapter/imslp_nationality_2022.md`, section 1 (the authors' 2022 candidate list). The papers and dataset pages quoted in the table (GiantMIDI-Piano, MAESTRO, SMD) are archived in `external/sources_2026-12-02_names/pages/` (files 001, 003, 004, 005, 008, 011 and 012; `manifest.csv` in the same folder).

**Known problems of the lists:**

- **IMSLP piano list (For piano category).** The Year column mixes composition and publication information, because the crawler takes the first non-empty of "Year/Date of Composition", "First Publication" and "Year of First Publication" (`data_provenance.md`, section 6.2). We use it only as "earliest work year", never as a birth or composition year. The instrumentation filter drops pages whose Instrumentation text contains any of the substrings arr, 4 hands, 2 pianos, duet, orchestra or strings, so a few unrelated words are also caught. The Composer field can name an arranger rather than the composer.
- **GiantMIDI-Piano candidate list (re-created 2026).** No composer has more than 200 rows; 88 composers have exactly 200. The authors' code has no such limit. The likely cause is that IMSLP's "next 200" page requests were answered by an IMSLP bot-check page: the last such download left on disk is a bot-check page written in the same minute as the list. The bot-check file is direct evidence for that last request only; the other requests are inferred (`data_provenance.md`, section 6.1). Row counts from this list are therefore used only as a reference, and composers are counted as keys. Its own nationality column is "unknown" in 51.1% of rows and birth in 48.8% of rows, and it is unreliable: all 127 rows of Frédéric Chopin and all 200 rows of Johann Sebastian Bach are labelled British. These values are never used as nationality.
- **GiantMIDI-Piano composer table.** Despite the authors' description, it contains clear errors (Johannes Brahms and Francis Poulenc are labelled British; `out/stage3_composer_authors2022/composer_master_report.md`, sections 4 and 5). One row has "British" in the name field; it is kept in the denominator as unmatched. One name (Charles Collin) carries the dates and nationality of a different person of the same name.
- **MAESTRO.** The year column is the performance year (2004 to 2018) and is not used. 27 composer strings of the form "A / B" (54 rows) do not say who is the composer; the roles were set by hand (sections 3.6 and 3.10). Five rows were found to name the wrong composer (`out/stage3_composer/composer_master_report.md`, section 8.2). One of them, "Valse-Caprice No. 6 from Soirees de Vienne" under Schubert, is Liszt's piece and was credited to Liszt on 2026-11-30 under the RDA rule (section 3.10). The other four (for example Debussy for Chopin's Barcarolle, Op. 60) were left unchanged as known errors.
- **SMD and MAPS.** The composer of each file was assigned by hand, not by an automatic match (section 3.6). The MAPS MIDI files have no text events naming a title or composer (`new_corpora_step2.md`, section B.1), so the MAPS composers were identified from archived piano-midi.de pages. The eight pieces with the prefixes bk and br (21 of 270 recording rows) were left out until 2026-11-29 and are now counted (section 3.6); one bk composer is not identified.
- **PBSCR.** The key is an IMSLP category name written with underscores and URL encoding; it is decoded (section 3.7).

### 2.2 Reference data

| Source | What we used | Date | Where it is stored |
|---|---|---|---|
| MusicBrainz (local mirror, PostgreSQL 18.3 in `musicbrainz-docker/`) | artist names, sort names, aliases, type, birth and death years, area and birth area; composer relations to works; IMSLP links of artists; the "part of" hierarchy of areas | last replication 2026-11-04 (schema sequence 31, replication sequence 190240) | local database; read with SELECT only |
| IMSLP categories | members of the 130 nationality categories under Category:People by nationality, of Category:People unclassified by nationality, and of the 8 categories under Category:People by time period; 60 composer pages; first revision dates of 80 composer pages | 2026-11-21 (nationality), 2026-11-22 (periods, pages, dates) | `out/bias_chapter/imslp_nationality_probe/`, `imslp_period_probe/`, `imslp_page_dates/` |
| Wikidata | one SPARQL query: every human (P31 = Q5) with an IMSLP ID (P839), with date of birth (P569) and citizenship (P27); 21,200 result rows | 2026-11-20 | `out/bias_chapter/wikidata_probe/` |
| IMSLP composer pages (birth years) | the person template (fields `Born Year`, `Birth Date`, `Flourished`) of the composer page of every IMSLP key of the six lists of tables 19 to 21, read through the IMSLP API: 222 requests of up to 50 pages, 11,100 keys, 3 pages missing (section 7.1) | 2026-12-07 | `out/bias_chapter/imslp_birthyear_probe_2026-12-07/` (`responses.json`, `meta.json`) |

Dates are given as YYYY-MM-DD. Dates of web requests and of the MusicBrainz mirror are UTC dates; other dates are New Zealand dates. The MB date was read for this document from the table `musicbrainz.replication_control` (read-only query). The other dates are the start times written in the saved `meta.json` or `main_meta.json` files of each folder. Every saved folder holds the raw responses, and the scripts read them instead of contacting the service again (section 9.4).

---

## 3. Matching composers to MusicBrainz

### 3.1 Principles

- **Each list is matched on its own**, with the same rule functions, and gets its own match table (`out/stage1_composer/composer_map_*.csv`). Lists are compared only afterwards, through the MB composer identifier (the MB "gid"). One list's matches are never used to match another list.
- **Only exact matches after normalisation.** No fuzzy string matching, no phonetic matching and no machine learning is used to accept a match. Two diagnostic scripts do use similarity scores, but only to list possible candidates for people to look at: `bias_unmatched_check.py` (rapidfuzz `fuzz.ratio` of at least 88) and `bias_unmatched_audit.py` (difflib ratio of at least 0.85). Neither adopts any match.
- **When in doubt, leave it unmatched.** Several candidates that are different people give no match.

The matching ran in two rounds: stage 1 (`stage1_composer_alignment.py`) and a revision called r3 (`stage1_composer_alignment_r3.py`), which only looks at keys that stage 1 left without a usable match. Then the manual review table was applied (section 4).

### 3.2 Normalising names

Source: `stage1_composer_alignment.py`, functions `normalize` and `flip_comma_name`.

Before any comparison, both the source name and the MB name pass through `normalize`:

1. Unicode NFKD decomposition, then all combining marks (accents) are removed, so "Dvořák" and "Dvorak" compare equal.
2. Five dash characters (U+2010, U+2011, U+2012, U+2013, U+2212) become a plain hyphen; three apostrophe characters (right and left single quotation marks, modifier letter apostrophe) become a plain apostrophe.
3. Letters that do not decompose are replaced: ø to o, ł to l, đ and ð to d, þ to th, æ to ae, œ to oe, ß to ss (upper and lower case).
4. Leading and trailing spaces are removed, runs of spaces become one space, and the text is case-folded (lower case).

`flip_comma_name` turns "Surname, Given" into "Given Surname" when the name has exactly one comma and both parts are non-empty. If the given part ends with an apostrophe, no space is added ("Albert, Charles d'" becomes "Charles d'Albert").

Known side effect: NFKD also changes some Cyrillic letters (й becomes и). Both sides pass through the same function, so this does not cause wrong matches.

Middle names, initials, prefixes such as "Sir" and suffixes such as "Jr." are **not** removed by `normalize`. Only the r3 rules handle them (section 3.5).

### 3.3 Stage 1: four exact steps

Source: `stage1_composer_alignment.py`, functions `build_indexes`, `candidate_steps`, `resolve`, `same_person_dates`, `rank`.

For each key the steps are tried in this order, and the first step that finds any candidate decides:

1. **imslp_url** (IMSLP piano list, GiantMIDI-Piano candidate list (2026) and GiantMIDI-Piano composer table). In MB, an artist can carry a link to its IMSLP composer page (link type "IMSLP", artist to URL). The part after "Category:" in that link, URL-decoded with underscores turned into spaces, must equal the key. This works for every MB artist, whether or not MB lists works for them.
2. **sort_name** (keys with a comma). The key equals the artist's MB sort name ("Liszt, Franz").
3. **name**. The key, and for comma keys also the flipped form, equals the artist's MB name.
4. **alias**. The same forms equal one of the artist's MB aliases (alias name or alias sort name).

Steps 2 to 4 only consider MB artists that are credited as composer (link type "composer", artist to work) of at least one work. This avoids matching a composer to a singer or band of the same name. Link types are looked up by name and entity types in the database, never typed in by number.

What happens with the candidates of the deciding step:

```
if exactly one candidate:            accept it
else if all candidates have the same birth year and death year
        (and not both empty):         treat them as duplicate MB entries of one person;
                                      take the one with most composer works, then the
                                      lowest MB database id ("picked_duplicate")
else:                                 no match ("ambiguous_unresolved")
```

One hand-made exception: for MAESTRO's "Johann Strauss" the candidate with most works is taken, and the script stops unless that candidate is the one born 1825 and died 1899.

### 3.4 Year checks in stage 1

Source: `stage1_composer_alignment.py`, functions `year_conflict`, `alias_verification`, `apply_flags`, and the constants at the top of the file.

Stage 1 compares years in two ways, and they have different effects.

**Alias matches must be confirmed by years** (IMSLP piano list and GiantMIDI-Piano candidate list (2026) only). An alias match counts as usable only if years were actually compared and agree:

- GiantMIDI: every pair that can be compared (source birth with MB birth, source death with MB death) differs by at most 1 year (constant `ALIAS_GIANTMIDI_TOLERANCE = 1`).
- IMSLP: every work year of the composer (the first four-digit year from 1000 to 2029 in the Year text, function `first_year`) lies between MB birth year + 5 and MB death year + 10 (constants `IMSLP_EARLY_MARGIN = 5`, `IMSLP_LATE_MARGIN = 10`); a missing MB year removes that bound.
- If MB has no years, the source has no years, or nothing can be compared, the alias match is "alias_unverified" and **not usable**.

MAESTRO alias matches are not checked this way, because MAESTRO has no years.

**Year conflicts are only flagged, not rejected**, for matches made by name, sort name or alias (not by imslp_url):

- GiantMIDI: both the birth years and the death years differ by more than 10 (constant `YEAR_CONFLICT_GAP = 10`).
- IMSLP: more than 30% of the composer's dated rows have a year earlier than MB birth year + 5 (constant `IMSLP_EARLY_SHARE = 0.30`).

A flagged match gets "_year_conflict" added to its method name and low confidence, but stays usable. These flags were one of the inputs of the manual review (section 4).

### 3.5 Revision r3: two extra rules for keys stage 1 left unmatched

Source: `stage1_composer_alignment_r3.py`, functions `parse_source_name`, `name_variants`, `split_manual`, `years_status`, `lookup`, `variant_hits`, `evaluate`, `block_duplicates`; report `out/stage1_composer/stage1_r3_report.md`, sections 1 and 2.

Why: a random audit of unmatched composers (section 4.1) showed that some had an exact namesake in MB that stage 1 refused because MB lists no works for that person, and that others differed only by a middle name. The r3 rules accept such cases only when exactly one person fits and the years pass.

Scope: only keys that are not usable after stage 1 and are not non-persons. Candidates are MB artists whose type is Person or is not set (groups, orchestras and other types are excluded). Unlike stage 1, candidates need not have any works. Names are compared with `normalize` against MB name, sort name and alias.

- **Rule 1.** Exactly one such artist has the key's name (as written or flipped), and the year check passes.
- **Rule 2.** The key is split into surname, given names, particles (van, von, de, di, da, ...), prefixes and suffixes. Three written variants are made, each as "Given Surname" and "Surname, Given": drop the middle names (`drop_middle`); write the first given name as an initial and keep the others (`first_initial`); drop the prefix (`drop_prefix`, for the words abbe, dame, doctor, dr, father, fr, lady, lord, madame, mgr, miss, mlle, mme, monsignor, mr, mrs, ms, msgr, prof, professor, rev, revd, reverend, sir). The first two need at least two given names and a first given name that is not already an initial. Variants are not combined. Across all variants exactly one artist must be found, and the year check must pass. Suffixes (Jr, Sr, Junior, Senior, Jnr, Snr, II, III, IV) are kept attached to the surname; a "drop the suffix" variant was tried in revision r2 and removed in r3. If both rules accept, rule 1 is recorded.
- **The GiantMIDI-Piano composer table** is written "Given Surname". `split_manual` takes the last word as the surname (the last two if the last word is a suffix). Names whose split is uncertain (one word only, particles, d' or l', suffixes or Roman numerals, prefixes, symbols or digits; 139 names) are not given rule 2.

**Year check for the r3 rules** (`years_status`):

```
IMSLP piano list:
    MB birth year required; at least one work year required
    reject if earliest work year < MB birth year
    reject if MB has a death year and earliest work year > MB death year
GiantMIDI-Piano candidate list (2026) and GiantMIDI-Piano composer table:
    both sides must have a birth year
    if either side has no death year:  reject if birth years differ by more than 10
    if both sides have a death year:   reject only if birth AND death years both
                                       differ by more than 10 (the stage 1 rule)
```

**One MB composer, one new key** (`block_duplicates`): a new r3 match is dropped if another key of the same list already uses that MB composer (from stage 1), or if two new keys chose the same one (both are dropped, so the result does not depend on the order of processing).

Newly accepted by r3 (`stage1_r3_report.md`, section 2.1): IMSLP piano list 196 keys (rule 1: 166, rule 2: 30); GiantMIDI-Piano candidate list (2026) 314 (275, 39); GiantMIDI-Piano composer table 51 (44, 7). They carry the method names r2_rule1 and r2_rule2 and low confidence.

### 3.6 MAESTRO, SMD and MAPS

- **MAESTRO** goes through stage 1 without the imslp_url step (`candidate_steps`). For the 27 "A / B" strings, nothing is assumed about which name is the composer; the roles (composer, arranger) are set by hand in `overrides/composer_overrides.csv`, which has 30 rows of the decision "set_roles". Four of them apply to a single title: two within "A / B" strings, and, since 2026-11-30, two that re-credit one piece of a single-composer string (rows 30 and 31; `stage1_composer_alignment.py`, function `assign_maestro_roles`). Since 2026-11-30 the roles follow the RDA rule for arrangements and adaptations (section 3.10). People who appear only as arrangers are not counted as composers. Result: 43 MB composers, 33 by name and 10 by alias (count of the MAESTRO match table). The row "Niccolò Paganini / Franz Liszt" (Etude No. 6 in A Minor) is credited to Liszt (author's decision of 2026-11-28, applied on 2026-11-29; `out/bias_chapter/data_change_2026-11-29.md`); with it, MAESTRO has 43 composers instead of 44. Each row of the overrides file has a source in `overrides/composer_overrides_sources.csv` or follows a stated rule (section 4.7); the assignments were checked by the author on 2026-11-26 (44 composers at the time). The three later changes (this row and the two pieces of section 3.10) rest on LC records and the RDA rule (section 3.10) and were decided by the author (2026-11-28 and 2026-11-30).
- **SMD and MAPS** were not matched automatically. One MB composer was assigned per SMD file prefix and per MAPS piece prefix, from the name in the file name and catalogue numbers (`bias_new_corpora.py`, constants `SMD_SUGGEST` and `MAPS_PREFIX`). Each SMD row cites the file names and the MB entry used for MAESTRO or the composer master table (`validation/en/smd_composers.csv`). Each MAPS prefix has a row-level source, the archived piano-midi.de pages of 2008 (Wayback Machine), listed in `validation/en/maps_prefixes_sources.csv`. The 11 SMD assignments were confirmed by the author on 2026-11-25, and the 18 MAPS assignments of the time on 2026-11-27.
- **MAPS prefixes br and bk** (assigned and confirmed by the author on 2026-11-29; `out/bias_chapter/data_change_2026-11-29.md`, section 1; the search and its reasoning are in `validation/en/maps_br_bk_identification_log.md`). On the archived piano-midi.de pages, br is Brahms (Fantasias, Op. 116, Nos. 2, 5 and 6) and bk is the Christmas page with five pieces by Heinrich Lichner, Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange. A prefix may therefore hold several composers (`MAPS_PREFIX`). Brahms, Lichner and Lange are matched to MB. Robert Leonard has an MB entry but no IMSLP link, and M. P. Heller (Heller, Max Paul) has no MB entry. For these two, the IMSLP key was taken from the archived IMSLP category page, and their IMSLP categories were looked up by that key (method 6 of the log; `bias_nationality_merged.py` and `bias_era_periods.py`). Where an MB IMSLP link exists, the scripts check that it gives the same key. Ferd. Keller could not be identified: no list of the project has a key for him and no source confirms who he is. He is counted among the 24 MAPS composers, without a nationality or era. MAPS now has 24 composers: 22 with an MB entry, 21 with an MB nationality and 23 with a merged nationality (`results/table1_coverage.csv`).

### 3.7 PBSCR

Sources: `stage1_composer_alignment_pbscr.py` (functions `read_source`, `main`, `load_reviewed_pbscr`), report `out/bias_chapter/pbscr_matching_compare.md`.

PBSCR is matched to MB on its own, with the same rule functions as the other lists. Its keys are IMSLP composer category names; each key is decoded (URL decoding, underscores to spaces, "Category:" removed; function `normalize_p839`), which gives the same form as the Composer column of the IMSLP piano list.

**Years.** The PBSCR metadata records the IMSLP work fields. For each work the year text is the first non-empty of "Year/Date of Composition", "First Publication" and "First Publication." (the order of the IMSLP crawler; PBSCR writes part of the publication fields with a trailing dot, and its "Composition Year" always equals "Year/Date of Composition"). The work year is the first year in that text (`first_year`, section 3.4). 12,641 of the 17,785 works have a year, and 2,741 of the 3,726 composer keys have at least one. PBSCR is therefore treated exactly like the IMSLP piano list:

- stage 1 with all four steps (imslp_url, sort_name, name, alias); alias matches must be confirmed by the work years, and year conflicts are flagged (section 3.4);
- the two r3 rules with the IMSLP year check (section 3.5), for keys not usable after stage 1.

Self-check: the stage 1 step and candidate do not depend on years, so for every key that is also in the stage 1 table of the IMSLP piano list or the GiantMIDI-Piano candidate list (2026) they must be the same; all 6,538 comparisons agree.

Result: stage 1 gives 1,714 usable keys; the r3 rules add 48 (rule 1: 43, rule 2: 5); 1,762 in all.

**Review.** Review results are carried over in both directions: every reject and every accept in the review table (section 4.2) for the IMSLP piano list or the GiantMIDI-Piano candidate list (2026) whose key is also a PBSCR key matched to the same MB entry is applied to PBSCR (`validation/pbscr_review.csv`: 10 rejects and 1 accept, Szopski, Felicjan; 11 rejects until 2026-11-30, when the reject of Wesly, Émile was reversed). Keys are compared letter for letter. The 37 matches made only for PBSCR, for keys that are in neither of the two lists, were all checked online (`validation/pbscr_new_only_judgments.csv`; 35 rows cite web addresses, saved on 2026-11-30, after the judgements, and listed in `validation/en/web_sources_archive.csv` (section 4.7); Rossini, Gioacchino cites a project source; for Kerzkowsky, Joseph no source was found and the match rests on the IMSLP link in MB): 1 is wrong (Adams, Arthur, matched to a blues guitarist born in 1943, while the PBSCR works are by Arthur Henry Adams; rejected), 2 cannot be judged (kept) and 34 are correct. None of the 30 of them matched through an IMSLP link is wrong; for two of these (Danzi, Margarethe; Bischoff, Hans) the MB identifier listed on the IMSLP page equals the matched MB entry. After review 1,752 of 3,726 keys are usable (47.02%). `bias_pbscr_matching_compare.py` checks that every row of the PBSCR review file comes either from the review table (same key, MB entry and action) or from a "wrong" judgement of the 37.

Compared with an earlier method in which PBSCR reused the reviewed matches of the two lists (`bias_pbscr_matching_compare.py`): 1,700 keys have the same MB entry, none a different one, 52 are matched only by the own matching and 9 only by the earlier method. None of the 9 has a dated work in PBSCR, so the year checks that the other lists could pass cannot be passed here (8 r3 matches and 1 alias match).

**Old category names.** PBSCR keys are older IMSLP category names. 137 of the 3,726 keys appear verbatim in neither of the two lists; 7 of these differ from a list key only in accents or similar marks (for example Chaudoir, Felix against Chaudoir, Félix, or Lopuska against Łopuska), and 1 only in the order of the names (Sveinbjörnsson, Sveinbjörn against Sveinbjörn Sveinbjörnsson); the reason for the others was not checked. The lists are compared through MB identifiers, not keys, so this does not affect the comparisons. The carried-over reviews and the IMSLP nationality categories (section 6.3) are looked up by key letter for letter, not after normalisation, because two keys that differ only in accents can be two people: row 109 of the review table rejects "Möller, Carl" (a German composer active in the 1890s, wrongly matched to Carl Møller), while "Moller, Carl" is Carl Møller (born 1877), whose match is kept. The cost is that at most 9 PBSCR keys miss their IMSLP nationality categories (3,114 keys have a category with letter-for-letter lookup, 3,123 with normalised lookup including the reversed name order); none of the 9 is in PBSCR 100.

**PBSCR 100.** The PBSCR authors describe how they chose the 100 composers: "We first ranked all composers by the total amount of bootleg score data they have available on IMSLP. We then manually reviewed the ordered list of composers and selected the top 100, being sure to remove those who are not primarily composers (e.g., some people on the list were primarily arrangers and editors)." (Jain, Bunn, Pham and Tsai, "PBSCR: The Piano Bootleg Score Composer Recognition Dataset", Transactions of the International Society for Music Information Retrieval 7(1), 2024, pp. 159-178, DOI 10.5334/tismir.185, section 4.1; saved on 2026-11-30 as `external/sources_2026-11-30_docs/pages/001_PBSCR_paper_doi.html`, the published HTML version, which has no page numbers within the article.)

### 3.8 When one MB composer is matched by several keys

- Within stage 1 this is allowed (for example two spellings of the same person); in the composer master table (`stage3_composer_master_r3.py`) all keys of one MB composer are merged into one row, and their keys are listed together.
- New r3 matches are not allowed to share an MB composer with another key of the same list (3.5).
- The review list of risky matches included every case where two or more keys of one list share an MB composer and at least one of them was not matched through an IMSLP link (section 4.4, category 4).

### 3.9 What is not accepted, in summary

- non-person names; several candidates that are different people; alias matches whose years are not confirmed (IMSLP, GiantMIDI); name-only candidates without composer works (stage 1); in r3, candidates that are not of type Person or untyped, more than one candidate, a missing birth year on either side, failed year checks, an MB composer already used by another key of the same list;
- every key that the review table rejects (section 4).

A match counts only if its `usable_for_corpus` value is "yes". Final usable matches, by method (counted with `stage1_r3_review.load_reviewed_map` and, for PBSCR, `stage1_composer_alignment_pbscr.load_reviewed_pbscr`):

| List | Usable | imslp_url | imslp_url_ambiguous | sort_name | name | alias | r2_rule1 | r2_rule2 | flagged year conflict | review accept |
|---|---|---|---|---|---|---|---|---|---|---|
| IMSLP piano list | 3,067 | 2,271 | 7 | 544 | 31 | 22 | 163 | 27 | 0 | 2 |
| GiantMIDI-Piano candidate list (2026) | 8,113 | 5,904 | 19 | 1,733 | 84 | 47 | 275 | 39 | 12 | 0 |
| GiantMIDI-Piano composer table | 1,625 | 1,423 | 7 | 115 | 20 | 6 | 44 | 7 | 3 | 0 |
| PBSCR metadata | 1,752 | 1,610 | 4 | 81 | 4 | 4 | 43 | 5 | 0 | 1 |

("imslp_url_ambiguous" means the IMSLP-link step found several MB entries with identical dates and one was picked as in 3.3.)

### 3.10 Arrangements and adaptations (MAESTRO, SMD, MAPS)

Sources: `validation/en/arrangement_rule_rda.md` (the rule, decided by the author on 2026-11-30), `validation/en/two_person_pieces_rda.csv` (the class of every piece, with its markers, evidence, LC record and arranger), `out/bias_chapter/data_change_2026-11-30.md`; the RDA texts and the LC records are archived in `external/sources_2026-11-30/`.

Some pieces involve two people: a transcription, a paraphrase or variations on another composer's music. The rule only applies to the three corpora whose composers this project assigns (MAESTRO, SMD and MAPS); the other lists take their composer keys from IMSLP or from the datasets. It follows the library cataloguing standard RDA (Resource Description and Access):

- **Arrangement** (a new expression of the original work: a piece rewritten for another medium of performance, or a simplified version; RDA 6.28.3.2.1): the composer is the original composer, and the person who made the piano version is recorded as arranger.
- **Adaptation** (a new work: a free transcription, a paraphrase, a piece "based on" another, an arrangement with new material or changed harmony or style; RDA 6.28.1.5; variations on a theme are counted here, following the RDA composer designator, I.2.1): the composer is the person who wrote the piano piece, and the note says "based on" the original composer.
- **In case of doubt**, a piece is treated as an arrangement (RDA 6.28.1.5).

A piece is classified from its title, the matched MB work (name, comment, parent work), override notes and archived IMSLP pages: adaptation markers (Paraphrase, Réminiscences, Fantasia, Variations, "theme by", "based on", d'après, nach, after and others) give A; evidence that the original is not for solo piano (opera, song, ballet, organ and others) gives R; both together or neither give B. Every B piece was looked up in the Library of Congress Name Authority File (id.loc.gov). A heading under the adapter gives A, a heading under the original composer with "arranged" gives R, and no record of this piano version gives R by the in-case-of-doubt rule. Completions and co-composed works are out of scope (O). The final classes of the 96 pieces are: MAESTRO A 35, R 48, O 1 (Albéniz's Navarra, which MB credits to Albéniz and Séverac); SMD A 1; MAPS A 10, R 1. Arrangers are recorded by name in the classification table and are not counted as composers.

The pipeline was changed only where the composer changes, for two MAESTRO pieces (`overrides/composer_overrides.csv`, rows 30 and 31):

- "Tristan and Isolde - Liebestod, S.447", listed under Franz Liszt: R. It is an opera scene rewritten for piano with no adaptation marker (IMSLP redirects Liszt's S.447 to Wagner's Tristan und Isolde, WWV 90; the MB work has Wagner as composer and Liszt as instrument arranger). Composer Richard Wagner, arranger Franz Liszt.
- "Valse-Caprice No. 6 from Soirees de Vienne", listed under Franz Schubert: A, by LC no2003057852 ("Liszt, Franz, 1811-1886. Soirées de Vienne. No 6", based on Schubert's Valses nobles and Valses sentimentales). Composer Franz Liszt, based on Schubert.

The earlier decision on "Niccolò Paganini / Franz Liszt" (section 3.6) agrees with the rule: LC no97072997 files the piece as "Liszt, Franz, 1811-1886. Grandes études de Paganini. No 6", with "Based on (work): Paganini, Nicolò, 1782-1840. Caprices, violin, M.S. 25. No. 24", so it is an adaptation by Liszt. Neither change alters the number of MAESTRO composers (43), because Wagner and Liszt are MAESTRO composers already. IMSLP's placement of the 34 pieces with archived work pages agreed with the classification in every case; these pages were archived to check existing settings and are not a random sample.

**Sensitivity.** The check of 2026-11-29 (`out/checks/two_person_pieces_2026-11-29.md`, section 5) computed two simpler alternatives for every piece that involves two people: always the original composer (rule 1), or always the author of the piano piece (rule 2). Under them MAESTRO would have 46 or 45 composers instead of 43 (45 with 42 nationalities under rule 2, because Myra Hess, Arcadi Volodos and Delle Vigne are not matched to MB), and 1 or 2 from outside Europe instead of 2. So, across the three notations, MAESTRO has 43 to 46 composers and 1 to 2 from outside Europe, and remains almost entirely European. SMD stays at 11 composers under both alternatives, and MAPS at 24 or 25, none of them from outside Europe. The conclusions of section 8 do not change. (If Delle Vigne were matched, rule 2 would have one more composer from outside Europe; this was not checked.)

---

## 4. Manual review

### 4.1 Audit of unmatched composers (before r3)

`bias_unmatched_audit.py` drew 100 unmatched keys from the IMSLP piano list and 100 from the GiantMIDI-Piano candidate list (2026), with random seed 20261118, and listed possible MB candidates found with looser searches (`out/bias_chapter/unmatched_audit.md`). It adopted no match. The 200 keys were judged from the names, dates and MB candidates listed in the audit report, without looking each one up (27 of the 34 recorded rows rest on those MB candidates; 7 rest on a biographical statement with no citable source yet; section 4.7): 34 had a possible MB person (12 "yes", 5 "very likely", 6 "possible", 11 "cannot judge"; `validation/unmatched_audit_judgments.csv`, counts checked by `stage1_composer_alignment_r3.py`, constant `EXPECTED_JUDGMENTS`); the other 166 were judged not to be in MB (`validation/en/README.md`). This audit led to the two r3 rules.

### 4.2 The review table

`validation/stage1_r3_review.csv` (English copy in `validation/en/`) is the single place where manual decisions on matches are recorded. Each row names a list, a key, the MB composer, an action (reject or accept), a reason and evidence (an IMSLP web address or a reference to a report section). It is applied by `stage1_r3_review.py`, function `load_reviewed_map`, every time a match table is read; no edited match table is saved. A reject turns the key into unmatched, and is allowed only if the key is currently matched to exactly that MB composer. An accept restores a match that revision r2 had made and r3 had dropped. The script stops if the resulting usable counts differ from the expected ones (constant `EXPECTED_USABLE`).

The table has 119 rows: 117 rejects (IMSLP piano list 37, GiantMIDI-Piano candidate list (2026) 79, GiantMIDI-Piano composer table 1) and 2 accepts (IMSLP); two rejects of round 4 were removed on 2026-11-30 (section 4.5). They were added in four rounds (row order of the file; round sizes also in `out/bias_chapter/era_comparison.md`, header):

| Round | Date | What was reviewed | Rows added |
|---|---|---|---|
| 1 | 2026-11-19 | samples in the r3 acceptance report (`stage1_r3_report.md`, section 10) | 5 (3 rejects, 2 accepts) |
| 2 | 2026-11-20 | matches whose years disagree (4.3) | 36 rejects (IMSLP 13, GiantMIDI-Piano candidate list (2026) 22, composer table 1) |
| 3 | 2026-11-20 | random sample of matches whose years cannot be checked, and the list of risky matches (4.4) | 70 rejects (IMSLP 19, GiantMIDI-Piano candidate list (2026) 51) |
| 4 | 2026-11-21 | Wikidata birth years more than 10 years from MB (4.5) | 10 rejects (IMSLP 3, GiantMIDI-Piano candidate list (2026) 7); 8 since 2026-11-30 |

PBSCR has its own review file, `validation/pbscr_review.csv` (section 3.7), which carries over the rejects and accepts of this table where PBSCR has the same key and MB entry, and adds one reject from the check of the 37 matches made only for PBSCR.

### 4.3 Matches whose years disagree

Script `bias_era_year_mismatch.py`, report `out/bias_chapter/era_year_mismatch.md`, sections 1, 2 and 4. Listed: every usable match where the source's birth year differs from the MB birth year by more than 10 years (GiantMIDI-Piano candidate list (2026) 98, GiantMIDI-Piano composer table 28), and IMSLP matches not made through an IMSLP link whose earliest work year is earlier than MB birth year + 10 or later than MB death year + 50 (17). Of the 98 GiantMIDI cases, 71 were matched through an IMSLP link. Round 2 rejected 36 of these 143; the other 107 were kept, and no reason for keeping them is recorded.

### 4.4 Matches whose years cannot be checked, and risky matches

- **Random sample** (`bias_unverified_sample.py`, report `out/bias_chapter/unverified_matches_sample.md`). Scope: usable matches not made by an IMSLP link or a review accept, where years cannot be compared (IMSLP 285, GiantMIDI-Piano candidate list (2026) 1,144, composer table 27). 30 keys were drawn per list (all 27 for the composer table), random seed 20261121. The review found 3 wrong matches in the GiantMIDI sample (Carroll, Earl; Moss, John; Galilei, Galileo), all matched to MB people or groups born or founded after 1930, and none in the other two samples (`out/bias_chapter/risky_matches.md`, introduction). No file records the judgement of each sampled key: only the tallies are recorded (`validation/review_tallies.csv`, copied from the project notes), and only the 3 wrong matches have rows of their own (review table rows 62, 94 and 101). The sample counts are therefore a record of what was done, not a conclusion that can be checked row by row (`out/bias_chapter/judgement_sources_inventory.md`).
- **Risky matches** (`bias_risky_matches.py`, report `risky_matches.md`, sections 1 to 5). Because of those three errors, four kinds of usable match were listed in full, one row per MB composer: (1) years cannot be checked and the MB birth year is 1930 or later: 94; (2) the MB type is not Person and not empty: 1; (3) the MB nationality is outside Europe, the United States, Canada, Québec, Australia and New Zealand, and no key reached this composer through an IMSLP link: 156; (4) two or more keys of one list share the MB composer and at least one did not use an IMSLP link: 9. In total 248 distinct MB composers.
- Round 3 added 70 rejects for these two lists.

### 4.5 Wikidata birth-year differences

`bias_wikidata_birthcheck.py`, report `out/bias_chapter/wikidata_birthcheck.md`, section 3.1, listed the 39 usable matches whose Wikidata birth year is more than 10 years from the MB birth year. Cases from this list were checked on IMSLP; round 4 rejected 10 keys, which belong to 7 composers (Thomas Carter, Antoine Gilis, Émile Wesly, Francisco Delgado, Robert Emmerich, Oliver King, William Marshall) who then left the composer master table (`out/stage3_composer_r3/composer_master_report.md`). On 2026-11-30 the author reversed the two rejects of Émile Wesly and the PBSCR reject carried over from them: a reject made on 2026-11-21 because the life dates differed was reversed, because the works and area show the same person and the MusicBrainz dates are not supported by archived sources (`out/checks/wesly_identity_2026-11-30.md`, `validation/en/review_reversals.csv`). The MusicBrainz entry's works (L'Étendard de la pitié and two Brecht songs that use its melody) are those of the IMSLP composer of 1858 to 1926, and its area France agrees with his French citizenship of 1925 in the German Wikipedia article. Wesly is again in the composer master table, which now has 8,289 composers; the other 8 rejects of round 4 stand.

### 4.6 What the review judgements rest on

- For 66 of the 121 rows of rounds 1 to 4 (two of them, the rejects of Émile Wesly, removed on 2026-11-30) the evidence column is an IMSLP web address (composer category pages or work pages; saved on 2026-11-30, after the judgements, section 4.7); the other rows cite the report section in which the case was listed, and rest on the dates, the MB disambiguation comment, MB work and recording counts and the work titles shown there. The row-by-row reasons are in the reason column.
- The tallies of the reviews (how many were right, wrong and could not be judged, for the random sample, the risky list, the Wikidata list and the year-mismatch list) are in `validation/review_tallies.csv`; each row names its source. For the Wikidata list and the year-mismatch list only the rejected cases are recorded: the 29 and 107 matches that were kept were kept without a recorded reason, and the records do not say whether each was looked at. For the random sample of matches whose years cannot be checked, and for the 182 risky matches judged correct, only counts are recorded, not the judgement of each key (`out/bias_chapter/judgement_sources_inventory.md`).


### 4.7 Source audit of the judgement labels (2026-11-28 to 2026-11-30)

**Use of AI.** The analysis code was written and run by Claude Code, an AI coding assistant, under the author's direction. Every judgement that affects the data records its source (a saved page, a web address, or a report or table in the repository) or a stated rule. Judgements without one are listed in out/checks/knowledge_labels_2026-11-30.md and are not used for conclusions.

Judgements are described in this document by their basis: a source (a saved page, a web address, or a report or table in the repository), a stated rule, or "no citable source yet". The document does not say that a judgement was made by an AI; where the author checked or confirmed a judgement, this is stated with the date (author's decision of 2026-11-30).

Earlier versions of these tables recorded the basis at first drafting. The source audit of 2026-11-28 to 2026-11-30 replaced those labels with the sources or rules given here; labels marked "no citable source yet" have none so far. Earlier versions are kept under archive/.

The audit (`out/checks/knowledge_labels_2026-11-30.md`) searched every text file of the project, except archive/, raw/ and external/, for drafting labels that name no source for a judgement, and counted, for each judgement table, which rows have a row-level source. Each row was put into one of four classes: (1) a row-level source (a web address or saved page in the row, or a named project file, report section or sources-table row); (2) a rule but no row-level source; (3) a drafting label that names no source, and no citable source; (4) no label and no source. Over the 17 judgement tables, (3) and (4) contain no row that enters the nationality, region, period or composer attribution of the results. They contain rows that are counted in results tables 7 and 11: the classification of the 130 disagreements with the GiantMIDI-Piano composer table (6.2) and the samples of section 5. Sources for the facts of the classification were added afterwards (below).

Labels replaced on 2026-11-30 (label or note columns only; no judgement value changed; the versions before the change are in `archive/knowledge_labels_pre_2026-11-30/`):

- `validation/region_map.csv`, all 125 rows: the drafting label replaced by the row of `validation/region_map_sources.csv` and the saved page. Before the change the script checked, for every row, that the sources row has the same label and region, says "yes", and that its quote is in the saved page.
- `validation/pbscr_new_only_judgments.csv`, Rossini, Gioacchino: "not searched" replaced by its source, `validation/review_extra_sources.csv` line 3 (the IMSLP page, 1792 to 1868, equal to the MB entry).
- `validation/nationality_accuracy_judgments.csv`, Deppen, Jessie L.: the drafting label replaced by "no citable source yet".
- `validation/en/maps_prefixes.csv`: the drafting basis ("inferred: ...") replaced by the rows of `validation/en/maps_prefixes_sources.csv` and the archived piano-midi.de pages; the column is renamed `basis`.

Not changed, although they carry such a label: `validation/stage1_r3_review.csv` line 6 (Droste-Hülshoff, Annette von, whose source is `validation/review_extra_sources.csv` line 2) and `validation/manual_checked_vs_mb_review_r3.csv` lines 128, 130 and 131 ("not checked one by one"; the facts of these three rows now have sources in `validation/en/table7_classification_sources.csv`), because two pipeline scripts compare these cells with archived or frozen versions and would stop; and `out/bias_chapter/new_corpora/maps_prefixes.csv`, which the author decided on 2026-11-28 to keep as the record of 2026-11-27.

**Region map.** Of the 125 labels of `validation/region_map.csv`, 101 match an entry of the saved M49 table directly (check type "mechanical" in `validation/region_map_sources.csv`). The other 24 needed a source beyond the M49 list (check type "outside knowledge"), and each has a quoted Wikipedia article saved under `external/sources_2026-11-28/`. Twenty of them are labels that M49 does not list as such: three historical states (Czechoslovakia, East Germany, Soviet Union), the nine kept regions, Kingdom of the Netherlands, Taiwan and the six rule 5 IMSLP labels. They are assigned by the rule "the M49 region containing most of the present-day territory"; the quotation supports the assignment, but the region is an inference by rule, not a row-level source. (For Kingdom of the Netherlands the sources table notes that the saved M49 table does list "Netherlands (Kingdom of the)".) The other four (Curaçao, Isle of Man, Palestine, Puerto Rico) have their own M49 code in the sources table, with the same region.

**Review tallies.** `validation/review_tallies.csv` holds summary counts (how many cases were right, wrong or could not be judged in each review). The individual judgements behind these counts have no row-level record, except the rejects, which are rows of the review table; the tallies record what was done and are not checked conclusions.

**Web addresses archived afterwards (2026-11-30).** The evidence columns of the review table (66 rows) and of `validation/pbscr_new_only_judgments.csv` (35 rows) cite web addresses only: 109 references to 95 distinct addresses. They were fetched and saved on 2026-11-30, after the judgements were made, in `external/sources_2026-11-30_docs/` (`manifest.csv` with address, file, SHA-256, time and HTTP status). Addresses on cn.imslp.org and www.imslp.org were fetched at imslp.org, the same IMSLP wiki. 92 addresses were fetched, all with HTTP status 200; 3 on other hosts (cpdl.org, polskiekompozytorki.pl, encyclopedia.com) were not fetched. Every one of the 101 rows has at least one saved page. `validation/en/web_sources_archive.csv` lists each reference and whether the saved page shows the facts that the reason of the judgement takes from that source (column supports_judgement, four values): yes, all of them (82 of the 109 references); partial, the key facts such as the dates or the identity, but not every secondary fact (16); unclear, the key facts are not visible or the address was not fetched (11); no, the page contradicts the key facts (0). Facts taken from MusicBrainz are not expected on these pages and are not counted. By row, the saved pages show all the facts for 51 of the 66 review rows and 24 of the 35 PBSCR rows, and at least the key facts for 58 and 35 rows. For the 8 review rows without the key facts, the page shows the person or the piece but not the year or the dates used in the reason (Larsen, Nils, three rows; Sweeney, William, two rows; Strauss, J.; Massenet, J.; Paoli, Francesco).

**Sources for the classification behind table 7 (2026-11-30).** Each reason in `validation/en/manual_checked_vs_mb_review_r3.csv` (the note, and era_entity and modern_location where filled) was split into the facts it states; statements of doubt and inferences marked as such were not split, and the two labels compared (the nationality in the GiantMIDI-Piano composer table and the MB nationality) were added as facts of every row. Each fact was compared with the first source that supports it, in this order: the local MB mirror (queries and results in `external/sources_2026-11-30_table7/mb_queries.json`), the composer's IMSLP page, the lead, infobox or body of the composer's English Wikipedia article, and project data; for the 11 rows that follow from project data (10 rows where MB records the Soviet Union, and Ata Ghavidel) only project files and MB were used. The pages were saved on 2026-11-30 in `external/sources_2026-11-30_table7/` (`manifest.csv` with address, file, SHA-256, time and HTTP status); the English Wikipedia API answered HTTP 429, so the articles were saved as article pages. `validation/en/table7_classification_sources.csv` has one row per fact (695 rows: the 130 classification rows and the 16 rows of `out/bias_chapter/giantmidi_error_side.csv`), with supports_judgement yes, partial, unclear, no or none, and the facts that carry the class marked as key facts. A row is supported when every fact is yes, partly supported when every key fact is yes or partial, contradicted when any fact is no, and unsourced otherwise. In this first round, 68 of the 130 rows were supported, 55 partly supported, 3 unsourced and 4 contradicted; of the 16 errors, 6 were supported, 8 partly supported and 2 contradicted (`out/checks/table7_sourcing_2026-11-30.md`). Each contradicted row has one fact that a saved page contradicts: Alberto Williams ("no connection with Ireland found"; his article has the category "Argentine people of Irish descent"), André Messager (Covent Garden "1901-1907"; the article gives 1906 as his final year there), Sergei Bortkiewicz (Austrian citizen "from 1925"; the article says 1926) and Amy Woodforde-Finden ("British parents"; the article says American parents). For Victor Herbert, MB gives Dublin as the birthplace, but his saved article says he was born on Guernsey and believed he had been born in Dublin. The author kept the class of these five rows and corrected their reasons from the saved pages on 2026-11-30 (`validation/en/table7_author_corrections.csv`): Williams (the category "Argentine people of Irish descent", from which the GiantMIDI label probably comes), Messager (Covent Garden 1901 to 1906), Bortkiewicz (Austrian citizen from 1926), Woodforde-Finden (born in Valparaíso to American parents; the family moved to London after her father's death in 1867) and Herbert (Dublin according to MB, Guernsey according to the English Wikipedia).

**Second round (2026-11-30).** The author decided that MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization; MusicBrainz alone may support dates, identity and links. Every such fact that rested on MusicBrainz alone, and every fact that was unclear or had no source, was judged again from the saved IMSLP and Wikipedia pages and from pages saved in `external/sources_2026-11-30_table7b/`: Wikipedia articles in other languages that the IMSLP pages give as detailed biography of composers without an English article, the IMSLP pages and articles of rows 82 to 91, and the article on Delphin Alard. A page that names the city and the country, or calls the person by the nationality, counts as yes; a page that names only the city counts as partial. The two label facts of each row describe the two records compared and keep their sources. The new judgements and the corrected facts are appended to `validation/en/table7_classification_sources.csv` (123 rows, each naming the line it replaces; the 695 rows of the first round are unchanged). Result (`out/checks/table7_sourcing_v2_2026-11-30.md`): 64 rows supported, 61 partly supported, 5 unsourced and none contradicted; of the 16 errors, 6 supported and 10 partly supported. The 5 unsourced rows lack a source for a key fact: Martín Lazare (the reason given then, withdrawn on 2026-12-04), Julius Benedict (British citizenship), Juan Morel Campos (the occupation of Puerto Rico in 1898), George Washbourne Morgan (born in Gloucester) and Alba Rosa Viëtor (emigration to the United States). For the side of the 16 errors, the English Wikipedia pages were also read as archived near 2020-03-01 (Wayback Machine): 8 of the 16 have a category containing the label word ("Use British English ..." for Brahms, Poulenc, Messager and Charles-Ferdinand Lenepveu, "Use American English ..." for Rimsky-Korsakov, "Argentine people of Irish descent" for Alberto Williams, "Deaths from Spanish flu" for Parry, and "The American Cyclopaedia" in a category of Vinzenz Lachner); Enrique Soro and Ernest Bucalossi have no capture between 2019 and 2021, and four errors have no English article.

**Third round (2026-11-30): places.** By a rule the author had set earlier, place names are kept as written and assigned to the country they belong to, with the assignment sourced from the MusicBrainz area hierarchy or the place's Wikipedia article. The country is the country of today; a historical affiliation named in a reason (for example 'then Prussia') is a separate fact and keeps its earlier judgement. The hierarchy was read from the local MusicBrainz mirror (areas whose name or alias equals the place name as written, followed up by the relationship 'part of'; `external/sources_2026-11-30_table7c/mb_area_queries.json`); where the place is not there, from its Wikipedia article saved in `external/sources_2026-11-30_table7c/pages/`. This is data about the place, not about the composer. The 24 facts that were partial because the composer's page names the place but not its country were judged again (24 rows appended to `validation/en/table7_classification_sources.csv`, notes 'City to country for line N'): 19 are now yes, 3 stay partial because they name a birthplace and a place of work in two countries (Yury Shaporin, Vladimir Shcherbachyov, Aleksandr Veprik), and 2 are no: Erich Wolfgang Korngold and Paul Pabst were born in Brünn and Königsberg, which are today in Czechia and Russia, while their reasons said Austria and Germany. Result (`out/checks/table7_sourcing_v3_2026-11-30.md`): 73 rows supported, 50 partly supported, 5 unsourced and 2 contradicted; the 16 errors are unchanged (6 supported, 10 partly supported). `validation/en/web_sources_archive.csv` has no row of this kind.

**Fourth round (2026-11-30): the author's corrections.** The author kept the classes of Korngold and Pabst and corrected their reasons to name the place then and today (born in Brünn, Moravia, Austria-Hungary (today Brno, Czech Republic); born in Königsberg, East Prussia (today Kaliningrad, Russia)), and split the 'now Russia' of Yury Shaporin, Vladimir Shcherbachyov and Aleksandr Veprik into the birthplace and the place of work, each with its country of today (`validation/en/table7_author_corrections.csv`, lines 9 to 13; wording from the archived pages and the MusicBrainz area hierarchy). Row 38 (Émile Wesly) was moved from uncertain to emigration or birthplace with a new reason: born in Maastricht (Netherlands); lived in Brussels and Paris; naturalised French in 1925 (German Wikipedia); IMSLP category Belgian people; the MusicBrainz life dates 1887 to 1939 are not supported by the archived sources (section 4.5). Result (`out/checks/table7_sourcing_v4_2026-11-30.md`): 77 rows supported, 48 partly supported, 5 unsourced and none contradicted; the 16 errors are unchanged (6 supported, 10 partly supported); table 7 counts error 16, emigration or birthplace 74, historical territory 31, possibly a different person 2, uncertain 7. Because the pages were saved after the judgements, they may differ from what was seen at the time.

**Fifth round (2026-12-03): the five unsourced rows.** For the five rows that lacked a source for a key fact, pages were saved from English, German, French, Spanish and Dutch Wikipedia and IMSLP (`external/sources_2026-12-03_table7/`, manifest.csv) and nine rows were appended to `validation/en/table7_classification_sources.csv` (lines 857 to 865). Julius Benedict (French article: "allemand naturalisé anglais"), Juan Morel Campos (articles Puerto Rico and History of Puerto Rico) and Alba Rosa Viëtor ("an Italian-born violinist and composer who settled in the United States in 1919") are now supported, and George Washbourne Morgan partly supported (the article on Maud Morgan says that he was "originally from Gloucester, England" and "had immigrated to New York in 1853"). For Martín Lazare no page was found for the reason given then ("no citable source yet"). No class was changed and no page contradicts a reason. Result (`out/checks/table7_sourcing_v5_2026-12-03.md`): 80 rows supported, 49 partly supported, 1 unsourced and none contradicted; the 16 errors are unchanged.

**Sixth round (2026-12-03): George Washbourne Morgan and Martín Lazare.** Two rows were appended to `validation/en/table7_classification_sources.csv` (lines 866 and 867; pages in `external/sources_2026-12-03_table7b/`). *A Woman of the Century* (edited by Frances E. Willard and Mary A. Livermore, Buffalo, Chicago and New York: Charles Wells Moulton, 1893), p. 521, where the fact is stated in the entry for his daughter, Maud Morgan, about her father George Washbourne Morgan (printed page number; accessed via Wikisource, `external/sources_2026-12-03_table7b/pages/001_maud_morgan_wikisource.html`; the scan page, `external/sources_2026-12-03_wikisource_page/pages/001_woman_of_the_century_djvu_526.html`; the book's title page, `external/sources_2026-12-03_wikisource/pages/001_woman_of_the_century_book.html`), says that he "was born 9th April, 1822, in Gloucester, England, and settled in New York City in 1853", so his row is now supported (this book is used for this one fact, by the author's instruction). The two archived addresses on Martín Lazare that had not been asked for answered HTTP 403 ("This URL has been excluded from the Wayback Machine."), so his row kept "no citable source yet" in this round; line 867 lists every address tried. No class was changed. Result (`out/checks/table7_sourcing_v6_2026-12-03.md`): 81 rows supported, 48 partly supported, 1 unsourced and none contradicted; the 16 errors are unchanged.

**Seventh round (2026-12-04): Martín Lazare.** Two rows were appended to `validation/en/table7_classification_sources.csv` (lines 868 and 869). The page of Studiecentrum Vlaamse Muziek (SVM; https://www.svm.be/componisten/lazare-martin, supplied by the author on 2026-12-03, saved as `external/sources_2026-12-04_svm/pages/001_svm_lazare_martin.html`) is about the same person: it gives "° Brussel, 27/10/1829" and "† Brussel, 6/08/1897", the dates of IMSLP and MusicBrainz (Brussel is in Belgium, MusicBrainz area hierarchy). Its biography says only "(wordt verder aangevuld)" (to be completed): it names neither France nor Paris and does not contradict the reason. In this round "Belgian pianist" stayed partial ("pianist" is on neither page) and the other fact of the reason given then kept "no citable source yet", so by the rule above his row stayed unsourced. No class was changed. Result (`out/checks/table7_sourcing_v7_2026-12-04.md`): 81 rows supported, 48 partly supported, 1 unsourced and none contradicted; the 16 errors are unchanged.

**Eighth round (2026-12-04): Martín Lazare, class changed by the author.** A printed source was found: Hortense Parent, *Répertoire encyclopédique du pianiste: analyse raisonnée d'oeuvres choisies pour le piano, du XVIe siècle au XXe siècle*, vol. 2 (Paris: Hachette, 1907), p. 170, which the IMSLP page links as "Detailed biography" (scan on archive.org, item BSG_8QSUP1226_2, scan page n209; saved with the OCR text in `external/sources_2026-12-04_lazare/`, README.md and manifest.csv). It says that he was born and died in Brussels, studied in The Hague and at the Paris Conservatoire, toured England and Germany, spent a long period in the United States and Canada and then settled in Brussels as a teacher; the book's index lists him as "Belge". The earlier reason had no source and is withdrawn. By the author's decision of 2026-12-04 row 12 is moved from emigration or birthplace to error (low confidence) with a reason taken from the book, which names no residence or work in France other than his studies. Seventeen rows were appended to `validation/en/table7_classification_sources.csv` (lines 870 to 886: seven facts for the classification row and ten for the row added to `out/bias_chapter/giantmidi_error_side.csv`). The nationalities and their comparison did not change (`out/checks/nationality_comparison_r3_2026-12-04_v25.md`). Result (`out/checks/table7_sourcing_v8_2026-12-04.md`): 82 rows supported, 48 partly supported, none unsourced and none contradicted; of the 17 errors, 7 supported and 10 partly supported; table 7 counts error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7.

**Ninth round (2026-12-04): Martín Lazare, wording and index page.** By the author's instruction of 2026-12-04 the last sentence of the reason of row 12 (a statement about the search for links with France) was deleted from the classification, its English copy and `out/bias_chapter/giantmidi_error_side.csv`; its two rows of `validation/en/table7_classification_sources.csv` (lines 876 and 885) are kept and marked as deleted. The rows of Parent 1907 say that the title page is undated and that the year is taken from the archive.org item record BSG_8QSUP1226_2. The line of the index ("170 LAZARE (Martin) 1829-1897 Belge.") was read on the scan image (scan page n25, printed page XVIII; `external/sources_2026-12-04_lazare/pages/007_BSG_8QSUP1226_2_n25.jpg`), where it is the same as in the OCR text; the images were not checked by the author. No class, confidence or status changed. Result (`out/checks/table7_sourcing_v9_2026-12-04.md`): 82 rows supported, 48 partly supported, none unsourced and none contradicted; of the 17 errors, 7 supported and 10 partly supported; table 7 counts error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7.

**Tenth round (2026-12-04): confidence of Martín Lazare.** By the definition of the confidence column (section 6.2) and as was done on 2026-11-25 for other rows of class error after their sources had been checked, the author changed the confidence of row 12 from low to high on 2026-12-04, after the printed source Parent 1907 had been checked against the scan images. No class, reason or source-support status changed. Result (`out/checks/table7_sourcing_v10_2026-12-04.md`): 82 rows supported, 48 partly supported, none unsourced and none contradicted; of the 17 errors, 7 supported and 10 partly supported; table 7 counts error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7.

---

## 5. Checking the matching

The error checks are in `results/table11_error_checks.csv` and the Wikidata birth-year check in `results/table12_wikidata_birthyear.csv`, both written by `make_results_tables.py`. The table in 5.2 gives the checks of table 11. The comparison with the GiantMIDI-Piano composer table is not an error rate and has no row in table 11 (see 5.2). Where some cases could not be judged, each rate is given twice: wrong divided by the judged cases (right plus wrong), and wrong divided by the whole sample. The intervals are 95% Wilson score intervals (section 8.7).

### 5.1 Birth years from Wikidata

Sources: `bias_wikidata_birthcheck.py` (rules), report `out/bias_chapter/wikidata_birthcheck.md` (state before review round 4), `bias_wikidata_recount.py` (the same counts on the final matches, from the saved Wikidata response, no network) and `bias_wikidata_gap_kept.py`.

How: a key is linked to a Wikidata item when the item's IMSLP ID (P839), URL-decoded, with underscores as spaces and "Category:" removed, equals the key letter for letter; names are never guessed. The Wikidata birth year is the year of P569 (only real dates). If a key has several Wikidata birth years (several items or dates), the one closest to MB is used. "Comparable" means: usable match, MB has a birth year, and Wikidata has one.

| List | Matches | Stage | Comparable | Same year | Different year | More than 10 years apart |
|---|---|---|---|---|---|---|
| IMSLP piano list | all | before review round 4 | 2,433 | 2,365 | 68 | 7 |
| IMSLP piano list | all | final | 2,431 | 2,365 | 66 | 5 |
| IMSLP piano list | not through an IMSLP link | before review round 4 | 266 | 252 | 14 | 4 |
| IMSLP piano list | not through an IMSLP link | final | 265 | 252 | 13 | 3 |
| GiantMIDI-Piano candidate list (2026) | all | before review round 4 | 5,980 | 5,704 | 276 | 32 |
| GiantMIDI-Piano candidate list (2026) | all | final | 5,974 | 5,704 | 270 | 26 |
| GiantMIDI-Piano candidate list (2026) | not through an IMSLP link | before review round 4 | 653 | 611 | 42 | 12 |
| GiantMIDI-Piano candidate list (2026) | not through an IMSLP link | final | 648 | 611 | 37 | 7 |

(`results/table12_wikidata_birthyear.csv`.) Before review round 4, the same birth year was found for 97.21% of the comparable IMSLP matches and 95.38% of the GiantMIDI matches. The final numbers are not an independent error rate, because this check was itself used to find and remove wrong matches. A difference of one or two years is usually not a wrong match (different sources for the same person); a difference of more than 10 years is the better sign of one.

Before round 4, 39 matches were more than 10 years apart (`wikidata_birthcheck.md`, section 3.1). Cases from this list were checked on IMSLP, and 10 keys (7 composers) were rejected; the 2 of Émile Wesly were reversed on 2026-11-30 (section 4.5). The 31 matches now more than 10 years apart (IMSLP 5, GiantMIDI-Piano candidate list (2026) 26) are exactly the other 31 of the 39 (`out/bias_chapter/wikidata_gap_kept.csv`, checked by `bias_wikidata_gap_kept.py`). No individual judgement is recorded for the 29 kept in round 4, and the records do not say whether each of them was checked. For the rejected matches (`wikidata_birthcheck.md`, section 2), Wikidata disagreed by more than 10 years with the rejected MB person in 7 of 7 comparable IMSLP keys and 11 of 12 GiantMIDI keys. The exception (Höller, Georg) shows the main limitation below.

**Limitations of this check:**

- For matches made through an IMSLP link, MB and Wikidata are both tied to the same IMSLP page. If someone attached the page to the wrong person in both databases, they agree and the check passes. Example: Wikidata also attaches the IMSLP page of Georg Höller (1838-1901) to his grandson Karl Höller (born 1907), the same error as in MB. Agreement here is not independent evidence; the rows "not through an IMSLP link" are the more informative ones.
- Only keys with a Wikidata IMSLP ID are checked: of 3,067 usable IMSLP matches, 2,431 could be compared, 46 had a Wikidata birth year but no MB birth year, and 590 had no matching Wikidata item or no Wikidata birth year.
- Taking the closest of several Wikidata birth years favours agreement (38 IMSLP and 171 GiantMIDI comparable keys have more than one).
- Only birth years are compared; two different people born in the same year would pass.

### 5.2 Random samples and complete checks

The first three rows have no row-level record (section 4.4): they report the tallies of the review and should not be cited as checked conclusions.

| Check | List | Size | Right | Wrong | Cannot judge | Wrong / judged (Wilson 95%) | Wrong / size (Wilson 95%) |
|---|---|---|---|---|---|---|---|
| matches whose years cannot be checked (sample) | IMSLP piano list | 30 | 21 | 0 | 9 | 0.00% (0.00 to 15.46) | 0.00% (0.00 to 11.35) |
| matches whose years cannot be checked (sample) | GiantMIDI-Piano candidate list (2026) | 30 | 17 | 3 | 10 | 15.00% (5.24 to 36.04) | 10.00% (3.46 to 25.62) |
| matches whose years cannot be checked (sample) | GiantMIDI-Piano composer table | 27 | 20 | 0 | 7 | 0.00% (0.00 to 16.11) | 0.00% (0.00 to 12.46) |
| unmatched composers that are in MB after all (sample) | IMSLP piano list | 100 | 86 | 5 | 6 (and 3 "possible") | 5.49% (2.37 to 12.22) | 5.00% (2.15 to 11.18) |
| unmatched composers that are in MB after all (sample) | GiantMIDI-Piano candidate list (2026) | 100 | 80 | 12 | 5 (and 3 "possible") | 13.04% (7.62 to 21.43) | 12.00% (7.00 to 19.81) |
| PBSCR new matches (all 37 checked) | PBSCR metadata | 37 | 34 | 1 | 2 | 2.86% | 2.70% |

- **Matches whose years cannot be checked** (4.4; seed 20261121): "wrong" means matched to a different person. The three wrong GiantMIDI matches were removed, together with 67 other rejects found by the systematic risky list. The rates describe this part of the data before that review, which is why the risky list was made. Only the tallies are recorded, not the judgement of each sampled key.
- **Unmatched composers** (4.1; seed 20261118): "wrong" means the composer is in MB after all ("yes" or "very likely"), that is a missed match; "right" means judged not to be in MB. This estimates how many of the unmatched composers MB actually has. Seven of the 34 recorded judgements (six of them counted as "wrong") have no citable source yet (section 4.7), so these rates are not yet checked conclusions.
- **Composers comparable with the GiantMIDI-Piano composer table** (6.2): no MB error rate is derived from this comparison. Of the 1,459 composers with a comparable nationality on both sides, the 1,329 that agree were not judged one by one, and there is no row-level record that their matches or nationalities are right. Of the 130 disagreements, the classification records a reason for each: 17 errors, all on the side of the GiantMIDI-Piano composer table according to their notes (`out/bias_chapter/giantmidi_error_side.csv`, read from the notes of the classification); 104 emigration, birthplace or historical territory; and 9 that cannot be judged ("possibly a different person" 2, "uncertain" 7). The facts in the reasons of the 130 disagreements were checked against saved pages of IMSLP, Wikipedia, (for one fact) *A Woman of the Century* (1893, via Wikisource) and (for one row) Parent 1907 (*Répertoire encyclopédique du pianiste*, via archive.org) on 2026-11-30 and 2026-12-03 (section 4.7): 82 rows supported, 48 partly supported, none unsourced and none contradicted, after the author's corrections of reasons and with places assigned to today's countries.
- **PBSCR new matches** (3.7): all 37 checked, not a sample, so no interval is given; Szopski, Felicjan (carried over as an accept) is not one of the 37.
- The nationality accuracy samples are in section 8.7.

## 6. Nationality

### 6.1 MusicBrainz nationality (`nationality_approx`)

Source: `stage3_composer_master.py`, constants `NATIONALITY_TYPES_AS_IS`, `NATIONALITY_TYPES_CLIMB`, `SUBDIVISIONS_KEPT`, functions `fetch_mb` and `nearest_countries`; the same rules copied into `stage3_composer_master_r3.py`, function `build_mb_part`. Numbers: `out/stage3_composer_r3/composer_master_report.md`, section 5.

MB has no nationality field. An MB artist has an "area" (the place MB associates the person with) and a "begin area" (birth place). We use the area:

```
area is empty                                -> no nationality
area type is Country                         -> that country, as written in MB
                                                (including countries that no longer
                                                 exist, e.g. Soviet Union; tag historical_state)
area is one of 9 kept Subdivisions           -> kept as written (tag subdivision):
     England, Scotland, Wales, Northern Ireland, Flanders, Wallonie,
     Québec, País Vasco, Galicia
area type is City, Municipality, or any
     other Subdivision                       -> follow MB's "part of" links upwards to
                                                the nearest Country (tags city_to_country,
                                                subdivision_to_country); the script stops
                                                unless exactly one country is found
area has no type (for example "Europe")      -> no nationality (tag no_country)
```

The birth place is not used to fill gaps; it is only used for a tag when its country differs from the area's country. The 9 kept Subdivisions are listed in the constant `SUBDIVISIONS_KEPT`.

In the final composer master table (8,289 MB composers since 2026-11-30): 87 nationalities were found by going up to a country (76 from cities, 11 from subdivisions), 5 are empty because the area is Europe, 242 are one of the 9 kept Subdivisions, and 44 are countries that no longer exist.

### 6.2 The nationality principle, and where `nationality_approx` is only an approximation

The nationality principle of this study (`out/bias_chapter/nationality_comparison_r3.md`, section 6): a composer's nationality is the country or political and cultural entity to which they belonged in their main creative period, not rewritten to later borders (including later annexation or occupation); today's location may be added as a note.

`nationality_approx` follows MB's area and only approximates this principle:

- MB's area is not defined as nationality. For people who emigrated it may record where they lived rather than where they came from, or the reverse.
- MB sometimes records present-day borders (for example Wilhelm Posse as Poland, August Heinrich von Weyrauch as Latvia, Sergei Bortkiewicz as Ukraine; `nationality_comparison.md`, appendix A).
- Going up from a city always gives the country the city belongs to today (Paolo Aretino, 1508-1584, area Venezia, becomes Italy).
- England and United Kingdom (and the other kept Subdivisions and their countries) are different labels. In the tables and figures of `results/`, the 9 kept regions are merged into today's countries (`bias_nationality_merged.py`, section "figure grouping" of its report; `make_results_tables.py`, constant `FIG_GROUP`).

**Comparison with the GiantMIDI-Piano composer table's own nationalities** (`nationality_comparison_r3.md`, section 7.4; section 6 with the current classification in `out/checks/nationality_comparison_r3_2026-12-04_v27.md`): with a strict table that maps each adjective of that list to MB country names (`bias_unmatched_check.py`, `NATIONALITY_MAP`), 1,329 composers agree and 130 disagree (91.09% agreement where both sides have a comparable value). The 130 disagreements are classified in `validation/manual_checked_vs_mb_review_r3.csv`: error 17 (14 high, 3 medium and 0 low confidence), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 (Émile Wesly moved from uncertain by the author on 2026-11-30, section 4.5; Martín Lazare moved from emigration or birthplace to error by the author on 2026-12-04, section 4.7). The facts stated in the reasons were checked against saved pages of IMSLP, Wikipedia, (for one fact) *A Woman of the Century* (1893, via Wikisource) and (for one row) Parent 1907 (*Répertoire encyclopédique du pianiste*, via archive.org) on 2026-11-30 and 2026-12-03 (section 4.7, `validation/en/table7_classification_sources.csv`; MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization), after the author's corrections of ten reasons (`validation/en/table7_author_corrections.csv`) and with place names kept as written and assigned to the country they belong to, with the assignment sourced from the MusicBrainz area hierarchy or the place's Wikipedia article: 82 rows supported, 48 partly supported, none unsourced and none contradicted. Counted over the supported rows only, the classes are error 7, emigration or birthplace 55, historical territory 13, possibly a different person 1, uncertain 6; over the supported and partly supported rows, 17, 73, 31, 2 and 7. 12 rows were checked online on 2026-11-25 and changed by the author's decision of that day, but the pages were not saved. Each row records its reason. According to these reasons, all 17 errors are on the side of the GiantMIDI-Piano composer table: in none of them is the MB match or the MB nationality wrong (`out/bias_chapter/giantmidi_error_side.csv`). Examples: Johannes Brahms, Francis Poulenc and Charles Hubert Hastings Parry labelled British or Spanish; Charles Collin with the dates and nationality of a namesake; Ata Ghavidel, a composer born in 1988, with the dates 1320-1360. Of the 17 errors, 7 are supported and 10 partly supported by saved sources. In the English Wikipedia pages as archived near 2020-03-01 (Wayback Machine), 8 of the 17 have a category containing the label word ("Use British English ..." for Brahms, Poulenc, Messager and Charles-Ferdinand Lenepveu, "Use American English ..." for Rimsky-Korsakov, "Argentine people of Irish descent" for Alberto Williams, "Deaths from Spanish flu" for Parry, and "The American Cyclopaedia" in a category of Vinzenz Lachner), which fits the way `dataset.py` of GiantMIDI-Piano takes the nationality from the categories of the page (`out/bias_chapter/data_provenance.md`, section 6.1); the pages the authors read are not known exactly.

The confidence column (high, medium, low) records how certain the classification was judged to be when the row was classified, and was revised where later checks of sources bore on it. It is a judgement and is separate from the source-support column, which records what the archived sources show.

### 6.3 IMSLP nationality categories

Sources: `bias_imslp_nationality_probe.py` (fetching), `bias_imslp_nationality_full.py` (period categories, joining), reports `imslp_nationality_probe.md` and `imslp_nationality_full.md`.

- **How they were fetched.** The IMSLP wiki API (`list=categorymembers`) was asked for every subcategory of Category:People by nationality (130 nationality categories) and every member of each, and for every member of Category:People unclassified by nationality (11,250 fetched; IMSLP's own count says 11,252, a difference of 2 that was not explained). Members that are categories (namespace 14) are composer pages. At least 1.5 seconds between requests, a generic research User-Agent, and the run stops at the first non-JSON answer or after two failed requests in a row. Nested categories were not expanded (Korean people contains North Korean people and South Korean people).
- **Joining to keys.** The member name, with "Category:" removed and decoded as in `normalize_p839`, must equal the key letter for letter. PBSCR keys are looked up in the same way, letter for letter (section 3.7). For lists whose keys are not IMSLP names (GiantMIDI-Piano composer table when its split name is not found, MAESTRO, SMD, MAPS), the matched MB composer's IMSLP link is used instead, and only when the MB composer has exactly one IMSLP category link (`bias_nationality_merged.py`, inner function `via_link`). Two MAPS composers have no such link (Robert Leonard, whose MB entry has none, and M. P. Heller, who has no MB entry); their IMSLP key is taken from the archived IMSLP category page (section 3.6).
- **Coverage.** At least one IMSLP nationality category: IMSLP piano list 8,300 of 10,485 (79.16%), GiantMIDI-Piano candidate list (2026) 21,554 of 27,386 (78.70%), composer table 2,489 of 2,783 (`imslp_nationality_full.md`), PBSCR 3,114 of 3,726 (`new_corpora_step2.md`; letter-for-letter lookup, which does not depend on the MB matching).
- **Mapping categories to MB labels:** the 130 categories are mapped under five rules (`validation/imslp_category_map.csv`):
  - rule 1 (104 categories): directly to an MB country name (American people to United States);
  - rule 2 (9): to a kept Subdivision or a country: English, Scottish, Welsh, Flemish, Walloon, Galician and Basque people to England, Scotland, Wales, Flanders, Wallonie, Galicia and País Vasco; British people to United Kingdom; Irish people to Ireland;
  - rule 3 (9): historical or regional labels to an MB country: Neapolitan to Italy, Prussian, Sorbian to Germany, Bohemian to Czechia, Catalan to Spain, Corsican to France, Hawaiian to United States, Transnistrian to Moldova, Soviet to Soviet Union;
  - rule 4 (2): Unaffiliated people and Other nationality people count as no nationality;
  - rule 5 (6): no matching MB name, kept as their own label: Friulian, Gascon, Hong Konger, Korean, Roman, Slovincian people.
- **Accuracy sample** (8.7): in samples from the IMSLP piano list, IMSLP categories were judged consistent with the composer's main creative country in 30 of 30 and 27 of 30 cases; none was judged wrong.

### 6.4 The merged nationality (supplement)

**History and use since 2026-12-01.** The merged nationality was introduced in the round of 2026-11-24 (commit 429bea8: `bias_nationality_merged.py`, `out/bias_chapter/nationality_merged.md`, `validation/imslp_category_map.csv`). The internal project log, CLAUDE.md, section 0 (subsection on the merged nationality distribution, 2026-11-24), records the rule as follows (translated from the internal project notes): "Where MB has a nationality (nationality_approx), use MB; where MB has none, use the mapped IMSLP nationality categories; where both exist and disagree, always use MB, without case-by-case judgement." It replaced the rule of 2026-11-23 that IMSLP nationality categories are not merged with MB nationality. On 2026-12-01 the author decided to present the results again by that earlier principle: MusicBrainz nationality and IMSLP nationality categories are two databases, and the main results give them side by side (tables 15 to 17, section 8.3), with the merged version as a supplement. The reason is that the reference and the corpora draw on the two sources in different proportions: of the 8,329 composers of the IMSLP piano list with a merged nationality, 2,831 have a MusicBrainz nationality and 5,498 only IMSLP categories, while all 43 MAESTRO composers have a MusicBrainz nationality (table 1). A merged comparison therefore measures a corpus with one ruler and the reference largely with another, and MAESTRO's merged outside-Europe ratios (0.07 overall, 0.12 era-adjusted) are lower than with either source alone (0.11 and 0.18 with MusicBrainz, 0.14 and 0.24 with IMSLP categories; table 16).

Source: `bias_nationality_merged.py`, function `main` (section "merge"); report `out/bias_chapter/nationality_merged.md`. Rules (docstring of the script):

```
if MB has a nationality_approx:      use it (weight 1), source = MB
else if the person has IMSLP categories that map to a label:
                                      map them, remove duplicate labels;
                                      n labels -> each label gets weight 1/n,
                                      source = IMSLP
else:                                 no nationality
```

When both exist and disagree, MB is used without case-by-case judgement. Disagreements were only counted. With the 9 kept regions merged into their present-day countries (England into United Kingdom and so on), 96 of the 2,794 composers with both disagree in the IMSLP piano list (3.44%), 247 of 7,273 (3.40%) in the GiantMIDI-Piano candidate list (2026), 34 of 1,537 in the GiantMIDI-Piano composer table (2.21%) and 39 of 1,631 in PBSCR (2.39%; `nationality_merged.md`, figure grouping section). Counted on the original labels the numbers are larger (288, 889, 154 and 164), because labels such as England and United Kingdom are recorded separately; most of those are MB United Kingdom against IMSLP English people. Tables 2, 8 (merged rows), 9, 10, 13 and 14 and the figures in `results/` use the merged country labels; tables 15 to 17 give each source separately. For every person the output file `nationality_merged_persons.csv` keeps the MB value, the original IMSLP categories, the merged labels, the source and the weights.

The weights make a person with two labels count half for each, so the counts in the tables can have fractions (for example 872.33).

Result: composers with a nationality after merging: IMSLP piano list 8,329 of 10,485 (79.44%), GiantMIDI-Piano candidate list (2026) 21,717 of 27,386 (79.30%), GiantMIDI-Piano composer table 2,508 of 2,783 (90.12%), PBSCR 3,138 of 3,726 (84.22%), MAESTRO 43 of 43, SMD 11 of 11 and MAPS 23 of 24 (Ferd. Keller has none; `results/table1_coverage.csv`). With MB alone the IMSLP piano list has 2,831 (27.00%).

### 6.5 Wikidata citizenship

Wikidata citizenship (P27) is used only as a robustness check, not in any distribution. With MB or Wikidata, the IMSLP piano list would reach 3,859 composers with a nationality (36.81%) and the GiantMIDI-Piano candidate list (2026) 10,292 (37.58%), against 27.00% and 27.22% with MB alone (output of `bias_wikidata_recount.py`).

---

## 7. Birth years and eras

Source: `bias_era_comparison.py`, constant `GROUPS` and function `group`; report `out/bias_chapter/era_comparison.md`, sections 1 to 4.

- **Birth year** is the MB birth year (`begin_date_year`) of the matched artist, taken from the composer master table, or, for composers of the GiantMIDI-Piano composer table not in that table (16), computed with `build_mb_part`. Composers without a match or without an MB birth year are counted in their own rows.
- **Groups** of 50 years: before 1600, 1600-1649, 1650-1699, 1700-1749, 1750-1799, 1800-1849, 1850-1899, 1900-1949, 1950-1999, 2000 or later.
- **Two denominators** (`results/table5_birth_years.csv`): all composers of the list, and only composers with an MB birth year. Example: in the IMSLP piano list 2,901 composers have an MB birth year; 2,240 of them were born 1800-1899.
- **Sources' own years are not used for the distribution.** The source birth years of the two GiantMIDI lists are shown only for comparison ("A or B" is read as A). The IMSLP piano list has no birth years; its earliest work year (section 3.4) is shown separately and is not a birth year.
- **IMSLP period categories** (Ancient, Medieval, Renaissance, Baroque, Classical, Romantic, Early 20th century, Modern) were also fetched (`imslp_nationality_full.md`). They are used, as IMSLP's labels, for the tables of era by region (section 8.4), and are not merged with MB birth years.

### 7.1 Birth years from the IMSLP composer pages (2026-12-07)

Sources: `bias_birthyear_region_2026-12-07.py` (fetch, reading rules, coverage, distribution by region) and `bias_birthyear_country_2026-12-07.py` (country level, grouping for a figure, ratios for each region); reports `out/bias_chapter/birthyear_region_2026-12-07.md` and `out/bias_chapter/birthyear_country_2026-12-07.md`; tables 19 to 21, which `make_results_tables.py` computes again and checks cell by cell against the CSV files of the two reports.

- **Lists and fetch.** The six lists of tables 19 to 21: the IMSLP piano list (the reference), the GiantMIDI-Piano composer table, PBSCR 100, MAESTRO, SMD and MAPS MUS. The IMSLP key of each composer is the one used for the period categories (section 8.4, joining). The composer page of every key was read through the IMSLP API on 2026-12-07: 222 requests of up to 50 pages, 11,100 keys, 3 pages missing (section 2.2).
- **Fields.** The person template of the page gives the birth date in `Born Year` (with `Born Month` and `Born Day`; present on 10,622 pages and filled on 7,552) or, in an older layout, in the free-text field `Birth Date` (present on 522 pages and filled on 496). `Born Year` is read if it is filled, otherwise `Birth Date`. `Flourished` gives years of activity and is not read as a birth year.
- **Reading.** Used: an exact year (a plain year, or a full date with one year); a year marked "c.", "ca." or "circa"; and a single year followed by "?". The last two are counted separately: in the IMSLP piano list 153 c. years and 14 years with ?, against 7,026 exact years. Not put in a group, and listed with their values in `out/bias_chapter/birthyear_region_2026-12-07_not_grouped.csv`: "fl." only, a century or decade only, a range or alternatives ("1850 or 1851", "before 1850"), and other text (for example a date marked "by" or "bap.", which is a limit or a baptism). Nothing is guessed. In the IMSLP piano list 7,193 of the 10,485 composers (68.60%) have a usable year.
- **Groups, nationality and regions.** The 50-year groups of table 5. The MB nationality and the IMSLP nationality categories are kept apart, as in tables 15 to 17 (a composer with n mapped categories counts 1/n in each); regions as in 8.3. For countries (table 20) the nine kept regions are merged into their countries, as in table 2.
- **Coverage by region** (IMSLP piano list, composers with a nationality from the same source). With the IMSLP nationality categories, the IMSLP composer page gives a birth year for 81.84% of the composers: 88.09% of those from Europe but only 46.79% of those from Latin America and the Caribbean. MusicBrainz gives 34.59% (10.83% for Latin America and the Caribbean) and Wikidata 45.49% (8.97%). With the MB nationality the three sources give 97.67%, 97.60% and 82.73%.
- **Why the IMSLP composer page is the main source.** On the reference list it has the highest coverage, and the most even coverage across regions (the coverage of the lowest region divided by that of the highest, among regions with at least 5 composers), with both nationality sources. With the MB nationality it is only just ahead of MusicBrainz; with the IMSLP categories it is far ahead, above all for Latin America and the Caribbean. MusicBrainz and Wikidata birth years are kept as comparisons (table 19, and the outside-Europe rows of table 21).
- **Expected counts.** As in 8.4, with birth-year groups in place of period groups: for a corpus and a region, O is its composers in the region with a birth year, and E = sum over the groups g of N_g x (share of the region among the composers of the IMSLP piano list in g, same nationality source). O/E is given with the exact 95% interval of Ulm (1990) for a Poisson count: lower chi2(2O, 0.025) / (2E), upper chi2(2(O + 1), 0.975) / (2E), computed with the gamma quantile, which is also defined for the fractional O of the IMSLP categories (there the interval is an approximation). E below 5 is computed and marked "E < 5". With the MB nationality the reference has no composer from Africa, so E = 0 and there is no ratio.
- **Results** (table 21, birth year from the IMSLP composer page). Outside Europe, the GiantMIDI-Piano composer table has O/E 0.85 (0.75 to 0.96) with the MB nationality and 0.76 (0.69 to 0.83) with the IMSLP categories; PBSCR 100 has 0.16 (0.02 to 0.57) and 0.22 (0.06 to 0.57); MAESTRO has 0.34 with either source, with intervals that include 1. By region, with the IMSLP categories, the GiantMIDI-Piano composer table has 0.49 (0.39 to 0.60) for Latin America and the Caribbean and 0.84 (0.75 to 0.94) for Northern America. For MAESTRO, SMD and MAPS MUS every region outside Europe has E below 5.
- **Two ways of placing composers in time.** Era by IMSLP period category (8.4; tables 13, 14, 16, 17 and 18) and birth-year group from the IMSLP composer page (this section; tables 19 to 21) are both kept. The first is a style label given by IMSLP editors, the second a birth year; they are not merged. Table 5 gives the MB birth years of all composers of each list, without regions.
- **Figure files.** `results/fig11_birthyear_country_groups.csv` and `results/fig11_birthyear_country_colors.csv` group the countries of table 20 for one figure. A country is shown on its own if it has at least 2% of the reference (IMSLP categories, composers with a birth year) or at least 5% of the GiantMIDI-Piano composer table, PBSCR 100 or MAESTRO; the other countries form one item per region. The grouping is decided once and used for all lists and both nationality sources. The files are for drawing only and are not another way of counting.

---

## 8. Statistics

### 8.1 Unit of counting

The unit is the composer: a key in the IMSLP piano list, the GiantMIDI lists and PBSCR; a matched MB composer in MAESTRO, SMD and MAPS. Works are not counted. Each key counts once whatever its number of rows. Two keys that are the same person (different spellings) count twice in the coverage of a list but once in the composer master table.

Row-weighted figures exist in some reports (`nationality_comparison_r3.md`, section 3; `era_comparison.md`, section 6) but are reference only, because the GiantMIDI-Piano candidate list (2026) is capped at 200 rows per composer.

### 8.2 Two denominators

Shares are given against two denominators, and each table says which:

- all composers of the list (unmatched composers and composers without a nationality are counted in their own rows), which shows coverage;
- only composers with a nationality (or with a birth year), which shows the distribution.

Percentages are computed from the unrounded counts and rounded once, to two decimals (`make_results_tables.py`, function `pct`). Fractional weights (6.4) are added up as exact fractions with Python's `fractions` module before rounding.

Percentages, ratios and expected counts in the tables and figures are computed from exact counts and rounded half up (`half_up.py`; for example, 3.125 becomes 3.13). Some intermediate reports in the repository's `out/` folder were written with round-half-to-even formatting, so a value at an exact half can differ in the last digit; for example, Ukrainian people in table 6 is 3.13, while `out/bias_chapter/new_corpora_step2.md` shows 3.12.

### 8.3 World regions

Source: `validation/region_map.csv` (125 labels), used in `make_results_tables.py` (section "tables 8 to 10").

Regions follow the M49 standard of the United Nations Statistics Division (United Nations Statistics Division, Standard Country or Area Codes for Statistical Use (M49), https://unstats.un.org/unsd/methodology/m49/). In the words of that source, "the assignment of countries or areas to specific groupings is for statistical convenience and does not imply any assumption regarding political or other affiliation" (United Nations Statistics Division, M49, same page).

Every label that occurs (MB nationalities and mapped IMSLP labels) is assigned to one of six M49 regions: Europe (59 labels), Asia (29), Latin America and the Caribbean (22), Africa (10), Northern America (3), Oceania (2). M49's own assignments are followed, including some that readers may not expect:

- Russia is counted entirely in Eastern Europe, so in Europe;
- Türkiye (Turkey), Cyprus, Georgia, Armenia, Azerbaijan and Israel are in Western Asia, so in Asia;
- Mexico is in Latin America and the Caribbean (M49 sub-region Central America), not in Northern America.

Labels that M49 does not list (the 9 kept regions, Kingdom of the Netherlands, Czechoslovakia, East Germany, Soviet Union, Taiwan, and the rule 5 IMSLP labels) are assigned to the region where most of their territory lies today; for example the Soviet Union is in Europe because most of its territory is now Russia, which M49 places in Eastern Europe. Taiwan, which M49 does not list separately, is placed in Asia (Eastern Asia). The note of each row names its basis: the row of `validation/region_map_sources.csv` and the saved page under `external/sources_2026-11-28/`. For 101 labels this is the M49 table itself; the other 24 have a quoted Wikipedia article, and 20 of them are placed by the rule of the present-day territory above, which is an inference by rule, not a row-level source (section 4.7). Fractional weights (6.4) are kept, so region totals equal the number of composers with a nationality (the script stops otherwise).

`results/table8_regions.csv` gives each list under three nationality sources: MB only, IMSLP categories only, and merged.

**By source (tables 15 to 17, 2026-12-01).** The main regional results are given for each nationality source separately (section 6.4), in three versions: mb (MB nationality only), imslp (IMSLP categories only, 1/n) and merged (supplement). In each version the reference is the IMSLP piano list restricted to its composers with a nationality in that version, so a corpus is always compared with the reference through the same source. `results/table15_europe_share_by_source.csv` gives the regional shares of the eight lists; `results/table16_outside_europe_by_source.csv` the outside-Europe ratios of the five corpora, overall and era-adjusted, with the formulas of table 14 (8.4); `results/table17_romantic_by_source.csv` the share from outside Europe among Romantic composers. The values equal `out/checks/nationality_by_source_2026-12-01.md`, and the merged rows equal tables 8, 13 and 14 (`make_results_tables.py` stops otherwise).

With MB nationality the IMSLP piano list has 78.21% of its 2,831 composers with a nationality in Europe; with IMSLP categories, 66.00% of 8,292 (table 15). The two references differ because MB nationalities cover mainly the composers matched to MB, whereas IMSLP categories also cover many composers that MB lacks, among them many from Latin America (table 4).

### 8.4 Era

Sources: `bias_era_periods.py` (writes `out/bias_chapter/era_periods_persons.csv`, one row per composer and list), `make_results_tables.py` (section "tables 13 and 14"); coverage report `out/bias_chapter/era_sources_coverage.md` (`bias_era_sources.py`).

This section places composers in time by IMSLP period category (tables 13, 14, 16, 17 and 18). Since 2026-12-07 section 7.1 also places them by birth year, read from the IMSLP composer pages (tables 19 to 21). The two ways are kept side by side and are not merged; the reasons given below for not using birth years refer to the MB and Wikidata birth years.

**Why not birth year.** Era is taken from IMSLP period categories, not from birth years, because birth years are missing far more often for composers from outside Europe. Among the composers of the IMSLP piano list with a merged nationality (weighted as in 6.4), an MB birth year exists for 41.23% of the European composers but only 11.01% of those from Latin America and the Caribbean; a Wikidata birth year for 58.07% and 9.36%; an IMSLP period category for 99.81% and 100.00% (`era_sources_coverage.md`, section 1.1). Grouping by birth year would leave out most Latin American composers. The distribution by MB birth year in 50-year groups is still given in `results/table5_birth_years.csv` (section 7).

**IMSLP period categories.** IMSLP files composer pages under 8 categories of Category:People by time period (saved crawl of 2026-11-22, `out/bias_chapter/imslp_period_probe/`). IMSLP gives these ranges (https://imslp.org/wiki/Browse_people_by_time_period, checked 2026-11-27):

| IMSLP category | IMSLP's range | Group used here |
|---|---|---|
| Ancient | before 0 to 476 | Renaissance or earlier |
| Medieval | 476-1400 | Renaissance or earlier |
| Renaissance | 1400-1600 | Renaissance or earlier |
| Baroque | 1600-1760 | Baroque |
| Classical | 1730-1820 | Classical |
| Romantic | 1815-1910 | Romantic |
| Early 20th century | 1900-1945 | Early 20th century |
| Modern | 1945 to present | Modern |

These are style periods, assigned to each composer by IMSLP editors, and the ranges overlap; they are not birth-year bands. The three earliest categories are merged, which gives six groups (`bias_era_periods.py`, constant `GROUP_OF`).

- **Joining.** The same as for the IMSLP nationality categories (6.3) and as source (b) of `bias_era_sources.py`: for the IMSLP piano list, the GiantMIDI-Piano candidate list (2026) and PBSCR (also PBSCR 100), the key itself, letter for letter; for the GiantMIDI-Piano composer table, its split key "Surname, Given", or, if that is not an IMSLP name, the single IMSLP category link of its MB composer; for MAESTRO, SMD and MAPS, the single IMSLP category link of the matched MB composer (local MB database, read only), or, for the two MAPS composers without one, the IMSLP key from the archived IMSLP category page (section 3.6). The script checks, for every composer, that the IMSLP key found in this way gives the same IMSLP nationality categories as the merged table.
- **Weights.** A composer with n merged nationality labels and m period groups counts 1/(n x m) in each combination, so each composer adds up to 1.
- **Composers without a period** are not filled in and are left out of tables 13 and 14. Among composers with a merged nationality: IMSLP piano list 16, GiantMIDI-Piano candidate list (2026) 65, GiantMIDI-Piano composer table 13, PBSCR 13, MAESTRO 1 (Vladimir Horowitz, whose IMSLP page has a nationality category but no period category); none in PBSCR 100, SMD and MAPS (the one MAPS composer without a nationality, Ferd. Keller, has no period either).

**Periods reflect the creative period, not the birth year.** Of the 883 composers of the IMSLP piano list with the category Early 20th century and an MB birth year (among those with a merged nationality), 761 were born 1850-1899 (`era_sources_coverage.md`, section 3.1). This fits the nationality principle (6.2), which also refers to the main creative period.

**Tables.** `results/table18_period_share.csv` (2026-12-01) gives the share of each period group among all composers of each list with an IMSLP period category, whatever their nationality (m period groups count 1/m each); restricted to the composers with a merged nationality, the same count equals the composers and share_of_list of table 13 (`make_results_tables.py` stops otherwise), so the two differ only in the denominator. `results/table13_era_region.csv` gives, for each of the eight lists (the seven lists and PBSCR 100) and each period group, the composers with both a merged nationality and a period, by region (count and share of the row), with Europe and outside-Europe shares, and an "all periods" row whose note gives the number left out for lack of a period.

`results/table14_era_adjusted.csv` compares the five corpora with the IMSLP piano list for four regions (outside Europe, Latin America and the Caribbean, Northern America, Asia). All counts are weighted and use only composers with a merged nationality and a period:

```
N                      = corpus composers
N_p                    = corpus composers in period group p
actual                 = corpus composers in the region
IMSLP share            = IMSLP composers in the region / IMSLP composers
IMSLP share_p          = IMSLP composers in the region and in p / IMSLP composers in p
expected_overall       = N x IMSLP share
expected_era_adjusted  = sum over the period groups p of N_p x IMSLP share_p
ratio_overall          = actual / expected_overall
ratio_era_adjusted     = actual / expected_era_adjusted
```

The era-adjusted expected count is what the corpus would have if, period by period, it had the IMSLP piano list's regional shares; the script stops if a corpus has composers in a period in which the IMSLP piano list has none. Ratios use unrounded values; expected counts are given to one decimal. When an expected count is below 5, the ratio is left empty and the note says "too few". expected_overall differs slightly from expected_if_like_imslp of table 10 (8.5), because composers without a period are left out on both sides; the largest difference is 854.5 against 858.9 (GiantMIDI-Piano composer table, outside Europe).

**Results by source** (tables 16 and 17; the range runs over the two single sources, MB and IMSLP categories).

- Among Romantic composers, the share from outside Europe is 14.76% to 23.64% in the IMSLP piano list, 12.60% to 15.26% in the GiantMIDI-Piano composer table, 2.58% to 4.14% in PBSCR 100 and 0.00% to 2.00% in MAESTRO (table 17).
- Outside-Europe ratio (table 16): for the GiantMIDI-Piano composer table, 0.61 to 0.76 overall and 0.69 to 0.87 era-adjusted; for PBSCR 100, 0.10 to 0.11 and 0.16 to 0.17; for MAESTRO, 0.11 to 0.14 and 0.18 to 0.24. SMD has too few expected composers with either source; MAPS has 0 composers from outside Europe against 7.8 expected overall with IMSLP categories (ratio 0.00) and too few otherwise.
- With either source, every ratio that can be computed is below 1, and the era adjustment raises it only a little.

**Results with the merged nationality (supplement; tables 13 and 14).**

- Among Romantic composers, the share from outside Europe is 23.93% in the IMSLP piano list, 15.58% in the GiantMIDI-Piano composer table and 3.55% in PBSCR 100; none of the 25 Romantic composers of MAESTRO is from outside Europe (table 13).
- Outside-Europe ratio, overall and era-adjusted (table 14): for the GiantMIDI-Piano composer table, 0.61 and 0.69; for PBSCR 100, 0.09 and 0.14; for MAESTRO, 0.07 and 0.12 (1 composer from outside Europe against 14.4 and 8.6 expected). For MAESTRO these are lower than with either source alone, because the merged reference draws mostly on IMSLP categories while MAESTRO's composers all have an MB nationality (6.4). Table 14 leaves out Vladimir Horowitz (United States), who has no IMSLP period category, so it has 42 MAESTRO composers and 1 from outside Europe, while table 10 has 43 and 2. If Horowitz were counted in Early 20th century, MAESTRO would have 2 composers from outside Europe against 9.11 expected after adjustment, a ratio of 0.2196; in Modern, 9.08 expected and 0.2203. The overall ratio would be 0.1358 in both cases (2 against 14.73 expected), close to the 0.14 of table 10. (Computed for this document from the same files and formulas; not in a table.)
- For the GiantMIDI-Piano composer table the era-adjusted ratios are 0.95 for Northern America, 0.95 for Asia and 0.29 for Latin America and the Caribbean (90.5 composers against 312.4 expected).
- The era adjustment explains only a small part of the differences: outside-Europe ratios rise only from 0.61 to 0.69, from 0.09 to 0.14 and from 0.07 to 0.12, and Latin America and the Caribbean stays at 0.29 in the GiantMIDI-Piano composer table.

### 8.5 Comparison with the IMSLP piano list

`results/table10_representation.csv` (same script, section "table 10"):

```
corpus share   = composers of the corpus in the region / corpus composers with a nationality
IMSLP share    = the same for the IMSLP piano list (merged nationality; supplement, see 6.4)
ratio          = corpus share / IMSLP share
expected       = corpus composers with a nationality x IMSLP share   (column expected_if_like_imslp)
```

A ratio above 1 means the region has a larger share in the corpus than in the IMSLP piano list. The ratio equals the actual count divided by the expected count. The expected count uses the unrounded IMSLP share and is given to one decimal; for example MAESTRO has 2 composers from outside Europe, against 14.7 expected. Table 10 gives the ratio in every cell; tables 14 and 16 leave it empty, with the note "too few", when the expected count is below 5, because a ratio based on so few expected composers says little. SMD and MAPS have so few composers with a nationality (11 and 23) that most of their cells fall below this limit.

### 8.6 Selection rates

- **PBSCR** (`bias_new_corpora_step2.py`; `new_corpora_step2.md`, section E.2e; `results/table6_pbscr_selection.csv`): for each IMSLP nationality category, composers in PBSCR 100 divided by composers in the PBSCR metadata (for how the authors chose the list, see section 3.7). A person with several categories counts once in each. The overall rate is 100 of 3,726 (2.68%).
- **GiantMIDI** (`results/table4_brazilian_composers.csv`, from `imslp_nationality_2022.md`): composers of the authors' 2022 candidate list with Brazilian people who are also in the GiantMIDI-Piano composer table: 33 of 190 (17.37%). For all composers with an IMSLP category no exact rate exists in the reports; 2,489 of 14,836 (16.78%) is given as an upper bound, because its numerator includes 25 composers found through MB IMSLP links and not restricted to the authors' 2022 candidate list.

### 8.7 Samples

| Sample | Script, constant | Seed | Size | Use |
|---|---|---|---|---|
| unmatched composers | `bias_unmatched_audit.py`, `SEED`, `SAMPLE_SIZE` | 20261118 | 100 + 100 | 4.1 |
| new r3 matches | `stage1_composer_alignment_r3.py`, `SAMPLE_SEED`, `SAMPLE_N` | 20261120 | at most 30 per list and rule | 4.2, round 1 |
| matches whose years cannot be checked | `bias_unverified_sample.py`, `SAMPLE_SIZE` | 20261121 | 30, 30, 27 | 4.4 |
| nationality accuracy | `bias_imslp_nationality_full.py`, `SEED`, `SAMPLE_SIZE` | 20261124 | 30 + 30 | below |
| IMSLP page creation dates | `bias_imslp_page_dates.py`, `SEED`, `N_SAMPLE` | 20261125 | 40 + 40 | below |

All samples use Python's `random.Random(seed).sample` on a population sorted by key, so they can be redrawn exactly.

- **Nationality accuracy** (`out/bias_chapter/nationality_accuracy_sample.md`, judgements in `validation/nationality_accuracy_judgments.csv`). From the IMSLP piano list: sample 1 from the 2,234 composers who have all three nationality sources (MB, Wikidata citizenship, IMSLP category), sample 2 from the 4,514 who have only an IMSLP category. The evidence for each person (IMSLP composer page fields, Wikidata labels, MB area and comment) was collected by script, and each judgement rests on it and records its reason; one row (Deppen, Jessie L.) has no citable source yet (section 4.7). "Consistent" means pointing to the country of the main creative period or to the composer's national cultural area. Sample 1: MB consistent 30 of 30; Wikidata consistent 27, "different standard" 2 (for example birthplace), cannot judge 1; IMSLP consistent 30. Sample 2: IMSLP consistent 27, cannot judge 2, different standard 1. No source was judged wrong in either sample; the 95% Wilson upper bound of the wrong rate is 11.35% for 0 of 30 and 12.46% for 0 of 27 (`results/table11_error_checks.csv`).
- **IMSLP page creation dates** (`out/bias_chapter/imslp_page_dates.md`, sections D.1 to D.3). Question: were the Brazilian composers of the GiantMIDI-Piano candidate list (2026) that are missing from the authors' 2022 candidate list added to IMSLP later? Groups: Brazilian people in the GiantMIDI-Piano candidate list (2026) but not in the authors' 2022 candidate list (907), and in both (188). The date is the first revision of the composer's "Category:" page on IMSLP (UTC). Added group: earliest 2020-04-11, latest 2023-02-24 (29 in 2020, 7 in 2021, 3 in 2022, 1 in 2023); control group: 2009-03-28 to 2020-01-26. The ranges do not overlap, but these dates alone cannot show when the authors collected their data.

### 8.8 What kind of statistics

Most results are descriptive: counts, percentages, ratios and expected counts. No hypothesis test was made. Two kinds of 95% interval are given: for the birth-group-adjusted ratios of `results/table21_birthyear_expected.csv`, the exact interval of Ulm (1990) for a Poisson count (section 7.1); and for the error checks (sections 5 and 8.7, `results/table11_error_checks.csv`), a Wilson score interval for each rate (function `wilson` in `make_results_tables.py`, with z = 1.96). The other ratios and shares (for example tables 10, 14 and 16) have no interval.

```
p = wrong / n
centre = (p + z^2 / (2n)) / (1 + z^2 / n)
half   = z * sqrt(p (1 - p) / n + z^2 / (4 n^2)) / (1 + z^2 / n)
interval = centre - half to centre + half
```

The Wilson interval is used because it stays within 0 to 100% and remains sensible when no error is found in a small sample (0 of 30 gives 0 to 11.35%).

---

## 9. Software and reproducibility

### 9.1 Software

- Python 3.13.14 with pandas 3.0.6, numpy 2.5.4, psycopg2 2.9.13 (database access), requests 2.34.2 (the probes that contacted IMSLP, Wikidata and GitHub), rapidfuzz 3.14.6 (only in the two diagnostic scripts of 3.1), and the standard library (csv, json, re, unicodedata, urllib, hashlib, random, fractions, difflib and others).
- The figures (`make_results_figures.py`) were drawn with a separate Python 3.13.11 installation that has matplotlib 3.10.8; the main installation has no matplotlib.
- Database: the local MusicBrainz mirror (PostgreSQL 18.3, `musicbrainz-docker/`), last replication 2026-11-04. All project scripts open read-only sessions or run SELECT statements only.

### 9.2 Order of the scripts

Each script reads the outputs of earlier ones. For the frozen data:

1. `stage1_composer_alignment.py` (stage 1 match tables of the IMSLP piano list, MAESTRO and the GiantMIDI-Piano candidate list (2026); reads `overrides/composer_overrides.csv`, including the MAESTRO roles of section 3.10)
2. `stage1_giantmidi_authors.py` (match table of the authors' 2022 candidate list; used for comparison and for section 8.6)
3. the earlier, superseded versions of the master table and nationality comparison (`stage3_composer_master.py`, `bias_nationality_comparison.py`), because later scripts compare against them and check their fingerprints; then `bias_unmatched_audit.py` and the judgements in `validation/unmatched_audit_judgments.csv`
4. `stage1_composer_alignment_r2.py` (revision r2; its tables are read by r3 for comparison and by the review table's accepts)
5. `stage1_composer_alignment_r3.py` (revision r3)
6. `stage1_r3_review.py` (not run on its own; its function `load_reviewed_map` applies the review table wherever a match table is read)
7. `stage1_composer_alignment_pbscr.py` (PBSCR's own match table), then the judgements `validation/pbscr_new_only_judgments.csv` and the review file `validation/pbscr_review.csv`, and `bias_pbscr_matching_compare.py` (comparison with the earlier method; checks where each review row comes from)
8. `stage2_work_alignment.py` for MAESTRO (its output `maestro_aligned.csv` is read by stage 3 for arranger rows)
9. `stage3_composer_master_r3.py` (composer master table)
10. `bias_nationality_comparison_r3.py`, `bias_era_comparison.py`
11. `bias_wikidata_probe.py`, `bias_wikidata_birthcheck.py`, `bias_wikidata_recount.py`, `bias_wikidata_gap_kept.py` (writes `out/bias_chapter/wikidata_gap_kept.csv`)
12. `bias_imslp_nationality_probe.py`, `bias_imslp_nationality_full.py`, `bias_imslp_nationality_2022.py`, `bias_imslp_page_dates.py`
13. `bias_new_corpora.py`, `bias_new_corpora_step2.py`. Their reports `new_corpora.md` and `new_corpora_step2.md` are historical: the PBSCR numbers are from the earlier, borrowed matching, and MAPS has 18 composers and MAESTRO 44. The reports are the versions of 2026-11-23 and 2026-11-24 and are not overwritten, so that the record `out/bias_chapter/new_corpora/maps_prefixes.csv` stays unchanged. Since 2026-12-03 the two scripts can be rerun (since the MAPS prefix bk was given five composers on 2026-11-29 they had stopped): they allow several composers for one prefix and write new files to `out/checks/`. The reruns of 2026-12-03 (`out/checks/new_corpora_2026-12-03.md`, `new_corpora_step2_2026-12-03.md`) differ from the old reports only in the MAPS numbers (24 composers instead of 18) and in one composer, Émile Wesly, in the borrowed PBSCR matching. Of the old reports, the MAPS parts are replaced by tables 1 and 5 and the PBSCR matching by `out/stage1_composer/composer_map_pbscr.csv` and tables 1, 2, 5, 8 and 9; the SMD parts, the PBSCR category counts and the selection rates of section E.2e (table 6) are still used as they are. The merged-nationality script reads the constant `MAPS_PREFIX` from `bias_new_corpora.py` directly, and the MAESTRO and MAPS rows of tables 1 and 5 (and the MAESTRO row of table 4) are counted from the per-composer and master tables (`out/bias_chapter/data_change_2026-11-29.md`, sections 3 and 8).
14. `bias_nationality_merged.py`. Since 2026-12-03 and 2026-12-04 the scripts of items 12 (the last two) and 14 write new dated files to `out/checks/`; `make_results_tables.py` reads their reruns of 2026-12-04 (`*_2026-12-04_v26`), which give the same tables as the reports in `out/bias_chapter/`
15. `bias_era_sources.py` (coverage of birth-year and era sources by region) and `bias_era_periods.py` (IMSLP period groups of every composer, `out/bias_chapter/era_periods_persons.csv`; reads the IMSLP links of MB composers from the local database)
16. `bias_birthyear_region_2026-12-07.py` (reads the IMSLP composer pages once, then works from the saved pages: coverage and distribution by region) and `bias_birthyear_country_2026-12-07.py` (country level, grouping for a figure, ratios for each region); both write new dated files to `out/bias_chapter/` (section 7.1)
17. `make_results_tables.py` (also reads `out/bias_chapter/giantmidi_error_side.csv`, the side of the 17 nationality errors, `out/bias_chapter/era_periods_persons.csv` for tables 13 and 14, and the two scripts of item 16 with their CSV files for tables 19 to 21), then `make_results_figures.py`

The review lists of section 4 (`bias_era_year_mismatch.py`, `bias_unverified_sample.py`, `bias_risky_matches.py`) were run before the rejects they led to. They were not rerun afterwards, and they would now stop (or, for `bias_unverified_sample.py`, overwrite the reviewed report), so their reports show the state before the review.

### 9.3 Self-checks

- Expected counts are written into the scripts (constants such as `EXPECTED`, `EXPECTED_USABLE`, `EXPECTED_JUDGMENTS`). If a run gives other numbers, the script stops before writing any file.
- Scripts check the SHA-256 fingerprints (first 8 hexadecimal digits) of the files they read, and the probe scripts check the 14 frozen files at start and end.
- Numbers copied from one report into another are compared cell by cell (for example `make_results_tables.py` checks every copied number against its source report).
- Numbers written in the documents: on 2026-12-04 every number in the summary, this document and the READMEs that is computed from the data was traced to its source (a results table, a report, a validation table, a raw file or a saved page) and recomputed where possible; the list is `out/checks/number_trace_2026-12-04_v28.csv` (1,336 numbers, each with its source and status; three numbers quoted from the MAPS documentation, which is not in the repository, have no source there). `out/checks/check_outward_numbers.py`, which `make_release.py` runs before it writes `release/`, compares 669 numbers and statements of these files with the current tables and with values recomputed from the data, and stops on a difference; `out/checks/check_supervisor_summary_numbers.py` checks the 123 numbers of the summary against their sources; `out/checks/check_figures.py` checks the values drawn in the figures against the tables.
- Link types and area types are looked up by name in the database and must be unique.

### 9.4 Saved network responses

Every response from IMSLP, Wikidata and GitHub was saved with the request, the time and a "complete" flag (`out/bias_chapter/*/` folders, `meta.json` and `*_meta.json`). When a complete saved set exists, the scripts read it and do not connect again; a partial set makes them stop. Two probes of other authority files (VIAF, Library of Congress, RISM, lobid) were stopped early or gave little and are not used in the results.

### 9.5 Frozen data

The data were first frozen at commit 09e9690 (2026-11-30): copies of the 186 files frozen then (data, judgement and override tables, pipeline scripts and results tables) are in `archive/frozen_2026-11-30/` at their original paths. The data were last changed at commit e0a9407 (2026-11-30), when the author reversed the three rejects of Émile Wesly (section 4.5; `validation/en/review_reversals.csv`); later commits added tables 15 to 21, the files for outside readers in `release/` and changes of wording, without changing any data; the class and the confidence of one row of table 7 (Martín Lazare) were changed by the author on 2026-12-04 (section 4.7), which changes no match and no nationality. The current frozen set is `archive/frozen_2026-12-07_v38/`: the files that the results and the documents depend on, at their original paths, with a `MANIFEST.csv` that gives the SHA-256 fingerprint of each and whether it changed since the previous frozen set. Earlier frozen sets are kept unchanged, among them `archive/frozen_2026-11-27/` (23 files, before the two data changes of 2026-11-29 and 2026-11-30; fingerprints in `CLAUDE.md`, section 0), `archive/frozen_2026-11-29/` (72 files, after the data change of 2026-11-29) and `archive/frozen_2026-11-30/`. The records of the two data changes are `out/bias_chapter/data_change_2026-11-29.md` and `out/bias_chapter/data_change_2026-11-30.md`.

### 9.6 How someone else can reproduce the results

- **From the saved outputs (recommended).** The tables in `results/` can be rebuilt with `make_results_tables.py` and `make_results_figures.py` alone, which read only the saved reports and tables and need no database or internet.
- **From scratch.** One needs the raw files in `raw/` (third-party data; see each dataset's licence), a MusicBrainz database at replication sequence 190240 (2026-11-04), and the scripts in the order of 9.2. The database connection settings in `stage1_composer_alignment.py` (`DB_CONFIG`) must be changed to one's own. With a different MusicBrainz date, the counts will differ and the scripts will stop at their expected-count checks; this is intended, and the constants must then be updated by hand. The manual decisions (`overrides/`, `validation/`) are inputs and are not recomputed. Some scripts also read a local checkout of the public GiantMIDI-Piano repository (the authors' YouTube match table and composer table), used only to rebuild an earlier comparison; its location is written in `bias_data_provenance.py` and must be changed. Some scripts write Chinese report text.

---

## 10. How the code was written and checked

How the analysis code was written is stated in section 4.7. The IMSLP crawler (imslp_crawler.py) and the modified GiantMIDI-Piano script used for the GiantMIDI-Piano candidate list (2026) were provided by the author. The criteria were set or approved by the author, and every judgement is recorded with its reason and its source or rule, so that readers can check each one; judgements without a citable source are listed in `out/checks/knowledge_labels_2026-11-30.md`.

---

## 11. Known limitations

1. **Coverage of MusicBrainz is low for the long tail.** Only 29.25% of IMSLP composers and 29.62% of the GiantMIDI-Piano candidate list (2026) composers are matched (`results/table1_coverage.csv`). Matching rises with the number of works a composer has in the list: in the IMSLP piano list from 19.26% for composers with 1 row to 67.57% for 100 rows or more (`results/table3_matching_by_works.csv`). MB-only distributions therefore describe better-known composers.
2. **The merged nationality depends on IMSLP's categories**, which cover about 79% of the reference lists but were not checked one by one, except in the 60-person sample. Where both sources have a nationality, 2.2 to 3.4% of persons disagree after the 9 kept regions are merged into their countries (96 of 2,794 in the IMSLP piano list, 247 of 7,273 in the GiantMIDI-Piano candidate list (2026), 34 of 1,537 in the GiantMIDI-Piano composer table); on the original labels more disagree, because England and United Kingdom and similar pairs are recorded as different labels. MB is used in every such case.
3. **`nationality_approx` is not nationality** (6.2): it follows MB's area, which may reflect present-day borders, residence or birth, and city areas are mapped to today's country. Some IMSLP labels were mapped to present-day countries (Prussian to Germany, Bohemian to Czechia).
4. **Exact matching misses spelling variants.** Composers spelled differently in the source and in MB are only matched through IMSLP links or the r3 variants. Missing matches are probably not random with respect to language and region.
5. **Wrong matches remain possible.** The review covered all matches with disagreeing years, all risky categories and a sample of matches without years; matches through IMSLP links are only as good as the links in MB, and the Wikidata check cannot detect errors shared by MB and Wikidata (5.1). Within the stage 1 rules, a match whose birth year disagrees but whose death year agrees is not flagged.
6. **The GiantMIDI-Piano candidate list (2026) is capped at 200 rows per composer** and differs from the authors' 2022 candidate list (it reflects IMSLP in 2026 and misses 13 composers that only the authors' later accented-initial extension would collect; `giantmidi_corpus.md`, section 7.2). Row counts are not used.
7. **The GiantMIDI-Piano composer table is not a reliable nationality source**, despite being described as manually checked; its values are only compared with MB.
8. **SMD and MAPS composers were assigned by hand.** All MAPS pieces are counted since 2026-11-29, but one composer of the bk prefix (Ferd. Keller) is not identified; he is counted among the 24 MAPS composers without a nationality. The small size of both corpora makes percentages and ratios unstable.
9. **Judgements on individual composers are only as good as their sources.** Every judgement is recorded with its reason. Those that affect the data rest on a source or a stated rule; the web addresses cited in the review table and in the PBSCR judgements were saved only on 2026-11-30, after the judgements, so the pages may have changed in between (section 4.7). Judgements without a citable source are counted only in table 11 and are not cited as conclusions; the classification counted in table 7 was checked fact by fact against saved pages of IMSLP, Wikipedia, (for one fact) *A Woman of the Century* (1893, via Wikisource) and (for one row) Parent 1907 (*Répertoire encyclopédique du pianiste*, via archive.org) (MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization), with places assigned to today's countries; after the author's corrections of ten reasons none of its rows is contradicted, and none lacks a source for a key fact (section 4.7).
10. **Mostly descriptive statistics.** Differences between lists are described, not tested. Table 21 gives exact 95% intervals (Ulm 1990) for the birth-group-adjusted ratios, and table 11 Wilson intervals for the error rates, which come from small samples and are wide; the other ratios and shares have no interval.
11. **The IMSLP piano list is the reference, not the truth.** It reflects what IMSLP holds (composer pages, not scores; whether scores can be downloaded was not checked).
12. **The page-date sample cannot date the GiantMIDI authors' crawl**, so the explanation that IMSLP added many Brazilian composers later remains a hypothesis.
13. **Reproduction needs the same MusicBrainz snapshot**; with another snapshot the scripts stop by design (9.6).
14. **Several review reports were not rerun after the review** (9.2), so their numbers describe the state before the rejects; the final numbers are in the frozen reports and in `results/`.
15. In lists derived from IMSLP, a composer is whoever IMSLP names in the Composer field; for anthologies and arrangements this can be a compiler, editor or publisher (for example Estienne Roger and Robert Bremner).
16. **Some review results have no recorded reasons.** Matches that were kept after a review are not all recorded one by one: 29 matches whose Wikidata birth year is more than 10 years from MB, and 107 matches whose years disagree (section 4.3), were kept without a recorded reason. For the random sample of matches whose years cannot be checked, only the tallies are recorded (section 4.4).
17. **PBSCR keys are older IMSLP category names**, and IMSLP nationality categories are looked up by key letter for letter, so up to 9 PBSCR keys miss their categories (section 3.7).
18. **"Outside Europe" is not the same as "non-Western".** Nationality is counted, not ethnicity or musical tradition. Composers of settler states (United States, Canada, Australia, Argentina and others) count as outside Europe, while for example Ignatius Sancho (PBSCR metadata), born into slavery to African parents and active in London, counts as United Kingdom.
19. **IMSLP period categories are style labels** assigned by IMSLP editors, with overlapping ranges (8.4). A composer can have more than one (49 of the 8,329 composers of the IMSLP piano list with a merged nationality; `era_sources_coverage.md`, section 1.1).
20. **The reference is IMSLP as crawled in 2026.** Brazilian composers in particular were added to IMSLP recently: of the 1,095 composers with Brazilian people in the GiantMIDI-Piano candidate list (2026), 907 (82.83%) are not in the authors' 2022 candidate list, and in a random sample of 40 of these 907 every IMSLP composer page was created between 2020-04-11 and 2023-02-24 (29 in 2020, 7 in 2021, 3 in 2022, 1 in 2023), against 2009-03-28 to 2020-01-26 for a sample of 40 of the 188 in both lists (`out/bias_chapter/imslp_page_dates.md`; 8.7). No such record exists for other Latin American nationalities. Part of the gap of a corpus built from an earlier IMSLP snapshot, such as GiantMIDI-Piano, may therefore come from the snapshot and not only from selection; when the GiantMIDI authors collected their data is not known exactly (item 12). The era adjustment (8.4) does not address this.
21. **The RDA rule decides the composer of a piece that involves two people** (section 3.10), and its mechanical classification can differ from what RDA says about a piece. MAPS bk_xmas5, Gustav Lange's "To Christmas" (Fantasia), Op. 172 No. 5, is a fantasia on several Christmas songs. RDA lists "paraphrases of various works" as adaptations, but the rule gave R: the title has both an adaptation marker and medium evidence, and LC has no record of the piece, so the in-case-of-doubt rule applies. The composer stays Lange, because the original songs are not named in the sources, so the result is the same either way.
22. **RDA is an Anglo-American library standard.** It was adopted because it can be cited and its decisions reproduced from archived texts and LC records. Choosing it is itself a cultural position: other traditions draw the line between arrangement and new work differently, and LC records reflect what US libraries hold.
23. **Regional labels recorded but not changed.** Jack Ailau is in the GiantMIDI-Piano candidate list (2026) only (key "Ailau, Jack", 2 rows). His MB entry has no area, so he has no MB nationality. IMSLP files him under Hawaiian people (crawl of 2026-11-21); his IMSLP composer page gives Nationality Hawaiian, born 1861, died 1894-01-17 (`external/sources_2026-11-30_ailau/pages/001_imslp_Ailau_Jack_wikitext.json`). He is identified with John Keakaokalani Ailau through the Wikipedia article "Mary Pitman Ailau" (`external/sources_2026-11-30_ailau/pages/004_wikipedia_Mary_Pitman_Ailau.json`), which says that she "returned in 1881 to Hawaiʻi where she married musician John Keakaokalani Ailau, better known as Jack Ailau"; its later section dates the marriage "around 1883" and says that he died "on January 17, 1894", the date of death on the IMSLP page. The sources give different birth years: IMSLP 1861, the Wikipedia article "Kinoʻoleoliliha" 1860 ("a printer and musician of Honolulu", `external/sources_2026-11-30_ailau/pages/005_wikipedia_Kinooleoliliha.json`) and the article "Mary Pitman Ailau" 1855; none gives a birthplace. The IMSLP category Hawaiian people is mapped to the present-day country, the United States (category map rule 3, which merges historical or regional labels into the present-day country; `out/bias_chapter/nationality_merged.md`, mapping paragraph), which places him in Northern America; under a cultural-region reading he would fall in Polynesia (Oceania): the Wikipedia article "Polynesia" says that Polynesia "is a subregion of Oceania" and that the Polynesian Triangle "includes the Hawaiian Islands" (`external/sources_2026-11-30_docs/pages/002_wikipedia_Polynesia.html`, saved 2026-11-30); the data keep rule 3. The other composer with Hawaiian people in the eight lists, Berger, Henry, in the GiantMIDI-Piano candidate list (2026), has the MB nationality United States, which the merged data use. Basque people is mapped to País Vasco (rule 2), which the figure grouping merges into Spain (region Europe). The IMSLP category page says of its members: "All are also classified as either Spanish or French, depending on which portion of the region they originated from" (`external/sources_2026-11-28/019_imslp_category_Basque_people.json`). In the per-composer table, the composers with Basque people and no MB nationality are 8 in the IMSLP piano list (6 of them with no other nationality category), 13 in the GiantMIDI-Piano candidate list (2026), 3 in the GiantMIDI-Piano composer table and 4 in PBSCR; none of them also has French people.
24. **Two reports that the results tables used to copy from are kept as written on 2026-11-23 and 2026-11-24** (`new_corpora.md`, `new_corpora_step2.md`; section 9.2, item 13). Their MAPS, MAESTRO and PBSCR matching numbers are historical, and the current numbers are in `results/`. The scripts can be rerun since 2026-12-03 and then write new files to `out/checks/`.
25. **Birth years are not equally complete in every region.** With the IMSLP nationality categories, the IMSLP composer page gives a birth year for 88.09% of the European composers of the IMSLP piano list but only 46.79% of those from Latin America and the Caribbean (table 19); MusicBrainz and Wikidata give even less for that region (10.83% and 8.97%, section 7.1). Tables 19 to 21 count only composers with a birth year, so Latin America and the Caribbean weighs less in the reference than among all its composers with a nationality, and its expected counts are lower; if the composers without a birth year are like the others, the gaps between the corpora and the reference for that region are underestimated.

## Work-level alignment (MAESTRO)

This section belongs to purpose B, the later selection of repertoire. Nothing in it is used in the bias analysis or in the results tables.

Each MAESTRO composer and title was matched to a MusicBrainz work by `stage2_work_alignment.py`, among the works linked to the composer or arranger of the title by a composer, arranger or instrument arranger relation in MusicBrainz: by a catalogue number read from the title, by a collection rule where the title has no catalogue number, by genre and key, or, as a fallback, by title similarity. The titles that the automatic rules sent for review were then checked by the author one by one, with a decision for each (use a given MusicBrainz work, reject the match, or keep the automatic one); the author also decided some titles that already had an automatic match. Where the author made a decision, the decision is used; the other titles keep the automatic match and were not checked one by one. The decisions were made on 2026-11-15 and 2026-11-16 and are in `release/validation/maestro_work_overrides.csv` (a copy of `overrides/work_overrides.csv`). The final matches, one row per recording and one row per title, with a description of every column and the counts, are in `release/work_alignment/`. The year kept in these tables is MAESTRO's year of performance; they contain no year of composition.
