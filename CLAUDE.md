# CLAUDE.md：语料库元数据对齐到 MusicBrainz（交接文件）

**目录改名说明（2026-11-14）**：archive/ 在 2026-11-14 之前叫 V1/。archive/ 里旧备份中的 CLAUDE.md 仍然写着 V1/，读的时候换成 archive/。同一天 out/ 也按阶段分了子文件夹，旧备份里写在 out/ 下的文件现在在 out/stage1_composer/、out/stage2_work/ 或 archive/legacy/ 里（见第 4 节）。

这份文件是从一段很长的聊天里整理出来的交接材料。新会话里的你没有那段聊天的记忆，请先完整读完这份文件，再列出项目目录核对现状，然后再动手。文中用三种标记区分可信度：
- [已核对]：直接在用户的原始文件上统计出来的，或由用户的运行结果得到。
- [报告]：来自用户提供的 composer_report.md，我没有在数据库里复核。
- [未核对]：推测或别处听来的，使用前必须自己验证。

---

## 0. 冻结：论文用的最终数据（现行：2026-11-30 冻结，commit 09e9690，archive/frozen_2026-11-30/，186 个文件；2026-11-30 来源普查之后的完整冻结集是 archive/frozen_2026-11-30_full/（233 个文件，含 results/ 全部表和图、文档和 validation/en/），见本节末尾'Source audit of judgement labels'；2026-11-30 第二轮文档修改之后的冻结集是 archive/frozen_2026-11-30_v2/（333 个文件），第三轮之后是 archive/frozen_2026-11-30_v3/，第四轮之后是 archive/frozen_2026-11-30_v4/，table 7 补来源之后是 archive/frozen_2026-11-30_v5/，作者决定和第二轮核对之后是 archive/frozen_2026-11-30_v6/，地名归属之后是 archive/frozen_2026-11-30_v7/，第四轮和 Wesly 撤销之后是 archive/frozen_2026-12-01_v8/，分来源呈现和 release/ 之后是 archive/frozen_2026-12-01_v9/，汇报前收尾之后是 archive/frozen_2026-12-01_v10/，英文副本依据写法之后是 archive/frozen_2026-12-01_v11/，README 说明更新之后是 archive/frozen_2026-12-01_v12/，现行状态说法和 IMSLP 分类口径之后是 archive/frozen_2026-12-01_v13/，名单改名之后是 archive/frozen_2026-12-02_v14/，名单说明和出处之后是 archive/frozen_2026-12-02_v15/，图的名单名和讲稿出处之后是 archive/frozen_2026-12-02_v16/，v16 遗留问题之后是 archive/frozen_2026-12-03_v17/，v17 遗留问题之后是 archive/frozen_2026-12-03_v18/，v18 遗留问题和脚本索引之后是 archive/frozen_2026-12-03_v19/，v19 遗留问题之后是 archive/frozen_2026-12-03_v20/，v20 遗留问题之后是 archive/frozen_2026-12-03_v21/，Morgan 来源的原始出版物之后是 archive/frozen_2026-12-03_v22/，同一条的词条和页码之后是 archive/frozen_2026-12-03_v23/，Lazare 网页和 Morgan 页码的作者核对之后是 archive/frozen_2026-12-04_v24/，Lazare 改为 error 和对外数字检查之后是 archive/frozen_2026-12-04_v25/，下游重跑和 Lazare 理由末句删除之后是 archive/frozen_2026-12-04_v26/，Wesly 撤销后的漏改和 confidence 定义之后是 archive/frozen_2026-12-04_v27/，对外数字逐个追源之后是 archive/frozen_2026-12-04_v28/，核对规模和现状说法之后是 archive/frozen_2026-12-04_v29/，几处文字统一之后是 archive/frozen_2026-12-04_v30/，MAESTRO 作品层进 release/ 之后是 archive/frozen_2026-12-06_v31/，v31 新文字的措辞之后是 archive/frozen_2026-12-06_v32/，work_alignment README 的 counts 措辞之后是 archive/frozen_2026-12-06_v33/，README 改写之后是 archive/frozen_2026-12-06_v34/，PROJECT_RECORD 链接和 AI 说明之后是 archive/frozen_2026-12-06_v35/，对外文件换成新提交号之后是 archive/frozen_2026-12-07_v36/，日期写法统一之后是 archive/frozen_2026-12-07_v37/，出生年表进 results/ 之后是 archive/frozen_2026-12-07_v38/（现行参照），见本节末尾'Docs round v2'、'Docs round v3'、'Docs round v4'、'Table 7 sources (v5)'、'Table 7 sources, second round (v6)'、'Table 7 sources, third round: places (v7)'、'Table 7 fourth round and the Wesly reversal (v8)'、'Nationality by source and release/ (v9)'、'Final wording before the presentation (v10)'、'Basis labels in the English copies (v11)'、'README texts brought up to date (v12)'、'Current frozen state and the IMSLP category count (v13)'、'List names (v14)'、'List names and sources (v15)'、'Figures and talk references (v16)'、'Open points of v16 (v17)'、'Open points of v17 (v18)'、'Open points of v18, table 11 and the script index (v19)'、'Open points of v19 (v20)'、'Open points of v20 (v21)'、'The book behind the Wikisource page (v22)'、'Morgan entry and page number (v23)'、'Lazare page and Morgan page number checked (v24)'、'Lazare changed to error, outward numbers check (v25)'、'Downstream reruns and Lazare wording (v26)'、'Wesly leftovers and confidence (v27)'、'Number trace of the outward texts (v28)'、'Check statements and current status (v29)'、'Wording of four places (v30)'、'MAESTRO work alignment in release/ (v31)'、'Wording of the v31 additions (v32)'、'Counts in the work_alignment README (v33)'、'README rewritten for a general audience (v34)'、'Links of PROJECT_RECORD and the AI sentence (v35)'、'New commit ids in the outward files (v36)'、'Dates written as YYYY-MM-DD (v37)'和'Birth-year tables in results/ (v38)'；见本节末尾'Frozen sets of 2026-11-29 and 2026-11-30'。下面 2026-11-27 的 23 个文件表是那一次冻结的记录）

**以后论文里的数字以下面这些文件为准；改其中任何一个（包括重跑写它们的脚本）都要先问用户。** 下一步是写稿。

**规则（2026-11-26 加）：数字或指纹变了，要在 CLAUDE.md 全文搜旧值，讲现状的地方全部更新。**

**提交号改写过（2026-12-07）：** 用 git filter-repo 删掉了提交说明里的 Claude 署名行，736bea6 及以后的 58 个提交换了新号。这些对外文件里的提交号已换成新号（2026-12-07：README.md、CLAUDE.md、docs/、make_release.py、out/checks/check_supervisor_summary_numbers.py，以及由它们生成的 release/；本文件里记改写历史的那一小节和这一句有意保留旧号）；archive/、out/ 等较早的文件仍是旧号，对照见 docs/commit_map_2026-12-06.csv（旧号、新号、日期、标题）。

**给外人看的英文方法说明在 docs/METHODS.md（2026-11-26 新建，同日按用户要求改过一轮）。**

来历：用户 2026-11-20 在复核修正表加 70 行 reject 后第一次冻结（archive/frozen_2026-11-20/，保留不动）。2026-11-21 用户决定再加 10 行 reject：先用存盘的 Wikidata 结果做出生年核对（out/bias_chapter/wikidata_birthcheck.md 第 3.1 节），再由聊天里的 Claude 上 IMSLP 逐个查证，确认 7 位 MB 作曲家配错（IMSLP 3 个 key、复现表 7 个 key）；重跑阶段 3、国籍对比、年代对比后重新冻结。（2026-11-30 更正：其中 Émile Wesly 是按生卒年不同判的，作者 2026-11-30 认定是同一个人，两条 reject 撤销，现在剩 6 位、8 个 key；见本节末尾'Table 7 fourth round and the Wesly reversal (v8)'。）

副本在 archive/frozen_2026-11-21/（14 个文件平放，和项目里的原文件逐个 cmp 一致）。

**2026-11-25 重新冻结：** 这次只改了分类表 validation/manual_checked_vs_mb_review_r3.csv、国籍对比脚本 bias_nationality_comparison_r3.py 和国籍对比报告 out/bias_chapter/nationality_comparison_r3.md，原因是 2026-11-25 聊天里的 Claude 上网查证了分类表的 12 行，用户决定按查证结果改 category、confidence、note。国籍的人数和比例都没变（脚本断言第 1、2、3、4、5、7 节和附录 B 和改之前逐字相同）；分类计数变成错误 16（高 13、中 3）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 8。新副本在 archive/frozen_2026-11-25/（14 个文件平放，逐个 cmp 一致），旧的冻结目录不动；改之前的版本在 archive/web_check_pre_2026-11-25/。下表括号里是 2026-11-21 冻结时的指纹；第 4 节对这三个文件的描述是 2026-11-25 以前写的。项目里的原文件仍是工作副本，SHA-256 应该和下表相同；对不上就说明有人改过，停下报告。

| 文件 | 内容 | SHA-256 前 8 位（2026-11-21 冻结时） |
|---|---|---|
| validation/stage1_r3_review.csv | 复核修正表，121 行（reject 119、accept 2） | 076255a0（不变） |
| out/stage1_composer/composer_map_imslp_r3.csv | IMSLP 的 r3 对照表（本身没改，读时经 stage1_r3_review.load_reviewed_map 套用复核修正表） | 9156533d（不变） |
| out/stage1_composer/composer_map_giantmidi_r3.csv | 复现表的 r3 对照表（同上） | f7c38c42（不变） |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 人工核对表的 r3 对照表（同上） | 2506ccd9（不变） |
| out/stage3_composer_r3/composer_master.csv | 作曲家总表，8,288 位 | acaf0568（不变） |
| out/stage3_composer_r3/composer_master_report.md | 总表报告 | 9595cdd6（不变） |
| out/stage3_composer_r3/composer_not_in_master.csv | 没进总表的 key | 428ffa5f（不变） |
| out/bias_chapter/nationality_comparison_r3.md | 国籍对比 | 00b345ac（ae9da0e7） |
| out/bias_chapter/era_comparison.md | 年代对比 | 81199dc0（不变） |
| validation/manual_checked_vs_mb_review_r3.csv | 新分类表，130 行 | 84913f4c（72a9d82d） |
| stage1_r3_review.py | 套用复核修正表的共用函数 | 36a2b040（不变） |
| stage3_composer_master_r3.py | 写总表 | 54a06c2d（不变） |
| bias_nationality_comparison_r3.py | 写国籍对比 | f71d5bf9（2cb75fbd） |
| bias_era_comparison.py | 写年代对比 | 2e20a47d（不变） |

**2026-11-27 re-freeze (added to the 14 files above, which are unchanged).** Copies of all 23 files, flat, in archive/frozen_2026-11-27/ (each cmp equal to the project file). Changing any of them, or rerunning the scripts that write them, needs the author's approval first. The MAPS (MUS subset) composer assignments (18 composers) were confirmed by the author on 2026-11-27; the SMD assignments (11 composers) on 2026-11-25. The SMD CSV still says "待核对" (pending) in its status column 状态; the MAPS CSV has no status column (its column 把握程度 is a confidence, 高 or 中, and 待核对 only for bk and br). The confirmations are recorded here and, since 2026-11-28, in the column author_check of the English versions validation/en/smd_composers.csv and validation/en/maps_prefixes.csv; the two CSVs themselves are not changed (see the 2026-11-28 subsection below). The author checked all 44 MAESTRO composer assignments of the time (stated by the author in chat, 2026-11-26). (2026-11-30 note: since then three MAESTRO assignments were changed, each decided by the author: Paganini / Liszt credited to Liszt (decided 2026-11-28, applied 2026-11-29; MAESTRO 44 -> 43 composers), and the two pieces of overrides/composer_overrides.csv rows 30 and 31 under the RDA rule (2026-11-30). No later record says that the author re-checked all 43.) The merged-nationality script reads the assignments from bias_new_corpora.MAPS_PREFIX and SMD_SUGGEST, which name the same composers as the two CSVs (checked 2026-11-27).

| File | Content | SHA-256 (first 8) |
|---|---|---|
| stage1_composer_alignment_pbscr.py | PBSCR's own MB matching and load_reviewed_pbscr | 3def0d00 |
| out/stage1_composer/composer_map_pbscr.csv | PBSCR match table, 3,729 rows (before review) | 9ce7c76b |
| validation/pbscr_review.csv | PBSCR review file, 13 rows (12 rejects, 1 accept) | 54d537cd |
| validation/pbscr_new_only_judgments.csv | judgements of the 37 new-only PBSCR matches | e14b3a8c |
| out/bias_chapter/new_corpora/maps_prefixes.csv | MAPS prefix to MB composer (18 composers; bk, br not assigned; the file is kept unchanged as the 2026-11-27 record, br and bk were assigned on 2026-11-29 in bias_new_corpora.MAPS_PREFIX only) | d14619e3 |
| out/bias_chapter/new_corpora/smd_composers.csv | SMD composer spelling to MB composer (11 composers) | 26db15fb |
| bias_nationality_merged.py | merged nationality (MB first, IMSLP categories, 1/n) | c630e262 |
| out/bias_chapter/nationality_merged.md | merged nationality report | 894afda6 |
| out/bias_chapter/nationality_merged_persons.csv | one row per composer and list | b06ba8c3 |

套用复核修正表后 usable：IMSLP 3,066 个 key、26,877 行；MAESTRO 43 个、1,276 行（2026-11-29 起；之前 44 个）；复现表 8,112 个、127,208 行；人工核对表 1,625 位（2026-11-20 冻结时：3,069、26,888；44、1,276；8,119、127,253；1,625）。

主要数字（2026-11-21）：
- 总表 8,288 位（8,295 去掉 7 位：Thomas Carter、Antoine Gilis、Émile Wesly、Francisco Delgado、Robert Emmerich、Oliver King、William Marshall；这 7 位没有别的 usable key，没有保留的；2026-11-30 Émile Wesly 撤销 reject 后回到总表，现在 8,289 位）。上溯到国家 87（city_to_country 76、subdivision_to_country 11）、Europe 留空 5、historical_state 44，都不变。
- 有国籍的作曲家：IMSLP 2,830（2,833）、MAESTRO 43（2026-11-29 起；之前 44）、复现表 7,454（7,459）、人工核对表 1,557（不变；一致 1,329、不一致 130，分类表不变）。
- 有 MB 出生年的作曲家：IMSLP 2,900（2,903）、MAESTRO 43（2026-11-29 起；之前 44）、复现表 7,330（7,337）、人工核对表 1,589。

这一轮改的脚本常量和备份：见第 4 节；改之前的 11 个文件在 archive/review_r6_pre/。

### Wikidata 试探（2026-11-20）

- **用途 A。** 只读、只数、只抽查，没有改冻结数据。
- **用户的决定：** Wikidata 只作稳健性检验写进论文，不并进国籍对比；冻结数据不变。
- **文件和指纹：** bias_wikidata_probe.py ac8d2847、out/bias_chapter/wikidata_probe.md 6e1d9e7f、out/bias_chapter/wikidata_probe_sample.md b7984e31、out/bias_chapter/wikidata_probe/main.json e8f72d8c、out/bias_chapter/wikidata_probe/sample_labels.json 944655f2（同一目录还有两个 _meta.json，记查询原文和时间）；出生年核对 bias_wikidata_birthcheck.py 4d9613bd、out/bias_chapter/wikidata_birthcheck.md 1f3521da；重算脚本 bias_wikidata_recount.py（SHA-256 前 8 位 f72fcc4b；只打印，不写文件，不联网）。
- **不再联网：** bias_wikidata_probe.py 只要 out/bias_chapter/wikidata_probe/ 里的存盘结果在，就直接读，不再查询。不要删这些存盘结果。
- **key 的对应：** P839 的值网址解码、下划线换空格、去掉 "Category:" 后，和对照表 key 逐字比较，对不上的不按名字猜。对上的 key：IMSLP 3,972 个，复现表 10,666 个。
- **最终数字（按 2026-11-21 重新冻结后的 usable 重算，只读，报告没有重跑；报告里的数字是 2026-11-21 那 10 行 reject 之前的口径）：** 四类（MB 有 Wikidata 有、MB 有 Wikidata 没有、补充组、两边都没有）IMSLP 2,250、580、1,028、6,627（分母 10,485），复现表 5,233、2,221、2,837、17,095（分母 27,386）。MB 或 Wikidata 至少一边有国籍：IMSLP 3,858（36.80%），复现表 10,291（37.58%）。
- **出生年核对（同一口径重算）：** 能比较的 IMSLP 2,430（相同 2,365，97.33%；差 10 年以上 4），复现表 5,973（相同 5,704，95.50%；差 10 年以上 25）。imslp_url 配对和 Wikidata 都用 IMSLP 页作键，一致不算独立旁证。
- 原文见 docs/history.md 的'Wikidata 试探（2026-11-20）'。

### IMSLP 国籍分类试探（2026-11-21）

- **用途 A。** 只读、只数、只抽查；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并。（2026-11-24 被取代："不和 MB 国籍合并"这一条被取代，见本节'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'；可以用进会议报告、须标明来源的部分不变。）
- **文件和指纹：** bias_imslp_nationality_probe.py bc4f8c6d、out/bias_chapter/imslp_nationality_probe.md 6063aada、out/bias_chapter/imslp_nationality_probe_sample.md 259485c9、out/bias_chapter/imslp_nationality_probe/responses.json a3f498a6（全部原始响应）、meta.json 58a84449。usable 和 MB 国籍导入 bias_nationality_comparison_r3.frame_from，Wikidata 公民身份导入 bias_wikidata_recount.py 的结果。
- **不再联网：** 存盘结果完整（meta.json 的 complete 为 true）就直接读；有没跑完的存盘结果就停。不要删这些存盘结果。
- **取到的：** Category:People by nationality 下 130 个国籍分类（不含未分类）；Category:People unclassified by nationality 11,250 个。categoryinfo 核对：130 个国籍分类全部一致；未分类 categoryinfo 写 11,252，取到 11,250，差 2，原因没查清。嵌套：Korean people 里有 North Korean people、South Korean people，没有往下展开。
- **主要结果：** 成员名去掉 "Category:"（其余照 normalize_p839）和 key 逐字比较。有至少一个国籍分类：IMSLP 8,300/10,485（79.16%），复现表 21,554/27,386（78.70%）。MB、Wikidata、IMSLP 三边至少一边有国籍：IMSLP 8,372（79.85%），复现表 21,907（79.99%）；只算 MB 是 26.99%、27.22%，MB 或 Wikidata 是 36.80%、37.58%。MB、Wikidata 都没有、只有 IMSLP 国籍分类的：IMSLP 4,514、复现表 11,616。分类名原样（例如 English people、British people、Neapolitan people 各算各的），没有对到国家，也没有判断对错。
- 原文见 docs/history.md 的'IMSLP 国籍分类试探（2026-11-21）'。

### IMSLP 试探第二步：时期分类、完整分布、准确度抽样（2026-11-22）

- **用途 A。** 只读、只数；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（决定的清单里是 out/bias_chapter/imslp_nationality_full.md；同一小节的准确度抽样证据 out/bias_chapter/nationality_accuracy_sample.md：用户 2026-11-23 决定可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准，须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认；2026-11-30 被取代：对外文字不写判断是 AI 做的，作者核对或确认的写明作者和日期，见本节末尾'Supervisor summary and basis wording (2026-12-02)'和'Docs round v2'）。名字按用户 2026-11-22 的规则：四个"名单"（IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO）；三个"国籍来源"（MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类）加 IMSLP 时期分类；不同来源的标签不合并、不改名、不互相翻译；每份新报告开头有"数据来源说明"。（2026-11-24 被取代："不和 MB 国籍合并"这一条被取代，见本节'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'；可以用进会议报告、须标明来源的部分不变。）
- **文件和指纹：** bias_imslp_nationality_full.py d7a106e1、out/bias_chapter/imslp_nationality_full.md fb65ef95、out/bias_chapter/nationality_accuracy_sample.md 0c46cc6b、out/bias_chapter/imslp_period_probe/responses.json 73c5f137（时期分类和 60 个作曲家页的原始响应）、meta.json 0ae1001b、wikidata_sample_labels.json 17734641、wikidata_sample_labels_meta.json 508ec0d9。存盘在就不再联网；存盘的作曲家页和抽样对不上、或有没跑完的存盘，就停。
- **时期分类：** Category:People by time period 正好 8 个子分类，人数和 categoryinfo 全部一致：Ancient 50、Medieval 247、Renaissance 2,087、Baroque 3,195、Classical 3,606、Romantic 21,251、Early 20th century 13,587、Modern 9,171（不同的人 52,958）。
- **接上 IMSLP 分类：** GiantMIDI 作者作曲家表（分母 2,783）用 r3 对照表的 source_split_key 逐字对 IMSLP key 对上 2,676；剩下配上 MB 的 38 个经 MB 作曲家的 IMSLP 链接（link_type IMSLP，artist→url，只认正好一个分类页）对上 33；还剩 74 个没对上。MAESTRO 44 位全部经 MB 作曲家的 IMSLP 链接对上。
- **主要结果：** 有至少一个 IMSLP 国籍分类：IMSLP 钢琴曲表 8,300/10,485、GiantMIDI 候选表 21,554/27,386、GiantMIDI 作者作曲家表 2,489/2,783、MAESTRO 44/44。"只有 IMSLP 国籍分类"（MB 国籍和 Wikidata 公民身份都没有）的人里，有 1945 年以前时期分类的 IMSLP 钢琴曲表 3,636/4,514、GiantMIDI 候选表 9,694/11,616，只有 Modern 871、1,904。带 Brazilian people 的 IMSLP 钢琴曲表 882 人，时期分类 Romantic 331、Early 20th century 504、Modern 45、Classical 2。
- **准确度抽样证据：** IMSLP 钢琴曲表里三个国籍来源都有的 2,234 人抽 30（样本 1），只有 IMSLP 国籍分类的 4,514 人抽 30（样本 2），random.Random(20261124)。证据表只整理证据、不下判断。IMSLP 作曲家页原文里没有叫 Miscellaneous 的字段，用 Extra Information 字段代替（两者是不是同一项没有核对）。
- 原文见 docs/history.md 的'IMSLP 试探第二步：时期分类、完整分布、准确度抽样（2026-11-22）'。

### 准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布（2026-11-22）

- **用途 A。** 只读、不联网；没有改冻结数据；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（决定的清单里是 out/bias_chapter/imslp_nationality_2022.md；同一小节的判断表 validation/nationality_accuracy_judgments.csv：用户 2026-11-23 决定可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准，须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认；2026-11-30 被取代：对外文字不写判断是 AI 做的，作者核对或确认的写明作者和日期，见本节末尾'Supervisor summary and basis wording (2026-12-02)'和'Docs round v2'）。（2026-11-24 被取代："不和 MB 国籍合并"这一条被取代，见本节'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'；可以用进会议报告、须标明来源的部分不变。）
- **判断表 validation/nationality_accuracy_judgments.csv**（SHA-256 前 8 位 9629124e；UTF-8 无 BOM、LF；8 列：样本号、样本、key、MB国籍判断、Wikidata公民身份判断、IMSLP国籍分类判断、IMSLP证据强弱、说明；60 行）：out/bias_chapter/nationality_accuracy_sample.md 那 60 个样本的判断。**判断人是聊天里的 Claude，用户没有逐条确认。** 判断口径："符合"指向主要创作时期所在的国家或作曲家所属的民族文化区（用今天的国名指同一民族文化区也算）；"标准不同"是记了生平里真实的另一面（例如出生地），而主要在别处创作；"错"是人或国家不对；"判断不了"；"无"是这个来源没有标签。统计：样本 1（三个国籍来源都有）MB 国籍 符合 30；Wikidata 公民身份 符合 27、标准不同 2、判断不了 1；IMSLP 国籍分类 符合 30（证据强 30）。样本 2（只有 IMSLP 国籍分类）IMSLP 国籍分类 符合 27、判断不了 2、标准不同 1（证据强 21、弱 7、空 2）；MB、Wikidata 都是 无。
- **文件和指纹：** bias_imslp_nationality_2022.py b5d27e56、out/bias_chapter/imslp_nationality_2022.md deb35b66。GiantMIDI 作者候选表（2022）的作曲家 key 用项目里的 out/stage1_composer/composer_map_giantmidi_authors2022.csv（没有再读外部文件夹）。GiantMIDI 作者作曲家表和 MAESTRO 的对上办法同上一轮，脚本重算后和上一轮的计数相同（自检）。
- **主要结果：** GiantMIDI 作者候选表（2022）去掉 35 个非人名后 18,032 位，有至少一个 IMSLP 国籍分类的 14,836（82.28%）；按 (b) 前五 German people 2,715.58、French people 2,258.33、Italian people 1,987.00、American people 1,625.17、English people 1,240.67，Brazilian people 185.83（1.25%，(a) 190 人）。Brazilian people 按 (b) 占有分类者：IMSLP 钢琴曲表 10.51%、GiantMIDI 候选表（2026 年复现）5.01%、GiantMIDI 作者候选表（2022）1.25%、GiantMIDI 作者作曲家表 1.31%、MAESTRO 0。重叠（逐字对 key）：GiantMIDI 候选表（2026 年复现）带 Brazilian people 的 1,095 人里，188 人也在作者候选表（2022）里，907 人不在，不在的里 854 人带 1945 年以前的 IMSLP 时期分类；作者候选表（2022）带 Brazilian people 的 190 人里 33 人在 GiantMIDI 作者作曲家表里；IMSLP 钢琴曲表带 Brazilian people 的 882 人里 88 人在作者候选表（2022）里。
- 原文见 docs/history.md 的'准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布（2026-11-22）'。

### IMSLP 作曲家页的创建时间（2026-11-22）

- **用途 A。** 试探，只读、只数；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并。目的：核实"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的"这个推测。（2026-11-24 被取代："不和 MB 国籍合并"这一条被取代，见本节'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'；可以用进会议报告、须标明来源的部分不变。）
- **文件和指纹：** bias_imslp_page_dates.py 9f9fc13e、out/bias_chapter/imslp_page_dates.md 6d809fc4、out/bias_chapter/imslp_page_dates/responses.json 39064d04、meta.json 4c9f9c4c。存盘在就不再联网；存盘的页面和抽样对不上就停。
- **组：** GiantMIDI 候选表（2026 年复现）里带 Brazilian people 的，不在 GiantMIDI 作者候选表（2022）里的 907 人（新增组），在里面的 188 人（对照组），逐字对 key。random.Random(20261125) 各抽 40。阈值日 2021-11-02（GiantMIDI 作者作曲家表最早出现在作者仓库的日期，提交 f00c0723）。
- **主要结果：** 不联网部分：复现表 27,386 位里 10,893 位（39.78%）不在作者候选表（2022）里；复现表人数最多的 15 个 IMSLP 国籍分类里，不在 2022 表里的比例 Brazilian people 最高（907/1,095，82.83%），其次 British people 51.14%、American people 50.37%，German people 25.91%、Italian people 19.75%。创建时间：阈值日以前创建的新增组 36/40、对照组 40/40；新增组最早 2020-04-11、最晚 2023-02-24（2020 年 29 人、2021 年 7、2022 年 3、2023 年 1）；对照组 2009-03-28 到 2020-01-26。两组的范围不重叠，但按阈值日分，新增组大多在阈值日以前创建，所以光凭阈值日不能证实这个推测；作者抓取的实际日期没有查证。
- 补充（2026-11-22）：arXiv 2010.07061 第一版 2020-10-11 提交，摘要已写 2,786 位作曲家，所以作者的抓取不晚于 2020-10-11（聊天里的 Claude 查证）；新增组 40 人里仍有 21 人早于这一天（按 UTC 日期，另有 2 人是当天创建；用存盘的 responses.json 核对过），这个上限也分不开两组；两组之间的空档（2020-01-26 到 2020-04-11）是推测抓取时间的依据，没有直接证据。
- 原文见 docs/history.md 的'IMSLP 作曲家页的创建时间（2026-11-22）'。

### 无国籍组的其他国籍来源试探（2026-11-22）

- **用途 A。** 试探：只抽样，不全量配对；没有改冻结数据和任何现有数据文件；用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明。只列候选，没有判断哪个候选是同一个人（留给聊天里的 Claude）。
- **无国籍组：** IMSLP 钢琴曲表（去掉非人名 10,485 个 key）里 MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类都没有的 2,113 个 key（3,874 行；口径和 bias_imslp_nationality_full.py 相同，导入它的函数、读存盘，脚本断言三个至少一个有的是 8,372）。行数 1 行 1,564、2 到 9 行 512、10 到 99 行 37、100 以上 0；IMSLP 时期分类 Renaissance 1、Classical 30、Romantic 1,227、Early 20th century 562、Modern 216、没有时期分类 78。random.Random(20261126) 按 key 排序后抽 50。
- **联网（已停的来源）：** VIAF 完整记录两次 HTTP 404，按"连续两次出错"停掉，只查了 1 人；Wikidata 第 21 次 HTTP 429（"too many requests"），停掉，只查了 15 人，P27 英文标签没取。
- **文件和指纹：** bias_authority_probe.py 626412dc、out/bias_chapter/authority_probe.md 7ce6e0c1；out/bias_chapter/authority_probe/ 里每个来源一个原始回应和一个 meta：imslp.json 8dd7bb76、imslp_meta.json 4cb96b80、lobid.json c880742b、lobid_meta.json b9923b6f、viaf.json fb03295e、viaf_meta.json 5e308a4a、wikidata.json 3d079d2d、wikidata_meta.json 2bda66d4。存盘的请求不再发；meta 写着做完或停掉的来源不再联网。
- **主要结果（50 人）：** IMSLP 页 50 页都取到，页上写了生卒的 17，Nationality 字段非空的 0；有外部规范档链接的 18（viaf.org 17、id.loc.gov 5、rism 5、isni.org 1，d-nb.info、wikidata.org、wikipedia.org 0）。lobid-gnd 至少 1 个候选 27 人，候选带 geographicAreaCode 26 人。VIAF 只查了 1 人（3 个候选，检索结果带 nationalityOfEntity）。Wikidata 查的 15 人里有 P31 = Q5 候选 5 人，候选带 P27 的 4 人，没有候选带 P839。候选只按名字查到，很多明显年代不对（例如生于 1966 年），没有判断。
- 原文见 docs/history.md 的'无国籍组的其他国籍来源试探（2026-11-22）'。

### 跟着 IMSLP 作曲家页自己挂的规范档链接取记录（2026-11-22）

- **用途 A。** 试探：只读、只列；没有改冻结数据和任何现有数据文件；用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明。只按 IMSLP 页上链接里的编号取，不按名字查；没有判断各来源的记录是不是同一个人（留给聊天里的 Claude）。
- **链接组：** 上一轮无国籍组 50 个样本里，IMSLP 页外部链接含 viaf.org、id.loc.gov、isni.org 或 rism 的 18 人（VIAF 17、id.loc.gov 5、RISM 5、ISNI 1；VIAF 编号 18 个，Strobl, Heinrich 两个），从上一轮存盘 authority_probe/imslp.json 读，没有重新取 IMSLP。
- **文件和指纹：** bias_authority_links.py c9133953、out/bias_chapter/authority_links.md 9f6c9dc5；out/bias_chapter/authority_links/ 里每个来源一个原始回应和一个 meta：viaf.json 9ad29ffc、viaf_meta.json 8f02c610、loc.json 086c2bf0、loc_meta.json ca848b75、rism.json 5d138252、rism_meta.json 1252607a、wikidata.json aa5b243e、wikidata_meta.json 09003785。存盘的请求不再发（失败的也不重发）；做完或停掉的来源不再联网。
- **主要结果（18 人）：** VIAF 17 人里取到现行聚类 14 人；另有 4 个编号是已废弃记录（abandoned_viaf_record）：Judex 的 267152742937827732081 跳转到 177174410877108501596（不在 IMSLP 页上，没有取），Strobl 的 288350401 跳转到 302871482（同页另一个编号，已取到），Killian、Liehmann 的是 scavenged 旧内容（照列，不算取到）。带 nationalityOfEntity 的 6 人（其中只有 XX 的 1 人：Beck, Louis）。id.loc.gov 5/5 取到，生卒和国家或地点字段都没有（只有 2 条有 fieldOfActivity 或 occupation）。Wikidata 只对上 2 个条目（Strobl Q109877321、Petrák Q112428403），都没有 P27。RISM 5/5 取到，地点字段（Place active）1 人（Liehmann：Praha, Česká republika）。18 人里至少一个来源带国籍或国家字段 6 人（不算只有 XX 的 5 人，算上 RISM 地点 7 人）。VIAF 另有 countries 字段（含义没有核对，不算国籍）。
- 原文见 docs/history.md 的'跟着 IMSLP 作曲家页自己挂的规范档链接取记录（2026-11-22）'。

**报告用表索引（2026-11-23，用途 A）：** out/bias_chapter/presentation_index.md（SHA-256 前 8 位 098288bc；2026-11-24 在"新语料库"一节加了第二步的链接，之前是 d3cb65e1、ad9d1477、af37d9cc），Claude 手写、只读、不联网，按六组列出会议报告可能用到的表和报告（相对路径链接、数字照原文抄并注明出处、指纹），附四个名单的覆盖率总表和"等用户确认或决定的事"；加这一行之前的 CLAUDE.md 在 archive/presentation_index_pre/。2026-11-25 最前面加了一行"给别人看的英文结果表见 results/README.md"，现在 e5a60426（改之前 098288bc 的版本在 archive/results_pre_2026-11-25/）。

### 三个新语料库：SMD、MAPS（MUS 子集）、PBSCR（2026-11-23）

- **用途 A。** 只读、不联网；没有改冻结数据和任何现有数据文件。新名单的固定名称：SMD；MAPS（MUS 子集）；PBSCR 元数据全集。
- **原始文件和指纹：** raw/SMD_files.csv 86aba93c（50 行：序号、文件名、扩展名）；raw/maps_mus_pieces.csv 7dd0d6a8（270 行：zip_name、piece_code、piano_code、extensions、original_filename、unparsed_filename；piece_code 160、piano_code 9）；raw/PBSCR_all_metadata.json cc32a24d（3,729 个作曲家 key、17,785 首作品，路径前缀 imslp_bootleg_dir-v1.1）。
- **来历：** SMD 和 MAPS 的 CSV 是用户手工从数据集文件夹整理的；PBSCR 的 JSON 是作者发布的原文件。raw/ 里没有 PBSCR 的作曲家分类标签文件（9 位、100 位作曲家子集），也没有 MAPS 的说明文件。
- **文件和指纹：** bias_new_corpora.py 8f151532、out/bias_chapter/new_corpora.md 5465ee2b；out/bias_chapter/new_corpora/ 下 smd_composers.csv 26db15fb、maps_prefixes.csv d14619e3、pbscr_composers.csv f0512145。IMSLP 国籍分类、时期分类读前几轮存盘的成员名单；SMD、MAPS 的 IMSLP 分类经 MB 作曲家的 IMSLP 链接（查本地 MB 库，只读）。
- **核对状态（2026-11-24 更新）：** SMD 11 位、MAPS 18 位的 MB 作曲家由聊天里的 Claude 核对过（见下一段'聊天里的 Claude 的核对'）；bk、br（8 个 piece_code、21 行录音）没算进国籍和年代表，用户决定不核实（见下一段末尾）。（2026-11-30 注：2026-11-29 用户决定 br、bk 都已指派、算进统计，MAPS 现在 24 位，见本节末尾'Frozen sets of 2026-11-29 and 2026-11-30'。）用户 2026-11-25 确认 SMD 11 位的作曲家对照（out/bias_chapter/new_corpora/smd_composers.csv）全部同意。
- **主要结果：**（2026-11-30 注：MAPS 的数是 2026-11-29 以前的，现在 24 人，见 results/table1_coverage.csv）分母 SMD 11 人、MAPS 18 人（不含待核对前缀）、PBSCR 3,726 人（去掉 3 个非人名）。SMD、MAPS 全部有 MB 国籍、MB 出生年和 IMSLP 国籍分类。PBSCR：key 在 IMSLP 钢琴曲表 2,975（79.78%），在 GiantMIDI 候选表（2026 年复现）3,563（95.55%），两边都没对上 138（3.70%）；MB 配上 1,708（45.84%），MB 国籍 1,623（43.56%），MB 出生年 1,656（44.44%），IMSLP 国籍分类 3,114（83.57%），IMSLP 时期分类 3,648（97.91%）。
- **用户 2026-11-23 的两个决定：** (1) nationality_accuracy_sample.md 和 validation/nationality_accuracy_judgments.csv 可以用进会议报告（见上面两处括号）。(2) 覆盖率总表里"三个国籍来源至少一个有"那一行不算和 MB 国籍合并：它只数至少有一个来源带标签的人，各来源的标签没有合并；只能作覆盖率报，不能用来做国籍分布。（2026-11-24 被取代：第 (2) 条被取代，见本节'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'；第 (1) 条不变。）
- 原文见 docs/history.md 的'三个新语料库：SMD、MAPS（MUS 子集）、PBSCR（2026-11-23）'。

### 新语料库第二步：MAPS 前缀核实、PBSCR 100 位作曲家名单（2026-11-24）

- **用途 A。** 没有改冻结数据和任何现有数据文件；上一轮 new_corpora.md 不改。新名称：PBSCR 100 位作曲家名单（作者仓库 HMC-MIR/PBSCR 的 100_class_list.txt；论文写明先按 IMSLP 上可用的 bootleg score 数据总量排序，人工检查后取前 100，并去掉主要不是作曲家的人）；PBSCR 9 位作曲家名单（论文正文的 Bach、Beethoven、Chopin、Haydn、Liszt、Mozart、Schubert、Schumann、Scriabin，沿用 Tsai and Ji 2020，不是按数据量选的）。
- **MAPS_doc.pdf 的要点**（聊天里的 Claude 读过，本项目脚本没有读；第 3.4 节和脚注 3）：MUS 的曲子取自 B. Krueger 的 piano-midi.de 上手工制作的 MIDI 文件；建库时约有 238 首"古典和传统音乐"可用；每种录音条件从中随机抽 30 首。文档里没有曲目和作曲家的对照。
- **maps_mus_pieces.csv 的来历：** 用户整理，可能借助另一个项目里的 Claude Code 生成；和本项目之前删掉的盘点输出列相同，原因没有查。
- **MIDI 核对：** bk、br 开头的 21 个 MUS .mid 没有任何文字事件（曲名、作曲家、版权、轨道名）。piano-midi.de 第 1 次请求（midicoll.htm）返回 HTTP 418、空内容，停掉，没有换写法再试。bk、br 当时维持待核对（2026-11-24 用户决定不核实，见本段末尾），不算进作曲家统计（bk 没有确认是传统歌曲，没有按非人名处理）。.txt 音符表比较：chpn-p11 和 chpn-p11-format0、chpn-e01 和 chpn_op10_e01 判为同一首；原表没有删行。
- **聊天里的 Claude 的核对**（凭曲目知识，没有逐个上网查证）：SMD 11 位 MB 对照全部判为对，Rachmaninoff 和 Rachmaninov 合并为同一人；MAPS 已填的 18 位全部判为对，schu、schuim、schumm、scn、ty、alb、deb、bor、gra、mos 的把握提高为"高"，burg、hay、muss 维持"中"。
- **下载：** 100_class_list.txt 原样存到 raw/pbscr/100_class_list.txt（1,931 字节、100 行，SHA-256 600c61ff，全长 600c61ffbdf7fee0c86e16209f04cc950c2ab42885be57af516d622e5e923d2b），来自仓库 HMC-MIR/PBSCR 的提交 16fbe00f530e3651eee4c8779ef271d5f55f20f0（2024-09-12T21:37:10Z）。存盘的回应在 out/bias_chapter/new_corpora_step2/net/（gh_responses.json dc7221b0、pmd_responses.json 24920daa），存盘的请求不再发。
- **文件和指纹：** bias_new_corpora_step2.py fe17dcb0、out/bias_chapter/new_corpora_step2.md 2d4ef46a、out/bias_chapter/new_corpora_step2/maps_midi_check.csv 4fc91d85、pbscr_layers.csv 775e80e4。
- **主要结果：**（2026-11-30 注：MAPS 的人数是 2026-11-29 以前的，现在 24 人、158 首、270 行录音）MAPS 去重后（不含 bk、br）18 人、150 首、249 行录音；全部 MAPS 去重后 158 首（去重前 160）。PBSCR 100 位全部原样对上元数据 key；9 位的名字到 key 是建议、待核对，其中 Haydn 不在 100 位里。三层（全集 3,726、100 位、9 位）的 MB 国籍 Germany 9.02%、33.00%、33.33%；没配 MB 54.16%、6.00%、0。IMSLP 国籍分类入选率全部 2.68%，Belgian、Canadian、Scottish、Australian、Brazilian、Soviet 等为 0。全集里至少带一个拉美分类的 57 人（占有分类者 1.83%，Brazilian people 14 人），100 位里 1 人（Cuban）。全集里作品多、不在 IMSLP 钢琴曲表里的前 10 位多是管风琴作品（Pachelbel、Buxtehude 在 100 位里）。
- 原文见 docs/history.md 的'新语料库第二步：MAPS 前缀核实、PBSCR 100 位作曲家名单（2026-11-24）'。
- **MAPS 的 bk、br（用户 2026-11-24 决定，2026-11-24 新加；2026-11-29 被取代：用户决定指派 br、bk，见本节末尾）：** 不核实。raw/maps_mus_pieces.csv 里 bk 开头 5 首（15 行录音）、br 开头 3 首（6 行），共 8 首、270 行录音里的 21 行；报告里写"8 首来源不明，未计入"。

### MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）

- **用途 A。** 只读、不联网（读存盘结果和本地 MB 库）；没有改冻结数据和任何现有数据文件。
- **用户 2026-11-24 的决定（取代 2026-11-23 "IMSLP 国籍分类不和 MB 国籍合并、'至少一个来源有'只作覆盖率"的决定）：** 有 MB 国籍（nationality_approx）的用 MB；MB 没有的用对照后的 IMSLP 国籍分类；两边都有而不一致的一律用 MB，不逐个判断。每人保留 MB 原值、IMSLP 原标签和来源列（MB / IMSLP）。一人有几个 IMSLP 国籍分类的，对照后去重，按 1/n 分摊。Wikidata 公民身份仍然只作稳健性检验。
- **对照表 validation/imslp_category_map.csv**（SHA-256 前 8 位 a3459690；utf-8-sig；4 列 imslp_category、merged_label、rule、note；130 行，聊天里的 Claude 按用户的五条规则写，用户没有逐条确认）：规则 1（直接对到 MB 的 Country 名）104、规则 2（England、Scotland、Wales、Flanders、Wallonie、Galicia、País Vasco 七个保留的 Subdivision，British 对 United Kingdom，Irish 对 Ireland）9、规则 3（Neapolitan、Prussian、Bohemian、Catalan、Corsican、Sorbian、Hawaiian、Transnistrian、Soviet 对到 MB 国家名）9、规则 4（Unaffiliated people、Other nationality people，算没有国籍）2、规则 5（Friulian、Gascon、Hong Konger、Korean、Roman、Slovincian，对不上，原标签单列）6。拿不准的写在 note 里（Dominican、Macedonian、Galician 等）。
- **文件和指纹：** bias_nationality_merged.py ceaaf030、out/bias_chapter/nationality_merged.md 121ed8e8、out/bias_chapter/nationality_merged_persons.csv 3b50fc19（每个名单每人一行，44,453 行，列：名单、key、mb_gid、MB 国籍原值、IMSLP 原标签、合并后的标签、来源、每个标签的权重）。七个名单（IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO、SMD、MAPS（MUS 子集，不含 bk、br）、PBSCR 元数据全集），IMSLP 国籍分类的接法同前几轮。
- **自检：** 三组人数（MB 有、MB 没有而 IMSLP 有、都没有）和前几轮相同；只用 MB 的分布：前四个名单和 out/bias_chapter/nationality_comparison_r3.md 第 2.1 节逐行相同（人数和百分比），PBSCR 和 out/bias_chapter/new_corpora_step2.md E.2a 全集一栏的人数逐行相同；分摊后合计等于有国籍的人数；冻结的 14 个文件前后指纹不变。不一致按标签逐字比较（MB 的 United Kingdom 和对照后的 England 算不一致）。
- **主要结果：** 合并后有国籍：IMSLP 钢琴曲表 8,329/10,485（79.44%），GiantMIDI 候选表（2026 年复现）21,717/27,386（79.30%），GiantMIDI 作者作曲家表 2,508/2,783（90.12%），PBSCR 元数据全集 3,131/3,726（84.03%），MAESTRO 44、SMD 11、MAPS 18 全部。来自 IMSLP 的：5,507、14,281、952、1,508（只有规则 4 分类、算没有国籍的另有 8、18、1、0）。两边都有而不一致：287、888、154、160（MAESTRO 3），最多的是 MB United Kingdom 对 IMSLP English people（159、507、96、102）。IMSLP 钢琴曲表合并后 Brazil 872（占有国籍 10.47%，只用 MB 是 41 人、1.45%）。
- **图用的分组（用户 2026-11-25）：** 合并报告末尾加'图用的分组'一节，只用于图和讲稿：九个地区并进今天的国家（England、Scotland、Wales、Northern Ireland → United Kingdom；Flanders、Wallonie → Belgium；Québec → Canada；País Vasco、Galicia → Spain），其余标签不变；四个主要名单各列前 15 行，按分组后的标签重算不一致：IMSLP 钢琴曲表 95、GiantMIDI 候选表（2026 年复现）246、GiantMIDI 作者作曲家表 34、PBSCR 36。报告其余各节的表格照原样，九个地区按用户 2026-11-17 的决定单列。新指纹：bias_nationality_merged.py 67eb357e、out/bias_chapter/nationality_merged.md 91aee19f，逐人表不变（3b50fc19）；改前的版本在 archive/merged_grouping_pre_2026-11-24/。
- **2026-11-25 的改动：** 对照表 note 一列全部改成英文（Galician、Dominican、Macedonian、Roman 四行写明 2026-11-25 在 IMSLP 核对过），Basque people 一行的 note 改成用户给的英文句子，merged_label（País Vasco）和 rule（2）不变；对照表 a3459690 → 76201c4a。合并脚本的冻结指纹清单改成自己的（bias_imslp_nationality_full.FROZEN 还是 2026-11-21 的值，脚本里用 2026-11-25 的三个新指纹覆盖），对照表指纹跟着改。重跑后逐人表逐字节不变（3b50fc19），合并报告只有记指纹的第 5、6 行变。新指纹：bias_nationality_merged.py dadf6e5e、out/bias_chapter/nationality_merged.md eb7502e3。
- **试过又撤回的规则 6（2026-11-25）：** 试过把 Basque people 改成规则 6（当作不存在，不算标签），依据是 IMSLP 分类页上说这个分类的人都另有 Spanish people 或 French people。合并脚本停下：存盘的成员名单里有 9 人只有 Basque people 一个国籍分类（Echeverría, José María；Furundarena, Estanislao de；Furundarena, Fabián de；Iparraguirre, José María；Oyanarte, Ricardo；Usandizaga, José María（MB 有 Spain）；Valle, Aureliano；Azkue, Resurrección María de；Guerrero, Junkal）。用户决定恢复成规则 2。原因：聊天里的 Claude 只看了 IMSLP 分类页上的说明，没有核对数据。
- **Basque people 和 French people（2026-11-25 只读数）：** MB 没有国籍、同时有 Basque people 和 French people 的人，七个名单都是 0，所以"图用的分组"里没有人因为这一对被分一半到 Spain。同一份逐人表里，MB 没有国籍、带 Basque people 的人另外的分类只有 Spanish people，或者什么都没有；只有 GiantMIDI 候选表（2026 年复现）里 1 人是 Basque people 加 American people。

### 上网查证、重新冻结和英文版（2026-11-25）

- **用途 A。** 不联网；没有改 raw/。改之前的版本在 archive/web_check_pre_2026-11-25/（分类表、国籍对比脚本和报告、对照表、合并脚本、合并报告、逐人表、准确率判断表、CLAUDE.md、README.md）。
- **用户 2026-11-25 说：** "这些东西别人可能也会看，最好不要用中文"。做法：脚本读的原表不改语言，英文版放在 validation/en/；以后新建的、给别人看的文件用英文；CLAUDE.md 和 reorg_progress.md 仍用中文。
- **分类表 validation/manual_checked_vs_mb_review_r3.csv：** 按聊天里的 Claude 上网查证的结果（用户同意）改了 12 行的 category、confidence、note（Alberto Williams、Eduardo Souto、Enrique Soro、Eugène Lacroix、Vinzenz Lachner、Ede Poldini、Ata Ghavidel、Jāzeps Vītols、Ernest Bucalossi、Gerald Tyrwhitt、Gustav Saenger、Nodar Gabunia；note 写"已上网查证"），其余逐字节不变。现在：错误 16（高 13、中 3：Eduardo Souto、Enrique Soro、Ernest Bucalossi）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130。72a9d82d → 84913f4c。
- **国籍对比脚本 bias_nationality_comparison_r3.py：** 分类表指纹和分类计数常量改成新值；新旧分类表都有、内容不同的行允许 11 行（Nodar Gabunia 只在新分类表里）；和上一版逐字相同的检查改成对 archive/web_check_pre_2026-11-25/nationality_comparison_r3.md（ae9da0e7），比第 1、2、3、4、5、7 节和附录 B；讲改动来由的地方写成"按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）"；自检表加一行"2026-11-25 按新分类表改了的自检"。报告只有讲分类的地方（第 0 节自检表 3 行、第 6 节、附录 A）和指纹那一行变，国籍的人数和比例一个都没变。2cb75fbd → f71d5bf9；报告 ae9da0e7 → 00b345ac。重新冻结见本节开头的冻结表和 archive/frozen_2026-11-25/。
- **准确率判断表 validation/nationality_accuracy_judgments.csv：** 只改 3 行的说明列，判断列不变：Abt, Franz 的"（凭知识）"改成"（已上网查证：1815 年维也纳会议后归普鲁士）"；Friedland, Anatol 的"生于俄国（凭知识）"改成"生于圣彼得堡（已上网查证）"；Meves, Augustus 的"在英国生活（凭知识）"改成"生于伦敦，在英国生活（已上网查证）"。9629124e → 40397286。
- **对照表和合并分布：** 见上一小节"2026-11-25 的改动"和"试过又撤回的规则 6"两条。
- **英文版 validation/en/：** validation/ 下含中文的 5 个表各有一个同名英文版（行数、行序、列序和原表相同，编码和换行照原表，按固定译法翻译）：manual_checked_vs_mb_review_r3.csv 86122882、manual_checked_vs_mb_review.csv 9a27769b、nationality_accuracy_judgments.csv b3a37cb1、stage1_r3_review.csv 25773b13、unmatched_audit_judgments.csv 6783cc05；validation/en/README.md 9487aa02（对应哪个原表、原表翻译时的指纹、译法表）。**脚本读的是原表；两者不一致时以原表为准。** 以后改原表要同步改英文版和 README 里的指纹。（2026-11-25 结果表轮把英文版里把 MB 当成人来写的说法改了，新指纹见下一节'英文结果表和给 GitHub 读者的 README（2026-11-25）'。）
- **还记着 2026-11-21 冻结指纹的脚本：** bias_imslp_nationality_probe.py、bias_imslp_nationality_full.py、bias_wikidata_probe.py 的冻结指纹清单还是 2026-11-21 的（分类表 72a9d82d、国籍对比脚本 2cb75fbd、报告 ae9da0e7），从它们导入清单的脚本（bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_authority_probe.py、bias_authority_links.py、bias_new_corpora.py、bias_new_corpora_step2.py、bias_wikidata_birthcheck.py）也一样，这次没改；这些脚本不读分类表、国籍对比脚本和报告的内容。要重跑它们，先把清单换成 2026-11-25 的，并先问用户。合并脚本 bias_nationality_merged.py 已经用自己的 2026-11-25 清单。
- **git：** 2026-11-25 起 __pycache__/ 不再由 git 跟踪（git rm --cached，本地文件不删），.gitignore 加了 __pycache__/。

### 英文结果表和给 GitHub 读者的 README（2026-11-25）

- **用途 A。** 只用已有报告里的数，不做新的分析；不联网，没有改 raw/ 和冻结数据。改之前的版本在 archive/results_pre_2026-11-25/（README.md、CLAUDE.md、presentation_index.md，validation_en/ 子目录放英文版的旧版）。
- **结果目录 results/（新建）：** 7 张英文 CSV 和 results/README.md（86a372bf）。table1_coverage.csv a9180b3d（七个名单的分母、配上 MB、MB 国籍、合并后有国籍）；table2_nationality.csv d6efc613（五个名单按"图用的分组"的国籍分布，前 15 加 Other，合并后和只用 MB 两个比例）；table3_matching_by_works.csv 7e50870f（按行数分组的配上率，era_comparison.md 第 7 节）；table4_brazilian_composers.csv 9b3064b1（Brazilian people 的比例、入选率、页面创建时间）；table5_birth_years.csv c03552e1（MB 出生年 50 年一组，七个名单；SMD、MAPS、PBSCR 报告里没有的组留空）；table6_pbscr_selection.csv d4e7de86（PBSCR 100 位名单按 IMSLP 国籍分类的入选率）；table7_giantmidi_errors.csv fc689cf7（130 位不一致的分类计数和 16 行 error）。
- **生成脚本 make_results_tables.py（5c5da131）：** 只读已有报告和表，只写 results/ 的 7 张 CSV（results/README.md 是 Claude 手写的）。开头核对 10 个出处文件的指纹，每个抄来的数逐个和出处比，对不上就停；百分比从原始分数舍入到两位小数。table2 的 Other 行和分组后的人数按逐人表的 1/n 精确重算，前 15 行和合并报告"图用的分组"逐个相同。
- **没有现成报告数的一格：** table4 "从 2022 候选表进入作者作曲家表的入选率（全部有 IMSLP 国籍分类的）"，用 imslp_nationality_2022.md 3.1 节的 2,489/14,836（16.78%）作上限：分子包括经 MB 作曲家的 IMSLP 链接对上的 25 人，没有限定在 2022 表里。Brazilian people 的 33/190（17.37%）是报告第 4 节的数。
- **README.md（英文，给 GitHub 读者）：** 标题下加四节：About this repository、Key findings（6 条，数字从 results/ 的表按原始分数舍入到一位小数）、Results、Data sources and licences（不自己写许可条款，写 see the original dataset for its licence，写明 raw/ 里有第三方数据）；原有内容一字不删，放在新加的 Project overview 标题下面。README.md fbb6b31c。
- **英文版措辞（validation/en/）：** 把 MB 当成人来写的说法改掉（"MB is X" → "the MB entry is X"；"MB matched X" → "the matched MB entry is X"；"MB attaches … link to Y" → "in MB, … link is attached to the entry for Y"；"the MB side may have matched a different person" → "the MB match may be a different person"），共 80 格；原表没动。新指纹：manual_checked_vs_mb_review_r3.csv 0d64463f、manual_checked_vs_mb_review.csv 611eefed、stage1_r3_review.csv 455ef480，另两个不变；validation/en/README.md 4d14fa21（加了英文版指纹一列和改写说明；2026-11-28 起是 a00d81ba，见第 0 节 2026-11-28 那一小节）。
- **小改（2026-11-25 晚些时候）：** table1 SMD 一行写明作曲家对照由聊天里的 Claude 核对、用户 2026-11-25 确认；table4 页面创建时间两行改成样本数 40、分母为该组人数（907、188）、percent 留空，加 earliest、latest 两列，不再列 2021-11-02 以前创建的计数；table5 加 percent_of_composers_with_birth_year 一列（分母是有 MB 出生年的人数，和 era_comparison.md 第 2 节相同）；results/README.md 和 README.md 的几处措辞。新指纹：make_results_tables.py 7fbbb7b6，table1_coverage.csv b31929de，table4_brazilian_composers.csv ca6bc231，table5_birth_years.csv b22d571c，results/README.md c81d698d，README.md 22720dab；table2、3、6、7 不变。改之前的版本在 archive/results_fix_pre_2026-11-25/。

### 地区表和图（2026-11-25）

- **用途 A。** 统计由脚本从项目数据算出，不联网，没有改 raw/ 和冻结数据。
- **地区对照表 validation/region_map.csv（新建，db5bf4e1）：** utf-8-sig、CRLF，3 列 label、region、note，125 行：逐人表里出现过的 MB nationality_approx 加对照表对过去的 IMSLP 标签（"图用的分组"之前的原标签），对到联合国 M49 六大区（Europe 59、Asia 29、Latin America and the Caribbean 22、Africa 10、Northern America 3、Oceania 2）。照 M49 本身的划分（Türkiye、Georgia、Armenia、Azerbaijan、Cyprus 属 Asia）；M49 没有的（England 等 9 个地区、Kingdom of the Netherlands、Czechoslovakia、East Germany、Soviet Union、Taiwan、Hong Konger people、Korean people、Roman people、Friulian people、Gascon people、Slovincian people）按今天大部分领土所在的大区对，note 写明。Claude Code 凭知识写，note 都写 from general knowledge；用户没有逐条确认。
- **生成脚本 make_results_tables.py（7a5201be）新加三张表：** table8_regions.csv fc1029f5（五个语料库、IMSLP 钢琴曲表、两个中间名单，各三种国籍来源：只用 MB、只用 IMSLP 国籍分类、合并；六大区加 outside Europe，按 1/n 计，分母是该来源下有国籍的人数）；table9_pbscr100.csv fbb22d2b（PBSCR 100 位名单：配上 MB 94、MB 国籍 93、合并后有国籍 100，合并口径国家分布前 15 加 Other）；table10_representation.csv 71e8db81（五个语料库各大区比例对 IMSLP 钢琴曲表的倍数）。核对：各大区加起来等于有国籍人数；合并和只用 MB 的有国籍人数和 table1 相同（100 位名单除外）；100 位名单 MB Germany 33/100、没配 MB 6/100 和 new_corpora_step2.md E.2a 相同。100 位名单的 key 用 normalize_p839 解码（照抄 bias_wikidata_probe.py），100 个全在 PBSCR 全集里。table5 末尾加了 PBSCR 100 位名单 12 行（new_corpora_step2.md E.2c 的"100 位"一列），前 84 行不变：2dde8589。table1 到 4、6、7 不变。
- **画图脚本 make_results_figures.py（新建，e03a5ca0）：** 只读 results/ 的表，写 results/figures/ 的 10 张图（fig1_coverage、fig2_regions_by_corpus、fig3_regions_by_source、fig4_countries_by_corpus、fig5_brazil、fig6_long_tail、fig7_birth_years、fig8_pbscr_selection、fig9_giantmidi_disagreements、fig10_representation，各一个 PNG 200 dpi 和一个 SVG）和 results/figures/README.md（322255dd）。**项目平时用的 Python 3.13 没有 matplotlib，要用 C:\Users\Symin\miniconda3\python.exe 跑**（那里有 matplotlib 3.10.8；这次没有安装任何东西）。六大区颜色固定：Europe #257de0、Northern America #f47230、Latin America and the Caribbean #00b894、Asia #f2a600、Africa #ee7fac、Oceania #008a17；fig10 用以 1 为中点、按 log2 取色的红灰蓝（#ec4647、#efefef、#257de0）。
- **README：** results/README.md 加表 8 到 10 的说明（591080cd）；根目录 README.md 在 Key findings 下插入 fig1、fig2、fig10（646a87aa）。


### PBSCR 单独配对、错误率表、METHODS.md 和本文件更正（2026-11-26）

- **用途 A。** 不联网，不动 raw/ 和冻结的 14 个文件。改之前的版本在 archive/methods_fix_pre_2026-11-26/。
- **PBSCR 单独和 MB 配对（照用户 2026-11-18 的原则）：** 新脚本 stage1_composer_alignment_pbscr.py（ea42b004）写 out/stage1_composer/composer_map_pbscr.csv（9ce7c76b，3,729 行）。PBSCR 元数据有 IMSLP 的年份字段（每首取 Year/Date of Composition、First Publication、First Publication. 里第一个非空的，再用 first_year），17,785 首里 12,641 首有年份，3,726 个 key 里 2,741 个至少有一个，所以照 IMSLP 钢琴曲表的规则（阶段 1 按 source "IMSLP"，r3 两条规则照 IMSLP 的年份核对）。阶段 1 usable 1,714，r3 加 48，合计 1,762。
- **PBSCR 复核：** validation/pbscr_review.csv（1af59977，用户授权新建，11 行 reject；2026-11-27 起 13 行，见下一小节）：冻结的复核修正表里 source 是 imslp 或 giantmidi 的 reject，PBSCR 同一个 key 配到同一个 mb_gid 的；evidence 写原表行号。由 stage1_composer_alignment_pbscr.load_reviewed_pbscr 套用，套用后 usable 1,751（46.99%）。
- **和借用办法比**（bias_pbscr_matching_compare.py 1e0f09ec，报告 out/bias_chapter/pbscr_matching_compare.md 879bcd08，待复核表 out/bias_chapter/pbscr_new_only_for_review.csv 513f0fab）：同一位 1,698、配到不同的 0、只有新办法 53、只有旧办法 10（都是 PBSCR 里没有带年份的作品）、都没配上 1,965。只有新办法配上、又不在 IMSLP 钢琴曲表和 GiantMIDI 候选表里的 37 个待聊天里的 Claude 复核，现在照算。（2026-11-27 更正：37 个已全部复核，1 个 reject；比较的现行数字是同一位 1,699、只有新办法 52、只有旧办法 9，见下面 2026-11-27 的两个小节。2026-12-04 v28 更正：Wesly 撤销后同一位是 1,700，只有新办法 52、只有旧办法 9 不变，见第 0 节 v28。）
- **下游重跑：**（2026-11-27 又重跑过一次，现行指纹见下一小节）bias_nationality_merged.py（df323196）的 PBSCR 改用自己的配对，不再和 new_corpora_step2.md E.2a 核对；合并报告 ad923bcc、逐人表 eea1f984，其他六个名单的行逐字不变。PBSCR：MB 有国籍 1,623 → 1,654，合并后有国籍 3,131 → 3,139（84.25%），两边都有 1,629、不一致 163（分组后 38）。（2026-11-27 更正：现在合并后有国籍 3,138（84.22%），两边都有 1,630，不一致 163（分组后 38）。）**out/bias_chapter/new_corpora.md 和 new_corpora_step2.md 里 PBSCR 的配上数、MB 国籍、MB 出生年是借用办法时的数，报告不改；现行的数看 results/ 和合并报告。**
- **错误率：** validation/review_tallies.csv（59872c7e，用户授权新建，英文）照本文件原文抄复核结果。make_results_tables.py（7cb5bee8）新加 results/table11_error_checks.csv（c9a20f2e；Wilson 95% 区间，函数 wilson），table10 加 expected_if_like_imslp 列（cf65f1e0）；table1（1a507fa1）、table2（aa67b2cf）、table5（d3269b9b）、table8（d6e1cb34）只有 PBSCR 的行变；table3、4、6、7、9 不变。
- **图：** make_results_figures.py（05996451）：fig1 的 neither 改浅灰 #c2c2c2；fig4 显示前 10 名加和第 10 名并列的（MAESTRO 显示 13 个国家）；fig10 期望人数小于 5 的格子不上色、写 too few，其余写比率和"实际 / 期望"。results/README.md（04c98676）、results/figures/README.md（df7c7da9）跟着改。
- **docs/METHODS.md（fd9869c0）：** 3.7 重写（PBSCR 单独配对）；第 5 节和 8.7（2026-11-28 起是 8.8）用 table11 的数和区间；不一致人数主数字用分组后的；去掉"用户没有逐条确认"一类句子；第 10 节换成用户给的段落。
- **本文件：** 第 4、5、6、7 节里讲现状的旧值改成现值（注明 2026-11-26 更正）；非人名规则、"按名字配对必须有作品"、imslp_url 的范围照代码改正。

### PBSCR new-only matches reviewed, old IMSLP category names checked (2026-11-27)

- **Purpose A.** No network; raw/ and the 14 frozen files untouched. Earlier versions in archive/pbscr_review_pre_2026-11-26/.
- **Judgements of the 37 new-only PBSCR keys:** validation/pbscr_new_only_judgments.csv (e14b3a8c; new, authorised; copied verbatim from the user's table; judged by Claude (in chat), checked online 2026-11-26): correct 34, cannot judge 2 (Badajoz, João de; Kerzkowsky, Joseph; kept), wrong 1 (Adams, Arthur: MB entry is the blues guitarist born 1943; the PBSCR works Twilight Chimes, Intermezzo, Evening Bells, Polish Patrol are by Arthur Henry Adams).
- **validation/pbscr_review.csv** (54d537cd; 13 rows): the 11 rows of 2026-11-26 unchanged, plus the Adams, Arthur reject and the Szopski, Felicjan accept (carried over from frozen review table row 5, same key and gid). stage1_composer_alignment_pbscr.py (3def0d00): load_reviewed_pbscr supports accept (the frozen row must be an accept of the same key and gid; MB columns from the r2 map row; method review_accept); usable after review 1,751 (Adams out, Szopski in; Szopski is usable: Felicjan Szopski 1865-1939, MB nationality Poland).
- **Cross-check with MB ids on IMSLP pages (report only):** Danzi, Margarethe 70a732a0 and Bischoff, Hans 3ac2442e equal our matches. Badajoz, João de is matched to 88eb1c8f (João de Badajoz, no dates), not fc077d41 (Garci Sánchez de Badajoz); neither MB entry has an IMSLP link.
- **Old IMSLP category names in PBSCR keys (read only):** PBSCR's IMSLP nationality categories (3,114 keys) come from the saved 2026-11-21 IMSLP category crawl (out/bias_chapter/imslp_nationality_probe/responses.json, parsed with bias_imslp_nationality_probe.parse), looked up by the decoded PBSCR key letter for letter (bias_new_corpora.py main, bias_new_corpora_step2.py analyse, bias_nationality_merged.py main); not from PBSCR's own metadata. Of the 3,726 PBSCR keys, 137 are in neither list verbatim (new_corpora.md says 138 because it counts all 3,729 raw keys, including the non-person "Folk Songs, Welsh"); 7 of them match a list key after stage 1 normalize (e.g. Chaudoir, Felix ~ Chaudoir, Félix; Lopuska, Helena ~ Łopuska, Helena), 1 more only with the flipped form (Sveinbjörnsson, Sveinbjörn ~ Sveinbjörn Sveinbjörnsson). Looking categories up by the normalized key would give 3,122 keys with a category (3,123 with the flipped form too), against 3,114; not changed.
- **Near-key reject not carried over:** frozen review table row 109 rejects giantmidi "Möller, Carl" (gid 9a7b86f2), which equals PBSCR "Moller, Carl" after normalize, with the same gid. Not added to the PBSCR review: row 109 says the other key "Moller, Carl" of the same MB composer was kept; in the reviewed GiantMIDI map "Moller, Carl" is usable with 9a7b86f2; the PBSCR works under "Moller, Carl" are Danish (Aarhus Tappenstreg, Den gamle Vals), which fits Carl Møller (1877).
- **bias_nationality_merged.py rerun** (c630e262; PBSCR expected groups now 1654, 1484, 588); report 894afda6, persons table b06ba8c3; only the PBSCR rows of Adams, Arthur and Szopski, Felicjan changed. PBSCR: MB nationality 1,654 (unchanged), IMSLP only 1,485 -> 1,484, neither 587 -> 588, with a nationality 3,139 -> 3,138 (84.22%), both sources 1,629 -> 1,630, disagreements 163 (grouped 38), unchanged. make_results_tables.py and make_results_figures.py were not run; make_results_tables.py still checks the 2026-11-26 fingerprints of nationality_merged.md (ad923bcc), nationality_merged_persons.csv (eea1f984) and validation/pbscr_review.csv (1af59977), so it stops if rerun before those constants are updated. (2026-11-27 correction: the constants were updated and both scripts rerun; see the next subsection.)


### Final update: PBSCR frozen, error tables, figures, METHODS, READMEs (2026-11-27)

- **Purpose A.** No network; raw/, the 14 frozen files, all matches and all review results unchanged. Earlier versions in archive/final_update_pre_2026-11-27/.
- **Scripts that used to stop:** make_results_tables.py now checks the current fingerprints of nationality_merged.md (894afda6), nationality_merged_persons.csv (b06ba8c3) and validation/pbscr_review.csv (54d537cd). bias_pbscr_matching_compare.py (9dc46bc1) now requires every row of validation/pbscr_review.csv to come from the frozen review table (same key, gid and action) or from a "wrong" row of validation/pbscr_new_only_judgments.csv; any other row stops it. Run on 2026-11-27 with its outputs redirected to a temporary folder (deleted): same 1,699, only new 52, only borrowed 9, neither 1,966, review list 36; the difference from the stored report is exactly Adams, Arthur (rejected) and Szopski, Felicjan (accepted). **out/bias_chapter/pbscr_matching_compare.md and pbscr_new_only_for_review.csv were deliberately not overwritten: they are the record of the 2026-11-26 comparison and of the 37 keys that were reviewed.**
- **Frozen set:** see the 2026-11-27 table at the top of this section (23 files).
- **Tables (make_results_tables.py ea1867ef):** the Wikidata rows moved from table11 to new results/table12_wikidata_birthyear.csv (6ee87809; before review round 4 copied from wikidata_birthcheck.md sections 1, 1.1, 1.2; final from bias_wikidata_recount.py). table11 (dbcfdf6f) has two new rows: MB-side errors among the 1,459 composers comparable with the GiantMIDI-Piano composer list (0 wrong, Wilson 0.00 to 0.26; 10 cannot judge = 2 possibly a different person and 8 uncertain), and the PBSCR 37 (34 correct, 1 wrong, 2 cannot judge; no interval). table1 (dadcdf5f): SMD and MAPS notes now say "confirmed by the author" (2026-11-25, 2026-11-27); PBSCR merged 3,138 (84.22%). table2 cccc75f3, table5 84cad485, table8 0a0ab0cd: only PBSCR rows changed (the two persons). Other tables unchanged.
- **Side of the 16 nationality errors:** new out/bias_chapter/giantmidi_error_side.csv (7c73c2d0; judged by Claude Code from the notes of the classification): all 16 are errors in the GiantMIDI-Piano composer list; none is a wrong MB match or a wrong MB nationality, so no usable wrong match had to be listed.
- **Wikidata gaps kept:** new bias_wikidata_gap_kept.py (b31fd79a) writes out/bias_chapter/wikidata_gap_kept.csv (3fe85f78): the 29 final matches more than 10 years apart (IMSLP 4, GiantMIDI re-run 25) are exactly the 39 of wikidata_birthcheck.md section 3.1 minus the 10 rejected in round 4. METHODS used to say all 39 were checked on IMSLP; no record says so (only "checked one by one" and the 7 composers confirmed wrong), so METHODS now says only what is recorded.
- **Figures (make_results_figures.py 0e9a9ef5):** fig10 subtitle adds "Counts can be fractional: ..." and a gap before "outside Europe"; fig4 has no blank panel. fig1 keeps its source line (it reads table8_regions.csv) and its PNG is unchanged. Changed PNGs: fig4, fig10.
- **docs/METHODS.md (f00fbb38; 2026-11-28 correction: now 7a77a108, see the 2026-11-28 subsection):** status 2026-11-27, "the author" throughout, Claude (in chat) and Claude Code defined once; 3.6, 3.7, 3.9, 4.2, 4.5, 4.6, 5, 6.2, 6.3, 6.4, 9.2, 9.5 and 11 updated (see reorg_progress.md).
- **READMEs:** results/README.md (01a6083d), README.md (ecf2ec6b) and results/figures/README.md (40fc746a) (2026-11-28 correction: results/README.md is now 6bda1aa6 and README.md 2a23bc91; the figures README is unchanged): no "not confirmed row by row" sentences, "the author" instead of "the user", table 12 described; the figures README no longer shows the local Python path.
- **Current PBSCR numbers (2026-11-27):** 1,751 of 3,726 keys usable (46.99%); MB nationality 1,654; merged nationality 3,138 (84.22%); both sources 1,630, disagreements 163 (38 after grouping the 9 regions); IMSLP nationality category 3,114 (letter-for-letter lookup).

- **Era sources coverage (2026-11-27, read only):** new bias_era_sources.py (5c8b0b8a) writes out/bias_chapter/era_sources_coverage.md (093f7b1e): for the eight lists, composers with a merged nationality by M49 region (1/n weights) with each birth-year or era source (MB birth year, IMSLP period category, earliest work year, birth year in the list, Wikidata birth year), and comparisons with the MB birth year. No frozen file, results/, docs/ or README changed.
- **Era by region tables (2026-11-27):** era from IMSLP period categories (Ancient, Medieval, Renaissance merged into "Renaissance or earlier"), not MB birth year. New bias_era_periods.py (0ab19e38, reads the local MB database read-only) writes out/bias_chapter/era_periods_persons.csv (6ca629d8). make_results_tables.py (247df971) adds results/table13_era_region.csv (d04596df; eight lists, period by M49 region, weight 1/(n x m)) and results/table14_era_adjusted.csv (025db5e2; five corpora against the IMSLP solo piano list, overall and era-adjusted expected counts). Only MAESTRO's Vladimir Horowitz has no period among MAESTRO, SMD and MAPS. table1 to table12, docs/, READMEs and the 23 frozen files unchanged; earlier versions in archive/era_tables_pre_2026-11-27/.

### Docs for regions and eras (2026-11-28)

- **Purpose A.** Text only: no data, results/ table or figure, raw/ file or frozen file changed; no network. Earlier versions in archive/docs_era_pre_2026-11-27/ (folder name as given in the instructions; the round finished on 2026-11-28): docs/METHODS.md, README.md, results/README.md, validation/en/README.md, CLAUDE.md, reorg_progress.md, and the two SMD and MAPS tables for reference.
- **docs/METHODS.md (7a77a108):** 8.3 cites the M49 standard (United Nations Statistics Division, https://unstats.un.org/unsd/methodology/m49/) with its "statistical convenience" sentence and lists the conventions for Russia, Western Asia and Mexico; new section 8.4 Era (why not birth year, the 8 IMSLP period categories with IMSLP's ranges, joining, weights 1/(n x m), composers without a period, the 761 of 883 evidence, formulas of tables 13 and 14, results); old 8.4 to 8.7 are now 8.5 to 8.8 with all cross-references; overview item 6, section 7 last bullet and 9.2 (bias_era_sources.py, bias_era_periods.py) updated; section 11 items 18 to 20 (outside Europe is not non-Western; period categories are style labels; the reference is IMSLP in 2026). Ignatius Sancho is described as "born into slavery to African parents" rather than "born in Africa", because his birthplace is not certain.
- **Vladimir Horowitz in MAESTRO** (no IMSLP period category, left out; computed for METHODS from the same files and formulas, not in a table): counted in Early 20th century, MAESTRO outside Europe 2 against 9.3463 era-adjusted expected, ratio 0.2140; in Modern, 9.3197 and 0.2146; overall 2 against 15.0689, ratio 0.1327 in both cases.
- **SMD and MAPS tables (author's decision 2026-11-28):** out/bias_chapter/new_corpora/smd_composers.csv (26db15fb) and maps_prefixes.csv (d14619e3) are not changed and stay in the frozen set archive/frozen_2026-11-27/ (23 files, unchanged; no new frozen set). Reason: maps_prefixes.csv has no status column, and changing either file would change a frozen file. Instead, new English versions with one extra column author_check: validation/en/smd_composers.csv (de347828; 12 rows, all "confirmed by the author 2026-11-25") and validation/en/maps_prefixes.csv (c3dcdf2b; 25 rows "confirmed by the author 2026-11-27", bk and br "not assigned"); UTF-8 with BOM and CRLF like the originals; untranslated cells equal the originals row by row. validation/en/README.md (a00d81ba) describes them. bias_new_corpora.py and bias_nationality_merged.py do not read these CSVs (the merged script uses the constants SMD_SUGGEST and MAPS_PREFIX); bias_nationality_merged.py rerun with its outputs redirected to the scratchpad: persons table byte-identical (b06ba8c3), report identical except the run-time line; the frozen outputs were not overwritten.
- **READMEs:** README.md (2a23bc91): Key findings has a table of regions and outside-Europe ratios (tables 10 and 14) with five sentences and a Horowitz note; the Results paragraph names tables 13 and 14. results/README.md (6bda1aa6): sections for tables 13 and 14, "all fourteen tables". README.md "Current status" still describes the 2026-11-25 freeze; not changed in this round.
- **Chinese text left (report only, not changed):** README.md 3 lines (old Chinese file aliases), docs/history.md 378, results/README.md 1 (a report section title), validation/en/README.md 28 (translation tables), and the five original validation tables (manual_checked_vs_mb_review.csv 129, manual_checked_vs_mb_review_r3.csv 130, nationality_accuracy_judgments.csv 61, stage1_r3_review.csv 121, unmatched_audit_judgments.csv 34).

- **Inventory of judgement sources (2026-11-28, read only):** new report out/bias_chapter/judgement_sources_inventory.md (0b05d66f; written by a one-off script in the scratchpad, not kept in the project): every recorded judgement sorted into online source, project data or no source, plus mechanical or outside knowledge for the two mapping tables, and which judgements change matches, nationalities or regions. No data, table, figure or document changed.

- **Sources for data-affecting judgements, step 1 (2026-11-28, network: unstats.un.org, imslp.org, en.wikipedia.org; piano-midi.de refused):** saved responses in external/sources_2026-11-28/ (61 requests, 2,154,938 bytes; manifest.csv dcf1dcd9 with url, time, status, size and SHA-256; README.md 9ddca91f; scripts/fetch.py d7d041ce, scripts/build_sources.py 9a0ecc01). New files, built from the saved responses only: validation/region_map_sources.csv (8fb5e9fe; 125 rows; all 101 mechanical labels found in the M49 table with the same region; the 24 others quoted from Wikipedia, all support the current region), validation/imslp_category_map_sources.csv (ff05cf6d; 130 rows, all in the 2026-11-21 crawl; Basque people unclear), overrides/composer_overrides_sources.csv (786700f6; 16 MAESTRO roles: 11 yes, 1 no (Paganini / Liszt), 1 unclear (Cziffra), 3 not found), validation/review_extra_sources.csv (b8523c1e; Droste-Hülshoff and Rossini, IMSLP dates equal MB). MAPS (part D) not done: piano-midi.de answered HTTP 418 twice. No judgement table, data, frozen file, results/ or docs/ changed.

- **Sources step 1 follow-up (2026-11-28, no network):** overrides/composer_overrides_sources.csv (786700f6 -> cd899b3d): two new columns quote and checked_by; rows 11 (Horowitz Carmen Variations), 22 (Pletnev Nutcracker), 26 (Gryaznov Italian Polka) and 29 (Cziffra Flight of the Bumblebee) are now "yes" from a web check by Claude (in chat) on 2026-11-28 (pages not saved, noted per row); row 20 (Paganini / Liszt) stays "no", decision by the author pending (2026-11-30 note: decided by the author 2026-11-28, applied 2026-11-29; the row now cites LC no97072997) (Paganini has only this one MAESTRO row; crediting it to Liszt would give 43 MAESTRO composers, Italy 3 -> 2). New validation/en/maps_prefixes_sources.csv (eccd92f6; 27 prefixes incl. bk and br; UTF-8 with BOM, CRLF): raw/ has no MAPS MIDI files, so by the author's decision of 2026-11-28 all 270 MUS .mid files were read in memory from the zips in the external MAPS folder, as bias_new_corpora_step2.py does; none has a text meta event (only tempo and end of track), so every row is "not in file". Hawaii check (report only, read-only MB query): 2 composers with Hawaiian people (Ailau, Jack; Berger, Henry), both only in the GiantMIDI candidate list (2026 re-run), merged United States, Northern America; no composer in the eight lists has an MB area inside Hawaii (160 areas under Hawaii by part of). No data, judgement table, frozen file, results/ or docs/ changed. Earlier versions in archive/sources_followup_pre_2026-11-28/.

- **MAPS sources from archived piano-midi.de pages (2026-11-28, network: web.archive.org only):** 31 URLs (CDX listings and archived pages; 29 answered 200, schub.htm and schum.htm at :80 refused twice each, fetched again after a 5 minute pause without :80), 513,299 bytes, saved in external/sources_2026-11-28/maps_wayback/ (manifest.csv 24bf3445 with url, final_url with Wayback timestamp, time, status, size, SHA-256); scripts in external/sources_2026-11-28/scripts/: fetch_wayback.py 0300ba7c, parse_wayback.py 564ae9f4, build_maps_wayback.py 003019f6. Composer index: midicoll.htm of 20080623232736 (the 20090129085001 copy carries injected spam links); composer pages 2008-04 to 2008-09 (ravel.htm redirected to 2013, not used), Chopin page of 20001002013611 for chpn-e01 only. validation/en/maps_prefixes_sources.csv (eccd92f6 -> 25e23f9b): new columns quote, codes_found, codes_not_found, pieces_on_page; the MIDI check kept as meta_event_text and midi_source. All 160 piece codes found (chpn-p11-format0 only in the saved CDX listing); 25 assigned prefixes "yes"; br is Brahms (7 Fantasia, Opus 116, Nos. 2, 5, 6); bk is the Christmas page with five pieces by Heinrich Lichner, Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange; both stay "not assigned" (the author decided on 2026-11-24 not to verify them; assigning them needs the author's decision). What-if (report only, name-only matches): with br, MAPS 19 composers, Germany 7; with br and bk, 24 composers, 23 with a nationality, Germany 11 (Ferd. Keller has no key in any list); outside Europe stays 0. Earlier versions in archive/maps_wayback_pre_2026-11-28/.

### Frozen sets of 2026-11-29 and 2026-11-30 (added 2026-11-30)

- **Current frozen set: archive/frozen_2026-11-30/** (commit 09e9690; 186 files at their original paths plus MANIFEST.csv, SHA-256 前 8 位 0ecd6d14; status 112 new, 26 changed, 48 unchanged since 2026-11-29). It holds the data, judgement and override tables, pipeline scripts and results tables after the RDA rule. Earlier: **archive/frozen_2026-11-29/** (commit 0f52e5a; 72 files plus MANIFEST.csv 542ca3d7; 20 new, 39 changed, 13 unchanged since 2026-11-27), after the MAESTRO Paganini / Liszt change and the MAPS br and bk assignment. archive/frozen_2026-11-27/ (23 files, table above) is kept unchanged. Records: out/bias_chapter/data_change_2026-11-29.md and data_change_2026-11-30.md.
- **The 23 files of 2026-11-27, now** (2026-11-27 -> 2026-11-29 -> 2026-11-30; the other 13 are unchanged): out/stage3_composer_r3/composer_master.csv acaf0568 -> 62bf6292 -> 324742b5; composer_master_report.md 9595cdd6 -> e6d5a251 -> 22cd2727; out/bias_chapter/nationality_comparison_r3.md 00b345ac -> 2455d441 -> 3e5eea5c; out/bias_chapter/era_comparison.md 81199dc0 -> 4103fbae -> f9c58e86; stage3_composer_master_r3.py 54a06c2d -> e7f1db3c -> 43c5d694; bias_nationality_comparison_r3.py f71d5bf9 -> 6ebcbc3f -> 9b25fd39; bias_era_comparison.py 2e20a47d -> cefff475 -> 1b408cee; bias_nationality_merged.py c630e262 -> cf291eb4 -> e23749fa; out/bias_chapter/nationality_merged.md 894afda6 -> c98a20e8 -> ca916237; out/bias_chapter/nationality_merged_persons.csv b06ba8c3 -> 5d208200 (unchanged on 2026-11-30). The two SMD and MAPS CSVs (26db15fb, d14619e3) are unchanged.
- **Other files of the current set** (2026-11-30): overrides/composer_overrides.csv 2e93c45d (30 set_roles rows); overrides/composer_overrides_sources.csv 39194339; stage1_composer_alignment.py d466e8b8; stage2_work_alignment.py 46871e57; out/stage1_composer/composer_map_maestro.csv fc7ae104; bias_new_corpora.py f9454930 (MAPS_PREFIX with br and bk); bias_era_periods.py 7216cd2b; out/bias_chapter/era_periods_persons.csv 00ecbc60; bias_era_sources.py 9668184a; out/bias_chapter/era_sources_coverage.md f1c295b2; make_results_tables.py bb8235e5; validation/en/two_person_pieces_rda.csv 64d30782; validation/en/arrangement_rule_rda.md 6e153dda. All other fingerprints: MANIFEST.csv.
- **Current numbers:** MAESTRO 43 composers (33 by name, 10 by alias), all with an MB nationality and birth year; 2 outside Europe in table 10, 1 in table 14 (Horowitz has no IMSLP period category). MAPS 24 composers: 22 with an MB id, 21 with an MB nationality, 23 with a merged nationality (Ferd. Keller unidentified), 0 outside Europe. Master table 8,288 MB composers (unchanged).
- **Docs round of 2026-11-30 (this round):** figures fig1, fig2, fig3, fig4, fig5, fig7, fig10 redrawn from the frozen tables (make_results_figures.py not changed; it computes every label from the tables); README.md, results/README.md, docs/METHODS.md, validation/en/README.md and this file updated; no data file, pipeline script or results table changed. New document fingerprints: README.md 65a0063e, results/README.md 3e948231, docs/METHODS.md 9075bdcf, validation/en/README.md 252d0128 (f18b596f in archive/frozen_2026-11-30/; its translation tables now name only the English terms and their columns, so validation/en/ has no Chinese; this is the only file of the frozen set that now differs from its copy). Fingerprints of these four files written elsewhere in this file are historical. docs/METHODS.md: new section 3.10 (RDA rule, sensitivity) and limitations 21 to 24; the table 11 row for the 1,459 comparable composers is no longer cited as an error rate. Still not rerun and out of date: the outputs listed in data_change_2026-11-29.md section 8 (bias_new_corpora.py and bias_new_corpora_step2.py cannot be rerun as they are: they expect one composer per MAPS prefix; since 2026-12-03 they can, see v20 below).

### Source audit of judgement labels, Jack Ailau, full frozen set (2026-11-30, after commit 82b43a0)

- **Purpose A.** Network only imslp.org and en.wikipedia.org (part C). No judgement value, match, nationality, region, period or composer changed; the 14 results tables are byte-identical to archive/frozen_2026-11-30/. Report: out/checks/knowledge_labels_2026-11-30.md (bc509669). Versions before the change: archive/knowledge_labels_pre_2026-11-30/ (20 files). No file named NEW_CHAT_HANDOFF exists in the project; the wording on who judged the accuracy table and the agreed use is taken from this file (section 0, 2026-11-22 and 2026-11-23 entries).
- **Census (A):** 452 places in 32 files match the knowledge-type search (199 in judgement tables, the rest descriptions, the earlier inventory and two sources tables' check_type). Over 17 judgement tables: class (1) row-level source 696 rows, (2) rule 36, (3) knowledge label without a citable source 4, (4) no label and no source 530. No row of (3) or (4) enters nationality, region, period or composer attribution; rows counted in tables 7 and 11: classification r3 (3: lines 128, 130, 131; 4: 116 rows), accuracy judgements (3: line 38, Deppen), unmatched audit (4: 7 rows). Not in results: work_overrides 189, maestro_work_acceptance_run4 100, old classification 118. Every Chinese table in validation/ has an English copy.
- **Label changes (B), label columns only:** validation/region_map.csv note, 125 rows -> row of region_map_sources.csv and saved page (db5bf4e1 -> ec94acdf); validation/pbscr_new_only_judgments.csv judged_by line 29 Rossini -> review_extra_sources.csv line 3 (e14b3a8c -> 6023f849); validation/nationality_accuracy_judgments.csv line 38 Deppen -> "no citable source yet" (40397286 -> e374c915; English copy b3a37cb1 -> 36268c32); validation/en/maps_prefixes.csv column evidence renamed basis, 27 rows -> rows of maps_prefixes_sources.csv and archived pages (3201a044 -> 5b7e121f). validation/en/README.md (93500574) has the sentence on earlier versions and the judge and agreed use of the accuracy table; docs/METHODS.md (0b8eb0e4) new section 4.7 and rewrites of 3.6, 4.1, 6.2, 8.3 and limitation 23; README.md (f96f451b) Current status.
- **Pins changed:** bias_era_sources.py line 67 REGIONMAP db5bf4e1 -> ec94acdf (script now 465c1e96; its report era_sources_coverage.md 0e0dc4de, only two header lines changed); make_results_tables.py line 69 REGIONMAP db5bf4e1 -> ec94acdf, line 79 ACC_J 40397286 -> e374c915, line 85 PBSCR_JUDG e14b3a8c -> 6023f849 (script now cb02d716). make_results_tables.py rerun: 14 tables byte-identical. bias_pbscr_matching_compare.py rerun with outputs in a deleted temporary folder: same numbers as 2026-11-27. Not rerun: make_results_figures.py (inputs unchanged), bias_imslp_nationality_2022.py (already pins the pre-2026-11-25 accuracy table 9629124e).
- **Stopped, not changed:** validation/stage1_r3_review.csv line 6 (Droste-Hülshoff; label "凭知识判断，没查证", source exists in review_extra_sources.csv line 2) because stage3_composer_master_r3.py lines 347 to 350 compare the first 111 rows with archive/review_r6_pre/ cell by cell; validation/manual_checked_vs_mb_review_r3.csv lines 128, 130, 131 ("没有逐个查证") because bias_nationality_comparison_r3.py lines 751 to 758 compare section 6 and appendix A with archive/frozen_2026-11-27/nationality_comparison_r3.md (tried, the script stopped before writing; the two tables and the script were restored from archive/knowledge_labels_pre_2026-11-30/). Changing them needs those checks changed, which needs the author's decision.
- **Jack Ailau (C):** GiantMIDI re-run only; MB 00487d8e (1861-1894, no area, no MB nationality); IMSLP Hawaiian people -> United States (rule 3) -> Northern America. Saved in external/sources_2026-11-30_ailau/ (manifest.csv 1adaef00, 5 requests, all 200; scripts/fetch.py 95229fec): IMSLP page (Nationality Hawaiian, 1861 to 1894-01-17), Wikipedia search (no article on him), Mary Pitman Ailau ("a newspaper printer, musician and member of the Hawaiian Quintet Club", born 1855) and Kinoʻoleoliliha ("a printer and musician of Honolulu", 1860-1894). No birthplace found. METHODS limitation 23 rewritten: sourced facts, recorded value and its source, and the political territory or cultural region sentence; the "would be Oceania" inference removed. Henry Berger has the MB nationality United States. Basque: the inference about French Basques removed; METHODS now quotes the IMSLP category page (external/sources_2026-11-28/019) and the counts of the per-composer table (Basque people and no MB nationality: IMSLP list 8, GiantMIDI re-run 13, GiantMIDI-Piano composer list 3, PBSCR 4; none with French people).
- **Full frozen set (D): archive/frozen_2026-11-30_full/** with MANIFEST.csv (path, sha256, status relative to archive/frozen_2026-11-30/, changed or new in this round): all 186 files of archive/frozen_2026-11-30/, all of results/ (tables, figures, READMEs), README.md, docs/METHODS.md, CLAUDE.md, all of validation/en/, and every file changed or new in this round. 233 files: unchanged 180, changed 6, new 47. Files that existed before but were not in archive/frozen_2026-11-30/ (for example validation/region_map.csv, CLAUDE.md, the figures) count as new there. This is now the reference frozen set; archive/frozen_2026-11-27/, frozen_2026-11-29/ and frozen_2026-11-30/ are unchanged.

### Supervisor summary and basis wording (2026-12-02)

- **作者 2026-11-30 的决定（取代 2026-11-23 "国籍准确率抽样须写明判断人是聊天里的 Claude" 的规则；适用范围 2026-11-30 第二轮由作者更正，见下一小节）：** 对外的文字（要点、README.md、results/README.md、docs/METHODS.md）按依据描述判断：来源（存档页面、网址、仓库里的报告或表）、写明的规则，或 "no citable source yet"。"不写判断人"只针对 AI：不写某条判断是 AI 做的；作者核对或确认过的地方要写明作者，并给日期。AI 只在 docs/METHODS.md 第 4.7 节开头（"Use of AI"）和要点第 7 节各有一段，文字相同（作者给的原文）。表格里的 judged_by 一类的列不改；冻结的 results/ 表（table1、11、13）的 note 里仍写着谁核对或判断，results/README.md 写明了这一点。作者对数据和规则的决定（例如 RDA 规则、Paganini / Liszt）仍写 "author's decision"。
- **新文件：** docs/supervisor_summary_2026-12-02.md（给导师的一页英文要点）；out/checks/supervisor_summary_numbers_2026-12-02.md（要点里 70 个数字逐个对出处，全部一致）。
- **文档改动：** docs/METHODS.md（第 5 行、概述第 3 条、2.1 表 MAPS 一行、3.6、3.7、4.1、4.6 标题和第一条、4.7 新加 AI 段、依据说明、region_map 101 和 24（其中 20 个按今天领土所在大区的规则推定）、review_tallies、5.2、6.2、8.3、8.7、第 10 节、局限第 9 和第 23 条）；README.md 和 results/README.md 里按判断人描述的句子都改成按依据描述。Jack Ailau 一条：身份依据是存档的 Wikipedia "Mary Pitman Ailau"（导语写她 1881 年回到夏威夷后嫁给 John Keakaokalani Ailau，即 Jack Ailau；正文写婚期约 1883 年，卒于 1894-01-17，和 IMSLP 页相同）；出生年 IMSLP 1861、Kinoʻoleoliliha 条目 1860、Mary Pitman Ailau 条目 1855；规则 3 的原文取自 out/bias_chapter/nationality_merged.md（"规则 3 把历史或地区标签并进今天的国家"），对照表本身规则 3 各行的 note 是空的。
- **没改：** 数据、results/ 表和图、管道脚本、任何表格的 judged_by 列、archive/、raw/、external/。

### Docs round v2: AI paragraph, author checks, web sources saved, PBSCR 100 criterion, Polynesia (2026-11-30, after commit f102d3e)

- **Purpose A.** Network: imslp.org, en.wikipedia.org, doi.org, transactions.ismir.net (arxiv.org not needed). No judgement value, judged_by column, match, nationality, region, period or composer changed. Backups of the 22 files changed in this round (before the change): out/checks/backup_2026-11-30_v2/.
- **作者的决定（2026-11-30 第二轮）：** (1) AI 说明换成作者给的一段，要点第 7 节和 METHODS 4.7 "Use of AI" 一字不差；(2) "不写判断人"只针对 AI，作者核对或确认的写明作者和日期；(3) 复核表和 PBSCR 判断表里只记了网址的来源补存档，注明是事后存档；(4) PBSCR 100 的选人标准写进 METHODS 和要点，引用论文原文；(5) Polynesia 只在存档支持时保留；(6) table1、11、13 注释里写判断人的地方改为按依据描述。
- **作者核对恢复（f102d3e 删掉的）：** METHODS 3.6 MAESTRO（2026-11-26，当时 44 位；后来三处改动 2026-11-28、2026-11-30 作者决定）、SMD 2026-11-25、MAPS 18 位 2026-11-27、br 和 bk 2026-11-29；results/README.md SMD、MAPS 两条。另外 METHODS 6.2、README.md、results/README.md 写明分类表 12 行 2026-11-25 按作者当天的决定改。
- **网址存档：** external/sources_2026-11-30_docs/（manifest.csv 934a3e49；scripts/fetch.py e897b8b3，scripts/fetch_list.tsv；pages/ 94 个文件，全部 HTTP 200）。复核表 66 行、PBSCR 判断表 35 行的 evidence 共 109 处引用、95 个不同网址；cn.imslp.org 和 www.imslp.org 改在 imslp.org 抓（同一个 wiki）；cpdl.org、polskiekompozytorki.pl、encyclopedia.com 3 个不在允许域名里，没抓。validation/en/web_sources_archive.csv（f10b590e，109 行，UTF-8 BOM、CRLF）：supports_judgement yes 97 处、unclear 12 处（第二轮的三级口径；第三轮改为四级，见'Docs round v3'）；按行算 复核表 58/66、PBSCR 34/35 至少一处 yes；只有 unclear 的行：Larsen, Nils（第 19、28、42 行）、Sweeney, William（第 49、89 行）、Strauss, J.（59）、Massenet, J.（60）、Paoli, Francesco（104）、Speth, Johann（PBSCR 第 33 行，Wikipedia 现在写卒于 1728 年，判断表写 c.1720）。没有 no。两张判断表本身没改。
- **PBSCR 100 的选人标准：** 论文存档 pages/001_PBSCR_paper_doi.html（doi.org 跳转到 transactions.ismir.net 的正式发表 HTML 版；TISMIR 7(1), 2024, pp. 159-178；HTML 没有页内页码），第 4.1 节原文 "We first ranked all composers by the total amount of bootleg score data they have available on IMSLP. We then manually reviewed the ordered list of composers and selected the top 100, being sure to remove those who are not primarily composers (e.g., some people on the list were primarily arrangers and editors)."，和作者给的描述一致。写进 METHODS 2.1 表、3.7、8.6，results/README.md table6 一节，README.md Key findings，要点第 3 节。
- **Polynesia：** pages/002_wikipedia_Polynesia.html 写 Polynesia "is a subregion of Oceania"，信息框列 "Hawaii ( United States )"，正文 "the grouping includes the Hawaiian Islands"，所以 METHODS 局限第 23 条和要点那句保留，引用这份存档。
- **三张表的注释：** 由 make_results_tables.py 的字符串生成，改了 8 处字符串（cb02d716 -> 838e73f8），重跑：只有 note 列变（table1 2 格、table11 11 格、table13 48 格），其余单元格和另外 11 张表逐字节不变。指纹 table1_coverage.csv 9851afc5 -> c1d53499，table11_error_checks.csv dbcfdf6f -> db9295c9，table13_era_region.csv 6f6f90b6 -> d4957a26。没有脚本写死这三张表的指纹；make_results_figures.py 不读这三张表，没重跑（fig9 的图注里仍写着 "Classification judged by Claude (in chat), not confirmed row by row."，这一轮没改图）。
- **文档指纹（本轮之后）：** docs/METHODS.md 33a3bcfd，README.md f7f45251，results/README.md be98bbc8，validation/en/README.md 5da40307，docs/supervisor_summary_2026-12-02.md 3fa67999，out/checks/supervisor_summary_numbers_2026-12-02.md 99a773b1（85 个数字全部一致）。
- **新冻结集：** archive/frozen_2026-11-30_v2/（见 MANIFEST.csv，状态相对 archive/frozen_2026-11-30_full/）。这是现行的参照冻结集；11-27、11-29、11-30、11-30_full 不变。

### Docs round v3: fig9 caption, four-level supports_judgement (2026-11-30, after commit 0ca6c26)

- **Internal record (not for outward documents):** the supports_judgement column of validation/en/web_sources_archive.csv was filled by Claude Code on 2026-11-30 by comparing each judgement's stated reason with the archived page; the four values were introduced on 2026-11-30.
- **四级：** yes（理由里引自该页的事实都在页上）82、partial（关键事实在页上，次要事实不全）16、unclear（关键事实看不到，或网址没抓）11、no 0；MusicBrainz 一侧的事实不算。按行：复核表 看得到全部事实 51/66、至少看得到关键事实 58/66；PBSCR 判断表 24/35、35/35。从 yes 改为 partial 15 处（上一轮 notes 里已写缺什么的 7 处：Szopski、Thuillier、Groth、Wilson Frank、Möller、Chaudoir、Schoberlechner；这一轮细查又找到 8 处：Harrison Sadie、Emmerich Robert、Adams Arthur 的 IMSLP 页、Bischoff、Carl William Crane、Raison、Roberday、Zahn），从 unclear 改为 partial 1 处（Speth, Johann：生年 1664 和奥格斯堡管风琴师在页上，卒年页面写 1728、判断表写 c.1720）。
- **fig9：** make_results_figures.py 的图注改为 "Each row records its reason; 119 of the 130 rows have no citable source yet, so these counts are not yet checked conclusions."（130 取自表）。整个脚本跑到草稿目录，只把 fig9 的 PNG 和 SVG 拷回 results/figures/；其他图的 PNG 重画后逐字节相同，SVG 每次重画都会因内部 id 不同而变，所以没有替换，原文件不动。fig9 SVG 除图注外 22 个文字标签和改前相同。
- **还写着判断人、没改的（作者决定这一轮只报告）：** results/figures/README.md 第 3 行（"which Claude Code wrote"）和第 15 行（fig9 说明 "classification drafted by Claude (in chat)"）；results/table7_giantmidi_errors.csv 第 12 行 Charles Collin 的 note（"Checked by the user: ..."）。
- **文档：** docs/METHODS.md 4.7 网址存档一段、docs/supervisor_summary_2026-12-02.md 第 5 节（两种口径）和第一段的冻结集路径、validation/en/README.md 列说明。README.md、results/README.md 没有这些计数，没改。核对清单 87 个数字全部一致。备份在 out/checks/backup_2026-11-30_v3/。

### Docs round v4: figures README, table7 note, source of 119 (2026-11-30, after commit 6e578fa)

- **Purpose A.** No network; no data, match, nationality, judgement value, judged_by column or validation/ or overrides/ table changed. Backups: out/checks/backup_2026-11-30_v4/.
- **results/figures/README.md:** fig9 一行改成和 fig9 图注一致（"Each row records its reason; 119 of the 130 rows have no citable source yet, so these counts are not yet checked conclusions."）；第 3 行 "which Claude Code wrote" 照作者要求保留。其他图的说明逐个对过画图脚本和 results/README.md，没有不一致（fig4 MAESTRO 仍是 13 个国家，fig8 参考线 2.68%）。
- **table7 第 12 行 Charles Collin 的 note：** "Checked by the user" 改为 "Checked by the author"。这条 note 不是脚本写死的，是从 validation/en/manual_checked_vs_mb_review_r3.csv 抄的；判断表不能改，所以在 make_results_tables.py 里只对这一条做替换（断言正好一条、是 Charles Collin）。重跑：table7 只有这一格变（fc689cf7 -> 6656aa97），其余 13 张表逐字节不变；没有脚本写死 table7 的指纹。make_results_tables.py 838e73f8 -> 279a9cbf。分类表本身和 out/bias_chapter/giantmidi_error_side.csv 里仍写 "Checked by the user"。
- **make_results_figures.py：** 写死 119 的地方加了注释，指向 out/checks/knowledge_labels_2026-11-30.md 第 A.2 节第 72 行（"Class (3) or (4)" 一列）和附录 2 第 835 行；数值不变。画图脚本整个跑到草稿目录：10 张 PNG 和 results/figures/ 逐字节相同，图没有替换。
- **要点：** 第一段的冻结集路径改为 archive/frozen_2026-11-30_v4/；核对清单 87 个数字全部一致。
- **新冻结集：** archive/frozen_2026-11-30_v4/（MANIFEST.csv，状态相对 archive/frozen_2026-11-30_v3/）。这是现行参照冻结集；以前的冻结集不变。

### Table 7 sources (v5) (2026-11-30, after commit 2e81f59)

- **Internal record (not for outward documents):** the supports_judgement column of validation/en/table7_classification_sources.csv was filled by Claude Code on 2026-11-30 by comparing each stated fact with the archived source.
- **用途 A。** 网络只用了 imslp.org 和 en.wikipedia.org。没有改任何判断值、分类、配对、国籍；validation/manual_checked_vs_mb_review_r3.csv、out/bias_chapter/giantmidi_error_side.csv 和所有判断表、judged_by 列不变；table7 不变。备份在 out/checks/backup_2026-11-30_v5/。
- **存档：** external/sources_2026-11-30_table7/：manifest.csv（343 个请求：200 共 234、404 共 1（Alba_Rosa_Vietor）、429 共 10、因连续 5 次 429 记为没抓 98；429 都来自 Wikipedia API，之后改抓条目页）；pages/；mb_queries.json（本地 MB 只读查询：130 位的 area、begin_area、end_area、别名、URL，加 5 个按名字查的人）；scripts/（fetch.py、mb_query.py、facts.py（逐条事实和判断）、build_sources.py）。Wesly、Brahms 的 IMSLP 页引用以前的存档，没重抓。
- **结果：** 来源表 695 行（130 行分类 589 条事实、16 个错误 106 条）。130 行：supported 68、partly supported 55、contradicted 4、unsourced 3；16 个错误：6、8、2、0。contradicted 的 4 行（各一条事实被存档页否定）：Alberto Williams（'no connection with Ireland found'，条目有分类 Argentine people of Irish descent）、André Messager（Covent Garden '1901-1907'，条目说最后一年 1906）、Sergei Bortkiewicz（'Austrian citizen from 1925'，条目说 1926）、Amy Woodforde-Finden（'British parents'，条目说 American parents）。等作者决定，分类没改。Victor Herbert 的'生于都柏林'按顺序由 MB 支撑（yes），但存档的 Wikipedia 正文说生于根西岛。unsourced 3 行：Martín Lazare、Julius Benedict、Juan Morel Campos。table7 三个版本：全部 130（16/73/31/2/8）；只算 supported 68（6/46/8/1/7）；supported 加 partly 123（14/70/29/2/8）。报告 out/checks/table7_sourcing_2026-11-30.md。
- **fig9：** make_results_figures.py 不再写死 119，改为从来源表按同一规则算；图注改为四个计数。只重画 fig9（其他 9 张 PNG 逐字节相同，没替换）；SVG 除图注两行外 22 个文字标签不变。脚本开头说明和 results/figures/README.md 第 3 行'只读 results/ 的表'改为也读来源表（'which Claude Code wrote' 不变）。
- **文档：** README.md、results/README.md、docs/METHODS.md（4.7 新段、6.2、5.2 的一句、4.7 'Not changed' 一句、局限第 9 条）、results/figures/README.md、validation/en/README.md、要点（第一段改为 tables 1, 7, 11 and 13 和 v5 路径；第 5 节新加一条、改两条）。核对清单 96 个数字全部一致。
- **新冻结集：** archive/frozen_2026-11-30_v5/（MANIFEST.csv，状态相对 archive/frozen_2026-11-30_v4/）。这是现行参照冻结集；以前的冻结集不变。

### Table 7 sources, second round (v6) (2026-11-30, after commit 19a7e75)

- **作者的决定（2026-11-30）：** (1) 4 行 contradicted（Alberto Williams、André Messager、Sergei Bortkiewicz、Amy Woodforde-Finden）和 Victor Herbert：分类全部保留，只按存档来源改正理由，写进 validation/en/table7_author_corrections.csv（decided_by 写 the author）；(2) 涉及国籍、出生地、居住或工作地、入籍的事实，MusicBrainz 不能作唯一支撑，必须另有 IMSLP 或 Wikipedia（任何语言）的存档；MusicBrainz 只能单独支撑生卒年、身份、IMSLP 链接一类；(3) 16 个错误"错在哪一边"那条补 2020 年的证据；(4) 没有英文条目的作曲家可以用 IMSLP 页给出的其他语言 Wikipedia 条目。
- **Internal record (not for outward documents):** the rows appended to validation/en/table7_classification_sources.csv in this round (rechecks, the author's corrections as facts, wayback_2020 rows) were filled by Claude Code on 2026-11-30 from the archived pages; validation/en/table7_author_corrections.csv records the author's decisions as given.
- **做法：** 来源表前 696 行逐字节不变（指纹 00a0ff2d），末尾追加 123 行（共 819 行）：'Recheck of line N' 取代第 N 行的支撑；'Author correction ... replaces line N'（或 'added fact'）取代或新增事实；source_type wayback_2020 是 2020 年快照对"错在哪一边"那条的重查。判断口径：页面写了城市和国家（或用国籍称呼）记 yes，只写城市记 partial。两条标签事实（GiantMIDI 和 MB 各记了什么）是关于这两份记录的，仍用原来源。脚本 external/sources_2026-11-30_table7b/scripts/（fetch.py、facts_v2.py、build_sources_v2.py）；报告 out/checks/table7_sourcing_v2_2026-11-30.md。
- **抓取：** external/sources_2026-11-30_table7b/manifest.csv 54 个请求：IMSLP 10（全成功）、Wikipedia 各语言 32（成功 29：en 11 个中 8、ru 7、fr 5、de 4、nl 2、pt 2、et 1；en 的 Yury_Kochurov、Leonid_Polovinkin、Ivan_Shishov 是 404，改用俄文条目）、Wayback 12（全成功）。第一版 fetch.py 对 404 也重试，已改为只重试网络错误、429 和 5xx；两个抓取进程曾短暂并行，文件编号可能有重号，文件名不重。
- **结果：** 130 行 supported 64、partly 61、unsourced 5、contradicted 0（上一轮 68、55、3、4）；16 个错误 6、10、0、0（上一轮 6、8、0、2）。unsourced 5 行：Martín Lazare、Julius Benedict、Juan Morel Campos、George Washbourne Morgan、Alba Rosa Viëtor。table7 三个版本：全部 16/73/31/2/8；只算 supported 6/46/4/1/7（64）；supported 加 partly 16/69/30/2/8（125）。2020 年快照：8 位的分类含标签词（Williams 2019-07-07、Lenepveu 2019-04-07、Messager 2020-02-11、Poulenc 2020-05-08、Brahms 2020-03-03、Lachner 2019-07-07（只在 'The American Cyclopaedia' 里）、Rimsky-Korsakov 2020-02-28、Parry 2020-05-04）；Poldini 2020-11-29、Berners 2020-08-09 没有；Soro、Bucalossi 没有 2019 到 2021 年的快照；4 位没有英文条目。
- **table7：** make_results_tables.py 读更正文件，把 Williams、Messager 的 note 写成更正后的文字（断言正好这两条）；table7 6656aa97 -> 944f5709，只这两格变，其余 13 张表逐字节不变；make_results_tables.py 279a9cbf -> 6135ca17。分类表和 giantmidi_error_side.csv 本身没改。
- **fig9 和文档：** make_results_figures.py 的 table7_sourcing 按第二轮规则算；图注改为 64、61、5、0（after the author's corrections）；只重画 fig9，其他 9 张 PNG 逐字节相同，fig9 SVG 除图注两行外 22 个文字标签不变。README.md、results/README.md、docs/METHODS.md（4.7 新加 'Second round' 段，6.2、5.2、局限第 9 条）、results/figures/README.md、validation/en/README.md、要点（第一段 v6 路径；第 5 节两条）。"等作者决定"一类的话已删。核对清单 97 个数字全部一致。备份在 out/checks/backup_2026-11-30_v6/。
- **新冻结集：** archive/frozen_2026-11-30_v6/（MANIFEST.csv，状态相对 archive/frozen_2026-11-30_v5/）。这是现行参照冻结集；以前的冻结集不变。

### Table 7 sources, third round: places (v7) (2026-11-30, after commit 804b95f)

- **地名规则（作者早先定的，这一轮落实）：** 地名保留原文，同时归属到它今天所在的国家；归属要有来源：首选本地 MB 的地区层级（area 的 part of 关系，是关于地方的数据，不算循环），查不到或到不了国家的用该地的 Wikipedia 条目（英文优先）。理由里写到的历史所属（如"当时属于普鲁士"）另作一条事实，沿用原来的判断。
- **Internal record (not for outward documents):** the 24 rows appended to validation/en/table7_classification_sources.csv in this round ("City to country for line N") were filled by Claude Code on 2026-11-30 from the MusicBrainz area hierarchy (external/sources_2026-11-30_table7c/mb_area_queries.json) and the archived place pages.
- **做法：** 来源表前 819 行不变（指纹 3640dfd3），追加 24 行，共 843 行；"City to country for line N"和"Recheck of line N"一样取代第 N 行的支撑，同一行有几条时以最后一条为准（build_sources_v3.py、make_results_figures.py 和核对脚本都按这个规则）。抓取 external/sources_2026-11-30_table7c/：12 个请求，Wikipedia 地名条目 en 10（成功 9，Soposhyn 404）、uk 1、pl 1；manifest.csv；scripts/（fetch.py、mb_area_query.py、facts_v3.py、build_sources_v3.py）。validation/en/web_sources_archive.csv 没有这一类 partial，没有追加。
- **结果：** 24 条：19 条 yes，3 条仍 partial（Shaporin、Shcherbachyov、Veprik：出生地和工作地在两个国家），2 条 no：Korngold（Brünn 今属捷克，理由写 Austria）、Pabst（Königsberg 今属俄罗斯，理由写 Germany），等作者决定，判断没改。130 行：supported 73、partly 50、unsourced 5、contradicted 2（上一轮 64、61、5、0）；16 个错误不变（6、10、0、0）。table7 三个版本：全部 16/73/31/2/8；只算 supported 6/49/10/1/7（73）；supported 加 partly 16/67/30/2/8（123）。报告 out/checks/table7_sourcing_v3_2026-11-30.md。
- **fig9 和文档：** 图注改为 73、50、5、2（places by today's country）；只重画 fig9，其他 9 张 PNG 逐字节相同，SVG 除图注外 22 个文字标签不变。README.md、results/README.md、docs/METHODS.md（4.7 新加 'Third round' 段写地名规则，6.2、5.2、局限第 9 条）、results/figures/README.md、validation/en/README.md、要点（第一段 v7 路径；第 5 节一条）。核对清单 98 个数字全部一致。备份在 out/checks/backup_2026-11-30_v7/。
- **Wesly：** 结论见报告 out/checks/wesly_identity_2026-11-30.md；作者 2026-11-30 决定撤销 reject，见下一小节（v8）。
- **新冻结集：** archive/frozen_2026-11-30_v7/（MANIFEST.csv，状态相对 archive/frozen_2026-11-30_v6/）。这是现行参照冻结集；以前的冻结集不变。

### Table 7 fourth round and the Wesly reversal (v8) (2026-11-30 to 2026-12-01, after commit 99eb50c)

- **作者的决定（2026-11-30）：** (1) Korngold、Pabst 分类不变，理由写出当时和今天的地名（"born in Brünn, Moravia, Austria-Hungary (today Brno, Czech Republic)"；"born in Königsberg, East Prussia (today Kaliningrad, Russia)"）；(2) Shaporin、Shcherbachyov、Veprik 的 "now Russia" 拆成出生地和工作地，各写今天的国家；(3) IMSLP 的 Wesly 和 MB 条目 dde230c6 是同一个人，撤销三条 reject（stage1_r3_review.csv 第 115、122 行，pbscr_review.csv 第 11 行）；(4) 分类表第 38 行（Wesly）由存疑改为移民或出生地，理由用作者给的英文句子。
- **Internal record (not for outward documents):** the 13 rows appended to validation/en/table7_classification_sources.csv in this round were filled by Claude Code on 2026-11-30 from the archived pages and the MusicBrainz area hierarchy (out/checks/mb_area_maastricht_2026-11-30.json); validation/en/table7_author_corrections.csv lines 9 to 13 and validation/en/review_reversals.csv record the author's decisions as given.
- **A（不改数据）：** table7_author_corrections.csv 追加 5 行（共 12 行）；来源表追加 8 行。结果 130 行：supported 77、partly 48、unsourced 5、contradicted 0（这里已含 B 的第 38 行；上一轮 73、50、5、2）；16 个错误 6、10、0、0。table7 三个版本：全部 16/74/31/2/7；只算 supported 6/52/12/1/6（77）；supported 加 partly 16/70/30/2/7（125）。报告 out/checks/table7_sourcing_v4_2026-11-30.md，脚本 out/checks/table7_round4_2026-11-30.py。
- **B（改数据）：** validation/en/review_reversals.csv（新建，3 行）；两张复核表删掉这 3 行（stage1_r3_review.csv 前 111 行逐字节不变，076255a0 -> 0873bc2d，121 -> 119 行；英文版 455ef480 -> b142a8e1；pbscr_review.csv 54d537cd -> 10e709cc，13 -> 12 行）；分类表第 38 行和英文版改类别和理由（84913f4c -> 5730c937；0d64463f -> 93b3a0d1）。改了的写死值：stage1_r3_review.py REVIEW_SHA、EXPECTED_USABLE（3,067/26,879、8,113/127,214）；stage1_composer_alignment_pbscr.py after_review 1,752、EXPECTED_REVIEW_ROWS 12；stage3_composer_master_r3.py EXPECTED_USABLE_ROWS；bias_nationality_comparison_r3.py REVIEW_R3_SHA、EXPECTED_CATEGORY_R3（74、7）、CHANGED_IN_R3_TABLE 加 Wesly、NEW_MASTER_SHA、EXPECTED_NEW_NAT_DEN（2,831、7,455）、EXPECTED_NEW_USABLE，原来和 2026-11-25 以前报告、2026-11-27 冻结报告的逐节比较停用，改为和 v7 冻结的报告比，差异行数按节写死（WESLY_DIFF_2026_11_30，每一行都读过、都来自 Wesly）；bias_era_comparison.py NEW_MASTER_SHA、EXPECTED_USABLE；bias_wikidata_gap_kept.py EXPECTED 5/26、N_REJECTED 8；bias_nationality_merged.py FROZEN_2026_11_30、EXPECTED；bias_era_periods.py、bias_era_sources.py 指纹和 EXPECTED_MB_BIRTH；make_results_tables.py 指纹、FROM_PERSONS_2026_11_30（table1、table5 的 IMSLP 钢琴曲表和复现表两行改从逐人表数，断言和 new_corpora.md 正好差 Wesly 一人）、table3、table5、table12 的写死数。bias_new_corpora.py、bias_new_corpora_step2.py 没跑。
- **B 的结果（全部只差 Wesly 一人）：** usable IMSLP 3,066 -> 3,067、复现表 8,112 -> 8,113、PBSCR 1,751 -> 1,752；总表 8,288 -> 8,289 位；MB 国籍 2,830 -> 2,831、7,454 -> 7,455、PBSCR 1,654 -> 1,655；合并国籍三个名单 Belgium -1、France +1（大区仍是 Europe）；MB 出生年 1850-1899 +1；Wikidata 出生年核对相差 10 年以上留下的 29 -> 31（IMSLP 5、复现表 26）；table11 cannot judge 10 -> 9。变了的表：table1、2、3、5、7、8、11、12；table4、6、9、10、13、14 逐字节不变。重画 fig3、fig4、fig7、fig9（PNG 变了的才拷回）。备份在 out/checks/backup_2026-11-30_v8/。
- **C（只读）：** out/checks/nationality_by_source_2026-12-01.md（脚本同名 .py）：各名单合并国籍的来源构成，只用 MB、只用 IMSLP 国籍分类、合并三个版本的大区比例和欧洲以外倍数；20 个数和 results/ 逐个对上；结论在三个版本里都成立。
- **更正 2026-11-21 的记录：** 第 0 节'来历'和第 4 节 out/stage3_composer_r3/ 一条说 2026-11-21 确认 7 位 MB 作曲家配错，其中 Émile Wesly 一位是按生卒年不同判的；2026-11-30 作者认定是同一个人（作品和地区一致，MB 的生卒年没有存档来源支持；out/checks/wesly_identity_2026-11-30.md），三条 reject 撤销。现在 2026-11-21 那一轮的 reject 剩 8 行（6 位作曲家）。
- **文档：** README.md、results/README.md、docs/METHODS.md（4.5 加撤销的句子和依据，4.7 加 'Fourth round' 段，6.2、表 12、5.2 等的数）、results/figures/README.md、validation/en/README.md（指纹、第四轮和 review_reversals.csv）、要点（数和 v8 路径）。
- **新冻结集：** archive/frozen_2026-12-01_v8/（MANIFEST.csv，状态相对 archive/frozen_2026-11-30_v7/）。当时的现行参照冻结集；2026-12-01 起是 v9（见下一小节）。

### Nationality by source and release/ (v9) (2026-12-01, after commit e0a9407)

- **作者的决定（2026-12-01）：** (1) 国籍按作者 2026-11-23 的原则呈现：MB 国籍和 IMSLP 国籍分类是两个数据库，主结果分来源并列；2026-11-24 起的合并国籍（MB 优先，IMSLP 补）只作补充，并写明它的问题：基准和各语料的来源构成不同（IMSLP 钢琴曲表合并后有国籍的 8,329 人里 5,498 人只来自 IMSLP 分类，MAESTRO 43 人全部来自 MB），合并后等于用两把尺子比较，MAESTRO 的合并比值（总体 0.07、按时期 0.12）比任一单一来源都低；(2) 给外人看的文件集中到 release/，由脚本生成，不手改，内部工作文件留在原处；(3) make_results_figures.py 生成的现有图不进 release，等重新设计；(4) external/ 下存档的第三方网页不复制进 release，release 里只放来源清单。
- **用途 A。** 不联网；没有改任何配对、国籍、判断值、判断表或 judged_by 一类的列；results/ 原有 14 张表逐字节不变（和 v8 MANIFEST 对过）。备份在 out/checks/backup_2026-12-01_v9/（7 个文件）。
- **A：三张新表**（make_results_tables.py 新加一节，500196b1；新常量 NBS 指向 out/checks/nationality_by_source_2026-12-01.md，钉 66696d73）：results/table15_europe_share_by_source.csv 7eaa29d2（8 个名单 × mb、imslp、merged：有国籍人数、欧洲和欧洲以外占比、六大区人数和占比）；table16_outside_europe_by_source.csv 4191a429（5 个语料 × 3 个版本：欧洲以外实际数、总体和按时期调整的期望和比值，基准只用 IMSLP 钢琴曲表里有该来源国籍的人，期望小于 5 留空写 too few）；table17_romantic_by_source.csv e20330e1（8 个名单 × 3 个版本：Romantic 人数和欧洲以外占比）。脚本断言：每个数和 nationality_by_source 报告第 2、3、4 节逐个相同；每个版本和 table8 相同；merged 版本和 table13、table14 相同。全部通过。
- **B：文档**（主结论改成两个单一来源的范围，合并版放补充说明）：README.md 0a123063（顶部加 'Start here: release/README.md'；Key findings 第 2 条、地区表换成分来源的表、合并版补充段、图的说明 'being redesigned'；Results 段提 tables 15 to 17）；results/README.md 02970ae5（新节 'Nationality by source: tables 15 to 17'，三张表的说明；merged 一条加补充说明；顺手修了 v8 留下的一个缺右括号和 'with place names are kept' 的语法）；docs/METHODS.md 248783dc（概述第 5、6 条，第 1 节开头，6.4 改名 '(supplement)' 并加来历段：commit 429bea8，引 CLAUDE.md 第 0 节规则原文（中文原文加英文翻译），作者 2026-12-01 的决定和理由；8.3 新加 'By source' 两段；8.4 结果分成 by source 和 merged 两组；8.5 公式注明 merged 是补充）；docs/supervisor_summary_2026-12-02.md 53e720a5（第 2 节 Nationality、Expected and ratio 两条；第 3 节 1 到 3 条和 MAPS 一句；第 4 节 MAESTRO 一条和新加的合并版补充条；第一段冻结集路径改为 v9）。核对清单 out/checks/supervisor_summary_numbers_2026-12-02.md de039c1b：121 个数字全部一致、没有漏查的数字（核对脚本在草稿目录，不在项目里）。
- **C：release/**（make_release.py f118c81e，每次先清空 release/ 再生成）：39 个文件：README.md（入口，脚本里写死的英文）、MANIFEST.csv、summary/、methods/、results/（17 张表和 results/README.md，不含图）、validation/（validation/en/ 全部 16 个文件）、sources/sources_index.csv（external/ 下 9 个 manifest.csv 合并，713 行，其中 101 行没有存档文件（没抓到的请求），其余存档文件都在、SHA-256 和 manifest 一致）。检查报告 out/checks/release_check_2026-12-01.md：中文字符只有 methods/METHODS.md 第 435 行（6.4 引的规则原文，40 个字）；写判断人的列只有 decided_by（the author）和 author_check（confirmed by the author 加日期）；"Claude (in chat)" 出现在 validation/manual_checked_vs_mb_review_r3.csv note 列 3 处、validation/stage1_r3_review.csv evidence 列 19 处和 reason 列 1 处、validation/README.md 第 29、31、69、87 行 5 处；"Claude Code" 在 METHODS 第 293 行、要点第 65 行（都是 AI 说明段）、maps_br_bk_identification_log.md 6 处；那份 log 第 8 行另有 "Claude, in chat"。只列，没改。
- **CLAUDE.md 更正：** 第 4 节 out/stage3_composer_r3/ 一条的 8,288 和"去掉 7 位"改成现行数字（8,289 位、去掉 6 位，Wesly 2026-11-30 回到总表）和现行指纹。
- **新冻结集：** archive/frozen_2026-12-01_v9/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v8/）。当时的现行参照冻结集；之后是 v10（见下一小节）。

### Final wording before the presentation (v10) (2026-12-01, after commit 36402e7)

- **作者的决定（2026-12-01）：** (1) METHODS 6.4 删去中文原文，只留英文译文，注明 translated from the internal project notes；(2) 现有的图不出现在对外文档里，README.md 和 results/README.md 去掉图的嵌入和链接，只留 'Figures are being redesigned and are not included here.'；(3) 时期分布与国籍无关，另建 table18 按所有有 IMSLP 时期分类的作曲家算，要点的时期占比改引 table18；(4) validation/en/ 的英文副本按依据描述判断，不写判断人，不改判断值、分类和理由的事实内容，原表不改；(5) validation/en/maps_br_bk_identification_log.md 留在仓库，不进 release/；(6) 要点的数字核对脚本放进项目。
- **用途 A。** 不联网；没有改任何配对、国籍、判断值、validation/ 下的原表；results/ 原有 17 张表逐字节不变（和 v9 MANIFEST 对过，table7 也不变）。备份在 out/checks/backup_2026-12-01_v10/（13 个文件）。
- **table18：** make_results_tables.py（09b5e71c）新加 results/table18_period_share.csv e2273a46（8 个名单 × 6 个时期组：人数（m 个时期各 1/m）、占有时期分类者的比例和分母）。断言：只算有合并国籍的人时，人数和占比和 table13 的 composers、share_of_list 逐格相同。IMSLP 钢琴曲表 Romantic 54.22%（table13 是 52.78%），PBSCR 100 是 84.50%（两表相同）。
- **英文副本（validation/en/）：** 51 格改措辞：stage1_r3_review.csv reason 1 格（'judged by Claude (in chat) from general knowledge' 改为 'judged from general knowledge'）、evidence 31 格（19 格 '; judged by Claude (in chat)' 改为 '; judged from the entries listed there'，12 格 '(agreed by the user)' 改为 '(agreed by the author)'）；manual_checked_vs_mb_review_r3.csv note 10 格（3 格 Claude 改为 '(from general knowledge; not checked one by one)'，Charles Collin 'Checked by the user' 改为 'the author'，6 格第一人称改为按依据的说法）；manual_checked_vs_mb_review.csv note 9 格（同样的 Collin 和第一人称）。指纹：stage1_r3_review.csv b142a8e1 -> 4f4f87fd，manual_checked_vs_mb_review_r3.csv 93b3a0d1 -> 9a77fcd6，manual_checked_vs_mb_review.csv 611eefed -> 4b72e5cd；validation/en/README.md 19181abf（加了按依据描述的那句、指纹、第 29、31 行和两张译法表里写判断人的地方、br/bk 记录不进 release）。make_results_tables.py 第 67 行 EN_CLASS 93b3a0d1 -> 9a77fcd6；Charles Collin 的 note 不再需要替换（by_user 改为 by_author），table7 逐字节不变。
- **文档：** README.md eb8b96e1、results/README.md d1fd0dc9（图；table18 一节；'figure grouping' 改为 'country grouping'）、docs/METHODS.md 78f7ef3f（6.4 只留译文；概述到 table18；8.4 加 table18 一句）、要点 dfca9500（第 3 节第 3 条改引 table18；第一段路径 v10）。
- **核对脚本：** out/checks/check_supervisor_summary_numbers.py（7fced8fa），写 out/checks/supervisor_summary_numbers_2026-12-02.md（730eccd6）：121 个数字全部一致，没有漏查。
- **release/：** make_release.py（dd79963f）不复制 maps_br_bk_identification_log.md，release/README.md 写明它留在仓库；加 table18。39 个文件。检查 out/checks/release_check_2026-12-01.md：中文字符 0；写判断人的只剩 METHODS 第 293 行和要点第 65 行 AI 说明段里的 'Claude Code'；decided_by 和 author_check 两类列写的是 the author。
- **新冻结集：** archive/frozen_2026-12-01_v10/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v9/）。当时的现行参照冻结集；之后是 v11（见下一小节）。

### Basis labels in the English copies (v11) (2026-12-01, after commit 2336758)

- **作者的决定（2026-12-01，按 2026-11-30 的标注规则）：** 英文副本里上一轮改出来的 "from general knowledge" 一类说法不能作依据：已有来源的写指向来源；分类是 uncertain、认不出这个人的写 "not identified; no source found"，标签事实有来源的再加指向；没有任何来源的写 "no citable source yet"；对外文字不用 "general knowledge"。早先版本的起草依据由 validation/en/README.md 'Sources and labels' 一节那句交代。
- **用途 A。** 不联网；没有改任何判断值、分类、配对、国籍或 validation/ 下的原表；results/ 18 张表逐字节不变（和 v10 MANIFEST 对过，table7 也不变）。备份在 out/checks/backup_2026-12-01_v11/（15 个文件）。
- **英文副本（18 格，脚本逐格断言旧值、作曲家名和指向的来源行属于同一作曲家同一行）：** stage1_r3_review.csv 第 6 行 reason 改为 'source: validation/review_extra_sources.csv line 2'（该行是 Droste-Hülshoff，supports_current yes）。manual_checked_vs_mb_review_r3.csv note 9 格：Sauter 36、Stern 37、Ingle 105、Fernández 114 改为 'not identified; no source found; labels checked against the sources listed in validation/en/table7_classification_sources.csv lines …'（172 到 173、174 到 175、480 到 481、515 到 516）；Weyrauch 63 指向 295 到 298、735、830；Viëtor 126 指向 562 到 565、765、766，并写明出生地 partly supported、移居美国 no citable source yet；Okonsar 128、Bainton 130、Dulcken 131 指向 570 到 574、582 到 586、587 到 590。manual_checked_vs_mb_review.csv（旧版）note 8 格：同一作曲家指向当前分类表同一行的来源行，并注明 'the same row of the current classification, … line N'；Wesly 40 指向 176 到 178（标签和卒年）；Lachner 50 指向 216 到 222、725、727、784，注明存档条目没有提到美国。标签事实的来源是名单本身和本地 MB（source_type project data、local MusicBrainz query），所以写 'the sources listed in'，没有写 'archived sources'。
- **其他文字：** validation/en/README.md d98ff928（第 31 行、'Sources and labels' 第一句去掉 "(for example "general knowledge")"、Deppen 一条、'Not changed' 一条后面加英文副本现在的指向、译法表两行、第一人称一句、三个副本的指纹）；validation/en/arrangement_rule_rda.md 5a44ab29（'General knowledge is not used.' 改为 'Nothing else is used.'）；README.md 8ee1725b（Current status 两处和运行顺序：图正在重新设计、不在对外文件里）；docs/METHODS.md 0ae7ca2c（8.5 的 Figure 10 一句改为指向 table 10、14、16；4.7 里 4 处 "general knowledge"、"from knowledge" 改为 drafting label 的说法，因为 METHODS 进 release，要求为 0）。
- **指纹：** make_results_tables.py 第 68 行 EN_CLASS 9a77fcd6 -> dd343660（脚本 12982b0d）；副本 stage1_r3_review.csv 4f4f87fd -> 0d53586e，manual_checked_vs_mb_review_r3.csv 9a77fcd6 -> dd343660，manual_checked_vs_mb_review.csv 4b72e5cd -> f0701d2f。
- **核对和 release：** check_supervisor_summary_numbers.py（3e137dc1）121 个数字全部一致；make_release.py（90e3130c）的检查报告加了 'general knowledge' 一节；release/ 39 个文件，中文 0、"general knowledge" 0，写判断人的只剩 METHODS 第 293 行和要点第 65 行的 'Claude Code'。
- **新冻结集：** archive/frozen_2026-12-01_v11/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v10/）。当时的现行参照冻结集；之后是 v12（见下一小节）。

### README texts brought up to date (v12) (2026-12-01, after commit 5a7bec3)

- **用途 A。** 只改说明文字；没有改数据、判断表、results/ 表或管道脚本（make_release.py 只改了它写进 release/README.md 的文字和冻结集路径）。备份在 out/checks/backup_2026-12-01_v12/（9 个文件）。
- **README.md（232272f0）：** Key findings 第 1 条 29.2% 改为 29.3%（table1 3,067/10,485 = 29.25%，从原始分数舍入；Wesly 撤销后没改到）；Current status 的 Frozen data 改为"最早冻结于 09e9690、数据最后改动于 e0a9407、现行冻结集 v12"，新加"Changes since commit 09e9690"一条；Completed 里国籍一条改为分来源并列、合并作补充、18 张表，文档一条改为 2026-12-01 和 release/，"a census of judgements made from knowledge" 改为 "a census of judgements and their sources"；Known issues 里"四个标签仍写 general knowledge"改为"原表四行保留起草标签，英文副本给出来源"；覆盖表下的合并国籍说明、Names 一节加"2026-12-01 起只作补充"；Folders 表加 results/、release/、external/、out/checks/ 四行，validation/en/ 一行加 English-only 文件和按依据描述；演示用文件表加 results/ 和 release/ 一行，IMSLP 分类和 nationality_merged.md 两行加补充说明；Scripts 第 6 步加 make_release.py，'not to re-run' 和 Fingerprints 改为 e0a9407 和 v12。
- **results/README.md（d91729af）：** 开头一段补上 table1 的 IMSLP 钢琴曲表和复现表的配上数 2026-11-30 起从逐人表数，修了重复的 and；table1 Sources 同样补上；table2 的分组说明不再说"for figures"；table7 的来源报告改为四轮（现状看 v4）；table10、13、14 注明合并国籍是补充并指向 table16、17、18。
- **validation/en/README.md（4029d0fc）：** 开头说明本目录还有 English-only 文件；例外里加上 2026-12-01 起按依据写的格子；新加 "Other files" 一段（maps_prefixes_sources、maps_br_bk 记录、RDA 两个文件等）；译法表 "not checked one by one" 注明只到 2026-12-01。
- **release/README.md（由 make_release.py add80fe4 生成）：** Frozen data 一节改为最早冻结 09e9690、最后改动 e0a9407、09e9690 之后的改动清单、现行冻结集 v12。
- **要点（a4eec380）：** 第一段改为"最早冻结于 09e9690、最后改动于 e0a9407"并加 2026-12-01 的改动，路径 v12；第 5 节 29.2% 改为 29.3%。核对脚本（2435e89c）：29.3 改为直接对 table1 的原始分数（以前对的是 README 文字，所以没发现过时），e0a9407 用 git log 核对，提交号后面跟逗号也能识别。122 个数字全部一致，没有漏查。
- **release/：** 39 个文件，中文 0、"general knowledge" 和 "from knowledge" 0，写判断人的只剩 METHODS 第 293 行和要点第 65 行的 'Claude Code'。
- **新冻结集：** archive/frozen_2026-12-01_v12/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v11/）。当时的现行参照冻结集；之后是 v13（见下一小节）。

### Current frozen state and the IMSLP category count (v13) (2026-12-01, after commit 9ec795f)

- **用途 A。** 只改说明文字；没有改数据、判断表、results/ 表或管道脚本（make_release.py 只改冻结集路径常量）。备份在 out/checks/backup_2026-12-01_v13/（9 个文件）。
- **现行状态的说法：** docs/METHODS.md 开头 Status 一句和第 9.5 节改为"最早冻结于 09e9690、数据最后改动于 e0a9407（撤销 Wesly 的 reject）、现行冻结集 archive/frozen_2026-12-01_v13/"，9.5 保留 archive/frozen_2026-11-30/（186 个文件）作为历史并列出更早的冻结集。要点、README.md、release/README.md 已是"first frozen … last changed"的说法，只换路径。其他提到 frozen 的地方（METHODS 9.2 "For the frozen data"、9.3 的 14 个冻结文件、validation/en/README.md 的 frozen_2026-11-27 等）讲的是历史或当时状态，没改。
- **IMSLP 分类人数的口径：** README 覆盖表那一行（8,300、21,554、2,489、43）是"至少有一个 IMSLP 国籍分类"的人数（imslp_nationality_full.md，和 table4 的分母相同）；table15 的 imslp 版本（8,292、21,535、2,488、43）只算至少有一个能对应到国家的分类。差的人只有规则 4 的两个分类（validation/imslp_category_map.csv：Unaffiliated people、Other nationality people，merged_label 为空）：IMSLP 钢琴曲表 8 人（只有 Unaffiliated people 5 人，只有 Other nationality people 3 人：Bulloso, Alexander B.；Chou, Evans；Innominate；Kolland-Goldberg, Richard；Kolloff, Carl；Müller, Chr. O.；Saral, Ali Riza；Soccavo, Orlando，都没有 MB 国籍），复现表 19 人（13、6），GiantMIDI 作者作曲家表 1 人（Ali Riza Saral，Unaffiliated people），MAESTRO、SMD、MAPS、PBSCR 0。用逐人表 nationality_merged_persons.csv 算，和 table15、table4 对上。README 那一行改名 'At least one IMSLP nationality category'，表头说明写明和 table4 分母相同，表下加一段说明相差的人数和原因；results/README.md 的 table15 一节加同样的说明。
- **核对：** 核对脚本里 09e9690 的出处改为 METHODS 9.5 的新句子；122 个数字全部一致。release/：39 个文件，中文 0，"general knowledge"、"from knowledge" 0，写判断人的只剩两处 'Claude Code'；release/ 里的 09e9690 都写成"first frozen"，没有写成现行状态的。
- **新冻结集：** archive/frozen_2026-12-01_v13/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v12/）。当时的现行参照冻结集；之后是 v14（见下一小节）。

### List names (v14) (2026-12-02, after commit 0380587)

- **作者指出的问题（2026-12-02）：** "IMSLP solo piano list" 名不副实（抓的是 Category:For_piano）；GiantMIDI candidate list (2026 re-run)、GiantMIDI-Piano composer list、MAPS (MUS subset)、PBSCR (full metadata) 外人看不懂。
- **用途 A。** 不联网；没有改任何数值、配对、国籍、判断。备份在 out/checks/backup_2026-12-02_v14/（28 个文件）。
- **核实（只读，出处）：** IMSLP 外部文件夹的 imslp_crawler.py：第 54 到 59 行 get_category_titles 取 Category:For_piano 的成员；第 193 到 209 行 parse_wikitext 去掉 Instrumentation 含 arr、4 hands、2 pianos、duet、orchestra、strings 的页；输出文件名写死为 imslp_piano_solo.csv（第 13 行）。raw/imslp_piano_solo.csv 54,203 行、10,492 个作曲家（去掉非人名 10,485），最后修改 2026-10-14 18:08:21 +13:00，进 git 是 9ce94f5（2026-11-15 Initial commit）。GiantMIDI：作者仓库里的论文 v0.4（paper/，提交 120a16db，2020-10-12）第 3.1 节，第一步从 IMSLP 作曲家页解析曲名和作曲家（143,701 首、18,067 位，各种编制），之后才搜 YouTube、判断钢琴独奏；作曲家表在 manual_labels/（f00c0723，2021-11-02），"manually checked" 的说法出自作者代码 calculate_statistics.py 第 355 到 357 行 plot_nationalities 的说明；giantmidi_corpus.md 第 6.2 节引的论文原文 "we manually check ..." 在仓库里的 v0.4 论文里找不到，仓库里没有它的出处。PBSCR：存档论文（external/sources_2026-11-30_docs/pages/001）三部分：9 类有标签集、100 类有标签集、无标签的 IMSLP piano bootleg scores v1.1（论文 3.1 节："filter the full dataset by instrumentation tag label in order to compile a list of solo piano works"，29,310 首）；3.3 节说为这些作品抓了 IMSLP 元数据、放在作者仓库里（raw/PBSCR_all_metadata.json）。MAPS：MAPS 数据集文件夹里的 MAPS_doc.pdf（不在仓库里；字体编码，用 pypdf 抽文字后按 base-36 减 360 解码）：四部分 ISOL、RAND、UCHO、MUS，3.4 节 MUS 是 piano-midi.de 的曲子、每种录音条件随机 30 首，引用 Emiya、Badeau、David。MAESTRO：数据集文件夹的 README 只有 http://g.co/magenta/maestro-dataset，LICENSE 是 CC BY-NC-SA 4.0。SMD：数据集文件夹 SMD-piano_v2 只有 csv、midi，没有说明文件，仓库里也没有出处。
- **新名称：** IMSLP piano list (For piano category)；GiantMIDI-Piano candidate list (re-created 2026)；GiantMIDI-Piano candidate list (authors' 2022 release)；GiantMIDI-Piano composer table；PBSCR IMSLP piano metadata；PBSCR 100-composer labelled set；MAESTRO v3.0.0（表里；正文仍写 MAESTRO）；SMD；MAPS MUS part。
- **results/：** make_results_tables.py 加 LIST_RENAME 和 LIST_COLUMNS，write() 写表时只改 list、corpus、list_or_group 一列（拷贝，不改内部的行，脚本内部的核对仍用旧名）。和 v13 逐格比：535 格变，全部在名单列、全部等于新名；行数行序不变；table6、7、9 逐字节不变。名单列以外仍有旧名：table11 check 列 4 格 "IMSLP solo piano list"，table4 measure 和 note 列，table7 note 列，table10 表头 imslp_solo_piano_list_percent（按"只换这一列"没改）。
- **文档：** README.md、results/README.md、docs/METHODS.md、要点、make_release.py 按顺序替换旧名（脚本 scratchpad/v14_rename_docs.py）；METHODS 第 16 行 "reference list of solo piano music" 改为 IMSLP For piano 分类的说法；README 和 METHODS 第一次提到 imslp_piano_solo.csv 处写明文件名较旧、内容是 For piano 的抓取并列出过滤词；validation/en/README.md 只改第 31 行，译法表保留副本里实际用的旧名，并加一句说明。release/README.md 开头加 "The lists" 表（make_release.py 的 LISTS，人数在生成时读 table1、table9）。核对脚本：名单名换新，MAESTRO 查表时映射成 MAESTRO v3.0.0，"table 0.61" 不再当成表号，"re-created 2026" 算名单名；122 个数字全部一致。
- **release/ 检查（out/checks/release_check_2026-12-02.md）：** 中文 0；"general knowledge" 0；写判断人的只剩两处 'Claude Code'；"solo"：除文件名外，讲本项目名单的有 table11 check 列 4 格、table10 表头、validation/en/arrangement_rule_rda.md 第 3 行、maps_prefixes_sources.csv 第 37、45、62、63 行、review_reversals.csv 第 4 行（都是旧名，没改，见回复）；其余是 GiantMIDI 的 piano-solo 检测、RDA 规则 'not for solo piano'、Paganini 'Solo Violin'、网址等事实性用法。
- **新冻结集：** archive/frozen_2026-12-02_v14/（MANIFEST.csv，状态相对 archive/frozen_2026-12-01_v13/）。当时的现行参照冻结集；之后是 v15（见下一小节）。

### List names and sources (v15) (2026-12-02, after commit 2ea9d35)

- **用途 A。** 网络只用了作者允许的域名（doi.org、transactions.ismir.net、arxiv.org、magenta.tensorflow.org、zenodo.org、openreview.net、resources.mpi-inf.mpg.de、www.audiolabs-erlangen.de/.com、imslp.org）。没有改任何数值、配对、国籍或判断值。备份在 out/checks/backup_2026-12-02_v15/（31 个文件）。
- **A1 旧名：** make_results_tables.py（46890298）在 LIST_COLUMNS 之后加 TEXT_RENAME，写表时对所有文字格和表头替换（IMSLP solo piano list、GiantMIDI-Piano composer list、the 2022 candidate list、in the 2026 re-run、列名 imslp_solo_piano_list_percent）；脚本内部的核对仍用旧名。和 v14 逐格比：16 格加 table10 表头变，全部等于替换后的文字；其余 14 张表逐字节不变。新指纹 table4 e42e1515、table7 dc9326ba、table10 0aeebfb8、table11 bef3cf73。validation/en/arrangement_rule_rda.md 第 3 行（5a44ab29 -> 16bdbac2）、maps_prefixes_sources.csv 第 37、45、62、63 行 5 格（ef203856 -> 0fb5dd76）、review_reversals.csv 第 4 行 1 格（1de33679 -> 0c184d8f）；BOM、CRLF、其他格不变；没有脚本读这三个文件的内容或钉它们的指纹。
- **A2 措辞：** 六个文件（README.md、results/README.md、docs/METHODS.md、要点、validation/en/README.md、make_release.py）里每个名单第一次出现写全名，之后用短名：the IMSLP piano list、the GiantMIDI-Piano candidate list (2026)、the authors' 2022 candidate list、the GiantMIDI-Piano composer table、the PBSCR metadata、PBSCR 100、MAESTRO、SMD、MAPS MUS；定义名单的表格行（README 数据来源两张表、Names、METHODS 2.1 表、release 的名单表）保留全名。去掉双重括号（例如 'IMSLP piano list (For piano category) (reference)' 改为 'IMSLP piano list, the reference'）。全部前后对照在 out/checks/wording_changes_2026-12-02_v15.md（脚本同名 .py；433 处，含 B 和冻结路径的改动）。
- **B 出处：** 存档在 external/sources_2026-12-02_names/（manifest.csv af3d4661；scripts/fetch.py、fetch_list.tsv、fetch_list_imslp.tsv；pages/ 29 个）。GiantMIDI-Piano：TISMIR 5(1)，2022-05-12，doi 10.5334/tismir.80（pages/001），第 3.1 节 'As the automatically parsed meta-information of composers from the Internet is incomplete, we manually check the nationalities, births, and deaths for 2,786 composers.'，第 4.3 节 'The nationalities of 2,786 composers are initially obtained from Wikipedia and are later manually checked.'；arXiv 2010.07061 v3（2022-04-21，pages/002、003）有同样的句子。giantmidi_corpus.md 第 6.2 节引的句子在正式版第 3.1 节里（以前只是在仓库的 v0.4 论文里找不到），对外文件不用改成别的说法。MAESTRO：magenta 页（004）'We partnered with organizers of the International Piano-e-Competition for the raw data used in this dataset.' 和 'Repertoire is mostly classical, including composers from the 17th to early 20th century.'；Zenodo 4734828（005）Version 3.0.0，2020-11-30，maestro-v3.0.0.csv 的 md5 a58880e1… 和 raw/maestro-v3.0.0.csv 相同；论文 Hawthorne et al. ICLR 2019，arXiv 1810.12247 v5（007、008）；OpenReview 返回人机验证页（006，内容不可用）。SMD：MPI 页 HTTP 403（009）；AudioLabs MIDI 页（010）；Zenodo 13753319（011）Version 2.0，2024-09-12，文件 SMD-piano_v2.zip，页面写有更新的版本；论文（012，Müller, Konz, Bogler, Arifi-Müller；PDF 有 © 2011 ISMIR，网址文件名写 ISMIR-LateBreaking）'50 pieces or movements'。SMD-piano_v2 对应 Zenodo Version 2.0 的依据只有文件夹名和 zip 名相同、文件夹里 50 个 MIDI；zip 没有下载，没有逐字节比较。写进 make_release.py（509644dd）LISTS 的 Source 列，README.md 'Data sources and licences' 表和 METHODS 2.1 表。
- **C：** out/checks/maestro_metadata_errors_2026-12-02.md（fb4345ca；脚本同名 .py 2319fdfd，只读本地 MB）：MAESTRO 元数据错误 35 个标题、49 条录音（作曲家 4/4、目录号 27/39，其中舒伯特按乐章递增的 D 号 25/37、调性 4/6）；建议报告用 5 个：Debussy 名下的 Barcarolle Op. 60、Chopin 名下的 Eroica 变奏曲 Op. 35、Scarlatti 名下的 K. 576、Duport 变奏曲写成 K537（应为 K. 573）、Schubert D. 958 的乐章写成 D. 959 到 D. 961。
- **D：** 核对脚本 out/checks/check_supervisor_summary_numbers.py（3ca42ee0）：要点表格行改用短名，'PBSCR 100'、'candidate list (2026)'、'MAESTRO v3.0.0' 当名单名，'section 3' 当节号；122 个数字全部一致，没有漏查。release/ 39 个文件，检查报告 out/checks/release_check_2026-12-02.md：中文 0，general knowledge 和 from knowledge 0，写判断人的只剩两处 'Claude Code'（AI 说明段），'solo' 只出现在 GiantMIDI 的 piano-solo 过滤、RDA 规则、网址、曲名和 Paganini 'Solo Violin' 等，不指本项目的名单。make_results_figures.py 和 out/checks/nationality_by_source_2026-12-01.py 按旧名单名读表，v14 以后不改就跑不通，没跑。
- **新冻结集：** archive/frozen_2026-12-02_v15/（MANIFEST.csv，状态相对 archive/frozen_2026-12-02_v14/）。当时的现行参照冻结集；之后是 v16（见下一小节）。

### Figures and talk references (v16) (2026-12-02, after commit f299130)

- **用途 A。** 没有改任何数值、配对、国籍、判断值、results/ 的表、README、METHODS、要点或 release/。备份在 out/checks/backup_2026-12-02_v16/（还有旧脚本在 v13 表上画的 10 张图 old_script_on_v13_tables/，检查脚本要读）。
- **A1 盘点：** out/checks/figures_inventory_2026-12-02_v16.md（a164de0d，脚本同名 .py，读提交 f299130）：484 个图片或 PDF 文件，release/ 里 0 个；README、METHODS、要点、release 里没有一行写到图的文件名，只有 results/figures/README.md 写；10 张图都有旧名。
- **A2、A3：** make_results_figures.py（8bdfbc6d）用 ast 从 make_results_tables.py 读 LIST_RENAME、TEXT_RENAME（miniconda 没有 psycopg2，不能 import），图上用 v15 短名（基准写 'IMSLP piano list, the reference'）；新选项 --out-dir、--data-dir（存图前把用到的值写成 CSV）、--text-svg-dir。10 张图重画，文件名不变，没有引用要改。out/checks/nationality_by_source_2026-12-01.py（bb6ecfef）其实不画图，只写一份 Markdown；查表用 LIST_RENAME，报告仍用内部旧名（make_results_tables.py 按旧名读它并钉指纹），重跑后逐字节不变（66696d73，20 项核对全部相同）。
- **核对：** out/checks/check_figures_2026-12-02_v16.py（3acebcde）写 figures_check_2026-12-02_v16.md（fd7fcbb5）：0 个问题；figure_data_2026-12-02_v16/ 的 721 个单元格和 results/ 逐个相同，28 个图里算出来的值重算（图 9 图注 4 个计数和旧图注比）；v13 表和现在的表每一格除改名外相同；新图的非文字元素和旧脚本在 v13 表上画的逐个相同，数字文字相同；figure_text_check_v16/ 的 SVG 里旧名和 solo 都是 0。查出 results/figures/ 里图 1、图 6 的旧 SVG 是 Wesly 撤销以前画的（v8 只在 PNG 变了时才拷回；PNG 没变），这次重画后和表一致，图上印的数字不变。
- **release：** 重跑 make_release.py（在建 sources_2026-12-02_talk/ 之前），39 个文件和 f299130 逐字节相同；out/checks/release_check_2026-12-02_v16.md（cb72727c）。（make_release.py 会合并 external/ 下所有 manifest.csv；2026-12-03 起按文件夹名排除 external/sources_2026-12-02_talk/，见 v17。）
- **B 讲稿出处：** external/sources_2026-12-02_talk/（manifest.csv 29c3a6b9，29 个请求、28 个文件；scripts/fetch.py 9039b96d，多一列 content_type，跳转只在同一网站内跟）；docs/talk_references_2026-12-02.md（不进 release、不进 web_sources_archive.csv）。没取到：第 5、8、9、10、13 条（403 人机验证）、12（404）、18（跳到 dl.acm.org，没跟）、Crossref 的 HSR DOI（404）。C1、C2 支持，C4 支持（转述），C3、C6 部分支持，C8 支持（第 18 条未取得），C9 只有摘要，C5、C7 未取得。29 条引文由 out/checks/check_talk_references_2026-12-02.py（4aa426d2）在存档和所写页码上全部找到。
- **当时没改、等作者决定（2026-12-03 都已按作者的决定改，见 v17）：** README.md、docs/METHODS.md、要点、release/README.md 里的现行冻结集路径仍是 v15（本轮不许改这些文字）；results/figures/README.md 第 3、10、12、14、15、16 行仍有旧名；v15 写的 'the same sentences are in arXiv 2010.07061 v3'（make_release.py、release/README.md）不准确：v3 第 4.3 节是 'The nationality of 2,786 composers are initially obtained ...'，第 3 节也有大小写和拼写的小差异；图 9 'historical territory' 31/130 = 23.846%，表是 23.85，图按表再舍入印成 23.9（直接舍入是 23.8）。
- **新冻结集：** archive/frozen_2026-12-02_v16/（MANIFEST.csv，状态相对 archive/frozen_2026-12-02_v15/）。当时的现行参照冻结集；之后是 v17（见下一小节）。

### Open points of v16 (v17) (2026-12-03, after commit 02cd2ed)

- **用途 A。** 只处理 v16 报告里等作者决定的第 1 到 5 条；不联网；没有改任何数值、配对、国籍、判断值。备份在 out/checks/backup_2026-12-03_v17/（89 个文件）。
- **A 讲稿出处：** make_release.py（e064a4b6）加 SOURCES_NOT_INCLUDED，按文件夹名排除 external/sources_2026-12-02_talk/；sources_index.csv 仍是 742 行、10 个 manifest，逐字节不变。release/README.md 那一行改为 'archived as evidence'，MANIFEST 里 sources_index.csv 的来源说明跟着改。
- **B 冻结集路径：** README.md 3 处加 'Earlier frozen sets' 的终点 1 处、docs/METHODS.md 2 处、要点 1 处、make_release.py 的 FROZEN_SET，改为 archive/frozen_2026-12-03_v17/；核对脚本的排除项跟着改。
- **C 旧名：** TEXT_RENAME 加 4 条（make_results_tables.py 13c70b00）：'the 2022 list' 改为 'the authors' 2022 candidate list'（table4 有 3 格），table6 列名改为 composers_in_pbscr_metadata、composers_in_pbscr_100，table7 列名改为 nationality_in_giantmidi_piano_composer_table。按列名读的只有 make_results_figures.py 和 out/checks/check_supervisor_summary_numbers.py（57757042），已改；validation/、external/ 没有。新指纹 table4 36ba5623、table6 91b6435d、table7 0212a0b8，其余 15 张表逐字节不变。results/figures/README.md（5a9c0ffc）6 行改名。out/checks/check_figures_2026-12-02_v16.py 按旧列名读 v16 的数据，现在跑不通（KeyError），它和 figure_data_2026-12-02_v16/ 是 v16 的记录，由 v17 的脚本代替。
- **D：** release 名单表里 arXiv v3 的说法改为内容相同、措辞略有不同（3.1 节 'meta information'、'internet'；4.3 节写出原句 'The nationality of 2,786 composers are initially obtained ...'）。
- **E 图的舍入：** make_results_figures.py（3534af66）图 2、4、6、7、8、9 的一位小数百分比标签改为从计数算（pct_label）；印出来变的只有图 9 'historical territory' 23.9% → 23.8%，只换了图 9 的 PNG 和 SVG，其他 9 张 PNG 重画逐字节相同。核对 out/checks/check_figures_2026-12-03_v17.py（c0408453）写 figures_check_2026-12-03_v17.md（0b0e6fa8）：0 个问题，725 个单元格、56 个算出来的值（其中 28 个标签，另用逐人表的精确分数核对）。图 10 一个计数 360.25 印成 360.2，是正好一半时 Python 的取偶，不是二次舍入，没改。
- **核对：** 要点 122 个数字全部一致；release/ 39 个文件，7 个不同，逐个有来由（out/checks/release_check_2026-12-03_v17.md，1f19133d）。
- **查出、当时没改（2026-12-03 都已处理，见 v18）：** release/validation/ 的英文副本里仍有旧名单名（v14 决定保留）；bias_era_sources.py 按旧名单名查 table8（第 159 到 168 行），v14 改名以后那项核对会悄悄跳过。
- **新冻结集：** archive/frozen_2026-12-03_v17/（MANIFEST.csv，状态相对 archive/frozen_2026-12-02_v16/）。当时的现行参照冻结集；之后是 v18（见下一小节）。

### Open points of v17 (v18) (2026-12-03, after commit 4639eec)

- **用途 A。** 处理 v17 报告里没把握的第 1、3、4 条；不联网；没有改任何配对、国籍、判断值。备份在 out/checks/backup_2026-12-03_v18/（95 个文件）。
- **A 会悄悄跳过的核对（out/checks/silent_checks_2026-12-03_v18.md，a8ea7a82）：** bias_era_sources.py（281600be）原来按自己抄的旧名单名查 table8，v14 改名后 48 格只核对了 SMD 的 6 格；现在用 ast 读 LIST_RENAME，找不到就报错，48 格全部核对并通过；输出写在 out/checks/era_sources_coverage_2026-12-03_v18.md（473ac432），和原报告只差记指纹和时间的第 5 行，原报告没覆盖。另有 4 处同类（make_results_tables.py 的 table5 第 2 节核对和 table13 的预期人数，make_results_figures.py 图 4 的 Other 行，bias_imslp_nationality_2022.py 的 EXPECTED_HAS），都改成报错；bias_imslp_nationality_2022.py b5d27e56 -> 54ca475f，bias_imslp_page_dates.py（0af51756）里钉的指纹跟着改（这两个脚本本来就停在 2026-11-21 的冻结指纹上，没法跑，只编译和单独试了条件）。
- **B validation/ 的旧名对照：** validation/en/README.md（eb778279）开头加 'Names used in these files' 一节，由 out/checks/validation_names_2026-12-03_v18.py（b5efdb1d）从 LIST_RENAME、TEXT_RENAME 生成（--write 写，不带参数核对）；以后改名单名要重新生成。v17 数的 306 处全部在表里的旧名之内，新名都在 release/README.md 的 'The lists' 表里；其他文件逐字节不变。
- **C 舍入（out/checks/rounding_2026-12-03_v18.md，fd2b36d4）：** 新文件 half_up.py（47543a3a）：从 Fraction、整数或小数文字用 Decimal 的 ROUND_HALF_UP，拒收 float。make_results_tables.py（b6aa790b）、make_results_figures.py（69f8d65f）和要点核对脚本（1d74628a）都用它；从报告抄来的百分比先按报告自己的格式核对（report_pct、num_report），再从计数重算。变的只有两处恰好一半的：table6 第 20 行 Ukrainian people 1/32 = 3.125，3.12 -> 3.13（225f6ec3；图 8 这一条的长度跟着变；报告 new_corpora_step2.md 仍是 3.12）；图 10 的 360.25，360.2 -> 360.3。要点没有变。**以后写表和图的数字一律用 half_up。**
- **核对：** 表格和 v17 逐格比只有这 1 格变；图的核对 out/checks/check_figures_2026-12-03_v18.py（535ece4c）写 figures_check_2026-12-03_v18.md（98018da6）：0 个问题，725 个单元格、56 个算出来的值；换了图 8、图 10，其他 8 张 PNG 重画逐字节相同。要点 122 个数字全部一致。release/ 39 个文件，3 个不同（MANIFEST.csv、results/table6、validation/README.md；out/checks/release_check_2026-12-03_v18.md，09e04b51）。
- **当时没改、等作者决定（2026-12-03 都已处理，见 v19）：** README.md、docs/METHODS.md、要点、release/README.md 里的现行冻结集路径仍是 v17（本轮不含这一项）；METHODS 没写舍入规则；make_results_tables.py 的 write() 对不在 LIST_RENAME 里的名字照原样写。
- **新冻结集：** archive/frozen_2026-12-03_v18/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v17/）。当时的现行参照冻结集；之后是 v19（见下一小节）。

### Open points of v18, table 11 and the script index (v19) (2026-12-03, after commit 4eb8007)

- **用途 A。** 不联网；没有改任何配对、国籍、判断值。备份在 out/checks/backup_2026-12-03_v19/（93 个文件）。**作者的规则（2026-12-03）：每一轮都把写'现行冻结集'的地方改成本轮新建的冻结集。**
- **A：** make_release.py（7eb4a5c6）加必填参数 --frozen-set NAME；FROZEN_SET 和 CURRENT_FROZEN 列的 7 处（README.md 3、docs/METHODS.md 2、要点 1、release/README.md 1）必须等于 NAME，找不到也报错。以后每轮改 FROZEN_SET、这几份文档和 check_supervisor_summary_numbers.py 的排除项，再跑 `python make_release.py --frozen-set <名字>`。
- **B：** make_results_tables.py（ebde0142）的 write() 遇到既不在 LIST_RENAME、也不在 NOT_LIST_NAMES（8 个抽样或分组名）里的名单列取值就报错；table1 的备注按名单写全，名字对不上就报错。
- **C：** bias_imslp_nationality_2022.py（f76e679b）有自己的 EXPECTED_INPUTS（20 个文件）和 MB 快照核对，MAESTRO 的两个预期数改为 43（0f52e5a，作者 2026-11-28 的决定），加 --out；完整跑过一次，三个巴西数字不变，原报告 deb35b66 没覆盖（不带 --out 跑会覆盖它，make_results_tables.py 会停）。bias_imslp_page_dates.py 9376e8b9。报告 out/checks/imslp_2022_rerun_2026-12-03_v19.md。bias_authority_probe.py 还钉着 bias_imslp_page_dates.py 的旧指纹 9f9fc13e（v18 起就不符；它更早就停在 2026-11-21 的冻结指纹上）。（v20 起：两个脚本默认写到 out/checks/，旧指纹已更新，见 v20 小节。）
- **D：** docs/METHODS.md 8.2 加舍入规则一段（四舍五入，table 6 的 3.13 和 new_corpora_step2.md 的 3.12）。
- **E：** table11 删掉 1,459 位那一行（作者决定，不是错误率；results/table11_error_checks.csv e02a5d07，其余 10 行和表头不变）；results/README.md、METHODS 第 5 节和 5.2 跟着改，事实保留。
- **G：** docs/SCRIPTS.md（07af4503）：90 个 .py 的索引，Current pipeline 35、Produces reports still cited 42、Historical 13；README.md 开头有链接。没有移动、删除、改名任何脚本。以后新加脚本要补进去。
- **核对：** 其余 17 张表逐字节不变，图没有换（10 张 PNG 重画逐字节相同）；要点 122 个数字全部一致；release/ 39 个文件，6 个不同（out/checks/release_check_2026-12-03_v19.md，48c8c63c）。out/checks/check_figures_2026-12-03_v18.py 钉着 v17 的表，这一轮起会报 table11；下次改图要新做一份。
- **新冻结集：** archive/frozen_2026-12-03_v19/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v18/）。当时的现行参照冻结集；之后是 v20（见下一小节）。

### Open points of v19 (v20) (2026-12-03, after commit d4e7002)

- **用途 A。** 联网只有 E（Wikipedia、IMSLP、web.archive.org）和 G（imslp.org API）。没有改任何配对、国籍、判断值或类别；results/ 的 18 张表逐字节不变。总报告 out/checks/open_points_2026-12-03_v20.md。备份在 out/checks/backup_2026-12-03_v20/（216 个文件）。
- **A：** METHODS 8.2 改为 'Percentages, ratios and expected counts ...'。
- **B：** out/checks/check_figures.py（942932a1）不绑定轮次：从现在的表重画并核对，--against 可以和别的目录比。**以后改图用它，不用再做每轮一份的 check_figures。** 0 个问题（725 个单元格、56 个算出来的值）。
- **C、D、H（脚本重跑不再覆盖旧报告）：** bias_imslp_nationality_2022.py（363ef9b1）、bias_imslp_page_dates.py（72bedf2e）、bias_new_corpora.py（944759dd）、bias_new_corpora_step2.py（c66a56e5）都有自己的输入指纹清单，默认写到 out/checks/<名字>_<日期>，拒绝写原报告的路径；都跑通了。bias_authority_probe.py（ed24c1e7）、bias_authority_links.py（775db236）只改了钉的指纹。new_corpora 两份重跑和原报告只差 MAPS（18 变 24 位）和 Wesly 一人，被引用的数都不变；原报告保留（2026-11-23、11-24 版本）。另有 10 个脚本默认会覆盖已审或已验收的文件，超过 5 个，按作者的规定只列清单（总报告 C 节）。
- **E：** 表 7 缺来源的 5 行：Benedict、Morel Campos、Viëtor 变 supported，Morgan 变 partly，Martín Lazare 仍 unsourced。130 行 80、49、0、1（之前 77、48、0、5）；16 个错误 6、10、0、0 不变。只算 supported 6/54/13/1/6；supported 加 partly 16/73/31/2/7。来源表末尾追加 9 行（现 bf451eb5），存档 external/sources_2026-12-03_table7/，脚本和报告 out/checks/table7_round5_2026-12-03.py、table7_sourcing_v5_2026-12-03.md。两个英文副本的 Viëtor 一格改了（EN_CLASS dd343660 -> fb87d53c；旧版副本 15cf0e4f）。fig9 只有图注变。
- **Internal record (not for outward documents):** the 9 rows appended to validation/en/table7_classification_sources.csv in this round were filled by Claude Code on 2026-12-03 from the archived pages.
- **F：** 没有把知识当依据的写法（docs/history.md 是旧中文记录，没查），没改。
- **G：** bias_brazil_category_creators.py（35be84c2）和 out/bias_chapter/brazil_category_creators_2026-12-03.md（6e9dc368；不进 results/ 和 release/）：复现表带 Brazilian people 的 1,095 个 IMSLP 分类页全部取到首个版本，119 个用户，Lucas-coelho 860 页（78.54%）；2020-05-13 以前 235、当天 5、以后 855。和 2026-11-22 存盘的 80 页时间全部相同。页面创建者不等于乐谱上传者。
- **I：** docs/SCRIPTS.md（b8309a5f）：94 个 .py 按规则重新分组并写依据（文件和行号）：Current pipeline 68、Produces reports still cited 11、Historical 15；32 个换了组；没试过的脚本在项目外的副本里试跑，还剩 22 个没试（21 个要联网，1 个要 git 历史）。
- **核对：** 要点 123 个数字全部一致（比以前多 2026-12-03 一个）；release/ 39 个文件，10 个不同（out/checks/release_check_2026-12-03_v20.md）；external/sources_2026-12-03_brazil_creators/ 不进 sources_index.csv（SOURCES_NOT_INCLUDED）。out/checks/validation_names_2026-12-03_v18.py 默认覆盖自己的 v18 报告，其中两项比较绑定 v18 的文件，以后每次都会报差异；名单名一节本身一致（v21 起已改）。
- **新冻结集：** archive/frozen_2026-12-03_v20/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v19/）。当时的现行参照冻结集；之后是 v21（见下一小节）。

### Open points of v20 (v21) (2026-12-03, after commit 3f820f9)

- **用途 A。** 联网只有 B（en.wikisource.org）、C（web.archive.org）、E（imslp.org API）。没有改任何配对、国籍、判断值或类别；results/ 的 18 张表逐字节不变。总报告 out/checks/open_points_2026-12-03_v21.md。备份在 out/checks/backup_2026-12-03_v21/。
- **A：** 默认会覆盖已有文件的 7 个脚本（bias_unverified_sample.py、bias_unmatched_audit.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage2_acceptance_report.py、out/checks/table7_round4_2026-11-30.py、out/checks/validation_names_2026-12-03_v18.py）改成默认写带日期的新文件（r2、r3 写 out/checks/stage1_r2_<日期>/、stage1_r3_<日期>/），拒绝已有路径；table7_round5_2026-12-03.py 同样改了。r3 脚本里钉的 r2 脚本指纹 3e5e57f0 -> 43d766d5；r3 脚本现在 d2c92fca。第 4 节里这几个脚本的指纹是改之前的。external/ 的 3 个在 docs/SCRIPTS.md 标 Do not run（其中两个会把表 7 来源表截回第二、三轮）；bias_pbscr_matching_compare.py 没改，是 2026-11-26 的记录，会报错停下。
- **B、C：** 表 7 来源表追加第 866、867 行（现 10b70581）：Morgan 按存档的 Wikisource 'Woman of the Century/Maud Morgan' 升为 supported；Lazare 两个存档网址都是 403（该网址被 Wayback 排除），仍 'no citable source yet'，第 867 行列出试过的 13 个网址。130 行 81、48、0、1（之前 80、49、0、1），16 个错误不变；只算 supported 6/55/13/1/6。存档 external/sources_2026-12-03_table7b/，脚本 out/checks/table7_round6_2026-12-03.py，报告 table7_sourcing_v6_2026-12-03.md。fig9 图注的数和来源说法变了（加 Wikisource）。
- **Internal record (not for outward documents):** the 2 rows appended to validation/en/table7_classification_sources.csv in this round were filled by Claude Code on 2026-12-03 from the archived pages.
- **D（作者授权改 validation/ 原表）：** 两张分类表 Viëtor 一格的说明改成和英文副本同样的意思：manual_checked_vs_mb_review_r3.csv 5730c937 -> 1f8acdb3，manual_checked_vs_mb_review.csv c0074352 -> a467898e；类别和其他行逐字节不变。跟着改的指纹：bias_nationality_comparison_r3.py 971a0289 -> 93acf88e，bias_nationality_merged.py、bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_authority_probe.py、bias_authority_links.py。out/ 的报告没有重写，里面记的是当时的指纹。
- **E：** bias_brazil_category_creators_v21.py 和 out/bias_chapter/brazil_category_creators_2026-12-03_v21.md（不进 results/ 和 release/）：IMSLP 钢琴曲表带 Brazilian people 的 882 人（853 人在 v20 的 1,095 页里，另补取 29 页），Lucas-coelho 799 页（90.59%）；2020-05-13 以前 123、当天 5、以后 754。**引用时写明是哪张名单：78.54% 是 GiantMIDI-Piano 候选表（2026），90.59% 是 IMSLP 钢琴曲表。**
- **F：** external/sources_2026-12-03_manual/ 不存在，两篇论文未提供，C5、C7 没核对；make_release.py 已排除这个文件夹。
- **核对：** 要点 123 个数字全部一致；release/ 39 个文件，8 个不同（out/checks/release_check_2026-12-03_v21.md）；图核对 0 个问题（figures_check_2026-12-03_v21.md）；docs/SCRIPTS.md 97 个脚本。
- **新冻结集：** archive/frozen_2026-12-03_v21/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v20/）。当时的现行参照冻结集；之后是 v22（见下一小节）。

### The book behind the Wikisource page (v22) (2026-12-03, after commit 37c5065)

- **用途 A。** 联网只有 en.wikisource.org 一次（书的目录页，存档 external/sources_2026-12-03_wikisource/）。没有改任何配对、国籍、判断值或数字；results/ 的 18 张表逐字节不变。报告 out/checks/open_points_2026-12-03_v22.md。备份在 out/checks/backup_2026-12-03_v22/（112 个文件）。
- **A：** Morgan 的出生地（表 7 来源表第 866 行）来源写成原始出版物：A Woman of the Century，Frances E. Willard 和 Mary A. Livermore 编，Buffalo、Chicago、New York: Charles Wells Moulton，1893，第 521 页，accessed via Wikisource；来源表现 a1627d87。对外文字里的 Wikisource 改成 'A Woman of the Century (1893, via Wikisource)'（README、results/README、图的 README、METHODS、validation/en/README、图 9 图注）。**以后提到这条来源写原书，不写 Wikisource 作来源。** 中文分类表对应行没有写来源，没改。
- **B：** external/sources_2026-12-03_manual/ 仍不存在，三篇 PDF 未提供，C5、C7、C9 没有核对。
- **核对：** 要点 123 个数字全部一致；release/ 39 个文件，8 个不同（out/checks/release_check_2026-12-03_v22.md）；图核对 0 个问题，只有图 9 图注变（figures_check_2026-12-03_v22.md）；docs/SCRIPTS.md 98 个脚本。
- **新冻结集：** archive/frozen_2026-12-03_v22/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v21/）。当时的现行参照冻结集；之后是 v23（见下一小节）。

### Morgan entry and page number (v23) (2026-12-03, after commit 1e0043d)

- **用途 A。** 联网只有 en.wikisource.org 一次（扫描页 Page:Woman_of_the_Century.djvu/526，存档 external/sources_2026-12-03_wikisource_page/）。没有改任何配对、国籍、判断值或数字；results/ 的表和图都不变。报告 out/checks/open_points_2026-12-03_v23.md。备份在 out/checks/backup_2026-12-03_v23/（107 个文件）。
- **A：** 引文在 Maud Morgan 词条里，讲她父亲 George Washbourne Morgan；表 7 第 120 行就是 George Washbourne Morgan（名字、IMSLP 键、MB a1ca4d50、作曲家表第 174 行）。521 是印刷页码（扫描页页眉 'MORGAN. MORRIS. 521'），526 是 djvu 页号；肖像文件名里的 531 含义查不出。来源表第 866 行说明、METHODS 4.7、validation/en/README 写明词条是他女儿的；来源表现 8f4618c1。
- **B：** external/sources_2026-12-03_manual/ 仍不存在，三篇 PDF 未提供，C5、C7、C9 没有核对。
- **核对：** 要点 123 个数字全部一致；release/ 39 个文件，7 个不同（out/checks/release_check_2026-12-03_v23.md）；图核对 0 个问题、没有变化（figures_check_2026-12-03_v23.md）；docs/SCRIPTS.md 99 个脚本。
- **新冻结集：** archive/frozen_2026-12-03_v23/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v22/）。当时的现行参照冻结集；之后是 v24（见下一小节）。

### Lazare page and Morgan page number checked (v24) (2026-12-04, after commit 1229431)

- **用途 A。** 联网只有 www.svm.be 一次（存档 external/sources_2026-12-04_svm/）。没有改任何配对、国籍、判断值或数字；results/ 的表和图都不变。报告 out/checks/open_points_2026-12-04_v24.md。备份在 out/checks/backup_2026-12-04_v24/（106 个文件）。
- **A：** 作者提供的 SVM 网页（Martin Lazare，生卒日期和 IMSLP、MB 逐日相同）没有写钢琴家、法国或巴黎。来源表追加第 868、869 行（现 8ca17760）：'Belgian pianist' 仍 partial，'active in France' 仍 unclear。按 METHODS 4.7 的规则（每个关键事实都是 yes 或 partial 才算 partly）这一行仍是 unsourced，计数 81、48、0、1 不变；要不要改规则等作者决定（v25 起作者按 Parent 1907 改为错误，这条理由已撤回）。脚本 out/checks/table7_round7_2026-12-04.py，报告 table7_sourcing_v7_2026-12-04.md。
- **Internal record (not for outward documents):** the 2 rows appended to validation/en/table7_classification_sources.csv in this round were filled by Claude Code on 2026-12-03 from the archived page.
- **B：** 作者 2026-12-03 对照扫描图确认 Morgan 那条的印刷页码是 521，写进来源表第 866 行的说明。
- **查出、没改：** docs/METHODS.md 6.2（第 422 行）'emigration or birthplace 54' 应为 55（v21 漏改；results/README.md 是 55；v25 已改）。
- **讲稿出处 C5、C7、C9 由作者自己核对；external/sources_2026-12-03_manual/ 即使存在也不打开、不提交（作者 2026-12-03 的决定）。**
- **核对：** 要点 123 个数字全部一致；release/ 39 个文件，8 个不同（out/checks/release_check_2026-12-04_v24.md）；图核对 0 个问题、没有变化（figures_check_2026-12-04_v24.md）；docs/SCRIPTS.md 101 个脚本。
- **新冻结集：** archive/frozen_2026-12-04_v24/（MANIFEST.csv，状态相对 archive/frozen_2026-12-03_v23/）。当时的现行参照冻结集；之后是 v25（见下一小节）。

### Lazare changed to error, outward numbers check (v25) (2026-12-04, after commit 342e765)

- **用途 A。** 联网只有 archive.org（含 *.us.archive.org）和 imslp.org（存档 external/sources_2026-12-04_lazare/）。没有改任何配对和国籍。报告 out/checks/open_points_2026-12-04_v25.md。备份在 out/checks/backup_2026-12-04_v25/（118 个文件）。
- **L（作者 2026-12-04 的决定）：** 表 7 第 12 行 Martín Lazare 由移民或出生地改为错误（低），来源 Hortense Parent, Répertoire encyclopédique du pianiste, vol. 2 (Paris: Hachette, 1907), p. 170（扫描页 n209）。原来'在法国活动'的理由没有来源，已撤回。分类计数 错误 17、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 7；来源支撑 82、48、0、0；17 个错误 7、10；只算 supported 7/55/13/1/6。改了中英文分类表（36f4d981、a2582b12）、旧分类表的说明（18fb56a6、f6e1678d，类别不变）、out/bias_chapter/giantmidi_error_side.csv（e8682c60，17 行）、来源表（429e5425，885 行，新加第 870 到 886 行；第 52、770、865、867、869 行的事实标明已撤回）。脚本 out/checks/table7_round8_2026-12-04.py，报告 table7_sourcing_v8_2026-12-04.md。
- **Internal record (not for outward documents):** the 17 rows appended to validation/en/table7_classification_sources.csv were filled, and the scan images n209 and n210 were opened and read, by Claude Code on 2026-12-04; the author had not checked the scan images.
- **没把握：** 理由最后一句（除在巴黎学习外没有找到和法国有关的来源）按作者的要求算 yes；同类说法在 Souto、Lachner、Poldini、Saenger 四行是 unclear。照那个口径 Lazare 是 partly，计数 81、49、0、0。（v26：作者删掉了这句。）
- **国籍对比：** bias_nationality_comparison_r3.py（e43b0122）默认写 out/checks/nationality_comparison_r3_<日期>.md，拒绝已有文件；现行分类的报告是 nationality_comparison_r3_2026-12-04_v25.md（aecd2352），只有分类变。make_results_tables.py（aeace5b1）的 6.1 节核对读它。跟着改指纹的：bias_nationality_merged.py、bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_authority_probe.py、bias_authority_links.py（只编译，没有重跑）。
- **A、B：** METHODS 6.2 的 54 改 55；过时数字的清单 out/checks/stale_numbers_2026-12-04_v25.md。
- **C：** out/checks/check_outward_numbers.py（f8963a2b）：对外文字里的表 7 计数、来源支撑计数、MAESTRO 43、Ukrainian 3.13、1,459 和现行表比，make_release.py 每次先跑它，不一致就停。**以后改表 7 一类的数，或改写这些句子，要让它通过（句子改写了要同步改 EXPECTED_MIN 和模式）。**
- **核对：** 表 7 变，其余 17 张表逐字节不变；图只有图 9 变；要点 123 个数字全部一致；release/ 39 个文件，11 个不同（out/checks/release_check_2026-12-04_v25.md）；docs/SCRIPTS.md 105 个脚本。
- **新冻结集：** archive/frozen_2026-12-04_v25/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v24/）。当时的现行参照冻结集；之后是 v26（见下一小节）。

### Downstream reruns and Lazare wording (v26) (2026-12-04, after commit ef78993)

- **用途 A。** 联网只有 archive.org 一页（索引页 n25，存档 external/sources_2026-12-04_lazare/，README_2026-12-04_v26.md、manifest_2026-12-04_v26.csv）。没有改任何配对、国籍、类别、confidence 或计数。报告 out/checks/open_points_2026-12-04_v26.md。备份在 out/checks/backup_2026-12-04_v26/。
- **A：** bias_nationality_merged.py、bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_authority_probe.py、bias_authority_links.py 断网重跑，新报告 out/checks/*_2026-12-04_v26；和旧报告只差指纹、时间（2022 那份另有早已计入的 MAESTRO 44 变 43），逐人表逐字节相同。merged 和两个 authority 脚本现在默认写 out/checks/ 的带日期新文件、拒绝已有文件；两个 authority 脚本改用 bias_nationality_merged.FROZEN 的现行指纹，可以跑了（probe 不带 --offline 才写报告；存盘状态都是完成或停掉，不会联网）。make_results_tables.py（30bc1828）改读这四份新报告和 nationality_comparison_r3_2026-12-04_v26.md，18 张表逐字节不变。
- **B：** Lazare 理由末句按作者要求删掉（中英文分类表 15d13127、a6d15a86，giantmidi_error_side.csv 51301369，来源表 a96d0456 第 876、885 行标明已删除）；计数不变。脚本 out/checks/table7_round9_2026-12-04.py，报告 table7_sourcing_v9_2026-12-04.md。
- **C：** 索引那一行在扫描页 n25（印刷页 XVIII）：170 LAZARE (Martin) 1829-1897 Belge.，和 OCR 相同。
- **Internal record (not for outward documents):** the scan image n25 was opened and read by Claude Code on 2026-12-04; the author had not checked it.
- **D：** 分类表的 confidence 列在任何文档里都没有定义，Lazare 仍是 low，等作者定义。（v27：作者给了定义，Lazare 改为 high。）
- **E：** judgement_sources_inventory.md 和 table7_sourcing_v5、v6、v7 开头加了说明；external/ 的 facts.py 不改。
- **查出、没改：** METHODS 第 458、689 行的合并国籍不一致数还是 Wesly 撤销以前的（95/2,793、246/7,272、38/1,630，287、888、163；现行 96/2,794、247/7,273、39/1,631，288、889、164），check_outward_numbers.py 不覆盖。（v27 已改并加进检查。）
- **核对：** 表只有 table7 的 Lazare 一格变；图没有变；要点 123 个数字全部一致；对外数字 59 处一致；release/ 39 个文件，10 个不同（out/checks/release_check_2026-12-04_v26.md）；docs/SCRIPTS.md 107 个脚本。
- **新冻结集：** archive/frozen_2026-12-04_v26/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v25/）。当时的现行参照冻结集；之后是 v27（见下一小节）。

### Wesly leftovers and confidence (v27) (2026-12-04, after commit 8e7debe)

- **用途 A。** 作者说这是数据部分的最后一轮。联网只有 archive.org 三页（n1、n9、n10，存档 external/sources_2026-12-04_lazare/，README_2026-12-04_v27.md）。没有改任何配对、国籍、类别。报告 out/checks/open_points_2026-12-04_v27.md。备份在 out/checks/backup_2026-12-04_v27/。
- **A：** METHODS 里 Wesly 撤销（e0a9407）后漏改的数改正：合并国籍不一致 96/2,794（3.44%）、247/7,273（3.40%）、39/1,631（2.39%），原标签 288、889、154、164；MB 出生年 41.23%；配上 MB 29.25%。清单 out/checks/stale_numbers_2026-12-04_v27.md。check_outward_numbers.py（8fcb96f0）加了这些数，现在 69 处。
- **B：** 分类表 confidence 列的定义（作者给的）写进 METHODS 6.2 和 validation/en/README.md；Lazare 由 low 改 high（作者 2026-12-04）。17 个 error 高 14、中 3、低 0；130 行 高 71、中 47、低 12。指纹：f3538764、170a1022、giantmidi_error_side.csv a7bedc5c、来源表 5b5c61ad、bias_nationality_comparison_r3.py 89caa3e4、make_results_tables.py 5ee315f0。脚本 out/checks/table7_round10_2026-12-04.py，报告 table7_sourcing_v10_2026-12-04.md、nationality_comparison_r3_2026-12-04_v27.md。
- **C（停）：** 书名页是扫描页 n10，印刷部分没有年份，但紫色送存章下面像是 1907，所以年份注没改，等作者定。
- **Internal record (not for outward documents):** the scan images n1, n9 and n10 were opened and read by Claude Code on 2026-12-04; the author had not checked them.
- **核对：** 表只有 table7 变；图没有变；要点 123 个数字、对外数字 69 处全部一致；release/ 39 个文件，10 个不同（out/checks/release_check_2026-12-04_v27.md）；docs/SCRIPTS.md 109 个脚本。
- **新冻结集：** archive/frozen_2026-12-04_v27/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v26/）。当时的现行参照冻结集；之后是 v28（见下一小节）。

### Number trace of the outward texts (v28) (2026-12-04, after commit 4a12795)

- **用途 A。** 不联网。没有改任何配对、国籍、判断值或类别；results/ 的 18 张表和 10 张图和 v27 逐字节相同。备份在 out/checks/backup_2026-12-04_v28/（含改之前的 release/）。
- **A 追源：** out/checks/number_trace_2026-12-04_v28.csv（列 文件、行号、原句、数、这个数说的是什么、来源、重算值、状态）：README.md、release/README.md（make_release.py 生成）、docs/METHODS.md、results/README.md、results/figures/README.md、要点、validation/en/README.md 里抽出 1,571 个数字记号（日期、提交号、指纹、节号、行号、页码等先按规则遮掉），其中 235 个不是数据（节号、名单名 PBSCR 100、规则常数、阶段名、DOI、版本号、书的出版年等），单列在 out/checks/number_trace_excluded_2026-12-04_v28.csv 并写明原因；其余 1,336 个：match 1,179、history 152、mismatch 2、no_source 3。抽取、自动对源和逐行复核的脚本在草稿目录，没有放进项目。自动对源只按"值出现在段落引用的文件里"会配错格子（抽查 30 个错 5 个），所以改为三种：句子内从计数重算、按名单核对到表格单元格、其余逐行人工复核并重算。
- **B1（改了）：** docs/METHODS.md 第 199 行 1,699 → 1,700（PBSCR 自己配对和借用办法比，同一位：用 load_reviewed_pbscr 和复核后的两张对照表按 key 重算；Wesly 撤销后没改到）；第 478 行 17 → 16（GiantMIDI 作者作曲家表 usable、不在总表里的作曲家：现行 16，2026-11-30 冻结的总表上是 17；out/bias_chapter/era_comparison.md 第 6 行写 16）。
- **B2：** 没有。**B3（仓库里没有来源）：** README.md 第 190 行 238 和 30、release/README.md 第 19 行 30，出自 MAPS_doc.pdf 3.4 节（在 MAPS 数据集文件夹里，不在仓库）。
- **B4：** out/checks/check_outward_numbers.py 新加 computed()（148 个量，从 raw/、复核后的对照表、validation/、总表、逐人表和存盘的 IMSLP 分类重算）和 check_anchors()；锚点表 out/checks/outward_number_anchors_2026-12-04_v28.csv 由 out/checks/make_outward_anchors_2026-12-04_v28.py 生成：533 个（表格单元格 326、重算值 206、从两个计数算的百分比 1），只记数字前面的文字（数字写成通配）、第几次出现和来源，不记数值；没加进去的 648 个和原因在 out/checks/outward_number_anchors_not_added_2026-12-04_v28.csv（找不到唯一的单元格或重算值 393；来源是存档页、引文、旧报告或脚本常数 230；release/README.md 21，文字由 make_release.py 生成；抽查发现同值不同义的单元格 4）。现在 602 条全部一致（原来 69 条加 533）。run() 加了 data 参数（测试用）。改坏测试 out/checks/test_outward_anchors_2026-12-04_v28.py：种子 28 和 7 各改坏 3 个，6 个都报错，没有别的错。**以后改写有锚点的句子，check 会报 "number not found"，要重新生成锚点表（写新的带日期文件，改 ANCHORS 常量）。**
- **C：** make_results_tables.py 重跑，18 张表和 v27 逐字节相同；图用 out/checks/check_figures.py 重画核对（out/checks/figures_check_2026-12-04_v28.md）：0 个问题，10 张 PNG 和 v27 相同；要点核对写到新文件 out/checks/supervisor_summary_numbers_2026-12-04_v28.md：123 个数字全部一致；make_release.py --frozen-set frozen_2026-12-04_v28：release/ 39 个文件，4 个不同（MANIFEST.csv、README.md、methods/METHODS.md、要点），out/checks/release_check_2026-12-04_v28.md；docs/SCRIPTS.md 111 个脚本。
- **新冻结集：** archive/frozen_2026-12-04_v28/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v27/）。当时的现行参照冻结集；之后是 v29（见下一小节）。

### Check statements and current status (v29) (2026-12-04, after commit b194546)

- **用途 A。** 不联网。没有改任何数据、配对、国籍、判断值或类别；results/ 的 18 张表和 10 张图和 v28 逐字节相同。备份在 out/checks/backup_2026-12-04_v29/（含改之前的 release/）。
- **A（讲核对的句子）：** 清单 out/checks/check_statements_2026-12-04_v29.csv（39 处，文件、行号、说法、当前情况、状态、改动）。改了：现行冻结集名 v28 → v29（README 3 处、METHODS 2 处、要点 1 处、make_release.py）；release/README "Where the numbers come from" 重写（v28 追源的清单、三个 MAPS 文档的数在仓库里没有来源、check_outward_numbers.py 本次比了多少条、要点核对多少个数和最新报告；后两个数由 make_release.py 生成时从本次运行和最新的 supervisor_summary_numbers_*.md 取，不写死，新函数 summary_check）。补了追源的句子：README Completed 新一条、METHODS 9.3 新一条（1,336、612、123）、results/README 第 5 行那段末尾一句。
- **A5：** check_outward_numbers.py 新加 check_scale()：结果表张数（README 3 处）、追源的数（1,336，number_trace CSV 行数）、本检查的条数（本次运行算，含这些句子自身，现在 612）、要点核对的数（最新报告）、探查脚本核对的冻结文件数（14，bias_imslp_nationality_probe.FROZEN）、三个早期冻结集的文件数（186、23、72），共 10 条；SCALE_MIN 防句子丢失。改坏测试（草稿目录 v29/test_scale.py）5 处都报错。results/README 的 "eighteen" 是英文单词，没挂。
- **B（README 和 release/README 的现状句）：** 清单 out/checks/status_statements_2026-12-04_v29.csv（26 处）。改了：Lazare 的类别和 confidence 都在 2026-12-04 改过（README 3 处、make_release.py 2 处）；"Changes since 09e9690" 加上数字追源和核对（README、make_release.py 的 SINCE）；README 文件表里 out/bias_chapter/nationality_comparison_r3.md 写明是 2026-11-30 的版本、现行分类在 out/checks/nationality_comparison_r3_2026-12-04_v27.md 第 6 节和表 7；reorg_progress.md 写明只记到 2026-11-28；cleanup_inventory 写明是 2026-11-24 的清单。只列没改（要作者定）：Purpose B "after the conference"；presentation_index.md（2026-11-25 以后没更新）和 README "Files used for the presentation" 一节要不要保留。
- **C：** make_results_tables.py 重跑，18 张表和 v28 逐字节相同；check_figures.py（figures_check_2026-12-04_v29.md）0 个问题，图不变；要点核对 out/checks/supervisor_summary_numbers_2026-12-04_v29.md 123 个全部一致；check_outward_numbers.py 612 条全部一致（69 + 533 + 10）；make_release.py --frozen-set frozen_2026-12-04_v29：39 个文件，5 个不同（MANIFEST.csv、README.md、methods/METHODS.md、results/README.md、要点），out/checks/release_check_2026-12-04_v29.md；docs/SCRIPTS.md 仍 111 个脚本（check_outward_numbers.py 的说明和它的行号引用更新）。
- **以后：** 对外文字里写了核对规模的句子（结果表张数、1,336、612、123、14、186、23、72）由 check_scale 核对；check_outward_numbers.py 的条数变了，要改 METHODS 9.3 的数，release/README 的数自动生成。
- **新冻结集：** archive/frozen_2026-12-04_v29/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v28/）。当时的现行参照冻结集；之后是 v30（见下一小节）。

### Wording of four places (v30) (2026-12-04, after commit ac5b92f)

- **用途 A。** 不联网；只改文字。results/ 的 18 张表和 10 张图和 v29 逐字节相同。备份在 out/checks/backup_2026-12-04_v30/（含改之前的 release/）。
- **作者的决定（2026-12-04）：** README 第 69 行（IMSLP 计划"会后进行"）不改，会议还没开；README "Files used for the presentation" 一节保留。
- **改动：** README 第 137 行和第 244 行写明 presentation_index.md 是 2026-11-25 的工作索引、之后没更新、不含表 15 到 18，当前全部结果表见 results/README.md（presentation_index.md 本身没改）；METHODS 第 5、676 行和要点第 3 行改为 "the class and the confidence of one row of table 7"；release/README 的 Frozen data 一句写明 MANIFEST.csv 另有一行没有 SHA-256，是从 release/ 移除的 release/validation/maps_br_bk_identification_log.md（make_release.py 新函数 removed_rows_text 从最新冻结集的 MANIFEST.csv 读，和 REMOVED_EXPECTED 不同就停）；现行冻结集名 v29 → v30。
- **核对：** 锚点表不用重新生成（check_outward_numbers.py 612 条全部一致，改的句子没有碰到锚点）；要点核对 123 个全部一致（out/checks/supervisor_summary_numbers_2026-12-04_v30.md）；图 0 个问题（figures_check_2026-12-04_v30.md）；release/ 39 个文件，4 个不同（MANIFEST.csv、README.md、methods/METHODS.md、要点），out/checks/release_check_2026-12-04_v30.md；docs/SCRIPTS.md 111 个脚本（make_release.py 的行号引用更新）。
- **新冻结集：** archive/frozen_2026-12-04_v30/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v29/）。当时的现行参照冻结集；之后是 v31（见下一小节）。

### MAESTRO work alignment in release/ (v31) (2026-12-06, after commit f4fcfb4)

- **用途 B。** 不联网；没有改任何配对、国籍、判断值或分析结果；results/ 的 18 张表和图都不变。备份在 out/checks/backup_2026-12-06_v31/（9 个要改的文件，加 release_before/ 里改之前的 release/）。
- **作者的决定（2026-12-06）：** MAESTRO 作品层对齐（用途 B）放进 release/，和用途 A 分开：对齐结果放 release/work_alignment/，作者的核对决定放 release/validation/；METHODS 新一节、validation/en/README.md 新加的说明、release/README.md 文件表新加的行都不写数字（日期除外），数字只出现在 work_alignment/README.md，由 make_release.py 从文件算；新文字都加在各文件末尾；核对日期写 15–16 November 2026；不写准确率（97/100 是第四次运行的验收，不是现行结果）；note 列的标签只说来源并列条数；许可写 CC BY-NC-SA 4.0，出处是存档的 MAESTRO 页面 external/sources_2026-12-02_names/pages/004_maestro_magenta.html。
- **开工时发现：** release/methods/METHODS.md 在工作区里 2026-12-06 15:47 被改过（表格对齐、少一个空行；去掉空白后和 docs/METHODS.md 相同），不是项目脚本改的；make_release.py 重写 release/ 时覆盖了它，改过的那份在备份的 release_before/ 里。
- **文件：** validation/en/maestro_work_overrides.csv（overrides/work_overrides.csv 的逐字节副本，bdc2913a，189 行，全部 MAESTRO）；validation/en/README.md 末尾加一节 'MAESTRO work decisions (added 2026-12-06)'；docs/METHODS.md 末尾加一节 'Work-level alignment (MAESTRO)'（不写数字）；make_release.py 加 WORK_ALIGNMENT、work_alignment_readme()（列组必须正好覆盖两个文件的列，performance_year 必须逐行等于 MAESTRO 的 year，work_map 里的决定必须和 work_overrides.csv 相同，没有作品的组合必须正好是 reject 的那些，许可原句必须在存档页面里，否则停）、VALIDATION 一条、release/README.md 文件表末尾三行。
- **核对表的范围（写进 README 和 METHODS）：** 作者的核对表 archive/stage2_r5/work_overrides_proposed_maestro.csv 的 where_it_is_now 列：review_queue 162、auto_accepted_now 15；另有 2026-11-15 的 11 条和 Brahms 1 条。其余 667 个组合保留自动配对，没有逐条核对过。Brahms 那条 note 的 [sure] 是照同样格式写的，不是从核对表抄的。
- **冻结集名：** README.md 3 处（'Earlier frozen sets' 的终点改为 v30）、docs/METHODS.md 2 处、要点 1 处、make_release.py、out/checks/check_supervisor_summary_numbers.py 的排除项。要点里的冻结集名一改，release/summary/ 也跟着变（B5 列出的可变文件里没有它，是 B4 带来的）。docs/SCRIPTS.md：make_release.py 一条更新；27 处 make_release.py 第 338 行的引用改为第 404 行。
- **核对：** check_outward_numbers.py 612 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-06_v31.md 123 个全部一致；make_release.py --frozen-set frozen_2026-12-06_v31：release/ 43 个文件，7 处冻结集名一致，检查报告 out/checks/release_check_2026-12-06.md（中文 0、general knowledge 0）；原有 39 个文件里变的是 README.md、MANIFEST.csv、methods/METHODS.md、validation/README.md、summary/supervisor_summary_2026-12-02.md，其余和改之前的 release/ 逐字节相同；新增 4 个文件和来源逐字节相同。
- **新冻结集：** archive/frozen_2026-12-06_v31/（MANIFEST.csv，状态相对 archive/frozen_2026-12-04_v30/）：v30 的全部路径，加 overrides/work_overrides.csv、validation/en/maestro_work_overrides.csv、release/ 的 4 个新文件和本轮两份检查报告。当时的现行参照冻结集；之后是 v32（见下一小节）。

### Wording of the v31 additions (v32) (2026-12-06, after commit 9a9e9be)

- **用途 B 和对外说明。** 不联网；没有改任何数据、配对、判断值或结果表；results/ 的 18 张表和图都不变。备份在 out/checks/backup_2026-12-06_v32/（9 个文件和 release_before/）。
- **作者要求改 v31 回复末尾列的第 1 到 5 条（第 6 条标签不下定义，维持 v31 的决定）：** (1) work_alignment/README.md 的 Common terms 改为 'one row for each title that the author decided'，并说明没有决定的曲名不在表里；(2) release/README.md 'What the project is' 后加一段说明 work_alignment/ 属于第二个用途（选曲），不用于偏差分析；'Where the numbers come from' 末尾加一句：work_alignment/README.md 的数字不在追源表里，由 make_release.py 每次从文件算，对不上就停；make_release.py 开头说明加上 v31 起的 work_alignment/；(3) README.md 文件夹表 release/ 一行加上 work_alignment/；(4) validation/en/README.md 那条去掉连在一起的两组括号；(5) make_release.py 的检查报告改名为 out/checks/release_check_<日期>_<轮次>.md（轮次取 --frozen-set 最后一段）。v31 的 out/checks/release_check_2026-12-06.md 照规则不改名，保留原样。
- **冻结集名和行号：** README.md 3 处（'Earlier frozen sets' 的终点改为 v31）、docs/METHODS.md 2 处、要点 1 处、make_release.py、check_supervisor_summary_numbers.py 的排除项；docs/SCRIPTS.md 27 处 make_release.py 的行号 404 改为 414，make_release.py 一条的输出写成 release_check_<date>_<round>.md。
- **核对：** check_outward_numbers.py 612 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-06_v32.md 123 个全部一致；make_release.py --frozen-set frozen_2026-12-06_v32：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-06_v32.md（中文 0、general knowledge 0）；和本轮开始时的 release/ 比，变的是 README.md、MANIFEST.csv、methods/METHODS.md、summary/、validation/README.md、work_alignment/README.md，其余 37 个逐字节相同。
- **新冻结集：** archive/frozen_2026-12-06_v32/（MANIFEST.csv，状态相对 archive/frozen_2026-12-06_v31/）：v31 的全部路径，加本轮两份检查报告。当时的现行参照冻结集；之后是 v33（见下一小节）。

### Counts in the work_alignment README (v33) (2026-12-06, after commit ad93994)

- **用途 B 的说明文字。** 不联网；没有改任何数据或结果表。备份在 out/checks/backup_2026-12-06_v33/。
- **改动：** make_release.py 生成的两句：work_alignment/README.md 第一段 'which counts every number in it from the files' 改为 'which computes every count in it from the files'（日期等不是从文件算的）；release/README.md 'Where the numbers come from' 末句 'The numbers in ... counts them' 改为 'The counts in ... computes them'。README.md 没有这种说法；make_release.py 内部说明（第 14、443 行）不进 release/，没改。冻结集名改为 v33（README.md 3 处，'Earlier frozen sets' 终点改为 v32；METHODS 2 处；要点 1 处；make_release.py；check_supervisor_summary_numbers.py）。
- **作者的规则（2026-12-06）：** 以后每一轮，release/README.md 引用的要点数字核对报告文件名（out/checks/supervisor_summary_numbers_<日期>_<轮次>.md）跟着变，算作允许的变化，不用停。（这一轮先因为它停下问了作者。）
- **核对：** check_outward_numbers.py 612 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-06_v33.md 123 个全部一致；make_release.py --frozen-set frozen_2026-12-06_v33：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-06_v33.md（中文 0、general knowledge 0、em dash 0）；和 v32 比只有冻结集名、上面两句和要点核对报告的文件名变；results/ 不变。
- **新冻结集：** archive/frozen_2026-12-06_v33/（MANIFEST.csv，状态相对 archive/frozen_2026-12-06_v32/）：v32 的全部路径，加本轮两份检查报告。当时的现行参照冻结集；之后是 v34（见下一小节）。

### README rewritten for a general audience (v34) (2026-12-06, after commit f6a1dc8)

- **用途 A 的说明文字。** 不联网；没有改任何数据、配对、判断值或结果表；results/ 逐字节不变。备份在 out/checks/backup_2026-12-06_v34/（9 个文件和 release_before/）。
- **作者的要求（2026-12-06）：** 根目录 README.md 改成面向大众的说明（是什么、主要发现、从哪里开始、数据来源和许可、方法简述、局限、复现、引用），维护记录原样挪到新文件 docs/PROJECT_RECORD.md。
- **README.md（775b8edc）：** Key findings 改成短句（数字不变，表 7 的来源核对、合并国籍、Horowitz、四个名单覆盖率表放到 PROJECT_RECORD 的 "Notes on the findings"）；World regions 表原样保留；两张来源表合并成一张（名单、来源、日期、许可；许可只有 MAESTRO 有存档依据 CC BY-NC-SA 4.0，其余写 not recorded here）；新写 Method in brief、Limitations（4 条）、Reproducing、How to cite。
- **docs/PROJECT_RECORD.md（d780eda1）：** 开头两段新写（给维护者和细读者；路径相对仓库根目录），"Notes on the findings" 标题和一句开头新写，其余全部是旧 README 的段落（开头写明冻结集名每轮更新；提交 52fac3e 之后补了这一句，并在 README 方法简述里补了"SMD 和 MAPS MUS 的作曲家由人工指定、作者确认"）。逐段比对（out/checks/project_record_check_2026-12-06_v34.md）：旧 README 59 段，46 段原样在 PROJECT_RECORD，10 段原样留在 README，3 段（Current status、Scripts 里 'not to re-run'、Fingerprints）只差冻结集名（v33 改 v34，'Earlier frozen sets' 终点 v32 改 v33）。
- **检查：** 旧锚点表 README 的锚点 99 个：留在 README 29（World regions 表），挪到 PROJECT_RECORD 70。新脚本 out/checks/make_outward_anchors_2026-12-06_v34.py（0e82a8ef，不覆盖已有文件）把 v28 的 533 个锚点按原句在新位置重新定位（来源不变），并给新 README 短句里 v28 锚过的数挂上同一来源，写 out/checks/outward_number_anchors_2026-12-06_v34.csv（0712775c，536 个）和 outward_number_anchors_not_added_2026-12-06_v34.csv（61 个新 README 的数：60 个旧 README 也有、v28 也没挂锚点，1 个是许可名 CC BY-NC-SA 4.0 的版本号）。新 README 没有旧 README 没有的数据数字。check_outward_numbers.py（f0fc63ed）：FILES 加 docs/PROJECT_RECORD.md；ANCHORS 改成 v34 表；跟着必须改的两处：EXPECTED_MIN、SCALE_MIN 里 README 原来的下限移给 PROJECT_RECORD，README 按新文字设下限；check_scale 读的追源表原来由 ANCHORS 文件名推出，改成常量 TRACE（仍是 number_trace_2026-12-04_v28.csv）。现在 620 条 0 个问题（612 加 8：新锚点 3，新 README 的表 7 和 MAESTRO 语句 4，新 README 的 'results tables' 1）；METHODS 9.3 的 612 改 620。
- **引用改到新位置：** make_release.py（23dda5af）CURRENT_FROZEN 里 README.md 的三处改为 docs/PROJECT_RECORD.md；out/checks/check_supervisor_summary_numbers.py（3744aad6）四处 doc_line 和出处说明改为 docs/PROJECT_RECORD.md；docs/SCRIPTS.md（91b33a6c）第 17、89、94 行和 `README.md`:159（两处）、:92、:81 改为 PROJECT_RECORD 的行号 146、94、83，check_outward_numbers.py 的行号 124 改 127，加新脚本一行（112 个 .py，Current pipeline 83）。没改：out/checks/ 里旧轮次的记录（nationality_by_source_2026-12-01.py 的 'README.md (Key findings'、check_statements_2026-12-04_v29.csv、status_statements_2026-12-04_v29.csv）。
- **核对：** check_outward_numbers.py 620 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-06_v34.md 123 个全部一致；make_release.py --frozen-set frozen_2026-12-06_v34：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-06_v34.md（中文 0、general knowledge 0、em dash 0）；release/ 变的只有冻结集名、要点核对报告文件名、检查条数 612 改 620（release/README.md 和 methods/METHODS.md）和 MANIFEST.csv。
- **新冻结集：** archive/frozen_2026-12-06_v34/（MANIFEST.csv，状态相对 archive/frozen_2026-12-06_v33/）：v33 的全部路径，加 docs/PROJECT_RECORD.md、新锚点脚本和两张表、本轮三份检查报告。当时的现行参照冻结集；之后是 v35（见下一小节）。

### Links of PROJECT_RECORD and the AI sentence (v35) (2026-12-06, after commit 336565b)

- **说明文字。** 不联网；没有改数据、结果表、check_outward_numbers.py 或锚点文件；results/ 逐字节不变。备份在 out/checks/backup_2026-12-06_v35/（9 个文件和 release_before/）。
- **作者的规则（2026-12-06）：** 提交信息不加 Co-Authored-By 行，也不加任何署名 Claude 的行（第 2 节第 8 条）。
- **A：** docs/PROJECT_RECORD.md（fe4f06a1）的 10 个相对链接改成从 docs/ 出发（docs/METHODS.md 改 METHODS.md 5 处，docs/SCRIPTS.md 改 SCRIPTS.md，release/README.md、results/、results/README.md（2 处）前面加 ../），链接文字不动；删掉"路径相对仓库根目录"那段。开头介绍句跟着改了两处：'below the next paragraph' 改为 'below this paragraph'（那段删了以后原说法就不对了），并加上"链接目标改成从 docs/ 出发、Reproducing 加了半句"。
- **B：** Reproducing 一节 `musicbrainz-docker/` 后加 '(kept locally, not part of the repository)'，和 README 相同。
- **C：** README.md（8bdd1324）Method in brief 末尾加 AI 使用说明一句，指向 METHODS 4.7，用 METHODS 4.7 的说法（'written and run by Claude Code ... under the author's direction'）。
- **跟着改的：** 删掉一段后 PROJECT_RECORD 的行号前移 2 行，docs/SCRIPTS.md（50e65d64）里 `docs/PROJECT_RECORD.md`:146（两处）、:94、:83 改为 :144、:92、:81。冻结集名：PROJECT_RECORD 3 处（'Earlier frozen sets' 终点改 v34）、METHODS 2 处、要点 1 处、make_release.py、check_supervisor_summary_numbers.py。
- **G（只读）：** 66 个提交里 57 个带 Co-Authored-By（都是 'Claude Opus 5.5'），最早 dd24c12（2026-11-24），最晚 336565b（2026-12-06）；带 Claude-Session 的 0 个。没有改任何提交。
- **核对：** check_outward_numbers.py 620 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-06_v35.md 123 个全部一致；make_release.py --frozen-set frozen_2026-12-06_v35：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-06_v35.md（中文 0、general knowledge 0、em dash 0）；release/ 只有冻结集名、要点核对报告文件名和 MANIFEST.csv 里这三个文件的指纹变。
- **新冻结集：** archive/frozen_2026-12-06_v35/（MANIFEST.csv，状态相对 archive/frozen_2026-12-06_v34/）：v34 的全部路径，加本轮两份检查报告。当时的现行参照冻结集；之后是 v36（见 'New commit ids in the outward files (v36)'）。

### Claude co-author lines removed from the commit messages (2026-12-07, after commit 0c7d0d2)

- **作者同意改写已有提交的说明（只这一轮）。** 不改文件内容；README 的 AI 使用说明照留。不联网，只为装 git-filter-repo 访问了 PyPI。
- **改写前（A）：** 工作区干净、没有 stash；只有 main，没有 tag；origin 是 https://github.com/superbowyiming/Corpus-Aligned-MusicBrainz.git；origin/main 停在 6b59df0，所以 67 个提交里 66 个上次 fetch 时已在 GitHub，0c7d0d2 只在本地。署名行只有一种：'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'，57 次，57 个提交（736bea6 到 6b59df0）；没有 Claude-Session 或 'Generated with Claude Code'。67 个提交的 author 和 committer 都是 superbowyiming（GitHub noreply 邮箱）。
- **备份（B）：** E:/Corpus-Aligned-MusicBrainz_before_rewrite_2026-12-07.bundle（--all，git bundle verify 通过），SHA-256 45084dfc3659b5d58c21b36c00786c76798c90f4c0423f50d04e46e22acaa745。仓库里没有留备份分支或 tag。
- **改写（C、D）：** git filter-repo（pip 装的，版本 a40bce548d2c）--message-callback，只删整行的署名行和末尾多出的空行；跑完把 origin 原样加回（origin/main 的远程跟踪引用被 filter-repo 删了，下次 fetch 才会回来）。提交数 67 不变，67 个 tree 全部相同；删了 57 行；3 个提交说明里的旧提交号被 filter-repo 换成新号；此外说明没有任何变化。736bea6 及以后的 58 个提交换了号，之前的 9 个不变。
- **对照表（E）：** docs/commit_map_2026-12-06.csv（67 行：old_commit、new_commit、date、subject）。CLAUDE.md 第 0 节开头和 docs/PROJECT_RECORD.md 开头各加了一句。引用旧提交号的文件 1,673 个（archive/ 和备份目录以外 72 个），没有逐个改。
- **检查：** check_outward_numbers.py 620 条 0 个问题；check_figures.py 0 个问题（725 个单元格、56 个算出来的值）；check_supervisor_summary_numbers.py 123 个里 1 个不一致：要点写的 0aaca5d 由脚本用 git log 核对，改写后这个号不存在了（新号 e0a9407）。不是新加的那句造成的，按要求没改检查脚本；要点、README、METHODS、PROJECT_RECORD、release/README 和 make_release.py 里的 8688f7e（新号 09e9690）和 0aaca5d 要等作者决定怎么改。两份检查报告写在草稿目录，没有进项目。
- **设置（F）：** .claude/settings.local.json（不进 git）加了 "attribution": {"commit": "", "pr": "", "sessionUrl": false}，原有 permissions 不变。
- **冻结集：** 本轮不许动 release/，没有跑 make_release.py，也没有建新冻结集；现行冻结集仍是 v35（docs/PROJECT_RECORD.md 和 CLAUDE.md 和它的副本不同，只差上面那句和本小节）。


### New commit ids in the outward files (v36) (2026-12-07, after commit 7332669)

- **用途 A 的说明文字。** 不联网；没有改数据、配对、结果表、check_outward_numbers.py 或锚点表；out/ 已有报告不改。备份在 out/checks/backup_2026-12-07_v36/（release_before/ 在里面）。
- **A（范围内的旧号，按 docs/commit_map_2026-12-06.csv，7 位及以上、前后不是十六进制字符）：** README.md 0；CLAUDE.md 72；docs/METHODS.md 5；docs/PROJECT_RECORD.md 4；docs/SCRIPTS.md 1；docs/supervisor_summary_2026-12-02.md 2；make_release.py 3；out/checks/check_supervisor_summary_numbers.py 11；docs/ 其他文件和 check_outward_numbers.py、check_figures.py 0。release/ 里 README 4、methods/METHODS.md 5、summary 2（只列，由 make_release.py 重建）。out/checks 下三个旧轮次的 check_figures_2026-12-0x_v16/v17/v18.py 各 3 处，是那几轮的记录，按"out/ 较早的文件保留旧号"没改。
- **B：** 替换 88 处，长度和原来相同：CLAUDE.md 62、METHODS 5、PROJECT_RECORD 4、SCRIPTS 1、要点 2、make_release.py 3（DATA_COMMIT 等）、要点核对脚本 11（git log 核对的号改为新号）。CLAUDE.md 第 0 节记 2026-12-07 改写历史的那一小节（9 处）和开头那句（1 处）讲的就是旧号，有意保留，共 10 处。CLAUDE.md 开头那句和 PROJECT_RECORD 开头那句改成"对外文件里的提交号已换成新号；archive/、out/ 等较早的文件仍是旧号，对照见 docs/commit_map_2026-12-06.csv"。
- **C：** make_release.py --frozen-set frozen_2026-12-07_v36：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-07_v36.md。和重建前比变了 4 个：README.md、methods/METHODS.md、summary（只有提交号、冻结集名 v35 改 v36、要点核对报告文件名）和 MANIFEST.csv（只有这三个文件的指纹）。
- **D：** check_outward_numbers.py 620 条 0 个问题（锚点表不用换）；要点核对 out/checks/supervisor_summary_numbers_2026-12-07_v36.md 123 个全部一致；check_figures.py 0 个问题（out/checks/figures_check_2026-12-07_v36.md）。release/ 和对外文件里残留旧号 0。
- **新冻结集：** archive/frozen_2026-12-07_v36/（MANIFEST.csv，状态相对 archive/frozen_2026-12-06_v35/）：v35 的全部路径，加 docs/commit_map_2026-12-06.csv 和本轮三份检查报告。当时的现行参照冻结集；之后是 v37（见下一小节）。

### Dates written as YYYY-MM-DD (v37) (2026-12-07, after commit 82e8534)

- **用途 A 的说明文字。** 不联网；没有改数据、配对、判断值、结果表或图；out/ 已有报告不改。备份在 out/checks/backup_2026-12-07_v37/（改之前的文件和 release_before/）。
- **作者的要求（2026-12-07）：** 对外文件里的日期只写 YYYY-MM-DD，不写时刻和时区；照原文时区的那一天，不换算；只有年份或年月的、数据本身的日期不动。范围：docs/METHODS.md、README.md、要点、make_release.py 生成的文字。CLAUDE.md、docs/PROJECT_RECORD.md 是工作记录，日期不改（PROJECT_RECORD 只照流程改了冻结集名 3 处和 'Earlier frozen sets' 终点 v35 改 v36）。
- **改了 16 处日期写法：** METHODS 11 处（2.1 表第 39、40、46 行：'New Zealand time'、'20:52 (+12:00)'、'11:16 UTC'；2.2 表第 64、65、66 行；第 637 行 replication 时刻；第 715 行 Ailau 卒年 '17 January 1894' 改 '1894-01-17'（IMSLP 原文是 Died Year=1894、Month=01、Day=17，不是引文）；第 722 行 '15–16 November 2026' 改 '2026-11-15 and 2026-11-16'）；README 1 处（第 53 行 replication 时刻）；要点 1 处（第 3 行 '2 December 2026' 改 '2026-12-02'）；make_release.py 1 处（第 511 行，写进 release/work_alignment/README.md 的 '15–16 November 2026'；不在 release/README.md 里，因为和 METHODS 同一句话，一起改了）。另在 METHODS 2.2 表下面那段的开头加作者给的一句（Dates are given as YYYY-MM-DD. ...），放在已有段落开头，没有加行，METHODS 和 docs/SCRIPTS.md 引用的行号都不变。
- **没改：** METHODS 第 328 行 SVM 网页的引文 '27/10/1829'、'6/08/1897'（引号里的原文）；第 614 行 IMSLP 页面创建日期后的 '(UTC)'（数据本身的日期，去掉它新加的那句会把它说成新西兰日期）；随机种子 20261118 等不是日期。
- **检查脚本：** out/checks/check_supervisor_summary_numbers.py 把要点日期的排除项从 '2 December 2026' 改为 'Summary for the supervisor, 2026-12-02'，冻结集名排除项改 v37。锚点：METHODS 第 46 行 PBSCR 100 那个数的前文含 '11:16 UTC'，失效；新脚本 out/checks/make_outward_anchors_2026-12-07_v37.py 保留行没变的 v34 锚点，改过的行按本轮替换重新定位，写 out/checks/outward_number_anchors_2026-12-07_v37.csv（536 个，只这 1 个的 before 变了），旧表不改；check_outward_numbers.py 的 ANCHORS 改指新表。docs/SCRIPTS.md 加新脚本一行（113 个 .py，Current pipeline 84），v34 脚本那行的引用改为被 v37 脚本读。
- **核对：** check_outward_numbers.py 620 条 0 个问题；要点核对 out/checks/supervisor_summary_numbers_2026-12-07_v37.md 123 个全部一致；check_figures.py 0 个问题（out/checks/figures_check_2026-12-07_v37.md，725 个单元格、56 个算出来的值）。make_release.py --frozen-set frozen_2026-12-07_v37：43 个文件，7 处冻结集名一致，报告 out/checks/release_check_2026-12-07_v37.md；和重建前比变了 5 个：README.md（冻结集名、要点核对报告文件名）、methods/METHODS.md、summary/、work_alignment/README.md（日期写法、新加的一句、冻结集名）和 MANIFEST.csv（这四个文件的指纹）。
- **另外只读确认：** IMSLP 外部文件夹的 imslp_crawler.py 的 parse_wikitext 按 Instrumentation 字段去掉含 arr、4 hands、2 pianos、duet、orchestra、strings 的页（代码贴在本轮回复里）。
- **新冻结集：** archive/frozen_2026-12-07_v37/（MANIFEST.csv，状态相对 archive/frozen_2026-12-07_v36/）：v36 的全部路径，加新锚点脚本和锚点表、本轮三份检查报告。当时的现行参照冻结集；之后是 v38（见'Birth-year tables in results/ (v38)'）。

### Birth year by region from IMSLP composer pages (2026-12-07, after commit 88a132a)

- **用途 A，讲稿的核心图。** 作者的要求：各名单作曲家按"出生年区间 × 地区"的分布和 IMSLP 钢琴曲表比；出生年是客观的，不用 IMSLP 时期分类；2026-12-06 关于 IMSLP 时期的提示作废。没有改已有数据、配对、results/ 的表、release/、对外文件（README、METHODS、PROJECT_RECORD、要点）和 docs/SCRIPTS.md；没有建新冻结集（现行仍是 v37）。联网只有 imslp.org/api.php 和 H 的三个网址。
- **A（只读）：** 没有现成的出生年组 × 地区表：table5 只有 MB 出生年组、没有地区；table13、14、17、18 是时期；table15、16 是地区、没有出生年；out/bias_chapter/era_sources_coverage.md 只讲覆盖率（3.1 节是时期 × MB 出生年组，没有地区）；era_comparison.md 没有地区。
- **B（联网）：** IMSLP 作曲家页经 api.php 取，每次最多 50 页、间隔至少 1.5 秒，存在 out/bias_chapter/imslp_birthyear_probe_2026-12-07/（responses.json fe06fca4、meta.json a7ec2854、试跑 trial.md bb859a39）。222 次请求，失败 0，complete true，11,100 个 key（缺页 3）。字段：Born Year（10,622 页有、7,552 页填了）、旧式 Birth Date（522、496）、Flourished（2,578 页填了，不当出生年）。读法：确切年份和 c. 年份、带 ? 的年份用（c. 和 ? 另计）；fl.、只到世纪或年代、区间或几个年份、其他文字不分组，单列在 birthyear_region_2026-12-07_not_grouped.csv。能用的：IMSLP 钢琴曲表 7,193/10,485（68.60%），GiantMIDI 作者作曲家表 2,470/2,783，PBSCR 100 98/100，MAESTRO 42/43，SMD 11/11，MAPS 23/24。
- **主出生年来源：** 两种国籍来源都选 IMSLP 作曲家页（在 IMSLP 钢琴曲表上覆盖率最高、各地区最均匀，均匀度 = 最低地区 / 最高地区）。MB 国籍：IMSLP 页 97.67%、MB 97.60%、Wikidata 82.73%；IMSLP 国籍分类：81.84%、34.59%、45.49%，拉美 46.79%、10.83%、8.97%（欧洲 88.09%）。另两个来源作对照（报告附录 A、6.3 节）。
- **E：** 按出生年组调整的欧洲以外 O/E（Ulm 1990 精确区间）。MB 国籍：GiantMIDI 作者作曲家表 0.85（0.75 到 0.96）、PBSCR 100 0.16（0.02 到 0.57）、MAESTRO 0.34（0.04 到 1.22）、SMD、MAPS 是 0、E < 5。IMSLP 国籍分类：0.76（0.69 到 0.83）、0.22（0.06 到 0.57）、0.34（0.06 到 1.10）、SMD 0.25、MAPS 0（E < 5）。
- **文件：** bias_birthyear_region_2026-12-07.py（538289ae；fetch、trial-report、analyse 三个子命令；analyse 不联网、拒绝覆盖已有输出），报告 out/bias_chapter/birthyear_region_2026-12-07.md（baf9b3c2，英文；报告里 6,719 个数字逐个在 CSV 里），长表 birthyear_region_2026-12-07.csv（7eab061e，3,440 行），birthyear_region_2026-12-07_not_grouped.csv（e4df4f1a）。核对：两种国籍来源的地区人数和 table15 相同（72 格），MB 出生年组和 table5 相同（60 格）。
- **H：** external/sources_2026-12-06_talk/（manifest.csv caef05eb，scripts/fetch.py e8622b7d），三个网址各请求一次：OUP contact-us 403（Cloudflare 验证页，TDM 那一节没取到）；UN M49 200（真页面）；PMC3406211 200 但内容是 reCAPTCHA 页，不是文章。
- **没做、要注意的（v38 都已补，见'Birth-year tables in results/ (v38)'）：** 新脚本没有写进 docs/SCRIPTS.md（对外文件，本轮不改）；make_release.py 下次运行会把 external/sources_2026-12-06_talk/ 的 manifest 并进 sources_index.csv，除非先加进 SOURCES_NOT_INCLUDED（和 2026-12-02 的讲稿出处同样处理）。

### Birth year by country, grouping and colours for one figure (2026-12-07, after commit ab6fa72)

- **用途 A，讲稿的图。** 口径和 ab6fa72 完全相同（出生年取 IMSLP 作曲家页的存盘回应，读法照旧；50 年一组；两个国籍来源分开，IMSLP 国籍分类 1/n；9 个保留地区并进今天的国家，和 table2、图一致；地区用 region_map.csv）。不联网，不连数据库；没有改已有数据、配对、results/、release/、对外文件和 docs/SCRIPTS.md；没有建新冻结集。
- **A：** 从国家级加总回地区级，和 ab6fa72 的长表（出生年来源 IMSLP 作曲家页）逐格比：792 行 × 4 列 3,168 格全部一致；欧洲以外的 O、E、O/E、区间等于五个地区之和，50 格一致；MB 国籍按国家的人数和 table2 的 composers_musicbrainz_only 一致（43 格）。
- **C：** 单列的国家按 IMSLP 国籍分类定一次，两个国籍来源共用：Germany、France、United Kingdom、Italy、Poland、Austria、Russia、Spain、Czechia、United States、Brazil（11 个）；改用 MB 国籍会多 Belgium、少 Brazil（只报告，没用）。分组后 17 项；Asia、Africa、Oceania 没有单列国家，各一项写地区名。颜色：每个地区第一项用基色，往后在 CIELAB 里均匀变浅，"Other" 最浅；欧洲没有给基色，用深灰 #262626；相邻两档 CIE76 delta E 至少 6（欧洲 10 档最小 8.3）。分组长表每个名单每个出生年组按分数精确合计 100%，四舍五入后 99.98 到 100.02。
- **D：** 五个欧洲以外地区各自按出生年组调整的 O/E 和 Ulm 区间。IMSLP 国籍分类下 GiantMIDI 作者作曲家表 拉美 0.49（0.39 到 0.60）、北美 0.84（0.75 到 0.94）；PBSCR 100 北美 0.29（0.06 到 0.81）、拉美 0.10（0.00 到 0.90）；MAESTRO 各地区 E 都小于 5。MB 国籍下基准没有非洲作曲家，E = 0。
- **文件：** bias_birthyear_country_2026-12-07.py（53bba0a2；导入 ab6fa72 的脚本取读法和连接，开头核对 9 个输入指纹，拒绝覆盖输出）；报告 out/bias_chapter/birthyear_country_2026-12-07.md（a61520b2，英文；437 个数字都在 CSV 里）；_countries.csv（310aa8cf，1,218 行）、_groups.csv（882a73e2，2,040 行）、_colors.csv（e169a748，17 行）、_summary.csv（3b08161e；核对、单列国家的占比、颜色差、D 的比值，作者只要了三个 CSV，第四个是为了让报告里的数都有出处）。
- **没做（v38 已补）：** 新脚本没写进 docs/SCRIPTS.md（对外文件）。

### Birth-year tables in results/ (v38) (2026-12-07, after commit 2761b0a)

- **用途 A。** 不联网，不连数据库；没有改任何已有数据、配对、判断值或类别；results/ 原有 18 张表逐字节不变（和本轮开始时的副本比）；out/ 已有的报告不改。备份：本轮开始时的 results/ 和 release/ 在草稿目录比过，没有放进项目。
- **A 表：** make_results_tables.py（faee5f7a）在 main() 末尾的指纹复查之前调用新函数 birthyear_tables()：钉两个出生年脚本和 out/bias_chapter/ 的 5 个 CSV 的指纹，载入 bias_birthyear_country_2026-12-07.py（它再载入地区脚本），从逐人表、存盘的 IMSLP 作曲家页、总表和复核后的对照表、存盘的 Wikidata 回应重算，每一格和两份报告的 CSV 比，共 38,055 个值全部相同，不一致就停；单列国家的选法也按国家脚本的常量重跑一遍比对。写 5 个新文件：results/table19_birthyear_region.csv（51d9841f，2,160 行：6 个名单 × 2 个国籍来源 × 3 个出生年来源 × 10 个出生年组 × 6 个大区；人数、行内占比、组合计、没有出生年的人数、该大区有国籍和有出生年的人数）；table20_birthyear_country.csv（0bb9d663，1,218 行，只用 IMSLP 作曲家页，含"no birth year"组）；table21_birthyear_expected.csv（0da6d07b，80 行：5 个语料 × 2 个国籍来源 × （欧洲以外 3 个出生年来源 + 5 个大区）；O、E、O/E、Ulm 区间，E < 5 和 E = 0 标在 note）；fig11_birthyear_country_groups.csv（07a58aa1，2,040 行）和 fig11_birthyear_country_colors.csv（e169a748，17 行），说明里写明只用于画图、不是另一种计数。列名照 table15 到 17（version 取 mb、imslp），名单列用固定名单名（PBSCR 100 是 PBSCR 100-composer labelled set）。插在 main() 末尾，所以 docs/SCRIPTS.md 引用的 make_results_tables.py 行号（最大 :350）不变。
- **B 文档：** results/README.md（0747723e）开头一段写到 21 张表和两个画图文件，末尾加 tables 19 到 21 的共同说明、三张表和两个画图文件各一节。docs/METHODS.md（7f8cc8a6）：概述第 6 条；2.2 表加 IMSLP composer pages (birth years) 一行；新加 7.1 节 'Birth years from the IMSLP composer pages (2026-12-07)'（字段、读法、按大区的覆盖率含拉美 46.79%、为什么以 IMSLP 作曲家页为主、期望数和 Ulm 区间、结果、两种时间口径并存、画图文件）；8.4 Sources 后加一段说两种口径并存、各对应哪些表；8.8 第一段改为"大多是描述统计，没有做假设检验，有两种 95% 区间（table21 的 Ulm、table11 的 Wilson），其余比值和占比没有区间"；9.2 新第 16 条（两个出生年脚本），make_results_tables 改为第 17 条；9.5 'tables 15 to 21'；局限第 10 条改为 'Mostly descriptive statistics'，新第 25 条（出生年覆盖率各大区不均，拉美低，差距可能被低估）；9.3 的检查条数 620 改 669；现行冻结集名 v38（2 处）。README.md（5e8120bf）'18 results tables' 改 21。docs/PROJECT_RECORD.md（ceae0301）：表数 18 改 21（3 处）、表的文件范围到 table21、tables 15 to 18 改 15 to 21（2 处）、Results 段加 tables 19 到 21、Changes since 加一条、冻结集名 v38（3 处）和 'Earlier frozen sets' 终点 v37。要点（477edb2a）只改冻结集名。docs/SCRIPTS.md（e0fef691）：117 个 .py（Current pipeline 87：两个出生年脚本和 v38 锚点脚本；Historical 19：external/sources_2026-12-06_talk/scripts/fetch.py），make_results_tables 一行改为 21 张表和两个画图文件，v37 锚点脚本一行改为被 v38 脚本读，METHODS 行号 184、273、277（2 处）、303、361、527 改为 185、274、278、304、362、543，make_release.py:414 改 :422（27 处）；按目录逐个对过，没有漏的和多的。文中引用的数都取自新表或 out/bias_chapter/birthyear_region_2026-12-07.csv，没有另算。
- **C release：** make_release.py（0b7ba7e4）TABLES 加 5 个文件，SOURCES_NOT_INCLUDED 加 external/sources_2026-12-06_talk，FROZEN_SET 改 v38，SINCE 加一条，'Tables 15 to 21'。--frozen-set frozen_2026-12-07_v38：48 个文件，7 处冻结集名一致，sources_index.csv 795 行、18 个 manifest（逐字节不变），报告 out/checks/release_check_2026-12-07_v38.md。和重建前逐个比：新增 results/ 下 5 个文件；变了 README.md（文件表 5 行、Changes since 一条、'Tables 15 to 21'、冻结集名、要点核对报告文件名、检查条数 620 改 669）、methods/METHODS.md、results/README.md、summary/（只有冻结集名）、MANIFEST.csv；其余 38 个逐字节相同；没有删除的。
- **D 检查：** 新脚本 out/checks/make_outward_anchors_2026-12-07_v38.py（bb1cbece，拒绝覆盖）：v37 的 536 个锚点用 difflib 找到新行后照 v28 的办法重做，结果全部和 v37 相同（0 个要挪）；METHODS 新加 49 个锚点（2.2 表 3 个、7.1 节 42 个、局限第 25 条 4 个），来源是 results/table21_birthyear_expected.csv 或 out/bias_chapter/birthyear_region_2026-12-07.csv 的单元格，写入前逐个和来源比过；MAESTRO 'with either source' 的 0.34 挂 imslp 那行，脚本另外断言 mb 那行也是 0.34。写 out/checks/outward_number_anchors_2026-12-07_v38.csv（b5e83069，585 个）和 outward_number_anchors_not_added_2026-12-07_v38.csv（4f96cb6c，457 个：本轮新加或改过的行上其余的数，各写原因：日期、表节条号、文件名、提交号、名单名的一部分、规则和公式的常数、引文年份、由 check_scale 核对的数等），v37 的表不改。check_outward_numbers.py（8058e802）的 ANCHORS 改指 v38 表：669 条 0 个问题（620 加 49）。要点核对 out/checks/supervisor_summary_numbers_2026-12-07_v38.md：123 个全部一致（check_supervisor_summary_numbers.py 244de8b2，只改冻结集名排除项）。图 out/checks/check_figures.py --against archive/frozen_2026-12-07_v37/results/figures，报告 out/checks/figures_check_2026-12-07_v38.md：0 个问题，725 个单元格、56 个算出来的值，10 张图和 v37 相同。
- **新冻结集：** archive/frozen_2026-12-07_v38/（MANIFEST.csv，状态相对 archive/frozen_2026-12-07_v37/）：v37 的全部路径，加 results/ 和 release/results/ 的 5 个新文件、两个出生年脚本、out/bias_chapter/ 的出生年报告和 CSV、IMSLP 作曲家页的存盘（imslp_birthyear_probe_2026-12-07/）、v38 锚点脚本和两张表、本轮三份检查报告。这是现行参照冻结集；以前的冻结集不变。
---

## 1. 项目目标

用户在做博士论文的钢琴曲目语料库。要把三个来源表对齐到本地 MusicBrainz（MB）数据库，用 MB 作为权威来源补全作曲家与作品信息。

用户要的是可审计，不是一次洗干净：
- 每个值都要能追溯来源（MB 还是来源表自己的值）。
- 没把握的匹配宁可留空，不要硬凑。
- 来源表自带的值（如 GiantMIDI 的 nationality、birth、death）要原样保留，之后要和 MB 做对比（用户称为"打擂台"）。方法章节需要报告对齐的可靠性，所以覆盖率和精度都要有数字。

三个来源表：IMSLP 钢琴独奏表、MAESTRO、GiantMIDI 的 full_music_pieces.tsv。

### 两个用途（2026-11-17 用户定的）

这个项目有两个用途，以后所有工作都要分清是为哪一个：
- **用途 A，语料库偏差分析**：会议报告，同时也是博士论文的语料库章节。主题是古典钢琴语料库的选曲偏差。需要作曲家层：每个来源里有哪些作曲家，国籍近似、生卒年，覆盖率，没配上的原因。有截稿日，现在优先。
- **用途 B，选曲**：博士论文后面的研究要从全部曲子里筛选曲目。需要作品层：每一行是哪首曲子、是不是改编、创作年份，而且每一行都要保留来源自己的曲名，不管 MB 配没配上。MAESTRO 已完成并验收；IMSLP 有计划（out/stage2_work/stage2_imslp_plan.md），会议后执行；GiantMIDI 还没开始。

规则：
1. 现有的 out/stage1_composer/、out/stage2_work/、out/stage3_composer/ 是流水线的步骤，两个用途共用，不移动、不改名。
2. 专为某个用途做的分析，放 out/bias_chapter/（用途 A）或 out/piece_selection/（用途 B，开始时再建）。
3. 每个新的报告在开头写明服务于哪个用途。

---

## 2. 与用户协作的规则（很重要）

用户之前用别的 AI 做这件事，被反复坑过，原因是那个 AI 没有证据就下结论：编造"已经查看过你的本地文件"，把有问题的代码夸成"天衣无缝"，声称"没有数据错位"但用户眼前的表明明错位了。所以：

1. 不要说"已完成""没问题""完美"，除非附上真实的运行输出或文件里的数字。
2. 区分"我核对过"和"我推测"，用户习惯质疑不精确或没验证的说法，直接给证据。
3. 用户主要靠 AI 写代码，不要假设他会读代码。每一步用通俗中文说明做了什么、结果意味着什么。
4. 每个阶段的结果都要写进 out/ 下的文件（Markdown 或 CSV），因为之前的工具里用户看不到终端输出。写完后告诉用户文件路径。
5. 默认用中文回复，技术名词保留英文。文字里不要用破折号（em dash）。
6. 遇到文件内容、列名、数据库结构与本文描述不一致，停下来报告，不要猜。
7. 不要把大文件整个读进对话（GiantMIDI 有 21 万行）。用脚本做汇总，只看汇总和少量样本。
8. 提交信息（作者 2026-12-06 定的，从 v35 起每轮照做）：不加 Co-Authored-By 行，也不加任何署名 Claude 的行（包括 Claude-Session）。这条优先于工具给的默认署名。以前的提交不改写。

---

## 3. 硬性规则

1. raw/ 下的原始文件只读，永远不覆盖、不重命名、不删除。任何可能修改 raw/ 的命令，先问用户。
2. 所有输出写到 out/ 下按阶段分的子文件夹，文件名固定：阶段 1（作曲家层）写到 out/stage1_composer/，阶段 2（作品层）写到 out/stage2_work/；每个脚本的输出目录是脚本开头的常量 OUT_DIR。以后新阶段的输出放在哪个子文件夹，开工时先和用户确认。不要出现 _2、_3、final、clean 之类的后缀，需要改动就覆盖同名输出文件。备份放在 archive/ 下（2026-11-14 之前叫 V1/）。
3. 不要凭记忆写 MusicBrainz 的 link_type ID，也不要假设表结构。先查本地库，按名字取 id，并在脚本开头断言存在。
4. 三个来源各自单独处理，保留各自的原始列，不用 pd.concat 强行合并。
5. 分阶段写成独立脚本。每个阶段结束就停下来，汇报真实数字，等用户确认再进入下一阶段。
6. 数据库连接信息在 stage1_composer_alignment.py 的 DB_CONFIG 里（本机 PostgreSQL，数据库 musicbrainz_db，schema 为 musicbrainz）。数据库密码暂时保留在 DB_CONFIG 里，用户决定不改成环境变量，上传代码到网上之前再处理。新脚本需要连接时从 stage1_composer_alignment.py 导入 DB_CONFIG，不要把密码再抄进新文件。数据库连接用完要显式 close()（psycopg2 的 with connection 不会关闭连接）。
   - 2026-11-24 起 5432 端口只对本机开放（musicbrainz-docker/docker-compose.yml 改成 127.0.0.1:5432:5432，改前备份在 archive/docker_compose_pre_2026-11-24/），项目脚本连 localhost 不受影响。
7. 年份写进 CSV 时必须是整数字符串，不能出现 "1810.0"（用户明确讨厌小数点）。
8. validation/ 下是用户亲手填的验收判断（2026-11-15 新建）。脚本只读，永远不得覆盖、移动或重写；Claude 只在用户每次明确授权时改动其中的内容。
9. 用户 2026-11-18 的原则：每个来源各自和 MB 对齐，用同一套规则函数，但分开跑、分开出对照表；来源之间只在各自配上 MB 之后，按 MB 的作曲家 ID 比较。不能用一个来源的表去帮另一个来源配对。

---

## 4. 项目目录与脚本现状

先列目录，确认下面哪些文件真实存在，不要假设。各日期新增了哪些文件的记录 2026-11-24 原样移到 docs/history.md 的'第 4 节 开头的目录变化记录'（原第 195 行）。给用户看的简要说明在项目根目录的 README.md。

**原始数据 raw/（只读）：**
- imslp_piano_solo.csv
- imslp_piano_solo_with_year.csv（不单独对齐，见第 5 节）
- maestro-v3.0.0.csv（用户本地的文件名，脚本里就是这个名字；上传到聊天时被改成了 maestro-v3_0_0.csv）
- full_music_pieces.tsv
- composers_manually_checked.csv（用户 2026-11-18 自己复制进来的，见第 5 节 D）

**人工决定 overrides/（用户的输入文件，脚本只读，永远不得覆盖）：**
- composer_overrides.csv：作曲家层的人工决定，格式见第 8.4 节。1d 时新建，只有表头。之后经用户授权，分两次写入了 MAESTRO 的 28 条 set_roles，写入前的版本分别在 archive/out_stage1d_r2/ 和 archive/out_stage1d_r3/。
- work_overrides.csv：作品层的人工决定，格式见第 10 节"阶段 2 的已定规则"第 8 条。2026-11-13 经用户授权创建，只有表头；2026-11-15 经用户授权追加 11 条 use_work_gid（写入前的版本在 archive/stage2_r4/）；2026-11-16 经用户授权加了可选列 is_arrangement（原有 11 行各补一个空值，其余不变），并追加 177 条（use_work_gid 154、reject 23，来自用户的 work_overrides_proposed_maestro.csv，写入前的版本在 archive/stage2_r5/）。2026-11-16 晚些时候经用户授权追加 1 条 accept（Brahms "Intermezzos Op. 119"，写入前的版本在 archive/stage2_r6/）。现在共 189 条，见第 10 节"第七次运行"。

**人工验收 validation/（用户亲手填的验收判断，2026-11-15 新建；脚本只读，永远不得覆盖）：**
- maestro_work_acceptance_run4.csv：第四次运行的 100 个验收样本，用户填了 correct_yes_no 和 note（97 个 yes、3 个 unsure）。2026-11-15 按用户要求由 Claude 用 shell 的 mv 从 overrides/work_acceptance_sample_maestro.csv 移到这里。sample_no 32 的 correct_yes_no 是用户自己改成 unsure 的；它 note 末尾的 "Changed from yes to unsure by the user on 2026-11-15: version cannot be determined from the title." 是经用户授权由 Claude 按字节追加的，其他单元格没动。
- manual_checked_vs_mb_review.csv（2026-11-18 用户放进项目）：人工核对表和 MB 国籍不一致的 129 位的分类表。来历：聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。utf-8-sig，9 列：composer_name、manual_nationality、mb_nationality_approx、category、confidence、era_entity、modern_location、follows_principle、note。SHA-256 前 8 位 c0074352（2026-12-03 起 a467898e，只改了 Viëtor 一格说明，见第 0 节 v21；2026-12-04 起 18fb56a6，Lazare 一格说明改成指向新分类表，类别不变，见 v25）。2026-11-19 起只用在旧版 nationality_comparison.md 和新旧分类表的比较；论文用的国籍对比表用下面的新分类表。
- unmatched_audit_judgments.csv（2026-11-18 用户放进项目）：判断表。来历：聊天里的 Claude 对 out/bias_chapter/unmatched_audit.md 200 个样本的判断，只列了"是、很可能、可能、无法判断"的 34 个；抽样报告里不在这张表的 166 个，判断都是"MB 里没有这个人"。凭名字、生卒年和曲目知识判断，没有逐个查证。utf-8-sig，9 列：source、seq、key、stage1_reason、judgment、mb_candidate、mb_gid、cause、note。[已核对：2026-11-18，stage1_composer_alignment_r2.py 的断言] 是 12、很可能 5、可能 6、无法判断 11；序号、key、阶段 1 的原因和抽样报告的样本相同。
- stage1_r3_review.csv（2026-11-19 新建）：复核修正表，r3 对照表验收时和验收之后的人工决定。utf-8-sig，6 列：source、key、mb_gid、action、reason、evidence；标准 CSV，每行 6 列；evidence 有些是文字说明（报告的节号），不是网址。内容是用户给的或用户决定加的：2026-11-19 的 5 行（Claude 一字不改写入），2026-11-20 加 36 行 reject（审 out/bias_chapter/era_year_mismatch.md 的结果）和 70 行 reject（聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审查），2026-11-21 再加 10 行 reject；每次都是原样追加，原来的行逐字节不变。现在 121 行（reject 119：imslp 38、giantmidi 80、manual_checked 1；accept 2），SHA-256 前 8 位 076255a0（以前各版本在 archive/nationality_r3_pre/、archive/review_r4_pre/、archive/review_r5_pre/、archive/review_r6_pre/）。**已重新冻结（第 0 节）。**
- nationality_accuracy_judgments.csv（2026-11-22，用户授权新建）：国籍来源准确度抽样的 60 个判断，判断人是聊天里的 Claude，用户没有逐条确认；口径和统计见第 0 节"准确度判断表和 GiantMIDI 作者候选表（2022）"。SHA-256 前 8 位 9629124e。2026-11-25 改了 3 行的说明列（9629124e → 40397286），见第 0 节'上网查证、重新冻结和英文版（2026-11-25）'。
- manual_checked_vs_mb_review_r3.csv（2026-11-19 新建，新分类表）：论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md 的分类。来历：旧分类表 manual_checked_vs_mb_review.csv 去掉 2 行，保留的 127 行按字节照抄，末尾加上 4 行（Mehmet K. Okonsar、Nodar Gabunia、Edgar Leslie Bainton、Ferdinand Quentin Dulcken）；新 4 行的 category、confidence、note 是聊天里的 Claude 判断，没有逐个查证（note 末尾写明）。列和旧分类表相同，utf-8-sig，CRLF 换行。**2026-11-20 用户决定改两处**：去掉 Nils Larsen 一行（复核修正表 reject 后没配上 MB）；Gerald Tyrwhitt 一行 category 改成"错误"、confidence 改成"高"（聊天里的 Claude 判断，没有逐个查证）。2026-11-20 改后 130 行：错误 19（高 10、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 2、存疑 8，SHA-256 前 8 位 72a9d82d（改之前的 4893f239 备份在 archive/review_r4_pre/）。现在（2026-11-26 更正）：130 行，错误 16（高 13、中 3）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 8，SHA-256 前 8 位 84913f4c。（2026-11-30 改 Wesly 一行，2026-12-03 改 Viëtor 一格说明，2026-12-04 作者把 Lazare 改为错误（v26 删掉理由末句，v27 confidence 低改高），现在 f3538764：错误 17（高 14、中 3）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 7，见第 0 节 v8、v21、v25。）**2026-11-25 按聊天里的 Claude 上网查证的结果改了 12 行（84913f4c），计数见第 0 节'上网查证、重新冻结和英文版（2026-11-25）'。**
  - 以上 5 条（manual_checked_vs_mb_review.csv、unmatched_audit_judgments.csv、stage1_r3_review.csv、nationality_accuracy_judgments.csv、manual_checked_vs_mb_review_r3.csv）的原文见 docs/history.md 的'第 4 节 validation/ 的 5 条说明'。

**当前使用的脚本（项目根目录）。每个脚本的目录都是开头的常量：**
- stage1_composer_alignment.py：阶段 1 作曲家层对齐，现行规则见第 8 节。输出目录 OUT_DIR = out/stage1_composer/。可加 --overrides、--out-dir 做测试运行。
- stage1d_summary.py、stage1c_baseline.py、stage1c_summary.py：阶段 1c、1d 的摘要和基线脚本，说明 2026-11-24 原样移到 docs/history.md 的'第 4 节 阶段 1c、1d 摘要和基线脚本三条'（原第 218-220 行）。
- stage2_title_parser.py、stage2_work_alignment.py：阶段 2 作品层对齐（目前只做 MAESTRO），规则和现状见第 10 节。计划在 out/stage2_work/stage2_plan.md。
  - stage2_work_alignment.py 从 out/stage1_composer/ 读阶段 1 的两个结果（常量 STAGE1_DIR），输出写到 out/stage2_work/（常量 OUT_DIR）。
  - 和上一轮比较时读 archive/stage2_r6/work_map_maestro.csv（常量 PREVIOUS_MAP，2026-11-16 第七次运行时从 stage2_r5 改过来）。2026-11-15 起这个文件不存在时脚本报错停下（以前会静默跳过第 0 节的对比）。以后每做一轮新备份，都要同步改这个常量。
- stage2_acceptance_report.py（2026-11-15 新建）：只读。读 validation/maestro_work_acceptance_run4.csv 和第四次运行的 work_map（archive/pre_reorg_2026-11-14/out/work_map_maestro.csv），写 out/stage2_work/acceptance_report_maestro.md。口径：yes 算正确，unsure 和 no 不算，判断标准是"是不是同一首曲子"。
- stage3_composer_master.py（2026-11-16 新建）：阶段 3 的作曲家总表，规则和数字见第 10 节"阶段 3 作曲家总表"。只读三张 composer_map、out/stage2_work/maestro_aligned.csv（MAESTRO 改编行）、raw/full_music_pieces.tsv（GiantMIDI 自带的国籍和生卒年）和数据库；输出目录 OUT_DIR = out/stage3_composer/。脚本开头有一组 EXPECTED_ 常量（计划里的数字），任何一条对不上就停，而且所有断言都在写文件之前。还读 archive/stage3_r1/composer_master.csv（常量 PREVIOUS_MASTER）做新旧比较。SHA-256 前 8 位 6ba1bb63（2026-11-17 r1 修订；修订前是 80e4a95b）。
- bias_unmatched_check.py（2026-11-17 新建，用途 A）：作曲家层的只读检查。回答两个问题：没配上 MB 的作曲家有多少是拼写或规则太严（no_artist 的相近名字、artist_without_works），有多少是 MB 真的没有；配上的和没配上的作曲家国籍是否不同。只读两张 composer_map（IMSLP、GiantMIDI）、out/stage3_composer/composer_master.csv、raw/imslp_piano_solo.csv、raw/full_music_pieces.tsv 和数据库；从 stage1_composer_alignment.py 导入 DB_CONFIG、normalize、flip_comma_name、first_year 和年份规则常量。只写 out/bias_chapter/unmatched_check.md（常量 OUT_FILE）；--out 可以把报告写到别处做测试。不采用任何匹配。SHA-256 前 8 位 98b2a895。
- bias_data_provenance.py（2026-11-18 新建，用途 A）：原始表来历的只读检查。读 raw/ 四个文件、composer_map_giantmidi.csv、composer_master.csv；只读两个外部文件夹（第 5 节"来历和命名"）：作者候选表、人工核对表、代码文件、GiantMIDI 的少量缓存网页，以及加了 --no-optional-locks 的只读 git 命令；config.py 用 ast 读，不 import，外部文件夹里的脚本一个都不运行。从 bias_unmatched_check.py 导入 NATIONALITY_MAP、md_table、pct，从 stage1_composer_alignment.py 导入 normalize、flip_comma_name。只写 out/bias_chapter/data_provenance.md（常量 OUT_FILE）；--out 可以写到别处做测试。开头有一组 EXPECTED 常量（行数、SHA、British 错误数、dataset.py 的改动处数），对不上就停。SHA-256 前 8 位 a1d1aa9c。
- bias_giantmidi_corpus.py（2026-11-18 新建，用途 A）：重建 GiantMIDI-Piano 曲目清单的只读检查。只读 GiantMIDI 外部文件夹的 resources/ 表、代码、缓存网页和只读 git 命令，以及 raw/full_music_pieces.tsv、composer_map_giantmidi.csv、composer_master.csv。按作者代码的规则选曲（相似度 > 0.6、钢琴独奏概率 >= 0.5，和标记列 giant_midi_piano = 1 逐行一致）；曲目数和作曲家数对不上就停。函数 load_split、piece_list、load_manual、connect_manual 给阶段 3 新总表用。只写 out/bias_chapter/giantmidi_corpus.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 ce622e73。
- stage1_giantmidi_authors.py（2026-11-18 新建，用途 A）：用阶段 1 的规则给 GiantMIDI 作者候选表（2022）的 18,067 个 key 配 MB，函数从 stage1_composer_alignment.py 导入。自检：和 composer_map_giantmidi.csv 都有、生卒年相同的 key，结果必须完全相同，否则停。只写 out/stage1_composer/composer_map_giantmidi_authors2022.csv 和 composer_map_giantmidi_authors2022_check.md；--out-map、--out-check 可以写到别处做测试。SHA-256 前 8 位 bd3ec1ed。
- stage3_composer_master_authors2022.py（2026-11-18 新建，用途 A）：四个来源（IMSLP、MAESTRO、作者候选表、曲目清单）的作曲家总表，复现表不放进来。函数和常量从 stage3_composer_master.py 导入；决定国籍的判断在旧脚本的 main() 里，没法导入，所以照抄一遍，并断言新旧都有的作曲家 MB 的列逐个相同。自检：IMSLP、MAESTRO 每位作曲家的行数和 nationality_approx 必须和旧 composer_master.csv 相同，否则停。输出目录 OUT_DIR = out/stage3_composer_authors2022/；--out-dir 可以写到别处做测试。SHA-256 前 8 位 6818aac4。
- bias_nationality_comparison.py（2026-11-18 下午新建，晚上加分类，用途 A）：论文用的国籍对比表。只读现有输出（四张 composer_map、新旧两张 composer_master.csv、新总表的报告）、raw/composers_manually_checked.csv、validation/manual_checked_vs_mb_review.csv 和加分类之前的报告 archive/nationality_review_docs_pre/nationality_comparison.md，不连数据库；名字连接的 2,786 个 key 来自 bias_giantmidi_corpus.py 的 load_split、piece_list（只当名字的桥）。自检：IMSLP、MAESTRO 两列和新总表报告第 3 节相同，复现表 27,386 个 key、usable 7,878 个，人工核对表这一列和报告第 3 节"曲目清单 作曲家"相同（分母 2,783），和 MB 的比较和报告第 5 节相同，只算有国籍的分母是 IMSLP 2,700、MAESTRO 44、复现表 7,234、人工核对表 1,525，分类表和附录 A 逐行对应、计数和预期相同，国籍原则里写的人数和例子和数据相同，除了新加的部分、脚本指纹、运行时间和开头那行 200 行上限的措辞（用户 2026-11-18 同意改的），报告和加分类之前的报告逐行相同，对不上就停。只写 out/bias_chapter/nationality_comparison.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 7682bf09。
- bias_unmatched_audit.py（2026-11-18 新建，用途 A）：没配上 MB 的作曲家的随机抽样检查，只读，不采用任何匹配，也不判断候选是不是同一个人。从 IMSLP 和复现表没配上的 key（usable_for_corpus 不是 yes，按 is_excluded 排除非人名；7,579 个、19,508 个，对不上就停）里各简单随机抽 100 个（种子 20261118），用比阶段 1 宽松的办法在本地 MB 的 name、sort_name、alias 里找候选，每个 key 最多列 3 个。pg_trgm 在这个数据库里没有启用，脚本不安装扩展，用 rapidfuzz 预筛加 difflib 打分（只靠相似度的候选要 >= 0.85）。读两张 composer_map、out/bias_chapter/nationality_comparison.md、raw/full_music_pieces.tsv 和数据库（只读连接，用完 close）；从 stage1_composer_alignment.py 导入 DB_CONFIG、flip_comma_name、is_excluded、normalize。有 13 条已知答案的搜索自检，不通过就停。只写 out/bias_chapter/unmatched_audit.md（常量 OUT_FILE）；--out 可以写到别处做测试，--max-mb-rows 只用于测试。SHA-256 前 8 位 0434513b。
- stage1_composer_alignment_r2.py（2026-11-18 新建，用途 A）：阶段 1 修订 r2，加两条规则，每个来源分开跑。只处理现在 usable_for_corpus 不是 yes 的 key。规则一：MB 里同名的 Person 或没标类型的 artist 只有一位（名下没有作品也接受），而且年份核对通过。规则二：来源名字的四种写法（去掉中间名、第一个名写成首字母、去掉前缀、去掉后缀）对上的这类 artist 只有一位，而且年份核对通过。年份核对：复现表和人工核对表两边都要有出生年，再用阶段 1 的 year_conflict；IMSLP 的最早作品年份不能早于 MB 出生年，MB 没有出生年或作品一个年份都解析不出的不接受。函数从 stage1_composer_alignment.py 导入。人工核对表用它自己的名字和生卒年对齐，不借作者候选表（2022）的配对；作者候选表只用来重建旧的借桥结果做比较。自检：25 条已知答案；用阶段 1 现有函数重算两张旧对照表全部 key 的 method 和 gid，必须和旧表相同；现在 usable 的 key 全部列必须和旧表相同；判断表必须和抽样报告的样本相同。输出目录 OUT_DIR = out/stage1_composer/；--out-dir 可以写到别处做测试。SHA-256 前 8 位 3e5e57f0。已被 r3 取代，只作比较。
- stage1_composer_alignment_r3.py（2026-11-19 新建，用途 A）：阶段 1 修订 r3，从 r2 脚本复制后改 4 处，其余和 r2 相同。（1）年份用方案 A：复现表和人工核对表，任一边没有卒年时，出生年相差超过 10 年就不接受；两边都有卒年时仍用阶段 1 的 year_conflict。（2）规则二不再生成 drop_suffix 写法，它也不参与"对上不止一位"的计数。（3）IMSLP 加上限：MB 有卒年时，最早的作品年份晚于 MB 卒年就不接受；下限仍是最早的作品年份不能早于 MB 出生年。（4）三个来源都加：新接受的 key 配到的 MB 作曲家，如果同一来源里另有 key 配到同一位（阶段 1 已经 usable 的，或这次新接受的），不接受。用户 2026-11-19 的两个决定：年份用方案 A；缺年份的不放宽。只读 r2 的三张对照表和报告做比较。**用户 2026-11-19 决定：r3 对照表加复核修正表 validation/stage1_r3_review.csv 验收通过，第 3、4 处改动保留。** 读 r3 对照表一律经 stage1_r3_review.py 的 load_reviewed_map 套用复核修正表。输出目录 OUT_DIR = out/stage1_composer/；--out-dir 可以写到别处做测试。SHA-256 前 8 位 d72b5794。
- stage1_r3_review.py（2026-11-19 新建，用途 A）：读 r3 对照表时套用复核修正表的共用函数 load_reviewed_map(source)，source 是 imslp、giantmidi、manual_checked。reject 的 key 改成没配上（mb_ 列清空，usable_for_corpus = no，method 和 unmatched_reason 记 r3_review_reject，r2_rule、r2_variant 保留）；accept 的 key 用 r2 对照表里那一行（同一个 gid），method 记 r3_review_accept，confidence 记 manual。不另存对照表。复核修正表用标准 CSV 读法，每行必须正好 6 列；reject 只要现在 usable、配到所写的 gid（阶段 1 配上的 key 也能 reject）；evidence 可以是文字说明，是网址的必须是 IMSLP 的。现行常量：REVIEW_SHA 076255a0，EXPECTED_USABLE IMSLP 3,066 个、26,877 行，复现表 8,112 个、127,208 行，人工核对表 1,625 位；对不上就停。直接运行只打印检查结果，不写文件。SHA-256 前 8 位 36a2b040。**已重新冻结。**
- stage3_composer_master_r3.py（2026-11-19 新建，用途 A）：r3 对照表上的作曲家总表，来源和旧总表相同（IMSLP 和复现表经 load_reviewed_map，MAESTRO 用现有对照表），规则同 stage3_composer_master.py。决定国籍的判断照抄旧脚本的 main()，拆成函数 build_mb_part（bias_nationality_comparison_r3.py 也用它）。只读旧总表（指纹 cc568f88）做比较。现行常量：EXPECTED_USABLE_ROWS IMSLP 26,877、MAESTRO 1,276、GiantMIDI 127,208；PREVIOUS_R3_MASTER archive/review_r6_pre/composer_master.csv（0940acdb），PREVIOUS_REVIEW archive/review_r6_pre/stage1_r3_review.csv（76042586），PREVIOUS_MASTER_ROWS 8,295。输出目录 OUT_DIR = out/stage3_composer_r3/；--out-dir 可以写到别处做测试。SHA-256 前 8 位 54a06c2d。**已重新冻结。**
- bias_nationality_comparison_r3.py（2026-11-19 新建，用途 A）：r3 版的国籍对比表，各节和旧版相同，另加第 7 节"和旧版比"。IMSLP、复现表用新总表；人工核对表用自己直接对齐的结果（r3 对照表套用复核修正表），不再借作者候选表的桥，国籍用 build_mb_part 从 MB 取（也在新总表里的，MB 的列必须和总表相同）。旧版数字用旧脚本的函数和旧输入重算，必须和旧脚本的断言相同。分类用新分类表 validation/manual_checked_vs_mb_review_r3.csv（新分类表指纹 84913f4c，2026-11-26 更正；2026-11-25 以前是 72a9d82d）。现行常量：新总表指纹 acaf0568；EXPECTED_NEW_USABLE 3,066、44、8,112、1,625；EXPECTED_NEW_NAT_DEN 2,830、44、7,454；上一版报告 archive/review_r6_pre/nationality_comparison_r3.md（c36297d3）；PREVIOUS_NAT_DEN 2,833、44、7,459、1,557；上一版总表 archive/review_r6_pre/composer_master.csv。只写 out/bias_chapter/nationality_comparison_r3.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 f71d5bf9（2026-11-26 更正；2026-11-25 以前是 2cb75fbd）。**已重新冻结。**
- bias_era_comparison.py（2026-11-19 新建，用途 A）：年代对比表，按出生年 50 年一组（1600 年以前、1600-1649 到 1950-1999、2000 年及以后）。四个来源、对照表和分母和 bias_nationality_comparison_r3.py 相同；MB 出生年取自新总表，人工核对表不在新总表的作曲家用 build_mb_part 从 MB 取（只做 SELECT）。各部分：按 MB 出生年的主表（分母包括没配上 MB 的）；只算有 MB 出生年的；来源自己的出生年；IMSLP 最早作品年份（阶段 1 的 first_year，不是出生年）；来源出生年和 MB 出生年的核对；按行数的副表；第 7 节"按作曲家在来源里的行数分层"（每组作曲家数必须和 archive/out_stage1b/composer_report.md 的阶段 1b 报告逐组相同，否则停）。现行常量：新总表指纹 acaf0568，EXPECTED_USABLE 3,066、44、8,112、1,625。只写 out/bias_chapter/era_comparison.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 2e20a47d。**已重新冻结。**
  - 以上 5 个脚本的原文见 docs/history.md 的'第 4 节 生成冻结文件的 5 个脚本'。
- bias_era_year_mismatch.py（2026-11-20 新建，用途 A）：年份对不上的配对清单和各年代配上 MB 的比例，只列清单、只做统计，不改任何配对。对照表和分母和年代对比相同（三张 r3 对照表套用复核修正表）。A：复现表、人工核对表 usable 且两边出生年相差超过 10 年的全部列出（预期 98、28，对不上就停）；IMSLP usable、method 不是 imslp_url、MB 有出生年的，最早作品年份早于 MB 出生年加 10 或晚于 MB 卒年加 50 的列出（超过 100 个只列前 100）；每行带 MB 作品数、录音数（bias_unmatched_audit.artist_counts）、IMSLP 链接是否指向这个 key、同一位 MB 作曲家在别的来源里的 key 和年份；按来源和 method 汇总。B：人工核对表、复现表按自己的出生年，IMSLP 按最早作品年份，各组配上 MB 的比例；自检作曲家数等于分母（10,485、27,386、2,783），配上的等于 usable（3,101、8,192、1,626）。读对照表、raw/ 三个表、新总表和数据库（只读连接，用完 close）。只写 out/bias_chapter/era_year_mismatch.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 ff798353。2026-11-20 复核修正表加 reject 之后没有重跑，它写死的 98、28 和 usable 数字是加 reject 之前的，重跑会停。最后一轮（70 行 reject）之后同样没有重跑。
- bias_unverified_sample.py（2026-11-20 新建，用途 A）：无法核对年份的配对的人数和随机样本，只列不改。对照表和国籍对比 r3、年代对比相同（三张 r3 对照表套用复核修正表）。范围：usable、method 不是 imslp_url 也不是 r3_review_accept，而且年份无法核对（IMSLP：MB 没有出生年或作品一个年份都解析不出；复现表、人工核对表：来源没有出生年或 MB 没有出生年）；imslp_url_ambiguous 按字面不是 imslp_url，留在范围里。按来源和 method 计数；每个来源随机抽 30 个（种子 20261121），列 MB 作品数、录音数、IMSLP 链接是否指向这个 key、其他来源。读对照表、raw/ 三个表和数据库（只读连接，用完 close）。只写 out/bias_chapter/unverified_matches_sample.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 307b6207。最后一轮（70 行 reject）之后没有重跑，报告的数字是这一轮之前的。**不要重跑**：它的 usable 预期从复核脚本导入，会跟着变，所以重跑不会停，会用新对照表覆盖已审的报告。
- bias_risky_matches.py（2026-11-20 新建，用途 A）：四类有风险的作曲家配对的完整清单，只列不改。对照表同国籍对比 r3（三张 r3 对照表套用复核修正表，MAESTRO 用现有对照表），只看 usable；按 MB 作曲家（gid）每位一行，四个来源的 key、method、来源年份、n_rows 写在同一行，另列 MB comment、类型、生卒年、area、nationality_approx（新总表；只由人工核对表配上的用 build_mb_part 取）、作品数、录音数、IMSLP 链接、IMSLP 和复现表各前 3 个标题。第一类：抽样报告的范围（重算，按 method 的人数必须和 unverified_matches_sample.md 第 1 节相同）里 MB 出生年 >= 1930；第二类：MB 类型不是 Person 也不是空；第三类：nationality_approx 不是欧洲（联合国 M49，加已不存在的欧洲国家和保留的欧洲 Subdivision）、也不是美加澳新和 Québec，且没有 method = imslp_url 的 key（nationality_approx 为空的不算）；第四类：同一来源两个以上 key 配到同一位、至少一个不是 imslp_url。自检还有分母和 usable、新总表指纹 2a690e30 和 gid 集合。读对照表、新总表、raw/ 三个表和数据库（只读连接，用完 close）。只写 out/bias_chapter/risky_matches.md（常量 OUT_FILE）；--out 可以写到别处做测试。SHA-256 前 8 位 7ab40960。最后一轮（70 行 reject）之后没有重跑：它写死的抽样范围（285、1,144、27）和新总表指纹 2a690e30 是这一轮之前的，重跑会停。
- bias_wikidata_recount.py（2026-11-21 从 scratchpad 移进项目，用途 A）：按重新冻结后的 usable 只读重算 Wikidata 试探 D 步的四类和出生年核对 C 步的表（第 0 节"Wikidata 试探"）。导入 bias_wikidata_probe.py、bias_wikidata_birthcheck.py、bias_nationality_comparison_r3.py、stage1_r3_review.py 的函数，计数逻辑照抄两个 Wikidata 脚本的 main()；读存盘的 out/bias_chapter/wikidata_probe/main.json，不联网，不连数据库；只打印，不写文件。SHA-256 前 8 位 f72fcc4b。

**当前输出 out/（每次运行覆盖同名文件，按阶段分子文件夹）：**
- out/stage1_composer/（31 个文件；2026-11-18 多了下面"作者候选表"那一项的 2 个和"阶段 1 修订 r2"那一项的 4 个，2026-11-19 多了"阶段 1 修订 r3"那一项的 4 个）：
  - 阶段 1 脚本写的：composer_map_imslp.csv、composer_map_maestro.csv、composer_map_giantmidi.csv、composer_report.md、composer_review_queue.csv、composer_review_queue_counts.csv、composer_overrides_log.csv、composer_ambiguous_review.csv、composer_unmatched_candidates.csv、composer_artist_without_works_review.csv、composer_validation.csv、maestro_composer_review.csv、maestro_composite_review.csv、maestro_composite_roles.csv。
  - 阶段 1c 的结果，不再更新：stage1c_summary.md、stage1c_baseline.csv、composer_changes_1c.csv。
  - 阶段 1d 及其修订，由 stage1d_summary.py 生成：stage1d_summary.md、composer_changes_1d.csv。
  - overrides 机制的测试证据：stage1d_overrides_test_input.csv、stage1d_overrides_test_log.csv。
  - 作者候选表（2026-11-18，stage1_giantmidi_authors.py 写的）：composer_map_giantmidi_authors2022.csv（18,067 行，列和 composer_map_giantmidi.csv 相同）、composer_map_giantmidi_authors2022_check.md（自检和分母）。
  - 阶段 1 修订 r2（2026-11-18，stage1_composer_alignment_r2.py 写的）：composer_map_imslp_r2.csv、composer_map_giantmidi_r2.csv（列和旧对照表相同，另加 r2_rule、r2_variant）、composer_map_manual_checked.csv（人工核对表用自己的名字对齐，另加 r2_rule、r2_variant、source_split_key、split_uncertain）、stage1_r2_report.md（验收材料）。**这些新对照表还没有验收，阶段 3 和 out/bias_chapter/nationality_comparison.md 仍然用旧对照表。** 已被 r3 取代，只作比较。
  - 阶段 1 修订 r3（2026-11-19，stage1_composer_alignment_r3.py 写的）：composer_map_imslp_r3.csv、composer_map_giantmidi_r3.csv（列和旧对照表相同，另加 r2_rule、r2_variant，列名沿用 r2）、composer_map_manual_checked_r3.csv（人工核对表用自己的名字对齐，另加 r2_rule、r2_variant、source_split_key、split_uncertain）、stage1_r3_report.md（验收材料）。**用户 2026-11-19 验收通过（加复核修正表 validation/stage1_r3_review.csv）。** 套用复核修正表后的对照表不另存，读时经 stage1_r3_review.py 的 load_reviewed_map。
  - stage1c_summary.md 和 stage1d_summary.md 是整理前生成的，里面的说明文字仍写着 V1/ 和 out/。没有手改，读的时候分别换成 archive/ 和 out/stage1_composer/。
- out/stage2_work/（12 个文件；2026-11-18 改正，以前写的 11 个漏了 stage2_imslp_plan.md）：
  - 阶段 2 脚本写的：work_map_maestro.csv、maestro_aligned.csv、work_candidates_maestro.csv、work_review_queue_maestro.csv、work_acceptance_sample_maestro.csv、work_overrides_log.csv、stage2_maestro_summary.md。其中 work_acceptance_sample_maestro.csv 是每轮新抽的样本，第五轮以后的这一份都不需要填。
  - stage2_acceptance_report.py 写的：acceptance_report_maestro.md（第四次运行的验收报告）。
  - override_import_maestro.csv：2026-11-16 把用户的核对决定导入 work_overrides.csv 时的逐行记录（包括 31 行 lookup 各自找到了什么），由 Claude 的一次性导入步骤写，阶段 2 脚本只读它来写摘要。
  - 计划：stage2_plan.md。
  - IMSLP 作品层的计划：stage2_imslp_plan.md（2026-11-17 写，会议后执行；见第 1 节"两个用途"）。
  - 2026-11-14 的只读查询：stage2_maestro_lookup.md（Gretchen、Venezia e Napoli、Symphonic Etudes）。
- out/stage3_composer/（4 个文件，2026-11-16 新建）：
  - 计划：stage3_composer_plan.md（Claude 写、用户确认的计划，含只读统计的数字）。
  - stage3_composer_master.py 写的：composer_master.csv（一个 MB 作曲家一行，7,930 行，35 列）、composer_master_report.md（覆盖率、国籍分布、清单、已知问题、稿子的局限说明草稿）、composer_not_in_master.csv（没进总表的 key，每个来源 key 一行，带原因）。
- out/stage3_composer_authors2022/（3 个文件，2026-11-18 新建，stage3_composer_master_authors2022.py 写的；2026-11-18 下午起只作参考，不作为论文数字的来源）：composer_master.csv（一个 MB 作曲家一行，7,312 行，41 列）、composer_master_report.md（自检、分母、覆盖率、国籍分布、British 错误、人工核对表和 MB 的一致率）、composer_not_in_master.csv。
- out/stage3_composer_r3/（3 个文件，2026-11-19 新建，stage3_composer_master_r3.py 写的）：composer_master.csv（一个 MB 作曲家一行，列和旧总表相同）、composer_master_report.md（开头写明服务于用途 A；自检、复核修正表和覆盖率、新旧作曲家数、新加的作曲家按来源和规则分、旧总表有新总表没有的、上溯到国家和 Europe 留空的人数、国籍覆盖率、没进总表的原因）、composer_not_in_master.csv。**2026-11-21 复核修正表再加 10 行 reject 后重跑，已重新冻结（第 0 节）**：当时 8,288 位，比上一版去掉 7 位，其余作曲家和上一版逐列相同。**现在（2026-12-01 更正）：8,289 位**，比 2026-11-21 以前的 8,295 位去掉 6 位（Thomas Carter、Antoine Gilis、Francisco Delgado、Robert Emmerich、Oliver King、William Marshall，都没有别的 usable key）；2026-11-21 那一轮也去掉了 Émile Wesly，作者 2026-11-30 撤销 reject 后他回到总表（第 0 节 v8 小节）。现行指纹：composer_master.csv 1c9c6b27、composer_master_report.md 5207274a、composer_not_in_master.csv e5e05e5f（2026-11-21 时 acaf0568、9595cdd6、428ffa5f；那之前的一版在 archive/review_r6_pre/）。
  - 原文见 docs/history.md 的'第 4 节 out/stage3_composer_r3/ 一条'。
- out/bias_chapter/（用途 A 专用，2026-11-17 新建；见第 1 节"两个用途"）：
  - bias_unmatched_check.py 写的：unmatched_check.md（没配上的作曲家：拼写、artist_without_works、国籍对比；开头写明服务于用途 A）。
  - bias_data_provenance.py 写的：data_provenance.md（2026-11-18；原始表的来历：文件清单、作者候选表和复现表的比较、关键词粗查、国籍和生卒年错误、两个生成脚本读代码的结果；开头写明服务于用途 A）。
  - bias_giantmidi_corpus.py 写的：giantmidi_corpus.md（2026-11-18；GiantMIDI-Piano 曲目清单的重建：文件清单、选曲规则、每层的行数、和别的表的关系、来历补充；开头写明服务于用途 A）。
  - bias_nationality_comparison.py 写的：nationality_comparison.md（2026-11-18 下午，晚上加分类；论文用的国籍对比表：按作曲家数的主表、只算有国籍的作曲家的表（2.1 节）、按行数的副表、作者自己写的国籍、重叠、不一致的分类（第 6 节）、人工核对表和 MB 不一致的完整名单（附录 A）；开头写明服务于用途 A 和下午的决定）。
  - bias_nationality_comparison_r3.py 写的：nationality_comparison_r3.md（2026-11-19；r3 版的国籍对比表，各节和旧版相同，另加第 7 节"和旧版比"；人工核对表用直接对齐的结果）。**用户 2026-11-19 决定：这份是论文用的国籍对比表；旧版 nationality_comparison.md 保留，只作比较。** **2026-11-21 再加 10 行 reject 后重跑，已重新冻结**：有国籍 IMSLP 2,830、MAESTRO 44、复现表 7,454、人工核对表 1,557；人工核对表一致 1,329、不一致 130；2026-11-21 时第 6.1 节 错误 19（高 10、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130，SHA-256 前 8 位 ae9da0e7（上一版 c36297d3 在 archive/review_r6_pre/）。现在（2026-11-26 更正）：第 6.1 节 错误 16（高 13、中 3）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130，SHA-256 前 8 位 00b345ac（2026-11-25 重新冻结）。（2026-12-04：按现行分类表的报告是 out/checks/nationality_comparison_r3_2026-12-04_v27.md；out/bias_chapter/ 这份是 2026-11-30 的，18d59edb，不改写；脚本默认写 out/checks/ 的带日期新文件。）
  - bias_era_comparison.py 写的：era_comparison.md（2026-11-19；年代对比表，开头写明服务于用途 A；来源、对照表、分母和国籍对比 r3 相同）。**2026-11-21 再加 10 行 reject 后重跑，已重新冻结**：有 MB 出生年的 IMSLP 2,900、复现表 7,330；第 7 节（按 IMSLP、复现表的行数分层）IMSLP 1 行 19.26%、100 行以上 67.57%。SHA-256 前 8 位 81199dc0（上一版 90ad12e9 在 archive/review_r6_pre/）。
    - 以上两条的原文见 docs/history.md 的'第 4 节 nationality_comparison_r3.md 和 era_comparison.md 两条'。
  - bias_era_year_mismatch.py 写的：era_year_mismatch.md（2026-11-20；开头写明服务于用途 A；年份对不上的配对清单：复现表 98 位、人工核对表 28 位、IMSLP 17 位，按来源和 method 的汇总，各年代配上 MB 的比例）。聊天里的 Claude 2026-11-20 审过，结果是复核修正表加的 36 行 reject；报告本身没有重跑，数字是加 reject 之前的。
  - bias_unverified_sample.py 写的：unverified_matches_sample.md（2026-11-20；开头写明服务于用途 A；无法核对年份的配对：IMSLP 285 个、复现表 1,144 个、人工核对表 27 个，按 method 计数，每个来源随机抽 30 个）。SHA-256 前 8 位 12ab57bc。**已审（2026-11-20，聊天里的 Claude）**：IMSLP 30 个里对 21、错 0、判断不了 9；复现表 30 个里对 17、错 3、判断不了 10；人工核对表 27 个里对 20、错 0、判断不了 7；错的 3 个（Carroll, Earl；Moss, John；Galilei, Galileo）最后一轮已 reject。报告本身没有重跑，数字是最后一轮之前的。
  - bias_risky_matches.py 写的：risky_matches.md（2026-11-20；开头写明服务于用途 A；四类有风险的配对：第一类 94 位、第二类 1 位、第三类 156 位、第四类 9 位，去重 248 位；抽样里查出的 3 个配错都在第一类）。SHA-256 前 8 位 2314046b。**已审（2026-11-20，聊天里的 Claude）**：248 位里 51 位整位配错（已 reject），6 位多挂了一个配错的 key（已 reject 那个 key），9 位判断不了、保留（Parker, Danny；Fournier, Camille；Suárez, Daniel；French, Frank；Palmer, John；Wright, Christopher；Bouchard, Christian；Zheng, Joseph；Yamamoto, Jun），其余 182 位判断为对。审查结果就是复核修正表最后一轮加的 70 行。报告本身没有重跑，数字是最后一轮之前的。
  - bias_unmatched_audit.py 写的：unmatched_audit.md（2026-11-18；没配上 MB 的作曲家的随机抽样检查：两边没配上的总数和原因分布、找候选的办法、汇总、200 个样本逐行的候选；开头写明服务于用途 A）。
- out/piece_selection/（用途 B 专用）还没有建，开始用途 B 的分析时再建。
- out/ 根下现在没有文件。

**备份 archive/**：完整的备份清单 2026-11-24 原样移到 docs/history.md 的'第 4 节 备份 archive/ 清单'（原第 280-332 行）。被脚本读、不能动的备份：archive/frozen_2026-11-21/、archive/frozen_2026-11-20/、archive/review_r4_pre/、archive/review_r5_pre/、archive/review_r6_pre/、archive/nationality_r3_pre/、archive/nationality_review_docs_pre/、archive/stage3_r1/、archive/stage2_r6/、archive/pre_reorg_2026-11-14/、archive/legacy/（不要使用，不要在其上修补，也不要删除）。

**其他：**
- README.md：给用户看的目录说明和"平时只需要打开的文件"清单。（2026-12-06 起 README.md 是面向大众的说明；目录说明、文件清单和维护记录原样挪到 docs/PROJECT_RECORD.md，见第 0 节 v34。）
- reorg_progress.md：逐步进度记录（2026-11-14 整理文件夹；2026-11-15 第五轮：验收、改规则、写 override、重跑）。
- musicbrainz-docker/：本地 MusicBrainz 数据库的 docker 配置。
- __pycache__/：Python 缓存。其中 reshape_final_corpus.pyc 对应的 .py 已不存在；有几个缓存是旧版本脚本编译出来的，Python 运行时会自动更新。

---

## 5. 三个来源表的事实 [已核对]

### 来历和命名（2026-11-18 用户定的）

来历的证据和数字在 out/bias_chapter/data_provenance.md（bias_data_provenance.py 写的）。两个外部项目文件夹不属于本项目，只能读：不运行里面的任何脚本（会联网抓取，要跑几十个小时），不修改、不移动、不复制进本项目（raw/composers_manually_checked.csv 这一份是用户 2026-11-18 自己复制的，见本节 D），不执行会改动它们的 git 命令（fetch、pull、checkout、stash 等）：
- GiantMIDI：E:\Github\GiantMIDI-Piano
- IMSLP：D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\imslp_dataset

命名规则（报告和论文里）：
- GiantMIDI 作者在仓库里发布的 resources/full_music_pieces.csv 叫"GiantMIDI 作者候选表（2022 年仓库发布）"，英文 "GiantMIDI candidate list (authors' release, 2022)"。
- 用户的复现，也就是 raw/full_music_pieces.tsv，叫"GiantMIDI 候选表（2026 年复现）"，英文 "GiantMIDI candidate list (our 2026 re-run)"。
- composers_manually_checked 叫"GiantMIDI 作者人工核对的作曲家表"。
- 简称说明（用户 2026-11-22 定的）：本文件里的旧简称"人工核对表"指 GiantMIDI 作者作曲家表（raw/composers_manually_checked.csv，即上面的"GiantMIDI 作者人工核对的作曲家表"）。"人工核对"是作者论文的说法，本项目没有核对过这张表，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。从 2026-11-22 起，新报告和回复一律叫"GiantMIDI 作者作曲家表"，提到"人工核对"都写成"作者论文称人工核对过"；冻结的旧文件名和旧报告不改。这张表自带的国籍列以后如果要用，叫"GiantMIDI 作者标注的国籍"。
- 三样都不能叫 GiantMIDI-Piano。现有报告和总表里写 "GiantMIDI" 的地方都指 2026 年复现那份；已有的文件名、列名、报告字样不改。错误只能算到实际出现它的那张表头上。
- 措辞规则（用户 2026-11-23 定的）：讲 IMSLP 上有多少作曲家、作品时，说"作曲家页""作品页"，不说"乐谱"。本项目没有查过 IMSLP 的乐谱文件能不能下载（用户发现不少巴西作品页的乐谱因版权被撤）；这一点对 GiantMIDI 和 MAESTRO 的分析没有影响，因为它们都不用 IMSLP 的乐谱文件。
- 据作者发布的 YouTube 匹配表（resources/full_music_pieces_youtube_similarity_pianosoloprob_split.csv）重建的清单叫"GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）"，英文 "GiantMIDI-Piano piece list (reconstructed from the authors' released metadata)"。这个名字的依据 [已核对：out/bias_chapter/giantmidi_corpus.md 第 3 节]：按作者代码的规则得到 10,855 首、2,786 位，和仓库 README 的数字相同。它只是清单，不含 MIDI 文件；清单每次在内存里重建，不复制进本项目。

（已被 2026-11-18 下午的决定取代的一段旧决定，2026-11-24 原样移到 docs/history.md，原第 359 行。）

**用户 2026-11-18 下午的决定（现行）：**
- 论文里 GiantMIDI 这一侧只用两样：
  1. GiantMIDI 候选表（2026 年复现），即 raw/full_music_pieces.tsv：按作者方法（dataset.py）跑出来的更新版原始表，反映 2026 年的 IMSLP（缺 IMSLP 作曲家页里只有靠首字母扩展才抓得到的 7 个分组、13 位作曲家，见 out/bias_chapter/giantmidi_corpus.md 第 7.2 节）。
  2. GiantMIDI 作者人工核对的作曲家表，用户已复制到 raw/composers_manually_checked.csv：GiantMIDI-Piano 的 2,786 位作曲家。作者论文说对他们的国籍和生卒年做过人工核对；本项目查到仍有明显错误（例如 Brahms、Poulenc 标成 British），见 out/stage3_composer_authors2022/composer_master_report.md 第 4、5 节。
- 作者候选表（2022）和 YouTube 匹配表不再用来做分析。out/stage3_composer_authors2022/、composer_map_giantmidi_authors2022.csv、giantmidi_corpus.md 都保留，不删不改，只是不作为论文数字的来源。
- 复现表每人最多 200 行，不是作者的方法。原因最可能是翻页请求被 IMSLP 的人机验证页挡住：最后一次翻页留下的 _tmp.html 是直接证据，其余翻页是推断（out/bias_chapter/data_provenance.md 第 6.1 节）。所以论文里复现表按作曲家数用；按行数的数字只作参考，并注明。
- 论文用的国籍对比表在 out/bias_chapter/nationality_comparison_r3.md（用户 2026-11-19 决定，用 r3 对照表和新分类表）；旧版 out/bias_chapter/nationality_comparison.md 保留，只作比较。
- 用户 2026-11-18 决定：论文不做 MuseScore（abstract 里提到，但 MuseScore 的数据更混乱）。

### A. imslp_piano_solo.csv
- 54,203 行，编码 utf-8-sig，列：Work Title、Composer、Year、URL。
- Composer 是 "姓, 名" 格式，等于 IMSLP 的作曲家分类页名，也等于 URL 末尾括号里的名字（解码后全部 54,203 行 100% 一致）。保持原样，不要翻转。共 10,492 个不同的作曲家，极度长尾：Simpson, Cameron Lee 一人 987 行，Liszt 约 349 行，Czerny 约 317 行。
- 含非人名字符串（约 606 行的 Composer 不含逗号）。这些不参与匹配，标记 excluded_non_person。规则照代码（stage1_composer_alignment.is_excluded，2026-11-26 更正）：不分大小写，等于 anonymous、various、traditional，或以 " - pseudonym" 结尾，或以 "folk songs," 开头。IMSLP 去掉 7 个 key（378 行：Anonymous、Various、Cramer - Pseudonym、Ottaviano - Pseudonym 和 3 个 Folk Songs）；复现表去掉 41 个（942 行，全是 Folk Songs）；PBSCR 去掉 3 个（都是 Folk Songs）。
- Work Title 丢了作品号。URL 解码后去掉末尾 "(作曲家)" 得到的标题更完整，例如 Work Title "Mazurka" 对 URL 标题 "Mazurka, Op.131"。按粗略正则统计，URL 标题含作品号的约占 41%，Work Title 列只有约 2.8%，有约 20,777 行是 URL 里有作品号而 Work Title 没有。后续作品匹配一律用 URL 标题，记为 src_title。
- Year 是混合文本，不是干净的创作年份：约 23,140 行纯四位年份；约 10,830 行是"年份加文字"，其中既有 "1768 ca."、"1882 (December 13)" 这类创作时间的修饰，也有 "1830 Mainz: Schott" 这类出版信息；约 2,632 行是 "1857-61"、"ca.1907"、"1825?"、"2001, revised 2005 & 2015" 之类；16,288 行为空。处理方式：原样保留为 src_year_raw，另派生 src_year_first（用 (?<!\d)(1\d{3}|20[0-2]\d)(?!\d) 取第一个合法年份）。它既不是创作年份也不是出版年份，不得作为 composition_year 的兜底。
- imslp_piano_solo_with_year.csv 是上表中 Year 非空的子集：37,915 行，URL 与 Year 完全相同，不单独对齐，需要时从总表筛选。
- **来历**：
  - 用户说明（2026-11-17）：imslp_piano_solo.csv 是用户参考 GiantMIDI 的程序自己抓的，没有用 GiantMIDI 的钢琴独奏判定和 YouTube 关联判定，没有国籍和生卒年。imslp_piano_solo_with_year.csv 是它 Year 非空的子集，不是另一次抓取。
  - [已核对：out/bias_chapter/data_provenance.md 第 1、6.2 节] 两个文件和 IMSLP 外部文件夹里的同名文件逐字节相同。写 imslp_piano_solo.csv 的是那里的 imslp_crawler.py：用 IMSLP 的 API 取 Category:For_piano 的作品页，按 Instrumentation 字段过滤；Year 依次取 "Year/Date of Composition"、"First Publication"、"Year of First Publication"，所以 Year 混着创作和出版信息。with_year 的四列和总表 Year 非空的行集合完全相同；文件夹里没有写它的脚本。
  - 抓取日期（2026-11-21 只读查）：[已核对：文件系统时间，+13:00] imslp_piano_solo.csv 最后修改 2026-10-14 18:08:21（raw/ 和外部文件夹两份相同；raw/ 这份的创建时间 2026-11-09 18:05 是复制进项目的时间），外部文件夹那份创建于 2026-10-14 10:30:20；with_year 最后修改 2026-10-14 18:26:06。外部文件夹没有日志文件（imslp_crawler.py 的 logging.basicConfig 没有 filename，日志只打到终端），也不是 git 仓库；CSV 里没有日期列。[推测] imslp_crawler.py 先写表头再逐条追加，所以最后修改时间约等于抓取结束的时间，数据反映 2026-10-14 的 IMSLP；开始时间看不出来（Windows 上用 "w" 重写文件不改创建时间，10:30 可能是更早一次运行建的；imslp_crawler.py 最后修改于 17:18，也在这段时间里）。

### B. maestro-v3.0.0.csv
- 1,276 行，列：canonical_composer、canonical_title、split、year、midi_filename、audio_filename、duration。
- year 是演奏年份（2004 到 2018），不是创作年份。改名为 performance_year，不得进入任何创作年份字段。
- canonical_composer 是 "名 姓" 格式。其中 54 行（27 种字符串）形如 "A / B"，例如 "Johann Sebastian Bach / Ferruccio Busoni"。大多是"原作曲家 / 改编者"，但第一项不一定是原作曲家 [已核对：用户确认]：
  - "Franz Liszt / Camille Saint-Saëns" 的 "Danse Macabre S555/R240" 是 Liszt 改编 Saint-Saëns。
  - "Johann Christian Fischer / Wolfgang Amadeus Mozart" 是 Mozart 作的变奏曲，主题来自 Fischer。
- **更正**：以前写的"拆成 composer_main 和 arranger，匹配用 composer_main（默认第一项）"已作废。现在不默认任何一项是原作曲家：角色只由用户在 overrides 里用 set_roles 指定；没有指定的字符串标为 roles_unresolved，这些行暂时没有作曲家。复核队列的 suggested_roles 列只是建议，不会自动应用。规则和数字见第 8 节。
- 只有 856 个不同的 (composer, title) 组合（同一首被多位选手演奏），约 75% 的标题含作品号。canonical_composer 共 60 种：33 种是单个人名，27 种含 " / "。只出现一个 " / "，没有三个人的。

### C. full_music_pieces.tsv
- 213,556 行，tab 分隔，utf-8，列：surname、firstname、music、nationality、birth、death。
- 作曲家 key = surname + ", " + firstname，与 IMSLP 分类页名同格式；IMSLP 的作曲家约 97% 能在 GiantMIDI 里精确对上。GiantMIDI 共 27,427 个不同作曲家，其中只有约 37% 在 IMSLP 钢琴独奏表里。
- 每位作曲家最多 200 行（88 位恰好 200 行，没有超过的），所以这是封顶的列表，不是完整曲目。以后不能用行数代表曲目多寡。
- nationality 约 51%、birth 和 death 约 49% 是字符串 "unknown"（不是空值）。自带的 nationality 不可靠：Chopin 的 127 行、Bach 的 200 行都标成 "British"。out/bias_chapter/unmatched_check.md 的 C.4 节给 IMSLP 作曲家借用了 2026 年复现表的国籍，所以错误会带过去；作曲家总表的国籍只用 MB，不受影响。这些值原样保留为 src_nationality、src_birth、src_death，用于和 MB 对比，不作兜底，不删除。
- **来历**：
  - 用户说明（2026-11-17）：这份是用户 2026-09-15 在 Windows 上用改过的 dataset.py 重新跑出来的。
  - [已核对：out/bias_chapter/data_provenance.md 第 1 节] 它和 GiantMIDI 外部文件夹里 demo_full 2026-09-16/full_music_pieces.csv 逐字节相同（SHA-256 前 8 位 88db2e21），文件修改时间 2026-09-15 20:52。它的列和 dataset.py 的 create_meta_csv 写出的列相同；这一步在搜 YouTube 和判断钢琴独奏之前，所以是候选表，不是 GiantMIDI-Piano 语料库。
  - dataset.py 的版本（out/bias_chapter/giantmidi_corpus.md 第 7.2 节）：[已核对] 复现表写出时，带重音首字母的扩展（提交 8fe5c332，2026-09-16 00:11:51 +12:00）还没有生效：扩展专门抓的 13 位作曲家没有一位在复现表里，所以它不是现在 HEAD 的 dataset.py 跑出来的。[推测] 它最可能是提交 6be70a9a（2026-09-15 23:57:39 +12:00）的 dataset.py 或和它很接近的工作区版本跑出来的；这个提交比复现表晚约 3 小时，这期间工作区有没有改过，git 里看不出来。
  - [已核对：同上] GiantMIDI 作者在仓库里发布过一份候选表：resources/full_music_pieces.csv，上游提交 3d22a5d3（2022-01-21），SHA-256 前 8 位 d8c57ea3（这台电脑上检出后的文件，CRLF 换行）。raw/ 这份不是作者那份。
  - [已核对：同上] 仓库里还有作者的 composers_manually_checked.csv：最早出现在 manual_labels/composers_manually_checked.csv（上游提交 f00c0723，2021-11-02）；提交 3d22a5d3 又放了一份 resources/composers_manually_checked.csv。两份 SHA-256 前 8 位都是 4841903e。
  - 用户说明（2026-11-17）：用户记得作者回复说只提供了 dataset.py。仓库里有作者的表，两者怎么对上还没弄清。
  - 国籍和生卒年错误、每人 200 行上限的原因（读代码和缓存网页查到的，分了已核对和推测），见 out/bias_chapter/data_provenance.md 第 6.1 节。

### D. composers_manually_checked.csv（GiantMIDI 作者人工核对的作曲家表）
- **来历**：用户 2026-11-18 自己复制进 raw/ 的。[已核对：2026-11-18，cmp 和 SHA-256] 它和 GiantMIDI 外部文件夹的 resources/composers_manually_checked.csv 逐字节相同，SHA-256 前 8 位都是 4841903e。raw/ 现在是 5 个文件。
- 2,786 行，tab 分隔，编码 utf-8-sig，列：composer_name、nationality、birth、death。composer_name 是"名 姓"格式。
- 连到 MB [已核对：out/bias_chapter/nationality_comparison.md 第 1 节]：名字先连到作曲家 key（bias_giantmidi_corpus.py 的 connect_manual，2,785/2,786），再用 composer_map_giantmidi_authors2022.csv 的配对。作者候选表在这里只当名字到 MB 的桥。按 is_excluded 去掉 3 个非人名（Malay、French、Czech Folk Songs）后分母是 2,783。
- 第 1232 行（表头是第 1 行）的名字栏写成了 "British"（British、British、1793、1876），没有连上，算"没配上 MB"。
- 用户 2026-11-18 查证：Charles Collin 有两位同名作曲家；人工核对表把 GiantMIDI 收的那位（1827-1911，法国管风琴家）套上了另一位（1874-1923，只写声乐）的生卒年和国籍。
- 上面"连到 MB"借了作者候选表的配对，不符合第 3 节第 9 条的原则，只用在旧版 out/bias_chapter/nationality_comparison.md。
- 现行（2026-11-19 起）：人工核对表用自己的名字和生卒年直接对齐，结果是 out/stage1_composer/composer_map_manual_checked_r3.csv，读时套用复核修正表 validation/stage1_r3_review.csv（经 stage1_r3_review.py 的 load_reviewed_map；2026-11-20 起表里有 1 行人工核对表的：Nils Larsen reject），用户 2026-11-19 验收通过。usable 1,625 位（2026-11-20 之前 1,626），分母 2,783（去掉同样 3 个非人名）。名字栏写成 "British" 的那一行在 r3 对照表里是 unmatched（name_field_error）。和借桥的结果比 [已核对：out/bias_chapter/nationality_comparison_r3.md 第 1 节]：同一位 1,575，配到不同的 0，只有借桥配上 9，只有直接对齐配上 50（2026-11-26 更正：原来写的 1,576、8 是 2026-11-20 reject Nils Larsen 之前的数）。用它的国籍对比在 out/bias_chapter/nationality_comparison_r3.md，是论文用的国籍对比表（用户 2026-11-19 决定）。

---

## 6. MusicBrainz 的已知事实与陷阱

- link_type 的真实 id [已核对：本地库，阶段 1c 的查询全文和结果在 out/stage1_composer/stage1c_summary.md 第 2 节]：
  - composer 168（artist→work）。55 也叫 composer，但它是 artist→release，不要混用。旧代码只按名字取，拿到 168 纯属运气。
  - arranger 293（artist→work）。295 是 artist→release，297 是 artist→recording。
  - artist 的 IMSLP 链接 754（artist→url），链接形如 .../wiki/Category:Liszt,_Franz。
  - work 之间的 parts 281（work→work）。另一个 AI 说的 278 是错的。方向 [已核对：out/stage2_work/stage2_plan.md 第 1.2 节，用 Chopin Op. 35 和 Schubert D. 664 查过]：entity0 是整体，entity1 是部分，link_order 是乐章顺序。
  - MB 的 work 上的 IMSLP 链接用的是 274 "download for free"（url→work），不是名为 IMSLP 的关系。
  - instrument arranger 282（artist→work）[已核对]；orchestrator 164（artist→work）[已核对]。
  - 脚本里一律按 (name, entity_type0, entity_type1) 查 id 并断言唯一，不要写死数字。
- MB 的 work 上的 IMSLP 链接 [已核对：out/stage1_composer/stage1c_summary.md 第 12 节]：l_url_work 里含 imslp.org 的有 21,349 条，规范化后 20,243 个不同 URL。与 raw/imslp_piano_solo.csv 的 URL 列用同一规范化函数（scheme 和 host 小写、percent 解码、下划线换空格、去掉 # 片段和末尾斜杠）比较，交集是 2,891 个 URL，覆盖 2,891/54,203 行（5.33%），对应 2,989 个 MB work，其中 70 个 URL 连到不止一个 work。阶段 2 里它只能作为一部分作品的精确连接，大部分作品仍要靠作品号等规则。
- IMSLP 的 Composer 可能是改编者 [已核对：同上]：交集里有 2,870 行可比（阶段 1 有匹配，MB 作品也有 composer 关系），其中 2,841 行一致，29 行不一致。不一致的 29 行里：
  - 26 行是改编关系：MB 的 composer 是原作者，IMSLP 的 Composer 在 MB 里是 arranger（12 行）、instrument arranger（13 行）或两者都是（1 行）。例如 Liszt 改编的 Schubert 艺术歌曲。
  - 另外 1 行是 previous attribution，1 行是 publishing，1 行是 MB 重复条目造成的平手（Fisher, Leander）。
  
  所以阶段 2 的候选作品池必须同时包含该作曲家作为 composer、arranger、instrument arranger 的作品；语料库层要区分 composer 和 arranger，或至少有 is_arrangement 标记。
- 本地库的数据时间（2026-11-21 只读查询）：[已核对] musicbrainz.replication_control 一行：current_schema_sequence 31、current_replication_sequence 190240、last_replication_date 2026-11-04 00:22:23 UTC；artist、work、recording、release、url、l_artist_work 等表 last_updated 的最大值都在 2026-11-04 00:16 到 00:22 UTC；statistics.statistic 最新的 date_collected 是 2026-11-04；dbmirror2 的待处理表是空的。项目文档里没有记下载或导入 dump 的日期。[推测] 本地库是 MB 2026-11-04 00:22 UTC 的快照；是直接导入那天的全量 dump，还是导入更早的 dump 再跑 replication 到这个包，库里看不出来。
- MB 的 artist 没有国籍字段，只有 area 和 begin_area。所以输出列叫 mb_area 和 mb_birth_place，不要叫 nationality。
- MB 的 work 没有日期字段，创作年份只能来自 composer 关系上的起止日期，缺失本来就很多。
- MB 的名字里有特殊的连字符 [已核对]：Rimsky-Korsakov、Rameau 的 MB 名字中间是 U+2010。规范化统一连字符后，MAESTRO 的 Jean-Philippe Rameau 已经命中。
- "Albert, Charles d'" 没命中的真实原因 [已核对]：MB 里这个人叫 "Charles d'Albert"，用的是 ASCII 撇号。问题出在把"姓, 名"翻转时多了一个空格，变成 "Charles d' Albert"。之前"弯撇号"的推测不成立。
- 规范化函数的现状：统一 5 种连字符和 3 种撇号；翻转"姓, 名"时，如果名字部分以撇号结尾就不加空格；21 个断言测试全部通过。用户决定不再追加规范化规则。已知副作用：NFKD 会把西里尔字母 "й" 变成 "и"。来源和 MB 两侧用的是同一个函数，所以不影响匹配。
- 许多俄语作曲家的 mb_name 是西里尔字母，Chopin 是 "Fryderyk Chopin"（来源里写 "Frédéric Chopin"）。不能把 mb_name 当显示名，以 mb_gid 作键，显示名用 mb_name_latin，取值顺序见第 8 节。
- MB 里有同一个人的重复条目 [已核对]：生卒年完全相同、名字写法不同。例如 "Leander Fischer" 和 "Leander Fisher"（都是 1850-）、"Jan Nepomuk Vent" 和 "Johann Went"（都是 1745-1801）、"Jan Václav Stich" 和 "Giovanni Punto"（本名和艺名）。这是第 8 节平手规则的依据。
- 同名不同人很常见 [已核对]：
  - "Roberts, John" 在 MB 里有 1807-1876 和 1944-2025 两位。
  - "Miller, Steve" 的候选里有一位 1943 年生的摇滚乐手（68 个作品）。
  - IMSLP 的 "Cummings, Robert" 经 alias 配到了 Rob Zombie。
  
  所以候选不是同一个人时，不自动选。
- imslp_url（精确 URL 键）比名字匹配更可靠：它能连上 MB 里拼写有出入的名字，例如 "Guglielmi, Pietro Alessandro" 对 MB 的 "Pietro Alessandro Gugliemi"，"Ryazanov, Pyotr" 对 "Pyotr Ryananov"。
- 只按名字匹配时，候选 artist 必须在 composer 关系下至少有一个作品，否则容易匹配到同名歌手。imslp_url 是精确键，不需要这个限制。（2026-11-26 更正：这一条只对阶段 1 的 sort_name、name、alias 三步成立；r3 的两条规则不要求有作品，但要求 MB 类型是 Person 或没标，见 stage1_composer_alignment_r3.py 的 lookup。）

---

## 7. 阶段进度与结果快照

（阶段 0：检查，已作废，2026-11-24 原样移到 docs/history.md，原第 453-455 行。）

### 阶段 1：作曲家层对齐
匹配顺序（取第一个有候选的步骤，记录 method 和 match_step，不使用模糊匹配）：
1. imslp_url（IMSLP、GiantMIDI；2026-11-26 更正：GiantMIDI 作者作曲家表在 r3 里按 source "GiantMIDI" 跑 resolve，所以它拆出的"姓, 名"也走这一步，最终 1,625 位里 1,423 位靠它；PBSCR 按 source "IMSLP" 跑，也走这一步）：MB 的 artist 到 URL 的 IMSLP 关系，取 URL 里 "Category:" 之后的部分，做 URL 解码并把下划线换成空格，与来源 key 精确比较。
2. sort_name：来源 key 与 artist.sort_name 比较（仅 "姓, 名" 形式）。
3. name：来源 key 若含逗号则翻转成 "名 姓"，再与 artist.name 比较；不含逗号的直接比较（MAESTRO）。
4. alias：同样对 artist_alias 的 name 和 sort_name 比较。
比较前统一规范化：NFKD 去音符、casefold、合并空格，再统一连字符、撇号和几个不可分解的字母（见第 6 节）。某一步出现多个候选时，按第 8 节的平手规则处理（阶段 1d 起取代"选 composer 作品数最多的"）。

来源 key：
- IMSLP：Composer 原样。
- GiantMIDI："姓, 名"。
- MAESTRO：不含 " / " 的 canonical_composer 原样；含 " / " 的，用 set_roles 指定的 composer_main，没有指定就是 roles_unresolved。

阶段 1b、1c、1d 都已完成：1c 的 10 项结果在 out/stage1_composer/stage1c_summary.md，1d 的结果在 out/stage1_composer/stage1d_summary.md。

（第二版报告（阶段 1b）的结果 [报告]（历史记录，已被下面 1c、1d 的快照取代）：2026-11-24 原样移到 docs/history.md，原第 471-490 行。）

（阶段 1c 结果快照 [已核对：out/stage1_composer/stage1c_summary.md]：2026-11-24 原样移到 docs/history.md，原第 491-498 行。）

（阶段 1d 结果快照（修订前，已被下面"修订后"取代）[已核对：archive/out_stage1d/stage1d_summary.md]：2026-11-24 原样移到 docs/history.md，原第 499-530 行。）

（阶段 1d 第一次修订后的结果快照（已被下面的第二次修订取代）[已核对：out/stage1_composer/stage1d_summary.md 第 0B 节]：2026-11-24 原样移到 docs/history.md，原第 531-552 行。）

（阶段 1d 第二次修订（现行）的结果快照 [已核对：out/stage1_composer/stage1d_summary.md 第 0A 节]：2026-11-24 原样移到 docs/history.md，原第 553-568 行。）

---

## 8. 现行规则（阶段 1d）与当前状态

### 8.1 当前状态（2026-11-24 改写）
- 用途 A：数据 2026-11-21 重新冻结（第 0 节）。2026-11-24 做了收尾整理：盘点报告 out/cleanup_inventory_2026-11-24.md；CLAUDE.md 的历史段落移到 docs/history.md；数据库端口改成只对本机开放。下一步是会议报告。
- 冻结的文件和脚本不要重跑，阶段 1（1c、1d、r3）不要重做；要重跑或改，先问用户。
- 用途 B（会后）：作曲家层复核队列 out/stage1_composer/composer_review_queue.csv 还没填；作品层见第 11 节。
- 2026-11-24 以前的 8.1 原文见 docs/history.md 的'8.1 当前状态'。

### 8.2 自动规则（stage1_composer_alignment.py，参数常量在文件开头）

**平手规则**：某一步匹配出多个候选时：
- 候选的 MB 生卒年完全相同（且不是都为空）：视为 MB 里同一人的重复条目，做确定性选择，先选 composer 作品数多的，再选 mb_artist_id 小的。method 保持 *_ambiguous，resolution = picked_duplicate，其余候选的 gid 写进 alt_mb_gids（分号分隔）。
- 否则（候选是不同的人）：method = ambiguous_unresolved，resolution = unresolved，mb_ 列留空，全部候选的 gid 写进 alt_mb_gids，并进复核队列。
- 例外：MAESTRO 的 Johann Strauss 保持 1c 的选择，即作品数最多的 1825-1899 那位（resolution = picked_exception）。脚本断言这个人的生卒年必须是 1825-1899，否则停止运行。它同时进复核队列，由用户确认。

**alias 降级**（1d 修订后的定义，用户已确认）：IMSLP 和 GiantMIDI 的 alias 命中一律标 alias_unverified，除非"实际比对过且一致"。verified 要同时满足：
- 来源有年份；
- MB 至少有一个年份；
- 所有能比对的年份都不冲突：
  - GiantMIDI 比生年和卒年，每一对相差不超过 1 年（第二次修订时由用户确认；第一次修订时是 10 年）。这和年份冲突标记的 > 10 是两条不同用途的规则，不要合并。
  - IMSLP 要求该作曲家每一个 src_year_first 都落在 MB 生年 + 5 到卒年 + 10 之间。MB 卒年为空就只看下限，生年为空就只看上限。

来源没有年份，或 MB 没有年份，都算无法比对，保持 alias_unverified。
- alias_unverified 的行：confidence = low，usable_for_corpus = no，mb_ 列保留。
- alias_check 列记录核实结果，共 5 种值：
  - verified：实际比对过且一致；
  - unverified_no_mb_dates：MB 没有任何年份；
  - unverified_no_src_years：来源没有年份；
  - unverified_not_comparable：两边年份对不上同一项；
  - unverified_conflict：比对后不一致。
- 修订前用过的旧值 verified_checked、verified_no_src_years、unverified_year_conflict 已不再使用。修订前的 unverified_no_mb_dates 含义是"MB 生卒年不全"，和现在的含义不同。
- alias_check 与 method 后缀 _year_conflict 是两条独立的规则。
- MAESTRO 的 alias 不变。
- 例：Alexander, Robert → Salis（IMSLP 61 行加 GiantMIDI 95 行）。

**年份冲突只标记，不自动拒绝**：只检查非 URL 匹配（sort_name、name、alias 及它们的 *_ambiguous）；imslp_url 和 imslp_url_ambiguous 不受影响。
- GiantMIDI：来源与 MB 的生年、卒年都相差超过 10 年（> 10）。
- IMSLP：src_year_first < mb_birth_year + 5 的行，占该作曲家有年份行的 30% 以上。
- 命中的 method 加后缀 _year_conflict，例如 sort_name_year_conflict、alias_unverified_year_conflict。

**confidence 和 usable_for_corpus**：
- confidence：high 是正常命中；low 是 alias_unverified 或 *_year_conflict；manual 是 overrides 决定的；没有 mb_gid 的为空。
- 语料库层生成作曲家属性时，只能用 usable_for_corpus = yes 的行。alias_unverified 是 no；year_conflict 只标记，所以仍是 yes。

**MAESTRO 的 " / "**：不再默认第一项是原作曲家。这一条更正了第 5 节 B 里"拆成 composer_main 和 arranger，匹配用 composer_main"的做法。
- 没有 set_roles 的字符串，method = roles_unresolved，这些行暂时没有作曲家。
- 两边的人名仍分别在 MB 里匹配，结果在 maestro_composite_review.csv 和 maestro_composer_review.csv。
- 已知反例：Franz Liszt / Camille Saint-Saëns 的 "Danse Macabre S555/R240" 是 Liszt 改编 Saint-Saëns；Johann Christian Fischer / Wolfgang Amadeus Mozart 是 Mozart 作的变奏曲。

**mb_name_latin 的取值顺序**：en 主别名 → mb_name（若已是拉丁字母）→ 其他 locale 的拉丁别名（只在 mb_name 不是拉丁字母时用，主别名优先）→ sort_name 翻转。取值来源写在 mb_name_latin_source。以前按 locale 字母序会取到 "Liszt Ferenc"（hu）、"Nikolo Paganīni"（lv）、"Antoni Soler"（ca）、"Georges Enesco"（fr），已经修正。

**name_mismatch_candidate**：不自动采用；候选 composer 作品数 >= 10 的进复核队列。不再追加规范化规则。

### 8.3 复核队列 out/stage1_composer/composer_review_queue.csv
- 每个候选一行，同一个 key 的候选排在一起，按 n_rows 降序。
- 列：source、source_key、n_rows、category、other_flags、method、src_years、n_candidates、candidate_no、is_current_pick、mb_gid、mb_name、mb_sort_name、mb_birth_year、mb_death_year、mb_area、n_composer_works、context、suggested_roles、decision、chosen_mb_gid、note。
- decision 和 chosen_mb_gid 留空，由用户填写。
- suggested_roles 和 note 只对 maestro_composite 有内容：
  - suggested_roles 是建议的角色，格式为 "composer_main=...; arranger=..."。只作建议，不自动应用。
  - note 写建议的依据。
  - 其他类别的 note 留空。
- suggested_roles 的规则：
  - 看编号归谁：S.、R. 属于 Liszt，BV 属于 Busoni，出现就说明这一版是他们做的；BWV、K.、D. 等属于原作者的目录。Op. 不用。
  - 看人名在标题里的位置：by、after、from、on、's 表示素材来源；"X edition" 表示 X 做的版本。
  - 看作品类型：有 Variations、Fantasia、Paraphrase、super 这类词，按基于别人主题的新作品处理，composer_main 是做这一版的人，arranger 空；否则按改编处理。
  - 判断不出来，或同一字符串的不同标题互相矛盾，就留空。
- category 有 8 种：ambiguous_unresolved、year_conflict、alias_unverified、ambiguous_picked、no_dates_name_match、name_mismatch_candidate、artist_without_works、maestro_composite。最后一种是 1d 为 MAESTRO 的 " / " 字符串新加的。
- 一个 key 只出现在一个主类别下，按上面的顺序决定优先级，其他类别写进 other_flags。
- 只收 n_rows >= 10 的 key。三类例外不限行数：候选作品数 >= 10 的 name_mismatch_candidate、MAESTRO 的 27 个 " / " 字符串、Johann Strauss。
- 各类别的总数（包括不限行数的全部）在 out/stage1_composer/composer_review_queue_counts.csv 和 stage1d_summary.md 第 4 节。
- 队列文件每次运行都会被覆盖，决定不要填在队列里，要写进 overrides。

### 8.4 overrides 机制：overrides/composer_overrides.csv

**文件**：
- 位置在项目根目录的 overrides/，与 raw/、out/ 并列。
- 这是用户的输入文件。脚本每次运行都读它，永远不得覆盖或重写。文件不存在就当空文件。
- 写入记录（Claude 只在用户每次明确授权时写这个文件）：
  - 1d：新建，只有表头。
  - 第二次修订：加了 canonical_title 列，写入 27 条 MAESTRO set_roles，写入前的版本在 archive/out_stage1d_r2/。
  - 之后：追加 Cziffra 一行，追加前的版本在 archive/out_stage1d_r3/。
- composer_main 可以不是字符串里的人名（照常去 MB 匹配），日志里会标 composer_not_in_string。
- 列：source（IMSLP、MAESTRO、GiantMIDI，大小写不限）、source_key、decision、mb_gid、composer_main、arranger、canonical_title（可选）、note。
- 读取时会把文字统一成 NFC 形式，所以从别处粘贴来的带音符字母也能精确匹配。
- 要用 Excel 另存为"CSV UTF-8（逗号分隔）"，否则脚本会停下来提示编码问题。

**decision 的四种取值**：
- accept：接受自动结果，method = override_accept，confidence = manual。建议同时填 mb_gid：如果它和当次的自动结果不一致，这条就不应用，防止自动结果变了还被默认接受。
- reject：mb_ 列清空，method = override_reject。
- use_gid：指定一个 MB artist，method = override_use_gid。mb_gid 必填，而且必须在 MB 里存在。
- set_roles：用于 MAESTRO 含 " / " 的 canonical_composer，source_key 填整个字符串。composer_main 必填，arranger 可以空。2026-11-30 起也可以用于单个作曲家的字符串，但必须填 canonical_title：只改这一个标题的作曲家（例如第 30、31 行），整个单人字符串的 set_roles 仍然不应用（stage1_composer_alignment.py 的 assign_maestro_roles；stage2_work_alignment.py 第 637 行用这一行的角色）。
  - 按行指定：填了 canonical_title 的 set_roles 只作用于该字符串下标题完全相同的行，并且优先于同一字符串的整体 set_roles。没填的作用于整个字符串里没被按行规则覆盖的行。
  - 日志的 rows_matched 列记录每条 set_roles 实际作用的行数。按行规则命中 0 行（例如标题对不上）记为 not_applied，原因里列出该字符串现有的标题。
  - canonical_title 只用于 set_roles。用在其他决定上会被记为 not_applied。
  - 判断"同一个 key 有多条记录"时，按 source、source_key、canonical_title 三项一起判断。
  - 每个"字符串加标题"最终的角色写在 out/stage1_composer/maestro_composite_roles.csv。
  - 角色原则（用户定的）：忠实改编，原作曲家是 composer_main，改编者是 arranger；基于他人主题的新作品（变奏、幻想、Paraphrase、Sonatina 等），做这一版的人是 composer_main，arranger 留空，note 写主题来源。

**应用规则**：
- decision 优先于所有自动规则。
- 地图里的 auto_method、auto_mb_gid 保留自动规则的原结果；override_decision、override_note 记录人工决定。
- 已经人工决定的 key 不再进复核队列。

**日志**：每条记录的处理结果（applied 或 not_applied，以及原因）写在 out/stage1_composer/composer_overrides_log.csv。以下情况都不应用，并写明原因：
- source 或 decision 无法识别；
- source_key 为空；
- 同一个 key 有多条记录；
- gid 在 MB 里不存在；
- accept 没有可接受的对象；
- set_roles 用错了地方；
- key 在该来源里找不到。

这套机制在 1d 用 15 条测试记录验证过，证据在 out/stage1_composer/stage1d_overrides_test_input.csv 和 out/stage1_composer/stage1d_overrides_test_log.csv。

### 8.5 输出文件与脚本

阶段 1 脚本的输出（都在 out/stage1_composer/，每次运行覆盖同名文件）：
- composer_map_imslp.csv、composer_map_maestro.csv、composer_map_giantmidi.csv：每个来源 key 一行。1d 新增的列：
  - confidence、usable_for_corpus、match_step、resolution、alt_mb_gids、alias_check；
  - auto_method、auto_mb_gid、override_decision、override_note；
  - src_birth、src_death（GiantMIDI）；
  - src_year_first_min、src_year_first_max、src_share_before_birth_plus_5（IMSLP）。
- composer_review_queue.csv、composer_review_queue_counts.csv、composer_overrides_log.csv。
- composer_ambiguous_review.csv：所有多候选 key 的全部候选。
- composer_unmatched_candidates.csv、composer_artist_without_works_review.csv、composer_validation.csv。
- maestro_composer_review.csv：每个人名一行，含它在各位置出现的行数。
- maestro_composite_review.csv：27 个字符串，每个一行：角色状态（override、override_by_title、partial、unresolved）、两边人名各自的匹配。
- maestro_composite_roles.csv：每个"字符串加标题"一行，记录最终的 composer_main、arranger，以及来自哪条 override 和它的 note。
- composer_report.md。

运行方式：
- 正式运行：python stage1_composer_alignment.py。
- 测试运行：用 --overrides 和 --out-dir 指向别的文件和目录，不碰正式结果。

其他脚本和备份：
- 摘要脚本：stage1c_summary.py、stage1d_summary.py。只读，比较备份和新结果。
- 备份：archive/out_stage1b/、archive/out_stage1c/。

### 8.6 实现时的解释（全部已由用户确认；第 2、3 条按用户的决定改了规则）
1. 候选生卒年都为空时，按"不同的人"处理（20 个 key）。已确认。
2. alias 的核实：原来的实现（MB 生卒年都非空即可，来源没有年份按"不冲突"）被用户否决，改为 8.2 里"实际比对过且一致"的定义。
3. 用户已确认：冲突标记用 > 10，alias 核实用 <= 1。
4. no_dates_name_match 也算上了 sort_name 命中，比 1c 的口径宽。
5. 队列的行数门槛有 8.3 里说的三类例外。

（8.7 阶段 1c 的任务清单（已完成，保留作记录）：2026-11-24 原样移到 docs/history.md，原第 717-749 行。）

---

## 9. 已淘汰的做法（不要重复）

旧的 reshape_corpus.py 的问题：
- 用 "Year"/"year" 兜底 composition_year：MAESTRO 的 year 是演奏年份（2004 到 2018），会让肖邦、贝多芬的作品显示成 2008 年创作。
- extract_year 的正则 (\d{4}) 没有边界和范围，板号之类的四位数字会被当成年份。
- 没有任何来源标记：composer 和 work_title 是"MB 优先，否则原值"，原始值、MB 的 id、匹配方式和分数都没带出来。一旦作品匹配错了，正确的原始曲名会被错的 MB 曲名盖掉，事后无从发现。也没有 source 列。GiantMIDI 自带的 nationality、birth、death 被丢掉了。
- glob("*mb_aligned*.csv") 会把 _mb_aligned_2.csv、_3.csv 也抓进来，输出名被剥成同一个 _corpus.csv，排序靠后的悄悄覆盖前面的。
- payload 列不存在时被静默丢弃，不报错。
- 作曲家层的信息（国籍、生卒年）绑在作品匹配上：作品没匹配上，连已经认出的作曲家信息也一起丢了。新设计把作曲家层和作品层拆开。

旧的作品对齐脚本的问题：
- 作曲家靠 name IN (...) 精确匹配；古典音乐最硬的匹配键（作品号、编号）没用上；用的是丢了作品号的 Work Title。
- 用 token_set_ratio > 85 做作品标题匹配：只要一方的词是另一方的子集就给满分。实测："Piano Sonata No. 1" 对 "Piano Sonata No. 10 in G major, Op. 14 No. 2" 得 94，对 "Piano Sonata No. 1 in F minor, Op. 2 No. 1" 得 100，"Iberia, Book I" 对 "Iberia: Book II" 得 96。不要再用 token_set_ratio 做作品匹配。
- 用 titles.index(...) 取第一个同名项，MB 里同名作品很多，会取错。
- 乐章通过 UNION 展开，并让子乐章直接继承父作品的年份，这不是它自己的年份。

---

## 10. 后续阶段的设计（现在不要做，等用户确认阶段 1d 的结果并处理复核队列）

### 总体结构（已采用）
两层，永不覆盖：
- 对齐层：每个来源一张表，保留原列，加 mb_ 列、匹配方式、分数、MB id；没对上就留空并标 none。
- 语料库层：由对齐层按规则生成统一标准列，每个字段带 origin 标记（mb 或 source）。原始列不删，用 src_ 前缀放在标准列之后。

标准列：composer、work_title、nationality（见下）、birth_place、birth_year、death_year、composition_year。
附加列：source（imslp_piano_solo / maestro / giantmidi）、composer_origin、work_title_origin、mb_gid 等 id、src_composer、src_work_title（IMSLP 用 URL 标题）、src_nationality、src_birth_year、src_death_year（GiantMIDI）、src_year_raw 和 src_year_first（IMSLP）、performance_year（MAESTRO）。再加各表原有的 payload 列（IMSLP 的 URL；MAESTRO 的 split、midi_filename、audio_filename、duration）。

- composition_year 只来自 MB 的 composer 关系上的起止日期，没有就留空，不用来源的年份兜底。
- 国籍：MB 没有国籍字段，暂时只用 mb_area 近似。如果之后发现长尾覆盖或国籍可靠性成了问题，可以考虑 Wikidata（据我所知它有 IMSLP ID 和国籍属性，[未核对]），但现在不要加。
- 作曲家层的信息（mb_area、生卒年）按作曲家匹配结果直接连接，不依赖作品是否匹配上。
- 作曲家属性只能来自 usable_for_corpus = yes 的匹配（第 8 节）。alias_unverified 的 mb_ 列虽然保留，但不得用于作曲家属性。
- 要区分 composer 和 arranger，或至少加 is_arrangement 标记：IMSLP 的 Composer 可能是改编者（第 6 节），MAESTRO 的 " / " 字符串由 set_roles 指定角色。

### 阶段 2：作品层对齐
待办（按顺序）：
1. ~~先核对 parts（281）的方向~~：已完成，entity0 是整体，entity1 是部分（见第 6 节）。阶段 2 的详细计划在 out/stage2_work/stage2_plan.md，第 9 节有等用户拍板的 10 个问题；用户拍板之前不要写代码。
2. 先从 MAESTRO 做起：只有 856 个不同的 (composer, title)，约 75% 带作品号，可以在小数据上把规则和阈值调对，并让用户人工核对，再放大到 IMSLP 和 GiantMIDI。MAESTRO 的 27 个 " / " 字符串最好先由用户写好 set_roles，否则这 54 行没有作曲家。
3. 作品层的人工决定也用 overrides 机制：单独一个输入文件（文件名开工时和用户确认），脚本只读，优先于自动规则，每条记录的处理结果写日志，规则同第 8.4 节。

规则：
- 候选范围限制在已匹配到的作曲家的作品内，而且必须同时包含该作曲家作为 composer、arranger、instrument arranger 的作品（第 6 节）。instrument arranger 的 link_type id 用时按名字查。用哪些置信度的作曲家匹配来限定候选范围（例如 alias_unverified 要不要用），开工前先问用户。
- 先抽取作品号（Op.、BWV、K./KV、D.、Hob.、S.、L.、WoO、RV、HWV、Sz.、BB）、编号（No.）和调性，做精确匹配；模糊匹配只作兜底，用 token_sort_ratio 或 WRatio，并要求与第二名拉开差距。
- 输出前两名候选、分数、匹配方式；低于阈值的进人工核对文件，不强行匹配。
- IMSLP 的 URL 精确连接（阶段 1c 已核对）：MB 的 work 上有 21,349 条 IMSLP 链接（link_type 274 "download for free"），与 IMSLP 表 URL 的交集是 2,891 个，只占 5.33% 的行。这部分先按 URL 精确连接（70 个 URL 连到多个 MB work，要另外处理），剩下约 95% 走上面的规则。URL 连接到的作品也要核对作曲家角色，因为它可能是改编。
- 粒度：用户说过"sonata 不管几个乐章都算一首"。对齐时同时记录 mb_work_id 和 mb_parent_work_id，粒度留到分析时再选，不要用 UNION 把乐章展开成新行，也不要让乐章继承父作品的年份。parts 关系是 link_type 281，方向见待办第 1 条。

### 阶段 2 的已定规则（用户 2026-11-13 对 out/stage2_work/stage2_plan.md 第 9 节的决定）

十个问题的决定：
1. 匹配单位：按（canonical_composer, canonical_title）去重后的组合匹配，再连回全部行。
2. 粒度：合集里的单曲，mb_work 记那一首，mb_parent_work 记合集；单个乐章记乐章，上级记整首。
3. 改编行找不到改编版作品时退回原作，但必须标 is_arrangement = yes、match_method = original_work_of_arrangement，并进人工核对。不能悄悄退回，因为改编版和原作的钢琴写法不同，用户的分析要能区分。
4. 基于他人主题的新作品，只在 composer_main 的作品里找，不退回主题来源作曲家。
5. orchestrator 不进候选池，只在摘要里统计受影响的数量。
6. 模糊兜底用"第一名 >= 90、比第二名高出 >= 8"。用户 2026-11-13 第二次表态：暂时保持这个值，最终值仍未定。
7. 同名重复作品按"粒度、comment 是否为空、是否挂在 parts 结构里、录音数"的顺序选，仍然并列就进人工核对。
8. 作品层的 overrides 文件是 overrides/work_overrides.csv。
   - 列：source、canonical_composer、canonical_title、decision、mb_work_gid、note，加可选列 is_arrangement（2026-11-16 起：写 yes 的，结果 is_arrangement 记 yes；空的按现有规则算；只能是 yes 或空）。
   - decision：accept、reject、use_work_gid。
   - 匹配组合时，canonical_composer 和 canonical_title 两边都去掉首尾空格（并统一成 NFC）再比，中间的空格不动；去掉后对上几个组合就作用于几个（2026-11-16 用户决定）。MAESTRO 有 2 对标题只差末尾空格（Bach "Prelude and Fugue in E Major, WTC I, BWV 854"、Beethoven "Thirty-Two Variations in C minor, WoO 80"），按同一个标题处理。work_overrides_log.csv 的 n_combos 列记每条作用到几个组合，大于 1 的列在摘要里。函数是 stage2_work_alignment.py 的 override_key，单元测试 override_key_tests（5 条）。
   - 2026-11-13 经用户授权创建，只有表头。脚本只读。
9. 验收：抽 100 个自动接受的组合，按 match_method 分层（模糊匹配至少 15 个），报告按组合和按行加权的准确率，附 Wilson 95% 置信区间。
10. 不建同义词词典，缩写和错拼的标题走模糊匹配或进人工核对。

用户补充的三点：
- A. 单个作曲家的行，如果作品是通过 arranger 或 instrument arranger 关系配到的，标 is_arrangement = yes，并带出作品真正的作曲家（列 mb_work_composer_gid、mb_work_composer_name）。自动检查：composer_main 必须出现在所配作品的 composer、arranger 或 instrument arranger 关系里，不一致的数量必须是 0。
- B. 部分乐章的标题（例如 "Sonata No. 1, 2nd, 3rd and 4th movements"）自动配到整首，granularity = partial_movements，只做标记，不进人工核对。整首和乐章的粒度对不上，仍然进人工核对。
- C. 摘要开头先写：自动接受的组合数和行数、needs_review 的组合数和行数、review_reason 的分布。

实现时 Claude 加的规则，**用户已确认**（2026-11-13）：
- 标题和候选都有作品号、但没有任何一个相同（例如 Op. 8 对 WoO 22），算矛盾，排除。
- 读德语调名：B-dur 是降 B 大调，h-Moll 是 b 小调，es、as、fis 等同理。MB 里有德语作品名，例如 "Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41"。
- MB 合集单曲名里的罗马数字序号（"S. 139: XII. Chasse-neige"）当作编号 12，与来源的 "No. 12"、"S.139/12" 对应。
- comment 只写着 "for piano"、"piano solo"、"original ..." 的，按原作对待，不算改编版。

第一次运行时 Claude 加的另外两条，**用户已确认（2026-11-14）**：
- 精确匹配剩多个候选时，先留下调性和标题完全一致的，再按第 7 条的顺序选。
- 模糊匹配里的"第二名"指另一个不同的作品：和第一名同名的重复条目、它的上级和下级不算。

### 阶段 2 的修订规则（用户 2026-11-13 看过第一次运行的摘要后定的）

1. **改编行必须核对改编者**：改编行（set_roles 指定了 arranger）不管经由哪一步配上，都检查 arranger 是否在所配作品（或它的上级）的 arranger 或 instrument arranger 关系里。
   - 结果写在列 arranger_in_work_relations：yes、yes_on_parent、no、unknown。
   - 不是 yes 或 yes_on_parent 的，一律 match_method = original_work_of_arrangement、is_arrangement = yes，进人工核对。
   - 自动检查：自动接受的改编行里，改编者不在所配作品关系里的数量必须是 0。
2. **按目录号归属降级**：候选作品名里带有"既不属于 composer_main、也不属于 arranger"的人的目录号，就排到后面；只要还有不带这种目录号的候选，就只在后者里选。
   - 归属表在 stage2_title_parser.py 的 CATALOG_OWNERS：S.、R. 属于 Liszt，BV 属于 Busoni，D. 属于 Schubert，BWV 属于 Bach，Hob. 属于 Haydn，HWV 属于 Handel，K. 属于 Mozart 或 Scarlatti，L. 属于 Debussy 或 Scarlatti，M. 属于 Ravel，Sz. 属于 Bartók。Op. 和 WoO 不归任何人。
   - 这一步在精确匹配去重、体裁调性匹配、模糊匹配算"第二名"之前；被降级的候选不算第二名。
   - "Franz Schubert / Franz Liszt" 的改编行里 Liszt 是改编者，S. 558 不算外人的目录号。
3. **合集名到作品目录的对照表**（最多 10 条，每条列在摘要里），现在 7 条，只在标题没有作品号时使用：
   - "WTC I" 或 "Well-Tempered Clavier Book I" 加调性 → BWV 846 到 869 里调性相同的那首；
   - "WTC II" → BWV 870 到 893；
   - "Transcendental Etude No. N" → S. 139 的第 N 首。
   - 2026-11-14 用户加的 4 条：
     - Liszt "Hungarian Rhapsody No. N" → S. 244 的第 N 首。编号必须正好是 N，"N bis" 之类的另一版本不算（脚本排除名字里有 "no. N bis" 且带 S. 244 的作品）。
     - Chopin "Ballade No. N" → Op. 23、38、47、52。
     - Chopin "Scherzo No. N" → Op. 20、31、39、54。
     - Debussy 标题同时写明 Book I 或 II 和 "No. N" 的 Prelude → L. 117 或 L. 123 的第 N 首。只有曲名没有编号的不用这条。
   - 后 5 条的做法是把作品号加到标题上，再照常走精确匹配（调性要一致；多个候选按第 7 条的顺序选，仍然并列就进人工核对；改编行照常检查改编者）。
   - match_method = collection_map，规则名写在 collection_rule 列。从第三次运行起，这一列只在规则实际用上时才写（标题已有 BWV 的 WTC 标题不再写）。
   - 规则写在脚本的 collection_candidates，自检在 collection_rule_tests（15 条，不过脚本会停）。
   - 其他同类情况只能先列给用户，不能自己加。Paganini Etude、Debussy 的 Images、Iberia、没有作品号的 Sonata No. N、Etudes-Tableaux 这 5 类：**用户决定不启用，走人工核对**（2026-11-14）。
4. **来源标题自相矛盾**（作品号和调性对不上，例如 "Sonata in C Minor, D. 960"）：review_reason = source_label_conflict，不自动配。候选文件的 candidate_basis 列标明 by_catalog（按作品号找到的）或 by_key（按调性找到的），由用户判断。
5. 模糊阈值保持不变（见上面第 6 条）。
6. 核对队列 out/stage2_work/work_review_queue_maestro.csv 按行数从多到少排，有 suggested_decision 和 suggestion_reason 两列。只是建议，从不自动应用。
7. **退回原作时不能是别人的改编版**（用户 2026-11-14）：改编行退回原作时，排除挂着任何 arranger 或 instrument arranger 关系的作品（这一行的改编者按定义不在上面，所以挂着的是别人）。排除后还有候选就照常配；没有就不配，review_reason = only_other_arrangement_found。
   - 只看作品本身的关系，不看上级作品；只看关系，不看备注（用户说不要自己扩大规则）。
   - 自动检查：标成 original_work_of_arrangement 的作品上挂着别人改编关系的数量必须是 0。

### 阶段 2 的第二次修订规则（用户 2026-11-14 看过第三次运行的摘要后定的，第 8 到 12 条**用户已确认（2026-11-14）**）

8. **解析函数读 "Nos."**（修第三轮查出的错误）：只有一个编号的（"Nos. 8"）按 "No. 8" 读；列了几首的（"Nos. 4 & 5"、"Nos. 1-5"、"Nos. 2, 4 and 5"）记在 parsed_listed 列，按"部分乐章"同样处理（配整套，granularity = partial_movements）。parse_title 的 read_plural=False 可以重现修之前的读法，只用来解释旧结果。
9. **编号检查**（全部配到作品的组合）：标题里读到编号（No.、Nos.、Nr.、#、罗马数字序号）时，所配作品名里也必须有相同的编号；作品名里有几个编号的，等于其中一个就算一致。
   - 不一致：review_reason = number_mismatch，不自动接受。自动接受里不一致的数量必须是 0。
   - 作品名里完全没有编号的不算矛盾，单独计数并列出。
   - 列 title_numbers、work_numbers、number_check（no_title_number、agree、work_has_no_number、mismatch）。
   - 摘要另外列出：标题里 No、Nos、Nr、# 后跟数字，但解析函数没读出编号的组合。
10. **去重只能在同一首曲子的多个条目之间**（精确匹配和合集对照表的去重）：要去重的候选里有两个编号完全不重合，或调性矛盾（等音写法除外），就不是同一首。选中的是有下级作品的上级作品（整套合集）可以保留；选中的是其中某一首就不自动接受，review_reason = dedup_among_different_pieces。
11. **别人的改编版排到后面**（非改编行，去重和模糊匹配）：挂着"不是 composer_main 的人"的 arranger 或 instrument arranger 关系的作品排到后面，只要还有不挂这种关系的候选就只在后者里选（不算模糊匹配的第二名）。最后仍然配到这种作品的，不自动接受，review_reason = matched_work_has_other_arranger。列 work_other_arrangers。自动检查：自动接受的非改编行里这种作品必须是 0。
12. **标题写着改编的单个作曲家行**：canonical_composer 里没有 " / "、标题里有 arr.、arranged、transcription、transcribed（不分大小写）的，照常配作品，但 is_arrangement = yes，不自动接受，review_reason = title_suggests_arrangement。标题里有 edition、version 的只统计并列出，不改结果。"arrangement" 不在用户的词表里，Claude 把它放在只统计的那张表里，等用户决定。
13. **摘要开头**写两个阶段 2 脚本各自的修改时间、SHA-256 前 8 位和单元测试条数（用户 2026-11-14 要求，以后每次运行都写）。

第二轮 Claude 另外加的做法，**用户已确认（2026-11-14）**：
- 模糊匹配里，和第一名的目录号、编号相同的候选（共有至少一个目录号、没有冲突、编号相同），当作同一个作品的重复条目或其他版本，不算第二名，再按第 7 条的顺序在它们之间选。原因：单独署名 Schubert 的 "Gretchen am Spinnrade" 避开 S. 558 之后，MB 里还有 5 个 D. 118 条目互相并列。开关是脚本开头的 SAME_CATALOG_IS_SAME_WORK；靠它配上的组合 match_basis = fuzzy_same_catalog_dedup，摘要第 1.2 节全部列出（7 个，其中 5 个自动接受）。
- 模糊匹配里分数并列第一的候选，取"没有上级在并列里的那个"（整首优先于乐章），再按备注、parts 结构、录音数排，不再靠数据库 id 的先后。
- 改编者在阶段 1 没有 mb_gid 时（目前只有 Myra Hess），arranger_in_work_relations = unknown，按"不在"处理，不自动接受。
- 标题调性和作品号对应的调性是等音关系（降 D 对升 C）时，仍然标 source_label_conflict，只在 suggested_decision 里建议 accept。
- suggested_decision 的规则：
  - 备注写着别的乐器的，建议 reject；
  - 改编行按作品号找到原作、改编者确实不在关系里、备注为空的，建议 accept；
  - 改编者是 unknown、但同作品号候选里只有一个的备注写着这位改编者的，建议 accept 那个 gid；
  - 等音的 source_label_conflict 建议 accept；
  - 其余留空。

### 阶段 2 的第三次修订规则（用户 2026-11-15 看过验收结果后定的，第 14 到 18 条**用户已确认（2026-11-15）**）

14. **体裁检查**（只看 match_method 是 exact_catalog 或 exact_catalog_dedup 的组合）：标题里读到体裁词时（解析函数的 GENRES 词表，也就是 key_genre 用的那张），所配作品的名字或它上级作品的名字里至少要有一个相同的体裁；不一致的不自动接受，review_reason = source_label_conflict。列 genre_check（agree、mismatch、no_title_genre；范围外留空）。函数是 stage2_title_parser.py 的 genre_check。
   - 用户的条件：命中超过 25 个，多半是体裁词表有漏洞，这时规则保持关闭，只列清单。
   - **2026-11-16 起已启用**（见下面第 19、20 条）。以下是 2026-11-15 的情况：开关当时关着。写入 override 之前的试运行命中 26 个。按名字看（Claude 的判断）：约 13 个是 MAESTRO 作品号写错、配到了别的作品（Schubert 12 个奏鸣曲配到艺术歌曲、宗教作品或舞曲；Mozart "Nine variations on a minuet by Duport, K537" 配到第 26 号钢琴协奏曲）；11 个是词表漏洞（挪威语 Vals、德语 Konzert、德语复数 Etüden、复合词 Konzertetüden 和 Fantasiestücke），作品其实配对了；2 个是配到整套。
   - 写入 override 后检查范围内剩 21 个，低于 25，所以必须用开关关住，不能只靠 25 这条线自动判断。要不要补词表、再打开规则，等用户决定；不要自己补词表。
15. **用罗马数字或序数列出几个乐章**（例如 "I. and II."、"2nd & 3rd"）：和 "Nos. 4 & 5" 同样处理，配整首，granularity = partial_movements，列出的乐章记在 parsed_listed。罗马数字每个都要带句点，所以 "Book II, III"（第二册第 3 首）、"Books I and II" 不算。
16. **只统计，不改结果**：标题有 from、所配作品下面挂着乐章或单曲的组合，列在摘要 1.3 节。判断看所配作品"有没有下级"，不看"有没有上级"，否则挂在 "English Suites, BWV 806-811" 下的单部组曲会漏掉。from 指素材来源的（"Concert Suite from the Nutcracker"）也会被列出。
17. 第 12 条的词表加上 arrangement（edition、version 仍只统计）。
18. PREVIOUS_MAP 指向的文件不存在时，脚本报错停下。

另外一条（用户 2026-11-15 在写 override 时定的）：use_work_gid 指到的作品如果挂着"不是 composer_main 的人"的 arranger 或 instrument arranger 关系，is_arrangement 记 yes，work_other_arrangers 照常填。

### 阶段 2 的第四次修订规则（用户 2026-11-16 定的，第 19 到 20 条**用户已确认（2026-11-16）**）

19. **体裁检查按"包含"比较**：体裁词不要求是独立的词（Konzertetüden 里有 etude，Fantasiestücke 里有 fantasie，Etüden 里有 etude），词表补上 vals（waltz）、konzert（concerto）。实现在 stage2_title_parser.py 的 GENRES_CONTAINED 和 contained_genres，只用于体裁检查；key_genre 找候选用的整词词表 GENRES 没有改（有单元测试确认）。
20. **体裁检查启用，不设命中数量的上限**（GENRE_CHECK_ENABLED = True）。

同一轮用户定的做法：
- override 匹配去首尾空格、可选列 is_arrangement，见上面"阶段 2 的已定规则"第 8 条。
- 用户的核对决定里 leave_unmatched 写成 decision = reject；note 写成 "[confidence] 原来的 note"。

Claude 2026-11-16 修的一处检查口径（没有改结果）："自动接受的改编行里，改编者不在所配作品关系里"原来把人工决定的行也算了进去，改成只看自动接受的行。

**MAESTRO 作品层到此收尾（用户 2026-11-16）：不再加规则。**

留到以后的两件事（用户 2026-11-16 记下，现在不做）：
- MAESTRO 有 4 行作曲家标错了，作曲家层现在是错的，要等有"按标题改作曲家"的办法再改：
  - Debussy 名下的 "Barcarolle, Op. 60" 是 Chopin 的；
  - Chopin 名下的 "Variations and Fugue in E-flat Major, Op. 35, "Eroica"" 是 Beethoven 的；
  - Chopin 名下的 "Preludes, Book II, L 123, VI. Général Lavine - eccentric" 是 Debussy 的；
  - Scarlatti 名下的 "Sonata in D Major, K. 576" 是 Mozart 的。
- 有些标题下面的几行其实是不同的曲子（例如 Schubert / Liszt 的 "Song Transcriptions: ..." 4 行是 4 首歌）。现在的 override 按标题整组指定，处理不了，需要按行指定的办法。

### 阶段 2 的 MAESTRO 第七次运行（现行）[已核对：out/stage2_work/stage2_maestro_summary.md 和 work_overrides_log.csv，2026-11-16]

只做了一件事：用户授权在 work_overrides.csv 追加 Brahms "Intermezzos Op. 119" 的 accept（mb_work_gid e7aa2f0b，"Klavierstücke, op. 119"），清掉第六次运行留下的唯一一个核对项。没有改规则。

- 第六轮的三个阶段 2 脚本、CLAUDE.md、work_overrides.csv 和 out/stage2_work/ 的 11 个文件备份在 archive/stage2_r6/（16 个文件，逐个 cmp 一致）。
- 脚本：stage2_title_parser.py **ceae626c**（没改）、stage2_work_alignment.py **dba15b06**（只改了 PREVIOUS_MAP 这一行）。单元测试 108、15、5，全部通过。**以后开工时核对 ceae626c 和 dba15b06，以及测试条数 108、15、5。**
- 结果：自动接受 667 个组合（1,033 行）；override 决定 189 个（243 行）；needs_review 0。work_overrides_log.csv 189 条全部 applied，n_combos 都是 1。
- match_method：exact_catalog 363，exact_catalog_dedup 228，override_use_work_gid 165，collection_map 34，fuzzy 33，override_reject 23，key_genre 9，override_accept 1。
- 和第六次运行逐个比较：856 个组合里只有 Brahms 一个变了（match_method、confidence、needs_review、review_reason、genre_check、override 两列），所配作品没变。体裁检查范围内命中 0 个；自动结果会命中、已由 override 决定的 16 个。七项必须为 0 的检查都是 0。
- 摘要的已知文字问题（用户没有授权改，没有改）：
  - 标题和对比表的文字写死成"第六次运行""和第五轮比""第五轮（archive/stage2_r5）"，实际比较的是 PREVIOUS_MAP（现在是 r6）。读第七次运行的摘要时，"第五轮"一律指第六轮。
  - 对比表"自动接受的组合"和"行数"两行口径不一：上一轮那一列按"有作品且不在核对里"算，包含 override（所以显示 832 = 667 + 165），这一轮那一列只算自动接受。第六次运行摘要里的 694 = 683 + 11 也是这个原因。

（阶段 2 的 MAESTRO 第一到第六次运行，都已被第七次运行取代：2026-11-24 原样移到 docs/history.md 的'阶段 2 的 MAESTRO 第一到第六次运行'，原第 932-999 行。）

### 阶段 3 作曲家总表（2026-11-16 完成，给会议稿用）[已核对：out/stage3_composer/composer_master_report.md]

**说明（2026-11-24 加）：** 这一节是旧总表（out/stage3_composer/，7,930 位）的做法和数字。规则 r3 总表沿用（stage3_composer_master_r3.py 照抄旧脚本的判断）；数字以第 0 节和第 4 节 out/stage3_composer_r3/ 为准（8,288 位，上溯到国家 87 位）。第 7 条说的 Höller、Legrant 两组已在 2026-11-20 的风险清单审查里解决（reject 了 Höller, Georg 和 Legrant, Johannes）。

计划在 out/stage3_composer/stage3_composer_plan.md，用户 2026-11-16 确认。只做作曲家部分，不碰 IMSLP 和 GiantMIDI 的作品层。

用户对计划第 10 节 8 个问题的决定：
1. 三个输出文件：composer_master.csv（一个 mb_gid 一行）、composer_master_report.md、composer_not_in_master.csv。三张 composer_map 本身就是每个来源的表，不重复生成。不加跨来源的总行数列（三个来源一行的含义不同）。
2. 国籍：用 MB 认定的、作曲家主要归属的国家或政治文化实体，不按今天的国界改写。两列：
   - nationality_approx：mb_area 类型是 Country 的原样照抄（Soviet Union 也不改）；Subdivision 只有 9 个原样照抄（2026-11-17 用户修订，见下面"r1 修订"）；其他 Subdivision、City、Municipality 沿 part of（link_type 按名字查，area→area，entity0 整体、entity1 部分）上溯到最近的 Country；没有类型的（Europe）和 mb_area 为空的留空。不用出生地补。
   - nationality_note：用 "; " 连接的标记：historical_state（area 是已不存在的国家）、subdivision（保留的 9 个之一）、subdivision_to_country（其他 Subdivision 上溯得到，2026-11-17 起）、city_to_country、no_country（Europe 这类上溯不到国家的）、birth_country_differs（出生地今天所属国家和 area 所属国家没有交集）。
   - 国籍原则（用户 2026-11-18 重申）：国籍以作曲家主要创作时期所属的国家或政治文化实体为准，不按后来的国界改写（包括后来被吞并、占领的情况）；可以加注今天的位置。nationality_approx 是这条原则的近似，基本照 MB 的 area 记：area 是国家或保留的 9 个 Subdivision 的原样照抄，是城市或其他行政区的上溯到今天所属的国家（78 位），area 是 Europe 的留空（5 位）。MB 有时按今天的国界记，例如 Wilhelm Posse 记 Poland、August Heinrich von Weyrauch 记 Latvia、Sergei Bortkiewicz 记 Ukraine（见 out/bias_chapter/nationality_comparison.md 附录 A）；上溯这一步同样按今天的国家归，例如 Paolo Aretino（1508-1584）的 area 是 Venezia，nationality_approx 记 Italy。
3. mb_area、mb_area_type、mb_area_ended 原样给；mb_area_country（上溯到今天的国家）和 mb_birth_country 也给，只作参考和标注，稿子不用它们当国籍。已不存在的国家不改。
4. 加 mb_ended（MB 的 artist 已故标记）。卒年为空而 ended = yes 的，稿子写"已故，年份不详"，不推断年份。
5. MAESTRO 标错作曲家的 5 行（第 10 节"留到以后的两件事"里的 4 行，加上 Schubert 名下的 "Valse-Caprice No. 6 from Soirees de Vienne"，是 Liszt 根据 Schubert 写的）：选方案 (b)，不改，在报告第 8.2 节列为已知错误。作曲家集合、国籍、生卒年不受影响，有关作曲家的 MAESTRO 行数最多差 2 行。
6. 只当改编者的人不进总表（Pletnev 6 行、Petri 2 行、Cziffra 1 行、Gryaznov 1 行，加没有 gid 的 Myra Hess 1 行），列在报告里。改编行数作为 n_rows_maestro_arranger 挂在总表已有的作曲家上（37 行；37 加只当改编者的 10 行等于有 gid 的 47 行）。
7. 一个 mb_gid 对应几个 key 的 9 组合并成一行（src_keys_ 列用 "; " 连接），列在报告里，这次不改。其中 Höller Georg / Karl 和 Legrant Guillaume / Johannes 可能是两个人配到同一个 MB 条目（Claude 的推测，没有查证），留给作曲家层复核。
8. Brahms "Intermezzos Op. 119" 的 accept 放在总表之后单独做（见下面"阶段 2 的 MAESTRO 第七次运行"）。

其他做法：
- 只用 usable_for_corpus = yes 的匹配；year_conflict 的照常进，带 any_year_conflict = yes（29 位）。alias_unverified 不进（IMSLP 24 个 key、100 行；GiantMIDI 107 个、523 行）。
- 标准列都只来自 MB；来源自己的值放在带来源后缀的列：src_nationality_giantmidi、src_birth_giantmidi、src_death_giantmidi（从 raw/ 取，"unknown" 原样保留）、src_year_first_min_imslp、src_year_first_max_imslp。
- 遵守硬性规则第 4 条：各来源先按 mb_gid 汇总，再用 merge(validate="one_to_one") 接到 MB 部分；没有 pd.concat。
- 覆盖率报两个分母：usable 的行；来源全部行（排除项不计入）。**稿子用第二个。**

- 稿子的局限说明（中英文）在报告第 9 节；MB 对 area 的说明出处是 musicbrainz.org/doc/Artist（用户已查过）。

r1 修订（用户 2026-11-17 定的，现行）[已核对：out/stage3_composer/composer_master_report.md 第 0、4、5.1 节]：
- Subdivision 只原样保留 9 个（脚本常量 SUBDIVISIONS_KEPT）：Flanders、England、Scotland、Wales、Northern Ireland、Québec、Wallonie、País Vasco、Galicia。按 area 名字加类型 Subdivision 匹配，脚本断言这 9 个名字在总表里各自只对应一个 area。
- 其他 Subdivision 和城市一样上溯到最近的 Country，标记 subdivision_to_country。现在是 12 个 area：Missouri、New York、New Jersey、Michigan、Louisiana、Georgia、Pennsylvania、Baden-Württemberg、Lancashire、Orkney Islands、Napoli、Verona。
- 脚本用 PREVIOUS_MASTER（archive/stage3_r1/composer_master.csv）做和修订前的比较，其他列变了就停；以后再改总表，先做新备份并同步改这个常量和 COLUMNS_ALLOWED_TO_CHANGE。
- 修订前的脚本（80e4a95b）和三个输出备份在 archive/stage3_r1/。现行脚本 SHA-256 前 8 位 6ba1bb63。
- 原文见 docs/history.md 的'阶段 3 作曲家总表（2026-11-16 完成，给会议稿用）[已核对：out/stage3_composer/composer_master_report.md]'。

### 阶段 3：生成语料库层
按上面的标准列和 origin 规则生成。作曲家属性只用 usable_for_corpus = yes 的匹配，并带上 confidence。完成后做合理性检查：composition_year 大于 death_year 的行数、composition_year 小于 birth_year + 5 的行数、各来源 composition_year 为空的比例。

### 验收
每个来源随机抽 100 行，由用户人工判断对错，计算准确率。这个数字可以直接写进方法章节。命中率要按行数加权并按作曲家 n_rows 分层报告，只看"作曲家命中百分比"会误导（长尾作曲家在 MB 里大多没有）。

---

## 11. 开工时的第一步

现状见 8.1。**用途 A 的数据已冻结（第 0 节）：不要重跑冻结脚本，也不要重跑阶段 1、阶段 3 的旧脚本（stage1_composer_alignment.py、stage3_composer_master.py）；要重跑先问用户。**

会后（用途 B）的两条线，动手前都先给用户计划，不要直接运行：
- **作曲家层复核：** 复核队列 out/stage1_composer/composer_review_queue.csv 还没填；怎么接到 r3 的结果，到时候再定。
- **阶段 2（作品层）：** MAESTRO 2026-11-16 收尾，不再加规则（第 10 节"阶段 2 的 MAESTRO 第七次运行（现行）"）。IMSLP 作品层有计划，没有执行（out/stage2_work/stage2_imslp_plan.md）；GiantMIDI 作品层还没有计划。
- 2026-11-24 以前的原文见 docs/history.md 的'第 11 节 开头到阶段 3 一条'。
- **阶段 1 修订 r3**：**数据已重新冻结（2026-11-21，见第 0 节），下一步是写稿。** 2026-11-21 复核修正表再加 10 行 reject（Wikidata 出生年核对加 IMSLP 查证），总表 8,295 → 8,288 位。用户 2026-11-19 决定 r3 对照表加复核修正表（validation/stage1_r3_review.csv）验收通过，第 3、4 处改动保留；用户 2026-11-19 的两个决定：年份用方案 A；缺年份的不放宽。旧总表 out/stage3_composer/ 和旧版 nationality_comparison.md 不动。
  - 原文见 docs/history.md 的'第 11 节 阶段 1 修订 r3 一条和开工步骤'。

新会话开工时：
1. 列出项目目录，对照第 4 节确认文件。
2. 读第 8 节了解现行规则。
3. 问用户进行到上面哪一步。
