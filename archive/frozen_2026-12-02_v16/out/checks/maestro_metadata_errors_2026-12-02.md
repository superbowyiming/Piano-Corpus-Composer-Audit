# MAESTRO metadata errors (2026-12-02)

Purpose A. Read-only list, written by `out/checks/maestro_metadata_errors_2026-12-02.py`. It collects cases where the MAESTRO metadata itself is wrong (composer, catalogue number or key), not cases that are only ambiguous. Sources: the MAESTRO metadata file `raw/maestro-v3.0.0.csv` (identical to `maestro-v3.0.0.csv` of Zenodo record 4734828, version 3.0.0: md5 a58880e1f235de49a5914979dcc543ee in both), the notes of the work-level decisions in `overrides/work_overrides.csv`, IMSLP work pages archived on 2026-12-02 in `external/sources_2026-12-02_names/pages/` (manifest in the same folder), and the local MusicBrainz mirror (read only). Recordings = rows of the MAESTRO file with the same composer and title. No override or data file was changed.

## 1. Errors other than the Schubert catalogue numbers

| # | Type | MAESTRO composer | MAESTRO title | What is wrong | Correct | Evidence | Recordings | Suggested for the talk |
|---|---|---|---|---|---|---|---|---|
| 1 | composer | Claude Debussy | Barcarolle, Op. 60 | credited to Debussy | Frédéric Chopin, Barcarolle in F-sharp major, Op. 60 | `external/sources_2026-12-02_names/pages/013_imslp_Chopin_Barcarolle_Op60.html`: 'Barcarolle, Op.60 (Chopin, Frédéric)', Key 'F-sharp major'; work_overrides.csv decision reject, note 'composer error in MAESTRO: Barcarolle op. 60 is by Chopin' | 1 | yes |
| 2 | composer | Frédéric Chopin | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | credited to Chopin | Ludwig van Beethoven, Variations and Fugue in E-flat major, Op. 35 ('Eroica Variations') | `external/sources_2026-12-02_names/pages/014_imslp_Beethoven_Op35.html`: 'Variations and Fugue in E-flat major, Op.35 (Beethoven, Ludwig van)', Work Title 'Eroica Variations'; work_overrides.csv decision reject, note 'composer error in MAESTRO: the Eroica Variations op. 35 are by Beethoven' | 1 | yes |
| 3 | composer | Frédéric Chopin | Preludes, Book II, L 123, VI. Général Lavine - eccentric | credited to Chopin | Claude Debussy, Préludes, Book 2, No. 6 'Général Lavine, eccentric' | `external/sources_2026-12-02_names/pages/017_imslp_Debussy_Preludes_Livre2.html`: 'Préludes, Livre 2, CD 131 (Debussy, Claude)', contents 'General Lavine, eccentric (No.6)'; work_overrides.csv decision reject, note 'composer error in MAESTRO: General Lavine is by Debussy' | 1 |  |
| 4 | composer | Domenico Scarlatti | Sonata in D Major, K. 576 | credited to Scarlatti (whose sonatas are also numbered K.) | Wolfgang Amadeus Mozart, Piano Sonata No. 18 in D major, K. 576 | `external/sources_2026-12-02_names/pages/015_imslp_Mozart_K576.html`: 'Piano Sonata No.18 in D major, K.576 (Mozart, Wolfgang Amadeus)'; work_overrides.csv decision reject, note 'composer error in MAESTRO: the D major sonata K. 576 is by Mozart' | 1 | yes |
| 5 | catalogue number | Wolfgang Amadeus Mozart | Nine variations on a minuet by Duport, K537 | K. 537 is a piano concerto | 9 Variations on a Minuet by Duport, K. 573 | `external/sources_2026-12-02_names/pages/016_imslp_Mozart_K573.html`: '9 Variations on a Minuet by Duport, K.573'; `external/sources_2026-12-02_names/pages/028_imslp_Mozart_K537_guess.html`: 'Piano Concerto No.26 in D major, K.537', Instrumentation 'piano, orchestra'; MB work 6445acb3 '9 Variations for Piano in D major on a Menuet by Duport, K. 573'; work_overrides.csv decision use_work_gid, note '[sure] label says K537 (a piano concerto); the Duport Variations are K. 573' | 1 | yes |
| 6 | catalogue number | Alexander Scriabin | Etude Op. 8, No. 13 | Op. 8 has 12 etudes, so there is no No. 13 | one of the 12 Etudes, Op. 8 (which one cannot be told from the title) | `external/sources_2026-12-02_names/pages/027_imslp_Scriabin_Op8.html`: '12 Etudes, Op.8', Movements/Sections '12 etudes'; work_overrides.csv decision reject, note 'op. 8 has only 12 etudes; label error' | 1 |  |
| 7 | key | Frédéric Chopin | Scherzo No. 2 in B-flat Major, Op. 31 | major instead of minor | Scherzo No. 2 in B-flat minor, Op. 31 | `external/sources_2026-12-02_names/pages/024_imslp_Chopin_Scherzo2_Op31.html`: Key 'B-flat minor (ends in D-flat)'; MB work a8b0ecb3 'Scherzo no. 2 in B‐flat minor, op. 31'; work_overrides.csv decision use_work_gid, note '[sure] label says B-flat major; Scherzo no. 2 op. 31 is in B-flat minor' | 3 |  |
| 8 | key | Franz Liszt | Hungarian Rhapsody No. 10 in E-flat Major, S. 244/10 | E-flat instead of E | Hungarian Rhapsody No. 10 in E major, S. 244/10 | `external/sources_2026-12-02_names/pages/025_imslp_Liszt_HR10.html`: 'Hungarian Rhapsody No.10 in E major'; MB work 780ebd17 '19 Hungarian Rhapsodies, S. 244 / R. 106: No. 10 in E major'; work_overrides.csv decision use_work_gid, note '[sure] label says E-flat major; Hungarian Rhapsody no. 10 is in E major' | 1 |  |
| 9 | key | Johann Sebastian Bach | Prelude from English Suite No. 3 in G Major | major instead of minor | English Suite No. 3 in G minor, BWV 808 | `external/sources_2026-12-02_names/pages/029_imslp_Bach_English_Suite3_guess.html`: 'English Suite No.3 in G minor, BWV 808', Key 'G minor'; MB work 44707734 'Englische Suite Nr. 3 g-Moll, BWV 808: I. Prélude'; work_overrides.csv decision use_work_gid, note '[sure] label says G major; English Suite no. 3 is in G minor' | 1 |  |
| 10 | key | Ludwig van Beethoven | Sonata No. 11 in E-flat Major, Op. 22 (Complete) | E-flat instead of B-flat | Piano Sonata No. 11 in B-flat major, Op. 22 | `external/sources_2026-12-02_names/pages/026_imslp_Beethoven_Op22.html`: Key 'B-flat major'; MB work 94bc3c50 'Sonata for Piano no. 11 in B-flat major, op. 22'; work_overrides.csv decision use_work_gid, note '[sure] label says E-flat major; op. 22 is in B-flat major' | 1 |  |

## 2. Schubert sonatas: catalogue numbers counted up movement by movement

In these titles each movement of one sonata carries the next Deutsch number, so the number names another sonata (in another key). The key in the title is right; the number is wrong. The correct number, from the note of the decision, agrees with the key on the archived IMSLP page.

| Correct sonata | MAESTRO titles (composer Franz Schubert) | Recordings | Evidence |
|---|---|---|---|
| D. 840 | Sonata in C Major, D841; Sonata in C Major, D842; Sonata in C Major, D843 | 3 | `external/sources_2026-12-02_names/pages/023_imslp_Schubert_D840.html`; MB work faf31e79 'Sonata for Piano no. 15 in C major, D. 840 "Reliquie"' |
| D. 845 | Sonata in A Minor, D. 846; Sonata in A Minor, D. 847; Sonata in A Minor, D. 848 | 3 | `external/sources_2026-12-02_names/pages/022_imslp_Schubert_D845.html`; MB work 12b2dd39 'Sonata for Piano no. 16 in A minor, op. 42, D. 845' |
| D. 894 | Sonata in G Major, D. 895; Sonata in G Major, D. 896; Sonata in G Major, D. 897 | 6 | `external/sources_2026-12-02_names/pages/021_imslp_Schubert_D894.html`; MB work d0b81cac 'Sonata for Piano no. 18 in G major, op. 78, D. 894' |
| D. 958 | Sonata in C  Minor, D. 959; Sonata in C  Minor, D. 960; Sonata in C  Minor, D. 961; Sonata in C Minor, D. 959; Sonata in C Minor, D. 960; Sonata in C Minor, D. 961 | 9 | `external/sources_2026-12-02_names/pages/018_imslp_Schubert_D958.html`; MB work 5860cd7d 'Sonata for Piano no. 19 in C minor, D. 958' |
| D. 959 | Sonata in A D960; Sonata in A D961; Sonata in A D962 | 7 | `external/sources_2026-12-02_names/pages/019_imslp_Schubert_D959.html`; MB work c782e7e9 'Sonata for Piano no. 20 in A major, D. 959' |
| D. 960 | Son. in Bb D.961; Sonata in B-flat Major D. 961; Sonata in B-flat Major D. 962; Sonata in B-flat Major D. 963; Sonata in B-flat Major, D. 961; Sonata in B-flat Major, D. 962; Sonata in B-flat Major, D. 963 | 9 | `external/sources_2026-12-02_names/pages/020_imslp_Schubert_D960.html`; MB work 9b2804ae 'Sonata for Piano no. 21 in B-flat major, D. 960' |

## 3. Count by type

| Type | Titles | Recordings |
|---|---|---|
| composer | 4 | 4 |
| catalogue number | 27 | 39 |
| key | 4 | 6 |
| all | 35 | 49 |

The catalogue-number row includes the 25 Schubert titles of section 2 (37 recordings).

## 4. Suggested for the talk

The five clearest cases, each with an archived IMSLP page: Barcarolle, Op. 60 under Debussy (it is Chopin's); the Eroica Variations, Op. 35 under Chopin (Beethoven's); Sonata in D major, K. 576 under Scarlatti (Mozart's); the Duport Variations numbered K537 (K. 537 is a piano concerto; the variations are K. 573); and Schubert's C minor sonata D. 958, whose movements are numbered D. 959, D. 960 and D. 961.

## 5. Not counted

- Ambiguous, not errors: 'Prelude and Fugue in D-flat Major, WTC I, BWV 848' (D-flat and C-sharp are enharmonic); the Schubert / Godowsky Moment Musical labelled F-sharp minor (an arrangement may be transposed); 'Tarantella, Venezia e Napoli in G Minor, S.159' (the decision note says only that the label may be wrong); 'Sonata in A Min.' under Schubert (three A minor sonatas exist); 'Valse-Caprice No. 6 from Soirees de Vienne' under Schubert (Liszt's piece on Schubert's waltz; credited to Liszt under the RDA rule, `validation/en/arrangement_rule_rda.md`).
- No spelling errors are recorded in `overrides/work_overrides.csv`; the many spellings of one title (for example of Chopin's Op. 22) are variants, not errors.
