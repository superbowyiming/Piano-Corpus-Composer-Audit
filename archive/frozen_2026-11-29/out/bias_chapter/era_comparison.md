# 作曲家的年代对比表

**服务于用途 A（语料库偏差分析）。** 用户 2026-11-20 决定复核修正表再加 36 行 reject，同一天又加 70 行 reject（IMSLP 19、复现表 51、人工核对表 0，来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅）；2026-11-21 再加 10 行 reject（IMSLP 3、复现表 7、人工核对表 0，来自 Wikidata 出生年核对后聊天里的 Claude 上 IMSLP 逐个查证的结果）。重跑后的这一版是论文用的最终版本，重新冻结。四个来源、对照表和分母都和论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md 相同：IMSLP 和 GiantMIDI 候选表（2026 年复现）用 r3 对照表套用复核修正表；MAESTRO 用现有对照表；GiantMIDI 作者人工核对的作曲家表用它自己直接对齐 MB 的结果；单位是作曲家 key，排除非人名。复现表每人最多 200 行，不是作者的方法，所以复现表按作曲家数用，按行数的数字只作参考。

- 脚本：bias_era_comparison.py，SHA-256 前 8 位 **cefff475**；运行时间 2026-11-29 22:36。
- MB 出生年取自新总表 out/stage3_composer_r3/composer_master.csv（SHA-256 前 8 位 62bf6292）；人工核对表里不在新总表的 17 位，照国籍对比 r3 的做法用 stage3_composer_master_r3.py 的 build_mb_part 从 MB 取（只做 SELECT 查询）。对照表里记的 MB 出生年和这里取的逐个相同。
- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 076255a0。
- 分组按出生年 50 年一组：1600 年以前、1600-1649、1650-1699、1700-1749、1750-1799、1800-1849、1850-1899、1900-1949、1950-1999、2000 年及以后。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 配上 MB 的作曲家 key，和国籍对比 r3 相同 | IMSLP 3,066；MAESTRO 43；复现表 8,112；人工核对表 1,625 |
| 分母（作曲家 key，排除非人名），和国籍对比 r3 相同 | IMSLP 10,485；MAESTRO 43；复现表 27,386；人工核对表 2,783 |
| 每张表每一列加起来等于分母 | 通过 |
| 对照表里的 MB 出生年和总表（或库里）相同 | 相同 |
| IMSLP 用 first_year 重算的最早作品年份，和对照表的 src_year_first_min | 逐个相同 |
| 复现表原表里同一个 key 的出生年、卒年只有一个值 | 是 |
| 第 7 节每组的作曲家数，和阶段 1b 报告逐组相同 | 相同 |
| 2026-11-20 按新数字改了的自检 | 配上 MB 的 key 3,101、44、8,192、1,626 → 3,088、44、8,170、1,625；新总表指纹 8b82291d → 2a690e30 |
| 最后一轮（2026-11-20）按新数字改了的自检 | 配上 MB 的 key 3,088、44、8,170、1,625 → 3,069、44、8,119、1,625；新总表指纹 2a690e30 → 0940acdb |
| 2026-11-21 按新数字改了的自检 | 配上 MB 的 key 3,069、44、8,119、1,625 → 3,066、44、8,112、1,625；新总表指纹 0940acdb → acaf0568 |
| 2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt) | MAESTRO matched keys and denominator 44 -> 43; master fingerprint acaf0568 -> 62bf6292 |

## 1. 主表：按 MB 出生年

分母（作曲家 key，排除非人名）：IMSLP **10,485**；MAESTRO **43**；GiantMIDI 候选表（2026 年复现） **27,386**；GiantMIDI 作者人工核对的作曲家表 **2,783**。和国籍主表同口径：分母包括没配上 MB 的作曲家，百分比都以各自的分母计算。

| MB 出生年 | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| 1600 年以前 | 4（0.04%） | 1（2.33%） | 661（2.41%） | 72（2.59%） |
| 1600-1649 | 2（0.02%） | 0（0.00%） | 239（0.87%） | 17（0.61%） |
| 1650-1699 | 11（0.10%） | 6（13.95%） | 379（1.38%） | 38（1.37%） |
| 1700-1749 | 99（0.94%） | 2（4.65%） | 520（1.90%） | 54（1.94%） |
| 1750-1799 | 263（2.51%） | 5（11.63%） | 677（2.47%） | 136（4.89%） |
| 1800-1849 | 772（7.36%） | 16（37.21%） | 1,515（5.53%） | 424（15.24%） |
| 1850-1899 | 1,467（13.99%） | 12（27.91%） | 2,869（10.48%） | 759（27.27%） |
| 1900-1949 | 180（1.72%） | 1（2.33%） | 367（1.34%） | 45（1.62%） |
| 1950-1999 | 98（0.93%） | 0（0.00%） | 101（0.37%） | 43（1.55%） |
| 2000 年及以后 | 4（0.04%） | 0（0.00%） | 2（0.01%） | 1（0.04%） |
| 配上了但 MB 没有出生年 | 166（1.58%） | 0（0.00%） | 782（2.86%） | 36（1.29%） |
| 没配上 MB | 7,419（70.76%） | 0（0.00%） | 19,274（70.38%） | 1,158（41.61%） |
| 合计（分母） | 10,485 | 43 | 27,386 | 2,783 |

**读这张表要注意：** 和国籍主表一样，各来源没配上 MB 的比例差别很大（IMSLP 70.76%、MAESTRO 0.00%、GiantMIDI 候选表（2026 年复现） 70.38%、GiantMIDI 作者人工核对的作曲家表 41.61%），所以不同来源之间同一组的百分比，差别有一部分来自配上 MB 的比例不同。没配上 MB 的作曲家年代可能不同（例如当代作曲家在 MB 里更少），要和第 2 节一起看。

## 2. 只算有 MB 出生年的作曲家

分母是各来源配上 MB 且 MB 有出生年的作曲家数：IMSLP **2,900**；MAESTRO **43**；GiantMIDI 候选表（2026 年复现） **7,330**；GiantMIDI 作者人工核对的作曲家表 **1,589**。和国籍第 2.1 节同口径。

| MB 出生年 | IMSLP | MAESTRO | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|---|---|
| 1600 年以前 | 4（0.14%） | 1（2.33%） | 661（9.02%） | 72（4.53%） |
| 1600-1649 | 2（0.07%） | 0（0.00%） | 239（3.26%） | 17（1.07%） |
| 1650-1699 | 11（0.38%） | 6（13.95%） | 379（5.17%） | 38（2.39%） |
| 1700-1749 | 99（3.41%） | 2（4.65%） | 520（7.09%） | 54（3.40%） |
| 1750-1799 | 263（9.07%） | 5（11.63%） | 677（9.24%） | 136（8.56%） |
| 1800-1849 | 772（26.62%） | 16（37.21%） | 1,515（20.67%） | 424（26.68%） |
| 1850-1899 | 1,467（50.59%） | 12（27.91%） | 2,869（39.14%） | 759（47.77%） |
| 1900-1949 | 180（6.21%） | 1（2.33%） | 367（5.01%） | 45（2.83%） |
| 1950-1999 | 98（3.38%） | 0（0.00%） | 101（1.38%） | 43（2.71%） |
| 2000 年及以后 | 4（0.14%） | 0（0.00%） | 2（0.03%） | 1（0.06%） |
| 合计（分母） | 2,900 | 43 | 7,330 | 1,589 |

## 3. 来源自己的出生年（参考）

全部作曲家都算，包括没配上 MB 的；分母和第 1 节相同（排除非人名）。MAESTRO 没有出生年，不列；IMSLP 见第 4 节。

**怎么解析：** 复现表用 raw/full_music_pieces.tsv 的 birth 列（同一个 key 的所有行只有一个值，已检查）；人工核对表用 raw/composers_manually_checked.csv 的 birth 列。4 位数字照用；"unknown" 和空值算"来源没有出生年"；"A or B" 取前一个年份 A。其他写法算"解析不了"。出生年栏实际只有下表这几种写法；"1968-" 这种写法是人工核对表的卒年栏写了 "-"，只出现在卒年栏，不影响出生年。

| 来源 | 4 位数字 | "A or B"（取 A） | unknown 或空 | 解析不了 | 解析出的出生年范围 |
|---|---|---|---|---|---|
| GiantMIDI 候选表（2026 年复现） | 6,234 | 0 | 21,152（unknown） | 0 | 1050 到 2025 |
| GiantMIDI 作者人工核对的作曲家表 | 2,290 | 1（1493 or 1494） | 492（unknown） | 0 | 1160 到 2006 |

| 来源的出生年 | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 |
|---|---|---|
| 1600 年以前 | 497（1.81%） | 84（3.02%） |
| 1600-1649 | 207（0.76%） | 24（0.86%） |
| 1650-1699 | 321（1.17%） | 44（1.58%） |
| 1700-1749 | 444（1.62%） | 66（2.37%） |
| 1750-1799 | 610（2.23%） | 179（6.43%） |
| 1800-1849 | 1,327（4.85%） | 622（22.35%） |
| 1850-1899 | 2,407（8.79%） | 1,020（36.65%） |
| 1900-1949 | 352（1.29%） | 91（3.27%） |
| 1950-1999 | 38（0.14%） | 159（5.71%） |
| 2000 年及以后 | 31（0.11%） | 2（0.07%） |
| 来源没有出生年 | 21,152（77.24%） | 492（17.68%） |
| 解析不了 | 0（0.00%） | 0（0.00%） |
| 合计（分母） | 27,386 | 2,783 |

## 4. IMSLP：最早作品年份，不是出生年

IMSLP 没有作曲家的生卒年。这里用阶段 1 的 first_year（正则 (?<!\d)(1\d{3}|20[0-2]\d)(?!\d)，取 Year 栏里第一个合法年份）取每一行的年份，每位作曲家取最早的一个，按同样的组分。IMSLP 的 Year 混着创作年份和出版年份（CLAUDE.md 第 5 节 A），作品年份一般比出生年晚（作曲家成年后才写作、出版），所以**不能和第 1 到 3 节的出生年直接比**。分母是 IMSLP 全部作曲家 key（排除非人名）10,485 个，包括没配上 MB 的。

| 最早作品年份（不是出生年） | IMSLP 作曲家 |
|---|---|
| 1600 年以前 | 1（0.01%） |
| 1600-1649 | 1（0.01%） |
| 1650-1699 | 2（0.02%） |
| 1700-1749 | 12（0.11%） |
| 1750-1799 | 176（1.68%） |
| 1800-1849 | 568（5.42%） |
| 1850-1899 | 2,786（26.57%） |
| 1900-1949 | 2,369（22.59%） |
| 1950-1999 | 359（3.42%） |
| 2000 年及以后 | 865（8.25%） |
| 作品一个年份都解析不出 | 3,346（31.91%） |
| 合计（分母） | 10,485 |

## 5. 核对：来源出生年和 MB 出生年

范围：配上 MB、两边都有出生年的作曲家。"同一组"指两个出生年落在第 1 节的同一个 50 年组里。

| 来源 | 两边都有出生年的作曲家 | 落在同一组 | 出生年完全相同 | 相差超过 10 年 |
|---|---|---|---|---|
| GiantMIDI 候选表（2026 年复现） | 4,991 | 98.86%（4,934） | 90.54%（4,519） | 1.76%（88） |
| GiantMIDI 作者人工核对的作曲家表 | 1,559 | 98.78%（1,540） | 94.80%（1,478） | 1.73%（27） |

### 5.1 GiantMIDI 候选表（2026 年复现）：两边出生年相差最多的 30 位（全部列出）

| 来源的名字 | 来源出生年 | 来源卒年 | MB 生卒年 | 相差 | MB 名字 | gid | 规则（method） |
|---|---|---|---|---|---|---|---|
| Hildebrandt, Ulrich | 1098 | 1179 | 1870-1940 | 772 | Ulrich Hildebrandt | bc14118a-c963-4fac-82ba-d3418160f830 | imslp_url |
| Muset, Colin | 1911 | 1911 | 1210- | 701 | Colin Muset | bb9b6801-0503-4ad4-a1ac-4ebcb8bb6dcb | imslp_url |
| Halle, Adam de la | 1911 | 1911 | 1237-1288 | 674 | Adam de la Halle | 43a73eb8-0028-4aa8-a035-89cf466ccc16 | imslp_url |
| Raimann, Rudolf | 1207 | 2020 | 1861-1913 | 654 | Rudolf Raimann | 8ab9326e-3926-4719-a6e6-be6e58141a36 | imslp_url |
| Torre, Francisco de la | 2020 | 2025 | 1460-1504 | 560 | Francisco de la Torre | d3dd1b89-da5a-4128-a7d2-85290845cfa6 | imslp_url |
| Aston, Hugh | 2001 | 2001 | 1485-1558 | 516 | Hugh Aston | 42344b2e-61cc-4b66-bc29-d119b73bf8a8 | imslp_url |
| Tye, Christopher | 2014 | 2014 | 1505-1572 | 509 | Christopher Tye | a2cf1521-af9a-4ecb-820c-882698901025 | imslp_url |
| Wilder, Philip van | 1100 | 1500 | 1500-1554 | 400 | Philip van Wilder | 96710f53-8563-4345-a293-e8093bb86f00 | sort_name_year_conflict |
| Milhaud, Darius | 1500 | 1892 | 1892-1974 | 392 | Darius Milhaud | a7ef6698-3056-4e80-880d-0f9d106cc8e2 | imslp_url |
| Sola, Carlo Michele Alessio | 1400 | 2014 | 1786-1857 | 386 | Carlo Michele Alessio Sola | 70dc1beb-9597-4448-a547-2b2c564e1db2 | imslp_url |
| Antonii, Pietro degli | 2017 | 2017 | 1639-1720 | 378 | Pietro Degli Antoni | b6f44a4c-624b-44d1-9896-867cb47a812b | imslp_url |
| Neri, Massimiliano | 1977 | 2026 | 1623-1673 | 354 | Massimiliano Neri | 931ae260-4b88-4542-9d4a-d1b077073e1e | imslp_url |
| Bigaglia, Diogenio | 2020 | 2026 | 1676-1745 | 344 | Diogenio Bigaglia | 42bbfc06-5d8d-4b28-b3b7-1a28ba569acf | imslp_url |
| Simon, Simon | 2021 | 2021 | 1734-1811 | 287 | Simon Simon | 123fa69f-260c-42d1-b40b-c2ccdfca47a0 | imslp_url |
| Bridgetower, George Augustus Polgreen | 1513 | 1778 | 1778-1860 | 265 | George Bridgetower | 882a29d7-b781-4a6a-804f-f14cf3705704 | imslp_url |
| Graf, Johann | 1946 | 2015 | 1684-1750 | 262 | Johann Graf | 9076d765-a8e1-4b41-823a-2f26fdd63907 | imslp_url |
| Alford, Kenneth J. | 1684 | 1881 | 1881-1945 | 197 | Kenneth J. Alford | 234c7c19-bca1-4b5b-9db4-4e4772fa367f | imslp_url |
| Sandoni, Pietro Giuseppe | 1490 | 1560 | 1685-1748 | 195 | Pietro Giuseppe Sandoni | 5d13a376-9dd4-4d54-9f57-abad0bf75abb | sort_name_year_conflict |
| Carl, Carl | 2009 | 2010 | 1830-1898 | 179 | Carl Carl | d9277880-4a06-4d46-953c-5ea112e2ea62 | sort_name_year_conflict |
| Sulzer, Joseph | 2010 | 2026 | 1850-1926 | 160 | Joseph Sulzer | 695f1a7d-341c-47c3-8ab0-4b8b2ae8cfbb | imslp_url |
| Binder, Carl | 1960 | 2019 | 1816-1860 | 144 | Carl Binder | 572e3202-3b64-4c4f-85d0-717280614473 | imslp_url |
| Adair, Mildred | 2025 | 2026 | 1896-1943 | 129 | Mildred Adair Stair | aa7d0709-e8c1-4ccd-9de6-4f57c26eeb68 | imslp_url |
| Donovan, Walter | 2016 | 2016 | 1888-1964 | 128 | Walter Donovan | 6aa24ea7-3ad0-4dc6-ac24-54288ba0fd2b | sort_name_year_conflict |
| Andersson, Richard | 1972 | 2010 | 1851-1918 | 121 | Richard Andersson | 1b14dbdd-75e6-40ff-9ffb-cbd22023ca5e | imslp_url |
| Hess, Ludwig | 1760 | 1800 | 1877-1944 | 117 | Ludwig Hess | 159ab0d3-f2c9-4c35-8876-56fceb0b6821 | imslp_url |
| Bartolini, Orindio | 1474 | 1539 | 1580-1640 | 106 | Orindio Bartolini | b2dfc187-bf52-4f3f-a6d8-de15035c87b5 | imslp_url |
| Lazerges, Hippolyte | 1817 | 1887 | 1717-1887 | 100 | Hippolyte Lazerges | 68145e49-a2be-46c8-adb4-a3afcf53b72e | r2_rule1 |
| Servidio, Luis | 1807 | 1858 | 1895-1961 | 88 | Luis Servidio | 1f573f03-0867-47dc-8e30-10f1a0d923bd | sort_name_year_conflict |
| Ockeghem, Johannes | 1497 | 2016 | 1410-1497 | 87 | Johannes Ockeghem | 614358f7-a30d-40c0-b9fe-659c1612410d | imslp_url |
| Asola, Giammateo | 1609 | 2020 | 1524-1609 | 85 | Giovanni Matteo Asola | c78ef616-26ef-45ac-8d2b-fb4592d4fcc0 | imslp_url |

### 5.2 GiantMIDI 作者人工核对的作曲家表：两边出生年相差最多的 30 位（全部列出）

| 来源的名字 | 来源出生年 | 来源卒年 | MB 生卒年 | 相差 | MB 名字 | gid | 规则（method） |
|---|---|---|---|---|---|---|---|
| Isidor Philipp | 1160 | 1236 | 1863-1958 | 703 | Isidor Philipp | 61a5fdf1-b559-4d6b-a7cf-f937b1983e21 | imslp_url |
| Ata Ghavidel | 1320 | 1360 | 1988- | 668 | Ata Ghavidel | 3f9706be-30dd-40c5-bbc3-5658b74f9c34 | sort_name |
| Waddington Cooke | 1616 | 1672 | 1868-1940 | 252 | Waddington Cooke | 1db15dc1-d55c-470e-a605-feaf953ce3ba | imslp_url |
| Henry Sarly | 1659 | 1695 | 1884-1954 | 225 | Henry Sarly | 90521889-54f4-417f-a7e8-cebb3558741e | imslp_url |
| Carlotta Ferrari | 1837 | 1907 | 1975- | 138 | Carlotta Ferrari | 0dcdc4d6-2c80-4cef-8baf-e0bb79d709bc | imslp_url |
| Gerald Tyrwhitt | 1767 | 1848 | 1883-1950 | 116 | Gerald Tyrwhitt‐Wilson, Lord Berners | a310f4b5-2cfb-4caf-b682-3832829d0f3d | imslp_url |
| Jarosław Zieliński | 1960 | - | 1844-1922 | 116 | Jarosław Zieliński | 28b983ac-b089-459d-9f84-e390391ab9b8 | imslp_url |
| Jean-Baptiste Parant | 1632 | 1687 | 1730-1780 | 98 | Jean-Baptiste Parant | d847adaa-7b82-4455-928f-546f13b83ff8 | imslp_url |
| Raphaël Martenot | 1962 | - | 1875-1916 | 87 | Raphaël Martenot | 73f86eac-ee20-49c3-8265-4e2bc783b087 | imslp_url |
| Charles d' Albert | 1864 | 1932 | 1809-1886 | 55 | Charles d'Albert | 6267b388-d839-46e4-9fcd-198105be521c | name_year_conflict |
| József Bloch | 1917 | 2009 | 1862-1922 | 55 | József Bloch | 1fd17723-f1a8-4dd9-a204-4768146b714d | imslp_url |
| Charles Collin | 1874 | 1923 | 1827-1911 | 47 | Charles-René Collin | 79078365-353b-4ba2-b1a3-571108d8ab09 | imslp_url |
| Jan Antonin Losy | 1650 | 1721 | 1686-1750 | 36 | Jan Antonín Losy | 86af6fb4-d2fb-4b2a-9521-e11a3303874e | sort_name_year_conflict |
| Emil Horneman | 1840 | 1906 | 1809-1870 | 31 | Emil Horneman | 56ed33df-abd5-4ede-b687-c7990cfb0f03 | sort_name_year_conflict |
| Arthur Hervey | 1825 | 1892 | 1855-1922 | 30 | Arthur Hervey | 4df12c5a-5816-45b3-83b8-a0f63c31ef5c | imslp_url |
| Filippo Capocci | 1811 | 1898 | 1840-1911 | 29 | Filippo Capocci | 0f2e64cb-fc2a-4a9f-85d6-bab8c3ed9533 | imslp_url |
| Théodore Thurner | 1806 | 1845 | 1833-1907 | 27 | Théodore Thurner | 79ebb70c-369b-4b6c-870f-195e6ae9e002 | imslp_url |
| Johann Friedrich Schwencke | 1767 | 1822 | 1792-1852 | 25 | Johann Friedrich Schwencke | 3dd93e19-8491-461d-90df-97c88c9f725a | imslp_url |
| Franciscus Bossinensis | 1509 | unknown | 1485-1535 | 24 | Franciscus Bossinensis | b861f296-6855-47e6-9426-0bf6c1ced838 | imslp_url |
| Aleksander Michałowski | 1873 | 1938 | 1851-1938 | 22 | Aleksander Michałowski | 8af15dfb-2d72-4578-9165-464bc1479874 | imslp_url |
| Charles Alard | 1815 | 1888 | 1837- | 22 | Charles Alard | d6b38639-4f42-4610-a414-872e110b74ee | imslp_url |
| Homer Newton Bartlett | 1864 | 1956 | 1845-1920 | 19 | Homer Newton Bartlett | 1d82335c-6100-4547-92dd-6dfd049582d4 | imslp_url |
| George Aitken | 1882 | unknown | 1866-1942 | 16 | George Aitken | 0f44b7dd-4a66-4fc8-b7c6-f8b1101fe7c6 | imslp_url |
| Jacques Boyvin | 1640 | 1706 | 1655-1706 | 15 | Jacques Boyvin | 357ea87c-d40e-4c73-92fa-0b601cdc5266 | imslp_url |
| Louis Charles Ragué | 1759 | 1794 | 1744-1793 | 15 | Louis-Charles Ragué | dae4b7fe-56a5-40ae-9593-672acb7ef1b9 | imslp_url |
| Karl Jacobi | 1804 | 1851 | 1791-1852 | 13 | Carl Heinrich Jacobi | a94e32e2-9a0b-4acf-8349-7a4f58b3c073 | imslp_url |
| Robert G. Patterson | 1970 | - | 1957- | 13 | Robert G. Patterson | 685821d8-50aa-4ed6-a634-02261af6c7ab | imslp_url |
| Arnold von Bruck | 1500 | 1554 | 1490-1554 | 10 | Arnold von Bruck | 87767e10-92a1-4c61-aad8-27cbc406375d | imslp_url |
| Ede Poldini | 1879 | 1932 | 1869-1957 | 10 | Ede Poldini | 0bcc751d-98bc-4fce-a4c6-6c661ee9090a | imslp_url |
| Maurice Baron | 1889 | 1964 | 1899-1964 | 10 | Maurice Baron | 88764082-80d2-473d-babc-ffd75c6c9e47 | r2_rule1 |

相差很大的多半是一边的年份写错，或配错了人；这里只列，不判断，也不改配对。

## 6. 副表：按行数（只作参考）

IMSLP、MAESTRO、复现表按 MB 出生年分组，和国籍第 3 节同口径（行，排除非人名）。**复现表有 88 位作曲家被截在 200 行，所以复现表的行数是下限，不代表作曲家的曲目多寡。**人工核对表没有行数，不列。分母：IMSLP 53,825；MAESTRO 1,276；GiantMIDI 候选表（2026 年复现） 212,614。

| MB 出生年 | IMSLP 行 | MAESTRO 行 | 复现表行（下限） |
|---|---|---|---|
| 1600 年以前 | 5（0.01%） | 1（0.08%） | 11,119（5.23%） |
| 1600-1649 | 2（0.00%） | 0（0.00%） | 2,680（1.26%） |
| 1650-1699 | 29（0.05%） | 194（15.20%） | 8,269（3.89%） |
| 1700-1749 | 429（0.80%） | 41（3.21%） | 7,773（3.66%） |
| 1750-1799 | 2,812（5.22%） | 389（30.49%） | 12,439（5.85%） |
| 1800-1849 | 10,736（19.95%） | 485（38.01%） | 32,866（15.46%） |
| 1850-1899 | 10,790（20.05%） | 165（12.93%） | 41,394（19.47%） |
| 1900-1949 | 579（1.08%） | 1（0.08%） | 3,192（1.50%） |
| 1950-1999 | 794（1.48%） | 0（0.00%） | 3,279（1.54%） |
| 2000 年及以后 | 33（0.06%） | 0（0.00%） | 124（0.06%） |
| 配上了但 MB 没有出生年 | 668（1.24%） | 0（0.00%） | 4,073（1.92%） |
| 没配上 MB | 26,948（50.07%） | 0（0.00%） | 85,406（40.17%） |
| 合计（分母） | 53,825 | 1,276 | 212,614 |

## 7. 按作曲家在来源里的行数分层：配上 MB 的比例

**出处：** "IMSLP 只有 1 首作品的作曲家配上 18%，100 首以上的 68%" 这组数最早出自阶段 1b 的报告 archive/out_stage1b/composer_report.md（"n_rows 分层命中率"一节，脚本 archive/out_stage1b/stage1_composer_alignment_stage1b.py 的 report_section），CLAUDE.md 第 7 节"第二版报告（阶段 1b）的结果"引用的就是它：IMSLP 1 行 18.72%、100 行以上 67.57%。

**分组口径（和阶段 1b 相同）：** 按作曲家在来源里的行数 n_rows 分 4 组：1、2 到 9、10 到 99、100 以上；IMSLP 的一行是一首作品，复现表的一行是候选表里的一行（每人最多 200 行）。分母是排除非人名之后的全部 key（阶段 1b 的 eligible）。**"配上"的口径不同：** 阶段 1b 是 method 不是 unmatched（包括后来降级的 alias、平手的 ambiguous、年份冲突）；这里用现在论文的口径 usable_for_corpus = yes（r3 对照表套用复核修正表）。

### 7.1 IMSLP

| n_rows | 作曲家 | 阶段 1b 配上（method 不是 unmatched） | 现在配上（usable，r3 加复核修正表） |
|---|---|---|---|
| 1 | 5,347 | 1,001（18.72%） | 1,030（19.26%） |
| 2 到 9 | 3,992 | 1,313（32.89%） | 1,382（34.62%） |
| 10 到 99 | 1,109 | 612（55.18%） | 629（56.72%） |
| 100 以上 | 37 | 25（67.57%） | 25（67.57%） |
| 合计 | 10,485 | 2,951（28.14%） | 3,066（29.24%） |

### 7.2 GiantMIDI 候选表（2026 年复现）

| n_rows | 作曲家 | 阶段 1b 配上（method 不是 unmatched） | 现在配上（usable，r3 加复核修正表） |
|---|---|---|---|
| 1 | 11,986 | 1,747（14.58%） | 1,757（14.66%） |
| 2 到 9 | 10,931 | 3,547（32.45%） | 3,578（32.73%） |
| 10 到 99 | 4,176 | 2,552（61.11%） | 2,557（61.23%） |
| 100 以上 | 293 | 219（74.74%） | 220（75.09%） |
| 合计 | 27,386 | 8,065（29.45%） | 8,112（29.62%） |

自检：每组的作曲家数和阶段 1b 报告逐组相同（两次都排除同样的非人名、用同一份原表），合计等于分母，配上的合计等于 usable 数。

