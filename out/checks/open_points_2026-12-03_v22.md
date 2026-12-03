# Round v22 (2026-12-03): the book behind the Wikisource page, and the talk references

Purpose A. Written by Claude Code. Checks: `out/checks/figures_check_2026-12-03_v22.md`, `out/checks/release_check_2026-12-03_v22.md`.

## Step 0

HEAD was 7409a9e, the working tree clean, and all 649 rows of `archive/frozen_2026-12-03_v21/MANIFEST.csv` (648 files, 1 removed) matched the project files. `external/sources_2026-12-03_manual/` does not exist (no file names to list). Backup before any change: `out/checks/backup_2026-12-03_v22/` (112 files).

## A. The book

The page saved in v21 gives the book's page number (521; scan page 526 of Woman of the Century.djvu) but not its editors, publisher or year. The page of the book on Wikisource was fetched once (https://en.wikisource.org/wiki/Woman_of_the_Century, HTTP 200, `external/sources_2026-12-03_wikisource/pages/001_woman_of_the_century_book.html`). Its title page reads: "A Woman of the Century. Fourteen hundred-seventy biographical sketches accompanied by portraits of leading American women in all walks of life. Edited by Frances E. Willard and Mary A. Livermore, assisted by a corps of able contributors. Buffalo, Chicago, New York: Charles Wells Moulton, 1893". No volume is named. The entry is unsigned on the saved page.

| Place | Before | After |
|---|---|---|
| validation/en/table7_classification_sources.csv line 866, source_type | Wikisource page (en) | book: A Woman of the Century, ed. Frances E. Willard and Mary A. Livermore (Buffalo, Chicago, New York: Charles Wells Moulton, 1893), p. 521; accessed via Wikisource |
| the same line, saved_file and fetched_at | the page of the entry | the page of the entry and the page of the book |
| the same line, notes | Text of 'Woman of the Century', article Maud Morgan ... Wikisource is accepted for this row | A Woman of the Century (1893), p. 521, article on Maud Morgan ... The book, accessed via Wikisource, is used for this row |
| README.md line 18; results/README.md lines 16 and 75; results/figures/README.md line 15; docs/METHODS.md 5.2, 6.2 and limitation 9 | saved IMSLP, Wikipedia and (for one fact) Wikisource pages | saved pages of IMSLP, Wikipedia and (for one fact) *A Woman of the Century* (1893, via Wikisource) |
| docs/METHODS.md 4.7, sixth round | The Wikisource text of *Woman of the Century*, article Maud Morgan, says; (Wikisource is used for this one fact, by the author's instruction) | the full citation of the book with p. 521, accessed via Wikisource, and the two saved files; (this book is used for this one fact, by the author's instruction) |
| validation/en/README.md, sixth round | with the Wikisource text of *Woman of the Century*, article Maud Morgan (source_type Wikisource page (en) ...) | the same citation and saved files (source_type names the book ...) |
| caption of figure 9 | checked against saved IMSLP, Wikipedia and Wikisource pages (places by today's country): | checked against saved pages of IMSLP, Wikipedia and A Woman of the Century (1893, via Wikisource), places by today's country: |

The supervisor summary does not mention Wikisource. Not changed: the notes of line 861 (round v20, about the search page) and of lines 652 and 814 (a Wikipedia category name), and the records of rounds v20 and v21. `table7_classification_sources.csv` has no original in `validation/`; the corresponding row of the Chinese classification tables (line 120 of `manual_checked_vs_mb_review_r3.csv`, line 123 of the earlier version) names no source (note: 生于格洛斯特，移居美国), and neither do their English copies, so there was nothing to bring in line and they were not changed.

## B. C5, C7, C9

None of the three PDFs was supplied ("未提供"). C5 and C7 stay "not retrieved", C9 stays "supported by the abstract only"; `docs/talk_references_2026-12-02.md` says so in the three rows of its summary table. No manifest was written. `make_release.py` leaves `external/sources_2026-12-03_manual/` out of the sources index.
