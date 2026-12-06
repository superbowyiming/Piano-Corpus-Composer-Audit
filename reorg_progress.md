# 文件夹整理进度（2026-11-14）

每做完一步追加一段。中断后从最后一个"完成"的步骤之后接着做。

## A. 开工前核对：完成（2026-11-14）
- stage2_title_parser.py 的 SHA-256 前 8 位 f2e77ccb，stage2_work_alignment.py 的是 99ba7a5c，和预期一致。
- 目录与 CLAUDE.md 第 4 节对得上；项目根目录的 reshape_corpus.py、align_musicbrainz.py、clean_mb_aligned_2.py 三个都存在；out/ 里 8 个旧产物都在。

## B. 只读查询：完成（2026-11-14）
- 结果：out/stage2_maestro_lookup.md（查询脚本是一次性的，在 Claude 的临时目录；SQL 写在文件里）。
- 1：Gretchen 6 行 3 个组合；Venezia 7 行 5 个组合；Symphonic Etudes 9 行 5 个组合。
- 2：带引号的 "Gretchen am Spinnrade" 那一行，canonical_composer 就是 'Franz Schubert'（第一种情况）。附加核对：含 " / " 的 49 个组合，arranger 和 maestro_composite_roles.csv 不一致的 0 个。
- 3：Liszt 名下名字含 Venezia e Napoli 的作品 10 个。
- 4：Schumann 名下带 op. 13 的作品 43 个；现在配到的 Anhang 是 2edb342f-e5b6-4f81-b423-d7d6b2f7b5f5（下级 6 个，录音 3）。

## C. 整理前的快照：完成（2026-11-14）
- 建了 V1/pre_reorg_2026-11-14/，复制进去：根目录 9 个 .py、CLAUDE.md、overrides/（2 个文件）、out/（38 个文件）。
- manifest.csv：raw/ 4、overrides/ 2、out/ 38、V1/ 186（含刚复制的快照，不含 manifest.csv 自己），共 230 个文件。
- 快照的 50 个文件和原文件逐个比 SHA-256，不同的 0 个。

## D. 新的目录结构：完成（2026-11-14）
- D.1：V1/ 改名为 archive/；stage1_composer_alignment_stage1b.py 移进 archive/out_stage1b/。
- D.2：archive/legacy/ 共 14 个文件（archive 根下 3 个、out/ 旧产物 8 个、根目录旧脚本 3 个，三个旧脚本都存在）。
- D.3：out/stage1_composer/ 21 个文件。D.4：out/stage2_work/ 9 个文件。
- D.5：out/ 根下没有剩下的文件。
- 移动清单（46 条，含 1 条整个文件夹改名）在 Claude 的临时目录 moves.tsv，G 步写进 reorg_report.md。

## E. 改路径：完成（2026-11-14）
- 改了 5 个脚本、59 行，全部是路径（清单在 Claude 临时目录的 script_changes.tsv，G 步写进 reorg_report.md）。stage2_title_parser.py 没有路径，没改。
- 新常量：阶段 1 的三个脚本和 stage1_composer_alignment.py 的 OUT_DIR = out/stage1_composer；阶段 2 的 OUT_DIR = out/stage2_work，新增 STAGE1_DIR = out/stage1_composer（读阶段 1 的两个结果）；备份路径都改成 archive/...。
- stage2_work_alignment.py 新的 SHA-256 前 8 位 bdfa722f；stage2_title_parser.py 仍是 f2e77ccb。
- E.3 搜 "V1"（archive/ 以外）：脚本里指向 V1 的路径 0 处（唯一命中是解析函数测试里的 "BWV1004"）。其他命中：CLAUDE.md（G 步改）、本文件、out/ 里旧摘要的说明文字（stage1c_summary.md、stage1d_summary.md 不重跑，不手改；stage2_maestro_summary.md 在 F.3 重跑时更新）、raw/ 和 out/ 数据里的作品号（BWV1004、FWV1a 等）、__pycache__ 的旧缓存、musicbrainz-docker 的 git 数据包。

## F. 验证：完成（2026-11-14），四项都通过
- F.1：manifest 的 230 个文件全部在新位置找到，大小和 SHA-256 都没变；现在 raw/、overrides/、out/、archive/ 共 234 个文件 = 230 + 4（从根目录移进 archive/legacy/ 的 3 个旧脚本，和快照副本一致；manifest.csv 本身）；raw/ 和 overrides/ 的 6 个文件完全没变。
- F.2：解析函数 84/84，合集规则自检 15/15。
- F.3：正式重跑阶段 2（自动接受 690，核对 166，和第三轮比变化 28，和第四次运行一样）。6 个 CSV 和快照完全相同；摘要只有脚本指纹（第 8 行）、生成时间（第 12 行）、路径文字（第 28、96、577、626 到 632 行）不同。没有恢复任何文件。
- F.4：阶段 1 测试运行写到临时目录，composer_map_imslp/maestro/giantmidi.csv 和 maestro_composite_roles.csv 与 out/stage1_composer/ 完全相同（测试运行写出的 14 个文件都相同）。临时目录已删除。

## G. 文档：完成（2026-11-14）
- G.1：CLAUDE.md 开头加了改名说明；第 3 节第 2 条、第 4 节目录清单改成新结构；全文的 V1/ 换成 archive/，out/ 下的文件路径换成 out/stage1_composer/ 或 out/stage2_work/；第 10 节记下 stage2_work_alignment.py 的新指纹 bdfa722f（只改了路径），stage2_title_parser.py 仍是 f2e77ccb。另外两处补充：B 步查询的结论；Anhang 下级作品数从"5 首"更正为 6 个（一个主题加 5 首变奏）。
- G.2：项目根目录新建 README.md。
- G.3：archive/pre_reorg_2026-11-14/reorg_report.md。

整理全部完成。没有改规则，没有进入 IMSLP 或 GiantMIDI。

---

# 第五轮：验收、改规则、写 override、重跑（2026-11-15）

## A. 开工核对：完成（2026-11-15）
- stage2_title_parser.py 的 SHA-256 前 8 位 f2e77ccb，stage2_work_alignment.py 的是 bdfa722f。
- 单元测试：解析函数 84/84，合集规则自检 15/15。

## B. 保住验收样本：在 B.1 停下（2026-11-15），等用户决定
- overrides/work_acceptance_sample_maestro.csv 是填过的（100 行，UTF-8 带 BOM），out/stage2_work/ 里那份没填过。
- 和预期不符：correct_yes_no 是 97 个 yes、3 个 unsure（预期 98 yes、2 unsure）。
- 3 个 unsure 是 sample_no 32（Venezia e Napoli）、45（D841）、53（D. 962）。sample_no 32 已经是 unsure，备注是用户原来写的那句，没有 "Changed to unsure on 2026-11-15" 这一句。
- 没有移动、没有修改任何文件，没有运行任何脚本（A 步的单元测试除外）。

## B. 保住验收样本：完成（2026-11-15，按用户选的第 1 种）
- 用户说明：第 32 行是用户自己改成 unsure 的，correct_yes_no 保持不动；原来的 B.4 取消。
- 第 32 行 note 末尾插入 ". Changed from yes to unsure by the user on 2026-11-15: version cannot be determined from the title."（100 个字节）。脚本断言新文件 = 旧文件在这一处插入这段文字，其他单元格 0 处改动。改动前的副本在 Claude 临时目录 acceptance_run4_before_note_edit.csv（项目外）。
- B.2：和 archive/pre_reorg_2026-11-14/out/work_acceptance_sample_maestro.csv 比，100 行的 sample_no、canonical_composer、canonical_title、mb_work_gid 逐行相同（其余 12 个生成列也相同）。
- B.3：新建 validation/，用 mv 移成 validation/maestro_work_acceptance_run4.csv。项目里另外 5 份同名样本文件（out/stage2_work/ 和 archive/ 里）都没有填过。
- 判断结果：97 yes、3 unsure（sample_no 32、45、53）。

## C. 准确率报告：完成（2026-11-15）
- 新脚本 stage2_acceptance_report.py（只读），输出 out/stage2_work/acceptance_report_maestro.md。分层比例取自第四轮的 work_map（archive/pre_reorg_2026-11-14/out/work_map_maestro.csv）；100 个样本组合都核对为第四轮自动接受、所配作品相同。
- 按组合 97/100 = 97.0%，Wilson 95% 区间 91.5% 到 99.0%；按行 136/141 = 96.5%；按层加权 97.2%。和用户手算的结果一致。

## D. 备份：完成（2026-11-15）
- archive/stage2_r4/：14 个文件（两个阶段 2 脚本、CLAUDE.md、work_overrides.csv、out/stage2_work/ 的 10 个文件），逐个 cmp 一致。没有做整个 out/ 的快照。stage2_acceptance_report.py 不在用户列的清单里，没有复制。
- PREVIOUS_MAP 改成 archive/stage2_r4/work_map_maestro.csv（同时改了文件开头说明和第 957 行注释里的上一轮位置）。

## E. 改规则：完成（2026-11-15）
- E.1 体裁检查：范围是 exact_catalog、exact_catalog_dedup；用解析函数的 GENRES 词表；新列 genre_check（agree、mismatch、no_title_genre）。写 override 之前的试运行（输出到 Claude 临时目录，没碰 out/）命中 26 个，超过 25 个：按用户指示规则保持关闭（开关 GENRE_CHECK_ENABLED = False），只列清单。26 个里约 13 个是 MAESTRO 作品号写错（Schubert 12 个、Mozart K537），11 个是词表漏洞（Vals、Konzert、Etüden、Konzertetüden、Fantasiestücke），2 个是配到整套。写入 override 后检查范围内会剩 21 个，所以开关要明确设为关闭，不能只靠 25 这条线自动判断。
- E.2 乐章列举：罗马数字每个带句点（"I. and II."）或序数列举，记进 parsed_listed、按部分乐章配整首。新增单元测试 10 条（另加体裁检查 5 条），解析函数 99/99 通过。试运行改变 2 个组合（两个 "I. and II."，从第一乐章改成整首）。
- E.3 只统计：标题有 from、所配作品下面挂着乐章或单曲的组合（判断条件从"没有上级"改成"有下级"，否则会漏掉 English Suite 的 4 个）。
- E.4 第 12 条词表加 arrangement（Franck 的 "Arrangement Delle Vigne" 改由第 12 条拦下；它第四轮本来也没有自动接受）。
- E.5 PREVIOUS_MAP 不存在时报错停下。
- F 用到的代码也一起加了：use_work_gid 指到挂着别人改编关系的作品时 is_arrangement = yes。

## F. 写入 override：完成（2026-11-15）
- overrides/work_overrides.csv 追加 11 条 use_work_gid（只追加，原来的表头逐字节不变；写入前的版本在 archive/stage2_r4/work_overrides.csv）。canonical_composer、canonical_title 从 work_map 原样取，每条 gid 在 MB 里存在、名字和用户写的一致。
- Mendelssohn / Rachmaninoff 三条：4c6f108a-fe6b-409d-ac99-8aad1da3099a，"Scherzo in G minor, TN iii/7 (transcribed from Mendelssohn's Scherzo in "A Midsummer Night's Dream", op. 61)"，全库按名字开头找恰好 1 个；关系是 Mendelssohn（composer）和 Rachmaninoff（instrument arranger）。

## G. 重跑：完成（2026-11-15）
- 正式重跑阶段 2：自动接受 683 个组合（1,050 行），由 override 决定 11 个（17 行），需要核对 162 个（209 行）。work_overrides_log.csv 里 11 条全部 applied。
- 和第四轮比有变化的组合 14 个（11 个 override、Franck、两个 "I. and II."），第四轮自动接受、这一轮不再接受的 0 个；五项必须为 0 的检查都是 0。
- 体裁检查规则关闭：这一轮命中 21 个，另 5 个被 override 盖住，都列在摘要 1.1 节。
- 脚本新指纹：stage2_title_parser.py 42407153，stage2_work_alignment.py be1b9482；测试 99/99、15/15。

## H. 文档：完成（2026-11-15）
- CLAUDE.md：第 3 节加第 8 条（validation/ 只读）；第 4 节加 validation/、stage2_acceptance_report.py、archive/stage2_r4/、acceptance_report_maestro.md、work_overrides.csv 的 11 条、PREVIOUS_MAP 的新位置；第 10 节加第 14 到 18 条（用户已确认 2026-11-15）和"第五次运行（现行）"，第四次运行压缩成"已被取代"；第 11 节改成跑过五次。新指纹 42407153、be1b9482。
- README.md：加 validation/，"平时只需要打开的文件"里的验收样本换成验收报告。

第五轮全部完成。没有进入 IMSLP 或 GiantMIDI。

---

# 第六轮：MAESTRO 作品层收尾（2026-11-16）

## A. 开工核对：完成（2026-11-16）
- stage2_title_parser.py 42407153，stage2_work_alignment.py be1b9482；单元测试 99/99、15/15。

## B. 备份：完成（2026-11-16）
- archive/stage2_r5/：15 个文件（三个阶段 2 脚本、CLAUDE.md、work_overrides.csv、out/stage2_work/ 的 10 个文件），逐个 cmp 一致。
- PREVIOUS_MAP 改成 archive/stage2_r5/work_map_maestro.csv（同时改了开头说明和比较那一段的注释）。摘要里写"第四轮"的文字留到 F 前和摘要一起改。

## C. 体裁检查补词表后启用：完成（2026-11-16）
- stage2_title_parser.py：体裁检查改用 contained_genres（体裁词按"包含"比较，补 vals→waltz、konzert→concerto）。原来的整词词表 GENRES 不变，key_genre 仍用它。新增单元测试 9 条，解析函数 108/108 通过。
- stage2_work_alignment.py：GENRE_CHECK_ENABLED = True，去掉 25 个的上限；摘要 1.1 节改写。
- 预计：上一轮 21 个命中里 7 个词表误报消失；Tchaikovsky "Russian Scherzo Op. 1"（配到名字里没有体裁词的 "2 Pieces, op. 1"）这两处修改消不掉，但它在 D 的 override 里，会改由人工决定。

## D. 写入 override：在检查阶段停下（2026-11-16），等用户决定
- 只跑了检查模式，没有写任何项目文件：overrides/work_overrides.csv 没动（SHA-256 前 16 位 1f40d487a544b8f4），work_overrides_proposed_maestro.csv 仍在 overrides/。
- 177 行里可以照规则写入的 169 行（use_work_gid 146、reject 23）；按规则不写入的 3 行（查找找到多个、没有备用做法：第 95、100、123 行）。
- 停下的 5 行：第 131 行 Janáček 'In the Mists, I. Andante  '（MAESTRO 标题末尾有两个空格，脚本读 override 时会去掉首尾空格，写进去也对不上）；第 145 到 148 行 Pletnev 的 4 行（gid 3d35ba21 在 MB 里的名字是 'Klaviersuite aus “Nussknacker”'，备注 'for piano, Pletnev'，target_work_name 多了 " (Pletnev)"）。
- Balakirev 第 135 行：Claude 一开始写的查找条件太宽（"jardin、garden、idyl 任一"，把民歌 "I went into the garden" 也算进来），改成指示里的两样都要有（garden 或 jardin，加上 idyl），找到 1 个：3c8d52a7 "Etude-Idyll in D-flat major, "In the Garden""。
- 检查日志在 Claude 临时目录 override_import_check.csv。

## D（续）：在第 1 条决定的前置检查停下（2026-11-16）
- 用户决定：Janáček 选 (a) 去首尾空格匹配；Pletnev 4 行写入；加可选列 is_arrangement；3 行用 1994b141、07bd01cc、304d28bc；Balakirev 用 3c8d52a7。
- 前置检查：856 个组合去掉首尾空格后只剩 854 个，有 2 对撞在一起（Bach "Prelude and Fugue in E Major, WTC I, BWV 854" 和末尾带两个空格的同名标题；Beethoven "Thirty-Two Variations in C minor, WoO 80" 和末尾带四个空格的同名标题）。按用户要求停下。仍然没有写任何项目文件。

## D. 写入 override：完成（2026-11-16）
- 用户决定 (a)：匹配 override 时两边都去掉首尾空格（加 NFC）再比，对上几个组合就作用于几个；日志新增 n_combos 列。脚本加 override_key 和 5 条单元测试（override_key_tests）。MAESTRO 有 2 对标题只差末尾空格（Bach BWV 854、Beethoven WoO 80），按同一个标题处理。
- overrides/work_overrides.csv：加可选列 is_arrangement（原有 11 行每行只多一个空值，逐行核对为"原内容 + 逗号"），追加 177 行：use_work_gid 154、reject 23（leave_unmatched）。note = "[confidence] note"。
- 31 行查找：28 行恰好找到 1 个；3 行找到多个，按用户指定写入 1994b141、07bd01cc、304d28bc；Pletnev 4 行按用户确认写入 3d35ba21。逐行记录在 out/stage2_work/override_import_maestro.csv。
- work_overrides_proposed_maestro.csv 已用 mv 移到 archive/stage2_r5/。

## E. 创作年份统计：代码完成（2026-11-16），数字在 F 的摘要 1.3 节
- 所配作品的 composer 关系上有没有 begin_date_year 或 end_date_year；作品没有、上级作品有的另计；按 match_method 分列。只统计，不改结果，不加输出列。

## F. 重跑：完成（2026-11-16）
- 正式重跑：自动接受 667 个组合（1,033 行），人工决定 188 个（242 行：use_work_gid 165、reject 23），需要核对 1 个（1 行）。work_overrides_log.csv 188 条全部 applied，n_combos 都是 1。
- 留在核对里的 1 个：Brahms "Intermezzos Op. 119" → "Klavierstücke, op. 119"。体裁检查改成"包含"之后，标题里的 intermezzos 才读得出 intermezzo，作品名里没有，所以被拦下（第五轮它是自动接受）。没有改规则。
- 体裁检查：范围内命中 1 个（上面这个）；另 15 个的自动结果会命中，已由 override 决定。
- 修了一处检查口径："自动接受的改编行，改编者不在关系里"原来把人工决定的行也算进去（第一次重跑显示 6 个），改成只看自动接受，现在是 0。七项必须为 0 的检查都是 0。
- 3 个人工决定的作品上没有 composer_main 的关系（Faust Waltz、Soirées de Vienne No. 6、Paganini Etude No. 6，作品的 composer 都是 Liszt），摘要 1.2 节单独列出。
- 新指纹：stage2_title_parser.py ceae626c，stage2_work_alignment.py db3d7dbf；测试 108、15、5。

## G. 文档：完成（2026-11-16）
- CLAUDE.md：第 4 节（work_overrides.csv 188 条和可选列 is_arrangement、archive/stage2_r5/、override_import_maestro.csv、PREVIOUS_MAP）；第 10 节第 8 条（列说明、去首尾空格匹配、2 对只差末尾空格的标题）、第 19 到 20 条（用户已确认 2026-11-16）、"MAESTRO 作品层到此收尾，不再加规则"、留到以后的两件事、"第六次运行（现行）"，第五次运行压缩；第 11 节。新指纹 ceae626c、db3d7dbf。
- README.md：现状一句、清单里的说明。

第六轮全部完成。MAESTRO 作品层收尾。没有进入 IMSLP 或 GiantMIDI。

# 阶段 3 作曲家总表：写计划（2026-11-16 开始）
任务范围：只读统计和写计划 out/stage3_composer/stage3_composer_plan.md。不生成总表，不改脚本、overrides/、validation/、out/ 已有文件和 CLAUDE.md。

## A1. 列目录：完成
- 和 CLAUDE.md 第 4 节一致：raw/ 4 个、overrides/ 2 个、validation/ 1 个、out/stage1_composer/ 21 个、out/stage2_work/ 11 个、out/ 根下无文件、根目录 7 个 .py。archive/ 14 个子目录都在，stage2_r5 是 16 个文件（15 个备份 + work_overrides_proposed_maestro.csv）。
- 第 4 节没写但存在的：.gitattributes、.gitignore（git 用的）。out/stage3_composer/ 还不存在。

## A2. 指纹：完成
- stage2_title_parser.py ceae626c，stage2_work_alignment.py db3d7dbf，和 CLAUDE.md 一致。

## A3. 覆盖率重算：完成，和 CLAUDE.md 一致
- 分母去掉 excluded_non_person（IMSLP 7 个 key、378 行；GiantMIDI 41 个 key、942 行；MAESTRO 0）。
- confidence = high：IMSLP 2,894 个 key、25,905/53,825（48.13%）；MAESTRO 44 个、1,276/1,276（100%）；GiantMIDI 7,861 个、125,537/212,614（59.04%）。
- usable_for_corpus = yes：IMSLP 2,906 个、25,969（48.25%）；MAESTRO 同上；GiantMIDI 7,878 个、125,674（59.11%）。
- 差别全部是 *_year_conflict（confidence = low 但 usable = yes）：IMSLP 12 个 key、64 行（sort_name_year_conflict 11 个 63 行，name_year_conflict 1 个 1 行）；GiantMIDI 17 个 key、137 行（sort_name_year_conflict）。
- alias_unverified（usable = no，两种口径都不算）：IMSLP 24 个 key、100 行；GiantMIDI 107 个 key、523 行。

## A4. 列：完成
- 三张 composer_map 列相同（31 列），有 mb_area、mb_birth_place、mb_birth_year、mb_death_year、mb_name_latin（另有 mb_name_latin_source）。
- MAESTRO 的 map 是 44 个人名，按每行最终的 composer_main 汇总（n_rows 合计 1,276）。

## C1. MAESTRO 作曲家标错的 5 行：现状已查（只读）
- 5 行各是 1 行、1 个组合。作曲家层 5 行都是 roles_source = single，composer_main 就是 MAESTRO 写的人名（Debussy、Chopin、Chopin、Scarlatti、Schubert）。
- 作品层：前 4 行是 override_reject（note 都写着 "composer error in MAESTRO"），没有作品；Schubert "Valse-Caprice No. 6 from Soirees de Vienne" 是 override_use_work_gid 1994b141（Soirées de Vienne, S. 427: No. 6，作品的 composer 是 Liszt）。
- 阶段 1 脚本现在明确拒绝单人名字符串的 set_roles（日志写 "set_roles 只用于含 ' / ' 的字符串"），阶段 2 脚本对单人名字符串直接用 canonical_composer，不读 maestro_composite_roles.csv。所以方案 (a) 两个脚本都要改。
- Brahms "Intermezzos Op. 119"：needs_review，source_label_conflict（genre_check = mismatch），auto 结果 e7aa2f0b "Klavierstücke, op. 119"。PREVIOUS_MAP 现在指向 archive/stage2_r5/work_map_maestro.csv。

## B. 只读统计：完成（2026-11-16）
- 脚本在 Claude 临时目录（stage3_stats.py、stage3_stats2.py），不在项目里；输出 stage3_stats_output.txt 也在临时目录。从 stage1_composer_alignment.py 导入 DB_CONFIG；"part of"（area→area）按名字查到唯一的 356，方向是 entity0 整体、entity1 部分；连接用完 close()。
- 先核对：三张 composer_map 里 usable = yes 的行，mb_area、mb_birth_place、生年、卒年和库里逐个比，不一致都是 0。
- B1 非空（按行）：mb_area IMSLP 96.15%、MAESTRO 100%、GiantMIDI 97.04%；mb_birth_place 86.56%、100%、88.19%；生年 97.42%、100%、96.74%；卒年 94.94%、100%、94.68%。
- B2：mb_area 是 Country 的按行 98.71%、99.53%、96.44%；不是 Country 的 IMSLP 48 个 key、MAESTRO 1 个（Clementi 的 England）、GiantMIDI 319 个，沿 part of 上溯后都恰好 1 个国家，或 0 个（area 是 "Europe"，IMSLP 2 个 key、GiantMIDI 5 个 key）；没有上溯到多个国家的。
- B3：已结束的国家只有 Soviet Union、Czechoslovakia、East Germany 三个出现（库里共 6 个）；IMSLP 30 个 key、203 行，GiantMIDI 40 个 key、583 行，MAESTRO 0。
- B4：area 国家和出生地国家不一致 IMSLP 391 个 key、4,119 行；MAESTRO 7 个、154 行；GiantMIDI 782 个、15,131 行。不一致的 key 绝大多数生于 1919 年以前（IMSLP 384/391、GiantMIDI 750/782、MAESTRO 7/7）。
- B5：卒年为空 IMSLP 238 个 key（ended = true 25 个）、GiantMIDI 812 个（ended = true 291 个）、MAESTRO 0；生于 1900 年以前而卒年为空的全部 ended = true（IMSLP 7 个、GiantMIDI 71 个）。
- B6：不同 mb_gid：IMSLP 2,903、MAESTRO 44、GiantMIDI 7,872，合起来 7,930；三个来源都有 37 个。同一 gid 对应多个 key：IMSLP 3 个、GiantMIDI 6 个（其中 "Höller, Georg" 和 "Höller, Karl"、"Legrant, Guillaume" 和 "Legrant, Johannes" 可疑）。MAESTRO 改编者 48 行、12 个人名、11 个 gid（Myra Hess 没有）。
- B7：GiantMIDI src_nationality 不是 unknown 且 mb_area 非空的 4,459 个 key、95,371 行。每个 key 的 nationality 只有一个值。

## D. 写计划：完成（2026-11-16）
- out/stage3_composer/stage3_composer_plan.md（37,716 字节，511 行）。内容：A、B、C 的数字；总表设计（三张 composer_map 当来源表，加一张按 mb_gid 一行的总表，用 groupby 加 merge(validate="one_to_one")，不用 pd.concat）；国籍的 5 个方案和覆盖率（没有替用户选）；覆盖率分层和 no_artist；alias_unverified；Brahms accept 的执行步骤；8 个等用户拍板的问题。
- git status：只有 reorg_progress.md 改了，新增 out/stage3_composer/。没有生成总表，没有改脚本、overrides/、validation/、out/ 已有文件和 CLAUDE.md。停下等用户确认。

# 阶段 3 作曲家总表：执行（2026-11-16，用户确认计划后）
用户的 8 个决定：1 三个输出文件、不加总行数列；2 nationality_approx 和 nationality_note（不用出生地补）；3 area 原样、mb_area_country 和 mb_birth_country 只作参考；4 加 mb_ended；5 MAESTRO 5 行选 (b)；6 只当改编者的不进总表；7 9 组合并、列在报告里；8 Brahms accept 最后做（步骤 D，已授权改 work_overrides.csv）。

## A 开工前核对
- GiantMIDI 原表同一个 key 的 birth、death、nationality 都只有一个值，没有空值；不是数字的只有字符串 "unknown"。composer_map_giantmidi.csv 的 src_birth、src_death 已经把 "unknown" 变成空，所以总表的 src_birth_giantmidi、src_death_giantmidi、src_nationality_giantmidi 从原表取，"unknown" 原样保留（计划第 4.2 节）。

## A. 脚本 stage3_composer_master.py：完成
- 输入只读：三张 composer_map、out/stage2_work/maestro_aligned.csv（改编行）、raw/full_music_pieces.tsv、数据库。OUT_DIR = out/stage3_composer/。
- 各来源按 mb_gid 分别汇总，再用 merge(validate="one_to_one") 接到 MB 部分；没有 pd.concat。composer_not_in_master.csv 是三个来源依次写进同一个文件（列相同）。
- 全部断言写在写文件之前，任何一条不过就停，不留半套输出。
- "MAESTRO 改编行合计 47" 的口径：47 是有 gid 的改编行总数。按决定 6，只当改编者的 4 位（10 行）不进总表，所以总表 n_rows_maestro_arranger 合计 37；脚本断言 37 + 10 = 47。计划第 4.5 节写的"总表里改编行合计 47"和决定 6 不能同时成立，这里按决定 6 处理。

## B. 运行和报告：完成
- 第一次运行就通过了全部断言。第二次运行只改了局限说明的一句措辞：除了 City，还有 1 个 Municipality（Varenna）也被上溯了，所以写成"城市（City 或 Municipality）"。最终脚本 SHA-256 前 8 位 80e4a95b。
- 输出：composer_master.csv（7,930 行，35 列）、composer_master_report.md、composer_not_in_master.csv（27,135 行，含 excluded_non_person 48 个）。
- 和计划一致：分层、没进总表的原因、标记数（historical_state 40 位、subdivision 251、city_to_country 66、no_country 5、birth_country_differs 790）、year_conflict（IMSLP 12 个 key 64 行，GiantMIDI 17 个 137 行）、9 组多 key。
- 新数字：分母 (乙)（稿子用）下 nationality_approx 按行 IMSLP 46.36%、MAESTRO 100%、GiantMIDI 57.33%；三个来源合起来 7,280/7,930 位作曲家有 nationality_approx。生于 1880 到 1960 年：Russia 49 位、Soviet Union 28 位。
- 随机 10 行（种子 20261116）年份没有小数点，写在报告第 10 节。

## C. 收尾：完成
- CLAUDE.md 备份到 archive/stage3_pre/CLAUDE.md（cmp 一致）。
- CLAUDE.md：第 4 节加 stage3_composer_master.py、out/stage3_composer/（4 个文件）、archive/stage3_pre/；第 10 节加"阶段 3 作曲家总表"（8 个决定和主要数字）；第 11 节加一条阶段 3 的说明。
- README.md：现状、文件夹表、根目录文件、"平时只需要打开的文件"加了总表报告和总表。

## D. Brahms 的 accept：完成（2026-11-16）
- 备份 archive/stage2_r6/：三个阶段 2 脚本、CLAUDE.md（C 改完之后的版本）、work_overrides.csv、out/stage2_work/ 的 11 个文件，共 16 个，逐个 cmp 一致。
- overrides/work_overrides.csv 追加 1 行（UTF-8、CRLF、7 列，note 用计划里那句）；原有内容逐字节不变，数据行 188 → 189。
- PREVIOUS_MAP 改成 archive/stage2_r6/work_map_maestro.csv（diff 只有这一行）。stage2_work_alignment.py 指纹 db3d7dbf → dba15b06；stage2_title_parser.py 仍是 ceae626c。测试 108、15、5 全部通过。
- 结果和计划第 8 节第 6 条逐项一致：log 189 条全部 applied、n_combos 都是 1；自动接受 667 个组合（1,033 行）不变；override 189 个（243 行）；needs_review 0；exact_catalog_dedup 229 → 228，override_accept 1；Brahms 的 mb_work_gid 仍是 e7aa2f0b，confidence = manual；体裁检查范围内 1 → 0，已由 override 决定的 15 → 16；七项必须为 0 的检查都是 0。
- 和 r6 逐个比较：work_map 856 个组合里只有 Brahms 一个变了；maestro_aligned 只有 1 行变了；候选文件只有 Brahms 两行的 match_method 变了；核对队列只剩表头。
- 发现但没有改的（计划只授权改 PREVIOUS_MAP）：摘要的标题和对比表文字写死成"第六次运行""和第五轮比""archive/stage2_r5"，实际比较的是 r6。另外对比表"自动接受的组合"那一行，上一轮那列按"有 gid 且不在核对里"算（含 override，所以是 832 = 667 + 165），这一轮那列只算自动接受，两列口径不同；第六轮摘要的 694 = 683 + 11 也是同一个原因。
- 文档：CLAUDE.md 第 4 节（work_overrides.csv 189 条、PREVIOUS_MAP、archive/stage2_r6/）、第 10 节（"第七次运行（现行）"，第六次运行改成已被取代，新指纹 dba15b06，摘要的两处已知文字问题）、第 11 节；README.md（核对队列清零、189 条、样本说明）。
- 全部完成，停下等用户确认。没有碰 IMSLP 和 GiantMIDI 的作品层。

# 阶段 3 作曲家总表：小修 r1（2026-11-17）
范围：Subdivision 只保留 9 个，其余上溯到国家；报告加早期和晚期生年清单；局限说明改两处。不碰阶段 1、阶段 2 的脚本和输出。

## A. 备份：完成
- archive/stage3_r1/：stage3_composer_master.py（80e4a95b）、composer_master.csv、composer_master_report.md、composer_not_in_master.csv，4 个文件，逐个 cmp 一致。

## B. 改 stage3_composer_master.py：完成
- 加常量 SUBDIVISIONS_KEPT（9 个）、EXPECTED_SUBDIVISIONS_CLIMBED（12 个）、EXPECTED_NOTE_KEYS_ROWS、PREVIOUS_MASTER（archive/stage3_r1/composer_master.csv）、COLUMNS_ALLOWED_TO_CHANGE。
- 保留的 9 个按名字加类型 Subdivision 匹配，断言各自在总表里只对应一个 area；其他 Subdivision 和城市一样上溯到最近的 Country，标记 subdivision_to_country。
- 新断言（写文件之前）：被上溯的 Subdivision 正好是预期的 12 个；subdivision 和 subdivision_to_country 各来源的 key 数和行数等于用户给的预期；和上一版总表比，行和 mb_gid 顺序相同，只允许 nationality_approx、nationality_note 两列变。写出后读回和内存里的表逐值比较。

## C. 重跑和报告：完成
- 一次通过所有断言。新指纹 6ba1bb63。
- 和上一版比：7,930 行不变；12 行（12 位作曲家）变了，只有 nationality_approx 和 nationality_note 两列，其他 33 列逐值不变（脚本里比一次，另用独立脚本再比一次，结果相同）。composer_not_in_master.csv 和上一版逐字节相同。
- subdivision：IMSLP 20 个 key、170 行；MAESTRO 1 个、6 行；GiantMIDI 239 个、3,417 行。subdivision_to_country：IMSLP 5 个、20 行；MAESTRO 0；GiantMIDI 10 个、71 行。都和预期一致。nationality_approx 非空行数不变。
- 报告：第 0 节（新旧差异，12 行全部列出）、第 4 节新标记、5.1 分成两张表（保留 9 个、上溯 12 个）、8.6（生年早于 1250 的 4 位、晚于 1999 的 4 位）、第 9 节中英文两处措辞（Russia 49 位、Soviet Union 28 位）。
- 8.6 里看到的（只列，没改）：Galileo Galilei（GiantMIDI，name 匹配）配到一位 MB 生年 2007 的 artist，Charles Thuillier 生年 2003，Benjamin Beckman 生年 2000，Anish Dhanrajani 生年 2005。前两个可能是配错人或 MB 年份有误（Claude 的推测，没有查证）。

## D. 收尾：完成
- CLAUDE.md：第 4 节（脚本说明加 PREVIOUS_MASTER 和新指纹 6ba1bb63、archive/stage3_r1/、目录核对说明）；第 10 节"阶段 3 作曲家总表"（决定 2 的 nationality_approx 和 nationality_note 改成新规则、标记数、新加"r1 修订"一段：9 个保留名字、12 个上溯的 area、各来源数字、新旧差异、报告新增内容）。
- README.md：总表一行加了 Subdivision 的新规则；更新日期。
- 没碰阶段 1、阶段 2 的脚本和输出。停下等用户确认。

# 阶段 2 IMSLP 作品层：写计划和只读统计（2026-11-17）
用户已定：规则冻结用 MAESTRO 第七次运行的；候选作曲家只用 usable；全自动、不设核对队列、不写 override；验收 100 个；标题用 src_title；先 URL 精确连接；以后输出写 out/stage2_work/，maestro 换成 imslp。这次只写 out/stage2_work/stage2_imslp_plan.md。

## A1. 指纹：完成
- stage2_title_parser.py ceae626c、stage2_work_alignment.py dba15b06、stage3_composer_master.py 6ba1bb63，都和 CLAUDE.md 一致。E 盘剩 12G。

## A2. 作曲家层：MB artist 类型不是 Person 的（只查不改）：完成
- 库里 artist_type：Person、Group、Other、Character、Orchestra、Choir。
- usable 匹配里不是 Person 的：IMSLP 类型为空 13 个 key、98 行；MAESTRO 0；GiantMIDI 类型为空 37 个 key、288 行，Group 1 个 key、1 行。
- 那个 Group 就是 GiantMIDI 的 "Galilei, Galileo"（1 行，method = name）：MB 条目 360072f9 "Galileo Galilei"，类型 Group，备注 "Japanese rock band"，2007 是成立年份，在 MB 里有 16 个 composer 作品。用户的怀疑成立。
- 类型为空的前几名是普通人名（Charles d'Albert 1809-1886、Otto Langey、Frédéric Boscovitz 1836-1903 等），看起来是 MB 没填类型，不是乐队（Claude 的判断，没有逐个查）。

## B. IMSLP 只读统计：完成
- 脚本都在 Claude 临时目录的 imslp/ 下（imslp_stats.py、imslp_trial.py、equivalence.py），没有改项目里任何文件。
- B1：usable 的 25,969 行按（Composer, src_title）去重还是 25,969 个组合，没有一个组合对应多行（每个 URL 唯一）。
- B2：全表 URL 挂在 MB work 上的 2,891 行（和 CLAUDE.md 一致）；usable 里 2,879 行；其中 70 行连到不止一个 work（最多 15 个）。按行：作曲家在至少一个所连作品上是 composer 的 2,840 行，只是 arranger 或 instrument arranger 的 30 行，三种都不是的 9 行。
- B3：parse_title 不改：读出作品号的组合 53.7%，编号 6.7%，调性 4.9%，体裁 32.9%；什么都没读出的 8,205 个（31.6%）。没读出作品号但像有目录号的 458 个（H. 148、B. 63、M. 63、W. 44、Anh. 21 等）；"Opp." 68 个一个都没读出。这些前缀在 MAESTRO 标题里一个都没有。
- 发现：scope_for 和 surnames 取人名最后一个词当姓，IMSLP 的 "Liszt, Franz" 直接传会得到 "franz"。统计和试跑里把 Composer 翻转成 "Franz Liszt" 再传，规则代码没改。同姓家族（Leopold Mozart、Alessandro Scarlatti、C. P. E. Bach 等）会沿用主名人的目录号归属，合计 58 行。
- B4：559 个 key（3,760 行）在 MB 里没有任何候选作品；候选数中位数 4，最多 Bach 8,047。
- B5：URL 连上的 2,879 行里，作品自己 composer 关系上有年份 1,548 行，只有上级有 22 行，都没有 1,309 行。
- B6 试跑（500 个组合，种子 20261117，现行规则）：自动接受 88 个（17.6%，Wilson 95% 区间 14.5% 到 21.2%）；none 407 个（fuzzy_below_threshold 293、no_candidate 101 为主）；七项必须为 0 的检查都是 0；自动接受的作品里自己有年份的 36/88。每组合约 0.021 秒。样本里 URL 连上的 63 个：规则自动接受的 53 个和 URL 是同一个作品（52 个同一条目、1 个 MB 重复条目）。
- 试跑驱动的可信度：同一段复制的循环跑 MAESTRO 的 807 个单个作曲家组合，auto_method 和 auto_mb_work_gid 和第七次运行 807 个全部相同。
- B7：GiantMIDI 213,556 行里，（作曲家 key, music）等于 IMSLP（Composer, src_title）的 49,234 行，等于（Composer, Work Title）的 24,266 行，两者之一 49,260 行。

## C. 写计划：完成
- out/stage2_work/stage2_imslp_plan.md（34,058 字节，580 行）：A、B 的数字；脚本做法（建议另写 stage2_imslp_alignment.py，导入现有规则函数，每次运行先用 MAESTRO 807 个组合做等价自检）；作曲家名翻转；URL 细则；解析函数适配清单（建议第一轮不改）；覆盖率口径；验收样本；时间和大小估计；8 个等用户拍板的问题。
- 没有改脚本、overrides/、validation/、out/ 已有文件和 CLAUDE.md。停下等用户确认。

# 两个用途写进文档 + 作曲家层只读检查（用途 A）（2026-11-17）
用户说明：IMSLP 作品层计划没有作废，会议后执行，这次不执行。不改现有脚本、overrides/、validation/、out/ 已有文件，不移动、不改名现有文件夹，不自动采用任何新匹配。

## 一.1 备份：完成
- CLAUDE.md（94,896 字节）、README.md（4,064 字节）复制到 archive/purpose_docs_pre/，cmp 一致。

## 一.2 CLAUDE.md 第 1 节后加"两个用途"：完成
- 作为第 1 节下的小节"### 两个用途（2026-11-17 用户定的）"，放在第 1 节末尾、第 2 节之前；内容按用户原文，加三条规则。其他内容没删没改。

## 一.4 新建 out/bias_chapter/：完成

## 一.3 README.md 加"按用途找文件"：完成
- 放在"每个文件夹是什么"之前；用途 A、用途 B 各一张表（文件、是什么、现在的状态）。README 其他内容没改。
- 核对时发现：MAESTRO 的作品层输出（maestro_aligned.csv、work_map_maestro.csv）里没有创作年份的列，只在摘要 1.3 节有统计；README 用途 B 的现状里写明了。

## 二. 作曲家层只读检查（用途 A）：完成
- 新脚本 bias_unmatched_check.py（SHA-256 前 8 位 98b2a895），只读；从 stage1_composer_alignment.py 导入 DB_CONFIG、normalize、flip_comma_name、first_year 和年份常量；数据库连接用完 close()；composer link_type 按名字查并断言唯一（168）。先用 --out 写到临时目录试跑两次，看过结果后改了 4 处（加"命中的 MB 字符串"列、MB 生卒齐全的计数、国籍对比表加分母、D 节结论），再正式运行一次，约 1 分钟，没有缩小范围。
- 输出：out/bias_chapter/unmatched_check.md（64,760 字节）。
- 核对：artist_without_works 的数字和用户给的一致（IMSLP 588 个、2,360 行；GiantMIDI 2,003 个、10,160 行），脚本断言过。C.2 的可比作曲家是 4,455 个（用户说约 4,459 个），报告里写明。
- A（no_artist、n_rows >= 5）：IMSLP 1,067 个 key、16,474 行（占 no_artist 行 65.43%）；GiantMIDI 3,136 个、53,442 行（71.09%）。年份一致：IMSLP 30 个、372 行；GiantMIDI 25 个、665 行。两类办法都找不到相近名字的：IMSLP 929 个 key（89.51% 的范围行），GiantMIDI 2,686 个（86.61%）。
- B：年份一致 IMSLP 179 个 key、921 行（只有一个候选的 167 个、871 行）；GiantMIDI 265 个、1,462 行（只有一个候选的 252 个、1,441 行）。
- 上限（A + B 年份一致）：IMSLP 209 个、1,293 行（来源全部行的 2.40%）；GiantMIDI 290 个、2,127 行（1.00%）。
- C：GiantMIDI src_nationality 56 种；可比 4,455 个 key 里和 MB 一致 88.17%（严格）到 88.62%（宽松）。unknown：usable 组 42.46%，没配上组 93.23%（按 key）。去掉 unknown 后 American 按行 usable 11.44%、没配上 30.66%。
- 文档：CLAUDE.md 第 4 节加了 out/bias_chapter/、out/piece_selection/（未建）、bias_unmatched_check.py、archive/purpose_docs_pre/。和备份 diff：只有新增（第 4 节开头那段在段尾接了一句）。
- 和 CLAUDE.md 不一致、没有改的：第 4 节写 out/stage2_work/ 有 11 个文件，实际 12 个（多了上一个任务写的 stage2_imslp_plan.md，当时不许改 CLAUDE.md）。
- 没有改现有脚本、overrides/、validation/、out/ 已有文件，没有移动或改名文件夹，没有采用任何匹配。停下等用户确认。

## 2026-11-17 来历文档和来历报告（用途 A）：开工前停下

- 列了项目目录，和 CLAUDE.md 第 4 节一致（out/stage2_work/ 仍是 12 个文件，这是已知的不一致，等 A4 改）。指纹没变：ceae626c、dba15b06、6ba1bb63、98b2a895。
- 两个外部文件夹都在。只用了 ls、find、sha256sum，以及带 --no-optional-locks 的只读 git 命令（remote、log、status、diff、ls-tree），没有运行里面的脚本。GiantMIDI 的 .git 修改时间在这些命令之前和之后都是 2026-11-17 18:41（18:39 有 VS Code Copilot 的锁文件），不是这些命令造成的。
- 发现和用户说明不一致的地方，停下报告，A、B 都还没动：上游提交 3d22a5d3（2022-01-21，kongqiuqiang）把 resources/full_music_pieces.csv 提交进了 bytedance/GiantMIDI-Piano 仓库（git 里 8,948,560 字节，SHA-256 前 8 位 d8c57ea3）。raw/full_music_pieces.tsv（88db2e21）和它不是同一份，而和用户自己跑出来的 demo_full 2026-09-16/full_music_pieces.csv 逐字节相同。
- 没有改任何文件（除了这段进度）。

## 2026-11-17 用户追问：作者原版和 composers_manually_checked 有没有"肖邦变英国人"

- 按用户的这次提问，只读了 GiantMIDI 文件夹里作者提交的 resources/full_music_pieces.csv（d8c57ea3，提交 3d22a5d3）和 resources/composers_manually_checked.csv（4841903e，manual_labels/ 下的同名文件 SHA 相同）。用的是 scratchpad 里的 author_nat_check.py，只打印汇总，没有复制进项目，没有写任何项目文件。
- 作者原版：144,079 行、18,067 个 key；Chopin 是 Polish；但 Bach、Saint-Saëns、Massenet、Brahms、Fauré、Ravel、Stravinsky 等也是 British，Byrd 是 1623-1911。和 MB 能比的 key 里，British 而 MB 不是英国或爱尔兰的有 32 个、2,776 行（raw/ 这份是 88 个、4,589 行）。两份都有的 26 个。作者原版没有 200 行上限（Bach 991 行）。
- composers_manually_checked：2,786 行；Chopin Polish、Bach German、Byrd 1543-1623、Saint-Saëns French。按名字翻转连到 raw/ 的 key、再连到 MB 后，British 而 MB 不是英国或爱尔兰的有 13 个（其中 Brahms、Poulenc、Messager 明显错，Julius Benedict、Eugen d'Albert 等可能是移民，算不上错）。
- A、B 仍未开始，等用户回答上一条的三个问题。

## 2026-11-18 来历文档和来历报告（用途 A），按用户 2026-11-18 的回答开工

- A1 完成：CLAUDE.md（97,540 字节）、README.md（8,100 字节）备份到 archive/provenance_docs_pre/，cmp 一致。
- 查到：composers_manually_checked.csv 最早出现在 manual_labels/（提交 f00c0723，2021-11-02，QiuqiangKong），3d22a5d3（2022-01-21）又在 resources/ 放了一份同内容的（SHA-256 前 8 位都是 4841903e）。上游代码里引用它的只有 calculate_statistics.py 第 361 行。
- B 完成：新脚本 bias_data_provenance.py（SHA-256 前 8 位 a1d1aa9c），只写 out/bias_chapter/data_provenance.md（44,490 字节）。先用 --out 写到 scratchpad 试跑两次，改了结论里两处说过头的话（"大部分改对了"改成 32 位里改对 8 位；"论文用人工核对表"改成"作者的统计脚本画国籍图时读它"），单名作曲家的行数改成按代码排序精确核对。
- 主要数字：作者候选表 144,079 行、18,067 个 key、49 位超过 200 行；复现表 213,556 行、27,427 个 key、0 位超过 200 行。British 但 MB 不是英国或爱尔兰：作者候选表 32 位、2,776 行；复现表 88 位、4,589 行；人工核对表 12 位（昨天 scratchpad 算的 13 位用的是另一种连法）。复现表标错的 88 位里 78 位，缓存的 Wikipedia 页上第一个国籍词出自 "Use British English" 这类维护分类。翻页留下的 _tmp.html 是 IMSLP 的 "Bot Check" 页。
- 没有改现有脚本（指纹 0fcf0982、ceae626c、dba15b06、6ba1bb63、98b2a895 不变）、raw/、overrides/、validation/、out/ 已有文件。GiantMIDI 的 .git 修改时间仍是 2026-11-17 18:41。
- A2 到 A5 完成：CLAUDE.md 第 5 节开头加"来历和命名"（两个外部文件夹路径、三样表的名字），A、C 各加一段"来历"，C 的 nationality 那句后面加了 C.4 借用国籍的说明；第 4 节 out/stage2_work/ 改成 12 个文件并列出 stage2_imslp_plan.md，加了 bias_data_provenance.py、data_provenance.md、archive/provenance_docs_pre/。README.md 用途 A 表加 data_provenance.md 一行，表后加一句原始文件的来历。和备份 diff：除了第 4 节"（11 个文件）"那一行按要求改成 12 个，其余都是新增。MAESTRO 的来历用户没有给，没写。
- 停下等用户确认。

## 2026-11-18 作者候选表和 GiantMIDI-Piano 曲目清单（用途 A）

- 开工核对：脚本指纹 0fcf0982、ceae626c、dba15b06、6ba1bb63、98b2a895、a1d1aa9c 和 CLAUDE.md 一致。
- A 探查（scratchpad，只读）：resources/ 的 split 表 143,701 行；giant_midi_piano = 1 的 10,855 行、2,786 位，精选子集（surname_in_youtube_title = 1）7,236 行、1,787 位，和预期相同。
- A 完成：新脚本 bias_giantmidi_corpus.py，报告 out/bias_chapter/giantmidi_corpus.md。按作者代码的规则（相似度 > 0.6、钢琴独奏概率 >= 0.5，标记列 giant_midi_piano = 1 完全一致）得到 10,855 首、2,786 位；精选子集 7,236 首、1,787 位。作者候选表比匹配表多 378 行 = 只在候选表 407 行减只在匹配表 29 行。清单 10,850/10,855 行能在作者候选表找到；人工核对表 2,785/2,786 个名字一对一连上，剩下一行名字栏写的是 "British"。复现表写出时带重音首字母的扩展还没生效（扩展专抓的 13 位 0 位在复现表里）。
- B 完成：新脚本 stage1_giantmidi_authors.py，输出 out/stage1_composer/composer_map_giantmidi_authors2022.csv（18,067 行）和同名 _check.md。自检：两表共有 16,525 个 key，生卒年相同的 14,865 个结果和 composer_map_giantmidi.csv 完全相同；生卒年不同的 1,660 个里 20 个结果不同，配到的 mb_gid 都相同。composer_overrides.csv 里 GiantMIDI 的 override 0 条。分母：作者候选表排除 35 个 key、587 行，分母 143,492 行（规则是 CLAUDE.md 第 8.7 节第 4 条的非人名排除）。
- C 完成：新脚本 stage3_composer_master_authors2022.py，输出 out/stage3_composer_authors2022/（composer_master.csv 7,312 行、composer_not_in_master.csv、composer_master_report.md）。自检：IMSLP 2,903 位、MAESTRO 44 位的行数和国籍都和旧总表相同；新旧都有的 6,954 位 MB 列全部相同。覆盖率（usable，按行）：复现表 59.11%，作者候选表 66.76%，曲目清单 75.09%。British 但 MB 不是英国或爱尔兰：曲目清单 18 位 413 行，作者候选表 33 位 2,777 行，人工核对表 13 位。人工核对表国籍和 MB 一致 1,299/1,428（90.97%）。
- D1 完成：CLAUDE.md、README.md 备份到 archive/authors2022_docs_pre/，cmp 一致。
- D2 到 D4 完成：CLAUDE.md 第 5 节"来历和命名"加了曲目清单的命名和 2026-11-18 的决定；第 5 节 C"来历"第一条拆成用户说明、已核对、dataset.py 版本结论；第 4 节登记了 3 个新脚本和新输出（out/stage1_composer/ 改成 23 个文件）。README.md 用途 A 表加了 2 行。
- 发现、没有处理：raw/ 里多了一个 composers_manually_checked.csv（102,790 字节，和作者的 resources/composers_manually_checked.csv 逐字节相同，文件修改时间 2026-06-04，raw/ 文件夹修改时间 2026-11-18 17:27:11）。这次的脚本都不写 raw/，也不读这个文件。CLAUDE.md 第 4 节列的 raw/ 是 4 个文件，没有它。没有删、没有动，等用户说明。
- 停下等用户确认。

## 2026-11-18 下午：论文用的国籍对比表（用途 A）

- 按用户下午的决定开工：论文里 GiantMIDI 这一侧只用 2026 年复现表和作者人工核对的作曲家表。
- A 完成：新脚本 bias_nationality_comparison.py，报告 out/bias_chapter/nationality_comparison.md，没有连数据库。自检全部通过：IMSLP、MAESTRO 两列（作曲家数和行数）和 composer_master_report.md 第 3 节逐行相同；复现表 27,386 个 key、usable 7,878 个；人工核对表这一列和"曲目清单 作曲家"逐行相同，分母 2,783（去掉 3 个 Folk Songs）；和 MB 一致 1,299、不一致 129，和第 5 节相同。
- 重叠（按 mb_gid，只算 usable）：复现表 7,872 位里 1,574 位在人工核对表里（19.99%）；IMSLP 2,903 位里 1,210 位（41.68%）；人工核对表 1,584 位里 10 位不在复现表里。
- B1 完成：CLAUDE.md、README.md 备份到 archive/manual_table_docs_pre/，cmp 一致。
- B2、B3 完成：CLAUDE.md 第 5 节上午的决定标"已被取代"（原文保留），写入下午的决定；第 5 节加 D（raw/composers_manually_checked.csv，和外部文件夹那份逐字节相同，4841903e，raw/ 现在 5 个文件）；"不复制进本项目"的规则旁注明这一份是用户自己复制的；第 4 节登记新脚本、新报告、新备份；out/stage3_composer_authors2022/ 那一行的"论文里 GiantMIDI 的数字从这里取"改成"只作参考"。README.md 用途 A 表改了新总表报告那一行，加了 nationality_comparison.md 一行。
- 现有脚本和现有输出都没有改。停下等用户确认。

## 2026-11-18 晚上：国籍表加分类（用途 A），停在国籍原则的冲突上

- A1 完成：现在的报告备份到 archive/nationality_review_docs_pre/nationality_comparison.md，cmp 一致。
- A2、A3 的只读核对通过：只算有国籍的分母 IMSLP 2,700、MAESTRO 44、复现表 7,234、人工核对表 1,525；分类表 129 行，名字、人工核对表的国籍、MB 的国家和报告附录 A 逐行相同；category 错误 18（高 9、中 9）、移民或出生地 67、历史疆域 31、可能不是同一个人 4、存疑 9；era_entity、modern_location、follows_principle 只在历史疆域 31 行有值；follows_principle：MB 11、人工核对表 6、两边都行 10、两边都不对 4。
- B2 查到冲突，按要求停下：新原则写"nationality_approx 照 MB 的 area 原样记"，现有规则（CLAUDE.md 第 10 节阶段 3 第 2 条和 r1 修订）是城市和其他行政区上溯到国家。composer_master.csv 7,930 行里 7,847 行和 mb_area 相同，83 行不同：78 行上溯到国家（city_to_country 66、subdivision_to_country 12），5 行 area 是 Europe、留空。
- 没有改 bias_nationality_comparison.py、报告、CLAUDE.md、README.md。A2、A4、A5、B1、B3、B4 都没有做，等用户决定这句话怎么写。

## 2026-11-18 晚上（续）：用户同意建议的措辞，继续

- A2、A4、A5 完成：bias_nationality_comparison.py 改好并重跑（SHA-256 前 8 位 32ad3559），报告 out/bias_chapter/nationality_comparison.md 新加 0.1、2.1、第 6 节，附录 A 加三列。脚本断言并经独立比较核对：除新加部分、脚本指纹和运行时间外，旧报告 539 行逐行相同；故意改一个字、删一行，断言都会停。
- B1 完成：CLAUDE.md、README.md 备份到 archive/nationality_review_docs_pre/，cmp 一致。
- B2 到 B4 完成：CLAUDE.md 第 10 节阶段 3 第 2 条下加国籍原则（用户同意的措辞）；第 5 节下午的决定改了 200 行上限的原因和"反映 2026 年的 IMSLP"的缺口；第 5 节 D 加 Charles Collin；第 4 节登记分类表、新备份和脚本新指纹 32ad3559。README.md 改了用途 A 表的报告一行和 validation/ 一行。out/stage3_composer/composer_master_report.md 第 9 节没有改，阶段 3 没有重跑。
- 停下等用户确认。

## 2026-11-18 晚上（再续）：报告开头那行改成新措辞

- 按用户同意，out/bias_chapter/nationality_comparison.md 开头那行的 200 行上限改成 CLAUDE.md 第 5 节的新措辞。bias_nationality_comparison.py 的逐行比较只放行这一处措辞，其余照旧断言；脚本新指纹 7682bf09，CLAUDE.md 第 4 节已更新。
- 停下等用户确认。

## 2026-11-18 晚上：没配上 MB 的作曲家随机抽样检查（用途 A）

- 新脚本 bias_unmatched_audit.py（0434513b），报告 out/bias_chapter/unmatched_audit.md。总数和预期相同：IMSLP 7,579、复现表 19,508。各抽 100 个，种子 20261118。pg_trgm 没有启用，没有安装，用 rapidfuzz 预筛加 difflib。
- 结果：有候选的 key IMSLP 78、复现表 73；候选名字完全相同的 key IMSLP 9、复现表 14，no_artist 的样本里都是 0。没有判断候选是不是同一个人。
- 独立核对：重新抽样得到相同的 200 个 key；打印的 375 个候选的名字、类型、年份、area、作品数、录音数重新查库，0 处不同。
- CLAUDE.md 备份到 archive/unmatched_audit_docs_pre/，第 4 节登记脚本、报告、备份，第 5 节记 MuseScore 的决定。README.md 没有改。
- 停下等用户确认。

## 2026-11-18 深夜：阶段 1 的两条新规则 r2（用途 A）

- D1 完成：CLAUDE.md、README.md 备份到 archive/stage1_r2_docs_pre/，cmp 一致。
- A 完成：新脚本 stage1_composer_alignment_r2.py（3e5e57f0），25 条已知答案通过；用阶段 1 现有函数重算两张旧对照表全部 key，结果和旧表相同。
- B 完成：composer_map_imslp_r2.csv（新接受 208 个 key、1,062 行）、composer_map_giantmidi_r2.csv（321 个 key、1,898 行）、composer_map_manual_checked.csv（自己的名字，阶段 1 规则 1,575 位，加两条新规则 1,627 位）。和借桥结果比：相同 1,576 位，配到不同的 0 位，只有借桥配上 8 位，只有这次配上 51 位。
- C 完成：out/stage1_composer/stage1_r2_report.md。判断表"是、很可能"的 17 个 key：配上且 gid 相同 7 个，没配上 10 个；判断为"MB 里没有"的 166 个 key，新规则配上 0 个。独立复查（只用 SQL 和原始文件）：旧列没有变，新接受的配对没有违反规则。
- D 完成：CLAUDE.md 写入原则、判断表、新脚本、新对照表、新报告和"还没验收"。README.md 没有改。阶段 3 和 nationality_comparison.md 没有改。
- 年份口径用户这次没有选，按 prompt 原文用阶段 1 现有规则；方案 A 会少接受 7 个，见报告第 6 节。停下等用户确认。

## 2026-11-19：阶段 1 修订 r3（用途 A）

- A 完成：stage1_composer_alignment_r3.py（d72b5794）由 r2 脚本复制后改 4 处（年份方案 A、规则二不再生成 drop_suffix、IMSLP 上限、同一来源一位 MB 作曲家只给一个 key）。33 条已知答案通过。输出 composer_map_imslp_r3.csv（新接受 196 个 key、1,025 行）、composer_map_giantmidi_r3.csv（314 个 key、1,885 行）、composer_map_manual_checked_r3.csv（51 位）。
- B 完成：out/stage1_composer/stage1_r3_report.md（46,099 字节）。r2 接受、r3 不接受 20 个（IMSLP 12、复现表 7、人工核对表 1），r2 没接受、r3 接受 0 个。预期核对：第 1 处去掉的正好是 r2 报告第 6 节的 7 个；第 2 处去掉的正好是 IMSLP 的 3 个。独立复查（只用 SQL 和原始文件）：r2、r3 都接受或都不接受的行完全相同，新接受的行没有违反 4 处改动。r2 脚本、r2 输出、旧对照表、阶段 3、nationality_comparison.md 的指纹都没变。
- C 完成：CLAUDE.md 备份到 archive/stage1_r3_docs_pre/，cmp 一致。第 4 节脚本清单、输出清单、备份清单和第 11 节写入 r3，r2 的条目各加"已被 r3 取代，只作比较"。阶段 3 和国籍对比表没有重跑。停下等用户确认。

## 2026-11-19：r3 验收后重跑总表和国籍对比（用途 A）

- 用户决定：r3 对照表加复核修正表验收通过，第 3、4 处改动保留。
- A 完成：新建 validation/stage1_r3_review.csv（utf-8-sig，按用户给的内容一字不改，SHA-256 前 8 位 0f822980）。其中 4 行 evidence 网址里有没加引号的英文逗号，标准 CSV 读成 7 列；共用函数把第 6 列以后拼回 evidence。共用函数在新脚本 stage1_r3_review.py（load_reviewed_map），不另存对照表。检查全部通过：5 个 key 都在 IMSLP r3 对照表里；reject 3 个（Müller, Carl Friedrich、Stith, David Joseph、Teixeira, Antonio Borges）现在是 r3 规则二接受、gid 相同；accept 2 个（Szopski, Felicjan、Droste-Hülshoff, Annette von）r3 不接受、r2 规则一接受、gid 相同。套用后 IMSLP usable 3,101 个、26,992 行；复现表 8,192 个、127,559 行；人工核对表 1,626 位，和预期相同。
- B 完成：新脚本 stage3_composer_master_r3.py（f5bc2ee0），国籍判断照抄阶段 3（函数 build_mb_part，C 也用它）。输出 out/stage3_composer_r3/（composer_master.csv 8,368 行、composer_master_report.md、composer_not_in_master.csv）。旧总表 7,930 位，新总表 8,368 位，多 438 位（IMSLP 新 usable 195 个 key、复现表 314 个，都配到旧总表没有的作曲家），少 0 位；旧总表的 7,930 行在新总表里逐列相同（脚本自检，加独立复查）。上溯到国家 78 → 95 位（城市 66 → 81，行政区 12 → 14，新多出 Cornwall、İstanbul），Europe 留空 5 → 5 位。旧总表三个文件指纹没变（cc568f88、306036b4、e18cfdb7）。
- C 完成：新脚本 bias_nationality_comparison_r3.py（8631c0d0），输出 out/bias_chapter/nationality_comparison_r3.md（69,553 字节，SHA-256 前 8 位 21965feb）。旧脚本和旧报告没动（7682bf09、6ed4db4c）。人工核对表改用自己直接对齐的结果（r3 对照表套用复核修正表），国籍用 stage3_composer_master_r3.py 的 build_mb_part 从 MB 取，也在新总表里的 1,610 位 MB 的列和总表逐个相同。旧版数字用旧脚本的函数重算，和旧脚本的断言相同。有国籍的作曲家：IMSLP 2,700 → 2,865，复现表 7,234 → 7,527，人工核对表 1,525 → 1,558，MAESTRO 44 不变。人工核对表和 MB 一致的比例 90.97% → 91.03%（1,299/1,428 → 1,329/1,460）；标 British、MB 不是英国或爱尔兰的 13 → 13 位。旧分类表 129 行：沿用 127 行，列出 2 行（François Le Cocq、Louis XIII King of France，直接对齐没配上），新出现的不一致 4 位（未分类）。
- D 完成：CLAUDE.md 备份到 archive/stage3_r3_docs_pre/，cmp 一致。改了 9 处：第 4 节开头按日期的记录（补 r3 和这次的新文件）、validation 清单（复核修正表）、脚本清单（r3 条目写验收决定，新加 3 个脚本）、输出清单（r3 对照表条目写验收，新加 out/stage3_composer_r3/ 和 nationality_comparison_r3.md）、备份清单（archive/stage3_r3_docs_pre/）、第 5 节 D（改成指向人工核对表 r3 对照表和复核修正表）、第 11 节（r3 已验收，nationality_comparison_r3.md 等审）。README.md 没有改。停下等用户确认。

## 2026-11-19：国籍对比 r3 收尾、年代对比（用途 A）

- 用户决定：nationality_comparison_r3.md 收尾后是论文用的国籍对比表，旧版 nationality_comparison.md 保留，只作比较。
- A 完成：现在的 nationality_comparison_r3.md（21965feb）和改之前的复核修正表（0f822980）备份到 archive/nationality_r3_pre/，cmp 一致。复核修正表 4 个带逗号的 evidence 网址加了英文双引号，别的没动，新指纹 4678022d；用标准 CSV 读出 5 行、每行 6 列，和原来拼回的结果逐格相同。stage1_r3_review.py 删掉拼回处理，改用标准读法（每行必须 6 列），新指纹 0a8f9aef，检查结果和之前相同。新建 validation/manual_checked_vs_mb_review_r3.csv（4893f239，CRLF 和旧表相同）：旧分类表去掉 François Le Cocq、Louis XIII King of France，保留的 127 行逐字节照抄，末尾加 4 行（composer_name、两列国籍按第 6.4 节填，era_entity、modern_location、follows_principle 留空）。bias_nationality_comparison_r3.py 改用新分类表（2097dd72），重跑覆盖 nationality_comparison_r3.md（43665477）。第 6.1 节：错误 18（高 9、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 4、存疑 8、未分类 0，合计 131，和预期相同；第 2、3、4、5、7 节和备份逐字相同（脚本自检）。中途发现一处变量名冲突（第 0、6 节的去掉、加上行数被第 1 节的借桥比较覆盖），试运行时改正，正式运行的数字是 2、4。
- B 完成：新脚本 bias_era_comparison.py（b8afb67a），输出 out/bias_chapter/era_comparison.md（18,332 字节，3905cd6a）。来源、对照表、分母和国籍对比 r3 相同；MB 出生年取自新总表，人工核对表不在新总表的 16 位用 build_mb_part 从 MB 取。自检全部通过：每列加起来等于分母，配上 MB 的 key IMSLP 3,101、MAESTRO 44、复现表 8,192、人工核对表 1,626，IMSLP 重算的最早作品年份和对照表 src_year_first_min 逐个相同。有 MB 出生年的作曲家：IMSLP 2,934、MAESTRO 44、复现表 7,406、人工核对表 1,590。来源出生年：复现表只有 4 位数字（6,234）和 unknown（21,152），人工核对表另有 1 个 "1493 or 1494"（取 1493），解析不了的 0 个。来源出生年和 MB 出生年落在同一组：复现表 4,934/5,001（98.66%），人工核对表 1,540/1,560（98.72%）。
- C 完成：CLAUDE.md 备份到 archive/era_docs_pre/，cmp 一致。改了：第 4 节开头按日期的记录（加这次的新文件和两个备份）、validation 清单（旧分类表注明只作比较；复核修正表改成标准 CSV 和新指纹；新分类表一条）、脚本清单（stage1_r3_review.py、bias_nationality_comparison_r3.py 的新做法和新指纹；bias_era_comparison.py 一条）、输出清单（nationality_comparison_r3.md 是论文用的国籍对比表；era_comparison.md 等审）、备份清单（archive/nationality_r3_pre/、archive/era_docs_pre/）、第 5 节"论文用的国籍对比表"那句和第 5 节 D 末句、第 11 节 r3 条目。README.md 没有改。停下等用户确认。

## 2026-11-20：年份对不上的配对清单、各年代配上 MB 的比例（用途 A）

- A 完成：新脚本 bias_era_year_mismatch.py，输出 out/bias_chapter/era_year_mismatch.md。只列清单、只做统计，不改任何配对，除报告外没有写任何文件。出生年相差超过 10 年：复现表 98 位、人工核对表 28 位，和年代对比第 5 节相同（脚本自检）。IMSLP（method 不是 imslp_url、MB 有出生年、作品有年份的 543 位里）最早作品年份早于 MB 出生年加 10 的 16 位、晚于 MB 卒年加 50 的 1 位，共 17 位，全部列出。每行写了 MB 作品数、录音数、IMSLP 链接是否指向这个 key、同一位 MB 作曲家在别的来源里的 key 和年份。
- B 完成：同一报告第 5 节，各年代配上 MB 的比例（人工核对表、复现表按自己的出生年，IMSLP 按最早作品年份）。自检通过：作曲家数加起来等于 10,485、27,386、2,783，配上的加起来等于 3,101、8,192、1,626。
- C 完成：CLAUDE.md 备份到 archive/era_mismatch_docs_pre/，cmp 一致。第 4 节脚本清单、输出清单、备份清单各加一条，第 11 节 r3 条目加一句"era_year_mismatch.md 等聊天里的 Claude 审，审完会往复核修正表加 reject，然后重跑阶段 3、国籍对比 r3 和年代对比"。停下等用户确认。

## 2026-11-20：复核修正表加 36 行 reject，重跑论文用的最终版本（用途 A）

- 用户决定：清单 era_year_mismatch.md 里 36 个配对加进复核修正表并 reject；Gerald Tyrwhitt 的国籍分类改成"错误"；然后重跑阶段 3、国籍对比和年代对比，作为论文的最终版本。
- 备份：archive/review_r4_pre/（11 个文件，逐个 cmp 一致）：复核修正表（4678022d）、新分类表（4893f239）、out/stage3_composer_r3/ 的 3 个文件、nationality_comparison_r3.md、era_comparison.md，以及这次要改的 4 个脚本（stage1_r3_review.py 0a8f9aef、stage3_composer_master_r3.py f5bc2ee0、bias_nationality_comparison_r3.py 2097dd72、bias_era_comparison.py b8afb67a）。
- A 完成：复核修正表末尾加 36 行 reject（IMSLP 13、复现表 10 加 12、人工核对表 1），source 写 imslp、giantmidi、manual_checked，key、reason、evidence 加英文双引号；原来 5 行逐字节不变。新指纹 b052d3e4。标准 CSV 读出 41 行、每行 6 列。stage1_r3_review.py 改了三处：reject 不再要求是 r3 规则新接受的 key，只要现在 usable、配到所写的 gid（这次有 26 行是阶段 1 配上的）；evidence 可以是文字说明，是网址的必须是 IMSLP 的；EXPECTED_USABLE 改成新数字。检查全部通过：36 行的 key 都在对应 r3 对照表里、usable、gid 相同；套用后 IMSLP 3,088 个（26,927 行）、复现表 8,170 个（127,445 行）、人工核对表 1,625 位，和预期相同。新指纹 7c20ddf9。
- B 完成：新分类表去掉 Nils Larsen 一行；Gerald Tyrwhitt 一行的 category 改成"错误"、confidence 改成"高"、note 按用户给的改；其余 129 行逐字节不变，仍是 CRLF。130 行，新指纹 72a9d82d。
- C 完成（覆盖前的文件在 archive/review_r4_pre/）：
  - 阶段 3：stage3_composer_master_r3.py 改了自检（n_rows 合计换新数字；旧 key 仍 usable、新旧作曲家逐列相同两条把 reject 的 key 和它们配到的作曲家除外；新加和上一版 r3 总表的比较：不涉及 reject 的作曲家逐列相同，消失的必须都在 reject 里），报告第 1 节对复核修正表的描述改成现在的，第 4 节列出去掉的作曲家，新加 4.1 节，第 0 节写明改了哪些自检。重跑：总表 8,346 位，比上一版去掉 22 位（全部在 7,930 位的旧总表里，没有别的 key 再用到），和预期相同。脚本 9aa36484；composer_master.csv 2a690e30、composer_master_report.md 5cac89cc、composer_not_in_master.csv 03cbd521。
  - 国籍对比：bias_nationality_comparison_r3.py 换新数字（usable、有国籍、新分类表计数和指纹、新总表指纹），新旧分类表比较允许 Gerald Tyrwhitt 一行不同，新加人工核对表有国籍、一致、不一致的断言，和上一版逐字相同的检查缩小到第 4 节；新加 6.5 节，第 0 节写明改了哪些自检。第 6.1 节：错误 19（高 10、中 9）、移民或出生地 70、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130；人工核对表有国籍 1,557、一致 1,329、不一致 130，都和预期相同。脚本 44729e98，报告 736bf401。
  - 年代对比：bias_era_comparison.py 换新数字，新加第 7 节"按作曲家在来源里的行数分层"：18% 和 68% 最早出自 archive/out_stage1b/composer_report.md 的"n_rows 分层命中率"；同样的 4 组（1、2 到 9、10 到 99、100 以上，排除非人名），每组作曲家数和阶段 1b 逐组相同。IMSLP 现在 19.51%、34.84%、56.72%、67.57%（阶段 1b 18.72%、32.89%、55.18%、67.57%，阶段 1b 的"配上"是 method 不是 unmatched，现在是 usable）。脚本 11fa33cb，报告 76882615。
- D 完成：新脚本 bias_unverified_sample.py（307b6207），输出 out/bias_chapter/unverified_matches_sample.md（12ab57bc）。只列不改。范围（usable、method 不是 imslp_url 也不是 r3_review_accept、年份无法核对）：IMSLP 285 个（sort_name 266、name 18、alias 1）、复现表 1,144 个（sort_name 1,077、name 57、imslp_url_ambiguous 10）、人工核对表 27 个（sort_name 26、name 1）。每个来源随机抽 30 个（种子 20261121）。imslp_url_ambiguous 按字面不是 imslp_url，留在范围里，单独计数。
- E 完成：CLAUDE.md 备份到 archive/review_r4_pre/，cmp 一致。改了：第 4 节开头按日期的记录（2026-11-20 的新文件和备份）；validation 清单（复核修正表加 36 行 reject 和新指纹 b052d3e4，其中 12 行复现表用 IMSLP 作品年份作证据、用户同意；新分类表的两处改动和新指纹 72a9d82d）；脚本清单（4 个脚本的改动和新指纹；bias_era_year_mismatch.py 注明没有重跑；新加 bias_unverified_sample.py）；输出清单（新总表、国籍对比、年代对比是论文用的最终版本和新指纹；era_year_mismatch.md 已审；新加 unverified_matches_sample.md 等审）；备份清单（archive/review_r4_pre/）；第 5 节 D（usable 1,625、复核修正表里有 1 行人工核对表的）；第 11 节 r3 条目。README.md 没有改。停下等用户确认。

## 2026-11-20：四类有风险的配对，完整清单（用途 A）

背景：聊天里的 Claude 审了 unverified_matches_sample.md，复现表 30 个样本里有 3 个配错（Carroll, Earl；Moss, John；Galilei, Galileo）。这一步只列清单、只做统计，不改任何配对。

- A 完成：新脚本 bias_risky_matches.py（7ab40960），输出 out/bias_chapter/risky_matches.md（2314046b）。按 MB 作曲家（gid）每位一行，四个来源（包括 MAESTRO）的 key、method、来源年份、n_rows 写在同一行。对照表同国籍对比 r3（三张 r3 对照表套用复核修正表 b052d3e4，MAESTRO 用现有对照表），只看 usable。自检：分母和 usable（3,088、44、8,170、1,625）；新总表 2a690e30 的 8,346 位等于 IMSLP、MAESTRO、复现表 usable 的 gid；人工核对表 1,609 位也在总表、国籍逐个相同，另 16 位用 build_mb_part 取；抽样报告的范围重算后按 method 的人数和它第 1 节相同（285、1,144、27）。
  - 第一类（抽样报告范围里、MB 出生年 >= 1930）94 位：IMSLP 11、复现表 93、人工核对表 1。
  - 第二类（MB 类型不是 Person 也不是空）1 位：Galileo Galilei（Group，日本摇滚乐队）。
  - 第三类（nationality_approx 不是欧洲、美加澳新，且没有 imslp_url 的 key）156 位，26 个取值。"欧洲"用联合国 M49，加已不存在的欧洲国家和阶段 3 保留的欧洲 Subdivision；Türkiye、Azerbaijan、Georgia、Kazakhstan、Greenland 按 M49 算欧洲以外。nationality_approx 为空的不算进第三类（为空且没有 imslp_url 的有 459 位，报告里写了人数，没有列出）。imslp_url_ambiguous、r3_review_accept 按字面不是 imslp_url。
  - 第四类（同一来源两个以上 key 配到同一位，至少一个不是 imslp_url）9 位：IMSLP 3、复现表 6。
  - 四类合计去重 248 位。抽样里查出的 3 个配错都在第一类。
- B 完成：CLAUDE.md 备份到 archive/risky_docs_pre/（1 个文件，cmp 一致）。第 4 节脚本清单加 bias_risky_matches.py，输出清单加 risky_matches.md（等审），备份清单加 archive/risky_docs_pre/；第 11 节 r3 条目末尾加一句：risky_matches.md 等聊天里的 Claude 审，审完连同抽样里查出的 3 个配错一起加进复核修正表，再重跑阶段 3、国籍对比和年代对比，作为最后一轮。别的地方没改。停下等用户确认。

## 2026-11-20：最后一轮，风险清单的审查结果加进复核修正表，重跑并冻结（用途 A）

- A 完成：11 个文件的 SHA-256 前 8 位和 CLAUDE.md 一致（复核修正表 b052d3e4、复核脚本 7c20ddf9、stage3_composer_master_r3.py 9aa36484、bias_nationality_comparison_r3.py 44729e98、bias_era_comparison.py 11fa33cb、新总表 2a690e30、5cac89cc、03cbd521、国籍对比 736bf401、年代对比 76882615、新分类表 72a9d82d）。除新分类表外的 10 个文件和 CLAUDE.md 复制到 archive/review_r5_pre/（11 个文件），逐个 cmp 一致。
- B 完成：70 行先写到 scratchpad，SHA-256 前 8 位 d7777edd（每行 LF、UTF-8、无 BOM），和预期相同；原样追加到复核修正表末尾（原来的行是 LF、文件开头有 BOM，末尾已有换行）。检查：新文件逐字节等于旧文件加这 70 行；标准 CSV 读法 111 行、每行 6 列；reject 109、accept 2；imslp 37（reject 35、accept 2）、giantmidi 73、manual_checked 1；(source, key) 没有重复；新 70 行的 source、key、mb_gid 和给的逐个相同（imslp 19、giantmidi 51，全是 reject）。新指纹 76042586。
- C 完成：stage1_r3_review.py 改了 REVIEW_SHA（b052d3e4 → 76042586）和 EXPECTED_USABLE（IMSLP 3,069 个、26,888 行；复现表 8,119 个、127,253 行；人工核对表 1,625 位）。直接运行通过：111 行全部检查通过（70 行新 reject 都是现在 usable、配到所写的 gid），套用后 usable 和上面相同。脚本新指纹 811412f6。
- D 完成：stage3_composer_master_r3.py 改了 EXPECTED_USABLE_ROWS（IMSLP 26,888、MAESTRO 1,276、GiantMIDI 127,253）和 PREVIOUS_R3_MASTER（archive/review_r5_pre/composer_master.csv，2a690e30）；"和上一版比"改成只把这一轮 70 行 reject 配到的作曲家除外（上一版的复核修正表 archive/review_r5_pre/stage1_r3_review.csv 用来分出这一轮的行，前 41 行必须和它相同）；消失人数 51 和总人数 8,295 改成对不上就停；新加 6 位只去掉一个 key 的检查（MB 的列不变，只许和来源 key 有关的列变）。重跑通过：8,295 位，消失 51 位，都是这一轮 reject 配到的；6 位正是 Guillaume Legrant、Johann Strauss II、Jules Massenet、Carl Møller、Henry Smart（a67de740）、Karl Höller；其余作曲家和上一版逐列相同。报告新加 4.2 节。脚本 69b025e0；输出 composer_master.csv 0940acdb、composer_master_report.md 26a01ec6、composer_not_in_master.csv e360dd50。D.3（上一版 → 这一版，脚本外用 pandas 在两张 composer_master.csv 上数的，和报告第 5 节一致）：city_to_country 80 → 76，subdivision_to_country 12 → 11，合计 92 → 87；Europe 留空 5 → 5；historical_state 44 → 44；一个 mb_gid 对应几个 key 的组 9 → 3（IMSLP 3 → 1，复现表 6 → 2）。
- E 完成：bias_nationality_comparison_r3.py 改了新总表指纹（2a690e30 → 0940acdb）、EXPECTED_NEW_USABLE（3,069、44、8,119、1,625）、EXPECTED_NEW_NAT_DEN（取自新总表报告第 6 节：2,833、44、7,459），上一版报告换成 archive/review_r5_pre/nationality_comparison_r3.md（736bf401）。逐字相同的检查原来只查第 4 节，第一次改成第 4、6 节和附录 A、B，运行时在写文件之前停了：第 6 节开头国籍原则那段引用新总表"上溯到国家"的人数（92 → 87），随新总表变。在 scratchpad 试跑核对过：第 1、4 节、第 6.1 到 6.5 节、附录 A、B 都逐字相同，只有那一段的两个数不同。于是比较范围改成第 1、4 节、第 6.1 到 6.5 节、附录 A、B。人工核对表有国籍 1,557、一致 1,329、不一致 130，分类计数不变，新分类表没改。另把开头一句过时的话改了：原来写"复核修正表里没有人工核对表的行"，现在写"只有 1 行：Nils Larsen reject"。脚本 9e02b4d9，报告 c36297d3。
- F 完成：bias_era_comparison.py 改了新总表指纹（2a690e30 → 0940acdb）和 EXPECTED_USABLE（3,069、44、8,119、1,625），第 0 节加一行写明。重跑通过：第 7 节每组作曲家数仍和阶段 1b 报告逐组相同。有 MB 出生年的作曲家 IMSLP 2,903、MAESTRO 44、复现表 7,337、人工核对表 1,589。第 7 节 IMSLP 1 行 19.28%、100 行以上 67.57%。脚本 db95b5b6，报告 90ad12e9。
- G：bias_era_year_mismatch.py、bias_unverified_sample.py、bias_risky_matches.py 没有重跑，写死的数字是这一轮 reject 之前的，在 CLAUDE.md 里注明（见 I）。
- H 第 1 项完成：最终版 14 个文件复制到 archive/frozen_2026-11-20/（平放，文件名不重复），逐个 cmp 一致：复核修正表 76042586、三张 r3 对照表（imslp 9156533d、giantmidi f7c38c42、manual_checked 2506ccd9；这三张本身没变，读时套用复核修正表）、新总表 0940acdb、26a01ec6、e360dd50、国籍对比 c36297d3、年代对比 90ad12e9、新分类表 72a9d82d、4 个脚本（stage1_r3_review.py 811412f6、stage3_composer_master_r3.py 69b025e0、bias_nationality_comparison_r3.py 9e02b4d9、bias_era_comparison.py db95b5b6）。
- H 第 2 项和 I 完成：CLAUDE.md（改之前的版本在 archive/review_r5_pre/）新加"## 0. 冻结：论文用的最终数据（2026-11-20）"，列出 14 个文件的路径和 SHA-256 前 8 位，写明以后论文数字以它们为准、改任何一个都要先问用户。第 4 节：开头的目录说明补上 risky 和最后一轮的文件和目录；复核修正表一条写入 70 行（IMSLP 19、复现表 51、人工核对表 0，reason 注明把握程度）和新指纹 76042586；4 个脚本的新指纹和改了的常量；bias_era_year_mismatch.py、bias_unverified_sample.py、bias_risky_matches.py 注明最后一轮之后没有重跑（bias_unverified_sample.py 重跑不会停、会覆盖已审的报告，所以注明不要重跑）；新总表、国籍对比、年代对比的新指纹和"已冻结"；抽样报告、风险清单两条改成"已审"并写上审查结果；备份清单加 archive/review_r5_pre/ 和 archive/frozen_2026-11-20/。第 11 节 r3 条目改成最后一轮已完成、数据已冻结、下一步是写稿，删掉过时的"等聊天里的 Claude 审"（全文已没有这句）。冻结目录 14 个文件在改完 CLAUDE.md 后再次 cmp，全部一致。停下等用户确认。

## 2026-11-20 深夜：Wikidata 公民身份试探（用途 A，只读、只数、只抽查，不进论文数字）

- A 完成：14 个冻结文件的 SHA-256 前 8 位和 CLAUDE.md 第 0 节逐个相同（脚本开头断言）。
- B 完成：新脚本 bias_wikidata_probe.py。写脚本之前发过一次 LIMIT 5 的测试查询，看 P839 的写法，结果没存盘、不进数字。主查询（P839、P31 = Q5、P569、P27 和它的英文名）第一次就成功：2026-11-20T10:32:18 UTC，9.5 秒，21,200 行，17,794 个条目，17,849 个不同的 P839 值；没有用到去掉英文名的备用查询。原始结果存在 out/bias_chapter/wikidata_probe/（main.json、main_meta.json）。User-Agent 只写通用的研究用途，没有个人信息。
- C 完成：整理办法是网址解码、下划线换空格、去掉 "Category:"；逐字和 key 比较，不按名字猜。IMSLP 对上 3,972 个 key，复现表 10,666 个。一个 P839 值对应多个条目的 0 个（整理后一个 key 对应多个条目的 2 个）；有多个公民身份的条目 2,062 个。
- D 完成：分母 10,485、27,386，MB 有国籍 2,833、7,459，和预期相同。补充组（MB 没有、Wikidata 有）IMSLP 1,026 个 key（9.79%），复现表 2,834 个（10.35%）；IMSLP 按行 5,794 行（10.76%）。
- E 完成：两个来源各两组的前 20 个公民身份，英文名原样。
- F 完成：种子 20261122，IMSLP 30 个、复现表 30 个（复现表先去掉和 IMSLP 样本同名的 key），60 个条目；样本查询 2026-11-20T10:32:37 UTC 一次成功，60 行。样本表 out/bias_chapter/wikidata_probe_sample.md。
- G 完成：报告 out/bias_chapter/wikidata_probe.md。运行结束时 14 个冻结文件的指纹和开始时逐个相同（脚本断言）。改了一处报告标题编号后重跑过一次，重跑读的是存盘结果，没有再查询 Wikidata。文件指纹：脚本 ac8d2847、报告 6e1d9e7f、样本表 b7984e31、main.json e8f72d8c、sample_labels.json 944655f2。CLAUDE.md 没有改（用户这次只允许追加 reorg_progress.md）。停下等用户确认。

## 2026-11-21：Wikidata 试探记进 CLAUDE.md；用存盘结果核对 MB 配对的出生年（用途 A，只读，不联网）

- A 完成：14 个冻结文件的指纹和 CLAUDE.md 第 0 节逐个相同；5 个试探文件 bias_wikidata_probe.py ac8d2847、wikidata_probe.md 6e1d9e7f、wikidata_probe_sample.md b7984e31、main.json e8f72d8c、sample_labels.json 944655f2，和给的相同。
- B 完成：CLAUDE.md 复制到 archive/wikidata_probe_pre/，cmp 一致；在第 0 节末尾加小节"Wikidata 试探（2026-11-20）"：用途 A；用户同意后联网查过，3 次查询；5 个试探文件和指纹；存盘结果在就不再联网；主要结果（补充组 IMSLP 1,026、复现表 2,834；两边合计 36.80%、37.58%）；用户决定只作稳健性检验、不并进国籍对比、冻结数据不变；这次的新脚本和新报告。
- C 到 F 完成：新脚本 bias_wikidata_birthcheck.py（4d9613bd），报告 out/bias_chapter/wikidata_birthcheck.md（1f3521da）。不联网，只读存盘的 main.json（行数 21,200、条目 17,794 和试探相同，脚本断言）。C：usable IMSLP 3,069、复现表 8,119（和预期相同）；能比较的 IMSLP 2,433（相同 2,365、差 1 到 2 年 41、差 3 到 10 年 20、差 10 年以上 7），复现表 5,980（5,704、122、122、32）；Wikidata 有出生年、MB 没有的 46、285；没对上或 Wikidata 没有出生年的 590、1,854。D：reject IMSLP 35、复现表 73（和预期相同）；能比较的 IMSLP 7（全部差 10 年以上），复现表 12（差 10 年以上 11、相同 1：Höller, Georg）。E：第 3.1 节 39 个，第 3.2 节 1 个；MB comment 来自数据库只读查询，连接已关闭。F：结束时 14 个冻结文件的指纹和开始时逐个相同（脚本断言，跑完又在 shell 里算了一遍）。重跑过一次：加了一句"imslp_url 配对和 Wikidata 一致不算独立旁证"的说明，修了一处空格；数字没变。CLAUDE.md 那一小节补上了新脚本和报告的指纹和主要结果。停下等用户确认。

## 2026-11-21：复核修正表加 10 行 reject（Wikidata 出生年核对加 IMSLP 查证），重跑并重新冻结（用途 A，不联网）

- A 完成：14 个冻结文件的指纹和 CLAUDE.md 第 0 节逐个相同，出生年核对报告 1f3521da 也相同。这一轮要改的 11 个文件（复核修正表、4 个脚本、新总表 3 个文件、国籍对比、年代对比、CLAUDE.md）复制到 archive/review_r6_pre/，逐个 cmp 一致。
- B 完成：10 行的 gid 取自现在套用复核修正表后的对照表；每行的 key 在对照表里逐字节相同（都已是 NFC），现在 usable，gid 那位的 mb_name_latin 和生卒年和出生年核对报告第 3.1 节对应行相同。7 位 MB 作曲家：Thomas Carter 37bb0fed、Antoine Gilis 2eae8855、Émile Wesly dde230c6、Francisco Delgado 35b97765、Robert Emmerich 2bf41e59、Oliver King 7895a916、William Marshall a5969d99。写法同原表（key、reason、evidence 加双引号，LF，UTF-8 无 BOM），追加后新文件逐字节等于旧文件加这 10 行。121 行：reject 119（imslp 38、giantmidi 80、manual_checked 1）、accept 2，(source, key) 没有重复。新指纹 076255a0。
- C 完成：stage1_r3_review.py 改了 REVIEW_SHA（076255a0）和 EXPECTED_USABLE（IMSLP 3,066 个、26,877 行；复现表 8,112 个、127,208 行；人工核对表 1,625），直接运行通过，10 行都是现在 usable、配到所写的 gid。usable 和推算相同。脚本 36a2b040。
- D 完成：stage3_composer_master_r3.py 改了 EXPECTED_USABLE_ROWS（26,877、1,276、127,208）、PREVIOUS_R3_MASTER（archive/review_r6_pre/composer_master.csv，0940acdb）、PREVIOUS_REVIEW（archive/review_r6_pre/stage1_r3_review.csv，76042586）；消失人数不再写死，改成检查"这一版人数 = 8,295 - 消失的人数"，并检查这一轮 reject 配到的作曲家在不在总表里和还有没有别的 usable key 一致；保留的作曲家改成列出剩下的 key 和 method。结果：7 位都没有别的 IMSLP、MAESTRO、复现表 usable key，全部消失；保留 0 位；8,288 = 8,295 - 7；其余作曲家和上一版逐列相同。上溯到国家 87（city_to_country 76、subdivision_to_country 11）、Europe 留空 5、historical_state 44，都和上一版相同。脚本 54a06c2d；composer_master.csv acaf0568、composer_master_report.md 9595cdd6、composer_not_in_master.csv 428ffa5f。（第一次运行时 4.2 节会多出一张空表头，改成没有保留的作曲家时不出表，重跑一次，数字不变。）
- E 完成：bias_nationality_comparison_r3.py 改了新总表指纹（acaf0568）、EXPECTED_NEW_USABLE（3,066、44、8,112、1,625）、EXPECTED_NEW_NAT_DEN（取自新总表报告第 6 节：2,830、44、7,454），上一版报告换成 archive/review_r6_pre/nationality_comparison_r3.md（c36297d3）。新加检查：每个来源有国籍的人数 = 上一版减这一轮 reject 里 MB 那位在上一版总表有国籍的 key 数（IMSLP 3、MAESTRO 0、复现表 5、人工核对表 0）。重跑通过：人工核对表 1,557、1,329、130 和分类表不变，第 1、4 节、第 6.1 到 6.5 节、附录 A、B 和上一版逐字相同，MAESTRO 不变。脚本 2cb75fbd，报告 ae9da0e7。
- F 完成：bias_era_comparison.py 改了新总表指纹（acaf0568）和 EXPECTED_USABLE（3,066、44、8,112、1,625）。先写到 scratchpad 试跑，第 2 节和第 7 节和推算逐格比较全部相同（IMSLP 1700-1749 100 → 99、1750-1799 264 → 263、1850-1899 1,468 → 1,467、合计 2,903 → 2,900；复现表 523 → 520、679 → 677、2,870 → 2,869、368 → 367、合计 7,337 → 7,330；第 7 节 IMSLP 1,031 → 1,030、1,384 → 1,382，复现表 1,758 → 1,757、3,582 → 3,578、2,559 → 2,557），第 1、2 节的 MAESTRO 和人工核对表两列不变，然后正式运行（和试跑只差运行时间一行）。第 7 节每组作曲家数仍和阶段 1b 相同（脚本断言）。脚本 2e20a47d，报告 81199dc0。
- G 完成：在 scratchpad 写了只读重算脚本（导入 bias_wikidata_probe.py、bias_wikidata_birthcheck.py 的函数，计数逻辑照抄，不联网，不写文件；两个脚本和它们的报告都没动）。试探 D 步四类（key）：IMSLP 2,250、580、1,028、6,627；复现表 5,233、2,221、2,837、17,095；IMSLP 按行 22,879、2,832、5,803、22,311。出生年核对 C 步：能比较的 IMSLP 2,430（相同 2,365、1 到 2 年 41、3 到 10 年 20、10 年以上 4），复现表 5,973（5,704、122、122、25），和推算相同。
- H 完成：最终版 14 个文件复制到 archive/frozen_2026-11-21/，逐个 cmp 一致。CLAUDE.md（改之前的版本在 archive/review_r6_pre/）第 0 节改成新指纹（括号里是 2026-11-20 冻结时的旧值）和新数字，写明这一轮的来历；"Wikidata 试探"小节原来的数字保留并注明是这一轮之前的口径，另加 G 的新数；第 4 节复核修正表、4 个脚本、新总表、国籍对比、年代对比各条补上这一轮的改动和新指纹，备份清单加 archive/wikidata_probe_pre/、archive/review_r6_pre/、archive/frozen_2026-11-21/，archive/frozen_2026-11-20/ 注明已被取代、保留不动；第 11 节 r3 条目改成重新冻结。
- I 完成：archive/frozen_2026-11-21/ 的 14 个文件和原文件再次逐个 cmp，全部一致。没有授权改的文件（5 个试探文件、出生年核对脚本和报告、bias_unverified_sample.py、bias_era_year_mismatch.py、bias_risky_matches.py）指纹不变；旧冻结目录仍是 14 个文件。停下等用户确认。

## 2026-11-21：重算脚本放进项目；查 MB dump 日期和 IMSLP 抓取日期（用途 A，只读，不联网）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节的前 8 位逐个相同，也和 archive/frozen_2026-11-21/ 里的副本逐个相同。完整值存在 scratchpad 的 sha_A.txt。
- B 完成：scratchpad 的 recount_wikidata_r6.py 还在，复制成项目根目录的 bias_wikidata_recount.py。只改了两处：sys.path 那一行从写死的项目路径改成脚本所在目录；文档字符串加一句来历。计数逻辑一行没动（diff 只有这两处；换行保持原来的 LF）。跑一次，结果和上一轮 G 相同：补充组 IMSLP 1,028、复现表 2,837；四类 IMSLP 2,250、580、1,028、6,627，复现表 5,233、2,221、2,837、17,095；IMSLP 按行 22,879、2,832、5,803、22,311；至少一边有国籍 3,858、10,291；出生年能比较的 IMSLP 2,430（相同 2,365、41、20、4），复现表 5,973（5,704、122、122、25）；按 method 的各行也相同。脚本只打印，不写文件，不联网。SHA-256 前 8 位 f72fcc4b。
- C 进行中：CLAUDE.md、README.md、reorg_progress.md 里没有记 dump 的下载或导入日期（grep dump、replication、导入、下载、mbdump）。musicbrainz-docker/ 只读看了文件时间和 git log（--no-optional-locks），没有运行任何 docker 命令。
- C 完成：只读查询（scratchpad 的 mb_dump_date.py；只 SELECT，会话设为 readonly，DB_CONFIG 从 stage1_composer_alignment.py 导入，连接已 close）。musicbrainz.replication_control 一行：id 1、current_schema_sequence 31、current_replication_sequence 190240、last_replication_date 2026-11-04 00:22:23.592249+00。各表 last_updated 的最大值都在 2026-11-04 00:16 到 00:22 UTC 之间（artist 00:21:40）；artist 每天约 1,500 到 1,800 行有更新，2026-11-04 只有 15 行；statistics.statistic 的 date_collected 最大 2026-11-04；musicbrainz.edit 0 行；dbmirror2 的两张 pending 表和 dbmirror_pending 都是 0 行。musicbrainz-docker/ 的 git log 最新提交 7536deb（2026-09-21，Upgrade Server to v-2026-09-21.0），大部分文件修改时间 2026-11-06 17:34，docker-compose.yml 2026-11-06 20:24（加了 5432 端口映射）。
- D 完成：raw/imslp_piano_solo.csv 修改时间 2026-10-14 18:08:21 +1300（创建时间 2026-11-09 18:05:51，是复制进项目的时间）；with_year 修改时间 2026-10-14 18:26:06。外部 IMSLP 项目（只读，没有运行任何脚本）：imslp_piano_solo.csv 修改 2026-10-14 18:08:21、创建 2026-10-14 10:30:20；imslp_piano_solo_with_year.csv 修改 18:26:06、创建 18:26:05；imslp_crawler.py 修改 17:18:54、创建 13:20:23；__pycache__/imslp_crawler.cpython-313.pyc 17:18:56。文件夹里没有日志文件：imslp_crawler.py 的 logging.basicConfig 没有 filename，日志只打到终端；没有 .git（git rev-parse 报 not a git repository），所以没有 git log。CSV 本身四列，不含日期。
- CLAUDE.md：改之前的版本复制到 archive/dates_docs_pre/（cmp 一致）。改了 6 处：第 0 节"Wikidata 试探"两处写上重算脚本 bias_wikidata_recount.py（f72fcc4b）；第 4 节脚本清单加这个脚本一条；备份清单加 archive/dates_docs_pre/；第 5 节 A 的来历加抓取日期（已核对的文件时间和推测分开写）；第 6 节开头加本地库的数据时间（replication_control 等，已核对和推测分开写）。
- E 完成：14 个冻结文件的 SHA-256 和 A 逐个相同（全长比较），和 archive/frozen_2026-11-21/ 的副本逐个 cmp 一致。bias_wikidata_probe.py ac8d2847、bias_wikidata_birthcheck.py 4d9613bd、main.json e8f72d8c 不变。停下等用户确认。

## 2026-11-21：试探 IMSLP 自己的国籍分类（用途 A，只读、只数、只抽查；联网访问 IMSLP 的 MediaWiki API，用户已同意）

- A 完成：14 个冻结文件的 SHA-256 和上一个任务 A、E 的全长值逐个相同（和 CLAUDE.md 第 0 节的前 8 位一致）。
- 新脚本 bias_imslp_nationality_probe.py 写好（入口和 imslp_crawler.py 相同，只读参考了它的翻页办法；User-Agent 只写通用的研究用途；请求间隔 1.5 秒；不是 JSON 立刻停，连续两次出错停）。开始联网取数据。
- B 完成：联网 2026-11-21 09:25:54 到 09:34:58 UTC，请求 227 次（categorymembers 224、categoryinfo 3），失败 0，没有收到非 JSON。国籍分类 130 个（不含未分类），人 46,816 人次、42,715 个不同的；未分类 11,250 个。IMSLP 的 API 从不返回 continue，翻页全部用 imslp_crawler.py 的 sortkey 办法（92 次）。categoryinfo 核对：130 个国籍分类全部一致，未分类 categoryinfo 写 11,252、取到 11,250，差 2，原因没查清，写进报告，没有停。原始响应存在 out/bias_chapter/imslp_nationality_probe/（responses.json a3f498a6、meta.json 58a84449）。
- C 完成：分母 10,485、27,386。有至少一个国籍分类 IMSLP 8,300、复现表 21,554；未分类 2,096、5,549；两边都在 1、2；两边都不在 90、285；多个国籍分类 1,044、2,464；NFC 后才对上的 0、0。
- D 完成：8 格加起来等于分母（脚本断言）。三边至少一边：IMSLP 8,372（79.85%），复现表 21,907（79.99%），IMSLP 按行 49,951/53,825（92.80%）。
- E 完成：两组前 25 和交叉表（MB 前 12 乘 IMSLP 前 12，IMSLP 和复现表各一张）。
- F 完成：只有 IMSLP 国籍分类的组 IMSLP 4,514、复现表 11,616；种子 20261123 各抽 30 个，样本表 out/bias_chapter/imslp_nationality_probe_sample.md（259485c9）。
- G 完成：报告 out/bias_chapter/imslp_nationality_probe.md（6063aada），脚本 bias_imslp_nationality_probe.py（bc4f8c6d）。CLAUDE.md 备份到 archive/imslp_nat_probe_pre/（cmp 一致），第 0 节加小节"IMSLP 国籍分类试探（2026-11-21）"，备份清单加一条。14 个冻结文件运行开始、结束（脚本断言）和最后在 shell 里全长比较都和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致。停下等用户确认。

## 2026-11-22：IMSLP 试探第二步：时期分类、四个名单的 IMSLP 国籍分类完整分布、准确度抽样证据（用途 A，只读；联网访问 IMSLP API 和一次 Wikidata 小查询，用户已同意）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同；国籍试探 5 个文件 bias_imslp_nationality_probe.py bc4f8c6d、imslp_nationality_probe.md 6063aada、imslp_nationality_probe_sample.md 259485c9、responses.json a3f498a6、meta.json 58a84449，和给的相同；另 wikidata_probe/main.json e8f72d8c、bias_wikidata_recount.py f72fcc4b 也相同。
- 新脚本 bias_imslp_nationality_full.py 写好：导入国籍试探的 Fetcher（只把中途停下时的存盘位置改到新目录 out/bias_chapter/imslp_period_probe/）；抽样在联网之前用已存盘的数据算好；开始联网取时期分类和 60 个作曲家页原文。
- B 完成：联网 2026-11-22 04:30:14 到 04:35:00 UTC，请求 116 次（分类成员 113、categoryinfo 1、作曲家页原文 2），失败 0，没有收到非 JSON。Category:People by time period 正好 8 个子分类，人数和 categoryinfo 全部一致：Ancient 50、Medieval 247、Renaissance 2,087、Baroque 3,195、Classical 3,606、Romantic 21,251、Early 20th century 13,587、Modern 9,171。存盘在 out/bias_chapter/imslp_period_probe/（responses.json 73c5f137、meta.json 0ae1001b）。国籍试探的旧目录没有多出文件。
- C 完成：GiantMIDI 作者作曲家表（分母 2,783）逐字对 IMSLP key 对上 2,676；第 1 步没对上、配上 MB 的 38 个经 MB 作曲家的 IMSLP 链接（link_type IMSLP，artist→url，id 754，按名字查到唯一）对上 33、没有分类页链接 5、多个 0；对上的 key 里不在已取分类成员里的 8 个；没配上 MB 的 69 个接不上；合计还剩 74 个。MAESTRO 44 个全部经 MB 作曲家的 IMSLP 链接对上。数据库只读，连接已 close。
- D 完成：有至少一个 IMSLP 国籍分类：IMSLP 钢琴曲表 8,300/10,485、GiantMIDI 候选表 21,554/27,386、GiantMIDI 作者作曲家表 2,489/2,783、MAESTRO 44/44；有多个分类 1,044、2,464、416、13。按 (b) 的合计等于有分类的人数（脚本断言）。
- E 完成：只有 IMSLP 国籍分类的组：IMSLP 钢琴曲表 4,514（1945 年以前 3,636、只有 Modern 871、没有时期 7），GiantMIDI 候选表 11,616（9,694、1,904、18）。带 Brazilian people 的 882、1,095 人，全部有时期分类。
- F 完成：样本 1（三个都有的 2,234 人里抽 30）、样本 2（只有 IMSLP 国籍分类的 4,514 人里抽 30），random.Random(20261124)。60 个作曲家页原文全部取到；页面里没有 Miscellaneous 字段，用 Extra Information 代替（写明了）。第一次运行摘取字段名猜错（生年只摘到 2 个），看了原文后改成 Born Year/Month/Day 等，读存盘重跑，没有再联网。Wikidata 小查询一次成功（30 行）。证据表 out/bias_chapter/nationality_accuracy_sample.md（0c46cc6b），判断栏空白。
- G 完成：报告 out/bias_chapter/imslp_nationality_full.md（fb65ef95），脚本 bias_imslp_nationality_full.py（d7a106e1）。CLAUDE.md 备份到 archive/imslp_full_pre/（cmp 一致）；第 0 节加小节"IMSLP 试探第二步"，第 5 节命名规则加简称说明，备份清单加一条。14 个冻结文件和 7 个试探及存盘文件最后全长比较和 A 相同，冻结副本逐个 cmp 一致。停下等用户确认。

## 2026-11-22：判断表写进 validation/；GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布（用途 A，只读，不联网）

- A 完成：14 个冻结文件的 SHA-256 和上一轮全长相同；上一轮 4 个文件 bias_imslp_nationality_full.py d7a106e1、imslp_nationality_full.md fb65ef95、nationality_accuracy_sample.md 0c46cc6b、imslp_period_probe/responses.json 73c5f137，和给的相同。
- B：开工时 validation/nationality_accuracy_judgments.csv 已经存在（修改时间 2026-11-22 18:06:41，不是这次会话里 Claude 写的），SHA-256 前 8 位正好是 9629124e，所以没有重写，也没有改动。回读检查：UTF-8 无 BOM、LF、最后一行后有换行；表头 8 列，60 行数据，每行 8 列；样本号、样本、key 和 out/bias_chapter/nationality_accuracy_sample.md 第 2 节逐行一致。统计：样本 1 MB 国籍判断 符合 30；Wikidata 公民身份判断 符合 27、标准不同 2、判断不了 1；IMSLP 国籍分类判断 符合 30；证据强弱 强 30。样本 2 MB、Wikidata 都是 无 30；IMSLP 国籍分类判断 符合 27、判断不了 2、标准不同 1；证据强弱 强 21、弱 7、空 2。
- C、D 完成：新脚本 bias_imslp_nationality_2022.py（b5d27e56），报告 out/bias_chapter/imslp_nationality_2022.md（deb35b66）。GiantMIDI 作者候选表（2022）用项目里 composer_map_giantmidi_authors2022.csv 的 key（18,067，去掉 35 个非人名后 18,032），逐字对 IMSLP key；有至少一个 IMSLP 国籍分类 14,836（82.28%）。GiantMIDI 作者作曲家表和 MAESTRO 按上一轮的办法重算，计数和上一轮相同（2,489：逐字 2,464、经链接 25；44）。数据库只读，连接已 close。六个拉美分类都在 130 个 IMSLP 国籍分类里。Brazilian people 重叠：复现表 1,095 人里 188 在作者候选表（2022）、907 不在（其中 854 带 1945 年以前时期分类）；作者候选表（2022）190 人里 33 在 GiantMIDI 作者作曲家表；IMSLP 钢琴曲表 882 人里 88 在作者候选表（2022）。
- E 完成：CLAUDE.md 备份到 archive/imslp_2022_pre/（cmp 一致）；第 0 节加小节"准确度判断表和 GiantMIDI 作者候选表（2022）的 IMSLP 国籍分类分布"（含判断表的判断人和口径），第 4 节 validation/ 清单加判断表一条，备份清单加一条。14 个冻结文件和上一轮 4 个文件最后全长比较和 A 相同，冻结副本逐个 cmp 一致；判断表仍是 9629124e。停下等用户确认。

## 2026-11-22：核实"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的"：取 IMSLP 作曲家页的创建时间（用途 A，试探；联网访问 IMSLP API，用户已同意）

- A 完成：14 个冻结文件的 SHA-256 和上一轮全长相同；上一轮 2 个文件 bias_imslp_nationality_2022.py b5d27e56、imslp_nationality_2022.md deb35b66，和给的相同。
- 新脚本 bias_imslp_page_dates.py 写好（导入国籍试探的 Fetcher，只把中途停下时的存盘位置改到新目录 out/bias_chapter/imslp_page_dates/；抽样在联网之前算好）。开始运行（B 不联网，C 联网 80 次）。
- B 完成（不联网）：复现表 27,386 位里 10,893 位（39.78%）不在作者候选表（2022）里（逐字对 key）；有 IMSLP 国籍分类的 21,554 位里 7,826 位（36.31%），没有的 5,832 位里 3,067 位（52.59%）。人数最多的 15 个 IMSLP 国籍分类里，不在 2022 表的比例 Brazilian people 82.83% 最高。
- C 完成：联网 2026-11-22 05:50:03 到 05:53:06 UTC，请求 80 次，失败 0，没有收到非 JSON；80 页都取到，没有"不存在"。新增组 907、对照组 188 和上一轮相同（脚本断言）；random.Random(20261125) 各抽 40。存盘 out/bias_chapter/imslp_page_dates/（responses.json 39064d04、meta.json 4c9f9c4c）。
- D 完成：阈值日以前创建：新增组 36/40、对照组 40/40；以后：4、0。新增组 2020-04-11 到 2023-02-24，对照组 2009-03-28 到 2020-01-26，两组范围不重叠。看到结果后在报告里加了一节"两组创建时间的范围"（最早、中位、最晚），读存盘重跑一次，没有再联网。
- E 完成：报告 out/bias_chapter/imslp_page_dates.md（6d809fc4），脚本 bias_imslp_page_dates.py（9f9fc13e）。CLAUDE.md 备份到 archive/imslp_page_dates_pre/（cmp 一致），第 0 节加小节"IMSLP 作曲家页的创建时间"，备份清单加一条。14 个冻结文件和上一轮 2 个文件最后全长比较和 A 相同，冻结副本逐个 cmp 一致。停下等用户确认。

## 2026-11-22：无国籍组的其他国籍来源试探（用途 A，试探；联网访问 IMSLP、lobid-gnd、VIAF、Wikidata，用户已同意，最多 500 次）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同；上一轮 2 个文件 bias_imslp_page_dates.py 9f9fc13e、imslp_page_dates.md 6d809fc4，和给的相同；另外存盘的 imslp_nationality_probe/responses.json a3f498a6、imslp_period_probe/responses.json 73c5f137、wikidata_probe/main.json e8f72d8c 也相同（新脚本 bias_authority_probe.py 开头断言）。
- B 完成（不联网）：IMSLP 钢琴曲表 10,485 个 key 里三个国籍来源至少一个有的 8,372（和 bias_imslp_nationality_full.py 相同，脚本断言），无国籍组 2,113 个（3,874 行；配上 MB 的 34，在 IMSLP 未分类里的 2,039）。random.Random(20261126) 抽 50。
- 试请求（每个来源 1 次，第 1 个样本 Adams, C. C.）：IMSLP、lobid-gnd、Wikidata 格式对。VIAF 检索返回 JSON（键带会变的命名空间前缀，按看到的结构改了解析）；VIAF 完整记录 https://viaf.org/viaf/<编号>/viaf.json 两次 HTTP 404（"no Route matched"；取数函数照前几轮出错重发一次），按"连续两次出错"停掉 VIAF，只有第 1 人的检索结果。
- C、D 完成：2026-11-22 07:00:42 到 07:07:24 UTC，一共 124 次（上限 500）。IMSLP 50 次、lobid-gnd 50 次，都做完，失败 0。Wikidata 第 21 次请求（第 16 人 Giers, Jean Joseph 的搜索）HTTP 429，停掉；只查了 15 人，P27 英文标签没取。存盘 out/bias_chapter/authority_probe/（每个来源一个 .json、一个 _meta.json）。
- E 完成：报告 out/bias_chapter/authority_probe.md（7ce6e0c1），脚本 bias_authority_probe.py（626412dc）。看了第一版报告后改了 4 处写法（表格竖线重复转义、Wikidata 只查了几人、P27 没标签时只写 QID、停掉原因压成一行并列出出错的请求网址），每次都读存盘重跑，总请求数一直是 124，没有再联网。50 人：IMSLP 页写了生卒 17、有外部规范档链接 18（viaf.org 17）；lobid-gnd 有候选 27、带 geographicAreaCode 26；VIAF 1 人；Wikidata 15 人里有 Q5 候选 5、带 P27 4。没有判断候选是不是同一个人。
- F 完成：CLAUDE.md 备份到 archive/authority_probe_pre/（cmp 一致）；第 1 节"会议论文"改"会议报告"（全文只有这 1 处）；第 0 节创建时间小节末尾加 arXiv 2010.07061 那句（用存盘核对：新增组严格早于 2020-10-11 的 21 人，另 2 人当天）；第 0 节加小节"无国籍组的其他国籍来源试探"；备份清单加一条。14 个冻结文件最后全长比较和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致；上一轮 2 个文件也相同。停下等用户确认。

## 2026-11-22：跟着 IMSLP 作曲家页自己挂的规范档链接取记录（用途 A，试探；联网访问 VIAF、id.loc.gov、Wikidata 查询服务、RISM Online，用户已同意，最多 60 次）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同（076255a0、9156533d、f7c38c42、2506ccd9、acaf0568、9595cdd6、428ffa5f、ae9da0e7、81199dc0、72a9d82d、36a2b040、54a06c2d、2cb75fbd、2e20a47d）；上一轮 3 个文件 bias_authority_probe.py 626412dc、authority_probe.md 7ce6e0c1、authority_probe/imslp.json 8dd7bb76，和给的相同。
- B 完成（不联网，读 imslp.json，用上一轮的 parse_imslp）：链接组 18 人，VIAF 17、id.loc.gov 5、RISM 5、ISNI 1，和预期相同；VIAF 编号 18 个（Strobl, Heinrich 两个）。
- C 前查说明：用户给的 https://oclc.org/developer/api/oclc-apis/viaf/authority-cluster.en.html 和 www.oclc.org 下同一路径都是 HTTP 404（网页抓取工具 2 次、curl 1 次）。从上级页 https://www.oclc.org/developer/api/oclc-apis/viaf.en.html 找到 https://developer.api.oclc.org/viaf-api，它读的接口说明文件是 https://developer.api.oclc.org/docs/viaf/openapi-external-prod.yaml（VIAF API 1.22.1）：GET https://viaf.org/viaf/{id}，Accept 请求头必填（application/json 等），security 里有空项（匿名可用）。这几次只取说明文档，不算四个数据来源的请求。定下 VIAF 3 种写法：A 这个地址加 Accept: application/json；B 末尾加斜杠；C 改用 application/ld+json。
- 试请求：VIAF 写法 A 第 1 次就是 JSON（B、C 没有发）；id.loc.gov https://id.loc.gov/authorities/names/<编号>.json 返回 JSON-LD；RISM Online https://rism.online/people/<编号>（Accept: application/ld+json）返回 JSON-LD。都是 200。
- C、D、E、F 取数完成：2026-11-22 10:13:29 到 10:15:02 UTC，一共 29 次（上限 60）：VIAF 18（每个编号 1 次）、id.loc.gov 5、RISM Online 5、Wikidata 查询服务 1（SPARQL，只按 P214 和 VIAF 里的 WKP QID 查），全部 HTTP 200，没有停掉的来源。存盘 out/bias_chapter/authority_links/（每个来源一个 .json、一个 _meta.json）。
- 解析时发现 VIAF 18 条里 4 条是已废弃记录（abandoned_viaf_record）：2 条跳转（Judex 的 267152742937827732081 → 177174410877108501596，不在 IMSLP 页上，没有取；Strobl 的 288350401 → 302871482，即同页另一个编号，已取到），2 条 scavenged（Killian、Liehmann，里面是废弃前的旧聚类内容，照列，汇总里不算"取到"）。没有为此多发请求。
- G 完成：报告 out/bias_chapter/authority_links.md（9f6c9dc5），脚本 bias_authority_links.py（c9133953）；存盘 viaf.json 9ad29ffc、loc.json 086c2bf0、rism.json 5d138252、wikidata.json aa5b243e。看第一版报告后改了 2 处（废弃记录的两种结构、MARC 对应关系的措辞），每次都读存盘重跑，总请求数一直是 29，没有再联网。取到记录：VIAF 14/17 人（带 nationalityOfEntity 6，其中只有 XX 的 1）、id.loc.gov 5/5（国家或地点字段 0）、Wikidata 2 个条目（P27 0）、RISM 5/5（地点字段 1）；18 人里至少一个来源带国籍或国家字段 6 人（不算只有 XX 的 5，算上 RISM 地点 7）。没有判断是不是同一个人。
- H 完成：CLAUDE.md 备份到 archive/authority_links_pre/（cmp 一致）；第 0 节加小节"跟着 IMSLP 作曲家页自己挂的规范档链接取记录"，第 4 节备份清单加一条。14 个冻结文件最后全长比较和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致（14/14）；上一轮 3 个文件也和 A 相同。停下等用户确认。

## 2026-11-23：报告用表索引 out/bias_chapter/presentation_index.md（用途 A，只读，不联网，只新建这一个文件）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同。
- B 完成：候选文件全部存在。CLAUDE.md 记过指纹的全部对上（authority_links.md 9f6c9dc5、authority_probe.md 7ce6e0c1、imslp_nationality_2022.md deb35b66、imslp_nationality_full.md fb65ef95、imslp_nationality_probe.md 6063aada、imslp_nationality_probe_sample.md 259485c9、imslp_page_dates.md 6d809fc4、nationality_accuracy_sample.md 0c46cc6b、risky_matches.md 2314046b、unverified_matches_sample.md 12ab57bc、wikidata_birthcheck.md 1f3521da、wikidata_probe.md 6e1d9e7f、wikidata_probe_sample.md b7984e31、validation/nationality_accuracy_judgments.csv 9629124e，以及冻结的 10 个数据文件）。CLAUDE.md、README.md、reorg_progress.md 都没记过指纹、没法比对的 7 个：data_provenance.md 18a45014、era_year_mismatch.md bc9a12b3、giantmidi_corpus.md 8f7d0737、unmatched_audit.md a3b55c95、unmatched_check.md be1a2980、validation/unmatched_audit_judgments.csv c0ecf5a2、out/stage1_composer/stage1_r3_report.md bb2f5417（这次第一次记）。
- C 完成：写 out/bias_chapter/presentation_index.md（af37d9cc，Claude 手写，没有脚本）：六组 36 个不同的相对路径链接逐条检查都指向存在的文件；没有绝对路径，没有破折号。数字照报告原文抄，注明出处；总表里 GiantMIDI 作者作曲家表和 MAESTRO 的"加上 Wikidata 公民身份后"和"三个国籍来源至少一个有"写"没算过"，MB 出生年覆盖率和 GiantMIDI 作者作曲家表的 MB 配上率写"报告没写百分比"，没有补算。
- D 完成：CLAUDE.md 备份到 archive/presentation_index_pre/（cmp 一致）；第 0 节末尾加一行记索引文件和指纹，第 4 节备份清单加一条。14 个冻结文件最后全长比较和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致（14/14）。停下等用户确认。

## 2026-11-23：记录用户对试探结果进不进会议报告的决定（用途 A，只改 CLAUDE.md 和 presentation_index.md 的状态说明，不联网）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同（076255a0、9156533d、f7c38c42、2506ccd9、acaf0568、9595cdd6、428ffa5f、ae9da0e7、81199dc0、72a9d82d、36a2b040、54a06c2d、2cb75fbd、2e20a47d）。CLAUDE.md（80aa427e）备份到 archive/report_status_pre/（cmp 一致）。
- B 完成：CLAUDE.md 第 0 节 6 处状态说明改了（IMSLP 国籍分类试探、IMSLP 试探第二步、准确度判断表和作者候选表（2022）、IMSLP 作曲家页的创建时间这 4 个小节改成"可以用进会议报告……"；第二步和 2022 那两个小节同时含有不在决定清单里的 nationality_accuracy_sample.md 和 validation/nationality_accuracy_judgments.csv，括号里写明它们仍是"数字暂时不进论文"；无国籍组试探和规范档链接两个小节改成"数字不进会议报告，报告里只用一句话说明"）。第 5 节命名规则列表加一条措辞规则（作曲家页、作品页，不说乐谱）。和备份 diff 只有这 7 处。CLAUDE.md 里别处没有"暂时不进"的字样。
- C 完成：out/bias_chapter/presentation_index.md 改 8 处：总表下"试探数字"说明；imslp_nationality_probe.md、imslp_nationality_full.md、imslp_nationality_2022.md、imslp_page_dates.md 的状态（可以用进会议报告，须标明 IMSLP 国籍分类或 IMSLP 时期分类，不和 MB 国籍合并）；authority_probe.md、authority_links.md 的状态（数字不进会议报告，只用一句话说明）；"等用户确认或决定的事"第 3 条改成"已决定（2026-11-23）"并写明决定内容。"试探数字"说明里记了一个没定的问题："三个国籍来源至少一个有"那一行算不算和 MB 国籍合并。链接逐条检查都存在，没有破折号。新指纹 ad9d1477（改之前 af37d9cc，副本在 scratchpad）。CLAUDE.md 第 0 节"报告用表索引"那一行的指纹跟着改。
- D 完成：14 个冻结文件最后全长比较和 A 完全相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致（14/14）。CLAUDE.md 和备份 diff 一共 8 处（第 0 节 6 处状态、"报告用表索引"一行的指纹、第 5 节一条措辞规则）；按"别的不动"，这次没有在第 4 节备份清单里加 archive/report_status_pre/。停下等用户确认。

## 2026-11-23：盘点 MAPS（用途 A，只读，不联网，不解压，不复制、不移动、不改 MAPS 文件夹，不运行里面的程序）

- A 完成：14 个冻结文件的 SHA-256 和 CLAUDE.md 第 0 节相同（076255a0、9156533d、f7c38c42、2506ccd9、acaf0568、9595cdd6、428ffa5f、ae9da0e7、81199dc0、72a9d82d、36a2b040、54a06c2d、2cb75fbd、2e20a47d）。out/corpora/ 和 corpora_maps_inventory.py 开工前都不存在。
- B 完成：MAPS 文件夹（D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\MAPS）没有子文件夹，19 个文件：18 个 .zip（9 种录音条件各 _1、_2 两个）和 MAPS_doc.pdf（572,527 字节）。

## 2026-11-23：加入三个新语料库 SMD、MAPS（MUS 子集）、PBSCR（用途 A，只读，不联网）

- 之前停下的 MAPS 盘点：用户要求删掉了 out/corpora/、corpora_maps_inventory.py 和 archive/permissions_pre/，上面"盘点 MAPS"一节的 A、B 两条只是当时的记录。
- A 完成：14 个冻结文件和 CLAUDE.md 第 0 节相同。三个原始文件各找到一个：raw/SMD_files.csv 86aba93c、raw/maps_mus_pieces.csv 7dd0d6a8、raw/PBSCR_all_metadata.json cc32a24d。
- B 到 E 完成：脚本 bias_new_corpora.py（8f151532），报告 out/bias_chapter/new_corpora.md（5465ee2b），out/bias_chapter/new_corpora/ 下 3 个 CSV。实际数和参考数相同（SMD 50 行；MAPS 270 行、piece_code 160、piano_code 9；PBSCR 3,729 个 key、17,785 首）。raw/ 里没有 PBSCR 标签文件，也没有 MAPS 说明文件。SMD 11 人、MAPS 18 人（不含待核对前缀 bk、br）、PBSCR 3,726 人（去掉 3 个非人名），MB 对照全部待核对。
- E、F、G 完成：presentation_index.md 加"新语料库"一节，并按用户两个决定改 5 处（新指纹 d3cb65e1，之前 ad9d1477）；链接逐条检查都存在。CLAUDE.md 备份到 archive/new_corpora_pre/（cmp 一致），第 0 节两处括号改成决定 1，"报告用表索引"一行的指纹更新，加小节"三个新语料库"。
- 最后：14 个冻结文件全长比较和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致（14/14）；三个原始文件指纹不变。停下等用户确认。

## 2026-11-24：新语料库第二步（用途 A；MAPS 前缀核实、PBSCR 100 位名单；可能联网 GitHub 最多 5 次、piano-midi.de 最多 10 次，用户已同意）

- A 完成：14 个冻结文件和 CLAUDE.md 第 0 节相同；上一轮 bias_new_corpora.py 8f151532、out/bias_chapter/new_corpora.md 5465ee2b，和给的相同。
- B1 完成：在内存里读了 bk、br 开头的 21 个 MUS .mid（zipfile，没有解压到硬盘），meta 事件只有 0x51（tempo）和 0x2F（轨道结束），没有任何文字事件（曲名、作曲家、版权、轨道名都没有）；chpn-p14 也一样，所以 MAPS 的 MIDI 本来就不带文字。
- B2：piano-midi.de 第 1 次请求（http://www.piano-midi.de/midicoll.htm）返回 HTTP 418、空内容，判为拒绝自动请求，停掉，不换写法再试；bk、br 维持待核对。存盘 out/bias_chapter/new_corpora_step2/net/pmd_responses.json。
- D 完成：GitHub 3 次请求（commits/HEAD、git/trees 递归、raw 原文件），全部 200。仓库 HMC-MIR/PBSCR 提交 16fbe00f530e3651eee4c8779ef271d5f55f20f0（2024-09-12T21:37:10Z）；100_class_list.txt 在仓库根目录，1,931 字节，git blob 03b31838 和树里的相同；原样存到 raw/pbscr/100_class_list.txt，SHA-256 600c61ff（全长 600c61ffbdf7fee0c86e16209f04cc950c2ab42885be57af516d622e5e923d2b），100 行。树里 Metadata/all_metadata.json 也是 18,470,528 字节（和 raw/PBSCR_all_metadata.json 大小相同，没有下载比对）。存盘 out/bias_chapter/new_corpora_step2/net/gh_responses.json。
- B4 完成：.txt 音符表在内存里比较，chpn-p11 和 chpn-p11-format0、chpn-e01 和 chpn_op10_e01 判为同一首（音符数、音高多重集合相同，至少一组音高序列全同）；没有删行。
- C、E、F 完成：脚本 bias_new_corpora_step2.py（fe17dcb0），报告 out/bias_chapter/new_corpora_step2.md（2d4ef46a），CSV maps_midi_check.csv 4fc91d85、pbscr_layers.csv 775e80e4。MAPS 去重后 18 人、150 首、249 行。PBSCR 100 位全部原样对上 key；Haydn 在 9 位不在 100 位。presentation_index.md 在"新语料库"加链接（098288bc）。CLAUDE.md 备份到 archive/new_corpora_step2_pre/（cmp 一致），第 0 节加小节、索引那一行指纹更新。联网：GitHub 3 次、piano-midi.de 1 次。
- 最后：14 个冻结文件全长和 A 相同，和 archive/frozen_2026-11-21/ 逐个 cmp 一致（14/14）；上一轮 2 个文件不变。停下等用户确认。

## 2026-11-24：收尾整理第一步，只盘点（用途 A；只读，只写 out/cleanup_inventory_2026-11-24.md 和本文件）

- A 完成：14 个冻结文件的当前文件和 archive/frozen_2026-11-21/ 里的快照各算一遍，28 个指纹都和 CLAUDE.md 第 0 节相同。
- B 到 F 完成：盘点报告 out/cleanup_inventory_2026-11-24.md（9e30e7b5），由 scratchpad 里的一次性脚本生成，脚本没放进项目。B：162 个文件（不含 raw/、archive/、.git/；__pycache__ 30 个 1.5 MB、musicbrainz-docker 106 个 46.2 MB 只报总大小），建议移 12 个（1.7 MB），已被取代但还被在用脚本提到、不建议移 17 个。C：archive/ 228.8 MB，E 盘剩余 11.5 GB。D：CLAUDE.md 可整段移走的历史段落 12 处、18,267 字节，移完约 171.6 KB；创建时间小节有 arXiv 2020-10-11 上限。E：密码和用户名相同、是常见单词，按"同一行有 password 字样"找到 16 个文件（archive 9、musicbrainz-docker 6、stage1_composer_alignment.py 1），另 13 个 .pyc；git 全部 9 个提交都含 10 个这样的文件。F：HEAD 是 097595c（2026-11-24 00:53，"z"），不是 b0d97c0；有远程 origin（GitHub），本地记录 origin/main 也在 097595c；没提交的只有这一轮写的 2 个文件；.gitignore 只有 musicbrainz-docker/；没有大于 50 MB 的未忽略文件。没有删除、移动、改名任何文件。

## 2026-11-24：收尾整理第二步，只读（用途 A；只追加本文件）

- A 完成：数据库容器 musicbrainz-docker-db-1 的端口映射 HostIp 为空、HostPort 5432（docker ps 显示 0.0.0.0:5432->5432/tcp、[::]:5432->5432/tcp），主机上 com.docker.backend.exe 在 0.0.0.0:5432 和 [::]:5432 监听，wslrelay.exe 在 [::1]:5432 监听。容器的 compose 标签只有 musicbrainz-docker/docker-compose.yml 一个文件；musicbrainz-docker/ 下没有 .env，环境里也没有 COMPOSE_* 变量。这个 docker-compose.yml 在本地被改过（git diff：db 服务加了 ports "5432:5432"，没写主机地址），compose/publishing-db-port.yml 没有用上。项目脚本的 DB_CONFIG 是 host localhost、port 5432（16 个脚本引用 DB_CONFIG，没有脚本自己另写连接参数）。Windows 防火墙三个配置文件都开着，现在的 WLAN 是 Public 网络，com.docker.backend.exe 有 Public 配置的入站允许规则。没有从别的机器测试能不能连上。没有显示密码，没有改任何配置。
- B 完成（只列不动）：CLAUDE.md 现在 195,024 字节（190.5 KB，按文件实际字节含 CRLF；上一轮盘点报告写的 189.4 KB 没算回车符）。建议整段移到 docs/history.md 的 13 段、35,871 字节，移完约 155 KB（加 13 行指向约再多 1 KB）；拿不准、建议拆开再移的 17 段、64,704 字节，都移的话约剩 92 KB。没有改任何文件。

## 2026-11-24：数据库端口改成只对本机开放（用途 A 收尾整理；只写本文件和 archive/docker_compose_pre_2026-11-24/）

- A 完成：数据库容器 musicbrainz-docker-db-1 挂的数据卷是 musicbrainz-docker_pgdata（挂到 /var/lib/postgresql）。只读查询 musicbrainz.artist 3,032,671 行；replication_control 190240、2026-11-04 00:22:23 UTC。运行中的容器只有 db、search、valkey（musicbrainz 容器没在运行，只有一个两周前退出的 musicbrainz-run 临时容器）；docker top 里没有 LoadReplicationChanges 或复制相关的 cron，db 里只有 PostgreSQL 自带的 logical replication launcher；pg_stat_activity 里没有复制相关的查询。compose 文件复制到 archive/docker_compose_pre_2026-11-24/docker-compose.yml（cmp 一致）。
- B 完成：musicbrainz-docker/docker-compose.yml 第 31 行 "5432:5432" 改成 "127.0.0.1:5432:5432"。和备份 diff 只有这一行；在 musicbrainz-docker/ 里 git diff（相对上游提交）显示的是 db 服务那两行 ports（本地早先加的，现在带 127.0.0.1），另有 .gitignore 一行是这一步之前就有的本地改动，没有动。
- C 完成：在 musicbrainz-docker/ 里运行 docker compose up -d db，只重建了 musicbrainz-docker-db-1（Recreate、Started）。Docker 提示有孤儿容器 musicbrainz-docker-musicbrainz-run-9c86981400ad（两周前退出），没有加 --remove-orphans，没有动它。没有运行 docker compose down。
- D 完成：容器名仍是 musicbrainz-docker-db-1（新建于 2026-11-24 03:50:12 UTC）；docker ps 显示 127.0.0.1:5432->5432/tcp，PortBindings 的 HostIp 是 127.0.0.1；主机上监听 5432 的只剩 127.0.0.1:5432（com.docker.backend.exe），原来的 0.0.0.0、[::] 和 wslrelay 的 [::1] 都没有了；数据卷仍是 musicbrainz-docker_pgdata；用项目的 DB_CONFIG（localhost:5432）第一次就连上，musicbrainz.artist 3,032,671 行，和 A 相同；search、valkey 两个容器仍是 Up 47 minutes。

## 2026-11-24：拆分 CLAUDE.md（用途 A 收尾整理；只改 CLAUDE.md，只新建 docs/history.md 和备份）

- A 完成：CLAUDE.md 复制到 archive/claude_md_pre_2026-11-24/CLAUDE.md（cmp 一致），SHA-256 055e17e3（全长见下一行检查），195,024 字节、1,064 行。docs/ 开工前不存在。
- D1 前的核对：raw/maps_mus_pieces.csv 里 bk 开头 5 首、15 行，br 开头 3 首、6 行，合计 8 首、21 行（共 270 行），和之前报告的相同。
- B、C、D 完成（一次性脚本在 scratchpad，没放进项目）：第一张表 13 段原样移到 docs/history.md，原位各留一行指向（archive/ 那一行点名 11 个被脚本读、不能动的备份）；第二张表 17 段原样移到 docs/history.md，原位写精简版，末尾写"原文见 docs/history.md 的'<节名>'"。D1 写进"新语料库第二步"一段（bk 5 首、br 3 首，共 8 首、21 行，和 A 后的核对相同）；D2 写在第 3 节第 6 条下面。
- E 完成：E1 备份里的非空行在新 CLAUDE.md 或历史文件里都找得到，按次数算缺 0 行；E2 17 段精简版里的数字和十六进制指纹都在对应原文里出现过，不在的 0 个；E3 14 个冻结文件加索引链到的文件共 40 个，当前指纹在备份里出现过的 32 个，新 CLAUDE.md 里都还在（缺 0 个）；E4 14 个冻结文件和第 0 节相同；E5 新 CLAUDE.md 142,806 字节（原 195,024），docs/history.md 104,523 字节。两个文件都没有破折号。

## 2026-11-24：改 CLAUDE.md 里 4 处过时内容，本地提交（用途 A 收尾整理；只改 CLAUDE.md，不推送）

- A 到 D 完成（一次性脚本在 scratchpad，每处先断言原文只出现一次）：8.1 精简版整段换成新文字；第 11 节标题下到"阶段 1 修订 r3"之前的 10 行换成新文字（其中原来指向 r2 原文的那一行也在被换掉的范围里，r2 原文仍在 docs/history.md）；"三个新语料库"的"待核对"一条换成"核对状态"；"新语料库第二步"里"bk、br 维持待核对"改成新说法；"阶段 3 作曲家总表"标题下加一行说明。新文字照抄用户给的。
- E 完成：新文字里的 10 个路径都存在；19 个数字都能在备份 archive/claude_md_pre_2026-11-24/CLAUDE.md 里找到；14 个冻结文件和第 0 节相同；新 CLAUDE.md 141,991 字节，SHA-256 前 8 位 324f0ef5，没有破折号。D 里说的两个 reject 在 validation/stage1_r3_review.csv 里查到：giantmidi 的 Höller, Georg 和 Legrant, Johannes，action 都是 reject。
- F：提交前 git status 只有预期的 6 项（CLAUDE.md、reorg_progress.md 修改；archive/claude_md_pre_2026-11-24/CLAUDE.md、archive/docker_compose_pre_2026-11-24/docker-compose.yml、docs/history.md、out/cleanup_inventory_2026-11-24.md 新增），没有 __pycache__ 改动。全部在本地提交一次（这一行随提交一起提交，提交号见 git log），没有推送。

## 2026-11-24：合并国籍分布的准备（只读）和 README（用途 A；只新建 out/bias_chapter/imslp_category_counts.csv 和 README.md，不提交）

- A、B 完成（一次性脚本在 scratchpad，只读；本地 MB 库只做 SELECT，用来接 GiantMIDI 作者作曲家表的 MB 国籍和 IMSLP 链接，口径照 bias_nationality_comparison_r3.py 和 bias_imslp_nationality_full.py）：分母和 MB 国籍、IMSLP 国籍分类人数都和以前相同（脚本断言）。三组（MB 有国籍；MB 没有、有 IMSLP 国籍分类；两边都没有）：IMSLP 钢琴曲表 2,830、5,507、2,148（10,485）；GiantMIDI 候选表（2026 年复现）7,454、14,281、5,651（27,386）；GiantMIDI 作者作曲家表 1,557、952、274（2,783）；PBSCR 元数据全集 1,623、1,508、595（3,726）。计数表 out/bias_chapter/imslp_category_counts.csv：130 个分类，113 个至少一个名单非零。
- C 完成：分类报告 imslp_nationality_full.md 里没有"和 MB 国籍一致"的部分，脚本也没有 IMSLP 分类到 MB 国家的对照表或规则；只有 imslp_nationality_probe.md D 节一张 MB 国籍前 12 乘 IMSLP 国籍分类前 12 的交叉表，并写明"没有对到国家，也没有判断对错"。D 跳过。
- E 完成：README.md 原来存在（中文，93 行，SHA-256 前 8 位 33e8363f，写到 2026-11-18），先复制到 archive/readme_pre_2026-11-24/README.md（cmp 一致），再改写成英文。只用 CLAUDE.md、索引和盘点报告里的事实；没有密码（没有"password 字样加密码值"的行），没有破折号。没有提交。

## 2026-11-24：合并国籍分布（MB 为主，MB 没有时用 IMSLP 国籍分类）（用途 A；不联网，只读存盘结果和本地 MB 库，不提交）

- A 完成：validation/imslp_category_map.csv（130 行，由 scratchpad 里的一次性脚本按用户的五条规则写出）：规则 1 共 104 行、规则 2 共 9 行、规则 3 共 9 行、规则 4 共 2 行（Unaffiliated people、Other nationality people，留空）、规则 5 共 6 行（Friulian、Gascon、Hong Konger、Korean、Roman、Slovincian，保留原标签）。规则 1 到 3 的目标名逐个断言是 MB area 里 type 为 Country 的名字或 nationality_approx 里保留的 Subdivision。拿不准的写在 note 里（Dominican、Macedonian、Galician 等）。
- B 完成：bias_nationality_merged.py 生成 out/bias_chapter/nationality_merged_persons.csv 和 out/bias_chapter/nationality_merged.md。七个名单的三组人数和预期相同（脚本断言）；只用 MB 的分布：IMSLP 钢琴曲表、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者作曲家表、MAESTRO 和 nationality_comparison_r3.md 2.1 节逐行相同（人数和百分比），PBSCR 和 new_corpora_step2.md E.2a 全集一栏的人数逐行相同；每个名单分摊后的合计等于有国籍的人数。合并后有国籍：IMSLP 钢琴曲表 8,329（79.44%）、GiantMIDI 候选表 21,717（79.30%）、GiantMIDI 作者作曲家表 2,508（90.12%）、PBSCR 3,131（84.03%），MAESTRO、SMD、MAPS 全部。只有规则 4 分类的人算没有国籍（8、18、1、0 人）。不一致最多的是 MB United Kingdom 对 IMSLP English people（标签逐字比较，England 是单独保留的 Subdivision）。
- C 完成：CLAUDE.md 第 0 节末尾加'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'一小节；第 59、68、78、86 行和'用户 2026-11-23 的两个决定'那一行原文不动，行末加'2026-11-24 被取代'的注。改前备份 archive/merged_pre_2026-11-24/CLAUDE.md（324f0ef5），改后 5f8c5276。
- D 完成：README.md 四处改动（conference report 改成 conference presentation，含小节标题 Files used for the presentation 和 authority 一行的 report；validation/ 一行；manual_checked_vs_mb_review_r3.csv 一行；'不合并'的说法改写，Files used for the presentation 表加三行）。改前备份 archive/merged_pre_2026-11-24/README.md（e892c5fe），改后 510415f1。
- E 完成：冻结的 14 个文件指纹和第 0 节相同；git status 只有允许的文件（CLAUDE.md、README.md、reorg_progress.md 改动，新文件 archive/merged_pre_2026-11-24/、bias_nationality_merged.py、out/bias_chapter/nationality_merged.md、nationality_merged_persons.csv、validation/imslp_category_map.csv），另有上一轮没提交的 archive/readme_pre_2026-11-24/、out/bias_chapter/imslp_category_counts.csv。没有提交。
- 2026-11-25 收尾轮：合并报告、合并脚本、逐人表、CLAUDE.md 复制到 archive/merged_grouping_pre_2026-11-24/，cmp 一致（ceaaf030、121ed8e8、3b50fc19、5f8c5276）。
- A（只查，不改）：GiantMIDI 候选表（2026 年复现）MB 有国籍、IMSLP 原标签非空的 7,273 人里，Parker, Danny（mb_gid 7e1a3988，MB United States）只有 Unaffiliated people（规则 4），对照后没有标签，所以第 4 部分的'两边都有'是 7,272。其他三个主要名单两种算法相同（2,793、1,537、1,606）。
- B 完成：合并脚本加'图用的分组'一节（九个地区并进今天的国家，四个主要名单各前 15 行，按分组后的标签重算不一致）。重跑后 diff：旧报告只有第 5 行（脚本指纹和运行时间）变了，其余是新加的这一节（第 430-575 行）；逐人表和备份 cmp 一致。按分组后的标签不一致：IMSLP 钢琴曲表 95、GiantMIDI 候选表 246、GiantMIDI 作者作曲家表 34、PBSCR 36（原标签 287、888、154、160）。
- C 完成：CLAUDE.md 合并分布那一小节加'图用的分组'一行（规则、重算的不一致人数、新指纹 67eb357e、91aee19f，逐人表 3b50fc19 不变）。CLAUDE.md 5f8c5276 → 26d5373e。
- D 完成：14 个冻结文件指纹和第 0 节相同；git status 只有这两轮允许的文件（CLAUDE.md、README.md、reorg_progress.md 改动；新文件 bias_nationality_merged.py、validation/imslp_category_map.csv、out/bias_chapter/imslp_category_counts.csv、nationality_merged.md、nationality_merged_persons.csv，备份 archive/readme_pre_2026-11-24/、archive/merged_pre_2026-11-24/、archive/merged_grouping_pre_2026-11-24/）。
- E：本地提交以上全部文件，提交信息'用途 A：MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布；README 更新'，不推送（提交号见 git log）。
- 2026-11-25 上网查证轮 A：分类表、国籍对比脚本和报告、对照表、合并脚本、合并报告、逐人表、准确率判断表、CLAUDE.md、README.md 复制到 archive/web_check_pre_2026-11-25/，cmp 一致。读分类表（manual_checked_vs_mb_review_r3.csv）的脚本：冻结脚本只有 bias_nationality_comparison_r3.py；另外 bias_imslp_nationality_probe.py、bias_imslp_nationality_full.py、bias_wikidata_probe.py 不读内容，只在冻结指纹清单里核它的指纹（72a9d82d）。
- B：分类表改 12 行的 category、confidence、note，其余逐字节不变（diff 24 行 = 12 删 12 加；行序、其他列不变；utf-8-sig、CRLF）。新计数：错误 16（高 13、中 3：Eduardo Souto、Enrique Soro、Ernest Bucalossi）、移民或出生地 73、历史疆域 31、可能不是同一个人 2、存疑 8，合计 130。指纹 72a9d82d → 84913f4c。
- C：国籍对比脚本改了常量：分类表指纹 72a9d82d → 84913f4c；category 计数（错误 16、移民或出生地 73……）和错误的 confidence（高 13、中 3）；新旧分类表都有、内容不同的行从 {Gerald Tyrwhitt} 改成 11 行（12 行里 Nodar Gabunia 只在新分类表里）；和上一版逐字相同的检查改成对 archive/web_check_pre_2026-11-25/nationality_comparison_r3.md（ae9da0e7），比较第 1、2、3、4、5、7 节和附录 B（以前比第 1、4、6.1-6.5 节和附录 A、B，那几节写分类，必然变）；第 6 节、6.4、6.5 和自检表里"按用户 2026-11-20 的决定改了"的措辞加上 2026-11-25；自检表加一行"2026-11-25 按新分类表改了的自检"。先写到 scratchpad 试跑通过，再正式跑。diff：只有开头指纹那一行、第 0 节自检表 3 行（改 2 行、加 1 行）、第 6 节开头、6.1 计数、6.4（Nodar Gabunia 一行和说明）、6.5（1 行 → 11 行）、附录 A 的 11 行变；第 1、2、3、4、5、7 节和附录 B 由脚本断言逐字相同，国籍人数和比例没变。新指纹：脚本 2cb75fbd → 8b63e47b，报告 ae9da0e7 → 80c376aa。
- 重新冻结：14 个冻结文件复制到 archive/frozen_2026-11-25/，逐个 cmp 一致；archive/frozen_2026-11-21/ 不动。
- CLAUDE.md 第 0 节（C 的一部分）：标题改成 2026-11-25 重新冻结；冻结表换成新指纹（括号里是 2026-11-21 的指纹），加一段说明这次只改了分类表、国籍对比脚本和报告，原因是 2026-11-25 的上网查证。14 行指纹和项目文件、archive/frozen_2026-11-25/ 都对上。CLAUDE.md 26d5373e → bc14bf55。
- D 停下：对照表已改（Basque people 改规则 6、merged_label 留空，note 全部改英文，a3459690 → cfa96f5d）；合并脚本已改（规则 6 当作不存在、自己的冻结指纹、对照表新指纹），但运行时停在"有人只有规则 6 的分类"这一步，合并报告和逐人表没有重写（和 archive/web_check_pre_2026-11-25/ 的备份 cmp 一致）。只有 Basque people 一个分类的 9 人：Echeverría, José María；Furundarena, Estanislao de；Furundarena, Fabián de；Iparraguirre, José María；Oyanarte, Ricardo；Usandizaga, José María（MB 有国籍 Spain）；Valle, Aureliano；Azkue, Resurrección María de；Guerrero, Junkal。按名单算 IMSLP 钢琴曲表 7、GiantMIDI 候选表 9、GiantMIDI 作者作曲家表 3、PBSCR 3；除 Usandizaga 外 MB 都没有国籍，现在的合并分布里他们记 País Vasco。E、F、G（除上一条）、H 没有做，没有提交。
- 2026-11-25 续：C 补措辞。国籍对比脚本里"按用户 2026-11-20、2026-11-25 的决定""用户 2026-11-25 决定""用户决定按查证结果改"这几处改成"按用户 2026-11-20 的决定，以及 2026-11-25 聊天里的 Claude 上网查证的结果（用户同意）"或"（用户同意）"；6.4 的说明句末加"（用户同意）"。重跑后和刚冻结的报告比，只有第 5 行（指纹、运行时间）、第 23、30 行（自检表）、第 556 行（第 6 节开头）、第 634 行（6.4 说明）、第 643 行（6.5 标题）的文字变。新指纹：脚本 8b63e47b → f71d5bf9，报告 80c376aa → 00b345ac；覆盖 archive/frozen_2026-11-25/ 里这两个文件（cmp 一致），CLAUDE.md 第 0 节冻结表跟着改。
- D（改）：对照表 Basque people 恢复成规则 2（merged_label País Vasco，和 nationality_approx 的写法相同），note 换成用户给的英文句子；其余行保持上一步的英文 note。对照表 cfa96f5d → 76201c4a（和改之前 a3459690 比：19 行 note 变，Basque 一行 merged_label、rule 和原来相同）。合并脚本去掉规则 6 的处理和那句说明，恢复"规则 2 …… País Vasco"的原文，保留自己的冻结指纹清单（改成 f71d5bf9、00b345ac）。重跑：逐人表和备份逐字节相同（3b50fc19）；合并报告只有第 5 行（脚本指纹、运行时间）和第 6 行（对照表指纹）变。新指纹：合并脚本 dadf6e5e，合并报告 eb7502e3。
- D.4：MB 没有国籍、同时有 Basque people 和 French people 的人数：七个名单都是 0。
- E：准确率判断表只改 3 行的说明列（Abt, Franz；Friedland, Anatol；Meves, Augustus），判断列不变（csv 逐格比较，只有第 8 列'说明'的 3 格变）；UTF-8 无 BOM、LF 不变。9629124e → 40397286。
- F：validation/ 下含中文的 5 个表写了英文版到 validation/en/（行数、行序、列序和原表相同，编码和换行照原表；408 个不同的中文字符串全部按固定译法翻译，译文里没有中文和破折号）：manual_checked_vs_mb_review_r3.csv 86122882（原表 84913f4c）、manual_checked_vs_mb_review.csv 9a27769b（c0074352）、nationality_accuracy_judgments.csv b3a37cb1（40397286）、stage1_r3_review.csv 25773b13（076255a0）、unmatched_audit_judgments.csv 6783cc05（c0ecf5a2）；另写 validation/en/README.md（对应关系、原表指纹、译法表，写明脚本读原表、以原表为准）。imslp_category_map.csv、maestro_work_acceptance_run4.csv 没有中文，不做英文版。
- G：CLAUDE.md 加'上网查证、重新冻结和英文版（2026-11-25）'一小节（用户说的不要用中文和做法、B 到 E 的改动和新指纹、英文版、还记着 2026-11-21 指纹的脚本、git 的 __pycache__），合并分布小节加三条（2026-11-25 的改动、试过又撤回的规则 6、Basque 加 French 的人数），SMD 核对状态加'用户 2026-11-25 确认 smd_composers.csv 全部同意'，第 4 节两条 validation 说明末尾加指向。CLAUDE.md → 59d6856d。README.md（英文）：现状改成 2026-11-25 重新冻结、加语言说明；分类表一行写新计数；加 validation/en/ 一行；out/bias_chapter/ 一行注明报告多是中文；指纹一节改指 archive/frozen_2026-11-25/。README.md 510415f1 → 4acd3911。
- H：archive/frozen_2026-11-25/ 的 14 个文件指纹和 CLAUDE.md 第 0 节相同；__pycache__/ 下 30 个已跟踪的 .pyc 用 git rm --cached 移出跟踪（本地文件还在），.gitignore 加 __pycache__/；git status 只有这一轮允许的文件。本地提交，提交信息'Web check of judgement tables, re-freeze 2026-11-25, English copies of validation tables'，不推送（提交号见 git log）。
- 2026-11-25 结果表轮 C：validation/en/ 的英文版里把 MB 当成人来写的说法改掉（'MB is X' → 'the MB entry is X'；'MB matched X' → 'the matched MB entry is X'；'MB attaches … link to Y' → 'in MB, … link is attached to the entry for Y'；'the MB side may have matched a different person' → 'the MB match may be a different person'），共 80 格：manual_checked_vs_mb_review.csv 4 格（9a27769b → 611eefed）、manual_checked_vs_mb_review_r3.csv 2 格（86122882 → 0d64463f）、stage1_r3_review.csv 74 格（25773b13 → 455ef480）；原表没动。validation/en/README.md 加'英文版指纹'一列和一段改写说明。改之前的版本在 archive/results_pre_2026-11-25/（validation_en/ 子目录放英文版，另有 README.md、CLAUDE.md、presentation_index.md）。
- 2026-11-25 结果表轮 A：新建 make_results_tables.py（5c5da131；只读已有报告和表，开头核对 10 个出处文件的指纹，逐个核对抄来的数，对不上就停；只写 results/）和 results/ 下 7 张英文 CSV：table1_coverage a9180b3d、table2_nationality d6efc613、table3_matching_by_works 7e50870f、table4_brazilian_composers 9b3064b1、table5_birth_years c03552e1、table6_pbscr_selection d4e7de86、table7_giantmidi_errors fc689cf7。table2 的 Other 行和分组后的人数由逐人表按 1/n 精确重算，前 15 行的两个比例和合并报告'图用的分组'逐个相同，未分组的标签和各名单第 2、3 部分逐个相同。table4 的'全部有 IMSLP 国籍分类的入选率'没有现成的报告数，用 3.1 节的 2,489/14,836 作上限（分子包括经 MB IMSLP 链接对上的 25 人，没有限定在 2022 表里），表里注明。
- B：README.md 在标题下面加四节（About this repository、Key findings 6 条、Results、Data sources and licences），原有内容一字不删，放在新加的'Project overview'标题下面。Key findings 的数字都从 results/ 的表按原始分数舍入到一位小数（脚本打印的一位小数和表里的两位小数逐个对过）。results/README.md 新建（每张表一段：内容、名单、国籍来源、配对方式、分母、出处；写明对照表和 table7 的分类是 Claude (in chat) 判断、用户同意使用、没有逐条确认，MAPS 8 首未计入）。README.md 4acd3911 → fbb6b31c。
- D：out/bias_chapter/presentation_index.md 最前面加一行"给别人看的英文结果表见 results/README.md"（加一个空行），其余不变；098288bc → 见 CLAUDE.md。
- E：14 个冻结文件指纹和 CLAUDE.md 第 0 节相同；git status 只有这一轮的文件（改动：CLAUDE.md、README.md、presentation_index.md、reorg_progress.md、validation/en/ 的 README 和 3 个英文版；新文件：make_results_tables.py、results/ 8 个文件、备份 archive/results_pre_2026-11-25/）。CLAUDE.md 加'英文结果表和给 GitHub 读者的 README（2026-11-25）'一小节（结果目录、生成脚本、各指纹、table4 的上限一格），索引那一行和英文版那一条末尾加指向。本地提交'Add English results tables and reader-facing README'，不推送（提交号见 git log）。
- 2026-11-25 结果表小改轮：make_results_tables.py、results/ 的 8 个文件、README.md、CLAUDE.md 复制到 archive/results_fix_pre_2026-11-25/（results/ 放子目录），cmp 一致。
- 1、6、7（脚本）：table1 SMD 一行的 note 改成'checked by Claude (in chat) and confirmed by the user on 2026-11-25'（MAPS 不变）；table4 页面创建时间两行：count 改成样本数 40、denominator 改成该组人数 907 和 188（907 取自报告第 4 节，188 = 1,095 - 907）、percent 留空，新加 earliest、latest 两列，note 改成'random sample of 40; UTC dates'，去掉 2021-11-02 以前创建的计数；table5 加 percent_of_composers_with_birth_year 一列（分母是有 MB 出生年的人数，两行没有出生年的留空），四个名单逐格和 era_comparison.md 第 2 节相同，七个名单的分母和 new_corpora.md 覆盖率总表'MB 出生年覆盖率'一行相同，IMSLP 钢琴曲表 1800-1899 共 2,239/2,900、MAESTRO 28/44 已核对。重跑：table1 只有 SMD 一格变；table4 每行多两列（前 8 行原有各格不变），最后两行按上面改；table5 前 5 列逐格不变，多一列；table2、3、6、7 逐字节不变。新指纹：table1 b31929de、table4 ca6bc231、table5 b22d571c。
- 1-5（文字）：results/README.md 改 4 处（review table 那句；SMD 和 MAPS 分开写，SMD 写用户 2026-11-25 确认；table4 第 3 点改写，保留'两组范围不重叠，但只凭这些日期不能确定作者什么时候抓的数据'；table5 说明新加的一列），86a372bf → c81d698d。README.md 改 3 处（About 一节'PhD research project'；Key findings 第一次出现 GiantMIDI-Piano composer list 处加说明；PBSCR 那一条写成 IMSLP 国籍分类，数字不变），fbb6b31c → 22720dab。
- 核对和提交：14 个冻结文件指纹和 CLAUDE.md 第 0 节相同；git status 只有这一轮允许的文件和备份目录；CLAUDE.md 在结果表小节加一条（新指纹），c276750a → 5752e9af。本地提交'Fix wording in results tables and README'，不推送（提交号见 git log）。
- 2026-11-25 大洲和图轮 A：新建 validation/region_map.csv（Claude Code 照 UN M49 写，用户没有逐条确认）：125 个标签（逐人表里出现过的 MB nationality_approx 81 个，加对照表对过去的标签，合并去重），列 label、region、note；M49 有的照 M49 大区并在 note 写子区，M49 没有的（England 等 9 个地区、Kingdom of the Netherlands、Czechoslovakia、East Germany、Soviet Union、Taiwan、Hong Konger people、Korean people、Roman people、Friulian people、Gascon people、Slovincian people）按今天大部分领土所在的大区对并写明；note 都写 from general knowledge。
- B：生成脚本加 table8_regions.csv（fc1029f5；五个语料库、IMSLP 钢琴曲表、两个中间名单 × 三种国籍来源 × 六大区加 outside Europe，168 行）、table9_pbscr100.csv（fbb22d2b；PBSCR 100 位名单覆盖率和合并口径国家分布前 15 加 Other，带只用 MB 的两列）、table10_representation.csv（71e8db81；五个语料库对 IMSLP 钢琴曲表的倍数）。核对：各大区加起来等于有国籍人数；合并口径和只用 MB 的有国籍人数和 table1 相同（PBSCR 100 位名单除外）；PBSCR 100 位名单 Germany 33/100（33.00%）、没配 MB 6/100（6.00%）、MB 有国籍 93 和 new_corpora_step2.md E.2a 相同；100 位名单的 key 用 normalize_p839（从 bias_wikidata_probe.py 照抄）解码后全部在 PBSCR 全集里。另外为了 fig7，table5 末尾加了 PBSCR 100 位名单 12 行（取自 new_corpora_step2.md E.2c 的'100 位'一列，报告没有的 1950-1999、2000 or later 两组留空），前 84 行不变（git diff 只有 12 行新增），table5 b22d571c → 2dde8589。table1-4、6、7 逐字节不变。
- C：新建 make_results_figures.py（e03a5ca0；只读 results/ 的表，用 C:\Users\Symin\miniconda3\python.exe 跑，那里有 matplotlib 3.10.8；项目平时用的 Python 3.13 没有 matplotlib，没有安装任何东西），画 10 张图到 results/figures/（PNG 200 dpi 和 SVG 各 10 个），results/figures/README.md（322255dd）每张图一句说明和出处表。看过每张 PNG，修了 fig1 右侧标签被截、fig3 组名离条太远、fig4 图例压住副标题和右格标题被截、fig5 左侧名单名被截、fig10 列名重叠。fig7 画了 PBSCR 100 位名单（用 table5 新加的 12 行）。根目录 README.md 在 Key findings 和 Results 之间插入 fig1、fig2、fig10（相对路径），Results 一节加一句讲 table8 到 10 和图目录；22720dab → 646a87aa。results/README.md 加 table8 到 10 的说明（地区对照表是 Claude Code 照 M49 写、用户没有逐条确认；倍数只和 IMSLP 钢琴曲表比，IMSLP 本身也不均衡；SMD、MAPS 人数少，倍数不稳定），开头改成'表 1 到 7 抄已有报告，表 8 到 10 由逐人表算'；c81d698d → 591080cd。
- D：14 个冻结文件指纹和 CLAUDE.md 第 0 节相同；CLAUDE.md 加'地区表和图（2026-11-25）'一小节（地区对照表、table8 到 10、table5 新加的行、画图脚本和要用的解释器、各指纹），5752e9af → 73ee7581。git status 只有这一轮的文件。本地提交'Add region tables and figures by corpus'，不推送（提交号见 git log）。

## 2026-11-26：英文方法说明 docs/METHODS.md（用途 A；不联网，不改脚本和数据，只读代码和报告）

- 开工：列目录，确认要读的脚本和报告都在。
- A 读代码和报告（只读）：stage1_composer_alignment.py（normalize、is_excluded、flip_comma_name、candidate_steps、resolve、year_conflict、alias_verification、apply_flags）、stage1_composer_alignment_r3.py（parse_source_name、name_variants、years_status、evaluate、block_duplicates）、stage1_r3_review.py、stage3_composer_master.py 和 _r3.py（fetch_mb、nearest_countries、build_mb_part）、bias_nationality_merged.py、make_results_tables.py，以及 stage1_r3_report.md、era_year_mismatch.md、unverified_matches_sample.md、risky_matches.md、wikidata_birthcheck.md、composer_master_report.md（r3）、nationality_comparison_r3.md、nationality_merged.md、era_comparison.md、imslp_page_dates.md、nationality_accuracy_sample.md、new_corpora.md、new_corpora_step2.md、data_provenance.md 的有关各节。
- A 只读核对：raw/ 行数和非人名（IMSLP 7 个 key、378 行；复现表 41 个、942 行）；复核修正表按轮次计数（5、36、70、10）；套用复核修正表后各 method 的 usable 数（stage1_r3_review.load_reviewed_map，只打印）；跑了只打印的 bias_wikidata_recount.py（不联网、不写文件）；本地库 replication_control 只读查询（last_replication_date 2026-11-04 00:22:23 UTC）。14 个冻结文件指纹和 CLAUDE.md 第 0 节相同。
- B 写 docs/METHODS.md（英文，11 节，524 行，SHA-256 前 8 位 e016cf63）：每节写做了什么、怎么做、为什么、已知问题和出处（脚本加函数名，或报告加节号）。第 10 节标为草稿，等用户定稿。写完后又核对了几处引用（MAESTRO 标错的 5 行在旧总表报告 8.2 节；giantmidi_corpus.md 7.2 节的 13 位；make_results_tables.pct 是从原始分数舍入，权重用 fractions 精确相加），删掉了只在 CLAUDE.md 里有、代码和报告里找不到的一句（"用户决定不再追加规范化规则"）。文中没有破折号，没有个人信息和本机路径。
- C 核对：14 个冻结文件指纹和开工时逐个相同；没有改任何脚本、数据、raw/、validation/、CLAUDE.md；没有联网。git status 只有 docs/METHODS.md（新）和 reorg_progress.md。本地提交，不推送（提交号见 git log）。
- D 提交后通读全文，改了一处交叉引用（3.2 节末尾写成 3.4，应是 3.5），METHODS.md e016cf63 → 119e5df7，另做一个本地提交，不推送。

## 2026-11-26：PBSCR 单独配对、错误率表、METHODS.md 和 CLAUDE.md 更正、图的修改（用途 A；不联网，不动 raw/ 和冻结的 14 个文件）

- 开工：建 archive/methods_fix_pre_2026-11-26/，改任何现有文件前先复制进去。
- A1 完成：PBSCR 元数据里有年份字段（和 IMSLP 爬虫相同的 Year/Date of Composition、First Publication，另有带句点的 First Publication.），17,785 首里 12,641 首解析得出年份，3,726 个 key 里 2,741 个至少有一个年份，所以照 IMSLP 钢琴曲表的年份规则用（阶段 1 按 source "IMSLP"、r3 两条规则照 IMSLP 的年份核对）。新脚本 stage1_composer_alignment_pbscr.py（ea42b004）写 out/stage1_composer/composer_map_pbscr.csv（9ce7c76b，3,729 行）；先写到 scratchpad 试跑，正式结果和试跑逐字节相同。自检：和阶段 1 IMSLP、GiantMIDI 对照表共有的 key 6,538 次比较，match_step 和 auto_mb_gid 全部相同。阶段 1 usable 1,714，r3 新接受 48（规则一 43、规则二 5），合计 1,762。
- A2 完成：validation/pbscr_review.csv（用户授权新建；1af59977，utf-8-sig、CRLF，11 行 reject），由 scratchpad 里的一次性脚本从冻结的复核修正表算出：source 是 imslp 或 giantmidi 的 reject，PBSCR 同一个 key 配到同一个 mb_gid 的；reason 抄英文版 validation/en/stage1_r3_review.csv 那一行；evidence 写原表行号（表头算第 1 行）。冻结的复核修正表没动。套用后 usable 1,751（stage1_composer_alignment_pbscr.load_reviewed_pbscr）。
- A3 完成：新脚本 bias_pbscr_matching_compare.py（只读，不连库）写 out/bias_chapter/pbscr_matching_compare.md 和 out/bias_chapter/pbscr_new_only_for_review.csv；脚本断言 validation/pbscr_review.csv 正好等于冻结复核修正表推出来的 reject，借用办法 usable 1,708 和 new_corpora.md 相同。3,726 个 key：同一位 1,698、配到不同的 0、只有新办法配上 53、只有旧办法配上 10、都没配上 1,965。只有新办法配上的 53 个里，37 个既不在 IMSLP 钢琴曲表也不在 GiantMIDI 候选表里（待聊天里的 Claude 复核），15 个在复现表里但那边没配上，1 个两边都在。
- 备份：bias_nationality_merged.py、make_results_tables.py、make_results_figures.py、CLAUDE.md、README.md、reorg_progress.md、docs/METHODS.md、nationality_merged.md、nationality_merged_persons.csv、results/ 全部复制到 archive/methods_fix_pre_2026-11-26/，cmp 一致。
- A4（1）完成：bias_nationality_merged.py 的 PBSCR 改用自己的配对（load_reviewed_pbscr；不在冻结总表里的 MB 作曲家用 build_mb_part 取国籍），去掉拿 new_corpora_step2.md E.2a 核对 PBSCR 的那段（不再读那份报告），PBSCR 的预期三组人数改成 (3726, 1654, 1485, 587)（借用办法时 1623、1508、595）。第一次运行停在三组人数的断言上（预期还是旧值），改常量后重跑通过。其他六个名单逐人表的行逐字相同；报告只有数据来源说明、PBSCR 一节、总表、图用的分组（PBSCR 部分）、自检和指纹行变。PBSCR 合并后有国籍 3,131 → 3,139（84.25%）；两边都有 1,629 人，不一致 163（分组后 38）。新指纹：脚本 df323196、报告 ad923bcc、逐人表 eea1f984。
- A4（2）、B2、C1 完成：make_results_tables.py 改：PBSCR 的配上数、出生年（table1、table5）从 PBSCR 自己的配对算，不再拿 new_corpora 两份报告核对 PBSCR，新旧差异只打印；table9 改成和 PBSCR 对照表核对；table10 加 expected_if_like_imslp（核对：MAESTRO outside Europe 15.1，PBSCR 100 位名单 34.2）；新加 table11_error_checks.csv（函数 wilson，和 stage2_acceptance_report.wilson 在 4 组测试值上两位小数相同；Wikidata 的数由导入 bias_wikidata_recount.py 抓它的打印输出）。和备份比：table1、2、5、8 只有 PBSCR 的行变（table5 PBSCR 100 位名单原来空着的两组现在写 0），table10 只多一列，table3、4、6、7、9 逐字节相同。
- B1 完成：validation/review_tallies.csv（用户授权新建，59872c7e，英文，utf-8-sig、CRLF）由 scratchpad 里的一次性脚本写，照 CLAUDE.md 原文抄：无法核对年份的随机样本（21/0/9、17/3/10、20/0/7）、风险清单 248 位（51、6、9、182）、Wikidata 差 10 年以上的 39 个（reject 10 个 key、7 位；其余 29 个没有记判断）、年份对不上的 143 位（reject 36；其余 107 没有记判断）。原文加起来都对得上。
- C2-C4 完成：make_results_figures.py 改 fig1（neither 改 #c2c2c2）、fig4（前 10 名加和第 10 名并列的；MAESTRO 第 10 名并列的是 Czechia、Hungary、Norway、Poland、Romania，各 1 人，所以显示 13 个国家；只有表被截断、并列又碰到最后一行时才停）、fig10（期望小于 5 的格子不上色、写 too few 和期望人数，其余写比率和"实际 / 期望"）。看过三张 PNG。results/README.md 和 results/figures/README.md 相应改了说明。
- C5（只报告）：MAESTRO 里 MB 出生年在 1600 年以前的是 Orlando Gibbons（1583-1625，mb_gid 50b144fd-2012-4cd9-be65-62a09c3ddb44），MAESTRO 1 行，曲目 "Pavan"（2018 年，train）。
- D 完成：docs/METHODS.md 按要求改了第 1、2.1、3.1、3.6、3.7、3.9、4.2、4.6、5、6.1-6.5、8.3、8.4、8.6、8.7、9.2、10、11 节（一次性脚本在 scratchpad，逐处断言原文只出现一次）；去掉 "the user did not check each row" 一类句子和只交代谁提的 "set/decided by the user"；第 10 节换成用户给的段落；PBSCR 的旧数不留。没有破折号。METHODS.md e016cf63 之后的版本 119e5df7 → fd9869c0。
- E 完成：CLAUDE.md（scratchpad 里的一次性脚本，逐处断言原文只出现一次；写回后恢复 CRLF）。E1 讲现状的地方改成现值、注明"2026-11-26 更正"：第 274 行（新分类表现在 16/73、84913f4c）、第 296 行（国籍对比脚本：分类表指纹 84913f4c、脚本指纹 f71d5bf9）、第 332 行（国籍对比报告第 6.1 节 16/73、00b345ac）、第 422 行（借桥比较 1,575、9）。保留原值的历史处：第 0 节冻结表括号里的 2026-11-21 指纹（第 35、37、40 行）、"上网查证"小节的改动记录（第 159、160 行）、第 164 行（那几个脚本里确实还是 2026-11-21 的清单，是现状）。E2：非人名规则（第 383 行）、按名字配对要有作品只对阶段 1 成立（第 457 行）、imslp_url 也用在作者作曲家表和 PBSCR（第 467 行）照代码改正。E3、E4：第 0 节开头加规则"数字或指纹变了……全部更新"和指向 docs/METHODS.md 的一行，末尾加'PBSCR 单独配对、错误率表、METHODS.md 和本文件更正（2026-11-26）'一小节（各新指纹）。
- F：14 个冻结文件指纹和开工时逐个相同（也和 CLAUDE.md 第 0 节相同）；git status 只有这一轮的文件。没有改动内容的图（fig2、3、5-9）只有 SVG 里的日期和随机 id 变了，PNG 逐字节相同。CLAUDE.md 647e5345。本地提交，不推送（提交号见 git log）。

## 2026-11-27: PBSCR new-only matches reviewed, old IMSLP category names checked (purpose A; no network, raw/ and the 14 frozen files untouched; results/, docs/METHODS.md and the READMEs not changed this round)

- Start: created archive/pbscr_review_pre_2026-11-26/; every existing file is copied there before it is changed.
- A1: PBSCR key "Adams, Arthur" has 4 works, all with Composer "Adams, Arthur Henry": Twilight Chimes, Intermezzo, Evening Bells, Polish Patrol. Polish Patrol and Twilight Chimes are there, so the judgement applies.
- A2: validation/pbscr_new_only_judgments.csv (new, authorised; e14b3a8c; utf-8-sig, CRLF) copied verbatim from the user's table; checked: 37 rows, 6 fields each, keys and MB names identical to out/bias_chapter/pbscr_new_only_for_review.csv (correct 34, cannot judge 2, wrong 1).
- A3, A4: validation/pbscr_review.csv: the 11 earlier rows byte-identical; added the Adams, Arthur reject (reason and evidence from the judgement table) and the Szopski, Felicjan accept (evidence: frozen review table row 5). stage1_composer_alignment_pbscr.load_reviewed_pbscr now supports accept (frozen row must be an accept of the same key and gid; MB columns from the r2 map row; method review_accept, confidence manual). Usable after review stays 1,751 (Adams out, Szopski in). Backups in archive/pbscr_review_pre_2026-11-26/.
- A5 (report only): Danzi, Margarethe matched 70a732a0-9ca3-484b-a2aa-3335a3ceb030 and Bischoff, Hans 3ac2442e-9c07-48de-9318-32723a75f5eb, both as on IMSLP. Badajoz, João de is matched to 88eb1c8f-a4bd-403a-9fe1-63f850f728a6 (João de Badajoz, no dates, sort_name), not fc077d41 (Garci Sánchez de Badajoz, 1460-1526); neither MB entry has an IMSLP link (read-only query).
- B1-B4 (read only, scratchpad script): see CLAUDE.md section 0. B3 found one near-key reject (frozen row 109, giantmidi "Möller, Carl", gid 9a7b86f2) equal to PBSCR "Moller, Carl" after normalize with the same gid; NOT added: row 109 itself says the other key "Moller, Carl" of the same MB composer was kept, the reviewed GiantMIDI map has "Moller, Carl" usable with 9a7b86f2, and the PBSCR works under "Moller, Carl" are Danish (Aarhus Tappenstreg, Den gamle Vals), which fits Carl Møller (1877).
- B5: bias_nationality_merged.py rerun with the new PBSCR review file. First run stopped at the expected-groups check (PBSCR (3726, 1654, 1484, 588)); constant updated and rerun passed. Only the persons rows of Adams, Arthur and Szopski, Felicjan changed; the other six lists byte-identical. Fingerprints: script c630e262, report 894afda6, persons b06ba8c3. make_results_tables.py and make_results_figures.py not run (results/ unchanged).
- C: CLAUDE.md section 0: new subsection for this round (in English), pointers added to the two 2026-11-26 lines about the PBSCR review file and the merged rerun, and a note that results/, docs/METHODS.md and the READMEs still have the 2026-11-26 PBSCR numbers and that make_results_tables.py / bias_pbscr_matching_compare.py would stop if rerun now. CRLF kept. CLAUDE.md d4cedc22.
- D: the 14 frozen files have the same fingerprints as at the start and as CLAUDE.md section 0. Local commit, not pushed (commit id in git log).

## 2026-11-27: final update (PBSCR files frozen, error tables, figures, METHODS, READMEs) (purpose A; no network; raw/, the 14 frozen files, all matches and review results unchanged)

- Start: git clean at fc80aee. Backups of every file changed this round in archive/final_update_pre_2026-11-27/ (scripts, CLAUDE.md, README.md, reorg_progress.md, docs/METHODS.md, results/ with figures, pbscr_matching_compare.md and pbscr_new_only_for_review.csv).
- A1: make_results_tables.py fingerprint checks updated to the files after fc80aee: nationality_merged.md 894afda6, nationality_merged_persons.csv b06ba8c3, validation/pbscr_review.csv 54d537cd (composer_map_pbscr.csv 9ce7c76b unchanged). No algorithm change.
- A2: bias_pbscr_matching_compare.py check rewritten: every row of validation/pbscr_review.csv must come from the frozen review table (same key, mb_gid and action, list imslp or giantmidi) or from a "wrong" row of validation/pbscr_new_only_judgments.csv (reject of the key's current match); any other row stops the script; all rejects implied by the frozen table must be present. One report line now says "rows: rejects and accepts".
- A3: both scripts run without stopping. Compare script run with its two outputs redirected to a temporary folder (deleted afterwards), so out/bias_chapter/pbscr_matching_compare.md and the 37-key review list stay as the record of 2026-11-26: same 1,699 (was 1,698), only new 52 (53), only borrowed 9 (10), neither 1,966 (1,965), review list 36 (37); the differences are exactly Adams, Arthur (rejected) and Szopski, Felicjan (accepted). make_results_tables.py: results/ differ from fc80aee only in PBSCR rows of table1, 2, 5, 8 (merged 3,139 -> 3,138; United States 455.67 -> 454.67; Poland MB 51 -> 52; birth 1850-1899 726 -> 727 (Szopski 1865), 1900-1949 15 -> 14 (Adams 1943)); tables 3, 4, 6, 7, 9, 10, 11 byte-identical.
- B: archive/frozen_2026-11-27/ (23 files, flat): the 14 files of archive/frozen_2026-11-25/ (fingerprints unchanged, cmp equal to the project files) plus stage1_composer_alignment_pbscr.py 3def0d00, composer_map_pbscr.csv 9ce7c76b, pbscr_review.csv 54d537cd, pbscr_new_only_judgments.csv e14b3a8c, new_corpora/maps_prefixes.csv d14619e3, new_corpora/smd_composers.csv 26db15fb, bias_nationality_merged.py c630e262, nationality_merged.md 894afda6, nationality_merged_persons.csv b06ba8c3 (each cmp equal). Checked: maps_prefixes.csv and smd_composers.csv name the same composers as bias_new_corpora.MAPS_PREFIX and SMD_SUGGEST, which the merged script reads (MAPS 25 named prefixes, 18 composers; SMD 12 spellings, 11 composers); their status columns still say pending (Chinese) and were not changed.
- C1, C3, C4, C5: make_results_tables.py: the 8 Wikidata rows moved out of table11 into new results/table12_wikidata_birthyear.csv (before review round 4 copied from wikidata_birthcheck.md sections 1, 1.1, 1.2; final from the bias_wikidata_recount.py output; no correct/wrong columns); table11 gains the row on MusicBrainz-side errors among the 1,459 composers comparable with the GiantMIDI-Piano composer list (wrong 0, Wilson 0.00 to 0.26) and the PBSCR 37 row (34/1/2, interval columns empty). Reruns: table1-10 identical to the A3 run; table11 dbcfdf6f, table12 6ee87809; script aaf9d169.
- C2: new bias_wikidata_gap_kept.py (b31fd79a; same logic as bias_wikidata_recount.py, per key) writes out/bias_chapter/wikidata_gap_kept.csv (3fe85f78): the final keys more than 10 years apart (IMSLP 4, GiantMIDI re-run 25) are exactly the 39 keys of wikidata_birthcheck.md section 3.1 minus the 10 round-4 rejects (checked by the script). Source of "all 39 were checked on IMSLP" (METHODS 5.1): none found; CLAUDE.md section 0 and the r3 master report header only say the cases were checked one by one on IMSLP and 7 composers confirmed wrong; METHODS rewritten to the recorded part.
- C3: the 16 "error" rows of validation/manual_checked_vs_mb_review_r3.csv all put the error on the GiantMIDI side (note column of the English copy); none says the MB match or MB nationality is wrong; recorded in new out/bias_chapter/giantmidi_error_side.csv (7c73c2d0; judged by Claude Code from the notes). No first-class (wrong person) row, so no usable wrong match to list.
- D: make_results_figures.py (0e9a9ef5): fig10 subtitle adds the 1/n sentence and a 0.35 gap before "outside Europe"; fig4 drops the blank panel. fig1 source line kept: fig1 reads table8_regions.csv (its counts are checked against table1 in make_results_tables.py); fig1 PNG unchanged. Changed PNGs: fig4, fig10; other PNGs byte-identical, their SVGs differ only in date and ids.
- F: results/README.md (01a6083d), README.md (ecf2ec6b) and results/figures/README.md (40fc746a): sentences saying the user did not confirm row by row removed or reworded; "the user" -> "the author"; table 11 description updated, table 12 section added; PBSCR now "1,751 of 3,726 keys usable"; the figures README no longer shows the local Python path. make_results_tables.py: table1 notes for SMD and MAPS now say "confirmed by the author on 2026-11-25 / 2026-11-27"; rerun changes only those two cells of table1 (dadcdf5f).
- E: docs/METHODS.md (f00fbb38; one-off script in the scratchpad, every replaced passage asserted to occur once): Status (2026-11-27, "the author", Claude (in chat) and Claude Code defined once), 3.6, 3.7 (review carried over both ways, the 37 checked, comparison with the earlier method in current numbers, old category names), 3.9 PBSCR row (sort_name 80, review accept 1), 4.2, 4.5, 4.6, section 5 (5.1 with table 12 and the 29 kept, 5.2 with the two new rows), 6.2 (side of the 16 errors), 6.3, 6.4 (3,138, 84.22%, 38 of 1,630), 9.2, 9.5, section 11 (item on unreviewed PBSCR matches deleted, three items added, renumbered to 17); "the user" -> "the author" (7 places). No "user" except User-Agent, no dashes.
- G: CLAUDE.md (41280b24; CRLF kept): section 0 heading says 2026-11-27 re-freeze; table of the 9 added frozen files with fingerprints and the note that MAPS (18) was confirmed by the author on 2026-11-27 and SMD (11) on 2026-11-25; the "Not yet updated (on purpose)" bullet deleted; correction pointers ("2026-11-27 更正" / "2026-11-27 correction") added to the 2026-11-26 lines with 37 unreviewed, 3,139, 84.25%, 1,629 and to the bullet saying make_results_tables.py would stop; new subsection for this round.
- H: the 14 originally frozen files have the same fingerprints as at the start; all 23 files of archive/frozen_2026-11-27/ cmp equal to the project files. No dashes in the changed English files. git status shows only this round's files. Local commit, not pushed (commit id in git log).

## 2026-11-27: era sources coverage report (purpose A; read only, no network; no frozen file, results/, docs/ or README changed)

- Start: git clean at 47577e9.
- A: new bias_era_sources.py (5c8b0b8a) writes out/bias_chapter/era_sources_coverage.md (093f7b1e). Test run into the scratchpad first; the real run differs only in the script fingerprint and thousands separators in section 3.1. Self-checks passed: regional totals equal the merged rows of results/table8_regions.csv for all eight lists; composers with an MB birth year equal the reports (IMSLP 2,900, GiantMIDI re-run 7,330, composer list 1,589, MAESTRO 44, PBSCR 1,696); the rebuilt IMSLP key gives the same IMSLP nationality categories as the merged table for every composer of four lists; IMSLP earliest work year equals the map column. The saved IMSLP responses do not contain the text of the 8 period category pages, so their year ranges are reported as not in the saved data (no network). The local MB database was read once, read-only, for the IMSLP links of the GiantMIDI-Piano composer list (same as the merged-nationality script).
- B: the 23 files of archive/frozen_2026-11-27/ are cmp equal to the project files (also checked inside the script at start and end); CLAUDE.md section 0 has one line for this round (CRLF kept). Local commit, not pushed.

## 2026-11-27: era by region tables from IMSLP period categories (purpose A; no network; frozen files, docs/ and READMEs unchanged)

- Start: git clean at e81618a. Backups of make_results_tables.py, CLAUDE.md, reorg_progress.md and results/ in archive/era_tables_pre_2026-11-27/.
- A: new bias_era_periods.py (0ab19e38) writes out/bias_chapter/era_periods_persons.csv (6ca629d8; 44,453 rows, one per row of the merged persons table). IMSLP key found as in source (b) of bias_era_sources.py: key itself for the IMSLP list, GiantMIDI re-run and PBSCR; split key or else the single IMSLP category link of the MB entry for the GiantMIDI-Piano composer list; the MB IMSLP link for MAESTRO, SMD and MAPS (local MB database, read-only session, closed). Check passed: the IMSLP nationality categories of the found key equal "IMSLP 原标签" for every row. Period groups: Renaissance or earlier (Ancient, Medieval, Renaissance), Baroque, Classical, Romantic, Early 20th century, Modern. Test run into the scratchpad was identical to the real output. MAESTRO, SMD, MAPS without a period: only Vladimir Horowitz (MAESTRO, gid 81269a28-c616-4e87-8942-a6f8e59b68e4; IMSLP key "Horowitz, Vladimir" has a nationality category but no period category); kept without a period, not filled in.
- B: make_results_tables.py (247df971) reads the period file (fingerprint checked with the other sources) and writes results/table13_era_region.csv (d04596df; 8 lists x 7 rows). Weight 1/(n x m). Checks passed: composers with a merged nationality equal table8 for every list; weights add up to composers with nationality minus those without a period; with a period IMSLP 8,313, GiantMIDI re-run 21,652, GiantMIDI-Piano composer list 2,495, PBSCR 3,125, PBSCR 100 100 (equal to era_sources_coverage.md); MAESTRO 43 (44 minus Horowitz), SMD 11, MAPS 18. Without a period: IMSLP 16, re-run 65, composer list 13, PBSCR 13. The first run wrote the "all periods" note as "N of them have no ..."; reworded to "N without an IMSLP period category, not counted here" and rerun (only table13 changed).
- C: results/table14_era_adjusted.csv (025db5e2; 5 corpora x 4 regions). Reference: IMSLP solo piano list composers with a nationality and a period. Ratios from unrounded values; expected counts below 5 leave the ratio blank with note "too few". C4: expected_overall against table10 expected_if_like_imslp differs by at most 4.4 (GiantMIDI-Piano composer list outside Europe 854.5 against 858.9), because both the reference and the corpus now exclude composers without a period.
- D: results/table1 to table12 byte-identical to before (sha256 compared); the 23 files of archive/frozen_2026-11-27/ cmp equal to the project files; CLAUDE.md section 0 has one subsection for this round (CRLF kept). Local commit, not pushed.

## 2026-11-27: docs for regions and eras (purpose A; no network; data, results/ tables and figures unchanged)

- Start: git clean at 7e2d070. Backups of docs/METHODS.md, README.md, results/README.md, CLAUDE.md, reorg_progress.md, out/bias_chapter/new_corpora/smd_composers.csv and maps_prefixes.csv in archive/docs_era_pre_2026-11-27/.
- B (changed by the author's decision during the round): maps_prefixes.csv has no status column (把握程度 is a confidence: 高 or 中, 待核对 for bk and br), so the round stopped and asked. The author decided: keep both originals unchanged (smd_composers.csv 26db15fb, maps_prefixes.csv d14619e3, checked; neither had been changed), no archive/frozen_2026-11-27_v2/, and new English versions validation/en/smd_composers.csv (de347828) and validation/en/maps_prefixes.csv (c3dcdf2b) with an extra column author_check (SMD 12 rows "confirmed by the author 2026-11-25"; MAPS 25 rows "confirmed by the author 2026-11-27", bk and br "not assigned"). Checked: same rows and order, untranslated cells equal, no Chinese left, BOM and CRLF as in the originals. validation/en/README.md 4d14fa21 -> a00d81ba. bias_new_corpora.py only writes the two CSVs; bias_nationality_merged.py uses the constants SMD_SUGGEST and MAPS_PREFIX. Rerun of bias_nationality_merged.py with outputs redirected to the scratchpad: persons table byte-identical, report identical except the run-time line (not rerun in place, because the run-time line would change the frozen report).
- A: docs/METHODS.md f00fbb38 -> 7a77a108: 8.3 M49 source, quote and conventions; new 8.4 Era; 8.4 to 8.7 renumbered 8.5 to 8.8 with 5 cross-references; overview item 6, section 7, 9.2 updated; section 11 items 18 to 20. Horowitz alternatives computed from the period file, the persons table and the region map with the formulas of make_results_tables.py (the same code reproduces table14 for MAESTRO first): Early 20th century 0.2140 (2 against 9.3463), Modern 0.2146 (2 against 9.3197), overall 0.1327. The Sancho example checked in the data: PBSCR full metadata, MB United Kingdom; written as "born into slavery to African parents" instead of "born in Africa".
- C: README.md ecf2ec6b -> 2a23bc91 (Key findings table and text, Results paragraph); results/README.md 01a6083d -> 6bda1aa6 (tables 13 and 14, "all fourteen tables", sentence about computed tables). README.md "Current status" still describes the 2026-11-25 freeze; not in this round's list, not changed.
- D: CLAUDE.md section 0: status-column sentence corrected, MAESTRO 44 checked by the author, pointers at stale fingerprints and section 8.7, new subsection "Docs for regions and eras (2026-11-28)"; CRLF kept.
- E (report only): files with Chinese characters: README.md 3 lines, docs/history.md 378, results/README.md 1, validation/en/README.md 28, validation/manual_checked_vs_mb_review.csv 129, manual_checked_vs_mb_review_r3.csv 130, nationality_accuracy_judgments.csv 61, stage1_r3_review.csv 121, unmatched_audit_judgments.csv 34.
- F: results/ tables and figures no diff from HEAD; archive/frozen_2026-11-27/ 23 of 23 cmp equal to the project files; git status shows only this round's files. Local commit, not pushed.

## 2026-11-28: inventory of judgement sources (purpose A; read only; no network)

- Start: git clean at dab9cb0. Files checked against the instructions: validation/stage1_r3_review.csv 121 rows, pbscr_review.csv 13, pbscr_new_only_judgments.csv 37, manual_checked_vs_mb_review_r3.csv 130, nationality_accuracy_judgments.csv 60, unmatched_audit_judgments.csv 34, imslp_category_map.csv 130, region_map.csv 125, out/bias_chapter/new_corpora/smd_composers.csv 12, maps_prefixes.csv 27, overrides/composer_overrides.csv 28. All exist with the stated row counts. The random sample of 87 matches and the risky list of 248 composers have no per-row judgement file: only tallies in validation/review_tallies.csv, and the reject rows in validation/stage1_r3_review.csv.
- A, B, C: classification script in the scratchpad (rules written out in the report, section "How rows were sorted"); test run into the scratchpad, then the real run, identical. Report out/bias_chapter/judgement_sources_inventory.md (0b05d66f). Class (3) 413 rows, class (b) 53 rows (49 of them also class (3)). Checks inside the script: row counts of every file, English copies row for row, every accuracy-sample key present in nationality_accuracy_sample.md, tallies add up to 87 and 248, the 3 wrong sample matches are review-table rows with IMSLP addresses, expected 11 project-data rows in the classification table and 12 and 16 MAESTRO roles; no dash characters in the report.
- D: CLAUDE.md section 0 has one line for the report (CRLF kept; earlier copies of CLAUDE.md and this file in archive/judgement_inventory_pre_2026-11-28/). No data, frozen file, table, figure or document changed. Local commit, not pushed.

## 2026-11-28: sources for data-affecting judgements, step 1 (purpose A; network allowed for unstats.un.org, imslp.org, en.wikipedia.org, piano-midi.de)

- Start: git clean at 2907a97. Fetch helper (scratchpad) saves every response to external/sources_2026-11-28/ with manifest.csv (file, url, retrieved_utc, http_status, bytes, sha256); only the four hosts; 1.5 s between requests; generic User-Agent without personal details; a URL already in the manifest is not fetched again.
- A1: the M49 overview page (https://unstats.un.org/unsd/methodology/m49/overview/) has no separate CSV or Excel file: its download buttons export the HTML table in the browser. The page itself is saved (001_m49_overview.html); its English table (id downloadTableEN) has 248 countries or areas and is used as the M49 list.
- Wikipedia: request 12 got HTTP 429 (too many requests; saved). After 60 s the remaining 21 intros were fetched in 2 batched requests (exlimit 20). 32 intros saved (10 single, 22 batched). IMSLP: 5 category pages (Dominican, Macedonian, Galician, Roman, Basque people) saved.
- D stopped: piano-midi.de answered HTTP 418 with an empty body to http://www.piano-midi.de/midicoll.htm and to http://www.piano-midi.de/ (both saved, 0 bytes); per the fetch rules no more requests to this host, and no request with another User-Agent. No MAPS source file was written.
- A: validation/region_map_sources.csv (8fb5e9fe): 101 mechanical labels all found in the saved M49 table (12 through an explicit name alias, e.g. Russia = Russian Federation, Netherlands = Netherlands (Kingdom of the)); region equal for all 101 (Americas compared at sub-region level); the sub-region written in each note also equals M49. 24 outside-knowledge labels: one Wikipedia intro each, quote checked as a literal substring of the saved extract and at most 30 words; all 24 support the current region. Kingdom of the Netherlands: the M49 table lists "Netherlands (Kingdom of the)", so the region_map note "not an M49 entry" is not supported (region unchanged, recorded in the note column). Taiwan has no M49 entry.
- B: validation/imslp_category_map_sources.csv (ff05cf6d): all 130 categories present in the 2026-11-21 crawl; 101 mechanical rows with the M49 data of the mapped label; 29 outside-knowledge rows (24 Wikipedia, 5 IMSLP category pages); Basque people "unclear" (IMSLP covers the whole Basque Country, French part included, mapped to País Vasco in Spain); the others "yes".
- C: overrides/composer_overrides_sources.csv (786700f6): 16 rows; IMSLP lists most of these transcriptions as arrangements on the original composer's page (Arranger field), which supports the current roles (11 yes). Row 20 (Paganini / Liszt) "no": IMSLP gives Grandes études de Paganini its own page under Liszt. Row 29 (Cziffra) "unclear": the IMSLP title naming Cziffra redirects to Rimsky-Korsakov's opera page, which does not name Cziffra. Rows 11 (Horowitz Carmen), 22 (Pletnev Nutcracker), 26 (Gryaznov Italian Polka) not found.
- E: validation/review_extra_sources.csv (b8523c1e): the review-table row without a source is row 6 (Droste-Hülshoff, Annette von, accept); IMSLP gives 1797-1848, MB 1797-1848. Rossini: IMSLP 1792-1868, MB 1792-1868.
- F: 61 requests in all (unstats 1, Wikipedia 13 of which 1 failed with 429, IMSLP 45, piano-midi.de 2 failed with 418); 2,154,938 bytes of saved responses; every file checked against the size and SHA-256 in manifest.csv. CLAUDE.md section 0 has one line for this round (CRLF kept; earlier copy in archive/sources_step1_pre_2026-11-28/). Frozen set and git status checked below. Local commit, not pushed.

## 2026-11-28: sources step 1 follow-up: MAESTRO, MAPS, Hawaii check (purpose A; no network)

- Start: backups of overrides/composer_overrides_sources.csv, CLAUDE.md and reorg_progress.md in archive/sources_followup_pre_2026-11-28/.
- Mismatch found and asked: the instructions say the MAPS MIDI files are in raw/, but raw/ only has maps_mus_pieces.csv. The author decided (2026-11-28) to read the .mid files in memory from the zips in the external MAPS folder, as bias_new_corpora_step2.py did.
- A: overrides/composer_overrides_sources.csv (786700f6 -> cd899b3d): columns quote and checked_by added. Rows 11, 22, 26, 29 filled from the web check by Claude (in chat) on 2026-11-28 (source_url, quote, supports_current yes, checked_by "Claude (in chat), checked online 2026-11-28"; note says the pages were not saved; rows 26 and 29 keep the saved IMSLP fields and say so). Row 20 stays "no", note "Decision by the author pending." Other rows: checked_by "Claude Code, from the saved IMSLP page 2026-11-28". Now 15 yes, 1 no.
- A, row 20 report (not changed): MAESTRO has one row by the string Niccolò Paganini / Franz Liszt ("Etude No. 6 in A Minor"); Paganini appears in no other composer string (Liszt has 9 rows of Grandes études de Paganini and Brahms 8 rows of the Paganini Variations, both under their own names). Crediting the row to Liszt: MAESTRO composers 44 -> 43, Italy 3 -> 2, Hungary stays 1, Europe 42 -> 41; table10 outside Europe expected 15.07 -> 14.73; table14 (Paganini is Romantic) outside Europe overall expected 14.73 -> 14.38 (ratio 0.0679 -> 0.0695), era-adjusted 8.81 -> 8.57 (ratio 0.1136 -> 0.1167). Recomputed values for the current state equal table10 and table14.
- B: validation/en/maps_prefixes_sources.csv (eccd92f6): 270 .mid files of raw/maps_mus_pieces.csv, each found exactly once; every file has note-on events, and only tempo (FF 51) and end of track (FF 2F) meta events; no ASCII run of 6 or more letters in any file. All 27 prefixes "not in file".
- C (report only): Hawaiian people in the eight lists: Ailau, Jack (MB 1861-1894, no MB nationality or area, IMSLP Early 20th century, merged United States from IMSLP) and Berger, Henry (MB 1844-1929, MB United States, birth area Berlin, IMSLP German people and Hawaiian people, Romantic, merged United States from MB), both only in the GiantMIDI candidate list (2026 re-run). MB area inside Hawaii (Hawaii and its 159 descendants by part of): 0 composers in any list (birth area also 0). In table8 (GiantMIDI candidate list rows) Northern America: merged 2, MusicBrainz only 1, IMSLP only 1.5 (Berger 0.5 Europe); table13: Romantic Northern America 1 (Berger), Early 20th century Northern America 1 (Ailau); not in table10 or table14 (the list is not one of the five corpora or the reference).
- D: CLAUDE.md section 0 has one line for this round (CRLF kept). Frozen set and git status checked below. Local commit, not pushed.
- Check: frozen set archive/frozen_2026-11-27/ 23 of 23 cmp equal; git status shows only CLAUDE.md, overrides/composer_overrides_sources.csv, reorg_progress.md, validation/en/maps_prefixes_sources.csv and archive/sources_followup_pre_2026-11-28/.

## 2026-11-28: MAPS sources from archived piano-midi.de pages (purpose A; network: web.archive.org only)

- Start: backups of validation/en/maps_prefixes_sources.csv, CLAUDE.md and reorg_progress.md in archive/maps_wayback_pre_2026-11-28/. Fetch helper external/sources_2026-11-28/scripts/fetch_wayback.py: only web.archive.org, at least 5 seconds between requests (10 seconds after the pause), one retry on error, stop after two failed requests in a row.
- A: CDX listing of piano-midi.de/midicoll.htm: 252 distinct copies from 1999-04-28. Took 20090129085001 first; it carries 797 injected spam links (composer links intact), so the index used is 20080623232736 (no spam). The 21 composer pages linked from it fetched at that timestamp; Wayback served copies of 2008-04 to 2008-09, except ravel.htm (2013, not needed). schub.htm and schum.htm (with :80) were refused twice each (connection refused, WinError 10061; likely rate limiting) and the helper stopped; after a 5 minute pause they were fetched without :80 (copies of 2008-09-14), together with tschai.htm and other.htm.
- B: 152 of 160 MAPS piece codes on the 2008 composer pages. The other 8 found through two CDX listings of file and page names: xmas.htm (bk_xmas1 to 5) and moszkowski.htm (mos_op36_6), fetched at the 2008 timestamp (copies of 2008-09-14); chpn-e01 on the Chopin page of 20001002013611 (the 2008 page lists chpn_op10_e01); chpn-p11-format0 is on no page, only in the saved CDX listing (midis/format0/, 20071030221041). validation/en/maps_prefixes_sources.csv (eccd92f6 -> 25e23f9b), built by build_maps_wayback.py from saved files only: every quote is at most 30 words and each fragment is in the saved page text; 25 assigned prefixes "yes" (page heading is the assigned composer for every code); bk and br "not assigned", with the page composers in the note.
- C (report only, name-only matches to existing list keys, not checked as the same person): br = Brahms, Johannes (MB Germany): MAPS 18 -> 19 composers, Germany 6 -> 7. bk = Lichner, Heinrich (MB Germany), Lange, Gustav (MB Germany; the IMSLP list also has the Norwegian Lange, Gustav Frederik), Leonard, Robert (IMSLP German people), Heller, Max Paul for M. P. Heller (IMSLP German people), Ferd. Keller (no key in any list): with br and bk 24 composers, 23 with a nationality, Germany 11. All in Europe; outside Europe stays 0. table10 outside Europe expected 6.16 -> 6.51 (br) -> 7.88 (br and bk); table14 era-adjusted 3.33 -> 3.57 -> 4.52 (all added composers are Romantic).
- D: 31 URLs (33 connection attempts including the two refused retries), 513,299 bytes; every saved file matches the size and SHA-256 in manifest.csv. CLAUDE.md section 0 has one line for this round (CRLF kept).
- Check: frozen set archive/frozen_2026-11-27/ 23 of 23 cmp equal; git status shows only CLAUDE.md, reorg_progress.md, validation/en/maps_prefixes_sources.csv, archive/maps_wayback_pre_2026-11-28/, external/sources_2026-11-28/maps_wayback/ and the three new scripts. Local commit, not pushed.

## 2026-12-06: MAESTRO work-level alignment added to release/ (v31; purpose B; no network)

- B0: fingerprints as in the read-only check of the same day: out/stage2_work/maestro_aligned.csv d32503ee, work_map_maestro.csv 51137243, overrides/work_overrides.csv bdc2913a, out/stage2_work/override_import_maestro.csv 61411227, archive/stage2_r5/work_overrides_proposed_maestro.csv c94d5d1f. out/checks/check_outward_numbers.py: 612 statements, 0 problems. Found before the round: release/methods/METHODS.md was changed in the working tree on 2026-12-06 15:47 (table alignment and one blank line; text identical to docs/METHODS.md after removing whitespace), not by a script of this project; it is overwritten when make_release.py writes release/ again; the changed copy is kept in the backup.
- Backup: out/checks/backup_2026-12-06_v31/ (9 files to be changed, and release/ as it was in release_before/; 48 files).
- B1: validation/en/maestro_work_overrides.csv written as a byte-for-byte copy of overrides/work_overrides.csv (cmp equal; 189 rows, all MAESTRO). validation/en/README.md: one section appended at the end ("MAESTRO work decisions (added 2026-12-06)"), no numbers except the dates.
- B2: make_release.py: WORK_ALIGNMENT (the two CSVs of out/stage2_work/, copied unchanged to release/work_alignment/), work_alignment_readme() (writes release/work_alignment/README.md; every number counted from the files; stops unless the column groups cover both files exactly, performance_year equals MAESTRO's year for every row, the decisions in work_map_maestro.csv equal overrides/work_overrides.csv, the titles without a work are exactly the rejected ones, and the licence sentence is in the archived MAESTRO page), VALIDATION entry maestro_work_overrides.csv, three rows at the end of the file table of release/README.md, one line in the docstring. Found while writing: the author's checking table covers the 162 titles of the review queue and 15 titles with an automatic match (column where_it_is_now), so the README says that the other titles keep the automatic match and were not checked one by one; the tag of the Brahms decision was written in the same form, not copied from the table.
- B3: docs/METHODS.md: section "Work-level alignment (MAESTRO)" appended at the end; no number except the date 15–16 November 2026; no earlier sentence changed. validation/en/README.md section reworded before release (one row for each title the author decided; the later decision written in the same form).
- B4 (names): the current frozen set is named frozen_2026-12-06_v31 in README.md (3 places; "Earlier frozen sets" now ends at v30), docs/METHODS.md (2), the summary (1), make_release.py (FROZEN_SET and the help example) and the excluded folder names of out/checks/check_supervisor_summary_numbers.py. Checks: out/checks/check_outward_numbers.py 612 statements, 0 problems; out/checks/check_supervisor_summary_numbers.py written to out/checks/supervisor_summary_numbers_2026-12-06_v31.md: 123 checked, 123 agree, 0 uncovered. docs/SCRIPTS.md: the make_release.py row updated; its 27 references to make_release.py line 338 (the loop over the manifests of external/) now say line 404.
- B4 (release and freeze): python make_release.py --frozen-set frozen_2026-12-06_v31: release/ 43 files, 7 places name the frozen set, 612 outward statements agree, report out/checks/release_check_2026-12-06.md. Frozen set archive/frozen_2026-12-06_v31/: the paths of the v30 set plus overrides/work_overrides.csv, validation/en/maestro_work_overrides.csv, the four new files of release/ and the two reports of this round; MANIFEST.csv 753 rows (unchanged 731, changed 13, new 8, the removed row of release/validation/maps_br_bk_identification_log.md carried over). CLAUDE.md: section 0 header and a new subsection for v31; the v30 subsection now says it was the current set until v31. docs/history.md not changed (no round since 2026-11-24 has been recorded there).
- B5: out/checks/check_outward_numbers.py 612 statements, 0 problems. release/: 0 Chinese characters, 0 "general knowledge" or "from knowledge", no em dash. Of the 39 earlier files, five differ from release/ before this round: README.md, MANIFEST.csv, methods/METHODS.md, validation/README.md, and summary/supervisor_summary_2026-12-02.md (only the name of the current frozen set, which B4 asks to change; not in the list of files expected to change, reported); the other 34 are byte-identical. Four new files, 43 in all. results/: the 18 tables are unchanged (git: clean). work_alignment/maestro_aligned.csv and work_map_maestro.csv are byte-identical to out/stage2_work/ (d32503ee, 51137243); validation/maestro_work_overrides.csv is byte-identical to overrides/work_overrides.csv (bdc2913a, 189 rows). Project files agree with the v31 MANIFEST (except this file, which is not frozen).

## 2026-12-06: wording of the v31 additions (v32; purpose B and the release texts; no network)

- Start: git clean at 0367322. The author asked for the points listed at the end of v31 to be fixed: (1) "one row per title" in the Common terms of work_alignment/README.md; (2) release/README.md describes only purpose A, and its "Where the numbers come from" does not say that the numbers of work_alignment/README.md are counted when the folder is written; (3) README.md line 126 does not name work_alignment/; (4) two pairs of brackets in a row in the new section of validation/en/README.md; (5) the check report of make_release.py is named by date only. Point 6 (the note tags are not defined) stays as decided by the author in v31.
- Backup: out/checks/backup_2026-12-06_v32/ (9 files and release_before/; 52 files).
- Done: make_release.py (Common terms of work_alignment/README.md; a paragraph on the second purpose after "What the project is" and one sentence at the end of "Where the numbers come from" in release/README.md; the docstring; the check report named release_check_<date>_<round>.md), README.md (folder table, release/ row), validation/en/README.md (the new section without the double brackets). Frozen set names changed to frozen_2026-12-06_v32; docs/SCRIPTS.md line references 404 -> 414 and the report name. out/checks/release_check_2026-12-06.md of v31 kept as it is (no report is renamed).
- Checks: check_outward_numbers.py 612 statements, 0 problems; summary check out/checks/supervisor_summary_numbers_2026-12-06_v32.md 123 of 123; make_release.py --frozen-set frozen_2026-12-06_v32: 43 files, 7 places agree, report out/checks/release_check_2026-12-06_v32.md; release/ 0 Chinese, 0 knowledge wording, no em dash; against release/ at the start of the round only README.md, MANIFEST.csv, methods/METHODS.md, summary/, validation/README.md and work_alignment/README.md changed; results/ clean. Frozen set archive/frozen_2026-12-06_v32/: 755 rows (unchanged 738, changed 14, new 2, removed 1 carried over); project files agree with it. CLAUDE.md: header and a v32 subsection.

## 2026-12-06: "counts" instead of "numbers" for the work_alignment README (v33; no network)

- Start: git clean at 1c7b125. Backup: out/checks/backup_2026-12-06_v33/ (7 files and release_before/; 50 files). Places that say the numbers of work_alignment/README.md are computed when release/ is written: the first paragraph of that README and the last sentence of "Where the numbers come from" in release/README.md, both written by make_release.py; README.md has no such sentence. The docstrings of make_release.py (lines 14 and 443) say the same but are not written into release/; not changed.
- A, B: make_release.py: "which counts every number in it from the files" -> "which computes every count in it from the files" (work_alignment/README.md); "The numbers in `work_alignment/README.md` are not in that list: `make_release.py` counts them from the files" -> "The counts in ... computes them from the files" (release/README.md). Frozen set names changed to frozen_2026-12-06_v33 (README.md 3 places and the end of "Earlier frozen sets" now v32, docs/METHODS.md 2, the summary 1, make_release.py, check_supervisor_summary_numbers.py).
- Checks so far: check_outward_numbers.py 612 statements, 0 problems; summary check written to out/checks/supervisor_summary_numbers_2026-12-06_v33.md (123 of 123); make_release.py --frozen-set frozen_2026-12-06_v33: 43 files, 7 places agree, report out/checks/release_check_2026-12-06_v33.md; release/ 0 Chinese, 0 knowledge wording, no em dash; results/ clean.
- STOPPED before the frozen set and the commit: besides the frozen set names and the sentences of A and B, release/README.md changed in one more place: "latest report" now names out/checks/supervisor_summary_numbers_2026-12-06_v33.md instead of ..._v32.md (make_release.py names the latest report of the summary check, which was run again in this round because the summary changed). The instructions of this round allow no other text change, so the author is asked. Working tree left uncommitted; archive/frozen_2026-12-06_v33/ not created.
- The author agreed (2026-12-06) and set a rule for later rounds: the file name of the summary check report named in release/README.md changes with each round and is an allowed change. CLAUDE.md: header and a v33 subsection with the rule. Frozen set archive/frozen_2026-12-06_v33/: 757 rows (unchanged 743, changed 11, new 2, removed 1 carried over); project files agree with it. Local commit, not pushed.

## 2026-12-06 v34: README rewritten for a general audience

- Start: git clean at d8e47e4. Backup: out/checks/backup_2026-12-06_v34/ (README.md, make_release.py, CLAUDE.md, reorg_progress.md, docs/METHODS.md, docs/SCRIPTS.md, docs/supervisor_summary_2026-12-02.md, out/checks/check_outward_numbers.py, out/checks/check_supervisor_summary_numbers.py, release_before/).
- C (read only, before any change): 99 README anchors in out/checks/outward_number_anchors_2026-12-04_v28.csv; 29 stay in README (World regions table), 70 move to docs/PROJECT_RECORD.md.
- A, B: new README.md (general audience); docs/PROJECT_RECORD.md built by a script from the earlier README paragraphs; paragraph check out/checks/project_record_check_2026-12-06_v34.md: 46 moved identical, 10 kept identical in README, 3 differ only in the frozen set name.
- C: out/checks/make_outward_anchors_2026-12-06_v34.py wrote out/checks/outward_number_anchors_2026-12-06_v34.csv (536 = 533 from v28 + 3 new README sentences) and the not-added list (61); every v28 anchor kept with its source. check_outward_numbers.py: PROJECT_RECORD in FILES, ANCHORS v34, EXPECTED_MIN and SCALE_MIN split between README and PROJECT_RECORD, trace path as constant TRACE. 620 statements, 0 problems; METHODS 9.3 612 -> 620.
- D: make_release.py CURRENT_FROZEN, check_supervisor_summary_numbers.py doc_line sources, docs/SCRIPTS.md references and new row.
- E, F: summary check 123 of 123 (out/checks/supervisor_summary_numbers_2026-12-06_v34.md); make_release.py --frozen-set frozen_2026-12-06_v34: 43 files, 7 frozen-set places agree, Chinese 0, general knowledge 0, em dash 0; results/ unchanged; frozen set archive/frozen_2026-12-06_v34/.

## 2026-12-06 v35: links of PROJECT_RECORD, AI sentence in README

- Start: git clean at 6b59df0. Backup: out/checks/backup_2026-12-06_v35/.
- A: 10 link targets of docs/PROJECT_RECORD.md made relative to docs/; the paragraph on root-relative paths removed; the opening sentence adjusted ("below this paragraph", links and Reproducing named). B: "(kept locally, not part of the repository)" after musicbrainz-docker/. C: AI sentence at the end of "Method in brief" in README.md, pointing to METHODS 4.7.
- docs/SCRIPTS.md: PROJECT_RECORD line references 146, 94, 83 -> 144, 92, 81. Frozen set names v34 -> v35.
- Checks: outward numbers 620, 0 problems; summary 123 of 123; release 43 files, 7 places agree, Chinese 0, general knowledge 0, em dash 0; release/ changed only in frozen set names, the summary report name and MANIFEST.csv; results/ unchanged.
- G (read only): 57 of 66 commits carry Co-Authored-By (earliest 736bea6, latest 6b59df0); 0 carry Claude-Session.
- From this round, commit messages carry no Co-Authored-By or other Claude attribution line.

## 2026-12-07: Claude co-author lines removed from the commit messages

- Backup bundle E:/Corpus-Aligned-MusicBrainz_before_rewrite_2026-12-07.bundle (verified; SHA-256 45084dfc...). git filter-repo removed 57 "Co-Authored-By: Claude Opus 5.5" lines from 57 commits; 67 commits, all trees identical; origin added back. Map: docs/commit_map_2026-12-06.csv.
- Checks: outward numbers 620, 0 problems; figures 0 problems; summary check 122 of 123 (0aaca5d no longer exists after the rewrite). .claude/settings.local.json: attribution hidden for commits and PRs.

## 2026-12-07 v36: new commit ids in the outward files

- 88 old commit ids replaced by the new ones (same length) in CLAUDE.md, docs/, make_release.py and the summary check script; the record of the rewrite in CLAUDE.md keeps its 10 old ids. The notes in CLAUDE.md and PROJECT_RECORD say which files have the new ids.
- release/ rebuilt with frozen set frozen_2026-12-07_v36: README, methods and summary changed only in commit ids, the frozen set name and the summary report name; MANIFEST.csv only in their fingerprints.
- Checks: outward numbers 620, 0 problems; summary 123 of 123; figures 0 problems; no old id left in release/ or the outward files.

