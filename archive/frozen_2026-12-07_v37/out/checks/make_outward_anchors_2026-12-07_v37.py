"""Write out/checks/outward_number_anchors_2026-12-07_v37.csv (Purpose A, round v37, 2026-12-07).

In v37 the dates of the outward texts were written as YYYY-MM-DD only: times of day and time zones were removed, and dates such as
"15-16 November 2026" were written as "2026-11-15 and 2026-11-16". An anchor of out/checks/outward_number_anchors_2026-12-06_v34.csv
names the text before a number on its line (digits generalised); where that text held a removed time, the anchor no longer matches.
This script keeps every v34 anchor whose line is unchanged, row for row, and remakes only the anchors on lines changed in this round:
  1. Each v34 anchor is resolved in the texts it was last checked on (the copies in archive/frozen_2026-12-07_v36/), which gives the
     number, its line and its place in the line.
  2. If that line is found unchanged in the current file, the v34 row is kept as it is.
  3. Otherwise the replacements of this round (EDITS below) are applied to the line and to the text before the number. The new line
     must be found exactly once in the current file and the same number must stand at the new place; the anchor is then made again
     as in v28 and v34 (the shortest text before the number on its line that is unique outside history spans, digits generalised).
     Source (kind and ref) is unchanged.
Every anchor is checked against its source by out/checks/check_outward_numbers.py after ANCHORS there is set to the new file.
Writes only out/checks/outward_number_anchors_2026-12-07_v37.csv; refuses to overwrite it; prints the anchors it remade.
Usage (from the project root): python out/checks/make_outward_anchors_2026-12-07_v37.py"""
import csv
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD_ANCHORS = ROOT / "out/checks/outward_number_anchors_2026-12-06_v34.csv"
OLD_TEXTS = ROOT / "archive/frozen_2026-12-07_v36"   # the texts as they were before this round
OUT = ROOT / "out/checks/outward_number_anchors_2026-12-07_v37.csv"
# the replacements of this round in the outward texts (old text, new text), as applied to the files
EDITS = [
    ("Crawl finished about 2026-10-14 (file modification time, New Zealand time)", "Crawl finished about 2026-10-14 (file modification time)"),
    ("File written 2026-09-15 20:52 (+12:00)", "File written 2026-09-15"),
    ("| 2026-11-23 11:16 UTC |", "| 2026-11-23 |"),
    ("| last replication 2026-11-04 00:22:23 UTC (schema sequence", "| last replication 2026-11-04 (schema sequence"),
    ("2026-11-22 (periods, pages, dates), UTC |", "2026-11-22 (periods, pages, dates) |"),
    ("| 2026-11-20 10:32 UTC |", "| 2026-11-20 |"),
    ("The MB date was read for this document from the table", "Dates are given as YYYY-MM-DD. Dates of web requests and of the MusicBrainz "
     "mirror are UTC dates; other dates are New Zealand dates. The MB date was read for this document from the table"),
    ("last replication 2026-11-04 00:22:23 UTC. All project scripts", "last replication 2026-11-04. All project scripts"),
    ("born 1861, died 17 January 1894", "born 1861, died 1894-01-17"),
    ("The decisions were made on 15–16 November 2026 and", "The decisions were made on 2026-11-15 and 2026-11-16 and"),
    ("(last replication 2026-11-04 00:22:23 UTC)", "(last replication 2026-11-04)"),
    ("Summary for the supervisor, 2 December 2026:", "Summary for the supervisor, 2026-12-02:"),
    ("frozen_2026-12-07_v36", "frozen_2026-12-07_v37"),
    ("to `archive/frozen_2026-12-06_v35/`) are kept unchanged.", "to `archive/frozen_2026-12-07_v36/`) are kept unchanged."),
]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def apply(s):
    for o, n in EDITS:
        s = s.replace(o, n)
    return s


def main():
    if OUT.exists():
        raise SystemExit(f"STOP: {OUT} exists; this script does not overwrite")
    con = load(ROOT / "out/checks/check_outward_numbers.py")
    with open(OLD_ANCHORS, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        cols, old_anchors = rd.fieldnames, list(rd)
    files = {a["file"] for a in old_anchors}
    old = {f: (OLD_TEXTS / f).read_text(encoding="utf-8-sig") for f in files}
    new = {f: (ROOT / f).read_text(encoding="utf-8-sig") for f in files}
    hist = lambda f, t: con.history(t, f)

    def resolve(f, text, before, occ):
        ms = [m for m in re.finditer(before + con.DOCNUM, text) if not any(a <= m.start() < b for a, b in hist(f, text))]
        m = ms[occ]
        ln = text.count("\n", 0, m.start(1)) + 1
        line_start = text.rfind("\n", 0, m.start(1)) + 1
        return m.group(1), ln, m.start(1) - line_start

    def make_anchor(f, ln, s):
        """As in v28 and v34: the shortest prefix on the line that is unique outside history spans (or the whole line)."""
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

    out, remade = [], []
    for a in old_anchors:
        f = a["file"]
        num, ln, s = resolve(f, old[f], a["before"], int(a["occurrence"]))
        line = old[f].split("\n")[ln - 1]
        newL = new[f].split("\n")
        if newL.count(line) == 1:
            out.append(a)
            continue
        nline, ns = apply(line), len(apply(line[:s]))
        where = [i for i, l in enumerate(newL, 1) if l == nline]
        if len(where) != 1 or not nline[ns:].startswith(num):
            raise SystemExit(f"STOP: {f} line {ln} ({num}): the changed line is found {len(where)} times, or the number moved")
        rx, occ = make_anchor(f, where[0], ns)
        b = dict(a, line_at_creation=where[0], number_at_creation=num, before=rx, occurrence=occ)
        out.append(b)
        remade.append((f, ln, where[0], num, a["before"], a["occurrence"], rx, occ))
    with open(OUT, "w", encoding="utf-8", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} anchors written to {OUT.relative_to(ROOT)}; {len(remade)} remade:")
    for f, ln, nl, num, ob, oo, rx, occ in remade:
        print(f"  {f} line {ln} -> {nl}, number {num}\n    before (v34): {ob} [occurrence {oo}]\n    before (v37): {rx} [occurrence {occ}]")


if __name__ == "__main__":
    main()
