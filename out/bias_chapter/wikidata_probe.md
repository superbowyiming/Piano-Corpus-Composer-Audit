# Wikidata 公民身份试探：MB 没有国籍的作曲家，Wikidata 能补多少

**服务于用途 A（语料库偏差分析）。这是一次试探：只读、只数、只抽查，没有改任何现有文件，没有动冻结的数据（CLAUDE.md 第 0 节），这里的数字不进论文。**

- 脚本：bias_wikidata_probe.py，SHA-256 前 8 位 **ac8d2847**；运行时间 2026-11-20 23:33。
- usable 和 MB 国籍：导入 bias_nationality_comparison_r3.py 的 frame_from（没有改它），用复核修正表套用后的 r3 对照表和冻结的新总表，口径和 nationality_comparison_r3.md 相同。
- Wikidata 的 key 只按 P839 的值整理后和对照表 key **逐字**比较；对不上的不按名字猜，当作 Wikidata 没有。
- 原始结果在 out/bias_chapter/wikidata_probe/（每次查询一个 .json 和一个 _meta.json）。存盘的结果已存在时脚本直接读，不再查询 Wikidata。
- User-Agent：`PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe)`（只写通用的研究用途，没有写个人信息）。

## 0. 冻结文件的指纹（A 和 G）

| 文件 | CLAUDE.md 第 0 节 | 运行开始（A） | 运行结束（G） |
|---|---|---|---|
| validation/stage1_r3_review.csv | 76042586 | 76042586 | 76042586 |
| out/stage1_composer/composer_map_imslp_r3.csv | 9156533d | 9156533d | 9156533d |
| out/stage1_composer/composer_map_giantmidi_r3.csv | f7c38c42 | f7c38c42 | f7c38c42 |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 2506ccd9 | 2506ccd9 | 2506ccd9 |
| out/stage3_composer_r3/composer_master.csv | 0940acdb | 0940acdb | 0940acdb |
| out/stage3_composer_r3/composer_master_report.md | 26a01ec6 | 26a01ec6 | 26a01ec6 |
| out/stage3_composer_r3/composer_not_in_master.csv | e360dd50 | e360dd50 | e360dd50 |
| out/bias_chapter/nationality_comparison_r3.md | c36297d3 | c36297d3 | c36297d3 |
| out/bias_chapter/era_comparison.md | 90ad12e9 | 90ad12e9 | 90ad12e9 |
| validation/manual_checked_vs_mb_review_r3.csv | 72a9d82d | 72a9d82d | 72a9d82d |
| stage1_r3_review.py | 811412f6 | 811412f6 | 811412f6 |
| stage3_composer_master_r3.py | 69b025e0 | 69b025e0 | 69b025e0 |
| bias_nationality_comparison_r3.py | 9e02b4d9 | 9e02b4d9 | 9e02b4d9 |
| bias_era_comparison.py | db95b5b6 | db95b5b6 | db95b5b6 |

14 个文件开始和结束时的指纹逐个相同，也和 CLAUDE.md 第 0 节相同。

## 1. 查询（B）

写脚本之前，为了看 P839 的写法，发过一次只取 5 行的测试查询（`SELECT ?item ?v WHERE { ?item wdt:P839 ?v ; wdt:P31 wd:Q5 . } LIMIT 5`，GET，成功），结果没有存盘、没有用在下面的数字里。

### main

- 查询时间（UTC）：2026-11-20T10:32:18+00:00；用时 9.5 秒；HTTP 状态 200；返回 21200 行；这次运行读的是存盘结果。

```sparql
SELECT ?item ?imslp ?dob ?cit ?citLabel WHERE {
  ?item wdt:P839 ?imslp ;
        wdt:P31 wd:Q5 .
  OPTIONAL { ?item wdt:P569 ?dob . }
  OPTIONAL {
    ?item wdt:P27 ?cit .
    OPTIONAL { ?cit rdfs:label ?citLabel . FILTER(LANG(?citLabel) = "en") }
  }
}
```

### sample_labels

- 查询时间（UTC）：2026-11-20T10:32:37+00:00；用时 1.7 秒；HTTP 状态 200；返回 60 行；这次运行读的是存盘结果。

```sparql
SELECT ?item ?label ?desc WHERE {
  VALUES ?item { wd:Q108653 wd:Q110960 wd:Q362885 wd:Q433197 wd:Q1119331 wd:Q1225488 wd:Q1289711 wd:Q1300895 wd:Q1644428 wd:Q1733677 wd:Q1819845 wd:Q1874501 wd:Q1990995 wd:Q3107241 wd:Q3662442 wd:Q4482545 wd:Q4499004 wd:Q4533797 wd:Q5040960 wd:Q5074784 wd:Q5905061 wd:Q5915266 wd:Q6170231 wd:Q6232174 wd:Q6696630 wd:Q8012120 wd:Q8033936 wd:Q9354347 wd:Q11450644 wd:Q11718866 wd:Q11736221 wd:Q11912358 wd:Q13560089 wd:Q13593199 wd:Q15454321 wd:Q16010334 wd:Q16058478 wd:Q16669598 wd:Q19997737 wd:Q20006658 wd:Q20055167 wd:Q21005820 wd:Q29068395 wd:Q40332724 wd:Q51669676 wd:Q52270401 wd:Q53405806 wd:Q55672816 wd:Q55837887 wd:Q57584185 wd:Q62057084 wd:Q87276899 wd:Q91947993 wd:Q94367958 wd:Q94945308 wd:Q96181140 wd:Q107160401 wd:Q107232443 wd:Q109854136 wd:Q134494011 }
  OPTIONAL { ?item rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item schema:description ?desc . FILTER(LANG(?desc) = "en") }
}
```

主查询返回 **21,200** 行、**17,794** 个条目（人，P31 = Q5）、17,849 个不同的 P839 值。有出生日期的条目 17,585 个，有公民身份的条目 13,858 个，公民身份的不同条目 323 个，其中没有英文名的 2 个（表里用条目 ID 代替）。

## 2. P839 整理成 key（C）

整理办法：网址解码（unquote）→ 下划线换成空格 → 去掉开头的 "Category:"。不改大小写、不去重音、不做其他规范化。P839 值的写法：

| 写法 | P839 值个数 |
|---|---|
| 以 Category: 开头 | 17,803 |
| 含下划线 | 17,720 |
| 含 % 编码 | 2 |
| 含空格 | 45 |
| P839 值合计 | 17,849 |

整理前后的 20 个例子（先列含 % 编码的、再列不以 Category: 开头的，其余用种子 20261122 随机抽）：

| # | P839 原值 | 整理后 |
|---|---|---|
| 1 | `Category%3AMassiac%2C_Th%C3%A9odore` | `Massiac, Théodore` |
| 2 | `Category:Morand%2C_Eugène` | `Morand, Eugène` |
| 3 | `2748425` | `2748425` |
| 4 | `2_Tango's,_Op.4_(Veldhuizen,_Rick_van)` | `2 Tango's, Op.4 (Veldhuizen, Rick van)` |
| 5 | `Album_célèbre_(Booth,_Karl_Edmund_Otto_von)` | `Album célèbre (Booth, Karl Edmund Otto von)` |
| 6 | `Category:Arcadelt,_Jacob` | `Arcadelt, Jacob` |
| 7 | `Category:Battiferri,_Luigi` | `Battiferri, Luigi` |
| 8 | `Category:Borel-Clerc,_Charles` | `Borel-Clerc, Charles` |
| 9 | `Category:Fosdick,_William_Whiteman` | `Fosdick, William Whiteman` |
| 10 | `Category:Herman,_Nikolaus` | `Herman, Nikolaus` |
| 11 | `Category:Hosmer,_William_H._C.` | `Hosmer, William H. C.` |
| 12 | `Category:Lichnowsky,_Karl` | `Lichnowsky, Karl` |
| 13 | `Category:Noyon,_Joseph` | `Noyon, Joseph` |
| 14 | `Category:Piis,_Pierre-Antoine-Augustin_de` | `Piis, Pierre-Antoine-Augustin de` |
| 15 | `Category:Pixell,_John` | `Pixell, John` |
| 16 | `Category:Raasted,_Niels_Otto` | `Raasted, Niels Otto` |
| 17 | `Category:Scheidler,_Christian_Gottlieb` | `Scheidler, Christian Gottlieb` |
| 18 | `Category:Traffieri,_Giuseppe` | `Traffieri, Giuseppe` |
| 19 | `Category:Unger,_James_Marshall` | `Unger, James Marshall` |
| 20 | `Category:Vetter,_Daniel` | `Vetter, Daniel` |

不以 Category: 开头（解码后）的 P839 值 45 个：有的是数字，有的像作品页名（例如上表第 3 到 5 个），整理后照样和 key 逐字比较，没有特别处理。

| 来源 | 对照表全部 key（含非人名） | 逐字对上的 key | 分母（排除非人名） | 其中对上的 |
|---|---|---|---|---|
| IMSLP | 10,492 | 3,972 | 10,485 | 3,972（37.88%） |
| GiantMIDI 候选表（2026 年复现） | 27,427 | 10,666 | 27,386 | 10,666（38.95%） |

- 一个 P839 值对应多个 Wikidata 条目的：**0** 个值；整理后一个 key 对应多个条目的：2 个。
- 有多个公民身份的条目：**2,062** 个（占 17,794 个条目的 11.59%）。
- 一个条目有多个 P839 值的：54 个；不同的原值整理后变成同一个 key 的：9 个。
- 一个 key 对应几个条目时，公民身份取这几个条目的并集（第 3、4 节都这样算），样本表列出全部条目。

## 3. 四类计数（D）

分母是排除非人名后的全部 key（和 nationality_comparison_r3.md 相同）。"MB 有国籍" = usable 且 nationality_approx 非空；"Wikidata 有公民身份" = key 逐字对上的条目里至少一个有 P27。

| 来源 | 分母 | MB 有、Wikidata 有 | MB 有、Wikidata 没有 | MB 没有、Wikidata 有（补充组） | 两边都没有 |
|---|---|---|---|---|---|
| IMSLP（key） | 10,485 | 2,252（21.48%） | 581（5.54%） | 1,026（9.79%） | 6,626（63.20%） |
| GiantMIDI 候选表（2026 年复现）（key） | 27,386 | 5,236（19.12%） | 2,223（8.12%） | 2,834（10.35%） | 17,093（62.42%） |
| IMSLP（行） | 53,825 | 22,888（42.52%） | 2,834（5.27%） | 5,794（10.76%） | 22,309（41.45%） |

- IMSLP：MB 有国籍 2,833（27.02%）；MB 或 Wikidata 至少一边有 3,859（36.80%）。对上了 Wikidata 条目、但条目没有公民身份的 key 694 个。
- GiantMIDI 候选表（2026 年复现）：MB 有国籍 7,459（27.24%）；MB 或 Wikidata 至少一边有 10,293（37.58%）。对上了 Wikidata 条目、但条目没有公民身份的 key 2,596 个。

## 4. Wikidata 公民身份的分布（E）

只看 Wikidata 有公民身份的 key，按 MB 有没有国籍分两组。用 Wikidata 的英文名原样列（不合并、不改成今天的国家）；一个 key 有几个公民身份就各算一次，所以百分比加起来可以超过 100%。百分比的分母是这一组的 key 数。

### 4.1 IMSLP：MB 有国籍（2,252 个 key；有多个公民身份的 441 个，19.58%）

| # | 公民身份（英文名） | Wikidata ID | key 数 | 占这一组 |
|---|---|---|---|---|
| 1 | France | Q142 | 444 | 19.72% |
| 2 | United States | Q30 | 332 | 14.74% |
| 3 | Germany | Q183 | 205 | 9.10% |
| 4 | Russian Empire | Q34266 | 173 | 7.68% |
| 5 | United Kingdom of Great Britain and Ireland | Q174193 | 153 | 6.79% |
| 6 | United Kingdom | Q145 | 107 | 4.75% |
| 7 | Kingdom of Italy | Q172579 | 89 | 3.95% |
| 8 | Austrian Empire | Q131964 | 75 | 3.33% |
| 9 | Soviet Union | Q15180 | 69 | 3.06% |
| 10 | Kingdom of Prussia | Q27306 | 68 | 3.02% |
| 11 | Spain | Q29 | 59 | 2.62% |
| 12 | Kingdom of Denmark | Q756617 | 54 | 2.40% |
| 13 | Austria | Q40 | 47 | 2.09% |
| 14 | Sweden | Q34 | 46 | 2.04% |
| 15 | Belgium | Q31 | 43 | 1.91% |
| 16 | Norway | Q20 | 42 | 1.87% |
| 17 | Austria–Hungary | Q28513 | 40 | 1.78% |
| 18 | Poland | Q36 | 40 | 1.78% |
| 19 | Kingdom of the Netherlands | Q29999 | 34 | 1.51% |
| 20 | Switzerland | Q39 | 34 | 1.51% |

### 4.2 IMSLP：MB 没有国籍（补充组）（1,026 个 key；有多个公民身份的 137 个，13.35%）

| # | 公民身份（英文名） | Wikidata ID | key 数 | 占这一组 |
|---|---|---|---|---|
| 1 | France | Q142 | 172 | 16.76% |
| 2 | United States | Q30 | 142 | 13.84% |
| 3 | Germany | Q183 | 102 | 9.94% |
| 4 | Russian Empire | Q34266 | 72 | 7.02% |
| 5 | Spain | Q29 | 63 | 6.14% |
| 6 | United Kingdom of Great Britain and Ireland | Q174193 | 56 | 5.46% |
| 7 | Kingdom of Italy | Q172579 | 44 | 4.29% |
| 8 | Soviet Union | Q15180 | 38 | 3.70% |
| 9 | Poland | Q36 | 28 | 2.73% |
| 10 | Austrian Empire | Q131964 | 26 | 2.53% |
| 11 | Hungary | Q28 | 25 | 2.44% |
| 12 | Kingdom of Great Britain | Q161885 | 24 | 2.34% |
| 13 | Kingdom of Prussia | Q27306 | 19 | 1.85% |
| 14 | Kingdom of the Netherlands | Q29999 | 18 | 1.75% |
| 15 | Austria–Hungary | Q28513 | 17 | 1.66% |
| 16 | German Reich | Q1206012 | 17 | 1.66% |
| 17 | Norway | Q20 | 17 | 1.66% |
| 18 | Kingdom of Denmark | Q756617 | 16 | 1.56% |
| 19 | Brazil | Q155 | 15 | 1.46% |
| 20 | Switzerland | Q39 | 15 | 1.46% |

### 4.3 GiantMIDI 候选表（2026 年复现）：MB 有国籍（5,236 个 key；有多个公民身份的 860 个，16.42%）

| # | 公民身份（英文名） | Wikidata ID | key 数 | 占这一组 |
|---|---|---|---|---|
| 1 | France | Q142 | 1,025 | 19.58% |
| 2 | Germany | Q183 | 602 | 11.50% |
| 3 | United States | Q30 | 565 | 10.79% |
| 4 | United Kingdom of Great Britain and Ireland | Q174193 | 406 | 7.75% |
| 5 | Russian Empire | Q34266 | 248 | 4.74% |
| 6 | Kingdom of Italy | Q172579 | 244 | 4.66% |
| 7 | United Kingdom | Q145 | 232 | 4.43% |
| 8 | Spain | Q29 | 164 | 3.13% |
| 9 | Kingdom of Great Britain | Q161885 | 124 | 2.37% |
| 10 | Kingdom of Denmark | Q756617 | 121 | 2.31% |
| 11 | Austrian Empire | Q131964 | 120 | 2.29% |
| 12 | Kingdom of Prussia | Q27306 | 117 | 2.23% |
| 13 | Soviet Union | Q15180 | 117 | 2.23% |
| 14 | Republic of Venice | Q4948 | 113 | 2.16% |
| 15 | Belgium | Q31 | 96 | 1.83% |
| 16 | Holy Roman Empire | Q12548 | 92 | 1.76% |
| 17 | Austria | Q40 | 88 | 1.68% |
| 18 | Sweden | Q34 | 87 | 1.66% |
| 19 | Kingdom of England | Q179876 | 76 | 1.45% |
| 20 | Italy | Q38 | 75 | 1.43% |

### 4.4 GiantMIDI 候选表（2026 年复现）：MB 没有国籍（补充组）（2,834 个 key；有多个公民身份的 330 个，11.64%）

| # | 公民身份（英文名） | Wikidata ID | key 数 | 占这一组 |
|---|---|---|---|---|
| 1 | France | Q142 | 464 | 16.37% |
| 2 | United States | Q30 | 341 | 12.03% |
| 3 | Germany | Q183 | 330 | 11.64% |
| 4 | Kingdom of Italy | Q172579 | 174 | 6.14% |
| 5 | United Kingdom of Great Britain and Ireland | Q174193 | 160 | 5.65% |
| 6 | Russian Empire | Q34266 | 140 | 4.94% |
| 7 | Spain | Q29 | 138 | 4.87% |
| 8 | Belgium | Q31 | 75 | 2.65% |
| 9 | German Reich | Q1206012 | 70 | 2.47% |
| 10 | Soviet Union | Q15180 | 68 | 2.40% |
| 11 | Kingdom of the Netherlands | Q29999 | 63 | 2.22% |
| 12 | Austrian Empire | Q131964 | 59 | 2.08% |
| 13 | Kingdom of Great Britain | Q161885 | 58 | 2.05% |
| 14 | United Kingdom | Q145 | 58 | 2.05% |
| 15 | Kingdom of Prussia | Q27306 | 56 | 1.98% |
| 16 | Kingdom of Denmark | Q756617 | 50 | 1.76% |
| 17 | Hungary | Q28 | 49 | 1.73% |
| 18 | Poland | Q36 | 48 | 1.69% |
| 19 | Switzerland | Q39 | 46 | 1.62% |
| 20 | Austria | Q40 | 45 | 1.59% |

## 5. 抽查样本（F）

补充组 IMSLP 1,026 个 key、复现表 2,834 个 key。用 random.Random(20261122) 先从 IMSLP 补充组（按 key 排序）抽 30 个，再用同一个随机数生成器从复现表补充组里去掉和 IMSLP 样本同名的 key 之后（剩 2,805 个）抽 30 个。实际抽到 IMSLP 30 个、复现表 30 个，涉及 60 个 Wikidata 条目。样本表在 out/bias_chapter/wikidata_probe_sample.md。

