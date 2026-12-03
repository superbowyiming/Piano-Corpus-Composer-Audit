# Sources for the classification behind table 7, third round: place names to countries (2026-11-30)

Purpose A. Written by `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py` (run 2026-11-30 21:44). Only computed; table 7 and the classification are not changed. Earlier rounds: `out/checks/table7_sourcing_2026-11-30.md`, `out/checks/table7_sourcing_v2_2026-11-30.md`.

## Rule

The author's rule (decided earlier, applied in this round): place names are kept as written and assigned to the country they belong to, with the assignment sourced from the MusicBrainz area hierarchy (`external/sources_2026-11-30_table7c/mb_area_queries.json`: areas whose name or alias equals the name as written, followed up by the relationship 'part of') or, where the place is not there, from the place's Wikipedia article (`external/sources_2026-11-30_table7c/pages/`). The country is the country of today. A historical affiliation named in a reason (for example 'then Prussia') is a separate fact and keeps its earlier judgement. The facts concerned are those judged partial in the second round because the composer's page names the place but not the country. A fact whose place is today in the country named in the reason is now yes; one whose place is today in another country is no (contradicted); one that names two places, of which only one is in that country, stays partial.

`validation/en/table7_classification_sources.csv`: 24 rows appended, notes 'City to country for line N'; lines 2 to 819 unchanged.

## 1. Each place

| Line | Row | Composer | Fact | Place as written and country | Source | Now |
|---|---|---|---|---|---|---|
| 13 | 3 | Franz Bendel | birthplace now in Czechia | the composer page names Schönlinde (category 'People from Krásná Lípa'); the article Krásná Lípa (German: Schönlinde): 'a town in Děčín District ... of the Czech Republic'; the reason says Czechia | Wikipedia | yes |
| 29 | 7 | Erich Wolfgang Korngold | born in Austria | the composer page names Brünn, Moravia, Austria-Hungary; MusicBrainz area Brno (alias Brünn) is part of Jihomoravský kraj, part of Czechia, so today the place is in Czechia, not Austria as in the reason; the page gives Austria-Hungary as the state at the time of birth | MusicBrainz area hierarchy | no |
| 33 | 8 | Richard Sahla | born in Austria | the composer page names Graz; MusicBrainz area Graz < Steiermark < Austria; the reason says Austria | MusicBrainz area hierarchy | yes |
| 98 | 21 | Bedřich Smetana | now Czechia | the composer page names Litomyšl; the article Litomyšl: 'a town in Svitavy District in the Pardubice Region of the Czech Republic'; the reason says Czechia | Wikipedia | yes |
| 103 | 22 | Václav Jan Tomášek | now Czechia | the composer page names Skuteč; the article Skuteč: 'a town in Chrudim District in the Pardubice Region of the Czech Republic'; the reason says Czechia | Wikipedia | yes |
| 125 | 26 | Lupus Hellinck | now Belgium | the composer page names Bruges (St. Donatian); MusicBrainz area Brugge (alias Bruges) < West-Vlaanderen < Flanders < Belgium (the other area named Bruges, in Gironde, France, does not fit St. Donatian); the reason says Belgium | MusicBrainz area hierarchy | yes |
| 215 | 47 | Victor Hollaender | birthplace now in Poland | the composer page names Leobschütz, Upper Silesia; the article Głubczyce (German: Leobschütz): 'a town in Opole Voivodeship in southern Poland'; MusicBrainz has Głubczyce < Opolskie < Poland but not the name Leobschütz; the reason says Poland | Wikipedia | yes |
| 225 | 49 | Paul Pabst | born in Germany | the composer page names Königsberg, 'the capital of East Prussia (present-day Kaliningrad, Russia)'; MusicBrainz area Kaliningrad (alias Königsberg) < Kaliningradskaya oblast' < Russia, so today the place is in Russia, not Germany as in the reason; the page gives East Prussia as the state at the time of birth | MusicBrainz area hierarchy | no |
| 229 | 50 | Ferdinand Praeger | born in Germany | the composer page names Leipzig; MusicBrainz area Leipzig < Sachsen < Germany; the reason says Germany | MusicBrainz area hierarchy | yes |
| 251 | 54 | Árpád Doppler | now Germany | the composer page names Stuttgart (German Empire); MusicBrainz area Stuttgart < Baden-Württemberg < Germany (not Stuttgart, Arkansas); the reason says Germany | MusicBrainz area hierarchy | yes |
| 298 | 63 | August Heinrich von Weyrauch | now Latvia | the composer page (Estonian) names Riia, the Estonian name of Riga; MusicBrainz area Rīga (alias Riga) < Latvia; the reason says Latvia | MusicBrainz area hierarchy | yes |
| 325 | 70 | Johann Wilhelm Wilms | born in Germany | the composer page names Witzhelden; the article Witzhelden: 'in the state of North Rhine-Westphalia in Germany'; the reason says Germany | Wikipedia | yes |
| 338 | 73 | Stanisław Niewiadomski | now Ukraine | the composer page names Soposzyn, Kreis Schowkwa; the Ukrainian article Сопошин: 'село в Україні' (a village in Ukraine), Lviv Oblast; the Polish article Soposzyn: 'wieś na Ukrainie'; no English article (HTTP 404); the reason says Ukraine | Wikipedia | yes |
| 343 | 74 | Wilhelm Posse | birthplace now in Poland | the composer page names Bromberg; the article Bydgoszcz ('"Bromberg" redirects here'): 'a city in northern Poland'; MusicBrainz has Bydgoszcz < Poland, but its area named Bromberg is in Niederösterreich, Austria; the reason says Poland | Wikipedia | yes |
| 367 | 79 | Reinhold Glière | birthplace Kyiv now in Ukraine | the composer page names Kiev; MusicBrainz area Kyïv (alias Kiev) < Ukraine; the reason says Ukraine | MusicBrainz area hierarchy | yes |
| 372 | 80 | Ivan Kryzhanovsky | birthplace Kyiv now in Ukraine | the composer page (Russian) names Киев; MusicBrainz area Kyïv (alias Киев) < Ukraine; the reason says Ukraine | MusicBrainz area hierarchy | yes |
| 383 | 83 | Yury Kochurov | now Russia | the composer page (Russian) names Саратов (birth) and Ленинград (death); MusicBrainz areas Saratov < Saratovskaya oblast' < Russia and Sankt-Peterburg (alias Ленинград) < Russia; the reason says Russia | MusicBrainz area hierarchy | yes |
| 387 | 84 | Boris Pasternak | now Russia | the composer page names Moscow (birth) and Peredelkino (death); MusicBrainz area Moscow < Russia; the article Peredelkino: 'a dacha complex situated in Odintsovsky District of Moscow Oblast, Russia'; the reason says Russia | MusicBrainz area hierarchy and Wikipedia | yes |
| 391 | 85 | Leonid Polovinkin | now Russia | the composer page (Russian) names Курган (birth) and Москва (death); MusicBrainz areas Kurgan < Kurganskaya oblast' < Russia (found under the Latin spelling Kurgan; Курган is not an alias in MusicBrainz) and Moscow (alias Москва) < Russia; the reason says Russia | MusicBrainz area hierarchy | yes |
| 399 | 87 | Yury Shaporin | now Russia | the composer page names Glukhov (birth) and Moscow (from 1938); the article Hlukhiv (Russian: Glukhov) says the city 'belongs to Shostka Raion of Sumy Oblast of Ukraine'; MusicBrainz area Moscow < Russia; the reason says Russia, which fits Moscow but not the birthplace | MusicBrainz area hierarchy and Wikipedia | partial |
| 403 | 88 | Vladimir Shcherbachyov | now Russia | the composer page names Warsaw (birth) and Leningrad (death); MusicBrainz areas Warsaw < Mazowieckie < Poland and Sankt-Peterburg (alias Leningrad) < Russia; the reason says Russia, which fits Leningrad but not the birthplace | MusicBrainz area hierarchy | partial |
| 407 | 89 | Vissarion Shebalin | now Russia | the composer page names Omsk (birth) and Moscow (Rector of the Moscow Conservatory); MusicBrainz areas Omsk < Omskaya oblast' < Russia and Moscow < Russia; the reason says Russia | MusicBrainz area hierarchy | yes |
| 411 | 90 | Ivan Shishov | now Russia | the composer page (Russian) names Новочеркасск (birth) and Москва (death); MusicBrainz areas Novocherkassk < Rostovskaya oblast' < Russia (found under the Latin spelling; Новочеркасск is not an alias in MusicBrainz) and Moscow (alias Москва) < Russia; the reason says Russia | MusicBrainz area hierarchy | yes |
| 415 | 91 | Aleksandr Veprik | now Russia | the composer page names Balta, Podolia Governorate (birth) and Moscow (death); MusicBrainz areas Balta < Odes'ka Oblast' < Ukraine (not Balta, North Dakota) and Moscow < Russia; the reason says Russia, which fits Moscow but not the birthplace | MusicBrainz area hierarchy | partial |

## 2. Rows by status, second round and this round

| List | Rows | Supported | Partly supported | Contradicted | Unsourced |
|---|---|---|---|---|---|
| classification, second round | 130 | 64 | 61 | 0 | 5 |
| classification, this round | 130 | 73 | 50 | 2 | 5 |
| GiantMIDI-side errors, second round | 16 | 6 | 10 | 0 | 0 |
| GiantMIDI-side errors, this round | 16 | 6 | 10 | 0 | 0 |

### Rows whose status changed

| Row | Composer | Class | Second round | This round |
|---|---|---|---|---|
| 7 | Erich Wolfgang Korngold | emigration or birthplace | partly supported | contradicted |
| 8 | Richard Sahla | emigration or birthplace | partly supported | supported |
| 49 | Paul Pabst | emigration or birthplace | partly supported | contradicted |
| 50 | Ferdinand Praeger | emigration or birthplace | partly supported | supported |
| 70 | Johann Wilhelm Wilms | emigration or birthplace | partly supported | supported |
| 79 | Reinhold Glière | historical territory | partly supported | supported |
| 83 | Yury Kochurov | historical territory | partly supported | supported |
| 84 | Boris Pasternak | historical territory | partly supported | supported |
| 85 | Leonid Polovinkin | historical territory | partly supported | supported |
| 89 | Vissarion Shebalin | historical territory | partly supported | supported |
| 90 | Ivan Shishov | historical territory | partly supported | supported |

### Contradicted facts

- Line 29, row 7, Erich Wolfgang Korngold (emigration or birthplace, high), fact 'born in Austria': the composer page names Brünn, Moravia, Austria-Hungary; MusicBrainz area Brno (alias Brünn) is part of Jihomoravský kraj, part of Czechia, so today the place is in Czechia, not Austria as in the reason; the page gives Austria-Hungary as the state at the time of birth
- Line 225, row 49, Paul Pabst (emigration or birthplace, high), fact 'born in Germany': the composer page names Königsberg, 'the capital of East Prussia (present-day Kaliningrad, Russia)'; MusicBrainz area Kaliningrad (alias Königsberg) < Kaliningradskaya oblast' < Russia, so today the place is in Russia, not Germany as in the reason; the page gives East Prussia as the state at the time of birth

## 3. Table 7 counts in three versions (this round)

| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |
|---|---|---|---|
| error | 16 | 6 | 16 |
| emigration or birthplace | 73 | 49 | 67 |
| historical territory | 31 | 10 | 30 |
| possibly a different person | 2 | 1 | 2 |
| uncertain | 8 | 7 | 8 |
| total | 130 | 73 | 123 |

## 4. validation/en/web_sources_archive.csv

No row of that table is partial because a page names a place but not its country (its partial rows lack a year, a profession or a work); no row was appended there, and its two measures are unchanged.
