# 项目目录说明

博士论文钢琴曲目语料库：把 IMSLP、MAESTRO、GiantMIDI 三个来源表对齐到本地 MusicBrainz 数据库。规则、进度和数字都在 CLAUDE.md（写给 Claude 的交接文件）。这份说明 2026-11-14 整理文件夹后写成，2026-11-15、2026-11-16、2026-11-17 更新。

**现状（2026-11-16）**：MAESTRO 的作品层已经收尾，不再加规则，核对队列已清零；IMSLP 和 GiantMIDI 的作品层还没有开始。会议用的作曲家总表（阶段 3 的作曲家部分）已经生成，在 out/stage3_composer/。

## 每个文件夹是什么

| 文件夹 | 说明 |
|---|---|
| raw/ | 三个来源的原始数据，只读，永远不改。 |
| overrides/ | 你的人工决定：composer_overrides.csv 是作曲家层，work_overrides.csv 是作品层。脚本只读它们。 |
| validation/ | 你亲手填的验收判断（2026-11-15 新建）。脚本只读，永远不覆盖。现在有第四次运行的验收样本 maestro_work_acceptance_run4.csv。 |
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
