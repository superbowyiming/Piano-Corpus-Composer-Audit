"""Ninth round of the table 7 sources (Purpose A, round v26, 2026-12-04): Martin Lazare (row 12).

Part apply (1) deletes the last sentence of the reason of row 12 in validation/manual_checked_vs_mb_review_r3.csv, its English copy and
out/bias_chapter/giantmidi_error_side.csv (author's instruction of 2026-12-04); (2) in validation/en/table7_classification_sources.csv marks the
two facts of that sentence (lines 876 and 885) as deleted, adds the note on the year to the rows of Parent 1907 (lines 870 to 876 and 879 to
885) and the scan page of the index to the rows of the index line (875 and 884). No other line changes and no row is removed. It stops unless
the files are those of round v25 and the counts stay the same, also when the two deleted facts are left out.
Part report writes out/checks/table7_sourcing_v9_2026-12-04.md (computed only); it is refused when that file exists.

Usage (from the project root): python out/checks/table7_round9_2026-12-04.py apply|report"""
import csv
import hashlib
import importlib.util
import io
import sys
from collections import Counter
from pathlib import Path

ZH, EN = Path("validation/manual_checked_vs_mb_review_r3.csv"), Path("validation/en/manual_checked_vs_mb_review_r3.csv")
SIDE, SRC = Path("out/bias_chapter/giantmidi_error_side.csv"), Path("validation/en/table7_classification_sources.csv")
OUT = Path("out/checks/table7_sourcing_v9_2026-12-04.md")
BEFORE = {ZH: "36f4d981", EN: "a2582b12", SIDE: "e8682c60", SRC: "429e5425"}
S_EN, S_ZH = " Apart from his studies in Paris, no source found links him to France.", "除在巴黎学习外，没有找到他和法国有关的来源。"
DELETED = "apart from his studies in Paris, no source found links him to France"
MARK = " (deleted from the reason by the author on 2026-12-04)"
YEAR = " title page undated; year taken from the archive.org item record BSG_8QSUP1226_2."
PAGE = Path("external/sources_2026-12-04_lazare/pages/007_BSG_8QSUP1226_2_n25.jpg")
PAGE_SHA, PAGE_AT = "6ed12683ca4807d3687d6076f642842d5662529413c8da83beafbcc319fdcaf2", "2026-12-03T13:15:21Z"
INDEX = (f" The line was read on the scan image in this round (not by the author): scan page n25, printed page XVIII of the alphabetical table, '170 LAZARE (Martin) 1829-1897 Belge.' "
         f"(dotted leaders left out), the same as in the OCR text. SHA-256 of the scan page n25: {PAGE_SHA}.")


def sha8(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:8]


def status(rows):
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.status_by_row(rows, ZH.as_posix()), m.status_by_row(rows, SIDE.as_posix())


def counts(rows):
    cls = {str(i): r for i, r in enumerate(csv.DictReader(open(EN, encoding="utf-8-sig", newline="")), 2)}
    new, side = status(rows)
    return Counter(new.values()), Counter(new[i] for i, r in cls.items() if r["category"] == "error"), Counter(side.values()), Counter(r["category"] for r in cls.values())


def apply():
    for p, h in BEFORE.items():
        assert sha8(p) == h, f"refused: {p} is not the one of round v25"
    assert hashlib.sha256(PAGE.read_bytes()).hexdigest() == PAGE_SHA
    raw = {p: p.read_bytes() for p in BEFORE}
    out = {}
    for p, s in ((ZH, S_ZH), (EN, S_EN), (SIDE, S_EN)):
        assert raw[p].count(s.encode("utf-8")) == 1, p
        out[p] = raw[p].replace(s.encode("utf-8"), b"")
    rows = list(csv.reader(io.StringIO(raw[SRC].decode("utf-8-sig"), newline="")))
    lines = raw[SRC].split(b"\r\n")
    assert len(rows) == 886 and len(lines) == 887 and lines[-1] == b""
    col = {k: i for i, k in enumerate(rows[0])}
    n_all = []
    for ln in list(range(870, 877)) + list(range(879, 886)):
        r = rows[ln - 1]
        assert r[col["key"]] == "Martín Lazare" and "Parent" in r[col["source_type"]], ln
        if ln in (876, 885):
            assert r[col["fact"]] == DELETED, ln
            r[col["fact"]] += MARK
            i = r[col["notes"]].index(" Counted as yes because")
            r[col["notes"]] = r[col["notes"]][:i] + " The sentence is no longer part of the reason; the row is kept as a record, and the status of row 12 is the same with and without it."
        if ln in (875, 884):
            assert r[col["fact"]] == 'the book\'s index lists him as "Belge"', ln
            r[col["notes"]] = r[col["notes"]].rstrip(".") + "." + INDEX
            r[col["saved_file"]] += "; " + PAGE.as_posix()
            r[col["fetched_at"]] += "; " + PAGE_AT
            r[col["source_url_or_query"]] += "; https://archive.org/download/BSG_8QSUP1226_2/page/n25.jpg"
        r[col["notes"]] = r[col["notes"]].rstrip(".") + "." + YEAR
        b = io.StringIO(newline="")
        csv.writer(b, lineterminator="\r\n").writerow(r)
        lines[ln - 1] = b.getvalue()[:-2].encode("utf-8")
        n_all.append(ln)
    out[SRC] = b"\r\n".join(lines)
    assert "\u2014" not in "".join(l.decode("utf-8") for i, l in enumerate(lines, 1) if i in n_all)
    for p, b in out.items():
        p.write_bytes(b)
    new = list(csv.DictReader(open(SRC, encoding="utf-8-sig", newline="")))
    want = ({"supported": 82, "partly supported": 48}, {"supported": 7, "partly supported": 10}, {"supported": 7, "partly supported": 10})
    for rs in (new, [r for r in new if MARK not in r["fact"]]):
        c = counts(rs)
        if tuple(dict(x) for x in c[:3]) != want:
            for p, b in raw.items():
                p.write_bytes(b)
            raise SystemExit(f"refused: counts {c}; the files were put back")
    for p in out:
        print(p.as_posix(), "now", sha8(p))
    print("lines changed in the sources table:", n_all)


def report():
    if OUT.exists():
        raise SystemExit(f"refused: {OUT} exists")
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig", newline="")))
    if sum(MARK in r["fact"] for r in rows) != 2:
        raise SystemExit("refused: the table is not the one of the ninth round")
    a, e, s, cat = counts(rows)
    b = counts([r for r in rows if MARK not in r["fact"]])
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    L = ["# Sources for the classification behind table 7, ninth round (2026-12-04)", "",
         "Purpose A. Written by `out/checks/table7_round9_2026-12-04.py report`; computed only. The last sentence of the reason of row 12 (Martín Lazare) was deleted by the author on 2026-12-04; its two rows of "
         "`validation/en/table7_classification_sources.csv` (lines 876 and 885) are marked as deleted and kept. The rows of Parent 1907 say where the year comes from, and the rows of the index line name the scan page (n25). "
         "No class, confidence or status changed.", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|"]
    for name, c in (("classification", a), ("classification, rows of class error", e), ("GiantMIDI-side errors", s), ("classification, without the two deleted facts", b[0]), ("classification, rows of class error, without them", b[1]), ("GiantMIDI-side errors, without them", b[2])):
        L.append(f"| {name} | {sum(c.values())} | " + " | ".join(str(c[k]) for k in order) + " |")
    L += ["", "| Class | Rows |", "|---|---|"] + [f"| {k} | {v} |" for k, v in cat.most_common()]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L[4:]))


if __name__ == "__main__":
    {"apply": apply, "report": report}[sys.argv[1]]()
