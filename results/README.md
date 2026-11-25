# Results tables

These seven tables summarise the composer-level results of this project: which composers each piano corpus contains, how many of them could be matched to MusicBrainz, their nationality and birth-year distributions, and how the lists were selected. They are written for readers outside the project.

All numbers are copied from existing reports in `out/bias_chapter/` and from the validation tables; no new analysis was done for these tables. The script `make_results_tables.py` (in the repository root) writes them and checks every copied number against its source report; it stops if any number differs. Percentages are rounded directly from the raw fractions to two decimals, and each table gives the counts and the denominator next to each percentage.

## Common terms

- **Lists:** IMSLP solo piano list; GiantMIDI candidate list (2026 re-run); GiantMIDI authors' candidate list (2022); GiantMIDI-Piano composer list (the list of 2,786 composers that the GiantMIDI-Piano authors describe as manually checked); MAESTRO; SMD; MAPS (MUS subset); PBSCR (the full metadata file, and the PBSCR 100-composer list). None of the GiantMIDI lists is the GiantMIDI-Piano corpus itself.
- **Denominator:** composers (composer keys) in the list, after removing non-person names such as "Anonymous" or "Various".
- **Matching to MusicBrainz:** each list was matched to a local MusicBrainz snapshot (2026-11-04) by this project's own rules, with a review table of corrections applied (validation/stage1_r3_review.csv; most corrections were proposed by Claude (in chat) after checking IMSLP and other sources, and approved by the user). Only matches marked usable are counted.
- **MusicBrainz nationality:** the column nationality_approx, derived from the MusicBrainz area of each composer (a country, one of nine kept regions such as England or Flanders, or a city or region lifted to its present-day country).
- **IMSLP nationality categories:** the IMSLP categories under "People by nationality" (for example "Brazilian people"), matched to a list by comparing the composer key with the IMSLP category page name exactly. For the GiantMIDI-Piano composer list, MAESTRO, SMD and MAPS, the match goes through the IMSLP link of the matched MusicBrainz composer where needed.
- **Merged nationality:** MusicBrainz nationality where it exists; otherwise the IMSLP nationality categories mapped to MusicBrainz country names through `validation/imslp_category_map.csv`. Where both exist and disagree, MusicBrainz is used. A composer with several IMSLP categories is split equally between them (1/n), so some counts are fractional.

The mapping table `validation/imslp_category_map.csv` and the classification used in table 7 were judged by Claude (in chat); the user agreed to their use but did not confirm them row by row.

## table1_coverage.csv

Coverage for each of the seven lists: the number of composers (denominator), how many were matched to MusicBrainz, how many have a MusicBrainz nationality, and how many have a nationality once IMSLP nationality categories are added (merged nationality). All percentages use the full denominator, including unmatched composers.

- For SMD, "matched" means suggested MusicBrainz composers, checked by Claude (in chat) and confirmed by the user on 2026-11-25.
- For MAPS, "matched" means the suggested MusicBrainz composers, which Claude (in chat) checked from repertoire knowledge.
- MAPS: 8 pieces of unknown origin (file prefixes bk and br) are not counted.
- Sources: `out/bias_chapter/nationality_merged.md` (summary table) and `out/bias_chapter/new_corpora.md` (coverage table).

## table2_nationality.csv

Nationality distribution for the IMSLP solo piano list, the GiantMIDI candidate list (2026 re-run), the GiantMIDI-Piano composer list, PBSCR (full metadata) and MAESTRO. For each list: the 15 largest nationalities and one Other row.

- Labels are those of the figure grouping: the nine kept MusicBrainz regions are merged into their present-day countries (England, Scotland, Wales and Northern Ireland into United Kingdom; Flanders and Wallonie into Belgium; Québec into Canada; País Vasco and Galicia into Spain). Other labels are unchanged (for example Soviet Union and Czechoslovakia stay separate). This grouping is for figures and talks only; the source reports list the nine regions separately.
- Two shares per row: the merged nationality as a share of composers with a merged nationality, and MusicBrainz nationality alone as a share of composers with a MusicBrainz nationality. MAESTRO composers all have a MusicBrainz nationality, so its two columns are the same.
- Counts in the merged columns are weighted (1/n).
- Source: `out/bias_chapter/nationality_merged.md`, section "图用的分组" (grouping for figures), and the per-list tables in the same report. The Other row is rebuilt from `out/bias_chapter/nationality_merged_persons.csv`; the 15 rebuilt shares per list were checked against the report.

## table3_matching_by_works.csv

Share of composers matched to MusicBrainz, grouped by how many rows each composer has in the list (1, 2-9, 10-99, 100 or more).

- Lists: IMSLP solo piano list (one row is one work) and GiantMIDI candidate list (2026 re-run) (one row is one candidate entry; the re-run has at most 200 rows per composer).
- Denominator: all composers in the group. Matched means usable after review.
- Source: `out/bias_chapter/era_comparison.md`, section 7.

## table4_brazilian_composers.csv

Composers with the IMSLP nationality category "Brazilian people" across the GiantMIDI snapshots. Three kinds of rows:

1. **Share of Brazilian people** in each list (IMSLP solo piano list, GiantMIDI candidate list (2026 re-run), GiantMIDI authors' candidate list (2022), GiantMIDI-Piano composer list, MAESTRO). The count is weighted 1/n and the denominator is the composers with at least one IMSLP nationality category; the column composers_count gives the unweighted number of composers with the category. Source: `out/bias_chapter/imslp_nationality_2022.md`, sections 3.1 to 3.3.
2. **Selection** from the GiantMIDI authors' candidate list (2022) into the GiantMIDI-Piano composer list: for Brazilian people (33 of 190) and for all composers with at least one IMSLP nationality category. The second rate is an upper bound: no report counts it directly, so it divides the number of composers in the GiantMIDI-Piano composer list with a category (2,489, of which 25 were reached through the IMSLP link of the matched MusicBrainz composer) by the number in the 2022 list (14,836). Also: the share of Brazilian people in the 2026 re-run whose key is not in the 2022 list. Source: `out/bias_chapter/imslp_nationality_2022.md`, sections 3.1 and 4; `out/bias_chapter/imslp_nationality_full.md`, section D.
3. **IMSLP composer page creation dates** for two random samples of 40: Brazilian people in the 2026 re-run but not in the 2022 list ("added", 907 composers), and Brazilian people in both lists ("control", 188 composers). The count is the sample size, the denominator is the size of the group, and the columns earliest and latest give the earliest and latest creation date of the composer pages in the sample (UTC). The two ranges do not overlap, but these dates alone cannot establish when the authors collected their data. Source: `out/bias_chapter/imslp_page_dates.md`, sections D.2 and D.3.

## table5_birth_years.csv

Composers by MusicBrainz birth year in 50-year groups, for all seven lists, with two further rows: matched but without a MusicBrainz birth year, and not matched to MusicBrainz. The column percent uses all composers in the list as the denominator, including unmatched ones. The column percent_of_composers_with_birth_year uses only the composers with a MusicBrainz birth year (for example 2,900 in the IMSLP solo piano list) and is empty for the two further rows; for the first four lists it is the same as `out/bias_chapter/era_comparison.md`, section 2.

- IMSLP solo piano list, GiantMIDI candidate list (2026 re-run), GiantMIDI-Piano composer list, MAESTRO: `out/bias_chapter/era_comparison.md`, section 1.
- SMD: `out/bias_chapter/new_corpora.md`, section F.1. MAPS (MUS subset): `out/bias_chapter/new_corpora_step2.md`, section C.5 (8 pieces of unknown origin not counted). PBSCR (full metadata): `out/bias_chapter/new_corpora.md`, section F.3.
- Groups that the SMD, MAPS and PBSCR reports do not list are left empty.

## table6_pbscr_selection.csv

Selection rate into the PBSCR 100-composer list by IMSLP nationality category: composers with the category in the 100-composer list divided by composers with the category in the PBSCR full metadata. Only categories with at least 10 composers in the full metadata are listed; a composer with several categories is counted once in each (unweighted). Two summary rows give the rate for all composers and for composers with at least one IMSLP nationality category.

- The 100-composer list is the authors' `100_class_list.txt` (repository HMC-MIR/PBSCR). IMSLP categories are matched to the decoded PBSCR keys exactly.
- Source: `out/bias_chapter/new_corpora_step2.md`, section E.2e.

## table7_giantmidi_errors.csv

The 130 composers whose nationality in the GiantMIDI-Piano composer list disagrees with their MusicBrainz nationality, classified as error, emigration or birthplace, historical territory, possibly a different person, or uncertain. Count rows give each class (and, for error, high and medium confidence) out of 130; error rows list the 16 composers classified as error, with both nationalities, the confidence and the note.

- The classification was judged by Claude (in chat); 12 rows were checked online on 2026-11-25. The user agreed to its use but did not confirm it row by row.
- Sources: `validation/en/manual_checked_vs_mb_review_r3.csv` (English copy of `validation/manual_checked_vs_mb_review_r3.csv`); counts checked against `out/bias_chapter/nationality_comparison_r3.md`, section 6.1.
