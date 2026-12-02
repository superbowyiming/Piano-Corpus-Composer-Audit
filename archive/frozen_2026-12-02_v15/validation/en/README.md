# English copies of the validation tables

The tables in `validation/` hold judgements and review decisions. Several of them are written partly in Chinese. This folder holds an English copy of each table in `validation/` that contains Chinese text. The copies were made on 2026-11-25. It also holds English-only files that record sources and decisions (see "Other files" below).

**The scripts read the original tables in `validation/`, not these copies. If a copy and its original disagree, the original is authoritative.**

The English copies describe each judgement by its basis; the original records, including who made each judgement, are kept in validation/ and in the repository history.

Each copy has the same number of rows, the same row order and the same column order as its original. Column names and all Chinese text are translated into English; everything else (names, keys, MusicBrainz ids, country labels, numbers, URLs) is unchanged. The exceptions are the extra columns of the SMD and MAPS tables, the `basis` column of the MAPS table (see below) and, since 2026-12-01, the cells that named who made a judgement or gave a drafting label, which now give the basis instead (see "Sources and labels" and "Fixed translations"). Each copy keeps the encoding and line endings of its original.

## Files

| English copy | Original | SHA-256 of the original when translated (first 8 hex digits) | SHA-256 of the English copy | Rows |
|---|---|---|---|---|
| `manual_checked_vs_mb_review_r3.csv` | `validation/manual_checked_vs_mb_review_r3.csv` | 5730c937 (84913f4c before 2026-11-30) | dd343660 (9a77fcd6 and 93b3a0d1 earlier on 2026-12-01; 0d64463f before 2026-11-30) | 130 |
| `manual_checked_vs_mb_review.csv` | `validation/manual_checked_vs_mb_review.csv` | c0074352 | f0701d2f (4b72e5cd earlier on 2026-12-01; 611eefed before 2026-12-01) | 129 |
| `nationality_accuracy_judgments.csv` | `validation/nationality_accuracy_judgments.csv` | e374c915 (40397286 before 2026-11-30) | 36268c32 (b3a37cb1 before 2026-11-30) | 60 |
| `stage1_r3_review.csv` | `validation/stage1_r3_review.csv` | 0873bc2d (076255a0 before 2026-11-30) | 0d53586e (4f4f87fd earlier on 2026-12-01; b142a8e1 before 2026-12-01; 455ef480 before 2026-11-30) | 119 |
| `unmatched_audit_judgments.csv` | `validation/unmatched_audit_judgments.csv` | c0ecf5a2 | 6783cc05 | 34 |
| `smd_composers.csv` | `out/bias_chapter/new_corpora/smd_composers.csv` | 26db15fb | de347828 | 12 |
| `maps_prefixes.csv` | `out/bias_chapter/new_corpora/maps_prefixes.csv` | d14619e3 | 5b7e121f (3201a044 before 2026-11-30; c3dcdf2b before 2026-11-29) | 27 |

`validation/imslp_category_map.csv` and `validation/maestro_work_acceptance_run4.csv` contain no Chinese, so they have no copy here.

**The SMD and MAPS composer tables (added 2026-11-28).** `smd_composers.csv` and `maps_prefixes.csv` are English versions of two frozen tables in `out/bias_chapter/new_corpora/` (written by `bias_new_corpora.py`; frozen in `archive/frozen_2026-11-27/`), not of tables in `validation/`. The originals are not changed, so they keep their frozen fingerprints. Each English version has one extra last column, `author_check`, that is not in the original: "confirmed by the author 2026-11-25" for the 12 SMD rows (11 composers), "confirmed by the author 2026-11-27" for the 25 MAPS prefixes that are assigned to a composer (18 composers), and "not assigned" for the MAPS prefixes bk and br (until 2026-11-29). The column `status` of the SMD table and the column `confidence` of the MAPS table are translated as they stand in the original, which was written before the author's checks. The scripts do not read either table: the assignments used in the results are constants in `bias_new_corpora.py` (`SMD_SUGGEST`, `MAPS_PREFIX`) that name the same composers. The 18 assignments were confirmed by the author on 2026-11-27; br and bk were added and confirmed by the author on 2026-11-29; the original out/bias_chapter/new_corpora/maps_prefixes.csv is kept unchanged as the 2026-11-27 record. How the br and bk composers were identified is recorded in maps_br_bk_identification_log.md (a process record, kept in the repository at validation/en/ and not included in release/).

Wording revised on 2026-11-25: sentences that wrote MB as if it were a person were rewritten, for example "MB is a contemporary composer born in 1988" became "the MB entry is a contemporary composer born in 1988", "MB matched a Japanese band" became "the matched MB entry is a Japanese band", and "MB attaches this IMSLP link to ..." became "in MB, this IMSLP link is attached to the entry for ..." (80 cells in three copies). The originals were not changed.

What the tables are:

- `manual_checked_vs_mb_review_r3.csv`: classification of the 130 composers whose nationality in the GiantMIDI-Piano composer table disagrees with MusicBrainz nationality (used in the thesis). Each row records its reason; 12 rows were checked online on 2026-11-25 and changed by the author's decision of that day, and the facts of all reasons were later checked against the sources listed in `table7_classification_sources.csv`. The author has not confirmed it row by row.
- `manual_checked_vs_mb_review.csv`: the earlier version of the same classification (129 rows), kept for comparison.
- `nationality_accuracy_judgments.csv`: judgements on the accuracy sample of three nationality sources (MusicBrainz nationality, Wikidata citizenship, IMSLP nationality categories), 60 composers. Each judgement is based on the evidence collected for the sample in `out/bias_chapter/nationality_accuracy_sample.md` (the IMSLP composer page, the MusicBrainz entry and the Wikidata item), with the reason in the column note; the author did not check them one by one. By the author's decision of 2026-11-23 they may be used in the conference presentation in one sentence saying that the three nationality sources were accurate in the samples, and that the author agreed to their use.
- `stage1_r3_review.csv`: review table of manual reject and accept decisions applied when the r3 composer maps are read.
- `unmatched_audit_judgments.csv`: judgements on a random sample of composers not matched to MusicBrainz (34 of 200 sampled keys; the other 166 were judged "not in MusicBrainz").

Other files (English only): `web_sources_archive.csv`, `table7_classification_sources.csv`, `table7_author_corrections.csv` and `review_reversals.csv` (described in the sections below); `maps_prefixes_sources.csv` (the archived piano-midi.de pages behind each MAPS prefix); `maps_br_bk_identification_log.md` (how the composers of the MAPS prefixes br and bk were identified; a process record, not evidence, kept in the repository and not included in `release/`); `arrangement_rule_rda.md` and `two_person_pieces_rda.csv` (the RDA rule for pieces involving two people, decided by the author, and the classification of every MAESTRO, SMD and MAPS piece by it).

## Sources and labels (2026-11-30)

Earlier versions of these tables recorded the basis at first drafting. The source audit of 2026-11-28 to 2026-11-30 replaced those labels with the sources or rules given here; labels marked "no citable source yet" have none so far. Earlier versions are kept under archive/.

Changes in this folder (the audit report is `out/checks/knowledge_labels_2026-11-30.md`; the versions before the change are in `archive/knowledge_labels_pre_2026-11-30/`):

- `maps_prefixes.csv`: the column `evidence`, which recorded only the basis at drafting ("inferred: ..."), is renamed `basis`. Each value now points to the row of `maps_prefixes_sources.csv` for the prefix (and, for bk and br, to the rows of the composer claims) and to the archived piano-midi.de pages under `external/sources_2026-11-28/maps_wayback/`. This column is no longer a translation of the original's evidence column, which keeps the drafting basis. No other cell changed.
- `nationality_accuracy_judgments.csv`, line 38 (Deppen, Jessie L.): the drafting label of the note "American songwriter" is now "(no citable source yet)"; the original was changed in the same way, so the copy is still a translation of it. The judgements are unchanged.
- Not changed although they carry such a label: `stage1_r3_review.csv` line 6 (Droste-Hülshoff, Annette von; its source is `validation/review_extra_sources.csv` line 2), because `stage3_composer_master_r3.py` requires the first 111 rows of the original to equal an archived earlier version cell by cell; and `manual_checked_vs_mb_review_r3.csv` lines 128, 130 and 131 ("not checked one by one"), because `bias_nationality_comparison_r3.py` requires section 6 of its report, which prints these notes, to equal the frozen report of 2026-11-27. Changing them needs a change to those checks. Since 2026-12-01 the English copies of these rows give the source instead: line 6 points to `validation/review_extra_sources.csv` line 2, and lines 128, 130 and 131 to the lines of `table7_classification_sources.csv` that check their facts.

## Fixed translations

Each recurring Chinese value of the originals was always translated with the same English term. Because every copy has the same rows, row order and column order as its original, the original value of any cell is in the same row and column of the original file. (Until 2026-11-30 this section printed the Chinese terms next to their English translations; it now names only the English terms and the columns where they occur, so that this folder contains no Chinese text.)

Values that fill a whole cell:

| English term | Columns where it occurs (original files) |
|---|---|
| error; emigration or birthplace; historical territory; possibly a different person; uncertain | `category` of `manual_checked_vs_mb_review_r3.csv` and `manual_checked_vs_mb_review.csv` |
| high / medium / low | `confidence` of the same two tables; `confidence` (high, medium) of `maps_prefixes.csv` |
| both acceptable; neither; the GiantMIDI-Piano composer list | `follows_principle` of the same two classification tables (which side follows the nationality principle) |
| consistent; different standard; cannot judge; none | the three judgement columns of `nationality_accuracy_judgments.csv` (MusicBrainz nationality, Wikidata citizenship, IMSLP nationality category) |
| strong / weak | `imslp_evidence_strength` of `nationality_accuracy_judgments.csv` |
| sample 1 / sample 2 | `sample` of `nationality_accuracy_judgments.csv` |
| yes / very likely / possibly / cannot judge | `judgment` of `unmatched_audit_judgments.csv` |
| to be checked | `status` of `smd_composers.csv` (the author's confirmation is in the extra column `author_check`) |
| not assigned | `confidence` of `maps_prefixes.csv`, for the prefixes bk and br (assigned later, on 2026-11-29; see `author_check`) |

The copies keep the list names in use when they were made, for example "the GiantMIDI-Piano composer list" and "GiantMIDI candidate list (our 2026 re-run)"; since 2026-12-02 the documents call these lists the GiantMIDI-Piano composer table and the GiantMIDI-Piano candidate list (re-created 2026) (see `results/README.md`).

Phrases that occur inside notes, reasons and evidence:

| English term | Columns where it occurs (original files) |
|---|---|
| error | `note` of the two classification tables |
| the GiantMIDI-Piano composer list (for the project's earlier short name of this list) | `note` of the two classification tables |
| judged from the entries listed there | `evidence` of `stage1_r3_review.csv` (since 2026-12-01; until then these places named who made the judgement, see the first section) |
| facts checked against the sources listed in `table7_classification_sources.csv` lines N to M; not identified; no source found; labels checked against the sources listed in ... | `note` of the two classification tables (since 2026-12-01; the lines named are lines of `table7_classification_sources.csv` for the same composer, and for the earlier table they are those of the same row of the current table) |
| source: validation/review_extra_sources.csv line 2 | `reason` of `stage1_r3_review.csv` (line 6, since 2026-12-01; the original keeps its drafting label, see above) |
| no citable source yet | `note` of `nationality_accuracy_judgments.csv` (line 38; written in English in the original too, since 2026-11-30) |
| checked online | `note` of `manual_checked_vs_mb_review_r3.csv` and of `nationality_accuracy_judgments.csv` |
| checked | `reason` of `stage1_r3_review.csv` |
| inferred; cannot be inferred | `note` of `manual_checked_vs_mb_review_r3.csv`; `evidence` of the original `maps_prefixes.csv` (in the English copy this column is `basis` since 2026-11-30, see above) |
| not checked one by one | `note` of `manual_checked_vs_mb_review_r3.csv` until 2026-12-01 (lines 128, 130 and 131 now point to their sources) |
| judged from the report, high confidence; fairly high confidence | `reason` of `stage1_r3_review.csv` |
| GiantMIDI candidate list (our 2026 re-run) (for the project's short name "re-run list") | `note` of `unmatched_audit_judgments.csv` |

Column names. The English copies use these column names, in the column order of the originals:

- `nationality_accuracy_judgments.csv`: sample_no, sample, key, mb_nationality_judgement, wikidata_citizenship_judgement, imslp_category_judgement, imslp_evidence_strength, note (the original has Chinese names for all columns except key).
- `smd_composers.csv`: composer_spelling, files, suggested_mb_composer, mb_gid, mb_birth_death, matching_evidence, status, and the extra column author_check (the original has Chinese names for all columns except mb_gid).
- `maps_prefixes.csv`: prefix, n_piece_codes, n_recording_rows, suggested_composer, basis (evidence until 2026-11-30), confidence, piece_codes, and the extra column author_check (the original has Chinese names for its first six columns and the name piece_code for the seventh).

The other tables already have English column names.

Notes that the originals write in the first person (for example "I do not know this person") are given by their basis since 2026-12-01: "not identified; no source found" where the person was not identified, and otherwise the lines of `table7_classification_sources.csv` that check their facts; the class and the facts they state are unchanged.

## Web sources saved on 2026-11-30

`web_sources_archive.csv` (new, English only; UTF-8 with BOM, CRLF) lists every web address cited in the evidence column of `validation/stage1_r3_review.csv` (66 rows) and of `validation/pbscr_new_only_judgments.csv` (35 rows), one row per reference (109). Columns: table, key, row (line of the file, header is line 1), url (as cited), saved_file, sha256, fetched_at (UTC), http_status, supports_judgement (four values: yes, the saved page shows all the facts that the reason takes from that source; partial, it shows the key facts, such as the dates or the identity, but not every secondary fact; unclear, the key facts are not visible or the address was not fetched; no, the page contradicts the key facts) and notes. The pages were fetched on 2026-11-30, after the judgements were made, and may have changed since; addresses on cn.imslp.org and www.imslp.org were fetched at imslp.org; three addresses on other hosts were not fetched. The saved pages and the fetch script are in `external/sources_2026-11-30_docs/`. The two judgement tables themselves are unchanged.

## Sources for the classification behind table 7 (2026-11-30)

`table7_classification_sources.csv` (new, English only; UTF-8 with BOM, CRLF) has one row per fact stated in the reasons of `validation/manual_checked_vs_mb_review_r3.csv` (130 rows) and of `out/bias_chapter/giantmidi_error_side.csv` (16 rows), 695 rows in all. Columns: source_table, row (line of that file, header is line 1), key (composer name), class (category and confidence), fact, source_type (local MusicBrainz query, IMSLP page, English Wikipedia article, its category list, project data, or none), source_url_or_query, saved_file, fetched_at (UTC), supports_judgement and notes. supports_judgement: yes, the page or query states the fact; partial, it states part of it; unclear, the saved sources do not mention it; no, a saved source contradicts it; none, no source at all. Facts that carry the class are marked "Key fact." at the start of notes. Every row also has two label facts: the nationality in the GiantMIDI-Piano composer table and the MusicBrainz nationality. Statements of doubt and inferences marked as such in the reasons are not facts and have no row. The pages, the MusicBrainz queries (`mb_queries.json`), the facts (`scripts/facts.py`) and the scripts are in `external/sources_2026-11-30_table7/`; the summary by row is in `out/checks/table7_sourcing_2026-11-30.md`. The classification table and its English copy are unchanged.

### Second round (2026-11-30)

123 rows were appended to `table7_classification_sources.csv` (818 rows in all); the 695 rows of the first round are unchanged. An appended row says in notes which line it replaces: "Recheck of line N (...)" gives a new support for the fact of line N, judged again under the author's rule of 2026-11-30 (MusicBrainz alone does not support a nationality, a place of birth, residence or work, or a naturalization; dates, identity and links may rest on MusicBrainz alone) or in a second search; source_type wayback_2020 marks a recheck of the side fact of an error from the English Wikipedia page as archived near 2020-03-01; "Author correction, ... line K; replaces line N" (or "added fact") is a fact of a reason as corrected by the author. To read the current state, take each first-round fact, use its recheck if there is one, drop it if a correction replaces it, and add the corrected facts. The pages saved in this round are in `external/sources_2026-11-30_table7b/`; the summary is in `out/checks/table7_sourcing_v2_2026-11-30.md`.

`table7_author_corrections.csv` (new, English only; UTF-8 with BOM, CRLF) records the author's corrections of five reasons of the classification (Alberto Williams, André Messager, Sergei Bortkiewicz, Amy Woodforde-Finden, Victor Herbert), and of the same reasons in `out/bias_chapter/giantmidi_error_side.csv` (Williams, Messager): source_table, row, key, field, original_text, corrected_text, source_file, decided_by (the author), date. The class of each row is unchanged, and the two tables themselves are not edited; `make_results_tables.py` writes the corrected reasons of Williams and Messager into the notes of table 7.

### Third round (2026-11-30)

24 rows were appended to `table7_classification_sources.csv` (842 rows in all): notes 'City to country for line N', a new support for a fact whose place was named without its country. By the author's rule, place names are kept as written and assigned to the country they belong to today, with the assignment sourced from the MusicBrainz area hierarchy (`external/sources_2026-11-30_table7c/mb_area_queries.json`) or the place's Wikipedia article (`external/sources_2026-11-30_table7c/pages/`). Like a recheck, such a row replaces the support of line N; where several rows refer to the same line, the last one counts. Summary: `out/checks/table7_sourcing_v3_2026-11-30.md`.

### Fourth round (2026-11-30)

Five rows were appended to `table7_author_corrections.csv` (lines 9 to 13; 12 rows in all): the reasons of Erich Wolfgang Korngold and Paul Pabst now name the place then and today, and the 'now Russia' of Yury Shaporin, Vladimir Shcherbachyov and Aleksandr Veprik is split into the birthplace and the place of work, each with its country of today. 13 rows were appended to `table7_classification_sources.csv` (855 rows in all): 8 facts of these corrections and 5 facts of the new reason of row 38, Émile Wesly, which the author moved from uncertain to emigration or birthplace (the place hierarchy of Maastricht is in `out/checks/mb_area_maastricht_2026-11-30.json`). Summary: `out/checks/table7_sourcing_v4_2026-11-30.md`.

`review_reversals.csv` (new, English only; UTF-8 with BOM, CRLF; 3 rows) records rejects that the author reversed: source_table, row, key, original_decision, original_reason, original_date, new_decision, reason, source_files, decided_by (the author), date. On 2026-11-30 the author reversed the two rejects of Wesly, Émile in `validation/stage1_r3_review.csv` (lines 115 and 122, made on 2026-11-21 because the life dates differed) and the reject carried over from them in `validation/pbscr_review.csv` (line 11): the works and area of the MusicBrainz entry show the same person, and the MusicBrainz dates are not supported by archived sources (`out/checks/wesly_identity_2026-11-30.md`). The three rows were deleted from the two review tables, so the matches are used again; the first 111 rows of `validation/stage1_r3_review.csv` are unchanged. Row 38 of `manual_checked_vs_mb_review_r3.csv` and of its English copy has the new class and reason.
