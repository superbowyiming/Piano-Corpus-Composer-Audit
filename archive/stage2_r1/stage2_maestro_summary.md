# 阶段 2（MAESTRO 作品层对齐）第一次运行的摘要

生成时间：2026-11-13 00:41。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。这是第一次运行，阈值是初始值，结果还没有经过人工验收。

## 0. 先看这几个数

MAESTRO 共 856 个（canonical_composer, canonical_title）组合，1,276 行。

| 类别 | 组合数 | 行数 |
|---|---|---|
| 自动接受（配到作品，不需要人工核对） | 648/856 (75.7%) | 1,003/1,276 (78.6%) |
| needs_review（需要人工核对） | 208/856 (24.3%) | 273/1,276 (21.4%) |
| 　其中：已经配到一个作品，等你确认 | 12 | 14 |
| 　其中：没有配到作品 | 196 | 259 |
| 由 work_overrides 决定 | 0 | 0 |

review_reason 的分布（一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数）：

| review_reason | 含义 | 组合数 | 行数 |
|---|---|---|---|
| fuzzy_below_threshold | 模糊匹配第一名低于 90 | 89 | 115 |
| fuzzy_gap_too_small | 模糊匹配第一名够高，但比第二名只高不到 8 | 74 | 95 |
| key_genre_multiple | 没有作品号，体裁和调性一致的候选不止一个 | 29 | 44 |
| matched_work_comment_suggests_arrangement | 这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认） | 6 | 8 |
| original_work_of_arrangement | 改编行没找到改编版作品，退回了原作（已配上，待你确认） | 5 | 5 |
| exact_multiple_tied | 作品号一致的候选有多个，按规则仍然并列，没有硬选 | 4 | 5 |
| granularity_title_whole_matched_movement | 标题像整首，却配到了某个乐章（已配上，待确认） | 1 | 1 |

人工核对的文件：out/work_review_queue_maestro.csv（每个候选一行，同一组合排在一起）。决定请写进 overrides/work_overrides.csv，不要填在队列文件里。

## 1. 单元测试和运行前检查

- 解析函数单元测试：59/59 通过（stage2_title_parser.py，测试不过脚本会停）。
- link_type 按（名字, 两端类型）查到并断言唯一：{'composer': 168, 'arranger': 293, 'instrument arranger': 282, 'orchestrator': 164, 'parts': 281}。
- 候选池：50 个人（作曲家和改编者），载入 56,966 个作品（含上级作品）。
- work_overrides：读到 0 条，应用 0 条。

## 2. 匹配方式的分布

| match_method | 组合数 | 行数 | 其中自动接受的组合 |
|---|---|---|---|
| exact_catalog | 359 | 532 | 359 |
| exact_catalog_dedup | 257 | 432 | 253 |
| none | 196 | 259 | 0 |
| fuzzy | 28 | 36 | 25 |
| key_genre | 11 | 12 | 11 |
| original_work_of_arrangement | 5 | 5 | 0 |

- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。
- exact_catalog_dedup：作品号一致的候选有多个，按"粒度、comment 是否为空、是否挂在 parts 结构里、录音数"选出一个。
- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。
- fuzzy：模糊兜底，第一名 >= 90 且比第二名高出 >= 8。
- original_work_of_arrangement：改编行退回原作，全部进人工核对。
- none：没有配到。

按行的类型：

| 行的类型 | 组合数 | 配到作品 | 自动接受 |
|---|---|---|---|
| single | 807 | 634 | 627 |
| arrangement | 43 | 23 | 18 |
| new_work_on_others_theme | 6 | 3 | 3 |

粒度和改编标记（配到作品的组合）：

| 项目 | 组合数 |
|---|---|
| granularity = part | 336 |
| granularity = whole | 323 |
| granularity = partial_movements | 1 |
| is_arrangement = yes | 24 |
| 　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A） | 1 |

## 3. 模糊兜底的分数

走到模糊兜底这一步的组合有 194 个（前两步没有结论的）。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。

要提醒的一点：WRatio 内部包含"子集也给高分"的成分（和已淘汰的 token_set_ratio 类似，只是打了折扣），所以高分不一定可靠。现在靠三样东西防它：只在这个作曲家的作品里找；要求比第二名高出一截；作品号、编号、调性有矛盾的候选先排除。请重点看下面阈值附近的例子。

"第二名"指的是另一个不同的作品：和第一名同名的重复条目、它的上级或下级不算第二名。

| 第一名分数 | 组合数 |
|---|---|
| 100 | 26 |
| 95-99.9 | 16 |
| 90-94.9 | 63 |
| 85-89.9 | 79 |
| 80-84.9 | 2 |
| 70-79.9 | 2 |
| <70 | 6 |

刚好过线的 10 个（按分数从低到高）：

| composer_main | MAESTRO 标题 | 配到的 MB 作品 | 第一名 | 第二名 |
|---|---|---|---|---|
| Pyotr Ilyich Tchaikovsky | Dumka | Dumka, op. 59 "Russian rustic scene" | 90.0 | 72.0 |
| Fritz Kreisler | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | 90.0 | 68.6 |
| Franz Liszt | Rigoletto-Paraphrase | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 67.5 |
| Robert Schumann | Widmung | Myrthen, op. 25: Nr. 1. Widmung | 90.0 | 65.5 |
| Franz Liszt | Rigoletto Parap. | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 60.0 |
| Isaac Albéniz | Navarra | Navarra, B. 49 | 90.0 | 60.0 |
| Mikhail Glinka | Lark | The Lark | 90.0 | 57.0 |
| Isaac Albéniz | Tango | España, seis hojas de álbum, op. 165: II. Tango | 90.0 | 54.5 |
| Johann Sebastian Bach | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | 90.0 | 45.0 |
| Sergei Rachmaninoff | Lilac | 12 Romances, op. 21: no. 5 Lilacs | 90.9 | 60.0 |

没过线里分数最高的 10 个：

| composer_main | MAESTRO 标题 | 第一名候选 | 第一名 | 第二名 | 原因 |
|---|---|---|---|---|---|
| Claude Debussy | L'Isle Joyeuse | L’Isle joyeuse, L. 106, CD 109 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Claude Debussy | L'isle joyeuse | L’Isle joyeuse, L. 106, CD 109 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Franz Liszt | Au bord d'une source | Au bord d'une source, S. 160 no. 4 | 100.0 | 95.0 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto Waltz | Mephisto Waltz, BV B 61 | 100.0 | 96.6 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto Waltz No. 1 | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 100.0 | 95.0 | fuzzy_gap_too_small |
| Franz Liszt | Rhapsodie Espagnole | Rhapsodie espagnole, S. 254, R. 90 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Franz Schubert | "Gretchen am Spinnrade" | Gretchen am Spinnrade, D. 118 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Franz Schubert | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | 100.0 | 95.0 | fuzzy_gap_too_small |
| Mily Balakirev | Islamey | Oriental Fantasy, op. 18 “Islamey” | 100.0 | 100.0 | fuzzy_gap_too_small |
| Mily Balakirev | Oriental Fantasy "Islamey" | Oriental Fantasy, op. 18 “Islamey” | 100.0 | 100.0 | fuzzy_gap_too_small |

## 4. 自动检查

- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**0** 个（必须是 0）。
- 一个组合配到的作品数：全部是 0 或 1 个（每个组合只有一行结果，共 856 行）。
- 连回 MAESTRO：maestro_aligned.csv 有 1,276 行，原表 1,276 行；year 列已改名为 performance_year，没有进入任何创作年份字段。
- 上下级方向：上级作品都取自 parts 关系的 entity0（整体）。配到的作品里有上级的 336 个。

## 5. orchestrator 没进候选池的影响（只统计）

这些人里有 orchestrator 关系、且不在候选池里的作品：36 个，涉及 8 个人。没有配到作品的 196 个组合里，作曲家名下有这种作品的有 81 个。这只是上限：不代表这些组合加了 orchestrator 就能配上。

## 6. 验收抽样

已从 648 个自动接受的组合里抽出 100 个（随机种子 20261113，按 match_method 分层，模糊匹配至少 15 个或全部）：

| match_method | 自动接受的组合 | 抽中 |
|---|---|---|
| exact_catalog | 359 | 44 |
| exact_catalog_dedup | 253 | 39 |
| fuzzy | 25 | 15 |
| key_genre | 11 | 2 |

文件：out/work_acceptance_sample_maestro.csv。请在 correct_yes_no 列填 yes 或 no。这个文件每次运行会被覆盖，填之前请另存一份。你填完后，我再计算按组合和按行加权的准确率，以及 Wilson 95% 置信区间。现在还没有任何准确率数字。

## 7. 没有配到作品的组合（按行数降序，前 40）

| composer_main | arranger | MAESTRO 标题 | 行数 | 原因 | 最接近的候选 | 分数 |
|---|---|---|---|---|---|---|
| Franz Schubert |  | Sonata in A Min. | 8 | key_genre_multiple | Sonata for Violin and Piano in A minor, op. 137 no. 2, D. 385 |  |
| Franz Liszt |  | Dante Sonata | 5 | fuzzy_below_threshold | Sonata for Piano in B minor, S. 178 | 85.5 |
| Claude Debussy |  | L'isle joyeuse | 4 | fuzzy_gap_too_small | L’Isle joyeuse, L. 106, CD 109 | 100.0 |
| Franz Liszt |  | Mephisto Waltz No. 1 | 4 | fuzzy_gap_too_small | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 100.0 |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 | fuzzy_gap_too_small | Gretchen am Spinnrade, S. 558 Nr. 8 | 90.0 |
| Johann Sebastian Bach |  | Prelude and Fugue in G Major, WTC I | 4 | key_genre_multiple | Präludium und Fuge G-Dur, BWV 541 |  |
| Modest Mussorgsky |  | Pictures at an Exhibition | 4 | fuzzy_gap_too_small | Tableaux d’une exposition | 100.0 |
| Franz Liszt |  | Transcendental Etude No. 5 "Feux Follets" | 3 | fuzzy_below_threshold | Études d’exécution transcendante, S. 139, R. 2b | 87.8 |
| Franz Schubert |  | Son. in Bb D.961 | 3 | fuzzy_below_threshold | Impromptu in A-flat major | 85.5 |
| Franz Schubert |  | Sonata in A D960 | 3 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Franz Schubert |  | Sonata in A D961 | 3 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Frédéric Chopin |  | Scherzo No. 2 in B-flat Major, Op. 31 | 3 | fuzzy_below_threshold | Funeral March from Piano Sonata no. 2 (Arr. Breiner) | 85.5 |
| Johann Sebastian Bach |  | French Suite No. 5 in G Major | 3 | key_genre_multiple | Suite für Violoncello solo no. 1 G-Dur, BWV 1007: V. Menuet I & II |  |
| Robert Schumann |  | Symphonic Etudes | 3 | fuzzy_gap_too_small | Symphonic Etudes for Piano, op. 13: I. Theme - Andante | 95.0 |
| Alexander Scriabin |  | Sonata No. 9 | 2 | fuzzy_gap_too_small | Piano Sonata no. 9, op. 68 "Messe noire". Moderato quasi andante | 90.0 |
| Claude Debussy |  | Preludes No. 2, 6, 12 | 2 | fuzzy_below_threshold | Estampes, L. 100: II. La Soirée dans Grenade. Mouvement de Habanera | 85.5 |
| Franz Liszt |  | Concert Etude "Waldesrauschen" | 2 | fuzzy_gap_too_small | Zwei Konzertetüden, S. 145, Nr. 1: Waldesrauschen | 90.0 |
| Franz Liszt |  | Rhapsodie Espagnole | 2 | fuzzy_gap_too_small | Rhapsodie espagnole, S. 254, R. 90 | 100.0 |
| Franz Liszt |  | Rhapsody Esp. | 2 | fuzzy_below_threshold | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 19 in D minor | 85.5 |
| Franz Liszt |  | Spanish Rhapsody | 2 | fuzzy_below_threshold | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 19 in D minor | 85.5 |
| Franz Liszt |  | Transcendental Etude No. 12 "Chasse-neige" | 2 | fuzzy_below_threshold | Études d’exécution transcendante, S. 139, R. 2b | 87.8 |
| Franz Liszt |  | Transcendental Etude No. 8 "Wilde Jagd" | 2 | fuzzy_below_threshold | Études d’exécution transcendante, S. 139, R. 2b | 87.8 |
| Franz Schubert |  | Sonata in C Minor, D. 959 | 2 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Franz Schubert |  | Sonata in C Minor, D. 960 | 2 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Franz Schubert |  | Sonata in C Minor, D. 961 | 2 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Franz Schubert |  | Sonata in G Major, D. 895 | 2 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Franz Schubert |  | Sonata in G Major, D. 897 | 2 | fuzzy_below_threshold | Mille cherubini in coro | 85.5 |
| Frédéric Chopin |  | Nocturne in Db | 2 | fuzzy_gap_too_small | Nocturne no. 2 in E‐flat major, op. 9 no. 2: Andante | 90.0 |
| George Frideric Handel |  | Suite No. 3 in D Minor | 2 | key_genre_multiple | Keyboard Suite in D minor, HWV 447: III. Sarabande |  |
| Isaac Albéniz |  | Iberia, Evocation, Triana | 2 | fuzzy_gap_too_small | Iberia | 90.0 |
| Johann Sebastian Bach |  | Prelude & Fugue | 2 | fuzzy_gap_too_small | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 |
| Johann Sebastian Bach |  | Prelude and Fugue in B Minor, WTC II | 2 | key_genre_multiple | Präludium und Fuge h-Moll, BWV 544: I. Präludium |  |
| Johann Sebastian Bach |  | Prelude and Fugue in C-sharp Major, WTC I | 2 | key_genre_multiple | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848 |  |
| Johann Sebastian Bach |  | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | fuzzy_below_threshold | The Art of the Fugue: Contrapunctus 13 (rectus), Allegro spiritoso | 85.5 |
| Joseph Haydn |  | Sonata in B-flat Major, Hob.XVI:41 | 2 | exact_multiple_tied | Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41: I. Allegro |  |
| Ludwig van Beethoven |  | Sonata Op. 81 No. 26, 'Les Adieux' | 2 | fuzzy_below_threshold | Sonata claro de luna (fragmento) | 85.5 |
| Modest Mussorgsky |  | Pictures at an E | 2 | fuzzy_gap_too_small | The Gnome | 90.0 |
| Alexander Scriabin |  | Entragete, Op.63 | 1 | exact_multiple_tied | Nuances: XII. Allegretto (Masque, op. 63 no. 1) |  |
| Alexander Scriabin |  | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 | fuzzy_below_threshold | 12 études, op. 8 | 85.5 |
| Alexander Scriabin |  | Etude Op. 8, No. 13 | 1 | fuzzy_gap_too_small | 12 études, op. 8 | 90.0 |

## 8. 输出文件

- out/work_map_maestro.csv：每个组合一行，主结果。
- out/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。
- out/work_candidates_maestro.csv：每个组合最多 5 个候选。
- out/work_review_queue_maestro.csv：需要人工核对的组合。
- out/work_acceptance_sample_maestro.csv：验收抽样。
- out/work_overrides_log.csv：作品层 overrides 的处理结果。

