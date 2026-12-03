# Figures redrawn in round v16: checks (2026-12-02)

Purpose A. Written by `out/checks/check_figures_2026-12-02_v16.py`. New = `results/figures/`; old = the figures that the script of commit fad4008 draws from the v13 tables (`out/checks/backup_2026-12-02_v16/old_script_on_v13_tables/`); stored = the figures in `results/figures/` before this round (`out/checks/backup_2026-12-02_v16/results/figures/`).

**Problems found: 0.**


## 1. Values used by the figures against results/

Data files in `out/checks/figure_data_2026-12-02_v16/`. A cell agrees when its text is the same as in the results table at the recorded line and column, and the row belongs to the list named in the label.

| Figure | Cells compared | Of these, list name checked | Values computed by the figure and computed again |
|---|---|---|---|
| fig1_coverage | 24 | 24 | 18 |
| fig2_regions_by_corpus | 54 | 54 | 0 |
| fig3_regions_by_source | 144 | 144 | 0 |
| fig4_countries_by_corpus | 137 | 105 | 0 |
| fig5_brazil | 15 | 15 | 0 |
| fig6_long_tail | 18 | 18 | 0 |
| fig7_birth_years | 120 | 120 | 6 |
| fig8_pbscr_selection | 88 | 0 | 0 |
| fig9_giantmidi_disagreements | 11 | 0 | 4 |
| fig10_representation | 110 | 110 | 0 |
| all | 721 | 590 | 28 |

The four caption counts of figure 9 are read from validation/en/table7_classification_sources.csv by the figure script; they are compared with the old caption in part 2 (numbers in the texts). When each figure is saved, the script also stops unless the bars drawn are the values recorded.

## 2. Old and new drawing

| Figure | PNG size | Non-text elements | Against the old SVG | Text elements old | Text elements new | Numbers in the texts | Text styles |
|---|---|---|---|---|---|---|---|
| fig1_coverage | 2200 x 960 | 46 | identical | 31 | 31 | same | same |
| fig2_regions_by_corpus | 2200 x 960 | 67 | identical | 28 | 28 | same | same |
| fig3_regions_by_source | 2300 x 1639 | 151 | identical | 40 | 40 | same | same |
| fig4_countries_by_corpus | 3400 x 1240 | 190 | identical | 89 | 89 | same | same |
| fig5_brazil | 2200 x 919 | 33 | identical | 22 | 22 | same | same |
| fig6_long_tail | 1900 x 1000 | 39 | identical | 28 | 28 | same | same |
| fig7_birth_years | 3600 x 980 | 231 | identical | 89 | 89 | same | same |
| fig8_pbscr_selection | 1900 x 1800 | 76 | identical | 43 | 43 | same | same |
| fig9_giantmidi_disagreements | 1900 x 860 | 35 | identical | 24 | 24 | same | same |
| fig10_representation | 2400 x 919 | 38 | identical | 90 | 90 | same | same |

The v13 tables against the tables of today (every cell):

| Table | Cells | Renamed cells | Other differences |
|---|---|---|---|
| table1_coverage.csv | 72 | 6 | 0 |
| table2_nationality.csv | 711 | 78 | 0 |
| table3_matching_by_works.csv | 55 | 10 | 0 |
| table4_brazilian_composers.csv | 99 | 12 | 0 |
| table5_birth_years.csv | 582 | 84 | 0 |
| table6_pbscr_selection.csv | 128 | 0 | 0 |
| table7_giantmidi_errors.csv | 240 | 5 | 0 |
| table8_regions.csv | 1183 | 147 | 0 |
| table9_pbscr100.csv | 180 | 0 | 0 |
| table10_representation.csv | 288 | 29 | 0 |
| table11_error_checks.csv | 180 | 12 | 0 |
| table12_wikidata_birthyear.csv | 72 | 8 | 0 |
| table13_era_region.csv | 1140 | 49 | 0 |
| table14_era_adjusted.csv | 189 | 16 | 0 |
| table15_europe_share_by_source.csv | 500 | 21 | 0 |
| table16_outside_europe_by_source.csv | 160 | 12 | 0 |
| table17_romantic_by_source.csv | 150 | 21 | 0 |
| table18_period_share.csv | 441 | 42 | 0 |

The stored figures of before this round against the old script on the v13 tables:

| Figure | PNG | SVG, non-text elements | Numbers in the texts |
|---|---|---|---|
| fig1_coverage | identical | 2 elements differ | same |
| fig2_regions_by_corpus | identical | identical | same |
| fig3_regions_by_source | identical | identical | same |
| fig4_countries_by_corpus | identical | identical | same |
| fig5_brazil | identical | identical | same |
| fig6_long_tail | identical | 2 elements differ | same |
| fig7_birth_years | identical | identical | same |
| fig8_pbscr_selection | identical | identical | same |
| fig9_giantmidi_disagreements | identical | identical | same |
| fig10_representation | identical | identical | same |

The stored SVG files of figures 1 and 6 were drawn before the reversal of the Wesly rejects (2026-11-30, commit 0aaca5d; one composer more: figure 1 reference bar 2,830 -> 2,831 of 10,485; figure 6 group 2-9, 1,382 -> 1,383 and 3,578 -> 3,579). In that round a figure was copied to results/figures/ only when its PNG changed. The tables had the new numbers since then; only the two SVG files did not. No number printed in a figure changes.

## 3. Texts that changed

| Figure | Version | Text |
|---|---|---|
| fig1_coverage | old | GiantMIDI-Piano composer list  (n = 2,783) |
| fig1_coverage | old | PBSCR 100-composer list  (n = 100) |
| fig1_coverage | old | MAPS (MUS subset)  (n = 24) |
| fig1_coverage | old | IMSLP solo piano list (reference)  (n = 10,485) |
| fig1_coverage | new | GiantMIDI-Piano composer table  (n = 2,783) |
| fig1_coverage | new | PBSCR 100  (n = 100) |
| fig1_coverage | new | MAPS MUS  (n = 24) |
| fig1_coverage | new | IMSLP piano list, the reference  (n = 10,485) |
| fig2_regions_by_corpus | old | GiantMIDI-Piano composer list  2,508 / 2,783 |
| fig2_regions_by_corpus | old | PBSCR 100-composer list  100 / 100 |
| fig2_regions_by_corpus | old | MAPS (MUS subset)  23 / 24 |
| fig2_regions_by_corpus | old | IMSLP solo piano list (reference)  8,329 / 10,485 |
| fig2_regions_by_corpus | new | GiantMIDI-Piano composer table  2,508 / 2,783 |
| fig2_regions_by_corpus | new | PBSCR 100  100 / 100 |
| fig2_regions_by_corpus | new | MAPS MUS  23 / 24 |
| fig2_regions_by_corpus | new | IMSLP piano list, the reference  8,329 / 10,485 |
| fig3_regions_by_source | old | GiantMIDI-Piano composer list |
| fig3_regions_by_source | old | PBSCR 100-composer list |
| fig3_regions_by_source | old | MAPS (MUS subset) |
| fig3_regions_by_source | old | IMSLP solo piano list (reference) |
| fig3_regions_by_source | new | GiantMIDI-Piano composer table |
| fig3_regions_by_source | new | PBSCR 100 |
| fig3_regions_by_source | new | MAPS MUS |
| fig3_regions_by_source | new | IMSLP piano list, the reference |
| fig4_countries_by_corpus | old | GiantMIDI-Piano composer list |
| fig4_countries_by_corpus | old | PBSCR 100-composer list |
| fig4_countries_by_corpus | old | IMSLP solo piano list (reference) |
| fig4_countries_by_corpus | new | GiantMIDI-Piano composer table |
| fig4_countries_by_corpus | new | PBSCR 100 |
| fig4_countries_by_corpus | new | IMSLP piano list, the reference |
| fig5_brazil | old | GiantMIDI authors' candidate list (2022)  (n = 14,836) |
| fig5_brazil | old | GiantMIDI-Piano composer list  (n = 2,489) |
| fig5_brazil | old | GiantMIDI candidate list (2026 re-run)  (n = 21,554) |
| fig5_brazil | old | IMSLP solo piano list  (n = 8,300) |
| fig5_brazil | old | MAESTRO  (n = 43) |
| fig5_brazil | new | Authors' 2022 candidate list, n = 14,836 |
| fig5_brazil | new | GiantMIDI-Piano composer table, n = 2,489 |
| fig5_brazil | new | GiantMIDI-Piano candidate list (2026), n = 21,554 |
| fig5_brazil | new | IMSLP piano list, n = 8,300 |
| fig5_brazil | new | MAESTRO, n = 43 |
| fig6_long_tail | old | Rows per composer in the list (composers in each group: IMSLP / GiantMIDI) |
| fig6_long_tail | old | IMSLP solo piano list  (n = 10,485) |
| fig6_long_tail | old | GiantMIDI candidate list (2026 re-run)  (n = 27,386) |
| fig6_long_tail | old | IMSLP solo piano list: one row per work. GiantMIDI candidate list (2026 re-run): one row per candidate entry, at most 200 per composer. |
| fig6_long_tail | new | Rows per composer in the list. Composers in each group: IMSLP piano list / GiantMIDI-Piano candidate list (2026) |
| fig6_long_tail | new | IMSLP piano list, n = 10,485 |
| fig6_long_tail | new | GiantMIDI-Piano candidate list (2026), n = 27,386 |
| fig6_long_tail | new | IMSLP piano list: one row per work. GiantMIDI-Piano candidate list (2026): one row per candidate entry, at most 200 per composer. |
| fig7_birth_years | old | GiantMIDI-Piano composer list |
| fig7_birth_years | old | PBSCR 100-composer list |
| fig7_birth_years | old | MAPS (MUS subset) |
| fig7_birth_years | old | IMSLP solo piano list (reference) |
| fig7_birth_years | new | GiantMIDI-Piano composer table |
| fig7_birth_years | new | PBSCR 100 |
| fig7_birth_years | new | MAPS MUS |
| fig7_birth_years | new | IMSLP piano list, the reference |
| fig8_pbscr_selection | old | % of composers in the category that are in the 100-composer list |
| fig8_pbscr_selection | old | Selection into the PBSCR 100-composer list |
| fig8_pbscr_selection | old | By IMSLP nationality category (categories with at least 10 composers in the PBSCR metadata). Labels: in the 100-composer list / in the full |
| fig8_pbscr_selection | new | % of composers in the category that are in PBSCR 100 |
| fig8_pbscr_selection | new | Selection into PBSCR 100 |
| fig8_pbscr_selection | new | By IMSLP nationality category (categories with at least 10 composers in the PBSCR metadata). Labels: in PBSCR 100 / in the PBSCR |
| fig9_giantmidi_disagreements | old | Nationality disagreements: GiantMIDI-Piano composer list vs MusicBrainz |
| fig9_giantmidi_disagreements | new | Nationality disagreements: GiantMIDI-Piano composer table vs MusicBrainz |
| fig10_representation | old | GiantMIDI-Piano composer list  (n = 2,508) |
| fig10_representation | old | PBSCR 100-composer list  (n = 100) |
| fig10_representation | old | MAPS (MUS subset)  (n = 23) |
| fig10_representation | old | Regional representation relative to the IMSLP solo piano list |
| fig10_representation | old | Region's share in the corpus divided by its share in the IMSLP solo piano list (merged nationality); small text: actual / expected composers if the corpus had the IMSLP shares. |
| fig10_representation | old | Blue: above 1; red: below 1; 'too few': expected count below 5. n = composers with a nationality. Counts can be fractional: a composer with n IMSLP nationality categories counts |
| fig10_representation | old | 1/n in each. |
| fig10_representation | new | GiantMIDI-Piano composer table  (n = 2,508) |
| fig10_representation | new | PBSCR 100  (n = 100) |
| fig10_representation | new | MAPS MUS  (n = 23) |
| fig10_representation | new | Regional representation relative to the IMSLP piano list |
| fig10_representation | new | Region's share in the corpus divided by its share in the IMSLP piano list (merged nationality); small text: actual / expected composers if the corpus had the IMSLP shares. Blue: |
| fig10_representation | new | above 1; red: below 1; 'too few': expected count below 5. n = composers with a nationality. Counts can be fractional: a composer with n IMSLP nationality categories counts 1/n in |
| fig10_representation | new | each. |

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
