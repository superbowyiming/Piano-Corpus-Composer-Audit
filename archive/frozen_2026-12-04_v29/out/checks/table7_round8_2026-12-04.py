"""Eighth round of the table 7 sources (Purpose A, round v25, 2026-12-04): Martin Lazare (row 12), class changed to error by the author.

Part classify changes row 12 of validation/manual_checked_vs_mb_review_r3.csv and of its English copy (category and note), the note of the
same row in the two copies of the earlier classification (validation/manual_checked_vs_mb_review.csv; its class is kept) and adds the row to
out/bias_chapter/giantmidi_error_side.csv. Every other line is kept byte for byte.
Part append adds the facts of the new reason to validation/en/table7_classification_sources.csv (seven for the classification row, ten for
the row of the side table), after looking up every quotation in the pages saved in external/sources_2026-12-04_lazare/, and marks the fact
"active in France" of the five earlier lines of row 12 as withdrawn.
Both parts stop unless the files are those of round v24. Part report writes out/checks/table7_sourcing_v8_2026-12-04.md (computed only) and
is refused when that file exists.

Usage (from the project root): python out/checks/table7_round8_2026-12-04.py classify|append|report"""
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

ZH, ZH_OLD = Path("validation/manual_checked_vs_mb_review_r3.csv"), Path("validation/manual_checked_vs_mb_review.csv")
EN, EN_OLD = Path("validation/en/manual_checked_vs_mb_review_r3.csv"), Path("validation/en/manual_checked_vs_mb_review.csv")
SIDE = Path("out/bias_chapter/giantmidi_error_side.csv")
SRC = Path("validation/en/table7_classification_sources.csv")
OUT = Path("out/checks/table7_sourcing_v8_2026-12-04.md")
BEFORE = {ZH: "1f8acdb3", EN: "fb87d53c", ZH_OLD: "a467898e", EN_OLD: "15cf0e4f", SRC: "8ca17760"}
N_BEFORE = 868
D = Path("external/sources_2026-12-04_lazare/pages")
SCAN, IMSLP, OCR, SCAN2, META = (D / f for f in ("002_BSG_8QSUP1226_2_n209.jpg", "003_imslp_lazare.html", "004_BSG_8QSUP1226_2_stream_text.html",
                                                 "005_BSG_8QSUP1226_2_n210.jpg", "006_BSG_8QSUP1226_2_metadata.json"))
MBQ = Path("external/sources_2026-11-30_table7/mb_queries.json")
SVM = Path("external/sources_2026-12-04_svm/pages/001_svm_lazare_martin.html")
REASON_EN = ('Born and died in Brussels. Studied in The Hague and at the Paris Conservatoire, toured England and Germany, spent a long period in the United States and Canada, '
             'then settled in Brussels as a teacher (Parent 1907, vol. 2, p. 170; the book\'s index lists him as "Belge"). Apart from his studies in Paris, no source found links him to France.')
REASON_ZH = "生于布鲁塞尔，卒于布鲁塞尔。在海牙和巴黎音乐学院学习，在英国、德国巡演，在美国和加拿大长住，之后定居布鲁塞尔教书（Parent 1907，第 2 卷第 170 页；书的索引写 Belge）。除在巴黎学习外，没有找到他和法国有关的来源。"
OLD_EN = "Changed in the current classification (manual_checked_vs_mb_review_r3.csv, row 12): error, by the author on 2026-12-04"
OLD_ZH = "现行分类表（manual_checked_vs_mb_review_r3.csv 第 12 行）2026-12-04 由作者改为错误"
BOOK = ("book: Hortense Parent, Répertoire encyclopédique du pianiste: analyse raisonnée d'oeuvres choisies pour le piano, du XVIe siècle au XXe siècle, vol. 2 "
        "(Paris: Hachette, 1907), p. 170; scan on archive.org, item BSG_8QSUP1226_2, scan page n209")
URL = "https://archive.org/stream/BSG_8QSUP1226_2#page/n209/mode/1up"
# the five sentences of the entry and the line of the index, as in the OCR text (white space and line-end hyphens joined)
ENTRY = ("Né à Bruxelles en 1829, mort à Bruxelles en 1897. — Pianiste et compositeur, élève de van der Does à la Haye, puis de Zimmermann au Conservatoire de Paris. "
         "Après des voyages artistiques en Angleterre et en Allemagne, Martin Lazare fit un long séjour aux États-Unis et au Canada, puis revint se fixer à Bruxelles "
         "et s'y consacra à l’enseignement.")
INDEX = "170 Lazare (Martin) . 1829-1897 . Belge."


def sha8(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:8]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def replace_line(path, old, new):
    b = path.read_bytes()
    o, n = (old + "\r\n").encode("utf-8"), (new + "\r\n").encode("utf-8")
    assert b.count(o) == 1, (path, b.count(o))
    path.write_bytes(b.replace(o, n))
    print(path.as_posix(), "now", sha8(path))


def q(cell):
    return '"' + cell.replace('"', '""') + '"' if re.search(r'[",\r\n]', cell) else cell


def classify():
    for p in (ZH, EN, ZH_OLD, EN_OLD):
        assert sha8(p) == BEFORE[p], p
    zh, en = "Martín Lazare,French,Belgium,移民或出生地,低,,,,比利时钢琴家，在法国活动", 'Martín Lazare,French,Belgium,emigration or birthplace,low,,,,"Belgian pianist, active in France"'
    replace_line(ZH, zh, "Martín Lazare,French,Belgium,错误,低,,,," + q(REASON_ZH))
    replace_line(EN, en, "Martín Lazare,French,Belgium,error,low,,,," + q(REASON_EN))
    replace_line(ZH_OLD, zh, "Martín Lazare,French,Belgium,移民或出生地,低,,,," + q(OLD_ZH))
    replace_line(EN_OLD, en, "Martín Lazare,French,Belgium,emigration or birthplace,low,,,," + q(OLD_EN))
    b = SIDE.read_bytes()
    nl = b"\r\n" if b.endswith(b"\r\n") else b"\n"
    assert b.endswith(nl) and b"Lazare" not in b
    row = ["Martín Lazare", "French", "Belgium", "low", "GiantMIDI-Piano composer list label wrong", REASON_EN,
           "the author's decision of 2026-12-04, from the note column of validation/manual_checked_vs_mb_review_r3.csv (English copy)"]
    SIDE.write_bytes(b + ",".join(q(c) for c in row).encode("utf-8") + nl)
    print(SIDE.as_posix(), "now", sha8(SIDE))


def text_of(p):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", Path(p).read_text(encoding="utf-8", errors="replace"), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def facts():
    """(fact, key, source_type, url, saved files, note) of the new reason, after the checks on the saved pages."""
    t = re.sub(r"¬ ", "", text_of(OCR))
    assert ENTRY in t and INDEX in t and "TOME DEUXIÈME" in t and "LIBRAIRIE HACHETTE" in t, "quotation not found"
    md = json.loads(META.read_text(encoding="utf-8"))["metadata"]
    assert md["date"] == "1907" and md["creator"].startswith("Parent, Hortense"), md
    im = IMSLP.read_text(encoding="utf-8")
    assert "https://archive.org/stream/BSG_8QSUP1226_2#page/n209/mode/1up" in im and "p.170 (French)" in im and "8ddab03b-a397-4885-97ec-98ed100150f4" in im and "Belgian people" in text_of(IMSLP)
    (a,) = [c["artist"] for c in json.loads(MBQ.read_text(encoding="utf-8"))["composers"] if c["row"] == 12]
    assert a["gid"] == "8ddab03b-a397-4885-97ec-98ed100150f4" and [x["name"] for x in a["begin_area"]] == ["Brussels", "Belgium"]
    assert "° Brussel, 27/10/1829" in text_of(SVM) and "† Brussel, 6/08/1897" in text_of(SVM)
    man = {r["saved_file"]: r for r in csv.DictReader(open(D.parent / "manifest.csv", encoding="utf-8", newline=""))}
    for p in (SCAN, IMSLP, OCR, SCAN2, META):
        assert man[p.as_posix()]["sha256"] == sha(p), p
    at = lambda *ps: "; ".join(man[p.as_posix()]["fetched_at"] if p.as_posix() in man else "2026-12-03T10:54:51Z" for p in ps)
    files = lambda *ps: "; ".join(p.as_posix() for p in ps)
    scan = (f"Printed page 170 seen in the running head '170 - Lange (Notice)' of the saved scan image n209, which was opened on 2026-12-04 and read against the OCR text; not checked by the author. "
            f"SHA-256: scan n209 {sha(SCAN)}, OCR text {sha(OCR)}. Year 1907: archive.org item metadata (006 of the same folder); volume and publisher: title page in the OCR text.")
    B = lambda *more: (BOOK, URL, files(SCAN, OCR, *more), at(SCAN, OCR, *more))
    return [
        ("born and died in Brussels", True, BOOK + "; page of Studiecentrum Vlaamse Muziek (SVM); local MusicBrainz area hierarchy", URL + "; https://www.svm.be/componisten/lazare-martin; external/sources_2026-11-30_table7/mb_queries.json, composers, row 12, begin_area and end_area: Brussels < Belgium",
         files(SCAN, OCR, SVM, MBQ), at(SCAN, OCR) + "; 2026-12-03T10:54:51Z; 2026-11-30T07:08:05Z",
         "'Né à Bruxelles en 1829, mort à Bruxelles en 1897.'; the SVM page gives Brussel for both dates (line 868); Brussels is in Belgium. " + scan),
        ("studied in The Hague and at the Paris Conservatoire", False, *B(), "'élève de van der Does à la Haye, puis de Zimmermann au Conservatoire de Paris.'"),
        ("toured England and Germany", False, *B(), "'Après des voyages artistiques en Angleterre et en Allemagne'"),
        ("spent a long period in the United States and Canada", False, *B(), "'fit un long séjour aux États-Unis et au Canada'"),
        ("settled in Brussels as a teacher", True, *B(), "'puis revint se fixer à Bruxelles et s'y consacra à l'enseignement.' The rest of the entry lists works and continues on printed page 171 (scan page n210); it names no residence or post in France"),
        ("the book's index lists him as \"Belge\"", True, *B(), f"alphabetical table of composers in the same volume, OCR text: '{INDEX}'; the IMSLP page (003 of the same folder) has the category Belgian people"),
        ("apart from his studies in Paris, no source found links him to France", False, BOOK + "; IMSLP page; page of Studiecentrum Vlaamse Muziek (SVM)",
         URL + "; https://imslp.org/wiki/Category:Lazare,_Mart%C3%ADn; https://www.svm.be/componisten/lazare-martin", files(SCAN, OCR, SCAN2, IMSLP, SVM), at(SCAN, OCR, SCAN2, IMSLP) + "; 2026-12-03T10:54:51Z",
         "A statement about the search: the saved pages about him (these and those listed in lines 867 and 869) name no residence or work in France except his studies; some of his pieces were published in Paris (the IMSLP page of Op. 30, 034 of "
         "external/sources_2026-12-03_table7/: 'Paris: Schott'; printed page 171: 'chez Heugel'), which is not a residence. Counted as yes because the author set this row to supported on 2026-12-04; statements of this kind in the rows of Eduardo Souto, "
         "Vinzenz Lachner, Ede Poldini and Gustav Saenger are unclear, because a saved page that is silent does not show that there is no connection"),
    ]


def append():
    assert sha8(SRC) == BEFORE[SRC], "refused: the table is not the one of round v24"
    raw = SRC.read_bytes()
    lines = raw.split(b"\r\n")
    for ln in (52, 770, 865, 867, 869):
        a, b = b',active in France,', b',active in France (reason withdrawn by the author on 2026-12-04),'
        assert lines[ln - 1].count(a) == 1 and "Martín Lazare".encode() in lines[ln - 1], ln
        lines[ln - 1] = lines[ln - 1].replace(a, b)
    body = b"\r\n".join(lines)
    rows = list(csv.DictReader(io.StringIO(body.decode("utf-8-sig"), newline="")))
    assert len(rows) == N_BEFORE
    b49, b50 = rows[49 - 2], rows[50 - 2]
    assert b49["key"] == b50["key"] == "Martín Lazare"
    F = facts()
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\r\n")
    for i, (fact, key, st, url, fl, at, note) in enumerate(F):
        head = "Author correction, validation/manual_checked_vs_mb_review_r3.csv row 12 (class and reason changed by the author on 2026-12-04); " + {0: "replaces line 51. ", 1: "replaces line 52. "}.get(i, "added fact. ")
        w.writerow([ZH.as_posix(), "12", "Martín Lazare", "error, low", fact, st, url, fl, at, "yes", head + ("Key fact. " if key else "") + note])
    S = [SIDE.as_posix(), "18", "Martín Lazare", "error, low"]
    n_side = len(SIDE.read_text(encoding="utf-8-sig").splitlines())
    assert n_side == 18 and "Lazare" in SIDE.read_text(encoding="utf-8-sig").splitlines()[17]
    for b in (b49, b50):
        w.writerow(S + [b[k] for k in ("fact", "source_type", "source_url_or_query", "saved_file", "fetched_at", "supports_judgement", "notes")])
    for fact, key, st, url, fl, at, note in F:
        w.writerow(S + [fact, st, url, fl, at, "yes", ("Key fact. " if key else "") + "(same fact as in the classification row) " + note])
    w.writerow(S + ["the wrong value is the label in the GiantMIDI-Piano composer list, not the MusicBrainz match or its nationality", "IMSLP page", "https://imslp.org/wiki/Category:Lazare,_Mart%C3%ADn",
                    IMSLP.as_posix(), "2026-12-03T12:45:27Z", "yes",
                    "Key fact. Follows from the facts of this row (the composer's documented nationality differs from the label); the IMSLP page carries the same MusicBrainz identifier. No category of the composer's English Wikipedia page contains the word French (no English Wikipedia page was found)"])
    txt = out.getvalue()
    assert "—" not in txt and txt.count("\r\n") == 17
    SRC.write_bytes(body + txt.encode("utf-8"))
    print("table now", sha8(SRC), N_BEFORE + 17)


def status(rows):
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.status_by_row(rows, ZH.as_posix()), m.status_by_row(rows, SIDE.as_posix())


def report():
    if OUT.exists():
        raise SystemExit(f"refused: {OUT} exists")
    rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig", newline="")))
    if len(rows) != N_BEFORE + 17:
        raise SystemExit("refused: the table is not the one of the eighth round")
    cls = {i: r for i, r in enumerate(csv.DictReader(open(EN, encoding="utf-8-sig", newline="")), 2)}
    new, side = status(rows)
    old, old_side = status(rows[:N_BEFORE])
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    c1, c0, c2, c20 = Counter(new.values()), Counter(old.values()), Counter(side.values()), Counter(old_side.values())
    errs = Counter(new[str(i)] for i, r in cls.items() if r["category"] == "error")
    L = ["# Sources for the classification behind table 7, eighth round (2026-12-04)", "",
         "Purpose A. Written by `out/checks/table7_round8_2026-12-04.py report`; computed only. Row 12 (Martín Lazare) was changed from emigration or birthplace to error (low) with a new reason, by the author on 2026-12-04. "
         f"{17} rows were appended to `validation/en/table7_classification_sources.csv` (lines {N_BEFORE + 2} to {N_BEFORE + 18}): seven facts of the classification row and ten of the row added to "
         "`out/bias_chapter/giantmidi_error_side.csv`; in lines 52, 770, 865, 867 and 869 the earlier fact is marked as withdrawn. Pages: `external/sources_2026-12-04_lazare/` (manifest.csv, README.md). "
         "Seventh round: " + ", ".join(f"{c0[k]} {k}" for k in order) + ".", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|",
         f"| classification | {len(new)} | " + " | ".join(str(c1[k]) for k in order) + " |",
         f"| classification, rows of class error | {sum(errs.values())} | " + " | ".join(str(errs[k]) for k in order) + " |",
         f"| GiantMIDI-side errors | {len(side)} | " + " | ".join(str(c2[k]) for k in order) + " |", "",
         "| Row | Composer | Class | Before | Now |", "|---|---|---|---|---|"]
    L += [f"| {i} | {cls[int(i)]['composer_name']} | {cls[int(i)]['category']} | {old[i]} | {new[i]} |" for i in sorted(new, key=int) if old[i] != new[i] or new[i] == "unsourced"]
    L += ["", "## Facts", "", "| Line | Table | Row | Fact | Support | Note |", "|---|---|---|---|---|---|"]
    L += [f"| {ln} | {r['source_table']} | {r['row']} | {r['fact']} | {r['supports_judgement']} | {r['notes'].replace('|', '/')} |" for ln, r in enumerate(rows, 2) if ln >= N_BEFORE + 2]
    L += ["", "## Table 7 counts in three versions", "", "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = [str(i) for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(new[i] == 'supported' for i in rs)} | {sum(new[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {c1['supported']} | {c1['supported'] + c1['partly supported']} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L[5:14]))
    print("\n".join(L[-7:]))


if __name__ == "__main__":
    {"classify": classify, "append": append, "report": report}[sys.argv[1]]()
