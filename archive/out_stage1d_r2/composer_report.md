# Composer alignment report（阶段 1 脚本自动生成）

overrides：读取 E:\MusicBrainz 5th November Database\overrides\composer_overrides.csv：0 条非空记录；应用 0 条，未应用 0 条（见 composer_overrides_log.csv）。

## IMSLP
- 作曲家 key 总数：10,492
- 有 mb_gid 的 key：2,930（高置信度 2,894，低置信度 36）
- 排除 key / 行：7 / 378
- 行加权覆盖率（排除项不计入分母）：高置信度 25,905/53,825 (48.13%)；高加低 26,069/53,825 (48.43%)
- method 数量：{'alias': 24, 'alias_unverified': 22, 'alias_unverified_year_conflict': 2, 'ambiguous_unresolved': 24, 'excluded_non_person': 7, 'imslp_url': 2272, 'imslp_url_ambiguous': 7, 'name': 32, 'name_year_conflict': 1, 'sort_name': 559, 'sort_name_year_conflict': 11, 'unmatched': 7531}

### n_rows 分层命中率（有 mb_gid，高加低）
- 1：988/5,347 (18.48%)
- 2 到 9：1,306/3,992 (32.72%)
- 10 到 99：611/1,109 (55.09%)
- 100 以上：25/37 (67.57%)

### 没有 mb_gid 的作曲家（按 n_rows 降序，前 50）

- `Simpson, Cameron Lee`：987 行，method=unmatched，no_artist
- `Cavalcanti, Aurélio`：212 行，method=unmatched，no_artist
- `Maylath, Henry`：177 行，method=unmatched，no_artist
- `Wolff, Édouard`：166 行，method=unmatched，no_artist
- `Zhang, Shuwen`：151 行，method=unmatched，no_artist
- `Novegno, Roberto`：146 行，method=unmatched，no_artist
- `Beatty, Stephen W.`：138 行，method=unmatched，no_artist
- `Croisez, Alexandre`：118 行，method=unmatched，no_artist
- `Kimberling, Clark`：115 行，method=unmatched，no_artist
- `Stankovych, Tatiana`：112 行，method=unmatched，no_artist
- `Bachlund, Gary`：111 行，method=unmatched，no_artist
- `Pevenage, Carl Van`：111 行，method=unmatched，no_artist
- `Bellak, James`：96 行，method=unmatched，no_artist
- `Carvalho, Carlos T. de`：96 行，method=unmatched，no_artist
- `Marcoux, Jean-François`：93 行，method=unmatched，no_artist
- `Allard, Michel`：92 行，method=unmatched，artist_without_works
- `Teilman, Christian`：92 行，method=unmatched，no_artist
- `Parodi Ortega, Luis Félix`：89 行，method=unmatched，no_artist
- `Barradas, Carmen`：87 行，method=unmatched，artist_without_works
- `Rondeau, Michel`：87 行，method=unmatched，no_artist
- `Lamothe, Georges`：86 行，method=unmatched，no_artist
- `Lack, Théodore`：83 行，method=unmatched，artist_without_works
- `Fiedorowicz, Natan`：82 行，method=unmatched，no_artist
- `Alario Del Río, Víctor Alberto`：81 行，method=unmatched，no_artist
- `Simpson, Daniel Léo`：78 行，method=unmatched，no_artist
- `Carbajo, Víctor`：76 行，method=unmatched，no_artist
- `Tavares, Luciano`：75 行，method=unmatched，no_artist
- `Bachmann, Georges`：72 行，method=unmatched，no_artist
- `Gorochnaya, Vasilisa`：71 行，method=unmatched，no_artist
- `David, Adolphe`：70 行，method=unmatched，no_artist
- `Cramer, Henri`：68 行，method=unmatched，no_artist
- `Mourey, Colette`：66 行，method=unmatched，no_artist
- `Tonoli, Giampietro`：66 行，method=unmatched，no_artist
- `Chavagnat, Edouard`：65 行，method=unmatched，no_artist
- `Tupinambá, Marcelo`：65 行，method=unmatched，no_artist
- `Schubert, Camille`：64 行，method=unmatched，no_artist
- `Mullen, Alfred Frederic`：63 行，method=unmatched，no_artist
- `Neustedt, Charles`：63 行，method=unmatched，no_artist
- `Pachman, Jason L.`：58 行，method=unmatched，no_artist
- `Costa Nogueras, Vicente`：56 行，method=unmatched，no_artist
- `Gerber, Edward Enrico`：56 行，method=unmatched，no_artist
- `Johnson, Charles Leslie`：56 行，method=unmatched，no_artist
- `Labrecque, Samuel`：56 行，method=unmatched，no_artist
- `Nowakowski, Józef`：56 行，method=unmatched，no_artist
- `Turchetto, Andrea`：55 行，method=unmatched，no_artist
- `Clérice, Justin`：54 行，method=unmatched，no_artist
- `Minh, Lê Đức Bảo`：54 行，method=unmatched，no_artist
- `Plante, Cyril`：54 行，method=unmatched，no_artist
- `Cruz, Antonio de la`：53 行，method=unmatched，artist_without_works
- `Dovicchi, João Cândido`：53 行，method=unmatched，no_artist

### 随机 30 个有 mb_gid 的样本

- `Ferroud, Pierre-Octave` → `Pierre-Octave Ferroud`，1900-1936，method=imslp_url，confidence=high
- `Philip, Achille` → `Achille Philip`，1878-1959，method=imslp_url，confidence=high
- `Farrenc, Louise` → `Louise Farrenc`，1804-1875，method=imslp_url，confidence=high
- `Lebeau, Alfred` → `Alfred Lebeau`，1835-1906，method=imslp_url，confidence=high
- `Gleissner, Franz` → `Franz Gleißner`，1761-1818，method=imslp_url，confidence=high
- `Silesu, Stanislao` → `Stanislao Silésu`，1883-1953，method=imslp_url，confidence=high
- `Casadesus, Robert` → `Robert Casadesus`，1899-1972，method=sort_name，confidence=high
- `Gheyn, Matthias van den` → `Matthias van den Gheyn`，1721-1785，method=imslp_url，confidence=high
- `Meder, Johann Gabriel` → `Jean Gabriel Meder`，1729-1805，method=imslp_url，confidence=high
- `Kraus, Joseph Martin` → `Joseph Martin Kraus`，1756-1792，method=imslp_url，confidence=high
- `Douglass, John Thomas` → `John Thomas Douglass`，1847-1886，method=imslp_url，confidence=high
- `Niewiadomski, Stanisław` → `Stanisław Niewiadomski`，1859-1936，method=sort_name，confidence=high
- `Rimsky-Korsakov, Nikolay` → `Николай Андреевич Римский‐Корсаков`，1844-1908，method=imslp_url，confidence=high
- `Feinberg, Samuil` → `Самуил Евгеньевич Фейнберг`，1890-1962，method=imslp_url，confidence=high
- `Förster, Rudolf` → `Rudolf Förster`，1860-1894，method=sort_name，confidence=high
- `Parker, Horatio` → `Horatio Parker`，1863-1919，method=imslp_url，confidence=high
- `Mayer, Emilie` → `Emilie Mayer`，1812-1883，method=imslp_url，confidence=high
- `Mendelssohn, Felix` → `Felix Mendelssohn`，1809-1847，method=imslp_url，confidence=high
- `Arnold, Maurice` → `Maurice Arnold Strothotte`，1865-1937，method=imslp_url，confidence=high
- `Prade, Ida` → `Ida Prade`，-，method=sort_name，confidence=high
- `Horn, Kamillo` → `Kamillo Horn`，1860-1941，method=imslp_url，confidence=high
- `Brisson, Frédéric` → `Frédéric Brisson`，1821-，method=imslp_url，confidence=high
- `Rangström, Ture` → `Ture Rangström`，1884-1947，method=imslp_url，confidence=high
- `Wieck, Friedrich` → `Friedrich Wieck`，1785-1873，method=imslp_url，confidence=high
- `Wachtmann, Charles` → `Charles Wachtmann`，1820-1870，method=imslp_url，confidence=high
- `Caturla, Alejandro García` → `Alejandro García Caturla`，1906-1940，method=imslp_url，confidence=high
- `Klein, Bruno Oscar` → `Bruno Klein`，1858-1911，method=imslp_url，confidence=high
- `Ries, Ferdinand` → `Ferdinand Ries`，1784-1838，method=imslp_url，confidence=high
- `Alvarado, Alberto M.` → `Alberto M. Alvarado`，1864-1939，method=sort_name，confidence=high
- `Caldwell, Anne` → `Anne Caldwell`，1867-1936，method=imslp_url，confidence=high

## MAESTRO
- 作曲家 key 总数：60
- 有 mb_gid 的 key：33（高置信度 33，低置信度 0）
- 排除 key / 行：0 / 0
- 行加权覆盖率（排除项不计入分母）：高置信度 1,222/1,276 (95.77%)；高加低 1,222/1,276 (95.77%)
- method 数量：{'alias': 8, 'name': 25, 'roles_unresolved': 27}

### n_rows 分层命中率（有 mb_gid，高加低）
- 1：8/25 (32.00%)
- 2 到 9：11/20 (55.00%)
- 10 到 99：9/10 (90.00%)
- 100 以上：5/5 (100.00%)

### 没有 mb_gid 的作曲家（按 n_rows 降序，前 50）

- `Franz Schubert / Franz Liszt`：10 行，method=roles_unresolved，maestro_roles_unresolved
- `Pyotr Ilyich Tchaikovsky / Mikhail Pletnev`：6 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Sebastian Bach / Ferruccio Busoni`：5 行，method=roles_unresolved，maestro_roles_unresolved
- `Felix Mendelssohn / Sergei Rachmaninoff`：3 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Sebastian Bach / Franz Liszt`：3 行，method=roles_unresolved，maestro_roles_unresolved
- `Franz Liszt / Vladimir Horowitz`：2 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Sebastian Bach / Egon Petri`：2 行，method=roles_unresolved，maestro_roles_unresolved
- `Mikhail Glinka / Mily Balakirev`：2 行，method=roles_unresolved，maestro_roles_unresolved
- `Pyotr Ilyich Tchaikovsky / Sergei Rachmaninoff`：2 行，method=roles_unresolved，maestro_roles_unresolved
- `Richard Wagner / Franz Liszt`：2 行，method=roles_unresolved，maestro_roles_unresolved
- `Charles Gounod / Franz Liszt`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Franz Liszt / Camille Saint-Saëns`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Franz Schubert / Leopold Godowsky`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Fritz Kreisler / Sergei Rachmaninoff`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Georges Bizet / Ferruccio Busoni`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Georges Bizet / Moritz Moszkowski`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Georges Bizet / Vladimir Horowitz`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Giuseppe Verdi / Franz Liszt`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Isaac Albéniz / Leopold Godowsky`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Christian Fischer / Wolfgang Amadeus Mozart`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Sebastian Bach / Myra Hess`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Johann Strauss / Alfred Grünfeld`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Niccolò Paganini / Franz Liszt`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Nikolai Rimsky-Korsakov / Sergei Rachmaninoff`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Robert Schumann / Franz Liszt`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Sergei Rachmaninoff / György Cziffra`：1 行，method=roles_unresolved，maestro_roles_unresolved
- `Sergei Rachmaninoff / Vyacheslav Gryaznov`：1 行，method=roles_unresolved，maestro_roles_unresolved

### 随机 30 个有 mb_gid 的样本

- `George Frideric Handel` → `George Frideric Handel`，1685-1759，method=name，confidence=high
- `Wolfgang Amadeus Mozart` → `Wolfgang Amadeus Mozart`，1756-1791，method=name，confidence=high
- `George Enescu` → `George Enescu`，1881-1955，method=name，confidence=high
- `Nikolai Medtner` → `Николай Карлович Метнер`，1880-1951，method=alias，confidence=high
- `Mily Balakirev` → `Милий Алексеевич Балакирев`，1837-1910，method=alias，confidence=high
- `Edvard Grieg` → `Edvard Grieg`，1843-1907，method=name，confidence=high
- `Johannes Brahms` → `Johannes Brahms`，1833-1897，method=name，confidence=high
- `Carl Maria von Weber` → `Carl Maria von Weber`，1786-1826，method=name，confidence=high
- `Modest Mussorgsky` → `Модест Петрович Мусоргский`，1839-1881，method=alias，confidence=high
- `Orlando Gibbons` → `Orlando Gibbons`，1583-1625，method=name，confidence=high
- `Sergei Rachmaninoff` → `Сергей Васильевич Рахманинов`，1873-1943，method=alias，confidence=high
- `Frédéric Chopin` → `Fryderyk Chopin`，1810-1849，method=alias，confidence=high
- `César Franck` → `César Franck`，1822-1890，method=name，confidence=high
- `Isaac Albéniz` → `Isaac Albéniz`，1860-1909，method=name，confidence=high
- `Johann Pachelbel` → `Johann Pachelbel`，1653-1706，method=name，confidence=high
- `Domenico Scarlatti` → `Domenico Scarlatti`，1685-1757，method=name，confidence=high
- `Percy Grainger` → `Percy Grainger`，1882-1961，method=name，confidence=high
- `Pyotr Ilyich Tchaikovsky` → `Пётр Ильич Чайковский`，1840-1893，method=alias，confidence=high
- `Johann Sebastian Bach` → `Johann Sebastian Bach`，1685-1750，method=name，confidence=high
- `Henry Purcell` → `Henry Purcell`，1659-1695，method=name，confidence=high
- `Alban Berg` → `Alban Berg`，1885-1935，method=name，confidence=high
- `Felix Mendelssohn` → `Felix Mendelssohn`，1809-1847，method=name，confidence=high
- `Claude Debussy` → `Claude Debussy`，1862-1918，method=name，confidence=high
- `Alexander Scriabin` → `Александр Николаевич Скрябин`，1872-1915，method=alias，confidence=high
- `Leoš Janáček` → `Leoš Janáček`，1854-1928，method=name，confidence=high
- `Muzio Clementi` → `Muzio Clementi`，1752-1832，method=name，confidence=high
- `Joseph Haydn` → `Joseph Haydn`，1732-1809，method=name，confidence=high
- `Robert Schumann` → `Robert Schumann`，1810-1856，method=name，confidence=high
- `Antonio Soler` → `Padre Antonio Soler`，1729-1783，method=alias，confidence=high
- `Ludwig van Beethoven` → `Ludwig van Beethoven`，1770-1827，method=name，confidence=high

## GiantMIDI
- 作曲家 key 总数：27,427
- 有 mb_gid 的 key：7,985（高置信度 7,862，低置信度 123）
- 排除 key / 行：41 / 942
- 行加权覆盖率（排除项不计入分母）：高置信度 125,539/212,614 (59.05%)；高加低 126,197/212,614 (59.35%)
- method 数量：{'alias': 48, 'alias_unverified': 102, 'alias_unverified_year_conflict': 4, 'ambiguous_unresolved': 85, 'excluded_non_person': 41, 'imslp_url': 5908, 'imslp_url_ambiguous': 19, 'name': 86, 'sort_name': 1801, 'sort_name_year_conflict': 17, 'unmatched': 19316}

### n_rows 分层命中率（有 mb_gid，高加低）
- 1：1,710/11,986 (14.27%)
- 2 到 9：3,511/10,931 (32.12%)
- 10 到 99：2,546/4,176 (60.97%)
- 100 以上：218/293 (74.40%)

### 没有 mb_gid 的作曲家（按 n_rows 降序，前 50）

- `Alburger, Mark`：200 行，method=unmatched，no_artist
- `Bachlund, Gary`：200 行，method=unmatched，no_artist
- `Beatty, Stephen W.`：200 行，method=unmatched，no_artist
- `Cavalcanti, Aurélio`：200 行，method=unmatched，no_artist
- `Donella, Valentino`：200 行，method=unmatched，no_artist
- `Gerber, Edward Enrico`：200 行，method=unmatched，no_artist
- `Hill, Malcolm`：200 行，method=unmatched，artist_without_works
- `Li, Cheng-Shiun`：200 行，method=unmatched，no_artist
- `Macchi, Claudio`：200 行，method=unmatched，no_artist
- `Marcoux, Jean-François`：200 行，method=unmatched，no_artist
- `Mekaev, Alexander`：200 行，method=unmatched，no_artist
- `Messerschmidt, Hans Jorgen`：200 行，method=unmatched，no_artist
- `Mourey, Colette`：200 行，method=unmatched，no_artist
- `Omid, Aryan`：200 行，method=unmatched，no_artist
- `Peters, Rob`：200 行，method=ambiguous_unresolved，
- `Plante, Cyril`：200 行，method=unmatched，no_artist
- `Rondeau, Michel`：200 行，method=unmatched，no_artist
- `Simpson, Cameron Lee`：200 行，method=unmatched，no_artist
- `Simpson, Daniel Léo`：200 行，method=unmatched，no_artist
- `St. Pierre, Anthony`：200 行，method=unmatched，no_artist
- `Stankovych, Tatiana`：200 行，method=unmatched，no_artist
- `Sysmoebius, Z Q`：200 行，method=unmatched，no_artist
- `Wolff, Édouard`：200 行，method=unmatched，no_artist
- `Zhang, Shuwen`：200 行，method=unmatched，no_artist
- `Tavares, Luciano`：199 行，method=unmatched，no_artist
- `Schoonenbeek, Kees`：196 行，method=unmatched，artist_without_works
- `Manookian, Jeff`：187 行，method=unmatched，artist_without_works
- `Maylath, Henry`：179 行，method=unmatched，no_artist
- `Farn, Kat`：167 行，method=unmatched，no_artist
- `Besset, Julian Raoul`：165 行，method=unmatched，no_artist
- `Brolsma, Bruce Edward`：160 行，method=unmatched，no_artist
- `Novegno, Roberto`：159 行，method=unmatched，no_artist
- `Alario Del Río, Víctor Alberto`：158 行，method=unmatched，no_artist
- `Josneau, Auguste`：157 行，method=unmatched，artist_without_works
- `Bird, Melvin Clive`：153 行，method=unmatched，no_artist
- `Leys, Peter`：153 行，method=unmatched，artist_without_works
- `Fiedorowicz, Natan`：151 行，method=unmatched，no_artist
- `Zitterbart Jr., Fidelis`：149 行，method=unmatched，no_artist
- `Kimberling, Clark`：138 行，method=unmatched，no_artist
- `Cattaneo, Pietro`：130 行，method=unmatched，no_artist
- `Parodi Ortega, Luis Félix`：130 行，method=unmatched，no_artist
- `Turchetto, Andrea`：128 行，method=unmatched，no_artist
- `Zintl, Frank`：126 行，method=unmatched，no_artist
- `Tucker, Henry L.`：125 行，method=unmatched，no_artist
- `Xavier, José Maria`：124 行，method=unmatched，no_artist
- `Croisez, Alexandre`：123 行，method=unmatched，no_artist
- `Pevenage, Carl Van`：123 行，method=unmatched，no_artist
- `Carbajo, Víctor`：121 行，method=unmatched，no_artist
- `León Egea, Ramón`：120 行，method=unmatched，no_artist
- `Argentesi, Dario`：117 行，method=unmatched，no_artist

### 随机 30 个有 mb_gid 的样本

- `Daly, Joseph M.` → `Joseph M. Daly`，-，method=sort_name，confidence=high
- `Schauroth, Delphine von` → `Delphine von Schauroth`，1813-1887，method=imslp_url，confidence=high
- `Labelle, Jean-Baptiste` → `Jean-Baptiste Labelle`，1825-1898，method=sort_name，confidence=high
- `Cui, César` → `Цезарь Антонович Кюи`，1835-1918，method=imslp_url，confidence=high
- `Guézec, Jean-Pierre` → `Jean-Pierre Guézec`，1934-1971，method=sort_name，confidence=high
- `Sherman, Terry` → `Terry Sherman`，-，method=sort_name，confidence=high
- `Reiche, Gottfried` → `Gottfried Reiche`，1667-1734，method=imslp_url，confidence=high
- `Trabaci, Giovanni Maria` → `Giovanni Maria Trabaci`，1575-1647，method=imslp_url，confidence=high
- `Duchambge, Pauline` → `Pauline Duchambge`，1778-1858，method=imslp_url，confidence=high
- `Würz, Robert` → `Robert Würz`，-，method=sort_name，confidence=high
- `Michałowski, Aleksander` → `Aleksander Michałowski`，1851-1938，method=imslp_url，confidence=high
- `Braga, Ernani` → `Ernani Braga`，1888-1948，method=sort_name，confidence=high
- `Tourbié, Richard` → `Richard Tourbié`，1867-1943，method=imslp_url，confidence=high
- `Rosenthal, Moriz` → `Moriz Rosenthal`，1862-1946，method=sort_name，confidence=high
- `Doucet, Clément` → `Clément Doucet`，1895-1950，method=sort_name，confidence=high
- `Huss, Henry Holden` → `Henry Holden Huss`，1862-1953，method=imslp_url，confidence=high
- `Godfrey, Adolphus Frederick` → `Fred Godfrey`，1837-1882，method=alias_unverified，confidence=low
- `Christiné, Henri` → `Henri Christiné`，1867-1941，method=imslp_url，confidence=high
- `Schjelderup, Mon` → `Mon Schjelderup`，1874-1934，method=imslp_url，confidence=high
- `Kirkpatrick, William J.` → `William James Kirkpatrick`，1838-1921，method=alias，confidence=high
- `Lindberg, Oskar` → `Oskar Lindberg`，1887-1955，method=sort_name，confidence=high
- `Czibulka, Alphons` → `Alphons Czibulka`，1842-1894，method=imslp_url，confidence=high
- `Zerkovitz, Béla` → `Bela Zerkovitz`，1881-1948，method=sort_name，confidence=high
- `Desmazures, Charles` → `Charles Desmazures`，1669-1736，method=imslp_url，confidence=high
- `Kriéger, Georges` → `Georges Kriéger`，1885-1914，method=imslp_url，confidence=high
- `Huberty, Anton` → `Anton Huberty`，1722-1791，method=imslp_url，confidence=high
- `Högn, August` → `August Högn`，1878-1961，method=imslp_url，confidence=high
- `Animuccia, Giovanni` → `Giovanni Animuccia`，1520-1571，method=sort_name，confidence=high
- `Latrobe, Christian Ignatius` → `Christian Ignatius Latrobe`，1758-1836，method=imslp_url，confidence=high
- `Forestier, Joseph` → `Joseph Forestier`，1815-1882，method=imslp_url，confidence=high
