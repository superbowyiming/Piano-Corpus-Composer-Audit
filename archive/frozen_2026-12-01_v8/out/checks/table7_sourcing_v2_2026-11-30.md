# Sources for the classification behind table 7, second round (2026-11-30)

Purpose A. Written by `external/sources_2026-11-30_table7b/scripts/build_sources_v2.py` (run 2026-11-30 21:09). Only computed; table 7 and the classification are not changed. First round: `out/checks/table7_sourcing_2026-11-30.md`.

## What changed

- The author's rule of 2026-11-30: MusicBrainz alone cannot support a nationality, a place of birth, of residence or of work, or a naturalization; such a fact needs an IMSLP or Wikipedia page (any language). MusicBrainz alone may support dates, identity and links. Every such fact that rested on MusicBrainz alone, and every fact that was unclear or had no source, was judged again from the saved IMSLP and Wikipedia pages (first round) and from pages saved in this round in `external/sources_2026-11-30_table7b/` (Wikipedia articles in other languages linked from IMSLP pages, the IMSLP pages and articles of rows 82 to 91, and the article on Delphin Alard). A page that names the city and the country, or calls the person by the nationality, counts as yes; a page that names only the city counts as partial. The two label facts of every row (the value in the GiantMIDI-Piano composer list and the value in MusicBrainz) are facts about these two records and keep their sources.
- The author's corrections of five reasons (`validation/en/table7_author_corrections.csv`) replace the facts they correct.
- The side fact of the 16 errors was judged again from the English Wikipedia page as archived near 2020-03-01 (Wayback Machine).
- `validation/en/table7_classification_sources.csv`: the 695 rows of the first round are unchanged; 123 rows were appended (rechecks, corrections, 2020 snapshots), each naming the line it replaces.

## 1. Rows by status, first round and this round

| List | Rows | Supported | Partly supported | Contradicted | Unsourced |
|---|---|---|---|---|---|
| classification, first round | 130 | 68 | 55 | 4 | 3 |
| classification, this round | 130 | 64 | 61 | 0 | 5 |
| GiantMIDI-side errors, first round | 16 | 6 | 8 | 2 | 0 |
| GiantMIDI-side errors, this round | 16 | 6 | 10 | 0 | 0 |

### Rows whose status changed

| List | Row | Composer | First round | This round | Why |
|---|---|---|---|---|---|
| classification | 2 | Alberto Williams | contradicted | partly supported | 'no connection with Ireland found' replaced by the author's correction; 'his English Wikipedia article has the category 'Argentine people of Irish descent'' added (yes) |
| classification | 8 | Richard Sahla | supported | partly supported | 'born in Austria' yes -> partial |
| classification | 33 | André Messager | contradicted | partly supported | 'held that post until 1907' replaced by the author's correction; 'held that post until 1906' added (yes) |
| classification | 50 | Ferdinand Praeger | supported | partly supported | 'born in Germany' yes -> partial |
| classification | 51 | Constantin von Sternberg | partly supported | supported | 'studied in Germany' unclear -> yes; 'later emigrated to the United States' partial -> yes |
| classification | 70 | Johann Wilhelm Wilms | supported | partly supported | 'born in Germany' yes -> partial |
| classification | 79 | Reinhold Glière | supported | partly supported | 'birthplace Kyiv now in Ukraine' yes -> partial |
| classification | 83 | Yury Kochurov | supported | partly supported | 'now Russia' yes -> partial |
| classification | 85 | Leonid Polovinkin | supported | partly supported | 'now Russia' yes -> partial |
| classification | 89 | Vissarion Shebalin | supported | partly supported | 'now Russia' yes -> partial |
| classification | 90 | Ivan Shishov | supported | partly supported | 'now Russia' yes -> partial |
| classification | 96 | Sergei Bortkiewicz | contradicted | supported | 'Austrian citizen from 1925' replaced by the author's correction; 'Austrian citizen from 1926' added (yes) |
| classification | 109 | Amy Woodforde-Finden | contradicted | supported | 'British parents' replaced by the author's correction; 'born in Valparaíso, Chile, to American parents' added (yes); 'after her father's death in 1867 her mother moved the family to London' added (yes) |
| classification | 110 | Alfredo Barili | partly supported | supported | 'emigrated to Atlanta' partial -> yes |
| classification | 120 | George Washbourne Morgan | partly supported | unsourced | 'born in Gloucester' yes -> unclear |
| classification | 126 | Alba Rosa Viëtor | partly supported | unsourced | 'born in Italy' yes -> partial; 'emigrated to the United States' partial -> unclear |
| error side | 2 | Alberto Williams | contradicted | partly supported | 'no connection with Ireland found' replaced by the author's correction; 'the wrong value is the label in the GiantMIDI-Piano composer list, not the MusicBrainz match or its nationality' partial -> yes; 'his English Wikipedia article has the category 'Argentine people of Irish descent'' added (yes) |
| error side | 7 | André Messager | contradicted | partly supported | 'held that post until 1907' replaced by the author's correction; 'held that post until 1906' added (yes) |

## 2. Table 7 counts in three versions (this round)

| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |
|---|---|---|---|
| error | 16 | 6 | 16 |
| emigration or birthplace | 73 | 46 | 69 |
| historical territory | 31 | 4 | 30 |
| possibly a different person | 2 | 1 | 2 |
| uncertain | 8 | 7 | 8 |
| total | 130 | 64 | 125 |

## 3. The 16 errors: 2020 snapshots

Snapshot of the English Wikipedia page nearest to 2020-03-01 (`web.archive.org/web/20200301000000id_/...`, which returns the capture nearest to that time). The label word is looked for in the page's wgCategories.

| Row | Composer | Label | Snapshot | Categories with the label word | Side fact now |
|---|---|---|---|---|---|
| 2 | Alberto Williams | Irish | 20190707205049 | Argentine people of Irish descent | yes |
| 3 | Eduardo Souto | Portuguese | no English Wikipedia page | | partial |
| 4 | Enrique Soro | Italian | 20221216102319 (outside 2019 to 2021: no capture in that period) |  | yes |
| 5 | Charles Collin | British | no English Wikipedia page | | partial |
| 6 | Charles-Ferdinand Lenepveu | British | 20190407082432 | Use British English from August 2014 | yes |
| 7 | André Messager | British | 20200211130545 | Use British English from April 2018 | yes |
| 8 | Francis Poulenc | British | 20200508004946 | Use British English from July 2014 | yes |
| 9 | Johannes Brahms | British | 20200303022448 | Use British English from May 2012 | yes |
| 10 | Vinzenz Lachner | American | 20190707205135 | Wikipedia articles incorporating a citation from The American Cyclopaedia; Wikipedia articles incorporating a citation from The American Cyclopaedia with a Wikisource reference | partial |
| 11 | Ede Poldini | Belgian | 20201129182752 | none | partial |
| 12 | Ata Ghavidel | Italian | no English Wikipedia page | | partial |
| 13 | Nikolay Rimsky-Korsakov | American | 20200228224032 | Use American English from August 2017; All Wikipedia articles written in American English | yes |
| 14 | Ernest Bucalossi | Italian | 20220526164714 (outside 2019 to 2021: no capture in that period) |  | partial |
| 15 | Charles Hubert Hastings Parry | Spanish | 20200504211110 | Deaths from Spanish flu | yes |
| 16 | Gerald Tyrwhitt | Indian | 20200809215314 | none | yes |
| 17 | Gustav Saenger | Spanish | no English Wikipedia page | | partial |

Errors whose 2020 snapshot has a category containing the label word: 8.

## 4. The author's corrections

- validation/manual_checked_vs_mb_review_r3.csv row 2 (Alberto Williams), note: 'Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; no connection with Ireland found (checked online)' -> 'Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; his English Wikipedia article has the category "Argentine people of Irish descent"; the GiantMIDI label probably comes from this descent category, not from his nationality (checked online)' (sources: external/sources_2026-11-30_table7/pages/334_r2_wparticle_Alberto_Williams.html)
- out/bias_chapter/giantmidi_error_side.csv row 2 (Alberto Williams), basis: 'Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; no connection with Ireland found (checked online)' -> 'Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; his English Wikipedia article has the category "Argentine people of Irish descent"; the GiantMIDI label probably comes from this descent category, not from his nationality (checked online)' (sources: external/sources_2026-11-30_table7/pages/334_r2_wparticle_Alberto_Williams.html)
- validation/manual_checked_vs_mb_review_r3.csv row 33 (André Messager), note: 'French composer; held a post at Covent Garden, London, 1901-1907, but remained French' -> 'French composer; held a post at Covent Garden, London, 1901 to 1906, but remained French' (sources: external/sources_2026-11-30_table7/pages/261_r33_wparticle_Andr__Messager.html)
- out/bias_chapter/giantmidi_error_side.csv row 7 (André Messager), basis: 'French composer; held a post at Covent Garden, London, 1901-1907, but remained French' -> 'French composer; held a post at Covent Garden, London, 1901 to 1906, but remained French' (sources: external/sources_2026-11-30_table7/pages/261_r33_wparticle_Andr__Messager.html)
- validation/manual_checked_vs_mb_review_r3.csv row 96 (Sergei Bortkiewicz), era_entity: 'mainly in Berlin and Vienna (Austrian citizen from 1925), born in Kharkiv (Russian Empire)' -> 'mainly in Berlin and Vienna (Austrian citizen from 1926), born in Kharkiv (Russian Empire)' (sources: external/sources_2026-11-30_table7/pages/304_r96_wparticle_Sergei_Bortkiewicz.html)
- validation/manual_checked_vs_mb_review_r3.csv row 109 (Amy Woodforde-Finden), note: 'British parents, born in Valparaíso, Chile' -> 'Born in Valparaíso, Chile, to American parents; after her father's death in 1867 her mother moved the family to London' (sources: external/sources_2026-11-30_table7/pages/317_r109_wparticle_Amy_Woodforde-Finden.html)
- validation/manual_checked_vs_mb_review_r3.csv row 59 (Victor Herbert), note: 'Born in Dublin, emigrated to the United States' -> 'Born in Dublin (MusicBrainz) or Guernsey (English Wikipedia, which reports Dublin as his mother's account), emigrated to the United States' (sources: external/sources_2026-11-30_table7/mb_queries.json; external/sources_2026-11-30_table7/pages/281_r59_wparticle_Victor_Herbert.html)

## 5. Fetching in this round

- IMSLP: 10 requests, 10 with HTTP 200.
- Wayback Machine: 12 requests, 12 with HTTP 200.
- Wikipedia (de): 4 requests, 4 with HTTP 200.
- Wikipedia (en): 11 requests, 8 with HTTP 200.
- Wikipedia (et): 1 requests, 1 with HTTP 200.
- Wikipedia (fr): 5 requests, 5 with HTTP 200.
- Wikipedia (nl): 2 requests, 2 with HTTP 200.
- Wikipedia (pt): 2 requests, 2 with HTTP 200.
- Wikipedia (ru): 7 requests, 7 with HTTP 200.
