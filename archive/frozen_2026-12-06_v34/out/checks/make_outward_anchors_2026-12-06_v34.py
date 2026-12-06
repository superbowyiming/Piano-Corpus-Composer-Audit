"""Write out/checks/outward_number_anchors_2026-12-06_v34.csv (Purpose A, round v34, 2026-12-06).

In v34 the README was rewritten for a general audience and its earlier text was moved unchanged to docs/PROJECT_RECORD.md.
The anchors of v28 (out/checks/outward_number_anchors_2026-12-04_v28.csv) say where a number stands by the text before it on its
line and by which occurrence it is; this script finds each of them again and writes the same kind of row (same logic as
out/checks/make_outward_anchors_2026-12-04_v28.py: the text before the number on its line, digits generalised, as short as is unique
outside history spans), with the source (kind and ref) unchanged:
  1. Each v28 anchor is resolved in the texts it was made on (the copies in archive/frozen_2026-12-06_v33/), which gives the number,
     its line and its place in the line.
  2. That line is looked up, character for character, in the current texts: README.md and docs/PROJECT_RECORD.md for an anchor of
     README.md, the same file otherwise. It must be found exactly once; otherwise the script stops.
  3. The numbers of the new README that have no anchor after step 2 are tied to a source: the v28 anchor of the earlier README with the
     same number and the same quantity (NEW_README below, one entry per number, checked against the earlier anchor), or, for a number
     that the earlier README did not have, a results-table cell. A number of the new README that the earlier README did not have and
     that cannot be tied to a results table stops the script. Numbers of the new README that the earlier README also had and that
     were not anchored in v28 either are listed with the v28 reason in out/checks/outward_number_anchors_not_added_2026-12-06_v34.csv.
Every anchor is checked against its source before the file is written. Writes only these two files; refuses to overwrite either.
Usage (from the project root): python out/checks/make_outward_anchors_2026-12-06_v34.py"""
import csv
import importlib.util
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from half_up import half_up  # noqa: E402

OLD_ANCHORS = ROOT / "out/checks/outward_number_anchors_2026-12-04_v28.csv"
OLD_NOT_ADDED = ROOT / "out/checks/outward_number_anchors_not_added_2026-12-04_v28.csv"
OLD_TEXTS = ROOT / "archive/frozen_2026-12-06_v33"   # the texts as they were before this round
OUT = ROOT / "out/checks/outward_number_anchors_2026-12-06_v34.csv"
OUTX = ROOT / "out/checks/outward_number_anchors_not_added_2026-12-06_v34.csv"
FILES = ["README.md", "docs/PROJECT_RECORD.md", "results/README.md", "results/figures/README.md", "docs/METHODS.md",
         "docs/supervisor_summary_2026-12-02.md", "validation/en/README.md"]
MOVED_TO = {"README.md": ["README.md", "docs/PROJECT_RECORD.md"]}
# numbers of the new README that are not on a line of the earlier README: (text just before the number, number) ->
# (line of the earlier README, text just before the number there) whose v28 anchor gives the same quantity
NEW_README = {
    ("Only ", "29.3%"): (13, "Only "),
    ("Only 29.3% of the ", "10,485"): (13, "Only 29.3% of the "),
    ("The rate rises from ", "19.3%"): (13, "the rate rises from "),
    ("one work in the list to ", "67.6%"): (13, "one work in the list to "),
    ("MusicBrainz gives a nationality for ", "2,831"): (14, "MusicBrainz gives a nationality for "),
    ("IMSLP nationality categories for ", "8,292"): (14, "IMSLP nationality categories for "),
    ("Brazil is ", "1.4%"): (14, "Brazil is "),
    ("Brazilian people are ", "10.51%"): (14, "Brazilian people are "),
    ("Brazil is ", "10.5%"): (14, "and "),
    ("Brazilian people are ", "1.3%"): (15, "Brazilian people make up "),
    ("candidate list but ", "5.0%"): (15, "candidate list but "),
    ("where ", "82.8%"): (15, "where "),
    ("Of the ", "190"): (15, "of the "),
    ("candidate list, ", "33"): (15, "candidate list, "),
    ("33 (", "17.4%"): (15, "33 ("),
    ("composer table, the ", "2,786"): (15, "(the list of "),
    ("against at most ", "16.8%"): (15, "against at most "),
    ("Only ", "1"): (16, "Only "),
    ("Only 1 of the ", "43"): (16, "Only 1 of the "),
    ("PBSCR 100 takes ", "2.7%"): (17, "PBSCR 100 takes "),
    ("2.7% of the ", "3,726"): (17, "2.7% of the "),
    ("but ", "8.8%"): (17, "but "),
    ("Russian people and ", "4.6%"): (17, "Russian people and "),
    ("against ", "0.9%"): (17, "against "),
    ("none of the ", "14"): (17, "none of the "),
    ("Of the ", "130"): (18, "Of the "),
    ("disagrees with MusicBrainz, ", "17"): (18, "disagrees with MusicBrainz, "),
    ("the reasons of ", "82"): (18, ": "),
    ("82 rows are supported, ", "48"): (18, "82 rows supported, "),
    ("Romantic period category, ", "14.76%"): (31, "Romantic period category, "),
    ("14.76% to ", "23.64%"): (31, "(MusicBrainz) to "),
    ("against ", "12.60%"): (31, "against "),
    ("12.60% to ", "15.26%"): (31, "12.60% to "),
    ("composer table, ", "2.58%"): (31, "composer table, "),
    ("2.58% to ", "4.14%"): (31, "2.58% to "),
    ("PBSCR 100 and ", "0.00%"): (31, "PBSCR 100 and "),
    ("0.00% to ", "2.00%"): (31, "0.00% to "),
    ("of the ", "25"): (31, "of the "),
    ("fewer than ", "5"): (33, "fewer than "),
}

# numbers of the new README that are not data (as the 235 numbers that v28 left out of the trace as not data): (text before, number) -> reason
NOT_DATA = {("CC BY-NC-SA ", "4.0"): "version of the licence named CC BY-NC-SA 4.0, not a number of the data (v28 left version numbers out of the trace)"}


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rows_of(p, enc="utf-8-sig"):
    with open(p, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))


def main():
    for p in (OUT, OUTX):
        if p.exists():
            raise SystemExit(f"STOP: {p} exists; this script does not overwrite")
    con = load(ROOT / "out/checks/check_outward_numbers.py")
    v28 = load(ROOT / "out/checks/make_outward_anchors_2026-12-04_v28.py")
    V = con.computed(ROOT)
    old_anchors = rows_of(OLD_ANCHORS, "utf-8")
    old = {f: (OLD_TEXTS / f).read_text(encoding="utf-8-sig") for f in {a["file"] for a in old_anchors}}
    new = {f: (ROOT / f).read_text(encoding="utf-8-sig") for f in FILES}
    hist = lambda f, t: con.history(t, f)

    def resolve(f, text, before, occ):
        ms = [m for m in re.finditer(before + con.DOCNUM, text) if not any(a <= m.start() < b for a, b in hist(f, text))]
        m = ms[occ]
        ln = text.count("\n", 0, m.start(1)) + 1
        line_start = text.rfind("\n", 0, m.start(1)) + 1
        return m.group(1), ln, m.start(1) - line_start

    def make_anchor(f, ln, s):
        """As in v28: the shortest prefix on the line that is unique outside history spans (or the whole line)."""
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

    out, notadded, report = [], [], Counter()
    covered = set()   # (file, line, column) of numbers that have an anchor
    # 1 and 2: the v28 anchors, found again
    for a in old_anchors:
        f = a["file"]
        num, ln, s = resolve(f, old[f], a["before"], int(a["occurrence"]))
        line = old[f].split("\n")[ln - 1]
        where = [(g, i) for g in MOVED_TO.get(f, [f]) for i, l in enumerate(new[g].split("\n"), 1) if l == line]
        if len(where) != 1:
            raise SystemExit(f"STOP: {f} line {ln} ({num}): the line is found {len(where)} times in {MOVED_TO.get(f, [f])}")
        g, nl = where[0]
        rx, occ = make_anchor(g, nl, s)
        out.append({"file": g, "line_at_creation": nl, "number_at_creation": num, "before": rx, "occurrence": occ, "kind": a["kind"], "ref": a["ref"],
                    "v28_file": f, "v28_line": ln})
        covered.add((g, nl, s))
        report[(f, g)] += 1
    # 3: numbers of the new README that are not on a line of the earlier README
    oldR = old["README.md"]
    oldL = oldR.split("\n")
    old_nums = {m.group(0) for l in oldL if not l.lstrip().startswith(("|---", "```")) for m in v28.NUM.finditer(v28.mask(l))}
    by_pos = {}
    for a in old_anchors:
        if a["file"] == "README.md":
            num, ln, s = resolve("README.md", oldR, a["before"], int(a["occurrence"]))
            by_pos[(ln, s)] = a
    nx = {(r["行号"], r["数"]): r["reason"] for r in rows_of(OLD_NOT_ADDED) if r["文件"] == "README.md"}
    used = set()
    L = new["README.md"].split("\n")
    for i, l in enumerate(L, 1):
        if l.lstrip().startswith(("|---", "```")):
            continue
        for m in v28.NUM.finditer(v28.mask(l)):
            num, s = m.group(0), m.start()
            if ("README.md", i, s) in covered:   # found again in step 2
                continue
            key = next((k for k in NEW_README if k[1] == num and l[:s].endswith(k[0]) and (i, k) not in used), None)
            if key:
                used.add((i, key))
                oln, opre = NEW_README[key]
                ol = oldL[oln - 1]
                cands = [p for p in by_pos if p[0] == oln and ol[:p[1]].endswith(opre)
                         and resolve("README.md", oldR, by_pos[p]["before"], int(by_pos[p]["occurrence"]))[0] == num]
                if not cands and num in old_nums:   # the earlier README had it on that line, but v28 did not anchor it
                    notadded.append({"file": "README.md", "line": i, "number": num, "text_before": l[max(0, s - 60):s],
                                     "reason": f"earlier README line {oln}, not anchored in v28: " + nx.get((str(oln), num), "no v28 reason found for this line")})
                    continue
                if len(cands) != 1:
                    raise SystemExit(f"STOP: README.md line {i} ({num}): {len(cands)} anchors of the earlier README line {oln} after {opre!r}")
                a = by_pos[cands[0]]
                rx, occ = make_anchor("README.md", i, s)
                out.append({"file": "README.md", "line_at_creation": i, "number_at_creation": num, "before": rx, "occurrence": occ, "kind": a["kind"], "ref": a["ref"],
                            "v28_file": "README.md", "v28_line": oln})
                covered.add(("README.md", i, s))
                report[("README.md (new sentence)", "README.md")] += 1
            elif any(num == n_ and l[:s].endswith(pre) for pre, n_ in NOT_DATA):
                pre = next(pre for pre, n_ in NOT_DATA if num == n_ and l[:s].endswith(pre))
                notadded.append({"file": "README.md", "line": i, "number": num, "text_before": l[max(0, s - 60):s], "reason": "not data: " + NOT_DATA[(pre, num)]})
            elif num in old_nums:
                reason = next((r for (ln_, n_), r in nx.items() if n_ == num), "not anchored in v28 either (not a number of the trace that could be tied to a source)")
                notadded.append({"file": "README.md", "line": i, "number": num, "text_before": l[max(0, s - 60):s], "reason": "the earlier README had this number; " + reason})
            else:
                raise SystemExit(f"STOP: README.md line {i}: {num} after {l[max(0, s - 60):s]!r} is new in the README and has no source in this script")
    missing = [k for k in NEW_README if not any(k == u[1] for u in used)]
    if missing:
        raise SystemExit(f"STOP: entries of NEW_README not used: {missing}")
    # every anchor against its source, as check_outward_numbers.check_anchors does
    tables = {}
    for o in out:
        text = new[o["file"]]
        num, ln, s = resolve(o["file"], text, o["before"], int(o["occurrence"]))
        if (ln, num) != (o["line_at_creation"], o["number_at_creation"]):
            raise SystemExit(f"STOP: anchor of {o['file']} line {o['line_at_creation']} resolves to line {ln} ({num})")
        dn = num.replace(",", "").rstrip("%")
        d = len(dn.split(".")[1]) if "." in dn else 0
        ref = json.loads(o["ref"])
        if o["kind"] == "func":
            v = V[ref["name"]]
            want = str(half_up(v, d)) if isinstance(v, Fraction) else str(v)
        else:
            t = tables.setdefault(ref["table"], rows_of(ROOT / ref["table"]))
            hit = [r for r in t if all(r.get(k) == v for k, v in ref["row"].items())]
            assert len(hit) == 1, ref
            if o["kind"] == "cell":
                want = hit[0][ref["col"]].replace(",", "")
            else:
                want = str(half_up(Fraction(100) * Fraction(hit[0][ref["num"]].replace(",", "")) / Fraction(hit[0][ref["den"]].replace(",", "")), d))
        if Fraction(dn) != Fraction(want):
            raise SystemExit(f"STOP: {o['file']} line {ln}: {num}, the source gives {want}")
    cols = ["file", "line_at_creation", "number_at_creation", "before", "occurrence", "kind", "ref", "v28_file", "v28_line"]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    with open(OUTX, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "line", "number", "text_before", "reason"])
        w.writeheader()
        w.writerows(notadded)
    print(len(out), "anchors;", len(old_anchors), "from v28;", dict(report), "; new README numbers not anchored:", len(notadded))


if __name__ == "__main__":
    main()
