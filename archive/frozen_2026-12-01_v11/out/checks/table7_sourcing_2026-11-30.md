# Sources for the classification behind table 7 (2026-11-30)

Purpose A. Written by `external/sources_2026-11-30_table7/scripts/build_sources.py` (run 2026-11-30 20:15). Nothing in table 7, the judgement tables or the classification was changed; the counts below are computed only.

## Method

- Each reason (column note, and era_entity and modern_location where filled) of `validation/en/manual_checked_vs_mb_review_r3.csv` was split into the facts it states. Statements of doubt (for example 'not sure whether ...', 'I do not know this person') and inferences marked as such (for example '... may reflect his last years', '... follows present-day borders', '... matches his father's nationality') are not facts and were not split. Two label facts were added to every row: the nationality in the GiantMIDI-Piano composer list and the MusicBrainz nationality.
- Sources were tried in this order and the search stopped at the first that supports the fact: the local MusicBrainz mirror (`external/sources_2026-11-30_table7/mb_queries.json`), the IMSLP composer page, the English Wikipedia article (lead and infobox; the body of the same saved page where the lead does not cover the fact), project data. For the 11 rows derived from project data (rows 58 and 82 to 91), only project files and MusicBrainz were used.
- supports_judgement: yes (the page or query states the fact), partial (it states part of it), unclear (the saved sources do not mention it), no (a saved source contradicts it), none (no source at all). Facts that are part of the reason for the class are marked 'Key fact.' in the notes.
- Row status: supported (every fact yes); partly supported (every key fact yes or partial); contradicted (any fact no); unsourced (the rest).

## 1. Rows by status

| List | Rows | Supported | Partly supported | Contradicted | Unsourced |
|---|---|---|---|---|---|
| classification (validation/manual_checked_vs_mb_review_r3.csv) | 130 | 68 | 55 | 4 | 3 |
| GiantMIDI-side errors (out/bias_chapter/giantmidi_error_side.csv) | 16 | 6 | 8 | 2 | 0 |

Facts in the classification: 589 (yes 494, partial 69, unclear 20, no 4, none 2). Facts of the 16 error rows (with the side): 106.

## 2. Table 7 counts in three versions

Counts by class of the 130 rows; the second and third columns keep only the rows with that status. Not written into table 7.

| Class | All 130 rows (table 7 now) | Supported only | Supported or partly supported |
|---|---|---|---|
| error | 16 | 6 | 14 |
| emigration or birthplace | 73 | 46 | 70 |
| historical territory | 31 | 8 | 29 |
| possibly a different person | 2 | 1 | 2 |
| uncertain | 8 | 7 | 8 |
| total | 130 | 68 | 123 |
| error, high | 13 | 6 | 11 |
| error, medium | 3 | 0 | 3 |

## 3. The 16 GiantMIDI-side errors

| Row | Composer | Label | Status | Category with the label word |
|---|---|---|---|---|
| 2 | Alberto Williams | Irish | contradicted | Argentine people of Irish descent |
| 3 | Eduardo Souto | Portuguese | partly supported |  |
| 4 | Enrique Soro | Italian | partly supported |  |
| 5 | Charles Collin | British | partly supported |  |
| 6 | Charles-Ferdinand Lenepveu | British | supported | Use British English from August 2014; All Wikipedia articles written in British English |
| 7 | André Messager | British | contradicted | Use British English from April 2018; All Wikipedia articles written in British English |
| 8 | Francis Poulenc | British | supported | Use British English from July 2014; All Wikipedia articles written in British English |
| 9 | Johannes Brahms | British | supported | Use British English from May 2012; All Wikipedia articles written in British English |
| 10 | Vinzenz Lachner | American | partly supported | Wikipedia articles incorporating a citation from The American Cyclopaedia with a Wikisource reference |
| 11 | Ede Poldini | Belgian | partly supported |  |
| 12 | Ata Ghavidel | Italian | partly supported |  |
| 13 | Nikolay Rimsky-Korsakov | American | supported | Use American English from August 2017; All Wikipedia articles written in American English |
| 14 | Ernest Bucalossi | Italian | partly supported |  |
| 15 | Charles Hubert Hastings Parry | Spanish | supported | Deaths from the Spanish flu pandemic in England |
| 16 | Gerald Tyrwhitt | Indian | supported |  |
| 17 | Gustav Saenger | Spanish | partly supported |  |

## 4. Contradicted rows

- Row 2, Alberto Williams (error, high). Reason: Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; no connection with Ireland found (checked online)
  - Fact 'no connection with Ireland found': the article page has the category 'Argentine people of Irish descent' (`external/sources_2026-11-30_table7/pages/334_r2_wparticle_Alberto_Williams.html`)
- Row 33, André Messager (error, high). Reason: French composer; held a post at Covent Garden, London, 1901-1907, but remained French
  - Fact 'held that post until 1907': body: 'in his final year, 1906, he conducted Armide, Carmen ...' at Covent Garden (`external/sources_2026-11-30_table7/pages/261_r33_wparticle_Andr__Messager.html`)
- Row 96, Sergei Bortkiewicz (historical territory, medium). Reason: Ukraine in MB follows present-day borders; the GiantMIDI-Piano composer list gives the country at the time of birth; era_entity: mainly in Berlin and Vienna (Austrian citizen from 1925), born in Kharkiv (Russian Empire); modern_location: birthplace now in Ukraine
  - Fact 'Austrian citizen from 1925': lead: 'became a naturalized Austrian citizen in 1926' (`external/sources_2026-11-30_table7/pages/304_r96_wparticle_Sergei_Bortkiewicz.html`)
- Row 109, Amy Woodforde-Finden (emigration or birthplace, high). Reason: British parents, born in Valparaíso, Chile
  - Fact 'British parents': Key fact. body: 'the youngest daughter of American parents, Alfred and Virginia Worthington Heath Ward'; her mother became a naturalized British citizen in 1873 (`external/sources_2026-11-30_table7/pages/317_r109_wparticle_Amy_Woodforde-Finden.html`)

## 5. Fetching

- Requests listed in `external/sources_2026-11-30_table7/manifest.csv`: 343 (343 distinct addresses): 200 234, 404 1, 429 10, not fetched 98.
- HTTP 429 came from the English Wikipedia API (search and parse); after five in a row the remaining API addresses were recorded as not fetched, and the articles were fetched as article pages instead.
- Reused from earlier rounds, not fetched again: IMSLP pages of Wesly, Émile and Brahms, Johannes.
- Other domains, listed and not fetched: 19 addresses (http://en.wikipedia.org/wiki/Alba_Rosa_Vietor, http://en.wikipedia.org/wiki/de:%C3%89mile_Wesly, http://en.wikipedia.org/wiki/de:Stanis%C5%82aw_Niewiadomski_(Komponist), http://en.wikipedia.org/wiki/de:Victor_Hollaender, http://en.wikipedia.org/wiki/de:Wilhelm_Posse, http://en.wikipedia.org/wiki/et:August_Heinrich_von_Weyrauch, http://en.wikipedia.org/wiki/fr:Alfredo_Barili, http://en.wikipedia.org/wiki/fr:Charles-Ren%C3%A9_Collin, http://en.wikipedia.org/wiki/fr:Eug%C3%A8ne_Lacroix, http://en.wikipedia.org/wiki/fr:Fran%C3%A7ois-Joseph_Dizi, http://en.wikipedia.org/wiki/fr:Louis-Charles_Ragu%C3%A9, http://en.wikipedia.org/wiki/nl:Charles_Alard, http://en.wikipedia.org/wiki/nl:Rodolphe_Berger, http://en.wikipedia.org/wiki/pt:Eduardo_Souto, http://en.wikipedia.org/wiki/pt:Glauco_Vel%C3%A1squez, http://en.wikipedia.org/wiki/ru:%D0%90%D0%BB%D0%BE%D0%B8%D0%B7,_%D0%92%D0%BB%D0%B0%D0%B4%D0%B8%D1%81%D0%BB%D0%B0%D0%B2_%D0%A4%D1%80%D0%B0%D0%BD%D1%86%D0%B5%D0%B2%D0%B8%D1%87, http://en.wikipedia.org/wiki/ru:%D0%9A%D1%80%D1%8B%D0%B6%D0%B0%D0%BD%D0%BE%D0%B2%D1%81%D0%BA%D0%B8%D0%B9,_%D0%98%D0%B2%D0%B0%D0%BD_%D0%98%D0%B2%D0%B0%D0%BD%D0%BE%D0%B2%D0%B8%D1%87, http://en.wikipedia.org/wiki/ru:%D0%A8%D1%82%D0%B5%D1%80%D0%BD%D0%B1%D0%B5%D1%80%D0%B3,_%D0%9A%D0%BE%D0%BD%D1%81%D1%82%D0%B0%D0%BD%D1%82%D0%B8%D0%BD_%D0%98%D0%B2%D0%B0%D0%BD%D0%BE%D0%B2%D0%B8%D1%87_%D1%84%D0%BE%D0%BD, http://en.wikipedia.org/wiki/ru:%D0%A8%D1%82%D0%B5%D1%80%D0%BD,_%D0%93%D0%B5%D0%BE%D1%80%D0%B3_%D0%A4%D1%80%D0%B8%D0%B4%D1%80%D0%B8%D1%85_%D0%A2%D0%B5%D0%BE%D1%84%D0%B8%D0%BB), the Wikipedia articles in other languages that the IMSLP pages give as the detailed biography of a composer without an English article; and two sites named in the reason of row 31 without an address (Presto Music, musicanet).
- Facts by source type (classification): local MusicBrainz query 206, English Wikipedia article 199, project data 150, IMSLP page 27, project data and local MusicBrainz query 4, none 2, English Wikipedia article categories (wgCategories) 1.
