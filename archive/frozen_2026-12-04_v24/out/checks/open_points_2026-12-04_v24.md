# Round v24 (2026-12-04): the page on Martín Lazare, and the author's check of Morgan's page number

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-04_v24.md`, `out/checks/release_check_2026-12-04_v24.md`. The talk references C5, C7 and C9 are checked by the author and are not part of this round.

## Step 0

HEAD was c604e21, the working tree clean, and all 663 rows of `archive/frozen_2026-12-03_v23/MANIFEST.csv` (662 files, 1 removed) matched the project files. `external/sources_2026-12-03_manual/` does not exist. Backup before any change: `out/checks/backup_2026-12-04_v24/` (106 files).

## A. Martín Lazare (table 7 row 12)

**The row.** Martín Lazare; IMSLP key "Lazare, Martín"; MusicBrainz 8ddab03b-a397-4885-97ec-98ed100150f4 (Martin Lazare, 27 October 1829 to 6 August 1897, Brussels, area Belgium; matched through the IMSLP link); class emigration or birthplace, low; reason "Belgian pianist, active in France"; GiantMIDI-Piano composer table line 1132: French, 1829, 1897.

**The page.** https://www.svm.be/componisten/lazare-martin (Studiecentrum Vlaamse Muziek), fetched 2026-12-03T10:54:51Z, HTTP 200, saved as `external/sources_2026-12-04_svm/pages/001_svm_lazare_martin.html`: "Lazare, Martin", "° Brussel, 27/10/1829", "† Brussel, 6/08/1897", "Biografie", "(wordt verder aangevuld)", in the section "Componisten en uitvoerders". "Meer lezen" is a button that opens the text on the same page (`data-s-toggle-target="toggleBio"`), so there was no second page to fetch. It is the same person: both dates equal IMSLP and MusicBrainz to the day.

| Fact the row needs | Before | What the SVM page says | Now |
|---|---|---|---|
| The GiantMIDI-Piano composer table gives French | yes (line 49) | not its subject | yes |
| The MusicBrainz nationality is Belgium | yes (line 50) | not its subject | yes |
| Belgian pianist (key fact) | partial (line 51; IMSLP category Belgian people) | born and died in Brussel (Belgium: MusicBrainz hierarchy Brussels < Belgium, mb_queries.json, row 12); listed among composers and performers; "pianist" is not on the page | partial (line 868) |
| active in France (key fact) | unclear (line 867) | neither France nor Paris is named; no contradiction | unclear, no citable source yet (line 869) |

**Status: unsourced, as before.** The rule in METHODS 4.7, in `make_results_figures.py` (table7_sourcing) and in `out/checks/check_supervisor_summary_numbers.py` calls a row partly supported only when every key fact is yes or partial; "active in France" is still unclear. The instruction of this round says partly when some of the facts are supported. Some facts were already supported before this page and the row was unsourced then; calling it partly supported now would give "unsourced" another meaning for this one row. The rule was kept and the counts are unchanged (81, 48, 1, 0); whether to change the rule is for the author to decide.

| Place | Before | After |
|---|---|---|
| `validation/en/table7_classification_sources.csv` | 866 rows | 868 rows: lines 868 (Recheck of line 51) and 869 (Recheck of line 52) |
| `docs/METHODS.md` 4.7 | six rounds | paragraph "Seventh round" added |
| `validation/en/README.md` | six rounds | section "Seventh round" added (it also names B) |
| `results/README.md`, table 7 | summaries of the six rounds ... and `table7_sourcing_v6_2026-12-03.md`, the last giving the current state | summaries of the seven rounds ... and `table7_sourcing_v7_2026-12-04.md`, the last giving the current state |
| `out/checks/check_supervisor_summary_numbers.py` | sixth round (label) | seventh round (label; expected values unchanged) |

## B. Morgan's page number

| Place | Before | After |
|---|---|---|
| `validation/en/table7_classification_sources.csv` line 866, notes | (521 is the printed page number in the running head 'MORGAN. MORRIS. 521' of the saved scan page, page 526 of the djvu file; ... | (printed page number 521 confirmed against the scan image by the author on 3 December 2026, on Wikisource, Page:Woman_of_the_Century.djvu/526; the saved page is its transcription, with the running head 'MORGAN. MORRIS. 521'; ... |

METHODS 4.7 and the sixth round of validation/en/README.md say "printed page number" and name the saved scan page, not that the number rests on the transcription only; they were not changed. The seventh round of validation/en/README.md names the author's check.

## Found, not changed

`docs/METHODS.md` section 6.2 (line 422, and the same line in release/methods/METHODS.md) says "Counted over the supported rows only, the classes are error 6, emigration or birthplace 54"; the number is 55 since round v21 (`table7_sourcing_v6_2026-12-03.md`, `table7_sourcing_v7_2026-12-04.md`; results/README.md has 55). It was not updated in v21. It is outside A and B of this round, so it was not changed.
