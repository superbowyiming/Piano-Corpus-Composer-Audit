# 项目目录说明

博士论文钢琴曲目语料库：把 IMSLP、MAESTRO、GiantMIDI 三个来源表对齐到本地 MusicBrainz 数据库。规则、进度和数字都在 CLAUDE.md（写给 Claude 的交接文件）。这份说明是 2026-11-14 整理文件夹后写的。

## 每个文件夹是什么

| 文件夹 | 说明 |
|---|---|
| raw/ | 三个来源的原始数据，只读，永远不改。 |
| overrides/ | 你的人工决定：composer_overrides.csv 是作曲家层，work_overrides.csv 是作品层。脚本只读它们。 |
| out/stage1_composer/ | 阶段 1（作曲家层）的结果和摘要。 |
| out/stage2_work/ | 阶段 2（作品层，目前只有 MAESTRO）的结果、摘要、计划和查询记录。 |
| archive/ | 历史备份，不要修改。每次改脚本或重跑之前的备份都在这里，按阶段和轮次分文件夹。2026-11-14 之前这个文件夹叫 V1/。 |
| archive/legacy/ | 更早的旧产物和已经淘汰的旧脚本，来历不明或已被取代，不要使用。 |
| archive/pre_reorg_2026-11-14/ | 这次整理文件夹之前的完整快照，以及整理报告 reorg_report.md。 |
| musicbrainz-docker/ | 本地 MusicBrainz 数据库的 Docker 配置。脚本要连数据库时，先打开 Docker Desktop。 |
| \_\_pycache\_\_/ | Python 自动生成的缓存，不用管。 |

根目录的文件：

- stage1_ 开头的 .py 是阶段 1 的脚本，stage2_ 开头的是阶段 2 的脚本。
- CLAUDE.md 是给 Claude 的交接文件。
- reorg_progress.md 是这次整理文件夹的逐步记录。
- README.md 就是这份说明。

## 我平时只需要打开的文件

| 文件 | 用来做什么 |
|---|---|
| out/stage2_work/stage2_maestro_summary.md | 阶段 2 每次运行的摘要，先看这个。 |
| out/stage2_work/work_review_queue_maestro.csv | 需要你核对的组合，按行数从多到少排。 |
| out/stage2_work/work_acceptance_sample_maestro.csv | 验收样本（100 个），之后填，用来算准确率。 |
| overrides/work_overrides.csv | 你对作品层的决定写在这里。 |

这张清单会随阶段变化，换阶段时一起更新。

## 注意

- out/ 里的文件每次运行都会被覆盖。要在 out/ 的 CSV 里填东西（例如验收样本），先另存一份到别处再填。
- 你的决定要写进 overrides/ 里的文件，不要写在 out/ 的核对队列里。
- 用 Excel 编辑 overrides/ 里的文件后，要另存为"CSV UTF-8（逗号分隔）"，否则脚本会停下来提示编码问题。
