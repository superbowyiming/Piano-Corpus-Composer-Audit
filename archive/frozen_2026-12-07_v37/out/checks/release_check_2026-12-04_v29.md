# Check of release/ in round v29 (2026-12-04)

Purpose A. `make_release.py --frozen-set frozen_2026-12-04_v29` was run after all changes of this round. 39 files. Against commit b0c84d3: 5 files differ, 34 are identical (all 18 tables among them). sources/sources_index.csv has 795 rows from 18 manifests, unchanged, without external/sources_2026-12-02_talk/, external/sources_2026-12-03_brazil_creators/, external/sources_2026-12-03_brazil_creators_v21/ and external/sources_2026-12-03_manual/ (which does not exist yet).

| File that differs | Caused by |
|---|---|
| MANIFEST.csv | SHA-256 of the four files below |
| methods/METHODS.md | A (section 9.3: the numbers written in the documents), frozen set name (2 places) |
| README.md | A (section Where the numbers come from: the number trace, the counts of check_outward_numbers.py and of the summary check), B (class and confidence of Martín Lazare; the numbers traced and checked in the list of changes), frozen set name |
| results/README.md | A (one sentence: the numbers of this README traced) |
| summary/supervisor_summary_2026-12-02.md | frozen set name |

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

The names in release/validation/ are in the English copies of judgement tables, which keep the list names of the tables they translate, and in their README, which explains them (decision of v14). Since v18 the README opens with the generated section "Names used in these files", whose table names them again (out/checks/validation_names_2026-12-03_v18.md). The general words "composer list(s)" and "re-run" in README.md (lines 48, 154, 174 to 178, 186), docs/METHODS.md (lines 20, 31, 40) and the table of old file aliases in README.md (lines 224 and 226) are not names of the lists as used now.

"solo" (the file name imslp_piano_solo.csv and its variants not counted), outside release/ (release/: section 5 below):

| File | Line | Text around it |
|---|---|---|
| README.md | 48 | date list before the YouTube search and the piano-solo check / 2026-09-15 / |
| README.md | 186 | date list before the YouTube search and the piano-solo check, not the GiantMIDI- |
| docs/METHODS.md | 40 | ade before the GiantMIDI YouTube search and piano-solo filtering, so it is not t |
| docs/METHODS.md | 237 | rs) give A; evidence that the original is not for solo piano (opera, song, balle |

## Tables and figures against frozen set v28

| Table | Result |
|---|---|
| table1_coverage.csv | byte-identical |
| table2_nationality.csv | byte-identical |
| table3_matching_by_works.csv | byte-identical |
| table4_brazilian_composers.csv | byte-identical |
| table5_birth_years.csv | byte-identical |
| table6_pbscr_selection.csv | byte-identical |
| table7_giantmidi_errors.csv | byte-identical |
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

| Figure file in results/figures/ | Against v28 |
|---|---|
| README.md | byte-identical |
| fig1_coverage.png | byte-identical |
| fig1_coverage.svg | byte-identical |
| fig2_regions_by_corpus.png | byte-identical |
| fig2_regions_by_corpus.svg | byte-identical |
| fig3_regions_by_source.png | byte-identical |
| fig3_regions_by_source.svg | byte-identical |
| fig4_countries_by_corpus.png | byte-identical |
| fig4_countries_by_corpus.svg | byte-identical |
| fig5_brazil.png | byte-identical |
| fig5_brazil.svg | byte-identical |
| fig6_long_tail.png | byte-identical |
| fig6_long_tail.svg | byte-identical |
| fig7_birth_years.png | byte-identical |
| fig7_birth_years.svg | byte-identical |
| fig8_pbscr_selection.png | byte-identical |
| fig8_pbscr_selection.svg | byte-identical |
| fig9_giantmidi_disagreements.png | byte-identical |
| fig9_giantmidi_disagreements.svg | byte-identical |
| fig10_representation.png | byte-identical |
| fig10_representation.svg | byte-identical |

The figures were drawn again from the current tables by `out/checks/check_figures.py` (report `out/checks/figures_check_2026-12-04_v29.md`: 0 problems, 725 cells, 56 computed values; every element of the ten figures the same as drawn now and as in v28, PNG identical).

The report of make_release.py follows; its section 7 is the check of the current frozen set, its section 8 the check of the numbers in the files for outside readers (out/checks/check_outward_numbers.py).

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

## 7. Places that name the current frozen set (all must be frozen_2026-12-04_v29; the script stops otherwise)

| File | Line | Name |
|---|---|---|
| README.md | 75 | frozen_2026-12-04_v29 |
| README.md | 176 | frozen_2026-12-04_v29 |
| README.md | 234 | frozen_2026-12-04_v29 |
| docs/METHODS.md | 5 | frozen_2026-12-04_v29 |
| docs/METHODS.md | 676 | frozen_2026-12-04_v29 |
| docs/supervisor_summary_2026-12-02.md | 3 | frozen_2026-12-04_v29 |
| release/README.md | 83 | frozen_2026-12-04_v29 |

## 8. Numbers in the files for outside readers against the current tables (out/checks/check_outward_numbers.py; the script stops otherwise)

| File | Line | What | Text | Current value | Result |
|---|---|---|---|---|---|
| README.md | 18 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| README.md | 147 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| README.md | 147 | classes | error 17 (high confidence 14, medium 3, low 0), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| README.md | 147 | confidence of errors | high confidence 14, medium 3, low 0 | 14, 3, 0 | agree |
| README.md | 90 | support of the errors | 7 are supported and 10 partly supported | 7, 10 | agree |
| README.md | 18 | number of errors | 17 were classified as errors | 17 | agree |
| README.md | 90 | number of errors | 17 nationality errors | 17 | agree |
| README.md | 90 | number of errors | 8 of the 17 have a category | 17 | agree |
| README.md | 18 | number of errors | 17 were classified as errors | 17 | agree |
| README.md | 16 | MAESTRO composers | of the 43 MAESTRO composers | 43 | agree |
| README.md | 35 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| README.md | 81 | MAESTRO composers | MAESTRO 43 composers | 43 | agree |
| README.md | 35 | MAESTRO composers | MAESTRO has 2 of 43 composers | 43 | agree |
| results/README.md | 18 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| results/README.md | 77 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| results/README.md | 77 | classes, supported only | supported rows only, the classes are error 7, emigration or birthplace 55, historical territory 13, possibly a different person 1, uncertain 6 | 7, 55, 13, 1, 6 | agree |
| results/README.md | 77 | classes, supported or partly | supported and partly supported rows, 17, 73, 31, 2 and 7 | 17, 73, 31, 2, 7 | agree |
| results/README.md | 75 | number of errors | 17 composers classified as error | 17 | agree |
| results/README.md | 113 | number of errors | 17 classified as errors | 17 | agree |
| results/README.md | 113 | number of errors | all 17 are errors | 17 | agree |
| results/README.md | 77 | number of errors | 8 of the 17 have a category | 17 | agree |
| results/README.md | 113 | cannot be judged | "possibly a different person" (2) and "uncertain" (7) cannot be judged | 2, 7 | agree |
| results/README.md | 151 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| results/README.md | 28 | MAESTRO composers | MAESTRO has 43 composers | 43 | agree |
| results/README.md | 13 | matched composers | 1,752 of 3,726 keys usable | 1,752, 3,726 | agree |
| results/README.md | 113 | comparable | the 1,459 composers comparable with | 1,459 | agree |
| results/figures/README.md | 15 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 334 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 385 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 428 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/METHODS.md | 428 | classes, supported only | supported rows only, the classes are error 7, emigration or birthplace 55, historical territory 13, possibly a different person 1, uncertain 6 | 7, 55, 13, 1, 6 | agree |
| docs/METHODS.md | 334 | classes | error 17, emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 428 | classes | error 17 (14 high, 3 medium and 0 low confidence), emigration or birthplace 73, historical territory 31, possibly a different person 2, uncertain 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 428 | classes, supported or partly | supported and partly supported rows, 17, 73, 31, 2 and 7 | 17, 73, 31, 2, 7 | agree |
| docs/METHODS.md | 428 | confidence of errors | (14 high, 3 medium and 0 low confidence) | 14, 3, 0 | agree |
| docs/METHODS.md | 334 | support of the errors | errors, 7 supported and 10 partly supported | 7, 10 | agree |
| docs/METHODS.md | 428 | support of the errors | errors, 7 are supported and 10 partly supported | 7, 10 | agree |
| docs/METHODS.md | 658 | number of errors | 17 nationality errors | 17 | agree |
| docs/METHODS.md | 334 | number of errors | of the 17 errors | 17 | agree |
| docs/METHODS.md | 385 | number of errors | for each: 17 errors | 17 | agree |
| docs/METHODS.md | 428 | number of errors | all 17 errors | 17 | agree |
| docs/METHODS.md | 428 | number of errors | Of the 17 errors | 17 | agree |
| docs/METHODS.md | 428 | number of errors | 8 of the 17 have a category | 17 | agree |
| docs/METHODS.md | 385 | emigration, birthplace or historical | 104 emigration, birthplace or historical territory | 104 | agree |
| docs/METHODS.md | 385 | cannot be judged | and 9 that cannot be judged ("possibly a different person" 2, "uncertain" 7) | 9, 2, 7 | agree |
| docs/METHODS.md | 701 | rows without a source | and none lacks a source for a key fact | 0 | agree |
| docs/METHODS.md | 449 | MAESTRO composers | all 43 MAESTRO composers | 43 | agree |
| docs/METHODS.md | 178 | MAESTRO composers | MAESTRO has 43 composers | 43 | agree |
| docs/METHODS.md | 466 | MAESTRO composers | MAESTRO 43 of 43 | 43, 43 | agree |
| docs/METHODS.md | 244 | MAESTRO composers | number of MAESTRO composers (43) | 43 | agree |
| docs/METHODS.md | 462 | disagreements of the merged nationality | 96 of the 2,794 composers with both disagree in the IMSLP piano list (3.44%), 247 of 7,273 (3.40%) in the GiantMIDI-Piano candidate list (2026), 34 of | 96, 2,794, 3.44, 247, 7,273, 3.40, 34, 1,537, 2.21, 39, 1,631, 2.39 | agree |
| docs/METHODS.md | 462 | disagreements of the merged nationality | the numbers are larger (288, 889, 154 and 164) | 288, 889, 154, 164 | agree |
| docs/METHODS.md | 694 | disagreements of the merged nationality | 2.2 to 3.4% of persons disagree after the 9 kept regions are merged into their countries (96 of 2,794 in the IMSLP piano list, 247 of 7,273 in the Gia | 2.2, 3.4, 96, 2,794, 247, 7,273, 34, 1,537 | agree |
| docs/METHODS.md | 693 | matched composers | Only 29.25% of IMSLP composers and 29.62% of the GiantMIDI-Piano candidate list | 29.25, 29.62 | agree |
| docs/METHODS.md | 220 | matched composers | / IMSLP piano list / 3,067 / 2,271 / 7 / 544 / 31 / 22 / 163 / 27 / 0 / 2 / | 3,067 | agree |
| docs/METHODS.md | 221 | matched composers | / GiantMIDI-Piano candidate list (2026) / 8,113 / 5,904 / 19 / 1,733 / 84 / 47 / 275 / 39 / 12 / 0 / | 8,113 | agree |
| docs/METHODS.md | 197 | matched composers | 1,752 of 3,726 keys are usable | 1,752, 3,726 | agree |
| docs/METHODS.md | 366 | matched composers | of 3,067 usable IMSLP matches | 3,067 | agree |
| docs/METHODS.md | 529 | birth years by region | an MB birth year exists for 41.23% of the European composers but only 11.01% of those from Latin America and the Caribbean; a Wikidata birth year for  | 41.23, 11.01, 58.07, 9.36, 99.81, 100.00 | agree |
| docs/METHODS.md | 503 | Ukrainian people | Ukrainian people in table 6 is 3.13 | 3.13 | agree |
| docs/METHODS.md | 385 | comparable | Of the 1,459 composers with a comparable | 1,459 | agree |
| validation/en/README.md | 159 | support of the 130 rows | 82 rows supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| validation/en/README.md | 159 | support of the errors | errors, 7 are supported and 10 partly supported | 7, 10 | agree |
| validation/en/README.md | 159 | number of errors | of the 17 errors | 17 | agree |
| docs/supervisor_summary_2026-12-02.md | 54 | support of the 130 rows | 82 are supported, 48 partly supported, none unsourced and none contradicted | 82, 48, 0, 0 | agree |
| docs/supervisor_summary_2026-12-02.md | 57 | support of the errors | 7 supported and 10 partly supported | 7, 10 | agree |
| docs/supervisor_summary_2026-12-02.md | 57 | number of errors | 17 GiantMIDI-side nationality errors | 17 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | MAESTRO composers | all 43 of MAESTRO | 43 | agree |
| docs/supervisor_summary_2026-12-02.md | 47 | MAESTRO composers | MAESTRO: 2 of 43 composers | 43 | agree |
| README.md | 15 | traced number (v28) | o composer table (the list of 2,786 | 2786 | agree |
| README.md | 24 | traced number (v28) | P piano list, the reference / 2,831 | 2831 | agree |
| README.md | 24 | traced number (v28) | list, the reference / 2,831 / 8,292 | 8292 | agree |
| README.md | 24 | traced number (v28) | e reference / 2,831 / 8,292 / 78.21 | 78.21 | agree |
| README.md | 24 | traced number (v28) | nce / 2,831 / 8,292 / 78.21 / 66.00 | 66.00 | agree |
| README.md | 25 | traced number (v28) | ntMIDI-Piano composer table / 1,557 | 1557 | agree |
| README.md | 25 | traced number (v28) | iano composer table / 1,557 / 2,488 | 2488 | agree |
| README.md | 25 | traced number (v28) | poser table / 1,557 / 2,488 / 83.56 | 83.56 | agree |
| README.md | 25 | traced number (v28) | ble / 1,557 / 2,488 / 83.56 / 79.12 | 79.12 | agree |
| README.md | 25 | traced number (v28) |  composer table / 1,557 / 2,488 / 83.56 / 79.12 / 0.76 | 0.76 | agree |
| README.md | 25 | traced number (v28) | ,488 / 83.56 / 79.12 / 0.76 / 0.61 | 0.61 | agree |
| README.md | 25 | traced number (v28) | e / 1,557 / 2,488 / 83.56 / 79.12 / 0.76 / 0.61 / 0.87 | 0.87 | agree |
| README.md | 25 | traced number (v28) | IDI-Piano composer table / 1,557 / 2,488 / 83.56 / 79.12 / 0.76 / 0.61 / 0.87 / 0.69 | 0.69 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 / 93 | 93 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 | 100 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 / 93 / 100 / 97.85 | 97.85 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 / 93 / 100 / 97.85 / 96.25 / 0.10 | 0.10 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 / 93 / 100 / 97.85 / 96.25 / 0.10 / 0.11 | 0.11 | agree |
| README.md | 26 | traced number (v28) | CR 100 / 93 / 100 / 97.85 / 96.25 / 0.10 / 0.11 / 0.16 | 0.16 | agree |
| README.md | 26 | traced number (v28) | / PBSCR 100 / 93 / 100 / 97.85 / 96.25 / 0.10 / 0.11 / 0.16 / 0.17 | 0.17 | agree |
| README.md | 27 | traced number (v28) | / MAESTRO / 43 / 43 / 95.35 | 95.35 | agree |
| README.md | 27 | traced number (v28) | / MAESTRO / 43 / 43 / 95.35 / 94.19 | 94.19 | agree |
| README.md | 27 | traced number (v28) | O / 43 / 43 / 95.35 / 94.19 / 0.11 | 0.11 | agree |
| README.md | 27 | traced number (v28) | / MAESTRO / 43 / 43 / 95.35 / 94.19 / 0.11 / 0.14 | 0.14 | agree |
| README.md | 27 | traced number (v28) | MAESTRO / 43 / 43 / 95.35 / 94.19 / 0.11 / 0.14 / 0.18 | 0.18 | agree |
| README.md | 27 | traced number (v28) | / MAESTRO / 43 / 43 / 95.35 / 94.19 / 0.11 / 0.14 / 0.18 / 0.24 | 0.24 | agree |
| README.md | 28 | traced number (v28) | / SMD / 11 / 11 / 100.00 | 100.00 | agree |
| README.md | 28 | traced number (v28) | / SMD / 11 / 11 / 100.00 / 95.45 | 95.45 | agree |
| README.md | 29 | traced number (v28) | / MAPS MUS / 21 / 23 / 100.00 | 100.00 | agree |
| README.md | 29 | traced number (v28) | MAPS MUS / 21 / 23 / 100.00 / 100.00 | 100.00 | agree |
| README.md | 31 | traced number (v28) | uted is below 1: for MAESTRO, 0.11 | 0.11 | agree |
| README.md | 31 | traced number (v28) | below 1: for MAESTRO, 0.11 to 0.14 | 0.14 | agree |
| README.md | 31 | traced number (v28) | TRO, 0.11 to 0.14 overall and 0.18 | 0.18 | agree |
| README.md | 31 | traced number (v28) |  1: for MAESTRO, 0.11 to 0.14 overall and 0.18 to 0.24 | 0.24 | agree |
| README.md | 31 | traced number (v28) |  era-adjusted; for PBSCR 100, 0.10 | 0.10 | agree |
| README.md | 31 | traced number (v28) | usted; for PBSCR 100, 0.10 to 0.11 | 0.11 | agree |
| README.md | 31 | traced number (v28) | r PBSCR 100, 0.10 to 0.11 and 0.16 | 0.16 | agree |
| README.md | 31 | traced number (v28) | 100, 0.10 to 0.11 and 0.16 to 0.17 | 0.17 | agree |
| README.md | 31 | traced number (v28) | 0.17; and for the GiantMIDI-Piano composer table, 0.61 | 0.61 | agree |
| README.md | 31 | traced number (v28) | Piano composer table, 0.61 to 0.76 | 0.76 | agree |
| README.md | 31 | traced number (v28) | poser table, 0.61 to 0.76 and 0.69 | 0.69 | agree |
| README.md | 31 | traced number (v28) | ble, 0.61 to 0.76 and 0.69 to 0.87 | 0.87 | agree |
| README.md | 31 | traced number (v28) | P's Romantic period category, 14.76% | 14.76 | agree |
| README.md | 31 | traced number (v28) | gory, 14.76% (MusicBrainz) to 23.64% | 23.64 | agree |
| README.md | 33 | traced number (v28) | no period category: they have 42 | 42 | agree |
| README.md | 35 | traced number (v28) | different proportions: of the 8,329 | 8329 | agree |
| README.md | 35 | traced number (v28) | st with a merged nationality, 2,831 | 2831 | agree |
| README.md | 35 | traced number (v28) | a MusicBrainz nationality and 5,498 | 5498 | agree |
| README.md | 35 | traced number (v28) | merged outside-Europe ratios (0.07 | 0.07 | agree |
| README.md | 35 | traced number (v28) | -Europe ratios (0.07 overall, 0.12 | 0.12 | agree |
| README.md | 35 | traced number (v28) | han with either source alone (0.11 | 0.11 | agree |
| README.md | 35 | traced number (v28) | either source alone (0.11 and 0.18 | 0.18 | agree |
| README.md | 35 | traced number (v28) | her source alone (0.11 and 0.18 with MusicBrainz, 0.14 | 0.14 | agree |
| README.md | 35 | traced number (v28) | e alone (0.11 and 0.18 with MusicBrainz, 0.14 and 0.24 | 0.24 | agree |
| README.md | 35 | traced number (v28) | rged nationality, MAESTRO has 2 | 2 | agree |
| README.md | 50 | traced number (v28) | n 4.3): 'The nationalities of 2,786 | 2786 | agree |
| README.md | 52 | traced number (v28) | y synchronized MIDI files for 50 | 50 | agree |
| README.md | 52 | traced number (v28) | 2.zip, published 2024-09-12), by its name and its 50 | 50 | agree |
| README.md | 78 | traced number (v28) | e manual review (117 rejects, 2 | 2 | agree |
| README.md | 100 | traced number (v28) | / Denominator / 10,485 | 10485 | agree |
| README.md | 100 | traced number (v28) | / Denominator / 10,485 / 27,386 | 27386 | agree |
| README.md | 100 | traced number (v28) | nominator / 10,485 / 27,386 / 2,783 | 2783 | agree |
| README.md | 101 | traced number (v28) | / Matched to MB (usable) / 3,067 | 3067 | agree |
| README.md | 101 | traced number (v28) | tched to MB (usable) / 3,067 (29.25% | 29.25 | agree |
| README.md | 101 | traced number (v28) | B (usable) / 3,067 (29.25%) / 8,113 | 8113 | agree |
| README.md | 101 | traced number (v28) | le) / 3,067 (29.25%) / 8,113 (29.62% | 29.62 | agree |
| README.md | 101 | traced number (v28) | o MB (usable) / 3,067 (29.25%) / 8,113 (29.62%) / 1,625 | 1625 | agree |
| README.md | 101 | traced number (v28) | sable) / 3,067 (29.25%) / 8,113 (29.62%) / 1,625 (58.39% | 58.39 | agree |
| README.md | 101 | traced number (v28) | / Matched to MB (usable) / 3,067 (29.25%) / 8,113 (29.62%) / 1,625 (58.39%) / 43 | 43 | agree |
| README.md | 101 | traced number (v28) | Matched to MB (usable) / 3,067 (29.25%) / 8,113 (29.62%) / 1,625 (58.39%) / 43 (100.00% | 100.00 | agree |
| README.md | 102 | traced number (v28) | / MusicBrainz nationality / 2,831 | 2831 | agree |
| README.md | 102 | traced number (v28) | icBrainz nationality / 2,831 (27.00% | 27.00 | agree |
| README.md | 102 | traced number (v28) | / MusicBrainz nationality / 2,831 (27.00%) / 7,455 | 7455 | agree |
| README.md | 102 | traced number (v28) | MusicBrainz nationality / 2,831 (27.00%) / 7,455 (27.22% | 27.22 | agree |
| README.md | 102 | traced number (v28) | z nationality / 2,831 (27.00%) / 7,455 (27.22%) / 1,557 | 1557 | agree |
| README.md | 102 | traced number (v28) | / MusicBrainz nationality / 2,831 (27.00%) / 7,455 (27.22%) / 1,557 (55.95% | 55.95 | agree |
| README.md | 104 | traced number (v28) |  IMSLP nationality category / 8,300 | 8300 | agree |
| README.md | 104 | traced number (v28) | y category / 8,300 (79.16%) / 21,554 | 21554 | agree |
| README.md | 104 | traced number (v28) | ity category / 8,300 (79.16%) / 21,554 (78.70%) / 2,489 | 2489 | agree |
| README.md | 104 | traced number (v28) | MSLP nationality category / 8,300 (79.16%) / 21,554 (78.70%) / 2,489 (89.44%) / 43 | 43 | agree |
| README.md | 104 | traced number (v28) |  nationality category / 8,300 (79.16%) / 21,554 (78.70%) / 2,489 (89.44%) / 43 (100.00% | 100.00 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 | 8329 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 (79.44% | 79.44 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 (79.44%) / 21,717 | 21717 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 (79.44%) / 21,717 (79.30% | 79.30 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 (79.44%) / 21,717 (79.30%) / 2,508 | 2508 | agree |
| README.md | 105 | traced number (v28) | / Merged nationality / 8,329 (79.44%) / 21,717 (79.30%) / 2,508 (90.12% | 90.12 | agree |
| README.md | 109 | traced number (v28) |  a country, and so has fewer: 8,292 | 8292 | agree |
| README.md | 157 | traced number (v28) | ory_map.csv` / Mapping of the 130 | 130 | agree |
| README.md | 185 | traced number (v28) | / `raw/imslp_piano_solo.csv` (54,203 | 54203 | agree |
| README.md | 186 | traced number (v28) |  `raw/full_music_pieces.tsv` (213,556 | 213556 | agree |
| README.md | 186 | traced number (v28) | antMIDI-Piano corpus. At most 200 | 200 | agree |
| README.md | 188 | traced number (v28) | posers_manually_checked.csv` (2,786 | 2786 | agree |
| README.md | 189 | traced number (v28) | O / `raw/maestro-v3.0.0.csv` (1,276 | 1276 | agree |
| README.md | 190 | traced number (v28) | / SMD / `raw/SMD_files.csv` (50 | 50 | agree |
| README.md | 191 | traced number (v28) |  / `raw/maps_mus_pieces.csv` (270 | 270 | agree |
| README.md | 192 | traced number (v28) | raw/PBSCR_all_metadata.json` (3,729 | 3729 | agree |
| README.md | 192 | traced number (v28) | a.json` (3,729 composer keys, 17,785 | 17785 | agree |
| README.md | 192 | traced number (v28) | s' release. The file of PBSCR 100 | 100 | agree |
| docs/METHODS.md | 22 | traced number (v28) |  117 matches were removed and 2 | 2 | agree |
| docs/METHODS.md | 35 | traced number (v28) | h "folk songs,". This removes 7 | 7 | agree |
| docs/METHODS.md | 35 | traced number (v28) | ". This removes 7 IMSLP keys (378 | 378 | agree |
| docs/METHODS.md | 35 | traced number (v28) | Folk Songs, ..." entries) and 41 | 41 | agree |
| docs/METHODS.md | 35 | traced number (v28) | o candidate list (2026) keys (942 | 942 | agree |
| docs/METHODS.md | 39 | traced number (v28) | time) / Composer, Year, URL / 10,485 | 10485 | agree |
| docs/METHODS.md | 39 | traced number (v28) | Composer, Year, URL / 10,485 (10,492 | 10492 | agree |
| docs/METHODS.md | 39 | traced number (v28) |  URL / 10,485 (10,492 before; 53,825 | 53825 | agree |
| docs/METHODS.md | 40 | traced number (v28) | ty kept for comparison only / 27,386 | 27386 | agree |
| docs/METHODS.md | 40 | traced number (v28) | for comparison only / 27,386 (27,427 | 27427 | agree |
| docs/METHODS.md | 40 | traced number (v28) | only / 27,386 (27,427 before; 212,614 | 212614 | agree |
| docs/METHODS.md | 41 | traced number (v28) | ities, births, and deaths for 2,786 | 2786 | agree |
| docs/METHODS.md | 41 | traced number (v28) | on 4.3: 'The nationalities of 2,786 | 2786 | agree |
| docs/METHODS.md | 41 | traced number (v28) | onality kept for comparison / 2,783 | 2783 | agree |
| docs/METHODS.md | 41 | traced number (v28) |  kept for comparison / 2,783 (2,786 | 2786 | agree |
| docs/METHODS.md | 42 | traced number (v28) | l_composer / 43 MB composers (1,276 | 1276 | agree |
| docs/METHODS.md | 42 | traced number (v28) |  43 MB composers (1,276 rows, 60 | 60 | agree |
| docs/METHODS.md | 43 | traced number (v28) | y synchronized MIDI files for 50 | 50 | agree |
| docs/METHODS.md | 43 | traced number (v28) | 12): it has the same name and 50 | 50 | agree |
| docs/METHODS.md | 44 | traced number (v28) | iece_code (composer prefix) / 24 | 24 | agree |
| docs/METHODS.md | 44 | traced number (v28) | ser prefix) / 24 (158 pieces, 270 | 270 | agree |
| docs/METHODS.md | 45 | traced number (v28) | file dated 2024-09-13 / top-level composer keys / 3,726 | 3726 | agree |
| docs/METHODS.md | 45 | traced number (v28) | -level composer keys / 3,726 (3,729 | 3729 | agree |
| docs/METHODS.md | 46 | traced number (v28) | fbe00f. The authors chose the 100 | 100 | agree |
| docs/METHODS.md | 46 | traced number (v28) | on 3.7). / 2026-11-23 11:16 UTC / composer keys / 100 | 100 | agree |
| docs/METHODS.md | 54 | traced number (v28) | .** No composer has more than 200 | 200 | agree |
| docs/METHODS.md | 54 | traced number (v28) | poser has more than 200 rows; 88 | 88 | agree |
| docs/METHODS.md | 54 | traced number (v28) | ws; 88 composers have exactly 200 | 200 | agree |
| docs/METHODS.md | 54 | traced number (v28) | y cause is that IMSLP's "next 200 | 200 | agree |
| docs/METHODS.md | 54 | traced number (v28) | nality column is "unknown" in 51.1% | 51.1 | agree |
| docs/METHODS.md | 54 | traced number (v28) | in 51.1% of rows and birth in 48.8% | 48.8 | agree |
| docs/METHODS.md | 54 | traced number (v28) | ws, and it is unreliable: all 127 | 127 | agree |
| docs/METHODS.md | 54 | traced number (v28) | ws of Frédéric Chopin and all 200 | 200 | agree |
| docs/METHODS.md | 56 | traced number (v28) |  performance year (2004 to 2018) and is not used. 27 | 27 | agree |
| docs/METHODS.md | 56 | traced number (v28) |  strings of the form "A / B" (54 | 54 | agree |
| docs/METHODS.md | 57 | traced number (v28) |  with the prefixes bk and br (21 | 21 | agree |
| docs/METHODS.md | 57 | traced number (v28) | the prefixes bk and br (21 of 270 | 270 | agree |
| docs/METHODS.md | 174 | traced number (v28) |  piano list 196 keys (rule 1: 166 | 166 | agree |
| docs/METHODS.md | 178 | traced number (v28) |  (`candidate_steps`). For the 27 | 27 | agree |
| docs/METHODS.md | 180 | traced number (v28) | ionality or era. MAPS now has 24 | 24 | agree |
| docs/METHODS.md | 180 | traced number (v28) | a. MAPS now has 24 composers: 22 | 22 | agree |
| docs/METHODS.md | 180 | traced number (v28) | mposers: 22 with an MB entry, 21 | 21 | agree |
| docs/METHODS.md | 180 | traced number (v28) | 21 with an MB nationality and 23 | 23 | agree |
| docs/METHODS.md | 188 | traced number (v28) |  (`first_year`, section 3.4). 12,641 | 12641 | agree |
| docs/METHODS.md | 188 | traced number (v28) | , section 3.4). 12,641 of the 17,785 | 17785 | agree |
| docs/METHODS.md | 188 | traced number (v28) | 17,785 works have a year, and 2,741 | 2741 | agree |
| docs/METHODS.md | 188 | traced number (v28) | have a year, and 2,741 of the 3,726 | 3726 | agree |
| docs/METHODS.md | 193 | traced number (v28) |  candidate list (2026) they must be the same; all 6,538 | 6538 | agree |
| docs/METHODS.md | 195 | traced number (v28) | Result: stage 1 gives 1,714 | 1714 | agree |
| docs/METHODS.md | 195 | traced number (v28) | usable keys; the r3 rules add 48 | 48 | agree |
| docs/METHODS.md | 195 | traced number (v28) |  the r3 rules add 48 (rule 1: 43 | 43 | agree |
| docs/METHODS.md | 195 | traced number (v28) | s add 48 (rule 1: 43, rule 2: 5 | 5 | agree |
| docs/METHODS.md | 195 | traced number (v28) | d 48 (rule 1: 43, rule 2: 5); 1,762 | 1762 | agree |
| docs/METHODS.md | 197 | traced number (v28) | validation/pbscr_review.csv`: 10 | 10 | agree |
| docs/METHODS.md | 197 | traced number (v28) | r_review.csv`: 10 rejects and 1 | 1 | agree |
| docs/METHODS.md | 197 | traced number (v28) | mpared letter for letter. The 37 | 37 | agree |
| docs/METHODS.md | 197 | traced number (v28) | sts on the IMSLP link in MB): 1 | 1 | agree |
| docs/METHODS.md | 197 | traced number (v28) | rthur Henry Adams; rejected), 2 | 2 | agree |
| docs/METHODS.md | 197 | traced number (v28) | 2 cannot be judged (kept) and 34 | 34 | agree |
| docs/METHODS.md | 197 | traced number (v28) | d 34 are correct. None of the 30 | 30 | agree |
| docs/METHODS.md | 197 | traced number (v28) | atched MB entry. After review 1,752 | 1752 | agree |
| docs/METHODS.md | 197 | traced number (v28) |  entry. After review 1,752 of 3,726 | 3726 | agree |
| docs/METHODS.md | 197 | traced number (v28) | try. After review 1,752 of 3,726 keys are usable (47.02% | 47.02 | agree |
| docs/METHODS.md | 197 | traced number (v28) | om a "wrong" judgement of the 37 | 37 | agree |
| docs/METHODS.md | 199 | traced number (v28) | _pbscr_matching_compare.py`): 1,700 | 1700 | agree |
| docs/METHODS.md | 199 | traced number (v28) |  entry, none a different one, 52 | 52 | agree |
| docs/METHODS.md | 199 | traced number (v28) |  only by the own matching and 9 | 9 | agree |
| docs/METHODS.md | 199 | traced number (v28) | e earlier method. None of the 9 | 9 | agree |
| docs/METHODS.md | 199 | traced number (v28) | d pass cannot be passed here (8 | 8 | agree |
| docs/METHODS.md | 199 | traced number (v28) | passed here (8 r3 matches and 1 | 1 | agree |
| docs/METHODS.md | 201 | traced number (v28) | e older IMSLP category names. 137 | 137 | agree |
| docs/METHODS.md | 201 | traced number (v28) |  in neither of the two lists; 7 | 7 | agree |
| docs/METHODS.md | 201 | traced number (v28) | Lopuska against Łopuska), and 1 | 1 | agree |
| docs/METHODS.md | 201 | traced number (v28) | ept. The cost is that at most 9 | 9 | agree |
| docs/METHODS.md | 201 | traced number (v28) | SCR keys miss their IMSLP nationality categories (3,114 | 3114 | agree |
| docs/METHODS.md | 201 | traced number (v28) | ith letter-for-letter lookup, 3,123 | 3123 | agree |
| docs/METHODS.md | 201 | traced number (v28) | rsed name order); none of the 9 | 9 | agree |
| docs/METHODS.md | 220 | traced number (v28) | / IMSLP piano list / 3,067 | 3067 | agree |
| docs/METHODS.md | 220 | traced number (v28) | / IMSLP piano list / 3,067 / 2,271 | 2271 | agree |
| docs/METHODS.md | 220 | traced number (v28) |  piano list / 3,067 / 2,271 / 7 | 7 | agree |
| docs/METHODS.md | 220 | traced number (v28) | no list / 3,067 / 2,271 / 7 / 544 | 544 | agree |
| docs/METHODS.md | 220 | traced number (v28) | t / 3,067 / 2,271 / 7 / 544 / 31 | 31 | agree |
| docs/METHODS.md | 220 | traced number (v28) | IMSLP piano list / 3,067 / 2,271 / 7 / 544 / 31 / 22 | 22 | agree |
| docs/METHODS.md | 220 | traced number (v28) |  piano list / 3,067 / 2,271 / 7 / 544 / 31 / 22 / 163 | 163 | agree |
| docs/METHODS.md | 220 | traced number (v28) |  list / 3,067 / 2,271 / 7 / 544 / 31 / 22 / 163 / 27 | 27 | agree |
| docs/METHODS.md | 220 | traced number (v28) | / IMSLP piano list / 3,067 / 2,271 / 7 / 544 / 31 / 22 / 163 / 27 / 0 | 0 | agree |
| docs/METHODS.md | 220 | traced number (v28) | / IMSLP piano list / 3,067 / 2,271 / 7 / 544 / 31 / 22 / 163 / 27 / 0 / 2 | 2 | agree |
| docs/METHODS.md | 221 | traced number (v28) | / GiantMIDI-Piano candidate list (2026) / 8,113 | 8113 | agree |
| docs/METHODS.md | 221 | traced number (v28) | ndidate list (2026) / 8,113 / 5,904 | 5904 | agree |
| docs/METHODS.md | 221 | traced number (v28) | list (2026) / 8,113 / 5,904 / 19 | 19 | agree |
| docs/METHODS.md | 221 | traced number (v28) | (2026) / 8,113 / 5,904 / 19 / 1,733 | 1733 | agree |
| docs/METHODS.md | 221 | traced number (v28) |  8,113 / 5,904 / 19 / 1,733 / 84 | 84 | agree |
| docs/METHODS.md | 221 | traced number (v28) | e list (2026) / 8,113 / 5,904 / 19 / 1,733 / 84 / 47 | 47 | agree |
| docs/METHODS.md | 221 | traced number (v28) | ,904 / 19 / 1,733 / 84 / 47 / 275 | 275 | agree |
| docs/METHODS.md | 221 | traced number (v28) | MIDI-Piano candidate list (2026) / 8,113 / 5,904 / 19 / 1,733 / 84 / 47 / 275 / 39 | 39 | agree |
| docs/METHODS.md | 221 | traced number (v28) | 8,113 / 5,904 / 19 / 1,733 / 84 / 47 / 275 / 39 / 12 | 12 | agree |
| docs/METHODS.md | 221 | traced number (v28) |  / 5,904 / 19 / 1,733 / 84 / 47 / 275 / 39 / 12 / 0 | 0 | agree |
| docs/METHODS.md | 222 | traced number (v28) | / GiantMIDI-Piano composer table / 1,625 | 1625 | agree |
| docs/METHODS.md | 222 | traced number (v28) | iano composer table / 1,625 / 1,423 | 1423 | agree |
| docs/METHODS.md | 222 | traced number (v28) | poser table / 1,625 / 1,423 / 7 | 7 | agree |
| docs/METHODS.md | 222 | traced number (v28) | r table / 1,625 / 1,423 / 7 / 115 | 115 | agree |
| docs/METHODS.md | 222 | traced number (v28) | e / 1,625 / 1,423 / 7 / 115 / 20 | 20 | agree |
| docs/METHODS.md | 222 | traced number (v28) | o composer table / 1,625 / 1,423 / 7 / 115 / 20 / 6 | 6 | agree |
| docs/METHODS.md | 222 | traced number (v28) | mposer table / 1,625 / 1,423 / 7 / 115 / 20 / 6 / 44 | 44 | agree |
| docs/METHODS.md | 222 | traced number (v28) | r table / 1,625 / 1,423 / 7 / 115 / 20 / 6 / 44 / 7 | 7 | agree |
| docs/METHODS.md | 222 | traced number (v28) | ble / 1,625 / 1,423 / 7 / 115 / 20 / 6 / 44 / 7 / 3 | 3 | agree |
| docs/METHODS.md | 222 | traced number (v28) | iantMIDI-Piano composer table / 1,625 / 1,423 / 7 / 115 / 20 / 6 / 44 / 7 / 3 / 0 | 0 | agree |
| docs/METHODS.md | 223 | traced number (v28) | / PBSCR metadata / 1,752 | 1752 | agree |
| docs/METHODS.md | 223 | traced number (v28) | / PBSCR metadata / 1,752 / 1,610 | 1610 | agree |
| docs/METHODS.md | 223 | traced number (v28) | CR metadata / 1,752 / 1,610 / 4 | 4 | agree |
| docs/METHODS.md | 223 | traced number (v28) | etadata / 1,752 / 1,610 / 4 / 81 | 81 | agree |
| docs/METHODS.md | 223 | traced number (v28) | ta / 1,752 / 1,610 / 4 / 81 / 4 | 4 | agree |
| docs/METHODS.md | 223 | traced number (v28) | / PBSCR metadata / 1,752 / 1,610 / 4 / 81 / 4 / 4 | 4 | agree |
| docs/METHODS.md | 223 | traced number (v28) | PBSCR metadata / 1,752 / 1,610 / 4 / 81 / 4 / 4 / 43 | 43 | agree |
| docs/METHODS.md | 223 | traced number (v28) |  metadata / 1,752 / 1,610 / 4 / 81 / 4 / 4 / 43 / 5 | 5 | agree |
| docs/METHODS.md | 223 | traced number (v28) | adata / 1,752 / 1,610 / 4 / 81 / 4 / 4 / 43 / 5 / 0 | 0 | agree |
| docs/METHODS.md | 223 | traced number (v28) | a / 1,752 / 1,610 / 4 / 81 / 4 / 4 / 43 / 5 / 0 / 1 | 1 | agree |
| docs/METHODS.md | 244 | traced number (v28) |  number of MAESTRO composers (43 | 43 | agree |
| docs/METHODS.md | 254 | traced number (v28) | from the IMSLP piano list and 100 | 100 | agree |
| docs/METHODS.md | 254 | traced number (v28) | ooking each one up (27 of the 34 | 34 | agree |
| docs/METHODS.md | 254 | traced number (v28) | ble source yet; section 4.7): 34 | 34 | agree |
| docs/METHODS.md | 254 | traced number (v28) |  34 had a possible MB person (12 | 12 | agree |
| docs/METHODS.md | 254 | traced number (v28) | possible MB person (12 "yes", 5 | 5 | agree |
| docs/METHODS.md | 254 | traced number (v28) | n (12 "yes", 5 "very likely", 6 | 6 | agree |
| docs/METHODS.md | 254 | traced number (v28) |  "very likely", 6 "possible", 11 | 11 | agree |
| docs/METHODS.md | 260 | traced number (v28) | The table has 119 | 119 | agree |
| docs/METHODS.md | 260 | traced number (v28) | 117 rejects (IMSLP piano list 37 | 37 | agree |
| docs/METHODS.md | 260 | traced number (v28) | The table has 119 rows: 117 rejects (IMSLP piano list 37, GiantMIDI-Piano candidate list (2026) 79 | 79 | agree |
| docs/METHODS.md | 260 | traced number (v28) | I-Piano composer table 1) and 2 | 2 | agree |
| docs/METHODS.md | 264 | traced number (v28) | , section 10) / 5 (3 rejects, 2 | 2 | agree |
| docs/METHODS.md | 269 | traced number (v28) |  reject from the check of the 37 | 37 | agree |
| docs/METHODS.md | 283 | traced number (v28) | r master table, which now has 8,289 | 8289 | agree |
| docs/METHODS.md | 303 | traced number (v28) | lidation/region_map.csv`, all 125 | 125 | agree |
| docs/METHODS.md | 310 | traced number (v28) | **Region map.** Of the 125 | 125 | agree |
| docs/METHODS.md | 310 | traced number (v28) |  `validation/region_map.csv`, 101 | 101 | agree |
| docs/METHODS.md | 310 | traced number (v28) | _map_sources.csv`). The other 24 | 24 | agree |
| docs/METHODS.md | 314 | traced number (v28) |  columns of the review table (66 | 66 | agree |
| docs/METHODS.md | 314 | traced number (v28) | bscr_new_only_judgments.csv` (35 | 35 | agree |
| docs/METHODS.md | 314 | traced number (v28) | ows) cite web addresses only: 109 | 109 | agree |
| docs/METHODS.md | 314 | traced number (v28) | esses only: 109 references to 95 | 95 | agree |
| docs/METHODS.md | 314 | traced number (v28) | slp.org, the same IMSLP wiki. 92 | 92 | agree |
| docs/METHODS.md | 314 | traced number (v28) | ed, all with HTTP status 200; 3 | 3 | agree |
| docs/METHODS.md | 314 | traced number (v28) | not fetched. Every one of the 101 | 101 | agree |
| docs/METHODS.md | 314 | traced number (v28) | ur values): yes, all of them (82 | 82 | agree |
| docs/METHODS.md | 314 | traced number (v28) | : yes, all of them (82 of the 109 | 109 | agree |
| docs/METHODS.md | 314 | traced number (v28) | but not every secondary fact (16 | 16 | agree |
| docs/METHODS.md | 314 | traced number (v28) |  the address was not fetched (11 | 11 | agree |
| docs/METHODS.md | 314 | traced number (v28) |  pages show all the facts for 51 | 51 | agree |
| docs/METHODS.md | 314 | traced number (v28) | w all the facts for 51 of the 66 | 66 | agree |
| docs/METHODS.md | 314 | traced number (v28) |  51 of the 66 review rows and 24 | 24 | agree |
| docs/METHODS.md | 314 | traced number (v28) |  66 review rows and 24 of the 35 | 35 | agree |
| docs/METHODS.md | 314 | traced number (v28) | nd at least the key facts for 58 | 58 | agree |
| docs/METHODS.md | 314 | traced number (v28) | east the key facts for 58 and 35 | 35 | agree |
| docs/METHODS.md | 314 | traced number (v28) | s for 58 and 35 rows. For the 8 | 8 | agree |
| docs/METHODS.md | 350 | traced number (v28) |  IMSLP piano list / all / before review round 4 / 2,433 | 2433 | agree |
| docs/METHODS.md | 350 | traced number (v28) | iano list / all / before review round 4 / 2,433 / 2,365 | 2365 | agree |
| docs/METHODS.md | 350 | traced number (v28) | t / all / before review round 4 / 2,433 / 2,365 / 68 | 68 | agree |
| docs/METHODS.md | 350 | traced number (v28) | / IMSLP piano list / all / before review round 4 / 2,433 / 2,365 / 68 / 7 | 7 | agree |
| docs/METHODS.md | 351 | traced number (v28) | LP piano list / all / final / 2,431 | 2431 | agree |
| docs/METHODS.md | 351 | traced number (v28) |  list / all / final / 2,431 / 2,365 | 2365 | agree |
| docs/METHODS.md | 351 | traced number (v28) |  IMSLP piano list / all / final / 2,431 / 2,365 / 66 | 66 | agree |
| docs/METHODS.md | 351 | traced number (v28) | P piano list / all / final / 2,431 / 2,365 / 66 / 5 | 5 | agree |
| docs/METHODS.md | 352 | traced number (v28) | / IMSLP piano list / not through an IMSLP link / before review round 4 / 266 | 266 | agree |
| docs/METHODS.md | 352 | traced number (v28) | / IMSLP piano list / not through an IMSLP link / before review round 4 / 266 / 252 | 252 | agree |
| docs/METHODS.md | 352 | traced number (v28) | LP piano list / not through an IMSLP link / before review round 4 / 266 / 252 / 14 | 14 | agree |
| docs/METHODS.md | 352 | traced number (v28) | ano list / not through an IMSLP link / before review round 4 / 266 / 252 / 14 / 4 | 4 | agree |
| docs/METHODS.md | 353 | traced number (v28) |  piano list / not through an IMSLP link / final / 265 | 265 | agree |
| docs/METHODS.md | 353 | traced number (v28) |  list / not through an IMSLP link / final / 265 / 252 | 252 | agree |
| docs/METHODS.md | 353 | traced number (v28) | / IMSLP piano list / not through an IMSLP link / final / 265 / 252 / 13 | 13 | agree |
| docs/METHODS.md | 353 | traced number (v28) | / IMSLP piano list / not through an IMSLP link / final / 265 / 252 / 13 / 3 | 3 | agree |
| docs/METHODS.md | 354 | traced number (v28) | idate list (2026) / all / before review round 4 / 5,980 | 5980 | agree |
| docs/METHODS.md | 354 | traced number (v28) | st (2026) / all / before review round 4 / 5,980 / 5,704 | 5704 | agree |
| docs/METHODS.md | 354 | traced number (v28) | ) / all / before review round 4 / 5,980 / 5,704 / 276 | 276 | agree |
| docs/METHODS.md | 354 | traced number (v28) | ano candidate list (2026) / all / before review round 4 / 5,980 / 5,704 / 276 / 32 | 32 | agree |
| docs/METHODS.md | 355 | traced number (v28) | e list (2026) / all / final / 5,974 | 5974 | agree |
| docs/METHODS.md | 355 | traced number (v28) | 2026) / all / final / 5,974 / 5,704 | 5704 | agree |
| docs/METHODS.md | 355 | traced number (v28) | idate list (2026) / all / final / 5,974 / 5,704 / 270 | 270 | agree |
| docs/METHODS.md | 355 | traced number (v28) | list (2026) / all / final / 5,974 / 5,704 / 270 / 26 | 26 | agree |
| docs/METHODS.md | 356 | traced number (v28) | ano candidate list (2026) / not through an IMSLP link / before review round 4 / 653 | 653 | agree |
| docs/METHODS.md | 356 | traced number (v28) | ndidate list (2026) / not through an IMSLP link / before review round 4 / 653 / 611 | 611 | agree |
| docs/METHODS.md | 356 | traced number (v28) | e list (2026) / not through an IMSLP link / before review round 4 / 653 / 611 / 42 | 42 | agree |
| docs/METHODS.md | 356 | traced number (v28) | t (2026) / not through an IMSLP link / before review round 4 / 653 / 611 / 42 / 12 | 12 | agree |
| docs/METHODS.md | 357 | traced number (v28) | list (2026) / not through an IMSLP link / final / 648 | 648 | agree |
| docs/METHODS.md | 357 | traced number (v28) | 2026) / not through an IMSLP link / final / 648 / 611 | 611 | agree |
| docs/METHODS.md | 357 | traced number (v28) | I-Piano candidate list (2026) / not through an IMSLP link / final / 648 / 611 / 37 | 37 | agree |
| docs/METHODS.md | 357 | traced number (v28) | no candidate list (2026) / not through an IMSLP link / final / 648 / 611 / 37 / 7 | 7 | agree |
| docs/METHODS.md | 361 | traced number (v28) | t (IMSLP 5, GiantMIDI-Piano candidate list (2026) 26 | 26 | agree |
| docs/METHODS.md | 366 | traced number (v28) | data IMSLP ID are checked: of 3,067 | 3067 | agree |
| docs/METHODS.md | 376 | traced number (v28) | SLP piano list / 30 / 21 / 0 / 9 / 0.00% (0.00 to 15.46 | 15.46 | agree |
| docs/METHODS.md | 376 | traced number (v28) | ) / IMSLP piano list / 30 / 21 / 0 / 9 / 0.00% (0.00 to 15.46) / 0.00% (0.00 to 11.35 | 11.35 | agree |
| docs/METHODS.md | 377 | traced number (v28) | e checked (sample) / GiantMIDI-Piano candidate list (2026) / 30 / 17 / 3 / 10 / 15.00% | 15.00 | agree |
| docs/METHODS.md | 377 | traced number (v28) | andidate list (2026) / 30 / 17 / 3 / 10 / 15.00% (5.24 | 5.24 | agree |
| docs/METHODS.md | 377 | traced number (v28) |  list (2026) / 30 / 17 / 3 / 10 / 15.00% (5.24 to 36.04 | 36.04 | agree |
| docs/METHODS.md | 377 | traced number (v28) | tMIDI-Piano candidate list (2026) / 30 / 17 / 3 / 10 / 15.00% (5.24 to 36.04) / 10.00% | 10.00 | agree |
| docs/METHODS.md | 377 | traced number (v28) | ano candidate list (2026) / 30 / 17 / 3 / 10 / 15.00% (5.24 to 36.04) / 10.00% (3.46 | 3.46 | agree |
| docs/METHODS.md | 377 | traced number (v28) | idate list (2026) / 30 / 17 / 3 / 10 / 15.00% (5.24 to 36.04) / 10.00% (3.46 to 25.62 | 25.62 | agree |
| docs/METHODS.md | 378 | traced number (v28) | composer table / 27 / 20 / 0 / 7 / 0.00% (0.00 to 16.11 | 16.11 | agree |
| docs/METHODS.md | 378 | traced number (v28) | Piano composer table / 27 / 20 / 0 / 7 / 0.00% (0.00 to 16.11) / 0.00% (0.00 to 12.46 | 12.46 | agree |
| docs/METHODS.md | 379 | traced number (v28) | are in MB after all (sample) / IMSLP piano list / 100 | 100 | agree |
| docs/METHODS.md | 379 | traced number (v28) | iano list / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% | 5.49 | agree |
| docs/METHODS.md | 379 | traced number (v28) | st / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% (2.37 | 2.37 | agree |
| docs/METHODS.md | 379 | traced number (v28) | mple) / IMSLP piano list / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% (2.37 to 12.22 | 12.22 | agree |
| docs/METHODS.md | 379 | traced number (v28) | MSLP piano list / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% (2.37 to 12.22) / 5.00% | 5.00 | agree |
| docs/METHODS.md | 379 | traced number (v28) | ano list / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% (2.37 to 12.22) / 5.00% (2.15 | 2.15 | agree |
| docs/METHODS.md | 379 | traced number (v28) | MSLP piano list / 100 / 86 / 5 / 6 (and 3 "possible") / 5.49% (2.37 to 12.22) / 5.00% (2.15 to 11.18 | 11.18 | agree |
| docs/METHODS.md | 380 | traced number (v28) | ers that are in MB after all (sample) / GiantMIDI-Piano candidate list (2026) / 100 | 100 | agree |
| docs/METHODS.md | 380 | traced number (v28) | t (2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% | 13.04 | agree |
| docs/METHODS.md | 380 | traced number (v28) | DI-Piano candidate list (2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% (7.62 | 7.62 | agree |
| docs/METHODS.md | 380 | traced number (v28) |  candidate list (2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% (7.62 to 21.43 | 21.43 | agree |
| docs/METHODS.md | 380 | traced number (v28) | e list (2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% (7.62 to 21.43) / 12.00% | 12.00 | agree |
| docs/METHODS.md | 380 | traced number (v28) | 2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% (7.62 to 21.43) / 12.00% (7.00 | 7.00 | agree |
| docs/METHODS.md | 380 | traced number (v28) |  list (2026) / 100 / 80 / 12 / 5 (and 3 "possible") / 13.04% (7.62 to 21.43) / 12.00% (7.00 to 19.81 | 19.81 | agree |
| docs/METHODS.md | 381 | traced number (v28) | / PBSCR new matches (all 37 | 37 | agree |
| docs/METHODS.md | 381 | traced number (v28) | R new matches (all 37 checked) / PBSCR metadata / 37 | 37 | agree |
| docs/METHODS.md | 381 | traced number (v28) | cked) / PBSCR metadata / 37 / 34 | 34 | agree |
| docs/METHODS.md | 381 | traced number (v28) |  / PBSCR metadata / 37 / 34 / 1 | 1 | agree |
| docs/METHODS.md | 381 | traced number (v28) | (all 37 checked) / PBSCR metadata / 37 / 34 / 1 / 2 | 2 | agree |
| docs/METHODS.md | 381 | traced number (v28) |  37 checked) / PBSCR metadata / 37 / 34 / 1 / 2 / 2.86% | 2.86 | agree |
| docs/METHODS.md | 381 | traced number (v28) | a / 37 / 34 / 1 / 2 / 2.86% / 2.70% | 2.70 | agree |
| docs/METHODS.md | 384 | traced number (v28) | MB actually has. Seven of the 34 | 34 | agree |
| docs/METHODS.md | 385 | traced number (v28) | e facts in the reasons of the 130 | 130 | agree |
| docs/METHODS.md | 386 | traced number (v28) | BSCR new matches** (3.7): all 37 | 37 | agree |
| docs/METHODS.md | 386 | traced number (v28) |  an accept) is not one of the 37 | 37 | agree |
| docs/METHODS.md | 415 | traced number (v28) |  final composer master table (8,289 | 8289 | agree |
| docs/METHODS.md | 415 | traced number (v28) |  composers since 2026-11-30): 87 | 87 | agree |
| docs/METHODS.md | 415 | traced number (v28) | und by going up to a country (76 | 76 | agree |
| docs/METHODS.md | 415 | traced number (v28) | to a country (76 from cities, 11 | 11 | agree |
| docs/METHODS.md | 415 | traced number (v28) | ities, 11 from subdivisions), 5 | 5 | agree |
| docs/METHODS.md | 415 | traced number (v28) | y because the area is Europe, 242 | 242 | agree |
| docs/METHODS.md | 415 | traced number (v28) |  the 9 kept Subdivisions, and 44 | 44 | agree |
| docs/METHODS.md | 438 | traced number (v28) | ty category: IMSLP piano list 8,300 | 8300 | agree |
| docs/METHODS.md | 438 | traced number (v28) | ry: IMSLP piano list 8,300 of 10,485 | 10485 | agree |
| docs/METHODS.md | 438 | traced number (v28) | ty category: IMSLP piano list 8,300 of 10,485 (79.16%), GiantMIDI-Piano candidate list (2026) 21,554 | 21554 | agree |
| docs/METHODS.md | 438 | traced number (v28) | y: IMSLP piano list 8,300 of 10,485 (79.16%), GiantMIDI-Piano candidate list (2026) 21,554 of 27,386 | 27386 | agree |
| docs/METHODS.md | 438 | traced number (v28) | -Piano candidate list (2026) 21,554 of 27,386 (78.70%), composer table 2,489 of 2,783 | 2783 | agree |
| docs/METHODS.md | 438 | traced number (v28) | _nationality_full.md`), PBSCR 3,114 | 3114 | agree |
| docs/METHODS.md | 438 | traced number (v28) | ity_full.md`), PBSCR 3,114 of 3,726 | 3726 | agree |
| docs/METHODS.md | 439 | traced number (v28) | ategories to MB labels:** the 130 | 130 | agree |
| docs/METHODS.md | 440 | traced number (v28) |   - rule 1 (104 | 104 | agree |
| docs/METHODS.md | 449 | traced number (v28) | different proportions: of the 8,329 | 8329 | agree |
| docs/METHODS.md | 449 | traced number (v28) | st with a merged nationality, 2,831 | 2831 | agree |
| docs/METHODS.md | 449 | traced number (v28) | a MusicBrainz nationality and 5,498 | 5498 | agree |
| docs/METHODS.md | 449 | traced number (v28) | merged outside-Europe ratios (0.07 | 0.07 | agree |
| docs/METHODS.md | 449 | traced number (v28) | -Europe ratios (0.07 overall, 0.12 | 0.12 | agree |
| docs/METHODS.md | 449 | traced number (v28) | han with either source alone (0.11 | 0.11 | agree |
| docs/METHODS.md | 449 | traced number (v28) | either source alone (0.11 and 0.18 | 0.18 | agree |
| docs/METHODS.md | 449 | traced number (v28) | her source alone (0.11 and 0.18 with MusicBrainz, 0.14 | 0.14 | agree |
| docs/METHODS.md | 449 | traced number (v28) | e alone (0.11 and 0.18 with MusicBrainz, 0.14 and 0.24 | 0.24 | agree |
| docs/METHODS.md | 464 | traced number (v28) | n have fractions (for example 872.33 | 872.33 | agree |
| docs/METHODS.md | 466 | traced number (v28) | ter merging: IMSLP piano list 8,329 | 8329 | agree |
| docs/METHODS.md | 466 | traced number (v28) | ng: IMSLP piano list 8,329 of 10,485 | 10485 | agree |
| docs/METHODS.md | 466 | traced number (v28) |  after merging: IMSLP piano list 8,329 of 10,485 (79.44% | 79.44 | agree |
| docs/METHODS.md | 466 | traced number (v28) | ter merging: IMSLP piano list 8,329 of 10,485 (79.44%), GiantMIDI-Piano candidate list (2026) 21,717 | 21717 | agree |
| docs/METHODS.md | 466 | traced number (v28) | g: IMSLP piano list 8,329 of 10,485 (79.44%), GiantMIDI-Piano candidate list (2026) 21,717 of 27,386 | 27386 | agree |
| docs/METHODS.md | 466 | traced number (v28) |  piano list 8,329 of 10,485 (79.44%), GiantMIDI-Piano candidate list (2026) 21,717 of 27,386 (79.30% | 79.30 | agree |
| docs/METHODS.md | 466 | traced number (v28) | Piano composer table 2,508 of 2,783 | 2783 | agree |
| docs/METHODS.md | 466 | traced number (v28) | omposer table 2,508 of 2,783 (90.12% | 90.12 | agree |
| docs/METHODS.md | 466 | traced number (v28) | ,508 of 2,783 (90.12%), PBSCR 3,138 | 3138 | agree |
| docs/METHODS.md | 466 | traced number (v28) | ,783 (90.12%), PBSCR 3,138 of 3,726 | 3726 | agree |
| docs/METHODS.md | 466 | traced number (v28) | le 2,508 of 2,783 (90.12%), PBSCR 3,138 of 3,726 (84.22% | 84.22 | agree |
| docs/METHODS.md | 466 | traced number (v28) |  of 43, SMD 11 of 11 and MAPS 23 | 23 | agree |
| docs/METHODS.md | 466 | traced number (v28) | , SMD 11 of 11 and MAPS 23 of 24 | 24 | agree |
| docs/METHODS.md | 466 | traced number (v28) | lone the IMSLP piano list has 2,831 | 2831 | agree |
| docs/METHODS.md | 466 | traced number (v28) | e IMSLP piano list has 2,831 (27.00% | 27.00 | agree |
| docs/METHODS.md | 470 | traced number (v28) |  (37.58%), against 27.00% and 27.22% | 27.22 | agree |
| docs/METHODS.md | 478 | traced number (v28) | oser table not in that table (16 | 16 | agree |
| docs/METHODS.md | 492 | traced number (v28) |  reference only, because the GiantMIDI-Piano candidate list (2026) is capped at 200 | 200 | agree |
| docs/METHODS.md | 503 | traced number (v28) | `; for example, 3.125 becomes 3.13 | 3.13 | agree |
| docs/METHODS.md | 503 | traced number (v28) | krainian people in table 6 is 3.13 | 3.13 | agree |
| docs/METHODS.md | 507 | traced number (v28) |  `validation/region_map.csv` (125 | 125 | agree |
| docs/METHODS.md | 511 | traced number (v28) | e of six M49 regions: Europe (59 | 59 | agree |
| docs/METHODS.md | 511 | traced number (v28) | ns: Europe (59 labels), Asia (29 | 29 | agree |
| docs/METHODS.md | 511 | traced number (v28) | els), Asia (29), Latin America and the Caribbean (22 | 22 | agree |
| docs/METHODS.md | 511 | traced number (v28) | d the Caribbean (22), Africa (10 | 10 | agree |
| docs/METHODS.md | 517 | traced number (v28) | nal/sources_2026-11-28/`. For 101 | 101 | agree |
| docs/METHODS.md | 517 | traced number (v28) | e M49 table itself; the other 24 | 24 | agree |
| docs/METHODS.md | 523 | traced number (v28) | lity the IMSLP piano list has 78.21% | 78.21 | agree |
| docs/METHODS.md | 523 | traced number (v28) |  piano list has 78.21% of its 2,831 | 2831 | agree |
| docs/METHODS.md | 523 | traced number (v28) | urope; with IMSLP categories, 66.00% | 66.00 | agree |
| docs/METHODS.md | 523 | traced number (v28) | h IMSLP categories, 66.00% of 8,292 | 8292 | agree |
| docs/METHODS.md | 548 | traced number (v28) | r table 13, PBSCR 13, MAESTRO 1 | 1 | agree |
| docs/METHODS.md | 568 | traced number (v28) | es; the largest difference is 854.5 | 854.5 | agree |
| docs/METHODS.md | 568 | traced number (v28) | t difference is 854.5 against 858.9 | 858.9 | agree |
| docs/METHODS.md | 572 | traced number (v28) | - Among Romantic composers, the share from outside Europe is 14.76% | 14.76 | agree |
| docs/METHODS.md | 572 | traced number (v28) | m outside Europe is 14.76% to 23.64% | 23.64 | agree |
| docs/METHODS.md | 573 | traced number (v28) | - Outside-Europe ratio (table 16): for the GiantMIDI-Piano composer table, 0.61 | 0.61 | agree |
| docs/METHODS.md | 573 | traced number (v28) | Piano composer table, 0.61 to 0.76 | 0.76 | agree |
| docs/METHODS.md | 573 | traced number (v28) | ble, 0.61 to 0.76 overall and 0.69 | 0.69 | agree |
| docs/METHODS.md | 573 | traced number (v28) |  composer table, 0.61 to 0.76 overall and 0.69 to 0.87 | 0.87 | agree |
| docs/METHODS.md | 573 | traced number (v28) |  era-adjusted; for PBSCR 100, 0.10 | 0.10 | agree |
| docs/METHODS.md | 573 | traced number (v28) | usted; for PBSCR 100, 0.10 to 0.11 | 0.11 | agree |
| docs/METHODS.md | 573 | traced number (v28) | r PBSCR 100, 0.10 to 0.11 and 0.16 | 0.16 | agree |
| docs/METHODS.md | 573 | traced number (v28) | 100, 0.10 to 0.11 and 0.16 to 0.17 | 0.17 | agree |
| docs/METHODS.md | 573 | traced number (v28) | nd 0.16 to 0.17; for MAESTRO, 0.11 | 0.11 | agree |
| docs/METHODS.md | 573 | traced number (v28) | to 0.17; for MAESTRO, 0.11 to 0.14 | 0.14 | agree |
| docs/METHODS.md | 573 | traced number (v28) | for MAESTRO, 0.11 to 0.14 and 0.18 | 0.18 | agree |
| docs/METHODS.md | 573 | traced number (v28) | TRO, 0.11 to 0.14 and 0.18 to 0.24 | 0.24 | agree |
| docs/METHODS.md | 573 | traced number (v28) |  with either source; MAPS has 0 | 0 | agree |
| docs/METHODS.md | 573 | traced number (v28) |  MAPS has 0 composers from outside Europe against 7.8 | 7.8 | agree |
| docs/METHODS.md | 573 | traced number (v28) |  with IMSLP categories (ratio 0.00 | 0.00 | agree |
| docs/METHODS.md | 578 | traced number (v28) | - Among Romantic composers, the share from outside Europe is 23.93% | 23.93 | agree |
| docs/METHODS.md | 579 | traced number (v28) | o, overall and era-adjusted (table 14): for the GiantMIDI-Piano composer table, 0.61 | 0.61 | agree |
| docs/METHODS.md | 579 | traced number (v28) | iano composer table, 0.61 and 0.69 | 0.69 | agree |
| docs/METHODS.md | 579 | traced number (v28) | 0.61 and 0.69; for PBSCR 100, 0.09 | 0.09 | agree |
| docs/METHODS.md | 579 | traced number (v28) | 0.69; for PBSCR 100, 0.09 and 0.14 | 0.14 | agree |
| docs/METHODS.md | 579 | traced number (v28) | , 0.09 and 0.14; for MAESTRO, 0.07 | 0.07 | agree |
| docs/METHODS.md | 579 | traced number (v28) | d 0.14; for MAESTRO, 0.07 and 0.12 | 0.12 | agree |
| docs/METHODS.md | 579 | traced number (v28) | ; for MAESTRO, 0.07 and 0.12 (1 | 1 | agree |
| docs/METHODS.md | 579 | traced number (v28) | r from outside Europe against 14.4 | 14.4 | agree |
| docs/METHODS.md | 579 | traced number (v28) |  has 42 MAESTRO composers and 1 | 1 | agree |
| docs/METHODS.md | 579 | traced number (v28) | de Europe, while table 10 has 43 | 43 | agree |
| docs/METHODS.md | 579 | traced number (v28) | pe, while table 10 has 43 and 2 | 2 | agree |
| docs/METHODS.md | 579 | traced number (v28) | h century, MAESTRO would have 2 | 2 | agree |
| docs/METHODS.md | 579 | traced number (v28) | 14.73 expected), close to the 0.14 | 0.14 | agree |
| docs/METHODS.md | 580 | traced number (v28) | e the era-adjusted ratios are 0.95 | 0.95 | agree |
| docs/METHODS.md | 580 | traced number (v28) | re 0.95 for Northern America, 0.95 | 0.95 | agree |
| docs/METHODS.md | 580 | traced number (v28) | rn America, 0.95 for Asia and 0.29 | 0.29 | agree |
| docs/METHODS.md | 580 | traced number (v28) | bbean (90.5 composers against 312.4 | 312.4 | agree |
| docs/METHODS.md | 581 | traced number (v28) | -Europe ratios rise only from 0.61 | 0.61 | agree |
| docs/METHODS.md | 581 | traced number (v28) | ratios rise only from 0.61 to 0.69 | 0.69 | agree |
| docs/METHODS.md | 581 | traced number (v28) |  only from 0.61 to 0.69, from 0.09 | 0.09 | agree |
| docs/METHODS.md | 581 | traced number (v28) | om 0.61 to 0.69, from 0.09 to 0.14 | 0.14 | agree |
| docs/METHODS.md | 581 | traced number (v28) | nly from 0.61 to 0.69, from 0.09 to 0.14 and from 0.07 | 0.07 | agree |
| docs/METHODS.md | 581 | traced number (v28) | 0.09 to 0.14 and from 0.07 to 0.12 | 0.12 | agree |
| docs/METHODS.md | 581 | traced number (v28) | ca and the Caribbean stays at 0.29 | 0.29 | agree |
| docs/METHODS.md | 594 | traced number (v28) |  from outside Europe, against 14.7 | 14.7 | agree |
| docs/METHODS.md | 598 | traced number (v28) | h. The overall rate is 100 of 3,726 | 3726 | agree |
| docs/METHODS.md | 598 | traced number (v28) | overall rate is 100 of 3,726 (2.68% | 2.68 | agree |
| docs/METHODS.md | 599 | traced number (v28) | antMIDI-Piano composer table: 33 | 33 | agree |
| docs/METHODS.md | 599 | traced number (v28) | t rate exists in the reports; 2,489 | 2489 | agree |
| docs/METHODS.md | 599 | traced number (v28) | ists in the reports; 2,489 of 14,836 | 14836 | agree |
| docs/METHODS.md | 599 | traced number (v28) | the reports; 2,489 of 14,836 (16.78% | 16.78 | agree |
| docs/METHODS.md | 613 | traced number (v28) | ate is 11.35% for 0 of 30 and 12.46% | 12.46 | agree |
| docs/METHODS.md | 693 | traced number (v28) | low for the long tail.** Only 29.25% | 29.25 | agree |
| docs/METHODS.md | 693 | traced number (v28) | 29.25% of IMSLP composers and 29.62% | 29.62 | agree |
| docs/METHODS.md | 693 | traced number (v28) | % for composers with 1 row to 67.57% | 67.57 | agree |
| docs/METHODS.md | 698 | traced number (v28) | 6. **The GiantMIDI-Piano candidate list (2026) is capped at 200 | 200 | agree |
| docs/METHODS.md | 709 | traced number (v28) | y letter for letter, so up to 9 | 9 | agree |
| docs/METHODS.md | 711 | traced number (v28) | have more than one (49 of the 8,329 | 8329 | agree |
| docs/METHODS.md | 715 | traced number (v28) | no candidate list (2026) only (key "Ailau, Jack", 2 | 2 | agree |
| results/README.md | 11 | traced number (v28) | o composer table, the list of 2,786 | 2786 | agree |
| results/README.md | 13 | traced number (v28) | on/pbscr_review.csv` applied; 1,752 | 1752 | agree |
| results/README.md | 13 | traced number (v28) | review.csv` applied; 1,752 of 3,726 | 3726 | agree |
| results/README.md | 27 | traced number (v28) | e codes are counted. MAPS has 24 | 24 | agree |
| results/README.md | 27 | traced number (v28) | unted. MAPS has 24 composers: 22 | 22 | agree |
| results/README.md | 27 | traced number (v28) | s: 22 matched to MusicBrainz, 21 | 21 | agree |
| results/README.md | 27 | traced number (v28) | usicBrainz, 21 with a MusicBrainz nationality and 23 | 23 | agree |
| results/README.md | 44 | traced number (v28) | and each composer has at most 200 | 200 | agree |
| results/README.md | 52 | traced number (v28) | 3.1 to 3.3; for MAESTRO (0 of 43 | 43 | agree |
| results/README.md | 52 | traced number (v28) | run read since 2026-12-04 has 43 | 43 | agree |
| results/README.md | 53 | traced number (v28) |  table: for Brazilian people (33 | 33 | agree |
| results/README.md | 53 | traced number (v28) | : for Brazilian people (33 of 190 | 190 | agree |
| results/README.md | 53 | traced number (v28) | mposer table with a category (2,489 | 2489 | agree |
| results/README.md | 53 | traced number (v28) | authors' 2022 candidate list (14,836 | 14836 | agree |
| results/README.md | 61 | traced number (v28) | ionality_merged_persons.csv` (21 | 21 | agree |
| results/README.md | 69 | traced number (v28) | - The PBSCR authors chose the 100 | 100 | agree |
| results/README.md | 75 | traced number (v28) | um and low confidence) out of 130 | 130 | agree |
| results/README.md | 97 | traced number (v28) | nationality, Germany is 33 of 100 | 100 | agree |
| results/README.md | 97 | traced number (v28) | Germany is 33 of 100 and 6 of 100 | 100 | agree |
| results/README.md | 104 | traced number (v28) | with a nationality) and MAPS (23 | 23 | agree |
| results/README.md | 111 | traced number (v28) | udit_judgments.csv`; 7 of its 34 | 34 | agree |
| results/README.md | 111 | traced number (v28) | f its 34 recorded judgements (6 | 6 | agree |
| results/README.md | 114 | traced number (v28) | - **PBSCR new matches (all 37 | 37 | agree |
| results/README.md | 114 | traced number (v28) | tches (all 37 checked)**: the 37 | 37 | agree |
| results/README.md | 114 | traced number (v28) | bscr_new_only_judgments.csv`; 35 | 35 | agree |
| results/README.md | 114 | traced number (v28) | for one no source was found): 34 | 34 | agree |
| results/README.md | 114 | traced number (v28) | ource was found): 34 correct, 1 | 1 | agree |
| results/README.md | 114 | traced number (v28) |  correct, 1 wrong (rejected), 2 | 2 | agree |
| results/README.md | 124 | traced number (v28) | s and removed 10 of them; the 2 | 2 | agree |
| results/README.md | 124 | traced number (v28) | t (IMSLP 5, GiantMIDI-Piano candidate list (2026) 26 | 26 | agree |
| results/README.md | 137 | traced number (v28) | r table 13, PBSCR 13, MAESTRO 1 | 1 | agree |
| results/README.md | 146 | traced number (v28) | mposer table, outside Europe, 854.5 | 854.5 | agree |
| results/README.md | 146 | traced number (v28) | outside Europe, 854.5 against 858.9 | 858.9 | agree |
| results/README.md | 147 | traced number (v28) | iod category, so table 14 has 42 | 42 | agree |
| results/README.md | 147 | traced number (v28) |  has 42 MAESTRO composers and 1 | 1 | agree |
| results/README.md | 147 | traced number (v28) |  from outside Europe, against 43 | 43 | agree |
| results/README.md | 147 | traced number (v28) | utside Europe, against 43 and 2 | 2 | agree |
| results/README.md | 147 | traced number (v28) | Europe ratio would be 0.2196 (2 | 2 | agree |
| results/README.md | 151 | traced number (v28) | different proportions: of the 8,329 | 8329 | agree |
| results/README.md | 151 | traced number (v28) | st with a merged nationality, 2,831 | 2831 | agree |
| results/README.md | 151 | traced number (v28) | onality, 2,831 have a MusicBrainz nationality and 5,498 | 5498 | agree |
| results/README.md | 161 | traced number (v28) | overage table of the README): 8,292 | 8292 | agree |
| results/README.md | 161 | traced number (v28) | of the README): 8,292 against 8,300 | 8300 | agree |
| results/README.md | 165 | traced number (v28) | rows of table 14. MAESTRO has 42 | 42 | agree |
| results/figures/README.md | 14 | traced number (v28) | egory, with the overall rate (2.68% | 2.68 | agree |
| docs/supervisor_summary_2026-12-02.md | 11 | traced number (v28) | P piano list, the reference / 10,485 | 10485 | agree |
| docs/supervisor_summary_2026-12-02.md | 11 | traced number (v28) | ist, the reference / 10,485 / 3,067 | 3067 | agree |
| docs/supervisor_summary_2026-12-02.md | 12 | traced number (v28) | Piano candidate list (2026) / 27,386 | 27386 | agree |
| docs/supervisor_summary_2026-12-02.md | 12 | traced number (v28) | didate list (2026) / 27,386 / 8,113 | 8113 | agree |
| docs/supervisor_summary_2026-12-02.md | 13 | traced number (v28) | ntMIDI-Piano composer table / 2,783 | 2783 | agree |
| docs/supervisor_summary_2026-12-02.md | 13 | traced number (v28) | iano composer table / 2,783 / 1,625 | 1625 | agree |
| docs/supervisor_summary_2026-12-02.md | 14 | traced number (v28) | / PBSCR metadata / 3,726 | 3726 | agree |
| docs/supervisor_summary_2026-12-02.md | 14 | traced number (v28) | / PBSCR metadata / 3,726 / 1,752 | 1752 | agree |
| docs/supervisor_summary_2026-12-02.md | 18 | traced number (v28) | / MAPS MUS / 24 | 24 | agree |
| docs/supervisor_summary_2026-12-02.md | 18 | traced number (v28) | / MAPS MUS / 24 / 22 | 22 | agree |
| docs/supervisor_summary_2026-12-02.md | 25 | traced number (v28) |  review (117 matches removed, 2 | 2 | agree |
| docs/supervisor_summary_2026-12-02.md | 36 | traced number (v28) | urope** (table 15): with MusicBrainz nationality, 78.21% | 78.21 | agree |
| docs/supervisor_summary_2026-12-02.md | 36 | traced number (v28) | STRO, 97.85% in PBSCR 100 and 100.00% | 100.00 | agree |
| docs/supervisor_summary_2026-12-02.md | 36 | traced number (v28) |  MAPS; with IMSLP categories, 66.00% | 66.00 | agree |
| docs/supervisor_summary_2026-12-02.md | 36 | traced number (v28) | %, 94.19%, 96.25%, 95.45% and 100.00% | 100.00 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | tegories: for the GiantMIDI-Piano composer table, 0.61 | 0.61 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | Piano composer table, 0.61 to 0.76 | 0.76 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | ble, 0.61 to 0.76 overall and 0.69 | 0.69 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) |  composer table, 0.61 to 0.76 overall and 0.69 to 0.87 | 0.87 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) |  era-adjusted; for PBSCR 100, 0.10 | 0.10 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | usted; for PBSCR 100, 0.10 to 0.11 | 0.11 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | r PBSCR 100, 0.10 to 0.11 and 0.16 | 0.16 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | 100, 0.10 to 0.11 and 0.16 to 0.17 | 0.17 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | nd 0.16 to 0.17; for MAESTRO, 0.11 | 0.11 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | to 0.17; for MAESTRO, 0.11 to 0.14 | 0.14 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | for MAESTRO, 0.11 to 0.14 and 0.18 | 0.18 | agree |
| docs/supervisor_summary_2026-12-02.md | 37 | traced number (v28) | TRO, 0.11 to 0.14 and 0.18 to 0.24 | 0.24 | agree |
| docs/supervisor_summary_2026-12-02.md | 38 | traced number (v28) |  whatever their nationality): 54.22% | 54.22 | agree |
| docs/supervisor_summary_2026-12-02.md | 38 | traced number (v28) | t, 84.50% of PBSCR 100. Among Romantic composers, 14.76% | 14.76 | agree |
| docs/supervisor_summary_2026-12-02.md | 38 | traced number (v28) | sers, 14.76% (MusicBrainz) to 23.64% | 23.64 | agree |
| docs/supervisor_summary_2026-12-02.md | 40 | traced number (v28) |  candidate list (2026), where 82.8% | 82.8 | agree |
| docs/supervisor_summary_2026-12-02.md | 42 | traced number (v28) | t selects unevenly (table 6): 2.68% | 2.68 | agree |
| docs/supervisor_summary_2026-12-02.md | 47 | traced number (v28) | from outside Europe with MusicBrainz nationality, 2.50 | 2.50 | agree |
| docs/supervisor_summary_2026-12-02.md | 47 | traced number (v28) | icBrainz nationality, 2.50 of 43 | 43 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | traced number (v28) |  only as a supplement: of the 8,329 | 8329 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | traced number (v28) | st with a merged nationality, 5,498 | 5498 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | traced number (v28) | ers. MAESTRO's merged ratios, 0.07 | 0.07 | agree |
| docs/supervisor_summary_2026-12-02.md | 48 | traced number (v28) | rged ratios, 0.07 overall and 0.12 | 0.12 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | es cited by the review table (66 | 66 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | ws) and the PBSCR judgements (35 | 35 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | s show all the facts used for 51 | 51 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | all the facts used for 51 and 24 | 24 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | nd at least the key facts for 58 | 58 | agree |
| docs/supervisor_summary_2026-12-02.md | 56 | traced number (v28) | east the key facts for 58 and 35 | 35 | agree |
| validation/en/README.md | 34 | traced number (v28) | .csv` / c0ecf5a2 / 6783cc05 / 34 | 34 | agree |
| validation/en/README.md | 50 | traced number (v28) | s not matched to MusicBrainz (34 | 34 | agree |
| validation/en/README.md | 115 | traced number (v28) | dation/stage1_r3_review.csv` (66 | 66 | agree |
| validation/en/README.md | 115 | traced number (v28) | bscr_new_only_judgments.csv` (35 | 35 | agree |
| validation/en/README.md | 115 | traced number (v28) | rows), one row per reference (109 | 109 | agree |
| README.md | 79 | results tables (v29) | 18 results tables | 18 | agree |
| README.md | 125 | results tables (v29) | 18 English results tables | 18 | agree |
| README.md | 158 | results tables (v29) | 18 English results tables | 18 | agree |
| docs/METHODS.md | 667 | traced numbers (v29) | number_trace_2026-12-04_v28.csv` (1,336 numbers | 1336 | agree |
| docs/METHODS.md | 667 | statements of this check (v29) | compares 612 numbers and statements | 612 | agree |
| docs/METHODS.md | 667 | numbers of the summary check (v29) | checks the 123 numbers of the summary | 123 | agree |
| docs/METHODS.md | 665 | frozen files of the probe scripts (v29) | check the 14 frozen files | 14 | agree |
| docs/METHODS.md | 676 | files of a frozen set (v29) | copies of the 186 files frozen then | 186 | agree |
| docs/METHODS.md | 676 | files of a frozen set (v29) | `archive/frozen_2026-11-27/` (23 files | 23 | agree |
| docs/METHODS.md | 676 | files of a frozen set (v29) | `archive/frozen_2026-11-29/` (72 files | 72 | agree |
