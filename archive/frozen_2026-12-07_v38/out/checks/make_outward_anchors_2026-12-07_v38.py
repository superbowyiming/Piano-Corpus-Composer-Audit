"""Write out/checks/outward_number_anchors_2026-12-07_v38.csv and outward_number_anchors_not_added_2026-12-07_v38.csv
(Purpose A, round v38, 2026-12-07).

In v38 tables 19 to 21 (birth year by region and country, from the IMSLP composer pages) were added to results/ and described in
the outward texts: a new section 7.1 and new sentences in docs/METHODS.md, and new counts of results tables and frozen-set names in
the other texts. This script does the same as the v34 and v37 scripts for the anchors that exist, and adds anchors for the new
numbers of docs/METHODS.md:
  1. Each v37 anchor is resolved in the texts it was last checked on (the copies in archive/frozen_2026-12-07_v37/), which gives the
     number, its line and its place in the line.
  2. The line is mapped to the current file with difflib (lines that are equal, or replaced one for one). Within a changed line the
     place of the number is mapped with difflib on the characters. The same number must stand at the new place.
  3. The anchor is made again as in v28, v34 and v37 (the shortest text before the number on its line that is unique outside history
     spans, digits generalised). If it equals the v37 anchor, the v37 row is kept as it is; otherwise only before, occurrence,
     line_at_creation and number_at_creation change. The source (kind and ref) is never changed.
  4. New anchors (NEW below): each names a snippet of the current text that ends just before the number, which occurrence of the
     snippet, the number, and its source: a cell of a results table, or a cell of the CSV of the report
     out/bias_chapter/birthyear_region_2026-12-07.md. The value of the source must equal the number written (checked here, and again
     by out/checks/check_outward_numbers.py).
  5. Every other number on a line that is new or changed in this round is listed in the not-added file with the reason it has no
     anchor (a date, a table, section or item number, a name, or a constant of a rule or a formula; see REASONS).
Writes only the two files; refuses to overwrite either; prints the anchors it moved and added.
Usage (from the project root): python out/checks/make_outward_anchors_2026-12-07_v38.py"""
import csv
import difflib
import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD_ANCHORS = ROOT / "out/checks/outward_number_anchors_2026-12-07_v37.csv"
OLD_TEXTS = ROOT / "archive/frozen_2026-12-07_v37"   # the texts as they were before this round
OUT = ROOT / "out/checks/outward_number_anchors_2026-12-07_v38.csv"
OUT_NOT = ROOT / "out/checks/outward_number_anchors_not_added_2026-12-07_v38.csv"
REP = "out/bias_chapter/birthyear_region_2026-12-07.csv"
T21 = "results/table21_birthyear_expected.csv"
IMSLP_LIST = "IMSLP piano list (For piano category)"
MB, IC = "MB nationality", "IMSLP nationality category"
M = "docs/METHODS.md"


def rep(col, **row):
    return "cell", {"table": REP, "row": row, "col": col}


def t21(col, corpus, version, region, source="imslp_composer_page"):
    return "cell", {"table": T21, "row": {"corpus": corpus, "version": version, "birth_year_source": source, "region": region}, "col": col}


def cov(nat, src, region):
    return rep("share_of_row", table="coverage", list=IMSLP_LIST, nationality_source=nat, birthyear_source=src, birth_group="any", region=region)


def form(col, group):
    return rep(col, table="imslp_page_forms", list=IMSLP_LIST, birth_group=group)


REQ = lambda g: rep("composers", table="imslp_requests", birth_group=g)
FLD = lambda col, g: rep(col, table="imslp_page_fields", birth_group=g)
GM, PB, MA = "GiantMIDI-Piano composer table", "PBSCR 100-composer labelled set", "MAESTRO v3.0.0"
# (file, snippet ending just before the number, which occurrence of the snippet, number as written, source)
NEW = [
    (M, "read through the IMSLP API: ", 0, "222", REQ("requests")),
    (M, "requests of up to 50 pages, ", 0, "11,100", REQ("titles")),
    (M, "11,100 keys, ", 0, "3", REQ("pages missing")),
    (M, "IMSLP API on 2026-12-07: ", 0, "222", REQ("requests")),
    (M, "requests of up to 50 pages, ", 1, "11,100", REQ("titles")),
    (M, "11,100 keys, ", 1, "3", REQ("pages missing")),
    (M, "present on ", 0, "10,622", FLD("row_total", "Born Year")),
    (M, " pages and filled on ", 0, "7,552", FLD("composers", "Born Year")),
    (M, "present on ", 1, "522", FLD("row_total", "Birth Date")),
    (M, " pages and filled on ", 1, "496", FLD("composers", "Birth Date")),
    (M, "counted separately: in the IMSLP piano list ", 0, "153", form("composers", "c. year")),
    (M, " c. years and ", 0, "14", form("composers", "year with ?")),
    (M, " years with ?, against ", 0, "7,026", form("composers", "exact year")),
    (M, "Nothing is guessed. In the IMSLP piano list ", 0, "7,193", form("composers", "used (exact year, c. year, year with ?)")),
    (M, "7,193 of the ", 0, "10,485", form("row_total", "used (exact year, c. year, year with ?)")),
    (M, "10,485 composers (", 0, "68.60%", form("share_of_row", "used (exact year, c. year, year with ?)")),
    (M, "gives a birth year for ", 0, "81.84%", cov(IC, "IMSLP composer page", "all regions")),
    (M, "of the composers: ", 0, "88.09%", cov(IC, "IMSLP composer page", "Europe")),
    (M, " of those from Europe but only ", 0, "46.79%", cov(IC, "IMSLP composer page", "Latin America and the Caribbean")),
    (M, "MusicBrainz gives ", 0, "34.59%", cov(IC, "MusicBrainz", "all regions")),
    (M, "34.59% (", 0, "10.83%", cov(IC, "MusicBrainz", "Latin America and the Caribbean")),
    (M, "10.83% for Latin America and the Caribbean) and Wikidata ", 0, "45.49%", cov(IC, "Wikidata", "all regions")),
    (M, "45.49% (", 0, "8.97%", cov(IC, "Wikidata", "Latin America and the Caribbean")),
    (M, "the three sources give ", 0, "97.67%", cov(MB, "IMSLP composer page", "all regions")),
    (M, "97.67%, ", 0, "97.60%", cov(MB, "MusicBrainz", "all regions")),
    (M, "97.60% and ", 0, "82.73%", cov(MB, "Wikidata", "all regions")),
    (M, "composer table has O/E ", 0, "0.85", t21("ratio", GM, "mb", "outside Europe")),
    (M, "O/E 0.85 (", 0, "0.75", t21("ci_low", GM, "mb", "outside Europe")),
    (M, "O/E 0.85 (0.75 to ", 0, "0.96", t21("ci_high", GM, "mb", "outside Europe")),
    (M, "with the MB nationality and ", 0, "0.76", t21("ratio", GM, "imslp", "outside Europe")),
    (M, "and 0.76 (", 0, "0.69", t21("ci_low", GM, "imslp", "outside Europe")),
    (M, "and 0.76 (0.69 to ", 0, "0.83", t21("ci_high", GM, "imslp", "outside Europe")),
    (M, "PBSCR 100 has ", 0, "0.16", t21("ratio", PB, "mb", "outside Europe")),
    (M, "has 0.16 (", 0, "0.02", t21("ci_low", PB, "mb", "outside Europe")),
    (M, "has 0.16 (0.02 to ", 0, "0.57", t21("ci_high", PB, "mb", "outside Europe")),
    (M, "0.57) and ", 0, "0.22", t21("ratio", PB, "imslp", "outside Europe")),
    (M, "and 0.22 (", 0, "0.06", t21("ci_low", PB, "imslp", "outside Europe")),
    (M, "and 0.22 (0.06 to ", 0, "0.57", t21("ci_high", PB, "imslp", "outside Europe")),
    (M, "0.57); MAESTRO has ", 0, "0.34", t21("ratio", MA, "imslp", "outside Europe")),
    (M, "the GiantMIDI-Piano composer table has ", 1, "0.49", t21("ratio", GM, "imslp", "Latin America and the Caribbean")),
    (M, "has 0.49 (", 0, "0.39", t21("ci_low", GM, "imslp", "Latin America and the Caribbean")),
    (M, "has 0.49 (0.39 to ", 0, "0.60", t21("ci_high", GM, "imslp", "Latin America and the Caribbean")),
    (M, "Caribbean and ", 0, "0.84", t21("ratio", GM, "imslp", "Northern America")),
    (M, "and 0.84 (", 0, "0.75", t21("ci_low", GM, "imslp", "Northern America")),
    (M, "and 0.84 (0.75 to ", 0, "0.94", t21("ci_high", GM, "imslp", "Northern America")),
    (M, "gives a birth year for ", 1, "88.09%", cov(IC, "IMSLP composer page", "Europe")),
    (M, " of the European composers of the IMSLP piano list but only ", 0, "46.79%", cov(IC, "IMSLP composer page", "Latin America and the Caribbean")),
    (M, "give even less for that region (", 0, "10.83%", cov(IC, "MusicBrainz", "Latin America and the Caribbean")),
    (M, "10.83% and ", 0, "8.97%", cov(IC, "Wikidata", "Latin America and the Caribbean")),
]
# the same quantity written once for two rows: both rows must hold it
SAME = [(t21("ratio", MA, "mb", "outside Europe"), "0.34", "MAESTRO 0.34 'with either source': the mb row of table 21")]
# reasons for the numbers on new or changed lines that have no anchor, by the text around them
REASONS = [
    (r"\d{4}-\d\d-\d\d", "date"),
    (r"frozen_\d{4}-\d\d-\d\d_v\d+", "name of a frozen set"),
    (r"[\w/.-]*\d[\w/.-]*\.(?:csv|md|py|json)", "file name"),
    (r"(?:[Tt]ables?|sections?|items?|figure|Sections|limitation) \d+(?:\.\d+)?(?: (?:to|and) \d+(?:\.\d+)?)*(?:, \d+(?:\.\d+)?)*(?:,? and \d+)?", "table, section, item or figure number"),
    (r"\d+ (?:English )?results tables", "number of results tables (checked by check_scale in out/checks/check_outward_numbers.py)"),
    (r"up to 50 pages", "constant of the fetch (the IMSLP API takes at most 50 titles per request)"),
    (r"50-year", "constant: width of a birth-year group"),
    (r"95%", "constant: level of the intervals"),
    (r"Ulm \(1990\)|Ulm 1990", "year of the cited paper"),
    (r"chi2\(2O, 0\.025\) / \(2E\), upper chi2\(2\(O \+ 1\), 0\.975\) / \(2E\)", "constants of the formula"),
    (r"z = 1\.96", "constant of the formula"),
    (r"at least 5 composers|E below 5|E < 5|E = 0", "constant of a rule (expected counts below 5, or zero)"),
    (r"at least 2% of the reference|at least 5% of the GiantMIDI-Piano", "constant of the grouping rule for the figure"),
    (r"\"1850 or 1851\"|\"before 1850\"", "example of a form of date, not a count"),
    (r"PBSCR 100", "part of a list name"),
    (r"n mapped categories", "symbol"),
    (r"commit 09e9690|commit e0a9407", "commit id"),
    (r"SHA-256", "name of a hash function"),
    (r"\(re-created 2026\)", "part of a list name"),
    (r"1/n", "symbol (weight 1/n)"),
    (r"before 1600, 1600-1649, \.\.\., 1950-1999, 2000 or later", "names of the birth-year groups"),
    (r"\(6 x 2 x 3 x 10 x 6 rows\)", "number of rows as lists x versions x sources x groups x regions (2,160, the row count of the table)"),
    (r"row_total is 0", "constant of a rule (empty share when the total is 0)"),
    (r"Ulm, 1990", "year of the cited paper"),
    (r"100% before rounding", "constant: the shares of a row add up to 100%"),
    (r"^#* ?\d+(?:\.\d+)?\.? ", "item or section number"),
    (r"(?:[Aa]s in|\() ?\d\.\d(?=[;,. ])", "section number"),
    (r"intervals that include 1", "constant: the value 1 (no difference from the reference)"),
    (r"the 17 nationality errors", "count of table 7 errors (checked by the statement 'number of errors' in out/checks/check_outward_numbers.py)"),
    (r"copies of the 186 files|`archive/frozen_2026-11-27/` \(23 files|`archive/frozen_2026-11-29/` \(72 files",
     "size of an earlier frozen set (checked by check_scale in out/checks/check_outward_numbers.py)"),
]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    for p in (OUT, OUT_NOT):
        if p.exists():
            raise SystemExit(f"STOP: {p} exists; this script does not overwrite")
    con = load(ROOT / "out/checks/check_outward_numbers.py")
    with open(OLD_ANCHORS, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        cols, old_anchors = rd.fieldnames, list(rd)
    files = list(con.FILES)
    old = {f: (OLD_TEXTS / f).read_text(encoding="utf-8-sig") for f in files}
    new = {f: (ROOT / f).read_text(encoding="utf-8-sig") for f in files}
    hist = lambda f, t: con.history(t, f)
    tables = {}

    def source_value(kind, ref):
        t = tables.setdefault(ref["table"], list(csv.DictReader(open(ROOT / ref["table"], encoding="utf-8-sig", newline=""))))
        hit = [r for r in t if all(r.get(k) == v for k, v in ref["row"].items())]
        if kind != "cell" or len(hit) != 1:
            raise SystemExit(f"STOP: {ref}: {len(hit)} rows")
        return hit[0][ref["col"]]

    # line maps old -> new for each file
    linemap = {}
    for f in files:
        a, b = old[f].split("\n"), new[f].split("\n")
        mp = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    mp[i1 + k] = (j1 + k, tag)
        linemap[f] = mp

    def resolve(f, text, before, occ):
        ms = [m for m in re.finditer(before + con.DOCNUM, text) if not any(a <= m.start() < b for a, b in hist(f, text))]
        m = ms[occ]
        ln = text.count("\n", 0, m.start(1)) + 1
        line_start = text.rfind("\n", 0, m.start(1)) + 1
        return m.group(1), ln, m.start(1) - line_start

    def make_anchor(f, ln, s):
        """As in v28, v34 and v37: the shortest prefix on the line that is unique outside history spans (or the whole line)."""
        text = new[f]
        L = text.split("\n")
        l = L[ln - 1]
        spans = hist(f, text)
        for n in (30, 50, 80, 140, 10 ** 6):
            pre = l[max(0, s - n):s]
            rx = "".join(r"[\d,.]+" if re.fullmatch(r"\d+", tok) else re.escape(tok) for tok in re.findall(r"\d+|\D", pre))
            rx = re.sub(r"(\[\\d,\.\]\+)+", r"[\\d,.]+", rx)
            hits = [m.start() for m in re.finditer(rx + con.DOCNUM, text) if not any(a <= m.start() < b for a, b in spans)]
            here = sum(len(x) + 1 for x in L[:ln - 1]) + s - len(pre)
            if here in hits and (len(hits) == 1 or n == 10 ** 6):
                return rx, hits.index(here)
        raise SystemExit(f"STOP: {f} line {ln}: the number at {s} cannot be found again in its line")

    out, moved, anchored = [], [], set()
    for a in old_anchors:
        f = a["file"]
        num, ln, s = resolve(f, old[f], a["before"], int(a["occurrence"]))
        if ln - 1 not in linemap[f]:
            raise SystemExit(f"STOP: {f} line {ln} ({num}): the line cannot be mapped to the current file")
        nl, tag = linemap[f][ln - 1]
        oline, nline = old[f].split("\n")[ln - 1], new[f].split("\n")[nl]
        ns = s
        if tag != "equal":
            ns = None
            for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, oline, nline, autojunk=False).get_opcodes():
                if t == "equal" and i1 <= s < i2:
                    ns = j1 + s - i1
            if ns is None:
                raise SystemExit(f"STOP: {f} line {ln} ({num}): the place of the number is in a changed part of the line")
        if not re.match(con.DOCNUM, nline[ns:]) or re.match(con.DOCNUM, nline[ns:]).group(1) != num:
            raise SystemExit(f"STOP: {f} line {ln} -> {nl + 1}: {num} is not at its new place")
        rx, occ = make_anchor(f, nl + 1, ns)
        anchored.add((f, nl + 1, ns))
        if rx == a["before"] and occ == int(a["occurrence"]):
            out.append(a)
            continue
        out.append(dict(a, line_at_creation=nl + 1, number_at_creation=num, before=rx, occurrence=occ))
        moved.append((f, ln, nl + 1, num, a["before"], a["occurrence"], rx, occ))

    added = []
    for f, snip, k, num, (kind, ref) in NEW:
        text = new[f]
        pos = [m.end() for m in re.finditer(re.escape(snip), text)]
        p = pos[k]
        if not text[p:].startswith(num) or (len(text) > p + len(num) and re.match(r"[\d,.]\d", text[p + len(num):p + len(num) + 2])):
            raise SystemExit(f"STOP: {f}: '{num}' does not follow '{snip}' (occurrence {k})")
        v = source_value(kind, ref)
        if Fraction(num.replace(",", "").rstrip("%")) != Fraction(v.replace(",", "")):
            raise SystemExit(f"STOP: {f}: '{num}' after '{snip}', the source gives {v}")
        ln = text.count("\n", 0, p) + 1
        s = p - (text.rfind("\n", 0, p) + 1)
        if (f, ln, s) in anchored:
            raise SystemExit(f"STOP: {f} line {ln}: '{num}' has an anchor already")
        anchored.add((f, ln, s))
        rx, occ = make_anchor(f, ln, s)
        out.append({"file": f, "line_at_creation": ln, "number_at_creation": num, "before": rx, "occurrence": occ, "kind": kind,
                    "ref": json.dumps(ref, ensure_ascii=False), "v28_file": "", "v28_line": ""})
        added.append((f, ln, num, ref["table"], ref.get("col")))
    for (kind, ref), num, why in SAME:
        if Fraction(source_value(kind, ref)) != Fraction(num):
            raise SystemExit(f"STOP: {why}: the source gives {source_value(kind, ref)}")

    # numbers on new or changed lines without an anchor
    not_added, missing = [], []
    for f in files:
        a, b = old[f].split("\n"), new[f].split("\n")
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            for j in range(j1, j2):
                line = b[j]
                cover = []
                for rx, why in REASONS:
                    cover += [(m.start(), m.end(), why) for m in re.finditer(rx, line)]
                for m in re.finditer(con.DOCNUM, line):
                    if (f, j + 1, m.start(1)) in anchored:
                        continue
                    why = next((w for s0, e0, w in cover if s0 <= m.start(1) < e0), None)
                    if why is None and m.start() > 0 and (line[m.start() - 1].isalpha() or line[m.start() - 1] in "_"):
                        why = "part of a name (for example v38, table21, fig11)"
                    if why is None:
                        missing.append(f"{f} line {j + 1}: '{m.group(1)}': ...{line[max(0, m.start() - 60):m.end() + 10]}")
                        continue
                    not_added.append({"file": f, "line": j + 1, "number": m.group(1), "text_before": line[max(0, m.start(1) - 40):m.start(1)], "reason": why})
    if missing:
        raise SystemExit("STOP: numbers with neither an anchor nor a reason:\n  " + "\n  ".join(missing))
    with open(OUT, "w", encoding="utf-8", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    with open(OUT_NOT, "w", encoding="utf-8-sig", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=["file", "line", "number", "text_before", "reason"])
        w.writeheader()
        w.writerows(not_added)
    print(f"{len(out)} anchors written to {OUT.relative_to(ROOT)}: {len(old_anchors)} of v37 ({len(moved)} moved), {len(added)} new")
    for f, ln, nl, num, ob, oo, rx, occ in moved:
        print(f"  moved {f} line {ln} -> {nl}, number {num}: [{oo}] {ob[-50:]}  ->  [{occ}] {rx[-50:]}")
    for f, ln, num, t, c in added:
        print(f"  new {f} line {ln}: {num} = {t} {c}")
    print(f"{len(not_added)} numbers without an anchor written to {OUT_NOT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
