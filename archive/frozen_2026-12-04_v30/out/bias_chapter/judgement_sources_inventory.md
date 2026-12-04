Note (2026-12-04): the reason 'active in France' for Martín Lazare in this file was withdrawn; see table7.

# Inventory of the sources behind manual judgements

Purpose A (conference presentation and thesis corpus chapter). Read only: no data, frozen file, table, figure or document was changed; no network; the local MusicBrainz database was not used.

This report sorts every recorded judgement by the kind of source it gives. It does not check whether a judgement is right.

## Data sources

| File | SHA-256 (first 8) | Rows |
|---|---|---|
| `validation/stage1_r3_review.csv` | 076255a0 | 121 |
| `validation/pbscr_review.csv` | 54d537cd | 13 |
| `validation/pbscr_new_only_judgments.csv` | e14b3a8c | 37 |
| `validation/manual_checked_vs_mb_review_r3.csv` | 84913f4c | 130 |
| `validation/nationality_accuracy_judgments.csv` | 40397286 | 60 |
| `validation/unmatched_audit_judgments.csv` | c0ecf5a2 | 34 |
| `validation/review_tallies.csv` | 59872c7e | 17 |
| `validation/imslp_category_map.csv` | 76201c4a | 130 |
| `validation/region_map.csv` | db5bf4e1 | 125 |
| `out/bias_chapter/new_corpora/smd_composers.csv` | 26db15fb | 12 |
| `out/bias_chapter/new_corpora/maps_prefixes.csv` | d14619e3 | 27 |
| `overrides/composer_overrides.csv` | 7277cf5b | 28 |
| `archive/out_stage1d_r2/composer_review_queue.csv` | 3c14eebe | read for evidence only |
| `out/bias_chapter/nationality_accuracy_sample.md` | 0c46cc6b | read for evidence only |

Quoted reasons are taken from the English copies in `validation/en/` where the original is in Chinese (`stage1_r3_review.csv`, `manual_checked_vs_mb_review_r3.csv`, `nationality_accuracy_judgments.csv`, `unmatched_audit_judgments.csv`, `smd_composers.csv`, `maps_prefixes.csv`); each copy is a row-by-row translation, and the original is authoritative. The other files are in English.

## How rows were sorted

- **(1) Online source:** the evidence or the reason contains a web address.
- **(2) Project data:** no web address, but the reason rests on data in this project and says where: MB birth and death years, MB comments or work counts, IMSLP work titles, years and publishers from the crawl, IMSLP categories, a named report section, or another validation row.
- **(3) No source:** the reason says "general knowledge", "repertoire knowledge" or similar, or gives a biographical fact with no source that can be looked up. A row that says it was "checked online" but records no address or named source is also counted here, and is flagged.
- Rows that are not a judgement (no label to judge, or left unassigned) and judgements that have no row of their own are counted in a separate column.
- For the two mapping tables, a second split: **(a) mechanical**: the label is the name of a present-day UN member state (as listed in M49) or the usual adjective for it, so it can be matched with the M49 list alone; **(b) needs outside knowledge**: historical states, nations or regions, dependent territories and areas that are not UN member states, and ambiguous adjectives.

Rules applied per file (all in this report's script, not in the project):

- `stage1_r3_review.csv`, `pbscr_review.csv`: (1) if the evidence or reason has an address; (2) if the evidence names a report section or a validation row; (3) if the evidence is empty.
- `pbscr_new_only_judgments.csv`: (1) if the evidence has an address. Kerzkowsky, Joseph (empty evidence; the reason is that the match rests on the IMSLP link in MB) is counted as (2); Rossini, Gioacchino (empty evidence, "not searched") as (3).
- `manual_checked_vs_mb_review_r3.csv`: no row has an address. (2) only where the class follows from values in the project: the 10 rows "MB records the Soviet Union; the GiantMIDI-Piano composer list says Russia", and Ata Ghavidel (the list's dates 1320-1360, the MB birth year 1988 and the IMSLP category Iranian people are all in the project data). All other rows rest on a biography without a recorded source and are (3).
- `nationality_accuracy_judgments.csv`: the evidence of every sampled person was collected by script into `out/bias_chapter/nationality_accuracy_sample.md` (every key was found there), so judgements are (2) by default. The one note that says "from general knowledge, not checked" is (3) for the column it concerns. Whether each evidence entry supports its judgement was not re-checked here. "none" (the source has no label) is not a judgement.
- `unmatched_audit_judgments.csv`: (2) when the note rests on the MB candidates recorded in `out/bias_chapter/unmatched_audit.md` (several people with the name, only one person with the name, years that agree, no information on either side, name variants); (3) when it rests on a biographical statement ("Bohemian music educator", "15th-century composer", "Rare name" and similar).
- `imslp_category_map.csv`: no row has an address. (2) when the note cites MB or the IMSLP crawl (for example "MB spells the country name Türkiye", "9 people on IMSLP have only this category") or applies rule 4 (no nationality). Rows with an empty note or a note from knowledge are (3).
- `region_map.csv`: every note ends with "from general knowledge", so every row is (3); each note names the M49 sub-region, which can be checked against the M49 list now cited in `docs/METHODS.md`, section 8.3.
- SMD: every row cites the file names and the MAESTRO match table or `composer_master.csv`, so (2). MAPS: grieg ("the prefix is the surname") is (2); the other assigned prefixes are inferred from the prefix with repertoire knowledge and are (3); bk and br are not assigned.
- `overrides/composer_overrides.csv`: the roles were decided by the author. A row is (2) when the role equals the script's suggestion in the archived review queue `archive/out_stage1d_r2/composer_review_queue.csv`, whose note gives the basis from the MAESTRO title (catalogue numbers, "by", "from", "edition" and similar; for Bach / Liszt the per-title evidence). The other rows had no suggestion ("cannot judge, left empty") and no recorded reason, and are (3).

## 1. Summary

| File | Rows | (1) online | (2) project data | (3) no source | Other | What "Other" is |
|---|---|---|---|---|---|---|
| validation/stage1_r3_review.csv | 121 | 66 | 54 | 1 | 0 | (empty) |
| validation/pbscr_review.csv | 13 | 1 | 12 | 0 | 0 | (empty) |
| validation/pbscr_new_only_judgments.csv | 37 | 35 | 1 | 1 | 0 | (empty) |
| validation/manual_checked_vs_mb_review_r3.csv | 130 | 0 | 11 | 119 | 0 | (empty) |
| validation/nationality_accuracy_judgments.csv, MB column | 60 | 0 | 30 | 0 | 30 | no label, so no judgement |
| validation/nationality_accuracy_judgments.csv, Wikidata column | 60 | 0 | 30 | 0 | 30 | no label, so no judgement |
| validation/nationality_accuracy_judgments.csv, IMSLP column | 60 | 0 | 59 | 1 | 0 | no label, so no judgement |
| validation/unmatched_audit_judgments.csv | 34 | 0 | 27 | 7 | 166 | sampled keys judged "not in MB" without a row of their own |
| random sample of 87 matches whose years cannot be checked | 87 | 3 | 0 | 0 | 84 | no per-row record (only tallies: 58 correct, 26 cannot judge) |
| risky list of 248 MB composers (classes count the review-table rows of the 57 rejected composers) | 248 composers; 67 reject rows | 44 | 23 | 0 | 191 | composers without a per-row record (9 cannot judge, named only; 182 correct, not named) |
| validation/imslp_category_map.csv | 130 | 0 | 11 | 119 | 0 | (empty) |
| validation/region_map.csv | 125 | 0 | 0 | 125 | 0 | (empty) |
| out/bias_chapter/new_corpora/smd_composers.csv | 12 | 0 | 12 | 0 | 0 | (empty) |
| out/bias_chapter/new_corpora/maps_prefixes.csv | 27 | 0 | 1 | 24 | 2 | not assigned (bk, br) |
| overrides/composer_overrides.csv (MAESTRO roles) | 28 | 0 | 12 | 16 | 0 | (empty) |

Mapping tables: `imslp_category_map.csv` (a) 101, (b) 29; `region_map.csv` (a) 101, (b) 24.

Rows of class (3): 413. Rows of class (b): 53. Every (b) row is also (3) except 4 rows of the category map whose note cites project data.

## 2. Notes per file

**`validation/stage1_r3_review.csv`.** By round (header is row 1):

| Round (rows) | (1) | (2) | (3) |
|---|---|---|---|
| 2026-11-19 | 4 | 0 | 1 |
| year-mismatch review | 5 | 31 | 0 |
| risky list and random sample | 47 | 23 | 0 |
| Wikidata birth-year check | 10 | 0 | 0 |

The (2) rows of the year-mismatch review cite `era_year_mismatch.md` sections 1.1 and 2 (MB birth year against the source's dates or IMSLP work years); the (2) rows of the risky list cite `risky_matches.md` (MB comment and IMSLP work titles). Many (1) rows say "(checked)": the address was opened by Claude (in chat).

**`validation/pbscr_review.csv`.** The 12 rows of class (2) carry over a row of the review table; the class of the cited rows:

| Key | Cited rows | Class of the cited rows |
|---|---|---|
| Baker, Fred T. | 8, 31 | (2) |
| Beckwith, John | 29 | (1) |
| Bliss, Paul | 48, 88 | (1) |
| Cappelletti, Arrigo | 91 | (1) |
| Doria, Andrea | 45, 72 | (1) |
| King, Oliver | 120 | (1) |
| Larsen, Nils | 19, 28 | (1) |
| Mayer, Henry | 10, 33 | (2) |
| Wehle, Karl | 11, 34 | (2) |
| Wesly, Émile | 115, 122 | (1) |
| Wood, Will | 7, 30 | (2) |
| Szopski, Felicjan | 5 | (1) |

**`validation/manual_checked_vs_mb_review_r3.csv`.** Flags among the 119 rows of class (3): says checked by the author, no URL: 1; says checked online, no URL: 11; says not checked: 3; says the person is not known: 5. The other rows give a biography without any statement on how it was found.

**`validation/nationality_accuracy_judgments.csv`.** Rows whose note says "checked online" (counted as (2), because the evidence entry exists): Abt, Franz; Friedland, Anatol; Meves, Augustus.

**Random sample of 87 matches whose years cannot be checked** (`out/bias_chapter/unverified_matches_sample.md`). No file records the judgement of each sampled key. `validation/review_tallies.csv` gives the counts (IMSLP 21 correct, 9 cannot judge; GiantMIDI re-run 17 correct, 3 wrong, 10 cannot judge; GiantMIDI-Piano composer list 20 correct, 7 cannot judge). Only the 3 wrong matches have rows: review table rows 62, 94, 101, each with an IMSLP address.

**Risky list of 248 MB composers** (`out/bias_chapter/risky_matches.md`). Per-row records exist only for the rejects: review table rows 43 to 112 are the 70 rejects of this review and of the random sample; leaving out the 3 sample rows, 67 rows cover the 51 composers rejected as a whole and the 6 composers with one wrong extra key ((1) 44, (2) 23, (3) 0; counted against 57 composers in the summary). The 9 composers judged "cannot judge" are named in `validation/review_tallies.csv` and CLAUDE.md without reasons; the 182 judged correct are neither named nor given reasons.

**Other reviews not in the list of this round** (for completeness, from `validation/review_tallies.csv`): of the 143 matches whose years disagree, 107 were kept without a recorded judgement; of the 39 Wikidata birth-year gaps over 10 years, 29 were kept without a recorded judgement. The 166 sampled unmatched keys judged "not in MB" have no row of their own (counted under Other above).

## 3. Rows of class (3)

### validation/stage1_r3_review.csv (1)

| Row | Source and key | Action | Reason | Evidence |
|---|---|---|---|---|
| row 6 | imslp: Droste-Hülshoff, Annette von | accept | Same person; the name is unique; judged by Claude (in chat) from general knowledge, not checked | (empty) |

### validation/pbscr_new_only_judgments.csv (1)

| Key | MB name | Judgement | Reason | Judged by |
|---|---|---|---|---|
| Rossini, Gioacchino | Gioachino Rossini | correct | Name and dates agree; identity not in doubt. | Claude (in chat), not searched |

### validation/manual_checked_vs_mb_review_r3.csv (119)

| Composer | Nationalities | Class (confidence) | Note | Flag |
|---|---|---|---|---|
| Alberto Williams | list Irish, MB Argentina | error (high) | Argentine composer, born in Buenos Aires, worked in Argentina all his life; his biographer Pickenhayn says his parents were born in Argentina and his paternal grandparents were English; no connection with Ireland found (checked online) | says checked online, no URL |
| Franz Bendel | list Czech, MB Austria | historical territory (medium) | Born in Bohemia (now Czechia), then part of the Austrian Empire | (empty) |
| Rodolphe Berger | list American, MB Austria | uncertain (low) | Born in Vienna, career in Paris; not sure whether he went to the United States in later life | (empty) |
| Arnold von Bruck | list Belgian, MB Austria | emigration or birthplace (medium) | Born in the Bruges area, court Kapellmeister in Vienna | (empty) |
| Henri Herz | list French, MB Austria | emigration or birthplace (high) | Born in Vienna, career in Paris | (empty) |
| Erich Wolfgang Korngold | list American, MB Austria | emigration or birthplace (high) | Born in Austria, emigrated to the United States and became a citizen | (empty) |
| Richard Sahla | list German, MB Austria | emigration or birthplace (medium) | Born in Austria, held posts in Germany | (empty) |
| Charles Alard | list French, MB Belgium | possibly a different person (medium) | 1815-1888 in the GiantMIDI-Piano composer list look like the dates of the French violinist Delphin Alard; the MB entry is a person born in 1837 | (empty) |
| François Joseph Dizi | list French, MB Belgium | emigration or birthplace (medium) | Born in Namur, career in London and Paris; the two sides give different death years | (empty) |
| Alphonse Hasselmans | list French, MB Belgium | emigration or birthplace (high) | Born in Liège, later became a French citizen | (empty) |
| Martín Lazare | list French, MB Belgium | emigration or birthplace (low) | Belgian pianist, active in France | (empty) |
| Louis Charles Ragué | list French, MB Belgium | uncertain (low) | The two sides give different birth and death years; birthplace uncertain | (empty) |
| Eduardo Souto | list Portuguese, MB Brazil | error (medium) | Brazilian composer, born in 1882 in São Vicente, São Paulo state (some sources say Santos), died in 1942 in Rio de Janeiro (checked online; IMSLP also gives 1882-1942); the death year 1934 in the GiantMIDI-Piano composer list is wrong; the source of Portuguese was not found | says checked online, no URL |
| Glauco Velásquez | list Italian, MB Brazil | emigration or birthplace (medium) | Born in Naples, grew up and had his career in Brazil | (empty) |
| Enrique Soro | list Italian, MB Chile | error (medium) | Born in 1884 in Concepción, Chile; his father was the Italian composer José Soro Sforza, who had settled there; studied in Milan, then returned to Chile and worked mainly in Chile (checked online); Italian matches his father's nationality | says checked online, no URL |
| Joseph White | list French, MB Cuba | emigration or birthplace (high) | Cuban violinist José White, long based in Paris | (empty) |
| Vladislav Aloiz | list Russian, MB Czechia | emigration or birthplace (medium) | Born in Czechia, worked in Russia | (empty) |
| František Xaver Dušek | list German, MB Czechia | historical territory (medium) | Czech composer; Bohemia was then part of the Holy Roman Empire | (empty) |
| Franz Krommer | list Austrian, MB Czechia | emigration or birthplace (high) | Born in Moravia, court composer in Vienna | (empty) |
| Bedřich Smetana | list Austrian, MB Czechia | historical territory (high) | Leading figure of the Czech national school; Bohemia was then part of the Austrian Empire | (empty) |
| Václav Jan Tomášek | list Austrian, MB Czechia | historical territory (high) | Worked in Prague; Bohemia was then part of the Austrian Empire | (empty) |
| Hanns Eisler | list Austrian, MB East Germany | emigration or birthplace (high) | Born in Leipzig, grew up in Vienna, Austrian citizen, in East Germany in later life | (empty) |
| Muzio Clementi | list Italian, MB England | emigration or birthplace (high) | Born in Rome, career in Britain | (empty) |
| Loyset Compère | list French, MB Flanders | historical territory (medium) | Franco-Flemish school, worked at the French court | (empty) |
| Lupus Hellinck | list French, MB Flanders | historical territory (medium) | Franco-Flemish school, worked in Bruges | (empty) |
| Johannes Martini | list French, MB Flanders | historical territory (medium) | Franco-Flemish school, worked in Ferrara | (empty) |
| Michele Carafa | list Italian, MB France | emigration or birthplace (high) | Born in Naples, later became a French citizen | (empty) |
| Charles Collin | list British, MB France | error (high) | Checked by the user: there are two people named Charles Collin. GiantMIDI includes the French organist of 1827-1911; the GiantMIDI-Piano composer list uses the dates and nationality of the one of 1874-1923 (who wrote only vocal music and no piano pieces). This error appears only in the GiantMIDI-Piano composer list | says checked by the author, no URL |
| César Franck | list Belgian, MB France | emigration or birthplace (high) | Born in Liège, later became a French citizen | (empty) |
| Eugène Lacroix | list British, MB France | emigration or birthplace (medium) | French organist and composer, born in 1858 in Esher, Surrey, England, worked in Paris, died in Paris in 1950 (Presto Music and musicanet, checked online); British matches the birthplace; both sides give the same dates | says checked online, no URL |
| Charles-Ferdinand Lenepveu | list British, MB France | error (high) | French composer, Prix de Rome winner | (empty) |
| André Messager | list British, MB France | error (high) | French composer; held a post at Covent Garden, London, 1901-1907, but remained French | (empty) |
| Ignaz Pleyel | list Austrian, MB France | emigration or birthplace (high) | Born in Austria, ran a piano factory in France | (empty) |
| Francis Poulenc | list British, MB France | error (high) | French composer | (empty) |
| Louis Sauter | list American, MB France | uncertain (low) | I do not know this person | says the person is not known |
| Théophile Stern | list Russian, MB France | uncertain (low) | I do not know this person | says the person is not known |
| Émile Wesly | list Dutch, MB France | uncertain (low) | I do not know this person; the two sides give different death years | says the person is not known |
| Eugen d' Albert | list British, MB Germany | emigration or birthplace (high) | Born in Glasgow, later had his career in Germany and became a citizen there | (empty) |
| Julius Benedict | list British, MB Germany | emigration or birthplace (high) | Born in Germany, became a British citizen, knighted | (empty) |
| Johannes Brahms | list British, MB Germany | error (high) | German composer | (empty) |
| Dietrich Buxtehude | list Danish, MB Germany | emigration or birthplace (high) | Born under Danish rule at the time, worked in Lübeck | (empty) |
| Julius Eichberg | list American, MB Germany | emigration or birthplace (high) | Born in Germany, emigrated to Boston | (empty) |
| Walter Gieseking | list French, MB Germany | emigration or birthplace (high) | German parents, born in Lyon | (empty) |
| Eugen Haile | list American, MB Germany | emigration or birthplace (medium) | Born in Germany, emigrated to the United States | (empty) |
| Johann Adolph Hasse | list Italian, MB Germany | emigration or birthplace (high) | German, long wrote Italian operas in Italy and Dresden | (empty) |
| Victor Hollaender | list Polish, MB Germany | historical territory (high) | Polish in the GiantMIDI-Piano composer list follows present-day borders | (empty) |
| Vinzenz Lachner | list American, MB Germany | error (high) | German composer and conductor, born in Rain am Lech, long Kapellmeister in Mannheim, died in Karlsruhe (checked online); no connection with the United States found | says checked online, no URL |
| Paul Pabst | list Russian, MB Germany | emigration or birthplace (high) | Born in Germany, taught at the Moscow Conservatory | (empty) |
| Ferdinand Praeger | list British, MB Germany | emigration or birthplace (high) | Born in Germany, lived in London for a long time | (empty) |
| Constantin von Sternberg | list Russian, MB Germany | emigration or birthplace (medium) | Born in Saint Petersburg, studied in Germany, later emigrated to the United States | (empty) |
| Sylvius Leopold Weiss | list Austrian, MB Germany | historical territory (medium) | Born in Silesia (then Habsburg), worked in Dresden | (empty) |
| Charles Zeuner | list American, MB Germany | emigration or birthplace (high) | Born in Germany, emigrated to Boston | (empty) |
| Árpád Doppler | list Austrian, MB Hungary | historical territory (low) | Austro-Hungarian period | (empty) |
| Béla Kéler | list German, MB Hungary | emigration or birthplace (medium) | Hungarian, worked in Germany | (empty) |
| Johann Kaspar Mertz | list Austrian, MB Hungary | historical territory (medium) | Born in Pressburg (now Bratislava), worked in Vienna | (empty) |
| Ede Poldini | list Belgian, MB Hungary | error (high) | Hungarian composer, born in Pest in 1869, lived near Vevey, Switzerland from 1908 (checked online); no connection with Belgium found; the dates in the GiantMIDI-Piano composer list are also wrong | says checked online, no URL |
| Victor Herbert | list American, MB Ireland | emigration or birthplace (high) | Born in Dublin, emigrated to the United States | (empty) |
| Joel Engel | list Russian, MB Israel | emigration or birthplace (high) | Born in the Russian Empire, in Tel Aviv in later life | (empty) |
| Tommaso Giordani | list Irish, MB Italy | emigration or birthplace (high) | Italian, lived in Dublin for a long time | (empty) |
| Jāzeps Vītols | list German, MB Latvia | emigration or birthplace (medium) | Latvian composer, born in Valmiera (Russian Empire), taught at the Saint Petersburg Conservatory 1886-1918, then in Riga, went to Germany in 1944, died in Lübeck in 1948 (checked online); German may reflect his last years in Germany (inferred) | says checked online, no URL |
| August Heinrich von Weyrauch | list German, MB Latvia | historical territory (low) | Latvia in MB follows present-day borders; I do not know his biography well | (empty) |
| Josef Gabriel Rheinberger | list German, MB Liechtenstein | emigration or birthplace (high) | Born in Vaduz, worked in Munich | (empty) |
| Jan Brandts Buys | list Austrian, MB Netherlands | emigration or birthplace (medium) | Dutch, lived in Austria for a long time | (empty) |
| Gerard Bunk | list German, MB Netherlands | emigration or birthplace (medium) | Born in the Netherlands, worked in Dortmund | (empty) |
| Bernard van Dieren | list British, MB Netherlands | emigration or birthplace (high) | Born in the Netherlands, lived in London for a long time | (empty) |
| Daniel Van Goens | list French, MB Netherlands | emigration or birthplace (medium) | Dutch cellist, active in Paris | (empty) |
| Julius Röntgen | list German, MB Netherlands | emigration or birthplace (high) | Born in Leipzig, moved to Amsterdam and became a Dutch citizen | (empty) |
| Johann Wilhelm Wilms | list German, MB Netherlands | emigration or birthplace (high) | Born in Germany, moved to Amsterdam | (empty) |
| Ignaz Friedman | list Australian, MB Poland | emigration or birthplace (high) | Polish pianist, settled in Sydney in later life | (empty) |
| Leopold Godowsky | list American, MB Poland | emigration or birthplace (high) | Born near Vilnius, became a US citizen | (empty) |
| Stanisław Niewiadomski | list Ukrainian, MB Poland | historical territory (medium) | Ukrainian in the GiantMIDI-Piano composer list follows present-day borders | (empty) |
| Wilhelm Posse | list German, MB Poland | historical territory (medium) | Poland in MB follows present-day borders | (empty) |
| Jadwiga Sarnecka | list Russian, MB Poland | historical territory (medium) | Polish composer, born under the Russian Empire | (empty) |
| Juan Morel Campos | list American, MB Puerto Rico | historical territory (high) | Died in 1896; the United States occupied Puerto Rico only in 1898; American in the GiantMIDI-Piano composer list is the later ruling power | (empty) |
| Joseph Achron | list American, MB Russia | emigration or birthplace (high) | Born in Lithuania (Russian Empire), emigrated to the United States | (empty) |
| Ossip Gabrilowitsch | list American, MB Russia | emigration or birthplace (high) | Emigrated to the United States | (empty) |
| Reinhold Glière | list Ukrainian, MB Russia | historical territory (medium) | Born in Kyiv | (empty) |
| Ivan Kryzhanovsky | list Ukrainian, MB Russia | historical territory (medium) | Born in Kyiv | (empty) |
| Nikolay Rimsky-Korsakov | list American, MB Russia | error (high) | Russian composer | (empty) |
| Arthur Lourié | list American, MB Soviet Union | emigration or birthplace (high) | Left the Soviet Union in 1922, later went to the United States | (empty) |
| Ernest Bloch | list American, MB Switzerland | emigration or birthplace (high) | Born in Switzerland, became a US citizen | (empty) |
| Arthur Honegger | list French, MB Switzerland | emigration or birthplace (high) | Swiss citizen, born in Le Havre, career in France | (empty) |
| Joachim Raff | list German, MB Switzerland | emigration or birthplace (high) | Born in Switzerland, worked in Germany | (empty) |
| Sergei Bortkiewicz | list Russian, MB Ukraine | historical territory (medium) | Ukraine in MB follows present-day borders; the GiantMIDI-Piano composer list gives the country at the time of birth | (empty) |
| Karol Rathaus | list German, MB Ukraine | emigration or birthplace (medium) | Born in Ternopil, worked in Berlin, later emigrated to the United States | (empty) |
| Mykhaylo Verbytskyi | list Polish, MB Ukraine | historical territory (medium) | Composer of the Ukrainian national anthem; then Galicia in the Austrian Empire; his birthplace and place of work are now in Poland; Polish in the GiantMIDI-Piano composer list follows present-day borders | (empty) |
| Charles Ancliffe | list Irish, MB United Kingdom | historical territory (medium) | Irish in the GiantMIDI-Piano composer list follows present-day borders (Ireland became independent in 1922) | (empty) |
| Ernest Bucalossi | list Italian, MB United Kingdom | error (medium) | Born in London in 1863; his father Procida Bucalossi was born in Florence; worked in London theatres throughout (checked online); Italian matches his father's nationality | says checked online, no URL |
| Charles Hallé | list German, MB United Kingdom | emigration or birthplace (high) | Born in Germany, founded the Hallé Orchestra in Manchester | (empty) |
| Mark Hambourg | list Russian, MB United Kingdom | emigration or birthplace (high) | Born in Russia, became a British citizen | (empty) |
| Arthur Hervey | list French, MB United Kingdom | possibly a different person (medium) | The GiantMIDI-Piano composer list gives 1825-1892, MB 1855-1922; Hervey was born in Paris and was a British composer and critic | (empty) |
| James Hewitt | list American, MB United Kingdom | emigration or birthplace (high) | Born in Britain, emigrated to the United States | (empty) |
| Charles Ingle | list French, MB United Kingdom | uncertain (low) | I do not know this person | says the person is not known |
| Emanuel Moór | list Hungarian, MB United Kingdom | emigration or birthplace (low) | Born in Hungary, lived in Britain and Switzerland; the country in MB may be wrong | (empty) |
| Charles Hubert Hastings Parry | list Spanish, MB United Kingdom | error (high) | British composer | (empty) |
| Gerald Tyrwhitt | list Indian, MB United Kingdom | error (high) | Tyrwhitt, Gerald on IMSLP is the British composer Lord Berners (1883-1950); the piano piece Le poisson d'or was written in 1915 (checked online); both 1767-1848 and Indian in the GiantMIDI-Piano composer list are wrong | says checked online, no URL |
| Amy Woodforde-Finden | list Chilean, MB United Kingdom | emigration or birthplace (high) | British parents, born in Valparaíso, Chile | (empty) |
| Alfredo Barili | list Italian, MB United States | emigration or birthplace (high) | Born in Italy, emigrated to Atlanta | (empty) |
| Irving Berlin | list Russian, MB United States | emigration or birthplace (high) | Born in the Russian Empire, emigrated to the United States | (empty) |
| Robert Nathaniel Dett | list Canadian, MB United States | emigration or birthplace (high) | Born in Ontario, Canada, career in the United States | (empty) |
| Lyonel Feininger | list German, MB United States | emigration or birthplace (high) | Born in New York, lived in Germany for a long time | (empty) |
| Horacio Fernández | list Mexican, MB United States | uncertain (low) | I do not know this person | says the person is not known |
| Isadore Freed | list Belarusian, MB United States | emigration or birthplace (high) | Born in Brest, emigrated to the United States | (empty) |
| Rudolf Friml | list Czech, MB United States | emigration or birthplace (high) | Born in Prague, emigrated to the United States | (empty) |
| Percy Grainger | list Australian, MB United States | emigration or birthplace (high) | Born in Australia, became a US citizen | (empty) |
| Helen Hopekirk | list British, MB United States | emigration or birthplace (high) | Born in Edinburgh, emigrated to Boston | (empty) |
| Mischa Levitzki | list Russian, MB United States | emigration or birthplace (high) | Born in the Russian Empire, emigrated to the United States | (empty) |
| George Washbourne Morgan | list British, MB United States | emigration or birthplace (high) | Born in Gloucester, emigrated to the United States | (empty) |
| William Conrad Polla | list German, MB United States | uncertain (low) | Not sure whether he was born in Germany | (empty) |
| Moriz Rosenthal | list Polish, MB United States | emigration or birthplace (high) | Born in Lviv, in the United States in later life | (empty) |
| Gustav Saenger | list Spanish, MB United States | error (high) | American violinist and editor, born in New York in 1865, died in New York in 1935, long an editor at Carl Fischer (checked online); no connection with Spain found | says checked online, no URL |
| Lazare Saminsky | list Russian, MB United States | emigration or birthplace (high) | Born in Russia, emigrated to the United States | (empty) |
| Joseph Schillinger | list Ukrainian, MB United States | emigration or birthplace (high) | Born in Kharkiv, emigrated to the United States | (empty) |
| Alba Rosa Viëtor | list Italian, MB United States | emigration or birthplace (low) | I recall he was born in Italy and emigrated to the United States; not certain | (empty) |
| Pietro Yon | list Italian, MB United States | emigration or birthplace (high) | Born in Italy, organist of St. Patrick's Cathedral, New York | (empty) |
| Mehmet K. Okonsar | list Turkish, MB Belgium | emigration or birthplace (medium) | Turkish-born pianist and composer who later lived in Belgium; MB records the name David Ezra Okonşar, and Mehmet Okonsar is another name of this person in MB (judged by Claude (in chat), not checked one by one) | says not checked |
| Nodar Gabunia | list Dutch, MB Georgia | emigration or birthplace (medium) | Georgian composer and pianist, born in Tbilisi in 1933, worked mainly in Tbilisi, died in Amsterdam in 2000; some sources say he was a guest teacher at the Royal Conservatory in The Hague (checked online); Dutch may reflect his last years in the Netherlands (inferred) | says checked online, no URL |
| Edgar Leslie Bainton | list Australian, MB United Kingdom | emigration or birthplace (high) | British composer, worked in Australia from 1934, died in Sydney (judged by Claude (in chat), not checked one by one) | says not checked |
| Ferdinand Quentin Dulcken | list British, MB United States | emigration or birthplace (medium) | Born in London, later worked in the United States (judged by Claude (in chat), not checked one by one) | says not checked |

### validation/nationality_accuracy_judgments.csv (1)

| Key | Column | Judgement | Note |
|---|---|---|---|
| Deppen, Jessie L. | IMSLP | consistent | American songwriter (from general knowledge, not checked) |

### validation/unmatched_audit_judgments.csv (7)

| Key | MB candidate | Judgement | Note | List |
|---|---|---|---|---|
| Girtain IV, Edgar | Edgar Girtain | very likely | Rare name | IMSLP |
| Proksch, Josef | Josef Proksch (1794-1864, Czechia) | yes | Bohemian music educator | IMSLP |
| Aerts, Felix | Félix Aerts (1827-1888, Belgium) | yes | Belgian violinist and composer | IMSLP |
| Merz, Carl | Carl Merz (1906-1971) | cannot judge | This person on IMSLP may be Karl Merz (1836-1890), of a different period from the one in MB; not checked | IMSLP |
| Dix, Joshua Airlie | J. Airlie Dix (1862-1911, United Kingdom) | yes | British song composer | GiantMIDI candidate list (our 2026 re-run) |
| Sarto, Johannes de | Johannes de Sarto (Flanders) | yes | 15th-century composer | GiantMIDI candidate list (our 2026 re-run) |
| Casentini, Marsilio | Marsilio Casentini (Italy) | yes | Italian madrigal composer | GiantMIDI candidate list (our 2026 re-run) |

### validation/imslp_category_map.csv (119)

| IMSLP category | Mapped to | Rule | Note | (a) or (b) |
|---|---|---|---|---|
| Afghan people | Afghanistan | rule 1 | (empty) | a |
| Albanian people | Albania | rule 1 | (empty) | a |
| Algerian people | Algeria | rule 1 | (empty) | a |
| American people | United States | rule 1 | (empty) | a |
| Argentinian people | Argentina | rule 1 | (empty) | a |
| Armenian people | Armenia | rule 1 | (empty) | a |
| Australian people | Australia | rule 1 | (empty) | a |
| Austrian people | Austria | rule 1 | (empty) | a |
| Azerbaijani people | Azerbaijan | rule 1 | (empty) | a |
| Belarusian people | Belarus | rule 1 | (empty) | a |
| Belgian people | Belgium | rule 1 | (empty) | a |
| Bohemian people | Czechia | rule 3 | (empty) | b |
| Bolivian people | Bolivia | rule 1 | (empty) | a |
| Bosnian people | Bosnia and Herzegovina | rule 1 | (empty) | a |
| Brazilian people | Brazil | rule 1 | (empty) | a |
| British people | United Kingdom | rule 2 | (empty) | a |
| Bulgarian people | Bulgaria | rule 1 | (empty) | a |
| Canadian people | Canada | rule 1 | (empty) | a |
| Catalan people | Spain | rule 3 | (empty) | b |
| Chilean people | Chile | rule 1 | (empty) | a |
| Chinese people | China | rule 1 | (empty) | a |
| Colombian people | Colombia | rule 1 | (empty) | a |
| Congolese (Democratic Republic of the Congo) people | Democratic Republic of the Congo | rule 1 | (empty) | a |
| Corsican people | France | rule 3 | (empty) | b |
| Costa Rican people | Costa Rica | rule 1 | (empty) | a |
| Croatian people | Croatia | rule 1 | (empty) | a |
| Cuban people | Cuba | rule 1 | (empty) | a |
| Curaçolean people | Curaçao | rule 1 | (empty) | b |
| Cypriot people | Cyprus | rule 1 | (empty) | a |
| Danish people | Denmark | rule 1 | (empty) | a |
| Dominican people | Dominican Republic | rule 1 | IMSLP: people from the Dominican Republic. Checked on IMSLP 2026-11-25. | b |
| Dutch people | Netherlands | rule 1 | (empty) | a |
| Ecuadorian people | Ecuador | rule 1 | (empty) | a |
| Egyptian people | Egypt | rule 1 | (empty) | a |
| English people | England | rule 2 | (empty) | b |
| Estonian people | Estonia | rule 1 | (empty) | a |
| Filipino people | Philippines | rule 1 | (empty) | a |
| Finnish people | Finland | rule 1 | (empty) | a |
| Flemish people | Flanders | rule 2 | (empty) | b |
| French people | France | rule 1 | (empty) | a |
| Friulian people | Friulian people | rule 5 | Rule 5: regional label (Friuli, Italy), not in the rule 3 list; kept as its own label. | b |
| Galician people | Galicia | rule 2 | IMSLP: people from the region of Galicia in Spain; all are also in Spanish people. Checked on IMSLP 2026-11-25. | b |
| Gascon people | Gascon people | rule 5 | Rule 5: regional label (Gascony, France), not in the rule 3 list; kept as its own label. | b |
| Ghanaian people | Ghana | rule 1 | (empty) | a |
| Greek people | Greece | rule 1 | (empty) | a |
| Guatemalan people | Guatemala | rule 1 | (empty) | a |
| Haitian people | Haiti | rule 1 | (empty) | a |
| Hawaiian people | United States | rule 3 | (empty) | b |
| Honduran people | Honduras | rule 1 | (empty) | a |
| Hungarian people | Hungary | rule 1 | (empty) | a |
| Icelandic people | Iceland | rule 1 | (empty) | a |
| Indian people | India | rule 1 | (empty) | a |
| Indonesian people | Indonesia | rule 1 | (empty) | a |
| Iranian people | Iran | rule 1 | (empty) | a |
| Irish people | Ireland | rule 2 | Rule 2; Northern Ireland is not distinguished. | a |
| Israeli people | Israel | rule 1 | (empty) | a |
| Italian people | Italy | rule 1 | (empty) | a |
| Jamaican people | Jamaica | rule 1 | (empty) | a |
| Japanese people | Japan | rule 1 | (empty) | a |
| Kazakhstani people | Kazakhstan | rule 1 | (empty) | a |
| Latvian people | Latvia | rule 1 | (empty) | a |
| Lebanese people | Lebanon | rule 1 | (empty) | a |
| Liechtensteinian people | Liechtenstein | rule 1 | (empty) | a |
| Lithuanian people | Lithuania | rule 1 | (empty) | a |
| Luxembourgish people | Luxembourg | rule 1 | (empty) | a |
| Macedonian people | North Macedonia | rule 1 | IMSLP: people from North Macedonia. Checked on IMSLP 2026-11-25. | b |
| Malaysian people | Malaysia | rule 1 | (empty) | a |
| Maltese people | Malta | rule 1 | (empty) | a |
| Mauritian people | Mauritius | rule 1 | (empty) | a |
| Mexican people | Mexico | rule 1 | (empty) | a |
| Moldovan people | Moldova | rule 1 | (empty) | a |
| Mongolian people | Mongolia | rule 1 | (empty) | a |
| Montenegrin people | Montenegro | rule 1 | (empty) | a |
| Monégasque people | Monaco | rule 1 | (empty) | a |
| Neapolitan people | Italy | rule 3 | (empty) | b |
| New Zealander people | New Zealand | rule 1 | (empty) | a |
| Nigerian people | Nigeria | rule 1 | (empty) | a |
| North Korean people | North Korea | rule 1 | (empty) | a |
| Norwegian people | Norway | rule 1 | (empty) | a |
| Palestinian people | Palestine | rule 1 | (empty) | b |
| Panamanian people | Panama | rule 1 | (empty) | a |
| Paraguayan people | Paraguay | rule 1 | (empty) | a |
| Peruvian people | Peru | rule 1 | (empty) | a |
| Polish people | Poland | rule 1 | (empty) | a |
| Portuguese people | Portugal | rule 1 | (empty) | a |
| Prussian people | Germany | rule 3 | (empty) | b |
| Puerto Rican people | Puerto Rico | rule 1 | (empty) | b |
| Roman people | Roman people | rule 5 | IMSLP: people from ancient Rome. Kept as its own label (rule 5). | b |
| Romanian people | Romania | rule 1 | (empty) | a |
| Salvadoran people | El Salvador | rule 1 | (empty) | a |
| Sammarinese people | San Marino | rule 1 | (empty) | a |
| Scottish people | Scotland | rule 2 | (empty) | b |
| Serbian people | Serbia | rule 1 | (empty) | a |
| Sierra Leonian people | Sierra Leone | rule 1 | (empty) | a |
| Singaporean people | Singapore | rule 1 | (empty) | a |
| Slovakian people | Slovakia | rule 1 | (empty) | a |
| Slovenian people | Slovenia | rule 1 | (empty) | a |
| Slovincian people | Slovincian people | rule 5 | Rule 5: ethnic label (Slovincians of Pomerania), not in the rule 3 list; kept as its own label. | b |
| Sorbian people | Germany | rule 3 | (empty) | b |
| South African people | South Africa | rule 1 | (empty) | a |
| South Korean people | South Korea | rule 1 | (empty) | a |
| Soviet people | Soviet Union | rule 3 | (empty) | b |
| Spanish people | Spain | rule 1 | (empty) | a |
| Swedish people | Sweden | rule 1 | (empty) | a |
| Swiss people | Switzerland | rule 1 | (empty) | a |
| Syrian people | Syria | rule 1 | (empty) | a |
| Taiwanese people | Taiwan | rule 1 | (empty) | b |
| Thai people | Thailand | rule 1 | (empty) | a |
| Transnistrian people | Moldova | rule 3 | (empty) | b |
| Tunisian people | Tunisia | rule 1 | (empty) | a |
| Turkmenistani people | Turkmenistan | rule 1 | (empty) | a |
| Ukrainian people | Ukraine | rule 1 | (empty) | a |
| Uruguayan people | Uruguay | rule 1 | (empty) | a |
| Uzbekistani people | Uzbekistan | rule 1 | (empty) | a |
| Venezuelan people | Venezuela | rule 1 | (empty) | a |
| Vietnamese people | Vietnam | rule 1 | (empty) | a |
| Walloon people | Wallonie | rule 2 | (empty) | b |
| Welsh people | Wales | rule 2 | (empty) | b |
| Zambian people | Zambia | rule 1 | (empty) | a |

### validation/region_map.csv (125)

| Label | Region | Note | (a) or (b) |
|---|---|---|---|
| Afghanistan | Asia | M49 Southern Asia; from general knowledge | a |
| Albania | Europe | M49 Southern Europe; from general knowledge | a |
| Algeria | Africa | M49 Northern Africa; from general knowledge | a |
| Argentina | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Armenia | Asia | M49 Western Asia; from general knowledge | a |
| Australia | Oceania | M49 Australia and New Zealand; from general knowledge | a |
| Austria | Europe | M49 Western Europe; from general knowledge | a |
| Azerbaijan | Asia | M49 Western Asia; from general knowledge | a |
| Belarus | Europe | M49 Eastern Europe; from general knowledge | a |
| Belgium | Europe | M49 Western Europe; from general knowledge | a |
| Bolivia | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Bosnia and Herzegovina | Europe | M49 Southern Europe; from general knowledge | a |
| Brazil | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Bulgaria | Europe | M49 Eastern Europe; from general knowledge | a |
| Canada | Northern America | M49 Northern America; from general knowledge | a |
| Chile | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| China | Asia | M49 Eastern Asia; from general knowledge | a |
| Colombia | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Costa Rica | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| Croatia | Europe | M49 Southern Europe; from general knowledge | a |
| Cuba | Latin America and the Caribbean | M49 Caribbean; from general knowledge | a |
| Curaçao | Latin America and the Caribbean | M49 Caribbean; from general knowledge | b |
| Cyprus | Asia | M49 Western Asia; from general knowledge | a |
| Czechia | Europe | M49 Eastern Europe; from general knowledge | a |
| Czechoslovakia | Europe | Historical state, not in M49; its territory is now Czechia and Slovakia (M49 Eastern Europe); from general knowledge | b |
| Democratic Republic of the Congo | Africa | M49 Sub-Saharan Africa, Middle Africa; from general knowledge | a |
| Denmark | Europe | M49 Northern Europe; from general knowledge | a |
| Dominican Republic | Latin America and the Caribbean | M49 Caribbean; from general knowledge | a |
| East Germany | Europe | Historical state, not in M49; its territory is now part of Germany (M49 Western Europe); from general knowledge | b |
| Ecuador | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Egypt | Africa | M49 Northern Africa; from general knowledge | a |
| El Salvador | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| England | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge | b |
| Estonia | Europe | M49 Northern Europe; from general knowledge | a |
| Finland | Europe | M49 Northern Europe; from general knowledge | a |
| Flanders | Europe | Not an M49 entry: part of Belgium (M49 Western Europe); from general knowledge | b |
| France | Europe | M49 Western Europe; from general knowledge | a |
| Friulian people | Europe | IMSLP label kept as its own label; Friuli is in Italy (M49 Southern Europe); from general knowledge | b |
| Galicia | Europe | Not an M49 entry: part of Spain (M49 Southern Europe); from general knowledge | b |
| Gascon people | Europe | IMSLP label kept as its own label; Gascony is in France (M49 Western Europe); from general knowledge | b |
| Georgia | Asia | M49 Western Asia; from general knowledge | a |
| Germany | Europe | M49 Western Europe; from general knowledge | a |
| Ghana | Africa | M49 Sub-Saharan Africa, Western Africa; from general knowledge | a |
| Greece | Europe | M49 Southern Europe; from general knowledge | a |
| Guatemala | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| Haiti | Latin America and the Caribbean | M49 Caribbean; from general knowledge | a |
| Honduras | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| Hong Konger people | Asia | IMSLP label kept as its own label; Hong Kong is in M49 Eastern Asia; from general knowledge | b |
| Hungary | Europe | M49 Eastern Europe; from general knowledge | a |
| Iceland | Europe | M49 Northern Europe; from general knowledge | a |
| India | Asia | M49 Southern Asia; from general knowledge | a |
| Indonesia | Asia | M49 South-eastern Asia; from general knowledge | a |
| Iran | Asia | M49 Southern Asia; from general knowledge | a |
| Ireland | Europe | M49 Northern Europe; from general knowledge | a |
| Isle of Man | Europe | M49 Northern Europe; from general knowledge | b |
| Israel | Asia | M49 Western Asia; from general knowledge | a |
| Italy | Europe | M49 Southern Europe; from general knowledge | a |
| Jamaica | Latin America and the Caribbean | M49 Caribbean; from general knowledge | a |
| Japan | Asia | M49 Eastern Asia; from general knowledge | a |
| Kazakhstan | Asia | M49 Central Asia; from general knowledge | a |
| Kingdom of the Netherlands | Europe | Not an M49 entry (M49 lists the Netherlands); most of its territory and population is in the Netherlands in Europe; from general knowledge | b |
| Korean people | Asia | IMSLP label kept as its own label; both Koreas are in M49 Eastern Asia; from general knowledge | b |
| Latvia | Europe | M49 Northern Europe; from general knowledge | a |
| Lebanon | Asia | M49 Western Asia; from general knowledge | a |
| Liechtenstein | Europe | M49 Western Europe; from general knowledge | a |
| Lithuania | Europe | M49 Northern Europe; from general knowledge | a |
| Luxembourg | Europe | M49 Western Europe; from general knowledge | a |
| Malaysia | Asia | M49 South-eastern Asia; from general knowledge | a |
| Malta | Europe | M49 Southern Europe; from general knowledge | a |
| Mauritius | Africa | M49 Sub-Saharan Africa, Eastern Africa; from general knowledge | a |
| Mexico | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| Moldova | Europe | M49 Eastern Europe; from general knowledge | a |
| Monaco | Europe | M49 Western Europe; from general knowledge | a |
| Mongolia | Asia | M49 Eastern Asia; from general knowledge | a |
| Montenegro | Europe | M49 Southern Europe; from general knowledge | a |
| Netherlands | Europe | M49 Western Europe; from general knowledge | a |
| New Zealand | Oceania | M49 Australia and New Zealand; from general knowledge | a |
| Nigeria | Africa | M49 Sub-Saharan Africa, Western Africa; from general knowledge | a |
| North Korea | Asia | M49 Eastern Asia; from general knowledge | a |
| North Macedonia | Europe | M49 Southern Europe; from general knowledge | a |
| Northern Ireland | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge | b |
| Norway | Europe | M49 Northern Europe; from general knowledge | a |
| Palestine | Asia | M49 Western Asia; from general knowledge | b |
| Panama | Latin America and the Caribbean | M49 Central America; from general knowledge | a |
| Paraguay | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| País Vasco | Europe | Not an M49 entry: part of Spain (M49 Southern Europe); from general knowledge | b |
| Peru | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Philippines | Asia | M49 South-eastern Asia; from general knowledge | a |
| Poland | Europe | M49 Eastern Europe; from general knowledge | a |
| Portugal | Europe | M49 Southern Europe; from general knowledge | a |
| Puerto Rico | Latin America and the Caribbean | M49 Caribbean; from general knowledge | b |
| Québec | Northern America | Not an M49 entry: part of Canada (M49 Northern America); from general knowledge | b |
| Roman people | Europe | IMSLP label kept as its own label (ancient Rome); Rome is in Italy (M49 Southern Europe); from general knowledge | b |
| Romania | Europe | M49 Eastern Europe; from general knowledge | a |
| Russia | Europe | M49 Eastern Europe; from general knowledge | a |
| San Marino | Europe | M49 Southern Europe; from general knowledge | a |
| Scotland | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge | b |
| Serbia | Europe | M49 Southern Europe; from general knowledge | a |
| Sierra Leone | Africa | M49 Sub-Saharan Africa, Western Africa; from general knowledge | a |
| Singapore | Asia | M49 South-eastern Asia; from general knowledge | a |
| Slovakia | Europe | M49 Eastern Europe; from general knowledge | a |
| Slovenia | Europe | M49 Southern Europe; from general knowledge | a |
| Slovincian people | Europe | IMSLP label kept as its own label; the Slovincians lived in Pomerania, now in Poland (M49 Eastern Europe); from general knowledge | b |
| South Africa | Africa | M49 Sub-Saharan Africa, Southern Africa; from general knowledge | a |
| South Korea | Asia | M49 Eastern Asia; from general knowledge | a |
| Soviet Union | Europe | Historical state, not in M49; most of its territory is now the Russian Federation, which M49 places in Eastern Europe; from general knowledge | b |
| Spain | Europe | M49 Southern Europe; from general knowledge | a |
| Sweden | Europe | M49 Northern Europe; from general knowledge | a |
| Switzerland | Europe | M49 Western Europe; from general knowledge | a |
| Syria | Asia | M49 Western Asia; from general knowledge | a |
| Taiwan | Asia | Not listed separately in M49; placed in Eastern Asia; from general knowledge | b |
| Thailand | Asia | M49 South-eastern Asia; from general knowledge | a |
| Tunisia | Africa | M49 Northern Africa; from general knowledge | a |
| Turkmenistan | Asia | M49 Central Asia; from general knowledge | a |
| Türkiye | Asia | M49 Western Asia; from general knowledge | a |
| Ukraine | Europe | M49 Eastern Europe; from general knowledge | a |
| United Kingdom | Europe | M49 Northern Europe; from general knowledge | a |
| United States | Northern America | M49 Northern America; from general knowledge | a |
| Uruguay | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Uzbekistan | Asia | M49 Central Asia; from general knowledge | a |
| Venezuela | Latin America and the Caribbean | M49 South America; from general knowledge | a |
| Vietnam | Asia | M49 South-eastern Asia; from general knowledge | a |
| Wales | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge | b |
| Wallonie | Europe | Not an M49 entry: part of Belgium (M49 Western Europe); from general knowledge | b |
| Zambia | Africa | M49 Sub-Saharan Africa, Eastern Africa; from general knowledge | a |

### out/bias_chapter/new_corpora/maps_prefixes.csv (24)

| Prefix | Composer | Confidence | Evidence | Author check |
|---|---|---|---|---|
| alb | Isaac Albéniz | medium | inferred: alb looks like Albéniz; alb_esp and alb_se look like España, Op.165 and Suite española | confirmed by the author 2026-11-27 |
| appass | Ludwig van Beethoven | medium | inferred: appass looks like Appassionata (Beethoven Op.57) | confirmed by the author 2026-11-27 |
| bach | Johann Sebastian Bach | high | inferred: bach_846, 847 and 850 correspond to BWV 846, 847 and 850 | confirmed by the author 2026-11-27 |
| bor | Alexander Borodin | medium | inferred: bor_ps looks like Borodin's Petite Suite | confirmed by the author 2026-11-27 |
| burg | Friedrich Burgmüller | medium | inferred: burg_perlen and burg_quelle look like titles of Burgmüller études (Les perles, La source); there are two Burgmüllers, Friedrich and Norbert; Friedrich is inferred because of his well-known piano teaching pieces | confirmed by the author 2026-11-27 |
| chp | Frédéric Chopin | high | inferred: chp_op18 and op31 correspond to Chopin's opus numbers | confirmed by the author 2026-11-27 |
| chpn | Frédéric Chopin | high | inferred: chpn-p looks like the Preludes Op.28; chpn_op10, op25 and the others are Chopin's opus numbers | confirmed by the author 2026-11-27 |
| deb | Claude Debussy | high | inferred: deb_clai, deb_menu and deb_pass look like Clair de lune, Menuet and Passepied (Suite bergamasque) | confirmed by the author 2026-11-27 |
| gra | Enrique Granados | medium | inferred: gra_esp looks like Granados's Spanish Dances | confirmed by the author 2026-11-27 |
| hay | Joseph Haydn | medium | inferred: hay looks like Haydn; which piece hay_40_1 is, is uncertain | confirmed by the author 2026-11-27 |
| liz | Franz Liszt | high | inferred: liz_et and liz_rhap look like Liszt's études and Hungarian Rhapsodies | confirmed by the author 2026-11-27 |
| mendel | Felix Mendelssohn | high | inferred: mendel_op62 and op53 correspond to Felix Mendelssohn's Songs without Words Op.62 and Op.53 | confirmed by the author 2026-11-27 |
| mond | Ludwig van Beethoven | medium | inferred: mond looks like Mondschein (Moonlight Sonata, Op.27 No.2); 1 to 3 look like movements | confirmed by the author 2026-11-27 |
| mos | Moritz Moszkowski | medium | inferred: mos_op36_6 looks like Moszkowski Op.36 | confirmed by the author 2026-11-27 |
| muss | Modest Mussorgsky | medium | inferred: muss looks like Mussorgsky; which pieces 1 to 5 are is not known | confirmed by the author 2026-11-27 |
| mz | Wolfgang Amadeus Mozart | high | inferred: mz_311, 330 to 333, 545 and 570 correspond to Mozart's K. numbers | confirmed by the author 2026-11-27 |
| pathetique | Ludwig van Beethoven | high | inferred: Pathétique (Beethoven Op.13) | confirmed by the author 2026-11-27 |
| schu | Franz Schubert | medium | inferred: schu_143 looks like Schubert's Sonata Op.143 (D 784); schu could also mean Schumann | confirmed by the author 2026-11-27 |
| schub | Franz Schubert | high | inferred: schub_d760 and d960 correspond to Schubert's D numbers | confirmed by the author 2026-11-27 |
| schuim | Franz Schubert | medium | inferred: schuim looks like Schubert's Impromptus | confirmed by the author 2026-11-27 |
| schumm | Franz Schubert | medium | inferred: schumm looks like Schubert's Moments musicaux | confirmed by the author 2026-11-27 |
| scn | Robert Schumann | medium | inferred: scn15 and scn16 look like Schumann Op.15 (Kinderszenen) and Op.16 (Kreisleriana) | confirmed by the author 2026-11-27 |
| ty | Pyotr Ilyich Tchaikovsky | medium | inferred: ty_ is followed by German month names, which looks like Tchaikovsky's The Seasons | confirmed by the author 2026-11-27 |
| waldstein | Ludwig van Beethoven | high | inferred: Waldstein Sonata (Beethoven Op.53) | confirmed by the author 2026-11-27 |

### overrides/composer_overrides.csv (16)

| MAESTRO string | Roles | Decision | Note | Basis |
|---|---|---|---|---|
| Charles Gounod / Franz Liszt | composer_main Charles Gounod, arranger Franz Liszt | set_roles | (empty) | no suggestion in the archived queue |
| Franz Schubert / Leopold Godowsky | composer_main Franz Schubert, arranger Leopold Godowsky | set_roles | (empty) | no suggestion in the archived queue |
| Fritz Kreisler / Sergei Rachmaninoff | composer_main Fritz Kreisler, arranger Sergei Rachmaninoff | set_roles | (empty) | no suggestion in the archived queue |
| Georges Bizet / Vladimir Horowitz | composer_main Vladimir Horowitz, arranger (none) | set_roles | based on Bizet | no suggestion in the archived queue |
| Giuseppe Verdi / Franz Liszt | composer_main Franz Liszt, arranger (none) | set_roles | based on Verdi | no suggestion in the archived queue |
| Isaac Albéniz / Leopold Godowsky | composer_main Isaac Albéniz, arranger Leopold Godowsky | set_roles | (empty) | no suggestion in the archived queue |
| Johann Strauss / Alfred Grünfeld | composer_main Alfred Grünfeld, arranger (none) | set_roles | based on Johann Strauss II | no suggestion in the archived queue |
| Mikhail Glinka / Mily Balakirev | composer_main Mikhail Glinka, arranger Mily Balakirev | set_roles | (empty) | no suggestion in the archived queue |
| Niccolò Paganini / Franz Liszt | composer_main Niccolò Paganini, arranger Franz Liszt | set_roles | (empty) | no suggestion in the archived queue |
| Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | composer_main Nikolai Rimsky-Korsakov, arranger Sergei Rachmaninoff | set_roles | (empty) | no suggestion in the archived queue |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | composer_main Pyotr Ilyich Tchaikovsky, arranger Mikhail Pletnev | set_roles | (empty) | no suggestion in the archived queue |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | composer_main Pyotr Ilyich Tchaikovsky, arranger Sergei Rachmaninoff | set_roles | (empty) | no suggestion in the archived queue |
| Richard Wagner / Franz Liszt | composer_main Richard Wagner, arranger Franz Liszt | set_roles | (empty) | no suggestion in the archived queue |
| Robert Schumann / Franz Liszt | composer_main Robert Schumann, arranger Franz Liszt | set_roles | (empty) | no suggestion in the archived queue |
| Sergei Rachmaninoff / Vyacheslav Gryaznov | composer_main Sergei Rachmaninoff, arranger Vyacheslav Gryaznov | set_roles | (empty) | no suggestion in the archived queue |
| Sergei Rachmaninoff / György Cziffra | composer_main Nikolai Rimsky-Korsakov, arranger György Cziffra | set_roles | MAESTRO label likely wrong: Flight of the Bumblebee is by Rimsky-Korsakov; this is Cziffra's own transcription | no suggestion in the archived queue |

## 4. Rows of class (b)

### validation/imslp_category_map.csv (29)

| Label | Mapped to | Rule | Note |
|---|---|---|---|
| Basque people | País Vasco | rule 2 | IMSLP describes this category as people from the Basque Country who are also classified as Spanish or French, but 9 people on IMSLP have only this category, so it is mapped to País Vasco as in MusicBrainz (rule 2). |
| Bohemian people | Czechia | rule 3 | (empty) |
| Catalan people | Spain | rule 3 | (empty) |
| Corsican people | France | rule 3 | (empty) |
| Curaçolean people | Curaçao | rule 1 | (empty) |
| Dominican people | Dominican Republic | rule 1 | IMSLP: people from the Dominican Republic. Checked on IMSLP 2026-11-25. |
| English people | England | rule 2 | (empty) |
| Flemish people | Flanders | rule 2 | (empty) |
| Friulian people | Friulian people | rule 5 | Rule 5: regional label (Friuli, Italy), not in the rule 3 list; kept as its own label. |
| Galician people | Galicia | rule 2 | IMSLP: people from the region of Galicia in Spain; all are also in Spanish people. Checked on IMSLP 2026-11-25. |
| Gascon people | Gascon people | rule 5 | Rule 5: regional label (Gascony, France), not in the rule 3 list; kept as its own label. |
| Hawaiian people | United States | rule 3 | (empty) |
| Hong Konger people | Hong Konger people | rule 5 | Rule 5: MB has no Country named Hong Kong; kept as its own label. |
| Korean people | Korean people | rule 5 | Rule 5: North and South are not distinguished and there is no matching MB country name; kept as its own label. |
| Macedonian people | North Macedonia | rule 1 | IMSLP: people from North Macedonia. Checked on IMSLP 2026-11-25. |
| Manx people | Isle of Man | rule 1 | MB records Isle of Man as a Country. |
| Neapolitan people | Italy | rule 3 | (empty) |
| Palestinian people | Palestine | rule 1 | (empty) |
| Prussian people | Germany | rule 3 | (empty) |
| Puerto Rican people | Puerto Rico | rule 1 | (empty) |
| Roman people | Roman people | rule 5 | IMSLP: people from ancient Rome. Kept as its own label (rule 5). |
| Scottish people | Scotland | rule 2 | (empty) |
| Slovincian people | Slovincian people | rule 5 | Rule 5: ethnic label (Slovincians of Pomerania), not in the rule 3 list; kept as its own label. |
| Sorbian people | Germany | rule 3 | (empty) |
| Soviet people | Soviet Union | rule 3 | (empty) |
| Taiwanese people | Taiwan | rule 1 | (empty) |
| Transnistrian people | Moldova | rule 3 | (empty) |
| Walloon people | Wallonie | rule 2 | (empty) |
| Welsh people | Wales | rule 2 | (empty) |

### validation/region_map.csv (24)

| Label | Region | Note |
|---|---|---|
| Curaçao | Latin America and the Caribbean | M49 Caribbean; from general knowledge |
| Czechoslovakia | Europe | Historical state, not in M49; its territory is now Czechia and Slovakia (M49 Eastern Europe); from general knowledge |
| East Germany | Europe | Historical state, not in M49; its territory is now part of Germany (M49 Western Europe); from general knowledge |
| England | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge |
| Flanders | Europe | Not an M49 entry: part of Belgium (M49 Western Europe); from general knowledge |
| Friulian people | Europe | IMSLP label kept as its own label; Friuli is in Italy (M49 Southern Europe); from general knowledge |
| Galicia | Europe | Not an M49 entry: part of Spain (M49 Southern Europe); from general knowledge |
| Gascon people | Europe | IMSLP label kept as its own label; Gascony is in France (M49 Western Europe); from general knowledge |
| Hong Konger people | Asia | IMSLP label kept as its own label; Hong Kong is in M49 Eastern Asia; from general knowledge |
| Isle of Man | Europe | M49 Northern Europe; from general knowledge |
| Kingdom of the Netherlands | Europe | Not an M49 entry (M49 lists the Netherlands); most of its territory and population is in the Netherlands in Europe; from general knowledge |
| Korean people | Asia | IMSLP label kept as its own label; both Koreas are in M49 Eastern Asia; from general knowledge |
| Northern Ireland | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge |
| Palestine | Asia | M49 Western Asia; from general knowledge |
| País Vasco | Europe | Not an M49 entry: part of Spain (M49 Southern Europe); from general knowledge |
| Puerto Rico | Latin America and the Caribbean | M49 Caribbean; from general knowledge |
| Québec | Northern America | Not an M49 entry: part of Canada (M49 Northern America); from general knowledge |
| Roman people | Europe | IMSLP label kept as its own label (ancient Rome); Rome is in Italy (M49 Southern Europe); from general knowledge |
| Scotland | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge |
| Slovincian people | Europe | IMSLP label kept as its own label; the Slovincians lived in Pomerania, now in Poland (M49 Eastern Europe); from general knowledge |
| Soviet Union | Europe | Historical state, not in M49; most of its territory is now the Russian Federation, which M49 places in Eastern Europe; from general knowledge |
| Taiwan | Asia | Not listed separately in M49; placed in Eastern Asia; from general knowledge |
| Wales | Europe | Not an M49 entry: part of the United Kingdom (M49 Northern Europe); from general knowledge |
| Wallonie | Europe | Not an M49 entry: part of Belgium (M49 Western Europe); from general knowledge |

## 5. Which judgements change the data behind the results

**Change matches, nationalities or regions (used by the scripts that make the result tables):**

- `validation/stage1_r3_review.csv`, all 121 rows: applied by `stage1_r3_review.load_reviewed_map` whenever an r3 match table is read (IMSLP solo piano list, GiantMIDI re-run, GiantMIDI-Piano composer list); 119 rejects remove matches and 2 accepts add them, so they change the matched composers, their MB nationality and birth year, and every table built on them.
- `validation/pbscr_review.csv`, all 13 rows: applied by `stage1_composer_alignment_pbscr.load_reviewed_pbscr` (12 rejects, 1 accept).
- `validation/pbscr_new_only_judgments.csv`: only the 1 "wrong" row (Adams, Arthur), through its reject in `pbscr_review.csv`. The 34 "correct" and 2 "cannot judge" rows keep the matches as they were.
- The random sample and the risky list: only through their 70 reject rows in the review table (rows 43 to 112). The 84 sample judgements without a row and the 191 risky composers kept change nothing.
- `validation/imslp_category_map.csv`, all 130 rows: read by `bias_nationality_merged.py` and `make_results_tables.py`; they set the merged nationality of every composer without an MB nationality.
- `validation/region_map.csv`, all 125 rows: read by `make_results_tables.py` and `bias_era_sources.py`; they set the region in tables 8, 10, 13 and 14 and in the figures drawn from them.
- SMD and MAPS assignments: the two CSVs are not read by any script, but the same assignments are the constants `SMD_SUGGEST` and `MAPS_PREFIX` in `bias_new_corpora.py`, which set which MB composers SMD and MAPS contain and so their nationalities, birth years and regions.
- `overrides/composer_overrides.csv`, all 28 rows: read by `stage1_composer_alignment.py`; they decide which MB composer each MAESTRO "A / B" row is counted for. For example the row "Georges Bizet / Vladimir Horowitz" (Carmen Variations) makes Horowitz a MAESTRO composer.

**Only in the documentation and table 11 (or table 7), with no effect on matches, nationalities or regions:**

- `validation/manual_checked_vs_mb_review_r3.csv`: the classification of the 130 disagreements; used in table 7, in the table 11 row on MB-side errors (with `out/bias_chapter/giantmidi_error_side.csv`) and in `nationality_comparison_r3.md`, section 6. MB nationality is used for these composers whatever the class.
- `validation/nationality_accuracy_judgments.csv`: the nationality accuracy rows of table 11 and `docs/METHODS.md`.
- `validation/unmatched_audit_judgments.csv`: the unmatched rows of table 11; no match was added from it (`stage1_composer_alignment_r2.py` reads it only to check that it equals the sample).
- The tallies of the random sample (`validation/review_tallies.csv`): the random-sample rows of table 11.
- The 34 "correct" and 2 "cannot judge" rows of `validation/pbscr_new_only_judgments.csv`: the PBSCR row of table 11.
- The risky-list tallies (9 cannot judge, 182 correct): only `docs/METHODS.md`, section 4.4; table 11 has no risky-list row.

Script: run from the project folder by Claude Code on 2026-11-28; it reads only the files above and checks their row counts and the expected counts of classes (11 project-data rows in the classification table, 12 and 16 MAESTRO roles), and stops otherwise.
