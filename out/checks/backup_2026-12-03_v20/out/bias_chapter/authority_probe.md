# 无国籍组的其他国籍来源试探（用途 A，试探）

**用途 A（会议报告的语料库偏差分析）。这是一次试探：只抽样，不全量配对；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），也没有改任何现有数据文件；这里的数字不进报告。** 目的：三个国籍来源都没有国籍的作曲家，能不能从别的来源找到国籍。这里只列候选，不判断哪个候选是同一个人。

- 脚本：bias_authority_probe.py（SHA-256 前 8 位 626412dc），运行时间 2026-11-22 20:09:02（本机时间）。

## 0. 数据来源说明

- 名单：IMSLP 钢琴曲表（raw/imslp_piano_solo.csv，经 IMSLP r3 对照表套用复核修正表；去掉非人名后 10,485 个 key）。
- 三个国籍来源（判断"有没有"的口径和 bias_imslp_nationality_full.py 相同，导入它的函数、读存盘结果，不重新联网）：MB 国籍（nationality_approx，usable 的配对、新总表）；Wikidata 公民身份（P27，存盘的 out/bias_chapter/wikidata_probe/main.json，按 P839 逐字对 IMSLP key）；IMSLP 国籍分类（存盘的 out/bias_chapter/imslp_nationality_probe/responses.json，逐字对 IMSLP key）。IMSLP 时期分类读存盘的 out/bias_chapter/imslp_period_probe/responses.json。
- 无国籍组：三个国籍来源都没有的 key；样本：random.Random(20261126)，无国籍组按 key 排序后抽 50 个。
- 这次联网的四个来源（原始回应全部存在 out/bias_chapter/authority_probe/，每个来源一个 .json 和一个 _meta.json；存盘的请求不再发）：
  - IMSLP 作曲家页：请求 50 次（失败 0 次），2026-11-22T07:00:42+00:00 到 2026-11-22T07:04:31+00:00（UTC），状态：做完。
  - lobid-gnd（GND）：请求 50 次（失败 0 次），2026-11-22T07:00:51+00:00 到 2026-11-22T07:06:38+00:00（UTC），状态：做完。
  - VIAF：请求 3 次（失败 2 次），2026-11-22T07:00:59+00:00 到 2026-11-22T07:01:32+00:00（UTC），状态：停掉（连续两次出错，最后一次：RuntimeError: HTTP 404; { "message":"no Route matched with those values", "request_id":"7e8d3b758d28202db185f5473734ea7d" }）。
  - Wikidata：请求 21 次（失败 0 次），2026-11-22T07:01:53+00:00 到 2026-11-22T07:07:21+00:00（UTC），状态：停掉（HTTP 429）。
  - 一共 124 次（上限 500）；任意两次请求之间至少 1.5 秒。
- User-Agent：IMSLP 用前几轮的 `PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe of IMSLP nationality categories)`；lobid-gnd、VIAF、Wikidata 用前几轮 Wikidata 的 `PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe)`。都只写通用的研究用途，没有个人信息。
- 每个来源先只发 1 次试请求（第 1 个样本），确认格式后再跑 50 人；试请求的回应就是第 1 个样本的结果，没有重发。
- IMSLP 作曲家页：https://imslp.org/api.php，action=query、prop=revisions|extlinks、rvprop=content、rvslots=main、ellimit=max，一次一页 "Category:<key>"。生卒按上一轮的字段原样摘（Born Year/Month/Day、Died Year/Month/Day，没有时用 Birth Date、Death Date；有 Flourished 的另外写上；去掉维基标记，不推断）。外部链接只记网址里含 viaf.org、d-nb.info、id.loc.gov、wikidata.org、wikipedia.org、isni.org、rism 的，照原样记。
- lobid-gnd：https://lobid.org/gnd/search，q=IMSLP key 原样，filter=type:Person，format=json，size=3（前 3 个候选）。
- VIAF：https://viaf.org/viaf/search（SRU），query=local.personalNames all "IMSLP key 原样"，maximumRecords=3，httpAccept=application/json；每人只对第 1 个候选再取一次完整记录 https://viaf.org/viaf/<编号>/viaf.json，看有没有国籍字段（nationalityOfEntity）。
- Wikidata：https://www.wikidata.org/w/api.php，wbsearchentities（language=en、type=item、limit=10），再用 wbgetentities 一次取回这些候选的英文标签、描述和全部 claims；只留 P31 = Q5 的，按搜索结果的顺序最多记 3 个。P27 的英文标签另用 wbgetentities（props=labels）批量取。**查询字符串不是 key 原样**：wbsearchentities 按标签和别名的开头匹配，英文标签是"名 姓"，所以把"姓, 名"翻成"名 姓"（阶段 1 的 flip_comma_name；只有一个逗号时才翻），每人实际用的字符串列在附录。这次 Wikidata 中途停掉（见"停掉的来源"），P27 的英文标签没有取，表里只写 QID。

## A、最后的指纹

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

| 上一轮和存盘文件 | 预期 | 运行时 |
|---|---|---|
| bias_imslp_page_dates.py | 9f9fc13e | 9f9fc13e |
| out/bias_chapter/imslp_page_dates.md | 6d809fc4 | 6d809fc4 |
| out/bias_chapter/imslp_nationality_probe/responses.json | a3f498a6 | a3f498a6 |
| out/bias_chapter/imslp_period_probe/responses.json | 73c5f137 | 73c5f137 |
| out/bias_chapter/wikidata_probe/main.json | e8f72d8c | e8f72d8c |

## B. 无国籍组（IMSLP 钢琴曲表，逐字对 IMSLP key）

- IMSLP 钢琴曲表去掉非人名 10,485 个 key；三个国籍来源至少一个有的 8,372（79.85%）；**无国籍组 2,113 个（20.15%）**，合计 3,874 行。
- 无国籍组里配上 MB（usable）的 34 个（MB 国籍 nationality_approx 为空）；在 IMSLP 的 Category:People unclassified by nationality 里的 2,039 个。

### B.1 IMSLP 钢琴曲表里的行数

| 行数 | 无国籍组人数 | 比例 |
|---|---|---|
| 1 | 1,564 | 74.02% |
| 2 到 9 | 512 | 24.23% |
| 10 到 99 | 37 | 1.75% |
| 100 以上 | 0 | 0.00% |

| 行数 | 样本人数 | 比例 |
|---|---|---|
| 1 | 38 | 76.00% |
| 2 到 9 | 10 | 20.00% |
| 10 到 99 | 2 | 4.00% |
| 100 以上 | 0 | 0.00% |

### B.2 IMSLP 时期分类（逐字对 IMSLP key；一人几个分类各算一次，比例的分母是人数）

| IMSLP 时期分类 | 无国籍组人数 | 比例 |
|---|---|---|
| People from the Ancient era | 0 | 0.00% |
| People from the Medieval era | 0 | 0.00% |
| People from the Renaissance era | 1 | 0.05% |
| People from the Baroque era | 0 | 0.00% |
| People from the Classical era | 30 | 1.42% |
| People from the Romantic era | 1,227 | 58.07% |
| People from the Early 20th century era | 562 | 26.60% |
| People from the Modern era | 216 | 10.22% |
| （没有时期分类） | 78 | 3.69% |

| IMSLP 时期分类 | 样本人数 | 比例 |
|---|---|---|
| People from the Ancient era | 0 | 0.00% |
| People from the Medieval era | 0 | 0.00% |
| People from the Renaissance era | 0 | 0.00% |
| People from the Baroque era | 0 | 0.00% |
| People from the Classical era | 0 | 0.00% |
| People from the Romantic era | 34 | 68.00% |
| People from the Early 20th century era | 11 | 22.00% |
| People from the Modern era | 2 | 4.00% |
| （没有时期分类） | 3 | 6.00% |

## C、D. 50 人的表

GND 的国家代码是 geographicAreaCode 的 label，括号里是 id 里 # 后面的部分（完整 id 见附录）；VIAF 的国籍字段只看第 1 个候选的完整记录；Wikidata 的生卒是 P569、P570 的 time 值的前 11 个字符（完整值和 precision 见附录）；⚑P839≠key 表示这个候选有 P839、而且没有一个等于这个 key。"?" 表示这个来源没写。候选只按名字查到，**没有判断是不是同一个人**。

| key | IMSLP 钢琴曲表行数 | IMSLP 时期分类 | IMSLP 页上写的生卒 | IMSLP 页上的外部规范档链接 | GND 候选（编号 / 生卒 / 国家代码） | VIAF 候选（编号 / 生卒 / 国籍字段） | Wikidata 候选（QID / 生卒 / P27） |
|---|---|---|---|---|---|---|---|
| Adams, C. C. | 1 | People from the Romantic era | （Flourished: 1865） | 无 | 13881872X / 1966–? / Deutschland（XA-DE）; 126354839 / 1945-07-26–? / USA（XD-US）; 170393313 / ?–? / 无 | 9790154387197330970000 / 0–0 / 检索结果：GB [LIH]，完整记录没取到; 9779159699950303500005 / 1890-05-19–1968-08-29 / 检索结果：无; 9767152637842420220000 / 1919-04-24–2010-06-29 / 检索结果：GB [DNB] | Q2958729 / +1873-07-23–+1955-05-22 / Q30; Q114243774 / +1966-00-00–? / 无 |
| Barthélemy, M. | 1 | People from the Romantic era | （Flourished: 1885） | 无 | 1089919379 / ?–? / Spanien（XA-ES）, Frankreich（XA-FR）; 138674523 / 1965-10-29–? / Frankreich（XA-FR）; 1037565398 / ?–? / Frankreich（XA-FR） | （VIAF已停，没查） | Q75734332 / ?–? / 无 |
| Battenhaussen, W. | 1 | People from the Romantic era | （Flourished: 1848） | 无 | 无候选 | （VIAF已停，没查） | 无候选 |
| Beck, Louis | 1 | People from the Romantic era | （Flourished: 1850） | http://viaf.org/en/viaf/12146822215807381640 | 102317097 / 1843–? / 无; 129217158 / 1911-07-25–2004-03-24 / Deutschland（XA-DE）; 1193676762 / 1992–? / Liechtenstein（XA-LI） | （VIAF已停，没查） | Q104220710 / +1882-06-01–+1942-01-17 / 无; Q935036 / +1962-01-06–? / Q756617; Q107404389 / ?–+1911-02-23 / Q1206012 |
| Bennewitz, Kurt | 1 | People from the Early 20th century era | ?（Flourished: 1920） | 无 | 142617164 / 1902-06-10–1945 / Deutschland（XA-DE）; 1159022097 / ?–? / Land unbekannt（ZZ）; 140943145 / 1886-01-02–1964-11-28 / Deutschland（XA-DE） | （VIAF已停，没查） | Q1793386 / +1902-06-10–+1945-01-01 / Q183; Q19288501 / +1886-01-02–+1964-01-01 / Q183 |
| Carle, Herman | 1 | People from the Romantic era | （Flourished: 1906-1908） | 无 | 116452765 / 1912-06-23–1996-09-12 / Deutschland（XA-DE）; 1293206695 / 1841-07-28–1888-10-08 / Deutschland（XA-DE）; 120381060 / 1897-01-22–1981-05-25 / USA（XD-US） | （VIAF已停，没查） | 无候选 |
| Cazenaud, Jules | 7 | People from the Romantic era | {{fl\|white}}1857? / {{fl\|white}}1910 | 无 | 无候选 | （VIAF已停，没查） | 无候选 |
| Cleveland, H.L. | 1 | （无） | （页上没写） | 无 | 无候选 | （VIAF已停，没查） | 无候选 |
| Coppock, William R. | 3 | People from the Romantic era | 1805 / 1863 | http://viaf.org/en/viaf/38942571 | 无候选 | （VIAF已停，没查） | 无候选 |
| Cornudard, Zéphirin | 1 | People from the Romantic era | （Flourished: 1889） | http://viaf.org/en/viaf/103228975 | 无候选 | （VIAF已停，没查） | 无候选 |
| Delisle, Charles | 1 | People from the Romantic era | （Flourished: 1860s） | 无 | 118776754 / 1338-01-21–1380-09-16 / Frankreich（XA-FR）; 173927092 / 1975-04-08–? / Großbritannien（XA-GB）; 1013978595 / 1745–1824 / Frankreich（XA-FR） | （VIAF已停，没查） | Q89796738 / ?–? / 无; Q96595424 / ?–? / Q142 |
| Dockstader, Lou H. | 1 | People from the Early 20th century era | （Flourished: 1902-1911） | http://id.loc.gov/authorities/names/no2010027104.html; http://viaf.org/en/viaf/107438338 | 无候选 | （VIAF已停，没查） | 无候选 |
| Doyle, Alfred J. | 1 | People from the Early 20th century era | （Flourished: 1903-1923） | http://id.loc.gov/authorities/names/n2011073925.html; http://viaf.org/en/viaf/187198951 | 130456632 / ?–? / USA（XD-US） | （VIAF已停，没查） | 无候选 |
| Dreyer, J. | 1 | People from the Romantic era | ? / {{fl}}1872 | 无 | 1035834863 / ?–1672 / Deutschland（XA-DE）; 1067957847 / ?–? / Deutschland（XA-DE）; 1333270690 / 1994–? / Schweiz（XA-CH） | （VIAF已停，没查） | 无候选 |
| Gelinek, Johann Guido | 1 | People from the Romantic era | （Flourished: 1807-1810） | https://opac.rism.info/search?id=pe50045039&Language=en | 无候选 | （VIAF已停，没查） | 无候选 |
| Giers, Jean Joseph | 1 | People from the Romantic era | （Flourished: 1851-1853） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Hall, Milton H. | 1 | People from the Early 20th century era | （Flourished: 1897-1906） | http://id.loc.gov/authorities/names/n2017010710.html; http://viaf.org/en/viaf/73148874656749622656 | 1171541031 / ?–? / Großbritannien（XA-GB）; 170923681 / ?–? / 无 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Hauptmann, Otto | 1 | People from the Romantic era | （Flourished: 1885） | 无 | 1202468799 / ?–? / Deutschland（XA-DE）; 1073468674 / 1853-02-01–1933-09-11 / Deutschland（XA-DE）; 1044911328 / ?–? / Deutschland（XA-DE） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Hoeven, Fritz | 1 | People from the Romantic era | 1859 / 1901-5-9 | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Izsépi, László | 1 | People from the Modern era | 1986-10-30 | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Judex, Johann Nepomuk | 1 | People from the Romantic era | after 1863 | http://viaf.org/en/viaf/267152742937827732081; https://opac.rism.info/search?id=pe30103175&Language=en | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Kellner, Winfried | 2 | People from the Modern era | 1974-4-24 | 无 | 135335256 / 1974–? / Mexiko（XD-MX）, Australien（XE-AU） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Killian, A. G. | 1 | People from the Romantic era | （Flourished: 19th century） | http://viaf.org/en/viaf/32165047770531190105; https://opac.rism.info/search?id=pe50049624&Language=en | 118816365 / 1894–1956 / Schweden（XA-SE）; 1296375196 / 1888-06-11–1965-06-06 / Deutschland（XA-DE） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Lertz, R. | 2 | People from the Romantic era | （Flourished: 1859-1866） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Liehmann, František | 2 | People from the Romantic era | （Flourished: 1851-1869） | http://viaf.org/en/viaf/33165047898231190377; https://opac.rism.info/search?id=pe50050089&Language=en | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Lindemann, D. | 1 | People from the Romantic era | （Flourished: ca.1814） | http://viaf.org/en/viaf/403152636188520052846 | 1158698364 / ?–? / Deutschland（XA-DE）; 117024449 / ?–? / Deutschland（XA-DE）; 1137429267 / ?–? / Deutschland（XA-DE） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Meinhardt, C.W. | 1 | （无） | （页上没写） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Moreau, J. | 1 | People from the Romantic era | （Flourished: 1870） | 无 | 121945901 / ?–? / Land unbekannt（ZZ）; 1055092447 / ?–? / Land unbekannt（ZZ）; 1055375686 / 1881–? / 无 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Morley, Oscar | 2 | People from the Romantic era | （Flourished: 1895-1910） | 无 | 1382212003 / ?–? / Land unbekannt（ZZ） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Moulton, Victor | 1 | People from the Early 20th century era | （Flourished: 1910-1940） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Médor | 1 | People from the Romantic era | ? / ?（Flourished: 1868） | 无 | 1037850777 / 1827-09-12–1906-11-03 / Italien（XA-IT）, Deutschland（XA-DE）, Belgien（XA-BE）, Österreich（XA-AT） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Niemann, Georg | 2 | People from the Romantic era | ?（Flourished: 1880-1889） | 无 | 1329194683 / 1893-01-19–1973-12-15 / Deutschland（XA-DE）, Schweiz（XA-CH）; 1073356981 / ?–? / Deutschland（XA-DE）; 1163357707 / ?–? / Land unbekannt（ZZ） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Pattison, John Nelson | 2 | People from the Romantic era | 1844-10-22 / 1905-7-27 | http://viaf.org/en/viaf/63902638 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Pennington, S. B. | 1 | People from the Early 20th century era | （Flourished: 1907-1925） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Petrák, Jan | 4 | People from the Romantic era | ca.1871 | http://viaf.org/en/viaf/121308064; https://opac.rism.info/search?id=pe30091723&Language=en | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Richter, Elsa | 1 | People from the Romantic era | （Flourished: 1883） | http://viaf.org/en/viaf/220546428 | 1018396853 / ?–? / Deutschland（XA-DE）; 1265891001 / 1888-12-05–1971 / Deutschland（XA-DE）; 12845685X / 1585-10-14–1664-11-18 / Deutschland（XA-DE） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Rochard, Jules | 14 | People from the Romantic era | ?（Flourished: 1863–1896） | 无 | 11753367X / 1819–1896 / Frankreich（XA-FR） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Rosaly | 1 | People from the Romantic era | fl. 1864 | 无 | 1208340816 / 1974–? / USA（XD-US）; 1295099535 / 1936–? / Malaysia（XB-MY）, Singapur（XB-SG）; 1025918991 / 1982–? / Mexiko（XD-MX） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Roubaix, Edmond | 1 | People from the Early 20th century era | （Flourished: 1912-1915） | 无 | 1141610086 / 1880–1952 / Frankreich（XA-FR） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Ruby, Burte C. | 1 | People from the Early 20th century era | （Flourished: 1901-1904） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Sanson, Allan J. | 1 | People from the Early 20th century era | （Flourished: 1906-1907） | http://id.loc.gov/authorities/names/no2014019039.html; http://viaf.org/en/viaf/306387527 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Schuster, Wenzel | 2 | People from the Romantic era | （Flourished: 1880-1900） | 无 | 1071073850 / ?–? / Land unbekannt（ZZ）; 1124268057 / ?–? / Deutschland（XA-DE）; 119560038 / 1786-04-09–1859-09-20 / Deutschland（XA-DE）, Schweiz（XA-CH）, Österreich（XA-AT） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Sidorowitch, Constantin | 1 | People from the Romantic era | fl.1859 / fl.1877 | http://viaf.org/en/viaf/87377497 | 1425032850 / ?–? / Russland（XA-RU） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Smithe, Townsend | 1 | People from the Romantic era | ca.1800 / ca.1880 | 无 | 105533436X / ?–? / 无 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Stern, Bernhard | 1 | People from the Early 20th century era | （Flourished: 1899-1907） | http://id.loc.gov/authorities/names/n2017055494.html; http://viaf.org/en/viaf/151696538 | 107350896X / ?–1906-08-17 / Österreich（XA-AT）; 117274216 / ?–? / Deutschland（XA-DE）; 120460102X / 1653-12-31–1722-12-17 / Schweiz（XA-CH） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Strobl, Heinrich | 18 | People from the Romantic era | 1840 / 1885-4-24 | http://isni.org/isni/0000000409358981; http://viaf.org/en/viaf/288350401; https://viaf.org/viaf/302871482 | 127238530 / ?–? / Land unbekannt（ZZ）; 117319775 / 1843-08-06–1924-10-09 / Österreich（XA-AT） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Taylor, Anna Belle | 1 | People from the Early 20th century era | （Flourished: 1901） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Tyler, S. L. | 1 | People from the Romantic era | （Flourished: 1871-1886） | 无 | 1055749322 / 1920–1998 / USA（XD-US） | （VIAF已停，没查） | （Wikidata已停，没查） |
| Weide, P. H. van der | 1 | （无） | （页上没写） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |
| Welinsky, Alexandre | 1 | People from the Romantic era | （Flourished: 1850 ca.） | 无 | 无候选 | （VIAF已停，没查） | （Wikidata已停，没查） |

## E. 汇总（50 人）

| 来源 | 至少有 1 个候选（IMSLP：页面取到） | 至少有 1 个候选带国家或国籍字段 | 说明 |
|---|---|---|---|
| IMSLP 作曲家页 | 50 | 0 | 页上写了生卒的 17；"国籍字段"指页面模板的 Nationality 字段非空 |
| lobid-gnd（GND） | 27 | 26 | 国家字段 = geographicAreaCode |
| VIAF | 1 | 0 | 国籍字段 = 第 1 个候选完整记录的 nationalityOfEntity（完整记录一个也没取到，见"停掉的来源"）；检索结果里至少 1 个候选带这个字段的 1；只查了 1 人 |
| Wikidata | 5 | 4 | 只算 P31 = Q5；候选有 P839 且没有一个等于 key 的 0 人，有 P839 等于 key 的 0 人；只查了 15 人 |

| IMSLP 页上的外部链接类型 | 有这类链接的人数 |
|---|---|
| viaf.org | 17 |
| d-nb.info | 0 |
| id.loc.gov | 5 |
| wikidata.org | 0 |
| wikipedia.org | 0 |
| isni.org | 1 |
| rism | 5 |
| 至少一类 | 18 |

## 停掉的来源

- VIAF：连续两次出错，最后一次：RuntimeError: HTTP 404; { "message":"no Route matched with those values", "request_id":"7e8d3b758d28202db185f5473734ea7d" }（2026-11-22T07:01:32+00:00 UTC）。那次回应的前 300 个字符：

```
RuntimeError: HTTP 404; {
  "message":"no Route matched with those values",
  "request_id":"7e8d3b758d28202db185f5473734ea7d"
}
```

  出错或被拒的请求：第 2 次 2026-11-22T07:01:30+00:00 HTTP 404 https://viaf.org/viaf/9790154387197330970000/viaf.json; 第 3 次 2026-11-22T07:01:32+00:00 HTTP 404 https://viaf.org/viaf/9790154387197330970000/viaf.json。停掉之前这个来源成功的请求 1 次。
- Wikidata：HTTP 429（2026-11-22T07:07:24+00:00 UTC）。那次回应的前 300 个字符：

```
You are making too many requests to the API.
Please follow the best practices at https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits.
If you are unsure how to get the access you need, contact bot-traffic@wikimedia.org.

request-id: a88cfd89-43e0-4a74-ab5a-235b4a984757
```

  出错或被拒的请求：第 21 次 2026-11-22T07:07:23+00:00 HTTP 429 https://www.wikidata.org/w/api.php?action=wbsearchentities&search=Jean+Joseph+Giers&language=en&uselang=en&type=item&limit=10&format=json。停掉之前这个来源成功的请求 20 次。

## 附录：每人的候选明细

### Adams, C. C.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1865`；外部规范档链接：无
- GND（lobid-gnd，查询 `Adams, C. C.`，命中总数 118）：
  - 13881872X｜Adams, C. C.｜生 1966｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Musikerin, Popsängerin, Gesangslehrerin
  - 126354839｜Adams, Michael C. C.｜生 1945-07-26｜卒 ?｜geographicAreaCode USA <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-US>｜professionOrOccupation Historiker, Hochschullehrer
  - 170393313｜Adams, P. C.｜生 ?｜卒 ?｜geographicAreaCode 无｜professionOrOccupation 无
- VIAF（查询 `local.personalNames all "Adams, C. C."`）：
  - 9790154387197330970000｜Adams, Sally｜birthDate 0｜deathDate 0｜来源机构 LIH｜检索结果的 nationalityOfEntity GB [LIH]｜完整记录的国籍字段 没取到
  - 9779159699950303500005｜Adams, H. W. (Harry Walker), 1890-1968｜birthDate 1890-05-19｜deathDate 1968-08-29｜来源机构 LC｜检索结果的 nationalityOfEntity 无
  - 9767152637842420220000｜Kent, Gordon 1919-2010 / Charles Ephraim John Adams (1920-2010)｜birthDate 1919-04-24｜deathDate 2010-06-29｜来源机构 DNB, WKP｜检索结果的 nationalityOfEntity GB [DNB]
- Wikidata（查询 `C. C. Adams`，搜索结果 2 个，其中不是 P31 = Q5 的 0 个）：
  - Q2958729｜Charles Christopher Adams｜American zoologist (1873–1955)｜P569 +1873-07-23T00:00:00Z（precision 11）｜P570 +1955-05-22T00:00:00Z（precision 11）｜P27 Q30｜P839 无
  - Q114243774｜C.C. Adams｜（无描述）｜P569 +1966-00-00T00:00:00Z（precision 9）｜P570 无｜P27 无｜P839 无

### Barthélemy, M.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1885`；外部规范档链接：无
- GND（lobid-gnd，查询 `Barthélemy, M.`，命中总数 44）：
  - 1089919379｜Ubach, Barthélemy｜生 ?｜卒 ?｜geographicAreaCode Spanien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-ES>; Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Mönch
  - 138674523｜Barthélemy, Marc｜生 1965-10-29｜卒 ?｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Physiker
  - 1037565398｜Macé, Barthélemy｜生 ?｜卒 ?｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Drucker, Buchhändler
- VIAF（查询 `local.personalNames all "Barthélemy, M."`）：VIAF 已停，没查
- Wikidata（查询 `M. Barthélemy`，搜索结果 1 个，其中不是 P31 = Q5 的 0 个）：
  - Q75734332｜M. Barthelemy｜Peerage person ID=307703｜P569 无｜P570 无｜P27 无｜P839 无

### Battenhaussen, W.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1848`；外部规范档链接：无
- GND（lobid-gnd，查询 `Battenhaussen, W.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Battenhaussen, W."`）：VIAF 已停，没查
- Wikidata（查询 `W. Battenhaussen`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Beck, Louis

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1850`；外部规范档链接：viaf.org http://viaf.org/en/viaf/12146822215807381640
- GND（lobid-gnd，查询 `Beck, Louis`，命中总数 84）：
  - 102317097｜Beck, Louis C.｜生 1843｜卒 ?｜geographicAreaCode 无｜professionOrOccupation 无
  - 129217158｜Beck, Liesel｜生 1911-07-25｜卒 2004-03-24｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
  - 1193676762｜Beck, Louis Xaver｜生 1992｜卒 ?｜geographicAreaCode Liechtenstein <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-LI>｜professionOrOccupation Architekt
- VIAF（查询 `local.personalNames all "Beck, Louis"`）：VIAF 已停，没查
- Wikidata（查询 `Louis Beck`，搜索结果 10 个，其中不是 P31 = Q5 的 0 个）：
  - Q104220710｜Louis Beck｜Holocaust victim (born 1882)｜P569 +1882-06-01T00:00:00Z（precision 11）｜P570 +1942-01-17T00:00:00Z（precision 11）｜P27 无｜P839 无
  - Q935036｜Louis Becker｜Danish architect｜P569 +1962-01-06T00:00:00Z（precision 11）｜P570 无｜P27 Q756617｜P839 无
  - Q107404389｜Louis Becker｜German photographer｜P569 无｜P570 +1911-02-23T00:00:00Z（precision 11）｜P27 Q1206012｜P839 无

### Bennewitz, Kurt

- IMSLP 页：取到；生 ``，卒 `?`，Flourished `1920`；外部规范档链接：无
- GND（lobid-gnd，查询 `Bennewitz, Kurt`，命中总数 5）：
  - 142617164｜Bennewitz, Kurt｜生 1902-06-10｜卒 1945｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Widerstandskämpfer
  - 1159022097｜Bennewitz, Kurt｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation 无
  - 140943145｜Bennewitz, Kurt｜生 1886-01-02｜卒 1964-11-28｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Chemiker, Hochschullehrer
- VIAF（查询 `local.personalNames all "Bennewitz, Kurt"`）：VIAF 已停，没查
- Wikidata（查询 `Kurt Bennewitz`，搜索结果 4 个，其中不是 P31 = Q5 的 2 个）：
  - Q1793386｜Kurt Bennewitz｜German politician (1902-1945)｜P569 +1902-06-10T00:00:00Z（precision 11）｜P570 +1945-01-01T00:00:00Z（precision 9）｜P27 Q183｜P839 无
  - Q19288501｜Kurt Bennewitz｜German chemist and university teacher (1886-1964)｜P569 +1886-01-02T00:00:00Z（precision 11）｜P570 +1964-01-01T00:00:00Z（precision 9）; +1964-11-28T00:00:00Z（precision 11）｜P27 Q183｜P839 无

### Carle, Herman

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1906-1908`；外部规范档链接：无
- GND（lobid-gnd，查询 `Carle, Herman`，命中总数 3）：
  - 116452765｜Carlé, Walter｜生 1912-06-23｜卒 1996-09-12｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Geologe, Hochschullehrer
  - 1293206695｜Carle, Christine Rosine Katharine｜生 1841-07-28｜卒 1888-10-08｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
  - 120381060｜Ponselle, Rosa｜生 1897-01-22｜卒 1981-05-25｜geographicAreaCode USA <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-US>｜professionOrOccupation Sopranistin, Musikerin, Sängerin, Opernsängerin
- VIAF（查询 `local.personalNames all "Carle, Herman"`）：VIAF 已停，没查
- Wikidata（查询 `Herman Carle`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Cazenaud, Jules

- IMSLP 页：取到；生 `{{fl|white}}1857?`，卒 `{{fl|white}}1910`；外部规范档链接：无
- GND（lobid-gnd，查询 `Cazenaud, Jules`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Cazenaud, Jules"`）：VIAF 已停，没查
- Wikidata（查询 `Jules Cazenaud`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Cleveland, H.L.

- IMSLP 页：取到；生 ``，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Cleveland, H.L.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Cleveland, H.L."`）：VIAF 已停，没查
- Wikidata（查询 `H.L. Cleveland`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Coppock, William R.

- IMSLP 页：取到；生 `1805`，卒 `1863`；外部规范档链接：viaf.org http://viaf.org/en/viaf/38942571
- GND（lobid-gnd，查询 `Coppock, William R.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Coppock, William R."`）：VIAF 已停，没查
- Wikidata（查询 `William R. Coppock`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Cornudard, Zéphirin

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1889`；外部规范档链接：viaf.org http://viaf.org/en/viaf/103228975
- GND（lobid-gnd，查询 `Cornudard, Zéphirin`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Cornudard, Zéphirin"`）：VIAF 已停，没查
- Wikidata（查询 `Zéphirin Cornudard`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Delisle, Charles

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1860s`；外部规范档链接：无
- GND（lobid-gnd，查询 `Delisle, Charles`，命中总数 3）：
  - 118776754｜Karl V., Frankreich, König｜生 1338-01-21｜卒 1380-09-16｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation 无
  - 173927092｜Wynn, Thomas｜生 1975-04-08｜卒 ?｜geographicAreaCode Großbritannien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-GB>｜professionOrOccupation Romanist, Literaturwissenschaftler, Hochschullehrer
  - 1013978595｜Dezauche, Jean-Claude｜生 1745｜卒 1824｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Kartograf, Buchhändler, Kupferstecher, Verleger
- VIAF（查询 `local.personalNames all "Delisle, Charles"`）：VIAF 已停，没查
- Wikidata（查询 `Charles Delisle`，搜索结果 2 个，其中不是 P31 = Q5 的 0 个）：
  - Q89796738｜Charles F DeLisle｜researcher｜P569 无｜P570 无｜P27 无｜P839 无
  - Q96595424｜Charles Delisle｜French composer｜P569 无｜P570 无｜P27 Q142｜P839 无

### Dockstader, Lou H.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1902-1911`；外部规范档链接：id.loc.gov http://id.loc.gov/authorities/names/no2010027104.html; viaf.org http://viaf.org/en/viaf/107438338
- GND（lobid-gnd，查询 `Dockstader, Lou H.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Dockstader, Lou H."`）：VIAF 已停，没查
- Wikidata（查询 `Lou H. Dockstader`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Doyle, Alfred J.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1903-1923`；外部规范档链接：id.loc.gov http://id.loc.gov/authorities/names/n2011073925.html; viaf.org http://viaf.org/en/viaf/187198951
- GND（lobid-gnd，查询 `Doyle, Alfred J.`，命中总数 1）：
  - 130456632｜Doyle, Joseph J.｜生 ?｜卒 ?｜geographicAreaCode USA <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-US>｜professionOrOccupation Wirtschaftswissenschaftler
- VIAF（查询 `local.personalNames all "Doyle, Alfred J."`）：VIAF 已停，没查
- Wikidata（查询 `Alfred J. Doyle`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Dreyer, J.

- IMSLP 页：取到；生 `?`，卒 `{{fl}}1872`；外部规范档链接：无
- GND（lobid-gnd，查询 `Dreyer, J.`，命中总数 27）：
  - 1035834863｜Dreyer, Josias｜生 ?｜卒 1672｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Diakon
  - 1067957847｜Dreyer, J. H.｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
  - 1333270690｜Dreyer, Michael J.｜生 1994｜卒 ?｜geographicAreaCode Schweiz <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-CH>｜professionOrOccupation Maschinenbauingenieur
- VIAF（查询 `local.personalNames all "Dreyer, J."`）：VIAF 已停，没查
- Wikidata（查询 `J. Dreyer`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Gelinek, Johann Guido

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1807-1810`；外部规范档链接：rism https://opac.rism.info/search?id=pe50045039&Language=en
- GND（lobid-gnd，查询 `Gelinek, Johann Guido`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Gelinek, Johann Guido"`）：VIAF 已停，没查
- Wikidata（查询 `Johann Guido Gelinek`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Giers, Jean Joseph

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1851-1853`；外部规范档链接：无
- GND（lobid-gnd，查询 `Giers, Jean Joseph`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Giers, Jean Joseph"`）：VIAF 已停，没查
- Wikidata（查询 `Jean Joseph Giers`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Hall, Milton H.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1897-1906`；外部规范档链接：id.loc.gov http://id.loc.gov/authorities/names/n2017010710.html; viaf.org http://viaf.org/en/viaf/73148874656749622656
- GND（lobid-gnd，查询 `Hall, Milton H.`，命中总数 2）：
  - 1171541031｜Rymer, Hazel｜生 ?｜卒 ?｜geographicAreaCode Großbritannien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-GB>｜professionOrOccupation Vulkanologin
  - 170923681｜Herring, Horace｜生 ?｜卒 ?｜geographicAreaCode 无｜professionOrOccupation 无
- VIAF（查询 `local.personalNames all "Hall, Milton H."`）：VIAF 已停，没查
- Wikidata（查询 `Milton H. Hall`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Hauptmann, Otto

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1885`；外部规范档链接：无
- GND（lobid-gnd，查询 `Hauptmann, Otto`，命中总数 108）：
  - 1202468799｜Hauptmann, Peter｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Elektrotechniker, Hochschullehrer
  - 1073468674｜Hauptmann, Carl｜生 1853-02-01｜卒 1933-09-11｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Verleger, Schriftsteller
  - 1044911328｜Bergmüller-Hauptmann, Claudia｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Pädagogin
- VIAF（查询 `local.personalNames all "Hauptmann, Otto"`）：VIAF 已停，没查
- Wikidata（查询 `Otto Hauptmann`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Hoeven, Fritz

- IMSLP 页：取到；生 `1859`，卒 `1901-5-9`；外部规范档链接：无
- GND（lobid-gnd，查询 `Hoeven, Fritz`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Hoeven, Fritz"`）：VIAF 已停，没查
- Wikidata（查询 `Fritz Hoeven`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Izsépi, László

- IMSLP 页：取到；生 `1986-10-30`，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Izsépi, László`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Izsépi, László"`）：VIAF 已停，没查
- Wikidata（查询 `László Izsépi`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Judex, Johann Nepomuk

- IMSLP 页：取到；生 ``，卒 `after 1863`；外部规范档链接：viaf.org http://viaf.org/en/viaf/267152742937827732081; rism https://opac.rism.info/search?id=pe30103175&Language=en
- GND（lobid-gnd，查询 `Judex, Johann Nepomuk`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Judex, Johann Nepomuk"`）：VIAF 已停，没查
- Wikidata（查询 `Johann Nepomuk Judex`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Kellner, Winfried

- IMSLP 页：取到；生 `1974-4-24`，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Kellner, Winfried`，命中总数 1）：
  - 135335256｜Kellner, Winfried｜生 1974｜卒 ?｜geographicAreaCode Mexiko <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-MX>; Australien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XE-AU>｜professionOrOccupation Komponist, Gitarrist, Musiklehrer
- VIAF（查询 `local.personalNames all "Kellner, Winfried"`）：VIAF 已停，没查
- Wikidata（查询 `Winfried Kellner`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Killian, A. G.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `19th century`；外部规范档链接：viaf.org http://viaf.org/en/viaf/32165047770531190105; rism https://opac.rism.info/search?id=pe50049624&Language=en
- GND（lobid-gnd，查询 `Killian, A. G.`，命中总数 2）：
  - 118816365｜Strindberg, Kerstin｜生 1894｜卒 1956｜geographicAreaCode Schweden <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-SE>｜professionOrOccupation 无
  - 1296375196｜Vogelgesang, Otto｜生 1888-06-11｜卒 1965-06-06｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Verleger, Zahnarzt
- VIAF（查询 `local.personalNames all "Killian, A. G."`）：VIAF 已停，没查
- Wikidata（查询 `A. G. Killian`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Lertz, R.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1859-1866`；外部规范档链接：无
- GND（lobid-gnd，查询 `Lertz, R.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Lertz, R."`）：VIAF 已停，没查
- Wikidata（查询 `R. Lertz`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Liehmann, František

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1851-1869`；外部规范档链接：viaf.org http://viaf.org/en/viaf/33165047898231190377; rism https://opac.rism.info/search?id=pe50050089&Language=en
- GND（lobid-gnd，查询 `Liehmann, František`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Liehmann, František"`）：VIAF 已停，没查
- Wikidata（查询 `František Liehmann`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Lindemann, D.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `ca.1814`；外部规范档链接：viaf.org http://viaf.org/en/viaf/403152636188520052846
- GND（lobid-gnd，查询 `Lindemann, D.`，命中总数 1064）：
  - 1158698364｜Lindemann, D.｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Komponist
  - 117024449｜Lindemann, Ulrich D...｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
  - 1137429267｜Lindemann, David｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Mathematiker
- VIAF（查询 `local.personalNames all "Lindemann, D."`）：VIAF 已停，没查
- Wikidata（查询 `D. Lindemann`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Meinhardt, C.W.

- IMSLP 页：取到；生 ``，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Meinhardt, C.W.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Meinhardt, C.W."`）：VIAF 已停，没查
- Wikidata（查询 `C.W. Meinhardt`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Moreau, J.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1870`；外部规范档链接：无
- GND（lobid-gnd，查询 `Moreau, J.`，命中总数 29）：
  - 121945901｜Moreau, J. C.｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation Arzt
  - 1055092447｜Moreau, F. J.｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation 无
  - 1055375686｜Moreau, François J.｜生 1881｜卒 ?｜geographicAreaCode 无｜professionOrOccupation 无
- VIAF（查询 `local.personalNames all "Moreau, J."`）：VIAF 已停，没查
- Wikidata（查询 `J. Moreau`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Morley, Oscar

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1895-1910`；外部规范档链接：无
- GND（lobid-gnd，查询 `Morley, Oscar`，命中总数 1）：
  - 1382212003｜Morley, Oscar｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation Komponist
- VIAF（查询 `local.personalNames all "Morley, Oscar"`）：VIAF 已停，没查
- Wikidata（查询 `Oscar Morley`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Moulton, Victor

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1910-1940`；外部规范档链接：无
- GND（lobid-gnd，查询 `Moulton, Victor`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Moulton, Victor"`）：VIAF 已停，没查
- Wikidata（查询 `Victor Moulton`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Médor

- IMSLP 页：取到；生 `?`，卒 `?`，Flourished `1868`；外部规范档链接：无
- GND（lobid-gnd，查询 `Médor`，命中总数 1）：
  - 1037850777｜Medori, Josepha｜生 1827-09-12｜卒 1906-11-03｜geographicAreaCode Italien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-IT>; Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>; Belgien <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-BE>; Österreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-AT>｜professionOrOccupation Sängerin, Opernsängerin
- VIAF（查询 `local.personalNames all "Médor"`）：VIAF 已停，没查
- Wikidata（查询 `Médor`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Niemann, Georg

- IMSLP 页：取到；生 ``，卒 `?`，Flourished `1880-1889`；外部规范档链接：无
- GND（lobid-gnd，查询 `Niemann, Georg`，命中总数 23）：
  - 1329194683｜Niemann, Georg｜生 1893-01-19｜卒 1973-12-15｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>; Schweiz <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-CH>｜professionOrOccupation Schauspieler, Sänger
  - 1073356981｜Niemann, Georg｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
  - 1163357707｜Niemann, Georg｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation Komponist
- VIAF（查询 `local.personalNames all "Niemann, Georg"`）：VIAF 已停，没查
- Wikidata（查询 `Georg Niemann`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Pattison, John Nelson

- IMSLP 页：取到；生 `1844-10-22`，卒 `1905-7-27`；外部规范档链接：viaf.org http://viaf.org/en/viaf/63902638
- GND（lobid-gnd，查询 `Pattison, John Nelson`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Pattison, John Nelson"`）：VIAF 已停，没查
- Wikidata（查询 `John Nelson Pattison`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Pennington, S. B.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1907-1925`；外部规范档链接：无
- GND（lobid-gnd，查询 `Pennington, S. B.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Pennington, S. B."`）：VIAF 已停，没查
- Wikidata（查询 `S. B. Pennington`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Petrák, Jan

- IMSLP 页：取到；生 ``，卒 `ca.1871`；外部规范档链接：viaf.org http://viaf.org/en/viaf/121308064; rism https://opac.rism.info/search?id=pe30091723&Language=en
- GND（lobid-gnd，查询 `Petrák, Jan`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Petrák, Jan"`）：VIAF 已停，没查
- Wikidata（查询 `Jan Petrák`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Richter, Elsa

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1883`；外部规范档链接：viaf.org http://viaf.org/en/viaf/220546428
- GND（lobid-gnd，查询 `Richter, Elsa`，命中总数 6）：
  - 1018396853｜Richter, Elsa｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Komponistin
  - 1265891001｜Richter, Alfred｜生 1888-12-05｜卒 1971｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Klarinettist, Klarinettist
  - 12845685X｜Franck, Elsaba｜生 1585-10-14｜卒 1664-11-18｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation 无
- VIAF（查询 `local.personalNames all "Richter, Elsa"`）：VIAF 已停，没查
- Wikidata（查询 `Elsa Richter`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Rochard, Jules

- IMSLP 页：取到；生 ``，卒 `?`，Flourished `1863–1896`；外部规范档链接：无
- GND（lobid-gnd，查询 `Rochard, Jules`，命中总数 1）：
  - 11753367X｜Rochard, Jules Eugène｜生 1819｜卒 1896｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Arzt
- VIAF（查询 `local.personalNames all "Rochard, Jules"`）：VIAF 已停，没查
- Wikidata（查询 `Jules Rochard`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Rosaly

- IMSLP 页：取到；生 `fl. 1864`，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Rosaly`，命中总数 70）：
  - 1208340816｜Rosaly, Frank｜生 1974｜卒 ?｜geographicAreaCode USA <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-US>｜professionOrOccupation Schlagzeuger, Jazzmusiker, Komponist
  - 1295099535｜Puthucheary, Rosaly｜生 1936｜卒 ?｜geographicAreaCode Malaysia <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XB-MY>; Singapur <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XB-SG>｜professionOrOccupation Schriftstellerin, Lehrerin
  - 1025918991｜Casalegno Garduño, Rosaely｜生 1982｜卒 ?｜geographicAreaCode Mexiko <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-MX>｜professionOrOccupation Biologin
- VIAF（查询 `local.personalNames all "Rosaly"`）：VIAF 已停，没查
- Wikidata（查询 `Rosaly`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Roubaix, Edmond

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1912-1915`；外部规范档链接：无
- GND（lobid-gnd，查询 `Roubaix, Edmond`，命中总数 1）：
  - 1141610086｜Dierickx, Edmond｜生 1880｜卒 1952｜geographicAreaCode Frankreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-FR>｜professionOrOccupation Komponist, Organist
- VIAF（查询 `local.personalNames all "Roubaix, Edmond"`）：VIAF 已停，没查
- Wikidata（查询 `Edmond Roubaix`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Ruby, Burte C.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1901-1904`；外部规范档链接：无
- GND（lobid-gnd，查询 `Ruby, Burte C.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Ruby, Burte C."`）：VIAF 已停，没查
- Wikidata（查询 `Burte C. Ruby`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Sanson, Allan J.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1906-1907`；外部规范档链接：id.loc.gov http://id.loc.gov/authorities/names/no2014019039.html; viaf.org http://viaf.org/en/viaf/306387527
- GND（lobid-gnd，查询 `Sanson, Allan J.`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Sanson, Allan J."`）：VIAF 已停，没查
- Wikidata（查询 `Allan J. Sanson`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Schuster, Wenzel

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1880-1900`；外部规范档链接：无
- GND（lobid-gnd，查询 `Schuster, Wenzel`，命中总数 3）：
  - 1071073850｜Schuster, Wenzel｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation Komponist
  - 1124268057｜Schuster, Michael Wenzel｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Volkswirt
  - 119560038｜Bäuerle, Adolf｜生 1786-04-09｜卒 1859-09-20｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>; Schweiz <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-CH>; Österreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-AT>｜professionOrOccupation Schriftsteller, Herausgeber, Publizist, Redakteur, Dramatiker
- VIAF（查询 `local.personalNames all "Schuster, Wenzel"`）：VIAF 已停，没查
- Wikidata（查询 `Wenzel Schuster`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Sidorowitch, Constantin

- IMSLP 页：取到；生 `fl.1859`，卒 `fl.1877`；外部规范档链接：viaf.org http://viaf.org/en/viaf/87377497
- GND（lobid-gnd，查询 `Sidorowitch, Constantin`，命中总数 1）：
  - 1425032850｜Sidorowitch, Constantin de｜生 ?｜卒 ?｜geographicAreaCode Russland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-RU>｜professionOrOccupation Komponist, Diplomat
- VIAF（查询 `local.personalNames all "Sidorowitch, Constantin"`）：VIAF 已停，没查
- Wikidata（查询 `Constantin Sidorowitch`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Smithe, Townsend

- IMSLP 页：取到；生 `ca.1800`，卒 `ca.1880`；外部规范档链接：无
- GND（lobid-gnd，查询 `Smithe, Townsend`，命中总数 1）：
  - 105533436X｜Smithers, William Townsend｜生 ?｜卒 ?｜geographicAreaCode 无｜professionOrOccupation 无
- VIAF（查询 `local.personalNames all "Smithe, Townsend"`）：VIAF 已停，没查
- Wikidata（查询 `Townsend Smithe`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Stern, Bernhard

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1899-1907`；外部规范档链接：id.loc.gov http://id.loc.gov/authorities/names/n2017055494.html; viaf.org http://viaf.org/en/viaf/151696538
- GND（lobid-gnd，查询 `Stern, Bernhard`，命中总数 26）：
  - 107350896X｜Stern, Bernhard｜生 ?｜卒 1906-08-17｜geographicAreaCode Österreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-AT>｜professionOrOccupation 无
  - 117274216｜Stern, Bernhard｜生 ?｜卒 ?｜geographicAreaCode Deutschland <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-DE>｜professionOrOccupation Gynäkologe
  - 120460102X｜Stern, Johann Bernhard｜生 1653-12-31｜卒 1722-12-17｜geographicAreaCode Schweiz <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-CH>｜professionOrOccupation Ratsherr
- VIAF（查询 `local.personalNames all "Stern, Bernhard"`）：VIAF 已停，没查
- Wikidata（查询 `Bernhard Stern`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Strobl, Heinrich

- IMSLP 页：取到；生 `1840`，卒 `1885-4-24`；外部规范档链接：isni.org http://isni.org/isni/0000000409358981; viaf.org http://viaf.org/en/viaf/288350401; viaf.org https://viaf.org/viaf/302871482
- GND（lobid-gnd，查询 `Strobl, Heinrich`，命中总数 2）：
  - 127238530｜Ströbl, Heinrich Josef｜生 ?｜卒 ?｜geographicAreaCode Land unbekannt <https://d-nb.info/standards/vocab/gnd/geographic-area-code#ZZ>｜professionOrOccupation 无
  - 117319775｜Strobl, Joseph｜生 1843-08-06｜卒 1924-10-09｜geographicAreaCode Österreich <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XA-AT>｜professionOrOccupation Germanist, Linguist, Literaturwissenschaftler
- VIAF（查询 `local.personalNames all "Strobl, Heinrich"`）：VIAF 已停，没查
- Wikidata（查询 `Heinrich Strobl`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Taylor, Anna Belle

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1901`；外部规范档链接：无
- GND（lobid-gnd，查询 `Taylor, Anna Belle`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Taylor, Anna Belle"`）：VIAF 已停，没查
- Wikidata（查询 `Anna Belle Taylor`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Tyler, S. L.

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1871-1886`；外部规范档链接：无
- GND（lobid-gnd，查询 `Tyler, S. L.`，命中总数 1）：
  - 1055749322｜Tyler, S. Lyman｜生 1920｜卒 1998｜geographicAreaCode USA <https://d-nb.info/standards/vocab/gnd/geographic-area-code#XD-US>｜professionOrOccupation Historiker
- VIAF（查询 `local.personalNames all "Tyler, S. L."`）：VIAF 已停，没查
- Wikidata（查询 `S. L. Tyler`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Weide, P. H. van der

- IMSLP 页：取到；生 ``，卒 ``；外部规范档链接：无
- GND（lobid-gnd，查询 `Weide, P. H. van der`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Weide, P. H. van der"`）：VIAF 已停，没查
- Wikidata（查询 `P. H. van der Weide`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

### Welinsky, Alexandre

- IMSLP 页：取到；生 ``，卒 ``，Flourished `1850 ca.`；外部规范档链接：无
- GND（lobid-gnd，查询 `Welinsky, Alexandre`，命中总数 0）：无候选
- VIAF（查询 `local.personalNames all "Welinsky, Alexandre"`）：VIAF 已停，没查
- Wikidata（查询 `Alexandre Welinsky`，搜索结果 0 个，其中不是 P31 = Q5 的 0 个）：无候选

