# IMSLP 国籍分类试探（用途 A）

**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数、只抽查；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。**

- 脚本：bias_imslp_nationality_probe.py（SHA-256 前 8 位 bc4f8c6d），运行时间 2026-11-21 22:25:54（本机时间）。
- usable 和 MB 国籍：和 Wikidata 试探相同，导入 bias_nationality_comparison_r3.frame_from，套用复核修正表的 r3 对照表，新总表 acaf0568。Wikidata 公民身份：导入 bias_wikidata_recount.py（f72fcc4b）的结果，读存盘的 main.json，不联网。
- 自检（都通过）：分母 IMSLP 10,485、复现表 27,386；MB 有国籍 2,830、7,454；补充组（MB 没有、Wikidata 有）1,028、2,837；IMSLP 行数分母 53,825。

## A、G. 冻结文件的指纹

| 文件 | CLAUDE.md 第 0 节 | 运行开始（A） | 运行结束（G） |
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

## B. 从 IMSLP 取到的分类

- 入口：https://imslp.org/api.php（和 imslp_crawler.py 相同；那个脚本只读了调用方式，没有运行）。请求方式：GET，list=categorymembers，cmlimit=500，cmtype=page|subcat|file（三种成员都取，好看见有没有不是分类的成员；只有 namespace 14 的成员算人），翻页先用 continue，没有 continue 但满 500 个时照 imslp_crawler.py 的办法用最后一个 sortkey 往下翻；最后用 prop=categoryinfo 取这些分类的成员数做核对。
- User-Agent：`PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe of IMSLP nationality categories)`（只写通用的研究用途，没有个人信息）。每次请求之间至少隔 1.5 秒。
- 请求 227 次（categorymembers 224 次、categoryinfo 3 次、失败 0 次），时间 2026-11-21T09:25:54+00:00 到 2026-11-21T09:34:58+00:00（UTC）；第一次请求 2026-11-21T09:25:54+00:00，最后一次 2026-11-21T09:34:57+00:00。
- Category:People by nationality 的成员：子分类 130 个（其中国籍分类 130 个，不含 People unclassified by nationality），不是分类的成员 0 个。
- 国籍分类的人（namespace 14 成员）合计 46,816 人次，不同的 42,715 个；未分类 11,250 个；同时在国籍分类和未分类里的 7 个。
- categoryinfo 核对：131 个分类里，取到的子分类数和 categoryinfo 的 subcats 有 1 个不一致（见下表）。
- 成员里本身也是这次取过的分类的（嵌套）：2 个：Korean people 里有 North Korean people；Korean people 里有 South Korean people。

每个分类的成员数（分类名去掉 "Category:" 前缀，其余原样）：

| 分类 | 人（namespace 14） | 其他成员 | categoryinfo subcats | categoryinfo pages | categoryinfo files | 核对 |
|---|---|---|---|---|---|---|
| Afghan people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Albanian people | 10 | 0 | 10 | 0 | 0 | 一致 |
| Algerian people | 7 | 0 | 7 | 0 | 0 | 一致 |
| American people | 6994 | 0 | 6994 | 0 | 0 | 一致 |
| Argentinian people | 241 | 0 | 241 | 0 | 0 | 一致 |
| Armenian people | 73 | 0 | 73 | 0 | 0 | 一致 |
| Australian people | 242 | 0 | 242 | 0 | 0 | 一致 |
| Austrian people | 1588 | 0 | 1588 | 0 | 0 | 一致 |
| Azerbaijani people | 72 | 0 | 72 | 0 | 0 | 一致 |
| Basque people | 21 | 0 | 21 | 0 | 0 | 一致 |
| Belarusian people | 41 | 0 | 41 | 0 | 0 | 一致 |
| Belgian people | 793 | 0 | 793 | 0 | 0 | 一致 |
| Bohemian people | 26 | 0 | 26 | 0 | 0 | 一致 |
| Bolivian people | 21 | 0 | 21 | 0 | 0 | 一致 |
| Bosnian people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Brazilian people | 1755 | 0 | 1755 | 0 | 0 | 一致 |
| British people | 1436 | 0 | 1436 | 0 | 0 | 一致 |
| Bulgarian people | 25 | 0 | 25 | 0 | 0 | 一致 |
| Canadian people | 421 | 0 | 421 | 0 | 0 | 一致 |
| Catalan people | 149 | 0 | 149 | 0 | 0 | 一致 |
| Chilean people | 57 | 0 | 57 | 0 | 0 | 一致 |
| Chinese people | 178 | 0 | 178 | 0 | 0 | 一致 |
| Colombian people | 40 | 0 | 40 | 0 | 0 | 一致 |
| Congolese (Democratic Republic of the Congo) people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Corsican people | 4 | 0 | 4 | 0 | 0 | 一致 |
| Costa Rican people | 17 | 0 | 17 | 0 | 0 | 一致 |
| Croatian people | 62 | 0 | 62 | 0 | 0 | 一致 |
| Cuban people | 72 | 0 | 72 | 0 | 0 | 一致 |
| Curaçolean people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Cypriot people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Czech people | 806 | 0 | 806 | 0 | 0 | 一致 |
| Danish people | 579 | 0 | 579 | 0 | 0 | 一致 |
| Dominican people | 8 | 0 | 8 | 0 | 0 | 一致 |
| Dutch people | 674 | 0 | 674 | 0 | 0 | 一致 |
| Ecuadorian people | 94 | 0 | 94 | 0 | 0 | 一致 |
| Egyptian people | 7 | 0 | 7 | 0 | 0 | 一致 |
| English people | 3261 | 0 | 3261 | 0 | 0 | 一致 |
| Estonian people | 22 | 0 | 22 | 0 | 0 | 一致 |
| Filipino people | 51 | 0 | 51 | 0 | 0 | 一致 |
| Finnish people | 166 | 0 | 166 | 0 | 0 | 一致 |
| Flemish people | 36 | 0 | 36 | 0 | 0 | 一致 |
| French people | 6129 | 0 | 6129 | 0 | 0 | 一致 |
| Friulian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Galician people | 9 | 0 | 9 | 0 | 0 | 一致 |
| Gascon people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Georgian people | 21 | 0 | 21 | 0 | 0 | 一致 |
| German people | 7424 | 0 | 7424 | 0 | 0 | 一致 |
| Ghanaian people | 5 | 0 | 5 | 0 | 0 | 一致 |
| Greek people | 83 | 0 | 83 | 0 | 0 | 一致 |
| Guatemalan people | 11 | 0 | 11 | 0 | 0 | 一致 |
| Haitian people | 6 | 0 | 6 | 0 | 0 | 一致 |
| Hawaiian people | 6 | 0 | 6 | 0 | 0 | 一致 |
| Honduran people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Hong Konger people | 12 | 0 | 12 | 0 | 0 | 一致 |
| Hungarian people | 423 | 0 | 423 | 0 | 0 | 一致 |
| Icelandic people | 163 | 0 | 163 | 0 | 0 | 一致 |
| Indian people | 40 | 0 | 40 | 0 | 0 | 一致 |
| Indonesian people | 7 | 0 | 7 | 0 | 0 | 一致 |
| Iranian people | 37 | 0 | 37 | 0 | 0 | 一致 |
| Irish people | 286 | 0 | 286 | 0 | 0 | 一致 |
| Israeli people | 63 | 0 | 63 | 0 | 0 | 一致 |
| Italian people | 3997 | 0 | 3997 | 0 | 0 | 一致 |
| Jamaican people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Japanese people | 283 | 0 | 283 | 0 | 0 | 一致 |
| Kazakhstani people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Korean people | 31 | 0 | 31 | 0 | 0 | 一致 |
| Latvian people | 52 | 0 | 52 | 0 | 0 | 一致 |
| Lebanese people | 7 | 0 | 7 | 0 | 0 | 一致 |
| Liechtensteinian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Lithuanian people | 56 | 0 | 56 | 0 | 0 | 一致 |
| Luxembourgish people | 29 | 0 | 29 | 0 | 0 | 一致 |
| Macedonian people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Malaysian people | 7 | 0 | 7 | 0 | 0 | 一致 |
| Maltese people | 10 | 0 | 10 | 0 | 0 | 一致 |
| Manx people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Mauritian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Mexican people | 142 | 0 | 142 | 0 | 0 | 一致 |
| Moldovan people | 7 | 0 | 7 | 0 | 0 | 一致 |
| Mongolian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Montenegrin people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Monégasque people | 4 | 0 | 4 | 0 | 0 | 一致 |
| Neapolitan people | 318 | 0 | 318 | 0 | 0 | 一致 |
| New Zealander people | 87 | 0 | 87 | 0 | 0 | 一致 |
| Nigerian people | 9 | 0 | 9 | 0 | 0 | 一致 |
| North Korean people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Norwegian people | 217 | 0 | 217 | 0 | 0 | 一致 |
| Other nationality people | 45 | 0 | 45 | 0 | 0 | 一致 |
| Palestinian people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Panamanian people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Paraguayan people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Peruvian people | 43 | 0 | 43 | 0 | 0 | 一致 |
| Polish people | 1175 | 0 | 1175 | 0 | 0 | 一致 |
| Portuguese people | 296 | 0 | 296 | 0 | 0 | 一致 |
| Prussian people | 29 | 0 | 29 | 0 | 0 | 一致 |
| Puerto Rican people | 15 | 0 | 15 | 0 | 0 | 一致 |
| Roman people | 10 | 0 | 10 | 0 | 0 | 一致 |
| Romanian people | 103 | 0 | 103 | 0 | 0 | 一致 |
| Russian people | 1348 | 0 | 1348 | 0 | 0 | 一致 |
| Salvadoran people | 4 | 0 | 4 | 0 | 0 | 一致 |
| Sammarinese people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Scottish people | 325 | 0 | 325 | 0 | 0 | 一致 |
| Serbian people | 45 | 0 | 45 | 0 | 0 | 一致 |
| Sierra Leonian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Singaporean people | 16 | 0 | 16 | 0 | 0 | 一致 |
| Slovakian people | 30 | 0 | 30 | 0 | 0 | 一致 |
| Slovenian people | 31 | 0 | 31 | 0 | 0 | 一致 |
| Slovincian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Sorbian people | 41 | 0 | 41 | 0 | 0 | 一致 |
| South African people | 21 | 0 | 21 | 0 | 0 | 一致 |
| South Korean people | 30 | 0 | 30 | 0 | 0 | 一致 |
| Soviet people | 402 | 0 | 402 | 0 | 0 | 一致 |
| Spanish people | 1057 | 0 | 1057 | 0 | 0 | 一致 |
| Swedish people | 352 | 0 | 352 | 0 | 0 | 一致 |
| Swiss people | 490 | 0 | 490 | 0 | 0 | 一致 |
| Syrian people | 6 | 0 | 6 | 0 | 0 | 一致 |
| Taiwanese people | 20 | 0 | 20 | 0 | 0 | 一致 |
| Thai people | 4 | 0 | 4 | 0 | 0 | 一致 |
| Transnistrian people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Tunisian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Turkish people | 59 | 0 | 59 | 0 | 0 | 一致 |
| Turkmenistani people | 1 | 0 | 1 | 0 | 0 | 一致 |
| Ukrainian people | 268 | 0 | 268 | 0 | 0 | 一致 |
| Unaffiliated people | 288 | 0 | 288 | 0 | 0 | 一致 |
| Uruguayan people | 51 | 0 | 51 | 0 | 0 | 一致 |
| Uzbekistani people | 2 | 0 | 2 | 0 | 0 | 一致 |
| Venezuelan people | 28 | 0 | 28 | 0 | 0 | 一致 |
| Vietnamese people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Walloon people | 3 | 0 | 3 | 0 | 0 | 一致 |
| Welsh people | 104 | 0 | 104 | 0 | 0 | 一致 |
| Zambian people | 1 | 0 | 1 | 0 | 0 | 一致 |
| People unclassified by nationality | 11250 | 0 | 11252 | 0 | 0 | 不一致 |

## C. 对照表 key 有没有 IMSLP 国籍分类

成员名去掉 "Category:"，其余照 Wikidata 试探的办法整理（bias_wikidata_probe.normalize_p839：网址解码、下划线换空格），和对照表 key 逐字比较，不按名字猜。最后一列只是诊断：两边都转成 NFC 后才对上的 key，不算进前面各列。

| 来源 | 分母（key） | 有至少一个国籍分类 | 在未分类里 | 两边都在 | 两边都不在 | 有多个国籍分类 | NFC 后才对上（不算） |
|---|---|---|---|---|---|---|---|
| IMSLP | 10,485 | 8,300（79.16%） | 2,096（19.99%） | 1 | 90（0.86%） | 1,044 | 0 |
| 复现表 | 27,386 | 21,554（78.70%） | 5,549（20.26%） | 2 | 285（1.04%） | 2,464 | 0 |

## D. 和 MB、Wikidata 交叉

MB 有国籍 = usable 且 nationality_approx 不空；Wikidata = 补充试探时的公民身份（P27）；IMSLP = 有至少一个国籍分类（未分类不算）。

| MB 国籍 | Wikidata 公民身份 | IMSLP 国籍分类 | IMSLP（key，分母 10,485） | 复现表（key，分母 27,386） | IMSLP（行，分母 53,825） |
|---|---|---|---|---|---|
| 有 | 有 | 有 | 2,234（21.31%） | 5,155（18.82%） | 22,839（42.43%） |
| 有 | 有 | 没有 | 16（0.15%） | 78（0.28%） | 40（0.07%） |
| 有 | 没有 | 有 | 559（5.33%） | 2,118（7.73%） | 2,789（5.18%） |
| 有 | 没有 | 没有 | 21（0.20%） | 103（0.38%） | 43（0.08%） |
| 没有 | 有 | 有 | 993（9.47%） | 2,665（9.73%） | 5,707（10.60%） |
| 没有 | 有 | 没有 | 35（0.33%） | 172（0.63%） | 96（0.18%） |
| 没有 | 没有 | 有 | 4,514（43.05%） | 11,616（42.42%） | 18,437（34.25%） |
| 没有 | 没有 | 没有 | 2,113（20.15%） | 5,479（20.01%） | 3,874（7.20%） |

| 口径 | IMSLP（key） | 复现表（key） | IMSLP（行） |
|---|---|---|---|
| 只算 MB | 2,830（26.99%） | 7,454（27.22%） | 25,711（47.77%） |
| MB 或 Wikidata | 3,858（36.80%） | 10,291（37.58%） | 31,514（58.55%） |
| 只算 IMSLP 国籍分类 | 8,300（79.16%） | 21,554（78.70%） | 49,772（92.47%） |
| MB 或 IMSLP 国籍分类 | 8,337（79.51%） | 21,735（79.37%） | 49,855（92.62%） |
| 三边至少一边 | 8,372（79.85%） | 21,907（79.99%） | 49,951（92.80%） |

## E. IMSLP 国籍分类的分布

只看有 IMSLP 国籍分类的 key。组 1：MB 有国籍；组 2：MB、Wikidata 都没有。分类名原样，不合并；一个 key 有几个分类就各算一次，所以百分比（占该组的 key 数）加起来可以超过 100%。每组列前 25 个。

### IMSLP 对照表

组 1 2,793 个 key（75 个不同分类，有多个分类的 502 个）；组 2 4,514 个 key（94 个不同分类，有多个分类的 373 个）。

| 名次 | 组 1 分类 | 人数 | 占组 1 | 组 2 分类 | 人数 | 占组 2 |
|---|---|---|---|---|---|---|
| 1 | German people | 512 | 18.33% | American people | 841 | 18.63% |
| 2 | French people | 489 | 17.51% | Brazilian people | 824 | 18.25% |
| 3 | American people | 473 | 16.94% | French people | 611 | 13.54% |
| 4 | English people | 230 | 8.23% | German people | 574 | 12.72% |
| 5 | Austrian people | 172 | 6.16% | English people | 199 | 4.41% |
| 6 | Russian people | 164 | 5.87% | Italian people | 186 | 4.12% |
| 7 | Italian people | 149 | 5.33% | Polish people | 186 | 4.12% |
| 8 | Czech people | 103 | 3.69% | British people | 148 | 3.28% |
| 9 | Polish people | 102 | 3.65% | Russian people | 120 | 2.66% |
| 10 | Belgian people | 65 | 2.33% | Austrian people | 110 | 2.44% |
| 11 | Danish people | 59 | 2.11% | Spanish people | 105 | 2.33% |
| 12 | Spanish people | 59 | 2.11% | Czech people | 85 | 1.88% |
| 13 | Swedish people | 53 | 1.90% | Ecuadorian people | 53 | 1.17% |
| 14 | Soviet people | 51 | 1.83% | Canadian people | 52 | 1.15% |
| 15 | Dutch people | 50 | 1.79% | Dutch people | 50 | 1.11% |
| 16 | Hungarian people | 50 | 1.79% | Australian people | 45 | 1.00% |
| 17 | British people | 49 | 1.75% | Argentinian people | 44 | 0.97% |
| 18 | Brazilian people | 43 | 1.54% | Belgian people | 37 | 0.82% |
| 19 | Norwegian people | 43 | 1.54% | Chinese people | 33 | 0.73% |
| 20 | Swiss people | 39 | 1.40% | Scottish people | 33 | 0.73% |
| 21 | Ukrainian people | 33 | 1.18% | Ukrainian people | 33 | 0.73% |
| 22 | Finnish people | 26 | 0.93% | Mexican people | 30 | 0.66% |
| 23 | Argentinian people | 23 | 0.82% | Soviet people | 29 | 0.64% |
| 24 | Canadian people | 21 | 0.75% | Swiss people | 29 | 0.64% |
| 25 | Scottish people | 21 | 0.75% | Hungarian people | 25 | 0.55% |

### 复现表对照表（GiantMIDI 候选表，2026 年复现）

组 1 7,273 个 key（89 个不同分类，有多个分类的 1,079 个）；组 2 11,616 个 key（107 个不同分类，有多个分类的 1,014 个）。

| 名次 | 组 1 分类 | 人数 | 占组 1 | 组 2 分类 | 人数 | 占组 2 |
|---|---|---|---|---|---|---|
| 1 | German people | 1,322 | 18.18% | American people | 2,084 | 17.94% |
| 2 | French people | 1,280 | 17.60% | German people | 1,871 | 16.11% |
| 3 | American people | 988 | 13.58% | French people | 1,392 | 11.98% |
| 4 | Italian people | 982 | 13.50% | Italian people | 1,349 | 11.61% |
| 5 | English people | 740 | 10.17% | Brazilian people | 999 | 8.60% |
| 6 | Austrian people | 368 | 5.06% | English people | 669 | 5.76% |
| 7 | Belgian people | 265 | 3.64% | British people | 511 | 4.40% |
| 8 | Russian people | 239 | 3.29% | Polish people | 350 | 3.01% |
| 9 | Czech people | 206 | 2.83% | Austrian people | 341 | 2.94% |
| 10 | Spanish people | 200 | 2.75% | Spanish people | 321 | 2.76% |
| 11 | Dutch people | 164 | 2.25% | Russian people | 231 | 1.99% |
| 12 | Polish people | 164 | 2.25% | Czech people | 215 | 1.85% |
| 13 | British people | 148 | 2.03% | Neapolitan people | 179 | 1.54% |
| 14 | Danish people | 142 | 1.95% | Belgian people | 169 | 1.45% |
| 15 | Swedish people | 106 | 1.46% | Dutch people | 154 | 1.33% |
| 16 | Hungarian people | 88 | 1.21% | Danish people | 121 | 1.04% |
| 17 | Soviet people | 76 | 1.04% | Canadian people | 120 | 1.03% |
| 18 | Swiss people | 69 | 0.95% | Swiss people | 97 | 0.84% |
| 19 | Brazilian people | 65 | 0.89% | Argentinian people | 86 | 0.74% |
| 20 | Norwegian people | 56 | 0.77% | Australian people | 83 | 0.71% |
| 21 | Ukrainian people | 55 | 0.76% | Portuguese people | 74 | 0.64% |
| 22 | Neapolitan people | 53 | 0.73% | Ecuadorian people | 69 | 0.59% |
| 23 | Canadian people | 50 | 0.69% | Hungarian people | 69 | 0.59% |
| 24 | Irish people | 48 | 0.66% | Scottish people | 68 | 0.59% |
| 25 | Argentinian people | 43 | 0.59% | Ukrainian people | 61 | 0.53% |

### 交叉表：MB 国籍前 12 乘 IMSLP 国籍分类前 12

只算 MB 有国籍、也有 IMSLP 国籍分类的 key；前 12 都在这批 key 里数；一个 key 有几个 IMSLP 分类就在几格里各算一次。

**IMSLP 对照表**（2,793 个 key）

| MB 国籍 \ IMSLP 分类 | German people | French people | American people | English people | Austrian people | Russian people | Italian people | Czech people | Polish people | Belgian people | Danish people | Spanish people |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| France | 10 | 447 | 6 | 2 | 4 | 0 | 7 | 1 | 2 | 3 | 0 | 3 |
| Germany | 423 | 5 | 11 | 9 | 9 | 10 | 1 | 5 | 14 | 1 | 2 | 0 |
| United States | 29 | 6 | 400 | 17 | 2 | 10 | 8 | 3 | 2 | 1 | 1 | 0 |
| United Kingdom | 6 | 3 | 5 | 181 | 0 | 2 | 0 | 0 | 0 | 1 | 0 | 0 |
| Austria | 9 | 3 | 10 | 3 | 136 | 0 | 0 | 14 | 1 | 0 | 0 | 0 |
| Italy | 1 | 2 | 6 | 1 | 0 | 0 | 129 | 0 | 0 | 0 | 0 | 0 |
| Russia | 2 | 3 | 7 | 0 | 0 | 111 | 0 | 0 | 4 | 0 | 0 | 0 |
| Poland | 2 | 6 | 5 | 0 | 0 | 6 | 0 | 1 | 76 | 0 | 0 | 0 |
| Czechia | 6 | 1 | 2 | 0 | 13 | 4 | 0 | 70 | 1 | 0 | 0 | 0 |
| Belgium | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 59 | 0 | 0 |
| Spain | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 54 |
| Denmark | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 53 | 0 |

**复现表对照表（GiantMIDI 候选表，2026 年复现）**（7,273 个 key）

| MB 国籍 \ IMSLP 分类 | German people | French people | American people | Italian people | English people | Austrian people | Belgian people | Russian people | Czech people | Spanish people | Dutch people | Polish people |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| France | 22 | 1,169 | 9 | 21 | 7 | 5 | 17 | 1 | 2 | 4 | 2 | 3 |
| Germany | 1,132 | 19 | 28 | 4 | 14 | 22 | 2 | 13 | 17 | 0 | 11 | 39 |
| Italy | 8 | 17 | 7 | 927 | 9 | 6 | 7 | 1 | 1 | 3 | 2 | 1 |
| United States | 41 | 8 | 857 | 8 | 31 | 4 | 2 | 18 | 4 | 2 | 4 | 6 |
| United Kingdom | 12 | 4 | 22 | 0 | 562 | 0 | 2 | 2 | 0 | 0 | 1 | 1 |
| Austria | 23 | 3 | 16 | 2 | 3 | 292 | 3 | 0 | 26 | 0 | 2 | 1 |
| Spain | 0 | 4 | 1 | 3 | 0 | 0 | 3 | 0 | 0 | 184 | 1 | 0 |
| Russia | 3 | 3 | 11 | 1 | 0 | 0 | 0 | 162 | 1 | 0 | 0 | 5 |
| Belgium | 2 | 13 | 1 | 0 | 0 | 0 | 154 | 0 | 0 | 0 | 4 | 0 |
| Czechia | 19 | 1 | 2 | 0 | 1 | 23 | 0 | 4 | 141 | 0 | 0 | 0 |
| Denmark | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0 |
| Poland | 8 | 6 | 6 | 1 | 0 | 0 | 0 | 6 | 1 | 0 | 0 | 106 |

## F. 抽查样本

"MB、Wikidata 都没有，只有 IMSLP 国籍分类"的组：IMSLP 4,514 个 key，复现表 11,616 个。样本表在 out/bias_chapter/imslp_nationality_probe_sample.md（random.Random(20261123)，IMSLP 30 个，复现表先去掉和 IMSLP 样本同名的 key 再抽 30 个）。

## 局限

- IMSLP 的国籍分类是 IMSLP 编者加的，标准和 MB 的 area、Wikidata 的公民身份都不同；分类名原样列，没有对到国家，也没有判断对错。
- 只取了每个国籍分类的直接成员，没有往下展开嵌套的分类（嵌套情况见 B 节）。
- key 只按整理后的名字逐字比较；IMSLP 分类页改过名、或对照表 key 的写法和分类名不同的，算没有分类。
- 数据是联网那天 IMSLP 的状态（时间见 B 节），以后再取可能不同。
