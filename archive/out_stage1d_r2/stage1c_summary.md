# 阶段 1c 摘要

生成时间：2026-11-12 19:57。由 stage1c_summary.py 自动生成，所有数字来自 out/ 下的文件、V1/out_stage1b/ 的备份、raw/ 和本地 MusicBrainz 库。

运行顺序：stage1c_baseline.py（基于备份算重跑前数字）→ stage1_composer_alignment.py（重跑阶段 1）→ stage1c_summary.py（本文件）。

本阶段生成或更新的文件：composer_map_imslp/maestro/giantmidi.csv、composer_report.md、composer_ambiguous_review.csv、composer_validation.csv、composer_unmatched_candidates.csv（新）、composer_artist_without_works_review.csv（新）、composer_changes_1c.csv（新）、maestro_composer_review.csv、maestro_composite_review.csv、stage1c_baseline.csv（新）。

## 1. 规范化函数测试

结果：**21/21 通过**。阶段 1 脚本运行时先跑这组断言，任何一条失败脚本就停止。

| 测试 | 结果 | 规范化后的值 |
|---|---|---|
| U+2010 连字符: Jean-Philippe Rameau | 通过 | 'jean-philippe rameau' vs 'jean-philippe rameau' |
| U+2019 撇号: Charles d'Albert | 通过 | "charles d'albert" vs "charles d'albert" |
| U+2011 不换行连字符 | 通过 | 'jean-philippe' vs 'jean-philippe' |
| U+2012 数字连字符 | 通过 | 'a-b' vs 'a-b' |
| U+2013 短破折号 | 通过 | 'a-b' vs 'a-b' |
| U+2212 减号 | 通过 | 'a-b' vs 'a-b' |
| U+2018 左单引号 | 通过 | "d'albert" vs "d'albert" |
| U+02BC 修饰字母撇号 | 通过 | "d'albert" vs "d'albert" |
| 西里尔名中的 U+2010 | 通过 | 'николаи андреевич римскии-корсаков' vs 'николаи андреевич римскии-корсаков' |
| 音符: Frédéric Chopin | 通过 | 'frederic chopin' vs 'frederic chopin' |
| ø: Grøndahl | 通过 | 'grondahl' vs 'grondahl' |
| ł/Ł: Łukaszewski | 通过 | 'lukaszewski' vs 'lukaszewski' |
| đ/Đ: Đorđević | 通过 | 'dordevic' vs 'dordevic' |
| þ/ð: Þórðarson | 通过 | 'thordarson' vs 'thordarson' |
| æ: Cæsar | 通过 | 'caesar' vs 'caesar' |
| œ: Œuvre | 通过 | 'oeuvre' vs 'oeuvre' |
| ß: Strauß | 通过 | 'strauss' vs 'strauss' |
| 空格与大小写 | 通过 | 'franz liszt' vs 'franz liszt' |
| 翻转: Liszt, Franz | 通过 | 'Franz Liszt' (expected 'Franz Liszt') |
| 翻转撇号小品词: Albert, Charles d' | 通过 | "Charles d'Albert" (expected "Charles d'Albert") |
| 翻转弯撇号小品词: Albert, Charles d’ | 通过 | 'Charles d’Albert' (expected 'Charles d’Albert') |

说明：
- 来源和 MB 两侧用的是同一个 `normalize()`（在 stage1_composer_alignment.py 里）。
- 新增：连字符 U+2010、U+2011、U+2012、U+2013、U+2212 统一为 `-`；撇号 U+2019、U+2018、U+02BC 统一为 `'`。
- 新增：翻转 "姓, 名" 时，如果名字部分以撇号结尾（如 `Albert, Charles d'`），翻转后不加空格，得到 `Charles d'Albert`。核对数据库后发现 MB 里这个人叫 `"Charles d'Albert"`（普通 ASCII 撇号），所以 CLAUDE.md 里"很可能是弯撇号"的推测不成立，真正原因是翻转时多出的空格。
- 已知副作用（旧版就有）：NFKD 会把西里尔字母 `й` 拆成 `и` 加短音符，然后音符被去掉，所以 `Римский` 变成 `римскии`。两侧一致，不影响匹配。

## 2. link_type 查询（第 8 节第 2 项）

查询原文：
```sql
SELECT id, name, entity_type0, entity_type1, link_phrase
    FROM musicbrainz.link_type
    WHERE name IN ('IMSLP', 'composer', 'arranger')
       OR (entity_type0 = 'work' AND entity_type1 = 'work')
       OR (entity_type0 = 'url' AND entity_type1 = 'work')
       OR (entity_type0 = 'artist' AND entity_type1 = 'url')
    ORDER BY id
```

阶段 1 按 (name, entity_type0, entity_type1) 取 id 并断言唯一，结果：{'composer': 168, 'arranger': 293, 'imslp_artist': 754}。

要点（均来自下表）：
- `composer` 这个名字有两个 id：55（artist→release）和 168（artist→work）。旧版脚本只按名字建字典，能取到 168 只是因为它排在后面。现在改为三元组取 id。
- work→work 的 `parts` 是 **281**，不是另一个 AI 说的 278。哪一端是整体、哪一端是部分仍**未核对**，阶段 2 再查。
- MB 里挂在 work 上的 IMSLP 链接用的是 `download for free`（url→work），不是名为 IMSLP 的关系，见第 10 节。
- 阶段 1 取 artist 的 IMSLP 链接时，现在限定为 link_type 754（IMSLP, artist→url），旧版只看 URL 是否含 imslp.org。

完整结果（85 行）：

| id | name | entity_type0 | entity_type1 | link_phrase |
|---|---|---|---|---|
| 55 | composer | artist | release | {additional:additionally} composed |
| 168 | composer | artist | work | {additional:additionally} composed |
| 171 | discography | artist | url | discography |
| 172 | fanpage | artist | url | fan pages |
| 173 | image | artist | url | picture |
| 174 | purevolume | artist | url | PureVolume |
| 175 | purchase for mail-order | artist | url | purchase music for mail-order |
| 176 | purchase for download | artist | url | purchase music for download |
| 177 | download for free | artist | url | download music for free |
| 178 | IMDb | artist | url | IMDb |
| 179 | wikipedia | artist | url | Wikipedia |
| 180 | discogs | artist | url | Discogs |
| 182 | biography | artist | url | biographies |
| 183 | official homepage | artist | url | official homepages |
| 184 | discography page | artist | url | discography pages |
| 185 | online community | artist | url | online communities |
| 187 | get the music | artist | url | get the music |
| 188 | other databases | artist | url | other databases |
| 189 | myspace | artist | url | Myspace |
| 190 | BBC Music page | artist | url | BBC Music |
| 191 | vgmdb | artist | url | VGMdb |
| 192 | social network | artist | url | social networking |
| 193 | youtube | artist | url | YouTube channels |
| 194 | free streaming | artist | url | stream for free |
| 197 | lyrics | artist | url | lyrics page |
| 199 | blog | artist | url | blogs |
| 239 | medley | work | work | medley of |
| 241 | other version | work | work | later {translated} {parody} versions |
| 271 | lyrics | url | work | lyrics page for |
| 273 | other databases | url | work | other databases |
| 274 | download for free | url | work | free download page for the score of |
| 279 | wikipedia | url | work | Wikipedia page for |
| 280 | secondhandsongs | url | work | SecondHandSongs page for |
| 281 | parts | work | work | parts |
| 283 | allmusic | artist | url | Allmusic |
| 286 | allmusic | url | work | Allmusic page for |
| 289 | songfacts | url | work | Songfacts page for |
| 291 | soundcloud | artist | url | SoundCloud |
| 293 | arranger | artist | work | {additional:additionally} {associate} {co:co-}arranged |
| 295 | arranger | artist | release | {additional:additionally} {associate} {co:co-}arranged |
| 297 | arranger | artist | recording | {additional:additionally} {associate} {co:co-}arranged |
| 303 | video channel | artist | url | video channel |
| 307 | secondhandsongs | artist | url | SecondHandSongs |
| 310 | VIAF | artist | url | VIAF ID |
| 312 | VIAF | url | work | VIAF ID for |
| 314 | based on | work | work | is the basis for |
| 315 | revision of | work | work | has revision |
| 316 | orchestration | work | work | orchestrations |
| 350 | arrangement | work | work | arrangements |
| 351 | wikidata | url | work | Wikidata page for |
| 352 | wikidata | artist | url | Wikidata |
| 707 | interview | artist | url | interviews |
| 718 | bandcamp | artist | url | Bandcamp |
| 754 | IMSLP | artist | url | IMSLP |
| 785 | songkick | artist | url | Songkick |
| 816 | setlistfm | artist | url | setlist.fm |
| 840 | last.fm | artist | url | Last.fm |
| 841 | online data | artist | url | online data |
| 843 | IMDb | url | work | IMDb page for |
| 852 | BookBrainz | artist | url | BookBrainz |
| 854 | BookBrainz | url | work | BookBrainz page for |
| 862 | bandsintown | artist | url | Bandsintown |
| 897 | patronage | artist | url | patronage page |
| 902 | crowdfunding | artist | url | crowdfunding page |
| 908 | crowdfunding | url | work | crowdfunding page for |
| 911 | get the score | url | work | get the score |
| 912 | purchase for download | url | work | download purchase page for the score of |
| 913 | purchase for mail-order | url | work | mail-order purchase page for the score of |
| 919 | CD Baby | artist | url | CD Baby |
| 921 | work list entry | url | work | work list entry for |
| 939 | license | url | work | license for |
| 971 | discogs | url | work | Discogs page for |
| 978 | streaming | artist | url | streaming page |
| 981 | CPDL | artist | url | CPDL |
| 992 | vgmdb | url | work | VGMdb page for |
| 1046 | musical quotation | work | work | quotes music from |
| 1047 | lyrical quotation | work | work | quotes lyrics from |
| 1080 | youtube music | artist | url | YouTube Music |
| 1131 | apple music | artist | url | Apple Music |
| 1188 | fanpage | url | work | fan page for |
| 1192 | art gallery | artist | url | art galleries |
| 1193 | ticketing | artist | url | ticketing page |
| 1278 | named after work | work | work | named after work |
| 1284 | adaptation | work | work | adaptations |
| 1300 | included works | work | work | included works |

## 3. 非人名排除清单（第 8 节第 4 项）

规则：Anonymous、Various、Traditional、以 " - Pseudonym" 结尾、以 "Folk Songs," 开头（不区分大小写）。被排除的不计入覆盖率分母。

### IMSLP：7 个 key，378 行

| source_key | n_rows |
|---|---|
| Anonymous | 190 |
| Various | 122 |
| Cramer - Pseudonym | 62 |
| Folk Songs, Ecuadorian | 1 |
| Folk Songs, German | 1 |
| Folk Songs, Hungarian | 1 |
| Ottaviano - Pseudonym | 1 |

### MAESTRO：0 个 key，0 行


### GiantMIDI：41 个 key，942 行

| source_key | n_rows |
|---|---|
| Folk Songs, Azerbaijani | 200 |
| Folk Songs, Brazilian | 200 |
| Folk Songs, German | 108 |
| Folk Songs, Danish | 107 |
| Folk Songs, French | 50 |
| Folk Songs, Scottish | 50 |
| Folk Songs, American | 37 |
| Folk Songs, Turkish | 23 |
| Folk Songs, Polish | 22 |
| Folk Songs, Czech | 17 |
| Folk Songs, Swedish | 14 |
| Folk Songs, Japanese | 13 |
| Folk Songs, Russian | 11 |
| Folk Songs, Finnish | 10 |
| Folk Songs, Spanish | 9 |
| Folk Songs, Greek | 8 |
| Folk Songs, Dutch | 7 |
| Folk Songs, Norwegian | 7 |
| Folk Songs, Ecuadorian | 5 |
| Folk Songs, Mexican | 5 |
| Folk Songs, Upper Sorbian | 5 |
| Folk Songs, Romanian | 4 |
| Folk Songs, Swiss | 4 |
| Folk Songs, Austrian | 3 |
| Folk Songs, Canadian | 3 |
| Folk Songs, Chinese | 2 |
| Folk Songs, Jewish | 2 |
| Folk Songs, Manx | 2 |
| Folk Songs, Serbian | 2 |
| Folk Songs, Bolivian | 1 |
| Folk Songs, Bulgarian | 1 |
| Folk Songs, Costa Rican | 1 |
| Folk Songs, Croatian | 1 |
| Folk Songs, Georgian | 1 |
| Folk Songs, Hungarian | 1 |
| Folk Songs, Korean | 1 |
| Folk Songs, Latvian | 1 |
| Folk Songs, Lower Sorbian | 1 |
| Folk Songs, Luxembourgish | 1 |
| Folk Songs, Malay | 1 |
| Folk Songs, Portuguese | 1 |

## 4. 重跑前后变化清单

逐个 key 比较 V1/out_stage1b/ 的旧 map 和 out/ 的新 map。有变化的 key 共 10 个，全部写在 `out/composer_changes_1c.csv`。

| 来源 | 新增命中（作曲家 / 行） | 丢失命中 | mb_gid 变化 | method 变但 gid 不变 | 仍未命中、method 有变化 |
|---|---|---|---|---|---|
| IMSLP | 3 个 / 62 行 | 0 | 0 | 0 | 0 |
| MAESTRO | 1 个 / 1 行 | 0 | 0 | 0 | 0 |
| GiantMIDI | 5 个 / 96 行 | 0 | 1 | 0 | 0 |

注意：这张表只比较 method 和 mb_gid（与 composer_changes_1c.csv 一致）。未命中 key 的 unmatched_reason 变化不在这里，见第 5 节各来源的 b 小节。

### 4.1 丢失命中：0 个

没有丢失命中。

### 4.2 mb_gid 发生变化：1 个

| 来源 | source_key | n_rows | old_method | new_method | old_mb_gid | new_mb_gid | 自动诊断 |
|---|---|---|---|---|---|---|---|
| GiantMIDI | Went, Johann | 9 | imslp_url_ambiguous | imslp_url_ambiguous | a489c27a-ab79-44a8-bf88-818c4c51d467 | 3d8eed07-b121-40c2-bbcd-98872cd7aa24 | 旧 'Jan Nepomuk Vent'（作品 0）→ 新 'Johann Went'（作品 0） |

### 4.3 method 变了但 mb_gid 没变：0 个


### 4.5 新增命中里 method 为 name、alias 或 *_ambiguous 的：共 5 个，前 30 个供人工核对

| 来源 | source_key | n_rows | method | mb_name | mb_sort_name | mb 生 | mb 卒 | composer 作品数 | mb_gid |
|---|---|---|---|---|---|---|---|---|---|
| GiantMIDI | Albert, Charles d' | 58 | name | Charles d'Albert | d'Albert, Charles | 1809 | 1886 | 2 | 6267b388-d839-46e4-9fcd-198105be521c |
| IMSLP | Albert, Charles d' | 57 | name | Charles d'Albert | d'Albert, Charles | 1809 | 1886 | 2 | 6267b388-d839-46e4-9fcd-198105be521c |
| GiantMIDI | Ali-Zadeh, Franghiz | 1 | alias | Firəngiz Əlizadə | Əlizadə, Firəngiz | 1947 |  | 31 | fd33624a-a34a-4954-a109-a0f9d92e8c05 |
| MAESTRO | Jean-Philippe Rameau | 1 | name | Jean‐Philippe Rameau | Rameau, Jean‐Philippe | 1683 | 1764 | 1221 | b29a3b55-785c-4072-9daf-0153cac864b6 |
| GiantMIDI | Lefèvre d'Étaples, Jacques | 1 | name | Jacques Lefèvre d’Étaples | Lefèvre, Jacques d’Étaples | 1450 | 1536 | 1 | 7bafc37f-ab47-4872-a13c-b3911bd77c69 |

### 4.6 新增命中按 method 分布

| method | 个数 |
|---|---|
| name | 4 |
| sort_name | 4 |
| alias | 1 |

## 5. 各来源结果

## 5.1 IMSLP

### a. 重跑前后对比

| 指标 | 重跑前（V1/out_stage1b） | 重跑后（out/） |
|---|---|---|
| 作曲家 key 数 | 10,492 | 10,492 |
| 排除 key / 行 | 7 / 378 | 7 / 378 |
| 命中作曲家数 | 2,951 | 2,954 |
| 行加权覆盖率（排除项不计入分母） | 26,068/53,825 (48.43%) | 26,130/53,825 (48.55%) |

### b. unmatched_reason 分类

| reason | 重跑前 key / 行 | 重跑后 key / 行 |
|---|---|---|
| no_artist | 6,881 / 25,178 | 6,881 / 25,178 |
| artist_without_works | 587 / 2,359 | 588 / 2,360 |
| name_mismatch_candidate | 66 / 220 | 62 / 157 |

### c. method 分布

| method | 重跑前 | 重跑后 |
|---|---|---|
| alias | 48 | 48 |
| excluded_non_person | 7 | 7 |
| imslp_url | 2272 | 2272 |
| imslp_url_ambiguous | 7 | 7 |
| name | 32 | 33 |
| name_ambiguous | 1 | 1 |
| sort_name | 568 | 570 |
| sort_name_ambiguous | 23 | 23 |
| unmatched | 7534 | 7531 |

重跑后 *_ambiguous 合计：**31** 个 key（所有候选见 `out/composer_ambiguous_review.csv`，随机 20 个见第 6 节）。

### d. 精度校验

已命中且 mb_birth_year 非空的作曲家中，src_year_first < mb_birth_year + 5 的行占比超过 30% 的共 **18** 个（全部列出）。注意 src_year_first 可能是出版年或修订年，不一定是创作年，这里只用来找可疑匹配：

| source_key | n_rows | mb_name | mb 生-卒 | 可疑行 / 有年份行 | 占比 | method |
|---|---|---|---|---|---|---|
| Alonso, Francisco | 1 | Francisco Alonso | 1887-1948 | 1.0/1.0 | 100% | sort_name |
| Amaral, José | 1 | José Amaral | 1919-2001 | 1.0/1.0 | 100% | sort_name |
| Baker, Fred T. | 6 | Fred T. Baker | 1960- | 2.0/2.0 | 100% | sort_name |
| Barros, Raul de | 1 | Raul de Barros | 1915-2009 | 1.0/1.0 | 100% | name |
| Bernard, Jean | 36 | Jean Bernard | 1923-2009 | 36.0/36.0 | 100% | sort_name |
| Celina | 1 | Celina Bostic | 1979- | 1.0/1.0 | 100% | alias |
| Gunther, Anton | 2 | Anton Günther | 1876-1937 | 1.0/1.0 | 100% | sort_name |
| Klein, Oscar | 1 | Oscar Klein | 1930-2006 | 1.0/1.0 | 100% | sort_name |
| Lang, Walter | 3 | Walter Lang | 1961-2021 | 2.0/2.0 | 100% | sort_name |
| Mayer, Henry | 1 | Henry Mayer | 1925-1998 | 1.0/1.0 | 100% | sort_name |
| Webster, Joseph Philbrick | 1 | Joseph Philbrick Webster | 1819-1875 | 1.0/1.0 | 100% | imslp_url |
| Murphy, John | 1 | John Murphy | 1965- | 1.0/1.0 | 100% | sort_name_ambiguous |
| Ribeiro, Alberto | 1 | Alberto Ribeiro | 1902-1971 | 1.0/1.0 | 100% | sort_name_ambiguous |
| Smith, Russell | 1 | Russell Smith | 1949-2019 | 1.0/1.0 | 100% | sort_name |
| Williams, Joseph | 1 | Joseph Williams | 1960- | 1.0/1.0 | 100% | sort_name_ambiguous |
| Wehle, Karl | 9 | Karl Wehle | 1901-1933 | 2.0/2.0 | 100% | sort_name |
| Wood, Will | 2 | Will Wood | 1992- | 1.0/1.0 | 100% | sort_name |
| Cummings, Robert | 10 | Rob Zombie | 1965- | 1.0/3.0 | 33% | alias |

### e. 重跑后仍是"只差标点的候选"（name_mismatch_candidate），按 n_rows 降序前 30

共 62 个 key。repr 显示原样字符串，ascii 把非 ASCII 字符写成 \uXXXX 码位：

| source_key (repr) | n_rows | 候选 MB 名字 |
|---|---|---|
| 'Meyer, Leopold de' | 20 | 'Leopold von Meyer' / sort='Meyer, Leopold von' / ascii='Leopold von Meyer' / 作品 0 |
| 'CR, Srikanth' | 15 | 'CR Srikanth' / sort='CR Srikanth' / ascii='CR Srikanth' / 作品 0 |
| 'D., Henry' | 12 | 'Henry D' / sort='D, Henry' / ascii='Henry D' / 作品 0 |
| 'Boom, Jan van' | 9 | 'Jan Boom' / sort='Boom, Jan' / ascii='Jan Boom' / 作品 0 |
| 'David, Étienne' | 9 | 'David Étienne' / sort='Étienne, David' / ascii='David \xc9tienne' / 作品 0 |
| 'Eckhardt-Gramatté, Sophie-Carmen' | 6 | 'Sophie Carmen Eckhardt-Gramatté' / sort='Eckhardt-Gramatté, Sophie Carmen' / ascii='Sophie Carmen Eckhardt-Gramatt\xe9' / 作品 36 |
| 'Fahrbach Sr., Philipp' | 5 | 'Philipp Fahrbach, Sr.' / sort='Fahrbach, Philipp, Sr.' / ascii='Philipp Fahrbach, Sr.' / 作品 3 |
| 'Guy, Harry P.' | 4 | 'Harry P Guy' / sort='Harry P Guy' / ascii='Harry P Guy' / 作品 1 |
| 'Martin, T. J.' | 4 | 'T.J. Martin' / sort='T.J. Martin' / ascii='T.J. Martin' / 作品 0 |
| 'Chase, Alex' | 3 | 'Chase Alex' / sort='Chase Alex' / ascii='Chase Alex' / 作品 0 |
| 'JH.' | 3 | 'JH' / sort='JH' / ascii='JH' / 作品 0; 'JH' / sort='JH' / ascii='JH' / 作品 0 |
| 'John, Charles' | 3 | 'John Charles' / sort='Charles, John' / ascii='John Charles' / 作品 0; 'John Charles' / sort='Charles, John' / ascii='John Charles' / 作品 0; 'John Charles' / sort='Charles, John' / ascii='John Charles' / 作品 37; 'John Charles' / sort='Charles, John' / ascii='John Charles' / 作品 0 |
| 'Koval, Marian' | 3 | 'Мариан Коваль' / sort="Koval', Marian" / ascii='\u041c\u0430\u0440\u0438\u0430\u043d \u041a\u043e\u0432\u0430\u043b\u044c' / 作品 7 |
| 'Robres, Lázaro Núñez' | 3 | 'Lázaro Núñez-Robres' / sort='Núñez-Robres, Lázaro' / ascii='L\xe1zaro N\xfa\xf1ez-Robres' / 作品 0 |
| 'Coney, Al. B.' | 2 | 'Al B. Coney' / sort='Coney, Al B.' / ascii='Al B. Coney' / 作品 1 |
| 'De Boni, Marco' | 2 | 'Marco Boni' / sort='Boni, Marco' / ascii='Marco Boni' / 作品 0 |
| 'De Gabriele, A.' | 2 | 'A. Gabriele' / sort='Gabriele, A.' / ascii='A. Gabriele' / 作品 0 |
| 'Desormery, Jean-Baptiste' | 2 | 'Jean Baptiste Desormery' / sort='Desormery, Jean Baptiste' / ascii='Jean Baptiste Desormery' / 作品 0 |
| 'Held, Will' | 2 | 'Will & Held' / sort='Will & Held' / ascii='Will & Held' / 作品 0 |
| 'Lima, Candido de' | 2 | 'Cândido Lima' / sort='Lima, Cândido' / ascii='C\xe2ndido Lima' / 作品 1 |
| 'Michel, Camille' | 2 | 'Michel Camille' / sort='Camille, Michel' / ascii='Michel Camille' / 作品 0 |
| 'Oliveira, Leandro de' | 2 | 'Leandro Oliveira' / sort='Oliveira, Leandro' / ascii='Leandro Oliveira' / 作品 0; 'Leandro Oliveira' / sort='Oliveira, Leandro' / ascii='Leandro Oliveira' / 作品 0 |
| 'Perlado, Pablo de Miguel' | 2 | 'Pablo Miguel de Perlado' / sort='Perlado, Pablo Miguel de' / ascii='Pablo Miguel de Perlado' / 作品 0 |
| 'Werner, Fred.' | 2 | 'Fred Werner' / sort='Werner, Fred' / ascii='Fred Werner' / 作品 0 |
| 'Adams, G.' | 1 | 'Adams G' / sort='Adams G' / ascii='Adams G' / 作品 0 |
| 'Adams, J. C.' | 1 | 'J.C. Adams' / sort='Adams, J.C.' / ascii='J.C. Adams' / 作品 0 |
| 'Albero, Sebastián' | 1 | 'Sebastián de Albero' / sort='Albero, Sebastián de' / ascii='Sebasti\xe1n de Albero' / 作品 24 |
| 'B. F.' | 1 | 'B & F' / sort='B & F' / ascii='B & F' / 作品 0 |
| 'Blackmar, A. E.' | 1 | 'A.E. Blackmar' / sort='Blackmar, A.E.' / ascii='A.E. Blackmar' / 作品 1 |
| 'Borck, Edmund' | 1 | 'Edmund von Borck' / sort='Borck, Edmund von' / ascii='Edmund von Borck' / 作品 1 |

## 5.2 MAESTRO

### a. 重跑前后对比

| 指标 | 重跑前（V1/out_stage1b） | 重跑后（out/） |
|---|---|---|
| 作曲家 key 数 | 43 | 43 |
| 排除 key / 行 | 0 / 0 | 0 / 0 |
| 命中作曲家数 | 42 | 43 |
| 行加权覆盖率（排除项不计入分母） | 1,275/1,276 (99.92%) | 1,276/1,276 (100.00%) |

### b. unmatched_reason 分类

| reason | 重跑前 key / 行 | 重跑后 key / 行 |
|---|---|---|
| no_artist | 0 / 0 | 0 / 0 |
| artist_without_works | 0 / 0 | 0 / 0 |
| name_mismatch_candidate | 1 / 1 | 0 / 0 |

### c. method 分布

| method | 重跑前 | 重跑后 |
|---|---|---|
| alias | 10 | 10 |
| name | 31 | 32 |
| name_ambiguous | 1 | 1 |
| unmatched | 1 | 0 |

重跑后 *_ambiguous 合计：**1** 个 key（所有候选见 `out/composer_ambiguous_review.csv`，随机 20 个见第 6 节）。

### d. 精度校验

MAESTRO 没有来源自带的生卒年或创作年，只做下面"命中但 MB 无生卒年"一项（见第 7 节）。

### e. 重跑后仍是"只差标点的候选"（name_mismatch_candidate），按 n_rows 降序前 30

共 0 个 key。repr 显示原样字符串，ascii 把非 ASCII 字符写成 \uXXXX 码位：

| source_key (repr) | n_rows | 候选 MB 名字 |
|---|---|---|

## 5.3 GiantMIDI

### a. 重跑前后对比

| 指标 | 重跑前（V1/out_stage1b） | 重跑后（out/） |
|---|---|---|
| 作曲家 key 数 | 27,427 | 27,427 |
| 排除 key / 行 | 41 / 942 | 41 / 942 |
| 命中作曲家数 | 8,065 | 8,070 |
| 行加权覆盖率（排除项不计入分母） | 126,614/212,614 (59.55%) | 126,710/212,614 (59.60%) |

### b. unmatched_reason 分类

| reason | 重跑前 key / 行 | 重跑后 key / 行 |
|---|---|---|
| no_artist | 17,150 / 75,179 | 17,149 / 75,178 |
| artist_without_works | 1,992 / 10,131 | 2,003 / 10,160 |
| name_mismatch_candidate | 179 / 690 | 164 / 566 |

### c. method 分布

| method | 重跑前 | 重跑后 |
|---|---|---|
| alias | 153 | 154 |
| alias_ambiguous | 2 | 2 |
| excluded_non_person | 41 | 41 |
| imslp_url | 5908 | 5908 |
| imslp_url_ambiguous | 24 | 24 |
| name | 84 | 86 |
| sort_name | 1816 | 1818 |
| sort_name_ambiguous | 78 | 78 |
| unmatched | 19321 | 19316 |

重跑后 *_ambiguous 合计：**104** 个 key（所有候选见 `out/composer_ambiguous_review.csv`，随机 20 个见第 6 节）。

### d. 精度校验

已命中、且 src_birth 和 src_death 都不是 "unknown" 的作曲家共 4,826 个：

| 类别 | 个数 | 占比 |
|---|---|---|
| 相等 | 4067 | 84.27% |
| 相差 1 年以内 | 82 | 1.70% |
| 不一致 | 524 | 10.86% |
| mb_year_missing | 153 | 3.17% |

（mb_year_missing = MB 的生年或卒年为空，无法比较。）

不一致的细分：只有生年或只有卒年差 1 年以上的 401 个；生卒都差 1 年以上的 123 个；生卒都差 10 年以上的 83 个，其 method 分布 {'imslp_url': 59, 'sort_name': 17, 'alias': 4, 'imslp_url_ambiguous': 1, 'sort_name_ambiguous': 2}。
imslp_url 是精确键，这类不一致多半是 GiantMIDI 自带年份有错（例如下表 Byrd 1623-2013、Milhaud 1500-1892）；基于名字的（sort_name、alias、*_ambiguous）且生卒都差 10 年以上的，最值得人工看，全部列在本表之后。

不一致共 524 个，按 n_rows 降序前 30：

| source_key | n_rows | src 生-卒 | mb 生-卒 | mb_name | method |
|---|---|---|---|---|---|
| Buxtehude, Dietrich | 200 | 1630-1707 | 1637-1707 | Dieterich Buxtehude | imslp_url |
| Byrd, William | 200 | 1623-2013 | 1540-1623 | William Byrd | imslp_url |
| Chaminade, Cécile | 200 | 1857-1911 | 1857-1944 | Cécile Chaminade | imslp_url |
| Gabrieli, Andrea | 200 | 1530-1585 | 1533-1585 | Andrea Gabrieli | imslp_url |
| Marenzio, Luca | 200 | 1550-1599 | 1553-1599 | Luca Marenzio | imslp_url |
| Milhaud, Darius | 200 | 1500-1892 | 1892-1974 | Darius Milhaud | imslp_url |
| Palestrina, Giovanni Pierluigi da | 200 | 1520-1594 | 1525-1594 | Giovanni Pierluigi da Palestrina | imslp_url |
| Saint-Saëns, Camille | 200 | 1835-1911 | 1835-1921 | Camille Saint‐Saëns | imslp_url |
| Graun, Johann Gottlieb | 193 | 1700-1771 | 1703-1771 | Johann Gottlieb Graun | imslp_url |
| Dufay, Guillaume | 188 | 1390-1397 | 1397-1474 | Guillaume Dufay | imslp_url |
| Goudimel, Claude | 178 | 1572-1911 | 1514-1572 | Claude Goudimel | imslp_url |
| Stanford, Charles Villiers | 147 | 1852-1900 | 1852-1924 | Sir Charles Villiers Stanford | imslp_url |
| Senfl, Ludwig | 137 | 1480-1540 | 1486-1542 | Ludwig Senfl | imslp_url |
| Le Jeune, Claude | 120 | 1600-2020 | 1528-1600 | Claude Le Jeune | imslp_url |
| Hammerschmidt, Andreas | 119 | 1610-1675 | 1612-1675 | Andreas Hammerschmidt | imslp_url |
| Bridge, Frank | 117 | 1879-1922 | 1879-1941 | Frank Bridge | imslp_url |
| Janequin, Clément | 110 | 1480-1558 | 1485-1558 | Clément Janequin | imslp_url |
| Arcadelt, Jacob | 107 | 1500-1568 | 1507-1568 | Jacques Arcadelt | imslp_url |
| Agricola, Alexander | 106 | 1450-1506 | 1446-1506 | Alexander Agricola | imslp_url |
| Moszkowski, Moritz | 103 | 1854-1911 | 1854-1925 | Moritz Moszkowski | imslp_url |
| Binchois, Gilles | 102 | 1460-2022 | 1400-1460 | Gilles Binchois | imslp_url |
| Morley, Thomas | 96 | 1550-1602 | 1557-1602 | Thomas Morley | imslp_url |
| Glover, Stephen Ralph | 95 | 1810-1870 | 1813-1870 | Stephen Glover | imslp_url |
| O'Neill, Francis | 94 | 1848-1870 | 1848-1936 | Francis O'Neill | imslp_url |
| Parry, Charles Hubert Hastings | 92 | 1848-1911 | 1848-1918 | Hubert Parry | imslp_url |
| Bertrand, Anthoine de | 84 | 1581-1581 | 1540-1581 | Antoine de Bertrand | imslp_url |
| Kontski, Anton de | 83 | 1816-1899 | 1817-1889 | Anton de Kontski | imslp_url |
| Rore, Cipriano de | 81 | 1510-1565 | 1515-1565 | Cipriano de Rore | imslp_url |
| Shostakovich, Dmitry | 79 | 1906-1947 | 1906-1975 | Дмитрий Дмитриевич Шостакович | imslp_url |
| Compère, Loyset | 78 | 1440-1518 | 1445-1518 | Loyset Compère | imslp_url |

基于名字匹配、生卒都差 10 年以上的全部 23 个（疑似误配，需人工判断）：

| source_key | n_rows | src 生-卒 | mb 生-卒 | mb_name | method | mb_gid |
|---|---|---|---|---|---|---|
| Frech, Johann Georg | 32 | 1712-1786 | 1770-1864 | Johann Georg Frech | sort_name | 77859fc7-9ad5-4b6f-b5f0-b1b2eda647b2 |
| Leduc, Alphonse | 30 | 1841-1841 | 1804-1868 | Alphonse Leduc | sort_name | d6f26525-7ddb-433c-b8e1-d32f51e386de |
| Wilder, Philip van | 14 | 1100-1500 | 1500-1554 | Philip van Wilder | sort_name | 96710f53-8563-4345-a293-e8093bb86f00 |
| Sandoni, Pietro Giuseppe | 12 | 1490-1560 | 1685-1748 | Pietro Giuseppe Sandoni | sort_name | 5d13a376-9dd4-4d54-9f57-abad0bf75abb |
| Brymn, James Timothy | 11 | 1946-2024 | 1881-1946 | James “Tim” Brymn | alias | 048ddbbf-5fdf-4956-bb99-b8f9c2689029 |
| Loqueville, Richard | 11 | 1418-2020 | 1370-1418 | Richard Loqueville | sort_name | ca1558fe-ed6e-4821-aad9-622a4e9b65bc |
| Löfgren, Albert | 10 | 1854-1918 | 1872-1930 | Albert Löfgren | sort_name | 9078dacd-7bf6-49a3-989e-7819013efde1 |
| Nixon, Henry Cotter | 6 | 1912-1984 | 1842-1907 | Henry Cotter Nixon | sort_name | f4696396-998a-404e-8a78-8a703454ff5c |
| Padilla, José | 5 | 1889-1960 | 1955-2020 | José Padilla | sort_name | 3a238c56-3790-4a6a-89af-4aa0c71fa732 |
| Carl, Carl | 4 | 2009-2010 | 1830-1898 | Carl Carl | sort_name | d9277880-4a06-4d46-953c-5ea112e2ea62 |
| Fischer, Carl | 3 | 1872-2012 | 1913-1954 | Carl Fischer | sort_name | 9bb2e341-a898-46b8-9e57-20608cddce49 |
| Williams, Harry | 3 | 1879-1922 | 1927-1991 | Harry Williams | sort_name_ambiguous | c6b78829-fd1c-4841-8f17-e5606ccb23f9 |
| Gistou, Nicolo | 2 | 1609-2025 | 1560-1609 | Nicholas Gistou | alias | 2e580712-b97a-45e5-9803-47a7be76db9b |
| Goodman, Al | 2 | 1890-1972 | 1943-2010 | Al Goodman | sort_name | a47d580f-fe5b-4c27-ac7d-06e0ceed534f |
| Larsen, Nils | 2 | 1888-1937 | 1907-1973 | Nils Larsen | sort_name | 0d2e64f7-974e-4bb6-9d53-df9ab8430027 |
| Narekatsi, Grigor | 2 | 2025-2026 | 951-1003 | St. Gregory of Nareg | alias | 5ab4dd69-e60d-48e2-98f0-347822decee5 |
| Servidio, Luis | 2 | 1807-1858 | 1895-1961 | Luis Servidio | sort_name | 1f573f03-0867-47dc-8e30-10f1a0d923bd |
| Taylor, Edward | 2 | 1784-1863 | 1923-1985 | Eddie Taylor | alias | 3088612f-a12d-4929-9c97-c15da18788b3 |
| Campbell, Jimmy | 1 | 2012-2020 | 1944-2007 | Jimmy Campbell | sort_name_ambiguous | e7a33c51-8bd5-42ac-b00d-4e86193c8fd0 |
| Donovan, Walter | 1 | 2016-2016 | 1888-1964 | Walter Donovan | sort_name | 6aa24ea7-3ad0-4dc6-ac24-54288ba0fd2b |
| Franc, Guillaume | 1 | 1571-2021 | 1505-1570 | Guillaume Franc | sort_name | 763357ce-07ff-4b97-8cb8-296045de6cc3 |
| Mercier, René | 1 | 1973-2026 | 1896-1973 | René Mercier | sort_name | 4727b5ac-cd2d-4ce1-aeb1-6a331b5e9a85 |
| Swift, Richard | 1 | 1927-2003 | 1977-2018 | Richard Swift | sort_name | dd5f8909-245d-458b-833a-cd6b698399ce |

### e. 重跑后仍是"只差标点的候选"（name_mismatch_candidate），按 n_rows 降序前 30

共 164 个 key。repr 显示原样字符串，ascii 把非 ASCII 字符写成 \uXXXX 码位：

| source_key (repr) | n_rows | 候选 MB 名字 |
|---|---|---|
| 'CR, Srikanth' | 46 | 'CR Srikanth' / sort='CR Srikanth' / ascii='CR Srikanth' / 作品 0 |
| 'Clokey, Joseph Waddell' | 34 | 'Joseph W. Clokey' / sort='Clokey Joseph Waddell' / ascii='Joseph W. Clokey' / 作品 0 |
| 'Literes, Antonio' | 21 | 'Antonio de Literes' / sort='Literes, Antonio de' / ascii='Antonio de Literes' / 作品 35 |
| 'Meyer, Leopold de' | 20 | 'Leopold von Meyer' / sort='Meyer, Leopold von' / ascii='Leopold von Meyer' / 作品 0 |
| 'Eckhardt-Gramatté, Sophie-Carmen' | 13 | 'Sophie Carmen Eckhardt-Gramatté' / sort='Eckhardt-Gramatté, Sophie Carmen' / ascii='Sophie Carmen Eckhardt-Gramatt\xe9' / 作品 36 |
| 'Laurendeau, Louis Philippe' | 13 | 'Louis-Philippe Laurendeau' / sort='Laurendeau, Louis-Philippe' / ascii='Louis-Philippe Laurendeau' / 作品 0 |
| 'Soria, Luis de' | 13 | 'Luis Soria' / sort='Soria, Luis' / ascii='Luis Soria' / 作品 2 |
| 'Steenwick, Gisbert' | 13 | 'Gisbert van Steenwick' / sort='Steenwick, Gisbert van' / ascii='Gisbert van Steenwick' / 作品 0 |
| 'D., Henry' | 12 | 'Henry D' / sort='D, Henry' / ascii='Henry D' / 作品 0 |
| 'De Boni, Marco' | 11 | 'Marco Boni' / sort='Boni, Marco' / ascii='Marco Boni' / 作品 0 |
| 'Boom, Jan van' | 10 | 'Jan Boom' / sort='Boom, Jan' / ascii='Jan Boom' / 作品 0 |
| 'Chase, Alex' | 10 | 'Chase Alex' / sort='Chase Alex' / ascii='Chase Alex' / 作品 0 |
| 'David, Étienne' | 10 | 'David Étienne' / sort='Étienne, David' / ascii='David \xc9tienne' / 作品 0 |
| 'Fahrbach Sr., Philipp' | 10 | 'Philipp Fahrbach, Sr.' / sort='Fahrbach, Philipp, Sr.' / ascii='Philipp Fahrbach, Sr.' / 作品 3 |
| 'Lorenziti, Joseph Antoine' | 10 | 'Joseph-Antoine Lorenziti' / sort='Lorenziti, Joseph-Antoine' / ascii='Joseph-Antoine Lorenziti' / 作品 1 |
| 'Oliveira, Leandro de' | 9 | 'Leandro Oliveira' / sort='Oliveira, Leandro' / ascii='Leandro Oliveira' / 作品 0; 'Leandro Oliveira' / sort='Oliveira, Leandro' / ascii='Leandro Oliveira' / 作品 0 |
| 'Gämbär, Huseynli' | 8 | 'Qəmbər Hüseynli' / sort='Huseynli, Gambar' / ascii='Q\u0259mb\u0259r H\xfcseynli' / 作品 1 |
| 'Schmid, Johann C.' | 8 | 'Johann C. von Schmid' / sort='Schmid, Johann C. von' / ascii='Johann C. von Schmid' / 作品 0 |
| 'Martin, T. J.' | 7 | 'T.J. Martin' / sort='T.J. Martin' / ascii='T.J. Martin' / 作品 0 |
| 'Rouget de Lisle, Claude-Joseph' | 7 | 'Claude Joseph Rouget de Lisle' / sort='Rouget de Lisle, Claude Joseph' / ascii='Claude Joseph Rouget de Lisle' / 作品 12 |
| 'Boutmy, Jean-Baptiste-Joseph' | 6 | 'Jean-Baptiste Joseph Boutmy' / sort='Boutmy, Jean-Baptiste Joseph' / ascii='Jean-Baptiste Joseph Boutmy' / 作品 0 |
| 'Chavarria, Roque Jacinto' | 6 | 'Roque Jacinto de Chavarría' / sort='Chavarría, Roque Jacinto de' / ascii='Roque Jacinto de Chavarr\xeda' / 作品 1 |
| 'Christie, George' | 6 | 'Christie George' / sort='George, Christie' / ascii='Christie George' / 作品 0 |
| 'Koval, Marian' | 6 | 'Мариан Коваль' / sort="Koval', Marian" / ascii='\u041c\u0430\u0440\u0438\u0430\u043d \u041a\u043e\u0432\u0430\u043b\u044c' / 作品 7 |
| 'Meissonnier, Jean Antoine' | 6 | 'Jean-Antoine Meissonnier' / sort='Meissonnier, Jean-Antoine' / ascii='Jean-Antoine Meissonnier' / 作品 2 |
| 'Wenzel, Leopold de' | 6 | 'Léopold Wenzl' / sort='Wenzel Léopold' / ascii='L\xe9opold Wenzl' / 作品 1 |
| "Ziani, Marc'Antonio" | 6 | 'Marc’ Antonio Ziani' / sort='Ziani, Marc’ Antonio' / ascii='Marc\u2019 Antonio Ziani' / 作品 3 |
| 'Blackmar, A. E.' | 5 | 'A.E. Blackmar' / sort='Blackmar, A.E.' / ascii='A.E. Blackmar' / 作品 1 |
| 'Dupuy, Bernard Aymable' | 5 | 'Bernard-Aymable Dupuy' / sort='Dupuy, Bernard-Aymable' / ascii='Bernard-Aymable Dupuy' / 作品 0 |
| 'Haas, Eric' | 5 | 'Eric de Haas' / sort='de Haas, Eric' / ascii='Eric de Haas' / 作品 0 |

## 6. *_ambiguous 随机 20 个（第 8 节第 5c 项）

`out/composer_ambiguous_review.csv` 共 301 行候选、136 个 key。下面随机抽 20 个 key（种子 20261112），列出全部候选；"选中"是当前规则选的那个（composer 作品数最多）。

| 来源 | source_key | method | 选中 | mb_name | mb_sort_name | 生 | 卒 | composer 作品数 | mb_gid |
|---|---|---|---|---|---|---|---|---|---|
| GiantMIDI | Brooks, James | sort_name_ambiguous | 是 | James Brooks | Brooks, James |  |  | 16 | 58f1e2d5-9470-4e63-be3a-9fd75670e09e |
| GiantMIDI | Brooks, James | sort_name_ambiguous |  | James Brooks | Brooks, James | 1760 | 1809 | 4 | ad959409-a628-441f-9718-74d459777206 |
| GiantMIDI | Ford, John | sort_name_ambiguous |  | John Ford | Ford, John |  |  | 1 | 2dca630a-8343-455b-bdc4-0124ebe58dac |
| GiantMIDI | Ford, John | sort_name_ambiguous | 是 | John Ford | Ford, John | 1948 |  | 4 | 97250cff-3b4c-4303-b16d-66367e99cecf |
| GiantMIDI | Grancini, Michel Angelo | imslp_url_ambiguous | 是 | Michelangelo Grancino | Grancino, Michelangelo | 1605 | 1669 | 0 | ccf6dfc7-ba26-4ad1-b7ce-563ae6244716 |
| GiantMIDI | Grancini, Michel Angelo | imslp_url_ambiguous |  | Michelangelo Grancini | Grancini, Michelangelo | 1605 | 1669 | 0 | d28f9674-ebb0-4580-b8fa-a4623b6d4114 |
| GiantMIDI | Green, Eddie | sort_name_ambiguous |  | Eddie Green | Green, Eddie | 1891 | 1950 | 2 | e3e0bf39-20f6-46ac-807b-03443902d242 |
| GiantMIDI | Green, Eddie | sort_name_ambiguous | 是 | Eddie Green | Green, Eddie |  |  | 11 | 1044db86-4be8-46b6-be86-4e1c9b0840a0 |
| GiantMIDI | Jones, Billy | sort_name_ambiguous | 是 | Billy Jones | Jones, Billy |  |  | 5 | 40062810-ba4e-424a-8dad-8511cff079ff |
| GiantMIDI | Jones, Billy | sort_name_ambiguous |  | Billy Jones | Jones, Billy | 1949 | 1995 | 1 | cece214e-62bc-4252-be30-3f34acf2c946 |
| GiantMIDI | Jones, Billy | sort_name_ambiguous |  | Billy Jones | Jones, Billy | 1945 | 1982 | 4 | 8e410e1a-0fb6-40b9-bf74-6b34830e9088 |
| GiantMIDI | Kok, Leo | sort_name_ambiguous | 是 | Leo Kok | Kok, Leo |  |  | 5 | 3b77eb9f-b8f4-4b5f-a6d3-5398513e7d02 |
| GiantMIDI | Kok, Leo | sort_name_ambiguous |  | Léo Kok | Kok, Léo | 1893 | 1992 | 4 | 3740de81-9202-45bd-a7ed-a2029a7553e2 |
| GiantMIDI | Leach, James | sort_name_ambiguous |  | James Leach | Leach, James | 1762 | 1798 | 2 | 750f17f2-4718-443d-83b1-9726382bcdc0 |
| GiantMIDI | Leach, James | sort_name_ambiguous | 是 | James Leach | Leach, James |  |  | 34 | cf4c8991-02a3-4274-a17b-d43f85cf434f |
| GiantMIDI | Linley, Thomas | imslp_url_ambiguous |  | Thomas Linley | Linley, Thomas | 1733 | 1795 | 9 | a591d129-9945-4571-b719-329ea7c13ef0 |
| GiantMIDI | Linley, Thomas | imslp_url_ambiguous | 是 | Thomas Linley | Linley, Thomas | 1756 | 1778 | 43 | 6a2e17c0-cbbd-45ff-a163-cfcc79bb81ea |
| GiantMIDI | Mariotti, Mario | sort_name_ambiguous | 是 | Mario Mariotti | Mariotti, Mario |  |  | 1 | 9c9902d3-ae12-495f-8b82-e17523ccb423 |
| GiantMIDI | Mariotti, Mario | sort_name_ambiguous |  | Mario Mariotti | Mariotti, Mario | 1936 | 1997 | 1 | 3e779aab-5b32-4f87-9839-e981ad7e8508 |
| GiantMIDI | Martin, John | sort_name_ambiguous |  | John Martin | Martin, John | 1953 |  | 2 | c6cc0eae-2857-4b7e-b890-f9a63446846c |
| GiantMIDI | Martin, John | sort_name_ambiguous |  | John Martin | Martin, John |  |  | 4 | a7962d26-fcee-41d4-b768-68661b5cfe19 |
| GiantMIDI | Martin, John | sort_name_ambiguous | 是 | John Martin | Martin, John |  |  | 7 | 5aaa5437-a687-4f77-8f0c-c8e9e4f59cee |
| GiantMIDI | Roberts, John | sort_name_ambiguous | 是 | John Roberts | Roberts, John | 1807 | 1876 | 1 | bf9c5e89-1688-468a-b7bb-a7472bb0cf8e |
| GiantMIDI | Roberts, John | sort_name_ambiguous |  | John Roberts | Roberts, John | 1944 | 2025 | 1 | 48e81f0b-df1d-4df9-87cd-ae98f7da9f02 |
| GiantMIDI | Walsh, James | sort_name_ambiguous |  | James Walsh | Walsh, James | 1948 | 2023 | 3 | 6e56aad4-36b1-4175-94fd-8ab4b959d494 |
| GiantMIDI | Walsh, James | sort_name_ambiguous | 是 | James Walsh | Walsh, James | 1980 |  | 5 | 0eed8db5-bf45-41c0-a990-057f1a773451 |
| GiantMIDI | Wilson, Joe | sort_name_ambiguous |  | Joe Wilson | Wilson, Joe |  |  | 1 | 194d025d-a423-4076-b1ac-38ebe58cf01e |
| GiantMIDI | Wilson, Joe | sort_name_ambiguous |  | Joe Wilson | Wilson, Joe | 1841 | 1875 | 1 | 9ea84642-a143-433c-b133-2d095931cdd6 |
| GiantMIDI | Wilson, Joe | sort_name_ambiguous | 是 | Joe Wilson | Wilson, Joe |  |  | 24 | 910473b6-467a-49c6-b744-b0ec88a92671 |
| IMSLP | Garreta, Juli | imslp_url_ambiguous | 是 | Juli Garreta i Arboix | Garreta i Arboix, Juli | 1875 | 1925 | 16 | 732a2596-0d59-4247-8afd-e2b42b238c9c |
| IMSLP | Garreta, Juli | imslp_url_ambiguous |  | Juli Garreta | Garreta, Juli | 1875 | 1925 | 2 | fa21a630-c9b7-4d28-ae31-0f7c376066b5 |
| IMSLP | Illiashenko, André | imslp_url_ambiguous | 是 | Андрей Ильяшенко | Illiashenko, André | 1884 | 1954 | 3 | 61597b9b-4f92-4be1-9834-60a19f18ed39 |
| IMSLP | Illiashenko, André | imslp_url_ambiguous |  | Andrei Ilyashenko | Ilyashenko, Andrei | 1884 | 1954 | 0 | 8d1776a7-dd8c-4984-8a7f-6d22a5baaaad |
| IMSLP | Martin, John | sort_name_ambiguous |  | John Martin | Martin, John | 1953 |  | 2 | c6cc0eae-2857-4b7e-b890-f9a63446846c |
| IMSLP | Martin, John | sort_name_ambiguous |  | John Martin | Martin, John |  |  | 4 | a7962d26-fcee-41d4-b768-68661b5cfe19 |
| IMSLP | Martin, John | sort_name_ambiguous | 是 | John Martin | Martin, John |  |  | 7 | 5aaa5437-a687-4f77-8f0c-c8e9e4f59cee |
| IMSLP | Peters, Rob | sort_name_ambiguous |  | Rob Peters | Peters, Rob |  |  | 1 | b319a24e-4d9c-4c78-8d8c-dbd12b2c8421 |
| IMSLP | Peters, Rob | sort_name_ambiguous | 是 | Rob Peters | Peters, Rob | 1948 | 2013 | 5 | 0c51e9d3-08a3-4f05-b0e6-049ff8b49440 |
| IMSLP | Ross, John | sort_name_ambiguous |  | John Ross | Ross, John |  |  | 1 | b92d14ee-5b93-4502-a816-6d422386ff58 |
| IMSLP | Ross, John | sort_name_ambiguous |  | John Ross | Ross, John |  |  | 8 | ec7e5c9d-e8dc-4ee6-ae77-caa6e58f8c48 |
| IMSLP | Ross, John | sort_name_ambiguous | 是 | John Ross | Ross, John |  |  | 10 | 8d885025-e656-4ae0-b813-7fd1f7e1628f |
| IMSLP | Wright, Lawrence | imslp_url_ambiguous |  | Gene Williams | Williams, Gene | 1888 | 1964 | 0 | 8042fa01-08a3-463f-b32f-1524d7781d28 |
| IMSLP | Wright, Lawrence | imslp_url_ambiguous | 是 | Lawrence Wright | Wright, Lawrence | 1888 | 1964 | 3 | 9c77d09d-3a0c-49e6-b93e-a631bf81cb09 |
| MAESTRO | Johann Strauss | name_ambiguous |  | Johann Strauss | Strauss, Johann | 1804 | 1849 | 86 | 725fb443-0a26-42f8-b4b7-5257b3a61eb5 |
| MAESTRO | Johann Strauss | name_ambiguous | 是 | Johann Strauss | Strauss, Johann | 1825 | 1899 | 1029 | 8255db36-4902-4cf6-8612-0f2b4288bc9a |
| MAESTRO | Johann Strauss | name_ambiguous |  | Johann Strauss | Strauss, Johann | 1866 | 1939 | 1 | 67f113aa-4c2a-4ec2-85cc-96c60fa9dceb |

**平手问题**：28 个 ambiguous key 的最高 composer 作品数并列（{'GiantMIDI': 20, 'IMSLP': 8}）。当前规则对平手没有确定的取舍，选哪个取决于数据库返回的行顺序，所以重跑可能换人（第 4.2 节的 Went, Johann 就是这样）。全部列出：

| 来源 | source_key | method | 并列的作品数 | 并列候选 |
|---|---|---|---|---|
| GiantMIDI | Agostini, Paolo | imslp_url_ambiguous | 0 | Paolo Agostini (1583-1629, e15b27f2); Paolo Agostino (1583-1629, 1de63f62) |
| GiantMIDI | Brown, William | sort_name_ambiguous | 1 | William Brown (-, d6951568); William Brown (1938-2004, 9cf3b536) |
| GiantMIDI | Burmester, Willy | imslp_url_ambiguous | 0 | Willy Burmeister (1869-1933, bbf2c990); Willy Burmester (1869-1933, fb79a8d8) |
| GiantMIDI | Campbell, Jimmy | sort_name_ambiguous | 1 | Jimmy Campbell (1944-2007, e7a33c51); Jimmy Campbell (1963-2003, 7a88d9fb) |
| GiantMIDI | Fisher, Leander | imslp_url_ambiguous | 1 | Leander Fischer (1850-, 179e27b7); Leander Fisher (1850-, 5cb13ef0) |
| GiantMIDI | Grancini, Michel Angelo | imslp_url_ambiguous | 0 | Michelangelo Grancino (1605-1669, ccf6dfc7); Michelangelo Grancini (1605-1669, d28f9674) |
| GiantMIDI | Jackson, Herman | sort_name_ambiguous | 1 | Herman Jackson (1965-, 14eb1e8b); Herman Jackson (-, 2d8aafad) |
| GiantMIDI | Jackson, James | alias_ambiguous | 1 | Siskiyou (-, 06ff439a); JayJax (-, 1c204449) |
| GiantMIDI | Jackson, Thomas | sort_name_ambiguous | 1 | Thomas Jackson (-, ff7fa71b); Thomas Jackson (1715-1781, ca284d0d) |
| GiantMIDI | James, Billy | sort_name_ambiguous | 1 | Billy James (-, e0ef1c2c); Billy James (1938-2011, 43e91279) |
| GiantMIDI | Johnson, Howard | sort_name_ambiguous | 2 | Howard Johnson (1956-, 540a5e63); Howard Johnson (1941-2021, b335705f) |
| GiantMIDI | Johnson, Lee | sort_name_ambiguous | 1 | Lee Johnson (-, a386570b); Lee Johnson (-, febbf0c1) |
| GiantMIDI | Mariotti, Mario | sort_name_ambiguous | 1 | Mario Mariotti (-, 9c9902d3); Mario Mariotti (1936-1997, 3e779aab) |
| GiantMIDI | Moore, Robert | sort_name_ambiguous | 1 | Robert Moore (-, 762e4844); Robert Moore (-, e05a5102) |
| GiantMIDI | Papen, Frans | imslp_url_ambiguous | 0 | Alex Papen (1882-1965, 42d15c94); Frans Papen (1849-1906, 6dbeddd8) |
| GiantMIDI | Roberts, John | sort_name_ambiguous | 1 | John Roberts (1807-1876, bf9c5e89); John Roberts (1944-2025, 48e81f0b) |
| GiantMIDI | Smith, Carl | sort_name_ambiguous | 1 | Carl Smith (-, 726186ed); Carl Smith (1927-2010, bc933822) |
| GiantMIDI | Valentin, Karl | imslp_url_ambiguous | 2 | Karl Valentin (1853-1918, f70d14f5); Karl Valentin (1882-1948, f1e493e6) |
| GiantMIDI | Went, Johann | imslp_url_ambiguous | 0 | Johann Went (1745-1801, 3d8eed07); Jan Nepomuk Vent (1745-1801, a489c27a) |
| GiantMIDI | Wood, David | sort_name_ambiguous | 1 | David Wood (-, f27405a7); David Wood (-, 39c3e6af) |
| IMSLP | Brown, William | sort_name_ambiguous | 1 | William Brown (-, d6951568); William Brown (1938-2004, 9cf3b536) |
| IMSLP | Campbell, William | sort_name_ambiguous | 1 | William Campbell (-, 878e9a8a); William Campbell (-, 3a57f61b) |
| IMSLP | Fisher, Leander | imslp_url_ambiguous | 1 | Leander Fischer (1850-, 179e27b7); Leander Fisher (1850-, 5cb13ef0) |
| IMSLP | James, Billy | sort_name_ambiguous | 1 | Billy James (-, e0ef1c2c); Billy James (1938-2011, 43e91279) |
| IMSLP | Johnson, Howard | sort_name_ambiguous | 2 | Howard Johnson (1956-, 540a5e63); Howard Johnson (1941-2021, b335705f) |
| IMSLP | Johnson, Lee | sort_name_ambiguous | 1 | Lee Johnson (-, a386570b); Lee Johnson (-, febbf0c1) |
| IMSLP | Moore, Robert | sort_name_ambiguous | 1 | Robert Moore (-, 762e4844); Robert Moore (-, e05a5102) |
| IMSLP | Roberts, John | sort_name_ambiguous | 1 | John Roberts (1807-1876, bf9c5e89); John Roberts (1944-2025, 48e81f0b) |

## 7. 命中但 MB 生卒年都为空（method 为 name、alias 或 *_ambiguous）

总数：**116** 个 key（IMSLP 30, MAESTRO 0, GiantMIDI 86）。按 n_rows 降序前 50：

| 来源 | source_key | n_rows | mb_name | method | mb_gid |
|---|---|---|---|---|---|
| GiantMIDI | Alexander, Robert | 95 | Salis | alias | b3d4625b-c823-4c17-95c1-45e12ed801a4 |
| IMSLP | Alexander, Robert | 61 | Salis | alias | b3d4625b-c823-4c17-95c1-45e12ed801a4 |
| GiantMIDI | Moore, Robert | 29 | Robert Moore | sort_name_ambiguous | 762e4844-9513-4c67-b8ba-6e45c98f3b48 |
| GiantMIDI | Andrews, Mark | 25 | Mark Andrews | sort_name_ambiguous | d94d50aa-101f-4fbf-8418-c3419b4503e5 |
| IMSLP | Christo, José Garcia de | 17 | José Garcia de Christo | name | f9ccfdca-8020-4101-9e00-4d94f8f1be49 |
| GiantMIDI | Christo, José Garcia de | 17 | José Garcia de Christo | name | f9ccfdca-8020-4101-9e00-4d94f8f1be49 |
| GiantMIDI | Wood, David | 12 | David Wood | sort_name_ambiguous | f27405a7-83ab-4996-ac67-f3cfcb2126c8 |
| GiantMIDI | Finotti, Marco | 11 | Marc | alias | a231d225-a07b-4ea4-a194-5afb304e4bba |
| IMSLP | Ross, John | 11 | John Ross | sort_name_ambiguous | 8d885025-e656-4ae0-b813-7fd1f7e1628f |
| GiantMIDI | Ross, John | 11 | John Ross | sort_name_ambiguous | 8d885025-e656-4ae0-b813-7fd1f7e1628f |
| GiantMIDI | Smith, Carl | 11 | Carl Smith | sort_name_ambiguous | 726186ed-5430-455d-9723-6e2d6b47b924 |
| GiantMIDI | Franchois de Gemblaco, Johannes | 10 | Johannes Franchois de Gemblaco | name | a4b02f68-fff7-49e2-a6ab-b787b77b05e6 |
| GiantMIDI | Evans, George | 9 | George Evans | sort_name_ambiguous | c77e62ff-f2f8-418e-8ce3-bbdeaa5dacad |
| GiantMIDI | Le Heurteur, Guillaume | 9 | Guillaume le Heurteur | name | 9a8a38e2-b79d-4d0f-9968-b28c46e83ae5 |
| GiantMIDI | De Costa, Harry | 8 | Harry DeCosta | alias | 6ea37e05-8bce-4ec5-bd80-40730d23eeab |
| GiantMIDI | Roat, Charles E. | 8 | Charles E. Roat | name | de6c005b-3046-4bc6-b599-dd93c6cf7748 |
| GiantMIDI | Jacobs, Paul | 6 | Paul Jacobs | sort_name_ambiguous | 14abc84c-8c36-42a6-b684-ff9c1b334d62 |
| GiantMIDI | Smith, Emily | 6 | Emily Smith | sort_name_ambiguous | 3048e0ac-93ce-4f84-b987-0c117d40991e |
| GiantMIDI | Myers, Richard | 5 | Thoreau | alias | 784a58a9-5ad7-4318-a640-32615b1fc859 |
| IMSLP | Roat, Charles E. | 5 | Charles E. Roat | name | de6c005b-3046-4bc6-b599-dd93c6cf7748 |
| GiantMIDI | Wilson, Joe | 5 | Joe Wilson | sort_name_ambiguous | 910473b6-467a-49c6-b744-b0ec88a92671 |
| GiantMIDI | Heron, Henry | 4 | Henry Heron | name | ccc9a717-0645-45e3-9fc6-28c7d7f7c690 |
| GiantMIDI | James, Billy | 4 | Billy James | sort_name_ambiguous | e0ef1c2c-4093-4bd2-9f40-61e8d4927520 |
| GiantMIDI | Johnson, Lee | 4 | Lee Johnson | sort_name_ambiguous | a386570b-c66b-4a93-b53c-f6c4fbe5dd7b |
| GiantMIDI | Perkins, Ray | 4 | Ray Perkins | name | 7717e5ef-1279-4940-bb09-0feccb583bc3 |
| GiantMIDI | Shepherd, John | 4 | Jan Schaap | alias | 0e08930a-9174-4eac-9530-ee8f863a3972 |
| GiantMIDI | Williams, Gus | 4 | Guus Willemse | alias | e294663e-074a-4f3f-8519-f156be71b0b3 |
| GiantMIDI | Brooks, James | 3 | James Brooks | sort_name_ambiguous | 58f1e2d5-9470-4e63-be3a-9fd75670e09e |
| GiantMIDI | Costa, Alberto | 3 | Alberto Costa | sort_name_ambiguous | d9b7db78-187e-4099-8868-6860dedb22e0 |
| GiantMIDI | Deppen, Jessie L. | 3 | Jessie L. Deppen | name | ac56706c-27fd-415b-b535-2a25c68bc714 |
| GiantMIDI | Dunn, Michael | 3 | Mike Dunn | alias | 18cc0f21-d54f-4cb4-9248-c9b68e3e24db |
| GiantMIDI | Johns, Al | 3 | Ira Kosloff | alias | 13079eb7-8472-4c68-9a4c-c9eb14cbd65d |
| GiantMIDI | King, David | 3 | David King | sort_name_ambiguous | 19187be6-6c2c-421b-83ac-a8c04a725dfd |
| GiantMIDI | Libert, Gualterius | 3 | Gautier Libert | alias | 7dbdc3a4-4683-4396-a38a-8e9c50292727 |
| IMSLP | Moore, Robert | 3 | Robert Moore | sort_name_ambiguous | 762e4844-9513-4c67-b8ba-6e45c98f3b48 |
| IMSLP | Paul, Jean | 3 | Raúl Bernal | alias | 3a29ea93-281e-4116-b627-5f328f2d1d0d |
| GiantMIDI | Paul, Jean | 3 | Raúl Bernal | alias | 3a29ea93-281e-4116-b627-5f328f2d1d0d |
| GiantMIDI | Rupp, Carl | 3 | Carl Rupp | name | 721ed99b-a25c-4647-a8f3-b1a216c1892f |
| GiantMIDI | Thorley, Thomas | 3 | Thomas Thorley | name | e9c7e9f7-7fd1-4e77-84cb-5d329f2b773e |
| GiantMIDI | Williams, Thomas | 3 | Thomas Williams | sort_name_ambiguous | 2c30c782-6213-43c2-b258-3a7be8990ada |
| GiantMIDI | Wood, Leo | 3 | Leo Wood | sort_name_ambiguous | 4b99d94c-41e9-4350-9195-39c0720d5dbd |
| IMSLP | Campbell, William | 2 | William Campbell | sort_name_ambiguous | 878e9a8a-12e5-465f-893e-5b2e2166de93 |
| IMSLP | Finotti, Marco | 2 | Marc | alias | a231d225-a07b-4ea4-a194-5afb304e4bba |
| GiantMIDI | Flanagan, T. Jay | 2 | T. Jay Flanagan | name | cddc2709-fcd1-4101-b2ac-ef76a409f129 |
| GiantMIDI | Fuchs, Valentin | 2 | The Fox | alias | 9267c185-e4f0-453b-9d48-68c0f57ff752 |
| GiantMIDI | Gallois, Charles | 2 | CG Sax | alias | 476a397c-152e-4751-a8ef-778eff0be413 |
| GiantMIDI | Isenberg, Gabriel | 2 | Isenberg | alias | 6ac7f27f-fc32-496e-99c3-e2ff9180a2de |
| IMSLP | James, Billy | 2 | Billy James | sort_name_ambiguous | e0ef1c2c-4093-4bd2-9f40-61e8d4927520 |
| IMSLP | Kok, Leo | 2 | Leo Kok | sort_name_ambiguous | 3b77eb9f-b8f4-4b5f-a6d3-5398513e7d02 |
| GiantMIDI | Kok, Leo | 2 | Leo Kok | sort_name_ambiguous | 3b77eb9f-b8f4-4b5f-a6d3-5398513e7d02 |

## 8. artist_without_works 复核表（第 8 节第 6 项）

文件：`out/composer_artist_without_works_review.csv`。每行是一个来源 key 和一个同名 MB artist（同名的 artist 在 composer 关系下都没有作品）。src_year_first_min/max 只有 IMSLP 有，GiantMIDI 和 MAESTRO 留空。**没有自动采用任何一个。**

| 来源 | key 数 | 候选 artist 行数 | 涉及来源行数 |
|---|---|---|---|
| GiantMIDI | 2003 | 2486 | 10,160 |
| IMSLP | 588 | 768 | 2,360 |

按 n_rows 降序前 15 行：

| 来源 | source_key | n_rows | src 年份范围 | mb_name | mb 生-卒 | mb_area |
|---|---|---|---|---|---|---|
| GiantMIDI | Hill, Malcolm | 200 |  | Malcolm Hill | - | Melbourne |
| GiantMIDI | Schoonenbeek, Kees | 196 |  | Kees Schoonenbeek | - | Netherlands |
| GiantMIDI | Manookian, Jeff | 187 |  | Jeff Manookian | 1953- | United States |
| GiantMIDI | Josneau, Auguste | 157 |  | Auguste Josneau | -1905 |  |
| GiantMIDI | Leys, Peter | 153 |  | Peter Leys | 1958- |  |
| GiantMIDI | Allard, Michel | 110 |  | Michel Allard | - | Canada |
| GiantMIDI | Cruz, Antonio de la | 99 |  | Antonio De La Cruz | - | Cuba |
| IMSLP | Allard, Michel | 92 | 1974-2016 | Michel Allard | - | Canada |
| GiantMIDI | St. Clair, Richard | 91 |  | Richard St. Clair | - |  |
| GiantMIDI | Barradas, Carmen | 90 |  | Carmen Barradas | 1888-1963 | Uruguay |
| GiantMIDI | Lack, Théodore | 89 |  | Théodore Lack | 1846-1921 | France |
| IMSLP | Barradas, Carmen | 87 | 1919-1958 | Carmen Barradas | 1888-1963 | Uruguay |
| IMSLP | Lack, Théodore | 83 | 1869-1910 | Théodore Lack | 1846-1921 | France |
| GiantMIDI | Lambert, Edward | 77 |  | Edward Lambert | 1951- | United Kingdom |
| GiantMIDI | McManus, Stephen | 76 |  | Stephen McManus | - |  |

## 9. MAESTRO 复核（第 8 节第 7 项）

- `out/maestro_composer_review.csv`：58 行（composer_main 和 arranger 各算一个角色），已含 example_title、title_count 列：True。
- `out/maestro_composite_review.csv`：27 个含 " / " 的字符串。标题示例已改为去重后的前三个不同标题。**没有自动判断谁是原作曲家。**

| canonical_composer | composer_main → MB | method | arranger → MB | method | 标题示例 1 |
|---|---|---|---|---|---|
| Charles Gounod / Franz Liszt | Charles Gounod | name | Franz Liszt | name | Faust Waltz |
| Felix Mendelssohn / Sergei Rachmaninoff | Felix Mendelssohn | name | Сергей Васильевич Рахманинов | alias | Scherzo |
| Franz Liszt / Camille Saint-Saëns | Franz Liszt | name | Camille Saint‐Saëns | name | Danse Macabre S555/R240 |
| Franz Liszt / Vladimir Horowitz | Franz Liszt | name | Vladimir Horowitz | name | Hungarian Rhapsody No. 15 (Horowitz edition) |
| Franz Schubert / Franz Liszt | Franz Schubert | name | Franz Liszt | name | Der Mueller und der Bach |
| Franz Schubert / Leopold Godowsky | Franz Schubert | name | Leopold Godowsky | name | Moment Musical Op. 94 No. 3 in F-sharp Minor |
| Fritz Kreisler / Sergei Rachmaninoff | Fritz Kreisler | name | Сергей Васильевич Рахманинов | alias | Liebesfreud |
| Georges Bizet / Ferruccio Busoni | Georges Bizet | name | Ferruccio Busoni | name | Sonatina No. 6, BV284 “Fantasia da Camera super Carmen” |
| Georges Bizet / Moritz Moszkowski | Georges Bizet | name | Moritz Moszkowski | name | Chanson Boheme de l'Opera "Carmen" by Georges Bizet |
| Georges Bizet / Vladimir Horowitz | Georges Bizet | name | Vladimir Horowitz | name | Carmen Variations |
| Giuseppe Verdi / Franz Liszt | Giuseppe Verdi | name | Franz Liszt | name | Rigoletto Parap. |
| Isaac Albéniz / Leopold Godowsky | Isaac Albéniz | name | Leopold Godowsky | name | Tango |
| Johann Christian Fischer / Wolfgang Amadeus Mozart | Johann Christian Fischer | name | Wolfgang Amadeus Mozart | name | 12 Variations on a Theme from a Menuet by Fischer |
| Johann Sebastian Bach / Egon Petri | Johann Sebastian Bach | name | Egon Petri | name | "Sheep May Safely Graze" |
| Johann Sebastian Bach / Ferruccio Busoni | Johann Sebastian Bach | name | Ferruccio Busoni | name | "Wachet  auf, ruft uns die Stimme' BWV 645 |
| Johann Sebastian Bach / Franz Liszt | Johann Sebastian Bach | name | Franz Liszt | name | Prelude and Fugue in A Minor, S.462/1 |
| Johann Sebastian Bach / Myra Hess | Johann Sebastian Bach | name |  | unmatched | Jesu, Joy of Man’s Desiring, BWV 147 |
| Johann Strauss / Alfred Grünfeld | Johann Strauss | name_ambiguous | Alfred Grünfeld | name | Soiree de Vienne, Op. 56 (Concert Paraphrase on the overture from Die Fledermaus) |
| Mikhail Glinka / Mily Balakirev | Михаил Иванович Глинка | alias | Милий Алексеевич Балакирев | alias | Lark |
| Niccolò Paganini / Franz Liszt | Niccolò Paganini | name | Franz Liszt | name | Etude No. 6 in A Minor |
| Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | Николай Андреевич Римский‐Корсаков | alias | Сергей Васильевич Рахманинов | alias | The Flight of the Bunble-Bee |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | Пётр Ильич Чайковский | alias | Михаил Плетнёв | alias | Andante Maestoso from "Nutcracker Suite" |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Пётр Ильич Чайковский | alias | Сергей Васильевич Рахманинов | alias | Lullaby |
| Richard Wagner / Franz Liszt | Richard Wagner | name | Franz Liszt | name | IsoldasLiebestod |
| Robert Schumann / Franz Liszt | Robert Schumann | name | Franz Liszt | name | Widmung |
| Sergei Rachmaninoff / György Cziffra | Сергей Васильевич Рахманинов | alias | Georges Cziffra | alias | Flight of B.B. |
| Sergei Rachmaninoff / Vyacheslav Gryaznov | Сергей Васильевич Рахманинов | alias | Vyacheslav Gryaznov | name | Italian Polka |

## 10. mb_name_latin（第 8 节第 8 项）

核对过 artist_alias 的列：有 locale（text）和 primary_for_locale（boolean）。取法：primary_for_locale 为真、locale 非空、名字全是拉丁字母的别名，优先 locale=en，其次 en_*，再其次按 locale 字母序；都没有就用 sort_name 翻转。来源记在新列 mb_name_latin_source。mb_name 保持 MB 原样。

artist_alias 中最常见的 (locale, primary_for_locale) 组合：

| locale | primary_for_locale | 行数 |
|---|---|---|
| None | False | 418,284 |
| en | True | 31,112 |
| en | False | 24,982 |
| ja | True | 12,599 |
| ja | False | 8,215 |
| ru | False | 5,268 |
| ru | True | 4,151 |
| lv | False | 2,782 |
| ko | False | 2,649 |
| de | False | 2,053 |
| ko | True | 1,949 |
| zh_Hant | False | 1,277 |
| he | True | 1,228 |
| en_US | False | 1,119 |
| fr | False | 1,093 |

已命中作曲家的 mb_name_latin_source 分布：

| 来源 | 命中数 | alias:en | alias:其他 locale | sort_name_flipped |
|---|---|---|---|---|
| IMSLP | 2954 | 167 | 32 | 2755 |
| MAESTRO | 43 | 22 | 4 | 17 |
| GiantMIDI | 8070 | 254 | 82 | 7734 |

MAESTRO 全部命中作曲家的 mb_name 与 mb_name_latin 对照（mb_name 不是拉丁字母或与来源写法不同的，才需要 mb_name_latin）：

| source_key | mb_name | mb_name_latin | 来源 |
|---|---|---|---|
| Alban Berg | Alban Berg | Alban Berg | sort_name_flipped |
| Alexander Scriabin | Александр Николаевич Скрябин | Alexander Scriabin | alias:en |
| Antonio Soler | Padre Antonio Soler | Antoni Soler | alias:ca |
| Carl Maria von Weber | Carl Maria von Weber | Carl Maria von Weber | sort_name_flipped |
| Charles Gounod | Charles Gounod | Charles Gounod | sort_name_flipped |
| Claude Debussy | Claude Debussy | Claude Debussy | alias:en |
| César Franck | César Franck | César Franck | alias:en |
| Domenico Scarlatti | Domenico Scarlatti | Domenico Scarlatti | sort_name_flipped |
| Edvard Grieg | Edvard Grieg | Edvard Grieg | sort_name_flipped |
| Felix Mendelssohn | Felix Mendelssohn | Felix Mendelssohn | alias:en |
| Franz Liszt | Franz Liszt | Liszt Ferenc | alias:hu |
| Franz Schubert | Franz Schubert | Franz Schubert | alias:en |
| Fritz Kreisler | Fritz Kreisler | Fritz Kreisler | sort_name_flipped |
| Frédéric Chopin | Fryderyk Chopin | Frédéric Chopin | alias:en |
| George Enescu | George Enescu | Georges Enesco | alias:fr |
| George Frideric Handel | George Frideric Handel | George Frideric Handel | alias:en |
| Georges Bizet | Georges Bizet | Georges Bizet | sort_name_flipped |
| Giuseppe Verdi | Giuseppe Verdi | Giuseppe Verdi | alias:en |
| Henry Purcell | Henry Purcell | Henry Purcell | sort_name_flipped |
| Isaac Albéniz | Isaac Albéniz | Isaac Albéniz | sort_name_flipped |
| Jean-Philippe Rameau | Jean‐Philippe Rameau | Jean‐Philippe Rameau | sort_name_flipped |
| Johann Christian Fischer | Johann Christian Fischer | Johann Christian Fischer | sort_name_flipped |
| Johann Pachelbel | Johann Pachelbel | Johann Pachelbel | sort_name_flipped |
| Johann Sebastian Bach | Johann Sebastian Bach | Johann Sebastian Bach | alias:en |
| Johann Strauss | Johann Strauss | Johann Strauss II | alias:en |
| Johannes Brahms | Johannes Brahms | Johannes Brahms | alias:en |
| Joseph Haydn | Joseph Haydn | Joseph Haydn | sort_name_flipped |
| Leoš Janáček | Leoš Janáček | Leoš Janáček | sort_name_flipped |
| Ludwig van Beethoven | Ludwig van Beethoven | Ludwig van Beethoven | alias:en |
| Mikhail Glinka | Михаил Иванович Глинка | Mikhail Glinka | alias:en |
| Mily Balakirev | Милий Алексеевич Балакирев | Mily Balakirev | alias:en |
| Modest Mussorgsky | Модест Петрович Мусоргский | Modest Mussorgsky | alias:en |
| Muzio Clementi | Muzio Clementi | Muzio Clementi | sort_name_flipped |
| Niccolò Paganini | Niccolò Paganini | Nikolo Paganīni | alias:lv |
| Nikolai Medtner | Николай Карлович Метнер | Nikolai Medtner | alias:en |
| Nikolai Rimsky-Korsakov | Николай Андреевич Римский‐Корсаков | Nikolai Rimsky‐Korsakov | alias:en |
| Orlando Gibbons | Orlando Gibbons | Orlando Gibbons | sort_name_flipped |
| Percy Grainger | Percy Grainger | Percy Grainger | sort_name_flipped |
| Pyotr Ilyich Tchaikovsky | Пётр Ильич Чайковский | Pyotr Ilyich Tchaikovsky | alias:en |
| Richard Wagner | Richard Wagner | Richard Wagner | alias:en |
| Robert Schumann | Robert Schumann | Robert Schumann | alias:en |
| Sergei Rachmaninoff | Сергей Васильевич Рахманинов | Sergei Rachmaninoff | alias:en |
| Wolfgang Amadeus Mozart | Wolfgang Amadeus Mozart | Wolfgang Amadeus Mozart | alias:en |

## 11. 年份格式检查（第 8 节第 9 项）

对每个文件里所有年份列，统计形如 "1810.0" 的值的个数；再随机抽 10 行原样列出。

| 文件 | 年份列 | 含小数点的值个数 |
|---|---|---|
| composer_map_imslp.csv | mb_birth_year, mb_death_year | 0 |
| composer_map_maestro.csv | mb_birth_year, mb_death_year | 0 |
| composer_map_giantmidi.csv | mb_birth_year, mb_death_year | 0 |
| composer_ambiguous_review.csv | mb_birth_year, mb_death_year | 0 |
| composer_validation.csv | src_birth, src_death, mb_birth_year, mb_death_year | 0 |
| composer_unmatched_candidates.csv | mb_birth_year, mb_death_year | 0 |
| composer_artist_without_works_review.csv | src_year_first_min, src_year_first_max, mb_birth_year, mb_death_year | 0 |
| maestro_composer_review.csv | mb_birth_year, mb_death_year | 0 |

随机 10 行：composer_map_imslp.csv

| source_key | mb_birth_year | mb_death_year |
|---|---|---|
| Chollot, Emile |  |  |
| Manceau, Adrien |  |  |
| Baumann, Emmanuel |  |  |
| Ihm, Max |  |  |
| Graf B., Vincenz |  |  |
| Hannikainen, Ilmari | 1892 | 1955 |
| Ham, S. G. Van |  |  |
| Couceiro, Paulo |  |  |
| Bertelin, Albert | 1872 | 1951 |
| Hebbel, Heinrich |  |  |

随机 10 行：composer_map_maestro.csv

| source_key | mb_birth_year | mb_death_year |
|---|---|---|
| Robert Schumann | 1810 | 1856 |
| Nikolai Rimsky-Korsakov | 1844 | 1908 |
| Felix Mendelssohn | 1809 | 1847 |
| Pyotr Ilyich Tchaikovsky | 1840 | 1893 |
| Frédéric Chopin | 1810 | 1849 |
| George Frideric Handel | 1685 | 1759 |
| Nikolai Medtner | 1880 | 1951 |
| Fritz Kreisler | 1875 | 1962 |
| Ludwig van Beethoven | 1770 | 1827 |
| Alexander Scriabin | 1872 | 1915 |

随机 10 行：composer_map_giantmidi.csv

| source_key | mb_birth_year | mb_death_year |
|---|---|---|
| Lindeman, Ludvig Mathias | 1812 | 1887 |
| Stein, Richard Heinrich |  |  |
| Thomas, David Evan | 1958 |  |
| Zbierzchowski, Wladyslaw |  |  |
| Schneider, Conrad Michael |  |  |
| Lübbert, Friedrich | 1818 | 1892 |
| Dion, Denis Alain |  |  |
| Spermalogi, G. |  |  |
| Terestchenko, Théodore |  |  |
| Booth, Frank |  |  |

随机 10 行：composer_validation.csv

| source_key | src_birth | src_death | mb_birth_year | mb_death_year |
|---|---|---|---|---|
| Thomas, James |  |  |  |  |
| Merulo, Claudio | 1533 | 1604 | 1533 | 1604 |
| Giraldoni, Leone | 1824 | 1897 | 1824 | 1897 |
| Zavateri, Lorenzo Gaetano | 1690 | 1764 | 1690 | 1764 |
| Salvatore, Giovanni | 1620 | 1688 | 1611 | 1688 |
| Castello, Dario | 1590 | 1650 |  |  |
| Croubelis, Simoni dall | 1727 | 1790 | 1727 | 1790 |
| Fürstenau, Kaspar | 1772 | 1819 | 1772 | 1819 |
| Russell, William | 1777 | 1813 | 1777 | 1813 |
| Ristori, Giovanni Alberto | 1692 | 1753 | 1692 | 1753 |

## 12. MB 里的 IMSLP 链接（第 8 节第 10 项）

### a. 数量与类型

musicbrainz.url 表里含 imslp.org 的 URL 共 **28,248** 个（一个 URL 可以连多个实体，所以下面两表的条数之和可以和它不同）。

**l_artist_url（挂在 artist 上）**：共 7,816 条

| link_type | 条数 | 5 个示例 URL |
|---|---|---|
| IMSLP (754, artist→url) | 7,813 | https://imslp.org/wiki/Category:Dalua,_Alonso<br>https://imslp.org/wiki/Category:Schrammel,_Johann<br>https://imslp.org/wiki/Category:Lange_Sr.,_Samuel_de<br>https://imslp.org/wiki/Category:D%C3%A9d%C3%A9,_Eug%C3%A8ne<br>https://imslp.org/wiki/Category:Hamilton,_Newburgh |
| biography (182, artist→url) | 1 | https://imslp.org/wiki/Category:Chaubet,_Charles/Librettist |
| discography page (184, artist→url) | 1 | https://imslp.org/wiki/Category:Oxenford,_Edward |
| image (173, artist→url) | 1 | https://web.archive.org/web/20240321000804im_/https://imslp.org/images/thumb/7/75/Selma_Meerbaum_Eisinger.jpg/180px-Selma_Meerbaum_Eisinger.jpg |

**l_url_work（挂在 work 上）**：共 21,349 条

| link_type | 条数 | 5 个示例 URL |
|---|---|---|
| download for free (274, url→work) | 21,349 | https://imslp.org/wiki/Du_Hirte_Israel,_h%C3%B6re,_BWV_104_(Bach,_Johann_Sebastian)<br>https://imslp.org/wiki/Sinfonia_in_F_major,_RV_140_(Vivaldi,_Antonio)<br>https://imslp.org/wiki/Divertimento_in_C_major,_Hob.XVI:10_(Haydn,_Joseph)<br>https://imslp.org/wiki/Navajo_War_Dance_No.2%2C_Op.29_(Farwell%2C_Arthur)<br>https://imslp.org/wiki/Fugue_in_E_minor,_D.952_(Schubert,_Franz) |

### b. MB work 上的 IMSLP URL 与 raw/imslp_piano_solo.csv 的 URL 列的交集

两边用同一个规范化函数 `norm_url()`：scheme 和 host 转小写，percent 解码，下划线换成空格，去掉 # 片段和末尾斜杠。路径部分保留大小写（IMSLP 页面名区分大小写）。

- MB 挂在 work 上的 imslp.org 链接：21,349 条，规范化后不同 URL 20,243 个。host 分布：{'imslp.org': 21332, 's9.imslp.org': 15, 'vmirror.imslp.org': 1, 'clara.imslp.org': 1}。
- raw/imslp_piano_solo.csv：54,203 行，规范化后不同 URL 54,203 个。
- **交集：2,891 个不同 URL，覆盖 IMSLP 表 2,891/54,203 (5.33%) 行，对应 2,989 个 MB work。**
- 交集中一个 URL 连到多个 MB work 的：70 个 URL。
- 参考（未采用）：如果路径也忽略大小写，交集是 2,963 个 URL。

交集行与阶段 1 作曲家匹配的一致性（这是对阶段 1 精度的一个独立检验）：

| 情况 | IMSLP 行数 |
|---|---|
| MB 作品的 composer 里包含阶段 1 匹配到的 mb_gid（一致） | 2,841 |
| 不一致 | 29 |
| 阶段 1 没匹配到这个作曲家 | 11 |
| MB 作品没有 composer 关系 | 10 |

"不一致"按阶段 1 作曲家在该 MB 作品上的实际关系分类（改编、配器等关系下，MB 的 composer 是原作者，这不代表阶段 1 匹配错）：

| 分类 | 行数 |
|---|---|
| 阶段 1 的作曲家在该作品上是：instrument arranger | 13 |
| 阶段 1 的作曲家在该作品上是：arranger | 12 |
| 阶段 1 的作曲家在该作品上是：arranger, instrument arranger | 1 |
| 阶段 1 的作曲家与该作品无任何关系 | 1 |
| 阶段 1 的作曲家在该作品上是：previous attribution | 1 |
| 阶段 1 的作曲家在该作品上是：publishing | 1 |

不一致的全部 29 行（gid 只显示前 8 位）：

| Composer | 阶段 1 mb_name | 阶段 1 gid | MB 作品的 composer | 分类 | URL |
|---|---|---|---|---|---|
| Mozart, Wolfgang Amadeus | Wolfgang Amadeus Mozart | b972f589 | [unknown] (125ec42a) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Allegro_in_D_major%2C_K.626b/16_%28Mozart%2C_Wolfgang_Amadeus%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Joachim Raff (a3900392) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Andante_Finale_und_Marsch_aus_der_Oper_K%C3%B6nig_Alfred%2C_S.421_%28Liszt%2C_Franz%29 |
| Mozart, Wolfgang Amadeus | Wolfgang Amadeus Mozart | b972f589 | Christoph Willibald Gluck (22790383) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Andantino_in_E-flat_major%2C_K.236/588b_%28Mozart%2C_Wolfgang_Amadeus%29 |
| Brassin, Louis | Louis Brassin | dec22d78 | Richard Wagner (eefd7c1e) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Aus_Richard_Wagner%27s_%27Der_Ring_des_Nibelungen%27_%28Brassin%2C_Louis%29 |
| Grainger, Percy | Percy Grainger | 9d5a875f | [traditional] (9be7f096) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Country_Gardens_%28Grainger%2C_Percy%29 |
| Busoni, Ferruccio | Ferruccio Busoni | cab67e98 | Johann Sebastian Bach (24f1766e) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Fantasia%2C_Adagio_e_Fuga%2C_BV_B_37_%28Busoni%2C_Ferruccio%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Franz_Schuberts_geistliche_Lieder%2C_S.562_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/12_Lieder_von_Franz_Schubert%2C_S.558_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Robert Schumann (3cd3882c) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/2_Lieder_von_Robert_Schumann%2C_S.567_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：arranger, instrument arranger | https://imslp.org/wiki/6_Melodien_von_Franz_Schubert%2C_S.563_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Felix Mendelssohn (0e85eb79) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Mendelssohns_Lieder%2C_S.547_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/M%C3%BCllerlieder_von_Franz_Schubert%2C_S.565_%28Liszt%2C_Franz%29 |
| Rubinstein, Joseph | Иосиф Рубинштейн | e38d3e08 | Richard Wagner (eefd7c1e) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Musikalische_Bilder_from_Wagner%27s_Ring_des_Nibelungen_%28Rubinstein%2C_Joseph%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Gaetano Donizetti (b8ecf204) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Nuits_d%27%C3%A9t%C3%A9_%C3%A0_Pausilippe%2C_S.399_%28Liszt%2C_Franz%29 |
| Zadora, Michael | Michael von Zadora | 50187c3f | Niccolò Paganini (d581b2f2) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Paganini_Caprice_%28Zadora%2C_Michael%29 |
| Friedman, Ignaz | Ignaz Friedman | 9960842c | Giovanni Battista Grazioli (74b419d8) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Piano_Transcriptions_of_Various_Composers_%28Friedman%2C_Ignaz%29 |
| Mozart, Wolfgang Amadeus | Wolfgang Amadeus Mozart | b972f589 | [unknown] (125ec42a) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Piece_in_F_major%2C_K.33b_%28Mozart%2C_Wolfgang_Amadeus%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Fryderyk Chopin (09ff1fe8) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/6_Polish_Songs%2C_S.480_%28Liszt%2C_Franz%29 |
| Rachmaninoff, Sergei | Сергей Васильевич Рахманинов | 44b16e44 | Franz Behr (5bcc3e56) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Polka_de_W.R._%28Rachmaninoff%2C_Sergei%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Johann Sebastian Bach (24f1766e) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Preludes_and_Fugues_by_J.S._Bach%2C_S.462_%28Liszt%2C_Franz%29 |
| Fisher, Leander | Leander Fischer | 179e27b7 | Leander Fisher (5cb13ef0) | 阶段 1 的作曲家与该作品无任何关系 | https://imslp.org/wiki/The_Robin%27s_Return_%28Fisher%2C_Leander%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Константин Александрович Булгаков (a99f186a) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Russischer_Galop%2C_S.478_%28Liszt%2C_Franz%29 |
| Prokofiev, Sergey | Сергей Сергеевич Прокофьев | 0e43fe9d | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：arranger | https://imslp.org/wiki/Schubert_Waltzes_%28Prokofiev%2C_Sergey%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Saverio Mercadante (f5509d70) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Soir%C3%A9es_italiennes%2C_S.411_%28Liszt%2C_Franz%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Gioachino Rossini (846be3c9) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Soir%C3%A9es_musicales_de_Rossini%2C_S.424_%28Liszt%2C_Franz%29 |
| Brahms, Johannes | Johannes Brahms | c70d12a2 | Franz Schubert (f91e3a88) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/Study_for_the_Left_Hand%2C_Anh.4/2_%28Brahms%2C_Johannes%29 |
| Mozart, Wolfgang Amadeus | Wolfgang Amadeus Mozart | b972f589 | [unknown] (125ec42a) | 阶段 1 的作曲家在该作品上是：previous attribution | https://imslp.org/wiki/La_Tartine_de_beurre_%28Mozart%2C_Wolfgang_Amadeus%29 |
| Liszt, Franz | Franz Liszt | 2cd475bb | Gioachino Rossini (846be3c9) | 阶段 1 的作曲家在该作品上是：instrument arranger | https://imslp.org/wiki/2_Transcriptions_d%27apr%C3%A8s_Rossini%2C_S.553_%28Liszt%2C_Franz%29 |
| Diabelli, Anton | Anton Diabelli | 6adee352 | Archduke Rudolph of Austria (3b67158b) | 阶段 1 的作曲家在该作品上是：publishing | https://imslp.org/wiki/Vaterl%C3%A4ndischer_K%C3%BCnstlerverein_%28Diabelli%2C_Anton%29 |

10 个交集示例：

| MB work gid | MB URL | MB work 名称 |
|---|---|---|
| 945f1bbd-788b-4213-b552-c9d593c59372 | https://imslp.org/wiki/Arabesken_%C3%BCber_'An_der_sch%C3%B6nen_blauen_Donau'_von_Johann_Strauss_(Schulz-Evler,_Adolf) | Arabesques on “An der schönen, blauen Donau” |
| cb47a22e-9fc6-4ab6-9be2-445113373353 | https://imslp.org/wiki/Piano_Sonata_No.5_in_G_major,_K.283/189h_(Mozart,_Wolfgang_Amadeus) | Sonata for Piano no. 5 in G major, K. 189h/283 |
| 4b87bcd4-320b-4eec-9633-dcbe5dbe7c37 | https://imslp.org/wiki/Andante_con_moto_(Rzewski%2C_Frederic) | Andante con moto (14 Variations Without a Theme by Beethoven) |
| 8933be07-33d8-3112-b42e-319116bd8019 | https://imslp.org/wiki/La_Tartine_de_beurre_(Mozart,_Wolfgang_Amadeus) | La Tartine de beurre |
| 7947d04b-5a31-4175-b34f-66c17718a5b8 | https://imslp.org/wiki/Chapeau_bas!_(Alkan,_Charles-Valentin) | Chapeau bas ! |
| 31814b5c-603d-4278-b72f-e466a86f01b0 | https://imslp.org/wiki/Sonatina_No.4,_BV_274_(Busoni,_Ferruccio) | Sonatina no. 4 "in diem nativitatis Christi MCMXVII", BV 274 |
| f9e08ca5-19b0-428b-a9bd-c12dcf15c84e | https://imslp.org/wiki/4_Klavierst%C3%BCcke,_Op.32_(Schumann,_Robert) | Klavierstücke, op. 32 |
| 057f2c39-bd23-4fbf-9fc8-6562255a1c6f | https://imslp.org/wiki/Caprice_sur_les_airs_de_ballet_d'Alceste_de_Gluck_(Saint-Sa%C3%ABns,_Camille) | Caprice sur les airs de ballet d'Alceste de Gluck |
| 427c06e3-0ed2-410b-9de8-c80efb61b31c | https://imslp.org/wiki/M%C3%A9lodies_hongroises_d'apr%C3%A8s_Franz_Schubert,_S.425_(Liszt,_Franz) | Mélodies hongroises d'après Franz Schubert, S. 425 |
| 4b594a11-c2ff-4c73-9a1d-856595ede8c4 | https://imslp.org/wiki/Impromptus,_Op.5_(Schumann,_Robert) | Impromptus über ein Thema von Clara Wieck, op. 5 |

