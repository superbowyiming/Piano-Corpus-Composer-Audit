# 论文用的国籍对比表（r3 对照表）

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；**这份报告是论文用的国籍对比表**，旧版 out/bias_chapter/nationality_comparison.md 保留，只作比较。用户 2026-11-20 决定复核修正表再加 36 行 reject、新分类表去掉 Nils Larsen 并把 Gerald Tyrwhitt 改成"错误"；同一天又加 70 行 reject（IMSLP 19、复现表 51、人工核对表 0，来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅）；2026-11-21 再加 10 行 reject（IMSLP 3、复现表 7、人工核对表 0，来自 Wikidata 出生年核对后聊天里的 Claude 上 IMSLP 逐个查证的结果）。重跑后的这一版是论文用的最终版本，重新冻结。各节和旧版 out/bias_chapter/nationality_comparison.md 相同，另加第 7 节"和旧版比"。旧脚本和旧报告没有改动。依据用户 2026-11-18 下午的决定：论文里 GiantMIDI 这一侧只用两样，**GiantMIDI 候选表（2026 年复现）**（raw/full_music_pieces.tsv）和 **GiantMIDI 作者人工核对的作曲家表**（raw/composers_manually_checked.csv）。作者候选表（2022）和 YouTube 匹配表不作为论文数字的来源。复现表每人最多 200 行，不是作者的方法。原因最可能是翻页请求被 IMSLP 的人机验证页挡住：最后一次翻页留下的 _tmp.html 是直接证据，其余翻页是推断（out/bias_chapter/data_provenance.md 第 6.1 节）。所以复现表按作曲家数用，按行数的数字只作参考。

- 脚本：bias_nationality_comparison_r3.py，SHA-256 前 8 位 **e43b0122**；运行时间 2026-12-04 01:54。
- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map），国籍取自新总表 out/stage3_composer_r3/composer_master.csv（SHA-256 前 8 位 1c9c6b27）；MAESTRO 是现有的对照表；人工核对表是它自己直接对齐的结果（composer_map_manual_checked_r3.csv 套用复核修正表；复核修正表 0873bc2d 里人工核对表只有 1 行：Nils Larsen reject）。
- 国籍是 MB 的 nationality_approx（阶段 3 的规则），只用 usable_for_corpus = yes 的配对。人工核对表有一部分作曲家不在新总表里，他们的国籍用 stage3_composer_master_r3.py 的 build_mb_part 从 MB 取（规则和总表相同，只做 SELECT 查询）；也在总表里的，MB 的列和总表逐个相同。
- 旧版的数字没有从旧报告里抄，是用旧脚本的函数和旧输入（旧对照表、旧总表、作者候选表的桥）重新算的，并断言和旧脚本的计数相同。
- raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的 resources/composers_manually_checked.csv 逐字节相同（SHA-256 前 8 位 4841903e）[已核对]。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| usable 的作曲家 key（套用复核修正表后） | IMSLP 3,067；MAESTRO 43；复现表 8,113；人工核对表 1,625，和预期相同 |
| IMSLP、MAESTRO、复现表有国籍的作曲家数，和新总表报告第 6 节 | IMSLP 2,831；MAESTRO 43；复现表 7,455，相同 |
| 各来源的分母（作曲家 key，排除非人名） | 和旧版相同：IMSLP 10,485；MAESTRO 43；复现表 27,386；人工核对表 2,783 |
| MAESTRO 的作曲家数和行数 | 和旧版逐行相同 |
| 人工核对表 r3 对照表的名字 | 和原表 2,786 行逐行相同 |
| 人工核对表的作曲家也在新总表里的，MB 的 14 列 | 1,609 位，逐个相同 |
| 旧版重算：人工核对表和 MB 的比较、只算有国籍的分母、分类表的全部检查 | 和旧脚本的断言相同 |
| 第 4 节（作者自己写的国籍，只用原表） | 和旧报告第 4 节逐行相同 |
| 新分类表 | 130 行，和附录 A 一一对应、国籍逐行相同，category 计数和预期相同；和旧分类表比：两表都有 126 行（其中 13 行按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）改了，第 6.5 节；其余逐格相同），去掉 3 行，加上 4 行（第 6.3、6.4 节） |
| 人工核对表有国籍、一致、不一致 | 1,557、1,329、130，和预期相同 |
| 第 1、4 节和附录 B，和 2026-11-25 改分类表之前的上一版报告（archive/web_check_pre_2026-11-25/nationality_comparison_r3.md，ae9da0e7） | 逐字相同（第 6 节和附录 A 写分类，随分类表变，不在比较范围里；第 2、3、5、7 节 2026-11-29 起只和 2026-11-27 的冻结版比，见下面 2026-11-29 一行） |
| 2026-11-20 按新数字改了的自检 | usable 3,101、44、8,192、1,626 → 3,088、44、8,170、1,625；有国籍 2,865、44、7,527 → 2,852、44、7,505；新分类表 category 计数（错误 18 → 19，其中高 9 → 10；可能不是同一个人 4 → 2）和指纹；新总表指纹；和上一版逐字相同的检查从第 2、3、4、5、7 节缩小到第 4 节（这次 reject 必然改变其余各节）；新旧分类表都有的行允许 Gerald Tyrwhitt 一行不同 |
| 最后一轮（2026-11-20）按新数字改了的自检 | usable 3,088、44、8,170、1,625 → 3,069、44、8,119、1,625；有国籍 2,852、44、7,505 → 2,833、44、7,459；新总表指纹 2a690e30 → 0940acdb；上一版报告换成 archive/review_r5_pre/（736bf401），逐字相同的检查从第 4 节扩大到第 1、4 节、第 6.1 到 6.5 节和附录 A、B（这一轮人工核对表没有 reject，只用它的各节不该变）；人工核对表有国籍、一致、不一致（1,557、1,329、130）、新分类表和它的计数都不变 |
| 有国籍的作曲家比上一版少的人数 | IMSLP 2,833 → 2,831（这一轮 reject 里 MB 有国籍的 2 个）；MAESTRO 44 → 43（这一轮 reject 里 MB 有国籍的 0 个）；复现表 7,459 → 7,455（这一轮 reject 里 MB 有国籍的 4 个）；人工核对表 1,557 → 1,557（这一轮 reject 里 MB 有国籍的 0 个），正好相等 |
| 2026-11-21 按新数字改了的自检 | usable 3,069、44、8,119、1,625 → 3,066、44、8,112、1,625；有国籍 2,833、44、7,459 → 2,830、44、7,454；新总表指纹 0940acdb → acaf0568；上一版报告换成 archive/review_r6_pre/（c36297d3），比较的各节不变；新加"有国籍的人数比上一版少的，正好是这一轮 reject 里 MB 有国籍的 key 数"一条 |
| 2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt) | MAESTRO usable and with a nationality 44 -> 43 (the old version's MAESTRO column is recomputed from the current MAESTRO map, so it is 43 too); master fingerprint acaf0568 -> 62bf6292; the drop since the previous version also subtracts Paganini's MAESTRO key; against the frozen report of 2026-11-27 (00b345ac): sections 1, 4, 6 and appendices A and B identical, sections 2, 3, 5 and 7 differ only in MAESTRO cells; sections 2, 3, 5 and 7 are no longer compared with the report before 2026-11-25 |
| 2026-11-25 按新分类表改了的自检 | 分类表 12 行按聊天里的 Claude 上网查证的结果改了 category、confidence、note（用户同意）：新分类表指纹 72a9d82d → 84913f4c；category 计数 错误 19 → 16（其中高 10 → 13、中 9 → 3）、移民或出生地 70 → 73；新旧分类表都有的行允许 11 行不同（以前只有 Gerald Tyrwhitt）；上一版报告换成 archive/web_check_pre_2026-11-25/（ae9da0e7），逐字相同的检查改成第 1、2、3、4、5、7 节和附录 B |

## 1. 人工核对表怎么连到 MB

1. **直接对齐（这一版）**：stage1_composer_alignment_r3.py 用人工核对表自己的名字和生卒年对齐 MB（名字按最后一个词拆成"姓, 名"，阶段 1 的规则加 r3 的两条规则），再套用复核修正表。不再借作者候选表（2022）的配对，符合 CLAUDE.md 第 3 节第 9 条。
2. 非人名：阶段 1 的 is_excluded 去掉 **3** 个，所以分母是 2,786 - 3 = **2,783**（和旧版相同）：

| 人工核对表的名字 | 拆成的 key | nationality |
|---|---|---|
| Malay Folk Songs | Songs, Malay Folk | unknown |
| French Folk Songs | Songs, French Folk | French |
| Czech Folk Songs | Songs, Czech Folk | Czech |

3. 名字栏写成 "British" 的 1 行留在分母里，r3 对照表里是 unmatched（unmatched_reason = name_field_error），算"没配上 MB"。原文见附录 B。
4. 和旧版（借作者候选表的桥）比，按人工核对表的名字逐个比：

| 情况 | 人数 |
|---|---|
| 两版都配上，同一位 MB 作曲家 | 1,575 |
| 两版都配上，不同的 MB 作曲家 | 0 |
| 只有旧版配上 | 9 |
| 只有这一版配上 | 50 |
| usable 合计 | 旧版 1,584，这一版 1,625 |

只有旧版配上的（全部）：

| 名字 | 人工核对表的生卒年 | 旧版配到 | 这一版的 method |
|---|---|---|---|
| Alberto Soriano Thebas | 1915-1981 | Alberto Soriano（1915-1981） | unmatched，no_artist |
| Costantino De Crescenzo | 1847-1911 | Costantino De Crescenzo（-） | unmatched，artist_without_works |
| François Le Cocq | 1685-1729 | François Le Coq（1680-1753） | unmatched，no_artist |
| Louis XIII King of France | 1601-1643 | Louis XIII（1601-1643） | unmatched，no_artist |
| Lucien Lambert I | 1828-1896 | Charles Lucien Lambert（1828-1896） | unmatched，no_artist |
| Henriette-Caroline Mennechet de Barival | 1815-1861 | Henriette-Caroline Mennechet de Barival（-1861） | unmatched，artist_without_works |
| Prince of Prussia Louis Ferdinand | 1772-1806 | Louis Ferdinand Prinz von Preußen（1772-1806） | unmatched，no_artist |
| Nils Larsen | 1888-1937 | Nils Larsen（1907-1973） | r3_review_reject，r3_review_reject |
| Eric De Lamarter | 1880-1953 | Eric DeLamarter（1880-1953） | unmatched，no_artist |

## 2. 主表：按作曲家数

分母（作曲家 key，排除非人名）：IMSLP **10,485**；MAESTRO **43**；GiantMIDI 候选表（2026 年复现） **27,386**；GiantMIDI 作者人工核对的作曲家表 **2,783**。百分比都以各自的分母计算。排序按人工核对表的人数，其次按复现表的人数。"没配上 MB"包括 MB 里没有这个人、候选不唯一、alias 未核实、复核修正表 reject。

| nationality_approx | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| France | 459（4.38%） | 6（13.95%） | 1,224（4.47%） | 272（9.77%） |
| Germany | 436（4.16%） | 8（18.60%） | 1,188（4.34%） | 256（9.20%） |
| United States | 428（4.08%） | 2（4.65%） | 921（3.36%） | 176（6.32%） |
| United Kingdom | 233（2.22%） | 3（6.98%） | 709（2.59%） | 127（4.56%） |
| Italy | 133（1.27%） | 2（4.65%） | 964（3.52%） | 123（4.42%） |
| Russia | 121（1.15%） | 8（18.60%） | 179（0.65%） | 78（2.80%） |
| Austria | 148（1.41%） | 6（13.95%） | 318（1.16%） | 70（2.52%） |
| Poland | 76（0.72%） | 1（2.33%） | 108（0.39%） | 49（1.76%） |
| Spain | 61（0.58%） | 2（4.65%） | 209（0.76%） | 42（1.51%） |
| Belgium | 62（0.59%） | 0（0.00%） | 160（0.58%） | 42（1.51%） |
| Czechia | 71（0.68%） | 1（2.33%） | 144（0.53%） | 35（1.26%） |
| Norway | 43（0.41%） | 1（2.33%） | 54（0.20%） | 24（0.86%） |
| Hungary | 37（0.35%） | 1（2.33%） | 70（0.26%） | 22（0.79%） |
| Sweden | 47（0.45%） | 0（0.00%） | 97（0.35%） | 21（0.75%） |
| Denmark | 53（0.51%） | 0（0.00%） | 126（0.46%） | 18（0.65%） |
| Brazil | 41（0.39%） | 0（0.00%） | 62（0.23%） | 16（0.57%） |
| Netherlands | 43（0.41%） | 0（0.00%） | 106（0.39%） | 15（0.54%） |
| Finland | 25（0.24%） | 0（0.00%） | 36（0.13%） | 15（0.54%） |
| Soviet Union | 25（0.24%） | 0（0.00%） | 32（0.12%） | 14（0.50%） |
| Switzerland | 33（0.31%） | 0（0.00%） | 65（0.24%） | 13（0.47%） |
| England | 11（0.10%） | 1（2.33%） | 105（0.38%） | 10（0.36%） |
| Mexico | 19（0.18%） | 0（0.00%） | 35（0.13%） | 10（0.36%） |
| Flanders | 1（0.01%） | 0（0.00%） | 115（0.42%） | 9（0.32%） |
| Argentina | 24（0.23%） | 0（0.00%） | 42（0.15%） | 8（0.29%） |
| Ukraine | 11（0.10%） | 0（0.00%） | 24（0.09%） | 8（0.29%） |
| Australia | 13（0.12%） | 0（0.00%） | 21（0.08%） | 8（0.29%） |
| Japan | 11（0.10%） | 0（0.00%） | 23（0.08%） | 7（0.25%） |
| Romania | 14（0.13%） | 1（2.33%） | 20（0.07%） | 7（0.25%） |
| Portugal | 13（0.12%） | 0（0.00%） | 40（0.15%） | 6（0.22%） |
| Ireland | 6（0.06%） | 0（0.00%） | 28（0.10%） | 6（0.22%） |
| Cuba | 15（0.14%） | 0（0.00%） | 16（0.06%） | 6（0.22%） |
| Croatia | 5（0.05%） | 0（0.00%） | 13（0.05%） | 5（0.18%） |
| Chile | 5（0.05%） | 0（0.00%） | 5（0.02%） | 4（0.14%） |
| Armenia | 4（0.04%） | 0（0.00%） | 3（0.01%） | 4（0.14%） |
| Canada | 18（0.17%） | 0（0.00%） | 37（0.14%） | 3（0.11%） |
| Latvia | 5（0.05%） | 0（0.00%） | 8（0.03%） | 3（0.11%） |
| China | 3（0.03%） | 0（0.00%） | 7（0.03%） | 2（0.07%） |
| Bulgaria | 6（0.06%） | 0（0.00%） | 4（0.01%） | 2（0.07%） |
| Iceland | 3（0.03%） | 0（0.00%） | 4（0.01%） | 2（0.07%） |
| Uruguay | 3（0.03%） | 0（0.00%） | 4（0.01%） | 2（0.07%） |
| Iran | 2（0.02%） | 0（0.00%） | 3（0.01%） | 2（0.07%） |
| Azerbaijan | 4（0.04%） | 0（0.00%） | 10（0.04%） | 1（0.04%） |
| Czechoslovakia | 6（0.06%） | 0（0.00%） | 9（0.03%） | 1（0.04%） |
| Greece | 5（0.05%） | 0（0.00%） | 7（0.03%） | 1（0.04%） |
| Lithuania | 5（0.05%） | 0（0.00%） | 7（0.03%） | 1（0.04%） |
| Venezuela | 4（0.04%） | 0（0.00%） | 6（0.02%） | 1（0.04%） |
| Serbia | 1（0.01%） | 0（0.00%） | 5（0.02%） | 1（0.04%） |
| Israel | 3（0.03%） | 0（0.00%） | 4（0.01%） | 1（0.04%） |
| Colombia | 1（0.01%） | 0（0.00%） | 3（0.01%） | 1（0.04%） |
| Québec | 2（0.02%） | 0（0.00%） | 3（0.01%） | 1（0.04%） |
| Georgia | 1（0.01%） | 0（0.00%） | 2（0.01%） | 1（0.04%） |
| East Germany | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Liechtenstein | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| País Vasco | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Puerto Rico | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Türkiye | 2（0.02%） | 0（0.00%） | 10（0.04%） | 0（0.00%） |
| Scotland | 4（0.04%） | 0（0.00%） | 9（0.03%） | 0（0.00%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 5（0.02%） | 0（0.00%） |
| Wales | 2（0.02%） | 0（0.00%） | 5（0.02%） | 0（0.00%） |
| Estonia | 3（0.03%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Guatemala | 3（0.03%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Peru | 2（0.02%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Luxembourg | 1（0.01%） | 0（0.00%） | 3（0.01%） | 0（0.00%） |
| Philippines | 3（0.03%） | 0（0.00%） | 3（0.01%） | 0（0.00%） |
| Albania | 1（0.01%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Ecuador | 1（0.01%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Kingdom of the Netherlands | 1（0.01%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Ghana | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Haiti | 2（0.02%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Monaco | 1（0.01%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| Taiwan | 2（0.02%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| 配上了但没有国籍 | 236（2.25%） | 0（0.00%） | 658（2.40%） | 68（2.44%） |
| 没配上 MB | 7,418（70.75%） | 0（0.00%） | 19,273（70.38%） | 1,158（41.61%） |
| 合计（分母） | 10,485 | 43 | 27,386 | 2,783 |

**读这张表要注意：** 百分比的分母包括没配上 MB 的作曲家，而各来源没配上的比例差别很大（IMSLP 70.75%、MAESTRO 0.00%、GiantMIDI 候选表（2026 年复现） 70.38%、GiantMIDI 作者人工核对的作曲家表 41.61%）。所以不同来源之间同一个国家的百分比，差别有一部分来自配上 MB 的比例不同，不全是选曲偏差。
**这张表和 2.1 的表要一起看：** 主表的分母包括没配上 MB 的作曲家，2.1 只算配上 MB 且有国籍的作曲家。2.1 的百分比不受各来源没配上比例的直接影响，但它只代表配上 MB 的作曲家：没配上的作曲家国籍可能不同，不能当作各来源全部作曲家的分布。

### 2.1 只算有国籍的作曲家

分母是各来源配上 MB 且 nationality_approx 有值的作曲家数：IMSLP **2,831**；MAESTRO **43**；GiantMIDI 候选表（2026 年复现） **7,455**；GiantMIDI 作者人工核对的作曲家表 **1,557**。百分比都以各自的分母计算，排序和主表相同。

| nationality_approx | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| France | 459（16.21%） | 6（13.95%） | 1,224（16.42%） | 272（17.47%） |
| Germany | 436（15.40%） | 8（18.60%） | 1,188（15.94%） | 256（16.44%） |
| United States | 428（15.12%） | 2（4.65%） | 921（12.35%） | 176（11.30%） |
| United Kingdom | 233（8.23%） | 3（6.98%） | 709（9.51%） | 127（8.16%） |
| Italy | 133（4.70%） | 2（4.65%） | 964（12.93%） | 123（7.90%） |
| Russia | 121（4.27%） | 8（18.60%） | 179（2.40%） | 78（5.01%） |
| Austria | 148（5.23%） | 6（13.95%） | 318（4.27%） | 70（4.50%） |
| Poland | 76（2.68%） | 1（2.33%） | 108（1.45%） | 49（3.15%） |
| Spain | 61（2.15%） | 2（4.65%） | 209（2.80%） | 42（2.70%） |
| Belgium | 62（2.19%） | 0（0.00%） | 160（2.15%） | 42（2.70%） |
| Czechia | 71（2.51%） | 1（2.33%） | 144（1.93%） | 35（2.25%） |
| Norway | 43（1.52%） | 1（2.33%） | 54（0.72%） | 24（1.54%） |
| Hungary | 37（1.31%） | 1（2.33%） | 70（0.94%） | 22（1.41%） |
| Sweden | 47（1.66%） | 0（0.00%） | 97（1.30%） | 21（1.35%） |
| Denmark | 53（1.87%） | 0（0.00%） | 126（1.69%） | 18（1.16%） |
| Brazil | 41（1.45%） | 0（0.00%） | 62（0.83%） | 16（1.03%） |
| Netherlands | 43（1.52%） | 0（0.00%） | 106（1.42%） | 15（0.96%） |
| Finland | 25（0.88%） | 0（0.00%） | 36（0.48%） | 15（0.96%） |
| Soviet Union | 25（0.88%） | 0（0.00%） | 32（0.43%） | 14（0.90%） |
| Switzerland | 33（1.17%） | 0（0.00%） | 65（0.87%） | 13（0.83%） |
| England | 11（0.39%） | 1（2.33%） | 105（1.41%） | 10（0.64%） |
| Mexico | 19（0.67%） | 0（0.00%） | 35（0.47%） | 10（0.64%） |
| Flanders | 1（0.04%） | 0（0.00%） | 115（1.54%） | 9（0.58%） |
| Argentina | 24（0.85%） | 0（0.00%） | 42（0.56%） | 8（0.51%） |
| Ukraine | 11（0.39%） | 0（0.00%） | 24（0.32%） | 8（0.51%） |
| Australia | 13（0.46%） | 0（0.00%） | 21（0.28%） | 8（0.51%） |
| Japan | 11（0.39%） | 0（0.00%） | 23（0.31%） | 7（0.45%） |
| Romania | 14（0.49%） | 1（2.33%） | 20（0.27%） | 7（0.45%） |
| Portugal | 13（0.46%） | 0（0.00%） | 40（0.54%） | 6（0.39%） |
| Ireland | 6（0.21%） | 0（0.00%） | 28（0.38%） | 6（0.39%） |
| Cuba | 15（0.53%） | 0（0.00%） | 16（0.21%） | 6（0.39%） |
| Croatia | 5（0.18%） | 0（0.00%） | 13（0.17%） | 5（0.32%） |
| Chile | 5（0.18%） | 0（0.00%） | 5（0.07%） | 4（0.26%） |
| Armenia | 4（0.14%） | 0（0.00%） | 3（0.04%） | 4（0.26%） |
| Canada | 18（0.64%） | 0（0.00%） | 37（0.50%） | 3（0.19%） |
| Latvia | 5（0.18%） | 0（0.00%） | 8（0.11%） | 3（0.19%） |
| China | 3（0.11%） | 0（0.00%） | 7（0.09%） | 2（0.13%） |
| Bulgaria | 6（0.21%） | 0（0.00%） | 4（0.05%） | 2（0.13%） |
| Iceland | 3（0.11%） | 0（0.00%） | 4（0.05%） | 2（0.13%） |
| Uruguay | 3（0.11%） | 0（0.00%） | 4（0.05%） | 2（0.13%） |
| Iran | 2（0.07%） | 0（0.00%） | 3（0.04%） | 2（0.13%） |
| Azerbaijan | 4（0.14%） | 0（0.00%） | 10（0.13%） | 1（0.06%） |
| Czechoslovakia | 6（0.21%） | 0（0.00%） | 9（0.12%） | 1（0.06%） |
| Greece | 5（0.18%） | 0（0.00%） | 7（0.09%） | 1（0.06%） |
| Lithuania | 5（0.18%） | 0（0.00%） | 7（0.09%） | 1（0.06%） |
| Venezuela | 4（0.14%） | 0（0.00%） | 6（0.08%） | 1（0.06%） |
| Serbia | 1（0.04%） | 0（0.00%） | 5（0.07%） | 1（0.06%） |
| Israel | 3（0.11%） | 0（0.00%） | 4（0.05%） | 1（0.06%） |
| Colombia | 1（0.04%） | 0（0.00%） | 3（0.04%） | 1（0.06%） |
| Québec | 2（0.07%） | 0（0.00%） | 3（0.04%） | 1（0.06%） |
| Georgia | 1（0.04%） | 0（0.00%） | 2（0.03%） | 1（0.06%） |
| East Germany | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.06%） |
| Liechtenstein | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.06%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 1（0.01%） | 1（0.06%） |
| País Vasco | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.06%） |
| Puerto Rico | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.06%） |
| Türkiye | 2（0.07%） | 0（0.00%） | 10（0.13%） | 0（0.00%） |
| Scotland | 4（0.14%） | 0（0.00%） | 9（0.12%） | 0（0.00%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 5（0.07%） | 0（0.00%） |
| Wales | 2（0.07%） | 0（0.00%） | 5（0.07%） | 0（0.00%） |
| Estonia | 3（0.11%） | 0（0.00%） | 4（0.05%） | 0（0.00%） |
| Guatemala | 3（0.11%） | 0（0.00%） | 4（0.05%） | 0（0.00%） |
| Peru | 2（0.07%） | 0（0.00%） | 4（0.05%） | 0（0.00%） |
| Luxembourg | 1（0.04%） | 0（0.00%） | 3（0.04%） | 0（0.00%） |
| Philippines | 3（0.11%） | 0（0.00%） | 3（0.04%） | 0（0.00%） |
| Albania | 1（0.04%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Ecuador | 1（0.04%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Kingdom of the Netherlands | 1（0.04%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Ghana | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Haiti | 2（0.07%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Monaco | 1（0.04%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| Taiwan | 2（0.07%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| 合计（分母） | 2,831 | 43 | 7,455 | 1,557 |

## 3. 副表：按行数（只作参考）

**复现表有 88 位作曲家被截在 200 行（其中 2 个是非人名的 key：Folk Songs, Azerbaijani、Folk Songs, Brazilian，不计入下表），所以复现表的行数是下限，不代表作曲家的曲目多寡。**（这 88 位恰好 200 行，其中 87 位的 IMSLP 缓存页上有下一页的链接，见 data_provenance.md 第 6.1 节。）人工核对表没有行数，不列。分母（行，排除非人名）：IMSLP 53,825；MAESTRO 1,276；GiantMIDI 候选表（2026 年复现） 212,614。

| nationality_approx | IMSLP 行 | MAESTRO 行 | 复现表行（下限） |
|---|---|---|---|
| Germany | 4,531（8.42%） | 413（32.37%） | 23,117（10.87%） |
| France | 4,559（8.47%） | 54（4.23%） | 19,896（9.36%） |
| Italy | 857（1.59%） | 32（2.51%） | 15,417（7.25%） |
| United States | 2,702（5.02%） | 2（0.16%） | 13,106（6.16%） |
| United Kingdom | 1,618（3.01%） | 7（0.55%） | 10,423（4.90%） |
| Austria | 1,934（3.59%） | 280（21.94%） | 7,256（3.41%） |
| Russia | 1,327（2.47%） | 128（10.03%） | 3,771（1.77%） |
| Czechia | 656（1.22%） | 4（0.31%） | 3,165（1.49%） |
| Spain | 322（0.60%） | 9（0.71%） | 2,895（1.36%） |
| Denmark | 473（0.88%） | 0（0.00%） | 2,502（1.18%） |
| Belgium | 501（0.93%） | 0（0.00%） | 2,466（1.16%） |
| Poland | 1,105（2.05%） | 201（15.75%） | 2,263（1.06%） |
| Flanders | 1（0.00%） | 0（0.00%） | 1,937（0.91%） |
| Hungary | 825（1.53%） | 136（10.66%） | 1,561（0.73%） |
| Brazil | 788（1.46%） | 0（0.00%） | 1,488（0.70%） |
| Switzerland | 435（0.81%） | 0（0.00%） | 1,435（0.67%） |
| England | 132（0.25%） | 6（0.47%） | 1,358（0.64%） |
| Sweden | 239（0.44%） | 0（0.00%） | 1,232（0.58%） |
| Norway | 346（0.64%） | 3（0.24%） | 970（0.46%） |
| Netherlands | 210（0.39%） | 0（0.00%） | 888（0.42%） |
| Finland | 246（0.46%） | 0（0.00%） | 736（0.35%） |
| Ireland | 184（0.34%） | 0（0.00%） | 525（0.25%） |
| Romania | 125（0.23%） | 1（0.08%） | 474（0.22%） |
| Argentina | 160（0.30%） | 0（0.00%） | 408（0.19%） |
| Soviet Union | 178（0.33%） | 0（0.00%） | 371（0.17%） |
| Australia | 117（0.22%） | 0（0.00%） | 341（0.16%） |
| Canada | 86（0.16%） | 0（0.00%） | 329（0.15%） |
| Portugal | 81（0.15%） | 0（0.00%） | 322（0.15%） |
| Ukraine | 130（0.24%） | 0（0.00%） | 279（0.13%） |
| Mexico | 107（0.20%） | 0（0.00%） | 244（0.11%） |
| Liechtenstein | 31（0.06%） | 0（0.00%） | 200（0.09%） |
| Iceland | 10（0.02%） | 0（0.00%） | 135（0.06%） |
| East Germany | 5（0.01%） | 0（0.00%） | 132（0.06%） |
| Cuba | 77（0.14%） | 0（0.00%） | 126（0.06%） |
| Japan | 34（0.06%） | 0（0.00%） | 119（0.06%） |
| Uruguay | 97（0.18%） | 0（0.00%） | 116（0.05%） |
| Czechoslovakia | 30（0.06%） | 0（0.00%） | 111（0.05%） |
| Türkiye | 47（0.09%） | 0（0.00%） | 111（0.05%） |
| Croatia | 17（0.03%） | 0（0.00%） | 110（0.05%） |
| Lithuania | 69（0.13%） | 0（0.00%） | 95（0.04%） |
| Armenia | 58（0.11%） | 0（0.00%） | 93（0.04%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 82（0.04%） |
| Greece | 30（0.06%） | 0（0.00%） | 70（0.03%） |
| Latvia | 37（0.07%） | 0（0.00%） | 65（0.03%） |
| Azerbaijan | 10（0.02%） | 0（0.00%） | 63（0.03%） |
| Québec | 24（0.04%） | 0（0.00%） | 58（0.03%） |
| China | 8（0.01%） | 0（0.00%） | 53（0.02%） |
| Philippines | 8（0.01%） | 0（0.00%） | 49（0.02%） |
| Iran | 10（0.02%） | 0（0.00%） | 43（0.02%） |
| Peru | 5（0.01%） | 0（0.00%） | 43（0.02%） |
| Scotland | 12（0.02%） | 0（0.00%） | 33（0.02%） |
| Chile | 24（0.04%） | 0（0.00%） | 31（0.01%） |
| Luxembourg | 3（0.01%） | 0（0.00%） | 31（0.01%） |
| Wales | 3（0.01%） | 0（0.00%） | 29（0.01%） |
| Venezuela | 25（0.05%） | 0（0.00%） | 28（0.01%） |
| Israel | 6（0.01%） | 0（0.00%） | 26（0.01%） |
| Bulgaria | 17（0.03%） | 0（0.00%） | 25（0.01%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 18（0.01%） |
| Colombia | 10（0.02%） | 0（0.00%） | 13（0.01%） |
| Estonia | 7（0.01%） | 0（0.00%） | 12（0.01%） |
| Serbia | 1（0.00%） | 0（0.00%） | 12（0.01%） |
| Albania | 1（0.00%） | 0（0.00%） | 9（0.00%） |
| Guatemala | 3（0.01%） | 0（0.00%） | 9（0.00%） |
| Ecuador | 1（0.00%） | 0（0.00%） | 5（0.00%） |
| Kingdom of the Netherlands | 2（0.00%） | 0（0.00%） | 5（0.00%） |
| Georgia | 5（0.01%） | 0（0.00%） | 4（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 4（0.00%） |
| Haiti | 3（0.01%） | 0（0.00%） | 3（0.00%） |
| Puerto Rico | 3（0.01%） | 0（0.00%） | 3（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| Ghana | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| País Vasco | 1（0.00%） | 0（0.00%） | 1（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| Monaco | 1（0.00%） | 0（0.00%） | 0（0.00%） |
| Taiwan | 3（0.01%） | 0（0.00%） | 0（0.00%） |
| 配上了但没有国籍 | 1,166（2.17%） | 0（0.00%） | 3,850（1.81%） |
| 没配上 MB | 26,946（50.06%） | 0（0.00%） | 85,400（40.17%） |
| 合计（分母） | 53,825 | 1,276 | 212,614 |

## 4. 作者自己写的国籍

人工核对表 nationality 列原样计数，全部 2,786 行（包括第 1 节去掉的 3 个非人名和名字栏写成 British 的那一行）。"换成的国家"用 out/bias_chapter/unmatched_check.md C.2 节的严格对照表，一个形容词对应几个地区时取第一个（例如 British 取 United Kingdom）；"换成国家后的人数"是换成这个国家的全部形容词的人数之和。

| nationality（原样） | 人数 | 占比 | 换成的国家 | 换成国家后的人数 |
|---|---|---|---|---|
| German | 364 | 13.07% | Germany | 364 |
| French | 322 | 11.56% | France | 322 |
| American | 267 | 9.58% | United States | 267 |
| British | 179 | 6.42% | United Kingdom | 179 |
| Italian | 169 | 6.07% | Italy | 169 |
| Russian | 135 | 4.85% | Russia | 135 |
| Austrian | 90 | 3.23% | Austria | 90 |
| Polish | 74 | 2.66% | Poland | 74 |
| Spanish | 66 | 2.37% | Spain | 66 |
| Belgian | 47 | 1.69% | Belgium | 47 |
| Norwegian | 32 | 1.15% | Norway | 32 |
| Czech | 29 | 1.04% | Czechia | 29 |
| Swedish | 28 | 1.01% | Sweden | 28 |
| Brazilian | 25 | 0.90% | Brazil | 25 |
| Hungarian | 25 | 0.90% | Hungary | 25 |
| Dutch | 23 | 0.83% | Netherlands | 23 |
| Danish | 22 | 0.79% | Denmark | 22 |
| Australian | 21 | 0.75% | Australia | 21 |
| Ukrainian | 16 | 0.57% | Ukraine | 16 |
| Canadian | 16 | 0.57% | Canada | 16 |
| Finnish | 15 | 0.54% | Finland | 15 |
| Mexican | 14 | 0.50% | Mexico | 14 |
| Argentine | 13 | 0.47% | （对照表外） |  |
| Swiss | 13 | 0.47% | Switzerland | 13 |
| Bohemian | 12 | 0.43% | （对照表外） |  |
| Irish | 10 | 0.36% | Ireland | 10 |
| Japanese | 9 | 0.32% | Japan | 9 |
| Portuguese | 9 | 0.32% | Portugal | 9 |
| Romanian | 7 | 0.25% | Romania | 7 |
| Armenian | 7 | 0.25% | Armenia | 7 |
| Chinese | 6 | 0.22% | China | 6 |
| Cuban | 6 | 0.22% | （对照表外） |  |
| Chilean | 5 | 0.18% | Chile | 5 |
| Croatian | 5 | 0.18% | Croatia | 5 |
| Venezuelan | 4 | 0.14% | （对照表外） |  |
| Uruguayan | 3 | 0.11% | Uruguay | 3 |
| Filipino | 3 | 0.11% | （对照表外） |  |
| Colombian | 3 | 0.11% | （对照表外） |  |
| Iranian | 2 | 0.07% | Iran | 2 |
| Icelandic | 2 | 0.07% | （对照表外） |  |
| Indian | 2 | 0.07% | India | 2 |
| Bulgarian | 2 | 0.07% | Bulgaria | 2 |
| Belarusian | 2 | 0.07% | Belarus | 2 |
| Azerbaijani | 2 | 0.07% | （对照表外） |  |
| Egyptian | 1 | 0.04% | （对照表外） |  |
| Latvian | 1 | 0.04% | Latvia | 1 |
| Greek | 1 | 0.04% | Greece | 1 |
| Nigerian | 1 | 0.04% | （对照表外） |  |
| Peruvian | 1 | 0.04% | Peru | 1 |
| Turkish | 1 | 0.04% | Türkiye | 1 |
| Lithuanian | 1 | 0.04% | Lithuania | 1 |
| Paraguayan | 1 | 0.04% | （对照表外） |  |
| Ecuadorean | 1 | 0.04% | （对照表外） |  |
| unknown | 671 | 24.08% | （单列） |  |
| 合计 | 2,786 | 100.00% |  |  |

对照表内 2,066 人，对照表外 49 人（12 种取值），unknown 671 人。

## 5. 重叠（按 MB 作曲家 mb_gid）

只算 usable 的配对，因为同一个人在不同年份的 key 拼写可能不同。**没配上 MB 的作曲家无法比较**：IMSLP 7,418 个 key；GiantMIDI 候选表（2026 年复现） 19,273 个 key；GiantMIDI 作者人工核对的作曲家表 1,158 个 key。

| 来源 | usable 的 MB 作曲家 | 其中在人工核对表里 | 占比 |
|---|---|---|---|
| IMSLP | 3,066 | 1,239 | 40.41% |
| MAESTRO | 43 | 41 | 95.35% |
| GiantMIDI 候选表（2026 年复现） | 8,111 | 1,586 | 19.55% |

人工核对表 usable 的 MB 作曲家 1,625 位：在复现表里 1,586 位（97.60%），不在复现表里 **39** 位，全部列在 5.2。

### 5.1 主表里的复现表，按在不在人工核对表里拆开

分母是复现表 usable 的 key（8,113 个）：在人工核对表里 **1,587** 个，不在 **6,526** 个。复现表没配上 MB 的 19,273 个 key 判断不了在不在，单列一行，不计入这两列的分母。

| nationality_approx | 复现表：在人工核对表里 | 复现表：不在人工核对表里 |
|---|---|---|
| France | 269（16.95%） | 955（14.63%） |
| Germany | 255（16.07%） | 933（14.30%） |
| United States | 175（11.03%） | 746（11.43%） |
| United Kingdom | 125（7.88%） | 584（8.95%） |
| Italy | 119（7.50%） | 845（12.95%） |
| Russia | 77（4.85%） | 102（1.56%） |
| Austria | 67（4.22%） | 251（3.85%） |
| Poland | 49（3.09%） | 59（0.90%） |
| Spain | 42（2.65%） | 167（2.56%） |
| Belgium | 40（2.52%） | 120（1.84%） |
| Czechia | 34（2.14%） | 110（1.69%） |
| Norway | 23（1.45%） | 31（0.48%） |
| Hungary | 22（1.39%） | 48（0.74%） |
| Sweden | 21（1.32%） | 76（1.16%） |
| Denmark | 18（1.13%） | 108（1.65%） |
| Brazil | 16（1.01%） | 46（0.70%） |
| Netherlands | 15（0.95%） | 91（1.39%） |
| Finland | 15（0.95%） | 21（0.32%） |
| Soviet Union | 14（0.88%） | 18（0.28%） |
| Switzerland | 13（0.82%） | 52（0.80%） |
| Flanders | 9（0.57%） | 106（1.62%） |
| England | 9（0.57%） | 96（1.47%） |
| Mexico | 9（0.57%） | 26（0.40%） |
| Argentina | 8（0.50%） | 34（0.52%） |
| Ukraine | 8（0.50%） | 16（0.25%） |
| Australia | 8（0.50%） | 13（0.20%） |
| Romania | 7（0.44%） | 13（0.20%） |
| Portugal | 6（0.38%） | 34（0.52%） |
| Ireland | 6（0.38%） | 22（0.34%） |
| Japan | 6（0.38%） | 17（0.26%） |
| Cuba | 6（0.38%） | 10（0.15%） |
| Croatia | 5（0.32%） | 8（0.12%） |
| Chile | 4（0.25%） | 1（0.02%） |
| Canada | 3（0.19%） | 34（0.52%） |
| Latvia | 3（0.19%） | 5（0.08%） |
| Armenia | 3（0.19%） | 0（0.00%） |
| China | 2（0.13%） | 5（0.08%） |
| Uruguay | 2（0.13%） | 2（0.03%） |
| Iran | 2（0.13%） | 1（0.02%） |
| Azerbaijan | 1（0.06%） | 9（0.14%） |
| Czechoslovakia | 1（0.06%） | 8（0.12%） |
| Greece | 1（0.06%） | 6（0.09%） |
| Lithuania | 1（0.06%） | 6（0.09%） |
| Venezuela | 1（0.06%） | 5（0.08%） |
| Serbia | 1（0.06%） | 4（0.06%） |
| Bulgaria | 1（0.06%） | 3（0.05%） |
| Iceland | 1（0.06%） | 3（0.05%） |
| Israel | 1（0.06%） | 3（0.05%） |
| Colombia | 1（0.06%） | 2（0.03%） |
| Québec | 1（0.06%） | 2（0.03%） |
| East Germany | 1（0.06%） | 0（0.00%） |
| Liechtenstein | 1（0.06%） | 0（0.00%） |
| Paraguay | 1（0.06%） | 0（0.00%） |
| País Vasco | 1（0.06%） | 0（0.00%） |
| Puerto Rico | 1（0.06%） | 0（0.00%） |
| Türkiye | 0（0.00%） | 10（0.15%） |
| Scotland | 0（0.00%） | 9（0.14%） |
| New Zealand | 0（0.00%） | 5（0.08%） |
| Wales | 0（0.00%） | 5（0.08%） |
| Estonia | 0（0.00%） | 4（0.06%） |
| Guatemala | 0（0.00%） | 4（0.06%） |
| Peru | 0（0.00%） | 4（0.06%） |
| Luxembourg | 0（0.00%） | 3（0.05%） |
| Philippines | 0（0.00%） | 3（0.05%） |
| Albania | 0（0.00%） | 2（0.03%） |
| Ecuador | 0（0.00%） | 2（0.03%） |
| Georgia | 0（0.00%） | 2（0.03%） |
| Kingdom of the Netherlands | 0（0.00%） | 2（0.03%） |
| Slovenia | 0（0.00%） | 2（0.03%） |
| Galicia | 0（0.00%） | 1（0.02%） |
| Ghana | 0（0.00%） | 1（0.02%） |
| Haiti | 0（0.00%） | 1（0.02%） |
| India | 0（0.00%） | 1（0.02%） |
| Kazakhstan | 0（0.00%） | 1（0.02%） |
| Moldova | 0（0.00%） | 1（0.02%） |
| Northern Ireland | 0（0.00%） | 1（0.02%） |
| Slovakia | 0（0.00%） | 1（0.02%） |
| South Korea | 0（0.00%） | 1（0.02%） |
| Wallonie | 0（0.00%） | 1（0.02%） |
| 配上了但没有国籍 | 56（3.53%） | 602（9.22%） |
| 合计（分母） | 1,587 | 6,526 |
| （另）没配上 MB，无法判断 | 19,273 |  |

### 5.2 人工核对表 usable 的作曲家里，不在复现表里的 39 位（全部）

"拆成的 key" 是人工核对表的名字按最后一个词拆成的"姓, 名"（r3 对照表的 source_split_key），用它在复现表里找同一个 key。

| 拆成的 key | 人工核对表的名字 | MB 名字 | MB 生卒年 | 复现表里的情况 |
|---|---|---|---|---|
| Allen, Euphemia | Euphemia Allen | Euphemia Allen | 1861-1949 | 复现表里没有这个 key |
| Baron, Maurice | Maurice Baron | Maurice Baron | 1899-1964 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Berge, Sigurd | Sigurd Berge | Sigurd Berge | 1929-2002 | 复现表里没有这个 key |
| Bianciardi, Francesco | Francesco Bianciardi | Francesco Bianciardi | 1570-1607 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Bremner, Robert | Robert Bremner | Robert Bremner | 1713-1789 | 复现表里没有这个 key |
| Dahl, Adrian | Adrian Dahl | Adrian Dahl | 1864-1935 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Damas, Tomás | Tomás Damas | Tomás Damas | 1825-1890 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Decq, Adhemar | Adhemar Decq | Adhémar Decq | 1850-1925 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Delcroix, Léon | Léon Delcroix | Léon Delcroix | 1880-1938 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Dowland, Robert | Robert Dowland | Robert Dowland | 1591-1641 | 复现表里没有这个 key |
| Dulcken, Ferdinand Quentin | Ferdinand Quentin Dulcken | Ferdinand Quentin Dulcken | 1837-1901 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Elorduy, Ernesto Medina | Ernesto Medina Elorduy | Ernesto Elorduy | 1855-1913 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Enthoven, Emile | Emile Enthoven | Emile Enthoven | 1903-1950 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Evans, D. Emlyn | D. Emlyn Evans | David Emlyn Evans | 1843-1913 | 复现表有这个 key，没有 usable 的配对（alias_unverified） |
| Fries, Albin | Albin Fries | Albin Fries | 1955- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Gabunia, Nodar | Nodar Gabunia | Nodar Gabunia | 1933-2000 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Haussner, Gert | Gert Haussner | Gert Haussner | 1963- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Hillemacher, Lucien Joseph Edouard | Lucien Joseph Edouard Hillemacher | Lucien Hillemacher | 1860-1909 | 复现表里没有这个 key |
| Iliev, Grigor | Grigor Iliev | Grigor Iliev | 1977- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Kan-no, Shigeru | Shigeru Kan-no | Shigeru Kan-no | 1959- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Kempinski, Leo A. | Leo A. Kempinski | Leo Kempinski | 1891-1958 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Knittl, Karel | Karel Knittl | Karel Knittl | 1853-1907 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Kronke, Emil | Emil Kronke | Emil Kronke | 1865-1938 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Mascheroni, Edoardo | Edoardo Mascheroni | Edoardo Mascheroni | 1859-1941 | 复现表里没有这个 key |
| Moretti, Federico | Federico Moretti | Federico Moretti | 1765-1838 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Noetel, Konrad Friedrich | Konrad Friedrich Noetel | Konrad Friedrich Noetel | 1903-1947 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Okonsar, Mehmet K. | Mehmet K. Okonsar | David Ezra Okonşar | 1961- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Panchenko, Semyon | Semyon Panchenko | Semyon Viktorovich Panchenko | 1867-1937 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Pickering, Jane | Jane Pickering | Jane Pickering | - | 复现表里没有这个 key |
| Pícha, František | František Pícha | František Pícha | 1893-1964 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Rosellen, Henri | Henri Rosellen | Henri Rosellen | 1811-1876 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Rotta, Antonio | Antonio Rotta | Antonio Rotta | 1495-1549 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Schiavone, Mauro | Mauro Schiavone | Mauro Schiavone | 1975- | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Schulhof, Otto | Otto Schulhof | Otto Schulhof | 1889-1958 | 复现表里没有这个 key |
| Spergher, Ignaz | Ignaz Spergher | Ignazio Spergher | 1734-1808 | 复现表里没有这个 key |
| Sveinbjörnsson, Sveinbjörn | Sveinbjörn Sveinbjörnsson | Sveinbjörn Sveinbjörnsson | 1847-1927 | 复现表里没有这个 key |
| Tavan, Émile | Émile Tavan | Émile Tavan | 1849-1929 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Tofft, Alfred | Alfred Tofft | Alfred Tofft | 1865-1931 | 复现表有这个 key，没有 usable 的配对（unmatched） |
| Vardapet, Komitas | Komitas Vardapet | Soghomon Soghomonian | 1869-1935 | 复现表里没有这个 key |

## 6. 人工核对表和 MB 不一致的分类（附录 A 的 130 位）

**分类的来历：** 新分类表 validation/manual_checked_vs_mb_review_r3.csv（SHA-256 前 8 位 36f4d981）。它是旧分类表 validation/manual_checked_vs_mb_review.csv（SHA-256 前 8 位 18fb56a6，只有 Alba Rosa Viëtor 一格说明 2026-12-03 按来源更新、Martín Lazare 一格说明 2026-12-04 改成指向新分类表）去掉 3 行、加上 4 行，两表都有的 126 行里，13 行按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）改了（第 6.5 节），其余和旧分类表逐格相同。旧分类表的来历：聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。新加的 4 行也是聊天里的 Claude 判断，没有逐个查证。其中 Émile Wesly（2026-11-30）和 Martín Lazare（2026-12-04，移民或出生地改为错误，来源 Parent 1907）两行由作者改。2026-11-25 聊天里的 Claude 上网查证了 12 行，按查证结果改了 category、confidence、note（用户同意）（note 写"已上网查证"）：两表都有的 11 行见第 6.5 节，新加的 Nodar Gabunia 见第 6.4 节。

**新旧分类表为什么不同：** 旧分类表对应旧版（借作者候选表的桥）的 129 位不一致。这一版人工核对表直接对齐 MB 后，其中 3 位不再是不一致（6.3 写明原因），另有 4 位新出现的不一致（6.4）；其余 126 位仍配到同一位 MB 作曲家、国籍仍不一致，分类照旧。"同一位 MB 作曲家"指旧版配到的 mb_gid 和这一版直接对齐配到的相同。

**判断的原则（用户 2026-11-18 重申）：** 国籍以作曲家主要创作时期所属的国家或政治文化实体为准，不按后来的国界改写（包括后来被吞并、占领的情况）；可以加注今天的位置。nationality_approx 是这条原则的近似，基本照 MB 的 area 记：area 是国家或保留的 9 个 Subdivision 的原样照抄，是城市或其他行政区的上溯到今天所属的国家（87 位），area 是 Europe 的留空（5 位）。MB 有时按今天的国界记，例如 Wilhelm Posse 记 Poland、August Heinrich von Weyrauch 记 Latvia、Sergei Bortkiewicz 记 Ukraine（见本报告附录 A）；上溯这一步同样按今天的国家归，例如 Paolo Aretino（1508-1584）的 area 是 Venezia，nationality_approx 记 Italy。

原则里的人数按新总表重算：上溯到今天所属国家的 87 位（旧版 78 位）、area 是 Europe 留空的 5 位（旧版 5 位）；三个例子仍在本报告附录 A，MB 的国家没变；Paolo Aretino 的记录没变。

### 6.1 按 category 计数

| category | 旧分类表（129 行） | 新分类表（130 行） | 占新分类表 130 位的比例 |
|---|---|---|---|
| 错误 | 18 | 17 | 13.08% |
| 其中 confidence 高 | 9 | 13 | 10.00% |
| 其中 confidence 中 | 9 | 3 | 2.31% |
| 其中 confidence 低 | 0 | 1 | 0.77% |
| 移民或出生地 | 67 | 73 | 56.15% |
| 历史疆域 | 31 | 31 | 23.85% |
| 可能不是同一个人 | 4 | 2 | 1.54% |
| 存疑 | 9 | 7 | 5.38% |
| 未分类 |  | 0 | 0.00% |
| 合计 | 129 | 130 | 100.00% |

### 6.2 历史疆域（31 位）

| 名字 | 人工核对表的国籍 | MB 的国家 | era_entity | modern_location | follows_principle | note |
|---|---|---|---|---|---|---|
| Charles Ancliffe | Irish | United Kingdom | 大不列颠及爱尔兰联合王国（主要在英格兰） | 出生地今属爱尔兰 | MB | 人工核对表的 Irish 是按今天的国界（爱尔兰 1922 年独立） |
| František Xaver Dušek | German | Czechia | 波希米亚（哈布斯堡君主国），在布拉格 | 捷克 | MB | 捷克作曲家；波希米亚当时属神圣罗马帝国 |
| Ivan Kryzhanovsky | Ukrainian | Russia | 俄罗斯帝国（主要在圣彼得堡） | 出生地基辅今属乌克兰 | MB | 生于基辅 |
| Jadwiga Sarnecka | Russian | Poland | 加利西亚（奥匈帝国）的波兰文化圈，在克拉科夫 | 波兰；出生地今属乌克兰 | MB | 波兰作曲家，生于俄罗斯帝国治下 |
| Juan Morel Campos | American | Puerto Rico | 波多黎各（西班牙殖民地） | 波多黎各（美国属地） | MB | 1896 年去世，美国 1898 年才占领波多黎各；人工核对表的 American 是后来的统治者 |
| Lupus Hellinck | French | Flanders | 佛兰德伯国（哈布斯堡尼德兰），在布鲁日 | 比利时 | MB | 法兰德斯乐派，在布鲁日工作 |
| Mykhaylo Verbytskyi | Polish | Ukraine | 加利西亚（奥地利帝国）的乌克兰（鲁塞尼亚）文化圈 | 出生和工作的地方今属波兰 | MB | 乌克兰国歌的作曲者；当时属奥地利帝国的加利西亚，出生和工作的地方今属波兰；人工核对表的 Polish 是按今天的国界 |
| Reinhold Glière | Ukrainian | Russia | 俄罗斯帝国、苏联（主要在莫斯科） | 出生地基辅今属乌克兰 | MB | 生于基辅 |
| Stanisław Niewiadomski | Ukrainian | Poland | 加利西亚（奥匈帝国），1918 年后的波兰，主要在利沃夫 | 乌克兰 | MB | 人工核对表的 Ukrainian 是按今天的国界 |
| Sylvius Leopold Weiss | Austrian | Germany | 萨克森（德累斯顿，神圣罗马帝国），生于西里西亚 | 德国；出生地今属波兰 | MB | 生于西里西亚（当时属哈布斯堡），在德累斯顿工作 |
| Victor Hollaender | Polish | Germany | 德意志帝国（主要在柏林） | 出生地今属波兰 | MB | 人工核对表的 Polish 是按今天的国界 |
| August Heinrich von Weyrauch | German | Latvia | 利沃尼亚（俄罗斯帝国），波罗的海德意志人 | 拉脱维亚 | 人工核对表 | MB 的 Latvia 是按今天的国界；他的生平我不熟 |
| Boris Pasternak | Russian | Soviet Union | 俄罗斯帝国（他的音乐作品写于 1910 年前） | 俄罗斯 | 人工核对表 | MB 记苏联，人工核对表写俄国 |
| Felix Blumenfeld | Russian | Soviet Union | 俄罗斯帝国（主要创作在 1917 年前） | 出生地今属乌克兰 | 人工核对表 | MB 记苏联，人工核对表写俄国 |
| Johann Kaspar Mertz | Austrian | Hungary | 奥地利帝国（主要在维也纳），生于普雷斯堡（当时属匈牙利王国） | 出生地今属斯洛伐克 | 人工核对表 | 生于普雷斯堡（今布拉迪斯拉发），在维也纳工作 |
| Loyset Compère | French | Flanders | 法国宫廷，生于法兰德斯一带 | 出生地今属法国北部或比利时 | 人工核对表 | 法兰德斯乐派，在法国宫廷工作 |
| Wilhelm Posse | German | Poland | 德意志帝国（主要在柏林），生于布龙贝格（当时属普鲁士） | 出生地今属波兰 | 人工核对表 | MB 的 Poland 是按今天的国界 |
| Aleksandr Veprik | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Bedřich Smetana | Austrian | Czechia | 波希米亚（奥地利帝国） | 捷克 | 两边都行 | 捷克民族乐派代表；波希米亚当时属奥地利帝国 |
| Ivan Shishov | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Leonid Polovinkin | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Sergey Protopopov | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Vissarion Shebalin | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Vladimir Shcherbachyov | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Václav Jan Tomášek | Austrian | Czechia | 波希米亚（奥地利帝国） | 捷克 | 两边都行 | 在布拉格工作；波希米亚当时属奥地利帝国 |
| Yury Kochurov | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Yury Shaporin | Russian | Soviet Union | 苏联 | 俄罗斯 | 两边都行 | MB 记苏联，人工核对表写俄国 |
| Franz Bendel | Czech | Austria | 普鲁士（主要在柏林），生于波希米亚 | 出生地今属捷克 | 两边都不对 | 生于波希米亚（今捷克），当时属奥地利帝国 |
| Johannes Martini | French | Flanders | 费拉拉公国，生于法兰德斯一带 | 意大利 | 两边都不对 | 法兰德斯乐派，在费拉拉工作 |
| Sergei Bortkiewicz | Russian | Ukraine | 主要在柏林和维也纳（1925 年入奥地利籍），生于哈尔科夫（俄罗斯帝国） | 出生地今属乌克兰 | 两边都不对 | MB 的 Ukraine 是按今天的国界；人工核对表写的是出生时的国家 |
| Árpád Doppler | Austrian | Hungary | 德意志帝国（在斯图加特任教），生于佩斯 | 德国 | 两边都不对 | 奥匈帝国时期 |

按 follows_principle 计数：

| follows_principle | 旧分类表 | 新分类表 |
|---|---|---|
| MB | 11 | 11 |
| 人工核对表 | 6 | 6 |
| 两边都行 | 10 | 10 |
| 两边都不对 | 4 | 4 |
| 合计 | 31 | 31 |

### 6.3 新分类表和旧分类表的差别：旧分类表有、新分类表去掉的 3 行（全部）

| 名字 | 人工核对表的国籍 | 旧版 MB 的国家 | 旧分类 | 去掉的原因 |
|---|---|---|---|---|
| François Le Cocq | French | Belgium | 存疑 | 没配上了（r3：unmatched，no_artist） |
| Louis XIII King of France | British | France | 错误 | 没配上了（r3：unmatched，no_artist） |
| Nils Larsen | Norwegian | United States | 可能不是同一个人 | 没配上了（r3：r3_review_reject，r3_review_reject） |

### 6.4 新分类表和旧分类表的差别：新分类表加上的 4 行（全部）

这几位是人工核对表直接对齐 MB 后新出现的不一致。category、confidence、note 是聊天里的 Claude 判断，没有逐个查证；其中 Nodar Gabunia 一行 2026-11-25 按聊天里的 Claude 上网查证的结果改了（用户同意）。

| MB 的 nationality_approx | 人工核对表的名字 | 人工核对表的国籍 | 人工核对表的生卒年 | MB 名字 | MB 生卒年 | 旧版的情况 | category | confidence | note |
|---|---|---|---|---|---|---|---|---|---|
| Belgium | Mehmet K. Okonsar | Turkish | 1961-- | David Ezra Okonşar | 1961- | 旧版没配上 MB | 移民或出生地 | 中 | 土耳其出生的钢琴家、作曲家，后来住在比利时；MB 记的名字是 David Ezra Okonşar，Mehmet Okonsar 是 MB 里这位的另一个名字（聊天里的 Claude 判断，没有逐个查证） |
| Georgia | Nodar Gabunia | Dutch | 1933-2000 | Nodar Gabunia | 1933-2000 | 旧版没配上 MB | 移民或出生地 | 中 | 格鲁吉亚作曲家、钢琴家，1933 年生于第比利斯，主要在第比利斯工作，2000 年卒于阿姆斯特丹，有资料说曾在海牙皇家音乐学院客座任教（已上网查证）；Dutch 可能对应晚年在荷兰（推测） |
| United Kingdom | Edgar Leslie Bainton | Australian | 1880-1956 | Edgar Bainton | 1880-1956 | 旧版没配上 MB | 移民或出生地 | 高 | 英国作曲家，1934 年起在澳大利亚工作，死于悉尼（聊天里的 Claude 判断，没有逐个查证） |
| United States | Ferdinand Quentin Dulcken | British | 1837-1901 | Ferdinand Quentin Dulcken | 1837-1901 | 旧版没配上 MB | 移民或出生地 | 中 | 生于伦敦，后来在美国工作（聊天里的 Claude 判断，没有逐个查证） |

### 6.5 新分类表里改了的行（13 行，按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意））

| 名字 | 旧分类表 category、confidence | 新分类表 category、confidence | 新分类表 note |
|---|---|---|---|
| Alberto Williams | 错误、中 | 错误、高 | 生于布宜诺斯艾利斯、一生在阿根廷工作的阿根廷作曲家；传记作者 Pickenhayn 说他的父母生于阿根廷、父系祖父母是英格兰人，没有找到和爱尔兰的关系（已上网查证） |
| Ata Ghavidel | 错误、高 | 错误、高 | 人工核对表写 1320-1360；IMSLP 把他列在 Iranian people，作品写于 2017-2018 年（已上网查证）；MB 是 1988 年生的当代作曲家 |
| Ede Poldini | 错误、中 | 错误、高 | 匈牙利作曲家，1869 年生于佩斯，1908 年起住瑞士沃韦一带（已上网查证）；没有找到和比利时的关系；人工核对表的生卒年也不对 |
| Eduardo Souto | 错误、中 | 错误、中 | 巴西作曲家，1882 年生于圣保罗州圣维森特（一说桑托斯），1942 年卒于里约热内卢（已上网查证，IMSLP 也写 1882-1942）；人工核对表的卒年 1934 不对；Portuguese 的来由没有查到 |
| Enrique Soro | 错误、中 | 错误、中 | 1884 年生于智利康塞普西翁，父亲是定居当地的意大利作曲家 José Soro Sforza；在米兰学习后回智利，主要在智利工作（已上网查证）；Italian 对应的是父亲的国籍 |
| Ernest Bucalossi | 错误、中 | 错误、中 | 1863 年生于伦敦，父亲 Procida Bucalossi 生于佛罗伦萨；一直在伦敦的剧院工作（已上网查证）；Italian 对应的是父亲的国籍 |
| Eugène Lacroix | 错误、中 | 移民或出生地、中 | 法国管风琴家、作曲家，1858 年生于英格兰萨里郡 Esher，在巴黎工作，1950 年卒于巴黎（Presto Music、musicanet 的资料，已上网查证）；British 对应出生地；两边生卒年相同 |
| Gerald Tyrwhitt | 可能不是同一个人、中 | 错误、高 | IMSLP 的 Tyrwhitt, Gerald 就是英国作曲家 Lord Berners（1883-1950），钢琴曲 Le poisson d'or 写于 1915 年（已上网查证）；人工核对表的 1767-1848 和 Indian 都不对 |
| Gustav Saenger | 错误、中 | 错误、高 | 美国小提琴家、编辑，1865 年生于纽约，1935 年卒于纽约，长期任 Carl Fischer 的编辑（已上网查证）；没有找到和西班牙的关系 |
| Jāzeps Vītols | 错误、中 | 移民或出生地、中 | 拉脱维亚作曲家，生于瓦尔米耶拉（俄罗斯帝国），1886-1918 年在圣彼得堡音乐学院任教，之后在里加，1944 年去德国，1948 年卒于吕贝克（已上网查证）；German 可能对应晚年在德国（推测） |
| Martín Lazare | 移民或出生地、低 | 错误、低 | 生于布鲁塞尔，卒于布鲁塞尔。在海牙和巴黎音乐学院学习，在英国、德国巡演，在美国和加拿大长住，之后定居布鲁塞尔教书（Parent 1907，第 2 卷第 170 页；书的索引写 Belge）。除在巴黎学习外，没有找到他和法国有关的来源。 |
| Vinzenz Lachner | 错误、中 | 错误、高 | 德国作曲家、指挥，生于 Rain am Lech，长期在曼海姆任乐长，卒于卡尔斯鲁厄（已上网查证）；没有找到和美国的关系 |
| Émile Wesly | 存疑、低 | 移民或出生地、低 | Born in Maastricht (Netherlands); lived in Brussels and Paris; naturalised French in 1925 (German Wikipedia); IMSLP category Belgian people; the MusicBrainz life dates 1887 to 1939 are not supported by the archived sources |

## 7. 和旧版比

旧版是 out/bias_chapter/nationality_comparison.md（借作者候选表的桥、旧对照表、旧总表），这里的旧版数字是重算的（见开头）。分母（作曲家 key，排除非人名）两版相同。

### 7.1 各来源有国籍的作曲家

| 来源 | 分母 | 配上 MB（usable）的作曲家（旧 → 新） | 有国籍的作曲家（旧 → 新） |
|---|---|---|---|
| IMSLP | 10,485 | 2,906 → 3,067 | 2,700（25.75%） → 2,831（27.00%） |
| MAESTRO | 43 | 43 → 43 | 43（100.00%） → 43（100.00%） |
| GiantMIDI 候选表（2026 年复现） | 27,386 | 7,878 → 8,113 | 7,234（26.41%） → 7,455（27.22%） |
| GiantMIDI 作者人工核对的作曲家表 | 2,783 | 1,584 → 1,625 | 1,525（54.80%） → 1,557（55.95%） |

### 7.2 六个国家的比例，占全部作曲家（主表的分母）

| nationality_approx | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI 候选表（2026 年复现）（旧 → 新） | GiantMIDI 作者人工核对的作曲家表（旧 → 新） |
|---|---|---|---|---|
| France | 4.21% → 4.38%（441 → 459） | 13.95% → 13.95%（6 → 6） | 4.35% → 4.47%（1,190 → 1,224） | 9.70% → 9.77%（270 → 272） |
| Germany | 4.03% → 4.16%（423 → 436） | 18.60% → 18.60%（8 → 8） | 4.22% → 4.34%（1,156 → 1,188） | 9.09% → 9.20%（253 → 256） |
| United States | 3.97% → 4.08%（416 → 428） | 4.65% → 4.65%（2 → 2） | 3.26% → 3.36%（894 → 921） | 6.32% → 6.32%（176 → 176） |
| Italy | 1.23% → 1.27%（129 → 133） | 4.65% → 4.65%（2 → 2） | 3.44% → 3.52%（942 → 964） | 4.28% → 4.42%（119 → 123） |
| Russia | 1.09% → 1.15%（114 → 121） | 18.60% → 18.60%（8 → 8） | 0.63% → 0.65%（173 → 179） | 2.73% → 2.80%（76 → 78） |
| Poland | 0.67% → 0.72%（70 → 76） | 2.33% → 2.33%（1 → 1） | 0.37% → 0.39%（101 → 108） | 1.72% → 1.76%（48 → 49） |
| 分母 | 10,485 → 10,485 | 43 → 43 | 27,386 → 27,386 | 2,783 → 2,783 |

### 7.3 六个国家的比例，占有国籍的作曲家（2.1 的分母）

| nationality_approx | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI 候选表（2026 年复现）（旧 → 新） | GiantMIDI 作者人工核对的作曲家表（旧 → 新） |
|---|---|---|---|---|
| France | 16.33% → 16.21%（441 → 459） | 13.95% → 13.95%（6 → 6） | 16.45% → 16.42%（1,190 → 1,224） | 17.70% → 17.47%（270 → 272） |
| Germany | 15.67% → 15.40%（423 → 436） | 18.60% → 18.60%（8 → 8） | 15.98% → 15.94%（1,156 → 1,188） | 16.59% → 16.44%（253 → 256） |
| United States | 15.41% → 15.12%（416 → 428） | 4.65% → 4.65%（2 → 2） | 12.36% → 12.35%（894 → 921） | 11.54% → 11.30%（176 → 176） |
| Italy | 4.78% → 4.70%（129 → 133） | 4.65% → 4.65%（2 → 2） | 13.02% → 12.93%（942 → 964） | 7.80% → 7.90%（119 → 123） |
| Russia | 4.22% → 4.27%（114 → 121） | 18.60% → 18.60%（8 → 8） | 2.39% → 2.40%（173 → 179） | 4.98% → 5.01%（76 → 78） |
| Poland | 2.59% → 2.68%（70 → 76） | 2.33% → 2.33%（1 → 1） | 1.40% → 1.45%（101 → 108） | 3.15% → 3.15%（48 → 49） |
| 分母 | 2,700 → 2,831 | 43 → 43 | 7,234 → 7,455 | 1,525 → 1,557 |

### 7.4 人工核对表和 MB 的国籍比较

口径和旧版附录 A 相同（严格对照表）。"一致的比例" = 一致 / (一致 + 不一致)，即两边都有可比的国籍的作曲家里一致的比例。

| 类别 | 旧版 | 这一版 |
|---|---|---|
| 名字没连上（只在旧版：名字栏写成 British 的那一行） | 1 | 0 |
| 没配上 MB（含 3 个非人名；这一版也含名字栏写成 British 的那一行） | 1,201 | 1,161 |
| 配上了但 MB 没有国籍 | 59 | 68 |
| 人工核对表写 unknown | 70 | 71 |
| 人工核对表的国籍在对照表外 | 27 | 27 |
| 一致 | 1,299 | 1,329 |
| 不一致 | 129 | 130 |
| 合计 | 2,786 | 2,786 |
| 一致的比例 | 90.97% | 91.09% |

### 7.5 人工核对表标 British、MB 不是英国或爱尔兰的

"英国或爱尔兰" 指 nationality_approx 是 England、Ireland、Northern Ireland、Scotland、United Kingdom、Wales（和 data_provenance.md 的口径相同）。

|  | 旧版 | 这一版 |
|---|---|---|
| 人工核对表标 British、配上 MB 且 MB 有国籍的 | 134 | 135 |
| 其中 MB 不是英国或爱尔兰的 | 13 | 13 |
| 占比 | 9.70% | 9.63% |

只在旧版里的 1 位：Louis XIII King of France。只在这一版里的 1 位：Ferdinand Quentin Dulcken。

## 附录 A. 人工核对表和 MB 不一致的完整名单（130 位）

和 composer_master_report.md 第 5 节同一个口径（严格对照表）。按 MB 的国家排序，供逐个判断是错误还是移民；不一致不等于人工核对表错了。
最后三列 category、confidence、follows_principle 来自新分类表（来历见第 6 节）。

| MB 的 nationality_approx | 人工核对表的名字 | 人工核对表的国籍 | 人工核对表的生卒年 | MB 名字 | MB 生卒年 | category | confidence | follows_principle |
|---|---|---|---|---|---|---|---|---|
| Argentina | Alberto Williams | Irish | 1862-1952 | Alberto Williams | 1862-1952 | 错误 | 高 |  |
| Austria | Franz Bendel | Czech | 1833-1874 | Franz Bendel | 1833-1874 | 历史疆域 | 中 | 两边都不对 |
| Austria | Rodolphe Berger | American | 1864-1916 | Rodolphe Berger | 1864-1916 | 存疑 | 低 |  |
| Austria | Arnold von Bruck | Belgian | 1500-1554 | Arnold von Bruck | 1490-1554 | 移民或出生地 | 中 |  |
| Austria | Henri Herz | French | 1803-1888 | Henri Herz | 1803-1888 | 移民或出生地 | 高 |  |
| Austria | Erich Wolfgang Korngold | American | 1897-1957 | Erich Wolfgang Korngold | 1897-1957 | 移民或出生地 | 高 |  |
| Austria | Richard Sahla | German | 1855-1931 | Richard Sahla | 1855-1931 | 移民或出生地 | 中 |  |
| Belgium | Charles Alard | French | 1815-1888 | Charles Alard | 1837- | 可能不是同一个人 | 中 |  |
| Belgium | François Joseph Dizi | French | 1780-1840 | François-Joseph Dizi | 1780-1847 | 移民或出生地 | 中 |  |
| Belgium | Alphonse Hasselmans | French | 1845-1912 | Alphonse Hasselmans | 1845-1912 | 移民或出生地 | 高 |  |
| Belgium | Martín Lazare | French | 1829-1897 | Martin Lazare | 1829-1897 | 错误 | 低 |  |
| Belgium | Mehmet K. Okonsar | Turkish | 1961-- | David Ezra Okonşar | 1961- | 移民或出生地 | 中 |  |
| Belgium | Louis Charles Ragué | French | 1759-1794 | Louis-Charles Ragué | 1744-1793 | 存疑 | 低 |  |
| Brazil | Eduardo Souto | Portuguese | 1882-1934 | Eduardo Souto | - | 错误 | 中 |  |
| Brazil | Glauco Velásquez | Italian | 1884-1914 | Glauco Velásquez | 1884-1914 | 移民或出生地 | 中 |  |
| Chile | Enrique Soro | Italian | 1884-1954 | Enrique Soro | 1884-1954 | 错误 | 中 |  |
| Cuba | Joseph White | French | 1836-1918 | Joseph White | 1836-1918 | 移民或出生地 | 高 |  |
| Czechia | Vladislav Aloiz | Russian | 1860-1918 | Vladislav Aloiz | 1860-1918 | 移民或出生地 | 中 |  |
| Czechia | František Xaver Dušek | German | 1731-1799 | František Xaver Dušek | 1731-1799 | 历史疆域 | 中 | MB |
| Czechia | Franz Krommer | Austrian | 1759-1831 | Franz Krommer | 1759-1831 | 移民或出生地 | 高 |  |
| Czechia | Bedřich Smetana | Austrian | 1824-1884 | Bedřich Smetana | 1824-1884 | 历史疆域 | 高 | 两边都行 |
| Czechia | Václav Jan Tomášek | Austrian | 1774-1850 | Václav Jan Křtitel Tomášek | 1774-1850 | 历史疆域 | 高 | 两边都行 |
| East Germany | Hanns Eisler | Austrian | 1898-1962 | Hanns Eisler | 1898-1962 | 移民或出生地 | 高 |  |
| England | Muzio Clementi | Italian | 1752-1832 | Muzio Clementi | 1752-1832 | 移民或出生地 | 高 |  |
| Flanders | Loyset Compère | French | 1445-1518 | Loyset Compère | 1445-1518 | 历史疆域 | 中 | 人工核对表 |
| Flanders | Lupus Hellinck | French | 1493 or 1494-1541 | Lupus Hellinck | 1493-1541 | 历史疆域 | 中 | MB |
| Flanders | Johannes Martini | French | 1440-1490 | Johannes Martini | 1440-1498 | 历史疆域 | 中 | 两边都不对 |
| France | Michele Carafa | Italian | 1787-1872 | Michele Carafa | 1787-1872 | 移民或出生地 | 高 |  |
| France | Charles Collin | British | 1874-1923 | Charles-René Collin | 1827-1911 | 错误 | 高 |  |
| France | César Franck | Belgian | 1822-1890 | César Franck | 1822-1890 | 移民或出生地 | 高 |  |
| France | Eugène Lacroix | British | 1858-1950 | Eugène Lacroix | 1858-1950 | 移民或出生地 | 中 |  |
| France | Charles-Ferdinand Lenepveu | British | 1840-1910 | Charles Lenepveu | 1840-1910 | 错误 | 高 |  |
| France | André Messager | British | 1853-1929 | André Messager | 1853-1929 | 错误 | 高 |  |
| France | Ignaz Pleyel | Austrian | 1757-1831 | Ignace Joseph Pleyel | 1757-1831 | 移民或出生地 | 高 |  |
| France | Francis Poulenc | British | 1899-1963 | Francis Poulenc | 1899-1963 | 错误 | 高 |  |
| France | Louis Sauter | American | 1955-unknown | Louis Sauter | 1955- | 存疑 | 低 |  |
| France | Théophile Stern | Russian | 1803-1886 | Théophile Stern | 1803-1886 | 存疑 | 低 |  |
| France | Émile Wesly | Dutch | 1887-1926 | Émile Wesly | 1887-1939 | 移民或出生地 | 低 |  |
| Georgia | Nodar Gabunia | Dutch | 1933-2000 | Nodar Gabunia | 1933-2000 | 移民或出生地 | 中 |  |
| Germany | Eugen d' Albert | British | 1864-1932 | Eugen d’Albert | 1864-1932 | 移民或出生地 | 高 |  |
| Germany | Julius Benedict | British | 1804-1885 | Sir Julius Benedict | 1804-1885 | 移民或出生地 | 高 |  |
| Germany | Johannes Brahms | British | 1833-1897 | Johannes Brahms | 1833-1897 | 错误 | 高 |  |
| Germany | Dietrich Buxtehude | Danish | 1630-1707 | Dieterich Buxtehude | 1637-1707 | 移民或出生地 | 高 |  |
| Germany | Julius Eichberg | American | 1824-1893 | Julius Eichberg | 1824-1893 | 移民或出生地 | 高 |  |
| Germany | Walter Gieseking | French | 1895-1956 | Walter Gieseking | 1895-1956 | 移民或出生地 | 高 |  |
| Germany | Eugen Haile | American | 1873-1933 | Eugen Haile | 1873-1933 | 移民或出生地 | 中 |  |
| Germany | Johann Adolph Hasse | Italian | 1699-1783 | Johann Adolf Hasse | 1699-1783 | 移民或出生地 | 高 |  |
| Germany | Victor Hollaender | Polish | 1866-1940 | Victor Hollaender | 1866-1940 | 历史疆域 | 高 | MB |
| Germany | Vinzenz Lachner | American | 1811-1893 | Vincenz Lachner | 1811-1893 | 错误 | 高 |  |
| Germany | Paul Pabst | Russian | 1854-1897 | Paul Pabst | 1854-1897 | 移民或出生地 | 高 |  |
| Germany | Ferdinand Praeger | British | 1815-1891 | Ferdinand Praeger | 1815-1891 | 移民或出生地 | 高 |  |
| Germany | Constantin von Sternberg | Russian | 1852-1924 | Constantin von Sternberg | 1852-1924 | 移民或出生地 | 中 |  |
| Germany | Sylvius Leopold Weiss | Austrian | 1687-1750 | Sylvius Leopold Weiss | 1687-1750 | 历史疆域 | 中 | MB |
| Germany | Charles Zeuner | American | 1795-1857 | Charles Zeuner | 1795-1857 | 移民或出生地 | 高 |  |
| Hungary | Árpád Doppler | Austrian | 1857-1927 | Árpád Doppler | 1857-1927 | 历史疆域 | 低 | 两边都不对 |
| Hungary | Béla Kéler | German | 1820-1882 | Kéler Béla | 1820-1882 | 移民或出生地 | 中 |  |
| Hungary | Johann Kaspar Mertz | Austrian | 1806-1856 | Johann Kaspar Mertz | 1806-1856 | 历史疆域 | 中 | 人工核对表 |
| Hungary | Ede Poldini | Belgian | 1879-1932 | Ede Poldini | 1869-1957 | 错误 | 高 |  |
| Iran | Ata Ghavidel | Italian | 1320-1360 | Ata Ghavidel | 1988- | 错误 | 高 |  |
| Ireland | Victor Herbert | American | 1859-1924 | Victor Herbert | 1859-1924 | 移民或出生地 | 高 |  |
| Israel | Joel Engel | Russian | 1868-1927 | Joel Engel | 1868-1927 | 移民或出生地 | 高 |  |
| Italy | Tommaso Giordani | Irish | 1730-1806 | Tommaso Giordani | 1730-1806 | 移民或出生地 | 高 |  |
| Latvia | Jāzeps Vītols | German | 1863-1948 | Joseph Wihtol | 1863-1948 | 移民或出生地 | 中 |  |
| Latvia | August Heinrich von Weyrauch | German | 1788-1865 | August Heinrich von Weyrauch | 1788-1865 | 历史疆域 | 低 | 人工核对表 |
| Liechtenstein | Josef Gabriel Rheinberger | German | 1839-1901 | Josef Gabriel Rheinberger | 1839-1901 | 移民或出生地 | 高 |  |
| Netherlands | Gerard Bunk | German | 1888-1958 | Gerard Bunk | 1888-1958 | 移民或出生地 | 中 |  |
| Netherlands | Jan Brandts Buys | Austrian | 1868-1933 | Jan Brandts Buys | 1868-1933 | 移民或出生地 | 中 |  |
| Netherlands | Bernard van Dieren | British | 1887-1936 | Bernard van Dieren | 1887-1936 | 移民或出生地 | 高 |  |
| Netherlands | Daniel Van Goens | French | 1858-1904 | Daniel van Goens | 1858-1904 | 移民或出生地 | 中 |  |
| Netherlands | Julius Röntgen | German | 1855-1932 | Julius Röntgen | 1855-1932 | 移民或出生地 | 高 |  |
| Netherlands | Johann Wilhelm Wilms | German | 1772-1847 | Johann Wilhelm Wilms | 1772-1847 | 移民或出生地 | 高 |  |
| Poland | Ignaz Friedman | Australian | 1882-1948 | Ignaz Friedman | 1882-1948 | 移民或出生地 | 高 |  |
| Poland | Leopold Godowsky | American | 1870-1938 | Leopold Godowsky | 1870-1938 | 移民或出生地 | 高 |  |
| Poland | Stanisław Niewiadomski | Ukrainian | 1859-1936 | Stanisław Niewiadomski | 1859-1936 | 历史疆域 | 中 | MB |
| Poland | Wilhelm Posse | German | 1852-1925 | Wilhelm Posse | 1852-1925 | 历史疆域 | 中 | 人工核对表 |
| Poland | Jadwiga Sarnecka | Russian | 1877-1913 | Jadwiga Sarnecka | 1877-1913 | 历史疆域 | 中 | MB |
| Puerto Rico | Juan Morel Campos | American | 1857-1896 | Juan Morel Campos | 1857-1896 | 历史疆域 | 高 | MB |
| Russia | Joseph Achron | American | 1886-1943 | Joseph Achron | 1886-1943 | 移民或出生地 | 高 |  |
| Russia | Ossip Gabrilowitsch | American | 1878-1936 | Osip Solomonovich Gabrilovich | 1878-1936 | 移民或出生地 | 高 |  |
| Russia | Reinhold Glière | Ukrainian | 1875-1956 | Reinhold Glière | 1875-1956 | 历史疆域 | 中 | MB |
| Russia | Ivan Kryzhanovsky | Ukrainian | 1867-1924 | Ivan Ivanovich Kryzhanovsky | 1867-1924 | 历史疆域 | 中 | MB |
| Russia | Nikolay Rimsky-Korsakov | American | 1844-1908 | Nikolai Rimsky‐Korsakov | 1844-1908 | 错误 | 高 |  |
| Soviet Union | Felix Blumenfeld | Russian | 1863-1931 | Felix Blumenfeld | 1863-1931 | 历史疆域 | 中 | 人工核对表 |
| Soviet Union | Yury Kochurov | Russian | 1907-1952 | Yuri Vladimirovich Kochurov | 1907-1952 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Arthur Lourié | American | 1892-1966 | Arthur Vincent Lourié | 1892-1966 | 移民或出生地 | 高 |  |
| Soviet Union | Boris Pasternak | Russian | 1890-1960 | Boris Pasternak | 1890-1960 | 历史疆域 | 中 | 人工核对表 |
| Soviet Union | Leonid Polovinkin | Russian | 1894-1949 | Leonid Polovinkin | 1894-1949 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Sergey Protopopov | Russian | 1893-1954 | Sergei Protopopov | 1893-1954 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Yury Shaporin | Russian | 1887-1966 | Yuri Shaporin | 1887-1966 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Vladimir Shcherbachyov | Russian | 1889-1952 | Vladimir Vladimirovich Shcherbachov | 1889-1952 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Vissarion Shebalin | Russian | 1902-1963 | Vissarion Shebalin | 1902-1963 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Ivan Shishov | Russian | 1888-1947 | Ivan Shishov | 1888-1947 | 历史疆域 | 中 | 两边都行 |
| Soviet Union | Aleksandr Veprik | Russian | 1899-1958 | Alexander Veprik | 1899-1958 | 历史疆域 | 中 | 两边都行 |
| Switzerland | Ernest Bloch | American | 1880-1959 | Ernest Bloch | 1880-1959 | 移民或出生地 | 高 |  |
| Switzerland | Arthur Honegger | French | 1892-1955 | Arthur Honegger | 1892-1955 | 移民或出生地 | 高 |  |
| Switzerland | Joachim Raff | German | 1822-1882 | Joachim Raff | 1822-1882 | 移民或出生地 | 高 |  |
| Ukraine | Sergei Bortkiewicz | Russian | 1877-1952 | Sergei Bortkiewicz | 1877-1952 | 历史疆域 | 中 | 两边都不对 |
| Ukraine | Karol Rathaus | German | 1895-1954 | Karol Rathaus | 1895-1954 | 移民或出生地 | 中 |  |
| Ukraine | Mykhaylo Verbytskyi | Polish | 1815-1870 | Mykhailo Verbytsky | 1815-1870 | 历史疆域 | 中 | MB |
| United Kingdom | Charles Ancliffe | Irish | 1880-1952 | Charles Ancliffe | 1880-1952 | 历史疆域 | 中 | MB |
| United Kingdom | Edgar Leslie Bainton | Australian | 1880-1956 | Edgar Bainton | 1880-1956 | 移民或出生地 | 高 |  |
| United Kingdom | Ernest Bucalossi | Italian | 1859-1933 | Ernest Bucalossi | 1859-1933 | 错误 | 中 |  |
| United Kingdom | Charles Hallé | German | 1819-1895 | Sir Charles Hallé | 1819-1895 | 移民或出生地 | 高 |  |
| United Kingdom | Mark Hambourg | Russian | 1879-1960 | Mark Hambourg | 1879-1960 | 移民或出生地 | 高 |  |
| United Kingdom | Arthur Hervey | French | 1825-1892 | Arthur Hervey | 1855-1922 | 可能不是同一个人 | 中 |  |
| United Kingdom | James Hewitt | American | 1770-1827 | James Hewitt | 1770-1827 | 移民或出生地 | 高 |  |
| United Kingdom | Charles Ingle | French | 1862-1940 | Charles Ingle | 1862-1940 | 存疑 | 低 |  |
| United Kingdom | Emanuel Moór | Hungarian | 1863-1931 | Emánuel Moór | 1863-1931 | 移民或出生地 | 低 |  |
| United Kingdom | Charles Hubert Hastings Parry | Spanish | 1848-1918 | Hubert Parry | 1848-1918 | 错误 | 高 |  |
| United Kingdom | Gerald Tyrwhitt | Indian | 1767-1848 | Gerald Tyrwhitt‐Wilson, Lord Berners | 1883-1950 | 错误 | 高 |  |
| United Kingdom | Amy Woodforde-Finden | Chilean | 1860-1919 | Amy Woodforde-Finden | 1860-1919 | 移民或出生地 | 高 |  |
| United States | Alfredo Barili | Italian | 1854-1935 | Alfredo Barili | 1854-1935 | 移民或出生地 | 高 |  |
| United States | Irving Berlin | Russian | 1888-1989 | Irving Berlin | 1888-1989 | 移民或出生地 | 高 |  |
| United States | Robert Nathaniel Dett | Canadian | 1882-1943 | R. Nathaniel Dett | 1882-1943 | 移民或出生地 | 高 |  |
| United States | Ferdinand Quentin Dulcken | British | 1837-1901 | Ferdinand Quentin Dulcken | 1837-1901 | 移民或出生地 | 中 |  |
| United States | Lyonel Feininger | German | 1871-1956 | Lyonel Feininger | 1871-1956 | 移民或出生地 | 高 |  |
| United States | Horacio Fernández | Mexican | unknown-unknown | Horacio Fernández | - | 存疑 | 低 |  |
| United States | Isadore Freed | Belarusian | 1900-1960 | Isadore Freed | 1900-1960 | 移民或出生地 | 高 |  |
| United States | Rudolf Friml | Czech | 1879-1972 | Rudolf Friml | 1879-1972 | 移民或出生地 | 高 |  |
| United States | Percy Grainger | Australian | 1882-1961 | Percy Grainger | 1882-1961 | 移民或出生地 | 高 |  |
| United States | Helen Hopekirk | British | 1856-1945 | Helen Hopekirk | 1856-1945 | 移民或出生地 | 高 |  |
| United States | Mischa Levitzki | Russian | 1898-1941 | Mischa Levitzki | 1898-1941 | 移民或出生地 | 高 |  |
| United States | George Washbourne Morgan | British | 1823-1892 | George Washbourne Morgan | 1822-1892 | 移民或出生地 | 高 |  |
| United States | William Conrad Polla | German | 1876-1939 | William Conrad Polla | 1876-1939 | 存疑 | 低 |  |
| United States | Moriz Rosenthal | Polish | 1862-1946 | Moriz Rosenthal | 1862-1946 | 移民或出生地 | 高 |  |
| United States | Gustav Saenger | Spanish | 1865-1935 | Gustav Saenger | 1865-1935 | 错误 | 高 |  |
| United States | Lazare Saminsky | Russian | 1882-1959 | Lazare Saminsky | 1882-1959 | 移民或出生地 | 高 |  |
| United States | Joseph Schillinger | Ukrainian | 1895-1943 | Joseph Schillinger | 1895-1943 | 移民或出生地 | 高 |  |
| United States | Alba Rosa Viëtor | Italian | 1889-1979 | Alba Rosa Viëtor | 1889-1979 | 移民或出生地 | 低 |  |
| United States | Pietro Yon | Italian | 1886-1943 | Pietro Yon | 1886-1943 | 移民或出生地 | 高 |  |

## 附录 B. 名字栏写成 "British" 的那一行（原文）

raw/composers_manually_checked.csv 第 1232 行（表头是第 1 行），tab 分隔：

```
British	British	1793	1876
```

