# Trial of 50 IMSLP composer pages (2026-12-07)

Purpose A. The first request of bias_birthyear_region_2026-12-07.py (`fetch --sample`): 50 titles drawn from the 11,100 IMSLP keys of the six lists with random.Random(20261207), one API request at 2026-12-07T05:36:24+00:00 (UTC). Pages answered: 50, with content: 50.

## Fields

The pages use the template `{{#fte:person ...}}`. The birth date is in one of two fields:

- `|Born Year=...|Born Month=...|Born Day=...` (and the same for Died): field present on 48 pages, filled on 35;
- a free-text `|Birth Date=...` (with `|Death Date=...`): present on 3 pages, filled on 2;
- both fields present: 1 pages.

A separate field `|Flourished=...` holds the years of activity. It is not a birth year; this round uses it only to count pages whose only date is a flourished date.

## Forms seen in the trial

| Composer page | Field used | Value | Flourished | Class | Year |
|---|---|---|---|---|---|
| Allen, Henry A. | (none) |  | 1844-1850 | fl. only |  |
| Artaud, Émile | Born Year | 1849 |  | exact year | 1849 |
| Bello, Leocádio Alexandrino | (none) |  | late 19th-century | fl. only |  |
| Bořkovec, Pavel | Born Year | 1894 |  | exact year | 1894 |
| Brassin, H. | (none) |  | 1889 | fl. only |  |
| Bunting, Edward | Born Year | 1773 |  | exact year | 1773 |
| Cage, John | Born Year | 1912 |  | exact year | 1912 |
| Chitty, Gina Ismene | (none) |  |  | no birth year |  |
| Christen, Robert | (none) |  | ca.1860 | fl. only |  |
| Cooper, Ethel | Born Year | 1871 |  | exact year | 1871 |
| Corini, Giovanni | Born Year | 1805 |  | exact year | 1805 |
| Costa, João Xavier D. | (none) |  | 1906 | fl. only |  |
| Cruz, Antonio de la | Born Year | 1825 |  | exact year | 1825 |
| Elsen, L. | Born Year | 1835 |  | exact year | 1835 |
| Eschmann, Johann Carl | Born Year | 1826 |  | exact year | 1826 |
| Fasch, Karl Friedrich Christian | Born Year | 1736 |  | exact year | 1736 |
| Freire Jr., Francisco José | Born Year | 1881 |  | exact year | 1881 |
| Gautier, Léonard | Born Year | 1866 |  | exact year | 1866 |
| Gomes, Sant'Anna | Born Year | 1834 |  | exact year | 1834 |
| Guillemin, Justin | (none) |  | 1850s | fl. only |  |
| Hauptmann, Otto | (none) |  | 1885 | fl. only |  |
| Hillemacher, Lucien Joseph Edouard | Born Year | 1860 |  | exact year | 1860 |
| Howe, Mary | Born Year | 1882 |  | exact year | 1882 |
| Janáček, Leoš | Born Year | 1854 |  | exact year | 1854 |
| Jäkel, Paul | (none) |  | 1902 | fl. only |  |
| Kichler, Martin | (none) |  | 1825-1835 | fl. only |  |
| Ling, William Thomas | (none) |  | 1825-1840 | fl. only |  |
| Marschner, Heinrich | Born Year | 1795 |  | exact year | 1795 |
| Maschera, Florentio | Birth Date | ca.1541 |  | c. year | 1541 |
| Mueller Jr., Franz | Birth Date | fl.1872 |  | fl. only |  |
| Pennington, S. B. | (none) |  | 1907-1925 | fl. only |  |
| Platts, James | (none) |  | 1785-1838 | fl. only |  |
| Saboohi, Ehsan | Born Year | 1981 |  | exact year | 1981 |
| Sachs, Julius | Born Year | 1830 |  | exact year | 1830 |
| Stokes, Nellie M. | Born Year | 1880 |  | exact year | 1880 |
| Strater, Tillmann | Born Year | 1870 |  | exact year | 1870 |
| Terschak, Adolf | Born Year | 1832 |  | exact year | 1832 |
| Tokubi, Yasuzumi | Born Year | 1958 |  | exact year | 1958 |
| Urspruch, Anton | Born Year | 1850 |  | exact year | 1850 |
| Vladigerov, Pancho Haralanov | Born Year | 1899 |  | exact year | 1899 |
| Vollstedt, Robert | Born Year | 1854 |  | exact year | 1854 |
| Wagenaar, Bernard | Born Year | 1894 |  | exact year | 1894 |
| Walthew, Richard Henry | Born Year | 1872 |  | exact year | 1872 |
| Wang, Che-Yuan | Born Year | 2000 |  | exact year | 2000 |
| Weinzierl, Max Ritter von | Born Year | 1841 |  | exact year | 1841 |
| Wendl, Karl | Born Year | 1868 |  | exact year | 1868 |
| Werkhoven, Frederik van | Born Year | 1886 |  | exact year | 1886 |
| Wild, Hortense | Born Year | 1814 |  | exact year | 1814 |
| Wilson, Grenville Dean | Born Year | 1833 |  | exact year | 1833 |
| You, Seung Ha | Born Year | 1986 |  | exact year | 1986 |

Classes: exact year 35; c. year 1; fl. only 13; no birth year 1.

Forms in a birth field other than a plain year: `ca.1541` in Birth Date; `fl.1872` in Birth Date. Values of `Flourished` on pages without a birth year: `1785-1838`; `1825-1835`; `1825-1840`; `1844-1850`; `1850s`; `1885`; `1889`; `1902`; `1906`; `1907-1925`; `ca.1860`; `late 19th-century`. The reading rules for the full run are in the main report.
