# 跟着 IMSLP 作曲家页自己挂的规范档链接取记录（试探）

**服务于用途 A（会议报告的语料库偏差分析）。这是试探：只读、只列；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，开头和结尾各算一次 SHA-256，相同），也没有改任何现有数据文件；这里的数字暂时不进会议报告。只跟着 IMSLP 页上的链接取记录，不按名字查；不判断各来源的记录是不是同一个人（留给聊天里的 Claude）。**

- 脚本：bias_authority_links.py（SHA-256 前 8 位 10e3df44）；运行时间 2026-12-04 02:16:55（本机时间）。
- 上一轮文件（脚本开头断言）：bias_authority_probe.py f80547b6、out/bias_chapter/authority_probe.md 7ce6e0c1、out/bias_chapter/authority_probe/imslp.json 8dd7bb76。

## 数据来源说明

- **链接组**：上一轮（out/bias_chapter/authority_probe.md）无国籍组 50 个样本里，IMSLP 作曲家页的外部链接含 viaf.org、id.loc.gov、isni.org 或 rism 的人，从上一轮存盘的 out/bias_chapter/authority_probe/imslp.json 读（用上一轮的 parse_imslp），没有重新取 IMSLP。18 人：VIAF 17、id.loc.gov 5、RISM 5、ISNI 1（和预期相同，脚本断言）。IMSLP 页上写的生卒也来自上一轮的摘取（Born、Died、Flourished 字段，去掉维基标记，不推断）。
- **编号的取法**：VIAF 取链接里 /viaf/ 后面的数字；id.loc.gov 取 n 或 no 开头的编号；RISM 取 pe 后面的数字。ISNI 链接只列出，没有取 ISNI 记录（这次的来源里没有 ISNI）。
- **User-Agent**：前几轮 Wikidata 那个通用的研究用途字符串 `PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe)`，没有个人信息。
- **间隔**：任意两次请求之间至少 1.5 秒；Wikidata 查询服务那 1 次之前至少 5.0 秒。
- **出错规则**：收到 404、403、429、要求登录或 API key、不是 JSON，或连续两次出错，就停掉这个来源；出错的请求不自动重发；总数到 60 就全部停。VIAF 找地址时最多试 3 种写法，每种 1 次。

| 来源 | 请求数 | 成功（JSON） | 失败 | 第一次（UTC） | 最后一次（UTC） | 状态 |
|---|---|---|---|---|---|---|
| VIAF | 18 | 18 | 0 | 2026-11-22T10:13:29+00:00 | 2026-11-22T10:14:36+00:00 | 做完 |
| id.loc.gov（美国国会图书馆） | 5 | 5 | 0 | 2026-11-22T10:13:37+00:00 | 2026-11-22T10:14:45+00:00 | 做完 |
| Wikidata 查询服务 | 1 | 1 | 0 | 2026-11-22T10:15:02+00:00 | 2026-11-22T10:15:02+00:00 | 做完 |
| RISM Online | 5 | 5 | 0 | 2026-11-22T10:13:39+00:00 | 2026-11-22T10:14:56+00:00 | 做完 |

一共 29 次请求（上限 60），都在 2026-11-22。

各来源是什么、取数地址怎么写：

- **VIAF**（Virtual International Authority File，OCLC 维护，把各国图书馆的人名规范档聚成一个聚类）：GET `https://viaf.org/viaf/<编号>`，请求头 `Accept: application/json`（写法 A）。用户给的 OCLC 说明页 https://oclc.org/developer/api/oclc-apis/viaf/authority-cluster.en.html 和 www.oclc.org 下的同一路径在 2026-11-22 都是 HTTP 404；从上级页 https://www.oclc.org/developer/api/oclc-apis/viaf.en.html 找到现在的接口说明 https://developer.api.oclc.org/docs/viaf/openapi-external-prod.yaml（VIAF API 1.22.1）：`/viaf/{id}` 的 Accept 请求头必填，可选 application/json 等，security 里有空项（匿名可用）。这几次只取说明文档，不算在上面的请求数里。原定 3 种写法：A 上面这个；B 末尾加斜杠；C 改用 `Accept: application/ld+json`。A 第 1 次就返回 JSON，B、C 没有发。回应的键带命名空间前缀（ns1:），解析用上一轮的函数（不认前缀）。记下的字段：mainHeadings（主标目）、birthDate、deathDate、dateType、nationalityOfEntity（连同来源机构代码）、sources（来源机构代码和本地编号）、WKP（Wikidata）来源的 QID；另外照原样列出 countries、occupation、fieldOfActivity 三个字段（含义没有查 VIAF 文档核对，不算国籍字段）。
- **id.loc.gov**（美国国会图书馆的规范档，LC Name Authority File）：GET `https://id.loc.gov/authorities/names/<编号>.json`，返回 JSON-LD（MADS/RDF 和 RWO 节点）。记下 authoritativeLabel（权威标目）；权威节点和 RWO 节点上名字里带 Date 的属性（birthDate、deathDate 之类）算生卒，带 Locale、Place、Country、Residence、Address 的算国家或地点字段，fieldOfActivity、occupation 照原样记；hasSource（引用的出处）也列出。这些属性大致对应 MARC 046、370、372、374、670，没有逐字段核对。
- **Wikidata 查询服务**：GET `https://query.wikidata.org/sparql`（`format=json`，`Accept: application/sparql-results+json`），只发 1 次。查 P214（VIAF ID）等于链接组任一 VIAF 编号（18 个，含两个已废弃的编号）的条目，加上 VIAF 聚类里 WKP 来源的 QID；返回 QID、英文标签、P569、P570、P27（QID 和英文标签）、P839。不按名字搜。P569、P570 用 wdt: 简单值，没有取精度（例如 1840-01-01 可能只是年份精度）。查询原文见附录 C。
- **RISM Online**（国际音乐资料目录的人物记录）：GET `https://rism.online/people/<编号>`，请求头 `Accept: application/ld+json`。记下 label（名字）、biographicalDetails 的各项（Life dates、Other life dates、Profession or function 等，取英文标签）、relationships 里指向 rism:Place 的项（地点字段），externalAuthorities 照列。

## 1. 链接组 18 人（不联网，读上一轮存盘）

| # | 上一轮样本号 | key | IMSLP 页上的生卒 | 外部链接原文 | 取出的编号 |
|---|---|---|---|---|---|
| 1 | 4 | Beck, Louis | Born ? / Died ? / Flourished 1850 | viaf.org: http://viaf.org/en/viaf/12146822215807381640 | VIAF 12146822215807381640 |
| 2 | 9 | Coppock, William R. | Born 1805 / Died 1863 | viaf.org: http://viaf.org/en/viaf/38942571 | VIAF 38942571 |
| 3 | 10 | Cornudard, Zéphirin | Born ? / Died ? / Flourished 1889 | viaf.org: http://viaf.org/en/viaf/103228975 | VIAF 103228975 |
| 4 | 12 | Dockstader, Lou H. | Born ? / Died ? / Flourished 1902-1911 | id.loc.gov: http://id.loc.gov/authorities/names/no2010027104.html<br>viaf.org: http://viaf.org/en/viaf/107438338 | VIAF 107438338; LCCN no2010027104 |
| 5 | 13 | Doyle, Alfred J. | Born ? / Died ? / Flourished 1903-1923 | id.loc.gov: http://id.loc.gov/authorities/names/n2011073925.html<br>viaf.org: http://viaf.org/en/viaf/187198951 | VIAF 187198951; LCCN n2011073925 |
| 6 | 15 | Gelinek, Johann Guido | Born ? / Died ? / Flourished 1807-1810 | rism: https://opac.rism.info/search?id=pe50045039&Language=en | RISM 50045039 |
| 7 | 17 | Hall, Milton H. | Born ? / Died ? / Flourished 1897-1906 | id.loc.gov: http://id.loc.gov/authorities/names/n2017010710.html<br>viaf.org: http://viaf.org/en/viaf/73148874656749622656 | VIAF 73148874656749622656; LCCN n2017010710 |
| 8 | 21 | Judex, Johann Nepomuk | Born ? / Died after 1863 | viaf.org: http://viaf.org/en/viaf/267152742937827732081<br>rism: https://opac.rism.info/search?id=pe30103175&Language=en | VIAF 267152742937827732081; RISM 30103175 |
| 9 | 23 | Killian, A. G. | Born ? / Died ? / Flourished 19th century | viaf.org: http://viaf.org/en/viaf/32165047770531190105<br>rism: https://opac.rism.info/search?id=pe50049624&Language=en | VIAF 32165047770531190105; RISM 50049624 |
| 10 | 25 | Liehmann, František | Born ? / Died ? / Flourished 1851-1869 | viaf.org: http://viaf.org/en/viaf/33165047898231190377<br>rism: https://opac.rism.info/search?id=pe50050089&Language=en | VIAF 33165047898231190377; RISM 50050089 |
| 11 | 26 | Lindemann, D. | Born ? / Died ? / Flourished ca.1814 | viaf.org: http://viaf.org/en/viaf/403152636188520052846 | VIAF 403152636188520052846 |
| 12 | 33 | Pattison, John Nelson | Born 1844-10-22 / Died 1905-7-27 | viaf.org: http://viaf.org/en/viaf/63902638 | VIAF 63902638 |
| 13 | 35 | Petrák, Jan | Born ? / Died ca.1871 | viaf.org: http://viaf.org/en/viaf/121308064<br>rism: https://opac.rism.info/search?id=pe30091723&Language=en | VIAF 121308064; RISM 30091723 |
| 14 | 36 | Richter, Elsa | Born ? / Died ? / Flourished 1883 | viaf.org: http://viaf.org/en/viaf/220546428 | VIAF 220546428 |
| 15 | 41 | Sanson, Allan J. | Born ? / Died ? / Flourished 1906-1907 | id.loc.gov: http://id.loc.gov/authorities/names/no2014019039.html<br>viaf.org: http://viaf.org/en/viaf/306387527 | VIAF 306387527; LCCN no2014019039 |
| 16 | 43 | Sidorowitch, Constantin | Born fl.1859 / Died fl.1877 | viaf.org: http://viaf.org/en/viaf/87377497 | VIAF 87377497 |
| 17 | 45 | Stern, Bernhard | Born ? / Died ? / Flourished 1899-1907 | id.loc.gov: http://id.loc.gov/authorities/names/n2017055494.html<br>viaf.org: http://viaf.org/en/viaf/151696538 | VIAF 151696538; LCCN n2017055494 |
| 18 | 46 | Strobl, Heinrich | Born 1840 / Died 1885-4-24 | isni.org: http://isni.org/isni/0000000409358981<br>viaf.org: http://viaf.org/en/viaf/288350401<br>viaf.org: https://viaf.org/viaf/302871482 | VIAF 288350401; VIAF 302871482; ISNI 0000000409358981 |

## 2. 18 人逐行（照原样记，不判断是不是同一个人）

每格写法：VIAF 是"编号 / 生卒 / nationalityOfEntity / 来源机构"；id.loc.gov 是"编号 / 生卒字段 / 国家或地点字段"；Wikidata 是"QID（怎么对上的）/ P569、P570 / P27"；RISM 是"编号 / 生卒 / 地点字段"。"无"指记录里没有这个字段。VIAF 的 birthDate、deathDate 照原样写，0 也照写。

| # | key | IMSLP 页上的生卒 | VIAF | id.loc.gov | Wikidata | RISM |
|---|---|---|---|---|---|---|
| 1 | Beck, Louis | Born ? / Died ? / Flourished 1850 | 12146822215807381640 / birthDate 1850，deathDate 1850，dateType flourished / nationalityOfEntity：XX [BNF] / 来源机构：BNF\|16314754; ISNI\|0000000459538542 | （没有链接） | （没有对上的条目） | （没有链接） |
| 2 | Coppock, William R. | Born 1805 / Died 1863 | 38942571 / birthDate 1805，deathDate 1863，dateType lived / nationalityOfEntity：American (US) [NYNYRILM] / 来源机构：LC\|no 92014588; ISNI\|000000004370325X; B2Q\|0000312083; CAOONL\|ncf10827527; NYNYRILM\|196616 | （没有链接） | （没有对上的条目） | （没有链接） |
| 3 | Cornudard, Zéphirin | Born ? / Died ? / Flourished 1889 | 103228975 / birthDate 1850，deathDate 1850，dateType flourished / nationalityOfEntity：FR [ISNI, BNF] / 来源机构：ISNI\|0000000073495578; BNF\|16162650 | （没有链接） | （没有对上的条目） | （没有链接） |
| 4 | Dockstader, Lou H. | Born ? / Died ? / Flourished 1902-1911 | 107438338 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：LC\|no2010027104; ISNI\|000000007703084X | no2010027104 / 无 / 无 | （没有对上的条目） | （没有链接） |
| 5 | Doyle, Alfred J. | Born ? / Died ? / Flourished 1903-1923 | 187198951 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：ISNI\|0000000416078654; LC\|n 2011073925 | n2011073925 / 无 / 无 | （没有对上的条目） | （没有链接） |
| 6 | Gelinek, Johann Guido | Born ? / Died ? / Flourished 1807-1810 | （没有链接） | （没有链接） | （没有 VIAF 编号可查） | 50045039 / Life dates 18/19，Other life dates fl. 1807-1810 / 无 |
| 7 | Hall, Milton H. | Born ? / Died ? / Flourished 1897-1906 | 73148874656749622656 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：LC\|n 2017010710 | n2017010710 / 无 / 无 | （没有对上的条目） | （没有链接） |
| 8 | Judex, Johann Nepomuk | Born ? / Died after 1863 | 267152742937827732081 / 已废弃记录（abandoned_viaf_record，redirect），跳转到 177174410877108501596（没有取） | （没有链接） | （没有对上的条目） | 30103175 / Life dates 1863+ / 无 |
| 9 | Killian, A. G. | Born ? / Died ? / Flourished 19th century | 32165047770531190105 / 已废弃记录（abandoned_viaf_record，scavenged，下面是里面保留的聚类内容）/ birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：DE663\|pe50049624 | （没有链接） | （没有对上的条目） | 50049624 / Life dates 无 / 无 |
| 10 | Liehmann, František | Born ? / Died ? / Flourished 1851-1869 | 33165047898231190377 / 已废弃记录（abandoned_viaf_record，scavenged，下面是里面保留的聚类内容）/ birthDate 1800，deathDate 0，dateType flourished / nationalityOfEntity：无 / 来源机构：DE663\|pe50050089 | （没有链接） | （没有对上的条目） | 50050089 / Life dates 19.sc，Other life dates fl. 1851-1869 / Place active: Praha, Česká republika（rism:Place） |
| 11 | Lindemann, D. | Born ? / Died ? / Flourished ca.1814 | 403152636188520052846 / birthDate 1750，deathDate 1751，dateType flourished / nationalityOfEntity：DE [DNB] / 来源机构：DNB\|1158698364 | （没有链接） | （没有对上的条目） | （没有链接） |
| 12 | Pattison, John Nelson | Born 1844-10-22 / Died 1905-7-27 | 63902638 / birthDate 1845，deathDate 1905，dateType lived / nationalityOfEntity：无 / 来源机构：B2Q\|0000460034; CAOONL\|ncf10907236; RERO\|A003675156; LC\|nr 95047274; ISNI\|0000000049762015; BIBSYS\|1663831672558 | （没有链接） | （没有对上的条目） | （没有链接） |
| 13 | Petrák, Jan | Born ? / Died ca.1871 | 121308064 / birthDate 0，deathDate 1871，dateType lived / nationalityOfEntity：无 / 来源机构：WKP\|Q112428403; NKC\|mzk2010576127 | （没有链接） | Q112428403（P214 = 121308064；VIAF 聚类里的 WKP）/ P569 无，P570 1871-01-01T00:00:00Z / P27 无 | 30091723 / Life dates 1871+ / 无 |
| 14 | Richter, Elsa | Born ? / Died ? / Flourished 1883 | 220546428 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：DE633\|pe30015245 | （没有链接） | （没有对上的条目） | （没有链接） |
| 15 | Sanson, Allan J. | Born ? / Died ? / Flourished 1906-1907 | 306387527 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：LC\|no2014019039 | no2014019039 / 无 / 无 | （没有对上的条目） | （没有链接） |
| 16 | Sidorowitch, Constantin | Born fl.1859 / Died fl.1877 | 87377497 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：RU [NUKAT, LIH]; Polska [PLWABN]; PL [PLWABN] / 来源机构：LC\|no2015152121; NUKAT\|n 2026015692; LNB\|LNC10-000042965; BNE\|981060791088708606; PLWABN\|9810533352205606; LIH\|LNB:BB_e_K;=BK; ISNI\|0000000060881154 | （没有链接） | （没有对上的条目） | （没有链接） |
| 17 | Stern, Bernhard | Born ? / Died ? / Flourished 1899-1907 | 151696538 / birthDate 0，deathDate 0，dateType lived / nationalityOfEntity：无 / 来源机构：J9U\|987007379081705171; LC\|n 2017055494 | n2017055494 / 无 / 无 | （没有对上的条目） | （没有链接） |
| 18 | Strobl, Heinrich | Born 1840 / Died 1885-4-24 | 288350401 / 已废弃记录（abandoned_viaf_record，redirect），跳转到 302871482（已取到）<br>302871482 / birthDate 1840，deathDate 1885-04-24，dateType lived / nationalityOfEntity：XX [BNF]; PT [PTBNP]; DE [DNB]; Austro-Węgry [PLWABN]; AT [PLWABN] / 来源机构：NKC\|mzk2012732696; ISNI\|0000000409358981; NUKAT\|n 2019020030; PLWABN\|9810545043005606; BIBSYS\|1581514962819; RERO\|A022282247; WKP\|Q109877321; BNF\|16430196; DE633\|pe30008413; SUDOC\|270257810; BNE\|981060851712308606; DNB\|1329680960; DE633\|people30008413; PTBNP\|1983061 | （没有链接） | Q109877321（P214 = 302871482；VIAF 聚类里的 WKP）/ P569 1840-01-01T00:00:00Z，P570 1885-04-24T00:00:00Z / P27 无 | （没有链接） |

## 3. 汇总

| 来源 | 有链接的人 | 取到记录的人 | 其中带国籍、国家或地点字段的人 | 说明 |
|---|---|---|---|---|
| VIAF | 17 | 14 | 6 | 取到 = 至少一个编号返回现行聚类（只返回已废弃记录的不算；只有 scavenged 废弃记录的 2 人，只有 redirect 废弃记录、跳转目标没取的 1 人）；字段 = 现行聚类的 nationalityOfEntity 非空（scavenged 内容里带这个字段的 0 条）；其中只有 XX 的 1 人（XX 照原样记，含义没有核对） |
| id.loc.gov | 5 | 5 | 0 | 字段 = 名字里带 Locale、Place、Country、Residence、Address 的属性 |
| Wikidata 查询服务 | 17 | 2 | 0 | 有链接的人 = 有 VIAF 编号可查的人；取到 = 查询返回了对上的条目；字段 = P27 |
| RISM Online | 5 | 5 | 1 | 字段 = relationships 里指向 rism:Place 的项（例如 Place active） |

- 18 人里至少一个来源带国籍或国家字段（VIAF nationalityOfEntity、id.loc.gov 国家或地点字段、Wikidata P27）：**6** 人；不算只有 XX 的：5 人；再算上 RISM 的地点字段：7 人。
- 这些字段来自各机构的编目，记的可能是国籍、出版国、活动地，这里没有区分，也没有和 IMSLP、MB 的标签对照。

## 4. 停掉的来源和其他情况

- 没有停掉的来源；所有请求都是 HTTP 200、JSON。
- VIAF 267152742937827732081（Judex, Johann Nepomuk）返回的是已废弃记录（abandoned_viaf_record），写着跳转到 177174410877108501596。跳转目标不在 IMSLP 页上，这次没有取（只按页上的编号各取一次）。
- VIAF 288350401（Strobl, Heinrich）返回的是已废弃记录（abandoned_viaf_record），写着跳转到 302871482。这个编号就是同一页上的另一个 VIAF 编号，已经取到。
- VIAF 32165047770531190105（Killian, A. G.）返回的也是已废弃记录（abandoned_viaf_record），但没有跳转，里面是 scavenged 的旧聚类内容；第 2 节照列这些内容，汇总里不算"取到记录"。
- VIAF 33165047898231190377（Liehmann, František）返回的也是已废弃记录（abandoned_viaf_record），但没有跳转，里面是 scavenged 的旧聚类内容；第 2 节照列这些内容，汇总里不算"取到记录"。
- OCLC 说明页的旧地址 404，见上面"数据来源说明"。

## 附录 A. 各来源记录的其他字段（照原样）

### 1. Beck, Louis

- VIAF 12146822215807381640：mainHeadings Beck, Louis compositeur; Beck, Louis 18..-18.. compositeur｜countries FR [BNF]｜occupation 无｜fieldOfActivity 无｜WKP 无

### 2. Coppock, William R.

- VIAF 38942571：mainHeadings Coppock, W.R. (William R.), 1805-1863; Coppock, W.R.; Coppock, William R.｜countries US [LC]｜occupation music teacher [NYNYRILM]; composer [NYNYRILM]｜fieldOfActivity 无｜WKP 无

### 3. Cornudard, Zéphirin

- VIAF 103228975：mainHeadings Cornudard, Zéphirin 18..-18..? compositeur｜countries FR [BNF]｜occupation 无｜fieldOfActivity 无｜WKP 无

### 4. Dockstader, Lou H.

- VIAF 107438338：mainHeadings Dockstader, Lou H.｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无
- id.loc.gov no2010027104：authoritativeLabel Dockstader, Lou H.｜fieldOfActivity 无｜occupation 无｜hasSource found His The cable, c1903: caption (Lou H. Dockstader)

### 5. Doyle, Alfred J.

- VIAF 187198951：mainHeadings Doyle, Alfred J.｜countries US [LC]｜occupation 无｜fieldOfActivity 无｜WKP 无
- id.loc.gov n2011073925：authoritativeLabel Doyle, Alfred J.｜fieldOfActivity 无｜occupation 无｜hasSource found What a wonderful love that will be, 1914 (Alfred J. Doyle)

### 6. Gelinek, Johann Guido

- RISM 50045039：label Gelinek, Johann Guido (18/19)｜Authentication code: differentiated; Life dates: 18/19; Other life dates: fl. 1807-1810; Gender: Male; Profession or function: Composer; RISM ID number: people/50045039｜externalAuthorities 无

### 7. Hall, Milton H.

- VIAF 73148874656749622656：mainHeadings Hall, Milt. H.｜countries US [LC]｜occupation 无｜fieldOfActivity music composition [LC]｜WKP 无
- id.loc.gov n2017010710：authoritativeLabel Hall, Milt. H.｜fieldOfActivity Composition (Music)｜occupation 无｜hasSource found Cotton blossoms, 1898: caption (Milt. H. Hall)

### 8. Judex, Johann Nepomuk

- VIAF 267152742937827732081：已废弃记录，跳转到 177174410877108501596
- RISM 30103175：label Judex, Johann Nepomuk (1863+)｜Authentication code: differentiated; Life dates: 1863+; Gender: Male; Profession or function: Arranger; Composer; Military man; RISM ID number: people/30103175｜externalAuthorities Istituto Centrale per il Catalogo Unico: MUSV077091

### 9. Killian, A. G.

- VIAF 32165047770531190105：mainHeadings Killian, A. G.｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无
- RISM 50049624：label Killian, A. G.｜Authentication code: differentiated; Gender: unknown; Profession or function: Composer; RISM ID number: people/50049624｜externalAuthorities 无

### 10. Liehmann, František

- VIAF 33165047898231190377：mainHeadings Liehmann, František 19.sc｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无
- RISM 50050089：label Liehmann, František (19.sc)｜Authentication code: differentiated; Life dates: 19.sc; Other life dates: fl. 1851-1869; Gender: Male; Profession or function: Composer; Kapellmeister; Regens chori; RISM ID number: people/50050089｜externalAuthorities 无

### 11. Lindemann, D.

- VIAF 403152636188520052846：mainHeadings Lindemann, D. ca. Ende 18.-Anfang 19. Jh.｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无

### 12. Pattison, John Nelson

- VIAF 63902638：mainHeadings Pattison, J.N. (John Nelson), 1845-1905; Pattison, J.N.; Pattison, John Nelson 1845-1905｜countries US [LC]; FR [CAOONL, B2Q]; CA [CAOONL, B2Q]｜occupation 无｜fieldOfActivity 无｜WKP 无

### 13. Petrák, Jan

- VIAF 121308064：mainHeadings Petrák, Jan, -asi 1871; Jan Petrák Zemřel ca 1871 v Brăila. Hudebník, hudební skladatel, autor klavírních polek, byl činný v Praze v padesátých letech 19. století.｜countries CZ [NKC]｜occupation 无｜fieldOfActivity 无｜WKP Q112428403
- RISM 30091723：label Petrák, Jan (1871+)｜Authentication code: differentiated; Life dates: 1871+; Gender: Male; Profession or function: Composer; RISM ID number: people/30091723｜externalAuthorities 无
- Wikidata Q112428403：英文标签 Jan Petrák｜P214 121308064｜P839 无

### 14. Richter, Elsa

- VIAF 220546428：mainHeadings Richter, Elsa｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无

### 15. Sanson, Allan J.

- VIAF 306387527：mainHeadings Sanson, Allan J.｜countries 无｜occupation 无｜fieldOfActivity 无｜WKP 无
- id.loc.gov no2014019039：authoritativeLabel Sanson, Allan J.｜fieldOfActivity 无｜occupation 无｜hasSource found Sanson, Allan J. Cupid's serenade, c1907: title page (by Allan J. Sanson)

### 16. Sidorowitch, Constantin

- VIAF 87377497：mainHeadings Сидорович, Константин; Sidorowicz, Konstanty; Sidorowitch, Constantin von｜countries ES [PLWABN, BNE]; PL [PLWABN, NUKAT]; RU [PLWABN]｜occupation kompozytorzy polscy [PLWABN]; kompozytorzy [NUKAT]｜fieldOfActivity muzyka polska [PLWABN]｜WKP 无

### 17. Stern, Bernhard

- VIAF 151696538：mainHeadings Stern, Bernhard｜countries US [LC]｜occupation composers [J9U, LC]｜fieldOfActivity music [J9U, LC]｜WKP 无
- id.loc.gov n2017055494：authoritativeLabel Stern, Bernhard｜fieldOfActivity Music｜occupation Composers｜hasSource found Eclipse, 1898: t.p. (Bernhard Stern); found Stern, B. Aunt Phoebe's jubilee, c1899: caption (Bernhard Stern)

### 18. Strobl, Heinrich

- VIAF 288350401：已废弃记录，跳转到 302871482
- VIAF 302871482：mainHeadings Strobl, Heinrich, 1840-1885; Strobl, H.; Strobl, Heinrich｜countries FR [BNE, BNF]; PT [PTBNP]; PL [NUKAT]; NO [BIBSYS]; HU [BNF]｜occupation kompozytorzy austriaccy [PLWABN]; kompozytorzy [NUKAT]; dyrygenci austriaccy [PLWABN]｜fieldOfActivity muzyka austriacka [PLWABN]; muzyka [NUKAT]｜WKP Q109877321
- Wikidata Q109877321：英文标签 Heinrich Strobl｜P214 302871482｜P839 Category:Strobl,_Heinrich

## 附录 B. 字段检查

- id.loc.gov 5 条回应的整张图里，名字带 Locale、Place、Country、Residence、Address 的属性：无；带 Date 的（不算 recordChangeDate、createdDate）：无。
- Wikidata 查询返回 2 个条目：Q109877321 Heinrich Strobl; Q112428403 Jan Petrák。

## 附录 C. Wikidata 查询原文

```sparql
SELECT ?item ?itemLabel ?matchedViaf ?p214 ?birth ?death ?cit ?citLabel ?p839 WHERE {
  { VALUES ?matchedViaf { "12146822215807381640" "38942571" "103228975" "107438338" "187198951" "73148874656749622656" "267152742937827732081" "32165047770531190105" "33165047898231190377" "403152636188520052846" "63902638" "121308064" "220546428" "306387527" "87377497" "151696538" "288350401" "302871482" } ?item wdt:P214 ?matchedViaf . }
  UNION
  { VALUES ?item { wd:Q109877321 wd:Q112428403 } }
  OPTIONAL { ?item wdt:P214 ?p214 . }
  OPTIONAL { ?item wdt:P569 ?birth . }
  OPTIONAL { ?item wdt:P570 ?death . }
  OPTIONAL { ?item wdt:P27 ?cit . }
  OPTIONAL { ?item wdt:P839 ?p839 . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
```

冻结文件指纹（开头和结尾相同）：validation/stage1_r3_review.csv 0873bc2d、out/stage1_composer/composer_map_imslp_r3.csv 9156533d、out/stage1_composer/composer_map_giantmidi_r3.csv f7c38c42、out/stage1_composer/composer_map_manual_checked_r3.csv 2506ccd9、out/stage3_composer_r3/composer_master.csv 1c9c6b27、out/stage3_composer_r3/composer_master_report.md 5207274a、out/stage3_composer_r3/composer_not_in_master.csv e5e05e5f、out/bias_chapter/nationality_comparison_r3.md 18d59edb、out/bias_chapter/era_comparison.md 6cb0cce1、validation/manual_checked_vs_mb_review_r3.csv 15d13127、stage1_r3_review.py 8ee53f4b、stage3_composer_master_r3.py 520108a3、bias_nationality_comparison_r3.py 75c73588、bias_era_comparison.py bfe989fe。
