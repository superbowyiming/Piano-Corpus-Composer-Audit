# 收尾整理第一步：项目盘点（2026-11-24）

**服务于用途 A（会议报告和博士论文语料库章节）的收尾整理。** 只读：没有删除、移动、改名任何文件，没有联网，没有动冻结数据和 raw/。这份报告由 Claude 在 scratchpad 里的一次性脚本生成（脚本不放进项目），只写了本文件和 reorg_progress.md。

- 生成时间：2026-11-24 16:26（本机时间）。
- 下文"待移目录"指 archive/superseded_2026-11-24/，"历史文件"指 docs/history.md，两者都还不存在，只在建议里用。

## A. 冻结文件

14 个冻结文件的当前文件和 archive/frozen_2026-11-21/ 里的快照各算一遍 SHA-256，28 个指纹都和 CLAUDE.md 第 0 节相同。

## B. 项目文件盘点

范围：项目根目录下除 raw/、archive/、.git/ 以外的全部文件，共 162 个，合计 85.4 MB。__pycache__/ 和 musicbrainz-docker/（另一个 git 仓库，本地 MB 的 docker 配置）只报总大小；没有虚拟环境文件夹。

| 文件夹 | 文件数 | 总大小 |
|---|---|---|
| __pycache__/ | 30 | 1.5 MB |
| musicbrainz-docker/ | 106 | 46.2 MB |

**"被谁提到"怎么查的：** 在项目根目录每个 .py 的全文里找这个文件的文件名（文件名在清单里不止一个的，比如 responses.json、meta.json，还要求同一个脚本里出现它所在的文件夹名）；.py 文件另外看有没有被别的脚本 import。CLAUDE.md 和索引是全文找文件名，索引另外按链接解析。这是文字搜索，不是运行时追踪，可能漏掉拼接出来的路径，也可能把同名文字算进去。

**类别规则：** 冻结 = CLAUDE.md 第 0 节的 14 个，加上生成它们的 5 个脚本（含写 r3 对照表的 stage1_composer_alignment_r3.py）；报告要用 = 用户 2026-11-23 决定可以用进会议报告的试探、Wikidata 稳健性检验、索引本身，以及它们的脚本和存盘回应；试探 = 规范档试探、两步新语料库和两份抽查样本；复核记录 = validation/、overrides/、各类复核清单和来历检查，以及阶段 1 现行的复核队列和日志；已被取代 = CLAUDE.md 写明已被取代、只作比较、只作参考或不再更新的；临时或中间文件 = 阶段 1 的旧对照表（r2、r3 的输入）和阶段 1 主脚本；说不清 = 用途 B 的 MAESTRO 作品层文件和项目文档、配置（不属于这几类）。分类是 Claude 按 CLAUDE.md 定的，没有逐个和你核对。

### B.1 完整清单

| 路径 | 大小（字节） | 最后修改 | 被哪些脚本提到 | CLAUDE.md | 索引 | 类别 | 备注 |
|---|---|---|---|---|---|---|---|
| .claude/settings.local.json | 628 | 2026-11-23 18:38 | 无 | 否 | 否 | 说不清 | 项目文档或配置 |
| .gitattributes | 66 | 2026-11-15 00:31 | 无 | 否 | 否 | 说不清 | 项目文档或配置 |
| .gitignore | 19 | 2026-11-15 00:39 | 无 | 否 | 否 | 说不清 | 项目文档或配置 |
| CLAUDE.md | 195,024 | 2026-11-24 00:21 | bias_authority_links.py、bias_authority_probe.py、bias_data_provenance.py、bias_era_comparison.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、stage1_composer_alignment.py、stage1_giantmidi_authors.py、stage1c_summary.py、stage2_work_alignment.py、stage3_composer_master.py | 是 | 链接 | 说不清 | 项目文档或配置 |
| README.md | 10,250 | 2026-11-18 19:18 | bias_data_provenance.py、bias_giantmidi_corpus.py、bias_new_corpora_step2.py | 是 | 提到 | 说不清 | 项目文档或配置 |
| bias_authority_links.py | 45,047 | 2026-11-22 23:18 | 无 | 是 | 否 | 试探 | 写 authority_links.md 的脚本 |
| bias_authority_probe.py | 42,071 | 2026-11-22 20:09 | bias_authority_links.py | 是 | 否 | 试探 | 写 authority_probe.md 的脚本 |
| bias_data_provenance.py | 57,187 | 2026-11-18 03:53 | bias_authority_links.py、bias_authority_probe.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_giantmidi_corpus.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_risky_matches.py、bias_unmatched_audit.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage3_composer_master_authors2022.py | 是 | 否 | 复核记录 | 写 data_provenance.md 的脚本 |
| bias_era_comparison.py | 26,300 | 2026-11-21 21:01 | bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_risky_matches.py、bias_unverified_sample.py、bias_wikidata_probe.py | 是 | 链接 | 冻结 |  |
| bias_era_year_mismatch.py | 21,074 | 2026-11-20 05:20 | bias_risky_matches.py、bias_unverified_sample.py | 是 | 否 | 复核记录 | 写 era_year_mismatch.md 的脚本 |
| bias_giantmidi_corpus.py | 29,216 | 2026-11-18 17:29 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage3_composer_master_authors2022.py | 是 | 否 | 复核记录 | 写 giantmidi_corpus.md 的脚本 |
| bias_imslp_nationality_2022.py | 21,206 | 2026-11-22 18:09 | bias_imslp_page_dates.py | 是 | 否 | 报告要用 | 写 imslp_nationality_2022.md 的脚本 |
| bias_imslp_nationality_full.py | 48,276 | 2026-11-22 17:36 | bias_authority_links.py、bias_authority_probe.py、bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_new_corpora.py、bias_new_corpora_step2.py | 是 | 否 | 报告要用 | 写 imslp_nationality_full.md 的脚本 |
| bias_imslp_nationality_probe.py | 29,048 | 2026-11-21 22:25 | bias_authority_probe.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_page_dates.py、bias_new_corpora.py、bias_new_corpora_step2.py | 是 | 否 | 报告要用 | 写 imslp_nationality_probe.md 的脚本 |
| bias_imslp_page_dates.py | 17,145 | 2026-11-22 18:53 | bias_authority_probe.py | 是 | 否 | 报告要用 | 写 imslp_page_dates.md 的脚本 |
| bias_nationality_comparison.py | 34,942 | 2026-11-18 19:26 | bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_nationality_comparison_r3.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| bias_nationality_comparison_r3.py | 54,750 | 2026-11-21 21:01 | bias_authority_probe.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、bias_wikidata_recount.py、stage1_r3_review.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| bias_new_corpora.py | 36,793 | 2026-11-23 21:15 | bias_new_corpora_step2.py | 是 | 提到 | 试探 | 写 new_corpora.md 的脚本 |
| bias_new_corpora_step2.py | 41,726 | 2026-11-24 00:20 | 无 | 是 | 提到 | 试探 | 写 new_corpora_step2.md 的脚本 |
| bias_risky_matches.py | 28,747 | 2026-11-20 18:40 | 无 | 是 | 否 | 复核记录 | 写 risky_matches.md 的脚本 |
| bias_unmatched_audit.py | 27,546 | 2026-11-18 20:24 | bias_era_year_mismatch.py、bias_risky_matches.py、bias_unverified_sample.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py | 是 | 否 | 复核记录 | 写 unmatched_audit.md 的脚本 |
| bias_unmatched_check.py | 53,283 | 2026-11-17 17:08 | bias_authority_links.py、bias_authority_probe.py、bias_data_provenance.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_giantmidi_corpus.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_new_corpora_step2.py、bias_risky_matches.py、bias_unmatched_audit.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage3_composer_master_authors2022.py | 是 | 否 | 复核记录 | 写 unmatched_check.md 的脚本 |
| bias_unverified_sample.py | 13,148 | 2026-11-20 17:35 | bias_risky_matches.py | 是 | 否 | 复核记录 | 写 unverified_matches_sample.md 的脚本 |
| bias_wikidata_birthcheck.py | 15,263 | 2026-11-21 18:39 | bias_wikidata_recount.py | 是 | 否 | 报告要用 | 写 wikidata_birthcheck.md 的脚本 |
| bias_wikidata_probe.py | 23,670 | 2026-11-20 23:33 | bias_authority_probe.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_new_corpora.py、bias_new_corpora_step2.py、bias_wikidata_birthcheck.py、bias_wikidata_recount.py | 是 | 否 | 报告要用 | 写 wikidata_probe.md 的脚本 |
| bias_wikidata_recount.py | 3,408 | 2026-11-21 22:17 | bias_authority_probe.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py | 是 | 否 | 报告要用 | 只打印的重算脚本（Wikidata 试探） |
| out/bias_chapter/authority_links.md | 25,981 | 2026-11-22 23:18 | bias_authority_links.py | 是 | 链接 | 试探 |  |
| out/bias_chapter/authority_links/loc.json | 36,822 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/loc_meta.json | 113 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/rism.json | 25,967 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/rism_meta.json | 113 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/viaf.json | 116,753 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/viaf_meta.json | 113 | 2026-11-22 23:14 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/wikidata.json | 5,111 | 2026-11-22 23:15 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_links/wikidata_meta.json | 113 | 2026-11-22 23:15 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe.md | 58,349 | 2026-11-22 20:09 | bias_authority_links.py、bias_authority_probe.py | 是 | 链接 | 试探 |  |
| out/bias_chapter/authority_probe/imslp.json | 78,465 | 2026-11-22 20:04 | bias_authority_links.py | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/imslp_meta.json | 113 | 2026-11-22 20:04 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/lobid.json | 403,790 | 2026-11-22 20:06 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/lobid_meta.json | 113 | 2026-11-22 20:06 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/viaf.json | 26,679 | 2026-11-22 20:01 | bias_authority_probe.py | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/viaf_meta.json | 509 | 2026-11-22 20:01 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/wikidata.json | 315,481 | 2026-11-22 20:07 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/authority_probe/wikidata_meta.json | 483 | 2026-11-22 20:07 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/data_provenance.md | 44,490 | 2026-11-18 03:54 | bias_data_provenance.py、bias_giantmidi_corpus.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、stage3_composer_master_authors2022.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/era_comparison.md | 21,576 | 2026-11-21 21:02 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_risky_matches.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py | 是 | 链接 | 冻结 |  |
| out/bias_chapter/era_year_mismatch.md | 38,159 | 2026-11-20 05:21 | bias_era_year_mismatch.py、stage3_composer_master_r3.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/giantmidi_corpus.md | 16,997 | 2026-11-18 17:29 | bias_giantmidi_corpus.py、bias_nationality_comparison.py、stage3_composer_master_authors2022.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/imslp_nationality_2022.md | 15,239 | 2026-11-22 18:09 | bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_new_corpora_step2.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/imslp_nationality_full.md | 36,378 | 2026-11-22 17:36 | bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/imslp_nationality_probe.md | 21,041 | 2026-11-21 22:34 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/imslp_nationality_probe/meta.json | 373 | 2026-11-21 22:34 | bias_authority_probe.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_nationality_probe/responses.json | 8,356,852 | 2026-11-21 22:34 | bias_authority_probe.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_new_corpora.py、bias_new_corpora_step2.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_nationality_probe_sample.md | 4,105 | 2026-11-21 22:34 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py | 是 | 链接 | 试探 |  |
| out/bias_chapter/imslp_page_dates.md | 17,031 | 2026-11-22 18:53 | bias_authority_probe.py、bias_imslp_page_dates.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/imslp_page_dates/meta.json | 2,611 | 2026-11-22 18:53 | bias_authority_probe.py、bias_imslp_page_dates.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_page_dates/responses.json | 41,373 | 2026-11-22 18:53 | bias_authority_probe.py、bias_imslp_page_dates.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_period_probe/meta.json | 1,825 | 2026-11-22 17:35 | bias_authority_probe.py、bias_imslp_nationality_full.py、bias_imslp_page_dates.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_period_probe/responses.json | 7,626,722 | 2026-11-22 17:35 | bias_authority_probe.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_page_dates.py、bias_new_corpora.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_period_probe/wikidata_sample_labels.json | 11,431 | 2026-11-22 17:35 | bias_imslp_nationality_full.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/imslp_period_probe/wikidata_sample_labels_meta.json | 1,292 | 2026-11-22 17:35 | bias_imslp_nationality_full.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/nationality_accuracy_sample.md | 29,853 | 2026-11-22 17:36 | bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/nationality_comparison.md | 55,951 | 2026-11-18 19:26 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_unmatched_audit.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py | 是 | 提到 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/bias_chapter/nationality_comparison_r3.md | 74,066 | 2026-11-21 21:01 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_risky_matches.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| out/bias_chapter/new_corpora.md | 29,906 | 2026-11-23 21:15 | bias_new_corpora.py、bias_new_corpora_step2.py | 是 | 链接 | 试探 |  |
| out/bias_chapter/new_corpora/maps_prefixes.csv | 4,436 | 2026-11-23 21:15 | bias_new_corpora.py | 是 | 提到 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora/pbscr_composers.csv | 501,118 | 2026-11-23 21:15 | bias_new_corpora.py | 是 | 提到 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora/smd_composers.csv | 2,061 | 2026-11-23 21:15 | bias_new_corpora.py | 是 | 链接 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora_step2.md | 32,980 | 2026-11-24 00:20 | bias_new_corpora_step2.py | 是 | 链接 | 试探 |  |
| out/bias_chapter/new_corpora_step2/maps_midi_check.csv | 3,057 | 2026-11-24 00:20 | bias_new_corpora_step2.py | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora_step2/net/gh_responses.json | 20,246,326 | 2026-11-24 00:16 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora_step2/net/pmd_responses.json | 334 | 2026-11-24 00:16 | 无 | 是 | 否 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/new_corpora_step2/pbscr_layers.csv | 369,687 | 2026-11-24 00:20 | bias_new_corpora_step2.py | 是 | 链接 | 试探 | 存盘的原始回应或中间 CSV |
| out/bias_chapter/presentation_index.md | 42,671 | 2026-11-24 00:20 | bias_new_corpora.py | 是 | 否 | 报告要用 | 报告用表索引 |
| out/bias_chapter/risky_matches.md | 95,578 | 2026-11-20 18:40 | bias_era_comparison.py、bias_nationality_comparison_r3.py、bias_risky_matches.py、stage3_composer_master_r3.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/unmatched_audit.md | 105,769 | 2026-11-18 20:26 | bias_unmatched_audit.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/unmatched_check.md | 64,760 | 2026-11-17 17:09 | bias_data_provenance.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_unmatched_audit.py、bias_unmatched_check.py、stage3_composer_master_authors2022.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/unverified_matches_sample.md | 24,355 | 2026-11-20 17:35 | bias_risky_matches.py、bias_unverified_sample.py、stage3_composer_master_r3.py | 是 | 链接 | 复核记录 |  |
| out/bias_chapter/wikidata_birthcheck.md | 12,716 | 2026-11-21 18:39 | bias_wikidata_birthcheck.py、stage3_composer_master_r3.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/wikidata_probe.md | 13,954 | 2026-11-20 23:33 | bias_wikidata_birthcheck.py、bias_wikidata_probe.py | 是 | 链接 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验） |
| out/bias_chapter/wikidata_probe/main.json | 11,880,830 | 2026-11-20 23:32 | bias_authority_probe.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_wikidata_birthcheck.py、bias_wikidata_recount.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/wikidata_probe/main_meta.json | 574 | 2026-11-20 23:32 | 无 | 否 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/wikidata_probe/sample_labels.json | 21,530 | 2026-11-20 23:32 | bias_imslp_nationality_full.py、bias_wikidata_birthcheck.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/wikidata_probe/sample_labels_meta.json | 1,274 | 2026-11-20 23:32 | bias_imslp_nationality_full.py | 是 | 否 | 报告要用 | 用户 2026-11-23 决定可以用进会议报告（或作稳健性检验）；存盘的原始回应 |
| out/bias_chapter/wikidata_probe_sample.md | 8,745 | 2026-11-20 23:33 | bias_wikidata_birthcheck.py、bias_wikidata_probe.py | 是 | 链接 | 试探 |  |
| out/cleanup_inventory_2026-11-24.md | 60,489 | 2026-11-24 16:25 | 无 | 否 | 否 | 说不清 |  |
| out/stage1_composer/composer_ambiguous_review.csv | 55,133 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_artist_without_works_review.csv | 382,315 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_changes_1c.csv | 1,205 | 2026-11-12 19:57 | stage1c_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_changes_1d.csv | 56,808 | 2026-11-12 21:49 | stage1d_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_giantmidi.csv | 3,711,460 | 2026-11-12 21:48 | bias_data_provenance.py、bias_giantmidi_corpus.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_unmatched_audit.py、bias_unmatched_check.py、stage1_composer_alignment.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_giantmidi_authors.py、stage1c_baseline.py、stage1c_summary.py、stage1d_summary.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 否 | 临时或中间文件 | 阶段 1 对照表，r2、r3 的输入 |
| out/stage1_composer/composer_map_giantmidi_authors2022.csv | 2,758,764 | 2026-11-18 17:34 | bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_giantmidi_authors.py、stage3_composer_master_authors2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_giantmidi_authors2022_check.md | 4,778 | 2026-11-18 17:34 | bias_imslp_nationality_2022.py、stage1_giantmidi_authors.py、stage3_composer_master_authors2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_giantmidi_r2.csv | 3,817,807 | 2026-11-18 22:50 | stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_giantmidi_r3.csv | 3,816,755 | 2026-11-19 16:33 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_wikidata_probe.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 链接 | 冻结 |  |
| out/stage1_composer/composer_map_imslp.csv | 1,441,063 | 2026-11-12 21:48 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_unmatched_audit.py、bias_unmatched_check.py、stage1_composer_alignment.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1c_baseline.py、stage1c_summary.py、stage1d_summary.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 否 | 临时或中间文件 | 阶段 1 对照表，r2、r3 的输入 |
| out/stage1_composer/composer_map_imslp_r2.csv | 1,495,687 | 2026-11-18 22:50 | stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_imslp_r3.csv | 1,493,559 | 2026-11-19 16:33 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_wikidata_probe.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 链接 | 冻结 |  |
| out/stage1_composer/composer_map_maestro.csv | 11,278 | 2026-11-12 21:48 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_risky_matches.py、bias_unverified_sample.py、stage1_composer_alignment.py、stage1c_baseline.py、stage1c_summary.py、stage1d_summary.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 否 | 临时或中间文件 | 阶段 1 对照表，r2、r3 的输入 |
| out/stage1_composer/composer_map_manual_checked.csv | 587,843 | 2026-11-18 22:50 | stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/composer_map_manual_checked_r3.csv | 587,700 | 2026-11-19 16:33 | bias_era_comparison.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_wikidata_probe.py、stage1_composer_alignment_r3.py、stage1_r3_review.py | 是 | 链接 | 冻结 |  |
| out/stage1_composer/composer_overrides_log.csv | 3,339 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_report.md | 17,807 | 2026-11-12 21:48 | bias_era_comparison.py、stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_review_queue.csv | 108,000 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1d_summary.py | 是 | 提到 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_review_queue_counts.csv | 715 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_unmatched_candidates.csv | 1,710,086 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/composer_validation.csv | 754,325 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/maestro_composer_review.csv | 16,007 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py、stage2_work_alignment.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/maestro_composite_review.csv | 8,174 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1c_summary.py、stage1d_summary.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/maestro_composite_roles.csv | 6,350 | 2026-11-12 21:48 | stage1_composer_alignment.py、stage1d_summary.py、stage2_work_alignment.py | 是 | 否 | 复核记录 | 阶段 1 的复核队列、日志和报告（现行） |
| out/stage1_composer/stage1_r2_report.md | 67,490 | 2026-11-18 22:50 | stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/stage1_r3_report.md | 46,099 | 2026-11-19 16:33 | bias_era_year_mismatch.py、bias_unverified_sample.py、stage1_composer_alignment_r3.py | 是 | 链接 | 复核记录 | r3 验收材料 |
| out/stage1_composer/stage1c_baseline.csv | 1,807 | 2026-11-12 19:50 | stage1c_baseline.py、stage1c_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/stage1c_summary.md | 75,469 | 2026-11-12 19:57 | stage1c_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/stage1d_overrides_test_input.csv | 1,446 | 2026-11-12 20:30 | stage1d_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/stage1d_overrides_test_log.csv | 2,501 | 2026-11-12 20:30 | stage1d_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage1_composer/stage1d_summary.md | 95,973 | 2026-11-12 21:49 | stage1d_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage2_work/acceptance_report_maestro.md | 4,448 | 2026-11-15 23:25 | stage2_acceptance_report.py、stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/maestro_aligned.csv | 997,616 | 2026-11-16 23:48 | stage2_work_alignment.py、stage3_composer_master.py、stage3_composer_master_r3.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/override_import_maestro.csv | 64,028 | 2026-11-16 17:59 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/stage2_imslp_plan.md | 34,058 | 2026-11-17 15:51 | 无 | 是 | 提到 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/stage2_maestro_lookup.md | 26,578 | 2026-11-14 23:06 | 无 | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/stage2_maestro_summary.md | 62,432 | 2026-11-16 23:48 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/stage2_plan.md | 21,177 | 2026-11-12 21:54 | 无 | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/work_acceptance_sample_maestro.csv | 24,733 | 2026-11-16 23:48 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/work_candidates_maestro.csv | 498,759 | 2026-11-16 23:48 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/work_map_maestro.csv | 521,813 | 2026-11-16 23:48 | stage2_acceptance_report.py、stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/work_overrides_log.csv | 30,337 | 2026-11-16 23:48 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage2_work/work_review_queue_maestro.csv | 321 | 2026-11-16 23:48 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| out/stage3_composer/composer_master.csv | 2,029,020 | 2026-11-17 00:47 | bias_data_provenance.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_giantmidi_corpus.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_risky_matches.py、bias_unmatched_check.py、bias_wikidata_probe.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 提到 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer/composer_master_report.md | 34,276 | 2026-11-17 00:47 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_wikidata_probe.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 提到 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer/composer_not_in_master.csv | 1,849,231 | 2026-11-17 00:47 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_wikidata_probe.py、stage3_composer_master.py、stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 提到 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer/stage3_composer_plan.md | 37,716 | 2026-11-16 23:16 | stage3_composer_master.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer_authors2022/composer_master.csv | 1,993,799 | 2026-11-18 17:35 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py、stage3_composer_master_authors2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer_authors2022/composer_master_report.md | 28,837 | 2026-11-18 17:35 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py、stage3_composer_master_authors2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer_authors2022/composer_not_in_master.csv | 1,424,990 | 2026-11-18 17:35 | stage3_composer_master_authors2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| out/stage3_composer_r3/composer_master.csv | 2,114,475 | 2026-11-21 21:00 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_risky_matches.py、bias_wikidata_probe.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| out/stage3_composer_r3/composer_master_report.md | 46,196 | 2026-11-21 21:00 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_wikidata_probe.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| out/stage3_composer_r3/composer_not_in_master.csv | 1,815,789 | 2026-11-21 21:00 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_wikidata_probe.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| overrides/composer_overrides.csv | 2,820 | 2026-11-12 21:47 | stage1_composer_alignment.py、stage1_giantmidi_authors.py、stage1d_summary.py | 是 | 提到 | 复核记录 | overrides/：人工决定，脚本只读 |
| overrides/work_overrides.csv | 27,580 | 2026-11-16 23:47 | stage2_work_alignment.py | 是 | 否 | 复核记录 | overrides/：人工决定，脚本只读 |
| reorg_progress.md | 117,196 | 2026-11-24 16:21 | 无 | 是 | 提到 | 说不清 | 项目文档或配置 |
| stage1_composer_alignment.py | 74,137 | 2026-11-14 23:10 | bias_authority_probe.py、bias_data_provenance.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_giantmidi_corpus.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_nationality_comparison.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_new_corpora_step2.py、bias_risky_matches.py、bias_unmatched_audit.py、bias_unmatched_check.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py、stage1_giantmidi_authors.py、stage1c_summary.py、stage1d_summary.py、stage2_title_parser.py、stage2_work_alignment.py、stage3_composer_master.py | 是 | 否 | 临时或中间文件 | 阶段 1 主脚本，r2、r3 导入它的函数和 DB_CONFIG |
| stage1_composer_alignment_r2.py | 53,758 | 2026-11-18 22:48 | stage1_composer_alignment_r3.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage1_composer_alignment_r3.py | 65,966 | 2026-11-19 16:29 | bias_nationality_comparison_r3.py、stage1_r3_review.py | 是 | 否 | 冻结 | 生成冻结文件的脚本（本身不在 14 个里） |
| stage1_giantmidi_authors.py | 13,086 | 2026-11-18 17:33 | bias_imslp_nationality_2022.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage1_r3_review.py | 9,276 | 2026-11-21 20:58 | bias_authority_probe.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_imslp_page_dates.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_new_corpora_step2.py、bias_risky_matches.py、bias_unverified_sample.py、bias_wikidata_birthcheck.py、bias_wikidata_probe.py、bias_wikidata_recount.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| stage1c_baseline.py | 2,262 | 2026-11-14 23:10 | stage1c_summary.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage1c_summary.py | 44,973 | 2026-11-14 23:10 | 无 | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage1d_summary.py | 61,510 | 2026-11-14 23:10 | 无 | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage2_acceptance_report.py | 7,953 | 2026-11-15 23:25 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| stage2_title_parser.py | 35,633 | 2026-11-16 17:15 | stage2_work_alignment.py | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| stage2_work_alignment.py | 110,891 | 2026-11-16 23:47 | 无 | 是 | 否 | 说不清 | 用途 B（MAESTRO 作品层，现行），不在这次的类别里 |
| stage3_composer_master.py | 50,649 | 2026-11-17 00:47 | stage3_composer_master_authors2022.py、stage3_composer_master_r3.py | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage3_composer_master_authors2022.py | 33,051 | 2026-11-18 17:35 | 无 | 是 | 否 | 已被取代 | CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新 |
| stage3_composer_master_r3.py | 48,126 | 2026-11-21 21:00 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_risky_matches.py、bias_wikidata_probe.py、stage1_r3_review.py | 是 | 链接 | 冻结 |  |
| validation/maestro_work_acceptance_run4.csv | 25,452 | 2026-11-15 23:24 | stage2_acceptance_report.py、stage2_work_alignment.py | 是 | 否 | 复核记录 | validation/：用户的复核和判断表 |
| validation/manual_checked_vs_mb_review.csv | 15,702 | 2026-11-18 19:07 | bias_nationality_comparison.py、bias_nationality_comparison_r3.py | 是 | 提到 | 复核记录 | validation/：用户的复核和判断表 |
| validation/manual_checked_vs_mb_review_r3.csv | 16,297 | 2026-11-20 17:30 | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_wikidata_probe.py | 是 | 链接 | 冻结 |  |
| validation/nationality_accuracy_judgments.csv | 5,699 | 2026-11-22 18:06 | bias_imslp_nationality_2022.py | 是 | 链接 | 复核记录 | validation/：用户的复核和判断表 |
| validation/stage1_r3_review.csv | 28,402 | 2026-11-21 20:58 | bias_era_comparison.py、bias_era_year_mismatch.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_risky_matches.py、bias_unverified_sample.py、bias_wikidata_probe.py、stage1_r3_review.py、stage3_composer_master_r3.py | 是 | 链接 | 冻结 |  |
| validation/unmatched_audit_judgments.csv | 5,987 | 2026-11-18 22:37 | stage1_composer_alignment_r2.py、stage1_composer_alignment_r3.py | 是 | 链接 | 复核记录 | validation/：用户的复核和判断表 |

类别合计：试探 33、复核记录 32、已被取代 29、报告要用 27、说不清 22、冻结 15、临时或中间文件 4。

### B.2 建议移进待移目录的文件（只列，没有动）

条件：类别是"已被取代"；不在索引的链接里；不在 validation/；不是生成冻结文件的脚本；而且提到它的脚本全都也在这张建议表里（否则移走会让还在用的脚本找不到文件）。

| 路径 | 大小（字节） | 理由 |
|---|---|---|
| out/stage1_composer/composer_changes_1c.csv | 1,205 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1c_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/composer_changes_1d.csv | 56,808 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1d_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/stage1c_baseline.csv | 1,807 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1c_baseline.py、stage1c_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/stage1c_summary.md | 75,469 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1c_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/stage1d_overrides_test_input.csv | 1,446 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1d_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/stage1d_overrides_test_log.csv | 2,501 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1d_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage1_composer/stage1d_summary.md | 95,973 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1d_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| out/stage3_composer_authors2022/composer_not_in_master.csv | 1,424,990 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage3_composer_master_authors2022.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| stage1c_baseline.py | 2,262 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：stage1c_summary.py（都在这张表里）；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| stage1c_summary.py | 44,973 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：无；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| stage1d_summary.py | 61,510 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：无；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |
| stage3_composer_master_authors2022.py | 33,051 | 已被取代（CLAUDE.md 写明已被取代或只作比较、只作参考、不再更新）；提到它的脚本：无；CLAUDE.md 提到它（多是作为证据出处，移走后要改 CLAUDE.md 里的路径） |

合计 12 个文件、1.7 MB。

注意：out/stage3_composer_authors2022/ 里只有 composer_not_in_master.csv 符合条件，同一文件夹的另外两个还被 bias_nationality_comparison_r3.py（冻结脚本）提到，所以这个文件夹不能整个移；要不要只移一个文件，等你决定。

已被取代、但因为还被在用的脚本提到而**不建议移**的：

| 路径 | 提到它的在用脚本 |
|---|---|
| bias_nationality_comparison.py | bias_imslp_nationality_2022.py、bias_imslp_nationality_full.py、bias_nationality_comparison_r3.py |
| out/bias_chapter/nationality_comparison.md | bias_nationality_comparison_r3.py、bias_unmatched_audit.py、stage1_composer_alignment_r3.py |
| out/stage1_composer/composer_map_giantmidi_authors2022.csv | bias_imslp_nationality_2022.py、bias_imslp_page_dates.py、bias_nationality_comparison_r3.py、stage1_composer_alignment_r3.py |
| out/stage1_composer/composer_map_giantmidi_authors2022_check.md | bias_imslp_nationality_2022.py |
| out/stage1_composer/composer_map_giantmidi_r2.csv | stage1_composer_alignment_r3.py、stage1_r3_review.py |
| out/stage1_composer/composer_map_imslp_r2.csv | stage1_composer_alignment_r3.py、stage1_r3_review.py |
| out/stage1_composer/composer_map_manual_checked.csv | stage1_composer_alignment_r3.py、stage1_r3_review.py |
| out/stage1_composer/stage1_r2_report.md | stage1_composer_alignment_r3.py |
| out/stage3_composer/composer_master.csv | bias_data_provenance.py、bias_era_comparison.py、bias_era_year_mismatch.py、bias_giantmidi_corpus.py、bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_new_corpora.py、bias_risky_matches.py、bias_unmatched_check.py、bias_wikidata_probe.py、stage3_composer_master_r3.py |
| out/stage3_composer/composer_master_report.md | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_nationality_comparison_r3.py、bias_wikidata_probe.py、stage3_composer_master_r3.py |
| out/stage3_composer/composer_not_in_master.csv | bias_imslp_nationality_full.py、bias_imslp_nationality_probe.py、bias_wikidata_probe.py、stage3_composer_master_r3.py |
| out/stage3_composer/stage3_composer_plan.md | stage3_composer_master.py |
| out/stage3_composer_authors2022/composer_master.csv | bias_nationality_comparison_r3.py |
| out/stage3_composer_authors2022/composer_master_report.md | bias_nationality_comparison_r3.py |
| stage1_composer_alignment_r2.py | stage1_composer_alignment_r3.py |
| stage1_giantmidi_authors.py | bias_imslp_nationality_2022.py |
| stage3_composer_master.py | stage3_composer_master_r3.py |

## C. archive/ 各子文件夹的大小和 E 盘剩余空间

| archive/ 子文件夹 | 大小 |
|---|---|
| legacy/ | 85.2 MB |
| pre_reorg_2026-11-14/ | 56.0 MB |
| frozen_2026-11-21/ | 9.7 MB |
| frozen_2026-11-20/ | 9.7 MB |
| out_stage1d_r2/ | 8.3 MB |
| out_stage1d_r3/ | 8.2 MB |
| out_stage1d/ | 8.2 MB |
| out_stage1c/ | 6.3 MB |
| review_r6_pre/ | 4.2 MB |
| review_r5_pre/ | 4.1 MB |
| review_r4_pre/ | 4.1 MB |
| stage3_r1/ | 3.8 MB |
| out_stage1b/ | 3.7 MB |
| stage2_r6/ | 2.4 MB |
| stage2_r5/ | 2.4 MB |
| stage2_r4/ | 2.3 MB |
| stage2_r3/ | 2.2 MB |
| stage2_r2/ | 2.2 MB |
| stage2_r1/ | 2.1 MB |
| new_corpora_step2_pre/ | 0.2 MB |
| new_corpora_pre/ | 0.2 MB |
| report_status_pre/ | 0.2 MB |
| presentation_index_pre/ | 0.2 MB |
| authority_links_pre/ | 0.2 MB |
| authority_probe_pre/ | 0.2 MB |
| imslp_page_dates_pre/ | 0.2 MB |
| imslp_2022_pre/ | 0.2 MB |
| imslp_full_pre/ | 0.2 MB |
| imslp_nat_probe_pre/ | 0.2 MB |
| dates_docs_pre/ | 0.2 MB |
| nationality_review_docs_pre/ | 0.2 MB |
| wikidata_probe_pre/ | 0.1 MB |
| risky_docs_pre/ | 0.1 MB |
| era_mismatch_docs_pre/ | 0.1 MB |
| era_docs_pre/ | 0.1 MB |
| stage1_r2_docs_pre/ | 0.1 MB |
| stage3_r3_docs_pre/ | 0.1 MB |
| stage1_r3_docs_pre/ | 0.1 MB |
| manual_table_docs_pre/ | 0.1 MB |
| unmatched_audit_docs_pre/ | 0.1 MB |
| authors2022_docs_pre/ | 0.1 MB |
| provenance_docs_pre/ | 0.1 MB |
| purpose_docs_pre/ | 0.1 MB |
| stage3_pre/ | 0.1 MB |
| nationality_r3_pre/ | 0.1 MB |
| stage2_pre/ | 0.0 MB |
| **合计** | 228.8 MB |

E 盘：总共 931.5 GB，已用 920.0 GB，剩余 11.5 GB。

## D. CLAUDE.md 里已被取代的历史段落（建议整段移到历史文件，一个字都不删；只列，没有动）

| 节 | 行号 | 大小（字节） | 依据 |
|---|---|---|---|
| 第二版报告（阶段 1b）的结果 | 471-490 | 2,128 | 标题写明"历史记录，已被下面 1c、1d 的快照取代" |
| 阶段 1d 结果快照（修订前 | 499-530 | 1,593 | 标题写明"已被下面'修订后'取代" |
| 阶段 1d 第一次修订后的结果快照 | 531-552 | 1,597 | 标题写明"已被下面的第二次修订取代" |
| 8.7 阶段 1c 的任务清单 | 717-749 | 4,624 | 标题写明"已完成，保留作记录" |
| 阶段 2 的 MAESTRO 第六次运行 | 932-959 | 3,213 | 标题写明"已被第七次运行取代" |
| 阶段 2 的 MAESTRO 第五次运行 | 960-966 | 747 | 标题写明"已被第六次运行取代" |
| 阶段 2 的 MAESTRO 第四次运行 | 967-978 | 1,560 | 标题写明"已被第五次运行取代" |
| 阶段 2 的 MAESTRO 第三次运行 | 979-986 | 778 | 标题写明"已被第四次运行取代" |
| 阶段 2 的 MAESTRO 第二次运行 | 987-993 | 711 | 标题写明"已被第三次运行取代" |
| 阶段 2 的 MAESTRO 第一次运行 | 994-999 | 433 | 标题写明"已被取代" |
| 第 5 节"来历和命名"里以"已被 2026-11-18 下午的决定取代"开头的一段 | 359-359 | 302 | 段首写明已被取代 |
| 第 11 节"阶段 1 修订 r2"一条 | 1058-1058 | 581 | 条末写明"已被 r3 取代，只作比较" |

CLAUDE.md 现在 193,960 字节（189.4 KB）。上面各段合计 18,267 字节，移走后约剩 171.6 KB（按字节算，没有算移走后要加的"见 docs/history.md"指引）。

另外几处只部分过时、建议你决定要不要一起移（没有算进上面的数）：第 4 节"当前使用的脚本"和"当前输出"里已被取代的条目（r2、旧总表、作者候选表（2022）、旧版国籍对比）；第 7 节"阶段 1c 结果快照"；第 10 节阶段 2 各轮修订规则（现行规则，不建议移）。

IMSLP 作曲家页创建时间那一小节（第 86-95 行）**有**写 arXiv 第一版（2020-10-11）这个上限。

## E. 含数据库密码的文件（只报文件名和行号，不显示密码）

先说明：stage1_composer_alignment.py 的 DB_CONFIG 里，密码和用户名相同，是一个全小写的常见单词，也是数据库名的一部分，所以项目里很多路径、库名、文字都含有这个词。只找这个词没有意义，这里只算**同一行里既有这个词、又有 password、passwd 或 pgpass 字样**的行（也就是作为密码写出来的地方）。范围：项目里含 archive/，不含 raw/ 和 .git/。

| 文件 | 行号 |
|---|---|
| archive/legacy/align_musicbrainz.py | 32 |
| archive/legacy/build_corpus_metadata_comparison.py | 19 |
| archive/out_stage1b/stage1_composer_alignment_stage1b.py | 24 |
| archive/out_stage1c/stage1_composer_alignment.py | 24 |
| archive/out_stage1d/stage1_composer_alignment.py | 43 |
| archive/out_stage1d_r2/stage1_composer_alignment.py | 43 |
| archive/out_stage1d_r3/stage1_composer_alignment.py | 43 |
| archive/pre_reorg_2026-11-14/align_musicbrainz.py | 32 |
| archive/pre_reorg_2026-11-14/stage1_composer_alignment.py | 43 |
| musicbrainz-docker/build/musicbrainz-dev/Dockerfile | 136 |
| musicbrainz-docker/build/musicbrainz/DBDefs.pm | 64,100 |
| musicbrainz-docker/build/musicbrainz/Dockerfile | 150 |
| musicbrainz-docker/build/sir-dev/Dockerfile | 61 |
| musicbrainz-docker/build/sir/Dockerfile | 56 |
| musicbrainz-docker/default/postgres.env | 2 |
| stage1_composer_alignment.py | 43 |

共 16 个文件：archive/ 里 9 个，musicbrainz-docker/（MB 官方 docker 配置，这个词在那里也是用户名和默认密码）里 6 个，其余 1 个。另有 13 个 __pycache__/*.pyc 二进制文件含这个词（编译缓存，没有行号）：__pycache__/bias_era_year_mismatch.cpython-313.pyc、__pycache__/bias_imslp_nationality_full.cpython-313.pyc、__pycache__/bias_new_corpora.cpython-313.pyc、__pycache__/bias_unmatched_audit.cpython-313.pyc、__pycache__/bias_unmatched_check.cpython-313.pyc、__pycache__/bias_wikidata_birthcheck.cpython-313.pyc、__pycache__/build_corpus_metadata_comparison.cpython-313.pyc、__pycache__/stage1c_summary.cpython-313.pyc、__pycache__/stage1_composer_alignment.cpython-313.pyc、__pycache__/stage1_composer_alignment_r2.cpython-313.pyc、__pycache__/stage1_composer_alignment_r3.cpython-313.pyc、__pycache__/stage2_work_alignment.cpython-313.pyc、__pycache__/stage3_composer_master.cpython-313.pyc。

git 历史：全部 9 个提交（git rev-list --all），逐个提交用 git grep 找同样的行，含这种行的提交 9 个：

| 提交 | 含密码行的已跟踪文件 |
|---|---|
| 9ce94f5 2026-11-15 Initial commit | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| f2aaf2a 2026-11-15 Create .gitignore | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| af1cbfc 2026-11-16 Manual check of Maestro | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| b0d97c0 2026-11-16 update | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| 8b4e783 2026-11-18 a | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| f4ad13c 2026-11-19 s | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| 556fd2f 2026-11-20 update | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| 75e615d 2026-11-22 s | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |
| 097595c 2026-11-24 z | archive/legacy/align_musicbrainz.py、archive/legacy/build_corpus_metadata_comparison.py、archive/out_stage1b/stage1_composer_alignment_stage1b.py、archive/out_stage1c/stage1_composer_alignment.py、archive/out_stage1d/stage1_composer_alignment.py、archive/out_stage1d_r2/stage1_composer_alignment.py、archive/out_stage1d_r3/stage1_composer_alignment.py、archive/pre_reorg_2026-11-14/align_musicbrainz.py、archive/pre_reorg_2026-11-14/stage1_composer_alignment.py、stage1_composer_alignment.py |

## F. git 现状（只读）

- HEAD：097595c8ad5f1bbac91dfb9bcc3f7cf4f245dcdc|2026-11-24 00:53:04 +1300|z。不是 b0d97c0。
- b0d97c0：b0d97c0170eae34ea3de23fa80fec24ff3845feb|2026-11-16 19:25:39 +1300|update。
- b0d97c0 之后的提交 5 个：097595c|2026-11-24|z；75e615d|2026-11-22|s；556fd2f|2026-11-20|update；f4ad13c|2026-11-19|s；8b4e783|2026-11-18|a。
- 已跟踪的文件 544 个。最近的提交：

```
097595c|2026-11-24 00:53:04 +1300|z
75e615d|2026-11-22 19:55:42 +1300|s
556fd2f|2026-11-20 06:03:28 +1300|update
f4ad13c|2026-11-19 20:50:14 +1300|s
8b4e783|2026-11-18 04:09:29 +1300|a
b0d97c0|2026-11-16 19:25:39 +1300|update
af1cbfc|2026-11-16 03:29:05 +1300|Manual check of Maestro
f2aaf2a|2026-11-15 00:39:15 +1300|Create .gitignore
9ce94f5|2026-11-15 00:31:13 +1300|Initial commit
```

- 没提交的改动（git status --porcelain -uall，相对 HEAD），按文件夹：

| 文件夹 | 改动 |
|---|---|
| out | 未跟踪 1 |
| （根目录） | 已修改 1 |

合计 2 项。

- git remote -v：`origin	https://github.com/superbowyiming/Corpus-Aligned-MusicBrainz.git (fetch)；origin	https://github.com/superbowyiming/Corpus-Aligned-MusicBrainz.git (push)`。
- .gitignore 的内容：

```
musicbrainz-docker/
```

- .gitattributes 的内容：

```
# Auto detect text files and perform LF normalization
* text=auto
```

- 没被忽略、大于 50 MB 的文件：没有。

- 本地记录的远程分支（没有联网，是上次 fetch 或 push 时的状态）：origin 097595c 2026-11-24；origin/main 097595c 2026-11-24。
- git branch -vv：* main 097595c [origin/main] z。
- HEAD 相对本地记录的 origin/main：领先 0 个提交、落后 0 个。领先 0 表示按本地记录，现在的提交都已推送过（远程现在的状态没有联网核对）。
- 已跟踪文件按顶层文件夹：archive 345、out 112、（根目录） 40、__pycache__ 30、raw 9、validation 6、overrides 2。
- b0d97c0 到 HEAD 之间已提交的改动（git diff --name-status），按文件夹：

| 文件夹 | 改动 |
|---|---|
| __pycache__ | 新增 21 |
| archive | 新增 116 |
| out | 新增 80、修改 6 |
| overrides | 修改 1 |
| raw | 新增 5 |
| validation | 新增 5 |
| （根目录） | 新增 28、修改 4 |

合计 266 个文件。

