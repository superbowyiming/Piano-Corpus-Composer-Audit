# 阶段 3：作曲家总表报告

- 脚本：stage3_composer_master.py，SHA-256 前 8 位 **6ba1bb63**
- 运行时间：2026-11-17 00:47:33 到 00:47:37
- 输出：out/stage3_composer/composer_master.csv（7,930 行，一个 MB 作曲家一行）、composer_not_in_master.csv、本报告。
- link_type 'part of'（area→area）按名字查到唯一的 id 356；方向 entity0 是整体、entity1 是部分。
- 只用 usable_for_corpus = yes 的匹配。标准列的值都只来自 MB；来源自己的值放在带来源后缀的 src_ 列里。
- 所有断言都通过了（不过会停，不会写出报告）：mb_gid 唯一且 7,930 行；n_rows 合计 IMSLP 25,969、MAESTRO 1,276、GiantMIDI 125,674；MAESTRO 有 gid 的改编行 47；nationality_approx 非空 IMSLP 24,952、MAESTRO 1,276、GiantMIDI 121,898 行；年份列只有整数或空；第 2 节的分层和原因表和计划一致；保留的 9 个 Subdivision 各自只对应一个 area，被上溯的 Subdivision 正好是预期的 12 个，subdivision 和 subdivision_to_country 的 key 数和行数和预期一致；和上一版总表比，只有 nationality_approx、nationality_note 变了。
- composer_map 里的生卒年、mb_area、mb_birth_place 和库里逐个比过，一致。

## 0. 和上一版总表的差异

上一版：archive/stage3_r1/composer_master.csv（2026-11-17 修改前的备份）。这次的改动：Subdivision 只原样保留 9 个（Flanders、England、Scotland、Wales、Northern Ireland、Québec、Wallonie、País Vasco、Galicia），其余上溯到最近的 Country，标记 subdivision_to_country。

- 行数：两版都是 7,930 行，mb_gid 和顺序完全相同。
- 变了的行：12 行（12 位作曲家）。
- 变了的列：nationality_approx（12 行）、nationality_note（12 行）；其他 33 列逐个值不变。

| mb_gid | 作曲家 | mb_area | nationality_approx（旧 → 新） | nationality_note（旧 → 新） |
|---|---|---|---|---|
| 06742336 | Leonhard Lechner | Baden-Württemberg | Baden-Württemberg → Germany | subdivision; birth_country_differs → subdivision_to_country; birth_country_differs |
| e09b649c | John Massengale | Georgia | Georgia → United States | subdivision → subdivision_to_country |
| 70ba0276 | Kev Pearson | Lancashire | Lancashire → United Kingdom | subdivision → subdivision_to_country |
| 744fa1ae | King Oliver | Louisiana | Louisiana → United States | subdivision → subdivision_to_country |
| 0d2e64f7 | Nils Larsen | Michigan | Michigan → United States | subdivision; birth_country_differs → subdivision_to_country; birth_country_differs |
| e80a59c4 | William Foden | Missouri | Missouri → United States | subdivision → subdivision_to_country |
| 3bcb15f7 | Giambattista De Curtis | Napoli | Napoli → Italy | subdivision → subdivision_to_country |
| 1e1b8366 | Will Wood | New Jersey | New Jersey → United States | subdivision → subdivision_to_country |
| 5be6b0cf | Lucien Denni | New York | New York → United States | subdivision; birth_country_differs → subdivision_to_country; birth_country_differs |
| 03451aeb | John Sinclair | Orkney Islands | Orkney Islands → United Kingdom | subdivision → subdivision_to_country |
| e35de8ff | C. Frank Horn | Pennsylvania | Pennsylvania → United States | subdivision → subdivision_to_country |
| 7150b338 | Michele Pesenti | Verona | Verona → Italy | subdivision → subdivision_to_country |

## 1. 覆盖率

两个分母：(甲) usable 的 key 和行；(乙) 来源的全部 key 和行（排除 excluded_non_person）。**稿子用分母 (乙)。** "作曲家数" 在各来源里按来源的 key 数（一个 key 是来源里的一个作曲家字符串）；最后一行是三个来源合起来、按 MB 作曲家（mb_gid）数。

### nationality_approx

| 来源 | (甲) key | (甲) 行 | (乙) key | (乙) 行 |
|---|---|---|---|---|
| IMSLP | 2,700/2,906（92.91%） | 24,952/25,969（96.08%） | 2,700/10,485（25.75%） | 24,952/53,825（46.36%） |
| MAESTRO | 44/44（100.00%） | 1,276/1,276（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 7,234/7,878（91.83%） | 121,898/125,674（97.00%） | 7,234/27,386（26.41%） | 121,898/212,614（57.33%） |
| 三个来源合起来（mb_gid） | 7,280/7,930（91.80%） |  |  |  |

### 生年

| 来源 | (甲) key | (甲) 行 | (乙) key | (乙) 行 |
|---|---|---|---|---|
| IMSLP | 2,739/2,906（94.25%） | 25,300/25,969（97.42%） | 2,739/10,485（26.12%） | 25,300/53,825（47.00%） |
| MAESTRO | 44/44（100.00%） | 1,276/1,276（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 7,092/7,878（90.02%） | 121,579/125,674（96.74%） | 7,092/27,386（25.90%） | 121,579/212,614（57.18%） |
| 三个来源合起来（mb_gid） | 7,135/7,930（89.97%） |  |  |  |

### 卒年

| 来源 | (甲) key | (甲) 行 | (乙) key | (乙) 行 |
|---|---|---|---|---|
| IMSLP | 2,668/2,906（91.81%） | 24,655/25,969（94.94%） | 2,668/10,485（25.45%） | 24,655/53,825（45.81%） |
| MAESTRO | 44/44（100.00%） | 1,276/1,276（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 7,066/7,878（89.69%） | 118,991/125,674（94.68%） | 7,066/27,386（25.80%） | 118,991/212,614（55.97%） |
| 三个来源合起来（mb_gid） | 7,106/7,930（89.61%） |  |  |  |

### 生卒年都有

| 来源 | (甲) key | (甲) 行 | (乙) key | (乙) 行 |
|---|---|---|---|---|
| IMSLP | 2,647/2,906（91.09%） | 24,564/25,969（94.59%） | 2,647/10,485（25.25%） | 24,564/53,825（45.64%） |
| MAESTRO | 44/44（100.00%） | 1,276/1,276（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 6,866/7,878（87.15%） | 117,736/125,674（93.68%） | 6,866/27,386（25.07%） | 117,736/212,614（55.38%） |
| 三个来源合起来（mb_gid） | 6,905/7,930（87.07%） |  |  |  |

分母 (乙)：IMSLP 10,485 个 key、53,825 行；MAESTRO 44 个、1,276 行；GiantMIDI 27,386 个、212,614 行。

## 2. 按 n_rows 分层，以及没进总表的原因

### 2.1 分层（排除项不计入；括号里是占该层的比例）

| 来源 | n_rows | key 数 | 行数 | usable 的 key | usable 的行 | high 的行 |
|---|---|---|---|---|---|---|
| IMSLP | 1 | 5,347 | 5,347 | 971/5,347（18.16%） | 971/5,347（18.16%） | 965/5,347（18.05%） |
| IMSLP | 2-9 | 3,992 | 14,750 | 1,301/3,992（32.59%） | 5,178/14,750（35.11%） | 5,156/14,750（34.96%） |
| IMSLP | 10-99 | 1,109 | 27,357 | 609/1,109（54.91%） | 15,993/27,357（58.46%） | 15,957/27,357（58.33%） |
| IMSLP | 100+ | 37 | 6,371 | 25/37（67.57%） | 3,827/6,371（60.07%） | 3,827/6,371（60.07%） |
| MAESTRO | 1 | 16 | 16 | 16/16（100.00%） | 16/16（100.00%） | 16/16（100.00%） |
| MAESTRO | 2-9 | 13 | 55 | 13/13（100.00%） | 55/55（100.00%） | 55/55（100.00%） |
| MAESTRO | 10-99 | 10 | 371 | 10/10（100.00%） | 371/371（100.00%） | 371/371（100.00%） |
| MAESTRO | 100+ | 5 | 834 | 5/5（100.00%） | 834/834（100.00%） | 834/834（100.00%） |
| GiantMIDI | 1 | 11,986 | 11,986 | 1,660/11,986（13.85%） | 1,660/11,986（13.85%） | 1,656/11,986（13.82%） |
| GiantMIDI | 2-9 | 10,931 | 41,924 | 3,463/10,931（31.68%） | 14,926/41,924（35.60%） | 14,902/41,924（35.55%） |
| GiantMIDI | 10-99 | 4,176 | 113,558 | 2,537/4,176（60.75%） | 75,312/113,558（66.32%） | 75,203/113,558（66.22%） |
| GiantMIDI | 100+ | 293 | 45,146 | 218/293（74.40%） | 33,776/45,146（74.82%） | 33,776/45,146（74.82%） |

### 2.2 没进总表的原因（排除项单列）

| 原因 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|
| no_artist（MB 里根本没有这个名字） | 6,881 个，25,178 行 | 0 个，0 行 | 17,149 个，75,178 行 |
| artist_without_works | 588 个，2,360 行 | 0 个，0 行 | 2,003 个，10,160 行 |
| name_mismatch_candidate | 62 个，157 行 | 0 个，0 行 | 164 个，566 行 |
| ambiguous_unresolved | 24 个，61 行 | 0 个，0 行 | 85 个，513 行 |
| alias_unverified | 24 个，100 行 | 0 个，0 行 | 107 个，523 行 |
| 合计 | 7,579 个，27,856 行 | 0 个，0 行 | 19,508 个，86,940 行 |
| （另）excluded_non_person，不计入分母 | 7 个，378 行 | 0 个，0 行 | 41 个，942 行 |

- IMSLP：没进总表的 27,856 行里，25,178 行（90.4%）是 MB 里根本没有这个人。
- GiantMIDI：没进总表的 86,940 行里，75,178 行（86.5%）是 MB 里根本没有这个人。
- alias_unverified 的 key 不进总表（CLAUDE.md 第 8 节），mb_ 列保留在 composer_map 里，也列在 composer_not_in_master.csv。

## 3. nationality_approx 的分布

空值写作（空）。

### 3.1 IMSLP（2,906 个 key，25,969 行；共 66 个取值）

按 key 数：

| # | nationality_approx | key 数 | 占比 |
|---|---|---|---|
| 1 | France | 441 | 15.18% |
| 2 | Germany | 423 | 14.56% |
| 3 | United States | 416 | 14.32% |
| 4 | United Kingdom | 222 | 7.64% |
| 5 | （空） | 206 | 7.09% |
| 6 | Austria | 145 | 4.99% |
| 7 | Italy | 129 | 4.44% |
| 8 | Russia | 114 | 3.92% |
| 9 | Poland | 70 | 2.41% |
| 10 | Czechia | 65 | 2.24% |
| 11 | Spain | 61 | 2.10% |
| 12 | Denmark | 54 | 1.86% |
| 13 | Belgium | 49 | 1.69% |
| 14 | Sweden | 46 | 1.58% |
| 15 | Norway | 43 | 1.48% |
| 16 | Netherlands | 39 | 1.34% |
| 17 | Brazil | 37 | 1.27% |
| 18 | Hungary | 36 | 1.24% |
| 19 | Switzerland | 30 | 1.03% |
| 20 | Argentina | 24 | 0.83% |
| 21 | Finland | 24 | 0.83% |
| 22 | Soviet Union | 23 | 0.79% |
| 23 | Mexico | 19 | 0.65% |
| 24 | Romania | 14 | 0.48% |
| 25 | Canada | 14 | 0.48% |
| 26 | Cuba | 13 | 0.45% |
| 27 | Portugal | 13 | 0.45% |
| 28 | Australia | 12 | 0.41% |
| 29 | England | 11 | 0.38% |
| 30 | Ukraine | 10 | 0.34% |

按行数：

| # | nationality_approx | 行数 | 占比 |
|---|---|---|---|
| 1 | Germany | 4,504 | 17.34% |
| 2 | France | 4,425 | 17.04% |
| 3 | United States | 2,608 | 10.04% |
| 4 | Austria | 1,915 | 7.37% |
| 5 | United Kingdom | 1,529 | 5.89% |
| 6 | Russia | 1,295 | 4.99% |
| 7 | Poland | 1,074 | 4.14% |
| 8 | （空） | 1,017 | 3.92% |
| 9 | Italy | 836 | 3.22% |
| 10 | Hungary | 824 | 3.17% |
| 11 | Brazil | 752 | 2.90% |
| 12 | Czechia | 635 | 2.45% |
| 13 | Denmark | 474 | 1.83% |
| 14 | Belgium | 464 | 1.79% |
| 15 | Switzerland | 427 | 1.64% |
| 16 | Norway | 346 | 1.33% |
| 17 | Spain | 322 | 1.24% |
| 18 | Finland | 245 | 0.94% |
| 19 | Sweden | 236 | 0.91% |
| 20 | Netherlands | 195 | 0.75% |
| 21 | Ireland | 185 | 0.71% |
| 22 | Soviet Union | 168 | 0.65% |
| 23 | Argentina | 160 | 0.62% |
| 24 | England | 132 | 0.51% |
| 25 | Romania | 125 | 0.48% |
| 26 | Ukraine | 123 | 0.47% |
| 27 | Australia | 113 | 0.44% |
| 28 | Mexico | 101 | 0.39% |
| 29 | Portugal | 81 | 0.31% |
| 30 | Cuba | 74 | 0.28% |

### 3.2 MAESTRO（44 个 key，1,276 行；共 14 个取值）

按 key 数：

| # | nationality_approx | key 数 | 占比 |
|---|---|---|---|
| 1 | Germany | 8 | 18.18% |
| 2 | Russia | 8 | 18.18% |
| 3 | France | 6 | 13.64% |
| 4 | Austria | 6 | 13.64% |
| 5 | Italy | 3 | 6.82% |
| 6 | United Kingdom | 3 | 6.82% |
| 7 | United States | 2 | 4.55% |
| 8 | Spain | 2 | 4.55% |
| 9 | Czechia | 1 | 2.27% |
| 10 | England | 1 | 2.27% |
| 11 | Hungary | 1 | 2.27% |
| 12 | Romania | 1 | 2.27% |
| 13 | Norway | 1 | 2.27% |
| 14 | Poland | 1 | 2.27% |

按行数：

| # | nationality_approx | 行数 | 占比 |
|---|---|---|---|
| 1 | Germany | 412 | 32.29% |
| 2 | Austria | 281 | 22.02% |
| 3 | Poland | 201 | 15.75% |
| 4 | Hungary | 135 | 10.58% |
| 5 | Russia | 128 | 10.03% |
| 6 | France | 54 | 4.23% |
| 7 | Italy | 33 | 2.59% |
| 8 | Spain | 9 | 0.71% |
| 9 | United Kingdom | 7 | 0.55% |
| 10 | England | 6 | 0.47% |
| 11 | Czechia | 4 | 0.31% |
| 12 | Norway | 3 | 0.24% |
| 13 | United States | 2 | 0.16% |
| 14 | Romania | 1 | 0.08% |

### 3.3 GiantMIDI（7,878 个 key，125,674 行；共 81 个取值）

按 key 数：

| # | nationality_approx | key 数 | 占比 |
|---|---|---|---|
| 1 | France | 1,190 | 15.11% |
| 2 | Germany | 1,156 | 14.67% |
| 3 | Italy | 942 | 11.96% |
| 4 | United States | 894 | 11.35% |
| 5 | United Kingdom | 679 | 8.62% |
| 6 | （空） | 644 | 8.17% |
| 7 | Austria | 308 | 3.91% |
| 8 | Spain | 204 | 2.59% |
| 9 | Russia | 173 | 2.20% |
| 10 | Belgium | 150 | 1.90% |
| 11 | Czechia | 135 | 1.71% |
| 12 | Denmark | 122 | 1.55% |
| 13 | Flanders | 115 | 1.46% |
| 14 | England | 103 | 1.31% |
| 15 | Netherlands | 103 | 1.31% |
| 16 | Poland | 101 | 1.28% |
| 17 | Sweden | 96 | 1.22% |
| 18 | Hungary | 67 | 0.85% |
| 19 | Switzerland | 63 | 0.80% |
| 20 | Brazil | 57 | 0.72% |
| 21 | Norway | 54 | 0.69% |
| 22 | Argentina | 42 | 0.53% |
| 23 | Portugal | 41 | 0.52% |
| 24 | Mexico | 36 | 0.46% |
| 25 | Canada | 36 | 0.46% |
| 26 | Finland | 34 | 0.43% |
| 27 | Soviet Union | 31 | 0.39% |
| 28 | Ireland | 28 | 0.36% |
| 29 | Japan | 25 | 0.32% |
| 30 | Ukraine | 23 | 0.29% |

按行数：

| # | nationality_approx | 行数 | 占比 |
|---|---|---|---|
| 1 | Germany | 22,994 | 18.30% |
| 2 | France | 19,762 | 15.72% |
| 3 | Italy | 15,387 | 12.24% |
| 4 | United States | 12,854 | 10.23% |
| 5 | United Kingdom | 10,242 | 8.15% |
| 6 | Austria | 7,219 | 5.74% |
| 7 | （空） | 3,776 | 3.00% |
| 8 | Russia | 3,751 | 2.98% |
| 9 | Czechia | 3,011 | 2.40% |
| 10 | Spain | 2,879 | 2.29% |
| 11 | Denmark | 2,485 | 1.98% |
| 12 | Belgium | 2,289 | 1.82% |
| 13 | Poland | 2,222 | 1.77% |
| 14 | Flanders | 1,937 | 1.54% |
| 15 | Hungary | 1,555 | 1.24% |
| 16 | Brazil | 1,462 | 1.16% |
| 17 | Switzerland | 1,384 | 1.10% |
| 18 | England | 1,352 | 1.08% |
| 19 | Sweden | 1,206 | 0.96% |
| 20 | Norway | 973 | 0.77% |
| 21 | Netherlands | 876 | 0.70% |
| 22 | Finland | 728 | 0.58% |
| 23 | Ireland | 530 | 0.42% |
| 24 | Romania | 474 | 0.38% |
| 25 | Argentina | 408 | 0.32% |
| 26 | Soviet Union | 341 | 0.27% |
| 27 | Australia | 340 | 0.27% |
| 28 | Canada | 328 | 0.26% |
| 29 | Portugal | 323 | 0.26% |
| 30 | Ukraine | 271 | 0.22% |

### 3.4 三个来源合起来，按 MB 作曲家数（7,930 位；共 81 个取值）

| # | nationality_approx | 作曲家数 | 占比 |
|---|---|---|---|
| 1 | France | 1,198 | 15.11% |
| 2 | Germany | 1,160 | 14.63% |
| 3 | Italy | 942 | 11.88% |
| 4 | United States | 901 | 11.36% |
| 5 | United Kingdom | 685 | 8.64% |
| 6 | （空） | 650 | 8.20% |
| 7 | Austria | 310 | 3.91% |
| 8 | Spain | 203 | 2.56% |
| 9 | Russia | 178 | 2.24% |
| 10 | Belgium | 150 | 1.89% |
| 11 | Czechia | 135 | 1.70% |
| 12 | Denmark | 124 | 1.56% |
| 13 | Flanders | 115 | 1.45% |
| 14 | Netherlands | 105 | 1.32% |
| 15 | England | 103 | 1.30% |
| 16 | Poland | 101 | 1.27% |
| 17 | Sweden | 96 | 1.21% |
| 18 | Hungary | 69 | 0.87% |
| 19 | Switzerland | 63 | 0.79% |
| 20 | Brazil | 58 | 0.73% |
| 21 | Norway | 54 | 0.68% |
| 22 | Argentina | 42 | 0.53% |
| 23 | Portugal | 42 | 0.53% |
| 24 | Mexico | 36 | 0.45% |
| 25 | Canada | 36 | 0.45% |
| 26 | Finland | 34 | 0.43% |
| 27 | Soviet Union | 31 | 0.39% |
| 28 | Ireland | 29 | 0.37% |
| 29 | Japan | 25 | 0.32% |
| 30 | Ukraine | 23 | 0.29% |

## 4. nationality_note 的标记

一个作曲家可以有几个标记。行数按各来源分列（不加总）。

| 标记 | 作曲家数 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| historical_state | 40 | 30 个，203 行 | 0 个，0 行 | 40 个，583 行 |
| subdivision | 239 | 20 个，170 行 | 1 个，6 行 | 239 个，3,417 行 |
| subdivision_to_country | 12 | 5 个，20 行 | 0 个，0 行 | 10 个，71 行 |
| city_to_country | 66 | 21 个，113 行 | 0 个，0 行 | 65 个，798 行 |
| no_country | 5 | 2 个，18 行 | 0 个，0 行 | 5 个，58 行 |
| birth_country_differs | 790 | 391 个，4,119 行 | 7 个，154 行 | 782 个，15,131 行 |
| （没有标记） | 6,846 | 2,466 个，21,552 行 | 37 个，1,122 行 | 6,798 个，106,587 行 |

- historical_state：area 是已不存在的国家（类型 Country 且 ended）。
- subdivision：area 是保留的 9 个 Subdivision 之一（Flanders、England、Scotland、Wales、Northern Ireland、Québec、Wallonie、País Vasco、Galicia），nationality_approx 原样照抄。
- subdivision_to_country：area 是其他 Subdivision（例如美国的州），nationality_approx 是上溯到的最近的 Country（2026-11-17 起）。
- city_to_country：area 是 City 或 Municipality，nationality_approx 是上溯到的最近的 Country。
- no_country：area 上溯不到国家（都是没有类型的 Europe），nationality_approx 留空。
- birth_country_differs：出生地今天所属的国家和 area 所属的国家没有交集（口径同计划第 2.4 节）。只作标注。

## 5. 清单

排序按三个来源的行数之和（只用于排序，不是表里的列）。

### 5.1 类型是 Subdivision 的 area

#### 5.1.1 原样保留的 9 个（nationality_approx = area，标记 subdivision）

| area | 今天所属的国家（mb_area_country，只作参考） | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| Flanders | Belgium | 1 个，1 行 |  | 115 个，1,937 行 |
| England | United Kingdom | 11 个，132 行 | 1 个，6 行 | 103 个，1,352 行 |
| Québec | Canada | 2 个，24 行 |  | 2 个，57 行 |
| Scotland | United Kingdom | 3 个，9 行 |  | 10 个，34 行 |
| Wales | United Kingdom | 2 个，3 行 |  | 5 个，29 行 |
| Wallonie | Belgium |  |  | 1 个，4 行 |
| Northern Ireland | United Kingdom |  |  | 1 个，2 行 |
| País Vasco | Spain | 1 个，1 行 |  | 1 个，1 行 |
| Galicia | Spain |  |  | 1 个，1 行 |

#### 5.1.2 上溯到国家的（原 area → nationality_approx，标记 subdivision_to_country）

| 原来的 area | nationality_approx | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| Missouri | United States |  |  | 1 个，30 行 |
| Baden-Württemberg | Germany |  |  | 1 个，14 行 |
| Lancashire | United Kingdom | 1 个，14 行 |  |  |
| New York | United States | 1 个，2 行 |  | 1 个，8 行 |
| Napoli | Italy |  |  | 1 个，7 行 |
| New Jersey | United States | 1 个，2 行 |  | 1 个，3 行 |
| Michigan | United States | 1 个，1 行 |  | 1 个，2 行 |
| Verona | Italy |  |  | 1 个，3 行 |
| Louisiana | United States |  |  | 1 个，2 行 |
| Georgia | United States |  |  | 1 个，1 行 |
| Orkney Islands | United Kingdom |  |  | 1 个，1 行 |
| Pennsylvania | United States | 1 个，1 行 |  |  |

### 5.2 由城市上溯的（City 或 Municipality → Country）

| 原来的 area | nationality_approx | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| London（City） | United Kingdom | 1 个，9 行 |  | 7 个，248 行 |
| New York（City） | United States | 3 个，26 行 |  | 6 个，121 行 |
| Chicago（City） | United States |  |  | 2 个，97 行 |
| St. Louis（City） | United States | 1 个，22 行 |  | 1 个，40 行 |
| Tehran（City） | Iran | 1 个，8 行 |  | 1 个，39 行 |
| Paris（City） | France | 2 个，11 行 |  | 9 个，34 行 |
| Boston（City） | United States | 1 个，12 行 |  | 2 个，22 行 |
| Brussels（City） | Belgium |  |  | 1 个，33 行 |
| Cambridge（City） | United States | 1 个，5 行 |  | 1 个，18 行 |
| Venezia（City） | Italy |  |  | 3 个，23 行 |
| Frankfurt (Oder)（City） | Germany |  |  | 2 个，22 行 |
| Manila（City） | Philippines | 1 个，4 行 |  | 1 个，18 行 |
| Exeter（City） | United Kingdom |  |  | 1 个，10 行 |
| Tours（City） | France |  |  | 1 个，9 行 |
| Troy（City） | United States | 1 个，4 行 |  | 1 个，5 行 |
| Mashpee（City） | United States | 1 个，1 行 |  | 2 个，7 行 |
| Edinburgh（City） | United Kingdom | 2 个，2 行 |  | 1 个，4 行 |
| Philadelphia（City） | United States | 1 个，3 行 |  | 1 个，3 行 |
| Copenhagen（City） | Denmark | 1 个，1 行 |  | 1 个，4 行 |
| Erfurt（City） | Germany |  |  | 1 个，5 行 |
| Nashville（City） | United States | 1 个，2 行 |  | 2 个，3 行 |
| Beauvais（City） | France |  |  | 1 个，4 行 |
| Christchurch（City） | New Zealand |  |  | 1 个，4 行 |
| Basel（City） | Switzerland |  |  | 1 个，3 行 |
| Rio de Janeiro（City） | Brazil | 1 个，1 行 |  | 1 个，2 行 |
| Roma（City） | Italy |  |  | 2 个，3 行 |
| Varenna（Municipality） | Italy |  |  | 1 个，3 行 |
| Cuernavaca（City） | Mexico | 1 个，1 行 |  | 1 个，1 行 |
| Kansas City（City） | United States |  |  | 1 个，2 行 |
| Montréal（City） | Canada |  |  | 1 个，2 行 |
| Sevilla（City） | Spain | 1 个，1 行 |  | 1 个，1 行 |
| Toulouse（City） | France |  |  | 1 个，2 行 |
| Amiens（City） | France |  |  | 1 个，1 行 |
| Dublin（City） | Ireland |  |  | 1 个，1 行 |
| Hanau（City） | Germany |  |  | 1 个，1 行 |
| Leipzig（City） | Germany |  |  | 1 个，1 行 |
| Minneapolis–Saint Paul（City） | United States |  |  | 1 个，1 行 |
| Toronto（City） | Canada |  |  | 1 个，1 行 |

### 5.3 已不存在的国家（原样保留）

| area | 存在年份（MB 的 area 记录） | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| Soviet Union | 1922 到 1991 | 23 个，168 行 |  | 31 个，341 行 |
| Czechoslovakia | 1918 到 1992 | 6 个，30 行 |  | 8 个，110 行 |
| East Germany | 1949 到 1990 | 1 个，5 行 |  | 1 个，132 行 |

## 6. 苏联时期的记法不统一（只列，不改）

条件：MB 生年在 1880 到 1960 之间（含两端），mb_area 是 Russia 或 Soviet Union。

| mb_area | 作曲家数 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|
| Russia | 49 | 33 个，310 行 | 1 个，5 行 | 47 个，927 行 |
| Soviet Union | 28 | 21 个，116 行 | 0 个，0 行 | 28 个，269 行 |

Russia，按行数前 15（排序用三个来源行数之和）：

| # | 作曲家 | 生卒 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|---|
| 1 | Sergei Prokofiev | 1891-1953 | 35 | 0 | 118 |
| 2 | Nicolai Myaskovsky | 1881-1950 | 25 | 0 | 94 |
| 3 | Igor Stravinsky | 1882-1971 | 10 | 0 | 109 |
| 4 | Nikolai Medtner | 1880-1951 | 40 | 5 | 71 |
| 5 | Dmitri Shostakovich | 1906-1975 | 8 | 0 | 79 |
| 6 | Samuil Feinberg | 1890-1962 | 25 | 0 | 37 |
| 7 | Alexei Stanchinsky | 1888-1914 | 24 | 0 | 27 |
| 8 | Nikolai Roslavets | 1881-1944 | 13 | 0 | 37 |
| 9 | Alexander Krein | 1883-1951 | 10 | 0 | 39 |
| 10 | Anatoly Alexandrov | 1888-1982 | 16 | 0 | 29 |
| 11 | Alexander Tcherepnin | 1899-1977 | 18 | 0 | 25 |
| 12 | Mikhail Gnessin | 1883-1957 | 0 | 0 | 41 |
| 13 | Leonid Sabaneyev | 1881-1968 | 15 | 0 | 21 |
| 14 | Joseph Achron | 1886-1943 | 4 | 0 | 31 |
| 15 | Valery Zhelobinsky | 1913-1946 | 8 | 0 | 14 |

Soviet Union，按行数前 15（排序用三个来源行数之和）：

| # | 作曲家 | 生卒 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|---|
| 1 | Leonid Polovinkin | 1894-1949 | 35 | 0 | 48 |
| 2 | Arthur Vincent Lourié | 1892-1966 | 19 | 0 | 34 |
| 3 | Polad Bülbüloğlu | 1945- | 1 | 0 | 27 |
| 4 | Vissarion Shebalin | 1902-1963 | 3 | 0 | 22 |
| 5 | Alexander Mosolov | 1900-1973 | 8 | 0 | 16 |
| 6 | Matvey Blanter | 1903-1990 | 8 | 0 | 15 |
| 7 | Sergei Protopopov | 1893-1954 | 4 | 0 | 10 |
| 8 | Alexander Veprik | 1899-1958 | 5 | 0 | 9 |
| 9 | Yuri Vladimirovich Kochurov | 1907-1952 | 2 | 0 | 11 |
| 10 | Yuri Shaporin | 1887-1966 | 4 | 0 | 9 |
| 11 | Vladimir Vladimirovich Shcherbachov | 1889-1952 | 5 | 0 | 8 |
| 12 | Aleksander Tsfasman | 1906-1971 | 6 | 0 | 7 |
| 13 | Klementy Korchmarev | 1899-1958 | 2 | 0 | 8 |
| 14 | Isaak Dunayevsky | 1900-1955 | 2 | 0 | 7 |
| 15 | Aleksandr Levin | 1886-1960 | 4 | 0 | 4 |

## 7. 生年分布（50 年一段）

| 生年 | IMSLP key | IMSLP 行 | MAESTRO key | MAESTRO 行 | GiantMIDI key | GiantMIDI 行 |
|---|---|---|---|---|---|---|
| 1050 到 1099 | 0 | 0 | 0 | 0 | 1 | 1 |
| 1200 到 1249 | 0 | 0 | 0 | 0 | 3 | 7 |
| 1250 到 1299 | 0 | 0 | 0 | 0 | 1 | 3 |
| 1300 到 1349 | 0 | 0 | 0 | 0 | 2 | 35 |
| 1350 到 1399 | 0 | 0 | 0 | 0 | 15 | 374 |
| 1400 到 1449 | 0 | 0 | 0 | 0 | 31 | 690 |
| 1450 到 1499 | 0 | 0 | 0 | 0 | 102 | 1,482 |
| 1500 到 1549 | 2 | 3 | 0 | 0 | 191 | 3,802 |
| 1550 到 1599 | 2 | 2 | 1 | 1 | 302 | 4,687 |
| 1600 到 1649 | 2 | 2 | 0 | 0 | 234 | 2,673 |
| 1650 到 1699 | 11 | 29 | 6 | 194 | 372 | 8,255 |
| 1700 到 1749 | 98 | 435 | 2 | 41 | 506 | 7,755 |
| 1750 到 1799 | 252 | 2,773 | 6 | 390 | 657 | 12,330 |
| 1800 到 1849 | 739 | 10,464 | 16 | 484 | 1,449 | 32,402 |
| 1850 到 1899 | 1,387 | 10,390 | 12 | 165 | 2,714 | 40,598 |
| 1900 到 1949 | 170 | 550 | 1 | 1 | 374 | 3,138 |
| 1950 到 1999 | 74 | 627 | 0 | 0 | 134 | 3,221 |
| 2000 到 2049 | 2 | 25 | 0 | 0 | 4 | 126 |
| （生年空） | 167 | 669 | 0 | 0 | 786 | 4,095 |

## 8. 已知问题

### 8.1 area 是 Europe（上溯不到国家，nationality_approx 留空）

| 来源 | key | mb_area | 行数 |
|---|---|---|---|
| IMSLP | Galos, Giselle | Europe | 17 |
| IMSLP | Giornovichi, Giovanni Mane | Europe | 1 |
| GiantMIDI | Giornovichi, Giovanni Mane | Europe | 21 |
| GiantMIDI | Galos, Giselle | Europe | 17 |
| GiantMIDI | Du Puy, Edouard | Europe | 11 |
| GiantMIDI | Gervasio, Giovanni Battista | Europe | 8 |
| GiantMIDI | Hueffer, Francis | Europe | 1 |

### 8.2 MAESTRO 标错作曲家的 5 行（用户决定不改，方案 (b)）

这 5 行在总表里仍算在 MAESTRO 写的作曲家名下；作曲家集合、国籍、生卒年不受影响，有关作曲家的 MAESTRO 行数最多差 2 行。

| MAESTRO 写的作曲家 | 标题 | 实际 | 总表里算在 | 作品层 | 作品 |
|---|---|---|---|---|---|
| Claude Debussy | Barcarolle, Op. 60 | Frédéric Chopin | Claude Debussy | override_reject | （无） |
| Frédéric Chopin | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | Ludwig van Beethoven | Frédéric Chopin | override_reject | （无） |
| Frédéric Chopin | Preludes, Book II, L 123, VI. Général Lavine - eccentric | Claude Debussy | Frédéric Chopin | override_reject | （无） |
| Domenico Scarlatti | Sonata in D Major, K. 576 | Wolfgang Amadeus Mozart | Domenico Scarlatti | override_reject | （无） |
| Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | Franz Liszt (based on Schubert) | Franz Schubert | override_use_work_gid | Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito |

### 8.3 一个 mb_gid 对应几个 key（总表里合并成一行，这次不改）

| 来源 | mb_gid | MB 名字 | key |
|---|---|---|---|
| IMSLP | 5e18118a | Carl Gänschals | Espen, Theodor（5 行，alias）；Gänschals, Carl（19 行，imslp_url） |
| IMSLP | 8255db36 | Johann Strauss II | Strauss Jr., Johann（3 行，imslp_url）；Strauss, J.（1 行，alias） |
| IMSLP | 85d783d6 | Jules Massenet | Massenet, J.（1 行，alias）；Massenet, Jules（13 行，imslp_url） |
| GiantMIDI | 64e8b193 | Guillaume Legrant | Legrant, Guillaume（1 行，sort_name）；Legrant, Johannes（14 行，imslp_url） |
| GiantMIDI | 77f5bb49 | Manuel Fernández Caballero | Caballero, Manuel Fernandez（3 行，name）；Fernández Caballero, Manuel（7 行，imslp_url） |
| GiantMIDI | 9a7b86f2 | Carl Møller | Moller, Carl（3 行，sort_name）；Möller, Carl（2 行，sort_name） |
| GiantMIDI | a67de740 | Henry Smart | Smart, Henry（2 行，sort_name）；Smart, Henry Thomas（25 行，imslp_url） |
| GiantMIDI | b5a3ec3e | Carlos García Tolsa | Garcia Tolsa, Carlos（13 行，sort_name）；Tolsa, Carlos Garcia（1 行，name） |
| GiantMIDI | e9ce6c8e | Karl Höller | Höller, Georg（1 行，imslp_url）；Höller, Karl（1 行，sort_name） |

其中 Höller, Georg / Höller, Karl 和 Legrant, Guillaume / Legrant, Johannes 看起来是两个人配到了同一个 MB 条目（Claude 的推测，没有查证），留给作曲家层复核。

### 8.4 只当改编者的人（不进总表）

| 改编者 | mb_gid | MAESTRO 改编行 |
|---|---|---|
| Mikhail Pletnev | c3f0d6a4 | 6 |
| Egon Petri | ee93120f | 2 |
| György Cziffra | 88f4b33d | 1 |
| Vyacheslav Gryaznov | 1ce79e06 | 1 |
| Myra Hess | （阶段 1 没有匹配） | 1 |

MAESTRO 有 gid 的改编行共 47 行：37 行挂在总表里已有的作曲家上（n_rows_maestro_arranger），10 行属于上面只当改编者的 4 位。另有 Myra Hess 1 行没有 gid。

### 8.5 带 year_conflict 的 key（usable，进总表，any_year_conflict = yes）

| 来源 | key 数 | 行数 |
|---|---|---|
| IMSLP | 12 个 | 64 行 |
| MAESTRO | 0 个 | 0 行 |
| GiantMIDI | 17 个 | 137 行 |

总表里 any_year_conflict = yes 的作曲家：29 位。

### 8.6 MB 生年早于 1250 或晚于 1999 的作曲家（只列，不改）

每个来源一格：key（method，行数），一个 gid 对应几个 key 时用 "；" 分开。

| mb_gid | MB 名字 | 生卒 | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|---|---|
| 77551fb6-2d8a-41f5-ac31-5142bb413502 | Pierre Abélard | 1079-1142 |  |  | Abelardus, Petrus（imslp_url，1 行） |
| 2800ff57-0ebb-4c39-8fd2-4059bf80c9b3 | Theobald I of Navarre | 1201-1253 |  |  | De Champagne, Thibaut（alias，1 行） |
| bb9b6801-0503-4ad4-a1ac-4ebcb8bb6dcb | Colin Muset | 1210- |  |  | Muset, Colin（imslp_url，1 行） |
| 43a73eb8-0028-4aa8-a035-89cf466ccc16 | Adam de la Halle | 1237-1288 |  |  | Halle, Adam de la（imslp_url，5 行） |
| 8aee032e-c3fc-4d7c-a850-b259e02b2bc8 | Benjamin Beckman | 2000- | Beckman, Benjamin S.（imslp_url，2 行） |  | Beckman, Benjamin S.（imslp_url，4 行） |
| d99334fa-3470-40de-a419-659d466dcf91 | Charles Thuillier | 2003- |  |  | Thuillier, Charles（sort_name，1 行） |
| c93e9b9b-3ab8-4441-a37b-b6f5fcd300b3 | Anish Dhanrajani | 2005- | Dhanrajani, Anish（imslp_url，23 行） |  | Dhanrajani, Anish（imslp_url，120 行） |
| 360072f9-b469-4ede-a13b-feb403ec0d7f | Galileo Galilei | 2007- |  |  | Galilei, Galileo（name，1 行） |

共 8 位：早于 1250 的 4 位，晚于 1999 的 4 位。

## 9. 稿子里的局限说明（草稿）

### 中文

MusicBrainz 没有国籍字段。本文用 MusicBrainz 的 area 字段近似国籍：按 MusicBrainz 的说明，area 是该艺人最主要被认同的地区，常常但不一定是其出生国家（https://musicbrainz.org/doc/Artist）。我们照 MusicBrainz 的记录使用这一字段，没有按今天的国界改写：England、Flanders 这类地区和 Soviet Union 这样已不存在的国家都原样保留；记录为城市或普通行政区（例如美国的州）的，归到其所在的国家。MusicBrainz 对早期作曲家多半仍使用现代国名（例如 Buxtehude，1637-1707，记为 Germany；Dufay，1397-1474，记为 France），同一时期的作曲家记法也不完全统一（在 area 记为 Russia 或 Soviet Union、生于 1880 到 1960 年的作曲家中，49 位记为 Russia，28 位记为 Soviet Union）。因此这一列反映的是 MusicBrainz 的认定，而不是严格的历史政治归属。

### English

MusicBrainz does not record nationality. We approximate it with the MusicBrainz area field, which MusicBrainz describes as the area with which an artist is primarily identified; this is often, but not always, the artist's country of birth (https://musicbrainz.org/doc/Artist). We use the area as recorded and do not map it onto present-day borders: regions such as England or Flanders and former states such as the Soviet Union are kept as they are, while areas recorded as cities or as ordinary administrative subdivisions (e.g. US states) are assigned to the country that contains them. For early composers MusicBrainz mostly uses modern country names (e.g. Buxtehude, 1637-1707, is listed under Germany and Dufay, 1397-1474, under France), and composers of the same period are not recorded consistently (among the composers born between 1880 and 1960 whose area is Russia or the Soviet Union, 49 are listed under Russia and 28 under the Soviet Union). The column therefore reflects MusicBrainz's attribution rather than a strict historical or political affiliation.

（第 6 节两组的例子：Russia 有 Sergei Prokofiev、Nicolai Myaskovsky；Soviet Union 有 Leonid Polovinkin、Arthur Vincent Lourié。）

## 10. 写出后随机抽 10 行核对年份

重新读入写出的 composer_master.csv，用固定的随机种子 20261116 抽 10 行。全表的年份列也检查过：没有小数点，mb_birth_year、mb_death_year、src_year_first_min_imslp、src_year_first_max_imslp 只有整数或空；src_birth_giantmidi、src_death_giantmidi 是 GiantMIDI 原表的文字，只有整数或 "unknown"（几个 key 合并时用 "; " 连接）。

| 行号 | mb_name_latin | mb_birth_year | mb_death_year | src_year_first_min_imslp | src_year_first_max_imslp | src_birth_giantmidi | src_death_giantmidi | nationality_approx |
|---|---|---|---|---|---|---|---|---|
| 1725 | Mac Darden |  |  |  |  | unknown | unknown |  |
| 1754 | Thomas Davis |  |  |  |  | unknown | unknown |  |
| 2765 | Bernardo Gianoncelli |  |  |  |  | unknown | unknown | Italy |
| 3315 | Hans Heselloher |  | 1484 |  |  | unknown | unknown | Germany |
| 4132 | Juan José Landaeta | 1780 | 1814 |  |  | 1780 | 1814 | Venezuela |
| 5207 | Christoph Nichelmann | 1717 | 1762 |  |  | 1717 | 1762 | Germany |
| 5302 | Atai Ogonbaev |  |  |  |  | unknown | unknown |  |
| 7021 | Wilhelm Taubert | 1811 | 1891 | 1830 | 1881 | 1811 | 1891 | Germany |
| 7624 | Adam Tadeusz Wieniawski | 1879 | 1950 |  |  | unknown | unknown | Poland |
| 7753 | Shin-Itchiro Yokoyama | 1956 |  | 2001 | 2012 | unknown | unknown | Japan |

这 10 行里有没有 "数字.数字" 形式的年份：没有。（行号是 CSV 文件里的行号，表头是第 1 行。）
