# Composers by birth-year group, country and region (2026-12-07)

Purpose A (corpus bias analysis). Written by `bias_birthyear_country_2026-12-07.py`; no network, no database. Same scope and definitions as `out/bias_chapter/birthyear_region_2026-12-07.md` (commit `ab6fa72`): birth year from the IMSLP composer page (exact year, c. year and year with ? used; saved answers of `out/bias_chapter/imslp_birthyear_probe_2026-12-07/`), 50-year groups, the MB nationality and the IMSLP nationality categories kept apart (n categories count 1/n each), the nine kept regions merged into their countries as in results/table2 and the figures, regions from `validation/region_map.csv`.

Files written:

- `out/bias_chapter/birthyear_country_2026-12-07_countries.csv`: country level (step B).
- `out/bias_chapter/birthyear_country_2026-12-07_groups.csv`: grouped for the figure (step C).
- `out/bias_chapter/birthyear_country_2026-12-07_colors.csv`: colours and stacking order (step C).
- `out/bias_chapter/birthyear_country_2026-12-07_summary.csv`: checks, selection shares, colour contrast and the ratios by region (step D).

## 1. Check against ab6fa72 (step A)

- The region-level rows of ab6fa72 with the IMSLP composer page as birth-year source (792 rows: 6 lists, 2 nationality sources, 10 birth-year groups and no birth year, 6 regions) were computed again by summing the country level: composers, share_of_row, row_total and missing_birthyear, 3168 cells, all equal.
- The outside-Europe O, E, O/E and interval of ab6fa72 (5 lists, 2 nationality sources) are the sums over the five regions of section 4: 50 cells, all equal.
- MB nationality of all composers by country equals the column composers_musicbrainz_only of results/table2 for the IMSLP piano list, the GiantMIDI-Piano composer table and MAESTRO: 43 cells.
- The reading rules of the IMSLP page pass the 28 test values of the earlier script.

## 2. Country level (step B)

`out/bias_chapter/birthyear_country_2026-12-07_countries.csv`: one row per list, nationality source, birth-year group and country with composers (1218 rows, 92 different labels). share_of_row has the same denominator as the region level: the composers of the list in that birth-year group with a nationality from that source and a birth year. The group "no birth year" is included, with its own total. The column region is the region of the country.

## 3. Grouping and colours for the figure (step C)

### 3.1 Countries shown on their own

Rule: a country is shown on its own if it has at least 2% of the reference (IMSLP piano list, IMSLP nationality categories, composers with a birth year) or at least 5% of the GiantMIDI-Piano composer table, PBSCR 100 or MAESTRO (same nationality source, composers with a birth year). The rule is applied once, with the IMSLP nationality categories, and the grouping is shared by all lists and both nationality sources. 11 countries:

| Country | Region | IMSLP piano list % | GiantMIDI-Piano composer table % | PBSCR 100 % | MAESTRO % | selected by |
|---|---|---|---|---|---|---|
| Germany | Europe | 15.22 | 17.76 | 30.70 | 20.83 | IMSLP piano list; GiantMIDI-Piano composer table; PBSCR 100; MAESTRO |
| France | Europe | 13.21 | 15.82 | 16.41 | 16.07 | IMSLP piano list; GiantMIDI-Piano composer table; PBSCR 100; MAESTRO |
| United Kingdom | Europe | 8.38 | 7.92 | 5.10 | 4.76 | IMSLP piano list; GiantMIDI-Piano composer table; PBSCR 100 |
| Italy | Europe | 4.62 | 7.01 | 3.57 | 5.95 | IMSLP piano list; GiantMIDI-Piano composer table; MAESTRO |
| Poland | Europe | 3.66 | 3.42 | 5.87 | 1.19 | IMSLP piano list; PBSCR 100 |
| Austria | Europe | 3.60 | 3.76 | 7.40 | 13.69 | IMSLP piano list; PBSCR 100; MAESTRO |
| Russia | Europe | 3.57 | 5.13 | 9.78 | 19.05 | IMSLP piano list; GiantMIDI-Piano composer table; PBSCR 100; MAESTRO |
| Spain | Europe | 3.06 | 2.47 | 1.53 | 4.76 | IMSLP piano list |
| Czechia | Europe | 2.45 | 1.82 | 1.53 | 2.38 | IMSLP piano list |
| United States | Northern America | 16.36 | 12.89 | 3.32 | 4.76 | IMSLP piano list; GiantMIDI-Piano composer table |
| Brazil | Latin America and the Caribbean | 4.10 | 1.33 | 0.00 | 0.00 | IMSLP piano list |

The same countries with the MB nationality (shares of the composers with an MB nationality and a birth year):

| Country | IMSLP piano list % | GiantMIDI-Piano composer table % | PBSCR 100 % | MAESTRO % |
|---|---|---|---|---|
| Germany | 15.52 | 16.64 | 34.78 | 19.05 |
| France | 16.35 | 17.70 | 14.13 | 14.29 |
| United Kingdom | 8.57 | 8.72 | 5.43 | 7.14 |
| Italy | 4.63 | 7.53 | 3.26 | 4.76 |
| Poland | 2.68 | 3.04 | 5.43 | 2.38 |
| Austria | 5.21 | 4.49 | 7.61 | 14.29 |
| Russia | 4.27 | 5.09 | 9.78 | 19.05 |
| Spain | 2.21 | 2.64 | 1.09 | 4.76 |
| Czechia | 2.53 | 2.31 | 2.17 | 2.38 |
| United States | 15.05 | 11.49 | 2.17 | 4.76 |
| Brazil | 1.48 | 1.06 | 0.00 | 0.00 |

With the MB nationality instead of the IMSLP categories, the rule would also select: Belgium; and would not select: Brazil. Not used: one grouping for both sources.

### 3.2 Group labels, stacking order and colours

Every other country is put into "Other" plus its region; a region without a country of its own is one item with the region name. Stacking order: regions as listed, inside a region by composers in the reference (IMSLP nationality categories, with a birth year), "Other" last. Colours: one family per region; the first item has the base colour and the following ones are evenly lighter in CIELAB, down to a light tint for the last ("Other" or the region item). Europe has no given base colour: a dark neutral grey is used.

| Order | Group label | Region | Colour |
|---|---|---|---|
| 1 | Germany | Europe | `#262626` |
| 2 | France | Europe | `#393939` |
| 3 | United Kingdom | Europe | `#4C4C4C` |
| 4 | Italy | Europe | `#616161` |
| 5 | Poland | Europe | `#767676` |
| 6 | Austria | Europe | `#8C8C8C` |
| 7 | Russia | Europe | `#A3A3A3` |
| 8 | Spain | Europe | `#BBBBBB` |
| 9 | Czechia | Europe | `#D2D2D2` |
| 10 | Other Europe | Europe | `#EBEBEB` |
| 11 | United States | Northern America | `#0072B2` |
| 12 | Other Northern America | Northern America | `#E1ECFC` |
| 13 | Brazil | Latin America and the Caribbean | `#E69F00` |
| 14 | Other Latin America & Caribbean | Latin America and the Caribbean | `#FFE7CC` |
| 15 | Asia | Asia | `#009E73` |
| 16 | Africa | Africa | `#CC79A7` |
| 17 | Oceania | Oceania | `#56B4E9` |

Smallest colour difference (CIE76 delta E) between adjacent shades of one region:

| Region | shades | smallest delta E |
|---|---|---|
| Europe | 10 | 8.3 |
| Northern America | 2 | 57.2 |
| Latin America and the Caribbean | 2 | 63.9 |
| Asia | 1 | one shade |
| Africa | 1 | one shade |
| Oceania | 1 | one shade |

### 3.3 Grouped long table

`out/bias_chapter/birthyear_country_2026-12-07_groups.csv`: columns list, nationality_source, birth_group, region, group_label, composers, share_of_row, row_total; every group label in every row, zeros included (2040 rows; composers without a birth year are left out, they are in the country table). Of the 120 list, source and birth-group rows, 84 have composers: their shares add up to exactly 100% before rounding (checked with fractions), and the rounded share_of_row values add up to between 99.98 and 100.02. The other 36 rows have no composers (row_total 0, share_of_row empty).

## 4. Expected and observed by region (step D)

For each region outside Europe: O, composers of the list in the region with a birth year; E, the sum over birth-year groups of (composers of the list in the group x share of the region in the same group of the IMSLP piano list, same nationality source); O/E with the exact 95% interval of Ulm (1990), computed with the gamma quantile as in ab6fa72 (for the fractional O of the IMSLP categories the interval is an approximation). E below 5 is computed and marked.

### 4.1 Nationality: MB nationality

| List | Region | O | E | O/E | 95% interval | note |
|---|---|---|---|---|---|---|
| GiantMIDI-Piano composer table | Northern America | 178 | 216.27 | 0.82 | 0.71 to 0.95 |  |
| GiantMIDI-Piano composer table | Latin America and the Caribbean | 50 | 60.59 | 0.83 | 0.61 to 1.09 |  |
| GiantMIDI-Piano composer table | Asia | 16 | 13.36 | 1.20 | 0.68 to 1.95 |  |
| GiantMIDI-Piano composer table | Africa | 0 | 0 |  |  | E = 0, ratio not defined |
| GiantMIDI-Piano composer table | Oceania | 8 | 6.48 | 1.23 | 0.53 to 2.43 |  |
| PBSCR 100 | Northern America | 2 | 9.68 | 0.21 | 0.03 to 0.75 |  |
| PBSCR 100 | Latin America and the Caribbean | 0 | 2.66 | 0.00 | 0.00 to 1.39 | E < 5 |
| PBSCR 100 | Asia | 0 | 0.21 | 0.00 | 0.00 to 17.98 | E < 5 |
| PBSCR 100 | Africa | 0 | 0 |  |  | E = 0, ratio not defined |
| PBSCR 100 | Oceania | 0 | 0.16 | 0.00 | 0.00 to 23.37 | E < 5 |
| MAESTRO | Northern America | 2 | 4.44 | 0.45 | 0.05 to 1.63 | E < 5 |
| MAESTRO | Latin America and the Caribbean | 0 | 1.23 | 0.00 | 0.00 to 3.01 | E < 5 |
| MAESTRO | Asia | 0 | 0.18 | 0.00 | 0.00 to 20.12 | E < 5 |
| MAESTRO | Africa | 0 | 0 |  |  | E = 0, ratio not defined |
| MAESTRO | Oceania | 0 | 0.09 | 0.00 | 0.00 to 42.85 | E < 5 |
| SMD | Northern America | 0 | 1.21 | 0.00 | 0.00 to 3.06 | E < 5 |
| SMD | Latin America and the Caribbean | 0 | 0.34 | 0.00 | 0.00 to 10.85 | E < 5 |
| SMD | Asia | 0 | 0.04 | 0.00 | 0.00 to 98.89 | E < 5 |
| SMD | Africa | 0 | 0 |  |  | E = 0, ratio not defined |
| SMD | Oceania | 0 | 0.03 | 0.00 | 0.00 to 128.56 | E < 5 |
| MAPS MUS | Northern America | 0 | 2.05 | 0.00 | 0.00 to 1.80 | E < 5 |
| MAPS MUS | Latin America and the Caribbean | 0 | 0.55 | 0.00 | 0.00 to 6.65 | E < 5 |
| MAPS MUS | Asia | 0 | 0.04 | 0.00 | 0.00 to 98.89 | E < 5 |
| MAPS MUS | Africa | 0 | 0 |  |  | E = 0, ratio not defined |
| MAPS MUS | Oceania | 0 | 0.03 | 0.00 | 0.00 to 128.56 | E < 5 |

### 4.2 Nationality: IMSLP nationality category

| List | Region | O | E | O/E | 95% interval | note |
|---|---|---|---|---|---|---|
| GiantMIDI-Piano composer table | Northern America | 320.42 | 380.28 | 0.84 | 0.75 to 0.94 |  |
| GiantMIDI-Piano composer table | Latin America and the Caribbean | 90 | 183.66 | 0.49 | 0.39 to 0.60 |  |
| GiantMIDI-Piano composer table | Asia | 43.83 | 43.64 | 1.00 | 0.73 to 1.35 |  |
| GiantMIDI-Piano composer table | Africa | 0.50 | 1.65 | 0.30 | 0.00 to 2.83 | E < 5 |
| GiantMIDI-Piano composer table | Oceania | 20.83 | 18.63 | 1.12 | 0.69 to 1.71 |  |
| PBSCR 100 | Northern America | 3.25 | 11.30 | 0.29 | 0.06 to 0.81 |  |
| PBSCR 100 | Latin America and the Caribbean | 0.50 | 5.19 | 0.10 | 0.00 to 0.90 |  |
| PBSCR 100 | Asia | 0 | 0.36 | 0.00 | 0.00 to 10.24 | E < 5 |
| PBSCR 100 | Africa | 0 | 0.03 | 0.00 | 0.00 to 141.11 | E < 5 |
| PBSCR 100 | Oceania | 0 | 0.40 | 0.00 | 0.00 to 9.34 | E < 5 |
| MAESTRO | Northern America | 2 | 4.71 | 0.43 | 0.05 to 1.54 | E < 5 |
| MAESTRO | Latin America and the Caribbean | 0 | 2.18 | 0.00 | 0.00 to 1.69 | E < 5 |
| MAESTRO | Asia | 0 | 0.24 | 0.00 | 0.00 to 15.47 | E < 5 |
| MAESTRO | Africa | 0 | 0.01 | 0.00 | 0.00 to 361.38 | E < 5 |
| MAESTRO | Oceania | 0.50 | 0.17 | 2.92 | 0.00 to 27.27 | E < 5 |
| SMD | Northern America | 0.50 | 1.28 | 0.39 | 0.00 to 3.66 | E < 5 |
| SMD | Latin America and the Caribbean | 0 | 0.61 | 0.00 | 0.00 to 6.05 | E < 5 |
| SMD | Asia | 0 | 0.05 | 0.00 | 0.00 to 79.36 | E < 5 |
| SMD | Africa | 0 | 0.00 | 0.00 | 0.00 to 1320.72 | E < 5 |
| SMD | Oceania | 0 | 0.05 | 0.00 | 0.00 to 76.99 | E < 5 |
| MAPS MUS | Northern America | 0 | 2.65 | 0.00 | 0.00 to 1.39 | E < 5 |
| MAPS MUS | Latin America and the Caribbean | 0 | 1.23 | 0.00 | 0.00 to 3.01 | E < 5 |
| MAPS MUS | Asia | 0 | 0.08 | 0.00 | 0.00 to 43.53 | E < 5 |
| MAPS MUS | Africa | 0 | 0.01 | 0.00 | 0.00 to 599.93 | E < 5 |
| MAPS MUS | Oceania | 0 | 0.09 | 0.00 | 0.00 to 39.49 | E < 5 |

## 5. Checks

- Section 1 (step A); the grouped table adds up (section 3.3); every label has exactly one group.
- Every number of sections 1 to 4 (437 in all) is a value of one of the four CSV files, apart from the rule constants (2%, 5%, 95%, 1990, 6 lists, 2 sources, 10 groups, 6 regions, 5 lists) and the section numbers.
- Inputs checked by fingerprint: the five inputs of ab6fa72 used here, the saved IMSLP answers (responses.json `fe06fca4`, meta.json `a7ec2854`), the earlier script (`538289ae`), its long CSV (`7eab061e`) and results/table2 (`dd647160`).
