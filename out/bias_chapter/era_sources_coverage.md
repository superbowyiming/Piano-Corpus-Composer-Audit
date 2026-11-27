# Coverage of birth-year and era sources by world region

Purpose A (conference presentation and thesis corpus chapter). Read only: no frozen file, table, figure or document was changed; no network (saved responses only); the local MusicBrainz database was read once, read-only, for the IMSLP links of the GiantMIDI-Piano composer list. This report prepares a table of composers by era and region; it does not make that table.

- Script: bias_era_sources.py (SHA-256 5c8b0b8a), run 2026-11-27 20:19 (local time).
- Composers and regions: out/bias_chapter/nationality_merged_persons.csv (b06ba8c3, frozen), only composers with a merged nationality. A composer with n merged labels counts 1/n in each (as in results/table10_representation.csv). The nine kept regions (England, Flanders and so on) are first merged into their countries, then mapped to the six UN M49 regions with validation/region_map.csv (db5bf4e1). The regional totals equal the merged rows of results/table8_regions.csv (checked by the script).
- The eight lists: IMSLP solo piano list; GiantMIDI candidate list (2026 re-run); GiantMIDI-Piano composer list; PBSCR (full metadata); PBSCR 100-composer list (the 100 keys of raw/pbscr/100_class_list.txt); MAESTRO; SMD; MAPS (MUS subset).
- Year sources:
  - (a) MusicBrainz birth year of the usable match: frozen composer master table, or the reviewed match table of the list for composers not in the master table. Composers with an MB birth year (all composers, not only those with a nationality) equal the existing reports: IMSLP solo piano list 2,900, GiantMIDI candidate list (2026 re-run) 7,330, GiantMIDI-Piano composer list 1,589, MAESTRO 44, PBSCR (full metadata) 1,696.
  - (b) IMSLP period category: members of the 8 subcategories of Category:People by time period, saved crawl of 2026-11-22 (out/bias_chapter/imslp_period_probe/responses.json). Joined to the key as the IMSLP nationality categories are: letter for letter for the IMSLP list, the GiantMIDI re-run and PBSCR; for the GiantMIDI-Piano composer list its split key "Surname, Given", or, if that key is not an IMSLP member, the single IMSLP category link of its MusicBrainz composer. The script checks that this join gives the same IMSLP nationality categories as the merged table for every composer of these lists.
  - (c) Earliest work year in the list: the first year of each work (stage 1 first_year) and the earliest over the composer's works. IMSLP list: the Year column (composition or first publication). PBSCR: the work fields "Year/Date of Composition", "First Publication", "First Publication." (stage1_composer_alignment_pbscr.py). Not available for the other lists.
  - (d) Birth year in the list: GiantMIDI re-run (birth column, first row of the composer) and GiantMIDI-Piano composer list (birth column); "unknown" and empty are no year, "A or B" is read as A (bias_era_comparison.parse_birth). Not available for the other lists.
  - (e) Wikidata birth year: P569 dates of the Wikidata items whose IMSLP ID (P839) equals the IMSLP key of (b) letter for letter (saved query of 2026-11-20, out/bias_chapter/wikidata_probe/main.json).
  - (f) Any of the sources available for the list.
- MAESTRO, SMD and MAPS: only (a).
- Percentages are of the region's composers with a merged nationality (weighted), rounded from the raw fractions.

## 1. Coverage by region

### 1.1 IMSLP solo piano list

Composers with a merged nationality: 8,329 of 10,485.

| Region | With nationality | (a) MusicBrainz birth year | (b) IMSLP period category | (c) earliest work year in the list | (e) Wikidata birth year | (f) any of (a) to (e) | (b) more than one period category |
|---|---|---|---|---|---|---|---|
| Europe | 5,476.50 | 2,257.17 (41.22%) | 5,466 (99.81%) | 4,090.83 (74.70%) | 3,180.33 (58.07%) | 5,475.50 (99.98%) | 46 (0.84%) |
| Northern America | 1,404 | 458.33 (32.64%) | 1,398.50 (99.61%) | 961.33 (68.47%) | 502.67 (35.80%) | 1,404 (100.00%) | 2 (0.14%) |
| Latin America and the Caribbean | 1,181 | 130 (11.01%) | 1,181 (100.00%) | 949.33 (80.38%) | 110.50 (9.36%) | 1,181 (100.00%) | 0 (0.00%) |
| Asia | 194.17 | 37.50 (19.31%) | 194.17 (100.00%) | 171.17 (88.15%) | 44.17 (22.75%) | 194.17 (100.00%) | 1 (0.52%) |
| Africa | 5.50 | 0 (0.00%) | 5.50 (100.00%) | 4.50 (81.82%) | 1.50 (27.27%) | 5.50 (100.00%) | 0 (0.00%) |
| Oceania | 67.83 | 12 (17.69%) | 67.83 (100.00%) | 42.83 (63.14%) | 21.83 (32.19%) | 67.83 (100.00%) | 0 (0.00%) |
| all regions | 8,329 | 2,895 (34.76%) | 8,313 (99.81%) | 6,220 (74.68%) | 3,861 (46.36%) | 8,328 (99.99%) | 49 (0.59%) |

Not available for this list: (d) birth year in the list.

### 1.2 GiantMIDI candidate list (2026 re-run)

Composers with a merged nationality: 21,717 of 27,386.

| Region | With nationality | (a) MusicBrainz birth year | (b) IMSLP period category | (d) birth year in the list | (e) Wikidata birth year | (f) any of (a) to (e) | (b) more than one period category |
|---|---|---|---|---|---|---|---|
| Europe | 16,241.08 | 6,044.17 (37.22%) | 16,183.08 (99.64%) | 4,889.17 (30.10%) | 8,865 (54.58%) | 16,230.08 (99.93%) | 69 (0.42%) |
| Northern America | 3,336.42 | 978.33 (29.32%) | 3,330.42 (99.82%) | 1,010 (30.27%) | 988.83 (29.64%) | 3,332.42 (99.88%) | 5 (0.15%) |
| Latin America and the Caribbean | 1,621.33 | 194 (11.97%) | 1,621.33 (100.00%) | 168 (10.36%) | 194.50 (12.00%) | 1,621.33 (100.00%) | 0 (0.00%) |
| Asia | 368 | 71.50 (19.43%) | 367 (99.73%) | 74 (20.11%) | 116.33 (31.61%) | 368 (100.00%) | 1 (0.27%) |
| Africa | 22.50 | 2 (8.89%) | 22.50 (100.00%) | 2 (8.89%) | 0.50 (2.22%) | 22.50 (100.00%) | 0 (0.00%) |
| Oceania | 127.67 | 21 (16.45%) | 127.67 (100.00%) | 28.83 (22.58%) | 36.83 (28.85%) | 127.67 (100.00%) | 0 (0.00%) |
| all regions | 21,717 | 7,311 (33.66%) | 21,652 (99.70%) | 6,172 (28.42%) | 10,202 (46.98%) | 21,702 (99.93%) | 75 (0.35%) |

Not available for this list: (c) earliest work year in the list.

### 1.3 GiantMIDI-Piano composer list

Composers with a merged nationality: 2,508 of 2,783.

| Region | With nationality | (a) MusicBrainz birth year | (b) IMSLP period category | (d) birth year in the list | (e) Wikidata birth year | (f) any of (a) to (e) | (b) more than one period category |
|---|---|---|---|---|---|---|---|
| Europe | 1,979.58 | 1,327 (67.03%) | 1,969.58 (99.49%) | 1,771.83 (89.51%) | 1,644.33 (83.06%) | 1,979.58 (100.00%) | 31 (1.57%) |
| Northern America | 360.25 | 184.50 (51.21%) | 359.25 (99.72%) | 286 (79.39%) | 220 (61.07%) | 359.25 (99.72%) | 0 (0.00%) |
| Latin America and the Caribbean | 91.50 | 50 (54.64%) | 90.50 (98.91%) | 76 (83.06%) | 56 (61.20%) | 91.50 (100.00%) | 0 (0.00%) |
| Asia | 49.33 | 17.50 (35.47%) | 48.33 (97.97%) | 30.83 (62.50%) | 17.83 (36.15%) | 49.33 (100.00%) | 0 (0.00%) |
| Africa | 1.50 | 0 (0.00%) | 1.50 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.50 (100.00%) | 0 (0.00%) |
| Oceania | 25.83 | 8 (30.97%) | 25.83 (100.00%) | 18.33 (70.97%) | 12.83 (49.68%) | 25.83 (100.00%) | 0 (0.00%) |
| all regions | 2,508 | 1,587 (63.28%) | 2,495 (99.48%) | 2,183 (87.04%) | 1,951 (77.79%) | 2,507 (99.96%) | 31 (1.24%) |

Not available for this list: (c) earliest work year in the list.

### 1.4 PBSCR (full metadata)

Composers with a merged nationality: 3,138 of 3,726.

| Region | With nationality | (a) MusicBrainz birth year | (b) IMSLP period category | (c) earliest work year in the list | (e) Wikidata birth year | (f) any of (a) to (e) | (b) more than one period category |
|---|---|---|---|---|---|---|---|
| Europe | 2,586.83 | 1,430.17 (55.29%) | 2,575.83 (99.57%) | 1,881.67 (72.74%) | 2,180.33 (84.29%) | 2,586.83 (100.00%) | 14 (0.54%) |
| Northern America | 472.17 | 215.83 (45.71%) | 470.17 (99.58%) | 404.83 (85.74%) | 319.17 (67.60%) | 472.17 (100.00%) | 0 (0.00%) |
| Latin America and the Caribbean | 49.50 | 34.50 (69.70%) | 49.50 (100.00%) | 36 (72.73%) | 40.50 (81.82%) | 49.50 (100.00%) | 0 (0.00%) |
| Asia | 13.17 | 8.50 (64.56%) | 13.17 (100.00%) | 9.17 (69.62%) | 10.67 (81.01%) | 13.17 (100.00%) | 0 (0.00%) |
| Africa | 2.50 | 0 (0.00%) | 2.50 (100.00%) | 1.50 (60.00%) | 1 (40.00%) | 2.50 (100.00%) | 0 (0.00%) |
| Oceania | 13.83 | 4 (28.92%) | 13.83 (100.00%) | 7.83 (56.63%) | 11.33 (81.93%) | 13.83 (100.00%) | 0 (0.00%) |
| all regions | 3,138 | 1,693 (53.95%) | 3,125 (99.59%) | 2,341 (74.60%) | 2,563 (81.68%) | 3,138 (100.00%) | 14 (0.45%) |

Not available for this list: (d) birth year in the list.

### 1.5 PBSCR 100-composer list

Composers with a merged nationality: 100 of 100.

| Region | With nationality | (a) MusicBrainz birth year | (b) IMSLP period category | (c) earliest work year in the list | (e) Wikidata birth year | (f) any of (a) to (e) | (b) more than one period category |
|---|---|---|---|---|---|---|---|
| Europe | 97 | 92 (94.85%) | 97 (100.00%) | 96.50 (99.48%) | 96 (98.97%) | 97 (100.00%) | 1 (1.03%) |
| Northern America | 2.50 | 2 (80.00%) | 2.50 (100.00%) | 2.50 (100.00%) | 2.50 (100.00%) | 2.50 (100.00%) | 0 (0.00%) |
| Latin America and the Caribbean | 0.50 | 0 (0.00%) | 0.50 (100.00%) | 0 (0.00%) | 0.50 (100.00%) | 0.50 (100.00%) | 0 (0.00%) |
| Asia | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Africa | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oceania | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| all regions | 100 | 94 (94.00%) | 100 (100.00%) | 99 (99.00%) | 99 (99.00%) | 100 (100.00%) | 1 (1.00%) |

Not available for this list: (d) birth year in the list.

### 1.6 MAESTRO

Composers with a merged nationality: 44 of 44.

| Region | With nationality | (a) MusicBrainz birth year |
|---|---|---|
| Europe | 42 | 42 (100.00%) |
| Northern America | 2 | 2 (100.00%) |
| Latin America and the Caribbean | 0 | 0 |
| Asia | 0 | 0 |
| Africa | 0 | 0 |
| Oceania | 0 | 0 |
| all regions | 44 | 44 (100.00%) |

### 1.7 SMD

Composers with a merged nationality: 11 of 11.

| Region | With nationality | (a) MusicBrainz birth year |
|---|---|---|
| Europe | 11 | 11 (100.00%) |
| Northern America | 0 | 0 |
| Latin America and the Caribbean | 0 | 0 |
| Asia | 0 | 0 |
| Africa | 0 | 0 |
| Oceania | 0 | 0 |
| all regions | 11 | 11 (100.00%) |

### 1.8 MAPS (MUS subset)

Composers with a merged nationality: 18 of 18.

| Region | With nationality | (a) MusicBrainz birth year |
|---|---|---|
| Europe | 18 | 18 (100.00%) |
| Northern America | 0 | 0 |
| Latin America and the Caribbean | 0 | 0 |
| Asia | 0 | 0 |
| Africa | 0 | 0 |
| Oceania | 0 | 0 |
| all regions | 18 | 18 (100.00%) |

## 2. IMSLP period categories

The 8 subcategories of Category:People by time period, with the number of member categories (composer pages) that IMSLP's own categoryinfo gave on 2026-11-22. The saved responses hold only the member lists and these counts, not the text of the category pages, so the year range that IMSLP may write on each category page is not in the saved data; it was not fetched (no network in this round).

| Category | Members (categoryinfo) | Year range on the category page |
|---|---|---|
| People from the Ancient era | 50 | not in the saved responses |
| People from the Medieval era | 247 | not in the saved responses |
| People from the Renaissance era | 2,087 | not in the saved responses |
| People from the Baroque era | 3,195 | not in the saved responses |
| People from the Classical era | 3,606 | not in the saved responses |
| People from the Romantic era | 21,251 | not in the saved responses |
| People from the Early 20th century era | 13,587 | not in the saved responses |
| People from the Modern era | 9,171 | not in the saved responses |

## 3. Comparison with the MusicBrainz birth year (composers with both, among those with a merged nationality)

### 3.1 IMSLP period category by MusicBrainz birth year (50-year groups)

Composers, not weighted. A composer with more than one period category is counted once in each of its rows.

**IMSLP solo piano list** (2,888 composers with both)

| Period category | before 1600 | 1600-1649 | 1650-1699 | 1700-1749 | 1750-1799 | 1800-1849 | 1850-1899 | 1900-1949 | 1950-1999 | 2000 or later | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| People from the Ancient era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Medieval era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Renaissance era | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| People from the Baroque era | 1 | 2 | 11 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 21 |
| People from the Classical era | 0 | 0 | 0 | 92 | 156 | 0 | 0 | 1 | 0 | 0 | 249 |
| People from the Romantic era | 0 | 0 | 0 | 0 | 110 | 771 | 710 | 2 | 0 | 0 | 1,593 |
| People from the Early 20th century era | 0 | 0 | 0 | 0 | 0 | 1 | 761 | 121 | 0 | 0 | 883 |
| People from the Modern era | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 58 | 98 | 4 | 180 |

**GiantMIDI candidate list (2026 re-run)** (7,270 composers with both)

| Period category | before 1600 | 1600-1649 | 1650-1699 | 1700-1749 | 1750-1799 | 1800-1849 | 1850-1899 | 1900-1949 | 1950-1999 | 2000 or later | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| People from the Ancient era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Medieval era | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| People from the Renaissance era | 506 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 510 |
| People from the Baroque era | 136 | 231 | 370 | 135 | 0 | 0 | 0 | 0 | 0 | 0 | 872 |
| People from the Classical era | 0 | 0 | 7 | 377 | 394 | 8 | 0 | 2 | 0 | 0 | 788 |
| People from the Romantic era | 0 | 0 | 0 | 2 | 286 | 1,497 | 1,283 | 6 | 2 | 0 | 3,076 |
| People from the Early 20th century era | 0 | 0 | 0 | 0 | 1 | 5 | 1,547 | 232 | 2 | 0 | 1,787 |
| People from the Modern era | 0 | 0 | 0 | 0 | 0 | 0 | 55 | 132 | 95 | 2 | 284 |

**GiantMIDI-Piano composer list** (1,575 composers with both)

| Period category | before 1600 | 1600-1649 | 1650-1699 | 1700-1749 | 1750-1799 | 1800-1849 | 1850-1899 | 1900-1949 | 1950-1999 | 2000 or later | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| People from the Ancient era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Medieval era | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| People from the Renaissance era | 59 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 59 |
| People from the Baroque era | 11 | 17 | 37 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 73 |
| People from the Classical era | 0 | 0 | 0 | 46 | 63 | 0 | 0 | 0 | 0 | 0 | 109 |
| People from the Romantic era | 0 | 0 | 0 | 0 | 75 | 423 | 417 | 0 | 0 | 0 | 915 |
| People from the Early 20th century era | 0 | 0 | 0 | 0 | 0 | 0 | 351 | 34 | 0 | 0 | 385 |
| People from the Modern era | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 10 | 42 | 1 | 61 |

**PBSCR (full metadata)** (1,682 composers with both)

| Period category | before 1600 | 1600-1649 | 1650-1699 | 1700-1749 | 1750-1799 | 1800-1849 | 1850-1899 | 1900-1949 | 1950-1999 | 2000 or later | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| People from the Ancient era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Medieval era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Renaissance era | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 25 |
| People from the Baroque era | 8 | 20 | 60 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 105 |
| People from the Classical era | 0 | 0 | 0 | 59 | 70 | 0 | 0 | 0 | 0 | 0 | 129 |
| People from the Romantic era | 0 | 0 | 0 | 0 | 75 | 614 | 513 | 1 | 0 | 0 | 1,203 |
| People from the Early 20th century era | 0 | 0 | 0 | 0 | 0 | 0 | 221 | 12 | 0 | 0 | 233 |
| People from the Modern era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |

**PBSCR 100-composer list** (94 composers with both)

| Period category | before 1600 | 1600-1649 | 1650-1699 | 1700-1749 | 1750-1799 | 1800-1849 | 1850-1899 | 1900-1949 | 1950-1999 | 2000 or later | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| People from the Ancient era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Medieval era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Renaissance era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| People from the Baroque era | 0 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| People from the Classical era | 0 | 0 | 0 | 1 | 8 | 0 | 0 | 0 | 0 | 0 | 9 |
| People from the Romantic era | 0 | 0 | 0 | 0 | 10 | 49 | 20 | 0 | 0 | 0 | 79 |
| People from the Early 20th century era | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 3 |
| People from the Modern era | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 3.2 Earliest work year in the list minus MusicBrainz birth year

Years; median and quartiles (numpy percentile, linear interpolation). Composers, not weighted; a composer whose merged nationality falls in more than one region is counted under "several regions". A negative value means a work year before the MB birth year.

**IMSLP solo piano list**

| Region | Composers | Median | Lower quartile | Upper quartile | Minimum | Maximum |
|---|---|---|---|---|---|---|
| Europe | 1,866 | 30 | 23 | 40 | -144 | 158 |
| Northern America | 353 | 29 | 23 | 36 | -19 | 120 |
| Latin America and the Caribbean | 97 | 28 | 23 | 37 | 7 | 75 |
| Asia | 34 | 29 | 21.5 | 42 | 11 | 56 |
| Africa | 0 |  |  |  |  |  |
| Oceania | 11 | 33 | 23.5 | 48 | 16 | 62 |
| several regions | 11 | 30 | 24.5 | 45 | 17 | 74 |
| all regions | 2,372 | 30 | 23 | 39 | -144 | 158 |

**PBSCR (full metadata)**

| Region | Composers | Median | Lower quartile | Upper quartile | Minimum | Maximum |
|---|---|---|---|---|---|---|
| Europe | 1,130 | 32 | 25 | 42 | -158 | 255 |
| Northern America | 184 | 30 | 25 | 37.25 | 11 | 76 |
| Latin America and the Caribbean | 25 | 27 | 21 | 38 | 10 | 52 |
| Asia | 6 | 34.5 | 27.75 | 42 | 26 | 45 |
| Africa | 0 |  |  |  |  |  |
| Oceania | 4 | 29.5 | 25 | 33.5 | 22 | 35 |
| several regions | 9 | 33 | 27 | 41 | 22 | 48 |
| all regions | 1,358 | 32 | 25 | 41 | -158 | 255 |

**PBSCR 100-composer list**

| Region | Composers | Median | Lower quartile | Upper quartile | Minimum | Maximum |
|---|---|---|---|---|---|---|
| Europe | 92 | 22 | 17 | 27.25 | -158 | 50 |
| Northern America | 2 | 19 | 17 | 21 | 15 | 23 |
| Latin America and the Caribbean | 0 |  |  |  |  |  |
| Asia | 0 |  |  |  |  |  |
| Africa | 0 |  |  |  |  |  |
| Oceania | 0 |  |  |  |  |  |
| several regions | 0 |  |  |  |  |  |
| all regions | 94 | 22 | 17 | 27 | -158 | 50 |

### 3.3 Birth year in the list and Wikidata birth year against the MusicBrainz birth year

Composers, not weighted. For Wikidata, if a key has several birth years (several items or dates), the one closest to MB is used, as in bias_wikidata_birthcheck.py.

| List | Source | Composers with both | Same year | 1 to 10 years apart | More than 10 years apart |
|---|---|---|---|---|---|
| IMSLP solo piano list | (e) Wikidata birth year | 2,430 | 2,365 (97.33%) | 61 (2.51%) | 4 (0.16%) |
| GiantMIDI candidate list (2026 re-run) | (d) birth year in the list | 4,991 | 4,519 (90.54%) | 384 (7.69%) | 88 (1.76%) |
| GiantMIDI candidate list (2026 re-run) | (e) Wikidata birth year | 5,969 | 5,700 (95.49%) | 244 (4.09%) | 25 (0.42%) |
| GiantMIDI-Piano composer list | (d) birth year in the list | 1,557 | 1,477 (94.86%) | 54 (3.47%) | 26 (1.67%) |
| GiantMIDI-Piano composer list | (e) Wikidata birth year | 1,507 | 1,451 (96.28%) | 53 (3.52%) | 3 (0.20%) |
| PBSCR (full metadata) | (e) Wikidata birth year | 1,647 | 1,594 (96.78%) | 50 (3.04%) | 3 (0.18%) |
| PBSCR 100-composer list | (e) Wikidata birth year | 94 | 91 (96.81%) | 3 (3.19%) | 0 (0.00%) |

## 4. Checks

- Fingerprints of the inputs checked at the start; the 23 files of archive/frozen_2026-11-27/ have the same fingerprints at the start and at the end.
- Regional totals equal the merged rows of results/table8_regions.csv for every list.
- Composers with an MB birth year (all composers of the list) equal era_comparison.md and results/table5_birth_years.csv.
- The IMSLP key used for (b) and (e) gives, for every composer of the IMSLP list, the GiantMIDI re-run, PBSCR and the GiantMIDI-Piano composer list, the same IMSLP nationality categories as the merged nationality table.
- IMSLP list: the earliest work year recomputed from the raw Year column equals the src_year_first_min column of the IMSLP match table.
