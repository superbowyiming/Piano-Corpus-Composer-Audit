# Who is the composer of a piece that involves two people: the RDA rule

Decided by the author, 2026-11-30. Applies to the corpora whose composers this project assigns: MAESTRO, SMD and MAPS (MUS subset). The other lists (IMSLP solo piano list, GiantMIDI candidate list (2026 re-run), GiantMIDI-Piano composer list, PBSCR, PBSCR 100-composer list) take their composer keys from IMSLP or from the datasets and are not changed by this rule.

The classification of every piece is in validation/en/two_person_pieces_rda.csv. The rule follows the library cataloguing standard RDA (Resource Description and Access), which separates an arrangement (a new expression of the original work) from an adaptation (a new work). The texts are archived in external/sources_2026-11-30/pages/ (files 001 to 005).

## 1. The rule

**Arrangement (new expression).** The composer is the original composer; the person who made the piano version is recorded as arranger.

- "arrangements, transcriptions, versions, settings, etc., in which music for one medium of performance has been rewritten for another" and "simplified versions of previously existing musical works" (RDA 6.28.3.2.1; file 002_yale_rda_6.28.3.2_arrangements.html).
- The access point is "the authorized access point representing the original work" with "the term arranged" (file 002).
- Arranger of music: "Rewrites the composition for a medium of performance different from that for which the work was originally intended. ° may also modify the work for the same medium of performance, etc., keeping the musical substance of the original composition essentially unchanged." (RDA I.3.1; file 003_yale_rda_composer_relationship.html, a PDF)

**Adaptation (new work).** The composer is the person who wrote the piano piece; the note says "based on" the original composer.

- "arrangements described as freely transcribed, based on, etc., and other arrangements incorporating new material", "paraphrases of various works or of the general style of another composer", "arrangements in which the harmony or musical style of the original has been changed" (RDA 6.28.1.5; file 001_yale_rda_6.28.1.5_adaptations.html, a PDF).
- Composer: "Creates a musical work. Use also for persons, etc., who ° adapt another musical work to form a distinct alteration (e.g., free transcription), paraphrasing a work ° create a work in the general style of another composer ° create a work that is based on the music of another composer (e.g., variations on a theme)." (RDA I.2.1; file 003)
- Variations on a theme are counted here. LC calls them "a related work, not an adaptation" (file 005_jsc_6JSC-ALA-14-LC-response.pdf), but the composer designator above gives the composer field the same result: the author of the variations.

**In case of doubt.** "In case of doubt about whether a work is an arrangement, etc., or an adaptation, treat it as an arrangement, etc." (RDA 6.28.1.5, file 001; also 6.28.1.5.2 in file 004_jsc_6JSC-MusicWG-4-rev-Sec-final.pdf, followed by "(see 6.28.3)"). LC agrees that "it can be difficult to distinguish between the modifications that represent musical arrangements (new expressions in RDA), and the modifications that result in adaptations (new works in RDA)" (file 005).

## 2. How a piece is classified

Only the following are used: the MAESTRO title or the MAPS or SMD file title, the matched MusicBrainz work (name, comment, parent work; local mirror), override notes, and IMSLP pages archived under external/. General knowledge is not used.

1. **A markers:** Paraphrase (also "Parap."), Réminiscences (also "Rem. of"), Fantasy, Fantasia, Fantasie, Fantasien, Variations, Variationen, "Var.", "theme by", "theme from", "on a theme", super, über, "based on", d'après, nach, after, freely. They count in the title or the matched MB work name, and as "based on" or "theme by" in an override note or on an archived IMSLP page. "after" was added by the author on 2026-11-30 (same meaning as d'après and nach). A marker that belongs to the original work's own title is not counted: that is, when the matched MB work is the original itself (its composer is the original composer and its comment does not describe a piano version). The only case is Franck's "Prélude, Fugue et Variation", matched to the organ work.
2. **Medium evidence (R):** the original's medium is visibly different from solo piano. Signs are opera, song, Lieder, mélodies, cantata, ballet, organ or overture in a title or the MB work, or the instrumentation of an archived IMSLP page. A sign found in any title of the same MB work counts for all its titles.
3. **Initial class:**
   - A: an A marker and no medium evidence.
   - R: medium evidence and no A marker.
   - B: an A marker and medium evidence together; or neither (piano to piano, or the original's medium not stated).
   - O: not an arrangement or an adaptation (see section 3).
4. **B pieces are looked up in the LC Name Authority File.** The interface is the id.loc.gov suggest2 keyword search, https://id.loc.gov/authorities/names/suggest2?q=QUERY&searchtype=keyword&count=50. For each work there is one search under the person who made the piano version and one under the original composer, and more where needed. The records used are archived as MARC XML (https://id.loc.gov/authorities/names/ID.marcxml.xml), and the heading is the 1XX field. The outcomes:
   - a heading under the adapter: A;
   - under the original composer with "arranged": R;
   - no record of this piano version (only the original work, or nothing), or contradictory records: R, by the in-case-of-doubt rule.
   - A general "arranged" record of the original that cites a different publication does not contradict a record of the piece itself.

The 2026-11-30 check (out/checks/rda_classification_2026-11-30.md) made a piece with an A marker in its title or MB work name an A even when the medium also differed. The rule above restores the full step 2 rule ("A and R together: B"). This sent five Rigoletto groups, Grünfeld's Soirée de Vienne and Lange's Op. 172 No. 5 to LC:
- Rigoletto and Grünfeld came back A;
- Lange came back R by doubt, with no named original, so the composer stays Lange.

## 3. Out of scope and not counted

- **Completions and co-composed works** are out of scope (class O) and stay as they are. The only case is Albéniz's Navarra, which MusicBrainz credits to Albéniz and Déodat de Séverac (completion).
- **SMD Mozart_KV265 and Mozart_KV398:** they are variations by Mozart, so under this rule the composer is Mozart in any case; their theme sources are not recorded.
- **Arrangers** are recorded by name in validation/en/two_person_pieces_rda.csv. They are not matched to MusicBrainz and not counted as composers. This applies in particular to Delle Vigne, Arcadi Volodos and Myra Hess, who have no MusicBrainz match in the project.
- **Notes** ("based on ...") are recorded only in validation/en/two_person_pieces_rda.csv. The pipeline is changed only where the composer changes: two MAESTRO pieces, overrides/composer_overrides.csv rows 30 and 31.

## 4. Comparison with IMSLP

IMSLP's placement of the 34 pieces with archived work pages agreed with this classification in every case; those pages were archived to check existing settings and are not a random sample.
