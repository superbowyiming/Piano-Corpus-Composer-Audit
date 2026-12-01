# Data change of 2026-11-29: MAESTRO Paganini / Liszt, MAPS prefixes br and bk

Purpose A (conference presentation and thesis corpus chapter). Written by Claude Code on 2026-11-29. Two changes to the composer data, both decided by the author; every downstream script that reads them was rerun, except the ones listed in section 8. No figure was redrawn, and README.md, results/README.md, docs/METHODS.md and CLAUDE.md were not changed.

## 1. The two changes

**A. MAESTRO row "Niccolò Paganini / Franz Liszt" (Etude No. 6 in A Minor) is credited to Liszt** (author's decision of 2026-11-28).

- Rule: for a piano transcription or paraphrase, the composer is the person IMSLP lists as Composer on the work page; Paganini is the source of the theme.
- Source: IMSLP work page "Grandes études de Paganini, S.141 (Liszt, Franz)", saved as external/sources_2026-11-28/053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json.
- overrides/composer_overrides.csv, row 20 (line 20): composer_main "Niccolò Paganini" becomes "Franz Liszt"; arranger "Franz Liszt" becomes empty; note "based on Paganini", as in the row "Giuseppe Verdi / Franz Liszt".
- The mb_gid column stays empty, as in every other set_roles row. Stage 1 ignores mb_gid for set_roles. The composer is resolved by name to Franz Liszt, MusicBrainz 2cd475bb-1abd-40c4-9904-6d4b691c752c, the identifier of the other MAESTRO Liszt rows; this was checked in the rerun MAESTRO map.
- overrides/composer_overrides_sources.csv, row 20:
  - current_setting is now "composer_main=Franz Liszt; arranger=(none)" and supports_current is "yes";
  - new columns rule and decided_by ("the author, 2026-11-28"), empty for the other rows.
- Effect:
  - MAESTRO has 43 composers instead of 44; Italy 3 becomes 2.
  - Liszt has 136 MAESTRO rows instead of 135 and 17 arranger rows instead of 18; MAESTRO arranger rows with an MB id go from 47 to 46.
  - Paganini stays in the composer master table through his IMSLP (1 row) and GiantMIDI (115 rows) keys; only his MAESTRO columns change.
  - The work match is unchanged: Liszt's "Grandes études de Paganini, S. 141: No. 6", 033e587a-6cbb-3c83-a28a-33e43c012a64. In the work map, is_arrangement becomes "no" and the role type is new_work_on_others_theme.

**B. MAPS prefixes br and bk are assigned** (author's decision of 2026-11-29). bias_new_corpora.MAPS_PREFIX (lines 68 to 91) was extended: a prefix may now hold a list of composers. Each composer has a person key, a full MusicBrainz id (or none) and an IMSLP key. The other 25 prefixes are unchanged and give the same results as before.

| Prefix | Person key | MusicBrainz id | Nationality and source | Era (IMSLP period category) |
|---|---|---|---|---|
| br | br | c70d12a2-24fe-4f83-a6e6-57d84f8efb51 (Johannes Brahms) | Germany, MusicBrainz | Romantic |
| bk | bk: Lichner, Heinrich | e3877cf0-6855-41cf-85b2-fcbac3780552 | Germany, MusicBrainz | Romantic |
| bk | bk: Keller, Ferd. (unidentified) | none | none | none |
| bk | bk: Leonard, Robert | 45888e35-611f-4968-9c6b-b9255b7247da ("Robert Léonard") | Germany, IMSLP category German people (by IMSLP key) | Romantic |
| bk | bk: Heller, Max Paul | none | Germany, IMSLP category German people (by IMSLP key) | Romantic |
| bk | bk: Lange, Gustav | e901439c-78ea-4674-bbe7-462492de9a08 | Germany, MusicBrainz | Romantic |

Effect: MAPS has 24 composers (18 before), of which 22 have a MusicBrainz identifier, 21 a MusicBrainz nationality and 23 a merged nationality. Germany has 11; outside Europe has 0.

## 2. Step 0 checks (read only)

- **Frozen set:** the 23 files of archive/frozen_2026-11-27/ have the fingerprints of CLAUDE.md section 0. That folder has no MANIFEST; CLAUDE.md section 0 is the reference. Each file was also equal to the project file. Checked again after the reruns: the 23 archived copies are unchanged.
- **Repository:** HEAD e92a8ce; the only untracked folder was external/sources_2026-11-29/.
- **Lichner publisher page:** not archived.
  - The address given by the author, https://heinrichshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-269-nr.-3, redirected to the www address and returned HTTP 404 (one retry). The response was saved as external/sources_2026-11-29/pages/013_heinrichshofen_lichner_op269_3_nowww.html, fetched 2026-11-29T09:19:00Z.
  - The address with www and ?c=226 had already returned 404 (pages/001). The Wayback Machine has no copy (pages/011: empty result; pages/012: HTTP 504 twice).
  - By the author's decision the attribution rests on the piano-midi.de credit "Lichner" and on the local checks: Lichner, Heinrich is the only key with this surname in the IMSLP solo piano list and in the GiantMIDI candidate list (2026 re-run), and the only artist with this name in the local MusicBrainz mirror.
  - Page 013 was fetched by a temporary driver script that added heinrichshofen.de to the allowed hosts at run time. The host has since been added to external/sources_2026-11-29/scripts/fetch.py, and the manifest row of 013 says so (new column notes).
- **Leonard and Heller:** the saved IMSLP category data gives German people and People from the Romantic era for both keys, Leonard, Robert and Heller, Max Paul, the same as the archived pages 008 and 010.
- **Results tables that read reports which were not rerun:** these places were found and changed under decision 8 (section 4).

One more page was fetched in this round: IMSLP Category:Brahms, Johannes (pages/014), because no IMSLP page for Brahms had been archived under external/ before. The local MusicBrainz queries behind the claims are saved in external/sources_2026-11-29/mb_queries.json (written by scripts/mb_queries.py; read-only session).

## 3. Method notes

- For MAPS composers with no IMSLP link in MusicBrainz, the IMSLP key is taken from the archived IMSLP category page and IMSLP categories are looked up by that key.
  - This applies to Leonard, Robert, whose MusicBrainz entry has no IMSLP link, and to Heller, Max Paul, who has no MusicBrainz entry.
  - It applies the merging rule (MusicBrainz nationality if present, otherwise IMSLP categories) when the usual route through the MusicBrainz IMSLP link is not available.
  - Where an MB link exists (Brahms, Lichner, Lange), the scripts check that it gives the same key.
  - Implemented in bias_nationality_merged.py (nationality) and bias_era_periods.py (era).
- Table 1 and table 5 MAPS rows (and any other place found under decision 8) are now computed from the person-level and master tables, as for PBSCR since 2026-11-26; differences from new_corpora.md and new_corpora_step2.md are printed, not asserted. The places are:
  - table 1, MAESTRO and MAPS rows (make_results_tables.py lines 247 to 267; before: the coverage table of new_corpora.md);
  - table 4, MAESTRO row (lines 368 to 374; before: imslp_nationality_2022.md sections 3.1 to 3.3);
  - table 5, MAPS rows (lines 447 to 460; before: new_corpora_step2.md C.5);
  - the table 5 check of birth-year counts, MAESTRO and MAPS (lines 495 to 497; before: the coverage table of new_corpora.md).
- The other rows are read and checked as before (for example SMD from new_corpora.md F.1).

## 4. Sources of every claim

One row per claim, with the archived file, is in validation/en/maps_prefixes_sources.csv (41 new rows). The reasoning record is validation/en/maps_br_bk_identification_log.md: the author's text, plus a Verification section by Claude Code. Summary of the archived files:

| Composer | work_attribution | identity_and_dates | mb_gid | nationality | era |
|---|---|---|---|---|---|
| Johannes Brahms (br) | sources_2026-11-28/maps_wayback/009_brahms_2008.html | pages/014 | pages/014 (Authorities); mb_queries.json | mb_queries.json | pages/014 |
| Heinrich Lichner | maps_wayback/029_xmas_2008.html; pages/013 (404); mb_queries.json (only Lichner) | pages/002; pages/003 | pages/002 (Authorities); mb_queries.json | mb_queries.json | pages/002 |
| Ferd. Keller | maps_wayback/029_xmas_2008.html | mb_queries.json (not identified) | mb_queries.json (none) | none | none |
| Robert Leonard | maps_wayback/029_xmas_2008.html; pages/007 (Genuin booklet) | pages/008 | mb_queries.json | pages/008 | pages/008 |
| M. P. Heller | maps_wayback/029_xmas_2008.html | pages/010 | mb_queries.json (none) | pages/010 | pages/010 |
| Gustav Lange | maps_wayback/029_xmas_2008.html; pages/004 | pages/005; pages/006 | pages/005 (Authorities); mb_queries.json | mb_queries.json | pages/005 |

- Namesakes rejected: Robert Leonhardt, the baritone, from pages/009; Lange, Gustav Frederik, from pages/006 and the IMSLP Op.172 work page.
- "pages/" means external/sources_2026-11-29/pages/; mb_queries.json is external/sources_2026-11-29/mb_queries.json.

## 5. MAESTRO and MAPS in tables 1, 5, 10, 13 and 14, before and after

Table 1 (coverage):

| List | Composers | Matched to MB | MB nationality | Merged nationality |
|---|---|---|---|---|
| MAESTRO before | 44 | 44 (100.00%) | 44 (100.00%) | 44 (100.00%) |
| MAESTRO after | 43 | 43 (100.00%) | 43 (100.00%) | 43 (100.00%) |
| MAPS before | 18 | 18 (100.00%) | 18 (100.00%) | 18 (100.00%) |
| MAPS after | 24 | 22 (91.67%) | 21 (87.50%) | 23 (95.83%) |

Table 5 (MusicBrainz birth year):

- MAESTRO: 1750-1799 6 becomes 5 (Paganini, born 1782); the denominator 44 becomes 43; composers with an MB birth year 44 become 43.
- MAPS before (18): 1650-1699 1, 1700-1749 1, 1750-1799 3, 1800-1849 9, 1850-1899 4. The groups that new_corpora_step2.md did not list were empty.
- MAPS after (24): 1650-1699 1, 1700-1749 1, 1750-1799 3, 1800-1849 12 (Brahms, Lichner and Lange added), 1850-1899 4. "Matched, no MusicBrainz birth year" is 1 (Leonard) and "not matched to MusicBrainz" is 2 (Heller, Keller). Every group now has a number (0 where there is nobody).

Table 10 (outside Europe, merged nationality, against the IMSLP solo piano list):

| List | Actual | With a nationality | Corpus % | Expected if like IMSLP | Ratio |
|---|---|---|---|---|---|
| MAESTRO before | 2 | 44 | 4.55 | 15.1 | 0.13 |
| MAESTRO after | 2 | 43 | 4.65 | 14.7 | 0.14 |
| MAPS before | 0 | 18 | 0.00 | 6.2 | 0.00 |
| MAPS after | 0 | 23 | 0.00 | 7.9 (7.88) | 0.00 |

Table 13 (all periods; composers with a merged nationality and an IMSLP period category):

| List | Composers | Europe share | Outside Europe share | Romantic composers |
|---|---|---|---|---|
| MAESTRO before | 43 | 97.67 | 2.33 | 26 |
| MAESTRO after | 42 | 97.62 | 2.38 | 25 |
| MAPS before | 18 | 100.00 | 0.00 | 13.50 |
| MAPS after | 23 | 100.00 | 0.00 | 18.50 |

Table 14 (outside Europe):

| List | Composers | Actual | Expected overall | Expected era-adjusted | Ratio overall | Ratio era-adjusted |
|---|---|---|---|---|---|---|
| MAESTRO before | 43 | 1 | 14.7 | 8.8 | 0.07 | 0.11 |
| MAESTRO after | 42 | 1 | 14.4 (14.38) | 8.6 (8.57) | 0.07 | 0.12 |
| MAPS before | 18 | 0 | 6.2 | 3.3 | 0.00 | too few |
| MAPS after | 23 | 0 | 7.9 (7.88) | 4.5 (4.52) | 0.00 | too few |

Other MAESTRO and MAPS rows that changed:

- table 2 (MAESTRO nationality: Italy 6.82% becomes 4.65%, and the other shares move from /44 to /43);
- table 4 (MAESTRO: 0 of 43 composers with an IMSLP nationality category instead of 0 of 44);
- table 8 (MAESTRO and MAPS region rows).

No other row of any table changed: every row that is not a MAESTRO or MAPS row is identical and in the same order. Tables 3, 6, 7, 9, 11 and 12 are byte-identical.

The independent check (out/checks/check_2026-11-29.py) recomputes these MAESTRO and MAPS cells from the person-level files without importing pipeline code. It reported 9,046 checks and 0 failures.

The same check computed a MAESTRO what-if, not shown in any table: if Vladimir Horowitz (no IMSLP period category) were counted in Early 20th century, MAESTRO would have 2 composers outside Europe against 9.11 expected after era adjustment (ratio 0.2196); counted in Modern, 9.08 and 0.2203. The overall figures would be 2 against 14.73 (0.1358).

## 6. Hard-coded checks changed

| File | Line | Old | New | Reason |
|---|---|---|---|---|
| stage3_composer_master_r3.py | 76 | EXPECTED_ARRANGER_ROWS_WITH_GID = 47 | 46 | the Paganini / Liszt row has no arranger now |
| stage3_composer_master_r3.py | 77 to 83, 320 to 333, 365 to 373 | (new) | MAESTRO_CHANGE_2026_11_29: Liszt and Paganini are compared without their MAESTRO columns, which must equal the expected values; all their other columns must be unchanged | the comparisons with the old and the previous r3 master would stop otherwise |
| bias_nationality_comparison_r3.py | 90 | NEW_MASTER_SHA acaf0568 | 62bf6292 | master rewritten |
| bias_nationality_comparison_r3.py | 91 | EXPECTED_NEW_NAT_DEN MAESTRO 44 | 43 | Paganini removed |
| bias_nationality_comparison_r3.py | 92 | EXPECTED_NEW_USABLE MAESTRO 44 | 43 | same |
| bias_nationality_comparison_r3.py | 241 | old version MAESTRO 44 (old_nc.EXPECTED_NAT_DEN) | 43 | the old version's MAESTRO column is recomputed from the current MAESTRO map |
| bias_nationality_comparison_r3.py | 87, 289 | (new) | MAESTRO_DROP_2026_11_29 (MAESTRO 1) | the drop since the previous version includes Paganini |
| bias_nationality_comparison_r3.py | 77 to 86, 747 to 760 | sections 1, 2, 3, 4, 5, 7, B identical to the report before 2026-11-25 | sections 1, 4, B as before; also sections 1, 4, 6, A, B identical to the frozen report of 2026-11-27 (00b345ac), and sections 2, 3, 5, 7 differ from it only in MAESTRO cells | MAESTRO cells change |
| bias_era_comparison.py | 40 | NEW_MASTER_SHA acaf0568 | 62bf6292 | master rewritten |
| bias_era_comparison.py | 41 | EXPECTED_USABLE MAESTRO 44 | 43 | Paganini removed |
| bias_era_comparison.py | 42 | EXPECTED_DEN MAESTRO 44 | 43 | same |
| bias_nationality_merged.py | 58 to 66 | frozen fingerprints of 2026-11-21 and 2026-11-25 | FROZEN_2026_11_29: master 62bf6292, master report e6d5a251, nationality comparison 2455d441, era comparison 4103fbae, stage3_composer_master_r3.py e7f1db3c, bias_nationality_comparison_r3.py 6ebcbc3f, bias_era_comparison.py cefff475 | these frozen files were rewritten |
| bias_nationality_merged.py | 71 | EXPECTED MAESTRO (44, 44, 0, 0) | (43, 43, 0, 0) | Paganini removed |
| bias_nationality_merged.py | 72 | EXPECTED MAPS (18, 18, 0, 0) | (24, 21, 2, 1) | br and bk |
| bias_era_periods.py | 49 | PERSONS b06ba8c3, MASTER acaf0568 | 5d208200, 62bf6292 | inputs rewritten |
| bias_era_sources.py | 67 | PERSONS b06ba8c3, MASTER acaf0568 | 5d208200, 62bf6292 | inputs rewritten |
| bias_era_sources.py | 85 | EXPECTED_MB_BIRTH MAESTRO 44 | 43 | Paganini removed |
| make_results_tables.py | 59 to 61 | NM 894afda6, PERSONS b06ba8c3, ERA 81199dc0, NCR3 00b345ac | c98a20e8, 5d208200, 4103fbae, 2455d441 | inputs rewritten |
| make_results_tables.py | 74 | MASTER acaf0568 | 62bf6292 | master rewritten |
| make_results_tables.py | 84 | ERA_PERIODS 6ca629d8 | 00ecbc60 | rewritten |
| make_results_tables.py | 429 | SMD and MAPS read from reports, MAPS denominator 18 | SMD only; MAPS computed | decision 8 |
| make_results_tables.py | 510 | 19th-century check (2239, 2900, 28, 44) | (2239, 2900, 28, 43) | MAESTRO with a birth year 43 |
| make_results_tables.py | 654 | MAESTRO outside Europe expected "15.1" | "14.7" | 43 composers |

Other code changes:

- bias_new_corpora.py: MAPS_PREFIX br and bk, lines 68 to 91.
- bias_nationality_merged.py: br and bk entries, IMSLP key route, report sentences in English.
- bias_era_periods.py: IMSLP key route for br and bk.
- make_results_tables.py: decision 8 (section 3) and the table 1 notes.
- external/sources_2026-11-29/scripts/fetch.py: hosts and the notes column.

## 7. Output files

The order of the runs was:

1. stage1_composer_alignment.py
2. stage2_work_alignment.py
3. stage3_composer_master_r3.py
4. bias_nationality_comparison_r3.py
5. bias_era_comparison.py
6. bias_nationality_merged.py
7. bias_era_periods.py
8. make_results_tables.py
9. bias_era_sources.py

bias_era_sources.py ran last because it checks its region counts against results/table8_regions.csv. Each script was first run with its outputs in a temporary folder and compared.

Changed (SHA-256, first 8, before and after):

| File | Before | After |
|---|---|---|
| out/stage1_composer/composer_map_maestro.csv | 2cf9fb74 | e324c988 |
| out/stage1_composer/composer_overrides_log.csv | e45c723b | 5eb12102 |
| out/stage1_composer/composer_report.md | cb90eab2 | 9fe183df |
| out/stage1_composer/maestro_composer_review.csv | 792cafcb | 0cbb0ba5 |
| out/stage1_composer/maestro_composite_review.csv | ebd92e06 | 93332ded |
| out/stage1_composer/maestro_composite_roles.csv | 4d1ec999 | ed269a45 |
| out/stage2_work/maestro_aligned.csv | 3b5eb575 | 3a39e44b |
| out/stage2_work/stage2_maestro_summary.md | 5318d732 | 9e68926c |
| out/stage2_work/work_candidates_maestro.csv | cf0796bc | 8c723a62 |
| out/stage2_work/work_map_maestro.csv | c8d4f426 | 17698ccd |
| out/stage3_composer_r3/composer_master.csv | acaf0568 | 62bf6292 |
| out/stage3_composer_r3/composer_master_report.md | 9595cdd6 | e6d5a251 |
| out/bias_chapter/nationality_comparison_r3.md | 00b345ac | 2455d441 |
| out/bias_chapter/era_comparison.md | 81199dc0 | 4103fbae |
| out/bias_chapter/nationality_merged.md | 894afda6 | c98a20e8 |
| out/bias_chapter/nationality_merged_persons.csv | b06ba8c3 | 5d208200 |
| out/bias_chapter/era_periods_persons.csv | 6ca629d8 | 00ecbc60 |
| out/bias_chapter/era_sources_coverage.md | 093f7b1e | d14ccd75 |
| results/table1_coverage.csv | dadcdf5f | 9851afc5 |
| results/table2_nationality.csv | cccc75f3 | ccf637e8 |
| results/table4_brazilian_composers.csv | ca6bc231 | 07dc5df2 |
| results/table5_birth_years.csv | 84cad485 | 6da1d961 |
| results/table8_regions.csv | 0a0ab0cd | 1c4d34a0 |
| results/table10_representation.csv | cf65f1e0 | 5f3a6946 |
| results/table13_era_region.csv | d04596df | 6f6f90b6 |
| results/table14_era_adjusted.csv | 025db5e2 | e0172f81 |

Changed inputs and records:

| File | Before | After |
|---|---|---|
| overrides/composer_overrides.csv | 7277cf5b | cfee5e85 |
| overrides/composer_overrides_sources.csv | cd899b3d | fd4dcdea |
| validation/en/maps_prefixes.csv | c3dcdf2b | 3201a044 |
| validation/en/maps_prefixes_sources.csv | 25e23f9b | ef203856 |
| validation/en/README.md | a00d81ba | f18b596f |
| validation/en/maps_br_bk_identification_log.md | (new) | 63db4665 |
| external/sources_2026-11-29/ | (new) | manifest.csv 1ee040ae, mb_queries.json 72d4d0cb, scripts/fetch.py 92ce4b78, scripts/mb_queries.py 45916840, 14 pages |

Changed scripts:

| Script | Before | After |
|---|---|---|
| stage3_composer_master_r3.py | 54a06c2d | e7f1db3c |
| bias_nationality_comparison_r3.py | f71d5bf9 | 6ebcbc3f |
| bias_era_comparison.py | 2e20a47d | cefff475 |
| bias_nationality_merged.py | c630e262 | cf291eb4 |
| bias_new_corpora.py | 8f151532 | f9454930 |
| bias_era_periods.py | 0ab19e38 | 87690683 |
| bias_era_sources.py | 5c8b0b8a | 405a4c54 |
| make_results_tables.py | 247df971 | 2eb47dce |

Rewritten but unchanged:

- out/stage1_composer: composer_map_imslp.csv and composer_map_giantmidi.csv are byte-identical, as are composer_ambiguous_review.csv, composer_artist_without_works_review.csv, composer_review_queue.csv, composer_review_queue_counts.csv, composer_unmatched_candidates.csv and composer_validation.csv.
- out/stage3_composer_r3/composer_not_in_master.csv (428ffa5f).
- results tables 3, 6, 7, 9, 11 and 12.

Not touched: the r3 maps of IMSLP, GiantMIDI and the GiantMIDI-Piano composer list, the PBSCR map and review, the review table, and out/bias_chapter/new_corpora/maps_prefixes.csv (d14619e3).

Other lists: no number of the IMSLP solo piano list, the GiantMIDI candidate list (2026 re-run), the GiantMIDI-Piano composer list, PBSCR, the PBSCR 100-composer list or SMD changed.

- Person-level table: the only differences are the removed MAESTRO row of Paganini and the six added MAPS rows.
- Nationality comparison: from the frozen version of 2026-11-27, sections 1, 4, 6 and appendices A and B are identical, and sections 2, 3, 5 and 7 differ only in MAESTRO cells.
- Era comparison: from section 1 on it differs only in MAESTRO cells.

## 8. Outputs that were not rerun and are now out of date

bias_new_corpora.py and bias_new_corpora_step2.py were not rerun so that the 2026-11-27 record out/bias_chapter/new_corpora/maps_prefixes.csv stays unchanged; their outputs still reflect the 18 assignments.

- **bias_new_corpora.py:**
  - Outputs: out/bias_chapter/new_corpora.md and out/bias_chapter/new_corpora/smd_composers.csv, maps_prefixes.csv and pbscr_composers.csv. They show MAPS with 18 composers, bk and br not counted, and MAESTRO with 44.
  - With the new MAPS_PREFIX the script can no longer be rerun as it is, because its main() expects one composer name per prefix.
- **bias_new_corpora_step2.py:** new_corpora_step2.md (MAPS 18 composers, bk and br "to be checked"). It also expects one name per prefix.
- **stage3_composer_master.py:** the old master, out/stage3_composer/ (MAESTRO columns of Liszt and Paganini).
- **stage3_composer_master_authors2022.py:** out/stage3_composer_authors2022/ (MAESTRO columns).
- **bias_nationality_comparison.py:** out/bias_chapter/nationality_comparison.md (old version; MAESTRO 44).
- **bias_imslp_nationality_full.py:** imslp_nationality_full.md and nationality_accuracy_sample.md (MAESTRO 44 with an IMSLP nationality category).
- **bias_imslp_nationality_2022.py:** imslp_nationality_2022.md (MAESTRO 44 in sections 3.1 to 3.3; table 4 no longer reads its MAESTRO row).
- **bias_risky_matches.py, bias_era_year_mismatch.py, bias_unverified_sample.py:** risky_matches.md, era_year_mismatch.md, unverified_matches_sample.md. They read the MAESTRO map; they were already out of date before this round and must not be rerun (CLAUDE.md section 4).
- **stage1c_summary.py, stage1d_summary.py, stage1c_baseline.py:** historical summaries of stages 1c and 1d, not rerun.
- **Scripts that record the old frozen fingerprints** and would stop if rerun (their content does not involve MAESTRO or MAPS): bias_imslp_nationality_probe.py, bias_wikidata_probe.py, bias_wikidata_birthcheck.py and the scripts that import their lists.

**Figures (not redrawn) that read a changed table:**

- fig1_coverage, fig2_regions_by_corpus and fig3_regions_by_source (table 8);
- fig4_countries_by_corpus (table 2);
- fig5_brazil (table 4: MAESTRO n = 44);
- fig7_birth_years (table 5);
- fig10_representation (table 10).

Each has a PNG and an SVG in results/figures/. fig6, fig8 and fig9 read unchanged tables.

**Lines in the four documents that cite old numbers (not changed in this round):**

| File:line | Old | New |
|---|---|---|
| README.md:12 | 1 of the 44 MAESTRO composers | 1 of the 43 |
| README.md:23 | MAESTRO 44, Europe 95.5, outside 4.5, ratios 0.13 and 0.11 | 43, 95.3, 4.7, 0.14 and 0.12 |
| README.md:25 | MAPS 18 | 23 (shares and "0.00, too few" unchanged) |
| README.md:27 | none of the 26 in MAESTRO; ratios 0.69, 0.14 and 0.11 | 25; 0.69, 0.14 and 0.12 |
| README.md:29 | Horowitz counted in: 0.21 | 0.22 |
| README.md:51 | MAPS: 8 pieces of unknown origin are not counted | all 160 piece codes counted; bk has one unidentified composer |
| README.md:81 to 85 | MAESTRO 44 (denominator, matched, MB nationality, MB birth year, IMSLP categories) | 43 |
| results/README.md:23 | MAPS matched confirmed 2026-11-27 | also br and bk confirmed 2026-11-29 |
| results/README.md:24 | MAPS: 8 pieces (bk, br) not counted | counted |
| results/README.md:25 | table 1 source new_corpora.md (coverage table) | MAESTRO and MAPS from the person-level table |
| results/README.md:48 | table 4 source for MAESTRO: imslp_nationality_2022.md | person-level table (0 of 43) |
| results/README.md:57 | MAPS: new_corpora_step2.md C.5, 8 pieces not counted | person-level and master tables |
| results/README.md:59 | groups the SMD and MAPS reports do not list are left empty | SMD only; every MAPS group is counted |
| results/README.md:99 | MAPS (18) | MAPS (23) |
| results/README.md:142 | Horowitz 0.2140 and 0.2146 | 0.2196 and 0.2203 |
| docs/METHODS.md:42 | 44 MB composers | 43 |
| docs/METHODS.md:44 | MAPS 18 (150 pieces, 249 recording rows) | 24 (158 pieces, 270 recording rows) |
| docs/METHODS.md:57 | eight MAPS pieces (bk, br) could not be assigned and are not counted | assigned on 2026-11-29 |
| docs/METHODS.md:178 | 44 MB composers, 34 by name and 10 by alias; all 44 checked | 43, 33 by name and 10 by alias; Paganini / Liszt credited to Liszt (2026-11-28) |
| docs/METHODS.md:179 | 18 MAPS assignments | 18 (2026-11-27) plus br and bk (2026-11-29) |
| docs/METHODS.md:391 | MAESTRO, SMD and MAPS all have a nationality | MAPS 23 of 24 |
| docs/METHODS.md:491 | none of the 26 Romantic composers of MAESTRO | 25 |
| docs/METHODS.md:492 | MAESTRO 0.07 and 0.11; Horowitz 9.35, 0.2140; 9.32, 0.2146; 0.1327 (2 against 15.07) | 0.07 and 0.12; 9.11, 0.2196; 9.08, 0.2203; 0.1358 (2 against 14.73) |
| docs/METHODS.md:507 | MAESTRO 15.1 expected; SMD and MAPS 11 and 18 | 14.7; 11 and 23 |
| docs/METHODS.md:588 | frozen on 2026-11-27, 23 files | new frozen set archive/frozen_2026-11-29/ |
| docs/METHODS.md:612 | 8 MAPS pieces (21 recording rows) are left out | included; one bk composer unidentified |
| CLAUDE.md:43, 57, 61, 62 | MAESTRO 44 (checked by the author, usable, with a nationality, with an MB birth year) | 43 |
| CLAUDE.md:51, 138, 139, 152, 154 | MAPS 18 composers; bk, br not assigned or not verified | 24; br and bk assigned on 2026-11-29 |
| CLAUDE.md:252 | row 20 (Paganini / Liszt) "no", decision pending | decided 2026-11-28, applied 2026-11-29 |
| CLAUDE.md section 0 | frozen set of 2026-11-27 (23 files) and its fingerprints | archive/frozen_2026-11-29/ (10 of the 23 have new fingerprints) |

Candidate sources were located by web search; every claim in this record cites a page archived under external/ or a query against the local MusicBrainz mirror. The reasoning that led to each source is recorded in validation/en/maps_br_bk_identification_log.md.
