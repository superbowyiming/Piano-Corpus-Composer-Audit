# 阶段 3 作曲家总表（r3 对照表）

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留。这份总表用阶段 3 现有的规则（stage3_composer_master.py）重跑，来源和旧总表相同：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）。旧总表 out/stage3_composer/ 没有改动。

- 脚本：stage3_composer_master_r3.py，SHA-256 前 8 位 **f5bc2ee0**；运行时间 2026-11-19 20:12:30 到 20:12:35。
- 输出：out/stage3_composer_r3/composer_master.csv（8,368 行，一个 MB 作曲家一行，列和旧总表相同）、composer_not_in_master.csv、本报告。
- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map，不另存对照表）；MAESTRO 是现有的 composer_map_maestro.csv。
- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 0f822980。
- 国籍的判断照抄 stage3_composer_master.py 的 main()（那一段没法导入），所以有下面第 0 节的自检：新旧都有的作曲家，MB 的列逐个相同。
- link_type 'part of'（area→area）按名字查到唯一的 id 356。数据库只做 SELECT 查询，用完关闭（沿用旧脚本的 fetch_mb）。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 复核修正表：5 个 key 都在 IMSLP r3 对照表里；reject 的 3 行现在是 r3 接受、配到所写的 gid；accept 的 2 行现在 r3 不接受、r2 接受过且配到所写的 gid | 通过 |
| 套用后 usable（key、行）和预期相同 | IMSLP 3,101、26,992；复现表 8,192、127,559；人工核对表 1,626（第 1 节） |
| 旧对照表 usable 的 key 在新输入里仍 usable，gid 相同 | IMSLP 2,906 个；MAESTRO 44 个；GiantMIDI 7,878 个 |
| 同一个 gid 在不同来源里的名字（mb_name_latin、mb_name、mb_sort_name）相同，且和库里一致 | 相同 |
| 对照表里的生卒年、mb_area、mb_birth_place 和库里一致 | 一致 |
| 新旧都有的 7,930 位作曲家，MB 的 14 列（国籍、area、生卒年等） | 逐个相同 |
| 新旧都有、没有新 key 的 7,930 位作曲家，全部 34 列 | 逐个相同 |
| 新旧都有的作曲家，MAESTRO 的列（in_maestro、n_rows_maestro、method_maestro） | 逐个相同 |
| n_rows 合计 | IMSLP 26,992、MAESTRO 1,276、GiantMIDI 127,559 |
| MAESTRO 有 gid 的改编行 | 47 |
| 年份列只有整数或空；src_birth_giantmidi、src_death_giantmidi 只有整数或 unknown | 通过 |

## 1. 复核修正表和覆盖率（步骤 A）

复核修正表按用户给的内容一字不改。其中 4 行 evidence 网址里有没加引号的英文逗号，标准 CSV 读成 7 列；stage1_r3_review.py 把第 6 列以后拼回 evidence（key 有引号，source、mb_gid、action、reason 里没有英文逗号，已检查）。

| 来源 | key | 行数 | action | gid | 套用前 | 套用后 |
|---|---|---|---|---|---|---|
| IMSLP | Müller, Carl Friedrich | 2 | reject | e95853aa | r3 接受（r2_rule2，Carl Müller 1818-1894） | 没配上（method = r3_review_reject） |
| IMSLP | Stith, David Joseph | 6 | reject | 6bf3cbbf | r3 接受（r2_rule2，DM Stith 1980-） | 没配上（method = r3_review_reject） |
| IMSLP | Teixeira, Antonio Borges | 1 | reject | 587f2c1e | r3 接受（r2_rule2，António Teixeira 1707-） | 没配上（method = r3_review_reject） |
| IMSLP | Szopski, Felicjan | 6 | accept | ceadbf8f | r3 不接受（unmatched），r2 接受（r2_rule1，Felicjan Szopski 1865-1939） | usable（method = r3_review_accept，confidence = manual） |
| IMSLP | Droste-Hülshoff, Annette von | 1 | accept | 7dcbc492 | r3 不接受（unmatched），r2 接受（r2_rule1，Annette von Droste-Hülshoff 1797-1848） | usable（method = r3_review_accept，confidence = manual） |

accept 的 key 用 r2 对照表里那一行（同一个 gid）的 mb_ 列；confidence 记 manual，沿用阶段 1 人工决定的记法。

| 来源 | r3 usable key | r3 usable 行 | 套用后 usable key | 套用后 usable 行 | 套用后 key 覆盖率（排除非人名） | 套用后行覆盖率（排除非人名） |
|---|---|---|---|---|---|---|
| IMSLP | 3,102 | 26,994 | 3,101 | 26,992 | 3,101/10,485（29.58%） | 26,992/53,825（50.15%） |
| GiantMIDI 候选表（2026 年复现） | 8,192 | 127,559 | 8,192 | 127,559 | 8,192/27,386（29.91%） | 127,559/212,614（60.00%） |
| GiantMIDI 作者人工核对的作曲家表 | 1,626 | （无行数） | 1,626 | （无行数） | 1,626/2,783（58.43%） |  |

人工核对表不进这份总表（旧总表也没有它），它的结果用在 out/bias_chapter/nationality_comparison_r3.md。

## 2. 新旧总表的作曲家数

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 作曲家（mb_gid） | 7,930 | 8,368 | +438 |
| 其中在 IMSLP | 2,903 | 3,098 | +195 |
| 其中在 MAESTRO | 44 | 44 | +0 |
| 其中在 GiantMIDI | 7,872 | 8,186 | +314 |
| IMSLP 的 n_rows 合计 | 25,969 | 26,992 | +1,023 |
| MAESTRO 的 n_rows 合计 | 1,276 | 1,276 | +0 |
| GiantMIDI 的 n_rows 合计 | 125,674 | 127,559 | +1,885 |
| nationality_approx 有值的作曲家 | 7,280（91.80%） | 7,669（91.65%） | +389 |

- 新总表比旧总表多 **438** 位作曲家（第 3 节），少 **0** 位（第 4 节）。
- 旧总表已有的作曲家，这次没有一位多了 IMSLP 或复现表的 key：新 usable 的 key 配到的都是旧总表没有的作曲家（第 3.1 节），所以旧总表的 7,930 行在新总表里逐列不变（第 0 节）。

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

没有。旧总表的 7,930 位全部在新总表里（旧对照表 usable 的 key 在新输入里全部仍 usable、gid 相同，见第 0 节）。

## 5. nationality_approx：上溯到国家的、area 是 Europe 留空的

规则和旧总表相同：area 是城市（City、Municipality）或保留的 9 个以外的 Subdivision 的，上溯到最近的 Country（标记 city_to_country、subdivision_to_country）；area 是没有类型的 Europe 的，上溯不到国家，留空（标记 no_country）。

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 城市上溯到国家（city_to_country） | 66 | 81 | +15 |
| 行政区上溯到国家（subdivision_to_country） | 12 | 14 | +2 |
| 上溯到国家，合计 | 78 | 95 | +17 |
| area 是 Europe，留空（no_country） | 5 | 5 | +0 |
| 保留的 9 个 Subdivision（subdivision） | 239 | 243 | +4 |
| 已不存在的国家（historical_state） | 40 | 44 | +4 |

核对："nationality_approx 和 mb_area 不同、且不为空" 的人数等于上溯的合计；"不同、且为空" 的都是 Europe，人数等于 no_country（新旧两版都核对过）。

上溯的 Subdivision：旧总表 12 个（Baden-Württemberg、Georgia、Lancashire、Louisiana、Michigan、Missouri、Napoli、New Jersey、New York、Orkney Islands、Pennsylvania、Verona）；新总表 14 个，新多出 Cornwall、İstanbul。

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
| IMSLP | 新 | 3,101/10,485（29.58%） | 2,865/10,485（27.32%） | 25,826/53,825（47.98%） |
| MAESTRO | 旧 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| MAESTRO | 新 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 旧 | 7,878/27,386（28.77%） | 7,234/27,386（26.41%） | 121,898/212,614（57.33%） |
| GiantMIDI | 新 | 8,192/27,386（29.91%） | 7,527/27,386（27.48%） | 123,674/212,614（58.17%） |

## 7. 没进总表的 key 的原因（和旧版比）

| 原因 | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI（旧 → 新） |
|---|---|---|---|
| no_artist | 6,881 个、25,178 行 → 6,851 个、25,020 行 |  | 17,149 个、75,178 行 → 17,110 个、74,783 行 |
| artist_without_works | 588 个、2,360 行 → 420 个、1,486 行 |  | 2,003 个、10,160 行 → 1,730 个、8,674 行 |
| name_mismatch_candidate | 62 个、157 行 → 62 个、157 行 |  | 164 个、566 行 → 164 个、566 行 |
| ambiguous_unresolved | 24 个、61 行 → 24 个、61 行 |  | 85 个、513 行 → 85 个、513 行 |
| alias_unverified | 24 个、100 行 → 24 个、100 行 |  | 107 个、523 行 → 105 个、519 行 |
| r3_review_reject | 0 个、0 行 → 3 个、9 行 |  |  |
| excluded_non_person | 7 个、378 行 → 7 个、378 行 |  | 41 个、942 行 → 41 个、942 行 |

r3 新接受的 key 原来都在 no_artist、artist_without_works 等类别里，所以这些类别变少；r3_review_reject 是复核修正表 reject 的 3 个。

## 8. 写出后随机抽 10 行核对年份

重新读入写出的 composer_master.csv，随机种子 20261119。全表的年份列都检查过，没有小数点。

| 行号 | mb_name_latin | mb_birth_year | mb_death_year | src_year_first_min_imslp | src_year_first_max_imslp | src_birth_giantmidi | src_death_giantmidi | nationality_approx |
|---|---|---|---|---|---|---|---|---|
| 340 | Frederick Ayres | 1876 | 1926 | 1910 | 1916 | 1876 | 1926 | United States |
| 826 | Albrecht Blumenstengel | 1835 | 1895 |  |  | unknown | unknown | Germany |
| 905 | Alexander Borodin | 1833 | 1887 | 1880 | 1885 | unknown | unknown | Russia |
| 2988 | Benjamin Godard | 1849 | 1895 | 1873 | 1899 | 1849 | 1895 | France |
| 3553 | Hermine L. Hoen | 1853 | 1921 |  |  | unknown | unknown | United States |
| 4162 | Antonio Kowatsch | 1993 |  |  |  | unknown | unknown | Germany |
| 4504 | Liza Lehmann | 1862 | 1918 | 1908 | 1908 | 1862 | 1918 | United Kingdom |
| 5932 | Octávio Pinto | 1890 | 1950 | 1934 | 1934 | 1890 | 1950 | Brazil |
| 7270 | Maurice Strakosch | 1825 | 1887 | 1840 | 1882 | unknown | unknown | Hungary |
| 7882 | Johann Jakob Walther | 1650 | 1704 |  |  | unknown | unknown | Germany |

