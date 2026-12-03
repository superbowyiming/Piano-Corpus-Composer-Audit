给别人看的英文结果表见 results/README.md

# 报告用表索引（会议报告）

**服务于用途 A（会议报告的语料库偏差分析）。** 这份索引只列文件、抄数字：没有改任何文件，没有联网，数字都照各报告原文抄（注明出自哪一节），没有重算，也没有重新舍入。

- 生成时间：2026-11-23 00:10（本机时间，+13:00）。这份文件是 Claude 手写的，没有生成它的脚本。
- 用法：在 VS Code 里打开本文件，按 Ctrl+Shift+V 打开预览，点链接就跳到文件；或者在编辑器里按住 Ctrl 点链接。
- 链接都是相对于本文件（out/bias_chapter/）的相对路径，写完后逐条检查过，每个链接指向的文件都存在。
- 指纹：SHA-256 前 8 位，2026-11-23 算的。"和 CLAUDE.md 一致"指 CLAUDE.md 里记的指纹和现在相同；"CLAUDE.md 没记过"指 CLAUDE.md、README.md、reorg_progress.md 都没记过这个文件的指纹，所以这次没法比对，这里记的是第一次。

## 名称和来源

四个名单（固定名称）：

- **IMSLP 钢琴曲表**：raw/imslp_piano_solo.csv。冻结的旧报告里叫"IMSLP"。
- **GiantMIDI 候选表（2026 年复现）**：raw/full_music_pieces.tsv。旧报告里也叫"复现表"或"GiantMIDI"。
- **GiantMIDI 作者作曲家表**：raw/composers_manually_checked.csv。作者论文称人工核对过；本项目没有核对过，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。冻结的旧报告里叫"GiantMIDI 作者人工核对的作曲家表"或"人工核对表"，文件名和报告字样都不改。
- **MAESTRO**：raw/maestro-v3.0.0.csv。

只作比较的两个：

- **GiantMIDI 作者候选表（2022 年仓库发布）**，下文简称 GiantMIDI 作者候选表（2022）。
- **GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）**。

国籍或年代来源（固定名称）：

- MB 国籍（nationality_approx）
- MB 出生年
- Wikidata 公民身份（P27）
- IMSLP 国籍分类
- IMSLP 时期分类

不同来源的标签不合并、不改名、不互相翻译。

## 总表：四个名单的覆盖率

分母是作曲家 key，去掉非人名。下表"报告没写百分比"指报告只写了人数，这里没有补算。

| 指标 | IMSLP 钢琴曲表 | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者作曲家表 | MAESTRO | 出处 |
|---|---|---|---|---|---|
| 分母 | 10,485 | 27,386 | 2,783 | 44 | [nationality_comparison_r3.md](nationality_comparison_r3.md) 第 2 节 |
| MB 配上率（usable） | 3,066/10,485（29.24%） | 8,112/27,386（29.62%） | 1,625（报告没写百分比） | 44/44（100.00%） | IMSLP、GiantMIDI 候选表、MAESTRO：[composer_master_report.md](../stage3_composer_r3/composer_master_report.md) 第 6 节；GiantMIDI 作者作曲家表：[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 7.1 节 |
| MB 国籍覆盖率 | 2,830（26.99%） | 7,454（27.22%） | 1,557（55.95%） | 44（100.00%） | [nationality_comparison_r3.md](nationality_comparison_r3.md) 第 7.1 节 |
| MB 出生年覆盖率 | 2,900（报告没写百分比） | 7,330（报告没写百分比） | 1,589（报告没写百分比） | 44（报告没写百分比） | [era_comparison.md](era_comparison.md) 第 2 节 |
| 加上 Wikidata 公民身份后（MB 国籍或 Wikidata 公民身份） | 3,858（36.80%） | 10,291（37.58%） | 没算过 | 没算过 | [imslp_nationality_probe.md](imslp_nationality_probe.md) D 节 |
| IMSLP 国籍分类覆盖率 | 8,300（79.16%） | 21,554（78.70%） | 2,489（89.44%） | 44（100.00%） | [imslp_nationality_full.md](imslp_nationality_full.md) D 节 |
| 三个国籍来源至少一个有 | 8,372（79.85%） | 21,907（79.99%） | 没算过 | 没算过 | [imslp_nationality_probe.md](imslp_nationality_probe.md) D 节 |

读这张表的注意：

- **没配上 MB 的比例：** [nationality_comparison_r3.md](nationality_comparison_r3.md) 第 2 节写的是 IMSLP 7,419（70.76%）、MAESTRO 0（0.00%）、GiantMIDI 候选表 19,274（70.38%）、GiantMIDI 作者作曲家表 1,158（41.61%）。
- **配上了但 MB 没有出生年：** [era_comparison.md](era_comparison.md) 第 1 节写的是 166（1.58%）、0（0.00%）、782（2.86%）、36（1.29%）。
- **Wikidata 那一行的口径：** 取自 imslp_nationality_probe.md，是重新冻结（2026-11-21）后的口径。[wikidata_probe.md](wikidata_probe.md) 第 3 节的 3,859（36.80%）、10,293（37.58%）是 2026-11-21 那 10 行 reject 之前的口径。
- **IMSLP 国籍分类的对上办法因名单而异：** IMSLP 钢琴曲表和 GiantMIDI 候选表是逐字对 IMSLP key；GiantMIDI 作者作曲家表先逐字对 key，再经 MB 作曲家的 IMSLP 链接；MAESTRO 只经 MB 作曲家的 IMSLP 链接（[imslp_nationality_full.md](imslp_nationality_full.md) C 节）。
- **试探数字：** IMSLP 国籍分类和三个国籍来源这两行出自试探。用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（CLAUDE.md 第 0 节）。用户 2026-11-23 另决定："三个国籍来源至少一个有"那一行不算和 MB 国籍合并：它只数至少有一个来源带标签的人，各来源的标签没有合并；只能作覆盖率报，不能用来做国籍分布。

## (1) 主线，已冻结：报告数字用这些

### [composer_master.csv](../stage3_composer_r3/composer_master.csv)

- **是什么：** 作曲家总表，一个 MB 作曲家一行。
- **名单：** IMSLP 钢琴曲表、MAESTRO、GiantMIDI 候选表（2026 年复现）。GiantMIDI 作者作曲家表不在总表里。
- **国籍或年代来源：** MB 国籍（nationality_approx）、MB 生卒年。GiantMIDI 候选表自带的国籍和生卒年原样放在带来源后缀的列里，只作对比。
- **配对方式：** IMSLP 和 GiantMIDI 候选表用 r3 对照表套用复核修正表；MAESTRO 用现有对照表；只用 usable 的配对。
- **关键数字：**
  - 作曲家 8,288 位，其中在 IMSLP 3,065、在 MAESTRO 44、在 GiantMIDI 8,110（[composer_master_report.md](../stage3_composer_r3/composer_master_report.md) 第 2 节）。
  - nationality_approx 有值的作曲家 7,594（91.63%）（同上，第 2 节）。
- **状态：** 冻结。
- **指纹：** acaf0568，和 CLAUDE.md 一致。

### [composer_master_report.md](../stage3_composer_r3/composer_master_report.md)

- **是什么：** 总表的报告：自检、复核修正表、覆盖率、新旧总表比较、没进总表的原因。
- **名单：** 同总表。
- **国籍或年代来源：** MB 国籍（nationality_approx）。
- **配对方式：** 同总表。
- **关键数字：**
  - usable 的 key：IMSLP 3,066/10,485（29.24%）、MAESTRO 44/44（100.00%）、GiantMIDI 8,112/27,386（29.62%）（第 6 节）。
  - 有 nationality_approx 的行：IMSLP 25,711/53,825（47.77%）、GiantMIDI 123,358/212,614（58.02%）（第 6 节）。
  - 和上一版 r3 总表比去掉 7 位（第 4.1 节）。
- **状态：** 冻结。
- **指纹：** 9595cdd6，和 CLAUDE.md 一致。

### [composer_not_in_master.csv](../stage3_composer_r3/composer_not_in_master.csv)

- **是什么：** 没进总表的 key，每个来源 key 一行，带原因。
- **名单：** IMSLP 钢琴曲表、MAESTRO、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** 不适用。
- **配对方式：** 同总表。
- **关键数字（[composer_master_report.md](../stage3_composer_r3/composer_master_report.md) 第 7 节，取"旧 → 新"里新的一边）：**
  - no_artist：IMSLP 6,851 个、25,020 行；GiantMIDI 17,110 个、74,783 行。
  - r3_review_reject：IMSLP 38 个、124 行；GiantMIDI 80 个、351 行。
- **状态：** 冻结。
- **指纹：** 428ffa5f，和 CLAUDE.md 一致。

### [nationality_comparison_r3.md](nationality_comparison_r3.md)

- **是什么：** 论文用的国籍对比表（主表、只算有国籍的表、按行数的副表、作者自己写的国籍、重叠、不一致的分类）。
- **名单：** 四个名单。报告里叫 IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者人工核对的作曲家表。
- **国籍或年代来源：** MB 国籍（nationality_approx）。第 4 节另列 GiantMIDI 作者标注的国籍。
- **配对方式：** r3 对照表套用复核修正表，MAESTRO 用现有对照表。GiantMIDI 作者作曲家表用它自己的名字和生卒年直接对齐，不借别的表。
- **关键数字：**
  - 有国籍的作曲家：IMSLP 2,830（26.99%）、MAESTRO 44（100.00%）、GiantMIDI 候选表 7,454（27.22%）、GiantMIDI 作者作曲家表 1,557（55.95%）（第 7.1 节）。
  - 没配上 MB：7,419（70.76%）、0（0.00%）、19,274（70.38%）、1,158（41.61%）（第 2 节）。
  - GiantMIDI 作者作曲家表和 MB 国籍：一致 1,329、不一致 130，一致的比例 91.09%（第 7.4 节）。
- **状态：** 冻结。
- **指纹：** ae9da0e7，和 CLAUDE.md 一致。

### [era_comparison.md](era_comparison.md)

- **是什么：** 年代对比表，按出生年 50 年一组。
- **名单：** 四个名单（名称同国籍对比表）。
- **国籍或年代来源：** MB 出生年。第 3 节是来源自己的出生年（参考）；第 4 节是 IMSLP 最早作品年份，不是出生年。
- **配对方式：** 同国籍对比表。
- **关键数字：**
  - 有 MB 出生年的作曲家：IMSLP 2,900、MAESTRO 44、GiantMIDI 候选表 7,330、GiantMIDI 作者作曲家表 1,589（第 2 节）。
  - 1850-1899 年出生的，占有 MB 出生年的作曲家：50.59%、27.27%、39.14%、47.77%（第 2 节）。
  - IMSLP 只有 1 行的作曲家配上 1,030（19.26%），100 行以上的配上 25（67.57%）（第 7.1 节）。
- **状态：** 冻结。
- **指纹：** 81199dc0，和 CLAUDE.md 一致。

### [stage1_r3_review.csv](../../validation/stage1_r3_review.csv)

- **是什么：** 复核修正表，是 r3 对照表验收时和验收之后的人工决定（reject、accept），读对照表时套用。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表。
- **国籍或年代来源：** 不适用（配对决定）。
- **配对方式：** 不适用。
- **关键数字：**
  - 121 行（[composer_master_report.md](../stage3_composer_r3/composer_master_report.md) 第 1 节）。
  - 其中 GiantMIDI 作者作曲家表只有 1 行：Nils Larsen reject（[nationality_comparison_r3.md](nationality_comparison_r3.md) 开头）。
  - r3_review_reject：IMSLP 38 个、GiantMIDI 80 个（[composer_master_report.md](../stage3_composer_r3/composer_master_report.md) 第 7 节）。
- **状态：** 冻结。
- **指纹：** 076255a0，和 CLAUDE.md 一致。

### [manual_checked_vs_mb_review_r3.csv](../../validation/manual_checked_vs_mb_review_r3.csv)

- **是什么：** GiantMIDI 作者作曲家表和 MB 国籍不一致的 130 位的分类表（新分类表）。
- **名单：** GiantMIDI 作者作曲家表。
- **国籍或年代来源：** GiantMIDI 作者标注的国籍，对 MB 国籍（nationality_approx）。
- **配对方式：** 直接对齐（同国籍对比表）。
- **来历：** 聊天里的 Claude 起草，没有逐个查证（[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 6 节）。
- **关键数字（[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 6.1 节）：**
  - 错误 19（confidence 高 10、中 9）。
  - 移民或出生地 70；历史疆域 31。
  - 可能不是同一个人 2；存疑 8。
- **状态：** 冻结。
- **指纹：** 72a9d82d，和 CLAUDE.md 一致。

### [composer_map_imslp_r3.csv](../stage1_composer/composer_map_imslp_r3.csv)

- **是什么：** IMSLP 钢琴曲表的 r3 对照表，一个 key 一行。文件本身没改，读的时候经 stage1_r3_review.py 的 load_reviewed_map 套用复核修正表。
- **名单：** IMSLP 钢琴曲表。
- **国籍或年代来源：** MB 生卒年（对照表里的 MB 列）。
- **配对方式：** 阶段 1 的规则（imslp_url、sort_name、name、alias）加 r3 的两条规则。
- **关键数字：**
  - r3 新接受 196 个 key、1,025 行（[stage1_r3_report.md](../stage1_composer/stage1_r3_report.md) 第 2.1 节）。
  - 套用复核修正表后 usable 3,066（[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 7.1 节）。
- **状态：** 冻结。
- **指纹：** 9156533d，和 CLAUDE.md 一致。

### [composer_map_giantmidi_r3.csv](../stage1_composer/composer_map_giantmidi_r3.csv)

- **是什么：** GiantMIDI 候选表（2026 年复现）的 r3 对照表，读法同上。
- **名单：** GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** MB 生卒年；来源自带的生卒年。
- **配对方式：** 同上。
- **关键数字：**
  - r3 新接受 314 个 key、1,885 行（[stage1_r3_report.md](../stage1_composer/stage1_r3_report.md) 第 2.1 节）。
  - 套用复核修正表后 usable 8,112（[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 7.1 节）。
- **状态：** 冻结。
- **指纹：** f7c38c42，和 CLAUDE.md 一致。

### [composer_map_manual_checked_r3.csv](../stage1_composer/composer_map_manual_checked_r3.csv)

- **是什么：** GiantMIDI 作者作曲家表的 r3 对照表，用它自己的名字和生卒年直接对齐，读法同上。
- **名单：** GiantMIDI 作者作曲家表。
- **国籍或年代来源：** MB 生卒年；来源自带的生卒年。
- **配对方式：** 名字按最后一个词拆成"姓, 名"，用阶段 1 的规则加 r3 的两条规则。
- **关键数字：**
  - r3 新接受 51 位（[stage1_r3_report.md](../stage1_composer/stage1_r3_report.md) 第 2.1 节）。
  - 套用复核修正表后 usable 1,625（[nationality_comparison_r3.md](nationality_comparison_r3.md) 第 7.1 节）。
  - 名字栏写成 "British" 的 1 行是 unmatched（name_field_error）（同上，第 1 节）。
- **状态：** 冻结。
- **指纹：** 2506ccd9，和 CLAUDE.md 一致。

冻结的 4 个脚本（不是表，列在这里方便核对）：

| 脚本 | 指纹 |
|---|---|
| [stage1_r3_review.py](../../stage1_r3_review.py) | 36a2b040 |
| [stage3_composer_master_r3.py](../../stage3_composer_master_r3.py) | 54a06c2d |
| [bias_nationality_comparison_r3.py](../../bias_nationality_comparison_r3.py) | 2cb75fbd |
| [bias_era_comparison.py](../../bias_era_comparison.py) | 2e20a47d |

4 个都和 CLAUDE.md 一致。冻结副本在 archive/frozen_2026-11-21/。

## (2) 第二视角：IMSLP 国籍分类和时期分类

### [imslp_nationality_probe.md](imslp_nationality_probe.md)

- **是什么：** IMSLP 国籍分类试探：取 130 个 IMSLP 国籍分类，和 MB 国籍、Wikidata 公民身份交叉。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。报告里叫 IMSLP、复现表。
- **国籍或年代来源：** IMSLP 国籍分类、MB 国籍（nationality_approx）、Wikidata 公民身份（P27）。
- **配对方式：** 分类成员名逐字对 key。
- **关键数字：**
  - 有至少一个 IMSLP 国籍分类：8,300（79.16%）、21,554（78.70%）（C 节）。
  - 三边至少一边有：8,372（79.85%）、21,907（79.99%）（D 节）。
  - MB 和 Wikidata 都没有、只有 IMSLP 国籍分类：4,514（43.05%）、11,616（42.42%）（D 节）。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（CLAUDE.md 第 0 节）。
- **指纹：** 6063aada，和 CLAUDE.md 一致。

### [imslp_nationality_probe_sample.md](imslp_nationality_probe_sample.md)

- **是什么：** 上一份的抽查样本。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** IMSLP 国籍分类。
- **配对方式：** 同上。
- **关键数字（开头）：**
  - 范围是只有 IMSLP 国籍分类的 key：IMSLP 4,514 个、复现表 11,616 个。
  - random.Random(20261123) 各抽 30 个。
- **状态：** 试探。
- **指纹：** 259485c9，和 CLAUDE.md 一致。

### [imslp_nationality_full.md](imslp_nationality_full.md)

- **是什么：** IMSLP 试探第二步：四个名单的 IMSLP 国籍分类完整分布，加 IMSLP 时期分类。
- **名单：** 四个名单。
- **国籍或年代来源：** IMSLP 国籍分类、IMSLP 时期分类。MB 国籍和 Wikidata 公民身份只用来分组。
- **配对方式：** IMSLP 钢琴曲表和 GiantMIDI 候选表逐字对 IMSLP key；GiantMIDI 作者作曲家表先逐字对 key，再经 MB 作曲家的 IMSLP 链接；MAESTRO 经 MB 作曲家的 IMSLP 链接（C 节）。
- **关键数字：**
  - 有至少一个 IMSLP 国籍分类：8,300（79.16%）、21,554（78.70%）、2,489（89.44%）、44（100.00%）（D 节）。
  - IMSLP 时期分类正好 8 个子分类，有时期分类的不同的人 52,958 个（B 节）。
  - "只有 IMSLP 国籍分类"这一组里有 1945 年以前时期分类的：IMSLP 钢琴曲表 3,636（80.55%）、GiantMIDI 候选表 9,694（83.45%）（E.2 节）。
  - IMSLP 钢琴曲表带 Brazilian people 的 882 人里，People from the Early 20th century era 504（57.14%）（E.4 节）。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（CLAUDE.md 第 0 节）。
- **指纹：** fb65ef95，和 CLAUDE.md 一致。

## (3) 稳健性和准确率检验

### [wikidata_probe.md](wikidata_probe.md)

- **是什么：** Wikidata 公民身份试探：MB 没有国籍的作曲家，Wikidata 能补多少。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** Wikidata 公民身份（P27），对 MB 国籍（nationality_approx）。
- **配对方式：** P839（IMSLP ID）整理后逐字对 key，对不上的不按名字猜。
- **关键数字：**
  - 补充组（MB 没有、Wikidata 有）：1,026 个 key（9.79%）、2,834 个 key（10.35%）（第 3 节）。
  - MB 或 Wikidata 至少一边有：3,859（36.80%）、10,293（37.58%）（第 3 节）。
- **口径：** 2026-11-21 那 10 行 reject 之前。按重新冻结后重算的数字写在 CLAUDE.md 第 0 节"Wikidata 试探"小节，报告没有重跑。
- **状态：** 试探。用户的决定：Wikidata 只作稳健性检验写进论文，不并进国籍对比（CLAUDE.md 第 0 节）。
- **指纹：** 6e1d9e7f，和 CLAUDE.md 一致。

### [wikidata_probe_sample.md](wikidata_probe_sample.md)

- **是什么：** Wikidata 补充组的抽查样本。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** Wikidata 公民身份（P27）。
- **配对方式：** 同上。
- **关键数字（[wikidata_probe.md](wikidata_probe.md) 第 5 节）：**
  - random.Random(20261122)，IMSLP 30 个、复现表 30 个。
  - 涉及 60 个 Wikidata 条目。
- **状态：** 试探。
- **指纹：** b7984e31，和 CLAUDE.md 一致。

### [wikidata_birthcheck.md](wikidata_birthcheck.md)

- **是什么：** 用 Wikidata 出生年核对 MB 配对准不准。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** MB 出生年，对 Wikidata 出生年（P569）。
- **配对方式：** 同 Wikidata 试探。method 是 imslp_url 的配对，两边都用 IMSLP 页作键，一致不算独立旁证（第 1 节）。
- **关键数字：**
  - 能比较的配对里出生年相同：IMSLP 2,365（97.21%）、GiantMIDI 候选表 5,704（95.38%）（第 1 节）。
  - 差 10 年以上：7（0.29%）、32（0.54%）（第 1 节）。
  - 复核修正表 reject 的配对里能比较的：IMSLP 7 个全部差 10 年以上，GiantMIDI 候选表 12 个里 11 个（第 2 节）。
- **口径：** 2026-11-21 那 10 行 reject 之前（那 10 行就是从第 3.1 节查出来的）。重算的数字在 CLAUDE.md 第 0 节，报告没有重跑。
- **状态：** 记录。
- **指纹：** 1f3521da，和 CLAUDE.md 一致。

### [nationality_accuracy_sample.md](nationality_accuracy_sample.md)

- **是什么：** 国籍来源准确度抽样的证据表，只整理证据，判断栏空白。
- **名单：** IMSLP 钢琴曲表。
- **国籍或年代来源：** MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类，各占一列。
- **配对方式：** 经 MB 配对、P839 逐字对 key、IMSLP 分类逐字对 key（第 0 节）。
- **关键数字（第 1 节）：**
  - 样本 1：三个国籍来源都有的 2,234 人里抽 30。
  - 样本 2：只有 IMSLP 国籍分类的 4,514 人里抽 30。
  - random.Random(20261124)。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准；须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认（CLAUDE.md 第 0 节）。
- **指纹：** 0c46cc6b，和 CLAUDE.md 一致。

### [nationality_accuracy_judgments.csv](../../validation/nationality_accuracy_judgments.csv)

- **是什么：** 上面 60 个样本的判断表。判断人是聊天里的 Claude，用户没有逐条确认。
- **名单：** IMSLP 钢琴曲表。
- **国籍或年代来源：** 同上，三个国籍来源各判断一次。
- **配对方式：** 同上。
- **关键数字（这张表没有报告；出处是 [CLAUDE.md](../../CLAUDE.md) 第 0 节"准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布"小节）：**
  - 样本 1：MB 国籍判断 符合 30；Wikidata 公民身份判断 符合 27、标准不同 2、判断不了 1；IMSLP 国籍分类判断 符合 30。
  - 样本 2：IMSLP 国籍分类判断 符合 27、判断不了 2、标准不同 1。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准；须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认（CLAUDE.md 第 0 节）。
- **指纹：** 9629124e，和 CLAUDE.md 一致。

## (4) GiantMIDI 和 IMSLP 快照

### [imslp_nationality_2022.md](imslp_nationality_2022.md)

- **是什么：** GiantMIDI 作者候选表（2022）在 IMSLP 国籍分类下的分布，和其他名单比较。
- **名单：** GiantMIDI 作者候选表（2022），加四个名单作比较。
- **国籍或年代来源：** IMSLP 国籍分类、IMSLP 时期分类。
- **配对方式：** 逐字对 IMSLP key；GiantMIDI 作者作曲家表、MAESTRO 同第二步。
- **关键数字：**
  - GiantMIDI 作者候选表（2022）18,032 位，有至少一个 IMSLP 国籍分类 14,836（82.28%）（第 2 节）。
  - Brazilian people 按 (b) 占有分类者：IMSLP 钢琴曲表 10.51%、GiantMIDI 候选表（2026 年复现）5.01%、GiantMIDI 作者候选表（2022）1.25%、GiantMIDI 作者作曲家表 1.31%、MAESTRO 0.00%（第 3.2 节）。
  - GiantMIDI 候选表（2026 年复现）带 Brazilian people 的 1,095 人里，不在 GiantMIDI 作者候选表（2022）里的 907（82.83%）（第 4 节）。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（CLAUDE.md 第 0 节）。
- **指纹：** deb35b66，和 CLAUDE.md 一致。

### [imslp_page_dates.md](imslp_page_dates.md)

- **是什么：** IMSLP 作曲家页的创建时间，用来核实"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的"这个推测。
- **名单：** GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者候选表（2022）。
- **国籍或年代来源：** IMSLP 国籍分类（Brazilian people），加页面创建时间。
- **配对方式：** 逐字对 key。
- **关键数字：**
  - GiantMIDI 候选表（2026 年复现）27,386 位里，不在 GiantMIDI 作者候选表（2022）里的 10,893（39.78%）（B 节）。
  - 在阈值日 2021-11-02 以前创建的：新增组 36/40、对照组 40/40（D.2 节）。
  - 新增组最早 2020-04-11T18:28:39Z，对照组最晚 2020-01-26T13:15:17Z（D.3 节）。
- **补充：** arXiv 2010.07061 那段补充写在 CLAUDE.md 第 0 节，没有写进报告。
- **状态：** 试探。用户 2026-11-23 决定：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并（CLAUDE.md 第 0 节）。
- **指纹：** 6d809fc4，和 CLAUDE.md 一致。

### [giantmidi_corpus.md](giantmidi_corpus.md)

- **是什么：** GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）的重建检查。
- **名单：** GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）、GiantMIDI 作者候选表（2022）、GiantMIDI 作者作曲家表。
- **国籍或年代来源：** 不适用（第 7 节涉及表里自带的国籍）。
- **配对方式：** 按作者代码的规则选曲。
- **关键数字（第 3 节）：**
  - 按规则重建 10,855 首、2,786 位，和仓库 README 相同。
  - arXiv 第一版摘要写 10,854 首。
- **状态：** 记录（2026-11-18 起只作参考，不作为论文数字的来源）。
- **指纹：** 8f7d0737，CLAUDE.md 没记过。

### [data_provenance.md](data_provenance.md)

- **是什么：** 原始数据表的来历检查（GiantMIDI 和 IMSLP 两个外部文件夹）。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者候选表（2022）、GiantMIDI 作者作曲家表（报告里用旧叫法：作者候选表、复现表、人工核对表）。
- **国籍或年代来源：** GiantMIDI 两张候选表和 GiantMIDI 作者作曲家表自带的国籍、生卒年，对 MB。
- **配对方式：** 第 5.1 节。
- **关键数字（第 7 节）：**
  - 标题命中非钢琴关键词的：作者候选表 17.62%、复现表 14.74%、imslp_piano_solo.csv 1.24%（粗略证据）。
  - 作者候选表标错的 32 位里，GiantMIDI 作者作曲家表能一对一连上 17 位，改对了 8 位，仍是 British 的 9 位。
- **状态：** 记录。
- **指纹：** 18a45014，CLAUDE.md 没记过。

## (5) 试探：数字不进报告

### [authority_probe.md](authority_probe.md)

- **是什么：** 无国籍组的其他国籍来源试探，按名字查候选，只列不判断。
- **名单：** IMSLP 钢琴曲表的无国籍组（MB 国籍、Wikidata 公民身份、IMSLP 国籍分类都没有）。
- **国籍或年代来源：** IMSLP 作曲家页、lobid-gnd（GND）、VIAF、Wikidata。
- **配对方式：** 按名字查候选，没有判断是不是同一个人。
- **关键数字：**
  - 无国籍组 2,113 个（20.15%）（B 节）。
  - 抽 50 人：IMSLP 页带国家或国籍字段的 0、页上写了生卒的 17；lobid-gnd 有候选 27、候选带国家字段 26（E 节）。
  - VIAF 只查了 1 人，Wikidata 只查了 15 人（E 节）。
- **状态：** 试探。用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明（CLAUDE.md 第 0 节）。
- **指纹：** 7ce6e0c1，和 CLAUDE.md 一致。

### [authority_links.md](authority_links.md)

- **是什么：** 跟着 IMSLP 作曲家页自己挂的规范档链接取记录，不按名字查，只列不判断。
- **名单：** 上一份 50 个样本里页面有链接的 18 人（IMSLP 钢琴曲表）。
- **国籍或年代来源：** VIAF nationalityOfEntity、id.loc.gov、Wikidata 公民身份（P27）、RISM Online。
- **配对方式：** 按链接里的编号取，Wikidata 按 P214。
- **关键数字（第 3 节）：**
  - VIAF 取到 14 人，带 nationalityOfEntity 的 6 人。
  - id.loc.gov 取到 5 人，带国家或地点字段 0；Wikidata 取到 2 人，带 P27 的 0；RISM 取到 5 人，带地点字段 1。
  - 18 人里至少一个来源带国籍或国家字段：6 人。
- **状态：** 试探。用户 2026-11-23 决定：数字不进会议报告，报告里只用一句话说明（CLAUDE.md 第 0 节）。
- **指纹：** 9f6c9dc5，和 CLAUDE.md 一致。

## (6) 方法和复核记录：写方法那页用

### [stage1_r3_report.md](../stage1_composer/stage1_r3_report.md)

- **是什么：** 阶段 1 修订 r3 的验收材料：规则、4 处改动、新接受的数量、覆盖率、新抽样。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表。
- **国籍或年代来源：** MB 生卒年、来源年份（用于年份核对）。
- **配对方式：** 阶段 1 规则加 r3 的两条规则（规则一同名、规则二名字写法）。
- **关键数字：**
  - 新接受：IMSLP 196、GiantMIDI 候选表 314、GiantMIDI 作者作曲家表 51（第 2.1 节）。
  - 加上新规则后 usable：IMSLP 3,102（29.59%）、GiantMIDI 候选表 8,192（29.91%）、GiantMIDI 作者作曲家表 1,626（58.43%）（第 5 节；这是复核修正表之前的口径）。
- **状态：** 记录。
- **指纹：** bb2f5417，CLAUDE.md 没记过。

### [era_year_mismatch.md](era_year_mismatch.md)

- **是什么：** 年份对不上的配对清单，和各年代配上 MB 的比例。
- **名单：** 三个名单（IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表）。
- **国籍或年代来源：** MB 生卒年；来源出生年；IMSLP 最早作品年份。
- **配对方式：** r3 对照表套用复核修正表（当时的版本）。
- **关键数字（第 4 节）：**
  - GiantMIDI 候选表 98 位。
  - GiantMIDI 作者作曲家表 28 位。
  - IMSLP 17 位。
- **口径：** 2026-11-20 加 reject 之前。已审，结果是复核修正表加的 36 行 reject；报告没有重跑（CLAUDE.md 第 4 节）。
- **状态：** 记录。
- **指纹：** bc9a12b3，CLAUDE.md 没记过。

### [unverified_matches_sample.md](unverified_matches_sample.md)

- **是什么：** 无法核对年份的配对，人数和随机样本。
- **名单：** 三个名单（同上）。
- **国籍或年代来源：** MB 出生年、来源出生年、IMSLP 作品年份。
- **配对方式：** usable，method 不是 imslp_url 也不是 r3_review_accept。
- **关键数字（第 1 节）：**
  - 年份无法核对：IMSLP 285（35.01%）、GiantMIDI 候选表 1,144（50.55%）、GiantMIDI 作者作曲家表 27（13.37%）。
- **口径：** 最后一轮之前。已审，审查结果写在 CLAUDE.md 第 4 节。CLAUDE.md 写明不要重跑。
- **状态：** 记录。
- **指纹：** 12ab57bc，和 CLAUDE.md 一致。

### [risky_matches.md](risky_matches.md)

- **是什么：** 四类有风险的作曲家配对的完整清单。
- **名单：** 四个名单。
- **国籍或年代来源：** MB 国籍（nationality_approx）、MB 生卒年。
- **配对方式：** 同国籍对比 r3（当时的版本）。
- **关键数字（第 5 节）：**
  - 第一类 94 位、第二类 1 位、第三类 156 位、第四类 9 位。
  - 四类去重 248 位。
- **口径：** 最后一轮之前。已审，结果是复核修正表最后一轮加的 70 行（CLAUDE.md 第 4 节）。
- **状态：** 记录。
- **指纹：** 2314046b，和 CLAUDE.md 一致。

### [unmatched_audit.md](unmatched_audit.md)

- **是什么：** 没配上 MB 的作曲家的随机抽样检查，只找候选，不采用。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** 不适用。
- **配对方式：** 比阶段 1 宽松的找候选办法（第 2 节）。
- **关键数字：**
  - 没配上：IMSLP 7,579、GiantMIDI 候选表 19,508；其中 no_artist 90.79%、87.91%（第 1 节）。
  - 各抽 100 个：有候选的 78、73，候选名字完全相同的 9、14（第 3 节）。
- **口径：** 旧对照表（r2、r3 之前），和旧版 nationality_comparison.md 相同（第 1 节）。
- **状态：** 记录。
- **指纹：** a3b55c95，CLAUDE.md 没记过。

### [unmatched_audit_judgments.csv](../../validation/unmatched_audit_judgments.csv)

- **是什么：** 上一份 200 个样本的判断表（只列了是、很可能、可能、无法判断的 34 个）。判断人是聊天里的 Claude，没有逐个查证。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）。
- **国籍或年代来源：** 不适用。
- **配对方式：** 同上。
- **关键数字（这张表没有报告；出处是 [CLAUDE.md](../../CLAUDE.md) 第 4 节 validation/ 清单）：**
  - 是 12、很可能 5、可能 6、无法判断 11。
- **状态：** 记录。
- **指纹：** c0ecf5a2，CLAUDE.md 没记过。

### [unmatched_check.md](unmatched_check.md)

- **是什么：** 作曲家层的只读检查：没配上的作曲家里，有多少是拼写或规则太严造成的；配上的和没配上的国籍是否不同。
- **名单：** IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）（报告里叫 GiantMIDI）。
- **国籍或年代来源：** GiantMIDI 候选表自带的国籍（src_nationality），对 MB。
- **配对方式：** 阶段 1 的旧对照表。
- **关键数字（D 节）：**
  - 拼写和规则太严两类加起来，年份一致的最多：IMSLP 209 个、1,293 行（2.40%）；GiantMIDI 290 个、2,127 行（1.00%）。
  - GiantMIDI 的 src_nationality 和 MB 的国家，能比的 4,455 个作曲家里按 key 一致 88.17%（严格）到 88.62%（宽松）。
- **状态：** 记录。
- **指纹：** be1a2980，CLAUDE.md 没记过。

## 新语料库（2026-11-23）

### [new_corpora.md](new_corpora.md)

- **是什么：** 三个新语料库的盘点、作曲家清单、MB 对照建议、国籍表、年代表和覆盖率总表。脚本 bias_new_corpora.py，CSV 在 [new_corpora/](new_corpora/smd_composers.csv)（smd_composers.csv、maps_prefixes.csv、pbscr_composers.csv）。
- **名单：** SMD（raw/SMD_files.csv，用户手工整理，每行一个演奏文件）；MAPS（MUS 子集）（raw/maps_mus_pieces.csv，用户手工整理，每行一个录音）；PBSCR 元数据全集（raw/PBSCR_all_metadata.json，作者发布的原文件）。
- **国籍或年代来源：** MB 国籍（nationality_approx）、MB 出生年、IMSLP 国籍分类，PBSCR 另有 IMSLP 时期分类；分开出表，不合并。
- **配对方式：** SMD、MAPS 是 Claude 给的 MB 作曲家建议，**全部待核对**（MAPS 前缀是推测，bk、br 待核对，不算进表）；IMSLP 分类经 MB 作曲家的 IMSLP 链接。PBSCR 的 key 解码后逐字对；MB 国籍只用 r3 对照表（套用复核修正表）usable 的配对。
- **关键数字（报告"覆盖率总表"）：**
  - 分母：SMD 11 人、MAPS 18 人、PBSCR 3,726 人。
  - PBSCR：MB 配上 1,708（45.84%），MB 国籍 1,623（43.56%），IMSLP 国籍分类 3,114（83.57%）。
  - PBSCR 的 key 在 IMSLP 钢琴曲表 2,975（79.78%），在 GiantMIDI 候选表（2026 年复现）3,563（95.55%），两边都没对上 138（3.70%）（C.3 节）。
- **状态：** 试探（SMD、MAPS 的 MB 对照待核对）。
- **指纹：** 5465ee2b，CLAUDE.md 第 0 节记了。

### [new_corpora_step2.md](new_corpora_step2.md)

- **是什么：** 新语料库第二步：MAPS 的 bk、br 前缀核实和两对重复曲子；MAPS 表重出（去重后）；PBSCR 100 位作曲家名单的下载和三层比较（全集、100 位、9 位）。脚本 bias_new_corpora_step2.py，CSV 在 [new_corpora_step2/](new_corpora_step2/pbscr_layers.csv)。
- **名单：** MAPS（MUS 子集）；PBSCR 元数据全集、PBSCR 100 位作曲家名单（raw/pbscr/100_class_list.txt，作者仓库原文件）、PBSCR 9 位作曲家名单（论文正文）。
- **国籍或年代来源：** MB 国籍（nationality_approx）、MB 出生年、IMSLP 国籍分类、IMSLP 时期分类；分开出表，不合并。
- **配对方式：** 同上一份；9 位名单的名字到 key 是建议，待核对。
- **关键数字：**
  - MAPS：bk、br 的 MIDI 没有文字 meta 事件，piano-midi.de 拒绝请求（HTTP 418），维持待核对；chpn-p11 和 chpn-p11-format0、chpn-e01 和 chpn_op10_e01 判为同一首；去重后 18 人、150 首、249 行录音（B、C 节）。
  - PBSCR：100 位全部原样对上元数据 key；Haydn 在 9 位里但不在 100 位里；入选率全部 2.68%（E.2e 节）。
  - 拉美分类：全集至少带一个的 57 人（占有分类者 1.83%），Brazilian people 14 人；100 位里 1 人（E.3 节）。
- **状态：** 试探（MAPS、9 位名单的对照待核对）。
- **指纹：** 2d4ef46a，CLAUDE.md 第 0 节记了。

## 等用户确认或决定的事

下面是 [CLAUDE.md](../../CLAUDE.md) 里写着用户还没确认、还没决定或待用户决定的事项，照原文抄，附出处（节名）。每条后面写了 CLAUDE.md 别处有没有记下后来的结果，没有另加事项。

### CLAUDE.md 里没有记下后来结果的

1. **准确度判断表（validation/nationality_accuracy_judgments.csv）：** "**判断人是聊天里的 Claude，用户没有逐条确认。**"（第 0 节"准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布"小节；第 4 节 validation/ 清单也写了"判断人是聊天里的 Claude，用户没有逐条确认"）。用户 2026-11-23 同意用进会议报告（见第 3 条），仍没有逐条确认。
2. **旧分类表（validation/manual_checked_vs_mb_review.csv）：** "来历：聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。"（第 4 节 validation/ 清单）
   - 新分类表 manual_checked_vs_mb_review_r3.csv 里按字节照抄的就是这些行。
   - 同一节写新加的 4 行："新 4 行的 category、confidence、note 是聊天里的 Claude 判断，没有逐个查证"。
3. **试探的数字要不要进报告：已决定（2026-11-23）。** 原来第 0 节五个小节写着"数字暂时不进论文"或"数字暂时不进会议报告"（IMSLP 国籍分类试探；IMSLP 试探第二步；准确度判断表和 GiantMIDI 作者候选表（2022）；IMSLP 作曲家页的创建时间；无国籍组的其他国籍来源试探），"跟着 IMSLP 作曲家页自己挂的规范档链接取记录"小节也这样写。用户 2026-11-23 的决定（CLAUDE.md 第 0 节各小节已改）：
   - [imslp_nationality_probe.md](imslp_nationality_probe.md)、[imslp_nationality_full.md](imslp_nationality_full.md)、[imslp_nationality_2022.md](imslp_nationality_2022.md)、[imslp_page_dates.md](imslp_page_dates.md)：可以用进会议报告，须标明是 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并。
   - [authority_probe.md](authority_probe.md)、[authority_links.md](authority_links.md)：数字不进会议报告，报告里只用一句话说明（试过、收获很小）。
   - 同一批小节里的 [nationality_accuracy_sample.md](nationality_accuracy_sample.md) 和 validation/nationality_accuracy_judgments.csv：用户 2026-11-23 决定：可以用进会议报告，用一句话说明三个国籍来源在抽样里都标得准；须写明判断人是聊天里的 Claude，用户同意使用，没有逐条确认（CLAUDE.md 第 0 节）。
   - 措辞规则写进了 CLAUDE.md 第 5 节：讲 IMSLP 上有多少作曲家、作品时说"作曲家页""作品页"，不说"乐谱"。
4. **作曲家层复核队列：** "等用户做的事：1. 看 out/stage1_composer/composer_review_queue.csv，把决定写进 overrides/composer_overrides.csv。"（第 8.1 节）
   - 第 11 节写"作曲家层复核（随时可做）"。
5. **GiantMIDI 来历：** "用户记得作者回复说只提供了 dataset.py。仓库里有作者的表，两者怎么对上还没弄清。"（第 5 节 C"来历"）
6. **作品层候选范围（用途 B）：** "用哪些置信度的作曲家匹配来限定候选范围（例如 alias_unverified 要不要用），开工前先问用户。"（第 10 节"阶段 2：作品层对齐"）
7. **模糊匹配阈值（用途 B）：** "模糊兜底用"第一名 >= 90、比第二名高出 >= 8"。用户 2026-11-13 第二次表态：暂时保持这个值，最终值仍未定。"（第 10 节"阶段 2 的已定规则"第 6 条）
8. **留到以后的两件事（用途 B）：** "留到以后的两件事（用户 2026-11-16 记下，现在不做）"（第 10 节"阶段 2 的第四次修订规则"之后）：
   - MAESTRO 4 行作曲家标错；
   - 同一标题下几行是不同曲子，需要按行指定的办法。
9. **MAESTRO 第七次运行摘要的文字问题：** "摘要的已知文字问题（用户没有授权改，没有改）"（第 10 节"阶段 2 的 MAESTRO 第七次运行（现行）"）
10. **IMSLP 和 GiantMIDI 的作品层（用途 B）：** "IMSLP 和 GiantMIDI 的作品层要等 MAESTRO 验收后另写计划，先给用户计划，不要直接运行。"（第 11 节）
    - 第 1 节："IMSLP 有计划（out/stage2_work/stage2_imslp_plan.md），会议后执行；GiantMIDI 还没开始。"

### CLAUDE.md 写着待定、但别处已记下后来结果的（列出来方便核对）

| 原文和出处 | CLAUDE.md 里后来的结果 |
|---|---|
| r2 对照表"**这些新对照表还没有验收**"，以及 r2 报告第 6 节那 7 个"要不要收紧等用户决定"（第 4 节输出清单；第 11 节"阶段 1 修订 r2"） | 同处写"已被 r3 取代，只作比较"；第 11 节写用户 2026-11-19 决定年份用方案 A |
| Cziffra 'Flight of B.B.'："用户看过标题再决定，暂不写 set_roles"（第 7 节第二次修订快照） | 第 8.1 节：用户判断 composer_main = Nikolai Rimsky-Korsakov，arranger = György Cziffra |
| "arrangement" 不在词表里，"等用户决定"（第 10 节第二次修订规则第 12 条） | 第 17 条：第 12 条的词表加上 arrangement |
| 体裁检查"要不要补词表、再打开规则，等用户决定"（第 10 节第三次修订规则第 14 条） | 第 19、20 条（2026-11-16）：按"包含"比较、补词表、启用 |
| 阶段 2 计划第 9 节"等用户拍板的 10 个问题"（第 10 节） | "阶段 2 的已定规则（用户 2026-11-13 对 … 第 9 节的决定）" |
| Höller Georg / Karl 和 Legrant Guillaume / Johannes "可能是两个人配到同一个 MB 条目（Claude 的推测，没有查证），留给作曲家层复核"（第 10 节阶段 3 第 7 条） | 第 4 节：2026-11-20 最后一轮，Guillaume Legrant、Karl Höller 等 6 位"只去掉一个配错的 key" |
