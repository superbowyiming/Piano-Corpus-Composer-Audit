# Check of release/ in round v17 (2026-12-03)

Purpose A. `make_release.py` was run after all changes of this round. 39 files. Against commit 4c96364: 7 files differ, 32 are identical (sources/sources_index.csv among them: 742 rows from 10 manifests, without external/sources_2026-12-02_talk/).

| File that differs | Caused by |
|---|---|
| MANIFEST.csv | A (source text of sources_index.csv), and the SHA-256 of the files below |
| methods/METHODS.md | B (frozen set path, lines 5 and 659) |
| README.md | B (frozen set path), D (arXiv v3 sentence), A (sources_index.csv described as "archived as evidence") |
| results/table4_brazilian_composers.csv | C (three cells, "the 2022 list") |
| results/table6_pbscr_selection.csv | C (two column names) |
| results/table7_giantmidi_errors.csv | C (one column name) |
| summary/supervisor_summary_2026-12-02.md | B (frozen set path, line 3) |

Searched in release/: Chinese characters 0; "general knowledge" 0; "from knowledge" 0; "Claude (in chat)" 0; "Claude Code" 2 (methods/METHODS.md line 293, summary/supervisor_summary_2026-12-02.md line 67; the two paragraphs on the use of AI); "solo" 36 (section 5 of the report below), none of which names one of the project's lists; "sources_2026-12-02_talk" 0.

## Old list names and "solo" in results/, release/, README.md, docs/METHODS.md and the summary

Searched (any case): `IMSLP solo piano list`; `solo piano list`; `GiantMIDI candidate list`; `GiantMIDI authors' candidate list`; `candidate list (2022)`; `2026 re-run`; `GiantMIDI-Piano composer list`; `PBSCR 100-composer list`; `100-composer list`; `100_composer_list`; `PBSCR (full metadata)`; `full metadata`; `full_metadata`; `MAPS (MUS subset)`; `MUS subset`; `2022 list`; `giantmidi_piano_composer_list`; `imslp_solo`.

| Where | Files | Occurrences of old names | Which |
|---|---|---|---|
| results/ (csv, md, svg) | 30 | 0 | none |
| README.md | 1 | 0 | none |
| docs/METHODS.md | 1 | 0 | none |
| docs/supervisor_summary_2026-12-02.md | 1 | 0 | none |
| release/ outside validation/ | 24 | 0 | none |
| release/validation/ | 15 | 306 | README.md: GiantMIDI-Piano composer list 3, GiantMIDI candidate list 2, 2026 re-run 2; manual_checked_vs_mb_review.csv: GiantMIDI-Piano composer list 31; manual_checked_vs_mb_review_r3.csv: GiantMIDI-Piano composer list 30; table7_classification_sources.csv: GiantMIDI-Piano composer list 192, GiantMIDI candidate list 2, 2026 re-run 2; unmatched_audit_judgments.csv: GiantMIDI candidate list 21, 2026 re-run 21 |

The names in release/validation/ are in the English copies of judgement tables, which keep the list names of the tables they translate, and in their README, which explains them (decision of v14); they were not changed in this round. The general words "composer list(s)" and "re-run" in README.md (lines 46, 151, 171 to 176, 184), docs/METHODS.md (lines 20, 31, 40) and the table of old file aliases in README.md (lines 222 and 224) are not names of the lists as used now.

"solo" (the file name imslp_piano_solo.csv and its variants not counted), outside release/ (release/: section 5 below):

| File | Line | Text around it |
|---|---|---|
| README.md | 46 | date list before the YouTube search and the piano-solo check / 2026-09-15 / |
| README.md | 184 | date list before the YouTube search and the piano-solo check, not the GiantMIDI- |
| docs/METHODS.md | 40 | ade before the GiantMIDI YouTube search and piano-solo filtering, so it is not t |
| docs/METHODS.md | 237 | rs) give A; evidence that the original is not for solo piano (opera, song, balle |

The report of make_release.py follows.

Purpose A. Written by `make_release.py`. Lists only; no file was changed. Paths and file names are not searched.

## 1. Chinese characters (file contents)

| File | Characters | Lines |
|---|---|---|

## 2. Columns that name who judged or decided (columns ending in _by, and author_check): values and counts

| File | Column | Value | Rows |
|---|---|---|---|
| validation/maps_prefixes.csv | author_check | confirmed by the author 2026-11-27 | 25 |
| validation/maps_prefixes.csv | author_check | confirmed by the author 2026-11-29 | 2 |
| validation/review_reversals.csv | decided_by | the author | 3 |
| validation/smd_composers.csv | author_check | confirmed by the author 2026-11-25 | 12 |
| validation/table7_author_corrections.csv | decided_by | the author | 12 |

## 3. Occurrences of "Claude (in chat)", "Claude Code" and other "Claude" (the composer name Claude Debussy not counted)

| File | Text | Occurrences | Where (CSV column, or line for other files) |
|---|---|---|---|
| methods/METHODS.md | Claude Code | 1 | lines 293 |
| sources/sources_index.csv | other Claude | 1 | url (1) |
| summary/supervisor_summary_2026-12-02.md | Claude Code | 1 | lines 67 |

## 4. Occurrences of "general knowledge" (any case)

| File | Occurrences | Lines |
|---|---|---|

## 5. Occurrences of "solo" (any case; the file name imslp_piano_solo.csv and its variants are not counted)

| File | Line | Text around it |
|---|---|---|
| methods/METHODS.md | 40 | e pieces made before the GiantMIDI YouTube search and piano-solo filtering, so it is not the GiantMI |
| methods/METHODS.md | 237 | r and others) give A; evidence that the original is not for solo piano (opera, song, ballet, organ a |
| sources/sources_index.csv | 94 | hshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-26 |
| sources/sources_index.csv | 104 | hshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773*&output=json&fl=timestamp,orig |
| sources/sources_index.csv | 106 | hshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-26 |
| validation/arrangement_rule_rda.md | 28 | ence (R):** the original's medium is visibly different from solo piano. Signs are opera, song, Liede |
| validation/maps_prefixes_sources.csv | 36 | hshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-26 |
| validation/stage1_r3_review.csv | 79 | ountry singer born in 1964; the work on IMSLP is 3 Duets, 3 Solos and 2 Glees, Op.3 (judged from the |
| validation/table7_classification_sources.csv | 493 | 14th_Baron_Berners.html,2026-11-30T06:59:43Z,yes,body: 'the solo piano piece Le poisson d'or (1915)' |
| validation/table7_classification_sources.csv | 686 | 14th_Baron_Berners.html,2026-11-30T06:59:43Z,yes,body: 'the solo piano piece Le poisson d'or (1915)' |
| validation/two_person_pieces_rda.csv | 36 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,no97072997,"Liszt, Franz, |
| validation/two_person_pieces_rda.csv | 36 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 62 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 62 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 63 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n81133547,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 63 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 64 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 64 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 65 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 65 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 66 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 66 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 67 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 67 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 87 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n2016028211,"Liszt, Franz |
| validation/two_person_pieces_rda.csv | 87 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 88 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,no97072996,"Liszt, Franz, |
| validation/two_person_pieces_rda.csv | 88 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 89 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,n84149852,"Liszt, Franz,  |
| validation/two_person_pieces_rda.csv | 89 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 90 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,no97076280,"Liszt, Franz, |
| validation/two_person_pieces_rda.csv | 90 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 91 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,no96056209,"Liszt, Franz, |
| validation/two_person_pieces_rda.csv | 91 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |
| validation/two_person_pieces_rda.csv | 92 | ' (and category 'Pieces based on Paganini's 24 Caprices for Solo Violin'),,no97072997,"Liszt, Franz, |
| validation/two_person_pieces_rda.csv | 92 | ginal's form, while IMSLP 053 names Paganini's caprices for solo violin (another medium) and the pie |

## 6. Archived files named in the manifests of external/

Every archived file named in a manifest exists and has the SHA-256 given there.
