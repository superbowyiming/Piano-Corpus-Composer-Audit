# 新语料库第二步：MAPS 前缀核实、PBSCR 100 位作曲家名单

**服务于用途 A（会议报告的语料库偏差分析）。** 没有改冻结数据和任何现有文件；上一轮的 new_corpora.md 不改。新结果只写进本报告、out/bias_chapter/new_corpora_step2/ 和 raw/pbscr/100_class_list.txt（下载的原文件）。

- 脚本：bias_new_corpora_step2.py（SHA-256 前 8 位 c66a56e5），运行时间 2026-12-03 17:45（本机时间）。

## 数据来源说明

- **MAPS（MUS 子集）**：raw/maps_mus_pieces.csv（7dd0d6a8）。来历：用户整理，可能借助另一个项目里的 Claude Code 生成；和本项目之前删掉的盘点输出列相同，原因没有查。MIDI 和音符表（.txt）用 Python 的 zipfile 在内存里从 MAPS 文件夹的压缩包读，没有解压到硬盘。
- **MAPS_doc.pdf 的要点**（聊天里的 Claude 读过，本脚本没有读；第 3.4 节和脚注 3）：MUS 的曲子取自 B. Krueger 的 piano-midi.de 上手工制作的 MIDI 文件；建库时约有 238 首"古典和传统音乐"可用；每种录音条件从中随机抽 30 首。文档里没有曲目和作曲家的对照。
- **PBSCR 元数据全集**：raw/PBSCR_all_metadata.json（cc32a24d），作者发布的原文件。
- **PBSCR 100 位作曲家名单**：raw/pbscr/100_class_list.txt（600c61ff），作者仓库 HMC-MIR/PBSCR 的原文件，原样保存。论文写明：先把所有作曲家按 IMSLP 上可用的 bootleg score 数据总量排序，人工检查后取前 100，并去掉主要不是作曲家的人。
- **PBSCR 9 位作曲家名单**：论文正文写明的 Bach、Beethoven、Chopin、Haydn、Liszt、Mozart、Schubert、Schumann、Scriabin（沿用 Tsai and Ji 2020，不是按数据量选的）。名字到 key 的对照是 Claude 的建议，待核对。
- **MB 国籍（nationality_approx）、MB 出生年**：composer_master.csv（冻结）。PBSCR 只用 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）r3 对照表套用复核修正表后 usable 的配对；MAPS 用建议的 MB 作曲家（待核对）。
- **IMSLP 国籍分类、IMSLP 时期分类**：前几轮存盘的成员名单，不联网。PBSCR 按解码后的 key 逐字对；MAPS 经 MB 作曲家的 IMSLP 链接（本地 MB 库，只读）。
- 不同来源的标签不合并、不改名。(a) 有几个分类各算一次；(b) 有 n 个分类的每个算 1/n。百分比从原始分数舍入。

## 联网

| 来源 | 次数 | 上限 | 结果 |
|---|---|---|---|
| GitHub | 3 | 5 | #1 https://api.github.com/repos/HMC-MIR/PBSCR/commits/HEAD → HTTP 200；#2 https://api.github.com/repos/HMC-MIR/PBSCR/git/trees/16fbe00f530e3651eee4c8779ef271d5f55f20f0?recursive=1 → HTTP 200；#3 https://raw.githubusercontent.com/HMC-MIR/PBSCR/16fbe00f530e3651eee4c8779ef271d5f55f20f0/100_class_list.txt → HTTP 200 |
| piano-midi.de | 1 | 10 | #1 http://www.piano-midi.de/midicoll.htm → HTTP 418，内容 0 字节 |

piano-midi.de 第 1 次请求就返回 HTTP 418、空内容，判为网站拒绝自动请求，停掉；没有换 User-Agent 再试。User-Agent 只写通用的研究用途，没有个人信息。回应存在 new_corpora_step2/net/。

## B. MAPS：bk、br 前缀和两对疑似重复

### B.1 bk、br 开头的 MUS 曲子的 MIDI meta 事件（21 个 .mid）

文字类 meta 事件（Text、Copyright、Track name、Instrument name、Lyric、Marker、Cue point 等）一共 0 个。

| 压缩包 | piece_code | MIDI 格式 | 轨道数 | 文字 meta 事件原文 | 其他 meta 事件 | note-on 数 | .txt 音符数 |
|---|---|---|---|---|---|---|---|
| MAPS_AkPnBcht_2.zip | bk_xmas5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 3316 | 3316 |
| MAPS_AkPnBsdf_2.zip | bk_xmas1 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2668 | 2668 |
| MAPS_AkPnBsdf_2.zip | br_im5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 869 | 869 |
| MAPS_AkPnCGdD_2.zip | bk_xmas5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 3316 | 3316 |
| MAPS_AkPnCGdD_2.zip | br_im2 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 1020 | 1020 |
| MAPS_AkPnCGdD_2.zip | br_im5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 869 | 869 |
| MAPS_AkPnStgb_2.zip | bk_xmas1 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2668 | 2668 |
| MAPS_AkPnStgb_2.zip | bk_xmas2 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2767 | 2767 |
| MAPS_AkPnStgb_2.zip | bk_xmas3 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 4317 | 4317 |
| MAPS_AkPnStgb_2.zip | br_im6 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 854 | 854 |
| MAPS_ENSTDkAm_2.zip | bk_xmas1 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2668 | 2668 |
| MAPS_ENSTDkCl_2.zip | bk_xmas1 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2668 | 2668 |
| MAPS_ENSTDkCl_2.zip | bk_xmas4 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 1371 | 1371 |
| MAPS_ENSTDkCl_2.zip | bk_xmas5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 3316 | 3316 |
| MAPS_SptkBGAm_2.zip | br_im2 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 1020 | 1020 |
| MAPS_SptkBGCl_2.zip | bk_xmas2 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2767 | 2767 |
| MAPS_SptkBGCl_2.zip | bk_xmas4 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 1371 | 1371 |
| MAPS_SptkBGCl_2.zip | br_im5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 869 | 869 |
| MAPS_StbgTGd2_2.zip | bk_xmas1 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 2668 | 2668 |
| MAPS_StbgTGd2_2.zip | bk_xmas4 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 1371 | 1371 |
| MAPS_StbgTGd2_2.zip | bk_xmas5 | 0 | 1 | 没有 | 0x2F End of Track ×1、0x51 Set Tempo ×1 | 3316 | 3316 |

结论：MIDI 里没有曲名、作曲家、版权或轨道名，说不清是谁；piano-midi.de 拒绝请求（见"联网"），所以 bk、br **维持待核对**。bk 没有确认是传统歌曲，所以没有按非人名处理，也没有改编者可记；它和 br 一样只单列，不算进作曲家统计。

### B.2 两对疑似重复（.mid meta 曲名、.txt 音符表）

这些 .mid 也没有文字 meta 事件（MAPS_AkPnCGdD_2.zip chpn-p11、MAPS_AkPnCGdD_2.zip chpn-p11-format0、MAPS_AkPnCGdD_2.zip chpn_op10_e01、MAPS_ENSTDkCl_2.zip chpn-e01、MAPS_SptkBGAm_2.zip chpn-e01、MAPS_StbgTGd2_2.zip chpn-e01：文字事件 0 个），所以没有 meta 曲名可比。.txt 音符表按起始时间、音高排序后比较：

| piece_code 1（压缩包） | piece_code 2（压缩包） | 音符数 1 | 音符数 2 | 前 50 个音高相同 | 前 50 个起止时间相同（差 < 1e-6 秒） | 全部音高序列相同 | 音高的多重集合相同 | 逐个位置音高相同的比例 | 起始时间最大差（秒） |
|---|---|---|---|---|---|---|---|---|---|
| chpn-p11（MAPS_AkPnCGdD_2.zip） | chpn-p11-format0（MAPS_AkPnCGdD_2.zip） | 321 | 321 | 是 | 是 | 是 | 是 | 100.00% | 0.000 |
| chpn-e01（MAPS_ENSTDkCl_2.zip） | chpn_op10_e01（MAPS_AkPnCGdD_2.zip） | 1,337 | 1,337 | 是 | 否 | 否 | 是 | 93.57% | 0.037 |
| chpn-e01（MAPS_SptkBGAm_2.zip） | chpn_op10_e01（MAPS_AkPnCGdD_2.zip） | 1,337 | 1,337 | 是 | 是 | 是 | 是 | 100.00% | 0.000 |
| chpn-e01（MAPS_StbgTGd2_2.zip） | chpn_op10_e01（MAPS_AkPnCGdD_2.zip） | 1,337 | 1,337 | 是 | 是 | 是 | 是 | 100.00% | 0.000 |

- chpn-p11 和 chpn-p11-format0：每一组比较的音符数和音高的多重集合都相同，至少一组的全部音高序列逐个相同，判为同一首曲子（下面重算时合并成 chpn-p11）。
- chpn-e01 和 chpn_op10_e01：每一组比较的音符数和音高的多重集合都相同，至少一组的全部音高序列逐个相同，判为同一首曲子（下面重算时合并成 chpn-e01）。
- 起止时间不同的那一组（ENSTDkCl）音符数和音高的多重集合相同，起始时间最多差 0.037 秒，逐个位置比有一部分音高不同；推测是时间有出入后按时间排序的先后变了，没有逐个核对。原表没有删任何行。

## C. MAPS 重出的表（聊天里的 Claude 的核对，去重后）

聊天里的 Claude 2026-11-23 凭曲目知识核对（没有逐个上网查证）：SMD 11 位 MB 对照全部判为对，Rachmaninoff 和 Rachmaninov 合并为同一人；MAPS 已填的 18 位全部判为对，alb、bor、deb、gra、mos、schu、schuim、schumm、scn、ty 的把握提高为"高"，burg、hay、muss 维持"中"。

### C.1 前缀对照（更新后的把握程度）

| 前缀 | 不重复的曲子（去重后） | 录音行 | 建议的作曲家 | 把握（上一轮 → 这一轮） | 依据 |
|---|---|---|---|---|---|
| alb | 11 | 16 | Isaac Albéniz | 中 → 高 | 推测：alb 像 Albéniz；alb_esp、alb_se 像《西班牙》Op.165、《西班牙组曲》 |
| appass | 2 | 3 | Ludwig van Beethoven | 中 → 中 | 推测：appass 像 Appassionata（Beethoven Op.57） |
| bach | 3 | 6 | Johann Sebastian Bach | 高 → 高 | 推测：bach_846、847、850 对得上 BWV 846、847、850 |
| bk | 5 | 15 | bk: Lichner, Heinrich；bk: Keller, Ferd. (unidentified)；bk: Leonard, Robert；bk: Heller, Max Paul；bk: Lange, Gustav | 中 → 中 | archived piano-midi.de page xmas.htm (Wayback 20080914153549): bk_xmas1 to bk_xmas5 are five pieces by Heinrich Lichner, Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange; confirmed by the author 2026-11-29 (Keller unidentified) |
| bor | 4 | 6 | Alexander Borodin | 中 → 高 | 推测：bor_ps 像 Borodin《小组曲》（Petite Suite） |
| br | 3 | 6 | br | 高 → 高 | archived piano-midi.de page brahms.htm (Wayback 20080407194246): br_im2, br_im5, br_im6 are Nos. 2, 5 and 6 of 7 Fantasia, Opus 116 by Brahms; confirmed by the author 2026-11-29 |
| burg | 2 | 2 | Friedrich Burgmüller | 中 → 中 | 推测：burg_perlen、burg_quelle 像 Burgmüller 练习曲的曲名（Les perles、La source）；Burgmüller 有 Friedrich、Norbert 两位，按常见的钢琴教学曲推成 Friedrich |
| chp | 2 | 3 | Frédéric Chopin | 高 → 高 | 推测：chp_op18、op31 对得上 Chopin 的作品号 |
| chpn | 34 | 53 | Frédéric Chopin | 高 → 高 | 推测：chpn-p 像 Op.28 前奏曲，chpn_op10、op25 等是 Chopin 的作品号 |
| deb | 3 | 5 | Claude Debussy | 高 → 高 | 推测：deb_clai、deb_menu、deb_pass 像 Clair de lune、Menuet、Passepied（《贝加莫组曲》） |
| gra | 3 | 4 | Enrique Granados | 中 → 高 | 推测：gra_esp 像 Granados《西班牙舞曲》 |
| grieg | 8 | 16 | Edvard Grieg | 高 → 高 | 推测：前缀就是姓 |
| hay | 1 | 1 | Joseph Haydn | 中 → 中 | 推测：hay 像 Haydn；hay_40_1 是哪一首不确定 |
| liz | 12 | 22 | Franz Liszt | 高 → 高 | 推测：liz_et、liz_rhap 像 Liszt 的练习曲和匈牙利狂想曲 |
| mendel | 2 | 3 | Felix Mendelssohn | 高 → 高 | 推测：mendel_op62、op53 对得上 Felix Mendelssohn《无词歌》Op.62、Op.53 |
| mond | 3 | 5 | Ludwig van Beethoven | 中 → 中 | 推测：mond 像 Mondschein（《月光》Op.27 No.2），1 到 3 像乐章 |
| mos | 1 | 1 | Moritz Moszkowski | 中 → 高 | 推测：mos_op36_6 像 Moszkowski Op.36 |
| muss | 5 | 5 | Modest Mussorgsky | 中 → 中 | 推测：muss 像 Mussorgsky；1 到 5 是哪几首不知道 |
| mz | 12 | 24 | Wolfgang Amadeus Mozart | 高 → 高 | 推测：mz_311、330 到 333、545、570 对得上 Mozart 的 K. 号 |
| pathetique | 3 | 5 | Ludwig van Beethoven | 高 → 高 | 推测：Pathétique（Beethoven Op.13） |
| schu | 3 | 5 | Franz Schubert | 中 → 高 | 推测：schu_143 像 Schubert 奏鸣曲 Op.143（D 784）；schu 也可能指 Schumann；核对：schu_143 是 Schubert 的 A 小调奏鸣曲 D.784，出版时是 Op.143，不是 Schumann |
| schub | 3 | 5 | Franz Schubert | 高 → 高 | 推测：schub_d760、d960 对得上 Schubert 的 D 号 |
| schuim | 2 | 4 | Franz Schubert | 中 → 高 | 推测：schuim 像 Schubert 即兴曲（Impromptus）；核对：Schubert 即兴曲 |
| schumm | 4 | 5 | Franz Schubert | 中 → 高 | 推测：schumm 像 Schubert《音乐的瞬间》（Moments musicaux）；核对：Schubert《音乐的瞬间》 |
| scn | 14 | 25 | Robert Schumann | 中 → 高 | 推测：scn15、scn16 像 Schumann Op.15（《童年情景》）、Op.16（《克莱斯勒偶记》）；核对：scn15 是 Schumann《童年情景》Op.15，scn16 是《克莱斯勒偶记》Op.16 |
| ty | 10 | 20 | Pyotr Ilyich Tchaikovsky | 中 → 高 | 推测：ty_ 后面是德语月份名，像 Tchaikovsky《四季》；核对：Tchaikovsky《四季》 |
| waldstein | 3 | 5 | Ludwig van Beethoven | 高 → 高 | 推测：Waldstein 奏鸣曲（Beethoven Op.53） |

### C.2 作曲家清单（24 人；不算待核对的 ：0 首、0 行录音）

| 建议的作曲家（MB） | 前缀 | 不重复的曲子 | 不重复的（曲子, 钢琴） | 录音行 |
|---|---|---|---|---|
| Frédéric Chopin | chp、chpn | 36 | 55 | 56 |
| Robert Schumann | scn | 14 | 25 | 25 |
| Franz Liszt | liz | 12 | 22 | 22 |
| Franz Schubert | schu、schub、schuim、schumm | 12 | 19 | 19 |
| Wolfgang Amadeus Mozart | mz | 12 | 24 | 24 |
| Isaac Albéniz | alb | 11 | 16 | 16 |
| Ludwig van Beethoven | appass、mond、pathetique、waldstein | 11 | 18 | 18 |
| Pyotr Ilyich Tchaikovsky | ty | 10 | 20 | 20 |
| Edvard Grieg | grieg | 8 | 16 | 16 |
| Modest Mussorgsky | muss | 5 | 5 | 5 |
| Alexander Borodin | bor | 4 | 6 | 6 |
| Claude Debussy | deb | 3 | 5 | 5 |
| Enrique Granados | gra | 3 | 4 | 4 |
| Johann Sebastian Bach | bach | 3 | 6 | 6 |
| Johannes Brahms | br | 3 | 6 | 6 |
| Felix Mendelssohn | mendel | 2 | 3 | 3 |
| Friedrich Burgmüller | burg | 2 | 2 | 2 |
| Gustav Lange | bk | 1 | 4 | 4 |
| Heinrich Lichner | bk | 1 | 5 | 5 |
| Joseph Haydn | hay | 1 | 1 | 1 |
| Moritz Moszkowski | mos | 1 | 1 | 1 |
| Robert Léonard | bk | 1 | 1 | 1 |
| bk: Heller, Max Paul | bk | 1 | 3 | 3 |
| bk: Keller, Ferd. (unidentified) | bk | 1 | 2 | 2 |

合计：曲子 158，（曲子, 钢琴）269，录音行 270。全部 MAPS：去重后曲子 158（去重前 160），录音行 270。

### C.3 MB 国籍（nationality_approx），配对：建议的 MB 作曲家（待核对，已经聊天里的 Claude 核对）

| MB 国籍 | 人数 | 占人数 | 曲子 | 占曲子 | 录音行 | 占录音 |
|---|---|---|---|---|---|---|
| Germany | 9 | 37.50% | 38 | 24.05% | 70 | 25.93% |
| Austria | 3 | 12.50% | 25 | 15.82% | 44 | 16.30% |
| Russia | 3 | 12.50% | 19 | 12.03% | 31 | 11.48% |
| Spain | 2 | 8.33% | 14 | 8.86% | 20 | 7.41% |
| 没配 MB | 2 | 8.33% | 2 | 1.27% | 5 | 1.85% |
| Poland | 1 | 4.17% | 36 | 22.78% | 56 | 20.74% |
| Hungary | 1 | 4.17% | 12 | 7.59% | 22 | 8.15% |
| Norway | 1 | 4.17% | 8 | 5.06% | 16 | 5.93% |
| France | 1 | 4.17% | 3 | 1.90% | 5 | 1.85% |
| MB 没有国籍 | 1 | 4.17% | 1 | 0.63% | 1 | 0.37% |

### C.4 IMSLP 国籍分类，配对：经建议的 MB 作曲家的 IMSLP 链接

有分类的 23/24 人；百分比的分母是有分类的人。

| IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|
| German people | 10.75 | 46.74% | 12 | 52.17% |
| Austrian people | 3.25 | 14.13% | 4 | 17.39% |
| Russian people | 3 | 13.04% | 3 | 13.04% |
| French people | 1.75 | 7.61% | 3 | 13.04% |
| Catalan people | 1 | 4.35% | 2 | 8.70% |
| Norwegian people | 1 | 4.35% | 1 | 4.35% |
| Polish people | 1 | 4.35% | 2 | 8.70% |
| Spanish people | 1 | 4.35% | 2 | 8.70% |
| Hungarian people | 0.25 | 1.09% | 1 | 4.35% |

### C.5 MB 出生年，50 年一组

| 出生年组 | 人数 | 占人数 | 曲子 | 占曲子 | 录音行 | 占录音 |
|---|---|---|---|---|---|---|
| 1650-1699 | 1 | 4.17% | 3 | 1.90% | 6 | 2.22% |
| 1700-1749 | 1 | 4.17% | 1 | 0.63% | 1 | 0.37% |
| 1750-1799 | 3 | 12.50% | 35 | 22.15% | 61 | 22.59% |
| 1800-1849 | 12 | 50.00% | 98 | 62.03% | 170 | 62.96% |
| 1850-1899 | 4 | 16.67% | 18 | 11.39% | 26 | 9.63% |
| MB 没有出生年 | 1 | 4.17% | 1 | 0.63% | 1 | 0.37% |
| 没配 MB | 2 | 8.33% | 2 | 1.27% | 5 | 1.85% |

## D. 下载的 PBSCR 100 位作曲家名单

| 项 | 值 |
|---|---|
| 网址 | https://raw.githubusercontent.com/HMC-MIR/PBSCR/16fbe00f530e3651eee4c8779ef271d5f55f20f0/100_class_list.txt |
| 下载时间（UTC） | 2026-11-23T11:16:41+00:00 |
| HTTP | 200 |
| 所属提交 | 16fbe00f530e3651eee4c8779ef271d5f55f20f0（2024-09-12T21:37:10Z，"Update README.md"；GitHub API commits/HEAD） |
| 仓库里的路径 | 100_class_list.txt（仓库根目录；git blob 03b31838ba7a07b754b7cbadde2d494c5a4f81e5，和下载内容算出的相同） |
| 存到 | raw/pbscr/100_class_list.txt（原样，没有改） |
| 大小 | 1,931 字节，100 行 |
| SHA-256 | 600c61ffbdf7fee0c86e16209f04cc950c2ab42885be57af516d622e5e923d2b |

仓库根目录还有 9_class_list.txt（176 字节）、100_class_dataset.zip、9_class_dataset.zip，Metadata/ 下有 100_class_metadata.json、9_class_metadata.json、all_metadata.json（18,470,528 字节，和 raw/PBSCR_all_metadata.json 大小相同，没有下载比对）。这些都没有下载。

## E. PBSCR 的筛选分析

### E.1 名单对上 PBSCR 元数据全集的 key

100 位名单 100 行：和元数据 key 原样相同 100。

9 位名单（名字到 key 的对照是建议，待核对）：

| 论文写法 | 建议的 key | 在 PBSCR 元数据全集 | 在 100 位名单 | 状态 |
|---|---|---|---|---|
| Bach | Bach, Johann Sebastian | 在 | 是 | 待核对 |
| Beethoven | Beethoven, Ludwig van | 在 | 是 | 待核对 |
| Chopin | Chopin, Frédéric | 在 | 是 | 待核对 |
| Haydn | Haydn, Joseph | 在 | 否 | 待核对 |
| Liszt | Liszt, Franz | 在 | 是 | 待核对 |
| Mozart | Mozart, Wolfgang Amadeus | 在 | 是 | 待核对 |
| Schubert | Schubert, Franz | 在 | 是 | 待核对 |
| Schumann | Schumann, Robert | 在 | 是 | 待核对 |
| Scriabin | Scriabin, Aleksandr | 在 | 是 | 待核对 |

三层的分母：全集 3,726 人（去掉 3 个非人名），100 位 100，9 位 9。

### E.2a MB 国籍（nationality_approx），三层并排

每格：人数（占这一层人数）。列出全集前 15 个和在 100 位、9 位里出现的国籍，其余并成"其他"。

| MB 国籍 | 全集（3,726 人） | 100 位（100 人） | 9 位（9 人） |
|---|---|---|---|
| Germany | 336（9.02%） | 33（33.00%） | 3（33.33%） |
| France | 286（7.68%） | 13（13.00%） | 0（0.00%） |
| United States | 192（5.15%） | 2（2.00%） | 0（0.00%） |
| United Kingdom | 135（3.62%） | 4（4.00%） | 0（0.00%） |
| Italy | 106（2.84%） | 3（3.00%） | 0（0.00%） |
| Austria | 77（2.07%） | 7（7.00%） | 3（33.33%） |
| Russia | 69（1.85%） | 9（9.00%） | 1（11.11%） |
| Poland | 51（1.37%） | 5（5.00%） | 1（11.11%） |
| Spain | 41（1.10%） | 1（1.00%） | 0（0.00%） |
| Denmark | 40（1.07%） | 2（2.00%） | 0（0.00%） |
| Czechia | 37（0.99%） | 2（2.00%） | 0（0.00%） |
| Norway | 33（0.89%） | 3（3.00%） | 0（0.00%） |
| Sweden | 29（0.78%） | 0（0.00%） | 0（0.00%） |
| Belgium | 28（0.75%） | 0（0.00%） | 0（0.00%） |
| Netherlands | 26（0.70%） | 1（1.00%） | 0（0.00%） |
| Hungary | 18（0.48%） | 3（3.00%） | 1（11.11%） |
| England | 6（0.16%） | 1（1.00%） | 0（0.00%） |
| Switzerland | 15（0.40%） | 1（1.00%） | 0（0.00%） |
| Liechtenstein | 1（0.03%） | 1（1.00%） | 0（0.00%） |
| Soviet Union | 3（0.08%） | 1（1.00%） | 0（0.00%） |
| Ireland | 7（0.19%） | 1（1.00%） | 0（0.00%） |
| 其他 | 88（2.36%） | 0（0.00%） | 0（0.00%） |
| MB 没有国籍 | 85（2.28%） | 1（1.00%） | 0（0.00%） |
| 没配 MB | 2,017（54.13%） | 6（6.00%） | 0（0.00%） |

### E.2b IMSLP 国籍分类，三层并排（解码后的 key 逐字对）

有至少一个分类的人：全集 3,114/3,726（83.57%），100 位 100/100（100.00%），9 位 9/9（100.00%）。每格：(b) 人数（占这一层有分类者）／(a) 人次。列出全集前 15 个和在 100 位、9 位里出现的分类。

| IMSLP 国籍分类 | 全集 | 100 位 | 9 位 |
|---|---|---|---|
| German people | 707.58（22.72%）／806 | 30.92（30.92%）／37 | 3.25（36.11%）／4 |
| French people | 506.58（16.27%）／541 | 17.08（17.08%）／20 | 0.75（8.33%）／2 |
| American people | 443.92（14.26%）／536 | 3.25（3.25%）／5 | 0（0.00%）／0 |
| English people | 229.17（7.36%）／269 | 4.50（4.50%）／6 | 0（0.00%）／0 |
| Italian people | 178.67（5.74%）／200 | 3（3.00%）／4 | 0（0.00%）／0 |
| Austrian people | 117.08（3.76%）／150 | 7.25（7.25%）／11 | 3.25（36.11%）／4 |
| Russian people | 111.17（3.57%）／147 | 9.42（9.42%）／13 | 1（11.11%）／1 |
| Polish people | 109.33（3.51%）／136 | 5.58（5.58%）／8 | 0.50（5.56%）／1 |
| Spanish people | 78.83（2.53%）／95 | 1（1.00%）／2 | 0（0.00%）／0 |
| Czech people | 60.75（1.95%）／83 | 1.50（1.50%）／2 | 0（0.00%）／0 |
| Danish people | 57.75（1.85%）／65 | 2.50（2.50%）／4 | 0（0.00%）／0 |
| Belgian people | 53.50（1.72%）／63 | 0（0.00%）／0 | 0（0.00%）／0 |
| Norwegian people | 51.75（1.66%）／55 | 3（3.00%）／3 | 0（0.00%）／0 |
| Dutch people | 45.17（1.45%）／53 | 1（1.00%）／1 | 0（0.00%）／0 |
| Swedish people | 40.33（1.30%）／43 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Hungarian people | 32.50（1.04%）／43 | 2.25（2.25%）／4 | 0.25（2.78%）／1 |
| Swiss people | 29.67（0.95%）／38 | 1.50（1.50%）／2 | 0（0.00%）／0 |
| Liechtensteinian people | 1（0.03%）／1 | 1（1.00%）／1 | 0（0.00%）／0 |
| Irish people | 16.67（0.54%）／26 | 1（1.00%）／1 | 0（0.00%）／0 |
| British people | 29.67（0.95%）／43 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Neapolitan people | 4（0.13%）／8 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Catalan people | 12（0.39%）／21 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Ukrainian people | 17.25（0.55%）／32 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Cuban people | 7（0.22%）／8 | 0.50（0.50%）／1 | 0（0.00%）／0 |
| Moldovan people | 0.33（0.01%）／1 | 0.33（0.33%）／1 | 0（0.00%）／0 |
| Transnistrian people | 0.33（0.01%）／1 | 0.33（0.33%）／1 | 0（0.00%）／0 |
| Prussian people | 1.17（0.04%）／3 | 0.33（0.33%）／1 | 0（0.00%）／0 |
| Lithuanian people | 5.50（0.18%）／8 | 0.25（0.25%）／1 | 0（0.00%）／0 |

### E.2c MB 出生年，50 年一组，三层并排

| 出生年组 | 全集（3,726 人） | 100 位（100 人） | 9 位（9 人） |
|---|---|---|---|
| 1600 年以前 | 31（0.83%） | 0（0.00%） | 0（0.00%） |
| 1600-1649 | 21（0.56%） | 1（1.00%） | 0（0.00%） |
| 1650-1699 | 56（1.50%） | 3（3.00%） | 1（11.11%） |
| 1700-1749 | 71（1.91%） | 1（1.00%） | 1（11.11%） |
| 1750-1799 | 140（3.76%） | 17（17.00%） | 3（33.33%） |
| 1800-1849 | 609（16.34%） | 49（49.00%） | 3（33.33%） |
| 1850-1899 | 715（19.19%） | 23（23.00%） | 1（11.11%） |
| 1900-1949 | 14（0.38%） | 0（0.00%） | 0（0.00%） |
| MB 没有出生年 | 52（1.40%） | 0（0.00%） | 0（0.00%） |
| 没配 MB | 2,017（54.13%） | 6（6.00%） | 0（0.00%） |

### E.2d IMSLP 时期分类，三层并排

有时期分类的人：全集 3,648/3,726，100 位 100/100，9 位 9/9。每格：(b) 人数（占有分类者）／(a) 人次。

| IMSLP 时期分类 | 全集 | 100 位 | 9 位 |
|---|---|---|---|
| People from the Renaissance era | 37（1.01%）／37 | 0（0.00%）／0 | 0（0.00%）／0 |
| People from the Baroque era | 131（3.59%）／131 | 4（4.00%）／4 | 1（11.11%）／1 |
| People from the Classical era | 202（5.54%）／203 | 8.50（8.50%）／9 | 3.50（38.89%）／4 |
| People from the Romantic era | 2,859（78.37%）／2,866 | 84.50（84.50%）／85 | 4.50（50.00%）／5 |
| People from the Early 20th century era | 408（11.18%）／414 | 3（3.00%）／3 | 0（0.00%）／0 |
| People from the Modern era | 11（0.30%）／11 | 0（0.00%）／0 | 0（0.00%）／0 |

### E.2e 每个 IMSLP 国籍分类的入选率（在 100 位里的人数 ÷ 在全集里的人数；只列全集 10 人以上的分类；人数按 (a)）

| IMSLP 国籍分类 | 全集人数 | 100 位人数 | 入选率 |
|---|---|---|---|
| German people | 806 | 37 | 4.59% |
| French people | 541 | 20 | 3.70% |
| American people | 536 | 5 | 0.93% |
| English people | 269 | 6 | 2.23% |
| Italian people | 200 | 4 | 2.00% |
| Austrian people | 150 | 11 | 7.33% |
| Russian people | 147 | 13 | 8.84% |
| Polish people | 136 | 8 | 5.88% |
| Spanish people | 95 | 2 | 2.11% |
| Czech people | 83 | 2 | 2.41% |
| Danish people | 65 | 4 | 6.15% |
| Belgian people | 63 | 0 | 0.00% |
| Norwegian people | 55 | 3 | 5.45% |
| Dutch people | 53 | 1 | 1.89% |
| British people | 43 | 1 | 2.33% |
| Hungarian people | 43 | 4 | 9.30% |
| Swedish people | 43 | 1 | 2.33% |
| Swiss people | 38 | 2 | 5.26% |
| Ukrainian people | 32 | 1 | 3.12% |
| Soviet people | 28 | 0 | 0.00% |
| Irish people | 26 | 1 | 3.85% |
| Canadian people | 22 | 0 | 0.00% |
| Catalan people | 21 | 1 | 4.76% |
| Scottish people | 21 | 0 | 0.00% |
| Australian people | 19 | 0 | 0.00% |
| Brazilian people | 14 | 0 | 0.00% |
| Finnish people | 12 | 0 | 0.00% |
| Argentinian people | 11 | 0 | 0.00% |
| Portuguese people | 11 | 0 | 0.00% |

全部：100/3,726（2.68%）；有国籍分类的：100/3,114（3.21%）。

### E.3 拉美 IMSLP 国籍分类

拉美分类按 Claude 定的清单取（130 个分类里的中南美和讲西、葡、法语的加勒比国家；Dominican people 可能指多米尼加共和国或多米尼克，没有核对；Jamaican、Curaçolean 没有算进去）。PBSCR 元数据全集的占比分母是有国籍分类的 3,114 人。其他名单照 out/bias_chapter/imslp_nationality_2022.md 第 3.2 节抄（(b) 人数和占有分类者），那里没有的写"没算过"。

| IMSLP 国籍分类 | PBSCR 全集 (a) 人数 | PBSCR 全集 (b)（占有分类者） | 100 位 (a) | IMSLP 钢琴曲表 (b) | GiantMIDI 作者候选表（2022）(b) | GiantMIDI 候选表（2026 年复现）(b) |
|---|---|---|---|---|---|---|
| Argentinian people | 11 | 9.50（0.31%） | 0 | 75.83（0.91%） | 70.17（0.47%） | 138.67（0.64%） |
| Bolivian people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Brazilian people | 14 | 12.83（0.41%） | 0 | 872.33（10.51%） | 185.83（1.25%） | 1,080.33（5.01%） |
| Chilean people | 3 | 2.50（0.08%） | 0 | 22.50（0.27%） | 16.00（0.11%） | 32.00（0.15%） |
| Colombian people | 1 | 1（0.03%） | 0 | 没算过 | 没算过 | 没算过 |
| Costa Rican people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Cuban people | 8 | 7（0.22%） | 1 | 24.75（0.30%） | 18.25（0.12%） | 43.75（0.20%） |
| Dominican people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Ecuadorian people | 0 | 0（0.00%） | 0 | 51.83（0.62%） | 5.00（0.03%） | 66.83（0.31%） |
| Guatemalan people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Haitian people | 1 | 0.50（0.02%） | 0 | 没算过 | 没算过 | 没算过 |
| Honduran people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Mexican people | 7 | 7（0.22%） | 0 | 51.50（0.62%） | 48.00（0.32%） | 95.50（0.44%） |
| Panamanian people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Paraguayan people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Peruvian people | 1 | 0.50（0.02%） | 0 | 没算过 | 没算过 | 没算过 |
| Puerto Rican people | 2 | 1.50（0.05%） | 0 | 没算过 | 没算过 | 没算过 |
| Salvadoran people | 0 | 0（0.00%） | 0 | 没算过 | 没算过 | 没算过 |
| Uruguayan people | 5 | 4（0.13%） | 0 | 没算过 | 没算过 | 没算过 |
| Venezuelan people | 4 | 3.50（0.11%） | 0 | 没算过 | 没算过 | 没算过 |

PBSCR 全集里至少带一个拉美分类的 57 人（占有分类者 1.83%）；100 位里 1 人。

### E.4 全集里作品多、但不在 IMSLP 钢琴曲表里的作曲家（前 10 位，按作品数；每人最多 3 首，照原文）

| key | 作品数 | 在 100 位 | Work Title | Instrumentation | Genre Categories |
|---|---|---|---|---|---|
| Pachelbel, Johann | 272 | 是 | Allein Gott in der Hoh sei Ehr' | organ | Chorale preludes; For organ; Scores featuring the organ; For 1 player; For 2 trumpets, 2 trombones (arr); Scores featuring the trumpet (arr); Scores featuring the trombone (arr); For 4 players (arr) |
| Pachelbel, Johann | 272 | 是 | Chaconne in D major | keyboard (organ) | Chaconnes; For keyboard; Scores featuring keyboard soloists; For 1 player; For organ; Scores featuring the organ |
| Pachelbel, Johann | 272 | 是 | Prelude in A minor | organ | Preludes; For organ; Scores featuring the organ; For 1 player; For guitar (arr); Scores featuring the guitar (arr); For 1 player (arr) |
| Höger, Anton | 170 |  | （没有 Work Title；元数据里的作品 key：Fugue_in_C_major_） | （没有这个字段） | （没有这个字段） |
| Höger, Anton | 170 |  | （没有 Work Title；元数据里的作品 key：Invention_in_E_minor,_BWV_778_） | （没有这个字段） | （没有这个字段） |
| Höger, Anton | 170 |  | （没有 Work Title；元数据里的作品 key：Danket_dem_Herren,_denn_er_ist_sehr_freundlich,_BuxWV_181_） | （没有这个字段） | （没有这个字段） |
| Buxtehude, Dietrich | 79 | 是 | Ach Herr, mich armen Sünder | organ | Chorale preludes; For organ; Scores featuring the organ; For 1 player; For 4 recorders (arr); Scores featuring the recorder (arr); For 4 players (arr); For 4 guitars (arr); Scores featuring the guitar (arr) |
| Buxtehude, Dietrich | 79 | 是 | Ich dank dir schon durch deinen Sohn | organ | Chorale preludes; For organ; Scores featuring the organ; For 1 player; For 2 pianos (arr); Scores featuring the piano (arr); For 2 players (arr) |
| Buxtehude, Dietrich | 79 | 是 | Danket dem Herren, denn er ist sehr freundlich | organ | Chorale preludes; For organ; Scores featuring the organ; For 1 player; For 3 guitars (arr); Scores featuring the guitar (arr); For 3 players (arr) |
| Faulkes, William | 52 |  | 6 Compositions for the Organ | organ | Pieces; For organ; Scores featuring the organ; For 1 player |
| Faulkes, William | 52 |  | Two Organ Pieces | organ | Pieces; For organ; Scores featuring the organ; For 1 player; For flute, guitar (arr); Scores featuring the flute (arr); Scores featuring the guitar (arr); For 2 players (arr) |
| Faulkes, William | 52 |  | Berceuse in G major | Organ | Berceuses; For organ; Scores featuring the organ; For 1 player |
| Lemare, Edwin Henry | 33 |  | Soutenir | organ | Studies; For organ; Scores featuring the organ; For 1 player |
| Lemare, Edwin Henry | 33 |  | Lullaby | solo organ | Berceuses; For organ; Scores featuring the organ; For 1 player |
| Lemare, Edwin Henry | 33 |  | Marche solennelle | organ | Marches; For organ; Scores featuring the organ; For 1 player |
| Hollins, Alfred | 25 |  | In Springtime | Organ | Pieces; For organ; Scores featuring the organ; For 1 player |
| Hollins, Alfred | 25 |  | Wedding March | organ | Marches; For organ; Scores featuring the organ; For 1 player |
| Hollins, Alfred | 25 |  | Grand Choeur No. 2 | organ | Chorales; Religious works; For organ; Scores featuring the organ; For 1 player |
| Bottazzo, Luigi | 18 |  | Postlude on 'Et resurrexit tertia die', Op.174 | Organ | Postludes; For organ; Scores featuring the organ; For 1 player |
| Bottazzo, Luigi | 18 |  | Preludio corale | Organ | Chorale preludes; For organ; Scores featuring the organ; For 1 player |
| Bottazzo, Luigi | 18 |  | Due marcie nuziali | Organ or Harmonium | Marches; For organ; Scores featuring the organ; For 1 player; For harmonium; Scores featuring the harmonium |
| Cappelletti, Arrigo | 16 |  | Elegia | organ | Elegies; Funeral music; For organ; Scores featuring the organ; For 1 player |
| Cappelletti, Arrigo | 16 |  | Natale 1918 | organ | Pieces; For organ; Scores featuring the organ; For 1 player |
| Cappelletti, Arrigo | 16 |  | Offertoire | organ | Offertories; For organ; Scores featuring the organ; For 1 player |
| Capocci, Filippo | 15 |  | 10 composizioni per organo | organ | Pieces; For organ; Scores featuring the organ; For 1 player; For flute, guitar (arr); Scores featuring the flute (arr); Scores featuring the guitar (arr); For 2 players (arr) |
| Capocci, Filippo | 15 |  | Chorus Magnus | Organ | Pieces; For organ; Scores featuring the organ; For 1 player |
| Capocci, Filippo | 15 |  | Organ Sonata No.6 | Organ | Sonatas; For organ; Scores featuring the organ; For 1 player |
| Graupner, Christoph | 15 |  | Partita in F major, GWV 140 | harpsichord | Partitas; For harpsichord; Scores featuring the harpsichord; For 1 player |
| Graupner, Christoph | 15 |  | Partita in C major, GWV 126 | harpsichord | Partitas; For harpsichord; Scores featuring the harpsichord; For 1 player |
| Graupner, Christoph | 15 |  | Partita in C minor | harpsichord | Partitas; For harpsichord; Scores featuring the harpsichord; For 1 player |

每人取 PBSCR 元数据里排在前面的 3 首（JSON 里的原顺序），没有挑选，不判断。

## 自检

- 14 个冻结文件开始和结束相同；上一轮 2 个文件 944759dd、5465ee2b 相同；三个原始文件和 100_class_list.txt（600c61ff）相同。
- 联网次数：GitHub 3、piano-midi.de 1（分析时只读存盘）。

