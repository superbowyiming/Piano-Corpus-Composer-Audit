# 阶段 2（MAESTRO 作品层对齐）摘要：第六次运行（2026-11-16，MAESTRO 作品层收尾）

这次运行用的脚本：

| 脚本 | 修改时间 | SHA-256 前 8 位 |
|---|---|---|
| stage2_title_parser.py | 2026-11-16 17:15:33 | ceae626c |
| stage2_work_alignment.py | 2026-11-16 18:02:29 | db3d7dbf |

单元测试：解析函数 108/108 条通过，合集规则自检 15/15 条通过，override 键 5/5 条通过。

生成时间：2026-11-16 18:03。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。第四次运行的自动接受结果已经人工验收（见第 7 节）；这一轮的结果没有另外验收。

## 0. 先看这几个数

MAESTRO 共 856 个（canonical_composer, canonical_title）组合，1,276 行。

| 类别 | 组合数 | 行数 |
|---|---|---|
| 自动接受（配到作品，不需要人工核对） | 667/856 (77.9%) | 1,033/1,276 (81.0%) |
| needs_review（需要人工核对） | 1/856 (0.1%) | 1/1,276 (0.1%) |
| 　其中：已经配到一个作品，等你确认 | 1 | 1 |
| 　其中：没有配到作品 | 0 | 0 |
| 由 work_overrides 决定 | 188 | 242 |

### 这次修改前后（和第五轮比）

| 项目 | 第五轮（archive/stage2_r5） | 这一轮 |
|---|---|---|
| 自动接受的组合 | 694 | 667 |
| 自动接受的行数 | 1067 | 1033 |
| 需要人工核对的组合 | 162 | 1 |
| 需要人工核对的行数 | 209 | 1 |
| match_method = collection_map | 35 | 34 |
| match_method = exact_catalog | 376 | 363 |
| match_method = exact_catalog_dedup | 235 | 229 |
| match_method = fuzzy | 37 | 33 |
| match_method = key_genre | 9 | 9 |
| match_method = none | 148 | 0 |
| match_method = original_work_of_arrangement | 5 | 0 |
| match_method = override_reject | 0 | 23 |
| match_method = override_use_work_gid | 11 | 165 |

和第五轮相比，match_method、所配作品、是否核对或核对原因有变化的组合：178 个，全部列出。

| composer_main | arranger | MAESTRO 标题 | 行数 | 第五轮 | 这一轮 | 第五轮配到的作品 | 这一轮配到的作品 |
|---|---|---|---|---|---|---|---|
| Alexander Scriabin |  | Entragete, Op.63 | 1 | none，核对=yes（exact_multiple_tied） | override_use_work_gid，核对=no |  | 2 Poèmes, op. 63 |
| Alexander Scriabin |  | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Alexander Scriabin |  | Etude Op. 8, No. 13 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Alexander Scriabin |  | Fragilite, Op.51 | 1 | none，核对=yes（exact_multiple_tied） | override_use_work_gid，核对=no |  | Quatre morceaux, op. 51 |
| Alexander Scriabin |  | Sonata No. 2 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Piano Sonata no. 2 in G-sharp minor, op. 19 "Sonata-Fantasy" |
| Alexander Scriabin |  | Sonata No. 9 | 2 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Piano Sonata no. 9, op. 68 "Messe noire". Moderato quasi andante |
| Carl Maria von Weber |  | Sonata No. 1, 2nd, 3rd and 4th movements | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 1 in C major, op. 24 |
| Charles Gounod | Franz Liszt | Faust Waltz | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Valse de l’opéra “Faust”, S. 407 |
| Claude Debussy |  | "Feux d'artifice" from Book II | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé |
| Claude Debussy |  | "Images", Series I | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Images, Livre 1, L. 110, CD 105 |
| Claude Debussy |  | "Les collines d'Anacapri" from Preludes, Book I | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre I, L. 117, CD 125: V. Les collines d'Anacapri. Très modéré |
| Claude Debussy |  | "Ondine" from Book II | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: VIII. Ondine. Scherzando |
| Claude Debussy |  | "Voiles" from Preludes, Book I | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre I, L. 117, CD 125: II. Voiles. Modéré |
| Claude Debussy |  | Barcarolle, Op. 60 | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Claude Debussy |  | Bruyeres | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: V. Bruyères. Calme |
| Claude Debussy |  | Estampes (Complete) | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Estampes, L. 100, CD 108 |
| Claude Debussy |  | Etude "Pour le arpeges composes" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Études, L. 136: XI. Pour les arpèges composés |
| Claude Debussy |  | Etude "Pour les accords" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Études, L. 136: XII. Pour les accords |
| Claude Debussy |  | Etude "Pour les huit doigts" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Études, L. 136: VI. Pour les huits doigts |
| Claude Debussy |  | Etude No. 6, Book I, "Pour les huits doigts" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Études, L. 136: VI. Pour les huits doigts |
| Claude Debussy |  | Etude No. 7 "Study in Chromatic Steps" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Études, L. 136: VII. Pour les degrés chromatiques |
| Claude Debussy |  | Feux d'artifice | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé |
| Claude Debussy |  | Four Preludes | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Claude Debussy |  | Image (Book II) | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Claude Debussy |  | Images Book II | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Images, Livre 2, L. 111, CD 120 |
| Claude Debussy |  | Images, Book I | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Images, Livre 1, L. 110, CD 105 |
| Claude Debussy |  | Images, Book II | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Images, Livre 2, L. 111, CD 120 |
| Claude Debussy |  | Les Collines d'Anacapri from Book I | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre I, L. 117, CD 125: V. Les collines d'Anacapri. Très modéré |
| Claude Debussy |  | Pagodas from Estampes No. 1 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Estampes, L. 100: I. Pagodes. Modérément animé |
| Claude Debussy |  | Pour le piano (Complete) | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Pour le piano, L. 95, CD 95 |
| Claude Debussy |  | Prelude No. 24 "Fireworks" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé |
| Claude Debussy |  | Preludes No. 2, 6, 12 | 2 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Claude Debussy |  | Preludes, Book II, III - La puerta del vino | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: III. La puerta del Vino. Mouvement de Habanera |
| Claude Debussy |  | Preludes, Book II, VII - La terasse des audiences du clair de lune | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent |
| Claude Debussy |  | PreludesBII/7-12 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Préludes, Livre II, L. 123 |
| Claude Debussy |  | SuiteBergamasque | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Suite bergamasque, L. 75, CD 82 |
| Claude Debussy |  | Three Etudes | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Douze Études, pour piano, L. 136, CD 143 |
| César Franck |  | Prel./Chor./Fug. | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Prélude, choral et fugue FWV 21 |
| César Franck |  | Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne | 1 | exact_catalog_dedup，核对=yes（title_suggests_arrangement） | override_use_work_gid，核对=no | Prélude, Fugue et Variation, op. 18, FWV 30, CFF 30b | Prélude, Fugue et Variation, op. 18, FWV 30, CFF 30b |
| César Franck |  | Prélude, chorale, et fugue, M. 21 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Prélude, choral et fugue FWV 21 |
| Domenico Scarlatti |  | Sonata in C Major, K. 179 | 1 | none，核对=yes（source_label_conflict） | override_reject，核对=no |  |  |
| Domenico Scarlatti |  | Sonata in D Major, K. 576 | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Domenico Scarlatti |  | Two Sonatas | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Franz Liszt |  | "La Campanella" | 3 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor |
| Franz Liszt |  | Annes de Pelerinage III: Le jeux d'eau a la Villa d'Este | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Les Jeux d’eaux à la Villa d’Este, S. 163 no. 4 |
| Franz Liszt |  | Au bord d'une source | 1 | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | Au bord d'une source, S. 160 no. 4 | Au bord d'une source, S. 160 no. 4 |
| Franz Liszt |  | Concert Etude "Gnomenreigen" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Zwei Konzertetüden, S. 145, Nr. 2: Gnomenreigen |
| Franz Liszt |  | Concert Etude "La Leggierezza" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Trois études de concert, S. 144: II. "La leggierezza" in F minor |
| Franz Liszt |  | Concert Etude "Un Sospiro" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Trois études de concert, S. 144: III. "Un sospiro" in D-flat major |
| Franz Liszt |  | Concert Etude "Waldesrauschen" | 2 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Zwei Konzertetüden, S. 145, Nr. 1: Waldesrauschen |
| Franz Liszt |  | Concert Etude No. 2 "Gnomenreigen" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Zwei Konzertetüden, S. 145, Nr. 2: Gnomenreigen |
| Franz Liszt |  | Dante Sonata | 5 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Années de pèlerinage, Deuxième année; Italie, S. 161: Après une lecture de Dante: Fantasia quasi sonata, S. 161 no. 7 |
| Franz Liszt |  | Hungarian Rhapsody | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Franz Liszt |  | Hungarian Rhapsody No. 10 in E-flat Major, S. 244/10 | 1 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 10 in E major |
| Franz Liszt |  | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | collection_map，核对=yes（title_suggests_arrangement） | override_use_work_gid，核对=no | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor |
| Franz Liszt |  | Mephisto Waltz | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” |
| Franz Liszt |  | Rem. of Don Juan | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Réminiscences de Don Juan, S. 418 |
| Franz Liszt |  | Rhapsody Esp. | 2 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Rhapsodie espagnole, S. 254, R. 90 |
| Franz Liszt |  | Rigoletto Paraphrase | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |
| Franz Liszt |  | Sonetto 123 del Petrarca | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 123 del Petrarca, S. 161 no. 6 |
| Franz Liszt |  | Spanish Rhapsody | 2 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Rhapsodie espagnole, S. 254, R. 90 |
| Franz Liszt |  | Tarantella | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Venezia e Napoli, S. 162: no. 3. Tarantella |
| Franz Liszt |  | Tarantella from Annees de Pelerinage 2eme Annee | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Venezia e Napoli, S. 162: no. 3. Tarantella |
| Franz Liszt |  | Tarantelle di Bravura, S. 386 | 1 | exact_catalog_dedup，核对=yes（dedup_among_different_pieces; matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | Tarantelle di bravura d’après la tarantelle de La muette de Portici, S. 386/1 | Tarantelle di bravura d’après la tarantelle de La muette de Portici, S. 386/1 |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | override_use_work_gid，核对=no | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |
| Franz Schubert |  | "Der Mueller und der Bach" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Der Müller und der Bach, S. 565 no. 2 |
| Franz Schubert |  | "Erlkoenig" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Erlkönig, S. 558 Nr. 4 |
| Franz Schubert |  | Son. in Bb D.961 | 3 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in A D960 | 3 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 20 in A major, D. 959 |
| Franz Schubert |  | Sonata in A D961 | 3 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 20 in A major, D. 959 |
| Franz Schubert |  | Sonata in A D962 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Tantum ergo, D. 962 | Sonata for Piano no. 20 in A major, D. 959 |
| Franz Schubert |  | Sonata in A Min. | 8 | none，核对=yes（key_genre_multiple） | override_reject，核对=no |  |  |
| Franz Schubert |  | Sonata in A Minor, D. 846 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Normans Gesang, D. 846 | Sonata for Piano no. 16 in A minor, op. 42, D. 845 |
| Franz Schubert |  | Sonata in A Minor, D. 847 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Trinklied aus dem 16 Jahrhundert, D. 847 | Sonata for Piano no. 16 in A minor, op. 42, D. 845 |
| Franz Schubert |  | Sonata in A Minor, D. 848 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Nachtmusik, D. 848 | Sonata for Piano no. 16 in A minor, op. 42, D. 845 |
| Franz Schubert |  | Sonata in B-flat Major D. 961 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in B-flat Major D. 962 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Tantum ergo, D. 962 | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in B-flat Major D. 963 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Offertorium "Intende voci", D. 963 | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in B-flat Major, D. 961 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in B-flat Major, D. 962 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Tantum ergo, D. 962 | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in B-flat Major, D. 963 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Offertorium "Intende voci", D. 963 | Sonata for Piano no. 21 in B-flat major, D. 960 |
| Franz Schubert |  | Sonata in C  Minor, D. 959 | 1 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in C  Minor, D. 960 | 1 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in C  Minor, D. 961 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in C Major, D841 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | 2 Deutsche Tänze, D. 841 | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" |
| Franz Schubert |  | Sonata in C Major, D842 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Totengräbers Heimweh, D. 842 | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" |
| Franz Schubert |  | Sonata in C Major, D843 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | Lied des gefangenen Jägers, D. 843 | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" |
| Franz Schubert |  | Sonata in C Minor, D. 959 | 2 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in C Minor, D. 960 | 2 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in C Minor, D. 961 | 2 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 19 in C minor, D. 958 |
| Franz Schubert |  | Sonata in G Major, D. 895 | 2 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 18 in G major, op. 78, D. 894 |
| Franz Schubert |  | Sonata in G Major, D. 896 | 2 | exact_catalog，核对=no | override_use_work_gid，核对=no | Fröhliches Scheiden, D. 896 | Sonata for Piano no. 18 in G major, op. 78, D. 894 |
| Franz Schubert |  | Sonata in G Major, D. 897 | 2 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 18 in G major, op. 78, D. 894 |
| Franz Schubert |  | Valse-Caprice No. 6 from Soirees de Vienne | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito |
| Franz Schubert |  | Wanderer Fantasy | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Fantasy in C major, D. 760 “Wanderer” |
| Franz Schubert | Franz Liszt | Die Forelle | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | override_use_work_gid，核对=no | Die Forelle, D. 550 | Die Forelle, S. 564 |
| Franz Schubert | Franz Liszt | Fruelingsglaube, Die Junge Nonne | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | 12 Lieder von Franz Schubert, S. 558 |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Franz Schubert | Franz Liszt | Staendchen from Schwannengesang, R245/7 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Schwanengesang, S. 560: No. 7. Ständchen |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 1 | none，核对=yes（only_other_arrangement_found） | override_use_work_gid，核对=no |  | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato |
| Frédéric Chopin |  | Barcarolle in F# | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Barcarolle in F‐sharp major, op. 60 |
| Frédéric Chopin |  | Nocturne in C-Sharp Minor, Op. Posth. | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Nocturne no. 20 in C‐sharp minor “Reminiscence”, op. posth. 1 no. 16, B. 49, KKIVa/16 |
| Frédéric Chopin |  | Nocturne in Db | 2 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Nocturne no. 8 in D‐flat major, op. 27 no. 2: Lento sostenuto |
| Frédéric Chopin |  | Preludes, Book II, L 123, VI. Général Lavine - eccentric | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Frédéric Chopin |  | Scherzo No. 2 in B-flat Major, Op. 31 | 3 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Scherzo no. 2 in B‐flat minor, op. 31 |
| Frédéric Chopin |  | Sonata No. 3 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Sonata for Piano no. 3 in B minor, op. 58 |
| Frédéric Chopin |  | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | 1 | none，核对=yes（source_label_conflict） | override_reject，核对=no |  |  |
| George Frideric Handel |  | Chaconne in G | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Suite de pièce in G major, Vol. 2 no. 2, HWV 435 |
| George Frideric Handel |  | Suite No. 3 in D Minor | 2 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Suite de pièce in D minor, Vol. 1 no. 3, HWV 428 |
| Georges Bizet | Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Vladimir Horowitz |  | Carmen Variations | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Variations on a Theme from Carmen |
| Henry Purcell |  | Suite in C Major, Z. 666 (Complete) | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Harpsichord Suite no. 5 in C major, Z. 666 |
| Isaac Albéniz |  | Evocacion from "Iberia" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Iberia, B. 47: Book I: I. Evocación |
| Isaac Albéniz |  | Iberia Book II | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Iberia, B. 47 |
| Isaac Albéniz |  | Iberia, Evocation, Triana | 2 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Iberia, B. 47 |
| Isaac Albéniz |  | Triana from 'Iberia' | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Iberia, B. 47: Book II: III. Triana |
| Jean-Philippe Rameau |  | RameauSelections | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Wolfgang Amadeus Mozart |  | 12 Variations on a Theme from a Menuet by Fischer | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | 12 Variations on J. C. Fischer: Minuet for Piano in C major, K. 189a/179 |
| Johann Sebastian Bach |  | English Suite no. 3 in G Minor, Prelude | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Englische Suite Nr. 3 g-Moll, BWV 808: I. Prélude |
| Johann Sebastian Bach |  | French Suite No. 5 in G Major | 3 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Französische Suite Nr. 5 G-dur, BWV 816 |
| Johann Sebastian Bach |  | Partita No. 6 in E Minor | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Partita no. 6 in E minor, BWV 830 |
| Johann Sebastian Bach |  | Prelude & Fugue | 2 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Johann Sebastian Bach |  | Prelude & Fugue in G Minor, WTK II | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885 |
| Johann Sebastian Bach |  | Prelude and Fugue in A Minor, WTC II, BWV 847 | 1 | none，核对=yes（source_label_conflict） | override_reject，核对=no |  |  |
| Johann Sebastian Bach |  | Prelude and Fugue in B-Moll, No. 22 WTKII | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891 |
| Johann Sebastian Bach |  | Prelude and Fugue in D Major, Book II | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 5 in D major, BWV 874 |
| Johann Sebastian Bach |  | Prelude and Fugue in D Minor, Book II | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 6 in D minor, BWV 875 |
| Johann Sebastian Bach |  | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848 |
| Johann Sebastian Bach |  | Prelude from English Suite No. 3 in G Major | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Englische Suite Nr. 3 g-Moll, BWV 808: I. Prélude |
| Johann Sebastian Bach |  | Prelude from the English Suite No. 6 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Englische Suite Nr. 6 d-Moll, BWV 811: I. Prélude |
| Johann Sebastian Bach |  | Toccata from Partita No. 6 in E Minor, Missing Opening!!!! | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Partita no. 6 in E minor, BWV 830: I. Toccata |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Chaconne, BWV 1004, BV B24 |
| Franz Liszt |  | Var. on BACH | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Johann Sebastian Bach | Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | override_use_work_gid，核对=no | Kantate, BWV 147 „Herz und Mund und Tat und Leben“ | Jesu, Joy of Man’s Desire, from BWV 147 |
| Johannes Brahms |  | 16 Waltzes, Op. 39 | 1 | none，核对=yes（exact_multiple_tied） | override_use_work_gid，核对=no |  | 16 Walzer, op. 39 |
| Johannes Brahms |  | Intermezzos Op. 119 | 1 | exact_catalog_dedup，核对=no | exact_catalog_dedup，核对=yes（source_label_conflict） | Klavierstücke, op. 119 | Klavierstücke, op. 119 |
| Johannes Brahms |  | Sonata No. 1 | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Sonata for Piano no. 1 in C major, op. 1 |
| Joseph Haydn |  | Andante w/Var. | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Andante con variazioni in F-moll, Hob. XVII:6 "Un piccolo divertimento" |
| Joseph Haydn |  | Sonata in B-flat Major, Hob.XVI:41 | 2 | none，核对=yes（exact_multiple_tied） | override_use_work_gid，核对=no |  | Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41 |
| Leoš Janáček |  | In the Mists, I. Andante   | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | V mlhách: I. Andante - Poco mosso |
| Leoš Janáček |  | Piano Sonata 1. X. 1905 "From the Street" | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Sonata 1. X. 1905 |
| Leoš Janáček |  | Sonata 1.x.1905 "On the Streets" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata 1. X. 1905 |
| Ludwig van Beethoven |  | Sonata No. 11 in E-flat Major, Op. 22 (Complete) | 1 | none，核对=yes（source_label_conflict） | override_use_work_gid，核对=no |  | Sonata for Piano no. 11 in B-flat major, op. 22 |
| Ludwig van Beethoven |  | Sonata Op. 81 No. 26, 'Les Adieux' | 2 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Sonata for Piano no. 26 in E‐flat major, op. 81a “Les Adieux” |
| Mily Balakirev |  | In the Garden, Etude-Idyll | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Etude-Idyll in D-flat major, "In the Garden" |
| Mily Balakirev |  | Islamei | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | “Islamey, Oriental Fantasy”, op. 18 |
| Mily Balakirev |  | Islamey | 1 | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | Oriental Fantasy, op. 18 “Islamey” | “Islamey, Oriental Fantasy”, op. 18 |
| Mily Balakirev |  | Oriental Fantasy "Islamey" | 1 | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | “Islamey, Oriental Fantasy”, op. 18 | “Islamey, Oriental Fantasy”, op. 18 |
| Modest Mussorgsky |  | Pictures at an E | 2 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Pictures at an Exhibition |
| Modest Mussorgsky |  | Pictures at an Exhibition | 4 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Pictures at an Exhibition |
| Niccolò Paganini | Franz Liszt | Etude No. 6 in A Minor | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Grandes études de Paganini, S. 141: No. 6. Variations in A minor |
| Nikolai Medtner |  | Fairy Tales Op. 51 No. 1, 2 and No. 3 | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | 6 Fairy Tales, op. 51 |
| Nikolai Medtner |  | Two Fairy Tales | 1 | none，核对=yes（fuzzy_below_threshold） | override_reject，核对=no |  |  |
| Orlando Gibbons |  | Pavan | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Percy Grainger |  | Ramble on the Last Love - Duet | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Ramble on the Love-Duet from Strauss's "Der Rosenkavalier" |
| Pyotr Ilyich Tchaikovsky |  | Meditation | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | 18 Pieces, op. 72: V. Méditation |
| Pyotr Ilyich Tchaikovsky |  | Russian Scherzo Op. 1 | 1 | exact_catalog，核对=no | override_use_work_gid，核对=no | 2 Pieces, op. 1 | Scherzo à la russe, op. 1 no. 1 |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Klaviersuite aus “Nussknacker” |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Intermezzo from "Nutcracker Suite" | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Klaviersuite aus “Nussknacker” |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | March from "Nutcracker Suite | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Klaviersuite aus “Nussknacker” |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Nutcracker Suite | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Klaviersuite aus “Nussknacker” |
| Richard Wagner | Franz Liszt | IsoldasLiebestod | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Isoldens Liebestod, S. 447 |
| Robert Schumann | Franz Liszt | Widmung | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | override_use_work_gid，核对=no | Myrthen, op. 25: Nr. 1. Widmung | Widmung (Liebeslied), S. 566 |
| Sergei Rachmaninoff |  | Etudes-Tableaux | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Sergei Rachmaninoff |  | Humoresque Op. 10, No. 5 | 1 | exact_catalog_dedup，核对=yes（matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | Morceaux de salon, op. 10: No. 5. Humoresque in G major | Morceaux de salon, op. 10: No. 5. Humoresque in G major |
| Sergei Rachmaninoff |  | Lilac | 1 | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） | override_use_work_gid，核对=no | 12 Romances, op. 21: no. 5 Lilacs | 12 Romances, op. 21: no. 5 Lilacs |
| Sergei Rachmaninoff |  | Moments Musicaux | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | 6 moments musicaux, op. 16 |
| Sergei Rachmaninoff |  | Polka de "W.R." | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Polka de W.R., TN ii/18 |
| Sergei Rachmaninoff |  | Polka de W. R. | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Polka de W.R., TN ii/18 |
| Sergei Rachmaninoff |  | Polka de W.R. | 1 | none，核对=yes（fuzzy_gap_too_small） | override_use_work_gid，核对=no |  | Polka de W.R., TN ii/18 |
| Sergei Rachmaninoff |  | Sonata No. 2 in B-flat Minor | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Piano Sonata no. 2 in B-flat minor, op. 36 |
| Sergei Rachmaninoff |  | Sonata No. 2 in B-flat Minor, Op. 36 | 1 | exact_catalog_dedup，核对=no | override_use_work_gid，核对=no | Piano Sonata no. 2 in B-flat minor, op. 36 | Piano Sonata no. 2 in B-flat minor, op. 36 |
| Nikolai Rimsky-Korsakov | György Cziffra | Flight of B.B. | 1 | none，核对=yes（fuzzy_below_threshold） | override_use_work_gid，核对=no |  | Flight of the Bumblebee |
| Sergei Rachmaninoff | Vyacheslav Gryaznov | Italian Polka | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | override_use_work_gid，核对=no | Polka italienne in E-flat major, TN ii/21 | Polka italienne in E-flat major, TN ii/21 |
| Wolfgang Amadeus Mozart |  | Fantasy in C Min | 1 | none，核对=yes（key_genre_multiple） | override_use_work_gid，核对=no |  | Fantasia no. 4 in C minor, K. 475 |
| Wolfgang Amadeus Mozart |  | Nine variations on a minuet by Duport, K537 | 1 | exact_catalog_dedup，核对=no | override_use_work_gid，核对=no | Concerto for Piano no. 26 in D major, K. 537 “Coronation” | 9 Variations for Piano in D major on a Menuet by Duport, K. 573 |
| Wolfgang Amadeus Mozart |  | Sonata in F | 1 | none，核对=yes（fuzzy_gap_too_small） | override_reject，核对=no |  |  |
| Wolfgang Amadeus Mozart |  | Sonata in F Major, K533/K494 | 1 | exact_catalog_dedup，核对=yes（granularity_title_whole_matched_movement） | override_use_work_gid，核对=no | Sonata for Piano no. 15 in F major, K. 533: I. Allegro | Sonata for Piano no. 15 in F major, K. 533 |

- 第五轮自动接受、这一轮不再自动接受的：1 个（Intermezzos Op. 119）。
- 第五轮自动接受、这一轮所配作品变了的：15 个（Sonata in A D962；Sonata in A Minor, D. 846；Sonata in A Minor, D. 847；Sonata in A Minor, D. 848；Sonata in B-flat Major D. 962；Sonata in B-flat Major D. 963；Sonata in B-flat Major, D. 962；Sonata in B-flat Major, D. 963；Sonata in C Major, D841；Sonata in C Major, D842；Sonata in C Major, D843；Sonata in G Major, D. 896；Russian Scherzo Op. 1；Sonata No. 2 in B-flat Minor, Op. 36；Nine variations on a minuet by Duport, K537）。

### review_reason 的分布

一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数。

| review_reason | 含义 | 组合数 | 行数 |
|---|---|---|---|
| source_label_conflict | 标题自相矛盾：作品号和调性对不上（没有配，两种候选都列出），或作品号配到的作品和标题的体裁对不上（已配上，2026-11-15 起），由你判断 | 1 | 1 |

人工核对的文件：out/stage2_work/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 0 个，reject 0 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。

## 1. 这次修改的逐项结果

### 1.1 体裁检查（C，规则已启用）

规则：只检查 match_method 是 exact_catalog 或 exact_catalog_dedup 的组合。标题里读到体裁词时，所配作品的名字或它上级作品的名字里至少要有一个相同的体裁；不一致的不自动接受，review_reason = source_label_conflict。列 genre_check：agree、mismatch、no_title_genre；不在检查范围内的组合留空。2026-11-16 起（你的决定）：体裁词按"包含"来比，不要求是独立的词（Konzertetüden 里有 etude，Fantasiestücke 里有 fantasie），并补上 vals（waltz）、konzert（concerto）；规则打开，不设命中数量的上限。这两处只用于体裁检查；key_genre 那一步找候选用的整词词表没有改（有单元测试确认）。

**规则已启用。**这一轮检查范围内命中 1 个；另有 15 个组合的自动结果会命中，但已由 overrides 决定（列在表后）。

| 检查范围内的组合 | 组合数 |
|---|---|
| 标题没有体裁词，不检查（no_title_genre） | 44 |
| 一致（agree） | 547 |
| 不一致（mismatch） | 1 |

不一致的全部组合（1 个）：

| composer_main | MAESTRO 标题 | 行数 | 标题的体裁 | 所配作品 | 上级作品 | 作品名和上级名里的体裁 | match_method | 第五轮自动接受 | 这一轮核对 |
|---|---|---|---|---|---|---|---|---|---|
| Johannes Brahms | Intermezzos Op. 119 | 1 | intermezzo | Klavierstücke, op. 119 | （没有） | （没有） | exact_catalog_dedup | 是 | yes |

自动结果命中、但已由 overrides 决定的组合（15 个）：Franz Liszt《Tarantella, Venezia e Napoli in G Minor, S.159》（1 行）的自动结果是 Venezia e Napoli, S. 159；Franz Schubert《Sonata in A D962》（1 行）的自动结果是 Tantum ergo, D. 962；Franz Schubert《Sonata in A Minor, D. 846》（1 行）的自动结果是 Normans Gesang, D. 846；Franz Schubert《Sonata in A Minor, D. 847》（1 行）的自动结果是 Trinklied aus dem 16 Jahrhundert, D. 847；Franz Schubert《Sonata in A Minor, D. 848》（1 行）的自动结果是 Nachtmusik, D. 848；Franz Schubert《Sonata in B-flat Major D. 962》（1 行）的自动结果是 Tantum ergo, D. 962；Franz Schubert《Sonata in B-flat Major D. 963》（1 行）的自动结果是 Offertorium "Intende voci", D. 963；Franz Schubert《Sonata in B-flat Major, D. 962》（1 行）的自动结果是 Tantum ergo, D. 962；Franz Schubert《Sonata in B-flat Major, D. 963》（1 行）的自动结果是 Offertorium "Intende voci", D. 963；Franz Schubert《Sonata in C Major, D841》（1 行）的自动结果是 2 Deutsche Tänze, D. 841；Franz Schubert《Sonata in C Major, D842》（1 行）的自动结果是 Totengräbers Heimweh, D. 842；Franz Schubert《Sonata in C Major, D843》（1 行）的自动结果是 Lied des gefangenen Jägers, D. 843；Franz Schubert《Sonata in G Major, D. 896》（2 行）的自动结果是 Fröhliches Scheiden, D. 896；Pyotr Ilyich Tchaikovsky《Russian Scherzo Op. 1》（1 行）的自动结果是 2 Pieces, op. 1；Wolfgang Amadeus Mozart《Nine variations on a minuet by Duport, K537》（1 行）的自动结果是 Concerto for Piano no. 26 in D major, K. 537 “Coronation”。

- 自动检查：自动接受的组合里体裁不一致的：**0** 个（规则启用，必须是 0）。

### 1.2 人工决定（D，overrides/work_overrides.csv）

读到 188 条，应用 188 条，没应用 0 条（每条的结果在 out/stage2_work/work_overrides_log.csv，列 n_combos 是这条决定作用到了几个组合）。决定：use_work_gid 165 条，reject 23 条。
2026-11-16 起：匹配 override 时两边都去掉首尾空格（并统一成 NFC）再比，对上几个组合就作用于几个；可选列 is_arrangement 写着 yes 的，结果记 yes。

没应用的：没有。

作用到不止一个组合的（0 条）：没有。

- 自动检查：override 写着 is_arrangement = yes 的组合 10 个，结果不是 yes 的：**0** 个（必须是 0）。

composer_main 和所配作品没有 composer、arranger、instrument arranger 关系的人工决定（3 个，照你的决定仍然写入并应用，单独列出）：

| composer_main | arranger | MAESTRO 标题 | 行数 | 所配作品 | 作品的 composer | 作品上的改编关系 | is_arrangement | note |
|---|---|---|---|---|---|---|---|---|
| Charles Gounod | Franz Liszt | Faust Waltz | 1 | Valse de l’opéra “Faust”, S. 407 | Franz Liszt | （没有） | yes | [sure] |
| Franz Schubert |  | Valse-Caprice No. 6 from Soirees de Vienne | 1 | Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito | Franz Liszt | （没有） | no | [sure] the piece is Liszt's Soirees de Vienne; MAESTRO lists Schubert only |
| Niccolò Paganini | Franz Liszt | Etude No. 6 in A Minor | 1 | Grandes études de Paganini, S. 141: No. 6. Variations in A minor | Franz Liszt | （没有） | yes | [sure] |

2026-11-16 从 work_overrides_proposed_maestro.csv（已移到 archive/stage2_r5/）导入 177 行，写入 177 行，没写入 0 行；组合在 work_map 里找不到的 0 行。

没有 gid、按 lookup_instruction 在 MB 里查找的 31 行（"查找条件"是 Claude 照指示写成的条件；找到多个的按那一行的备用做法或你 2026-11-16 的指定处理）：

| proposed 行号 | canonical_composer | canonical_title | 查找条件 | 找到几个 | 找到的作品（gid、名字、备注） | 备用做法或你的指定 | 写入的 gid | 写入的作品 | is_arrangement |
|---|---|---|---|---|---|---|---|---|---|
| 27 | Joseph Haydn | Sonata in B-flat Major, Hob.XVI:41 | parts 关系里 b8d5ee52-2807-3b40-90a7-651495fd6f9d 的上级作品（先确认这个 gid 的名字是 'Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41: I. Allegro'） | 1 | 1f2aa7c7-f3fb-400b-aac4-b48dee5f7393 \| Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41 \| 备注：（空） | （不需要） | 1f2aa7c7-f3fb-400b-aac4-b48dee5f7393 | Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41 | （空） |
| 28 | Ludwig van Beethoven | Sonata Op. 81 No. 26, 'Les Adieux' | 组合 'Sonata No. 26 in 3-flat Major, Op. 81a (2nd & 3rd Movements)' 现在配到的作品，并确认它是整部作品（没有上级） | 1 | 9406d239-0efc-40e5-be6c-fbb15a3a091f \| Sonata for Piano no. 26 in E‐flat major, op. 81a “Les Adieux” \| 备注：（空） | （不需要） | 9406d239-0efc-40e5-be6c-fbb15a3a091f | Sonata for Piano no. 26 in E‐flat major, op. 81a “Les Adieux” | （空） |
| 35 | Carl Maria von Weber | Sonata No. 1, 2nd, 3rd and 4th movements | Carl Maria von Weber 名下（composer、arranger、instrument arranger 关系）；作品号 op 24；名字含 "sonata"；整部作品（没有上级、名字里没有乐章号） | 1 | b16834c3-00ee-409a-9b25-55748b139cc5 \| Sonata for Piano no. 1 in C major, op. 24 \| 备注：（空） | （不需要） | b16834c3-00ee-409a-9b25-55748b139cc5 | Sonata for Piano no. 1 in C major, op. 24 | （空） |
| 36 | Charles Gounod / Franz Liszt | Faust Waltz | Franz Liszt 名下（composer、arranger、instrument arranger 关系）；作品号 s 407 | 1 | e0626af4-8d5e-3cb1-896b-dce1213b1f06 \| Valse de l’opéra “Faust”, S. 407 \| 备注：（空） | （不需要） | e0626af4-8d5e-3cb1-896b-dce1213b1f06 | Valse de l’opéra “Faust”, S. 407 | （空） |
| 38 | Claude Debussy | "Images", Series I | parts 关系里 eb7155d9-3bba-34da-bbf6-6ff2584e2d4b 的上级作品（先确认这个 gid 的名字是 'Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau'） | 1 | 0b5def1a-3892-4716-a7a2-2ee02b10c55f \| Images, Livre 1, L. 110, CD 105 \| 备注：for piano | （不需要） | 0b5def1a-3892-4716-a7a2-2ee02b10c55f | Images, Livre 1, L. 110, CD 105 | （空） |
| 40 | Claude Debussy | "Ondine" from Book II | Claude Debussy 名下（composer、arranger、instrument arranger 关系）；作品号 l 123；名字含 "ondine" | 1 | 8ad0da5d-eabd-3e55-943d-d83882cb9af0 \| Préludes, Livre II, L. 123: VIII. Ondine. Scherzando \| 备注：（空） | （不需要） | 8ad0da5d-eabd-3e55-943d-d83882cb9af0 | Préludes, Livre II, L. 123: VIII. Ondine. Scherzando | （空） |
| 44 | Claude Debussy | Estampes (Complete) | parts 关系里 bc7d0107-3bc8-3433-b6f1-f9d2ecfeb01c 的上级作品（先确认这个 gid 的名字是 'Estampes, L. 100: III. Jardins sous la pluie. Net et vif'） | 1 | a418831e-509d-4986-837d-2216de83fe92 \| Estampes, L. 100, CD 108 \| 备注：for piano | （不需要） | a418831e-509d-4986-837d-2216de83fe92 | Estampes, L. 100, CD 108 | （空） |
| 53 | Claude Debussy | Images Book II | parts 关系里 f2997b31-b1ec-382b-8b9b-679db8be353d 的上级作品（先确认这个 gid 的名字是 'Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or'） | 1 | 732c6498-cc95-43a7-be0a-f2092396bd88 \| Images, Livre 2, L. 111, CD 120 \| 备注：for piano | （不需要） | 732c6498-cc95-43a7-be0a-f2092396bd88 | Images, Livre 2, L. 111, CD 120 | （空） |
| 54 | Claude Debussy | Images, Book I | parts 关系里 eb7155d9-3bba-34da-bbf6-6ff2584e2d4b 的上级作品（先确认这个 gid 的名字是 'Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau'） | 1 | 0b5def1a-3892-4716-a7a2-2ee02b10c55f \| Images, Livre 1, L. 110, CD 105 \| 备注：for piano | （不需要） | 0b5def1a-3892-4716-a7a2-2ee02b10c55f | Images, Livre 1, L. 110, CD 105 | （空） |
| 55 | Claude Debussy | Images, Book II | parts 关系里 f2997b31-b1ec-382b-8b9b-679db8be353d 的上级作品（先确认这个 gid 的名字是 'Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or'） | 1 | 732c6498-cc95-43a7-be0a-f2092396bd88 \| Images, Livre 2, L. 111, CD 120 \| 备注：for piano | （不需要） | 732c6498-cc95-43a7-be0a-f2092396bd88 | Images, Livre 2, L. 111, CD 120 | （空） |
| 58 | Claude Debussy | Pour le piano (Complete) | Claude Debussy 名下（composer、arranger、instrument arranger 关系）；作品号 l 95；名字含 "pour le piano"；整部作品（没有上级、名字里没有乐章号） | 1 | 3e401575-bb50-4a03-8ae1-33dece70a025 \| Pour le piano, L. 95, CD 95 \| 备注：（空） | （不需要） | 3e401575-bb50-4a03-8ae1-33dece70a025 | Pour le piano, L. 95, CD 95 | （空） |
| 62 | Claude Debussy | PreludesBII/7-12 | parts 关系里 979ca39d-7ec3-34e8-a283-34e224693bdb 的上级作品（先确认这个 gid 的名字是 'Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent'） | 1 | df86a927-ca6a-49a7-baef-3fa0f37d5e0a \| Préludes, Livre II, L. 123 \| 备注：（空） | （不需要） | df86a927-ca6a-49a7-baef-3fa0f37d5e0a | Préludes, Livre II, L. 123 | （空） |
| 63 | Claude Debussy | SuiteBergamasque | parts 关系里 8d331505-4d88-39ae-81c7-bec5da77af96 的上级作品（先确认这个 gid 的名字是 'Suite bergamasque, L. 75, CD 82 : III. Clair de lune'） | 1 | 51c5a474-470e-48d8-a138-df81f568896a \| Suite bergamasque, L. 75, CD 82 \| 备注：for piano | （不需要） | 51c5a474-470e-48d8-a138-df81f568896a | Suite bergamasque, L. 75, CD 82 | （空） |
| 95 | Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | Franz Liszt 名下（composer、arranger、instrument arranger 关系）；作品号 s 427；编号 6；名字含 "soirees de vienne" | 3 | 1994b141-7d0d-411a-aecf-534fba5c2644 \| Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito \| 备注：（空）；696e688f-8dd8-417a-996e-94212ff15114 \| Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito \| 备注：for violin and piano, Oistrakh；8e1cd92a-59fc-47a9-8cf5-e19c15f63734 \| Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito \| 备注：catch-all for arrangements | 找到 3 个；用户 2026-11-16 指定 1994b141-7d0d-411a-aecf-534fba5c2644 | 1994b141-7d0d-411a-aecf-534fba5c2644 | Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito | （空） |
| 98 | Franz Schubert / Franz Liszt | Fruelingsglaube, Die Junge Nonne | parts 关系里 d21e6261-1ceb-3340-a6c5-e2d0db1ef344 的上级作品（先确认这个 gid 的名字是 'Die junge Nonne, S. 558 Nr. 6'） | 1 | 18ce5e81-a29b-4eb5-85b0-4e600eeba535 \| 12 Lieder von Franz Schubert, S. 558 \| 备注：（空） | （不需要） | 18ce5e81-a29b-4eb5-85b0-4e600eeba535 | 12 Lieder von Franz Schubert, S. 558 | （空） |
| 100 | Franz Schubert / Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | Franz Schubert 名下（composer、arranger、instrument arranger 关系）；作品号 d 780；编号 3；没有任何 arranger、instrument arranger 关系 | 3 | 07bd01cc-94de-36bb-a17b-dc8ec81a5862 \| 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato \| 备注：（空）；102a4f32-e3af-46d9-a183-4b05c51f462e \| Moment musical in F minor, D. 780 no. 3 \| 备注：catch-all for arrangements；a3978fe7-b8d4-4fb8-bdb3-0cdbeac5e2bb \| 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato \| 备注：Stokowski orchestration | 找到 3 个；用户 2026-11-16 指定 07bd01cc-94de-36bb-a17b-dc8ec81a5862 | 07bd01cc-94de-36bb-a17b-dc8ec81a5862 | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato | yes |
| 114 | Johann Christian Fischer / Wolfgang Amadeus Mozart | 12 Variations on a Theme from a Menuet by Fischer | Wolfgang Amadeus Mozart 名下（composer、arranger、instrument arranger 关系）；作品号 k 179；整部作品（没有上级、名字里没有乐章号） | 1 | 9644a1db-11be-37e4-84c8-7d4cd87b5bcd \| 12 Variations on J. C. Fischer: Minuet for Piano in C major, K. 189a/179 \| 备注：（空） | （不需要） | 9644a1db-11be-37e4-84c8-7d4cd87b5bcd | 12 Variations on J. C. Fischer: Minuet for Piano in C major, K. 189a/179 | （空） |
| 123 | Johann Sebastian Bach | Prelude from the English Suite No. 6 | Johann Sebastian Bach 名下（composer、arranger、instrument arranger 关系）；作品号 bwv 811；名字含 "prelude" | 2 | 304d28bc-88d3-3ffe-8cdc-7877ca15fe22 \| Englische Suite Nr. 6 d-Moll, BWV 811: I. Prélude \| 备注：（空）；7ad77e18-3d47-4a50-b6c1-33c9e8e97298 \| Englische Suite Nr. 6 d-Moll, BWV 811: I. Prélude \| 备注：catch-all for arrangements | 找到 2 个；用户 2026-11-16 指定 304d28bc-88d3-3ffe-8cdc-7877ca15fe22 | 304d28bc-88d3-3ffe-8cdc-7877ca15fe22 | Englische Suite Nr. 6 d-Moll, BWV 811: I. Prélude | （空） |
| 127 | Johann Sebastian Bach / Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | Johann Sebastian Bach 名下（composer、arranger、instrument arranger 关系）；作品号 bwv 147；备注含 "myra hess" | 1 | 4ed21112-6b38-3277-b4cd-12a371faec95 \| Jesu, Joy of Man’s Desire, from BWV 147 \| 备注：for piano, Myra Hess | （不需要） | 4ed21112-6b38-3277-b4cd-12a371faec95 | Jesu, Joy of Man’s Desire, from BWV 147 | yes |
| 129 | Johannes Brahms | Sonata No. 1 | Johannes Brahms 名下（composer、arranger、instrument arranger 关系）；作品号 op 1；名字含 "sonata"；整部作品（没有上级、名字里没有乐章号） | 1 | 3ceba99b-e62b-4d0a-b4b0-c36e41974a0c \| Sonata for Piano no. 1 in C major, op. 1 \| 备注：（空） | （不需要） | 3ceba99b-e62b-4d0a-b4b0-c36e41974a0c | Sonata for Piano no. 1 in C major, op. 1 | （空） |
| 130 | Joseph Haydn | Andante w/Var. | Joseph Haydn 名下（composer、arranger、instrument arranger 关系）；作品号 hob xvii:6 | 1 | fc9b4aec-12a4-3b82-b99e-854499e6d663 \| Andante con variazioni in F-moll, Hob. XVII:6 "Un piccolo divertimento" \| 备注：（空） | （不需要） | fc9b4aec-12a4-3b82-b99e-854499e6d663 | Andante con variazioni in F-moll, Hob. XVII:6 "Un piccolo divertimento" | （空） |
| 135 | Mily Balakirev | In the Garden, Etude-Idyll | Mily Balakirev 名下（composer、arranger、instrument arranger 关系）；名字含 "idyl"；名字含 "jardin" 或 "garden" | 1 | 3c8d52a7-2b29-4c88-9f5d-1d6a6e6edb1d \| Etude-Idyll in D-flat major, "In the Garden" \| 备注：（空） | （不需要） | 3c8d52a7-2b29-4c88-9f5d-1d6a6e6edb1d | Etude-Idyll in D-flat major, "In the Garden" | （空） |
| 139 | Niccolò Paganini / Franz Liszt | Etude No. 6 in A Minor | Franz Liszt 名下（composer、arranger、instrument arranger 关系）；作品号 s 141；编号 6；名字含 "grandes etudes de paganini" | 1 | 033e587a-6cbb-3c83-a28a-33e43c012a64 \| Grandes études de Paganini, S. 141: No. 6. Variations in A minor \| 备注：（空） | （不需要） | 033e587a-6cbb-3c83-a28a-33e43c012a64 | Grandes études de Paganini, S. 141: No. 6. Variations in A minor | （空） |
| 143 | Percy Grainger | Ramble on the Last Love - Duet | Percy Grainger 名下（composer、arranger、instrument arranger 关系）；名字含 "ramble on" | 1 | 1c973959-6aec-4266-8dc4-9e4e8b0d1448 \| Ramble on the Love-Duet from Strauss's "Der Rosenkavalier" \| 备注：（空） | （不需要） | 1c973959-6aec-4266-8dc4-9e4e8b0d1448 | Ramble on the Love-Duet from Strauss's "Der Rosenkavalier" | （空） |
| 150 | Robert Schumann / Franz Liszt | Widmung | Franz Liszt 名下（composer、arranger、instrument arranger 关系）；作品号 s 566 | 1 | 14197202-1fd5-41d1-b274-140dd4418e2f \| Widmung (Liebeslied), S. 566 \| 备注：for solo piano, Liszt | （不需要） | 14197202-1fd5-41d1-b274-140dd4418e2f | Widmung (Liebeslied), S. 566 | yes |
| 163 | Wolfgang Amadeus Mozart | Sonata in F Major, K533/K494 | parts 关系里 6d4a3e06-4cc3-35a3-abda-ca23bf18b543 的上级作品（先确认这个 gid 的名字是 'Sonata for Piano no. 15 in F major, K. 533: I. Allegro'） | 1 | 11364bbd-1258-4d06-b4f6-3262e4a67000 \| Sonata for Piano no. 15 in F major, K. 533 \| 备注：（空） | （不需要） | 11364bbd-1258-4d06-b4f6-3262e4a67000 | Sonata for Piano no. 15 in F major, K. 533 | （空） |
| 172 | Franz Schubert | Sonata in C Major, D841 | Franz Schubert 名下（composer、arranger、instrument arranger 关系）；作品号 d 840；名字含 "sonata"；整部作品（没有上级、名字里没有乐章号） | 1 | faf31e79-ff5c-4b28-ab2b-0141f5574b9b \| Sonata for Piano no. 15 in C major, D. 840 "Reliquie" \| 备注：（空） | （不需要） | faf31e79-ff5c-4b28-ab2b-0141f5574b9b | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" | （空） |
| 173 | Franz Schubert | Sonata in C Major, D842 | Franz Schubert 名下（composer、arranger、instrument arranger 关系）；作品号 d 840；名字含 "sonata"；整部作品（没有上级、名字里没有乐章号） | 1 | faf31e79-ff5c-4b28-ab2b-0141f5574b9b \| Sonata for Piano no. 15 in C major, D. 840 "Reliquie" \| 备注：（空） | （不需要） | faf31e79-ff5c-4b28-ab2b-0141f5574b9b | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" | （空） |
| 174 | Franz Schubert | Sonata in C Major, D843 | Franz Schubert 名下（composer、arranger、instrument arranger 关系）；作品号 d 840；名字含 "sonata"；整部作品（没有上级、名字里没有乐章号） | 1 | faf31e79-ff5c-4b28-ab2b-0141f5574b9b \| Sonata for Piano no. 15 in C major, D. 840 "Reliquie" \| 备注：（空） | （不需要） | faf31e79-ff5c-4b28-ab2b-0141f5574b9b | Sonata for Piano no. 15 in C major, D. 840 "Reliquie" | （空） |
| 176 | Wolfgang Amadeus Mozart | Nine variations on a minuet by Duport, K537 | Wolfgang Amadeus Mozart 名下（composer、arranger、instrument arranger 关系）；作品号 k 573；整部作品（没有上级、名字里没有乐章号） | 1 | 6445acb3-91f5-420b-8b6e-9ddc3e282a11 \| 9 Variations for Piano in D major on a Menuet by Duport, K. 573 \| 备注：（空） | （不需要） | 6445acb3-91f5-420b-8b6e-9ddc3e282a11 | 9 Variations for Piano in D major on a Menuet by Duport, K. 573 | （空） |
| 178 | Pyotr Ilyich Tchaikovsky | Russian Scherzo Op. 1 | Pyotr Ilyich Tchaikovsky 名下（composer、arranger、instrument arranger 关系）；作品号 op 1；名字含 "scherzo a la russe" | 1 | 71d49fb1-d61f-487c-b509-4e9a0f6a7b04 \| Scherzo à la russe, op. 1 no. 1 \| 备注：for piano | （不需要） | 71d49fb1-d61f-487c-b509-4e9a0f6a7b04 | Scherzo à la russe, op. 1 no. 1 | （空） |

### 1.3 所配作品有没有创作年份（E，只统计）

看所配作品在 MB 的 composer 关系上有没有起止日期的年份（link 表的 begin_date_year 或 end_date_year）。作品自己没有、但上级作品有的另外计数。范围是这一轮配到作品的全部组合（自动接受、人工决定、配到了但还在核对的都算）。只统计，不改结果。

| match_method | 组合数 | 行数 | 作品自己有年份：组合 | 行 | 只有上级作品有：组合 | 行 | 都没有：组合 | 行 |
|---|---|---|---|---|---|---|---|---|
| exact_catalog | 363 | 556 | 281 | 460 | 29 | 38 | 53 | 58 |
| exact_catalog_dedup | 229 | 381 | 189 | 326 | 16 | 20 | 24 | 35 |
| override_use_work_gid | 165 | 207 | 113 | 150 | 14 | 18 | 38 | 39 |
| collection_map | 34 | 43 | 30 | 39 | 3 | 3 | 1 | 1 |
| fuzzy | 33 | 44 | 17 | 26 | 2 | 3 | 14 | 15 |
| key_genre | 9 | 10 | 5 | 6 | 1 | 1 | 3 | 3 |
| 合计 | 833 | 1241 | 635 | 1007 | 65 | 83 | 133 | 151 |

### 1.4 还留在"需要人工核对"里的组合（F）

共 1 个组合（1 行），全部列出。

| composer_main | arranger | MAESTRO 标题 | 行数 | match_method | 配到的作品 | review_reason | 为什么还在 |
|---|---|---|---|---|---|---|---|
| Johannes Brahms |  | Intermezzos Op. 119 | 1 | exact_catalog_dedup | Klavierstücke, op. 119 | source_label_conflict | 标题自相矛盾：作品号和调性对不上（没有配，两种候选都列出），或作品号配到的作品和标题的体裁对不上（已配上，2026-11-15 起），由你判断。这一个是体裁检查拦下的：标题读到 intermezzo，所配作品名和上级名里读到 （没有）（第五轮不在核对，这一轮新进来；work_overrides 里没有这个组合的决定） |

### 1.5 全部列出：自动接受的 collection_map、key_genre、fuzzy

一共 76 个组合：collection_map 34 个，key_genre 9 个，fuzzy 33 个。"规则或依据"一列：collection_map 写 collection_rule，其余写 match_basis（fuzzy_same_catalog_dedup 是同目录号规则，空白表示没有特别依据）。

| composer_main | arranger | MAESTRO 标题 | 行数 | match_method | 配到的作品 | 作品备注 | 上级作品 | 规则或依据 | 第一名 | 第二名 | 第五轮 match_method | 第五轮自动接受 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Debussy |  | Prelude No. 6, Book I, "Des pas sur la neige" | 1 | collection_map | Préludes, Livre I, L. 117, CD 125: VI. Des pas sur la neige. Triste et lent |  | Préludes, Livre I, L. 117, CD 125 | Debussy Preludes |  |  | collection_map | 是 |
| Claude Debussy |  | Prelude No. 7, Book II, La terrasse des audiences du clair de lune | 1 | collection_map | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent |  | Préludes, Livre II, L. 123 | Debussy Preludes |  |  | collection_map | 是 |
| Franz Liszt |  | Hungarian Rhapsody No. 15 in A Minor | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | collection_map | 是 |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | collection_map | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | arr. Horowitz |  | Hungarian Rhapsody |  |  | collection_map | 是 |
| Franz Liszt |  | Hungarian Rhapsody No. 9 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 9 in E-flat major "Carnival in Pest" |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | collection_map | 是 |
| Franz Liszt |  | Hungarian Rhapsody, No. 12 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 12 in C‐sharp minor |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 1 "Prelude" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: I. Preludio in C major |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 1, “Preludio" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: I. Preludio in C major |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 10 in F Minor | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: X. Étude in F minor. Allegro agitato molto |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 10 in F Minor "Appassionata" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: X. Étude in F minor. Allegro agitato molto |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 11 "Harmonies du Soir" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: XI. “Harmonies du soir” in D‐flat major. Andantino |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 12 "Chasse-neige" | 2 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: XII. “Chasse‐neige” in B‐flat minor. Andante con moto |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 2, “Molto vivace" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: II. Étude in A minor. Molto vivace |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 3 "Paysage" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: III. “Paysage” in F major. Poco adagio |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 4 "Mazeppa" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: IV. “Mazeppa” in D minor. Allegro |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 4, "Mazeppa" | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: IV. “Mazeppa” in D minor. Allegro |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 5 "Feux Follets" | 3 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: V. “Feux follets” in B‐flat major. Allegretto |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 8 "Wilde Jagd" | 2 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: VIII. “Wilde Jagd” in C minor. Presto furioso |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Franz Liszt |  | Transcendental Etude No. 9, 'Ricordanza' | 1 | collection_map | Études d’exécution transcendante, S. 139, R. 2b: IX. “Ricordanza” in A‐flat major. Andantino, improvisato |  | Études d’exécution transcendante, S. 139, R. 2b | Transcendental Etude |  |  | collection_map | 是 |
| Frédéric Chopin |  | Ballade No. 2 in F Major | 1 | collection_map | Ballade no. 2 in F major, op. 38 |  | Ballades | Chopin Ballade |  |  | collection_map | 是 |
| Frédéric Chopin |  | Scherzo No. 3 | 1 | collection_map | Scherzo no. 3 in C‐sharp minor, op. 39 |  |  | Chopin Scherzo |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in A-flat Major, WTC I | 1 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 17 in A-flat major, BWV 862 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in B Minor, WTC II | 2 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 24 in B minor, BWV 893 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in B-flat Minor, WTC II | 1 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in C-sharp Major, WTC I | 2 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in C-sharp Minor, WTC I | 1 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 4 in C-sharp minor, BWV 849 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in C-sharp Minor, WTC II | 1 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 4 in C-sharp minor, BWV 873 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in D major, WTC I | 1 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 5 in D major, BWV 850.2/850 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in E-flat Major, WTC I | 1 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 7 in E-flat major, BWV 852 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in F Major, WTC II | 1 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 11 in F major, BWV 880 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in F Minor, WTC I | 1 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 12 in F minor, BWV 857 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in F-sharp Minor, WTC II | 1 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 14 in F-sharp minor, BWV 883 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in G Major, WTC I | 4 | collection_map | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 15 in G major, BWV 860 |  | The Well-Tempered Clavier, Book I | WTC I |  |  | collection_map | 是 |
| Johann Sebastian Bach |  | Prelude and Fugue in G Minor, WTC II | 1 | collection_map | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885 |  | The Well-Tempered Clavier, Book II | WTC II |  |  | collection_map | 是 |
| Antonio Soler |  | Sonata No. 10 in B Minor | 1 | key_genre | Keyboard Sonata no. 10 in B minor |  | Keyboard Sonatas |  |  |  | key_genre | 是 |
| Felix Mendelssohn |  | Etude in A Minor | 1 | key_genre | Study in A minor, op. 104b no. 3 |  | Three Studies, op. 104b |  |  |  | key_genre | 是 |
| Franz Liszt |  | Polonaise in E Major | 1 | key_genre | 2 Polonaises, S. 223: No. 2 in E major |  | 2 Polonaises, S. 223 |  |  |  | key_genre | 是 |
| Franz Liszt |  | Sonata in B Min. | 2 | key_genre | Sonata for Piano in B minor, S. 178 |  |  |  |  |  | key_genre | 是 |
| Johann Sebastian Bach |  | Partita No. 2 in C Minor, I. Sinfonia | 1 | key_genre | Partita no. 2 in C minor, BWV 826: I. Sinfonia |  | Partita no. 2 in C minor, BWV 826 |  |  |  | key_genre | 是 |
| Johann Sebastian Bach | Ferruccio Busoni | Toccata in DMin. | 1 | key_genre | Toccata und Fugue d-Moll, BWV 565, BV B 29 no. 2 | Busoni piano arrangement | Two Toccatas and Fugues, BV B 29 |  |  |  | key_genre | 是 |
| Joseph Haydn |  | Sonata in C Minor, First Movement | 1 | key_genre | Piano Sonata no. 33 in C minor, Hob. XVI:20: I. Moderato |  | Piano Sonata no. 33 in C minor, Hob. XVI:20 |  |  |  | key_genre | 是 |
| Muzio Clementi |  | Sonata in F# Min | 1 | key_genre | Sonata in F-sharp minor, op. 25 no. 5 |  | 6 Piano Sonatas, op. 25 |  |  |  | key_genre | 是 |
| Robert Schumann |  | Sonata F# Minor | 1 | key_genre | Sonate für Klavier Nr. 1 in fis-moll, op. 11 |  |  |  |  |  | key_genre | 是 |
| Claude Debussy |  | Images, Book I, "Reflets dans l'eau" | 1 | fuzzy | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau |  | Images, Livre 1, L. 110, CD 105 |  | 95.5 | 85.5 | fuzzy | 是 |
| Claude Debussy |  | Images, Book II, "Poissons d'or" | 1 | fuzzy | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or |  | Images, Livre 2, L. 111, CD 120 |  | 95.0 | 85.5 | fuzzy | 是 |
| Claude Debussy |  | Jardins sous la pluie from Estampes | 1 | fuzzy | Estampes, L. 100: III. Jardins sous la pluie. Net et vif | for piano | Estampes, L. 100, CD 108 |  | 95.0 | 85.5 | fuzzy | 是 |
| Claude Debussy |  | L'Isle Joyeuse | 1 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 55.4 | fuzzy | 是 |
| Claude Debussy |  | L'isle joyeuse | 4 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 55.4 | fuzzy | 是 |
| César Franck |  | Prelude, Choral et Fugue | 2 | fuzzy | Prélude, choral et fugue FWV 21 |  |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Funerailles | 2 | fuzzy | Harmonies poétiques et religieuses, S. 173: No. 7. Funérailles |  | Harmonies poétiques et religieuses, S. 173 |  | 100.0 | 63.0 | fuzzy | 是 |
| Franz Liszt |  | Mephisto Waltz No. 1 | 4 | fuzzy | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo |  |  | 100.0 | 90.0 | fuzzy | 是 |
| Franz Liszt |  | Mephisto-Waltz No. 1 | 1 | fuzzy | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Rhapsodie Espagnole | 2 | fuzzy | Rhapsodie espagnole, S. 254, R. 90 |  |  |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto Parap. | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 60.0 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto-Paraphrase | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 67.5 | fuzzy | 是 |
| Franz Liszt |  | Sonetto 104 del Petrarca | 2 | fuzzy | Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 104 del Petrarca, S. 161 no. 5 |  | Années de pèlerinage : Deuxième année : Italie, S. 161 |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | 1 | fuzzy | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | Six mélodies favorites de La Belle Meunière, S. 565 | fuzzy_same_catalog_dedup | 97.9 | 85.5 | fuzzy | 是 |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | 1 | fuzzy | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | 12 Lieder von Franz Schubert, S. 558 | fuzzy_same_catalog_dedup | 100.0 | 85.5 | fuzzy | 是 |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | 1 | fuzzy | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | for piano, Rachmaninoff |  |  | 90.0 | 68.6 | fuzzy | 是 |
| Frédéric Chopin |  | Polonaise-Fantasie | 1 | fuzzy | Polonaise‐fantaisie in A‐flat major, op. 61: Allegro maestoso |  |  |  | 97.3 | 85.3 | fuzzy | 是 |
| Isaac Albéniz |  | Asturias | 1 | fuzzy | Suite española no. 1, op. 47: V. Asturias (Leyenda) | for solo piano | Suite española no. 1, op. 47 |  | 100.0 | 90.0 | fuzzy | 是 |
| Isaac Albéniz |  | Navarra | 1 | fuzzy | Navarra, B. 49 | Séverac completion |  |  | 90.0 | 60.0 | fuzzy | 是 |
| Isaac Albéniz | Leopold Godowsky | Tango | 1 | fuzzy | España, seis hojas de álbum, op. 165: II. Tango | for piano, Godowsky version |  |  | 90.0 | 54.5 | fuzzy | 是 |
| Johann Pachelbel |  | Chaconne in F Minor | 1 | fuzzy | Chaconne in F minor, P. 43, T. 206 |  |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Johann Sebastian Bach | Egon Petri | "Sheep May Safely Graze" | 1 | fuzzy | Sheep May Safely Graze | arr. for piano, Egon Petri |  |  | 100.0 | 34.2 | fuzzy | 是 |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | 1 | fuzzy | Sheep May Safely Graze | arr. for piano, Egon Petri |  |  | 90.0 | 45.0 | fuzzy | 是 |
| Johannes Brahms |  | Variations on a theme by Paganini (Books I & II) | 1 | fuzzy | Variations on a Theme by Paganini, op. 35 | Brahms, solo piano |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Leoš Janáček |  | In the Mists | 1 | fuzzy | V mlhách |  |  |  | 100.0 | 85.5 | fuzzy | 是 |
| Mikhail Glinka | Mily Balakirev | Lark | 2 | fuzzy | The Lark | Balakirev's transcription for piano solo |  |  | 90.0 | 57.0 | fuzzy | 是 |
| Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | The Flight of the Bunble-Bee | 1 | fuzzy | Flight of the Bumblebee, TN iii/9 | for piano solo, Rachmaninov |  |  | 91.0 | 0.0 | fuzzy | 是 |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | 1 | fuzzy | Klaviersuite aus “Nussknacker” | for piano, Pletnev |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Nutcracker | 1 | fuzzy | Klaviersuite aus “Nussknacker” | for piano, Pletnev |  |  | 100.0 | 85.5 | fuzzy | 是 |
| Pyotr Ilyich Tchaikovsky |  | Dumka | 1 | fuzzy | Dumka, op. 59 "Russian rustic scene" | for piano |  |  | 90.0 | 72.0 | fuzzy | 是 |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby | 1 | fuzzy | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  |  |  | 100.0 | 36.0 | fuzzy | 是 |
| Richard Wagner | Franz Liszt | Isolde's Liebestod | 1 | fuzzy | Isoldens Liebestod, S. 447 | for piano; Liszt |  |  | 94.4 | 0.0 | fuzzy | 是 |
| Robert Schumann |  | Kreisleriana | 1 | fuzzy | Kreisleriana, op. 16 |  |  |  | 100.0 | 60.0 | fuzzy | 是 |

### 1.6 合集对照表的现状

| 规则 | 换成 | 用上的组合 | 配上（collection_map） | 其中自动接受 |
|---|---|---|---|---|
| WTC I | Bach 的 BWV 846 到 869 里调性相同的那首 | 7 | 7 | 7 |
| WTC II | Bach 的 BWV 870 到 893 里调性相同的那首 | 6 | 6 | 6 |
| Transcendental Etude | S. 139 的第 N 首 | 13 | 13 | 13 |
| Hungarian Rhapsody | S. 244 的第 N 首；"No. N bis" 之类的另一版本不算 | 6 | 4 | 4 |
| Chopin Ballade | Op. 23、38、47、52 | 1 | 1 | 1 |
| Chopin Scherzo | Op. 20、31、39、54 | 1 | 1 | 1 |
| Debussy Preludes | L. 117 或 L. 123 的第 N 首 | 2 | 2 | 2 |

### 1.7 全部改编行的现状

| composer_main | arranger | 标题 | 配到的作品 | 备注 | 改编者在关系里 | match_method | 核对 | 原因 |
|---|---|---|---|---|---|---|---|---|
| Charles Gounod | Franz Liszt | Faust Waltz | Valse de l’opéra “Faust”, S. 407 |  | no | override_use_work_gid | no |  |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo | Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | arr. Rachmaninov for solo piano | yes | override_use_work_gid | no |  |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | arr. Rachmaninov for solo piano | yes | override_use_work_gid | no |  |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from Mendelssohn's "Midsummer Night's Dream" | Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61) | arr. Rachmaninov for solo piano | yes | override_use_work_gid | no |  |
| Camille Saint-Saëns | Franz Liszt | Danse Macabre S555/R240 | Danse macabre, S. 555, R. 240 | for piano, Liszt | yes | exact_catalog | no |  |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |  | no | override_use_work_gid | no |  |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | arr. Horowitz | yes | collection_map | no |  |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | yes | fuzzy | no |  |
| Franz Schubert | Franz Liszt | Die Forelle | Die Forelle, S. 564 | for piano, Liszt - second version | yes | override_use_work_gid | no |  |
| Franz Schubert | Franz Liszt | Fruelingsglaube, Die Junge Nonne | 12 Lieder von Franz Schubert, S. 558 |  | yes | override_use_work_gid | no |  |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | yes | fuzzy | no |  |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig |  |  |  | override_reject | no |  |
| Franz Schubert | Franz Liszt | Staendchen from Schwannengesang, R245/7 | Schwanengesang, S. 560: No. 7. Ständchen | for solo piano, Liszt | yes | override_use_work_gid | no |  |
| Franz Schubert | Franz Liszt | Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | Ständchen von Shakespeare, S. 558 Nr. 9 | for piano solo, Liszt | yes | exact_catalog_dedup | no |  |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 in F minor. Allegro moderato |  | no | override_use_work_gid | no |  |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | for piano, Rachmaninoff | yes | fuzzy | no |  |
| Georges Bizet | Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet |  |  |  | override_reject | no |  |
| Isaac Albéniz | Leopold Godowsky | Tango | España, seis hojas de álbum, op. 165: II. Tango | for piano, Godowsky version | yes | fuzzy | no |  |
| Johann Sebastian Bach | Egon Petri | "Sheep May Safely Graze" | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |  |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645 | Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne BWV1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | override_use_work_gid | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor, BWV 1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Toccata in DMin. | Toccata und Fugue d-Moll, BWV 565, BV B 29 no. 2 | Busoni piano arrangement | yes | key_genre | no |  |
| Johann Sebastian Bach | Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | Preludes and Fugues by J. S. Bach, S. 462: No. 1 in A minor, BWV 543 | for piano, Liszt | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | Jesu, Joy of Man’s Desire, from BWV 147 | for piano, Myra Hess | unknown | override_use_work_gid | no |  |
| Mikhail Glinka | Mily Balakirev | Lark | The Lark | Balakirev's transcription for piano solo | yes | fuzzy | no |  |
| Niccolò Paganini | Franz Liszt | Etude No. 6 in A Minor | Grandes études de Paganini, S. 141: No. 6. Variations in A minor |  | no | override_use_work_gid | no |  |
| Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | The Flight of the Bunble-Bee | Flight of the Bumblebee, TN iii/9 | for piano solo, Rachmaninov | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | override_use_work_gid | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Intermezzo from "Nutcracker Suite" | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | override_use_work_gid | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | March from "Nutcracker Suite | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | override_use_work_gid | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Nutcracker Suite | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | override_use_work_gid | no |  |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby Op. 16, No. 1 | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | exact_catalog | no |  |
| Richard Wagner | Franz Liszt | IsoldasLiebestod | Isoldens Liebestod, S. 447 | for piano; Liszt | yes | override_use_work_gid | no |  |
| Richard Wagner | Franz Liszt | Isolde's Liebestod | Isoldens Liebestod, S. 447 | for piano; Liszt | yes | fuzzy | no |  |
| Robert Schumann | Franz Liszt | Widmung | Widmung (Liebeslied), S. 566 | for solo piano, Liszt | yes | override_use_work_gid | no |  |
| Nikolai Rimsky-Korsakov | György Cziffra | Flight of B.B. | Flight of the Bumblebee | arr. Cziffra for solo piano | yes | override_use_work_gid | no |  |
| Sergei Rachmaninoff | Vyacheslav Gryaznov | Italian Polka | Polka italienne in E-flat major, TN ii/21 | for piano 4 hand | no | override_use_work_gid | no |  |

- 自动检查：自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 自动检查：original_work_of_arrangement 的作品上挂着别人改编关系的：**0** 个（必须是 0）。

### 1.8 标题自相矛盾（source_label_conflict）的现状

两种情况：作品号和调性对不上（没有配，按作品号和按调性找到的候选都列出）；作品号配到的作品和标题的体裁对不上（见 1.1，已配上，等你确认）。

| composer_main | MAESTRO 标题 | 行数 | 类型 | 已配上的作品 | 按作品号找到的 | 按调性找到的 | 我的建议 |
|---|---|---|---|---|---|---|---|
| Johannes Brahms | Intermezzos Op. 119 | 1 | 体裁对不上 | Klavierstücke, op. 119 | （没有） | （没有） | （留空） |

### 1.9 前几轮规则的现状（只计数）

| 项目 | 组合数 |
|---|---|
| 编号检查：配到作品、标题没有编号 | 457 |
| 编号检查：一致 | 368 |
| 编号检查：作品名里没有编号（不算矛盾） | 7 |
| 编号检查：不一致（number_mismatch） | 1 |
| 标题里有 No / Nos / Nr / # 加数字，但解析函数没读出编号 | 0 |
| 去重：候选不是同一首、选了其中一首（dedup_among_different_pieces） | 0 |
| 去重：候选不是同一首、选的是整套合集而保留 | 24 |
| 别人的改编版排到后面：结果因此改变 | 24 |
| 非改编行最后仍配到别人的改编版（matched_work_has_other_arranger） | 0 |

## 2. 单元测试和运行前检查

- 解析函数单元测试：108/108 通过（stage2_title_parser.py，测试不过脚本会停）。
- 合集规则自检：15/15 通过（stage2_work_alignment.py 的 collection_rule_tests，不过脚本会停）。
- link_type 按（名字, 两端类型）查到并断言唯一：{'composer': 168, 'arranger': 293, 'instrument arranger': 282, 'orchestrator': 164, 'parts': 281}。
- 候选池：50 个人（作曲家和改编者），载入 56,966 个作品（含上级作品）。
- work_overrides：读到 188 条，应用 188 条。

## 3. 匹配方式的分布

| match_method | 组合数 | 行数 | 其中自动接受的组合 |
|---|---|---|---|
| exact_catalog | 363 | 556 | 363 |
| exact_catalog_dedup | 229 | 381 | 228 |
| override_use_work_gid | 165 | 207 | 0 |
| collection_map | 34 | 43 | 34 |
| fuzzy | 33 | 44 | 33 |
| override_reject | 23 | 35 | 0 |
| key_genre | 9 | 10 | 9 |

- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。
- exact_catalog_dedup：作品号一致的候选有多个，按"目录号归属、粒度、comment、是否挂在 parts 结构里、录音数"选出一个。
- collection_map：用 1.6 的对照表把合集名换成作品号后配上。
- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。
- fuzzy：模糊兜底，第一名 >= 90 且比第二名高出 >= 8。
- original_work_of_arrangement：改编行配到的作品上没有改编者，算作原作，全部进人工核对；挂着别人改编关系的作品不能当原作。
- none：没有配到。

按行的类型：

| 行的类型 | 组合数 | 配到作品 | 自动接受 |
|---|---|---|---|
| single | 807 | 787 | 643 |
| arrangement | 43 | 41 | 21 |
| new_work_on_others_theme | 6 | 5 | 3 |

粒度和改编标记（配到作品的组合）：

| 项目 | 组合数 |
|---|---|
| granularity = part | 425 |
| granularity = whole | 399 |
| granularity = partial_movements | 9 |
| is_arrangement = yes | 50 |
| 　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A） | 5 |

## 4. 模糊兜底的分数

走到模糊兜底这一步的组合有 161 个。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。
"第二名"指另一个不同的作品：和第一名同名的重复条目、它的上级或下级、带外人目录号而被排到后面的候选，都不算第二名。

| 第一名分数 | 组合数 |
|---|---|
| 100 | 24 |
| 95-99.9 | 16 |
| 90-94.9 | 53 |
| 85-89.9 | 12 |
| 85.5（恰好） | 46 |
| 80-84.9 | 2 |
| 70-79.9 | 2 |
| <70 | 6 |

刚好过线的 10 个（按分数从低到高）。最后两列是最终结果：过了分数线的改编行如果配到的是原作，仍然进人工核对。

| composer_main | arranger | MAESTRO 标题 | 配到的 MB 作品 | 第一名 | 第二名 | 最终 match_method | 需要核对 |
|---|---|---|---|---|---|---|---|
| Pyotr Ilyich Tchaikovsky |  | Dumka | Dumka, op. 59 "Russian rustic scene" | 90.0 | 72.0 | fuzzy | no |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | 90.0 | 68.6 | fuzzy | no |
| Franz Liszt |  | Rigoletto-Paraphrase | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 67.5 | fuzzy | no |
| Robert Schumann | Franz Liszt | Widmung | Widmung (Liebeslied), S. 566 | 90.0 | 65.5 | override_use_work_gid | no |
| Franz Liszt |  | Rigoletto Parap. | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 60.0 | fuzzy | no |
| Isaac Albéniz |  | Navarra | Navarra, B. 49 | 90.0 | 60.0 | fuzzy | no |
| Mikhail Glinka | Mily Balakirev | Lark | The Lark | 90.0 | 57.0 | fuzzy | no |
| Isaac Albéniz | Leopold Godowsky | Tango | España, seis hojas de álbum, op. 165: II. Tango | 90.0 | 54.5 | fuzzy | no |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | 90.0 | 45.0 | fuzzy | no |
| Sergei Rachmaninoff |  | Lilac | 12 Romances, op. 21: no. 5 Lilacs | 90.9 | 60.0 | override_use_work_gid | no |

没过线里分数最高的 10 个：

| composer_main | MAESTRO 标题 | 第一名候选 | 第一名 | 第二名 | 原因 |
|---|---|---|---|---|---|
| Modest Mussorgsky | Pictures at an Exhibition | Tableaux d’une exposition | 100.0 | 100.0 |  |
| Pyotr Ilyich Tchaikovsky | Meditation | Souvenir d’un lieu cher for Violin and Piano, op. 42: I. Méditation | 100.0 | 95.0 |  |
| Sergei Rachmaninoff | Etudes-Tableaux | Études-tableaux, op. 39 | 100.0 | 100.0 |  |
| Franz Liszt | Mephisto Waltz | Mephisto Waltz no. 2, S. 515 | 96.6 | 95.0 |  |
| Franz Liszt | Hungarian Rhapsody | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 95.0 | 95.0 |  |
| George Frideric Handel | Chaconne in G | Suite de pièce in G major, Vol. 2 no. 9, HWV 442: II. Chaconne | 95.0 | 95.0 |  |
| Johann Sebastian Bach | Prelude & Fugue | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 | 95.0 |  |
| Robert Schumann | Symphonic Etudes | Symphonic Etudes for Piano, op. 13: I. Theme - Andante | 95.0 | 90.0 |  |
| Sergei Rachmaninoff | Moments Musicaux | 6 moments musicaux, op. 16 | 95.0 | 90.0 |  |
| Claude Debussy | Preludes, Book II, VII - La terasse des audiences du clair de lune | Préludes, Book 2: VII. La terrasse des audiences du clair de lune | 94.5 | 93.7 |  |

## 5. 自动检查

- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**0** 个（必须是 0）。
- 自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 标成 original_work_of_arrangement 的作品上挂着别人改编关系的：**0** 个（必须是 0）。
- 自动接受的组合里，标题编号和作品名编号不一致的：**0** 个（必须是 0）。
- 自动接受的非改编行里，所配作品挂着别人改编关系的：**0** 个（必须是 0）。
- 自动接受的 exact_catalog / exact_catalog_dedup 组合里，体裁不一致的：**0** 个（必须是 0）。
- 每个组合只有一行结果，共 856 行；配到的作品数是 0 或 1 个。
- 连回 MAESTRO：maestro_aligned.csv 有 1,276 行，原表 1,276 行；year 列已改名为 performance_year。
- 配到的作品里有上级的 427 个，上级都取自 parts 关系的 entity0。

## 6. orchestrator 没进候选池的影响（只统计）

这些人里有 orchestrator 关系、且不在候选池里的作品：36 个，涉及 8 个人。没有配到作品的 23 个组合里，作曲家名下有这种作品的有 7 个。这只是上限。

## 7. 验收抽样

- 已经人工验收的是第四次运行的样本：validation/maestro_work_acceptance_run4.csv（你亲手填写，脚本只读，永远不覆盖）。准确率报告在 out/stage2_work/acceptance_report_maestro.md（由 stage2_acceptance_report.py 生成，用的是第四次运行的结果）。
- 这一轮按同样的方法（随机种子 2026111404，按 match_method 分层，模糊匹配至少 15 个或全部）从 667 个自动接受的组合里新抽了 100 个，写在 out/stage2_work/work_acceptance_sample_maestro.csv。**这一份不需要填。**

| match_method | 自动接受的组合 | 抽中 |
|---|---|---|
| collection_map | 34 | 5 |
| exact_catalog | 363 | 45 |
| exact_catalog_dedup | 228 | 34 |
| fuzzy | 33 | 15 |
| key_genre | 9 | 1 |

## 8. 没有配到作品的组合（按行数降序，前 40）

| composer_main | arranger | MAESTRO 标题 | 行数 | 原因 | 最接近的候选 | 分数 |
|---|---|---|---|---|---|---|
| Franz Schubert |  | Sonata in A Min. | 8 |  | Sonata for Violin and Piano in A minor, op. 137 no. 2, D. 385 |  |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 |  | Gretchen am Spinnrade, S. 558 Nr. 8 | 90.0 |
| Claude Debussy |  | Preludes No. 2, 6, 12 | 2 |  | Images, Livre 1, L. 110, CD 105 : No. 2. Hommage à Rameau | 85.5 |
| Johann Sebastian Bach |  | Prelude & Fugue | 2 |  | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 |
| Alexander Scriabin |  | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 |  | 3 Pieces, op. 2: No. 1. Étude in C‐sharp minor | 85.5 |
| Alexander Scriabin |  | Etude Op. 8, No. 13 | 1 |  | 12 études, op. 8 | 90.0 |
| Claude Debussy |  | Barcarolle, Op. 60 | 1 |  | Le Balcon | 63.2 |
| Claude Debussy |  | Four Preludes | 1 |  | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé | 85.5 |
| Claude Debussy |  | Image (Book II) | 1 |  | Préludes, Livre I, L. 117, CD 125: VIII. La fille aux cheveux de lin. Très calme et doucement expressif | 85.5 |
| Domenico Scarlatti |  | Sonata in C Major, K. 179 | 1 |  | Sonata in G minor, K 179, L 177: Allegro |  |
| Domenico Scarlatti |  | Sonata in D Major, K. 576 | 1 |  | Dir vorrei, ah m’arrossisco: II. Qual’or da te lontano mi vedo o vaga ninfa | 52.9 |
| Domenico Scarlatti |  | Two Sonatas | 1 |  | Sonata in C minor, K 58, L 158: - | 77.7 |
| Franz Liszt |  | Hungarian Rhapsody | 1 |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 95.0 |
| Frédéric Chopin |  | Preludes, Book II, L 123, VI. Général Lavine - eccentric | 1 |  | Prélude no. 4 in E minor, op. 28: Largo | 90.0 |
| Frédéric Chopin |  | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | 1 |  | Sonata for Piano no. 2 in B‐flat minor, op. 35 “Funeral March” |  |
| Georges Bizet | Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet | 1 |  | Carmen Suite no. 2: VI. Danse bohème | 85.5 |
| Jean-Philippe Rameau |  | RameauSelections | 1 |  | Naïs | 60.0 |
| Johann Sebastian Bach |  | Prelude and Fugue in A Minor, WTC II, BWV 847 | 1 |  | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847.2/847 |  |
| Franz Liszt |  | Var. on BACH | 1 |  | Deux légendes, S. 175: St. François de Paule: marchant sur les flots | 85.5 |
| Nikolai Medtner |  | Two Fairy Tales | 1 |  | 6 Fairy Tales, op. 51 | 87.1 |
| Orlando Gibbons |  | Pavan | 1 |  | Pavan (for keyboard), MB 16 | 90.0 |
| Sergei Rachmaninoff |  | Etudes-Tableaux | 1 |  | Études-tableaux, op. 39 | 100.0 |
| Wolfgang Amadeus Mozart |  | Sonata in F | 1 |  | Sonata for Piano no. 12 in F major, K. 300k/332: II. Adagio | 90.0 |

## 9. 输出文件

- out/stage2_work/work_map_maestro.csv：每个组合一行，主结果。
- out/stage2_work/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。
- out/stage2_work/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。
- out/stage2_work/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。
- out/stage2_work/work_acceptance_sample_maestro.csv：验收抽样。
- out/stage2_work/work_overrides_log.csv：作品层 overrides 的处理结果。
- out/stage2_work/acceptance_report_maestro.md：第四次运行的验收报告，由 stage2_acceptance_report.py 生成（本脚本不写这个文件）。
- out/stage2_work/override_import_maestro.csv：2026-11-16 导入你的核对决定时的逐行记录（Claude 的导入步骤写的，本脚本只读）。
- 第五轮的结果备份在 archive/stage2_r5/（还有你的 work_overrides_proposed_maestro.csv），第四轮在 archive/stage2_r4/，第三轮在 archive/stage2_r3/，第二轮在 archive/stage2_r2/，第一轮在 archive/stage2_r1/。

