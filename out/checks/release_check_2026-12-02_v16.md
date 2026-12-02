# Check of release/ in round v16 (2026-12-02)

Purpose A. `make_release.py` was run after the figures were redrawn and before external/sources_2026-12-02_talk/ was made. No image is in release/ and no file of release/ names a figure file; release/README.md line 87 and release/methods/METHODS.md lines 642 and 663 mention `results/figures/` or the figure script. Result of the run: 39 files, all identical to commit fad4008 (`git status` shows no change in release/). The report of make_release.py (identical to the one of v15) follows. Also searched: "from knowledge" 0, "Claude (in chat)" 0, "Claude Code" 2 (methods/METHODS.md line 293 and summary line 67, the two paragraphs on the use of AI). None of the 23 lines with "solo" names one of the project's lists.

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
