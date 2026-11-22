# 阶段 3 作曲家总表（r3 对照表）

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；用户 2026-11-20 决定复核修正表再加 36 行 reject，重跑后的这一版是论文用的最终版本。这份总表用阶段 3 现有的规则（stage3_composer_master.py）重跑，来源和旧总表相同：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）。旧总表 out/stage3_composer/ 没有改动。

- 脚本：stage3_composer_master_r3.py，SHA-256 前 8 位 **9aa36484**；运行时间 2026-11-20 17:34:10 到 17:34:14。
- 输出：out/stage3_composer_r3/composer_master.csv（8,346 行，一个 MB 作曲家一行，列和旧总表相同）、composer_not_in_master.csv、本报告。
- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map，不另存对照表）；MAESTRO 是现有的 composer_map_maestro.csv。
- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 b052d3e4。
- 国籍的判断照抄 stage3_composer_master.py 的 main()（那一段没法导入），所以有下面第 0 节的自检：新旧都有的作曲家，MB 的列逐个相同。
- link_type 'part of'（area→area）按名字查到唯一的 id 356。数据库只做 SELECT 查询，用完关闭（沿用旧脚本的 fetch_mb）。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 复核修正表（41 行，标准 CSV，每行 6 列）：key 都在对应来源的 r3 对照表里；reject 的 39 行现在 usable、配到所写的 gid；accept 的 2 行现在 r3 不接受、r2 接受过且配到所写的 gid | 通过 |
| 套用后 usable（key、行）和预期相同 | IMSLP 3,088、26,927；复现表 8,170、127,445；人工核对表 1,625（第 1 节） |
| 旧对照表 usable 的 key 在新输入里仍 usable、gid 相同，复核修正表 reject 的除外 | IMSLP 2,893 个（reject 13 个）；MAESTRO 44 个（reject 0 个）；GiantMIDI 7,856 个（reject 22 个） |
| 同一个 gid 在不同来源里的名字（mb_name_latin、mb_name、mb_sort_name）相同，且和库里一致 | 相同 |
| 对照表里的生卒年、mb_area、mb_birth_place 和库里一致 | 一致 |
| 新旧都有的 7,908 位作曲家，MB 的 14 列（国籍、area、生卒年等） | 逐个相同 |
| 新旧都有、没有新 key、也不是复核修正表 reject 涉及的 7,908 位作曲家，全部 34 列 | 逐个相同 |
| 和上一版 r3 总表（2026-11-20 reject 之前，8,368 位）比：不涉及 reject 的 8,346 位作曲家全部列 | 逐个相同；消失的作曲家都在 reject 里（第 4.1 节） |
| 新旧都有的作曲家，MAESTRO 的列（in_maestro、n_rows_maestro、method_maestro） | 逐个相同 |
| n_rows 合计 | IMSLP 26,927、MAESTRO 1,276、GiantMIDI 127,445 |
| MAESTRO 有 gid 的改编行 | 47 |
| 2026-11-20 按新数字改了的自检 | n_rows 合计 IMSLP 26,992、GiantMIDI 127,559 → 26,927、127,445；"旧对照表 usable 的 key 仍 usable"和"新旧都有的作曲家逐列相同"两条，把复核修正表 reject 的 key 和它们配到的作曲家除外；新加"和上一版 r3 总表比，不涉及 reject 的作曲家逐列相同"一条 |
| 年份列只有整数或空；src_birth_giantmidi、src_death_giantmidi 只有整数或 unknown | 通过 |

## 1. 复核修正表和覆盖率（步骤 A）

复核修正表是标准 CSV（41 行，每行 6 列），stage1_r3_review.py 用标准 CSV 读法读。2026-11-19 的 5 行（3 行 reject、2 行 accept）是 r3 验收时定的；2026-11-20 用户决定加了 36 行 reject（IMSLP 13、复现表 22、人工核对表 1），来自 out/bias_chapter/era_year_mismatch.md 的审阅，其中复现表 12 行用 IMSLP 那边的作品年份作人工复核的证据（用户同意）。reject 可以针对阶段 1 就配上的 key，也可以针对 r3 规则新接受的 key，下表"套用前"一列写明是哪一种。

| 来源 | key | 行数 | action | gid | 套用前 | 套用后 |
|---|---|---|---|---|---|---|
| IMSLP | Müller, Carl Friedrich | 2 | reject | e95853aa | r3 规则接受（r2_rule2，Carl Müller 1818-1894） | 没配上（method = r3_review_reject） |
| IMSLP | Stith, David Joseph | 6 | reject | 6bf3cbbf | r3 规则接受（r2_rule2，DM Stith 1980-） | 没配上（method = r3_review_reject） |
| IMSLP | Teixeira, Antonio Borges | 1 | reject | 587f2c1e | r3 规则接受（r2_rule2，António Teixeira 1707-） | 没配上（method = r3_review_reject） |
| IMSLP | Szopski, Felicjan | 6 | accept | ceadbf8f | r3 不接受（unmatched），r2 接受（r2_rule1，Felicjan Szopski 1865-1939） | usable（method = r3_review_accept，confidence = manual） |
| IMSLP | Droste-Hülshoff, Annette von | 1 | accept | 7dcbc492 | r3 不接受（unmatched），r2 接受（r2_rule1，Annette von Droste-Hülshoff 1797-1848） | usable（method = r3_review_accept，confidence = manual） |
| IMSLP | Wood, Will | 2 | reject | 1e1b8366 | 阶段 1 配上（sort_name_year_conflict，Will Wood 1992-） | 没配上（method = r3_review_reject） |
| IMSLP | Baker, Fred T. | 6 | reject | d4d273d6 | 阶段 1 配上（sort_name_year_conflict，Fred T. Baker 1960-） | 没配上（method = r3_review_reject） |
| IMSLP | Bernard, Jean | 36 | reject | 4f0cda56 | 阶段 1 配上（sort_name_year_conflict，Jean Bernard 1923-2009） | 没配上（method = r3_review_reject） |
| IMSLP | Mayer, Henry | 1 | reject | c5719941 | 阶段 1 配上（sort_name_year_conflict，Henry Mayer 1925-1998） | 没配上（method = r3_review_reject） |
| IMSLP | Wehle, Karl | 9 | reject | fd523f7a | 阶段 1 配上（sort_name_year_conflict，Karl Wehle 1901-1933） | 没配上（method = r3_review_reject） |
| IMSLP | Klein, Oscar | 1 | reject | 19843450 | 阶段 1 配上（sort_name_year_conflict，Oscar Klein 1930-2006） | 没配上（method = r3_review_reject） |
| IMSLP | Smith, Russell | 1 | reject | 993f8406 | 阶段 1 配上（sort_name_year_conflict，Russell Smith 1949-2019） | 没配上（method = r3_review_reject） |
| IMSLP | Alonso, Francisco | 1 | reject | e31d648f | 阶段 1 配上（sort_name_year_conflict，Francisco Alonso 1887-1948） | 没配上（method = r3_review_reject） |
| IMSLP | Amaral, José | 1 | reject | d2aed4ba | 阶段 1 配上（sort_name_year_conflict，José Amaral 1919-2001） | 没配上（method = r3_review_reject） |
| IMSLP | Gunther, Anton | 2 | reject | 85667509 | 阶段 1 配上（sort_name_year_conflict，Anton Günther 1876-1937） | 没配上（method = r3_review_reject） |
| IMSLP | Lang, Walter | 3 | reject | a2068a51 | 阶段 1 配上（sort_name_year_conflict，Walter Lang 1961-2021） | 没配上（method = r3_review_reject） |
| IMSLP | Barros, Raul de | 1 | reject | a1cc9b5c | 阶段 1 配上（name_year_conflict，Raul de Barros 1915-2009） | 没配上（method = r3_review_reject） |
| IMSLP | Larsen, Nils | 1 | reject | 0d2e64f7 | 阶段 1 配上（sort_name，Nils Larsen 1907-1973） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gould, Billy | 1 | reject | d9710807 | 阶段 1 配上（sort_name，Billy Gould 1963-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Barnes, Paul | 2 | reject | abab833a | 阶段 1 配上（sort_name，Paul Barnes 1961-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Baxter, Phil | 2 | reject | 87c4a3f6 | 阶段 1 配上（sort_name，Phil Baxter 1985-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Sanders, Joe | 8 | reject | bf37f598 | 阶段 1 配上（sort_name，Joe Sanders 1984-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Padilla, José | 5 | reject | 3a238c56 | 阶段 1 配上（sort_name_year_conflict，José Padilla 1955-2020） | 没配上（method = r3_review_reject） |
| GiantMIDI | Goodman, Al | 2 | reject | a47d580f | 阶段 1 配上（sort_name_year_conflict，Al Goodman 1943-2010） | 没配上（method = r3_review_reject） |
| GiantMIDI | Swift, Richard | 1 | reject | dd5f8909 | 阶段 1 配上（sort_name_year_conflict，Richard Swift 1977-2018） | 没配上（method = r3_review_reject） |
| GiantMIDI | Fischer, Carl | 3 | reject | 9bb2e341 | 阶段 1 配上（sort_name_year_conflict，Carl Fischer 1913-1954） | 没配上（method = r3_review_reject） |
| GiantMIDI | Larsen, Nils | 2 | reject | 0d2e64f7 | 阶段 1 配上（sort_name_year_conflict，Nils Larsen 1907-1973） | 没配上（method = r3_review_reject） |
| GiantMIDI | Beckwith, John | 4 | reject | d889e371 | 阶段 1 配上（imslp_url，John Beckwith 1927-2022） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wood, Will | 3 | reject | 1e1b8366 | 阶段 1 配上（sort_name，Will Wood 1992-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Baker, Fred T. | 7 | reject | d4d273d6 | 阶段 1 配上（sort_name，Fred T. Baker 1960-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Bernard, Jean | 52 | reject | 4f0cda56 | 阶段 1 配上（sort_name，Jean Bernard 1923-2009） | 没配上（method = r3_review_reject） |
| GiantMIDI | Mayer, Henry | 1 | reject | c5719941 | 阶段 1 配上（sort_name，Henry Mayer 1925-1998） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wehle, Karl | 9 | reject | fd523f7a | 阶段 1 配上（sort_name，Karl Wehle 1901-1933） | 没配上（method = r3_review_reject） |
| GiantMIDI | Klein, Oscar | 1 | reject | 19843450 | 阶段 1 配上（sort_name，Oscar Klein 1930-2006） | 没配上（method = r3_review_reject） |
| GiantMIDI | Smith, Russell | 2 | reject | 993f8406 | 阶段 1 配上（sort_name，Russell Smith 1949-2019） | 没配上（method = r3_review_reject） |
| GiantMIDI | Alonso, Francisco | 1 | reject | e31d648f | 阶段 1 配上（sort_name，Francisco Alonso 1887-1948） | 没配上（method = r3_review_reject） |
| GiantMIDI | Amaral, José | 1 | reject | d2aed4ba | 阶段 1 配上（sort_name，José Amaral 1919-2001） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gunther, Anton | 2 | reject | 85667509 | 阶段 1 配上（sort_name，Anton Günther 1876-1937） | 没配上（method = r3_review_reject） |
| GiantMIDI | Lang, Walter | 4 | reject | a2068a51 | 阶段 1 配上（sort_name，Walter Lang 1961-2021） | 没配上（method = r3_review_reject） |
| GiantMIDI | Barros, Raul de | 1 | reject | a1cc9b5c | 阶段 1 配上（name，Raul de Barros 1915-2009） | 没配上（method = r3_review_reject） |

accept 的 key 用 r2 对照表里那一行（同一个 gid）的 mb_ 列；confidence 记 manual，沿用阶段 1 人工决定的记法。

| 来源 | r3 usable key | r3 usable 行 | 套用后 usable key | 套用后 usable 行 | 套用后 key 覆盖率（排除非人名） | 套用后行覆盖率（排除非人名） |
|---|---|---|---|---|---|---|
| IMSLP | 3,102 | 26,994 | 3,088 | 26,927 | 3,088/10,485（29.45%） | 26,927/53,825（50.03%） |
| GiantMIDI 候选表（2026 年复现） | 8,192 | 127,559 | 8,170 | 127,445 | 8,170/27,386（29.83%） | 127,445/212,614（59.94%） |
| GiantMIDI 作者人工核对的作曲家表 | 1,626 | （无行数） | 1,625 | （无行数） | 1,625/2,783（58.39%） |  |

人工核对表不进这份总表（旧总表也没有它），它的结果用在 out/bias_chapter/nationality_comparison_r3.md。

## 2. 新旧总表的作曲家数

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 作曲家（mb_gid） | 7,930 | 8,346 | +416 |
| 其中在 IMSLP | 2,903 | 3,085 | +182 |
| 其中在 MAESTRO | 44 | 44 | +0 |
| 其中在 GiantMIDI | 7,872 | 8,164 | +292 |
| IMSLP 的 n_rows 合计 | 25,969 | 26,927 | +958 |
| MAESTRO 的 n_rows 合计 | 1,276 | 1,276 | +0 |
| GiantMIDI 的 n_rows 合计 | 125,674 | 127,445 | +1,771 |
| nationality_approx 有值的作曲家 | 7,280（91.80%） | 7,647（91.62%） | +367 |

- 新总表比旧总表多 **438** 位作曲家（第 3 节），少 **22** 位（第 4 节）。
- 旧总表已有的作曲家，这次没有一位多了 IMSLP 或复现表的 key：新 usable 的 key 配到的都是旧总表没有的作曲家（第 3.1 节）。旧总表的 7,930 位里，除了复核修正表 reject 涉及、因此不在新总表里的 22 位（第 4 节），其余 7,908 位在新总表里逐列不变（第 0 节）。

## 3. 新加的作曲家

### 3.1 按来源和规则：新 usable 的 key

"新 usable 的 key" 是旧对照表不 usable、这次 usable 的 key（规则一、规则二，或复核修正表 accept）。一个 key 配到的 MB 作曲家可能旧总表已经有了（因为别的来源早就配上了）。

| 来源 | 规则 | key 数 | 行数 | 配到旧总表没有的作曲家 | 配到旧总表已有的作曲家 |
|---|---|---|---|---|---|
| IMSLP | 规则一 | 166 | 867 | 166 | 0 |
| IMSLP | 规则二 | 27 | 149 | 27 | 0 |
| IMSLP | 复核修正表 accept | 2 | 7 | 2 | 0 |
| IMSLP | 合计 | 195 | 1,023 | 195 | 0 |
| GiantMIDI | 规则一 | 275 | 1,490 | 275 | 0 |
| GiantMIDI | 规则二 | 39 | 395 | 39 | 0 |
| GiantMIDI | 合计 | 314 | 1,885 | 314 | 0 |

### 3.2 新加的作曲家按来源分

| 来源 | 规则 | 作曲家数 |
|---|---|---|
| 只在 IMSLP | 复核修正表 accept | 1 |
| 只在 IMSLP | 规则一 | 107 |
| 只在 IMSLP | 规则二 | 16 |
| 只在复现表 | 规则一 | 215 |
| 只在复现表 | 规则二 | 28 |
| 两边都有 | 复核修正表 accept、规则一 | 1 |
| 两边都有 | 规则一 | 59 |
| 两边都有 | 规则二 | 11 |
| 合计 |  | 438 |

新加的 438 位里，MAESTRO 只当改编者的人：没有。

## 4. 旧总表有、新总表没有的作曲家

共 22 位，都是复核修正表 reject 的 key 配到的、别的 key 也不再用到的作曲家：

| mb_gid | 作曲家 | 原因 |
|---|---|---|
| 0d2e64f7 | Nils Larsen | IMSLP Larsen, Nils：现在 r3_review_reject，gid （空）；GiantMIDI Larsen, Nils：现在 r3_review_reject，gid （空） |
| 19843450 | Oscar Klein | IMSLP Klein, Oscar：现在 r3_review_reject，gid （空）；GiantMIDI Klein, Oscar：现在 r3_review_reject，gid （空） |
| 1e1b8366 | Will Wood | IMSLP Wood, Will：现在 r3_review_reject，gid （空）；GiantMIDI Wood, Will：现在 r3_review_reject，gid （空） |
| 3a238c56 | José Padilla | GiantMIDI Padilla, José：现在 r3_review_reject，gid （空） |
| 4f0cda56 | Jean Bernard | IMSLP Bernard, Jean：现在 r3_review_reject，gid （空）；GiantMIDI Bernard, Jean：现在 r3_review_reject，gid （空） |
| 85667509 | Anton Günther | IMSLP Gunther, Anton：现在 r3_review_reject，gid （空）；GiantMIDI Gunther, Anton：现在 r3_review_reject，gid （空） |
| 87c4a3f6 | Phil Baxter | GiantMIDI Baxter, Phil：现在 r3_review_reject，gid （空） |
| 993f8406 | Russell Smith | IMSLP Smith, Russell：现在 r3_review_reject，gid （空）；GiantMIDI Smith, Russell：现在 r3_review_reject，gid （空） |
| 9bb2e341 | Carl Fischer | GiantMIDI Fischer, Carl：现在 r3_review_reject，gid （空） |
| a1cc9b5c | Raul de Barros | IMSLP Barros, Raul de：现在 r3_review_reject，gid （空）；GiantMIDI Barros, Raul de：现在 r3_review_reject，gid （空） |
| a2068a51 | Walter Lang | IMSLP Lang, Walter：现在 r3_review_reject，gid （空）；GiantMIDI Lang, Walter：现在 r3_review_reject，gid （空） |
| a47d580f | Al Goodman | GiantMIDI Goodman, Al：现在 r3_review_reject，gid （空） |
| abab833a | Paul Barnes | GiantMIDI Barnes, Paul：现在 r3_review_reject，gid （空） |
| bf37f598 | Joe Sanders | GiantMIDI Sanders, Joe：现在 r3_review_reject，gid （空） |
| c5719941 | Henry Mayer | IMSLP Mayer, Henry：现在 r3_review_reject，gid （空）；GiantMIDI Mayer, Henry：现在 r3_review_reject，gid （空） |
| d2aed4ba | José Amaral | IMSLP Amaral, José：现在 r3_review_reject，gid （空）；GiantMIDI Amaral, José：现在 r3_review_reject，gid （空） |
| d4d273d6 | Fred T. Baker | IMSLP Baker, Fred T.：现在 r3_review_reject，gid （空）；GiantMIDI Baker, Fred T.：现在 r3_review_reject，gid （空） |
| d889e371 | John Beckwith | GiantMIDI Beckwith, John：现在 r3_review_reject，gid （空） |
| d9710807 | Billy Gould | GiantMIDI Gould, Billy：现在 r3_review_reject，gid （空） |
| dd5f8909 | Richard Swift | GiantMIDI Swift, Richard：现在 r3_review_reject，gid （空） |
| e31d648f | Francisco Alonso | IMSLP Alonso, Francisco：现在 r3_review_reject，gid （空）；GiantMIDI Alonso, Francisco：现在 r3_review_reject，gid （空） |
| fd523f7a | Karl Wehle | IMSLP Wehle, Karl：现在 r3_review_reject，gid （空）；GiantMIDI Wehle, Karl：现在 r3_review_reject，gid （空） |

### 4.1 和上一版 r3 总表比：去掉的作曲家（22 位，全部）

上一版是 2026-11-20 加 reject 之前的 out/stage3_composer_r3/composer_master.csv（备份在 archive/review_r4_pre/，8,368 位）；这一版 8,346 位。用户推算去掉 22 位，实际相同。

| mb_gid | MB 名字 | MB 生卒年 | nationality_approx | reject 的 key | 在不在 7,930 位的旧总表里 |
|---|---|---|---|---|---|
| 0d2e64f7-974e-4bb6-9d53-df9ab8430027 | Nils Larsen | 1907-1973 | United States | imslp：Larsen, Nils；giantmidi：Larsen, Nils；manual_checked：Nils Larsen | 在 |
| 19843450-b819-4602-8b18-9da9f6d79877 | Oscar Klein | 1930-2006 | Austria | imslp：Klein, Oscar；giantmidi：Klein, Oscar | 在 |
| 1e1b8366-680d-4072-9c85-7f3a277af0d6 | Will Wood | 1992- | United States | imslp：Wood, Will；giantmidi：Wood, Will | 在 |
| 3a238c56-3790-4a6a-89af-4aa0c71fa732 | José Padilla | 1955-2020 | Spain | giantmidi：Padilla, José | 在 |
| 4f0cda56-6c66-4fba-9cae-6057de651a75 | Jean Bernard | 1923-2009 | France | imslp：Bernard, Jean；giantmidi：Bernard, Jean | 在 |
| 85667509-2c2a-4bcf-be36-fbcd6760e26e | Anton Günther | 1876-1937 | Germany | imslp：Gunther, Anton；giantmidi：Gunther, Anton | 在 |
| 87c4a3f6-79ea-46f5-b176-8b9cc902f839 | Phil Baxter | 1985- | United Kingdom | giantmidi：Baxter, Phil | 在 |
| 993f8406-29a6-4210-91fe-02c0066e6089 | Russell Smith | 1949-2019 | United States | imslp：Smith, Russell；giantmidi：Smith, Russell | 在 |
| 9bb2e341-a898-46b8-9e57-20608cddce49 | Carl Fischer | 1913-1954 | United States | giantmidi：Fischer, Carl | 在 |
| a1cc9b5c-1b73-45c0-94a0-93f18cbc8a83 | Raul de Barros | 1915-2009 | Brazil | imslp：Barros, Raul de；giantmidi：Barros, Raul de | 在 |
| a2068a51-9b71-475b-91ac-26307c38da1c | Walter Lang | 1961-2021 | Germany | imslp：Lang, Walter；giantmidi：Lang, Walter | 在 |
| a47d580f-fe5b-4c27-ac7d-06e0ceed534f | Al Goodman | 1943-2010 | United States | giantmidi：Goodman, Al | 在 |
| abab833a-f00f-49fe-a98e-b219682a651e | Paul Barnes | 1961- | United States | giantmidi：Barnes, Paul | 在 |
| bf37f598-a375-4135-bcc5-daa9b7eb2eba | Joe Sanders | 1984- | United States | giantmidi：Sanders, Joe | 在 |
| c5719941-c8f6-4104-b60b-1436f1a3e0ab | Henry Mayer | 1925-1998 | Germany | imslp：Mayer, Henry；giantmidi：Mayer, Henry | 在 |
| d2aed4ba-5ef8-4aaf-a8a4-21b52db2aafe | José Amaral | 1919-2001 | Portugal | imslp：Amaral, José；giantmidi：Amaral, José | 在 |
| d4d273d6-d5be-48ca-a0aa-e8b7ae619084 | Fred T. Baker | 1960- | United Kingdom | imslp：Baker, Fred T.；giantmidi：Baker, Fred T. | 在 |
| d889e371-b738-47e7-b1d5-f767b104e98c | John Beckwith | 1927-2022 | Canada | giantmidi：Beckwith, John | 在 |
| d9710807-6216-4c6c-a1c1-5f45e333007a | Billy Gould | 1963- | United States | giantmidi：Gould, Billy | 在 |
| dd5f8909-245d-458b-833a-cd6b698399ce | Richard Swift | 1977-2018 | United States | giantmidi：Swift, Richard | 在 |
| e31d648f-716f-4a41-9782-50e08fcf2673 | Francisco Alonso | 1887-1948 | Spain | imslp：Alonso, Francisco；giantmidi：Alonso, Francisco | 在 |
| fd523f7a-a6e7-4c22-a08f-4f46c0842aa1 | Karl Wehle | 1901-1933 | Austria | imslp：Wehle, Karl；giantmidi：Wehle, Karl | 在 |

reject 涉及的作曲家没有一位还被别的 key 配到，所以全部从总表里去掉；其余作曲家和上一版逐列相同（第 0 节）。

## 5. nationality_approx：上溯到国家的、area 是 Europe 留空的

规则和旧总表相同：area 是城市（City、Municipality）或保留的 9 个以外的 Subdivision 的，上溯到最近的 Country（标记 city_to_country、subdivision_to_country）；area 是没有类型的 Europe 的，上溯不到国家，留空（标记 no_country）。

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 城市上溯到国家（city_to_country） | 66 | 80 | +14 |
| 行政区上溯到国家（subdivision_to_country） | 12 | 12 | +0 |
| 上溯到国家，合计 | 78 | 92 | +14 |
| area 是 Europe，留空（no_country） | 5 | 5 | +0 |
| 保留的 9 个 Subdivision（subdivision） | 239 | 243 | +4 |
| 已不存在的国家（historical_state） | 40 | 44 | +4 |

核对："nationality_approx 和 mb_area 不同、且不为空" 的人数等于上溯的合计；"不同、且为空" 的都是 Europe，人数等于 no_country（新旧两版都核对过）。

上溯的 Subdivision：旧总表 12 个（Baden-Württemberg、Georgia、Lancashire、Louisiana、Michigan、Missouri、Napoli、New Jersey、New York、Orkney Islands、Pennsylvania、Verona）；新总表 12 个，新多出 Cornwall、İstanbul。

新加的作曲家里上溯或留空的（全部）：

| mb_gid | 作曲家 | 生卒 | area | nationality_approx | nationality_note |
|---|---|---|---|---|---|
| b117b6db | Irineu de Almeida | 1862-1914 | Rio de Janeiro（City） | Brazil | city_to_country |
| 4afcdadf | Henri-Frédéric Amiel | 1821-1881 | Genève（City） | Switzerland | city_to_country |
| bd252d4a | Cataldo Amodei | 1649-1693 | Sciacca（Municipality） | Italy | city_to_country |
| 7c483993 | Frants Beyer | 1851-1918 | Bergen（City） | Norway | city_to_country |
| c9852823 | Henri Bresles | 1864-1924 | Paris（City） | France | city_to_country |
| 6c5de7e0 | Nicola Canzano | 1991- | New York（City） | United States | city_to_country |
| 6a26faf8 | Peter Heeren | 1965- | Marne（City） | Germany | city_to_country |
| ebefdfc4 | Brent Hugh | 1963- | Kansas City（City） | United States | city_to_country |
| 02a6e3fc | Wilson Manhire | 1884-1942 | Cornwall（Subdivision） | United Kingdom | subdivision_to_country |
| 20a11294 | Salomon Mazurette | 1847-1910 | Montréal（City） | Canada | city_to_country |
| 6f7a07fb | Henri Miro | 1879-1950 | Tàrrega（Municipality） | Spain | city_to_country |
| 4bb23cd2 | Ozgur Ozkan | 1976- | İstanbul（Subdivision） | Türkiye | subdivision_to_country |
| 8d76faa9 | Frank Panella | 1878-1953 | Pittsburgh（City） | United States | city_to_country |
| 70241042 | Brennen Rigley | 2002- | Detroit（City） | United States | city_to_country |
| eee27791 | Henri Rosellen | 1811-1876 | Paris（City） | France | city_to_country |
| cd2dbffa | William Selby | 1738-1798 | Boston（City） | United States | city_to_country |
| 64bd9cfd | Carl Zerrahn | 1826-1909 | Malchow（City） | Germany | city_to_country |

## 6. nationality_approx 的覆盖率（和旧总表比）

分母 (乙) 是来源的全部 key 和行（排除 excluded_non_person），和旧总表报告第 1 节相同。

| 来源 | 总表 | usable 的 key | 有 nationality_approx 的 key | 有 nationality_approx 的行 |
|---|---|---|---|---|
| IMSLP | 旧 | 2,906/10,485（27.72%） | 2,700/10,485（25.75%） | 24,952/53,825（46.36%） |
| IMSLP | 新 | 3,088/10,485（29.45%） | 2,852/10,485（27.20%） | 25,761/53,825（47.86%） |
| MAESTRO | 旧 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| MAESTRO | 新 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 旧 | 7,878/27,386（28.77%） | 7,234/27,386（26.41%） | 121,898/212,614（57.33%） |
| GiantMIDI | 新 | 8,170/27,386（29.83%） | 7,505/27,386（27.40%） | 123,560/212,614（58.11%） |

## 7. 没进总表的 key 的原因（和旧版比）

| 原因 | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI（旧 → 新） |
|---|---|---|---|
| no_artist | 6,881 个、25,178 行 → 6,851 个、25,020 行 |  | 17,149 个、75,178 行 → 17,110 个、74,783 行 |
| artist_without_works | 588 个、2,360 行 → 420 个、1,486 行 |  | 2,003 个、10,160 行 → 1,730 个、8,674 行 |
| name_mismatch_candidate | 62 个、157 行 → 62 个、157 行 |  | 164 个、566 行 → 164 个、566 行 |
| ambiguous_unresolved | 24 个、61 行 → 24 个、61 行 |  | 85 个、513 行 → 85 个、513 行 |
| alias_unverified | 24 个、100 行 → 24 个、100 行 |  | 107 个、523 行 → 105 个、519 行 |
| r3_review_reject | 0 个、0 行 → 16 个、74 行 |  | 0 个、0 行 → 22 个、114 行 |
| excluded_non_person | 7 个、378 行 → 7 个、378 行 |  | 41 个、942 行 → 41 个、942 行 |

r3 新接受的 key 原来都在 no_artist、artist_without_works 等类别里，所以这些类别变少；r3_review_reject 是复核修正表 reject 的 3 个。

## 8. 写出后随机抽 10 行核对年份

重新读入写出的 composer_master.csv，随机种子 20261119。全表的年份列都检查过，没有小数点。

| 行号 | mb_name_latin | mb_birth_year | mb_death_year | src_year_first_min_imslp | src_year_first_max_imslp | src_birth_giantmidi | src_death_giantmidi | nationality_approx |
|---|---|---|---|---|---|---|---|---|
| 340 | Filippo Azzaiolo | 1535 |  |  |  | unknown | unknown | Italy |
| 826 | Eduardo Boccalari | 1859 | 1921 |  |  | unknown | unknown | Italy |
| 905 | Bartolomeo Bortolazzi | 1773 | 1820 |  |  | 1772 | 1820 | Italy |
| 2988 | Daniel van Goens | 1858 | 1904 |  |  | unknown | unknown | Netherlands |
| 3553 | Paul Hofhaimer | 1459 | 1537 |  |  | 1459 | 1537 | Austria |
| 4162 | Theodor Krause | 1833 | 1910 |  |  | unknown | unknown |  |
| 4504 | Lorenz Lemlin |  |  |  |  | 1490 | 1540 | Germany |
| 5932 | William S. Pitts |  |  |  |  | 1830 | 1918 |  |
| 7270 | Alessandro Striggio | 1536 | 1592 |  |  | 1530 | 1592 | Italy |
| 7882 | Samuel Prowse Warren | 1841 | 1915 |  |  | 1841 | 1915 | Canada |

