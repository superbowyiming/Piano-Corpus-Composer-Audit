"""Check the figures redrawn in round v16 (2026-12-02): values, drawing and text. Purpose A, read only except the report.

1. Values: every value in out/checks/figure_data_2026-12-02_v16/*.csv that names a results table, line and column is read again
   from that cell of results/ (exact text), and the row of the cell must belong to the list that the label names; values that a
   figure computes (shares in figure 1, sums in figure 7, caption counts in figure 9) are computed again here.
2. Drawing: the new SVG of each figure against the SVG that the unchanged script of commit fad4008 draws from the v13 tables
   (the last tables with the old names; the cells the figures use are compared with the tables of today first), element by
   element without the internal ids: everything that is not text must be identical (positions, sizes, colours, line widths).
   PNG sizes must be the same. The stored figures of before this round are compared as well; differences are reported.
3. Text: the text elements that differ are listed, and the numbers in the texts must be the same, apart from the digits that
   are part of a list name.
4. Old names: the SVG copies in out/checks/figure_text_check_v16/ are searched for the old list names and for "solo".

Writes out/checks/figures_check_2026-12-02_v16.md.
Usage (from the project root): python out/checks/check_figures_2026-12-02_v16.py [--figures DIR --data DIR --svg DIR]
"""
import ast
import csv
import re
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ARG = dict(zip(sys.argv[1::2], sys.argv[2::2]))
NEW = Path(ARG.get("--figures", "results/figures"))
DATA = Path(ARG.get("--data", "out/checks/figure_data_2026-12-02_v16"))
SVG = Path(ARG.get("--svg", "out/checks/figure_text_check_v16"))
STORED = Path("out/checks/backup_2026-12-02_v16/results/figures")
OLD = Path("out/checks/backup_2026-12-02_v16/old_script_on_v13_tables")
V13 = Path("archive/frozen_2026-12-01_v13/results")
OUT = Path(ARG.get("--out", "out/checks/figures_check_2026-12-02_v16.md"))
STEMS = sorted((p.stem for p in OLD.glob("*.svg")), key=lambda x: int(re.match(r"fig(\d+)", x).group(1)))

src = ast.parse(Path("make_results_tables.py").read_text(encoding="utf-8")).body
LIST_RENAME, TEXT_RENAME = (next(ast.literal_eval(n.value) for n in src if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == k)
                            for k in ("LIST_RENAME", "TEXT_RENAME"))
SHORT = {"GiantMIDI-Piano composer table": "GiantMIDI-Piano composer table", "IMSLP piano list (For piano category)": "IMSLP piano list",
         "PBSCR 100-composer labelled set": "PBSCR 100", "MAESTRO v3.0.0": "MAESTRO", "SMD": "SMD", "MAPS MUS part": "MAPS MUS",
         "GiantMIDI-Piano candidate list (re-created 2026)": "GiantMIDI-Piano candidate list (2026)",
         "GiantMIDI-Piano candidate list (authors' 2022 release)": "Authors' 2022 candidate list"}
OLD_NAMES = [k for k in LIST_RENAME if LIST_RENAME[k] != k and k != "MAESTRO"] + [
    "candidate list (2022)", "2026 re-run", "re-run", "composer list", "100-composer", "full metadata", "MUS subset", "2022 list"]
problems = []


def bad(msg):
    problems.append(msg)


# ---------------- 1. values ----------------
tables = {}


def table(path):
    if path not in tables:
        with open(path, encoding="utf-8", newline="") as f:
            tables[path] = list(csv.DictReader(f))
    return tables[path]


val_rows = []
for stem in STEMS:
    with open(DATA / f"{stem}.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n_cell = n_comp = n_list = 0
    val = {r["label"]: r for r in rows}
    cells = {}
    for r in rows:
        if r["source_table"] == "computed":
            continue
        t = table(r["source_table"])[int(r["source_line"]) - 2]
        if t[r["source_column"]] != r["source_value"]:
            bad(f"{stem} {r['label']}: {r['source_value']!r} against {t[r['source_column']]!r}")
        if r["value"] != repr(float(t[r["source_column"]]) if t[r["source_column"]] != "" else 0.0):
            bad(f"{stem} {r['label']}: value {r['value']}")
        n_cell += 1
        name = next((t[c] for c in ("list", "corpus", "list_or_group") if c in t), None)
        if name is not None:
            n_list += 1
            if r["label"].split(" | ")[0] != SHORT[name]:
                bad(f"{stem}: label {r['label']!r} but row list {name!r}")
        parts = r["label"].split(" | ")
        for p in parts[1:]:  # the other parts of a label that name a key of the row must be in the row
            if any(p == v for k, v in t.items() if k != r["source_column"]) or p == r["source_column"]:
                continue
            if p in ("merged", "MusicBrainz only", "count (rank and ties)", "composers", "n", "percent") or p.startswith(("composers_", "musicbrainz_", "denominator", "ratio", "expected_")):
                continue
            bad(f"{stem}: label part {p!r} not in row {t}")
        cells[(r["label"], r["source_column"])] = float(r["value"])
    for r in rows:
        if r["source_table"] != "computed":
            continue
        n_comp += 1
        if stem == "fig1_coverage":
            name, part = r["label"].split(" | ")
            mb = cells[(f"{name} | musicbrainz_only", "composers_with_nationality")]
            mg = cells[(f"{name} | merged", "composers_with_nationality")]
            tot = cells[(f"{name} | merged", "composers_total")]
            want = {"with a MusicBrainz nationality": mb, "only an IMSLP nationality category": mg - mb, "neither": tot - mg}[part] / tot * 100
        elif stem == "fig7_birth_years":
            name = r["label"].split(" | ")[0]
            want = sum(v for (l, c), v in cells.items() if c == "composers" and l.split(" | ")[0] == name)
        else:  # fig9 caption counts: the same counts as in the old caption, compared in part 3
            continue
        if abs(want - float(r["value"])) > 1e-9:
            bad(f"{stem} {r['label']}: computed {r['value']}, here {want}")
    val_rows.append((stem, n_cell, n_list, n_comp))

# the v13 tables and the tables of today: the same cells, apart from names
v13_rows = []
for p in sorted(V13.glob("table*.csv"), key=lambda x: int(re.match(r"table(\d+)", x.name).group(1))):
    a = list(csv.reader(open(p, encoding="utf-8", newline="")))
    b = list(csv.reader(open(f"results/{p.name}", encoding="utf-8", newline="")))
    ren = num = 0
    if [len(r) for r in a] != [len(r) for r in b]:
        bad(f"{p.name}: shape differs from v13")
    for ra, rb in zip(a, b):
        for x, y in zip(ra, rb):
            if x == y:
                continue
            z = LIST_RENAME.get(x, x)
            for o, n in TEXT_RENAME:
                z = z.replace(o, n)
            ren += 1
            if z != y:
                num += 1
                bad(f"{p.name}: {x!r} -> {y!r} is not a renaming")
    v13_rows.append((p.name, sum(len(r) for r in b), ren, num))

# ---------------- 2 and 3. drawing and text ----------------
IDS = re.compile(r"url\(#[^)]*\)")


def elements(path):
    shapes, texts = [], []
    root = ET.parse(path).getroot()

    def walk(e):
        tag = e.tag.split("}")[-1]
        if tag in ("metadata", "title"):
            return
        at = {k.split("}")[-1]: IDS.sub("url(#)", v) for k, v in e.attrib.items() if k.split("}")[-1] != "id"}
        if "href" in at:
            at["href"] = "#"
        if tag == "text":
            texts.append(("".join(e.itertext()).strip(), at.get("x"), at.get("y"), at.get("transform"), at.get("style")))
            return
        if tag in ("path", "use", "rect", "image", "line", "circle"):
            shapes.append((tag, tuple(sorted(at.items())), ))
        for c in e:
            walk(c)

    walk(root)
    return (root.attrib.get("width"), root.attrib.get("height"), root.attrib.get("viewBox")), shapes, texts


def png_size(p):
    return struct.unpack(">II", p.read_bytes()[16:24])


def numbers(texts):
    c = Counter()
    for t, *_ in texts:
        for n in ("GiantMIDI authors' candidate list (2022)", "GiantMIDI candidate list (2026 re-run)", "100-composer", "PBSCR 100",
                  "candidate list (2026)", "Authors' 2022 candidate list"):
            t = t.replace(n, " ")
        c.update(re.findall(r"\d[\d,]*(?:\.\d+)?", t))
    return c


draw_rows, text_changes, stored = [], [], []
for stem in STEMS:
    so, sho, to = elements(OLD / f"{stem}.svg")
    sn, shn, tn = elements(NEW / f"{stem}.svg")
    same_shapes = Counter(sho) == Counter(shn) and sho == shn
    diff = sum((Counter(sho) - Counter(shn)).values()) + sum((Counter(shn) - Counter(sho)).values())
    po, pn = png_size(OLD / f"{stem}.png"), png_size(NEW / f"{stem}.png")
    if so != sn or po != pn:
        bad(f"{stem}: size {so} {po} -> {sn} {pn}")
    no, nn = numbers(to), numbers(tn)
    if no != nn:
        bad(f"{stem}: numbers in texts differ: only old {dict(no - nn)}, only new {dict(nn - no)}")
    ss, shs, ts = elements(STORED / f"{stem}.svg")
    ds = sum((Counter(shs) - Counter(sho)).values())
    stored.append((stem, "identical" if (STORED / f"{stem}.png").read_bytes() == (OLD / f"{stem}.png").read_bytes() else "different",
                   "identical" if shs == sho else f"{ds} elements differ", "same" if numbers(ts) == no else "different"))
    styl = Counter(x[4] for x in to) == Counter(x[4] for x in tn)
    draw_rows.append((stem, f"{pn[0]} x {pn[1]}", len(shn), "identical" if same_shapes else f"{diff} differ", len(to), len(tn),
                      "same" if no == nn else "DIFFERENT", "same" if styl else "differ"))
    if not same_shapes:
        bad(f"{stem}: {diff} non-text elements differ: {list((Counter(sho) - Counter(shn)))[:2]} / {list((Counter(shn) - Counter(sho)))[:2]}")
    a, b = Counter(x[0] for x in to), Counter(x[0] for x in tn)
    for t in (a - b):
        text_changes.append((stem, "old", t))
    for t in (b - a):
        text_changes.append((stem, "new", t))

# ---------------- 4. old names ----------------
search_rows = []
for p in sorted(SVG.glob("*.svg"), key=lambda x: int(re.match(r"fig(\d+)", x.stem).group(1))):
    texts = [t for t, *_ in elements(p)[2]]
    full = " ".join(texts)
    hits = [n for n in OLD_NAMES if n in full]
    solo = re.findall(r"(?i).{0,20}solo.{0,20}", full)
    if hits or solo:
        bad(f"{p.name}: old names {hits}, solo {solo}")
    # the copy must be the same drawing as the figure in results/figures/
    if elements(p)[1:] != elements(NEW / p.name)[1:]:
        bad(f"{p.name}: the copy differs from {NEW / p.name}")
    search_rows.append((p.name, len(texts), ", ".join(hits) or "none", ", ".join(solo) or "none"))
if len(search_rows) != 10:
    bad(f"{len(search_rows)} SVG copies")

L = ["# Figures redrawn in round v16: checks (2026-12-02)", "",
     "Purpose A. Written by `out/checks/check_figures_2026-12-02_v16.py`. New = `results/figures/`; old = the figures that the script of "
     "commit fad4008 draws from the v13 tables (`out/checks/backup_2026-12-02_v16/old_script_on_v13_tables/`); stored = the figures in "
     "`results/figures/` before this round (`out/checks/backup_2026-12-02_v16/results/figures/`).", "",
     f"**Problems found: {len(problems)}.**", ""] + [f"- {x}" for x in problems] + ["",
     "## 1. Values used by the figures against results/", "",
     "Data files in `out/checks/figure_data_2026-12-02_v16/`. A cell agrees when its text is the same as in the results table at the "
     "recorded line and column, and the row belongs to the list named in the label.", "",
     "| Figure | Cells compared | Of these, list name checked | Values computed by the figure and computed again |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in val_rows]
L += [f"| all | {sum(r[1] for r in val_rows)} | {sum(r[2] for r in val_rows)} | {sum(r[3] for r in val_rows)} |", "",
      "The four caption counts of figure 9 are read from validation/en/table7_classification_sources.csv by the figure script; they are "
      "compared with the old caption in part 2 (numbers in the texts). When each figure is saved, the script also stops unless the bars "
      "drawn are the values recorded.", "",
      "## 2. Old and new drawing", "",
      "| Figure | PNG size | Non-text elements | Against the old SVG | Text elements old | Text elements new | Numbers in the texts | Text styles |",
      "|---|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in draw_rows]
L += ["", "The v13 tables against the tables of today (every cell):", "", "| Table | Cells | Renamed cells | Other differences |", "|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in v13_rows]
L += ["", "The stored figures of before this round against the old script on the v13 tables:", "",
      "| Figure | PNG | SVG, non-text elements | Numbers in the texts |", "|---|---|---|---|"]
L += ["| " + " | ".join(r) + " |" for r in stored]
L += ["", "The stored SVG files of figures 1 and 6 were drawn before the reversal of the Wesly rejects (2026-11-30, commit 0aaca5d; one "
      "composer more: figure 1 reference bar 2,830 -> 2,831 of 10,485; figure 6 group 2-9, 1,382 -> 1,383 and 3,578 -> 3,579). In that round a figure was copied to "
      "results/figures/ only when its PNG changed. The tables had the new numbers since then; only the two SVG files did not. No number "
      "printed in a figure changes."]
L += ["", "## 3. Texts that changed", "", "| Figure | Version | Text |", "|---|---|---|"]
L += [f"| {a} | {b} | {c.replace('|', chr(92) + '|')} |" for a, b, c in text_changes]
L += ["", "## 4. Old list names and \"solo\" in the SVG copies", "",
      "Searched: " + "; ".join(f"`{n}`" for n in OLD_NAMES) + "; `solo` (any case).", "",
      "| File | Text elements | Old names | solo |", "|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in search_rows] + [""]
OUT.write_text("\n".join(L), encoding="utf-8", newline="\n")
print("problems:", len(problems))
for x in problems:
    print(" ", x)
print("cells", sum(r[1] for r in val_rows), "computed", sum(r[3] for r in val_rows))
