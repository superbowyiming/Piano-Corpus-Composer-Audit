# PBSCR full metadata: own MusicBrainz matching compared with the borrowed matching

Purpose A (conference presentation and thesis corpus chapter). Read only; no database, no network.

- Script: bias_pbscr_matching_compare.py (SHA-256 1e0f09ec), run 2026-11-26 19:46 (local time).
- New: out/stage1_composer/composer_map_pbscr.csv (9ce7c76b) with validation/pbscr_review.csv (1af59977, 11 rejects) applied.
- Borrowed (used until 2026-11-25): the decoded key looked up in the reviewed r3 maps of the IMSLP solo piano list, then of the GiantMIDI candidate list (2026 re-run); usable keys only.
- Unit: PBSCR composer keys without the 3 non-person keys (3,726).
- Check: validation/pbscr_review.csv equals the rejects implied by the frozen review table (same key, same MB entry, PBSCR key usable before review).

## 1. Counts

| class | keys |
|---|---|
| same MB entry | 1,698 |
| different MB entries | 0 |
| only the new method | 53 |
| only the borrowed method | 10 |
| neither | 1,965 |
| total | 3,726 |

Usable: new 1,751 (46.99%), borrowed 1,708 (45.84%).

Only the new method, by whether the key is a key of the IMSLP list or the GiantMIDI re-run (any key, matched or not):

| in IMSLP list | in GiantMIDI re-run | keys |
|---|---|---|
| no | no | 37 |
| no | yes | 15 |
| yes | yes | 1 |

## 2. Every key that differs

| class | key | new: MB name | new: years | new: method | borrowed: MB name | borrowed: years | borrowed: method | PBSCR works | work years |
|---|---|---|---|---|---|---|---|---|---|
| only the borrowed method | Burmeister, Richard |  |  | unmatched | Richard Burmeister | 1860-1944 | r2_rule1 (GiantMIDI re-run) | 1 |  |
| only the borrowed method | Coenen, Louis |  |  | unmatched | Louis Coenen | 1856-1905 | r2_rule1 (IMSLP list) | 1 |  |
| only the borrowed method | Dabney, Ford T. |  |  | unmatched | Ford Dabney | 1883-1958 | r2_rule2 (IMSLP list) | 1 |  |
| only the borrowed method | Jiménez Berroa, José Manuel |  |  | unmatched | José Manuel Jiménez Berroa | 1855-1917 | r2_rule1 (GiantMIDI re-run) | 1 |  |
| only the borrowed method | Kahnt, Gustave |  |  | unmatched | Gustave Kahnt | 1848-1923 | r2_rule1 (GiantMIDI re-run) | 1 |  |
| only the borrowed method | Kronke, Emil |  |  | unmatched | Emil Kronke | 1865-1938 | r2_rule1 (IMSLP list) | 3 |  |
| only the borrowed method | Pease, Alfred Humphries |  |  | unmatched | Alfred Pease | 1838-1882 | r2_rule2 (GiantMIDI re-run) | 2 |  |
| only the borrowed method | Szopski, Felicjan |  |  | unmatched | Felicjan Szopski | 1865-1939 | r3_review_accept (IMSLP list) | 2 |  |
| only the borrowed method | Vieuxtemps, Lucien |  |  | unmatched | Lucien Vieuxtemps | 1828-1901 | r2_rule1 (IMSLP list) | 1 |  |
| only the borrowed method | Ximénez, José |  |  | alias_unverified | Jusepe Ximénez | 1600-1672 | alias (GiantMIDI re-run) | 1 |  |
| only the new method | Adams, Arthur | Arthur Adams | 1943- | sort_name |  |  |  | 4 |  |
| only the new method | Alexander, Alfred | Alfred Alexander | 1882-1941 | r2_rule1 |  |  |  | 1 | 1891-1891 |
| only the new method | Bach, August Wilhelm | August Wilhelm Bach | 1796-1869 | imslp_url |  |  |  | 1 |  |
| only the new method | Badajoz, João de | João de Badajoz | - | sort_name |  |  |  | 1 |  |
| only the new method | Baena, Gonzalo de | Gonzalo de Baena | 1476-1540 | r2_rule1 |  |  |  | 1 | 1540-1540 |
| only the new method | Barbier, Jules | Jules Barbier | 1825-1901 | imslp_url |  |  |  | 1 | 1841-1841 |
| only the new method | Basurto, Juan García de | Juan García de Basurto | -1548 | imslp_url |  |  |  | 1 |  |
| only the new method | Bischoff, Hans | Hans Bischoff | 1852-1889 | imslp_url |  |  |  | 1 |  |
| only the new method | Bocklet, Carl Maria von | Carl Maria von Bocklet | 1801-1881 | imslp_url |  |  |  | 1 |  |
| only the new method | Bremner, Robert | Robert Bremner | 1713-1789 | sort_name |  |  |  | 1 | 1765-1765 |
| only the new method | Browne, William | William Browne | 1590-1645 | r2_rule1 |  |  |  | 1 | 1617-1617 |
| only the new method | Bunel, Gabriel | Gabriel Bunel | 1871-1913 | sort_name |  |  |  | 2 | 1909-1922 |
| only the new method | Candeille, Pierre-Joseph | Pierre-Joseph Candeille | 1744-1827 | imslp_url |  |  |  | 1 |  |
| only the new method | Carl, William Crane | William Crane Carl | 1865-1936 | imslp_url |  |  |  | 3 | 1898-1919 |
| only the new method | Chaudoir, Felix | Félix Chaudoir | 1856-1904 | sort_name |  |  |  | 2 | 1887-1889 |
| only the new method | Chauvin, Louis | Louis Chauvin | 1881-1908 | imslp_url |  |  |  | 1 |  |
| only the new method | Cutler, Henry Stephen | Henry Stephen Cutler | 1825-1902 | r2_rule1 |  |  |  | 1 | 1879-1879 |
| only the new method | Danzi, Margarethe | Maria Margarethe Danzi | 1768-1800 | imslp_url |  |  |  | 1 |  |
| only the new method | De Koster, Charles | Charles De Koster | 1885-1939 | r2_rule1 |  |  |  | 2 | 1911-1911 |
| only the new method | Driffill, William Ralph | William Ralph Driffill | 1870-1922 | r2_rule1 |  |  |  | 2 | 1905-1910 |
| only the new method | Evans, D. Emlyn | David Emlyn Evans | 1843-1913 | alias |  |  |  | 1 | 1875-1875 |
| only the new method | Flagler, Isaac Van Vleck | Isaac Van Vleck Flagler | 1842-1909 | r2_rule1 |  |  |  | 4 | 1887-1895 |
| only the new method | Fricker, Herbert A. | Herbert A. Fricker | 1868-1943 | r2_rule1 |  |  |  | 3 | 1906-1910 |
| only the new method | Geissler, Carl | Carl Geißler | 1802-1869 | r2_rule1 |  |  |  | 3 | 1835-1835 |
| only the new method | Hartmann, Ludwig | Ludwig Hartmann | 1881-1967 | r2_rule1 |  |  |  | 1 | 1906-1906 |
| only the new method | Hayden, Scott | Scott Hayden | 1882-1915 | imslp_url |  |  |  | 3 |  |
| only the new method | Hillemacher, Lucien Joseph Edouard | Lucien Hillemacher | 1860-1909 | imslp_url |  |  |  | 2 |  |
| only the new method | Huglmann, Joseph | Joseph Huglmann | 1768- | imslp_url |  |  |  | 1 |  |
| only the new method | Jepson, Harry Benjamin | Harry Benjamin Jepson | 1870-1952 | r2_rule1 |  |  |  | 2 | 1913-1913 |
| only the new method | Kern, Carl August | Carl August Kern | 1836-1897 | r2_rule1 |  |  |  | 1 | 1882-1882 |
| only the new method | Kerzkowsky, Joseph | Joseph Kerzkowsky | 1791- | imslp_url |  |  |  | 1 |  |
| only the new method | Lannoy, Eduard von | Henri Eduard Joseph de Lannoy | 1787-1825 | imslp_url |  |  |  | 1 |  |
| only the new method | Lefroid de Méreaux, Nicolas-Jean | Nicolas-Jean Lefroid de Méreaux | 1745-1797 | imslp_url |  |  |  | 1 |  |
| only the new method | Lopuska, Helena | Helena Łopuska | 1887-1920 | imslp_url |  |  |  | 1 |  |
| only the new method | Macfarlane, Will C. | Will C. MacFarlane | 1870-1945 | r2_rule1 |  |  |  | 6 | 1907-1917 |
| only the new method | Mascheroni, Edoardo | Edoardo Mascheroni | 1859-1941 | sort_name |  |  |  | 1 |  |
| only the new method | Moyreau, Christophe | Christophe Moyreau | 1700-1774 | imslp_url |  |  |  | 1 | 1753-1753 |
| only the new method | Pellegrini, Vincenzo | Vincenzo Pellegrini | 1562-1630 | r2_rule1 |  |  |  | 2 | 1599-1599 |
| only the new method | Raison, André | André Raison | 1650-1719 | imslp_url |  |  |  | 3 | 1688-1688 |
| only the new method | Roberday, François | François Roberday | 1624-1680 | imslp_url |  |  |  | 3 | 1660-1660 |
| only the new method | Roger, Estienne | Estienne Roger | 1665-1722 | imslp_url |  |  |  | 1 | 1706-1706 |
| only the new method | Rossini, Gioacchino | Gioachino Rossini | 1792-1868 | imslp_url |  |  |  | 2 | 1850-1880 |
| only the new method | Rozsavolgyi, Mark | Rózsavölgyi Márk | 1789-1848 | imslp_url |  |  |  | 1 |  |
| only the new method | Sancho, Ignatius | Ignatius Sancho | 1729-1780 | imslp_url |  |  |  | 1 | 1779-1779 |
| only the new method | Schoberlechner, Franz | Franz de Paula Jakob Schoberlechner | 1797-1843 | imslp_url |  |  |  | 1 |  |
| only the new method | Speth, Johann | Johannes Speth | 1664- | imslp_url |  |  |  | 2 |  |
| only the new method | Stebbins, Charles Albert | Charles Albert Stebbins | 1874-1958 | r2_rule1 |  |  |  | 4 | 1905-1905 |
| only the new method | Sveinbjörnsson, Sveinbjörn | Sveinbjörn Sveinbjörnsson | 1847-1927 | imslp_url |  |  |  | 4 | 1872-1895 |
| only the new method | Turner, William | William Turner | 1651-1740 | imslp_url |  |  |  | 1 |  |
| only the new method | Van Durme, Oscar | Oscar Van Durme | 1867-1925 | r2_rule1 |  |  |  | 2 | 1914-1914 |
| only the new method | Weitzmann, Carl Friedrich | Carl Friedrich Weitzmann | 1808-1880 | imslp_url |  |  |  | 1 |  |
| only the new method | Winkler, Louis | Louis Winkler | -1886 | imslp_url |  |  |  | 1 |  |
| only the new method | Zahn, Johannes | Johannes Zahn | 1817-1895 | imslp_url |  |  |  | 1 | 1859-1859 |

## 3. Keys for review (37): only the new method, and in neither the IMSLP list nor the GiantMIDI re-run

Also written to out/bias_chapter/pbscr_new_only_for_review.csv with empty judgement and note columns.

| key | PBSCR works | work years | MB name | MB years | MB area | MB composer works | method | variant |
|---|---|---|---|---|---|---|---|---|
| Adams, Arthur | 4 |  | Arthur Adams | 1943- | United States | 6 | sort_name |  |
| Bach, August Wilhelm | 1 |  | August Wilhelm Bach | 1796-1869 | Germany | 3 | imslp_url |  |
| Badajoz, João de | 1 |  | João de Badajoz | - | Spain | 2 | sort_name |  |
| Baena, Gonzalo de | 1 | 1540-1540 | Gonzalo de Baena | 1476-1540 |  | 0 | r2_rule1 | name |
| Barbier, Jules | 1 | 1841-1841 | Jules Barbier | 1825-1901 | France | 0 | imslp_url |  |
| Basurto, Juan García de | 1 |  | Juan García de Basurto | -1548 | Spain | 0 | imslp_url |  |
| Bischoff, Hans | 1 |  | Hans Bischoff | 1852-1889 | Germany | 0 | imslp_url |  |
| Bocklet, Carl Maria von | 1 |  | Carl Maria von Bocklet | 1801-1881 | Austria | 0 | imslp_url |  |
| Bremner, Robert | 1 | 1765-1765 | Robert Bremner | 1713-1789 | United Kingdom | 2 | sort_name |  |
| Bunel, Gabriel | 2 | 1909-1922 | Gabriel Bunel | 1871-1913 | Paris | 1 | sort_name |  |
| Candeille, Pierre-Joseph | 1 |  | Pierre-Joseph Candeille | 1744-1827 | France | 0 | imslp_url |  |
| Carl, William Crane | 3 | 1898-1919 | William Crane Carl | 1865-1936 | United States | 0 | imslp_url |  |
| Chaudoir, Felix | 2 | 1887-1889 | Félix Chaudoir | 1856-1904 | France | 2 | sort_name |  |
| Chauvin, Louis | 1 |  | Louis Chauvin | 1881-1908 | United States | 1 | imslp_url |  |
| Danzi, Margarethe | 1 |  | Maria Margarethe Danzi | 1768-1800 | Germany | 0 | imslp_url |  |
| Hayden, Scott | 3 |  | Scott Hayden | 1882-1915 | United States | 4 | imslp_url |  |
| Hillemacher, Lucien Joseph Edouard | 2 |  | Lucien Hillemacher | 1860-1909 | France | 6 | imslp_url |  |
| Huglmann, Joseph | 1 |  | Joseph Huglmann | 1768- | Austria | 0 | imslp_url |  |
| Kerzkowsky, Joseph | 1 |  | Joseph Kerzkowsky | 1791- |  | 1 | imslp_url |  |
| Lannoy, Eduard von | 1 |  | Henri Eduard Joseph de Lannoy | 1787-1825 | Austria | 0 | imslp_url |  |
| Lefroid de Méreaux, Nicolas-Jean | 1 |  | Nicolas-Jean Lefroid de Méreaux | 1745-1797 | France | 0 | imslp_url |  |
| Lopuska, Helena | 1 |  | Helena Łopuska | 1887-1920 | Poland | 1 | imslp_url |  |
| Mascheroni, Edoardo | 1 |  | Edoardo Mascheroni | 1859-1941 |  | 1 | sort_name |  |
| Moyreau, Christophe | 1 | 1753-1753 | Christophe Moyreau | 1700-1774 | France | 175 | imslp_url |  |
| Raison, André | 3 | 1688-1688 | André Raison | 1650-1719 | France | 16 | imslp_url |  |
| Roberday, François | 3 | 1660-1660 | François Roberday | 1624-1680 | France | 14 | imslp_url |  |
| Roger, Estienne | 1 | 1706-1706 | Estienne Roger | 1665-1722 | Netherlands | 0 | imslp_url |  |
| Rossini, Gioacchino | 2 | 1850-1880 | Gioachino Rossini | 1792-1868 | Italy | 2276 | imslp_url |  |
| Rozsavolgyi, Mark | 1 |  | Rózsavölgyi Márk | 1789-1848 | Hungary | 1 | imslp_url |  |
| Sancho, Ignatius | 1 | 1779-1779 | Ignatius Sancho | 1729-1780 | United Kingdom | 0 | imslp_url |  |
| Schoberlechner, Franz | 1 |  | Franz de Paula Jakob Schoberlechner | 1797-1843 | Germany | 0 | imslp_url |  |
| Speth, Johann | 2 |  | Johannes Speth | 1664- | Germany | 21 | imslp_url |  |
| Sveinbjörnsson, Sveinbjörn | 4 | 1872-1895 | Sveinbjörn Sveinbjörnsson | 1847-1927 | Iceland | 24 | imslp_url |  |
| Turner, William | 1 |  | William Turner | 1651-1740 |  | 15 | imslp_url |  |
| Weitzmann, Carl Friedrich | 1 |  | Carl Friedrich Weitzmann | 1808-1880 | Germany | 0 | imslp_url |  |
| Winkler, Louis | 1 |  | Louis Winkler | -1886 |  | 0 | imslp_url |  |
| Zahn, Johannes | 1 | 1859-1859 | Johannes Zahn | 1817-1895 | Germany | 0 | imslp_url |  |

