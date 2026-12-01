# MAPS prefixes br and bk: how the composers were identified

Written 2026-11-29. This is a reasoning record, not the evidence. The evidence for each claim is in validation/en/maps_prefixes_sources.csv, which points to pages archived under external/ or to queries against the local MusicBrainz mirror. This file records how those pages were found and why other candidates were rejected. Web search results are not evidence and may not be reproducible.

## Who did what

- The archived piano-midi.de pages (Wayback Machine) were retrieved by Claude Code (commit e92a8ce).
- Candidate identities were located by an AI assistant (Claude, in chat) using web search on 2026-11-28.
- A first read-only check by Claude Code on 2026-11-29 changed three points: the address of the Lichner publisher page, the MusicBrainz entry for Robert Leonard, and how nationality is looked up for composers with no IMSLP link in MusicBrainz. This file was revised accordingly before it entered the repository.
- Each claim was verified, and each cited page archived, by Claude Code in the data-change round of 2026-11-29 (see the Verification section at the end, added by Claude Code).
- The decisions to include br and bk, and on the three points above, were made by the author on 2026-11-29.

## Starting point

br: the archived page brahms.htm (Wayback 20080407194246) lists Brahms, 7 Fantasien Op.116, Nos. 2, 5 and 6. No further identification was needed.

bk: the archived page xmas.htm (Wayback 20080914153549) lists five pieces by five composers: Lichner, Op.269 No.3; Ferd. Keller, Christmas Fantasia; Robert Leonard, Op.99; M. P. Heller, Joy of Christmas; Gustav Lange, Op.172 No.5.

An earlier hypothesis, that bk held carol arrangements by the site author Bernd Krüger, was made without checking any source. It was rejected once the archived page was read.

## Method

1. Use surname plus opus number as the identifier. Names repeat; a surname with an opus number rarely does.
2. Search in German as well as English. These are nineteenth-century German salon and teaching pieces, and publisher catalogues and IMSLP use German titles (Weihnachten, Fantasie, Weihnachts-Fantasie).
3. Use the opus number to exclude namesakes.
4. Use authority data to link a person across databases: the Authorities line on IMSLP category pages lists VIAF, GND and MusicBrainz identifiers.
5. Use life dates to check that the person found through the work is the person in IMSLP or MusicBrainz.
6. Where a MAPS composer has no IMSLP link in MusicBrainz, take the IMSLP key from the archived IMSLP category page and look up IMSLP categories by that key. This applies the usual rule (MusicBrainz nationality if present, otherwise IMSLP categories) when the usual route through the MusicBrainz IMSLP link is not available.
7. Record searches that found nothing.

## Composer by composer

### Lichner, Op.269 No.3

- Work: a search for the surname, the opus number and the carol title found the Heinrichshofen publisher page for "Silent night, holy night, op. 269 Nr. 3", composer Heinrich Lichner. On 2026-11-29 the address with www and the query string ?c=226 returned 404 to Claude Code; the address without them (https://heinrichshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-269-nr.-3) was readable from chat the same day and showed "Composer: Heinrich Lichner".
- If that page cannot be archived, the attribution rests on the piano-midi.de credit "Lichner" and on Lichner, Heinrich being the only composer with this surname in the local IMSLP and GiantMIDI lists and the only candidate in the local MusicBrainz mirror (see Verification).
- Person: IMSLP Category:Lichner, Heinrich gives 6 March 1829 to 7 January 1898, lists "Lichner" as an alias, and gives MusicBrainz e3877cf0-6855-41cf-85b2-fcbac3780552 in its Authorities line.
- Cross-check: English Wikipedia describes him as a German composer known for teaching pieces.
- Minor discrepancy: the DAHR catalogue gives a different birth day in the same year (1 January 1829). This does not affect era or nationality.

### Gustav Lange, Op.172 No.5

- Namesakes: IMSLP has Lange, Gustav and Lange, Gustav Frederik (Norwegian). A name-only match cannot tell them apart.
- Work, and deciding evidence: the IMSLP work page Fantasien über beliebte Lieder, Op.172 (Lange, Gustav) (the former title Piano Pieces, Op.172 now redirects to it) lists No.5 as Zu Weihnachten. The piece therefore belongs to Lange, Gustav (IMSLP: 13 August 1830 to 20 July 1889), not to the Norwegian composer.
- Cross-check: English Wikipedia describes him as a German composer who lived for many years in Berlin and died at Wernigerode.
- MusicBrainz: the DAHR catalogue entry for Gustav Lange (1830-1889) links to MusicBrainz e901439c-78ea-4674-bbe7-462492de9a08. This was used only as a lead; the identifier was confirmed by the IMSLP Authorities line and by the IMSLP link in the local MusicBrainz mirror.

### Robert Leonard, Op.99

- Work: searches for the name with the opus number and the German title found a 2023 Genuin CD, Magical Christmas Fantasies (GEN23849). Its booklet lists Robert Leonard, 1868 to 1916, "Weihnachts-Fantasie, Op. 99 (1907)". The booklet gives no birthplace or nationality.
- Person: a search for the name with those life dates found IMSLP Category:Leonard, Robert: 6 March 1868 to 3 June 1916, birth name Leopold Robert Löwenstein, born Hamburg, died Berlin-Charlottenburg (IMSLP gives Ancestry records under the birth name as the source of these dates), category German people.
- Namesake rejected: the same search found the baritone Robert Leonhardt (born Linz 1872, died New York 1923), who used the name Robert Leonard from December 1917. His dates and occupation do not fit a piano fantasia published as Op.99 in 1907.
- MusicBrainz: the local mirror has one candidate, 45888e35 "Robert Léonard" (full identifier in the sources table). It has no life dates, no area and no IMSLP link, and its only work is "Weihnachts-Fantasie, Op. 99". The frozen IMSLP and GiantMIDI r3 alignment tables already match "Leonard, Robert" to it by sort name. It is used. An earlier expectation that the mirror had no entry for him was wrong.
- Nationality: MusicBrainz has no area, so nationality comes from IMSLP categories, looked up by the IMSLP key Leonard, Robert (Method 6).

### M. P. Heller, "Joy of Christmas"

- Person: IMSLP Category:Heller, Max Paul (12 April 1867 to ca.1945) gives M.P. Heller as an alternative name and notes that the siblings Max and Paul Heller published mainly didactic piano works under that pseudonym. The name may therefore stand for two people.
- Work: no source was found for a piece by M. P. Heller titled "Joy of Christmas" or a likely German equivalent such as Weihnachtsfreude. Other Christmas fantasias for piano under the name M.P. Heller exist, for example Weihnachten, Fantasie op.47, in a current AMA Verlag catalogue. This shows the name was used for such pieces but does not identify this one.
- MusicBrainz: not in the local mirror. Two entries named Paul Heller (born 1971 and 1991) are other people.
- Nationality: from IMSLP categories, looked up by the IMSLP key Heller, Max Paul (Method 6).
- Decision: counted as one composer, following IMSLP. The attribution rests on the piano-midi.de credit and the IMSLP alias.

### Ferd. Keller

- Searches for "Ferd. Keller" and "Ferdinand Keller" with Christmas, Weihnachten and Fantasie found no relevant composer.
- Local candidates: no Keller with a given name beginning Ferd in the local IMSLP lists or the local MusicBrainz mirror. The GiantMIDI list has "Keller, F.J."; it is not assigned, because nothing links that initial to this piece.
- Decision: counted as a MAPS composer with unconfirmed identity: no MusicBrainz identifier, no nationality, no era.

## Why bk is included

The unit of analysis is the composer, and these five composers are in MAPS. Leaving them out because they are obscure would itself be a selection effect of the kind this analysis measures. A composer who cannot be identified stays in the total without a nationality, as unmatched composers do elsewhere in the analysis.

## Leads not used as evidence

These pages helped to find or cross-check the sources above. They were not archived and no claim rests on them alone.

- DAHR, Gustav Lange: https://adp.library.ucsb.edu/names/102842
- DAHR, Heinrich Lichner: https://adp.library.ucsb.edu/names/111102
- Encyclopedia.com, Lange, Gustav: https://encyclopedia.com/arts/dictionaries-thesauruses-pictures-and-press-releases/lange-gustav
- Schott, Zu Weihnachten op.172/5: https://schott-music.com/en/zu-weihnachten-noc43075.html
- Stretta, Gustav Lange (1830-1889), Zu Weihnachten op.172/5: https://www.stretta-music.dk/lange-zu-weihnachten-op-1725-nr-1657044.html
- Schott, Heinrich Lichner (country of origin Germany): https://www.schott-music.com/en/person/heinrich-lichner
- Boosey & Hawkes, Lichner, Stille Nacht op.269/3: https://boosey.com/shop/prod/Lichner-Heinrich-Stille-Nacht-heilige-Nacht-op-269-3-piano/2122410 (listed in search results on 2026-11-28; on 2026-11-29 the address showed only a generic page)
- AMA Verlag Christmas catalogue (M.P. Heller op.47): https://www.amaverlag.com/wp-content/uploads/2024/04/AMA-Katalog-Weihnachten.pdf

## Search log

Web searches run in chat on 2026-11-28, in this order:

1. Heinrich Lichner "Silent Night" fantasia Op. 269 composer 1829
2. Gustav Lange "To Christmas" OR "Weihnachten" Op. 172 piano composer
3. "M. P. Heller" "Joy of Christmas" OR "Weihnachtsfreude" piano composer
4. "Robert Leonard" "Christmas Fantasia" Op. 99 OR "Weihnachtsfantasie" piano
5. "Ferd. Keller" OR "Ferdinand Keller" "Christmas Fantasia" OR "Weihnachts-Fantasie" piano composer
6. Gustav Lange Komponist 1830 1889 Schwerstedt Wernigerode Klavier
7. "M. P. Heller" Weihnachtsfreude Klavier Fantasie
8. "Robert Leonard" Komponist 1868 1916
9. "Ferd. Keller" Klavier Weihnachten Fantasie Komponist

Pages read directly in chat:

- 2026-11-28: https://www.genuin.de/webbooklets/GEN23849_webbooklet.pdf
- 2026-11-29: https://heinrichshofen.de/en/instrumental/keyboard-instruments/piano/piano-solo/2773/silent-night-holy-night-op.-269-nr.-3 (readable, "Composer: Heinrich Lichner")
- 2026-11-29: the Boosey & Hawkes address above (generic page, not usable)

Earlier exploratory searches in the same chat reached some of the same IMSLP, Stretta, Wikipedia and Genuin pages; their exact wording was not kept.

## Verification (Claude Code, 2026-11-29)

Everything above this section is the author's text, written into this file unchanged. Each claim below was checked against a page archived under external/ or against the local MusicBrainz mirror (replication sequence 190240, last replication 2026-11-04). The queries, their parameters and their result rows are saved in external/sources_2026-11-29/mb_queries.json, written by external/sources_2026-11-29/scripts/mb_queries.py (read-only session, no network). Every claim has a row in validation/en/maps_prefixes_sources.csv. IMSLP pages give life dates with a dash; they are written here with "to".

### br: Johannes Brahms

- work_attribution: passed. external/sources_2026-11-28/maps_wayback/009_brahms_2008.html (Wayback 20080407194246) lists br_im2, br_im5 and br_im6 as "7 Fantasia, Opus 116 (1892)", No. 2, No. 5 and No. 6 (Intermezzo). The page writes "7 Fantasia", not "7 Fantasien" as in "Starting point" above; the work is the same.
- identity_and_dates: passed. IMSLP Category:Brahms, Johannes (external/sources_2026-11-29/pages/014_imslp_cat_Brahms_Johannes.html, fetched in this round because no IMSLP page for Brahms had been archived before): 7 May 1833 to 3 April 1897; the local mirror has the same dates.
- mb_gid: passed. c70d12a2-24fe-4f83-a6e6-57d84f8efb51: in the Authorities line of page 014; the only artist named Johannes Brahms in the local mirror; its IMSLP link is Category:Brahms,_Johannes; the same identifier as the MAESTRO and SMD composer Johannes Brahms.
- nationality: Germany, from MusicBrainz (nationality_approx; area Germany). Page 014 also has the category German people.
- era: Romantic (IMSLP period category People from the Romantic era, page 014).

### bk: Heinrich Lichner

- work_attribution: passed on the fallback, not on the publisher page. external/sources_2026-11-28/maps_wayback/029_xmas_2008.html (Wayback 20080914153549): bk_xmas1 = "Heinrich Lichner: Fantasia of Silent Night, Holy Night, Opus 269, No. 3". The Heinrichshofen page could not be archived: the address without www and without parameters (external/sources_2026-11-29/pages/013_heinrichshofen_lichner_op269_3_nowww.html, fetched 2026-11-29T09:19:00Z) redirected to the www address and returned HTTP 404, a generic page without Lichner or 269; the address with www and ?c=226 (pages/001) also returned 404, and the Wayback Machine has no copy (pages/011, empty result; pages/012, HTTP 504 twice). By the author's decision of 2026-11-29 the attribution rests on the piano-midi.de credit and on the local checks: Lichner, Heinrich is the only key with the surname Lichner in the IMSLP solo piano list and in the GiantMIDI candidate list (2026 re-run), and the only artist named Heinrich Lichner in the local mirror (no alias contains Lichner). The statement above that the page was readable from chat the same day could not be confirmed from here.
- identity_and_dates: passed. IMSLP Category:Lichner, Heinrich (pages/002): 6 March 1829 to 7 January 1898; "Aliases: Lichner"; the local mirror has 1829-03-06 to 1898-01-07. English Wikipedia (pages/003): "a prolific German composer, best known today for his teaching pieces". The DAHR birth day (1 January 1829) was not checked: DAHR is listed above as a lead and was not archived.
- mb_gid: passed. e3877cf0-6855-41cf-85b2-fcbac3780552: in the Authorities line of page 002; the only candidate in the local mirror; its IMSLP link is Category:Lichner,_Heinrich.
- nationality: Germany, from MusicBrainz (area Germany). Page 002 also has the category German people.
- era: Romantic (page 002).

### bk: Ferd. Keller (unidentified)

- work_attribution: passed. Page 029: bk_xmas2 = "Ferd. Keller: Christmas Fantasia".
- identity_and_dates: not identified, as stated above. The IMSLP solo piano list has the Keller keys Ludwig, Oswin, Paul and Robert; the GiantMIDI candidate list (2026 re-run) has August, F.J., Karl, Ludwig, Matthias, Oswin, Otto and Robert; the local mirror has no artist or alias Keller with a given name beginning Ferd.
- Local candidate: "Keller, F.J." in the GiantMIDI candidate list, not assigned. Not mentioned above: the saved IMSLP category data (2026-11-21 crawl) also has a key "Keller, F. J." with the categories American people and People from the Romantic era; it is not in the IMSLP solo piano list and is not assigned either, because nothing links it to this piece.
- mb_gid, nationality, era: none. Counted in the MAPS total as a composer without a nationality and without a period, under the key "bk: Keller, Ferd. (unidentified)".

### bk: Robert Leonard

- work_attribution: passed. Page 029: bk_xmas3 = "Robert Leonard: Christmas Fantasia, Opus 99". Genuin booklet GEN23849 (pages/007), track list: "Robert Leonard (1868 to 1916) Weihnachts-Fantasie, Op. 99 (1907)" (the booklet uses an en dash); the booklet text gives no birthplace or nationality for him.
- identity_and_dates: passed. IMSLP Category:Leonard, Robert (pages/008): 6 March 1868 to 3 June 1916; "Leopold Robert Löwenstein (birth name)"; the dates are given from ancestry records under his birth name "(born in Hamburg, died in Berlin-Charlottenburg)".
- namesake_rejected: passed. English Wikipedia, Robert Leonhardt (pages/009): born December 27, 1872 in Linz, died February 2, 1923 in New York City, an operatic baritone; "Beginning in December 1917 he billed himself as "Robert Leonard"".
- mb_gid: passed. 45888e35-611f-4968-9c6b-b9255b7247da, "Robert Léonard" (sort name "Léonard, Robert", type Person; no life dates, no area, no IMSLP link). Its only composer work in the local mirror is "Weihnachts‐Fantasie, Op. 99". No artist is named Robert Leonard or Robert Leonhardt. The frozen IMSLP and GiantMIDI r3 maps match "Leonard, Robert" to this identifier by sort name. Page 008 has no MusicBrainz identifier.
- nationality: Germany, from the IMSLP category German people, looked up by the IMSLP key Leonard, Robert (Method 6; the key is the title of page 008, and the pipeline finds it letter for letter in the saved IMSLP category data).
- era: Romantic (page 008).

### bk: M. P. Heller (Max Paul Heller)

- work_attribution: passed only as far as stated above. Page 029: bk_xmas4 = "M. P. Heller: Joy of Christmas (Christmas Fantasia)". No archived source names this piece.
- identity_and_dates: passed. IMSLP Category:Heller, Max Paul (pages/010): 12 April 1867 to ca.1945; "Alternative Names/Transliterations: M.P. Heller"; "The siblings Max and Paul Heller published mainly didactical piano works under the pseudonym M.P. Heller."
- mb_gid: none, as stated above. No artist or alias Max Paul Heller, M. P. Heller or M.P. Heller in the local mirror; the two artists named Paul Heller were born in 1971 (saxophone) and 1991 (tenor and composer).
- nationality: Germany, from the IMSLP category German people, looked up by the IMSLP key Heller, Max Paul (Method 6; page 010).
- era: Romantic (page 010). The AMA Verlag catalogue mentioned above was not archived and was not checked.

### bk: Gustav Lange

- work_attribution: passed. Page 029: bk_xmas5 = "Gustav Lange: To Christmas (Fantasia) , Opus 172 No. 5". The IMSLP work page (pages/004, requested as Piano_Pieces,_Op.172_(Lange,_Gustav)) is served as "Fantasien über beliebte Lieder, Op.172 (Lange, Gustav)", composer Lange, Gustav, and lists "5. Zu Weihnachten". The IMSLP solo piano list has the same work page under Lange, Gustav.
- namesake_rejected: passed. Lange, Gustav Frederik is a different key (IMSLP category Norwegian people); English Wikipedia (pages/006): "For the Norwegian musician, see Gustav Fredrik Lange". Not mentioned above: the IMSLP solo piano list also has a key "Lange, Fr. Gustav" (one work, Das häusliche Glück; no IMSLP nationality category; period Romantic). Nothing links it to Op.172, and it does not change the attribution, which rests on the Op.172 work page.
- identity_and_dates: passed. IMSLP Category:Lange, Gustav (pages/005): 13 August 1830 to 20 July 1889; the local mirror has 1830-08-13 to 1889-07-20, begin area Schwerstedt. English Wikipedia (pages/006): "a German composer known mainly for his melodious salon music for the piano"; "He lived for many years in Berlin and died at Wernigerode in 1889".
- mb_gid: passed. e901439c-78ea-4674-bbe7-462492de9a08: in the Authorities line of page 005; the only artist named Gustav Lange in the local mirror; its IMSLP link is Category:Lange,_Gustav. The DAHR entry was not checked (not archived), as stated above.
- nationality: Germany, from MusicBrainz (area Germany). Page 005 also has the category German people.
- era: Romantic (page 005).

### Summary

- Keys in out/bias_chapter/nationality_merged_persons.csv: br; bk: Lichner, Heinrich; bk: Keller, Ferd. (unidentified); bk: Leonard, Robert; bk: Heller, Max Paul; bk: Lange, Gustav.
- MAPS after the change: 24 composers; 22 with a MusicBrainz identifier; 21 with a MusicBrainz nationality; 23 with a merged nationality (Leonard and Heller from IMSLP categories); 1 without (Keller).
- Differences from the text above: (1) the Heinrichshofen page could not be archived (HTTP 404), so the Lichner attribution uses the fallback; (2) brahms.htm writes "7 Fantasia, Opus 116"; (3) the local data have two keys not named above, "Lange, Fr. Gustav" (IMSLP solo piano list) and "Keller, F. J." (saved IMSLP category data, American people), neither assigned; (4) the Brahms IMSLP page was archived in this round (pages/014); (5) the DAHR and AMA Verlag statements were not checked because those pages were not archived. No statement above was found to be contradicted by an archived page or by the local mirror.
