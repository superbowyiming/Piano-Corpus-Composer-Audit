# 阶段 2（IMSLP 作品层）：计划

写于 2026-11-17。这一份只是计划和只读统计：没有生成正式输出，没有改任何脚本、overrides/、validation/、out/ 里已有的文件和 CLAUDE.md。

标记：[已核对] 是这次在文件或本地库上实际算出来的；[推测] 是 Claude 的解释，没有验证。

统计和试跑脚本都在 Claude 的临时目录（imslp_stats.py、imslp_trial.py、equivalence.py），不在项目里。数据库连接只读，用完 close()；link_type 按名字查并断言唯一（composer 168、arranger 293、instrument arranger 282、parts 281，URL 关系全部是 "download for free"）。

你已经定的（这份计划照此写）：规则冻结，用 MAESTRO 第七次运行的规则；候选作曲家只用 usable_for_corpus = yes；全自动，不设核对队列，不写 override；验收抽 100 个自动接受的组合，按 match_method 分层；标题用 src_title；先做 URL 精确连接，其余走规则；输出写到 out/stage2_work/，文件名把 maestro 换成 imslp。

---

## 0. 一页摘要

- 现状和 CLAUDE.md 一致，三个脚本的指纹都对。
- IMSLP 的 usable 部分是 25,969 行，**每一行就是一个组合**（每个 URL 只出现一次），不存在"一个组合多行"。
- URL 精确连接能连上 2,879 行（usable 行的 11.1%）。
- 试跑（随机 500 个组合，现行规则，一个字没改）：
  - 自动接受 17.6%（Wilson 95% 区间 14.5% 到 21.2%）。
  - 没配上的主要是模糊匹配分数不够（58.6%）和没有候选（20.2%）。
  - 七项必须为 0 的检查都是 0。
  - 每个组合约 0.02 秒，全量估计 10 到 15 分钟。
- 试跑时我先拿同一段循环跑 MAESTRO 的 807 个单个作曲家组合，自动结果和第七次运行 807 个全部相同。所以试跑用的确实是现行规则。
- 有一个必须处理的接口问题：规则函数取人名的最后一个词当姓，IMSLP 的 "Liszt, Franz" 要先翻转成 "Franz Liszt" 再传（第 3.2 节）。
- 等你拍板的问题 8 个，在第 9 节。

---

## 1. A：核对现状 [已核对]

### 1.1 指纹
- stage2_title_parser.py：ceae626c
- stage2_work_alignment.py：dba15b06
- stage3_composer_master.py：6ba1bb63

三个都和 CLAUDE.md 一致。E 盘剩 12G。

### 1.2 作曲家层：MB artist 类型不是 Person 的（只查，没改）
库里 artist_type 共 6 种：Person、Group、Other、Character、Orchestra、Choir。usable 的匹配里：

| 来源 | Person | 类型为空 | Group |
|---|---|---|---|
| IMSLP | 2,893 个 key，25,871 行 | 13 个 key，98 行 | 0 |
| MAESTRO | 44 个，1,276 行 | 0 | 0 |
| GiantMIDI | 7,840 个，125,385 行 | 37 个，288 行 | 1 个，1 行 |

- **那个 Group 就是 GiantMIDI 的 "Galilei, Galileo"**（1 行，method = name）。MB 条目 360072f9 "Galileo Galilei"，类型 Group，备注 "Japanese rock band"，2007 是乐队成立年份，在 MB 里有 16 个 composer 作品。你的怀疑成立。
- 类型为空的 50 个 key，按行数前 30 都是普通人名，例如：
  - Charles d'Albert（1809-1886，IMSLP 57 行、GiantMIDI 58 行）；
  - Otto Langey（34 行）；
  - Pietro Labriola（28 行）；
  - Frédéric Boscovitz（1836-1903）。
  
  [推测] 是 MB 没填类型，不是乐队。没有逐个查。
- 前 30 的完整清单在临时目录的 nonperson.csv。按你的要求只查不改。

---

## 2. B：IMSLP 的只读统计 [已核对]

只看 usable 作曲家的 25,969 行（2,906 个 key）。

### 2.1 组合数
- 按（Composer, src_title）去重：**25,969 个组合**，一个组合对应多行的：**0 个**（usable 部分的 25,969 个 URL 也各不相同）。
- 对比：按（Composer, Work Title）去重只有 25,251 个，因为 Work Title 丢了作品号，不同的曲子会撞在一起。这也是用 src_title 的理由。

### 2.2 URL 精确连接
- MB 的 l_url_work 里含 imslp.org 的 21,349 条，规范化后 20,243 个不同 URL，关系类型全部是 "download for free"。
- 全表能连上的 2,891 行，和 CLAUDE.md 一致。**usable 部分连上 2,879 行**（2,879 个组合，占 usable 行的 11.1%）。
- 连到不止一个 work 的：**70 行**。每行连到的作品数：

  | 连到的作品数 | 行数 |
  |---|---|
  | 1 | 2,809 |
  | 2 | 62 |
  | 3 | 3 |
  | 4 | 1 |
  | 5 | 2 |
  | 7 | 1 |
  | 15 | 1 |

  - 15 个的那一行是 C. P. E. Bach 的 "Clavier-Sonaten für Kenner und Liebhaber, Wq.55-59, 61"。

- IMSLP 的作曲家在所连作品上的关系：
  - 按（行，所连作品）对：

    | 关系 | 对数 |
    |---|---|
    | composer | 2,926 |
    | arranger | 16 |
    | instrument arranger | 15 |
    | arranger + composer | 9 |
    | composer + instrument arranger | 1 |
    | 都不是 | 11 |

  - 按行：

    | 情况 | 行数 |
    |---|---|
    | 至少一个所连作品上是 composer | 2,840 |
    | 只是 arranger 或 instrument arranger | 30 |
    | 三种都不是 | 9 |

- 只是改编者的例子：
  - Liszt "12 Lieder von Franz Schubert, S.558"；
  - Liszt "Franz Schuberts geistliche Lieder, S.562"；
  - Busoni "Fantasia, Adagio e Fuga, BV B 37"；
  - Grainger "Country Gardens"；
  - Mozart "Allegro in D major, K.626b/16"。
- 三种都不是的例子：
  - Chopin "Mazurka in D major, B.31"；
  - Moszkowski "10 Petits morceaux, Op.94"；
  - Alkan "Recueil d'Impromptus, Op.32"；
  - Diabelli "Vaterländischer Künstlerverein"：连到的是 "50 Veränderungen über einen Walzer von Anton Diabelli"。
  
  [推测] 多半是 MB 这几个作品没挂 composer 关系，或者挂在别的条目上。
- 连到多个作品的 70 行里：
  - 63 行的几个作品上 IMSLP 的作曲家都是 composer；
  - 其余 7 行只有部分作品是（0 个的 2 行，1 个的 1 行，等等）。
  
  典型情况有四种：
  - 合集和它的一首同时挂了链接（Grovlez "L'almanach aux images"）；
  - 同一作品的两个 MB 条目（Gottschalk "The Dying Poet, Op.110"）；
  - 两个版本（Liszt "Berceuse, S.174" 连到 S. 174/1 和 S. 174/2）；
  - 合集页面连到很多单曲（C. P. E. Bach 那一行）。

### 2.3 现有 parse_title 读 src_title（不做任何修改）
传给解析函数的作曲家名字用翻转后的形式（见第 3.2 节）。

| 读出 | 组合数 | 占比 |
|---|---|---|
| 作品号 | 13,949 | 53.7% |
| 编号（No. 等） | 1,748 | 6.7% |
| 调性 | 1,265 | 4.9% |
| 体裁 | 8,553 | 32.9% |
| 四样都没读出 | 8,205 | 31.6% |

组合方式（作品号 / 编号 / 调性 / 体裁）前几名：

| 作品号 | 编号 | 调性 | 体裁 | 组合数 |
|---|---|---|---|---|
| 有 | | | | 8,402 |
| | | | | 8,205 |
| 有 | | | 有 | 4,154 |
| | | | 有 | 2,327 |
| 有 | 有 | | 有 | 815 |
| | | 有 | 有 | 577 |
| | 有 | | 有 | 359 |
| | | 有 | | 300 |
| 有 | 有 | | | 239 |
| 有 | | 有 | 有 | 205 |
| 其他 6 种 | | | | 386 |

（每个组合就是一行，所以行数和组合数相同。）

"Op.131" 这种没有空格的写法**能读出来**：解析函数允许 "op." 后面不跟空格，src_title 里 "Op." 紧跟数字的有 13,218 个。

**没读出作品号、但标题里看起来有目录号的：458 个组合。** 按前缀分：

| 前缀 | 组合数 | 主要是谁 | 原因 |
|---|---|---|---|
| H. | 148 | Fanny Hensel 60、Field 30、Bridge 21、Martinů 16、C. P. E. Bach、Honegger | 解析函数没有 H 目录 |
| B. | 63 | Chopin 37（Brown 编号）、Bloch 10、Dvořák 10（Burghauser）、Pleyel 5 | 没有 B 目录 |
| M. | 63 | Cramer 63（"M.6.15" 这种多段编号） | M 只给 Ravel 读 |
| W | 44 | Villa-Lobos 27（"W085"）、Antheil 15 | 没有 W 目录 |
| Anh. | 21 | Mozart 15（"K.Anh.206a"）、Beethoven 4 | 没有 Anh. |
| S. | 21 | Ives 17（Sinclair 编号）、Hummel 2 | S 只给 Liszt 读 |
| G. | 20 | Georg Gerson 17、Kozeluch 3 | 没有 G 目录 |
| WV | 18 | Schulhoff 17、Krebs 1 | 没有 WV 目录 |
| R | 15 | Moeran 8、Paisiello 5、Revueltas 2 | R 只给 Liszt 读 |
| K | 12 | Stravinsky 8（"K062"）、Pijper 4 | K 只给 Mozart、Scarlatti 读 |
| WAB | 7 | Bruckner | 没有 WAB |
| Wq. | 6 | C. P. E. Bach | 没有 Wq |
| L. | 4 | Roussel | L 只给 Debussy、Scarlatti 读 |
| TrV | 4 | R. Strauss | 没有 TrV |
| T. | 3 | Galuppi、Albéniz | 没有 T |
| D. | 3 | Schubert（"D.2d"、"D.2e"） | D 要求两位以上数字 |
| Op.posth. 没有数字 | 3 | Vento、Wilm、Wolf | 没有号码可读 |
| JW | 2 | Janáček | 没有 JW |
| BWV Anh. | 1 | | |

另外两种格式不在上表里，但读不出来：
- **"Opp."（复数）68 个组合，一个都没读出作品号**，例如 "Aires nacionales argentinos, Opp.17, 36"、"3 Ballades sans paroles, Opp.23-25"。
- "Op." 加范围（"Op.42-45"）5 个；目录号范围（"S.535–540"）1 个。

随机 50 个"像有目录号却没读出"的例子（种子 20261117）：

| 作曲家 | src_title | 前缀 |
|---|---|---|
| Villa-Lobos, Heitor | Danças características africanas, W085 | W |
| Chopin, Frédéric | Bourrée No.1, B.160b1 | B |
| Antheil, George | Sonatina for Violin and Cello, W.138 | W |
| Cramer, Johann Baptist | 8 Variations on 'Vedrai Carino', M.6.15 | M |
| Chopin, Frédéric | Waltz in A minor, B.150 | B |
| Cramer, Johann Baptist | 11 Variations on 'Ein Mädchen oder Weibchen', M.6.02 | M |
| Dvořák, Antonín | Album Leaf, B.158 | B |
| Cramer, Johann Baptist | Piano Sonatina in C major, M.3.09 | M |
| Dvořák, Antonín | Album Leaves, B.109 | B |
| Hensel, Fanny | Andante, H.301 | H |
| Beethoven, Ludwig van | Waltz in F major, Anh.15 | Anh. |
| Antheil, George | La Femme 100 Têtes, W.60 | W |
| Wilm, Nicolai von | Album for my Young Friends, Op.posth. | Op.posth. |
| Pijper, Willem | Piano Sonata, K.83 | K |
| Dvořák, Antonín | Polka, B.3 | B |
| Cramer, Johann Baptist | Piano Sonata from Lodoiska Overture, M.2.069 | M |
| Cramer, Johann Baptist | Instructions for the Piano Forte, M.3.03 | M |
| Hensel, Fanny | Gondelfahrt, H.345 | H |
| Mozart, Wolfgang Amadeus | Adagio in F major, K.Anh.206a | Anh. |
| Bridge, Frank | The Hour Glass, H.148 | H |
| Hensel, Fanny | Klavierstück, H.314 | H |
| Paisiello, Giovanni | Capriccio in D major, R.8.14/30 | R |
| Field, John | Pastorale in A major, H 14 | H |
| Hensel, Fanny | Das Jahr, H.385 | H |
| Chopin, Frédéric | Mazurka in D major, B.31 | B |
| Bruckner, Anton | Erinnerung, WAB 117 | WAB |
| Cramer, Johann Baptist | Polonaise, M.12.11 | M |
| Martinů, Bohuslav | 8 Preludes, H.181 | H |
| Martinů, Bohuslav | Etudes and Polkas, H.308 | H |
| Hensel, Fanny | Klavierstück, H.443 | H |
| Honegger, Arthur | 7 Pièces brèves, H.25 | H |
| Hensel, Fanny | Lento appassionato, H.438 | H |
| Bruckner, Anton | Steiermärker, WAB 122 | WAB |
| Ives, Charles | March No.5 for Piano, S.112 | S |
| Cramer, Johann Baptist | 8 Variations on a Theme by Paisiello, M.6.03 | M |
| Stravinsky, Igor | Tango, K062 | K |
| Hensel, Fanny | Prelude in E minor, H.214 | H |
| Chopin, Frédéric | Mazurka in A minor, B.140 | B |
| Honegger, Arthur | 3 Pièces de 'Un ami viendra ce soir', H.183a | H |
| Ives, Charles | Piano Sonata No.2, S.88 | S |
| Moeran, Ernest John | 2 Legends, R22a | R |
| Mozart, Wolfgang Amadeus | 9 Stücke für Klavier, K.Anh.207/658 | Anh. |
| Chopin, Frédéric | Polonaise in G-sharp minor, B.6 | B |
| Hensel, Fanny | Klavierstück, H.427 | H |
| Bridge, Frank | 3 Sketches, H.68 | H |
| Bruckner, Anton | 4 Lancier-Quadrilles, WAB 120 | WAB |
| Bloch, Ernest | Lied in A minor, B.16 | B |
| Ives, Charles | March for Piano: The Circus Band, S.115 | S |
| Bloch, Ernest | Piano Sonata, B.69 | B |
| Bridge, Frank | 3 Miniature Pastorals, Set 1, H.127 | H |

归纳成五种格式：
1. 解析函数根本没有的目录系统：H、B、W、G、WV、WAB、Wq、TrV、T、JW、Anh.。
2. 单字母目录只给特定作曲家读（K、L、D、S、R、M）：别的作曲家也用同一个字母，例如 Ives 的 S、Cramer 的 M、Stravinsky 的 K。
3. 复数 "Opp." 和范围写法。
4. 多段编号（Cramer "M.6.15"、Paisiello "R.8.14/30"）和字母加数字连写（"W085"、"K062"、"R22a"）。
5. 少数小问题：Schubert "D.2d"（一位数字）、"Op.posth." 后面没有号码。

### 2.4 候选池
- usable 作曲家在 MB 里作为 composer、arranger、instrument arranger 一个作品都没有的：**559 个 key，3,760 行**。
  - 行数前几名：Battmann 307、Praeger 205、Bovy-Lysberg 104、Wachs 83、Goria 72、Hitz 68。
  - 这些都是阶段 1 靠 imslp_url 精确连上的作曲家（imslp_url 不要求有作品）。规则在它们身上只能得出 no_candidate；URL 连接仍然可能连上。
- 每位作曲家的候选作品数：

  | 候选作品数 | key 数 | 行数 |
  |---|---|---|
  | 0 | 559 | 3,760 |
  | 1 到 9 | 1,292 | 8,873 |
  | 10 到 99 | 720 | 6,640 |
  | 100 到 999 | 303 | 5,436 |
  | 1,000 以上 | 32 | 1,260 |

  - 中位数 4。最多的是 Bach 8,047、Mozart 5,387、Handel 5,365、Haydn 3,880、Beethoven 2,987。
  - 候选池里一共 181,568 个不同作品。

### 2.5 URL 连上的作品的创作年份（按行；一行连到几个作品时取最好的）

| | 行数 |
|---|---|
| 作品自己的 composer 关系上有年份 | 1,548 |
| 只有上级作品有 | 22 |
| 都没有 | 1,309 |
| 合计 | 2,879 |

只连到一个作品的 2,809 行：自己有 1,502 行，只有上级有 21 行，都没有 1,286 行。

### 2.6 试跑：随机 500 个组合，现行规则
**做法**：
- 现有脚本一个字没改。临时目录里的驱动脚本导入 stage2_work_alignment 模块（导入不会运行 main()），用它的 fetch_pool、Matcher、collection_candidates、parse_title。
- 把 main() 里单个作曲家那条分支（第 676 到 747 行）和收尾判断（第 816 到 891 行，去掉 override 部分）原样复制过来。只把输入换成 IMSLP，作曲家名翻转成"名 姓"。
- 种子 20261117。500 个组合涉及 359 位作曲家。
- 开跑前解析函数的 108 条测试和合集规则的 15 条自检都通过。

**驱动脚本可信吗**：同一段复制的循环跑 MAESTRO 第七次运行的 807 个单个作曲家组合，auto_method 和 auto_mb_work_gid **807 个全部相同，0 个不同**。

**结果**：

| match_method | 组合数 | 其中自动接受 |
|---|---|---|
| none | 407 | 0 |
| exact_catalog | 56 | 54 |
| fuzzy | 22 | 22 |
| exact_catalog_dedup | 13 | 10 |
| key_genre | 2 | 2 |
| 合计 | 500 | **88（17.6%，Wilson 95% 区间 14.5% 到 21.2%）** |

- 配上了但没自动接受的 5 个，没配上的 407 个。
- 没配上或不接受的原因（一个组合可能有几个）：

  | 原因 | 组合数 |
  |---|---|
  | fuzzy_below_threshold | 293 |
  | no_candidate | 101 |
  | fuzzy_gap_too_small | 7 |
  | key_genre_multiple | 4 |
  | source_label_conflict | 3 |
  | exact_multiple_tied | 2 |
  | dedup_among_different_pieces | 2 |
  | title_suggests_arrangement | 1 |

- 读出作品号的 264 个组合里，精确配上 69 个，其余多半落到模糊匹配也没过线（115 个）或没有候选（74 个）。[推测] 主要原因是 MB 里没有这首作品，或者 MB 的作品名里没写作品号。
- 自动接受的 88 个里：
  - relation_used 是 composer 87 个、arranger 1 个（is_arrangement = yes）；
  - 粒度 whole 85 个、part 3 个；
  - 自己 composer 关系上有年份的 36 个（40.9%），只有上级有的 0 个。
- "别人的改编版排到后面"改变结果的 1 个。
- **七项必须为 0 的检查**：

  | 检查 | 结果 |
  |---|---|
  | composer_main 不在所配作品关系里 | 0 |
  | 自动接受的改编行，改编者不在关系里 | 0（IMSLP 没有改编行） |
  | original_work_of_arrangement 挂着别人改编 | 0 |
  | 自动接受里编号不一致 | 0 |
  | 自动接受的非改编行配到别人的改编版 | 0 |
  | 自动接受里体裁不一致 | 0 |
  | override 写着 is_arrangement = yes、结果不是 | 0（没有 override） |

- **和 URL 对照**：样本里 URL 连上的 63 个组合中：

  | 规则的结果 | 组合数 |
  |---|---|
  | 自动接受，和 URL 是同一个作品 | 52 |
  | 自动接受，配到 MB 里同名同作品号的另一个条目（Martucci "3 Pezzi, Op.82"） | 1 |
  | 配到同一个作品但没接受 | 2 |
  | 配到不同作品，没接受（Liszt "Années de pèlerinage I, S.160" 配到其中一首，被 dedup_among_different_pieces 拦下） | 1 |
  | 没配上 | 7 |

  所以这个子集里自动接受的 53 个，按名字看都是同一首曲子。但 URL 连上的作品都是 MB 里确实存在的作品，比整体容易，不能当作整体准确率。
- 自动接受的 22 个模糊匹配，按名字看都像对的，例如：
  - "Sweethearts Waltz" 对 "Sweethearts Waltz"；
  - Glinka "Polka enfantine" 对 "Детская полька"（靠 MB 的别名）；
  - Scriabin "Sonata-Fantaisie" 对 "Sonata-Fantaisie, WoO 6"。
- **耗时**：
  - 读候选池 6.2 秒（62,533 个作品）；
  - 匹配 500 个组合 10.5 秒，约 0.021 秒一个。其中 0.8 秒是 main() 里只为一个统计多跑的一次（"不降级别人改编版会怎样"）。

### 2.7 GiantMIDI 顺带一个数（只报数量）
GiantMIDI 共 213,556 行：

| GiantMIDI 的（作曲家 key, music）等于 IMSLP 的 | 行数 |
|---|---|
| （Composer, src_title） | 49,234 |
| （Composer, Work Title） | 24,266 |
| 两者之一 | 49,260 |
| 两者都等 | 24,240 |

---

## 3. 脚本怎么改

### 3.1 两种做法
**(a) 给 stage2_work_alignment.py 加来源参数**（例如 --source imslp）：
- main() 现在是一个约 900 行的函数，里面读 MAESTRO、拼组合、写输出、写摘要都写死了 MAESTRO 的列名和说明文字。要加参数，就要把它拆开。
- 改动大，而且 MAESTRO 的路径会被碰到。

**(b) 另写 stage2_imslp_alignment.py，共用同一套规则函数**（建议）：
- 从 stage2_work_alignment 导入 fetch_pool、Matcher、collection_candidates、常量和检查函数，从 stage2_title_parser 导入解析函数。
- 自己只写三样：
  - 读 IMSLP、拼组合；
  - URL 精确连接；
  - 输出和摘要。
- 每个组合的匹配和收尾判断，从 main() 原样复制，这次试跑用的就是这段代码。
- stage2_work_alignment.py 和 stage2_title_parser.py 一个字不改，所以 MAESTRO 的规则和结果在代码层面就不会变。

复制代码的风险是两边以后走样。规则已经冻结，而且可以用一个自检把它关住：
- 新脚本每次运行前，先拿复制的那段循环跑 MAESTRO 的 807 个单个作曲家组合，和 out/stage2_work/work_map_maestro.csv 的 auto_method、auto_mb_work_gid 逐个比；
- 有一个不同就停。这次在临时目录已经验证过，807 个全部相同。

### 3.2 IMSLP 的作曲家名字要翻转后再传给规则函数
- 规则里有三处取人名的最后一个词当姓：scope_for、surnames 和 collection_candidates。它们决定 S.、K.、D.、L. 这些单字母目录读不读，也决定"谁的目录号算外人的"。
- MAESTRO 的人名是"Franz Liszt"，没问题。IMSLP 的 Composer 是"Liszt, Franz"，直接传进去得到的是"franz"：Liszt 的 S. 编号读不出，还会被当成外人的目录号降级。
- 建议把 Composer 翻转成"名 姓"（"Liszt, Franz" → "Franz Liszt"）再传，规则代码不动。这次的统计和试跑都是这样做的。
- 同姓家族会沿用主名人的目录归属，合计 58 行：

  | 作曲家 | 行数 | 会被当成谁 |
  |---|---|---|
  | Mozart, Leopold | 8 | K 目录归 Mozart |
  | Mozart, Franz Xaver Wolfgang | 4 | 同上 |
  | Scarlatti, Alessandro | 2 | K、L 目录归 Scarlatti |
  | Bach, Johann Christian | 16 | BWV 归 Bach |
  | Bach, Carl Philipp Emanuel | 13 | 同上 |
  | Bach, Wilhelm Friedemann | 9 | 同上 |
  | Bach, Johann Christoph Friedrich | 4 | 同上 |
  | Bach, Wilhelm Friedrich Ernst | 1 | 同上 |
  | Haydn, Michael | 1 | Hob 归 Haydn |

  [推测] 影响很小：这些人的标题里很少出现主名人的目录号。见第 9 节问题 2。

### 3.3 保证 MAESTRO 不变
- 按 (b)，两个阶段 2 脚本不改。开工后照样重跑一次 MAESTRO 作为证据：
  - work_map_maestro.csv、maestro_aligned.csv、work_candidates_maestro.csv、work_review_queue_maestro.csv、work_acceptance_sample_maestro.csv、work_overrides_log.csv 必须和现在逐字节相同；
  - stage2_maestro_summary.md 只允许"生成时间"那一行不同。
  - [推测] 摘要里其他内容（脚本修改时间、指纹、和 r6 的比较）都不会变，开工后用 diff 核对。
- 如果你选 (a)，验证标准一样，但风险大得多。

### 3.4 备份
开工前备份到 **archive/stage2_imslp_pre/**（名字等你确认）：
- 三个阶段 2 脚本；
- CLAUDE.md；
- out/stage2_work/ 现有的 12 个文件（11 个加本计划），逐个 cmp。

以后每次 IMSLP 重跑前的备份按 archive/stage2_imslp_r1/、r2/ 编号，新脚本开头也像 MAESTRO 一样有 PREVIOUS_MAP 常量。

### 3.5 输出文件（out/stage2_work/，按 MAESTRO 的格式把 maestro 换成 imslp）
- work_map_imslp.csv：每个组合一行，列同 work_map_maestro.csv，另加：
  - url；
  - url_linked_work_gids（URL 连到的全部作品）；
  - url_status（见第 4.1 节）。
- imslp_aligned.csv：连回原表（范围见问题 6）。
- work_candidates_imslp.csv：每个组合前 6 个候选，供审计。
- work_acceptance_sample_imslp.csv：100 个验收样本。
- stage2_imslp_summary.md：摘要。
- **不写** work_review_queue_imslp.csv 和 work_overrides_log（你定了全自动，不设核对、不写 override）。

---

## 4. IMSLP 特有的情况

### 4.1 URL 精确连接
建议的顺序：先看 URL，URL 给不出唯一答案再走规则。url_status 记录走了哪条路。

| 情况 | 行数 | 建议 | url_status |
|---|---|---|---|
| URL 连到 1 个作品，IMSLP 的作曲家在上面是 composer、arranger 或 instrument arranger | 2,790 左右 | 直接采用，match_method = imslp_url | used |
| URL 连到几个作品 | 70 | 只留作曲家在上面有关系的作品，再用现成的 narrow()（目录归属、不是别人的改编版、整首优先于乐章、备注、parts 结构、录音数）选一个；选得出就用，match_method = imslp_url_multi；并列就不用 URL，走规则 | used_multi 或 multi_tied |
| URL 连到的作品上，作曲家三种关系都没有 | 9 | 不采用：用了会违反"composer_main 必须在所配作品关系里"这条检查。走规则，规则只在候选池里找，多半配不上 | composer_not_on_work |
| URL 没连上 | 23,090 | 走规则 | none |

（第一行的"2,790 左右"是 2,809 行只连一个作品的，减去其中作曲家不在作品上的那几行，开工后给出准确数。）

还有两件事要定：
- **URL 配上的组合要不要再过编号、体裁检查**：建议照算、照列，但不因此拒绝。URL 是 MB 编辑人工挂上的身份键，比标题解析可靠。见问题 3。
- **用 URL 给规则做免费对照**：建议对 URL 连上的 2,879 个组合也跑一遍规则（不影响结果），报告两者一致的比例。这是全量的自动精度证据。偏向 MB 里有的作品，摘要里写明这个偏差。

### 4.2 Composer 其实是改编者的行
- 现行规则的"用户补充 A"已经处理：所配作品上作曲家只是 arranger 或 instrument arranger 的，is_arrangement = yes，并带出作品真正的作曲家（mb_work_composer_gid、mb_work_composer_name）。URL 连上的 30 行（只是改编者）同样处理。
- 标题里写着 arr.、arranged、arrangement、transcription、transcribed 的：
  - usable 里有 59 个组合，例如 "Bach Transcriptions"、"Concert Transcriptions"；
  - 按冻结的规则标 title_suggests_arrangement，不自动接受。
  - 全自动就意味着这 59 个不会进结果，除非 URL 连上。照规则办，摘要里列出。

### 4.3 一个 IMSLP 页面是一整套作品
例如 "12 Etudes, Op.10"、"Années de pèlerinage I, S.160"、"Album d'un voyageur, S.156"。src_title 带数量词开头的（"12 Etudes"）有 4,722 个，含 Works、Pieces、Album 的 1,056 个。现行规则已经有三条相关：
- 没有指明乐章的标题，只在"顶层"作品里选（整首优先于乐章）；
- 要去重的候选是不同的曲子、却选中了其中一首的，标 dedup_among_different_pieces，不自动接受（试跑里 Liszt S.160 就是这样拦下的）；
- 体裁是多乐章体裁、却配到了带编号乐章的，标 granularity_title_whole_matched_movement。

建议不加新规则，摘要里报告配到"有下级作品"的作品的组合数。

### 4.4 同一个组合有多行
usable 部分 0 个，不需要处理。连回原表时仍然用 merge(validate="many_to_one")，万一出现会自动报错。

---

## 5. 解析函数要不要为 IMSLP 的标题格式适配（只列，等你决定）

| # | 格式 | 影响的组合 | 改动 | 会不会影响 MAESTRO 的 108 条测试 |
|---|---|---|---|---|
| 1 | H. 目录（Hensel、Field、Bridge、Martinů、C. P. E. Bach、Honegger 各用各的 H） | 148 | 新目录 h；而且要按作曲家限定（各人的 H 不是同一个目录） | 测试里没有这类标题，MAESTRO 标题里 0 个；但 MB 作品名里若有 "H." 会被新读出来，可能改变 MAESTRO 的候选排序，必须重跑 MAESTRO 核对 |
| 2 | B. 目录（Chopin 的 Brown、Dvořák 的 Burghauser、Bloch） | 63 | 新目录 b，同样要按作曲家限定 | 同上 |
| 3 | 单字母目录给别的作曲家（Cramer M 63、Ives S 17、Stravinsky K 8、Moeran R 8、Paisiello R 5、Pijper K 4、Roussel L 4） | 118 | 扩大 LETTER_SCOPE | MAESTRO 只涉及其中已有的人，测试不受影响；但每加一个人要核对他在 MB 的作品名写法 |
| 4 | W、G、WV、WAB、Wq、TrV、T、JW、Anh. | 共约 120 | 每个都是新目录 | MAESTRO 标题里 0 个 |
| 5 | 复数 "Opp."、"Op." 范围（"Op.42-45"） | 68 + 5 | 让 "opp." 读出几个作品号 | 测试和 MAESTRO 标题里都没有；"一个标题有几个作品号"要另定怎么配（配整套？配不上？） |
| 6 | 多段编号（"M.6.15"、"R.8.14/30"）和连写（"W085"、"K062"） | 包含在上面 | 号码格式要另外处理 | 同上 |
| 7 | Schubert "D.2d"（一位数字） | 3 | D 允许一位数字 | 可能把 MAESTRO 里 "D. " 后面的别的数字读成目录号，要重跑测试 |

加起来约 530 个组合，占 usable 组合的 2%。

**建议第一轮全部不改**，理由：
- 规则冻结是你定的；
- 每加一个目录，MB 那一侧的作品名必须用同样写法才有用，现在没核对；
- 改解析函数就要重跑 MAESTRO 核对。

第一轮跑完后，摘要按这张表报告每种格式的组合里实际配上了多少，再决定值不值得改。

---

## 6. 覆盖率怎么报

- **分母两种**：
  - IMSLP 全部行，排除 excluded_non_person，也就是 53,825 行（CLAUDE.md 的口径）。你写的是 53,825，和这个口径一致；全表是 54,203 行。
  - usable 行 25,969。

  每种都给组合数和行数。在 IMSLP 里两者相同，一个组合就是一行。
- **按 match_method**：imslp_url、imslp_url_multi、exact_catalog、exact_catalog_dedup、collection_map、key_genre、fuzzy、none，每种给数量、自动接受数。
- **没配上的原因**：按 review_reason 分。另外单列四类：
  - 候选池为空（559 个 key、3,760 行）；
  - 作曲家不在 usable（阶段 1 没配上或不可用，27,856 行）；
  - title_suggests_arrangement；
  - 读不出作品号的格式（第 5 节那张表）。
- **按作曲家 n_rows 分层**（1 行、2 到 9 行、10 到 99 行、100 行以上），和阶段 1、总表的分层一致。
- **只统计的**：
  - 配上的作品有没有创作年份（自己有、只有上级有、都没有）；
  - is_arrangement = yes 的数量；
  - 粒度分布；
  - URL 和规则的一致率。
- **一句话预期**：按试跑，规则自动接受约 15% 到 21% 的 usable 行，加上 URL 后略高。[推测] 占 IMSLP 全部行（53,825）大约 9% 到 11%。低的主要原因是 MB 里没有这首作品（长尾作曲家的作品）。

---

## 7. 验收样本怎么抽

- 和 MAESTRO 一样：
  - 从自动接受的组合里抽 100 个，按 match_method 分层，按比例分名额；
  - 模糊匹配至少 15 个（不够 15 个就全抽）；
  - 固定种子，写进 work_acceptance_sample_imslp.csv。
- 新增一层 imslp_url：按比例分名额，但至少 10 个。URL 也可能连错，人工看一下。
- 你填完后放进 validation/（建议文件名 imslp_work_acceptance_run1.csv），脚本只读。
- 报告按组合的准确率、按层加权的准确率，附 Wilson 95% 区间。IMSLP 一个组合就是一行，所以按行加权和按组合相同。
- 判断标准沿用 MAESTRO："是不是同一首曲子"。粒度（整套还是其中一首）对不上时，你在 note 里写明。
- 第 4.1 节的"URL 和规则一致率"作为自动补充，不代替人工验收。

---

## 8. 估计

### 8.1 正式运行的时间
- 读候选池：试跑读 62,533 个作品用 6.2 秒；全量 181,568 个，加上上级作品，[推测] 约 20 到 40 秒。
- 匹配：试跑 0.021 秒一个组合，乘 25,969 个约 9 分钟。这是偏高的估计：试跑里每位作曲家平均只有 1.4 个组合，全量是 8.9 个，同一位作曲家的作品解析结果会被缓存重用。
- 加上 URL 对照（2,879 个组合多跑一次规则）、MAESTRO 等价自检（807 个）、写文件和摘要：[推测] **全部 10 到 15 分钟**。

### 8.2 输出大小（按 MAESTRO 现有文件每行的大小推算）

| 文件 | 估计 |
|---|---|
| work_map_imslp.csv（25,969 行，约 610 字节一行） | 约 16 MB |
| imslp_aligned.csv | 全部 54,203 行约 40 MB；只连 usable 的 25,969 行约 20 MB |
| work_candidates_imslp.csv（每组合最多 6 个候选，约 235 字节一行） | 约 20 到 35 MB |
| stage2_imslp_summary.md、验收样本 | 不到 2 MB |
| 合计 | 约 60 到 90 MB |

- 备份：archive/stage2_imslp_pre/ 约 3 MB；以后每次重跑前的备份约 90 MB。
- E 盘剩 12 GB，够用。重跑十次也不到 1 GB。
- 如果想省空间，候选文件可以只给没自动接受的组合写。

---

## 9. 等你拍板的问题

1. **脚本做法和备份位置**
   - 建议：(b) 另写 stage2_imslp_alignment.py，导入现有规则函数；复制的那段每组合循环，每次运行前用 MAESTRO 的 807 个组合做等价自检，不同就停；两个阶段 2 脚本不改；开工前备份到 archive/stage2_imslp_pre/。
   - 理由：MAESTRO 的代码一个字不动，它的结果在代码层面就不会变；等价自检这次已经证明可行（807/807）。(a) 要拆一个 900 行的 main()，风险全落在已经验收过的 MAESTRO 上。

2. **传给规则函数的作曲家名字**
   - 建议：把 IMSLP 的 Composer 翻转成"名 姓"；同姓家族（58 行）照现行规则沿用主名人的目录归属，不另加规则，摘要里列出。
   - 理由：不翻转的话 Liszt、Schubert、Mozart 等人的单字母目录全部读不出，而且会被当成外人的目录号降级。翻转是接口适配，不是新规则。另一个选项是用 mb_name_latin，但它有 "Johann Strauss II" 这种最后一个词不是姓的情况。

3. **URL 精确连接的细则**（第 4.1 节）
   - 建议：只连一个作品且作曲家有关系的，直接用；连几个的，用现成的 narrow() 选，并列就走规则；作曲家不在作品上的 9 行不用 URL；URL 配上的照算编号和体裁检查、只列不拒；另外对 2,879 个 URL 组合也跑规则，报告一致率。
   - 理由：URL 是人工挂的身份键，比标题解析可靠；narrow() 是现成的规则，不算新规则；一致率是全量的精度证据。

4. **解析函数要不要适配 IMSLP 的格式**（第 5 节）
   - 建议：第一轮一律不改，跑完按格式报告配上了多少，再决定。
   - 理由：只占约 2% 的组合；每加一个目录都要核对 MB 那边的写法，并重跑 MAESTRO 核对；规则冻结是你定的。

5. **配上了但没自动接受的组合（例如 number_mismatch、dedup_among_different_pieces）怎么写**
   - 建议：列和 MAESTRO 完全一样，work_map 里保留所配作品，needs_review = yes 就表示"没自动接受"；语料库层只用 needs_review = no 的。不写核对队列。
   - 理由：保留证据，方便以后查，又不会被误用；和 MAESTRO 同列，阶段 3 的代码可以共用。

6. **imslp_aligned.csv 连回多少行**
   - 建议：全部 54,203 行。作曲家不可用的行，作品列留空，标明原因（composer_not_usable、excluded_non_person）。
   - 理由：覆盖率的两个分母都能直接从这张表算出来，也和"每个值都能追溯"一致。多出约 20 MB，空间够。

7. **验收样本**（第 7 节）
   - 建议：100 个，按 match_method 分层，模糊匹配至少 15 个，imslp_url 至少 10 个，固定新种子；你填完放进 validation/imslp_work_acceptance_run1.csv。
   - 理由：和 MAESTRO 同口径，方法章节可以并列报告；URL 层也要人工看，因为 MB 编辑也会挂错链接。

8. **作曲家层的 Galileo Galilei 等非 Person 条目**（第 1.2 节）
   - 建议：IMSLP 作品层不受影响（IMSLP 里没有 Group，类型为空的 13 个 key 看起来都是人），这次不处理。以后在作曲家层复核里用 composer override 把 GiantMIDI 的 "Galilei, Galileo" 设为 reject。阶段 1 和总表要跟着重跑，所以等下次一起做。
   - 理由：只影响 GiantMIDI 1 行；改作曲家层要重跑阶段 1、阶段 3 总表（总表的 EXPECTED_ 常量会变），不适合夹在 IMSLP 作品层里做。
