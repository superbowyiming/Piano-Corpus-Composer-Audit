"""Check the figures redrawn in round v17 (2026-12-03): values, drawing, text. Purpose A, read only except the report.

Copied from check_figures_2026-12-02_v16.py and changed: old = the figures of commit 4c96364 (backup of this round), and the
only number that may differ is the label of figure 9 named in EXPECTED.

1. Values: every value in out/checks/figure_data_2026-12-03_v17/*.csv that names a results table, line and column is read again
   from that cell of results/ (exact text), and the row of the cell must belong to the list that the label names. Values that a
   figure computes (shares in figure 1, sums in figure 7, percentage labels) are computed again here from the counts, and for
   figures 2 and 4 also from the exact 1/n fractions of out/bias_chapter/nationality_merged_persons.csv; each label must be in
   the drawn SVG. The counts of figure 10 with one decimal are compared with the exact fractions too.
2. Tables of commit 4c96364 (frozen set v16) against the tables of today, cell by cell, with TEXT_RENAME.
3. Drawing and texts against the old SVG: everything that is not text must be identical; the numbers in the texts must be the same
   apart from EXPECTED.
4. Old names: the SVG copies in out/checks/figure_text_check_v17/ are searched for the old list names and for "solo".

Writes out/checks/figures_check_2026-12-03_v17.md.
Usage (from the project root): python out/checks/check_figures_2026-12-03_v17.py [--figures DIR --data DIR --svg DIR --out FILE]
"""
import ast
import csv
import re
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote

ARG = dict(zip(sys.argv[1::2], sys.argv[2::2]))
NEW = Path(ARG.get("--figures", "results/figures"))
DATA = Path(ARG.get("--data", "out/checks/figure_data_2026-12-03_v17"))
SVG = Path(ARG.get("--svg", "out/checks/figure_text_check_v17"))
OLD = Path("out/checks/backup_2026-12-03_v17/results/figures")
V16 = Path("archive/frozen_2026-12-02_v16/results")
EXPECTED = {"fig9_giantmidi_disagreements": (["31 (23.9%)"], ["31 (23.8%)"])}  # stem: texts only old, texts only new
OUT = Path(ARG.get("--out", "out/checks/figures_check_2026-12-03_v17.md"))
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


# ---------------- exact 1/n fractions (merged nationality) ----------------
consts = {n.targets[0].id: ast.literal_eval(n.value) for n in src if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("EN", "FIG_GROUP")}


def rows_of(p, enc="utf-8-sig"):
    with open(p, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))


rmap = {r["label"]: r["region"] for r in rows_of("validation/region_map.csv")}
people = defaultdict(list)
for r in rows_of("out/bias_chapter/nationality_merged_persons.csv"):
    people[r["名单"]].append(r)
pb = {r["key"]: r for r in people["PBSCR 元数据全集"]}
keys100 = [unquote(x).replace("_", " ").strip().removeprefix("Category:") for x in Path("raw/pbscr/100_class_list.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
people["PBSCR 100-composer list"] = [pb[k] for k in keys100]
EXACT = {}  # short name -> (regions, countries in the figure grouping, composers with a nationality)
for zh, ps in people.items():
    reg_, cou_, has_ = Counter(), Counter(), 0
    for r in ps:
        labels = r["合并后的标签"].split("; ") if r["合并后的标签"] else []
        has_ += bool(labels)
        for l in (labels[:1] if r["来源"] == "MB" else labels):
            v = Fraction(1) if r["来源"] == "MB" else Fraction(1, len(labels))
            reg_[rmap[l]] += v
            cou_[consts["FIG_GROUP"].get(l, l)] += v
    en = consts["EN"].get(zh, zh)
    EXACT[SHORT.get(LIST_RENAME.get(en, en), en)] = (reg_, cou_, has_)


def one_decimal(x):
    """Exact fraction to one decimal (half up); a tie (exactly on x.x5) is reported by the caller."""
    n = (x * 20 + 1) // 2
    return f"{n // 10}.{n % 10}"


# ---------------- 1. values ----------------
label_rows, f10_rows = [], []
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
            if p in ("merged", "MusicBrainz only", "count (rank and ties)", "composers", "n", "percent", "outside Europe") or p.startswith(("composers_", "matched_", "musicbrainz_", "denominator", "ratio", "expected_")):
                continue
            bad(f"{stem}: label part {p!r} not in row {t}")
        cells[(r["label"], r["source_column"])] = float(r["value"])
    svg_text = [t for t, *_ in elements(NEW / f"{stem}.svg")[2]]
    for r in rows:
        if r["source_table"] != "computed":
            continue
        n_comp += 1
        if r["element"] == "label":
            p = r["label"].split(" | ")
            exact, old_pct = None, None
            if stem == "fig2_regions_by_corpus":
                reg_, _, has_ = EXACT[p[0]]
                a, b = cells[(r["label"], "composers")], cells[(f"{p[0]} | composers_with_nationality", "composers_with_nationality")]
                exact = Fraction(100) * (has_ - reg_["Europe"]) / has_
                old_pct = next(t["percent"] for t in table("results/table8_regions.csv") if SHORT.get(t["list"]) == p[0] and t["nationality_source"] == "merged" and t["region"] == "outside Europe")
            elif stem == "fig4_countries_by_corpus":
                a = next(v for (l, c), v in cells.items() if l == f"{p[0]} | {p[1]} | count (rank and ties)")
                b = next(v for (l, c), v in cells.items() if l.startswith(f"{p[0]} | ") and c in ("composers_with_nationality_merged", "denominator"))
                exact = Fraction(100) * EXACT[p[0]][1][p[1]] / EXACT[p[0]][2]
                old_pct = next(v for (l, c), v in cells.items() if l == f"{p[0]} | {p[1]} | merged")
            elif stem == "fig6_long_tail":
                a, b = cells[(r["label"], "matched_to_musicbrainz")], cells[(r["label"] + " | composers", "composers")]
                old_pct = cells[(r["label"], "matched_percent")]
            elif stem == "fig7_birth_years":
                a = cells[(r["label"] + " | composers", "composers")]
                b = sum(v for (l, c), v in cells.items() if c == "composers" and l.split(" | ")[0] == p[0])
                old_pct = cells[(r["label"], "percent_of_composers_with_birth_year")]
            elif stem == "fig8_pbscr_selection":
                a, b = cells[(r["label"] + " | composers_in_pbscr_100", "composers_in_pbscr_100")], cells[(r["label"] + " | composers_in_pbscr_metadata", "composers_in_pbscr_metadata")]
                old_pct = cells[(r["label"], "selection_percent")]
            else:
                a, b = cells[(r["label"], "composers")], cells[(r["label"] + " | denominator", "denominator")]
                old_pct = next(t["percent"] for t in table("results/table7_giantmidi_errors.csv") if t["category"] == r["label"] and t["confidence"] == "" and t["row_type"] == "count")
            exact = Fraction(100) * Fraction(str(a)) / Fraction(str(b)) if exact is None else exact
            want = a / b * 100
            shown = f"{float(r['value']):.1f}"
            tie = (exact * 20).denominator == 1 and (exact * 20) % 2 == 1
            if abs(want - float(r["value"])) > 1e-9 or shown != one_decimal(exact) or tie:
                bad(f"{stem} {r['label']}: label {shown}, computed {want}, exact {float(exact)}, tie {tie}")
            if not any(f"{shown}%" in t for t in svg_text):
                bad(f"{stem} {r['label']}: {shown}% is not in the SVG")
            was = f"{float(old_pct):.1f}"
            label_rows.append((stem, r["label"], r["source_column"], f"{float(exact):.4f}", old_pct, was, shown, "CHANGED" if was != shown else "same"))
            continue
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
    if stem == "fig10_representation":
        for (l, c), v in cells.items():
            if c != "composers":
                continue
            p = l.split(" | ")
            reg_, _, has_ = EXACT[p[0]]
            e = has_ - reg_["Europe"] if p[1] == "outside Europe" else reg_[p[1]]
            two = f"{v:.0f}" if abs(v - round(v)) < 1e-9 else f"{v:.1f}"
            one = str(e.numerator) if e.denominator == 1 else f"{float(e):.1f}"
            if two != one:
                bad(f"fig10 {l}: {two} from the table, {one} from the exact fraction")
            tie = (e * 20).denominator == 1 and (e * 20) % 2 == 1
            f10_rows.append((l, v, float(e), two, "tie" if tie else ""))
    val_rows.append((stem, n_cell, n_list, n_comp))

# the tables of v16 and the tables of today: the same cells, apart from TEXT_RENAME
v16_rows, v16_cells = [], []
for p in sorted(V16.glob("table*.csv"), key=lambda x: int(re.match(r"table(\d+)", x.name).group(1))):
    a = list(csv.reader(open(p, encoding="utf-8", newline="")))
    b = list(csv.reader(open(f"results/{p.name}", encoding="utf-8", newline="")))
    ren = num = 0
    if [len(r) for r in a] != [len(r) for r in b]:
        bad(f"{p.name}: shape differs from v16")
    for i, (ra, rb) in enumerate(zip(a, b), 1):
        for j, (x, y) in enumerate(zip(ra, rb)):
            if x == y:
                continue
            z = x
            for o, n in TEXT_RENAME[-4:]:
                z = z.replace(o, n)
            ren += 1
            v16_cells.append((p.name, i, a[0][j], x, y))
            if z != y:
                num += 1
                bad(f"{p.name}: {x!r} -> {y!r} is not a renaming")
    v16_rows.append((p.name, sum(len(r) for r in b), ren, num, "identical" if p.read_bytes() == Path(f"results/{p.name}").read_bytes() else "changed"))

# ---------------- 2 and 3. drawing and text ----------------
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


draw_rows, text_changes = [], []
for stem in STEMS:
    so, sho, to = elements(OLD / f"{stem}.svg")
    sn, shn, tn = elements(NEW / f"{stem}.svg")
    same_shapes = Counter(sho) == Counter(shn) and sho == shn
    diff = sum((Counter(sho) - Counter(shn)).values()) + sum((Counter(shn) - Counter(sho)).values())
    po, pn = png_size(OLD / f"{stem}.png"), png_size(NEW / f"{stem}.png")
    if so != sn or po != pn:
        bad(f"{stem}: size {so} {po} -> {sn} {pn}")
    no, nn = numbers(to), numbers(tn)
    exp = EXPECTED.get(stem, ([], []))
    only_o, only_n = sorted((Counter(x[0] for x in to) - Counter(x[0] for x in tn)).elements()), sorted((Counter(x[0] for x in tn) - Counter(x[0] for x in to)).elements())
    if (only_o, only_n) != (sorted(exp[0]), sorted(exp[1])):
        bad(f"{stem}: texts only old {only_o}, only new {only_n}")
    if [x[1:] for x in to] != [x[1:] for x in tn]:
        bad(f"{stem}: positions or styles of texts differ")
    if stem not in EXPECTED and no != nn:
        bad(f"{stem}: numbers in texts differ: only old {dict(no - nn)}, only new {dict(nn - no)}")
    png_same = "identical" if (OLD / f"{stem}.png").read_bytes() == (NEW / f"{stem}.png").read_bytes() else "different"
    if png_same != ("different" if stem in EXPECTED else "identical"):
        bad(f"{stem}: PNG {png_same}")
    styl = Counter(x[4] for x in to) == Counter(x[4] for x in tn)
    draw_rows.append((stem, f"{pn[0]} x {pn[1]}", len(shn), "identical" if same_shapes else f"{diff} differ", len(to), len(tn),
                      "same" if no == nn else "the expected label", "same" if styl else "differ", png_same))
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

L = ["# Figures redrawn in round v17: checks (2026-12-03)", "",
     "Purpose A. Written by `out/checks/check_figures_2026-12-03_v17.py`. New = `results/figures/`; old = the figures of commit 4c96364 "
     "(`out/checks/backup_2026-12-03_v17/results/figures/`).", "",
     f"**Problems found: {len(problems)}.**", ""] + [f"- {x}" for x in problems] + ["",
     "## 1. Values used by the figures against results/", "",
     "Data files in `out/checks/figure_data_2026-12-03_v17/`. A cell agrees when its text is the same as in the results table at the "
     "recorded line and column, and the row belongs to the list named in the label.", "",
     "| Figure | Cells compared | Of these, list name checked | Values computed by the figure and computed again |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in val_rows]
L += [f"| all | {sum(r[1] for r in val_rows)} | {sum(r[2] for r in val_rows)} | {sum(r[3] for r in val_rows)} |", "",
      "The four caption counts of figure 9 are read from validation/en/table7_classification_sources.csv by the figure script and compared "
      "with the old caption in part 3.", "",
      "### 1.1 Percentage labels with one decimal", "",
      "Before = the two-decimal percentage of the table rounded again; now = computed from the counts. The exact value uses the 1/n fractions "
      "of the per-composer table in figures 2 and 4. The labels of figure 1 were always computed from counts; figure 5 prints the two decimals of the table, "
      "figure 8 prints its reference line with the two decimals of the table, and figure 10 prints the ratio with the two decimals and the "
      "expected count with the one decimal of the table, so none of these is rounded twice.", "",
      "| Figure | Label | Computed from | Exact value | Table | Before | Now | |", "|---|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(str(x).replace(" | ", ", ") for x in r) + " |" for r in label_rows]
L += ["", "### 1.2 Figure 10: counts with one decimal", "",
      "The table gives counts with two decimals and the figure prints one. Compared with the exact fractions: all printed counts are the same. "
      "Cells whose exact value lies exactly halfway (tie) are printed with Python's rounding (half to even) in both cases.", "",
      "| Cell | Table | Exact | Printed | |", "|---|---|---|---|---|"]
L += [f"| {a.replace(' | ', ', ')} | {b} | {c:.4f} | {d} | {e} |" for a, b, c, d, e in f10_rows if c != int(c)]
L += ["", "## 2. Tables of v16 against the tables of today (every cell and header)", "",
      "| Table | Cells | Renamed cells | Other differences | File |", "|---|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in v16_rows]
L += ["", "| Table | Line | Column | Before | Now |", "|---|---|---|---|---|"]
L += ["| " + " | ".join(str(x).replace("|", "/") for x in r) + " |" for r in v16_cells]
L += ["", "## 3. Old and new drawing", "",
      "| Figure | PNG size | Non-text elements | Against the old SVG | Text elements old | Text elements new | Numbers in the texts | Text styles | PNG |",
      "|---|---|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in draw_rows]
L += ["", "### 3.1 Texts that changed", "", "| Figure | Version | Text |", "|---|---|---|"]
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
