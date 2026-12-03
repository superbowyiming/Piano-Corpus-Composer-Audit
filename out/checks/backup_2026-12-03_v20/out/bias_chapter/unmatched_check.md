# 作曲家层只读检查：没配上的作曲家和国籍

**服务于：用途 A（语料库偏差分析：会议论文，也是博士论文的语料库章节）。**

- 生成脚本：bias_unmatched_check.py，SHA-256 前 8 位 **98b2a895**（项目根目录，只读）。
- 生成日期：2026-11-17；运行耗时约 56 秒（写报告前）。
- 读的文件：out/stage1_composer/composer_map_imslp.csv、composer_map_giantmidi.csv，out/stage3_composer/composer_master.csv，raw/imslp_piano_solo.csv，raw/full_music_pieces.tsv，本地 MusicBrainz 库。
- 只写这一个文件。没有改任何匹配，没有采用任何候选；下面的候选都只是"可能"，没有人工核对过。
- 规范化用阶段 1 的同一个函数（stage1_composer_alignment.normalize 和 flip_comma_name，直接导入）；年份规则用阶段 1 的常量：GiantMIDI 相差不超过 1 年算一致；IMSLP 要求该作曲家每个 src_year_first 都落在 MB 生年 + 5 到卒年 + 10 之间（MB 卒年为空只看下限，生年为空只看上限）。
- 三档的定义：
  - 年份一致：两边至少有一对年份实际比过，而且都不冲突。
  - 年份冲突：比过，至少一个不符合上面的条件。
  - 没法比：来源没有年份，或 MB 没有任何年份，或两边的年份对不上同一项（例如来源只有生年、MB 只有卒年）。
  - 一个 key 有几个候选时，key 的档取最好的那个：年份一致 优先，其次 没法比，最后 年份冲突。
- 运行记录：
  - given_compatible tests: 8/8 passed
  - MB: composer link_type id 168; artists 3,032,671; aliases 551,073
  - A: MB pool artists 194,841, distinct strings 536,706
  - A IMSLP: 1,067 keys, 2,131 query strings, ratio pass 6s, 146 pairs >= 88
  - A GiantMIDI: 3,136 keys, 6,272 query strings, ratio pass 17s, 486 pairs >= 88
  - B IMSLP: 588 keys, 768 candidate rows
  - B GiantMIDI: 2003 keys, 2486 candidate rows

## A. 拼写：no_artist 的作曲家在 MB 里有没有名字相近的人

### A.0 范围和做法

| 来源 | no_artist 全部 key | no_artist 全部行 | 范围内 key（n_rows >= 5） | 范围内行 | 范围内行占 no_artist 全部行 | 范围内不含逗号的 key |
|---|---|---|---|---|---|---|
| IMSLP | 6,881 | 25,178 | 1,067 | 16,474 | 65.43% | 3 |
| GiantMIDI | 17,149 | 75,178 | 3,136 | 53,442 | 71.09% | 0 |

- MB 一侧：名下至少有一个 composer 关系作品、类型是 Person 或为空的 artist，共 194,841 个；比它们的 name、sort_name 和全部 alias（name 和 sort_name），规范化后去重 536,706 个字符串。
- 来源一侧：key 原样（"姓, 名"）和翻转后（"名 姓"）两种写法都比，取最高分。
- 第 1 类，整个名字很像：rapidfuzz 的 fuzz.ratio（不是 token_set_ratio）>= 88。
- 第 2 类，姓完全相同、名字是缩写或另一种写法：MB 一侧取含一个逗号的 sort_name 或 alias（"姓, 名"），规范化后的姓和来源 key 逗号前的部分完全相同，名字逐词比较。规则（脚本里的 given_compatible，8 条单元测试）：
  - 名字的词数最多差 1（多一个或少一个中间名）；
  - 第一个名字必须对应，其余的词按顺序对应；
  - 两个词"对应"指：完全相同；或一方只有首字母且和另一方开头相同（J 对 John）；或较短的一方至少 3 个字母、是另一方的开头（Johann 对 Johannes，Alex 对 Alexander）；
  - 句点、连字符、撇号当作空格，所以 "J.-B." 和 "J. B." 一样。
  - 读不到的另一种写法：完全不同的拼法（Pyotr 对 Peter、Wilhelm 对William）不算第 2 类，只能靠第 1 类的 ratio。
- 同一对（key, MB artist）两类都符合的，只算第 1 类。下表里一个 key 可以同时出现在两类（有第 1 类候选，也有另一个第 2 类候选）；"两类合计"按 key 去重，取所有候选里最好的档。
- 范围内不含逗号的 key 没法分出姓，只参加第 1 类。

### A.1 每个来源、每一类、每一档的 key 数和行数

**IMSLP**（范围内 1,067 个 key、16,474 行；百分比的分母是范围内）

| 类 | 档 | key | 占范围 key | 行 | 占范围行 |
|---|---|---|---|---|---|
| 第 1 类：整个名字很像 | 年份一致 | 21 | 1.97% | 213 | 1.29% |
| 第 1 类：整个名字很像 | 年份冲突 | 22 | 2.06% | 278 | 1.69% |
| 第 1 类：整个名字很像 | 没法比 | 61 | 5.72% | 867 | 5.26% |
| 第 1 类：整个名字很像 | 有候选的合计 | 104 | 9.75% | 1,358 | 8.24% |
| 第 2 类：姓相同、名字缩写或变体 | 年份一致 | 9 | 0.84% | 159 | 0.97% |
| 第 2 类：姓相同、名字缩写或变体 | 年份冲突 | 8 | 0.75% | 67 | 0.41% |
| 第 2 类：姓相同、名字缩写或变体 | 没法比 | 22 | 2.06% | 209 | 1.27% |
| 第 2 类：姓相同、名字缩写或变体 | 有候选的合计 | 39 | 3.66% | 435 | 2.64% |
| 两类合计（按 key 去重） | 年份一致 | 30 | 2.81% | 372 | 2.26% |
| 两类合计（按 key 去重） | 年份冲突 | 30 | 2.81% | 345 | 2.09% |
| 两类合计（按 key 去重） | 没法比 | 78 | 7.31% | 1,011 | 6.14% |
| 两类合计（按 key 去重） | 有候选的合计 | 138 | 12.93% | 1,728 | 10.49% |

- 年份一致的 30 个 key 里，有不止一个年份一致候选的 1 个（6 行），这些即使采用也要人工挑。
- 年份一致的 21 个 key（266 行）至少有一个一致候选的 MB 生年和卒年都有；其余 9 个只靠 MB 的一个年份。
- 候选对（key, MB artist）数：第 1 类 146，第 2 类 47。

**GiantMIDI**（范围内 3,136 个 key、53,442 行；百分比的分母是范围内）

| 类 | 档 | key | 占范围 key | 行 | 占范围行 |
|---|---|---|---|---|---|
| 第 1 类：整个名字很像 | 年份一致 | 12 | 0.38% | 236 | 0.44% |
| 第 1 类：整个名字很像 | 年份冲突 | 13 | 0.41% | 258 | 0.48% |
| 第 1 类：整个名字很像 | 没法比 | 299 | 9.53% | 4,697 | 8.79% |
| 第 1 类：整个名字很像 | 有候选的合计 | 324 | 10.33% | 5,191 | 9.71% |
| 第 2 类：姓相同、名字缩写或变体 | 年份一致 | 13 | 0.41% | 429 | 0.80% |
| 第 2 类：姓相同、名字缩写或变体 | 年份冲突 | 6 | 0.19% | 43 | 0.08% |
| 第 2 类：姓相同、名字缩写或变体 | 没法比 | 126 | 4.02% | 1,734 | 3.24% |
| 第 2 类：姓相同、名字缩写或变体 | 有候选的合计 | 145 | 4.62% | 2,206 | 4.13% |
| 两类合计（按 key 去重） | 年份一致 | 25 | 0.80% | 665 | 1.24% |
| 两类合计（按 key 去重） | 年份冲突 | 18 | 0.57% | 295 | 0.55% |
| 两类合计（按 key 去重） | 没法比 | 407 | 12.98% | 6,197 | 11.60% |
| 两类合计（按 key 去重） | 有候选的合计 | 450 | 14.35% | 7,157 | 13.39% |

- 年份一致的 25 个 key 里，有不止一个年份一致候选的 0 个（0 行），这些即使采用也要人工挑。
- 年份一致的 25 个 key（665 行）至少有一个一致候选的 MB 生年和卒年都有；其余 0 个只靠 MB 的一个年份。
- 候选对（key, MB artist）数：第 1 类 486，第 2 类 278。

### A.2 "年份一致"的 key，按行数列前 50

每个 key 只列一个候选：年份一致的候选里分数最高的（并列取 MB 作品数多的）。"一致候选数"大于 1 的要人工挑。类：1 = 整个名字很像，2 = 姓相同、名字缩写或变体。分数是 fuzz.ratio（规范化后，两种写法取最高）。"命中的 MB 字符串"是实际比上的那个字符串：第 1 类是规范化后的形式（可能是 alias，所以会和 MB 名字不一样），第 2 类是 MB 的"姓, 名"原文。"来源年份"：IMSLP 是该作曲家 src_year_first 的最小到最大，GiantMIDI 是自带的生卒年。

**IMSLP**（共 30 个）

| 来源 key | 行数 | 候选 MB 名字 | 命中的 MB 字符串 | gid | 来源年份 | MB 生卒 | 分数 | 类 | 一致候选数 | MB composer 作品数 |
|---|---|---|---|---|---|---|---|---|---|---|
| Johnson, Charles Leslie | 56 | Charles L. Johnson | Johnson, Charles L. | 66853767-ea12-492f-ae7a-32cadf020dc3 | 1899-1916 | 1876-1950 | 85.7 | 2 | 1 | 3 |
| Hellemans, Thomas | 49 | Thomas Hellman | hellman, thomas | 57927608-3e86-455c-a589-044c11c4e2f2 | 2004-2021 | 1975- | 94.0 | 1 | 1 | 1 |
| Mayerl, Billy Joseph | 48 | Billy Mayerl | Mayerl, Billy | 91b9ead1-d35c-4f78-9934-922d23aecd72 | 1919-1956 | 1902-1959 | 78.8 | 2 | 1 | 104 |
| Kram, Richard | 16 | Kruza Richárd | kruza, richard | b637b4bc-b34d-4f22-8be8-2544e92b9d02 | 1976-2015 | 1939-2020 | 89.0 | 1 | 1 | 1 |
| Pacheco, John Manuel | 14 | Johnny Pacheco | Pacheco, Johnny | 13f53407-3b0f-426b-8ca9-935456362412 | 1998-2020 | 1935-2021 | 80.0 | 2 | 1 | 9 |
| Westendorf, Thomas Payne | 14 | Thomas P. Westendorf | westendorf, thomas p. | 4d670623-b10c-416f-88c0-5571de32bad6 | 1880-1884 | 1848-1923 | 89.0 | 1 | 1 | 2 |
| Köhne, Michael | 12 | Michael Krohn | krohn, michael | b9473974-92c7-4cba-adc9-8790a7e55b20 | 2008-2026 | 1959- | 93.0 | 1 | 1 | 1 |
| Brambach, Carl Joseph | 11 | Caspar Joseph Brambach | brambach, caspar joseph | 9d312c87-9479-45e5-8c28-3c1e23039a6c | 1858-1888 | 1833-1902 | 91.0 | 1 | 1 | 1 |
| Chevalet, Albert | 10 | Albert Chevalier | chevalier, albert | ef2852b5-0cdb-418d-8c94-fcb1bd074658 | 1872-1879 | 1861-1923 | 91.0 | 1 | 1 | 4 |
| King, Robert A. | 9 | Robert King | king, robert a.k. | 9878e26c-d0d3-4907-8a0a-f857768e1d32 | 1919-1919 | 1862-1932 | 94.0 | 1 | 1 | 6 |
| Tucker, Henry L. | 9 | Henry Tucker | tucker, henry | 3159e38d-229a-4164-b99b-ce5033ff66e6 | 1851-1860 | 1826-1882 | 90.0 | 1 | 1 | 3 |
| Claypoole, Edward B. | 8 | Edward Claypoole | claypoole, edward | 5398443f-6076-4630-a96e-607863360d06 | 1916-1924 | 1883-1952 | 92.0 | 1 | 1 | 1 |
| Feng, H.J. | 8 | 馮會元 | Feng, Huiyuan | c6384e44-26dd-4c8e-8874-61bac9f87da7 | 2019-2024 | 1994- | 60.9 | 2 | 1 | 23 |
| Kaufman, Mel B. | 8 | Melville Kaufman | kaufman, mel. b. | 8f861307-2973-4af4-a6ac-6e9ae86406bb | 1914-1918 | 1879-1932 | 97.0 | 1 | 1 | 1 |
| Silva, Benedicto Raymundo da | 8 | Buddy DeSylva | Silva, B da | 37c16e49-0d6f-4fdd-bdd6-63e99607a831 | 1904-1916 | 1895-1950 | 56.4 | 2 | 1 | 16 |
| Alwens, Charles | 7 | Charles Dawes | dawes, charles | 831fd885-7564-4389-9ae1-79d86c2df135 | 1870-1883 | 1865-1951 | 90.0 | 1 | 1 | 5 |
| Elorduy, Ernesto Medina | 7 | Ernesto Elorduy | Elorduy, Ernesto | c23c9b96-3ed3-4fe8-901f-9aa9d0234dd4 | 1890-1903 | 1855-1913 | 82.1 | 2 | 1 | 4 |
| Junck, Christian | 7 | Christian Juncker | juncker, christian | 85d41e63-dbfc-4490-babf-0108b892258b | 2010-2013 | 1975- | 94.0 | 1 | 1 | 1 |
| Pasquil, Justin | 7 | Justin Paul | paul, justin | 1550d91e-6b59-4790-aa61-56097bf2876e | 1998-2023 | 1985- | 89.0 | 1 | 1 | 7 |
| Anderson, Ezra | 6 | Ray Anderson | anderson, ray | 3c3b67ae-8260-438d-9daf-c6300858e9e5 | 2018-2021 | 1952- | 89.0 | 1 | 1 | 73 |
| Bainton, Edgar Leslie | 6 | Edgar Bainton | Bainton, Edgar | 15970f86-b7ba-498a-9958-70f1b3d735bf | 1912-1924 | 1880-1956 | 80.0 | 2 | 1 | 56 |
| Carter, Russel Kelso | 6 | Russell Kelso Carter | carter, russell kelso | c8af76c4-7db4-4537-b8c7-930a689bc129 | 1872-1882 | 1849-1928 | 98.0 | 1 | 1 | 1 |
| Costa, Marius | 6 | Marius Coste | coste, marius | b5079d9d-e806-4918-8550-3d8bc734718e | 1903-1906 | -1960 | 92.0 | 1 | 2 | 2 |
| Haslinger, Carl | 6 | Carl Linger | linger, carl | 8c9761a6-11f1-476c-8e35-96ae89ebff7c | 1835-1853 | 1810-1862 | 89.0 | 1 | 1 | 2 |
| Moret, Ernest | 6 | Victor Ernest Moret | Moret, Ernest Victor | f1685da1-52d3-4d0b-a806-a10e5d90f61f | 1902-1909 | 1871-1949 | 78.8 | 2 | 1 | 3 |
| Noll, Jürgen | 6 | Jürgen Golle | golle, jurgen | cbcc1281-5890-4c2f-b857-bbe3ee1587da | 2013-2013 | 1942- | 88.0 | 1 | 1 | 3 |
| Stith, David Joseph | 6 | DM Stith | Stith, David | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | 1989-2020 | 1980- | 77.4 | 2 | 1 | 1 |
| Zinck, Hartenack Otto Conrad | 6 | Hardenack Otto Conrad Zinck | hardenack otto conrad zinck | d4b80a22-8793-4052-b287-dc074afe9179 | 1783-1785 | 1746-1832 | 96.0 | 1 | 1 | 2 |
| Ilyinsky, Aleksandr | 5 | Александр Ильинский | ilyinsky, alexander | c933cefd-0448-4b4f-a418-e8238ce28724 | 1898-1906 | 1859-1920 | 89.0 | 1 | 1 | 10 |
| Morris, Trevor M. | 5 | Trevor Morris | morris, trevor | b8634d0b-e1f8-4671-9ed9-21e9a03973ed | 2011-2011 | 1970- | 90.0 | 1 | 1 | 766 |

**GiantMIDI**（共 25 个）

| 来源 key | 行数 | 候选 MB 名字 | 命中的 MB 字符串 | gid | 来源年份 | MB 生卒 | 分数 | 类 | 一致候选数 | MB composer 作品数 |
|---|---|---|---|---|---|---|---|---|---|---|
| Drdla, František Alois | 105 | František Drdla | Drdla, František | 04616df7-a1ed-4b51-a91f-a2c4875fab8c | 1868-1944 | 1868-1944 | 84.2 | 2 | 1 | 4 |
| Harris, Charles Kassell | 90 | Charles K. Harris | charles kassel harris | 7b2e4d46-874f-4fbf-911b-01ecd849f508 | 1867-1930 | 1867-1930 | 98.0 | 1 | 1 | 2 |
| Johnson, Charles Leslie | 79 | Charles L. Johnson | Johnson, Charles L. | 66853767-ea12-492f-ae7a-32cadf020dc3 | 1876-1950 | 1876-1950 | 85.7 | 2 | 1 | 3 |
| Ball, Ernest Roland | 59 | Ernest R. Ball | Ball, Ernest R. | 1fa2f756-833c-4367-b2b2-70f214da29b3 | 1878-1927 | 1878-1927 | 82.4 | 2 | 1 | 9 |
| Mayerl, Billy Joseph | 55 | Billy Mayerl | Mayerl, Billy | 91b9ead1-d35c-4f78-9934-922d23aecd72 | 1902-1959 | 1902-1959 | 78.8 | 2 | 1 | 104 |
| Pease, Alfred Humphries | 38 | Alfred Pease | Pease, Alfred | d7f0a7a2-c3db-42f9-9c99-566d452d7f12 | 1838-1882 | 1838-1882 | 72.2 | 2 | 1 | 2 |
| King, Robert A. | 30 | Robert King | king, robert a.k. | 9878e26c-d0d3-4907-8a0a-f857768e1d32 | 1862-1932 | 1862-1932 | 94.0 | 1 | 1 | 6 |
| Hill, Mildred | 25 | Mildred J. Hill | hill, mildred j. | 5c408175-db78-4dec-a779-524e9923e54b | 1859-1916 | 1859-1916 | 90.0 | 1 | 1 | 3 |
| Brambach, Carl Joseph | 23 | Caspar Joseph Brambach | brambach, caspar joseph | 9d312c87-9479-45e5-8c28-3c1e23039a6c | 1833-1902 | 1833-1902 | 91.0 | 1 | 1 | 1 |
| Kummer, Clare | 21 | Clare Beecher Kummer | Kummer, Clare Beecher | bf473ebd-f7f0-4067-9835-7687616ee2fe | 1873-1958 | 1873-1958 | 76.5 | 2 | 1 | 1 |
| Shaw, Geoffrey Turton | 17 | Geoffrey Shaw | Shaw, Geoffrey | 660ef68f-098c-4b44-a741-cb0980f844bc | 1879-1943 | 1879-1943 | 80.0 | 2 | 1 | 3 |
| Sloane, Alfred Baldwin | 14 | A. Baldwin Sloane | Sloane, A. Baldwin | 61e2954e-3b94-486a-8d3e-c8ea24e504ba | 1872-1925 | 1873-1925 | 85.0 | 2 | 1 | 4 |
| Bainton, Edgar Leslie | 13 | Edgar Bainton | Bainton, Edgar | 15970f86-b7ba-498a-9958-70f1b3d735bf | 1880-1956 | 1880-1956 | 80.0 | 2 | 1 | 56 |
| Ilyinsky, Aleksandr | 13 | Александр Ильинский | ilyinsky, alexander | c933cefd-0448-4b4f-a418-e8238ce28724 | 1859-1920 | 1859-1920 | 89.0 | 1 | 1 | 10 |
| Kaufman, Mel B. | 13 | Melville Kaufman | kaufman, mel. b. | 8f861307-2973-4af4-a6ac-6e9ae86406bb | 1879-1932 | 1879-1932 | 97.0 | 1 | 1 | 1 |
| Thiman, Eric | 10 | Eric H. Thiman | thiman, eric h. | 0e7dba4b-763f-4554-8153-e04a434baf11 | 1900-1975 | 1900-1975 | 89.0 | 1 | 1 | 9 |
| Whitlock, Percy William | 10 | Percy Whitlock | Whitlock, Percy | 6943f7da-a666-4670-98c3-72da385afa6b | 1903-1946 | 1903-1946 | 78.9 | 2 | 1 | 43 |
| Linley Jr., Thomas | 8 | Thomas Linley | thomas linley, jr. | 6a2e17c0-cbbd-45ff-a163-cfcc79bb81ea | 1756-1778 | 1756-1778 | 97.0 | 1 | 1 | 43 |
| Zinck, Hartenack Otto Conrad | 8 | Hardenack Otto Conrad Zinck | hardenack otto conrad zinck | d4b80a22-8793-4052-b287-dc074afe9179 | 1746-1832 | 1746-1832 | 96.0 | 1 | 1 | 2 |
| Kilpinen, Yrjö Henrik | 7 | Yrjö Kilpinen | Kilpinen, Yrjö | 43ef6318-4002-435e-8b85-9c5fcc00cc75 | 1892-1959 | 1892-1959 | 80.0 | 2 | 1 | 69 |
| Giblin, Irene M. | 6 | Irene Giblin | giblin, irene | 64dadb1f-8787-478f-9fe8-c334b20239bb | 1888-1974 | 1888-1974 | 90.0 | 1 | 1 | 3 |
| Phillips, Montague Fawcett | 6 | Montague Phillips | Phillips, Montague | b8ac169f-b165-4664-9945-04e9dffe779b | 1885-1969 | 1885-1969 | 81.8 | 2 | 1 | 53 |
| Guion, David W. | 5 | David Guion | guion, david | 1a791f9a-f881-4401-b2ee-9879f2fdebb6 | 1892-1981 | 1892-1981 | 89.0 | 1 | 1 | 3 |
| Heymann, Werner R. | 5 | Werner Richard Heymann | Heymann, Werner Richard | ef6d34c9-2f3a-4032-9654-0f74c6d90861 | 1896-1961 | 1896-1961 | 82.9 | 2 | 1 | 75 |
| Wesley Jr., Charles | 5 | Charles Wesley | wesley, charles | 24fef6ea-6170-4c56-a20f-c77f1145b03c | 1757-1834 | 1757-1834 | 88.0 | 1 | 1 | 1 |

### A.3 "没法比"的 key，按行数列前 30

每个 key 列分数最高的候选（并列取 MB 作品数多的）。

**IMSLP**（共 78 个）

| 来源 key | 行数 | 候选 MB 名字 | 命中的 MB 字符串 | gid | 来源年份 | MB 生卒 | 分数 | 类 | 候选数 | MB composer 作品数 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bellak, James | 96 | James Bell | bell, james | 8718ea15-deb2-4f51-8065-142bc5bd755f | 1848-1885 | - | 92.0 | 1 | 3 | 3 |
| Marcoux, Jean-François | 93 | Jean-François Groulx | groulx, jean-francois | e62b69c8-d2c2-4edd-bc63-fed23cc817ad | 1990-2026 | - | 88.0 | 1 | 1 | 1 |
| Turchetto, Andrea | 55 | Fluidaw | richetto, andrea | bacca0fd-e3a4-4f74-9d37-7109fd5f83af | 1994-2025 | - | 91.0 | 1 | 1 | 5 |
| Adler, Vincent | 36 | Vincent Delerm | delerm, vincent | 4d97ef49-cc61-43a5-bd68-9f5053308968 | 1854-1883 | 1976- | 90.0 | 1 | 4 | 53 |
| Erra, Lorenzo | 33 | Lorenzo Ferrara | ferrara, lorenzo | b699188f-69b2-4986-84e5-0a6a1cf99cd1 | 1990-2026 | - | 90.0 | 1 | 1 | 17 |
| D'Amico, Giuseppe | 31 | Giuseppe D'Eramo | d'eramo, giuseppe | e9cadd14-8976-45b3-962c-41ef51a179a8 | 1997-2026 | - | 88.0 | 1 | 1 | 37 |
| Nielsen, Dan Ehlert | 27 | Daniel Nielsen | Nielsen, Daniel | 500cb2b4-92c5-422f-b535-96d871a79133 | 1976-2024 | - | 82.4 | 2 | 1 | 123 |
| Smallwood, William | 25 | William Ellwood | ellwood, william | 29242e43-d26c-473d-b4d7-50b7b5167564 | 1863-1915 | - | 88.0 | 1 | 1 | 36 |
| Hall, Frederick | 23 | Hal Fredericks | fredericks, hal | fdeabcf5-3b4f-416f-af09-3c735bce0506 | 1909-1929 | - | 90.0 | 1 | 2 | 1 |
| Mekaev, Alexander | 23 | Alexander Menke | menke, alexander | e48eb58f-f269-482c-8faf-d5d58d82eb2d | 1984-2024 | - | 91.0 | 1 | 2 | 2 |
| Hess, J. Charles | 20 | Jack Jessup | jessup, j. charles | 7fbabaa8-0870-436a-9340-9e9bde7e25ab | 1850-1879 | - | 88.0 | 1 | 3 | 3 |
| Cury, Ernest | 18 | Ernest Curt | curt, ernest | 7607a239-6711-4849-9532-4731a40a39e6 | 1872-1903 | - | 92.0 | 1 | 1 | 1 |
| Mezger, Franz | 18 | JoDu | meier, franz | 3cbe7a05-c225-4868-a053-731a1df9ecd3 | 1793-1814 | - | 88.0 | 1 | 1 | 1 |
| Simon, Walter Cleveland | 18 | Walter Simon | Simon, Walter | b4bfa3df-f71a-4e12-ab7f-a2ab6403a88f | 1912-1923 | - | 72.2 | 2 | 1 | 15 |
| Arone, Armand | 16 | Armando Paone | paone, armando | 38c794fb-f1c1-45b3-806e-c0e3ddffa6c0 | 1884-1893 | - | 89.0 | 1 | 2 | 12 |
| Turner, Joseph W. | 14 | Joseph W. Tanner | tanner, joseph w. | 883fbfd6-accc-4bd1-9c88-f9682d4d89a6 | 1844-1884 | - | 88.0 | 1 | 1 | 1 |
| Dandry, Charles | 13 | Charles André | charles andre | 2fcf3cd5-f6dd-4e78-8245-5092717c1626 | 1884-1909 | - | 89.0 | 1 | 1 | 1 |
| Carneiro, Oscar | 12 | Sa Carneiro | carneiro, sa | a2596cd4-a8d5-46a3-bec7-487609d8e05e | 1897-1907 | - | 89.0 | 1 | 1 | 1 |
| Herzberg, Anton | 12 | Anton Hedberg | hedberg, anton | 2ccdc099-e525-49a7-91c1-aba34651bc5e | 1856-1856 | - | 90.0 | 1 | 1 | 1 |
| Nogueira, Alfredo Gorgulho | 12 | Alfredo Nogueira | Nogueira, Alfredo | bcbceb90-c235-44cd-b98c-d2ace935e8bb | 1905-1909 | - | 79.1 | 2 | 1 | 2 |
| Randall, Maurice | 12 | Marc Randall | randall, marc | 4893c041-86ec-4f23-8e4d-c7065ea7223c | （无） | - | 90.0 | 1 | 1 | 1 |
| Rocha, Davi | 12 | David Darocha | darocha, david | 0382263b-dba4-465f-a8b4-fc5670197d2d | 2008-2023 | - | 88.0 | 1 | 1 | 8 |
| Bilbro, Mathilde | 11 | Mathilda Bilbro | bilbro, mathilda | eeed183b-b550-4405-9ac6-ee757d16412d | 1914-1918 | - | 94.0 | 1 | 1 | 1 |
| Solberg, Lona | 11 | Jon Solberg | solberg, jon | 954b821d-b946-47ce-b6eb-f28163d1dbef | （无） | 1976- | 88.0 | 1 | 1 | 3 |
| Wagner, Joel | 11 | Joel Waggoner | waggoner, joel | 2b23e6cd-9c08-4771-870b-81712e2ef45c | 2013-2018 | - | 92.0 | 1 | 2 | 1 |
| Wolff, Bernhard | 11 | Bernardo Wolff | wolff, bernardo | 13ced53f-bb2f-4528-92d6-6928b5197168 | 1880-1914 | - | 93.0 | 1 | 1 | 2 |
| Bial, Rudolf | 10 | Rudolf Biwald | rudolf biwald | 59280588-0eed-4224-b142-a96e41fa78ce | 1865-1881 | - | 92.0 | 1 | 1 | 1 |
| Dyson, Peter | 10 | Peter Dawson | dawson, peter | 8a73cec5-8af9-490c-b13e-29eec094a586 | 1978-2009 | - | 88.0 | 1 | 3 | 3 |
| Müller, Julius E. | 10 | J. Müller | Müller, J. | 4f2064c9-51a3-4cb7-bf89-9f8c1011791d | 1844-1879 | - | 74.1 | 2 | 1 | 1 |
| Saul, Dave | 10 | Dave Shul | shul, dave | 97f236b0-c673-4b24-a0a9-9a5f2665671f | 1980-1995 | - | 90.0 | 1 | 1 | 1 |

**GiantMIDI**（共 407 个）

| 来源 key | 行数 | 候选 MB 名字 | 命中的 MB 字符串 | gid | 来源年份 | MB 生卒 | 分数 | 类 | 候选数 | MB composer 作品数 |
|---|---|---|---|---|---|---|---|---|---|---|
| Marcoux, Jean-François | 200 | Jean-François Groulx | groulx, jean-francois | e62b69c8-d2c2-4edd-bc63-fed23cc817ad | - | - | 88.0 | 1 | 1 | 1 |
| Mekaev, Alexander | 200 | Alexander Menke | menke, alexander | e48eb58f-f269-482c-8faf-d5d58d82eb2d | - | - | 91.0 | 1 | 2 | 2 |
| Turchetto, Andrea | 128 | Fluidaw | richetto, andrea | bacca0fd-e3a4-4f74-9d37-7109fd5f83af | - | - | 91.0 | 1 | 1 | 5 |
| Tucker, Henry L. | 125 | Henry Tucker | tucker, henry | 3159e38d-229a-4164-b99b-ce5033ff66e6 | - | 1826-1882 | 90.0 | 1 | 1 | 3 |
| Nielsen, Dan Ehlert | 108 | Daniel Nielsen | Nielsen, Daniel | 500cb2b4-92c5-422f-b535-96d871a79133 | - | - | 82.4 | 2 | 1 | 123 |
| Dyson, Peter | 104 | Peter Dawson | dawson, peter | 8a73cec5-8af9-490c-b13e-29eec094a586 | - | - | 88.0 | 1 | 3 | 3 |
| Bellak, James | 100 | James Bell | bell, james | 8718ea15-deb2-4f51-8065-142bc5bd755f | - | - | 92.0 | 1 | 3 | 3 |
| Erra, Lorenzo | 89 | Lorenzo Ferrara | ferrara, lorenzo | b699188f-69b2-4986-84e5-0a6a1cf99cd1 | - | - | 90.0 | 1 | 1 | 17 |
| Hovhannisyan, Gor | 89 | Էդգար Հովհաննիսյան | hovhannisyan, edgar | 1e0d9fcd-de13-4f43-b472-05071ca63e7b | - | 1930-1998 | 89.0 | 1 | 1 | 14 |
| Cramer, Henri | 74 | Henry Creamer | creamer, henry | 3892725a-b68b-454a-9c9f-dd58abe983e6 | - | 1879-1930 | 89.0 | 1 | 1 | 2 |
| Alba, Antonio | 71 | António Sala | sala, antonio | 6947bfd6-b2c0-4778-9511-f0c67969028b | - | 1949- | 92.0 | 1 | 2 | 1 |
| Kram, Richard | 68 | Epidemic | kranz, richard | 164b9a56-b776-4596-b874-37fe0f253559 | - | - | 89.0 | 1 | 3 | 2 |
| Jones, Walter Owen | 67 | Walt J | Jones, Walter | 1c2e11cd-8278-4503-9441-30d1818a29e7 | - | - | 83.9 | 2 | 1 | 15 |
| Oliveira, Jailton de | 67 | Milton de Oliveira | oliveira, milton de | 076b5ebb-9622-4f45-83f9-86288f75ab38 | - | - | 92.0 | 1 | 1 | 4 |
| Stenov, Michael | 61 | Michael Stein | stein, michael | 0f79ec0b-2521-4a82-ab76-b8805b24bd4d | - | - | 90.0 | 1 | 4 | 213 |
| Cameron, Liam | 59 | Ian Cameron | cameron, ian | 6b5eac05-d3bd-4dcd-a469-e466e5e3e425 | - | - | 88.0 | 1 | 1 | 1 |
| Bates, C.M. | 58 | Charles Bates | c. bates | c05e9f3d-b7be-490d-b397-578950de9929 | - | - | 89.0 | 1 | 2 | 1 |
| D'Amico, Giuseppe | 56 | Giuseppe D'Eramo | d'eramo, giuseppe | e9cadd14-8976-45b3-962c-41ef51a179a8 | - | - | 88.0 | 1 | 1 | 37 |
| Rocha, Davi | 55 | David Darocha | darocha, david | 0382263b-dba4-465f-a8b4-fc5670197d2d | - | - | 88.0 | 1 | 1 | 8 |
| Strugov, Alexander | 55 | סשה ארגוב | argov, alexander | 23e76ed7-0ac6-4174-90c3-22ad8ab38204 | - | 1914-1995 | 88.0 | 1 | 1 | 205 |
| Frey, E. H. | 50 | Emil Frey | Frey, Emil | 707b4be0-be0d-4185-9240-bdcf4dc52da8 | - | 1889-1946 | 66.7 | 2 | 1 | 1 |
| Hanke, Adrian | 50 | Adrian Hanack | hanack, adrian | db2e15c2-ad2b-4ffa-8653-76dd0f7e2e21 | - | - | 89.0 | 1 | 3 | 8 |
| Hellemans, Thomas | 50 | Thomas Hellman | hellman, thomas | 57927608-3e86-455c-a589-044c11c4e2f2 | - | 1975- | 94.0 | 1 | 1 | 1 |
| Knuth, Jürgen | 50 | Jürgen Huth | huth, jurgen | eec9ee96-d569-45c7-9579-6288acb56c2e | - | - | 88.0 | 1 | 1 | 2 |
| Pettee, William | 50 | William Petter | petter, william | 15243549-b570-4d4f-8ef4-6c787ed39f71 | - | - | 93.0 | 1 | 1 | 15 |
| Stewart, Samuel Swain | 50 | Samuel Stewart | Stewart, Samuel | 64bba4a5-1dbc-474f-9a82-dd30ff76ce44 | - | - | 83.3 | 2 | 2 | 1 |
| Mangen, Marc | 48 | Marc Manniën | mannien, marc | 1980b319-382b-4d1c-afb6-74befadcaf8e | - | - | 88.0 | 1 | 1 | 2 |
| Kim, Hee Cheol | 47 | Hee Yeop Kim | Kim, HeeYeop | 3cbc69ec-b9ae-4e4b-b0c1-c069d3aee4ad | - | - | 81.5 | 2 | 2 | 30 |
| Pacheco, John Manuel | 44 | Johnny Pacheco | Pacheco, Johnny | 13f53407-3b0f-426b-8ca9-935456362412 | - | 1935-2021 | 80.0 | 2 | 1 | 9 |
| Balmer, Charles | 40 | Charles E. Baer | baer, charles | 1b966dab-1436-4564-b1c5-8ed1745cf4b8 | - | 1870-1962 | 93.0 | 1 | 1 | 1 |

## B. 规则太严：artist_without_works

阶段 1 的 unmatched_reason = artist_without_works：MB 里有名字精确相同（规范化后比 name、sort_name、alias）的 artist，但这些 artist 名下都没有 composer 关系的作品，所以没采用。这里重新按同一个规范化函数在 MB 里找回这些 artist（脚本断言：每个 key 都找得到，找到的都没有 composer 作品）。年份按 A 的办法分三档。"MB 任意作品关系数"是该 artist 在 l_artist_work 里任何关系（作词、改编、演奏等）连到的作品数，只作参考。

| 来源 | key | 行 |
|---|---|---|
| IMSLP | 588 | 2,360 |
| GiantMIDI | 2,003 | 10,160 |

（和用户给的数字一致，脚本断言过。）

### B.1 IMSLP

候选个数：1 个候选 513 个 key；2 个候选 44 个 key；3 个候选 17 个 key；4 个候选 3 个 key；5 个候选 4 个 key；6 个候选 2 个 key；7 个候选 1 个 key；8 个候选 1 个 key；9 个候选 1 个 key；14 个候选 1 个 key；34 个候选 1 个 key。

候选的 MB 类型（按候选计）：Person 677；(空) 81；Group 9；Orchestra 1。

| 候选个数 | 档 | key | 占全部 key | 行 | 占全部行 |
|---|---|---|---|---|---|
| 只有 1 个候选 | 年份一致 | 167 | 28.40% | 871 | 36.91% |
| 只有 1 个候选 | 年份冲突 | 23 | 3.91% | 87 | 3.69% |
| 只有 1 个候选 | 没法比 | 323 | 54.93% | 1,166 | 49.41% |
| 有 2 个以上候选 | 年份一致 | 12 | 2.04% | 50 | 2.12% |
| 有 2 个以上候选 | 年份冲突 | 1 | 0.17% | 1 | 0.04% |
| 有 2 个以上候选 | 没法比 | 62 | 10.54% | 185 | 7.84% |
| 合计 | 年份一致 | 179 | 30.44% | 921 | 39.03% |
| 合计 | 年份冲突 | 24 | 4.08% | 88 | 3.73% |
| 合计 | 没法比 | 385 | 65.48% | 1,351 | 57.25% |

只有一个候选且年份一致的 167 个 key 里，MB 生年和卒年都有的 128 个（670 行）；其余只靠 MB 的一个年份。

**只有一个候选且年份一致，按行数前 50**（共 167 个 key、871 行）

| 来源 key | 行数 | MB 名字 | gid | MB 类型 | 来源年份 | MB 生卒 | MB 任意作品关系数 |
|---|---|---|---|---|---|---|---|
| Barradas, Carmen | 87 | Carmen Barradas | 2cb59168-b0f6-44f0-9b99-fec3d732211c | Person | 1919-1958 | 1888-1963 | 0 |
| Lack, Théodore | 83 | Théodore Lack | 3f16f651-7127-4228-b389-13ae01782f3f | Person | 1869-1910 | 1846-1921 | 0 |
| Leys, Peter | 48 | Peter Leys | 8fa41772-46ea-4836-86e9-f61ceac05cfe | Person | 1988-2026 | 1958- | 0 |
| Mazurette, Salomon | 35 | Salomon Mazurette | 20a11294-2ef4-4c29-9fab-369f65f2fdfc | Person | 1872-1900 | 1847-1910 | 0 |
| Manookian, Jeff | 34 | Jeff Manookian | 2746d98f-2bf3-47dc-a5b7-1f7de484cd7d | Person | 1970-2020 | 1953- | 0 |
| Rosellen, Henri | 30 | Henri Rosellen | eee27791-e3e8-4beb-83ca-143cf97208d7 | Person | 1837-1868 | 1811-1876 | 0 |
| Decq, Adhemar | 25 | Adhémar Decq | 0153d01f-07d6-454c-bc43-ba39a8fb9822 | Person | 1870-1910 | 1850-1925 | 0 |
| Milanez, Abdon | 25 | Abdon Milanez | 48aaaf68-0a6a-4124-934b-0390b5d133a0 | Person | 1889-1900 | 1858-1927 | 0 |
| Neate, Charles | 20 | Charles Neate | 001d53be-6806-47e8-94a1-4d9284a62c58 | Person | 1806-1855 | 1784-1877 | 1 |
| Panchenko, Semyon | 17 | Семён Панченко | b722a994-133d-4d81-a380-93f41ee587ed | Person | 1892-1911 | 1867-1937 | 0 |
| Dulcken, Ferdinand Quentin | 16 | Ferdinand Quentin Dulcken | 7b86b8ed-53b3-4e4c-9f5c-ab6a584b8f83 | Person | 1876-1884 | 1837-1901 | 1 |
| Barreto, Homero de Sá | 14 | Homero de Sá Barreto | 1d06062a-79e8-4ee4-8855-0e3e98606db6 | (空) | 1908-1923 | 1884-1924 | 0 |
| Bergson, Michał | 13 | Michał Bergson | a0ab7f67-e79f-4b39-8def-b07af1d016ec | Person | 1839-1866 | 1820-1898 | 0 |
| Baron, Maurice | 12 | Maurice Baron | 88764082-80d2-473d-babc-ffd75c6c9e47 | Person | 1921-1923 | 1899-1964 | 0 |
| Tavan, Émile | 12 | Émile Tavan | 49d2da64-c692-49f1-8591-4063fae1fa0a | Person | 1877-1893 | 1849-1929 | 2 |
| Blahetka, Leopoldine | 11 | Leopoldine Blahetka | b854354f-b282-47bf-b773-5f369b93081b | Person | 1831-1855 | 1809-1885 | 1 |
| Déjardin, Renaud | 11 | Renaud Déjardin | 367d761d-b4bc-4560-9ed7-2a9b43135a92 | Person | 2013-2022 | 1978- | 0 |
| Fries, Albin | 11 | Albin Fries | 90eb69df-68a7-4d1b-a00a-f47e4a8b4f5f | Person | 2006-2015 | 1955- | 0 |
| Kaprál, Václav | 10 | Václav Kaprál | e1989a72-d04d-43f0-8914-fc06c7814240 | Person | 1912-1944 | 1889-1947 | 0 |
| Nikolaevsky, Matvey | 9 | Матвей Николаевский | 4987f2ad-5f47-4b8b-9010-c410723fc9d9 | Person | 1910-1927 | 1882-1942 | 1 |
| Veldhuizen, Rick van | 9 | Rick van Veldhuizen | 4ec94baf-573c-41bb-bdc6-04eab7ee54e6 | Person | 2006-2007 | 1994- | 0 |
| Dahl, Adrian | 8 | Adrian Dahl | e8dd750c-4c5b-4688-a93d-f1810eee9334 | Person | 1886-1906 | 1864-1935 | 0 |
| Muirhead, Ed | 8 | Ed Muirhead | 3ac67e16-57c1-484b-bb5b-81678534d81f | Person | 2020-2022 | 1976- | 0 |
| Dupuis, Albert | 7 | Albert Dupuis | d03459dc-7b43-4e2b-aa58-b54bc4919e79 | Person | 1904-1910 | 1877-1967 | 0 |
| Grossman, Ludwik | 7 | Ludwik Grossman | 47f0dad0-ed85-4cf8-8520-8efbc4546efc | Person | 1881-1894 | 1835-1915 | 0 |
| Rigley, Brennen | 7 | Brennen Rigley | 70241042-1035-4d9b-bb7b-e4e50ca39a83 | Person | 2019-2024 | 2002- | 0 |
| Vilinsky, Mykola | 7 | Микола Вілінський | e2995e49-aed4-4646-9706-48a0793d9e1a | Person | 1909-1949 | 1888-1956 | 0 |
| Albanesi, Carlo | 6 | Carlo Albanesi | f3aa933d-dfd7-4796-bf2d-a123f77763ac | Person | 1890-1909 | 1858-1926 | 0 |
| Bersanetti, Gianluca | 6 | Gianluca Bersanetti | 9aa869c8-37f6-485d-b011-09180a7863ad | Person | 2000-2008 | 1964- | 0 |
| Faisst, Clara | 6 | Clara Faisst | 5f3a0e1f-8f6f-495d-b9fd-0eedcf8707d3 | Person | 1928-1938 | 1872-1948 | 0 |
| Kronke, Emil | 6 | Emil Kronke | a6108409-0860-4eec-b23d-6be73510d376 | Person | 1889-1906 | 1865-1938 | 0 |
| Szopski, Felicjan | 6 | Felicjan Szopski | ceadbf8f-3017-4291-b095-a3dfc9a4d386 | Person | 1944-1944 | 1865-1939 | 0 |
| Özkan, Özgür | 6 | Ozgur Ozkan | 4bb23cd2-9ed2-417e-b34d-2edc7915caf7 | Person | 2024-2026 | 1976- | 0 |
| Adams, Mrs. Crosby | 5 | Juliet Graves Adams | 8590806f-bb9b-43be-bcd0-9a566f22b340 | Person | 1894-1908 | 1858-1951 | 0 |
| Filtsch, Carl | 5 | Carl Filtsch | 8b20f963-620b-4692-8fd0-84c160daa828 | Person | 1839-1844 | 1830-1845 | 0 |
| Finke, Fidelio Friedrich | 5 | Fidelio Friedrich Finke | ac594f72-f2ae-46ab-9350-6e36a242071f | Person | 1909-1945 | 1891-1968 | 0 |
| Gabunia, Nodar | 5 | Nodar Gabunia | c630ee1d-195e-49c8-b215-c2dff81eaab1 | Person | 1962-1987 | 1933-2000 | 0 |
| Gallet, Luciano | 5 | Luciano Gallet | 542f73c0-fb93-469e-b85a-ad66287349c6 | Person | 1918-1927 | 1893-1931 | 3 |
| Gnesina, Elena | 5 | Елена Фабиановна Гнесина | 61cf9f18-e34a-4eeb-a4c0-97904993877e | Person | 1922-1950 | 1874-1967 | 0 |
| Allier, Gabriel | 4 | Gabriel Allier | 78ac3507-1327-4ca3-9ae4-58addaaf977d | Person | 1900-1905 | 1863-1924 | 1 |
| Almeida, Irineu de | 4 | Irineu de Almeida | b117b6db-766d-47a7-8713-0978d529e6ac | Person | 1911-1919 | 1862-1914 | 0 |
| Garban, Lucien | 4 | Lucien Garban | 8a33a0ee-a877-492e-b824-0f9c40a3e8fb | Person | 1928-1928 | 1877-1959 | 12 |
| Iliev, Grigor | 4 | Grigor Iliev | ac637066-46d9-46d6-8df0-1ff790714396 | Person | 2005-2006 | 1977- | 0 |
| Nikolayev, Leonid | 4 | Leonid Nikolayev | b76c1fe9-1f8d-4a3c-9790-7f0bc6d42737 | Person | 1902-1928 | 1878-1942 | 0 |
| Orban, Marcel | 4 | Marcel Orban | c5f9bc8d-4e11-427e-aede-42b90dbede06 | Person | 1911-1921 | 1884-1958 | 0 |
| Ostijn, Willy | 4 | Willy Ostyn | 29f6e8fa-f9ef-4b2c-bc21-98e1c3079b0e | Person | 1935-1975 | 1913-1993 | 0 |
| Pacaud, Christian | 4 | Christian Pacaud | 62324f19-4b3b-4c3b-bb0a-9fa1875aacca | Person | 2004-2024 | 1984- | 0 |
| Rozkošný, Josef Richard | 4 | Josef Richard Rozkosny | a90ae54c-aa30-4fdc-9b41-ddf7009ecaa3 | Person | 1855-1857 | 1833-1913 | 0 |
| Schiavone, Mauro | 4 | Mauro Schiavone | 8bee0096-4723-47d7-8a98-0d36a873202b | Person | 1993-2011 | 1975- | 0 |
| Tofft, Alfred | 4 | Alfred Tofft | 5ed41348-facf-41af-b896-bb4741ad134c | Person | 1902-1908 | 1865-1931 | 0 |

### B.2 GiantMIDI

候选个数：1 个候选 1,750 个 key；2 个候选 151 个 key；3 个候选 57 个 key；4 个候选 15 个 key；5 个候选 10 个 key；6 个候选 5 个 key；7 个候选 8 个 key；8 个候选 1 个 key；9 个候选 5 个 key；14 个候选 1 个 key。

候选的 MB 类型（按候选计）：Person 2,305；(空) 173；Group 8。

| 候选个数 | 档 | key | 占全部 key | 行 | 占全部行 |
|---|---|---|---|---|---|
| 只有 1 个候选 | 年份一致 | 252 | 12.58% | 1,441 | 14.18% |
| 只有 1 个候选 | 年份冲突 | 37 | 1.85% | 271 | 2.67% |
| 只有 1 个候选 | 没法比 | 1,461 | 72.94% | 7,592 | 74.72% |
| 有 2 个以上候选 | 年份一致 | 13 | 0.65% | 21 | 0.21% |
| 有 2 个以上候选 | 年份冲突 | 0 | 0.00% | 0 | 0.00% |
| 有 2 个以上候选 | 没法比 | 240 | 11.98% | 835 | 8.22% |
| 合计 | 年份一致 | 265 | 13.23% | 1,462 | 14.39% |
| 合计 | 年份冲突 | 37 | 1.85% | 271 | 2.67% |
| 合计 | 没法比 | 1,701 | 84.92% | 8,427 | 82.94% |

只有一个候选且年份一致的 252 个 key 里，MB 生年和卒年都有的 246 个（1,240 行）；其余只靠 MB 的一个年份。

**只有一个候选且年份一致，按行数前 50**（共 252 个 key、1,441 行）

| 来源 key | 行数 | MB 名字 | gid | MB 类型 | 来源年份 | MB 生卒 | MB 任意作品关系数 |
|---|---|---|---|---|---|---|---|
| Manookian, Jeff | 187 | Jeff Manookian | 2746d98f-2bf3-47dc-a5b7-1f7de484cd7d | Person | 1953-2021 | 1953- | 0 |
| Barradas, Carmen | 90 | Carmen Barradas | 2cb59168-b0f6-44f0-9b99-fec3d732211c | Person | 1888-1963 | 1888-1963 | 0 |
| Lack, Théodore | 89 | Théodore Lack | 3f16f651-7127-4228-b389-13ae01782f3f | Person | 1846-1921 | 1846-1921 | 0 |
| Jéhin-Prume, Frantz | 75 | Frantz Jehin-Prume | eff3dd17-2e9f-4552-8c43-11f2753573c7 | Person | 1839-1899 | 1839-1899 | 0 |
| Ostijn, Willy | 64 | Willy Ostyn | 29f6e8fa-f9ef-4b2c-bc21-98e1c3079b0e | Person | 1913-1993 | 1913-1993 | 0 |
| Wehrli, Werner | 49 | Werner Wehrli | c1c5cc4a-df7d-48c4-ac26-c263907baf1f | Person | 1892-1944 | 1892-1944 | 0 |
| Neate, Charles | 46 | Charles Neate | 001d53be-6806-47e8-94a1-4d9284a62c58 | Person | 1784-1877 | 1784-1877 | 1 |
| Mirzazade, Khayyam | 30 | Xəyyam Mirzəzadə | 18ee48ed-7981-4331-98ee-3d33e1ebb66c | Person | 1935-2018 | 1935-2018 | 0 |
| Marrigues, Jean-Nicolas | 29 | Jean-Nicolas Marrigues | 4edb3fc9-81d7-4b75-b5fc-60569b0ef81f | Person | 1757-1834 | 1757-1834 | 0 |
| Haquinius, Algot | 26 | Algot Haquinius | 4f269368-2dae-41e8-9b25-60de99ba87c7 | Person | 1886-1966 | 1886-1966 | 0 |
| Blahetka, Leopoldine | 21 | Leopoldine Blahetka | b854354f-b282-47bf-b773-5f369b93081b | Person | 1809-1885 | 1809-1885 | 1 |
| Tyrrell, Agnes | 21 | Agnes Tyrrell | e9f56334-a594-493d-84a7-0f7b5ea13f7f | Person | 1846-1883 | 1846-1883 | 0 |
| Neuland, Wilhelm | 20 | Wilhelm Neuland | 1d2ab6a1-9d85-4e09-b071-118caedc89da | Person | 1806-1889 | 1806-1889 | 0 |
| Bergson, Michał | 19 | Michał Bergson | a0ab7f67-e79f-4b39-8def-b07af1d016ec | Person | 1820-1898 | 1820-1898 | 0 |
| Gallet, Luciano | 18 | Luciano Gallet | 542f73c0-fb93-469e-b85a-ad66287349c6 | Person | 1893-1931 | 1893-1931 | 3 |
| Dupuis, Albert | 17 | Albert Dupuis | d03459dc-7b43-4e2b-aa58-b54bc4919e79 | Person | 1877-1967 | 1877-1967 | 0 |
| Opieński, Henryk | 15 | Henryk Opieński | 2d4a9abc-d35e-466f-9169-14b9797dd188 | Person | 1870-1942 | 1870-1942 | 0 |
| Buchholtz, Helen | 13 | Helen Buchholtz | a1091bae-b0f7-4344-99d1-6270d3f351c3 | Person | 1877-1953 | 1877-1953 | 0 |
| Kaprál, Václav | 13 | Václav Kaprál | e1989a72-d04d-43f0-8914-fc06c7814240 | Person | 1889-1947 | 1889-1947 | 0 |
| Pelzer, Ferdinand | 11 | Ferdinand Pelzer | 15fb80b7-977d-4504-9ffd-04bea1b517d1 | Person | 1801-1860 | 1801-1861 | 0 |
| Sainton, Prosper | 11 | Prosper Sainton | 90312507-36d3-4819-8c27-79d748c22a8b | Person | 1813-1890 | 1813-1890 | 0 |
| Marchesi, Mathilde | 10 | Mathilde Marchesi | eaa2dd18-81ed-4742-b503-d455f176b9e3 | Person | 1821-1913 | 1821-1913 | 0 |
| Morris, Reginald Owen | 10 | Reginald Owen Morris | 111e6569-ffc2-47b8-a66c-7972feee2db0 | Person | 1886-1948 | 1886-1948 | 1 |
| Hansen, Christian Julius | 9 | Christian Julius Hansen | e1fafe43-a215-4cd5-a570-4f30636651ab | Person | 1814-1875 | 1814-1875 | 0 |
| Hogan, Ernest | 9 | Ernest Hogan | ece97db8-fdfe-4e1e-ab17-31fc98798780 | Person | 1865-1909 | 1865-1909 | 0 |
| Lajarte, Théodore de | 9 | Théodore de Lajarte | c6f626a3-f75f-4ae5-8188-524ddcbefee2 | Person | 1826-1890 | 1826-1890 | 1 |
| Loder, Kate | 9 | Kate Loder | b659d344-e0e2-43fb-b50e-78dd519ee04b | Person | 1825-1904 | 1825-1904 | 0 |
| Nikolayev, Leonid | 9 | Leonid Nikolayev | b76c1fe9-1f8d-4a3c-9790-7f0bc6d42737 | Person | 1878-1942 | 1878-1942 | 0 |
| Olcott, Chauncey | 9 | Chauncey Olcott | 58e9b577-80a6-42f9-a86e-fcbfbca86fec | Person | 1858-1932 | 1858-1932 | 4 |
| Oosterzee, Cornélie van | 9 | Cornélie van Oosterzee | 801a63e0-b8e3-4507-9552-6f6451acaaf4 | Person | 1863-1943 | 1863-1943 | 0 |
| Becker, Jean | 8 | Jean Becker | 7c5a7056-5807-4a0a-896f-1c925d49eae9 | Person | 1833-1884 | 1833-1884 | 1 |
| Dusíkova, Katerina Veronika Anna | 8 | Katerina Veronika Anna Dusíkova | 22d92417-7f91-47d0-a0aa-7879fdd9f33c | Person | 1769-1833 | 1769-1833 | 0 |
| Haines, Herbert Edgar | 8 | Herbert Edgar Haines | 8f31abf0-0c6d-4c3c-8ddc-fd2905bf7058 | Person | 1880-1923 | 1880-1923 | 0 |
| Hamal, Jean-Noël | 8 | Jean-Noël Hamal | 054569ae-143d-4e5f-b12c-b6cde236e5db | Person | 1709-1778 | 1709-1778 | 0 |
| Vilinsky, Mykola | 8 | Микола Вілінський | e2995e49-aed4-4646-9706-48a0793d9e1a | Person | 1888-1956 | 1888-1956 | 0 |
| Benincori, Angelo Maria | 7 | Angelo Maria Benincori | 4761ccb0-48f5-4eeb-a045-f958dcf4ed66 | Person | 1779-1821 | 1779-1821 | 0 |
| Brunn, George Le | 7 | George Le Brunn | fbfcc479-faf6-4d14-be33-9b4c81056fff | Person | 1863-1905 | 1864-1905 | 1 |
| Lamote de Grignon, Joan | 7 | Joan Lamote de Grignon | d784eddc-9aa1-449b-91e7-3b4d2956028b | Person | 1872-1949 | 1872-1949 | 4 |
| Simon, James | 7 | James Simon | 3717a2a5-9f24-4357-bd08-2c682186c0b1 | Person | 1880-1944 | 1880-1944 | 0 |
| Peralta, Ángela | 6 | Ángela Peralta | 213eb1e9-41a2-4d65-b62a-f9c22b7189e4 | Person | 1845-1883 | 1845-1883 | 0 |
| Ring, Oluf | 6 | Oluf Ring | df501ea4-5217-4462-97fa-a846be54300d | Person | 1884-1946 | 1884-1946 | 1 |
| Saleski, Gdal | 6 | Gdal Saleski | c4377aee-18fc-4957-839b-098d7abe7fdf | Person | 1888-1966 | 1888-1966 | 0 |
| Scandello, Antonio | 6 | Antonio Scandello | defa3121-ad00-48b8-8ab9-29df118fd587 | Person | 1517-1580 | 1517-1580 | 0 |
| Scanlan, William James | 6 | William J. Scanlan | 7d56b32d-d95c-42f6-bd29-e1039fd5b0d1 | Person | 1856-1898 | 1856-1898 | 3 |
| Schiske, Karl | 6 | Karl Schiske | d7aaef6a-c0d2-4fb1-a360-e56f39a45c43 | Person | 1916-1969 | 1916-1969 | 0 |
| Thys, Pauline | 6 | Pauline Thys | 201db0e1-2f6c-4d9c-8f04-db73b1352d14 | Person | 1835-1909 | 1835-1909 | 0 |
| VanderCook, Hale A. | 6 | Hale A. VanderCook | 1e4219fd-5964-415b-9ec8-4e550fc614b7 | Person | 1864-1949 | 1864-1949 | 0 |
| Xiao, Youmei | 6 | Youmei Xiao | 522d69f3-9630-4772-9db1-024b0bfcc61d | Person | 1884-1940 | 1884-1940 | 0 |
| Zejler, Handrij | 6 | Handrij Zejler | f3bb9f48-2764-4269-a6a0-40ddc4cdcc47 | Person | 1804-1872 | 1804-1872 | 1 |
| Casali, Giovanni Battista | 5 | Giovanni Battista Casali | 663418f4-f7e9-4538-852e-cadfec80c87b | Person | 1715-1792 | 1715-1792 | 0 |

## C. 国籍：配上的和没配上的是不是不一样

### C.1 GiantMIDI 的 src_nationality 取值

全部 27,427 个 GiantMIDI 作曲家 key（213,556 行），src_nationality 共 56 种取值（每个 key 只有一个值，脚本断言过）。按 key 数排，前 100（不足 100 种，全部列出）：

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 21,563 | 78.62% | 109,114 | 51.09% |
| 2 | German | 1,027 | 3.74% | 22,186 | 10.39% |
| 3 | American | 994 | 3.62% | 13,587 | 6.36% |
| 4 | French | 903 | 3.29% | 16,557 | 7.75% |
| 5 | Italian | 778 | 2.84% | 13,408 | 6.28% |
| 6 | British | 612 | 2.23% | 13,001 | 6.09% |
| 7 | Austrian | 267 | 0.97% | 5,262 | 2.46% |
| 8 | Spanish | 188 | 0.69% | 2,625 | 1.23% |
| 9 | Russian | 156 | 0.57% | 2,682 | 1.26% |
| 10 | Danish | 122 | 0.44% | 2,230 | 1.04% |
| 11 | Polish | 96 | 0.35% | 1,770 | 0.83% |
| 12 | Belgian | 90 | 0.33% | 1,916 | 0.90% |
| 13 | Hungarian | 64 | 0.23% | 1,223 | 0.57% |
| 14 | Norwegian | 49 | 0.18% | 1,024 | 0.48% |
| 15 | Swedish | 48 | 0.18% | 793 | 0.37% |
| 16 | Canadian | 43 | 0.16% | 435 | 0.20% |
| 17 | Brazilian | 41 | 0.15% | 1,114 | 0.52% |
| 18 | Portuguese | 39 | 0.14% | 333 | 0.16% |
| 19 | Swiss | 35 | 0.13% | 626 | 0.29% |
| 20 | Czech | 30 | 0.11% | 522 | 0.24% |
| 21 | Ukrainian | 27 | 0.10% | 190 | 0.09% |
| 22 | Finnish | 25 | 0.09% | 588 | 0.28% |
| 23 | Australian | 25 | 0.09% | 448 | 0.21% |
| 24 | Irish | 22 | 0.08% | 308 | 0.14% |
| 25 | Japanese | 20 | 0.07% | 122 | 0.06% |
| 26 | Mexican | 18 | 0.07% | 186 | 0.09% |
| 27 | Romanian | 15 | 0.05% | 255 | 0.12% |
| 28 | Armenian | 15 | 0.05% | 152 | 0.07% |
| 29 | Croatian | 13 | 0.05% | 87 | 0.04% |
| 30 | Scottish | 11 | 0.04% | 121 | 0.06% |
| 31 | Dutch | 10 | 0.04% | 143 | 0.07% |
| 32 | Serbian | 9 | 0.03% | 26 | 0.01% |
| 33 | Chinese | 8 | 0.03% | 57 | 0.03% |
| 34 | Greek | 6 | 0.02% | 68 | 0.03% |
| 35 | Latvian | 6 | 0.02% | 53 | 0.02% |
| 36 | Lithuanian | 6 | 0.02% | 24 | 0.01% |
| 37 | Turkish | 6 | 0.02% | 13 | 0.01% |
| 38 | Uruguayan | 4 | 0.01% | 125 | 0.06% |
| 39 | Peruvian | 3 | 0.01% | 44 | 0.02% |
| 40 | Bulgarian | 3 | 0.01% | 24 | 0.01% |
| 41 | Iranian | 3 | 0.01% | 12 | 0.01% |
| 42 | Chilean | 3 | 0.01% | 11 | 0.01% |
| 43 | Albanian | 3 | 0.01% | 10 | 0.00% |
| 44 | Estonian | 3 | 0.01% | 9 | 0.00% |
| 45 | Indian | 3 | 0.01% | 4 | 0.00% |
| 46 | Israeli | 2 | 0.01% | 6 | 0.00% |
| 47 | Haitian | 2 | 0.01% | 4 | 0.00% |
| 48 | Colombian | 2 | 0.01% | 3 | 0.00% |
| 49 | Slovenian | 2 | 0.01% | 2 | 0.00% |
| 50 | Georgian | 1 | 0.00% | 27 | 0.01% |
| 51 | Lebanese | 1 | 0.00% | 12 | 0.01% |
| 52 | Belarusian | 1 | 0.00% | 4 | 0.00% |
| 53 | Nigerian | 1 | 0.00% | 4 | 0.00% |
| 54 | Taiwanese | 1 | 0.00% | 3 | 0.00% |
| 55 | Bolivian | 1 | 0.00% | 2 | 0.00% |
| 56 | Ghanaian | 1 | 0.00% | 1 | 0.00% |

### C.2 可靠性：src_nationality 和 MB 的国家是否一致

范围：GiantMIDI 里 usable_for_corpus = yes、composer_master 的 nationality_approx 非空、src_nationality 不是 unknown 的作曲家 key，共 **4,455** 个 key、95,321 行。（用户估计约 4,459 个；实际是 4,455。）"MB 的国家"用阶段 3 总表的 nationality_approx（Country 原样；保留的 9 个 Subdivision 原样；其他上溯到国家）。

对照表覆盖这个范围里出现的 49 种取值中的 49 种，按 key 覆盖 100.00%（要求 >= 95%）。没进对照表的 key 都算不一致。

对照表（请检查）。"严格"列是今天的国家和总表原样保留的地区；"宽松另加"列是已不存在、但包含该国的国家，只在宽松口径里算一致：

| src_nationality | 范围内 key | 严格：算一致的 nationality_approx | 宽松另加 |
|---|---|---|---|
| German | 812 | Germany | East Germany; West Germany |
| French | 745 | France |  |
| American | 648 | United States |  |
| Italian | 636 | Italy |  |
| British | 463 | United Kingdom; England; Scotland; Wales; Northern Ireland |  |
| Austrian | 219 | Austria |  |
| Spanish | 145 | Spain; País Vasco; Galicia |  |
| Russian | 118 | Russia | Soviet Union |
| Danish | 91 | Denmark |  |
| Belgian | 67 | Belgium; Flanders; Wallonie |  |
| Polish | 67 | Poland |  |
| Hungarian | 49 | Hungary |  |
| Swedish | 42 | Sweden |  |
| Norwegian | 40 | Norway |  |
| Brazilian | 28 | Brazil |  |
| Portuguese | 25 | Portugal |  |
| Swiss | 24 | Switzerland |  |
| Finnish | 22 | Finland |  |
| Canadian | 21 | Canada; Québec |  |
| Ukrainian | 18 | Ukraine | Soviet Union |
| Czech | 18 | Czechia | Czechoslovakia |
| Mexican | 16 | Mexico |  |
| Japanese | 16 | Japan |  |
| Romanian | 14 | Romania |  |
| Irish | 14 | Ireland; Northern Ireland |  |
| Australian | 12 | Australia |  |
| Dutch | 9 | Netherlands; Kingdom of the Netherlands |  |
| Croatian | 8 | Croatia | Yugoslavia |
| Serbian | 7 | Serbia | Yugoslavia |
| Armenian | 6 | Armenia | Soviet Union |
| Scottish | 6 | Scotland; United Kingdom |  |
| Latvian | 6 | Latvia | Soviet Union |
| Turkish | 5 | Türkiye |  |
| Greek | 5 | Greece |  |
| Chinese | 5 | China |  |
| Lithuanian | 5 | Lithuania | Soviet Union |
| Uruguayan | 3 | Uruguay |  |
| Estonian | 3 | Estonia | Soviet Union |
| Bulgarian | 3 | Bulgaria |  |
| Chilean | 2 | Chile |  |
| Peruvian | 2 | Peru |  |
| Israeli | 2 | Israel |  |
| Albanian | 2 | Albania |  |
| Slovenian | 1 | Slovenia | Yugoslavia |
| Georgian | 1 | Georgia | Soviet Union |
| Haitian | 1 | Haiti |  |
| Belarusian | 1 | Belarus | Soviet Union |
| Iranian | 1 | Iran |  |
| Indian | 1 | India |  |

范围内出现过的 nationality_approx 全部取值（检查对照表有没有漏）：Albania、Argentina、Armenia、Australia、Austria、Azerbaijan、Belgium、Brazil、Bulgaria、Canada、Chile、China、Croatia、Cuba、Czechia、Czechoslovakia、Denmark、East Germany、Ecuador、England、Estonia、Finland、Flanders、France、Germany、Greece、Haiti、Hungary、India、Iran、Ireland、Israel、Italy、Japan、Kingdom of the Netherlands、Latvia、Liechtenstein、Lithuania、Mexico、Netherlands、New Zealand、Northern Ireland、Norway、Peru、Philippines、Poland、Portugal、Romania、Russia、Scotland、Serbia、Slovenia、Soviet Union、Spain、Sweden、Switzerland、Türkiye、Ukraine、United Kingdom、United States、Uruguay、Venezuela、Wales、Wallonie。

| 口径 | 一致 key | 按 key | 一致行 | 按行 |
|---|---|---|---|---|
| 严格 | 3,928/4,455 | 88.17% | 80,543/95,321 | 84.50% |
| 宽松（加历史国家） | 3,948/4,455 | 88.62% | 80,860/95,321 | 84.83% |

宽松口径下不一致的 507 个 key 里，最多的 20 种组合：

| 名次 | src_nationality | MB nationality_approx | key | 行 |
|---|---|---|---|---|
| 1 | German | Austria | 32 | 1,279 |
| 2 | Austrian | Czechia | 29 | 779 |
| 3 | British | Germany | 22 | 1,052 |
| 4 | British | France | 21 | 1,388 |
| 5 | American | Germany | 20 | 485 |
| 6 | British | Ireland | 13 | 287 |
| 7 | French | Flanders | 11 | 238 |
| 8 | French | Belgium | 10 | 142 |
| 9 | Spanish | Flanders | 10 | 142 |
| 10 | French | Italy | 9 | 341 |
| 11 | German | Netherlands | 9 | 178 |
| 12 | Austrian | Germany | 9 | 170 |
| 13 | British | Italy | 8 | 319 |
| 14 | German | Czechia | 8 | 306 |
| 15 | American | Russia | 8 | 276 |
| 16 | American | Austria | 8 | 211 |
| 17 | British | United States | 8 | 45 |
| 18 | German | United States | 7 | 101 |
| 19 | American | United Kingdom | 7 | 74 |
| 20 | British | Austria | 6 | 1,040 |

例：src_nationality = British 而 MB 不是英国的、行数最多的 10 位：Bach, Johann Sebastian（Germany，200 行）；Haydn, Joseph（Austria，200 行）；Beethoven, Ludwig van（Germany，200 行）；Mozart, Wolfgang Amadeus（Austria，200 行）；Massenet, Jules（France，200 行）；Tosti, Francesco Paolo（Italy，200 行）；Praeger, Ferdinand（Germany，200 行）；Strauss Jr., Johann（Austria，200 行）；Schubert, Franz（Austria，200 行）；Saint-Saëns, Camille（France，200 行）。

### C.3 GiantMIDI：配上的和没配上的，src_nationality 分布

分组：usable = usable_for_corpus 为 yes；没配上 = method 为 unmatched（no_artist、artist_without_works、name_mismatch_candidate 三种原因）；no_artist 是没配上的一部分。另有 233 个 key（1,978 行）两组都不算：alias_unverified、ambiguous_unresolved、excluded_non_person，分布见下面一行。

其他（两组都不算）的方法：alias_unverified 103；ambiguous_unresolved 85；excluded_non_person 41；alias_unverified_year_conflict 4。

**usable**：7,878 个 key、125,674 行。unknown：3,345/7,878 个 key（42.46%），29,741/125,674 行（23.67%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 3,345 | 42.46% | 29,741 | 23.67% |
| 2 | German | 825 | 10.47% | 21,232 | 16.89% |
| 3 | French | 750 | 9.52% | 15,446 | 12.29% |
| 4 | American | 670 | 8.50% | 10,971 | 8.73% |
| 5 | Italian | 647 | 8.21% | 12,906 | 10.27% |
| 6 | British | 471 | 5.98% | 12,332 | 9.81% |
| 7 | Austrian | 225 | 2.86% | 5,117 | 4.07% |
| 8 | Spanish | 146 | 1.85% | 2,454 | 1.95% |
| 9 | Russian | 121 | 1.54% | 2,526 | 2.01% |
| 10 | Danish | 91 | 1.16% | 2,068 | 1.65% |
| 11 | Polish | 68 | 0.86% | 1,532 | 1.22% |
| 12 | Belgian | 67 | 0.85% | 1,582 | 1.26% |
| 13 | Hungarian | 49 | 0.62% | 1,133 | 0.90% |
| 14 | Swedish | 44 | 0.56% | 764 | 0.61% |
| 15 | Norwegian | 40 | 0.51% | 902 | 0.72% |
| 16 | Brazilian | 28 | 0.36% | 935 | 0.74% |
| 17 | Portuguese | 26 | 0.33% | 275 | 0.22% |
| 18 | Swiss | 25 | 0.32% | 557 | 0.44% |
| 19 | Finnish | 22 | 0.28% | 577 | 0.46% |
| 20 | Canadian | 21 | 0.27% | 228 | 0.18% |
| 21 | Czech | 18 | 0.23% | 465 | 0.37% |
| 22 | Ukrainian | 18 | 0.23% | 142 | 0.11% |
| 23 | Japanese | 17 | 0.22% | 43 | 0.03% |
| 24 | Mexican | 16 | 0.20% | 183 | 0.15% |
| 25 | Irish | 14 | 0.18% | 288 | 0.23% |

**没配上（method = unmatched）**：19,316 个 key、85,904 行。unknown：18,009/19,316 个 key（93.23%），77,547/85,904 行（90.27%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 18,009 | 93.23% | 77,547 | 90.27% |
| 2 | American | 314 | 1.63% | 2,562 | 2.98% |
| 3 | German | 202 | 1.05% | 954 | 1.11% |
| 4 | French | 150 | 0.78% | 1,040 | 1.21% |
| 5 | British | 135 | 0.70% | 650 | 0.76% |
| 6 | Italian | 131 | 0.68% | 502 | 0.58% |
| 7 | Austrian | 42 | 0.22% | 145 | 0.17% |
| 8 | Spanish | 41 | 0.21% | 170 | 0.20% |
| 9 | Russian | 34 | 0.18% | 154 | 0.18% |
| 10 | Danish | 30 | 0.16% | 160 | 0.19% |
| 11 | Polish | 28 | 0.14% | 238 | 0.28% |
| 12 | Belgian | 23 | 0.12% | 334 | 0.39% |
| 13 | Canadian | 22 | 0.11% | 207 | 0.24% |
| 14 | Hungarian | 15 | 0.08% | 90 | 0.10% |
| 15 | Brazilian | 13 | 0.07% | 179 | 0.21% |
| 16 | Australian | 13 | 0.07% | 155 | 0.18% |
| 17 | Portuguese | 13 | 0.07% | 58 | 0.07% |
| 18 | Czech | 12 | 0.06% | 57 | 0.07% |
| 19 | Norwegian | 9 | 0.05% | 122 | 0.14% |
| 20 | Swiss | 9 | 0.05% | 68 | 0.08% |
| 21 | Ukrainian | 9 | 0.05% | 48 | 0.06% |
| 22 | Armenian | 8 | 0.04% | 69 | 0.08% |
| 23 | Irish | 8 | 0.04% | 20 | 0.02% |
| 24 | Scottish | 5 | 0.03% | 51 | 0.06% |
| 25 | Swedish | 4 | 0.02% | 29 | 0.03% |

**其中 no_artist**：17,149 个 key、75,178 行。unknown：16,227/17,149 个 key（94.62%），69,216/75,178 行（92.07%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 16,227 | 94.62% | 69,216 | 92.07% |
| 2 | American | 224 | 1.31% | 1,939 | 2.58% |
| 3 | German | 155 | 0.90% | 752 | 1.00% |
| 4 | French | 95 | 0.55% | 763 | 1.01% |
| 5 | Italian | 92 | 0.54% | 376 | 0.50% |
| 6 | British | 88 | 0.51% | 463 | 0.62% |
| 7 | Austrian | 28 | 0.16% | 114 | 0.15% |
| 8 | Spanish | 26 | 0.15% | 95 | 0.13% |
| 9 | Polish | 25 | 0.15% | 221 | 0.29% |
| 10 | Danish | 25 | 0.15% | 128 | 0.17% |
| 11 | Russian | 24 | 0.14% | 86 | 0.11% |
| 12 | Canadian | 13 | 0.08% | 98 | 0.13% |
| 13 | Australian | 12 | 0.07% | 152 | 0.20% |
| 14 | Hungarian | 11 | 0.06% | 83 | 0.11% |
| 15 | Belgian | 11 | 0.06% | 74 | 0.10% |
| 16 | Portuguese | 9 | 0.05% | 51 | 0.07% |
| 17 | Norwegian | 8 | 0.05% | 120 | 0.16% |
| 18 | Ukrainian | 8 | 0.05% | 40 | 0.05% |
| 19 | Czech | 8 | 0.05% | 25 | 0.03% |
| 20 | Swiss | 8 | 0.05% | 19 | 0.03% |
| 21 | Brazilian | 7 | 0.04% | 133 | 0.18% |
| 22 | Armenian | 7 | 0.04% | 67 | 0.09% |
| 23 | Scottish | 5 | 0.03% | 51 | 0.07% |
| 24 | Irish | 5 | 0.03% | 9 | 0.01% |
| 25 | Croatian | 3 | 0.02% | 12 | 0.02% |

**去掉 unknown 后各组的占比（按 key）**，取 usable 组最多的 15 种，方便横向比较：

| src_nationality | usable | 没配上（method = unmatched） | 其中 no_artist |
|---|---|---|---|
| German | 18.20% | 15.46% | 16.81% |
| French | 16.55% | 11.48% | 10.30% |
| American | 14.78% | 24.02% | 24.30% |
| Italian | 14.27% | 10.02% | 9.98% |
| British | 10.39% | 10.33% | 9.54% |
| Austrian | 4.96% | 3.21% | 3.04% |
| Spanish | 3.22% | 3.14% | 2.82% |
| Russian | 2.67% | 2.60% | 2.60% |
| Danish | 2.01% | 2.30% | 2.71% |
| Polish | 1.50% | 2.14% | 2.71% |
| Belgian | 1.48% | 1.76% | 1.19% |
| Hungarian | 1.08% | 1.15% | 1.19% |
| Swedish | 0.97% | 0.31% | 0.33% |
| Norwegian | 0.88% | 0.69% | 0.87% |
| Brazilian | 0.62% | 0.99% | 0.76% |
| （去掉 unknown 后的 key 数，即分母） | 4,533 | 1,307 | 922 |

同一张表按行算：

| src_nationality | usable | 没配上（method = unmatched） | 其中 no_artist |
|---|---|---|---|
| German | 22.13% | 11.42% | 12.61% |
| French | 16.10% | 12.44% | 12.80% |
| American | 11.44% | 30.66% | 32.52% |
| Italian | 13.45% | 6.01% | 6.31% |
| British | 12.85% | 7.78% | 7.77% |
| Austrian | 5.33% | 1.74% | 1.91% |
| Spanish | 2.56% | 2.03% | 1.59% |
| Russian | 2.63% | 1.84% | 1.44% |
| Danish | 2.16% | 1.91% | 2.15% |
| Polish | 1.60% | 2.85% | 3.71% |
| Belgian | 1.65% | 4.00% | 1.24% |
| Hungarian | 1.18% | 1.08% | 1.39% |
| Swedish | 0.80% | 0.35% | 0.05% |
| Norwegian | 0.94% | 1.46% | 2.01% |
| Brazilian | 0.97% | 2.14% | 2.23% |
| （去掉 unknown 后的行数，即分母） | 95,933 | 8,357 | 5,962 |

### C.4 IMSLP：从 GiantMIDI 借 src_nationality

IMSLP 的 Composer 和 GiantMIDI 的"surname, firstname"同格式，按 key 字符串完全相同连接（不做规范化）。

| 组 | key | 行 | 借不到的 key（GiantMIDI 没有这个 key） | 借不到的行 | 借到但是 unknown 的 key |
|---|---|---|---|---|---|
| usable | 2,906 | 25,969 | 47（1.62%） | 75（0.29%） | 1,061（36.51%） |
| 没配上（method = unmatched） | 7,531 | 27,695 | 231（3.07%） | 457（1.65%） | 6,887（91.45%） |
| 其中 no_artist | 6,881 | 25,178 | 188（2.73%） | 369（1.47%） | 6,385（92.79%） |

IMSLP 全部 10,492 个 key 里借不到的 291 个；排除项 7 个不在上面三组里。

**usable，借到的部分**：2,859 个 key、25,894 行。unknown：1,061/2,859 个 key（37.11%），6,664/25,894 行（25.74%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 1,061 | 37.11% | 6,664 | 25.74% |
| 2 | German | 320 | 11.19% | 4,559 | 17.61% |
| 3 | American | 312 | 10.91% | 2,162 | 8.35% |
| 4 | French | 294 | 10.28% | 3,239 | 12.51% |
| 5 | British | 176 | 6.16% | 2,581 | 9.97% |
| 6 | Austrian | 113 | 3.95% | 1,111 | 4.29% |
| 7 | Italian | 98 | 3.43% | 614 | 2.37% |
| 8 | Russian | 78 | 2.73% | 982 | 3.79% |
| 9 | Polish | 50 | 1.75% | 628 | 2.43% |
| 10 | Spanish | 40 | 1.40% | 248 | 0.96% |
| 11 | Danish | 39 | 1.36% | 355 | 1.37% |
| 12 | Norwegian | 33 | 1.15% | 312 | 1.20% |
| 13 | Hungarian | 26 | 0.91% | 407 | 1.57% |
| 14 | Belgian | 25 | 0.87% | 260 | 1.00% |
| 15 | Swedish | 24 | 0.84% | 167 | 0.64% |
| 16 | Brazilian | 20 | 0.70% | 425 | 1.64% |
| 17 | Swiss | 18 | 0.63% | 193 | 0.75% |
| 18 | Finnish | 15 | 0.52% | 211 | 0.81% |
| 19 | Ukrainian | 10 | 0.35% | 46 | 0.18% |
| 20 | Romanian | 10 | 0.35% | 44 | 0.17% |
| 21 | Australian | 9 | 0.31% | 71 | 0.27% |
| 22 | Mexican | 9 | 0.31% | 70 | 0.27% |
| 23 | Canadian | 9 | 0.31% | 31 | 0.12% |
| 24 | Czech | 8 | 0.28% | 77 | 0.30% |
| 25 | Portuguese | 7 | 0.24% | 61 | 0.24% |

**没配上（method = unmatched），借到的部分**：7,300 个 key、27,238 行。unknown：6,887/7,300 个 key（94.34%），24,980/27,238 行（91.71%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 6,887 | 94.34% | 24,980 | 91.71% |
| 2 | American | 113 | 1.55% | 686 | 2.52% |
| 3 | German | 60 | 0.82% | 204 | 0.75% |
| 4 | French | 39 | 0.53% | 358 | 1.31% |
| 5 | British | 34 | 0.47% | 149 | 0.55% |
| 6 | Polish | 17 | 0.23% | 108 | 0.40% |
| 7 | Russian | 17 | 0.23% | 71 | 0.26% |
| 8 | Italian | 16 | 0.22% | 61 | 0.22% |
| 9 | Spanish | 11 | 0.15% | 18 | 0.07% |
| 10 | Canadian | 10 | 0.14% | 28 | 0.10% |
| 11 | Danish | 9 | 0.12% | 52 | 0.19% |
| 12 | Belgian | 9 | 0.12% | 47 | 0.17% |
| 13 | Austrian | 9 | 0.12% | 32 | 0.12% |
| 14 | Australian | 7 | 0.10% | 50 | 0.18% |
| 15 | Brazilian | 7 | 0.10% | 20 | 0.07% |
| 16 | Hungarian | 6 | 0.08% | 47 | 0.17% |
| 17 | Ukrainian | 6 | 0.08% | 32 | 0.12% |
| 18 | Armenian | 6 | 0.08% | 27 | 0.10% |
| 19 | Portuguese | 5 | 0.07% | 16 | 0.06% |
| 20 | Czech | 4 | 0.05% | 27 | 0.10% |
| 21 | Norwegian | 3 | 0.04% | 94 | 0.35% |
| 22 | Japanese | 3 | 0.04% | 3 | 0.01% |
| 23 | Chinese | 2 | 0.03% | 8 | 0.03% |
| 24 | Swiss | 2 | 0.03% | 5 | 0.02% |
| 25 | Colombian | 2 | 0.03% | 3 | 0.01% |

**其中 no_artist，借到的部分**：6,693 个 key、24,809 行。unknown：6,385/6,693 个 key（95.40%），23,138/24,809 行（93.26%）。

| 名次 | src_nationality | key | 占 key | 行 | 占行 |
|---|---|---|---|---|---|
| 1 | unknown | 6,385 | 95.40% | 23,138 | 93.26% |
| 2 | American | 89 | 1.33% | 528 | 2.13% |
| 3 | German | 47 | 0.70% | 167 | 0.67% |
| 4 | British | 27 | 0.40% | 108 | 0.44% |
| 5 | French | 23 | 0.34% | 247 | 1.00% |
| 6 | Polish | 15 | 0.22% | 104 | 0.42% |
| 7 | Italian | 14 | 0.21% | 58 | 0.23% |
| 8 | Russian | 11 | 0.16% | 31 | 0.12% |
| 9 | Danish | 8 | 0.12% | 45 | 0.18% |
| 10 | Austrian | 8 | 0.12% | 31 | 0.12% |
| 11 | Canadian | 8 | 0.12% | 21 | 0.08% |
| 12 | Australian | 7 | 0.10% | 50 | 0.20% |
| 13 | Spanish | 7 | 0.10% | 11 | 0.04% |
| 14 | Armenian | 5 | 0.07% | 25 | 0.10% |
| 15 | Ukrainian | 5 | 0.07% | 25 | 0.10% |
| 16 | Hungarian | 4 | 0.06% | 45 | 0.18% |
| 17 | Portuguese | 4 | 0.06% | 14 | 0.06% |
| 18 | Norwegian | 3 | 0.04% | 94 | 0.38% |
| 19 | Brazilian | 3 | 0.04% | 5 | 0.02% |
| 20 | Belgian | 2 | 0.03% | 30 | 0.12% |
| 21 | Czech | 2 | 0.03% | 6 | 0.02% |
| 22 | Mexican | 2 | 0.03% | 3 | 0.01% |
| 23 | Finnish | 2 | 0.03% | 2 | 0.01% |
| 24 | Lebanese | 1 | 0.01% | 5 | 0.02% |
| 25 | Chinese | 1 | 0.01% | 4 | 0.02% |

**去掉 unknown 和借不到的之后各组的占比（按 key）**，取 usable 组最多的 15 种：

| src_nationality | usable | 没配上（method = unmatched） | 其中 no_artist |
|---|---|---|---|
| German | 17.80% | 14.53% | 15.26% |
| American | 17.35% | 27.36% | 28.90% |
| French | 16.35% | 9.44% | 7.47% |
| British | 9.79% | 8.23% | 8.77% |
| Austrian | 6.28% | 2.18% | 2.60% |
| Italian | 5.45% | 3.87% | 4.55% |
| Russian | 4.34% | 4.12% | 3.57% |
| Polish | 2.78% | 4.12% | 4.87% |
| Spanish | 2.22% | 2.66% | 2.27% |
| Danish | 2.17% | 2.18% | 2.60% |
| Norwegian | 1.84% | 0.73% | 0.97% |
| Hungarian | 1.45% | 1.45% | 1.30% |
| Belgian | 1.39% | 2.18% | 0.65% |
| Swedish | 1.33% | 0.24% | 0.00% |
| Brazilian | 1.11% | 1.69% | 0.97% |
| （去掉 unknown 后的 key 数，即分母） | 1,798 | 413 | 308 |

## D. 结论

算出来的上限（年份一致的才算；A 和 B 的 key 不重叠，可以相加）：

| 来源 | A：拼写，年份一致 | B：只有 1 个候选且年份一致 | B：年份一致（含多候选） | 最多（A + B 含多候选） |
|---|---|---|---|---|
| IMSLP | 30 个、372 行 | 167 个、871 行 | 179 个、921 行 | 209 个、1,293 行 |
| GiantMIDI | 25 个、665 行 | 252 个、1,441 行 | 265 个、1,462 行 | 290 个、2,127 行 |

**算出来的（来自上面各节的表）：**

- IMSLP：按 A 和 B，年份一致的最多 209 个 key、1,293 行，占来源全部行（排除项不计入，53,825 行）的 2.40%。A 的范围（no_artist、n_rows >= 5）里，929/1,067 个 key（14,746/16,474 行，89.51%）用两类办法在 MB 里一个相近的名字都找不到。
- GiantMIDI：按 A 和 B，年份一致的最多 290 个 key、2,127 行，占来源全部行（排除项不计入，212,614 行）的 1.00%。A 的范围（no_artist、n_rows >= 5）里，2,686/3,136 个 key（46,285/53,442 行，86.61%）用两类办法在 MB 里一个相近的名字都找不到。
- GiantMIDI 的 src_nationality 和 MB 的国家，在能比的 4,455 个作曲家里按 key 一致 88.17%（严格）到 88.62%（宽松）；不一致的有已知的错误（Bach、Beethoven 等标成 British）。
- 国籍对比，GiantMIDI：unknown 的比例 usable 组 42.46%，没配上组 93.23%（按 key）。去掉 unknown 后（usable 4,533 个 key，没配上 1,307 个），American 在没配上组占 24.02%（按 key）/ 30.66%（按行），usable 组是 14.78% / 11.44%；German 按行 11.42% 对 22.13%，Italian 按行 6.01% 对 13.45%，Austrian 按行 1.74% 对 5.33%。IMSLP 借来的国籍方向相同：American 按 key 在没配上组 27.36%，usable 组 17.35%。

**我的推测（没有查证）：**

- A 的"年份一致"在两个来源里分量不一样。GiantMIDI 的 25 个（665 行）生卒年两边都有、相差不超过 1 年，看名字基本都是同一个人（多半是来源写了中间名，MB 没写）。IMSLP 的年份检查本来就宽：只要作品年份落在 MB 生年加 5 到卒年加 10 之间就算一致，一个活跃几十年的同时代人很容易通过；MB 只有生年时更宽，任何晚于生年加 5 年的年份都算。按名字看，IMSLP 的 30 个里至少 11 个明显是另一个人（Hellemans, Thomas、Kram, Richard、Köhne, Michael、Chevalet, Albert、Alwens, Charles、Junck, Christian、Pasquil, Justin、Anderson, Ezra、Haslinger, Carl、Noll, Jürgen、Costa, Marius）。所以 IMSLP 那一列的上限偏高。
- B 的候选名字和来源完全相同，问题只是 MB 里这个人名下没有作品。只有一个候选、而且 MB 生卒年都有的那部分最可信；要不要放宽"名下必须有作品"这条规则，是作曲家层规则的改动，需要你决定，这次没有动。
- 上限即使全部捞回，也只占来源全部行的 2.40%（IMSLP）和 1.00%（GiantMIDI）；没配上的主体仍然是 MB 里本来就没有的人。所以稿子里"没配上主要是因为 MB 没有这个人"的说法，这次检查没有推翻（只看了 n_rows >= 5 的部分，n_rows < 5 的长尾没查）。
- 国籍上，没配上的作曲家里 GiantMIDI 自己也大多不知道国籍（unknown 九成以上），所以"没配上的一组国籍分布"只能看到很小的已知部分。在这部分里，美国作曲家明显偏多，德、意、奥按行明显偏少。我猜这和 MB 收录的偏好有关（欧洲艺术音乐作曲家收得多，美国的流行歌曲、拉格泰姆、沙龙作曲家收得少），但已知部分可能代表不了九成多的 unknown，也没有排除 GiantMIDI 自己标注的偏差（可比部分约有 12% 和 MB 不一致）。

