# 阶段 2（MAESTRO）验收报告：第四次运行的自动接受结果

生成时间：2026-11-15 23:25。由 stage2_acceptance_report.py 自动生成，只读。

## 1. 输入和口径

- 人工判断：validation/maestro_work_acceptance_run4.csv（SHA-256 48e177bf），用户亲手填写。
- 第四次运行的 work_map：archive/pre_reorg_2026-11-14/out/work_map_maestro.csv（SHA-256 1000ef37），用来取各层在 690 个自动接受组合里的比例。
- 样本的 100 个组合逐个核对过：都是第四次运行自动接受的组合，所配作品、match_method、行数都和 work_map 一致。
- 口径：yes 算正确，unsure 和 no 都不算正确。判断标准是"是不是同一首曲子"。
- 判断分布：yes 97，unsure 3，no 0。

## 2. 准确率

- 按组合：**97/100 = 97.0%**，Wilson 95% 置信区间 **91.5% 到 99.0%**。
- 按行加权（每个组合按它在 MAESTRO 里的行数 n_rows 计）：**136/141 = 96.5%**。同一组合的多行不是独立样本，所以这里不给置信区间。
- 按层加权的估计值：**97.2%**。做法：每层（match_method）样本里的正确比例，乘以这一层在 690 个自动接受组合里的比例，再相加。抽样时模糊匹配按要求至少抽 15 个，比它在总体里的比例高，所以按层加权更能代表全部自动接受的组合。

按 match_method 分层：

| match_method | 自动接受的组合数 | 占比 | 样本数 | 正确数 | 正确比例 | Wilson 95% 区间 | 按行（正确/全部） |
|---|---|---|---|---|---|---|---|
| exact_catalog | 376 | 54.5% | 45 | 43 | 95.6% | 85.2% 到 98.8% | 56/58 |
| exact_catalog_dedup | 236 | 34.2% | 34 | 34 | 100.0% | 89.8% 到 100.0% | 54/54 |
| fuzzy | 35 | 5.1% | 15 | 14 | 93.3% | 70.2% 到 98.8% | 19/22 |
| collection_map | 34 | 4.9% | 5 | 5 | 100.0% | 56.6% 到 100.0% | 5/5 |
| key_genre | 9 | 1.3% | 1 | 1 | 100.0% | 20.7% 到 100.0% | 2/2 |

## 3. 不是 yes 的行（3 个）

| sample_no | 判断 | canonical_composer | canonical_title | 行数 | match_method | 所配作品 | 你的备注（原样） |
|---|---|---|---|---|---|---|---|
| 32 | unsure | Franz Liszt | Venezia e Napoli | 3 | fuzzy | Venezia e Napoli, S. 159 | But it can also be S. 162, since canonical_title didn't state which version it is. Changed from yes to unsure by the user on 2026-11-15: version cannot be determined from the title. |
| 45 | unsure | Franz Schubert | Sonata in C Major, D841 | 1 | exact_catalog | 2 Deutsche Tänze, D. 841 | There is an issue in canonical_title, as D.841 is "2 Deutsche Tänze", while D/840 is the unfinished C major sonata |
| 53 | unsure | Franz Schubert | Sonata in B-flat Major D. 962 | 1 | exact_catalog | Tantum ergo, D. 962 | Incorrect attribution from canonical_title: D. 962 is Schubert's Tantum ergo, not a piano sonata. The Piano Sonata in B-flat major is D. 960. |

## 4. 备注不为空的行（5 个）

| sample_no | 判断 | canonical_composer | canonical_title | 行数 | match_method | 所配作品 | 你的备注（原样） |
|---|---|---|---|---|---|---|---|
| 7 | yes | Ludwig van Beethoven | Sonata No. 16 in G Major, Op. 31 No. 1, I. and II.  | 1 | exact_catalog_dedup | Sonata for Piano no. 16 in G major, op. 31 no. 1: I. Allegro vivace | But the mb_work_name only stated the first movement, while canonical_title stated 1st and 2nd movements, though we may count as one piece. |
| 10 | yes | Johann Sebastian Bach | Prelude from the English Suite No. 6 in D Minor, BWV 811 | 1 | exact_catalog_dedup | Englische Suite Nr. 6 d-Moll, BWV 811 | Though the canonical_title only stated prelude, but they are pointed to the same piece  |
| 32 | unsure | Franz Liszt | Venezia e Napoli | 3 | fuzzy | Venezia e Napoli, S. 159 | But it can also be S. 162, since canonical_title didn't state which version it is. Changed from yes to unsure by the user on 2026-11-15: version cannot be determined from the title. |
| 45 | unsure | Franz Schubert | Sonata in C Major, D841 | 1 | exact_catalog | 2 Deutsche Tänze, D. 841 | There is an issue in canonical_title, as D.841 is "2 Deutsche Tänze", while D/840 is the unfinished C major sonata |
| 53 | unsure | Franz Schubert | Sonata in B-flat Major D. 962 | 1 | exact_catalog | Tantum ergo, D. 962 | Incorrect attribution from canonical_title: D. 962 is Schubert's Tantum ergo, not a piano sonata. The Piano Sonata in B-flat major is D. 960. |

