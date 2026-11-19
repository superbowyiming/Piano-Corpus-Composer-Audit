# GiantMIDI-Piano 曲目清单的重建

**服务于用途 A（语料库偏差分析）。** 只读检查：外部文件夹里的脚本一个都没运行，表也没有复制进本项目，曲目清单每次在内存里重建。

- 脚本：bias_giantmidi_corpus.py，SHA-256 前 8 位 **ce622e73**；运行时间 2026-11-18 17:29。
- 外部文件夹：E:\Github\GiantMIDI-Piano（只读）。git 命令都加了 --no-optional-locks。
- 标记：[已核对] 是脚本算出或读代码看到的；[推测] 是推断；**[论文原文]** 是聊天里的 Claude 从 arXiv 2010.07061v3 和 GitHub README 查到、由用户转述的，本脚本没法核对论文本身。

**结论先写：** 按作者代码里的规则，正好得到 **10,855 首、2,786 位作曲家**，和 README 的数字相同；精选子集 7,236 首、1,787 位也相同。所以这份清单可以叫"GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）"。它只是清单，不含 MIDI 文件。

## 1. 文件清单

修改时间是这台电脑上检出文件的时间，不是作者生成表的时间。这些表的标题里有引号字符，必须关掉引号解析来读（用默认方式读 split 表只得到 143,572 行，会把若干行并到一起）。

| resources/ 下的文件 | 行数 | 作曲家 key | 列 | 编码 | 大小（字节） | SHA-256 前 8 位 | 修改时间 | 最早出现的提交 |
|---|---|---|---|---|---|---|---|---|
| full_music_pieces.csv（作者候选表） | 144,079 | 18,067 | surname、firstname、music、nationality、birth、death | utf-8；换行 CRLF | 9,092,640 | d8c57ea3 | 2026-06-04 17:31 | 3d22a5d3，2022-01-21T10:10:13+08:00，kongqiuqiang |
| full_music_pieces_youtube.csv | 143,701 | 18,067 | surname、firstname、music、nationality、birth、death、youtube_title、youtube_id | utf-8；换行 CRLF | 17,938,009 | bf417993 | 2026-06-04 17:31 | 3d22a5d3，2022-01-21T10:10:13+08:00，kongqiuqiang |
| full_music_pieces_youtube_similarity.csv | 143,701 | 18,067 | surname、firstname、music、nationality、birth、death、youtube_title、youtube_id、similarity、surname_in_youtube_title | utf-8；换行 CRLF | 19,519,129 | e04a59ab | 2026-06-04 17:31 | 85228d9d，2020-09-18T16:47:34+08:00，kongqiuqiang |
| full_music_pieces_youtube_similarity_pianosoloprob.csv | 143,701 | 18,067 | surname、firstname、music、nationality、birth、death、youtube_title、youtube_id、similarity、piano_solo_prob、audio_name、audio_duration | utf-8；换行 CRLF | 24,353,730 | 447eee95 | 2026-06-04 17:31 | 85228d9d，2020-09-18T16:47:34+08:00，kongqiuqiang |
| full_music_pieces_youtube_similarity_pianosoloprob_split.csv | 143,701 | 18,067 | surname、firstname、music、nationality、birth、death、youtube_title、youtube_id、similarity、piano_solo_prob、audio_name、audio_duration、giant_midi_piano、split、surname_in_youtube_title | utf-8；换行 CRLF | 24,973,586 | 188b28cd | 2026-06-04 17:31 | 85228d9d，2020-09-18T16:47:34+08:00，kongqiuqiang |

**两份表的关系** [已核对]：行数相同（143,701 行）、行的顺序相同，pianosoloprob 表的 12 列在 split 表里逐格相同；split 表只多了 3 列：giant_midi_piano、split、surname_in_youtube_title。这三列由 create_split.py 的 create_piano_split 写入。下面都用 split 表。

## 2. 选曲规则

规则在上游最后一个提交 930d535a 的代码里（行号是该提交里的行号）[已核对：读代码]：

| 位置 | 代码原文 | 作用 |
|---|---|---|
| dataset.py:489 | `if float(meta_dict['similarity'][n]) > 0.6:` | download_youtube：相似度严格大于 0.6 才下载音频 |
| audios_to_midis.py:54 | `if os.path.exists(mp3_path):` | calculate_piano_solo_prob：只有下载到音频的行才算钢琴独奏概率，否则 piano_solo_prob 留空 |
| create_split.py:39 | `if meta_dict['piano_solo_prob'][n] == "":` | create_piano_split：概率为空的行，giant_midi_piano 留空 |
| create_split.py:45 | `if float(meta_dict['piano_solo_prob'][n]) >= 0.5:` | create_piano_split：概率大于等于 0.5，giant_midi_piano 记 1，否则记 0 |
| create_split.py:61 | `if meta_dict['surname'][n] in meta_dict['youtube_title'][n]:` | create_piano_split：YouTube 标题含姓（区分大小写）的，surname_in_youtube_title 记 1 |
| create_split.py:112 | `if int(meta_dict['surname_in_youtube_title'][n]) == 1:` | create_surname_checked_subset：精选子集只要 surname_in_youtube_title = 1 的行 |
| calculate_statistics.py:70 | `if meta_dict['audio_name'][n] != "" and int(meta_dict['giant_midi_piano'][n]):` | meta_info：统计曲目数和作曲家数时用的条件 |

所以规则是两步：相似度严格大于 0.6 的才下载音频；下载到的音频里，钢琴独奏概率大于等于 0.5 的算进 GiantMIDI-Piano。

| 核对项 | 结果 |
|---|---|
| 代码：钢琴独奏概率 >= 0.5；**[论文原文]**：严格大于 0.5 | 概率恰好等于 0.5 的行有 0 行，两种写法结果相同 |
| 相似度严格大于 0.6（代码和 **[论文原文]** 相同） | 相似度恰好等于 0.6 的有 5,766 行，都不算 |
| 有概率的行都过了相似度阈值 | 有概率但相似度 <= 0.6 的行：0 |
| 现成的标记列 giant_midi_piano = 1 和规则是否一致 | 不一致的行：0 |

## 3. 曲目数和作曲家数

|  | 曲目 | 作曲家（surname、firstname 去重） |
|---|---|---|
| 按规则重建 | **10,855** | **2,786** |
| 仓库 README（本地文件，已核对） | 10,855 | 2,786 |
| **[论文原文]** v3 | 10,855 | 2,786 |
| **[论文原文]** arXiv 第一版摘要 | 10,854 |  |

create_split.py 的函数说明里写的也是 10,854（"7,236 MIDI files from 10,854 MIDI files"），和表里的 10,855 差 1 首；原因没有查到。

## 4. 精选子集

表里有现成的列 surname_in_youtube_title。取值 1 的是 **7,236 首、1,787 位**，和 README、**[论文原文]** 的 7,236 首、1,787 位相同 [已核对]。
- 这一列按代码是区分大小写的子串判断，脚本按同样方法重算，10,855 行全部一致。
- 如果不分大小写，会得到 7,518 首、1,842 位，比作者的多 282 首。论文的数字对应的是区分大小写的版本。

## 5. 筛选的每一层

| 层 | 行数 | 作曲家 key | 对照 |
|---|---|---|---|
| 作者候选表（resources/full_music_pieces.csv） | 144,079 | 18,067 | 比下一层多 378 行，见 5.1 |
| YouTube 匹配表（split 表全部行） | 143,701 | 18,067 | **[论文原文]** 143,701 首、18,067 位 |
| 其中搜到了 YouTube 结果（youtube_id 不是 none） | 140,352 | 17,713 |  |
| 相似度过阈值（> 0.6） | 60,724 | 9,709 | **[论文原文]** 下载 60,724 个录音 |
| 其中真的有音频（audio_name 非空） | 59,953 | 9,600 | 表里实际有音频的行数 |
| 钢琴独奏过阈值（>= 0.5）= 曲目清单 | 10,855 | 2,786 | **[论文原文]** 10,855 首、2,786 位 |
| 精选子集（标题含姓） | 7,236 | 1,787 | **[论文原文]** 7,236 首、1,787 位 |

论文说的 60,724 是相似度过阈值的行数；其中 771 行表里没有音频（audio_name 为空），实际有音频的是 59,953 行 [已核对]。

### 5.1 作者候选表比 YouTube 匹配表多 378 行，差在哪里

按（作曲家 key, music）逐行比，算上重复行：只在作者候选表的 **407** 行，只在 YouTube 匹配表的 **29** 行，相减正好是 378 [已核对]。两张表的作曲家 key 完全相同（都是 18,067 个）。

只在作者候选表的 407 行集中在 21 位作曲家：

| 作曲家 key | 行数 |
|---|---|
| Beatty, Stephen W. | 198 |
| Telemann, Georg Philipp | 76 |
| Lassus, Orlande de | 58 |
| Ferrari, Carlotta | 38 |
| Schubert, Franz | 6 |
| Bach, Johann Sebastian | 5 |
| Vivaldi, Antonio | 5 |
| Nichifor, Serban | 4 |
| Graupner, Christoph | 3 |
| Bach, Carl Philipp Emanuel | 2 |
| Scarlatti, Alessandro | 2 |
| Beethoven, Ludwig van | 1 |
| Czerny, Carl | 1 |
| Gounod, Charles | 1 |
| Hamilton, Jesse J. | 1 |
| Liszt, Franz | 1 |
| Marenzio, Luca | 1 |
| Scarlatti, Domenico | 1 |
| Schein, Johann Hermann | 1 |
| Simpson, Daniel Léo | 1 |
| Strauss Sr., Johann | 1 |

只在 YouTube 匹配表的 29 行（作者候选表里没有完全相同的标题）：

| 作曲家 key | music |
|---|---|
| Bach, Carl Philipp Emanuel | Solo für die Harfe, H.563 |
| Bach, Johann Sebastian | 3 Minuets, BWV 841-843 |
| Bach, Johann Sebastian | Gleichwie der Regen und Schnee vom Himmel fällt, BWV 18 |
| Bach, Johann Sebastian | Œuvres célèbres pour orgue, Walter Kraft |
| Beatty, Stephen W. | Concerto Grosso for Flute, Oboe, Clarient and Bassoon, Op.1525 |
| Beatty, Stephen W. | Oboe Solo, Op.1682 |
| Beatty, Stephen W. | Trio for Soprano and Tenor Recorder and Mandocello. Op.1802 |
| Gounod, Charles | Le tribut de Zamora |
| Gounod, Charles | Ulysse |
| Graupner, Christoph | Du Schalksknecht alle diese Schuld, GWV 1163/47 |
| Graupner, Christoph | Es ist noch um ein kleines, GWV 1142/30 |
| Hamilton, Jesse J. | Trip-O-Let Dance |
| Haydn, Joseph | My Nanny O!, Hob.XXXIa:37 |
| Haydn, Joseph | Now Westlin Winds, Hob.XXXIa:111 |
| Lassus, Orlande de | Lauda mater Ecclesia |
| Lassus, Orlande de | Pange lingua gloriosi |
| Lassus, Orlande de | Petrus beatus catenarum |
| Lassus, Orlande de | Sanctorum meritis |
| Lassus, Orlande de | Te lucis ante terminum |
| Liszt, Franz | Pensées |
| Liszt, Franz | Roma e Venezia |
| Schubert, Franz | Fantasie in G minor, D.9 |
| Schubert, Franz | Sonata for Piano Duet, D.617 |
| Schubert, Franz | Sonata for Piano Duet, D.812 |
| Simpson, Daniel Léo | Symphony in E-flat major |
| Strauss Sr., Johann | Zweyte Walzer-Guirlande, Op.77 |
| Telemann, Georg Philipp | Ich hoffe darauf daß du so gnädig bist, TWV 1:847 |
| Telemann, Georg Philipp | Seid nüchtern, und wachet, TWV 1:1278 |
| Vivaldi, Antonio | GELIDO IN OGNI VENA |

其中有的只是写法不同（例如 Bach 的 "Gleichwie der Regen und Schnee vom Himmel fällt, BWV 18" 对作者候选表的 "Gleich wie der Regen ..."）。[推测] 两张表不是同一次抓取的结果：split 表最早在 2020-09 提交，作者候选表 2022-01 才提交；YouTube 匹配表用的可能是较早的作品名单，作者候选表是之后重抓的，所以多出了新作品，也有几个标题改了写法。仓库里没有文字说明这一点。

## 6. 曲目清单和别的表的关系

### 6.1 每一行能不能在作者候选表里找到（作曲家 key 加 music 完全相同）

10,855 行里 **10,850** 行能找到，5 行找不到 [已核对]。全部 2,786 位作曲家的 key 都在作者候选表里。找不到的行：

| 作曲家 key | music |
|---|---|
| Hamilton, Jesse J. | Trip-O-Let Dance |
| Liszt, Franz | Roma e Venezia |
| Schubert, Franz | Fantasie in G minor, D.9 |
| Schubert, Franz | Sonata for Piano Duet, D.617 |
| Schubert, Franz | Sonata for Piano Duet, D.812 |

### 6.2 2,786 位作曲家和人工核对表的 2,786 个名字

人工核对表有 2,786 行，名字互不相同。**[论文原文]**："we manually check the nationalities, births, and deaths for 2,786 composers"。

| 连接方法 | 一对一对上的名字 |
|---|---|
| 第 1 步：data_provenance.md 第 5.1 节的方法（key 翻成"名 姓"，两边都规范化） | 2,779 |
| 第 2 步：剩下的，按作者的 firstname、surname 直接拼成"名 姓"再规范化 | 6 |
| 合计 | **2,785** / 2,786 |

第 2 步补上的都是 d' 开头的姓：阶段 1 的翻转函数把 "Indy, Vincent d'" 翻成 "Vincent d'Indy"，而人工核对表写的是 "Vincent d' Indy"。

剩下对不上的：人工核对表 1 行，曲目清单 1 位。

| 人工核对表的 composer_name | nationality | birth | death |
|---|---|---|---|
| British | British | 1793 | 1876 |

曲目清单这边对不上的 key：Anderson, George。[推测] 这是同一位：人工核对表的这一行名字一栏被写成了国籍 "British"，生卒年 1793-1876。脚本没有把它们连起来，后面的统计都按没连上算。

## 7. 来历补充

### 7.1 复现表标错 British 的 88 位里，第一个国籍词不是出自维护分类的 10 位

方法同 data_provenance.md 第 6.1 节：按缓存 Wikipedia 页的分类顺序找第一个整词是 config.py 国籍词的分类（近似，没有跑 NLTK 词性标注）。88 位里 78 位出自 "Use British English" 这类维护分类，其余 10 位如下 [已核对]：

| 作曲家 key | 复现表行数 | MB 的国家 | 第一个国籍词 | 它所在的分类 |
|---|---|---|---|---|
| Praeger, Ferdinand | 200 | Germany | British | 19th-century British composers |
| Rogers, Clara Kathleen | 12 | United States | British | British emigrants to the United States |
| Poulton, George R. | 6 | United States | British | British emigrants to the United States |
| Hodges, Faustina Hasse | 5 | United States | British | British music educators |
| Reinagle, Alexander | 3 | United States | British | British emigrants to the United States |
| Huygens, Constantijn | 1 | Netherlands | Dutch | Pages with Dutch IPA |
| Goulding, Edmund | 1 | United States | British | British emigrants to the United States |
| Fragson, Harry | 1 | France | British | 19th-century British male singers |
| Hellendaal, Pieter | 1 | Netherlands | Dutch | Dutch classical violinists |
| Revel, Harry | 1 | United States | British | British emigrants to the United States |

- 8 位的 British 出自内容分类（多是 "British emigrants to the United States" 这类）。这些人确实和英国有关，按 MB 的国家算"标错"不一定是错。
- Huygens、Hellendaal 两位，这里的近似得到 Dutch，复现表写的却是 British。说明实际结果还取决于 NLTK 的词性标注（Dutch 这个词可能没有被标成形容词），这里的近似没有复现。

### 7.2 复现表是哪一版 dataset.py 跑出来的

| 提交 | 作者时间 | 提交时间 | 说明 | dataset.py 增删行 | 对 dataset.py 改了什么 |
|---|---|---|---|---|---|
| bbb31759 | 2026-06-04T17:57:13+12:00 | 2026-06-04T17:57:13+12:00 | Create project_structure.txt | +0 -0 | 没有改 dataset.py（只加了 project_structure.txt）。 |
| 6be70a9a | 2026-09-15T23:57:39+12:00 | 2026-09-15T23:57:39+12:00 | try | +88 -19 | 把 wget 换成 urllib 的 download_url，加 read_text_file、normalize_wikipedia_url，读写文件指定编码。作曲家首字母仍是 A 到 Z 循环（string.ascii_uppercase）。这个提交同时加入了 demo_full/full_music_pieces.csv。 |
| 8fe5c332 | 2026-09-16T00:11:51+12:00 | 2026-09-16T00:11:51+12:00 | add non-English alphabet composers | +17 -3 | 作曲家首字母从 A 到 Z 扩到 \uXXXX 形式的键（带重音的首字母）；作曲家页已存在就跳过。 |
| f77174d0 | 2026-09-16T00:30:30+12:00 | 2026-09-16T00:30:30+12:00 | k | +0 -0 | 没有改 dataset.py（加了 All_Composers_by_Country.csv 和国家比较脚本及结果）。 |
| 104bb00b | 2026-09-22T01:52:04+12:00 | 2026-09-22T01:52:04+12:00 | a | +0 -0 | 没有改 dataset.py（把 demo_full/ 改名为 demo_full 2026-09-16/）。 |

证据 [已核对]：

- 复现表 raw/full_music_pieces.tsv 的修改时间是 2026-09-15 20:52:07（新西兰时间）。它的内容在提交 6be70a9a、8fe5c332 和 HEAD 里是同一个 git 对象（79296f3f），也就是说 6be70a9a 之后没有重新生成过。
- 首字母不是 A 到 Z 的作曲家 key：复现表 **58** 个，作者候选表 **38** 个。这个数字本身说明不了问题：复现表的 58 个全部在 IMSLP 作曲家页 A 到 Z 的分组里（例如 Á、Č 开头的人归在 A、C 组），不需要首字母扩展也能抓到。
- IMSLP 作曲家页（Category_Composers.html）里，只有靠首字母扩展才抓得到的分组有 7 个（\u0130、\u0141、\u014c、\u0150、\u0158、\u015a、\u017b），共 13 位作曲家。这 13 位在复现表里有 **0** 位。
- 提交 8fe5c332 新加了 31 个作曲家页，修改时间都在 2026-09-16 00:09 到 00:10，都晚于复现表；这 31 位在复现表里有 **0** 位。htmls/ 里晚于复现表的文件正好就是这 31 个。

结论：

- [已核对] 复现表写出时，带重音首字母的扩展**还没有生效**：扩展专门抓的 13 位一位都不在复现表里。所以复现表不是现在 HEAD 的 dataset.py（最后修改 2026-09-16 00:09）跑出来的。
- [已核对] 复现表写出后，dataset.py 至少又改过一次（8fe5c332，+17 -3），改的是抓取名单，没有碰取国籍、生卒年和翻页的代码。
- [推测] 复现表最可能是提交 6be70a9a 的 dataset.py（或和它很接近的工作区版本）跑出来的。6be70a9a 提交于 23:57:39，比复现表晚约 3 小时，这 3 小时里工作区有没有改过，git 里看不出来。

