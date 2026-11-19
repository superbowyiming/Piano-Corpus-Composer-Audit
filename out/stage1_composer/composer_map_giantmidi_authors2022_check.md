# 阶段 1：GiantMIDI 作者候选表（2022）的作曲家配对，自检和分母

**服务于用途 A（语料库偏差分析）。**

- 脚本：stage1_giantmidi_authors.py，SHA-256 前 8 位 **bd3ec1ed**；运行时间 2026-11-18 17:34。
- 配对规则：从 stage1_composer_alignment.py 导入 resolve、apply_flags、apply_person_override、result_row，一行没改；来源名用 GiantMIDI，所以规则和复现表完全相同。
- 输入：作者候选表 144,079 行、18,067 个 key。读表的方式和阶段 1 读复现表相同。
- 输出：out/stage1_composer/composer_map_giantmidi_authors2022.csv，18,067 行，列和 composer_map_giantmidi.csv 相同。
- 人工决定：overrides/composer_overrides.csv 共 28 条，source 是 GiantMIDI 的 **0** 条（现有的 28 条都是 MAESTRO 的 set_roles），作用到作者候选表的 **0** 个 key。

## 1. 自检：和 composer_map_giantmidi.csv 比

读代码确定 [已核对]：一个 key 的结果只取决于 key 本身（resolve 查 MB 索引）和这个 key 的 src_birth、src_death（apply_flags 的年份冲突和 alias 核实）。规则不看同一来源里的其他 key，所以"因为别的 key 而结果不同"这一类是 0。比较的是除 n_rows、src_birth、src_death 以外的全部 27 列（n_rows 两张表本来就不同）。

| 类别 | key 数 | 结果 |
|---|---|---|
| 两张表都有的 key | 16,525 |  |
| 其中输入完全相同（生卒年相同） | 14,865 | **全部相同**，不同的 0 个（有一个不同脚本就会停） |
| 其中输入不同（生卒年不同） | 1,660 | 结果相同 1,640 个，不同 20 个 |
| 因为规则看同一来源里的其他 key 而不同 | 0 | 代码里没有这种规则 |

生卒年不同的原因：

| 原因 | key 数 |
|---|---|
| 复现表没有年份，作者候选表有 | 1,035 |
| 作者候选表没有年份，复现表有 | 336 |
| 两边都有年份，但数值不同 | 289 |

生卒年不同、结果也不同的 20 个 key（其中配到的 mb_gid 相同的 20 个），怎么不同：

| 怎么不同（旧 → 新，旧指复现表） | key 数 |
|---|---|
| method sort_name → sort_name_year_conflict | 9 |
| usable_for_corpus yes → no；method alias → alias_unverified | 4 |
| usable_for_corpus no → yes；method alias_unverified → alias | 3 |
| method alias_unverified_year_conflict → alias_unverified | 2 |
| 只有 alias_check 不同：unverified_no_src_years → unverified_conflict | 1 |
| method sort_name_year_conflict → sort_name | 1 |

## 2. 分母为什么比文件行数少

CLAUDE.md 第 8.7 节第 4 条：非人名排除，被排除的不计入覆盖率分母。代码是 stage1_composer_alignment.py 的 is_excluded：名字（不分大小写）等于 Anonymous、Various、Traditional，或以 " - Pseudonym" 结尾，或以 "Folk Songs," 开头。[已核对：读代码]

| 来源 | 文件行数 | 排除的 key | 排除的行 | 分母（行） |
|---|---|---|---|---|
| IMSLP（imslp_piano_solo.csv） | 54,203 | 7 | 378 | 53,825 |
| 复现表（raw/full_music_pieces.tsv） | 213,556 | 41 | 942 | 212,614 |
| 作者候选表（2022） | 144,079 | 35 | 587 | 143,492 |

作者候选表被排除的 key：Folk Songs, Azerbaijani（273 行）；Folk Songs, German（94 行）；Folk Songs, French（38 行）；Folk Songs, Turkish（23 行）；Folk Songs, American（20 行）；Folk Songs, Scottish（18 行）；Folk Songs, Polish（17 行）；Folk Songs, Russian（10 行）；Folk Songs, Japanese（9 行）；Folk Songs, Finnish（9 行）；Folk Songs, Norwegian（8 行）；Folk Songs, Spanish（7 行）；Folk Songs, Swedish（7 行）；Folk Songs, Dutch（7 行）；Folk Songs, Czech（6 行）；Folk Songs, Greek（6 行）；Folk Songs, Hungarian（4 行）；Folk Songs, Romanian（4 行）；Folk Songs, Armenian（3 行）；Folk Songs, Danish（3 行）；Folk Songs, Canadian（2 行）；Folk Songs, Chinese（2 行）；Folk Songs, Mexican（2 行）；Folk Songs, Jewish（2 行）；Folk Songs, Austrian（2 行）；Folk Songs, Creole（2 行）；Folk Songs, Georgian（1 行）；Folk Songs, Costa Rican（1 行）；Folk Songs, Malay（1 行）；Folk Songs, Luxembourgish（1 行）；Folk Songs, Bulgarian（1 行）；Folk Songs, Latvian（1 行）；Folk Songs, Serbian（1 行）；Folk Songs, Lemko（1 行）；Folk Songs, Swiss（1 行）。

## 3. 结果概况

- usable_for_corpus = yes：6,881 个 key、95,799 行。
- method 分布：unmatched 11,044，imslp_url 6,010，sort_name 768，alias_unverified 64，name 46，ambiguous_unresolved 42，excluded_non_person 35，alias 26，imslp_url_ambiguous 18，sort_name_year_conflict 13，alias_unverified_year_conflict 1。

