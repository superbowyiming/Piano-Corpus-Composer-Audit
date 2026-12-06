# Examining Dataset Selection and Bias in Classical Piano Corpora: A Decolonial Perspective

Summary for the supervisor, 2 December 2026: the current state of the corpus selection-bias analysis. Data first frozen at commit 09e9690 (`archive/frozen_2026-11-30/`) and last changed at commit e0a9407, when the matches of one composer, Émile Wesly, were restored by the author's decision of 2026-11-30; the class and the confidence of one row of table 7 (Martín Lazare) changed by the author on 2026-12-04; documents, source labels and the notes of tables 1, 7, 11 and 13 updated on 2026-11-30, and the presentation by nationality source, table 18 and the files for outside readers added on 2026-12-01 (`archive/frozen_2026-12-07_v36/`). Numbers come from `results/`, the README Key findings or `docs/METHODS.md`.

## 1. What was analysed

The lists, with their full names: the IMSLP piano list (For piano category), the GiantMIDI-Piano candidate list (re-created 2026), the GiantMIDI-Piano composer table, the PBSCR IMSLP piano metadata, the PBSCR 100-composer labelled set, MAESTRO v3.0.0, SMD and the MAPS MUS part; below they are called the IMSLP piano list, the GiantMIDI-Piano candidate list (2026), the GiantMIDI-Piano composer table, the PBSCR metadata, PBSCR 100, MAESTRO, SMD and MAPS MUS. The GiantMIDI-Piano candidate list (authors' 2022 release), called the authors' 2022 candidate list, appears in section 3.

| List | Composers | Matched to MusicBrainz |
|---|---|---|
| IMSLP piano list, the reference | 10,485 | 3,067 |
| GiantMIDI-Piano candidate list (2026) | 27,386 | 8,113 |
| GiantMIDI-Piano composer table | 2,783 | 1,625 |
| PBSCR metadata | 3,726 | 1,752 |
| PBSCR 100 | 100 | 94 |
| MAESTRO | 43 | 43 |
| SMD | 11 | 11 |
| MAPS MUS | 24 | 22 |

(Tables 1 and 9.) The five corpora compared with the reference are the GiantMIDI-Piano composer table, PBSCR 100, MAESTRO, SMD and MAPS.

## 2. Method

- **Unit:** the composer; each counts once, whatever the number of pieces or recordings.
- **Matching:** each list is matched on its own to MusicBrainz by exact name rules, with manual review (117 matches removed, 2 added). The composers of MAESTRO, SMD and MAPS were assigned from cited sources and checked by the author (MAESTRO 2026-11-26, SMD 2026-11-25, MAPS 2026-11-27 and 2026-11-29).
- **Nationality:** two sources, reported side by side: the MusicBrainz nationality and the IMSLP nationality categories (n categories count 1/n each). A merged version (MusicBrainz where it has one, otherwise IMSLP) is a supplement only (section 4).
- **Region:** the six UN M49 regions; "outside Europe" is the other five.
- **Era:** IMSLP period categories with IMSLP's own year ranges; m periods count 1/m each, so nationality by period weighs 1/(n×m).
- **Baseline:** the IMSLP piano list, that is, the composers that can be found on IMSLP, not all composers.
- **Expected and ratio:** expected = corpus composers with a nationality × the IMSLP share of the region, both from the same nationality source; ratio = actual / expected. Era-adjusted: the same, period by period, added up. No ratio when the expected count is below 5.
- **Pieces by two people:** RDA's distinction: an arrangement is credited to the original composer, an adaptation (a new work, such as variations) to the author of the piano piece.
- **Sources:** every judgement that affects the data records its source (a saved page, a web address, or a report or table in the repository) or a stated rule; judgements without one are listed in `out/checks/knowledge_labels_2026-11-30.md` and are not used for conclusions.

## 3. Main findings

1. **Europe** (table 15): with MusicBrainz nationality, 78.21% of composers with a nationality in the IMSLP piano list, but 83.56% in the GiantMIDI-Piano composer table, 95.35% in MAESTRO, 97.85% in PBSCR 100 and 100.00% in SMD and MAPS; with IMSLP categories, 66.00% in the IMSLP piano list against 79.12%, 94.19%, 96.25%, 95.45% and 100.00%.
2. **Outside Europe, ratio of actual to expected, overall and era-adjusted** (table 16), from MusicBrainz to IMSLP categories: for the GiantMIDI-Piano composer table, 0.61 to 0.76 overall and 0.69 to 0.87 era-adjusted; for PBSCR 100, 0.10 to 0.11 and 0.16 to 0.17; for MAESTRO, 0.11 to 0.14 and 0.18 to 0.24. Era explains little. Table 16 leaves out Horowitz (no IMSLP period).
3. **Romantic is the largest period in every list** (table 18, all composers with an IMSLP period category, whatever their nationality): 54.22% of the IMSLP piano list, 84.50% of PBSCR 100. Among Romantic composers, 14.76% (MusicBrainz) to 23.64% (IMSLP categories) of the IMSLP piano list are from outside Europe, against 12.60% to 15.26% of the GiantMIDI-Piano composer table and 0.00% to 2.00% of the 25 in MAESTRO (table 17).
4. **Three selection mechanisms:**
   - *GiantMIDI-Piano was built from an earlier IMSLP snapshot.* Brazilian people are 1.3% of composers with an IMSLP category in the authors' 2022 candidate list but 5.0% in the GiantMIDI-Piano candidate list (2026), where 82.8% of them are not in the authors' 2022 candidate list. In a sample, those added have IMSLP pages created from 2020-04-11, against 2020-01-26 or earlier for the others (table 4); the dates cannot show when the authors collected their data.
   - *MAPS comes from a single website,* B. Krueger's piano-midi.de (MAPS documentation); all composers with a nationality are European with either source (21 with MusicBrainz, 23 with IMSLP categories; table 15).
   - *PBSCR 100 is chosen by data volume.* The authors "first ranked all composers by the total amount of bootleg score data they have available on IMSLP" and then reviewed the list by hand and kept the top 100 (Jain, Bunn, Pham and Tsai 2024, TISMIR 7(1), section 4.1). It selects unevenly (table 6): 2.68% of all PBSCR composers, 8.84% of Russian people, 0.93% of American people, none of the 14 Brazilian people.

## 4. Robustness

- Under two simpler rules for pieces by two people, MAESTRO has 43 to 46 composers and 1 to 2 from outside Europe; SMD and MAPS have none from outside Europe. The conclusions do not change (METHODS 3.10).
- MAESTRO: 2 of 43 composers from outside Europe with MusicBrainz nationality, 2.50 of 43 with IMSLP categories (table 15).
- **Merged nationality (supplement).** From 2026-11-24 the results used a merged nationality (MusicBrainz where it has one, otherwise IMSLP categories). By the author's decision of 2026-12-01 it is kept only as a supplement: of the 8,329 composers of the IMSLP piano list with a merged nationality, 5,498 have it only from IMSLP categories, while all 43 of MAESTRO have it from MusicBrainz (table 1), so a merged comparison measures a corpus and the reference with different rulers. MAESTRO's merged ratios, 0.07 overall and 0.12 era-adjusted, are lower than with either source alone (table 16); counting Horowitz in Early 20th century, they would be 0.14 and 0.22.

## 5. Limitations and open items

- **Low MusicBrainz coverage:** 29.3% of the IMSLP piano list. A sample of unmatched composers suggests most are not in MusicBrainz at all, but part of it lacks archived sources (below).
- **Nationality** is what one source records, not a checked nationality.
- **Table 7 checked against saved sources** (`validation/en/table7_classification_sources.csv`, pages saved 2026-11-30 and 2026-12-03): MusicBrainz alone does not support a place or a nationality. Places are assigned to today's countries through the MusicBrainz area hierarchy or the place's Wikipedia article. Of the 130 classification rows, 82 are supported, 48 partly supported, none unsourced and none contradicted, after the author corrected ten reasons from the saved pages (`validation/en/table7_author_corrections.csv`).
- **Counts without archived sources** (`out/checks/knowledge_labels_2026-11-30.md`): in table 11, 7 rows of the unmatched sample, 1 row of the nationality accuracy sample, and the three random-sample rows, which are tallies only. Not cited as conclusions until sourced.
- **Web sources saved afterwards:** the web addresses cited by the review table (66 rows) and the PBSCR judgements (35 rows) were saved on 2026-11-30, after the judgements; the saved pages show all the facts used for 51 and 24 of these rows, and at least the key facts for 58 and 35 (`validation/en/web_sources_archive.csv`).
- **The 17 GiantMIDI-side nationality errors** (table 7): 7 supported and 10 partly supported by saved sources. For 8 of them the composer's English Wikipedia page archived in 2019 or 2020 has a category containing the label word, such as "Use British English" for Brahms; the GiantMIDI code takes nationalities from these categories.
- **RDA** is an Anglo-American library standard; choosing it is a cultural position.
- **Hawaii and Basque:** Jack Ailau's IMSLP category Hawaiian people is mapped to the United States (Northern America); a cultural-region reading would place him in Polynesia, which Wikipedia calls "a subregion of Oceania" that includes the Hawaiian Islands (article "Polynesia", saved 2026-11-30). Basque people is counted in Spain; IMSLP also classifies its members as Spanish or French.

## 6. Next steps

The conference presentation; archiving sources for section 5; after the conference, the work level (Purpose B).

## 7. AI use

The analysis code was written and run by Claude Code, an AI coding assistant, under the author's direction. Every judgement that affects the data records its source (a saved page, a web address, or a report or table in the repository) or a stated rule. Judgements without one are listed in out/checks/knowledge_labels_2026-11-30.md and are not used for conclusions.
