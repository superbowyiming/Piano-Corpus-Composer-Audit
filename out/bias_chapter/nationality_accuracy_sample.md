# 国籍来源准确度抽样证据（IMSLP 试探第二步，用途 A）

**用途 A。试探，只读；没有改冻结数据；数字不进论文。这张表只整理证据，不下判断。**

## 0. 数据来源说明

**四个名单：**

1. IMSLP 钢琴曲表：raw/imslp_piano_solo.csv，用户用自己的 imslp_crawler.py 经 IMSLP API 从 Category:For_piano 抓的；文件最后写入 2026-10-14 18:08（+13:00，文件系统时间，推断约等于抓取结束）。作曲家 key 是 Composer 列，就是 IMSLP 作曲家分类页名；去掉非人名后 10,485 个。MB 配对：out/stage1_composer/composer_map_imslp_r3.csv 套用复核修正表。
2. GiantMIDI 候选表（2026 年复现）：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表（不是 GiantMIDI-Piano 语料库）。作曲家 key 是"姓, 名"，和 IMSLP 分类页名同一写法；去掉非人名后 27,386 个。MB 配对：composer_map_giantmidi_r3.csv 套用复核修正表。
3. GiantMIDI 作者作曲家表：raw/composers_manually_checked.csv，GiantMIDI 作者在仓库里发布的作曲家表（resources/ 下，上游提交 3d22a5d3，2022-01-21；最早出现于提交 f00c0723，2021-11-02）。作者论文称人工核对过；本项目没有核对过这张表，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。2,786 行，去掉 3 个非人名后 2,783 个。MB 配对：composer_map_manual_checked_r3.csv 套用复核修正表（CLAUDE.md 旧简称"人工核对表"）。这张表自带的国籍列这次不用。
4. MAESTRO：raw/maestro-v3.0.0.csv（v3.0.0），作曲家 44 位（composer_map_maestro.csv，全部配上 MB）。

**三个国籍来源和一个时期来源：**

- MB 国籍（nationality_approx）：冻结总表 out/stage3_composer_r3/composer_master.csv（acaf0568）的 nationality_approx，由 MB 的 area 按阶段 3 的规则得出；本地 MB 库是 2026-11-04 00:22 UTC 的快照（replication_control）。对上名单的办法：经 MB 配对（usable）。
- Wikidata 公民身份（P27）：out/bias_chapter/wikidata_probe/main.json（e8f72d8c），Wikidata Query Service 2026-11-20 10:32:18 UTC 的一次查询；对上名单的办法：P839（IMSLP ID）网址解码、下划线换空格、去掉 "Category:" 后逐字对 IMSLP key。
- IMSLP 国籍分类：Category:People by nationality 的 130 个子分类，out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），IMSLP API 2026-11-21T09:25:54+00:00 到 2026-11-21T09:34:58+00:00（UTC）取的。对上名单的办法：IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）逐字对 IMSLP key；GiantMIDI 作者作曲家表先逐字对 IMSLP key、再经 MB 作曲家的 IMSLP 链接；MAESTRO 经 MB 作曲家的 IMSLP 链接（见 C 节）。
- IMSLP 时期分类：Category:People by time period 的 8 个子分类，out/bias_chapter/imslp_period_probe/responses.json，IMSLP API 2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00（UTC）取的。对上名单的办法同 IMSLP 国籍分类。

**抽样证据另用的：**

- IMSLP 作曲家页原文（wikitext）：同一次联网（2026-11-22T04:30:14+00:00 到 2026-11-22T04:35:00+00:00 UTC），存在 out/bias_chapter/imslp_period_probe/responses.json。
- Wikidata 英文名和描述：out/bias_chapter/imslp_period_probe/wikidata_sample_labels.json，2026-11-22T04:35:01+00:00（UTC）的一次小查询。
- MB comment 和 MB 作曲家的 IMSLP 链接：本地 MB 库（同上快照），只读 SELECT。

## 1. 抽样办法

- 名单：IMSLP 钢琴曲表（raw/imslp_piano_solo.csv，经 IMSLP r3 对照表套用复核修正表），分母 10,485 个作曲家 key。
- 样本 1（样本号 1 到 30）：MB 国籍（nationality_approx）、Wikidata 公民身份（P27）、IMSLP 国籍分类三个都有的 2,234 人。
- 样本 2（样本号 31 到 60）：只有 IMSLP 国籍分类（MB 国籍和 Wikidata 公民身份都没有）的 4,514 人。
- random.Random(20261124)：两个池各按 key 排序；先从池 1 抽 30 个，同一个生成器接着从池 2（去掉样本 1 的 key）抽 30 个；每个样本内按 key 排序编号。
- 作曲家页原文：IMSLP API 取 "Category:<key>" 页的 wikitext（2 次请求，原文存在 out/bias_chapter/imslp_period_probe/responses.json）。页面是 {{#fte:person ...}} 一类的模板。从模板字段里原样摘出（去掉维基标记，不推断）：生卒年（Born Year/Month/Day、Died Year/Month/Day，没有时用 Birth Date、Death Date；有 Flourished 的另外写上）、Nationality（有 Nationality2 的用 " / " 接在后面）、Time Period、Extra Information（最多 300 字）、Biography Link（字段原文，不去标记，最多 300 字）；摘不出的留空。60 页的原文里没有叫 Miscellaneous 的字段，任务要的 Miscellaneous information 用 Extra Information 字段代替，两者是不是同一项没有核对。
- Wikidata 公民身份：存盘的 main.json（P27 的英文名；没有英文名的写 QID），按 key 逐字对上的全部条目。Wikidata 英文名和英文描述只对样本 1 取（一次小查询）。
- MB 国籍、MB area 原值来自冻结总表（acaf0568）；MB comment 来自本地库（只读 SELECT）。样本 2 里配上 MB 但 MB 国籍为空的，照样列出 area 原值和 comment。

## 2. 证据（IMSLP 钢琴曲表；三个国籍来源各占一列，不合并）

| 样本号 | 样本 | key（逐字对 IMSLP key） | IMSLP 钢琴曲表行数 | MB 国籍（nationality_approx）（经 MB 配对） | MB area 原值 | MB comment | Wikidata 公民身份（P27）（逐字对 IMSLP key；条目: 公民身份英文名） | Wikidata 英文名 | Wikidata 英文描述 | IMSLP 国籍分类（逐字对 IMSLP key） | IMSLP 时期分类（逐字对 IMSLP key） | IMSLP 作曲家页：生卒年 | IMSLP 作曲家页：Nationality 原文 | IMSLP 作曲家页：Time Period | IMSLP 作曲家页：Extra Information 字段（≤300 字） | IMSLP 作曲家页：Biography Link 字段原文 | 作曲家页原文 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 样本 1 | Abt, Franz | 6 | Germany | Germany |  | Q174178: Kingdom of Saxony | Q174178: Franz Abt | Q174178: German composer and choral conductor (1819–1885) | German people | People from the Romantic era | 1819-12-22 / 1885-3-31 | German | Romantic |  | [[wikipedia:{{#iflang:en=Franz Abt\|de=de:Franz Abt\|fr=fr:Franz Abt\|pl=pl:Franz Abt\|ru=ru:Абт, Франц}}\|Wikipedia]] | 取到 |
| 2 | 样本 1 | Ager, Milton | 1 | United States | United States |  | Q167399: United States | Q167399: Milton Ager | Q167399: American composer (1893–1979) | American people | People from the Early 20th century era | 1893-10-06 / 1979-05-06 | American | Early 20th century | *{{CopyrightJail\|2030}} Items first published before 1923 or otherwise confirmed as public domain in the United States can be uploaded to the USA server only. | [[wikipedia:Milton_Ager\|Wikipedia]] ; {{plain\|https://www.songhall.org/profile/Milton_Ager\|Songwriters Hall of Fame}} | 取到 |
| 3 | 样本 1 | Backofen, Johann Georg Heinrich | 1 | Germany | Germany | German clarinetist and composer | Q454226: Holy Roman Empire | Q454226: Johann Georg Heinrich Backofen | Q454226: German clarinetist, composer and painter | German people | People from the Classical era | 1768-7-6 / 1830-7-10 | German | Classical |  | [[wikipedia:Johann Georg Heinrich Backofen\|Wikipedia]], [http://mmm2.mugemir.de/doku.php?id=backofen Musik und Musiker am Mittelrhein 2] | 取到 |
| 4 | 样本 1 | Bendix, Hermann | 3 | Germany | Germany | German teacher, organist and composer | Q1167343: Germany | Q1167343: Hermann Bendix | Q1167343: German composer (1859-1935) | German people | People from the Romantic era | 1859-4-22 / 1935-6-1 | German | Romantic |  | [[wikipedia:de:Hermann_Bendix\|Wikipedia (German)]] | 取到 |
| 5 | 样本 1 | Blockx, Jan | 7 | Belgium | Belgium | Belgian composer and pianist | Q1681637: Belgium | Q1681637: Jan Blockx | Q1681637: Belgian composer, pianist and teacher (1851–1912) | Belgian people; Flemish people | People from the Romantic era | 1851-1-25 / 1912-5-26 | Belgian / Flemish | Romantic |  | [[wikipedia:Jan_Blockx\|Wikipedia]] | 取到 |
| 6 | 样本 1 | Brogi, Renato | 5 | Italy | Italy |  | Q3932619: Kingdom of Italy | Q3932619: Renato Brogi | Q3932619: Italian musician and composer (1873–1924) | Italian people | People from the Romantic era | 1873-2-25 / 1924-8-25 | Italian | Romantic |  | [[wikipedia:it:Renato Brogi\|Wikipedia (Italian)]] | 取到 |
| 7 | 样本 1 | Buck, Dudley | 1 | United States | United States | composer, organist | Q5311819: United States | Q5311819: Dudley Buck | Q5311819: American composer and organist (1839–1909) | American people | People from the Romantic era | 1839-03-19 / 1909-10-06 | American | Romantic |  | [[wikipedia:Dudley Buck\|Wikipedia]] ; {{LOCref\|200153247\|\|\|0}} | 取到 |
| 8 | 样本 1 | Bulbuloglu, Polad | 1 | Soviet Union | Soviet Union |  | Q112651: Azerbaijan, Soviet Union | Q112651: Polad Bulbuloghlu | Q112651: Azerbaijani singer, actor and politician | Azerbaijani people | People from the Modern era | 1945-2-4 | Azerbaijani | Modern |  | [[wikipedia:Polad_Bülbüloğlu\|Wikipedia]] | 取到 |
| 9 | 样本 1 | Dupré, Marcel | 2 | France | France | French organist and composer | Q315879: France | Q315879: Marcel Dupré | Q315879: French organist and composer (1886–1971) | French people | People from the Early 20th century era | 1886-5-3 / 1971-5-30 | French | Early 20th century |  | [[wikipedia:Marcel Dupré\|Wikipedia]] ; {{plain\|http://www.musimem.com/dupre-bio.htm\|Musimem (French)}} | 取到 |
| 10 | 样本 1 | Eberl, Anton | 13 | Austria | Austria |  | Q589090: Austrian Empire | Q589090: Anton Eberl | Q589090: Austrian composer, teacher and pianist (1765-1807) | Austrian people | People from the Classical era | 1765-6-13 / 1807-3-11 | Austrian | Classical |  | [[wikipedia:Anton_Eberl\|Wikipedia]] | 取到 |
| 11 | 样本 1 | Fine, Vivian | 13 | United States | United States | American composer | Q4993231: United States | Q4993231: Vivian Fine | Q4993231: American composer (1913-2000) | American people | People from the Modern era | 1913-9-28 / 2000-3-20 | American | Modern |  | {{plain\|http://www.vivianfine.org/\|Composer's website}}, [[wikipedia:Vivian Fine\|Wikipedia]] | 取到 |
| 12 | 样本 1 | Fissot, Alexis-Henri | 1 | France | France |  | Q49352416: France | Q49352416: Alexis-Henri Fissot | Q49352416: French pianist and composer | French people | People from the Romantic era | 1843-10-24 / 1896-1-29 | French | Romantic | Student of Thomas, Benoist and Marmontel (sr?). Participated in the 1872 2nd performance of Castillon's piano quartet. | [[wikipedia:fr:Alexis-Henri_Fissot\|Wikipedia (French)]] ; {{IArchDt\|BSG_8QSUP1226_2\|n119\|\|''Répertoire encyclopédique du pianiste'', p.79 (French)}}. | 取到 |
| 13 | 样本 1 | Fröhlich, Friedrich Theodor | 10 | Switzerland | Switzerland |  | Q1462495: Switzerland | Q1462495: Friedrich Theodor Fröhlich | Q1462495: Swiss composer (1803–1836) | Swiss people | People from the Romantic era | 1803-2-20 / 1836-10-16 | Swiss | Romantic |  | [[wikipedia:en:Friedrich Theodor Fröhlich\|Wikipedia (English)]] | 取到 |
| 14 | 样本 1 | Hol, Richard | 1 | Netherlands | Netherlands | Dutch composer and conductor | Q350845: Kingdom of the Netherlands | Q350845: Richard Hol | Q350845: Dutch conductor (1825–1904) | Dutch people | People from the Romantic era | 1825-7-23 / 1904-5-14 | Dutch | Romantic |  | [[wikipedia:Richard Hol\|Wikipedia]] | 取到 |
| 15 | 样本 1 | Jones, Edward | 3 | United Kingdom | United Kingdom | composer, 1752-1824 | Q3048577: Kingdom of Great Britain, United Kingdom of Great Britain and Ireland, Wales | Q3048577: Edward Jones | Q3048577: Welsh musician, born 1752 (1752–1824) | British people; Welsh people | People from the Classical era | 1752-3-29 / 1824-4-18 | Welsh / British | Classical |  | [[wikipedia:Edward_Jones_(harpist)\|Wikipedia]] *[https://biography.wales/article/s-JONE-EDW-1752 Dictionary of Welsh Biography] | 取到 |
| 16 | 样本 1 | Kalinnikov, Vasily | 7 | Russia | Russia | Russian composer, XIX c. | Q368147: Russian Empire | Q368147: Vasily Kalinnikov | Q368147: Russian composer (1866–1900) | Russian people | People from the Romantic era | 1866-1-13 / 1901-1-11 | Russian | Romantic | *Older brother of {{LinkComp\|Viktor\|Kalinnikov}} | [[wikipedia:{{#iflang:en=Vasily Kalinnikov\|ca=ca:Vassili Kalínnikov\|cs=cs:Vasilij Sergejevič Kalinnikov\|de=de:Wassili Sergejewitsch Kalinnikow\|fi=fi:Vasili Kalinnikov\|fr=fr:Vassili Kalinnikov\|ja=ja:ヴァシリー・カリンニコフ\|ko=ko:바실리 칼리니코프\|pl=pl:Wasilij Kalinnikow\|ru=ru:Калинников, Василий Сергеевич\|sv=sv:Vasili… | 取到 |
| 17 | 样本 1 | Kaun, Hugo | 18 | Germany | Germany |  | Q460110: Germany | Q460110: Hugo Kaun | Q460110: German composer and conductor (1863-1932) | German people | People from the Romantic era | 1863-3-21 / 1932-4-2 | German | Romantic | *His son Bernhard Kaun (https://en.wikipedia.org/wiki/Bernhard_Kaun) 1899-1980 was a successful Hollywood composer | [[wikipedia:{{#iflang:en=Hugo Kaun\|de=de:Hugo Kaun}}\|Wikipedia]] ; {{GoogleB\|gcErAAAAYAAJ\|PA156\|''Monographien Moderner Musiker, Volume 1''}} | 取到 |
| 18 | 样本 1 | Klemczyński, Julian | 2 | Poland | Poland |  | Q15429225: France, Russian Empire | Q15429225: Julian Klemczyński | Q15429225: Polish composer and pianist | Polish people | People from the Romantic era | 1807 / 1851 | Polish | Romantic | Birth date 1807 or 1810. For list of works (incomplete) see Wikipedia article | {{wp\|Julian_Klemczyński}}; [[Biographie universelle des musiciens (Fétis, François-Joseph)\|Fétis, Biographie universelle]] Vol5 p 52 | 取到 |
| 19 | 样本 1 | Komzák II, Karel | 9 | Czechia | Czechia | composer | Q581273: Austria–Hungary | Q581273: Karel Komzák | Q581273: Czech conductor, composer and choirmaster (1850-1905) | Czech people | People from the Romantic era | 1850-11-8 / 1905-4-23 | Czech | Romantic | *Son of {{LinkName\|Karel\|Komzák I}} (1823-1893). Father of {{LinkName\|Karel\|Komzák III}} (1878-1924) | [[wikipedia:Karel_Komz%C3%A1k_II\|Wikipedia]] | 取到 |
| 20 | 样本 1 | Lebeau, Alfred | 20 | France | France |  | Q94908212: France | Q94908212: Alfred le Beau | Q94908212: French composer (1835-1906) | French people | People from the Romantic era | 1835-9-17 / 1906-5-25 | French | Romantic | * Brother of Henry Lebeau, pseud. {{LinkName\|Henri d'\|Aubel}} (1830–1899) |  | 取到 |
| 21 | 样本 1 | Maréchal, Henri | 1 | France | France | French composer | Q1605937: France | Q1605937: Henri Maréchal | Q1605937: French composer (1842–1924) | French people | People from the Romantic era | 1842-1-22 / 1924-5-12 | French | Romantic |  | [https://fr.wikipedia.org/wiki/Henri_Maréchal Wikipedia (French)]; {{plain\|http://www.musimem.com/prix-rome-1870-1879.htm#marechal\|Musimem (Prix de Rome) (French)}} | 取到 |
| 22 | 样本 1 | Neefe, Christian Gottlob | 2 | Germany | Germany | German composer | Q213556: Electorate of Saxony | Q213556: Christian Gottlob Neefe | Q213556: German composer and conductor (1748–1789) | German people | People from the Classical era | 1748-2-5 / 1798-1-26 | German | Classical |  | [[wikipedia:Christian_Gottlob_Neefe\|Wikipedia]], [http://saebi.isgv.de/biografie/Christian_Gottlob_Neefe_(1748-1798) Sächsische Biografie] | 取到 |
| 23 | 样本 1 | Russell, Henry | 1 | United Kingdom | United Kingdom | composer | Q5727813: United Kingdom of Great Britain and Ireland | Q5727813: Henry Russell | Q5727813: English pianist, baritone singer and composer (1812–1900) | English people | People from the Romantic era | 24 December 1812 or 1815 / 1900-12-9 | English | Romantic | Father of conductor {{LinkComp\|Landon\|Ronald}} (1873—1938) and impresario Henry Russell (https://en.wikipedia.org/wiki/Henry_Russell_(impresario)) (1871-1937) | [[wikipedia:Henry Russell (musician)\|Wikipedia]] | 取到 |
| 24 | 样本 1 | Schauroth, Delphine von | 2 | Germany | Germany |  | Q119432: Kingdom of Prussia | Q119432: Delphine von Schauroth | Q119432: Composer and pianist (1813–1887) | German people | People from the Romantic era | 1813-3-13 / 1887 | German | Romantic |  | [[wikipedia:Delphine_von_Schauroth\|Wikipedia]] ; [http://www.sophie-drinker-institut.de/cms/index.php/schauroth-delphine-von?page=schauroth-delphine-von Sophie Drinker Institut (German)] | 取到 |
| 25 | 样本 1 | Scott, Cyril | 63 | United Kingdom | United Kingdom |  | Q367717: United Kingdom | Q367717: Cyril Scott | Q367717: English composer, writer, and poet (1879–1970) | English people | People from the Early 20th century era | 1879-9-27 / 1970-12-31 | English | Early 20th century |  | [[wikipedia:Cyril_Scott\|Wikipedia]] | 取到 |
| 26 | 样本 1 | Sepúlveda, María Luisa | 1 | Chile | Chile |  | Q935718: Chile | Q935718: María Luisa Sepúlveda | Q935718: Chilean composer and musician (1883–1958) | Chilean people | People from the Early 20th century era | 1898-08-14 / 1958-04-04 | Chilean | Early 20th century |  | [[wikipedia:María Luisa Sepúlveda\|Wikipedia]] | 取到 |
| 27 | 样本 1 | Speidel, Wilhelm | 1 | Germany | Germany |  | Q122277: Kingdom of Württemberg | Q122277: Wilhelm Speidel | Q122277: German pianist, composer and co-founder of the Stuttgart Music School (1826-1899) | German people | People from the Romantic era | 1826-9-3 / 1899-10-13 | German | Romantic |  | {{LinkWork\|A Biographical Dictionary of Musicians\|\|Baker\|Theodore\|}}, 1919 Edition (3rd). Page 893 ; {{plain\|http://grandemusica.net/musical-biographies-s-4/speidel-wilhelm\|Grandemusica}} ; [[wikipedia:de:Wilhelm Speidel (Musiker)\|Wikipedia (German)]] | 取到 |
| 28 | 样本 1 | Thomé, Francis | 42 | France | France |  | Q445852: France | Q445852: Francis Thomé | Q445852: French pianist and composer (1850-1909) | French people | People from the Romantic era | 1850-10-18 / 1909-11-16 | French | Romantic |  | [[Wikipedia:Francis Thomé\|Wikipedia]] | 取到 |
| 29 | 样本 1 | Wiéner, Jean | 3 | France | France |  | Q553384: France | Q553384: Jean Wiener | Q553384: French musician (1896–1982) | French people | People from the Early 20th century era | 1896-03-19 / 1982-06-08 | French | Early 20th century |  | [[wikipedia:Jean_Wiener\|Wikipedia]] | 取到 |
| 30 | 样本 1 | Zolotarev, Vasily | 6 | Russia | Russia | Russian composer | Q505045: Russian Empire, Soviet Union | Q505045: Vasily Zolotarev | Q505045: Russian composer and music teacher (1873–1964) | Russian people; Soviet people | People from the Romantic era | 1872-2-24 / 1964-5-25 | Russian / Soviet | Romantic |  | [[wikipedia:{{#iflang:en=Vasily Zolotarev\|be=be:Васіль Андрэевіч Залатароў\|de=de:Wassili Andrejewitsch Solotarjow\|ru=ru:Золотарёв, Василий Андреевич}}\|Wikipedia]] | 取到 |
| 31 | 样本 2 | Babcock, William R. | 1 |  |  |  |  |  |  | American people | People from the Romantic era | （Flourished: 1854） | American | Romantic | * Possibly the same as {{ms\|100295443}} First name is only a guess based on the name on the one score we have by him (Wm.) but could possibly be Wickham, Willem, Wilhelm, Wolfram... That said, it could be this William R. Babcock, 1800-1859-- *{{viaf\|4782381}} - this one, born Hartford Conn., died Ch… |  | 取到 |
| 32 | 样本 2 | Bala, Gavin Jared | 4 |  |  |  |  |  |  | Singaporean people | People from the Modern era | 1999 | Singaporean | Modern |  |  | 取到 |
| 33 | 样本 2 | Becht, Heinrich Carl | 3 |  |  |  |  |  |  | American people; German people | People from the Romantic era | 1819 / ca.1850 | German / American | Romantic | *Resident in America (New York) by 1848 and had some piano works published in the U.S. under the name Henry Charles Becht in 1848 and 1849. | {{plain\|http://composers-classical-music.com/b/BechtCarlHeinrich-HenryCharles.htm\|composers-classical-music.com}} | 取到 |
| 34 | 样本 2 | Buczkowski, Czesław | 10 |  |  |  |  |  |  | Polish people | People from the Early 20th century era | （Flourished: 1930s） | Polish | Early 20th century |  |  | 取到 |
| 35 | 样本 2 | Cordero Calderón, Manuel | 1 |  |  |  |  |  |  | Spanish people | People from the Romantic era | （Flourished: 1900） | Spanish | Romantic |  |  | 取到 |
| 36 | 样本 2 | Daase, Rudolph | 2 |  |  |  |  |  |  | German people | People from the Romantic era | 1822-2-21 / 1895-8-7 | German | Romantic | *death certificate on ancestry - if we could link to that it would be great. Most sources have 1892 but probably have to be corrected? |  | 取到 |
| 37 | 样本 2 | Deppen, Jessie L. | 1 |  |  | songwriter |  |  |  | American people | People from the Early 20th century era | 1881-7-10 / 1956-1-22 | American | Early 20th century |  |  | 取到 |
| 38 | 样本 2 | Déjan, Edouard | 3 |  |  |  |  |  |  | French people | People from the Romantic era | 1825? / 1887 | French | Romantic |  |  | 取到 |
| 39 | 样本 2 | Febvre-Longeray, Albert | 1 |  |  |  |  |  |  | French people | People from the Early 20th century era | 1886-5-13 / 1942-3-21 | French | Early 20th century |  | [[wikipedia:fr:Albert_Febvre-Longeray\|Wikipedia (French)]] | 取到 |
| 40 | 样本 2 | Freitas, Elmira Aurora de | 1 |  |  |  |  |  |  | Brazilian people | People from the Early 20th century era | （Flourished: 1907） | Brazilian | Early 20th century |  |  | 取到 |
| 41 | 样本 2 | Friedland, Anatol | 1 |  |  |  |  |  |  | Russian people | People from the Early 20th century era | 1881-3-21 / 1938-7-24 | Russian | Early 20th century |  | [[wikipedia:Anatole Friedland\|Wikipedia]] | 取到 |
| 42 | 样本 2 | Garber, Ryan | 2 |  |  |  |  |  |  | American people | People from the Modern era | 1973 | American | Modern | Report Live Performances to ASCAP. (https://www.ascap.com/music-users/licensefinder) | {{wp\|J._Ryan_Garber}} | 取到 |
| 43 | 样本 2 | Goldbeck, Robert | 30 |  |  |  |  |  |  | American people; German people | People from the Romantic era | 1839-4-19 / 1908-5-16 | German / American | Romantic | *Director of the Chicago Conservatory of Music in 1871 according to one of his published scores (and according to Baker/Remy). | [[wikipedia:ca:Robert Goldbeck\|Wikipedia (Catalan)]] ; {{LinkWork\|A Biographical Dictionary of Musicians\|\|Baker\|Theodore\|}}, 3rd Edition of 1919, page 321. | 取到 |
| 44 | 样本 2 | Kobylyansky, Aleksandr | 4 |  |  |  |  |  |  | Russian people | People from the Early 20th century era | 1881-August-12/24 / 1942 | Russian | Early 20th century |  | [https://conservatory.ru/esweb/kobylyanskiy-aleksandr-nikolaevich-nakhimovich-1881-1942 Saint Petersburg Conservatory] | 取到 |
| 45 | 样本 2 | Langer, Gustav | 1 |  |  | composer, Grossmütterchen |  |  |  | German people | People from the Romantic era | 1824-07-01 / 1876-05-05 | German | Romantic | Committed suicide in Mannheim. Not to be confused with {{LinkPerson\|Gustav\|Lange\|1830\|1889}}. |  | 取到 |
| 46 | 样本 2 | Lizogub, Aleksandr | 3 |  |  |  |  |  |  | Ukrainian people | People from the Romantic era | 1790-02-16 / 1839-01-24 | Ukrainian | Romantic | Brother of Ilya Lizogub (1787 — 1867) | [https://ru.wikipedia.org/wiki/%D0%9B%D0%B8%D0%B7%D0%BE%D0%B3%D1%83%D0%B1,_%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B0%D0%BD%D0%B4%D1%80_%D0%98%D0%B2%D0%B0%D0%BD%D0%BE%D0%B2%D0%B8%D1%87 wikipedia rus] | 取到 |
| 47 | 样本 2 | Manzanares, Jacinto R. de | 1 |  |  |  |  |  |  | Spanish people | People from the Romantic era | 18 / 19 | Spanish | Romantic |  | https://catalogue.bnf.fr/ark:/12148/cb16392408q | 取到 |
| 48 | 样本 2 | Meves, Augustus | 2 |  |  |  |  |  |  | English people | People from the Romantic era | 1785-02-16 / 1859-05-09 | English | Romantic |  | [[wikipedia:fr:Augustus_Meves\|Wikipedia (French)]] | 取到 |
| 49 | 样本 2 | Nolopp, Friedrich Ernst Arnold Werner | 2 |  |  |  |  |  |  | German people | People from the Romantic era | 1835-06-05 / 1903-08-05 | German | Romantic |  | [[wikipedia:de:Werner_Nolopp\|Wikipedia (German)]] | 取到 |
| 50 | 样本 2 | Pišna, Josef | 2 |  |  |  |  |  |  | Czech people | People from the Romantic era | 1826-6-15 / 1896-10-19 | Czech | Romantic |  | [[wikipedia:{{#iflang:en=Josef Pischna\|de=de:Josef Pischna\|ja=ja:ヨセフ・ピシュナ}}\|Wikipedia]] | 取到 |
| 51 | 样本 2 | Posca, George | 4 |  |  |  |  |  |  | German people | People from the Romantic era | 1848-11-7 / after 1933 | German | Romantic | *Thread at Unsungcomposers.com (http://www.unsungcomposers.com/forum/index.php/topic,7628.0.html) |  | 取到 |
| 52 | 样本 2 | Praga, J. | 1 |  |  |  |  |  |  | Brazilian people | People from the Early 20th century era | （Flourished: 1912） | Brazilian | Early 20th century | *From Bahia |  | 取到 |
| 53 | 样本 2 | Resch, Johann | 7 |  |  |  |  |  |  | Austrian people | People from the Romantic era | 1830-2-11 / 1889 | Austrian | Romantic |  |  | 取到 |
| 54 | 样本 2 | Rolland, Géo | 1 |  |  |  |  |  |  | French people | People from the Early 20th century era | -（Flourished: 1905） | French | Early 20th century | Related to {{LinkName\|George H.\|Rolland}} (fl. 1899)? |  | 取到 |
| 55 | 样本 2 | Skeaf, Joseph | 1 |  |  |  |  |  |  | English people | People from the Romantic era | 1836-11-10 / 1 November or 15 November 1884 | English | Romantic | Born and died in Liverpool. See Organ-biography.info (https://www.organ-biography.info/index.php?id=Skeaf_Joseph_1836). | {{LinkWork\|British Musical Biography\|\|Stratton\|Stephen Samuel\|}}, 1897 Edition, page 376. | 取到 |
| 56 | 样本 2 | Stepovy, Yakiv | 20 |  |  |  |  |  |  | Ukrainian people | People from the Early 20th century era | 1883-10-20 / 1921-11-04 | Ukrainian | Early 20th century | *Brother of {{LinkName\|Theodore\|Akimenko}} (1876-1945) |  | 取到 |
| 57 | 样本 2 | Teilman, Carl | 2 |  |  |  |  |  |  | Norwegian people | People from the Romantic era | 1845 / 1911 | Norwegian | Romantic | * Carl Teilman is the brother of {{LinkName\|Christian\|Teilman}}. |  | 取到 |
| 58 | 样本 2 | Tyrrell, Stephen | 3 |  |  |  |  |  |  | British people | People from the Modern era | 1964-02-17 | British | Modern | *I have many more pieces for choir available. Commissions can be undertaken by arrangement. | Born Southampton, England. Gained licentiateship on the organ 1979. Educated at Reading University, gaining a BSc in Chemistry. Now retired from chemistry, but active accompanying and writing for choirs in Cornwall. | 取到 |
| 59 | 样本 2 | Villela, Cesário A. G. | 1 |  |  |  |  |  |  | Brazilian people | People from the Romantic era | （Flourished: 1880's） | Brazilian | Romantic |  | {{plain\|http://www.repositorio-bc.unirio.br:8080/xmlui/bitstream/handle/unirio/11117/CARVALHO%2C%20Pedro%20Paes%20de%20-%20Disserta%C3%A7%C3%A3o%20UNIRIO-2015.pdf?sequence=1&isAllowed=y\|Pedro Paes de Carvalho thesis}} | 取到 |
| 60 | 样本 2 | Vocet, Ignác | 1 |  |  |  |  |  |  | Czech people | People from the Romantic era | 1797-9-27 / 1874-2-20 | Czech | Romantic |  |  | 取到 |

## 3. 判断栏（空白，由聊天里的 Claude 填）

| 样本号 | key | MB 国籍（nationality_approx） 判断 | Wikidata 公民身份（P27） 判断 | IMSLP 国籍分类 判断 |
|---|---|---|---|---|
| 1 | Abt, Franz |  |  |  |
| 2 | Ager, Milton |  |  |  |
| 3 | Backofen, Johann Georg Heinrich |  |  |  |
| 4 | Bendix, Hermann |  |  |  |
| 5 | Blockx, Jan |  |  |  |
| 6 | Brogi, Renato |  |  |  |
| 7 | Buck, Dudley |  |  |  |
| 8 | Bulbuloglu, Polad |  |  |  |
| 9 | Dupré, Marcel |  |  |  |
| 10 | Eberl, Anton |  |  |  |
| 11 | Fine, Vivian |  |  |  |
| 12 | Fissot, Alexis-Henri |  |  |  |
| 13 | Fröhlich, Friedrich Theodor |  |  |  |
| 14 | Hol, Richard |  |  |  |
| 15 | Jones, Edward |  |  |  |
| 16 | Kalinnikov, Vasily |  |  |  |
| 17 | Kaun, Hugo |  |  |  |
| 18 | Klemczyński, Julian |  |  |  |
| 19 | Komzák II, Karel |  |  |  |
| 20 | Lebeau, Alfred |  |  |  |
| 21 | Maréchal, Henri |  |  |  |
| 22 | Neefe, Christian Gottlob |  |  |  |
| 23 | Russell, Henry |  |  |  |
| 24 | Schauroth, Delphine von |  |  |  |
| 25 | Scott, Cyril |  |  |  |
| 26 | Sepúlveda, María Luisa |  |  |  |
| 27 | Speidel, Wilhelm |  |  |  |
| 28 | Thomé, Francis |  |  |  |
| 29 | Wiéner, Jean |  |  |  |
| 30 | Zolotarev, Vasily |  |  |  |
| 31 | Babcock, William R. |  |  |  |
| 32 | Bala, Gavin Jared |  |  |  |
| 33 | Becht, Heinrich Carl |  |  |  |
| 34 | Buczkowski, Czesław |  |  |  |
| 35 | Cordero Calderón, Manuel |  |  |  |
| 36 | Daase, Rudolph |  |  |  |
| 37 | Deppen, Jessie L. |  |  |  |
| 38 | Déjan, Edouard |  |  |  |
| 39 | Febvre-Longeray, Albert |  |  |  |
| 40 | Freitas, Elmira Aurora de |  |  |  |
| 41 | Friedland, Anatol |  |  |  |
| 42 | Garber, Ryan |  |  |  |
| 43 | Goldbeck, Robert |  |  |  |
| 44 | Kobylyansky, Aleksandr |  |  |  |
| 45 | Langer, Gustav |  |  |  |
| 46 | Lizogub, Aleksandr |  |  |  |
| 47 | Manzanares, Jacinto R. de |  |  |  |
| 48 | Meves, Augustus |  |  |  |
| 49 | Nolopp, Friedrich Ernst Arnold Werner |  |  |  |
| 50 | Pišna, Josef |  |  |  |
| 51 | Posca, George |  |  |  |
| 52 | Praga, J. |  |  |  |
| 53 | Resch, Johann |  |  |  |
| 54 | Rolland, Géo |  |  |  |
| 55 | Skeaf, Joseph |  |  |  |
| 56 | Stepovy, Yakiv |  |  |  |
| 57 | Teilman, Carl |  |  |  |
| 58 | Tyrrell, Stephen |  |  |  |
| 59 | Villela, Cesário A. G. |  |  |  |
| 60 | Vocet, Ignác |  |  |  |
