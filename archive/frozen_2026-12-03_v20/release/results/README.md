# Results tables

These tables summarise the composer-level results of this project: which composers each piano corpus contains, how many of them could be matched to MusicBrainz, their nationality and birth-year distributions, and how the lists were selected. They are written for readers outside the project.

The numbers in tables 1 to 7 are copied from existing reports in `out/bias_chapter/` and from the validation tables; no new analysis was done for them, except that the PBSCR rows (tables 1, 2, 5) come from PBSCR's own MusicBrainz matching (2026-11-26, see below), and that the MAESTRO and MAPS rows of table 1, the MAESTRO row of table 4 and the MAPS rows of table 5 are counted from the per-composer table and the composer master table since the data change of 2026-11-29 (`out/bias_chapter/data_change_2026-11-29.md`), and the matched counts of the IMSLP piano list (For piano category) and the GiantMIDI-Piano candidate list (re-created 2026) in table 1 since the reversal of the Émile Wesly rejects on 2026-11-30 (checked to differ from `out/bias_chapter/new_corpora.md` by exactly that composer), because the reports they used to be copied from were not rerun. Tables 8 to 10 are computed from the per-composer table and the mapping tables (see "Regions: tables 8 to 10" below), table 11 from the judgement tables, table 12 from the saved Wikidata response, tables 13 and 14 from the per-composer table and the IMSLP period categories, tables 15 to 17 (world regions and era for each nationality source separately) from the same files, and table 18 (period shares of all composers with an IMSLP period category, whatever their nationality) from the IMSLP period categories (see their sections below). The script `make_results_tables.py` (in the repository root) writes all eighteen tables and checks every copied number against its source report; it stops if any number differs. Figures are being redesigned and are not included here. Percentages are rounded directly from the raw fractions to two decimals, and each table gives the counts and the denominator next to each percentage.

## Common terms

- **Lists:** IMSLP piano list (For piano category); GiantMIDI-Piano candidate list (re-created 2026); GiantMIDI-Piano candidate list (authors' 2022 release); GiantMIDI-Piano composer table, the list of 2,786 composers that the GiantMIDI-Piano authors describe as manually checked; MAESTRO v3.0.0; SMD; MAPS MUS part; PBSCR IMSLP piano metadata; PBSCR 100-composer labelled set. In the rest of this file they are called the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the authors' 2022 candidate list, the GiantMIDI-Piano composer table, MAESTRO, SMD, MAPS MUS, the PBSCR metadata and PBSCR 100. None of the GiantMIDI lists is the GiantMIDI-Piano corpus itself. What each list is, its original file and its source are given in the list table at the top of `release/README.md` (written by `make_release.py`) and in `docs/METHODS.md`, section 2.1; the IMSLP piano list is the crawl of IMSLP's category For piano described there, stored under the older file name `raw/imslp_piano_solo.csv`.
- **Denominator:** composers (composer keys) in the list, after removing non-person names such as "Anonymous" or "Various".
- **Matching to MusicBrainz:** each list was matched to a local MusicBrainz snapshot (2026-11-04) by this project's own rules, with a review table of corrections applied (validation/stage1_r3_review.csv; each correction records its reason and its evidence, an IMSLP web address or the report section in which the case was listed; the web addresses were saved on 2026-11-30, after the judgements, see validation/en/web_sources_archive.csv). Only matches marked usable are counted. PBSCR is matched on its own with the same rules (`out/stage1_composer/composer_map_pbscr.csv`, with `validation/pbscr_review.csv` applied; 1,752 of 3,726 keys usable). Three rejects of Émile Wesly (two in the review table, one in the PBSCR review file) were reversed by the author on 2026-11-30 (`validation/en/review_reversals.csv`). The PBSCR numbers in `out/bias_chapter/new_corpora.md` and `new_corpora_step2.md` are from an earlier method that reused the IMSLP and GiantMIDI matches.
- **MusicBrainz nationality:** the column nationality_approx, derived from the MusicBrainz area of each composer (a country, one of nine kept regions such as England or Flanders, or a city or region lifted to its present-day country).
- **IMSLP nationality categories:** the IMSLP categories under "People by nationality" (for example "Brazilian people"), matched to a list by comparing the composer key with the IMSLP category page name exactly. For the GiantMIDI-Piano composer table, MAESTRO, SMD and MAPS, the match goes through the IMSLP link of the matched MusicBrainz composer where needed.
- **Merged nationality:** MusicBrainz nationality where it exists; otherwise the IMSLP nationality categories mapped to MusicBrainz country names through `validation/imslp_category_map.csv`. Where both exist and disagree, MusicBrainz is used. A composer with several IMSLP categories is split equally between them (1/n), so some counts are fractional. Since 2026-12-01 the merged nationality is a supplement and the main regional results are given for each source separately (tables 15 to 17, see below).

Each row of the mapping table `validation/imslp_category_map.csv` records its rule and has a source in `validation/imslp_category_map_sources.csv` (Basque people: rule only). Each row of the classification used in table 7 records its reason, and the facts of the reasons were checked against saved IMSLP and Wikipedia pages (`validation/en/table7_classification_sources.csv`; MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization): 80 rows supported, 49 partly supported, 1 unsourced and none contradicted, after the author's corrections of ten reasons and with place names kept as written and assigned to the country they belong to, with the assignment sourced from the MusicBrainz area hierarchy or the place's Wikipedia article (`validation/en/table7_author_corrections.csv`; `docs/METHODS.md`, section 4.7).

Judgements are described here by their basis (a source, a stated rule, or "no citable source yet"); where the author checked or confirmed a judgement, this is stated with the date (author's decision of 2026-11-30). The notes of tables 1, 7, 11 and 13 were reworded in the same way on 2026-11-30; only those note cells changed.

## table1_coverage.csv

Coverage for each of the seven lists: the number of composers (denominator), how many were matched to MusicBrainz, how many have a MusicBrainz nationality, and how many have a nationality once IMSLP nationality categories are added (merged nationality). All percentages use the full denominator, including unmatched composers.

- For SMD, "matched" means the MusicBrainz composer assigned to each file prefix; each assignment cites the file names and the MusicBrainz entry used (`validation/en/smd_composers.csv`); the assignments were confirmed by the author on 2026-11-25.
- For MAPS, "matched" means the MusicBrainz composers assigned to each piece prefix from the archived piano-midi.de pages (`validation/en/maps_prefixes_sources.csv`), confirmed by the author on 2026-11-27; the file prefixes br (Brahms) and bk (five composers named on the archived piano-midi.de Christmas page) were added and confirmed by the author on 2026-11-29. All 160 MAPS piece codes are counted. MAPS has 24 composers: 22 matched to MusicBrainz, 21 with a MusicBrainz nationality and 23 with a merged nationality; one bk composer (Ferd. Keller) is not identified and has no nationality.
- MAESTRO has 43 composers: the row "Niccolò Paganini / Franz Liszt" is credited to Liszt (author's decision of 2026-11-28).
- Sources: `out/bias_chapter/nationality_merged.md` (summary table) and `out/bias_chapter/new_corpora.md` (coverage table, for SMD); for PBSCR, "matched" is counted from `out/stage1_composer/composer_map_pbscr.csv` with `validation/pbscr_review.csv` applied; for the IMSLP piano list and the GiantMIDI-Piano candidate list (2026), "matched" is counted from `out/bias_chapter/nationality_merged_persons.csv` since 2026-11-30; for MAESTRO and MAPS, all columns are counted from `out/bias_chapter/nationality_merged_persons.csv` and checked against `nationality_merged.md`.

## table2_nationality.csv

Nationality distribution for the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the GiantMIDI-Piano composer table, PBSCR metadata and MAESTRO. For each list: the 15 largest nationalities and one Other row.

- Labels are those of the country grouping: the nine kept MusicBrainz regions are merged into their present-day countries (England, Scotland, Wales and Northern Ireland into United Kingdom; Flanders and Wallonie into Belgium; Québec into Canada; País Vasco and Galicia into Spain). Other labels are unchanged (for example Soviet Union and Czechoslovakia stay separate). This grouping is used in tables 2 and 9 and in talks; the source reports list the nine regions separately.
- Two shares per row: the merged nationality as a share of composers with a merged nationality, and MusicBrainz nationality alone as a share of composers with a MusicBrainz nationality. MAESTRO composers all have a MusicBrainz nationality, so its two columns are the same.
- Counts in the merged columns are weighted (1/n).
- Source: `out/bias_chapter/nationality_merged.md`, the section on the country grouping (its heading is in Chinese), and the per-list tables in the same report. The Other row is rebuilt from `out/bias_chapter/nationality_merged_persons.csv`; the 15 rebuilt shares per list were checked against the report.

## table3_matching_by_works.csv

Share of composers matched to MusicBrainz, grouped by how many rows each composer has in the list (1, 2-9, 10-99, 100 or more).

- Lists: the IMSLP piano list, where one row is one work, and the GiantMIDI-Piano candidate list (2026), where one row is one candidate entry and each composer has at most 200 rows.
- Denominator: all composers in the group. Matched means usable after review.
- Source: `out/bias_chapter/era_comparison.md`, section 7.

## table4_brazilian_composers.csv

Composers with the IMSLP nationality category "Brazilian people" across the GiantMIDI snapshots. Three kinds of rows:

1. **Share of Brazilian people** in each list (IMSLP piano list, GiantMIDI-Piano candidate list (2026), the authors' 2022 candidate list, GiantMIDI-Piano composer table, MAESTRO). The count is weighted 1/n and the denominator is the composers with at least one IMSLP nationality category; the column composers_count gives the unweighted number of composers with the category. Source: `out/bias_chapter/imslp_nationality_2022.md`, sections 3.1 to 3.3; for MAESTRO (0 of 43), the per-composer table `out/bias_chapter/nationality_merged_persons.csv`, because that report still has 44 MAESTRO composers.
2. **Selection** from the authors' 2022 candidate list into the GiantMIDI-Piano composer table: for Brazilian people (33 of 190) and for all composers with at least one IMSLP nationality category. The second rate is an upper bound: no report counts it directly, so it divides the number of composers in the GiantMIDI-Piano composer table with a category (2,489, of which 25 were reached through the IMSLP link of the matched MusicBrainz composer) by the number in the authors' 2022 candidate list (14,836). Also: the share of Brazilian people in the GiantMIDI-Piano candidate list (2026) whose key is not in the authors' 2022 candidate list. Source: `out/bias_chapter/imslp_nationality_2022.md`, sections 3.1 and 4; `out/bias_chapter/imslp_nationality_full.md`, section D.
3. **IMSLP composer page creation dates** for two random samples of 40: Brazilian people in the GiantMIDI-Piano candidate list (2026) but not in the authors' 2022 candidate list ("added", 907 composers), and Brazilian people in both lists ("control", 188 composers). The count is the sample size, the denominator is the size of the group, and the columns earliest and latest give the earliest and latest creation date of the composer pages in the sample (UTC). The two ranges do not overlap, but these dates alone cannot establish when the authors collected their data. Source: `out/bias_chapter/imslp_page_dates.md`, sections D.2 and D.3.

## table5_birth_years.csv

Composers by MusicBrainz birth year in 50-year groups, for all seven lists, with two further rows: matched but without a MusicBrainz birth year, and not matched to MusicBrainz. The column percent uses all composers in the list as the denominator, including unmatched ones. The column percent_of_composers_with_birth_year uses only the composers with a MusicBrainz birth year (for example 2,901 in the IMSLP piano list) and is empty for the two further rows; for the first four lists it is the same as `out/bias_chapter/era_comparison.md`, section 2.

- IMSLP piano list, GiantMIDI-Piano candidate list (2026), GiantMIDI-Piano composer table, MAESTRO: `out/bias_chapter/era_comparison.md`, section 1.
- SMD: `out/bias_chapter/new_corpora.md`, section F.1. MAPS MUS: the MusicBrainz birth years in the composer master table of the 24 composers in `out/bias_chapter/nationality_merged_persons.csv` (21 with a birth year; Leonard, Robert is matched but MusicBrainz has no birth year, and Heller, Max Paul and Ferd. Keller are not matched). PBSCR metadata: MusicBrainz birth years of PBSCR's own matching (`out/stage1_composer/composer_map_pbscr.csv` with `validation/pbscr_review.csv`).
- PBSCR 100: the same matching, for the 100 keys of `100_class_list.txt`. These rows were added on 2026-11-25.
- Groups that the SMD report does not list are left empty; for MAPS and PBSCR every group is counted (0 where there is nobody).

## table6_pbscr_selection.csv

Selection rate into PBSCR 100 by IMSLP nationality category: composers with the category in PBSCR 100 divided by composers with the category in the PBSCR metadata. Only categories with at least 10 composers in the PBSCR metadata are listed; a composer with several categories is counted once in each (unweighted). Two summary rows give the rate for all composers and for composers with at least one IMSLP nationality category.

- The PBSCR authors chose the 100 composers by the total amount of bootleg score data available on IMSLP, then reviewed the ranked list by hand and removed people who are not primarily composers (Jain, Bunn, Pham and Tsai 2024, TISMIR 7(1), section 4.1; quoted in `docs/METHODS.md`, section 3.7).
- PBSCR 100 is the authors' `100_class_list.txt` (repository HMC-MIR/PBSCR). IMSLP categories are matched to the decoded PBSCR keys exactly.
- Source: `out/bias_chapter/new_corpora_step2.md`, section E.2e.

## table7_giantmidi_errors.csv

The 130 composers whose nationality in the GiantMIDI-Piano composer table disagrees with their MusicBrainz nationality, classified as error, emigration or birthplace, historical territory, possibly a different person, or uncertain. Count rows give each class (and, for error, high and medium confidence) out of 130; error rows list the 16 composers classified as error, with both nationalities, the confidence and the note.

- Each row records its reason. The facts in the reasons were checked against saved IMSLP and Wikipedia pages on 2026-11-30 and 2026-12-03 (`validation/en/table7_classification_sources.csv`; summaries of the five rounds in `out/checks/table7_sourcing_2026-11-30.md`, `table7_sourcing_v2_2026-11-30.md` to `table7_sourcing_v4_2026-11-30.md` and `table7_sourcing_v5_2026-12-03.md`, the last giving the current state); MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization. The author corrected ten reasons from the saved pages (`validation/en/table7_author_corrections.csv`) and moved Émile Wesly (row 38) from uncertain to emigration or birthplace; the notes of Alberto Williams and André Messager in this table are written in their corrected form. Place names are assigned to the country they belong to today, from the MusicBrainz area hierarchy or the place's Wikipedia article. Result: 80 rows supported, 49 partly supported, 1 unsourced and none contradicted. Counted over the supported rows only, the classes are error 6, emigration or birthplace 54, historical territory 13, possibly a different person 1, uncertain 6; over the supported and partly supported rows, 16, 73, 31, 2 and 7. In the English Wikipedia pages as archived near 2020-03-01 (Wayback Machine), 8 of the 16 have a category containing the label word ("Use British English ..." for Brahms, Poulenc, Messager and Charles-Ferdinand Lenepveu, "Use American English ..." for Rimsky-Korsakov, "Argentine people of Irish descent" for Alberto Williams, "Deaths from Spanish flu" for Parry, and "The American Cyclopaedia" in a category of Vinzenz Lachner; `docs/METHODS.md`, section 4.7). 12 rows were checked online on 2026-11-25 and changed by the author's decision of that day, but the pages were not saved.
- Sources: `validation/en/manual_checked_vs_mb_review_r3.csv` (English copy of `validation/manual_checked_vs_mb_review_r3.csv`); counts checked against `out/bias_chapter/nationality_comparison_r3.md`, section 6.1.

## Regions: tables 8 to 10

These three tables are computed by `make_results_tables.py` from `out/bias_chapter/nationality_merged_persons.csv` (one row per composer and list), `validation/imslp_category_map.csv`, `validation/region_map.csv` and PBSCR 100 (`raw/pbscr/100_class_list.txt`). Like tables 13 and 14, they are computed rather than copied; their totals are checked against table 1.

- **Regions** are the six UN M49 regions: Europe, Northern America, Latin America and the Caribbean, Asia, Africa, Oceania. "Outside Europe" is the sum of the other five. Each nationality label is assigned to a region by `validation/region_map.csv`, which follows M49 and names the source of each row in `validation/region_map_sources.csv` (for example Türkiye, Georgia, Armenia, Azerbaijan and Cyprus are in Asia, as in M49); labels that are not in M49, such as Soviet Union, Czechoslovakia or the nine kept regions (England and others), are assigned to the region of most of their present-day territory, with a note.
- **Corpora** (in this order): GiantMIDI-Piano composer table, PBSCR 100 (the 100 keys of `100_class_list.txt`, all found in the PBSCR metadata), MAESTRO, SMD, MAPS MUS. Reference: IMSLP piano list. Intermediate lists (tables only): GiantMIDI-Piano candidate list (2026), PBSCR metadata.

## table8_regions.csv

For each list and each of three nationality sources, the number of composers in each region (weighted 1/n when a composer has several labels) and the share. The three sources are: MusicBrainz nationality only; IMSLP nationality categories only (mapped through `validation/imslp_category_map.csv`); and merged (MusicBrainz where it exists, otherwise IMSLP categories). The denominator of each source is the number of composers with a nationality under that source (composers_with_nationality); composers_total is the size of the list.

- Checks: the regions add up to composers_with_nationality; under the merged and the MusicBrainz-only sources, composers_with_nationality equals table 1 for the seven lists in table 1.

## table9_pbscr100.csv

PBSCR 100: coverage (matched to MusicBrainz, with a MusicBrainz nationality, with a merged nationality; denominator 100) and the 15 largest nationalities under the merged source with the country grouping of table 2, plus Other; the last three columns give MusicBrainz nationality alone.

- Check: the matched count equals the PBSCR map. Under MusicBrainz nationality, Germany is 33 of 100 and 6 of 100 are not matched to MusicBrainz; these are the same as with the earlier matching (`out/bias_chapter/new_corpora_step2.md`, section E.2a).

## table10_representation.csv

For each of the five corpora and each region (and outside Europe), the share of the region in the corpus, the share in the IMSLP piano list, and the ratio of the two (merged source; a supplement since 2026-12-01, table 16 gives the outside-Europe ratios for each nationality source). A ratio above 1 means the region has a larger share in the corpus than in the IMSLP piano list. The ratio is empty when the IMSLP share is 0. The column expected_if_like_imslp (2026-11-26) is the number of composers the corpus would have in the region if it had the IMSLP share: composers with a nationality times the unrounded IMSLP share, one decimal. The ratio equals composers divided by this expected count.

- The ratio compares each corpus only with the IMSLP piano list. The IMSLP piano list is not a balanced baseline either: it reflects what IMSLP holds and how its composers are categorised.
- SMD (11 composers with a nationality) and MAPS (23) are very small, so their ratios are unstable; one composer more or less changes them a lot.

## table11_error_checks.csv

Error checks of the matching and of the nationality sources. One row per check and list: size, correct, wrong, cannot judge, other, the error rate in two forms (wrong divided by correct plus wrong; wrong divided by the size) and a 95% Wilson score interval for each, computed in `make_results_tables.py` (function `wilson`). Interval columns are empty where every case was checked (no sample).

- **Random sample of matches whose years cannot be checked** (seed 20261121; 30, 30 and 27 keys): wrong = matched to a different person. Counts from `validation/review_tallies.csv`; only these tallies are recorded, not the judgement of each sampled key, so the rows should not be cited as checked conclusions.
- **Random sample of unmatched composers** (seed 20261118; 100 keys per list): wrong = the composer is in MusicBrainz after all ("yes" or "very likely"), that is a missed match; other = "possible"; correct = judged not to be in MusicBrainz. From `validation/unmatched_audit_judgments.csv`; 7 of its 34 recorded judgements (6 of them "yes" or "very likely") have no citable source yet.
- **Nationality accuracy samples** (IMSLP piano list, seed 20261124; sample 1: composers with all three nationality sources; sample 2: composers with only an IMSLP category): correct = consistent with the country of the main creative period; other = "different standard" (a true but different fact, such as the birthplace). From `validation/nationality_accuracy_judgments.csv`.
- **No row for the 1,459 composers comparable with the GiantMIDI-Piano composer table's own nationality** (removed on 2026-12-03): it was not an error rate, because the 1,329 composers on which the two sides agree were not judged one by one, and there is no row-level record that their matches or nationalities are right (`docs/METHODS.md`, section 5.2). Of the 130 disagreements, the 16 classified as errors were assigned to a side from the notes of the classification (`out/bias_chapter/giantmidi_error_side.csv`): all 16 are errors in the GiantMIDI-Piano composer table, none on the MusicBrainz side; "possibly a different person" (2) and "uncertain" (7) cannot be judged.
- **PBSCR new matches (all 37 checked)**: the 37 matches found only by PBSCR's own matching for keys in neither the IMSLP piano list nor the GiantMIDI-Piano candidate list (2026), all checked online (`validation/pbscr_new_only_judgments.csv`; 35 rows cite web addresses, saved on 2026-11-30 after the judgements in `validation/en/web_sources_archive.csv`, one cites a project source, and for one no source was found): 34 correct, 1 wrong (rejected), 2 cannot judge (kept). Not a sample, so no interval.
- The Wikidata birth-year check is in table 12.
- Each judgement is recorded with its reason, and its source where one exists, in the validation tables; judgements without a citable source are listed in `out/checks/knowledge_labels_2026-11-30.md`. The samples are small; the intervals show how uncertain the rates are. No significance test is made.

## table12_wikidata_birthyear.csv

Birth years from Wikidata compared with the MusicBrainz birth year of each usable match, for the IMSLP piano list and the GiantMIDI-Piano candidate list (2026). A key is linked to a Wikidata item only when the item's IMSLP ID (P839) equals the key; if a key has several Wikidata birth years, the one closest to MusicBrainz is used. "Comparable" means that both sides have a birth year.

- **matches:** all usable matches, or only those not made through an IMSLP link. For matches made through an IMSLP link, MusicBrainz and Wikidata are tied to the same IMSLP page, so their agreement is not independent evidence.
- **stage:** "before review round 4" is copied from `out/bias_chapter/wikidata_birthcheck.md` (sections 1, 1.1 and 1.2); "final" is the output of `bias_wikidata_recount.py` on the final matches (saved Wikidata response, no network).
- The final numbers are not an independent error rate: review round 4 used this check to find wrong matches and removed 10 of them; the 2 of Émile Wesly were reversed by the author on 2026-11-30, because the works show the same person (`validation/en/review_reversals.csv`). Of the 39 matches more than 10 years apart before round 4, 8 are rejected and 31 kept (IMSLP 5, GiantMIDI-Piano candidate list (2026) 26, listed in `out/bias_chapter/wikidata_gap_kept.csv`); no individual judgement is recorded for the 29 kept in round 4.
- A difference of one or two years is usually not a wrong match; the column more_than_10_years_apart is the better sign of one.

## Era: tables 13 and 14

Era is taken from the IMSLP period categories (saved crawl of 2026-11-22), not from birth years, because MusicBrainz birth years are missing for most composers from Latin America and the Caribbean (see `docs/METHODS.md`, section 8.4). The period of each composer is joined in the same way as the IMSLP nationality categories: by the key for the IMSLP piano list, the GiantMIDI-Piano candidate list (2026) and PBSCR, and through the IMSLP link of the matched MusicBrainz composer for MAESTRO, SMD and MAPS (and for the GiantMIDI-Piano composer table when its own name is not an IMSLP page). The periods per composer are in `out/bias_chapter/era_periods_persons.csv`, written by `bias_era_periods.py`. Composers without a period category are left out and not filled in.

## table13_era_region.csv

Composers by IMSLP period and world region for the eight lists (the seven lists of table 1 and PBSCR 100). Only composers with both a merged nationality and an IMSLP period category are counted. The merged nationality is a supplement since 2026-12-01: table 17 gives the Romantic shares for each nationality source, and table 18 the period shares of all composers with a period category.

- Periods: Renaissance or earlier (IMSLP's Ancient, Medieval and Renaissance categories), Baroque, Classical, Romantic, Early 20th century, Modern, and an "all periods" row. The column imslp_range gives IMSLP's own range for each category (https://imslp.org/wiki/Browse_people_by_time_period, checked 2026-11-27); these are style periods assigned by IMSLP editors, and the ranges overlap.
- Weights: a composer with n nationality labels and m period groups counts 1/(n x m) in each combination. composers is the weighted count; share_of_list is the period's share of the list's composers with a nationality and a period; each region has a count and a share of the row; europe_share and outside_europe_share are shares of the row.
- The note of each "all periods" row compares it with the merged rows of table 8 and gives the number left out for lack of a period (IMSLP piano list 16, GiantMIDI-Piano candidate list (2026) 65, GiantMIDI-Piano composer table 13, PBSCR 13, MAESTRO 1: Vladimir Horowitz).

## table14_era_adjusted.csv

For the five corpora and four regions (outside Europe, Latin America and the Caribbean, Northern America, Asia), the actual number of composers against two expected counts from the IMSLP piano list. All counts are weighted and use only composers with a merged nationality and a period (as in table 13). The merged nationality is a supplement since 2026-12-01; table 16 gives the outside-Europe rows for each nationality source.

- expected_overall: the corpus's composers times the IMSLP share of the region.
- expected_era_adjusted: for each period, the corpus's composers in that period times the IMSLP share of the region within that period, added over the periods. It is the number the corpus would have if, period by period, it had the IMSLP piano list's regional shares.
- ratio_overall and ratio_era_adjusted: actual divided by each expected count, from unrounded values; expected counts are given to one decimal. When an expected count is below 5, the ratio is empty and the note says "too few".
- expected_overall differs slightly from expected_if_like_imslp in table 10, because composers without a period are left out on both sides (largest difference: GiantMIDI-Piano composer table, outside Europe, 854.5 against 858.9).
- MAESTRO leaves out Vladimir Horowitz (United States), who has no IMSLP period category, so table 14 has 42 MAESTRO composers and 1 from outside Europe, against 43 and 2 in table 10. Counted in Early 20th century, MAESTRO's era-adjusted outside-Europe ratio would be 0.2196 (2 against 9.1070 expected); counted in Modern, 0.2203 (2 against 9.0804); the overall ratio would be 0.1358 in both cases (2 against 14.7265). These values are computed from the same files and formulas and are not in a table (`docs/METHODS.md`, section 8.4).

## Nationality by source: tables 15 to 17

MusicBrainz nationality and IMSLP nationality categories are two different databases, and the lists draw on them in different proportions: of the 8,329 composers of the IMSLP piano list with a merged nationality, 2,831 have a MusicBrainz nationality and 5,498 only IMSLP categories, while all 43 MAESTRO composers have a MusicBrainz nationality (table 1). By the author's decision of 2026-12-01 the main regional results are therefore given for each source separately, and the merged nationality (tables 8 to 10, 13 and 14) is a supplement. Each of the three tables has three versions:

- **mb**: MusicBrainz nationality only (nationality_approx); one label per composer.
- **imslp**: IMSLP nationality categories only, mapped with `validation/imslp_category_map.csv`; a composer with n categories counts 1/n in each, and categories that map to no nationality are left out.
- **merged**: the merged nationality of tables 8, 10, 13 and 14.

In each version the reference is the IMSLP piano list restricted to its composers with a nationality in that version, so a corpus is always compared with the reference through the same source. Regions are those of `validation/region_map.csv` (see "Regions: tables 8 to 10"); periods are the IMSLP period groups of table 13. `make_results_tables.py` checks every value against `out/checks/nationality_by_source_2026-12-01.md`, each version against table 8, and the merged version also against tables 13 and 14; it stops if any value differs.

## table15_europe_share_by_source.csv

For each of the eight lists (as in table 13) and each version: composers in the list (composers_total), composers with a nationality in that version (persons), the share in Europe and outside Europe, and the count and share of each of the six regions. In the imslp and merged versions the regional counts are weighted 1/n and can be fractional; the shares are of composers_with_nationality. The mb and imslp rows hold the same numbers as the musicbrainz_only and imslp_category_only rows of table 8, one row per version. In the imslp version, composers_with_nationality counts the composers with at least one IMSLP nationality category that maps to a country. It is therefore smaller than the number of composers with any IMSLP nationality category (the denominators of table 4 and the coverage table of the README): 8,292 against 8,300 in the IMSLP piano list (5 composers whose only IMSLP nationality category is Unaffiliated people and 3 whose only one is Other nationality people), 21,535 against 21,554 in the GiantMIDI-Piano candidate list (2026), a difference of 13 and 6 composers of the same two kinds, 2,488 against 2,489 in the GiantMIDI-Piano composer table (1, Unaffiliated people), and equal for MAESTRO, SMD, MAPS MUS and PBSCR. These two categories map to no country (rule 4 of `validation/imslp_category_map.csv`).

## table16_outside_europe_by_source.csv

For the five corpora and each version: composers with a nationality and an IMSLP period category, the same number for the reference, the actual number from outside Europe, the expected counts overall and era-adjusted, and the two ratios, computed as in table 14 but with the reference of the same version. Expected counts are given to one decimal and ratios are computed from unrounded values. When an expected count is below 5, the ratio is empty and the note says "too few". The merged rows equal the outside-Europe rows of table 14. MAESTRO has 42 composers here in every version, because Vladimir Horowitz has no IMSLP period category.

## table17_romantic_by_source.csv

For the eight lists and each version: composers in IMSLP's Romantic period category (weighted 1/(n x m) as in table 13), those from outside Europe, and their share. The merged rows equal the Romantic rows of table 13.

## table18_period_share.csv

For each of the eight lists and each IMSLP period group: the composers with that period (a composer with m period groups counts 1/m in each), their share of all composers of the list with an IMSLP period category, and the denominators (composers with a period, composers in the list, composers without a period). Nationality is not used, because the period distribution does not depend on it (author's decision of 2026-12-01). Table 13 gives the same count among composers with a merged nationality only; `make_results_tables.py` checks that, restricted to those composers, the counts and shares of this table equal table 13, so the two tables differ only in the denominator.
