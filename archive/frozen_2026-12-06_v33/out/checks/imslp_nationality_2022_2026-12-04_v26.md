# GiantMIDI 作者候选表（2022）在 IMSLP 国籍分类下的分布（用途 A）

**用途 A（会议论文的语料库偏差分析）。只读，不联网；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字暂时不进论文。** 目的：区分"IMSLP 后来才收进的作曲家"和"GiantMIDI 作者的筛选"。

- 脚本：bias_imslp_nationality_2022.py（SHA-256 前 8 位 509c78d9），运行时间 2026-12-04 02:16:49（本机时间）。
- 名单、来源分开叫；标签原样列，不合并、不改名、不翻译；几个分类分开列，不相加。

## 0. 数据来源说明

**五个名单（作曲家 key 都去掉非人名）：**

1. IMSLP 钢琴曲表：raw/imslp_piano_solo.csv，用户用 imslp_crawler.py 经 IMSLP API 从 Category:For_piano 抓的，文件最后写入 2026-10-14 18:08（+13:00）。key 是 IMSLP 作曲家分类页名，10,485 个。逐字对 IMSLP key。
2. GiantMIDI 候选表（2026 年复现）：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表。key 是"姓, 名"，27,386 个。逐字对 IMSLP key。
3. GiantMIDI 作者候选表（2022）：GiantMIDI 作者在仓库里发布的 resources/full_music_pieces.csv（上游提交 3d22a5d3，2022-01-21；144,079 行），CLAUDE.md 里叫"作者候选表（2022）"。**这次用的是项目里的 out/stage1_composer/composer_map_giantmidi_authors2022.csv 的作曲家 key**（stage1_giantmidi_authors.py 2026-11-18 从外部 GiantMIDI 文件夹的原文件读出，读法和复现表相同，key 是"姓, 名"；18,067 个，去掉 35 个非人名后 18,032 个，和 composer_map_giantmidi_authors2022_check.md 的口径相同）；没有再读外部文件夹。逐字对 IMSLP key。
4. GiantMIDI 作者作曲家表：raw/composers_manually_checked.csv，GiantMIDI 作者在仓库里发布的作曲家表（resources/，上游提交 3d22a5d3）。作者论文称人工核对过；本项目没有核对过，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。去掉 3 个非人名后 2,783 个。对上办法同上一轮：先用 r3 对照表的 source_split_key 逐字对 IMSLP key，再经 MB 作曲家的 IMSLP 链接（只认正好一个分类页）。
5. MAESTRO：raw/maestro-v3.0.0.csv，作曲家 43 位（composer_map_maestro.csv）。经 MB 作曲家的 IMSLP 链接。

**来源：**

- IMSLP 国籍分类：Category:People by nationality 的 130 个子分类，存盘的 out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），IMSLP API 2026-11-21T09:25:54+00:00 到 2026-11-21T09:34:58+00:00（UTC）取的。没有再联网。
- IMSLP 时期分类：Category:People by time period 的 8 个子分类，存盘的 out/bias_chapter/imslp_period_probe/responses.json（73c5f137），IMSLP API 2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00（UTC）取的。没有再联网。
- MB 作曲家的 IMSLP 链接：本地 MB 库（2026-11-04 00:22 UTC 的快照），只读 SELECT；MB 配对用冻结的 r3 对照表套用复核修正表。

## 1. 自检（都通过）

| 检查 | 结果 |
|---|---|
| 14 个冻结文件运行开始、结束 | 运行中没有变 |
| 这个脚本读的 20 个文件（EXPECTED_INPUTS） | 指纹和脚本里写的相同 |
| 上一轮文件和判断表 | bias_imslp_nationality_full.py d7a106e1、out/bias_chapter/imslp_nationality_full.md fb65ef95、out/bias_chapter/nationality_accuracy_sample.md 0c46cc6b、out/bias_chapter/imslp_period_probe/responses.json 73c5f137、out/bias_chapter/imslp_nationality_probe/responses.json a3f498a6、validation/nationality_accuracy_judgments.csv e374c915 |
| 有至少一个 IMSLP 国籍分类（和上一轮相同） | IMSLP 钢琴曲表 8,300、GiantMIDI 候选表（2026 年复现） 21,554、GiantMIDI 作者作曲家表 2,489、MAESTRO 43 |
| GiantMIDI 作者作曲家表按办法分 | 逐字对 IMSLP key 2,464、经 MB 作曲家的 IMSLP 链接 25（和上一轮相同） |
| 带 Brazilian people（(a) 人次） | IMSLP 钢琴曲表 882、GiantMIDI 候选表（2026 年复现） 1,095（和上一轮相同） |
| 六个拉美分类都在 130 个 IMSLP 国籍分类里 | 是 |

## 2. GiantMIDI 作者候选表（2022）：IMSLP 国籍分类（逐字对 IMSLP key）

分母 18,032 个作曲家（去掉非人名）；在已取的 IMSLP 分类成员（国籍分类、未分类、时期分类）里的 17,630 个；有至少一个 IMSLP 国籍分类的 14,836 个（82.28%）；在 IMSLP 未分类里的 2,795 个；有多个 IMSLP 国籍分类的 2,158 个；出现的 IMSLP 国籍分类 109 个。(b) 有 n 个分类的每个分类算 1/n，合计等于有分类的人数；(a) 一个作曲家有几个分类就各算一次；百分比的分母是有分类的人数。按 (b) 从大到小排。

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 2,715.58 | 18.30% | 3,041 | 20.50% |
| 2 | French people | 2,258.33 | 15.22% | 2,409 | 16.24% |
| 3 | Italian people | 1,987.00 | 13.39% | 2,204 | 14.86% |
| 4 | American people | 1,625.17 | 10.95% | 1,877 | 12.65% |
| 5 | English people | 1,240.67 | 8.36% | 1,387 | 9.35% |
| 6 | Austrian people | 520.67 | 3.51% | 636 | 4.29% |
| 7 | Spanish people | 403.92 | 2.72% | 458 | 3.09% |
| 8 | Belgian people | 366.67 | 2.47% | 424 | 2.86% |
| 9 | Polish people | 316.33 | 2.13% | 400 | 2.70% |
| 10 | Russian people | 312.33 | 2.11% | 420 | 2.83% |
| 11 | British people | 289.08 | 1.95% | 377 | 2.54% |
| 12 | Czech people | 268.17 | 1.81% | 353 | 2.38% |
| 13 | Dutch people | 251.83 | 1.70% | 296 | 2.00% |
| 14 | Danish people | 185.83 | 1.25% | 207 | 1.40% |
| 15 | Brazilian people | 185.83 | 1.25% | 190 | 1.28% |
| 16 | Neapolitan people | 127.17 | 0.86% | 255 | 1.72% |
| 17 | Swiss people | 126.42 | 0.85% | 153 | 1.03% |
| 18 | Hungarian people | 123.08 | 0.83% | 153 | 1.03% |
| 19 | Swedish people | 119.58 | 0.81% | 133 | 0.90% |
| 20 | Canadian people | 102.00 | 0.69% | 124 | 0.84% |
| 21 | Norwegian people | 95.08 | 0.64% | 103 | 0.69% |
| 22 | Scottish people | 81.50 | 0.55% | 107 | 0.72% |
| 23 | Portuguese people | 80.67 | 0.54% | 88 | 0.59% |
| 24 | Australian people | 73.67 | 0.50% | 91 | 0.61% |
| 25 | Argentinian people | 70.17 | 0.47% | 78 | 0.53% |
| 26 | Irish people | 64.08 | 0.43% | 92 | 0.62% |
| 27 | Japanese people | 62.50 | 0.42% | 64 | 0.43% |
| 28 | Ukrainian people | 58.58 | 0.39% | 100 | 0.67% |
| 29 | Finnish people | 55.33 | 0.37% | 58 | 0.39% |
| 30 | Soviet people | 53.50 | 0.36% | 108 | 0.73% |
| 31 | Catalan people | 48.83 | 0.33% | 81 | 0.55% |
| 32 | Mexican people | 48.00 | 0.32% | 51 | 0.34% |
| 33 | Azerbaijani people | 31.00 | 0.21% | 31 | 0.21% |
| 34 | Croatian people | 28.17 | 0.19% | 34 | 0.23% |
| 35 | Chinese people | 27.00 | 0.18% | 29 | 0.20% |
| 36 | Welsh people | 24.50 | 0.17% | 35 | 0.24% |
| 37 | Romanian people | 19.50 | 0.13% | 24 | 0.16% |
| 38 | Armenian people | 18.50 | 0.12% | 24 | 0.16% |
| 39 | Venezuelan people | 18.50 | 0.12% | 19 | 0.13% |
| 40 | Cuban people | 18.25 | 0.12% | 21 | 0.14% |
| 41 | Greek people | 17.83 | 0.12% | 20 | 0.13% |
| 42 | Turkish people | 16.83 | 0.11% | 20 | 0.13% |
| 43 | New Zealander people | 16.50 | 0.11% | 22 | 0.15% |
| 44 | Chilean people | 16.00 | 0.11% | 19 | 0.13% |
| 45 | Peruvian people | 16.00 | 0.11% | 17 | 0.11% |
| 46 | Flemish people | 15.75 | 0.11% | 29 | 0.20% |
| 47 | Lithuanian people | 14.50 | 0.10% | 22 | 0.15% |
| 48 | Latvian people | 11.92 | 0.08% | 20 | 0.13% |
| 49 | Iranian people | 11.50 | 0.08% | 12 | 0.08% |
| 50 | Slovenian people | 11.17 | 0.08% | 15 | 0.10% |
| 51 | Uruguayan people | 11.00 | 0.07% | 13 | 0.09% |
| 52 | Indian people | 10.67 | 0.07% | 14 | 0.09% |
| 53 | Basque people | 10.50 | 0.07% | 15 | 0.10% |
| 54 | Serbian people | 10.00 | 0.07% | 11 | 0.07% |
| 55 | Colombian people | 9.50 | 0.06% | 11 | 0.07% |
| 56 | Slovakian people | 9.33 | 0.06% | 15 | 0.10% |
| 57 | Israeli people | 9.00 | 0.06% | 10 | 0.07% |
| 58 | Guatemalan people | 8.00 | 0.05% | 8 | 0.05% |
| 59 | Prussian people | 7.08 | 0.05% | 14 | 0.09% |
| 60 | Puerto Rican people | 7.00 | 0.05% | 8 | 0.05% |
| 61 | Bulgarian people | 6.50 | 0.04% | 7 | 0.05% |
| 62 | Ecuadorian people | 5.00 | 0.03% | 6 | 0.04% |
| 63 | Luxembourgish people | 4.50 | 0.03% | 5 | 0.03% |
| 64 | South African people | 4.50 | 0.03% | 6 | 0.04% |
| 65 | South Korean people | 4.33 | 0.03% | 7 | 0.05% |
| 66 | Estonian people | 4.33 | 0.03% | 9 | 0.06% |
| 67 | Georgian people | 4.00 | 0.03% | 6 | 0.04% |
| 68 | Nigerian people | 4.00 | 0.03% | 4 | 0.03% |
| 69 | Bohemian people | 3.83 | 0.03% | 5 | 0.03% |
| 70 | Albanian people | 3.00 | 0.02% | 3 | 0.02% |
| 71 | Costa Rican people | 3.00 | 0.02% | 3 | 0.02% |
| 72 | Maltese people | 3.00 | 0.02% | 5 | 0.03% |
| 73 | Belarusian people | 2.33 | 0.02% | 4 | 0.03% |
| 74 | Korean people | 2.33 | 0.02% | 5 | 0.03% |
| 75 | Bolivian people | 2.00 | 0.01% | 2 | 0.01% |
| 76 | Filipino people | 2.00 | 0.01% | 2 | 0.01% |
| 77 | Honduran people | 2.00 | 0.01% | 2 | 0.01% |
| 78 | Icelandic people | 2.00 | 0.01% | 2 | 0.01% |
| 79 | Macedonian people | 2.00 | 0.01% | 3 | 0.02% |
| 80 | Monégasque people | 2.00 | 0.01% | 3 | 0.02% |
| 81 | Algerian people | 1.50 | 0.01% | 2 | 0.01% |
| 82 | Egyptian people | 1.50 | 0.01% | 2 | 0.01% |
| 83 | Taiwanese people | 1.50 | 0.01% | 2 | 0.01% |
| 84 | Walloon people | 1.50 | 0.01% | 2 | 0.01% |
| 85 | Bosnian people | 1.00 | 0.01% | 1 | 0.01% |
| 86 | Corsican people | 1.00 | 0.01% | 2 | 0.01% |
| 87 | Galician people | 1.00 | 0.01% | 2 | 0.01% |
| 88 | Ghanaian people | 1.00 | 0.01% | 1 | 0.01% |
| 89 | Hawaiian people | 1.00 | 0.01% | 2 | 0.01% |
| 90 | Liechtensteinian people | 1.00 | 0.01% | 1 | 0.01% |
| 91 | Malaysian people | 1.00 | 0.01% | 1 | 0.01% |
| 92 | Palestinian people | 1.00 | 0.01% | 1 | 0.01% |
| 93 | Panamanian people | 1.00 | 0.01% | 1 | 0.01% |
| 94 | Paraguayan people | 1.00 | 0.01% | 1 | 0.01% |
| 95 | Salvadoran people | 1.00 | 0.01% | 1 | 0.01% |
| 96 | Singaporean people | 1.00 | 0.01% | 1 | 0.01% |
| 97 | Syrian people | 1.00 | 0.01% | 1 | 0.01% |
| 98 | Unaffiliated people | 1.00 | 0.01% | 1 | 0.01% |
| 99 | Haitian people | 0.83 | 0.01% | 2 | 0.01% |
| 100 | Dominican people | 0.75 | 0.01% | 2 | 0.01% |
| 101 | Moldovan people | 0.67 | 0.00% | 2 | 0.01% |
| 102 | Transnistrian people | 0.67 | 0.00% | 2 | 0.01% |
| 103 | Cypriot people | 0.50 | 0.00% | 1 | 0.01% |
| 104 | Kazakhstani people | 0.50 | 0.00% | 1 | 0.01% |
| 105 | Sammarinese people | 0.50 | 0.00% | 1 | 0.01% |
| 106 | Sorbian people | 0.50 | 0.00% | 1 | 0.01% |
| 107 | Thai people | 0.50 | 0.00% | 1 | 0.01% |
| 108 | Uzbekistani people | 0.50 | 0.00% | 1 | 0.01% |
| 109 | North Korean people | 0.33 | 0.00% | 1 | 0.01% |

## 3. 六个拉美 IMSLP 国籍分类在五个名单里（每个分类分开列，不相加）

### 3.1 每个名单有至少一个 IMSLP 国籍分类的人数

| 名单 | 怎么对上 IMSLP | 分母（全部作曲家） | 有至少一个 IMSLP 国籍分类 |
|---|---|---|---|
| IMSLP 钢琴曲表 | 逐字对 IMSLP key | 10,485 | 8,300（79.16%） |
| GiantMIDI 候选表（2026 年复现） | 逐字对 IMSLP key | 27,386 | 21,554（78.70%） |
| GiantMIDI 作者候选表（2022） | 逐字对 IMSLP key | 18,032 | 14,836（82.28%） |
| GiantMIDI 作者作曲家表 | 逐字对 IMSLP key、经 MB 作曲家的 IMSLP 链接 | 2,783 | 2,489（89.44%） |
| MAESTRO | 经 MB 作曲家的 IMSLP 链接 | 43 | 43（100.00%） |

### 3.2 IMSLP 国籍分类按 (b) 的人数（括号里是占该名单有分类者的百分比）

| IMSLP 国籍分类 | IMSLP 钢琴曲表 | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者候选表（2022） | GiantMIDI 作者作曲家表 | MAESTRO |
|---|---|---|---|---|---|
| Brazilian people | 872.33（10.51%） | 1,080.33（5.01%） | 185.83（1.25%） | 32.50（1.31%） | 0.00（0.00%） |
| Argentinian people | 75.83（0.91%） | 138.67（0.64%） | 70.17（0.47%） | 16.83（0.68%） | 0.00（0.00%） |
| Mexican people | 51.50（0.62%） | 95.50（0.44%） | 48.00（0.32%） | 14.50（0.58%） | 0.00（0.00%） |
| Cuban people | 24.75（0.30%） | 43.75（0.20%） | 18.25（0.12%） | 7.75（0.31%） | 0.00（0.00%） |
| Ecuadorian people | 51.83（0.62%） | 66.83（0.31%） | 5.00（0.03%） | 1.50（0.06%） | 0.00（0.00%） |
| Chilean people | 22.50（0.27%） | 32.00（0.15%） | 16.00（0.11%） | 4.50（0.18%） | 0.00（0.00%） |

### 3.3 同上，按 (a) 的人次

| IMSLP 国籍分类 | IMSLP 钢琴曲表 | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者候选表（2022） | GiantMIDI 作者作曲家表 | MAESTRO |
|---|---|---|---|---|---|
| Brazilian people | 882 | 1,095 | 190 | 33 | 0 |
| Argentinian people | 81 | 151 | 78 | 19 | 0 |
| Mexican people | 53 | 99 | 51 | 15 | 0 |
| Cuban people | 28 | 48 | 21 | 9 | 0 |
| Ecuadorian people | 54 | 71 | 6 | 2 | 0 |
| Chilean people | 25 | 36 | 19 | 6 | 0 |

## 4. 只对 Brazilian people（IMSLP 国籍分类）：名单之间的重叠（逐字对 key）

| 问题 | 人数 |
|---|---|
| GiantMIDI 候选表（2026 年复现）里带 Brazilian people 的 | 1,095 |
| 　其中 key 也在GiantMIDI 作者候选表（2022）里的 | 188（17.17%） |
| 　其中 key 不在GiantMIDI 作者候选表（2022）里的 | 907（82.83%） |
| 　　不在的人里，带 1945 年以前的 IMSLP 时期分类的 | 854（94.16%） |
| 　　不在的人里，没有 1945 年以前的 IMSLP 时期分类的 | 53 |
| GiantMIDI 作者候选表（2022）里带 Brazilian people 的 | 190 |
| 　其中在GiantMIDI 作者作曲家表里的（按上一轮的对上办法得到的 key） | 33（17.37%） |
| 　其中 key 也在GiantMIDI 候选表（2026 年复现）里的 | 188 |
| IMSLP 钢琴曲表里带 Brazilian people 的 | 882 |
| 　其中 key 也在GiantMIDI 作者候选表（2022）里的 | 88（9.98%） |

GiantMIDI 候选表（2026 年复现）里带 Brazilian people 的人，按是否在GiantMIDI 作者候选表（2022）里分，再按 IMSLP 时期分类数人数（一人可以有多个时期）：

| IMSLP 时期分类 | key 也在GiantMIDI 作者候选表（2022）里（188 人） | key 不在GiantMIDI 作者候选表（2022）里（907 人） |
|---|---|---|
| People from the Ancient era | 0 | 0 |
| People from the Medieval era | 0 | 0 |
| People from the Renaissance era | 0 | 0 |
| People from the Baroque era | 0 | 0 |
| People from the Classical era | 21 | 10 |
| People from the Romantic era | 73 | 331 |
| People from the Early 20th century era | 43 | 513 |
| People from the Modern era | 51 | 53 |

## 局限

- key 只按名字逐字比较，同名的另一个人会被当成同一个人，写法不同的同一个人会被当成两个人；没有核对。
- IMSLP 分类是 2026-11 取的状态；2022 年作者生成候选表时，IMSLP 的分类和作曲家页可能不同，这里看不出来。
- 只取了分类的直接成员。
