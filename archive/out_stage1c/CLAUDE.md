# CLAUDE.md：语料库元数据对齐到 MusicBrainz（交接文件）

这份文件是从一段很长的聊天里整理出来的交接材料。新会话里的你没有那段聊天的记忆，请先完整读完这份文件，再列出项目目录核对现状，然后再动手。文中用三种标记区分可信度：
- [已核对]：直接在用户的原始文件上统计出来的，或由用户的运行结果得到。
- [报告]：来自用户提供的 composer_report.md，我没有在数据库里复核。
- [未核对]：推测或别处听来的，使用前必须自己验证。

---

## 1. 项目目标

用户在做博士论文的钢琴曲目语料库。要把三个来源表对齐到本地 MusicBrainz（MB）数据库，用 MB 作为权威来源补全作曲家与作品信息。

用户要的是可审计，不是一次洗干净：
- 每个值都要能追溯来源（MB 还是来源表自己的值）。
- 没把握的匹配宁可留空，不要硬凑。
- 来源表自带的值（如 GiantMIDI 的 nationality、birth、death）要原样保留，之后要和 MB 做对比（用户称为"打擂台"）。方法章节需要报告对齐的可靠性，所以覆盖率和精度都要有数字。

三个来源表：IMSLP 钢琴独奏表、MAESTRO、GiantMIDI 的 full_music_pieces.tsv。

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
2. 所有输出写到 out/，文件名固定。不要出现 _2、_3、final、clean 之类的后缀，需要改动就覆盖同名输出文件。
3. 不要凭记忆写 MusicBrainz 的 link_type ID，也不要假设表结构。先查本地库，按名字取 id，并在脚本开头断言存在。
4. 三个来源各自单独处理，保留各自的原始列，不用 pd.concat 强行合并。
5. 分阶段写成独立脚本。每个阶段结束就停下来，汇报真实数字，等用户确认再进入下一阶段。
6. 数据库连接信息在 stage1_composer_alignment.py 的 DB_CONFIG 里（本机 PostgreSQL，数据库 musicbrainz_db，schema 为 musicbrainz）。不要把密码写进新文件，建议改成环境变量。数据库连接用完要显式 close()（psycopg2 的 with connection 不会关闭连接）。
7. 年份写进 CSV 时必须是整数字符串，不能出现 "1810.0"（用户明确讨厌小数点）。

---

## 4. 项目目录与脚本现状

先列目录，确认下面哪些文件真实存在，不要假设。

预期文件：
- raw/imslp_piano_solo.csv
- raw/imslp_piano_solo_with_year.csv（不单独对齐，见第 5 节）
- raw/maestro-v3.0.0.csv（用户本地的文件名，脚本里就是这个名字；上传到聊天时被改成了 maestro-v3_0_0.csv）
- raw/full_music_pieces.tsv
- stage1_composer_alignment.py：作曲家层对齐脚本（当前使用，已按阶段 1b 修改过一部分，具体改了什么要自己读代码确认）
- out/composer_map_imslp.csv、composer_map_maestro.csv、composer_map_giantmidi.csv、composer_report.md、maestro_composer_review.csv
- reshape_corpus.py：旧的"生成统一表"脚本，已判定有严重问题，不要使用，也不要在它基础上修补（见第 9 节）。
- 更早的作品对齐脚本（带 choose_work_match 和 token_set_ratio 的那份，由另一个 AI 写的）：已淘汰，不要使用（见第 9 节）。
- 目录里可能残留 *_mb_aligned.csv、*_mb_aligned_2.csv、*_mb_aligned_3.csv、*_corpus.csv 等旧产物，用户对它们的来历有疑惑。不要在其上继续构建，也不要删除，列出来告诉用户即可。

---

## 5. 三个来源表的事实 [已核对]

### A. imslp_piano_solo.csv
- 54,203 行，编码 utf-8-sig，列：Work Title、Composer、Year、URL。
- Composer 是 "姓, 名" 格式，等于 IMSLP 的作曲家分类页名，也等于 URL 末尾括号里的名字（解码后全部 54,203 行 100% 一致）。保持原样，不要翻转。共 10,492 个不同的作曲家，极度长尾：Simpson, Cameron Lee 一人 987 行，Liszt 约 349 行，Czerny 约 317 行。
- 含非人名字符串：Anonymous、Various、以 " - Pseudonym" 结尾的（约 606 行的 Composer 不含逗号）。这些不参与匹配，标记 excluded_non_person。
- Work Title 丢了作品号。URL 解码后去掉末尾 "(作曲家)" 得到的标题更完整，例如 Work Title "Mazurka" 对 URL 标题 "Mazurka, Op.131"。按粗略正则统计，URL 标题含作品号的约占 41%，Work Title 列只有约 2.8%，有约 20,777 行是 URL 里有作品号而 Work Title 没有。后续作品匹配一律用 URL 标题，记为 src_title。
- Year 是混合文本，不是干净的创作年份：约 23,140 行纯四位年份；约 10,830 行是"年份加文字"，其中既有 "1768 ca."、"1882 (December 13)" 这类创作时间的修饰，也有 "1830 Mainz: Schott" 这类出版信息；约 2,632 行是 "1857-61"、"ca.1907"、"1825?"、"2001, revised 2005 & 2015" 之类；16,288 行为空。处理方式：原样保留为 src_year_raw，另派生 src_year_first（用 (?<!\d)(1\d{3}|20[0-2]\d)(?!\d) 取第一个合法年份）。它既不是创作年份也不是出版年份，不得作为 composition_year 的兜底。
- imslp_piano_solo_with_year.csv 是上表中 Year 非空的子集：37,915 行，URL 与 Year 完全相同，不单独对齐，需要时从总表筛选。

### B. maestro-v3.0.0.csv
- 1,276 行，列：canonical_composer、canonical_title、split、year、midi_filename、audio_filename、duration。
- year 是演奏年份（2004 到 2018），不是创作年份。改名为 performance_year，不得进入任何创作年份字段。
- canonical_composer 是 "名 姓" 格式。其中 54 行（27 种字符串）形如 "A / B"，例如 "Johann Sebastian Bach / Ferruccio Busoni"，大多是"原作曲家 / 改编者"。第一项不一定总是原作曲家（例如 "Johann Christian Fischer / Wolfgang Amadeus Mozart" 我猜是 Mozart 写的变奏曲，主题来自 Fischer，这条是推测 [未核对]）。拆成 composer_main 和 arranger，匹配用 composer_main，谁是原作曲家的最终判断留给用户人工看标题。
- 只有 856 个不同的 (composer, title) 组合（同一首被多位选手演奏），约 75% 的标题含作品号。拆分后作曲家字符串共 43 个。

### C. full_music_pieces.tsv
- 213,556 行，tab 分隔，utf-8，列：surname、firstname、music、nationality、birth、death。
- 作曲家 key = surname + ", " + firstname，与 IMSLP 分类页名同格式；IMSLP 的作曲家约 97% 能在 GiantMIDI 里精确对上。GiantMIDI 共 27,427 个不同作曲家，其中只有约 37% 在 IMSLP 钢琴独奏表里。
- 每位作曲家最多 200 行（88 位恰好 200 行，没有超过的），所以这是封顶的列表，不是完整曲目。以后不能用行数代表曲目多寡。
- nationality 约 51%、birth 和 death 约 49% 是字符串 "unknown"（不是空值）。自带的 nationality 不可靠：Chopin 的 127 行、Bach 的 200 行都标成 "British"。这些值原样保留为 src_nationality、src_birth、src_death，用于和 MB 对比，不作兜底，不删除。

---

## 6. MusicBrainz 的已知事实与陷阱

- MB 有 Artist-URL 的 IMSLP 关系，链接形如 .../wiki/Category:Liszt,_Franz [已核对：MB 文档页面]。MB 文档里该关系类型的 id 是 754，但本地库里的 id 必须按名字查，不要直接用。
- 作品层面 MB 的 work 上有没有挂 IMSLP 链接 [未核对]，需要在阶段 1c 里统计。如果有并且与 IMSLP 表的 URL 列有交集，IMSLP 的作品可以直接按 URL 精确连接。
- MB 的 artist 没有国籍字段，只有 area 和 begin_area。所以输出列叫 mb_area 和 mb_birth_place，不要叫 nationality。
- MB 的 work 没有日期字段，创作年份只能来自 composer 关系上的起止日期，缺失本来就很多。
- 脚本里写死了 link_type = 168 表示 composer，命中结果看起来正常，说明大概率是对的，但没有被验证。另一个 AI 断言 work-work 的 "parts" 关系是 link_type 278，这个 [未核对]，同时 parts 关系里哪一端是整体、哪一端是部分也没有核对。
- MB 的名字里有特殊的连字符（例如 MAESTRO 里 Rimsky-Korsakov 的 MB 名字 "Николай Андреевич Римский‐Корсаков"，中间用的是 U+2010）[已核对：报告里的字符码位]。MAESTRO 里 "Jean-Philippe Rameau" 没命中，被标为只差标点的候选，很可能就是这个原因。IMSLP 的 "Albert, Charles d'" 同样被标为只差标点的候选，很可能是弯撇号，这条 [未核对]。规范化函数必须统一各种连字符和撇号。
- 许多俄语作曲家的 mb_name 是西里尔字母，Chopin 是 "Fryderyk Chopin"（来源里写 "Frédéric Chopin"）。不能把 mb_name 当显示名。以 mb_gid 作键，显示名另算（mb_name_latin）。
- imslp_url（精确 URL 键）比名字匹配更可靠：它能连上 MB 里拼写有出入的名字，例如 "Guglielmi, Pietro Alessandro" 对 MB 的 "Pietro Alessandro Gugliemi"，"Ryazanov, Pyotr" 对 "Pyotr Ryananov"。
- 只按名字匹配时，候选 artist 必须在 composer 关系下至少有一个作品，否则容易匹配到同名歌手。imslp_url 是精确键，不需要这个限制。

---

## 7. 阶段进度与结果快照

### 阶段 0：检查
用户没有保存输出，作废。内容并入阶段 1c。

### 阶段 1：作曲家层对齐
匹配顺序（取第一个命中，记录 method，不使用模糊匹配）：
1. imslp_url（IMSLP 和 GiantMIDI）：MB 的 artist 到 URL 的 IMSLP 关系，取 URL 里 "Category:" 之后的部分，做 URL 解码并把下划线换成空格，与来源 key 精确比较。
2. sort_name：来源 key 与 artist.sort_name 比较（仅 "姓, 名" 形式）。
3. name：来源 key 若含逗号则翻转成 "名 姓"，再与 artist.name 比较；不含逗号的直接比较（MAESTRO）。
4. alias：同样对 artist_alias 的 name 和 sort_name 比较。
比较前统一规范化：NFKD 去音符、casefold、合并空格。多候选时选 composer 关系作品数最多的，method 加后缀 _ambiguous 并记录 n_candidates。来源 key：IMSLP 用 Composer 原样；GiantMIDI 用 "姓, 名"；MAESTRO 用 composer_main。

阶段 1b 的第一轮修复已体现在第二版报告里：MAESTRO 的 name 步骤修好，非人名排除应用到了所有来源，imslp_url 不再要求必须有作品，报告里有 unmatched_reason。1b 的其余项和追加项是否做完 [未核对]，见第 8 节清单。

### 第二版报告的结果 [报告]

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

---

## 8. 当前任务：阶段 1c（合并版）

所有结果写进 out/stage1c_summary.md，不能只打印在终端。完成后告诉用户文件路径。先读 stage1_composer_alignment.py 当前版本，逐项核对哪些已经做了，只补没做的。

1. 规范化函数（来源和 MB 两侧必须用同一个函数）：
   - 连字符和破折号变体（U+2010、U+2011、U+2012、U+2013、U+2212）统一为 ASCII "-"。
   - 弯引号和类似撇号（U+2019、U+2018、U+02BC）统一为 ASCII "'"。
   - 对不可分解的字母替换：ø→o、ł→l、đ→d、ð→d、þ→th、æ→ae、œ→oe、ß→ss。
   - 写至少 10 个断言测试，必须包含："Jean-Philippe Rameau" 与 "Jean‐Philippe Rameau"（U+2010）规范化后相等；"Charles d'Albert" 与 "Charles d’Albert" 相等。在摘要里写明是否通过。
   - 改完后重跑阶段 1，更新 out/composer_map_*.csv 和 out/composer_report.md。
2. link_type 不写死：脚本开头按名字查询并断言存在。把这条查询的完整结果写进摘要：
   SELECT id, name, entity_type0, entity_type1, link_phrase FROM musicbrainz.link_type WHERE name IN ('IMSLP','composer','arranger') OR (entity_type0='work' AND entity_type1='work') OR (entity_type0='url' AND entity_type1='work') OR (entity_type0='artist' AND entity_type1='url');
3. imslp_url 这条路不要求 artist 在 composer 关系下有作品；基于名字的三种匹配仍要求。输出里新增列 n_composer_works（可以为 0）。
4. 非人名排除对三个来源都生效：Anonymous、Various、Traditional、以 " - Pseudonym" 结尾、以 "Folk Songs," 开头。列出所有被排除的 key 和行数。被排除的不计入覆盖率分母。
5. 摘要里每个来源一节：
   a. 重跑前后对比表（命中作曲家数、行加权覆盖率）。
   b. unmatched_reason 每一类（no_artist、artist_without_works、name_mismatch_candidate）的 key 数和行数。
   c. method 数量与所有 *_ambiguous 的数量；输出 out/composer_ambiguous_review.csv（所有候选的 mb_gid、name、sort_name、生卒年、composer 作品数）；摘要里附随机 20 个。
   d. 精度校验：
      - GiantMIDI：已命中且 src_birth、src_death 不是 "unknown" 的作曲家，比较其与 mb_birth_year、mb_death_year，统计 相等 / 相差 1 年以内 / 不一致，列出不一致的前 30 个（source_key、src 生卒、mb 生卒、method）。
      - IMSLP：已命中且 mb_birth_year 非空的作曲家，找出 src_year_first 小于 mb_birth_year + 5 的行数占比超过 30% 的作曲家，全部列出。
      - 三个来源：method 是 name、alias 或 *_ambiguous 且 mb 生卒年都为空的 key，给总数并列出前 50。
   e. 重跑后仍是"只差标点的候选"的前 30 个，及其候选 MB 名字（用 repr() 原样输出，方便看字符码位）。
6. 输出 out/composer_artist_without_works_review.csv：对每个 artist_without_works 的 key，列出同名 MB artist（mb_gid、name、生卒年、mb_area）、该作曲家在来源里的行数，以及来源里该作曲家所有 src_year_first 的最小值和最大值（没有该列的来源留空）。只供用户人工判断，不要自动采用。
7. MAESTRO 复核：maestro_composer_review.csv 增加 example_title 和 title_count 列。对所有含 " / " 的字符串，另输出 out/maestro_composite_review.csv，列：canonical_composer、composer_main 的 mb_name、arranger 的 mb_name、各自的 method、三个不同的 canonical_title 示例。不要自动决定谁是原作曲家。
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

## 10. 后续阶段的设计（现在不要做，等用户确认阶段 1c 的数字）

### 总体结构（已采用）
两层，永不覆盖：
- 对齐层：每个来源一张表，保留原列，加 mb_ 列、匹配方式、分数、MB id；没对上就留空并标 none。
- 语料库层：由对齐层按规则生成统一标准列，每个字段带 origin 标记（mb 或 source）。原始列不删，用 src_ 前缀放在标准列之后。

标准列：composer、work_title、nationality（见下）、birth_place、birth_year、death_year、composition_year。
附加列：source（imslp_piano_solo / maestro / giantmidi）、composer_origin、work_title_origin、mb_gid 等 id、src_composer、src_work_title（IMSLP 用 URL 标题）、src_nationality、src_birth_year、src_death_year（GiantMIDI）、src_year_raw 和 src_year_first（IMSLP）、performance_year（MAESTRO）。再加各表原有的 payload 列（IMSLP 的 URL；MAESTRO 的 split、midi_filename、audio_filename、duration）。

- composition_year 只来自 MB 的 composer 关系上的起止日期，没有就留空，不用来源的年份兜底。
- 国籍：MB 没有国籍字段，暂时只用 mb_area 近似。如果之后发现长尾覆盖或国籍可靠性成了问题，可以考虑 Wikidata（据我所知它有 IMSLP ID 和国籍属性，[未核对]），但现在不要加。
- 作曲家层的信息（mb_area、生卒年）按作曲家匹配结果直接连接，不依赖作品是否匹配上。

### 阶段 2：作品层对齐
- 先从 MAESTRO 做起：只有 856 个不同的 (composer, title)，约 75% 带作品号，可以在小数据上把规则和阈值调对，并让用户人工核对，再放大到 IMSLP 和 GiantMIDI。
- 候选范围限制在已匹配到的作曲家的作品内。
- 先抽取作品号（Op.、BWV、K./KV、D.、Hob.、S.、L.、WoO、RV、HWV、Sz.、BB）、编号（No.）和调性，做精确匹配；模糊匹配只作兜底，用 token_sort_ratio 或 WRatio，并要求与第二名拉开差距。
- 输出前两名候选、分数、匹配方式；低于阈值的进人工核对文件，不强行匹配。
- 如果阶段 1c 发现 MB 的 work 上有 IMSLP 链接且与 IMSLP 表的 URL 列有交集，IMSLP 的这部分作品先按 URL 精确连接，剩下的再走上面的规则。
- 粒度：用户说过"sonata 不管几个乐章都算一首"。对齐时同时记录 mb_work_id 和 mb_parent_work_id，粒度留到分析时再选，不要用 UNION 把乐章展开成新行，也不要让乐章继承父作品的年份。先核对 work-work 的 parts 关系的 link_type 和方向。

### 阶段 3：生成语料库层
按上面的标准列和 origin 规则生成。完成后做合理性检查：composition_year 大于 death_year 的行数、composition_year 小于 birth_year + 5 的行数、各来源 composition_year 为空的比例。

### 验收
每个来源随机抽 100 行，由用户人工判断对错，计算准确率。这个数字可以直接写进方法章节。命中率要按行数加权并按作曲家 n_rows 分层报告，只看"作曲家命中百分比"会误导（长尾作曲家在 MB 里大多没有）。

---

## 11. 开工时的第一步

1. 列出项目目录，对照第 4 节确认实际存在哪些文件，把残留的旧产物列给用户。
2. 阅读 stage1_composer_alignment.py 当前版本和 out/ 下现有的报告，对照第 8 节判断哪些已经做了。
3. 执行阶段 1c，所有结果写进 out/stage1c_summary.md，然后停下来让用户确认，不要自行进入阶段 2。
