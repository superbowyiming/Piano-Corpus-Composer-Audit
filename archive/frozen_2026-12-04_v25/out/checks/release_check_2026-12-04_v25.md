# Check of release/ in round v25 (2026-12-04)

Purpose A. `make_release.py --frozen-set frozen_2026-12-04_v25` was run after all changes of this round. 39 files. Against commit 46a58e7: 11 files differ, 28 are identical (17 of the 18 tables among them). sources/sources_index.csv has 791 rows from 16 manifests (785 from 15 before), without external/sources_2026-12-02_talk/, external/sources_2026-12-03_brazil_creators/, external/sources_2026-12-03_brazil_creators_v21/ and external/sources_2026-12-03_manual/ (which does not exist yet).

| File that differs | Caused by |
|---|---|
| MANIFEST.csv | L, A, frozen set name (SHA-256 of the files below) |
| methods/METHODS.md | A (54 to 55), L (counts, sources, eighth round), frozen set name (2 places) |
| README.md | L (table 7: 17 errors; class of Lazare), frozen set name |
| results/README.md | L (table 7 counts and sources) |
| results/table7_giantmidi_errors.csv | L |
| sources/sources_index.csv | L (6 rows of external/sources_2026-12-04_lazare/manifest.csv) |
| summary/supervisor_summary_2026-12-02.md | L (two items, first paragraph), frozen set name |
| validation/manual_checked_vs_mb_review.csv | L (note of row 12) |
| validation/manual_checked_vs_mb_review_r3.csv | L (row 12) |
| validation/README.md | L (eighth round, fingerprints, wording of earlier rounds) |
| validation/table7_classification_sources.csv | L (lines 870 to 886, lines 52, 770, 865, 867, 869) |

Searched in release/: Chinese characters 0; "general knowledge" 0; "from knowledge" 0; "Claude (in chat)" 0; "Claude Code" 2 (methods/METHODS.md line 293, summary/supervisor_summary_2026-12-02.md line 67; the two paragraphs on the use of AI); "solo" 36 (section 5 of the report below), none of which names one of the project's lists; "sources_2026-12-02_talk" 0; "brazil_creators" 0.

## Old list names and "solo" in results/, release/, README.md, docs/METHODS.md and the summary

Searched (any case): `IMSLP solo piano list`; `solo piano list`; `GiantMIDI candidate list`; `GiantMIDI authors' candidate list`; `candidate list (2022)`; `2026 re-run`; `GiantMIDI-Piano composer list`; `PBSCR 100-composer list`; `100-composer list`; `100_composer_list`; `PBSCR (full metadata)`; `full metadata`; `full_metadata`; `MAPS (MUS subset)`; `MUS subset`; `2022 list`; `giantmidi_piano_composer_list`; `imslp_solo`.

| Where | Files | Occurrences of old names | Which |
|---|---|---|---|
| results/ (csv, md, svg) | 30 | 0 | none |
| README.md | 1 | 0 | none |
| docs/METHODS.md | 1 | 0 | none |
| docs/supervisor_summary_2026-12-02.md | 1 | 0 | none |
| release/ outside validation/ | 24 | 0 | none |
| release/validation/ | 15 | 313 | README.md: GiantMIDI candidate list 4, 2026 re-run 4, GiantMIDI-Piano composer list 4; manual_checked_vs_mb_review.csv: GiantMIDI-Piano composer list 31; manual_checked_vs_mb_review_r3.csv: GiantMIDI-Piano composer list 30; table7_classification_sources.csv: GiantMIDI-Piano composer list 194, GiantMIDI candidate list 2, 2026 re-run 2; unmatched_audit_judgments.csv: GiantMIDI candidate list 21, 2026 re-run 21 |

The names in release/validation/ are in the English copies of judgement tables, which keep the list names of the tables they translate, and in their README, which explains them (decision of v14). Since v18 the README opens with the generated section "Names used in these files", whose table names them again (out/checks/validation_names_2026-12-03_v18.md). The general words "composer list(s)" and "re-run" in README.md (lines 48, 153, 173 to 177, 185), docs/METHODS.md (lines 20, 31, 40) and the table of old file aliases in README.md (lines 223 and 225) are not names of the lists as used now.

"solo" (the file name imslp_piano_solo.csv and its variants not counted), outside release/ (release/: section 5 below):

| File | Line | Text around it |
|---|---|---|
| README.md | 48 | date list before the YouTube search and the piano-solo check / 2026-09-15 / |
| README.md | 185 | date list before the YouTube search and the piano-solo check, not the GiantMIDI- |
| docs/METHODS.md | 40 | ade before the GiantMIDI YouTube search and piano-solo filtering, so it is not t |
| docs/METHODS.md | 237 | rs) give A; evidence that the original is not for solo piano (opera, song, balle |

## Tables and figures against frozen set v24

| Table | Result |
|---|---|
| table1_coverage.csv | byte-identical |
| table2_nationality.csv | byte-identical |
| table3_matching_by_works.csv | byte-identical |
| table4_brazilian_composers.csv | byte-identical |
| table5_birth_years.csv | byte-identical |
| table6_pbscr_selection.csv | byte-identical |
| table7_giantmidi_errors.csv | changed (L): - count,error,,,,,16,130,12.31,; - count,emigration or birthplace,,,,,74,130,56.92, / + count,error,,,,,17,130,13.08,; + count,error,low,,,,1,130,0.77,; + count,emigration or birthplace,,,,,73,130,56.15,; + error row,error,low,Martín Lazare,French,Belgium,,,,Born and died in Brussels. S |
| table8_regions.csv | byte-identical |
| table9_pbscr100.csv | byte-identical |
| table10_representation.csv | byte-identical |
| table11_error_checks.csv | byte-identical |
| table12_wikidata_birthyear.csv | byte-identical |
| table13_era_region.csv | byte-identical |
| table14_era_adjusted.csv | byte-identical |
| table15_europe_share_by_source.csv | byte-identical |
| table16_outside_europe_by_source.csv | byte-identical |
| table17_romantic_by_source.csv | byte-identical |
| table18_period_share.csv | byte-identical |

| Figure file in results/figures/ | File | Redrawn in this round |
|---|---|---|
| README.md | changed |  |
| fig1_coverage.png | byte-identical to v24 | byte-identical |
| fig1_coverage.svg | byte-identical to v24 | identical without internal ids and date |
| fig2_regions_by_corpus.png | byte-identical to v24 | byte-identical |
| fig2_regions_by_corpus.svg | byte-identical to v24 | identical without internal ids and date |
| fig3_regions_by_source.png | byte-identical to v24 | byte-identical |
| fig3_regions_by_source.svg | byte-identical to v24 | identical without internal ids and date |
| fig4_countries_by_corpus.png | byte-identical to v24 | byte-identical |
| fig4_countries_by_corpus.svg | byte-identical to v24 | identical without internal ids and date |
| fig5_brazil.png | byte-identical to v24 | byte-identical |
| fig5_brazil.svg | byte-identical to v24 | identical without internal ids and date |
| fig6_long_tail.png | byte-identical to v24 | byte-identical |
| fig6_long_tail.svg | byte-identical to v24 | identical without internal ids and date |
| fig7_birth_years.png | byte-identical to v24 | byte-identical |
| fig7_birth_years.svg | byte-identical to v24 | identical without internal ids and date |
| fig8_pbscr_selection.png | byte-identical to v24 | byte-identical |
| fig8_pbscr_selection.svg | byte-identical to v24 | identical without internal ids and date |
| fig9_giantmidi_disagreements.png | changed | byte-identical |
| fig9_giantmidi_disagreements.svg | changed | identical without internal ids and date |
| fig10_representation.png | byte-identical to v24 | byte-identical |
| fig10_representation.svg | byte-identical to v24 | identical without internal ids and date |

The report of make_release.py follows; its section 7 is the check of the current frozen set, its section 8 the check of the numbers in the files for outside readers (new in this round, out/checks/check_outward_numbers.py).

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

## 7. Places that name the current frozen set (all must be frozen_2026-12-04_v25; the script stops otherwise)

| File | Line | Name |
|---|---|---|
| README.md | 75 | frozen_2026-12-04_v25 |
| README.md | 175 | frozen_2026-12-04_v25 |
| README.md | 233 | frozen_2026-12-04_v25 |
| docs/METHODS.md | 5 | frozen_2026-12-04_v25 |
| docs/METHODS.md | 669 | frozen_2026-12-04_v25 |
| docs/supervisor_summary_2026-12-02.md | 3 | frozen_2026-12-04_v25 |
| release/README.md | 83 | frozen_2026-12-04_v25 |

## 8. Numbers in the files for outside readers against the current tables (out/checks/check_outward_numbers.py; the script stops otherwise)

| File | Line | What | Text | Current value | Result |
|---|---|---|---|---|---|
| README.md | 18 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| README.md | 146 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| README.md | 146 | classes | error 17 (high confidence 13, medium 3, low 1), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| README.md | 146 | confidence of errors | high confidence 13, medium 3, low 1 | 13, 3, 1 | agree |
| README.md | 89 | support of the errors | 7 are supported and 10 partly supported | 7, 10 | agree |
| README.md | 18 | number of errors | 17 were classified as errors | 17 | agree |
| README.md | 89 | number of errors | 17 nationality errors | 17 | agree |
| README.md | 89 | number of errors | 8 of the 17 have a category | 17 | agree |
| README.md | 18 | number of errors | 17 were classified as errors | 17 | agree |
| README.md | 16 | MAESTRO composers | of the 43 MAESTRO composers | 43 | agree |
| README.md | 35 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| README.md | 81 | MAESTRO composers | MAESTRO 43 composers | 43 | agree |
| README.md | 35 | MAESTRO composers | MAESTRO has 2 of 43 composers | 43 | agree |
| results/README.md | 16 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| results/README.md | 75 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| results/README.md | 75 | classes, supported only | supported rows only, the classes are error 7, emigration or birthplace 55, historical territory 13, possibly a different person 1, uncertain 6 | 7, 55, 13, 1, 6 | agree |
| results/README.md | 75 | classes, supported or partly | supported and partly supported rows, 17, 73, 31, 2 and 7 | 17, 73, 31, 2, 7 | agree |
| results/README.md | 73 | number of errors | 17 composers classified as error | 17 | agree |
| results/README.md | 111 | number of errors | 17 classified as errors | 17 | agree |
| results/README.md | 111 | number of errors | all 17 are errors | 17 | agree |
| results/README.md | 75 | number of errors | 8 of the 17 have a category | 17 | agree |
| results/README.md | 111 | cannot be judged | "possibly a different person" (2) and "uncertain" (7) cannot be judged | 2, 7 | agree |
| results/README.md | 149 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| results/README.md | 26 | MAESTRO composers | MAESTRO has 43 composers | 43 | agree |
| results/README.md | 111 | comparable | the 1,459 composers comparable with | 1,459 | agree |
| results/figures/README.md | 15 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 330 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 381 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 424 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 424 | classes, supported only | supported rows only, the classes are error 7, emigration or birthplace 55, historical territory 13, possibly a different person 1, uncertain 6 | 7, 55, 13, 1, 6 | agree |
| docs/METHODS.md | 330 | classes | error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 424 | classes | error 17 (13 high, 3 medium and 1 low confidence), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 424 | classes, supported or partly | supported and partly supported rows, 17, 73, 31, 2 and 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 424 | confidence of errors | (13 high, 3 medium and 1 low confidence) | 13, 3, 1 | agree |
| docs/METHODS.md | 330 | support of the errors | errors, 7 supported and 10 partly supported | 7, 10 | agree |
| docs/METHODS.md | 424 | support of the errors | errors, 7 are supported and 10 partly supported | 7, 10 | agree |
| docs/METHODS.md | 652 | number of errors | 17 nationality errors | 17 | agree |
| docs/METHODS.md | 330 | number of errors | of the 17 errors | 17 | agree |
| docs/METHODS.md | 381 | number of errors | for each: 17 errors | 17 | agree |
| docs/METHODS.md | 424 | number of errors | all 17 errors | 17 | agree |
| docs/METHODS.md | 424 | number of errors | Of the 17 errors | 17 | agree |
| docs/METHODS.md | 424 | number of errors | 8 of the 17 have a category | 17 | agree |
| docs/METHODS.md | 381 | emigration, birthplace or historical | 104 emigration, birthplace or historical territory | 104 | agree |
| docs/METHODS.md | 381 | cannot be judged | and 9 that cannot be judged ("possibly a different person" 2, "uncertain" 7) | 9, 2, 7 | agree |
| docs/METHODS.md | 694 | rows without a source | and none lacks a source for a key fact | 0 | agree |
| docs/METHODS.md | 443 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| docs/METHODS.md | 178 | MAESTRO composers | MAESTRO has 43 composers | 43 | agree |
| docs/METHODS.md | 460 | MAESTRO composers | MAESTRO 43 of 43 | 43, 43 | agree |
| docs/METHODS.md | 244 | MAESTRO composers | number of MAESTRO composers (43) | 43 | agree |
| docs/METHODS.md | 497 | Ukrainian people | Ukrainian people in table 6 is 3.13 | 3.13 | agree |
| docs/METHODS.md | 381 | comparable | Of the 1,459 composers with a comparable | 1,459 | agree |
| validation/en/README.md | 149 | support of the 130 rows | 82 rows are supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| validation/en/README.md | 149 | support of the errors | errors, 7 are supported and 10 partly supported | 7, 10 | agree |
| validation/en/README.md | 149 | number of errors | of the 17 errors | 17 | agree |
| docs/supervisor_summary_2026-12-02.md | 54 | support of the 130 rows | 82 are supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/supervisor_summary_2026-12-02.md | 57 | support of the errors | 7 supported and 10 partly supported | 7, 10 | agree |
| docs/supervisor_summary_2026-12-02.md | 57 | number of errors | 17 GiantMIDI-side nationality errors | 17 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | MAESTRO composers | all 43 of MAESTRO | 43 | agree |
| docs/supervisor_summary_2026-12-02.md | 47 | MAESTRO composers | MAESTRO: 2 of 43 composers | 43 | agree |
