# 无法核对年份的配对：人数和随机样本

**服务于用途 A（语料库偏差分析）。** 只列不改：这份报告不改任何配对，清单给聊天里的 Claude 审。对照表是论文用的最终版本（2026-11-20：三张 r3 对照表套用复核修正表），和 out/bias_chapter/nationality_comparison_r3.md、era_comparison.md 相同；单位是作曲家 key，排除非人名。

- 脚本：bias_unverified_sample.py，SHA-256 前 8 位 **307b6207**；运行时间 2026-11-20 17:35。复核修正表 SHA-256 前 8 位 b052d3e4。
- 范围：usable 的配对，method 不是 imslp_url 也不是 r3_review_accept，而且年份无法核对：IMSLP 指 MB 没有出生年，或作品一个年份都解析不出（阶段 1 的 first_year）；复现表、人工核对表指来源没有出生年（"unknown" 或空；解析和年代对比第 3 节相同），或 MB 没有出生年。MAESTRO 没有年份可比，不在范围里，只在"其他来源"一列出现。
- method 按字面排除 imslp_url；imslp_url_ambiguous（同样靠 IMSLP 链接配上，只是有几个候选）不是 imslp_url，所以留在范围里，单独计数。
- 随机样本：每个来源在范围内的 key 按名字排序后，用 random.Random(20261121).sample 抽 30 个（不足 30 个就全列），再按名字排序。
- MB 作品数是 composer 关系下的作品数，录音数是署名或关系里有这位 artist 的录音数（bias_unmatched_audit.artist_counts，和 stage1_r3_report.md 的口径相同）。IMSLP 链接是 MB 里这位 artist 的 IMSLP 关系；"指向这个 key" 指链接里 Category: 后面的名字规范化后等于来源的 key（人工核对表用名字拆成的"姓, 名"）。数据库只读，用完关闭。

## 1. 按来源和 method 的人数

| 来源 | method | 人数 |
|---|---|---|
| IMSLP | sort_name | 266 |
| IMSLP | name | 18 |
| IMSLP | alias | 1 |
| IMSLP | 合计 | 285 |
| GiantMIDI 候选表（2026 年复现） | sort_name | 1077 |
| GiantMIDI 候选表（2026 年复现） | name | 57 |
| GiantMIDI 候选表（2026 年复现） | imslp_url_ambiguous | 10 |
| GiantMIDI 候选表（2026 年复现） | 合计 | 1144 |
| GiantMIDI 作者人工核对的作曲家表 | sort_name | 26 |
| GiantMIDI 作者人工核对的作曲家表 | name | 1 |
| GiantMIDI 作者人工核对的作曲家表 | 合计 | 27 |

| 来源 | usable | 其中 method 不是 imslp_url、r3_review_accept | 其中年份无法核对 | 原因 |
|---|---|---|---|---|
| IMSLP | 3,088 | 814 | 285（35.01%） | 作品一个年份都解析不出 151；MB 没有出生年 76；两边都没有 58 |
| GiantMIDI 候选表（2026 年复现） | 8,170 | 2,263 | 1,144（50.55%） | 来源没有出生年 697；两边都没有 410；MB 没有出生年 37 |
| GiantMIDI 作者人工核对的作曲家表 | 1,625 | 202 | 27（13.37%） | MB 没有出生年 16；两边都没有 8；来源没有出生年 3 |

## 2. 随机样本

### 2.1 IMSLP（范围内 285 个，随机抽 30 个）

| # | 来源的名字 | 来源的年份 | MB 名字 | MB 生卒年 | MB area | MB 作品数（composer） | MB 录音数 | n_rows | MB 的 IMSLP 链接 | 其他来源 | gid | method | 为什么无法核对 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Albrecht, Carl | 作品 1883-1883 | Carl Albrecht | - | Germany | 1 | 13 | 1 | 没有 | 复现表：Albrecht, Carl（unknown-unknown） | d8cdd9c6-0ec6-4430-bcae-e952d8d8813c | sort_name | MB 没有出生年 |
| 2 | Alcock Jr., John | 作品没有年份 | John Alcock Jr. | 1740-1791 | England | 3 | 0 | 1 | 没有 | 复现表：Alcock Jr., John（unknown-unknown） | 0a7cc8b1-b326-4f02-982d-98fdc1fe946e | name | 作品一个年份都解析不出 |
| 3 | Brown, Will M. S. | 作品没有年份 | Will M. S. Brown | - | （空） | 1 | 0 | 1 | 没有 | 复现表：Brown, Will M. S.（unknown-unknown） | 750eee6e-152c-430e-af52-6d496bf48e22 | sort_name | 两边都没有 |
| 4 | Buckley, Frederick | 作品没有年份 | Frederick Buckley | 1833-1864 | United States | 1 | 0 | 1 | 没有 | 复现表：Buckley, Frederick（unknown-unknown） | c8364138-9e50-4e74-80a1-a3d9a063eaf5 | sort_name | 作品一个年份都解析不出 |
| 5 | Burke, Joe | 作品没有年份 | Joe Burke | 1884-1950 | United States | 38 | 1 | 1 | 没有 | 复现表：Burke, Joe（1884-1950） | 6ef454bd-22bd-49f5-9bff-3953448d22bc | sort_name | 作品一个年份都解析不出 |
| 6 | Burton, John | 作品 1767-1767 | John Burton | - | United Kingdom | 10 | 11 | 1 | 没有 | 复现表：Burton, John（unknown-unknown） | 245dcdaa-c166-4996-b784-eab593148b08 | sort_name | MB 没有出生年 |
| 7 | Carter, Thomas | 作品没有年份 | Thomas Carter | 1769-1800 | Ireland | 1 | 1 | 1 | 没有 | 复现表：Carter, Thomas（unknown-unknown） | 37bb0fed-da38-44a1-9fe7-3f9c1b6cd108 | sort_name | 作品一个年份都解析不出 |
| 8 | Cook, Doc | 作品没有年份 | Doc Cook | 1891-1958 | United States | 1 | 0 | 2 | 没有 | 复现表：Cook, Doc（1891-1958） | fdc7c3a3-12a6-4976-be40-86b8c60888ce | sort_name | 作品一个年份都解析不出 |
| 9 | Dobyns, Geraldine | 作品 1907-1908 | Geraldine Dobyns | - | United States | 1 | 0 | 2 | 没有 | 复现表：Dobyns, Geraldine（unknown-unknown）；人工核对表：Geraldine Dobyns（1882-1956） | 6def1e93-b72c-436a-b868-458b51f46128 | sort_name | MB 没有出生年 |
| 10 | Dupuis, Thomas Sanders | 作品没有年份 | Thomas Sanders Dupuis | 1733-1796 | （空） | 2 | 0 | 2 | 没有 | 复现表：Dupuis, Thomas Sanders（1733-1796） | fa04e7dd-eeb8-4cdc-838e-709fdbd1aad7 | sort_name | 作品一个年份都解析不出 |
| 11 | Dušek, Jan | 作品 2007-2022 | Ján Dušek | - | （空） | 2 | 2 | 4 | 没有 | 复现表：Dušek, Jan（unknown-unknown） | 3bb62d65-063e-4266-ad0d-c7dbb513a073 | sort_name | MB 没有出生年 |
| 12 | Espósito, Genaro | 作品没有年份 | Genaro Espósito | 1886-1944 | （空） | 1 | 2 | 1 | 没有 | 复现表：Espósito, Genaro（unknown-unknown） | 08b4740c-f8e2-4f94-a03f-23da4647073b | sort_name | 作品一个年份都解析不出 |
| 13 | Fano, Guido Alberto | 作品没有年份 | Guido Alberto Fano | 1875-1961 | Italy | 3 | 10 | 1 | 没有 | 复现表：Fano, Guido Alberto（1875-1961） | bdf9276a-45fe-4a43-b736-c8445d20ef20 | name | 作品一个年份都解析不出 |
| 14 | Fisher, Howard | 作品没有年份 | Howard Fisher | - | United Kingdom | 4 | 0 | 1 | 没有 | 复现表：Fisher, Howard（unknown-unknown） | 6ef1f876-16c7-4b2f-94f5-cf5a05702d47 | sort_name | 两边都没有 |
| 15 | Goldberg, Phil | 作品没有年份 | Phil Goldberg | - | （空） | 1 | 8 | 1 | 没有 | 复现表：Goldberg, Phil（unknown-unknown） | c7eb19f9-c8e7-4ee7-98b4-83302654e27f | sort_name | 两边都没有 |
| 16 | Hamilton, Gregory | 作品 1999-2014 | Gregory Hamilton | - | （空） | 1 | 2 | 2 | 没有 | 复现表：Hamilton, Gregory（unknown-unknown）；人工核对表：Gregory Hamilton（1959--） | 7153e175-9783-48d6-9423-251a2ef21d6d | sort_name | MB 没有出生年 |
| 17 | Hess, Cliff | 作品没有年份 | Cliff Hess | 1894-1959 | United States | 1 | 6 | 1 | 没有 | 复现表：Hess, Cliff（unknown-unknown） | 6cd1b58e-6edd-41db-a143-b17a3a65c369 | sort_name | 作品一个年份都解析不出 |
| 18 | Kudirka, Vincas | 作品没有年份 | Vincas Kudirka | 1858-1899 | Lithuania | 1 | 0 | 2 | 没有 | 复现表：Kudirka, Vincas（1858-1899） | b1bfa6f3-e459-4f38-909c-4842157be004 | sort_name | 作品一个年份都解析不出 |
| 19 | Mack, Cecil | 作品没有年份 | Cecil Mack | 1883-1944 | United States | 1 | 1 | 1 | 没有 | 复现表：Mack, Cecil（1873-1944） | 45ce5551-58ad-41f0-9403-6c4eb4b6d444 | sort_name | 作品一个年份都解析不出 |
| 20 | McFadden, Frank X. | 作品没有年份 | Frank X. McFadden | 1874-1912 | United States | 1 | 0 | 1 | 没有 | 复现表：McFadden, Frank X.（unknown-unknown） | 570f4a27-47df-490f-9263-50de61330fd5 | sort_name | 作品一个年份都解析不出 |
| 21 | Meyer, George W. | 作品没有年份 | George W. Meyer | 1884-1959 | United States | 16 | 1 | 2 | 没有 | 复现表：Meyer, George W.（1884-1959）；人工核对表：George W. Meyer（1884-1959） | b4824c55-a402-4023-9a21-5c1a3b5bbc4e | sort_name | 作品一个年份都解析不出 |
| 22 | Moller, Carl | 作品没有年份 | Carl Møller | 1877-1959 | （空） | 1 | 2 | 2 | 没有 | 复现表：Moller, Carl（unknown-unknown）；复现表：Möller, Carl（unknown-unknown） | 9a7b86f2-f8b6-40fd-ba34-36ef4415fbf7 | sort_name | 作品一个年份都解析不出 |
| 23 | Morales, Michael | 作品没有年份 | Michael Morales | - | （空） | 1 | 1 | 1 | 没有 | （没有） | c57939bd-788b-4179-a0f3-e5a4ae7da943 | sort_name | 两边都没有 |
| 24 | Nichols, Hal G. | 作品没有年份 | Hal G. Nichols | - | （空） | 1 | 0 | 2 | 没有 | 复现表：Nichols, Hal G.（unknown-unknown） | 3d14cbc4-36c4-4563-99f7-2a3624880dd2 | sort_name | 两边都没有 |
| 25 | Nichols, Joshua | 作品 2017-2020 | Joshua Nichols | - | （空） | 1 | 9 | 3 | 没有 | 复现表：Nichols, Joshua（unknown-unknown） | 549347f8-030e-4bc6-870d-e6f71fc4b7ee | sort_name | MB 没有出生年 |
| 26 | Norton, Nick | 作品 2013-2013 | Nick Norton | - | United States | 1 | 0 | 1 | 没有 | 复现表：Norton, Nick（unknown-unknown） | 8b701dc0-2d49-4395-a88a-f562b132f0b1 | sort_name | MB 没有出生年 |
| 27 | Paulos, Peregrino | 作品没有年份 | Peregrino Paulos | 1889-1921 | （空） | 2 | 0 | 1 | 没有 | 复现表：Paulos, Peregrino（unknown-unknown） | 736145be-64a1-4f1b-8f9e-dcf14dcd2aae | sort_name | 作品一个年份都解析不出 |
| 28 | Prade, Ida | 作品 1883-1883 | Ida Prade | - | Sweden | 1 | 0 | 1 | 没有 | 复现表：Prade, Ida（unknown-unknown） | 47278b9d-d939-4054-a30f-e85e2791962b | sort_name | MB 没有出生年 |
| 29 | Shields, Larry | 作品没有年份 | Larry Shields | 1893-1953 | United States | 7 | 81 | 2 | 没有 | 复现表：Shields, Larry（1893-1953） | b9325922-f0cc-4d14-8c82-dd4e985b667e | sort_name | 作品一个年份都解析不出 |
| 30 | Weinzierl, Max Ritter von | 作品没有年份 | Max Ritter von Weinzierl | 1841-1898 | Austria | 1 | 0 | 1 | 没有 | 复现表：Weinzierl, Max Ritter von（unknown-unknown） | d2cd062b-0223-4ab3-a266-be42f668d1ca | sort_name | 作品一个年份都解析不出 |

### 2.2 GiantMIDI 候选表（2026 年复现）（范围内 1,144 个，随机抽 30 个）

| # | 来源的名字 | 来源的年份 | MB 名字 | MB 生卒年 | MB area | MB 作品数（composer） | MB 录音数 | n_rows | MB 的 IMSLP 链接 | 其他来源 | gid | method | 为什么无法核对 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Albert, Charles d' | unknown-unknown | Charles d'Albert | 1809-1886 | （空） | 2 | 0 | 58 | 没有 | IMSLP：Albert, Charles d'（作品 1840-1882）；人工核对表：Charles d' Albert（1864-1932） | 6267b388-d839-46e4-9fcd-198105be521c | name | 来源没有出生年 |
| 2 | Carey, Joseph B. | unknown-unknown | Joseph B. Carey | - | （空） | 1 | 0 | 3 | 没有 | （没有） | 5c99b44c-33e2-4f3a-996d-105f9b24ee2e | sort_name | 两边都没有 |
| 3 | Carroll, Earl | unknown-unknown | Earl Carroll | 1937-2012 | United States | 1 | 3 | 5 | 没有 | （没有） | 2e9db41a-c6e2-4f56-9b2d-a03c874289a4 | sort_name | 来源没有出生年 |
| 4 | Carter, Thomas W. | unknown-unknown | Thomas W. Carter | - | （空） | 3 | 0 | 1 | 没有 | （没有） | 73c60435-bb60-44ad-a280-968171784b0d | sort_name | 两边都没有 |
| 5 | Cavallo, Peter | 1819-1892 | Peter Cavallo | - | （空） | 2 | 28 | 22 | 没有 | IMSLP：Cavallo, Peter（作品 1850-1896）；人工核对表：Peter Cavallo（1819-1892） | 5fdd718f-f4ad-4169-88da-e9423a6dbbdb | sort_name | MB 没有出生年 |
| 6 | Cliffe, Fred E. | unknown-unknown | Fred E. Cliffe | 1885-1957 | （空） | 6 | 0 | 1 | 没有 | （没有） | 034f16aa-2958-4fa5-9ac3-15820f6b09ce | sort_name | 来源没有出生年 |
| 7 | Dawson, John | unknown-unknown | John Dawson | 1945-2009 | United States | 9 | 144 | 1 | 没有 | （没有） | 29d59d18-89ae-4510-89a3-06105efda32c | sort_name | 来源没有出生年 |
| 8 | Fede, Innocenzo | unknown-unknown | Innocenzo Fede | - | Italy | 3 | 0 | 1 | 没有 | （没有） | f725db10-1210-4b91-8094-923a414409d9 | sort_name | 两边都没有 |
| 9 | Fox, George | unknown-unknown | George Fox | 1854-1902 | （空） | 1 | 0 | 2 | 没有 | （没有） | 2c73d3e4-350f-4fd8-8f3e-046c0aa7811e | sort_name | 来源没有出生年 |
| 10 | Friedland, Anatol | 1881-1938 | Anatol Friedland | - | （空） | 1 | 0 | 8 | 没有 | IMSLP：Friedland, Anatol（作品没有年份） | 18c9d4b0-6b63-4dbb-a32a-9687c3e0f771 | sort_name | MB 没有出生年 |
| 11 | Galilei, Galileo | unknown-unknown | Galileo Galilei | 2007- | Japan | 16 | 249 | 1 | 没有 | （没有） | 360072f9-b469-4ede-a13b-feb403ec0d7f | name | 来源没有出生年 |
| 12 | Gardner, Oscar | unknown-unknown | Oscar Gardner | - | （空） | 1 | 0 | 2 | 没有 | （没有） | 476efaf4-c8a8-495d-a3b7-b4164ad25d64 | sort_name | 两边都没有 |
| 13 | Ghavidel, Ata | unknown-unknown | Ata Ghavidel | 1988- | Iran | 1 | 0 | 3 | 没有 | IMSLP：Ghavidel, Ata（作品 2018-2018）；人工核对表：Ata Ghavidel（1320-1360） | 3f9706be-30dd-40c5-bbc3-5658b74f9c34 | sort_name | 来源没有出生年 |
| 14 | Handley, John J. | unknown-unknown | John J. Handley | - | （空） | 1 | 0 | 1 | 没有 | （没有） | 4b9e404d-a352-4d5f-80f6-1fd5c637665b | sort_name | 两边都没有 |
| 15 | Horváth, Attila | unknown-unknown | Attila Horváth | - | （空） | 9 | 9 | 1 | 没有 | （没有） | ea65fde2-6c48-438c-b556-8c249567d24e | sort_name | 两边都没有 |
| 16 | Jones, Alex | unknown-unknown | Alex Jones | - | （空） | 15 | 20 | 2 | 没有 | （没有） | f85d71e7-cdbf-40b4-9dff-a66c27c21e88 | sort_name | 两边都没有 |
| 17 | Larrieu, Albert | unknown-unknown | Albert Larrieu | - | （空） | 3 | 0 | 6 | 没有 | （没有） | 58f2dc60-c47b-4814-b4d5-7f0617d64f29 | sort_name | 两边都没有 |
| 18 | Mele, Giovanni Battista | unknown-unknown | Giovanni Battista Mele | 1701-1752 | Italy | 1 | 1 | 2 | 没有 | （没有） | 8fbe6d19-0058-43da-b5dd-fc34ad2494db | sort_name | 来源没有出生年 |
| 19 | Montgomery, William Henry | unknown-unknown | William Henry Montgomery | 1811-1886 | （空） | 1 | 0 | 5 | 没有 | IMSLP：Montgomery, William Henry（作品 1856-1875） | 9ca431da-b0ab-475e-a587-2a1d4ceef1e0 | sort_name | 来源没有出生年 |
| 20 | Moss, John | unknown-unknown | John Moss | 1948-2010 | United States | 1 | 4 | 16 | 没有 | （没有） | bfe96745-802c-47bf-99d2-cdb615be28d5 | sort_name | 来源没有出生年 |
| 21 | Murray, Fred | unknown-unknown | Fred Murray | - | （空） | 2 | 0 | 1 | 没有 | （没有） | 4d1b5649-ebbb-4af6-83fc-c228b0c0fc69 | sort_name | 两边都没有 |
| 22 | Møller, Carl Christian | unknown-unknown | Carl Christian Møller | 1823-1893 | Copenhagen | 1 | 0 | 4 | 没有 | IMSLP：Møller, Carl Christian（作品 1875-1875） | b09c1c69-fe13-42fd-a5e7-ed460685c5ff | sort_name | 来源没有出生年 |
| 23 | Müller, J. | unknown-unknown | J. Müller | - | （空） | 1 | 0 | 1 | 没有 | （没有） | 4f2064c9-51a3-4cb7-bf89-9f8c1011791d | sort_name | 两边都没有 |
| 24 | Niggli, Friedrich | unknown-unknown | Friedrich Niggli | 1875-1959 | Switzerland | 1 | 0 | 1 | 没有 | （没有） | 17ac31f5-5316-48c5-8c9d-55c8341ef9d9 | sort_name | 来源没有出生年 |
| 25 | Noli, Juan | unknown-unknown | Juan Noli | 1896-1960 | （空） | 2 | 0 | 2 | 没有 | IMSLP：Noli, Juan（作品没有年份） | 061115dc-95ce-4baf-9017-69cc9c660ded | sort_name | 来源没有出生年 |
| 26 | Oliver, Herbert | unknown-unknown | Herbert Oliver | - | （空） | 7 | 0 | 2 | 没有 | IMSLP：Oliver, Herbert（作品没有年份） | 34dd4e88-94ce-4b0c-a486-b9060ac2df7c | sort_name | 两边都没有 |
| 27 | Phillips, A. Fred | unknown-unknown | A. Fred Phillips | 1890-1956 | United States | 3 | 0 | 6 | 没有 | IMSLP：Phillips, A. Fred（作品没有年份） | 32a63db2-e568-4bdf-b3c9-98fc643b8e54 | sort_name | 来源没有出生年 |
| 28 | Rachel, Giuseppe | unknown-unknown | Giuseppe Rachel | - | （空） | 1 | 0 | 1 | 没有 | （没有） | 37a5106f-4abd-4ead-8f77-a87cf7533e92 | sort_name | 两边都没有 |
| 29 | Silva, Cayetano Alberto | unknown-unknown | Cayetano Alberto Silva | 1868-1920 | （空） | 2 | 0 | 1 | 没有 | IMSLP：Silva, Cayetano Alberto（作品 1901-1901） | 397740d3-871d-4657-b908-2b1e82e5dc4e | sort_name | 来源没有出生年 |
| 30 | Vitier, Jose Maria | unknown-unknown | José María Vitier | 1954- | Cuba | 4 | 85 | 1 | 没有 | IMSLP：Vitier, Jose Maria（作品 2018-2018） | b0f91508-62ed-473e-8fe1-748b488b76d4 | sort_name | 来源没有出生年 |

### 2.3 GiantMIDI 作者人工核对的作曲家表（范围内 27 个，不足 30 个，全部列出）

| # | 来源的名字 | 来源的年份 | MB 名字 | MB 生卒年 | MB area | MB 作品数（composer） | MB 录音数 | n_rows | MB 的 IMSLP 链接 | 其他来源 | gid | method | 为什么无法核对 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A. Emmett Adams | unknown-unknown | A. Emmett Adams | 1889-1938 | Australia | 1 | 1 | （无） | 没有 | 复现表：Adams, A. Emmett（unknown-unknown） | bdc4b263-6a3f-46bc-a8a4-6bde1026efa8 | sort_name | 来源没有出生年 |
| 2 | A. S. Sweet | unknown-unknown | A. S. Sweet | - | （空） | 1 | 0 | （无） | 没有 | IMSLP：Sweet, A. S.（作品 1883-1889）；复现表：Sweet, A. S.（unknown-unknown） | f684d232-54cb-4253-950d-1040cb3aaf1c | sort_name | 两边都没有 |
| 3 | Amanda Kennedy | unknown-unknown | Amanda Kennedy | - | （空） | 1 | 0 | （无） | 没有 | IMSLP：Kennedy, Amanda（作品 1883-1883）；复现表：Kennedy, Amanda（unknown-unknown） | 54add061-4a23-49b4-9705-c5bba283d58e | sort_name | 两边都没有 |
| 4 | Andrew Violette | 1953-- | Andrew Violette | - | （空） | 14 | 22 | （无） | 没有 | IMSLP：Violette, Andrew（作品 1970-2017）；复现表：Violette, Andrew（unknown-unknown） | 510d8aa7-6e3b-4f9e-9d6e-255b8b4c15ff | sort_name | MB 没有出生年 |
| 5 | Arthur Morris | 1889-1980 | Arthur Morris | - | （空） | 1 | 0 | （无） | 没有 | IMSLP：Morris, Arthur（作品 1900-1900）；复现表：Morris, Arthur（unknown-unknown） | 0a2f449a-df70-48a7-b4c0-4d21a2e8eb91 | sort_name | MB 没有出生年 |
| 6 | Atai Ogonbaev | 1904-1949 | Atai Ogonbaev | - | （空） | 1 | 0 | （无） | 没有 | 复现表：Ogonbaev, Atai（unknown-unknown） | b6551c4e-6ee0-42c8-9285-5ed49e00854b | sort_name | MB 没有出生年 |
| 7 | Carlo Calvi | unknown-unknown | Carlo Calvi | - | Italy | 7 | 1 | （无） | 没有 | 复现表：Calvi, Carlo（unknown-unknown） | 30ede290-c961-40d8-9805-e72217367657 | sort_name | 两边都没有 |
| 8 | Carlos Garcia Tolsa | unknown-unknown | Carlos García Tolsa | 1858-1905 | Spain | 2 | 0 | （无） | 没有 | 复现表：Garcia Tolsa, Carlos（unknown-unknown）；复现表：Tolsa, Carlos Garcia（unknown-unknown） | b5a3ec3e-885d-4520-966e-277ca5bb1d02 | name | 来源没有出生年 |
| 9 | Dick Koomans | unknown-unknown | Dick Koomans | 1957- | （空） | 1 | 12 | （无） | 没有 | 复现表：Koomans, Dick（unknown-unknown） | d513d910-e076-4983-9f20-5171355fd6d6 | sort_name | 来源没有出生年 |
| 10 | Eduardo Souto | 1882-1934 | Eduardo Souto | - | Brazil | 1 | 0 | （无） | 没有 | IMSLP：Souto, Eduardo（作品 1896-1933）；复现表：Souto, Eduardo（unknown-unknown） | b821123a-c81a-4974-a8a0-2f5ca9ca4c64 | sort_name | MB 没有出生年 |
| 11 | Geraldine Dobyns | 1882-1956 | Geraldine Dobyns | - | United States | 1 | 0 | （无） | 没有 | IMSLP：Dobyns, Geraldine（作品 1907-1908）；复现表：Dobyns, Geraldine（unknown-unknown） | 6def1e93-b72c-436a-b868-458b51f46128 | sort_name | MB 没有出生年 |
| 12 | Giselle Galos | 1840-1924 | Giselle Galos | - | Europe | 2 | 0 | （无） | 没有 | IMSLP：Galos, Giselle（作品 1877-1927）；复现表：Galos, Giselle（unknown-unknown） | 9fd124aa-46e1-44f1-ada8-f3e19f49822c | sort_name | MB 没有出生年 |
| 13 | Gregory Hamilton | 1959-- | Gregory Hamilton | - | （空） | 1 | 2 | （无） | 没有 | IMSLP：Hamilton, Gregory（作品 1999-2014）；复现表：Hamilton, Gregory（unknown-unknown） | 7153e175-9783-48d6-9423-251a2ef21d6d | sort_name | MB 没有出生年 |
| 14 | Horacio Fernández | unknown-unknown | Horacio Fernández | - | New York | 1 | 1 | （无） | 没有 | IMSLP：Fernández, Horacio（作品 2016-2016）；复现表：Fernández, Horacio（unknown-unknown） | 60b78fd9-9c29-4dd3-9c7a-c4690ec090e0 | sort_name | 两边都没有 |
| 15 | Jun Yamamoto | 1957-- | Jun Yamamoto | - | Japan | 14 | 6 | （无） | 没有 | IMSLP：Yamamoto, Jun（作品 1985-2026）；复现表：Yamamoto, Jun（unknown-unknown） | cbd262cc-5e82-4056-8989-3c77970c6a01 | sort_name | MB 没有出生年 |
| 16 | Maarten Smit | 1959-- | Maarten Smit | - | （空） | 27 | 6 | （无） | 没有 | IMSLP：Smit, Maarten（作品 2003-2008）；复现表：Smit, Maarten（unknown-unknown） | 91b8296e-613a-40e8-926b-5a859c2a2fa2 | sort_name | MB 没有出生年 |
| 17 | Manuel Benavente | unknown-unknown | Manuel Benavente | - | （空） | 32 | 38 | （无） | 没有 | IMSLP：Benavente, Manuel（作品没有年份）；复现表：Benavente, Manuel（unknown-unknown） | 60650191-9177-49f8-abb5-5e3007ea4e47 | sort_name | 两边都没有 |
| 18 | Mary Simoni | unknown-unknown | Mary Simoni | - | United States | 1 | 1 | （无） | 没有 | 复现表：Simoni, Mary（unknown-unknown） | 3e7489cb-185a-4798-8ea1-f0bd1ed6fdae | sort_name | 两边都没有 |
| 19 | Otto Langey | 1851-1922 | Otto Langey | - | （空） | 1 | 1 | （无） | 没有 | IMSLP：Langey, Otto（作品 1885-1885）；复现表：Langey, Otto（unknown-unknown） | e6a7263f-716c-4923-aac2-3ffa787fbdbc | sort_name | MB 没有出生年 |
| 20 | Peter Cavallo | 1819-1892 | Peter Cavallo | - | （空） | 2 | 28 | （无） | 没有 | IMSLP：Cavallo, Peter（作品 1850-1896）；复现表：Cavallo, Peter（1819-1892） | 5fdd718f-f4ad-4169-88da-e9423a6dbbdb | sort_name | MB 没有出生年 |
| 21 | Pietro Labriola | 1820-1900 | Pietro Labriola | - | （空） | 1 | 0 | （无） | 没有 | 复现表：Labriola, Pietro（unknown-unknown） | 52f9b176-0dbf-4e69-a8c6-b9df680ca655 | sort_name | MB 没有出生年 |
| 22 | Pietro Pettoletti | 1790-1870 | Pietro Pettoletti | - | （空） | 7 | 0 | （无） | 没有 | 复现表：Pettoletti, Pietro（1790-1870） | 90ed8215-37ea-465e-a63f-2d9aa078588e | sort_name | MB 没有出生年 |
| 23 | Robert Leonard | unknown-unknown | Robert Léonard | - | （空） | 1 | 1 | （无） | 没有 | IMSLP：Leonard, Robert（作品 1907-1907）；复现表：Leonard, Robert（unknown-unknown） | 45888e35-611f-4968-9c6b-b9255b7247da | sort_name | 两边都没有 |
| 24 | Sid Brown | unknown-unknown | Sid Brown | - | （空） | 1 | 0 | （无） | 没有 | 复现表：Brown, Sid（unknown-unknown） | 5187ccbe-0f09-4830-a0d0-bbf0ce8cc16a | sort_name | 两边都没有 |
| 25 | Walter Ross | 1936-unknown | Walter Ross | - | United States | 4 | 0 | （无） | 没有 | 复现表：Ross, Walter（unknown-unknown） | 59218d68-6964-41f7-b374-5fc25d3ad5ee | sort_name | MB 没有出生年 |
| 26 | Wilhelm Heiser | 1816-1897 | Wilhelm Heiser | - | Germany | 1 | 0 | （无） | 没有 | 复现表：Heiser, Wilhelm（unknown-unknown） | a481c16e-0206-4aca-84e1-3652edc7ad8c | sort_name | MB 没有出生年 |
| 27 | William Duncombe | 1730-1810 | William Duncombe | -1818 | United Kingdom | 2 | 0 | （无） | 没有 | IMSLP：Duncombe, William（作品 1778-1778）；复现表：Duncombe, William（1730-1810） | 1e0ee591-8d1c-4529-9563-4ebfcb11f38b | sort_name | MB 没有出生年 |

