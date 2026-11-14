# 阶段 1d 摘要

生成时间：2026-11-12 21:49。由 stage1d_summary.py 自动生成。"重跑前"= V1/out_stage1c/ 里备份的 1c 结果，"重跑后"= out/ 里的新结果。

运行顺序：stage1_composer_alignment.py（阶段 1，按 1d 规则）→ stage1d_summary.py（本文件）。

本轮新建的输出：composer_review_queue.csv、composer_review_queue_counts.csv、composer_overrides_log.csv、composer_changes_1d.csv、stage1d_overrides_test_input.csv、stage1d_overrides_test_log.csv、stage1d_summary.md。覆盖更新：composer_map_imslp/maestro/giantmidi.csv、composer_report.md、composer_ambiguous_review.csv、composer_validation.csv、composer_unmatched_candidates.csv、composer_artist_without_works_review.csv（现在由阶段 1 脚本生成）、maestro_composer_review.csv、maestro_composite_review.csv。

## 0A. 第二次修订（最新）：改了什么，数字怎么变

改动：

1. alias 核实里，GiantMIDI 的"一致"收紧为每一对可比的生年、卒年相差不超过 1 年。年份冲突标记（_year_conflict）仍然是相差超过 10 年，两条规则用途不同，没有合并。IMSLP 的核实规则不变。
2. set_roles 支持按行指定：overrides 新增可选列 canonical_title（在 note 之前）。填了 canonical_title 的 set_roles 只作用于该字符串下标题完全相同的行，并优先于同一字符串的整体 set_roles；没填的照旧作用于整个字符串。日志新增 rows_matched 列，按行规则命中 0 行记为 not_applied。
3. 按你的一次性授权，overrides/composer_overrides.csv 加了 canonical_title 列，写入 27 条 set_roles：你给的 25 条整体规则，加 Johann Sebastian Bach / Franz Liszt 的 2 条按行规则。Sergei Rachmaninoff / György Cziffra 当时按你的要求暂不写。写入前的文件备份在 V1/out_stage1d_r2/composer_overrides.csv。之后脚本仍然只读这个文件。
4. 补充（第二次授权写入）：你看过标题后，追加了 Sergei Rachmaninoff / György Cziffra 一行，composer_main = Nikolai Rimsky-Korsakov，arranger = György Cziffra。composer_main 不是字符串里的人名，规则本来就允许（照常去 MB 匹配），日志里标 composer_not_in_string。追加前的文件备份在 V1/out_stage1d_r3/composer_overrides.csv。下面的数字是第二次修订加这次补充的合计效果（修订前仍是 V1/out_stage1d_r2/）。

"修订前" = V1/out_stage1d_r2/（第一次修订后的结果），"修订后" = out/。

### 0A.1 alias verified 数量的变化

| 来源 | alias 命中 key | 修订前 verified | 修订后 verified | 修订前 unverified | 修订后 unverified |
|---|---|---|---|---|---|
| IMSLP | 48 | 24 个 / 115 行 | 24 个 / 115 行 | 24 个 | 24 个 |
| GiantMIDI | 154 | 48 个 / 405 行 | 47 个 / 403 行 | 106 个 | 107 个 |

alias_check 发生变化的 key：1 个。

| 来源 | source_key | n_rows | mb_name | 来源生卒 | MB 生卒 | 修订前 | 修订后 |
|---|---|---|---|---|---|---|---|
| GiantMIDI | Grudencz, Petrus Wilhelmi de | 2 | Petrus de Grudencz | 1392-1480 | 1400-1480 | verified | unverified_conflict |

### 0A.2 overrides 应用情况

读到 28 条记录：应用 28 条，未应用（not_applied）0 条。set_roles 一共命中 54 行 MAESTRO 数据。

日志里没有 not_applied 的记录，所以没有需要说明的原因。

| 行 | source_key | canonical_title | composer_main | arranger | note | 结果 | 命中行数 | 说明 |
|---|---|---|---|---|---|---|---|---|
| 2 | Charles Gounod / Franz Liszt |  | Charles Gounod | Franz Liszt |  | applied | 1 |  |
| 3 | Felix Mendelssohn / Sergei Rachmaninoff |  | Felix Mendelssohn | Sergei Rachmaninoff |  | applied | 3 |  |
| 4 | Franz Liszt / Camille Saint-Saëns |  | Camille Saint-Saëns | Franz Liszt |  | applied | 1 |  |
| 5 | Franz Liszt / Vladimir Horowitz |  | Franz Liszt | Vladimir Horowitz |  | applied | 2 |  |
| 6 | Franz Schubert / Franz Liszt |  | Franz Schubert | Franz Liszt |  | applied | 10 |  |
| 7 | Franz Schubert / Leopold Godowsky |  | Franz Schubert | Leopold Godowsky |  | applied | 1 |  |
| 8 | Fritz Kreisler / Sergei Rachmaninoff |  | Fritz Kreisler | Sergei Rachmaninoff |  | applied | 1 |  |
| 9 | Georges Bizet / Ferruccio Busoni |  | Ferruccio Busoni |  | based on Bizet | applied | 1 |  |
| 10 | Georges Bizet / Moritz Moszkowski |  | Georges Bizet | Moritz Moszkowski |  | applied | 1 |  |
| 11 | Georges Bizet / Vladimir Horowitz |  | Vladimir Horowitz |  | based on Bizet | applied | 1 |  |
| 12 | Giuseppe Verdi / Franz Liszt |  | Franz Liszt |  | based on Verdi | applied | 1 |  |
| 13 | Isaac Albéniz / Leopold Godowsky |  | Isaac Albéniz | Leopold Godowsky |  | applied | 1 |  |
| 14 | Johann Christian Fischer / Wolfgang Amadeus Mozart |  | Wolfgang Amadeus Mozart |  | theme by Fischer | applied | 1 |  |
| 15 | Johann Sebastian Bach / Egon Petri |  | Johann Sebastian Bach | Egon Petri |  | applied | 2 |  |
| 16 | Johann Sebastian Bach / Ferruccio Busoni |  | Johann Sebastian Bach | Ferruccio Busoni |  | applied | 5 |  |
| 17 | Johann Sebastian Bach / Myra Hess |  | Johann Sebastian Bach | Myra Hess |  | applied | 1 |  |
| 18 | Johann Strauss / Alfred Grünfeld |  | Alfred Grünfeld |  | based on Johann Strauss II | applied | 1 |  |
| 19 | Mikhail Glinka / Mily Balakirev |  | Mikhail Glinka | Mily Balakirev |  | applied | 2 |  |
| 20 | Niccolò Paganini / Franz Liszt |  | Niccolò Paganini | Franz Liszt |  | applied | 1 |  |
| 21 | Nikolai Rimsky-Korsakov / Sergei Rachmaninoff |  | Nikolai Rimsky-Korsakov | Sergei Rachmaninoff |  | applied | 1 |  |
| 22 | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev |  | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev |  | applied | 6 |  |
| 23 | Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff |  | Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff |  | applied | 2 |  |
| 24 | Richard Wagner / Franz Liszt |  | Richard Wagner | Franz Liszt |  | applied | 2 |  |
| 25 | Robert Schumann / Franz Liszt |  | Robert Schumann | Franz Liszt |  | applied | 1 |  |
| 26 | Sergei Rachmaninoff / Vyacheslav Gryaznov |  | Sergei Rachmaninoff | Vyacheslav Gryaznov |  | applied | 1 |  |
| 27 | Johann Sebastian Bach / Franz Liszt | Var. on BACH | Franz Liszt |  | on the name BACH | applied | 1 |  |
| 28 | Johann Sebastian Bach / Franz Liszt | Prelude and Fugue in A Minor, S.462/1 | Johann Sebastian Bach | Franz Liszt |  | applied | 2 |  |
| 29 | Sergei Rachmaninoff / György Cziffra |  | Nikolai Rimsky-Korsakov | György Cziffra | MAESTRO label likely wrong: Flight of the Bumblebee is by Rimsky-Korsakov; this is Cziffra's own transcription | applied | 1 | composer_not_in_string：composer_main 不是字符串里的两个人名之一，照常去 MB 匹配 |

### 0A.3 MAESTRO 覆盖率

- 修订前：1,222/1,276 (95.77%)（高置信度 1,222/1,276 (95.77%)）。
- 修订后：1,276/1,276 (100.00%)（高置信度 1,276/1,276 (100.00%)）。
- 没有缺的行。


set_roles 指定的 composer_main 在 MB 里的匹配（这些人名的匹配本来就有，这里列出来方便你核对）：

| composer_main | 由 set_roles 得到的行数 | 来自的字符串 | mb_name | MB 生卒 | method | composer 作品数 |
|---|---|---|---|---|---|---|
| Franz Schubert | 11 | Franz Schubert / Franz Liszt；Franz Schubert / Leopold Godowsky | Franz Schubert | 1797-1828 | name | 2822 |
| Johann Sebastian Bach | 10 | Johann Sebastian Bach / Egon Petri；Johann Sebastian Bach / Ferruccio Busoni；Johann Sebastian Bach / Franz Liszt；Johann Sebastian Bach / Myra Hess | Johann Sebastian Bach | 1685-1750 | name | 7934 |
| Pyotr Ilyich Tchaikovsky | 8 | Pyotr Ilyich Tchaikovsky / Mikhail Pletnev；Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | Пётр Ильич Чайковский | 1840-1893 | alias | 1689 |
| Franz Liszt | 4 | Franz Liszt / Vladimir Horowitz；Giuseppe Verdi / Franz Liszt；Johann Sebastian Bach / Franz Liszt | Franz Liszt | 1811-1886 | name | 1733 |
| Felix Mendelssohn | 3 | Felix Mendelssohn / Sergei Rachmaninoff | Felix Mendelssohn | 1809-1847 | name | 1431 |
| Nikolai Rimsky-Korsakov | 2 | Nikolai Rimsky-Korsakov / Sergei Rachmaninoff；Sergei Rachmaninoff / György Cziffra | Николай Андреевич Римский‐Корсаков | 1844-1908 | alias | 477 |
| Mikhail Glinka | 2 | Mikhail Glinka / Mily Balakirev | Михаил Иванович Глинка | 1804-1857 | alias | 191 |
| Richard Wagner | 2 | Richard Wagner / Franz Liszt | Richard Wagner | 1813-1883 | name | 663 |
| Charles Gounod | 1 | Charles Gounod / Franz Liszt | Charles Gounod | 1818-1893 | name | 648 |
| Camille Saint-Saëns | 1 | Franz Liszt / Camille Saint-Saëns | Camille Saint‐Saëns | 1835-1921 | name | 1056 |
| Alfred Grünfeld | 1 | Johann Strauss / Alfred Grünfeld | Alfred Grünfeld | 1852-1924 | name | 10 |
| Fritz Kreisler | 1 | Fritz Kreisler / Sergei Rachmaninoff | Fritz Kreisler | 1875-1962 | name | 99 |
| Georges Bizet | 1 | Georges Bizet / Moritz Moszkowski | Georges Bizet | 1838-1875 | name | 826 |
| Isaac Albéniz | 1 | Isaac Albéniz / Leopold Godowsky | Isaac Albéniz | 1860-1909 | name | 395 |
| Ferruccio Busoni | 1 | Georges Bizet / Ferruccio Busoni | Ferruccio Busoni | 1866-1924 | name | 507 |
| Niccolò Paganini | 1 | Niccolò Paganini / Franz Liszt | Niccolò Paganini | 1782-1840 | name | 1189 |
| Robert Schumann | 1 | Robert Schumann / Franz Liszt | Robert Schumann | 1810-1856 | name | 1799 |
| Sergei Rachmaninoff | 1 | Sergei Rachmaninoff / Vyacheslav Gryaznov | Сергей Васильевич Рахманинов | 1873-1943 | alias | 895 |
| Vladimir Horowitz | 1 | Georges Bizet / Vladimir Horowitz | Vladimir Horowitz | 1903-1989 | name | 2 |
| Wolfgang Amadeus Mozart | 1 | Johann Christian Fischer / Wolfgang Amadeus Mozart | Wolfgang Amadeus Mozart | 1756-1791 | name | 5234 |

### 0A.4 复核队列变化（进队列的 key 数）

| category | 修订前 | 修订后 |
|---|---|---|
| ambiguous_unresolved | 12 | 12 |
| year_conflict | 9 | 9 |
| alias_unverified | 9 | 9 |
| ambiguous_picked | 6 | 6 |
| no_dates_name_match | 52 | 52 |
| name_mismatch_candidate | 11 | 11 |
| artist_without_works | 254 | 254 |
| maestro_composite | 27 | 0 |

合计：修订前 380 个 key，修订后 353 个 key。

## 0B. 第一次修订（你确认 1d 之后）：改了什么，数字怎么变

改动只有两处，其余规则不变：

1. alias 的核实改为"实际比对过且一致"才算 verified：来源有年份、MB 至少有一个年份、所有能比对的年份都不冲突。GiantMIDI 比生年和卒年，每一对相差不超过 10 年算一致（第二次修订已收紧为不超过 1 年，见 0A）；IMSLP 要求该作曲家每一个 src_year_first 都落在 [MB 生年 + 5, MB 卒年 + 10] 之间，MB 缺哪一端就不看那一端。来源没有年份或 MB 没有年份，都算无法比对，保持 alias_unverified。
2. 复核队列新增 suggested_roles 列，只给 MAESTRO 的 27 个 " / " 字符串，依据写在 note 列；只作建议，没有应用，decision 仍为空。

"修订前" = V1/out_stage1d/ 里备份的 1d 结果，"修订后" = V1/out_stage1d_r2/（第一次修订完成时的备份，第二次修订之前）。

### 0B.1 alias 命中：verified 与 unverified 的数量

| 来源 | alias 命中 key | 修订前 verified | 修订前 unverified | 修订后 verified | 修订后 unverified |
|---|---|---|---|---|---|
| IMSLP | 48 | 27 个 / 93 行 | 21 个 / 122 行 | 24 个 / 115 行 | 24 个 / 100 行 |
| GiantMIDI | 154 | 97 个 / 569 行 | 57 个 / 357 行 | 48 个 / 405 行 | 106 个 / 521 行 |

按 alias_check 细分（key 数）：

| alias_check | IMSLP 修订前 | IMSLP 修订后 | GiantMIDI 修订前 | GiantMIDI 修订后 |
|---|---|---|---|---|
| （修订前）MB 生卒年不全 | 21 | 0 | 53 | 0 |
| （修订前）MB 生卒年齐全，来源没有年份可比 | 7 | 0 | 49 | 0 |
| （修订前）MB 生卒年齐全，比对过不冲突 | 20 | 0 | 48 | 0 |
| （修订前）与来源年份冲突 | 0 | 0 | 4 | 0 |
| MB 没有任何生卒年 | 0 | 9 | 0 | 33 |
| 来源没有年份 | 0 | 13 | 0 | 68 |
| 比对后不一致 | 0 | 2 | 0 | 5 |
| verified：来源和 MB 的年份实际比对过且一致 | 0 | 24 | 0 | 48 |

### 0B.2 核实状态发生变化的 alias：62 个（verified → unverified 57 个，unverified → verified 5 个）

| 来源 | 修订前 → 修订后 | 个数 |
|---|---|---|
| GiantMIDI | （修订前）MB 生卒年不全 → verified：来源和 MB 的年份实际比对过且一致 | 1 |
| GiantMIDI | （修订前）MB 生卒年齐全，比对过不冲突 → 比对后不一致 | 1 |
| GiantMIDI | （修订前）MB 生卒年齐全，来源没有年份可比 → 来源没有年份 | 49 |
| IMSLP | （修订前）MB 生卒年不全 → verified：来源和 MB 的年份实际比对过且一致 | 4 |
| IMSLP | （修订前）MB 生卒年齐全，来源没有年份可比 → 来源没有年份 | 7 |

逐个列出（按行数降序）：

| 来源 | source_key | n_rows | mb_name | MB 生卒 | 来源年份 | 修订前 | 修订后 |
|---|---|---|---|---|---|---|---|
| GiantMIDI | Desormes, Louis César | 31 | Louis-César Desormes | 1840-1898 | - | alias | alias_unverified |
| GiantMIDI | Nava, Antonio Maria | 24 | Antonio Nava | 1775-1828 | - | alias | alias_unverified |
| IMSLP | Pearson, Kevin | 14 | Kev Pearson | 1988- | 2012-2013 | alias_unverified | alias |
| IMSLP | Hatzimichelakis, George | 14 | Γιώργος Χατζημιχελάκης | 1959- | 2008-2026 | alias_unverified | alias |
| GiantMIDI | Miles, C. Austin | 10 | Charles Austin Miles | 1868-1946 | - | alias | alias_unverified |
| GiantMIDI | Nelson, Edward G. | 7 | Ed Nelson | 1885-1969 | - | alias | alias_unverified |
| GiantMIDI | Krein, Yulian | 6 | Юлиан Крейн | 1913-1996 | - | alias | alias_unverified |
| GiantMIDI | Carnicer, Ramón | 6 | Ramón Carnicer i Batlle | 1789-1855 | - | alias | alias_unverified |
| GiantMIDI | Fearis, John Sylvester | 6 | John Fearis | 1867-1932 | - | alias | alias_unverified |
| GiantMIDI | Moorehead, John | 6 | John Moorhead | 1760-1804 | - | alias | alias_unverified |
| GiantMIDI | Santos, J. | 5 | Jaime Santos | 1909-1982 | - | alias | alias_unverified |
| GiantMIDI | Espen, Theodor | 5 | Carl Gänschals | 1847-1906 | - | alias | alias_unverified |
| GiantMIDI | Clark, Kenneth S. | 4 | Kenny Clarke | 1914-1985 | - | alias | alias_unverified |
| GiantMIDI | Shvedov, Konstantin | 4 | Константин Николаевич Шведов | 1886-1954 | - | alias | alias_unverified |
| GiantMIDI | Vercolier, Jules Amable | 3 | Jules Vercolier | 1872-1912 | - | alias | alias_unverified |
| IMSLP | Brymn, James Timothy | 3 | James “Tim” Brymn | 1881-1946 | - | alias | alias_unverified |
| GiantMIDI | Ciociano, Michele | 2 | Michele Salvatore Ciociano | 1874-1944 | - | alias | alias_unverified |
| GiantMIDI | Daniele, Giuseppe | 2 | Pino Daniele | 1955-2015 | - | alias | alias_unverified |
| GiantMIDI | Titov, Vasily | 2 | Василий Титов | 1650-1715 | - | alias | alias_unverified |
| GiantMIDI | Tapissier, Johannes | 2 | Jean Tapissier | 1370-1410 | 1370-2017 | alias | alias_unverified |
| GiantMIDI | Pontio, Isabelle | 2 | Madame Miette | 1868-1917 | - | alias | alias_unverified |
| GiantMIDI | Holm, Albert | 2 | Albert Harris | 1911-1974 | - | alias | alias_unverified |
| GiantMIDI | Evans, D. Emlyn | 2 | David Emlyn Evans | 1843-1913 | - | alias | alias_unverified |
| GiantMIDI | French, Percy | 2 | William Percy French | 1854-1920 | - | alias | alias_unverified |
| GiantMIDI | Emerson, Billy | 2 | Billy “The Kid” Emerson | 1925-2023 | - | alias | alias_unverified |
| GiantMIDI | Godfrey, Adolphus Frederick | 2 | Fred Godfrey | 1837-1882 | - | alias | alias_unverified |
| GiantMIDI | Carter, George | 2 | Johnny Bond | 1915-1978 | - | alias | alias_unverified |
| IMSLP | Röllig, Carl Leopold | 2 | Karl Leopold Röllig | -1804 | 1789-1797 | alias_unverified | alias |
| GiantMIDI | Balbulus, Notker | 1 | Notker | 839-912 | - | alias | alias_unverified |
| GiantMIDI | Baker, Henry | 1 | Sir Henry Williams Baker | 1821-1877 | - | alias | alias_unverified |
| GiantMIDI | Hodges, John | 1 | Johnny Hodges | 1907-1970 | - | alias | alias_unverified |
| GiantMIDI | Gersbach, Joseph | 1 | Johann Gersbach | 1787-1830 | - | alias | alias_unverified |
| GiantMIDI | Fulmer, H. J. | 1 | Charles E. Pratt | 1841-1902 | - | alias | alias_unverified |
| GiantMIDI | Boasso, Marcelo | 1 | Príncipe Kalender | 1902-1960 | - | alias | alias_unverified |
| IMSLP | Ossman, Vess | 1 | Vess L. Ossman | 1868-1923 | - | alias | alias_unverified |
| GiantMIDI | Ali-Zadeh, Franghiz | 1 | Firəngiz Əlizadə | 1947- | 1947-2026 | alias_unverified | alias |
| IMSLP | Ayer, Nathaniel Davis | 1 | Nat D. Ayer | 1887-1952 | - | alias | alias_unverified |
| IMSLP | Armstrong, Henry W. | 1 | Henry Armstrong | 1879-1951 | - | alias | alias_unverified |
| IMSLP | De Boer, Eduard | 1 | Alexander Comitas | 1957- | 1982-1982 | alias_unverified | alias |
| IMSLP | Boasso, Marcelo | 1 | Príncipe Kalender | 1902-1960 | - | alias | alias_unverified |
| IMSLP | Moorehead, John | 1 | John Moorhead | 1760-1804 | - | alias | alias_unverified |
| IMSLP | Hunter | 1 | Ivory Joe Hunter | 1914-1974 | - | alias | alias_unverified |
| GiantMIDI | Löti von Kelenföld, Isidor | 1 | Isidor Löti | 1854-1939 | - | alias | alias_unverified |
| GiantMIDI | Huwet, Gregorio | 1 | Gregorio Huet | 1550-1616 | - | alias | alias_unverified |
| GiantMIDI | Howard, Dick | 1 | Richard Howard | 1890-1981 | - | alias | alias_unverified |
| GiantMIDI | Horn, Charles Frank | 1 | C. Frank Horn | 1851-1928 | - | alias | alias_unverified |
| GiantMIDI | Meyer-Eigen, Augustus Guido Maria | 1 | Austin Egen | 1897-1941 | - | alias | alias_unverified |
| GiantMIDI | Massenet, J. | 1 | Jules Massenet | 1842-1912 | - | alias | alias_unverified |
| GiantMIDI | McClintock, Harry K. | 1 | Harry “Haywire Mac” McClintock | 1882-1957 | - | alias | alias_unverified |
| GiantMIDI | Mendelsohn, Jack | 1 | Jimmy Shirl | 1909-1981 | - | alias | alias_unverified |
| GiantMIDI | Mantzaros, Nikolaos | 1 | Νικόλαος Μάντζαρος | 1795-1872 | - | alias | alias_unverified |
| GiantMIDI | King, Charles | 1 | Charles E. King | 1874-1950 | - | alias | alias_unverified |
| GiantMIDI | Kropfgans, Johann | 1 | Johann Kropffgans | 1708-1770 | - | alias | alias_unverified |
| GiantMIDI | Norcombe, Daniel | 1 | Daniel Norcome | 1576-1655 | - | alias | alias_unverified |
| GiantMIDI | Schonberger, John | 1 | John Schoenberger | 1892-1983 | - | alias | alias_unverified |
| GiantMIDI | Schläger, Hans | 1 | Hannes Schlader | 1938-2016 | - | alias | alias_unverified |
| GiantMIDI | Sankey, Ira David | 1 | Ira D. Sankey | 1840-1908 | - | alias | alias_unverified |
| GiantMIDI | Raymond, Eugene | 1 | John Hill Hewitt | 1801-1890 | - | alias | alias_unverified |
| GiantMIDI | Strauss, J. | 1 | Johann Strauss | 1825-1899 | - | alias | alias_unverified |
| GiantMIDI | Sebuh, Kemani | 1 | Sebuh Simonyan | 1828-1894 | - | alias | alias_unverified |
| GiantMIDI | Schwartz, J. | 1 | Josh Schwartz | 1972-2017 | - | alias | alias_unverified |
| GiantMIDI | Tatlıyay, Haydar | 1 | Kemani Haydar Tatlıyay | 1890-1963 | - | alias | alias_unverified |

参考：GiantMIDI 修订后 verified 的 48 个里，所有可比年份都相差不超过 1 年的有 47 个；如果把 GiantMIDI 的"一致"收紧到 1 年以内，verified 会从 48 个降到 47 个。第二次修订已按你的决定收紧到 1 年。

IMSLP 修订后"比对后不一致"的 alias（年份范围对照允许区间）：

| source_key | n_rows | IMSLP 年份范围 | MB 生卒 | 允许区间 | mb_name |
|---|---|---|---|---|---|
| Celina | 1 | 1904-1904 | 1979- | 1984 到 无上限 | Celina Bostic |
| Cummings, Robert | 10 | 1962-1994 | 1965- | 1970 到 无上限 | Rob Zombie |

### 0B.3 覆盖率变化（行加权）

| 来源 | 高置信度 修订前 | 高置信度 修订后 | alias_unverified 修订前 | alias_unverified 修订后 | 合计（高加低，不变） |
|---|---|---|---|---|---|
| IMSLP | 25,883/53,825 (48.09%) | 25,905/53,825 (48.13%) | 122/53,825 (0.23%) | 100/53,825 (0.19%) | 26,069/53,825 (48.43%) |
| MAESTRO | 1,222/1,276 (95.77%) | 1,222/1,276 (95.77%) | 0/1,276 (0.00%) | 0/1,276 (0.00%) | 1,222/1,276 (95.77%) |
| GiantMIDI | 125,703/212,614 (59.12%) | 125,539/212,614 (59.05%) | 357/212,614 (0.17%) | 521/212,614 (0.25%) | 126,197/212,614 (59.35%) |

### 0B.4 复核队列变化（进队列的 key 数，n_rows >= 10 加例外）

| category | 修订前 | 修订后 |
|---|---|---|
| ambiguous_unresolved | 12 | 12 |
| year_conflict | 9 | 9 |
| alias_unverified | 8 | 9 |
| ambiguous_picked | 6 | 6 |
| no_dates_name_match | 52 | 52 |
| name_mismatch_candidate | 11 | 11 |
| artist_without_works | 254 | 254 |
| maestro_composite | 27 | 27 |

合计：修订前 379 个 key，修订后 380 个 key。

### 0B.5 MAESTRO 27 个 " / " 字符串的 suggested_roles：有建议 10 个，不同标题互相矛盾 1 个，无法判断 16 个

规则：标题里的编号归谁（S.、R. 属于 Liszt，BV 属于 Busoni，这两人的目录收了他们自己做的改编，所以出现就说明这一版是他们做的；BWV、K.、D. 等属于原作者的目录，出现就说明素材是那个人的；Op. 无法判断归属，不用）；人名在标题里的位置（by / after / from / on / 's 表示素材来源，"X edition" 表示 X 做的版本）；有 Variations / Fantasia / Paraphrase / super 类词时，按基于别人主题的新作品处理，建议 composer_main 是做这一版的人、arranger 空，主题来源写进 note；否则按改编处理（原作者是 composer_main，另一个是 arranger）。方向判断不出来的留空。

你提供的两个已知反例，规则给出的建议与你的结论一致：Franz Liszt / Camille Saint-Saëns → composer_main=Camille Saint-Saëns, arranger=Franz Liszt；Johann Christian Fischer / Wolfgang Amadeus Mozart → composer_main=Wolfgang Amadeus Mozart, arranger 空。

| canonical_composer | 行数 | suggested_roles | note（依据） |
|---|---|---|---|
| Charles Gounod / Franz Liszt | 1 | （空） | 无法判断，留空。《Faust Waltz》：没有编号、人名或关键词可用 |
| Felix Mendelssohn / Sergei Rachmaninoff | 3 | composer_main=Felix Mendelssohn; arranger=Sergei Rachmaninoff | 依据：《Scherzo》：没有编号、人名或关键词可用 \| 《Scherzo from A Midsummer Night's Dream》：没有编号、人名或关键词可用 \| 《Scherzo from Mendelssohn's "Midsummer Night's Dream"》：标题里 Felix Mendelssohn 作为素材来源出现（by / after / from / on / 's）。只作建议，未自动应用 |
| Franz Liszt / Camille Saint-Saëns | 1 | composer_main=Camille Saint-Saëns; arranger=Franz Liszt | 依据：《Danse Macabre S555/R240》：含 S. 编号（属于 Franz Liszt，说明这一版是他做的）；含 R. 编号（属于 Franz Liszt，说明这一版是他做的）。只作建议，未自动应用 |
| Franz Liszt / Vladimir Horowitz | 2 | composer_main=Franz Liszt; arranger=Vladimir Horowitz | 依据：《Hungarian Rhapsody No. 15 (Horowitz edition)》：标题写着 Vladimir Horowitz 的版本或改编 \| 《Hungarian Rhapsody No. 2 (Horowitz Edition)》：标题写着 Vladimir Horowitz 的版本或改编。只作建议，未自动应用 |
| Franz Schubert / Franz Liszt | 10 | composer_main=Franz Schubert; arranger=Franz Liszt | 依据：《Der Mueller und der Bach》：没有编号、人名或关键词可用 \| 《Die Forelle》：没有编号、人名或关键词可用 \| 《Fruelingsglaube, Die Junge Nonne》：没有编号、人名或关键词可用 \| 《Gretchen am Spinnrade》：没有编号、人名或关键词可用 \| 《Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig》：有 Transcription / arr. 类词 \| 《Staendchen from Schwannengesang, R245/7》：含 R. 编号（属于 Franz Liszt，说明这一版是他做的） \| 《Standchen, S. 558, NO. 9, "Horch, horch! Die Lerch"》：含 S. 编号（属于 Franz Liszt，说明这一版是他做的）。只作建议，未自动应用 |
| Franz Schubert / Leopold Godowsky | 1 | （空） | 无法判断，留空。《Moment Musical Op. 94 No. 3 in F-sharp Minor》：没有编号、人名或关键词可用 |
| Fritz Kreisler / Sergei Rachmaninoff | 1 | （空） | 无法判断，留空。《Liebesfreud》：没有编号、人名或关键词可用 |
| Georges Bizet / Ferruccio Busoni | 1 | composer_main=Ferruccio Busoni; arranger= | 依据：《Sonatina No. 6, BV284 “Fantasia da Camera super Carmen”》：含 BV 编号（属于 Ferruccio Busoni，说明这一版是他做的）；有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理。主题来自 Georges Bizet，不算 arranger。只作建议，未自动应用 |
| Georges Bizet / Moritz Moszkowski | 1 | composer_main=Georges Bizet; arranger=Moritz Moszkowski | 依据：《Chanson Boheme de l'Opera "Carmen" by Georges Bizet》：标题里 Georges Bizet 作为素材来源出现（by / after / from / on / 's）。只作建议，未自动应用 |
| Georges Bizet / Vladimir Horowitz | 1 | （空） | 无法判断，留空。《Carmen Variations》：有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理 |
| Giuseppe Verdi / Franz Liszt | 1 | （空） | 无法判断，留空。《Rigoletto Parap.》：有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理 |
| Isaac Albéniz / Leopold Godowsky | 1 | （空） | 无法判断，留空。《Tango》：没有编号、人名或关键词可用 |
| Johann Christian Fischer / Wolfgang Amadeus Mozart | 1 | composer_main=Wolfgang Amadeus Mozart; arranger= | 依据：《12 Variations on a Theme from a Menuet by Fischer》：标题里 Johann Christian Fischer 作为素材来源出现（by / after / from / on / 's）；有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理。主题来自 Johann Christian Fischer，不算 arranger。只作建议，未自动应用 |
| Johann Sebastian Bach / Egon Petri | 2 | composer_main=Johann Sebastian Bach; arranger=Egon Petri | 依据：《"Sheep May Safely Graze"》：没有编号、人名或关键词可用 \| 《Sheep May Safely Graze, from Bach's Birthday Cantata》：标题里 Johann Sebastian Bach 作为素材来源出现（by / after / from / on / 's）。只作建议，未自动应用 |
| Johann Sebastian Bach / Ferruccio Busoni | 5 | composer_main=Johann Sebastian Bach; arranger=Ferruccio Busoni | 依据：《"Wachet  auf, ruft uns die Stimme' BWV 645》：含 BWV 编号（属于 Johann Sebastian Bach，说明素材是他的作品） \| 《Chaconne BWV1004》：含 BWV 编号（属于 Johann Sebastian Bach，说明素材是他的作品） \| 《Chaconne in D Minor》：没有编号、人名或关键词可用 \| 《Chaconne in D Minor, BWV 1004》：含 BWV 编号（属于 Johann Sebastian Bach，说明素材是他的作品） \| 《Toccata in DMin.》：没有编号、人名或关键词可用。只作建议，未自动应用 |
| Johann Sebastian Bach / Franz Liszt | 3 | （空） | 不同标题给出不同建议（composer_main=Franz Liszt, arranger=；composer_main=Johann Sebastian Bach, arranger=Franz Liszt），set_roles 只能按整个字符串指定，可能需要按行处理。依据：《Prelude and Fugue in A Minor, S.462/1》：含 S. 编号（属于 Franz Liszt，说明这一版是他做的） \| 《Var. on BACH》：标题里 Johann Sebastian Bach 作为素材来源出现（by / after / from / on / 's）；有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理 |
| Johann Sebastian Bach / Myra Hess | 1 | composer_main=Johann Sebastian Bach; arranger=Myra Hess | 依据：《Jesu, Joy of Man’s Desiring, BWV 147》：含 BWV 编号（属于 Johann Sebastian Bach，说明素材是他的作品）。只作建议，未自动应用 |
| Johann Strauss / Alfred Grünfeld | 1 | （空） | 无法判断，留空。《Soiree de Vienne, Op. 56 (Concert Paraphrase on the overture from Die Fledermaus)》：有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理 |
| Mikhail Glinka / Mily Balakirev | 2 | （空） | 无法判断，留空。《Lark》：没有编号、人名或关键词可用 |
| Niccolò Paganini / Franz Liszt | 1 | （空） | 无法判断，留空。《Etude No. 6 in A Minor》：没有编号、人名或关键词可用 |
| Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | 1 | （空） | 无法判断，留空。《The Flight of the Bunble-Bee》：没有编号、人名或关键词可用 |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | 6 | （空） | 无法判断，留空。《Andante Maestoso from "Nutcracker Suite"》：没有编号、人名或关键词可用 \| 《Concert Suite from the Ballet Nutcracker》：没有编号、人名或关键词可用 \| 《Concert Suite from the Nutcracker》：没有编号、人名或关键词可用 \| 《Intermezzo from "Nutcracker Suite"》：没有编号、人名或关键词可用 \| 《March from "Nutcracker Suite》：没有编号、人名或关键词可用 \| 《Nutcracker Suite》：没有编号、人名或关键词可用 |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | 2 | （空） | 无法判断，留空。《Lullaby》：没有编号、人名或关键词可用 \| 《Lullaby Op. 16, No. 1》：没有编号、人名或关键词可用 |
| Richard Wagner / Franz Liszt | 2 | （空） | 无法判断，留空。《IsoldasLiebestod》：没有编号、人名或关键词可用 \| 《Isolde's Liebestod》：没有编号、人名或关键词可用 |
| Robert Schumann / Franz Liszt | 1 | （空） | 无法判断，留空。《Widmung》：没有编号、人名或关键词可用 |
| Sergei Rachmaninoff / György Cziffra | 1 | （空） | 无法判断，留空。《Flight of B.B.》：没有编号、人名或关键词可用 |
| Sergei Rachmaninoff / Vyacheslav Gryaznov | 1 | （空） | 无法判断，留空。《Italian Polka》：没有编号、人名或关键词可用 |

## 1. 本轮规则，以及我在你的规则之外做的解释

规则（全部在 stage1_composer_alignment.py 里，参数在文件开头）：

- **平手规则**（取代"选作品数最多"）：某一步匹配出多个候选时，若所有候选的 MB 生卒年完全相同，视为同一人的重复条目，按"composer 作品数多者优先，再 mb_artist_id 小者"确定性选择，method 保持 *_ambiguous，其余候选的 gid 写进 alt_mb_gids；否则 method = ambiguous_unresolved，mb_ 列留空，全部候选的 gid 写进 alt_mb_gids，并进复核队列。
- **Johann Strauss 例外**（MAESTRO）：保持 1c 的选择（作品数最多的 1825-1899），脚本断言这个人的生卒年必须是 1825-1899，否则停止运行；同时进复核队列（ambiguous_picked）。
- **alias 降级**（只对 IMSLP 和 GiantMIDI）：alias 命中默认是 alias_unverified，confidence = low，usable_for_corpus = no，mb_ 列保留；只有来源和 MB 的年份实际比对过且一致时才保持 alias（修订后的定义见第 0 节）。MAESTRO 的 alias 不变。
- **年份冲突只标记**：非 URL 匹配（sort_name、name、alias 及其 *_ambiguous）才检查，imslp_url 和 imslp_url_ambiguous 不受影响。GiantMIDI：来源与 MB 的生年、卒年都相差超过 10 年；IMSLP：src_year_first < mb_birth_year + 5 的行占该作曲家有年份行的 30% 以上。命中的 method 加后缀 _year_conflict。
- **confidence 与 usable_for_corpus**：high = 正常命中；low = alias_unverified 或 *_year_conflict；manual = overrides 决定；没有 mb_gid 的为空。usable_for_corpus = no 的只有 alias_unverified 和没有 mb_gid 的；year_conflict 只标记不拒绝，所以仍是 yes。
- **overrides**：每次运行读取 overrides/composer_overrides.csv（只读，脚本从不写它），优先于所有自动规则。每条记录的处理结果写在 out/composer_overrides_log.csv。地图里新增 auto_method、auto_mb_gid 两列保存自动规则的原结果，override_decision、override_note 记录人工决定。
- **MAESTRO 的 " / "**：不再默认第一项是原作曲家。没有 set_roles 的组合字符串，method = roles_unresolved，这些行暂时没有作曲家；两边的人名仍分别在 MB 里匹配（见 maestro_composite_review.csv）。
- **mb_name_latin**：en 主别名 → mb_name（若已是拉丁字母）→ 其他 locale 的拉丁别名（主别名优先）→ sort_name 翻转。来源记在 mb_name_latin_source。

**实现时的解释（你已确认，2 和 3 按你的决定改了规则）：**

1. 候选生卒年**都为空**时，按"不同的人"处理（ambiguous_unresolved），清单在第 7 节。已确认。
2. 和 3. alias 的核实改为"实际比对过且一致"，见第 0 节。年份冲突的"相差 10 年以上"按 > 10 实现。
4. 复核队列"只收 n_rows >= 10"与你点名的例子冲突（Albero, Sebastián 只有 1 行、Rouget de Lisle 7 行）。我让三类不受行数限制：候选作品数 >= 10 的 name_mismatch_candidate（共 11 个）、MAESTRO 的 27 个组合字符串、Johann Strauss。其余类别按 >= 10 筛。已确认。
5. 一个 key 可能同时属于多个类别（例如 alias_unverified 又有年份冲突）。队列里每个 key 只出现在一个主类别下，按 ambiguous_unresolved > year_conflict > alias_unverified > ambiguous_picked > no_dates_name_match > name_mismatch_candidate > artist_without_works 的优先级取，其余写在 other_flags 列。
6. no_dates_name_match = 非 URL 匹配（sort_name、name、alias）命中、且 MB 生卒年都为空。比 1c 的口径（只算 name、alias、*_ambiguous）多算了 sort_name，因为 sort_name 也是名字匹配。按匹配步骤（三个来源合计）：alias 42 个（241 行），name 27 个（102 行），sort_name 496 个（2,384 行）。其中 alias 的这些都已经是 alias_unverified，在队列里归到 alias_unverified 类别下；已确认保持现状。
7. MAESTRO 组合字符串在队列里的类别名叫 maestro_composite（你的类别清单里没有对应项，这是我加的）。
8. 队列文件是普通表格，没有在文件顶部插入汇总行（插入非表格行会让 Excel 和 pandas 读错列），各类别总数在本文第 4 节，也写在 out/composer_review_queue_counts.csv。

## 2. 覆盖率（行加权，排除项不计入分母）

| 来源 | 重跑前 1c（有 mb_gid） | 1d 高置信度 | 1d 低：alias_unverified | 1d 低：只有 year_conflict | 1d 合计（高加低） |
|---|---|---|---|---|---|
| IMSLP | 2,954 个；26,130/53,825 (48.55%) | 2,894 个；25,905/53,825 (48.13%) | 24 个；100/53,825 (0.19%) | 12 个；64/53,825 (0.12%) | 2,930 个；26,069/53,825 (48.43%) |
| MAESTRO | 43 个；1,276/1,276 (100.00%) | 44 个；1,276/1,276 (100.00%) | 0 个；0/1,276 (0.00%) | 0 个；0/1,276 (0.00%) | 44 个；1,276/1,276 (100.00%) |
| GiantMIDI | 8,070 个；126,710/212,614 (59.60%) | 7,861 个；125,537/212,614 (59.04%) | 107 个；523/212,614 (0.25%) | 17 个；137/212,614 (0.06%) | 7,985 个；126,197/212,614 (59.35%) |

说明：
- 1c 没有置信度区分，"重跑前"一列就是 1c 的全部命中。
- MAESTRO 下降是因为 0 个含 " / " 的字符串（0 行）在你用 set_roles 指定之前没有作曲家（roles_unresolved）。这些字符串两边的人名在 MB 里都已分别匹配，见第 10 节。
- IMSLP 和 GiantMIDI 下降主要来自新平手规则：候选不是同一人的 ambiguous 不再自动选，见第 6、7 节。

## 3. method 数量（key 数）

### IMSLP

| method | 1c | 1d |
|---|---|---|
| alias | 48 | 24 |
| alias_unverified | 0 | 22 |
| alias_unverified_year_conflict | 0 | 2 |
| ambiguous_unresolved | 0 | 24 |
| excluded_non_person | 7 | 7 |
| imslp_url | 2272 | 2272 |
| imslp_url_ambiguous | 7 | 7 |
| name | 33 | 32 |
| name_ambiguous | 1 | 0 |
| name_year_conflict | 0 | 1 |
| sort_name | 570 | 559 |
| sort_name_ambiguous | 23 | 0 |
| sort_name_year_conflict | 0 | 11 |
| unmatched | 7531 | 7531 |

### MAESTRO

| method | 1c | 1d |
|---|---|---|
| alias | 10 | 10 |
| name | 32 | 34 |
| name_ambiguous | 1 | 0 |

### GiantMIDI

| method | 1c | 1d |
|---|---|---|
| alias | 154 | 47 |
| alias_ambiguous | 2 | 0 |
| alias_unverified | 0 | 103 |
| alias_unverified_year_conflict | 0 | 4 |
| ambiguous_unresolved | 0 | 85 |
| excluded_non_person | 41 | 41 |
| imslp_url | 5908 | 5908 |
| imslp_url_ambiguous | 24 | 19 |
| name | 86 | 86 |
| sort_name | 1818 | 1801 |
| sort_name_ambiguous | 78 | 0 |
| sort_name_year_conflict | 0 | 17 |
| unmatched | 19316 | 19316 |

## 4. 复核队列（out/composer_review_queue.csv）

队列共 353 个 key、406 行（一个候选一行，同一个 key 的候选排在一起，按 n_rows 降序）。其中 5 个 key 同时有其他标记（other_flags 列）。

| category | 进队列 key | 进队列行数（来源行） | 全部 key（不限行数） | 全部来源行数 | 各来源 进队列/全部 key |
|---|---|---|---|---|---|
| ambiguous_unresolved | 12 | 373 | 109 | 574 | GiantMIDI 10/85；IMSLP 2/24 |
| year_conflict | 9 | 166 | 35 | 229 | GiantMIDI 7/21；IMSLP 2/14 |
| alias_unverified | 9 | 366 | 125 | 595 | GiantMIDI 8/103；IMSLP 1/22 |
| ambiguous_picked | 6 | 99 | 27 | 183 | GiantMIDI 5/19；IMSLP 0/7；MAESTRO 1/1 |
| no_dates_name_match | 52 | 1,472 | 523 | 2,486 | GiantMIDI 44/396；IMSLP 8/127 |
| name_mismatch_candidate | 11 | 60 | 11 | 60 | GiantMIDI 8/8；IMSLP 3/3 |
| artist_without_works | 254 | 7,268 | 2,592 | 12,521 | GiantMIDI 206/2003；IMSLP 48/588；MAESTRO 0/1 |

怎么用：队列文件每次运行都会被覆盖，**不要直接在队列文件里填决定**。请把决定写进 overrides/composer_overrides.csv（列：source、source_key、decision、mb_gid、composer_main、arranger、note），队列里的 chosen_mb_gid 对应 overrides 的 mb_gid。decision 的含义：

- accept：接受自动结果。建议同时填 mb_gid，若下次运行自动结果变了，这条不会被应用，会在日志里说明。
- reject：拒绝，mb_ 列清空。
- use_gid：指定 MB artist，mb_gid 必填，必须在 MB 里存在。
- set_roles：只用于 MAESTRO 含 " / " 的字符串，source_key 填整个字符串，composer_main 必填，arranger 可空。

文件请用 Excel 另存为"CSV UTF-8（逗号分隔）"，否则带音符的名字会乱码，脚本会停下来提示。

## 5. overrides 应用情况

- 文件：overrides/composer_overrides.csv，存在。1d 时由我新建（只有表头）；第二次修订时按你的授权写入了 MAESTRO 的 set_roles，见第 0A 节。
- 本次运行：读到 28 条记录，应用 28 条，未应用 0 条（明细：out/composer_overrides_log.csv）。

机制测试（证据文件：out/stage1d_overrides_test_input.csv 和 out/stage1d_overrides_test_log.csv）：用 15 条测试记录跑了一次完整的阶段 1，输出写在临时目录，没有碰 out/ 的正式结果。应用 5 条，拒绝 10 条，与预期一致：

| 行 | source | source_key | decision | 结果 | 原因 |
|---|---|---|---|---|---|
| 2 | IMSLP | Alexander, Robert | accept | applied |  |
| 3 | GiantMIDI | Alexander, Robert | reject | applied |  |
| 4 | IMSLP | Mackintosh, Robert | use_gid | applied |  |
| 5 | MAESTRO | Franz Liszt / Camille Saint-Saëns | set_roles | applied |  |
| 6 | maestro | Johann Christian Fischer / Wolfgang Amadeus Mozart | set_roles | applied |  |
| 7 | Foo | Bach, Johann Sebastian | accept | not_applied | source 无法识别：'Foo'（可用 IMSLP、MAESTRO、GiantMIDI） |
| 8 | IMSLP | Bach, Johann Sebastian | maybe | not_applied | decision 无法识别：'maybe'（可用 accept、reject、use_gid、set_roles） |
| 9 | IMSLP | Liszt, Franz | use_gid | not_applied | 同一 source 和 source_key 有多条记录，全部不应用 |
| 10 | IMSLP | Chopin, Frédéric | accept | not_applied | mb_gid 11111111-1111-1111-1111-111111111111 与当前自动结果 09ff1fe8-d61c-4b98-bb82-18487c74d7b7 不一致（自动结果可能已变化），未应用 |
| 11 | GiantMIDI | Chopin, Frédéric | reject | not_applied | 同一 source 和 source_key 有多条记录，全部不应用 |
| 12 | GiantMIDI | Chopin, Frédéric | accept | not_applied | 同一 source 和 source_key 有多条记录，全部不应用 |
| 13 | IMSLP | Liszt, Franz | set_roles | not_applied | 同一 source 和 source_key 有多条记录，全部不应用 |
| 14 | IMSLP | Roberts, John | accept | not_applied | 自动结果没有选出 artist（method=ambiguous_unresolved），accept 无对象；请改用 use_gid |
| 15 | MAESTRO | Johann Sebastian Bach / Ferruccio Busoni | accept | not_applied | 含 ' / ' 的字符串只接受 set_roles；对其中某个人名的决定请用那个人名作 source_key |
| 16 | IMSLP | Nonexistent, Person | reject | not_applied | 在该来源里找不到这个 source_key |

测试文件里第 9 行和第 13 行用了同一个 key，被"重复记录"规则一起拦下，所以"gid 不存在"和"set_roles 用在非 MAESTRO"两种情况另外直接调用函数测过：分别得到"MB 里找不到 gid"和"set_roles 只用于 MAESTRO 里含 ' / ' 的字符串"，都没有应用。

## 6. 重跑前后变化清单（1c → 1d）

逐个 key 比较 V1/out_stage1c/ 的旧 map 和 out/ 的新 map（只看 method 和 mb_gid）。有变化的 key 共 278 个，全部写在 out/composer_changes_1d.csv，格式同 1c，末尾多一列 change_reason（自动生成的原因）。

| 来源 | 新增命中 | 丢失命中 | mb_gid 变化 | method 变但 gid 不变 | 仍未命中、method 变化（含新 key） |
|---|---|---|---|---|---|
| IMSLP | 0 个 / 0 行 | 24 个 / 61 行 | 0 | 36 | 0 |
| MAESTRO | 4 个 / 4 行 | 3 个 / 3 行 | 0 | 0 | 0 |
| GiantMIDI | 0 个 / 0 行 | 85 个 / 513 行 | 2 | 124 | 0 |

**没有自动解释的变化：0 个。**

### 6.1 丢失命中：112 个、577 行（预期内，原因如下，逐个见 6.1.1）

丢失命中不是 0，原因全部来自本轮你定下的两条规则：候选不是同一人的 ambiguous 不再自动选；MAESTRO 不再默认第一项是原作曲家。

| 来源 | 原因 | key 数 | 行数 |
|---|---|---|---|
| GiantMIDI | 新平手规则 | 85 | 513 |
| IMSLP | 新平手规则 | 24 | 61 |
| MAESTRO | 该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现；你用 set_roles 把这些行的 composer_main 指定为别人 | 3 | 3 |

#### 6.1.1 丢失命中逐个列出（按来源、行数降序）

| 来源 | source_key | n_rows | old_method | new_method | old_mb_gid | 原因 |
|---|---|---|---|---|---|---|
| GiantMIDI | Peters, Rob | 200 | sort_name_ambiguous | ambiguous_unresolved | 0c51e9d3 | 新平手规则：2 个候选不是同一人（生卒年 - / 1948-2013），留空待人工 |
| GiantMIDI | Moore, Robert | 29 | sort_name_ambiguous | ambiguous_unresolved | 762e4844 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Andrews, Mark | 25 | sort_name_ambiguous | ambiguous_unresolved | d94d50aa | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Goublier, Gustave | 19 | sort_name_ambiguous | ambiguous_unresolved | a9585a9b | 新平手规则：2 个候选不是同一人（生卒年 - / 1856-1926），留空待人工 |
| GiantMIDI | Coleman, Charles | 13 | sort_name_ambiguous | ambiguous_unresolved | 5834bb10 | 新平手规则：3 个候选不是同一人（生卒年 - / 1605-1664 / 1968-），留空待人工 |
| GiantMIDI | Head, Michael | 12 | sort_name_ambiguous | ambiguous_unresolved | 75ced646 | 新平手规则：2 个候选不是同一人（生卒年 1900-1976 / 1961-），留空待人工 |
| GiantMIDI | McHugh, Jimmy | 12 | sort_name_ambiguous | ambiguous_unresolved | c414371b | 新平手规则：2 个候选不是同一人（生卒年 1894-1969 / 1930-1999），留空待人工 |
| GiantMIDI | Wood, David | 12 | sort_name_ambiguous | ambiguous_unresolved | f27405a7 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Ross, John | 11 | sort_name_ambiguous | ambiguous_unresolved | 8d885025 | 新平手规则：3 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Smith, Carl | 11 | sort_name_ambiguous | ambiguous_unresolved | 726186ed | 新平手规则：2 个候选不是同一人（生卒年 - / 1927-2010），留空待人工 |
| GiantMIDI | Evans, George | 9 | sort_name_ambiguous | ambiguous_unresolved | c77e62ff | 新平手规则：3 个候选不是同一人（生卒年 - / 1870-1915 / 1915-1993），留空待人工 |
| GiantMIDI | Lindner, August | 7 | imslp_url_ambiguous | ambiguous_unresolved | dc6a9d9b | 新平手规则：2 个候选不是同一人（生卒年 1820-1878 / 1870-1959），留空待人工 |
| GiantMIDI | Jacobs, Paul | 6 | sort_name_ambiguous | ambiguous_unresolved | 14abc84c | 新平手规则：3 个候选不是同一人（生卒年 - / 1950-），留空待人工 |
| GiantMIDI | King, Robert | 6 | sort_name_ambiguous | ambiguous_unresolved | 9878e26c | 新平手规则：2 个候选不是同一人（生卒年 - / 1862-1932），留空待人工 |
| GiantMIDI | Linley, Thomas | 6 | imslp_url_ambiguous | ambiguous_unresolved | 6a2e17c0 | 新平手规则：2 个候选不是同一人（生卒年 1733-1795 / 1756-1778），留空待人工 |
| GiantMIDI | Miller, Steve | 6 | sort_name_ambiguous | ambiguous_unresolved | a54d9cd2 | 新平手规则：2 个候选不是同一人（生卒年 - / 1943-），留空待人工 |
| GiantMIDI | Silvers, Louis | 6 | sort_name_ambiguous | ambiguous_unresolved | 8fe55ea3 | 新平手规则：2 个候选不是同一人（生卒年 - / 1889-1954），留空待人工 |
| GiantMIDI | Smith, Emily | 6 | sort_name_ambiguous | ambiguous_unresolved | 3048e0ac | 新平手规则：2 个候选不是同一人（生卒年 - / 1981-），留空待人工 |
| GiantMIDI | Wilson, Joe | 5 | sort_name_ambiguous | ambiguous_unresolved | 910473b6 | 新平手规则：3 个候选不是同一人（生卒年 - / 1841-1875），留空待人工 |
| GiantMIDI | James, Billy | 4 | sort_name_ambiguous | ambiguous_unresolved | e0ef1c2c | 新平手规则：2 个候选不是同一人（生卒年 - / 1938-2011），留空待人工 |
| GiantMIDI | Johnson, Lee | 4 | sort_name_ambiguous | ambiguous_unresolved | a386570b | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Müller, Peter | 4 | sort_name_ambiguous | ambiguous_unresolved | 122411af | 新平手规则：3 个候选不是同一人（生卒年 1791-1877 / 1942-2021 / 1955-），留空待人工 |
| GiantMIDI | Williams, Joseph | 4 | sort_name_ambiguous | ambiguous_unresolved | e9eb5a12 | 新平手规则：2 个候选不是同一人（生卒年 1960- / 1986-2004），留空待人工 |
| GiantMIDI | Brooks, James | 3 | sort_name_ambiguous | ambiguous_unresolved | 58f1e2d5 | 新平手规则：2 个候选不是同一人（生卒年 - / 1760-1809），留空待人工 |
| GiantMIDI | Costa, Alberto | 3 | sort_name_ambiguous | ambiguous_unresolved | d9b7db78 | 新平手规则：2 个候选不是同一人（生卒年 - / 1886-1934），留空待人工 |
| GiantMIDI | Godfrey, Fred | 3 | sort_name_ambiguous | ambiguous_unresolved | e8e8a4c3 | 新平手规则：2 个候选不是同一人（生卒年 1837-1882 / 1880-1953），留空待人工 |
| GiantMIDI | Johnson, Howard | 3 | sort_name_ambiguous | ambiguous_unresolved | 540a5e63 | 新平手规则：3 个候选不是同一人（生卒年 1887-1941 / 1941-2021 / 1956-），留空待人工 |
| GiantMIDI | Jones, Stephen | 3 | sort_name_ambiguous | ambiguous_unresolved | b72d0ffa | 新平手规则：4 个候选不是同一人（生卒年 - / 1960- / 1962-），留空待人工 |
| GiantMIDI | King, David | 3 | sort_name_ambiguous | ambiguous_unresolved | 19187be6 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Shaw, Thomas | 3 | sort_name_ambiguous | ambiguous_unresolved | 39147014 | 新平手规则：2 个候选不是同一人（生卒年 - / 1755-1830），留空待人工 |
| GiantMIDI | Valentin, Karl | 3 | imslp_url_ambiguous | ambiguous_unresolved | f70d14f5 | 新平手规则：2 个候选不是同一人（生卒年 1853-1918 / 1882-1948），留空待人工 |
| GiantMIDI | Williams, Harry | 3 | sort_name_ambiguous | ambiguous_unresolved | c6b78829 | 新平手规则：2 个候选不是同一人（生卒年 1879-1922 / 1927-1991），留空待人工 |
| GiantMIDI | Williams, Thomas | 3 | sort_name_ambiguous | ambiguous_unresolved | 2c30c782 | 新平手规则：4 个候选不是同一人（生卒年 - / -1854），留空待人工 |
| GiantMIDI | Wood, Leo | 3 | sort_name_ambiguous | ambiguous_unresolved | 4b99d94c | 新平手规则：2 个候选不是同一人（生卒年 - / 1882-1929），留空待人工 |
| GiantMIDI | Bateman, Robert | 2 | sort_name_ambiguous | ambiguous_unresolved | 0a28318c | 新平手规则：2 个候选不是同一人（生卒年 - / 1936-2016），留空待人工 |
| GiantMIDI | Bernard, James | 2 | sort_name_ambiguous | ambiguous_unresolved | 6a126371 | 新平手规则：2 个候选不是同一人（生卒年 - / 1925-2001），留空待人工 |
| GiantMIDI | Carlton, Carl | 2 | sort_name_ambiguous | ambiguous_unresolved | 5053b9b3 | 新平手规则：2 个候选不是同一人（生卒年 1952-2025 / 1955-），留空待人工 |
| GiantMIDI | Ford, John | 2 | sort_name_ambiguous | ambiguous_unresolved | 97250cff | 新平手规则：2 个候选不是同一人（生卒年 - / 1948-），留空待人工 |
| GiantMIDI | Kok, Leo | 2 | sort_name_ambiguous | ambiguous_unresolved | 3b77eb9f | 新平手规则：2 个候选不是同一人（生卒年 - / 1893-1992），留空待人工 |
| GiantMIDI | Leach, James | 2 | sort_name_ambiguous | ambiguous_unresolved | cf4c8991 | 新平手规则：2 个候选不是同一人（生卒年 - / 1762-1798），留空待人工 |
| GiantMIDI | Martin, John | 2 | sort_name_ambiguous | ambiguous_unresolved | 5aaa5437 | 新平手规则：3 个候选不是同一人（生卒年 - / 1953-），留空待人工 |
| GiantMIDI | Martin, Robert | 2 | sort_name_ambiguous | ambiguous_unresolved | 39de75d2 | 新平手规则：3 个候选不是同一人（生卒年 - / 1952-），留空待人工 |
| GiantMIDI | Martínez, José | 2 | sort_name_ambiguous | ambiguous_unresolved | 50259fe5 | 新平手规则：2 个候选不是同一人（生卒年 - / 1890-1939），留空待人工 |
| GiantMIDI | Miller, Charles | 2 | sort_name_ambiguous | ambiguous_unresolved | 18c0339e | 新平手规则：3 个候选不是同一人（生卒年 - / 1939-1980），留空待人工 |
| GiantMIDI | Morel, Jacques | 2 | sort_name_ambiguous | ambiguous_unresolved | 89fbe783 | 新平手规则：2 个候选不是同一人（生卒年 1641-1715 / 1922-2008），留空待人工 |
| GiantMIDI | Roberts, John | 2 | sort_name_ambiguous | ambiguous_unresolved | bf9c5e89 | 新平手规则：2 个候选不是同一人（生卒年 1807-1876 / 1944-2025），留空待人工 |
| GiantMIDI | Adams, George | 1 | sort_name_ambiguous | ambiguous_unresolved | b1e7da08 | 新平手规则：2 个候选不是同一人（生卒年 1936- / 1940-1992），留空待人工 |
| GiantMIDI | Boyer, Jean | 1 | sort_name_ambiguous | ambiguous_unresolved | 318376f5 | 新平手规则：2 个候选不是同一人（生卒年 -1648 / 1901-1965），留空待人工 |
| GiantMIDI | Brown, Chris | 1 | sort_name_ambiguous | ambiguous_unresolved | 548bae0a | 新平手规则：3 个候选不是同一人（生卒年 - / 1953- / 1989-），留空待人工 |
| GiantMIDI | Brown, James | 1 | sort_name_ambiguous | ambiguous_unresolved | 20ff3303 | 新平手规则：3 个候选不是同一人（生卒年 - / 1933-2006），留空待人工 |
| GiantMIDI | Brown, William | 1 | sort_name_ambiguous | ambiguous_unresolved | d6951568 | 新平手规则：2 个候选不是同一人（生卒年 - / 1938-2004），留空待人工 |
| GiantMIDI | Butler, Paul | 1 | sort_name_ambiguous | ambiguous_unresolved | a825d714 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Campbell, Jimmy | 1 | sort_name_ambiguous | ambiguous_unresolved | e7a33c51 | 新平手规则：2 个候选不是同一人（生卒年 1944-2007 / 1963-2003），留空待人工 |
| GiantMIDI | Caruso, Enrico | 1 | sort_name_ambiguous | ambiguous_unresolved | 5726230b | 新平手规则：2 个候选不是同一人（生卒年 - / 1873-1921），留空待人工 |
| GiantMIDI | Chilese, Bastiano | 1 | imslp_url_ambiguous | ambiguous_unresolved | 47ed37f3 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Clarke, Peter | 1 | sort_name_ambiguous | ambiguous_unresolved | cf28a92f | 新平手规则：2 个候选不是同一人（生卒年 - / 1958-2025），留空待人工 |
| GiantMIDI | Dawson, Peter | 1 | sort_name_ambiguous | ambiguous_unresolved | 8a73cec5 | 新平手规则：2 个候选不是同一人（生卒年 - / 1882-1961），留空待人工 |
| GiantMIDI | Evans, David | 1 | alias_ambiguous | ambiguous_unresolved | 1521bbaa | 新平手规则：2 个候选不是同一人（生卒年 1843-1913 / 1874-1948），留空待人工 |
| GiantMIDI | García, Joaquín | 1 | sort_name_ambiguous | ambiguous_unresolved | 16846453 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Green, Eddie | 1 | sort_name_ambiguous | ambiguous_unresolved | 1044db86 | 新平手规则：2 个候选不是同一人（生卒年 - / 1891-1950），留空待人工 |
| GiantMIDI | Green, Johnny | 1 | sort_name_ambiguous | ambiguous_unresolved | f84eb94a | 新平手规则：2 个候选不是同一人（生卒年 - / 1908-1989），留空待人工 |
| GiantMIDI | Greenberg, David | 1 | sort_name_ambiguous | ambiguous_unresolved | b91abef3 | 新平手规则：2 个候选不是同一人（生卒年 - / 1952-），留空待人工 |
| GiantMIDI | Jackson, Herman | 1 | sort_name_ambiguous | ambiguous_unresolved | 14eb1e8b | 新平手规则：2 个候选不是同一人（生卒年 - / 1965-），留空待人工 |
| GiantMIDI | Jackson, James | 1 | alias_ambiguous | ambiguous_unresolved | 06ff439a | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Jackson, Thomas | 1 | sort_name_ambiguous | ambiguous_unresolved | ff7fa71b | 新平手规则：2 个候选不是同一人（生卒年 - / 1715-1781），留空待人工 |
| GiantMIDI | Johnson, Ted | 1 | sort_name_ambiguous | ambiguous_unresolved | 4babed42 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Jones, Billy | 1 | sort_name_ambiguous | ambiguous_unresolved | 40062810 | 新平手规则：3 个候选不是同一人（生卒年 - / 1945-1982 / 1949-1995），留空待人工 |
| GiantMIDI | Jones, Glenn | 1 | sort_name_ambiguous | ambiguous_unresolved | d321f5ea | 新平手规则：2 个候选不是同一人（生卒年 1953- / 1962-），留空待人工 |
| GiantMIDI | Kelly, Tom | 1 | sort_name_ambiguous | ambiguous_unresolved | 3ecdd624 | 新平手规则：2 个候选不是同一人（生卒年 - / 1952-），留空待人工 |
| GiantMIDI | Lewis, Roger | 1 | sort_name_ambiguous | ambiguous_unresolved | 88402c96 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Mackintosh, Robert | 1 | sort_name_ambiguous | ambiguous_unresolved | d0aeeef8 | 新平手规则：2 个候选不是同一人（生卒年 1745-1807 / 1950-），留空待人工 |
| GiantMIDI | Mariotti, Mario | 1 | sort_name_ambiguous | ambiguous_unresolved | 9c9902d3 | 新平手规则：2 个候选不是同一人（生卒年 - / 1936-1997），留空待人工 |
| GiantMIDI | Palmer, Robert | 1 | sort_name_ambiguous | ambiguous_unresolved | 96b1d906 | 新平手规则：2 个候选不是同一人（生卒年 - / 1949-2003），留空待人工 |
| GiantMIDI | Papen, Frans | 1 | imslp_url_ambiguous | ambiguous_unresolved | 42d15c94 | 新平手规则：2 个候选不是同一人（生卒年 1849-1906 / 1882-1965），留空待人工 |
| GiantMIDI | Ribeiro, Alberto | 1 | sort_name_ambiguous | ambiguous_unresolved | 82e3aa9a | 新平手规则：2 个候选不是同一人（生卒年 1902-1971 / 1920-2000），留空待人工 |
| GiantMIDI | Smith, Christopher | 1 | sort_name_ambiguous | ambiguous_unresolved | 488a85fb | 新平手规则：3 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Smith, Henry | 1 | sort_name_ambiguous | ambiguous_unresolved | ddcbdcac | 新平手规则：2 个候选不是同一人（生卒年 - / 1952-），留空待人工 |
| GiantMIDI | Smith, Robert | 1 | sort_name_ambiguous | ambiguous_unresolved | 7d1a1624 | 新平手规则：4 个候选不是同一人（生卒年 - / 1959- / 1980-），留空待人工 |
| GiantMIDI | Smith, Warren | 1 | sort_name_ambiguous | ambiguous_unresolved | 534bbfeb | 新平手规则：4 个候选不是同一人（生卒年 - / 1932-1980 / 1934-），留空待人工 |
| GiantMIDI | Thomas, James | 1 | sort_name_ambiguous | ambiguous_unresolved | fa1f9294 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| GiantMIDI | Walsh, James | 1 | sort_name_ambiguous | ambiguous_unresolved | 0eed8db5 | 新平手规则：2 个候选不是同一人（生卒年 1948-2023 / 1980-），留空待人工 |
| GiantMIDI | Williams, Jack | 1 | sort_name_ambiguous | ambiguous_unresolved | cfff2858 | 新平手规则：2 个候选不是同一人（生卒年 - / 2005-），留空待人工 |
| GiantMIDI | Williams, Sam | 1 | sort_name_ambiguous | ambiguous_unresolved | 8e3fd4a2 | 新平手规则：2 个候选不是同一人（生卒年 - / 1974-），留空待人工 |
| GiantMIDI | Wilson, Stanley | 1 | sort_name_ambiguous | ambiguous_unresolved | 36f6ec88 | 新平手规则：2 个候选不是同一人（生卒年 1899-1953 / 1915-1970），留空待人工 |
| GiantMIDI | Young, Arthur | 1 | sort_name_ambiguous | ambiguous_unresolved | 9241c168 | 新平手规则：2 个候选不是同一人（生卒年 - / 1904-1965），留空待人工 |
| IMSLP | Peters, Rob | 18 | sort_name_ambiguous | ambiguous_unresolved | 0c51e9d3 | 新平手规则：2 个候选不是同一人（生卒年 - / 1948-2013），留空待人工 |
| IMSLP | Ross, John | 11 | sort_name_ambiguous | ambiguous_unresolved | 8d885025 | 新平手规则：3 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | Mackintosh, Robert | 3 | sort_name_ambiguous | ambiguous_unresolved | d0aeeef8 | 新平手规则：2 个候选不是同一人（生卒年 1745-1807 / 1950-），留空待人工 |
| IMSLP | Moore, Robert | 3 | sort_name_ambiguous | ambiguous_unresolved | 762e4844 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | Campbell, William | 2 | sort_name_ambiguous | ambiguous_unresolved | 878e9a8a | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | James, Billy | 2 | sort_name_ambiguous | ambiguous_unresolved | e0ef1c2c | 新平手规则：2 个候选不是同一人（生卒年 - / 1938-2011），留空待人工 |
| IMSLP | Kok, Leo | 2 | sort_name_ambiguous | ambiguous_unresolved | 3b77eb9f | 新平手规则：2 个候选不是同一人（生卒年 - / 1893-1992），留空待人工 |
| IMSLP | Martínez, José | 2 | sort_name_ambiguous | ambiguous_unresolved | 50259fe5 | 新平手规则：2 个候选不是同一人（生卒年 - / 1890-1939），留空待人工 |
| IMSLP | Miller, Steve | 2 | sort_name_ambiguous | ambiguous_unresolved | a54d9cd2 | 新平手规则：2 个候选不是同一人（生卒年 - / 1943-），留空待人工 |
| IMSLP | Roberts, John | 2 | sort_name_ambiguous | ambiguous_unresolved | bf9c5e89 | 新平手规则：2 个候选不是同一人（生卒年 1807-1876 / 1944-2025），留空待人工 |
| IMSLP | Adams, George | 1 | sort_name_ambiguous | ambiguous_unresolved | b1e7da08 | 新平手规则：2 个候选不是同一人（生卒年 1936- / 1940-1992），留空待人工 |
| IMSLP | Bernard, James | 1 | sort_name_ambiguous | ambiguous_unresolved | 6a126371 | 新平手规则：2 个候选不是同一人（生卒年 - / 1925-2001），留空待人工 |
| IMSLP | Brown, William | 1 | sort_name_ambiguous | ambiguous_unresolved | d6951568 | 新平手规则：2 个候选不是同一人（生卒年 - / 1938-2004），留空待人工 |
| IMSLP | Johnson, Howard | 1 | sort_name_ambiguous | ambiguous_unresolved | 540a5e63 | 新平手规则：3 个候选不是同一人（生卒年 1887-1941 / 1941-2021 / 1956-），留空待人工 |
| IMSLP | Johnson, Lee | 1 | sort_name_ambiguous | ambiguous_unresolved | a386570b | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | Johnson, Ted | 1 | sort_name_ambiguous | ambiguous_unresolved | 4babed42 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | Kelly, Tom | 1 | sort_name_ambiguous | ambiguous_unresolved | 3ecdd624 | 新平手规则：2 个候选不是同一人（生卒年 - / 1952-），留空待人工 |
| IMSLP | King, David | 1 | sort_name_ambiguous | ambiguous_unresolved | 19187be6 | 新平手规则：2 个候选生卒年都为空，无法判断是否同一人，留空待人工 |
| IMSLP | Martin, John | 1 | sort_name_ambiguous | ambiguous_unresolved | 5aaa5437 | 新平手规则：3 个候选不是同一人（生卒年 - / 1953-），留空待人工 |
| IMSLP | Murphy, John | 1 | sort_name_ambiguous | ambiguous_unresolved | e8aab2f0 | 新平手规则：4 个候选不是同一人（生卒年 - / 1959-2015 / 1965-），留空待人工 |
| IMSLP | Ribeiro, Alberto | 1 | sort_name_ambiguous | ambiguous_unresolved | 82e3aa9a | 新平手规则：2 个候选不是同一人（生卒年 1902-1971 / 1920-2000），留空待人工 |
| IMSLP | Shaw, Thomas | 1 | sort_name_ambiguous | ambiguous_unresolved | 39147014 | 新平手规则：2 个候选不是同一人（生卒年 - / 1755-1830），留空待人工 |
| IMSLP | Totó | 1 | name_ambiguous | ambiguous_unresolved | ca0b3a6f | 新平手规则：3 个候选不是同一人（生卒年 - / 1977-），留空待人工 |
| IMSLP | Williams, Joseph | 1 | sort_name_ambiguous | ambiguous_unresolved | e9eb5a12 | 新平手规则：2 个候选不是同一人（生卒年 1960- / 1986-2004），留空待人工 |
| MAESTRO | Giuseppe Verdi | 1 | name |  | f1bedf1f | 该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现；你用 set_roles 把这些行的 composer_main 指定为别人（Giuseppe Verdi / Franz Liszt → composer_main = Franz Liszt），所以这个 key 不再有行 |
| MAESTRO | Johann Christian Fischer | 1 | name |  | c0571410 | 该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现；你用 set_roles 把这些行的 composer_main 指定为别人（Johann Christian Fischer / Wolfgang Amadeus Mozart → composer_main = Wolfgang Amadeus Mozart），所以这个 key 不再有行 |
| MAESTRO | Johann Strauss | 1 | name_ambiguous |  | 8255db36 | 该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现；你用 set_roles 把这些行的 composer_main 指定为别人（Johann Strauss / Alfred Grünfeld → composer_main = Alfred Grünfeld），所以这个 key 不再有行 |

### 6.2 mb_gid 发生变化：2 个

| 来源 | source_key | n_rows | method | old_mb_gid | new_mb_gid | 原因 |
|---|---|---|---|---|---|---|
| GiantMIDI | Agostini, Paolo | 3 | imslp_url_ambiguous | e15b27f2-7845-499d-9624-9f674c58d1b5 | 1de63f62-a740-4cde-81e7-627d59959e4c | 同一人的重复条目（候选生卒年都是 1583-1629）。1c 选作品数最多者、平手时取数据库返回顺序；1d 改为作品数多者、再 mb_artist_id 小者 |
| GiantMIDI | Went, Johann | 9 | imslp_url_ambiguous | 3d8eed07-b121-40c2-bbcd-98872cd7aa24 | a489c27a-ab79-44a8-bf88-818c4c51d467 | 同一人的重复条目（候选生卒年都是 1745-1801）。1c 选作品数最多者、平手时取数据库返回顺序；1d 改为作品数多者、再 mb_artist_id 小者 |

### 6.3 method 变了但 mb_gid 没变：160 个

| 来源 | old_method → new_method | 个数 |
|---|---|---|
| GiantMIDI | alias → alias_unverified | 103 |
| GiantMIDI | alias → alias_unverified_year_conflict | 4 |
| GiantMIDI | sort_name → sort_name_year_conflict | 17 |
| IMSLP | alias → alias_unverified | 22 |
| IMSLP | alias → alias_unverified_year_conflict | 2 |
| IMSLP | name → name_year_conflict | 1 |
| IMSLP | sort_name → sort_name_year_conflict | 11 |

按行数降序前 30 个：

| 来源 | source_key | n_rows | old_method | new_method | 原因 |
|---|---|---|---|---|---|
| GiantMIDI | Alexander, Robert | 95 | alias | alias_unverified | alias 降级：MB 没有任何生卒年 |
| GiantMIDI | Cummings, Robert | 70 | alias | alias_unverified | alias 降级：来源没有年份 |
| IMSLP | Alexander, Robert | 61 | alias | alias_unverified | alias 降级：MB 没有任何生卒年 |
| GiantMIDI | Hatzimichelakis, George | 49 | alias | alias_unverified | alias 降级：来源没有年份 |
| IMSLP | Bernard, Jean | 36 | sort_name | sort_name_year_conflict | 年份冲突：IMSLP 年份早于 MB 生年+5 的占 100%（MB 生年 1923） |
| GiantMIDI | Frech, Johann Georg | 32 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1712-1786 vs MB 1770-1864 |
| GiantMIDI | Desormes, Louis César | 31 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Leduc, Alphonse | 30 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1841-1841 vs MB 1804-1868 |
| GiantMIDI | Nava, Antonio Maria | 24 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Pearson, Kevin | 15 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Wilder, Philip van | 14 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1100-1500 vs MB 1500-1554 |
| GiantMIDI | Sandoni, Pietro Giuseppe | 12 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1490-1560 vs MB 1685-1748 |
| GiantMIDI | Finotti, Marco | 11 | alias | alias_unverified | alias 降级：MB 没有任何生卒年 |
| GiantMIDI | Loqueville, Richard | 11 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1418-2020 vs MB 1370-1418 |
| GiantMIDI | Brymn, James Timothy | 11 | alias | alias_unverified_year_conflict | alias 降级：比对后不一致；年份冲突：GiantMIDI 1946-2024 vs MB 1881-1946 |
| IMSLP | Cummings, Robert | 10 | alias | alias_unverified_year_conflict | alias 降级：比对后不一致；年份冲突：IMSLP 年份早于 MB 生年+5 的占 33%（MB 生年 1965） |
| GiantMIDI | Miles, C. Austin | 10 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Löfgren, Albert | 10 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1854-1918 vs MB 1872-1930 |
| IMSLP | Wehle, Karl | 9 | sort_name | sort_name_year_conflict | 年份冲突：IMSLP 年份早于 MB 生年+5 的占 100%（MB 生年 1901） |
| GiantMIDI | De Costa, Harry | 8 | alias | alias_unverified | alias 降级：MB 没有任何生卒年 |
| GiantMIDI | Nelson, Edward G. | 7 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Carnicer, Ramón | 6 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Fearis, John Sylvester | 6 | alias | alias_unverified | alias 降级：来源没有年份 |
| IMSLP | Baker, Fred T. | 6 | sort_name | sort_name_year_conflict | 年份冲突：IMSLP 年份早于 MB 生年+5 的占 100%（MB 生年 1960） |
| GiantMIDI | Moorehead, John | 6 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Nixon, Henry Cotter | 6 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1912-1984 vs MB 1842-1907 |
| GiantMIDI | Krein, Yulian | 6 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Santos, J. | 5 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Frost, Jack | 5 | alias | alias_unverified | alias 降级：来源没有年份 |
| GiantMIDI | Padilla, José | 5 | sort_name | sort_name_year_conflict | 年份冲突：GiantMIDI 1889-1960 vs MB 1955-2020 |

### 6.4 仍未命中、method 有变化（含新出现的 key）：0 个


### 6.5 新增命中：4 个；其中 method 为 name、alias 或 *_ambiguous 的 4 个

| 来源 | source_key | n_rows | method | new_mb_gid |
|---|---|---|---|---|
| MAESTRO | Alfred Grünfeld | 1 | name | 2a64e708-fbbf-46be-bb9a-7b9157cb20bc |
| MAESTRO | Camille Saint-Saëns | 1 | name | 4137c070-15b2-4d00-a9f0-3517d02a9ba8 |
| MAESTRO | Ferruccio Busoni | 1 | name | cab67e98-340d-424e-baf1-b127902c200b |
| MAESTRO | Vladimir Horowitz | 1 | name | 81269a28-c616-4e87-8942-a6f8e59b68e4 |

## 7. 平手规则明细

| 来源 | picked_duplicate（同一人重复条目） | picked_exception | unresolved |
|---|---|---|---|
| GiantMIDI | 19 | 0 | 85 |
| IMSLP | 7 | 0 | 24 |
| MAESTRO | 0 | 1 | 0 |

### 7.1 自动选定的 27 个（全部列出）

| 来源 | source_key | n_rows | resolution | 选中 | 其余候选 | 与 1c 的选择 |
|---|---|---|---|---|---|---|
| GiantMIDI | Agostini, Paolo | 3 | picked_duplicate | Paolo Agostino（1583-1629，作品 0，id 1163322） | Paolo Agostini（1583-1629，作品 0，id 1834054） | 不同 |
| GiantMIDI | Burmester, Willy | 2 | picked_duplicate | Willy Burmeister（1869-1933，作品 0，id 1270407） | Willy Burmester（1869-1933，作品 0，id 1859678） | 相同 |
| GiantMIDI | Fisher, Leander | 5 | picked_duplicate | Leander Fischer（1850-，作品 1，id 617303） | Leander Fisher（1850-，作品 1，id 1611256） | 相同 |
| GiantMIDI | Gallés, Josep | 5 | picked_duplicate | Josep Gallés（1758-1836，作品 3，id 597651） | José Gallés（1758-1836，作品 2，id 227298） | 相同 |
| GiantMIDI | Garreta, Juli | 3 | picked_duplicate | Juli Garreta i Arboix（1875-1925，作品 16，id 562616） | Juli Garreta（1875-1925，作品 2，id 1186447） | 相同 |
| GiantMIDI | Grancini, Michel Angelo | 6 | picked_duplicate | Michelangelo Grancino（1605-1669，作品 0，id 1573333） | Michelangelo Grancini（1605-1669，作品 0，id 1972466） | 相同 |
| GiantMIDI | Hermann, Friedrich | 25 | picked_duplicate | Friedrich Valentin Hermann（1828-1907，作品 14，id 857349） | Friedrich Hermann（1828-1907，作品 0，id 1337236） | 相同 |
| GiantMIDI | Hollman, Joseph | 15 | picked_duplicate | Joseph Hollman（1852-1926，作品 4，id 1205371） | Joseph Hollmann（1852-1926，作品 0，id 1440521） | 相同 |
| GiantMIDI | Illiashenko, André | 3 | picked_duplicate | Андрей Ильяшенко（1884-1954，作品 3，id 1093834） | Andrei Ilyashenko（1884-1954，作品 0，id 1820792） | 相同 |
| GiantMIDI | Khandoshkin, Ivan | 3 | picked_duplicate | Иван Евстафьевич Хандошкин（1747-1804，作品 6，id 525493） | Ivan Evstafievitch Khandochkin（1747-1804，作品 0，id 1789983） | 相同 |
| GiantMIDI | Lefort, Narcisse Augustin | 2 | picked_duplicate | Narcisse Augustin Lefort（1852-1933，作品 1，id 2490062） | Narcisse-Augustin Lefort（1852-1933，作品 0，id 2147283） | 相同 |
| GiantMIDI | Leite, António da Silva | 1 | picked_duplicate | António da Silva Leite（1759-1833，作品 4，id 951305） | Antonio de Silve Leite（1759-1833，作品 0，id 624392） | 相同 |
| GiantMIDI | Levina, Zara | 3 | picked_duplicate | Zara Levina（1906-1976，作品 21，id 1632003） | Зара Левина（1906-1976，作品 2，id 1298601） | 相同 |
| GiantMIDI | Lipiński, Karol Józef | 32 | picked_duplicate | Karol Józef Lipiński（1790-1861，作品 13，id 825459） | Karol Lipiński（1790-1861，作品 8，id 1431708） | 相同 |
| GiantMIDI | Punto, Giovanni | 12 | picked_duplicate | Jan Václav Stich（1746-1803，作品 29，id 1177614） | Giovanni Punto（1746-1803，作品 1，id 1616999） | 相同 |
| GiantMIDI | Toeschi, Carl Joseph | 14 | picked_duplicate | Karl Joseph Toeschi（1731-1788，作品 5，id 1101124） | Carlo Giuseppe Toeschi（1731-1788，作品 1，id 2726506） | 相同 |
| GiantMIDI | Went, Johann | 9 | picked_duplicate | Jan Nepomuk Vent（1745-1801，作品 0，id 614033） | Johann Went（1745-1801，作品 0，id 1440735） | 不同 |
| GiantMIDI | Wright, Lawrence | 9 | picked_duplicate | Lawrence Wright（1888-1964，作品 3，id 792739） | Gene Williams（1888-1964，作品 0，id 2252845） | 相同 |
| GiantMIDI | Zeuner, Charles | 9 | picked_duplicate | Charles Zeuner（1795-1857，作品 2，id 1284170） | Heinrich Christopher Zeuner（1795-1857，作品 1，id 368694） | 相同 |
| IMSLP | Fisher, Leander | 3 | picked_duplicate | Leander Fischer（1850-，作品 1，id 617303） | Leander Fisher（1850-，作品 1，id 1611256） | 相同 |
| IMSLP | Gallés, Josep | 4 | picked_duplicate | Josep Gallés（1758-1836，作品 3，id 597651） | José Gallés（1758-1836，作品 2，id 227298） | 相同 |
| IMSLP | Garreta, Juli | 1 | picked_duplicate | Juli Garreta i Arboix（1875-1925，作品 16，id 562616） | Juli Garreta（1875-1925，作品 2，id 1186447） | 相同 |
| IMSLP | Illiashenko, André | 2 | picked_duplicate | Андрей Ильяшенко（1884-1954，作品 3，id 1093834） | Andrei Ilyashenko（1884-1954，作品 0，id 1820792） | 相同 |
| IMSLP | Lipiński, Karol Józef | 3 | picked_duplicate | Karol Józef Lipiński（1790-1861，作品 13，id 825459） | Karol Lipiński（1790-1861，作品 8，id 1431708） | 相同 |
| IMSLP | Wright, Lawrence | 2 | picked_duplicate | Lawrence Wright（1888-1964，作品 3，id 792739） | Gene Williams（1888-1964，作品 0，id 2252845） | 相同 |
| IMSLP | Zeuner, Charles | 6 | picked_duplicate | Charles Zeuner（1795-1857，作品 2，id 1284170） | Heinrich Christopher Zeuner（1795-1857，作品 1，id 368694） | 相同 |
| MAESTRO | Johann Strauss | 1 | picked_exception | Johann Strauss（1825-1899，作品 1029，id 24517） | Johann Strauss（1804-1849，作品 86，id 43621）；Johann Strauss（1866-1939，作品 1，id 1213826） | 相同 |

### 7.2 留空待人工（ambiguous_unresolved）：109 个；其中候选生卒年都为空的 20 个（按我的解释算作不同的人，全部列出）

| 来源 | source_key | n_rows | 候选数 | 候选 |
|---|---|---|---|---|
| IMSLP | Campbell, William | 2 | 2 | William Campbell（作品 1）；William Campbell（作品 1） |
| IMSLP | Johnson, Lee | 1 | 2 | Lee Johnson（作品 1）；Lee Johnson（作品 1） |
| IMSLP | Johnson, Ted | 1 | 2 | Ted Johnson（作品 4）；Ted Johnson（作品 1） |
| IMSLP | King, David | 1 | 2 | David King（作品 4）；David King（作品 1） |
| IMSLP | Moore, Robert | 3 | 2 | Robert Moore（作品 1）；Robert Moore（作品 1） |
| IMSLP | Ross, John | 11 | 3 | John Ross（作品 10）；John Ross（作品 8）；John Ross（作品 1） |
| GiantMIDI | Andrews, Mark | 25 | 2 | Mark Andrews（作品 5）；Mark Andrews（作品 1） |
| GiantMIDI | Butler, Paul | 1 | 2 | Paul Butler（作品 11）；Paul Butler（作品 1） |
| GiantMIDI | Chilese, Bastiano | 1 | 2 | Bastian Chilese（作品 2）；Bastiano Chilese（作品 0） |
| GiantMIDI | García, Joaquín | 1 | 2 | Joaquin Garcia（作品 29）；Joaquin Garcia（作品 18） |
| GiantMIDI | Jackson, James | 1 | 2 | Siskiyou（作品 1）；JayJax（作品 1） |
| GiantMIDI | Johnson, Lee | 4 | 2 | Lee Johnson（作品 1）；Lee Johnson（作品 1） |
| GiantMIDI | Johnson, Ted | 1 | 2 | Ted Johnson（作品 4）；Ted Johnson（作品 1） |
| GiantMIDI | King, David | 3 | 2 | David King（作品 4）；David King（作品 1） |
| GiantMIDI | Lewis, Roger | 1 | 2 | Roger Lewis（作品 4）；Roger Lewis（作品 2） |
| GiantMIDI | Moore, Robert | 29 | 2 | Robert Moore（作品 1）；Robert Moore（作品 1） |
| GiantMIDI | Ross, John | 11 | 3 | John Ross（作品 10）；John Ross（作品 8）；John Ross（作品 1） |
| GiantMIDI | Smith, Christopher | 1 | 3 | Christopher Smith（作品 13）；Christopher Smith（作品 1）；Christopher Smith（作品 1） |
| GiantMIDI | Thomas, James | 1 | 2 | James Thomas（作品 4）；James Thomas（作品 1） |
| GiantMIDI | Wood, David | 12 | 2 | David Wood（作品 1）；David Wood（作品 1） |

生卒年不同的 ambiguous_unresolved 按行数降序前 20 个（全部在 composer_ambiguous_review.csv；n_rows >= 10 的在复核队列里）：

| 来源 | source_key | n_rows | 匹配步骤 | 候选 |
|---|---|---|---|---|
| GiantMIDI | Peters, Rob | 200 | sort_name | Rob Peters（1948-2013，作品 5）；Rob Peters（-，作品 1） |
| GiantMIDI | Goublier, Gustave | 19 | sort_name | Gustave Goublier（1856-1926，作品 11）；Gustave Goublier（-，作品 1） |
| IMSLP | Peters, Rob | 18 | sort_name | Rob Peters（1948-2013，作品 5）；Rob Peters（-，作品 1） |
| GiantMIDI | Coleman, Charles | 13 | sort_name | Charles Coleman（1968-，作品 9）；Charles Coleman（1605-1664，作品 4）；Charles Coleman（-，作品 1） |
| GiantMIDI | Head, Michael | 12 | sort_name | Michael Head（1900-1976，作品 69）；Michael Head（1961-，作品 56） |
| GiantMIDI | McHugh, Jimmy | 12 | sort_name | Jimmy McHugh（1894-1969，作品 141）；Jimmy McHugh（1930-1999，作品 1） |
| GiantMIDI | Smith, Carl | 11 | sort_name | Carl Smith（1927-2010，作品 1）；Carl Smith（-，作品 1） |
| GiantMIDI | Evans, George | 9 | sort_name | George Evans（-，作品 12）；George Evans（1870-1915，作品 2）；George Evans（1915-1993，作品 1） |
| GiantMIDI | Lindner, August | 7 | imslp_url | August Lindner（1820-1878，作品 1）；August Schmid-Lindner（1870-1959，作品 0） |
| GiantMIDI | Smith, Emily | 6 | sort_name | Emily Smith（-，作品 11）；Emily Smith（1981-，作品 1） |
| GiantMIDI | Miller, Steve | 6 | sort_name | Steve Miller（1943-，作品 68）；Steve Miller（-，作品 8） |
| GiantMIDI | Linley, Thomas | 6 | imslp_url | Thomas Linley（1756-1778，作品 43）；Thomas Linley（1733-1795，作品 9） |
| GiantMIDI | Jacobs, Paul | 6 | sort_name | Paul Jacobs（-，作品 18）；Paul Jacobs（1950-，作品 7）；Paul Jacobs（-，作品 1） |
| GiantMIDI | King, Robert | 6 | sort_name | Robert King（1862-1932，作品 6）；Robert King（-，作品 2） |
| GiantMIDI | Silvers, Louis | 6 | sort_name | Louis Silvers（1889-1954，作品 3）；Louis Silvers（-，作品 1） |
| GiantMIDI | Wilson, Joe | 5 | sort_name | Joe Wilson（-，作品 24）；Joe Wilson（-，作品 1）；Joe Wilson（1841-1875，作品 1） |
| GiantMIDI | James, Billy | 4 | sort_name | Billy James（1938-2011，作品 1）；Billy James（-，作品 1） |
| GiantMIDI | Williams, Joseph | 4 | sort_name | Joseph Williams（1960-，作品 6）；Joseph "Shotgun Joe" Williams（1986-2004，作品 2） |
| GiantMIDI | Müller, Peter | 4 | sort_name | Peter Müller（1955-，作品 13）；Peter Müller（1942-2021，作品 3）；Peter Müller（1791-1877，作品 2） |
| GiantMIDI | Brooks, James | 3 | sort_name | James Brooks（-，作品 16）；James Brooks（1760-1809，作品 4） |

## 8. alias 降级明细（IMSLP、GiantMIDI）

| 来源 | 情况 | key 数 | 行数 |
|---|---|---|---|
| IMSLP | 保持 alias：来源和 MB 的年份实际比对过且一致 | 24 | 115 |
| IMSLP | alias_unverified：MB 没有任何生卒年 | 9 | 73 |
| IMSLP | alias_unverified：来源没有年份 | 13 | 16 |
| IMSLP | alias_unverified：两边年份对不上同一项 | 0 | 0 |
| IMSLP | alias_unverified：比对后不一致 | 2 | 11 |
| GiantMIDI | 保持 alias：来源和 MB 的年份实际比对过且一致 | 47 | 403 |
| GiantMIDI | alias_unverified：MB 没有任何生卒年 | 33 | 168 |
| GiantMIDI | alias_unverified：来源没有年份 | 68 | 334 |
| GiantMIDI | alias_unverified：两边年份对不上同一项 | 0 | 0 |
| GiantMIDI | alias_unverified：比对后不一致 | 6 | 21 |

注意：alias_check（是否核实）和 method 后缀 _year_conflict（第 9 节的年份冲突标记）是两条独立的规则。年份冲突标记更宽松（GiantMIDI 要生卒都差 10 年以上；IMSLP 要 30% 以上的行早于 MB 生年 + 5），所以被标 _year_conflict 的 alias 一定是"比对后不一致"，反过来不一定。

alias_unverified 按行数降序前 15 个（Alexander, Robert → Salis 在其中）：

| 来源 | source_key | n_rows | mb_name | MB 生卒 | method | alias_check |
|---|---|---|---|---|---|---|
| GiantMIDI | Alexander, Robert | 95 | Salis | - | alias_unverified | unverified_no_mb_dates |
| GiantMIDI | Cummings, Robert | 70 | Rob Zombie | 1965- | alias_unverified | unverified_no_src_years |
| IMSLP | Alexander, Robert | 61 | Salis | - | alias_unverified | unverified_no_mb_dates |
| GiantMIDI | Hatzimichelakis, George | 49 | Γιώργος Χατζημιχελάκης | 1959- | alias_unverified | unverified_no_src_years |
| GiantMIDI | Desormes, Louis César | 31 | Louis-César Desormes | 1840-1898 | alias_unverified | unverified_no_src_years |
| GiantMIDI | Nava, Antonio Maria | 24 | Antonio Nava | 1775-1828 | alias_unverified | unverified_no_src_years |
| GiantMIDI | Pearson, Kevin | 15 | Kev Pearson | 1988- | alias_unverified | unverified_no_src_years |
| GiantMIDI | Finotti, Marco | 11 | Marc | - | alias_unverified | unverified_no_mb_dates |
| GiantMIDI | Brymn, James Timothy | 11 | James “Tim” Brymn | 1881-1946 | alias_unverified_year_conflict | unverified_conflict |
| GiantMIDI | Miles, C. Austin | 10 | Charles Austin Miles | 1868-1946 | alias_unverified | unverified_no_src_years |
| IMSLP | Cummings, Robert | 10 | Rob Zombie | 1965- | alias_unverified_year_conflict | unverified_conflict |
| GiantMIDI | De Costa, Harry | 8 | Harry DeCosta | - | alias_unverified | unverified_no_mb_dates |
| GiantMIDI | Nelson, Edward G. | 7 | Ed Nelson | 1885-1969 | alias_unverified | unverified_no_src_years |
| GiantMIDI | Carnicer, Ramón | 6 | Ramón Carnicer i Batlle | 1789-1855 | alias_unverified | unverified_no_src_years |
| GiantMIDI | Moorehead, John | 6 | John Moorhead | 1760-1804 | alias_unverified | unverified_no_src_years |

## 9. 年份冲突标记（全部列出；只标记，没有拒绝）

### GiantMIDI：21 个，154 行

| source_key | n_rows | GiantMIDI 生卒 | MB 生卒 | mb_name | method |
|---|---|---|---|---|---|
| Frech, Johann Georg | 32 | 1712-1786 | 1770-1864 | Johann Georg Frech | sort_name_year_conflict |
| Leduc, Alphonse | 30 | 1841-1841 | 1804-1868 | Alphonse Leduc | sort_name_year_conflict |
| Wilder, Philip van | 14 | 1100-1500 | 1500-1554 | Philip van Wilder | sort_name_year_conflict |
| Sandoni, Pietro Giuseppe | 12 | 1490-1560 | 1685-1748 | Pietro Giuseppe Sandoni | sort_name_year_conflict |
| Brymn, James Timothy | 11 | 1946-2024 | 1881-1946 | James “Tim” Brymn | alias_unverified_year_conflict |
| Loqueville, Richard | 11 | 1418-2020 | 1370-1418 | Richard Loqueville | sort_name_year_conflict |
| Löfgren, Albert | 10 | 1854-1918 | 1872-1930 | Albert Löfgren | sort_name_year_conflict |
| Nixon, Henry Cotter | 6 | 1912-1984 | 1842-1907 | Henry Cotter Nixon | sort_name_year_conflict |
| Padilla, José | 5 | 1889-1960 | 1955-2020 | José Padilla | sort_name_year_conflict |
| Carl, Carl | 4 | 2009-2010 | 1830-1898 | Carl Carl | sort_name_year_conflict |
| Fischer, Carl | 3 | 1872-2012 | 1913-1954 | Carl Fischer | sort_name_year_conflict |
| Narekatsi, Grigor | 2 | 2025-2026 | 951-1003 | St. Gregory of Nareg | alias_unverified_year_conflict |
| Gistou, Nicolo | 2 | 1609-2025 | 1560-1609 | Nicholas Gistou | alias_unverified_year_conflict |
| Taylor, Edward | 2 | 1784-1863 | 1923-1985 | Eddie Taylor | alias_unverified_year_conflict |
| Servidio, Luis | 2 | 1807-1858 | 1895-1961 | Luis Servidio | sort_name_year_conflict |
| Goodman, Al | 2 | 1890-1972 | 1943-2010 | Al Goodman | sort_name_year_conflict |
| Larsen, Nils | 2 | 1888-1937 | 1907-1973 | Nils Larsen | sort_name_year_conflict |
| Franc, Guillaume | 1 | 1571-2021 | 1505-1570 | Guillaume Franc | sort_name_year_conflict |
| Donovan, Walter | 1 | 2016-2016 | 1888-1964 | Walter Donovan | sort_name_year_conflict |
| Mercier, René | 1 | 1973-2026 | 1896-1973 | René Mercier | sort_name_year_conflict |
| Swift, Richard | 1 | 1927-2003 | 1977-2018 | Richard Swift | sort_name_year_conflict |

### IMSLP：14 个，75 行

| source_key | n_rows | IMSLP 年份范围 | 早于 MB 生年+5 的占比 | MB 生卒 | mb_name | method |
|---|---|---|---|---|---|---|
| Bernard, Jean | 36 | 1873-1912 | 100% | 1923-2009 | Jean Bernard | sort_name_year_conflict |
| Cummings, Robert | 10 | 1962-1994 | 33% | 1965- | Rob Zombie | alias_unverified_year_conflict |
| Wehle, Karl | 9 | 1858-1877 | 100% | 1901-1933 | Karl Wehle | sort_name_year_conflict |
| Baker, Fred T. | 6 | 1882-1885 | 100% | 1960- | Fred T. Baker | sort_name_year_conflict |
| Lang, Walter | 3 | 1956-1958 | 100% | 1961-2021 | Walter Lang | sort_name_year_conflict |
| Gunther, Anton | 2 | 1864-1864 | 100% | 1876-1937 | Anton Günther | sort_name_year_conflict |
| Wood, Will | 2 | 1907-1907 | 100% | 1992- | Will Wood | sort_name_year_conflict |
| Barros, Raul de | 1 | 1911-1911 | 100% | 1915-2009 | Raul de Barros | name_year_conflict |
| Alonso, Francisco | 1 | 1853-1853 | 100% | 1887-1948 | Francisco Alonso | sort_name_year_conflict |
| Amaral, José | 1 | 1905-1905 | 100% | 1919-2001 | José Amaral | sort_name_year_conflict |
| Celina | 1 | 1904-1904 | 100% | 1979- | Celina Bostic | alias_unverified_year_conflict |
| Klein, Oscar | 1 | 1892-1892 | 100% | 1930-2006 | Oscar Klein | sort_name_year_conflict |
| Smith, Russell | 1 | 1912-1912 | 100% | 1949-2019 | Russell Smith | sort_name_year_conflict |
| Mayer, Henry | 1 | 1879-1879 | 100% | 1925-1998 | Henry Mayer | sort_name_year_conflict |

## 10. MAESTRO

- 含 " / " 的字符串 27 个：整体 set_roles 26 个，按行 set_roles 1 个，部分按行 0 个，roles_unresolved 0 个。每个"字符串加标题"的最终角色在 out/maestro_composite_roles.csv。
- Johann Strauss：只出现在 "Johann Strauss / Alfred Grünfeld" 里（1 行），你用 set_roles 指定 composer_main = Alfred Grünfeld。人名层面仍按例外匹配到 Johann Strauss（1825-1899，method=name_ambiguous），只用于记录主题来源，不再作为这一行的作曲家；它在复核队列里仍是 ambiguous_picked，可以 accept 或忽略。
- Myra Hess：只作为第二项出现（1 行），在 MB 里是 artist_without_works（有同名 artist 但没有 composer 作品），这不影响作曲家归属（若它是改编者，本来就不该有 composer 作品），只在 maestro_composite 的队列行里显示为 unmatched。

27 个字符串的角色状态和两边人名在 MB 里的匹配（maestro_composite_review.csv）：

| canonical_composer | 行数 | 角色状态 | composer_main | arranger | 第一项 → MB | 第二项 → MB |
|---|---|---|---|---|---|---|
| Charles Gounod / Franz Liszt | 1 | override | Charles Gounod | Franz Liszt | Charles Gounod（name） | Franz Liszt（name） |
| Felix Mendelssohn / Sergei Rachmaninoff | 3 | override | Felix Mendelssohn | Sergei Rachmaninoff | Felix Mendelssohn（name） | Сергей Васильевич Рахманинов（alias） |
| Franz Liszt / Camille Saint-Saëns | 1 | override | Camille Saint-Saëns | Franz Liszt | Franz Liszt（name） | Camille Saint‐Saëns（name） |
| Franz Liszt / Vladimir Horowitz | 2 | override | Franz Liszt | Vladimir Horowitz | Franz Liszt（name） | Vladimir Horowitz（name） |
| Franz Schubert / Franz Liszt | 10 | override | Franz Schubert | Franz Liszt | Franz Schubert（name） | Franz Liszt（name） |
| Franz Schubert / Leopold Godowsky | 1 | override | Franz Schubert | Leopold Godowsky | Franz Schubert（name） | Leopold Godowsky（name） |
| Fritz Kreisler / Sergei Rachmaninoff | 1 | override | Fritz Kreisler | Sergei Rachmaninoff | Fritz Kreisler（name） | Сергей Васильевич Рахманинов（alias） |
| Georges Bizet / Ferruccio Busoni | 1 | override | Ferruccio Busoni |  | Georges Bizet（name） | Ferruccio Busoni（name） |
| Georges Bizet / Moritz Moszkowski | 1 | override | Georges Bizet | Moritz Moszkowski | Georges Bizet（name） | Moritz Moszkowski（name） |
| Georges Bizet / Vladimir Horowitz | 1 | override | Vladimir Horowitz |  | Georges Bizet（name） | Vladimir Horowitz（name） |
| Giuseppe Verdi / Franz Liszt | 1 | override | Franz Liszt |  | Giuseppe Verdi（name） | Franz Liszt（name） |
| Isaac Albéniz / Leopold Godowsky | 1 | override | Isaac Albéniz | Leopold Godowsky | Isaac Albéniz（name） | Leopold Godowsky（name） |
| Johann Christian Fischer / Wolfgang Amadeus Mozart | 1 | override | Wolfgang Amadeus Mozart |  | Johann Christian Fischer（name） | Wolfgang Amadeus Mozart（name） |
| Johann Sebastian Bach / Egon Petri | 2 | override | Johann Sebastian Bach | Egon Petri | Johann Sebastian Bach（name） | Egon Petri（name） |
| Johann Sebastian Bach / Ferruccio Busoni | 5 | override | Johann Sebastian Bach | Ferruccio Busoni | Johann Sebastian Bach（name） | Ferruccio Busoni（name） |
| Johann Sebastian Bach / Franz Liszt | 3 | override_by_title | 按行不同，见 maestro_composite_roles.csv |  | Johann Sebastian Bach（name） | Franz Liszt（name） |
| Johann Sebastian Bach / Myra Hess | 1 | override | Johann Sebastian Bach | Myra Hess | Johann Sebastian Bach（name） | （unmatched） |
| Johann Strauss / Alfred Grünfeld | 1 | override | Alfred Grünfeld |  | Johann Strauss（name_ambiguous） | Alfred Grünfeld（name） |
| Mikhail Glinka / Mily Balakirev | 2 | override | Mikhail Glinka | Mily Balakirev | Михаил Иванович Глинка（alias） | Милий Алексеевич Балакирев（alias） |
| Niccolò Paganini / Franz Liszt | 1 | override | Niccolò Paganini | Franz Liszt | Niccolò Paganini（name） | Franz Liszt（name） |
| Nikolai Rimsky-Korsakov / Sergei Rachmaninoff | 1 | override | Nikolai Rimsky-Korsakov | Sergei Rachmaninoff | Николай Андреевич Римский‐Корсаков（alias） | Сергей Васильевич Рахманинов（alias） |
| Pyotr Ilyich Tchaikovsky / Mikhail Pletnev | 6 | override | Pyotr Ilyich Tchaikovsky | Mikhail Pletnev | Пётр Ильич Чайковский（alias） | Михаил Плетнёв（alias） |
| Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff | 2 | override | Pyotr Ilyich Tchaikovsky | Sergei Rachmaninoff | Пётр Ильич Чайковский（alias） | Сергей Васильевич Рахманинов（alias） |
| Richard Wagner / Franz Liszt | 2 | override | Richard Wagner | Franz Liszt | Richard Wagner（name） | Franz Liszt（name） |
| Robert Schumann / Franz Liszt | 1 | override | Robert Schumann | Franz Liszt | Robert Schumann（name） | Franz Liszt（name） |
| Sergei Rachmaninoff / György Cziffra | 1 | override | Nikolai Rimsky-Korsakov | György Cziffra | Сергей Васильевич Рахманинов（alias） | Georges Cziffra（alias） |
| Sergei Rachmaninoff / Vyacheslav Gryaznov | 1 | override | Sergei Rachmaninoff | Vyacheslav Gryaznov | Сергей Васильевич Рахманинов（alias） | Vyacheslav Gryaznov（name） |

## 11. mb_name_latin

已命中 key 的 mb_name_latin 来源：

| 来源 | 命中 key | alias:en | mb_name | 其他 locale 别名 | sort_name 翻转 | 与 1c 相比 mb_name_latin 变了（同一 gid） | 仍不是拉丁字母 |
|---|---|---|---|---|---|---|---|
| IMSLP | 2930 | 166 | 2726 | 7 | 31 | 62 | 0 |
| MAESTRO | 44 | 23 | 21 | 0 | 0 | 4 | 0 |
| GiantMIDI | 7985 | 253 | 7656 | 10 | 66 | 185 | 1 |

你点名的 4 个例子（另加 Chopin、Tchaikovsky 两个对照），MAESTRO：

| source_key | mb_name | 1c 的 mb_name_latin | 1d 的 mb_name_latin | 1d 来源 |
|---|---|---|---|---|
| Franz Liszt | Franz Liszt | Liszt Ferenc | Franz Liszt | mb_name |
| Niccolò Paganini | Niccolò Paganini | Nikolo Paganīni | Niccolò Paganini | mb_name |
| Antonio Soler | Padre Antonio Soler | Antoni Soler | Padre Antonio Soler | mb_name |
| George Enescu | George Enescu | Georges Enesco | George Enescu | mb_name |
| Frédéric Chopin | Fryderyk Chopin | Frédéric Chopin | Frédéric Chopin | alias:en |
| Pyotr Ilyich Tchaikovsky | Пётр Ильич Чайковский | Pyotr Ilyich Tchaikovsky | Pyotr Ilyich Tchaikovsky | alias:en |

mb_name_latin 仍不是拉丁字母的例子（每个来源最多 5 个；MB 里没有任何拉丁写法时只能用 sort_name 翻转）：

| 来源 | source_key | mb_name | mb_name_latin | 来源 |
|---|---|---|---|---|
| GiantMIDI | Sokalsky, Pyotr | Пётр Сокальский | Пётр Сокальский | sort_name_flipped |

## 12. 年份格式检查

统计每个文件所有年份列里形如 "1810.0" 的值：

| 文件 | 行数 | 年份列 | 含小数点的值 |
|---|---|---|---|
| composer_map_imslp.csv | 10492 | mb_birth_year, mb_death_year, src_birth, src_death, src_year_first_min, src_year_first_max | 0 |
| composer_map_maestro.csv | 44 | mb_birth_year, mb_death_year, src_birth, src_death, src_year_first_min, src_year_first_max | 0 |
| composer_map_giantmidi.csv | 27427 | mb_birth_year, mb_death_year, src_birth, src_death, src_year_first_min, src_year_first_max | 0 |
| composer_ambiguous_review.csv | 301 | mb_birth_year, mb_death_year | 0 |
| composer_validation.csv | 5387 | src_birth, src_death, mb_birth_year, mb_death_year | 0 |
| composer_unmatched_candidates.csv | 27556 | mb_birth_year, mb_death_year | 0 |
| composer_artist_without_works_review.csv | 3255 | src_year_first_min, src_year_first_max, mb_birth_year, mb_death_year | 0 |
| maestro_composer_review.csv | 54 | mb_birth_year, mb_death_year, src_birth, src_death, src_year_first_min, src_year_first_max | 0 |
| composer_review_queue.csv | 406 | mb_birth_year, mb_death_year | 0 |

