# 三个新语料库：SMD、MAPS（MUS 子集）、PBSCR 元数据全集

**服务于用途 A（会议报告的语料库偏差分析）。** 只读、不联网；没有改冻结数据和任何现有文件，新结果只写进本报告和 out/bias_chapter/new_corpora/。SMD、MAPS 的 MB 作曲家都是建议，**全部待核对**；MAPS 前缀对照是推测。

- 脚本：bias_new_corpora.py（SHA-256 前 8 位 944759dd），运行时间 2026-12-03 17:45（本机时间）。
- 输入文件：15 个和脚本里的 EXPECTED_INPUTS 相同；14 个冻结文件开始和结束各算一次（见 G 节）。

## 数据来源说明

- **SMD**：raw/SMD_files.csv（86aba93c），用户手工从 SMD 数据集文件夹整理的文件清单，每行一个演奏文件。
- **MAPS（MUS 子集）**：raw/maps_mus_pieces.csv（7dd0d6a8），用户手工从 MAPS 数据集文件夹整理，每行一个录音（一首曲子在一种钢琴设置下）。
- **PBSCR 元数据全集**：raw/PBSCR_all_metadata.json（cc32a24d），作者发布的原文件，按作曲家 key 分组，路径前缀 imslp_bootleg_dir-v1.1。
- **MB 国籍（nationality_approx）、MB 出生年**：out/stage3_composer_r3/composer_master.csv（1c9c6b27）。
- **IMSLP 国籍分类**：前几轮存盘的分类成员名单 out/bias_chapter/imslp_nationality_probe/responses.json（130 个国籍分类），不联网。
- **IMSLP 时期分类**：存盘的 out/bias_chapter/imslp_period_probe/responses.json（8 个时期分类）。
- 配对方式：SMD、MAPS 按作曲家写法或前缀由 Claude 给出建议的 MB 作曲家（待核对）；IMSLP 分类经这位 MB 作曲家的 IMSLP 链接（link_type IMSLP，artist→url，只认正好一个分类页；查本地 MB 库，只读），和 MAESTRO 同一办法。PBSCR 的 key 解码（网址解码、下划线换空格）后逐字对 IMSLP 分类和 r3 对照表；MB 国籍只用 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）的 r3 对照表套用复核修正表后 usable 的配对，其余记"没配 MB"，不另做配对。
- 不同来源的标签不合并、不改名、不互相翻译。(a) 一个人有几个分类就各算一次；(b) 有 n 个分类的每个分类算 1/n。MB 国籍每人一个，(a)(b) 相同，只给一组数。百分比从原始分数舍入。

## B. 盘点

| 名单 | 位置 | 大小（字节） | 实际行数或条目数 | 参考数 |
|---|---|---|---|---|
| SMD | raw/SMD_files.csv | 2,724 | 50 行 | 50 行 |
| MAPS（MUS 子集） | raw/maps_mus_pieces.csv | 21,827 | 270 行、piece_code 160 个、piano_code 9 个、zip_name 9 个 | 270 行、piece_code 160 个、piano_code 9 个 |
| PBSCR 元数据全集 | raw/PBSCR_all_metadata.json | 18,470,528 | 3,729 个作曲家 key、17,785 首作品 | 3,729 个作曲家 key、17,785 首作品 |

- SMD 的列：序号、文件名、扩展名。
- MAPS 的列：zip_name、piece_code、piano_code、extensions、original_filename、unparsed_filename。
- PBSCR：顶层是 3,729 个作曲家 key，每个 key 下是作品名到字段的字典。字段（括号里是有这个字段的作品数）：PDF_ids（17,785）、url（17,785）、bootleg_path（17,785）、Composer（17,068）、I-Catalogue Number（17,068）、Genre Categories（17,067）、Piece Style（17,067）、Instrumentation（17,066）、Work Title（17,063）、Composer Time Period（17,063）、Movements/Sections（12,028）、First Publication.（12,017）、Opus/Catalogue Number（10,777）、First Publication（9,551）、Key（8,623）、Alternative. Title（8,115）、Dedication（7,682）、Composition Year（3,097）、Year/Date of Composition（3,097）、Average Duration（1,213）、External Links（1,150）、Copyright Information（1,128）、Related Works（1,038）、Extra Information（732）、Name Translations（598）、Authorities（583）、Name Aliases（410）、Manuscript Sources（305）、First Performance.（218）、Language（149）、Discography（93）、Extra Locations（66）、Incipit（57）、Librettist（46）、notice（35）、InstrDetail（3）、Text Incipit（2）。
- PBSCR 的 bootleg_path 不以 imslp_bootleg_dir-v1.1/ 开头的作品：0。

PBSCR_all_metadata.json 同一个文件夹（raw/）里的其他文件：

| 文件名 | 大小（字节） |
|---|---|
| SMD_files.csv | 2,724 |
| composers_manually_checked.csv | 102,790 |
| full_music_pieces.tsv | 13,092,638 |
| imslp_piano_solo.csv | 6,630,563 |
| imslp_piano_solo_with_year.csv | 4,992,931 |
| maestro-v3.0.0.csv | 298,977 |
| maps_mus_pieces.csv | 21,827 |

没有标签文件（文件名里没有 label、split、train、test、9 位或 100 位作曲家之类的字样，上面的文件都是本项目原有的原始表）。

## C. 作曲家清单

### C.1 SMD（作曲家取文件名第一个下划线前的部分）

| 作曲家写法 | 文件数 |
|---|---|
| Bach | 8 |
| Bartok | 3 |
| Beethoven | 7 |
| Brahms | 3 |
| Chopin | 13 |
| Haydn | 4 |
| Liszt | 3 |
| Mozart | 2 |
| Rachmaninoff | 3 |
| Rachmaninov | 1 |
| Ravel | 2 |
| Skryabin | 1 |

12 种写法、50 个文件。合并建议（没有合并原表，只在下面的国籍和年代表里按建议的 MB 作曲家算一人）：

- Rachmaninoff 和 Rachmaninov 建议算同一人（Sergei Rachmaninoff），待核对。

### C.2 MAPS（MUS 子集）

前缀对照建议表（前缀 = piece_code 开头的字母；全部是推测，raw/ 里没有 MAPS 说明文件，没有读 MAPS 文件夹）：

| 前缀 | piece_code 数 | 录音行数 | 建议的作曲家 | 依据 | 把握程度 |
|---|---|---|---|---|---|
| alb | 11 | 16 | Isaac Albéniz | 推测：alb 像 Albéniz；alb_esp、alb_se 像《西班牙》Op.165、《西班牙组曲》 | 中 |
| appass | 2 | 3 | Ludwig van Beethoven | 推测：appass 像 Appassionata（Beethoven Op.57） | 中 |
| bach | 3 | 6 | Johann Sebastian Bach | 推测：bach_846、847、850 对得上 BWV 846、847、850 | 高 |
| bk | 5 | 15 | bk: Lichner, Heinrich；bk: Keller, Ferd. (unidentified)；bk: Leonard, Robert；bk: Heller, Max Paul；bk: Lange, Gustav | archived piano-midi.de page xmas.htm (Wayback 20080914153549): bk_xmas1 to bk_xmas5 are five pieces by Heinrich Lichner, Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange; confirmed by the author 2026-11-29 (Keller unidentified) | 中 |
| bor | 4 | 6 | Alexander Borodin | 推测：bor_ps 像 Borodin《小组曲》（Petite Suite） | 中 |
| br | 3 | 6 | br | archived piano-midi.de page brahms.htm (Wayback 20080407194246): br_im2, br_im5, br_im6 are Nos. 2, 5 and 6 of 7 Fantasia, Opus 116 by Brahms; confirmed by the author 2026-11-29 | 高 |
| burg | 2 | 2 | Friedrich Burgmüller | 推测：burg_perlen、burg_quelle 像 Burgmüller 练习曲的曲名（Les perles、La source）；Burgmüller 有 Friedrich、Norbert 两位，按常见的钢琴教学曲推成 Friedrich | 中 |
| chp | 2 | 3 | Frédéric Chopin | 推测：chp_op18、op31 对得上 Chopin 的作品号 | 高 |
| chpn | 36 | 53 | Frédéric Chopin | 推测：chpn-p 像 Op.28 前奏曲，chpn_op10、op25 等是 Chopin 的作品号 | 高 |
| deb | 3 | 5 | Claude Debussy | 推测：deb_clai、deb_menu、deb_pass 像 Clair de lune、Menuet、Passepied（《贝加莫组曲》） | 高 |
| gra | 3 | 4 | Enrique Granados | 推测：gra_esp 像 Granados《西班牙舞曲》 | 中 |
| grieg | 8 | 16 | Edvard Grieg | 推测：前缀就是姓 | 高 |
| hay | 1 | 1 | Joseph Haydn | 推测：hay 像 Haydn；hay_40_1 是哪一首不确定 | 中 |
| liz | 12 | 22 | Franz Liszt | 推测：liz_et、liz_rhap 像 Liszt 的练习曲和匈牙利狂想曲 | 高 |
| mendel | 2 | 3 | Felix Mendelssohn | 推测：mendel_op62、op53 对得上 Felix Mendelssohn《无词歌》Op.62、Op.53 | 高 |
| mond | 3 | 5 | Ludwig van Beethoven | 推测：mond 像 Mondschein（《月光》Op.27 No.2），1 到 3 像乐章 | 中 |
| mos | 1 | 1 | Moritz Moszkowski | 推测：mos_op36_6 像 Moszkowski Op.36 | 中 |
| muss | 5 | 5 | Modest Mussorgsky | 推测：muss 像 Mussorgsky；1 到 5 是哪几首不知道 | 中 |
| mz | 12 | 24 | Wolfgang Amadeus Mozart | 推测：mz_311、330 到 333、545、570 对得上 Mozart 的 K. 号 | 高 |
| pathetique | 3 | 5 | Ludwig van Beethoven | 推测：Pathétique（Beethoven Op.13） | 高 |
| schu | 3 | 5 | Franz Schubert | 推测：schu_143 像 Schubert 奏鸣曲 Op.143（D 784）；schu 也可能指 Schumann | 中 |
| schub | 3 | 5 | Franz Schubert | 推测：schub_d760、d960 对得上 Schubert 的 D 号 | 高 |
| schuim | 2 | 4 | Franz Schubert | 推测：schuim 像 Schubert 即兴曲（Impromptus） | 中 |
| schumm | 4 | 5 | Franz Schubert | 推测：schumm 像 Schubert《音乐的瞬间》（Moments musicaux） | 中 |
| scn | 14 | 25 | Robert Schumann | 推测：scn15、scn16 像 Schumann Op.15（《童年情景》）、Op.16（《克莱斯勒偶记》） | 中 |
| ty | 10 | 20 | Pyotr Ilyich Tchaikovsky | 推测：ty_ 后面是德语月份名，像 Tchaikovsky《四季》 | 中 |
| waldstein | 3 | 5 | Ludwig van Beethoven | 推测：Waldstein 奏鸣曲（Beethoven Op.53） | 高 |

可能是同一首曲子的重复 piece_code：

| piece_code 1 | piece_code 2 | 理由 |
|---|---|---|
| chpn-p11 | chpn-p11-format0 | chpn-p11-format0 只是在 chpn-p11 后面加了 -format0（像同一首曲子的另一个 MIDI 格式，推测） |
| chpn-e01 | chpn_op10_e01 | 两个都像 Chopin Op.10 No.1（推测） |

按建议的作曲家（把握"待核对"的前缀单列，不算进去）：

| 建议的作曲家 | 前缀 | 不重复的 piece_code | 录音行数 |
|---|---|---|---|
| Frédéric Chopin | chp、chpn | 38 | 56 |
| Robert Schumann | scn | 14 | 25 |
| Franz Liszt | liz | 12 | 22 |
| Franz Schubert | schu、schub、schuim、schumm | 12 | 19 |
| Wolfgang Amadeus Mozart | mz | 12 | 24 |
| Isaac Albéniz | alb | 11 | 16 |
| Ludwig van Beethoven | appass、mond、pathetique、waldstein | 11 | 18 |
| Pyotr Ilyich Tchaikovsky | ty | 10 | 20 |
| Edvard Grieg | grieg | 8 | 16 |
| Modest Mussorgsky | muss | 5 | 5 |
| Alexander Borodin | bor | 4 | 6 |
| Claude Debussy | deb | 3 | 5 |
| Enrique Granados | gra | 3 | 4 |
| Johann Sebastian Bach | bach | 3 | 6 |
| Johannes Brahms | br | 3 | 6 |
| Felix Mendelssohn | mendel | 2 | 3 |
| Friedrich Burgmüller | burg | 2 | 2 |
| Gustav Lange | bk | 1 | 4 |
| Heinrich Lichner | bk | 1 | 5 |
| Joseph Haydn | hay | 1 | 1 |
| Moritz Moszkowski | mos | 1 | 1 |
| Robert Léonard | bk | 1 | 1 |
| bk: Heller, Max Paul | bk | 1 | 3 |
| bk: Keller, Ferd. (unidentified) | bk | 1 | 2 |

待核对的前缀：，piece_code 0 个、录音 0 行：。
不重复的 piece_code 合计 160（上表 160、待核对 0；重复嫌疑没有去掉）。

### C.3 PBSCR 元数据全集

key 解码后逐字比对（3,729 个 key）：

| 情况 | key 数 | 占 PBSCR key |
|---|---|---|
| 在 IMSLP 钢琴曲表 | 2,975 | 79.78% |
| 在 GiantMIDI 候选表（2026 年复现） | 3,563 | 95.55% |
| 两边都在 | 2,947 | 79.03% |
| 只在 IMSLP 钢琴曲表 | 28 | 0.75% |
| 只在 GiantMIDI 候选表（2026 年复现） | 616 | 16.52% |
| 两边都没对上 | 138 | 3.70% |

两边都没对上的前 20 个（按作品数，再按 key）：

| key（解码后） | 作品数 |
|---|---|
| Tellier, Alphonse | 10 |
| Thayer, Herbert Wells | 10 |
| Adler, C. A. | 6 |
| Andersen, F. | 6 |
| Moser, Hans Joachim | 5 |
| Van Tal, C. | 5 |
| Adams, Arthur | 4 |
| Binet, Frédéric-Augustin | 4 |
| Sveinbjörnsson, Sveinbjörn | 4 |
| Van Gilst, Daniel | 4 |
| Carl, William Crane | 3 |
| Hayden, Scott | 3 |
| Mergen, E.J. | 3 |
| Raison, André | 3 |
| Roberday, François | 3 |
| Agrati, Alberto | 2 |
| Atherton, Frank P. | 2 |
| Barth, Otto | 2 |
| Bunel, Gabriel | 2 |
| Chaudoir, Felix | 2 |

按 is_excluded 去掉非人名 3 个（Folk Songs, Welsh、Folk Songs, Hungarian、Folk Songs, German），下面各表的分母是 3,726 人、17,782 首作品。

作品数前 30 位：

| 名次 | key（解码后） | 作品数 | 在 IMSLP 钢琴曲表 | 在 GiantMIDI 候选表（2026 年复现） |
|---|---|---|---|---|
| 1 | Pachelbel, Johann | 272 |  | 是 |
| 2 | Gouin, Pierre | 260 | 是 | 是 |
| 3 | Bach, Johann Sebastian | 226 | 是 | 是 |
| 4 | Liszt, Franz | 179 | 是 | 是 |
| 5 | Höger, Anton | 170 |  | 是 |
| 6 | Czerny, Carl | 167 | 是 | 是 |
| 7 | Maylath, Henry | 154 | 是 | 是 |
| 8 | Smith, Sydney | 112 | 是 | 是 |
| 9 | Heller, Stephen | 102 | 是 | 是 |
| 10 | Battmann, Jacques-Louis | 92 | 是 | 是 |
| 11 | Chaminade, Cécile | 89 | 是 | 是 |
| 12 | Chopin, Frédéric | 89 | 是 | 是 |
| 13 | Schubert, Franz | 88 | 是 | 是 |
| 14 | Beethoven, Ludwig van | 86 | 是 | 是 |
| 15 | Buxtehude, Dietrich | 79 |  | 是 |
| 16 | Mayer, Charles | 77 | 是 | 是 |
| 17 | Lange, Gustav | 76 | 是 | 是 |
| 18 | Scriabin, Aleksandr | 76 | 是 | 是 |
| 19 | Gottschalk, Louis Moreau | 75 | 是 | 是 |
| 20 | Teilman, Christian | 69 | 是 | 是 |
| 21 | Moszkowski, Moritz | 67 | 是 | 是 |
| 22 | Mozart, Wolfgang Amadeus | 61 | 是 | 是 |
| 23 | Kalkbrenner, Friedrich Wilhelm | 60 | 是 | 是 |
| 24 | Martucci, Giuseppe | 59 | 是 | 是 |
| 25 | Raff, Joachim | 59 | 是 | 是 |
| 26 | Bach, Carl Philipp Emanuel | 57 | 是 | 是 |
| 27 | Wallace, William Vincent | 56 | 是 | 是 |
| 28 | Grobe, Charles | 54 | 是 | 是 |
| 29 | Lamothe, Georges | 54 | 是 | 是 |
| 30 | Faulkes, William | 52 |  | 是 |

全部名单在 new_corpora/pbscr_composers.csv（3,729 行）。

## D. MB 对照建议表（SMD、MAPS；全部待核对）

### D.1 SMD

| 来源写法 | MB 名字（mb_name_latin） | mb_gid | MB 生卒年 | 配对依据 | 状态 |
|---|---|---|---|---|---|
| Skryabin | Alexander Scriabin | a4eba7b5-aceb-4acf-b297-3c0a3cd42757 | 1872-1915 | Skryabin：拼法不同（Skryabin / Scriabin）；MAESTRO 对照表有这一位 | 待核对 |
| Bartok | Béla Bartók | fd14da1b-3c2d-4cc8-9ca6-fc8c62ce6988 | 1881-1945 | Bartok：同姓（文件名没有重音）；文件名里有 SZ（Sz.，Bartók 的目录号）；composer_master.csv 里有这一位 | 待核对 |
| Liszt | Franz Liszt | 2cd475bb-1abd-40c4-9904-6d4b691c752c | 1811-1886 | Liszt：同姓；MAESTRO 对照表有这一位 | 待核对 |
| Chopin | Frédéric Chopin | 09ff1fe8-d61c-4b98-bb82-18487c74d7b7 | 1810-1849 | Chopin：同姓；MAESTRO 对照表有这一位 | 待核对 |
| Bach | Johann Sebastian Bach | 24f1766e-9635-4d58-a4d4-9413f9f98a4c | 1685-1750 | Bach：同姓；文件名里有 BWV（J. S. Bach 的目录号）；MAESTRO 对照表有这一位 | 待核对 |
| Brahms | Johannes Brahms | c70d12a2-24fe-4f83-a6e6-57d84f8efb51 | 1833-1897 | Brahms：同姓；MAESTRO 对照表有这一位 | 待核对 |
| Haydn | Joseph Haydn | c130b0fb-5dce-449d-9f40-1437f889f7fe | 1732-1809 | Haydn：同姓；文件名里有 Hob（Joseph Haydn 的目录号）；MAESTRO 对照表有这一位 | 待核对 |
| Beethoven | Ludwig van Beethoven | 1f9df192-a621-4f54-8850-2c5373b7eac9 | 1770-1827 | Beethoven：同姓；文件名里有 Op.、WoO；MAESTRO 对照表有这一位 | 待核对 |
| Ravel | Maurice Ravel | 6fdd3b3e-1ea6-4da9-8d6f-8f8de01c133a | 1875-1937 | Ravel：同姓；曲名 Jeux d'eau、Valses nobles et sentimentales 是 Ravel 的；composer_master.csv 里有这一位 | 待核对 |
| Rachmaninoff、Rachmaninov | Sergei Rachmaninoff | 44b16e44-da77-4580-b851-0d765904573e | 1873-1943 | Rachmaninoff：同姓；MAESTRO 对照表有这一位；Rachmaninov：拼法不同（Rachmaninov / Rachmaninoff）；Op.39 是 Rachmaninoff 的《音画练习曲》作品号；MAESTRO 对照表有这一位 | 待核对 |
| Mozart | Wolfgang Amadeus Mozart | b972f589-fb0e-474e-b64a-803b0364fa75 | 1756-1791 | Mozart：同姓；文件名里有 KV（W. A. Mozart 的目录号）；MAESTRO 对照表有这一位 | 待核对 |

经 MB 作曲家的 IMSLP 链接对上 IMSLP key：11/11。

### D.2 MAPS（MUS 子集）

| 来源写法 | MB 名字（mb_name_latin） | mb_gid | MB 生卒年 | 配对依据 | 状态 |
|---|---|---|---|---|---|
| bor | Alexander Borodin | 560b5e65-8d53-41b4-9913-83368f4721a0 | 1833-1887 | 前缀 bor 的推测（见 C.2） | 待核对 |
| deb | Claude Debussy | be50643c-0377-4968-b48c-47e06b2e2a3b | 1862-1918 | 前缀 deb 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| grieg | Edvard Grieg | 013c8e5b-d72a-4cd3-8dee-6c64d6125823 | 1843-1907 | 前缀 grieg 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| gra | Enrique Granados | e378c6b3-7d74-48b5-ab04-9aac0df7562c | 1867-1916 | 前缀 gra 的推测（见 C.2） | 待核对 |
| mendel | Felix Mendelssohn | 0e85eb79-1c05-44ba-827c-7b259a3d941a | 1809-1847 | 前缀 mendel 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| liz | Franz Liszt | 2cd475bb-1abd-40c4-9904-6d4b691c752c | 1811-1886 | 前缀 liz 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| schu、schub、schuim、schumm | Franz Schubert | f91e3a88-24ee-4563-8963-fab73d2765ed | 1797-1828 | 前缀 schu、schub、schuim、schumm 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| burg | Friedrich Burgmüller | 88a330a0-1cd9-4a92-bcc4-b63a043d0f76 | 1806-1874 | 前缀 burg 的推测（见 C.2） | 待核对 |
| chp、chpn | Frédéric Chopin | 09ff1fe8-d61c-4b98-bb82-18487c74d7b7 | 1810-1849 | 前缀 chp、chpn 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| bk | Gustav Lange | e901439c-78ea-4674-bbe7-462492de9a08 | 1830-1889 | 前缀 bk 的推测（见 C.2） | 待核对 |
| bk | Heinrich Lichner | e3877cf0-6855-41cf-85b2-fcbac3780552 | 1829-1898 | 前缀 bk 的推测（见 C.2） | 待核对 |
| alb | Isaac Albéniz | 0a46cf2a-61bd-447d-b8fd-a2b32eb20282 | 1860-1909 | 前缀 alb 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| bach | Johann Sebastian Bach | 24f1766e-9635-4d58-a4d4-9413f9f98a4c | 1685-1750 | 前缀 bach 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| br | Johannes Brahms | c70d12a2-24fe-4f83-a6e6-57d84f8efb51 | 1833-1897 | 前缀 br 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| hay | Joseph Haydn | c130b0fb-5dce-449d-9f40-1437f889f7fe | 1732-1809 | 前缀 hay 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| appass、mond、pathetique、waldstein | Ludwig van Beethoven | 1f9df192-a621-4f54-8850-2c5373b7eac9 | 1770-1827 | 前缀 appass、mond、pathetique、waldstein 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| muss | Modest Mussorgsky | c1380b12-3909-47d8-a5fd-d20e76123310 | 1839-1881 | 前缀 muss 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| mos | Moritz Moszkowski | d7b6ee3a-1035-4895-9f12-91040301dadd | 1854-1925 | 前缀 mos 的推测（见 C.2） | 待核对 |
| ty | Pyotr Ilyich Tchaikovsky | 9ddd7abc-9e1b-471d-8031-583bc6bc8be9 | 1840-1893 | 前缀 ty 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| bk | Robert Léonard | 45888e35-611f-4968-9c6b-b9255b7247da | - | 前缀 bk 的推测（见 C.2） | 待核对 |
| scn | Robert Schumann | 3cd3882c-00f8-4362-a0c2-ad89ed248533 | 1810-1856 | 前缀 scn 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| mz | Wolfgang Amadeus Mozart | b972f589-fb0e-474e-b64a-803b0364fa75 | 1756-1791 | 前缀 mz 的推测（见 C.2）；MAESTRO 对照表有这一位 | 待核对 |
| bk | bk: Heller, Max Paul |  | - | 前缀 bk 的推测（见 C.2） | 待核对 |
| bk | bk: Keller, Ferd. (unidentified) |  | - | 前缀 bk 的推测（见 C.2） | 待核对 |

经 MB 作曲家的 IMSLP 链接对上 IMSLP key：23/24；没对上：bk: Keller, Ferd. (unidentified)。

## E. 国籍表

### E.1a SMD，MB 国籍（nationality_approx），配对：建议的 MB 作曲家（待核对）

分母 11 人、50 个演奏文件；有 MB 国籍 11 人（100.00%）。

| MB 国籍（nationality_approx） | 人数 | 占分母 | 演奏文件数 | 占演奏文件 |
|---|---|---|---|---|
| Germany | 3 | 27.27% | 18 | 36.00% |
| Austria | 2 | 18.18% | 6 | 12.00% |
| Hungary | 2 | 18.18% | 6 | 12.00% |
| Russia | 2 | 18.18% | 5 | 10.00% |
| France | 1 | 9.09% | 2 | 4.00% |
| Poland | 1 | 9.09% | 13 | 26.00% |

### E.1b SMD，IMSLP 国籍分类，配对：经建议的 MB 作曲家的 IMSLP 链接

分母 11 人；有至少一个 IMSLP 国籍分类的 11 人（100.00%）。百分比的分母是有分类的 11 人。

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 3.25 | 29.55% | 4 | 36.36% |
| 2 | Austrian people | 2.25 | 20.45% | 3 | 27.27% |
| 3 | French people | 1.75 | 15.91% | 3 | 27.27% |
| 4 | Russian people | 1.50 | 13.64% | 2 | 18.18% |
| 5 | Hungarian people | 1.25 | 11.36% | 2 | 18.18% |
| 6 | American people | 0.50 | 4.55% | 1 | 9.09% |
| 7 | Polish people | 0.50 | 4.55% | 1 | 9.09% |

### E.2a MAPS（MUS 子集），MB 国籍（nationality_approx），配对：建议的 MB 作曲家（待核对）

分母 24 人、270 个录音；有 MB 国籍 21 人（87.50%）。

| MB 国籍（nationality_approx） | 人数 | 占分母 | 录音数 | 占录音 |
|---|---|---|---|---|
| Germany | 9 | 37.50% | 70 | 25.93% |
| Austria | 3 | 12.50% | 44 | 16.30% |
| Russia | 3 | 12.50% | 31 | 11.48% |
| Spain | 2 | 8.33% | 20 | 7.41% |
| France | 1 | 4.17% | 5 | 1.85% |
| Hungary | 1 | 4.17% | 22 | 8.15% |
| Norway | 1 | 4.17% | 16 | 5.93% |
| Poland | 1 | 4.17% | 56 | 20.74% |
| MB 没有国籍 | 1 | 4.17% | 1 | 0.37% |
| 没配 MB | 2 | 8.33% | 5 | 1.85% |

### E.2b MAPS（MUS 子集），IMSLP 国籍分类，配对：经建议的 MB 作曲家的 IMSLP 链接

分母 24 人；有至少一个 IMSLP 国籍分类的 23 人（95.83%）。百分比的分母是有分类的 23 人。

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 10.75 | 46.74% | 12 | 52.17% |
| 2 | Austrian people | 3.25 | 14.13% | 4 | 17.39% |
| 3 | Russian people | 3 | 13.04% | 3 | 13.04% |
| 4 | French people | 1.75 | 7.61% | 3 | 13.04% |
| 5 | Catalan people | 1 | 4.35% | 2 | 8.70% |
| 6 | Norwegian people | 1 | 4.35% | 1 | 4.35% |
| 7 | Polish people | 1 | 4.35% | 2 | 8.70% |
| 8 | Spanish people | 1 | 4.35% | 2 | 8.70% |
| 9 | Hungarian people | 0.25 | 1.09% | 1 | 4.35% |

### E.3a PBSCR 元数据全集，MB 国籍（nationality_approx），配对：解码后的 key 在 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）r3 对照表（套用复核修正表）里 usable 的配对

分母 3,726 人、17,782 个作品；有 MB 国籍 1,624 人（43.59%）。

| MB 国籍（nationality_approx） | 人数 | 占分母 | 作品数 | 占作品 |
|---|---|---|---|---|
| Germany | 336 | 9.02% | 2,962 | 16.66% |
| France | 286 | 7.68% | 1,824 | 10.26% |
| United States | 192 | 5.15% | 1,040 | 5.85% |
| United Kingdom | 135 | 3.62% | 747 | 4.20% |
| Italy | 106 | 2.84% | 470 | 2.64% |
| Austria | 77 | 2.07% | 942 | 5.30% |
| Russia | 69 | 1.85% | 671 | 3.77% |
| Poland | 51 | 1.37% | 507 | 2.85% |
| Spain | 41 | 1.10% | 146 | 0.82% |
| Denmark | 40 | 1.07% | 254 | 1.43% |
| Czechia | 37 | 0.99% | 220 | 1.24% |
| Norway | 33 | 0.89% | 224 | 1.26% |
| Sweden | 29 | 0.78% | 135 | 0.76% |
| Belgium | 28 | 0.75% | 144 | 0.81% |
| Netherlands | 26 | 0.70% | 108 | 0.61% |
| Hungary | 18 | 0.48% | 366 | 2.06% |
| Switzerland | 15 | 0.40% | 178 | 1.00% |
| Brazil | 9 | 0.24% | 62 | 0.35% |
| Finland | 9 | 0.24% | 71 | 0.40% |
| Canada | 7 | 0.19% | 30 | 0.17% |
| Ireland | 7 | 0.19% | 80 | 0.45% |
| England | 6 | 0.16% | 34 | 0.19% |
| Mexico | 6 | 0.16% | 18 | 0.10% |
| Cuba | 5 | 0.13% | 25 | 0.14% |
| Japan | 5 | 0.13% | 8 | 0.04% |
| Argentina | 4 | 0.11% | 12 | 0.07% |
| Australia | 4 | 0.11% | 19 | 0.11% |
| Flanders | 4 | 0.11% | 6 | 0.03% |
| Chile | 3 | 0.08% | 3 | 0.02% |
| Lithuania | 3 | 0.08% | 20 | 0.11% |
| Portugal | 3 | 0.08% | 6 | 0.03% |
| Soviet Union | 3 | 0.08% | 42 | 0.24% |
| Ukraine | 3 | 0.08% | 22 | 0.12% |
| Croatia | 2 | 0.05% | 3 | 0.02% |
| Romania | 2 | 0.05% | 5 | 0.03% |
| Scotland | 2 | 0.05% | 2 | 0.01% |
| Uruguay | 2 | 0.05% | 6 | 0.03% |
| Venezuela | 2 | 0.05% | 12 | 0.07% |
| China | 1 | 0.03% | 1 | 0.01% |
| Colombia | 1 | 0.03% | 5 | 0.03% |
| Czechoslovakia | 1 | 0.03% | 17 | 0.10% |
| Greece | 1 | 0.03% | 1 | 0.01% |
| Haiti | 1 | 0.03% | 1 | 0.01% |
| Israel | 1 | 0.03% | 3 | 0.02% |
| Kingdom of the Netherlands | 1 | 0.03% | 1 | 0.01% |
| Latvia | 1 | 0.03% | 1 | 0.01% |
| Liechtenstein | 1 | 0.03% | 30 | 0.17% |
| Luxembourg | 1 | 0.03% | 1 | 0.01% |
| Philippines | 1 | 0.03% | 1 | 0.01% |
| Puerto Rico | 1 | 0.03% | 3 | 0.02% |
| Serbia | 1 | 0.03% | 1 | 0.01% |
| Wales | 1 | 0.03% | 1 | 0.01% |
| MB 没有国籍 | 85 | 2.28% | 662 | 3.72% |
| 没配 MB | 2,017 | 54.13% | 5,629 | 31.66% |

### E.3b PBSCR 元数据全集，IMSLP 国籍分类，配对：解码后的 key 逐字对

分母 3,726 人；有至少一个 IMSLP 国籍分类的 3,114 人（83.57%）。百分比的分母是有分类的 3,114 人。
没有国籍分类的里，在 IMSLP 未分类里的 537 人，两边都不在的 75 人。

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 707.58 | 22.72% | 806 | 25.88% |
| 2 | French people | 506.58 | 16.27% | 541 | 17.37% |
| 3 | American people | 443.92 | 14.26% | 536 | 17.21% |
| 4 | English people | 229.17 | 7.36% | 269 | 8.64% |
| 5 | Italian people | 178.67 | 5.74% | 200 | 6.42% |
| 6 | Austrian people | 117.08 | 3.76% | 150 | 4.82% |
| 7 | Russian people | 111.17 | 3.57% | 147 | 4.72% |
| 8 | Polish people | 109.33 | 3.51% | 136 | 4.37% |
| 9 | Spanish people | 78.83 | 2.53% | 95 | 3.05% |
| 10 | Czech people | 60.75 | 1.95% | 83 | 2.67% |
| 11 | Danish people | 57.75 | 1.85% | 65 | 2.09% |
| 12 | Belgian people | 53.50 | 1.72% | 63 | 2.02% |
| 13 | Norwegian people | 51.75 | 1.66% | 55 | 1.77% |
| 14 | Dutch people | 45.17 | 1.45% | 53 | 1.70% |
| 15 | Swedish people | 40.33 | 1.30% | 43 | 1.38% |
| 16 | Hungarian people | 32.50 | 1.04% | 43 | 1.38% |
| 17 | Swiss people | 29.67 | 0.95% | 38 | 1.22% |
| 18 | British people | 29.67 | 0.95% | 43 | 1.38% |
| 19 | Canadian people | 17.50 | 0.56% | 22 | 0.71% |
| 20 | Ukrainian people | 17.25 | 0.55% | 32 | 1.03% |
| 21 | Irish people | 16.67 | 0.54% | 26 | 0.83% |
| 22 | Scottish people | 15.50 | 0.50% | 21 | 0.67% |
| 23 | Soviet people | 13.17 | 0.42% | 28 | 0.90% |
| 24 | Australian people | 12.83 | 0.41% | 19 | 0.61% |
| 25 | Brazilian people | 12.83 | 0.41% | 14 | 0.45% |
| 26 | Catalan people | 12 | 0.39% | 21 | 0.67% |
| 27 | Finnish people | 11.33 | 0.36% | 12 | 0.39% |
| 28 | Argentinian people | 9.50 | 0.31% | 11 | 0.35% |
| 29 | Portuguese people | 8.33 | 0.27% | 11 | 0.35% |
| 30 | Cuban people | 7 | 0.22% | 8 | 0.26% |

（只列前 30 个，共 67 个分类；全部可由 new_corpora/pbscr_composers.csv 重算。）

## F. 年代表

### F.1 SMD，MB 出生年，50 年一组，配对同 E.1a

| 出生年组 | 人数 | 占分母 | 演奏文件数 | 占演奏文件 |
|---|---|---|---|---|
| 1650-1699 | 1 | 9.09% | 8 | 16.00% |
| 1700-1749 | 1 | 9.09% | 4 | 8.00% |
| 1750-1799 | 2 | 18.18% | 9 | 18.00% |
| 1800-1849 | 3 | 27.27% | 19 | 38.00% |
| 1850-1899 | 4 | 36.36% | 10 | 20.00% |

### F.2 MAPS（MUS 子集），MB 出生年，50 年一组，配对同 E.2a

| 出生年组 | 人数 | 占分母 | 录音数 | 占录音 |
|---|---|---|---|---|
| 1650-1699 | 1 | 4.17% | 6 | 2.22% |
| 1700-1749 | 1 | 4.17% | 1 | 0.37% |
| 1750-1799 | 3 | 12.50% | 61 | 22.59% |
| 1800-1849 | 12 | 50.00% | 170 | 62.96% |
| 1850-1899 | 4 | 16.67% | 26 | 9.63% |
| MB 没有出生年 | 1 | 4.17% | 1 | 0.37% |
| 没配 MB | 2 | 8.33% | 5 | 1.85% |

### F.3 PBSCR 元数据全集，MB 出生年，50 年一组，配对同 E.3a

| 出生年组 | 人数 | 占分母 | 作品数 | 占作品 |
|---|---|---|---|---|
| 1600 年以前 | 31 | 0.83% | 90 | 0.51% |
| 1600-1649 | 21 | 0.56% | 112 | 0.63% |
| 1650-1699 | 56 | 1.50% | 684 | 3.85% |
| 1700-1749 | 71 | 1.91% | 287 | 1.61% |
| 1750-1799 | 140 | 3.76% | 1,173 | 6.60% |
| 1800-1849 | 609 | 16.34% | 5,369 | 30.19% |
| 1850-1899 | 715 | 19.19% | 4,040 | 22.72% |
| 1900-1949 | 14 | 0.38% | 279 | 1.57% |
| MB 没有出生年 | 52 | 1.40% | 119 | 0.67% |
| 没配 MB | 2,017 | 54.13% | 5,629 | 31.66% |

### F.4 PBSCR 元数据全集，IMSLP 时期分类，解码后的 key 逐字对

分母 3,726 人；有至少一个 IMSLP 时期分类的 3,648 人（97.91%）。百分比的分母是有分类的人。按时期先后排。

| 名次 | IMSLP 时期分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | People from the Renaissance era | 37 | 1.01% | 37 | 1.01% |
| 2 | People from the Baroque era | 131 | 3.59% | 131 | 3.59% |
| 3 | People from the Classical era | 202 | 5.54% | 203 | 5.56% |
| 4 | People from the Romantic era | 2,859 | 78.37% | 2,866 | 78.56% |
| 5 | People from the Early 20th century era | 408 | 11.18% | 414 | 11.35% |
| 6 | People from the Modern era | 11 | 0.30% | 11 | 0.30% |

## 覆盖率总表：三个新语料库和已有四个名单

已有四个名单的数照 out/bias_chapter/presentation_index.md 总表抄，没有重算。新语料库：SMD、MAPS 的分母是建议的 MB 作曲家（MAPS 不含待核对前缀），"MB 配上"是有建议（待核对）；PBSCR 的分母去掉了 3 个非人名。

| 指标 | IMSLP 钢琴曲表 | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者作曲家表 | MAESTRO | SMD | MAPS（MUS 子集） | PBSCR 元数据全集 |
|---|---|---|---|---|---|---|---|
| 分母 | 10,485 | 27,386 | 2,783 | 44 | 11 | 24 | 3,726 |
| MB 配上率 | 3,066/10,485（29.24%） | 8,112/27,386（29.62%） | 1,625（报告没写百分比） | 44/44（100.00%） | 11（100.00%），待核对 | 22（91.67%），待核对 | 1,709（45.87%） |
| MB 国籍覆盖率 | 2,830（26.99%） | 7,454（27.22%） | 1,557（55.95%） | 44（100.00%） | 11（100.00%） | 21（87.50%） | 1,624（43.59%） |
| MB 出生年覆盖率 | 2,900（报告没写百分比） | 7,330（报告没写百分比） | 1,589（报告没写百分比） | 44（报告没写百分比） | 11（100.00%） | 21（87.50%） | 1,657（44.47%） |
| 加上 Wikidata 公民身份后 | 3,858（36.80%） | 10,291（37.58%） | 没算过 | 没算过 | 没算过 | 没算过 | 没算过 |
| IMSLP 国籍分类覆盖率 | 8,300（79.16%） | 21,554（78.70%） | 2,489（89.44%） | 44（100.00%） | 11（100.00%） | 23（95.83%） | 3,114（83.57%） |
| 三个国籍来源至少一个有 | 8,372（79.85%） | 21,907（79.99%） | 没算过 | 没算过 | 没算过 | 没算过 | 没算过 |

"三个国籍来源至少一个有"只数至少有一个来源带标签的人，各来源的标签没有合并；只能作覆盖率报，不能用来做国籍分布（用户 2026-11-23 决定）。

## G. 自检

- 14 个冻结文件开始和结束的指纹相同；三个原始文件 86aba93c、7dd0d6a8、cc32a24d。
- PBSCR 两张对照表 usable 但配到不同 MB 作曲家的 key：0（有的话取 IMSLP 钢琴曲表那边）。

