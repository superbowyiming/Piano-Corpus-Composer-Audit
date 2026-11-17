# 阶段 3（作曲家部分）：会议用作曲家总表的计划

写于 2026-11-16。这一份只是计划：没有生成总表，没有改任何脚本、overrides/、validation/、out/ 里已有的文件和 CLAUDE.md。

标记：[已核对] 是这次在文件或本地库上实际算出来的；[推测] 是 Claude 的解释，没有验证；[未核对] 是别处的说法，用之前要查。

统计脚本放在 Claude 的临时目录（stage3_stats.py、stage3_stats2.py），不在项目里。它从 stage1_composer_alignment.py 导入 DB_CONFIG，"part of"（area 到 area）按名字查到唯一的 link_type 356，连接用完 close()。方向和作品的 parts 一样：entity0 是整体，entity1 是部分（库里 United Kingdom → England）。

---

## 0. 一页摘要

- 现状和 CLAUDE.md 一致：目录、两个阶段 2 脚本的指纹（ceae626c、db3d7dbf）、三个来源的高置信度覆盖率（48.13%、100%、59.04%）都对得上。
- 进总表的口径用 usable_for_corpus = yes（CLAUDE.md 第 8 节的规则）：IMSLP 2,906 个 key、MAESTRO 44 个、GiantMIDI 7,878 个，合起来是 **7,930 个不同的 MB 作曲家**。
- 生卒年和 area 的覆盖都很高（按行 95% 到 100%）。出生地低一些（按行 87% 到 88%，MAESTRO 100%）。
- 国籍只能近似。area 绝大多数已经是国家；用"出生地所在国家"会碰到今天的国界问题（Liszt 的出生地 Raiding 在库里属于 Austria）。两种都给了覆盖率，第 6 节，等你选。
- MAESTRO 标错作曲家的 5 行：给了两个方案（第 3 节）。只占 5/1,276 行（0.39%），不改变总表里有哪些作曲家。
- 最后有 8 个等你拍板的问题（第 10 节）。

---

## 1. A：核对现状 [已核对]

### 1.1 目录
和 CLAUDE.md 第 4 节一致：

| 位置 | 实际 |
|---|---|
| raw/ | 4 个文件 |
| overrides/ | composer_overrides.csv、work_overrides.csv |
| validation/ | maestro_work_acceptance_run4.csv |
| out/stage1_composer/ | 21 个文件 |
| out/stage2_work/ | 11 个文件 |
| out/ 根下 | 没有文件 |
| 根目录 .py | 7 个（stage1 三个、stage1d_summary、stage2 三个） |
| archive/ | 14 个子文件夹都在；stage2_r5 是 16 个文件（15 个备份加 work_overrides_proposed_maestro.csv） |

第 4 节没写但存在的：.gitattributes、.gitignore（git 用的，不影响）。out/stage3_composer/ 是这次新建的，里面只有本文件。

### 1.2 指纹
- stage2_title_parser.py：ceae626c
- stage2_work_alignment.py：db3d7dbf

都和 CLAUDE.md 一致。

### 1.3 覆盖率（行加权，排除项不计入分母）

排除项（excluded_non_person）：IMSLP 7 个 key、378 行；GiantMIDI 41 个 key、942 行；MAESTRO 0。

| 来源 | 分母（行） | confidence = high | usable_for_corpus = yes | 两种口径差 |
|---|---|---|---|---|
| IMSLP | 53,825 | 2,894 个 key，25,905 行（48.13%） | 2,906 个 key，25,969 行（48.25%） | 12 个 key，64 行 |
| MAESTRO | 1,276 | 44 个 key，1,276 行（100%） | 44 个 key，1,276 行（100%） | 0 |
| GiantMIDI | 212,614 | 7,861 个 key，125,537 行（59.04%） | 7,878 个 key，125,674 行（59.11%） | 17 个 key，137 行 |

差别全部来自 *_year_conflict：年份冲突只标记、不拒绝，所以 confidence = low 但 usable = yes。
- IMSLP：sort_name_year_conflict 11 个 key、63 行；name_year_conflict 1 个 key、1 行。
- GiantMIDI：sort_name_year_conflict 17 个 key、137 行。

两种口径都不算的 alias_unverified（confidence = low，usable = no）：IMSLP 24 个 key、100 行；GiantMIDI 107 个 key、523 行。

### 1.4 composer_map 的列
三张表的列完全相同（31 列）：

source_key、n_rows、mb_artist_id、mb_gid、mb_name、mb_name_latin、mb_name_latin_source、mb_sort_name、mb_birth_year、mb_death_year、mb_area、mb_birth_place、n_composer_works、method、confidence、usable_for_corpus、match_step、resolution、n_candidates、alt_mb_gids、alias_check、auto_method、auto_mb_gid、override_decision、override_note、src_birth、src_death、src_year_first_min、src_year_first_max、src_share_before_birth_plus_5、unmatched_reason。

- mb_area、mb_birth_place、mb_birth_year、mb_death_year、mb_name_latin 都在。
- 没有的：area 的类型、area 所属的国家、artist 的 ended 标记、GiantMIDI 的 src_nationality。总表要用这几样，得在阶段 3 脚本里从库和 raw/ 现取。
- MAESTRO 的 map 有 44 行，是按每一行最终的 composer_main 汇总的（n_rows 合计 1,276），不是按 canonical_composer 字符串。

另外核对过：usable = yes 的每一行，map 里的 mb_area、mb_birth_place、生年、卒年和库里现在的值逐个比，不一致都是 0。

---

## 2. B：只读统计 [已核对]

以下都只看 usable_for_corpus = yes 的匹配。"key" 是来源里的作曲家字符串，"行" 是来源表的行数。

### 2.1 四个字段的非空比例

| 字段 | IMSLP（2,906 个 key，25,969 行） | MAESTRO（44 个，1,276 行） | GiantMIDI（7,878 个，125,674 行） |
|---|---|---|---|
| mb_area | 2,702 个（92.98%），24,970 行（96.15%） | 44（100%），1,276（100%） | 7,239 个（91.89%），121,956 行（97.04%） |
| mb_birth_place | 2,351 个（80.90%），22,478 行（86.56%） | 100%，100% | 5,918 个（75.12%），110,838 行（88.19%） |
| 生年 | 2,739 个（94.25%），25,300 行（97.42%） | 100%，100% | 7,092 个（90.02%），121,579 行（96.74%） |
| 卒年 | 2,668 个（91.81%），24,655 行（94.94%） | 100%，100% | 7,066 个（89.69%），118,991 行（94.68%） |
| 生年和卒年都有 | 2,647 个（91.09%），24,564 行（94.59%） | 100%，100% | 6,866 个（87.15%），117,736 行（93.68%） |

### 2.2 mb_area 的类型

| 类型 | IMSLP（有 area 的 2,702 个 key，24,970 行） | MAESTRO（44 个，1,276 行） | GiantMIDI（7,239 个，121,956 行） |
|---|---|---|---|
| Country | 2,654 个，24,649 行（98.71%） | 43 个，1,270 行（99.53%） | 6,920 个，117,612 行（96.44%） |
| Subdivision | 25 个，190 行 | 1 个，6 行（Clementi 的 England） | 249 个，3,488 行 |
| City | 21 个，113 行 | 0 | 64 个，795 行 |
| Municipality | 0 | 0 | 1 个，3 行 |
| 没有类型 | 2 个，18 行 | 0 | 5 个，58 行 |

不是 Country 的，沿 part of 往上找最近的 Country：
- IMSLP 48 个 key（321 行）：46 个恰好找到 1 个国家，2 个找不到。
- MAESTRO 1 个（6 行）：England → United Kingdom。
- GiantMIDI 319 个（4,344 行）：314 个恰好 1 个，5 个找不到。
- **上溯后对应不止一个国家的：三个来源都是 0。**
- 找不到国家的都是 area = "Europe"（没有类型）：Galos, Giselle；Giornovichi, Giovanni Mane；Du Puy, Edouard；Gervasio, Giovanni Battista；Hueffer, Francis。

按行数排前面的非 Country area：
- GiantMIDI：Flanders（→ Belgium）1,937 行，England（→ United Kingdom）1,352 行，London 248 行，New York 121 行，Chicago 97 行，Europe 58 行。
- IMSLP：England 132 行，New York 26 行，Québec（→ Canada）24 行，St. Louis 22 行，Europe 18 行。

### 2.3 已不存在的国家
库里类型为 Country 且 ended = true 的共 6 个：Czechoslovakia（1918 到 1992）、East Germany（1949 到 1990）、Netherlands Antilles（1954 到 2010）、Serbia and Montenegro（1992 到 2006）、Soviet Union（1922 到 1991）、Yugoslavia（1918 到 1992）。

出现在 mb_area 里的只有 3 个：

| area | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|
| Soviet Union | 23 个 key，168 行 | 0 | 31 个 key，341 行 |
| Czechoslovakia | 6 个 key，30 行 | 0 | 8 个 key，110 行 |
| East Germany | 1 个 key，5 行 | 0 | 1 个 key，132 行（Hanns Eisler） |
| 合计 | 30 个 key，203 行 | 0 | 40 个 key，583 行 |

area 本身没结束、但上溯到一个已结束国家的：0。

### 2.4 area 所属国家和出生地所在国家不一致
做法：area 和出生地各自上溯到国家，两边都有国家、但没有交集，算不一致。

| | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|
| 两项都非空 | 2,305 个 key，22,175 行 | 44 个，1,276 行 | 5,769 个，109,843 行 |
| 其中能比（两边都上溯到国家） | 2,302 个，22,171 行 | 44 个，1,276 行 | 5,762 个，109,754 行 |
| **不一致** | **391 个，4,119 行** | **7 个，154 行** | **782 个，15,131 行** |
| 不一致里生于 1919 年以前的 | 384 个 key | 7 个 | 750 个 |
| 只有 area | 397 个，2,795 行 | 0 | 1,470 个，12,113 行 |
| 只有出生地 | 46 个，303 行 | 0 | 149 个，995 行 |

不能比的几个：出生地是 "[at sea]"（Caplet）、"Kyrenia"（Fuleihan，上溯不到国家）、area 是 Europe 的几位，以及 GiantMIDI 的 O'Hara, Kane（出生地是 Ireland 这个地名但没上溯到 Country 类型，原因没查）。

[推测] 不一致的绝大多数生于 1919 年以前，主要原因应该是库里的 part of 是今天的国界：出生地上溯得到的是"出生地今天属于哪个国家"，不是作曲家当时的国家。

MAESTRO 的 7 个：Liszt（Hungary；出生地 Raiding → Austria）135 行，Clementi（England；Roma → Italy）6 行，Franck（France；Liège → Belgium）5 行，Handel（United Kingdom；Halle → Germany）5 行，Grünfeld（Austria；Praha → Czechia）1 行，Grainger（United States；Melbourne → Australia）1 行，Horowitz（United States；Kyïv → Ukraine）1 行。

三个来源合起来按行数前 30（790 个不同的 MB 作曲家不一致；行数是 IMSLP / MAESTRO / GiantMIDI）：

| # | 作曲家 | 生卒 | area 国家 | 出生地 → 国家 | 行数 |
|---|---|---|---|---|---|
| 1 | Franz Liszt | 1811-1886 | Hungary | Raiding → Austria | 349 / 135 / 200 |
| 2 | Johann Baptist Cramer | 1771-1858 | United Kingdom | Mannheim → Germany | 147 / 0 / 127 |
| 3 | Charles Mayer | 1799-1862 | Germany | Kaliningrad → Russia | 130 / 0 / 131 |
| 4 | Johann Nepomuk Hummel | 1778-1837 | Austria | Bratislava → Slovakia | 83 / 0 / 168 |
| 5 | Friedrich Kuhlau | 1786-1832 | Denmark | Uelzen → Germany | 71 / 0 / 144 |
| 6 | Ignace Joseph Pleyel | 1757-1831 | France | Großweikersdorf → Austria | 15 / 0 / 200 |
| 7 | George Frideric Handel | 1685-1759 | United Kingdom | Halle (Saale) → Germany | 4 / 5 / 200 |
| 8 | Dieterich Buxtehude | 1637-1707 | Germany | Helsingborg → Sweden | 0 / 0 / 200 |
| 9 | John Rogers Thomas | 1830-1896 | United States | Newport → United Kingdom | 0 / 0 / 200 |
| 10 | Erkki Melartin | 1875-1937 | Finland | Priozersk → Russia | 56 / 0 / 134 |
| 11 | Guillaume Dufay | 1397-1474 | France | Beersel → Belgium | 0 / 0 / 188 |
| 12 | Anton Rubinstein | 1829-1894 | Russia | Transnistria → Moldova | 50 / 0 / 137 |
| 13 | Kéler Béla | 1820-1882 | Hungary | Bardejov → Slovakia | 28 / 0 / 150 |
| 14 | Theodor Kullak | 1818-1882 | Germany | Krotoszyn → Poland | 87 / 0 / 88 |
| 15 | Moritz Moszkowski | 1854-1925 | Germany | Wrocław → Poland | 72 / 0 / 103 |
| 16 | Leo Ornstein | 1893-2002 | United States | Kremenchuk → Ukraine | 68 / 0 / 94 |
| 17 | Sigismond Thalberg | 1812-1871 | Austria | Genève → Switzerland | 77 / 0 / 85 |
| 18 | César Antonovich Cui | 1835-1918 | Russia | Vilnius → Lithuania | 27 / 0 / 134 |
| 19 | Jacques Offenbach | 1819-1880 | France | Köln → Germany | 11 / 0 / 145 |
| 20 | Sir Charles Villiers Stanford | 1852-1924 | United Kingdom | Dublin → Ireland | 7 / 0 / 147 |
| 21 | Sergei Prokofiev | 1891-1953 | Russia | Sontsivka → Ukraine | 35 / 0 / 118 |
| 22 | Irving Berlin | 1888-1989 | United States | Talachyn → Belarus | 2 / 0 / 147 |
| 23 | Xaver Scharwenka | 1850-1924 | Germany | Szamotuły → Poland | 64 / 0 / 82 |
| 24 | Giuseppe Tartini | 1692-1770 | Italy | Piran/Pirano → Slovenia | 0 / 0 / 145 |
| 25 | Stanisław Moniuszko | 1819-1872 | Poland | Minskaya voblasts' → Belarus | 10 / 0 / 131 |
| 26 | Salomon Jadassohn | 1831-1902 | Germany | Wrocław → Poland | 50 / 0 / 88 |
| 27 | Émile Spencer | 1859-1921 | France | Ixelles / Elsene → Belgium | 0 / 0 / 138 |
| 28 | Blas María Colomer | 1833-1917 | France | Valencia → Spain | 57 / 0 / 80 |
| 29 | Hanns Eisler | 1898-1962 | East Germany | Leipzig → Germany | 5 / 0 / 132 |
| 30 | Reynaldo Hahn | 1874-1947 | France | Caracas → Venezuela | 17 / 0 / 119 |

### 2.5 卒年为空

| | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|
| 卒年为空，ended = false | 213 个 key，1,189 行 | 0 | 521 个，5,377 行 |
| 卒年为空，ended = true（MB 知道已故，但没有年份） | 25 个，125 行 | 0 | 291 个，1,306 行 |
| 合计 | 238 个，1,314 行 | 0 | 812 个，6,683 行 |
| 生于 1900 年以前且卒年为空 | 7 个，69 行（全部 ended = true） | 0 | 71 个，356 行（全部 ended = true） |

另外：卒年非空但 ended = false 的，三个来源都是 0。所以 ended = false 加卒年为空，大概率是在世的人或 MB 没写，ended = true 的可以写"已故，年份不详"。

生于 1900 年以前、卒年为空的（三个来源合起来 71 个 MB 作曲家），按行数前 30（行数是 IMSLP / MAESTRO / GiantMIDI，ended 全是 true）：

| # | 作曲家 | 生年 | mb_area | 行数 |
|---|---|---|---|---|
| 1 | Frédéric Brisson | 1821 | France | 38 / 0 / 49 |
| 2 | Boleslav Grodzky | 1865 | （空） | 14 / 0 / 21 |
| 3 | Firminus Caron | 1440 | France | 0 / 0 / 24 |
| 4 | Floriano Canali | 1550 | Italy | 0 / 0 / 20 |
| 5 | Semyon Barmotin | 1877 | Russia | 8 / 0 / 10 |
| 6 | Simon Knaebel | 1812 | United States | 0 / 0 / 18 |
| 7 | Paul Peuerl | 1570 | Germany | 0 / 0 / 16 |
| 8 | Filippo Azzaiolo | 1535 | Italy | 0 / 0 / 13 |
| 9 | Frederick Laurence | 1884 | United Kingdom | 4 / 0 / 6 |
| 10 | John Bennet | 1575 | England | 0 / 0 / 10 |
| 11 | Carlo Bodro | 1841 | Italy | 1 / 0 / 8 |
| 12 | Andrea Cima | 1580 | Italy | 0 / 0 / 9 |
| 13 | Leander Fischer | 1850 | （空） | 3 / 0 / 5 |
| 14 | Gilet Velut | 1385 | France | 0 / 0 / 8 |
| 15 | Richard Alison | 1565 | United Kingdom | 0 / 0 / 6 |
| 16 | Anna Bon di Venezia | 1739 | Italy | 0 / 0 / 6 |
| 17 | Francesca Caccini | 1587 | Italy | 0 / 0 / 6 |
| 18 | Vincenzo Gambaro | 1746 | Italy | 0 / 0 / 6 |
| 19 | Jean-Baptiste Masse | 1700 | France | 0 / 0 / 5 |
| 20 | Harry S. Miller | 1867 | United States | 0 / 0 / 5 |
| 21 | Filippo Ruge | 1725 | Italy | 0 / 0 / 5 |
| 22 | José de San Juan | 1685 | Spain | 0 / 0 / 5 |
| 23 | Helene Liebmann | 1795 | Germany | 1 / 0 / 3 |
| 24 | Vito Carnevali | 1888 | Italy | 0 / 0 / 4 |
| 25 | Jean Courtois | 1507 | Flanders | 0 / 0 / 4 |
| 26 | Johannes Flori | 1546 | （空） | 0 / 0 / 4 |
| 27 | Anton Heberle | 1780 | （空） | 0 / 0 / 4 |
| 28 | Gustav Hille | 1850 | （空） | 0 / 0 / 4 |
| 29 | Richard Nicholson | 1563 | England | 0 / 0 / 4 |
| 30 | Gabriele Sibella | 1880 | Italy | 0 / 0 / 4 |

### 2.6 同一个 MB 作曲家在三个来源里的行数

| | IMSLP | MAESTRO | GiantMIDI |
|---|---|---|---|
| 不同的 mb_gid | 2,903 | 44 | 7,872 |
| key 数 | 2,906 | 44 | 7,878 |
| 一个 gid 对应几个 key 的 | 3 个 | 0 | 6 个 |

**三个来源合起来 7,930 个不同的 mb_gid。** 按出现在哪几个来源分：

| 出现的来源 | gid 数 |
|---|---|
| 只有 GiantMIDI | 5,020 |
| IMSLP 和 GiantMIDI | 2,809 |
| 三个都有 | 37 |
| 只有 IMSLP | 57 |
| MAESTRO 和 GiantMIDI | 6 |
| 只有 MAESTRO | 1（Vladimir Horowitz，作为 composer_main 1 行） |

MAESTRO 按每一行最终的 composer_main 数（含 set_roles 的结果；maestro_aligned.csv 里每行的 composer_mb_gid 和 composer_map 一致，44 对，1,276 行）。行数前 10（IMSLP / MAESTRO / GiantMIDI）：Chopin 138 / 201 / 127，Schubert 132 / 197 / 200，Bach 9 / 155 / 200，Beethoven 106 / 146 / 200，Liszt 349 / 135 / 200，Rachmaninoff 28 / 60 / 80，Schumann 52 / 50 / 169，Debussy 33 / 45 / 109，Haydn 36 / 40 / 200，Mozart 121 / 39 / 200。

MAESTRO 的改编者单独数：48 行有 arranger，12 个人名，11 个 gid（Myra Hess 在阶段 1 没有匹配，1 行）。

| 改编者 | 行数 | 在三个来源里是否也作为作曲家出现 |
|---|---|---|
| Franz Liszt | 18 | 是 |
| Sergei Rachmaninoff | 7 | 是 |
| Mikhail Pletnev | 6 | 否 |
| Ferruccio Busoni | 5 | 是 |
| Egon Petri | 2 | 否 |
| Leopold Godowsky | 2 | 是 |
| Mily Balakirev | 2 | 是 |
| Vladimir Horowitz | 2 | 是 |
| György Cziffra | 1 | 否 |
| Moritz Moszkowski | 1 | 是 |
| Vyacheslav Gryaznov | 1 | 否 |
| Myra Hess | 1 | 没有 gid |

一个 gid 对应几个 key 的 9 个（总表按 gid 一行时会合并成一行）：
- IMSLP：Espen, Theodor（5 行，alias）和 Gänschals, Carl（19 行，imslp_url）；Strauss Jr., Johann（3 行）和 Strauss, J.（1 行）；Massenet, J.（1 行）和 Massenet, Jules（13 行）。
- GiantMIDI：Legrant, Guillaume（1 行）和 Legrant, Johannes（14 行）；Caballero, Manuel Fernandez 和 Fernández Caballero, Manuel；Moller, Carl 和 Möller, Carl；Smart, Henry 和 Smart, Henry Thomas；Garcia Tolsa, Carlos 和 Tolsa, Carlos Garcia；Höller, Georg（1 行，imslp_url）和 Höller, Karl（1 行，sort_name）。
- [推测] Höller Georg / Karl、Legrant Guillaume / Johannes 看起来是两个不同的人配到了同一个 MB 条目，可能有一边配错了。Espen / Gänschals 可能是笔名。都没有查证，见第 10 节问题 7。

### 2.7 GiantMIDI 的 src_nationality
- usable = yes、mb_area 非空、src_nationality 不是 "unknown" 的：**4,459 个 key，95,371 行**（usable 共 7,878 个 key，125,674 行）。
- 不管 mb_area 的话，src_nationality 不是 "unknown" 的有 4,533 个 key、95,933 行。
- 每个 key 的 nationality 在原表里只有一个值（多个值的 key 是 0），也没有空值。
- 按你的要求只报数量，没有做对比。

---

## 3. C：MAESTRO 标错作曲家的 5 行（只查，没有改）[已核对]

### 3.1 现状
每一项都是 1 行、1 个组合。作曲家层 5 行都是 roles_source = single：composer_main 就是 MAESTRO 写的人名，mb_gid 是那个人名的。

| # | MAESTRO 写的作曲家 | 标题 | 实际作曲家 | 作曲家层现在 | 作品层现在 |
|---|---|---|---|---|---|
| 1 | Claude Debussy | Barcarolle, Op. 60 | Chopin | Debussy（be50643c） | override_reject，没有作品；note "composer error in MAESTRO: Barcarolle op. 60 is by Chopin" |
| 2 | Frédéric Chopin | Variations and Fugue in E-flat Major, Op. 35, "Eroica" | Beethoven | Chopin（09ff1fe8） | override_reject，没有作品 |
| 3 | Frédéric Chopin | Preludes, Book II, L 123, VI. Général Lavine - eccentric | Debussy | Chopin（09ff1fe8） | override_reject，没有作品 |
| 4 | Domenico Scarlatti | Sonata in D Major, K. 576 | Mozart | Scarlatti（95c7a1d1） | override_reject，没有作品 |
| 5 | Franz Schubert | Valse-Caprice No. 6 from Soirees de Vienne | Liszt（根据 Schubert） | Schubert（f91e3a88） | override_use_work_gid 1994b141 "Soirées de Vienne, S. 427: No. 6 in A minor. Allegro con strepito"，作品的 composer 是 Liszt |

第 5 行也就是 CLAUDE.md 第 10 节"3 个人工决定的作品上没有 composer_main 的关系"里的一个。

5 个实际作曲家（Chopin、Beethoven、Debussy、Mozart、Liszt）都已经在 MAESTRO 的 composer_map 里，所以不管选哪个方案，总表里的作曲家集合都不变，变的只是这几位在 MAESTRO 的行数：

| 作曲家 | 现在 | 改正后 |
|---|---|---|
| Chopin | 201 | 200（-2，+1 Barcarolle） |
| Beethoven | 146 | 147 |
| Debussy | 45 | 45（-1，+1 Général Lavine） |
| Mozart | 39 | 40 |
| Scarlatti | 31 | 30 |
| Schubert | 197 | 196 |
| Liszt | 135 | 136 |

### 3.2 方案 (a)：沿用 set_roles 加 canonical_title，按标题改作曲家

现在的代码不支持：阶段 1 遇到单人名字符串的 set_roles 会记 not_applied（"set_roles 只用于含 ' / ' 的字符串"）；阶段 2 对单人名字符串直接用 canonical_composer，不读 maestro_composite_roles.csv。所以两个脚本都要改。

要改的东西：
1. overrides/composer_overrides.csv（要你授权）：追加 5 行 set_roles，source = MAESTRO，source_key 填单人名字符串（例如 "Claude Debussy"），canonical_title 填完整标题，composer_main 填实际作曲家，arranger 空。Valse-Caprice 一行的角色见第 10 节问题 5。
2. stage1_composer_alignment.py，改动尽量小：
   - 单人名字符串也接受"带 canonical_title 的 set_roles"，只按行生效。不带标题的整体 set_roles 仍然拒绝。
   - 这 5 行的 roles_source 记成 title_override，写进 maestro_composite_roles.csv（这个文件现在只有 " / " 字符串）。
   - composer_map_maestro.csv 的 n_rows 按上表变化；覆盖率不变（100%）。
3. stage2_work_alignment.py：单人名字符串如果在 maestro_composite_roles.csv 里有按标题的角色，就用那个 composer_main。row_type 要给一个值，建议新值 composer_corrected，免得混进改编行或基于他人主题的新作品的统计。
4. overrides/work_overrides.csv（要你授权）：前 4 行现在是 reject，按 (canonical_composer, canonical_title) 匹配，改了作曲家也照样生效。要让它们配上作品，得把 reject 改成 use_work_gid（你指定 gid），或删掉让自动规则去配（自动配上的照样要过所有检查）。第 5 行 use_work_gid 不用动。

要重跑的：
- 先备份：阶段 1 的脚本、composer_overrides.csv、out/stage1_composer/ 全部（建议 archive/out_stage1d_r4/，名字开工时确认）；阶段 2 的三个脚本、work_overrides.csv、out/stage2_work/ 全部（archive/stage2_r6/）。
- 阶段 1 先用 --overrides、--out-dir 做测试运行，逐个比较输出：IMSLP、GiantMIDI 的输出应该逐字节相同；MAESTRO 只有上表 6 个人名的 n_rows 和 maestro_composite_roles.csv 多出 5 行。不符合就停下。
- 正式重跑阶段 1，再改 PREVIOUS_MAP 重跑阶段 2。
- 两个脚本的指纹都会变，阶段 2 要加单元测试；CLAUDE.md 第 4、8、10 节和 README 要更新。

估计：改动集中在两个函数，十几行代码，但碰了阶段 1 已经冻结的脚本，风险在于测试运行的逐字节比较必须全部通过。

### 3.3 方案 (b)：不改，作为已知错误写明
- 不改代码、不改 overrides、不重跑。
- 总表里这 6 位作曲家的 MAESTRO 行数和真实值最多差 2 行（上表）；作曲家集合、国籍、生卒年都不受影响。
- 总表报告里列出这 5 行；稿子里写一句："MAESTRO 中有 5 行（0.39%）的作曲家标注有误（例如 Chopin 名下的 Beethoven "Eroica" 变奏曲），本文未改正，作品层把其中 4 行留为未匹配。"
- 以后真要做"按行指定"的办法时（CLAUDE.md 第 10 节留到以后的第二件事），可以和 (a) 一起做。

不动手，等你选。

---

## 4. 总表的设计建议

### 4.1 形式
建议两层：
1. **每个来源的作曲家表**：就是现在的 out/stage1_composer/composer_map_*.csv，不重复生成。
2. **一张按 mb_gid 的总表** out/stage3_composer/composer_master.csv：一个 MB 作曲家一行（现在是 7,930 行）。会议稿里的作曲家数、国籍分布、年代分布都从这张表来。

另外两个文件（文件名开工时确认）：
- composer_master_report.md：覆盖率、分层、没进总表的原因、已知问题。
- composer_not_in_master.csv：没进总表的 key（alias_unverified、ambiguous_unresolved、unmatched 等），每个 key 一行，带来源和行数，方便以后查。

### 4.2 列
MB 来的（每个值都只来自 MB，没有就空，不用来源的值兜底）：
- mb_gid、mb_name_latin、mb_name、mb_sort_name
- mb_birth_year、mb_death_year（整数字符串）、mb_ended（yes / no）
- mb_area、mb_area_type、mb_area_ended（yes / no）、mb_area_country（上溯后的国家，area 本身是国家就是它自己）
- mb_birth_place、mb_birth_country（出生地上溯后的国家）
- 国籍近似列：等你在第 6 节选了再定名字和取值；如果选了"有兜底"的方案，要带一列 nationality_origin（mb_area、mb_area_parent、mb_birth_place 或空）。

来源来的（每个来源一组列，列名带来源后缀）：
- in_imslp、n_rows_imslp、src_keys_imslp（多个 key 用 "; " 连起来）、method_imslp、confidence_imslp
- in_maestro、n_rows_maestro（作为 composer_main 的行数）、n_rows_maestro_arranger、method_maestro
- in_giantmidi、n_rows_giantmidi、src_keys_giantmidi、method_giantmidi、confidence_giantmidi
- GiantMIDI 原样保留：src_nationality_giantmidi、src_birth_giantmidi、src_death_giantmidi（"unknown" 原样写）
- IMSLP 原样保留：src_year_first_min_imslp、src_year_first_max_imslp
- any_year_conflict：任何一个来源的匹配带 _year_conflict 就是 yes

不建议加跨来源的"总行数"列：IMSLP 一行是一份乐谱、GiantMIDI 一行是一首曲子且每人最多 200 行、MAESTRO 一行是一次演奏，加起来没有意义。见问题 1。

### 4.3 来源标记
总表里的标准列都只来自 MB，所以 origin 都是 mb，空的就是空，不需要逐值写 origin 列；例外是国籍如果选了有兜底的方案，要加 nationality_origin。来源自己的值（GiantMIDI 的国籍、生卒年，IMSLP 的年份）一律放在带来源后缀的 src_ 列里，和 MB 的值并排，以后"打擂台"直接比。

### 4.4 年份
所有年份列写成整数字符串（"1810"，不是 "1810.0"）。脚本里用 dtype=str 读写，写出前对年份列断言只含 0 到 4 位数字或空，写出后随机打开 10 行核对，结果写进报告。

### 4.5 怎么遵守硬性规则第 4 条（不用 pd.concat 合并来源表）
- 不把三张来源表上下拼成一张。每个来源各自按 mb_gid 汇总（groupby），得到"一个 gid 一行"的小表，列名都带来源后缀。
- 先从三个来源的 usable 行取出 gid 的集合，去库里每个 gid 查一次 MB 属性，得到 MB 部分。
- 再用 merge 把三个来源的小表按 mb_gid 左连接到 MB 部分上，指定 validate="one_to_one"。每个来源的列只来自那个来源，不会被别的来源的值盖掉。
- 断言：gid 唯一；每个来源的 n_rows 合计等于第 1.3 节的 usable 行数（IMSLP 25,969、MAESTRO 1,276、GiantMIDI 125,674）；MAESTRO 改编行合计 47（48 行减去没有 gid 的 Myra Hess 1 行）。

### 4.6 进总表的条件
- 只用 usable_for_corpus = yes（CLAUDE.md 第 8 节）。year_conflict 的仍然进，带 any_year_conflict 标记。
- alias_unverified 不进（第 8 节），见第 7 节。

---

## 5. 覆盖率怎么报

### 5.1 行加权（排除项不计入分母）
主口径建议用 usable = yes（就是总表实际用的），同时给 high 的数字（第 1.3 节）。

### 5.2 按作曲家 n_rows 分层（usable 口径；括号里是 high 口径的行加权）

| 来源 | 分层 | key 数 | 行数 | usable 的 key | usable 的行（high） |
|---|---|---|---|---|---|
| IMSLP | 1 行 | 5,347 | 5,347 | 971（18.16%） | 18.16%（18.05%） |
| IMSLP | 2 到 9 行 | 3,992 | 14,750 | 1,301（32.59%） | 35.11%（34.96%） |
| IMSLP | 10 到 99 行 | 1,109 | 27,357 | 609（54.91%） | 58.46%（58.33%） |
| IMSLP | 100 行以上 | 37 | 6,371 | 25（67.57%） | 60.07%（60.07%） |
| GiantMIDI | 1 行 | 11,986 | 11,986 | 1,660（13.85%） | 13.85%（13.82%） |
| GiantMIDI | 2 到 9 行 | 10,931 | 41,924 | 3,463（31.68%） | 35.60%（35.55%） |
| GiantMIDI | 10 到 99 行 | 4,176 | 113,558 | 2,537（60.75%） | 66.32%（66.22%） |
| GiantMIDI | 100 行以上 | 293 | 45,146 | 218（74.40%） | 74.82%（74.82%） |
| MAESTRO | 各层 | 44 | 1,276 | 全部 | 100% |

### 5.3 没进总表的原因

| 原因 | IMSLP | GiantMIDI |
|---|---|---|
| **no_artist（MB 里根本没有这个名字）** | **6,881 个 key，25,178 行** | **17,149 个 key，75,178 行** |
| artist_without_works（同名的人在 MB 里没有作品，不自动采用） | 588 个，2,360 行 | 2,003 个，10,160 行 |
| name_mismatch_candidate（只差标点的候选，不自动采用） | 62 个，157 行 | 164 个，566 行 |
| ambiguous_unresolved（候选是不同的人） | 24 个，61 行 | 85 个，513 行 |
| alias_unverified | 24 个，100 行 | 107 个，523 行 |
| 合计 | 7,579 个，27,856 行 | 19,508 个，86,940 行 |

MAESTRO 是 0。稿子里可以写：没配上的行里，IMSLP 有 25,178/27,856（90.4%）、GiantMIDI 有 75,178/86,940（86.5%）是 MB 里根本没有这个人，主要是长尾作曲家，不是匹配规则漏掉的。

---

## 6. 国籍怎么近似（只给方案，不替你选）

MB 的 artist 没有国籍字段。可用的是 area（artist.area）和出生地（artist.begin_area）。[未核对] MB 的编辑规范把 area 说成"和这个艺人最主要相关的地区"，不是法律意义的国籍；这句是凭记忆，写进稿子前要查 MB 的文档原文。

按行的覆盖率（分母是 usable 的行；括号里是 key）：

| 方案 | IMSLP | MAESTRO | GiantMIDI | 说明 |
|---|---|---|---|---|
| 1. mb_area 原样 | 96.15%（92.98%） | 100% | 97.04%（91.89%） | 有少数城市、行政区、"Europe"、England、Flanders，不全是国家 |
| 2. mb_area 上溯到国家 | 96.08%（92.91%） | 100% | 97.00%（91.83%） | 全是国家；England 变成 United Kingdom，Flanders 变成 Belgium；Europe 变空；Soviet Union 等原样 |
| 3. 出生地上溯到国家 | 86.55%（80.83%） | 100% | 88.16%（75.08%） | 是今天的国界：Liszt 变 Austria，Moszkowski 变 Poland；和 area 不一致的 IMSLP 4,119 行、MAESTRO 154 行、GiantMIDI 15,131 行 |
| 4. 方案 2 为主，空的用方案 3 补 | 97.25%（94.53%） | 100% | 97.82%（93.77%） | 一列里混了两种含义，要带 nationality_origin |
| 5. 两列都给（方案 2 和方案 3 各一列），稿子里只用其中一列 | 同上各自 | | | 表最全，稿子用哪列仍要定 |

稿子里的局限说明，草稿（按方案 2 写的；你选别的方案我再改）：

中文："MusicBrainz 没有国籍字段。本文用 MusicBrainz 中作曲家的关联地区（area）近似国籍，地区为城市或行政区时取其所属国家。该字段不等同于法律或文化意义上的国籍，也可能与出生地不同（例如 Liszt 的地区是 Hungary，而其出生地 Raiding 今属 Austria），部分作曲家的地区是已不存在的国家（如 Soviet Union）。"

English: "MusicBrainz does not record nationality. We approximate it with the area associated with each composer in MusicBrainz, mapping cities and subdivisions to the country that contains them. This is not nationality in a legal or cultural sense and may differ from the place of birth (e.g. Liszt's area is Hungary, while his birthplace, Raiding, is in present-day Austria); some composers are assigned to countries that no longer exist (e.g. the Soviet Union)."

---

## 7. alias_unverified 不进总表

- IMSLP：24 个 key，100 行。
- GiantMIDI：107 个 key，523 行。
- MAESTRO：0。

它们的 mb_ 列在 composer_map 里保留，但不进总表，列在 composer_not_in_master.csv 里，原因写 alias_unverified。用户在作曲家层复核里用 accept 确认以后（confidence = manual），下次生成总表就会进。

---

## 8. Brahms "Intermezzos Op. 119" 的 accept：执行步骤（这次不写入）

现状 [已核对]：needs_review，review_reason = source_label_conflict（genre_check = mismatch：标题读到 intermezzo，作品名 "Klavierstücke, op. 119" 里没有），match_method = exact_catalog_dedup，自动选的是 e7aa2f0b-ebba-4809-98e2-253b5882cda1。作品本身没配错。

步骤：
1. 你授权改 overrides/work_overrides.csv。
2. 备份到 archive/stage2_r6/：stage2_title_parser.py、stage2_work_alignment.py、stage2_acceptance_report.py、CLAUDE.md、overrides/work_overrides.csv、out/stage2_work/ 的 11 个文件，共 16 个，逐个 cmp。
3. 在 work_overrides.csv 末尾追加一行。文件是 UTF-8 带 BOM、CRLF 换行、7 列，追加时保持一样：
   `MAESTRO,Johannes Brahms,Intermezzos Op. 119,accept,e7aa2f0b-ebba-4809-98e2-253b5882cda1,[sure] Klavierstücke op. 119 contains the intermezzos; genre word not in the work name,`
   （note 的措辞你定；最后的 is_arrangement 空着。）写完核对：前 189 行（表头加 188 条）逐字节不变，数据行变成 189 条。
4. 把 stage2_work_alignment.py 开头的 PREVIOUS_MAP 改成 archive/stage2_r6/work_map_maestro.csv。这会让这个脚本的指纹从 db3d7dbf 变成新的值，重跑后在摘要开头核对。
5. 运行 python stage2_work_alignment.py。
6. 预期变化：
   - work_overrides_log.csv：189 条，全部 applied，n_combos 都是 1。这一条带了 mb_work_gid，如果当次自动结果不是 e7aa2f0b，会记 not_applied（脚本现有的保护）。
   - 自动接受 667 个组合（1,033 行）不变；override 决定 188 → 189 个组合（242 → 243 行）；needs_review 1 → 0。
   - match_method：exact_catalog_dedup 229 → 228，新增 override_accept 1，其他不变。
   - 这一行的 mb_work_gid 仍是 e7aa2f0b，confidence 变成 manual。
   - 体裁检查：范围内命中 1 → 0；"自动结果会命中、已由 override 决定"的 15 → 16。
   - 七项必须为 0 的检查仍然都是 0。
   - 摘要第 0 节和第六次运行比：只有这一个组合变了。
   - work_acceptance_sample_maestro.csv 会重新抽，照旧不需要填；stage2_acceptance_report.py 不用重跑（它只管第四次运行）。
7. 更新 CLAUDE.md（第 4 节备份清单和 PREVIOUS_MAP、第 10 节第七次运行和新指纹）、README.md、reorg_progress.md。

如果你选了第 3 节的方案 (a)，建议两件事合在同一次备份和重跑里做，只做一个 archive/stage2_r6/。

---

## 9. 不在这次范围里的
- IMSLP 和 GiantMIDI 的作品层不碰。
- 作曲家层复核队列（composer_review_queue.csv）没有处理；它的结果变了，总表要重新生成。
- 总表还没有生成，没有改任何现有文件。

---

## 10. 等你拍板的问题

1. **总表的形式和文件**
   - 建议：按第 4.1 节，现有的三张 composer_map 当来源表，加一张按 mb_gid 一行的 composer_master.csv、一份 composer_master_report.md、一份 composer_not_in_master.csv；不加跨来源的总行数列。
   - 理由：会议稿要的是"多少位作曲家、各自的国籍和年代"，按 gid 一行最直接；三个来源的一行含义不同，加总会误导。

2. **国籍用哪一列**（第 6 节）
   - 按你的要求不替你选。只提一点：不管选哪个，方案 2 和方案 3 的值都可以先在总表里各给一列，选择只影响稿子里用哪一列。

3. **非国家的 area 和已不存在的国家**
   - 建议：mb_area 原样保留；另给 mb_area_country（上溯结果）和 mb_area_ended（yes / no）。Soviet Union、Czechoslovakia、East Germany（合计 IMSLP 203 行、GiantMIDI 583 行）不改成今天的国家。
   - 理由：改成今天的国家是我们自己的判断，MB 没有给；而且这几位多数确实在那个国家时期活动。England 并到 United Kingdom 会丢掉一点信息，所以原样列也留着。

4. **卒年为空的人**
   - 建议：加 mb_ended 列；稿子里 ended = true 而卒年为空的写"已故，年份不详"（IMSLP 25 个 key、GiantMIDI 291 个），不推断年份。
   - 理由：MB 本身区分了"已故但没有日期"和"没有结束标记"，生于 1900 年以前而卒年为空的 78 个 key 全部是 ended = true，标记是可信的。

5. **MAESTRO 标错的 5 行：(a) 还是 (b)**（第 3 节）
   - 建议：会议版先用 (b)，(a) 留到和"按行指定作品"一起做。
   - 理由：只有 5/1,276 行，作曲家集合、国籍、生卒年都不变，行数最多差 2；(a) 要改阶段 1 已冻结的脚本并重跑两个阶段。
   - 如果选 (a)：Valse-Caprice 一行按你定的角色原则，建议 composer_main = Franz Liszt、arranger 空、note 写"based on Schubert waltzes"（基于他人素材的新作品），而不是 Schubert 加改编者 Liszt。前 4 行的 work override 是改成 use_work_gid 还是删掉让自动规则配，也要你定。

6. **改编者进不进总表**
   - 建议：总表只收作为作曲家（composer_main）出现的人；改编行数作为一列 n_rows_maestro_arranger 挂在已有的作曲家行上。只当改编者的 4 位（Pletnev 6 行、Petri 2 行、Cziffra 1 行、Gryaznov 1 行）和没有 gid 的 Myra Hess 列在报告里，不进总表。
   - 理由：这是作曲家总表，只当改编者的人放进来会让"作曲家数"多 4 个。

7. **一个 gid 对应几个 key 的 9 组**（第 2.6 节）
   - 建议：总表照样合并成一行，src_keys 列把几个 key 都列出来；报告里列出全部 9 组。其中可疑的 2 组（Höller Georg / Karl、Legrant Guillaume / Johannes，合计 17 行）留给作曲家层复核，用 composer override 处理，这次不改。
   - 理由：影响很小（几行到十几行），而且改要走作曲家层的 overrides 和重跑，不是总表该做的事。

8. **Brahms 那条 accept 什么时候做**（第 8 节）
   - 建议：如果第 5 题选 (b)，就单独做，马上可以做；选 (a) 就和 (a) 合在一次备份和重跑里。
   - 理由：它和总表无关（总表是作曲家层），只是把 MAESTRO 作品层的核对队列清零；合在一起做可以少一次备份和一次指纹变化。
