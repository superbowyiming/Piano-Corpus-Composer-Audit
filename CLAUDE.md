# CLAUDE.md：语料库元数据对齐到 MusicBrainz（交接文件）

**目录改名说明（2026-11-14）**：archive/ 在 2026-11-14 之前叫 V1/。archive/ 里旧备份中的 CLAUDE.md 仍然写着 V1/，读的时候换成 archive/。同一天 out/ 也按阶段分了子文件夹，旧备份里写在 out/ 下的文件现在在 out/stage1_composer/、out/stage2_work/ 或 archive/legacy/ 里（见第 4 节）。

这份文件是从一段很长的聊天里整理出来的交接材料。新会话里的你没有那段聊天的记忆，请先完整读完这份文件，再列出项目目录核对现状，然后再动手。文中用三种标记区分可信度：
- [已核对]：直接在用户的原始文件上统计出来的，或由用户的运行结果得到。
- [报告]：来自用户提供的 composer_report.md，我没有在数据库里复核。
- [未核对]：推测或别处听来的，使用前必须自己验证。

---

## 0. 冻结：论文用的最终数据（2026-11-21 重新冻结）

**以后论文里的数字以下面这些文件为准；改其中任何一个（包括重跑写它们的脚本）都要先问用户。** 下一步是写稿。

来历：用户 2026-11-20 在复核修正表加 70 行 reject 后第一次冻结（archive/frozen_2026-11-20/，保留不动）。2026-11-21 用户决定再加 10 行 reject：先用存盘的 Wikidata 结果做出生年核对（out/bias_chapter/wikidata_birthcheck.md 第 3.1 节），再由聊天里的 Claude 上 IMSLP 逐个查证，确认 7 位 MB 作曲家配错（IMSLP 3 个 key、复现表 7 个 key）；重跑阶段 3、国籍对比、年代对比后重新冻结。

副本在 archive/frozen_2026-11-21/（14 个文件平放，和项目里的原文件逐个 cmp 一致）。项目里的原文件仍是工作副本，SHA-256 应该和下表相同；对不上就说明有人改过，停下报告。

| 文件 | 内容 | SHA-256 前 8 位（2026-11-20 冻结时） |
|---|---|---|
| validation/stage1_r3_review.csv | 复核修正表，121 行（reject 119、accept 2） | 076255a0（76042586） |
| out/stage1_composer/composer_map_imslp_r3.csv | IMSLP 的 r3 对照表（本身没改，读时经 stage1_r3_review.load_reviewed_map 套用复核修正表） | 9156533d（不变） |
| out/stage1_composer/composer_map_giantmidi_r3.csv | 复现表的 r3 对照表（同上） | f7c38c42（不变） |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 人工核对表的 r3 对照表（同上） | 2506ccd9（不变） |
| out/stage3_composer_r3/composer_master.csv | 作曲家总表，8,288 位 | acaf0568（0940acdb） |
| out/stage3_composer_r3/composer_master_report.md | 总表报告 | 9595cdd6（26a01ec6） |
| out/stage3_composer_r3/composer_not_in_master.csv | 没进总表的 key | 428ffa5f（e360dd50） |
| out/bias_chapter/nationality_comparison_r3.md | 国籍对比 | ae9da0e7（c36297d3） |
| out/bias_chapter/era_comparison.md | 年代对比 | 81199dc0（90ad12e9） |
| validation/manual_checked_vs_mb_review_r3.csv | 新分类表，130 行 | 72a9d82d（不变） |
| stage1_r3_review.py | 套用复核修正表的共用函数 | 36a2b040（811412f6） |
| stage3_composer_master_r3.py | 写总表 | 54a06c2d（69b025e0） |
| bias_nationality_comparison_r3.py | 写国籍对比 | 2cb75fbd（9e02b4d9） |
| bias_era_comparison.py | 写年代对比 | 2e20a47d（db95b5b6） |

套用复核修正表后 usable：IMSLP 3,066 个 key、26,877 行；MAESTRO 44 个、1,276 行；复现表 8,112 个、127,208 行；人工核对表 1,625 位（2026-11-20 冻结时：3,069、26,888；44、1,276；8,119、127,253；1,625）。

主要数字（2026-11-21）：
- 总表 8,288 位（8,295 去掉 7 位：Thomas Carter、Antoine Gilis、Émile Wesly、Francisco Delgado、Robert Emmerich、Oliver King、William Marshall；这 7 位没有别的 usable key，没有保留的）。上溯到国家 87（city_to_country 76、subdivision_to_country 11）、Europe 留空 5、historical_state 44，都不变。
- 有国籍的作曲家：IMSLP 2,830（2,833）、MAESTRO 44、复现表 7,454（7,459）、人工核对表 1,557（不变；一致 1,329、不一致 130，分类表不变）。
- 有 MB 出生年的作曲家：IMSLP 2,900（2,903）、MAESTRO 44、复现表 7,330（7,337）、人工核对表 1,589。

这一轮改的脚本常量和备份：见第 4 节；改之前的 11 个文件在 archive/review_r6_pre/。

### Wikidata 试探（2026-11-20）

- **用途 A。** 只读、只数、只抽查，没有改冻结数据。
- **联网：** 用户同意后联网查过 Wikidata Query Service，一共 3 次查询：写脚本前看 P839 写法的 LIMIT 5 测试查询 1 次（结果没存盘、不进数字），主查询 1 次（有 IMSLP ID（P839）的人（P31 = Q5）的 P839、出生日期 P569、公民身份 P27 和它的英文名；2026-11-20 10:32:18 UTC，21,200 行，17,794 个条目），样本的英文名和描述 1 次（60 行）。User-Agent 只写通用的研究用途，没有个人信息。
- **试探文件和指纹：** bias_wikidata_probe.py ac8d2847、out/bias_chapter/wikidata_probe.md 6e1d9e7f、out/bias_chapter/wikidata_probe_sample.md b7984e31、out/bias_chapter/wikidata_probe/main.json e8f72d8c、out/bias_chapter/wikidata_probe/sample_labels.json 944655f2（同一目录还有两个 _meta.json，记查询原文和时间）。
- **不再联网：** bias_wikidata_probe.py 只要 out/bias_chapter/wikidata_probe/ 里的存盘结果在，就直接读，不再查询。不要删这些存盘结果。
- **key 的对应：** P839 的值网址解码、下划线换空格、去掉 "Category:" 后，和对照表 key 逐字比较，对不上的不按名字猜。对上的 key：IMSLP 3,972 个，复现表 10,666 个。
- **主要结果（2026-11-21 那 10 行 reject 之前的口径，报告里的数字就是这一口径）：** 补充组（MB 没有国籍、Wikidata 有公民身份）IMSLP 1,026 个 key（9.79%），复现表 2,834 个（10.35%）。MB 或 Wikidata 至少一边有国籍：IMSLP 36.80%（只算 MB 是 27.02%），复现表 37.58%（只算 MB 是 27.24%）。
- **按 2026-11-21 重新冻结后的 usable 和国籍重算（只读，报告没有重跑）：** 四类（MB 有 Wikidata 有、MB 有 Wikidata 没有、补充组、两边都没有）IMSLP 2,250、580、1,028、6,627（分母 10,485），按行 22,879、2,832、5,803、22,311（分母 53,825）；复现表 5,233、2,221、2,837、17,095（分母 27,386）。MB 或 Wikidata 至少一边有国籍：IMSLP 3,858（36.80%），复现表 10,291（37.58%）。用两个脚本里的同一套函数、计数逻辑照抄，不联网。重算脚本是项目根目录的 bias_wikidata_recount.py（SHA-256 前 8 位 f72fcc4b；2026-11-21 从 scratchpad 的 recount_wikidata_r6.py 移进来，只改了 sys.path 一行和文档字符串；只打印，不写文件；移进来后跑一次，数字和这里相同）。
- **用户的决定：** Wikidata 只作稳健性检验写进论文，不并进国籍对比；冻结数据不变。
- **2026-11-21 的出生年核对：** 新脚本 bias_wikidata_birthcheck.py（4d9613bd），新报告 out/bias_chapter/wikidata_birthcheck.md（1f3521da）。报告里的数字是 2026-11-21 那 10 行 reject 之前的口径：usable 的配对里能比较的，出生年相同的 IMSLP 97.21%、复现表 95.38%；差 10 年以上的 IMSLP 7 个、复现表 32 个（报告第 3.1 节，那 10 行 reject 就是从这里查出来的）。按重新冻结后的 usable 重算（只读，报告没有重跑；同一个脚本 bias_wikidata_recount.py）：能比较的 IMSLP 2,430（相同 2,365，97.33%；差 1 到 2 年 41；差 3 到 10 年 20；差 10 年以上 4），复现表 5,973（相同 5,704，95.50%；122；122；25）。按 method：IMSLP imslp_url 2,160（2,107、35、16、2）、sort_name 153（147、4、2、0）、r2_rule1 83（78、1、2、2）、r2_rule2 15（14、1、0、0）、name 6、alias 6、imslp_url_ambiguous 6、r3_review_accept 1（都全部相同）；复现表 imslp_url 5,308（5,075、108、106、19）、sort_name 449（425、10、11、3）、r2_rule1 130（122、1、5、2）、r2_rule2 25（24、1、0、0）、name 21（20、0、0、1）、imslp_url_ambiguous 18（全部相同）、alias 18（16、2、0、0）、sort_name_year_conflict 4（全部相同）。复核修正表 reject 的配对里能比较的 19 个，18 个差 10 年以上；1 个相同（Höller, Georg：Wikidata 也把这一页挂在 Karl Höller 名下，和 MB 错得一样）。imslp_url 配对和 Wikidata 都用 IMSLP 页作键，一致不算独立旁证。只读、不联网，用存盘的 main.json 比较 usable 配对和复核修正表 reject 的配对的 MB 出生年和 Wikidata 出生年；没有改冻结数据和复核修正表。备份：加这一节之前的 CLAUDE.md 在 archive/wikidata_probe_pre/。

### IMSLP 国籍分类试探（2026-11-21）

- **用途 A。** 只读、只数、只抽查；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并。
- **联网：** 用户同意后访问 IMSLP 的 MediaWiki API（https://imslp.org/api.php，和外部 imslp_crawler.py 的入口相同；那个脚本只读了调用方式，没有运行）。2026-11-21 09:25:54 到 09:34:58 UTC，请求 227 次（categorymembers 224、categoryinfo 3），失败 0；间隔 1.5 秒；User-Agent 只写通用的研究用途，没有个人信息。IMSLP 的 API 从不返回 continue，翻页全部照 imslp_crawler.py 的办法用最后一个 sortkey（92 次）。
- **文件和指纹：** bias_imslp_nationality_probe.py bc4f8c6d、out/bias_chapter/imslp_nationality_probe.md 6063aada、out/bias_chapter/imslp_nationality_probe_sample.md 259485c9、out/bias_chapter/imslp_nationality_probe/responses.json a3f498a6（全部原始响应）、meta.json 58a84449。usable 和 MB 国籍导入 bias_nationality_comparison_r3.frame_from，Wikidata 公民身份导入 bias_wikidata_recount.py 的结果。
- **不再联网：** 存盘结果完整（meta.json 的 complete 为 true）就直接读；有没跑完的存盘结果就停。不要删这些存盘结果。
- **取到的：** Category:People by nationality 下 130 个国籍分类（不含未分类），人（namespace 14 成员）46,816 人次、42,715 个不同的；Category:People unclassified by nationality 11,250 个。categoryinfo 核对：130 个国籍分类全部一致；未分类 categoryinfo 写 11,252，取到 11,250，差 2，原因没查清（可能是 categoryinfo 的计数不准，也可能是 sortkey 翻页在页边界漏了同 sortkey 的成员）。嵌套：Korean people 里有 North Korean people、South Korean people，没有往下展开。
- **主要结果：** 成员名去掉 "Category:"（其余照 normalize_p839）和 key 逐字比较。有至少一个国籍分类：IMSLP 8,300/10,485（79.16%），复现表 21,554/27,386（78.70%）；在未分类里 2,096、5,549；两边都不在 90、285；有多个国籍分类 1,044、2,464。MB、Wikidata、IMSLP 三边至少一边有国籍：IMSLP 8,372（79.85%；按行 49,951/53,825，92.80%），复现表 21,907（79.99%）；只算 MB 是 26.99%、27.22%，MB 或 Wikidata 是 36.80%、37.58%。MB、Wikidata 都没有、只有 IMSLP 国籍分类的：IMSLP 4,514、复现表 11,616（抽查样本各 30 个，种子 20261123）。分类名原样（例如 English people、British people、Neapolitan people 各算各的），没有对到国家，也没有判断对错。备份：加这一节之前的 CLAUDE.md 在 archive/imslp_nat_probe_pre/。

### IMSLP 试探第二步：时期分类、完整分布、准确度抽样（2026-11-22）

- **用途 A。** 只读、只数；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（决定的清单里是 out/bias_chapter/imslp_nationality_full.md；同一小节的准确度抽样证据 out/bias_chapter/nationality_accuracy_sample.md：用户 2026-11-23 决定可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准，须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认）。名字按用户 2026-11-22 的规则：四个"名单"（IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO）；三个"国籍来源"（MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类）加 IMSLP 时期分类；不同来源的标签不合并、不改名、不互相翻译；每份新报告开头有"数据来源说明"。
- **联网：** 用户同意后访问 IMSLP 的 MediaWiki API（导入 bias_imslp_nationality_probe.py 的 Fetcher，间隔 1.5 秒，同一个 User-Agent，只把中途停下时的存盘位置改到新目录）：2026-11-22 04:30:14 到 04:35:00 UTC，请求 116 次（分类成员 113、categoryinfo 1、作曲家页原文 2），失败 0。另一次 Wikidata 小查询（2026-11-22 04:35:01 UTC，样本 1 的英文名和描述，30 行）。IMSLP 国籍分类读国籍试探的存盘，没有再取。
- **文件和指纹：** bias_imslp_nationality_full.py d7a106e1、out/bias_chapter/imslp_nationality_full.md fb65ef95、out/bias_chapter/nationality_accuracy_sample.md 0c46cc6b、out/bias_chapter/imslp_period_probe/responses.json 73c5f137（时期分类和 60 个作曲家页的原始响应）、meta.json 0ae1001b、wikidata_sample_labels.json 17734641、wikidata_sample_labels_meta.json 508ec0d9。存盘在就不再联网；存盘的作曲家页和抽样对不上、或有没跑完的存盘，就停。
- **时期分类：** Category:People by time period 正好 8 个子分类，人数和 categoryinfo 全部一致：Ancient 50、Medieval 247、Renaissance 2,087、Baroque 3,195、Classical 3,606、Romantic 21,251、Early 20th century 13,587、Modern 9,171（不同的人 52,958）。
- **接上 IMSLP 分类：** GiantMIDI 作者作曲家表（分母 2,783）用 r3 对照表的 source_split_key 逐字对 IMSLP key 对上 2,676；剩下配上 MB 的 38 个经 MB 作曲家的 IMSLP 链接（link_type IMSLP，artist→url，只认正好一个分类页）对上 33；还剩 74 个没对上。MAESTRO 44 位全部经 MB 作曲家的 IMSLP 链接对上。
- **主要结果：** 有至少一个 IMSLP 国籍分类：IMSLP 钢琴曲表 8,300/10,485、GiantMIDI 候选表 21,554/27,386、GiantMIDI 作者作曲家表 2,489/2,783、MAESTRO 44/44。"只有 IMSLP 国籍分类"（MB 国籍和 Wikidata 公民身份都没有）的人里，有 1945 年以前时期分类的 IMSLP 钢琴曲表 3,636/4,514、GiantMIDI 候选表 9,694/11,616，只有 Modern 871、1,904。带 Brazilian people 的 IMSLP 钢琴曲表 882 人，时期分类 Romantic 331、Early 20th century 504、Modern 45、Classical 2。
- **准确度抽样证据：** IMSLP 钢琴曲表里三个国籍来源都有的 2,234 人抽 30（样本 1），只有 IMSLP 国籍分类的 4,514 人抽 30（样本 2），random.Random(20261124)。证据表只整理证据、不下判断，判断栏空白，等聊天里的 Claude 填。IMSLP 作曲家页原文里没有叫 Miscellaneous 的字段，用 Extra Information 字段代替（两者是不是同一项没有核对）。
- 备份：加这一节之前的 CLAUDE.md 在 archive/imslp_full_pre/。

### 准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布（2026-11-22）

- **用途 A。** 只读、不联网；没有改冻结数据；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（决定的清单里是 out/bias_chapter/imslp_nationality_2022.md；同一小节的判断表 validation/nationality_accuracy_judgments.csv：用户 2026-11-23 决定可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准，须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认）。
- **判断表 validation/nationality_accuracy_judgments.csv**（SHA-256 前 8 位 9629124e；UTF-8 无 BOM、LF；8 列：样本号、样本、key、MB国籍判断、Wikidata公民身份判断、IMSLP国籍分类判断、IMSLP证据强弱、说明；60 行）：out/bias_chapter/nationality_accuracy_sample.md 那 60 个样本的判断。**判断人是聊天里的 Claude，用户没有逐条确认。** 判断口径："符合"指向主要创作时期所在的国家或作曲家所属的民族文化区（用今天的国名指同一民族文化区也算）；"标准不同"是记了生平里真实的另一面（例如出生地），而主要在别处创作；"错"是人或国家不对；"判断不了"；"无"是这个来源没有标签。用户授权只新建这一个文件；Claude 开工时它已经在 validation/ 里（2026-11-22 18:06:41 写入），指纹正好是 9629124e，所以没有重写；回读检查样本号、样本、key 和证据表逐行一致。统计：样本 1（三个国籍来源都有）MB 国籍 符合 30；Wikidata 公民身份 符合 27、标准不同 2、判断不了 1；IMSLP 国籍分类 符合 30（证据强 30）。样本 2（只有 IMSLP 国籍分类）IMSLP 国籍分类 符合 27、判断不了 2、标准不同 1（证据强 21、弱 7、空 2）；MB、Wikidata 都是 无。
- **文件和指纹：** bias_imslp_nationality_2022.py b5d27e56、out/bias_chapter/imslp_nationality_2022.md deb35b66。GiantMIDI 作者候选表（2022）的作曲家 key 用项目里的 out/stage1_composer/composer_map_giantmidi_authors2022.csv（没有再读外部文件夹）。GiantMIDI 作者作曲家表和 MAESTRO 的对上办法同上一轮，脚本重算后和上一轮的计数相同（自检）。
- **主要结果：** GiantMIDI 作者候选表（2022）去掉 35 个非人名后 18,032 位，有至少一个 IMSLP 国籍分类的 14,836（82.28%）；按 (b) 前五 German people 2,715.58、French people 2,258.33、Italian people 1,987.00、American people 1,625.17、English people 1,240.67，Brazilian people 185.83（1.25%，(a) 190 人）。Brazilian people 按 (b) 占有分类者：IMSLP 钢琴曲表 10.51%、GiantMIDI 候选表（2026 年复现）5.01%、GiantMIDI 作者候选表（2022）1.25%、GiantMIDI 作者作曲家表 1.31%、MAESTRO 0。重叠（逐字对 key）：GiantMIDI 候选表（2026 年复现）带 Brazilian people 的 1,095 人里，188 人也在作者候选表（2022）里，907 人不在，不在的里 854 人带 1945 年以前的 IMSLP 时期分类；作者候选表（2022）带 Brazilian people 的 190 人里 33 人在 GiantMIDI 作者作曲家表里；IMSLP 钢琴曲表带 Brazilian people 的 882 人里 88 人在作者候选表（2022）里。
- 备份：加这一节之前的 CLAUDE.md 在 archive/imslp_2022_pre/。

### IMSLP 作曲家页的创建时间（2026-11-22）

- **用途 A。** 试探，只读、只数；没有改冻结数据和任何现有文件；用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并。目的：核实"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的"这个推测。
- **联网：** 用户同意后访问 IMSLP 的 MediaWiki API（导入 bias_imslp_nationality_probe.py 的 Fetcher，间隔 1.5 秒，同一个 User-Agent），2026-11-22 05:50:03 到 05:53:06 UTC，请求 80 次，失败 0，80 页都取到。每次一页，取 "Category:<key>" 最早一个版本的时间（prop=revisions、rvdir=newer、rvlimit=1、rvprop=timestamp），不取编辑者。
- **文件和指纹：** bias_imslp_page_dates.py 9f9fc13e、out/bias_chapter/imslp_page_dates.md 6d809fc4、out/bias_chapter/imslp_page_dates/responses.json 39064d04、meta.json 4c9f9c4c。存盘在就不再联网；存盘的页面和抽样对不上就停。
- **组：** GiantMIDI 候选表（2026 年复现）里带 Brazilian people 的，不在 GiantMIDI 作者候选表（2022）里的 907 人（新增组），在里面的 188 人（对照组），逐字对 key。random.Random(20261125) 各抽 40。阈值日 2021-11-02（GiantMIDI 作者作曲家表最早出现在作者仓库的日期，提交 f00c0723）。
- **主要结果：** 不联网部分：复现表 27,386 位里 10,893 位（39.78%）不在作者候选表（2022）里；复现表人数最多的 15 个 IMSLP 国籍分类里，不在 2022 表里的比例 Brazilian people 最高（907/1,095，82.83%），其次 British people 51.14%、American people 50.37%，German people 25.91%、Italian people 19.75%。创建时间：阈值日以前创建的新增组 36/40、对照组 40/40；新增组最早 2020-04-11、最晚 2023-02-24（2020 年 29 人、2021 年 7、2022 年 3、2023 年 1）；对照组 2009-03-28 到 2020-01-26。两组的范围不重叠，但按阈值日分，新增组大多在阈值日以前创建，所以光凭阈值日不能证实这个推测；作者抓取的实际日期没有查证。
- 补充（2026-11-22）：arXiv 2010.07061 第一版 2020-10-11 提交，摘要已写 2,786 位作曲家，所以作者的抓取不晚于 2020-10-11（聊天里的 Claude 查证）；新增组 40 人里仍有 21 人早于这一天（按 UTC 日期，另有 2 人是当天创建；用存盘的 responses.json 核对过），这个上限也分不开两组；两组之间的空档（2020-01-26 到 2020-04-11）是推测抓取时间的依据，没有直接证据。
- 备份：加这一节之前的 CLAUDE.md 在 archive/imslp_page_dates_pre/。

### 无国籍组的其他国籍来源试探（2026-11-22）

- **用途 A。** 试探：只抽样，不全量配对；没有改冻结数据和任何现有数据文件；用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明。只列候选，没有判断哪个候选是同一个人（留给聊天里的 Claude）。
- **无国籍组：** IMSLP 钢琴曲表（去掉非人名 10,485 个 key）里 MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类都没有的 2,113 个 key（3,874 行；口径和 bias_imslp_nationality_full.py 相同，导入它的函数、读存盘，脚本断言三个至少一个有的是 8,372）。行数 1 行 1,564、2 到 9 行 512、10 到 99 行 37、100 以上 0；IMSLP 时期分类 Renaissance 1、Classical 30、Romantic 1,227、Early 20th century 562、Modern 216、没有时期分类 78。random.Random(20261126) 按 key 排序后抽 50。
- **联网：** 用户同意，2026-11-22 07:00:42 到 07:07:24 UTC，一共 124 次（上限 500），任意两次之间至少 1.5 秒；User-Agent 照前几轮（IMSLP 用 IMSLP 那个，lobid-gnd、VIAF、Wikidata 用 Wikidata 那个），没有个人信息。每个来源先发 1 次试请求（第 1 个样本，回应就是它的结果）。IMSLP API 50 次（每人一次 prop=revisions|extlinks，做完）；lobid-gnd 50 次（q 用 key 原样、filter=type:Person，做完）；VIAF 3 次：SRU 检索 1 次成功（返回 JSON，键带会变的命名空间前缀，检索结果已带 nationalityOfEntity），完整记录 https://viaf.org/viaf/<编号>/viaf.json 两次 HTTP 404（"no Route matched"），按"连续两次出错"停掉，只查了 1 人；Wikidata 21 次（wbsearchentities 用"名 姓"写法，再 wbgetentities），第 21 次 HTTP 429（"too many requests"），停掉，只查了 15 人，P27 英文标签没取。
- **文件和指纹：** bias_authority_probe.py 626412dc、out/bias_chapter/authority_probe.md 7ce6e0c1；out/bias_chapter/authority_probe/ 里每个来源一个原始回应和一个 meta：imslp.json 8dd7bb76、imslp_meta.json 4cb96b80、lobid.json c880742b、lobid_meta.json b9923b6f、viaf.json fb03295e、viaf_meta.json 5e308a4a、wikidata.json 3d079d2d、wikidata_meta.json 2bda66d4。存盘的请求不再发；meta 写着做完或停掉的来源不再联网。
- **主要结果（50 人）：** IMSLP 页 50 页都取到，页上写了生卒的 17，Nationality 字段非空的 0；有外部规范档链接的 18（viaf.org 17、id.loc.gov 5、rism 5、isni.org 1，d-nb.info、wikidata.org、wikipedia.org 0）。lobid-gnd 至少 1 个候选 27 人，候选带 geographicAreaCode 26 人。VIAF 只查了 1 人（3 个候选，检索结果带 nationalityOfEntity）。Wikidata 查的 15 人里有 P31 = Q5 候选 5 人，候选带 P27 的 4 人，没有候选带 P839。候选只按名字查到，很多明显年代不对（例如生于 1966 年），没有判断。
- 备份：改这一轮之前的 CLAUDE.md（"会议论文"改"会议报告"、创建时间小节的补充、这一小节，三处一起）在 archive/authority_probe_pre/。

### 跟着 IMSLP 作曲家页自己挂的规范档链接取记录（2026-11-22）

- **用途 A。** 试探：只读、只列；没有改冻结数据和任何现有数据文件；用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明。只按 IMSLP 页上链接里的编号取，不按名字查；没有判断各来源的记录是不是同一个人（留给聊天里的 Claude）。
- **链接组：** 上一轮无国籍组 50 个样本里，IMSLP 页外部链接含 viaf.org、id.loc.gov、isni.org 或 rism 的 18 人（VIAF 17、id.loc.gov 5、RISM 5、ISNI 1；VIAF 编号 18 个，Strobl, Heinrich 两个），从上一轮存盘 authority_probe/imslp.json 读，没有重新取 IMSLP。
- **联网：** 用户同意，2026-11-22 10:13:29 到 10:15:02 UTC，一共 29 次（上限 60），全部 HTTP 200、JSON，没有停掉的来源。VIAF 18 次（GET https://viaf.org/viaf/<编号>，Accept: application/json；用户给的 OCLC 说明页 authority-cluster.en.html 在 oclc.org 和 www.oclc.org 下都是 404，改读 https://developer.api.oclc.org/docs/viaf/openapi-external-prod.yaml（VIAF API 1.22.1），3 种写法里第 1 种就成功）；id.loc.gov 5 次（https://id.loc.gov/authorities/names/<编号>.json）；RISM Online 5 次（https://rism.online/people/<编号>，Accept: application/ld+json）；Wikidata 查询服务 1 次 SPARQL（P214 等于 18 个 VIAF 编号之一，加 VIAF 聚类里 WKP 的 QID）。间隔 1.5 秒，Wikidata 前 5 秒；User-Agent 照前几轮 Wikidata 那个，没有个人信息。查说明文档的几次不算在 29 次里。
- **文件和指纹：** bias_authority_links.py c9133953、out/bias_chapter/authority_links.md 9f6c9dc5；out/bias_chapter/authority_links/ 里每个来源一个原始回应和一个 meta：viaf.json 9ad29ffc、viaf_meta.json 8f02c610、loc.json 086c2bf0、loc_meta.json ca848b75、rism.json 5d138252、rism_meta.json 1252607a、wikidata.json aa5b243e、wikidata_meta.json 09003785。存盘的请求不再发（失败的也不重发）；做完或停掉的来源不再联网。
- **主要结果（18 人）：** VIAF 17 人里取到现行聚类 14 人；另有 4 个编号是已废弃记录（abandoned_viaf_record）：Judex 的 267152742937827732081 跳转到 177174410877108501596（不在 IMSLP 页上，没有取），Strobl 的 288350401 跳转到 302871482（同页另一个编号，已取到），Killian、Liehmann 的是 scavenged 旧内容（照列，不算取到）。带 nationalityOfEntity 的 6 人（其中只有 XX 的 1 人：Beck, Louis）。id.loc.gov 5/5 取到，生卒和国家或地点字段都没有（只有 2 条有 fieldOfActivity 或 occupation）。Wikidata 只对上 2 个条目（Strobl Q109877321、Petrák Q112428403），都没有 P27。RISM 5/5 取到，地点字段（Place active）1 人（Liehmann：Praha, Česká republika）。18 人里至少一个来源带国籍或国家字段 6 人（不算只有 XX 的 5 人，算上 RISM 地点 7 人）。VIAF 另有 countries 字段（含义没有核对，不算国籍）。
- 备份：加这一小节之前的 CLAUDE.md 在 archive/authority_links_pre/。

**报告用表索引（2026-11-23，用途 A）：** out/bias_chapter/presentation_index.md（SHA-256 前 8 位 098288bc；2026-11-24 在"新语料库"一节加了第二步的链接，之前是 d3cb65e1、ad9d1477、af37d9cc），Claude 手写、只读、不联网，按六组列出会议报告可能用到的表和报告（相对路径链接、数字照原文抄并注明出处、指纹），附四个名单的覆盖率总表和"等用户确认或决定的事"；加这一行之前的 CLAUDE.md 在 archive/presentation_index_pre/。

### 三个新语料库：SMD、MAPS（MUS 子集）、PBSCR（2026-11-23）

- **用途 A。** 只读、不联网；没有改冻结数据和任何现有数据文件。新名单的固定名称：SMD；MAPS（MUS 子集）；PBSCR 元数据全集。
- **原始文件和指纹：** raw/SMD_files.csv 86aba93c（50 行：序号、文件名、扩展名）；raw/maps_mus_pieces.csv 7dd0d6a8（270 行：zip_name、piece_code、piano_code、extensions、original_filename、unparsed_filename；piece_code 160、piano_code 9）；raw/PBSCR_all_metadata.json cc32a24d（3,729 个作曲家 key、17,785 首作品，路径前缀 imslp_bootleg_dir-v1.1）。
- **来历：** SMD 和 MAPS 的 CSV 是用户手工从数据集文件夹整理的；PBSCR 的 JSON 是作者发布的原文件。raw/ 里没有 PBSCR 的作曲家分类标签文件（9 位、100 位作曲家子集），也没有 MAPS 的说明文件。
- **文件和指纹：** bias_new_corpora.py 8f151532、out/bias_chapter/new_corpora.md 5465ee2b；out/bias_chapter/new_corpora/ 下 smd_composers.csv 26db15fb、maps_prefixes.csv d14619e3、pbscr_composers.csv f0512145。IMSLP 国籍分类、时期分类读前几轮存盘的成员名单；SMD、MAPS 的 IMSLP 分类经 MB 作曲家的 IMSLP 链接（查本地 MB 库，只读）。
- **待核对：** SMD 11 位、MAPS 18 位的 MB 作曲家是 Claude 的建议（Rachmaninoff 和 Rachmaninov 建议算同一人）；MAPS 前缀对照全部是推测，bk、br（8 个 piece_code、21 行录音）待核对、没算进国籍和年代表；chpn-p11 和 chpn-p11-format0、chpn-e01 和 chpn_op10_e01 可能是同一首曲子，没有去重。
- **主要结果：** 分母 SMD 11 人、MAPS 18 人（不含待核对前缀）、PBSCR 3,726 人（去掉 3 个非人名）。SMD、MAPS 全部有 MB 国籍、MB 出生年和 IMSLP 国籍分类。PBSCR：key 在 IMSLP 钢琴曲表 2,975（79.78%），在 GiantMIDI 候选表（2026 年复现）3,563（95.55%），两边都没对上 138（3.70%）；MB 配上 1,708（45.84%），MB 国籍 1,623（43.56%），MB 出生年 1,656（44.44%），IMSLP 国籍分类 3,114（83.57%），IMSLP 时期分类 3,648（97.91%）。
- **用户 2026-11-23 的两个决定：** (1) nationality_accuracy_sample.md 和 validation/nationality_accuracy_judgments.csv 可以用进会议报告（见上面两处括号）。(2) 覆盖率总表里"三个国籍来源至少一个有"那一行不算和 MB 国籍合并：它只数至少有一个来源带标签的人，各来源的标签没有合并；只能作覆盖率报，不能用来做国籍分布。
- 备份：改这一轮之前的 CLAUDE.md 在 archive/new_corpora_pre/。

### 新语料库第二步：MAPS 前缀核实、PBSCR 100 位作曲家名单（2026-11-24）

- **用途 A。** 没有改冻结数据和任何现有数据文件；上一轮 new_corpora.md 不改。新名称：PBSCR 100 位作曲家名单（作者仓库 HMC-MIR/PBSCR 的 100_class_list.txt；论文写明先按 IMSLP 上可用的 bootleg score 数据总量排序，人工检查后取前 100，并去掉主要不是作曲家的人）；PBSCR 9 位作曲家名单（论文正文的 Bach、Beethoven、Chopin、Haydn、Liszt、Mozart、Schubert、Schumann、Scriabin，沿用 Tsai and Ji 2020，不是按数据量选的）。
- **MAPS_doc.pdf 的要点**（聊天里的 Claude 读过，本项目脚本没有读；第 3.4 节和脚注 3）：MUS 的曲子取自 B. Krueger 的 piano-midi.de 上手工制作的 MIDI 文件；建库时约有 238 首"古典和传统音乐"可用；每种录音条件从中随机抽 30 首。文档里没有曲目和作曲家的对照。
- **maps_mus_pieces.csv 的来历：** 用户整理，可能借助另一个项目里的 Claude Code 生成；和本项目之前删掉的盘点输出列相同，原因没有查。
- **MIDI 核对：** 在内存里读 MAPS 文件夹（D:/Uni of Auckland Dropbox/Li Yiming/Reportoire_Dictionary/MAPS，只读，不解压到硬盘）的 bk、br 开头的 21 个 MUS .mid：只有 Set Tempo 和 End of Track 两种 meta 事件，没有任何文字事件（曲名、作曲家、版权、轨道名）。piano-midi.de 第 1 次请求（midicoll.htm）返回 HTTP 418、空内容，停掉，没有换写法再试。bk、br 维持待核对，不算进作曲家统计（bk 没有确认是传统歌曲，没有按非人名处理）。.txt 音符表比较：chpn-p11 和 chpn-p11-format0（同在 AkPnCGdD，321 个音符，全部相同）、chpn-e01 和 chpn_op10_e01（1,337 个音符，音高多重集合相同，三组里两组全部音高序列相同）判为同一首；原表没有删行。
- **聊天里的 Claude 的核对**（凭曲目知识，没有逐个上网查证）：SMD 11 位 MB 对照全部判为对，Rachmaninoff 和 Rachmaninov 合并为同一人；MAPS 已填的 18 位全部判为对，schu、schuim、schumm、scn、ty、alb、deb、bor、gra、mos 的把握提高为"高"，burg、hay、muss 维持"中"。
- **下载：** GitHub 3 次请求（上限 5），全部 HTTP 200：commits/HEAD 得提交 16fbe00f530e3651eee4c8779ef271d5f55f20f0（2024-09-12T21:37:10Z），git/trees 递归找到仓库根目录的 100_class_list.txt，raw.githubusercontent.com 按这个提交下载。原样存到 raw/pbscr/100_class_list.txt（1,931 字节、100 行，SHA-256 600c61ff，全长 600c61ffbdf7fee0c86e16209f04cc950c2ab42885be57af516d622e5e923d2b；git blob 03b31838 和树里相同），下载时间 2026-11-23T11:16:41Z。piano-midi.de 1 次（上限 10）。User-Agent 只写通用的研究用途。存盘的回应在 out/bias_chapter/new_corpora_step2/net/（gh_responses.json dc7221b0、pmd_responses.json 24920daa），存盘的请求不再发。
- **文件和指纹：** bias_new_corpora_step2.py fe17dcb0、out/bias_chapter/new_corpora_step2.md 2d4ef46a、out/bias_chapter/new_corpora_step2/maps_midi_check.csv 4fc91d85、pbscr_layers.csv 775e80e4。
- **主要结果：** MAPS 去重后（不含 bk、br）18 人、150 首、249 行录音；全部 MAPS 去重后 158 首（去重前 160）。PBSCR 100 位全部原样对上元数据 key；9 位的名字到 key 是建议、待核对，其中 Haydn 不在 100 位里。三层（全集 3,726、100 位、9 位）的 MB 国籍 Germany 9.02%、33.00%、33.33%；没配 MB 54.16%、6.00%、0。IMSLP 国籍分类入选率全部 2.68%，Belgian、Canadian、Scottish、Australian、Brazilian、Soviet 等为 0。全集里至少带一个拉美分类的 57 人（占有分类者 1.83%，Brazilian people 14 人），100 位里 1 人（Cuban）。全集里作品多、不在 IMSLP 钢琴曲表里的前 10 位多是管风琴作品（Pachelbel、Buxtehude 在 100 位里）。
- 备份：改这一轮之前的 CLAUDE.md 在 archive/new_corpora_step2_pre/。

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

---

## 3. 硬性规则

1. raw/ 下的原始文件只读，永远不覆盖、不重命名、不删除。任何可能修改 raw/ 的命令，先问用户。
2. 所有输出写到 out/ 下按阶段分的子文件夹，文件名固定：阶段 1（作曲家层）写到 out/stage1_composer/，阶段 2（作品层）写到 out/stage2_work/；每个脚本的输出目录是脚本开头的常量 OUT_DIR。以后新阶段的输出放在哪个子文件夹，开工时先和用户确认。不要出现 _2、_3、final、clean 之类的后缀，需要改动就覆盖同名输出文件。备份放在 archive/ 下（2026-11-14 之前叫 V1/）。
3. 不要凭记忆写 MusicBrainz 的 link_type ID，也不要假设表结构。先查本地库，按名字取 id，并在脚本开头断言存在。
4. 三个来源各自单独处理，保留各自的原始列，不用 pd.concat 强行合并。
5. 分阶段写成独立脚本。每个阶段结束就停下来，汇报真实数字，等用户确认再进入下一阶段。
6. 数据库连接信息在 stage1_composer_alignment.py 的 DB_CONFIG 里（本机 PostgreSQL，数据库 musicbrainz_db，schema 为 musicbrainz）。数据库密码暂时保留在 DB_CONFIG 里，用户决定不改成环境变量，上传代码到网上之前再处理。新脚本需要连接时从 stage1_composer_alignment.py 导入 DB_CONFIG，不要把密码再抄进新文件。数据库连接用完要显式 close()（psycopg2 的 with connection 不会关闭连接）。
7. 年份写进 CSV 时必须是整数字符串，不能出现 "1810.0"（用户明确讨厌小数点）。
8. validation/ 下是用户亲手填的验收判断（2026-11-15 新建）。脚本只读，永远不得覆盖、移动或重写；Claude 只在用户每次明确授权时改动其中的内容。
9. 用户 2026-11-18 的原则：每个来源各自和 MB 对齐，用同一套规则函数，但分开跑、分开出对照表；来源之间只在各自配上 MB 之后，按 MB 的作曲家 ID 比较。不能用一个来源的表去帮另一个来源配对。

---

## 4. 项目目录与脚本现状

先列目录，确认下面哪些文件真实存在，不要假设。以下是 2026-11-14 整理文件夹之后的清单 [已核对：2026-11-14 整理后列目录；移动清单、脚本改动和验证结果在 archive/pre_reorg_2026-11-14/reorg_report.md]。2026-11-15 新增 validation/、stage2_acceptance_report.py、archive/stage2_r4/ 和 out/stage2_work/acceptance_report_maestro.md [已核对：2026-11-15 列目录]。2026-11-16 新增 archive/stage2_r5/ 和 out/stage2_work/override_import_maestro.csv [已核对：2026-11-16 列目录]。2026-11-16 晚些时候新增阶段 3（作曲家总表）：stage3_composer_master.py、out/stage3_composer/（4 个文件）、archive/stage3_pre/，以及 MAESTRO 作品层第七次运行前的备份 archive/stage2_r6/ [已核对：2026-11-16 列目录]。2026-11-17 新增 archive/stage3_r1/（总表 r1 修订前的备份）[已核对：2026-11-17 列目录]。2026-11-17 晚些时候新增用途 A 的文件夹 out/bias_chapter/、脚本 bias_unmatched_check.py，以及写"两个用途"之前的备份 archive/purpose_docs_pre/ [已核对：2026-11-17 列目录]。2026-11-18 新增脚本 bias_data_provenance.py、报告 out/bias_chapter/data_provenance.md，以及写来历之前的备份 archive/provenance_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-18 晚些时候新增脚本 bias_giantmidi_corpus.py、stage1_giantmidi_authors.py、stage3_composer_master_authors2022.py，输出 out/bias_chapter/giantmidi_corpus.md、out/stage1_composer/composer_map_giantmidi_authors2022.csv 和同名 _check.md、out/stage3_composer_authors2022/（3 个文件），以及改文档之前的备份 archive/authors2022_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-18 下午新增 raw/composers_manually_checked.csv（用户复制）、脚本 bias_nationality_comparison.py、报告 out/bias_chapter/nationality_comparison.md，以及改文档之前的备份 archive/manual_table_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-18 晚上新增 validation/manual_checked_vs_mb_review.csv（用户放进来的分类表）和加分类之前的备份 archive/nationality_review_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-18 晚些时候新增脚本 bias_unmatched_audit.py、报告 out/bias_chapter/unmatched_audit.md，以及改文档之前的备份 archive/unmatched_audit_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-18 深夜新增 validation/unmatched_audit_judgments.csv（用户放进来的判断表）、脚本 stage1_composer_alignment_r2.py、out/stage1_composer/ 里的 4 个 r2 文件，以及改文档之前的备份 archive/stage1_r2_docs_pre/ [已核对：2026-11-18 列目录]。2026-11-19 新增脚本 stage1_composer_alignment_r3.py、out/stage1_composer/ 里的 4 个 r3 文件，以及改文档之前的备份 archive/stage1_r3_docs_pre/ [已核对：2026-11-19 列目录]。2026-11-19 晚些时候（r3 验收后）新增 validation/stage1_r3_review.csv（复核修正表）、脚本 stage1_r3_review.py、stage3_composer_master_r3.py、bias_nationality_comparison_r3.py，输出 out/stage3_composer_r3/（3 个文件）和 out/bias_chapter/nationality_comparison_r3.md，以及改文档之前的备份 archive/stage3_r3_docs_pre/ [已核对：2026-11-19 列目录]。2026-11-19 深夜新增 validation/manual_checked_vs_mb_review_r3.csv（新分类表）、脚本 bias_era_comparison.py、报告 out/bias_chapter/era_comparison.md，以及备份 archive/nationality_r3_pre/（用新分类表之前的 nationality_comparison_r3.md 和改成标准 CSV 之前的复核修正表）和 archive/era_docs_pre/（改文档之前的 CLAUDE.md）[已核对：2026-11-19 列目录]。2026-11-20 新增脚本 bias_era_year_mismatch.py、报告 out/bias_chapter/era_year_mismatch.md 和备份 archive/era_mismatch_docs_pre/；同一天晚些时候新增脚本 bias_unverified_sample.py、报告 out/bias_chapter/unverified_matches_sample.md 和备份 archive/review_r4_pre/（12 个文件）[已核对：2026-11-20 列目录]。2026-11-20 晚上新增脚本 bias_risky_matches.py、报告 out/bias_chapter/risky_matches.md 和备份 archive/risky_docs_pre/；最后一轮新增备份 archive/review_r5_pre/（11 个文件）和冻结目录 archive/frozen_2026-11-20/（14 个文件）[已核对：2026-11-20 列目录]。给用户看的简要说明在项目根目录的 README.md。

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
- manual_checked_vs_mb_review.csv（2026-11-18 用户放进项目）：人工核对表和 MB 国籍不一致的 129 位的分类表。来历：聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。utf-8-sig，9 列：composer_name、manual_nationality、mb_nationality_approx、category、confidence、era_entity、modern_location、follows_principle、note。[已核对：2026-11-18，bias_nationality_comparison.py 的断言] category：错误 18（confidence 高 9、中 9）、移民或出生地 67、历史疆域 31、可能不是同一个人 4、存疑 9；era_entity、modern_location、follows_principle 只在历史疆域的 31 行有值，follows_principle：MB 11、人工核对表 6、两边都行 10、两边都不对 4。SHA-256 前 8 位 c0074352。2026-11-19 起只用在旧版 nationality_comparison.md 和新旧分类表的比较；论文用的国籍对比表用下面的新分类表。
- unmatched_audit_judgments.csv（2026-11-18 用户放进项目）：判断表。来历：聊天里的 Claude 对 out/bias_chapter/unmatched_audit.md 200 个样本的判断，只列了"是、很可能、可能、无法判断"的 34 个；抽样报告里不在这张表的 166 个，判断都是"MB 里没有这个人"。凭名字、生卒年和曲目知识判断，没有逐个查证。utf-8-sig，9 列：source、seq、key、stage1_reason、judgment、mb_candidate、mb_gid、cause、note。[已核对：2026-11-18，stage1_composer_alignment_r2.py 的断言] 是 12、很可能 5、可能 6、无法判断 11；序号、key、阶段 1 的原因和抽样报告的样本相同。
- stage1_r3_review.csv（2026-11-19 新建，内容是用户给的，Claude 一字不改写入）：复核修正表，r3 对照表验收时的人工决定。utf-8-sig，6 列：source、key、mb_gid、action、reason、evidence。5 行，都是 IMSLP：reject 3 个（Müller, Carl Friedrich、Stith, David Joseph、Teixeira, Antonio Borges），accept 2 个（Szopski, Felicjan、Droste-Hülshoff, Annette von）。2026-11-19 按用户要求改成标准 CSV：evidence 里有逗号的 4 个网址加了英文双引号，别的一个字没改；用标准 CSV 读法读出 5 行、每行 6 列，和原来拼回的结果逐格相同。SHA-256 前 8 位 4678022d（改之前是 0f822980，备份在 archive/nationality_r3_pre/）。**2026-11-20 用户决定加 36 行 reject**（审 out/bias_chapter/era_year_mismatch.md 的结果）：IMSLP 13 行、复现表 22 行（source 写 giantmidi）、人工核对表 1 行（source 写 manual_checked，key 是 Nils Larsen）；key、reason、evidence 加英文双引号，原来 5 行逐字节不变。复现表里 12 行（Wood, Will 到 Barros, Raul de）和 IMSLP 同名 key 是同一个 IMSLP 作曲家页，判断用了 IMSLP 那边的作品年份，用户同意作为人工复核的证据。当时 41 行（reject 39、accept 2），标准 CSV 每行 6 列；evidence 有些是文字说明（报告的节号），不是网址。SHA-256 前 8 位 b052d3e4（加之前的 4678022d 备份在 archive/review_r4_pre/）。**2026-11-20 最后一轮，用户决定加 70 行 reject**：来自聊天里的 Claude 对风险清单 out/bias_chapter/risky_matches.md 的审查（含抽样报告里查出的 3 个配错），IMSLP 19、复现表 51、人工核对表 0；reason 里注明了把握程度（已查证、据报告判断高把握、较高把握）。原样追加，原来 41 行逐字节不变（这 70 行按每行 LF、UTF-8、无 BOM 算的 SHA-256 前 8 位 d7777edd，和用户给的相同）。当时 111 行（reject 109、accept 2；imslp 37、giantmidi 73、manual_checked 1），SHA-256 前 8 位 76042586（加之前的 b052d3e4 备份在 archive/review_r5_pre/）。**2026-11-21 用户决定再加 10 行 reject**（Wikidata 出生年核对后聊天里的 Claude 上 IMSLP 逐个查证的结果）：IMSLP 3、复现表 7；mb_gid 由 Claude 按这些 key 当时 usable 配到的 gid 补上，并核对名字和生卒年和出生年核对报告第 3.1 节相同；新文件逐字节等于旧文件加这 10 行。现在 121 行（reject 119：imslp 38、giantmidi 80、manual_checked 1；accept 2），SHA-256 前 8 位 076255a0（加之前的 76042586 备份在 archive/review_r6_pre/）。**已重新冻结（第 0 节）。**
- nationality_accuracy_judgments.csv（2026-11-22，用户授权新建）：国籍来源准确度抽样的 60 个判断，判断人是聊天里的 Claude，用户没有逐条确认；口径和统计见第 0 节"准确度判断表和 GiantMIDI 作者候选表（2022）"。SHA-256 前 8 位 9629124e。
- manual_checked_vs_mb_review_r3.csv（2026-11-19 新建，新分类表）：论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md 的分类。来历：旧分类表 manual_checked_vs_mb_review.csv 去掉 2 行（François Le Cocq、Louis XIII King of France，直接对齐后没配上 MB），保留的 127 行按字节照抄，末尾加上 4 行（Mehmet K. Okonsar、Nodar Gabunia、Edgar Leslie Bainton、Ferdinand Quentin Dulcken，直接对齐后新出现的不一致）。新 4 行的 category、confidence、note 是聊天里的 Claude 判断，没有逐个查证（note 末尾写明）；composer_name 和两列国籍按报告第 6.4 节填，era_entity、modern_location、follows_principle 留空。列和旧分类表相同，utf-8-sig，CRLF 换行（和旧表相同）。131 行，category：错误 18（高 9、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 4、存疑 8。SHA-256 前 8 位 4893f239。**2026-11-20 用户决定改两处**：去掉 Nils Larsen 一行（复核修正表 reject 后没配上 MB）；Gerald Tyrwhitt 一行 category 改成"错误"、confidence 改成"高"、note 改成用户给的（IMSLP 上这个 key 的作品是 1915-1916 年的，正是 Lord Berners 的；人工核对表的 1767-1848 和 Indian 都不对；聊天里的 Claude 判断，没有逐个查证）。其余 129 行逐字节不变，仍是 CRLF。现在 130 行：错误 19（高 10、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 2、存疑 8。SHA-256 前 8 位 72a9d82d（改之前的 4893f239 备份在 archive/review_r4_pre/）。

**当前使用的脚本（项目根目录）。每个脚本的目录都是开头的常量：**
- stage1_composer_alignment.py：阶段 1 作曲家层对齐，现行规则见第 8 节。输出目录 OUT_DIR = out/stage1_composer/。可加 --overrides、--out-dir 做测试运行。
- stage1d_summary.py：生成 out/stage1_composer/stage1d_summary.md 和 composer_changes_1d.csv。只读，比较 archive/out_stage1c/、archive/out_stage1d/、archive/out_stage1d_r2/ 的备份和 out/stage1_composer/ 的结果。
- stage1c_baseline.py、stage1c_summary.py：阶段 1c 用过的脚本，保留作记录。
- 上面三个摘要和基线脚本 2026-11-14 只改了路径，之后没有运行过。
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
- stage1_composer_alignment_r3.py（2026-11-19 新建，用途 A）：阶段 1 修订 r3，从 r2 脚本复制后改 4 处，其余和 r2 相同。（1）年份用方案 A：复现表和人工核对表，任一边没有卒年时，出生年相差超过 10 年就不接受；两边都有卒年时仍用阶段 1 的 year_conflict。（2）规则二不再生成 drop_suffix 写法，它也不参与"对上不止一位"的计数。（3）IMSLP 加上限：MB 有卒年时，最早的作品年份晚于 MB 卒年就不接受；下限仍是最早的作品年份不能早于 MB 出生年。（4）三个来源都加：新接受的 key 配到的 MB 作曲家，如果同一来源里另有 key 配到同一位（阶段 1 已经 usable 的，或这次新接受的），不接受。用户 2026-11-19 的两个决定：年份用方案 A；缺年份的不放宽。自检：r2 的自检全部保留（已知答案现在 33 条）；r2 接受、r3 不接受的 key 必须都能用这 4 处改动解释；第 1 处去掉的必须正好是 r2 报告第 6 节的 7 个，第 2 处去掉的必须包括 IMSLP 的 Itiberê II, Brasílio、Webbe Jr., Samuel、Garcia Jr., José Maurício Nunes。只读 r2 的三张对照表和报告做比较。**用户 2026-11-19 决定：r3 对照表加复核修正表 validation/stage1_r3_review.csv 验收通过，第 3、4 处改动保留。** 读 r3 对照表一律经 stage1_r3_review.py 的 load_reviewed_map 套用复核修正表。输出目录 OUT_DIR = out/stage1_composer/；--out-dir 可以写到别处做测试。SHA-256 前 8 位 d72b5794。
- stage1_r3_review.py（2026-11-19 新建，用途 A）：读 r3 对照表时套用复核修正表的共用函数 load_reviewed_map(source)，source 是 imslp、giantmidi、manual_checked。reject 的 key 改成没配上（mb_ 列清空，usable_for_corpus = no，method 和 unmatched_reason 记 r3_review_reject，r2_rule、r2_variant 保留）；accept 的 key 用 r2 对照表里那一行（同一个 gid），method 记 r3_review_accept，confidence 记 manual。不另存对照表。检查：key 存在；reject 的现在是 r3 接受、配到所写的 gid；accept 的现在 r3 不接受、r2 接受过且配到所写的 gid；新接受的 key 不和同来源另一个 usable 的 key 配到同一位；套用后 usable 是 IMSLP 3,101 个、26,992 行，复现表 8,192 个、127,559 行，人工核对表 1,626 位。对不上就停。直接运行只打印检查结果，不写文件。2026-11-19 起复核修正表用标准 CSV 读法，每行必须正好 6 列（以前把第 6 列以后拼回 evidence 的处理已删掉）。2026-11-20 改了三处：reject 不再要求是 r3 规则新接受的 key，只要现在 usable、配到所写的 gid（阶段 1 配上的 key 也能 reject）；evidence 可以是文字说明，是网址的必须是 IMSLP 的；EXPECTED_USABLE 改成 IMSLP 3,088 个、26,927 行，复现表 8,170 个、127,445 行，人工核对表 1,625 位。最后一轮（2026-11-20）改了 REVIEW_SHA（76042586）和 EXPECTED_USABLE（IMSLP 3,069 个、26,888 行，复现表 8,119 个、127,253 行，人工核对表 1,625 位）。2026-11-21 改了 REVIEW_SHA（076255a0）和 EXPECTED_USABLE（IMSLP 3,066 个、26,877 行，复现表 8,112 个、127,208 行，人工核对表 1,625 位）。SHA-256 前 8 位 36a2b040（之前 811412f6、7c20ddf9、0a8f9aef、df6a76ea）。**已重新冻结。**
- stage3_composer_master_r3.py（2026-11-19 新建，用途 A）：r3 对照表上的作曲家总表，来源和旧总表相同（IMSLP 和复现表经 load_reviewed_map，MAESTRO 用现有对照表），规则同 stage3_composer_master.py。决定国籍的判断照抄旧脚本的 main()，拆成函数 build_mb_part（bias_nationality_comparison_r3.py 也用它）。自检：旧对照表 usable 的 key 仍 usable、gid 相同；新旧都有的作曲家 MB 的 14 列逐个相同；没有新 key 的作曲家全部列相同；MAESTRO 的列相同；n_rows 合计 IMSLP 26,992、MAESTRO 1,276、GiantMIDI 127,559。只读旧总表（指纹 cc568f88）做比较。2026-11-20 改了自检：n_rows 合计换成 IMSLP 26,927、MAESTRO 1,276、GiantMIDI 127,445；"旧对照表 usable 的 key 仍 usable"和"新旧都有的作曲家逐列相同"把复核修正表 reject 的 key 和它们配到的作曲家除外；新加和上一版 r3 总表（archive/review_r4_pre/composer_master.csv，常量 PREVIOUS_R3_MASTER，指纹 8b82291d）的比较：不涉及 reject 的作曲家逐列相同，消失的必须都在 reject 里。报告第 0 节写明改了哪些自检，第 4、4.1 节列出去掉的作曲家。输出目录 OUT_DIR = out/stage3_composer_r3/；--out-dir 可以写到别处做测试。最后一轮（2026-11-20）改了：EXPECTED_USABLE_ROWS 换成 IMSLP 26,888、MAESTRO 1,276、GiantMIDI 127,253；PREVIOUS_R3_MASTER 换成 archive/review_r5_pre/composer_master.csv（2a690e30）；新加 PREVIOUS_REVIEW（archive/review_r5_pre/stage1_r3_review.csv，b052d3e4），用来分出这一轮的 70 行，前 41 行必须和它相同；"和上一版比"只把这一轮 reject 配到的作曲家除外；EXPECTED_DROPPED 51 和 EXPECTED_MASTER_ROWS 8,295 对不上就停（以前只报告）；新加 EXPECTED_PARTIAL（只去掉一个 key 的 6 位：MB 的列不变，只许和来源 key 有关的列变），报告新加 4.2 节。2026-11-21 改了：EXPECTED_USABLE_ROWS 换成 IMSLP 26,877、MAESTRO 1,276、GiantMIDI 127,208；PREVIOUS_R3_MASTER 换成 archive/review_r6_pre/composer_master.csv（0940acdb），PREVIOUS_REVIEW 换成 archive/review_r6_pre/stage1_r3_review.csv（76042586）；EXPECTED_DROPPED、EXPECTED_MASTER_ROWS、EXPECTED_PARTIAL 删掉，改成 PREVIOUS_MASTER_ROWS 8,295 和检查"这一版人数 = 8,295 - 消失的人数"，并检查这一轮 reject 配到的作曲家在不在总表里，和它还有没有别的 usable key 一致；报告 4.2 节改成列出保留作曲家剩下的 key 和 method（这一轮没有保留的）。SHA-256 前 8 位 54a06c2d（之前 69b025e0、9aa36484、f5bc2ee0）。**已重新冻结。**
- bias_nationality_comparison_r3.py（2026-11-19 新建，用途 A）：r3 版的国籍对比表，各节和旧版相同，另加第 7 节"和旧版比"。IMSLP、复现表用新总表；人工核对表用自己直接对齐的结果（r3 对照表套用复核修正表），不再借作者候选表的桥，国籍用 build_mb_part 从 MB 取（也在新总表里的，MB 的列必须和总表相同）。旧版数字用旧脚本的函数和旧输入重算，必须和旧脚本的断言相同；第 4 节必须和旧报告第 4 节逐行相同。分类用新分类表 validation/manual_checked_vs_mb_review_r3.csv（2026-11-19 起；以前是旧分类表加"未分类"）：新分类表必须和附录 A 一一对应、国籍逐行相同、category 计数和预期相同，和旧分类表都有的行逐格相同；第 6.3、6.4 节写新旧分类表的差别。自检还要求第 2、3、4、5、7 节和用新分类表之前的上一版报告（archive/nationality_r3_pre/nationality_comparison_r3.md，指纹 21965feb）逐字相同。只写 out/bias_chapter/nationality_comparison_r3.md（常量 OUT_FILE）；--out 可以写到别处做测试。2026-11-20 改了：新分类表指纹 72a9d82d 和计数（错误 19、高 10、可能不是同一个人 2）、新总表指纹 2a690e30、usable 和有国籍的人数换新数字；新旧分类表都有的行允许 Gerald Tyrwhitt 一行不同（CHANGED_IN_R3_TABLE），新加 6.5 节列出；新加断言人工核对表有国籍 1,557、一致 1,329、不一致 130；和上一版逐字相同的检查缩小到第 4 节（上一版是 archive/review_r4_pre/nationality_comparison_r3.md，43665477），因为这次 reject 必然改变第 2、3、5、7 节。报告第 0 节写明改了哪些自检。最后一轮（2026-11-20）改了：新总表指纹 0940acdb；EXPECTED_NEW_USABLE 3,069、44、8,119、1,625；EXPECTED_NEW_NAT_DEN 2,833、44、7,459；上一版报告换成 archive/review_r5_pre/nationality_comparison_r3.md（736bf401），逐字相同的检查扩大到第 1、4 节、第 6.1 到 6.5 节、附录 A、B（第 6 节开头国籍原则那段引用新总表上溯到国家的人数，随新总表变，不比）；开头一句过时的"复核修正表里没有人工核对表的行"改成"只有 1 行：Nils Larsen reject"。2026-11-21 改了：新总表指纹 acaf0568；EXPECTED_NEW_USABLE 3,066、44、8,112、1,625；EXPECTED_NEW_NAT_DEN 2,830、44、7,454；上一版报告换成 archive/review_r6_pre/nationality_comparison_r3.md（c36297d3），比较的各节不变；新加检查：每个来源有国籍的人数 = 上一版（PREVIOUS_NAT_DEN 2,833、44、7,459、1,557）减这一轮 reject 里 MB 那位在上一版总表（archive/review_r6_pre/composer_master.csv）有国籍的 key 数。SHA-256 前 8 位 2cb75fbd（之前 9e02b4d9、44729e98、2097dd72、8631c0d0）。**已重新冻结。**
- bias_era_comparison.py（2026-11-19 新建，用途 A）：年代对比表，按出生年 50 年一组（1600 年以前、1600-1649 到 1950-1999、2000 年及以后）。四个来源、对照表和分母和 bias_nationality_comparison_r3.py 相同；MB 出生年取自新总表，人工核对表不在新总表的作曲家用 build_mb_part 从 MB 取（只做 SELECT）。六部分：按 MB 出生年的主表（分母包括没配上 MB 的）；只算有 MB 出生年的；来源自己的出生年（复现表、人工核对表，"A or B" 取 A，unknown 算没有）；IMSLP 最早作品年份（阶段 1 的 first_year，不是出生年）；来源出生年和 MB 出生年的核对（同一组的比例、相差最多的 30 个）；按行数的副表。自检：每列加起来等于分母；配上 MB 的 key IMSLP 3,101、MAESTRO 44、复现表 8,192、人工核对表 1,626；IMSLP 重算的最早作品年份和对照表 src_year_first_min 逐个相同。2026-11-20 改了：配上 MB 的 key 换成 3,088、44、8,170、1,625，新总表指纹 2a690e30；新加第 7 节"按作曲家在来源里的行数分层"："IMSLP 只有 1 首作品的作曲家配上 18%，100 首以上的 68%"最早出自 archive/out_stage1b/composer_report.md 的"n_rows 分层命中率"，同样 4 组（1、2 到 9、10 到 99、100 以上，排除非人名），每组作曲家数必须和阶段 1b 报告逐组相同，否则停。只写 out/bias_chapter/era_comparison.md（常量 OUT_FILE）；--out 可以写到别处做测试。最后一轮（2026-11-20）改了新总表指纹 0940acdb 和 EXPECTED_USABLE（3,069、44、8,119、1,625）。2026-11-21 改了新总表指纹 acaf0568 和 EXPECTED_USABLE（3,066、44、8,112、1,625）。SHA-256 前 8 位 2e20a47d（之前 db95b5b6、11fa33cb、b8afb67a）。**已重新冻结。**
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
- out/stage3_composer_r3/（3 个文件，2026-11-19 新建，stage3_composer_master_r3.py 写的）：composer_master.csv（一个 MB 作曲家一行，8,368 行，列和旧总表相同）、composer_master_report.md（开头写明服务于用途 A；自检、复核修正表和覆盖率、新旧作曲家数、新加的作曲家按来源和规则分、旧总表有新总表没有的、上溯到国家和 Europe 留空的人数、国籍覆盖率、没进总表的原因）、composer_not_in_master.csv。旧总表 7,930 位全部在新总表里、逐列不变，新加 438 位。2026-11-20 复核修正表加 36 行 reject 后重跑（已被最后一轮取代）：8,346 位，比上一版去掉 22 位（全部在 7,930 位的旧总表里，没有别的 key 再用到，名单在报告第 4.1 节）；其余作曲家和上一版逐列相同。指纹：composer_master.csv 2a690e30、composer_master_report.md 5cac89cc、composer_not_in_master.csv 03cbd521（再上一版在 archive/review_r4_pre/）。**2026-11-20 最后一轮（复核修正表加 70 行 reject）后重跑，已冻结（第 0 节）**：8,295 位，比上一版去掉 51 位（都是这一轮 reject 配到的，名单在报告第 4.1 节）；另 6 位（Guillaume Legrant、Johann Strauss II、Jules Massenet、Carl Møller、Henry Smart（a67de740，即 Henry Thomas Smart）、Karl Höller）只去掉一个配错的 key，本人仍在，MB 的列不变（报告第 4.2 节）；其余作曲家和上一版逐列相同。指纹：composer_master.csv 0940acdb、composer_master_report.md 26a01ec6、composer_not_in_master.csv e360dd50（再上一版在 archive/review_r5_pre/）。**2026-11-21 复核修正表再加 10 行 reject 后重跑，已重新冻结（第 0 节）**：8,288 位，比上一版去掉 7 位（Thomas Carter、Antoine Gilis、Émile Wesly、Francisco Delgado、Robert Emmerich、Oliver King、William Marshall，都没有别的 usable key），没有保留的；其余作曲家和上一版逐列相同。指纹：composer_master.csv acaf0568、composer_master_report.md 9595cdd6、composer_not_in_master.csv 428ffa5f（上一版在 archive/review_r6_pre/）。
- out/bias_chapter/（用途 A 专用，2026-11-17 新建；见第 1 节"两个用途"）：
  - bias_unmatched_check.py 写的：unmatched_check.md（没配上的作曲家：拼写、artist_without_works、国籍对比；开头写明服务于用途 A）。
  - bias_data_provenance.py 写的：data_provenance.md（2026-11-18；原始表的来历：文件清单、作者候选表和复现表的比较、关键词粗查、国籍和生卒年错误、两个生成脚本读代码的结果；开头写明服务于用途 A）。
  - bias_giantmidi_corpus.py 写的：giantmidi_corpus.md（2026-11-18；GiantMIDI-Piano 曲目清单的重建：文件清单、选曲规则、每层的行数、和别的表的关系、来历补充；开头写明服务于用途 A）。
  - bias_nationality_comparison.py 写的：nationality_comparison.md（2026-11-18 下午，晚上加分类；论文用的国籍对比表：按作曲家数的主表、只算有国籍的作曲家的表（2.1 节）、按行数的副表、作者自己写的国籍、重叠、不一致的分类（第 6 节）、人工核对表和 MB 不一致的完整名单（附录 A）；开头写明服务于用途 A 和下午的决定）。
  - bias_nationality_comparison_r3.py 写的：nationality_comparison_r3.md（2026-11-19；r3 版的国籍对比表，各节和旧版相同，另加第 7 节"和旧版比"；人工核对表用直接对齐的结果；2026-11-19 深夜改用新分类表重跑：第 6.1 节 错误 18（高 9、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 4、存疑 8、未分类 0，合计 131；第 2、3、4、5、7 节和改之前逐字相同）。**用户 2026-11-19 决定：这份是论文用的国籍对比表；旧版 nationality_comparison.md 保留，只作比较。** 2026-11-20 复核修正表加 36 行 reject、新分类表改两处后重跑：第 6.1 节 错误 19（高 10、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130；人工核对表有国籍 1,557、一致 1,329、不一致 130；新加 6.5 节（改了的行）。当时 SHA-256 前 8 位 736bf401（再上一版 43665477 在 archive/review_r4_pre/）。**2026-11-20 最后一轮（70 行 reject）后重跑，已冻结（第 0 节）**：有国籍的作曲家 IMSLP 2,833、MAESTRO 44、复现表 7,459、人工核对表 1,557；人工核对表一致 1,329、不一致 130、第 6.1 节分类计数和附录 A 不变。SHA-256 前 8 位 c36297d3（上一版 736bf401 在 archive/review_r5_pre/）。**2026-11-21 再加 10 行 reject 后重跑，已重新冻结**：有国籍 IMSLP 2,830、MAESTRO 44、复现表 7,454、人工核对表 1,557（人工核对表和分类表不变）。SHA-256 前 8 位 ae9da0e7（上一版 c36297d3 在 archive/review_r6_pre/）。
  - bias_era_comparison.py 写的：era_comparison.md（2026-11-19；年代对比表，开头写明服务于用途 A；来源、对照表、分母和国籍对比 r3 相同）。2026-11-20 加 36 行 reject 后重跑；新加第 7 节（按 IMSLP、复现表的行数分层，阶段 1b 的 18%、68% 那组数按现在的对照表重算：IMSLP 1 行 19.51%、100 行以上 67.57%）。当时 SHA-256 前 8 位 76882615（再上一版 3905cd6a 在 archive/review_r4_pre/）。**2026-11-20 最后一轮后重跑，已冻结（第 0 节）**：第 7 节 IMSLP 1 行 19.28%、100 行以上 67.57%。SHA-256 前 8 位 90ad12e9（上一版 76882615 在 archive/review_r5_pre/）。**2026-11-21 再加 10 行 reject 后重跑，已重新冻结**：有 MB 出生年的 IMSLP 2,900、复现表 7,330；第 7 节 IMSLP 1 行 19.26%、100 行以上 67.57%。SHA-256 前 8 位 81199dc0（上一版 90ad12e9 在 archive/review_r6_pre/）。
  - bias_era_year_mismatch.py 写的：era_year_mismatch.md（2026-11-20；开头写明服务于用途 A；年份对不上的配对清单：复现表 98 位、人工核对表 28 位、IMSLP 17 位，按来源和 method 的汇总，各年代配上 MB 的比例）。聊天里的 Claude 2026-11-20 审过，结果是复核修正表加的 36 行 reject；报告本身没有重跑，数字是加 reject 之前的。
  - bias_unverified_sample.py 写的：unverified_matches_sample.md（2026-11-20；开头写明服务于用途 A；无法核对年份的配对：IMSLP 285 个、复现表 1,144 个、人工核对表 27 个，按 method 计数，每个来源随机抽 30 个）。SHA-256 前 8 位 12ab57bc。**已审（2026-11-20，聊天里的 Claude）**：IMSLP 30 个里对 21、错 0、判断不了 9；复现表 30 个里对 17、错 3、判断不了 10；人工核对表 27 个里对 20、错 0、判断不了 7；错的 3 个（Carroll, Earl；Moss, John；Galilei, Galileo）最后一轮已 reject。报告本身没有重跑，数字是最后一轮之前的。
  - bias_risky_matches.py 写的：risky_matches.md（2026-11-20；开头写明服务于用途 A；四类有风险的配对：第一类 94 位、第二类 1 位、第三类 156 位、第四类 9 位，去重 248 位；抽样里查出的 3 个配错都在第一类）。SHA-256 前 8 位 2314046b。**已审（2026-11-20，聊天里的 Claude）**：248 位里 51 位整位配错（已 reject），6 位多挂了一个配错的 key（已 reject 那个 key），9 位判断不了、保留（Parker, Danny；Fournier, Camille；Suárez, Daniel；French, Frank；Palmer, John；Wright, Christopher；Bouchard, Christian；Zheng, Joseph；Yamamoto, Jun），其余 182 位判断为对。审查结果就是复核修正表最后一轮加的 70 行。报告本身没有重跑，数字是最后一轮之前的。
  - bias_unmatched_audit.py 写的：unmatched_audit.md（2026-11-18；没配上 MB 的作曲家的随机抽样检查：两边没配上的总数和原因分布、找候选的办法、汇总、200 个样本逐行的候选；开头写明服务于用途 A）。
- out/piece_selection/（用途 B 专用）还没有建，开始用途 B 的分析时再建。
- out/ 根下现在没有文件。

**备份 archive/（2026-11-14 之前叫 V1/；不要修改）：**
- archive/out_stage1b/：阶段 1b 的输出（1c 开工前备份），以及当时的脚本 stage1_composer_alignment_stage1b.py（原来在 V1/ 根下，2026-11-14 移进来）。
- archive/out_stage1c/：阶段 1c 的脚本、CLAUDE.md 和输出（1d 开工前备份）。
- archive/out_stage1d/：阶段 1d 的脚本、CLAUDE.md 和输出（第一次修订前的备份）。
- archive/out_stage1d_r2/：第一次修订后的脚本、CLAUDE.md、overrides 文件和输出（第二次修订前的备份）。
- archive/out_stage1d_r3/：第二次修订后的脚本、CLAUDE.md、overrides 文件和输出（追加 Cziffra 一行之前的备份）。
- archive/stage2_pre/：阶段 2 开工前的 CLAUDE.md。
- archive/stage2_r1/：阶段 2 的 MAESTRO 第一次运行的脚本、CLAUDE.md、work_overrides.csv 和输出（第二次运行前的备份）。
- archive/stage2_r2/：阶段 2 的 MAESTRO 第二次运行的脚本、CLAUDE.md、work_overrides.csv、stage2_plan.md 和输出（第三次运行前的备份）。
- archive/stage2_r3/：阶段 2 的 MAESTRO 第三次运行的脚本、CLAUDE.md、work_overrides.csv、stage2_plan.md 和输出（第四次运行前的备份）。
- archive/stage2_r4/：阶段 2 的 MAESTRO 第四次运行的两个脚本（f2e77ccb、bdfa722f）、CLAUDE.md、work_overrides.csv（只有表头）和 out/stage2_work/ 当时的 10 个文件（第五次运行前的备份，2026-11-15，14 个文件；按用户要求没有再做整个 out/ 的快照）。
- archive/stage2_r5/：阶段 2 的 MAESTRO 第五次运行的三个阶段 2 脚本（42407153、be1b9482、stage2_acceptance_report.py）、CLAUDE.md、work_overrides.csv（11 条）和 out/stage2_work/ 当时的 10 个文件（第六次运行前的备份，2026-11-16，15 个文件）；另有用户的 work_overrides_proposed_maestro.csv（导入后用 mv 移进来）。
- archive/stage2_r6/：阶段 2 的 MAESTRO 第六次运行的三个阶段 2 脚本（ceae626c、db3d7dbf、stage2_acceptance_report.py）、CLAUDE.md（已写入阶段 3 作曲家总表的版本）、work_overrides.csv（188 条）和 out/stage2_work/ 当时的 11 个文件（第七次运行前的备份，2026-11-16，16 个文件，逐个 cmp 一致）。
- archive/stage3_pre/：阶段 3 作曲家总表写进 CLAUDE.md 之前的 CLAUDE.md（2026-11-16，1 个文件）。
- archive/stage3_r1/：阶段 3 作曲家总表 r1 修订（Subdivision 只保留 9 个）之前的 stage3_composer_master.py（80e4a95b）、composer_master.csv、composer_master_report.md、composer_not_in_master.csv（2026-11-17，4 个文件，逐个 cmp 一致）。
- archive/purpose_docs_pre/：CLAUDE.md 加"两个用途"、README.md 加"按用途找文件"之前的这两个文件（2026-11-17，2 个文件，cmp 一致）。
- archive/provenance_docs_pre/：CLAUDE.md 和 README.md 加原始表来历之前的这两个文件（2026-11-18，2 个文件，cmp 一致）。
- archive/authors2022_docs_pre/：CLAUDE.md 和 README.md 写入作者候选表和曲目清单之前的这两个文件（2026-11-18，2 个文件，cmp 一致）。
- archive/manual_table_docs_pre/：CLAUDE.md 和 README.md 写入 2026-11-18 下午的决定之前的这两个文件（2026-11-18，2 个文件，cmp 一致）。
- archive/nationality_review_docs_pre/：加分类之前的 out/bias_chapter/nationality_comparison.md（bias_nationality_comparison.py 逐行比较时读它，不要改动）、CLAUDE.md 和 README.md（2026-11-18 晚上，3 个文件，cmp 一致）。
- archive/unmatched_audit_docs_pre/：CLAUDE.md 写入 bias_unmatched_audit.py 和 MuseScore 的决定之前的版本（2026-11-18，1 个文件，cmp 一致）。
- archive/stage1_r2_docs_pre/：CLAUDE.md 和 README.md 写入阶段 1 修订 r2 之前的这两个文件（2026-11-18，2 个文件，cmp 一致）。已被 r3 取代，只作比较。
- archive/stage1_r3_docs_pre/：CLAUDE.md 写入阶段 1 修订 r3 之前的版本（2026-11-19，1 个文件，cmp 一致）。
- archive/stage3_r3_docs_pre/：CLAUDE.md 写入 r3 验收、新总表和 r3 版国籍对比之前的版本（2026-11-19，1 个文件，cmp 一致）。
- archive/nationality_r3_pre/：用新分类表重跑之前的 out/bias_chapter/nationality_comparison_r3.md（21965feb，bias_nationality_comparison_r3.py 逐字比较第 2、3、4、5、7 节时读它，不要改动）和改成标准 CSV 之前的 validation/stage1_r3_review.csv（0f822980）（2026-11-19，2 个文件，cmp 一致）。
- archive/era_docs_pre/：CLAUDE.md 写入新分类表、年代对比和论文用国籍对比表的决定之前的版本（2026-11-19，1 个文件，cmp 一致）。
- archive/era_mismatch_docs_pre/：CLAUDE.md 写入 bias_era_year_mismatch.py 之前的版本（2026-11-20，1 个文件，cmp 一致）。
- archive/review_r4_pre/：复核修正表加 36 行 reject 之前的版本（2026-11-20，12 个文件，逐个 cmp 一致）：validation/stage1_r3_review.csv（4678022d）、validation/manual_checked_vs_mb_review_r3.csv（4893f239）、out/stage3_composer_r3/ 的 3 个文件（composer_master.csv 8b82291d，stage3_composer_master_r3.py 的 PREVIOUS_R3_MASTER 读它，不要改动）、out/bias_chapter/nationality_comparison_r3.md（43665477，bias_nationality_comparison_r3.py 比较第 4 节时读它，不要改动）、out/bias_chapter/era_comparison.md（3905cd6a）、改之前的 4 个脚本（stage1_r3_review.py 0a8f9aef、stage3_composer_master_r3.py f5bc2ee0、bias_nationality_comparison_r3.py 2097dd72、bias_era_comparison.py b8afb67a）和 CLAUDE.md。
- archive/risky_docs_pre/：CLAUDE.md 写入 bias_risky_matches.py 之前的版本（2026-11-20，1 个文件，cmp 一致）。
- archive/review_r5_pre/：最后一轮（复核修正表加 70 行 reject）之前的版本（2026-11-20，11 个文件，逐个 cmp 一致）：validation/stage1_r3_review.csv（b052d3e4，stage3_composer_master_r3.py 的 PREVIOUS_REVIEW 读它，不要改动）、4 个脚本（stage1_r3_review.py 7c20ddf9、stage3_composer_master_r3.py 9aa36484、bias_nationality_comparison_r3.py 44729e98、bias_era_comparison.py 11fa33cb）、out/stage3_composer_r3/ 的 3 个文件（composer_master.csv 2a690e30，PREVIOUS_R3_MASTER 读它，不要改动；composer_master_report.md 5cac89cc；composer_not_in_master.csv 03cbd521）、out/bias_chapter/nationality_comparison_r3.md（736bf401，bias_nationality_comparison_r3.py 比较第 1、4、6.1 到 6.5 节和附录时读它，不要改动）、out/bias_chapter/era_comparison.md（76882615）和 CLAUDE.md。
- archive/frozen_2026-11-20/：第一次冻结的数据（2026-11-20，14 个文件，逐个 cmp 一致），指纹见第 0 节表里括号中的旧值。已被 2026-11-21 的重新冻结取代，保留不动。
- archive/wikidata_probe_pre/：CLAUDE.md 加"Wikidata 试探"小节之前的版本（2026-11-21，1 个文件，cmp 一致）。
- archive/review_r6_pre/：复核修正表加 10 行 reject 之前的版本（2026-11-21，11 个文件，逐个 cmp 一致）：validation/stage1_r3_review.csv（76042586，stage3_composer_master_r3.py 的 PREVIOUS_REVIEW 和 bias_nationality_comparison_r3.py 读它，不要改动）、4 个脚本（stage1_r3_review.py 811412f6、stage3_composer_master_r3.py 69b025e0、bias_nationality_comparison_r3.py 9e02b4d9、bias_era_comparison.py db95b5b6）、out/stage3_composer_r3/ 的 3 个文件（composer_master.csv 0940acdb，PREVIOUS_R3_MASTER 和 bias_nationality_comparison_r3.py 的 PREVIOUS_MASTER 读它，不要改动；composer_master_report.md 26a01ec6；composer_not_in_master.csv e360dd50）、out/bias_chapter/nationality_comparison_r3.md（c36297d3，bias_nationality_comparison_r3.py 比较各节时读它，不要改动）、out/bias_chapter/era_comparison.md（90ad12e9）和 CLAUDE.md。
- archive/frozen_2026-11-21/：重新冻结的最终数据（2026-11-21，14 个文件，逐个 cmp 一致），清单和指纹见第 0 节。不要改动。
- archive/dates_docs_pre/：CLAUDE.md 写入重算脚本、MB 数据日期和 IMSLP 抓取日期之前的版本（2026-11-21，1 个文件，cmp 一致）。
- archive/imslp_nat_probe_pre/：CLAUDE.md 加"IMSLP 国籍分类试探"小节之前的版本（2026-11-21，1 个文件，cmp 一致）。
- archive/imslp_full_pre/：CLAUDE.md 加"IMSLP 试探第二步"小节和简称说明之前的版本（2026-11-22，1 个文件，cmp 一致）。
- archive/imslp_2022_pre/：CLAUDE.md 加"准确度判断表和 GiantMIDI 作者候选表（2022）"小节之前的版本（2026-11-22，1 个文件，cmp 一致）。
- archive/imslp_page_dates_pre/：CLAUDE.md 加"IMSLP 作曲家页的创建时间"小节之前的版本（2026-11-22，1 个文件，cmp 一致）。
- archive/authority_probe_pre/：CLAUDE.md 改"会议报告"、补创建时间小节、加"无国籍组的其他国籍来源试探"小节之前的版本（2026-11-22，1 个文件，cmp 一致）。
- archive/authority_links_pre/：CLAUDE.md 加"跟着 IMSLP 作曲家页自己挂的规范档链接取记录"小节之前的版本（2026-11-22，1 个文件，cmp 一致）。
- archive/presentation_index_pre/：CLAUDE.md 第 0 节加"报告用表索引"一行之前的版本（2026-11-23，1 个文件，cmp 一致）。
- archive/pre_reorg_2026-11-14/：2026-11-14 整理文件夹之前的快照。
  - 根目录全部 9 个 .py、CLAUDE.md、overrides/、out/（整理前的平铺结构，即第四次运行的结果）。
  - manifest.csv：整理前 raw/、overrides/、out/、V1/ 每个文件的路径、大小、SHA-256。
  - reorg_report.md：移动清单、脚本改动、验证结果。
- archive/legacy/：更早的旧产物和已淘汰的脚本。不要使用，不要在其上修补，也不要删除（见第 9 节）：
  - build_corpus_metadata_comparison.py、musicbrainz_aligned_database_2.csv、raw_combined_corpus.csv：来历不明，原来在 V1/ 根下。
  - reshape_corpus.py：旧的"生成统一表"脚本。
  - align_musicbrainz.py：旧的作品对齐脚本（带 choose_work_match 和 token_set_ratio，由另一个 AI 写的）。
  - clean_mb_aligned_2.py：会把 *_mb_aligned.csv 原地改写。
  - 上面三个脚本原来在项目根目录。里面的路径没有改，仍指向旧位置，因为它们已淘汰，不应再运行。
  - 8 个旧产物：*_mb_aligned.csv（4 个）、*_corpus.csv（4 个），原来在 out/。用户对它们的来历有疑惑。

**其他：**
- README.md：给用户看的目录说明和"平时只需要打开的文件"清单。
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

**已被 2026-11-18 下午的决定取代：** 用户 2026-11-18 的决定：从 2026-11-18 起，论文里 GiantMIDI 的数字用 GiantMIDI 作者候选表（2022 年仓库发布）和这份曲目清单（结果在 out/stage3_composer_authors2022/），2026 年复现表只作可复现性的证据。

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
- 含非人名字符串：Anonymous、Various、以 " - Pseudonym" 结尾的（约 606 行的 Composer 不含逗号）。这些不参与匹配，标记 excluded_non_person。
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
- 现行（2026-11-19 起）：人工核对表用自己的名字和生卒年直接对齐，结果是 out/stage1_composer/composer_map_manual_checked_r3.csv，读时套用复核修正表 validation/stage1_r3_review.csv（经 stage1_r3_review.py 的 load_reviewed_map；2026-11-20 起表里有 1 行人工核对表的：Nils Larsen reject），用户 2026-11-19 验收通过。usable 1,625 位（2026-11-20 之前 1,626），分母 2,783（去掉同样 3 个非人名）。名字栏写成 "British" 的那一行在 r3 对照表里是 unmatched（name_field_error）。和借桥的结果比 [已核对：out/bias_chapter/nationality_comparison_r3.md 第 1 节]：同一位 1,576，配到不同的 0，只有借桥配上 8，只有直接对齐配上 50。用它的国籍对比在 out/bias_chapter/nationality_comparison_r3.md，是论文用的国籍对比表（用户 2026-11-19 决定）。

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
- 只按名字匹配时，候选 artist 必须在 composer 关系下至少有一个作品，否则容易匹配到同名歌手。imslp_url 是精确键，不需要这个限制。

---

## 7. 阶段进度与结果快照

### 阶段 0：检查
用户没有保存输出，作废。内容并入阶段 1c。

### 阶段 1：作曲家层对齐
匹配顺序（取第一个有候选的步骤，记录 method 和 match_step，不使用模糊匹配）：
1. imslp_url（IMSLP 和 GiantMIDI）：MB 的 artist 到 URL 的 IMSLP 关系，取 URL 里 "Category:" 之后的部分，做 URL 解码并把下划线换成空格，与来源 key 精确比较。
2. sort_name：来源 key 与 artist.sort_name 比较（仅 "姓, 名" 形式）。
3. name：来源 key 若含逗号则翻转成 "名 姓"，再与 artist.name 比较；不含逗号的直接比较（MAESTRO）。
4. alias：同样对 artist_alias 的 name 和 sort_name 比较。
比较前统一规范化：NFKD 去音符、casefold、合并空格，再统一连字符、撇号和几个不可分解的字母（见第 6 节）。某一步出现多个候选时，按第 8 节的平手规则处理（阶段 1d 起取代"选 composer 作品数最多的"）。

来源 key：
- IMSLP：Composer 原样。
- GiantMIDI："姓, 名"。
- MAESTRO：不含 " / " 的 canonical_composer 原样；含 " / " 的，用 set_roles 指定的 composer_main，没有指定就是 roles_unresolved。

阶段 1b、1c、1d 都已完成：1c 的 10 项结果在 out/stage1_composer/stage1c_summary.md，1d 的结果在 out/stage1_composer/stage1d_summary.md。

### 第二版报告（阶段 1b）的结果 [报告]（历史记录，已被下面 1c、1d 的快照取代）

| 来源 | 作曲家数 | 命中数 | 行加权覆盖率（排除项不计入分母） | 第一版覆盖率 |
|---|---|---|---|---|
| IMSLP | 10,492 | 2,951 | 26,068/53,825 (48.43%) | 40.52% |
| MAESTRO | 43 | 42 | 1,275/1,276 (99.92%) | 92.63% |
| GiantMIDI | 27,427 | 8,065 | 126,614/212,614 (59.55%) | 52.57% |

- IMSLP 排除 7 个作曲家、378 行；GiantMIDI 排除 41 个作曲家、942 行。
- IMSLP method：alias 48，imslp_url 2,272，imslp_url_ambiguous 7，name 32，name_ambiguous 1，sort_name 568，sort_name_ambiguous 23，unmatched 7,534。
- GiantMIDI method：alias 153，alias_ambiguous 2，imslp_url 5,908，imslp_url_ambiguous 24，name 84，sort_name 1,816，sort_name_ambiguous 78，unmatched 19,321。
- MAESTRO method：alias 10，name 31，name_ambiguous 1，unmatched 1（仅 Jean-Philippe Rameau，1 行，只差标点的候选）。
- 按作曲家 n_rows 分层命中率：
  - IMSLP：1 行 18.72%，2 到 9 行 32.89%，10 到 99 行 55.18%，100 行以上 67.57%。
  - GiantMIDI：1 行 14.58%，2 到 9 行 32.45%，10 到 99 行 61.11%，100 行以上 74.74%。
- 未命中前 50 名的原因：IMSLP 里 45 个 no_artist（MB 里根本没有这个名字）、4 个 artist_without_works、1 个只差标点的候选；GiantMIDI 里 45 个 no_artist、5 个 artist_without_works。所以未命中大部分是 MB 本身没有这个人（多为当代、拉美、法国沙龙作曲家），不是代码问题，不要追求 100%。全表各类原因的总数尚未统计。
- 精度尚未验证。随机抽样里命中但没有生卒年的：IMSLP 样本 3/30（Davis, Frank M.、Langey, Otto、Durand, Lucien），GiantMIDI 样本 4/30（Nelson, Jack、Guillemant, Benoît、Breuer, Ernest、Greene, Edwin）。常见名字加无日期，最容易误配。
- artist_without_works（例如 Allard, Michel 92 行、Barradas, Carmen 87 行）不要自动采用，同名可能是另一个人。
- 日期缺失本身是 MB 的问题，不代表匹配错误，但需要人工核对。

### 阶段 1c 结果快照 [已核对：out/stage1_composer/stage1c_summary.md]
- 覆盖率（行加权，排除项不计入分母）：IMSLP 26,130/53,825（48.55%），MAESTRO 1,276/1,276（100%），GiantMIDI 126,710/212,614（59.60%）。
- no_artist（MB 里根本没有这个名字，不是代码问题）：IMSLP 6,881 个 key、25,178 行；GiantMIDI 17,149 个 key、75,178 行。不要追求 100%。
- 规范化修复只新增了 9 个命中（IMSLP 3、MAESTRO 1、GiantMIDI 5），没有丢失任何命中。
- 精度证据：
  - GiantMIDI 有自带生卒年可比的 4,826 个作曲家里，84.27% 与 MB 完全相等，1.70% 相差 1 年以内，10.86% 不一致。不一致中排在前面的多半是 GiantMIDI 自带年份错了，例如 Byrd 标成 1623-2013。
  - IMSLP 的 URL 交集中可比的 2,870 行里，2,841 行作曲家一致（见第 6 节）。

### 阶段 1d 结果快照（修订前，已被下面"修订后"取代）[已核对：archive/out_stage1d/stage1d_summary.md]

| 来源 | 高置信度 | 低：alias_unverified | 低：只有 year_conflict | 合计（高加低） |
|---|---|---|---|---|
| IMSLP | 25,883/53,825（48.09%） | 21 个 key、122 行 | 12 个 key、64 行 | 26,069（48.43%） |
| MAESTRO | 1,222/1,276（95.77%） | 0 | 0 | 1,222（95.77%） |
| GiantMIDI | 125,703/212,614（59.12%） | 57 个 key、357 行 | 17 个 key、137 行 | 126,197（59.35%） |

与 1c 的差别：
- 丢失命中 119 个、588 行，全部来自两条新规则：
  - 候选不是同一个人的 ambiguous 改为留空：IMSLP 24 个，GiantMIDI 85 个。
  - MAESTRO 里有 10 个作曲家只作为 " / " 字符串的第一项出现（14 行），现在等 set_roles。
- mb_gid 变化 2 个：Agostini, Paolo 和 Went, Johann。都是同一人的重复条目，作品数相同，改为选 id 小的那个。
- method 变了但 gid 没变的 107 个：alias 降级 78 个，年份冲突标记 29 个。
- 没有自动解释不了的变化。
- MAESTRO 少掉的 54 行是 27 个 " / " 字符串的行，用户用 set_roles 指定后就会恢复。

复核队列（只收 n_rows >= 10，例外见第 8 节）共 379 个 key：

| category | key 数 |
|---|---|
| ambiguous_unresolved | 12 |
| year_conflict | 9 |
| alias_unverified | 8 |
| ambiguous_picked | 6 |
| no_dates_name_match | 52 |
| name_mismatch_candidate | 11 |
| artist_without_works | 254 |
| maestro_composite | 27 |

overrides 应用 0 条（文件只有表头）。

### 阶段 1d 第一次修订后的结果快照（已被下面的第二次修订取代）[已核对：out/stage1_composer/stage1d_summary.md 第 0B 节]

修订内容：用户确认 1d 后，alias 的核实改为"实际比对过且一致"，复核队列加了 suggested_roles 列（见第 8 节）。其他规则不变。

| 来源 | 高置信度 | 低：alias_unverified | 低：只有 year_conflict | 合计（高加低，修订前后不变） |
|---|---|---|---|---|
| IMSLP | 25,905/53,825（48.13%） | 24 个 key、100 行 | 12 个 key、64 行 | 26,069（48.43%） |
| MAESTRO | 1,222/1,276（95.77%） | 0 | 0 | 1,222（95.77%） |
| GiantMIDI | 125,539/212,614（59.05%） | 106 个 key、521 行 | 17 个 key、137 行 | 126,197（59.35%） |

alias 核实结果：
- IMSLP：alias 命中 48 个，verified 从 27 个变成 24 个。
- GiantMIDI：alias 命中 154 个，verified 从 97 个变成 48 个。
- 核实状态变了的共 62 个：
  - 57 个从 verified 变成 unverified：56 个是因为来源没有年份，1 个是比对后不一致。
  - 5 个从 unverified 变成 verified：MB 只有一个年份，但比对过且一致。
- GiantMIDI 的 48 个 verified 里，47 个所有可比年份都相差不超过 1 年。

复核队列：共 380 个 key，比修订前多 1 个（alias_unverified 从 8 个变成 9 个）。

MAESTRO 的 suggested_roles：27 个字符串里，10 个有建议，1 个不同标题互相矛盾（Johann Sebastian Bach / Franz Liszt），16 个无法判断。用户给的两个已知反例，规则得出的建议都和用户的结论一致。

### 阶段 1d 第二次修订（现行）的结果快照 [已核对：out/stage1_composer/stage1d_summary.md 第 0A 节]

修订内容：
- GiantMIDI 的 alias 核实收紧为每对年份相差不超过 1 年。
- set_roles 支持按 canonical_title 按行指定。
- 用户授权写入 27 条 set_roles：25 条整体规则，加 "Johann Sebastian Bach / Franz Liszt" 的 2 条按行规则。

结果：
- alias verified：IMSLP 24 个不变；GiantMIDI 从 48 个变成 47 个。唯一变化的是 Grudencz, Petrus Wilhelmi de：来源生年 1392，MB 生年 1400。
- overrides：27 条全部应用，0 条 not_applied，一共命中 53 行。
- MAESTRO 覆盖率：从 1,222/1,276（95.77%）升到 1,275/1,276（99.92%）。缺的 1 行是 "Sergei Rachmaninoff / György Cziffra" 的 'Flight of B.B.'，标题像 Rimsky-Korsakov 的《野蜂飞舞》，MAESTRO 的标注可能有误，用户看过标题再决定，暂不写 set_roles。
- 复核队列：从 380 个 key 降到 354 个（maestro_composite 从 27 个降到 1 个）。
- 其他来源的覆盖率不变。

---

## 8. 现行规则（阶段 1d）与当前状态

### 8.1 当前状态
- 阶段 1c、1d 已完成，1d 按用户确认做过一次修订。结果分别在 out/stage1_composer/stage1c_summary.md 和 out/stage1_composer/stage1d_summary.md（修订内容在第 0 节）。8.6 的解释用户已全部确认。
- 等用户做的事：
  1. 看 out/stage1_composer/composer_review_queue.csv，把决定写进 overrides/composer_overrides.csv。
  2. MAESTRO 的 " / " 字符串：27 个全部由用户写好 set_roles（共 28 条，其中 "Johann Sebastian Bach / Franz Liszt" 是 2 条按行规则）。MAESTRO 覆盖率 1,276/1,276（100%），全部是高置信度 [已核对：out/stage1_composer/stage1d_summary.md 第 0A.3 节]。
     - "Sergei Rachmaninoff / György Cziffra" 的 'Flight of B.B.'：用户判断 MAESTRO 的标注可能有误。这首是 Cziffra 改编 Rimsky-Korsakov 的《野蜂飞舞》，所以 composer_main = Nikolai Rimsky-Korsakov，arranger = György Cziffra。composer_main 不是字符串里的人名，规则允许，日志里标 composer_not_in_string。
- 阶段 1 已结束（用户 2026-11-12 宣布）。下一步是阶段 2 的计划，见 out/stage2_work/stage2_plan.md 和第 10 节。
- 下一步见第 11 节。不要重做 1c 或 1d，用户确认之前不要进入阶段 2。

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
- set_roles：只用于 MAESTRO 含 " / " 的 canonical_composer，source_key 填整个字符串。composer_main 必填，arranger 可以空。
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

### 8.7 阶段 1c 的任务清单（已完成，保留作记录）

当时的要求：所有结果写进 out/stage1_composer/stage1c_summary.md，先读 stage1_composer_alignment.py 当前版本，逐项核对哪些已经做了，只补没做的。

1. 规范化函数（来源和 MB 两侧必须用同一个函数）：
   - 连字符和破折号变体（U+2010、U+2011、U+2012、U+2013、U+2212）统一为 ASCII "-"。
   - 弯引号和类似撇号（U+2019、U+2018、U+02BC）统一为 ASCII "'"。
   - 对不可分解的字母替换：ø→o、ł→l、đ→d、ð→d、þ→th、æ→ae、œ→oe、ß→ss。
   - 写至少 10 个断言测试，必须包含："Jean-Philippe Rameau" 与 "Jean‐Philippe Rameau"（U+2010）规范化后相等；"Charles d'Albert" 与 "Charles d’Albert" 相等。在摘要里写明是否通过。
   - 改完后重跑阶段 1，更新 out/stage1_composer/composer_map_*.csv 和 out/stage1_composer/composer_report.md。
2. link_type 不写死：脚本开头按名字查询并断言存在。把这条查询的完整结果写进摘要：
   SELECT id, name, entity_type0, entity_type1, link_phrase FROM musicbrainz.link_type WHERE name IN ('IMSLP','composer','arranger') OR (entity_type0='work' AND entity_type1='work') OR (entity_type0='url' AND entity_type1='work') OR (entity_type0='artist' AND entity_type1='url');
3. imslp_url 这条路不要求 artist 在 composer 关系下有作品；基于名字的三种匹配仍要求。输出里新增列 n_composer_works（可以为 0）。
4. 非人名排除对三个来源都生效：Anonymous、Various、Traditional、以 " - Pseudonym" 结尾、以 "Folk Songs," 开头。列出所有被排除的 key 和行数。被排除的不计入覆盖率分母。
5. 摘要里每个来源一节：
   a. 重跑前后对比表（命中作曲家数、行加权覆盖率）。
   b. unmatched_reason 每一类（no_artist、artist_without_works、name_mismatch_candidate）的 key 数和行数。
   c. method 数量与所有 *_ambiguous 的数量；输出 out/stage1_composer/composer_ambiguous_review.csv（所有候选的 mb_gid、name、sort_name、生卒年、composer 作品数）；摘要里附随机 20 个。
   d. 精度校验：
      - GiantMIDI：已命中且 src_birth、src_death 不是 "unknown" 的作曲家，比较其与 mb_birth_year、mb_death_year，统计 相等 / 相差 1 年以内 / 不一致，列出不一致的前 30 个（source_key、src 生卒、mb 生卒、method）。
      - IMSLP：已命中且 mb_birth_year 非空的作曲家，找出 src_year_first 小于 mb_birth_year + 5 的行数占比超过 30% 的作曲家，全部列出。
      - 三个来源：method 是 name、alias 或 *_ambiguous 且 mb 生卒年都为空的 key，给总数并列出前 50。
   e. 重跑后仍是"只差标点的候选"的前 30 个，及其候选 MB 名字（用 repr() 原样输出，方便看字符码位）。
6. 输出 out/stage1_composer/composer_artist_without_works_review.csv：对每个 artist_without_works 的 key，列出同名 MB artist（mb_gid、name、生卒年、mb_area）、该作曲家在来源里的行数，以及来源里该作曲家所有 src_year_first 的最小值和最大值（没有该列的来源留空）。只供用户人工判断，不要自动采用。
7. MAESTRO 复核：maestro_composer_review.csv 增加 example_title 和 title_count 列。对所有含 " / " 的字符串，另输出 out/stage1_composer/maestro_composite_review.csv，列：canonical_composer、composer_main 的 mb_name、arranger 的 mb_name、各自的 method、三个不同的 canonical_title 示例。不要自动决定谁是原作曲家。
8. 输出里 mb_name 保持 MB 原样，另加 mb_name_latin：优先取 artist_alias 里拉丁字母的主要别名（先核对 artist_alias 的 locale、primary_for_locale 列），没有就用 sort_name 翻转后的形式。后续不要用 mb_name 作显示名。
9. 年份列写成整数字符串，写出后随机打开 10 行验证没有 "1810.0"。
10. MB 里的 IMSLP 链接统计：
    a. 含 imslp.org 的 URL 总数，分别统计挂在 artist（l_artist_url）和 work（l_url_work）上的条数，按 link_type 名称分组，各给 5 个示例 URL。
    b. 把 MB 中挂在 work 上的 imslp.org URL 规范化（小写 scheme 和 host，percent 解码，下划线换成空格，去掉末尾斜杠和 # 片段），与 raw/imslp_piano_solo.csv 的 URL 列用同一个规范化函数处理，统计两边交集的数量，给出 10 个交集示例（MB work gid、URL、work 名称）。这个数字决定阶段 2 怎么设计，务必认真做。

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

### 阶段 2 的 MAESTRO 第六次运行（已被第七次运行取代，MAESTRO 作品层收尾）[已核对：archive/stage2_r6/stage2_maestro_summary.md]

- 第五轮的三个阶段 2 脚本、CLAUDE.md、work_overrides.csv 和 out/stage2_work/ 的 10 个文件备份在 archive/stage2_r5/（15 个文件，逐个 cmp 一致）。
- 这次运行的脚本：stage2_title_parser.py（SHA-256 前 8 位 **ceae626c**）、stage2_work_alignment.py（**db3d7dbf**）。单元测试：解析函数 108 条（新增 9 条体裁检查），合集规则自检 15 条，override 键 5 条，全部通过。（第七次运行时 stage2_work_alignment.py 只改了 PREVIOUS_MAP，指纹变成 dba15b06。）
- 导入用户的核对决定（work_overrides_proposed_maestro.csv，177 行）：
  - 177 行全部写入：use_work_gid 154、reject 23；逐行记录在 out/stage2_work/override_import_maestro.csv。
  - 123 行带 gid：名字都和 target_work_name 一致；例外是 Pletnev 的 4 行，target_work_name 里的 "(Pletnev)" 是用户自己的注释，用户确认 gid 3d35ba21。
  - 31 行按 lookup_instruction 查找：28 行恰好找到 1 个。另外 3 行找到多个，用户指定了钢琴原曲：Soirées de Vienne No. 6 → 1994b141，Moment Musical No. 3 → 07bd01cc，English Suite No. 6 的 Prelude → 304d28bc。Balakirev 那一行 Claude 一开始的条件太宽，改成指示里的两样都要有后，找到 3c8d52a7。全部列在摘要 1.2 节。
- 856 个组合、1,276 行：
  - 自动接受 667 个组合（1,033 行）；由 override 决定 188 个（242 行）；needs_review 1 个（1 行）。
  - 第五轮自动接受、这一轮不再接受的 1 个。
- match_method：exact_catalog 363，exact_catalog_dedup 229，override_use_work_gid 165，collection_map 34，fuzzy 33，override_reject 23，key_genre 9。
- 留在核对里的 1 个：Brahms "Intermezzos Op. 119" → "Klavierstücke, op. 119"。体裁检查改成"包含"后，标题里的 "Intermezzos" 才读得出 intermezzo，作品名里没有，所以被拦下（第五轮它是自动接受）。作品本身没配错。没有为它改规则。
- 体裁检查：范围内命中 1 个（上面这个）；另 15 个的自动结果会命中，已由 override 决定（摘要 1.1 节）。
- 七项必须为 0 的检查都是 0：
  - 原有五项；
  - 自动接受里体裁不一致；
  - override 写着 is_arrangement = yes、结果不是 yes。
- 3 个人工决定的作品上没有 composer_main 的关系，照用户的决定仍然应用，摘要 1.2 节单独列出：
  - Gounod / Liszt "Faust Waltz"；
  - Schubert "Valse-Caprice No. 6 from Soirees de Vienne"；
  - Paganini / Liszt "Etude No. 6"。
  - 这 3 个作品的 composer 都是 Liszt。
- 创作年份（只统计，摘要 1.3 节）：配到作品的 833 个组合里，635 个（1,007 行）作品自己的 composer 关系上有年份，65 个（83 行）只有上级作品有，133 个（151 行）都没有。
- 验收：已验收的仍是第四轮的样本（validation/）；这一轮新抽的样本不需要填。准确率数字只适用于第四次运行。

  **用户确认之前不要进入 IMSLP 或 GiantMIDI 的作品层。**

### 阶段 2 的 MAESTRO 第五次运行（已被第六次运行取代）[已核对：archive/stage2_r5/stage2_maestro_summary.md]

- 脚本：stage2_title_parser.py（42407153）、stage2_work_alignment.py（be1b9482）；单元测试 99 条和 15 条。
- 自动接受 683 个组合（1,050 行）；由 override 决定 11 个（17 行）；needs_review 162 个（209 行）。
- 第四次运行的验收结果（用户亲手判断）：按组合 97/100 = 97.0%，Wilson 95% 区间 91.5% 到 99.0%；按行加权 136/141 = 96.5%；按层加权 97.2%（out/stage2_work/acceptance_report_maestro.md）。
- 体裁检查当时关着，命中 21 个；其中 13 个是 MAESTRO 作品号写错（第六次运行已由用户的 override 改正）。

### 阶段 2 的 MAESTRO 第四次运行（已被第五次运行取代）[已核对：archive/stage2_r4/stage2_maestro_summary.md]

- 脚本：stage2_title_parser.py（f2e77ccb）、stage2_work_alignment.py（99ba7a5c；2026-11-14 整理文件夹后只改路径，变成 bdfa722f，重跑结果逐字节相同）。单元测试 84 条和 15 条。
- 自动接受 690 个组合（80.6%），1,061 行（83.2%）；needs_review 166 个组合，215 行。
- match_method：exact_catalog 376，exact_catalog_dedup 240，fuzzy 39，collection_map 35，key_genre 9，original_work_of_arrangement 6，none 151。
- 修了 Chopin "Etudes Op. 10 Nos. 8 / 9" 错配到 Chopiniana 的问题（当时 "Nos." 没被读到）。
- 当时的已知问题（第五次运行用 override 解决）：
  - Schumann 的 4 个 "Symphonic Etudes Op. 13" 被自动接受到 "Symphonische Etüden, op. 13: Anhang"（gid 2edb342f，下面 6 个下级作品：一个主题和 5 首遗作变奏）。整部作品是 "Symphonic Etudes for Piano, op. 13"（gid 5dfe1c03，备注 "first edition, 1837"，13 个下级作品）。
  - Mendelssohn / Rachmaninoff 的 Scherzo 退回了原作。
- 这一轮的 100 个验收样本由用户填写，结果见第五次运行一节。
- 两次"中断后重发同一条消息"之后，Claude 用 Write、Edit 写的文件变回了消息之前的状态；用 shell 命令建的备份不受影响。Claude 推测是 Claude Code 在重发时恢复了文件，没有核对。以后改脚本前先核对版本，改完后在摘要开头核对 SHA-256。

### 阶段 2 的 MAESTRO 第三次运行（已被第四次运行取代）[已核对：archive/stage2_r3/stage2_maestro_summary.md]

- 自动接受 688 个组合（80.4%），1,059 行（83.0%）；needs_review 168 个组合，217 行。
- match_method：exact_catalog 359，exact_catalog_dedup 257，collection_map 35，fuzzy 35，key_genre 9，original_work_of_arrangement 6，none 155。
- 新加的 4 条合集规则触发 10 个组合；第 7 条规则改变 2 个组合（Moment Musical No. 3、Mendelssohn 的 Scherzo）。
- Islamey：第二名是 "Islamey"（for two pianos, Yoffe），名字里没有作品号，同目录号规则认不出它是 op. 18。
- 第 4 条统计查出 Chopin "Etudes Op. 10 Nos. 8 / 9" 被错配到 Chopiniana（第四次运行已修）。

### 阶段 2 的 MAESTRO 第二次运行（已被第三次运行取代）[已核对：archive/stage2_r2/stage2_maestro_summary.md]

- 自动接受 679 个组合（79.3%），1,050 行（82.3%）；needs_review 177 个组合，226 行。
- match_method：exact_catalog 359，exact_catalog_dedup 257，fuzzy 36，collection_map 26，key_genre 9，original_work_of_arrangement 5，none 164。
- 用户点名的四个例子：Widmung 第一轮就没有被自动接受；Tango、Lark、Sheep May Safely Graze 配到的是 MB 里带 arranger 关系的改编版作品。
- 没过线的组合里，第一名恰好 85.5 分的全部来自 WRatio 的部分匹配成分（partial_token_set_ratio 100 × 0.9 × 0.95）。

### 阶段 2 的 MAESTRO 第一次运行（已被取代）[已核对：archive/stage2_r1/stage2_maestro_summary.md]

- 856 个组合、1,276 行：自动接受 648 个组合（75.7%），1,003 行（78.6%）；needs_review 208 个组合（24.3%），273 行。
- match_method：exact_catalog 359，exact_catalog_dedup 257，fuzzy 28，key_genre 11，original_work_of_arrangement 5，none 196。
- 当时的单元测试是 59 条。

### 阶段 3 作曲家总表（2026-11-16 完成，给会议稿用）[已核对：out/stage3_composer/composer_master_report.md]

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

主要数字：
- 7,930 位 MB 作曲家；n_rows 合计 IMSLP 25,969、MAESTRO 1,276、GiantMIDI 125,674。
- nationality_approx 非空：IMSLP 24,952 行、MAESTRO 1,276 行、GiantMIDI 121,898 行；占来源全部行（排除项不计入）IMSLP 46.36%、MAESTRO 100%、GiantMIDI 57.33%；占 usable 的行 96.08%、100%、97.00%。按作曲家 7,280/7,930 有值。
- 生卒年都有，占来源全部行：IMSLP 45.64%、MAESTRO 100%、GiantMIDI 55.38%。
- 标记（r1 修订后）：historical_state 40 位（Soviet Union、Czechoslovakia、East Germany）、subdivision 239、subdivision_to_country 12、city_to_country 66、no_country 5、birth_country_differs 790。
- 没配上的行里，no_artist（MB 里根本没有这个人）IMSLP 占 90.4%，GiantMIDI 占 86.5%。
- 生于 1880 到 1960 年、area 是 Russia 的 49 位，Soviet Union 的 28 位（MB 的记法不统一，只列不改）。
- 稿子的局限说明（中英文）在报告第 9 节；MB 对 area 的说明出处是 musicbrainz.org/doc/Artist（用户已查过）。

r1 修订（用户 2026-11-17 定的，现行）[已核对：out/stage3_composer/composer_master_report.md 第 0、4、5.1 节]：
- Subdivision 只原样保留 9 个（脚本常量 SUBDIVISIONS_KEPT）：Flanders、England、Scotland、Wales、Northern Ireland、Québec、Wallonie、País Vasco、Galicia。按 area 名字加类型 Subdivision 匹配，脚本断言这 9 个名字在总表里各自只对应一个 area。
- 其他 Subdivision 和城市一样上溯到最近的 Country，标记 subdivision_to_country。现在是 12 个 area：Missouri、New York、New Jersey、Michigan、Louisiana、Georgia、Pennsylvania、Baden-Württemberg、Lancashire、Orkney Islands、Napoli、Verona。
- subdivision：IMSLP 20 个 key、170 行；MAESTRO 1 个、6 行；GiantMIDI 239 个、3,417 行。subdivision_to_country：IMSLP 5 个、20 行；MAESTRO 0；GiantMIDI 10 个、71 行。nationality_approx 非空的行数不变。
- 和修订前比：7,930 行不变，12 行（12 位作曲家）只有 nationality_approx、nationality_note 两列变了；composer_not_in_master.csv 逐字节不变。脚本用 PREVIOUS_MASTER（archive/stage3_r1/composer_master.csv）做这个比较，其他列变了就停；以后再改总表，先做新备份并同步改这个常量和 COLUMNS_ALLOWED_TO_CHANGE。
- 报告新增：第 0 节（和上一版的差异）、5.1 分成两张表、8.6（MB 生年早于 1250 的 4 位、晚于 1999 的 4 位，只列不改；其中 GiantMIDI 的 Galileo Galilei 配到一位 MB 生年 2007 的 artist，可能配错，没有查证）。第 9 节局限说明改了两处：城市或普通行政区（例如美国的州）归到所在国家；Russia 和 Soviet Union 那句写明是"area 记为 Russia 或 Soviet Union、生于 1880 到 1960 年的作曲家中"。
- 修订前的脚本（80e4a95b）和三个输出备份在 archive/stage3_r1/。现行脚本 SHA-256 前 8 位 6ba1bb63。

### 阶段 3：生成语料库层
按上面的标准列和 origin 规则生成。作曲家属性只用 usable_for_corpus = yes 的匹配，并带上 confidence。完成后做合理性检查：composition_year 大于 death_year 的行数、composition_year 小于 birth_year + 5 的行数、各来源 composition_year 为空的比例。

### 验收
每个来源随机抽 100 行，由用户人工判断对错，计算准确率。这个数字可以直接写进方法章节。命中率要按行数加权并按作曲家 n_rows 分层报告，只看"作曲家命中百分比"会误导（长尾作曲家在 MB 里大多没有）。

---

## 11. 开工时的第一步

阶段 1 已完成到 1d（含用户确认后的修订）。**不要重做 1c 或 1d。**

作曲家层的复核队列（out/stage1_composer/composer_review_queue.csv）和阶段 2 可以并行，不必先填完队列（用户 2026-11-13 决定）。

两条线：
- **作曲家层复核**（随时可做）：用户填写 out/stage1_composer/composer_review_queue.csv 里的决定，写进 overrides/composer_overrides.csv（格式见第 8.4 节），再重跑 stage1_composer_alignment.py。重跑后看 out/stage1_composer/composer_overrides_log.csv，确认每条决定都已应用；没应用的，把原因告诉用户。作曲家层的结果变了以后，阶段 2 要跟着重跑。
- **阶段 2（作品层）**：MAESTRO 已经跑过七次，第四次运行已经人工验收；**MAESTRO 作品层 2026-11-16 收尾，不再加规则**，核对队列已清零。现状见第 10 节"阶段 2 的 MAESTRO 第七次运行（现行）"，留到以后的两件事见"第四次修订规则"。IMSLP 和 GiantMIDI 的作品层要等 MAESTRO 验收后另写计划，先给用户计划，不要直接运行。
- **阶段 3 作曲家总表**：2026-11-16 完成，见第 10 节"阶段 3 作曲家总表"。作曲家层（composer_map 或 composer_overrides.csv）变了以后要重跑 stage3_composer_master.py；它的 EXPECTED_ 常量是这一版的数字，结果变了会停下，改常量之前先把变化报告给用户。
- **阶段 1 修订 r2**：2026-11-18 跑出新对照表和验收材料（out/stage1_composer/stage1_r2_report.md），**还没有验收**。新接受 IMSLP 208 个 key、复现表 321 个 key、人工核对表 52 位。年份核对用的是阶段 1 现有的 year_conflict：任一边没有卒年时不比较，报告第 6 节列出了这样通过、出生年相差超过 10 年的 7 个，要不要收紧等用户决定。验收通过之前，阶段 3 和 out/bias_chapter/nationality_comparison.md 仍然用旧对照表，不要重跑它们。已被 r3 取代，只作比较。
- **阶段 1 修订 r3**：**数据已重新冻结（2026-11-21，见第 0 节），下一步是写稿。** 2026-11-21 复核修正表再加 10 行 reject（Wikidata 出生年核对加 IMSLP 查证），总表 8,295 → 8,288 位。 用户 2026-11-20 先决定复核修正表加 36 行 reject（审 era_year_mismatch.md 的结果）、新分类表去掉 Nils Larsen 并把 Gerald Tyrwhitt 改成"错误"；同一天最后一轮把聊天里的 Claude 审 unverified_matches_sample.md 和 risky_matches.md 的结果（70 行 reject）加进复核修正表，重跑了阶段 3（out/stage3_composer_r3/，8,295 位）、国籍对比（out/bias_chapter/nationality_comparison_r3.md）和年代对比（out/bias_chapter/era_comparison.md）。 用户 2026-11-19 决定 r3 对照表加复核修正表（validation/stage1_r3_review.csv）验收通过，第 3、4 处改动保留。验收后用阶段 3 的规则重跑了总表（out/stage3_composer_r3/，8,368 位）和国籍对比（out/bias_chapter/nationality_comparison_r3.md）；旧总表 out/stage3_composer/ 和旧版 nationality_comparison.md 不动。2026-11-19 跑出新对照表和验收材料（out/stage1_composer/stage1_r3_report.md）。r3 是 r2 改 4 处：年份用方案 A；规则二不再生成 drop_suffix 写法；IMSLP 最早的作品年份不能晚于 MB 卒年；同一来源里一位 MB 作曲家只给一个 key。用户 2026-11-19 的两个决定：年份用方案 A；缺年份的不放宽。新接受 IMSLP 196 个 key、复现表 314 个 key、人工核对表 51 位；r2 接受、r3 不接受的 20 个列在报告第 4 节。

新会话开工时：
1. 列出项目目录，对照第 4 节确认文件。
2. 读第 8 节了解现行规则。
3. 问用户进行到上面哪一步。
