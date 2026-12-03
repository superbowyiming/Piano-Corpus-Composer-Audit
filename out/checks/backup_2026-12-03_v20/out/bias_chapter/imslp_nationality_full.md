# IMSLP 国籍分类完整分布和时期分类（IMSLP 试探第二步，用途 A）

**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。**

- 脚本：bias_imslp_nationality_full.py（SHA-256 前 8 位 d7a106e1），运行时间 2026-11-22 17:36:13（本机时间）。
- 名字的用法："GiantMIDI 作者作曲家表"就是 CLAUDE.md 里的旧简称"人工核对表"；作者论文称人工核对过，本项目没有核对过，并已发现明显错误。不同来源的标签原样列，不合并、不改名、不互相翻译。

## 0. 数据来源说明

**四个名单：**

1. IMSLP 钢琴曲表：raw/imslp_piano_solo.csv，用户用自己的 imslp_crawler.py 经 IMSLP API 从 Category:For_piano 抓的；文件最后写入 2026-10-14 18:08（+13:00，文件系统时间，推断约等于抓取结束）。作曲家 key 是 Composer 列，就是 IMSLP 作曲家分类页名；去掉非人名后 10,485 个。MB 配对：out/stage1_composer/composer_map_imslp_r3.csv 套用复核修正表。
2. GiantMIDI 候选表（2026 年复现）：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表（不是 GiantMIDI-Piano 语料库）。作曲家 key 是"姓, 名"，和 IMSLP 分类页名同一写法；去掉非人名后 27,386 个。MB 配对：composer_map_giantmidi_r3.csv 套用复核修正表。
3. GiantMIDI 作者作曲家表：raw/composers_manually_checked.csv，GiantMIDI 作者在仓库里发布的作曲家表（resources/ 下，上游提交 3d22a5d3，2022-01-21；最早出现于提交 f00c0723，2021-11-02）。作者论文称人工核对过；本项目没有核对过这张表，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。2,786 行，去掉 3 个非人名后 2,783 个。MB 配对：composer_map_manual_checked_r3.csv 套用复核修正表（CLAUDE.md 旧简称"人工核对表"）。这张表自带的国籍列这次不用。
4. MAESTRO：raw/maestro-v3.0.0.csv（v3.0.0），作曲家 44 位（composer_map_maestro.csv，全部配上 MB）。

**三个国籍来源和一个时期来源：**

- MB 国籍（nationality_approx）：冻结总表 out/stage3_composer_r3/composer_master.csv（acaf0568）的 nationality_approx，由 MB 的 area 按阶段 3 的规则得出；本地 MB 库是 2026-11-04 00:22 UTC 的快照（replication_control）。对上名单的办法：经 MB 配对（usable）。
- Wikidata 公民身份（P27）：out/bias_chapter/wikidata_probe/main.json（e8f72d8c），Wikidata Query Service 2026-11-20 10:32:18 UTC 的一次查询；对上名单的办法：P839（IMSLP ID）网址解码、下划线换空格、去掉 "Category:" 后逐字对 IMSLP key。
- IMSLP 国籍分类：Category:People by nationality 的 130 个子分类，out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），IMSLP API 2026-11-21T09:25:54+00:00 到 2026-11-21T09:34:58+00:00（UTC）取的。对上名单的办法：IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）逐字对 IMSLP key；GiantMIDI 作者作曲家表先逐字对 IMSLP key、再经 MB 作曲家的 IMSLP 链接；MAESTRO 经 MB 作曲家的 IMSLP 链接（见 C 节）。
- IMSLP 时期分类：Category:People by time period 的 8 个子分类，out/bias_chapter/imslp_period_probe/responses.json，IMSLP API 2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00（UTC）取的。对上名单的办法同 IMSLP 国籍分类。

**抽样证据另用的：**

- IMSLP 作曲家页原文（wikitext）：同一次联网（2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00 UTC），存在 out/bias_chapter/imslp_period_probe/responses.json。
- Wikidata 英文名和描述：out/bias_chapter/imslp_period_probe/wikidata_sample_labels.json，2026-11-22T04:35:01+00:00（UTC）的一次小查询。
- MB comment 和 MB 作曲家的 IMSLP 链接：本地 MB 库（同上快照），只读 SELECT。

## A. 指纹

| 文件 | 预期 | 运行开始 | 运行结束 |
|---|---|---|---|
| validation/stage1_r3_review.csv | 076255a0 | 076255a0 | 076255a0 |
| out/stage1_composer/composer_map_imslp_r3.csv | 9156533d | 9156533d | 9156533d |
| out/stage1_composer/composer_map_giantmidi_r3.csv | f7c38c42 | f7c38c42 | f7c38c42 |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 2506ccd9 | 2506ccd9 | 2506ccd9 |
| out/stage3_composer_r3/composer_master.csv | acaf0568 | acaf0568 | acaf0568 |
| out/stage3_composer_r3/composer_master_report.md | 9595cdd6 | 9595cdd6 | 9595cdd6 |
| out/stage3_composer_r3/composer_not_in_master.csv | 428ffa5f | 428ffa5f | 428ffa5f |
| out/bias_chapter/nationality_comparison_r3.md | ae9da0e7 | ae9da0e7 | ae9da0e7 |
| out/bias_chapter/era_comparison.md | 81199dc0 | 81199dc0 | 81199dc0 |
| validation/manual_checked_vs_mb_review_r3.csv | 72a9d82d | 72a9d82d | 72a9d82d |
| stage1_r3_review.py | 36a2b040 | 36a2b040 | 36a2b040 |
| stage3_composer_master_r3.py | 54a06c2d | 54a06c2d | 54a06c2d |
| bias_nationality_comparison_r3.py | 2cb75fbd | 2cb75fbd | 2cb75fbd |
| bias_era_comparison.py | 2e20a47d | 2e20a47d | 2e20a47d |

| 国籍试探和 Wikidata 存盘文件 | 预期 | 运行时 |
|---|---|---|
| bias_imslp_nationality_probe.py | bc4f8c6d | bc4f8c6d |
| out/bias_chapter/imslp_nationality_probe.md | 6063aada | 6063aada |
| out/bias_chapter/imslp_nationality_probe_sample.md | 259485c9 | 259485c9 |
| out/bias_chapter/imslp_nationality_probe/responses.json | a3f498a6 | a3f498a6 |
| out/bias_chapter/imslp_nationality_probe/meta.json | 58a84449 | 58a84449 |
| out/bias_chapter/wikidata_probe/main.json | e8f72d8c | e8f72d8c |
| bias_wikidata_recount.py | f72fcc4b | f72fcc4b |

## B. IMSLP 时期分类（Category:People by time period 的子分类）

- 取法和国籍试探完全相同（导入它的 Fetcher：GET https://imslp.org/api.php，间隔 1.5 秒，User-Agent `PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe of IMSLP nationality categories)`，满 500 个按最后一个 sortkey 翻页，categoryinfo 核对）。
- 这次运行读的是存盘结果（out/bias_chapter/imslp_period_probe/），没有联网。联网那次：
- 请求 116 次（分类成员 113 次、categoryinfo 1 次、作曲家页原文 2 次、失败 0 次），时间 2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00（UTC）。
- Category:People by time period 的子分类正好 8 个。时期范围是 IMSLP 自己写的（用户给的）。

| IMSLP 时期分类 | IMSLP 写的范围 | 人（namespace 14） | 其他成员 | categoryinfo subcats | 核对 |
|---|---|---|---|---|---|
| People from the Ancient era |  | 50 | 0 | 50 | 一致 |
| People from the Medieval era | 476-1400 | 247 | 0 | 247 | 一致 |
| People from the Renaissance era | 1400-1600 | 2087 | 0 | 2087 | 一致 |
| People from the Baroque era | 1600-1760 | 3195 | 0 | 3195 | 一致 |
| People from the Classical era | 1730-1820 | 3606 | 0 | 3606 | 一致 |
| People from the Romantic era | 1815-1910 | 21251 | 0 | 21251 | 一致 |
| People from the Early 20th century era | 1900-1945 | 13587 | 0 | 13587 | 一致 |
| People from the Modern era | 1945 至今 | 9171 | 0 | 9171 | 一致 |

有时期分类的不同的人 52,958 个。

## C. GiantMIDI 作者作曲家表和 MAESTRO 怎么接上 IMSLP 分类

"已取的 IMSLP 分类成员"指国籍试探取到的 130 个 IMSLP 国籍分类和未分类，加这次取到的 8 个 IMSLP 时期分类，它们的成员（namespace 14）合计 53,986 个不同的 key。

**GiantMIDI 作者作曲家表**（分母 2,783，去掉 3 个非人名）：

1. 逐字对 IMSLP key：作曲家名用 r3 对照表的 source_split_key（把"名 姓"拆成"姓, 名"，拆法不确定的有 139 个），和已取的 IMSLP 分类成员逐字比较：对上 2,676 个。
2. 经 MB 作曲家的 IMSLP 链接：第 1 步没对上、但配上了 MB 作曲家的 38 个，查 MB 里这位作曲家的 IMSLP 链接（link_type IMSLP，artist→url，按名字查到唯一的 id 754），只有链接正好指向一个 IMSLP 作曲家分类页时才算对上：对上 33 个；没有 IMSLP 分类页链接的 5 个；指向不止一个分类页的 0 个。对上的 key 里不在已取的 IMSLP 分类成员里的 8 个（算对上，但没有任何 IMSLP 分类）。
3. 第 1 步没对上、也没配上 MB 的 69 个，没有办法接上。
4. 两种办法合计对上 2,709 个，还剩 74 个没对上。

**MAESTRO**（分母 44，全部配上了 MB）：经 MB 作曲家的 IMSLP 链接 对上 44 个；没有 IMSLP 分类页链接的 0 个；指向不止一个分类页的 0 个；对上的 key 里不在已取的 IMSLP 分类成员里的 0 个。

IMSLP 钢琴曲表和 GiantMIDI 候选表的 key 本来就是 IMSLP 分类页名的写法，和国籍试探一样逐字对 IMSLP key。

## D. 四个名单的 IMSLP 国籍分类完整分布

国籍来源只用 IMSLP 国籍分类。(a) 一个作曲家有几个分类就各算一次；(b) 有 n 个分类的每个分类算 1/n，合计等于有分类的人数。百分比的分母是该名单里有至少一个 IMSLP 国籍分类的人数。按 (b) 从大到小排。

| 名单 | 怎么对上 IMSLP | 分母（全部作曲家） | 有至少一个 IMSLP 国籍分类 | 有多个 IMSLP 国籍分类 | 出现的 IMSLP 国籍分类数 |
|---|---|---|---|---|---|
| IMSLP 钢琴曲表 | 逐字对 IMSLP key | 10,485 | 8,300（79.16%） | 1,044 | 102 |
| GiantMIDI 候选表（2026 年复现） | 逐字对 IMSLP key | 27,386 | 21,554（78.70%） | 2,464 | 116 |
| GiantMIDI 作者作曲家表 | 逐字对 IMSLP key 2,464 人有分类、经 MB 作曲家的 IMSLP 链接 25 人有分类 | 2,783 | 2,489（89.44%） | 416 | 79 |
| MAESTRO | 经 MB 作曲家的 IMSLP 链接 | 44 | 44（100.00%） | 13 | 17 |

### D.1 IMSLP 钢琴曲表：IMSLP 国籍分类（逐字对 IMSLP key）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | American people | 1,291.33 | 15.56% | 1,457 | 17.55% |
| 2 | French people | 1,197.33 | 14.43% | 1,268 | 15.28% |
| 3 | German people | 1,115.33 | 13.44% | 1,278 | 15.40% |
| 4 | Brazilian people | 872.33 | 10.51% | 882 | 10.63% |
| 5 | English people | 425.75 | 5.13% | 488 | 5.88% |
| 6 | Italian people | 340.83 | 4.11% | 388 | 4.67% |
| 7 | Polish people | 295.42 | 3.56% | 340 | 4.10% |
| 8 | Austrian people | 257.17 | 3.10% | 321 | 3.87% |
| 9 | Russian people | 256.42 | 3.09% | 341 | 4.11% |
| 10 | Spanish people | 193.58 | 2.33% | 221 | 2.66% |
| 11 | British people | 171.58 | 2.07% | 213 | 2.57% |
| 12 | Czech people | 170.92 | 2.06% | 211 | 2.54% |
| 13 | Dutch people | 105.17 | 1.27% | 118 | 1.42% |
| 14 | Belgian people | 103.67 | 1.25% | 115 | 1.39% |
| 15 | Danish people | 93.50 | 1.13% | 101 | 1.22% |
| 16 | Hungarian people | 81.17 | 0.98% | 100 | 1.20% |
| 17 | Canadian people | 77.33 | 0.93% | 84 | 1.01% |
| 18 | Argentinian people | 75.83 | 0.91% | 81 | 0.98% |
| 19 | Norwegian people | 73.83 | 0.89% | 78 | 0.94% |
| 20 | Swedish people | 72.17 | 0.87% | 78 | 0.94% |
| 21 | Swiss people | 72.00 | 0.87% | 84 | 1.01% |
| 22 | Australian people | 61.33 | 0.74% | 71 | 0.86% |
| 23 | Soviet people | 60.50 | 0.73% | 106 | 1.28% |
| 24 | Ecuadorian people | 51.83 | 0.62% | 54 | 0.65% |
| 25 | Mexican people | 51.50 | 0.62% | 53 | 0.64% |
| 26 | Scottish people | 48.00 | 0.58% | 60 | 0.72% |
| 27 | Ukrainian people | 47.75 | 0.58% | 81 | 0.98% |
| 28 | Portuguese people | 37.83 | 0.46% | 43 | 0.52% |
| 29 | Japanese people | 37.33 | 0.45% | 40 | 0.48% |
| 30 | Chinese people | 35.83 | 0.43% | 39 | 0.47% |
| 31 | Finnish people | 34.83 | 0.42% | 36 | 0.43% |
| 32 | Irish people | 33.33 | 0.40% | 48 | 0.58% |
| 33 | Catalan people | 27.50 | 0.33% | 43 | 0.52% |
| 34 | Cuban people | 24.75 | 0.30% | 28 | 0.34% |
| 35 | Chilean people | 22.50 | 0.27% | 25 | 0.30% |
| 36 | Romanian people | 22.50 | 0.27% | 25 | 0.30% |
| 37 | Armenian people | 18.33 | 0.22% | 23 | 0.28% |
| 38 | Greek people | 17.83 | 0.21% | 19 | 0.23% |
| 39 | Filipino people | 17.50 | 0.21% | 18 | 0.22% |
| 40 | Venezuelan people | 13.50 | 0.16% | 14 | 0.17% |
| 41 | Peruvian people | 13.33 | 0.16% | 16 | 0.19% |
| 42 | Uruguayan people | 13.00 | 0.16% | 15 | 0.18% |
| 43 | Iranian people | 11.50 | 0.14% | 12 | 0.14% |
| 44 | Croatian people | 11.00 | 0.13% | 12 | 0.14% |
| 45 | Turkish people | 11.00 | 0.13% | 13 | 0.16% |
| 46 | Lithuanian people | 10.92 | 0.13% | 15 | 0.18% |
| 47 | Basque people | 10.50 | 0.13% | 14 | 0.17% |
| 48 | Colombian people | 10.50 | 0.13% | 11 | 0.13% |
| 49 | Azerbaijani people | 10.00 | 0.12% | 10 | 0.12% |
| 50 | Bolivian people | 10.00 | 0.12% | 10 | 0.12% |
| 51 | Latvian people | 9.42 | 0.11% | 15 | 0.18% |
| 52 | Bulgarian people | 8.50 | 0.10% | 9 | 0.11% |
| 53 | Israeli people | 8.00 | 0.10% | 8 | 0.10% |
| 54 | Neapolitan people | 8.00 | 0.10% | 15 | 0.18% |
| 55 | Taiwanese people | 7.83 | 0.09% | 10 | 0.12% |
| 56 | Welsh people | 7.58 | 0.09% | 11 | 0.13% |
| 57 | Icelandic people | 7.50 | 0.09% | 8 | 0.10% |
| 58 | Indian people | 7.50 | 0.09% | 9 | 0.11% |
| 59 | Costa Rican people | 7.00 | 0.08% | 7 | 0.08% |
| 60 | New Zealander people | 6.50 | 0.08% | 9 | 0.11% |
| 61 | Slovenian people | 6.50 | 0.08% | 8 | 0.10% |
| 62 | Serbian people | 6.00 | 0.07% | 7 | 0.08% |
| 63 | Singaporean people | 5.50 | 0.07% | 6 | 0.07% |
| 64 | South Korean people | 5.50 | 0.07% | 8 | 0.10% |
| 65 | Unaffiliated people | 5.00 | 0.06% | 5 | 0.06% |
| 66 | Puerto Rican people | 4.50 | 0.05% | 5 | 0.06% |
| 67 | Slovakian people | 4.17 | 0.05% | 7 | 0.08% |
| 68 | Estonian people | 4.00 | 0.05% | 7 | 0.08% |
| 69 | Flemish people | 4.00 | 0.05% | 6 | 0.07% |
| 70 | Guatemalan people | 4.00 | 0.05% | 4 | 0.05% |
| 71 | Hong Konger people | 4.00 | 0.05% | 4 | 0.05% |
| 72 | Lebanese people | 3.00 | 0.04% | 3 | 0.04% |
| 73 | Other nationality people | 3.00 | 0.04% | 3 | 0.04% |
| 74 | South African people | 3.00 | 0.04% | 4 | 0.05% |
| 75 | Prussian people | 2.83 | 0.03% | 5 | 0.06% |
| 76 | Korean people | 2.50 | 0.03% | 5 | 0.06% |
| 77 | Luxembourgish people | 2.50 | 0.03% | 3 | 0.04% |
| 78 | Georgian people | 2.33 | 0.03% | 3 | 0.04% |
| 79 | Dominican people | 2.25 | 0.03% | 3 | 0.04% |
| 80 | Belarusian people | 2.17 | 0.03% | 5 | 0.06% |
| 81 | Albanian people | 2.00 | 0.02% | 2 | 0.02% |
| 82 | Bohemian people | 2.00 | 0.02% | 2 | 0.02% |
| 83 | Malaysian people | 2.00 | 0.02% | 2 | 0.02% |
| 84 | Syrian people | 2.00 | 0.02% | 2 | 0.02% |
| 85 | Vietnamese people | 2.00 | 0.02% | 2 | 0.02% |
| 86 | Algerian people | 1.50 | 0.02% | 2 | 0.02% |
| 87 | Egyptian people | 1.50 | 0.02% | 2 | 0.02% |
| 88 | Haitian people | 1.50 | 0.02% | 2 | 0.02% |
| 89 | Galician people | 1.33 | 0.02% | 2 | 0.02% |
| 90 | Bosnian people | 1.00 | 0.01% | 1 | 0.01% |
| 91 | Corsican people | 1.00 | 0.01% | 2 | 0.02% |
| 92 | Curaçolean people | 1.00 | 0.01% | 1 | 0.01% |
| 93 | Honduran people | 1.00 | 0.01% | 1 | 0.01% |
| 94 | Indonesian people | 1.00 | 0.01% | 1 | 0.01% |
| 95 | Liechtensteinian people | 1.00 | 0.01% | 1 | 0.01% |
| 96 | Monégasque people | 1.00 | 0.01% | 1 | 0.01% |
| 97 | Palestinian people | 1.00 | 0.01% | 1 | 0.01% |
| 98 | Sorbian people | 1.00 | 0.01% | 2 | 0.02% |
| 99 | Macedonian people | 0.50 | 0.01% | 1 | 0.01% |
| 100 | Uzbekistani people | 0.50 | 0.01% | 1 | 0.01% |
| 101 | Moldovan people | 0.33 | 0.00% | 1 | 0.01% |
| 102 | Transnistrian people | 0.33 | 0.00% | 1 | 0.01% |

### D.2 GiantMIDI 候选表（2026 年复现）：IMSLP 国籍分类（逐字对 IMSLP key）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 3,388.08 | 15.72% | 3,751 | 17.40% |
| 2 | American people | 3,108.33 | 14.42% | 3,405 | 15.80% |
| 3 | French people | 2,966.25 | 13.76% | 3,128 | 14.51% |
| 4 | Italian people | 2,328.92 | 10.81% | 2,562 | 11.89% |
| 5 | English people | 1,452.75 | 6.74% | 1,604 | 7.44% |
| 6 | Brazilian people | 1,080.33 | 5.01% | 1,095 | 5.08% |
| 7 | Austrian people | 695.67 | 3.23% | 828 | 3.84% |
| 8 | British people | 605.25 | 2.81% | 700 | 3.25% |
| 9 | Spanish people | 567.42 | 2.63% | 635 | 2.95% |
| 10 | Polish people | 511.08 | 2.37% | 605 | 2.81% |
| 11 | Belgian people | 449.83 | 2.09% | 509 | 2.36% |
| 12 | Russian people | 441.33 | 2.05% | 578 | 2.68% |
| 13 | Czech people | 382.17 | 1.77% | 475 | 2.20% |
| 14 | Dutch people | 336.83 | 1.56% | 391 | 1.81% |
| 15 | Danish people | 293.17 | 1.36% | 316 | 1.47% |
| 16 | Swiss people | 183.42 | 0.85% | 210 | 0.97% |
| 17 | Hungarian people | 167.75 | 0.78% | 203 | 0.94% |
| 18 | Canadian people | 164.50 | 0.76% | 190 | 0.88% |
| 19 | Swedish people | 161.08 | 0.75% | 177 | 0.82% |
| 20 | Argentinian people | 138.67 | 0.64% | 151 | 0.70% |
| 21 | Neapolitan people | 127.17 | 0.59% | 254 | 1.18% |
| 22 | Portuguese people | 121.50 | 0.56% | 132 | 0.61% |
| 23 | Norwegian people | 116.08 | 0.54% | 124 | 0.58% |
| 24 | Australian people | 103.67 | 0.48% | 123 | 0.57% |
| 25 | Scottish people | 97.83 | 0.45% | 121 | 0.56% |
| 26 | Mexican people | 95.50 | 0.44% | 99 | 0.46% |
| 27 | Soviet people | 89.42 | 0.41% | 162 | 0.75% |
| 28 | Ukrainian people | 88.08 | 0.41% | 139 | 0.64% |
| 29 | Japanese people | 83.33 | 0.39% | 86 | 0.40% |
| 30 | Irish people | 80.08 | 0.37% | 112 | 0.52% |
| 31 | Catalan people | 78.50 | 0.36% | 118 | 0.55% |
| 32 | Ecuadorian people | 66.83 | 0.31% | 71 | 0.33% |
| 33 | Chinese people | 54.33 | 0.25% | 59 | 0.27% |
| 34 | Finnish people | 49.17 | 0.23% | 52 | 0.24% |
| 35 | Cuban people | 43.75 | 0.20% | 48 | 0.22% |
| 36 | Romanian people | 37.50 | 0.17% | 42 | 0.19% |
| 37 | Croatian people | 34.00 | 0.16% | 40 | 0.19% |
| 38 | Greek people | 33.33 | 0.15% | 37 | 0.17% |
| 39 | Chilean people | 32.00 | 0.15% | 36 | 0.17% |
| 40 | Azerbaijani people | 30.83 | 0.14% | 32 | 0.15% |
| 41 | Peruvian people | 29.83 | 0.14% | 33 | 0.15% |
| 42 | Turkish people | 29.83 | 0.14% | 33 | 0.15% |
| 43 | Filipino people | 27.50 | 0.13% | 28 | 0.13% |
| 44 | Welsh people | 26.83 | 0.12% | 37 | 0.17% |
| 45 | Uruguayan people | 26.00 | 0.12% | 30 | 0.14% |
| 46 | Armenian people | 25.67 | 0.12% | 34 | 0.16% |
| 47 | Venezuelan people | 25.50 | 0.12% | 26 | 0.12% |
| 48 | Iranian people | 22.50 | 0.10% | 23 | 0.11% |
| 49 | New Zealander people | 21.00 | 0.10% | 27 | 0.13% |
| 50 | Israeli people | 20.33 | 0.09% | 23 | 0.11% |
| 51 | Indian people | 18.83 | 0.09% | 22 | 0.10% |
| 52 | Colombian people | 18.50 | 0.09% | 20 | 0.09% |
| 53 | Flemish people | 17.75 | 0.08% | 31 | 0.14% |
| 54 | Lithuanian people | 17.50 | 0.08% | 26 | 0.12% |
| 55 | Luxembourgish people | 17.50 | 0.08% | 18 | 0.08% |
| 56 | Serbian people | 16.83 | 0.08% | 19 | 0.09% |
| 57 | Latvian people | 16.42 | 0.08% | 26 | 0.12% |
| 58 | Bolivian people | 15.50 | 0.07% | 16 | 0.07% |
| 59 | Basque people | 14.00 | 0.06% | 19 | 0.09% |
| 60 | Unaffiliated people | 13.00 | 0.06% | 13 | 0.06% |
| 61 | Costa Rican people | 12.50 | 0.06% | 13 | 0.06% |
| 62 | Slovakian people | 12.17 | 0.06% | 19 | 0.09% |
| 63 | Slovenian people | 12.17 | 0.06% | 16 | 0.07% |
| 64 | Bohemian people | 11.83 | 0.05% | 13 | 0.06% |
| 65 | Bulgarian people | 11.50 | 0.05% | 12 | 0.06% |
| 66 | Guatemalan people | 11.00 | 0.05% | 11 | 0.05% |
| 67 | Puerto Rican people | 11.00 | 0.05% | 12 | 0.06% |
| 68 | Taiwanese people | 10.83 | 0.05% | 13 | 0.06% |
| 69 | South Korean people | 9.83 | 0.05% | 15 | 0.07% |
| 70 | South African people | 9.50 | 0.04% | 11 | 0.05% |
| 71 | Belarusian people | 9.17 | 0.04% | 15 | 0.07% |
| 72 | Icelandic people | 8.50 | 0.04% | 9 | 0.04% |
| 73 | Estonian people | 8.17 | 0.04% | 14 | 0.06% |
| 74 | Nigerian people | 7.00 | 0.03% | 7 | 0.03% |
| 75 | Prussian people | 6.83 | 0.03% | 13 | 0.06% |
| 76 | Singaporean people | 6.50 | 0.03% | 7 | 0.03% |
| 77 | Albanian people | 6.00 | 0.03% | 6 | 0.03% |
| 78 | Other nationality people | 6.00 | 0.03% | 6 | 0.03% |
| 79 | Georgian people | 6.00 | 0.03% | 8 | 0.04% |
| 80 | Galician people | 5.33 | 0.02% | 7 | 0.03% |
| 81 | Hong Konger people | 5.00 | 0.02% | 5 | 0.02% |
| 82 | Korean people | 4.83 | 0.02% | 10 | 0.05% |
| 83 | Maltese people | 4.00 | 0.02% | 6 | 0.03% |
| 84 | Ghanaian people | 3.00 | 0.01% | 3 | 0.01% |
| 85 | Indonesian people | 3.00 | 0.01% | 3 | 0.01% |
| 86 | Malaysian people | 3.00 | 0.01% | 3 | 0.01% |
| 87 | Dominican people | 2.75 | 0.01% | 4 | 0.02% |
| 88 | Moldovan people | 2.67 | 0.01% | 4 | 0.02% |
| 89 | Lebanese people | 2.50 | 0.01% | 3 | 0.01% |
| 90 | Salvadoran people | 2.50 | 0.01% | 3 | 0.01% |
| 91 | Sorbian people | 2.50 | 0.01% | 5 | 0.02% |
| 92 | Bosnian people | 2.00 | 0.01% | 2 | 0.01% |
| 93 | Honduran people | 2.00 | 0.01% | 2 | 0.01% |
| 94 | Macedonian people | 2.00 | 0.01% | 3 | 0.01% |
| 95 | Monégasque people | 2.00 | 0.01% | 3 | 0.01% |
| 96 | Syrian people | 2.00 | 0.01% | 2 | 0.01% |
| 97 | Vietnamese people | 2.00 | 0.01% | 2 | 0.01% |
| 98 | Haitian people | 1.83 | 0.01% | 3 | 0.01% |
| 99 | Corsican people | 1.50 | 0.01% | 3 | 0.01% |
| 100 | Egyptian people | 1.50 | 0.01% | 2 | 0.01% |
| 101 | Hawaiian people | 1.50 | 0.01% | 2 | 0.01% |
| 102 | Walloon people | 1.50 | 0.01% | 2 | 0.01% |
| 103 | Congolese (Democratic Republic of the Congo) people | 1.00 | 0.00% | 1 | 0.00% |
| 104 | Curaçolean people | 1.00 | 0.00% | 1 | 0.00% |
| 105 | Liechtensteinian people | 1.00 | 0.00% | 1 | 0.00% |
| 106 | Palestinian people | 1.00 | 0.00% | 1 | 0.00% |
| 107 | Panamanian people | 1.00 | 0.00% | 1 | 0.00% |
| 108 | Paraguayan people | 1.00 | 0.00% | 1 | 0.00% |
| 109 | Transnistrian people | 0.67 | 0.00% | 2 | 0.01% |
| 110 | Algerian people | 0.50 | 0.00% | 1 | 0.00% |
| 111 | Cypriot people | 0.50 | 0.00% | 1 | 0.00% |
| 112 | Kazakhstani people | 0.50 | 0.00% | 1 | 0.00% |
| 113 | Sammarinese people | 0.50 | 0.00% | 1 | 0.00% |
| 114 | Thai people | 0.50 | 0.00% | 1 | 0.00% |
| 115 | Uzbekistani people | 0.50 | 0.00% | 1 | 0.00% |
| 116 | North Korean people | 0.33 | 0.00% | 1 | 0.00% |

### D.3 GiantMIDI 作者作曲家表：IMSLP 国籍分类（逐字对 IMSLP key 2,464 人有分类、经 MB 作曲家的 IMSLP 链接 25 人有分类）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 | (b) 其中逐字对 IMSLP key | (b) 其中经 MB 作曲家的 IMSLP 链接 |
|---|---|---|---|---|---|---|---|
| 1 | German people | 427.50 | 17.18% | 492 | 19.77% | 425.50 | 2.00 |
| 2 | French people | 403.42 | 16.21% | 435 | 17.48% | 400.42 | 3.00 |
| 3 | American people | 335.42 | 13.48% | 400 | 16.07% | 329.42 | 6.00 |
| 4 | Italian people | 171.33 | 6.88% | 185 | 7.43% | 171.33 | 0.00 |
| 5 | English people | 163.00 | 6.55% | 183 | 7.35% | 162.00 | 1.00 |
| 6 | Russian people | 123.00 | 4.94% | 171 | 6.87% | 123.00 | 0.00 |
| 7 | Austrian people | 90.75 | 3.65% | 116 | 4.66% | 90.25 | 0.50 |
| 8 | Polish people | 84.08 | 3.38% | 104 | 4.18% | 84.08 | 0.00 |
| 9 | Belgian people | 53.00 | 2.13% | 61 | 2.45% | 50.50 | 2.50 |
| 10 | Spanish people | 48.58 | 1.95% | 60 | 2.41% | 46.08 | 2.50 |
| 11 | Czech people | 43.92 | 1.76% | 60 | 2.41% | 43.92 | 0.00 |
| 12 | Dutch people | 35.00 | 1.41% | 41 | 1.65% | 34.50 | 0.50 |
| 13 | Norwegian people | 34.33 | 1.38% | 35 | 1.41% | 34.33 | 0.00 |
| 14 | Hungarian people | 33.92 | 1.36% | 41 | 1.65% | 33.92 | 0.00 |
| 15 | Brazilian people | 32.50 | 1.31% | 33 | 1.33% | 32.50 | 0.00 |
| 16 | Swedish people | 29.50 | 1.19% | 31 | 1.25% | 29.50 | 0.00 |
| 17 | Danish people | 28.00 | 1.12% | 33 | 1.33% | 28.00 | 0.00 |
| 18 | British people | 26.17 | 1.05% | 34 | 1.37% | 26.17 | 0.00 |
| 19 | Soviet people | 24.83 | 1.00% | 52 | 2.09% | 24.83 | 0.00 |
| 20 | Australian people | 23.33 | 0.94% | 28 | 1.12% | 23.33 | 0.00 |
| 21 | Ukrainian people | 22.33 | 0.90% | 40 | 1.61% | 22.33 | 0.00 |
| 22 | Swiss people | 20.33 | 0.82% | 25 | 1.00% | 19.33 | 1.00 |
| 23 | Canadian people | 17.50 | 0.70% | 20 | 0.80% | 17.50 | 0.00 |
| 24 | Argentinian people | 16.83 | 0.68% | 19 | 0.76% | 16.83 | 0.00 |
| 25 | Finnish people | 16.00 | 0.64% | 16 | 0.64% | 16.00 | 0.00 |
| 26 | Irish people | 15.00 | 0.60% | 21 | 0.84% | 15.00 | 0.00 |
| 27 | Mexican people | 14.50 | 0.58% | 15 | 0.60% | 13.50 | 1.00 |
| 28 | Japanese people | 13.50 | 0.54% | 14 | 0.56% | 13.50 | 0.00 |
| 29 | Chinese people | 12.50 | 0.50% | 14 | 0.56% | 12.50 | 0.00 |
| 30 | Catalan people | 8.83 | 0.35% | 16 | 0.64% | 8.83 | 0.00 |
| 31 | Armenian people | 8.83 | 0.35% | 11 | 0.44% | 8.83 | 0.00 |
| 32 | Cuban people | 7.75 | 0.31% | 9 | 0.36% | 6.75 | 1.00 |
| 33 | Croatian people | 7.00 | 0.28% | 8 | 0.32% | 7.00 | 0.00 |
| 34 | Scottish people | 6.83 | 0.27% | 9 | 0.36% | 6.83 | 0.00 |
| 35 | Romanian people | 6.50 | 0.26% | 7 | 0.28% | 6.50 | 0.00 |
| 36 | Portuguese people | 5.50 | 0.22% | 6 | 0.24% | 4.50 | 1.00 |
| 37 | Iranian people | 5.00 | 0.20% | 5 | 0.20% | 5.00 | 0.00 |
| 38 | Basque people | 4.50 | 0.18% | 6 | 0.24% | 4.50 | 0.00 |
| 39 | Chilean people | 4.50 | 0.18% | 6 | 0.24% | 4.00 | 0.50 |
| 40 | Neapolitan people | 4.33 | 0.17% | 9 | 0.36% | 4.33 | 0.00 |
| 41 | Latvian people | 3.67 | 0.15% | 6 | 0.24% | 3.67 | 0.00 |
| 42 | Venezuelan people | 3.50 | 0.14% | 4 | 0.16% | 3.50 | 0.00 |
| 43 | Welsh people | 3.50 | 0.14% | 4 | 0.16% | 3.50 | 0.00 |
| 44 | Greek people | 3.33 | 0.13% | 4 | 0.16% | 3.33 | 0.00 |
| 45 | Azerbaijani people | 3.00 | 0.12% | 3 | 0.12% | 3.00 | 0.00 |
| 46 | Bulgarian people | 3.00 | 0.12% | 3 | 0.12% | 3.00 | 0.00 |
| 47 | Colombian people | 3.00 | 0.12% | 3 | 0.12% | 3.00 | 0.00 |
| 48 | Flemish people | 3.00 | 0.12% | 6 | 0.24% | 2.50 | 0.50 |
| 49 | Uruguayan people | 3.00 | 0.12% | 4 | 0.16% | 3.00 | 0.00 |
| 50 | Lithuanian people | 2.58 | 0.10% | 5 | 0.20% | 2.58 | 0.00 |
| 51 | Icelandic people | 2.00 | 0.08% | 2 | 0.08% | 2.00 | 0.00 |
| 52 | Puerto Rican people | 2.00 | 0.08% | 2 | 0.08% | 1.00 | 1.00 |
| 53 | Slovenian people | 2.00 | 0.08% | 2 | 0.08% | 2.00 | 0.00 |
| 54 | Ecuadorian people | 1.50 | 0.06% | 2 | 0.08% | 1.50 | 0.00 |
| 55 | Serbian people | 1.50 | 0.06% | 2 | 0.08% | 1.50 | 0.00 |
| 56 | Belarusian people | 1.00 | 0.04% | 2 | 0.08% | 1.00 | 0.00 |
| 57 | Bosnian people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 58 | Costa Rican people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 59 | Filipino people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 60 | Georgian people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 61 | Indian people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 62 | Israeli people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 63 | Liechtensteinian people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 64 | New Zealander people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 65 | Nigerian people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 66 | Paraguayan people | 1.00 | 0.04% | 1 | 0.04% | 0.00 | 1.00 |
| 67 | Turkish people | 1.00 | 0.04% | 2 | 0.08% | 1.00 | 0.00 |
| 68 | Unaffiliated people | 1.00 | 0.04% | 1 | 0.04% | 1.00 | 0.00 |
| 69 | Estonian people | 0.83 | 0.03% | 2 | 0.08% | 0.83 | 0.00 |
| 70 | Prussian people | 0.83 | 0.03% | 2 | 0.08% | 0.83 | 0.00 |
| 71 | Slovakian people | 0.83 | 0.03% | 2 | 0.08% | 0.83 | 0.00 |
| 72 | Peruvian people | 0.50 | 0.02% | 1 | 0.04% | 0.50 | 0.00 |
| 73 | South African people | 0.50 | 0.02% | 1 | 0.04% | 0.50 | 0.00 |
| 74 | Taiwanese people | 0.50 | 0.02% | 1 | 0.04% | 0.50 | 0.00 |
| 75 | Uzbekistani people | 0.50 | 0.02% | 1 | 0.04% | 0.50 | 0.00 |
| 76 | Bohemian people | 0.33 | 0.01% | 1 | 0.04% | 0.33 | 0.00 |
| 77 | Moldovan people | 0.33 | 0.01% | 1 | 0.04% | 0.33 | 0.00 |
| 78 | Transnistrian people | 0.33 | 0.01% | 1 | 0.04% | 0.33 | 0.00 |
| 79 | Dominican people | 0.25 | 0.01% | 1 | 0.04% | 0.25 | 0.00 |

### D.4 MAESTRO：IMSLP 国籍分类（经 MB 作曲家的 IMSLP 链接）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占有分类者 | (a) 人次 | (a) 占有分类者 |
|---|---|---|---|---|---|
| 1 | German people | 8.75 | 19.89% | 10 | 22.73% |
| 2 | Russian people | 8.00 | 18.18% | 9 | 20.45% |
| 3 | French people | 6.75 | 15.34% | 9 | 20.45% |
| 4 | Austrian people | 5.75 | 13.07% | 7 | 15.91% |
| 5 | English people | 3.00 | 6.82% | 4 | 9.09% |
| 6 | Italian people | 3.00 | 6.82% | 4 | 9.09% |
| 7 | American people | 2.00 | 4.55% | 4 | 9.09% |
| 8 | Catalan people | 1.00 | 2.27% | 2 | 4.55% |
| 9 | Czech people | 1.00 | 2.27% | 1 | 2.27% |
| 10 | Norwegian people | 1.00 | 2.27% | 1 | 2.27% |
| 11 | Spanish people | 1.00 | 2.27% | 2 | 4.55% |
| 12 | Australian people | 0.50 | 1.14% | 1 | 2.27% |
| 13 | Belgian people | 0.50 | 1.14% | 1 | 2.27% |
| 14 | Neapolitan people | 0.50 | 1.14% | 1 | 2.27% |
| 15 | Polish people | 0.50 | 1.14% | 1 | 2.27% |
| 16 | Romanian people | 0.50 | 1.14% | 1 | 2.27% |
| 17 | Hungarian people | 0.25 | 0.57% | 1 | 2.27% |

## E. 按 IMSLP 时期分类拆开（IMSLP 钢琴曲表、GiantMIDI 候选表，都是逐字对 IMSLP key）

1945 年以前的时期分类指 People from the Ancient era, People from the Medieval era, People from the Renaissance era, People from the Baroque era, People from the Classical era, People from the Romantic era, People from the Early 20th century era；"只有 Modern"指唯一的时期分类是 People from the Modern era。"只有 IMSLP 国籍分类"指 MB 国籍和 Wikidata 公民身份都没有、IMSLP 国籍分类有。

### E.1 每个名单按 IMSLP 时期分类 数人数（一人可以有多个时期）

| IMSLP 时期分类 | IMSLP 钢琴曲表（分母 10,485） | GiantMIDI 候选表（2026 年复现）（分母 27,386） |
|---|---|---|
| People from the Ancient era | 0（0.00%） | 0（0.00%） |
| People from the Medieval era | 0（0.00%） | 32（0.12%） |
| People from the Renaissance era | 5（0.05%） | 1,116（4.08%） |
| People from the Baroque era | 23（0.22%） | 1,852（6.76%） |
| People from the Classical era | 585（5.58%） | 2,167（7.91%） |
| People from the Romantic era | 5,650（53.89%） | 12,294（44.89%） |
| People from the Early 20th century era | 2,843（27.11%） | 6,777（24.75%） |
| People from the Modern era | 1,325（12.64%） | 2,897（10.58%） |
| 没有 IMSLP 时期分类 | 104（0.99%） | 326（1.19%） |
| 有多个 IMSLP 时期分类 | 50 | 75 |

### E.2 "只有 IMSLP 国籍分类"这一组按 IMSLP 时期分类 分三类

| 类 | IMSLP 钢琴曲表 | GiantMIDI 候选表（2026 年复现） |
|---|---|---|
| 这一组的人数 | 4,514 | 11,616 |
| 有 1945 年以前的 IMSLP 时期分类 | 3,636（80.55%） | 9,694（83.45%） |
| 只有 Modern | 871（19.30%） | 1,904（16.39%） |
| 没有 IMSLP 时期分类 | 7（0.16%） | 18（0.15%） |

### E.3 IMSLP 钢琴曲表："只有 IMSLP 国籍分类"且有 1945 年以前的 IMSLP 时期分类（3,636 人），IMSLP 国籍分类前 25（按 (b)）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占这组 | (a) 人次 |
|---|---|---|---|---|
| 1 | Brazilian people | 777.50 | 21.38% | 785 |
| 2 | American people | 573.67 | 15.78% | 635 |
| 3 | French people | 541.25 | 14.89% | 561 |
| 4 | German people | 452.92 | 12.46% | 511 |
| 5 | Polish people | 156.83 | 4.31% | 171 |
| 6 | English people | 154.17 | 4.24% | 180 |
| 7 | Italian people | 109.50 | 3.01% | 126 |
| 8 | British people | 101.67 | 2.80% | 119 |
| 9 | Austrian people | 85.83 | 2.36% | 103 |
| 10 | Russian people | 74.25 | 2.04% | 92 |
| 11 | Czech people | 71.17 | 1.96% | 80 |
| 12 | Spanish people | 58.00 | 1.60% | 64 |
| 13 | Ecuadorian people | 46.83 | 1.29% | 48 |
| 14 | Dutch people | 32.50 | 0.89% | 36 |
| 15 | Argentinian people | 31.50 | 0.87% | 32 |
| 16 | Australian people | 26.83 | 0.74% | 31 |
| 17 | Scottish people | 26.33 | 0.72% | 31 |
| 18 | Belgian people | 23.33 | 0.64% | 26 |
| 19 | Swiss people | 18.33 | 0.50% | 21 |
| 20 | Ukrainian people | 17.17 | 0.47% | 25 |
| 21 | Canadian people | 16.50 | 0.45% | 18 |
| 22 | Danish people | 16.50 | 0.45% | 17 |
| 23 | Portuguese people | 16.50 | 0.45% | 19 |
| 24 | Hungarian people | 15.67 | 0.43% | 20 |
| 25 | Soviet people | 15.67 | 0.43% | 25 |

### E.3 GiantMIDI 候选表（2026 年复现）："只有 IMSLP 国籍分类"且有 1945 年以前的 IMSLP 时期分类（9,694 人），IMSLP 国籍分类前 25（按 (b)）

| 名次 | IMSLP 国籍分类 | (b) 人数 | (b) 占这组 | (a) 人次 |
|---|---|---|---|---|
| 1 | German people | 1,592.00 | 16.42% | 1,725 |
| 2 | American people | 1,509.83 | 15.57% | 1,623 |
| 3 | French people | 1,253.92 | 12.93% | 1,303 |
| 4 | Italian people | 1,064.00 | 10.98% | 1,192 |
| 5 | Brazilian people | 896.00 | 9.24% | 906 |
| 6 | English people | 562.33 | 5.80% | 624 |
| 7 | British people | 395.83 | 4.08% | 437 |
| 8 | Austrian people | 283.67 | 2.93% | 323 |
| 9 | Polish people | 277.83 | 2.87% | 313 |
| 10 | Spanish people | 214.50 | 2.21% | 237 |
| 11 | Czech people | 176.00 | 1.82% | 204 |
| 12 | Russian people | 153.00 | 1.58% | 187 |
| 13 | Belgian people | 137.67 | 1.42% | 150 |
| 14 | Danish people | 101.75 | 1.05% | 106 |
| 15 | Dutch people | 96.33 | 0.99% | 112 |
| 16 | Neapolitan people | 90.00 | 0.93% | 179 |
| 17 | Swiss people | 64.33 | 0.66% | 71 |
| 18 | Ecuadorian people | 60.33 | 0.62% | 63 |
| 19 | Portuguese people | 57.00 | 0.59% | 61 |
| 20 | Scottish people | 53.83 | 0.56% | 64 |
| 21 | Argentinian people | 51.00 | 0.53% | 55 |
| 22 | Hungarian people | 45.67 | 0.47% | 57 |
| 23 | Australian people | 43.67 | 0.45% | 51 |
| 24 | Canadian people | 43.33 | 0.45% | 53 |
| 25 | Irish people | 32.50 | 0.34% | 44 |

### E.4 全部带 Brazilian people（IMSLP 国籍分类）的作曲家，按 IMSLP 时期分类 数人数

| IMSLP 时期分类 | IMSLP 钢琴曲表（882 人） | GiantMIDI 候选表（2026 年复现）（1,095 人） |
|---|---|---|
| People from the Ancient era | 0（0.00%） | 0（0.00%） |
| People from the Medieval era | 0（0.00%） | 0（0.00%） |
| People from the Renaissance era | 0（0.00%） | 0（0.00%） |
| People from the Baroque era | 0（0.00%） | 0（0.00%） |
| People from the Classical era | 2（0.23%） | 31（2.83%） |
| People from the Romantic era | 331（37.53%） | 404（36.89%） |
| People from the Early 20th century era | 504（57.14%） | 556（50.78%） |
| People from the Modern era | 45（5.10%） | 104（9.50%） |
| 没有 IMSLP 时期分类 | 0（0.00%） | 0（0.00%） |

## F. 准确度抽样

证据表在 out/bias_chapter/nationality_accuracy_sample.md。样本 1：IMSLP 钢琴曲表里三个国籍来源都有的 2,234 人中抽 30 人；样本 2："只有 IMSLP 国籍分类"的 4,514 人中抽 30 人；random.Random(20261124)，各自的池按 key 排序，先抽样本 1，同一个生成器接着抽样本 2（不和样本 1 重复）。
作曲家页原文取到 60/60 个；摘出的项：生年 53、卒年 50、Nationality 60、Time Period 60、Extra Information（原文没有 Miscellaneous 字段，用它代替）22、Biography Link 43、Flourished 7。
Wikidata 英文名和描述：取到 30 行。

## 局限

- 三个国籍来源的标准不同（MB area、Wikidata 公民身份、IMSLP 编者加的分类），这里分开列，没有判断对错，也没有合并。
- IMSLP 分类只取了直接成员；key 只按整理后的名字逐字比较，GiantMIDI 作者作曲家表的拆名可能拆错（拆法不确定的数见 C 节），逐字对上的也可能是同名的另一个人（没有核对）。
- 时期分类和作曲家页用的 User-Agent 是从国籍试探导入的同一个（字面写着 nationality categories），没有另写。
- IMSLP、Wikidata 是取数那天的状态，以后再取可能不同。
