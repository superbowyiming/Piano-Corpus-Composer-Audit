# 项目目录说明

博士论文钢琴曲目语料库：把 IMSLP、MAESTRO、GiantMIDI 三个来源表对齐到本地 MusicBrainz 数据库。规则、进度和数字都在 CLAUDE.md（写给 Claude 的交接文件）。这份说明 2026-11-14 整理文件夹后写成，2026-11-15、2026-11-16、2026-11-17 更新。

**现状（2026-11-16）**：MAESTRO 的作品层已经收尾，不再加规则，核对队列已清零；IMSLP 和 GiantMIDI 的作品层还没有开始。会议用的作曲家总表（阶段 3 的作曲家部分）已经生成，在 out/stage3_composer/。

## 按用途找文件（2026-11-17）

这个项目有两个用途（规则见 CLAUDE.md 第 1 节"两个用途"）。out/stage1_composer/、out/stage2_work/、out/stage3_composer/ 是流水线的步骤，两个用途共用；专为某个用途做的分析放 out/bias_chapter/（用途 A）或 out/piece_selection/（用途 B，开始时再建）。每个新报告的开头都写明服务于哪个用途。

### 用途 A：语料库偏差分析（会议论文，也是博士论文的语料库章节；有截稿日，现在优先）

需要作曲家层：每个来源有哪些作曲家，国籍近似、生卒年，覆盖率，没配上的原因。

现在做到：作曲家层对齐（阶段 1）完成；作曲家总表（阶段 3）完成，2026-11-17 做过 r1 修订；没配上作曲家的只读检查 2026-11-17 完成，里面的候选都没有采用。作曲家层复核队列还没填（随时可做）。

| 文件 | 是什么 | 现在的状态 |
|---|---|---|
| out/stage3_composer/composer_master_report.md | 作曲家总表的报告：覆盖率（两个分母，稿子用"来源全部行"那个）、国籍分布、清单、已知问题、稿子的局限说明草稿 | 现行（r1） |
| out/stage3_composer/composer_master.csv | 一位 MB 作曲家一行，7,930 行；国籍看 nationality_approx 和 nationality_note | 现行（r1） |
| out/stage3_composer/composer_not_in_master.csv | 没进总表的作曲家 key，每个一行，带原因 | 现行 |
| out/bias_chapter/unmatched_check.md | 没配上的作曲家：MB 里有没有拼写相近的人、artist_without_works 的人、配上和没配上的国籍对比 | 2026-11-17 新建；只读检查，没有改任何匹配 |
| out/bias_chapter/data_provenance.md | 原始表的来历：每个文件是什么、谁生成的；GiantMIDI 作者候选表（2022）和你的复现表（2026）的比较；国籍、生卒年错误和每人 200 行上限的原因；两个生成脚本读代码的结果 | 2026-11-18 新建；只读检查 |
| out/bias_chapter/giantmidi_corpus.md | GiantMIDI-Piano 曲目清单的重建：按作者代码的规则得到 10,855 首、2,786 位；每层筛掉多少；和作者候选表、人工核对表的关系 | 2026-11-18 新建；只读检查 |
| out/stage3_composer_authors2022/composer_master_report.md | 新的作曲家总表的报告（IMSLP、MAESTRO、GiantMIDI 作者候选表、GiantMIDI-Piano 曲目清单）：自检、分母、覆盖率、国籍分布、British 错误、人工核对表和 MB 的一致率。参考：作者候选表和重建曲目清单的结果，不作为论文数字的来源 | 2026-11-18 新建，现行 |
| out/bias_chapter/nationality_comparison.md | 论文用的国籍对比表：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）、GiantMIDI 作者人工核对的作曲家表四列，按作曲家数；另有只算有国籍的作曲家的表（2.1 节，要和主表一起看）、按行数的副表、重叠、人工核对表与 MB 不一致的分类（第 6 节，分类还没有逐条确认）和完整名单（附录 A） | 2026-11-18 下午新建，晚上加分类，现行 |
| out/stage1_composer/composer_map_imslp.csv、composer_map_maestro.csv、composer_map_giantmidi.csv | 每个来源每个作曲家 key 一行：配到 MB 的谁、方法、置信度、能不能用、没配上的原因 | 阶段 1d 第二次修订后，现行 |
| out/stage1_composer/stage1d_summary.md | 阶段 1 的摘要：覆盖率、方法、复核队列的数字 | 现行 |
| out/stage1_composer/composer_review_queue.csv | 作曲家层等你决定的 key；决定写进 overrides/composer_overrides.csv | 等你填 |
| out/stage3_composer/stage3_composer_plan.md | 作曲家总表的计划和你的决定 | 已执行 |

原始文件的来历（2026-11-18，详见 CLAUDE.md 第 5 节和 out/bias_chapter/data_provenance.md）：raw/full_music_pieces.tsv 是你 2026-09-15 用改过的 GiantMIDI dataset.py 重跑出来的候选表，叫"GiantMIDI 候选表（2026 年复现）"，不是 GiantMIDI 作者 2022 年在仓库里发布的那份，也不是 GiantMIDI-Piano 语料库；raw/imslp_piano_solo.csv 是你用 imslp_crawler.py 从 IMSLP 的 Category:For_piano 抓的，imslp_piano_solo_with_year.csv 是它 Year 非空的子集。

### 用途 B：选曲（博士论文后面的研究）

需要作品层：每一行是哪首曲子、是不是改编、创作年份，而且每一行都保留来源自己的曲名，不管 MB 配没配上。

现在做到：MAESTRO 完成并验收（第七次运行，不再加规则）；IMSLP 有计划，会议后执行；GiantMIDI 还没开始。注意：MAESTRO 的输出里还没有"创作年份"这一列，摘要 1.3 节只统计了有多少作品在 MB 里有年份。

| 文件 | 是什么 | 现在的状态 |
|---|---|---|
| out/stage2_work/maestro_aligned.csv | MAESTRO 全部 1,276 行：原来的列（包括 canonical_title）加上配到的 MB 作品、is_arrangement、粒度等 | 第七次运行，现行 |
| out/stage2_work/work_map_maestro.csv | MAESTRO 每个（作曲家, 标题）组合一行，856 个 | 第七次运行，现行 |
| out/stage2_work/stage2_maestro_summary.md | 每次运行的摘要（标题里写的"第五轮""第六次"是旧文字，实际是第七次运行） | 第七次运行 |
| out/stage2_work/acceptance_report_maestro.md | 按你的验收判断算的准确率（第四次运行，97/100） | 已验收 |
| validation/maestro_work_acceptance_run4.csv | 你亲手填的 100 个验收判断 | 只读 |
| overrides/work_overrides.csv | 你对作品层的决定 | 189 条，现行 |
| out/stage2_work/stage2_imslp_plan.md | IMSLP 作品层的计划、试跑数字和 8 个等你拍板的问题 | 会议后执行 |
| out/stage2_work/stage2_plan.md | 阶段 2 最初的计划（MAESTRO 时写的） | 历史记录 |
| （GiantMIDI 的作品层） | | 还没开始 |
| out/piece_selection/ | 用途 B 的专门分析 | 还没建 |

## 每个文件夹是什么

| 文件夹 | 说明 |
|---|---|
| raw/ | 三个来源的原始数据，只读，永远不改。 |
| overrides/ | 你的人工决定：composer_overrides.csv 是作曲家层，work_overrides.csv 是作品层。脚本只读它们。 |
| validation/ | 你亲手填的验收判断（2026-11-15 新建）。脚本只读，永远不覆盖。现在有第四次运行的验收样本 maestro_work_acceptance_run4.csv，以及人工核对表和 MB 国籍不一致的 129 位的分类表 manual_checked_vs_mb_review.csv（聊天里的 Claude 起草，你还没逐条确认；Charles Collin 一行是你查证过的）。 |
| out/stage1_composer/ | 阶段 1（作曲家层）的结果和摘要。 |
| out/stage2_work/ | 阶段 2（作品层，目前只有 MAESTRO）的结果、摘要、计划、查询记录和验收报告。 |
| out/stage3_composer/ | 阶段 3 的作曲家总表：计划、总表、报告、没进总表的作曲家清单。 |
| archive/ | 历史备份，不要修改。每次改脚本或重跑之前的备份都在这里，按阶段和轮次分文件夹。2026-11-14 之前这个文件夹叫 V1/。 |
| archive/legacy/ | 更早的旧产物和已经淘汰的旧脚本，来历不明或已被取代，不要使用。 |
| archive/pre_reorg_2026-11-14/ | 2026-11-14 整理文件夹之前的完整快照，以及整理报告 reorg_report.md。 |
| musicbrainz-docker/ | 本地 MusicBrainz 数据库的 Docker 配置。脚本要连数据库时，先打开 Docker Desktop。 |
| \_\_pycache\_\_/ | Python 自动生成的缓存，不用管。 |

根目录的文件：

- stage1_ 开头的 .py 是阶段 1 的脚本，stage2_ 开头的是阶段 2 的脚本（stage2_acceptance_report.py 只读你的验收判断，算准确率），stage3_composer_master.py 生成作曲家总表。
- CLAUDE.md 是给 Claude 的交接文件。
- reorg_progress.md 是逐步进度记录（2026-11-14 整理文件夹，2026-11-15 第五轮，2026-11-16 第六轮和阶段 3 作曲家总表）。
- README.md 就是这份说明。

## 我平时只需要打开的文件

| 文件 | 用来做什么 |
|---|---|
| out/stage3_composer/composer_master_report.md | 作曲家总表的报告：覆盖率、国籍分布、已知问题、稿子的局限说明草稿。会议稿的数字从这里取。 |
| out/stage3_composer/composer_master.csv | 作曲家总表，一位 MB 作曲家一行；国籍看 nationality_approx 和 nationality_note（2026-11-17 起，Subdivision 只原样保留 England、Flanders 等 9 个，美国的州这类上溯到国家）。 |
| out/stage2_work/stage2_maestro_summary.md | 阶段 2 每次运行的摘要，先看这个。 |
| out/stage2_work/work_review_queue_maestro.csv | 需要你核对的组合，按行数从多到少排（第七次运行后清零，只剩表头）。 |
| out/stage2_work/acceptance_report_maestro.md | 第四次运行的准确率报告（按你的验收判断算的）。 |
| overrides/work_overrides.csv | 你对作品层的决定写在这里（现在 189 条；可选列 is_arrangement 写 yes 就记为改编）。 |

这张清单会随阶段变化，换阶段时一起更新。

## 注意

- out/ 里的文件每次运行都会被覆盖。out/stage2_work/work_acceptance_sample_maestro.csv 是每轮新抽的样本，第五到第七轮的这一份都不需要填；以后要填新的样本时，填好后放进 validation/，不要留在 out/。
- 你的决定要写进 overrides/ 里的文件，不要写在 out/ 的核对队列里。
- 用 Excel 编辑 overrides/ 或 validation/ 里的文件后，要另存为"CSV UTF-8（逗号分隔）"，否则脚本读不了。
