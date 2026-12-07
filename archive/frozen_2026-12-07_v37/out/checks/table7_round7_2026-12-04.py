"""Seventh round of the table 7 sources (Purpose A, round v24, 2026-12-04): Martin Lazare (row 12) and the page number of row 120.

Part append adds two rows to validation/en/table7_classification_sources.csv ("Recheck of line N") from the page of Studiecentrum Vlaamse
Muziek saved in external/sources_2026-12-04_svm/, and rewrites one phrase in the note of line 866 (the author's check of the printed page
number). Every other line is kept byte for byte, and it stops if the table is not the one of round v23. What the notes say about the saved
pages is looked up in them first.
Part report writes out/checks/table7_sourcing_v7_2026-12-04.md (computed only); it is refused when that file exists or when the table is
not the one written by part append. No class is changed.

Usage (from the project root): python out/checks/table7_round7_2026-12-04.py append|report"""
import csv
import hashlib
import html
import importlib.util
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

SRC = Path("validation/en/table7_classification_sources.csv")
DIR = Path("external/sources_2026-12-04_svm")
MBQ = Path("external/sources_2026-11-30_table7/mb_queries.json")
IMSLP = Path("external/sources_2026-12-03_table7/pages/001_lazare_imslp.html")
CLASS_T, CLASS_EN = "validation/manual_checked_vs_mb_review_r3.csv", Path("validation/en/manual_checked_vs_mb_review_r3.csv")
SHA_BEFORE, N_BEFORE = "8f4618c1", 866  # table of round v23
OUT = Path("out/checks/table7_sourcing_v7_2026-12-04.md")
RULE = "(seventh round, 2026-12-04)"
OLD866 = "(521 is the printed page number in the running head 'MORGAN. MORRIS. 521' of the saved scan page, page 526 of the djvu file; "
NEW866 = ("(printed page number 521 confirmed against the scan image by the author on 3 December 2026, on Wikisource, Page:Woman_of_the_Century.djvu/526; "
          "the saved page is its transcription, with the running head 'MORGAN. MORRIS. 521'; ")


def text_of(p):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", Path(p).read_text(encoding="utf-8", errors="replace"), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def read(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def status(rows):
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.status_by_row(rows, CLASS_T), m.status_by_row(rows, "out/bias_chapter/giantmidi_error_side.csv")


def append():
    raw = SRC.read_bytes()
    assert hashlib.sha256(raw).hexdigest()[:8] == SHA_BEFORE, "refused: the table is not the one of round v23"
    rows = read(raw)
    assert len(rows) == N_BEFORE and raw.endswith(b"\r\n")
    (m,) = list(csv.DictReader(open(DIR / "manifest.csv", encoding="utf-8", newline="")))
    page = Path(m["saved_file"])
    assert m["http_status"] == "200" and hashlib.sha256(page.read_bytes()).hexdigest() == m["sha256"]
    t = text_of(page)
    assert "Lazare, Martin ° Brussel, 27/10/1829 — † Brussel, 6/08/1897" in t and "Biografie (wordt verder aangevuld) Meer lezen" in t
    assert "Componisten en uitvoerders" in t and not re.search(r"Frankrijk|Frans|Parij|France|Paris|pianist", t[t.index("Lazare, Martin °"):], re.I)
    assert '<button class="btn btn--secondary-dark" data-s-toggle-target="toggleBio">' in page.read_text(encoding="utf-8")
    i = text_of(IMSLP)
    assert "Martín Lazare (27 October 1829 — 6 August 1897)" in i and "Belgian people" in i
    (a,) = [c["artist"] for c in json.loads(MBQ.read_text(encoding="utf-8"))["composers"] if c["row"] == 12]
    assert (a["begin_date_year"], a["begin_date_month"], a["begin_date_day"], a["end_date_year"], a["end_date_month"], a["end_date_day"]) == (1829, 10, 27, 1897, 8, 6)
    for k in ("begin_area", "end_area"):
        assert [x["name"] for x in a[k]] == ["Brussels", "Belgium"]
    b51, b52 = rows[51 - 2], rows[52 - 2]
    assert (b51["fact"], b52["fact"]) == ("Belgian pianist", "active in France") and b51["key"] == b52["key"] == "Martín Lazare"
    f = lambda b: [b[k] for k in ("source_table", "row", "key", "class", "fact")]
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\r\n")
    w.writerow(f(b51) + ["IMSLP page; page of Studiecentrum Vlaamse Muziek (SVM)", f"{b51['source_url_or_query']}; {m['url']}", f"{b51['saved_file']}; {m['saved_file']}",
               f"{b51['fetched_at']}; {m['fetched_at']}", "partial",
               f"Recheck of line 51 {RULE}. Key fact. The SVM page is about the same person: it gives '° Brussel, 27/10/1829' and '† Brussel, 6/08/1897', the dates of the IMSLP page "
               "(27 October 1829, 6 August 1897) and of MusicBrainz; Brussel is in Belgium (MusicBrainz area hierarchy: Brussels < Belgium, mb_queries.json, row 12). It lists him under 'Componisten en "
               "uitvoerders' (composers and performers). Still missing: 'pianist' is on neither page. IMSLP category Belgian people. The SVM page was supplied by the author on 2026-12-03."])
    w.writerow(f(b52) + ["no citable source yet", m["url"], m["saved_file"], m["fetched_at"], "unclear",
               f"Recheck of line 52 {RULE}. Key fact. The SVM page does not name France or Paris and does not contradict the fact: its biography says only '(wordt verder aangevuld)' (to be "
               "completed), and 'Meer lezen' is a button that opens that text on the same page, not a link. The other addresses tried are listed in line 867."])
    body = raw.decode("utf-8")
    assert body.count(OLD866) == 1 and OLD866 in rows[866 - 2]["notes"] and "—" not in out.getvalue()
    SRC.write_bytes((body.replace(OLD866, NEW866) + out.getvalue()).encode("utf-8"))
    print("table now", hashlib.sha256(SRC.read_bytes()).hexdigest()[:8], len(read(SRC.read_bytes())))


def report():
    if OUT.exists():
        raise SystemExit(f"refused: {OUT} exists")
    rows = read(SRC.read_bytes())
    if len(rows) != N_BEFORE + 2:
        raise SystemExit("refused: the table is not the one of the seventh round")
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    new, side = status(rows)
    old, _ = status(rows[:N_BEFORE])
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    c1, c0, c2 = Counter(new.values()), Counter(old.values()), Counter(side.values())
    L = ["# Sources for the classification behind table 7, seventh round (2026-12-04)", "",
         "Purpose A. Written by `out/checks/table7_round7_2026-12-04.py report`; computed only. Two rows were appended to "
         f"`validation/en/table7_classification_sources.csv` (lines {N_BEFORE + 2} and {N_BEFORE + 3}), and the note of line 866 names the author's check of the printed page number. "
         "No class was changed and no status changed. Page: `external/sources_2026-12-04_svm/` (manifest.csv). Sixth round: " + ", ".join(f"{c0[k]} {k}" for k in order) + ".", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|",
         f"| classification | {len(new)} | " + " | ".join(str(c1[k]) for k in order) + " |",
         f"| GiantMIDI-side errors | {len(side)} | " + " | ".join(str(c2[k]) for k in order) + " |", "",
         "| Row | Composer | Class | Before | Now |", "|---|---|---|---|---|"]
    L += [f"| {i} | {cls[int(i)]['composer_name']} | {cls[int(i)]['category']} | {old[i]} | {new[i]} |" for i in sorted(new, key=int) if old[i] != new[i] or new[i] == "unsourced"]
    L += ["", "## Facts", "", "| Line | Row | Fact | Support | Source | Note |", "|---|---|---|---|---|---|"]
    L += [f"| {ln} | {r['row']} | {r['fact']} | {r['supports_judgement']} | {r['saved_file'] or r['source_type']} | {r['notes'].replace('|', '/')} |"
          for ln, r in enumerate(rows, 2) if ln == 866 or ln >= N_BEFORE + 2]
    L += ["", "## Table 7 counts in three versions", "", "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = [str(i) for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(new[i] == 'supported' for i in rs)} | {sum(new[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {c1['supported']} | {c1['supported'] + c1['partly supported']} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(dict(c1), dict(c2))


if __name__ == "__main__":
    {"append": append, "report": report}[sys.argv[1]]()
