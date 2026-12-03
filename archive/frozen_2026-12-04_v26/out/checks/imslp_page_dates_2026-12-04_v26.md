# IMSLP 作曲家页的创建时间（用途 A，试探）

**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。** 目的：核实"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的"这个推测。

- 脚本：bias_imslp_page_dates.py（SHA-256 前 8 位 f45e4bc8），运行时间 2026-12-04 02:16:52（本机时间）。

## 0. 数据来源说明

- GiantMIDI 候选表（2026 年复现）：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表；作曲家 key 是"姓, 名"，去掉非人名后 27,386 个（composer_map_giantmidi_r3.csv）。
- GiantMIDI 作者候选表（2022）：GiantMIDI 作者仓库的 resources/full_music_pieces.csv（上游提交 3d22a5d3，2022-01-21）；作曲家 key 用项目里的 out/stage1_composer/composer_map_giantmidi_authors2022.csv，去掉非人名后 18,032 个。两张表之间逐字对 key。
- IMSLP 国籍分类：存盘的 out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），IMSLP API 2026-11-21T09:25:54+00:00 到 2026-11-21T09:34:58+00:00（UTC）取的；逐字对 IMSLP key。
- IMSLP 时期分类：存盘的 out/bias_chapter/imslp_period_probe/responses.json（73c5f137），IMSLP API 2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00（UTC）取的；逐字对 IMSLP key。
- IMSLP 作曲家页的创建时间：这次联网取的 "Category:<key>" 页最早一个版本的时间（prop=revisions、rvdir=newer、rvlimit=1、rvprop=timestamp，每次一页，只取时间），存在 out/bias_chapter/imslp_page_dates/。
- 阈值日 2021-11-02：GiantMIDI 作者作曲家表最早出现在作者仓库的日期（上游提交 f00c0723）；作者候选表的抓取不会晚于这一天。比较时按 2021-11-02T00:00:00Z（UTC）分：早于它算"以前"，等于或晚于它算"以后"。

## A、E. 指纹

| 文件 | 预期 | 运行开始 | 运行结束 |
|---|---|---|---|
| validation/stage1_r3_review.csv | 076255a0 | 0873bc2d | 0873bc2d |
| out/stage1_composer/composer_map_imslp_r3.csv | 9156533d | 9156533d | 9156533d |
| out/stage1_composer/composer_map_giantmidi_r3.csv | f7c38c42 | f7c38c42 | f7c38c42 |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 2506ccd9 | 2506ccd9 | 2506ccd9 |
| out/stage3_composer_r3/composer_master.csv | acaf0568 | 1c9c6b27 | 1c9c6b27 |
| out/stage3_composer_r3/composer_master_report.md | 9595cdd6 | 5207274a | 5207274a |
| out/stage3_composer_r3/composer_not_in_master.csv | 428ffa5f | e5e05e5f | e5e05e5f |
| out/bias_chapter/nationality_comparison_r3.md | ae9da0e7 | 18d59edb | 18d59edb |
| out/bias_chapter/era_comparison.md | 81199dc0 | 6cb0cce1 | 6cb0cce1 |
| validation/manual_checked_vs_mb_review_r3.csv | 72a9d82d | 15d13127 | 15d13127 |
| stage1_r3_review.py | 36a2b040 | 8ee53f4b | 8ee53f4b |
| stage3_composer_master_r3.py | 54a06c2d | 520108a3 | 520108a3 |
| bias_nationality_comparison_r3.py | 2cb75fbd | 75c73588 | 75c73588 |
| bias_era_comparison.py | 2e20a47d | bfe989fe | bfe989fe |

| 上一轮和存盘文件 | 预期 | 运行时 |
|---|---|---|
| bias_imslp_nationality_2022.py | 509c78d9 | 509c78d9 |
| out/bias_chapter/imslp_nationality_2022.md | deb35b66 | deb35b66 |
| out/bias_chapter/imslp_nationality_probe/responses.json | a3f498a6 | a3f498a6 |
| out/bias_chapter/imslp_period_probe/responses.json | 73c5f137 | 73c5f137 |

| 这个脚本读的文件（EXPECTED_INPUTS） | 预期 | 运行时 |
|---|---|---|
| validation/stage1_r3_review.csv | 0873bc2d | 0873bc2d |
| stage1_r3_review.py | 8ee53f4b | 8ee53f4b |
| out/stage1_composer/composer_map_giantmidi_r3.csv | f7c38c42 | f7c38c42 |
| bias_nationality_comparison_r3.py | 75c73588 | 75c73588 |
| out/stage1_composer/composer_map_giantmidi_r2.csv | d3ab8d0c | d3ab8d0c |
| out/stage1_composer/composer_map_giantmidi_authors2022.csv | 44105a4f | 44105a4f |
| out/bias_chapter/imslp_page_dates/responses.json | 39064d04 | 39064d04 |
| out/bias_chapter/imslp_page_dates/meta.json | 4c9f9c4c | 4c9f9c4c |
| out/bias_chapter/imslp_nationality_probe/meta.json | 58a84449 | 58a84449 |
| out/bias_chapter/imslp_period_probe/meta.json | 0ae1001b | 0ae1001b |
| bias_imslp_nationality_full.py | d7a106e1 | d7a106e1 |
| bias_imslp_nationality_probe.py | bc4f8c6d | bc4f8c6d |
| bias_data_provenance.py | a1d1aa9c | a1d1aa9c |
| bias_unmatched_check.py | 98b2a895 | 98b2a895 |
| bias_wikidata_probe.py | ac8d2847 | ac8d2847 |

## B. GiantMIDI 候选表（2026 年复现）里不在GiantMIDI 作者候选表（2022）里的作曲家（逐字对 key，不联网）

| 范围 | GiantMIDI 候选表（2026 年复现）的作曲家 | 其中不在GiantMIDI 作者候选表（2022）里 | 比例 |
|---|---|---|---|
| 全部（去掉非人名） | 27,386 | 10,893 | 39.78% |
| 有至少一个 IMSLP 国籍分类 | 21,554 | 7,826 | 36.31% |
| 没有 IMSLP 国籍分类 | 5,832 | 3,067 | 52.59% |

GiantMIDI 候选表（2026 年复现）里人数最多的 15 个 IMSLP 国籍分类（逐字对 IMSLP key；一人有几个分类就各算一次）：

| 名次 | IMSLP 国籍分类 | GiantMIDI 候选表（2026 年复现）里的人数 | 其中不在GiantMIDI 作者候选表（2022）里 | 比例 |
|---|---|---|---|---|
| 1 | German people | 3,751 | 972 | 25.91% |
| 2 | American people | 3,405 | 1,715 | 50.37% |
| 3 | French people | 3,128 | 865 | 27.65% |
| 4 | Italian people | 2,562 | 506 | 19.75% |
| 5 | English people | 1,604 | 363 | 22.63% |
| 6 | Brazilian people | 1,095 | 907 | 82.83% |
| 7 | Austrian people | 828 | 228 | 27.54% |
| 8 | British people | 700 | 358 | 51.14% |
| 9 | Spanish people | 635 | 216 | 34.02% |
| 10 | Polish people | 605 | 219 | 36.20% |
| 11 | Russian people | 578 | 176 | 30.45% |
| 12 | Belgian people | 509 | 104 | 20.43% |
| 13 | Czech people | 475 | 143 | 30.11% |
| 14 | Dutch people | 391 | 113 | 28.90% |
| 15 | Danish people | 316 | 118 | 37.34% |

## C. 联网

- 取法和前两轮相同（导入 bias_imslp_nationality_probe.py 的 Fetcher：GET https://imslp.org/api.php，间隔 1.5 秒，User-Agent `PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe of IMSLP nationality categories)`，不是 JSON 立刻停，连续两次出错停）。
- 这次运行读的是存盘结果，没有联网。联网那次：
- 请求 80 次，失败 0 次，时间 2026-11-22T05:50:03+00:00 到 2026-11-22T05:53:06+00:00（UTC）。
- 抽样：random.Random(20261125)，新增组（907 人，按 key 排序）先抽 40 人，同一个生成器接着从对照组（188 人，按 key 排序）抽 40 人。
- 页面状态：取到 80、不存在 0、没有版本 0。

## D. 创建时间

新增组：带 Brazilian people、不在作者候选表（2022）里；对照组：带 Brazilian people、也在作者候选表（2022）里（都是逐字对 key）。

### D.1 按创建年份数人数（IMSLP "Category:<key>" 页最早一个版本的年份，UTC）

| 年份 | 新增组（抽 40） | 对照组（抽 40） |
|---|---|---|
| 2009 | 0 | 2 |
| 2010 | 0 | 4 |
| 2011 | 0 | 1 |
| 2012 | 0 | 2 |
| 2013 | 0 | 9 |
| 2014 | 0 | 1 |
| 2015 | 0 | 6 |
| 2016 | 0 | 4 |
| 2017 | 0 | 2 |
| 2018 | 0 | 2 |
| 2019 | 0 | 2 |
| 2020 | 29 | 5 |
| 2021 | 7 | 0 |
| 2022 | 3 | 0 |
| 2023 | 1 | 0 |
| 不存在或没有版本 | 0 | 0 |

### D.2 阈值日（2021-11-02）前后

|  | 新增组（抽 40） | 对照组（抽 40） |
|---|---|---|
| 阈值日以前创建 | 36 | 40 |
| 阈值日以后创建 | 4 | 0 |
| 不存在或没有版本 | 0 | 0 |

### D.3 两组创建时间的范围（只列事实，不推断作者抓取的日期）

|  | 最早 | 中位（第 20 / 21 个） | 最晚 |
|---|---|---|---|
| 新增组 | 2020-04-11T18:28:39Z | 2020-10-06T14:09:16Z / 2020-10-08T18:16:11Z | 2023-02-24T03:18:37Z |
| 对照组 | 2009-03-28T21:31:44Z | 2015-01-10T21:56:10Z / 2015-07-19T12:32:49Z | 2020-01-26T13:15:17Z |

### D.4 80 人清单

| 组别 | key（逐字对 IMSLP key） | IMSLP 作曲家页创建时间（UTC） | 和阈值日比 | IMSLP 时期分类（逐字对 IMSLP key） |
|---|---|---|---|---|
| 新增组 | Albuquerque, Adelino A. P. d' | 2021-03-21T19:32:02Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Amaral, Aníbal do | 2020-06-26T00:07:17Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Andrade, Firmo Alves d' | 2021-02-21T20:47:38Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Aquino, Thomaz de | 2020-10-06T14:09:16Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Arnaud, Gennaro | 2020-07-14T14:44:32Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Barboza, Arthur B. | 2020-08-23T22:53:25Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Braga, Eduardo da Costa Lima | 2020-08-26T22:14:58Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Carmo, Zaira | 2020-09-04T19:24:58Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Carvalho, Alfredo Gentil de | 2020-10-11T18:52:24Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Costa, Alberto | 2022-01-15T14:44:28Z | 阈值日以后 | People from the Early 20th century era |
| 新增组 | Costa, Ary Kerner da | 2020-07-31T15:01:04Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Dias, José | 2020-12-12T14:23:19Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Dutra, Benedito | 2023-02-24T03:18:37Z | 阈值日以后 | People from the Modern era |
| 新增组 | Fachinetti, Joseph | 2020-05-07T13:39:35Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Faria, Lico | 2020-10-23T18:36:01Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Gravato, Alfredo Rodrigues | 2020-07-31T14:54:49Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Lira, Abdon | 2020-09-17T17:09:59Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Maia, Albano | 2020-12-04T21:02:41Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Mello, Job dos Santos | 2020-09-07T22:42:36Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Moura, Arnaldo | 2020-11-08T20:55:22Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Naio, Raul | 2020-10-11T19:18:23Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Orige, Francisco | 2020-10-03T18:52:55Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Paes, Alcibiades Corrêa | 2020-08-13T19:30:36Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Parga, José | 2020-08-01T16:29:17Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Patrocinio, Rosberg do | 2020-06-02T22:28:57Z | 阈值日以前 | People from the Modern era |
| 新增组 | Pereira, Benedicto | 2020-08-02T21:31:42Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Pereira, Maria de Lourdes | 2020-04-11T18:28:39Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Pimentel, Anna Cavalcanti | 2021-03-22T12:15:53Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Pinto, Porfirio José d'Oliveira | 2021-04-07T14:42:53Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Ronchini, Ernesto | 2022-09-06T01:04:17Z | 阈值日以后 | People from the Early 20th century era |
| 新增组 | Santos, Antonio Gonçalves dos | 2021-01-20T22:25:32Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Santos, Miguel | 2020-08-21T22:27:26Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Seixas, Francisco de Paula Neves e | 2021-03-25T12:38:09Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Silva, Belarmino Manoel da | 2021-01-02T16:28:04Z | 阈值日以前 | People from the Romantic era |
| 新增组 | Valladão, I. Ramos | 2020-08-21T22:03:55Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Valle, Adalgisa Alves do | 2020-10-08T18:16:11Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Vasconcellos, Paulino J. de | 2020-08-23T22:33:50Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Velloso, Rodrigo Cicchelli | 2022-07-31T19:52:47Z | 阈值日以后 | People from the Modern era |
| 新增组 | Vieira, Gastão | 2020-10-15T18:13:12Z | 阈值日以前 | People from the Early 20th century era |
| 新增组 | Vilela, Francisco de Paula | 2020-12-17T18:38:53Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Albertazzi, Henrique | 2019-12-24T13:41:25Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Arantes, Rafael Sales | 2013-06-18T02:30:13Z | 阈值日以前 | People from the Modern era |
| 对照组 | Bahia, Xisto | 2015-01-10T21:56:10Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Bota, João Victor | 2018-07-24T23:53:00Z | 阈值日以前 | People from the Modern era |
| 对照组 | Braga, Antônio Francisco | 2017-08-09T13:09:49Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Carmelo, Frei Jesuíno do Monte | 2013-09-03T18:17:50Z | 阈值日以前 | People from the Classical era |
| 对照组 | Corrêa, Ambrosina S. B. de | 2020-01-26T13:15:17Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Costa, Fabio | 2010-07-20T21:40:19Z | 阈值日以前 | People from the Modern era |
| 对照组 | Cunha, João Elias da | 2018-04-26T12:46:52Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Diniz, Thiago | 2013-08-14T02:48:01Z | 阈值日以前 | People from the Modern era |
| 对照组 | Falcão, Antônio de Pádua | 2014-01-10T12:58:33Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Fernández, Oscar Lorenzo | 2010-05-09T04:36:19Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Gianelli, Gustavo Biciato | 2009-08-07T01:03:44Z | 阈值日以前 | People from the Modern era |
| 对照组 | Horta Júnior, Emílio Soares de Gouveia | 2013-07-13T09:36:21Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Lopes, Luiz Batista | 2016-11-08T18:15:25Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Macedo, Norberto | 2012-06-30T17:15:29Z | 阈值日以前 | People from the Modern era |
| 对照组 | Meireles, José Rodrigues Domingues de | 2013-07-20T19:47:15Z | 阈值日以前 | People from the Classical era |
| 对照组 | Menezes, Osvaldo Cardoso de | 2020-01-05T20:16:26Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Miguez, Leopoldo | 2009-03-28T21:31:44Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Muratt, Cauê | 2016-05-19T19:37:46Z | 阈值日以前 | People from the Modern era |
| 对照组 | Nagel, Monsenhor Antônio Fortunato | 2013-09-19T13:49:33Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Napoleão, Arthur | 2015-07-19T12:32:49Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Nisticó, Francisco | 2015-08-07T13:35:28Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Ovalle, Jayme | 2016-07-06T06:50:16Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Pinto, Octávio | 2015-11-20T22:49:27Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Santos, Jonathan | 2017-08-15T13:49:55Z | 阈值日以前 | People from the Modern era |
| 对照组 | Serino, Antonio Lopes | 2016-12-25T17:40:23Z | 阈值日以前 | People from the Classical era |
| 对照组 | Serradourada, José Iriá Xavier | 2015-09-28T18:56:34Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Silva, João de Araújo | 2013-07-07T15:46:09Z | 阈值日以前 | People from the Classical era |
| 对照组 | Silva, Patápio | 2020-01-19T13:16:41Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Soares, Roniere Leite | 2019-07-03T20:29:36Z | 阈值日以前 | People from the Modern era |
| 对照组 | Soldá, Fábio | 2010-04-09T14:04:07Z | 阈值日以前 | People from the Modern era |
| 对照组 | Sousa, Jerônimo de | 2013-07-13T10:14:54Z | 阈值日以前 | People from the Classical era |
| 对照组 | Souza, Bernardino Belém de | 2020-01-24T00:15:18Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Souza, Jerônimo de | 2012-06-07T20:09:48Z | 阈值日以前 | People from the Classical era |
| 对照组 | Tavares, Luciano | 2011-09-02T22:44:50Z | 阈值日以前 | People from the Modern era |
| 对照组 | Torres, José Ferreira | 2020-01-22T16:39:51Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Valle, Francisco Magalhães do | 2013-06-10T09:56:53Z | 阈值日以前 | People from the Romantic era |
| 对照组 | Veloso, Pedro de Alcântara | 2015-09-15T21:23:22Z | 阈值日以前 | People from the Early 20th century era |
| 对照组 | Votta, Alfredo | 2010-10-24T23:38:39Z | 阈值日以前 | People from the Modern era |

## 局限

- "创建时间"是现在这个页面名最早一个版本的时间。页面改过名的，历史一般跟着移动，最早版本仍是最初创建；页面删过再重建的，看到的是重建时间。没有逐个核对。
- 页面创建早于阈值日，不等于作者抓取时这个作曲家已经在 Category:For_piano 里、或已经有钢琴作品；创建晚于阈值日的，作者那次一定抓不到这一页。
- 抽样各 40 人，只是试探；key 只按名字逐字比较，没有核对是不是同一个人。
