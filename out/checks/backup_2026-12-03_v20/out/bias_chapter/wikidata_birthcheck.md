# Wikidata 出生年核对：MB 配对准不准

**服务于用途 A（语料库偏差分析）。只读核对：没有改冻结数据（CLAUDE.md 第 0 节），没有改复核修正表，没有联网（只读存盘的 out/bias_chapter/wikidata_probe/main.json）。**

- 脚本：bias_wikidata_birthcheck.py，SHA-256 前 8 位 **4d9613bd**；运行时间 2026-11-21 18:39。
- key 和 Wikidata 条目的对应和 wikidata_probe.md 第 2 节完全相同（P839 网址解码、下划线换空格、去掉 Category: 后逐字比较）。
- Wikidata 出生年是 P569 的年份（只用有具体日期的值，"unknown value" 不算）。一个 key 有几个出生年（几个条目或几个日期）时，取和 MB 最接近的那个。
- MB 出生年：usable 的 key 用冻结的新总表的 mb_birth_year（和 era_comparison.md 相同）；复核修正表 reject 的 key 用被 reject 的那位 MB 作曲家（复核修正表的 mb_gid）的出生年，取自 r3 对照表套用复核修正表之前的那一行，并和数据库核对过。
- usable：导入 bias_nationality_comparison_r3.py 的 frame_from（没有改它），口径和 nationality_comparison_r3.md 相同。
- 分档按两个出生年之差的绝对值：相同（0）；差 1 到 2 年；差 3 到 10 年；差 10 年以上（大于 10）。
- MB comment 用数据库只读查询（只 SELECT，用完关闭）。

## 0. 指纹（A 和 F）

| 文件 | 应是 | 开始（A） | 结束（F） |
|---|---|---|---|
| validation/stage1_r3_review.csv | 76042586 | 76042586 | 76042586 |
| out/stage1_composer/composer_map_imslp_r3.csv | 9156533d | 9156533d | 9156533d |
| out/stage1_composer/composer_map_giantmidi_r3.csv | f7c38c42 | f7c38c42 | f7c38c42 |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 2506ccd9 | 2506ccd9 | 2506ccd9 |
| out/stage3_composer_r3/composer_master.csv | 0940acdb | 0940acdb | 0940acdb |
| out/stage3_composer_r3/composer_master_report.md | 26a01ec6 | 26a01ec6 | 26a01ec6 |
| out/stage3_composer_r3/composer_not_in_master.csv | e360dd50 | e360dd50 | e360dd50 |
| out/bias_chapter/nationality_comparison_r3.md | c36297d3 | c36297d3 | c36297d3 |
| out/bias_chapter/era_comparison.md | 90ad12e9 | 90ad12e9 | 90ad12e9 |
| validation/manual_checked_vs_mb_review_r3.csv | 72a9d82d | 72a9d82d | 72a9d82d |
| stage1_r3_review.py | 811412f6 | 811412f6 | 811412f6 |
| stage3_composer_master_r3.py | 69b025e0 | 69b025e0 | 69b025e0 |
| bias_nationality_comparison_r3.py | 9e02b4d9 | 9e02b4d9 | 9e02b4d9 |
| bias_era_comparison.py | db95b5b6 | db95b5b6 | db95b5b6 |
| bias_wikidata_probe.py | ac8d2847 | ac8d2847 | （不检查） |
| out/bias_chapter/wikidata_probe.md | 6e1d9e7f | 6e1d9e7f | （不检查） |
| out/bias_chapter/wikidata_probe_sample.md | b7984e31 | b7984e31 | （不检查） |
| out/bias_chapter/wikidata_probe/main.json | e8f72d8c | e8f72d8c | （不检查） |
| out/bias_chapter/wikidata_probe/sample_labels.json | 944655f2 | 944655f2 | （不检查） |

## 1. 核对一：usable 的 MB 配对（C）

| 来源 | usable | 能比较的 | 相同 | 差 1 到 2 年 | 差 3 到 10 年 | 差 10 年以上 | Wikidata 有出生年、MB 没有 | 没对上 Wikidata 或 Wikidata 没有出生年 |
|---|---|---|---|---|---|---|---|---|
| IMSLP | 3,069 | 2,433 | 2,365（97.21%） | 41（1.69%） | 20（0.82%） | 7（0.29%） | 46 | 590 |
| GiantMIDI 候选表（2026 年复现） | 8,119 | 5,980 | 5,704（95.38%） | 122（2.04%） | 122（2.04%） | 32（0.54%） | 285 | 1,854 |

"能比较的" = usable、MB 那位有出生年、key 对上 Wikidata 条目且有出生年。三列加起来等于 usable。IMSLP能比较的 key 里有几个 Wikidata 出生年的 39 个；GiantMIDI 候选表（2026 年复现）能比较的 key 里有几个 Wikidata 出生年的 172 个。

**读这张表要注意：** method 是 imslp_url 的配对，MB 和 Wikidata 都是用 IMSLP 作曲家页作键连上的，两边一致不等于独立的旁证（MB 的 IMSLP 链接和 Wikidata 的 P839 可能出自同一来源）。例子见第 3.2 节：Höller, Georg 这一页，Wikidata 也把 P839 挂在 1907 年生的 Karl Höller 条目上，和 MB 的错一样。按名字配上的 method（sort_name、name、alias、r2_rule1、r2_rule2）的比较更有参考价值。

### 1.1 IMSLP：按 method

| method | 能比较的 | 相同 | 差 1 到 2 年 | 差 3 到 10 年 | 差 10 年以上 |
|---|---|---|---|---|---|
| imslp_url | 2,161 | 2,107（97.50%） | 35（1.62%） | 16（0.74%） | 3（0.14%） |
| sort_name | 155 | 147（94.84%） | 4（2.58%） | 2（1.29%） | 2（1.29%） |
| r2_rule1 | 83 | 78（93.98%） | 1（1.20%） | 2（2.41%） | 2（2.41%） |
| r2_rule2 | 15 | 14（93.33%） | 1（6.67%） | 0（0.00%） | 0（0.00%） |
| name | 6 | 6（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| alias | 6 | 6（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| imslp_url_ambiguous | 6 | 6（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| r3_review_accept | 1 | 1（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |

### 1.2 GiantMIDI 候选表（2026 年复现）：按 method

| method | 能比较的 | 相同 | 差 1 到 2 年 | 差 3 到 10 年 | 差 10 年以上 |
|---|---|---|---|---|---|
| imslp_url | 5,309 | 5,075（95.59%） | 108（2.03%） | 106（2.00%） | 20（0.38%） |
| sort_name | 455 | 425（93.41%） | 10（2.20%） | 11（2.42%） | 9（1.98%） |
| r2_rule1 | 130 | 122（93.85%） | 1（0.77%） | 5（3.85%） | 2（1.54%） |
| r2_rule2 | 25 | 24（96.00%） | 1（4.00%） | 0（0.00%） | 0（0.00%） |
| name | 21 | 20（95.24%） | 0（0.00%） | 0（0.00%） | 1（4.76%） |
| imslp_url_ambiguous | 18 | 18（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |
| alias | 18 | 16（88.89%） | 2（11.11%） | 0（0.00%） | 0（0.00%） |
| sort_name_year_conflict | 4 | 4（100.00%） | 0（0.00%） | 0（0.00%） | 0（0.00%） |

## 2. 核对二：复核修正表 reject 的配对（D）

| 来源 | reject 的 key | 能比较的 | 相同 | 差 1 到 2 年 | 差 3 到 10 年 | 差 10 年以上 | 没对上 Wikidata 或 Wikidata 没有出生年 | 被 reject 的 MB 作曲家没有出生年 |
|---|---|---|---|---|---|---|---|---|
| IMSLP | 35 | 7 | 0 | 0 | 0 | 7 | 28 | 0 |
| GiantMIDI 候选表（2026 年复现） | 73 | 12 | 1 | 0 | 0 | 11 | 60 | 1 |

这里比较的是 Wikidata 出生年和**被 reject 掉的**那位 MB 作曲家的出生年：差距大，说明 reject 有 Wikidata 的旁证；差距小，说明 Wikidata 那位和被 reject 的 MB 那位出生年接近，值得再看（第 3.2 节）。IMSLP能比较的里有几个 Wikidata 出生年的 0 个；GiantMIDI 候选表（2026 年复现）能比较的里有几个 Wikidata 出生年的 0 个。

## 3.1 核对一里差 10 年以上的 key（39 个，全部）

| # | 来源 | key | method | MB 名字 | MB 生卒年 | MB comment | Wikidata 条目 ID | Wikidata 出生年 | 差距 | 行数 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IMSLP | Gilis, Antoine | imslp_url | Antoine Gilis | 1702-1781 |  | Q4775474 | 1847 | 145 | 8 |
| 2 | IMSLP | Carter, Thomas | sort_name | Thomas Carter | 1769-1800 | Irish composer | Q18528949 | 1740 | 29 | 1 |
| 3 | IMSLP | Wesly, Émile | sort_name | Émile Wesly | 1887-1939 |  | Q286603 | 1858 | 29 | 2 |
| 4 | IMSLP | Coenen, Louis | r2_rule1 | Louis Coenen | 1856-1905 | Dutch 19th century pianist & composer | Q27902506 | 1834 | 22 | 1 |
| 5 | IMSLP | Michiels, Gustave | imslp_url | Gustave Michiels | 1861-1911 |  | Q18414262 | 1845 | 16 | 8 |
| 6 | IMSLP | Sepúlveda, María Luisa | r2_rule1 | María Luisa Sepúlveda | 1898-1958 |  | Q935718 | 1883 | 15 | 1 |
| 7 | IMSLP | Bądarzewska-Baranowska, Tekla | imslp_url | Tekla Bądarzewska | 1834-1861 | Polish classical composer | Q260371 | 1823 | 11 | 15 |
| 8 | 复现表 | Gilis, Antoine | imslp_url | Antoine Gilis | 1702-1781 |  | Q4775474 | 1847 | 145 | 16 |
| 9 | 复现表 | King, Oliver | sort_name | Oliver King | 1748-1818 | 1748-1818 | Q61634773 | 1855 | 107 | 10 |
| 10 | 复现表 | Hollande, Jean de | imslp_url | Jean de Hollande | 1510-1568 | South Netherlandish composer, fl. 1538-1553 | Q63530945 | 1600 | 90 | 1 |
| 11 | 复现表 | Delgado, Francisco | sort_name | Francisco Delgado | 1792-1853 |  | Q98744156 | 1719 | 73 | 4 |
| 12 | 复现表 | Emmerich, Robert | sort_name | Robert Emmerich | 1904-1988 | writer "Our Love" | Q11945786 | 1836 | 68 | 2 |
| 13 | 复现表 | Barbarino, Bartolomeo | imslp_url | Bartolomeo Barbarino | 1568-1617 | Italian baroque composer & singer, c. 1568-1617 | Q4865504 | 1501 | 67 | 1 |
| 14 | 复现表 | Kromer, Karl | sort_name | Karl Kromer | 1865-1939 |  | Q1732034 | 1924 | 59 | 2 |
| 15 | 复现表 | Marshall, William | sort_name | William Marshall | 1748-1833 | Scottish composer | Q18531461 | 1806 | 58 | 1 |
| 16 | 复现表 | Japart, Jean | imslp_url | Jean Japart | 1450-1507 | Franco-Flemish Renaissance composer, fl. 1474-1481 | Q919569 | 1401 | 49 | 24 |
| 17 | 复现表 | Torre, Francisco de la | imslp_url | Francisco de la Torre | 1460-1504 |  | Q3081978 | 1500 | 40 | 2 |
| 18 | 复现表 | Boni, Pietro Giuseppe Gaetano | imslp_url | Pietro Giuseppe Gaetano Boni | 1686-1741 |  | Q15407614 | 1650 | 36 | 2 |
| 19 | 复现表 | Losy, Jan Antonín | sort_name | Jan Antonín Losy | 1686-1750 |  | Q692830 | 1650 | 36 | 11 |
| 20 | 复现表 | Cooke, Robert | sort_name | Robert Cooke | 1768-1814 | organist | Q4888428 | 1734 | 34 | 4 |
| 21 | 复现表 | Ronchini, Ferdinando | imslp_url | Ferdinando Ronchini | 1895-1938 |  | Q98106221 | 1865 | 30 | 6 |
| 22 | 复现表 | Carter, Thomas | sort_name | Thomas Carter | 1769-1800 | Irish composer | Q18528949 | 1740 | 29 | 6 |
| 23 | 复现表 | Wesly, Émile | sort_name | Émile Wesly | 1887-1939 |  | Q286603 | 1858 | 29 | 6 |
| 24 | 复现表 | Busby, Thomas | r2_rule1 | Thomas Busby | 1775-1831 |  | Q7788082 | 1754 | 21 | 3 |
| 25 | 复现表 | Lantins, Arnold de | imslp_url | Arnold de Lantins | 1380-1432 | Franco-Flemish composer, fl. 1420s-1432 | Q1988679 | 1400 | 20 | 28 |
| 26 | 复现表 | Vide, Jacobus | imslp_url | Jacobus Vide | 1385-1441 | Franco-Flemish composer, fl. 1405-1433 | Q1345642 | 1405 | 20 | 8 |
| 27 | 复现表 | Wilkinson, Robert | imslp_url | Robert Wylkynson | 1450-1515 | Eton Choirbook composer | Q7351286 | 1470 | 20 | 2 |
| 28 | 复现表 | Fontana, Giovanni Battista | imslp_url | Giovanni Battista Fontana | 1571-1630 | composer | Q767958 | 1589 | 18 | 6 |
| 29 | 复现表 | Reingot, Gilles | imslp_url | Gilles Reingot | 1483-1530 | Franco-Flemish composer, fl. 1501-1530 | Q3764366 | 1501 | 18 | 1 |
| 30 | 复现表 | Cordier, Baude | imslp_url | Baude Cordier | 1380-1440 | French medieval / ars subtilior composer | Q780780 | 1364 | 16 | 10 |
| 31 | 复现表 | Michiels, Gustave | imslp_url | Gustave Michiels | 1861-1911 |  | Q18414262 | 1845 | 16 | 24 |
| 32 | 复现表 | Chaumont, Lambert | imslp_url | Lambert Chaumont | 1645-1712 | Belgian baroque composer & organist | Q1801362 | 1630 | 15 | 1 |
| 33 | 复现表 | Sepúlveda, María Luisa | r2_rule1 | María Luisa Sepúlveda | 1898-1958 |  | Q935718 | 1883 | 15 | 1 |
| 34 | 复现表 | Bai, Tommaso | imslp_url | Tommaso Baj | 1636-1714 | 17th century composer | Q3992708 | 1650 | 14 | 3 |
| 35 | 复现表 | Zach, Jan | imslp_url | Jan Zach | 1699-1773 | Czech composer, violinist and organist | Q1682381 | 1713 | 14 | 13 |
| 36 | 复现表 | Utendal, Alexander | imslp_url | Alexander Utendal | 1543-1581 | Flemish composer of the Renaissance | Q2129173 | 1530 | 13 | 4 |
| 37 | 复现表 | Ingegneri, Marc Antonio | imslp_url | Marc'Antonio Ingegneri | 1547-1592 | Italian renaissance composer, c. 1535-1592 | Q1995396 | 1535 | 12 | 38 |
| 38 | 复现表 | Bądarzewska-Baranowska, Tekla | imslp_url | Tekla Bądarzewska | 1834-1861 | Polish classical composer | Q260371 | 1823 | 11 | 15 |
| 39 | 复现表 | Mustafa Çavuş, Tanburi | name | Tanburi Mustafa Çavuş | 1689-1757 |  | Q109590631 | 1700 | 11 | 1 |

## 3.2 核对二里差 10 年以内的 key（1 个，全部）

| # | 来源 | key | method | MB 名字 | MB 生卒年 | MB comment | Wikidata 条目 ID | Wikidata 出生年 | 差距 | 行数 | 复核修正表的 reason |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 复现表 | Höller, Georg | imslp_url | Karl Höller | 1907-1987 |  | Q315122 | 1907 | 0 | 1 | IMSLP 是 1838-1901 年的 Georg Höller（Karl Höller 的祖父），MB 把这一页的 IMSLP 链接挂在 Karl Höller 名下（已查证；Höller, Karl 保留） |

