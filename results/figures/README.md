# Figures

Each figure is saved as PNG (200 dpi) and SVG. They are drawn by `make_results_figures.py` (repository root), which reads only the tables in `results/`; on the machine where they were made it was run with a Python that has matplotlib (`C:\Users\Symin\miniconda3\python.exe make_results_figures.py`). Wherever corpora and the reference appear together, the order is: GiantMIDI-Piano composer list, PBSCR 100-composer list, MAESTRO, SMD, MAPS (MUS subset), a gap, then the IMSLP solo piano list (reference). Regions are the six UN M49 regions, assigned through `validation/region_map.csv`, which Claude Code wrote and the user has not confirmed row by row.

| Figure | What it shows | Source table |
|---|---|---|
| `fig1_coverage` | Share of composers in each list with a MusicBrainz nationality, with only an IMSLP nationality category, or with neither. | `table8_regions.csv` |
| `fig2_regions_by_corpus` | Merged nationality of each list by world region, with composers with a nationality / all composers on the left and the share outside Europe on the right. | `table8_regions.csv` |
| `fig3_regions_by_source` | The same regions for three nationality sources per list: MusicBrainz only, IMSLP categories only, and merged. | `table8_regions.csv` |
| `fig4_countries_by_corpus` | Top 10 countries (figure grouping) in the GiantMIDI-Piano composer list, the PBSCR 100-composer list, MAESTRO and the IMSLP solo piano list, merged and MusicBrainz only side by side. | `table2_nationality.csv`, `table9_pbscr100.csv` |
| `fig5_brazil` | Share of composers in the IMSLP category Brazilian people in five lists (weighted 1/n). | `table4_brazilian_composers.csv` |
| `fig6_long_tail` | Share matched to MusicBrainz by rows per composer in the IMSLP solo piano list and the GiantMIDI candidate list (2026 re-run). | `table3_matching_by_works.csv` |
| `fig7_birth_years` | MusicBrainz birth years in 50-year groups as a share of composers with a birth year, one panel per list, same vertical axis. | `table5_birth_years.csv` |
| `fig8_pbscr_selection` | Selection rate into the PBSCR 100-composer list by IMSLP nationality category, with the overall rate (2.68%) as a reference line. | `table6_pbscr_selection.csv` |
| `fig9_giantmidi_disagreements` | The 130 nationality disagreements between the GiantMIDI-Piano composer list and MusicBrainz by class (classification judged by Claude (in chat), not confirmed row by row). | `table7_giantmidi_errors.csv` |
| `fig10_representation` | Ratio of each region's share in each corpus to its share in the IMSLP solo piano list; blue above 1, red below 1, on a log scale. The IMSLP solo piano list is not a balanced baseline, and the ratios for SMD and MAPS rest on very few composers. | `table10_representation.csv` |
