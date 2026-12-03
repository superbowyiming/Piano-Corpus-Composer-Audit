"""Sixth round of the table 7 sources (Purpose A, round v21, 2026-12-03): George Washbourne Morgan (row 120) and Martin Lazare (row 12).

Part append adds two rows to validation/en/table7_classification_sources.csv ("Recheck of line N"); the earlier lines are kept byte for
byte, and it stops if the table is not the one of round v20. The quotation is looked up in the saved page
(external/sources_2026-12-03_table7b/) first.
Part report writes out/checks/table7_sourcing_v6_2026-12-03.md (status by row and table 7 counts; computed only); it is refused when
the table is not the one written by part append. No class is changed.

Usage (from the project root): python out/checks/table7_round6_2026-12-03.py append|report"""
import csv
import hashlib
import html
import importlib.util
import io
import re
import sys
from collections import Counter
from pathlib import Path

SRC = Path("validation/en/table7_classification_sources.csv")
DIR = Path("external/sources_2026-12-03_table7b")
CLASS_T, CLASS_EN = "validation/manual_checked_vs_mb_review_r3.csv", Path("validation/en/manual_checked_vs_mb_review_r3.csv")
SHA_BEFORE, N_BEFORE = "bf451eb5", 864  # table of round v20
OUT = Path("out/checks/table7_sourcing_v6_2026-12-03.md")
RULE = "(sixth round, 2026-12-03)"
QUOTE = "who was born 9th April, 1822, in Gloucester, England, and settled in New York City in 1853"


def text_of(p: Path) -> str:
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def status(rows):
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.status_by_row(rows, CLASS_T), m.status_by_row(rows, "out/bias_chapter/giantmidi_error_side.csv")


def read(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def tried():
    """Every address asked for row 12 in rounds v20 and v21, with its result (from the two manifests)."""
    out = []
    for d in (Path("external/sources_2026-12-03_table7"), DIR):
        for r in csv.DictReader(open(d / "manifest.csv", encoding="utf-8", newline="")):
            if re.search(r"row 12(?![0-9])", r["notes"]) and r["http_status"]:
                out.append(f"{r['url']} (HTTP {r['http_status']}, {r['fetched_at']}, {r['saved_file']})")
    return out


def append():
    raw = SRC.read_bytes()
    assert hashlib.sha256(raw).hexdigest()[:8] == SHA_BEFORE, "refused: the table is not the one of round v20"
    rows = read(raw)
    assert len(rows) == N_BEFORE and raw.endswith(b"\r\n"), len(rows)
    man = {Path(r["saved_file"]).name[:3]: r for r in csv.DictReader(open(DIR / "manifest.csv", encoding="utf-8", newline=""))}
    for r in man.values():
        assert hashlib.sha256(Path(r["saved_file"]).read_bytes()).hexdigest() == r["sha256"], r["saved_file"]
    m1, m3 = man["001"], man["003"]
    assert m1["http_status"] == "200" and QUOTE in text_of(Path(m1["saved_file"]))
    assert all(man[k]["http_status"] == "403" and "This URL has been excluded from the Wayback Machine." in text_of(Path(man[k]["saved_file"])) for k in ("002", "003"))
    b120, b12 = rows[539 - 2], rows[52 - 2]
    assert b120["key"] == "George Washbourne Morgan" and b12["key"] == "Martín Lazare" and "Key fact." in b120["notes"] and "Key fact." in b12["notes"]
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\r\n")
    f = lambda b: [b[k] for k in ("source_table", "row", "key", "class", "fact")]
    w.writerow(f(b120) + ["Wikisource page (en)", m1["url"], m1["saved_file"], m1["fetched_at"], "yes",
               f"Recheck of line 539 {RULE}. Key fact. Text of 'Woman of the Century', article Maud Morgan, on her father; it also says where he settled (fact of line 540, "
               f"supported by line 862): 'daughter of the famous organist, George Washbourne Morgan, {QUOTE}'. Wikisource is accepted for this row by the author's instruction of 2026-12-03."])
    t = tried()
    w.writerow(f(b12) + ["no citable source yet", "", "", m3["fetched_at"], "unclear",
               f"Recheck of line 52 {RULE}. Key fact. no page found that says so; the two archived addresses that round v20 had not asked for answered HTTP 403 "
               f"('This URL has been excluded from the Wayback Machine.'). Addresses asked in rounds v20 and v21: " + "; ".join(t)])
    assert "\u2014" not in out.getvalue() and len(t) >= 10
    SRC.write_bytes(raw + out.getvalue().encode("utf-8"))
    print("appended 2 rows;", len(t), "addresses listed; table now", hashlib.sha256(SRC.read_bytes()).hexdigest()[:8])


def report():
    raw = SRC.read_bytes()
    rows = read(raw)
    if len(rows) != N_BEFORE + 2:
        raise SystemExit("refused: the table is not the one of the sixth round")
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    new, side = status(rows)
    old, _ = status(rows[:N_BEFORE])
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    c1, c0, c2 = Counter(new.values()), Counter(old.values()), Counter(side.values())
    L = ["# Sources for the classification behind table 7, sixth round (2026-12-03)", "",
         "Purpose A. Written by `out/checks/table7_round6_2026-12-03.py report`; computed only. Two rows were appended to "
         f"`validation/en/table7_classification_sources.csv` (lines {N_BEFORE + 2} and {N_BEFORE + 3}). No class was changed. Pages: `external/sources_2026-12-03_table7b/` (manifest.csv). Fifth round: "
         + ", ".join(f"{c0[k]} {k}" for k in order) + ".", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|",
         f"| classification | {len(new)} | " + " | ".join(str(c1[k]) for k in order) + " |",
         f"| GiantMIDI-side errors | {len(side)} | " + " | ".join(str(c2[k]) for k in order) + " |", "",
         "| Row | Composer | Class | Before | Now |", "|---|---|---|---|---|"]
    L += [f"| {i} | {cls[int(i)]['composer_name']} | {cls[int(i)]['category']} | {old[i]} | {new[i]} |" for i in sorted(new, key=int) if old[i] != new[i] or new[i] == "unsourced"]
    L += ["", "## Facts", "", "| Line | Row | Fact | Support | Source | Note |", "|---|---|---|---|---|---|"]
    L += [f"| {ln} | {r['row']} | {r['fact']} | {r['supports_judgement']} | {r['saved_file'] or r['source_type']} | {r['notes'].replace('|', '/')} |" for ln, r in enumerate(rows[N_BEFORE:], N_BEFORE + 2)]
    L += ["", "## Table 7 counts in three versions", "", "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = [str(i) for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(new[i] == 'supported' for i in rs)} | {sum(new[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {c1['supported']} | {c1['supported'] + c1['partly supported']} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(dict(c1), dict(c2))


if __name__ == "__main__":
    {"append": append, "report": report}[sys.argv[1]]()
