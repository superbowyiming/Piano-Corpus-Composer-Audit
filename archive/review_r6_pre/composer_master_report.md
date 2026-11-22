# 阶段 3 作曲家总表（r3 对照表）

**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；用户 2026-11-20 决定复核修正表加 36 行 reject，同一天最后一轮又加 70 行 reject（聊天里的 Claude 审 out/bias_chapter/risky_matches.md 的结果），重跑后的这一版是论文用的最终版本，数据冻结。这份总表用阶段 3 现有的规则（stage3_composer_master.py）重跑，来源和旧总表相同：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）。旧总表 out/stage3_composer/ 没有改动。

- 脚本：stage3_composer_master_r3.py，SHA-256 前 8 位 **69b025e0**；运行时间 2026-11-20 19:23:14 到 19:23:18。
- 输出：out/stage3_composer_r3/composer_master.csv（8,295 行，一个 MB 作曲家一行，列和旧总表相同）、composer_not_in_master.csv、本报告。
- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map，不另存对照表）；MAESTRO 是现有的 composer_map_maestro.csv。
- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 76042586。
- 国籍的判断照抄 stage3_composer_master.py 的 main()（那一段没法导入），所以有下面第 0 节的自检：新旧都有的作曲家，MB 的列逐个相同。
- link_type 'part of'（area→area）按名字查到唯一的 id 356。数据库只做 SELECT 查询，用完关闭（沿用旧脚本的 fetch_mb）。

## 0. 自检（对不上脚本会停）

| 检查 | 结果 |
|---|---|
| 复核修正表（111 行，标准 CSV，每行 6 列）：key 都在对应来源的 r3 对照表里；reject 的 109 行现在 usable、配到所写的 gid；accept 的 2 行现在 r3 不接受、r2 接受过且配到所写的 gid | 通过 |
| 套用后 usable（key、行）和预期相同 | IMSLP 3,069、26,888；复现表 8,119、127,253；人工核对表 1,625（第 1 节） |
| 旧对照表 usable 的 key 在新输入里仍 usable、gid 相同，复核修正表 reject 的除外 | IMSLP 2,877 个（reject 29 个）；MAESTRO 44 个（reject 0 个）；GiantMIDI 7,805 个（reject 73 个） |
| 同一个 gid 在不同来源里的名字（mb_name_latin、mb_name、mb_sort_name）相同，且和库里一致 | 相同 |
| 对照表里的生卒年、mb_area、mb_birth_place 和库里一致 | 一致 |
| 新旧都有的 7,860 位作曲家，MB 的 14 列（国籍、area、生卒年等） | 逐个相同 |
| 新旧都有、没有新 key、也不是复核修正表 reject 涉及的 7,854 位作曲家，全部 34 列 | 逐个相同 |
| 和上一版 r3 总表（最后一轮 70 行 reject 之前，8,346 位，archive/review_r5_pre/）比：不涉及这一轮 reject 的 8,289 位作曲家全部列 | 逐个相同 |
| 消失的作曲家 | 51 位，都是这一轮 reject 配到的，和用户推算的 51 位相同；这一版 8,295 位，和推算的 8,295 相同（第 4.1 节） |
| 这一轮 reject 配到、但别的 key 仍配到的作曲家 | 6 位，正是用户列的 6 位；MB 的 14 列和上一版相同，变了的只有和来源 key 有关的列（第 4.2 节） |
| 新旧都有的作曲家，MAESTRO 的列（in_maestro、n_rows_maestro、method_maestro） | 逐个相同 |
| n_rows 合计 | IMSLP 26,888、MAESTRO 1,276、GiantMIDI 127,253 |
| MAESTRO 有 gid 的改编行 | 47 |
| 2026-11-20 按新数字改了的自检 | n_rows 合计 IMSLP 26,992、GiantMIDI 127,559 → 26,927、127,445；"旧对照表 usable 的 key 仍 usable"和"新旧都有的作曲家逐列相同"两条，把复核修正表 reject 的 key 和它们配到的作曲家除外；新加"和上一版 r3 总表比，不涉及 reject 的作曲家逐列相同"一条 |
| 最后一轮（2026-11-20）按新数字改了的自检 | n_rows 合计 IMSLP 26,927、GiantMIDI 127,445 → 26,888、127,253；上一版 r3 总表换成 archive/review_r5_pre/composer_master.csv（2a690e30）；"和上一版比"只把这一轮 reject 配到的作曲家除外（以前是全部 reject）；消失的人数和总人数从只报告改成对不上就停；新加只去掉一个 key 的 6 位的检查 |
| 年份列只有整数或空；src_birth_giantmidi、src_death_giantmidi 只有整数或 unknown | 通过 |

## 1. 复核修正表和覆盖率（步骤 A）

复核修正表是标准 CSV（111 行，每行 6 列），stage1_r3_review.py 用标准 CSV 读法读。2026-11-19 的 5 行（3 行 reject、2 行 accept）是 r3 验收时定的；2026-11-20 用户决定加了 36 行 reject（IMSLP 13、复现表 22、人工核对表 1），来自 out/bias_chapter/era_year_mismatch.md 的审阅，其中复现表 12 行用 IMSLP 那边的作品年份作人工复核的证据（用户同意）。同一天最后一轮又加了 70 行 reject（IMSLP 19、复现表 51、人工核对表 0），来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅（含 unverified_matches_sample.md 抽样里查出的 3 个配错）；reason 里写明了把握程度（已查证、据报告判断高把握、较高把握）。reject 可以针对阶段 1 就配上的 key，也可以针对 r3 规则新接受的 key，下表"套用前"一列写明是哪一种。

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

accept 的 key 用 r2 对照表里那一行（同一个 gid）的 mb_ 列；confidence 记 manual，沿用阶段 1 人工决定的记法。

| 来源 | r3 usable key | r3 usable 行 | 套用后 usable key | 套用后 usable 行 | 套用后 key 覆盖率（排除非人名） | 套用后行覆盖率（排除非人名） |
|---|---|---|---|---|---|---|
| IMSLP | 3,102 | 26,994 | 3,069 | 26,888 | 3,069/10,485（29.27%） | 26,888/53,825（49.95%） |
| GiantMIDI 候选表（2026 年复现） | 8,192 | 127,559 | 8,119 | 127,253 | 8,119/27,386（29.65%） | 127,253/212,614（59.85%） |
| GiantMIDI 作者人工核对的作曲家表 | 1,626 | （无行数） | 1,625 | （无行数） | 1,625/2,783（58.39%） |  |

人工核对表不进这份总表（旧总表也没有它），它的结果用在 out/bias_chapter/nationality_comparison_r3.md。

## 2. 新旧总表的作曲家数

|  | 旧总表 | 新总表 | 差 |
|---|---|---|---|
| 作曲家（mb_gid） | 7,930 | 8,295 | +365 |
| 其中在 IMSLP | 2,903 | 3,068 | +165 |
| 其中在 MAESTRO | 44 | 44 | +0 |
| 其中在 GiantMIDI | 7,872 | 8,117 | +245 |
| IMSLP 的 n_rows 合计 | 25,969 | 26,888 | +919 |
| MAESTRO 的 n_rows 合计 | 1,276 | 1,276 | +0 |
| GiantMIDI 的 n_rows 合计 | 125,674 | 127,253 | +1,579 |
| nationality_approx 有值的作曲家 | 7,280（91.80%） | 7,599（91.61%） | +319 |

- 新总表比旧总表多 **435** 位作曲家（第 3 节），少 **70** 位（第 4 节）。
- 旧总表已有的作曲家，这次没有一位多了 IMSLP 或复现表的 key：新 usable 的 key 配到的都是旧总表没有的作曲家（第 3.1 节）。旧总表的 7,930 位里，除了复核修正表 reject 涉及、因此不在新总表里的 70 位（第 4 节），其余 7,854 位在新总表里逐列不变（第 0 节）。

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

共 70 位，都是复核修正表 reject 的 key 配到的、别的 key 也不再用到的作曲家：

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
| 2e9db41a | Earl Carroll | GiantMIDI Carroll, Earl：现在 r3_review_reject，gid （空） |
| 2fa27deb | Andrea Doria | IMSLP Doria, Andrea：现在 r3_review_reject，gid （空）；GiantMIDI Doria, Andrea：现在 r3_review_reject，gid （空） |
| 3354655b | William Sweeney | IMSLP Sweeney, William：现在 r3_review_reject，gid （空）；GiantMIDI Sweeney, William：现在 r3_review_reject，gid （空） |
| 360072f9 | Galileo Galilei | GiantMIDI Galilei, Galileo：现在 r3_review_reject，gid （空） |
| 365edd1c | John Harrison | IMSLP Harrison, John：现在 r3_review_reject，gid （空）；GiantMIDI Harrison, John：现在 r3_review_reject，gid （空） |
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
| e31d648f | Francisco Alonso | IMSLP Alonso, Francisco：现在 r3_review_reject，gid （空）；GiantMIDI Alonso, Francisco：现在 r3_review_reject，gid （空） |
| e4175414 | Paul Bliss | IMSLP Bliss, Paul：现在 r3_review_reject，gid （空）；GiantMIDI Bliss, Paul：现在 r3_review_reject，gid （空） |
| e6ae3494 | Sadie Harrison | GiantMIDI Harrison, Sadie：现在 r3_review_reject，gid （空） |
| ea52cbf3 | Federico Rossi | GiantMIDI Rossi, Federico：现在 r3_review_reject，gid （空） |
| ec5138bd | Russell Webb | GiantMIDI Webb, Russell：现在 r3_review_reject，gid （空） |
| ef1895ee | Robert Mason | GiantMIDI Mason, Robert：现在 r3_review_reject，gid （空） |
| f9de2cd6 | Jan Groth | GiantMIDI Groth, Jan：现在 r3_review_reject，gid （空） |
| fd523f7a | Karl Wehle | IMSLP Wehle, Karl：现在 r3_review_reject，gid （空）；GiantMIDI Wehle, Karl：现在 r3_review_reject，gid （空） |

### 4.1 和上一版 r3 总表比：去掉的作曲家（51 位，全部）

上一版是最后一轮 70 行 reject 之前的 out/stage3_composer_r3/composer_master.csv（备份在 archive/review_r5_pre/，8,346 位）；这一版 8,295 位。用户推算去掉 51 位，实际相同（对不上脚本会停）。再上一版（36 行 reject 之前，archive/review_r4_pre/）是 8,368 位，那一轮去掉 22 位。

| mb_gid | MB 名字 | MB 生卒年 | nationality_approx | reject 的 key | 在不在 7,930 位的旧总表里 |
|---|---|---|---|---|---|
| 01746981-9f5e-4d7f-9da9-dbc49f2f2582 | James Greenwood | 1990- | （空） | giantmidi：Greenwood, James | 在 |
| 069c3102-ff65-4a0c-b903-958c23d8244d | František Černý | 1957- | Czechia | giantmidi：Černý, František | 在 |
| 08a53eea-9335-43ba-b1ec-3378ba839252 | Thomas Morgan | 1981- | United States | giantmidi：Morgan, Thomas | 在 |
| 1726e385-b2d4-4d24-b4a3-ad9eb3a6b725 | Charlie Brown | 1986- | United Kingdom | giantmidi：Brown, Charlie | 在 |
| 1d24ef4c-6e0d-4adf-8f87-637bbf9e60f0 | Charles Cohen | 1949-2017 | United States | imslp：Cohen, Charles；giantmidi：Cohen, Charles | 在 |
| 1fa26459-c76c-402d-a5cf-0371298a8cee | Harold Jones | 1940- | United States | giantmidi：Jones, Harold | 在 |
| 27c55af5-0d9b-4a59-94d9-460f78dd8130 | Harry Miller | 1941-1983 | South Africa | giantmidi：Miller, Harry | 在 |
| 2855e00b-f4c9-4ce2-bda8-aef053da4834 | Karl Wolf | 1979- | Canada | giantmidi：Wólf, Karl | 在 |
| 29d59d18-89ae-4510-89a3-06105efda32c | John Dawson | 1945-2009 | United States | giantmidi：Dawson, John | 在 |
| 2e9db41a-c6e2-4f56-9b2d-a03c874289a4 | Earl Carroll | 1937-2012 | United States | giantmidi：Carroll, Earl | 在 |
| 2fa27deb-ae3c-44b8-a8c8-d55cf7b4e254 | Andrea Doria | 1974- | Italy | imslp：Doria, Andrea；giantmidi：Doria, Andrea | 在 |
| 3354655b-81ac-4646-9780-86b5141ea995 | William Sweeney | 1950- | United Kingdom | imslp：Sweeney, William；giantmidi：Sweeney, William | 在 |
| 360072f9-b469-4ede-a13b-feb403ec0d7f | Galileo Galilei | 2007- | Japan | giantmidi：Galilei, Galileo | 在 |
| 365edd1c-9cc7-433b-b51d-15721369b878 | John Harrison | 1948- | United States | imslp：Harrison, John；giantmidi：Harrison, John | 在 |
| 4a4fa1a8-ba66-42ec-a816-febc77c64e96 | Alexander Lee | - | Philippines | giantmidi：Lee, Alexander | 在 |
| 4bb23cd2-9ed2-417e-b34d-2edc7915caf7 | Ozgur Ozkan | 1976- | Türkiye | imslp：Özkan, Özgür | 不在（r3 新加的） |
| 56f6c750-7d6e-4802-9945-98e512f23151 | Matthias Krüger | 1987- | Germany | imslp：Krüger, Matthias；giantmidi：Krüger, Matthias | 在 |
| 575c8073-8b5a-4be2-8c07-1d7760abf780 | Johnson | 1979- | Denmark | imslp：Johnson | 在 |
| 5eeeef4f-6aee-415e-b45c-e1af3d840c90 | Arrigo Cappelletti | 1949- | Italy | giantmidi：Cappelletti, Arrigo | 在 |
| 612f7ab6-fa0e-48f5-8d95-dfcdd4f7aa59 | Martin Vogt | 1992- | （空） | giantmidi：Vogt, Martin | 在 |
| 6b6c5ce7-7a49-463a-ac9f-ba97c953a77e | Arthur Baker | 1955- | United States | giantmidi：Baker, Arthur | 在 |
| 6e41bed5-f3fd-4b8c-b149-6282d901b21d | Hans Lange | -2007 | Greenland | giantmidi：Lange, Hans | 在 |
| 7004bc31-23ee-4216-8d74-0d230e88079f | Yōko Takahashi | 1966- | Japan | giantmidi：Takahashi, Yoko | 在 |
| 777bfd31-0c54-49b9-b057-c1fa742cdcf1 | Paolo Conte | 1937- | Italy | imslp：Conte, Paolo；giantmidi：Conte, Paolo | 在 |
| 7f40ad20-a5b8-4804-8e51-b12aa85364fa | John Webber | 1965- | United States | imslp：Webber, John；giantmidi：Webber, John | 在 |
| 9be0de5f-e34f-4c54-99e0-e6f02c28b36d | Ulises Hernández | 1954- | Cuba | imslp：Hernández, Ulises | 不在（r3 新加的） |
| 9e082466-2390-40d1-891e-4803531f43fd | James Hunter | 1962- | United Kingdom | giantmidi：Hunter, James | 在 |
| 9f5a87ec-0201-45ba-8b03-3b9e0b50a112 | Tom McRae | 1969- | United Kingdom | giantmidi：McRae, Tom | 在 |
| a07862b6-b8a1-4ed0-b536-6d02bb29dbc9 | Richard Müller | 1961- | Slovakia | giantmidi：Müller, Richard | 在 |
| a78854fa-3f61-4929-8ab5-4e8ae7cf66ad | Joaquín Rodríguez | - | Mexico | imslp：Rodríguez, Joaquín；giantmidi：Rodríguez, Joaquín | 在 |
| a9e399ea-b3d1-43d8-b21a-83676c1a36a5 | Robert Ashley | 1930-2014 | United States | imslp：Ashley, Robert；giantmidi：Ashley, Robert | 在 |
| aeb9c35f-62d6-4453-a7a0-434532bd4f33 | Louis Philippe | 1959- | （空） | giantmidi：Philippe, Louis | 在 |
| b3505db7-c469-4d60-ae25-5baaf3ec7e90 | Masahiro Yanagida | 1948- | Japan | imslp：Yanagida, Masahiro | 不在（r3 新加的） |
| be7c0103-909f-44c4-9987-fd935f62bf13 | Anthony Brown | 1981- | United States | giantmidi：Brown, Anthony | 在 |
| bfe96745-802c-47bf-99d2-cdb615be28d5 | John Moss | 1948-2010 | United States | giantmidi：Moss, John | 在 |
| c66bd124-abf7-4dfa-8ebb-4349abe13888 | John Hopkins | 1949- | United Kingdom | giantmidi：Hopkins, John | 在 |
| ca6ff7d3-5024-46df-8551-6ca827304a58 | Charles Stewart | 1971- | United States | giantmidi：Stewart, Charles | 在 |
| ca7e9b29-0faf-4b9b-a094-de7bd3b0b67f | Jay Roberts | 1946-1995 | United Kingdom | imslp：Roberts, Jay；giantmidi：Roberts, Jay | 在 |
| cb58bf04-e3e1-4ce0-962f-9ffd9f72971c | Vicente Gómez | 1911-2001 | Mexico | giantmidi：Gómez, Vicente | 在 |
| d3b42c29-0731-4643-9628-1432f87fc698 | Francesco Paoli | 1984- | Italy | giantmidi：Paoli, Francesco | 在 |
| d530fc1b-5ec8-4341-848a-81da813dd51f | James Blundell | 1964- | Australia | giantmidi：Blundell, James | 在 |
| d8392f05-fb39-402e-8e21-913f2b27b5c6 | Frank Wilson | 1940-2012 | United States | giantmidi：Wilson, Frank | 在 |
| d99334fa-3470-40de-a419-659d466dcf91 | Charles Thuillier | 2003- | France | giantmidi：Thuillier, Charles | 在 |
| daa9663b-e2d1-487f-8ff8-f62474d9d9c4 | Lewis Barnes | 1955- | United States | giantmidi：Barnes, Lewis | 在 |
| dd7932c1-5c1e-4670-a662-7f4edfb8c8c3 | Richard Lederer | 1971- | Austria | imslp：Lederer, Richard；giantmidi：Lederer, Richard | 在 |
| e4175414-e4f6-4b4c-94d4-51304c60ac02 | Paul Bliss | 1953- | United States | imslp：Bliss, Paul；giantmidi：Bliss, Paul | 在 |
| e6ae3494-edd5-49e9-95be-356a006d22c5 | Sadie Harrison | 1965- | United Kingdom | giantmidi：Harrison, Sadie | 在 |
| ea52cbf3-e7aa-49f6-b512-fccbbff8b856 | Federico Rossi | 1994- | Italy | giantmidi：Rossi, Federico | 在 |
| ec5138bd-755a-43df-ada5-11ac25cc7b79 | Russell Webb | 1958- | Scotland | giantmidi：Webb, Russell | 在 |
| ef1895ee-0c2f-4e93-ac9c-fdd250905c1c | Robert Mason | 1964- | United States | giantmidi：Mason, Robert | 在 |
| f9de2cd6-8454-4b86-be22-77bb96b38978 | Jan Groth | 1946-2014 | Norway | giantmidi：Groth, Jan | 在 |

### 4.2 这一轮 reject 配到、但别的 key 仍配到的作曲家（6 位）

这些作曲家只去掉了一个配错的 key，本人仍在总表里。MB 的列和上一版相同（第 0 节）；下表列出变了的每一列（上一版 → 这一版）。

| mb_gid | MB 名字 | 这一轮 reject 的 key | 变了的列 |
|---|---|---|---|
| 9a7b86f2-f8b6-40fd-ba34-36ef4415fbf7 | Carl Møller | giantmidi：Möller, Carl | n_rows_giantmidi：5 → 3；src_keys_giantmidi：Moller, Carl; Möller, Carl → Moller, Carl；method_giantmidi：sort_name; sort_name → sort_name；confidence_giantmidi：high; high → high；src_nationality_giantmidi：unknown; unknown → unknown；src_birth_giantmidi：unknown; unknown → unknown；src_death_giantmidi：unknown; unknown → unknown |
| 64e8b193-a1e0-428f-9813-a9a8c4240209 | Guillaume Legrant | giantmidi：Legrant, Johannes | n_rows_giantmidi：15 → 1；src_keys_giantmidi：Legrant, Johannes; Legrant, Guillaume → Legrant, Guillaume；method_giantmidi：imslp_url; sort_name → sort_name；confidence_giantmidi：high; high → high；src_nationality_giantmidi：French; French → French；src_birth_giantmidi：unknown; unknown → unknown；src_death_giantmidi：unknown; unknown → unknown |
| a67de740-aa46-4db6-adc1-bc4d3c28b7f7 | Henry Smart | imslp：Smart, Henry；giantmidi：Smart, Henry | in_imslp：yes → no；n_rows_imslp：1 → 0；src_keys_imslp：Smart, Henry → （空）；method_imslp：sort_name → （空）；confidence_imslp：high → （空）；n_rows_giantmidi：27 → 25；src_keys_giantmidi：Smart, Henry Thomas; Smart, Henry → Smart, Henry Thomas；method_giantmidi：imslp_url; sort_name → imslp_url；confidence_giantmidi：high; high → high；src_nationality_giantmidi：British; unknown → British；src_birth_giantmidi：1813; unknown → 1813；src_death_giantmidi：1879; unknown → 1879 |
| 8255db36-4902-4cf6-8612-0f2b4288bc9a | Johann Strauss II | imslp：Strauss, J. | n_rows_imslp：4 → 3；src_keys_imslp：Strauss Jr., Johann; Strauss, J. → Strauss Jr., Johann；method_imslp：imslp_url; alias → imslp_url；confidence_imslp：high; high → high；src_year_first_min_imslp：1840 → 1848 |
| 85d783d6-6795-4726-b817-9d83095ad7be | Jules Massenet | imslp：Massenet, J. | n_rows_imslp：14 → 13；src_keys_imslp：Massenet, Jules; Massenet, J. → Massenet, Jules；method_imslp：imslp_url; alias → imslp_url；confidence_imslp：high; high → high；src_year_first_min_imslp：1853 → 1861 |
| e9ce6c8e-c4b2-4c12-a02a-67af5a0f825a | Karl Höller | giantmidi：Höller, Georg | n_rows_giantmidi：2 → 1；src_keys_giantmidi：Höller, Georg; Höller, Karl → Höller, Karl；method_giantmidi：imslp_url; sort_name → sort_name；confidence_giantmidi：high; high → high；src_nationality_giantmidi：unknown; German → German；src_birth_giantmidi：unknown; 1907 → 1907；src_death_giantmidi：unknown; 1987 → 1987 |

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
| IMSLP | 新 | 3,069/10,485（29.27%） | 2,833/10,485（27.02%） | 25,722/53,825（47.79%） |
| MAESTRO | 旧 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| MAESTRO | 新 | 44/44（100.00%） | 44/44（100.00%） | 1,276/1,276（100.00%） |
| GiantMIDI | 旧 | 7,878/27,386（28.77%） | 7,234/27,386（26.41%） | 121,898/212,614（57.33%） |
| GiantMIDI | 新 | 8,119/27,386（29.65%） | 7,459/27,386（27.24%） | 123,389/212,614（58.03%） |

## 7. 没进总表的 key 的原因（和旧版比）

| 原因 | IMSLP（旧 → 新） | MAESTRO（旧 → 新） | GiantMIDI（旧 → 新） |
|---|---|---|---|
| no_artist | 6,881 个、25,178 行 → 6,851 个、25,020 行 |  | 17,149 个、75,178 行 → 17,110 个、74,783 行 |
| artist_without_works | 588 个、2,360 行 → 420 个、1,486 行 |  | 2,003 个、10,160 行 → 1,730 个、8,674 行 |
| name_mismatch_candidate | 62 个、157 行 → 62 个、157 行 |  | 164 个、566 行 → 164 个、566 行 |
| ambiguous_unresolved | 24 个、61 行 → 24 个、61 行 |  | 85 个、513 行 → 85 个、513 行 |
| alias_unverified | 24 个、100 行 → 24 个、100 行 |  | 107 个、523 行 → 105 个、519 行 |
| r3_review_reject | 0 个、0 行 → 35 个、113 行 |  | 0 个、0 行 → 73 个、306 行 |
| excluded_non_person | 7 个、378 行 → 7 个、378 行 |  | 41 个、942 行 → 41 个、942 行 |

r3 新接受的 key 原来都在 no_artist、artist_without_works 等类别里，所以这些类别变少；r3_review_reject 是复核修正表 reject 的 3 个。

## 8. 写出后随机抽 10 行核对年份

重新读入写出的 composer_master.csv，随机种子 20261119。全表的年份列都检查过，没有小数点。

| 行号 | mb_name_latin | mb_birth_year | mb_death_year | src_year_first_min_imslp | src_year_first_max_imslp | src_birth_giantmidi | src_death_giantmidi | nationality_approx |
|---|---|---|---|---|---|---|---|---|
| 340 | Kees van Baaren | 1906 | 1970 |  |  | 1906 | 1970 | Netherlands |
| 826 | Carlo Bodro | 1841 |  | 1881 | 1881 | unknown | unknown | Italy |
| 905 | Frédéric Boscovitz | 1836 | 1903 | 1865 | 1884 | unknown | unknown |  |
| 2988 | Alexander Goldenweiser | 1875 | 1961 | 1897 | 1961 | 1875 | 1961 | Russia |
| 3553 | Joseph Hollman | 1852 | 1926 |  |  | 1852 | 1927 | Netherlands |
| 4162 | Adam Krieger | 1634 | 1666 |  |  | 1634 | 1666 | Germany |
| 4504 | Arthur Letondal | 1869 | 1956 | 1903 | 1903 | unknown | unknown | Canada |
| 5932 | Carlo Francesco Pollarolo | 1653 | 1723 |  |  | 1650 | 1723 | Italy |
| 7270 | Hermann Suter | 1870 | 1926 |  |  | 1870 | 1926 | Switzerland |
| 7882 | Karl Weigl | 1881 | 1949 | 1892 | 1909 | 1881 | 1949 | Austria |

