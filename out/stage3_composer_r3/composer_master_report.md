# 阶段 3 作曲家总表（r3 对照表）

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；用户 2026-11-20 决定复核修正表加 36 行 reject，同一天又加 70 行 reject（聊天里的 Claude 审 out/bias_chapter/risky_matches.md 的结果）；2026-11-21 再加 10 行 reject（Wikidata 出生年核对 out/bias_chapter/wikidata_birthcheck.md 之后，聊天里的 Claude 上 IMSLP 逐个查证的结果）。重跑后的这一版是论文用的最终版本，重新冻结。这份总表用阶段 3 现有的规则（stage3_composer_master.py）重跑，来源和旧总表相同：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）。旧总表 out/stage3_composer/ 没有改动。

- 脚本：stage3_composer_master_r3.py，SHA-256 前 8 位 **43c5d694**；运行时间 2026-11-30 02:42:53 到 02:42:59。
- 输出：out/stage3_composer_r3/composer_master.csv（8,288 行，一个 MB 作曲家一行，列和旧总表相同）、composer_not_in_master.csv、本报告。
- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map，不另存对照表）；MAESTRO 是现有的 composer_map_maestro.csv。
- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 076255a0。
- 国籍的判断照抄 stage3_composer_master.py 的 main()（那一段没法导入），所以有下面第 0 节的自检：新旧都有的作曲家，MB 的列逐个相同。
- link_type 'part of'（area→area）按名字查到唯一的 id 356。数据库只做 SELECT 查询，用完关闭（沿用旧脚本的 fetch_mb）。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 复核修正表（121 行，标准 CSV，每行 6 列）：key 都在对应来源的 r3 对照表里；reject 的 119 行现在 usable、配到所写的 gid；accept 的 2 行现在 r3 不接受、r2 接受过且配到所写的 gid | 通过 |
| 套用后 usable（key、行）和预期相同 | IMSLP 3,066、26,877；复现表 8,112、127,208；人工核对表 1,625（第 1 节） |
| 旧对照表 usable 的 key 在新输入里仍 usable、gid 相同，复核修正表 reject 的除外 | IMSLP 2,874 个（reject 32 个）；MAESTRO 43 个（reject 0 个）；GiantMIDI 7,798 个（reject 80 个） |
| 同一个 gid 在不同来源里的名字（mb_name_latin、mb_name、mb_sort_name）相同，且和库里一致 | 相同 |
| 对照表里的生卒年、mb_area、mb_birth_place 和库里一致 | 一致 |
| 新旧都有的 7,853 位作曲家，MB 的 14 列（国籍、area、生卒年等） | 逐个相同 |
| 新旧都有、没有新 key、也不是复核修正表 reject 涉及的 7,843 位作曲家，全部 34 列 | 逐个相同 |
| 和上一版 r3 总表（2026-11-21 的 10 行 reject 之前，8,295 位，archive/review_r6_pre/）比：不涉及这一轮 reject 的 8,284 位作曲家全部列 | 逐个相同 |
| 消失的作曲家 | 7 位，都是这一轮 reject 配到、又没有别的 usable key 的；这一版 8,288 位 = 8,295 - 7（第 4.1 节） |
| 这一轮 reject 配到、但别的 key 仍配到的作曲家 | 0 位；MB 的 14 列和上一版相同，变了的只有和来源 key 有关的列（第 4.2 节） |
| 新旧都有的作曲家，MAESTRO 的列（in_maestro、n_rows_maestro、method_maestro） | 逐个相同 |
| n_rows 合计 | IMSLP 26,877、MAESTRO 1,276、GiantMIDI 127,208 |
| MAESTRO 有 gid 的改编行 | 47 |
| 2026-11-30 MAESTRO change (author's decision, RDA rule in validation/en/arrangement_rule_rda.md) | Liszt's Tristan Liebestod S.447 row credited to Wagner with Liszt as arranger, and the Schubert row of Liszt's Soirees de Vienne No. 6 credited to Liszt; Wagner n_rows_maestro 2 -> 3, Schubert 197 -> 196, Liszt 136 (unchanged) and n_rows_maestro_arranger 17 -> 18; these three are compared without their MAESTRO columns in the three checks above; MAESTRO arranger rows with a gid 46 -> 47 |
| 2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt) | Franz Liszt and Niccolo Paganini are compared without their MAESTRO columns in the three checks above; their MAESTRO columns equal the expected values (Liszt n_rows_maestro 135 -> 136, n_rows_maestro_arranger 18 -> 17; Paganini in_maestro yes -> no, n_rows_maestro 1 -> 0) and all their other columns are unchanged; MAESTRO arranger rows with a gid 47 -> 46 |
| 2026-11-20 按新数字改了的自检 | n_rows 合计 IMSLP 26,992、GiantMIDI 127,559 → 26,927、127,445；"旧对照表 usable 的 key 仍 usable"和"新旧都有的作曲家逐列相同"两条，把复核修正表 reject 的 key 和它们配到的作曲家除外；新加"和上一版 r3 总表比，不涉及 reject 的作曲家逐列相同"一条 |
| 最后一轮（2026-11-20）按新数字改了的自检 | n_rows 合计 IMSLP 26,927、GiantMIDI 127,445 → 26,888、127,253；上一版 r3 总表换成 archive/review_r5_pre/composer_master.csv（2a690e30）；"和上一版比"只把这一轮 reject 配到的作曲家除外（以前是全部 reject）；消失的人数和总人数从只报告改成对不上就停；新加只去掉一个 key 的 6 位的检查 |
| 2026-11-21 按新数字改了的自检 | n_rows 合计 IMSLP 26,888、GiantMIDI 127,253 → 26,877、127,208；上一版 r3 总表换成 archive/review_r6_pre/composer_master.csv（0940acdb），上一版复核修正表换成 archive/review_r6_pre/stage1_r3_review.csv（76042586）；消失人数不再写死，改成"这一版人数 = 8,295 - 消失的人数"，并检查这一轮 reject 配到的作曲家在不在总表里，和它还有没有别的 usable key 一致；保留的作曲家不再按名单核对，改成列出剩下的 key 和 method（第 4.2 节） |
| 年份列只有整数或空；src_birth_giantmidi、src_death_giantmidi 只有整数或 unknown | 通过 |

## 1. 复核修正表和覆盖率（步骤 A）

复核修正表是标准 CSV（121 行，每行 6 列），stage1_r3_review.py 用标准 CSV 读法读。2026-11-19 的 5 行（3 行 reject、2 行 accept）是 r3 验收时定的；2026-11-20 用户决定加了 36 行 reject（IMSLP 13、复现表 22、人工核对表 1），来自 out/bias_chapter/era_year_mismatch.md 的审阅，其中复现表 12 行用 IMSLP 那边的作品年份作人工复核的证据（用户同意）。同一天又加了 70 行 reject（IMSLP 19、复现表 51、人工核对表 0），来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅（含 unverified_matches_sample.md 抽样里查出的 3 个配错）；reason 里写明了把握程度（已查证、据报告判断高把握、较高把握）。2026-11-21 这一轮加了 10 行 reject（IMSLP 3、复现表 7、人工核对表 0），来自 Wikidata 出生年核对（out/bias_chapter/wikidata_birthcheck.md 第 3.1 节）之后聊天里的 Claude 上 IMSLP 逐个查证的结果。reject 可以针对阶段 1 就配上的 key，也可以针对 r3 规则新接受的 key，下表"套用前"一列写明是哪一种。

| 来源 | key | 行数 | action | gid | 套用前 | 套用后 |
|---|---|---|---|---|---|---|
| IMSLP | Müller, Carl Friedrich | 2 | reject | e95853aa | r3 规则接受（r2_rule2，Carl Müller 1818-1894） | 没配上（method = r3_review_reject） |
| IMSLP | Stith, David Joseph | 6 | reject | 6bf3cbbf | r3 规则接受（r2_rule2，DM Stith 1980-） | 没配上（method = r3_review_reject） |
| IMSLP | Teixeira, Antonio Borges | 1 | reject | 587f2c1e | r3 规则接受（r2_rule2，António Teixeira 1707-） | 没配上（method = r3_review_reject） |
| IMSLP | Szopski, Felicjan | 6 | accept | ceadbf8f | r3 不接受（unmatched），r2 接受（r2_rule1，Felicjan Szopski 1865-1939） | usable（method = r3_review_accept，confidence = manual） |
| IMSLP | Droste-Hülshoff, Annette von | 1 | accept | 7dcbc492 | r3 不接受（unmatched），r2 接受（r2_rule1，Annette von Droste-Hülshoff 1797-1848） | usable（method = r3_review_accept，confidence = manual） |
| IMSLP | Wood, Will | 2 | reject | 1e1b8366 | 阶段 1 配上（sort_name_year_conflict，Will Wood 1992-） | 没配上（method = r3_review_reject） |
| IMSLP | Baker, Fred T. | 6 | reject | d4d273d6 | 阶段 1 配上（sort_name_year_conflict，Fred T. Baker 1960-） | 没配上（method = r3_review_reject） |
| IMSLP | Bernard, Jean | 36 | reject | 4f0cda56 | 阶段 1 配上（sort_name_year_conflict，Jean Bernard 1923-2009） | 没配上（method = r3_review_reject） |
| IMSLP | Mayer, Henry | 1 | reject | c5719941 | 阶段 1 配上（sort_name_year_conflict，Henry Mayer 1925-1998） | 没配上（method = r3_review_reject） |
| IMSLP | Wehle, Karl | 9 | reject | fd523f7a | 阶段 1 配上（sort_name_year_conflict，Karl Wehle 1901-1933） | 没配上（method = r3_review_reject） |
| IMSLP | Klein, Oscar | 1 | reject | 19843450 | 阶段 1 配上（sort_name_year_conflict，Oscar Klein 1930-2006） | 没配上（method = r3_review_reject） |
| IMSLP | Smith, Russell | 1 | reject | 993f8406 | 阶段 1 配上（sort_name_year_conflict，Russell Smith 1949-2019） | 没配上（method = r3_review_reject） |
| IMSLP | Alonso, Francisco | 1 | reject | e31d648f | 阶段 1 配上（sort_name_year_conflict，Francisco Alonso 1887-1948） | 没配上（method = r3_review_reject） |
| IMSLP | Amaral, José | 1 | reject | d2aed4ba | 阶段 1 配上（sort_name_year_conflict，José Amaral 1919-2001） | 没配上（method = r3_review_reject） |
| IMSLP | Gunther, Anton | 2 | reject | 85667509 | 阶段 1 配上（sort_name_year_conflict，Anton Günther 1876-1937） | 没配上（method = r3_review_reject） |
| IMSLP | Lang, Walter | 3 | reject | a2068a51 | 阶段 1 配上（sort_name_year_conflict，Walter Lang 1961-2021） | 没配上（method = r3_review_reject） |
| IMSLP | Barros, Raul de | 1 | reject | a1cc9b5c | 阶段 1 配上（name_year_conflict，Raul de Barros 1915-2009） | 没配上（method = r3_review_reject） |
| IMSLP | Larsen, Nils | 1 | reject | 0d2e64f7 | 阶段 1 配上（sort_name，Nils Larsen 1907-1973） | 没配上（method = r3_review_reject） |
| IMSLP | Krüger, Matthias | 1 | reject | 56f6c750 | 阶段 1 配上（sort_name，Matthias Krüger 1987-） | 没配上（method = r3_review_reject） |
| IMSLP | Johnson | 1 | reject | 575c8073 | 阶段 1 配上（name，Johnson 1979-） | 没配上（method = r3_review_reject） |
| IMSLP | Doria, Andrea | 1 | reject | 2fa27deb | 阶段 1 配上（sort_name，Andrea Doria 1974-） | 没配上（method = r3_review_reject） |
| IMSLP | Lederer, Richard | 1 | reject | dd7932c1 | 阶段 1 配上（sort_name，Richard Lederer 1971-） | 没配上（method = r3_review_reject） |
| IMSLP | Webber, John | 9 | reject | 7f40ad20 | 阶段 1 配上（sort_name，John Webber 1965-） | 没配上（method = r3_review_reject） |
| IMSLP | Bliss, Paul | 2 | reject | e4175414 | 阶段 1 配上（sort_name，Paul Bliss 1953-） | 没配上（method = r3_review_reject） |
| IMSLP | Sweeney, William | 1 | reject | 3354655b | 阶段 1 配上（sort_name，William Sweeney 1950-） | 没配上（method = r3_review_reject） |
| IMSLP | Cohen, Charles | 3 | reject | 1d24ef4c | 阶段 1 配上（sort_name，Charles Cohen 1949-2017） | 没配上（method = r3_review_reject） |
| IMSLP | Harrison, John | 1 | reject | 365edd1c | 阶段 1 配上（sort_name，John Harrison 1948-） | 没配上（method = r3_review_reject） |
| IMSLP | Roberts, Jay | 3 | reject | ca7e9b29 | 阶段 1 配上（sort_name，Jay Roberts 1946-1995） | 没配上（method = r3_review_reject） |
| IMSLP | Conte, Paolo | 1 | reject | 777bfd31 | 阶段 1 配上（sort_name，Paolo Conte 1937-） | 没配上（method = r3_review_reject） |
| IMSLP | Ashley, Robert | 1 | reject | a9e399ea | 阶段 1 配上（sort_name，Robert Ashley 1930-2014） | 没配上（method = r3_review_reject） |
| IMSLP | Rodríguez, Joaquín | 1 | reject | a78854fa | 阶段 1 配上（sort_name，Joaquín Rodríguez -） | 没配上（method = r3_review_reject） |
| IMSLP | Özkan, Özgür | 6 | reject | 4bb23cd2 | r3 规则接受（r2_rule1，Ozgur Ozkan 1976-） | 没配上（method = r3_review_reject） |
| IMSLP | Yanagida, Masahiro | 2 | reject | b3505db7 | r3 规则接受（r2_rule1，Masahiro Yanagida 1948-） | 没配上（method = r3_review_reject） |
| IMSLP | Hernández, Ulises | 2 | reject | 9be0de5f | r3 规则接受（r2_rule1，Ulises Hernández 1954-） | 没配上（method = r3_review_reject） |
| IMSLP | Strauss, J. | 1 | reject | 8255db36 | 阶段 1 配上（alias，Johann Strauss II 1825-1899） | 没配上（method = r3_review_reject） |
| IMSLP | Massenet, J. | 1 | reject | 85d783d6 | 阶段 1 配上（alias，Jules Massenet 1842-1912） | 没配上（method = r3_review_reject） |
| IMSLP | Smart, Henry | 1 | reject | a67de740 | 阶段 1 配上（sort_name，Henry Smart 1813-1879） | 没配上（method = r3_review_reject） |
| IMSLP | Carter, Thomas | 1 | reject | 37bb0fed | 阶段 1 配上（sort_name，Thomas Carter 1769-1800） | 没配上（method = r3_review_reject） |
| IMSLP | Gilis, Antoine | 8 | reject | 2eae8855 | 阶段 1 配上（imslp_url，Antoine Gilis 1702-1781） | 没配上（method = r3_review_reject） |
| IMSLP | Wesly, Émile | 2 | reject | dde230c6 | 阶段 1 配上（sort_name，Émile Wesly 1887-1939） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gould, Billy | 1 | reject | d9710807 | 阶段 1 配上（sort_name，Billy Gould 1963-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Barnes, Paul | 2 | reject | abab833a | 阶段 1 配上（sort_name，Paul Barnes 1961-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Baxter, Phil | 2 | reject | 87c4a3f6 | 阶段 1 配上（sort_name，Phil Baxter 1985-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Sanders, Joe | 8 | reject | bf37f598 | 阶段 1 配上（sort_name，Joe Sanders 1984-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Padilla, José | 5 | reject | 3a238c56 | 阶段 1 配上（sort_name_year_conflict，José Padilla 1955-2020） | 没配上（method = r3_review_reject） |
| GiantMIDI | Goodman, Al | 2 | reject | a47d580f | 阶段 1 配上（sort_name_year_conflict，Al Goodman 1943-2010） | 没配上（method = r3_review_reject） |
| GiantMIDI | Swift, Richard | 1 | reject | dd5f8909 | 阶段 1 配上（sort_name_year_conflict，Richard Swift 1977-2018） | 没配上（method = r3_review_reject） |
| GiantMIDI | Fischer, Carl | 3 | reject | 9bb2e341 | 阶段 1 配上（sort_name_year_conflict，Carl Fischer 1913-1954） | 没配上（method = r3_review_reject） |
| GiantMIDI | Larsen, Nils | 2 | reject | 0d2e64f7 | 阶段 1 配上（sort_name_year_conflict，Nils Larsen 1907-1973） | 没配上（method = r3_review_reject） |
| GiantMIDI | Beckwith, John | 4 | reject | d889e371 | 阶段 1 配上（imslp_url，John Beckwith 1927-2022） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wood, Will | 3 | reject | 1e1b8366 | 阶段 1 配上（sort_name，Will Wood 1992-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Baker, Fred T. | 7 | reject | d4d273d6 | 阶段 1 配上（sort_name，Fred T. Baker 1960-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Bernard, Jean | 52 | reject | 4f0cda56 | 阶段 1 配上（sort_name，Jean Bernard 1923-2009） | 没配上（method = r3_review_reject） |
| GiantMIDI | Mayer, Henry | 1 | reject | c5719941 | 阶段 1 配上（sort_name，Henry Mayer 1925-1998） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wehle, Karl | 9 | reject | fd523f7a | 阶段 1 配上（sort_name，Karl Wehle 1901-1933） | 没配上（method = r3_review_reject） |
| GiantMIDI | Klein, Oscar | 1 | reject | 19843450 | 阶段 1 配上（sort_name，Oscar Klein 1930-2006） | 没配上（method = r3_review_reject） |
| GiantMIDI | Smith, Russell | 2 | reject | 993f8406 | 阶段 1 配上（sort_name，Russell Smith 1949-2019） | 没配上（method = r3_review_reject） |
| GiantMIDI | Alonso, Francisco | 1 | reject | e31d648f | 阶段 1 配上（sort_name，Francisco Alonso 1887-1948） | 没配上（method = r3_review_reject） |
| GiantMIDI | Amaral, José | 1 | reject | d2aed4ba | 阶段 1 配上（sort_name，José Amaral 1919-2001） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gunther, Anton | 2 | reject | 85667509 | 阶段 1 配上（sort_name，Anton Günther 1876-1937） | 没配上（method = r3_review_reject） |
| GiantMIDI | Lang, Walter | 4 | reject | a2068a51 | 阶段 1 配上（sort_name，Walter Lang 1961-2021） | 没配上（method = r3_review_reject） |
| GiantMIDI | Barros, Raul de | 1 | reject | a1cc9b5c | 阶段 1 配上（name，Raul de Barros 1915-2009） | 没配上（method = r3_review_reject） |
| GiantMIDI | Galilei, Galileo | 1 | reject | 360072f9 | 阶段 1 配上（name，Galileo Galilei 2007-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Thuillier, Charles | 1 | reject | d99334fa | 阶段 1 配上（sort_name，Charles Thuillier 2003-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Rossi, Federico | 1 | reject | ea52cbf3 | 阶段 1 配上（sort_name，Federico Rossi 1994-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Vogt, Martin | 2 | reject | 612f7ab6 | 阶段 1 配上（sort_name，Martin Vogt 1992-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Greenwood, James | 2 | reject | 01746981 | 阶段 1 配上（sort_name，James Greenwood 1990-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Brown, Charlie | 1 | reject | 1726e385 | 阶段 1 配上（sort_name，Charlie Brown 1986-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Krüger, Matthias | 2 | reject | 56f6c750 | 阶段 1 配上（sort_name，Matthias Krüger 1987-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Brown, Anthony | 2 | reject | be7c0103 | 阶段 1 配上（sort_name，Anthony Brown 1981-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Morgan, Thomas | 1 | reject | 08a53eea | 阶段 1 配上（sort_name，Thomas Morgan 1981-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wólf, Karl | 1 | reject | 2855e00b | 阶段 1 配上（sort_name，Karl Wolf 1979-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Doria, Andrea | 1 | reject | 2fa27deb | 阶段 1 配上（sort_name，Andrea Doria 1974-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Stewart, Charles | 1 | reject | ca6ff7d3 | 阶段 1 配上（sort_name，Charles Stewart 1971-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Lederer, Richard | 1 | reject | dd7932c1 | 阶段 1 配上（sort_name，Richard Lederer 1971-） | 没配上（method = r3_review_reject） |
| GiantMIDI | McRae, Tom | 1 | reject | 9f5a87ec | 阶段 1 配上（sort_name，Tom McRae 1969-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Takahashi, Yoko | 1 | reject | 7004bc31 | 阶段 1 配上（sort_name，Yōko Takahashi 1966-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Webber, John | 49 | reject | 7f40ad20 | 阶段 1 配上（sort_name，John Webber 1965-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Harrison, Sadie | 2 | reject | e6ae3494 | 阶段 1 配上（sort_name，Sadie Harrison 1965-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Blundell, James | 1 | reject | d530fc1b | 阶段 1 配上（sort_name，James Blundell 1964-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Mason, Robert | 2 | reject | ef1895ee | 阶段 1 配上（sort_name，Robert Mason 1964-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Hunter, James | 1 | reject | 9e082466 | 阶段 1 配上（sort_name，James Hunter 1962-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Müller, Richard | 1 | reject | a07862b6 | 阶段 1 配上（sort_name，Richard Müller 1961-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Philippe, Louis | 1 | reject | aeb9c35f | 阶段 1 配上（sort_name，Louis Philippe 1959-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Webb, Russell | 1 | reject | ec5138bd | 阶段 1 配上（sort_name，Russell Webb 1958-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Černý, František | 5 | reject | 069c3102 | 阶段 1 配上（sort_name，František Černý 1957-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Baker, Arthur | 1 | reject | 6b6c5ce7 | 阶段 1 配上（sort_name，Arthur Baker 1955-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Barnes, Lewis | 1 | reject | daa9663b | 阶段 1 配上（sort_name，Lewis Barnes 1955-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Bliss, Paul | 18 | reject | e4175414 | 阶段 1 配上（sort_name，Paul Bliss 1953-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Sweeney, William | 1 | reject | 3354655b | 阶段 1 配上（sort_name，William Sweeney 1950-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Cohen, Charles | 3 | reject | 1d24ef4c | 阶段 1 配上（sort_name，Charles Cohen 1949-2017） | 没配上（method = r3_review_reject） |
| GiantMIDI | Cappelletti, Arrigo | 19 | reject | 5eeeef4f | 阶段 1 配上（sort_name，Arrigo Cappelletti 1949-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Hopkins, John | 1 | reject | c66bd124 | 阶段 1 配上（sort_name，John Hopkins 1949-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Harrison, John | 1 | reject | 365edd1c | 阶段 1 配上（sort_name，John Harrison 1948-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Moss, John | 16 | reject | bfe96745 | 阶段 1 配上（sort_name，John Moss 1948-2010） | 没配上（method = r3_review_reject） |
| GiantMIDI | Groth, Jan | 5 | reject | f9de2cd6 | 阶段 1 配上（sort_name，Jan Groth 1946-2014） | 没配上（method = r3_review_reject） |
| GiantMIDI | Roberts, Jay | 3 | reject | ca7e9b29 | 阶段 1 配上（sort_name，Jay Roberts 1946-1995） | 没配上（method = r3_review_reject） |
| GiantMIDI | Dawson, John | 1 | reject | 29d59d18 | 阶段 1 配上（sort_name，John Dawson 1945-2009） | 没配上（method = r3_review_reject） |
| GiantMIDI | Miller, Harry | 1 | reject | 27c55af5 | 阶段 1 配上（sort_name，Harry Miller 1941-1983） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wilson, Frank | 1 | reject | d8392f05 | 阶段 1 配上（sort_name，Frank Wilson 1940-2012） | 没配上（method = r3_review_reject） |
| GiantMIDI | Jones, Harold | 1 | reject | 1fa26459 | 阶段 1 配上（sort_name，Harold Jones 1940-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Carroll, Earl | 5 | reject | 2e9db41a | 阶段 1 配上（sort_name，Earl Carroll 1937-2012） | 没配上（method = r3_review_reject） |
| GiantMIDI | Conte, Paolo | 2 | reject | 777bfd31 | 阶段 1 配上（sort_name，Paolo Conte 1937-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Ashley, Robert | 1 | reject | a9e399ea | 阶段 1 配上（sort_name，Robert Ashley 1930-2014） | 没配上（method = r3_review_reject） |
| GiantMIDI | Paoli, Francesco | 1 | reject | d3b42c29 | 阶段 1 配上（sort_name，Francesco Paoli 1984-） | 没配上（method = r3_review_reject） |
| GiantMIDI | Lee, Alexander | 6 | reject | 4a4fa1a8 | 阶段 1 配上（sort_name，Alexander Lee -） | 没配上（method = r3_review_reject） |
| GiantMIDI | Lange, Hans | 1 | reject | 6e41bed5 | 阶段 1 配上（sort_name，Hans Lange -2007） | 没配上（method = r3_review_reject） |
| GiantMIDI | Rodríguez, Joaquín | 1 | reject | a78854fa | 阶段 1 配上（sort_name，Joaquín Rodríguez -） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gómez, Vicente | 1 | reject | cb58bf04 | 阶段 1 配上（sort_name，Vicente Gómez 1911-2001） | 没配上（method = r3_review_reject） |
| GiantMIDI | Möller, Carl | 2 | reject | 9a7b86f2 | 阶段 1 配上（sort_name，Carl Møller 1877-1959） | 没配上（method = r3_review_reject） |
| GiantMIDI | Legrant, Johannes | 14 | reject | 64e8b193 | 阶段 1 配上（imslp_url，Guillaume Legrant -） | 没配上（method = r3_review_reject） |
| GiantMIDI | Smart, Henry | 2 | reject | a67de740 | 阶段 1 配上（sort_name，Henry Smart 1813-1879） | 没配上（method = r3_review_reject） |
| GiantMIDI | Höller, Georg | 1 | reject | e9ce6c8e | 阶段 1 配上（imslp_url，Karl Höller 1907-1987） | 没配上（method = r3_review_reject） |
| GiantMIDI | Carter, Thomas | 6 | reject | 37bb0fed | 阶段 1 配上（sort_name，Thomas Carter 1769-1800） | 没配上（method = r3_review_reject） |
| GiantMIDI | Delgado, Francisco | 4 | reject | 35b97765 | 阶段 1 配上（sort_name，Francisco Delgado 1792-1853） | 没配上（method = r3_review_reject） |
| GiantMIDI | Emmerich, Robert | 2 | reject | 2bf41e59 | 阶段 1 配上（sort_name，Robert Emmerich 1904-1988） | 没配上（method = r3_review_reject） |
| GiantMIDI | Gilis, Antoine | 16 | reject | 2eae8855 | 阶段 1 配上（imslp_url，Antoine Gilis 1702-1781） | 没配上（method = r3_review_reject） |
| GiantMIDI | King, Oliver | 10 | reject | 7895a916 | 阶段 1 配上（sort_name，Oliver King 1748-1818） | 没配上（method = r3_review_reject） |
| GiantMIDI | Marshall, William | 1 | reject | a5969d99 | 阶段 1 配上（sort_name，William Marshall 1748-1833） | 没配上（method = r3_review_reject） |
| GiantMIDI | Wesly, Émile | 6 | reject | dde230c6 | 阶段 1 配上（sort_name，Émile Wesly 1887-1939） | 没配上（method = r3_review_reject） |

accept 的 key 用 r2 对照表里那一行（同一个 gid）的 mb_ 列；confidence 记 manual，沿用阶段 1 人工决定的记法。

| 来源 | r3 usable key | r3 usable 行 | 套用后 usable key | 套用后 usable 行 | 套用后 key 覆盖率（排除非人名） | 套用后行覆盖率（排除非人名） |
|---|---|---|---|---|---|---|
| IMSLP | 3,102 | 26,994 | 3,066 | 26,877 | 3,066/10,485（29.24%） | 26,877/53,825（49.93%） |
| GiantMIDI 候选表（2026 年复现） | 8,192 | 127,559 | 8,112 | 127,208 | 8,112/27,386（29.62%） | 127,208/212,614（59.83%） |
| GiantMIDI 作者人工核对的作曲家表 | 1,626 | （无行数） | 1,625 | （无行数） | 1,625/2,783（58.39%） |  |

人工核对表不进这份总表（旧总表也没有它），它的结果用在 out/bias_chapter/nationality_comparison_r3.md。

## 2. 新旧总表的作曲家数

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 作曲家（mb_gid） | 7,930 | 8,288 | +358 |
| 其中在 IMSLP | 2,903 | 3,065 | +162 |
| 其中在 MAESTRO | 44 | 43 | -1 |
| 其中在 GiantMIDI | 7,872 | 8,110 | +238 |
| IMSLP 的 n_rows 合计 | 25,969 | 26,877 | +908 |
| MAESTRO 的 n_rows 合计 | 1,276 | 1,276 | +0 |
| GiantMIDI 的 n_rows 合计 | 125,674 | 127,208 | +1,534 |
| nationality_approx 有值的作曲家 | 7,280（91.80%） | 7,594（91.63%） | +314 |

- 新总表比旧总表多 **435** 位作曲家（第 3 节），少 **77** 位（第 4 节）。
- 旧总表已有的作曲家，这次没有一位多了 IMSLP 或复现表的 key：新 usable 的 key 配到的都是旧总表没有的作曲家（第 3.1 节）。旧总表的 7,930 位里，除了复核修正表 reject 涉及、因此不在新总表里的 77 位（第 4 节），其余 7,843 位在新总表里逐列不变（第 0 节）。

## 3. 新加的作曲家

### 3.1 按来源和规则：新 usable 的 key

"新 usable 的 key" 是旧对照表不 usable、这次 usable 的 key（规则一、规则二，或复核修正表 accept）。一个 key 配到的 MB 作曲家可能旧总表已经有了（因为别的来源早就配上了）。

| 来源 | 规则 | key 数 | 行数 | 配到旧总表没有的作曲家 | 配到旧总表已有的作曲家 |
|---|---|---|---|---|---|
| IMSLP | 规则一 | 163 | 857 | 163 | 0 |
| IMSLP | 规则二 | 27 | 149 | 27 | 0 |
| IMSLP | 复核修正表 accept | 2 | 7 | 2 | 0 |
| IMSLP | 合计 | 192 | 1,013 | 192 | 0 |
| GiantMIDI | 规则一 | 275 | 1,490 | 275 | 0 |
| GiantMIDI | 规则二 | 39 | 395 | 39 | 0 |
| GiantMIDI | 合计 | 314 | 1,885 | 314 | 0 |

### 3.2 新加的作曲家按来源分

| 来源 | 规则 | 作曲家数 |
|---|---|---|
| 只在 IMSLP | 复核修正表 accept | 1 |
| 只在 IMSLP | 规则一 | 104 |
| 只在 IMSLP | 规则二 | 16 |
| 只在复现表 | 规则一 | 215 |
| 只在复现表 | 规则二 | 28 |
| 两边都有 | 复核修正表 accept、规则一 | 1 |
| 两边都有 | 规则一 | 59 |
| 两边都有 | 规则二 | 11 |
| 合计 |  | 435 |

新加的 435 位里，MAESTRO 只当改编者的人：没有。

## 4. 旧总表有、新总表没有的作曲家

共 77 位，都是复核修正表 reject 的 key 配到的、别的 key 也不再用到的作曲家：

| mb_gid | 作曲家 | 原因 |
|---|---|---|
| 01746981 | James Greenwood | GiantMIDI Greenwood, James：现在 r3_review_reject，gid （空） |
| 069c3102 | František Černý | GiantMIDI Černý, František：现在 r3_review_reject，gid （空） |
| 08a53eea | Thomas Morgan | GiantMIDI Morgan, Thomas：现在 r3_review_reject，gid （空） |
| 0d2e64f7 | Nils Larsen | IMSLP Larsen, Nils：现在 r3_review_reject，gid （空）；GiantMIDI Larsen, Nils：现在 r3_review_reject，gid （空） |
| 1726e385 | Charlie Brown | GiantMIDI Brown, Charlie：现在 r3_review_reject，gid （空） |
| 19843450 | Oscar Klein | IMSLP Klein, Oscar：现在 r3_review_reject，gid （空）；GiantMIDI Klein, Oscar：现在 r3_review_reject，gid （空） |
| 1d24ef4c | Charles Cohen | IMSLP Cohen, Charles：现在 r3_review_reject，gid （空）；GiantMIDI Cohen, Charles：现在 r3_review_reject，gid （空） |
| 1e1b8366 | Will Wood | IMSLP Wood, Will：现在 r3_review_reject，gid （空）；GiantMIDI Wood, Will：现在 r3_review_reject，gid （空） |
| 1fa26459 | Harold Jones | GiantMIDI Jones, Harold：现在 r3_review_reject，gid （空） |
| 27c55af5 | Harry Miller | GiantMIDI Miller, Harry：现在 r3_review_reject，gid （空） |
| 2855e00b | Karl Wolf | GiantMIDI Wólf, Karl：现在 r3_review_reject，gid （空） |
| 29d59d18 | John Dawson | GiantMIDI Dawson, John：现在 r3_review_reject，gid （空） |
| 2bf41e59 | Robert Emmerich | GiantMIDI Emmerich, Robert：现在 r3_review_reject，gid （空） |
| 2e9db41a | Earl Carroll | GiantMIDI Carroll, Earl：现在 r3_review_reject，gid （空） |
| 2eae8855 | Antoine Gilis | IMSLP Gilis, Antoine：现在 r3_review_reject，gid （空）；GiantMIDI Gilis, Antoine：现在 r3_review_reject，gid （空） |
| 2fa27deb | Andrea Doria | IMSLP Doria, Andrea：现在 r3_review_reject，gid （空）；GiantMIDI Doria, Andrea：现在 r3_review_reject，gid （空） |
| 3354655b | William Sweeney | IMSLP Sweeney, William：现在 r3_review_reject，gid （空）；GiantMIDI Sweeney, William：现在 r3_review_reject，gid （空） |
| 35b97765 | Francisco Delgado | GiantMIDI Delgado, Francisco：现在 r3_review_reject，gid （空） |
| 360072f9 | Galileo Galilei | GiantMIDI Galilei, Galileo：现在 r3_review_reject，gid （空） |
| 365edd1c | John Harrison | IMSLP Harrison, John：现在 r3_review_reject，gid （空）；GiantMIDI Harrison, John：现在 r3_review_reject，gid （空） |
| 37bb0fed | Thomas Carter | IMSLP Carter, Thomas：现在 r3_review_reject，gid （空）；GiantMIDI Carter, Thomas：现在 r3_review_reject，gid （空） |
| 3a238c56 | José Padilla | GiantMIDI Padilla, José：现在 r3_review_reject，gid （空） |
| 4a4fa1a8 | Alexander Lee | GiantMIDI Lee, Alexander：现在 r3_review_reject，gid （空） |
| 4f0cda56 | Jean Bernard | IMSLP Bernard, Jean：现在 r3_review_reject，gid （空）；GiantMIDI Bernard, Jean：现在 r3_review_reject，gid （空） |
| 56f6c750 | Matthias Krüger | IMSLP Krüger, Matthias：现在 r3_review_reject，gid （空）；GiantMIDI Krüger, Matthias：现在 r3_review_reject，gid （空） |
| 575c8073 | Johnson | IMSLP Johnson：现在 r3_review_reject，gid （空） |
| 5eeeef4f | Arrigo Cappelletti | GiantMIDI Cappelletti, Arrigo：现在 r3_review_reject，gid （空） |
| 612f7ab6 | Martin Vogt | GiantMIDI Vogt, Martin：现在 r3_review_reject，gid （空） |
| 6b6c5ce7 | Arthur Baker | GiantMIDI Baker, Arthur：现在 r3_review_reject，gid （空） |
| 6e41bed5 | Hans Lange | GiantMIDI Lange, Hans：现在 r3_review_reject，gid （空） |
| 7004bc31 | Yōko Takahashi | GiantMIDI Takahashi, Yoko：现在 r3_review_reject，gid （空） |
| 777bfd31 | Paolo Conte | IMSLP Conte, Paolo：现在 r3_review_reject，gid （空）；GiantMIDI Conte, Paolo：现在 r3_review_reject，gid （空） |
| 7895a916 | Oliver King | GiantMIDI King, Oliver：现在 r3_review_reject，gid （空） |
| 7f40ad20 | John Webber | IMSLP Webber, John：现在 r3_review_reject，gid （空）；GiantMIDI Webber, John：现在 r3_review_reject，gid （空） |
| 85667509 | Anton Günther | IMSLP Gunther, Anton：现在 r3_review_reject，gid （空）；GiantMIDI Gunther, Anton：现在 r3_review_reject，gid （空） |
| 87c4a3f6 | Phil Baxter | GiantMIDI Baxter, Phil：现在 r3_review_reject，gid （空） |
| 993f8406 | Russell Smith | IMSLP Smith, Russell：现在 r3_review_reject，gid （空）；GiantMIDI Smith, Russell：现在 r3_review_reject，gid （空） |
| 9bb2e341 | Carl Fischer | GiantMIDI Fischer, Carl：现在 r3_review_reject，gid （空） |
| 9e082466 | James Hunter | GiantMIDI Hunter, James：现在 r3_review_reject，gid （空） |
| 9f5a87ec | Tom McRae | GiantMIDI McRae, Tom：现在 r3_review_reject，gid （空） |
| a07862b6 | Richard Müller | GiantMIDI Müller, Richard：现在 r3_review_reject，gid （空） |
| a1cc9b5c | Raul de Barros | IMSLP Barros, Raul de：现在 r3_review_reject，gid （空）；GiantMIDI Barros, Raul de：现在 r3_review_reject，gid （空） |
| a2068a51 | Walter Lang | IMSLP Lang, Walter：现在 r3_review_reject，gid （空）；GiantMIDI Lang, Walter：现在 r3_review_reject，gid （空） |
| a47d580f | Al Goodman | GiantMIDI Goodman, Al：现在 r3_review_reject，gid （空） |
| a5969d99 | William Marshall | GiantMIDI Marshall, William：现在 r3_review_reject，gid （空） |
| a78854fa | Joaquín Rodríguez | IMSLP Rodríguez, Joaquín：现在 r3_review_reject，gid （空）；GiantMIDI Rodríguez, Joaquín：现在 r3_review_reject，gid （空） |
| a9e399ea | Robert Ashley | IMSLP Ashley, Robert：现在 r3_review_reject，gid （空）；GiantMIDI Ashley, Robert：现在 r3_review_reject，gid （空） |
| abab833a | Paul Barnes | GiantMIDI Barnes, Paul：现在 r3_review_reject，gid （空） |
| aeb9c35f | Louis Philippe | GiantMIDI Philippe, Louis：现在 r3_review_reject，gid （空） |
| be7c0103 | Anthony Brown | GiantMIDI Brown, Anthony：现在 r3_review_reject，gid （空） |
| bf37f598 | Joe Sanders | GiantMIDI Sanders, Joe：现在 r3_review_reject，gid （空） |
| bfe96745 | John Moss | GiantMIDI Moss, John：现在 r3_review_reject，gid （空） |
| c5719941 | Henry Mayer | IMSLP Mayer, Henry：现在 r3_review_reject，gid （空）；GiantMIDI Mayer, Henry：现在 r3_review_reject，gid （空） |
| c66bd124 | John Hopkins | GiantMIDI Hopkins, John：现在 r3_review_reject，gid （空） |
| ca6ff7d3 | Charles Stewart | GiantMIDI Stewart, Charles：现在 r3_review_reject，gid （空） |
| ca7e9b29 | Jay Roberts | IMSLP Roberts, Jay：现在 r3_review_reject，gid （空）；GiantMIDI Roberts, Jay：现在 r3_review_reject，gid （空） |
| cb58bf04 | Vicente Gómez | GiantMIDI Gómez, Vicente：现在 r3_review_reject，gid （空） |
| d2aed4ba | José Amaral | IMSLP Amaral, José：现在 r3_review_reject，gid （空）；GiantMIDI Amaral, José：现在 r3_review_reject，gid （空） |
| d3b42c29 | Francesco Paoli | GiantMIDI Paoli, Francesco：现在 r3_review_reject，gid （空） |
| d4d273d6 | Fred T. Baker | IMSLP Baker, Fred T.：现在 r3_review_reject，gid （空）；GiantMIDI Baker, Fred T.：现在 r3_review_reject，gid （空） |
| d530fc1b | James Blundell | GiantMIDI Blundell, James：现在 r3_review_reject，gid （空） |
| d8392f05 | Frank Wilson | GiantMIDI Wilson, Frank：现在 r3_review_reject，gid （空） |
| d889e371 | John Beckwith | GiantMIDI Beckwith, John：现在 r3_review_reject，gid （空） |
| d9710807 | Billy Gould | GiantMIDI Gould, Billy：现在 r3_review_reject，gid （空） |
| d99334fa | Charles Thuillier | GiantMIDI Thuillier, Charles：现在 r3_review_reject，gid （空） |
| daa9663b | Lewis Barnes | GiantMIDI Barnes, Lewis：现在 r3_review_reject，gid （空） |
| dd5f8909 | Richard Swift | GiantMIDI Swift, Richard：现在 r3_review_reject，gid （空） |
| dd7932c1 | Richard Lederer | IMSLP Lederer, Richard：现在 r3_review_reject，gid （空）；GiantMIDI Lederer, Richard：现在 r3_review_reject，gid （空） |
| dde230c6 | Émile Wesly | IMSLP Wesly, Émile：现在 r3_review_reject，gid （空）；GiantMIDI Wesly, Émile：现在 r3_review_reject，gid （空） |
| e31d648f | Francisco Alonso | IMSLP Alonso, Francisco：现在 r3_review_reject，gid （空）；GiantMIDI Alonso, Francisco：现在 r3_review_reject，gid （空） |
| e4175414 | Paul Bliss | IMSLP Bliss, Paul：现在 r3_review_reject，gid （空）；GiantMIDI Bliss, Paul：现在 r3_review_reject，gid （空） |
| e6ae3494 | Sadie Harrison | GiantMIDI Harrison, Sadie：现在 r3_review_reject，gid （空） |
| ea52cbf3 | Federico Rossi | GiantMIDI Rossi, Federico：现在 r3_review_reject，gid （空） |
| ec5138bd | Russell Webb | GiantMIDI Webb, Russell：现在 r3_review_reject，gid （空） |
| ef1895ee | Robert Mason | GiantMIDI Mason, Robert：现在 r3_review_reject，gid （空） |
| f9de2cd6 | Jan Groth | GiantMIDI Groth, Jan：现在 r3_review_reject，gid （空） |
| fd523f7a | Karl Wehle | IMSLP Wehle, Karl：现在 r3_review_reject，gid （空）；GiantMIDI Wehle, Karl：现在 r3_review_reject，gid （空） |

### 4.1 和上一版 r3 总表比：去掉的作曲家（7 位，全部）

上一版是 2026-11-21 的 10 行 reject 之前的 out/stage3_composer_r3/composer_master.csv（备份在 archive/review_r6_pre/，8,295 位）；这一版 8,288 位，去掉 7 位（脚本检查 8,288 = 8,295 - 7）。更早两轮：70 行 reject 那一轮 8,346 → 8,295（去掉 51 位、6 位少一个 key），36 行 reject 那一轮 8,368 → 8,346（去掉 22 位）。

| mb_gid | MB 名字 | MB 生卒年 | nationality_approx | reject 的 key | 在不在 7,930 位的旧总表里 |
|---|---|---|---|---|---|
| 2bf41e59-75a3-432d-b4ea-f44b11fcdd4f | Robert Emmerich | 1904-1988 | United States | giantmidi：Emmerich, Robert | 在 |
| 2eae8855-4c33-4e92-9ed9-09969d13f7f9 | Antoine Gilis | 1702-1781 | France | imslp：Gilis, Antoine；giantmidi：Gilis, Antoine | 在 |
| 35b97765-d56e-4b23-9c16-4e68d524d13f | Francisco Delgado | 1792-1853 | （空） | giantmidi：Delgado, Francisco | 在 |
| 37bb0fed-da38-44a1-9fe7-3f9c1b6cd108 | Thomas Carter | 1769-1800 | Ireland | imslp：Carter, Thomas；giantmidi：Carter, Thomas | 在 |
| 7895a916-1b23-4997-a661-125bf9f3d631 | Oliver King | 1748-1818 | （空） | giantmidi：King, Oliver | 在 |
| a5969d99-5609-49da-b451-227a84a69eaf | William Marshall | 1748-1833 | United Kingdom | giantmidi：Marshall, William | 在 |
| dde230c6-c0d1-4f4d-892a-44187f3d2f37 | Émile Wesly | 1887-1939 | France | imslp：Wesly, Émile；giantmidi：Wesly, Émile | 在 |

### 4.2 这一轮 reject 配到、但别的 key 仍配到的作曲家（0 位）

这些作曲家只去掉了配错的 key，本人仍在总表里。MB 的列和上一版相同（第 0 节）；下表列出剩下的 key 和变了的每一列（上一版 → 这一版）。

没有：这一轮 reject 配到的作曲家，没有一位还被别的 IMSLP、MAESTRO 或复现表的 usable key 配到，所以全部从总表里去掉（第 4.1 节）。


复核修正表全部 reject 涉及、但仍在总表里的作曲家共 6 位：Guillaume Legrant、Johann Strauss II、Jules Massenet、Carl Møller、Henry Smart、Karl Höller。其余作曲家和上一版逐列相同（第 0 节）。

## 5. nationality_approx：上溯到国家的、area 是 Europe 留空的

规则和旧总表相同：area 是城市（City、Municipality）或保留的 9 个以外的 Subdivision 的，上溯到最近的 Country（标记 city_to_country、subdivision_to_country）；area 是没有类型的 Europe 的，上溯不到国家，留空（标记 no_country）。

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 城市上溯到国家（city_to_country） | 66 | 76 | +10 |
| 行政区上溯到国家（subdivision_to_country） | 12 | 11 | -1 |
| 上溯到国家，合计 | 78 | 87 | +9 |
| area 是 Europe，留空（no_country） | 5 | 5 | +0 |
| 保留的 9 个 Subdivision（subdivision） | 239 | 242 | +3 |
| 已不存在的国家（historical_state） | 40 | 44 | +4 |

核对："nationality_approx 和 mb_area 不同、且不为空" 的人数等于上溯的合计；"不同、且为空" 的都是 Europe，人数等于 no_country（新旧两版都核对过）。

上溯的 Subdivision：旧总表 12 个（Baden-Württemberg、Georgia、Lancashire、Louisiana、Michigan、Missouri、Napoli、New Jersey、New York、Orkney Islands、Pennsylvania、Verona）；新总表 11 个，新多出 Cornwall。

新加的作曲家里上溯或留空的（全部）：

| mb_gid | 作曲家 | 生卒 | area | nationality_approx | nationality_note |
|---|---|---|---|---|---|
| b117b6db | Irineu de Almeida | 1862-1914 | Rio de Janeiro（City） | Brazil | city_to_country |
| 4afcdadf | Henri-Frédéric Amiel | 1821-1881 | Genève（City） | Switzerland | city_to_country |
| bd252d4a | Cataldo Amodei | 1649-1693 | Sciacca（Municipality） | Italy | city_to_country |
| 7c483993 | Frants Beyer | 1851-1918 | Bergen（City） | Norway | city_to_country |
| c9852823 | Henri Bresles | 1864-1924 | Paris（City） | France | city_to_country |
| 6c5de7e0 | Nicola Canzano | 1991- | New York（City） | United States | city_to_country |
| 6a26faf8 | Peter Heeren | 1965- | Marne（City） | Germany | city_to_country |
| ebefdfc4 | Brent Hugh | 1963- | Kansas City（City） | United States | city_to_country |
| 02a6e3fc | Wilson Manhire | 1884-1942 | Cornwall（Subdivision） | United Kingdom | subdivision_to_country |
| 20a11294 | Salomon Mazurette | 1847-1910 | Montréal（City） | Canada | city_to_country |
| 6f7a07fb | Henri Miro | 1879-1950 | Tàrrega（Municipality） | Spain | city_to_country |
| 8d76faa9 | Frank Panella | 1878-1953 | Pittsburgh（City） | United States | city_to_country |
| 70241042 | Brennen Rigley | 2002- | Detroit（City） | United States | city_to_country |
| eee27791 | Henri Rosellen | 1811-1876 | Paris（City） | France | city_to_country |
| cd2dbffa | William Selby | 1738-1798 | Boston（City） | United States | city_to_country |
| 64bd9cfd | Carl Zerrahn | 1826-1909 | Malchow（City） | Germany | city_to_country |

## 6. nationality_approx 的覆盖率（和旧总表比）

分母 (乙) 是来源的全部 key 和行（排除 excluded_non_person），和旧总表报告第 1 节相同。

| 来源 | 总表 | usable 的 key | 有 nationality_approx 的 key | 有 nationality_approx 的行 |
|---|---|---|---|---|
| IMSLP | 旧 | 2,906/10,485（27.72%） | 2,700/10,485（25.75%） | 24,952/53,825（46.36%） |
| IMSLP | 新 | 3,066/10,485（29.24%） | 2,830/10,485（26.99%） | 25,711/53,825（47.77%） |
| MAESTRO | 旧 | 43/43（100.00%） | 43/43（100.00%） | 1,276/1,276（100.00%） |
| MAESTRO | 新 | 43/43（100.00%） | 43/43（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 旧 | 7,878/27,386（28.77%） | 7,234/27,386（26.41%） | 121,898/212,614（57.33%） |
| GiantMIDI | 新 | 8,112/27,386（29.62%） | 7,454/27,386（27.22%） | 123,358/212,614（58.02%） |

## 7. 没进总表的 key 的原因（和旧版比）

| 原因 | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI（旧 → 新） |
|---|---|---|---|
| no_artist | 6,881 个、25,178 行 → 6,851 个、25,020 行 |  | 17,149 个、75,178 行 → 17,110 个、74,783 行 |
| artist_without_works | 588 个、2,360 行 → 420 个、1,486 行 |  | 2,003 个、10,160 行 → 1,730 个、8,674 行 |
| name_mismatch_candidate | 62 个、157 行 → 62 个、157 行 |  | 164 个、566 行 → 164 个、566 行 |
| ambiguous_unresolved | 24 个、61 行 → 24 个、61 行 |  | 85 个、513 行 → 85 个、513 行 |
| alias_unverified | 24 个、100 行 → 24 个、100 行 |  | 107 个、523 行 → 105 个、519 行 |
| r3_review_reject | 0 个、0 行 → 38 个、124 行 |  | 0 个、0 行 → 80 个、351 行 |
| excluded_non_person | 7 个、378 行 → 7 个、378 行 |  | 41 个、942 行 → 41 个、942 行 |

r3 新接受的 key 原来都在 no_artist、artist_without_works 等类别里，所以这些类别变少；r3_review_reject 是复核修正表 reject 的 3 个。

## 8. 写出后随机抽 10 行核对年份

重新读入写出的 composer_master.csv，随机种子 20261119。全表的年份列都检查过，没有小数点。

| 行号 | mb_name_latin | mb_birth_year | mb_death_year | src_year_first_min_imslp | src_year_first_max_imslp | src_birth_giantmidi | src_death_giantmidi | nationality_approx |
|---|---|---|---|---|---|---|---|---|
| 340 | Kees van Baaren | 1906 | 1970 |  |  | 1906 | 1970 | Netherlands |
| 826 | Carlo Bodro | 1841 |  | 1881 | 1881 | unknown | unknown | Italy |
| 905 | Frédéric Boscovitz | 1836 | 1903 | 1865 | 1884 | unknown | unknown |  |
| 2988 | Rubin Goldmark | 1872 | 1936 | 1908 | 1915 | 1872 | 1936 | United States |
| 3553 | John Holmes |  | 1629 |  |  | 1629 | 2022 | United Kingdom |
| 4162 | Christiaan Kriens | 1881 | 1934 | 1905 | 1905 | 1881 | 1934 | United States |
| 4504 | Oscar Levant | 1906 | 1972 |  |  | 1906 | 1972 | United States |
| 5932 | Leonid Polovinkin | 1894 | 1949 | 1912 | 1947 | unknown | unknown | Soviet Union |
| 7270 | Timothy Swan | 1758 | 1842 |  |  | 1758 | 1842 | United States |
| 7882 | Felix Weingartner | 1863 | 1942 | 1880 | 1882 | 1863 | 1942 | Austria |

