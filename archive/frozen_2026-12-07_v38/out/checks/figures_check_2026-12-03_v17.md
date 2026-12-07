# Figures redrawn in round v17: checks (2026-12-03)

Purpose A. Written by `out/checks/check_figures_2026-12-03_v17.py`. New = `results/figures/`; old = the figures of commit 4c96364 (`out/checks/backup_2026-12-03_v17/results/figures/`).

**Problems found: 0.**


## 1. Values used by the figures against results/

Data files in `out/checks/figure_data_2026-12-03_v17/`. A cell agrees when its text is the same as in the results table at the recorded line and column, and the row belongs to the list named in the label.

| Figure | Cells compared | Of these, list name checked | Values computed by the figure and computed again |
|---|---|---|---|
| fig1_coverage | 24 | 24 | 18 |
| fig2_regions_by_corpus | 54 | 54 | 6 |
| fig3_regions_by_source | 144 | 144 | 0 |
| fig4_countries_by_corpus | 137 | 105 | 4 |
| fig5_brazil | 15 | 15 | 0 |
| fig6_long_tail | 22 | 22 | 4 |
| fig7_birth_years | 120 | 120 | 12 |
| fig8_pbscr_selection | 88 | 0 | 3 |
| fig9_giantmidi_disagreements | 11 | 0 | 9 |
| fig10_representation | 110 | 110 | 0 |
| all | 725 | 594 | 56 |

The four caption counts of figure 9 are read from validation/en/table7_classification_sources.csv by the figure script and compared with the old caption in part 3.

### 1.1 Percentage labels with one decimal

Before = the two-decimal percentage of the table rounded again; now = computed from the counts. The exact value uses the 1/n fractions of the per-composer table in figures 2 and 4. The labels of figure 1 were always computed from counts; figure 5 prints the two decimals of the table, figure 8 prints its reference line with the two decimals of the table, and figure 10 prints the ratio with the two decimals and the expected count with the one decimal of the table, so none of these is rounded twice.

| Figure | Label | Computed from | Exact value | Table | Before | Now | |
|---|---|---|---|---|---|---|---|
| fig2_regions_by_corpus | GiantMIDI-Piano composer table, outside Europe | 100*composers/composers_with_nationality | 21.0692 | 21.07 | 21.1 | 21.1 | same |
| fig2_regions_by_corpus | PBSCR 100, outside Europe | 100*composers/composers_with_nationality | 3.0000 | 3.00 | 3.0 | 3.0 | same |
| fig2_regions_by_corpus | MAESTRO, outside Europe | 100*composers/composers_with_nationality | 4.6512 | 4.65 | 4.7 | 4.7 | same |
| fig2_regions_by_corpus | SMD, outside Europe | 100*composers/composers_with_nationality | 0.0000 | 0.00 | 0.0 | 0.0 | same |
| fig2_regions_by_corpus | MAPS MUS, outside Europe | 100*composers/composers_with_nationality | 0.0000 | 0.00 | 0.0 | 0.0 | same |
| fig2_regions_by_corpus | IMSLP piano list, outside Europe | 100*composers/composers_with_nationality | 34.2478 | 34.25 | 34.2 | 34.2 | same |
| fig4_countries_by_corpus | GiantMIDI-Piano composer table, Germany, merged label | 100*composers_merged/composers_with_nationality_merged | 16.9391 | 16.94 | 16.9 | 16.9 | same |
| fig4_countries_by_corpus | PBSCR 100, Germany, merged label | 100*count/denominator | 33.0000 | 33.0 | 33.0 | 33.0 | same |
| fig4_countries_by_corpus | MAESTRO, Germany, merged label | 100*composers_merged/composers_with_nationality_merged | 18.6047 | 18.6 | 18.6 | 18.6 | same |
| fig4_countries_by_corpus | IMSLP piano list, United States, merged label | 100*composers_merged/composers_with_nationality_merged | 15.9083 | 15.91 | 15.9 | 15.9 | same |
| fig6_long_tail | IMSLP piano list, 1 | 100*matched_to_musicbrainz/composers | 19.2631 | 19.26 | 19.3 | 19.3 | same |
| fig6_long_tail | IMSLP piano list, 100 or more | 100*matched_to_musicbrainz/composers | 67.5676 | 67.57 | 67.6 | 67.6 | same |
| fig6_long_tail | GiantMIDI-Piano candidate list (2026), 1 | 100*matched_to_musicbrainz/composers | 14.6588 | 14.66 | 14.7 | 14.7 | same |
| fig6_long_tail | GiantMIDI-Piano candidate list (2026), 100 or more | 100*matched_to_musicbrainz/composers | 75.0853 | 75.09 | 75.1 | 75.1 | same |
| fig7_birth_years | GiantMIDI-Piano composer table, 1850-1899 | 100*composers/sum of composers | 47.7659 | 47.77 | 47.8 | 47.8 | same |
| fig7_birth_years | PBSCR 100, 1800-1849 | 100*composers/sum of composers | 52.1277 | 52.13 | 52.1 | 52.1 | same |
| fig7_birth_years | MAESTRO, 1800-1849 | 100*composers/sum of composers | 37.2093 | 37.21 | 37.2 | 37.2 | same |
| fig7_birth_years | SMD, 1850-1899 | 100*composers/sum of composers | 36.3636 | 36.36 | 36.4 | 36.4 | same |
| fig7_birth_years | MAPS MUS, 1800-1849 | 100*composers/sum of composers | 57.1429 | 57.14 | 57.1 | 57.1 | same |
| fig7_birth_years | IMSLP piano list, 1850-1899 | 100*composers/sum of composers | 50.6032 | 50.6 | 50.6 | 50.6 | same |
| fig8_pbscr_selection | Hungarian people | 100*composers_in_pbscr_100/composers_in_pbscr_metadata | 9.3023 | 9.3 | 9.3 | 9.3 | same |
| fig8_pbscr_selection | Russian people | 100*composers_in_pbscr_100/composers_in_pbscr_metadata | 8.8435 | 8.84 | 8.8 | 8.8 | same |
| fig8_pbscr_selection | Austrian people | 100*composers_in_pbscr_100/composers_in_pbscr_metadata | 7.3333 | 7.33 | 7.3 | 7.3 | same |
| fig9_giantmidi_disagreements | error | 100*composers/denominator | 12.3077 | 12.31 | 12.3 | 12.3 | same |
| fig9_giantmidi_disagreements | emigration or birthplace | 100*composers/denominator | 56.9231 | 56.92 | 56.9 | 56.9 | same |
| fig9_giantmidi_disagreements | historical territory | 100*composers/denominator | 23.8462 | 23.85 | 23.9 | 23.8 | CHANGED |
| fig9_giantmidi_disagreements | possibly a different person | 100*composers/denominator | 1.5385 | 1.54 | 1.5 | 1.5 | same |
| fig9_giantmidi_disagreements | uncertain | 100*composers/denominator | 5.3846 | 5.38 | 5.4 | 5.4 | same |

### 1.2 Figure 10: counts with one decimal

The table gives counts with two decimals and the figure prints one. Compared with the exact fractions: all printed counts are the same. Cells whose exact value lies exactly halfway (tie) are printed with Python's rounding (half to even) in both cases.

| Cell | Table | Exact | Printed | |
|---|---|---|---|---|
| GiantMIDI-Piano composer table, Europe, composers | 1979.58 | 1979.5833 | 1979.6 |  |
| GiantMIDI-Piano composer table, Northern America, composers | 360.25 | 360.2500 | 360.2 | tie |
| GiantMIDI-Piano composer table, Latin America and the Caribbean, composers | 91.5 | 91.5000 | 91.5 |  |
| GiantMIDI-Piano composer table, Asia, composers | 49.33 | 49.3333 | 49.3 |  |
| GiantMIDI-Piano composer table, Africa, composers | 1.5 | 1.5000 | 1.5 |  |
| GiantMIDI-Piano composer table, Oceania, composers | 25.83 | 25.8333 | 25.8 |  |
| GiantMIDI-Piano composer table, outside Europe, composers | 528.42 | 528.4167 | 528.4 |  |
| PBSCR 100, Northern America, composers | 2.5 | 2.5000 | 2.5 |  |
| PBSCR 100, Latin America and the Caribbean, composers | 0.5 | 0.5000 | 0.5 |  |

## 2. Tables of v16 against the tables of today (every cell and header)

| Table | Cells | Renamed cells | Other differences | File |
|---|---|---|---|---|
| table1_coverage.csv | 72 | 0 | 0 | identical |
| table2_nationality.csv | 711 | 0 | 0 | identical |
| table3_matching_by_works.csv | 55 | 0 | 0 | identical |
| table4_brazilian_composers.csv | 99 | 3 | 0 | changed |
| table5_birth_years.csv | 582 | 0 | 0 | identical |
| table6_pbscr_selection.csv | 128 | 2 | 0 | changed |
| table7_giantmidi_errors.csv | 240 | 1 | 0 | changed |
| table8_regions.csv | 1183 | 0 | 0 | identical |
| table9_pbscr100.csv | 180 | 0 | 0 | identical |
| table10_representation.csv | 288 | 0 | 0 | identical |
| table11_error_checks.csv | 180 | 0 | 0 | identical |
| table12_wikidata_birthyear.csv | 72 | 0 | 0 | identical |
| table13_era_region.csv | 1140 | 0 | 0 | identical |
| table14_era_adjusted.csv | 189 | 0 | 0 | identical |
| table15_europe_share_by_source.csv | 500 | 0 | 0 | identical |
| table16_outside_europe_by_source.csv | 160 | 0 | 0 | identical |
| table17_romantic_by_source.csv | 150 | 0 | 0 | identical |
| table18_period_share.csv | 441 | 0 | 0 | identical |

| Table | Line | Column | Before | Now |
|---|---|---|---|---|
| table4_brazilian_composers.csv | 8 | note | upper bound: numerator counts all composers of the GiantMIDI-Piano composer table with a category (2,464 by key, 25 through the MusicBrainz IMSLP link), not only those found in the 2022 list | upper bound: numerator counts all composers of the GiantMIDI-Piano composer table with a category (2,464 by key, 25 through the MusicBrainz IMSLP link), not only those found in the authors' 2022 candidate list |
| table4_brazilian_composers.csv | 9 | measure | Brazilian people in the GiantMIDI-Piano candidate list (2026) but not in the 2022 list | Brazilian people in the GiantMIDI-Piano candidate list (2026) but not in the authors' 2022 candidate list |
| table4_brazilian_composers.csv | 10 | list_or_group | added: Brazilian people in the GiantMIDI-Piano candidate list (2026), not in the 2022 list | added: Brazilian people in the GiantMIDI-Piano candidate list (2026), not in the authors' 2022 candidate list |
| table6_pbscr_selection.csv | 1 | composers_in_full_metadata | composers_in_full_metadata | composers_in_pbscr_metadata |
| table6_pbscr_selection.csv | 1 | composers_in_100_composer_list | composers_in_100_composer_list | composers_in_pbscr_100 |
| table7_giantmidi_errors.csv | 1 | nationality_in_giantmidi_piano_composer_list | nationality_in_giantmidi_piano_composer_list | nationality_in_giantmidi_piano_composer_table |

## 3. Old and new drawing

| Figure | PNG size | Non-text elements | Against the old SVG | Text elements old | Text elements new | Numbers in the texts | Text styles | PNG |
|---|---|---|---|---|---|---|---|---|
| fig1_coverage | 2200 x 960 | 46 | identical | 31 | 31 | same | same | identical |
| fig2_regions_by_corpus | 2200 x 960 | 67 | identical | 28 | 28 | same | same | identical |
| fig3_regions_by_source | 2300 x 1639 | 151 | identical | 40 | 40 | same | same | identical |
| fig4_countries_by_corpus | 3400 x 1240 | 190 | identical | 89 | 89 | same | same | identical |
| fig5_brazil | 2200 x 919 | 33 | identical | 22 | 22 | same | same | identical |
| fig6_long_tail | 1900 x 1000 | 39 | identical | 28 | 28 | same | same | identical |
| fig7_birth_years | 3600 x 980 | 231 | identical | 89 | 89 | same | same | identical |
| fig8_pbscr_selection | 1900 x 1800 | 76 | identical | 43 | 43 | same | same | identical |
| fig9_giantmidi_disagreements | 1900 x 860 | 35 | identical | 24 | 24 | the expected label | same | different |
| fig10_representation | 2400 x 919 | 38 | identical | 90 | 90 | same | same | identical |

### 3.1 Texts that changed

| Figure | Version | Text |
|---|---|---|
| fig9_giantmidi_disagreements | old | 31 (23.9%) |
| fig9_giantmidi_disagreements | new | 31 (23.8%) |

## 4. Old list names and "solo" in the SVG copies

Searched: `IMSLP solo piano list`; `GiantMIDI candidate list (2026 re-run)`; `GiantMIDI authors' candidate list (2022)`; `GiantMIDI-Piano composer list`; `PBSCR (full metadata)`; `PBSCR 100-composer list`; `MAPS (MUS subset)`; `candidate list (2022)`; `2026 re-run`; `re-run`; `composer list`; `100-composer`; `full metadata`; `MUS subset`; `2022 list`; `solo` (any case).

| File | Text elements | Old names | solo |
|---|---|---|---|
| fig1_coverage.svg | 31 | none | none |
| fig2_regions_by_corpus.svg | 28 | none | none |
| fig3_regions_by_source.svg | 40 | none | none |
| fig4_countries_by_corpus.svg | 89 | none | none |
| fig5_brazil.svg | 22 | none | none |
| fig6_long_tail.svg | 28 | none | none |
| fig7_birth_years.svg | 89 | none | none |
| fig8_pbscr_selection.svg | 43 | none | none |
| fig9_giantmidi_disagreements.svg | 24 | none | none |
| fig10_representation.svg | 90 | none | none |
