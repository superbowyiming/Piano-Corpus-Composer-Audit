# 合并国籍分布：MB 国籍为主，MB 没有时用 IMSLP 国籍分类

**服务于用途 A（会议报告和博士论文的语料库章节）。** 不联网，只读存盘结果和本地 MB 库；没有改冻结数据和任何现有文件。

- 脚本：bias_nationality_merged.py（SHA-256 前 8 位 e23749fa），运行时间 2026-11-30 02:44（本机时间）。
- 逐人表：out/bias_chapter/nationality_merged_persons.csv。对照表：validation/imslp_category_map.csv（76201c4a）。

## 用户 2026-11-24 的决定

每位作曲家进分布的国籍：MB 有国籍（nationality_approx）就用 MB；MB 没有、有 IMSLP 国籍分类的，用对照后的 IMSLP 分类；两边都有但不一致的照 MB，不逐个判断。一人有几个 IMSLP 分类的，先对照、去掉重复，再按 1/n 分摊。Wikidata 不并进来，仍只作稳健性检验。这条取代 2026-11-23"IMSLP 国籍分类不和 MB 国籍合并、'至少一个来源有'只作覆盖率"那条。

## 数据来源说明

- **名单**：IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表（作者论文称人工核对过）、MAESTRO、SMD、MAPS (MUS subset; since 2026-11-29 including the prefixes br and bk, author's decision of 2026-11-29: br is Brahms, bk counts five composers, Keller unidentified)、PBSCR 元数据全集；分母和去掉非人名的口径和 CLAUDE.md 第 0 节相同。
- **国籍来源**：MB 国籍（nationality_approx，取自冻结的 composer_master.csv；GiantMIDI 作者作曲家表照 bias_nationality_comparison_r3.py 用 build_mb_part 从 MB 取）；IMSLP 国籍分类（前几轮存盘的成员名单，130 个分类），经对照表对到合并标签。Wikidata 公民身份（P27）不用。
- **配对方式**：MB 经本项目的配对（冻结的 r3 对照表套用复核修正表；MAESTRO 用现有对照表；SMD、MAPS 用聊天里的 Claude 2026-11-23 核对过的建议作曲家；PBSCR 2026-11-26 起用自己的配对：out/stage1_composer/composer_map_pbscr.csv 套用 validation/pbscr_review.csv，不在冻结总表里的 47 位 MB 作曲家用 build_mb_part 取国籍）。IMSLP 分类逐字对 IMSLP key；GiantMIDI 作者作曲家表先逐字对 key、再经 MB 作曲家的 IMSLP 链接，MAESTRO、SMD、MAPS 经 MB 作曲家的 IMSLP 链接（只认正好一个分类页），和以前的脚本相同。 Since 2026-11-29 the MAPS composers of br and bk are those confirmed by the author (full MB ids in bias_new_corpora.MAPS_PREFIX); for MAPS composers with no IMSLP link in MusicBrainz, the IMSLP key is taken from the archived IMSLP category page and IMSLP categories are looked up by that key (Leonard, Robert; Heller, Max Paul, who has no MB entry). MAESTRO since 2026-11-29: the row Niccolo Paganini / Franz Liszt is credited to Liszt (author's decision of 2026-11-28).
- **对照表**：规则 1 对到 MB 的国家名；规则 2 对到 MB 保留的 Subdivision（England、Scotland、Wales、Flanders、Wallonie、Galicia、País Vasco）和 United Kingdom、Ireland；规则 3 把历史或地区标签并进今天的国家，Soviet people 对到 Soviet Union；规则 4（Unaffiliated people、Other nationality people）算没有国籍；规则 5 找不到对应 MB 国家名的保留原标签，单列。
- **不一致**：两边都有时，MB 国籍不在对照后的 IMSLP 标签里就算不一致，按标签逐字比较。England 和 United Kingdom 这类在 nationality_approx 里本来就是不同标签，也算不一致。
- 百分比从原始分数舍入，两位小数。

## IMSLP 钢琴曲表

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 2,830 | 26.99% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 5,507 | 52.52% |
| 两边都没有 | 2,148 | 20.49% |
| 合计 | 10,485 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 8 人，对照后算没有国籍。所以有国籍的是 8,329 人（79.44%）：来自 MB 2,830，来自 IMSLP 5,499。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 10,485（含两边都没有的）；占有国籍的用 8,329；只用 MB 的比例用 MB 有国籍的 2,830。只用 MB 的数字和 nationality_comparison_r3.md 2.1 节逐行相同（81 个国籍，加合计行）。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| United States | 428 | 897 | 1,325 | 12.64% | 15.91% | 428 | 15.12% |
| France | 458 | 748.58 | 1,206.58 | 11.51% | 14.49% | 458 | 16.18% |
| Germany | 436 | 684.25 | 1,120.25 | 10.68% | 13.45% | 436 | 15.41% |
| Brazil | 41 | 831 | 872 | 8.32% | 10.47% | 41 | 1.45% |
| United Kingdom | 233 | 137.42 | 370.42 | 3.53% | 4.45% | 233 | 8.23% |
| Italy | 133 | 217.50 | 350.50 | 3.34% | 4.21% | 133 | 4.70% |
| Poland | 76 | 217 | 293 | 2.79% | 3.52% | 76 | 2.69% |
| Austria | 148 | 121.67 | 269.67 | 2.57% | 3.24% | 148 | 5.23% |
| Russia | 121 | 141.25 | 262.25 | 2.50% | 3.15% | 121 | 4.28% |
| England | 11 | 222.42 | 233.42 | 2.23% | 2.80% | 11 | 0.39% |
| Spain | 61 | 162.58 | 223.58 | 2.13% | 2.68% | 61 | 2.16% |
| Czechia | 71 | 97.17 | 168.17 | 1.60% | 2.02% | 71 | 2.51% |
| Belgium | 62 | 44.33 | 106.33 | 1.01% | 1.28% | 62 | 2.19% |
| Netherlands | 43 | 62.50 | 105.50 | 1.01% | 1.27% | 43 | 1.52% |
| Denmark | 53 | 39 | 92 | 0.88% | 1.10% | 53 | 1.87% |
| Hungary | 37 | 43.33 | 80.33 | 0.77% | 0.96% | 37 | 1.31% |
| Argentina | 24 | 54.33 | 78.33 | 0.75% | 0.94% | 24 | 0.85% |
| Canada | 18 | 59 | 77 | 0.73% | 0.92% | 18 | 0.64% |
| Norway | 43 | 34 | 77 | 0.73% | 0.92% | 43 | 1.52% |
| Sweden | 47 | 24 | 71 | 0.68% | 0.85% | 47 | 1.66% |
| Switzerland | 33 | 37.50 | 70.50 | 0.67% | 0.85% | 33 | 1.17% |
| Australia | 13 | 49.33 | 62.33 | 0.59% | 0.75% | 13 | 0.46% |
| Soviet Union | 25 | 32.67 | 57.67 | 0.55% | 0.69% | 25 | 0.88% |
| Ecuador | 1 | 51.33 | 52.33 | 0.50% | 0.63% | 1 | 0.04% |
| Mexico | 19 | 32 | 51 | 0.49% | 0.61% | 19 | 0.67% |
| 其余 71 个标签 | 195 | 457.83 | 652.83 | 6.23% | 7.84% | 195 | 6.89% |
| 合计（有国籍） | 2,830 | 5,499 | 8,329 | 79.44% | 100.00% | 2,830 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 2,793 人里，不一致 287 人（10.28%）；照决定都用 MB。

| MB 国籍 | IMSLP 原标签 | 人数 |
|---|---|---|
| United Kingdom | English people | 159 |
| United Kingdom | Scottish people | 9 |
| Czechoslovakia | Czech people | 6 |
| United Kingdom | English people; German people | 6 |
| United States | English people | 6 |
| Austria | German people | 5 |
| United Kingdom | English people; Irish people | 5 |
| United Kingdom | American people; English people | 4 |
| France | Spanish people | 3 |
| Soviet Union | Russian people | 3 |

### 5. 对照表规则 5 单列的标签

| IMSLP 原标签 | 带这个标签的人（全部） | 其中来源是 IMSLP 的人 | 进分布的权重 |
|---|---|---|---|
| Hong Konger people | 4 | 4 | 4 |
| Korean people | 5 | 5 | 2.50 |

## GiantMIDI 候选表（2026 年复现）

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 7,454 | 27.22% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 14,281 | 52.15% |
| 两边都没有 | 5,651 | 20.63% |
| 合计 | 27,386 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 18 人，对照后算没有国籍。所以有国籍的是 21,717 人（79.30%）：来自 MB 7,454，来自 IMSLP 14,263。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 27,386（含两边都没有的）；占有国籍的用 21,717；只用 MB 的比例用 MB 有国籍的 7,454。只用 MB 的数字和 nationality_comparison_r3.md 2.1 节逐行相同（81 个国籍，加合计行）。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 1,188 | 2,241 | 3,429 | 12.52% | 15.79% | 1,188 | 15.94% |
| United States | 921 | 2,252.42 | 3,173.42 | 11.59% | 14.61% | 921 | 12.36% |
| France | 1,223 | 1,779.92 | 3,002.92 | 10.97% | 13.83% | 1,223 | 16.41% |
| Italy | 964 | 1,524.83 | 2,488.83 | 9.09% | 11.46% | 964 | 12.93% |
| United Kingdom | 709 | 494.33 | 1,203.33 | 4.39% | 5.54% | 709 | 9.51% |
| Brazil | 62 | 1,017.50 | 1,079.50 | 3.94% | 4.97% | 62 | 0.83% |
| England | 105 | 778.83 | 883.83 | 3.23% | 4.07% | 105 | 1.41% |
| Austria | 318 | 398.67 | 716.67 | 2.62% | 3.30% | 318 | 4.27% |
| Spain | 209 | 449.08 | 658.08 | 2.40% | 3.03% | 209 | 2.80% |
| Poland | 108 | 388.50 | 496.50 | 1.81% | 2.29% | 108 | 1.45% |
| Russia | 179 | 275.50 | 454.50 | 1.66% | 2.09% | 179 | 2.40% |
| Czechia | 144 | 241.17 | 385.17 | 1.41% | 1.77% | 144 | 1.93% |
| Belgium | 160 | 223.67 | 383.67 | 1.40% | 1.77% | 160 | 2.15% |
| Netherlands | 106 | 204.67 | 310.67 | 1.13% | 1.43% | 106 | 1.42% |
| Denmark | 126 | 163.92 | 289.92 | 1.06% | 1.33% | 126 | 1.69% |
| Switzerland | 65 | 124.83 | 189.83 | 0.69% | 0.87% | 65 | 0.87% |
| Hungary | 70 | 98.67 | 168.67 | 0.62% | 0.78% | 70 | 0.94% |
| Sweden | 97 | 65.42 | 162.42 | 0.59% | 0.75% | 97 | 1.30% |
| Canada | 37 | 123 | 160 | 0.58% | 0.74% | 37 | 0.50% |
| Argentina | 42 | 100.33 | 142.33 | 0.52% | 0.66% | 42 | 0.56% |
| Portugal | 40 | 81.83 | 121.83 | 0.44% | 0.56% | 40 | 0.54% |
| Flanders | 115 | 4.50 | 119.50 | 0.44% | 0.55% | 115 | 1.54% |
| Norway | 54 | 65.50 | 119.50 | 0.44% | 0.55% | 54 | 0.72% |
| Australia | 21 | 85.67 | 106.67 | 0.39% | 0.49% | 21 | 0.28% |
| Mexico | 35 | 61 | 96 | 0.35% | 0.44% | 35 | 0.47% |
| 其余 86 个标签 | 356 | 1,018.25 | 1,374.25 | 5.02% | 6.33% | 356 | 4.78% |
| 合计（有国籍） | 7,454 | 14,263 | 21,717 | 79.30% | 100.00% | 7,454 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 7,272 人里，不一致 888 人（12.21%）；照决定都用 MB。

| MB 国籍 | IMSLP 原标签 | 人数 |
|---|---|---|
| United Kingdom | English people | 507 |
| Flanders | Belgian people | 48 |
| United Kingdom | Scottish people | 16 |
| Flanders | Dutch people | 15 |
| United Kingdom | American people; English people | 11 |
| Austria | German people | 10 |
| France | Italian people | 10 |
| United States | English people | 10 |
| Czechoslovakia | Czech people | 8 |
| Flanders | Belgian people; Dutch people | 7 |

### 5. 对照表规则 5 单列的标签

| IMSLP 原标签 | 带这个标签的人（全部） | 其中来源是 IMSLP 的人 | 进分布的权重 |
|---|---|---|---|
| Hong Konger people | 5 | 5 | 5 |
| Korean people | 10 | 9 | 4.33 |

## GiantMIDI 作者作曲家表

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 1,557 | 55.95% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 952 | 34.21% |
| 两边都没有 | 274 | 9.85% |
| 合计 | 2,783 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 1 人，对照后算没有国籍。所以有国籍的是 2,508 人（90.12%）：来自 MB 1,557，来自 IMSLP 951。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 2,783（含两边都没有的）；占有国籍的用 2,508；只用 MB 的比例用 MB 有国籍的 1,557。只用 MB 的数字和 nationality_comparison_r3.md 2.1 节逐行相同（81 个国籍，加合计行）。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 256 | 168.83 | 424.83 | 15.27% | 16.94% | 256 | 16.44% |
| France | 272 | 134.33 | 406.33 | 14.60% | 16.20% | 272 | 17.47% |
| United States | 176 | 167.75 | 343.75 | 12.35% | 13.71% | 176 | 11.30% |
| Italy | 123 | 55.50 | 178.50 | 6.41% | 7.12% | 123 | 7.90% |
| United Kingdom | 127 | 15 | 142 | 5.10% | 5.66% | 127 | 8.16% |
| Russia | 78 | 49 | 127 | 4.56% | 5.06% | 78 | 5.01% |
| Austria | 70 | 22 | 92 | 3.31% | 3.67% | 70 | 4.50% |
| Poland | 49 | 38.33 | 87.33 | 3.14% | 3.48% | 49 | 3.15% |
| Spain | 42 | 17.75 | 59.75 | 2.15% | 2.38% | 42 | 2.70% |
| England | 10 | 44.83 | 54.83 | 1.97% | 2.19% | 10 | 0.64% |
| Belgium | 42 | 11.50 | 53.50 | 1.92% | 2.13% | 42 | 2.70% |
| Czechia | 35 | 11.33 | 46.33 | 1.66% | 1.85% | 35 | 2.25% |
| Norway | 24 | 12 | 36 | 1.29% | 1.44% | 24 | 1.54% |
| Netherlands | 15 | 20 | 35 | 1.26% | 1.40% | 15 | 0.96% |
| Hungary | 22 | 11.83 | 33.83 | 1.22% | 1.35% | 22 | 1.41% |
| Brazil | 16 | 17 | 33 | 1.19% | 1.32% | 16 | 1.03% |
| Sweden | 21 | 8.50 | 29.50 | 1.06% | 1.18% | 21 | 1.35% |
| Denmark | 18 | 8.50 | 26.50 | 0.95% | 1.06% | 18 | 1.16% |
| Australia | 8 | 16.83 | 24.83 | 0.89% | 0.99% | 8 | 0.51% |
| Soviet Union | 14 | 9.17 | 23.17 | 0.83% | 0.92% | 14 | 0.90% |
| Switzerland | 13 | 6.83 | 19.83 | 0.71% | 0.79% | 13 | 0.83% |
| Ukraine | 8 | 10 | 18 | 0.65% | 0.72% | 8 | 0.51% |
| Finland | 15 | 1 | 16 | 0.57% | 0.64% | 15 | 0.96% |
| Argentina | 8 | 7.50 | 15.50 | 0.56% | 0.62% | 8 | 0.51% |
| Canada | 3 | 12.50 | 15.50 | 0.56% | 0.62% | 3 | 0.19% |
| 其余 46 个标签 | 92 | 73.17 | 165.17 | 5.93% | 6.59% | 92 | 5.91% |
| 合计（有国籍） | 1,557 | 951 | 2,508 | 90.12% | 100.00% | 1,557 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 1,537 人里，不一致 154 人（10.02%）；照决定都用 MB。

| MB 国籍 | IMSLP 原标签 | 人数 |
|---|---|---|
| United Kingdom | English people | 96 |
| United Kingdom | English people; German people | 4 |
| United Kingdom | English people; Irish people | 4 |
| United Kingdom | Scottish people | 3 |
| Austria | German people | 2 |
| Flanders | Belgian people | 2 |
| Flanders | Belgian people; Dutch people | 2 |
| France | Spanish people | 2 |
| United Kingdom | American people; English people | 2 |
| Austria | Belgian people; German people | 1 |

### 5. 对照表规则 5 单列的标签

这个名单里没有。

## MAESTRO

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 43 | 100.00% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 0 | 0.00% |
| 两边都没有 | 0 | 0.00% |
| 合计 | 43 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 0 人，对照后算没有国籍。所以有国籍的是 43 人（100.00%）：来自 MB 43，来自 IMSLP 0。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 43（含两边都没有的）；占有国籍的用 43；只用 MB 的比例用 MB 有国籍的 43。只用 MB 的数字和 nationality_comparison_r3.md 2.1 节逐行相同（81 个国籍，加合计行）。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 8 | 0 | 8 | 18.60% | 18.60% | 8 | 18.60% |
| Russia | 8 | 0 | 8 | 18.60% | 18.60% | 8 | 18.60% |
| Austria | 6 | 0 | 6 | 13.95% | 13.95% | 6 | 13.95% |
| France | 6 | 0 | 6 | 13.95% | 13.95% | 6 | 13.95% |
| United Kingdom | 3 | 0 | 3 | 6.98% | 6.98% | 3 | 6.98% |
| Italy | 2 | 0 | 2 | 4.65% | 4.65% | 2 | 4.65% |
| Spain | 2 | 0 | 2 | 4.65% | 4.65% | 2 | 4.65% |
| United States | 2 | 0 | 2 | 4.65% | 4.65% | 2 | 4.65% |
| Czechia | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| England | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| Hungary | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| Norway | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| Poland | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| Romania | 1 | 0 | 1 | 2.33% | 2.33% | 1 | 2.33% |
| 合计（有国籍） | 43 | 0 | 43 | 100.00% | 100.00% | 43 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 43 人里，不一致 3 人（6.98%）；照决定都用 MB。

| MB 国籍 | IMSLP 原标签 | 人数 |
|---|---|---|
| United Kingdom | English people | 2 |
| United Kingdom | English people; German people | 1 |

### 5. 对照表规则 5 单列的标签

这个名单里没有。

## SMD

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 11 | 100.00% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 0 | 0.00% |
| 两边都没有 | 0 | 0.00% |
| 合计 | 11 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 0 人，对照后算没有国籍。所以有国籍的是 11 人（100.00%）：来自 MB 11，来自 IMSLP 0。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 11（含两边都没有的）；占有国籍的用 11；只用 MB 的比例用 MB 有国籍的 11。只用 MB 的数字这个名单没有可比的旧表。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 3 | 0 | 3 | 27.27% | 27.27% | 3 | 27.27% |
| Austria | 2 | 0 | 2 | 18.18% | 18.18% | 2 | 18.18% |
| Hungary | 2 | 0 | 2 | 18.18% | 18.18% | 2 | 18.18% |
| Russia | 2 | 0 | 2 | 18.18% | 18.18% | 2 | 18.18% |
| France | 1 | 0 | 1 | 9.09% | 9.09% | 1 | 9.09% |
| Poland | 1 | 0 | 1 | 9.09% | 9.09% | 1 | 9.09% |
| 合计（有国籍） | 11 | 0 | 11 | 100.00% | 100.00% | 11 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 11 人里，不一致 0 人（0.00%）；照决定都用 MB。

### 5. 对照表规则 5 单列的标签

这个名单里没有。

## MAPS（MUS 子集）

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 21 | 87.50% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 2 | 8.33% |
| 两边都没有 | 1 | 4.17% |
| 合计 | 24 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 0 人，对照后算没有国籍。所以有国籍的是 23 人（95.83%）：来自 MB 21，来自 IMSLP 2。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 24（含两边都没有的）；占有国籍的用 23；只用 MB 的比例用 MB 有国籍的 21。只用 MB 的数字这个名单没有可比的旧表。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 9 | 2 | 11 | 45.83% | 47.83% | 9 | 42.86% |
| Austria | 3 | 0 | 3 | 12.50% | 13.04% | 3 | 14.29% |
| Russia | 3 | 0 | 3 | 12.50% | 13.04% | 3 | 14.29% |
| Spain | 2 | 0 | 2 | 8.33% | 8.70% | 2 | 9.52% |
| France | 1 | 0 | 1 | 4.17% | 4.35% | 1 | 4.76% |
| Hungary | 1 | 0 | 1 | 4.17% | 4.35% | 1 | 4.76% |
| Norway | 1 | 0 | 1 | 4.17% | 4.35% | 1 | 4.76% |
| Poland | 1 | 0 | 1 | 4.17% | 4.35% | 1 | 4.76% |
| 合计（有国籍） | 21 | 2 | 23 | 95.83% | 100.00% | 21 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 21 人里，不一致 0 人（0.00%）；照决定都用 MB。

### 5. 对照表规则 5 单列的标签

这个名单里没有。

## PBSCR 元数据全集

### 1. 三组人数

| 组 | 人数 | 占全部作曲家 |
|---|---|---|
| MB 有国籍 | 1,654 | 44.39% |
| MB 没有国籍、有至少一个 IMSLP 国籍分类 | 1,484 | 39.83% |
| 两边都没有 | 588 | 15.78% |
| 合计 | 3,726 | 100.00% |

第二组里只有规则 4 分类（Unaffiliated people、Other nationality people）的 0 人，对照后算没有国籍。所以有国籍的是 3,138 人（84.22%）：来自 MB 1,654，来自 IMSLP 1,484。

### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍

分母：占全部作曲家用 3,726（含两边都没有的）；占有国籍的用 3,138；只用 MB 的比例用 MB 有国籍的 1,654。只用 MB 的数字来自 PBSCR 自己的 MB 配对（2026-11-26 起；new_corpora_step2.md E.2a 是借用 IMSLP 钢琴曲表、GiantMIDI 候选表配对时的数，不再拿来核对）。按合计从多到少，列前 25 个，其余合成一行。

| 合并后的标签 | 来自 MB | 来自 IMSLP | 合计 | 占全部作曲家 | 占有国籍的 | 只用 MB：人数 | 只用 MB：占 MB 有国籍的 |
|---|---|---|---|---|---|---|---|
| Germany | 343 | 370.67 | 713.67 | 19.15% | 22.74% | 343 | 20.74% |
| France | 294 | 222.83 | 516.83 | 13.87% | 16.47% | 294 | 17.78% |
| United States | 195 | 259.67 | 454.67 | 12.20% | 14.49% | 195 | 11.79% |
| Italy | 108 | 78.33 | 186.33 | 5.00% | 5.94% | 108 | 6.53% |
| United Kingdom | 139 | 16.33 | 155.33 | 4.17% | 4.95% | 139 | 8.40% |
| Austria | 80 | 40.83 | 120.83 | 3.24% | 3.85% | 80 | 4.84% |
| Russia | 69 | 46.83 | 115.83 | 3.11% | 3.69% | 69 | 4.17% |
| England | 6 | 102.83 | 108.83 | 2.92% | 3.47% | 6 | 0.36% |
| Poland | 52 | 56 | 108 | 2.90% | 3.44% | 52 | 3.14% |
| Spain | 42 | 53.50 | 95.50 | 2.56% | 3.04% | 42 | 2.54% |
| Czechia | 37 | 24.83 | 61.83 | 1.66% | 1.97% | 37 | 2.24% |
| Denmark | 40 | 16 | 56 | 1.50% | 1.78% | 40 | 2.42% |
| Norway | 33 | 21 | 54 | 1.45% | 1.72% | 33 | 2.00% |
| Belgium | 29 | 22.33 | 51.33 | 1.38% | 1.64% | 29 | 1.75% |
| Netherlands | 26 | 16.50 | 42.50 | 1.14% | 1.35% | 26 | 1.57% |
| Sweden | 29 | 11.50 | 40.50 | 1.09% | 1.29% | 29 | 1.75% |
| Hungary | 19 | 14.67 | 33.67 | 0.90% | 1.07% | 19 | 1.15% |
| Switzerland | 15 | 13.17 | 28.17 | 0.76% | 0.90% | 15 | 0.91% |
| Canada | 7 | 10.50 | 17.50 | 0.47% | 0.56% | 7 | 0.42% |
| Australia | 4 | 9.83 | 13.83 | 0.37% | 0.44% | 4 | 0.24% |
| Brazil | 9 | 4 | 13 | 0.35% | 0.41% | 9 | 0.54% |
| Ireland | 7 | 6 | 13 | 0.35% | 0.41% | 7 | 0.42% |
| Ukraine | 3 | 8.67 | 11.67 | 0.31% | 0.37% | 3 | 0.18% |
| Finland | 9 | 2 | 11 | 0.30% | 0.35% | 9 | 0.54% |
| Soviet Union | 3 | 8 | 11 | 0.30% | 0.35% | 3 | 0.18% |
| 其余 38 个标签 | 56 | 47.17 | 103.17 | 2.77% | 3.29% | 56 | 3.39% |
| 合计（有国籍） | 1,654 | 1,484 | 3,138 | 84.22% | 100.00% | 1,654 | 100.00% |

### 4. 两边都有但不一致

MB 有国籍、对照后也有 IMSLP 标签的 1,630 人里，不一致 163 人（10.00%）；照决定都用 MB。

| MB 国籍 | IMSLP 原标签 | 人数 |
|---|---|---|
| United Kingdom | English people | 102 |
| United Kingdom | American people; English people | 6 |
| United Kingdom | English people; German people | 4 |
| Austria | German people | 3 |
| Flanders | Belgian people | 3 |
| United Kingdom | Scottish people | 3 |
| United States | English people | 3 |
| France | Spanish people | 2 |
| Germany | Austrian people | 2 |
| Russia | Polish people | 2 |

### 5. 对照表规则 5 单列的标签

这个名单里没有。

## 总表

| 名单 | 分母 | MB 有国籍 | MB 没有、IMSLP 有 | 两边都没有 | 合并后有国籍 | 两边都有 | 其中不一致 |
|---|---|---|---|---|---|---|---|
| IMSLP 钢琴曲表 | 10,485 | 2,830 | 5,507 | 2,148 | 8,329（79.44%） | 2,793 | 287 |
| GiantMIDI 候选表（2026 年复现） | 27,386 | 7,454 | 14,281 | 5,651 | 21,717（79.30%） | 7,272 | 888 |
| GiantMIDI 作者作曲家表 | 2,783 | 1,557 | 952 | 274 | 2,508（90.12%） | 1,537 | 154 |
| MAESTRO | 43 | 43 | 0 | 0 | 43（100.00%） | 43 | 3 |
| SMD | 11 | 11 | 0 | 0 | 11（100.00%） | 11 | 0 |
| MAPS（MUS 子集） | 24 | 21 | 2 | 1 | 23（95.83%） | 21 | 0 |
| PBSCR 元数据全集 | 3,726 | 1,654 | 1,484 | 588 | 3,138（84.22%） | 1,630 | 163 |

## 图用的分组

**只用于图和讲稿。** 上面各节的表格里各标签照原样，九个地区（MB 保留的 9 个 Subdivision）按用户 2026-11-17 的决定单列。这一节按用户 2026-11-25 的要求，把九个地区并进今天所属的国家：England、Scotland、Wales、Northern Ireland 并进 United Kingdom；Flanders、Wallonie 并进 Belgium；Québec 并进 Canada；País Vasco、Galicia 并进 Spain。其余标签不变（Ireland、Soviet Union、Czechoslovakia 等照旧）。

分母和上面相同：合并后占有国籍的用合并后有国籍的人数，只用 MB 的用 MB 有国籍的人数。按合并后从多到少，列前 15 行。"两边都有但不一致"按分组后的标签重算：MB 国籍分组后不在 IMSLP 标签分组后的集合里，才算不一致。

### IMSLP 钢琴曲表

| 分组后的标签 | 合并后：占有国籍的 | 只用 MB：占 MB 有国籍的 |
|---|---|---|
| United States | 15.91% | 15.12% |
| France | 14.49% | 16.18% |
| Germany | 13.45% | 15.41% |
| Brazil | 10.47% | 1.45% |
| United Kingdom | 7.76% | 8.83% |
| Italy | 4.21% | 4.70% |
| Poland | 3.52% | 2.69% |
| Austria | 3.24% | 5.23% |
| Russia | 3.15% | 4.28% |
| Spain | 2.80% | 2.19% |
| Czechia | 2.02% | 2.51% |
| Belgium | 1.29% | 2.23% |
| Netherlands | 1.27% | 1.52% |
| Denmark | 1.10% | 1.87% |
| Hungary | 0.96% | 1.31% |

分母：合并后有国籍 8,329，MB 有国籍 2,830。两边都有的 2,793 人里，按原标签不一致 287 人，按分组后的标签不一致 95 人（3.40%）。

| MB 国籍（分组后） | IMSLP 原标签 | 人数 |
|---|---|---|
| Czechoslovakia | Czech people | 6 |
| United States | English people | 6 |
| Austria | German people | 5 |
| France | Spanish people | 3 |
| Soviet Union | Russian people | 3 |
| Austria | English people | 2 |
| Canada | American people | 2 |
| France | German people | 2 |
| France | Italian people | 2 |
| Germany | Austrian people | 2 |

### GiantMIDI 候选表（2026 年复现）

| 分组后的标签 | 合并后：占有国籍的 | 只用 MB：占 MB 有国籍的 |
|---|---|---|
| Germany | 15.79% | 15.94% |
| United States | 14.61% | 12.36% |
| France | 13.83% | 16.41% |
| Italy | 11.46% | 12.93% |
| United Kingdom | 10.06% | 11.12% |
| Brazil | 4.97% | 0.83% |
| Austria | 3.30% | 4.27% |
| Spain | 3.11% | 2.83% |
| Belgium | 2.33% | 3.70% |
| Poland | 2.29% | 1.45% |
| Russia | 2.09% | 2.40% |
| Czechia | 1.77% | 1.93% |
| Netherlands | 1.43% | 1.42% |
| Denmark | 1.33% | 1.69% |
| Switzerland | 0.87% | 0.87% |

分母：合并后有国籍 21,717，MB 有国籍 7,454。两边都有的 7,272 人里，按原标签不一致 888 人，按分组后的标签不一致 246 人（3.38%）。

| MB 国籍（分组后） | IMSLP 原标签 | 人数 |
|---|---|---|
| Belgium | Dutch people | 15 |
| Austria | German people | 10 |
| France | Italian people | 10 |
| United States | English people | 10 |
| Czechoslovakia | Czech people | 8 |
| France | Belgian people | 7 |
| United Kingdom | American people | 7 |
| Belgium | French people | 5 |
| Germany | Austrian people | 5 |
| Germany | Dutch people | 4 |

### GiantMIDI 作者作曲家表

| 分组后的标签 | 合并后：占有国籍的 | 只用 MB：占 MB 有国籍的 |
|---|---|---|
| Germany | 16.94% | 16.44% |
| France | 16.20% | 17.47% |
| United States | 13.71% | 11.30% |
| United Kingdom | 8.03% | 8.80% |
| Italy | 7.12% | 7.90% |
| Russia | 5.06% | 5.01% |
| Austria | 3.67% | 4.50% |
| Poland | 3.48% | 3.15% |
| Spain | 2.52% | 2.76% |
| Belgium | 2.49% | 3.28% |
| Czechia | 1.85% | 2.25% |
| Norway | 1.44% | 1.54% |
| Netherlands | 1.40% | 0.96% |
| Hungary | 1.35% | 1.41% |
| Brazil | 1.32% | 1.03% |

分母：合并后有国籍 2,508，MB 有国籍 1,557。两边都有的 1,537 人里，按原标签不一致 154 人，按分组后的标签不一致 34 人（2.21%）。

| MB 国籍（分组后） | IMSLP 原标签 | 人数 |
|---|---|---|
| Austria | German people | 2 |
| France | Spanish people | 2 |
| Austria | Belgian people; German people | 1 |
| Belgium | Dutch people | 1 |
| Belgium | French people | 1 |
| Belgium | German people | 1 |
| Czechoslovakia | Czech people | 1 |
| East Germany | Austrian people | 1 |
| France | Belgian people | 1 |
| France | German people | 1 |

### PBSCR 元数据全集

| 分组后的标签 | 合并后：占有国籍的 | 只用 MB：占 MB 有国籍的 |
|---|---|---|
| Germany | 22.74% | 20.74% |
| France | 16.47% | 17.78% |
| United States | 14.49% | 11.79% |
| United Kingdom | 8.83% | 8.95% |
| Italy | 5.94% | 6.53% |
| Austria | 3.85% | 4.84% |
| Russia | 3.69% | 4.17% |
| Poland | 3.44% | 3.14% |
| Spain | 3.14% | 2.54% |
| Czechia | 1.97% | 2.24% |
| Denmark | 1.78% | 2.42% |
| Belgium | 1.76% | 2.00% |
| Norway | 1.72% | 2.00% |
| Netherlands | 1.35% | 1.57% |
| Sweden | 1.29% | 1.75% |

分母：合并后有国籍 3,138，MB 有国籍 1,654。两边都有的 1,630 人里，按原标签不一致 163 人，按分组后的标签不一致 38 人（2.33%）。

| MB 国籍（分组后） | IMSLP 原标签 | 人数 |
|---|---|---|
| Austria | German people | 3 |
| United States | English people | 3 |
| France | Spanish people | 2 |
| Germany | Austrian people | 2 |
| Russia | Polish people | 2 |
| United Kingdom | Irish people | 2 |
| Austria | German people; Romanian people | 1 |
| Austria | Hungarian people | 1 |
| Belgium | German people | 1 |
| Czechia | Austrian people | 1 |

## 自检

- 14 个冻结文件开始和结束的指纹和 CLAUDE.md 第 0 节相同；对照表 130 行，和存盘的 130 个 IMSLP 国籍分类一一对应。 Since 2026-11-29, seven of the 14 have the fingerprints of the data change of 2026-11-29 (FROZEN_2026_11_29 in this script).
- 七个名单的三组人数和预期相同；IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO 只用 MB 的分布和 nationality_comparison_r3.md 2.1 节逐行相同；PBSCR 2026-11-26 起用自己的配对，不再和 new_corpora_step2.md E.2a 节（借用办法时的数）核对；每个名单分摊后的合计等于有国籍的人数。
