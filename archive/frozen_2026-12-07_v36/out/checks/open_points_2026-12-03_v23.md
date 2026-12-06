# Round v23 (2026-12-03): the entry behind Morgan's source, its page number, and the talk references

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-03_v23.md`, `out/checks/release_check_2026-12-03_v23.md`.

## Step 0

HEAD was f182c70, the working tree clean, and all 656 rows of `archive/frozen_2026-12-03_v22/MANIFEST.csv` (655 files, 1 removed) matched the project files. `external/sources_2026-12-03_manual/` does not exist. Backup before any change: `out/checks/backup_2026-12-03_v23/` (107 files).

## A. Morgan's source

1. **Whom the quotation is about.** It is in the entry "MORGAN, Miss Maud, harpist" (saved page 001 of `external/sources_2026-12-03_table7b/`): "She is a daughter of the famous organist, George Washbourne Morgan, who was born 9th April, 1822, in Gloucester, England, and settled in New York City in 1853." The fact is about her father.
2. **Who row 120 is.** George Washbourne Morgan: name in the classification, IMSLP key "Morgan, George Washbourne" (the page heads "George Washbourne Morgan (1822 or 1823 April 9 to 10 July 1892)"), MusicBrainz match a1ca4d50-ee74-44f5-aa7d-a9f493d75307, George Washbourne Morgan, 9 April 1822 to 10 July 1892, born in Gloucester (matched through the IMSLP link of the MusicBrainz artist), and line 174 of `raw/composers_manually_checked.csv`, "George Washbourne Morgan, British, 1823, 1892". The day, month, year and birthplace of the book agree with MusicBrainz; the GiantMIDI-Piano composer table gives 1823. The English Wikipedia article on Maud Morgan also names him as her father and an organist from Gloucester.
3. **Page number.** 521 is the printed page number. The page saved in v21 transcludes `Page:Woman of the Century.djvu/526` with the page number 521; the scan page, fetched once in this round (https://en.wikisource.org/wiki/Page:Woman_of_the_Century.djvu/526, HTTP 200, `external/sources_2026-12-03_wikisource_page/pages/001_woman_of_the_century_djvu_526.html`), has the running head "MORGAN. MORRIS. 521" in its transcription. 526 is the number of the page in the djvu file. The portrait file is named "MAUD MORGAN A woman of the century (page 531 crop).jpg"; 531 is neither the printed number nor the djvu number. The saved pages do not say what it counts; that it is the page of another scan of the book is a guess and is not used. The scan page is marked proofread but not validated; the scan image itself was not looked at (it is on another host).

The title, editors, publisher and year come from the transcribed title page saved in v22; the scan page of the entry does not name them, so there is nothing that differs from the transcription.

| Place | Before | After |
|---|---|---|
| `validation/en/table7_classification_sources.csv` line 866, notes | A Woman of the Century (1893), p. 521, article on Maud Morgan, on her father (page number in the saved Wikisource page; title, editors, publisher and year in the saved title page of the book); it also says where he settled | A Woman of the Century (1893), p. 521: the fact is stated in the entry for his daughter, Maud Morgan, about her father George Washbourne Morgan (521 is the printed page number in the running head 'MORGAN. MORRIS. 521' of the saved scan page, page 526 of the djvu file; title, editors, publisher and year in the saved title page of the book); the entry also says where he settled |
| the same line, saved_file and fetched_at | two saved pages | the scan page added |
| `docs/METHODS.md` 4.7, sixth round, and `validation/en/README.md`, sixth round | p. 521, article on Maud Morgan (accessed via Wikisource, ...) | p. 521, where the fact is stated in the entry for his daughter, Maud Morgan, about her father George Washbourne Morgan (printed page number; accessed via Wikisource, ...; the scan page, ...) (in METHODS "says that her father George Washbourne Morgan" is now "says that he") |

The page number is right everywhere: p. 521 stands in the sources table (twice), in METHODS 4.7 and in validation/en/README.md; README.md, results/README.md, results/figures/README.md, METHODS 5.2, 6.2 and limitation 9 and the caption of figure 9 name the book without a page number. None of them was changed.

## B. C5, C7, C9

`external/sources_2026-12-03_manual/` does not exist: the three PDFs were not supplied ("未提供"). C5 and C7 stay "not retrieved", C9 stays "supported by the abstract only"; `docs/talk_references_2026-12-02.md` names the rounds. No manifest was written. `make_release.py` leaves the folder out of the sources index.
