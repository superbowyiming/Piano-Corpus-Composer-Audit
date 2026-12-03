# Nationality by source: MusicBrainz, IMSLP categories and the merged version (2026-12-01)

Purpose A. Read-only analysis, written by `out/checks/nationality_by_source_2026-12-01.py`; nothing in results/ was changed. Data: after the reversal of the Wesly rejects (2026-11-30).

Versions: **MB** = MusicBrainz nationality only (nationality_approx). **IMSLP** = IMSLP nationality categories only, mapped with validation/imslp_category_map.csv, n categories 1/n each (categories that map to no nationality are left out). **merged** = the version of results/ (MusicBrainz where present, otherwise IMSLP categories). In each version the reference is the IMSLP solo piano list restricted to its composers with a nationality in that version. Regions: UN M49 through validation/region_map.csv.

## 0. Where the merged version comes from

- Introduced in commit 949715c (2026-11-25 01:27 +13:00, the round of 2026-11-24): `bias_nationality_merged.py`, `out/bias_chapter/nationality_merged.md`, `validation/imslp_category_map.csv` (commit message: '用途 A：MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布').
- CLAUDE.md, section 0, line 159 (subsection 'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'): '用户 2026-11-24 的决定（取代 2026-11-23 "IMSLP 国籍分类不和 MB 国籍合并、'至少一个来源有'只作覆盖率"的决定）：有 MB 国籍（nationality_approx）的用 MB；MB 没有的用对照后的 IMSLP 国籍分类；两边都有而不一致的一律用 MB，不逐个判断。'
- The rule of 2026-11-23 is recorded in CLAUDE.md lines 79, 88, 98, 106 ('不和 MB 国籍合并') and line 140, decision (2); each of these lines carries the note that it was superseded on 2026-11-24 by the decision above.
- The merged nationality is used in results tables 1 (column with_nationality_musicbrainz_or_imslp_category), 2 (merged columns), 8 (rows with nationality_source merged), 9 (merged columns), 10, 13 and 14; in figures 1, 2, 3, 4 and 10; in README.md (Key findings, the table of regions and outside-Europe ratios, lines 18 to 27), docs/METHODS.md (section 8, results of tables 10, 13 and 14, lines 540 to 551) and docs/supervisor_summary_2026-12-02.md (section 3, items 1 to 3; section 4); results/README.md describes tables 8 to 10, 13 and 14.
- Per-composer columns. `nationality_merged_persons.csv`: 名单 (list), key, mb_gid, MB 国籍原值 (MusicBrainz nationality), IMSLP 原标签 (IMSLP categories as found), 合并后的标签 (merged labels), 来源 (source: MB, IMSLP or none), 每个标签的权重 (weight of each label). `era_periods_persons.csv`: list, key, mb_gid, imslp_key, imslp_key_from, period_categories, period_groups. The MusicBrainz value, the raw IMSLP categories, the merged result and its source are separate columns; the IMSLP categories mapped to countries are not stored for composers whose merged value comes from MusicBrainz (this script maps them with validation/imslp_category_map.csv).

## 1. Source of the merged nationality, by list

| List | Composers | With a merged nationality | From MusicBrainz | From IMSLP categories | Both sources | Both: same region | Both: different region |
|---|---|---|---|---|---|---|---|
| IMSLP solo piano list | 10,485 | 8,329 | 2,831 | 5,498 | 2,794 | 2,595 | 199 |
| GiantMIDI candidate list (2026 re-run) | 27,386 | 21,717 | 7,455 | 14,262 | 7,273 | 6,910 | 363 |
| GiantMIDI-Piano composer list | 2,783 | 2,508 | 1,557 | 951 | 1,537 | 1,447 | 90 |
| PBSCR (full metadata) | 3,726 | 3,138 | 1,655 | 1,483 | 1,631 | 1,542 | 89 |
| PBSCR 100-composer list | 100 | 100 | 93 | 7 | 93 | 91 | 2 |
| MAESTRO | 43 | 43 | 43 | 0 | 43 | 39 | 4 |
| SMD | 11 | 11 | 11 | 0 | 11 | 10 | 1 |
| MAPS (MUS subset) | 24 | 23 | 21 | 2 | 21 | 21 | 0 |

'Both sources': a MusicBrainz nationality and at least one IMSLP category that maps to a nationality. 'Same region': every IMSLP label is in the region of the MusicBrainz nationality.

## 2. Composers with a nationality and the share in Europe

| List | MB: with nationality | MB: Europe | IMSLP: with nationality | IMSLP: Europe | merged: with nationality | merged: Europe |
|---|---|---|---|---|---|---|
| IMSLP solo piano list | 2,831 | 78.21% | 8,292 | 66.00% | 8,329 | 65.75% |
| GiantMIDI candidate list (2026 re-run) | 7,455 | 83.34% | 21,535 | 74.87% | 21,717 | 74.79% |
| GiantMIDI-Piano composer list | 1,557 | 83.56% | 2,488 | 79.12% | 2,508 | 78.93% |
| PBSCR (full metadata) | 1,655 | 85.08% | 3,114 | 82.67% | 3,138 | 82.44% |
| PBSCR 100-composer list | 93 | 97.85% | 100 | 96.25% | 100 | 97.00% |
| MAESTRO | 43 | 95.35% | 43 | 94.19% | 43 | 95.35% |
| SMD | 11 | 100.00% | 11 | 95.45% | 11 | 100.00% |
| MAPS (MUS subset) | 21 | 100.00% | 23 | 100.00% | 23 | 100.00% |

## 3. Outside Europe: ratio of actual to expected (table 14 method)

Composers with a nationality and an IMSLP period category; expected = their number times the reference's share outside Europe (overall), or the same period by period, added up (era-adjusted). No ratio where the expected count is below 5.

| Corpus | Version | Composers with a period | Outside Europe | Expected overall | Ratio overall | Expected era-adjusted | Ratio era-adjusted |
|---|---|---|---|---|---|---|---|
| GiantMIDI-Piano composer list | MB | 1545 | 254.00 | 335.9 | 0.76 | 292.0 | 0.87 |
| GiantMIDI-Piano composer list | IMSLP | 2487 | 518.58 | 845.5 | 0.61 | 753.1 | 0.69 |
| GiantMIDI-Piano composer list | merged | 2495 | 525.42 | 854.5 | 0.61 | 761.3 | 0.69 |
| PBSCR 100-composer list | MB | 93 | 2.00 | 20.2 | 0.10 | 12.8 | 0.16 |
| PBSCR 100-composer list | IMSLP | 100 | 3.75 | 34.0 | 0.11 | 21.7 | 0.17 |
| PBSCR 100-composer list | merged | 100 | 3.00 | 34.2 | 0.09 | 22.1 | 0.14 |
| MAESTRO | MB | 42 | 1.00 | 9.1 | 0.11 | 5.5 | 0.18 |
| MAESTRO | IMSLP | 42 | 2.00 | 14.3 | 0.14 | 8.4 | 0.24 |
| MAESTRO | merged | 42 | 1.00 | 14.4 | 0.07 | 8.6 | 0.12 |
| SMD | MB | 11 | 0.00 | 2.4 | too few (expected 2.4) | 1.6 | too few (expected 1.6) |
| SMD | IMSLP | 11 | 0.50 | 3.7 | too few (expected 3.7) | 2.3 | too few (expected 2.3) |
| SMD | merged | 11 | 0.00 | 3.8 | too few (expected 3.8) | 2.4 | too few (expected 2.4) |
| MAPS (MUS subset) | MB | 21 | 0.00 | 4.6 | too few (expected 4.6) | 2.6 | too few (expected 2.6) |
| MAPS (MUS subset) | IMSLP | 23 | 0.00 | 7.8 | 0.00 | 4.4 | too few (expected 4.4) |
| MAPS (MUS subset) | merged | 23 | 0.00 | 7.9 | 0.00 | 4.5 | too few (expected 4.5) |

## 4. Romantic period: share outside Europe (table 13 method)

| List | MB | IMSLP | merged |
|---|---|---|---|
| IMSLP solo piano list | 14.76% of 1538.00 | 23.64% of 4376.00 | 23.93% of 4388.00 |
| GiantMIDI candidate list (2026 re-run) | 12.80% of 2979.50 | 19.02% of 9617.00 | 19.17% of 9654.00 |
| GiantMIDI-Piano composer list | 12.60% of 873.00 | 15.26% of 1414.50 | 15.58% of 1417.50 |
| PBSCR (full metadata) | 12.96% of 1157.00 | 15.85% of 2390.00 | 16.21% of 2399.00 |
| PBSCR 100-composer list | 2.58% of 77.50 | 4.14% of 84.50 | 3.55% of 84.50 |
| MAESTRO | 0.00% of 25.00 | 2.00% of 25.00 | 0.00% of 25.00 |
| SMD | 0.00% of 5.00 | 10.00% of 5.00 | 0.00% of 5.00 |
| MAPS (MUS subset) | 0.00% of 16.50 | 0.00% of 18.50 | 0.00% of 18.50 |

## 6. Reading

- In all three versions every corpus has a larger share in Europe than the IMSLP list, and the outside-Europe ratios with an expected count of 5 or more are below 1, overall and era-adjusted.
- The reference differs most between the versions: the IMSLP list has 78.21% in Europe with MusicBrainz only, 66.00% with IMSLP categories only and 65.75% merged, because MusicBrainz nationalities cover mainly the composers matched to MusicBrainz (2,831 of 10,485), whereas IMSLP categories cover 8,292 and include many Latin American composers (table 4).
- So the ratios for the GiantMIDI-Piano composer list are closer to 1 with MusicBrainz only (0.76 overall, 0.87 era-adjusted) than with IMSLP categories only (0.61, 0.69) or merged (0.61, 0.69). For the PBSCR 100-composer list and MAESTRO the ratios stay far below 1 in every version (0.09 to 0.24). SMD and MAPS have too few expected composers in most versions.
- Romantic period, share outside Europe in the IMSLP list: 14.76% (MB), 23.64% (IMSLP), 23.93% (merged); the corpora are lower in each version.


## 5. Check: the merged version against results/

| Corpus | Measure | results/ | This script | Same |
|---|---|---|---|---|
| GiantMIDI-Piano composer list | table10 Europe share | 78.93 | 78.93 | yes |
| GiantMIDI-Piano composer list | table14 ratio_overall | 0.61 | 0.61 | yes |
| GiantMIDI-Piano composer list | table14 ratio_era_adjusted | 0.69 | 0.69 | yes |
| GiantMIDI-Piano composer list | table14 actual | 525.42 | 525.42 | yes |
| PBSCR 100-composer list | table10 Europe share | 97.00 | 97.00 | yes |
| PBSCR 100-composer list | table14 ratio_overall | 0.09 | 0.09 | yes |
| PBSCR 100-composer list | table14 ratio_era_adjusted | 0.14 | 0.14 | yes |
| PBSCR 100-composer list | table14 actual | 3 | 3 | yes |
| MAESTRO | table10 Europe share | 95.35 | 95.35 | yes |
| MAESTRO | table14 ratio_overall | 0.07 | 0.07 | yes |
| MAESTRO | table14 ratio_era_adjusted | 0.12 | 0.12 | yes |
| MAESTRO | table14 actual | 1 | 1 | yes |
| SMD | table10 Europe share | 100.00 | 100.00 | yes |
| SMD | table14 ratio_overall |  |  | yes |
| SMD | table14 ratio_era_adjusted |  |  | yes |
| SMD | table14 actual | 0 | 0 | yes |
| MAPS (MUS subset) | table10 Europe share | 100.00 | 100.00 | yes |
| MAPS (MUS subset) | table14 ratio_overall | 0.00 | 0.00 | yes |
| MAPS (MUS subset) | table14 ratio_era_adjusted |  |  | yes |
| MAPS (MUS subset) | table14 actual | 0 | 0 | yes |
