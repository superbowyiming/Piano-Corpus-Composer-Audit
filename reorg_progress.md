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
