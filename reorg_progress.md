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
