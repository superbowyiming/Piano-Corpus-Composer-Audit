# 文件夹整理报告（2026-11-14）

生成时间：2026-11-14 23:17。移动清单、脚本改动和 F.1 的结果由记录文件自动生成；F.3 的比对在生成这份报告时重新算了一遍。

## 0. 结论

- 移动 46 条（其中 1 条是 V1/ 整个文件夹改名为 archive/）。没有删除任何文件，只删了 F.4 用的临时测试目录（在 Claude 的临时目录里，不在项目里）。raw/ 和 overrides/ 没有动。
- 改了 5 个脚本、59 行，只改路径，没有改任何规则和逻辑。stage2_title_parser.py 里没有路径，没有改。
- F 的四项验证全部通过：整理前的 230 个文件都在，SHA-256 不变；单元测试 84/84、15/15；阶段 2 重跑后 6 个 CSV 和整理前逐字节相同；阶段 1 测试运行的 4 个文件和正式文件相同。
- 整理前的完整快照就在这个文件夹里：根目录的 9 个 .py、CLAUDE.md、overrides/、out/（整理前的平铺结构），以及 manifest.csv。

## 1. 移动清单（原路径 → 新路径）

全部用 shell 的 mv 命令完成。每次移动前检查源文件存在、目标不存在，移动后再检查一次。
V1/ 改名为 archive/ 之后，V1/ 里其他文件的路径都是把开头的 V1/ 换成 archive/，子文件夹名字不变，所以下表只列这一条，不逐个列出。

| # | 原路径 | 新路径 |
|---|---|---|
| 1 | V1/（整个文件夹） | archive/ |
| 2 | V1/stage1_composer_alignment_stage1b.py | archive/out_stage1b/stage1_composer_alignment_stage1b.py |
| 3 | V1/build_corpus_metadata_comparison.py | archive/legacy/build_corpus_metadata_comparison.py |
| 4 | V1/musicbrainz_aligned_database_2.csv | archive/legacy/musicbrainz_aligned_database_2.csv |
| 5 | V1/raw_combined_corpus.csv | archive/legacy/raw_combined_corpus.csv |
| 6 | out/full_music_pieces_corpus.csv | archive/legacy/full_music_pieces_corpus.csv |
| 7 | out/full_music_pieces_mb_aligned.csv | archive/legacy/full_music_pieces_mb_aligned.csv |
| 8 | out/imslp_piano_solo_corpus.csv | archive/legacy/imslp_piano_solo_corpus.csv |
| 9 | out/imslp_piano_solo_mb_aligned.csv | archive/legacy/imslp_piano_solo_mb_aligned.csv |
| 10 | out/imslp_piano_solo_with_year_corpus.csv | archive/legacy/imslp_piano_solo_with_year_corpus.csv |
| 11 | out/imslp_piano_solo_with_year_mb_aligned.csv | archive/legacy/imslp_piano_solo_with_year_mb_aligned.csv |
| 12 | out/maestro-v3.0.0_corpus.csv | archive/legacy/maestro-v3.0.0_corpus.csv |
| 13 | out/maestro-v3.0.0_mb_aligned.csv | archive/legacy/maestro-v3.0.0_mb_aligned.csv |
| 14 | reshape_corpus.py | archive/legacy/reshape_corpus.py |
| 15 | align_musicbrainz.py | archive/legacy/align_musicbrainz.py |
| 16 | clean_mb_aligned_2.py | archive/legacy/clean_mb_aligned_2.py |
| 17 | out/composer_ambiguous_review.csv | out/stage1_composer/composer_ambiguous_review.csv |
| 18 | out/composer_artist_without_works_review.csv | out/stage1_composer/composer_artist_without_works_review.csv |
| 19 | out/composer_changes_1c.csv | out/stage1_composer/composer_changes_1c.csv |
| 20 | out/composer_changes_1d.csv | out/stage1_composer/composer_changes_1d.csv |
| 21 | out/composer_map_giantmidi.csv | out/stage1_composer/composer_map_giantmidi.csv |
| 22 | out/composer_map_imslp.csv | out/stage1_composer/composer_map_imslp.csv |
| 23 | out/composer_map_maestro.csv | out/stage1_composer/composer_map_maestro.csv |
| 24 | out/composer_overrides_log.csv | out/stage1_composer/composer_overrides_log.csv |
| 25 | out/composer_review_queue.csv | out/stage1_composer/composer_review_queue.csv |
| 26 | out/composer_review_queue_counts.csv | out/stage1_composer/composer_review_queue_counts.csv |
| 27 | out/composer_unmatched_candidates.csv | out/stage1_composer/composer_unmatched_candidates.csv |
| 28 | out/composer_validation.csv | out/stage1_composer/composer_validation.csv |
| 29 | out/composer_report.md | out/stage1_composer/composer_report.md |
| 30 | out/maestro_composer_review.csv | out/stage1_composer/maestro_composer_review.csv |
| 31 | out/maestro_composite_review.csv | out/stage1_composer/maestro_composite_review.csv |
| 32 | out/maestro_composite_roles.csv | out/stage1_composer/maestro_composite_roles.csv |
| 33 | out/stage1c_baseline.csv | out/stage1_composer/stage1c_baseline.csv |
| 34 | out/stage1c_summary.md | out/stage1_composer/stage1c_summary.md |
| 35 | out/stage1d_summary.md | out/stage1_composer/stage1d_summary.md |
| 36 | out/stage1d_overrides_test_input.csv | out/stage1_composer/stage1d_overrides_test_input.csv |
| 37 | out/stage1d_overrides_test_log.csv | out/stage1_composer/stage1d_overrides_test_log.csv |
| 38 | out/maestro_aligned.csv | out/stage2_work/maestro_aligned.csv |
| 39 | out/stage2_maestro_summary.md | out/stage2_work/stage2_maestro_summary.md |
| 40 | out/stage2_plan.md | out/stage2_work/stage2_plan.md |
| 41 | out/stage2_maestro_lookup.md | out/stage2_work/stage2_maestro_lookup.md |
| 42 | out/work_acceptance_sample_maestro.csv | out/stage2_work/work_acceptance_sample_maestro.csv |
| 43 | out/work_candidates_maestro.csv | out/stage2_work/work_candidates_maestro.csv |
| 44 | out/work_map_maestro.csv | out/stage2_work/work_map_maestro.csv |
| 45 | out/work_overrides_log.csv | out/stage2_work/work_overrides_log.csv |
| 46 | out/work_review_queue_maestro.csv | out/stage2_work/work_review_queue_maestro.csv |

## 2. 脚本改动

改法：在临时目录写一个补丁脚本，用 shell 运行。每一处替换都断言出现次数，全部断言通过后才写文件，写之前先在内存里编译检查语法。下表由改后的文件和快照里的原文件逐行比对生成，行号是文件里的行号（stage2_work_alignment.py 在第 33 行新增了一行，所以后面的行号比原来大 1）。

各脚本的 SHA-256：

| 脚本 | 整理前（前 8 位） | 整理后（前 8 位） | 改动 | 整理后完整值 |
|---|---|---|---|---|
| stage1_composer_alignment.py | d3579393 | 0fcf0982 | 改了 1 行 | 0fcf098269328c3b4c62f9dbe9fa399f4a283548e3a765a0e5f690afae9f0e69 |
| stage1c_baseline.py | 37b3f5f0 | ec63b023 | 改了 4 行 | ec63b023307ec6bb173b69380af4162dcfae06520a1c99e2a71d764a91e6959b |
| stage1c_summary.py | bbe2777e | 67daa66f | 改了 14 行 | 67daa66f2c50c0236e4c49d008bed6c68a3188241fac067432ae89ed2cc1ffa5 |
| stage1d_summary.py | cf45c89b | 2b58ee04 | 改了 21 行 | 2b58ee0444f8c2c1d29217786ca30b9b8f999b28b7af5345584eecc611b95444 |
| stage2_title_parser.py | f2e77ccb | f2e77ccb | 没有改 | f2e77ccba51f751ceb9c4102434534422b1abe4c20544f4aa155576ba36b0fc8 |
| stage2_work_alignment.py | 99ba7a5c | bdfa722f | 改了 19 行 | bdfa722f8a79287fcb35a3eab4a13974c25d46073e62515aa4143c9eec2a043c |

### stage1_composer_alignment.py（1 行）

| 改前行号 | 改后行号 | 改前 | 改后 |
|---|---|---|---|
| 35 | 35 | OUT_DIR = BASE_DIR / "out" | OUT_DIR = BASE_DIR / "out" / "stage1_composer" |

### stage1c_baseline.py（4 行）

| 改前行号 | 改后行号 | 改前 | 改后 |
|---|---|---|---|
| 1 | 1 | """Stage 1c baseline: statistics of the stage-1b composer maps, read from the backup in V1/out_stage1b/. | """Stage 1c baseline: statistics of the stage-1b composer maps, read from the backup in archive/out_stage1b/. |
| 3 | 3 | Writes out/stage1c_baseline.csv (long format: source, metric, value). Reads nothing from the database. | Writes out/stage1_composer/stage1c_baseline.csv (long format: source, metric, value). Reads nothing from the database. |
| 14 | 14 | BACKUP_DIR = BASE_DIR / "V1" / "out_stage1b" | BACKUP_DIR = BASE_DIR / "archive" / "out_stage1b" |
| 15 | 15 | OUT_DIR = BASE_DIR / "out" | OUT_DIR = BASE_DIR / "out" / "stage1_composer" |

### stage1c_summary.py（14 行）

| 改前行号 | 改后行号 | 改前 | 改后 |
|---|---|---|---|
| 3 | 3 | Reads the stage-1 outputs in out/, the stage-1b backup in V1/out_stage1b/, raw/ (read only) and the local | Reads the stage-1 outputs in out/stage1_composer/, the stage-1b backup in archive/out_stage1b/, raw/ (read only) and the local |
| 5 | 5 | out/stage1c_summary.md | out/stage1_composer/stage1c_summary.md |
| 6 | 6 | out/composer_changes_1c.csv | out/stage1_composer/composer_changes_1c.csv |
| 7 | 7 | out/composer_artist_without_works_review.csv | out/stage1_composer/composer_artist_without_works_review.csv |
| 36 | 36 | OUT_DIR = BASE_DIR / "out" | OUT_DIR = BASE_DIR / "out" / "stage1_composer" |
| 37 | 37 | BACKUP_DIR = BASE_DIR / "V1" / "out_stage1b" | BACKUP_DIR = BASE_DIR / "archive" / "out_stage1b" |
| 338 | 338 | f"逐个 key 比较 V1/out_stage1b/ 的旧 map 和 out/ 的新 map。有变化的 key 共 {len(changes):,} 个，全部写在 \`out/composer_changes_1c.csv\`。", | f"逐个 key 比较 archive/out_stage1b/ 的旧 map 和 out/stage1_composer/ 的新 map。有变化的 key 共 {len(changes):,} 个，全部写在 \`out/stage1_composer/composer_changes_1c.csv\`。", |
| 414 | 414 | ["指标", "重跑前（V1/out_stage1b）", "重跑后（out/）"], | ["指标", "重跑前（archive/out_stage1b）", "重跑后（out/stage1_composer/）"], |
| 439 | 439 | lines += ["", f"重跑后 *_ambiguous 合计：**{n_amb}** 个 key（所有候选见 \`out/composer_ambiguous_review.csv\`，随机 20 个见第 6 节）。", ""] | lines += ["", f"重跑后 *_ambiguous 合计：**{n_amb}** 个 key（所有候选见 \`out/stage1_composer/composer_ambiguous_review.csv\`，随机 20 个见第 6 节）。", ""] |
| 505 | 505 | f"\`out/composer_ambiguous_review.csv\` 共 {len(amb)} 行候选、{len(keys)} 个 key。下面随机抽 20 个 key（种子 {SEED}），列出全部候选；\"选中\"是当前规则选的那个（composer 作品数最多）。", ""] | f"\`out/stage1_composer/composer_ambiguous_review.csv\` 共 {len(amb)} 行候选、{len(keys)} 个 key。下面随机抽 20 个 key（种子 {SEED}），列出全部候选；\"选中\"是当前规则选的那个（composer 作品数最多）。", ""] |
| 556 | 556 | "文件：\`out/composer_artist_without_works_review.csv\`。每行是一个来源 key 和一个同名 MB artist（同名的 artist 在 composer 关系下都没有作品）。" | "文件：\`out/stage1_composer/composer_artist_without_works_review.csv\`。每行是一个来源 key 和一个同名 MB artist（同名的 artist 在 composer 关系下都没有作品）。" |
| 571 | 571 | f"- \`out/maestro_composer_review.csv\`：{len(review)} 行（composer_main 和 arranger 各算一个角色），已含 example_title、title_count 列：{'example_title' in review.columns and 'title_count' in review.columns}。", | f"- \`out/stage1_composer/maestro_composer_review.csv\`：{len(review)} 行（composer_main 和 arranger 各算一个角色），已含 example_title、title_count 列：{'example_title' in review.columns and 'title_count' in review.columns}。", |
| 572 | 572 | f"- \`out/maestro_composite_review.csv\`：{len(comp)} 个含 \" / \" 的字符串。标题示例已改为去重后的前三个不同标题。**没有自动判断谁是原作曲家。**", ""] | f"- \`out/stage1_composer/maestro_composite_review.csv\`：{len(comp)} 个含 \" / \" 的字符串。标题示例已改为去重后的前三个不同标题。**没有自动判断谁是原作曲家。**", ""] |
| 728 | 728 | f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1c_summary.py 自动生成，所有数字来自 out/ 下的文件、V1/out_stage1b/ 的备份、raw/ 和本地 MusicBrainz 库。", | f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1c_summary.py 自动生成，所有数字来自 out/stage1_composer/ 下的文件、archive/out_stage1b/ 的备份、raw/ 和本地 MusicBrainz 库。", |

### stage1d_summary.py（21 行）

| 改前行号 | 改后行号 | 改前 | 改后 |
|---|---|---|---|
| 3 | 3 | Reads the stage-1 outputs in out/ (after the stage-1d rules), the stage-1c backup in V1/out_stage1c/ and raw/ | Reads the stage-1 outputs in out/stage1_composer/ (after the stage-1d rules), the stage-1c backup in archive/out_stage1c/ and raw/ |
| 5 | 5 | out/stage1d_summary.md | out/stage1_composer/stage1d_summary.md |
| 6 | 6 | out/composer_changes_1d.csv | out/stage1_composer/composer_changes_1d.csv |
| 22 | 22 | OUT_DIR = BASE_DIR / "out" | OUT_DIR = BASE_DIR / "out" / "stage1_composer" |
| 23 | 23 | BACKUP_DIR = BASE_DIR / "V1" / "out_stage1c" | BACKUP_DIR = BASE_DIR / "archive" / "out_stage1c" |
| 24 | 24 | BACKUP_1D_DIR = BASE_DIR / "V1" / "out_stage1d"  # 1d results before the first user-confirmed revision | BACKUP_1D_DIR = BASE_DIR / "archive" / "out_stage1d"  # 1d results before the first user-confirmed revision |
| 25 | 25 | BACKUP_R2_DIR = BASE_DIR / "V1" / "out_stage1d_r2"  # results after the first revision = before the second | BACKUP_R2_DIR = BASE_DIR / "archive" / "out_stage1d_r2"  # results after the first revision = before the second |
| 117 | 117 | "\"修订前\" = V1/out_stage1d/ 里备份的 1d 结果，\"修订后\" = V1/out_stage1d_r2/（第一次修订完成时的备份，第二次修订之前）。", | "\"修订前\" = archive/out_stage1d/ 里备份的 1d 结果，\"修订后\" = archive/out_stage1d_r2/（第一次修订完成时的备份，第二次修订之前）。", |
| 213 | 213 | "Sergei Rachmaninoff / György Cziffra 当时按你的要求暂不写。写入前的文件备份在 V1/out_stage1d_r2/composer_overrides.csv。之后脚本仍然只读这个文件。", | "Sergei Rachmaninoff / György Cziffra 当时按你的要求暂不写。写入前的文件备份在 archive/out_stage1d_r2/composer_overrides.csv。之后脚本仍然只读这个文件。", |
| 215 | 215 | "composer_main 不是字符串里的人名，规则本来就允许（照常去 MB 匹配），日志里标 composer_not_in_string。追加前的文件备份在 V1/out_stage1d_r3/composer_overrides.csv。" | "composer_main 不是字符串里的人名，规则本来就允许（照常去 MB 匹配），日志里标 composer_not_in_string。追加前的文件备份在 archive/out_stage1d_r3/composer_overrides.csv。" |
| 216 | 216 | "下面的数字是第二次修订加这次补充的合计效果（修订前仍是 V1/out_stage1d_r2/）。", | "下面的数字是第二次修订加这次补充的合计效果（修订前仍是 archive/out_stage1d_r2/）。", |
| 218 | 218 | "\"修订前\" = V1/out_stage1d_r2/（第一次修订后的结果），\"修订后\" = out/。", | "\"修订前\" = archive/out_stage1d_r2/（第一次修订后的结果），\"修订后\" = out/stage1_composer/。", |
| 324 | 324 | "每条记录的处理结果写在 out/composer_overrides_log.csv。地图里新增 auto_method、auto_mb_gid 两列保存自动规则的原结果，override_decision、override_note 记录人工决定。", | "每条记录的处理结果写在 out/stage1_composer/composer_overrides_log.csv。地图里新增 auto_method、auto_mb_gid 两列保存自动规则的原结果，override_decision、override_note 记录人工决定。", |
| 342 | 342 | "也写在 out/composer_review_queue_counts.csv。", | "也写在 out/stage1_composer/composer_review_queue_counts.csv。", |
| 414 | 414 | "## 4. 复核队列（out/composer_review_queue.csv）", | "## 4. 复核队列（out/stage1_composer/composer_review_queue.csv）", |
| 441 | 441 | f"- 本次运行：读到 {len(log)} 条记录，应用 {status.get('applied', 0)} 条，未应用 {status.get('not_applied', 0)} 条（明细：out/composer_overrides_log.csv）。", | f"- 本次运行：读到 {len(log)} 条记录，应用 {status.get('applied', 0)} 条，未应用 {status.get('not_applied', 0)} 条（明细：out/stage1_composer/composer_overrides_log.csv）。", |
| 447 | 447 | f"机制测试（证据文件：out/stage1d_overrides_test_input.csv 和 out/stage1d_overrides_test_log.csv）：用 15 条测试记录跑了一次完整的阶段 1，输出写在临时目录，没有碰 out/ 的正式结果。" | f"机制测试（证据文件：out/stage1_composer/stage1d_overrides_test_input.csv 和 out/stage1_composer/stage1d_overrides_test_log.csv）：用 15 条测试记录跑了一次完整的阶段 1，输出写在临时目录，没有碰 out/stage1_composer/ 的正式结果。" |
| 556 | 556 | f"逐个 key 比较 V1/out_stage1c/ 的旧 map 和 out/ 的新 map（只看 method 和 mb_gid）。有变化的 key 共 {len(changes):,} 个，全部写在 out/composer_changes_1d.csv，" | f"逐个 key 比较 archive/out_stage1c/ 的旧 map 和 out/stage1_composer/ 的新 map（只看 method 和 mb_gid）。有变化的 key 共 {len(changes):,} 个，全部写在 out/stage1_composer/composer_changes_1d.csv，" |
| 698 | 698 | f"部分按行 {status.get('partial', 0)} 个，roles_unresolved {status.get('unresolved', 0)} 个。每个\"字符串加标题\"的最终角色在 out/maestro_composite_roles.csv。", | f"部分按行 {status.get('partial', 0)} 个，roles_unresolved {status.get('unresolved', 0)} 个。每个\"字符串加标题\"的最终角色在 out/stage1_composer/maestro_composite_roles.csv。", |
| 807 | 807 | f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1d_summary.py 自动生成。\"重跑前\"= V1/out_stage1c/ 里备份的 1c 结果，\"重跑后\"= out/ 里的新结果。", | f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1d_summary.py 自动生成。\"重跑前\"= archive/out_stage1c/ 里备份的 1c 结果，\"重跑后\"= out/stage1_composer/ 里的新结果。", |
| 820 | 820 | # first revision: before = V1/out_stage1d (1d), after = V1/out_stage1d_r2 (state right after the first revision) | # first revision: before = archive/out_stage1d (1d), after = archive/out_stage1d_r2 (state right after the first revision) |

### stage2_work_alignment.py（19 行）

| 改前行号 | 改后行号 | 改前 | 改后 |
|---|---|---|---|
| 3 | 3 | Reads: raw/maestro-v3.0.0.csv, out/maestro_composer_review.csv, out/maestro_composite_roles.csv (stage 1 results), | Reads: raw/maestro-v3.0.0.csv, out/stage1_composer/maestro_composer_review.csv, out/stage1_composer/maestro_composite_roles.csv (stage 1 results), |
| 4 | 4 | overrides/work_overrides.csv (read only), V1/stage2_r2/work_map_maestro.csv (previous run, for the before/after table) | overrides/work_overrides.csv (read only), archive/stage2_r3/work_map_maestro.csv (previous run, for the before/after table) |
| 6 | 6 | Writes (fixed names, out/): work_map_maestro.csv, maestro_aligned.csv, work_candidates_maestro.csv, | Writes (fixed names, out/stage2_work/): work_map_maestro.csv, maestro_aligned.csv, work_candidates_maestro.csv, |
| 32 | 32 | RAW_DIR, OUT_DIR = BASE_DIR / "raw", BASE_DIR / "out" | RAW_DIR, OUT_DIR = BASE_DIR / "raw", BASE_DIR / "out" / "stage2_work" |
|  | 33 | （新增的一行） | STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"  # stage 1 results (read only) |
| 34 | 35 | PREVIOUS_MAP = BASE_DIR / "V1" / "stage2_r3" / "work_map_maestro.csv"  # third run, before the second 2026-11-14 revision | PREVIOUS_MAP = BASE_DIR / "archive" / "stage2_r3" / "work_map_maestro.csv"  # third run, before the second 2026-11-14 revision |
| 572 | 573 | people_table = read_csv(OUT_DIR / "maestro_composer_review.csv").set_index("source_key") | people_table = read_csv(STAGE1_DIR / "maestro_composer_review.csv").set_index("source_key") |
| 573 | 574 | roles = read_csv(OUT_DIR / "maestro_composite_roles.csv").set_index(["canonical_composer", "canonical_title"]) | roles = read_csv(STAGE1_DIR / "maestro_composite_roles.csv").set_index(["canonical_composer", "canonical_title"]) |
| 956 | 957 | # ---- before / after (previous run = V1/stage2_r2, the second run) | # ---- before / after (previous run = archive/stage2_r3, the third run) |
| 970 | 971 | compare_lines = md_table(["项目", "第三轮（V1/stage2_r3）", "这一轮"], table) | compare_lines = md_table(["项目", "第三轮（archive/stage2_r3）", "这一轮"], table) |
| 1202 | 1203 | f"人工核对的文件：out/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：" | f"人工核对的文件：out/stage2_work/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：" |
| 1427 | 1428 | "文件：out/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。", | "文件：out/stage2_work/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。", |
| 1437 | 1438 | "- out/work_map_maestro.csv：每个组合一行，主结果。", | "- out/stage2_work/work_map_maestro.csv：每个组合一行，主结果。", |
| 1438 | 1439 | "- out/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。", | "- out/stage2_work/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。", |
| 1439 | 1440 | "- out/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。", | "- out/stage2_work/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。", |
| 1440 | 1441 | "- out/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。", | "- out/stage2_work/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。", |
| 1441 | 1442 | "- out/work_acceptance_sample_maestro.csv：验收抽样。", | "- out/stage2_work/work_acceptance_sample_maestro.csv：验收抽样。", |
| 1442 | 1443 | "- out/work_overrides_log.csv：作品层 overrides 的处理结果。", | "- out/stage2_work/work_overrides_log.csv：作品层 overrides 的处理结果。", |
| 1443 | 1444 | "- 第三轮的结果备份在 V1/stage2_r3/，第二轮在 V1/stage2_r2/，第一轮在 V1/stage2_r1/。", | "- 第三轮的结果备份在 archive/stage2_r3/，第二轮在 archive/stage2_r2/，第一轮在 archive/stage2_r1/。", |

说明：

- 每个脚本的输出目录都是开头的常量 OUT_DIR：stage1_composer_alignment.py、stage1c_baseline.py、stage1c_summary.py、stage1d_summary.py 是 out/stage1_composer/，stage2_work_alignment.py 是 out/stage2_work/。
- stage2_work_alignment.py 原来用 OUT_DIR 读阶段 1 的两个结果（maestro_composer_review.csv、maestro_composite_roles.csv）。它们现在在另一个文件夹，所以新增常量 STAGE1_DIR = out/stage1_composer/，这两处读取改用它。
- stage2_work_alignment.py 的 PREVIOUS_MAP（上一轮结果）改到 archive/stage2_r3/。这个文件不存在时，摘要第 0 节的对比会静默跳过，所以必须改对。F.3 重跑时第 0 节仍然算出"和第三轮比变化 28 个"，说明读到了。
- stage2_work_alignment.py 有两处注释原来写的是第二轮的备份（V1/stage2_r2），而代码读的是第三轮（V1/stage2_r3）。这次改路径时按代码实际读的位置写成 archive/stage2_r3（第 4 行文档说明、第 957 行注释）。这是注释，不影响运行。
- stage1c_summary.py、stage1d_summary.py 里摘要的说明文字（例如"备份在 V1/...""写在 out/..."）也一起改了路径。这两个脚本按你的要求没有运行。
- 没有改的脚本：stage2_title_parser.py（里面没有路径，SHA-256 仍是 f2e77ccb）；archive/legacy/ 的 reshape_corpus.py、align_musicbrainz.py、clean_mb_aligned_2.py（已淘汰，CLAUDE.md 规定不要在其上修补，路径仍指向旧位置，不应再运行）。

### E.3 搜索 "V1" 的结果（archive/ 以外）

- 脚本里指向 V1 的路径：0 处。唯一命中是 stage2_title_parser.py 第 377 行单元测试里的 "BWV1004"（巴赫作品号），不是路径。
- CLAUDE.md：G 步改过，现在只在说明改名的地方出现（开头说明、第 3 节第 2 条、第 4 节）。
- out/stage1_composer/stage1c_summary.md、stage1d_summary.md：整理前生成的摘要，说明文字里写着 V1/。这两个摘要这次不重跑，也没有手改（手改会让 F.1 的指纹核对失败），CLAUDE.md 第 4 节写明了读的时候怎么换。
- out/stage2_work/stage2_maestro_summary.md：E.3 时还有 V1/，F.3 重跑后已经变成 archive/。
- reorg_progress.md：这次整理的进度记录，描述了改名这件事。
- raw/ 和 out/ 的数据里的作品号：BWV1004、FWV1a、TalB SV10 之类，不是路径。
- __pycache__/ 里旧版本脚本的编译缓存，以及 musicbrainz-docker/.git 的二进制数据包。缓存在 Python 运行时自动更新，按"不删除文件"的要求没有动。

## 3. 验证（F）

### F.1 用 manifest 核对

- manifest.csv 记了整理前 raw/、overrides/、out/、V1/ 下 230 个文件（含刚复制的快照，不含 manifest.csv 自己）。
- 按移动清单算出每个文件的新路径：230 个找到且大小和 SHA-256 都相同，找不到的 0 个，SHA-256 变了的 0 个。
- 现在 raw/、overrides/、out/、archive/ 共 234 个文件 = 230 + 4。多出来的是：
  - archive/legacy/align_musicbrainz.py
  - archive/legacy/clean_mb_aligned_2.py
  - archive/legacy/reshape_corpus.py
  - archive/pre_reorg_2026-11-14/manifest.csv
  其中 3 个旧脚本原来在项目根目录（不在 manifest 统计的四个文件夹里），和快照里的副本逐个比对：align_musicbrainz.py 相同、clean_mb_aligned_2.py 相同、reshape_corpus.py 相同。
- raw/ 和 overrides/：6 个文件，文件列表和 SHA-256 与整理前完全相同。

### F.2 单元测试

- 解析函数：python stage2_title_parser.py，84/84 通过。
- 合集规则自检：导入 stage2_work_alignment 后调用 collection_rule_tests()（不连数据库，不写文件），15/15 通过。
- F.3 正式重跑时脚本自己又跑了一遍，打印的也是 84/84 和 15/15。

### F.3 正式重跑阶段 2

- 命令：python stage2_work_alignment.py（用时约 50 秒）。打印的数字和第四次运行一样：856 个组合，自动接受 690，核对 166，和第三轮比变化 28 个，五项必须为 0 的检查都是 0。
- 6 个 CSV 和快照里的同名文件比 SHA-256：

| 文件 | 整理前（前 8 位） | 重跑后（前 8 位） | 结果 |
|---|---|---|---|
| work_map_maestro.csv | 1000ef37 | 1000ef37 | 相同 |
| maestro_aligned.csv | a123dcc1 | a123dcc1 | 相同 |
| work_candidates_maestro.csv | d1059d15 | d1059d15 | 相同 |
| work_review_queue_maestro.csv | f1505bb4 | f1505bb4 | 相同 |
| work_acceptance_sample_maestro.csv | f85ef64e | f85ef64e | 相同 |
| work_overrides_log.csv | e71f5d2b | e71f5d2b | 相同 |

- 摘要 stage2_maestro_summary.md 和快照逐行比对，不同的行 12 行，全部是脚本指纹、生成时间或路径文字：

| 重跑后行号 | 整理前 | 重跑后 |
|---|---|---|
| 8 | \| stage2_work_alignment.py \| 2026-11-14 19:56:00 \| 99ba7a5c \| | \| stage2_work_alignment.py \| 2026-11-14 23:10:33 \| bdfa722f \| |
| 12 | 生成时间：2026-11-14 19:57。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。结果还没有经过人工验收，没有任何准确率数字。 | 生成时间：2026-11-14 23:12。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。结果还没有经过人工验收，没有任何准确率数字。 |
| 28 | \| 项目 \| 第三轮（V1/stage2_r3） \| 这一轮 \| | \| 项目 \| 第三轮（archive/stage2_r3） \| 这一轮 \| |
| 96 | 人工核对的文件：out/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 2 个，reject 2 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。 | 人工核对的文件：out/stage2_work/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列：我有把握的给了建议（accept 2 个，reject 2 个），其余留空。建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。 |
| 577 | 文件：out/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。 | 文件：out/stage2_work/work_acceptance_sample_maestro.csv。你说先不填，所以现在没有任何准确率数字。这个文件每次运行会被覆盖，填之前请另存一份。 |
| 626 | - out/work_map_maestro.csv：每个组合一行，主结果。 | - out/stage2_work/work_map_maestro.csv：每个组合一行，主结果。 |
| 627 | - out/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。 | - out/stage2_work/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。 |
| 628 | - out/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。 | - out/stage2_work/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。 |
| 629 | - out/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。 | - out/stage2_work/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。 |
| 630 | - out/work_acceptance_sample_maestro.csv：验收抽样。 | - out/stage2_work/work_acceptance_sample_maestro.csv：验收抽样。 |
| 631 | - out/work_overrides_log.csv：作品层 overrides 的处理结果。 | - out/stage2_work/work_overrides_log.csv：作品层 overrides 的处理结果。 |
| 632 | - 第三轮的结果备份在 V1/stage2_r3/，第二轮在 V1/stage2_r2/，第一轮在 V1/stage2_r1/。 | - 第三轮的结果备份在 archive/stage2_r3/，第二轮在 archive/stage2_r2/，第一轮在 archive/stage2_r1/。 |

- 因为 6 个 CSV 都相同，没有从快照恢复任何文件。

### F.4 阶段 1 测试运行

- 命令：python stage1_composer_alignment.py --out-dir <Claude 临时目录下的 stage1_test_reorg>（用时约 1 分半）。没有用 --overrides，读的是正式的 overrides/composer_overrides.csv（只读）。
- 测试输出和 out/stage1_composer/ 的正式文件比 SHA-256，4 个要求的文件都相同。测试运行写出的其余 10 个文件也顺带比了，同样相同。
- 比完按要求删掉了临时目录。下面是正式文件的 SHA-256（比对时测试输出的值与之相同）：

| 文件 | SHA-256 |
|---|---|
| composer_map_imslp.csv | c371063cd0ca0a370591f2f90fdadc33aa136a2fbff949b55f2c69ba4869882d |
| composer_map_maestro.csv | 2cf9fb7435a7b7d1d91a9391afd129744141b1fa36121e5e10245a4ff5d1b52b |
| composer_map_giantmidi.csv | 27660969bc7560aa9d8c8bf3cc3e0b0bff4e8eb34ba0bb3a27c58d066300e488 |
| maestro_composite_roles.csv | 4d1ec999765144b8d7be319419c96ab93d3f2c7c3fa70563ca85f67b542434f4 |

