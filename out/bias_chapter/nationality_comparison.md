# 论文用的国籍对比表

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-18 下午的决定：论文里 GiantMIDI 这一侧只用两样，**GiantMIDI 候选表（2026 年复现）**（raw/full_music_pieces.tsv）和 **GiantMIDI 作者人工核对的作曲家表**（raw/composers_manually_checked.csv）。作者候选表（2022）和 YouTube 匹配表不作为论文数字的来源。复现表每人最多 200 行，不是作者的方法。原因最可能是翻页请求被 IMSLP 的人机验证页挡住：最后一次翻页留下的 _tmp.html 是直接证据，其余翻页是推断（out/bias_chapter/data_provenance.md 第 6.1 节）。所以复现表按作曲家数用，按行数的数字只作参考。

- 脚本：bias_nationality_comparison.py，SHA-256 前 8 位 **7682bf09**；运行时间 2026-11-18 19:26。只读现有输出，没有连数据库。
- 国籍是 MB 的 nationality_approx（阶段 3 的规则），只用 usable_for_corpus = yes 的配对。作曲家按来源的 key 计数，和现有报告一致。
- raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的 resources/composers_manually_checked.csv 逐字节相同（SHA-256 前 8 位 4841903e）[已核对]。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| IMSLP、MAESTRO 的作曲家数和行数，和 composer_master_report.md 第 3 节逐行相同 | 相同 |
| 复现表的分母和 usable | 27,386 个 key，usable 7,878 个（预期 27,386、7,878） |
| 人工核对表这一列，和那份报告第 3 节"曲目清单 作曲家"一列 | 逐行完全相同，分母 2,783 |
| 人工核对表和 MB 的比较，和那份报告第 5 节 | 一致 1,299、不一致 129，相同 |

### 0.1 加分类时新加的自检

| 检查 | 结果 |
|---|---|
| 只算有国籍的分母 | IMSLP 2,700；MAESTRO 44；GiantMIDI 候选表（2026 年复现） 7,234；GiantMIDI 作者人工核对的作曲家表 1,525 |
| 分类表的名字、人工核对表的国籍、MB 的国家，和附录 A | 129 行，一一对应，逐行相同 |
| category 和 follows_principle 的计数 | 和预期相同（见第 6 节） |
| era_entity、modern_location、follows_principle | 只在"历史疆域"的 31 行有值 |
| 除了新加的部分、脚本指纹、运行时间和开头那行 200 行上限的措辞（用户 2026-11-18 同意改的），和加分类之前的报告（archive/nationality_review_docs_pre/nationality_comparison.md） | 逐行相同 |

## 1. 人工核对表怎么连到 MB

1. 名字到 key：沿用 out/bias_chapter/giantmidi_corpus.md 第 6.2 节的连接（bias_giantmidi_corpus.py 的 connect_manual），2,786 个名字连上 **2,785** 个（第 1 步 2,779，第 2 步 6）。
2. key 到 MB：用 out/stage1_composer/composer_map_giantmidi_authors2022.csv 的配对。作者候选表在这里只当名字到 MB 的桥，不用它的作品和国籍。
3. 非人名：按连上的 key 用阶段 1 的 is_excluded 去掉 **3** 个，所以分母是 2,786 - 3 = **2,783**：

| 人工核对表的名字 | 连上的 key | nationality |
|---|---|---|
| Malay Folk Songs | Folk Songs, Malay | unknown |
| French Folk Songs | Folk Songs, French | French |
| Czech Folk Songs | Folk Songs, Czech | Czech |

4. 没连上的 1 行（名字栏写成 "British"）留在分母里，算"没配上 MB"。曲目清单这边对应的 key 可能是 Anderson, George [推测]，它本来也没配上 MB，所以两列完全相同。原文见附录 B。

## 2. 主表：按作曲家数

分母（作曲家 key，排除非人名）：IMSLP **10,485**；MAESTRO **44**；GiantMIDI 候选表（2026 年复现） **27,386**；GiantMIDI 作者人工核对的作曲家表 **2,783**。百分比都以各自的分母计算。排序按人工核对表的人数，其次按复现表的人数。"没配上 MB"包括 MB 里没有这个人、候选不唯一、alias 未核实。

| nationality_approx | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| France | 441（4.21%） | 6（13.64%） | 1,190（4.35%） | 270（9.70%） |
| Germany | 423（4.03%） | 8（18.18%） | 1,156（4.22%） | 253（9.09%） |
| United States | 416（3.97%） | 2（4.55%） | 894（3.26%） | 176（6.32%） |
| United Kingdom | 222（2.12%） | 3（6.82%） | 679（2.48%） | 125（4.49%） |
| Italy | 129（1.23%） | 3（6.82%） | 942（3.44%） | 119（4.28%） |
| Russia | 114（1.09%） | 8（18.18%） | 173（0.63%） | 76（2.73%） |
| Austria | 145（1.38%） | 6（13.64%） | 308（1.12%） | 68（2.44%） |
| Poland | 70（0.67%） | 1（2.27%） | 101（0.37%） | 48（1.72%） |
| Spain | 61（0.58%） | 2（4.55%） | 204（0.74%） | 41（1.47%） |
| Belgium | 49（0.47%） | 0（0.00%） | 150（0.55%） | 39（1.40%） |
| Czechia | 65（0.62%） | 1（2.27%） | 135（0.49%） | 33（1.19%） |
| Norway | 43（0.41%） | 1（2.27%） | 54（0.20%） | 23（0.83%） |
| Hungary | 36（0.34%） | 1（2.27%） | 67（0.24%） | 22（0.79%） |
| Sweden | 46（0.44%） | 0（0.00%） | 96（0.35%） | 21（0.75%） |
| Denmark | 54（0.52%） | 0（0.00%） | 122（0.45%） | 18（0.65%） |
| Netherlands | 39（0.37%） | 0（0.00%） | 103（0.38%） | 15（0.54%） |
| Brazil | 37（0.35%） | 0（0.00%） | 57（0.21%） | 15（0.54%） |
| Finland | 24（0.23%） | 0（0.00%） | 34（0.12%） | 15（0.54%） |
| Soviet Union | 23（0.22%） | 0（0.00%） | 31（0.11%） | 13（0.47%） |
| Switzerland | 30（0.29%） | 0（0.00%） | 63（0.23%） | 12（0.43%） |
| England | 11（0.10%） | 1（2.27%） | 103（0.38%） | 10（0.36%） |
| Flanders | 1（0.01%） | 0（0.00%） | 115（0.42%） | 9（0.32%） |
| Argentina | 24（0.23%） | 0（0.00%） | 42（0.15%） | 9（0.32%） |
| Mexico | 19（0.18%） | 0（0.00%） | 36（0.13%） | 9（0.32%） |
| Australia | 12（0.11%） | 0（0.00%） | 21（0.08%） | 8（0.29%） |
| Ukraine | 10（0.10%） | 0（0.00%） | 23（0.08%） | 7（0.25%） |
| Romania | 14（0.13%） | 1（2.27%） | 20（0.07%） | 7（0.25%） |
| Portugal | 13（0.12%） | 0（0.00%） | 41（0.15%） | 6（0.22%） |
| Ireland | 7（0.07%） | 0（0.00%） | 28（0.10%） | 6（0.22%） |
| Japan | 9（0.09%） | 0（0.00%） | 25（0.09%） | 6（0.22%） |
| Cuba | 13（0.12%） | 0（0.00%） | 14（0.05%） | 6（0.22%） |
| Croatia | 4（0.04%） | 0（0.00%） | 12（0.04%） | 4（0.14%） |
| Chile | 4（0.04%） | 0（0.00%） | 4（0.01%） | 4（0.14%） |
| Armenia | 4（0.04%） | 0（0.00%） | 3（0.01%） | 4（0.14%） |
| Canada | 14（0.13%） | 0（0.00%） | 36（0.13%） | 3（0.11%） |
| Latvia | 5（0.05%） | 0（0.00%） | 8（0.03%） | 3（0.11%） |
| Iceland | 3（0.03%） | 0（0.00%） | 4（0.01%） | 2（0.07%） |
| Iran | 2（0.02%） | 0（0.00%） | 3（0.01%） | 2（0.07%） |
| Uruguay | 2（0.02%） | 0（0.00%） | 2（0.01%） | 2（0.07%） |
| Azerbaijan | 4（0.04%） | 0（0.00%） | 10（0.04%） | 1（0.04%） |
| Czechoslovakia | 6（0.06%） | 0（0.00%） | 8（0.03%） | 1（0.04%） |
| Greece | 5（0.05%） | 0（0.00%） | 7（0.03%） | 1（0.04%） |
| Lithuania | 5（0.05%） | 0（0.00%） | 7（0.03%） | 1（0.04%） |
| China | 2（0.02%） | 0（0.00%） | 6（0.02%） | 1（0.04%） |
| Venezuela | 3（0.03%） | 0（0.00%） | 6（0.02%） | 1（0.04%） |
| Serbia | 1（0.01%） | 0（0.00%） | 5（0.02%） | 1（0.04%） |
| Bulgaria | 4（0.04%） | 0（0.00%） | 4（0.01%） | 1（0.04%） |
| Israel | 3（0.03%） | 0（0.00%） | 4（0.01%） | 1（0.04%） |
| Colombia | 1（0.01%） | 0（0.00%） | 3（0.01%） | 1（0.04%） |
| Québec | 2（0.02%） | 0（0.00%） | 2（0.01%） | 1（0.04%） |
| East Germany | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Liechtenstein | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| País Vasco | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Puerto Rico | 1（0.01%） | 0（0.00%） | 1（0.00%） | 1（0.04%） |
| Scotland | 3（0.03%） | 0（0.00%） | 10（0.04%） | 0（0.00%） |
| Türkiye | 2（0.02%） | 0（0.00%） | 10（0.04%） | 0（0.00%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 5（0.02%） | 0（0.00%） |
| Wales | 2（0.02%） | 0（0.00%） | 5（0.02%） | 0（0.00%） |
| Estonia | 3（0.03%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Guatemala | 3（0.03%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Peru | 1（0.01%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Philippines | 3（0.03%） | 0（0.00%） | 4（0.01%） | 0（0.00%） |
| Albania | 1（0.01%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Georgia | 0（0.00%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Kingdom of the Netherlands | 1（0.01%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.01%） | 0（0.00%） |
| Ecuador | 1（0.01%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Greenland | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Haiti | 2（0.02%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Luxembourg | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| South Africa | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 1（0.00%） | 0（0.00%） |
| 配上了但没有国籍 | 206（1.96%） | 0（0.00%） | 644（2.35%） | 59（2.12%） |
| 没配上 MB | 7,579（72.28%） | 0（0.00%） | 19,508（71.23%） | 1,199（43.08%） |
| 合计（分母） | 10,485 | 44 | 27,386 | 2,783 |

**读这张表要注意：** 百分比的分母包括没配上 MB 的作曲家，而各来源没配上的比例差别很大（IMSLP 72.28%、MAESTRO 0.00%、GiantMIDI 候选表（2026 年复现） 71.23%、GiantMIDI 作者人工核对的作曲家表 43.08%）。所以不同来源之间同一个国家的百分比，差别有一部分来自配上 MB 的比例不同，不全是选曲偏差。
**这张表和 2.1 的表要一起看：** 主表的分母包括没配上 MB 的作曲家，2.1 只算配上 MB 且有国籍的作曲家。2.1 的百分比不受各来源没配上比例的直接影响，但它只代表配上 MB 的作曲家：没配上的作曲家国籍可能不同，不能当作各来源全部作曲家的分布。

### 2.1 只算有国籍的作曲家

分母是各来源配上 MB 且 nationality_approx 有值的作曲家数：IMSLP **2,700**；MAESTRO **44**；GiantMIDI 候选表（2026 年复现） **7,234**；GiantMIDI 作者人工核对的作曲家表 **1,525**。百分比都以各自的分母计算，排序和主表相同。

| nationality_approx | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| France | 441（16.33%） | 6（13.64%） | 1,190（16.45%） | 270（17.70%） |
| Germany | 423（15.67%） | 8（18.18%） | 1,156（15.98%） | 253（16.59%） |
| United States | 416（15.41%） | 2（4.55%） | 894（12.36%） | 176（11.54%） |
| United Kingdom | 222（8.22%） | 3（6.82%） | 679（9.39%） | 125（8.20%） |
| Italy | 129（4.78%） | 3（6.82%） | 942（13.02%） | 119（7.80%） |
| Russia | 114（4.22%） | 8（18.18%） | 173（2.39%） | 76（4.98%） |
| Austria | 145（5.37%） | 6（13.64%） | 308（4.26%） | 68（4.46%） |
| Poland | 70（2.59%） | 1（2.27%） | 101（1.40%） | 48（3.15%） |
| Spain | 61（2.26%） | 2（4.55%） | 204（2.82%） | 41（2.69%） |
| Belgium | 49（1.81%） | 0（0.00%） | 150（2.07%） | 39（2.56%） |
| Czechia | 65（2.41%） | 1（2.27%） | 135（1.87%） | 33（2.16%） |
| Norway | 43（1.59%） | 1（2.27%） | 54（0.75%） | 23（1.51%） |
| Hungary | 36（1.33%） | 1（2.27%） | 67（0.93%） | 22（1.44%） |
| Sweden | 46（1.70%） | 0（0.00%） | 96（1.33%） | 21（1.38%） |
| Denmark | 54（2.00%） | 0（0.00%） | 122（1.69%） | 18（1.18%） |
| Netherlands | 39（1.44%） | 0（0.00%） | 103（1.42%） | 15（0.98%） |
| Brazil | 37（1.37%） | 0（0.00%） | 57（0.79%） | 15（0.98%） |
| Finland | 24（0.89%） | 0（0.00%） | 34（0.47%） | 15（0.98%） |
| Soviet Union | 23（0.85%） | 0（0.00%） | 31（0.43%） | 13（0.85%） |
| Switzerland | 30（1.11%） | 0（0.00%） | 63（0.87%） | 12（0.79%） |
| England | 11（0.41%） | 1（2.27%） | 103（1.42%） | 10（0.66%） |
| Flanders | 1（0.04%） | 0（0.00%） | 115（1.59%） | 9（0.59%） |
| Argentina | 24（0.89%） | 0（0.00%） | 42（0.58%） | 9（0.59%） |
| Mexico | 19（0.70%） | 0（0.00%） | 36（0.50%） | 9（0.59%） |
| Australia | 12（0.44%） | 0（0.00%） | 21（0.29%） | 8（0.52%） |
| Ukraine | 10（0.37%） | 0（0.00%） | 23（0.32%） | 7（0.46%） |
| Romania | 14（0.52%） | 1（2.27%） | 20（0.28%） | 7（0.46%） |
| Portugal | 13（0.48%） | 0（0.00%） | 41（0.57%） | 6（0.39%） |
| Ireland | 7（0.26%） | 0（0.00%） | 28（0.39%） | 6（0.39%） |
| Japan | 9（0.33%） | 0（0.00%） | 25（0.35%） | 6（0.39%） |
| Cuba | 13（0.48%） | 0（0.00%） | 14（0.19%） | 6（0.39%） |
| Croatia | 4（0.15%） | 0（0.00%） | 12（0.17%） | 4（0.26%） |
| Chile | 4（0.15%） | 0（0.00%） | 4（0.06%） | 4（0.26%） |
| Armenia | 4（0.15%） | 0（0.00%） | 3（0.04%） | 4（0.26%） |
| Canada | 14（0.52%） | 0（0.00%） | 36（0.50%） | 3（0.20%） |
| Latvia | 5（0.19%） | 0（0.00%） | 8（0.11%） | 3（0.20%） |
| Iceland | 3（0.11%） | 0（0.00%） | 4（0.06%） | 2（0.13%） |
| Iran | 2（0.07%） | 0（0.00%） | 3（0.04%） | 2（0.13%） |
| Uruguay | 2（0.07%） | 0（0.00%） | 2（0.03%） | 2（0.13%） |
| Azerbaijan | 4（0.15%） | 0（0.00%） | 10（0.14%） | 1（0.07%） |
| Czechoslovakia | 6（0.22%） | 0（0.00%） | 8（0.11%） | 1（0.07%） |
| Greece | 5（0.19%） | 0（0.00%） | 7（0.10%） | 1（0.07%） |
| Lithuania | 5（0.19%） | 0（0.00%） | 7（0.10%） | 1（0.07%） |
| China | 2（0.07%） | 0（0.00%） | 6（0.08%） | 1（0.07%） |
| Venezuela | 3（0.11%） | 0（0.00%） | 6（0.08%） | 1（0.07%） |
| Serbia | 1（0.04%） | 0（0.00%） | 5（0.07%） | 1（0.07%） |
| Bulgaria | 4（0.15%） | 0（0.00%） | 4（0.06%） | 1（0.07%） |
| Israel | 3（0.11%） | 0（0.00%） | 4（0.06%） | 1（0.07%） |
| Colombia | 1（0.04%） | 0（0.00%） | 3（0.04%） | 1（0.07%） |
| Québec | 2（0.07%） | 0（0.00%） | 2（0.03%） | 1（0.07%） |
| East Germany | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.07%） |
| Liechtenstein | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.07%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 1（0.01%） | 1（0.07%） |
| País Vasco | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.07%） |
| Puerto Rico | 1（0.04%） | 0（0.00%） | 1（0.01%） | 1（0.07%） |
| Scotland | 3（0.11%） | 0（0.00%） | 10（0.14%） | 0（0.00%） |
| Türkiye | 2（0.07%） | 0（0.00%） | 10（0.14%） | 0（0.00%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 5（0.07%） | 0（0.00%） |
| Wales | 2（0.07%） | 0（0.00%） | 5（0.07%） | 0（0.00%） |
| Estonia | 3（0.11%） | 0（0.00%） | 4（0.06%） | 0（0.00%） |
| Guatemala | 3（0.11%） | 0（0.00%） | 4（0.06%） | 0（0.00%） |
| Peru | 1（0.04%） | 0（0.00%） | 4（0.06%） | 0（0.00%） |
| Philippines | 3（0.11%） | 0（0.00%） | 4（0.06%） | 0（0.00%） |
| Albania | 1（0.04%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Georgia | 0（0.00%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Kingdom of the Netherlands | 1（0.04%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.03%） | 0（0.00%） |
| Ecuador | 1（0.04%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Greenland | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Haiti | 2（0.07%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Luxembourg | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| South Africa | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 1（0.01%） | 0（0.00%） |
| 合计（分母） | 2,700 | 44 | 7,234 | 1,525 |

## 3. 副表：按行数（只作参考）

**复现表有 88 位作曲家被截在 200 行（其中 2 个是非人名的 key：Folk Songs, Azerbaijani、Folk Songs, Brazilian，不计入下表），所以复现表的行数是下限，不代表作曲家的曲目多寡。**（这 88 位恰好 200 行，其中 87 位的 IMSLP 缓存页上有下一页的链接，见 data_provenance.md 第 6.1 节。）人工核对表没有行数，不列。分母（行，排除非人名）：IMSLP 53,825；MAESTRO 1,276；GiantMIDI 候选表（2026 年复现） 212,614。

| nationality_approx | IMSLP 行 | MAESTRO 行 | 复现表行（下限） |
|---|---|---|---|
| Germany | 4,504（8.37%） | 412（32.29%） | 22,994（10.81%） |
| France | 4,425（8.22%） | 54（4.23%） | 19,762（9.29%） |
| Italy | 836（1.55%） | 33（2.59%） | 15,387（7.24%） |
| United States | 2,608（4.85%） | 2（0.16%） | 12,854（6.05%） |
| United Kingdom | 1,529（2.84%） | 7（0.55%） | 10,242（4.82%） |
| Austria | 1,915（3.56%） | 281（22.02%） | 7,219（3.40%） |
| Russia | 1,295（2.41%） | 128（10.03%） | 3,751（1.76%） |
| Czechia | 635（1.18%） | 4（0.31%） | 3,011（1.42%） |
| Spain | 322（0.60%） | 9（0.71%） | 2,879（1.35%） |
| Denmark | 474（0.88%） | 0（0.00%） | 2,485（1.17%） |
| Belgium | 464（0.86%） | 0（0.00%） | 2,289（1.08%） |
| Poland | 1,074（2.00%） | 201（15.75%） | 2,222（1.05%） |
| Flanders | 1（0.00%） | 0（0.00%） | 1,937（0.91%） |
| Hungary | 824（1.53%） | 135（10.58%） | 1,555（0.73%） |
| Brazil | 752（1.40%） | 0（0.00%） | 1,462（0.69%） |
| Switzerland | 427（0.79%） | 0（0.00%） | 1,384（0.65%） |
| England | 132（0.25%） | 6（0.47%） | 1,352（0.64%） |
| Sweden | 236（0.44%） | 0（0.00%） | 1,206（0.57%） |
| Norway | 346（0.64%） | 3（0.24%） | 973（0.46%） |
| Netherlands | 195（0.36%） | 0（0.00%） | 876（0.41%） |
| Finland | 245（0.46%） | 0（0.00%） | 728（0.34%） |
| Ireland | 185（0.34%） | 0（0.00%） | 530（0.25%） |
| Romania | 125（0.23%） | 1（0.08%） | 474（0.22%） |
| Argentina | 160（0.30%） | 0（0.00%） | 408（0.19%） |
| Soviet Union | 168（0.31%） | 0（0.00%） | 341（0.16%） |
| Australia | 113（0.21%） | 0（0.00%） | 340（0.16%） |
| Canada | 41（0.08%） | 0（0.00%） | 328（0.15%） |
| Portugal | 81（0.15%） | 0（0.00%） | 323（0.15%） |
| Ukraine | 123（0.23%） | 0（0.00%） | 271（0.13%） |
| Mexico | 101（0.19%） | 0（0.00%） | 240（0.11%） |
| Liechtenstein | 31（0.06%） | 0（0.00%） | 200（0.09%） |
| Iceland | 10（0.02%） | 0（0.00%） | 135（0.06%） |
| East Germany | 5（0.01%） | 0（0.00%） | 132（0.06%） |
| Cuba | 74（0.14%） | 0（0.00%） | 122（0.06%） |
| Japan | 32（0.06%） | 0（0.00%） | 121（0.06%） |
| Türkiye | 47（0.09%） | 0（0.00%） | 111（0.05%） |
| Czechoslovakia | 30（0.06%） | 0（0.00%） | 110（0.05%） |
| Croatia | 15（0.03%） | 0（0.00%） | 108（0.05%） |
| Lithuania | 69（0.13%） | 0（0.00%） | 95（0.04%） |
| Armenia | 58（0.11%） | 0（0.00%） | 93（0.04%） |
| Paraguay | 0（0.00%） | 0（0.00%） | 82（0.04%） |
| Greece | 30（0.06%） | 0（0.00%） | 70（0.03%） |
| Latvia | 37（0.07%） | 0（0.00%） | 65（0.03%） |
| Azerbaijan | 10（0.02%） | 0（0.00%） | 63（0.03%） |
| Québec | 24（0.04%） | 0（0.00%） | 57（0.03%） |
| Philippines | 8（0.01%） | 0（0.00%） | 55（0.03%） |
| China | 4（0.01%） | 0（0.00%） | 47（0.02%） |
| Iran | 10（0.02%） | 0（0.00%） | 43（0.02%） |
| Peru | 3（0.01%） | 0（0.00%） | 43（0.02%） |
| Scotland | 9（0.02%） | 0（0.00%） | 34（0.02%） |
| Chile | 23（0.04%） | 0（0.00%） | 30（0.01%） |
| Wales | 3（0.01%） | 0（0.00%） | 29（0.01%） |
| Venezuela | 24（0.04%） | 0（0.00%） | 28（0.01%） |
| Israel | 6（0.01%） | 0（0.00%） | 26（0.01%） |
| Bulgaria | 12（0.02%） | 0（0.00%） | 25（0.01%） |
| Uruguay | 10（0.02%） | 0（0.00%） | 25（0.01%） |
| New Zealand | 0（0.00%） | 0（0.00%） | 18（0.01%） |
| Luxembourg | 0（0.00%） | 0（0.00%） | 14（0.01%） |
| Colombia | 10（0.02%） | 0（0.00%） | 13（0.01%） |
| Estonia | 7（0.01%） | 0（0.00%） | 12（0.01%） |
| Serbia | 1（0.00%） | 0（0.00%） | 12（0.01%） |
| Albania | 1（0.00%） | 0（0.00%） | 9（0.00%） |
| Guatemala | 3（0.01%） | 0（0.00%） | 9（0.00%） |
| Kingdom of the Netherlands | 2（0.00%） | 0（0.00%） | 5（0.00%） |
| Georgia | 0（0.00%） | 0（0.00%） | 4（0.00%） |
| Wallonie | 0（0.00%） | 0（0.00%） | 4（0.00%） |
| Ecuador | 1（0.00%） | 0（0.00%） | 3（0.00%） |
| Haiti | 3（0.01%） | 0（0.00%） | 3（0.00%） |
| Puerto Rico | 3（0.01%） | 0（0.00%） | 3（0.00%） |
| Slovakia | 0（0.00%） | 0（0.00%） | 3（0.00%） |
| India | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Kazakhstan | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Northern Ireland | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Slovenia | 0（0.00%） | 0（0.00%） | 2（0.00%） |
| Galicia | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| Greenland | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| Moldova | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| País Vasco | 1（0.00%） | 0（0.00%） | 1（0.00%） |
| South Africa | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| South Korea | 0（0.00%） | 0（0.00%） | 1（0.00%） |
| 配上了但没有国籍 | 1,017（1.89%） | 0（0.00%） | 3,776（1.78%） |
| 没配上 MB | 27,856（51.75%） | 0（0.00%） | 86,940（40.89%） |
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

只算 usable 的配对，因为同一个人在不同年份的 key 拼写可能不同。**没配上 MB 的作曲家无法比较**：IMSLP 7,579 个 key；GiantMIDI 候选表（2026 年复现） 19,508 个 key；GiantMIDI 作者人工核对的作曲家表 1,199 个 key。

| 来源 | usable 的 MB 作曲家 | 其中在人工核对表里 | 占比 |
|---|---|---|---|
| IMSLP | 2,903 | 1,210 | 41.68% |
| MAESTRO | 44 | 42 | 95.45% |
| GiantMIDI 候选表（2026 年复现） | 7,872 | 1,574 | 19.99% |

人工核对表 usable 的 MB 作曲家 1,584 位：在复现表里 1,574 位（99.37%），不在复现表里 **10** 位，全部列在 5.2。

### 5.1 主表里的复现表，按在不在人工核对表里拆开

分母是复现表 usable 的 key（7,878 个）：在人工核对表里 **1,575** 个，不在 **6,303** 个。复现表没配上 MB 的 19,508 个 key 判断不了在不在，单列一行，不计入这两列的分母。

| nationality_approx | 复现表：在人工核对表里 | 复现表：不在人工核对表里 |
|---|---|---|
| France | 269（17.08%） | 921（14.61%） |
| Germany | 253（16.06%） | 903（14.33%） |
| United States | 176（11.17%） | 718（11.39%） |
| United Kingdom | 123（7.81%） | 556（8.82%） |
| Italy | 118（7.49%） | 824（13.07%） |
| Russia | 76（4.83%） | 97（1.54%） |
| Austria | 67（4.25%） | 241（3.82%） |
| Poland | 48（3.05%） | 53（0.84%） |
| Spain | 42（2.67%） | 162（2.57%） |
| Belgium | 39（2.48%） | 111（1.76%） |
| Czechia | 33（2.10%） | 102（1.62%） |
| Norway | 23（1.46%） | 31（0.49%） |
| Hungary | 22（1.40%） | 45（0.71%） |
| Sweden | 21（1.33%） | 75（1.19%） |
| Denmark | 18（1.14%） | 104（1.65%） |
| Netherlands | 15（0.95%） | 88（1.40%） |
| Brazil | 15（0.95%） | 42（0.67%） |
| Finland | 15（0.95%） | 19（0.30%） |
| Soviet Union | 13（0.83%） | 18（0.29%） |
| Switzerland | 12（0.76%） | 51（0.81%） |
| Flanders | 9（0.57%） | 106（1.68%） |
| England | 9（0.57%） | 94（1.49%） |
| Argentina | 9（0.57%） | 33（0.52%） |
| Mexico | 9（0.57%） | 27（0.43%） |
| Australia | 8（0.51%） | 13（0.21%） |
| Ukraine | 7（0.44%） | 16（0.25%） |
| Romania | 7（0.44%） | 13（0.21%） |
| Portugal | 6（0.38%） | 35（0.56%） |
| Ireland | 6（0.38%） | 22（0.35%） |
| Japan | 6（0.38%） | 19（0.30%） |
| Cuba | 6（0.38%） | 8（0.13%） |
| Croatia | 4（0.25%） | 8（0.13%） |
| Chile | 4（0.25%） | 0（0.00%） |
| Canada | 3（0.19%） | 33（0.52%） |
| Latvia | 3（0.19%） | 5（0.08%） |
| Armenia | 3（0.19%） | 0（0.00%） |
| Iran | 2（0.13%） | 1（0.02%） |
| Uruguay | 2（0.13%） | 0（0.00%） |
| Azerbaijan | 1（0.06%） | 9（0.14%） |
| Czechoslovakia | 1（0.06%） | 7（0.11%） |
| Greece | 1（0.06%） | 6（0.10%） |
| Lithuania | 1（0.06%） | 6（0.10%） |
| China | 1（0.06%） | 5（0.08%） |
| Venezuela | 1（0.06%） | 5（0.08%） |
| Serbia | 1（0.06%） | 4（0.06%） |
| Bulgaria | 1（0.06%） | 3（0.05%） |
| Iceland | 1（0.06%） | 3（0.05%） |
| Israel | 1（0.06%） | 3（0.05%） |
| Colombia | 1（0.06%） | 2（0.03%） |
| Québec | 1（0.06%） | 1（0.02%） |
| East Germany | 1（0.06%） | 0（0.00%） |
| Liechtenstein | 1（0.06%） | 0（0.00%） |
| Paraguay | 1（0.06%） | 0（0.00%） |
| País Vasco | 1（0.06%） | 0（0.00%） |
| Puerto Rico | 1（0.06%） | 0（0.00%） |
| Scotland | 0（0.00%） | 10（0.16%） |
| Türkiye | 0（0.00%） | 10（0.16%） |
| New Zealand | 0（0.00%） | 5（0.08%） |
| Wales | 0（0.00%） | 5（0.08%） |
| Estonia | 0（0.00%） | 4（0.06%） |
| Guatemala | 0（0.00%） | 4（0.06%） |
| Peru | 0（0.00%） | 4（0.06%） |
| Philippines | 0（0.00%） | 4（0.06%） |
| Albania | 0（0.00%） | 2（0.03%） |
| Georgia | 0（0.00%） | 2（0.03%） |
| Kingdom of the Netherlands | 0（0.00%） | 2（0.03%） |
| Slovakia | 0（0.00%） | 2（0.03%） |
| Slovenia | 0（0.00%） | 2（0.03%） |
| Ecuador | 0（0.00%） | 1（0.02%） |
| Galicia | 0（0.00%） | 1（0.02%） |
| Greenland | 0（0.00%） | 1（0.02%） |
| Haiti | 0（0.00%） | 1（0.02%） |
| India | 0（0.00%） | 1（0.02%） |
| Kazakhstan | 0（0.00%） | 1（0.02%） |
| Luxembourg | 0（0.00%） | 1（0.02%） |
| Moldova | 0（0.00%） | 1（0.02%） |
| Northern Ireland | 0（0.00%） | 1（0.02%） |
| South Africa | 0（0.00%） | 1（0.02%） |
| South Korea | 0（0.00%） | 1（0.02%） |
| Wallonie | 0（0.00%） | 1（0.02%） |
| 配上了但没有国籍 | 57（3.62%） | 587（9.31%） |
| 合计（分母） | 1,575 | 6,303 |
| （另）没配上 MB，无法判断 | 19,508 |  |

### 5.2 人工核对表 usable 的作曲家里，不在复现表里的 10 位（全部）

| 作者当年的 key | 人工核对表的名字 | MB 名字 | MB 生卒年 | 复现表里的情况 |
|---|---|---|---|---|
| Allen, Euphemia | Euphemia Allen | Euphemia Allen | 1861-1949 | 复现表里没有这个 key |
| Bremner, Robert | Robert Bremner | Robert Bremner | 1713-1789 | 复现表里没有这个 key |
| Dowland, Robert | Robert Dowland | Robert Dowland | 1591-1641 | 复现表里没有这个 key |
| Hillemacher, Lucien Joseph Edouard | Lucien Joseph Edouard Hillemacher | Lucien Hillemacher | 1860-1909 | 复现表里没有这个 key |
| Mascheroni, Edoardo | Edoardo Mascheroni | Edoardo Mascheroni | 1859-1941 | 复现表里没有这个 key |
| Pickering, Jane | Jane Pickering | Jane Pickering | - | 复现表里没有这个 key |
| Schulhof, Otto | Otto Schulhof | Otto Schulhof | 1889-1958 | 复现表里没有这个 key |
| Spergher, Ignaz | Ignaz Spergher | Ignazio Spergher | 1734-1808 | 复现表里没有这个 key |
| Sveinbjörnsson, Sveinbjörn | Sveinbjörn Sveinbjörnsson | Sveinbjörn Sveinbjörnsson | 1847-1927 | 复现表里没有这个 key |
| Vardapet, Komitas | Komitas Vardapet | Soghomon Soghomonian | 1869-1935 | 复现表里没有这个 key |

## 6. 人工核对表和 MB 不一致的分类（附录 A 的 129 位）

**分类的来历：** validation/manual_checked_vs_mb_review.csv（SHA-256 前 8 位 c0074352）。聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。

**判断的原则（用户 2026-11-18 重申）：** 国籍以作曲家主要创作时期所属的国家或政治文化实体为准，不按后来的国界改写（包括后来被吞并、占领的情况）；可以加注今天的位置。nationality_approx 是这条原则的近似，基本照 MB 的 area 记：area 是国家或保留的 9 个 Subdivision 的原样照抄，是城市或其他行政区的上溯到今天所属的国家（78 位），area 是 Europe 的留空（5 位）。MB 有时按今天的国界记，例如 Wilhelm Posse 记 Poland、August Heinrich von Weyrauch 记 Latvia、Sergei Bortkiewicz 记 Ukraine（见 out/bias_chapter/nationality_comparison.md 附录 A）；上溯这一步同样按今天的国家归，例如 Paolo Aretino（1508-1584）的 area 是 Venezia，nationality_approx 记 Italy。

### 6.1 按 category 计数

| category | 人数 | 占 129 位的比例 |
|---|---|---|
| 错误 | 18 | 13.95% |
| 其中 confidence 高 | 9 | 6.98% |
| 其中 confidence 中 | 9 | 6.98% |
| 移民或出生地 | 67 | 51.94% |
| 历史疆域 | 31 | 24.03% |
| 可能不是同一个人 | 4 | 3.10% |
| 存疑 | 9 | 6.98% |
| 合计 | 129 | 100.00% |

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

| follows_principle | 人数 | 占 31 位的比例 |
|---|---|---|
| MB | 11 | 35.48% |
| 人工核对表 | 6 | 19.35% |
| 两边都行 | 10 | 32.26% |
| 两边都不对 | 4 | 12.90% |
| 合计 | 31 | 100.00% |

## 附录 A. 人工核对表和 MB 不一致的完整名单（129 位）

和 composer_master_report.md 第 5 节同一个口径（严格对照表）。按 MB 的国家排序，供逐个判断是错误还是移民；不一致不等于人工核对表错了。
最后三列 category、confidence、follows_principle 来自分类表，来历见第 6 节。

| MB 的 nationality_approx | 人工核对表的名字 | 人工核对表的国籍 | 人工核对表的生卒年 | MB 名字 | MB 生卒年 | category | confidence | follows_principle |
|---|---|---|---|---|---|---|---|---|
| Argentina | Alberto Williams | Irish | 1862-1952 | Alberto Williams | 1862-1952 | 错误 | 中 |  |
| Austria | Franz Bendel | Czech | 1833-1874 | Franz Bendel | 1833-1874 | 历史疆域 | 中 | 两边都不对 |
| Austria | Rodolphe Berger | American | 1864-1916 | Rodolphe Berger | 1864-1916 | 存疑 | 低 |  |
| Austria | Arnold von Bruck | Belgian | 1500-1554 | Arnold von Bruck | 1490-1554 | 移民或出生地 | 中 |  |
| Austria | Henri Herz | French | 1803-1888 | Henri Herz | 1803-1888 | 移民或出生地 | 高 |  |
| Austria | Erich Wolfgang Korngold | American | 1897-1957 | Erich Wolfgang Korngold | 1897-1957 | 移民或出生地 | 高 |  |
| Austria | Richard Sahla | German | 1855-1931 | Richard Sahla | 1855-1931 | 移民或出生地 | 中 |  |
| Belgium | Charles Alard | French | 1815-1888 | Charles Alard | 1837- | 可能不是同一个人 | 中 |  |
| Belgium | François Joseph Dizi | French | 1780-1840 | François-Joseph Dizi | 1780-1847 | 移民或出生地 | 中 |  |
| Belgium | Alphonse Hasselmans | French | 1845-1912 | Alphonse Hasselmans | 1845-1912 | 移民或出生地 | 高 |  |
| Belgium | Martín Lazare | French | 1829-1897 | Martin Lazare | 1829-1897 | 移民或出生地 | 低 |  |
| Belgium | François Le Cocq | French | 1685-1729 | François Le Coq | 1680-1753 | 存疑 | 低 |  |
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
| France | Louis XIII King of France | British | 1601-1643 | Louis XIII | 1601-1643 | 错误 | 高 |  |
| France | Eugène Lacroix | British | 1858-1950 | Eugène Lacroix | 1858-1950 | 错误 | 中 |  |
| France | Charles-Ferdinand Lenepveu | British | 1840-1910 | Charles Lenepveu | 1840-1910 | 错误 | 高 |  |
| France | André Messager | British | 1853-1929 | André Messager | 1853-1929 | 错误 | 高 |  |
| France | Ignaz Pleyel | Austrian | 1757-1831 | Ignace Joseph Pleyel | 1757-1831 | 移民或出生地 | 高 |  |
| France | Francis Poulenc | British | 1899-1963 | Francis Poulenc | 1899-1963 | 错误 | 高 |  |
| France | Louis Sauter | American | 1955-unknown | Louis Sauter | 1955- | 存疑 | 低 |  |
| France | Théophile Stern | Russian | 1803-1886 | Théophile Stern | 1803-1886 | 存疑 | 低 |  |
| France | Émile Wesly | Dutch | 1887-1926 | Émile Wesly | 1887-1939 | 存疑 | 低 |  |
| Germany | Eugen d' Albert | British | 1864-1932 | Eugen d’Albert | 1864-1932 | 移民或出生地 | 高 |  |
| Germany | Julius Benedict | British | 1804-1885 | Sir Julius Benedict | 1804-1885 | 移民或出生地 | 高 |  |
| Germany | Johannes Brahms | British | 1833-1897 | Johannes Brahms | 1833-1897 | 错误 | 高 |  |
| Germany | Dietrich Buxtehude | Danish | 1630-1707 | Dieterich Buxtehude | 1637-1707 | 移民或出生地 | 高 |  |
| Germany | Julius Eichberg | American | 1824-1893 | Julius Eichberg | 1824-1893 | 移民或出生地 | 高 |  |
| Germany | Walter Gieseking | French | 1895-1956 | Walter Gieseking | 1895-1956 | 移民或出生地 | 高 |  |
| Germany | Eugen Haile | American | 1873-1933 | Eugen Haile | 1873-1933 | 移民或出生地 | 中 |  |
| Germany | Johann Adolph Hasse | Italian | 1699-1783 | Johann Adolf Hasse | 1699-1783 | 移民或出生地 | 高 |  |
| Germany | Victor Hollaender | Polish | 1866-1940 | Victor Hollaender | 1866-1940 | 历史疆域 | 高 | MB |
| Germany | Vinzenz Lachner | American | 1811-1893 | Vincenz Lachner | 1811-1893 | 错误 | 中 |  |
| Germany | Paul Pabst | Russian | 1854-1897 | Paul Pabst | 1854-1897 | 移民或出生地 | 高 |  |
| Germany | Ferdinand Praeger | British | 1815-1891 | Ferdinand Praeger | 1815-1891 | 移民或出生地 | 高 |  |
| Germany | Constantin von Sternberg | Russian | 1852-1924 | Constantin von Sternberg | 1852-1924 | 移民或出生地 | 中 |  |
| Germany | Sylvius Leopold Weiss | Austrian | 1687-1750 | Sylvius Leopold Weiss | 1687-1750 | 历史疆域 | 中 | MB |
| Germany | Charles Zeuner | American | 1795-1857 | Charles Zeuner | 1795-1857 | 移民或出生地 | 高 |  |
| Hungary | Árpád Doppler | Austrian | 1857-1927 | Árpád Doppler | 1857-1927 | 历史疆域 | 低 | 两边都不对 |
| Hungary | Béla Kéler | German | 1820-1882 | Kéler Béla | 1820-1882 | 移民或出生地 | 中 |  |
| Hungary | Johann Kaspar Mertz | Austrian | 1806-1856 | Johann Kaspar Mertz | 1806-1856 | 历史疆域 | 中 | 人工核对表 |
| Hungary | Ede Poldini | Belgian | 1879-1932 | Ede Poldini | 1869-1957 | 错误 | 中 |  |
| Iran | Ata Ghavidel | Italian | 1320-1360 | Ata Ghavidel | 1988- | 错误 | 高 |  |
| Ireland | Victor Herbert | American | 1859-1924 | Victor Herbert | 1859-1924 | 移民或出生地 | 高 |  |
| Israel | Joel Engel | Russian | 1868-1927 | Joel Engel | 1868-1927 | 移民或出生地 | 高 |  |
| Italy | Tommaso Giordani | Irish | 1730-1806 | Tommaso Giordani | 1730-1806 | 移民或出生地 | 高 |  |
| Latvia | Jāzeps Vītols | German | 1863-1948 | Joseph Wihtol | 1863-1948 | 错误 | 中 |  |
| Latvia | August Heinrich von Weyrauch | German | 1788-1865 | August Heinrich von Weyrauch | 1788-1865 | 历史疆域 | 低 | 人工核对表 |
| Liechtenstein | Josef Gabriel Rheinberger | German | 1839-1901 | Josef Gabriel Rheinberger | 1839-1901 | 移民或出生地 | 高 |  |
| Netherlands | Jan Brandts Buys | Austrian | 1868-1933 | Jan Brandts Buys | 1868-1933 | 移民或出生地 | 中 |  |
| Netherlands | Gerard Bunk | German | 1888-1958 | Gerard Bunk | 1888-1958 | 移民或出生地 | 中 |  |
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
| United Kingdom | Ernest Bucalossi | Italian | 1859-1933 | Ernest Bucalossi | 1859-1933 | 错误 | 中 |  |
| United Kingdom | Charles Hallé | German | 1819-1895 | Sir Charles Hallé | 1819-1895 | 移民或出生地 | 高 |  |
| United Kingdom | Mark Hambourg | Russian | 1879-1960 | Mark Hambourg | 1879-1960 | 移民或出生地 | 高 |  |
| United Kingdom | Arthur Hervey | French | 1825-1892 | Arthur Hervey | 1855-1922 | 可能不是同一个人 | 中 |  |
| United Kingdom | James Hewitt | American | 1770-1827 | James Hewitt | 1770-1827 | 移民或出生地 | 高 |  |
| United Kingdom | Charles Ingle | French | 1862-1940 | Charles Ingle | 1862-1940 | 存疑 | 低 |  |
| United Kingdom | Emanuel Moór | Hungarian | 1863-1931 | Emánuel Moór | 1863-1931 | 移民或出生地 | 低 |  |
| United Kingdom | Charles Hubert Hastings Parry | Spanish | 1848-1918 | Hubert Parry | 1848-1918 | 错误 | 高 |  |
| United Kingdom | Gerald Tyrwhitt | Indian | 1767-1848 | Gerald Tyrwhitt‐Wilson, Lord Berners | 1883-1950 | 可能不是同一个人 | 中 |  |
| United Kingdom | Amy Woodforde-Finden | Chilean | 1860-1919 | Amy Woodforde-Finden | 1860-1919 | 移民或出生地 | 高 |  |
| United States | Alfredo Barili | Italian | 1854-1935 | Alfredo Barili | 1854-1935 | 移民或出生地 | 高 |  |
| United States | Irving Berlin | Russian | 1888-1989 | Irving Berlin | 1888-1989 | 移民或出生地 | 高 |  |
| United States | Robert Nathaniel Dett | Canadian | 1882-1943 | R. Nathaniel Dett | 1882-1943 | 移民或出生地 | 高 |  |
| United States | Lyonel Feininger | German | 1871-1956 | Lyonel Feininger | 1871-1956 | 移民或出生地 | 高 |  |
| United States | Horacio Fernández | Mexican | unknown-unknown | Horacio Fernández | - | 存疑 | 低 |  |
| United States | Isadore Freed | Belarusian | 1900-1960 | Isadore Freed | 1900-1960 | 移民或出生地 | 高 |  |
| United States | Rudolf Friml | Czech | 1879-1972 | Rudolf Friml | 1879-1972 | 移民或出生地 | 高 |  |
| United States | Percy Grainger | Australian | 1882-1961 | Percy Grainger | 1882-1961 | 移民或出生地 | 高 |  |
| United States | Helen Hopekirk | British | 1856-1945 | Helen Hopekirk | 1856-1945 | 移民或出生地 | 高 |  |
| United States | Nils Larsen | Norwegian | 1888-1937 | Nils Larsen | 1907-1973 | 可能不是同一个人 | 中 |  |
| United States | Mischa Levitzki | Russian | 1898-1941 | Mischa Levitzki | 1898-1941 | 移民或出生地 | 高 |  |
| United States | George Washbourne Morgan | British | 1823-1892 | George Washbourne Morgan | 1822-1892 | 移民或出生地 | 高 |  |
| United States | William Conrad Polla | German | 1876-1939 | William Conrad Polla | 1876-1939 | 存疑 | 低 |  |
| United States | Moriz Rosenthal | Polish | 1862-1946 | Moriz Rosenthal | 1862-1946 | 移民或出生地 | 高 |  |
| United States | Gustav Saenger | Spanish | 1865-1935 | Gustav Saenger | 1865-1935 | 错误 | 中 |  |
| United States | Lazare Saminsky | Russian | 1882-1959 | Lazare Saminsky | 1882-1959 | 移民或出生地 | 高 |  |
| United States | Joseph Schillinger | Ukrainian | 1895-1943 | Joseph Schillinger | 1895-1943 | 移民或出生地 | 高 |  |
| United States | Alba Rosa Viëtor | Italian | 1889-1979 | Alba Rosa Viëtor | 1889-1979 | 移民或出生地 | 低 |  |
| United States | Pietro Yon | Italian | 1886-1943 | Pietro Yon | 1886-1943 | 移民或出生地 | 高 |  |

## 附录 B. 名字栏写成 "British" 的那一行（原文）

raw/composers_manually_checked.csv 第 1232 行（表头是第 1 行），tab 分隔：

```
British	British	1793	1876
```

