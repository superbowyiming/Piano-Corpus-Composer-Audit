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
