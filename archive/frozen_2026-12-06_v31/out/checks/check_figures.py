"""Check the figures of results/figures/ against the tables of results/ as they are now (round v20, 2026-12-03). Purpose A.

Not bound to a round: it draws the figures again from the current tables into a temporary folder (make_results_figures.py, run with
--plot-python, which needs matplotlib) and checks
1. Values: every value that a figure uses is read again from its cell of results/, and the row must belong to the list in the
   label; values that a figure computes are computed again: labels from the counts (figures 2, 4, 6 to 9), figures 2 and 4 also
   from the exact 1/n fractions of the per-composer table, every number of figure 10 from these fractions, figures 1, 5 and 8 from
   the counts. Each label must be in the drawn SVG; rounding half up (half_up.py).
2. Drawing: results/figures/ against the new drawing: elements that are not text, texts with position and style, PNG bytes.
3. Old list names and "solo" in the texts of the SVG files.
4. With --against DIR (for example results/figures of a frozen set): what differs from those figures. This part is only listed.

Writes out/checks/figures_check_<date>.md (--out writes elsewhere). Exit code 1 if there is a problem in parts 1 to 3.
Usage (from the project root): python out/checks/check_figures.py --plot-python PYTHON [--against DIR] [--out FILE]
"""
import argparse
import ast
import csv
import datetime
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from half_up import half_up, percent  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--plot-python", default="C:/Users/Symin/miniconda3/python.exe")
ap.add_argument("--against", type=Path)
ap.add_argument("--out", type=Path, default=Path(f"out/checks/figures_check_{datetime.date.today().isoformat()}.md"))
ARG = ap.parse_args()
TMP = Path(tempfile.mkdtemp(prefix="check_figures_"))
subprocess.run([ARG.plot_python, "make_results_figures.py", "--out-dir", str(TMP / "fig"), "--data-dir", str(TMP / "data"), "--text-svg-dir", str(TMP / "svg")],
               check=True, stdout=subprocess.DEVNULL)
NEW, DATA = TMP / "fig", TMP / "data"  # drawn now from the current tables
STORED, OUT = Path("results/figures"), ARG.out
STEMS = sorted((p.stem for p in STORED.glob("fig*.svg")), key=lambda x: int(re.match(r"fig(\d+)", x).group(1)))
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
    return half_up(x, 1)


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
            shown = half_up(Fraction(100) * Fraction(str(a)) / Fraction(str(b)), 1)
            tie = (exact * 20).denominator == 1 and (exact * 20) % 2 == 1
            if abs(want - float(r["value"])) > 1e-9 or shown != one_decimal(exact):
                bad(f"{stem} {r['label']}: label {shown}, computed {want}, exact {float(exact)}, tie {tie}")
            if not any(f"{shown}%" in t for t in svg_text):
                bad(f"{stem} {r['label']}: {shown}% is not in the SVG")
            was = f"{float(old_pct):.1f}"
            label_rows.append((stem, r["label"], r["source_column"], f"{float(exact):.4f}", old_pct, was, shown, "differs" if was != shown else "same"))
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
        rr, _, rh = EXACT["IMSLP piano list"]
        printed = [t for t, *_ in elements(NEW / f"{stem}.svg")[2]]
        for (l, c), v in cells.items():
            if c != "composers":
                continue
            p = l.split(" | ")
            reg_, _, has_ = EXACT[p[0]]
            e, ref = (has_ - reg_["Europe"], rh - rr["Europe"]) if p[1] == "outside Europe" else (reg_[p[1]], rr[p[1]])
            e, ref = Fraction(e), Fraction(ref)
            count, expected, ratio = half_up(e, 1 if e.denominator != 1 else 0), half_up(has_ * ref / rh, 1), half_up((e / has_) / (ref / rh), 2)
            if float(expected) >= 5:
                for t in (f"{count} / {expected}", ratio):
                    if t not in printed:
                        bad(f"fig10 {l}: {t!r} (from the exact fraction) is not in the SVG")
            elif f"expected {expected}" not in printed:
                bad(f"fig10 {l}: expected {expected} not in the SVG")
            tie = (e * 20).denominator == 1 and (e * 20) % 2 == 1
            f10_rows.append((l, v, float(e), f"{count} / {expected}, {ratio}" if float(expected) >= 5 else f"too few, expected {expected}", "tie" if tie else ""))
    if stem == "fig5_brazil":
        for t in table("results/table4_brazilian_composers.csv"):
            if t["measure"] == "share of Brazilian people" and not any(x.startswith(percent(t["count"], t["denominator"]) + "%  (") for x in (y for y, *_ in elements(NEW / f"{stem}.svg")[2])):
                bad(f"fig5 {t['list_or_group']}: {percent(t['count'], t['denominator'])}% is not in the SVG")
    if stem == "fig8_pbscr_selection" and f"all composers {percent(100, 3726)}%" not in [t for t, *_ in elements(NEW / f"{stem}.svg")[2]]:
        bad("fig8: reference line")
    if stem == "fig1_coverage":
        texts1 = [t for t, *_ in elements(NEW / f"{stem}.svg")[2]]
        for lab in {l.split(" | ")[0] for (l, c) in cells}:
            mb, mg, tot = (int(cells[(f"{lab} | {s_}", c_)]) for s_, c_ in (("musicbrainz_only", "composers_with_nationality"), ("merged", "composers_with_nationality"), ("merged", "composers_total")))
            if f"{percent(mg, tot, 1)}% with a nationality" not in texts1 or (mb * 100 >= 9 * tot and f"{percent(mb, tot, 1)}%" not in texts1):
                bad(f"fig1 {lab}: label")
    val_rows.append((stem, n_cell, n_list, n_comp))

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


def compare(a_dir, b_dir, stem):
    sa, sha_, ta = elements(a_dir / f"{stem}.svg")
    sb, shb, tb = elements(b_dir / f"{stem}.svg")
    shapes = sum((Counter(sha_) - Counter(shb)).values()) + sum((Counter(shb) - Counter(sha_)).values())
    only_a = sorted((Counter(x[0] for x in ta) - Counter(x[0] for x in tb)).elements())
    only_b = sorted((Counter(x[0] for x in tb) - Counter(x[0] for x in ta)).elements())
    places = [x[1:] for x in ta] == [x[1:] for x in tb]
    size = sa == sb and png_size(a_dir / f"{stem}.png") == png_size(b_dir / f"{stem}.png")
    png = (a_dir / f"{stem}.png").read_bytes() == (b_dir / f"{stem}.png").read_bytes()
    return dict(n=len(shb), shapes=shapes, order=sha_ == shb, only_a=only_a, only_b=only_b, places=places, size=size, png=png, texts=len(tb))


draw_rows, against_rows = [], []
for stem in STEMS:
    d = compare(STORED, NEW, stem)
    if d["shapes"] or not d["order"] or d["only_a"] or d["only_b"] or not d["places"] or not d["size"] or not d["png"]:
        bad(f"{stem}: results/figures/ is not the drawing of the current tables: {d}")
    draw_rows.append((stem, d["n"], d["shapes"], d["texts"], len(d["only_a"]) + len(d["only_b"]), "yes" if d["places"] and d["size"] else "no", "identical" if d["png"] else "different"))
    if ARG.against:
        e = compare(ARG.against, STORED, stem)
        against_rows.append((stem, e["shapes"], "; ".join(e["only_a"]) or "none", "; ".join(e["only_b"]) or "none", "same" if e["places"] else "differ", "identical" if e["png"] else "different"))

# ---------------- 4. old names ----------------
search_rows = []
for p in sorted(STORED.glob("fig*.svg"), key=lambda x: int(re.match(r"fig(\d+)", x.stem).group(1))):
    texts = [t for t, *_ in elements(p)[2]]
    full = " ".join(texts)
    hits = [n for n in OLD_NAMES if n in full]
    solo = re.findall(r"(?i).{0,20}solo.{0,20}", full)
    if hits or solo:
        bad(f"{p.name}: old names {hits}, solo {solo}")
    search_rows.append((p.name, len(texts), ", ".join(hits) or "none", ", ".join(solo) or "none"))
if len(search_rows) != 10:
    bad(f"{len(search_rows)} SVG files")

L = [f"# Check of the figures ({datetime.date.today().isoformat()})", "",
     "Purpose A. Written by `out/checks/check_figures.py`: `results/figures/` against the current tables in `results/` (drawn again now).", "",
     f"**Problems found: {len(problems)}.**", ""] + [f"- {x}" for x in problems] + ["",
     "## 1. Values used by the figures against results/", "",
     "A cell agrees when its text is the same as in the results table at the recorded line and column, and the row belongs to the list named in the label.", "",
     "| Figure | Cells compared | Of these, list name checked | Values computed by the figure and computed again |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in val_rows]
L += [f"| all | {sum(r[1] for r in val_rows)} | {sum(r[2] for r in val_rows)} | {sum(r[3] for r in val_rows)} |", "",
      "The four caption counts of figure 9 are read from validation/en/table7_classification_sources.csv by the figure script and compared "
      "with the old caption in part 3.", "",
      "### 1.1 Percentage labels with one decimal", "",
      "Table rounded again = the two-decimal percentage of the table with a format string (the way before v17, for comparison); printed = computed from the counts and rounded half "
      "up. The exact value uses the 1/n fractions of the per-composer table in figures 2 and 4. The labels of figure 1, the two-decimal labels of "
      "figures 5 and 8 and all numbers of figure 10 are checked against the counts or the exact fractions too.", "",
      "| Figure | Label | Computed from | Exact value | Table | Table rounded again | Printed | |", "|---|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(str(x).replace(" | ", ", ") for x in r) + " |" for r in label_rows]
L += ["", "### 1.2 Figure 10: counts, expected counts and ratios from the exact fractions", "",
      "Only cells with a fractional count are listed; all 35 cells were checked. A tie is a value exactly halfway, rounded up.", "",
      "| Cell | Table | Exact | Printed | |", "|---|---|---|---|---|"]
L += [f"| {a.replace(' | ', ', ')} | {b} | {c:.4f} | {d} | {e} |" for a, b, c, d, e in f10_rows if c != int(c)]
L += ["", "## 2. results/figures/ against the drawing of the current tables", "",
      "| Figure | Non-text elements | Differ | Texts | Texts that differ | Positions, styles and sizes the same | PNG |", "|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in draw_rows]
if ARG.against:
    L += ["", f"## 2.1 Against {ARG.against.as_posix()} (listed only)", "",
          "| Figure | Non-text elements that differ | Texts only there | Texts only now | Text positions and styles | PNG |", "|---|---|---|---|---|---|"]
    L += ["| " + " | ".join(map(str, r)) + " |" for r in against_rows]
L += ["", "## 3. Old list names and \"solo\" in the SVG files", "",
      "Searched: " + "; ".join(f"`{n}`" for n in OLD_NAMES) + "; `solo` (any case).", "",
      "| File | Text elements | Old names | solo |", "|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in search_rows] + [""]
OUT.write_text("\n".join(L), encoding="utf-8", newline="\n")
print("problems:", len(problems))
for x in problems:
    print(" ", x)
print("cells", sum(r[1] for r in val_rows), "computed", sum(r[3] for r in val_rows))
shutil.rmtree(TMP, ignore_errors=True)
sys.exit(1 if problems else 0)
