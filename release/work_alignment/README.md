# MAESTRO work-level alignment

These two tables give, for each MAESTRO v3.0.0 recording and for each MAESTRO composer and title, the MusicBrainz work it was matched to. They are kept for later repertoire selection (purpose B) and are not used in the bias analysis or in the `results/` tables. Both are written by `stage2_work_alignment.py` in the repository root and copied here unchanged (`MANIFEST.csv` gives the source path and SHA-256 of each). This README is written by `make_release.py`, which computes every count in it from the files.

## Common terms

- **Title:** a MAESTRO composer string with a title (`canonical_composer`, `canonical_title`). The same title is played in several recordings, and matching is done once per title.
- **MusicBrainz work:** a work in a local MusicBrainz snapshot (last replication 2026-11-04), searched among the works linked to the title's composer or arranger by a composer, arranger or instrument arranger relation.
- **The author's decisions:** `validation/maestro_work_overrides.csv`, one row for each title that the author decided, made by the author on 2026-11-15 and 2026-11-16 (use_work_gid: the work named there is used; reject: no work is matched; accept: the automatic match is kept). Titles without a decision have no row there.

## maestro_aligned.csv

One row per MAESTRO recording: 1,276 rows, the same as `raw/maestro-v3.0.0.csv`, in 55 columns. Each row keeps the MAESTRO metadata and adds the match of its title.

## work_map_maestro.csv

One row per title: 856 rows, in 51 columns. The column `n_rows` gives the number of recordings of the title; the other columns are those of `maestro_aligned.csv` without the metadata of single recordings (`split`, `performance_year`, `midi_filename`, `audio_filename`, `duration`).

## Columns

- **Composer and title (both files):** `canonical_composer`, `canonical_title`. As in `raw/maestro-v3.0.0.csv`, unchanged.
- **Other MAESTRO metadata (`maestro_aligned.csv` only):** `split`, `performance_year`, `midi_filename`, `audio_filename`, `duration`. The other columns of `raw/maestro-v3.0.0.csv`, unchanged, except that `year` is renamed `performance_year` (see Years below).
- **Recordings per title (`work_map_maestro.csv` only):** `n_rows`. The number of MAESTRO recordings with this composer and title.
- **Composer and arranger:** `composer_main`, `composer_mb_gid`, `arranger`, `arranger_mb_gid`, `roles_source`, `row_type`, `is_arrangement`, `arranger_in_work_relations`. `composer_main` is the composer under whom the work is searched, `arranger` the arranger where there is one, each with its MusicBrainz artist id from the composer-level matching. `roles_source`: `single` (one person in the MAESTRO composer string), `string_override` or `title_override` (roles set by a composer-level decision in `overrides/composer_overrides.csv` for the whole string or for this title). `row_type`: `single`, `arrangement`, or `new_work_on_others_theme` (a new work on another composer's theme, such as variations). `is_arrangement`: yes or no. `arranger_in_work_relations`: for arrangements, whether the arranger is in the arranger or instrument arranger relations of the matched work (`yes`), of its parent work (`yes_on_parent`), in neither (`no`), or has no MusicBrainz id (`unknown`); empty for other rows.
- **What was read from the title:** `parsed_catalog`, `parsed_number`, `parsed_listed`, `parsed_key`, `parsed_movement`, `partial_movements`, `collection_rule`. Catalogue numbers (Op., BWV, K., D., S. and others), number, listed numbers or movements, key and movement read from the MAESTRO title by `stage2_title_parser.py`; `partial_movements` is yes when the title lists some movements of a work; `collection_rule` names the rule that turned a collection title without a catalogue number (for example WTC I) into one.
- **The matched MusicBrainz work:** `mb_work_gid`, `mb_work_name`, `mb_work_comment`, `mb_work_composer_gid`, `mb_work_composer_name`, `mb_parent_work_gid`, `mb_parent_work_name`, `mb_top_work_gid`, `mb_top_work_name`, `granularity`, `relation_used`. The work, its MusicBrainz disambiguation comment and its composers in MusicBrainz; the work it is part of (parent) and the top of that chain. `granularity`: `whole`, `part` (a movement or a piece of a collection), `partial_movements` (the title lists some movements; the whole work is matched), or empty when there is no work. `relation_used`: the MusicBrainz relation that links `composer_main` to the work (composer, arranger or instrument arranger).
- **Checks of the match:** `title_numbers`, `work_numbers`, `number_check`, `genre_check`, `work_other_arrangers`. Numbers read from the title and from the work name, and whether they agree (`number_check`); whether a genre word of the title is in the name of the work or its parent (`genre_check`, for matches by catalogue number only); arranger relations of the work held by people other than `composer_main` (`work_other_arrangers`).
- **How the match was made:** `match_method`, `match_basis`, `score_1`, `score_2`, `score_token_sort`, `score_wratio`, `fuzzy_best_text`, `n_candidates`, `cand2_gid`, `cand2_name`, `confidence`. `match_method` is the step that gave the final work (see the table below); `match_basis` adds detail. The scores belong to the title-similarity step (rapidfuzz): `score_1` is the best score (the higher of `score_token_sort` and `score_wratio`, both given), `score_2` the best score of a different work, `fuzzy_best_text` the MusicBrainz name compared. `n_candidates` and `cand2_gid`, `cand2_name` give the number of candidate works and the next one. `confidence`: `high` for an automatic match by catalogue number, collection rule or genre and key, `low` for an automatic match by title similarity, `manual` where the author's decision applies.
- **Review and decisions:** `needs_review`, `review_reason`, `auto_method`, `auto_mb_work_gid`, `override_decision`, `override_note`. `auto_method` and `auto_mb_work_gid` keep the result of the automatic rules before the author's decisions; `override_decision` and `override_note` are the decision and note of `validation/maestro_work_overrides.csv` that apply; `needs_review` and `review_reason` say whether the title is still waiting for a decision.

## How the work was matched

`mb_work_gid` is the final result. Each title was first matched automatically to a MusicBrainz work (by catalogue number, by a collection rule, by genre and key, or by title similarity). The titles that the automatic rules sent for review were then checked by the author one by one, with a decision for each; the author also decided some titles that already had an automatic match. Where the author made a decision, the decision is used. The decisions are in `validation/maestro_work_overrides.csv`: 189 titles, of which 1 accept, 23 reject, 165 use_work_gid. The other 667 titles keep the automatic match and were not checked one by one. Titles with the decision reject have no work: 23 titles (35 recordings); every other title has one. Titles still waiting for a decision: 0.

| match_method | Titles | Recordings |
|---|---|---|
| `exact_catalog` | 363 | 556 |
| `exact_catalog_dedup` | 228 | 380 |
| `override_use_work_gid` | 165 | 207 |
| `collection_map` | 34 | 43 |
| `fuzzy` | 33 | 44 |
| `override_reject` | 23 | 35 |
| `key_genre` | 9 | 10 |
| `override_accept` | 1 | 1 |

## The tag in the note column of the decisions

The `note` of a decision (in `validation/maestro_work_overrides.csv`, and as `override_note` in the two tables) may start with a tag in square brackets. The tag is copied from the confidence column of the author's checking table and records how sure the author was of each decision; one decision added later (Johannes Brahms, Intermezzos Op. 119) was written in the same form.

| Tag | Decisions |
|---|---|
| `[sure]` | 108 |
| `[pattern]` | 25 |
| `[partial]` | 11 |
| `[version]` | 5 |
| `[assumed]` | 4 |
| `[omitted_arranger]` | 2 |
| (no tag) | 34 |

## Years

`performance_year` is the year of the performance in the competition, taken from the `year` column of MAESTRO (`raw/maestro-v3.0.0.csv`; equal for all 1,276 rows, checked when this folder was written). Neither table contains the year in which a work was composed.

## Licence

`maestro_aligned.csv` contains the original metadata columns of MAESTRO v3.0.0: `canonical_composer`, `canonical_title`, `split`, `year`, `midi_filename`, `audio_filename`, `duration` (with `year` renamed `performance_year`). Licence CC BY-NC-SA 4.0: the MAESTRO dataset page says 'The dataset is made available by Google LLC under a Creative Commons Attribution Non-Commercial Share-Alike 4.0 (CC BY-NC-SA 4.0) license.' (archived: `external/sources_2026-12-02_names/pages/004_maestro_magenta.html`; listed in `sources/sources_index.csv`).
