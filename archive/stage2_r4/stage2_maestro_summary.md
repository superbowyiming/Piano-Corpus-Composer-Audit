# 阶段 2（MAESTRO 作品层对齐）摘要：第四次运行（2026-11-14 第二次修订）

这次运行用的脚本：

| 脚本 | 修改时间 | SHA-256 前 8 位 |
|---|---|---|
| stage2_title_parser.py | 2026-11-14 19:53:25 | f2e77ccb |
| stage2_work_alignment.py | 2026-11-14 23:10:33 | bdfa722f |

单元测试：解析函数 84/84 条通过，合集规则自检 15/15 条通过。

生成时间：2026-11-14 23:12。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。结果还没有经过人工验收，没有任何准确率数字。

## 0. 先看这几个数

MAESTRO 共 856 个（canonical_composer, canonical_title）组合，1,276 行。

| 类别 | 组合数 | 行数 |
|---|---|---|
| 自动接受（配到作品，不需要人工核对） | 690/856 (80.6%) | 1,061/1,276 (83.2%) |
| needs_review（需要人工核对） | 166/856 (19.4%) | 215/1,276 (16.8%) |
| 　其中：已经配到一个作品，等你确认 | 15 | 15 |
| 　其中：没有配到作品 | 151 | 200 |
| 由 work_overrides 决定 | 0 | 0 |

### 这次修改前后（和第三轮比）

| 项目 | 第三轮（archive/stage2_r3） | 这一轮 |
|---|---|---|
| 自动接受的组合 | 688 | 690 |
| 自动接受的行数 | 1059 | 1061 |
| 需要人工核对的组合 | 168 | 166 |
| 需要人工核对的行数 | 217 | 215 |
| match_method = collection_map | 35 | 35 |
| match_method = exact_catalog | 359 | 376 |
| match_method = exact_catalog_dedup | 257 | 240 |
| match_method = fuzzy | 35 | 39 |
| match_method = key_genre | 9 | 9 |
| match_method = none | 155 | 151 |
| match_method = original_work_of_arrangement | 6 | 6 |

和第三轮相比，match_method、所配作品、是否核对或核对原因有变化的组合：28 个，全部列出。

| composer_main | arranger | MAESTRO 标题 | 行数 | 第三轮 | 这一轮 | 第三轮配到的作品 | 这一轮配到的作品 |
|---|---|---|---|---|---|---|---|
| Claude Debussy |  | "Images", Series I | 1 | none，核对=yes（fuzzy_gap_too_small） | none，核对=yes（fuzzy_below_threshold） |  |  |
| Claude Debussy |  | Images, Book I, "Reflets dans l'eau" | 1 | none，核对=yes（fuzzy_gap_too_small） | fuzzy，核对=no |  | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau |
| Claude Debussy |  | Images, Book II, "Poissons d'or" | 1 | none，核对=yes（fuzzy_gap_too_small） | fuzzy，核对=no |  | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or |
| Domenico Scarlatti |  | Sonata in A Major, K. 208 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Sonata in A major, K 208, L 238: Adagio e cantabile | Sonata in A major, K 208, L 238: Adagio e cantabile |
| Domenico Scarlatti |  | Sonata in D Minor, K. 213 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Sonata in D minor, K 213, L 108: Andante | Sonata in D minor, K 213, L 108: Andante |
| Franz Liszt |  | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | collection_map，核对=no | collection_map，核对=yes（title_suggests_arrangement） | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor |
| Franz Liszt |  | Mephisto-Waltz No. 1 | 1 | none，核对=yes（fuzzy_gap_too_small） | fuzzy，核对=no |  | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” |
| Franz Liszt |  | Tarantelle di Bravura, S. 386 | 1 | exact_catalog_dedup，核对=yes（matched_work_comment_suggests_arrangement） | exact_catalog_dedup，核对=yes（dedup_among_different_pieces; matched_work_comment_suggests_arrangement） | Tarantelle di bravura d’après la tarantelle de La muette de Portici, S. 386/1 | Tarantelle di bravura d’après la tarantelle de La muette de Portici, S. 386/1 |
| Frédéric Chopin |  | Ballade No. 1 in G Minor, Op. 23 | 10 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Ballade no. 1 in G minor, op. 23 | Ballade no. 1 in G minor, op. 23 |
| Frédéric Chopin |  | Etude Op. 10 No. 1 | 5 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Étude in C major, op. 10 no. 1: Allegro | Étude in C major, op. 10 no. 1: Allegro |
| Frédéric Chopin |  | Etude Op. 10 No. 12 | 4 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco |
| Frédéric Chopin |  | Etudes Op. 10 Nos. 8 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” | Étude in F major, op. 10 no. 8: Allegro |
| Frédéric Chopin |  | Etudes Op. 10 Nos. 9 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” | Étude in F minor, op. 10 no. 9: Allegro molto agitato |
| Frédéric Chopin |  | Nocturne Op. 27 No. 2 in D-flat Major | 2 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Nocturne no. 8 in D‐flat major, op. 27 no. 2: Lento sostenuto | Nocturne no. 8 in D‐flat major, op. 27 no. 2: Lento sostenuto |
| Frédéric Chopin |  | Nocturne Op. 55 No. 2 in E-flat Major | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento |
| Frédéric Chopin |  | Nocturne Op. 62, No. 2 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Nocturne no. 18 in E major, op. 62 no. 2: Lento | Nocturne no. 18 in E major, op. 62 no. 2: Lento |
| Frédéric Chopin |  | Nocturne in E-flat Major, Op. 55 No. 2 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento |
| Frédéric Chopin |  | Polonaise Op. 53 in A-flat Major | 2 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Polonaise in A‐flat major, op. 53 “Heroique” | Polonaise in A‐flat major, op. 53 “Heroique” |
| Isaac Albéniz |  | Evocacion from "Iberia" | 1 | none，核对=yes（fuzzy_gap_too_small） | none，核对=yes（fuzzy_below_threshold） |  |  |
| Isaac Albéniz |  | Iberia Book II | 1 | none，核对=yes（fuzzy_gap_too_small） | none，核对=yes（fuzzy_below_threshold） |  |  |
| Isaac Albéniz |  | Iberia, Evocation, Triana | 2 | none，核对=yes（fuzzy_gap_too_small） | none，核对=yes（fuzzy_below_threshold） |  |  |
| Isaac Albéniz |  | Triana from 'Iberia' | 1 | none，核对=yes（fuzzy_gap_too_small） | none，核对=yes（fuzzy_below_threshold） |  |  |
| Johann Sebastian Bach |  | English Suite No. 2  in A Minor, BWV 807, I. Prelude | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Englische Suite Nr. 2 a-Moll, BWV 807: I. Prélude | Englische Suite Nr. 2 a-Moll, BWV 807: I. Prélude |
| Johann Sebastian Bach |  | Toccata in C Minor, BWV 911 | 2 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Toccata in C minor, BWV 911 | Toccata in C minor, BWV 911 |
| Ludwig van Beethoven |  | Sonata No. 28 in A Major, Op. 101 (Complete) | 3 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Sonata for Piano no. 28 in A major, op. 101 | Sonata for Piano no. 28 in A major, op. 101 |
| Ludwig van Beethoven |  | Sonata Op. 101 | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Sonata for Piano no. 28 in A major, op. 101 | Sonata for Piano no. 28 in A major, op. 101 |
| Mily Balakirev |  | Islamey | 1 | none，核对=yes（fuzzy_gap_too_small） | fuzzy，核对=yes（matched_work_comment_suggests_arrangement） |  | Oriental Fantasy, op. 18 “Islamey” |
| Wolfgang Amadeus Mozart |  | Sonata in B-flat Major, K. 570, 1st mov. | 1 | exact_catalog_dedup，核对=no | exact_catalog，核对=no | Sonata for Piano no. 17 in B-flat major, K. 570: I. Allegro | Sonata for Piano no. 17 in B-flat major, K. 570: I. Allegro |

- 第三轮自动接受、这一轮不再自动接受的：1 个（Hungarian Rhapsody No. 13 (arr. Volodos)）。
- 第三轮自动接受、这一轮所配作品变了的：2 个（Etudes Op. 10 Nos. 8；Etudes Op. 10 Nos. 9）。

### review_reason 的分布

一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数。

| review_reason | 含义 | 组合数 | 行数 |
|---|---|---|---|
| fuzzy_below_threshold | 模糊匹配第一名低于 90 | 68 | 82 |
| fuzzy_gap_too_small | 模糊匹配第一名够高，但比第二名只高不到 8 | 50 | 65 |
| source_label_conflict | 标题自相矛盾：作品号和调性对不上，两种候选都列出，由你判断 | 14 | 23 |
| key_genre_multiple | 没有作品号，体裁和调性一致的候选不止一个 | 14 | 24 |
| matched_work_comment_suggests_arrangement | 这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认） | 7 | 7 |
| original_work_of_arrangement | 改编行配到的作品上没有这位改编者，算作原作（已配上，待你确认） | 6 | 6 |
| exact_multiple_tied | 作品号一致的候选有多个，按规则仍然并列，没有硬选 | 4 | 5 |
| title_suggests_arrangement | 单个作曲家的行，标题里写着 arr. / arranged / transcription / transcribed（已配上，待确认） | 1 | 1 |
| dedup_among_different_pieces | 作品号一致的候选不是同一首（编号或调性不同），却选了其中一首（已配上，待确认） | 1 | 1 |
| only_other_arrangement_found | 改编行退回原作时，只找到别人的改编版，没有可退回的原作（没有配） | 1 | 1 |
| granularity_title_whole_matched_movement | 标题像整首，却配到了某个乐章（已配上，待确认） | 1 | 1 |

人工核对的文件：out/stage2_work/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 2 个，reject 2 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。

## 1. 这次修改的逐项结果

### 1.1 Chopin "Etudes Op. 10 Nos. 8 / Nos. 9"：查清原因并修正（你的第 1 条）

下面用第三轮的读法和第三轮的去重顺序重现了当时的过程，列出全部"作品号一致"的候选和它们的去向。

**Etudes Op. 10 Nos. 8**（1 行）

- 第三轮的读法：作品号 [('op', '10')]，编号 没有读到。当时的解析函数不认识复数写法 "Nos."，所以 "Nos. 8" 里的 8 被漏掉了。
- 因此 Chopin 名下所有带 op. 10 的作品都算"作品号一致"，共 18 个，全部列在下表。
- 去掉"上级也在候选里"的条目后剩 6 个，再按第 7 条的顺序排：备注为空（或只写 for piano 之类）的优先，挂在 parts 结构里的优先，录音数多的优先。
- 第一名是 Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire”（备注为空，挂在 parts 结构里，录音 2 个）；第二名是 Études, op. 10（备注为空，挂在 parts 结构里，录音 0 个）。前两项相同，第一名录音数多，所以选了第一名。
- 选中的作品是芭蕾 Chopiniana 里的一段，MB 里挂着 Chopin 的 composer 关系，所以在 Chopin 的候选池里；它上面挂着的别人的改编关系：Дмитрий Рогаль-Левицкий（arranger）。
- 这一轮：标题读到编号 8；match_method = exact_catalog，配到 Étude in F major, op. 10 no. 8: Allegro，编号检查 = agree，需要核对 = no。

| 第三轮的去向 | 候选作品 | 备注 | 上级作品 | 作品名里的编号 | 调性 | 备注算原作 | 在 parts 结构里 | 录音数 | 别人的改编关系 |
|---|---|---|---|---|---|---|---|---|---|
| 排第 1，被选中 | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” |  | Chopiniana | 1；12 |  | 是 | 是 | 2 | Дмитрий Рогаль-Левицкий（arranger） |
| 排第 2 | Études, op. 10 |  |  | （没有） |  | 是 | 是 | 0 | （没有） |
| 排第 3 | Étude in E major, op. 10 no. 3: Lento ma non troppo | catch‐all for arrangements |  | 3 | e major | 否 | 否 | 19 | （没有） |
| 排第 4 | Étude in E‐flat minor, op. 10 no. 6 | for cello and piano, Glazunov |  | 6 | e flat minor | 否 | 否 | 4 | Александр Константинович Глазунов（arranger） |
| 排第 5 | Étude in C‐sharp minor, op. 10 no. 4: Presto | catch‐all for arrangements |  | 4 | c sharp minor | 否 | 否 | 2 | （没有） |
| 排第 6 | Étude in A minor, op. 10 no. 2: Allegro | catch‐all for arrangements |  | 2 | a minor | 否 | 否 | 1 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in A minor, op. 10 no. 2: Allegro |  | Études, op. 10 | 2 | a minor | 是 | 是 | 127 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in A‐flat major, op. 10 no. 10: Vivace assai |  | Études, op. 10 | 10 | a flat major | 是 | 是 | 124 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C major, op. 10 no. 1: Allegro |  | Études, op. 10 | 1 | c major | 是 | 是 | 156 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C major, op. 10 no. 7: Vivace |  | Études, op. 10 | 7 | c major | 是 | 是 | 103 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco |  | Études, op. 10 | 12 | c minor | 是 | 是 | 316 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C‐sharp minor, op. 10 no. 4: Presto |  | Études, op. 10 | 4 | c sharp minor | 是 | 是 | 182 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E major, op. 10 no. 3: Lento ma non troppo |  | Études, op. 10 | 3 | e major | 是 | 是 | 374 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E‐flat major, op. 10 no. 11: Allegretto |  | Études, op. 10 | 11 | e flat major | 是 | 是 | 102 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E‐flat minor, op. 10 no. 6: Andante, con molto espressione |  | Études, op. 10 | 6 | e flat minor | 是 | 是 | 132 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in F major, op. 10 no. 8: Allegro |  | Études, op. 10 | 8 | f major | 是 | 是 | 141 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in F minor, op. 10 no. 9: Allegro molto agitato |  | Études, op. 10 | 9 | f minor | 是 | 是 | 107 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in G‐flat major, op. 10 no. 5 “Black Keys”: Vivace |  | Études, op. 10 | 5 | g flat major | 是 | 是 | 224 | （没有） |

**Etudes Op. 10 Nos. 9**（1 行）

- 第三轮的读法：作品号 [('op', '10')]，编号 没有读到。当时的解析函数不认识复数写法 "Nos."，所以 "Nos. 9" 里的 9 被漏掉了。
- 因此 Chopin 名下所有带 op. 10 的作品都算"作品号一致"，共 18 个，全部列在下表。
- 去掉"上级也在候选里"的条目后剩 6 个，再按第 7 条的顺序排：备注为空（或只写 for piano 之类）的优先，挂在 parts 结构里的优先，录音数多的优先。
- 第一名是 Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire”（备注为空，挂在 parts 结构里，录音 2 个）；第二名是 Études, op. 10（备注为空，挂在 parts 结构里，录音 0 个）。前两项相同，第一名录音数多，所以选了第一名。
- 选中的作品是芭蕾 Chopiniana 里的一段，MB 里挂着 Chopin 的 composer 关系，所以在 Chopin 的候选池里；它上面挂着的别人的改编关系：Дмитрий Рогаль-Левицкий（arranger）。
- 这一轮：标题读到编号 9；match_method = exact_catalog，配到 Étude in F minor, op. 10 no. 9: Allegro molto agitato，编号检查 = agree，需要核对 = no。

| 第三轮的去向 | 候选作品 | 备注 | 上级作品 | 作品名里的编号 | 调性 | 备注算原作 | 在 parts 结构里 | 录音数 | 别人的改编关系 |
|---|---|---|---|---|---|---|---|---|---|
| 排第 1，被选中 | Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire” |  | Chopiniana | 1；12 |  | 是 | 是 | 2 | Дмитрий Рогаль-Левицкий（arranger） |
| 排第 2 | Études, op. 10 |  |  | （没有） |  | 是 | 是 | 0 | （没有） |
| 排第 3 | Étude in E major, op. 10 no. 3: Lento ma non troppo | catch‐all for arrangements |  | 3 | e major | 否 | 否 | 19 | （没有） |
| 排第 4 | Étude in E‐flat minor, op. 10 no. 6 | for cello and piano, Glazunov |  | 6 | e flat minor | 否 | 否 | 4 | Александр Константинович Глазунов（arranger） |
| 排第 5 | Étude in C‐sharp minor, op. 10 no. 4: Presto | catch‐all for arrangements |  | 4 | c sharp minor | 否 | 否 | 2 | （没有） |
| 排第 6 | Étude in A minor, op. 10 no. 2: Allegro | catch‐all for arrangements |  | 2 | a minor | 否 | 否 | 1 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in A minor, op. 10 no. 2: Allegro |  | Études, op. 10 | 2 | a minor | 是 | 是 | 127 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in A‐flat major, op. 10 no. 10: Vivace assai |  | Études, op. 10 | 10 | a flat major | 是 | 是 | 124 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C major, op. 10 no. 1: Allegro |  | Études, op. 10 | 1 | c major | 是 | 是 | 156 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C major, op. 10 no. 7: Vivace |  | Études, op. 10 | 7 | c major | 是 | 是 | 103 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco |  | Études, op. 10 | 12 | c minor | 是 | 是 | 316 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in C‐sharp minor, op. 10 no. 4: Presto |  | Études, op. 10 | 4 | c sharp minor | 是 | 是 | 182 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E major, op. 10 no. 3: Lento ma non troppo |  | Études, op. 10 | 3 | e major | 是 | 是 | 374 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E‐flat major, op. 10 no. 11: Allegretto |  | Études, op. 10 | 11 | e flat major | 是 | 是 | 102 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in E‐flat minor, op. 10 no. 6: Andante, con molto espressione |  | Études, op. 10 | 6 | e flat minor | 是 | 是 | 132 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in F major, op. 10 no. 8: Allegro |  | Études, op. 10 | 8 | f major | 是 | 是 | 141 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in F minor, op. 10 no. 9: Allegro molto agitato |  | Études, op. 10 | 9 | f minor | 是 | 是 | 107 | （没有） |
| 去掉：它的上级（Études, op. 10）也在候选里 | Étude in G‐flat major, op. 10 no. 5 “Black Keys”: Vivace |  | Études, op. 10 | 5 | g flat major | 是 | 是 | 224 | （没有） |

修正：解析函数现在认识复数写法 "Nos."。只有一个编号的（"Nos. 8"）按 "No. 8" 读；列了几首的（"Nos. 4 & 5"、"Nos. 1-5"、"Nos. 2, 4 and 5"）把这几首记在 parsed_listed 列，并按你定的"部分乐章"同样处理：配整套，granularity = partial_movements。解析函数为此新增 14 条单元测试。

标题里有 "Nos." 的组合一共 8 个，这一轮的结果：

| composer_main | MAESTRO 标题 | 行数 | 读到的编号 | 列出的几首 | match_method | 配到的作品 | 粒度 | 核对 | 原因 | 第三轮 match_method | 第三轮自动接受 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Alexander Scriabin | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 | 1 | 5; 11; 12 | none | （没有配） |  | yes | fuzzy_below_threshold | none | 否 |
| Alexander Scriabin | Etude Op. 42, Nos. 4 & 5 | 1 |  | 4; 5 | exact_catalog | 8 Études, op. 42 | partial_movements | no |  | exact_catalog | 是 |
| Frédéric Chopin | Etudes Op. 10 Nos. 8 | 1 | 8 |  | exact_catalog | Étude in F major, op. 10 no. 8: Allegro | part | no |  | exact_catalog_dedup | 是 |
| Frédéric Chopin | Etudes Op. 10 Nos. 9 | 1 | 9 |  | exact_catalog | Étude in F minor, op. 10 no. 9: Allegro molto agitato | part | no |  | exact_catalog_dedup | 是 |
| Frédéric Chopin | Etudes Op. 25 Nos. 1-5 | 1 |  | 1; 2; 3; 4; 5 | exact_catalog_dedup | Études, op. 25 | partial_movements | no |  | exact_catalog_dedup | 是 |
| Frédéric Chopin | Two Preludes from Op. 28, Nos. 15 and 24 | 2 |  | 15; 24 | exact_catalog_dedup | 24 Préludes pour le piano, op. 28 | partial_movements | no |  | exact_catalog_dedup | 是 |
| Robert Schumann | Romances Op. 28, Nos. 2 and 3 | 2 |  | 2; 3 | exact_catalog | Drei Romanzen für Pianoforte, op. 28 | partial_movements | no |  | exact_catalog | 是 |
| Sergei Rachmaninoff | Preludes Op. 23, Nos. 2, 4 and 5 | 1 |  | 2; 4; 5 | exact_catalog_dedup | 10 Preludes, op. 23 | partial_movements | no |  | exact_catalog_dedup | 是 |

### 1.2 编号检查（你的第 2 条）

规则：标题里读到编号（No.、Nos.、Nr.、#、罗马数字序号）时，所配作品的名字里也必须有相同的编号；作品名里有几个编号的，等于其中一个就算一致。不一致的不自动接受，review_reason = number_mismatch。作品名里完全没有编号的不算矛盾，单独列出。新增列：title_numbers、work_numbers、number_check。

| 配到作品的组合里 | 组合数 |
|---|---|
| 标题没有编号，不检查 | 358 |
| 一致 | 341 |
| 作品名里没有编号（不算矛盾） | 6 |
| 不一致（number_mismatch） | 0 |

- 自动检查：自动接受的组合里编号不一致的：**0** 个（必须是 0）。

编号不一致的全部组合（0 个）：

没有。

作品名里没有编号的全部组合（6 个，不算矛盾，只列出）：

| composer_main | MAESTRO 标题 | 行数 | 标题的编号 | 所配作品 | match_method | 粒度 | 核对 |
|---|---|---|---|---|---|---|---|
| Alexander Scriabin | Etude Op. 42, Nos. 4 & 5 | 1 | 4; 5 | 8 Études, op. 42 | exact_catalog | partial_movements | no |
| Edvard Grieg | Lyric Piece in A Minor, “Waltz,” Op. 12 No. 2 | 1 | 2 | Lyriske stykker, hefte I, op. 12: 2. Vals | exact_catalog | part | no |
| Frédéric Chopin | Etudes Op. 25 Nos. 1-5 | 1 | 1; 2; 3; 4; 5 | Études, op. 25 | exact_catalog_dedup | partial_movements | no |
| Frédéric Chopin | Two Preludes from Op. 28, Nos. 15 and 24 | 2 | 15; 24 | 24 Préludes pour le piano, op. 28 | exact_catalog_dedup | partial_movements | no |
| Robert Schumann | Romances Op. 28, Nos. 2 and 3 | 2 | 2; 3 | Drei Romanzen für Pianoforte, op. 28 | exact_catalog | partial_movements | no |
| Sergei Rachmaninoff | Preludes Op. 23, Nos. 2, 4 and 5 | 1 | 2; 4; 5 | 10 Preludes, op. 23 | exact_catalog_dedup | partial_movements | no |

标题里 "No"、"Nos"、"Nr"、"#" 后面跟着数字，但解析函数没读出编号的组合（不管有没有配上）：0 个。

### 1.3 去重只能在同一首曲子的多个条目之间（你的第 3 条）

规则：作品号一致、要去重的候选里，如果有两个候选编号完全不重合，或者调性矛盾（等音写法除外），说明它们不是同一首。这时选中的是整套合集（有下级作品的上级作品）可以保留；选中的是其中某一首就不自动接受，review_reason = dedup_among_different_pieces。这条检查用在精确匹配（含合集对照表）的去重上。

因此不自动接受的组合（1 个，全部列出）：

| composer_main | MAESTRO 标题 | 行数 | 选中的作品 | 去重候选里出现的编号 | match_method | 第三轮 match_method | 第三轮自动接受 |
|---|---|---|---|---|---|---|---|
| Franz Liszt | Tarantelle di Bravura, S. 386 | 1 | Tarantelle di bravura d’après la tarantelle de La muette de Portici, S. 386/1 | 1；2 | exact_catalog_dedup | exact_catalog_dedup | 否 |

候选不是同一首、但选中的是整套合集而保留的组合：23 个（3 Etudes, Op. 65 → 3 Études, op. 65；Prelude and Nocturne for Left Hand, Op. 9 → Prelude and Nocturne for the Left Hand, op. 9；Images Book 1 (Complete), L 110 → Images, Livre 1, L. 110, CD 105；Preludes, Book II, L 123 (Complete) → Préludes, Livre II, L. 123；12 Etudes, Op. 25 → Études, op. 25；24 Preludes, Op. 28 → 24 Préludes pour le piano, op. 28；Complete Etudes, Opus 25 → Études, op. 25；Etudes Op. 25 Nos. 1-5 → Études, op. 25；Preludes, Op.28 → 24 Préludes pour le piano, op. 28；Two Preludes from Op. 28, Nos. 15 and 24 → 24 Préludes pour le piano, op. 28；Chromatic Fantasy and Fugue in D Minor, BWV 903 → Chromatische Fantasie und Fuge d-Moll, BWV 903；Overture in the French Style in B Minor, BWV 831 → Ouvertüre nach französischer Art h-Moll, BWV 831；Jesu, Joy of Man’s Desiring, BWV 147 → Kantate, BWV 147 „Herz und Mund und Tat und Leben“；The Seasons, Op. 37a (Selections) → The Seasons, op. 37a；ABEGG Op. 1 → Variations on the name "Abegg", op. 1；ABEGG Variations Op. 1 → Variations on the name "Abegg", op. 1；ABEGG Variations, Op. 1 → Variations on the name "Abegg", op. 1；Symphonic Etudes Op. 13 → Symphonische Etüden, op. 13: Anhang；Symphonic Etudes Op. 13 (with Posthumous variations) → Symphonische Etüden, op. 13: Anhang；Symphonic Etudes, Op. 13 → Symphonische Etüden, op. 13: Anhang；Symphonic Etudes, Op. 13 (with Posthumous Etudes) → Symphonische Etüden, op. 13: Anhang；Etudes-Tableaux Op. 33 → Études-tableaux, op. 33；Preludes Op. 23, Nos. 2, 4 and 5 → 10 Preludes, op. 23）。

### 1.4 别人的改编版排到后面（你的第 4 条）

规则：非改编行在去重和模糊匹配时，挂着"不是 composer_main 的人"的 arranger 或 instrument arranger 关系的作品排到后面，只要还有不挂这种关系的候选就只在后者里选（被排到后面的不算模糊匹配的第二名）。最后仍然配到这种作品的，不自动接受，review_reason = matched_work_has_other_arranger。新增列 work_other_arrangers。

因为这条规则结果改变的组合（24 个，全部列出；"不排到后面时"是同一次运行里关掉这条规则的结果）：

| composer_main | MAESTRO 标题 | 不排到后面时 | 那个作品上别人的改编关系 | 排到后面以后 | 最终 match_method | 核对 | 原因 |
|---|---|---|---|---|---|---|---|
| Claude Debussy | "Images", Series I | （不配），none（fuzzy_gap_too_small） |  | （不配），none（fuzzy_below_threshold） | none | yes | fuzzy_below_threshold |
| Claude Debussy | Images, Book I, "Reflets dans l'eau" | （不配），none（fuzzy_gap_too_small） |  | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau，fuzzy | fuzzy | no |  |
| Claude Debussy | Images, Book II, "Poissons d'or" | （不配），none（fuzzy_gap_too_small） |  | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or，fuzzy | fuzzy | no |  |
| Domenico Scarlatti | Sonata in A Major, K. 208 | Sonata in A major, K 208, L 238: Adagio e cantabile，exact_catalog_dedup | （没有） | Sonata in A major, K 208, L 238: Adagio e cantabile，exact_catalog | exact_catalog | no |  |
| Domenico Scarlatti | Sonata in D Minor, K. 213 | Sonata in D minor, K 213, L 108: Andante，exact_catalog_dedup | （没有） | Sonata in D minor, K 213, L 108: Andante，exact_catalog | exact_catalog | no |  |
| Franz Liszt | Mephisto-Waltz No. 1 | （不配），none（fuzzy_gap_too_small） |  | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke”（备注：for piano solo），fuzzy | fuzzy | no |  |
| Frédéric Chopin | Ballade No. 1 in G Minor, Op. 23 | Ballade no. 1 in G minor, op. 23，exact_catalog_dedup | （没有） | Ballade no. 1 in G minor, op. 23，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Etude Op. 10 No. 1 | Étude in C major, op. 10 no. 1: Allegro，exact_catalog_dedup | （没有） | Étude in C major, op. 10 no. 1: Allegro，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Etude Op. 10 No. 12 | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco，exact_catalog_dedup | （没有） | Étude in C minor, op. 10 no. 12 “Revolutionary”: Allegro con fuoco，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Nocturne Op. 27 No. 2 in D-flat Major | Nocturne no. 8 in D‐flat major, op. 27 no. 2: Lento sostenuto，exact_catalog_dedup | （没有） | Nocturne no. 8 in D‐flat major, op. 27 no. 2: Lento sostenuto，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Nocturne Op. 55 No. 2 in E-flat Major | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento，exact_catalog_dedup | （没有） | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Nocturne Op. 62, No. 2 | Nocturne no. 18 in E major, op. 62 no. 2: Lento，exact_catalog_dedup | （没有） | Nocturne no. 18 in E major, op. 62 no. 2: Lento，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Nocturne in E-flat Major, Op. 55 No. 2 | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento，exact_catalog_dedup | （没有） | Nocturne no. 16 in E‐flat major, op. 55 no. 2: Lento，exact_catalog | exact_catalog | no |  |
| Frédéric Chopin | Polonaise Op. 53 in A-flat Major | Polonaise in A‐flat major, op. 53 “Heroique”，exact_catalog_dedup | （没有） | Polonaise in A‐flat major, op. 53 “Heroique”，exact_catalog | exact_catalog | no |  |
| Isaac Albéniz | Evocacion from "Iberia" | （不配），none（fuzzy_gap_too_small） |  | （不配），none（fuzzy_below_threshold） | none | yes | fuzzy_below_threshold |
| Isaac Albéniz | Iberia Book II | （不配），none（fuzzy_gap_too_small） |  | （不配），none（fuzzy_below_threshold） | none | yes | fuzzy_below_threshold |
| Isaac Albéniz | Iberia, Evocation, Triana | （不配），none（fuzzy_gap_too_small） |  | （不配），none（fuzzy_below_threshold） | none | yes | fuzzy_below_threshold |
| Isaac Albéniz | Triana from 'Iberia' | （不配），none（fuzzy_gap_too_small） |  | （不配），none（fuzzy_below_threshold） | none | yes | fuzzy_below_threshold |
| Johann Sebastian Bach | English Suite No. 2  in A Minor, BWV 807, I. Prelude | Englische Suite Nr. 2 a-Moll, BWV 807: I. Prélude，exact_catalog_dedup | （没有） | Englische Suite Nr. 2 a-Moll, BWV 807: I. Prélude，exact_catalog | exact_catalog | no |  |
| Johann Sebastian Bach | Toccata in C Minor, BWV 911 | Toccata in C minor, BWV 911，exact_catalog_dedup | （没有） | Toccata in C minor, BWV 911，exact_catalog | exact_catalog | no |  |
| Ludwig van Beethoven | Sonata No. 28 in A Major, Op. 101 (Complete) | Sonata for Piano no. 28 in A major, op. 101，exact_catalog_dedup | （没有） | Sonata for Piano no. 28 in A major, op. 101，exact_catalog | exact_catalog | no |  |
| Ludwig van Beethoven | Sonata Op. 101 | Sonata for Piano no. 28 in A major, op. 101，exact_catalog_dedup | （没有） | Sonata for Piano no. 28 in A major, op. 101，exact_catalog | exact_catalog | no |  |
| Mily Balakirev | Islamey | （不配），none（fuzzy_gap_too_small） |  | Oriental Fantasy, op. 18 “Islamey”（备注：orchestrated by Lyapunov），fuzzy | fuzzy | yes | matched_work_comment_suggests_arrangement |
| Wolfgang Amadeus Mozart | Sonata in B-flat Major, K. 570, 1st mov. | Sonata for Piano no. 17 in B-flat major, K. 570: I. Allegro，exact_catalog_dedup | （没有） | Sonata for Piano no. 17 in B-flat major, K. 570: I. Allegro，exact_catalog | exact_catalog | no |  |

最后仍然配到别人改编版的组合（0 个）：没有。

- 自动检查：自动接受的非改编行里，所配作品挂着别人改编关系的：**0** 个（必须是 0）。

### 1.5 标题写着改编的单个作曲家行（你的第 5 条）

规则：单个作曲家的行（canonical_composer 里没有 " / "），标题里写着 arr.、arranged、transcription、transcribed（不分大小写）的，照常配作品，但标 is_arrangement = yes，不自动接受，review_reason = title_suggests_arrangement。

命中的全部组合（1 个）：

| composer_main | MAESTRO 标题 | 行数 | match_method | 配到的作品 | 作品备注 | 第三轮 match_method | 第三轮自动接受 |
|---|---|---|---|---|---|---|---|
| Franz Liszt | Hungarian Rhapsody No. 13 (arr. Volodos) | 1 | collection_map | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 13 in A minor |  | collection_map | 是 |

标题里有 edition、version 的单个作曲家行，只统计、不改结果（2 个）。另外我把 "arrangement" 也放进了这张表：它不在你的词表里，所以也只列出、不改结果，要不要算进第 5 条由你决定。

| composer_main | MAESTRO 标题 | 行数 | match_method | 配到的作品 | 核对 | 原因 |
|---|---|---|---|---|---|---|
| César Franck | Prelude, Fugue et Variation, Op. 18, Arrangement Delle Vigne | 1 | exact_catalog_dedup | Prélude, Fugue et Variation, op. 18, FWV 30, CFF 30b | yes | matched_work_comment_suggests_arrangement |
| Robert Schumann | Kreisleriana, Op. 16 (1st edition) (Complete) | 1 | exact_catalog_dedup | Kreisleriana, op. 16 | no |  |

### 1.6 Mendelssohn / Rachmaninoff "Scherzo from A Midsummer Night's Dream" 为什么第三轮反而配上了（你的第 6 条）

| 批次 | 候选范围 | 结果 | 第一名 | 第二名（不同的作品） | 原因 |
|---|---|---|---|---|---|
| 第一批 | 挂着 Rachmaninoff 改编关系的 Mendelssohn 作品 | 没配上 | Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61)（85.5 分） | （没有） | fuzzy_below_threshold |
| 第二批（第二轮的做法） | 其余 Mendelssohn 作品，不排除别人的改编版 | 没配上 | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace（100.0 分） | Scherzo from A Midsummer Night's Dream, op. 61（100.0 分；别人的改编关系：Isidor Philipp（arranger）） | fuzzy_gap_too_small |
| 第二批（第三轮起的做法） | 其余 Mendelssohn 作品，排除挂着别人改编关系的 | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace | Ein Sommernachtstraum, op. 61: 1. Scherzo. Allegro vivace（100.0 分） | Ein Sommernachtstraum, op. 21 (op. 61 no. 1): Ouvertüre（90.0 分；别人的改编关系：（没有）） | 过线 |

原因：
- 改编行分两批找。第一批找不到时找第二批（当作原作）。第二轮的代码里，第二批也没配上时，保留的是第一批的结果，所以第二轮摘要显示的原因来自第一批。
- 第一批的结果是 fuzzy_below_threshold（第一名 85.5 分），这就是第二轮记录的原因。
- 第二轮的第二批：第一名 100.0 分，第二名是 Scherzo from A Midsummer Night's Dream, op. 61（100.0 分），差距 0.0，结果 fuzzy_gap_too_small。这个第二名上挂着别人的改编关系：Isidor Philipp（arranger）。
- 第三轮起第二批排除了挂着别人改编关系的作品，这个第二名不再是候选。新的第二名是 Ein Sommernachtstraum, op. 21 (op. 61 no. 1): Ouvertüre（90.0 分），差距 10.0，结果 过线。
- 所以排除别人的改编版没有让任何候选的分数变高，它去掉的是和第一名分数接近的那个第二名，差距因此够了。配到的是原作，按第 3 条决定标 original_work_of_arrangement，进人工核对。
- 按你的要求，没有为它加规则。

### 1.7 全部列出：自动接受的 collection_map、key_genre、fuzzy

一共 78 个组合：collection_map 34 个，key_genre 9 个，fuzzy 35 个。"规则或依据"一列：collection_map 写 collection_rule，其余写 match_basis（fuzzy_same_catalog_dedup 是同目录号规则，空白表示没有特别依据）。

| composer_main | arranger | MAESTRO 标题 | 行数 | match_method | 配到的作品 | 作品备注 | 上级作品 | 规则或依据 | 第一名 | 第二名 | 第三轮 match_method | 第三轮自动接受 |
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
| Claude Debussy |  | Images, Book I, "Reflets dans l'eau" | 1 | fuzzy | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau |  | Images, Livre 1, L. 110, CD 105 |  | 95.5 | 85.5 | none | 否 |
| Claude Debussy |  | Images, Book II, "Poissons d'or" | 1 | fuzzy | Images, Livre 2, L. 111, CD 120 : No. 3. Poissons d’or |  | Images, Livre 2, L. 111, CD 120 |  | 95.0 | 85.5 | none | 否 |
| Claude Debussy |  | Jardins sous la pluie from Estampes | 1 | fuzzy | Estampes, L. 100: III. Jardins sous la pluie. Net et vif | for piano | Estampes, L. 100, CD 108 |  | 95.0 | 85.5 | fuzzy | 是 |
| Claude Debussy |  | L'Isle Joyeuse | 1 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 55.4 | fuzzy | 是 |
| Claude Debussy |  | L'isle joyeuse | 4 | fuzzy | L’Isle joyeuse, L. 106, CD 109 | for piano |  | fuzzy_same_catalog_dedup | 100.0 | 55.4 | fuzzy | 是 |
| César Franck |  | Prelude, Choral et Fugue | 2 | fuzzy | Prélude, choral et fugue FWV 21 |  |  |  | 95.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Funerailles | 2 | fuzzy | Harmonies poétiques et religieuses, S. 173: No. 7. Funérailles |  | Harmonies poétiques et religieuses, S. 173 |  | 100.0 | 63.0 | fuzzy | 是 |
| Franz Liszt |  | Mephisto Waltz No. 1 | 4 | fuzzy | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo |  |  | 100.0 | 90.0 | fuzzy | 是 |
| Franz Liszt |  | Mephisto-Waltz No. 1 | 1 | fuzzy | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | for piano solo |  |  | 95.0 | 85.5 | none | 否 |
| Franz Liszt |  | Rhapsodie Espagnole | 2 | fuzzy | Rhapsodie espagnole, S. 254, R. 90 |  |  |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto Parap. | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 60.0 | fuzzy | 是 |
| Franz Liszt |  | Rigoletto-Paraphrase | 1 | fuzzy | Konzert-Paraphrase über Verdis "Rigoletto", S. 434 |  |  |  | 90.0 | 67.5 | fuzzy | 是 |
| Franz Liszt |  | Sonetto 104 del Petrarca | 2 | fuzzy | Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 104 del Petrarca, S. 161 no. 5 |  | Années de pèlerinage : Deuxième année : Italie, S. 161 |  | 100.0 | 85.5 | fuzzy | 是 |
| Franz Liszt |  | Venezia e Napoli | 3 | fuzzy | Venezia e Napoli, S. 159 |  |  |  | 100.0 | 90.0 | fuzzy | 是 |
| Franz Schubert |  | "Gretchen am Spinnrade" | 1 | fuzzy | Gretchen am Spinnrade, D. 118 |  |  | fuzzy_same_catalog_dedup | 100.0 | 85.5 | fuzzy | 是 |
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

### 1.8 合集对照表的现状

| 规则 | 换成 | 用上的组合 | 配上（collection_map） | 其中自动接受 |
|---|---|---|---|---|
| WTC I | Bach 的 BWV 846 到 869 里调性相同的那首 | 7 | 7 | 7 |
| WTC II | Bach 的 BWV 870 到 893 里调性相同的那首 | 6 | 6 | 6 |
| Transcendental Etude | S. 139 的第 N 首 | 13 | 13 | 13 |
| Hungarian Rhapsody | S. 244 的第 N 首；"No. N bis" 之类的另一版本不算 | 6 | 5 | 4 |
| Chopin Ballade | Op. 23、38、47、52 | 1 | 1 | 1 |
| Chopin Scherzo | Op. 20、31、39、54 | 1 | 1 | 1 |
| Debussy Preludes | L. 117 或 L. 123 的第 N 首 | 2 | 2 | 2 |

### 1.9 全部改编行的现状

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

- 自动检查：自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 自动检查：original_work_of_arrangement 的作品上挂着别人改编关系的：**0** 个（必须是 0）。

### 1.10 标题自相矛盾（source_label_conflict）的现状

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
| Franz Schubert | Sonata in G Major, D. 897 | 2 | Piano Trio in E-flat major, D. 897 "Notturno" | Sonata for Piano no. 18 in G major, op. 78, D. 894；Sonata for Piano no. 18 in G major, op. 78, D. 894: III. Menuetto, allegro moderato | （留空） |
| Frédéric Chopin | Scherzo No. 2 in B-flat Major, Op. 31 | 3 | Scherzo no. 2 in B‐flat minor, op. 31 | （没有） | （留空） |
| Frédéric Chopin | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | 1 | Sonata for Piano no. 2 in B‐flat minor, op. 35 “Funeral March”；Sonata for Piano no. 2 in B‐flat minor, op. 35: III. Marche funèbre. Lento；Funeral March from the | （没有） | （留空） |
| Johann Sebastian Bach | Prelude and Fugue in A Minor, WTC II, BWV 847 | 1 | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847.2/847；The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV  | The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889；The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 88 | （留空） |
| Johann Sebastian Bach | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848；The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp | （没有） | 标题的调性和作品号对应的调性是等音关系（例如降 D 和升 C），是同一个调 |
| Ludwig van Beethoven | Sonata No. 11 in E-flat Major, Op. 22 (Complete) | 1 | Sonata for Piano no. 11 in B-flat major, op. 22 | （没有） | （留空） |

## 2. 单元测试和运行前检查

- 解析函数单元测试：84/84 通过（stage2_title_parser.py，测试不过脚本会停）。
- 合集规则自检：15/15 通过（stage2_work_alignment.py 的 collection_rule_tests，不过脚本会停）。
- link_type 按（名字, 两端类型）查到并断言唯一：{'composer': 168, 'arranger': 293, 'instrument arranger': 282, 'orchestrator': 164, 'parts': 281}。
- 候选池：50 个人（作曲家和改编者），载入 56,966 个作品（含上级作品）。
- work_overrides：读到 0 条，应用 0 条。

## 3. 匹配方式的分布

| match_method | 组合数 | 行数 | 其中自动接受的组合 |
|---|---|---|---|
| exact_catalog | 376 | 570 | 376 |
| exact_catalog_dedup | 240 | 394 | 236 |
| none | 151 | 200 | 0 |
| fuzzy | 39 | 52 | 35 |
| collection_map | 35 | 44 | 34 |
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
| single | 807 | 675 | 666 |
| arrangement | 43 | 27 | 21 |
| new_work_on_others_theme | 6 | 3 | 3 |

粒度和改编标记（配到作品的组合）：

| 项目 | 组合数 |
|---|---|
| granularity = part | 374 |
| granularity = whole | 325 |
| granularity = partial_movements | 6 |
| is_arrangement = yes | 29 |
| 　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A） | 1 |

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
| Modest Mussorgsky | Pictures at an Exhibition | Pictures at an Exhibition | 100.0 | 100.0 | fuzzy_gap_too_small |
| Pyotr Ilyich Tchaikovsky | Meditation | Souvenir d’un lieu cher for Violin and Piano, op. 42: I. Méditation | 100.0 | 95.0 | fuzzy_gap_too_small |
| Sergei Rachmaninoff | Etudes-Tableaux | Études-tableaux, op. 39 | 100.0 | 100.0 | fuzzy_gap_too_small |
| Franz Liszt | Mephisto Waltz | Mephisto Waltz no. 1, S. 514 “Der Tanz in der Dorfschenke” | 96.6 | 95.0 | fuzzy_gap_too_small |
| Franz Liszt | Hungarian Rhapsody | 19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor | 95.0 | 95.0 | fuzzy_gap_too_small |
| George Frideric Handel | Chaconne in G | Suite de pièce in G major, Vol. 2 no. 2, HWV 435 | 95.0 | 95.0 | fuzzy_gap_too_small |
| Johann Sebastian Bach | Prelude & Fugue | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 | 95.0 | fuzzy_gap_too_small |
| Robert Schumann | Symphonic Etudes | Symphonic Etudes for Piano, op. 13: I. Theme - Andante | 95.0 | 90.0 | fuzzy_gap_too_small |
| Sergei Rachmaninoff | Moments Musicaux | 6 moments musicaux, op. 16 | 95.0 | 90.0 | fuzzy_gap_too_small |
| Claude Debussy | Preludes, Book II, VII - La terasse des audiences du clair de lune | Préludes, Book 2: VII. La terrasse des audiences du clair de lune | 94.5 | 93.7 | fuzzy_gap_too_small |

## 5. 自动检查

- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**0** 个（必须是 0）。
- 自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**0** 个（必须是 0）。
- 标成 original_work_of_arrangement 的作品上挂着别人改编关系的：**0** 个（必须是 0）。
- 自动接受的组合里，标题编号和作品名编号不一致的：**0** 个（必须是 0）。
- 自动接受的非改编行里，所配作品挂着别人改编关系的：**0** 个（必须是 0）。
- 每个组合只有一行结果，共 856 行；配到的作品数是 0 或 1 个。
- 连回 MAESTRO：maestro_aligned.csv 有 1,276 行，原表 1,276 行；year 列已改名为 performance_year。
- 配到的作品里有上级的 374 个，上级都取自 parts 关系的 entity0。

## 6. orchestrator 没进候选池的影响（只统计）

这些人里有 orchestrator 关系、且不在候选池里的作品：36 个，涉及 8 个人。没有配到作品的 151 个组合里，作曲家名下有这种作品的有 55 个。这只是上限。

## 7. 验收抽样（已重新抽）

从 690 个自动接受的组合里重新抽了 100 个（随机种子 2026111404，按 match_method 分层，模糊匹配至少 15 个或全部）：

| match_method | 自动接受的组合 | 抽中 |
|---|---|---|
| collection_map | 34 | 5 |
| exact_catalog | 376 | 45 |
| exact_catalog_dedup | 236 | 34 |
| fuzzy | 35 | 15 |
| key_genre | 9 | 1 |

文件：out/stage2_work/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。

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
| Isaac Albéniz |  | Iberia, Evocation, Triana | 2 | fuzzy_below_threshold | Iberia, B. 47 | 85.5 |
| Johann Sebastian Bach |  | Prelude & Fugue | 2 | fuzzy_gap_too_small | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846 | 95.0 |
| Johann Sebastian Bach |  | Prelude and Fugue in D-flat Major, WTC I, BWV 848 | 2 | source_label_conflict | The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848 |  |
| Joseph Haydn |  | Sonata in B-flat Major, Hob.XVI:41 | 2 | exact_multiple_tied | Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41: I. Allegro |  |
| Ludwig van Beethoven |  | Sonata Op. 81 No. 26, 'Les Adieux' | 2 | fuzzy_below_threshold | Composition for Piano in D major, Bia. 213 | 85.5 |
| Modest Mussorgsky |  | Pictures at an E | 2 | fuzzy_gap_too_small | Pictures at an Exhibition | 90.0 |
| Alexander Scriabin |  | Entragete, Op.63 | 1 | exact_multiple_tied | Nuances: XII. Allegretto (Masque, op. 63 no. 1) |  |
| Alexander Scriabin |  | Etude Op. 2 No.1;  Etudes Op. 8, Nos. 5, 11 and 12 | 1 | fuzzy_below_threshold | 3 Pieces, op. 2: No. 1. Étude in C‐sharp minor | 85.5 |
| Alexander Scriabin |  | Etude Op. 8, No. 13 | 1 | fuzzy_gap_too_small | 12 études, op. 8 | 90.0 |
| Alexander Scriabin |  | Fragilite, Op.51 | 1 | exact_multiple_tied | Nuances: IV. Vivo (Poème ailé, op. 51 no. 3) |  |
| Alexander Scriabin |  | Sonata No. 2 | 1 | fuzzy_gap_too_small | Piano Sonata no. 2 in G-sharp minor, op. 19 "Sonata-Fantasy" | 90.0 |
| Carl Maria von Weber |  | Sonata No. 1, 2nd, 3rd and 4th movements | 1 | fuzzy_below_threshold | Konzert für Klarinette und Orchester Nr. 1 in f-Moll, op. 73: II. Adagio ma non troppo | 85.5 |
| Charles Gounod | Franz Liszt | Faust Waltz | 1 | fuzzy_below_threshold | Hymne à Sainte Cécile, S. 491 | 32.7 |
| Claude Debussy |  | "Feux d'artifice" from Book II | 1 | fuzzy_below_threshold | Préludes, Livre II, L. 123: XII. Feux d’artifice. Modérément animé | 85.7 |
| Claude Debussy |  | "Images", Series I | 1 | fuzzy_below_threshold | Images, Livre 1, L. 110, CD 105 : No. 1. Reflets dans l’eau | 85.5 |
| Claude Debussy |  | "Les collines d'Anacapri" from Preludes, Book I | 1 | fuzzy_gap_too_small | Préludes, Book 1: Les Collines d’Anacapri | 92.5 |
| Claude Debussy |  | "Ondine" from Book II | 1 | fuzzy_below_threshold | Suite bergamasque, L. 75, CD 82 : III. Clair de lune | 85.5 |

## 9. 输出文件

- out/stage2_work/work_map_maestro.csv：每个组合一行，主结果。
- out/stage2_work/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。
- out/stage2_work/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。
- out/stage2_work/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。
- out/stage2_work/work_acceptance_sample_maestro.csv：验收抽样。
- out/stage2_work/work_overrides_log.csv：作品层 overrides 的处理结果。
- 第三轮的结果备份在 archive/stage2_r3/，第二轮在 archive/stage2_r2/，第一轮在 archive/stage2_r1/。

