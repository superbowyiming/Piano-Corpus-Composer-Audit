# English copies of the validation tables

The tables in `validation/` hold judgements and review decisions. Several of them are written partly in Chinese. This folder holds an English copy of each table in `validation/` that contains Chinese text. The copies were made on 2026-11-25.

**The scripts read the original tables in `validation/`, not these copies. If a copy and its original disagree, the original is authoritative.**

Each copy has the same number of rows, the same row order and the same column order as its original. Column names and all Chinese text are translated into English; everything else (names, keys, MusicBrainz ids, country labels, numbers, URLs) is unchanged. Each copy keeps the encoding and line endings of its original.

## Files

| English copy | Original | SHA-256 of the original when translated (first 8 hex digits) | SHA-256 of the English copy | Rows |
|---|---|---|---|---|
| `manual_checked_vs_mb_review_r3.csv` | `validation/manual_checked_vs_mb_review_r3.csv` | 84913f4c | 0d64463f | 130 |
| `manual_checked_vs_mb_review.csv` | `validation/manual_checked_vs_mb_review.csv` | c0074352 | 611eefed | 129 |
| `nationality_accuracy_judgments.csv` | `validation/nationality_accuracy_judgments.csv` | 40397286 | b3a37cb1 | 60 |
| `stage1_r3_review.csv` | `validation/stage1_r3_review.csv` | 076255a0 | 455ef480 | 121 |
| `unmatched_audit_judgments.csv` | `validation/unmatched_audit_judgments.csv` | c0ecf5a2 | 6783cc05 | 34 |

`validation/imslp_category_map.csv` and `validation/maestro_work_acceptance_run4.csv` contain no Chinese, so they have no copy here.

Wording revised on 2026-11-25: sentences that wrote MB as if it were a person were rewritten, for example "MB is a contemporary composer born in 1988" became "the MB entry is a contemporary composer born in 1988", "MB matched a Japanese band" became "the matched MB entry is a Japanese band", and "MB attaches this IMSLP link to ..." became "in MB, this IMSLP link is attached to the entry for ..." (80 cells in three copies). The originals were not changed.

What the tables are:

- `manual_checked_vs_mb_review_r3.csv`: classification of the 130 composers whose nationality in the GiantMIDI-Piano composer list disagrees with MusicBrainz nationality (used in the thesis). The classification was judged by Claude (in chat); 12 rows were checked online on 2026-11-25. The user has not confirmed it row by row.
- `manual_checked_vs_mb_review.csv`: the earlier version of the same classification (129 rows), kept for comparison.
- `nationality_accuracy_judgments.csv`: judgements on the accuracy sample of three nationality sources (MusicBrainz nationality, Wikidata citizenship, IMSLP nationality categories), 60 composers. Judged by Claude (in chat); the user agreed to their use but did not check them one by one.
- `stage1_r3_review.csv`: review table of manual reject and accept decisions applied when the r3 composer maps are read.
- `unmatched_audit_judgments.csv`: judgements on a random sample of composers not matched to MusicBrainz (34 of 200 sampled keys; the other 166 were judged "not in MusicBrainz").

## Fixed translations

| Chinese | English |
|---|---|
| 错误 | error |
| 移民或出生地 | emigration or birthplace |
| 历史疆域 | historical territory |
| 可能不是同一个人 | possibly a different person |
| 存疑 | uncertain |
| 高 / 中 / 低 | high / medium / low |
| 符合 | consistent |
| 标准不同 | different standard |
| 判断不了 | cannot judge |
| 无 | none |
| 强 / 弱 | strong / weak |
| 两边都行 | both acceptable |
| 两边都不对 | neither |
| 人工核对表 | the GiantMIDI-Piano composer list |
| 聊天里的 Claude | Claude (in chat) |
| 凭知识 | from general knowledge, not checked |
| 已上网查证 | checked online |

Other recurring terms:

| Chinese | English |
|---|---|
| 已查证 | checked |
| 推测 | inferred |
| 没有逐个查证 | not checked one by one |
| 据报告判断，高把握 | judged from the report, high confidence |
| 较高把握 | fairly high confidence |
| 是 / 很可能 / 可能 / 无法判断 | yes / very likely / possibly / cannot judge |
| 样本1 / 样本2 | sample 1 / sample 2 |
| GiantMIDI 候选表（2026 年复现）, 复现表 | GiantMIDI candidate list (our 2026 re-run) |

Column names of `nationality_accuracy_judgments.csv`: 样本号 sample_no; 样本 sample; MB国籍判断 mb_nationality_judgement; Wikidata公民身份判断 wikidata_citizenship_judgement; IMSLP国籍分类判断 imslp_category_judgement; IMSLP证据强弱 imslp_evidence_strength; 说明 note. The other tables already have English column names.

A note written in the first person ("I do not know this person") is the judgement of Claude (in chat), translated as written.
