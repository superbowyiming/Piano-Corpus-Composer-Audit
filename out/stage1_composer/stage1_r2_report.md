# 阶段 1 修订 r2：两条新规则的验收材料

**服务于用途 A（语料库偏差分析）。** 用户 2026-11-18 的原则：每个来源各自和 MB 对齐，用同一套规则函数，但分开跑、分开出对照表；来源之间只在各自配上 MB 之后，按 MB 的作曲家 ID 比较。不能用一个来源的表去帮另一个来源配对。

**这些新对照表还没有验收。** 阶段 3 和 out/bias_chapter/nationality_comparison.md 仍然用旧对照表。这份报告不判断新配对对不对，判断交给聊天里的 Claude 和用户。

- 脚本：stage1_composer_alignment_r2.py，SHA-256 前 8 位 **3e5e57f0**；运行时间 2026-11-18 22:50。
- 新对照表：out/stage1_composer/composer_map_imslp_r2.csv、composer_map_giantmidi_r2.csv、composer_map_manual_checked.csv。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 已知答案的例子（不连数据库） | 25 条通过 |
| 用阶段 1 现有函数重算旧对照表的全部 key，method 和 gid 和旧表相同 | IMSLP 10,492 个；GiantMIDI 候选表（2026 年复现） 27,427 个 |
| 现在 usable 的 key，以及没有新接受的 key，全部列和旧对照表相同 | IMSLP 2,906 个 usable；GiantMIDI 候选表（2026 年复现） 7,878 个 usable |
| 判断表 34 行的序号、key、阶段 1 原因，和抽样报告的样本相同 | 相同；不在判断表的样本 166 个 |

## 1. 规则是怎么实现的

只处理现在 usable_for_corpus 不是 yes 的 key，排除非人名。比较都用阶段 1 的 normalize（去重音、不分大小写），比 MB 的 name、sort_name、alias。候选只算类型是 Person 或没标类型的 artist。

- **规则一：** 和来源名字完全相同的 artist 只有一位，而且年份核对通过。
- **规则二：** 下面四种写法各生成"名 姓"和"姓, 名"两种形式，全部写法对上的 artist 合起来只有一位，而且年份核对通过。写法不组合使用。
  - drop_middle：去掉中间名。第一个名本身是首字母的不用（"Bach, J. S." 不会变成 "J. Bach"）。
  - first_initial：第一个名写成首字母，其余照留。**只用在至少有两个名的 key 上**：只有一个名时写成 "J. Smith" 太容易对上别人，这是实现时的取舍。
  - drop_prefix：去掉 abbe、dame、doctor、dr、father、fr、lady、lord、madame、mgr、miss、mlle、mme、monsignor、mr、mrs、ms、msgr、prof、professor、rev、revd、reverend、sir。
  - drop_suffix：去掉 II、III、IV、jnr、jr、junior、senior、snr、sr。罗马数字只认大写。
- **年份，复现表和人工核对表：** 两边都要有出生年，再用阶段 1 的 year_conflict 函数：出生年和卒年都相差超过 10 年才算冲突；**任一边没有卒年时，这个函数不比较，直接算不冲突**。影响见第 6 节。
- **年份，IMSLP：** 用阶段 1 的 first_year 从每行 Year 取年份，最早的一年不能早于 MB 出生年。MB 没有出生年或一个年份都解析不出的不接受。
- 新接受的行：method 和 match_step 写 r2_rule1 或 r2_rule2，confidence 写 low（还没验收），usable_for_corpus 写 yes；auto_method、auto_mb_gid、unmatched_reason 保留阶段 1 的结果。

## 2. 新接受的数量和没接受的原因

### 2.1 新接受

| 来源 | 规则 | 新接受的 key | 行 |
|---|---|---|---|
| IMSLP | 规则一（同名，MB 名下没有作品也接受） | 170 | 885 |
| IMSLP | 规则二（名字写法） | 38 | 177 |
| IMSLP | 合计 | 208 | 1,062 |
| GiantMIDI 候选表（2026 年复现） | 规则一（同名，MB 名下没有作品也接受） | 279 | 1,499 |
| GiantMIDI 候选表（2026 年复现） | 规则二（名字写法） | 42 | 399 |
| GiantMIDI 候选表（2026 年复现） | 合计 | 321 | 1,898 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一（同名，MB 名下没有作品也接受） | 44 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二（名字写法） | 8 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 合计 | 52 | 不适用 |

两条规则都能接受的 key 记规则一：IMSLP 2 个；GiantMIDI 候选表（2026 年复现） 4 个；GiantMIDI 作者人工核对的作曲家表 0 个。

规则二按写法：

| 来源 | 写法 | key |
|---|---|---|
| IMSLP | 去掉中间名 | 35 |
| IMSLP | 去掉后缀 | 3 |
| GiantMIDI 候选表（2026 年复现） | 去掉中间名 | 40 |
| GiantMIDI 候选表（2026 年复现） | 第一个名写成首字母 | 2 |
| GiantMIDI 作者人工核对的作曲家表 | 去掉中间名 | 8 |

### 2.2 每条规则的结果

分母是这个来源现在没配上的全部 key，两条规则各算一遍，所以规则二这一列也包括规则一已经接受的 key。

| 来源 | 规则 | 结果 | key | 行 |
|---|---|---|---|---|
| IMSLP | 规则一 | MB 没有同名的 Person 或没标类型的 artist | 6,944 | 25,339 |
| IMSLP | 规则一 | MB 没有出生年 | 261 | 1,067 |
| IMSLP | 规则一 | 接受 | 170 | 885 |
| IMSLP | 规则一 | 对上不止一位，不接受 | 107 | 348 |
| IMSLP | 规则一 | 这位作曲家的作品一个年份都解析不出 | 79 | 146 |
| IMSLP | 规则一 | 最早的作品年份早于 MB 出生年 | 18 | 71 |
| IMSLP | 规则一 | 合计 | 7,579 | 27,856 |
| IMSLP | 规则二 | 生成不出新写法 | 5,585 | 20,577 |
| IMSLP | 规则二 | 新写法在 MB 里没有对上 Person 或没标类型的 artist | 1,554 | 5,758 |
| IMSLP | 规则二 | 对上不止一位，不接受 | 172 | 590 |
| IMSLP | 规则二 | MB 没有出生年 | 135 | 516 |
| IMSLP | 规则二 | 名字拆不开 | 46 | 131 |
| IMSLP | 规则二 | 接受 | 40 | 183 |
| IMSLP | 规则二 | 这位作曲家的作品一个年份都解析不出 | 36 | 80 |
| IMSLP | 规则二 | 最早的作品年份早于 MB 出生年 | 11 | 21 |
| IMSLP | 规则二 | 合计 | 7,579 | 27,856 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | MB 没有同名的 Person 或没标类型的 artist | 17,315 | 75,751 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 来源没有出生年 | 1,463 | 7,314 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 对上不止一位，不接受 | 365 | 1,593 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 接受 | 279 | 1,499 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | MB 没有出生年 | 75 | 718 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 年份冲突（阶段 1 的规则） | 11 | 65 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 合计 | 19,508 | 86,940 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 生成不出新写法 | 14,483 | 63,886 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 新写法在 MB 里没有对上 Person 或没标类型的 artist | 3,992 | 17,419 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 来源没有出生年 | 500 | 2,570 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 对上不止一位，不接受 | 453 | 2,383 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 接受 | 46 | 406 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | MB 没有出生年 | 27 | 245 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 年份冲突（阶段 1 的规则） | 7 | 31 |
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
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 接受 | 8 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 来源没有出生年 | 6 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 年份冲突（阶段 1 的规则） | 4 | 不适用 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 合计 | 1,207 | 不适用 |

### 2.3 对上不止一位的 key：候选有几位

| 来源 | 规则 | key | 2 位 | 3 位 | 4 到 5 位 | 6 到 10 位 | 11 位以上 | 最多 |
|---|---|---|---|---|---|---|---|---|
| IMSLP | 规则一 | 107 | 47 | 21 | 12 | 12 | 15 | 30 |
| IMSLP | 规则二 | 172 | 70 | 31 | 26 | 28 | 17 | 28 |
| GiantMIDI 候选表（2026 年复现） | 规则一 | 365 | 182 | 69 | 44 | 48 | 22 | 33 |
| GiantMIDI 候选表（2026 年复现） | 规则二 | 453 | 179 | 78 | 78 | 75 | 43 | 29 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一 | 9 | 3 | 3 | 1 | 2 | 0 | 8 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二 | 22 | 11 | 5 | 2 | 0 | 4 | 29 |

### 2.4 新接受的 key 和同来源另一个 key 配到同一位 MB 作曲家

共 5 个。可能是同一个人的两种写法，也可能有一个配错。

| 来源 | 新接受的 key | 同一位 MB 作曲家的另一个 key | MB 名字 | 规则 |
|---|---|---|---|---|
| IMSLP | Garcia Jr., José Maurício Nunes | Nunes Garcia, José Maurício | José Maurício Nunes Garcia | rule2 |
| IMSLP | Gottschalk, Louis Ferdinand | Gottschalk, Louis Moreau | Louis Moreau Gottschalk | rule2 |
| IMSLP | Itiberê II, Brasílio | Itiberê, Brasílio | Brasílio Itiberê | rule2 |
| IMSLP | Shaw, Oliver J. | Shaw, Oliver | Oliver Shaw | rule2 |
| GiantMIDI 候选表（2026 年复现） | Lindblad, Otto Jonas | Lindblad, Otto | Otto Lindblad | rule2 |

## 3. 和判断表核对

判断表 validation/unmatched_audit_judgments.csv 是聊天里的 Claude 凭名字、生卒年和曲目知识写的，没有逐个查证。人工核对表不在抽样报告里，判断表没有它的样本，这一节不适用。

### 3.1 IMSLP

判断为"是、很可能"的 key：

| 序号 | key | 判断 | 判断表写的 MB 作曲家 | 规则 | 写法 | gid 和判断表 | 没配上的原因 |
|---|---|---|---|---|---|---|---|
| 5 | Girtain IV, Edgar | 很可能 | Edgar Girtain | 没配上 |  |  | 规则一：MB 没有同名的 Person 或没标类型的 artist；规则二：MB 没有出生年 |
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

## 4. 抽样（每个来源、每条规则最多 30 个，种子 20261119）

不判断对错。来源的年份：IMSLP 是最早和最晚的作品年份，另外两个来源是生卒年。作品数括号里是 composer 关系的作品数。

### 4.1 IMSLP，规则一（同名，MB 名下没有作品也接受）（新接受 170 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Rigley, Brennen | 2019-2024 | 7 | Brennen Rigley | Person | 2002- | Detroit | 0（0） | 10 | 70241042-1035-4d9b-bb7b-e4e50ca39a83 | rule1 | name+sort_name |
| 2 | Sanchez de Fuentes, Eduardo | 1912-1912 | 2 | Eduardo Sánchez de Fuentes | Person | 1874-1944 | Cuba | 2（0） | 0 | 0959a23d-d1f2-4b71-bfff-13274d23762b | rule1 | name+sort_name |
| 3 | Vieuxtemps, Lucien | 1854-1888 | 3 | Lucien Vieuxtemps | Person | 1828-1901 | Belgium | 0（0） | 0 | 500acb54-c7f6-4783-ab19-bbdc076df119 | rule1 | name+sort_name |
| 4 | Gaillard, Marius-François | 1926-1927 | 2 | Marius-François Gaillard | Person | 1900-1973 | France | 2（0） | 0 | 48e02168-4aef-4cc9-81b8-b74634e68672 | rule1 | name+sort_name |
| 5 | Almeida, Irineu de | 1911-1919 | 4 | Irineu de Almeida | Person | 1862-1914 | Rio de Janeiro | 0（0） | 14 | b117b6db-766d-47a7-8713-0978d529e6ac | rule1 | name+sort_name |
| 6 | Gwynn Williams, William Sidney | 1924-1924 | 1 | William Sidney Gwynn Williams | Person | 1896-1978 | （空） | 0（0） | 1 | 9713bc4d-5374-4e80-980a-b949a1a0a932 | rule1 | name+sort_name |
| 7 | Stout, Alan | 1959-1959 | 1 | Alan Stout | Person | 1932-2018 | United States | 6（0） | 0 | b2460f61-ce81-4271-8539-220c4945027a | rule1 | name+sort_name |
| 8 | Petukhov, Mikhail | 1990-1990 | 1 | Михаил Петухов | Person | 1954- | Soviet Union | 0（0） | 36 | bc9b2d7c-4b10-4611-8967-fb430af04fac | rule1 | sort_name |
| 9 | Marrigues, Jean-Nicolas | 1820-2006 | 2 | Jean-Nicolas Marrigues | Person | 1757-1834 | France | 0（0） | 0 | 4edb3fc9-81d7-4b75-b5fc-60569b0ef81f | rule1 | name+sort_name |
| 10 | Bergson, Michał | 1839-1866 | 13 | Michał Bergson | Person | 1820-1898 | Poland | 0（0） | 10 | a0ab7f67-e79f-4b39-8def-b07af1d016ec | rule1 | name+sort_name |
| 11 | Höffer, Paul | 1937-1937 | 1 | Paul Höffer | Person | 1895-1949 | Germany | 0（0） | 0 | a0e15e40-1bf2-431e-a8b3-eac3aadd3c2b | rule1 | name+sort_name |
| 12 | Vetter, Hermann | 1915-1915 | 1 | Hermann Vetter | Person | 1859-1928 | Germany | 0（0） | 0 | 03597486-a66c-431f-a66a-49bd6b048735 | rule1 | name+sort_name |
| 13 | Barth, Hans | 1924-1924 | 1 | Hans Barth | Person | 1897-1956 | （空） | 0（0） | 0 | 1a5ccd61-c713-424c-a0f8-72d0271ef562 | rule1 | name+sort_name |
| 14 | Edelmann, Juan Federico | 1845-1845 | 1 | Juan Federico Edelmann | Person | 1795-1848 | Cuba | 0（0） | 0 | 4d2be968-6c1c-4c93-8a75-d9a046a382c6 | rule1 | name+sort_name |
| 15 | Ivry, Paul d' | 1888-1888 | 1 | Paul d’Ivry | Person | 1829-1903 | France | 0（0） | 0 | 609f8524-30c3-4440-a51d-8f94941aedb4 | rule1 | name |
| 16 | Bach, Christoph | 1862-1891 | 9 | Christoph Bach | Person | 1613-1661 | Germany | 0（0） | 0 | 7772b1ba-4e0d-4ac8-b961-b97dbc5b7a8e | rule1 | name+sort_name |
| 17 | Ritzen, Peter | 1991-1991 | 1 | Peter Ritzen | Person | 1956- | Belgium | 0（0） | 17 | a8b5bab9-697f-4812-997d-0e9a1980acc9 | rule1 | name+sort_name |
| 18 | Rotter, Ludwig | 1848-1848 | 1 | Ludwig Rotter | Person | 1810-1895 | Austria | 0（0） | 0 | 701a5831-3112-4aa9-9a68-6c3958610b99 | rule1 | name+sort_name |
| 19 | Lajarte, Théodore de | 1867-1867 | 1 | Théodore de Lajarte | Person | 1826-1890 | （空） | 1（0） | 0 | c6f626a3-f75f-4ae5-8188-524ddcbefee2 | rule1 | name+sort_name |
| 20 | Kaprál, Václav | 1912-1944 | 10 | Václav Kaprál | Person | 1889-1947 | Czechia | 0（0） | 0 | e1989a72-d04d-43f0-8914-fc06c7814240 | rule1 | name+sort_name |
| 21 | Stark, Christian | 2005-2012 | 3 | Christian Stark | Person | 1968- | Germany | 0（0） | 206 | 3f2f749f-a787-4e89-b196-1b36bc201834 | rule1 | name+sort_name |
| 22 | Simon, James | 1905-1926 | 3 | James Simon | Person | 1880-1944 | Germany | 0（0） | 0 | 3717a2a5-9f24-4357-bd08-2c682186c0b1 | rule1 | name+sort_name |
| 23 | Zerrahn, Carl | 1850-1860 | 3 | Carl Zerrahn | Person | 1826-1909 | Malchow | 0（0） | 0 | 64bd9cfd-48b4-4a27-9c1e-04fa52cf4f47 | rule1 | name+sort_name |
| 24 | Wehrli, Werner | 1923-1940 | 4 | Werner Wehrli | Person | 1892-1944 | Switzerland | 0（0） | 0 | c1c5cc4a-df7d-48c4-ac26-c263907baf1f | rule1 | name+sort_name |
| 25 | Adams, Mrs. Crosby | 1894-1908 | 5 | Juliet Graves Adams | Person | 1858-1951 | United States | 0（0） | 0 | 8590806f-bb9b-43be-bcd0-9a566f22b340 | rule1 | alias |
| 26 | Gerdes, Federico | 1948-1950 | 2 | Federico Gerdes | Person | 1873-1953 | Peru | 0（0） | 0 | 8215756a-1d60-499a-8dc0-66009fa018b7 | rule1 | name+sort_name |
| 27 | Garban, Lucien | 1928-1928 | 4 | Lucien Garban | Person | 1877-1959 | France | 12（0） | 5 | 8a33a0ee-a877-492e-b824-0f9c40a3e8fb | rule1 | name+sort_name |
| 28 | Righetti, Benjamin | 2009-2021 | 3 | Benjamin Righetti | Person | 1982- | Switzerland | 0（0） | 66 | c9ee3f30-6b0b-4792-b82b-6af7c3b2a60d | rule1 | name+sort_name |
| 29 | Bersanetti, Gianluca | 2000-2008 | 6 | Gianluca Bersanetti | Person | 1964- | Italy | 0（0） | 0 | 9aa869c8-37f6-485d-b011-09180a7863ad | rule1 | name+sort_name |
| 30 | Droste-Hülshoff, Annette von | 1877-1877 | 1 | Annette von Droste-Hülshoff | Person | 1797-1848 | Germany | 30（0） | 38 | 7dcbc492-6723-49a0-a3f0-8142c427e476 | rule1 | name |

### 4.2 IMSLP，规则二（名字写法）（新接受 38 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Stith, David Joseph | 1989-2020 | 6 | DM Stith | Person | 1980- | Rochester | 3（1） | 154 | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | rule2 | drop_middle: David Stith |
| 2 | Vaughan, David H. | 2020-2020 | 2 | David Vaughan | Person | 1924-2017 | United States | 0（0） | 1 | cdfcd203-e5a9-4aa2-958f-86becb7fafd7 | rule2 | drop_middle: David Vaughan |
| 3 | Hering, Karl Friedrich | 1858-1869 | 5 | Karl Hering | Person | 1819-1889 | （空） | 1（0） | 0 | 878ae19c-0a1b-4fc0-b72d-64c9af0b769f | rule2 | drop_middle: Karl Hering |
| 4 | Bainton, Edgar Leslie | 1912-1924 | 6 | Edgar Bainton | Person | 1880-1956 | United Kingdom | 56（56） | 3 | 15970f86-b7ba-498a-9958-70f1b3d735bf | rule2 | drop_middle: Edgar Bainton |
| 5 | Itiberê II, Brasílio | 1940-1940 | 1 | Brasílio Itiberê | Person | 1846-1913 | Brazil | 1（1） | 0 | f1879272-1e48-45cf-9cc5-a6c3ccc1835a | rule2 | drop_suffix: Brasílio Itiberê |
| 6 | Siegling, Marie Regina | 1845-1845 | 1 | Marie Siegling | Person | 1824-1920 | United States | 0（0） | 0 | 114f8afb-46b7-419a-aa40-79813a3b3b24 | rule2 | drop_middle: Marie Siegling |
| 7 | Müller, Carl Friedrich | 1824-1825 | 2 | Carl Müller | Person | 1818-1894 | Germany | 0（0） | 0 | e95853aa-2cdf-4a99-967f-17faab36f827 | rule2 | drop_middle: Carl Müller |
| 8 | Shaw, Oliver J. | 1857-1857 | 3 | Oliver Shaw | Person | 1779-1848 | United States | 1（1） | 0 | 5fff6e65-1f34-4d7b-ac50-2508fce0c6f6 | rule2 | drop_middle: Oliver Shaw |
| 9 | Webbe Jr., Samuel | 1806-1806 | 2 | Samuel Webbe | Person | 1740-1816 | United Kingdom | 14（11） | 1 | 7233f133-37fa-42dd-bb53-a0e3111f06e4 | rule2 | drop_suffix: Samuel Webbe |
| 10 | Elorduy, Ernesto Medina | 1890-1903 | 7 | Ernesto Elorduy | Person | 1855-1913 | Mexico | 4（4） | 0 | c23c9b96-3ed3-4fe8-901f-9aa9d0234dd4 | rule2 | drop_middle: Ernesto Elorduy |
| 11 | Koch, Wilhelmina Amalie | 1884-1884 | 1 | Wilhelmina Koch | Person | 1845-1924 | Germany | 1（1） | 0 | 1a6d2a6f-7ab8-4301-bbf0-e4ce7d751ad3 | rule2 | drop_middle: Wilhelmina Koch |
| 12 | Steinert, Alexander Lang | 1916-1918 | 2 | Alexander Steinert | Person | 1900-1982 | （空） | 0（0） | 25 | 29cbb593-ee58-4ec1-96e7-0d060364a71b | rule2 | drop_middle: Alexander Steinert |
| 13 | Mayerl, Billy Joseph | 1919-1956 | 48 | Billy Mayerl | Person | 1902-1959 | United Kingdom | 105（104） | 79 | 91b9ead1-d35c-4f78-9934-922d23aecd72 | rule2 | drop_middle: Billy Mayerl |
| 14 | Pisk, Paul Amadeus | 1942-1942 | 1 | Paul Pisk | Person | 1893-1990 | Austria | 0（0） | 0 | 5ca0b014-75d3-420b-aea0-ed7b421c016a | rule2 | drop_middle: Paul Pisk |
| 15 | Dabney, Ford T. | 1910-1910 | 4 | Ford Dabney | Person | 1883-1958 | United States | 4（4） | 6 | 33a49f1f-b236-4781-921c-c8abbb6ffc09 | rule2 | drop_middle: Ford Dabney |
| 16 | Foley, Daniel Charles | 1973-1981 | 2 | Daniel Foley | Person | 1952- | Canada | 10（10） | 0 | 0c94af00-54b4-46f7-a648-b63593f6ec43 | rule2 | drop_middle: Daniel Foley |
| 17 | Araújo, Pedro Veríssimo de | 1907-1907 | 1 | Pedro de Araújo | Person | 1640-1705 | Portugal | 13（13） | 0 | c764304f-9aa9-4c52-9926-b69dce74b883 | rule2 | drop_middle: Pedro de Araújo |
| 18 | Zeckwer, Camille W. | 1921-1921 | 4 | Camille Zeckwer | Person | 1875-1924 | United States | 0（0） | 0 | 60a641be-067a-4ab2-9638-f9a3e28c9feb | rule2 | drop_middle: Camille Zeckwer |
| 19 | Hoffmann, Norbert Rudolf | 2009-2009 | 3 | Norbert Hoffmann | Person | 1916-2011 | Luxembourg | 0（0） | 7 | 83e9397a-8e81-45e1-95e7-2286ce0e8120 | rule2 | drop_middle: Norbert Hoffmann |
| 20 | Wiggins, Thomas "Blind Tom" | 1858-1899 | 18 | Blind Tom Wiggins | Person | 1849-1908 | United States | 2（2） | 0 | 9ff6bad4-b827-481c-bf10-4d7278ef743f | rule2 | drop_middle: Thomas Wiggins |
| 21 | Garcia Jr., José Maurício Nunes | 1831-1831 | 1 | José Maurício Nunes Garcia | Person | 1767-1830 | Brazil | 28（28） | 73 | 94b64e5c-8f12-4886-b7f6-b5262c24257e | rule2 | drop_suffix: José Maurício Nunes Garcia |
| 22 | Morris, Trevor M. | 2011-2011 | 5 | Trevor Morris | Person | 1970- | Canada | 767（766） | 1,589 | b8634d0b-e1f8-4671-9ed9-21e9a03973ed | rule2 | drop_middle: Trevor Morris |
| 23 | Dorn, Heinrich Ludwig Egmont | 1832-1836 | 4 | Heinrich Dorn | Person | 1804-1892 | Germany | 0（0） | 0 | 45f1773a-21f3-4ceb-9757-a9210b1a8e1b | rule2 | drop_middle: Heinrich Dorn |
| 24 | Okonsar, Mehmet K. | 1986-2019 | 8 | David Ezra Okonşar | Person | 1961- | Belgium | 0（0） | 1 | 68f1c5c1-f1af-4844-95a2-bf0adbcd1560 | rule2 | drop_middle: Mehmet Okonsar |
| 25 | Hier, Ethel Glenn | 1938-1938 | 2 | Ethel Hier | Person | 1889-1971 | United States | 2（2） | 0 | 0c86433a-2d2f-45dc-a4cd-aab974b0487d | rule2 | drop_middle: Ethel Hier |
| 26 | Bastos, Francisco de Paula | 1903-1903 | 8 | Francisco Bastos | Person | 1864-1901 | （空） | 1（0） | 0 | 727b15b9-4312-4c96-a79c-7d1e620ee0df | rule2 | drop_middle: Francisco Bastos |
| 27 | Grinholc, Piotr Fryderyk | 2024-2024 | 3 | Piotr Grinholc | Person | 1966- | （空） | 0（0） | 0 | 72b7841d-d13d-49a8-b15a-90a7165c8ee2 | rule2 | drop_middle: Piotr Grinholc |
| 28 | Elkus, Jonathan Britton | 1970-1970 | 1 | Jonathan Elkus | Person | 1931- | United States | 12（0） | 0 | 7bc86957-f5f5-44dd-843a-ce72e527d575 | rule2 | drop_middle: Jonathan Elkus |
| 29 | Welsman, Frank Squire | 1896-1900 | 3 | Frank Welsman | Person | 1873-1952 | Canada | 0（0） | 0 | d853f6bf-60b3-464f-8797-36797786a25c | rule2 | drop_middle: Frank Welsman |
| 30 | Barton, Marmaduke Miller | 1921-1923 | 2 | Marmaduke Barton | Person | 1865-1938 | United Kingdom | 0（0） | 0 | 3e4cd9b3-e97c-48bb-9828-b607e4130096 | rule2 | drop_middle: Marmaduke Barton |

### 4.3 GiantMIDI 候选表（2026 年复现），规则一（同名，MB 名下没有作品也接受）（新接受 279 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Steinbach, Emil | 1849-1919 | 1 | Emil Steinbach | Person | 1849-1919 | Germany | 1（0） | 0 | e959834c-cd79-4457-b71e-34983a27702b | rule1 | name+sort_name |
| 2 | Verne-Bredt, Alice | 1864-1958 | 1 | Alice Verne-Bredt | Person | 1864-1958 | United Kingdom | 0（0） | 0 | dc127b34-ec7a-40c8-8378-a315fbc01200 | rule1 | name+sort_name |
| 3 | Hansen, Christian Julius | 1814-1875 | 9 | Christian Julius Hansen | Person | 1814-1875 | Denmark | 0（0） | 0 | e1fafe43-a215-4cd5-a570-4f30636651ab | rule1 | name+sort_name |
| 4 | Bachrich, Sigismund | 1841-1913 | 2 | Sigismund Bachrich | Person | 1841-1913 | Hungary | 2（0） | 0 | 3850dca0-a666-41c3-aaad-3aeea6da4210 | rule1 | name+sort_name |
| 5 | Janis, Elsie | 1889-1956 | 3 | Elsie Janis | Person | 1889-1956 | United States | 2（0） | 1 | df32f18e-dc0e-4458-994a-c1e9d40443aa | rule1 | name+sort_name |
| 6 | Scandello, Antonio | 1517-1580 | 6 | Antonio Scandello | Person | 1517-1580 | Italy | 0（0） | 4 | defa3121-ad00-48b8-8ab9-29df118fd587 | rule1 | name+sort_name |
| 7 | Ohman, Phil | 1896-1954 | 2 | Phil Ohman | Person | 1896-1954 | United States | 4（0） | 4 | 0a1b2caf-6a2e-4690-83e6-37049016f050 | rule1 | name+sort_name |
| 8 | Bigot, Marie | 1786-1820 | 3 | Marie Bigot | Person | 1786-1820 | France | 0（0） | 1 | ebcfd4c2-4d96-4748-98cd-7924b441a159 | rule1 | name+sort_name |
| 9 | Kaprál, Václav | 1889-1947 | 13 | Václav Kaprál | Person | 1889-1947 | Czechia | 0（0） | 0 | e1989a72-d04d-43f0-8914-fc06c7814240 | rule1 | name+sort_name |
| 10 | Bernard, Al | 1888-1949 | 1 | Al Bernard | Person | 1888-1949 | United States | 3（0） | 48 | aa74f356-03e8-4ffb-b0ae-238f153dd691 | rule1 | name+sort_name |
| 11 | Gastinel, Léon | 1823-1906 | 5 | Léon Gastinel | Person | 1823-1906 | France | 0（0） | 0 | 2e2744b2-06b0-4145-b196-ab847ac13a11 | rule1 | name+sort_name |
| 12 | Kopřiva, Václav Jan | 1708-1789 | 1 | Václav Jan Kopřiva | Person | 1708-1789 | Czechia | 0（0） | 0 | 063853bf-9db0-45a8-8564-d5c83d735024 | rule1 | name+sort_name |
| 13 | Barret, Apollon Marie-Rose | 1804-1879 | 3 | Apollon Barret | Person | 1804-1879 | United Kingdom | 0（0） | 0 | fb139574-3b49-4439-9156-0aa8ce201a91 | rule1 | alias |
| 14 | Struther, Jan | 1901-1953 | 1 | Jan Struther | Person | 1901-1953 | United Kingdom | 3（0） | 1 | e5fb20c0-6698-4381-a891-869c99d8da94 | rule1 | name+sort_name |
| 15 | Vallombrosa, Amédée de | 1880-1914 | 1 | Amédée de Vallombrosa | Person | 1880-1968 | France | 0（0） | 0 | a170eb0b-3b90-4a26-b597-0878f3c45c1b | rule1 | name+sort_name |
| 16 | Mazellier, Jules | 1879-1959 | 2 | Jules Mazellier | Person | 1879-1959 | France | 0（0） | 0 | 0c0ee1ed-dec0-4008-8e76-36ef61ba82ee | rule1 | name+sort_name |
| 17 | Lamote de Grignon, Joan | 1872-1949 | 7 | Joan Lamote de Grignon | Person | 1872-1949 | Spain | 4（0） | 0 | d784eddc-9aa1-449b-91e7-3b4d2956028b | rule1 | name+sort_name |
| 18 | Blahetka, Leopoldine | 1809-1885 | 21 | Leopoldine Blahetka | Person | 1809-1885 | Austria | 1（0） | 0 | b854354f-b282-47bf-b773-5f369b93081b | rule1 | name+sort_name |
| 19 | Amodei, Cataldo | 1649-1693 | 1 | Cataldo Amodei | Person | 1649-1693 | Sciacca | 0（0） | 6 | bd252d4a-6b0f-465c-b72a-b016cc6f858b | rule1 | name+sort_name |
| 20 | Hekking, André | 1866-1925 | 1 | André Hekking | Person | 1866-1925 | France | 0（0） | 0 | 3f5cc36c-54b4-442d-b8bb-1615cb31528f | rule1 | name+sort_name |
| 21 | Havergal, Frances Ridley | 1836-1879 | 2 | Frances Ridley Havergal | Person | 1836-1879 | United Kingdom | 6（0） | 0 | c03b690e-56f2-4159-baee-2b785c03904c | rule1 | name+sort_name |
| 22 | Squire, William Barclay | 1885-1927 | 1 | William Barclay Squire | Person | 1855-1927 | United Kingdom | 1（0） | 0 | 09c6d85e-7720-42a4-9c63-264757363c42 | rule1 | name+sort_name |
| 23 | Bottini, Marianna | 1802-1858 | 1 | Marianna Bottini | Person | 1802-1858 | Italy | 0（0） | 0 | 2f18c921-1285-4274-a7a7-5e5a2c8ab42d | rule1 | name+sort_name |
| 24 | Fisher, Edward | 1848-1913 | 2 | Edward Fisher | Person | 1848-1913 | Canada | 0（0） | 0 | 1384a7be-341f-460f-bb4d-dfec5a3fe1d5 | rule1 | name+sort_name |
| 25 | Manari, Raffaele | 1887-1933 | 4 | Raffaele Manari | Person | 1887-1933 | （空） | 0（0） | 1 | 9d7d1b63-fc63-48a8-909d-0b063918be86 | rule1 | name+sort_name |
| 26 | Peralta, Ángela | 1845-1883 | 6 | Ángela Peralta | Person | 1845-1883 | Mexico | 0（0） | 0 | 213eb1e9-41a2-4d65-b62a-f9c22b7189e4 | rule1 | name+sort_name |
| 27 | Allix, Paul | 1888-1960 | 4 | Paul Allix | Person | 1888-1966 | France | 0（0） | 0 | 3d1ec371-95f0-4c21-bfe8-3021d46ce5f1 | rule1 | name+sort_name |
| 28 | Dupuis, Albert | 1877-1967 | 17 | Albert Dupuis | Person | 1877-1967 | Belgium | 0（0） | 1 | d03459dc-7b43-4e2b-aa58-b54bc4919e79 | rule1 | name+sort_name |
| 29 | Werrenrath, Reinald | 1883-1953 | 2 | Reinald Werrenrath | Person | 1883-1953 | United States | 0（0） | 10 | 049006f2-7757-4589-9576-72c93fa9b1cf | rule1 | name+sort_name |
| 30 | Lévy, Heniot | 1879-1945 | 2 | Heniot Levy | Person | 1879-1945 | United States | 0（0） | 0 | 4ca7bfbe-6417-41ec-8c83-78add144afe0 | rule1 | name+sort_name |

### 4.4 GiantMIDI 候选表（2026 年复现），规则二（名字写法）（新接受 42 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Rusca, Claudia Francesca | 1593-1676 | 2 | Claudia Rusca | Person | 1593-1676 | Italy | 0（0） | 1 | 78271818-f824-449c-83f0-3a977b40104e | rule2 | drop_middle: Claudia Rusca |
| 2 | Stockhausen, Julius Christian | 1826-1906 | 1 | Julius Stockhausen | Person | 1826-1906 | Germany | 0（0） | 0 | f391344e-5cae-43b8-a9e4-1f060e1de4e6 | rule2 | drop_middle: Julius Stockhausen |
| 3 | Whitlock, Percy William | 1903-1946 | 10 | Percy Whitlock | Person | 1903-1946 | United Kingdom | 45（43） | 2 | 6943f7da-a666-4670-98c3-72da385afa6b | rule2 | drop_middle: Percy Whitlock |
| 4 | Hier, Ethel Glenn | 1889-1971 | 3 | Ethel Hier | Person | 1889-1971 | United States | 2（2） | 0 | 0c86433a-2d2f-45dc-a4cd-aab974b0487d | rule2 | drop_middle: Ethel Hier |
| 5 | Ball, Ernest Roland | 1878-1927 | 59 | Ernest R. Ball | Person | 1878-1927 | United States | 11（9） | 4 | 1fa2f756-833c-4367-b2b2-70f214da29b3 | rule2 | drop_middle: Ernest Ball |
| 6 | Kelley, Daniel E. | 1843-1905 | 1 | Daniel Kelley | （没有标类型） | 1845-1905 | （空） | 5（5） | 131 | ebf5dc2e-a8c1-45bd-be2c-1af4a7570f39 | rule2 | drop_middle: Daniel Kelley |
| 7 | Pisk, Paul Amadeus | 1893-1990 | 2 | Paul Pisk | Person | 1893-1990 | Austria | 0（0） | 0 | 5ca0b014-75d3-420b-aea0-ed7b421c016a | rule2 | drop_middle: Paul Pisk |
| 8 | Naylor, Edward Woodall | 1867-1934 | 1 | Edward Naylor | Person | 1867-1934 | United Kingdom | 6（6） | 0 | ff933c73-dffa-44e7-b210-2c9a46222c77 | rule2 | drop_middle: Edward Naylor |
| 9 | Bevan, Frederick Charles | 1856-1939 | 3 | Frederick Bevan | Person | 1856-1939 | （空） | 4（4） | 0 | 64a93018-b59b-4551-b11f-8f9ccbf696a9 | rule2 | drop_middle: Frederick Bevan |
| 10 | Kilpinen, Yrjö Henrik | 1892-1959 | 7 | Yrjö Kilpinen | Person | 1892-1959 | Finland | 69（69） | 1 | 43ef6318-4002-435e-8b85-9c5fcc00cc75 | rule2 | drop_middle: Yrjö Kilpinen |
| 11 | Wood, Henry Joseph | 1869-1944 | 1 | Sir Henry Wood | Person | 1869-1944 | United Kingdom | 82（7） | 32 | 9c1a1171-1c95-472e-bb1f-9da89d19ea4a | rule2 | drop_middle: Henry Wood |
| 12 | Matos Rodríguez, Gerardo Hernán | 1897-1948 | 1 | Gerardo Matos Rodríguez | Person | 1897-1948 | Uruguay | 14（14） | 17 | c89b768a-c92d-47c2-b97b-f5bbc732955c | rule2 | drop_middle: Gerardo Matos Rodríguez |
| 13 | Zeckwer, Camille W. | 1875-1924 | 5 | Camille Zeckwer | Person | 1875-1924 | United States | 0（0） | 0 | 60a641be-067a-4ab2-9638-f9a3e28c9feb | rule2 | drop_middle: Camille Zeckwer |
| 14 | Dorn, Heinrich Ludwig Egmont | 1800-1892 | 6 | Heinrich Dorn | Person | 1804-1892 | Germany | 0（0） | 0 | 45f1773a-21f3-4ceb-9757-a9210b1a8e1b | rule2 | drop_middle: Heinrich Dorn |
| 15 | Supriani, Francesco Paolo | 1678-1753 | 2 | Francesco Paolo Supriano | Person | 1678-1753 | Italy | 42（42） | 0 | 31729fa1-04f3-4d30-b859-0dc72b3290d4 | rule2 | drop_middle: Francesco Supriani |
| 16 | Goetz, Edward Ray | 1886-1954 | 4 | E. Ray Goetz | Person | 1886-1954 | United States | 10（5） | 0 | 3435ef50-2424-42c2-9af5-21c507acdbfa | rule2 | first_initial: E. Ray Goetz |
| 17 | Bainton, Edgar Leslie | 1880-1956 | 13 | Edgar Bainton | Person | 1880-1956 | United Kingdom | 56（56） | 3 | 15970f86-b7ba-498a-9958-70f1b3d735bf | rule2 | drop_middle: Edgar Bainton |
| 18 | Lindblad, Otto Jonas | 1809-1864 | 1 | Otto Lindblad | Person | 1809-1864 | Sweden | 8（8） | 0 | 4a9c48dd-8c2a-4a32-ad4e-fb99b2815f36 | rule2 | drop_middle: Otto Lindblad |
| 19 | Josten, Werner Erich | 1885-1963 | 4 | Werner Josten | Person | 1885-1963 | Germany | 6（6） | 0 | 39a0cc36-57e0-4de5-a360-3d423d64bc99 | rule2 | drop_middle: Werner Josten |
| 20 | Weiß, Johann Baptist | 1824-1896 | 2 | Johann Weiß | Person | 1978- | （空） | 0（0） | 11 | 86e06d9c-4852-4445-a829-064f1832cb10 | rule2 | drop_middle: Johann Weiß |
| 21 | Gorski, Konstanty Antoni | 1859-1924 | 1 | Konstanty Gorski | Person | 1859-1924 | Poland | 1（1） | 0 | 084a607f-a4cc-41ce-bf0f-644e747aff6b | rule2 | drop_middle: Konstanty Gorski |
| 22 | Pease, Alfred Humphries | 1838-1882 | 38 | Alfred Pease | Person | 1838-1882 | （空） | 2（2） | 2 | d7f0a7a2-c3db-42f9-9c99-566d452d7f12 | rule2 | drop_middle: Alfred Pease |
| 23 | Sloane, Alfred Baldwin | 1872-1925 | 14 | A. Baldwin Sloane | Person | 1873-1925 | United States | 5（4） | 0 | 61e2954e-3b94-486a-8d3e-c8ea24e504ba | rule2 | first_initial: A. Baldwin Sloane |
| 24 | Nyegaard, Cora Petronelle | 1812-1891 | 1 | Cora Nyegaard | Person | 1812-1891 | （空） | 0（0） | 0 | 380db461-612b-490c-ac3c-de4fb306c9e1 | rule2 | drop_middle: Cora Nyegaard |
| 25 | Drdla, František Alois | 1868-1944 | 105 | František Drdla | Person | 1868-1944 | Czechia | 4（4） | 3 | 04616df7-a1ed-4b51-a91f-a2c4875fab8c | rule2 | drop_middle: František Drdla |
| 26 | Welsman, Frank Squire | 1873-1952 | 3 | Frank Welsman | Person | 1873-1952 | Canada | 0（0） | 0 | d853f6bf-60b3-464f-8797-36797786a25c | rule2 | drop_middle: Frank Welsman |
| 27 | Ouseley, Frederick Arthur Gore | 1825-1889 | 7 | Frederick Ouseley | Person | 1825-1889 | United Kingdom | 13（13） | 2 | fc6a5400-fe8f-4db3-bfae-5948b8aaeb26 | rule2 | drop_middle: Frederick Ouseley |
| 28 | Siegling, Marie Regina | 1824-1919 | 1 | Marie Siegling | Person | 1824-1920 | United States | 0（0） | 0 | 114f8afb-46b7-419a-aa40-79813a3b3b24 | rule2 | drop_middle: Marie Siegling |
| 29 | Johnson, Ashley S. | 1857-1925 | 1 | Ashley Johnson | Person | 1983- | United States | 0（0） | 50 | 9df2465a-62a0-40dd-91db-f99558912858 | rule2 | drop_middle: Ashley Johnson |
| 30 | Gatty, Nicholas Comyn | 1874-1946 | 1 | Nicholas Gatty | Person | 1874-1946 | United Kingdom | 3（3） | 0 | 57048445-5591-42ae-b808-fe6ebbcd0e3a | rule2 | drop_middle: Nicholas Gatty |

### 4.5 GiantMIDI 作者人工核对的作曲家表，规则一（同名，MB 名下没有作品也接受）（新接受 44 个，列 30 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Mykola Vilinsky | 1888-1956 |  | Микола Вілінський | Person | 1888-1956 | Ukraine | 0（0） | 0 | e2995e49-aed4-4646-9706-48a0793d9e1a | rule1 | sort_name |
| 2 | Peter Ritzen | 1956-2019 |  | Peter Ritzen | Person | 1956- | Belgium | 0（0） | 17 | a8b5bab9-697f-4812-997d-0e9a1980acc9 | rule1 | name+sort_name |
| 3 | Tui St. George Tucker | 1924-2004 |  | Tui St. George Tucker | Person | 1924-2004 | United States | 0（0） | 4 | 507a56d6-0e6d-4402-9453-9f465aea460e | rule1 | name+sort_name |
| 4 | Geert Van Hoorick | 1968-- |  | Geert Van Hoorick | Person | 1968- | Belgium | 0（0） | 0 | 048ef81a-f138-4657-8586-b65b91c08d96 | rule1 | name |
| 5 | Adrian Dahl | 1864-1935 |  | Adrian Dahl | Person | 1864-1935 | （空） | 0（0） | 1 | e8dd750c-4c5b-4688-a93d-f1810eee9334 | rule1 | name+sort_name |
| 6 | Grigor Iliev | 1977-- |  | Grigor Iliev | Person | 1977- | Bulgaria | 0（0） | 7 | ac637066-46d9-46d6-8df0-1ff790714396 | rule1 | name+sort_name |
| 7 | Sigurd Berge | 1929-2002 |  | Sigurd Berge | Person | 1929-2002 | Norway | 0（0） | 7 | 4b636d1e-5e9b-48c1-9961-185301bdb4b8 | rule1 | name+sort_name |
| 8 | Mauro Schiavone | 1975-- |  | Mauro Schiavone | Person | 1975- | Italy | 0（0） | 74 | 8bee0096-4723-47d7-8a98-0d36a873202b | rule1 | name+sort_name |
| 9 | Leonid Nikolayev | 1878-1942 |  | Leonid Nikolayev | Person | 1878-1942 | Russia | 0（0） | 2 | b76c1fe9-1f8d-4a3c-9790-7f0bc6d42737 | rule1 | name+sort_name |
| 10 | Albin Fries | 1955-- |  | Albin Fries | Person | 1955- | Austria | 0（0） | 21 | 90eb69df-68a7-4d1b-a00a-f47e4a8b4f5f | rule1 | name+sort_name |
| 11 | Henri Rosellen | 1811-1876 |  | Henri Rosellen | Person | 1811-1876 | Paris | 0（0） | 0 | eee27791-e3e8-4beb-83ca-143cf97208d7 | rule1 | name+sort_name |
| 12 | Semyon Panchenko | 1867-1937 |  | Семён Панченко | Person | 1867-1937 | Russia | 0（0） | 1 | b722a994-133d-4d81-a380-93f41ee587ed | rule1 | sort_name |
| 13 | Francesco Bianciardi | 1570-1607 |  | Francesco Bianciardi | Person | 1570-1607 | Italy | 0（0） | 0 | a91920dc-82b2-4628-9837-3975f2da9c92 | rule1 | name+sort_name |
| 14 | Shigeru Kan-no | 1959-- |  | 菅野茂 | Person | 1959- | Japan | 0（0） | 0 | 86270926-f037-49f0-b1d3-df1305ce0f6c | rule1 | sort_name |
| 15 | Federico Moretti | 1769-1839 |  | Federico Moretti | Person | 1765-1838 | （空） | 0（0） | 6 | 733bdb41-4c5d-415a-8ee1-c7b6a6de8cad | rule1 | name+sort_name |
| 16 | Adhemar Decq | 1850-1925 |  | Adhémar Decq | Person | 1850-1925 | France | 0（0） | 0 | 0153d01f-07d6-454c-bc43-ba39a8fb9822 | rule1 | name+sort_name |
| 17 | Jeff Manookian | 1953-- |  | Jeff Manookian | Person | 1953- | United States | 0（0） | 5 | 2746d98f-2bf3-47dc-a5b7-1f7de484cd7d | rule1 | name+sort_name |
| 18 | Giovanni Battista Casali | 1715-1792 |  | Giovanni Battista Casali | Person | 1715-1792 | Italy | 0（0） | 4 | 663418f4-f7e9-4538-852e-cadfec80c87b | rule1 | name+sort_name |
| 19 | Tomás Damas | 1825-1890 |  | Tomás Damas | Person | 1825-1890 | Spain | 0（0） | 1 | 486ed9ad-3310-452f-9a79-6b9c0ae0af61 | rule1 | name+sort_name |
| 20 | Ferdinand Quentin Dulcken | 1837-1901 |  | Ferdinand Quentin Dulcken | Person | 1837-1901 | United States | 1（0） | 0 | 7b86b8ed-53b3-4e4c-9f5c-ab6a584b8f83 | rule1 | name+sort_name |
| 21 | Michał Bergson | 1820-1898 |  | Michał Bergson | Person | 1820-1898 | Poland | 0（0） | 10 | a0ab7f67-e79f-4b39-8def-b07af1d016ec | rule1 | name+sort_name |
| 22 | Youmei Xiao | 1884-1940 |  | Youmei Xiao | Person | 1884-1940 | China | 0（0） | 0 | 522d69f3-9630-4772-9db1-024b0bfcc61d | rule1 | name+sort_name |
| 23 | Konrad Friedrich Noetel | 1903-1947 |  | Konrad Friedrich Noetel | Person | 1903-1947 | Germany | 0（0） | 0 | 6a83163a-f276-4397-a5e0-fcb8b0657b6e | rule1 | name+sort_name |
| 24 | Edward Joseph Collins | 1886-1951 |  | Edward Joseph Collins | Person | 1886-1951 | United States | 0（0） | 0 | 37b1bd47-2dd4-4de2-9cb1-fbbfec61ba6e | rule1 | name+sort_name |
| 25 | Werner Wehrli | 1892-1944 |  | Werner Wehrli | Person | 1892-1944 | Switzerland | 0（0） | 0 | c1c5cc4a-df7d-48c4-ac26-c263907baf1f | rule1 | name+sort_name |
| 26 | Théodore Lack | 1846-1921 |  | Théodore Lack | Person | 1846-1921 | France | 0（0） | 0 | 3f16f651-7127-4228-b389-13ae01782f3f | rule1 | name+sort_name |
| 27 | Emil Kronke | 1865-1938 |  | Emil Kronke | Person | 1865-1938 | （空） | 0（0） | 0 | a6108409-0860-4eec-b23d-6be73510d376 | rule1 | name+sort_name |
| 28 | Khayyam Mirzazade | 1935-2018 |  | Xəyyam Mirzəzadə | Person | 1935-2018 | Soviet Union | 0（0） | 0 | 18ee48ed-7981-4331-98ee-3d33e1ebb66c | rule1 | alias+sort_name |
| 29 | Mathilde Marchesi | 1821-1913 |  | Mathilde Marchesi | Person | 1821-1913 | Germany | 0（0） | 0 | eaa2dd18-81ed-4742-b503-d455f176b9e3 | rule1 | alias+name+sort_name |
| 30 | Jean Becker | 1833-1884 |  | Jean Becker | Person | 1833-1884 | Germany | 1（0） | 0 | 7c5a7056-5807-4a0a-896f-1c925d49eae9 | rule1 | name+sort_name |

### 4.6 GiantMIDI 作者人工核对的作曲家表，规则二（名字写法）（新接受 8 个，列 8 个）

| 序号 | 来源的名字 | 来源的年份 | n_rows | MB 名字 | 类型 | MB 生卒年 | area | 作品数 | 录音数 | gid | 规则 | 写法 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Werner Erich Josten | 1885-1963 |  | Werner Josten | Person | 1885-1963 | Germany | 6（6） | 0 | 39a0cc36-57e0-4de5-a360-3d423d64bc99 | rule2 | drop_middle: Werner Josten |
| 2 | Leo A. Kempinski | 1891-1958 |  | Leo Kempinski | Person | 1891-1958 | （空） | 0（0） | 0 | 57ee9d57-39cf-47a1-bcc7-f77a36a6cb95 | rule2 | drop_middle: Leo Kempinski |
| 3 | František Alois Drdla | 1868-1944 |  | František Drdla | Person | 1868-1944 | Czechia | 4（4） | 3 | 04616df7-a1ed-4b51-a91f-a2c4875fab8c | rule2 | drop_middle: František Drdla |
| 4 | Mehmet K. Okonsar | 1961-- |  | David Ezra Okonşar | Person | 1961- | Belgium | 0（0） | 1 | 68f1c5c1-f1af-4844-95a2-bf0adbcd1560 | rule2 | drop_middle: Mehmet Okonsar |
| 5 | David Joseph Stith | 1969-- |  | DM Stith | Person | 1980- | Rochester | 3（1） | 154 | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | rule2 | drop_middle: David Stith |
| 6 | Billy Joseph Mayerl | 1902-1959 |  | Billy Mayerl | Person | 1902-1959 | United Kingdom | 105（104） | 79 | 91b9ead1-d35c-4f78-9934-922d23aecd72 | rule2 | drop_middle: Billy Mayerl |
| 7 | Ernesto Medina Elorduy | 1855-1913 |  | Ernesto Elorduy | Person | 1855-1913 | Mexico | 4（4） | 0 | c23c9b96-3ed3-4fe8-901f-9aa9d0234dd4 | rule2 | drop_middle: Ernesto Elorduy |
| 8 | Edgar Leslie Bainton | 1880-1956 |  | Edgar Bainton | Person | 1880-1956 | United Kingdom | 56（56） | 3 | 15970f86-b7ba-498a-9958-70f1b3d735bf | rule2 | drop_middle: Edgar Bainton |

## 5. 覆盖率

分母和现有报告相同：作曲家 key 排除非人名，行也排除非人名。"现在"是旧对照表；人工核对表的"现在"是 out/bias_chapter/nationality_comparison.md 借桥连出的结果，"加上新规则后"是这次用它自己的名字、不借桥的结果。

| 来源 | 作曲家分母 | 现在 usable 作曲家 | 加上新规则后 usable 作曲家 | 行分母 | 现在 usable 行 | 加上新规则后 usable 行 |
|---|---|---|---|---|---|---|
| IMSLP | 10,485 | 2,906（27.72%） | 3,114（29.70%） | 53,825 | 25,969（48.25%） | 27,031（50.22%） |
| GiantMIDI 候选表（2026 年复现） | 27,386 | 7,878（28.77%） | 8,199（29.94%） | 212,614 | 125,674（59.11%） | 127,572（60.00%） |
| GiantMIDI 作者人工核对的作曲家表 | 2,783 | 1,584（56.92%） | 1,627（58.46%） | 不适用 | 不适用 | 不适用 |

人工核对表用自己的名字、只跑阶段 1 现有规则：usable **1,575** 位（56.59%）；再加两条新规则：**1,627** 位（58.46%）。

## 6. 年份口径的敏感性

这次按 prompt 原文用阶段 1 现有的年份冲突规则。下面只统计，**没有改变上面的结果**。

- 方案 A：任一边没有卒年时，出生年相差超过 10 年就不接受。
- 方案 C：能比的年份每一对都不能相差超过 1 年（阶段 1 核实 alias 的标准）。

| 来源 | 规则 | 现在接受 | 方案 A 下不接受 | 方案 C 下不接受 | 生卒年都能比，有一对相差超过 10 年（现行规则和方案 A 都接受） |
|---|---|---|---|---|---|
| GiantMIDI 候选表（2026 年复现） | 规则一（同名，MB 名下没有作品也接受） | 279 | 4 | 28 | 9 |
| GiantMIDI 候选表（2026 年复现） | 规则二（名字写法） | 42 | 2 | 5 | 0 |
| GiantMIDI 作者人工核对的作曲家表 | 规则一（同名，MB 名下没有作品也接受） | 44 | 0 | 2 | 0 |
| GiantMIDI 作者人工核对的作曲家表 | 规则二（名字写法） | 8 | 1 | 1 | 0 |

方案 A 下不接受的 7 个（全部）：

| 来源 | key | 规则 | 来源生卒年 | MB 名字 | MB 生卒年 | gid |
|---|---|---|---|---|---|---|
| GiantMIDI 候选表（2026 年复现） | Barry, Richard | rule1 | 1769-1790 | Richard Barry | 1977- | 72e00f86-1bf2-4a91-9f1b-2371405695d6 |
| GiantMIDI 候选表（2026 年复现） | Hartmann, Paul | rule1 | 1863-1914 | Paula Hartmann | 2001- | 40c1bbd0-45d1-485a-8f4c-3943fa97208a |
| GiantMIDI 候选表（2026 年复现） | Jordan, Julian | rule1 | 1850-1929 | Julian Jordan | 1995- | 60a78e73-23f1-46a7-aa27-73218a59dfb6 |
| GiantMIDI 候选表（2026 年复现） | Paul, Howard | rule1 | 1830-1905 | Howard Paul | 1960- | fc66acd7-5f8e-4d6d-ad38-908e748980bc |
| GiantMIDI 候选表（2026 年复现） | Johnson, Ashley S. | rule2 | 1857-1925 | Ashley Johnson | 1983- | 9df2465a-62a0-40dd-91db-f99558912858 |
| GiantMIDI 候选表（2026 年复现） | Weiß, Johann Baptist | rule2 | 1824-1896 | Johann Weiß | 1978- | 86e06d9c-4852-4445-a829-064f1832cb10 |
| GiantMIDI 作者人工核对的作曲家表 | David Joseph Stith | rule2 | 1969- | DM Stith | 1980- | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b |

IMSLP 只查最早年份不早于 MB 出生年。新接受的 208 个 key 里，有 **1** 个超过 30% 的作品年份早于 MB 出生年加 5 年（阶段 1 对这种情况只标记 year_conflict）。

## 7. 人工核对表：拆名字，以及和借桥结果的比较

### 7.1 怎么拆

阶段 1 的 imslp_url 和 sort_name 两步要"姓, 名"，所以把"名 姓"拆开：最后一个词当姓，其余当名；最后一个词是 Jr.、Sr.、II 这类后缀时，它和前一个词一起当姓。d'、van 这类前缀留在名的后面，和 IMSLP 的写法相同（"Albert, Eugen d'"）。翻回"名 姓"后和原来的名字相同（脚本断言）。

姓是几个词的（例如 Ralph Vaughan Williams）从名字本身看不出来，会拆错。拆错只影响 imslp_url 和 sort_name 两步，name 和 alias 两步用的是完整的名字，不受影响；规则二的写法可能生成错的形式。

下面 139 个名字拆不确定，**这些名字不用规则二**：

| 名字 | 拆成 | 为什么不确定 |
|---|---|---|
| George de Cairos-Rego | Cairos-Rego, George de | 带 de |
| Leopold de Meyer | Meyer, Leopold de | 带 de |
| Geert Van Hoorick | Hoorick, Geert Van | 带 Van |
| C. von Horn | Horn, C. von | 带 von |
| Henri van Gael | Gael, Henri van | 带 van |
| Ignatius de Orellana | Orellana, Ignatius de | 带 de |
| Harry Von Tilzer | Tilzer, Harry Von | 带 Von |
| Eugen d' Albert | Albert, Eugen d' | 带 d' |
| Costantino De Crescenzo | Crescenzo, Costantino De | 带 De |
| Ferdinand de Croze | Croze, Ferdinand de | 带 de |
| Bernardino Belém de Souza | Souza, Bernardino Belém de | 带 de |
| Déodat de Séverac | Séverac, Déodat de | 带 de |
| Arnold von Bruck | Bruck, Arnold von | 带 von |
| Tomás Luis de Victoria | Victoria, Tomás Luis de | 带 de |
| Mrs. Crosby Adams | Adams, Mrs. Crosby | 带前缀 |
| Bernd Van Hulle | Hulle, Bernd Van | 带 Van |
| François Le Cocq | Cocq, François Le | 带 Le |
| Moritz von Hessen-Kassel | Hessen-Kassel, Moritz von | 带 von |
| Franz von Suppé | Suppé, Franz von | 带 von |
| Anton de Kontski | Kontski, Anton de | 带 de |
| Charles d' Albert | Albert, Charles d' | 带 d' |
| Albert Von Tilzer | Tilzer, Albert Von | 带 Von |
| Louis XIII King of France | France, Louis XIII King of | 带 of；带后缀或罗马数字 |
| Edgar de Glimes | Glimes, Edgar de | 带 de |
| Alexander von Dusch | Dusch, Alexander von | 带 von |
| Cristóbal de Morales | Morales, Cristóbal de | 带 de |
| Francesco D'Ambrosio | D'Ambrosio, Francesco | 带 d' 或 l' 开头的词 |
| Egbert Van Alstyne | Alstyne, Egbert Van | 带 Van |
| Johann D'Alquen | D'Alquen, Johann | 带 d' 或 l' 开头的词 |
| Pierre de La Rue | Rue, Pierre de La | 带 de、La |
| Jean-Amédée Lefroid de Méreaux | Méreaux, Jean-Amédée Lefroid de | 带 de |
| Charles de Marescot | Marescot, Charles de | 带 de |
| José De Nito | Nito, José De | 带 De |
| Peter Henri van der Weyde | Weyde, Peter Henri van der | 带 van、der |
| Henriette-Caroline Mennechet de Barival | Barival, Henriette-Caroline Mennechet de | 带 de |
| August Heinrich von Weyrauch | Weyrauch, August Heinrich von | 带 von |
| Paul de Maleingreau | Maleingreau, Paul de | 带 de |
| Edgardo Del Valle de Paz | Paz, Edgardo Del Valle de | 带 Del、de |
| Hans von Bülow | Bülow, Hans von | 带 von |
| Eugène von Volborth | Volborth, Eugène von | 带 von |
| Stanisław de Kontski | Kontski, Stanisław de | 带 de |
| Willem de Fesch | Fesch, Willem de | 带 de |
| Max d' Ollone | Ollone, Max d' | 带 d' |
| Alexander von Glaesz | Glaesz, Alexander von | 带 von |
| Constantin von Sternberg | Sternberg, Constantin von | 带 von |
| Georg von Petersenn | Petersenn, Georg von | 带 von |
| Massimo Di Gesu | Gesu, Massimo Di | 带 Di |
| Teo Vincent IV | Vincent IV, Teo | 带后缀或罗马数字 |
| Van Veachton Rogers | Rogers, Van Veachton | 带 Van |
| Prince of Prussia Louis Ferdinand | Ferdinand, Prince of Prussia Louis | 带 of |
| Santiago de Masarnau | Masarnau, Santiago de | 带 de |
| Hans Bronsart von Schellendorff | Schellendorff, Hans Bronsart von | 带 von |
| Luise Adolpha Le Beau | Beau, Luise Adolpha Le | 带 Le |
| Franz Xaver Schnyder von Wartensee | Wartensee, Franz Xaver Schnyder von | 带 von |
| Manuel de Falla | Falla, Manuel de | 带 de |
| Monsieur de La Pierre | Pierre, Monsieur de La | 带 de、La |
| Henry W. De Camors | Camors, Henry W. De | 带 De |
| Emil von Sauer | Sauer, Emil von | 带 von |
| Anacleto de Medeiros | Medeiros, Anacleto de | 带 de |
| British | British | 只有一个词 |
| Luís de Freitas Branco | Branco, Luís de Freitas | 带 de |
| Arthur de Greef | Greef, Arthur de | 带 de |
| José Antonio de Donostia | Donostia, José Antonio de | 带 de |
| Werner J.E. De Bleser | Bleser, Werner J.E. De | 带 De |
| Félix Le Couppey | Couppey, Félix Le | 带 Le |
| Axel von Kothen | Kothen, Axel von | 带 von |
| Eugen von Sayn-Wittgenstein | Sayn-Wittgenstein, Eugen von | 带 von |
| Jan van Boom | Boom, Jan van | 带 van |
| Henry Du Mont | Mont, Henry Du | 带 Du |
| Julius von Kolb | Kolb, Julius von | 带 von |
| Johann Strauss Sr. | Strauss Sr., Johann | 带后缀或罗马数字 |
| Anselmo González del Valle | Valle, Anselmo González del | 带 del |
| Óscar de la Cinna | Cinna, Óscar de la | 带 de、la |
| Guillaume de Machaut | Machaut, Guillaume de | 带 de |
| Heinrich von Herzogenberg | Herzogenberg, Heinrich von | 带 von |
| Blas María de Colomer | Colomer, Blas María de | 带 de |
| Bernard van Dieren | Dieren, Bernard van | 带 van |
| Ludovic de Vaux | Vaux, Ludovic de | 带 de |
| José Vianna da Motta | Motta, José Vianna da | 带 da |
| René de Boisdeffre | Boisdeffre, René de | 带 de |
| Johann Friedrich Hugo von Dalberg | Dalberg, Johann Friedrich Hugo von | 带 von |
| Vincent d' Indy | Indy, Vincent d' | 带 d' |
| Adele aus der Ohe | Ohe, Adele aus der | 带 aus、der |
| Victorin de Joncières | Joncières, Victorin de | 带 de |
| Renard L'Eonale | L'Eonale, Renard | 带 d' 或 l' 开头的词 |
| Henrique Alves de Mesquita | Mesquita, Henrique Alves de | 带 de |
| Oskar von Riesemann | Riesemann, Oskar von | 带 von |
| Renaud de Vilbac | Vilbac, Renaud de | 带 de |
| Durand De Grau | Grau, Durand De | 带 De |
| Harold Dennis Shores III | Shores III, Harold Dennis | 带后缀或罗马数字 |
| Robert de Visée | Visée, Robert de | 带 de |
| Adolf von Henselt | Henselt, Adolf von | 带 von |
| William ten Have | Have, William ten | 带 ten |
| Eustache Du Caurroy | Caurroy, Eustache Du | 带 Du |
| Alexander von Fielitz | Fielitz, Alexander von | 带 von |
| Jean de Castro | Castro, Jean de | 带 de |
| F. J. de Boeck | Boeck, F. J. de | 带 de |
| Carl Maria von Weber | Weber, Carl Maria von | 带 von |
| Antonio La Greca | Greca, Antonio La | 带 La |
| Eric De Lamarter | Lamarter, Eric De | 带 De |
| Léo d' Autezac | Autezac, Léo d' | 带 d' |
| Robert Ballard II | Ballard II, Robert | 带后缀或罗马数字 |
| Francesco da Milano | Milano, Francesco da | 带 da |
| Ludwig van Beethoven | Beethoven, Ludwig van | 带 van |
| Manuel Seco de Arpe | Arpe, Manuel Seco de | 带 de |
| Franz von Blon | Blon, Franz von | 带 von |
| Henri d' Aubel | Aubel, Henri d' | 带 d' |
| Carl Borromäus von Miltitz | Miltitz, Carl Borromäus von | 带 von |
| Lloyd G. Del Castillo | Castillo, Lloyd G. Del | 带 Del |
| Joachim von der Hofe | Hofe, Joachim von der | 带 von、der |
| Giovanni Pierluigi da Palestrina | Palestrina, Giovanni Pierluigi da | 带 da |
| Manuel Blasco de Nebra | Nebra, Manuel Blasco de | 带 de |
| Orlande de Lassus | Lassus, Orlande de | 带 de |
| Marco De Boni | Boni, Marco De | 带 De |
| Franz von Holstein | Holstein, Franz von | 带 von |
| David del Castillo | Castillo, David del | 带 del |
| August de Boeck | Boeck, August de | 带 de |
| Giovanni D'Andrea | D'Andrea, Giovanni | 带 d' 或 l' 开头的词 |
| Emanuel de Beaupuis | Beaupuis, Emanuel de | 带 de |
| Claude Le Jeune | Jeune, Claude Le | 带 Le |
| Alexis de Castillon | Castillon, Alexis de | 带 de |
| Leonhard von Call | Call, Leonhard von | 带 von |
| Fidelis Zitterbart Jr. | Zitterbart Jr., Fidelis | 带后缀或罗马数字 |
| Ludwig Wilhelm Tepper von Ferguson | Ferguson, Ludwig Wilhelm Tepper von | 带 von |
| Luis de Soria | Soria, Luis de | 带 de |
| Leonardo de Lorenzo | Lorenzo, Leonardo de | 带 de |
| Friedrich von Flotow | Flotow, Friedrich von | 带 von |
| Pierre de Bréville | Bréville, Pierre de | 带 de |
| Eduardo H. de Anduaga | Anduaga, Eduardo H. de | 带 de |
| Nicolai von Wilm | Wilm, Nicolai von | 带 von |
| Rex de Cairos-Rego | Cairos-Rego, Rex de | 带 de |
| Reginald De Koven | Koven, Reginald De | 带 De |
| Alexander von Zemlinsky | Zemlinsky, Alexander von | 带 von |
| Edgar Girtain IV | Girtain IV, Edgar | 带后缀或罗马数字 |
| Richard W. Sargeant Jr. | Sargeant Jr., Richard W. | 带后缀或罗马数字 |
| Johann Strauss Jr. | Strauss Jr., Johann | 带后缀或罗马数字 |
| Elisabeth von Herzogenberg | Herzogenberg, Elisabeth von | 带 von |
| Marcial del Adalid | Adalid, Marcial del | 带 del |
| Daniel Van Goens | Goens, Daniel Van | 带 Van |

### 7.2 和借桥结果的比较

| 情况 | 人数 |
|---|---|
| 两边都配上，MB 作曲家相同 | 1,576 |
| 两边都配上，MB 作曲家不同 | 0 |
| 只有借桥配上 | 8 |
| 只有这次配上 | 51 |

**两边配到不同 MB 作曲家的 0 位：**

（没有）

**只有借桥配上的 8 位：**

| 名字 | 人工核对表生卒年 | 借桥配到 | 借桥 gid | 这次阶段 1 的 method | 规则一的结果 | 规则二的结果 |
|---|---|---|---|---|---|---|
| Alberto Soriano Thebas | 1915-1981 | Alberto Soriano（1915-1981） | 6ee660b8-f529-406f-a529-a8eacd14136b | unmatched | MB 没有同名的 Person 或没标类型的 artist | 新写法在 MB 里没有对上 Person 或没标类型的 artist |
| Costantino De Crescenzo | 1847-1911 | Costantino De Crescenzo（-） | 719b1db6-e984-401b-9f5a-ac32149c330e | unmatched | MB 没有出生年 | 人工核对表的名字拆不确定，不用规则二 |
| François Le Cocq | 1685-1729 | François Le Coq（1680-1753） | bd427a69-601c-4b88-b551-e81750a9c4e4 | unmatched | MB 没有同名的 Person 或没标类型的 artist | 人工核对表的名字拆不确定，不用规则二 |
| Louis XIII King of France | 1601-1643 | Louis XIII（1601-1643） | a5546289-9db6-4f29-a87d-92b37132515b | unmatched | MB 没有同名的 Person 或没标类型的 artist | 人工核对表的名字拆不确定，不用规则二 |
| Lucien Lambert I | 1828-1896 | Charles Lucien Lambert（1828-1896） | 9014359c-fca8-4918-89c7-aa63b722aff8 | unmatched | MB 没有同名的 Person 或没标类型的 artist | 新写法在 MB 里没有对上 Person 或没标类型的 artist |
| Henriette-Caroline Mennechet de Barival | 1815-1861 | Henriette-Caroline Mennechet de Barival（-1861） | fcba9766-c489-44ad-a38d-9afb27d6c906 | unmatched | MB 没有出生年 | 人工核对表的名字拆不确定，不用规则二 |
| Prince of Prussia Louis Ferdinand | 1772-1806 | Louis Ferdinand Prinz von Preußen（1772-1806） | 1234ae36-fd95-4cbb-907b-f31021683d35 | unmatched | MB 没有同名的 Person 或没标类型的 artist | 人工核对表的名字拆不确定，不用规则二 |
| Eric De Lamarter | 1880-1953 | Eric DeLamarter（1880-1953） | d91b7eaa-7822-4910-8ccc-13ec3827b17a | unmatched | MB 没有同名的 Person 或没标类型的 artist | 人工核对表的名字拆不确定，不用规则二 |

**只有这次配上的 51 位：**

| 名字 | 人工核对表生卒年 | 这次配到 | 这次 gid | 方法 | 写法 |
|---|---|---|---|---|---|
| Federico Moretti | 1769-1839 | Federico Moretti（1765-1838） | 733bdb41-4c5d-415a-8ee1-c7b6a6de8cad | rule1 | name+sort_name |
| Sigurd Berge | 1929-2002 | Sigurd Berge（1929-2002） | 4b636d1e-5e9b-48c1-9961-185301bdb4b8 | rule1 | name+sort_name |
| David Joseph Stith | 1969-- | DM Stith（1980-） | 6bf3cbbf-be85-4ad3-8bc5-c4e96276828b | rule2 | drop_middle: David Stith |
| Léon Delcroix | 1880-1938 | Léon Delcroix（1880-1938） | 340207b1-9737-4a7e-81fe-65d05e0ec86a | rule1 | name+sort_name |
| Ferdinand Quentin Dulcken | 1837-1901 | Ferdinand Quentin Dulcken（1837-1901） | 7b86b8ed-53b3-4e4c-9f5c-ab6a584b8f83 | rule1 | name+sort_name |
| Semyon Panchenko | 1867-1937 | Semyon Viktorovich Panchenko（1867-1937） | b722a994-133d-4d81-a380-93f41ee587ed | rule1 | sort_name |
| Luciano Gallet | 1893-1931 | Luciano Gallet（1893-1931） | 542f73c0-fb93-469e-b85a-ad66287349c6 | rule1 | name+sort_name |
| Youmei Xiao | 1884-1940 | Youmei Xiao（1884-1940） | 522d69f3-9630-4772-9db1-024b0bfcc61d | rule1 | name+sort_name |
| Henri Rosellen | 1811-1876 | Henri Rosellen（1811-1876） | eee27791-e3e8-4beb-83ca-143cf97208d7 | rule1 | name+sort_name |
| Leo A. Kempinski | 1891-1958 | Leo Kempinski（1891-1958） | 57ee9d57-39cf-47a1-bcc7-f77a36a6cb95 | rule2 | drop_middle: Leo Kempinski |
| František Alois Drdla | 1868-1944 | František Drdla（1868-1944） | 04616df7-a1ed-4b51-a91f-a2c4875fab8c | rule2 | drop_middle: František Drdla |
| Mauro Schiavone | 1975-- | Mauro Schiavone（1975-） | 8bee0096-4723-47d7-8a98-0d36a873202b | rule1 | name+sort_name |
| Maurice Baron | 1889-1964 | Maurice Baron（1899-1964） | 88764082-80d2-473d-babc-ffd75c6c9e47 | rule1 | name+sort_name |
| Werner Wehrli | 1892-1944 | Werner Wehrli（1892-1944） | c1c5cc4a-df7d-48c4-ac26-c263907baf1f | rule1 | name+sort_name |
| Émile Tavan | 1849-1929 | Émile Tavan（1849-1929） | 49d2da64-c692-49f1-8591-4063fae1fa0a | rule1 | name+sort_name |
| Mykola Vilinsky | 1888-1956 | Mykola Vilinsky（1888-1956） | e2995e49-aed4-4646-9706-48a0793d9e1a | rule1 | sort_name |
| Grigor Iliev | 1977-- | Grigor Iliev（1977-） | ac637066-46d9-46d6-8df0-1ff790714396 | rule1 | name+sort_name |
| Michał Bergson | 1820-1898 | Michał Bergson（1820-1898） | a0ab7f67-e79f-4b39-8def-b07af1d016ec | rule1 | name+sort_name |
| Mathilde Marchesi | 1821-1913 | Mathilde Marchesi（1821-1913） | eaa2dd18-81ed-4742-b503-d455f176b9e3 | rule1 | alias+name+sort_name |
| Giovanni Battista Casali | 1715-1792 | Giovanni Battista Casali（1715-1792） | 663418f4-f7e9-4538-852e-cadfec80c87b | rule1 | name+sort_name |
| Nodar Gabunia | 1933-2000 | Nodar Gabunia（1933-2000） | c630ee1d-195e-49c8-b215-c2dff81eaab1 | rule1 | alias+name+sort_name |
| Alfred Tofft | 1865-1931 | Alfred Tofft（1865-1931） | 5ed41348-facf-41af-b896-bb4741ad134c | rule1 | name+sort_name |
| Albert Dupuis | 1877-1967 | Albert Dupuis（1877-1967） | d03459dc-7b43-4e2b-aa58-b54bc4919e79 | rule1 | name+sort_name |
| Tomás Damas | 1825-1890 | Tomás Damas（1825-1890） | 486ed9ad-3310-452f-9a79-6b9c0ae0af61 | rule1 | name+sort_name |
| Karel Knittl | 1853-1907 | Karel Knittl（1853-1907） | 18c8b099-e9bc-4a59-b02f-ce9633a3df5e | rule1 | name+sort_name |
| Leonid Nikolayev | 1878-1942 | Leonid Nikolayev（1878-1942） | b76c1fe9-1f8d-4a3c-9790-7f0bc6d42737 | rule1 | name+sort_name |
| Antonio Rotta | 1495-1549 | Antonio Rotta（1495-1549） | f8c88acf-6c67-483b-812a-c8e827385c86 | rule1 | name+sort_name |
| Jeff Manookian | 1953-- | Jeff Manookian（1953-） | 2746d98f-2bf3-47dc-a5b7-1f7de484cd7d | rule1 | name+sort_name |
| Mehmet K. Okonsar | 1961-- | David Ezra Okonşar（1961-） | 68f1c5c1-f1af-4844-95a2-bf0adbcd1560 | rule2 | drop_middle: Mehmet Okonsar |
| Billy Joseph Mayerl | 1902-1959 | Billy Mayerl（1902-1959） | 91b9ead1-d35c-4f78-9934-922d23aecd72 | rule2 | drop_middle: Billy Mayerl |
| Emile Enthoven | 1903-1950 | Emile Enthoven（1903-1950） | 4fb20c09-fedc-4de6-919d-9f6cb2b8b1c5 | rule1 | name+sort_name |
| Werner Erich Josten | 1885-1963 | Werner Josten（1885-1963） | 39a0cc36-57e0-4de5-a360-3d423d64bc99 | rule2 | drop_middle: Werner Josten |
| Ernesto Medina Elorduy | 1855-1913 | Ernesto Elorduy（1855-1913） | c23c9b96-3ed3-4fe8-901f-9aa9d0234dd4 | rule2 | drop_middle: Ernesto Elorduy |
| Shigeru Kan-no | 1959-- | Shigeru Kan-no（1959-） | 86270926-f037-49f0-b1d3-df1305ce0f6c | rule1 | sort_name |
| Khayyam Mirzazade | 1935-2018 | Xəyyam Mirzəzadə（1935-2018） | 18ee48ed-7981-4331-98ee-3d33e1ebb66c | rule1 | alias+sort_name |
| Albin Fries | 1955-- | Albin Fries（1955-） | 90eb69df-68a7-4d1b-a00a-f47e4a8b4f5f | rule1 | name+sort_name |
| Emil Kronke | 1865-1938 | Emil Kronke（1865-1938） | a6108409-0860-4eec-b23d-6be73510d376 | rule1 | name+sort_name |
| Pauline Thys | 1836-1909 | Pauline Thys（1835-1909） | 201db0e1-2f6c-4d9c-8f04-db73b1352d14 | rule1 | name+sort_name |
| Gert Haussner | 1963-- | Gert Haussner（1963-） | 8602cda4-bc42-4eb7-a171-33a968c5ce63 | rule1 | name+sort_name |
| Edward Joseph Collins | 1886-1951 | Edward Joseph Collins（1886-1951） | 37b1bd47-2dd4-4de2-9cb1-fbbfec61ba6e | rule1 | name+sort_name |
| Konrad Friedrich Noetel | 1903-1947 | Konrad Friedrich Noetel（1903-1947） | 6a83163a-f276-4397-a5e0-fcb8b0657b6e | rule1 | name+sort_name |
| Adhemar Decq | 1850-1925 | Adhémar Decq（1850-1925） | 0153d01f-07d6-454c-bc43-ba39a8fb9822 | rule1 | name+sort_name |
| Jean Becker | 1833-1884 | Jean Becker（1833-1884） | 7c5a7056-5807-4a0a-896f-1c925d49eae9 | rule1 | name+sort_name |
| Peter Ritzen | 1956-2019 | Peter Ritzen（1956-） | a8b5bab9-697f-4812-997d-0e9a1980acc9 | rule1 | name+sort_name |
| Vjekoslav Rosenberg-Ružić | 1870-1954 | Vjekoslav Rosenberg-Ružić（1870-1954） | 54a6fd98-3d22-469b-a930-e49667aac82b | rule1 | name+sort_name |
| Adrian Dahl | 1864-1935 | Adrian Dahl（1864-1935） | e8dd750c-4c5b-4688-a93d-f1810eee9334 | rule1 | name+sort_name |
| František Pícha | 1893-1964 | František Pícha（1893-1964） | a1752892-c412-4c9b-96d7-3876e9cac210 | rule1 | name+sort_name |
| Théodore Lack | 1846-1921 | Théodore Lack（1846-1921） | 3f16f651-7127-4228-b389-13ae01782f3f | rule1 | name+sort_name |
| Edgar Leslie Bainton | 1880-1956 | Edgar Bainton（1880-1956） | 15970f86-b7ba-498a-9958-70f1b3d735bf | rule2 | drop_middle: Edgar Bainton |
| D. Emlyn Evans | 1843-1913 | David Emlyn Evans（1843-1913） | bb74559f-6679-4fcb-ab1b-404a60cc89a6 | alias |  |
| Francesco Bianciardi | 1570-1607 | Francesco Bianciardi（1570-1607） | a91920dc-82b2-4628-9837-3975f2da9c92 | rule1 | name+sort_name |

