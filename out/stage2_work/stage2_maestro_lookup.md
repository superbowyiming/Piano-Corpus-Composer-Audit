# 阶段 2（MAESTRO）只读查询：Gretchen、Venezia e Napoli、Symphonic Etudes

生成时间：2026-11-14 23:06。只读查询，没有改任何脚本，也没有重跑。查询脚本是一次性的，放在 Claude 的临时目录，不在项目里；用到的 SQL 全部写在下面。数据库连接是只读的。

来源文件：raw/maestro-v3.0.0.csv（原样读取，不做任何规范化）、out/work_map_maestro.csv（第四次运行的结果）、out/composer_map_maestro.csv、out/maestro_composite_roles.csv。

## 1. MAESTRO 原表里的相关行

筛选条件：canonical_title 含 "Gretchen"、"Venezia"、"Symphonic Etudes"（不分大小写；按大小写区分筛也是同样的行数，见每节标题后的说明）。行号是原表的数据行号（表头不算，从 1 开始）。canonical_composer 和 canonical_title 用 Python 的 repr() 显示，引号和特殊字符都原样可见。后半部分的列来自 work_map_maestro.csv 里同一个（canonical_composer, canonical_title）组合。

### 1.1 含 "Gretchen" 的行：6 行，3 个组合（按大小写区分筛：6 行）

| 行号 | canonical_composer | canonical_title | year | duration | midi_filename | composer_main | arranger | match_method | 所配作品 | 所配作品 gid | needs_review |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 293 | 'Franz Schubert' | '"Gretchen am Spinnrade"' | 2009 | 236.42070375 | 2009/MIDI-Unprocessed_08_R1_2009_01-04_ORIG_MID--AUDIO_08_R1_2009_08_R1_2009_03_WAV.midi | Franz Schubert | （空） | fuzzy | Gretchen am Spinnrade, D. 118 | e6fc4e69-252b-3051-bf6d-e5fa66e14ebb | no |
| 480 | 'Franz Schubert / Franz Liszt' | 'Gretchen am Spinnrade' | 2018 | 199.135751719 | 2018/MIDI-Unprocessed_Recital9-11_MID--AUDIO_09_R1_2018_wav--2.midi | Franz Schubert | Franz Liszt | fuzzy | Gretchen am Spinnrade, S. 558 Nr. 8 | d21e89df-f390-3acb-a9fd-0620fa2efd77 | no |
| 481 | 'Franz Schubert / Franz Liszt' | 'Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig' | 2004 | 209.410707023 | 2004/MIDI-Unprocessed_XP_18_R1_2004_01-02_ORIG_MID--AUDIO_18_R1_2004_02_Track02_wav.midi | Franz Schubert | Franz Liszt | none | （没有配） |  | yes |
| 482 | 'Franz Schubert / Franz Liszt' | 'Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig' | 2004 | 189.921448277 | 2004/MIDI-Unprocessed_XP_18_R1_2004_01-02_ORIG_MID--AUDIO_18_R1_2004_03_Track03_wav.midi | Franz Schubert | Franz Liszt | none | （没有配） |  | yes |
| 483 | 'Franz Schubert / Franz Liszt' | 'Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig' | 2004 | 141.831846552 | 2004/MIDI-Unprocessed_XP_18_R1_2004_01-02_ORIG_MID--AUDIO_18_R1_2004_04_Track04_wav.midi | Franz Schubert | Franz Liszt | none | （没有配） |  | yes |
| 484 | 'Franz Schubert / Franz Liszt' | 'Song Transcriptions: Aufenthalt, Gretchen am Spinnrade, Standchen von Shakespeare, Der Erlkonig' | 2004 | 249.113581352 | 2004/MIDI-Unprocessed_XP_18_R1_2004_01-02_ORIG_MID--AUDIO_18_R1_2004_05_Track05_wav.midi | Franz Schubert | Franz Liszt | none | （没有配） |  | yes |

### 1.2 含 "Venezia" 的行：7 行，5 个组合（按大小写区分筛：7 行）

| 行号 | canonical_composer | canonical_title | year | duration | midi_filename | composer_main | arranger | match_method | 所配作品 | 所配作品 gid | needs_review |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 249 | 'Franz Liszt' | 'Tarantella, S. 162 No. 3 from Venezia e Napoli' | 2011 | 487.864095469 | 2011/MIDI-Unprocessed_06_R3_2011_MID--AUDIO_R3-D3_06_Track06_wav.midi | Franz Liszt | （空） | exact_catalog_dedup | Venezia e Napoli, S. 162: no. 3. Tarantella | ab1b5891-e692-361b-b854-8748797dc6fe | no |
| 250 | 'Franz Liszt' | 'Tarantella, Venezia e Napoli in G Minor, S.159' | 2017 | 504.102230742 | 2017/MIDI-Unprocessed_047_PIANO047_MID--AUDIO-split_07-06-17_Piano-e_2-04_wav--4.midi | Franz Liszt | （空） | exact_catalog | Venezia e Napoli, S. 159 | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa | no |
| 278 | 'Franz Liszt' | 'Venezia e Napoli' | 2011 | 327.398176875 | 2011/MIDI-Unprocessed_22_R3_2011_MID--AUDIO_R3-D7_07_Track07_wav.midi | Franz Liszt | （空） | fuzzy | Venezia e Napoli, S. 159 | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa | no |
| 279 | 'Franz Liszt' | 'Venezia e Napoli' | 2011 | 328.064575781 | 2011/MIDI-Unprocessed_22_R3_2011_MID--AUDIO_R3-D7_08_Track08_wav.midi | Franz Liszt | （空） | fuzzy | Venezia e Napoli, S. 159 | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa | no |
| 280 | 'Franz Liszt' | 'Venezia e Napoli' | 2011 | 403.523902031 | 2011/MIDI-Unprocessed_22_R3_2011_MID--AUDIO_R3-D7_09_Track09_wav.midi | Franz Liszt | （空） | fuzzy | Venezia e Napoli, S. 159 | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa | no |
| 281 | 'Franz Liszt' | 'Venezia e Napoli, S. 162' | 2018 | 990.913806094 | 2018/MIDI-Unprocessed_Recital17-19_MID--AUDIO_19_R1_2018_wav--4.midi | Franz Liszt | （空） | exact_catalog_dedup | Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f | no |
| 282 | 'Franz Liszt' | 'Venezia e Napoli, S.162 (Complete)' | 2014 | 1033.23481078 | 2014/MIDI-UNPROCESSED_04-05_R1_2014_MID--AUDIO_05_R1_2014_wav--8.midi | Franz Liszt | （空） | exact_catalog_dedup | Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f | no |

### 1.3 含 "Symphonic Etudes" 的行：9 行，5 个组合（按大小写区分筛：9 行）

| 行号 | canonical_composer | canonical_title | year | duration | midi_filename | composer_main | arranger | match_method | 所配作品 | 所配作品 gid | needs_review |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1163 | 'Robert Schumann' | 'Symphonic Etudes' | 2006 | 1577.65333688 | 2006/MIDI-Unprocessed_08_R1_2006_01-04_ORIG_MID--AUDIO_08_R1_2006_Disk1_03_Track03_wav.midi | Robert Schumann | （空） | none | （没有配） |  | yes |
| 1164 | 'Robert Schumann' | 'Symphonic Etudes' | 2006 | 1623.70831219 | 2006/MIDI-Unprocessed_14_R1_2006_01-05_ORIG_MID--AUDIO_14_R1_2006_01_Track01_wav.midi | Robert Schumann | （空） | none | （没有配） |  | yes |
| 1165 | 'Robert Schumann' | 'Symphonic Etudes' | 2006 | 1634.54564109 | 2006/MIDI-Unprocessed_16_R1_2006_01-04_ORIG_MID--AUDIO_16_R1_2006_03_Track03_wav.midi | Robert Schumann | （空） | none | （没有配） |  | yes |
| 1166 | 'Robert Schumann' | 'Symphonic Etudes Op. 13' | 2018 | 1526.65579172 | 2018/MIDI-Unprocessed_Recital13-15_MID--AUDIO_13_R1_2018_wav--2.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |
| 1167 | 'Robert Schumann' | 'Symphonic Etudes Op. 13 (with Posthumous variations)' | 2018 | 2096.39614078 | 2018/MIDI-Unprocessed_Recital20_MID--AUDIO_20_R1_2018_wav--4.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |
| 1168 | 'Robert Schumann' | 'Symphonic Etudes, Op. 13' | 2009 | 1317.43591547 | 2009/MIDI-Unprocessed_02_R1_2009_01-02_ORIG_MID--AUDIO_02_R1_2009_02_R1_2009_02_WAV.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |
| 1169 | 'Robert Schumann' | 'Symphonic Etudes, Op. 13' | 2014 | 1650.67409719 | 2014/MIDI-UNPROCESSED_14-15_R1_2014_MID--AUDIO_15_R1_2014_wav--6.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |
| 1170 | 'Robert Schumann' | 'Symphonic Etudes, Op. 13' | 2015 | 1058.59166667 | 2015/MIDI-Unprocessed_R2_D2-12-13-15_mid--AUDIO-from_mp3_15_R2_2015_wav--3.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |
| 1171 | 'Robert Schumann' | 'Symphonic Etudes, Op. 13 (with Posthumous Etudes)' | 2014 | 1634.97165563 | 2014/MIDI-UNPROCESSED_21-22_R1_2014_MID--AUDIO_21_R1_2014_wav--8.midi | Robert Schumann | （空） | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | no |

按组合汇总（同一组合的行合在一起）：

| canonical_title | 行数 | match_method | 所配作品 | needs_review | review_reason | granularity | partial_movements |
|---|---|---|---|---|---|---|---|
| 'Symphonic Etudes' | 3 | none | （没有配） | yes | fuzzy_gap_too_small |  | no |
| 'Symphonic Etudes Op. 13' | 1 | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | no |  | whole | no |
| 'Symphonic Etudes Op. 13 (with Posthumous variations)' | 1 | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | no |  | whole | no |
| 'Symphonic Etudes, Op. 13' | 3 | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | no |  | whole | no |
| 'Symphonic Etudes, Op. 13 (with Posthumous Etudes)' | 1 | exact_catalog_dedup | Symphonische Etüden, op. 13: Anhang | no |  | whole | no |

## 2. 带引号的 "Gretchen am Spinnrade" 为什么 arranger 是空的

- 原表里 canonical_title 正好等于 '"Gretchen am Spinnrade"' 的行：1 行。这些行的 canonical_composer：'Franz Schubert'（1 行）。
- 所以是第一种情况：MAESTRO 原表里这一行只写了 Franz Schubert 一个人，没有 " / "，也就没有 set_roles 可以作用。work_map 里这个组合的 row_type = single，roles_source = single，arranger = （空）。
- 它现在的结果：match_method = fuzzy，配到 Gretchen am Spinnrade, D. 118（e6fc4e69-252b-3051-bf6d-e5fa66e14ebb），needs_review = no。
- 同一首歌的另一个组合 'Franz Schubert / Franz Liszt' + 'Gretchen am Spinnrade'（不带引号）是改编行，arranger 是 Franz Liszt，见上面 1.1 节。两者是不同的组合，原表里的写法就不一样。

附加核对（你没有要求，因为不是第二种情况；只读，顺手做了）：work_map 里全部含 " / " 的组合，composer_main 和 arranger 是否与 maestro_composite_roles.csv（set_roles 的最终结果）一致。

- 含 " / " 的组合：49 个；和 roles 文件不一致的：0 个。
- 其中 arranger 为空的组合：6 个。按用户定的角色原则，基于他人主题的新作品 arranger 本来就留空；这些组合在 roles 文件里也是空的（上面的不一致数已经包含了这项比较）。

| canonical_composer | canonical_title | composer_main | roles 文件里的 note |
|---|---|---|---|
| 'Georges Bizet / Ferruccio Busoni' | 'Sonatina No. 6, BV284 “Fantasia da Camera super Carmen”' | Ferruccio Busoni | based on Bizet |
| 'Georges Bizet / Vladimir Horowitz' | 'Carmen Variations' | Vladimir Horowitz | based on Bizet |
| 'Giuseppe Verdi / Franz Liszt' | 'Rigoletto Parap.' | Franz Liszt | based on Verdi |
| 'Johann Christian Fischer / Wolfgang Amadeus Mozart' | '12 Variations on a Theme from a Menuet by Fischer' | Wolfgang Amadeus Mozart | theme by Fischer |
| 'Johann Sebastian Bach / Franz Liszt' | 'Var. on BACH' | Franz Liszt | on the name BACH |
| 'Johann Strauss / Alfred Grünfeld' | 'Soiree de Vienne, Op. 56 (Concert Paraphrase on the overture from Die Fledermaus)' | Alfred Grünfeld | based on Johann Strauss II |

## 3. Liszt 名下名字含 "Venezia e Napoli" 的 MB 作品

Liszt 的 mb_gid（来自 composer_map_maestro.csv）：2cd475bb-1abd-40c4-9904-6d4b691c752c。名字条件：w.name ILIKE '%venezia e napoli%'（不分大小写）。共 10 个作品。

查询口径（和阶段 2 脚本一致）：

- 作曲家名下 = 在 l_artist_work 里通过 composer（168）、arranger（293）、instrument arranger（282）任一关系连到这位作曲家的作品。link_type 的 id 按名字查出并断言唯一。
- 上级 / 下级 = parts 关系（281），entity0 是整体，entity1 是部分。
- 录音数 = l_recording_work 里连到这个作品的条数（阶段 2 排序用的也是这个数）。

| gid | 名字 | 备注 | 和这位作曲家的关系 | 上级作品（gid 名字） | 下级作品数 | 录音数 | 现在配到它的 MAESTRO 组合 |
|---|---|---|---|---|---|---|---|
| 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f | Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | （空） | composer | 29954628-3a98-41f9-87a1-14dc00bcfbe6 Années de pèlerinage | 3 | 2 | Venezia e Napoli, S. 162（1 行）；Venezia e Napoli, S.162 (Complete)（1 行） |
| 2b1e2656-e87d-4dde-a00b-3a6e586f3caa | Venezia e Napoli, S. 159 | （空） | composer | （没有） | 4 | 2 | Tarantella, Venezia e Napoli in G Minor, S.159（1 行）；Venezia e Napoli（3 行） |
| 61d5614b-c13c-4418-bb9a-166b20288c7f | Venezia e Napoli, S. 159: No. 1. Lento | （空） | composer | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa Venezia e Napoli, S. 159 | 0 | 2 |  |
| dd92ccbf-5627-4167-b366-2e8cecf41beb | Venezia e Napoli, S. 159: No. 2. Allegro | （空） | composer | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa Venezia e Napoli, S. 159 | 0 | 2 |  |
| b9b5f2e5-9bde-41b8-bda4-894f5986b874 | Venezia e Napoli, S. 159: No. 3. Andante placido | （空） | composer | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa Venezia e Napoli, S. 159 | 0 | 3 |  |
| 51f2bc32-f104-4278-916a-1c7c176dd9ff | Venezia e Napoli, S. 159: No. 4. Tarantelles napolitaines | （空） | composer | 2b1e2656-e87d-4dde-a00b-3a6e586f3caa Venezia e Napoli, S. 159 | 0 | 3 |  |
| 2af1ff39-a716-4fc4-948e-9f516774a139 | Venezia e Napoli, S. 162: no. 1. Gondoliera | （空） | composer | 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | 0 | 36 |  |
| 4c8f029f-ae59-49eb-8ce9-2bec46cfe063 | Venezia e Napoli, S. 162: no. 2. Canzone | （空） | composer | 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | 0 | 29 |  |
| ab1b5891-e692-361b-b854-8748797dc6fe | Venezia e Napoli, S. 162: no. 3. Tarantella | （空） | composer | 4dd9bc61-4d9f-40eb-8d50-84c52447aa0f Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162 | 0 | 44 | Tarantella, S. 162 No. 3 from Venezia e Napoli（1 行） |
| 1bdc10bc-6376-4a27-bf1f-64374e5aaa20 | Venezia e Napoli, S. 162: no. 3. Tarantella | catch-all for arrangements | composer | （没有） | 0 | 1 |  |

补充：MB 里名字也含 "Venezia e Napoli"、但没有通过这三种关系连到 Liszt 的作品：0 个（它们不在阶段 2 的候选池里）。

## 4. Schumann 名下带 op. 13 的 MB 作品

Schumann（Robert）的 mb_gid：3cd3882c-00f8-4362-a0c2-ad89ed248533。名字条件：w.name ~* 'op(us)?\.?\s*13([^0-9]|$)'（不分大小写；"op. 13"、"op.13"、"Op. 13"、"opus 13" 都算，op. 130 之类不算）。共 43 个作品。

查询口径（和阶段 2 脚本一致）：

- 作曲家名下 = 在 l_artist_work 里通过 composer（168）、arranger（293）、instrument arranger（282）任一关系连到这位作曲家的作品。link_type 的 id 按名字查出并断言唯一。
- 上级 / 下级 = parts 关系（281），entity0 是整体，entity1 是部分。
- 录音数 = l_recording_work 里连到这个作品的条数（阶段 2 排序用的也是这个数）。

- 现在 Symphonic Etudes 各组合配到的作品 gid：2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5。
- 名字正好是 "Symphonische Etüden, op. 13: Anhang" 的：1 个，gid 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5。

| gid | 名字 | 备注 | 和这位作曲家的关系 | 上级作品（gid 名字） | 下级作品数 | 录音数 | 现在配到它的 MAESTRO 组合 |
|---|---|---|---|---|---|---|---|
| 47a60aae-bd22-4e09-b196-9d84f3f1fe92 | 5 Variationen, Posth. Op. 13: I. Thema | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 1 |  |
| e4514ee7-af03-4ba2-97bb-4e3accfa0473 | Supplementary Variations to the Symphonic Études, op. 13 | edited by Brahms | composer | （没有） | 5 | 0 |  |
| 3b743098-1f08-437f-af89-ca8244f49791 | Supplementary Variations to the Symphonic Études, op. 13: Variation 1 | edited by Brahms | composer | e4514ee7-af03-4ba2-97bb-4e3accfa0473 Supplementary Variations to the Symphonic Études, op. 13 | 0 | 2 |  |
| 3a299e74-ba91-4628-bdf9-f9fefd7c5854 | Supplementary Variations to the Symphonic Études, op. 13: Variation 2 | edited by Brahms | composer | e4514ee7-af03-4ba2-97bb-4e3accfa0473 Supplementary Variations to the Symphonic Études, op. 13 | 0 | 3 |  |
| 4ec172b3-661b-4ad0-8a5d-5bcdde82aaad | Supplementary Variations to the Symphonic Études, op. 13: Variation 3 | edited by Brahms | composer | e4514ee7-af03-4ba2-97bb-4e3accfa0473 Supplementary Variations to the Symphonic Études, op. 13 | 0 | 2 |  |
| 6cb17208-0c54-4c89-8f4a-c1d6812a4af6 | Supplementary Variations to the Symphonic Études, op. 13: Variation 4 | edited by Brahms | composer | e4514ee7-af03-4ba2-97bb-4e3accfa0473 Supplementary Variations to the Symphonic Études, op. 13 | 0 | 3 |  |
| e12aea2a-b440-41a2-a290-36390c20c426 | Supplementary Variations to the Symphonic Études, op. 13: Variation 5 | edited by Brahms | composer | e4514ee7-af03-4ba2-97bb-4e3accfa0473 Supplementary Variations to the Symphonic Études, op. 13 | 0 | 3 |  |
| 5dfe1c03-1c37-4dec-b438-9328a0601d8a | Symphonic Etudes for Piano, op. 13 | first edition, 1837 | composer | （没有） | 13 | 23 |  |
| e3f2b1ec-cd4b-4e1a-9578-ca6b39065d29 | Symphonic Etudes for Piano, op. 13 | unknown version | composer | （没有） | 0 | 1 |  |
| 657cb24e-9a57-3ea5-be06-0ead6889ef43 | Symphonic Etudes for Piano, op. 13: I. Theme - Andante | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 74 |  |
| c2cafdf8-ae3a-3ce9-aae6-b68661bed35b | Symphonic Etudes for Piano, op. 13: II. Etude no. 1 (Var. I) - Un poco più vivo | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 75 |  |
| de9911cf-2536-33d0-9e70-91d60439396b | Symphonic Etudes for Piano, op. 13: III. Etude no. 2 (Var. II) - Andante | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 72 |  |
| 8a7ce70a-7f72-3737-82d5-8a94b7b88d44 | Symphonic Etudes for Piano, op. 13: IV. Etude no. 3 - Vivace | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 73 |  |
| 4bbb615d-b4a6-3a74-af1b-f6b44f7f5277 | Symphonic Etudes for Piano, op. 13: IX. Etude no. 8 (Var. VII) - Sempre marcatissimo | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 73 |  |
| 8c3c6f9c-06a4-3cbe-a762-b6b48a6b82c4 | Symphonic Etudes for Piano, op. 13: V. Etude no. 4 (Var. III) - Allegro marcato | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 71 |  |
| 9b5e61c1-0450-3cff-823e-5fd5881ad118 | Symphonic Etudes for Piano, op. 13: VI. Etude no. 5 (Var. IV) - Scherzando | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 72 |  |
| f4d4c21f-5483-38d9-b71f-75fb6244f747 | Symphonic Etudes for Piano, op. 13: VII. Etude no. 6 (Var. V) - Agitato | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 74 |  |
| 0639cd96-d9a9-3505-be40-edf4196a94b9 | Symphonic Etudes for Piano, op. 13: VIII. Etude no. 7 (Var. VI) - Allegro molto | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 72 |  |
| 4e1de781-b223-303c-ae22-b8381da3971d | Symphonic Etudes for Piano, op. 13: X. Etude no. 9 - Presto possibile | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 72 |  |
| dcb86560-2eb6-3b64-a438-c4cbe6f3701a | Symphonic Etudes for Piano, op. 13: XI. Etude no. 10 (Var. VIII) - Allegro con energia | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 74 |  |
| 9c99e66d-df94-3e47-8678-213e1f65f4df | Symphonic Etudes for Piano, op. 13: XII. Etude no. 11 (Var. IX) - Andante espressivo | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 72 |  |
| 7a75f8f3-93fc-307a-ab13-b938d0c80ffa | Symphonic Etudes for Piano, op. 13: XIII. Etude no. 12 (Finale) - Allegro brillante | （空） | composer | 5dfe1c03-1c37-4dec-b438-9328a0601d8a Symphonic Etudes for Piano, op. 13 | 0 | 75 |  |
| 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 | **→ Symphonische Etüden, op. 13: Anhang（现在配到的就是这一个）** | （空） | composer | （没有） | 6 | 3 | Symphonic Etudes Op. 13（1 行）；Symphonic Etudes Op. 13 (with Posthumous variations)（1 行）；Symphonic Etudes, Op. 13（3 行）；Symphonic Etudes, Op. 13 (with Posthumous Etudes)（1 行） |
| d77088d9-b390-3804-b8da-e1552cf989ec | Symphonische Etüden, op. 13: Anhang: Variation I | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 35 |  |
| e9e1f130-a580-3136-9872-d6654abb56f8 | Symphonische Etüden, op. 13: Anhang: Variation II | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 39 |  |
| a80220cf-2cdc-377d-9629-29edf5f228c6 | Symphonische Etüden, op. 13: Anhang: Variation III | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 32 |  |
| 10a6351d-47a4-3a71-a111-50515b369f87 | Symphonische Etüden, op. 13: Anhang: Variation IV | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 38 |  |
| 524e10c9-64ef-3b84-9445-25b41225f8fe | Symphonische Etüden, op. 13: Anhang: Variation V | （空） | composer | 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5 Symphonische Etüden, op. 13: Anhang | 0 | 41 |  |
| e8cc8f6d-470e-45be-92a9-ce34c4765345 | Symphonische Etüden, op. 13: Anhang: Variation aus dem Nachlass | （空） | composer | （没有） | 0 | 1 |  |
| 1b26940f-e588-3c40-87b3-3492acedddb5 | Symphonische Etüden, op. 13: I. Thema: Andante | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 4 |  |
| 9b9715d8-97b1-3a1a-ba51-2f7555324f9b | Symphonische Etüden, op. 13: II. Etüde no. 1 - Variation I. Un poco più vivo | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 4dd7e434-4f40-3d68-9146-1c22aae3b4b1 | Symphonische Etüden, op. 13: III. Etüde no. 2 - Variation II. | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| bb8ce306-4fe7-3422-82f2-95e346218bb5 | Symphonische Etüden, op. 13: IX. Etüde no. 8 - Variation VII. | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 8972b45c-bf8e-3585-a9e7-26879d0b1dea | Symphonische Etüden, op. 13: V. Etüde no. 4 - Variation III. | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 5e2dde92-7b38-3ff3-a11d-ca92f07779e0 | Symphonische Etüden, op. 13: VI. Etüde no. 5 - Variation IV | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| bbda8fac-dce8-3de0-ae80-203de3554dee | Symphonische Etüden, op. 13: VII. Etüde no. 6 - Variation V. Agitato | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 7c45e80e-f4ad-383f-9351-73c8a4081886 | Symphonische Etüden, op. 13: VIII. Etüde no. 7 - Variation VI. Allegro molto | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 35d6b13f-5beb-39ca-9bda-35fdbfc937f0 | Symphonische Etüden, op. 13: XI. Etüde no. 10 - Variation VIII. | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 52949bef-321c-35d4-be06-b3ff5137f72e | Symphonische Etüden, op. 13: XII. Etüde no. 11 - Variation IX. Con espressione | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 3 |  |
| 959a3bb6-9da3-385f-8689-352f7381c3d4 | Symphonische Etüden, op. 13: XIII. Etüde no. 12 - Finale. Allegro brillante | 1852 revision | composer | d3e44afe-0e72-46a0-b28b-ac03a441fde6 Études en forme de variations | 0 | 6 |  |
| e1962cb0-786f-487b-9268-30692a9496d4 | Two Variations from Schumann’s Études Symphoniques, op. 13: No. 11. Adagio | orch. Tchaikovsky | composer | d9082db8-000f-4abf-8745-17a7e1c53415 Симфонические этюды в форме вариаций, op. 13: Вариации № 11 и № 12 | 0 | 1 |  |
| 671ac83a-5e68-4d10-a122-42eab6089326 | Two Variations from Schumann’s Études Symphoniques, op. 13: No. 12. Allegro brillante | orch. Tchaikovsky | composer | d9082db8-000f-4abf-8745-17a7e1c53415 Симфонические этюды в форме вариаций, op. 13: Вариации № 11 и № 12 | 0 | 1 |  |
| d9082db8-000f-4abf-8745-17a7e1c53415 | Симфонические этюды в форме вариаций, op. 13: Вариации № 11 и № 12 | （空） | composer | （没有） | 2 | 0 |  |

补充 1：上表作品的上级作品里，名字本身不带 op. 13 的：1 个（其中挂着 Schumann 关系的 1 个，列在下面）。

| gid | 名字 | 备注 | 和这位作曲家的关系 | 上级作品（gid 名字） | 下级作品数 | 录音数 | 现在配到它的 MAESTRO 组合 |
|---|---|---|---|---|---|---|---|
| d3e44afe-0e72-46a0-b28b-ac03a441fde6 | Études en forme de variations | 1852 revision, omitting études 3 and 9 | composer | （没有） | 11 | 2 |  |

补充 2：Schumann 名下名字同时有"交响"和"练习曲"字样（sympho / симфон 加 tud / tüd / этюд，不分大小写），但名字里没有 op. 13 的作品：2 个。

| gid | 名字 | 备注 | 和这位作曲家的关系 | 上级作品（gid 名字） | 下级作品数 | 录音数 | 现在配到它的 MAESTRO 组合 |
|---|---|---|---|---|---|---|---|
| 85cbf6f4-b997-4847-99db-cd173a07c00b | Etudes symphoniques en forme de variations pour le piano-forte, H/K WoO 6 | （空） | composer | （没有） | 0 | 0 |  |
| 515e8152-ef32-42c6-9620-e5de707d0713 | XII Études Symphoniques | 1861 revision ed. Friedrich Wieck | composer | （没有） | 0 | 13 |  |

