# 阶段 2（作品层对齐）计划：先做 MAESTRO

状态：**只是计划**。没有写代码，也没有运行任何会改动 out/ 的程序。这份文件里的数字都来自 2026-11-12 的只读查询：数据库连接设成只读，只执行 SELECT，raw/ 只读。查询的 SQL 写在附录，可以照着复现。

用到的阶段 1 结果：MAESTRO 作曲家层的覆盖率是 1,276/1,276（100%），全部是高置信度。27 个 " / " 字符串的角色已经全部由你用 set_roles 指定，结果在 out/maestro_composite_roles.csv。

---

## 1. 已核对的事实 [已核对：只读查询]

### 1.1 关系类型（link_type）

| id | name | 方向 | 本阶段用途 |
|---|---|---|---|
| 168 | composer | artist → work | 候选作品池 |
| 293 | arranger | artist → work | 候选作品池 |
| 282 | instrument arranger | artist → work | 候选作品池（这是首次查到它的 id） |
| 164 | orchestrator | artist → work | 暂不用，见第 9 节问题 5 |
| 281 | parts | work → work | 记录整体与部分 |

281 的短语是：link_phrase = "parts"，reverse_link_phrase = "part of"，long_link_phrase = "has part"。

### 1.2 parts（281）的方向：entity0 是整体，entity1 是部分

我用 MAESTRO 里的两首多乐章作品做了核对（附录 A 有查询）。

**例 1：Chopin，MAESTRO 标题 "Sonata No. 2 in B-flat Minor, Op. 35"**

| entity0（整体） | entity1（部分） | link_order |
|---|---|---|
| Sonata for Piano no. 2 in B‐flat minor, op. 35 “Funeral March” | ...: I. Grave – Doppio movimento | 1 |
| 同上 | ...: II. Scherzo | 2 |
| 同上 | ...: III. Marche funèbre. Lento | 3 |
| 同上 | ...: IV. Finale. Presto | 4 |

**例 2：Schubert，MAESTRO 标题 "Sonata in A Major, D. 664, I. Allegro moderato"**（这是单个乐章）

| entity0（整体） | entity1（部分） | link_order |
|---|---|---|
| Sonata for Piano no. 13 in A major, op. posth. 120, D. 664 | ...: I. Allegro moderato | 1 |
| 同上 | ...: II. Andante | 2 |
| 同上 | ...: III. Allegro | 3 |

结论：
- l_work_work 中 link_type = 281 的行，entity0 是整体作品，entity1 是它的部分（乐章或集合里的单曲）。
- link_order 是乐章顺序。
- 要找一个作品的上级，就查"它作为 entity1 出现的那一行"的 entity0。

### 1.3 MB 作品表里能用和不能用的东西

- **work 表的列**：id、gid、name、type、comment、edits_pending、last_updated。没有日期，也没有作品号字段。
- **作品号只能从作品名里抽。** work_attribute 里有 "Key"（调性，用了 26,431 次），但没有任何作品目录号属性（BWV、K.、Op. 等都没有）。
- **work_alias（作品别名）**：在 44 位 MAESTRO 作曲家的 55,748 个作品里，有 10,282 个（18%）有别名。别名的写法常常更接近 MAESTRO，例如 Chopin Op. 35 的别名有 "Piano Sonata No. 2 in B-flat minor, Op. 35"。所以别名要一起参与匹配。
- **MB 作品名的写法和 MAESTRO 不同**，下面这些都必须用同一个解析函数处理：
  - 小写的 no. 和 op.；
  - U+2010 连字符（"B‐flat"）；
  - 弯引号；
  - 乐章写成 "整体名: I. Allegro"；
  - 一个名字里有两套编号，例如 "op. posth. 120, D. 664"、"S. 244 / R. 106"；
  - Scarlatti 写作 "K 141, L 422"，K 后面没有点。

### 1.4 两个必须处理的陷阱

1. **只比数字会配错。** Scarlatti 的 "Sonata in D minor, K 141, L 422" 和 "Sonata in B-flat major, K 332, L 141" 里都有 141。所以作品号必须按"目录名加编号"成对比较，而且目录的含义要看作曲家：K 对 Mozart 是 Köchel，对 Scarlatti 是 Kirkpatrick；L 对 Scarlatti 是 Longo，对 Debussy 是 Lesure。
2. **MB 里同名的重复作品很多。**
   - Chopin Op. 35 第三乐章 "Marche funèbre" 有 4 个同名作品。挂在奏鸣曲下面的那个有 314 条录音，comment 为空。另外 3 个的 comment 分别是 "catch‐all for arrangements"、"for four cellos, Franchomme"、"arr. Édouard Batiste for organ"，录音只有 0 到 2 条。
   - Liszt "Hungarian Rhapsody No. 2" 有 7 个候选：
     - 合集 "19 Hungarian Rhapsodies, S. 244 / R. 106" 下面的 No. 2；
     - 独立的同名条目；
     - 管弦乐版 S. 359/2；
     - "bis" 版。

### 1.5 候选作品池有多大

44 位 MAESTRO 作曲家名下的作品数（去重）：

| 关系 | 作品数 |
|---|---|
| composer | 55,748 |
| arranger | 1,442 |
| instrument arranger | 690 |

composer 作品里，有 37,200 个（67%）是别的作品的部分（281 的 entity1），有 6,449 个是带部分的整体（281 的 entity0）。

作品最多的作曲家：Bach 7,934，Handel 5,365，Mozart 5,234，Haydn 3,880，Beethoven 2,977，Schubert 2,822。Liszt 的 composer 作品是 1,733 个，另外作为 arranger 有 501 个、作为 instrument arranger 有 279 个。

### 1.6 MAESTRO 标题的情况

一共 856 个不同的（canonical_composer, canonical_title）组合。下面是粗略正则的统计，实际的解析函数会更细：

| 能抽到的信息 | 组合数 | 占比 |
|---|---|---|
| 某种作品目录号 | 650 | 75.9% |
| 编号（No.） | 328 | 38.3% |
| 调性 | 491 | 57.4% |
| 三样都没有 | 126 | 14.7% |
| 看起来是单个乐章或部分乐章 | 约 97 | 约 11% |

难例：
- **同一作品的不同写法**：Schubert "Sonata in A Major, D. 664, ..." 和 "Sonata in A Major, Op. 120, ..." 是同一首。好在 MB 的作品名里两个编号都有。
- **缩写和拼写错误**："Rem. of Don Juan"、"IsoldasLiebestod"、"Flight of B.B."。
- **没有编号的**："Dante Sonata"、"Spanish Rhapsody"、"Moments Musicaux"。
- **部分乐章**："Sonata No. 1, 2nd, 3rd and 4th movements"。
- **带括号后缀**："Sonata No. 2 in G-sharp Minor, Op. 19 (Complete)"。

---

## 2. 范围与原则

- **只做 MAESTRO**，在小数据上把规则和阈值调好，并经你核对。IMSLP 和 GiantMIDI 等 MAESTRO 验收后再另写计划。
- **不改动阶段 1 的任何输出。** 新脚本 stage2_work_alignment.py 只读数据库、raw/、阶段 1 的 out/ 结果和 overrides/，只写自己的固定文件名（见第 6 节）。
- **匹配单位**：按行确定作曲家后，把（作曲家, canonical_title）去重成"组合"来匹配，再连回全部 1,276 行。
  - 一行的作曲家：单个人名的字符串就是它自己；含 " / " 的字符串按 set_roles 的结果，"Johann Sebastian Bach / Franz Liszt" 按行处理。
  - MB artist 的 gid 取自 out/composer_map_maestro.csv。
- **候选范围**只限于这个作曲家的作品（第 3 节），不在全库里搜。
- **永不覆盖原始值**：MAESTRO 的 canonical_title 原样保留；MB 的作品名、gid、匹配方式、分数、第二名候选全部带出来。
- **不用 token_set_ratio**（第 9 节已淘汰的做法里有原因）。

---

## 3. 候选作品池怎么取

对每个组合，候选池分三种情况，由 set_roles 的结果决定：

1. **单个作曲家的行**（字符串里没有 " / "）：这个人作为 composer、arranger、instrument arranger 的全部作品。
   - 把 arranger 也算进来，是因为单个人名下面也可能是改编曲，例如单独署名 Franz Liszt 的行里可能有改编作品。
   - 每个候选都记下它是通过哪种关系进池的（relation_used）。
2. **改编行**（set_roles 指定了 arranger，例如 "Johann Sebastian Bach / Ferruccio Busoni"）：
   - 首选"改编版作品"：composer_main 是它的 composer，同时 arranger 是它的 arranger 或 instrument arranger。
   - 找不到时，退回原作曲家的原作，并标 is_arrangement = yes、match_method = original_work_of_arrangement，同时进人工核对。是否接受这种退回，见第 9 节问题 3。
3. **基于他人主题的新作品**（set_roles 里 arranger 为空、note 写着 "based on ..." 或 "theme by ..."，例如 Busoni 的 Sonatina No. 6、Horowitz 的 Carmen Variations、Liszt 的 Rigoletto Paraphrase、Mozart 的 Fischer 变奏曲、Grünfeld 的 Soirée de Vienne）：
   - 只在 composer_main 的作品里找（composer、arranger、instrument arranger 三种关系都算）。
   - 不退回到主题来源作曲家的作品。

每个候选还要带出：
- 作品名、comment、类型、调性（Key 属性）；
- 全部别名；
- 上级作品（281 的 entity0）和最顶层作品；
- 在上级里的 link_order；
- 录音数（l_recording_work 的条数），用于给同名重复作品排序。

---

## 4. 标题解析：抽作品号、编号、调性

写一个解析函数 parse_title()，MAESTRO 标题、MB 作品名、MB 别名三者共用。

**规范化**：
- 直接用阶段 1 的 normalize()：去音符，统一连字符和撇号，转小写。
- 另外统一：弯引号转成直引号；♭ 转成 flat，♯ 转成 sharp；"B-flat"、"Bb"、"B♭" 统一成 "b flat"。

**作品目录号**：抽成"（目录, 编号, 子编号）"三元组。目录名先按作曲家确定含义，再匹配：

| 写法 | 抽出的结果 | 说明 |
|---|---|---|
| Op. 35；op. posth. 120；Op. 10 No. 3 | (op, 35)；(op, 120)；(op, 10, 3) | Op. 后面的 No. 算子编号 |
| BWV 1004 | (bwv, 1004) | |
| K. 331 / KV 331 | (k, 331) | Mozart 的 Köchel；"K. 331/300i" 两种编号都保留 |
| K 141 / L 422 / Kk. 141 | (k, 141)、(l, 422) | Scarlatti 的 Kirkpatrick 和 Longo |
| D. 664 | (d, 664) | Schubert |
| Hob. XVI:52 | (hob, xvi, 52) | Haydn |
| S. 244 no. 2 / R. 106 | (s, 244, 2)、(r, 106) | Liszt 的 Searle 和 Raabe |
| BV 284 | (bv, 284) | Busoni |
| L 123 | (l, 123) | Debussy 的 Lesure |
| WoO 80 | (woo, 80) | Beethoven |
| HWV、M.、Sz./BB 等 | 同理 | |

**编号**："No. 2"、"no.2"、"Nr. 2"、"#2"，以及体裁词后面直接跟的数字（例如 "Sonata 3 Op. 58"）。

**调性**：主音、升降、大小调，例如 "b flat minor"。MB 作品优先用 Key 属性，没有的话从名字里抽。

**乐章**：
- 罗马数字乐章（"I. Allegro moderato"），或冒号后面的速度术语。
- "(Complete)" 记为整首。
- "2nd, 3rd and 4th movements" 记为部分乐章（partial_movements = yes）。

**体裁词**：sonata、etude、prelude、ballade、nocturne、waltz、mazurka、polonaise、impromptu、scherzo、fugue、variations、rhapsody、fantasy 等，用于兜底匹配和合理性检查。

解析函数先写单元测试，至少 30 条断言，全部用本计划里出现过的真实标题和 MB 作品名，包括：
- Chopin Op. 35 的整首和乐章；
- Schubert 的 D. 664 和 Op. 120 是同一首；
- Scarlatti 的 K 141 不能配到 "K 332, L 141"；
- Liszt 的 "S. 244 no. 2"；
- Debussy 的 "L 123"。

---

## 5. 匹配步骤

按顺序执行，前一步有结论就不进入后一步。

**每一步都要先通过"矛盾检查"**：同一个目录在两边编号不同、编号（No.）不同、调性不同，只要有一项成立，就直接排除这个候选。

**第 A 步：精确匹配（match_method = exact_catalog）**
- MAESTRO 标题里抽到的每一个作品号，候选作品的名字或别名里都要有，而且编号相同。
- MAESTRO 标题里有编号（No.）或调性时，也必须一致。
- 剩下多个候选时，按以下顺序缩小（match_method = exact_catalog_dedup）：
  1. **粒度**：
     - 标题是单个乐章时，选乐章，并要求它的上级也满足作品号。
     - 标题是整首时，选整首，不选它的乐章。
     - 标题是合集里的一首（有 No.，而合集名字里没有这个 No.）时，选合集里那一首。
  2. **类型**：行不是改编时，优先 comment 为空的原作；comment 里带 "arr."、"orch."、"for ..."、"catch-all for arrangements" 的，降到后面。行是改编时反过来。
  3. **结构**：优先挂在 parts 结构里的那个。
  4. **录音数**：优先录音数多的。

  以上都区分不出来，就进人工核对，不硬选。

**第 B 步：无作品号时，体裁、调性、编号三者一致（match_method = key_genre）**
- 用于没有作品号的标题，例如 "Sonata in B Minor"。
- 要求体裁词相同、调性相同；有编号的话编号也相同。
- 只有一个候选满足时才接受，否则进人工核对。

**第 C 步：模糊兜底（match_method = fuzzy）**
- 只在 A、B 都没有结果时使用，而且只在这个作曲家的候选池里找。
- 两个打分都算：rapidfuzz（已安装，3.14.6）的 token_sort_ratio 和 WRatio，取较高的那个。打分前先去掉两边的作品号，避免数字主导分数。
- 初始的接受条件：第一名 ≥ 90，比第二名高出 ≥ 8，并且通过矛盾检查。
- 这两个阈值先用 MAESTRO 的结果校准。摘要里给出分数分布，以及阈值附近的例子，由你决定最终值（第 9 节问题 6）。
- 不满足条件的不硬配，进人工核对，并带出前三名候选。

**粒度规则**（不展开乐章，不继承年份）：
- 每个结果都记录 mb_work（匹配到的那一层）、mb_parent_work（上一层）、mb_top_work（最顶层），以及 granularity（whole、part、partial_movements）。
- 不用 UNION 把乐章展开成新行。
- 乐章不继承上级的任何年份。

---

## 6. 输出文件（全部在 out/，文件名固定）

| 文件 | 内容 |
|---|---|
| work_map_maestro.csv | 每个组合一行，主结果 |
| maestro_aligned.csv | 对齐层：MAESTRO 全部 1,276 行，原列一个不删，后面加作曲家层和作品层的列 |
| work_candidates_maestro.csv | 每个组合的前 5 个候选和它们的分数，用于审计 |
| work_review_queue_maestro.csv | 需要人工核对的组合，每个候选一行 |
| work_overrides_log.csv | 作品层 overrides 每条记录的处理结果 |
| stage2_maestro_summary.md | 数字汇总，第 7 节的抽样也放在这里 |

**work_map_maestro.csv 的列**：
- 来源和作曲家：canonical_composer、canonical_title、n_rows、composer_main、composer_mb_gid、arranger、arranger_mb_gid、roles_source、is_arrangement。
- 标题解析结果：parsed_catalog、parsed_number、parsed_key、parsed_movement、partial_movements。
- 匹配到的作品：mb_work_gid、mb_work_name、mb_work_comment、mb_parent_work_gid、mb_parent_work_name、mb_top_work_gid、mb_top_work_name、granularity、relation_used。
- 匹配过程：match_method、score_1、score_2、n_candidates、cand2_gid、cand2_name、confidence（high、low、manual）。
- 核对和人工决定：needs_review、review_reason、auto_method、auto_mb_work_gid、override_decision、override_note。

**maestro_aligned.csv 的列**：原列，加上 performance_year（就是原来的 year 列，只改名，不得进入任何创作年份字段）、composer_main、arranger、composer_mb_gid，再加上 work_map 的作品层列。

**哪些情况进人工核对（needs_review = yes），review_reason 写明原因**：
- 没有任何候选；
- 模糊匹配没达到阈值，或者和第二名的差距不够；
- 精确匹配去重之后仍有多个并列；
- 改编行只找到了原作（original_work_of_arrangement）；
- 标题看起来是整首，却只配到乐章，或者反过来；
- 标题是部分乐章（partial_movements）；
- 行不是改编，但配到的作品 comment 显示是改编版；
- 作曲家层是低置信度（MAESTRO 目前没有这种情况）。

**作品层的 overrides 文件：overrides/work_overrides.csv**
- 和作曲家层一样：脚本只读，优先于自动规则，每条记录的处理结果写进日志。
- 列：source、canonical_composer、canonical_title、decision、mb_work_gid、note。
- decision 有三种：
  - accept：接受自动结果，建议同时填 mb_work_gid 作为核对；
  - reject：清空作品层的结果；
  - use_work_gid：指定一个 MB 作品。
- 文件第一次需要时，由你创建或授权我创建。

---

## 7. 验收

- **自动检查（每次运行都写进摘要）**：
  - 配到的作品，它的作曲家（或改编者）关系里，必须有这一行的 composer_main（或 arranger），不一致的数量必须是 0；
  - 上下级关系方向正确；
  - 一个组合不能配到多个作品；
  - 1,276 行全部连回。
- **人工抽样**：从自动接受（needs_review = no）的组合里抽 100 个，按 match_method 分层抽：每种方法按比例分配，如果有模糊匹配，至少抽 15 个。你逐个判断对错。
  - 摘要里报告两个准确率：按组合计算的，以及按行数加权的。都附 95% 置信区间（Wilson 方法）。
  - needs_review 的组合由你全部过一遍，但不计入准确率。另外单独报告它们的数量和比例。
- 这两个数字（自动接受的比例、抽样准确率）可以直接写进方法章节。

---

## 8. 实施顺序

1. 写 stage2_work_alignment.py 和解析函数的单元测试，测试不过就停。
2. 在 MAESTRO 上跑一次，写出第 6 节的文件和摘要，然后停下来给你看数字。
3. 你核对队列和 100 个抽样，把决定写进 overrides/work_overrides.csv。
4. 重跑，得出最终的准确率。
5. 再写 IMSLP 和 GiantMIDI 的作品层计划。IMSLP 先用 URL 精确连接（2,891 行，5.33%），剩下的走第 5 节的规则。

---

## 9. 需要你拍板的问题（每个都附我的建议）

1. **匹配单位**：按（作曲家, canonical_title）去重后的组合来匹配，再连回 1,276 行。
   - 建议：是。同一首被多位选手演奏，标题相同时结果应当相同，这样也只需要核对一次。
2. **合集里的单曲算哪一层**：例如 "19 Hungarian Rhapsodies" 里的 No. 2、"24 Preludes, Op. 28" 里的一首。
   - 建议：mb_work 记那一首（部分），mb_parent_work 记合集。
   - 奏鸣曲整首记整首；单个乐章记乐章，上级记奏鸣曲。这和你说的"sonata 不管几个乐章都算一首"一致：分析时按 mb_top_work 或 mb_parent_work 汇总就行。
3. **改编行找不到改编版作品时，是否退回原作**：
   - 建议：退回原作，标 is_arrangement = yes、match_method = original_work_of_arrangement，并进人工核对。
   - 语料库层这两种情况都算"作曲家 = 原作者，改编者 = arranger"。
4. **基于他人主题的新作品，是否只在 composer_main 的作品里找**：
   - 建议：是，不退回主题来源作曲家。找不到就进人工核对。
5. **orchestrator（164）要不要加进候选池**：
   - 建议：不加，因为 MAESTRO 全是钢琴曲。但在摘要里统计有多少组合因此没找到，作为参考。
6. **模糊兜底的阈值**：
   - 建议：先用"第一名 ≥ 90、比第二名高出 ≥ 8"跑一遍，看分数分布和阈值附近的例子，再由你定最终值。
7. **同名重复作品怎么选**：
   - 建议：按第 5 节第 A 步的顺序（粒度 → comment 是否为空 → 是否挂在 parts 结构里 → 录音数）。仍然并列就进人工核对，不硬选。
8. **作品层 overrides 的文件名和列**：
   - 建议：overrides/work_overrides.csv，列和 decision 见第 6 节。
9. **验收抽样**：
   - 建议：抽 100 个自动接受的组合，而不是 100 行。按 match_method 分层，同时报告按组合和按行加权的准确率。
10. **缩写和错拼的标题**（"Rem. of Don Juan"、"IsoldasLiebestod"、"Flight of B.B."）：
    - 建议：不建手写的同义词词典，让它们走模糊匹配或进人工核对，由你用 work_overrides 决定。

---

## 附录 A：parts 方向的只读查询

```sql
-- 例 1：Chopin 作曲的、名字含 "op. 35" 的作品（作曲家 gid 取自 out/composer_map_maestro.csv）
SELECT DISTINCT w.id, w.gid, w.name
FROM musicbrainz.work w
JOIN musicbrainz.l_artist_work law ON law.entity1 = w.id
JOIN musicbrainz.link l ON l.id = law.link
JOIN musicbrainz.artist a ON a.id = law.entity0
WHERE l.link_type = 168 AND a.gid = '09ff1fe8-d61c-4b98-bb82-18487c74d7b7' AND w.name ILIKE '%op. 35%';

-- 这些作品出现在哪些 parts（281）关系里，两端各是谁
SELECT w0.name AS entity0_name, w1.name AS entity1_name, x.link_order
FROM musicbrainz.l_work_work x
JOIN musicbrainz.link l ON l.id = x.link
JOIN musicbrainz.work w0 ON w0.id = x.entity0
JOIN musicbrainz.work w1 ON w1.id = x.entity1
WHERE l.link_type = 281 AND (x.entity0 = ANY(:ids) OR x.entity1 = ANY(:ids))
ORDER BY w0.name, x.link_order;
```

例 2（Schubert）把作曲家换成 Schubert，把名字条件换成 `ILIKE '%D. 664%'`，其余相同。

## 附录 B：其他只读查询的要点

- 候选池大小：l_artist_work 中 link_type IN (168, 293, 282)，作曲家为 44 位 MAESTRO 作曲家，按 link_type 统计 count(DISTINCT entity1)。
- 部分和整体的数量：在 composer 作品里，统计"作为 281 的 entity1 出现过"和"作为 entity0 出现过"的作品各有多少。
- 重复作品：comment，以及 l_recording_work 里 entity1 = 作品 id 的条数。
- 属性：work_attribute_type 里名字不以 "ID" 结尾的类型，只有 Key 和几种非西方音乐的属性，没有作品目录号。
