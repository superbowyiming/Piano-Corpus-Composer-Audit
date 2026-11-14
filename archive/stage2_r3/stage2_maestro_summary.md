# 阶段 2（MAESTRO 作品层对齐）摘要：第三次运行（2026-11-14 修订）

生成时间：2026-11-14 00:23。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。结果还没有经过人工验收，没有任何准确率数字。

## 0. 先看这几个数

MAESTRO 共 856 个（canonical_composer, canonical_title）组合，1,276 行。

| 类别 | 组合数 | 行数 |
|---|---|---|
| 自动接受（配到作品，不需要人工核对） | 688/856 (80.4%) | 1,059/1,276 (83.0%) |
| needs_review（需要人工核对） | 168/856 (19.6%) | 217/1,276 (17.0%) |
| 　其中：已经配到一个作品，等你确认 | 13 | 13 |
| 　其中：没有配到作品 | 155 | 204 |
| 由 work_overrides 决定 | 0 | 0 |

### 这次修改前后（和第二轮比）

| 项目 | 第二轮（V1/stage2_r2） | 这一轮 |
|---|---|---|
| 自动接受的组合 | 679 | 688 |
| 自动接受的行数 | 1050 | 1059 |
| 需要人工核对的组合 | 177 | 168 |
| 需要人工核对的行数 | 226 | 217 |
| match_method = collection_map | 26 | 35 |
| match_method = exact_catalog | 359 | 359 |
| match_method = exact_catalog_dedup | 257 | 257 |
| match_method = fuzzy | 36 | 35 |
| match_method = key_genre | 9 | 9 |
| match_method = none | 164 | 155 |
| match_method = original_work_of_arrangement | 5 | 6 |

和第二轮相比，match_method、所配作品、是否核对或核对原因有变化的组合：12 个，全部列出。

| composer_main | arranger | MAESTRO 标题 | 行数 | 第二轮 | 这一轮 | 第二轮配到的作品 | 这一轮配到的作品 |
|---|---|---|---|---|---|---|---|
| Claude Debussy |  | Prelude No. 6, Book I, "Des pas sur la neige" | 1 | none，核对=yes（fuzzy_gap_too_small） | collection_map，核对=no |  | Préludes, Livre I, L. 117, CD 125: VI. Des pas sur la neige. Triste et lent |
| Claude Debussy |  | Prelude No. 7, Book II, La terrasse des audiences du clair de lune | 1 | none，核对=yes（fuzzy_gap_too_small） | collection_map，核对=no |  | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | 1 | none，核对=yes（fuzzy_below_threshold） | original_work_of_arrangement，核对=yes（original_work_of_arrangement） |  | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace |
| Franz Liszt |  | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | none，核对=yes（fuzzy_gap_too_small） | collection_map，核对=no |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor |
| Franz Liszt |  | Hungarian Rhapsody No. 15 in A Minor | 1 | none，核对=yes（key_genre_multiple） | collection_map，核对=no |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |
| Franz Liszt |  | Hungarian Rhapsody No. 9 | 1 | none，核对=yes（fuzzy_gap_too_small） | collection_map，核对=no |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 9 in E-flat major "Carnival in Pest" |
| Franz Liszt |  | Hungarian Rhapsody, No. 12 | 1 | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） | collection_map，核对=no | Hungarian Rhapsody no. 12, S. 379a | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 12 in C‐sharp minor |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 1 | none，核对=yes（fuzzy_below_threshold） | original_work_of_arrangement，核对=yes（original_work_of_arrangement） |  | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | none，核对=yes（fuzzy_below_threshold） | collection_map，核对=no |  | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 1 | original_work_of_arrangement，核对=yes（original_work_of_arrangement） | none，核对=yes（only_other_arrangement_found） | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 |  |
| Frédéric Chopin |  | Ballade No. 2 in F Major | 1 | none，核对=yes（key_genre_multiple） | collection_map，核对=no |  | Ballade no. 2 in F major, op. 38 |
| Frédéric Chopin |  | Scherzo No. 3 | 1 | none，核对=yes（fuzzy_gap_too_small） | collection_map，核对=no |  | Scherzo no. 3 in C‐sharp minor, op. 39 |

- 第二轮自动接受、这一轮不再自动接受的：0 个。
- 第二轮自动接受、这一轮所配作品变了的：0 个。

### review_reason 的分布

一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数。

| review_reason | 含义 | 组合数 | 行数 |
|---|---|---|---|
| fuzzy_below_threshold | 模糊匹配第一名低于 90 | 63 | 76 |
| fuzzy_gap_too_small | 模糊匹配第一名够高，但比第二名只高不到 8 | 59 | 75 |
| source_label_conflict | 标题自相矛盾：作品号和调性对不上，两种候选都列出，由你判断 | 14 | 23 |
| key_genre_multiple | 没有作品号，体裁和调性一致的候选不止一个 | 14 | 24 |
| matched_work_comment_suggests_arrangement | 这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认） | 6 | 6 |
| original_work_of_arrangement | 改编行配到的作品上没有这位改编者，算作原作（已配上，待你确认） | 6 | 6 |
| exact_multiple_tied | 作品号一致的候选有多个，按规则仍然并列，没有硬选 | 4 | 5 |
| only_other_arrangement_found | 改编行退回原作时，只找到别人的改编版，没有可退回的原作（没有配） | 1 | 1 |
| granularity_title_whole_matched_movement | 标题像整首，却配到了某个乐章（已配上，待确认） | 1 | 1 |

人工核对的文件：out/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 2 个，reject 1 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。

## 1. 这次修改的逐项结果

### 1.1 规则确认（你的第 1 条）

CLAUDE.md 第 10 节里原来"用户没有单独表态"的 2 条和"用户还没有表态"的 5 条，已改成"用户已确认（2026-11-14）"。脚本里的规则没有因此改变，同目录号规则的开关 SAME_CATALOG_IS_SAME_WORK 仍然打开。

### 1.2 合集对照表（你的第 2 条）

对照表现在一共 7 条，只在标题没有作品号时使用。换成作品号以后照常走精确匹配：调性要一致，有多个候选按第 7 条的顺序选，仍然并列就进人工核对；改编行照常检查改编者。"触发"指标题符合这条规则；触发后不一定配得上（例如调性和作品号矛盾）。

| 规则 | 什么样的标题 | 换成 | 触发的组合 | 配上（collection_map） | 其中自动接受 |
|---|---|---|---|---|---|
| WTC I | 标题含 "WTC I" 或 "Well-Tempered Clavier Book I"，加调性 | Bach 的 BWV 846 到 869 里调性相同的那首 | 7 | 7 | 7 |
| WTC II | 标题含 "WTC II" 或 "Well-Tempered Clavier Book II"，加调性 | Bach 的 BWV 870 到 893 里调性相同的那首 | 6 | 6 | 6 |
| Transcendental Etude | 标题含 "Transcendental Etude No. N"（Liszt） | S. 139 的第 N 首 | 13 | 13 | 13 |
| Hungarian Rhapsody | 标题含 "Hungarian Rhapsody No. N"（Liszt） | S. 244 的第 N 首；"No. N bis" 之类的另一版本不算 | 6 | 5 | 5 |
| Chopin Ballade | 标题含 "Ballade No. N"（Chopin） | Op. 23、38、47、52 | 1 | 1 | 1 |
| Chopin Scherzo | 标题含 "Scherzo No. N"（Chopin） | Op. 20、31、39、54 | 1 | 1 | 1 |
| Debussy Preludes | 标题含 Prelude，同时写明 Book I 或 II 和 "No. N"（Debussy）；只有曲名没有编号的不用 | L. 117 或 L. 123 的第 N 首 | 2 | 2 | 2 |

新加的 4 条规则触发的组合：10 个，全部列出。

| 规则 | composer_main | arranger | MAESTRO 标题 | 行数 | 这一轮 match_method | 配到的作品 | 需要核对 | 原因 | 第二轮 match_method | 第二轮自动接受 |
|---|---|---|---|---|---|---|---|---|---|---|
| Chopin Ballade | Frédéric Chopin |  | Ballade No. 2 in F Major | 1 | collection_map | Ballade no. 2 in F major, op. 38 | no |  | none | 否 |
| Chopin Scherzo | Frédéric Chopin |  | Scherzo No. 3 | 1 | collection_map | Scherzo no. 3 in C‐sharp minor, op. 39 | no |  | none | 否 |
| Debussy Preludes | Claude Debussy |  | Prelude No. 6, Book I, "Des pas sur la neige" | 1 | collection_map | Préludes, Livre I, L. 117, CD 125: VI. Des pas sur la neige. Triste et lent | no |  | none | 否 |
| Debussy Preludes | Claude Debussy |  | Prelude No. 7, Book II, La terrasse des audiences du clair de lune | 1 | collection_map | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent | no |  | none | 否 |
| Hungarian Rhapsody | Franz Liszt |  | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor | no |  | none | 否 |
| Hungarian Rhapsody | Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 1 | original_work_of_arrangement | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" | yes | original_work_of_arrangement | none | 否 |
| Hungarian Rhapsody | Franz Liszt |  | Hungarian Rhapsody No. 15 in A Minor | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" | no |  | none | 否 |
| Hungarian Rhapsody | Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | collection_map | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | no |  | none | 否 |
| Hungarian Rhapsody | Franz Liszt |  | Hungarian Rhapsody No. 9 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 9 in E-flat major "Carnival in Pest" | no |  | none | 否 |
| Hungarian Rhapsody | Franz Liszt |  | Hungarian Rhapsody, No. 12 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 12 in C‐sharp minor | no |  | fuzzy | 否 |

Hungarian Rhapsody 规则排除的"No. N bis"之类的另一版本：3 个 MB 作品（Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 bis；Hungarian Rhapsody no. 10 in E major, S. 244 no. 10 bis；Hungarian Rhapsody no. 15 in A minor, S. 244 no. 15 bis "Rákóczi March"）。

注意：下面 1 个组合在阶段 1 不是改编行（canonical_composer 只有一个人），但标题里写着改编或版本，合集规则把它们配到了作曲家的原作。这些行是否该当改编处理，需要你决定（可以在 work_overrides 里 reject）。我没有为它们加规则：Hungarian Rhapsody No. 13 (arr. Volodos)（collection_map，核对=no）

其余类别按你的决定**不启用，走人工核对**。下表只统计还没配上的组合里有多少个标题符合：

| 合集 | 可以换成 | 还没配上的组合里符合的 |
|---|---|---|
| Paganini Etude No. N（Liszt） | S. 141 的第 N 首 | 0 |
| Images Book I / II（Debussy） | L. 110 / L. 111 | 6 |
| Iberia Book N（Albéniz） | Iberia 第 N 册 | 4 |
| Sonata No. N，没有作品号（Beethoven、Mozart、Scriabin、Prokofiev 等） | 各作曲家的奏鸣曲编号对应的作品号 | 7 |
| Etudes-Tableaux（Rachmaninoff） | Op. 33 / Op. 39 | 1 |

### 1.3 改编行退回原作时，排除别人的改编版（你的第 3 条）

规则：改编行在 MB 里找不到挂着这位改编者的作品、要退回原作时，排除挂着任何 arranger 或 instrument arranger 关系的作品。排除后还有候选就照常配；没有就不配，review_reason 标 only_other_arrangement_found。

你点名的 Kreisler 作品：第二轮配到的是 6 Moments musicaux for Piano, op. 94, D. 780: No. 3（备注：for violin and piano, Kreisler）。我在 MB 里查了它的关系，上面挂着的 arranger / instrument arranger 是：Fritz Kreisler（arranger）。所以它不只是备注写了 Kreisler，关系也在，这条规则直接适用，没有扩大规则。这一轮它的结果：match_method = none，配到 （不配），review_reason = only_other_arrangement_found。

因这条规则而改变结果的组合：2 个，全部列出。"第二轮的做法"一列是不排除别人改编版时会选中的作品，"这一轮"是排除以后的结果。

| composer_main | arranger | MAESTRO 标题 | 第二轮的做法会选中 | 那个作品上挂着的改编者 | 这一轮 | 最终 match_method | 原因 |
|---|---|---|---|---|---|---|---|
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | （不配） |  | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace | original_work_of_arrangement | original_work_of_arrangement |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3（备注：for violin and piano, Kreisler） | Fritz Kreisler（arranger） | （不配） | none | only_other_arrangement_found |

- 自动检查：标成 original_work_of_arrangement 的作品上挂着别人的改编关系的：**0** 个（必须是 0）。
- 自动检查：自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。

全部改编行的现状：

| composer_main | arranger | 标题 | 配到的作品 | 备注 | 改编者在关系里 | match_method | 核对 | 原因 |
|---|---|---|---|---|---|---|---|---|
| Charles Gounod | Franz Liszt | Faust Waltz |  |  |  | none | yes | fuzzy_below_threshold |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo |  |  |  | none | yes | fuzzy_below_threshold |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace |  | no | original_work_of_arrangement | yes | original_work_of_arrangement |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from Mendelssohn's "Midsummer Night's Dream" |  |  |  | none | yes | fuzzy_below_threshold |
| Camille Saint-Saëns | Franz Liszt | Danse Macabre S555/R240 | Danse macabre, S. 555, R. 240 | for piano, Liszt | yes | exact_catalog | no |  |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |  | no | original_work_of_arrangement | yes | original_work_of_arrangement |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | arr. Horowitz | yes | collection_map | no |  |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | yes | fuzzy | no |  |
| Franz Schubert | Franz Liszt | Die Forelle | Die Forelle, D. 550 |  | no | original_work_of_arrangement | yes | original_work_of_arrangement |
| Franz Schubert | Franz Liszt | Fruelingsglaube, Die Junge Nonne |  |  |  | none | yes | fuzzy_gap_too_small |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | yes | fuzzy | no |  |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig |  |  |  | none | yes | fuzzy_gap_too_small |
| Franz Schubert | Franz Liszt | Staendchen from Schwannengesang, R245/7 |  |  |  | none | yes | fuzzy_below_threshold |
| Franz Schubert | Franz Liszt | Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | Ständchen von Shakespeare, S. 558 Nr. 9 | for piano solo, Liszt | yes | exact_catalog_dedup | no |  |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor |  |  |  | none | yes | only_other_arrangement_found |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | for piano, Rachmaninoff | yes | fuzzy | no |  |
| Georges Bizet | Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet |  |  |  | none | yes | fuzzy_below_threshold |
| Isaac Albéniz | Leopold Godowsky | Tango | España, seis hojas de álbum, op. 165: II. Tango | for piano, Godowsky version | yes | fuzzy | no |  |
| Johann Sebastian Bach | Egon Petri | "Sheep May Safely Graze" | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |  |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645 | Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne BWV1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor |  |  |  | none | yes | fuzzy_gap_too_small |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor, BWV 1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Ferruccio Busoni | Toccata in DMin. | Toccata und Fugue d-Moll, BWV 565, BV B 29 no. 2 | Busoni piano arrangement | yes | key_genre | no |  |
| Johann Sebastian Bach | Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | Preludes and Fugues by J. S. Bach, S. 462: No. 1 in A minor, BWV 543 | for piano, Liszt | yes | exact_catalog | no |  |
| Johann Sebastian Bach | Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | Kantate, BWV 147 „Herz und Mund und Tat und Leben“ |  | unknown | original_work_of_arrangement | yes | original_work_of_arrangement |
| Mikhail Glinka | Mily Balakirev | Lark | The Lark | Balakirev's transcription for piano solo | yes | fuzzy | no |  |
| Niccolò Paganini | Franz Liszt | Etude No. 6 in A Minor |  |  |  | none | yes | fuzzy_below_threshold |
| Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | The Flight of the Bunble-Bee | Flight of the Bumblebee, TN iii/9 | for piano solo, Rachmaninov | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" |  |  |  | none | yes | fuzzy_below_threshold |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Intermezzo from "Nutcracker Suite" |  |  |  | none | yes | fuzzy_below_threshold |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | March from "Nutcracker Suite |  |  |  | none | yes | fuzzy_below_threshold |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Nutcracker Suite |  |  |  | none | yes | fuzzy_below_threshold |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | fuzzy | no |  |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby Op. 16, No. 1 | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | exact_catalog | no |  |
| Richard Wagner | Franz Liszt | IsoldasLiebestod |  |  |  | none | yes | fuzzy_below_threshold |
| Richard Wagner | Franz Liszt | Isolde's Liebestod | Isoldens Liebestod, S. 447 | for piano; Liszt | yes | fuzzy | no |  |
| Robert Schumann | Franz Liszt | Widmung | Myrthen, op. 25: Nr. 1. Widmung |  | no | original_work_of_arrangement | yes | original_work_of_arrangement |
| Nikolai Rimsky-Korsakov | György Cziffra | Flight of B.B. |  |  |  | none | yes | fuzzy_below_threshold |
| Sergei Rachmaninoff | Vyacheslav Gryaznov | Italian Polka | Polka italienne in E-flat major, TN ii/21 | for piano 4 hand | no | original_work_of_arrangement | yes | original_work_of_arrangement |

### 1.4 自动接受的非改编行，所配作品上挂着别人的改编关系（你的第 4 条，只统计）

非改编行（单个作曲家的行和"基于他人主题的新作品"）里，自动接受的 667 个组合中，所配作品挂着"不是 composer_main 的人"的 arranger 或 instrument arranger 关系的有 **2** 个。规则没有改，下表全部列出。

| composer_main | MAESTRO 标题 | 行数 | match_method | 作品名 | 作品备注 | 那位改编者（关系） |
|---|---|---|---|---|---|---|
| Frédéric Chopin | Etudes Op. 10 Nos. 8 | 1 | exact_catalog_dedup | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” |  | Дмитрий Рогаль-Левицкий（arranger） |
| Frédéric Chopin | Etudes Op. 10 Nos. 9 | 1 | exact_catalog_dedup | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” |  | Дмитрий Рогаль-Левицкий（arranger） |

### 1.5 全部列出：自动接受的 collection_map、key_genre、fuzzy（你的第 5 条）

一共 76 个组合：collection_map 35 个，key_genre 9 个，fuzzy 32 个。"规则或依据"一列：collection_map 写 collection_rule，其余写 match_basis（fuzzy_same_catalog_dedup 是同目录号规则，空白表示没有特别依据）。

| composer_main | arranger | MAESTRO 标题 | 行数 | match_method | 配到的作品 | 作品备注 | 上级作品 | 规则或依据 | 第一名 | 第二名 | 第二轮 match_method | 第二轮自动接受 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Debussy |  | Prelude No. 6, Book I, "Des pas sur la neige" | 1 | collection_map | Préludes, Livre I, L. 117, CD 125: VI. Des pas sur la neige. Triste et lent |  | Préludes, Livre I, L. 117, CD 125 | Debussy Preludes |  |  | none | 否 |
| Claude Debussy |  | Prelude No. 7, Book II, La terrasse des audiences du clair de lune | 1 | collection_map | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent |  | Préludes, Livre II, L. 123 | Debussy Preludes |  |  | none | 否 |
| Franz Liszt |  | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | none | 否 |
| Franz Liszt |  | Hungarian Rhapsody No. 15 in A Minor | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 15 in A minor "Rákóczi March" |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | none | 否 |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) | 1 | collection_map | Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2 | arr. Horowitz |  | Hungarian Rhapsody |  |  | none | 否 |
| Franz Liszt |  | Hungarian Rhapsody No. 9 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 9 in E-flat major "Carnival in Pest" |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | none | 否 |
| Franz Liszt |  | Hungarian Rhapsody, No. 12 | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 12 in C‐sharp minor |  | 19 Hungarian Rhapsodies, S. 244 / R. 106 | Hungarian Rhapsody |  |  | fuzzy | 否 |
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
| Frédéric Chopin |  | Ballade No. 2 in F Major | 1 | collection_map | Ballade no. 2 in F major, op. 38 |  | Ballades | Chopin Ballade |  |  | none | 否 |
| Frédéric Chopin |  | Scherzo No. 3 | 1 | collection_map | Scherzo no. 3 in C‐sharp minor, op. 39 |  |  | Chopin Scherzo |  |  | none | 否 |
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
| Claude Debussy |  | Jardins sous la pluie from Estampes | 1 | fuzzy | Estampes, L. 100: III. Jardins sous la pluie. Net et vif | for piano | Estampes, L. 100, CD 108 |  | 95.0 | 85.5 | fuzzy | 是 |
| Claude Debussy |  | L'Isle Joyeuse | 1 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 56.2 | fuzzy | 是 |
| Claude Debussy |  | L'isle joyeuse | 4 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 56.2 | fuzzy | 是 |
| César Franck |  | Prelude, Choral et Fugue | 2 | fuzzy | Prélude, choral et fugue FWV 21 |  |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Funerailles | 2 | fuzzy | Harmonies poétiques et religieuses, S. 173: No. 7. Funérailles |  | Harmonies poétiques et religieuses, S. 173 |  | 100.0 | 63.0 | fuzzy | 是 |
| Franz Liszt |  | Mephisto Waltz No. 1 | 4 | fuzzy | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo |  |  | 100.0 | 90.0 | fuzzy | 是 |
| Franz Liszt |  | Rhapsodie Espagnole | 2 | fuzzy | Rhapsodie espagnole, S. 254, R. 90 |  |  |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto Parap. | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 60.0 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto-Paraphrase | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 67.5 | fuzzy | 是 |
| Franz Liszt |  | Sonetto 104 del Petrarca | 2 | fuzzy | Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 104 del Petrarca, S. 161 no. 5 |  | Années de pèlerinage : Deuxième année : Italie, S. 161 |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Venezia e Napoli | 3 | fuzzy | Venezia e Napoli, S. 159 |  |  |  | 100.0 | 90.0 | fuzzy | 是 |
| Franz Schubert |  | "Gretchen am Spinnrade" | 1 | fuzzy | Gretchen am Spinnrade, D. 118 |  |  | fuzzy_same_catalog_dedup | 100.0 | 90.0 | fuzzy | 是 |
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

### 1.6 Islamey 的问题（你的第 6 条）

"Islamey"（1 行）的候选（按分数排，最多 8 个）：

| 角色 | 候选作品 | 备注 | 作品名里读到的作品号 | 分数 | token_sort | WRatio | 得分的那个名字 |
|---|---|---|---|---|---|---|---|
| 第一名 | Oriental Fantasy, op. 18 “Islamey” | orchestrated by Lyapunov | op 18 | 100.0 | 100.0 | 100.0 | islamey |
| 第二名 | Islamey | for two pianos, Yoffe | （没有） | 100.0 | 100.0 | 100.0 | islamey |
| 算同一首，不算第二名 | “Islamey, Oriental Fantasy”, op. 18 | for solo piano, original version | op 18 | 90.0 | 45.2 | 90.0 | islamey oriental fantasy |
| 算同一首，不算第二名 | “Islamey, Oriental Fantasy”, op. 18 | orchestrated by Casella | op 18 | 90.0 | 45.2 | 90.0 | islamey oriental fantasy |
| 算同一首，不算第二名 | “Islamey, Oriental Fantasy”, op. 18 | orch. Gamley | op 18 | 90.0 | 45.2 | 90.0 | islamey oriental fantasy |
|  | Spanish Melody |  | （没有） | 51.4 | 28.6 | 51.4 | spanish melody |
|  | Kamarinskaya | for piano solo, Balakirev | （没有） | 51.4 | 42.1 | 51.4 | kamarinskaya |
|  | Rejoice in the Lord at all Times |  | （没有） | 49.1 | 20.5 | 49.1 | rejoice in the lord at all times |

'Oriental Fantasy "Islamey"'（1 行）的候选：

| 角色 | 候选作品 | 备注 | 作品名里读到的作品号 | 分数 | token_sort | WRatio | 得分的那个名字 |
|---|---|---|---|---|---|---|---|
| 第一名 | “Islamey, Oriental Fantasy”, op. 18 | for solo piano, original version | op 18 | 100.0 | 100.0 | 95.0 | islamey oriental fantasy |
| 算同一首，不算第二名 | Oriental Fantasy, op. 18 “Islamey” | orchestrated by Lyapunov | op 18 | 100.0 | 100.0 | 100.0 | oriental fantasy islamey |
| 算同一首，不算第二名 | “Islamey, Oriental Fantasy”, op. 18 | orchestrated by Casella | op 18 | 100.0 | 100.0 | 95.0 | islamey oriental fantasy |
| 算同一首，不算第二名 | “Islamey, Oriental Fantasy”, op. 18 | orch. Gamley | op 18 | 100.0 | 100.0 | 95.0 | islamey oriental fantasy |
| 第二名 | Islamey | for two pianos, Yoffe | （没有） | 90.0 | 45.2 | 90.0 | islamey |
|  | Fantasiestück |  | （没有） | 59.5 | 48.6 | 59.5 | fantasiestuck |
|  | Tarantella |  | （没有） | 54.0 | 35.3 | 54.0 | tarantella |
|  | Grande Fantaisie on Russian Folksongs, op. 4 |  | op 4 | 50.8 | 49.2 | 50.8 | grande fantaisie on russian folksongs |

原因：

- "Islamey" 的第二名是 **Islamey**（备注：for two pianos, Yoffe），100.0 分；第一名是 Oriental Fantasy, op. 18 “Islamey”（备注：orchestrated by Lyapunov），100.0 分。差距 0.0，不够 8，所以没配。
- 同目录号规则只把"和第一名至少有一个相同作品号"的候选当成同一首。第二名的作品名里没有读到任何作品号（MB 里这个作品的名字就只有 "Islamey"），所以规则认不出它和 op. 18 是同一个曲子，它仍然算第二名。
- 'Oriental Fantasy "Islamey"' 的标题里多了 "Oriental Fantasy"，这个作品在那里只得 90.0 分，第一名和第二名拉开了 10.0 分，所以过线。
- 补充：就算第二名的问题解决了，"Islamey" 也不会直接配到原作。分数并列第一的只有 Oriental Fantasy, op. 18 “Islamey”（备注：orchestrated by Lyapunov），因为 MB 里只有它的名字里有单独的 "Islamey"；原作 “Islamey, Oriental Fantasy”, op. 18（备注：for solo piano, original version）只得 90.0 分。所以结果会是配器版，并因为备注显示是改编版而进人工核对。
- 按你的要求，没有为它加规则。

### 1.7 标题自相矛盾的现状（第二轮的第 5 条，数字按这一轮）

标题里的作品号在候选池里找得到，但那个作品的调性和标题写的调性矛盾，标 source_label_conflict，不自动配。共 14 个组合。

| composer_main | MAESTRO 标题 | 行数 | 按作品号找到的 | 按调性找到的 | 我的建议 |
|---|---|---|---|---|---|
| Domenico Scarlatti | Sonata in C Major, K. 179 | 1 | Sonata in G minor, K 179, L 177: Allegro | Sonata in C major, K 159, L 104 "La caccia": Allegro；Sonata in C major, K 132, L 457: Cantabile；Sonata in C major, K 513, L S3: Moderato e Molto allegro - Prest | （留空） |
| Franz Liszt | Hungarian Rhapsody No. 10 in E-flat Major, S. 244/10 | 1 | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 10 in E major；Hungarian Rhapsody no. 10 in E major, S. 244 no. 10 bis | （没有） | （留空） |
| Franz Schubert | Sonata in A D960 | 3 | Sonata for Piano no. 21 in B-flat major, D. 960 | （没有） | （留空） |
| Franz Schubert | Sonata in C  Minor, D. 959 | 1 | Sonata for Piano no. 20 in A major, D. 959；Sonata for Piano no. 20 in A major, D. 959: II. Andantino | Sonata for Piano no. 19 in C minor, D. 958 | （留空） |
| Franz Schubert | Sonata in C  Minor, D. 960 | 1 | Sonata for Piano no. 21 in B-flat major, D. 960 | Sonata for Piano no. 19 in C minor, D. 958 | （留空） |
| Franz Schubert | Sonata in C Minor, D. 959 | 2 | Sonata for Piano no. 20 in A major, D. 959；Sonata for Piano no. 20 in A major, D. 959: II. Andantino | Sonata for Piano no. 19 in C minor, D. 958 | （留空） |
| Franz Schubert | Sonata in C Minor, D. 960 | 2 | Sonata for Piano no. 21 in B-flat major, D. 960 | Sonata for Piano no. 19 in C minor, D. 958 | （留空） |
| Franz Schubert | Sonata in G Major, D. 895 | 2 | Rondo for Violin and Piano in B minor, op. 70, D. 895 "Rondeau Brillant" | Sonata for Piano no. 18 in G major, op. 78, D. 894；Sonata for Piano no. 18 in G major, op. 78, D. 894: III. Menuetto, allegro moderato | （留空） |
| Franz Schubert | Sonata in G Major, D. 897 | 2 | Piano Trio in E-flat major, D. 897 "Notturno"；Piano Trio in E-flat major, D. 897 "Notturno" | Sonata for Piano no. 18 in G major, op. 78, D. 894；Sonata for Piano no. 18 in G major, op. 78, D. 894: III. Menuetto, allegro moderato | （留空） |
| Frédéric Chopin | Scherzo No. 2 in B-flat Major, Op. 31 | 3 | Scherzo no. 2 in B‐flat minor, op. 31 | （没有） | （留空） |
| Frédéric Chopin | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | 1 | Sonata for Piano no. 2 in B‐flat minor, op. 35 “Funeral March”；Sonata for Piano no. 2 in B‐flat minor, op. 35: III. Marche funèbre. Lento；Sonata for Piano no. 2 | （没有） | （留空） |
| Johann Sebastian Bach | Prelude and Fugue in A Minor, WTC II, BWV 847 | 1 | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847.2/847；The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889；The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 88 | （留空） |
| Johann Sebastian Bach | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848；The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp | （没有） | 标题的调性和作品号对应的调性是等音关系（例如降 D 和升 C），是同一个调 |
| Ludwig van Beethoven | Sonata No. 11 in E-flat Major, Op. 22 (Complete) | 1 | Sonata for Piano no. 11 in B-flat major, op. 22；Sonata no. 11 in B-flat major, op. 22: II. Adagio con molto espressione | （没有） | （留空） |

### 1.8 恰好 85.5 分的情况（第二轮的第 6 条，数字按这一轮）

- 没过线的组合里，第一名恰好是 85.5 分的有 **44** 个（没过线的一共 122 个），其中分数来自 WRatio 的 44 个，可以确认来自 WRatio 部分匹配成分的 44 个。
- 这些组合的 token_sort_ratio 只有 23.3 到 69.0 分（中位数 36.5）。

## 2. 单元测试和运行前检查

- 解析函数单元测试：70/70 通过（stage2_title_parser.py，测试不过脚本会停）。
- 合集规则自检：15/15 通过（stage2_work_alignment.py 的 collection_rule_tests，不过脚本会停）。
- link_type 按（名字, 两端类型）查到并断言唯一：{'composer': 168, 'arranger': 293, 'instrument arranger': 282, 'orchestrator': 164, 'parts': 281}。
- 候选池：50 个人（作曲家和改编者），载入 56,966 个作品（含上级作品）。
- work_overrides：读到 0 条，应用 0 条。

## 3. 匹配方式的分布

| match_method | 组合数 | 行数 | 其中自动接受的组合 |
|---|---|---|---|
| exact_catalog | 359 | 532 | 359 |
| exact_catalog_dedup | 257 | 432 | 253 |
| none | 155 | 204 | 0 |
| fuzzy | 35 | 48 | 32 |
| collection_map | 35 | 44 | 35 |
| key_genre | 9 | 10 | 9 |
| original_work_of_arrangement | 6 | 6 | 0 |

- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。
- exact_catalog_dedup：作品号一致的候选有多个，按"目录号归属、粒度、comment、是否挂在 parts 结构里、录音数"选出一个。
- collection_map：用 1.2 的对照表把合集名换成作品号后配上。
- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。
- fuzzy：模糊兜底，第一名 >= 90 且比第二名高出 >= 8。
- original_work_of_arrangement：改编行配到的作品上没有改编者，算作原作，全部进人工核对；挂着别人改编关系的作品不能当原作。
- none：没有配到。

按行的类型：

| 行的类型 | 组合数 | 配到作品 | 自动接受 |
|---|---|---|---|
| single | 807 | 671 | 664 |
| arrangement | 43 | 27 | 21 |
| new_work_on_others_theme | 6 | 3 | 3 |

粒度和改编标记（配到作品的组合）：

| 项目 | 组合数 |
|---|---|
| granularity = part | 372 |
| granularity = whole | 328 |
| granularity = partial_movements | 1 |
| is_arrangement = yes | 28 |
| 　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A） | 1 |

## 4. 模糊兜底的分数

走到模糊兜底这一步的组合有 161 个。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。
"第二名"指另一个不同的作品：和第一名同名的重复条目、它的上级或下级、带外人目录号而被排到后面的候选，都不算第二名。

| 第一名分数 | 组合数 |
|---|---|
| 100 | 24 |
| 95-99.9 | 16 |
| 90-94.9 | 58 |
| 85-89.9 | 11 |
| 85.5（恰好） | 44 |
| 80-84.9 | 2 |
| 70-79.9 | 1 |
| <70 | 5 |

刚好过线的 10 个（按分数从低到高）。最后两列是最终结果：过了分数线的改编行如果配到的是原作，仍然进人工核对。

| composer_main | arranger | MAESTRO 标题 | 配到的 MB 作品 | 第一名 | 第二名 | 最终 match_method | 需要核对 |
|---|---|---|---|---|---|---|---|
| Pyotr Ilyich Tchaikovsky |  | Dumka | Dumka, op. 59 "Russian rustic scene" | 90.0 | 72.0 | fuzzy | no |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | 90.0 | 68.6 | fuzzy | no |
| Franz Liszt |  | Rigoletto-Paraphrase | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 67.5 | fuzzy | no |
| Robert Schumann | Franz Liszt | Widmung | Myrthen, op. 25: Nr. 1. Widmung | 90.0 | 65.5 | original_work_of_arrangement | yes |
| Franz Liszt |  | Rigoletto Parap. | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 | 90.0 | 60.0 | fuzzy | no |
| Isaac Albéniz |  | Navarra | Navarra, B. 49 | 90.0 | 60.0 | fuzzy | no |
| Mikhail Glinka | Mily Balakirev | Lark | The Lark | 90.0 | 57.0 | fuzzy | no |
| Isaac Albéniz | Leopold Godowsky | Tango | España, seis hojas de álbum, op. 165: II. Tango | 90.0 | 54.5 | fuzzy | no |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | 90.0 | 45.0 | fuzzy | no |
| Sergei Rachmaninoff |  | Lilac | 12 Romances, op. 21: no. 5 Lilacs | 90.9 | 60.0 | fuzzy | yes |

没过线里分数最高的 10 个：

| composer_main | MAESTRO 标题 | 第一名候选 | 第一名 | 第二名 | 原因 |
|---|---|---|---|---|---|
| Mily Balakirev | Islamey | Oriental Fantasy, op. 18 “Islamey” | 100.0 | 100.0 | fuzzy_gap_too_small |
| Modest Mussorgsky | Pictures at an Exhibition | Pictures at an Exhibition | 100.0 | 100.0 | fuzzy_gap_too_small |
| Pyotr Ilyich Tchaikovsky | Meditation | Souvenir d’un lieu cher for Violin and Piano, op. 42: I. Méditation | 100.0 | 95.0 | fuzzy_gap_too_small |
| Sergei Rachmaninoff | Etudes-Tableaux | Études-tableaux, op. 39 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto Waltz | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 96.6 | 95.0 | fuzzy_gap_too_small |
| Claude Debussy | Images, Book I, "Reflets dans l'eau" | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau | 95.5 | 90.0 | fuzzy_gap_too_small |
| Claude Debussy | Images, Book II, "Poissons d'or" | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or | 95.0 | 90.0 | fuzzy_gap_too_small |
| Franz Liszt | Hungarian Rhapsody | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 95.0 | 95.0 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto-Waltz No. 1 | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 95.0 | 87.8 | fuzzy_gap_too_small |
| George Frideric Handel | Chaconne in G | Suite de pièce in G major, Vol. 2 no. 2, HWV 435 | 95.0 | 95.0 | fuzzy_gap_too_small |

## 5. 自动检查

- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**0** 个（必须是 0）。
- 自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 标成 original_work_of_arrangement 的作品上挂着别人改编关系的：**0** 个（必须是 0）。
- 每个组合只有一行结果，共 856 行；配到的作品数是 0 或 1 个。
- 连回 MAESTRO：maestro_aligned.csv 有 1,276 行，原表 1,276 行；year 列已改名为 performance_year。
- 配到的作品里有上级的 372 个，上级都取自 parts 关系的 entity0。

## 6. orchestrator 没进候选池的影响（只统计）

这些人里有 orchestrator 关系、且不在候选池里的作品：36 个，涉及 8 个人。没有配到作品的 155 个组合里，作曲家名下有这种作品的有 58 个。这只是上限。

## 7. 验收抽样（已重新抽）

从 688 个自动接受的组合里重新抽了 100 个（随机种子 20261114，按 match_method 分层，模糊匹配至少 15 个或全部）：

| match_method | 自动接受的组合 | 抽中 |
|---|---|---|
| collection_map | 35 | 5 |
| exact_catalog | 359 | 42 |
| exact_catalog_dedup | 253 | 37 |
| fuzzy | 32 | 15 |
| key_genre | 9 | 1 |

文件：out/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。

## 8. 没有配到作品的组合（按行数降序，前 40）

| composer_main | arranger | MAESTRO 标题 | 行数 | 原因 | 最接近的候选 | 分数 |
|---|---|---|---|---|---|---|
| Franz Schubert |  | Sonata in A Min. | 8 | key_genre_multiple | Sonata for Violin and Piano in A minor, op. 137 no. 2, D. 385 |  |
| Franz Liszt |  | Dante Sonata | 5 | fuzzy_below_threshold | Années de pèlerinage, Deuxième année; Italie, S. 161: Après une lecture de Dante: Fantasia quasi sonata, S. 161 no. 7 | 85.5 |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig | 4 | fuzzy_gap_too_small | Gretchen am Spinnrade, S. 558 Nr. 8 | 90.0 |
| Modest Mussorgsky |  | Pictures at an Exhibition | 4 | fuzzy_gap_too_small | Pictures at an Exhibition | 100.0 |
| Franz Liszt |  | "La Campanella" | 3 | fuzzy_gap_too_small | Grandes études de Paganini, S. 141: No. 3. La campanella in G‐sharp minor | 90.0 |
| Franz Schubert |  | Son. in Bb D.961 | 3 | fuzzy_below_threshold | Winter Journey: XVII. In the Village | 85.5 |
| Franz Schubert |  | Sonata in A D960 | 3 | source_label_conflict | Sonata for Piano no. 21 in B-flat major, D. 960 |  |
| Franz Schubert |  | Sonata in A D961 | 3 | fuzzy_below_threshold | Winter Journey: XVII. In the Village | 85.5 |
| Frédéric Chopin |  | Scherzo No. 2 in B-flat Major, Op. 31 | 3 | source_label_conflict | Scherzo no. 2 in B‐flat minor, op. 31 |  |
| Johann Sebastian Bach |  | French Suite No. 5 in G Major | 3 | key_genre_multiple | Suite für Violoncello solo no. 1 G-Dur, BWV 1007: V. Menuet I & II |  |
| Robert Schumann |  | Symphonic Etudes | 3 | fuzzy_gap_too_small | Symphonic Etudes for Piano, op. 13: I. Theme - Andante | 95.0 |
| Alexander Scriabin |  | Sonata No. 9 | 2 | fuzzy_gap_too_small | Piano Sonata no. 9, op. 68 "Messe noire". Moderato quasi andante | 90.0 |
| Claude Debussy |  | Preludes No. 2, 6, 12 | 2 | fuzzy_below_threshold | Images, Livre 1, L. 110, CD 105 : No. 2. Hommage à Rameau | 85.5 |
| Franz Liszt |  | Concert Etude "Waldesrauschen" | 2 | fuzzy_gap_too_small | Zwei Konzertetüden, S. 145, Nr. 1: Waldesrauschen | 90.0 |
| Franz Liszt |  | Rhapsody Esp. | 2 | fuzzy_below_threshold | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 85.5 |
| Franz Liszt |  | Spanish Rhapsody | 2 | fuzzy_below_threshold | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 85.5 |
| Franz Schubert |  | Sonata in C Minor, D. 959 | 2 | source_label_conflict | Sonata for Piano no. 20 in A major, D. 959 |  |
| Franz Schubert |  | Sonata in C Minor, D. 960 | 2 | source_label_conflict | Sonata for Piano no. 21 in B-flat major, D. 960 |  |
| Franz Schubert |  | Sonata in C Minor, D. 961 | 2 | fuzzy_below_threshold | Winter Journey: XVII. In the Village | 85.5 |
| Franz Schubert |  | Sonata in G Major, D. 895 | 2 | source_label_conflict | Rondo for Violin and Piano in B minor, op. 70, D. 895 "Rondeau Brillant" |  |
| Franz Schubert |  | Sonata in G Major, D. 897 | 2 | source_label_conflict | Piano Trio in E-flat major, D. 897 "Notturno" |  |
| Frédéric Chopin |  | Nocturne in Db | 2 | fuzzy_gap_too_small | Nocturne no. 2 in E‐flat major, op. 9 no. 2: Andante | 90.0 |
| George Frideric Handel |  | Suite No. 3 in D Minor | 2 | key_genre_multiple | Keyboard Suite in D minor, HWV 447: III. Sarabande |  |
| Isaac Albéniz |  | Iberia, Evocation, Triana | 2 | fuzzy_gap_too_small | Iberia | 90.0 |
| Johann Sebastian Bach |  | Prelude & Fugue | 2 | fuzzy_gap_too_small | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 |
| Johann Sebastian Bach |  | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | source_label_conflict | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848 |  |
| Joseph Haydn |  | Sonata in B-flat Major, Hob.XVI:41 | 2 | exact_multiple_tied | Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41: I. Allegro |  |
| Ludwig van Beethoven |  | Sonata Op. 81 No. 26, 'Les Adieux' | 2 | fuzzy_below_threshold | Composition for Piano in D major, Bia. 213 | 85.5 |
| Modest Mussorgsky |  | Pictures at an E | 2 | fuzzy_gap_too_small | Pictures at an Exhibition | 90.0 |
| Alexander Scriabin |  | Entragete, Op.63 | 1 | exact_multiple_tied | Nuances: XII. Allegretto (Masque, op. 63 no. 1) |  |
| Alexander Scriabin |  | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 | fuzzy_below_threshold | 12 études, op. 8 | 85.5 |
| Alexander Scriabin |  | Etude Op. 8, No. 13 | 1 | fuzzy_gap_too_small | 12 études, op. 8 | 90.0 |
| Alexander Scriabin |  | Fragilite, Op.51 | 1 | exact_multiple_tied | Nuances: IV. Vivo (Poème ailé, op. 51 no. 3) |  |
| Alexander Scriabin |  | Sonata No. 2 | 1 | fuzzy_gap_too_small | Piano Sonata no. 2 in G-sharp minor, op. 19 "Sonata-Fantasy" | 90.0 |
| Carl Maria von Weber |  | Sonata No. 1, 2nd, 3rd and 4th movements | 1 | fuzzy_below_threshold | Konzert für Klarinette und Orchester Nr. 1 in f-Moll, op. 73: II. Adagio ma non troppo | 85.5 |
| Charles Gounod | Franz Liszt | Faust Waltz | 1 | fuzzy_below_threshold | Hymne à Sainte Cécile, S. 491 | 32.7 |
| Claude Debussy |  | "Feux d'artifice" from Book II | 1 | fuzzy_below_threshold | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé | 85.7 |
| Claude Debussy |  | "Images", Series I | 1 | fuzzy_gap_too_small | Images, L 122 | 90.0 |
| Claude Debussy |  | "Les collines d'Anacapri" from Preludes, Book I | 1 | fuzzy_gap_too_small | Préludes, Book 1: Les Collines d’Anacapri | 92.5 |
| Claude Debussy |  | "Ondine" from Book II | 1 | fuzzy_below_threshold | Suite bergamasque, L. 75, CD 82 : III. Clair de lune | 85.5 |

## 9. 输出文件

- out/work_map_maestro.csv：每个组合一行，主结果。
- out/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。
- out/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。
- out/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。
- out/work_acceptance_sample_maestro.csv：验收抽样。
- out/work_overrides_log.csv：作品层 overrides 的处理结果。
- 第二轮的结果备份在 V1/stage2_r2/，第一轮在 V1/stage2_r1/。

