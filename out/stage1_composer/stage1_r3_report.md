# 阶段 1 修订 r3：两条新规则改 4 处后的验收材料

**服务于用途 A（语料库偏差分析）。** 用户 2026-11-18 的原则：每个来源各自和 MB 对齐，用同一套规则函数，但分开跑、分开出对照表；来源之间只在各自配上 MB 之后，按 MB 的作曲家 ID 比较。不能用一个来源的表去帮另一个来源配对。

**这些新对照表还没有验收。** 阶段 3 和 out/bias_chapter/nationality_comparison.md 仍然用旧对照表。这份报告不判断新配对对不对，判断交给聊天里的 Claude 和用户。

用户 2026-11-19 的两个决定：年份用方案 A；缺年份的不放宽。r2 的脚本和输出都没有改，只作比较。

- 脚本：stage1_composer_alignment_r3.py（由 r2 脚本复制后改 4 处），SHA-256 前 8 位 **d72b5794**；运行时间 2026-11-19 16:33。
- 新对照表：out/stage1_composer/composer_map_imslp_r3.csv、composer_map_giantmidi_r3.csv、composer_map_manual_checked_r3.csv。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 已知答案的例子（不连数据库） | 33 条通过 |
| 用阶段 1 现有函数重算旧对照表的全部 key，method 和 gid 和旧表相同 | IMSLP 10,492 个；GiantMIDI 候选表（2026 年复现） 27,427 个 |
| 现在 usable 的 key，以及没有新接受的 key，全部列和旧对照表相同 | IMSLP 2,906 个 usable；GiantMIDI 候选表（2026 年复现） 7,878 个 usable |
| 判断表 34 行的序号、key、阶段 1 原因，和抽样报告的样本相同 | 相同；不在判断表的样本 166 个 |
| r2 脚本和 r2 报告是这次依据的版本 | 相同（3e5e57f0、6382d929） |
| r2 和 r3 都接受的 key，配到的 MB 作曲家和规则都相同 | 相同 |
| r2 接受、r3 不接受的 key，每一个都能用 4 处改动解释 | 20 个，都能解释 |
| r3 新接受的 key 没有和同来源另一个 key 配到同一位 MB 作曲家 | 没有 |

## 1. 规则和这次的 4 处改动

只处理现在 usable_for_corpus 不是 yes 的 key，排除非人名。比较都用阶段 1 的 normalize（去重音、不分大小写），比 MB 的 name、sort_name、alias。候选只算类型是 Person 或没标类型的 artist。

- **规则一：** 和来源名字完全相同的 artist 只有一位，而且年份核对通过。
- **规则二：** 下面三种写法各生成"名 姓"和"姓, 名"两种形式，全部写法对上的 artist 合起来只有一位，而且年份核对通过。写法不组合使用。
  - drop_middle：去掉中间名。第一个名本身是首字母的不用（"Bach, J. S." 不会变成 "J. Bach"）。
  - first_initial：第一个名写成首字母，其余照留。只用在至少有两个名的 key 上。
  - drop_prefix：去掉 abbe、dame、doctor、dr、father、fr、lady、lord、madame、mgr、miss、mlle、mme、monsignor、mr、mrs、ms、msgr、prof、professor、rev、revd、reverend、sir。
- 新接受的行：method 和 match_step 写 r2_rule1 或 r2_rule2，列名 r2_rule、r2_variant 也沿用 r2；confidence 写 low（还没验收），usable_for_corpus 写 yes；auto_method、auto_mb_gid、unmatched_reason 保留阶段 1 的结果。
- 人工核对表有 139 个名字拆不确定，不用规则二，名单和拆法见 out/stage1_composer/stage1_r2_report.md 第 7.1 节。

**和 r2 相比改了 4 处：**

1. **年份方案 A（复现表、人工核对表）：** 两边都要有出生年。任一边没有卒年时，出生年相差超过 10 年就不接受；两边都有卒年时仍用阶段 1 的 year_conflict（出生年和卒年都相差超过 10 年才算冲突）。
2. **规则二不再生成 drop_suffix 写法**，它也不参与"对上不止一位"的计数。
3. **IMSLP 加上限：** MB 有卒年时，最早的作品年份晚于 MB 卒年就不接受。下限不变：最早的作品年份不能早于 MB 出生年。
4. **同一位 MB 作曲家只给一个 key（三个来源都加）：** 新接受的 key 配到的 MB 作曲家，如果同一来源里另有 key 配到同一位（阶段 1 已经 usable 的，或这次新接受的），不接受。两个新 key 配到同一位时，两个都不接受，结果和处理顺序无关。

## 2. 新接受的数量和没接受的原因

### 2.1 新接受

| 来源 | 规则 | 新接受的 key | 行 |
|---|---|---|---|
| IMSLP | 规则一（同名，MB 名下没有作品也接受） | 166 | 867 |
| IMSLP | 规则二（名字写法） | 30 | 158 |
| IMSLP | 合计 | 196 | 1,025 |
| GiantMIDI 候选表（2026 年复现） | 规则一（同名，MB 名下没有作品也接受） | 275 | 1,490 |
| GiantMIDI 候选表（2026 年复现） | 规则二（名字写法） | 39 | 395 |
| GiantMIDI 候选表（2026 年复现） | 合计 | 314 | 1,885 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一（同名，MB 名下没有作品也接受） | 44 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二（名字写法） | 7 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 合计 | 51 | 不适用 |

两条规则都能接受的 key 记规则一：IMSLP 2 个；GiantMIDI 候选表（2026 年复现） 3 个；GiantMIDI 作者人工核对的作曲家表 0 个。

规则二按写法：

| 来源 | 写法 | key |
|---|---|---|
| IMSLP | 去掉中间名 | 30 |
| GiantMIDI 候选表（2026 年复现） | 去掉中间名 | 37 |
| GiantMIDI 候选表（2026 年复现） | 第一个名写成首字母 | 2 |
| GiantMIDI 作者人工核对的作曲家表 | 去掉中间名 | 7 |

### 2.2 每条规则的结果

分母是这个来源现在没配上的全部 key，两条规则各算一遍，所以规则二这一列也包括规则一已经接受的 key。被第 4 处改动挡下的 key，原来记"接受"的规则改记"MB 作曲家已被同来源另一个 key 使用"。

| 来源 | 规则 | 结果 | key | 行 |
|---|---|---|---|---|
| IMSLP | 规则一 | MB 没有同名的 Person 或没标类型的 artist | 6,944 | 25,339 |
| IMSLP | 规则一 | MB 没有出生年 | 261 | 1,067 |
| IMSLP | 规则一 | 接受 | 166 | 867 |
| IMSLP | 规则一 | 对上不止一位，不接受 | 107 | 348 |
| IMSLP | 规则一 | 这位作曲家的作品一个年份都解析不出 | 79 | 146 |
| IMSLP | 规则一 | 最早的作品年份早于 MB 出生年 | 18 | 71 |
| IMSLP | 规则一 | 最早的作品年份晚于 MB 卒年 | 4 | 18 |
| IMSLP | 规则一 | 合计 | 7,579 | 27,856 |
| IMSLP | 规则二 | 生成不出新写法 | 5,624 | 20,724 |
| IMSLP | 规则二 | 新写法在 MB 里没有对上 Person 或没标类型的 artist | 1,527 | 5,632 |
| IMSLP | 规则二 | 对上不止一位，不接受 | 168 | 584 |
| IMSLP | 规则二 | MB 没有出生年 | 131 | 506 |
| IMSLP | 规则二 | 名字拆不开 | 46 | 131 |
| IMSLP | 规则二 | 这位作曲家的作品一个年份都解析不出 | 35 | 79 |
| IMSLP | 规则二 | 接受 | 32 | 164 |
| IMSLP | 规则二 | 最早的作品年份早于 MB 出生年 | 11 | 21 |
| IMSLP | 规则二 | 最早的作品年份晚于 MB 卒年 | 5 | 15 |
| IMSLP | 规则二 | 合计 | 7,579 | 27,856 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | MB 没有同名的 Person 或没标类型的 artist | 17,315 | 75,751 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 来源没有出生年 | 1,463 | 7,314 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 对上不止一位，不接受 | 365 | 1,593 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 接受 | 275 | 1,490 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | MB 没有出生年 | 75 | 718 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 年份冲突（阶段 1 的规则） | 11 | 65 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 任一边没有卒年，出生年相差超过 10 年（方案 A） | 4 | 9 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 合计 | 19,508 | 86,940 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 生成不出新写法 | 14,568 | 64,421 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 新写法在 MB 里没有对上 Person 或没标类型的 artist | 3,946 | 17,062 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 来源没有出生年 | 485 | 2,445 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 对上不止一位，不接受 | 430 | 2,335 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 接受 | 42 | 401 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | MB 没有出生年 | 27 | 245 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 年份冲突（阶段 1 的规则） | 6 | 26 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 任一边没有卒年，出生年相差超过 10 年（方案 A） | 3 | 4 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | MB 作曲家已被同来源另一个 key 使用 | 1 | 1 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 合计 | 19,508 | 86,940 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | MB 没有同名的 Person 或没标类型的 artist | 1,084 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 接受 | 44 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | MB 没有出生年 | 35 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 来源没有出生年 | 33 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 对上不止一位，不接受 | 9 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 年份冲突（阶段 1 的规则） | 2 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 合计 | 1,207 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 生成不出新写法 | 877 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 新写法在 MB 里没有对上 Person 或没标类型的 artist | 212 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 人工核对表的名字拆不确定，不用规则二 | 59 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 对上不止一位，不接受 | 22 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | MB 没有出生年 | 19 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 接受 | 7 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 来源没有出生年 | 6 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 年份冲突（阶段 1 的规则） | 4 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 任一边没有卒年，出生年相差超过 10 年（方案 A） | 1 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 合计 | 1,207 | 不适用 |

### 2.3 对上不止一位的 key：候选有几位

| 来源 | 规则 | key | 2 位 | 3 位 | 4 到 5 位 | 6 到 10 位 | 11 位以上 | 最多 |
|---|---|---|---|---|---|---|---|---|
| IMSLP | 规则一 | 107 | 47 | 21 | 12 | 12 | 15 | 30 |
| IMSLP | 规则二 | 168 | 67 | 31 | 26 | 27 | 17 | 28 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 365 | 182 | 69 | 44 | 48 | 22 | 33 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 430 | 169 | 76 | 75 | 69 | 41 | 29 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 9 | 3 | 3 | 1 | 2 | 0 | 8 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 22 | 11 | 5 | 2 | 0 | 4 | 29 |

### 2.4 新接受的 key 和同来源另一个 key 配到同一位 MB 作曲家

共 0 个（第 4 处改动的结果，对不上脚本会停）。被挡下的 key 列在第 4 节。

## 3. 和判断表核对

判断表 validation/unmatched_audit_judgments.csv 是聊天里的 Claude 凭名字、生卒年和曲目知识写的，没有逐个查证。人工核对表不在抽样报告里，判断表没有它的样本，这一节不适用。

### 3.1 IMSLP

判断为"是、很可能"的 key：

| 序号 | key | 判断 | 判断表写的 MB 作曲家 | 规则 | 写法 | gid 和判断表 | 没配上的原因 |
|---|---|---|---|---|---|---|---|
| 5 | Girtain IV, Edgar | 很可能 | Edgar Girtain | 没配上 |  |  | 规则一：MB 没有同名的 Person 或没标类型的 artist；规则二：生成不出新写法 |
| 7 | Bainton, Edgar Leslie | 是 | Edgar Bainton（1880-1956，United Kingdom） | rule2 | drop_middle: Edgar Bainton | 相同 |  |
| 19 | Proksch, Josef | 是 | Josef Proksch（1794-1864，Czechia） | 没配上 |  |  | 规则一：这位作曲家的作品一个年份都解析不出；规则二：生成不出新写法 |
| 26 | Aerts, Felix | 是 | Félix Aerts（1827-1888，Belgium） | 没配上 |  |  | 规则一：这位作曲家的作品一个年份都解析不出；规则二：生成不出新写法 |
| 42 | Lautenschläger, Willy | 很可能 | Wilhelm August Lautenschläger（1880-1945，Germany），alias Willi | 没配上 |  |  | 规则一：MB 没有同名的 Person 或没标类型的 artist；规则二：生成不出新写法 |

配上且 gid 相同 **1** 个，配上但 gid 不同 **0** 个，没配上 **4** 个。

判断为"MB 里没有这个人"的 86 个 key 里，新规则配上了 **0** 个（这些可能是配错）：

（没有）

判断为"可能、无法判断"的 key 里，新规则配上了 **1** 个：

| 序号 | key | 判断 | 判断表写的 MB 作曲家 | 规则 | 配到的 MB 名字 | gid | gid 和判断表 |
|---|---|---|---|---|---|---|---|
| 68 | Muirhead, Ed | 可能 | Ed Muirhead（1976-，United Kingdom） | rule1 | Ed Muirhead | 3ac67e16-57c1-484b-bb5b-81678534d81f | 相同 |

### 3.2 GiantMIDI 候选表（2026 年复现）

判断为"是、很可能"的 key：

| 序号 | key | 判断 | 判断表写的 MB 作曲家 | 规则 | 写法 | gid 和判断表 | 没配上的原因 |
|---|---|---|---|---|---|---|---|
| 1 | Gastinel, Léon | 是 | Léon Gastinel（1823-1906，France） | rule1 | name+sort_name | 相同 |  |
| 4 | Bendix, Julius | 很可能 | Julius Bendix（1818-1871） | 没配上 |  |  | 规则一：来源没有出生年；规则二：生成不出新写法 |
| 23 | Welsman, Frank Squire | 是 | Frank Welsman（1873-1952，Canada） | rule2 | drop_middle: Frank Welsman | 相同 |  |
| 29 | Wood, Henry Joseph | 是 | Sir Henry Wood（1869-1944，United Kingdom），alias Sir Henry Joseph Wood | rule2 | drop_middle: Henry Wood | 相同 |  |
| 34 | Goltermann, Julius | 是 | Julius Goltermann（1825-1876，Germany） | rule1 | name+sort_name | 相同 |  |
| 40 | Dix, Joshua Airlie | 是 | J. Airlie Dix（1862-1911，United Kingdom） | 没配上 |  |  | 规则一：MB 没有同名的 Person 或没标类型的 artist；规则二：来源没有出生年 |
| 42 | Morris, Reginald Owen | 是 | Reginald Owen Morris（1886-1948） | rule1 | name+sort_name | 相同 |  |
| 57 | Quaw, Gene | 很可能 | Gene Quaw（Baton Rouge） | 没配上 |  |  | 规则一：来源没有出生年；规则二：生成不出新写法 |
| 71 | Carosio, Ermenegildo | 很可能 | Ermenegildo Carosio | 没配上 |  |  | 规则一：来源没有出生年；规则二：生成不出新写法 |
| 78 | Sarto, Johannes de | 是 | Johannes de Sarto（Flanders） | 没配上 |  |  | 规则一：来源没有出生年；规则二：生成不出新写法 |
| 84 | Casentini, Marsilio | 是 | Marsilio Casentini（Italy） | 没配上 |  |  | 规则一：来源没有出生年；规则二：生成不出新写法 |
| 94 | Fauchet, Paul | 是 | Paul Fauchet（1881-1937，France） | rule1 | name+sort_name | 相同 |  |

配上且 gid 相同 **6** 个，配上但 gid 不同 **0** 个，没配上 **6** 个。

判断为"MB 里没有这个人"的 80 个 key 里，新规则配上了 **0** 个（这些可能是配错）：

（没有）

判断为"可能、无法判断"的 key 里，新规则配上了 **0** 个：

（没有）

## 4. r2 接受、r3 不接受的 key

"被第几处改动去掉"：1 = 年份方案 A；2 = 不再生成 drop_suffix；3 = IMSLP 最早的作品年份晚于 MB 卒年；4 = MB 作曲家已被同来源另一个 key 使用。一个 key 可能同时符合几处，都写。

| 来源 | 规则 | r2 接受 | r2 接受、r3 不接受 | r2 没接受、r3 接受 | r3 接受 |
|---|---|---|---|---|---|
| IMSLP | 规则一（同名，MB 名下没有作品也接受） | 170 | 4 | 0 | 166 |
| IMSLP | 规则二（名字写法） | 38 | 8 | 0 | 30 |
| GiantMIDI 候选表（2026 年复现） | 规则一（同名，MB 名下没有作品也接受） | 279 | 4 | 0 | 275 |
| GiantMIDI 候选表（2026 年复现） | 规则二（名字写法） | 42 | 3 | 0 | 39 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一（同名，MB 名下没有作品也接受） | 44 | 0 | 0 | 44 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二（名字写法） | 8 | 1 | 0 | 7 |

每处改动碰到的 key 数（一个 key 符合几处就算几次）：

| 改动 | 内容 | IMSLP | GiantMIDI 候选表（2026 年复现） | GiantMIDI 作者人工核对的作曲家表 | 合计 |
|---|---|---|---|---|---|
| 1 | 年份方案 A | 0 | 6 | 1 | 7 |
| 2 | 不再生成 drop_suffix | 3 | 0 | 0 | 3 |
| 3 | IMSLP 最早的作品年份晚于 MB 卒年 | 11 | 0 | 0 | 11 |
| 4 | MB 作曲家已被同来源另一个 key 使用 | 4 | 1 | 0 | 5 |

全部 20 个：

| 序号 | 来源 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 | 被第几处改动去掉 | MB 卒年 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IMSLP | Araújo, Pedro Veríssimo de | 1907-1907 | 1 | Pedro de Araújo | Person | 1640-1705 | Portugal | 13（13） | 0 | c764304f-9aa9-4c52-9926-b69dce74b883 | rule2 | drop_middle: Pedro de Araújo | 3 | 1705 |
| 2 | IMSLP | Bach, Christoph | 1862-1891 | 9 | Christoph Bach | Person | 1613-1661 | Germany | 0（0） | 0 | 7772b1ba-4e0d-4ac8-b961-b97dbc5b7a8e | rule1 | name+sort_name | 3 | 1661 |
| 3 | IMSLP | Bastos, Francisco de Paula | 1903-1903 | 8 | Francisco Bastos | Person | 1864-1901 | （空） | 1（0） | 0 | 727b15b9-4312-4c96-a79c-7d1e620ee0df | rule2 | drop_middle: Francisco Bastos | 3 | 1901 |
| 4 | IMSLP | Bonn, Hermann | 1842-1842 | 2 | Hermann Bonn | Person | 1504-1548 | （空） | 1（0） | 0 | cd350875-752f-4834-a211-73440a78dea1 | rule1 | name+sort_name | 3 | 1548 |
| 5 | IMSLP | Droste-Hülshoff, Annette von | 1877-1877 | 1 | Annette von Droste-Hülshoff | Person | 1797-1848 | Germany | 30（0） | 38 | 7dcbc492-6723-49a0-a3f0-8142c427e476 | rule1 | name | 3 | 1848 |
| 6 | IMSLP | Garcia Jr., José Maurício Nunes | 1831-1831 | 1 | José Maurício Nunes Garcia | Person | 1767-1830 | Brazil | 28（28） | 73 | 94b64e5c-8f12-4886-b7f6-b5262c24257e | rule2 | drop_suffix: José Maurício Nunes Garcia | 2、3、4（另一个 key：Nunes Garcia, José Maurício） | 1830 |
| 7 | IMSLP | Gottschalk, Louis Ferdinand | 1897-1897 | 1 | Louis Moreau Gottschalk | Person | 1829-1869 | United States | 153（152） | 58 | f15ea9e1-7c1f-4259-a5c4-66b7c9b66a27 | rule2 | drop_middle: Louis Gottschalk | 3、4（另一个 key：Gottschalk, Louis Moreau） | 1869 |
| 8 | IMSLP | Itiberê II, Brasílio | 1940-1940 | 1 | Brasílio Itiberê | Person | 1846-1913 | Brazil | 1（1） | 0 | f1879272-1e48-45cf-9cc5-a6c3ccc1835a | rule2 | drop_suffix: Brasílio Itiberê | 2、3、4（另一个 key：Itiberê, Brasílio） | 1913 |
| 9 | IMSLP | Shaw, Oliver J. | 1857-1857 | 3 | Oliver Shaw | Person | 1779-1848 | United States | 1（1） | 0 | 5fff6e65-1f34-4d7b-ac50-2508fce0c6f6 | rule2 | drop_middle: Oliver Shaw | 3、4（另一个 key：Shaw, Oliver） | 1848 |
| 10 | IMSLP | Szopski, Felicjan | 1944-1944 | 6 | Felicjan Szopski | Person | 1865-1939 | Poland | 0（0） | 0 | ceadbf8f-3017-4291-b095-a3dfc9a4d386 | rule1 | name+sort_name | 3 | 1939 |
| 11 | IMSLP | Vaughan, David H. | 2020-2020 | 2 | David Vaughan | Person | 1924-2017 | United States | 0（0） | 1 | cdfcd203-e5a9-4aa2-958f-86becb7fafd7 | rule2 | drop_middle: David Vaughan | 3 | 2017 |
| 12 | IMSLP | Webbe Jr., Samuel | 1806-1806 | 2 | Samuel Webbe | Person | 1740-1816 | United Kingdom | 14（11） | 1 | 7233f133-37fa-42dd-bb53-a0e3111f06e4 | rule2 | drop_suffix: Samuel Webbe | 2 | 1816 |
| 13 | GiantMIDI 候选表（2026 年复现） | Barry, Richard | 1769-1790 | 1 | Richard Barry | Person | 1977- | Manchester | 0（0） | 16 | 72e00f86-1bf2-4a91-9f1b-2371405695d6 | rule1 | name+sort_name | 1 |  |
| 14 | GiantMIDI 候选表（2026 年复现） | Hartmann, Paul | 1863-1914 | 4 | Paula Hartmann | Person | 2001- | Germany | 0（0） | 58 | 40c1bbd0-45d1-485a-8f4c-3943fa97208a | rule1 | alias | 1 |  |
| 15 | GiantMIDI 候选表（2026 年复现） | Johnson, Ashley S. | 1857-1925 | 1 | Ashley Johnson | Person | 1983- | United States | 0（0） | 50 | 9df2465a-62a0-40dd-91db-f99558912858 | rule2 | drop_middle: Ashley Johnson | 1 |  |
| 16 | GiantMIDI 候选表（2026 年复现） | Jordan, Julian | 1850-1929 | 3 | Julian Jordan | Person | 1995- | Netherlands | 0（0） | 153 | 60a78e73-23f1-46a7-aa27-73218a59dfb6 | rule1 | name+sort_name | 1 |  |
| 17 | GiantMIDI 候选表（2026 年复现） | Lindblad, Otto Jonas | 1809-1864 | 1 | Otto Lindblad | Person | 1809-1864 | Sweden | 8（8） | 0 | 4a9c48dd-8c2a-4a32-ad4e-fb99b2815f36 | rule2 | drop_middle: Otto Lindblad | 4（另一个 key：Lindblad, Otto） | 1864 |
| 18 | GiantMIDI 候选表（2026 年复现） | Paul, Howard | 1830-1905 | 1 | Howard Paul | Person | 1960- | United States | 0（0） | 20 | fc66acd7-5f8e-4d6d-ad38-908e748980bc | rule1 | name+sort_name | 1 |  |
| 19 | GiantMIDI 候选表（2026 年复现） | Weiß, Johann Baptist | 1824-1896 | 2 | Johann Weiß | Person | 1978- | （空） | 0（0） | 11 | 86e06d9c-4852-4445-a829-064f1832cb10 | rule2 | drop_middle: Johann Weiß | 1 |  |
| 20 | GiantMIDI 作者人工核对的作曲家表 | David Joseph Stith | 1969-- |  | DM Stith | Person | 1980- | Rochester | 3（1） | 154 | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | rule2 | drop_middle: David Stith | 1 |  |

## 5. 覆盖率

分母和现有报告相同：作曲家 key 排除非人名，行也排除非人名。"现在"是旧对照表；人工核对表的"现在"是 out/bias_chapter/nationality_comparison.md 借桥连出的结果，"加上新规则后"是这次用它自己的名字、不借桥的结果。

| 来源 | 作曲家分母 | 现在 usable 作曲家 | 加上新规则后 usable 作曲家 | 行分母 | 现在 usable 行 | 加上新规则后 usable 行 |
|---|---|---|---|---|---|---|
| IMSLP | 10,485 | 2,906（27.72%） | 3,102（29.59%） | 53,825 | 25,969（48.25%） | 26,994（50.15%） |
| GiantMIDI 候选表（2026 年复现） | 27,386 | 7,878（28.77%） | 8,192（29.91%） | 212,614 | 125,674（59.11%） | 127,559（60.00%） |
| GiantMIDI 作者人工核对的作曲家表 | 2,783 | 1,584（56.92%） | 1,626（58.43%） | 不适用 | 不适用 | 不适用 |

人工核对表用自己的名字、只跑阶段 1 现有规则：usable **1,575** 位（56.59%）；再加两条新规则：**1,626** 位（58.43%）。

## 6. 预期和实际

预期是从 r2 报告推算的，不是实测。对不上脚本会停。

| 改动 | 预期 | 实际 | 结果 |
|---|---|---|---|
| 第 1 处 | 去掉的正好是 r2 报告第 6 节的 7 个：David Joseph Stith；Barry, Richard；Hartmann, Paul；Johnson, Ashley S.；Jordan, Julian；Paul, Howard；Weiß, Johann Baptist | 7 个：David Joseph Stith；Barry, Richard；Hartmann, Paul；Johnson, Ashley S.；Jordan, Julian；Paul, Howard；Weiß, Johann Baptist | 相同 |
| 第 2 处 | 去掉的包括 IMSLP 的 Garcia Jr., José Maurício Nunes；Itiberê II, Brasílio；Webbe Jr., Samuel | 3 个：Garcia Jr., José Maurício Nunes；Itiberê II, Brasílio；Webbe Jr., Samuel | 包括，没有别的 key |

## 7. r2 没接受、r3 接受的 key

去掉 drop_suffix 后候选变少，可能出现这种 key。这不算错，全部列出。

没有

## 8. 只列不改：IMSLP 新接受的 key 里，最早作品年份早于 MB 出生年加 10 的

共 **6** 个。这些 key 的结果没有改。

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Bárta, Lubor | 1928-1928 | 2 | Lubor Bárta | Person | 1928-1972 | Czechia | 0（0） | 0 | c2780c81-2115-475d-a121-9d9ad97bf0e3 | rule1 | name+sort_name |
| 2 | Filtsch, Carl | 1839-1844 | 5 | Carl Filtsch | Person | 1830-1845 | Austria | 0（0） | 0 | 8b20f963-620b-4692-8fd0-84c160daa828 | rule1 | name+sort_name |
| 3 | Müller, Carl Friedrich | 1824-1825 | 2 | Carl Müller | Person | 1818-1894 | Germany | 0（0） | 0 | e95853aa-2cdf-4a99-967f-17faab36f827 | rule2 | drop_middle: Carl Müller |
| 4 | Novaes, Guiomar | 1902-1902 | 1 | Guiomar Novaes | Person | 1895-1979 | Brazil | 0（0） | 536 | 85cdd339-a724-42b3-a31b-58e2ca42939f | rule1 | name+sort_name |
| 5 | Stith, David Joseph | 1989-2020 | 6 | DM Stith | Person | 1980- | Rochester | 3（1） | 154 | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | rule2 | drop_middle: David Stith |
| 6 | Wiggins, Thomas "Blind Tom" | 1858-1899 | 18 | Blind Tom Wiggins | Person | 1849-1908 | United States | 2（2） | 0 | 9ff6bad4-b827-481c-bf10-4d7278ef743f | rule2 | drop_middle: Thomas Wiggins |

## 9. 只列不改：生卒年都能比，有一对相差超过 10 年，现行规则和方案 A 都接受的 key

这是 r2 报告第 6 节最后一列的 9 个 key。这些 key 的结果没有因为这一条而改。

| 来源 | key | 规则 | 来源生卒年 | MB 名字 | MB 生卒年 | gid | r3 的结果 |
|---|---|---|---|---|---|---|---|
| GiantMIDI 候选表（2026 年复现） | Andrade, Mário de | rule1 | 1893-1932 | Mário de Andrade | 1893-1945 | 8e78806b-9de2-4beb-9b24-d767c2967425 | 接受 |
| GiantMIDI 候选表（2026 年复现） | Borlasca, Bernardino | rule1 | 1580-1631 | Bernardino Borlasca | 1560-1630 | d007dd74-4581-4155-8d17-2a713d6f87d5 | 接受 |
| GiantMIDI 候选表（2026 年复现） | Busby, Thomas | rule1 | 1755-1838 | Thomas Busby | 1775-1831 | bbf7b81f-9fd8-4ff2-894b-a8d7af14074e | 接受 |
| GiantMIDI 候选表（2026 年复现） | Lazerges, Hippolyte | rule1 | 1817-1887 | Hippolyte Lazerges | 1717-1887 | 68145e49-a2be-46c8-adb4-a3afcf53b72e | 接受 |
| GiantMIDI 候选表（2026 年复现） | Pepys, Samuel | rule1 | 1633-1661 | Samuel Pepys | 1633-1703 | bebf79f7-03ff-4aff-98bd-c93658dbc9d9 | 接受 |
| GiantMIDI 候选表（2026 年复现） | Squire, William Barclay | rule1 | 1885-1927 | William Barclay Squire | 1855-1927 | 09c6d85e-7720-42a4-9c63-264757363c42 | 接受 |
| GiantMIDI 候选表（2026 年复现） | Tapissier, Johannes | rule1 | 1370-2017 | Jean Tapissier | 1370-1410 | 5b12d18d-a163-4d75-bce9-58252fe0a7e0 | 接受 |
| GiantMIDI 候选表（2026 年复现） | Vallombrosa, Amédée de | rule1 | 1880-1914 | Amédée de Vallombrosa | 1880-1968 | a170eb0b-3b90-4a26-b597-0878f3c45c1b | 接受 |
| GiantMIDI 候选表（2026 年复现） | Vredeman, Jacob | rule1 | 1580-1621 | Jacob Vredeman de Vries | 1563-1621 | 546c3881-b96d-42de-b3c3-c2908446f4ec | 接受 |

## 10. 新抽样（r3 接受、而且没出现在 r2 报告第 4 节的 key，每个来源、每条规则最多 30 个，种子 20261120）

不判断对错。来源的年份：IMSLP 是最早和最晚的作品年份，另外两个来源是生卒年。作品数括号里是 composer 关系的作品数。

### 10.1 IMSLP，规则一（同名，MB 名下没有作品也接受）（可抽 138 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Sevenants, José | 1941-1941 | 1 | José Sevenants | Person | 1868-1946 | Belgium | 0（0） | 0 | a1afcffa-9979-40a7-891a-45bdfc9f72da | rule1 | name+sort_name |
| 2 | Wolfsohn, Juliusz | 1927-1927 | 3 | Juliusz Wolfsohn | Person | 1880-1944 | （空） | 0（0） | 7 | b7ed7951-b574-4a2f-b90d-7f896e08d3eb | rule1 | name+sort_name |
| 3 | Rameau, Lazare | 1788-1788 | 1 | Lazare Rameau | Person | 1757-1794 | France | 0（0） | 0 | 266986dd-5688-43df-a54d-c37238422b61 | rule1 | name+sort_name |
| 4 | Masson, Paul-Marie | 1911-1915 | 2 | Paul-Marie Masson | Person | 1882-1954 | France | 0（0） | 0 | ec64a4b9-6576-4309-88d3-721f61c7ae2c | rule1 | name+sort_name |
| 5 | Heeren, Peter | 1993-2017 | 3 | Peter Heeren | Person | 1965- | Marne | 0（0） | 15 | 6a26faf8-cfb4-4895-b155-032f2896ad62 | rule1 | name+sort_name |
| 6 | Dulcken, Ferdinand Quentin | 1876-1884 | 16 | Ferdinand Quentin Dulcken | Person | 1837-1901 | United States | 1（0） | 0 | 7b86b8ed-53b3-4e4c-9f5c-ab6a584b8f83 | rule1 | name+sort_name |
| 7 | Roters, Ernst | 1921-1921 | 1 | Ernst Roters | （没有标类型） | 1892-1961 | （空） | 0（0） | 1 | 4a80115f-3e29-4a30-a2c3-2ee37499f6c8 | rule1 | name+sort_name |
| 8 | Dahl, Adrian | 1886-1906 | 8 | Adrian Dahl | Person | 1864-1935 | （空） | 0（0） | 1 | e8dd750c-4c5b-4688-a93d-f1810eee9334 | rule1 | name+sort_name |
| 9 | Samuel, Adolphe | 1854-1854 | 1 | Adolphe Samuel | Person | 1824-1898 | Belgium | 0（0） | 0 | 96901321-4c5b-45b0-bba6-9d187c80ee77 | rule1 | name+sort_name |
| 10 | Doubrava, Jaroslav | 1948-1948 | 1 | Jaroslav Doubrava | Person | 1909-1960 | Czechia | 0（0） | 0 | 21876d64-e67d-4d49-a4af-bbe58b95d7f6 | rule1 | name+sort_name |
| 11 | Delisse, Paul | 1886-1886 | 1 | Paul Delisse | Person | 1817-1888 | France | 0（0） | 0 | 7fafcdb6-6651-4dbf-aa77-68cd78452adf | rule1 | name+sort_name |
| 12 | Enthoven, Emile | 1921-1923 | 2 | Emile Enthoven | Person | 1903-1950 | （空） | 0（0） | 0 | 4fb20c09-fedc-4de6-919d-9f6cb2b8b1c5 | rule1 | name+sort_name |
| 13 | Weise, Gerry Joe | 2021-2022 | 4 | Gerry Joe Weise | Person | 1959- | Australia | 0（0） | 172 | b59a755d-1e6b-46b3-88ed-08f5f7d5a643 | rule1 | name+sort_name |
| 14 | Seybold, Arthur | 1908-1908 | 1 | Arthur Seybold | Person | 1868-1948 | （空） | 1（0） | 0 | 43ecdd4c-1073-4b66-b0af-ba5a24ed0dc3 | rule1 | name+sort_name |
| 15 | Joyce, Patrick Weston | 1873-1873 | 1 | Patrick Weston Joyce | Person | 1827-1914 | （空） | 2（0） | 0 | 82842d56-3e9d-418c-9765-0de98db56ed1 | rule1 | name+sort_name |
| 16 | Gearen, Joseph | 1894-1894 | 1 | Joseph Gearen | Person | 1870- | （空） | 0（0） | 1 | 0338da5b-2af7-47a0-805f-32ba51713b18 | rule1 | name+sort_name |
| 17 | Savage, Jane | 1786-1786 | 2 | Jane Savage | Person | 1752-1824 | United Kingdom | 0（0） | 0 | 9eed46ee-8f34-47f9-8401-7bede9a67179 | rule1 | name+sort_name |
| 18 | Finke, Fidelio Friedrich | 1909-1945 | 5 | Fidelio Friedrich Finke | Person | 1891-1968 | Germany | 0（0） | 0 | ac594f72-f2ae-46ab-9350-6e36a242071f | rule1 | name+sort_name |
| 19 | Chavchavadze, George | 1950-1950 | 1 | George Chavchavadze | Person | 1904-1962 | （空） | 0（0） | 0 | b3aafa5c-a68b-470b-97fd-2526de35f1d1 | rule1 | name+sort_name |
| 20 | Manookian, Jeff | 1970-2020 | 34 | Jeff Manookian | Person | 1953- | United States | 0（0） | 5 | 2746d98f-2bf3-47dc-a5b7-1f7de484cd7d | rule1 | name+sort_name |
| 21 | Nikolayev, Leonid | 1902-1928 | 4 | Leonid Nikolayev | Person | 1878-1942 | Russia | 0（0） | 2 | b76c1fe9-1f8d-4a3c-9790-7f0bc6d42737 | rule1 | name+sort_name |
| 22 | Livens, Leo | 1915-1922 | 3 | Leo Livens | Person | 1896-1990 | United Kingdom | 0（0） | 0 | e84bb17b-d12a-4584-95d2-f214f1271810 | rule1 | name+sort_name |
| 23 | Ehlert, Louis | 1865-1865 | 1 | Louis Ehlert | Person | 1825-1884 | Germany | 1（0） | 0 | 4b44aae7-8ba2-4ea0-acb4-c89680fd2c1a | rule1 | name+sort_name |
| 24 | Blahetka, Leopoldine | 1831-1855 | 11 | Leopoldine Blahetka | Person | 1809-1885 | Austria | 1（0） | 0 | b854354f-b282-47bf-b773-5f369b93081b | rule1 | name+sort_name |
| 25 | Shirinsky, Vasily | 1933-1933 | 1 | Василий Ширинский | Person | 1904-1965 | Russia | 1（0） | 22 | 5d71f6b5-eb33-45b6-807a-fb17545bfb3e | rule1 | alias |
| 26 | Baron, Maurice | 1921-1923 | 12 | Maurice Baron | Person | 1899-1964 | （空） | 0（0） | 2 | 88764082-80d2-473d-babc-ffd75c6c9e47 | rule1 | name+sort_name |
| 27 | Bresles, Henri | 1907-1907 | 1 | Henri Bresles | Person | 1864-1924 | Paris | 1（0） | 0 | c9852823-ac8d-4264-956e-86520b1a82cb | rule1 | name+sort_name |
| 28 | Pacaud, Christian | 2004-2024 | 4 | Christian Pacaud | Person | 1984- | （空） | 0（0） | 130 | 62324f19-4b3b-4c3b-bb0a-9fa1875aacca | rule1 | name+sort_name |
| 29 | Fumagalli, Luca | 1863-1863 | 1 | Luca Fumagalli | Person | 1837-1908 | Italy | 0（0） | 0 | 2bda1e9c-9047-4045-a745-22d041843b1d | rule1 | name+sort_name |
| 30 | Manhire, Wilson | 1938-1938 | 1 | Wilson Manhire | Person | 1884-1942 | Cornwall | 0（0） | 1 | 02a6e3fc-775c-4fa3-843a-d223348c2c55 | rule1 | name+sort_name |

### 10.2 IMSLP，规则二（名字写法）（可抽 7 个，列 7 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Lanza, Francesco Giuseppe | 1805-1805 | 4 | Francesco Lanza | Person | 1783-1861 | Italy | 0（0） | 0 | c6fe384d-b7f5-4ada-af19-da1ef171c46e | rule2 | drop_middle: Francesco Lanza |
| 2 | Scott, Douglas Walter | 2015-2015 | 1 | Douglas Scott | Person | 1994- | United Kingdom | 0（0） | 0 | 71ef271b-2c8e-46b1-ad9f-5862d9636f69 | rule2 | drop_middle: Douglas Scott |
| 3 | Teixeira, Antonio Borges | 1913-1913 | 1 | António Teixeira | Person | 1707- | Portugal | 17（17） | 2 | 587f2c1e-7a8b-4cf1-86cb-c8c20d757961 | rule2 | drop_middle: Antonio Teixeira |
| 4 | Tonsing, Evan Alva | 1960-1987 | 4 | Evan Tonsing | Person | 1939- | United States | 7（7） | 2 | e5df0bf5-a948-4b38-b561-8a2bb311e840 | rule2 | drop_middle: Evan Tonsing |
| 5 | Josten, Werner Erich | 1937-1937 | 1 | Werner Josten | Person | 1885-1963 | Germany | 6（6） | 0 | 39a0cc36-57e0-4de5-a360-3d423d64bc99 | rule2 | drop_middle: Werner Josten |
| 6 | Claypoole, Edward B. | 1916-1924 | 8 | Edward Claypoole | Person | 1883-1952 | United States | 1（1） | 0 | 5398443f-6076-4630-a96e-607863360d06 | rule2 | drop_middle: Edward Claypoole |
| 7 | Kasparov, Andrey Rafailovich | 2010-2010 | 1 | Andrey Kasparov | Person | 1966- | United States | 4（0） | 63 | 03c5750c-992f-432a-b7a4-0eaa6aa170b5 | rule2 | drop_middle: Andrey Kasparov |

### 10.3 GiantMIDI 候选表（2026 年复现），规则一（同名，MB 名下没有作品也接受）（可抽 245 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Jacques, Reginald | 1894-1969 | 1 | Reginald Jacques | Person | 1894-1969 | England | 6（0） | 118 | d8a3fa59-972e-4917-bb1f-1986120a6878 | rule1 | name+sort_name |
| 2 | Molt, Théodore Frédéric | 1795-1856 | 1 | Theodore Frederic Molt | Person | 1795-1856 | （空） | 0（0） | 0 | 7ec7f1c4-dc3b-4e7d-8bec-e2c4617f4875 | rule1 | name+sort_name |
| 3 | Lajarte, Théodore de | 1826-1890 | 9 | Théodore de Lajarte | Person | 1826-1890 | （空） | 1（0） | 0 | c6f626a3-f75f-4ae5-8188-524ddcbefee2 | rule1 | name+sort_name |
| 4 | Hanslick, Eduard | 1825-1904 | 1 | Eduard Hanslick | Person | 1825-1904 | Austria | 2（0） | 0 | 3af2e499-721b-4c49-970d-4618ee7313ba | rule1 | name+sort_name |
| 5 | Fisher, John Abraham | 1744-1806 | 2 | John Abraham Fisher | Person | 1744-1806 | United Kingdom | 0（0） | 0 | ae30412d-7dd0-44ba-846a-b269c198ac3e | rule1 | name+sort_name |
| 6 | Ring, Blanche | 1871-1961 | 1 | Blanche Ring | （没有标类型） | 1871-1961 | （空） | 0（0） | 3 | 12a846fd-3af5-47b2-8d88-658c21d5aa17 | rule1 | name+sort_name |
| 7 | Deiro, Guido | 1886-1950 | 1 | Guido Deiro | Person | 1886-1950 | United States | 0（0） | 106 | 97407b83-c4b3-4ab9-b440-bf7b2313a59f | rule1 | name+sort_name |
| 8 | Reser, Harry | 1896-1965 | 1 | Harry Reser | Person | 1896-1965 | United States | 0（0） | 57 | d05dbc8b-b7ca-41a3-ba8f-dcfef2839ed2 | rule1 | name+sort_name |
| 9 | Casagrande, Alessandro | 1922-1964 | 2 | Alessandro Casagrande | Person | 1922-1964 | Italy | 0（0） | 0 | dc53bbab-ddcf-4948-81e9-aff18a604504 | rule1 | name+sort_name |
| 10 | Hogan, Ernest | 1865-1909 | 9 | Ernest Hogan | Person | 1865-1909 | United States | 0（0） | 0 | ece97db8-fdfe-4e1e-ab17-31fc98798780 | rule1 | name+sort_name |
| 11 | Brunn, George Le | 1863-1905 | 7 | George Le Brunn | Person | 1864-1905 | United Kingdom | 1（0） | 0 | fbfcc479-faf6-4d14-be33-9b4c81056fff | rule1 | name+sort_name |
| 12 | Hye-Knudsen, Johan | 1896-1975 | 1 | Johan Hye-Knudsen | Person | 1896-1975 | Denmark | 0（0） | 7 | 638e1a33-c902-4224-a5d2-4c744284557f | rule1 | name+sort_name |
| 13 | Carmichael, Mary Grant | 1851-1935 | 3 | Mary Grant Carmichael | Person | 1851-1935 | United Kingdom | 0（0） | 0 | 5fa8a725-ffe7-478a-ae85-76a4c3f9652f | rule1 | name+sort_name |
| 14 | Sádlo, Karel Pravoslav | 1898-1971 | 1 | Karel Pravoslav Sádlo | Person | 1898-1971 | Czechoslovakia | 0（0） | 0 | 4a986e29-d16e-4476-a87f-721bc6998faf | rule1 | name+sort_name |
| 15 | Campolieti, Virginia Mariani | 1869-1941 | 1 | Virginia Mariani Campolieti | Person | 1869-1941 | Italy | 0（0） | 0 | 1b19e436-ce30-4390-8388-1da4a3580203 | rule1 | name |
| 16 | Gailhard, André | 1885-1966 | 3 | André Gailhard | Person | 1885-1966 | France | 1（0） | 0 | c97c4f8d-e484-40e9-a861-0238881a92b7 | rule1 | name+sort_name |
| 17 | Delbos, Claire | 1906-1959 | 5 | Claire Delbos | Person | 1906-1959 | France | 2（0） | 0 | f5b0f06f-2a39-42c4-b541-a82cb87e1f38 | rule1 | name+sort_name |
| 18 | Judic, Anna | 1849-1911 | 1 | Anna Judic | Person | 1849-1911 | France | 0（0） | 1 | c87bd84b-61de-427a-b2bb-3a61633092c9 | rule1 | name+sort_name |
| 19 | Gährich, Wenzel | 1794-1864 | 1 | Wenzel Gährich | Person | 1794-1864 | Germany | 0（0） | 0 | e8ce1246-3c92-4b59-925c-1126b3d8726d | rule1 | name+sort_name |
| 20 | Stowe, Harriet Beecher | 1811-1896 | 1 | Harriet Beecher Stowe | Person | 1811-1896 | United States | 1（0） | 59 | e91673c0-35f5-4321-a7f3-1a5e27671dfd | rule1 | name+sort_name |
| 21 | Gnesina, Elena | 1874-1967 | 5 | Елена Фабиановна Гнесина | Person | 1874-1967 | Russia | 0（0） | 0 | 61cf9f18-e34a-4eeb-a4c0-97904993877e | rule1 | alias |
| 22 | Collins, Edward Joseph | 1886-1951 | 1 | Edward Joseph Collins | Person | 1886-1951 | United States | 0（0） | 0 | 37b1bd47-2dd4-4de2-9cb1-fbbfec61ba6e | rule1 | name+sort_name |
| 23 | Zerrahn, Carl | 1826-1909 | 3 | Carl Zerrahn | Person | 1826-1909 | Malchow | 0（0） | 0 | 64bd9cfd-48b4-4a27-9c1e-04fa52cf4f47 | rule1 | name+sort_name |
| 24 | Panella, Frank | 1878-1953 | 2 | Frank Panella | Person | 1878-1953 | Pittsburgh | 0（0） | 0 | 8d76faa9-4513-4a2c-8bc4-5e2a869d6d69 | rule1 | name |
| 25 | Marchant, Stanley | 1883-1949 | 3 | Stanley Marchant | Person | 1883-1949 | United Kingdom | 0（0） | 0 | cc8995a9-1df6-484d-9e66-9c88e12ca442 | rule1 | name+sort_name |
| 26 | Friedberg, Carl | 1872-1955 | 2 | Carl Friedberg | Person | 1872-1955 | Germany | 1（0） | 1 | 24169bae-1150-4e79-ad82-47ce3bb8f6e9 | rule1 | name+sort_name |
| 27 | Borlasca, Bernardino | 1580-1631 | 2 | Bernardino Borlasca | Person | 1560-1630 | （空） | 0（0） | 8 | d007dd74-4581-4155-8d17-2a713d6f87d5 | rule1 | name+sort_name |
| 28 | Swieten, Gottfried van | 1733-1803 | 2 | Gottfried van Swieten | Person | 1733-1803 | Austria | 7（0） | 1 | 1ea4c4f5-8ff7-44f4-8d66-9a64d7f9e417 | rule1 | name+sort_name |
| 29 | Barthélemon, Maria | 1749-1799 | 1 | Polly Young | Person | 1749-1799 | United Kingdom | 0（0） | 0 | 920f3c0a-19ec-4825-b43e-31e9b648ab19 | rule1 | alias |
| 30 | Burmeister, Richard | 1860-1944 | 2 | Richard Burmeister | Person | 1860-1944 | Germany | 2（0） | 1 | 1ece3b9f-904a-47a5-bb26-c9f4bbc06064 | rule1 | name+sort_name |

### 10.4 GiantMIDI 候选表（2026 年复现），规则二（名字写法）（可抽 12 个，列 12 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mayerl, Billy Joseph | 1902-1959 | 55 | Billy Mayerl | Person | 1902-1959 | United Kingdom | 105（104） | 79 | 91b9ead1-d35c-4f78-9934-922d23aecd72 | rule2 | drop_middle: Billy Mayerl |
| 2 | Pitfield, Thomas B. | 1903-1999 | 2 | Thomas Pitfield | Person | 1903-1999 | United Kingdom | 66（65） | 0 | b1e9d369-c96e-43c8-a45c-4dc67a4cc882 | rule2 | drop_middle: Thomas Pitfield |
| 3 | Phillips, Montague Fawcett | 1885-1969 | 6 | Montague Phillips | Person | 1885-1969 | United Kingdom | 53（53） | 1 | b8ac169f-b165-4664-9945-04e9dffe779b | rule2 | drop_middle: Montague Phillips |
| 4 | Lithgow, Alex F. | 1870-1929 | 2 | Alex Lithgow | Person | 1870-1929 | Australia | 4（4） | 0 | a31d38e9-38e1-4c83-9bd4-0b7783f97e04 | rule2 | drop_middle: Alex Lithgow |
| 5 | Hall, Wendell W. | 1896-1969 | 6 | Wendell Hall | Person | 1886-1969 | United States | 3（1） | 19 | 9f069175-f8d3-40b0-831f-1a5f9609abc6 | rule2 | drop_middle: Wendell Hall |
| 6 | Koch, Wilhelmina Amalie | 1845-1924 | 1 | Wilhelmina Koch | Person | 1845-1924 | Germany | 1（1） | 0 | 1a6d2a6f-7ab8-4301-bbf0-e4ce7d751ad3 | rule2 | drop_middle: Wilhelmina Koch |
| 7 | Blumer, Theodor Anton | 1881-1964 | 9 | Theodor Blumer | Person | 1881-1964 | Germany | 0（0） | 0 | 7f9dfff1-0d72-4a16-9f51-b9ca0724985f | rule2 | drop_middle: Theodor Blumer |
| 8 | Wall, Alfred M. | 1875-1936 | 1 | Alfred Wall | Person | 1875-1936 | United Kingdom | 5（5） | 0 | 94447d57-a816-4a6a-903e-f1e53a08d44d | rule2 | drop_middle: Alfred Wall |
| 9 | Guion, David W. | 1892-1981 | 5 | David Guion | Person | 1892-1981 | United States | 3（3） | 0 | 1a791f9a-f881-4401-b2ee-9879f2fdebb6 | rule2 | drop_middle: David Guion |
| 10 | Barton, Marmaduke Miller | 1865-1938 | 5 | Marmaduke Barton | Person | 1865-1938 | United Kingdom | 0（0） | 0 | 3e4cd9b3-e97c-48bb-9828-b607e4130096 | rule2 | drop_middle: Marmaduke Barton |
| 11 | Whitehouse, William Edward | 1859-1935 | 1 | William Whitehouse | Person | 1859-1935 | United Kingdom | 1（1） | 0 | 30377798-4dbe-40df-8a8b-fa4d068a0d28 | rule2 | drop_middle: William Whitehouse |
| 12 | Giblin, Irene M. | 1888-1974 | 6 | Irene Giblin | Person | 1888-1974 | United States | 3（3） | 0 | 64dadb1f-8787-478f-9fe8-c334b20239bb | rule2 | drop_middle: Irene Giblin |

### 10.5 GiantMIDI 作者人工核对的作曲家表，规则一（同名，MB 名下没有作品也接受）（可抽 14 个，列 14 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Luciano Gallet | 1893-1931 |  | Luciano Gallet | Person | 1893-1931 | Brazil | 3（0） | 0 | 542f73c0-fb93-469e-b85a-ad66287349c6 | rule1 | name+sort_name |
| 2 | Maurice Baron | 1889-1964 |  | Maurice Baron | Person | 1899-1964 | （空） | 0（0） | 2 | 88764082-80d2-473d-babc-ffd75c6c9e47 | rule1 | name+sort_name |
| 3 | Léon Delcroix | 1880-1938 |  | Léon Delcroix | Person | 1880-1938 | Belgium | 0（0） | 0 | 340207b1-9737-4a7e-81fe-65d05e0ec86a | rule1 | name+sort_name |
| 4 | Karel Knittl | 1853-1907 |  | Karel Knittl | Person | 1853-1907 | （空） | 0（0） | 0 | 18c8b099-e9bc-4a59-b02f-ce9633a3df5e | rule1 | name+sort_name |
| 5 | František Pícha | 1893-1964 |  | František Pícha | Person | 1893-1964 | Czechia | 0（0） | 7 | a1752892-c412-4c9b-96d7-3876e9cac210 | rule1 | name+sort_name |
| 6 | Emile Enthoven | 1903-1950 |  | Emile Enthoven | Person | 1903-1950 | （空） | 0（0） | 0 | 4fb20c09-fedc-4de6-919d-9f6cb2b8b1c5 | rule1 | name+sort_name |
| 7 | Antonio Rotta | 1495-1549 |  | Antonio Rotta | Person | 1495-1549 | Italy | 0（0） | 1 | f8c88acf-6c67-483b-812a-c8e827385c86 | rule1 | name+sort_name |
| 8 | Pauline Thys | 1836-1909 |  | Pauline Thys | Person | 1835-1909 | France | 0（0） | 0 | 201db0e1-2f6c-4d9c-8f04-db73b1352d14 | rule1 | name+sort_name |
| 9 | Albert Dupuis | 1877-1967 |  | Albert Dupuis | Person | 1877-1967 | Belgium | 0（0） | 1 | d03459dc-7b43-4e2b-aa58-b54bc4919e79 | rule1 | name+sort_name |
| 10 | Nodar Gabunia | 1933-2000 |  | Nodar Gabunia | Person | 1933-2000 | Georgia | 0（0） | 59 | c630ee1d-195e-49c8-b215-c2dff81eaab1 | rule1 | alias+name+sort_name |
| 11 | Alfred Tofft | 1865-1931 |  | Alfred Tofft | Person | 1865-1931 | （空） | 0（0） | 0 | 5ed41348-facf-41af-b896-bb4741ad134c | rule1 | name+sort_name |
| 12 | Gert Haussner | 1963-- |  | Gert Haussner | Person | 1963- | Austria | 0（0） | 0 | 8602cda4-bc42-4eb7-a171-33a968c5ce63 | rule1 | name+sort_name |
| 13 | Vjekoslav Rosenberg-Ružić | 1870-1954 |  | Vjekoslav Rosenberg-Ružić | Person | 1870-1954 | Croatia | 0（0） | 0 | 54a6fd98-3d22-469b-a930-e49667aac82b | rule1 | name+sort_name |
| 14 | Émile Tavan | 1849-1929 |  | Émile Tavan | Person | 1849-1929 | （空） | 2（0） | 1 | 49d2da64-c692-49f1-8591-4063fae1fa0a | rule1 | name+sort_name |

### 10.6 GiantMIDI 作者人工核对的作曲家表，规则二（名字写法）（可抽 0 个，列 0 个）

没有

