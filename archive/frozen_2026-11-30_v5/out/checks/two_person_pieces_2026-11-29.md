# Pieces that involve two people in MAESTRO, SMD and MAPS (read-only check, 2026-11-29)

Purpose A (conference presentation and thesis corpus chapter). Written by Claude Code on 2026-11-29 at commit 00224e5. Read only: no data, table, override or document was changed, nothing was fetched from the network, and nothing was committed. The local MusicBrainz mirror was read (SELECT only) to look up the nationality of arrangers who are not in the composer master table. Every count below is computed by a scratch script from the files named; the judgements of who is the original author and who wrote the piano piece are Claude Code's, and each one names the source it rests on.

## 1. Which lists have composers assigned by this project

| List | Where the composer key comes from | Code | Roles assigned piece by piece? |
|---|---|---|---|
| IMSLP solo piano list | column Composer of raw/imslp_piano_solo.csv, which is the IMSLP category page name of the work page (CLAUDE.md section 5 A) | stage1_composer_alignment.py line 1202 | no |
| GiantMIDI candidate list (2026 re-run) | surname and firstname of raw/full_music_pieces.tsv, written by the GiantMIDI crawler from IMSLP category pages | stage1_composer_alignment.py line 1207 | no |
| GiantMIDI-Piano composer list | composer_name of raw/composers_manually_checked.csv (the GiantMIDI-Piano authors' file); the project only splits it into 'Surname, Given' (source_split_key) | stage1_composer_alignment_r3.py lines 487 to 509 | no |
| PBSCR (full metadata) | top-level keys of raw/PBSCR_all_metadata.json (IMSLP composer category names, decoded) | stage1_composer_alignment_pbscr.py lines 97 to 103 | no |
| PBSCR 100-composer list | the 100 lines of raw/pbscr/100_class_list.txt (the PBSCR authors' file), decoded the same way | make_results_tables.py lines 65, 560 | no |
| MAESTRO | canonical_composer of raw/maestro-v3.0.0.csv; for the 27 strings of the form 'A / B' the composer and arranger are set by hand | overrides/composer_overrides.csv rows 2 to 29 (decision set_roles), applied in stage1_composer_alignment.py lines 776 to 814 and 1213 to 1219 | yes, for the 27 'A / B' strings (one string by title) |
| SMD | file-name prefix mapped by hand to one MB composer | bias_new_corpora.py SMD_SUGGEST, lines 53 to 66; used in bias_nationality_merged.py line 183 | yes, one composer per file-name prefix |
| MAPS (MUS subset) | piece-code prefix mapped by hand to MB composers | bias_new_corpora.py MAPS_PREFIX, lines 76 to 113; used in bias_nationality_merged.py line 192 | yes, one composer per prefix (five for bk) |

In the first five lists the project never chooses between an original composer and an arranger: the key is whatever name the source gives. For the two IMSLP-based lists (and PBSCR) that name is the IMSLP category under which the work page sits, so these lists follow IMSLP's own placement of arrangements (rule 3 below) by construction. CLAUDE.md section 6 records that for 26 IMSLP rows the IMSLP Composer is the arranger according to MusicBrainz.

## 2. How the pieces were found

- **MAESTRO, 'A / B' strings.** The three listed sources cover the same 27 strings: overrides/composer_overrides.csv has 28 set_roles rows (21 with an arranger, 7 with a note and no arranger, among them 'based on Paganini', 'based on Verdi', 'based on Bizet' twice, 'based on Johann Strauss II', 'theme by Fischer', 'on the name BACH'); out/stage1_composer/maestro_composite_roles.csv has 49 (string, title) rows; out/stage1_composer/maestro_composite_review.csv has 27 strings; raw/maestro-v3.0.0.csv has 54 rows with ' / ' in canonical_composer. After removing duplicates: **49 (string, title) groups, 54 rows**.
- **MAESTRO, single-composer rows (added by Claude Code; the round's sources do not list them).** A string without ' / ' can still be a two-person piece. 35 (composer, title) groups, 42 rows, were added on one of two grounds: stage 2 shows a second person (is_arrangement yes, the matched MB work has another composer, or another arranger is attached to it; 11 groups), or the title or the matched MB work name names another composer or another composer's work (Paganini, Rigoletto or Verdi, Don Juan, Handel, Duport, Fischer, Dezède; 24 groups). Titles that only contain a word such as Fantasy, Variations or Etude, with no second person visible (for example Schumann's Fantasie Op. 17, Beethoven's 32 Variations WoO 80 on an original theme, Chopin's Études, Schumann's Abegg Variations on a name), are not included: 157 of the 807 single-composer groups have such a word (Paraphrase, Réminiscences, Fantasy, Fantasie, Fantasia, Variations, Transcription, Étude, arr., Arrangement, edition), and 135 of them were left out for this reason.
- **SMD.** Of the 50 file names in raw/SMD_files.csv (SMD has no other metadata in the project), one names another composer's material: Liszt_VariationenBachmotivWeinenKlagenSorgenZagen. validation/en/smd_composers.csv and SMD_SUGGEST assign Liszt. Mozart_KV265 and Mozart_KV398 are variation sets whose file names do not say whose theme they use; they are not counted (section 6).
- **MAPS.** Of the 160 piece codes (pieces listed on the archived piano-midi.de pages, in validation/en/maps_prefixes_sources.csv, column pieces_on_page), 11 involve a second person: liz_et1 to liz_et6 ('Grandes Etudes de Paganini') and the five Christmas fantasias bk_xmas1 to bk_xmas5. Titles with only a keyword (Wanderer Fantasy, Fantaisie-Impromptu, 7 Fantasia Op. 116, Aragon (Fantasia)) are not included.

| Corpus | Source | Groups | Rows or recordings |
|---|---|---|---|
| MAESTRO | composite string | 49 | 54 |
| MAESTRO | single-composer row | 35 | 42 |
| SMD | file name | 1 | 1 |
| MAPS | archived piano-midi.de page liszt.htm | 6 | 10 |
| MAPS | archived piano-midi.de page xmas.htm | 5 | 15 |

## 3. Every piece

Category: (a) original author recorded as composer and the other person as arranger; (b) the author of the piano piece recorded as composer, with a 'based on' type note or no note; (c) other. 'Original author' is only what a named source shows, otherwise unknown. IMSLP page: an IMSLP work page archived under external/; its Composer is the composer in the page title the request ended on (after redirects).

| # | Corpus | Composer string | Title | Rows | Recorded now | Stage 2 MB work | IMSLP page | Original author (source) | Author of the piano piece | Title words | Cat. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MAESTRO | Charles Gounod / Franz Liszt | Faust Waltz | 1 | Charles Gounod; arranger Franz Liszt (override row 2) | e0626af4 Valse de l’opéra “Faust”, S. 407 | 046_imslp_work_Valse_de_l_op_ra_Faust_S.407_Liszt_Franz_.json (Composer Charles Gounod) | Charles Gounod (composer string; IMSLP 046 (Arranger Liszt on Gounod's Faust page)) | Franz Liszt | none | a |
| 2 | MAESTRO | Felix Mendelssohn / Sergei Rachmaninoff | Scherzo | 1 | Felix Mendelssohn; arranger Sergei Rachmaninoff (override row 3) | 4c6f108a Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | not archived | Felix Mendelssohn (composer string; MB work name 'transcribed from Mendelssohn's Scherzo') | Sergei Rachmaninoff | none | a |
| 3 | MAESTRO | Felix Mendelssohn / Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | 1 | Felix Mendelssohn; arranger Sergei Rachmaninoff (override row 3) | 4c6f108a Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | not archived | Felix Mendelssohn (composer string; MB work name 'transcribed from Mendelssohn's Scherzo') | Sergei Rachmaninoff | none | a |
| 4 | MAESTRO | Felix Mendelssohn / Sergei Rachmaninoff | Scherzo from Mendelssohn's "Midsummer Night's Dream" | 1 | Felix Mendelssohn; arranger Sergei Rachmaninoff (override row 3) | 4c6f108a Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | not archived | Felix Mendelssohn (composer string; MB work name 'transcribed from Mendelssohn's Scherzo') | Sergei Rachmaninoff | none | a |
| 5 | MAESTRO | Franz Liszt / Camille Saint-Saëns | Danse Macabre S555/R240 | 1 | Camille Saint-Saëns; arranger Franz Liszt (override row 4) | fd5d01fb Danse macabre, S. 555, R. 240 | not archived | Camille Saint-Saëns (composer string; MB work composer Saint-Saëns (Liszt S. 555)) | Franz Liszt | none | a |
| 6 | MAESTRO | Franz Liszt / Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 1 | Franz Liszt; arranger Vladimir Horowitz (override row 5) | 5454927e 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" | not archived | Franz Liszt (composer string; title '(Horowitz edition)'; both versions are for piano) | Vladimir Horowitz | edition, Edition | a |
| 7 | MAESTRO | Franz Liszt / Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | Franz Liszt; arranger Vladimir Horowitz (override row 5) | d23ccbb1 Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | not archived | Franz Liszt (composer string; title '(Horowitz edition)'; both versions are for piano) | Vladimir Horowitz | edition, Edition | a |
| 8 | MAESTRO | Franz Schubert / Franz Liszt | Der Mueller und der Bach | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | 9dd0b419 Der Müller und der Bach, S. 565 no. 2 | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 9 | MAESTRO | Franz Schubert / Franz Liszt | Die Forelle | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | aec5116d Die Forelle, S. 564 | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 10 | MAESTRO | Franz Schubert / Franz Liszt | Fruelingsglaube, Die Junge Nonne | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | 18ce5e81 12 Lieder von Franz Schubert, S. 558 | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 11 | MAESTRO | Franz Schubert / Franz Liszt | Gretchen am Spinnrade | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | d21e89df Gretchen am Spinnrade, S. 558 Nr. 8 | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 12 | MAESTRO | Franz Schubert / Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 | Franz Schubert; arranger Franz Liszt (override row 6) | none (override_reject) | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | Transcription | a |
| 13 | MAESTRO | Franz Schubert / Franz Liszt | Staendchen from Schwannengesang, R245/7 | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | 759b2e05 Schwanengesang, S. 560: No. 7. Ständchen | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 14 | MAESTRO | Franz Schubert / Franz Liszt | Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | 1 | Franz Schubert; arranger Franz Liszt (override row 6) | fee23952 Ständchen von Shakespeare, S. 558 Nr. 9 | not archived | Franz Schubert (composer string; MB work composer Schubert, Liszt S. numbers) | Franz Liszt | none | a |
| 15 | MAESTRO | Franz Schubert / Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 1 | Franz Schubert; arranger Leopold Godowsky (override row 7) | 07bd01cc 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato | 047_imslp_work_Moments_musicaux_D.780_Schubert_Franz_.json (Composer Franz Schubert) | Franz Schubert (composer string; IMSLP 047 (Arranger Godowsky); both versions are for piano) | Leopold Godowsky | none | a |
| 16 | MAESTRO | Fritz Kreisler / Sergei Rachmaninoff | Liebesfreud | 1 | Fritz Kreisler; arranger Sergei Rachmaninoff (override row 8) | 164b33f2 Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | 048_imslp_work_Liebesfreud_Kreisler_Fritz_.json (Composer Fritz Kreisler) | Fritz Kreisler (composer string; IMSLP 048 (For Piano (Rachmaninoff))) | Sergei Rachmaninoff | none | a |
| 17 | MAESTRO | Georges Bizet / Ferruccio Busoni | Sonatina No. 6, BV284 “Fantasia da Camera super Carmen” | 1 | Ferruccio Busoni; note 'based on Bizet' (override row 9) | bed09703 Sonatina no. 6 "Kammer-Fantasie über Carmen", BV 284 | not archived | Georges Bizet (composer string; title 'super Carmen'; override note 'based on Bizet') | Ferruccio Busoni | Fantasia, super | b |
| 18 | MAESTRO | Georges Bizet / Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet | 1 | Georges Bizet; arranger Moritz Moszkowski (override row 10) | none (override_reject) | not archived | Georges Bizet (composer string; title 'by Georges Bizet') | Moritz Moszkowski | none | a |
| 19 | MAESTRO | Georges Bizet / Vladimir Horowitz | Carmen Variations | 1 | Vladimir Horowitz; note 'based on Bizet' (override row 11) | 71cbac8d Variations on a Theme from Carmen | not archived | Georges Bizet (composer string; override note 'based on Bizet') | Vladimir Horowitz | Variations, Variation | b |
| 20 | MAESTRO | Giuseppe Verdi / Franz Liszt | Rigoletto Parap. | 1 | Franz Liszt; note 'based on Verdi' (override row 12) | 7d2dae89 Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 049_imslp_work_Paraphrase_de_concert_sur_Rigoletto_S.434_Liszt_Franz_.json (Composer Franz Liszt) | Giuseppe Verdi (composer string; IMSLP 049 ('based on the quartet ... from the opera')) | Franz Liszt | none | b |
| 21 | MAESTRO | Isaac Albéniz / Leopold Godowsky | Tango | 1 | Isaac Albéniz; arranger Leopold Godowsky (override row 13) | 3abb6340 España, seis hojas de álbum, op. 165: II. Tango | 050_imslp_work_Espa_a_Op.165_Alb_niz_Isaac_.json (Composer Isaac Albéniz) | Isaac Albéniz (composer string; IMSLP 050 (Arranger Godowsky); both versions are for piano) | Leopold Godowsky | none | a |
| 22 | MAESTRO | Johann Christian Fischer / Wolfgang Amadeus Mozart | 12 Variations on a Theme from a Menuet by Fischer | 1 | Wolfgang Amadeus Mozart; note 'theme by Fischer' (override row 14) | 9644a1db 12 Variations on J. C. Fischer: Minuet for Piano in C major, K. 189a/179 | not archived | Johann Christian Fischer (composer string; title 'Theme from a Menuet by Fischer') | Wolfgang Amadeus Mozart | Variations, Variation, theme, Theme | b |
| 23 | MAESTRO | Johann Sebastian Bach / Egon Petri | "Sheep May Safely Graze" | 1 | Johann Sebastian Bach; arranger Egon Petri (override row 15) | 6615a64b Sheep May Safely Graze | not archived | Johann Sebastian Bach (composer string; title 'from Bach's Birthday Cantata') | Egon Petri | none | a |
| 24 | MAESTRO | Johann Sebastian Bach / Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | 1 | Johann Sebastian Bach; arranger Egon Petri (override row 15) | 6615a64b Sheep May Safely Graze | not archived | Johann Sebastian Bach (composer string; title 'from Bach's Birthday Cantata') | Egon Petri | none | a |
| 25 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645 | 1 | Johann Sebastian Bach; arranger Ferruccio Busoni (override row 16) | 4d11e286 Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2 | not archived | Johann Sebastian Bach (composer string; MB work names with BWV and BV numbers) | Ferruccio Busoni | none | a |
| 26 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | Chaconne BWV1004 | 1 | Johann Sebastian Bach; arranger Ferruccio Busoni (override row 16) | 85ab65cb Chaconne, BWV 1004, BV B24 | not archived | Johann Sebastian Bach (composer string; MB work names with BWV and BV numbers) | Ferruccio Busoni | none | a |
| 27 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | Chaconne in D Minor | 1 | Johann Sebastian Bach; arranger Ferruccio Busoni (override row 16) | 85ab65cb Chaconne, BWV 1004, BV B24 | not archived | Johann Sebastian Bach (composer string; MB work names with BWV and BV numbers) | Ferruccio Busoni | none | a |
| 28 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | Chaconne in D Minor, BWV 1004 | 1 | Johann Sebastian Bach; arranger Ferruccio Busoni (override row 16) | 85ab65cb Chaconne, BWV 1004, BV B24 | not archived | Johann Sebastian Bach (composer string; MB work names with BWV and BV numbers) | Ferruccio Busoni | none | a |
| 29 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | Toccata in DMin. | 1 | Johann Sebastian Bach; arranger Ferruccio Busoni (override row 16) | 914403ca Toccata und Fugue d-Moll, BWV 565, BV B 29 no. 2 | not archived | Johann Sebastian Bach (composer string; MB work names with BWV and BV numbers) | Ferruccio Busoni | none | a |
| 30 | MAESTRO | Johann Sebastian Bach / Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | 2 | Johann Sebastian Bach; arranger Franz Liszt (override row 28) | 3a0fa2e4 Preludes and Fugues by J. S. Bach, S. 462: No. 1 in A minor, BWV 543 | not archived | Johann Sebastian Bach (composer string; MB work 'Preludes and Fugues by J. S. Bach, S. 462') | Franz Liszt | none | a |
| 31 | MAESTRO | Johann Sebastian Bach / Franz Liszt | Var. on BACH | 1 | Franz Liszt; note 'on the name BACH' (override row 27) | none (override_reject) | not archived | unknown (title only; the override note says 'on the name BACH' (a motif, not a theme by another composer)) | Franz Liszt | none | b |
| 32 | MAESTRO | Johann Sebastian Bach / Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | 1 | Johann Sebastian Bach; arranger Myra Hess (override row 17) | 4ed21112 Jesu, Joy of Man’s Desire, from BWV 147 | not archived | Johann Sebastian Bach (composer string; title BWV 147) | Myra Hess | none | a |
| 33 | MAESTRO | Johann Strauss / Alfred Grünfeld | Soiree de Vienne, Op. 56 (Concert Paraphrase on the overture from Die Fledermaus) | 1 | Alfred Grünfeld; note 'based on Johann Strauss II' (override row 18) | a6481b65 Soirée de Vienne, op. 56 | 051_imslp_work_Soir_e_de_Vienne_Op.56_Gr_nfeld_Alfred_.json (Composer Alfred Grünfeld) | Johann Strauss II (composer string 'Johann Strauss'; IMSLP 051 ('Johann Strass' Waltz-motives from Die Fledermaus'); override note 'Johann Strauss II') | Alfred Grünfeld | Paraphrase, Concert | b |
| 34 | MAESTRO | Mikhail Glinka / Mily Balakirev | Lark | 2 | Mikhail Glinka; arranger Mily Balakirev (override row 19) | 0b53d6f5 The Lark | 052_imslp_work_Transcription_of_Glinka_s_Song_The_Lark_Balakirev_Mily_.json (Composer Mikhail Glinka) | Mikhail Glinka (composer string; IMSLP 052 (For Piano (Balakirev) on Glinka's page)) | Mily Balakirev | none | a |
| 35 | MAESTRO | Niccolò Paganini / Franz Liszt | Etude No. 6 in A Minor | 1 | Franz Liszt; note 'based on Paganini' (override row 20) | 033e587a Grandes études de Paganini, S. 141: No. 6. Variations in A minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (composer string; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | Etude | b |
| 36 | MAESTRO | Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | The Flight of the Bunble-Bee | 1 | Nikolai Rimsky-Korsakov; arranger Sergei Rachmaninoff (override row 21) | 78d4b19e Flight of the Bumblebee, TN iii/9 | 054_imslp_work_The_Tale_of_Tsar_Saltan_opera_Rimsky-Korsakov_Nikolay_.json (Composer Nikolai Rimsky-Korsakov) | Nikolai Rimsky-Korsakov (composer string; IMSLP 054 (Arranger Rachmaninoff on Rimsky-Korsakov's page)) | Sergei Rachmaninoff | none | a |
| 37 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | none | a |
| 38 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | Concert | a |
| 39 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Concert Suite from the Nutcracker | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | Concert | a |
| 40 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Intermezzo from "Nutcracker Suite" | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | none | a |
| 41 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | March from "Nutcracker Suite | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | none | a |
| 42 | MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Nutcracker Suite | 1 | Pyotr Ilyich Tchaikovsky; arranger Mikhail Pletnev (override row 22) | 3d35ba21 Klaviersuite aus “Nussknacker” | not archived | Pyotr Ilyich Tchaikovsky (composer string; MB work 'Klaviersuite aus Nussknacker' (composer Tchaikovsky)) | Mikhail Pletnev | none | a |
| 43 | MAESTRO | Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Lullaby | 1 | Pyotr Ilyich Tchaikovsky; arranger Sergei Rachmaninoff (override row 23) | 6c83ef95 Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) | 055_imslp_work_6_Romances_Op.16_Tchaikovsky_Pyotr_.json (Composer Pyotr Ilyich Tchaikovsky) | Pyotr Ilyich Tchaikovsky (composer string; IMSLP 055 (For Piano (Rachmaninoff) on Tchaikovsky's page)) | Sergei Rachmaninoff | none | a |
| 44 | MAESTRO | Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Lullaby Op. 16, No. 1 | 1 | Pyotr Ilyich Tchaikovsky; arranger Sergei Rachmaninoff (override row 23) | 6c83ef95 Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) | 055_imslp_work_6_Romances_Op.16_Tchaikovsky_Pyotr_.json (Composer Pyotr Ilyich Tchaikovsky) | Pyotr Ilyich Tchaikovsky (composer string; IMSLP 055 (For Piano (Rachmaninoff) on Tchaikovsky's page)) | Sergei Rachmaninoff | none | a |
| 45 | MAESTRO | Richard Wagner / Franz Liszt | IsoldasLiebestod | 1 | Richard Wagner; arranger Franz Liszt (override row 24) | 17b7c39d Isoldens Liebestod, S. 447 | 056_imslp_work_Isoldens_Liebestod_S.447_Liszt_Franz_.json (Composer Richard Wagner) | Richard Wagner (composer string; IMSLP 056 (Liszt's S.447 redirects to Wagner's page)) | Franz Liszt | none | a |
| 46 | MAESTRO | Richard Wagner / Franz Liszt | Isolde's Liebestod | 1 | Richard Wagner; arranger Franz Liszt (override row 24) | 17b7c39d Isoldens Liebestod, S. 447 | 056_imslp_work_Isoldens_Liebestod_S.447_Liszt_Franz_.json (Composer Richard Wagner) | Richard Wagner (composer string; IMSLP 056 (Liszt's S.447 redirects to Wagner's page)) | Franz Liszt | none | a |
| 47 | MAESTRO | Robert Schumann / Franz Liszt | Widmung | 1 | Robert Schumann; arranger Franz Liszt (override row 25) | 14197202 Widmung (Liebeslied), S. 566 | 057_imslp_work_Widmung_S.566_Liszt_Franz_.json (Composer Robert Schumann) | Robert Schumann (composer string; IMSLP 057 (Liszt's S.566 redirects to Schumann's page)) | Franz Liszt | none | a |
| 48 | MAESTRO | Sergei Rachmaninoff / György Cziffra | Flight of B.B. | 1 | Nikolai Rimsky-Korsakov; arranger György Cziffra; note 'MAESTRO label likely wrong: Flight of the Bumblebee is by Rimsky-Korsakov; this is Cziffra's own transcription' (override row 29) | 4b7bf903 Flight of the Bumblebee | 059_imslp_work_Flight_of_the_Bumblebee_-_Cziffra_He_Jiaju_.json (Composer Nikolai Rimsky-Korsakov) | Nikolai Rimsky-Korsakov (composer string says Rachmaninoff; IMSLP 059 (Cziffra's version on Rimsky-Korsakov's page); MB work composer Rimsky-Korsakov) | György Cziffra | none | a |
| 49 | MAESTRO | Sergei Rachmaninoff / Vyacheslav Gryaznov | Italian Polka | 1 | Sergei Rachmaninoff; arranger Vyacheslav Gryaznov (override row 26) | d508a290 Polka italienne in E-flat major, TN ii/21 | 058_imslp_work_Polka_italienne_Rachmaninoff_Sergei_.json (Composer Sergei Rachmaninoff) | Sergei Rachmaninoff (composer string; IMSLP 058 (Polka italienne, Rachmaninoff, piano 4 hands)) | Vyacheslav Gryaznov | none | a |
| 50 | MAESTRO | César Franck | Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne | 1 | César Franck | 6ef78bda Prélude, Fugue et Variation, op. 18, FWV 30, CFF 30b | not archived | César Franck (title ('Arrangement Delle Vigne'); stage 2 is_arrangement yes) | Delle Vigne | Variation, Arrangement | c |
| 51 | MAESTRO | Franz Liszt | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | Franz Liszt | 83279d7d 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor | not archived | Franz Liszt (title ('arr. Volodos'); stage 2 is_arrangement yes; both versions are for piano) | Arcadi Volodos | arr. | c |
| 52 | MAESTRO | Franz Liszt | Tristan and Isolde - Liebestod, S.447 | 1 | Franz Liszt | 17b7c39d Isoldens Liebestod, S. 447 | 056_imslp_work_Isoldens_Liebestod_S.447_Liszt_Franz_.json (Composer Richard Wagner) | Richard Wagner (MB work composer Wagner, Liszt as instrument arranger; IMSLP 056) | Franz Liszt | none | b |
| 53 | MAESTRO | Franz Schubert | "Der Mueller und der Bach" | 1 | Franz Schubert | 9dd0b419 Der Müller und der Bach, S. 565 no. 2 | not archived | Franz Schubert (MB work 'Der Müller und der Bach, S. 565 no. 2' with Liszt as arranger) | Franz Liszt | none | c |
| 54 | MAESTRO | Franz Schubert | "Erlkoenig" | 1 | Franz Schubert | 881ce157 Erlkönig, S. 558 Nr. 4 | not archived | Franz Schubert (MB work 'Erlkönig, S. 558 Nr. 4' with Liszt as instrument arranger) | Franz Liszt | none | c |
| 55 | MAESTRO | Franz Schubert | "Gretchen am Spinnrade" | 1 | Franz Schubert | d21e89df Gretchen am Spinnrade, S. 558 Nr. 8 | not archived | Franz Schubert (MB work 'Gretchen am Spinnrade, S. 558 Nr. 8' with Liszt as arranger) | Franz Liszt | none | c |
| 56 | MAESTRO | Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | 1 | Franz Schubert | 1994b141 Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito | not archived | Franz Schubert (MB work 'Soirées de Vienne, S. 427: No. 6' (composer Liszt); stage 2 override note) | Franz Liszt | none | c |
| 57 | MAESTRO | Isaac Albéniz | Navarra | 1 | Isaac Albéniz | 22c0f6e6 Navarra, B. 49 | not archived | Isaac Albéniz (MB work 'Navarra, B. 49' has two composers, Séverac and Albéniz) | Déodat de Séverac | none | c |
| 58 | MAESTRO | Sergei Rachmaninoff | Polka de "W.R." | 1 | Sergei Rachmaninoff | 066d503d Polka de W.R., TN ii/18 | not archived | Franz Behr (MB work 'Polka de W.R., TN ii/18', composer Franz Behr, Rachmaninoff as instrument arranger) | Sergei Rachmaninoff | none | b |
| 59 | MAESTRO | Sergei Rachmaninoff | Polka de W. R. | 1 | Sergei Rachmaninoff | 066d503d Polka de W.R., TN ii/18 | not archived | Franz Behr (same) | Sergei Rachmaninoff | none | b |
| 60 | MAESTRO | Sergei Rachmaninoff | Polka de W.R. | 1 | Sergei Rachmaninoff | 066d503d Polka de W.R., TN ii/18 | not archived | Franz Behr (same) | Sergei Rachmaninoff | none | b |
| 61 | MAESTRO | Franz Liszt | "La Campanella" | 3 | Franz Liszt | b6a880ce Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | none | b |
| 62 | MAESTRO | Franz Liszt | Grandes Etudes de Paganini, S. 141 | 1 | Franz Liszt | 5346c5d4 Grandes études de Paganini, S. 141 | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | Etude | b |
| 63 | MAESTRO | Franz Liszt | Grandes ètudes de Paganini No. 3 "La Campanella", S. 141 | 2 | Franz Liszt | b6a880ce Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | none | b |
| 64 | MAESTRO | Franz Liszt | Grandes ètudes de Paganini No. 3 La Campanella, S. 141 | 1 | Franz Liszt | b6a880ce Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | none | b |
| 65 | MAESTRO | Franz Liszt | Grandes études de Paganini, No. 3 "La campanella", S.141/3 | 3 | Franz Liszt | b6a880ce Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | Étude | b |
| 66 | MAESTRO | Franz Liszt | Paganini Etude No. 3, S. 141/3 "La Campanella" | 2 | Franz Liszt | b6a880ce Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title and MB work name 'Grandes études de Paganini'; IMSLP 053 ('Based on Paganini works')) | Franz Liszt | Etude | b |
| 67 | MAESTRO | Franz Liszt | Paraphrase de concert sur Rigoletto, S.434 | 1 | Franz Liszt | 7d2dae89 Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 049_imslp_work_Paraphrase_de_concert_sur_Rigoletto_S.434_Liszt_Franz_.json (Composer Franz Liszt) | Giuseppe Verdi (MB work name 'Konzert-Paraphrase über Verdis "Rigoletto"'; IMSLP 049) | Franz Liszt | Paraphrase, Concert | b |
| 68 | MAESTRO | Franz Liszt | Rem. of Don Juan | 1 | Franz Liszt | 6cc8e1aa Réminiscences de Don Juan, S. 418 | not archived | unknown (title names the opera Don Juan, not its composer; MB work composer Liszt) | Franz Liszt | none | b |
| 69 | MAESTRO | Franz Liszt | Rigoletto Paraphrase | 1 | Franz Liszt | 7d2dae89 Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 049_imslp_work_Paraphrase_de_concert_sur_Rigoletto_S.434_Liszt_Franz_.json (Composer Franz Liszt) | Giuseppe Verdi (MB work name 'Konzert-Paraphrase über Verdis "Rigoletto"'; IMSLP 049) | Franz Liszt | Paraphrase | b |
| 70 | MAESTRO | Franz Liszt | Rigoletto Paraphrase, S. 434 | 1 | Franz Liszt | 7d2dae89 Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 049_imslp_work_Paraphrase_de_concert_sur_Rigoletto_S.434_Liszt_Franz_.json (Composer Franz Liszt) | Giuseppe Verdi (MB work name 'Konzert-Paraphrase über Verdis "Rigoletto"'; IMSLP 049) | Franz Liszt | Paraphrase | b |
| 71 | MAESTRO | Franz Liszt | Rigoletto-Paraphrase | 1 | Franz Liszt | 7d2dae89 Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 049_imslp_work_Paraphrase_de_concert_sur_Rigoletto_S.434_Liszt_Franz_.json (Composer Franz Liszt) | Giuseppe Verdi (MB work name 'Konzert-Paraphrase über Verdis "Rigoletto"'; IMSLP 049) | Franz Liszt | Paraphrase | b |
| 72 | MAESTRO | Franz Liszt | Réminiscences de Don Juan, S.418 | 1 | Franz Liszt | 6cc8e1aa Réminiscences de Don Juan, S. 418 | not archived | unknown (title names the opera Don Juan, not its composer; MB work composer Liszt) | Franz Liszt | Réminiscences | b |
| 73 | MAESTRO | Johannes Brahms | Paganini Variations, Op. 35 Book 2 | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation | b |
| 74 | MAESTRO | Johannes Brahms | Paganini Variations, Op. 35 Book II | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation | b |
| 75 | MAESTRO | Johannes Brahms | Paganini Variations, Op. 35 Books I and II | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation | b |
| 76 | MAESTRO | Johannes Brahms | Variations and Fugue on the Theme of Händel, Op. 24 | 1 | Johannes Brahms | 7fc5a01f Variations and Fugue on a Theme by Handel, op. 24 | not archived | George Frideric Handel (title and MB work name 'on a Theme by Handel') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 77 | MAESTRO | Johannes Brahms | Variations and Fugue on the theme of Handel, Op. 24 | 1 | Johannes Brahms | 7fc5a01f Variations and Fugue on a Theme by Handel, op. 24 | not archived | George Frideric Handel (title and MB work name 'on a Theme by Handel') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 78 | MAESTRO | Johannes Brahms | Variations on a Theme by Paganini, Op. 35 Book II | 2 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 79 | MAESTRO | Johannes Brahms | Variations on a Theme by Paganini, Op. 35, Book II | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 80 | MAESTRO | Johannes Brahms | Variations on a Theme by Paganini, Op. 35, Volumes 1 & 2 | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 81 | MAESTRO | Johannes Brahms | Variations on a theme by Paganini (Books I & II) | 1 | Johannes Brahms | 3667b340 Variations on a Theme by Paganini, op. 35 | not archived | Niccolò Paganini (title and MB work name 'Variations on a Theme by Paganini') | Johannes Brahms | Variations, Variation, theme, Theme | b |
| 82 | MAESTRO | Wolfgang Amadeus Mozart | Nine Variations, K. 264 | 1 | Wolfgang Amadeus Mozart | 4c5042af 9 Variations on Nicolas Dezède: Comedie melée d'Ariettes Julie: "Lison dormait" for Piano in C major, K. 315d/264 | not archived | Nicolas Dezède (MB work name '9 Variations on Nicolas Dezède') | Wolfgang Amadeus Mozart | Variations, Variation | b |
| 83 | MAESTRO | Wolfgang Amadeus Mozart | Nine variations on a minuet by Duport, K537 | 1 | Wolfgang Amadeus Mozart | 6445acb3 9 Variations for Piano in D major on a Menuet by Duport, K. 573 | not archived | Duport (given name not in the source) (title and MB work name 'on a Menuet by Duport') | Wolfgang Amadeus Mozart | Variations, Variation | b |
| 84 | MAESTRO | Wolfgang Amadeus Mozart | Twelve Variations, K179 (189a) | 1 | Wolfgang Amadeus Mozart | 9644a1db 12 Variations on J. C. Fischer: Minuet for Piano in C major, K. 189a/179 | not archived | Johann Christian Fischer (MB work name '12 Variations on J. C. Fischer: Minuet') | Wolfgang Amadeus Mozart | Variations, Variation | b |
| 85 | SMD | Liszt | VariationenBachmotivWeinenKlagenSorgenZagen (file Liszt_VariationenBachmotivWeinenKlagenSorgenZagen_001_20090916-SMD.csv) | 1 | Franz Liszt | no stage 2 for SMD | not archived | Johann Sebastian Bach (file name ('Bachmotiv Weinen Klagen Sorgen Zagen': a Bach motif)) | Franz Liszt | Variationen | b |
| 86 | MAPS | prefix liz | liz_et1: Grandes Etudes de Paganini (1851) / No. 1 | 1 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 87 | MAPS | prefix liz | liz_et2: Grandes Etudes de Paganini (1851) / No. 2 | 2 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 88 | MAPS | prefix liz | liz_et3: Grandes Etudes de Paganini (1851) / No. 3 - La Campanella | 1 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 89 | MAPS | prefix liz | liz_et4: Grandes Etudes de Paganini (1851) / No. 4 | 1 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 90 | MAPS | prefix liz | liz_et5: Grandes Etudes de Paganini (1851) / No. 5 | 1 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 91 | MAPS | prefix liz | liz_et6: Grandes Etudes de Paganini (1851) / No. 6 | 4 | Franz Liszt | no stage 2 for MAPS | 053_imslp_work_Grandes_tudes_de_Paganini_S.141_Liszt_Franz_.json (Composer Franz Liszt) | Niccolò Paganini (title 'Grandes Etudes de Paganini'; IMSLP 053) | Franz Liszt | Etudes | b |
| 92 | MAPS | prefix bk | bk_xmas1: Heinrich Lichner: Fantasia of Silent Night, Holy Night, Opus 269, No. 3 | 5 | Heinrich Lichner | no stage 2 for MAPS | not archived | Franz Xaver Gruber (the carol 'Silent Night' in the title; booklet pages/007 says its melody was composed by Franz Xaver Gruber) | Heinrich Lichner | Fantasia | b |
| 93 | MAPS | prefix bk | bk_xmas2: Ferd. Keller: Christmas Fantasia | 2 | Ferd. Keller (unidentified) | no stage 2 for MAPS | not archived | unknown (title names no carol) | Ferd. Keller (unidentified) | Fantasia | b |
| 94 | MAPS | prefix bk | bk_xmas3: Robert Leonard: Christmas Fantasia, Opus 99 | 1 | Robert Leonard | no stage 2 for MAPS | not archived | unknown (booklet pages/007: 'the skillful combination of Christmas carols', no carol composer named) | Robert Leonard | Fantasia | b |
| 95 | MAPS | prefix bk | bk_xmas4: M. P. Heller: Joy of Christmas (Christmas Fantasia) | 3 | Max Paul Heller | no stage 2 for MAPS | not archived | unknown (title names no carol) | Max Paul Heller | Fantasia | b |
| 96 | MAPS | prefix bk | bk_xmas5: Gustav Lange: To Christmas (Fantasia) , Opus 172 No. 5 | 4 | Gustav Lange | no stage 2 for MAPS | 004_imslp_work_Lange_Op172.html (Composer Gustav Lange) | unknown (IMSLP 004 work title 'Fantasien über beliebte Lieder' (on popular songs), no song composer named) | Gustav Lange | Fantasia | b |

## 4. Counts by category

| Corpus | (a) groups | (a) rows | (b) groups | (b) rows | (c) groups | (c) rows |
|---|---|---|---|---|---|---|
| MAESTRO | 42 | 47 | 35 | 42 | 7 | 7 |
| SMD | 0 | 0 | 1 | 1 | 0 | 0 |
| MAPS | 0 | 0 | 11 | 25 | 0 | 0 |

- Giuseppe Verdi / Franz Liszt, Rigoletto Parap.: category (b); Niccolò Paganini / Franz Liszt, Etude No. 6 in A Minor: category (b). Both are (b): Liszt as composer, note 'based on ...'.
- MAESTRO (a) splits by string, not by kind of piece: the same kind of piece (a piano transcription of another composer's song or opera scene) is (a) for Gounod / Liszt, Wagner / Liszt and Schubert / Liszt but (b) for Verdi / Liszt and Paganini / Liszt; and Liszt's own Rigoletto and Paganini pieces under the plain string 'Franz Liszt' are (b) without a note. Among MAESTRO's (a) rows, 17 have Liszt as arranger.
- (c) are single-composer rows where MAESTRO names the original composer and the arranger is not recorded at all (Schubert songs in Liszt's transcription, Franck's Op. 18 in Delle Vigne's arrangement, Liszt's Rhapsody No. 13 in Volodos's arrangement, Liszt's Soirées de Vienne No. 6 under Schubert), and Albéniz's Navarra, which MB credits to Albéniz and Séverac.

## 5. Three rules, computed only

- Rule 1: the original author is the composer (pieces whose original author is unknown are listed and keep their current composer).
- Rule 2: the author of the piano piece is the composer (for MAESTRO's (a) rows, the arranger).
- Rule 3: the Composer on the archived IMSLP work page (pieces without an archived page are listed as needs IMSLP page and keep their current composer).

Composers are counted as in the results tables: MAESTRO by matched MB composer, SMD and MAPS by composer of the person-level table; a composer drops out only when none of their rows or pieces remain. Nationality is the merged nationality (MB nationality_approx from the master table; for arrangers not in the master table, the country of their MB area, looked up by the MB id that stage 1 matched; IMSLP categories for Leonard and Heller as now). People with no MB match in the project (Myra Hess, Arcadi Volodos, Delle Vigne) have no nationality. Outside Europe uses validation/region_map.csv.

### MAESTRO

| Rule | Composers | With a nationality | Outside Europe | Nationalities | Added | Dropped |
|---|---|---|---|---|---|---|
| current | 43 | 43 | 2 | Germany 8; Russia 8; Austria 6; France 6; United Kingdom 3; Italy 2; Spain 2; United States 2; Czechia 1; England 1; Hungary 1; Norway 1; Poland 1; Romania 1 | none | none |
| rule1 | 46 | 46 | 1 | Germany 10; Russia 8; France 7; Austria 6; Italy 3; United Kingdom 3; Spain 2; Czechia 1; England 1; Hungary 1; Norway 1; Poland 1; Romania 1; United States 1 | Franz Behr, Giuseppe Verdi, Johann Christian Fischer, Johann Strauss II, Niccolò Paganini, Nicolas Dezède | Alfred Grünfeld, Ferruccio Busoni, Vladimir Horowitz |
| rule2 | 45 | 42 | 2 | Germany 9; Russia 8; Austria 5; France 4; United Kingdom 3; Italy 2; Poland 2; Spain 2; United States 2; Czechia 1; England 1; Hungary 1; Norway 1; Romania 1 | Arcadi Volodos, Delle Vigne, Egon Petri, György Cziffra (MB name Georges Cziffra), Leopold Godowsky, Mikhail Pletnev (MB name Михаил Плетнёв), Moritz Moszkowski, Myra Hess, Vyacheslav Gryaznov | Camille Saint-Saëns, Charles Gounod, Fritz Kreisler, Georges Bizet, Mikhail Glinka, Nikolai Rimsky‐Korsakov, Richard Wagner |
| rule3 | 43 | 43 | 2 | Germany 8; Russia 8; Austria 6; France 6; United Kingdom 3; Italy 2; Spain 2; United States 2; Czechia 1; England 1; Hungary 1; Norway 1; Poland 1; Romania 1 | none | none |

**MAESTRO, rule1: rows that would change** (31 groups, 38 rows)

| Composer string | Title | Rows | Now | Would be | Nationality source |
|---|---|---|---|---|---|
| Georges Bizet / Ferruccio Busoni | Sonatina No. 6, BV284 “Fantasia da Camera super Carmen” | 1 | Ferruccio Busoni | Georges Bizet | master table |
| Georges Bizet / Vladimir Horowitz | Carmen Variations | 1 | Vladimir Horowitz | Georges Bizet | master table |
| Giuseppe Verdi / Franz Liszt | Rigoletto Parap. | 1 | Franz Liszt | Giuseppe Verdi | master table |
| Johann Christian Fischer / Wolfgang Amadeus Mozart | 12 Variations on a Theme from a Menuet by Fischer | 1 | Wolfgang Amadeus Mozart | Johann Christian Fischer | master table |
| Johann Strauss / Alfred Grünfeld | Soiree de Vienne, Op. 56 (Concert Paraphrase on the overture from Die Fledermaus) | 1 | Alfred Grünfeld | Johann Strauss II | master table |
| Niccolò Paganini / Franz Liszt | Etude No. 6 in A Minor | 1 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Tristan and Isolde - Liebestod, S.447 | 1 | Franz Liszt | Richard Wagner | master table |
| Sergei Rachmaninoff | Polka de "W.R." | 1 | Sergei Rachmaninoff | Franz Behr | master table |
| Sergei Rachmaninoff | Polka de W. R. | 1 | Sergei Rachmaninoff | Franz Behr | master table |
| Sergei Rachmaninoff | Polka de W.R. | 1 | Sergei Rachmaninoff | Franz Behr | master table |
| Franz Liszt | "La Campanella" | 3 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Grandes Etudes de Paganini, S. 141 | 1 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Grandes ètudes de Paganini No. 3 "La Campanella", S. 141 | 2 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Grandes ètudes de Paganini No. 3 La Campanella, S. 141 | 1 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Grandes études de Paganini, No. 3 "La campanella", S.141/3 | 3 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Paganini Etude No. 3, S. 141/3 "La Campanella" | 2 | Franz Liszt | Niccolò Paganini | master table |
| Franz Liszt | Paraphrase de concert sur Rigoletto, S.434 | 1 | Franz Liszt | Giuseppe Verdi | master table |
| Franz Liszt | Rigoletto Paraphrase | 1 | Franz Liszt | Giuseppe Verdi | master table |
| Franz Liszt | Rigoletto Paraphrase, S. 434 | 1 | Franz Liszt | Giuseppe Verdi | master table |
| Franz Liszt | Rigoletto-Paraphrase | 1 | Franz Liszt | Giuseppe Verdi | master table |
| Johannes Brahms | Paganini Variations, Op. 35 Book 2 | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Paganini Variations, Op. 35 Book II | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Paganini Variations, Op. 35 Books I and II | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Variations and Fugue on the Theme of Händel, Op. 24 | 1 | Johannes Brahms | George Frideric Handel | master table |
| Johannes Brahms | Variations and Fugue on the theme of Handel, Op. 24 | 1 | Johannes Brahms | George Frideric Handel | master table |
| Johannes Brahms | Variations on a Theme by Paganini, Op. 35 Book II | 2 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Variations on a Theme by Paganini, Op. 35, Book II | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Variations on a Theme by Paganini, Op. 35, Volumes 1 & 2 | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Johannes Brahms | Variations on a theme by Paganini (Books I & II) | 1 | Johannes Brahms | Niccolò Paganini | master table |
| Wolfgang Amadeus Mozart | Nine Variations, K. 264 | 1 | Wolfgang Amadeus Mozart | Nicolas Dezède | master table |
| Wolfgang Amadeus Mozart | Twelve Variations, K179 (189a) | 1 | Wolfgang Amadeus Mozart | Johann Christian Fischer | master table |

Not changed under rule1: Johann Sebastian Bach / Franz Liszt, Var. on BACH (1 rows): original author unknown; Franz Liszt, Rem. of Don Juan (1 rows): original author unknown; Franz Liszt, Réminiscences de Don Juan, S.418 (1 rows): original author unknown; Wolfgang Amadeus Mozart, Nine variations on a minuet by Duport, K537 (1 rows): original author not identified (no given name).

**MAESTRO, rule2: rows that would change** (48 groups, 53 rows)

| Composer string | Title | Rows | Now | Would be | Nationality source |
|---|---|---|---|---|---|
| Charles Gounod / Franz Liszt | Faust Waltz | 1 | Charles Gounod | Franz Liszt | master table |
| Felix Mendelssohn / Sergei Rachmaninoff | Scherzo | 1 | Felix Mendelssohn | Sergei Rachmaninoff | master table |
| Felix Mendelssohn / Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | 1 | Felix Mendelssohn | Sergei Rachmaninoff | master table |
| Felix Mendelssohn / Sergei Rachmaninoff | Scherzo from Mendelssohn's "Midsummer Night's Dream" | 1 | Felix Mendelssohn | Sergei Rachmaninoff | master table |
| Franz Liszt / Camille Saint-Saëns | Danse Macabre S555/R240 | 1 | Camille Saint-Saëns | Franz Liszt | master table |
| Franz Liszt / Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 1 | Franz Liszt | Vladimir Horowitz | master table |
| Franz Liszt / Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | Franz Liszt | Vladimir Horowitz | master table |
| Franz Schubert / Franz Liszt | Der Mueller und der Bach | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Die Forelle | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Fruelingsglaube, Die Junge Nonne | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Gretchen am Spinnrade | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Staendchen from Schwannengesang, R245/7 | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Franz Liszt | Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert / Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 1 | Franz Schubert | Leopold Godowsky | master table |
| Fritz Kreisler / Sergei Rachmaninoff | Liebesfreud | 1 | Fritz Kreisler | Sergei Rachmaninoff | master table |
| Georges Bizet / Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet | 1 | Georges Bizet | Moritz Moszkowski | master table |
| Isaac Albéniz / Leopold Godowsky | Tango | 1 | Isaac Albéniz | Leopold Godowsky | master table |
| Johann Sebastian Bach / Egon Petri | "Sheep May Safely Graze" | 1 | Johann Sebastian Bach | Egon Petri | local MB area Germany (Country) |
| Johann Sebastian Bach / Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | 1 | Johann Sebastian Bach | Egon Petri | local MB area Germany (Country) |
| Johann Sebastian Bach / Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645 | 1 | Johann Sebastian Bach | Ferruccio Busoni | master table |
| Johann Sebastian Bach / Ferruccio Busoni | Chaconne BWV1004 | 1 | Johann Sebastian Bach | Ferruccio Busoni | master table |
| Johann Sebastian Bach / Ferruccio Busoni | Chaconne in D Minor | 1 | Johann Sebastian Bach | Ferruccio Busoni | master table |
| Johann Sebastian Bach / Ferruccio Busoni | Chaconne in D Minor, BWV 1004 | 1 | Johann Sebastian Bach | Ferruccio Busoni | master table |
| Johann Sebastian Bach / Ferruccio Busoni | Toccata in DMin. | 1 | Johann Sebastian Bach | Ferruccio Busoni | master table |
| Johann Sebastian Bach / Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | 2 | Johann Sebastian Bach | Franz Liszt | master table |
| Johann Sebastian Bach / Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | 1 | Johann Sebastian Bach | Myra Hess | no MB match in the project (MB name candidates listed in the report) |
| Mikhail Glinka / Mily Balakirev | Lark | 2 | Mikhail Glinka | Mily Balakirev | master table |
| Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | The Flight of the Bunble-Bee | 1 | Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | master table |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Concert Suite from the Nutcracker | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Intermezzo from "Nutcracker Suite" | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | March from "Nutcracker Suite | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Nutcracker Suite | 1 | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | local MB area Russia (Country) |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Lullaby | 1 | Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | master table |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Lullaby Op. 16, No. 1 | 1 | Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | master table |
| Richard Wagner / Franz Liszt | IsoldasLiebestod | 1 | Richard Wagner | Franz Liszt | master table |
| Richard Wagner / Franz Liszt | Isolde's Liebestod | 1 | Richard Wagner | Franz Liszt | master table |
| Robert Schumann / Franz Liszt | Widmung | 1 | Robert Schumann | Franz Liszt | master table |
| Sergei Rachmaninoff / György Cziffra | Flight of B.B. | 1 | Nikolai Rimsky-Korsakov | György Cziffra | local MB area France (Country) |
| Sergei Rachmaninoff / Vyacheslav Gryaznov | Italian Polka | 1 | Sergei Rachmaninoff | Vyacheslav Gryaznov | local MB area Russia (Country) |
| César Franck | Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne | 1 | César Franck | Delle Vigne | no MB match in the project (MB name candidates listed in the report) |
| Franz Liszt | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | Franz Liszt | Arcadi Volodos | no MB match in the project (MB name candidates listed in the report) |
| Franz Schubert | "Der Mueller und der Bach" | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert | "Erlkoenig" | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert | "Gretchen am Spinnrade" | 1 | Franz Schubert | Franz Liszt | master table |
| Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | 1 | Franz Schubert | Franz Liszt | master table |

Not changed under rule2: Isaac Albéniz, Navarra (1 rows): two composers of the same piano work (completion); no single piano-piece author.

**MAESTRO, rule3: rows that would change** (1 groups, 1 rows)

| Composer string | Title | Rows | Now | Would be | Nationality source |
|---|---|---|---|---|---|
| Franz Liszt | Tristan and Isolde - Liebestod, S.447 | 1 | Franz Liszt | Richard Wagner | master table |

Not changed under rule3: Felix Mendelssohn / Sergei Rachmaninoff, Scherzo (1 rows): needs IMSLP page; Felix Mendelssohn / Sergei Rachmaninoff, Scherzo from A Midsummer Night's Dream (1 rows): needs IMSLP page; Felix Mendelssohn / Sergei Rachmaninoff, Scherzo from Mendelssohn's "Midsummer Night's Dream" (1 rows): needs IMSLP page; Franz Liszt / Camille Saint-Saëns, Danse Macabre S555/R240 (1 rows): needs IMSLP page; Franz Liszt / Vladimir Horowitz, Hungarian Rhapsody No. 15 (Horowitz edition) (1 rows): needs IMSLP page; Franz Liszt / Vladimir Horowitz, Hungarian Rhapsody No. 2 (Horowitz Edition) (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Der Mueller und der Bach (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Die Forelle (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Fruelingsglaube, Die Junge Nonne (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Gretchen am Spinnrade (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig (4 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Staendchen from Schwannengesang, R245/7 (1 rows): needs IMSLP page; Franz Schubert / Franz Liszt, Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" (1 rows): needs IMSLP page; Georges Bizet / Ferruccio Busoni, Sonatina No. 6, BV284 “Fantasia da Camera super Carmen” (1 rows): needs IMSLP page; Georges Bizet / Moritz Moszkowski, Chanson Boheme de l'Opera "Carmen" by Georges Bizet (1 rows): needs IMSLP page; Georges Bizet / Vladimir Horowitz, Carmen Variations (1 rows): needs IMSLP page; Johann Christian Fischer / Wolfgang Amadeus Mozart, 12 Variations on a Theme from a Menuet by Fischer (1 rows): needs IMSLP page; Johann Sebastian Bach / Egon Petri, "Sheep May Safely Graze" (1 rows): needs IMSLP page; Johann Sebastian Bach / Egon Petri, Sheep May Safely Graze, from Bach's Birthday Cantata (1 rows): needs IMSLP page; Johann Sebastian Bach / Ferruccio Busoni, "Wachet  auf, ruft uns die Stimme' BWV 645 (1 rows): needs IMSLP page; Johann Sebastian Bach / Ferruccio Busoni, Chaconne BWV1004 (1 rows): needs IMSLP page; Johann Sebastian Bach / Ferruccio Busoni, Chaconne in D Minor (1 rows): needs IMSLP page; Johann Sebastian Bach / Ferruccio Busoni, Chaconne in D Minor, BWV 1004 (1 rows): needs IMSLP page; Johann Sebastian Bach / Ferruccio Busoni, Toccata in DMin. (1 rows): needs IMSLP page; Johann Sebastian Bach / Franz Liszt, Prelude and Fugue in A Minor, S.462/1 (2 rows): needs IMSLP page; Johann Sebastian Bach / Franz Liszt, Var. on BACH (1 rows): needs IMSLP page; Johann Sebastian Bach / Myra Hess, Jesu, Joy of Man’s Desiring, BWV 147 (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, Andante Maestoso from "Nutcracker Suite" (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, Concert Suite from the Ballet Nutcracker (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, Concert Suite from the Nutcracker (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, Intermezzo from "Nutcracker Suite" (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, March from "Nutcracker Suite (1 rows): needs IMSLP page; Pyotr Ilyich Tchaikovsky / Mikhail Pletnev, Nutcracker Suite (1 rows): needs IMSLP page; César Franck, Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne (1 rows): needs IMSLP page; Franz Liszt, Hungarian Rhapsody No. 13 (arr. Volodos) (1 rows): needs IMSLP page; Franz Schubert, "Der Mueller und der Bach" (1 rows): needs IMSLP page; Franz Schubert, "Erlkoenig" (1 rows): needs IMSLP page; Franz Schubert, "Gretchen am Spinnrade" (1 rows): needs IMSLP page; Franz Schubert, Valse-Caprice No. 6 from Soirees de Vienne (1 rows): needs IMSLP page; Isaac Albéniz, Navarra (1 rows): needs IMSLP page; Sergei Rachmaninoff, Polka de "W.R." (1 rows): needs IMSLP page; Sergei Rachmaninoff, Polka de W. R. (1 rows): needs IMSLP page; Sergei Rachmaninoff, Polka de W.R. (1 rows): needs IMSLP page; Franz Liszt, Rem. of Don Juan (1 rows): needs IMSLP page; Franz Liszt, Réminiscences de Don Juan, S.418 (1 rows): needs IMSLP page; Johannes Brahms, Paganini Variations, Op. 35 Book 2 (1 rows): needs IMSLP page; Johannes Brahms, Paganini Variations, Op. 35 Book II (1 rows): needs IMSLP page; Johannes Brahms, Paganini Variations, Op. 35 Books I and II (1 rows): needs IMSLP page; Johannes Brahms, Variations and Fugue on the Theme of Händel, Op. 24 (1 rows): needs IMSLP page; Johannes Brahms, Variations and Fugue on the theme of Handel, Op. 24 (1 rows): needs IMSLP page; Johannes Brahms, Variations on a Theme by Paganini, Op. 35 Book II (2 rows): needs IMSLP page; Johannes Brahms, Variations on a Theme by Paganini, Op. 35, Book II (1 rows): needs IMSLP page; Johannes Brahms, Variations on a Theme by Paganini, Op. 35, Volumes 1 & 2 (1 rows): needs IMSLP page; Johannes Brahms, Variations on a theme by Paganini (Books I & II) (1 rows): needs IMSLP page; Wolfgang Amadeus Mozart, Nine Variations, K. 264 (1 rows): needs IMSLP page; Wolfgang Amadeus Mozart, Nine variations on a minuet by Duport, K537 (1 rows): needs IMSLP page; Wolfgang Amadeus Mozart, Twelve Variations, K179 (189a) (1 rows): needs IMSLP page.

### SMD

| Rule | Composers | With a nationality | Outside Europe | Nationalities | Added | Dropped |
|---|---|---|---|---|---|---|
| current | 11 | 11 | 0 | Germany 3; Austria 2; Hungary 2; Russia 2; France 1; Poland 1 | none | none |
| rule1 | 11 | 11 | 0 | Germany 3; Austria 2; Hungary 2; Russia 2; France 1; Poland 1 | none | none |
| rule2 | 11 | 11 | 0 | Germany 3; Austria 2; Hungary 2; Russia 2; France 1; Poland 1 | none | none |
| rule3 | 11 | 11 | 0 | Germany 3; Austria 2; Hungary 2; Russia 2; France 1; Poland 1 | none | none |

**SMD, rule1: rows that would change** (1 groups, 1 rows)

| Composer string | Title | Rows | Now | Would be | Nationality source |
|---|---|---|---|---|---|
| Liszt | VariationenBachmotivWeinenKlagenSorgenZagen (file Liszt_VariationenBachmotivWeinenKlagenSorgenZagen_001_20090916-SMD.csv) | 1 | Franz Liszt | Johann Sebastian Bach | master table |

**SMD, rule2: rows that would change** (0 groups, 0 rows)

None.

**SMD, rule3: rows that would change** (0 groups, 0 rows)

None.

Not changed under rule3: Liszt, VariationenBachmotivWeinenKlagenSorgenZagen (file Liszt_VariationenBachmotivWeinenKlagenSorgenZagen_001_20090916-SMD.csv) (1 rows): needs IMSLP page.

### MAPS

| Rule | Composers | With a nationality | Outside Europe | Nationalities | Added | Dropped |
|---|---|---|---|---|---|---|
| current | 24 | 23 | 0 | Germany 11; Austria 3; Russia 3; Spain 2; France 1; Hungary 1; Norway 1; Poland 1 | none | none |
| rule1 | 25 | 24 | 0 | Germany 10; Austria 4; Russia 3; Spain 2; France 1; Hungary 1; Italy 1; Norway 1; Poland 1 | Franz Xaver Gruber, Niccolò Paganini | Heinrich Lichner |
| rule2 | 24 | 23 | 0 | Germany 11; Austria 3; Russia 3; Spain 2; France 1; Hungary 1; Norway 1; Poland 1 | none | none |
| rule3 | 24 | 23 | 0 | Germany 11; Austria 3; Russia 3; Spain 2; France 1; Hungary 1; Norway 1; Poland 1 | none | none |

**MAPS, rule1: rows that would change** (7 groups, 15 rows)

| Composer string | Title | Rows | Now | Would be | Nationality source |
|---|---|---|---|---|---|
| prefix liz | liz_et1: Grandes Etudes de Paganini (1851) / No. 1 | 1 | Franz Liszt | Niccolò Paganini | master table |
| prefix liz | liz_et2: Grandes Etudes de Paganini (1851) / No. 2 | 2 | Franz Liszt | Niccolò Paganini | master table |
| prefix liz | liz_et3: Grandes Etudes de Paganini (1851) / No. 3 - La Campanella | 1 | Franz Liszt | Niccolò Paganini | master table |
| prefix liz | liz_et4: Grandes Etudes de Paganini (1851) / No. 4 | 1 | Franz Liszt | Niccolò Paganini | master table |
| prefix liz | liz_et5: Grandes Etudes de Paganini (1851) / No. 5 | 1 | Franz Liszt | Niccolò Paganini | master table |
| prefix liz | liz_et6: Grandes Etudes de Paganini (1851) / No. 6 | 4 | Franz Liszt | Niccolò Paganini | master table |
| prefix bk | bk_xmas1: Heinrich Lichner: Fantasia of Silent Night, Holy Night, Opus 269, No. 3 | 5 | Heinrich Lichner | Franz Xaver Gruber | master table |

Not changed under rule1: prefix bk, bk_xmas2: Ferd. Keller: Christmas Fantasia (2 rows): original author unknown; prefix bk, bk_xmas3: Robert Leonard: Christmas Fantasia, Opus 99 (1 rows): original author unknown; prefix bk, bk_xmas4: M. P. Heller: Joy of Christmas (Christmas Fantasia) (3 rows): original author unknown; prefix bk, bk_xmas5: Gustav Lange: To Christmas (Fantasia) , Opus 172 No. 5 (4 rows): original author unknown.

**MAPS, rule2: rows that would change** (0 groups, 0 rows)

None.

**MAPS, rule3: rows that would change** (0 groups, 0 rows)

None.

Not changed under rule3: prefix bk, bk_xmas1: Heinrich Lichner: Fantasia of Silent Night, Holy Night, Opus 269, No. 3 (5 rows): needs IMSLP page; prefix bk, bk_xmas2: Ferd. Keller: Christmas Fantasia (2 rows): needs IMSLP page; prefix bk, bk_xmas3: Robert Leonard: Christmas Fantasia, Opus 99 (1 rows): needs IMSLP page; prefix bk, bk_xmas4: M. P. Heller: Joy of Christmas (Christmas Fantasia) (3 rows): needs IMSLP page.

### IMSLP work pages still needed for rule 3 (not fetched)

The page names are Claude Code's expectation from IMSLP's naming, not checked; several arrangements may sit on the original work's page instead.

| Corpus | Composer string | Titles | Expected IMSLP page |
|---|---|---|---|
| MAESTRO | Felix Mendelssohn / Sergei Rachmaninoff | Scherzo; Scherzo from A Midsummer Night's Dream; Scherzo from Mendelssohn's "Midsummer Night's Dream" | A Midsummer Night's Dream, Op.61 (Mendelssohn, Felix), section For Piano (Rachmaninoff) |
| MAESTRO | Franz Liszt / Camille Saint-Saëns | Danse Macabre S555/R240 | Danse macabre, S.555 (Liszt, Franz) or Danse macabre, Op.40 (Saint-Saëns, Camille) |
| MAESTRO | Franz Liszt / Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition); Hungarian Rhapsody No. 2 (Horowitz Edition) | Hungarian Rhapsodies, S.244 (Liszt, Franz); Horowitz's versions may not be on IMSLP |
| MAESTRO | Franz Schubert / Franz Liszt | Der Mueller und der Bach; Die Forelle; Fruelingsglaube, Die Junge Nonne; Gretchen am Spinnrade; Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig; Staendchen from Schwannengesang, R245/7; Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | the Liszt pages S.558, S.560, S.564, S.565 (Liszt, Franz) or the Schubert song pages they redirect to |
| MAESTRO | Georges Bizet / Ferruccio Busoni | Sonatina No. 6, BV284 “Fantasia da Camera super Carmen” | Sonatina No.6, BV 284 (Busoni, Ferruccio) |
| MAESTRO | Georges Bizet / Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet | a Moszkowski Carmen transcription page, or Carmen (Bizet, Georges) |
| MAESTRO | Georges Bizet / Vladimir Horowitz | Carmen Variations | Carmen Variations (Horowitz, Vladimir); may not be on IMSLP |
| MAESTRO | Johann Christian Fischer / Wolfgang Amadeus Mozart | 12 Variations on a Theme from a Menuet by Fischer | 12 Variations on a Minuet by Fischer, K.179/189a (Mozart, Wolfgang Amadeus) |
| MAESTRO | Johann Sebastian Bach / Egon Petri | "Sheep May Safely Graze"; Sheep May Safely Graze, from Bach's Birthday Cantata | Was mir behagt, ist nur die muntre Jagd, BWV 208 (Bach, Johann Sebastian), section For Piano (Petri) |
| MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645; Chaconne BWV1004; Chaconne in D Minor; Chaconne in D Minor, BWV 1004; Toccata in DMin. | Violin Partita No.2, BWV 1004; Wachet auf, BWV 645; Toccata and Fugue, BWV 565 (Bach), or the Busoni BV B pages |
| MAESTRO | Johann Sebastian Bach / Franz Liszt | Prelude and Fugue in A Minor, S.462/1; Var. on BACH | 6 Preludes and Fugues for Organ, S.462 (Liszt, Franz); for 'Var. on BACH' the work is not identified |
| MAESTRO | Johann Sebastian Bach / Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | Herz und Mund und Tat und Leben, BWV 147 (Bach, Johann Sebastian), section For Piano (Hess) |
| MAESTRO | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite"; Concert Suite from the Ballet Nutcracker; Concert Suite from the Nutcracker; Intermezzo from "Nutcracker Suite"; March from "Nutcracker Suite; Nutcracker Suite | The Nutcracker, Op.71 (Tchaikovsky, Pyotr); Pletnev's suite may not be on IMSLP |
| MAESTRO | César Franck | Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne | Prélude, fugue et variation, Op.18 (Franck, César) |
| MAESTRO | Franz Liszt | Hungarian Rhapsody No. 13 (arr. Volodos) | not expected on IMSLP (Volodos's arrangement) |
| MAESTRO | Franz Schubert | "Der Mueller und der Bach" | 6 Mélodies favorites de La belle meunière, S.565 (Liszt, Franz) |
| MAESTRO | Franz Schubert | "Erlkoenig"; "Gretchen am Spinnrade" | 12 Lieder von Franz Schubert, S.558 (Liszt, Franz) |
| MAESTRO | Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | Soirées de Vienne, S.427 (Liszt, Franz) |
| MAESTRO | Isaac Albéniz | Navarra | Navarra (Albéniz, Isaac) |
| MAESTRO | Sergei Rachmaninoff | Polka de "W.R."; Polka de W. R.; Polka de W.R. | Polka de W.R. (Rachmaninoff, Sergei) |
| MAESTRO | Franz Liszt | Rem. of Don Juan; Réminiscences de Don Juan, S.418 | Réminiscences de Don Juan, S.418 (Liszt, Franz) |
| MAESTRO | Johannes Brahms | Paganini Variations, Op. 35 Book 2; Paganini Variations, Op. 35 Book II; Paganini Variations, Op. 35 Books I and II; Variations on a Theme by Paganini, Op. 35 Book II; Variations on a Theme by Paganini, Op. 35, Book II; Variations on a Theme by Paganini, Op. 35, Volumes 1 & 2; Variations on a theme by Paganini (Books I & II) | Variations on a Theme of Paganini, Op.35 (Brahms, Johannes) |
| MAESTRO | Johannes Brahms | Variations and Fugue on the Theme of Händel, Op. 24; Variations and Fugue on the theme of Handel, Op. 24 | Variations and Fugue on a Theme by Handel, Op.24 (Brahms, Johannes) |
| MAESTRO | Wolfgang Amadeus Mozart | Nine Variations, K. 264 | 9 Variations on 'Lison dormait', K.264/315d (Mozart, Wolfgang Amadeus) |
| MAESTRO | Wolfgang Amadeus Mozart | Nine variations on a minuet by Duport, K537 | 9 Variations on a Minuet by Duport, K.573 (Mozart, Wolfgang Amadeus) |
| MAESTRO | Wolfgang Amadeus Mozart | Twelve Variations, K179 (189a) | 12 Variations on a Minuet by Fischer, K.179/189a (Mozart, Wolfgang Amadeus) |
| SMD | Liszt | VariationenBachmotivWeinenKlagenSorgenZagen (file Liszt_VariationenBachmotivWeinenKlagenSorgenZagen_001_20090916-SMD.csv) | Variations on 'Weinen, Klagen, Sorgen, Zagen', S.180 (Liszt, Franz) |
| MAPS | prefix bk | bk_xmas1: Heinrich Lichner: Fantasia of Silent Night, Holy Night, Opus 269, No. 3 | a Lichner Op.269 page under Category:Lichner, Heinrich (none listed on the archived category page 002) |
| MAPS | prefix bk | bk_xmas2: Ferd. Keller: Christmas Fantasia | unknown (composer not identified) |
| MAPS | prefix bk | bk_xmas3: Robert Leonard: Christmas Fantasia, Opus 99 | Weihnachts-Fantasie, Op.99 (Leonard, Robert) |
| MAPS | prefix bk | bk_xmas4: M. P. Heller: Joy of Christmas (Christmas Fantasia) | a page under Category:Heller, Max Paul |

## 6. Inconsistencies and open points

- Two notations coexist in MAESTRO for the same kind of piece: category (a) for 42 groups (47 rows) and (b) for the 7 composite groups with a note plus 28 single-composer groups without any note. Paganini / Liszt and Verdi / Liszt are (b); Gounod / Liszt (Faust waltz), Wagner / Liszt and the Schubert / Liszt songs are (a).
- Category (b) for single-composer strings has no note at all (for example Brahms's Paganini Variations, Liszt's Rigoletto paraphrase under 'Franz Liszt'); the same Liszt work S.434 is recorded once with note 'based on Verdi' (Verdi / Liszt) and four times with no note (Franz Liszt).
- Rule 3 agrees with the current record for all 34 pieces that have an archived IMSLP page (15 page files) except one: 'Franz Liszt, Tristan and Isolde - Liebestod, S.447' would move to Wagner, because Liszt's S.447 page redirects to Wagner's Tristan page. The archived pages were fetched to check the current settings, so they are not a random sample; 57 MAESTRO groups, the SMD piece and 4 MAPS pieces have no archived page.
- IMSLP's placement is itself not one rule: Liszt's S.407, S.447 and S.566 redirect to the original composers' pages (Gounod, Wagner, Schumann), while S.141 and S.434 are pages under Liszt. Rule 3 therefore mixes original authors and piano authors.
- Rule 2 needs a decision for piano-to-piano versions: Horowitz's editions of Liszt's Rhapsodies Nos. 2 and 15, Volodos's Rhapsody No. 13, Godowsky's Moment musical and Tango. They are counted as the arranger's here.
- Rule 2 adds people the project has not matched: Myra Hess (stage 1 has no MB match; the local MB has 'Dame Myra Hess', United Kingdom), Arcadi Volodos (two MB entries, Russia and Soviet Union), Delle Vigne (the local MB has 'Aquiles Delle Vigne', Argentina, born 1946; not checked). If Delle Vigne were matched, MAESTRO under rule 2 would have one more composer outside Europe.
- Rule 1 leaves three MAESTRO groups unresolved: 'Var. on BACH' (a motif on a name, no theme author), Liszt's Réminiscences de Don Juan (two groups; the sources name the opera, not its composer) and Mozart's variations on a minuet by Duport (the title gives only the surname; MB has Jean-Pierre and Jean-Louis Duport). In MAPS, four Christmas fantasias have no named original author; only Lichner's is on a carol whose composer a saved source names (Gruber, booklet pages/007).
- 'Sergei Rachmaninoff / György Cziffra, Flight of B.B.' is recorded with Rimsky-Korsakov as composer although the MAESTRO string names Rachmaninoff; this is category (a) only after the relabelling of override row 29.
- For SMD, Mozart_KV265 and Mozart_KV398 are variation sets; whether their themes are by others is not visible from the file names, so they are not counted. Haydn_Hob017No4 and Liszt's Dante Sonata ('Fantasia quasi Sonata') have keywords but no second person in the file name.
- Delle Vigne's first name, the Duport and the work behind 'Var. on BACH' come only from titles; they are not identified.

