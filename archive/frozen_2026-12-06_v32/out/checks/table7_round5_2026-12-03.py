"""Fifth round of the table 7 sources (Purpose A, round v20, 2026-12-03): the five rows of the classification that were unsourced.

Part append adds nine rows to validation/en/table7_classification_sources.csv ("Recheck of line N", as in the second round); the
earlier lines are kept byte for byte. Every quotation is looked up in the saved page (external/sources_2026-12-03_table7/) first.
Part append was run on 2026-12-03 and is refused since round v21 (it writes to an existing table).
Part report writes out/checks/table7_sourcing_v5_rerun_<date>.md (status by row and table 7 counts; computed only; since round v21 the
report of the fifth round, out/checks/table7_sourcing_v5_2026-12-03.md, is not overwritten). No class is changed.

Usage (from the project root): python out/checks/table7_round5_2026-12-03.py append|report"""
import csv
import datetime
import hashlib
import html
import importlib.util
import io
import re
import sys
from collections import Counter
from pathlib import Path

SRC = Path("validation/en/table7_classification_sources.csv")
DIR = Path("external/sources_2026-12-03_table7")
CLASS_T, CLASS_EN = "validation/manual_checked_vs_mb_review_r3.csv", Path("validation/en/manual_checked_vs_mb_review_r3.csv")
N_BEFORE = 855  # rows before this round (lines 2 to 856)
RULE = "(fifth round, 2026-12-03)"
W = {"en": "English Wikipedia article", "fr": "Wikipedia article (fr)"}
# line, support, source type, saved page number, quotations, text of the note
ROWS = [
    (187, "yes", W["fr"], "007", ["compositeur et chef d'orchestre allemand naturalisé anglais"], "French article"),
    (353, "yes", W["en"], "016", ["In 1898, during the Spanish–American War, Puerto Rico was invaded and subsequently became a possession of the United States."], "article History of Puerto Rico"),
    (354, "yes", W["en"], "014", ["Captaincy General (1582–1898)", "Preceding state Spanish Empire"], "infobox of the article Puerto Rico"),
    (355, "yes", W["en"], "014", ["organized as an unincorporated territory of the United States"], "article Puerto Rico"),
    (539, "partial", W["en"], "028", ["Her father was George Washbourne Morgan , a noted organist originally from Gloucester, England"],
     "article on his daughter Maud Morgan; 'originally from' is not a statement of the birthplace. The saved search page of English Wikipedia (020) also shows a passage of Wikisource "
     "(Woman of the Century, Maud Morgan: 'born 9th April, 1822, in Gloucester, England'), which is not one of the accepted sources"),
    (540, "yes", W["en"], "028", ["who had immigrated to New York in 1853"], "article on his daughter Maud Morgan"),
    (564, "yes", W["en"], "023", ["was an Italian-born violinist and composer"], "lead of the article; the Dutch article (024) gives Milaan as birthplace"),
    (565, "yes", W["en"], "023", ["who settled in the United States in 1919"], "lead of the article"),
    (52, "unclear", "IMSLP page", "001", [], "no page found that says so: the IMSLP page (category Belgian people; no residence), the two IMSLP work pages (033, 034; the edition of Op. 30 is 'Paris: Schott', which is "
     "not a residence), searches in English, French, German, Dutch and Spanish Wikipedia (002 to 005, 035 to 037; no article); the biographies linked from the IMSLP page are on archive.org, and the Wayback "
     "Machine answered HTTP 403"),
]


def text_of(p: Path) -> str:
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", p.read_text(encoding="utf-8", errors="replace"), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def status_by_row(rows):
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.status_by_row(rows, CLASS_T), m.status_by_row(rows, "out/bias_chapter/giantmidi_error_side.csv")


def read():
    return list(csv.DictReader(io.StringIO(SRC.read_bytes().decode("utf-8-sig"), newline="")))


def append():
    raw = SRC.read_bytes()
    rows = read()
    assert len(rows) == N_BEFORE, len(rows)
    man = {Path(r["saved_file"]).name[:3]: r for r in csv.DictReader(open(DIR / "manifest.csv", encoding="utf-8", newline="")) if r["saved_file"]}
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\r\n")
    for line, sup, typ, page, quotes, note in ROWS:
        b, m = rows[line - 2], man[page]
        p = Path(m["saved_file"])
        assert m["http_status"] == "200" and hashlib.sha256(p.read_bytes()).hexdigest() == m["sha256"], page
        t = text_of(p)
        for q in quotes:
            assert q in t, (page, q)
        key = "Key fact. " if "Key fact." in b["notes"] else ""
        n = f"Recheck of line {line} {RULE}. {key}{note}" + (": " + "; ".join(f"'{q}'" for q in quotes) if quotes else "")
        w.writerow([b["source_table"], b["row"], b["key"], b["class"], b["fact"], typ, m["url"], m["saved_file"], m["fetched_at"], sup, n])
    assert raw.endswith(b"\r\n") and "—" not in out.getvalue()
    SRC.write_bytes(raw + out.getvalue().encode("utf-8"))
    print("appended", len(ROWS))


def report():
    rows = read()
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    new, side = status_by_row(rows)
    old, _ = status_by_row(rows[:N_BEFORE])
    cl = {int(k): v for k, v in new.items()}
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    c1, c0, c2 = Counter(new.values()), Counter(old.values()), Counter(side.values())
    L = ["# Sources for the classification behind table 7, fifth round (2026-12-03)", "",
         "Purpose A. Written by `out/checks/table7_round5_2026-12-03.py report`; computed only. Nine rows were appended to "
         f"`validation/en/table7_classification_sources.csv` (lines {N_BEFORE + 2} to {len(rows) + 1}) for the five rows of the classification that were unsourced. No class was changed, and no "
         "source contradicts a reason. Pages: `external/sources_2026-12-03_table7/` (manifest.csv). Fourth round: " + ", ".join(f"{c0[k]} {k}" for k in order) + ".", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|",
         f"| classification | {len(cl)} | " + " | ".join(str(c1[k]) for k in order) + " |",
         f"| GiantMIDI-side errors | {len(side)} | " + " | ".join(str(c2[k]) for k in order) + " |", "",
         "| Row | Composer | Class | Before | Now |", "|---|---|---|---|---|"]
    L += [f"| {i} | {cls[i]['composer_name']} | {cls[i]['category']} | {old[str(i)]} | {cl[i]} |" for i in sorted(cl) if old[str(i)] != cl[i] or cl[i] == "unsourced"]
    L += ["", "## Facts", "", "| Line | Row | Fact | Support | Source | Note |", "|---|---|---|---|---|---|"]
    L += [f"| {ln} | {r['row']} | {r['fact']} | {r['supports_judgement']} | {r['saved_file']} | {r['notes'].replace('|', '/')} |" for ln, r in enumerate(rows[N_BEFORE:], N_BEFORE + 2)]
    L += ["", "## Table 7 counts in three versions", "", "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = [i for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(cl[i] == 'supported' for i in rs)} | {sum(cl[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {c1['supported']} | {c1['supported'] + c1['partly supported']} |")
    Path(f"out/checks/table7_sourcing_v5_rerun_{datetime.date.today().isoformat()}.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(dict(c1), dict(c2))


if __name__ == "__main__":
    if sys.argv[1] == "append":
        raise SystemExit("refused: part append was run on 2026-12-03 and writes to an existing table")
    {"report": report}[sys.argv[1]]()
