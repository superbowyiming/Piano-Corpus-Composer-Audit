# 原始数据表的来历检查

**服务于用途 A（语料库偏差分析）。** 只读检查，没有改任何匹配，没有运行外部文件夹里的任何脚本。

- 脚本：bias_data_provenance.py，SHA-256 前 8 位 **a1d1aa9c**；运行时间 2026-11-18 03:54。
- 名字（用户 2026-11-18 定的）：
  - **作者候选表**：GiantMIDI 作者候选表（2022 年仓库发布），GiantMIDI candidate list (authors' release, 2022)。文件 resources/full_music_pieces.csv。
  - **复现表**：GiantMIDI 候选表（2026 年复现），GiantMIDI candidate list (our 2026 re-run)。就是 raw/full_music_pieces.tsv。项目里其他报告和总表写的 "GiantMIDI" 都指这一份。
  - **人工核对表**：GiantMIDI 作者人工核对的作曲家表，文件 composers_manually_checked.csv。
  - 三样都不是 GiantMIDI-Piano（作者最终发布的 MIDI 语料库）。错误只算到实际出现它的那张表头上。
- 外部文件夹只读：
  - GiantMIDI：E:\Github\GiantMIDI-Piano
  - IMSLP：D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\imslp_dataset
  - git 命令都加了 --no-optional-locks，只用 remote、log、status、diff、ls-tree、grep、rev-parse、hash-object（不写对象）、config --get。
- [已核对] 表示脚本直接算出或读代码看到的；[推测] 表示推断，没有直接证据。

## 1. 文件清单

修改时间是文件系统记的最后修改时间，**不一定是生成时间**（例如从 git 检出的文件，修改时间是检出那天）。

| 文件 | 行数（不含表头） | 列 | 编码 | 大小（字节） | SHA-256 前 8 位 | 修改时间 |
|---|---|---|---|---|---|---|
| raw/imslp_piano_solo.csv | 54,203 | Work Title、Composer、Year、URL | utf-8-sig（有 BOM）；换行 CRLF | 6,630,563 | d9be9b5d | 2026-10-14 18:08 |
| raw/imslp_piano_solo_with_year.csv | 37,915 | Work Title、Composer、Year、URL | utf-8-sig（有 BOM）；换行 CRLF | 4,992,931 | 3b986338 | 2026-10-14 18:26 |
| raw/maestro-v3.0.0.csv | 1,276 | canonical_composer、canonical_title、split、year、midi_filename、audio_filename、duration | utf-8；换行 LF | 298,977 | cb88a64a | 2020-11-27 11:33 |
| raw/full_music_pieces.tsv | 213,556 | surname、firstname、music、nationality、birth、death | utf-8；换行 LF | 13,092,638 | 88db2e21 | 2026-09-15 20:52 |
| （外部）GiantMIDI/resources/full_music_pieces.csv | 144,079 | surname、firstname、music、nationality、birth、death | utf-8；换行 CRLF | 9,092,640 | d8c57ea3 | 2026-06-04 17:31 |
| （外部）GiantMIDI/resources/composers_manually_checked.csv | 2,786 | composer_name、nationality、birth、death | utf-8-sig（有 BOM）；换行 CRLF | 102,790 | 4841903e | 2026-06-04 17:31 |

- 作者候选表：git 里的版本（提交 3d22a5d3）是 8,948,560 字节、LF 换行；这台电脑上的文件是 9,092,640 字节、CRLF 换行，多出 144,080 字节，正好等于行数加表头 144,080（core.autocrlf = true，检出时把 LF 换成 CRLF）。所以 d8c57ea3 是检出后文件的指纹，内容和作者提交的一样，只是换行符不同。[已核对]
- 作者候选表最早出现在提交 3d22a5d3，2022-01-21 10:10:13 +0800，kongqiuqiang。
- 人工核对表：最早出现在 manual_labels/composers_manually_checked.csv（提交 f00c0723，2021-11-02 17:38:04 +0800，QiuqiangKong）；提交 3d22a5d3，2022-01-21 10:10:13 +0800，kongqiuqiang 又在 resources/ 放了一份，两份 SHA-256 都是 4841903e。
- 复现表 raw/full_music_pieces.tsv 和 GiantMIDI 文件夹里的 demo_full 2026-09-16/full_music_pieces.csv 逐字节相同（都是 88db2e21）。[已核对]
- raw/imslp_piano_solo.csv、raw/imslp_piano_solo_with_year.csv 和 IMSLP 文件夹里的同名文件逐字节相同。[已核对]
- imslp_piano_solo_with_year.csv 的 37,915 行，和 imslp_piano_solo.csv 里 Year 非空的 37,915 行，四列完全相同的集合一致。它的表头每个列名带引号，和 imslp_crawler.py 写出的格式不同，IMSLP 文件夹里没有写它的脚本，所以它是用别的工具从总表筛出来的，不是另一次抓取。[已核对：集合比较；工具是什么不知道]

## 2. 作者候选表和复现表的比较

| 表 | 行数 | 作曲家 key | 每人最多几行 | 恰好 200 行 | 超过 200 行 | 中位数 | 只有 1 行 |
|---|---|---|---|---|---|---|---|
| 作者候选表（2022） | 144,079 | 18,067 | 1,990 | 1 | 49 | 2 | 7,777 |
| 复现表（2026） | 213,556 | 27,427 | 200 | 88 | 0 | 2 | 11,998 |

- 作曲家 key（"姓, 名"，字符串完全相同）：两边都有 16,525 个；只在作者候选表 1,542 个；只在复现表 10,902 个。
- （作曲家 key, music）完全相同的行：作者候选表 144,079 行里有 119,117 行（82.67%）在复现表出现；复现表 213,556 行里有 119,117 行（55.78%）在作者候选表出现。
- 每张表内部（key, music）重复的行：作者候选表 2，复现表 0。

**只在作者候选表的作曲家，按行数前 20：**

| 作曲家 key | 行数 |
|---|---|
| Rossini, Gioacchino | 93 |
| Merenzeine, Vazel | 65 |
| Hubay, Jenö | 61 |
| Sveinbjörnsson, Sveinbjörn | 48 |
| Petrucci, Ottaviano | 42 |
| Þorsteinsson, Bjarni | 35 |
| Vincenti, Giacomo | 30 |
| Hutchins, Charles Lewis | 21 |
| Albert (guitarist), Heinrich | 19 |
| Howe, Elias | 18 |
| Quentin I, Jean-Baptiste | 18 |
| Du Chemin, Nicolas | 17 |
| Van Gilst, Daniel | 17 |
| Lehmann, Padre João Baptista | 17 |
| Playford, John | 16 |
| Garcia, José Maurício Nunes | 15 |
| Ballard I, Robert | 15 |
| Tans'ur, William | 13 |
| Peng, Ed | 13 |
| Neuber, Ulrich | 12 |

**只在复现表的作曲家，按行数前 20：**

| 作曲家 key | 行数 |
|---|---|
| Sysmoebius, Z Q | 200 |
| Randhartinger, Benedict | 200 |
| Mekaev, Alexander | 200 |
| Simpson, Cameron Lee | 200 |
| St. Pierre, Anthony | 200 |
| Folk Songs, Brazilian | 200 |
| Farn, Kat | 167 |
| Brolsma, Bruce Edward | 160 |
| Josneau, Auguste | 157 |
| Fiedorowicz, Natan | 151 |
| Pevenage, Carl Van | 123 |
| Dhanrajani, Anish | 120 |
| León Egea, Ramón | 120 |
| Drehmer, Earl Richard | 117 |
| Labrecque, Samuel | 113 |
| Nielsen, Dan Ehlert | 108 |
| Gorochnaya, Vasilisa | 108 |
| Pape, Gerard | 107 |
| Noakes, Tony | 102 |
| Rossini, Gioachino | 99 |

**两边都有、行数差最多的前 20：**

| 作曲家 key | 作者候选表行数 | 复现表行数 | 差（复现减作者） |
|---|---|---|---|
| Beatty, Stephen W. | 1,990 | 200 | -1,790 |
| Graupner, Christoph | 1,750 | 200 | -1,550 |
| Schubert, Franz | 995 | 200 | -795 |
| Bach, Johann Sebastian | 991 | 200 | -791 |
| Telemann, Georg Philipp | 955 | 200 | -755 |
| Mozart, Wolfgang Amadeus | 740 | 200 | -540 |
| Haydn, Joseph | 728 | 200 | -528 |
| Ferrari, Carlotta | 653 | 200 | -453 |
| Vivaldi, Antonio | 602 | 200 | -402 |
| Lassus, Orlande de | 591 | 200 | -391 |
| Scarlatti, Domenico | 578 | 200 | -378 |
| Handel, George Frideric | 568 | 200 | -368 |
| Strauss Jr., Johann | 489 | 200 | -289 |
| Bachlund, Gary | 477 | 200 | -277 |
| Liszt, Franz | 457 | 200 | -257 |
| Caldini, Fulvio | 1 | 200 | +199 |
| Anzoletti, Marco | 4 | 200 | +196 |
| Burnell, Paul | 5 | 200 | +195 |
| Stankovych, Tatiana | 5 | 200 | +195 |
| Messerschmidt, Hans Jorgen | 8 | 200 | +192 |

复现表里恰好 200 行的 88 位，在作者候选表里有 49 位超过 200 行。作者候选表超过 200 行的共 49 位，复现表 0 位。原因见第 6.1 节。

## 3. 是不是只有钢琴曲（关键词粗查）

**这只是粗略证据。** 标题里出现 Song、Organ 之类的词，不一定说明不是钢琴曲（例如钢琴改编的歌曲、写给"organ or piano"的曲子）；没出现也不说明就是钢琴独奏。匹配不分大小写，按词首匹配（Symphony 也算 Symphonie，Lied 也算 Lieder）。"without words"、"ohne Worte"、"sans paroles"（连同前面的 Song、Lied、Romance、Chanson）先从标题里去掉再匹配。

IMSLP 用的标题是 src_title（URL 解码、去掉末尾 "(作曲家)"）。两张 GiantMIDI 表的 music 列，按 dataset.py 的代码也是 IMSLP 作品页的页名去掉 "(姓, 名)"，所以三者是同一种标题。

| 词 | 正则 | 作者候选表 | 复现表 | imslp_piano_solo（src_title） |
|---|---|---|---|---|
| Symphony | `\bsymphon` | 1,843（1.28%） | 2,245（1.05%） | 38（0.07%） |
| Quartet | `\bquartet` | 2,839（1.97%） | 3,615（1.69%） | 3（0.01%） |
| Trio | `\btrios?\b` | 2,974（2.06%） | 3,056（1.43%） | 41（0.08%） |
| Concerto | `\bconcert[oi]\b` | 3,996（2.77%） | 4,820（2.26%） | 28（0.05%） |
| Mass | `\bmass(?:e\|es)?\b` | 377（0.26%） | 479（0.22%） | 1（0.00%） |
| Opera | `\bopera\b` | 124（0.09%） | 189（0.09%） | 55（0.10%） |
| Cantata | `\bcantat` | 195（0.14%） | 265（0.12%） | 5（0.01%） |
| Song | `\bsongs?\b` | 1,815（1.26%） | 2,602（1.22%） | 219（0.40%） |
| Lied | `\blied(?:er)?\b` | 1,419（0.98%） | 1,986（0.93%） | 86（0.16%） |
| Choir | `\bchoir` | 55（0.04%） | 42（0.02%） | 1（0.00%） |
| Chorus | `\bchorus` | 110（0.08%） | 141（0.07%） | 8（0.01%） |
| Orchestra | `\borchest` | 462（0.32%） | 748（0.35%） | 1（0.00%） |
| Violin | `\bviolin` | 4,256（2.95%） | 4,727（2.21%） | 21（0.04%） |
| Cello | `\b(?:violon)?cell(?:o\|os\|i)\b` | 1,719（1.19%） | 1,901（0.89%） | 6（0.01%） |
| Flute | `\bflut` | 1,621（1.13%） | 1,893（0.89%） | 19（0.04%） |
| Organ | `\borgan\b` | 1,040（0.72%） | 1,127（0.53%） | 11（0.02%） |
| Guitar | `\bguitar` | 500（0.35%） | 1,093（0.51%） | 15（0.03%） |
| Voice | `\bvoices?\b` | 258（0.18%） | 340（0.16%） | 42（0.08%） |
| Quintet（Claude 补） | `\bquintet` | 876（0.61%） | 1,156（0.54%） | 6（0.01%） |
| Sextet（Claude 补） | `\bsextet` | 145（0.10%） | 176（0.08%） | 0（0.00%） |
| Octet（Claude 补） | `\boctet` | 58（0.04%） | 73（0.03%） | 0（0.00%） |
| Duet（Claude 补） | `\bduets?\b` | 816（0.57%） | 565（0.26%） | 14（0.03%） |
| 4 Hands（Claude 补） | `\b(?:4\|four) hands\b` | 50（0.03%） | 119（0.06%） | 2（0.00%） |
| Viola（Claude 补） | `\bviolas?\b` | 759（0.53%） | 857（0.40%） | 6（0.01%） |
| Clarinet（Claude 补） | `\bclarinet` | 667（0.46%） | 760（0.36%） | 1（0.00%） |
| Harp（Claude 补） | `\bharps?\b` | 325（0.23%） | 333（0.16%） | 21（0.04%） |
| Motet（Claude 补） | `\bmotet` | 236（0.16%） | 163（0.08%） | 0（0.00%） |
| Requiem（Claude 补） | `\brequiem` | 189（0.13%） | 258（0.12%） | 12（0.02%） |
| Oratorio（Claude 补） | `\boratori` | 25（0.02%） | 22（0.01%） | 3（0.01%） |
| Psalm（Claude 补） | `\bpsalm` | 343（0.24%） | 591（0.28%） | 19（0.04%） |
| **至少命中一个** |  | **25,386（17.62%）** | **31,474（14.74%）** | **673（1.24%）** |
| 只算用户给的 18 个词 |  | 22,353 | 27,711 | 590 |

Claude 补的词：Quintet、Sextet、Octet、Duet、4 Hands、Viola、Clarinet、Harp、Motet、Requiem、Oratorio、Psalm。IMSLP 有 0 行的 URL 末尾不是 "(Composer)"，这些行的 src_title 就是整个页名。

**作者候选表：随机 20 行命中的（随机种子 20261118）**

| 作曲家 key | music | 命中的词 |
|---|---|---|
| Abt, Franz | 3 Lieder, Op.417 | Lied |
| Andersen, Joachim | 24 Etudes for Flute, Op.21 | Flute |
| Bartók, Béla | Piano Concerto No.1, Sz.83 | Concerto |
| Beatty, Stephen W. | Orchestral Aperture, Op.15 | Orchestra |
| Chvála, Emanuel | Piano Trio | Trio |
| Dvořák, Antonín | Biblical Songs, Op.99 | Song |
| Falckenhagen, Adam | 6 Concerti | Concerto |
| Fesca, Friedrich Ernst | String Quartet, Op.4 | Quartet |
| Fine, Vivian | 4 Elizabethan Songs | Song |
| Haydn, Joseph | Symphony No.27 in G major, Hob.I:27 | Symphony |
| Honegger, Arthur | Mouvement symphonique No.3, H.83 | Symphony |
| Kodály, Zoltán | Sonata for Solo Cello, Op.8 | Cello |
| Loeillet, John | Trio Sonata in C minor, Op.2 No.6 | Trio |
| Nielsen, Carl | Violin Sonata No.1, Op.9 | Violin |
| Prout, Ebenezer | Flute Sonata, Op.17 | Flute |
| Stanchinsky, Aleksey | Piano Trio in D major | Trio |
| Tapray, Jean-François | 2 Keyboard Trios, Op.23 | Trio |
| Tosi, Pier Francesco | Cantate da camera, Op.2 | Cantata |
| Tricklir, Jean Balthasar | Cello Concerto in G major | Concerto、Cello |
| Wilm, Nicolai von | 4 Lieder, Op.216 | Lied |

**复现表：随机 20 行命中的（随机种子 20261118）**

| 作曲家 key | music | 命中的词 |
|---|---|---|
| Adam, Louis | Symphonie concertante, Op.5 | Symphony |
| Barbella, Emanuele | Sonata for 2 Violins in C major | Violin |
| Blodek, Vilém | Flute Concerto in D major | Concerto、Flute |
| Bomtempo, João Domingos | 3 Piano Quintets, B67-69 | Quintet |
| Caldara, Antonio | Trio Sonata in E minor, Op.1 No.5 | Trio |
| Dijk, Jan van | Viola d'amore a chiavi Sonata, Op.1212 | Viola |
| Dimitrescu, Constantin | String Quartet No.2, Op.26 | Quartet |
| Dotzauer, Friedrich | 12 Exercises for Cello, Op.70 | Cello |
| Ehrenhardt, Johann Franz | Mass in C major, A-Ed A 26 | Mass |
| Foote, Arthur | Benedicite, omnia opera | Opera |
| Hamerik, Asger | Requiem, Op.34 | Requiem |
| Haydn, Joseph | Baryton Trio in D major, Hob.XI:74 | Trio |
| Hindemith, Paul | Violin Sonata in C major | Violin |
| Lamare, Jacques-Michel Hurel de | Cello Concerto No.3 | Concerto、Cello |
| Lindpaintner, Peter Joseph von | String Quartet No.1, Op.30 | Quartet |
| Merkel, Gustav Adolf | 4 Organ Trios, Op.39 | Trio、Organ |
| Molter, Johann Melchior | Flute Concerto in G major, MWV 6.15 | Concerto、Flute |
| Saldiën, Jacques | Ave Maria for 3 Voices | Voice |
| Wendling, Johann Baptist | 6 Trios, GUN 8 | Trio |
| Zapata Serna, Santiago | Allegro moderato for String Orchestra, Op.8 | Orchestra |

## 4. imslp_piano_solo.csv 的行在两张 GiantMIDI 表里出现了多少

作曲家 key（IMSLP 的 Composer 原样，对 GiantMIDI 的 "姓, 名"）和标题都完全相同才算，不做任何规范化。

| 表 | 作曲家 key 在表里的行 | src_title 相同 | Work Title 相同 | 两者之一 |
|---|---|---|---|---|
| 作者候选表 | 42,302（78.04%） | 27,797（51.28%） | 12,234（22.57%） | 28,140（51.92%） |
| 复现表 | 53,285（98.31%） | 49,236（90.84%） | 24,289（44.81%） | 49,253（90.87%） |

分母是 imslp_piano_solo.csv 的 54,203 行。

## 5. 国籍和生卒年

"标错"的口径：nationality 写 British，但阶段 3 作曲家总表的 nationality_approx 不是 United Kingdom、England、Scotland、Wales、Northern Ireland、Ireland。MB 的国家只来自 usable_for_corpus = yes 的阶段 1 匹配（composer_map_giantmidi.csv），那张表的 key 是复现表的 key。注意：移民作曲家（例如生在德国、在英国发展）按这个口径也会算"标错"，不一定是错。

### 5.1 怎么连到 MB

- 作者候选表：key 格式和复现表相同，直接按 key 连。18,067 个 key 里 6,090 个连上有国家的 MB 作曲家；1,542 个 key 复现表里没有，所以连不上；其余是复现表里有、但阶段 1 没配上或配上了没有国家。
- 人工核对表：composer_name 是 "名 姓"。做法：把两张候选表的全部 key 用阶段 1 的 flip_comma_name 翻成 "名 姓"，两边都用阶段 1 的 normalize 规范化后比。2,786 个名字里：对上恰好一个 key 的 2,774 个；对上多个 key 的 5 个；一个都对不上的 7 个；对上一个 key、但那个 key 同时被别的名字对上的 0 个。只用 2,774 个一对一的；其中 1,510 个连上有国家的 MB 作曲家。

### 5.2 British 但 MB 不是英国或爱尔兰

| 表 | 连上有国家的 MB 作曲家 | 其中标 British | British 但 MB 不是英国或爱尔兰 | 行数 |
|---|---|---|---|---|
| 作者候选表 | 6,090 | 320 | 32 | 2,776 |
| 复现表 | 7,234 | 463 | 88 | 4,589 |
| 人工核对表 | 1,510 | 130 | 12 | （没有行数） |

两张候选表都标错的 26 位；只有作者候选表标错的 6 位；只有复现表标错的 62 位。

**作者候选表：按行数前 30**

| 作曲家 key | 行数 | MB 的国家 | MB 生卒年 |
|---|---|---|---|
| Bach, Johann Sebastian | 991 | Germany | 1685-1750 |
| Saint-Saëns, Camille | 290 | France | 1835-1921 |
| Praeger, Ferdinand | 261 | Germany | 1815-1891 |
| Massenet, Jules | 260 | France | 1842-1912 |
| Brahms, Johannes | 160 | Germany | 1833-1897 |
| Fauré, Gabriel | 125 | France | 1845-1924 |
| Onslow, George | 115 | France | 1784-1853 |
| Poulenc, Francis | 114 | France | 1899-1963 |
| Satie, Erik | 83 | France | 1866-1925 |
| Berlioz, Hector | 69 | France | 1803-1869 |
| Ravel, Maurice | 57 | France | 1875-1937 |
| Albert, Eugen d' | 37 | Germany | 1864-1932 |
| Messager, André | 32 | France | 1853-1929 |
| Stravinsky, Igor | 32 | Russia | 1882-1971 |
| Thomas, Ambroise | 30 | France | 1811-1896 |
| Henschel, George | 26 | Germany | 1850-1934 |
| Dieren, Bernard van | 25 | Netherlands | 1887-1936 |
| Benedict, Julius | 23 | Germany | 1804-1885 |
| Lenepveu, Charles-Ferdinand | 12 | France | 1840-1910 |
| Erlanger, Frédéric d' | 8 | France | 1868-1943 |
| Hopekirk, Helen | 8 | United States | 1856-1945 |
| Herschel, William | 4 | Germany | 1738-1822 |
| Haigh, Thomas | 3 | Austria | 1769-1808 |
| Janiewicz, Feliks | 2 | Poland | 1762-1848 |
| Archer, Frederic | 2 | United States | 1838-1901 |
| Barthélémon, François-Hippolyte | 1 | France | 1741-1808 |
| King of France, Louis XIII | 1 | France | 1601-1643 |
| Cramer, Wilhelm | 1 | Germany | 1746-1799 |
| Luther, Martin | 1 | Germany | 1483-1546 |
| Seiber, Mátyás | 1 | Hungary | 1905-1960 |

**复现表：按行数前 30**

| 作曲家 key | 行数 | MB 的国家 | MB 生卒年 |
|---|---|---|---|
| Haydn, Joseph | 200 | Austria | 1732-1809 |
| Mozart, Wolfgang Amadeus | 200 | Austria | 1756-1791 |
| Schubert, Franz | 200 | Austria | 1797-1828 |
| Strauss Jr., Johann | 200 | Austria | 1825-1899 |
| Massenet, Jules | 200 | France | 1842-1912 |
| Saint-Saëns, Camille | 200 | France | 1835-1921 |
| Bach, Johann Sebastian | 200 | Germany | 1685-1750 |
| Beethoven, Ludwig van | 200 | Germany | 1770-1827 |
| Praeger, Ferdinand | 200 | Germany | 1815-1891 |
| Tosti, Francesco Paolo | 200 | Italy | 1846-1916 |
| Hummel, Johann Nepomuk | 168 | Austria | 1778-1837 |
| Brahms, Johannes | 161 | Germany | 1833-1897 |
| Zelenka, Jan Dismas | 154 | Czechia | 1679-1745 |
| Fauré, Gabriel | 137 | France | 1845-1924 |
| Poulenc, Francis | 131 | France | 1899-1963 |
| Sibelius, Jean | 130 | Finland | 1865-1957 |
| Chopin, Frédéric | 127 | Poland | 1810-1849 |
| Onslow, George | 121 | France | 1784-1853 |
| Ravel, Maurice | 84 | France | 1875-1937 |
| Satie, Erik | 84 | France | 1866-1925 |
| Rachmaninoff, Sergei | 80 | Russia | 1873-1943 |
| Indy, Vincent d' | 77 | France | 1851-1931 |
| Goria, Alexandre Édouard | 75 | France | 1823-1860 |
| Čiurlionis, Mikalojus Konstantinas | 74 | Lithuania | 1875-1911 |
| Wellesz, Egon | 72 | Austria | 1885-1974 |
| Berlioz, Hector | 70 | France | 1803-1869 |
| Bigaglia, Diogenio | 58 | Italy | 1676-1745 |
| Wagner, Richard | 55 | Germany | 1813-1883 |
| Johanna, Maria Antonia Josepha | 51 | France | 1755-1793 |
| Agnew, Roy | 44 | Australia | 1891-1944 |

**人工核对表：全部（行数取作者候选表的行数，作者候选表没有就取复现表的）**

| 作曲家 key | 人工核对表的名字 | 行数 | MB 的国家 | MB 生卒年 |
|---|---|---|---|---|
| Praeger, Ferdinand | Ferdinand Praeger | 261 | Germany | 1815-1891 |
| Brahms, Johannes | Johannes Brahms | 160 | Germany | 1833-1897 |
| Poulenc, Francis | Francis Poulenc | 114 | France | 1899-1963 |
| Messager, André | André Messager | 32 | France | 1853-1929 |
| Dieren, Bernard van | Bernard van Dieren | 25 | Netherlands | 1887-1936 |
| Benedict, Julius | Julius Benedict | 23 | Germany | 1804-1885 |
| Lenepveu, Charles-Ferdinand | Charles-Ferdinand Lenepveu | 12 | France | 1840-1910 |
| Hopekirk, Helen | Helen Hopekirk | 8 | United States | 1856-1945 |
| Lacroix, Eugène | Eugène Lacroix | 8 | France | 1858-1950 |
| Morgan, George Washbourne | George Washbourne Morgan | 7 | United States | 1822-1892 |
| Collin, Charles | Charles Collin | 4 | France | 1827-1911 |
| King of France, Louis XIII | Louis XIII King of France | 1 | France | 1601-1643 |

### 5.3 作者候选表标错的，人工核对表改了没有

作者候选表标错的 32 位里：人工核对表里找不到（或没能一对一连上）的 15 位；改成和 MB 一致的 8 位；改了但仍和 MB 不一致（含 unknown 和对照表外的值）的 0 位；仍是 British 的 9 位。国籍形容词和 MB 国家的对照表沿用 out/bias_chapter/unmatched_check.md C.2 节的严格口径。

**人工核对后仍不对的（全部）：**

| 作曲家 key | 作者候选表行数 | 人工核对表的国籍 | MB 的国家 | 情况 |
|---|---|---|---|---|
| Praeger, Ferdinand | 261 | British | Germany | 仍是 British |
| Brahms, Johannes | 160 | British | Germany | 仍是 British |
| Poulenc, Francis | 114 | British | France | 仍是 British |
| Messager, André | 32 | British | France | 仍是 British |
| Dieren, Bernard van | 25 | British | Netherlands | 仍是 British |
| Benedict, Julius | 23 | British | Germany | 仍是 British |
| Lenepveu, Charles-Ferdinand | 12 | British | France | 仍是 British |
| Hopekirk, Helen | 8 | British | United States | 仍是 British |
| King of France, Louis XIII | 1 | British | France | 仍是 British |

人工核对表里找不到的：Albert, Eugen d'（37 行）；Archer, Frederic（2 行）；Barthélémon, François-Hippolyte（1 行）；Berlioz, Hector（69 行）；Bustijn, Pieter（1 行）；Cramer, Wilhelm（1 行）；Erlanger, Frédéric d'（8 行）；Gardner, James（1 行）；Haigh, Thomas（3 行）；Henschel, George（26 行）；Herschel, William（4 行）；Janiewicz, Feliks（2 行）；Luther, Martin（1 行）；Seiber, Mátyás（1 行）；Thomas, Ambroise（30 行）。

### 5.4 生卒年明显不可能的

按作曲家算（每个 key 只有一组生卒年，脚本已断言）。unknown 不算问题；"不是四位数"指既不是 unknown 也不是四位数字。

| 问题 | 作者候选表 | 复现表 | 人工核对表 |
|---|---|---|---|
| 卒年早于生年 | 0（0 行） | 0（0 行） | 0 |
| 寿命超过 110 年 | 84（782 行） | 97（1,612 行） | 0 |
| 生年或卒年晚于 2026 | 0（0 行） | 0（0 行） | 0 |
| 不是 unknown 却不是四位数 | 0（0 行） | 0（0 行） | 141 |

**寿命超过 110 年：作者候选表，前 10**

| 作曲家 key | 行数 | birth | death |
|---|---|---|---|
| Byrd, William | 198 | 1623 | 1911 |
| Xavier, José Maria | 85 | 1000 | 1819 |
| Quiroz, Manuel José de | 68 | 1765 | 2014 |
| Cavalcanti, Aurélio | 30 | 1000 | 1874 |
| Cambini, Giuseppe Maria | 29 | 1746 | 2019 |
| Babell, William | 27 | 1723 | 2011 |
| Brumel, Antoine | 24 | 1510 | 2013 |
| Ockeghem, Johannes | 21 | 1497 | 1913 |
| Le Jeune, Claude | 18 | 1600 | 2010 |
| Binchois, Gilles | 18 | 1460 | 2014 |

**寿命超过 110 年：复现表，前 10**

| 作曲家 key | 行数 | birth | death |
|---|---|---|---|
| Byrd, William | 200 | 1623 | 2013 |
| Milhaud, Darius | 200 | 1500 | 1892 |
| Goudimel, Claude | 178 | 1572 | 1911 |
| Le Jeune, Claude | 120 | 1600 | 2020 |
| Binchois, Gilles | 102 | 1460 | 2022 |
| Quiroz, Manuel José de | 69 | 1765 | 2014 |
| Ockeghem, Johannes | 51 | 1497 | 2016 |
| Brumel, Antoine | 34 | 1510 | 2020 |
| Babell, William | 30 | 1723 | 2020 |
| Martín y Coll, Antonio | 30 | 1730 | 2017 |

**不是 unknown 却不是四位数：人工核对表，前 10**

| 名字 | （没有行数，按名字排） | birth | death |
|---|---|---|---|
| Adrián Antonio Cuello Piraquibis |  | 1975 | - |
| Aitor Merino Martínez |  | 1995 | - |
| Alan Belkin |  | 1951 | - |
| Albin Fries |  | 1955 | - |
| Alden Jenks |  | 1940 | - |
| Aleksander Lesniczuk |  | 1951 | - |
| Alessandro Giannotti |  | 1968 | - |
| Alessandro Grego |  | 1969 | - |
| Alexander Efimoff |  | 1991 | - |
| Ali Riza Saral |  | 1960 | - |

### 5.5 人工核对表在作者流程里是干什么用的

只看仓库里的 README、文档和引用它的代码：

- 上游代码里引用它的地方：`930d535a:calculate_statistics.py:361:    csv_path = 'manual_labels/composers_manually_checked.csv'`
- calculate_statistics.py 的 plot_nationalities 读它，画作曲家国籍的柱状图（输出 results/nationalities.pdf）；函数说明写着 "All composers nationalities, birhs, and deaths are manually checked."。[已核对：读代码]
- 上游 README 写 GiantMIDI-Piano 有 "10,855 MIDI files of 2,786 composers"；人工核对表正好 2,786 行。所以它很可能是最终语料库里那 2,786 位作曲家的人工核对名单，用于论文里的国籍统计。[推测：只是数字相同]
- 仓库里没有代码用它去改写候选表的 nationality、birth、death；dataset.py 不读它。[已核对：上游代码里只有上面这一处引用]

## 6. 生成脚本

### 6.1 GiantMIDI 文件夹

**git 状态** [已核对]

```
origin	https://github.com/superbowyiming/GiantMIDI-Piano.git (fetch)
origin	https://github.com/superbowyiming/GiantMIDI-Piano.git (push)
upstream	https://github.com/bytedance/GiantMIDI-Piano.git (fetch)
upstream	https://github.com/bytedance/GiantMIDI-Piano.git (push)
```

- 工作区：git status 有 0 处未提交的改动，也就是你的改动都已提交。
- 上游（bytedance）最后一个提交是 930d535a（2022-01-21）。之后是你的 5 个提交：

| 提交 | 日期 | 作者 | 说明 |
|---|---|---|---|
| 104bb00b | 2026-09-22 | superbowyiming | a |
| f77174d0 | 2026-09-16 | superbowyiming | k |
| 8fe5c332 | 2026-09-16 | superbowyiming | add non-English alphabet composers |
| 6be70a9a | 2026-09-15 | superbowyiming | try |
| bbb31759 | 2026-06-04 | superbowyiming | Create project_structure.txt |

- 和上游 930d535a 比，改动的文件（不列 demo_full 2026-09-16/ 下缓存的 34,430 个 IMSLP 页和 Wikipedia 页）：

| 状态 | 文件 |
|---|---|
| A | All_Composers_by_Country.csv |
| A | IMSLP Parsel.py |
| A | _tmp.html |
| M | dataset.py |
| A | demo_full 2026-09-16/Category_Composers.html |
| A | demo_full 2026-09-16/composer_country_comparison.tsv |
| A | demo_full 2026-09-16/composer_country_differences.tsv |
| A | demo_full 2026-09-16/composer_metadata_comparison.tsv |
| A | demo_full 2026-09-16/full_music_pieces.csv |
| A | full_music_pieces_youtube_similarity_pianosoloprob_split.csv |
| A | project_structure.txt |
| A | scripts/compare_composer_metadata.py |
| A | scripts/compare_composers_by_country.py |

  - M 是修改，A 是新加。代码只改了 dataset.py；新加的 .py 有 IMSLP Parsel.py（用 IMSLP API 取一个作品页的 wikitext、打印前 1000 字，不写文件）和 scripts/ 下两个比较脚本（把生成的表和参考表按作曲家比国籍、生卒年），都不参与生成复现表。
  - 根目录的 full_music_pieces_youtube_similarity_pianosoloprob_split.csv 是你在 6be70a9a 加的；按原始字节算的 git 对象号和上游 resources/ 下同名文件的对象号相同，也就是同一份内容（LF 换行）。[已核对]

**dataset.py 的改动，逐处列出**（`git diff 930d535a HEAD -- dataset.py`，共 12 处）[已核对：读 diff]

| # | 上游行号 | 现在行号 | 改了什么 |
|---|---|---|---|
| 1 | 7 | 7 | 开头的 import：加了 urllib.request 和 quote；NLTK 多下载 punkt_tab、averaged_perceptron_tagger_eng 两个资源（新版 NLTK 要的名字）。 |
| 2 | 24 | 28 | 新增三个函数：download_url（用 urllib 下载，User-Agent 写 Mozilla/5.0，失败重试 3 次，仍失败就抛异常）；normalize_wikipedia_url（见第 6 处）；read_text_file（按 utf-8、utf-8-sig、gbk、gb18030、cp1252、latin-1 的顺序试着解码，都不行就 utf-8 替换乱码）。 |
| 3 | 37 | 88 | download_imslp_htmls：Category:Composers 页用 download_url 下载，存成 Category_Composers.html（Windows 文件名不能有冒号）；读文件改用 read_text_file；作曲家按首字母分组的键从 A 到 Z 扩到所有 \uXXXX 形式的键（带重音的首字母，对应提交 8fe5c332 "add non-English alphabet composers"）。 |
| 4 | 73 | 134 | download_imslp_htmls：每位作曲家页的 wget 改成 download_url；文件已存在就跳过（可以断点续跑）；下载失败打印 SKIP 后继续。 |
| 5 | 88 | 156 | download_wikipedia_htmls：列 htmls/ 时只取文件，不取文件夹。 |
| 6 | 102 | 173 | download_wikipedia_htmls：读 IMSLP 页改用 read_text_file；IMSLP 页上 "Detailed biography" 的链接先经 normalize_wikipedia_url：http 改 https，去掉 "en:" 前缀，wiki/ 后面如果有冒号就只取冒号后的部分，最后一律拼成 en.wikipedia.org 的地址（所以原来指向别的语言版 Wikipedia 的链接，会变成英文版同名页）；已存在就跳过；失败打印后继续。 |
| 7 | 127 | 206 | create_meta_csv：列 htmls/ 时只取文件，不取文件夹。 |
| 8 | 167 | 249 | get_composer_info_from_wikipedia：读文件改用 read_text_file。判断国籍和生卒年的逻辑一行没改。 |
| 9 | 216 | 297 | get_music_names_from_imslp：读文件改用 read_text_file。 |
| 10 | 252 | 332 | get_music_names_from_imslp 的翻页（"next 200"）：wget 改成 download_url 写到 _tmp.html；下载失败打印 "Skip IMSLP pagination page" 后继续（上游用 os.system 调 wget，失败时同样不报错）。 |
| 11 | 268 | 351 | write_meta_dict_to_csv：写文件指定 encoding='utf-8'、newline=''。 |
| 12 | 280 | 363 | read_csv_to_meta_dict：读文件指定 encoding='utf-8'、errors='replace'。 |

**候选表是怎么生成的**（create_meta_csv）[已核对：读代码，上游和你的版本这部分逻辑相同]

- 写表的是 dataset.py 的 create_meta_csv，输出 workspace/full_music_pieces.csv，tab 分隔，列 surname、firstname、music、nationality、birth、death。函数说明写着 "This csv collects 144,079 music pieces"，和作者候选表的行数相同。
- 作曲家：download_imslp_htmls 下载 IMSLP 的 Category:Composers 页，从页里的 JavaScript 数据取全部 "姓, 名"，再逐个下载作曲家分类页（https://imslp.org/wiki/Category:姓,_名）。surname、firstname 来自这个文件名。
- music：get_music_names_from_imslp 从作曲家分类页里取所有 class 为 categorypagelink 的链接的 title（即作品页名），再去掉末尾的 "(姓, 名)"。只看 catpagejs 脚本之前的部分。页上有 "next 200" 链接就下载下一页，递归地读下去。它不判断是不是钢琴曲，作曲家分类页上的全部作品都收。
- nationality、birth、death：download_wikipedia_htmls 在 IMSLP 作曲家页上找 "Detailed biography" 的链接，下载那个 Wikipedia 页。get_composer_info_from_wikipedia 只读 Wikipedia 页源码里的 wgCategories（页面底部分类表的机器版本），把全部分类名连成一句话，用 NLTK 分词、标词性，然后：
  - nationality = 第一个被标成形容词（JJ）、而且在 config.py 的 nationalities 列表里的词；
  - 所有被标成数字（CD）的词取前 4 位，落在 1000 到 9999 的都算年份；排序后最小的是 birth，第二小的是 death；
  - 没有 Wikipedia 页、页里没有 wgCategories、或者找不到，就写 unknown（年份少于 2 个时 birth 和 death 都写 unknown）。
- 分类表里不只有"波兰作曲家"这类内容分类，还有 Wikipedia 自己的维护分类，例如 "Use British English from July 2019"（这篇条目用英式拼写）、"Use dmy dates from November 2025"（日期格式）、"Pages with German IPA"。代码不区分这两种。

**British 错误的来源：看缓存的 Wikipedia 页** [已核对：读 demo_full 2026-09-16/wikipedias/ 里对应作曲家的缓存页]

下面只是近似：按分类表的顺序找第一个整词是 config.py 国籍词的分类，没有跑 NLTK 的词性标注（dataset.py 还要求这个词被标成 JJ）。

复现表标错的 88 位里，88 位有缓存的 Wikipedia 页；其中 78 位分类表里第一个带国籍词的分类是"Use British English ..."或"All Wikipedia articles written in British English"这类维护分类。按行数前 15：

| 作曲家 key | 第一个国籍词 | 它所在的分类 |
|---|---|---|
| Bach, Johann Sebastian | British | Use British English from September 2012 |
| Beethoven, Ludwig van | British | Use British English from December 2024 |
| Schubert, Franz | British | All Wikipedia articles written in British English with Oxford spelling |
| Saint-Saëns, Camille | British | Use British English from February 2015 |
| Tosti, Francesco Paolo | British | Use British English from December 2017 |
| Strauss Jr., Johann | British | Use British English from July 2022 |
| Massenet, Jules | British | Use British English from July 2014 |
| Haydn, Joseph | British | Use British English from October 2025 |
| Mozart, Wolfgang Amadeus | British | Use British English from September 2020 |
| Praeger, Ferdinand | British | 19th-century British composers |
| Hummel, Johann Nepomuk | British | Use British English from November 2013 |
| Brahms, Johannes | British | Use British English from May 2012 |
| Zelenka, Jan Dismas | British | Use British English from June 2021 |
| Fauré, Gabriel | British | Use British English from March 2012 |
| Poulenc, Francis | British | Use British English from July 2014 |

- Chopin, Frédéric：复现表写 British，作者候选表写 Polish；缓存页里第一个国籍词是 British，在分类 "Use British English from July 2019"。
- Liszt, Franz：复现表写 German，作者候选表写 Hungarian；缓存页里第一个国籍词是 German，在分类 "Pages with German IPA"。

所以：
- [已核对：读代码] British 这类错误出自 dataset.py 原本的取国籍方法：它把 Wikipedia 的维护分类（"Use British English"，说的是条目用英式拼写）当成国籍。你的改动没有碰这段逻辑。作者候选表里 Bach、Saint-Saëns 等也是 British，说明 2022 年作者自己跑时就有这个问题。
- [推测] 复现表比作者候选表多出的 British 错误（例如 Chopin、Beethoven、Mozart），最可能是 Wikipedia 页面变了：这几年更多条目加了"Use British English" 标记，或者分类表的顺序变了。代码看不出别的原因。作者 2020 到 2022 年抓的 Wikipedia 页不在仓库里，没法直接核对。
- [已核对：读代码] 生卒年也有同样的问题："Use dmy dates from November 2025" 这类维护分类里的年份也会被当成生卒年。复现表 Byrd 的 1623-2013、作者候选表的 1623-1911 都是这种情况的典型表现 [推测：没有逐个查 Byrd 的缓存页]。
- [推测] 你的改动里，normalize_wikipedia_url 把指向其他语言版 Wikipedia 的链接换成英文版同名页，可能让少数作曲家取到另一个页面；影响多大没有算。

**每人最多 200 行是怎么来的**

- [已核对：读代码] 上游代码没有 200 行上限：IMSLP 分类页每页列 200 个作品，代码看到 "next 200" 就下载下一页、递归读下去。作者候选表有 49 位超过 200 行（Bach 991 行）。
- [已核对] 复现表恰好 200 行的 88 位里，88 位有缓存的 IMSLP 作曲家页，其中 87 位的页上（catpagejs 之前）确实有 "next 200" 链接，也就是说下一页存在，代码也会去下载。
- [已核对] 翻页下载写到 GiantMIDI 文件夹根目录的 _tmp.html（每次覆盖）。留下的这个文件 1,410 字节，是 gzip 压缩的，解压后标题是 "IMSLP - Bot Check"，是 IMSLP 的人机验证页，不是作品列表。修改时间 2026-09-15 20:52，和复现表的修改时间同一分钟。
- [已核对：读代码] download_url 用 urllib 下载，不处理 gzip；read_text_file 解不出 utf-8 时会退到别的编码，得到乱码；乱码里找不到作品链接，于是这一页贡献 0 行，而且不报错。
- [推测] 所以 200 行上限不是上游代码本来就有的，也不是你改动的逻辑造成的，而是 2026 年复现时 IMSLP 对翻页请求返回了人机验证页（只有最后一次翻页留下了证据，前面的翻页是不是都被拦，只能从"没有一个人超过 200 行"推断）。上游用 wget 时如果遇到同样的验证页，结果也会一样。

**另一个上游代码的问题：只有一个名字的作曲家** [已核对：读代码；行数是脚本算的]

- create_meta_csv 里，文件名不能按 ", " 拆成姓和名的（例如 "Abing.html"、"Anglicanus.html"），surname 和 firstname 不会被重新赋值，沿用上一位作曲家的值。所以这些页上的作品被记到按字母排在它前面的那位作曲家名下，国籍和生卒年也用那位的；去掉 "(姓, 名)" 的那一步也对不上，作品名末尾会留下 "(Abing)" 这样的括号。上游和你的版本这里一样。
- 复现时缓存的 IMSLP 页里，这种只有一个名字的有 442 个。按代码的排序找"排在前面的那位"，再看他名下有没有末尾是 "(这个名字)" 的作品：复现表里 438 个单名页的 2,195 行确实记在前一位作曲家名下 [已核对]。例："Abing" 的 3 行记在 Abig, Adolphé 名下；"Accademico Bizzarro Capriccioso" 的 3 行记在 Abutkov, Aleksey 名下；"Adalbert of Prague" 的 1 行记在 Adair, Mildred 名下；"Adelene" 的 1 行记在 Adelburg, August 名下；"Albertin" 的 9 行记在 Alberti, Luigi de 名下。
- 只按 music 末尾是 "(这些名字之一)" 粗数：作者候选表 826 行，复现表 2,199 行。这是上限：作曲家分类页上也列着他改编别人的作品，页名末尾是原作者，可能正好是这些名字之一。作者候选表没有缓存页，没法按排序精确核对。

### 6.2 IMSLP 文件夹

[已核对：读代码] 写 imslp_piano_solo.csv 的是 imslp_crawler.py（OUTPUT_FILE = "imslp_piano_solo.csv"），文件夹里只有这一个脚本：

- 钢琴独奏的范围：用 IMSLP 的 MediaWiki API（https://imslp.org/api.php，list=categorymembers）取 **Category:For_piano** 里命名空间 0 的全部页面（作品页）。分类本身的含义是 IMSLP 定的，这里没有核对。
- 再按批（每批 50 页）用 API 取每页的 wikitext，从 GeneralInformation 模板里取字段：
  - 必须有 Instrumentation 字段；它（转小写后）含有 arr、4 hands、2 pianos、duet、orchestra、strings 任何一个子串的，丢掉。注意这是子串匹配，例如 "arr" 也会挡掉含有这三个字母的其他词。
  - Work Title：模板的 Work Title 字段（去掉 wiki 标记）。所以它没有作品号，作品号在页名里。
  - Composer：模板的 Composer 字段；没有就取页名末尾括号里的名字。
  - Year：依次取 "Year/Date of Composition"、"First Publication"、"Year of First Publication"，取到第一个非空的为止。**所以 Year 有时是创作年份，有时是首次出版信息**，这就是 CLAUDE.md 第 5 节里看到 "1830 Mainz: Schott" 这类值的原因。
  - URL：https://imslp.org/wiki/ 加页名（空格换下划线，再 URL 编码）。
- 没有每位作曲家的行数上限，也不碰 Wikipedia 和 YouTube，没有国籍和生卒年。
- 和 GiantMIDI 的 dataset.py 比：两者都从 IMSLP 出发，但代码没有共用部分。dataset.py 是下载 HTML 页面、从作曲家分类页取全部作品，不分乐器；imslp_crawler.py 用 API、从 Category:For_piano 取作品、按 Instrumentation 过滤。GiantMIDI 文件夹里的 IMSLP Parsel.py（取一个作品页的 wikitext 打印出来）和 imslp_crawler.py 用同样的 API 和请求头写法，看起来是它的试验版。[推测]
- IMSLP 文件夹里没有生成 imslp_piano_solo_with_year.csv 的脚本（见第 1 节）。

### 6.3 读过的文件（方便引用确切版本）

| 完整路径 | 修改时间 | SHA-256 前 8 位 | 读了什么 |
|---|---|---|---|
| E:\Github\GiantMIDI-Piano\dataset.py | 2026-09-16 00:09 | e2c84557 | 全文 |
| E:\Github\GiantMIDI-Piano\config.py | 2026-06-04 17:31 | 24545ae5 | 全文（用 ast 读出国籍列表，没有 import） |
| E:\Github\GiantMIDI-Piano\README.md | 2026-06-04 17:31 | f0d277d3 | 全文 |
| E:\Github\GiantMIDI-Piano\calculate_statistics.py | 2026-06-04 17:31 | e9d901a5 | plot_nationalities 一段和 grep |
| E:\Github\GiantMIDI-Piano\IMSLP Parsel.py | 2026-06-04 18:08 | 0b763c29 | 全文 |
| E:\Github\GiantMIDI-Piano\scripts\compare_composer_metadata.py | 2026-09-15 23:07 | f55ea081 | 全文 |
| E:\Github\GiantMIDI-Piano\scripts\compare_composers_by_country.py | 2026-09-16 00:28 | f6e30fa2 | 全文 |
| E:\Github\GiantMIDI-Piano\_tmp.html | 2026-09-15 20:52 | f3e20080 | 解压后的标题 |
| D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\imslp_dataset\imslp_crawler.py | 2026-10-14 17:18 | fc66a470 | 全文 |

另外读了：作者候选表和人工核对表（全文，只出汇总）；demo_full 2026-09-16/wikipedias/ 下复现表标错作曲家的缓存页的 wgCategories（88 个，另加 Chopin、Liszt）；demo_full 2026-09-16/htmls/ 下复现表恰好 200 行作曲家的缓存页（88 个，只找 "next 200"）；htmls/ 的文件名列表。

## 7. 结论

- **三张表各是什么、不是什么。** [已核对：读代码和计数] 作者候选表（2022）和复现表（2026）都是 dataset.py 从 IMSLP 作曲家分类页取的全部作品名单，在搜 YouTube、判断钢琴独奏之前，所以是候选名单，不是 GiantMIDI-Piano 语料库，也不只有钢琴曲：标题命中非钢琴关键词的，作者候选表 17.62%、复现表 14.74%，而 imslp_piano_solo.csv 只有 1.24%（粗略证据）。两张候选表的国籍和生卒年是从 Wikipedia 分类表自动猜的。人工核对表只有作曲家、没有作品，作者的统计脚本画国籍图时读的是它（它是不是最终语料库的作曲家名单，只是从 2,786 这个数字推测的）。imslp_piano_solo.csv 是你用 API 从 Category:For_piano 抓的，按编制字段过滤过，没有国籍和生卒年，Year 混着创作和出版信息。
- **对作者发布的数据能说什么。** [已核对] 作者候选表的自动国籍有系统性错误，原因是代码把 Wikipedia 的维护分类当成国籍。作者候选表标错的 32 位里，人工核对表能一对一连上的 17 位，改对了 8 位，仍是 British 的 9 位（其中 Benedict、Hopekirk 这类移民可能本来就算英国人，Brahms、Poulenc、Messager 明显是错的）。所以能说"作者的自动国籍不可靠，人工核对表改掉了一部分"，不能说人工核对表没有错误。
- **对复现表能说什么。** [已核对] 复现表和作者候选表不是同一份：作曲家更多（代码把首字母扩到带重音的字母；IMSLP 这几年也可能新增了作曲家，[推测]），但每人最多 200 行，原因是翻页请求拿到的是 IMSLP 的人机验证页（最后一次翻页的证据确凿，其余是推断）。所以复现表的行数不能代表作曲家的曲目多寡，它的国籍错误也比作者候选表多。本项目作曲家总表的国籍只用 MB，不受这些错误影响；但 out/bias_chapter/unmatched_check.md 的 C.4 节给 IMSLP 作曲家借用了复现表的国籍，会带上这些错误。
- **还不能说的。** 复现表多出的 British 错误是不是全由 Wikipedia 页面变化造成，作者 2020 到 2022 年抓的页面没有保存，没法证实；你记得作者回复"只提供了 dataset.py"，和仓库里有作者候选表这件事怎么对上，也还没弄清。

