# Data change of 2026-11-30: the RDA rule for pieces that involve two people

Purpose A (conference presentation and thesis corpus chapter). Written by Claude Code on 2026-11-30, starting from commit 00224e5. No figure was redrawn, and README.md, results/README.md, docs/METHODS.md and CLAUDE.md were not changed.

## 1. The rule and where it is

- **Rule:** validation/en/arrangement_rule_rda.md (decided by the author, 2026-11-30). It separates an RDA arrangement from an RDA adaptation:
  - arrangement (a piece rewritten for another medium of performance, or a simplification): composer = the original composer;
  - adaptation (a paraphrase, a free transcription, a work based on another composer's music, including variations): composer = the person who wrote the piano piece;
  - in case of doubt: an arrangement.
- **Rule texts:** archived as external/sources_2026-11-30/pages/001 to 005.
- **Classification of all 96 pieces:** validation/en/two_person_pieces_rda.csv (MAESTRO 84, SMD 1, MAPS 11). It holds the arrangers and the "based on" notes as well.
- **LC records used:** archived in external/sources_2026-11-30/pages/ (MARC XML) and listed in external/sources_2026-11-30/manifest.csv (96 requests, all HTTP 200).
- **Earlier check reports:** out/checks/two_person_pieces_2026-11-29.md and out/checks/rda_classification_2026-11-30.md, committed unchanged.

## 2. Step 0

- **Frozen sets:**
  - archive/frozen_2026-11-27/: all 23 files equal the fingerprints of CLAUDE.md section 0;
  - archive/frozen_2026-11-29/: all 72 files equal its MANIFEST.csv, and each project file equals its copy.
- **Repository:** HEAD 00224e5. The untracked items were the two out/checks reports and external/sources_2026-11-30/.
- **Placing one piece of a single-composer string.** overrides/composer_overrides.csv already allows a set_roles row with canonical_title, but only for "A / B" strings. The narrowest change has three parts:
  - stage1_composer_alignment.py (lines 791 to 801) accepts a set_roles row with canonical_title for a single-composer string; a whole-string set_roles for a single composer is still rejected;
  - stage1_composer_alignment.py (lines 1472 to 1481) adds those pieces to out/stage1_composer/maestro_composite_roles.csv, after the "A / B" rows;
  - stage2_work_alignment.py (line 637) uses that entry for the piece. Every other row keeps the "single" path.
- **The two new rows:**
  - row 30: MAESTRO, Franz Liszt, "Tristan and Isolde - Liebestod, S.447", composer_main Richard Wagner, arranger Franz Liszt;
  - row 31: MAESTRO, Franz Schubert, "Valse-Caprice No. 6 from Soirees de Vienne", composer_main Franz Liszt, note "based on Franz Schubert ...".
  - Each matches exactly 1 MAESTRO row (out/stage1_composer/composer_overrides_log.csv).

## 3. Pieces changed in the pipeline and why

| Piece | Now | By the rule | Basis |
|---|---|---|---|
| MAESTRO "Franz Liszt", Tristan and Isolde - Liebestod, S.447 (1 row) | composer Liszt | R: composer Richard Wagner, arranger Franz Liszt | No A marker. The original is an opera: IMSLP external/sources_2026-11-28/056 (Tristan und Isolde, WWV 90, Wagner; instrumentation voices, male chorus, orchestra; Liszt's S.447 redirects there). MB work "Isoldens Liebestod, S. 447" has Wagner as composer and Liszt as instrument arranger. |
| MAESTRO "Franz Schubert", Valse-Caprice No. 6 from Soirees de Vienne (1 row) | composer Schubert | A: composer Franz Liszt, note "based on Franz Schubert" | LC no2003057852 "Liszt, Franz, 1811-1886. Soirées de Vienne. No 6", with 500 "Based on (work): Schubert, Franz, 1797-1828. Valses nobles" and "... Valses sentimentales" (external/sources_2026-11-30/pages/078_lc_record_W16_no2003057852.xml) |

The other 94 pieces keep their composer. Their arrangers and notes are recorded only in validation/en/two_person_pieces_rda.csv. Paganini / Liszt (S.141 No. 6) is A by LC no97072997 "Liszt, Franz, 1811-1886. Grandes études de Paganini. No 6", with 500 "Based on (work): Paganini, Nicolò, 1782-1840. Caprices, violin, M.S. 25. No. 24". Its row in overrides/composer_overrides_sources.csv now cites that record, with rule "RDA adaptation (see validation/en/arrangement_rule_rda.md)". The source table also gives rows 30 and 31.

## 4. The re-check with "after", and one correction

- **"after" added to the A markers** (author's decision 2026-11-30). Only one piece has it: Liebesfreud, whose MB work name reads "after Kreisler's Alt-Wiener Tanzweisen No.2".
- **Correction.** The 2026-11-30 check report counted a piece with an A marker in its title or MB work name as A even when the original's medium also differed. That narrowed the step 2 rule ("A and R together: B"). Applied in full, the rule sends these pieces to LC (all archived):
  - five Rigoletto groups (Verdi / Liszt and four "Franz Liszt" titles): A, by LC n81066640 "Liszt, Franz, 1811-1886. Paraphrases de concert. Rigoletto", with 500 "Based on (work): Verdi, Giuseppe, 1813-1901. Rigoletto. Quartetto". The record n95114112 "Verdi, Giuseppe, 1813-1901. Rigoletto. Quartetto; arranged" cites only a 1993 publication of the quartet, so the two do not contradict.
  - Grünfeld's Soirée de Vienne, Op. 56: A, by LC no2008104794 "Grünfeld, Alfred. Soirée de Vienne", 670 "concert paraphrase on waltz themes by Johann Strauss". The record n82117812 "Strauss, Johann, 1825-1899. Fledermaus. Selections; arranged" cites the Fledermaus-Quadrille op. 363, not Grünfeld's work.
  - MAPS bk_xmas5, Lange, To Christmas (Fantasia), Op. 172 No. 5: no LC record of Fantasien über beliebte Lieder (32 Lange records listed), so R by doubt. The original songs are not named, so the composer stays Gustav Lange.
- **Result:** no composer changes because of these.
- **Liebesfreud (author's decision 3):** the original is not for solo piano. LC no96051797 (pages/083) has 670 "Lochner, L.P. Fritz Kreisler, 1950: p. 409 (Liebesfreud : Alt-Wiener Tanzweisen No. 1; violin and piano)", and IMSLP external/sources_2026-11-28/048 gives violin and piano. So it is B; LC has no record of Rachmaninoff's version; so R, and the composer stays Fritz Kreisler. MAESTRO keeps 43 composers.
- **Polka de W.R. (author's decision 4):** A, composer Sergei Rachmaninoff, by LC n83013700. The rule note in the classification table says that the record's 670 field quotes a 2017 recording label calling the original Behr's "Lachtäubchen".
- **Final classes:**
  - MAESTRO: A 35, R 48, O 1 (Navarra);
  - SMD: A 1;
  - MAPS: A 10, R 1 (Lange).
  - No piece is unresolved.

## 5. Hard-coded checks changed

| File | Line | Old | New | Reason |
|---|---|---|---|---|
| stage3_composer_master_r3.py | 76 | EXPECTED_ARRANGER_ROWS_WITH_GID = 46 | 47 | Liszt is the arranger of the Tristan row |
| stage3_composer_master_r3.py | 81 | Liszt n_rows_maestro_arranger "17" | "18" | same |
| stage3_composer_master_r3.py | 84 to 90, 331, 333 | (new) | MAESTRO_CHANGE_2026_11_30: Wagner n_rows_maestro "3" (2 before), Schubert "196" (197 before). These two are compared without their MAESTRO columns, which must equal these values. | the comparisons with the old and the previous r3 master |
| bias_nationality_comparison_r3.py | 90 | NEW_MASTER_SHA 62bf6292 | 324742b5 | master rewritten |
| bias_era_comparison.py | 40 | NEW_MASTER_SHA 62bf6292 | 324742b5 | same |
| bias_nationality_merged.py | 59 to 65 | FROZEN_2026_11_29: 62bf6292, e6d5a251, 2455d441, 4103fbae, e7f1db3c, 6ebcbc3f, cefff475 | 324742b5, 22cd2727, 3e5eea5c, f9c58e86, 43c5d694, 9b25fd39, 1b408cee | these files were rewritten |
| bias_era_periods.py | 49 | MASTER 62bf6292 | 324742b5 | master rewritten |
| bias_era_sources.py | 67 | MASTER 62bf6292 | 324742b5 | same |
| make_results_tables.py | 59, 61, 63, 77 | NM c98a20e8, ERA 4103fbae, NCR3 2455d441, MASTER 62bf6292 | ca916237, f9c58e86, 3e5eea5c, 324742b5 | inputs rewritten |

The expected counts of the merged script (MAESTRO 43, 43, 0, 0), the MAESTRO usable and denominator constants (43), and the table 10 check of MAESTRO's expected count outside Europe (14.7) did not need to change.

## 6. Output files

The runs, in order:

1. stage1_composer_alignment.py
2. stage2_work_alignment.py
3. stage3_composer_master_r3.py
4. bias_nationality_comparison_r3.py
5. bias_era_comparison.py
6. bias_nationality_merged.py
7. bias_era_periods.py
8. make_results_tables.py
9. bias_era_sources.py

bias_new_corpora.py, bias_new_corpora_step2.py and the figure scripts were not run. Stages 1, 3 and the three comparison or merge scripts were first run into a temporary folder and compared.

| File | Before | After | Change |
|---|---|---|---|
| out/stage1_composer/composer_map_maestro.csv | e324c988 | fc7ae104 | Schubert n_rows 197 -> 196, Wagner 2 -> 3 (Liszt 136) |
| out/stage1_composer/composer_overrides_log.csv | 5eb12102 | 3aa7af69 | rows 30 and 31 applied, 1 row each |
| out/stage1_composer/composer_report.md | 9fe183df | 025e6949 | 30 override rows instead of 28 |
| out/stage1_composer/maestro_composer_review.csv | 0cbb0ba5 | bbd315b6 | rows of Liszt, Schubert, Wagner |
| out/stage1_composer/maestro_composite_roles.csv | ed269a45 | 7a333aba | two rows added for the single-composer pieces |
| out/stage2_work/maestro_aligned.csv, work_map_maestro.csv, work_candidates_maestro.csv, stage2_maestro_summary.md | 3a39e44b, 17698ccd, 8c723a62, 9e68926c | d32503ee, 51137243, 34e391f0, 156ff377 | the two rows; the same MB works (S.447, S.427 No. 6) |
| out/stage3_composer_r3/composer_master.csv | 62bf6292 | 324742b5 | MAESTRO columns of Liszt (arranger 17 -> 18), Schubert (197 -> 196), Wagner (2 -> 3) |
| out/stage3_composer_r3/composer_master_report.md | e6d5a251 | 22cd2727 | self-check rows |
| out/bias_chapter/nationality_comparison_r3.md | 2455d441 | 3e5eea5c | row-weighted MAESTRO table (section 3): Germany 412 -> 413 rows, Austria 281 -> 280 |
| out/bias_chapter/era_comparison.md | 4103fbae | f9c58e86 | row-weighted MAESTRO table: 1750-1799 389 -> 388 rows, 1800-1849 485 -> 486 |
| out/bias_chapter/nationality_merged.md | c98a20e8 | ca916237 | script line only |
| out/bias_chapter/era_sources_coverage.md | d14ccd75 | f1c295b2 | script line only |

Changed inputs and code:

| File | Before | After |
|---|---|---|
| overrides/composer_overrides.csv | cfee5e85 | 2e93c45d |
| overrides/composer_overrides_sources.csv | fd4dcdea | 39194339 |
| stage1_composer_alignment.py | a96f430e | d466e8b8 |
| stage2_work_alignment.py | dba15b06 | 46871e57 |
| stage3_composer_master_r3.py | e7f1db3c | 43c5d694 |
| bias_nationality_comparison_r3.py | 6ebcbc3f | 9b25fd39 |
| bias_era_comparison.py | cefff475 | 1b408cee |
| bias_nationality_merged.py | cf291eb4 | e23749fa |
| bias_era_periods.py | 87690683 | 7216cd2b |
| bias_era_sources.py | 405a4c54 | 9668184a |
| make_results_tables.py | 2eb47dce | bb8235e5 |

New files:
- validation/en/arrangement_rule_rda.md (6e153dda) and validation/en/two_person_pieces_rda.csv (64d30782);
- out/checks/check_2026-11-30.py (8ddf23fa);
- external/sources_2026-11-30/ (manifest 3f3fc56a, 11 scripts, 96 pages);
- out/checks/two_person_pieces_2026-11-29.md (078268b2) and out/checks/rda_classification_2026-11-30.md (501e4f40), committed as they were.

**Unchanged:**
- The other stage 1 outputs, including composer_map_imslp.csv and composer_map_giantmidi.csv (byte-identical), and composer_not_in_master.csv.
- out/bias_chapter/nationality_merged_persons.csv (5d208200) and era_periods_persons.csv (00ecbc60).
- All 14 tables in results/ (byte-identical).
- No number of the IMSLP solo piano list, the GiantMIDI candidate list (2026 re-run), the GiantMIDI-Piano composer list, PBSCR, the PBSCR 100-composer list, SMD or MAPS changed. MAESTRO keeps 43 composers, its nationalities and 2 composers outside Europe.

Independent check: out/checks/check_2026-11-30.py (no pipeline import) recomputes the MAESTRO cells of tables 1, 5, 10, 13 and 14, and checks the two pieces with changed_in_pipeline = yes in maestro_aligned.csv, composer_map_maestro.csv and maestro_composite_roles.csv: 9,054 checks, 0 failures.

## 7. Out of date

- **Figures:** none. No table in results/ changed.
- **Outputs not rerun:** the same list as in out/bias_chapter/data_change_2026-11-29.md, section 8. The MAESTRO columns of the old master (out/stage3_composer/) and of the 2022 master are now two more rows out of date.
- **Lines in the four documents that are out of date (not changed in this round):**

| File:line | Old | New |
|---|---|---|
| docs/METHODS.md:178 | "28 rows of the decision set_roles, one of them for a single title"; role principle "for a faithful arrangement the original composer is the composer ... for a new work on someone else's theme the person who wrote that version is the composer" | 30 rows, three of them by title (two for pieces of single-composer strings); the rule is now the RDA rule in validation/en/arrangement_rule_rda.md |
| CLAUDE.md:640 | "set_roles：只用于 MAESTRO 含 \" / \" 的 canonical_composer" | a set_roles row with canonical_title may also re-credit one piece of a single-composer string (since 2026-11-30) |
| CLAUDE.md section 0 | frozen set of 2026-11-29 (archive/frozen_2026-11-29/) | archive/frozen_2026-11-30/ |
| CLAUDE.md section 0 and section 4 | fingerprints of composer_master.csv (acaf0568 or 62bf6292), nationality_comparison_r3.md, era_comparison.md and the scripts listed above | the values in section 6 above |

README.md and results/README.md cite no number that changed in this round.
