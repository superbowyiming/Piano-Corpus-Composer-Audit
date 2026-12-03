# Is the MusicBrainz entry "Émile Wesly" the composer on IMSLP? (2026-11-30)

Purpose A. Read-only check, written by hand from saved pages and read-only queries of the local MusicBrainz mirror (snapshot of
2026-11-04). No table, match, nationality or judgement was changed; this report only lists what a change would involve. The
decision is the author's.

## 1. Entries whose key contains "Wesly"

| List | Key | Source data | Matched MusicBrainz entry | Rule | Review | Used now |
|---|---|---|---|---|---|---|
| IMSLP solo piano list | Wesly, Émile | `raw/imslp_piano_solo.csv`: 2 works, Fiançailles (1900), Suite printanière (1903) | dde230c6-c0d1-4f4d-892a-44187f3d2f37, Émile Wesly, 1887-1939, area France, no begin or end area | sort_name | rejected: `validation/stage1_r3_review.csv` line 115 ("IMSLP 是 1858-1926 年的 Émile Wesly，MB 那位是 1887-1939 年"; found by the Wikidata birth-year check) | no match; merged nationality Belgium from the IMSLP category Belgian people |
| GiantMIDI candidate list (2026 re-run) | Wesly, Émile | `raw/full_music_pieces.tsv`: 6 rows, nationality, birth and death "unknown" | the same entry | sort_name | rejected: `validation/stage1_r3_review.csv` line 122 (same reason) | no match; merged nationality Belgium |
| GiantMIDI-Piano composer list | Émile Wesly | `raw/composers_manually_checked.csv` line 2099: Dutch, 1887, 1926 | the same entry | sort_name (birth years equal, 1887) | not reviewed | matched; MusicBrainz nationality France; classification row 38 (uncertain) |
| PBSCR full metadata | Wesly, Émile | `raw/PBSCR_all_metadata.json`: 1 work | the same entry | sort_name | rejected: `validation/pbscr_review.csv` line 11 (carried over from the review table) | no match; merged nationality Belgium |
| PBSCR 100-composer list, MAESTRO, SMD, MAPS | none | | | | | |

Other keys containing the letters are other people: "Jones, Louis Weslyn" and "Weslyn, Louis" (GiantMIDI re-run, unmatched).
Sources: `out/stage1_composer/composer_map_*_r3.csv`, `composer_map_pbscr.csv`, read through `stage1_r3_review.load_reviewed_map`
and `stage1_composer_alignment_pbscr.load_reviewed_pbscr`; `out/bias_chapter/nationality_merged_persons.csv`; `out/bias_chapter/era_periods_persons.csv`
(IMSLP period Romantic in all four lists).

## 2. The three descriptions compared

| | IMSLP page | German Wikipedia | MusicBrainz entry dde230c6 |
|---|---|---|---|
| File or query | `external/sources_2026-11-30_docs/pages/050_imslp_Category_Wesly_mile.html` | `external/sources_2026-11-30_table7b/pages/021_r38_wpde__mile_Wesly.html` (linked from the IMSLP page as detailed biography) | queries in section 4 |
| Name | Émile Wesly; alternative names Émile-Michel Wesly, Michel Émile Wesly | Michel Émile Wesly | Émile Wesly (sort name Wesly, Émile); no alias |
| Dates | 1 November 1858 to 26 March 1926 | born 1 November 1858 in Maastricht, died 26 March 1926, probably in Paris | 1887 to 1939; no month or day; no begin or end area |
| Places and nationality | category Belgian people | Jewish family of Maastricht; lived in Brussels from about 1882; later in Paris; French citizenship on 26 May 1925 | area France |
| Works | 6: Confidences, L'étendard de la pitié, Fiançailles, L'heure du rêve, Rêverie d'automne, Suite printanière | "1905 komponierte Wesly ... L'Étendard de la Pitié" (text by Léon Durocher, published by E. Gaudet, Paris); Brecht used this melody for the Ballade von den Seeräubern (1927) and, from 1939, for the Lied der Mutter Courage | 4 works as composer: L'Étendard de la pitié; Ballade von den Seeräubern; Lied der Mutter Courage; אמא קוראז׳ (a Hebrew translation of the Mutter Courage song); no recording credited |
| Links | VIAF 67703641, LCCN n00114734, ISNI, GND 1028813848, BNF; no MusicBrainz identifier | Wikidata item Q286603 | no IMSLP, Wikipedia or Wikidata link |

The GiantMIDI-Piano composer list gives Dutch, 1887, 1926: the nationality fits the birth in Maastricht, the death year fits IMSLP
and the German article, and the birth year equals MusicBrainz. The Wikidata birth-year check of 2026-11-21
(`out/bias_chapter/wikidata_birthcheck.md`, lines 89 and 109) reached Q286603 through the IMSLP key and found 1858.

## 3. Conclusion

**Same person; the MusicBrainz dates (1887 to 1939) are probably wrong.** Grounds:

1. The works overlap. The MusicBrainz entry's work L'Étendard de la pitié is on the IMSLP page of Wesly, Émile (1858-1926), and
   the German article says that Wesly (1858-1926) composed it in 1905. The other two MusicBrainz works (Ballade von den
   Seeräubern, Lied der Mutter Courage) are the Brecht songs that, according to the same article, use this melody.
2. The MusicBrainz area France agrees with the French citizenship of 1925 in the German article.
3. MusicBrainz has no other artist named Émile Wesly, and no artist born in 1858 and dead in 1926 whose name contains "mile" or
   "Wes"; its artists born in Maastricht between 1850 and 1865 are Joseph Hollman (two entries) and Carl Smulders (section 4).
4. Nothing in the saved sources supports 1887 to 1939; the German article names 1939 only as the year from which Brecht used the
   melody again, and 1887 as the year a march by Wesly was listed in Hofmeister's Monatsberichte. Whether MusicBrainz took its
   dates from these was not checked.

The entry carries no IMSLP or Wikidata link, so the identity rests on the works and the place, not on a shared identifier.

## 4. Queries (local MusicBrainz, read only, 2026-11-30)

- Artists whose name, sort name or alias contains "Wesly": 18 entries; the only one named Émile is dde230c6 (Person, 1887-1939,
  area France). The others are recent musicians or have no dates (for example Alban Wesly, Eduard Wesly (oboist), Willy Wesly,
  Wesly Bronkhorst born 1982).
- URL relationships of dde230c6: none. Aliases: none. Recordings credited: 0.
- Works of dde230c6 (link type composer): the four listed above.
- Artists born in 1858 and dead in 1926 whose name contains "mile" or "Wes": none.
- Artists with begin area Maastricht born 1850 to 1865: Joseph Hollman (2a322737, 1852-1926), Joseph Hollmann (4b62d1ed,
  1852-1926), Carl Smulders (17ce935b, 1863-1934).

## 5. What this means for the existing records (listed only)

The match that is used now (GiantMIDI-Piano composer list, Émile Wesly to dde230c6) agrees with this conclusion and needs no change.
The three rejects of the same key and entry were made on the date difference alone:
`validation/stage1_r3_review.csv` lines 115 (IMSLP solo piano list) and 122 (GiantMIDI re-run), and `validation/pbscr_review.csv`
line 11 (PBSCR). If the author decides that the entry is the same person, these rejects would be reversed. What that would involve:

- **Review mechanism.** `stage1_r3_review.load_reviewed_map` applies a reject only to a usable match and an accept from the r2 map;
  a key with both a reject and an accept row is not provided for, so the reject rows would have to be removed or a new kind of row
  added. Either changes the frozen review table (`REVIEW_SHA` 076255a0 in `stage1_r3_review.py`) and `validation/pbscr_review.csv`
  (54d537cd; `bias_pbscr_matching_compare.py` requires every row to come from the review table).
- **Constants and checks that would stop.** `stage1_r3_review.EXPECTED_USABLE`: IMSLP 3,066 keys and 26,877 rows would become 3,067
  and 26,879; GiantMIDI re-run 8,112 and 127,208 would become 8,113 and 127,214. `stage3_composer_master_r3.EXPECTED_USABLE_ROWS`
  and the master table (8,288 composers; dde230c6 would return). `bias_nationality_comparison_r3.py` (`EXPECTED_NEW_USABLE`,
  `EXPECTED_NEW_NAT_DEN` 2,830 and 7,454 each plus one). `bias_era_comparison.py` (`EXPECTED_USABLE`). `stage1_composer_alignment_pbscr.py`
  (`EXPECTED_USABLE` after review 1,751 would become 1,752; `EXPECTED_REVIEW_ROWS` 13). `bias_nationality_merged.py` (`EXPECTED` per list).
  `make_results_tables.py` (fingerprints of the merged report and per-composer table).
- **Scripts to rerun, in order:** `stage3_composer_master_r3.py`, `bias_nationality_comparison_r3.py`, `bias_era_comparison.py`,
  `bias_nationality_merged.py`, `bias_era_periods.py`, `bias_era_sources.py`, `make_results_tables.py`, `make_results_figures.py`;
  then a new frozen set.
- **Counts that would move by one composer.** IMSLP solo piano list, GiantMIDI re-run and PBSCR full metadata: matched to
  MusicBrainz and with a MusicBrainz nationality +1; merged nationality Belgium -1 and France +1 (the region stays Europe);
  one more disagreement between MusicBrainz (France) and the IMSLP category (Belgian people); MusicBrainz birth years +1 in
  1850-1899 (from the date 1887, which this check finds doubtful). Tables 1, 2, 5, 8 and 9 would change in these rows; the
  regional shares in tables 10, 13 and 14 would change slightly for the IMSLP list (Europe either way); IMSLP periods are not
  affected. The five corpora are not affected (Wesly is only in the GiantMIDI-Piano composer list, where the match stays).
- **Table 7, classification row 38** (uncertain, "I do not know this person; the two sides give different death years"): the
  list says Dutch, MusicBrainz France; with this check the reason could be "born in Maastricht, French citizen from 1925", which
  is the class emigration or birthplace. The class is the author's decision; a change would alter the counts of table 7
  (uncertain 8 to 7, emigration or birthplace 73 to 74) and the frozen classification table, which
  `bias_nationality_comparison_r3.py` compares with an archived copy.
- **Records that say otherwise.** CLAUDE.md section 0 records that on 2026-11-21 seven MusicBrainz composers were confirmed wrong
  by an IMSLP check, Wesly among them; this report finds the works of the entry to be those of the IMSLP composer.
