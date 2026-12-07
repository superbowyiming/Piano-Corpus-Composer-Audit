# Composers by birth-year group and world region (2026-12-07)

Purpose A (conference presentation and thesis corpus chapter). New analysis; no existing data, match, results table, release file or outward document was changed. Whether any of it goes into results/ is decided by the author after reading this report.

- Script: bias_birthyear_region_2026-12-07.py (SHA-256 538289ae), analysis run 2026-12-07 18:50 (New Zealand time). The analysis step has no network; the IMSLP pages were fetched before by the same script (section 2).
- Long table with every number of this report: out/bias_chapter/birthyear_region_2026-12-07.csv (column `table`: coverage, distribution, outside_europe, ratio, source_choice, imslp_requests, imslp_page_fields, imslp_page_forms, imslp_page_values, wikidata_multiple_years). Composers whose IMSLP page has a flourished date, a century, a range or other text instead of a birth year: out/bias_chapter/birthyear_region_2026-12-07_not_grouped.csv.
- Inputs (SHA-256, first 8): out/bias_chapter/era_periods_persons.csv d0c140da; out/bias_chapter/nationality_merged_persons.csv 3af7e094; validation/imslp_category_map.csv 76201c4a; validation/region_map.csv ec94acdf; raw/pbscr/100_class_list.txt 600c61ff; out/stage3_composer_r3/composer_master.csv 1c9c6b27; out/bias_chapter/wikidata_probe/main.json e8f72d8c.
- Lists: IMSLP piano list (IMSLP piano list (For piano category), 10,485 composers); GiantMIDI-Piano composer table (GiantMIDI-Piano composer table, 2,783 composers); PBSCR 100 (PBSCR 100-composer labelled set, 100 composers); MAESTRO (MAESTRO v3.0.0, 43 composers); SMD (SMD, 11 composers); MAPS MUS (MAPS MUS part, 24 composers). The IMSLP piano list is the reference.
- Nationality, kept apart as in results/table15 to 17: the MusicBrainz nationality (nationality_approx; one label per composer) and the IMSLP nationality categories (mapped with validation/imslp_category_map.csv; a composer with n mapped categories counts 1/n in each, so counts can be fractional). The nine kept regions (England, Flanders and so on) are merged into their countries, then mapped to the six UN M49 regions with validation/region_map.csv. Only composers with a nationality from the source in question are counted.
- Birth-year sources: (1) IMSLP composer page (section 2); (2) MusicBrainz birth year of the usable match (frozen composer master table, or the reviewed match table of the list), as in results/table5; (3) Wikidata birth year: P569 of the Wikidata items whose IMSLP ID (P839) equals the IMSLP key letter for letter (saved query of 2026-11-20, out/bias_chapter/wikidata_probe/main.json); a key with more than one different Wikidata birth year counts as without one.
- IMSLP key of each composer: the key of out/bias_chapter/era_periods_persons.csv (the join of results/table13): the key itself for the IMSLP list and PBSCR; the split key "Surname, Given" or the single IMSLP link of the MusicBrainz composer for the GiantMIDI-Piano composer table; the single IMSLP link of the MusicBrainz composer for MAESTRO, SMD and MAPS MUS, and for two MAPS MUS composers without one the key from the archived IMSLP category page.
- Birth-year groups: the 50-year groups of results/table5 (before 1600, 1600-1649, 1650-1699, 1700-1749, 1750-1799, 1800-1849, 1850-1899, 1900-1949, 1950-1999, 2000 or later).
- Percentages are rounded half up from the exact fractions.

## 1. Existing tables by birth-year group and region (step A)

Searched in results/ and out/ (read only) for a table that splits composers by birth-year group and by region. None was found:

- results/table5_birth_years.csv: MusicBrainz birth year in 50-year groups for each list; no region.
- results/table13_era_region.csv and table14_era_adjusted.csv: region by IMSLP period category (merged nationality); no birth year.
- results/table15 to table17: region by nationality source; table17 is the Romantic period category only; table18 period shares without region.
- out/bias_chapter/era_sources_coverage.md (2026-12-01; copy out/checks/era_sources_coverage_2026-12-03_v18.md): coverage of the birth-year and era sources (MusicBrainz birth year, IMSLP period category, earliest work year, birth year in the list, Wikidata birth year) by region, merged nationality; its section 3.1 crosses IMSLP period categories with MusicBrainz birth-year groups, without region. Coverage only, no distribution by birth-year group and region.
- out/bias_chapter/era_comparison.md: birth-year groups (MusicBrainz, and the lists' own birth years) by list; no region.
- No output of an analysis by IMSLP period dated 2026-12-06 exists in results/ or out/ (that analysis was not run).

## 2. Birth years on IMSLP composer pages (step B)

- Requests: 222 to https://imslp.org/api.php (action=query, prop=revisions, rvprop=content; up to 50 titles each; at least 1.5 seconds apart; User-Agent `PianoCorpusBiasProbe/0.2 (academic research on classical piano corpus metadata; read-only, one-off probe of IMSLP composer birth years)`), from 2026-12-07T05:36:24+00:00 to 2026-12-07T05:46:03+00:00 (UTC); failed requests 0; meta.json complete: true. Saved in out/bias_chapter/imslp_birthyear_probe_2026-12-07/ (responses.json, meta.json).
- Titles: 11,100 different IMSLP keys of the six lists, all answered: missing 3, ok 11,097.
- Trial (first request, 50 pages drawn at random): out/bias_chapter/imslp_birthyear_probe_2026-12-07/trial.md.

Fields. The pages use the template `{{#fte:person ...}}`. The birth date stands in one of two fields:

- `Born Year` (with `Born Month`, `Born Day`): present on 10,622 pages, filled on 7,552;
- `Birth Date` (free text, an older layout): present on 522 pages, filled on 496;
- both filled: 17 pages, with a different reading on 10 (Brazil, Ernestina Índia do: Born Year `1870`, Birth Date `1870s`; Brymn, James Timothy: Born Year `1881`, Birth Date `1874 or 1881 (5 October)`; Deszczyński, Joseph: Born Year `1781`, Birth Date `1774/81`; Fröhlich, Egmont: Born Year `1837`, Birth Date `1837 or 1845`; Gedike, Fyodor: Born Year `1839`, Birth Date `1839 or 1840`; Giordani, Tommaso: Born Year `1738`, Birth Date `ca.1735`; Gliński, Joachim: Born Year `1853`, Birth Date `1853/54`; Leeflang, Arij: Born Year `1774`, Birth Date `bap. 8 May 1774`; Northrup, Theo Havemager: Born Year `1866`, Birth Date `1865 February 7 or 1866`; Oudshoorn, Anton: Born Year `1833`, Birth Date `1833 or 1840?`);
- `Flourished` (years of activity, not a birth year): filled on 2,578 pages.

Reading rules (nothing is guessed): `Born Year` is read if filled, otherwise `Birth Date`. A value is read as

- exact year: a plain year ("1850"), or a full date with one year ("1850-03-12", "1927.11.08", "12 March 1850", "1738 April 10"); used (a date marked "by" or "bap." is a baptism or a limit, read as other text);
- c. year: "c.", "ca.", "c.a." or "circa" before one year (also with "?" after the year), or "ca." after the year; used, and counted separately;
- year with ?: one year followed by "?" ("1850?"); used, and counted separately (the instructions name only "c."; this form states one year with a doubt, like "c.");
- fl. only: "fl." in the birth field, or an empty birth field and a filled `Flourished`; not put in a group;
- century or decade only ("18th century", "1850s", or the first two digits such as "18" for 18__), range or alternatives ("1850-1851", "1850 or 1851", "before 1850"), other text: not put in a group;
- no birth year: both birth fields and `Flourished` empty or absent, or the birth field only "?" (stated as unknown) and `Flourished` empty.

Forms by list (all composers of the list, with or without a nationality):


| List | composers | exact year | c. year | year with ? | fl. only | century or decade only | range or alternatives | other text | no birth year | page missing | no IMSLP key | used (first three) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IMSLP piano list | 10,485 | 7,026 | 153 | 14 | 2,609 | 35 | 84 | 21 | 542 | 1 | 0 | 7,193 (68.60%) |
| GiantMIDI-Piano composer table | 2,783 | 2,392 | 75 | 3 | 130 | 1 | 33 | 9 | 64 | 2 | 74 | 2,470 (88.75%) |
| PBSCR 100 | 100 | 97 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 98 (98.00%) |
| MAESTRO | 43 | 42 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 42 (97.67%) |
| SMD | 11 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 (100.00%) |
| MAPS MUS | 24 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 23 (95.83%) |

- Values read as c. year in a birth field (212 pages, 136 different values; the 25 most frequent): `ca.1750` 6; `ca.1860` 5; `ca.1740` 5; `ca.1870` 5; `ca.1540` 4; `ca.1820` 4; `ca.1850` 4; `ca.1770` 3; `ca.1784` 3; `ca.1480` 3; `ca.1830` 3; `ca.1500` 3; `ca.1832` 3; `ca.1735` 3; `ca.1840` 3; `ca.1800` 3; `ca.1760` 3; `ca.1810` 3; `ca.1763` 2; `ca.1822` 2; `ca.1778` 2; `ca.1670` 2; `ca.1525` 2; `ca.1885` 2; `ca.1793` 2.
- Values read as year with ? in a birth field (14 pages, 12 different values): `1825?` 2; `1850?` 2; `1882?` 1; `1822?` 1; `1859?` 1; `1867?` 1; `1888?` 1; `1853?` 1; `1830?` 1; `1843?` 1; `1856?` 1; `1812?` 1.
- Values read as fl. only in a birth field (126 pages, 54 different values; the 25 most frequent): `?` 41; `{{fl` 27; `fl.1882` 3; `fl.1880` 2; `fl.1870` 2; `fl.1875` 2; `fl.1881` 2; `fl.1873` 1; `fl.1876` 1; `fl.1858?` 1; `fl.1800s` 1; `fl.1877` 1; `fl.1793` 1; `fl.1892?` 1; `{{fl}}1868` 1; `fl.1884` 1; `fl.1920` 1; `{{fl}}ca.1890` 1; `fl.1908` 1; `fl.1771` 1; `fl.1868` 1; `{{fl}}1886` 1; `fl.1853` 1; `fl.1854` 1; `fl. 1848` 1.
- Values read as century or decade only in a birth field (35 pages, 6 different values): `18` 29; `18??` 2; `19` 1; `17` 1; `17??` 1; `1800s?` 1.
- Values read as range or alternatives in a birth field (92 pages, 90 different values; the 25 most frequent): `1850 or 1851` 2; `1822 or 1823` 2; `1881/2` 1; `1842 or 1854` 1; `16 February 1819 or 1822` 1; `before 1874` 1; `1825 or 6??` 1; `2 January 1845 or 1846` 1; `1814 or 1816` 1; `16 November 1809 or 15 November 1811` 1; `1836 or 31 December 1838` 1; `18 July 1842 or 1848` 1; `1859 or 1864 or 27 May 1867` 1; `10 October 1835 or sometime 1812` 1; `1866 or 1867` 1; `before 1899` 1; `1831 or 1832` 1; `3 April 1859 or 1861` 1; `1810 or 1813` 1; `1815 or 1816` 1; `1821 or 1830` 1; `1836 or 1838` 1; `24 April 1833 or 1834` 1; `5 May or June 1881` 1; `26 or 29 August 1821` 1.
- Values read as other text in a birth field (27 pages, 27 different values; the 25 most frequent): `by 28 January 1740` 1; `by 23 November 1765` 1; `<1996>` 1; `bap. 31 June 1831` 1; `by 21 October 1764` 1; `February 1834 (possibly 1838)` 1; `2 February/2 May 1863` 1; `by 11 October 1771` 1; `Born Month=07` 1; `ca.17 April 1834` 1; `bap. 21 March 1664` 1; `2 December 1809 ?` 1; `ca.18??` 1; `by 25 December 1583` 1; `28 September? 1839` 1; `baptised 24 April 1721` 1; `by 25 April 1690` 1; `2 November 1813?` 1; `by 13 June 1570` 1; `by 28 November 1784` 1; `bap. 2 June 1763` 1; `1850 (?)` 1; `by 7. May 1745` 1; `18..` 1; `by 25 October 1576` 1.
- Exact years: plain year 7,494 pages, full date 17.
- fl. only with an empty birth field and a filled `Flourished`: 2,514 pages.

## 3. Coverage of the three birth-year sources (step C)

Composers with a nationality from the given source, by region (weighted counts), and how many of them have a birth year from each birth-year source (a year that is put in a group; for the IMSLP page: exact, c. and ? years).

### 3.1 Nationality: MB nationality

| List | Region | with nationality | IMSLP composer page | MusicBrainz | Wikidata |
|---|---|---|---|---|---|
| IMSLP piano list | Europe | 2214 | 2162 (97.65%) | 2170 (98.01%) | 1924 (86.90%) |
| IMSLP piano list | Northern America | 448 | 436 (97.32%) | 432 (96.43%) | 317 (70.76%) |
| IMSLP piano list | Latin America and the Caribbean | 121 | 121 (100.00%) | 115 (95.04%) | 66 (54.55%) |
| IMSLP piano list | Asia | 35 | 33 (94.29%) | 34 (97.14%) | 26 (74.29%) |
| IMSLP piano list | Africa | 0 | 0 | 0 | 0 |
| IMSLP piano list | Oceania | 13 | 13 (100.00%) | 12 (92.31%) | 9 (69.23%) |
| IMSLP piano list | all regions | 2831 | 2765 (97.67%) | 2763 (97.60%) | 2342 (82.73%) |
| GiantMIDI-Piano composer table | Europe | 1301 | 1262 (97.00%) | 1291 (99.23%) | 1221 (93.85%) |
| GiantMIDI-Piano composer table | Northern America | 180 | 178 (98.89%) | 176 (97.78%) | 159 (88.33%) |
| GiantMIDI-Piano composer table | Latin America and the Caribbean | 50 | 50 (100.00%) | 49 (98.00%) | 44 (88.00%) |
| GiantMIDI-Piano composer table | Asia | 18 | 16 (88.89%) | 17 (94.44%) | 14 (77.78%) |
| GiantMIDI-Piano composer table | Africa | 0 | 0 | 0 | 0 |
| GiantMIDI-Piano composer table | Oceania | 8 | 8 (100.00%) | 8 (100.00%) | 8 (100.00%) |
| GiantMIDI-Piano composer table | all regions | 1557 | 1514 (97.24%) | 1541 (98.97%) | 1446 (92.87%) |
| PBSCR 100 | Europe | 91 | 90 (98.90%) | 91 (100.00%) | 91 (100.00%) |
| PBSCR 100 | Northern America | 2 | 2 (100.00%) | 2 (100.00%) | 2 (100.00%) |
| PBSCR 100 | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| PBSCR 100 | Asia | 0 | 0 | 0 | 0 |
| PBSCR 100 | Africa | 0 | 0 | 0 | 0 |
| PBSCR 100 | Oceania | 0 | 0 | 0 | 0 |
| PBSCR 100 | all regions | 93 | 92 (98.92%) | 93 (100.00%) | 93 (100.00%) |
| MAESTRO | Europe | 41 | 40 (97.56%) | 41 (100.00%) | 41 (100.00%) |
| MAESTRO | Northern America | 2 | 2 (100.00%) | 2 (100.00%) | 2 (100.00%) |
| MAESTRO | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| MAESTRO | Asia | 0 | 0 | 0 | 0 |
| MAESTRO | Africa | 0 | 0 | 0 | 0 |
| MAESTRO | Oceania | 0 | 0 | 0 | 0 |
| MAESTRO | all regions | 43 | 42 (97.67%) | 43 (100.00%) | 43 (100.00%) |
| SMD | Europe | 11 | 11 (100.00%) | 11 (100.00%) | 11 (100.00%) |
| SMD | Northern America | 0 | 0 | 0 | 0 |
| SMD | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| SMD | Asia | 0 | 0 | 0 | 0 |
| SMD | Africa | 0 | 0 | 0 | 0 |
| SMD | Oceania | 0 | 0 | 0 | 0 |
| SMD | all regions | 11 | 11 (100.00%) | 11 (100.00%) | 11 (100.00%) |
| MAPS MUS | Europe | 21 | 21 (100.00%) | 21 (100.00%) | 21 (100.00%) |
| MAPS MUS | Northern America | 0 | 0 | 0 | 0 |
| MAPS MUS | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| MAPS MUS | Asia | 0 | 0 | 0 | 0 |
| MAPS MUS | Africa | 0 | 0 | 0 | 0 |
| MAPS MUS | Oceania | 0 | 0 | 0 | 0 |
| MAPS MUS | all regions | 21 | 21 (100.00%) | 21 (100.00%) | 21 (100.00%) |

### 3.2 Nationality: IMSLP nationality category

| List | Region | with nationality | IMSLP composer page | MusicBrainz | Wikidata |
|---|---|---|---|---|---|
| IMSLP piano list | Europe | 5473 | 4821 (88.09%) | 2260.67 (41.31%) | 3127.83 (57.15%) |
| IMSLP piano list | Northern America | 1368.67 | 1178.67 (86.12%) | 428.50 (31.31%) | 473.33 (34.58%) |
| IMSLP piano list | Latin America and the Caribbean | 1180.33 | 552.33 (46.79%) | 127.83 (10.83%) | 105.83 (8.97%) |
| IMSLP piano list | Asia | 196.17 | 172.67 (88.02%) | 39.50 (20.14%) | 44.17 (22.51%) |
| IMSLP piano list | Africa | 6 | 5 (83.33%) | 0.50 (8.33%) | 1.50 (25.00%) |
| IMSLP piano list | Oceania | 67.83 | 56.33 (83.05%) | 11 (16.22%) | 19.33 (28.50%) |
| IMSLP piano list | all regions | 8292 | 6786 (81.84%) | 2868 (34.59%) | 3772 (45.49%) |
| GiantMIDI-Piano composer table | Europe | 1968.42 | 1885.42 (95.78%) | 1315.83 (66.85%) | 1607.67 (81.67%) |
| GiantMIDI-Piano composer table | Northern America | 352.92 | 320.42 (90.79%) | 179.17 (50.77%) | 211.17 (59.83%) |
| GiantMIDI-Piano composer table | Latin America and the Caribbean | 92 | 90 (97.83%) | 50.50 (54.89%) | 55 (59.78%) |
| GiantMIDI-Piano composer table | Asia | 48.83 | 43.83 (89.76%) | 17 (34.81%) | 17.33 (35.49%) |
| GiantMIDI-Piano composer table | Africa | 1.50 | 0.50 (33.33%) | 0 (0.00%) | 0 (0.00%) |
| GiantMIDI-Piano composer table | Oceania | 24.33 | 20.83 (85.62%) | 6.50 (26.71%) | 10.83 (44.52%) |
| GiantMIDI-Piano composer table | all regions | 2488 | 2361 (94.90%) | 1569 (63.06%) | 1902 (76.45%) |
| PBSCR 100 | Europe | 96.25 | 94.25 (97.92%) | 91.25 (94.81%) | 95.25 (98.96%) |
| PBSCR 100 | Northern America | 3.25 | 3.25 (100.00%) | 2.75 (84.62%) | 3.25 (100.00%) |
| PBSCR 100 | Latin America and the Caribbean | 0.50 | 0.50 (100.00%) | 0 (0.00%) | 0.50 (100.00%) |
| PBSCR 100 | Asia | 0 | 0 | 0 | 0 |
| PBSCR 100 | Africa | 0 | 0 | 0 | 0 |
| PBSCR 100 | Oceania | 0 | 0 | 0 | 0 |
| PBSCR 100 | all regions | 100 | 98 (98.00%) | 94 (94.00%) | 99 (99.00%) |
| MAESTRO | Europe | 40.50 | 39.50 (97.53%) | 40.50 (100.00%) | 40.50 (100.00%) |
| MAESTRO | Northern America | 2 | 2 (100.00%) | 2 (100.00%) | 2 (100.00%) |
| MAESTRO | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| MAESTRO | Asia | 0 | 0 | 0 | 0 |
| MAESTRO | Africa | 0 | 0 | 0 | 0 |
| MAESTRO | Oceania | 0.50 | 0.50 (100.00%) | 0.50 (100.00%) | 0.50 (100.00%) |
| MAESTRO | all regions | 43 | 42 (97.67%) | 43 (100.00%) | 43 (100.00%) |
| SMD | Europe | 10.50 | 10.50 (100.00%) | 10.50 (100.00%) | 10.50 (100.00%) |
| SMD | Northern America | 0.50 | 0.50 (100.00%) | 0.50 (100.00%) | 0.50 (100.00%) |
| SMD | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| SMD | Asia | 0 | 0 | 0 | 0 |
| SMD | Africa | 0 | 0 | 0 | 0 |
| SMD | Oceania | 0 | 0 | 0 | 0 |
| SMD | all regions | 11 | 11 (100.00%) | 11 (100.00%) | 11 (100.00%) |
| MAPS MUS | Europe | 23 | 23 (100.00%) | 21 (91.30%) | 21 (91.30%) |
| MAPS MUS | Northern America | 0 | 0 | 0 | 0 |
| MAPS MUS | Latin America and the Caribbean | 0 | 0 | 0 | 0 |
| MAPS MUS | Asia | 0 | 0 | 0 | 0 |
| MAPS MUS | Africa | 0 | 0 | 0 | 0 |
| MAPS MUS | Oceania | 0 | 0 | 0 | 0 |
| MAPS MUS | all regions | 23 | 23 (100.00%) | 21 (91.30%) | 21 (91.30%) |

## 4. Main birth-year source

The main birth-year source is chosen for each nationality source from the coverage of the reference list, the IMSLP piano list (section 3). Two measures: coverage over all regions, and evenness, the coverage of the lowest region divided by that of the highest region (regions with at least 5 composers). The source must be first on both, a tie in coverage being broken by evenness; the script stops otherwise. Evenness is a ratio and not the difference between highest and lowest, because the difference is small for a source that is low in every region (MusicBrainz with the IMSLP nationality categories below). With the MB nationality: **IMSLP composer page**. With the IMSLP nationality category: **IMSLP composer page**. The other sources are kept as comparisons (appendix A, and the ratio table in section 6.3).

- Nationality MB nationality (2831 composers of the IMSLP piano list): IMSLP composer page 2765 (97.67%), lowest region 94.29%, evenness 0.9429, difference highest minus lowest 5.71 percentage points; MusicBrainz 2763 (97.60%), lowest region 92.31%, evenness 0.9418, difference highest minus lowest 5.70 percentage points; Wikidata 2342 (82.73%), lowest region 54.55%, evenness 0.6277, difference highest minus lowest 32.36 percentage points.
- Nationality IMSLP nationality category (8292 composers of the IMSLP piano list): IMSLP composer page 6786 (81.84%), lowest region 46.79%, evenness 0.5312, difference highest minus lowest 41.29 percentage points; MusicBrainz 2868 (34.59%), lowest region 8.33%, evenness 0.2017, difference highest minus lowest 32.97 percentage points; Wikidata 3772 (45.49%), lowest region 8.97%, evenness 0.1569, difference highest minus lowest 48.18 percentage points.

- Coverage of Latin America and the Caribbean with the main source, nationality MB nationality: the IMSLP piano list has a birth year for 121 of 121 composers (100.00%), against 97.65% of the composers in Europe.
- Coverage of Latin America and the Caribbean with the main source, nationality IMSLP nationality category: the IMSLP piano list has a birth year for 552.33 of 1180.33 composers (46.79%), against 88.09% of the composers in Europe.

## 5. Distribution by birth-year group and region, main birth-year source (step D)

Counts and shares of the row (the birth-year group). The last row gives the composers with a nationality but without a birth year from this source, by region (not part of the shares).

### 5.1.1 IMSLP piano list, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 10 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 10 |
| 1700-1749 | 95 (98.96%) | 1 (1.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 96 |
| 1750-1799 | 244 (95.31%) | 10 (3.91%) | 2 (0.78%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 256 |
| 1800-1849 | 657 (88.78%) | 66 (8.92%) | 17 (2.30%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 740 |
| 1850-1899 | 986 (70.73%) | 296 (21.23%) | 89 (6.38%) | 13 (0.93%) | 0 (0.00%) | 10 (0.72%) | 1394 |
| 1900-1949 | 106 (63.10%) | 41 (24.40%) | 9 (5.36%) | 12 (7.14%) | 0 (0.00%) | 0 (0.00%) | 168 |
| 1950-1999 | 58 (61.70%) | 21 (22.34%) | 4 (4.26%) | 8 (8.51%) | 0 (0.00%) | 3 (3.19%) | 94 |
| 2000 or later | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| no birth year | 52 | 12 | 0 | 2 | 0 | 0 | 66 |

### 5.1.2 GiantMIDI-Piano composer table, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 61 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 61 |
| 1600-1649 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1650-1699 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 36 |
| 1700-1749 | 52 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 52 |
| 1750-1799 | 129 (99.23%) | 1 (0.77%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 130 |
| 1800-1849 | 379 (92.21%) | 22 (5.35%) | 10 (2.43%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 411 |
| 1850-1899 | 537 (74.48%) | 134 (18.59%) | 36 (4.99%) | 7 (0.97%) | 0 (0.00%) | 7 (0.97%) | 721 |
| 1900-1949 | 26 (59.09%) | 10 (22.73%) | 4 (9.09%) | 4 (9.09%) | 0 (0.00%) | 0 (0.00%) | 44 |
| 1950-1999 | 25 (60.98%) | 10 (24.39%) | 0 (0.00%) | 5 (12.20%) | 0 (0.00%) | 1 (2.44%) | 41 |
| 2000 or later | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| no birth year | 39 | 2 | 0 | 2 | 0 | 0 | 43 |

### 5.1.3 PBSCR 100, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1800-1849 | 48 (97.96%) | 1 (2.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 49 |
| 1850-1899 | 21 (95.45%) | 1 (4.55%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 22 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 1 | 0 | 0 | 0 | 0 | 0 | 1 |

### 5.1.4 MAESTRO, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 11 (91.67%) | 1 (8.33%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1900-1949 | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 1 | 0 | 0 | 0 | 0 | 0 | 1 |

### 5.1.5 SMD, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 5.1.6 MAPS MUS, nationality: MB nationality, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 5.2.1 IMSLP piano list, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 10 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 10 |
| 1700-1749 | 144.50 (98.97%) | 0.50 (0.34%) | 1 (0.68%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 146 |
| 1750-1799 | 526.67 (97.35%) | 10.33 (1.91%) | 3.50 (0.65%) | 0.50 (0.09%) | 0 (0.00%) | 0 (0.00%) | 541 |
| 1800-1849 | 1635.67 (85.46%) | 188.50 (9.85%) | 80 (4.18%) | 3.83 (0.20%) | 0.50 (0.03%) | 5.50 (0.29%) | 1914 |
| 1850-1899 | 1878 (62.89%) | 701.33 (23.49%) | 347 (11.62%) | 28.83 (0.97%) | 1.50 (0.05%) | 29.33 (0.98%) | 2986 |
| 1900-1949 | 207.17 (62.40%) | 69.33 (20.88%) | 24.50 (7.38%) | 28.50 (8.58%) | 0 (0.00%) | 2.50 (0.75%) | 332 |
| 1950-1999 | 370.50 (52.40%) | 153.17 (21.66%) | 85.83 (12.14%) | 76 (10.75%) | 3 (0.42%) | 18.50 (2.62%) | 707 |
| 2000 or later | 42.50 (29.51%) | 55.50 (38.54%) | 10.50 (7.29%) | 35 (24.31%) | 0 (0.00%) | 0.50 (0.35%) | 144 |
| no birth year | 652 | 190 | 628 | 23.50 | 1 | 11.50 | 1506 |

### 5.2.2 GiantMIDI-Piano composer table, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 64 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 64 |
| 1600-1649 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 18 |
| 1650-1699 | 37.50 (98.68%) | 0 (0.00%) | 0.50 (1.32%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 38 |
| 1700-1749 | 58 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 58 |
| 1750-1799 | 169.50 (98.55%) | 2 (1.16%) | 0.50 (0.29%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 172 |
| 1800-1849 | 604.50 (91.45%) | 40.67 (6.15%) | 13.50 (2.04%) | 0.33 (0.05%) | 0 (0.00%) | 2 (0.30%) | 661 |
| 1850-1899 | 764.17 (73.34%) | 210 (20.15%) | 46.50 (4.46%) | 8.50 (0.82%) | 0 (0.00%) | 12.83 (1.23%) | 1042 |
| 1900-1949 | 45 (57.69%) | 18 (23.08%) | 5 (6.41%) | 8.50 (10.90%) | 0 (0.00%) | 1.50 (1.92%) | 78 |
| 1950-1999 | 124.75 (55.44%) | 44.75 (19.89%) | 24 (10.67%) | 26.50 (11.78%) | 0.50 (0.22%) | 4.50 (2.00%) | 225 |
| 2000 or later | 0 (0.00%) | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| no birth year | 83 | 32.50 | 2 | 5 | 1 | 3.50 | 127 |

### 5.2.3 PBSCR 100, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1800-1849 | 50.50 (97.12%) | 1.50 (2.88%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 52 |
| 1850-1899 | 22.75 (91.00%) | 1.75 (7.00%) | 0.50 (2.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 25 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 2 | 0 | 0 | 0 | 0 | 0 | 2 |

### 5.2.4 MAESTRO, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 10 (83.33%) | 1.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0.50 (4.17%) | 12 |
| 1900-1949 | 0.50 (50.00%) | 0.50 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 1 | 0 | 0 | 0 | 0 | 0 | 1 |

### 5.2.5 SMD, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 3.50 (87.50%) | 0.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 5.2.6 MAPS MUS, nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 6. Outside Europe against the reference (step E)

Per birth-year group: composers outside Europe (all regions except Europe) and their share of the group, beside the share of the IMSLP piano list in the same group, with the same nationality source and the same birth-year source. Composers without a birth year are left out.

### 6.1 Nationality: MB nationality, birth year: IMSLP composer page

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 5 | 0 of 61 (0.00%) |  |  |  |  |
| 1600-1649 | 0.00% | 1 | 0 of 17 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 10 | 0 of 36 (0.00%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 1.04% | 96 | 0 of 52 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 4.69% | 256 | 1 of 130 (0.77%) | 0 of 16 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 11.22% | 740 | 32 of 411 (7.79%) | 1 of 49 (2.04%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 29.27% | 1394 | 184 of 721 (25.52%) | 1 of 22 (4.55%) | 1 of 12 (8.33%) | 0 of 4 (0.00%) | 0 of 4 (0.00%) |
| 1900-1949 | 36.90% | 168 | 18 of 44 (40.91%) |  | 1 of 1 (100.00%) |  |  |
| 1950-1999 | 38.30% | 94 | 16 of 41 (39.02%) |  |  |  |  |
| 2000 or later | 100.00% | 1 | 1 of 1 (100.00%) |  |  |  |  |

### 6.2 Nationality: IMSLP nationality category, birth year: IMSLP composer page

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 5 | 0 of 64 (0.00%) |  |  |  |  |
| 1600-1649 | 0.00% | 1 | 0 of 18 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 10 | 0.50 of 38 (1.32%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 1.03% | 146 | 0 of 58 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 2.65% | 541 | 2.50 of 172 (1.45%) | 0 of 16 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 14.54% | 1914 | 56.50 of 661 (8.55%) | 1.50 of 52 (2.88%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 37.11% | 2986 | 277.83 of 1042 (26.66%) | 2.25 of 25 (9.00%) | 2 of 12 (16.67%) | 0.50 of 4 (12.50%) | 0 of 6 (0.00%) |
| 1900-1949 | 37.60% | 332 | 33 of 78 (42.31%) |  | 0.50 of 1 (50.00%) |  |  |
| 1950-1999 | 47.60% | 707 | 100.25 of 225 (44.56%) |  |  |  |  |
| 2000 or later | 70.49% | 144 | 5 of 5 (100.00%) |  |  |  |  |

### 6.3 Ratio adjusted for birth-year group

O: composers outside Europe with a birth year. E = sum over birth-year groups of (composers of the list in the group x share outside Europe of the IMSLP piano list in the group). Ratio O/E with the exact 95% interval of Ulm (1990): lower chi2(2O, 0.025)/(2E), upper chi2(2(O+1), 0.975)/(2E); computed with the gamma quantile, which equals this for a whole O and is also defined for the fractional O of the IMSLP nationality categories (there the interval is an approximation, not exact). E below 5 is computed and marked.

| List | Nationality | Birth year | O | E | O/E | 95% interval | note |
|---|---|---|---|---|---|---|---|
| GiantMIDI-Piano composer table | MB nationality | IMSLP composer page (main) | 252 | 296.70 | 0.85 | 0.75 to 0.96 |  |
| PBSCR 100 | MB nationality | IMSLP composer page (main) | 2 | 12.70 | 0.16 | 0.02 to 0.57 |  |
| MAESTRO | MB nationality | IMSLP composer page (main) | 2 | 5.93 | 0.34 | 0.04 to 1.22 |  |
| SMD | MB nationality | IMSLP composer page (main) | 0 | 1.61 | 0.00 | 0.00 to 2.29 | E < 5 |
| MAPS MUS | MB nationality | IMSLP composer page (main) | 0 | 2.67 | 0.00 | 0.00 to 1.38 | E < 5 |
| GiantMIDI-Piano composer table | MB nationality | MusicBrainz | 250 | 295.14 | 0.85 | 0.75 to 0.96 |  |
| PBSCR 100 | MB nationality | MusicBrainz | 2 | 12.71 | 0.16 | 0.02 to 0.57 |  |
| MAESTRO | MB nationality | MusicBrainz | 2 | 5.90 | 0.34 | 0.04 to 1.23 |  |
| SMD | MB nationality | MusicBrainz | 0 | 1.59 | 0.00 | 0.00 to 2.32 | E < 5 |
| MAPS MUS | MB nationality | MusicBrainz | 0 | 2.67 | 0.00 | 0.00 to 1.38 | E < 5 |
| GiantMIDI-Piano composer table | MB nationality | Wikidata | 225 | 239.37 | 0.94 | 0.82 to 1.07 |  |
| PBSCR 100 | MB nationality | Wikidata | 2 | 11.28 | 0.18 | 0.02 to 0.64 |  |
| MAESTRO | MB nationality | Wikidata | 2 | 5.23 | 0.38 | 0.05 to 1.38 |  |
| SMD | MB nationality | Wikidata | 0 | 1.39 | 0.00 | 0.00 to 2.66 | E < 5 |
| MAPS MUS | MB nationality | Wikidata | 0 | 2.39 | 0.00 | 0.00 to 1.55 | E < 5 |
| GiantMIDI-Piano composer table | IMSLP nationality category | IMSLP composer page (main) | 475.58 | 627.87 | 0.76 | 0.69 to 0.83 |  |
| PBSCR 100 | IMSLP nationality category | IMSLP composer page (main) | 3.75 | 17.27 | 0.22 | 0.06 to 0.57 |  |
| MAESTRO | IMSLP nationality category | IMSLP composer page (main) | 2.50 | 7.31 | 0.34 | 0.06 to 1.10 |  |
| SMD | IMSLP nationality category | IMSLP composer page (main) | 0.50 | 1.98 | 0.25 | 0.00 to 2.36 | E < 5 |
| MAPS MUS | IMSLP nationality category | IMSLP composer page (main) | 0 | 4.06 | 0.00 | 0.00 to 0.91 | E < 5 |
| GiantMIDI-Piano composer table | IMSLP nationality category | MusicBrainz | 253.17 | 293.81 | 0.86 | 0.76 to 0.97 |  |
| PBSCR 100 | IMSLP nationality category | MusicBrainz | 2.75 | 12.01 | 0.23 | 0.04 to 0.70 |  |
| MAESTRO | IMSLP nationality category | MusicBrainz | 2.50 | 5.57 | 0.45 | 0.07 to 1.44 |  |
| SMD | IMSLP nationality category | MusicBrainz | 0.50 | 1.51 | 0.33 | 0.00 to 3.10 | E < 5 |
| MAPS MUS | IMSLP nationality category | MusicBrainz | 0 | 2.44 | 0.00 | 0.00 to 1.51 | E < 5 |
| GiantMIDI-Piano composer table | IMSLP nationality category | Wikidata | 294.33 | 316.16 | 0.93 | 0.83 to 1.04 |  |
| PBSCR 100 | IMSLP nationality category | Wikidata | 3.75 | 11.61 | 0.32 | 0.08 to 0.85 |  |
| MAESTRO | IMSLP nationality category | Wikidata | 2.50 | 5.07 | 0.49 | 0.08 to 1.58 |  |
| SMD | IMSLP nationality category | Wikidata | 0.50 | 1.34 | 0.37 | 0.00 to 3.49 | E < 5 |
| MAPS MUS | IMSLP nationality category | Wikidata | 0 | 2.26 | 0.00 | 0.00 to 1.63 | E < 5 |

## 7. Checks

- Composers with a nationality and their regional counts, both nationality sources, equal results/table15_europe_share_by_source.csv (versions mb and imslp) for the six lists: 72 region cells and 12 composer counts.
- MusicBrainz birth years of all composers of each list, by birth-year group, equal results/table5_birth_years.csv: 60 cells.
- Every IMSLP key of the six lists has a saved answer; the analysis reads only saved files.
- Every number of sections 2 to 6, 8 and appendix A (6,719 in all) is a value of the CSV, apart from constants of the method, examples in the reading rules and a section number (NOT_DATA in the script); every quoted page value with a count is in the CSV column note. The request counts come from meta.json and are copied to the CSV (table imslp_requests).
- The reading rules of section 2 pass 28 test values written into the script (READ_TESTS).
- The exact interval was compared with scipy.stats.chi2 (Python of miniconda, not the project Python) for O in 0, 1, 2.5, 7, 40.33, 300 with E = 10: both bounds agree to 6 decimals.

## 8. Notes

- Wikidata: the saved query has the date value without its precision, so a date stored to the century or decade is read as a single year; keys with more than one different Wikidata birth year (counted as without one): IMSLP piano list 69, GiantMIDI-Piano composer table 39, PBSCR 100 0, MAESTRO 0, SMD 0, MAPS MUS 0.
- MusicBrainz gives a birth year without any "c." mark; the IMSLP page does (section 2).
- The share outside Europe is a share of the composers with a nationality and a birth year from the sources named; how complete each source is differs by region (section 3).
- This report does not use the IMSLP period categories (results/table13, table14, table17, table18).

## Appendix A. Distribution with the other birth-year sources

### Birth year from MusicBrainz, nationality: MB nationality, outside Europe

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 4 | 0 of 72 (0.00%) |  | 0 of 1 (0.00%) |  |  |
| 1600-1649 | 0.00% | 2 | 0 of 17 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 11 | 0 of 37 (0.00%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 1.04% | 96 | 0 of 52 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 4.63% | 259 | 1 of 133 (0.75%) | 0 of 17 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 11.46% | 742 | 33 of 413 (7.99%) | 1 of 49 (2.04%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 28.61% | 1391 | 184 of 732 (25.14%) | 1 of 22 (4.55%) | 1 of 12 (8.33%) | 0 of 4 (0.00%) | 0 of 4 (0.00%) |
| 1900-1949 | 37.65% | 170 | 17 of 44 (38.64%) |  | 1 of 1 (100.00%) |  |  |
| 1950-1999 | 35.29% | 85 | 14 of 40 (35.00%) |  |  |  |  |
| 2000 or later | 100.00% | 3 | 1 of 1 (100.00%) |  |  |  |  |

#### IMSLP piano list, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1600-1649 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1650-1699 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 11 |
| 1700-1749 | 95 (98.96%) | 1 (1.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 96 |
| 1750-1799 | 247 (95.37%) | 10 (3.86%) | 2 (0.77%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 259 |
| 1800-1849 | 657 (88.54%) | 68 (9.16%) | 17 (2.29%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 742 |
| 1850-1899 | 993 (71.39%) | 290 (20.85%) | 85 (6.11%) | 13 (0.93%) | 0 (0.00%) | 10 (0.72%) | 1391 |
| 1900-1949 | 106 (62.35%) | 43 (25.29%) | 9 (5.29%) | 12 (7.06%) | 0 (0.00%) | 0 (0.00%) | 170 |
| 1950-1999 | 55 (64.71%) | 18 (21.18%) | 2 (2.35%) | 8 (9.41%) | 0 (0.00%) | 2 (2.35%) | 85 |
| 2000 or later | 0 (0.00%) | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0 (0.00%) | 0 (0.00%) | 3 |
| no birth year | 44 | 16 | 6 | 1 | 0 | 1 | 68 |

#### GiantMIDI-Piano composer table, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 72 |
| 1600-1649 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1650-1699 | 37 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 37 |
| 1700-1749 | 52 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 52 |
| 1750-1799 | 132 (99.25%) | 1 (0.75%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 133 |
| 1800-1849 | 380 (92.01%) | 23 (5.57%) | 10 (2.42%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 413 |
| 1850-1899 | 548 (74.86%) | 134 (18.31%) | 35 (4.78%) | 8 (1.09%) | 0 (0.00%) | 7 (0.96%) | 732 |
| 1900-1949 | 27 (61.36%) | 9 (20.45%) | 4 (9.09%) | 4 (9.09%) | 0 (0.00%) | 0 (0.00%) | 44 |
| 1950-1999 | 26 (65.00%) | 8 (20.00%) | 0 (0.00%) | 5 (12.50%) | 0 (0.00%) | 1 (2.50%) | 40 |
| 2000 or later | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| no birth year | 10 | 4 | 1 | 1 | 0 | 0 | 16 |

#### PBSCR 100, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1800-1849 | 48 (97.96%) | 1 (2.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 49 |
| 1850-1899 | 21 (95.45%) | 1 (4.55%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 22 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAESTRO, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 11 (91.67%) | 1 (8.33%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1900-1949 | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### SMD, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAPS MUS, birth year from MusicBrainz, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Birth year from Wikidata, nationality: MB nationality, outside Europe

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 5 | 0 of 69 (0.00%) |  | 0 of 1 (0.00%) |  |  |
| 1600-1649 | 0.00% | 2 | 0 of 16 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 11 | 0 of 32 (0.00%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 1.15% | 87 | 0 of 48 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 4.22% | 237 | 1 of 127 (0.79%) | 0 of 17 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 10.62% | 706 | 32 of 402 (7.96%) | 1 of 49 (2.04%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 24.31% | 1156 | 167 of 687 (24.31%) | 1 of 22 (4.55%) | 1 of 12 (8.33%) | 0 of 4 (0.00%) | 0 of 4 (0.00%) |
| 1900-1949 | 37.74% | 106 | 17 of 42 (40.48%) |  | 1 of 1 (100.00%) |  |  |
| 1950-1999 | 34.38% | 32 | 8 of 23 (34.78%) |  |  |  |  |
| 2000 or later |  | 0 |  |  |  |  |  |

#### IMSLP piano list, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1600-1649 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1650-1699 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 11 |
| 1700-1749 | 86 (98.85%) | 1 (1.15%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 87 |
| 1750-1799 | 227 (95.78%) | 10 (4.22%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 237 |
| 1800-1849 | 631 (89.38%) | 61 (8.64%) | 14 (1.98%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 706 |
| 1850-1899 | 875 (75.69%) | 217 (18.77%) | 45 (3.89%) | 11 (0.95%) | 0 (0.00%) | 8 (0.69%) | 1156 |
| 1900-1949 | 66 (62.26%) | 22 (20.75%) | 7 (6.60%) | 11 (10.38%) | 0 (0.00%) | 0 (0.00%) | 106 |
| 1950-1999 | 21 (65.63%) | 6 (18.75%) | 0 (0.00%) | 4 (12.50%) | 0 (0.00%) | 1 (3.13%) | 32 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 290 | 131 | 55 | 9 | 0 | 4 | 489 |

#### GiantMIDI-Piano composer table, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 69 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 69 |
| 1600-1649 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1650-1699 | 32 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 32 |
| 1700-1749 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 48 |
| 1750-1799 | 126 (99.21%) | 1 (0.79%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 127 |
| 1800-1849 | 370 (92.04%) | 22 (5.47%) | 10 (2.49%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 402 |
| 1850-1899 | 520 (75.69%) | 122 (17.76%) | 30 (4.37%) | 8 (1.16%) | 0 (0.00%) | 7 (1.02%) | 687 |
| 1900-1949 | 25 (59.52%) | 9 (21.43%) | 4 (9.52%) | 4 (9.52%) | 0 (0.00%) | 0 (0.00%) | 42 |
| 1950-1999 | 15 (65.22%) | 5 (21.74%) | 0 (0.00%) | 2 (8.70%) | 0 (0.00%) | 1 (4.35%) | 23 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 80 | 21 | 6 | 4 | 0 | 0 | 111 |

#### PBSCR 100, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1800-1849 | 48 (97.96%) | 1 (2.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 49 |
| 1850-1899 | 21 (95.45%) | 1 (4.55%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 22 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAESTRO, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 11 (91.67%) | 1 (8.33%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1900-1949 | 0 (0.00%) | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### SMD, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAPS MUS, birth year from Wikidata, nationality: MB nationality

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Birth year from MusicBrainz, nationality: IMSLP nationality category, outside Europe

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 4 | 0 of 70 (0.00%) |  | 0 of 1 (0.00%) |  |  |
| 1600-1649 | 0.00% | 2 | 0 of 17 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 11 | 0.50 of 37 (1.35%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 0.51% | 99 | 0 of 54 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 3.01% | 260 | 2 of 134 (1.49%) | 0 of 17 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 10.06% | 767 | 31.33 of 422 (7.42%) | 1 of 49 (2.04%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 28.51% | 1449 | 186.33 of 749 (24.88%) | 1.75 of 23 (7.61%) | 2 of 12 (16.67%) | 0.50 of 4 (12.50%) | 0 of 4 (0.00%) |
| 1900-1949 | 38.14% | 177 | 18 of 44 (40.91%) |  | 0.50 of 1 (50.00%) |  |  |
| 1950-1999 | 39.76% | 96 | 15 of 42 (35.71%) |  |  |  |  |
| 2000 or later | 100.00% | 3 |  |  |  |  |  |

#### IMSLP piano list, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1600-1649 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1650-1699 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 11 |
| 1700-1749 | 98.50 (99.49%) | 0.50 (0.51%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 99 |
| 1750-1799 | 252.17 (96.99%) | 6.33 (2.44%) | 1.50 (0.58%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 260 |
| 1800-1849 | 689.83 (89.94%) | 62.33 (8.13%) | 14.83 (1.93%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 767 |
| 1850-1899 | 1035.83 (71.49%) | 294.17 (20.30%) | 98 (6.76%) | 13 (0.90%) | 0 (0.00%) | 8 (0.55%) | 1449 |
| 1900-1949 | 109.50 (61.86%) | 42.50 (24.01%) | 10.50 (5.93%) | 14.50 (8.19%) | 0 (0.00%) | 0 (0.00%) | 177 |
| 1950-1999 | 57.83 (60.24%) | 21.67 (22.57%) | 3 (3.13%) | 10 (10.42%) | 0.50 (0.52%) | 3 (3.13%) | 96 |
| 2000 or later | 0 (0.00%) | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0 (0.00%) | 0 (0.00%) | 3 |
| no birth year | 3212.33 | 940.17 | 1052.50 | 156.67 | 5.50 | 56.83 | 5424 |

#### GiantMIDI-Piano composer table, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 70 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 70 |
| 1600-1649 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1650-1699 | 36.50 (98.65%) | 0 (0.00%) | 0.50 (1.35%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 37 |
| 1700-1749 | 54 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 54 |
| 1750-1799 | 132 (98.51%) | 1.50 (1.12%) | 0.50 (0.37%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 134 |
| 1800-1849 | 390.67 (92.58%) | 21.83 (5.17%) | 9.50 (2.25%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 422 |
| 1850-1899 | 562.67 (75.12%) | 138.33 (18.47%) | 36 (4.81%) | 6.50 (0.87%) | 0 (0.00%) | 5.50 (0.73%) | 749 |
| 1900-1949 | 26 (59.09%) | 9 (20.45%) | 4 (9.09%) | 5 (11.36%) | 0 (0.00%) | 0 (0.00%) | 44 |
| 1950-1999 | 27 (64.29%) | 8.50 (20.24%) | 0 (0.00%) | 5.50 (13.10%) | 0 (0.00%) | 1 (2.38%) | 42 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 652.58 | 173.75 | 41.50 | 31.83 | 1.50 | 17.83 | 919 |

#### PBSCR 100, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1800-1849 | 48 (97.96%) | 1 (2.04%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 49 |
| 1850-1899 | 21.25 (92.39%) | 1.75 (7.61%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 23 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 5 | 0.50 | 0.50 | 0 | 0 | 0 | 6 |

#### MAESTRO, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 10 (83.33%) | 1.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0.50 (4.17%) | 12 |
| 1900-1949 | 0.50 (50.00%) | 0.50 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### SMD, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 3.50 (87.50%) | 0.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAPS MUS, birth year from MusicBrainz, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 2 | 0 | 0 | 0 | 0 | 0 | 2 |

### Birth year from Wikidata, nationality: IMSLP nationality category, outside Europe

| Birth year | IMSLP piano list: outside Europe | IMSLP piano list: composers | GiantMIDI-Piano composer table: outside Europe | PBSCR 100: outside Europe | MAESTRO: outside Europe | SMD: outside Europe | MAPS MUS: outside Europe |
|---|---|---|---|---|---|---|---|
| before 1600 | 0.00% | 5 | 0 of 70 (0.00%) |  | 0 of 1 (0.00%) |  |  |
| 1600-1649 | 0.00% | 2 | 0 of 16 (0.00%) | 0 of 1 (0.00%) |  |  |  |
| 1650-1699 | 0.00% | 11 | 0.50 of 34 (1.47%) | 0 of 3 (0.00%) | 0 of 6 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1700-1749 | 0.43% | 116 | 0 of 53 (0.00%) | 0 of 1 (0.00%) | 0 of 2 (0.00%) | 0 of 1 (0.00%) | 0 of 1 (0.00%) |
| 1750-1799 | 2.11% | 372 | 2 of 154 (1.30%) | 0 of 17 (0.00%) | 0 of 5 (0.00%) | 0 of 2 (0.00%) | 0 of 3 (0.00%) |
| 1800-1849 | 9.95% | 1343 | 45.50 of 594 (7.66%) | 1.50 of 53 (2.83%) | 0 of 16 (0.00%) | 0 of 3 (0.00%) | 0 of 12 (0.00%) |
| 1850-1899 | 24.88% | 1697 | 208.83 of 882 (23.68%) | 2.25 of 24 (9.38%) | 2 of 12 (16.67%) | 0.50 of 4 (12.50%) | 0 of 4 (0.00%) |
| 1900-1949 | 37.42% | 155 | 21.50 of 54 (39.81%) |  | 0.50 of 1 (50.00%) |  |  |
| 1950-1999 | 30.99% | 71 | 16 of 45 (35.56%) |  |  |  |  |
| 2000 or later |  | 0 |  |  |  |  |  |

#### IMSLP piano list, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1600-1649 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1650-1699 | 11 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 11 |
| 1700-1749 | 115.50 (99.57%) | 0.50 (0.43%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 116 |
| 1750-1799 | 364.17 (97.89%) | 7.83 (2.11%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 372 |
| 1800-1849 | 1209.33 (90.05%) | 106 (7.89%) | 21.33 (1.59%) | 2.33 (0.17%) | 0 (0.00%) | 4 (0.30%) | 1343 |
| 1850-1899 | 1274.83 (75.12%) | 322 (18.97%) | 72.50 (4.27%) | 13.83 (0.82%) | 1.50 (0.09%) | 12.33 (0.73%) | 1697 |
| 1900-1949 | 97 (62.58%) | 26.50 (17.10%) | 8 (5.16%) | 21.50 (13.87%) | 0 (0.00%) | 2 (1.29%) | 155 |
| 1950-1999 | 49 (69.01%) | 10.50 (14.79%) | 4 (5.63%) | 6.50 (9.15%) | 0 (0.00%) | 1 (1.41%) | 71 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 2345.17 | 895.33 | 1074.50 | 152 | 4.50 | 48.50 | 4520 |

#### GiantMIDI-Piano composer table, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 70 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 70 |
| 1600-1649 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1650-1699 | 33.50 (98.53%) | 0 (0.00%) | 0.50 (1.47%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 34 |
| 1700-1749 | 53 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 53 |
| 1750-1799 | 152 (98.70%) | 1.50 (0.97%) | 0.50 (0.32%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 154 |
| 1800-1849 | 548.50 (92.34%) | 32.67 (5.50%) | 11.50 (1.94%) | 0.33 (0.06%) | 0 (0.00%) | 1 (0.17%) | 594 |
| 1850-1899 | 673.17 (76.32%) | 158 (17.91%) | 35.50 (4.02%) | 7.50 (0.85%) | 0 (0.00%) | 7.83 (0.89%) | 882 |
| 1900-1949 | 32.50 (60.19%) | 10.50 (19.44%) | 4 (7.41%) | 6 (11.11%) | 0 (0.00%) | 1 (1.85%) | 54 |
| 1950-1999 | 29 (64.44%) | 8.50 (18.89%) | 3 (6.67%) | 3.50 (7.78%) | 0 (0.00%) | 1 (2.22%) | 45 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 360.75 | 141.75 | 37 | 31.50 | 1.50 | 13.50 | 586 |

#### PBSCR 100, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1650-1699 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 17 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 17 |
| 1800-1849 | 51.50 (97.17%) | 1.50 (2.83%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 53 |
| 1850-1899 | 21.75 (90.63%) | 1.75 (7.29%) | 0.50 (2.08%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 24 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 1 | 0 | 0 | 0 | 0 | 0 | 1 |

#### MAESTRO, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 6 |
| 1700-1749 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1750-1799 | 5 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 5 |
| 1800-1849 | 16 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 16 |
| 1850-1899 | 10 (83.33%) | 1.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0.50 (4.17%) | 12 |
| 1900-1949 | 0.50 (50.00%) | 0.50 (50.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### SMD, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 2 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 2 |
| 1800-1849 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1850-1899 | 3.50 (87.50%) | 0.50 (12.50%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### MAPS MUS, birth year from Wikidata, nationality: IMSLP nationality category

| Birth year | Europe | Northern America | Latin America and the Caribbean | Asia | Africa | Oceania | composers |
|---|---|---|---|---|---|---|---|
| before 1600 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1600-1649 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1650-1699 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1700-1749 | 1 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 1 |
| 1750-1799 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 3 |
| 1800-1849 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 12 |
| 1850-1899 | 4 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 0 (0.00%) | 4 |
| 1900-1949 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1950-1999 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 or later | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| no birth year | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
