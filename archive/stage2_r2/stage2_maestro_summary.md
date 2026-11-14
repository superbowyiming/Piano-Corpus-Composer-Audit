# 阶段 2（MAESTRO 作品层对齐）摘要：修订后的第二次运行

生成时间：2026-11-13 19:34。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。结果还没有经过人工验收，没有任何准确率数字。

## 0. 先看这几个数

MAESTRO 共 856 个（canonical_composer, canonical_title）组合，1,276 行。

| 类别 | 组合数 | 行数 |
|---|---|---|
| 自动接受（配到作品，不需要人工核对） | 679/856 (79.3%) | 1,050/1,276 (82.3%) |
| needs_review（需要人工核对） | 177/856 (20.7%) | 226/1,276 (17.7%) |
| 　其中：已经配到一个作品，等你确认 | 13 | 13 |
| 　其中：没有配到作品 | 164 | 213 |
| 由 work_overrides 决定 | 0 | 0 |

### 这次修改前后

| 项目 | 修改前（V1/stage2_r1） | 修改后 |
|---|---|---|
| 自动接受的组合 | 648 | 679 |
| 自动接受的行数 | 1003 | 1050 |
| 需要人工核对的组合 | 208 | 177 |
| 需要人工核对的行数 | 273 | 226 |
| match_method = collection_map | 0 | 26 |
| match_method = exact_catalog | 359 | 359 |
| match_method = exact_catalog_dedup | 257 | 257 |
| match_method = fuzzy | 28 | 36 |
| match_method = key_genre | 11 | 9 |
| match_method = none | 196 | 164 |
| match_method = original_work_of_arrangement | 5 | 5 |

### review_reason 的分布

一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数。

| review_reason | 含义 | 组合数 | 行数 |
|---|---|---|---|
| fuzzy_below_threshold | 模糊匹配第一名低于 90 | 66 | 79 |
| fuzzy_gap_too_small | 模糊匹配第一名够高，但比第二名只高不到 8 | 64 | 80 |
| key_genre_multiple | 没有作品号，体裁和调性一致的候选不止一个 | 16 | 26 |
| source_label_conflict | 标题自相矛盾：作品号和调性对不上，两种候选都列出，由你判断 | 14 | 23 |
| matched_work_comment_suggests_arrangement | 这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认） | 7 | 7 |
| original_work_of_arrangement | 改编行配到的作品上没有这位改编者，算作原作（已配上，待你确认） | 5 | 5 |
| exact_multiple_tied | 作品号一致的候选有多个，按规则仍然并列，没有硬选 | 4 | 5 |
| granularity_title_whole_matched_movement | 标题像整首，却配到了某个乐章（已配上，待确认） | 1 | 1 |

人工核对的文件：out/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 2 个，reject 2 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。

## 1. 这次修改的逐项结果

### 1.1 改编行必须有改编者（你的第 2 条）

规则：改编行不管经由哪一步配上，都检查改编者是否在所配作品（或它的上级）的 arranger 或 instrument arranger 关系里。不在的话，一律标 match_method = original_work_of_arrangement、is_arrangement = yes，并进人工核对。新增列 arranger_in_work_relations 记录检查结果。

- 改编行共 43 个组合。配到作品的 25 个里：改编者在作品上的 20 个，在上级作品上的 0 个，不在的 4 个，无法检查的 1 个（改编者在阶段 1 没有配到 MB 的人，记为 unknown，同样不自动接受）。后两类全部是 original_work_of_arrangement。
- 自动检查：自动接受的改编行里，改编者不在所配作品关系里的数量是 **0**（必须是 0）。
- 这条规则改判成 original_work_of_arrangement 的组合：5 个（见下面"全部改编行的现状"表）。其中上一轮不是这个状态、因这条规则才改变的：**0 个**。上一轮已经把"有改编者的作品"和"原作"分成两批来找，这几个当时就是 original_work_of_arrangement，没有被自动接受过。

你点名的四个，查到的实际情况（上一轮摘要第 3 节的表没有显示最终的匹配方式，容易看错，这次已改）：

| 组合 | 配到的作品 | 作品备注 | 改编者在作品关系里 | match_method | 需要核对 |
|---|---|---|---|---|---|
| Isaac Albéniz / Leopold Godowsky：Tango | España, seis hojas de álbum, op. 165: II. Tango | for piano, Godowsky version | yes | fuzzy | no |
| Johann Sebastian Bach / Egon Petri："Sheep May Safely Graze" | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |
| Johann Sebastian Bach / Egon Petri：Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |
| Mikhail Glinka / Mily Balakirev：Lark | The Lark | Balakirev's transcription for piano solo | yes | fuzzy | no |
| Robert Schumann / Franz Liszt：Widmung | Myrthen, op. 25: Nr. 1. Widmung |  | no | original_work_of_arrangement | yes |

Tango、Lark、Sheep May Safely Graze 配到的是 MB 里的改编版作品，名字和原作一样，区别在备注和 arranger 关系。Widmung 在上一轮就是 original_work_of_arrangement，没有被自动接受。

和上一轮相比，状态、方法或所配作品有变化的改编行：2 个。

| 组合 | 上一轮 | 这一轮 | 这一轮配到的作品 |
|---|---|---|---|
| Franz Schubert / Franz Liszt：Der Mueller und der Bach | none，核对=yes | fuzzy，核对=no | Der Müller und der Bach, S. 565 no. 2 |
| Franz Schubert / Franz Liszt：Gretchen am Spinnrade | none，核对=yes | fuzzy，核对=no | Gretchen am Spinnrade, S. 558 Nr. 8 |

全部改编行的现状：

| composer_main | arranger | 标题 | 配到的作品 | 备注 | 改编者在关系里 | match_method | 核对 |
|---|---|---|---|---|---|---|---|
| Charles Gounod | Franz Liszt | Faust Waltz |  |  |  | none | yes |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo |  |  |  | none | yes |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from A Midsummer Night's Dream |  |  |  | none | yes |
| Felix Mendelssohn | Sergei Rachmaninoff | Scherzo from Mendelssohn's "Midsummer Night's Dream" |  |  |  | none | yes |
| Camille Saint-Saëns | Franz Liszt | Danse Macabre S555/R240 | Danse macabre, S. 555, R. 240 | for piano, Liszt | yes | exact_catalog | no |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 15 (Horowitz edition) |  |  |  | none | yes |
| Franz Liszt | Vladimir Horowitz | Hungarian Rhapsody No. 2 (Horowitz Edition) |  |  |  | none | yes |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | yes | fuzzy | no |
| Franz Schubert | Franz Liszt | Die Forelle | Die Forelle, D. 550 |  | no | original_work_of_arrangement | yes |
| Franz Schubert | Franz Liszt | Fruelingsglaube, Die Junge Nonne |  |  |  | none | yes |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | yes | fuzzy | no |
| Franz Schubert | Franz Liszt | Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig |  |  |  | none | yes |
| Franz Schubert | Franz Liszt | Staendchen from Schwannengesang, R245/7 |  |  |  | none | yes |
| Franz Schubert | Franz Liszt | Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch" | Ständchen von Shakespeare, S. 558 Nr. 9 | for piano solo, Liszt | yes | exact_catalog_dedup | no |
| Franz Schubert | Leopold Godowsky | Moment Musical Op. 94 No. 3 in F-sharp Minor | 6 Moments musicaux for Piano, op. 94, D. 780: No. 3 | for violin and piano, Kreisler | no | original_work_of_arrangement | yes |
| Fritz Kreisler | Sergei Rachmaninoff | Liebesfreud | Liebesfreud, TN iii/5/2 (after Kreisler's Alt-Wiener Tanzweisen No.2) | for piano, Rachmaninoff | yes | fuzzy | no |
| Georges Bizet | Moritz Moszkowski | Chanson Boheme de l'Opera "Carmen" by Georges Bizet |  |  |  | none | yes |
| Isaac Albéniz | Leopold Godowsky | Tango | España, seis hojas de álbum, op. 165: II. Tango | for piano, Godowsky version | yes | fuzzy | no |
| Johann Sebastian Bach | Egon Petri | "Sheep May Safely Graze" | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |
| Johann Sebastian Bach | Egon Petri | Sheep May Safely Graze, from Bach's Birthday Cantata | Sheep May Safely Graze | arr. for piano, Egon Petri | yes | fuzzy | no |
| Johann Sebastian Bach | Ferruccio Busoni | "Wachet  auf, ruft uns die Stimme' BWV 645 | Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2 | for piano, Busoni | yes | exact_catalog | no |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne BWV1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor |  |  |  | none | yes |
| Johann Sebastian Bach | Ferruccio Busoni | Chaconne in D Minor, BWV 1004 | Chaconne, BWV 1004, BV B24 | for piano, Busoni | yes | exact_catalog | no |
| Johann Sebastian Bach | Ferruccio Busoni | Toccata in DMin. | Toccata und Fugue d-Moll, BWV 565, BV B 29 no. 2 | Busoni piano arrangement | yes | key_genre | no |
| Johann Sebastian Bach | Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | Preludes and Fugues by J. S. Bach, S. 462: No. 1 in A minor, BWV 543 | for piano, Liszt | yes | exact_catalog | no |
| Johann Sebastian Bach | Myra Hess | Jesu, Joy of Man’s Desiring, BWV 147 | Kantate, BWV 147 „Herz und Mund und Tat und Leben“ |  | unknown | original_work_of_arrangement | yes |
| Mikhail Glinka | Mily Balakirev | Lark | The Lark | Balakirev's transcription for piano solo | yes | fuzzy | no |
| Niccolò Paganini | Franz Liszt | Etude No. 6 in A Minor |  |  |  | none | yes |
| Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | The Flight of the Bunble-Bee | Flight of the Bumblebee, TN iii/9 | for piano solo, Rachmaninov | yes | fuzzy | no |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Andante Maestoso from "Nutcracker Suite" |  |  |  | none | yes |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Ballet Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Concert Suite from the Nutcracker | Klaviersuite aus “Nussknacker” | for piano, Pletnev | yes | fuzzy | no |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Intermezzo from "Nutcracker Suite" |  |  |  | none | yes |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | March from "Nutcracker Suite |  |  |  | none | yes |
| Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Nutcracker Suite |  |  |  | none | yes |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | fuzzy | no |
| Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Lullaby Op. 16, No. 1 | Lullaby, TN iii/14 (transcribed from Tchaikovsky's "Cradle Song", op. 16/1) |  | yes | exact_catalog | no |
| Richard Wagner | Franz Liszt | IsoldasLiebestod |  |  |  | none | yes |
| Richard Wagner | Franz Liszt | Isolde's Liebestod | Isoldens Liebestod, S. 447 | for piano; Liszt | yes | fuzzy | no |
| Robert Schumann | Franz Liszt | Widmung | Myrthen, op. 25: Nr. 1. Widmung |  | no | original_work_of_arrangement | yes |
| Nikolai Rimsky-Korsakov | György Cziffra | Flight of B.B. |  |  |  | none | yes |
| Sergei Rachmaninoff | Vyacheslav Gryaznov | Italian Polka | Polka italienne in E-flat major, TN ii/21 | for piano 4 hand | no | original_work_of_arrangement | yes |

### 1.2 按作品号的归属区分候选（你的第 3 条）

规则：候选作品名里带有"既不属于 composer_main、也不属于 arranger"的人的目录号，就排到后面；只要还有不带这种目录号的候选，就只在后者里选。归属：S.、R. 属于 Liszt，BV 属于 Busoni，D. 属于 Schubert，BWV 属于 Bach，Hob. 属于 Haydn，HWV 属于 Handel，K. 属于 Mozart 或 Scarlatti，L. 属于 Debussy 或 Scarlatti，M. 属于 Ravel，Sz. 属于 Bartók。Op. 和 WoO 不归任何人。这一步放在精确匹配去重、体裁调性匹配和模糊匹配之前，被排到后面的候选不算"第二名"。

注意：署名 "Franz Schubert / Franz Liszt" 的改编行里，Liszt 是改编者，S. 558 不算外人的目录号，这些行仍然配 Liszt 的改编版。只有单独署名 Schubert 的行才会避开 S. 558。

**我另外加的一条（你还没有确认，可以关掉）**：只避开外人的目录号还不够。例如单独署名 Schubert 的 "Gretchen am Spinnrade"，去掉 S. 558 之后，MB 里还有 5 个 D. 118 的条目（原作、Reger 配器版、Ljova 配器版等），它们名字略有不同，互相算"第二名"，仍然选不出来。所以加了一条：模糊匹配里，和第一名的目录号、编号完全相同的候选，当作同一个作品的重复条目或其他版本，不算第二名；再按你第 7 条的顺序（备注为空的优先、是否挂在 parts 结构里、录音数）在它们之间选一个，仍然并列就进人工核对。脚本开头的开关 SAME_CATALOG_IS_SAME_WORK 改成 False 就关掉。

靠这一条才配上作品的组合：7 个，全部列出。其中自动接受的 5 个，其余的因为作品备注不是空的（例如 "version from ..."），仍然在人工核对里等你确认。

| composer_main | arranger | MAESTRO 标题 | 配到的作品 | 作品备注 | 第一名 | 第二名 | 需要核对 |
|---|---|---|---|---|---|---|---|
| Claude Debussy |  | L'Isle Joyeuse | L’Isle joyeuse, L. 106, CD 109 | for piano | 100.0 | 56.2 | no |
| Claude Debussy |  | L'isle joyeuse | L’Isle joyeuse, L. 106, CD 109 | for piano | 100.0 | 56.2 | no |
| Franz Liszt |  | Au bord d'une source | Au bord d'une source, S. 160 no. 4 | version from Années de pèlerinage | 100.0 | 90.0 | yes |
| Franz Schubert |  | "Gretchen am Spinnrade" | Gretchen am Spinnrade, D. 118 |  | 100.0 | 90.0 | no |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | 97.9 | 85.5 | no |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | 100.0 | 85.5 | no |
| Mily Balakirev |  | Oriental Fantasy "Islamey" | “Islamey, Oriental Fantasy”, op. 18 | for solo piano, original version | 100.0 | 90.0 | yes |

从"差距不够"变为自动接受的组合：9 个，全部列出供抽查。"靠哪条规则"一列：collection_map 是 1.3 的合集对照表，fuzzy_same_catalog_dedup 是上面我加的那一条，其余是目录号归属。

| composer_main | arranger | MAESTRO 标题 | 现在配到的作品 | 作品备注 | 靠哪条规则 | 第一名 | 第二名 | 上一轮的第一名候选 |
|---|---|---|---|---|---|---|---|---|
| Claude Debussy |  | L'Isle Joyeuse | L’Isle joyeuse, L. 106, CD 109 | for piano | fuzzy_same_catalog_dedup | 100.0 | 56.2 | L’Isle joyeuse, L. 106, CD 109 |
| Claude Debussy |  | L'isle joyeuse | L’Isle joyeuse, L. 106, CD 109 | for piano | fuzzy_same_catalog_dedup | 100.0 | 56.2 | L’Isle joyeuse, L. 106, CD 109 |
| Franz Liszt |  | Mephisto Waltz No. 1 | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo | 目录号归属 | 100.0 | 90.0 | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” |
| Franz Liszt |  | Rhapsodie Espagnole | Rhapsodie espagnole, S. 254, R. 90 |  | 目录号归属 | 100.0 | 85.5 | Rhapsodie espagnole, S. 254, R. 90 |
| Franz Liszt |  | Transcendental Etude No. 4 "Mazeppa" | Études d’exécution transcendante, S. 139, R. 2b: IV. “Mazeppa” in D minor. Allegro |  | collection_map |  |  | Mazeppa, S. 138 |
| Franz Liszt |  | Transcendental Etude No. 4, "Mazeppa" | Études d’exécution transcendante, S. 139, R. 2b: IV. “Mazeppa” in D minor. Allegro |  | collection_map |  |  | Mazeppa, S. 138 |
| Franz Schubert |  | "Gretchen am Spinnrade" | Gretchen am Spinnrade, D. 118 |  | fuzzy_same_catalog_dedup | 100.0 | 90.0 | Gretchen am Spinnrade, D. 118 |
| Franz Schubert | Franz Liszt | Der Mueller und der Bach | Der Müller und der Bach, S. 565 no. 2 | for solo piano, Liszt | fuzzy_same_catalog_dedup | 97.9 | 85.5 | Der Müller und der Bach, S. 565 no. 2 |
| Franz Schubert | Franz Liszt | Gretchen am Spinnrade | Gretchen am Spinnrade, S. 558 Nr. 8 | for piano solo, Liszt | fuzzy_same_catalog_dedup | 100.0 | 85.5 | Gretchen am Spinnrade, S. 558 Nr. 8 |

上一轮自动接受、这一轮所配作品变了的组合：0 个。

没有。

上一轮自动接受、这一轮不再自动接受的组合：0 个。

没有。

### 1.3 合集名换成作品号（你的第 4 条）

对照表一共 3 条，只在标题没有作品号时使用：

| 规则 | 什么样的标题 | 换成 | 用这条规则配上的组合 |
|---|---|---|---|
| WTC I | 标题含 "WTC I" 或 "Well-Tempered Clavier Book I"，加调性 | Bach 的 BWV 846 到 869 里调性相同的那首 | 7 |
| WTC II | 标题含 "WTC II" 或 "Well-Tempered Clavier Book II"，加调性 | Bach 的 BWV 870 到 893 里调性相同的那首 | 6 |
| Transcendental Etude | 标题含 "Transcendental Etude No. N"（Liszt） | S. 139 的第 N 首 | 13 |

我发现的其他同类情况（**没有启用**，只统计了还没配上的组合里有多少个标题符合，等你决定）：

| 合集 | 可以换成 | 还没配上的组合里符合的 |
|---|---|---|
| Hungarian Rhapsody No. N（Liszt） | S. 244 的第 N 首 | 7 |
| Paganini Etude No. N（Liszt） | S. 141 的第 N 首 | 0 |
| Ballade No. N（Chopin） | Op. 23、38、47、52 | 1 |
| Scherzo No. N（Chopin） | Op. 20、31、39、54 | 2 |
| Preludes Book I / II（Debussy） | L. 117 / L. 123 的第 N 首 | 5 |
| Images Book I / II（Debussy） | L. 110 / L. 111 | 6 |
| Iberia Book N（Albéniz） | Iberia 第 N 册 | 4 |
| Sonata No. N，没有作品号（Beethoven、Mozart、Scriabin、Prokofiev 等） | 各作曲家的奏鸣曲编号对应的作品号 | 7 |
| Etudes-Tableaux（Rachmaninoff） | Op. 33 / Op. 39 | 1 |

说明：上面这些里，"Sonata No. N" 和 "Ballade No. N" 这类，数量最多的原因往往是 MB 里有多个同调同体裁的候选（key_genre_multiple），加对照表可以解决一部分，但每加一条都要一张编号对应表。

### 1.4 标题自相矛盾（你的第 5 条）

规则：标题里的作品号在候选池里找得到，但那个作品的调性和标题写的调性矛盾，标 source_label_conflict，不自动配。共 14 个组合。下表列出两种候选：按作品号找到的，和按调性找到的。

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

### 1.5 恰好 85.5 分的情况（你的第 6 条）

阈值保持"第一名 >= 90、比第二名高出 >= 8"。

- 没过线的组合里，第一名恰好是 85.5 分的有 **45** 个（没过线的一共 130 个）。
- 这 45 个里，分数来自 WRatio 而不是 token_sort_ratio 的有 45 个。
- 其中 45 个可以确认来自 WRatio 的"部分匹配"成分：标题和候选之间只要有一个词完全相同（例如 "in"、"sonata"），partial_token_set_ratio 就是 100 分，WRatio 再乘 0.9 和 0.95，正好是 85.5。
- 这些组合的 token_sort_ratio 实际只有 23.3 到 69.0 分（中位数 36.5）。
- 结论：85.5 分不代表相似，只代表有一个共同的词。同理，恰好 90.0 分往往是 partial_ratio 的 100 分乘 0.9，也就是标题整个是候选名字的一部分（或反过来）。阈值 90 正好卡在这两个台阶之间。

## 2. 单元测试和运行前检查

- 解析函数单元测试：70/70 通过（stage2_title_parser.py，测试不过脚本会停）。
- link_type 按（名字, 两端类型）查到并断言唯一：{'composer': 168, 'arranger': 293, 'instrument arranger': 282, 'orchestrator': 164, 'parts': 281}。
- 候选池：50 个人（作曲家和改编者），载入 56,966 个作品（含上级作品）。
- work_overrides：读到 0 条，应用 0 条。

## 3. 匹配方式的分布

| match_method | 组合数 | 行数 | 其中自动接受的组合 |
|---|---|---|---|
| exact_catalog | 359 | 532 | 359 |
| exact_catalog_dedup | 257 | 432 | 253 |
| none | 164 | 213 | 0 |
| fuzzy | 36 | 49 | 32 |
| collection_map | 26 | 35 | 26 |
| key_genre | 9 | 10 | 9 |
| original_work_of_arrangement | 5 | 5 | 0 |

- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。
- exact_catalog_dedup：作品号一致的候选有多个，按"目录号归属、粒度、comment、是否挂在 parts 结构里、录音数"选出一个。
- collection_map：用 1.3 的对照表把合集名换成作品号后配上。
- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。
- fuzzy：模糊兜底，第一名 >= 90 且比第二名高出 >= 8。
- original_work_of_arrangement：改编行配到的作品上没有改编者，算作原作，全部进人工核对。
- none：没有配到。

按行的类型：

| 行的类型 | 组合数 | 配到作品 | 自动接受 |
|---|---|---|---|
| single | 807 | 664 | 656 |
| arrangement | 43 | 25 | 20 |
| new_work_on_others_theme | 6 | 3 | 3 |

粒度和改编标记（配到作品的组合）：

| 项目 | 组合数 |
|---|---|
| granularity = part | 363 |
| granularity = whole | 328 |
| granularity = partial_movements | 1 |
| is_arrangement = yes | 26 |
| 　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A） | 1 |

## 4. 模糊兜底的分数

走到模糊兜底这一步的组合有 169 个。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。
"第二名"指另一个不同的作品：和第一名同名的重复条目、它的上级或下级、带外人目录号而被排到后面的候选，都不算第二名。

| 第一名分数 | 组合数 |
|---|---|
| 100 | 24 |
| 95-99.9 | 17 |
| 90-94.9 | 62 |
| 85-89.9 | 11 |
| 85.5（恰好） | 45 |
| 80-84.9 | 2 |
| 70-79.9 | 2 |
| <70 | 6 |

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
| Claude Debussy | Prelude No. 7, Book II, La terrasse des audiences du clair de lune | Préludes, Livre II, L. 123: VII. La terrasse des audiences du clair de lune. Lent | 95.2 | 91.8 | fuzzy_gap_too_small |
| Claude Debussy | Images, Book II, "Poissons d'or" | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or | 95.0 | 90.0 | fuzzy_gap_too_small |
| Franz Liszt | Hungarian Rhapsody | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 95.0 | 95.0 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto-Waltz No. 1 | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 95.0 | 87.8 | fuzzy_gap_too_small |

## 5. 自动检查

- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**0** 个（必须是 0）。
- 自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 每个组合只有一行结果，共 856 行；配到的作品数是 0 或 1 个。
- 连回 MAESTRO：maestro_aligned.csv 有 1,276 行，原表 1,276 行；year 列已改名为 performance_year。
- 配到的作品里有上级的 363 个，上级都取自 parts 关系的 entity0。

## 6. orchestrator 没进候选池的影响（只统计）

这些人里有 orchestrator 关系、且不在候选池里的作品：36 个，涉及 8 个人。没有配到作品的 164 个组合里，作曲家名下有这种作品的有 66 个。这只是上限。

## 7. 验收抽样（已重新抽）

从 679 个自动接受的组合里重新抽了 100 个（随机种子 20261113，按 match_method 分层，模糊匹配至少 15 个或全部）：

| match_method | 自动接受的组合 | 抽中 |
|---|---|---|
| collection_map | 26 | 4 |
| exact_catalog | 359 | 43 |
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
- 上一轮的结果备份在 V1/stage2_r1/。

