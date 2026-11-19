# 年份对不上的配对清单，和各年代配上 MB 的比例

**服务于用途 A（语料库偏差分析）。** 这份报告只列清单、只做统计，不改任何配对。清单给聊天里的 Claude 逐个看：审完会往复核修正表 validation/stage1_r3_review.csv 加 reject，然后重跑阶段 3、国籍对比 r3 和年代对比。对照表和分母和论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md、年代对比 out/bias_chapter/era_comparison.md 相同（三张 r3 对照表都先套用复核修正表；单位是作曲家 key，排除非人名）。

- 脚本：bias_era_year_mismatch.py，SHA-256 前 8 位 **ff798353**；运行时间 2026-11-20 05:21。
- 复核修正表 SHA-256 前 8 位 4678022d；新总表 out/stage3_composer_r3/composer_master.csv，SHA-256 前 8 位 8b82291d。
- MB 的 nationality_approx 取自新总表；人工核对表里不在新总表的作曲家，照国籍对比 r3 的做法用 build_mb_part 从 MB 取。MB 作品数是 composer 关系下的作品数，录音数是署名或关系里有这位 artist 的录音数（和 stage1_r3_report.md 的口径相同，函数 bias_unmatched_audit.artist_counts）。IMSLP 链接是 MB 里这位 artist 的 IMSLP 关系（link_type 按名字查）；"指向这个 key" 指链接里 Category: 后面的名字规范化后等于来源的 key（人工核对表用名字拆成的"姓, 名"，即 source_split_key）。数据库只读，用完关闭。
- "其他来源"一列写同一位 MB 作曲家在别的来源里配上的 key 和年份（IMSLP 是作品年份，MAESTRO 没有年份），只列出来，不用来改配对。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 出生年相差超过 10 年的人数，和年代对比第 5 节 | 复现表 98、人工核对表 28，相同 |
| 分母和 usable，和年代对比相同 | IMSLP 10,485、3,101；复现表 27,386、8,192；人工核对表 2,783、1,626 |
| B 的三张表：作曲家数加起来等于分母，配上的加起来等于 usable | 通过 |
| IMSLP 用 first_year 重算的最早作品年份，和对照表的 src_year_first_min | 逐个相同 |

## 1. 复现表和人工核对表：出生年相差超过 10 年的配对（全部）

范围：配上 MB（usable）、两边都有出生年、|来源出生年 - MB 出生年| > 10。来源出生年的解析和年代对比第 3 节相同（"A or B" 取 A）。

### 1.1 GiantMIDI 候选表（2026 年复现）（98 位，按相差从大到小）

| # | 来源的名字 | 来源生卒年 | MB 名字 | MB 生卒年 | 相差 | method | MB nationality_approx | MB 作品数（composer） | MB 录音数 | n_rows | MB 的 IMSLP 链接 | 其他来源 | gid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Hildebrandt, Ulrich | 1098-1179 | Ulrich Hildebrandt | 1870-1940 | 772 | imslp_url | Germany | 2 | 0 | 78 | 有，指向这个 key | （没有） | bc14118a-c963-4fac-82ba-d3418160f830 |
| 2 | Muset, Colin | 1911-1911 | Colin Muset | 1210- | 701 | imslp_url | France | 24 | 18 | 1 | 有，指向这个 key | （没有） | bb9b6801-0503-4ad4-a1ac-4ebcb8bb6dcb |
| 3 | Halle, Adam de la | 1911-1911 | Adam de la Halle | 1237-1288 | 674 | imslp_url | France | 82 | 57 | 5 | 有，指向这个 key | （没有） | 43a73eb8-0028-4aa8-a035-89cf466ccc16 |
| 4 | Raimann, Rudolf | 1207-2020 | Rudolf Raimann | 1861-1913 | 654 | imslp_url | Hungary | 0 | 0 | 4 | 有，指向这个 key | IMSLP：Raimann, Rudolf（作品没有年份） | 8ab9326e-3926-4719-a6e6-be6e58141a36 |
| 5 | Torre, Francisco de la | 2020-2025 | Francisco de la Torre | 1460-1504 | 560 | imslp_url | Spain | 10 | 12 | 2 | 有，指向这个 key | （没有） | d3dd1b89-da5a-4128-a7d2-85290845cfa6 |
| 6 | Aston, Hugh | 2001-2001 | Hugh Aston | 1485-1558 | 516 | imslp_url | United Kingdom | 3 | 4 | 8 | 有，指向这个 key | （没有） | 42344b2e-61cc-4b66-bc29-d119b73bf8a8 |
| 7 | Tye, Christopher | 2014-2014 | Christopher Tye | 1505-1572 | 509 | imslp_url | England | 94 | 35 | 23 | 有，指向这个 key | （没有） | a2cf1521-af9a-4ecb-820c-882698901025 |
| 8 | Wilder, Philip van | 1100-1500 | Philip van Wilder | 1500-1554 | 400 | sort_name_year_conflict | Flanders | 9 | 6 | 14 | 有，指向别处：Van Wilder, Philip | （没有） | 96710f53-8563-4345-a293-e8093bb86f00 |
| 9 | Milhaud, Darius | 1500-1892 | Darius Milhaud | 1892-1974 | 392 | imslp_url | France | 782 | 774 | 200 | 有，指向这个 key | IMSLP：Milhaud, Darius（作品 1913-1956）；人工核对表：Darius Milhaud（1892-1974） | a7ef6698-3056-4e80-880d-0f9d106cc8e2 |
| 10 | Sola, Carlo Michele Alessio | 1400-2014 | Carlo Michele Alessio Sola | 1786-1857 | 386 | imslp_url | Italy | 0 | 0 | 13 | 有，指向这个 key | （没有） | 70dc1beb-9597-4448-a547-2b2c564e1db2 |
| 11 | Antonii, Pietro degli | 2017-2017 | Pietro Degli Antoni | 1639-1720 | 378 | imslp_url | Italy | 0 | 1 | 13 | 有，指向这个 key | （没有） | b6f44a4c-624b-44d1-9896-867cb47a812b |
| 12 | Neri, Massimiliano | 1977-2026 | Massimiliano Neri | 1623-1673 | 354 | imslp_url | Italy | 1 | 9 | 3 | 有，指向这个 key | （没有） | 931ae260-4b88-4542-9d4a-d1b077073e1e |
| 13 | Bigaglia, Diogenio | 2020-2026 | Diogenio Bigaglia | 1676-1745 | 344 | imslp_url | Italy | 26 | 3 | 58 | 有，指向这个 key | （没有） | 42bbfc06-5d8d-4b28-b3b7-1a28ba569acf |
| 14 | Simon, Simon | 2021-2021 | Simon Simon | 1734-1811 | 287 | imslp_url | France | 32 | 0 | 1 | 有，指向这个 key | （没有） | 123fa69f-260c-42d1-b40b-c2ccdfca47a0 |
| 15 | Bridgetower, George Augustus Polgreen | 1513-1778 | George Bridgetower | 1778-1860 | 265 | imslp_url | United Kingdom | 0 | 0 | 2 | 有，指向这个 key | IMSLP：Bridgetower, George Augustus Polgreen（作品 1812-1812） | 882a29d7-b781-4a6a-804f-f14cf3705704 |
| 16 | Graf, Johann | 1946-2015 | Johann Graf | 1684-1750 | 262 | imslp_url | Germany | 1 | 0 | 3 | 有，指向这个 key | （没有） | 9076d765-a8e1-4b41-823a-2f26fdd63907 |
| 17 | Alford, Kenneth J. | 1684-1881 | Kenneth J. Alford | 1881-1945 | 197 | imslp_url | United Kingdom | 27 | 14 | 8 | 有，指向这个 key | （没有） | 234c7c19-bca1-4b5b-9db4-4e4772fa367f |
| 18 | Sandoni, Pietro Giuseppe | 1490-1560 | Pietro Giuseppe Sandoni | 1685-1748 | 195 | sort_name_year_conflict | Italy | 1 | 31 | 12 | 没有 | （没有） | 5d13a376-9dd4-4d54-9f57-abad0bf75abb |
| 19 | Carl, Carl | 2009-2010 | Carl Carl | 1830-1898 | 179 | sort_name_year_conflict | Germany | 1 | 0 | 4 | 没有 | （没有） | d9277880-4a06-4d46-953c-5ea112e2ea62 |
| 20 | Beckwith, John | 1759-1809 | John Beckwith | 1927-2022 | 168 | imslp_url | Canada | 3 | 3 | 4 | 有，指向这个 key | （没有） | d889e371-b738-47e7-b1d5-f767b104e98c |
| 21 | Sulzer, Joseph | 2010-2026 | Joseph Sulzer | 1850-1926 | 160 | imslp_url | Austria | 1 | 0 | 2 | 有，指向这个 key | （没有） | 695f1a7d-341c-47c3-8ab0-4b8b2ae8cfbb |
| 22 | Binder, Carl | 1960-2019 | Carl Binder | 1816-1860 | 144 | imslp_url | Austria | 3 | 0 | 3 | 有，指向这个 key | IMSLP：Binder, Carl（作品没有年份） | 572e3202-3b64-4c4f-85d0-717280614473 |
| 23 | Adair, Mildred | 2025-2026 | Mildred Adair Stair | 1896-1943 | 129 | imslp_url | United States | 0 | 0 | 4 | 有，指向这个 key | IMSLP：Adair, Mildred（作品 1927-1927） | aa7d0709-e8c1-4ccd-9de6-4f57c26eeb68 |
| 24 | Donovan, Walter | 2016-2016 | Walter Donovan | 1888-1964 | 128 | sort_name_year_conflict | United States | 3 | 0 | 1 | 没有 | （没有） | 6aa24ea7-3ad0-4dc6-ac24-54288ba0fd2b |
| 25 | Andersson, Richard | 1972-2010 | Richard Andersson | 1851-1918 | 121 | imslp_url | Sweden | 0 | 0 | 6 | 有，指向这个 key | IMSLP：Andersson, Richard（作品 1869-1885） | 1b14dbdd-75e6-40ff-9ffb-cbd22023ca5e |
| 26 | Hess, Ludwig | 1760-1800 | Ludwig Hess | 1877-1944 | 117 | imslp_url | Germany | 0 | 0 | 4 | 有，指向这个 key | （没有） | 159ab0d3-f2c9-4c35-8876-56fceb0b6821 |
| 27 | Bartolini, Orindio | 1474-1539 | Orindio Bartolini | 1580-1640 | 106 | imslp_url | （空） | 0 | 0 | 11 | 有，指向这个 key | （没有） | b2dfc187-bf52-4f3f-a6d8-de15035c87b5 |
| 28 | Lazerges, Hippolyte | 1817-1887 | Hippolyte Lazerges | 1717-1887 | 100 | r2_rule1 | France | 0 | 0 | 1 | 没有 | （没有） | 68145e49-a2be-46c8-adb4-a3afcf53b72e |
| 29 | Gould, Billy | 1869-1950 | Billy Gould | 1963- | 94 | sort_name | United States | 52 | 279 | 1 | 没有 | （没有） | d9710807-6216-4c6c-a1c1-5f45e333007a |
| 30 | Barnes, Paul | 1868-1922 | Paul Barnes | 1961- | 93 | sort_name | United States | 1 | 70 | 2 | 没有 | （没有） | abab833a-f00f-49fe-a98e-b219682a651e |
| 31 | Baxter, Phil | 1896-1972 | Phil Baxter | 1985- | 89 | sort_name | United Kingdom | 2 | 4 | 2 | 没有 | （没有） | 87c4a3f6-79ea-46f5-b176-8b9cc902f839 |
| 32 | Sanders, Joe | 1896-1965 | Joe Sanders | 1984- | 88 | sort_name | United States | 1 | 271 | 8 | 没有 | （没有） | bf37f598-a375-4135-bcc5-daa9b7eb2eba |
| 33 | Servidio, Luis | 1807-1858 | Luis Servidio | 1895-1961 | 88 | sort_name_year_conflict | （空） | 3 | 0 | 2 | 没有 | IMSLP：Servidio, Luis（作品 1926-1926） | 1f573f03-0867-47dc-8e30-10f1a0d923bd |
| 34 | Ockeghem, Johannes | 1497-2016 | Johannes Ockeghem | 1410-1497 | 87 | imslp_url | Flanders | 145 | 209 | 51 | 有，指向这个 key | 人工核对表：Johannes Ockeghem（1410-1497） | 614358f7-a30d-40c0-b9fe-659c1612410d |
| 35 | Asola, Giammateo | 1609-2020 | Giovanni Matteo Asola | 1524-1609 | 85 | imslp_url | Italy | 1 | 1 | 20 | 有，指向这个 key | （没有） | c78ef616-26ef-45ac-8d2b-fb4592d4fcc0 |
| 36 | Byrd, William | 1623-2013 | William Byrd | 1540-1623 | 83 | imslp_url | United Kingdom | 564 | 1297 | 200 | 有，指向这个 key | 人工核对表：William Byrd（1543-1623） | d1cf7a39-f268-45e8-bbc0-6cea5c0272cf |
| 37 | Martín y Coll, Antonio | 1730-2017 | Antonio Martín y Coll | 1650-1734 | 80 | imslp_url | Spain | 12 | 9 | 30 | 有，指向这个 key | （没有） | 907b33a8-ea95-44ed-9231-3dc5d2afdb6a |
| 38 | Bai, Tommaso | 1714-2025 | Tommaso Baj | 1636-1714 | 78 | imslp_url | Italy | 1 | 12 | 3 | 有，指向这个 key | （没有） | a3b88476-958b-496d-9bad-5630eedc72c9 |
| 39 | Machaut, Guillaume de | 1377-1400 | Guillaume de Machaut | 1300-1377 | 77 | imslp_url | France | 171 | 588 | 31 | 有，指向这个 key | 人工核对表：Guillaume de Machaut（1300-1377） | 465ece07-367f-42f6-92b4-165a88180199 |
| 40 | Mercier, René | 1973-2026 | René Mercier | 1896-1973 | 77 | sort_name_year_conflict | France | 15 | 1 | 1 | 没有 | IMSLP：Mercier, René（作品 1922-1922） | 4727b5ac-cd2d-4ce1-aeb1-6a331b5e9a85 |
| 41 | Landini, Francesco | 1397-2021 | Francesco Landini | 1325-1397 | 72 | imslp_url | Italy | 35 | 80 | 4 | 有，指向这个 key | （没有） | ca435114-c4f0-457a-914a-a108578ff4d1 |
| 42 | Le Jeune, Claude | 1600-2020 | Claude Le Jeune | 1528-1600 | 72 | imslp_url | France | 81 | 94 | 120 | 有，指向这个 key | 人工核对表：Claude Le Jeune（1528-1600） | f502b5e1-545f-4c23-9174-af74e7247993 |
| 43 | Nixon, Henry Cotter | 1912-1984 | Henry Cotter Nixon | 1842-1907 | 70 | sort_name_year_conflict | United Kingdom | 13 | 0 | 6 | 没有 | IMSLP：Nixon, Henry Cotter（作品 1880-1880） | f4696396-998a-404e-8a78-8a703454ff5c |
| 44 | Bassani, Giovanni Battista | 1716-2019 | Giovanni Battista Bassani | 1647-1716 | 69 | imslp_url | Italy | 88 | 33 | 16 | 有，指向这个 key | （没有） | c5f74801-3ed2-47d5-89fd-3151581104bd |
| 45 | Hooper, Edmund | 1621-2022 | Edmund Hooper | 1553-1621 | 68 | imslp_url | United Kingdom | 6 | 8 | 2 | 有，指向这个 key | （没有） | 6a9a67d7-6ffe-4b50-bfac-e9013c4a1466 |
| 46 | Franc, Guillaume | 1571-2021 | Guillaume Franc | 1505-1570 | 66 | sort_name_year_conflict | France | 1 | 0 | 1 | 没有 | （没有） | 763357ce-07ff-4b97-8cb8-296045de6cc3 |
| 47 | Padilla, José | 1889-1960 | José Padilla | 1955-2020 | 66 | sort_name_year_conflict | Spain | 2 | 328 | 5 | 没有 | （没有） | 3a238c56-3790-4a6a-89af-4aa0c71fa732 |
| 48 | Dieupart, Charles | 1740-2010 | Charles Dieupart | 1676-1751 | 64 | imslp_url | France | 114 | 177 | 11 | 有，指向这个 key | （没有） | 51eedcca-5510-4d09-a21a-2c67046608d0 |
| 49 | Macque, Giovanni de | 1614-2024 | Giovanni de Macque | 1550-1614 | 64 | imslp_url | Italy | 19 | 191 | 21 | 有，指向这个 key | （没有） | ab1b21d5-b88c-464c-8c99-e8e8f4e3518c |
| 50 | Faber, Heinrich | 1552-2019 | Heinrich Faber | 1490-1552 | 62 | imslp_url | Germany | 0 | 0 | 1 | 有，指向这个 key | （没有） | 862df15e-3825-4c84-a666-18e676d60013 |
| 51 | Galliard, Johann Ernst | 1749-2019 | John Ernest Galliard | 1687-1749 | 62 | imslp_url | Germany | 74 | 13 | 9 | 有，指向这个 key | （没有） | a43679b7-af58-410a-ad60-52f616613657 |
| 52 | Binchois, Gilles | 1460-2022 | Gilles Binchois | 1400-1460 | 60 | imslp_url | Belgium | 65 | 29 | 102 | 有，指向这个 key | （没有） | 15f92401-ba8d-4ec3-9cf6-7fe8aa0e95d3 |
| 53 | Ebreo, Guglielmo | 1480-1906 | Guglielmo Ebreo da Pesaro | 1420-1484 | 60 | imslp_url | Italy | 6 | 8 | 1 | 有，指向这个 key | （没有） | 67820608-c232-4338-85af-842272788045 |
| 54 | Schlick, Arnolt | 1520-2022 | Arnolt Schlick | 1460-1525 | 60 | imslp_url | Germany | 4 | 22 | 1 | 有，指向这个 key | （没有） | a04e3151-f8a6-48dd-9322-7a1317c8ef30 |
| 55 | Frech, Johann Georg | 1712-1786 | Johann Georg Frech | 1770-1864 | 58 | sort_name_year_conflict | Germany | 1 | 0 | 32 | 没有 | （没有） | 77859fc7-9ad5-4b6f-b5f0-b1b2eda647b2 |
| 56 | Goudimel, Claude | 1572-1911 | Claude Goudimel | 1514-1572 | 58 | imslp_url | France | 42 | 28 | 178 | 有，指向这个 key | 人工核对表：Claude Goudimel（1514-1572） | c1347cd8-d232-44f5-93ea-58334c9553f6 |
| 57 | Rummel, Joseph | 1876-1964 | Joseph Rummel | 1818-1880 | 58 | imslp_url | Germany | 0 | 0 | 64 | 有，指向这个 key | IMSLP：Rummel, Joseph（作品 1844-1880）；人工核对表：Joseph Rummel（unknown-unknown） | 0109f129-3dae-404b-b878-7cf49cee7336 |
| 58 | Davidson, Robert | 2019-2020 | Robert Davidson | 1965- | 54 | imslp_url | Australia | 4 | 0 | 71 | 有，指向这个 key | IMSLP：Davidson, Robert（作品 2011-2023）；人工核对表：Robert Davidson（1965--） | 9cd3182a-e67a-44c4-82b7-10146482d452 |
| 59 | Goodman, Al | 1890-1972 | Al Goodman | 1943-2010 | 53 | sort_name_year_conflict | United States | 3 | 17 | 2 | 没有 | （没有） | a47d580f-fe5b-4c27-ac7d-06e0ceed534f |
| 60 | Grillo, Giovanni Battista | 1622-2022 | Giovanni Battista Grillo | 1570-1622 | 52 | imslp_url | Italy | 3 | 8 | 5 | 有，指向这个 key | （没有） | 75d96ff9-4c96-4bec-abd9-9ba30ccc843c |
| 61 | Lantins, Arnold de | 1432-2019 | Arnold de Lantins | 1380-1432 | 52 | imslp_url | Flanders | 1 | 21 | 28 | 有，指向这个 key | （没有） | bc484e50-8f2d-44ba-ad51-15f4fc5fb720 |
| 62 | Baker, Benjamin Franklin | 1862-1927 | Benjamin Franklin Baker | 1811-1889 | 51 | imslp_url | United States | 0 | 0 | 8 | 有，指向这个 key | （没有） | 0b9713eb-fc6e-46a5-a763-5b3138c20d50 |
| 63 | Brumel, Antoine | 1510-2020 | Antoine Brumel | 1460-1512 | 50 | imslp_url | France | 75 | 9 | 34 | 有，指向这个 key | 人工核对表：Antoine Brumel（1460-1512） | 46e8fe19-63d3-4374-a486-876568db4918 |
| 64 | Cornago, Johannes | 1400-1470 | Johannes Cornago | 1450-1475 | 50 | imslp_url | Spain | 15 | 9 | 13 | 有，指向这个 key | （没有） | c210b6d5-04d2-49b8-ba95-407033b4fcb8 |
| 65 | Míča, František Adam | 1696-1744 | František Adam Míča | 1746-1811 | 50 | imslp_url | Czechia | 0 | 4 | 3 | 有，指向这个 key | （没有） | cf6d015f-a228-45ca-bfa6-fb2af449b955 |
| 66 | Swift, Richard | 1927-2003 | Richard Swift | 1977-2018 | 50 | sort_name_year_conflict | United States | 1 | 304 | 1 | 没有 | （没有） | dd5f8909-245d-458b-833a-cd6b698399ce |
| 67 | Loqueville, Richard | 1418-2020 | Richard Loqueville | 1370-1418 | 48 | sort_name_year_conflict | France | 5 | 0 | 11 | 没有 | （没有） | ca1558fe-ed6e-4821-aad9-622a4e9b65bc |
| 68 | Pullois, Johannes | 1478-2020 | Johannes Pullois | 1430-1478 | 48 | imslp_url | Flanders | 2 | 15 | 14 | 有，指向这个 key | （没有） | 06e6b153-1edb-436a-8602-0860c80d14a4 |
| 69 | Mainerio, Giorgio | 1582-2026 | Giorgio Mainerio | 1535-1582 | 47 | imslp_url | Italy | 24 | 39 | 1 | 有，指向这个 key | （没有） | 573b8567-1a83-421e-b874-264cf2bdc34d |
| 70 | Facoli, Marco | 1585-2022 | Marco Facoli | 1540-1585 | 45 | imslp_url | Italy | 0 | 14 | 11 | 有，指向这个 key | 人工核对表：Marco Facoli（unknown-unknown） | 5b801e75-0480-478d-81c9-62395e4a7742 |
| 71 | Vide, Jacobus | 1430-2020 | Jacobus Vide | 1385-1441 | 45 | imslp_url | Flanders | 1 | 1 | 8 | 有，指向这个 key | （没有） | 51e9522b-5516-43b8-8cbd-2beedeac7566 |
| 72 | Campbell-Tipton, Louis | 1921-2020 | Louis Campbell-Tipton | 1877-1921 | 44 | imslp_url | United States | 7 | 0 | 9 | 有，指向这个 key | IMSLP：Campbell-Tipton, Louis（作品 1904-1912）；人工核对表：Louis Campbell-Tipton（1877-1921） | 15332ed2-7d5d-4b52-855b-f55cb39666d5 |
| 73 | Bertrand, Anthoine de | 1581-1581 | Antoine de Bertrand | 1540-1581 | 41 | imslp_url | France | 7 | 19 | 84 | 有，指向这个 key | （没有） | c79d7381-74ee-40d3-b5f9-246977026bd8 |
| 74 | Fischer, Carl | 1872-2012 | Carl Fischer | 1913-1954 | 41 | sort_name_year_conflict | United States | 8 | 35 | 3 | 没有 | （没有） | 9bb2e341-a898-46b8-9e57-20608cddce49 |
| 75 | Bedyngham, John | 1460-2022 | John Bedingham | 1422-1460 | 38 | imslp_url | England | 9 | 5 | 9 | 有，指向这个 key | （没有） | 8f3c1634-cd03-4f05-b600-ba64494c2f49 |
| 76 | Leduc, Alphonse | 1841-1841 | Alphonse Leduc | 1804-1868 | 37 | sort_name_year_conflict | （空） | 1 | 1 | 30 | 没有 | IMSLP：Leduc, Alphonse（作品 1852-1895） | d6f26525-7ddb-433c-b8e1-d32f51e386de |
| 77 | Babell, William | 1723-2020 | William Babell | 1690-1723 | 33 | imslp_url | England | 77 | 50 | 30 | 有，指向这个 key | IMSLP：Babell, William（作品 1714-1714） | cc1ab072-8b0b-4e62-a261-8bfa6ed25a19 |
| 78 | Cano, Antonio | 1779-1840 | Antonio Cano | 1811-1897 | 32 | imslp_url | Spain | 1 | 0 | 27 | 有，指向这个 key | （没有） | b4e7348e-8421-433b-b9ec-5b35c22f53fb |
| 79 | Squire, William Barclay | 1885-1927 | William Barclay Squire | 1855-1927 | 30 | r2_rule1 | United Kingdom | 0 | 0 | 1 | 没有 | （没有） | 09c6d85e-7720-42a4-9c63-264757363c42 |
| 80 | Bądarzewska-Baranowska, Tekla | 1861-2021 | Tekla Bądarzewska | 1834-1861 | 27 | imslp_url | Poland | 3 | 3 | 15 | 有，指向这个 key | IMSLP：Bądarzewska-Baranowska, Tekla（作品 1856-1863）；人工核对表：Tekla Bądarzewska-Baranowska（1834-1861） | 394f1125-f776-4095-add0-1aa1f491194d |
| 81 | Parabosco, Girolamo | 1500-1557 | Girolamo Parabosco | 1524-1557 | 24 | imslp_url | Italy | 3 | 3 | 4 | 有，指向这个 key | （没有） | b2e9d103-c9f9-4ed7-83c4-107f26d168e8 |
| 82 | Filliaux-Tiger, Louise | 1826-1859 | Louise Filliaux-Tiger | 1848-1916 | 22 | imslp_url | France | 0 | 0 | 4 | 有，指向这个 key | IMSLP：Filliaux-Tiger, Louise（作品 1880-1880） | 23997201-94a3-44e1-ac36-ba159d4c87bd |
| 83 | Borlasca, Bernardino | 1580-1631 | Bernardino Borlasca | 1560-1630 | 20 | r2_rule1 | （空） | 0 | 8 | 2 | 没有 | （没有） | d007dd74-4581-4155-8d17-2a713d6f87d5 |
| 84 | Busby, Thomas | 1755-1838 | Thomas Busby | 1775-1831 | 20 | r2_rule1 | （空） | 0 | 2 | 3 | 没有 | （没有） | bbf7b81f-9fd8-4ff2-894b-a8d7af14074e |
| 85 | Silva, Francisco Manuel da | 1775-1865 | Francisco Manuel da Silva | 1795-1865 | 20 | imslp_url | Brazil | 1 | 49 | 21 | 有，指向这个 key | （没有） | d86c88d9-6781-40a0-bea2-f2d2438d5089 |
| 86 | Larsen, Nils | 1888-1937 | Nils Larsen | 1907-1973 | 19 | sort_name_year_conflict | United States | 27 | 38 | 2 | 没有 | IMSLP：Larsen, Nils（作品没有年份）；人工核对表：Nils Larsen（1888-1937） | 0d2e64f7-974e-4bb6-9d53-df9ab8430027 |
| 87 | Ward, John | 1590-1638 | John Ward | 1571-1638 | 19 | imslp_url | England | 39 | 44 | 20 | 有，指向这个 key | （没有） | 5242f4cf-8352-4ff5-9747-6f8de886318c |
| 88 | Löfgren, Albert | 1854-1918 | Albert Löfgren | 1872-1930 | 18 | sort_name_year_conflict | Sweden | 3 | 0 | 10 | 没有 | （没有） | 9078dacd-7bf6-49a3-989e-7819013efde1 |
| 89 | Preston, Thomas | 1560-2022 | Thomas Preston | 1542-1563 | 18 | imslp_url | England | 2 | 5 | 3 | 有，指向这个 key | （没有） | a3a6d407-9fd2-4abc-8d4b-36a8ac5bf1e2 |
| 90 | Ingegneri, Marc Antonio | 1530-1592 | Marc'Antonio Ingegneri | 1547-1592 | 17 | imslp_url | Italy | 70 | 46 | 38 | 有，指向这个 key | （没有） | 847cd5d6-f392-487e-8845-5719ffcb1464 |
| 91 | Vredeman, Jacob | 1580-1621 | Jacob Vredeman de Vries | 1563-1621 | 17 | r2_rule1 | Netherlands | 0 | 0 | 2 | 有，指向别处：Vredeman de Vries, Jacob | （没有） | 546c3881-b96d-42de-b3c3-c2908446f4ec |
| 92 | Boyvin, Jacques | 1640-1706 | Jacques Boyvin | 1655-1706 | 15 | imslp_url | France | 122 | 11 | 16 | 有，指向这个 key | 人工核对表：Jacques Boyvin（1640-1706） | 357ea87c-d40e-4c73-92fa-0b601cdc5266 |
| 93 | Chaumont, Lambert | 1630-1712 | Lambert Chaumont | 1645-1712 | 15 | imslp_url | Belgium | 1 | 13 | 1 | 有，指向这个 key | （没有） | 4f9302ec-dbe6-48ef-8ac4-e7a5ba68a3a8 |
| 94 | Gervaise, Claude | 1525-1583 | Claude Gervaise | 1510-1558 | 15 | imslp_url | France | 14 | 54 | 55 | 有，指向这个 key | （没有） | 539ddea7-152d-4b99-bb36-58cc2879c274 |
| 95 | Vinci, Pietro | 1520-1584 | Pietro Vinci | 1535-1584 | 15 | imslp_url | Italy | 5 | 1 | 11 | 有，指向这个 key | （没有） | f53bc940-8626-44de-b680-3ead89d6b3cf |
| 96 | Wayne, Mabel | 1890-1978 | Mabel Wayne | 1904-1978 | 14 | sort_name | United States | 26 | 1 | 7 | 没有 | （没有） | bbfa3928-633f-4447-ad11-6aa408f71f9f |
| 97 | Zach, Jan | 1713-1773 | Jan Zach | 1699-1773 | 14 | imslp_url | Czechia | 7 | 0 | 13 | 有，指向这个 key | （没有） | 881d39cd-4bec-4156-ab3b-7e033c914332 |
| 98 | Maddison, Adela | 1849-1849 | Adela Maddison | 1862-1929 | 13 | imslp_url | United Kingdom | 0 | 0 | 9 | 有，指向这个 key | （没有） | d79536b1-3e64-41df-b1fc-3ad84f336d01 |

### 1.2 GiantMIDI 作者人工核对的作曲家表（28 位，按相差从大到小）

| # | 来源的名字 | 来源生卒年 | MB 名字 | MB 生卒年 | 相差 | method | MB nationality_approx | MB 作品数（composer） | MB 录音数 | MB 的 IMSLP 链接 | 其他来源 | gid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Isidor Philipp | 1160-1236 | Isidor Philipp | 1863-1958 | 703 | imslp_url | France | 3 | 1 | 有，指向这个 key | IMSLP：Philipp, Isidor（作品 1906-1937）；复现表：Philipp, Isidor（1863-1958） | 61a5fdf1-b559-4d6b-a7cf-f937b1983e21 |
| 2 | Ata Ghavidel | 1320-1360 | Ata Ghavidel | 1988- | 668 | sort_name | Iran | 1 | 0 | 没有 | IMSLP：Ghavidel, Ata（作品 2018-2018）；复现表：Ghavidel, Ata（unknown-unknown） | 3f9706be-30dd-40c5-bbc3-5658b74f9c34 |
| 3 | Waddington Cooke | 1616-1672 | Waddington Cooke | 1868-1940 | 252 | imslp_url | （空） | 1 | 0 | 有，指向这个 key | IMSLP：Cooke, Waddington（作品没有年份）；复现表：Cooke, Waddington（unknown-unknown） | 1db15dc1-d55c-470e-a605-feaf953ce3ba |
| 4 | Henry Sarly | 1659-1695 | Henry Sarly | 1884-1954 | 225 | imslp_url | Belgium | 2 | 0 | 有，指向这个 key | 复现表：Sarly, Henry（unknown-unknown） | 90521889-54f4-417f-a7e8-cebb3558741e |
| 5 | Carlotta Ferrari | 1837-1907 | Carlotta Ferrari | 1975- | 138 | imslp_url | Italy | 1 | 0 | 有，指向这个 key | IMSLP：Ferrari, Carlotta（作品 2005-2026）；复现表：Ferrari, Carlotta（unknown-unknown） | 0dcdc4d6-2c80-4cef-8baf-e0bb79d709bc |
| 6 | Gerald Tyrwhitt | 1767-1848 | Gerald Tyrwhitt‐Wilson, Lord Berners | 1883-1950 | 116 | imslp_url | United Kingdom | 46 | 2 | 有，指向这个 key | IMSLP：Tyrwhitt, Gerald（作品 1915-1916）；复现表：Tyrwhitt, Gerald（1883-1950） | a310f4b5-2cfb-4caf-b682-3832829d0f3d |
| 7 | Jarosław Zieliński | 1960-- | Jarosław Zieliński | 1844-1922 | 116 | imslp_url | Poland | 0 | 0 | 有，指向这个 key | IMSLP：Zieliński, Jarosław（作品 1877-1880）；复现表：Zieliński, Jarosław（unknown-unknown） | 28b983ac-b089-459d-9f84-e390391ab9b8 |
| 8 | Jean-Baptiste Parant | 1632-1687 | Jean-Baptiste Parant | 1730-1780 | 98 | imslp_url | （空） | 0 | 1 | 有，指向这个 key | 复现表：Parant, Jean-Baptiste（unknown-unknown） | d847adaa-7b82-4455-928f-546f13b83ff8 |
| 9 | Raphaël Martenot | 1962-- | Raphaël Martenot | 1875-1916 | 87 | imslp_url | France | 0 | 0 | 有，指向这个 key | 复现表：Martenot, Raphaël（unknown-unknown） | 73f86eac-ee20-49c3-8265-4e2bc783b087 |
| 10 | Charles d' Albert | 1864-1932 | Charles d'Albert | 1809-1886 | 55 | name_year_conflict | （空） | 2 | 0 | 没有 | IMSLP：Albert, Charles d'（作品 1840-1882）；复现表：Albert, Charles d'（unknown-unknown） | 6267b388-d839-46e4-9fcd-198105be521c |
| 11 | József Bloch | 1917-2009 | József Bloch | 1862-1922 | 55 | imslp_url | Hungary | 1 | 0 | 有，指向这个 key | 复现表：Bloch, József（unknown-unknown） | 1fd17723-f1a8-4dd9-a204-4768146b714d |
| 12 | Charles Collin | 1874-1923 | Charles-René Collin | 1827-1911 | 47 | imslp_url | France | 0 | 0 | 有，指向这个 key | IMSLP：Collin, Charles（作品 1870-1870）；复现表：Collin, Charles（unknown-unknown） | 79078365-353b-4ba2-b1a3-571108d8ab09 |
| 13 | Jan Antonin Losy | 1650-1721 | Jan Antonín Losy | 1686-1750 | 36 | sort_name_year_conflict | （空） | 53 | 73 | 没有 | 复现表：Losy, Jan Antonín（unknown-unknown） | 86af6fb4-d2fb-4b2a-9521-e11a3303874e |
| 14 | Emil Horneman | 1840-1906 | Emil Horneman | 1809-1870 | 31 | sort_name_year_conflict | Denmark | 2 | 0 | 没有 | IMSLP：Horneman, Emil（作品 1846-1864）；复现表：Horneman, Emil（unknown-unknown） | 56ed33df-abd5-4ede-b687-c7990cfb0f03 |
| 15 | Arthur Hervey | 1825-1892 | Arthur Hervey | 1855-1922 | 30 | imslp_url | United Kingdom | 7 | 0 | 有，指向这个 key | IMSLP：Hervey, Arthur（作品没有年份）；复现表：Hervey, Arthur（1855-1922） | 4df12c5a-5816-45b3-83b8-a0f63c31ef5c |
| 16 | Filippo Capocci | 1811-1898 | Filippo Capocci | 1840-1911 | 29 | imslp_url | Italy | 0 | 0 | 有，指向这个 key | 复现表：Capocci, Filippo（unknown-unknown） | 0f2e64cb-fc2a-4a9f-85d6-bab8c3ed9533 |
| 17 | Théodore Thurner | 1806-1845 | Théodore Thurner | 1833-1907 | 27 | imslp_url | France | 0 | 0 | 有，指向这个 key | IMSLP：Thurner, Théodore（作品 1860-1879）；复现表：Thurner, Théodore（unknown-unknown） | 79ebb70c-369b-4b6c-870f-195e6ae9e002 |
| 18 | Johann Friedrich Schwencke | 1767-1822 | Johann Friedrich Schwencke | 1792-1852 | 25 | imslp_url | Germany | 0 | 0 | 有，指向这个 key | 复现表：Schwencke, Johann Friedrich（unknown-unknown） | 3dd93e19-8491-461d-90df-97c88c9f725a |
| 19 | Franciscus Bossinensis | 1509-unknown | Franciscus Bossinensis | 1485-1535 | 24 | imslp_url | Italy | 1 | 2 | 有，指向这个 key | 复现表：Bossinensis, Franciscus（unknown-unknown） | b861f296-6855-47e6-9426-0bf6c1ced838 |
| 20 | Aleksander Michałowski | 1873-1938 | Aleksander Michałowski | 1851-1938 | 22 | imslp_url | Poland | 1 | 4 | 有，指向这个 key | IMSLP：Michałowski, Aleksander（作品 1912-1929）；复现表：Michałowski, Aleksander（1851-1938） | 8af15dfb-2d72-4578-9165-464bc1479874 |
| 21 | Charles Alard | 1815-1888 | Charles Alard | 1837- | 22 | imslp_url | Belgium | 0 | 0 | 有，指向这个 key | 复现表：Alard, Charles（unknown-unknown） | d6b38639-4f42-4610-a414-872e110b74ee |
| 22 | Homer Newton Bartlett | 1864-1956 | Homer Newton Bartlett | 1845-1920 | 19 | imslp_url | United States | 1 | 0 | 有，指向这个 key | IMSLP：Bartlett, Homer Newton（作品 1867-1917）；复现表：Bartlett, Homer Newton（unknown-unknown） | 1d82335c-6100-4547-92dd-6dfd049582d4 |
| 23 | Nils Larsen | 1888-1937 | Nils Larsen | 1907-1973 | 19 | sort_name_year_conflict | United States | 27 | 38 | 没有 | IMSLP：Larsen, Nils（作品没有年份）；复现表：Larsen, Nils（1888-1937） | 0d2e64f7-974e-4bb6-9d53-df9ab8430027 |
| 24 | George Aitken | 1882-unknown | George Aitken | 1866-1942 | 16 | imslp_url | United Kingdom | 1 | 0 | 有，指向这个 key | IMSLP：Aitken, George（作品 1903-1928）；复现表：Aitken, George（unknown-unknown） | 0f44b7dd-4a66-4fc8-b7c6-f8b1101fe7c6 |
| 25 | Jacques Boyvin | 1640-1706 | Jacques Boyvin | 1655-1706 | 15 | imslp_url | France | 122 | 11 | 有，指向这个 key | 复现表：Boyvin, Jacques（1640-1706） | 357ea87c-d40e-4c73-92fa-0b601cdc5266 |
| 26 | Louis Charles Ragué | 1759-1794 | Louis-Charles Ragué | 1744-1793 | 15 | imslp_url | Belgium | 4 | 0 | 有，指向这个 key | 复现表：Ragué, Louis Charles（unknown-unknown） | dae4b7fe-56a5-40ae-9593-672acb7ef1b9 |
| 27 | Karl Jacobi | 1804-1851 | Carl Heinrich Jacobi | 1791-1852 | 13 | imslp_url | Germany | 4 | 1 | 有，指向这个 key | 复现表：Jacobi, Karl（unknown-unknown） | a94e32e2-9a0b-4acf-8349-7a4f58b3c073 |
| 28 | Robert G. Patterson | 1970-- | Robert G. Patterson | 1957- | 13 | imslp_url | United States | 5 | 0 | 有，指向这个 key | 复现表：Patterson, Robert G.（unknown-unknown） | 685821d8-50aa-4ed6-a634-02261af6c7ab |

## 2. IMSLP：最早作品年份和 MB 生卒年对不上的配对

范围：配上 MB（usable）、method 不是 imslp_url、MB 有出生年、作品至少有一个年份的作曲家，共 543 位（另有 152 位作品一个年份都解析不出，无法判断）。条件：最早作品年份早于 MB 出生年加 10，或者 MB 有卒年而最早作品年份晚于 MB 卒年加 50。作品年份用阶段 1 的 first_year（Year 栏里第一个合法年份，混着创作和出版年份），每位作曲家取最早和最晚的一个。"差多少"是最早作品年份超出这个范围的年数，排序按它从大到小。

**符合条件的共 17 位**（早于出生年加 10 的 16 位，晚于卒年加 50 的 1 位），全部列出。

| # | 来源的名字 | 最早-最晚作品年份 | MB 名字 | MB 生卒年 | 差多少（早或晚） | method | MB nationality_approx | MB 作品数（composer） | MB 录音数 | n_rows | MB 的 IMSLP 链接 | 其他来源 | gid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Wood, Will | 1907-1907 | Will Wood | 1992- | 95（早） | sort_name_year_conflict | United States | 29 | 137 | 2 | 没有 | 复现表：Wood, Will（unknown-unknown） | 1e1b8366-680d-4072-9c85-7f3a277af0d6 |
| 2 | Baker, Fred T. | 1882-1885 | Fred T. Baker | 1960- | 88（早） | sort_name_year_conflict | United Kingdom | 3 | 43 | 6 | 没有 | 复现表：Baker, Fred T.（unknown-unknown） | d4d273d6-d5be-48ca-a0aa-e8b7ae619084 |
| 3 | Bernard, Jean | 1873-1912 | Jean Bernard | 1923-2009 | 60（早） | sort_name_year_conflict | France | 12 | 14 | 36 | 没有 | 复现表：Bernard, Jean（unknown-unknown） | 4f0cda56-6c66-4fba-9cae-6057de651a75 |
| 4 | Mayer, Henry | 1879-1879 | Henry Mayer | 1925-1998 | 56（早） | sort_name_year_conflict | Germany | 60 | 2 | 1 | 没有 | 复现表：Mayer, Henry（unknown-unknown） | c5719941-c8f6-4104-b60b-1436f1a3e0ab |
| 5 | Wehle, Karl | 1858-1877 | Karl Wehle | 1901-1933 | 53（早） | sort_name_year_conflict | Austria | 6 | 6 | 9 | 没有 | 复现表：Wehle, Karl（unknown-unknown） | fd523f7a-a6e7-4c22-a08f-4f46c0842aa1 |
| 6 | Klein, Oscar | 1892-1892 | Oscar Klein | 1930-2006 | 48（早） | sort_name_year_conflict | Austria | 1 | 563 | 1 | 没有 | 复现表：Klein, Oscar（unknown-unknown） | 19843450-b819-4602-8b18-9da9f6d79877 |
| 7 | Smith, Russell | 1912-1912 | Russell Smith | 1949-2019 | 47（早） | sort_name_year_conflict | United States | 3 | 84 | 1 | 没有 | 复现表：Smith, Russell（unknown-unknown） | 993f8406-29a6-4210-91fe-02c0066e6089 |
| 8 | Alonso, Francisco | 1853-1853 | Francisco Alonso | 1887-1948 | 44（早） | sort_name_year_conflict | Spain | 42 | 50 | 1 | 没有 | 复现表：Alonso, Francisco（unknown-unknown） | e31d648f-716f-4a41-9782-50e08fcf2673 |
| 9 | Churchill, Frank | 2021-2021 | Frank Churchill | 1901-1942 | 29（晚） | sort_name | United States | 79 | 210 | 1 | 没有 | 复现表：Churchill, Frank（1901-1942） | 9e474d7c-664d-4a9d-9693-5a196313900c |
| 10 | Amaral, José | 1905-1905 | José Amaral | 1919-2001 | 24（早） | sort_name_year_conflict | Portugal | 2 | 0 | 1 | 没有 | 复现表：Amaral, José（unknown-unknown） | d2aed4ba-5ef8-4aaf-a8a4-21b52db2aafe |
| 11 | Gunther, Anton | 1864-1864 | Anton Günther | 1876-1937 | 22（早） | sort_name_year_conflict | Germany | 1 | 20 | 2 | 没有 | 复现表：Gunther, Anton（unknown-unknown） | 85667509-2c2a-4bcf-be36-fbcd6760e26e |
| 12 | Lang, Walter | 1956-1958 | Walter Lang | 1961-2021 | 15（早） | sort_name_year_conflict | Germany | 66 | 391 | 3 | 没有 | 复现表：Lang, Walter（unknown-unknown） | a2068a51-9b71-475b-91ac-26307c38da1c |
| 13 | Barros, Raul de | 1911-1911 | Raul de Barros | 1915-2009 | 14（早） | name_year_conflict | Brazil | 1 | 57 | 1 | 没有 | 复现表：Barros, Raul de（unknown-unknown） | a1cc9b5c-1b73-45c0-94a0-93f18cbc8a83 |
| 14 | Bárta, Lubor | 1928-1928 | Lubor Bárta | 1928-1972 | 10（早） | r2_rule1 | Czechia | 0 | 0 | 2 | 没有 | （没有） | c2780c81-2115-475d-a121-9d9ad97bf0e3 |
| 15 | Novaes, Guiomar | 1902-1902 | Guiomar Novaes | 1895-1979 | 3（早） | r2_rule1 | Brazil | 0 | 536 | 1 | 没有 | 复现表：Novaes, Guiomar（1895-1979） | 85cdd339-a724-42b3-a31b-58e2ca42939f |
| 16 | Filtsch, Carl | 1839-1844 | Carl Filtsch | 1830-1845 | 1（早） | r2_rule1 | Austria | 0 | 0 | 5 | 没有 | （没有） | 8b20f963-620b-4692-8fd0-84c160daa828 |
| 17 | Wiggins, Thomas "Blind Tom" | 1858-1899 | Blind Tom Wiggins | 1849-1908 | 1（早） | r2_rule2 | United States | 2 | 0 | 18 | 没有 | （没有） | 9ff6bad4-b827-481c-bf10-4d7278ef743f |

## 3. 同一位 MB 作曲家也被另一个来源配上的

第 1、2 节每一行的"其他来源"一列就是这一项。下表只数有几行在别的来源里也有配对。

| 来源 | 列出的配对 | 其中别的来源也配上同一位 |
|---|---|---|
| GiantMIDI 候选表（2026 年复现） | 98 | 25 |
| GiantMIDI 作者人工核对的作曲家表 | 28 | 28 |
| IMSLP | 17 | 14 |

## 4. 按来源和 method 汇总（第 1、2 项）

IMSLP 按符合条件的全部人数算（不只是列出的前 100 位）。

| 来源 | method | 人数 |
|---|---|---|
| GiantMIDI 候选表（2026 年复现） | imslp_url | 71 |
| GiantMIDI 候选表（2026 年复现） | sort_name_year_conflict | 17 |
| GiantMIDI 候选表（2026 年复现） | r2_rule1 | 5 |
| GiantMIDI 候选表（2026 年复现） | sort_name | 5 |
| GiantMIDI 候选表（2026 年复现） | 合计 | 98 |
| GiantMIDI 作者人工核对的作曲家表 | imslp_url | 23 |
| GiantMIDI 作者人工核对的作曲家表 | sort_name_year_conflict | 3 |
| GiantMIDI 作者人工核对的作曲家表 | name_year_conflict | 1 |
| GiantMIDI 作者人工核对的作曲家表 | sort_name | 1 |
| GiantMIDI 作者人工核对的作曲家表 | 合计 | 28 |
| IMSLP | sort_name_year_conflict | 11 |
| IMSLP | r2_rule1 | 3 |
| IMSLP | name_year_conflict | 1 |
| IMSLP | r2_rule2 | 1 |
| IMSLP | sort_name | 1 |
| IMSLP | 合计 | 17 |

## 5. 各年代配上 MB 的比例

组和年代对比相同。来源的年份全部作曲家都有（包括没配上 MB 的），所以这里能看出配上 MB 的比例是否随年代变化。"配上"指 usable。

### 5.1 GiantMIDI 作者人工核对的作曲家表：按它自己的出生年

| 来源的出生年 | 作曲家 | 配上 MB | 比例 |
|---|---|---|---|
| 1600 年以前 | 84 | 74 | 88.10% |
| 1600-1649 | 24 | 20 | 83.33% |
| 1650-1699 | 44 | 39 | 88.64% |
| 1700-1749 | 66 | 54 | 81.82% |
| 1750-1799 | 179 | 138 | 77.09% |
| 1800-1849 | 622 | 414 | 66.56% |
| 1850-1899 | 1,020 | 757 | 74.22% |
| 1900-1949 | 91 | 48 | 52.75% |
| 1950-1999 | 159 | 39 | 24.53% |
| 2000 年及以后 | 2 | 0 | 0.00% |
| 来源没有出生年 | 492 | 43 | 8.74% |
| 合计 | 2,783 | 1,626 | 58.43% |

### 5.2 GiantMIDI 候选表（2026 年复现）：按它自己的出生年

| 来源的出生年 | 作曲家 | 配上 MB | 比例 |
|---|---|---|---|
| 1600 年以前 | 497 | 459 | 92.35% |
| 1600-1649 | 207 | 191 | 92.27% |
| 1650-1699 | 321 | 284 | 88.47% |
| 1700-1749 | 444 | 386 | 86.94% |
| 1750-1799 | 610 | 503 | 82.46% |
| 1800-1849 | 1,327 | 1,010 | 76.11% |
| 1850-1899 | 2,407 | 1,957 | 81.30% |
| 1900-1949 | 352 | 289 | 82.10% |
| 1950-1999 | 38 | 17 | 44.74% |
| 2000 年及以后 | 31 | 15 | 48.39% |
| 来源没有出生年 | 21,152 | 3,081 | 14.57% |
| 合计 | 27,386 | 8,192 | 29.91% |

### 5.3 IMSLP：按最早作品年份（不是出生年，年代对比第 4 节的口径）

| 最早作品年份 | 作曲家 | 配上 MB | 比例 |
|---|---|---|---|
| 1600 年以前 | 1 | 1 | 100.00% |
| 1600-1649 | 1 | 1 | 100.00% |
| 1650-1699 | 2 | 1 | 50.00% |
| 1700-1749 | 12 | 10 | 83.33% |
| 1750-1799 | 176 | 116 | 65.91% |
| 1800-1849 | 568 | 283 | 49.82% |
| 1850-1899 | 2,786 | 969 | 34.78% |
| 1900-1949 | 2,369 | 926 | 39.09% |
| 1950-1999 | 359 | 100 | 27.86% |
| 2000 年及以后 | 865 | 89 | 10.29% |
| 作品一个年份都解析不出 | 3,346 | 605 | 18.08% |
| 合计 | 10,485 | 3,101 | 29.58% |

