"""Purpose A: composers by birth-year group, country and world region, with a grouping and colours for one figure (2026-12-07).

Follows the round of commit ab6fa72 (bias_birthyear_region_2026-12-07.py) with the same scope and definitions:
  - birth year from the IMSLP composer page, read with read_page of that script (exact year, c. year and year with ? are used);
    the saved answers in out/bias_chapter/imslp_birthyear_probe_2026-12-07/ are read, nothing is fetched;
  - 50-year birth-year groups as in results/table5_birth_years.csv;
  - two nationality sources kept apart: the MB nationality, and the IMSLP nationality categories (a composer with n mapped labels
    counts 1/n in each, validation/imslp_category_map.csv);
  - country labels as in results/table2 and the figures: the nine kept regions merged into their countries (FIG_GROUP); regions
    from validation/region_map.csv;
  - lists: IMSLP piano list (the reference), GiantMIDI-Piano composer table, PBSCR 100, MAESTRO, SMD, MAPS MUS.

Steps:
  A. The region-level counts, shares, row totals and missing counts, and the outside-Europe O, E, ratio and interval of ab6fa72
     (out/bias_chapter/birthyear_region_2026-12-07.csv, birth year from the IMSLP composer page) are computed again from the
     country level and must be equal cell by cell; otherwise the script stops before writing anything.
  B. Country-level long table.
  C. Grouping for the figure (shared by all lists and both nationality sources), grouped long table and colour table.
  D. Birth-group-adjusted O, E, O/E and the exact 95% interval of Ulm (1990) for each region outside Europe.

No network, no database. Writes only new dated files and refuses to overwrite them:
  out/bias_chapter/birthyear_country_2026-12-07.md               report (English)
  out/bias_chapter/birthyear_country_2026-12-07_countries.csv    B
  out/bias_chapter/birthyear_country_2026-12-07_groups.csv       C, grouped long table
  out/bias_chapter/birthyear_country_2026-12-07_colors.csv       C, colour table
  out/bias_chapter/birthyear_country_2026-12-07_summary.csv      checks, selection shares, colour contrast, D (every number of
                                                                  the report that is not in the other three files)
Usage (from the project root): python bias_birthyear_country_2026-12-07.py
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import importlib.util
import io
import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from half_up import half_up, percent

BASE = Path(__file__).resolve().parent
OUT = BASE / "out" / "bias_chapter"
REPORT = OUT / "birthyear_country_2026-12-07.md"
CSV_COUNTRIES = OUT / "birthyear_country_2026-12-07_countries.csv"
CSV_GROUPS = OUT / "birthyear_country_2026-12-07_groups.csv"
CSV_COLORS = OUT / "birthyear_country_2026-12-07_colors.csv"
CSV_SUMMARY = OUT / "birthyear_country_2026-12-07_summary.csv"
OLD_SCRIPT = BASE / "bias_birthyear_region_2026-12-07.py"
OLD_CSV = OUT / "birthyear_region_2026-12-07.csv"
TABLE2 = BASE / "results" / "table2_nationality.csv"
SHA_EXTRA = {OLD_SCRIPT: "538289ae", OLD_CSV: "7eab061e", TABLE2: "dd647160",
             OUT / "imslp_birthyear_probe_2026-12-07" / "responses.json": "fe06fca4",
             OUT / "imslp_birthyear_probe_2026-12-07" / "meta.json": "a7ec2854"}

BSRC = "IMSLP composer page"
SEL_REF_SHARE = Fraction(2, 100)      # C.1: share in the reference
SEL_CORPUS_SHARE = Fraction(5, 100)   # C.1: share in GiantMIDI-Piano composer table, PBSCR 100 or MAESTRO
SEL_NAT = "IMSLP nationality category"
REGION_SHORT = {"Europe": "Europe", "Northern America": "Northern America", "Latin America and the Caribbean": "Latin America & Caribbean",
                "Asia": "Asia", "Africa": "Africa", "Oceania": "Oceania"}
# colour families; Europe has no given base, a dark neutral grey is used
BASE_HEX = {"Europe": "#262626", "Northern America": "#0072B2", "Latin America and the Caribbean": "#E69F00", "Asia": "#009E73",
            "Africa": "#CC79A7", "Oceania": "#56B4E9"}
LIGHT_L = 93.0          # lightness (CIELAB L*) of the lightest shade of each family
LIGHT_CHROMA = 0.22     # chroma of the lightest shade, as a share of the chroma of the base
MIN_DELTA_E = 6.0       # adjacent shades of one family must differ at least this much (CIE76 delta E)


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def load_old():
    spec = importlib.util.spec_from_file_location("bias_birthyear_region", OLD_SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


br = load_old()
REF, LISTS, CORPORA, EN = br.REF, br.LISTS, br.CORPORA, br.EN
REGIONS, NAT_SOURCES, GROUPS, FIG_GROUP = br.REGIONS, br.NAT_SOURCES, br.GROUPS, br.FIG_GROUP
OUTSIDE = REGIONS[1:]
SEL_CORPORA = ["GiantMIDI 作者作曲家表", br.PB100, "MAESTRO"]
fmt, pct = br.fmt, br.pct


# ---------------------------------------------------------------- colours (sRGB and CIELAB, D65)

def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_lab(h: str) -> tuple[float, float, float]:
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def lab_to_hex(L: float, a: float, b: float) -> str:
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    g = lambda t: t ** 3 if t > 6 / 29 else 3 * (6 / 29) ** 2 * (t - 4 / 29)
    x, y, z = g(fx) * 0.95047, g(fy), g(fz) * 1.08883
    r = 3.2406 * x - 1.5372 * y - 0.4986 * z
    gg = -0.9689 * x + 1.8758 * y + 0.0415 * z
    bb = 0.0557 * x - 0.2040 * y + 1.0570 * z
    return "#" + "".join(f"{round(min(1.0, max(0.0, _gam(min(1.0, max(0.0, c))))) * 255):02X}" for c in (r, gg, bb))


def delta_e(h1: str, h2: str) -> float:
    return sum((p - q) ** 2 for p, q in zip(hex_to_lab(h1), hex_to_lab(h2))) ** 0.5


def shades(base: str, k: int) -> list[str]:
    """k shades of one family: the base first, then evenly lighter in CIELAB up to a light tint (L* LIGHT_L)."""
    if k == 1:
        return [base]
    L0, a0, b0 = hex_to_lab(base)
    L1, a1, b1 = LIGHT_L, a0 * LIGHT_CHROMA, b0 * LIGHT_CHROMA
    return [lab_to_hex(L0 + (L1 - L0) * i / (k - 1), a0 + (a1 - a0) * i / (k - 1), b0 + (b1 - b0) * i / (k - 1)) for i in range(k)]


# ---------------------------------------------------------------- data

def load_people(names: dict) -> dict[str, list[dict]]:
    """Per list: {key, labels: {nat source: {country label: weight}}, year}. Same joins as bias_birthyear_region_2026-12-07.py."""
    keys = br.load_keys()
    pages = br.page_texts(br.load_log())
    with open(br.CATMAP, encoding="utf-8-sig", newline="") as f:
        cmap = {r["imslp_category"]: r["merged_label"] for r in csv.DictReader(f)}
    with open(br.REGIONMAP, encoding="utf-8-sig", newline="") as f:
        rmap = {r["label"]: r["region"] for r in csv.DictReader(f)}
    nat_rows = {}
    with open(br.PERSONS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            nat_rows[(r["名单"], r["key"])] = r

    def labels_of(r: dict, src: str) -> dict[str, Fraction]:
        if src == "MB nationality":
            w = {r["MB 国籍原值"]: Fraction(1)} if r["MB 国籍原值"] else {}
        else:
            cats = r["IMSLP 原标签"].split("; ") if r["IMSLP 原标签"] else []
            labels = sorted({cmap[c] for c in cats if cmap[c]})
            w = {l: Fraction(1, len(labels)) for l in labels}
        out: dict[str, Fraction] = defaultdict(Fraction)
        for l, v in w.items():
            g = FIG_GROUP.get(l, l)
            check(g in rmap, f"label {g!r} not in the region map")
            out[g] += v
        return dict(out)

    people = {}
    for name in LISTS:
        src_list = "PBSCR 元数据全集" if name == br.PB100 else name
        recs = []
        for k in keys[name]:
            nr = nat_rows[(src_list, k["key"])]
            check(nr["mb_gid"] == k["gid"], f"{name} {k['key']}: gid differs between the two persons tables")
            year = None
            if k["ikey"]:
                pg = pages["Category:" + k["ikey"]]
                if pg["status"] == "ok":
                    rd = br.read_page(pg["text"])
                    year = rd["year"] if rd["class"] in br.GROUPED else None
            recs.append({"key": k["key"], "labels": {s: labels_of(nr, s) for s in NAT_SOURCES}, "year": year})
        people[name] = recs
    return people, rmap


def main() -> None:
    for p in (REPORT, CSV_COUNTRIES, CSV_GROUPS, CSV_COLORS, CSV_SUMMARY):
        check(not p.exists(), f"{p.relative_to(BASE)} exists; this script does not overwrite")
    for p, v in {**{p: br.SHA[p] for p in (br.PERIODS, br.PERSONS, br.CATMAP, br.REGIONMAP, br.LIST100)}, **SHA_EXTRA}.items():
        check(sha8(p) == v, f"{p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    with contextlib.redirect_stdout(io.StringIO()):
        n_read_tests = br.read_tests()
    with open(OLD_CSV, encoding="utf-8", newline="") as f:
        old = list(csv.DictReader(f))
    seen = []
    for r in old:  # ab6fa72 wrote its rows in the order of LISTS
        if r["table"] == "distribution" and r["list"] not in seen:
            seen.append(r["list"])
    check(len(seen) == len(LISTS), f"list names of ab6fa72: {seen}")
    outname = dict(zip(LISTS, seen))
    people, rmap = load_people(outname)

    # ---- country counts: (name, nat, group) -> {label: weight}
    cnt: dict[tuple, dict] = {}
    for name in LISTS:
        for nat in NAT_SOURCES:
            g = {gr: defaultdict(Fraction) for gr in GROUPS + ["no birth year"]}
            for p in people[name]:
                if not p["labels"][nat]:
                    continue
                gr = br.birth_group(p["year"]) if p["year"] is not None else "no birth year"
                for l, v in p["labels"][nat].items():
                    g[gr][l] += v
            for gr in g:
                cnt[(name, nat, gr)] = dict(g[gr])
    tot = lambda d: sum(d.values(), Fraction(0))
    reg_of = lambda d, reg: sum((v for l, v in d.items() if rmap[l] == reg), Fraction(0))

    summary: list[dict] = []
    SCOLS = ["table", "list", "nationality_source", "birth_group", "region", "label", "composers", "share", "row_total", "expected",
             "ratio", "ci_low", "ci_high", "note"]

    def srow(**kw):
        summary.append({c: kw.get(c, "") for c in SCOLS})

    # ---- A. region level against ab6fa72
    old_dist = {(r["list"], r["nationality_source"], r["birth_group"], r["region"]): r for r in old
                if r["table"] == "distribution" and r["birthyear_source"] == BSRC}
    old_ratio = {(r["list"], r["nationality_source"]): r for r in old
                 if r["table"] == "ratio" and r["birthyear_source"] == BSRC}
    n_cells = 0
    for name in LISTS:
        for nat in NAT_SOURCES:
            missing = tot(cnt[(name, nat, "no birth year")])
            for gr in GROUPS + ["no birth year"]:
                d = cnt[(name, nat, gr)]
                rt = tot(d)
                for reg in REGIONS:
                    o = old_dist[(outname[name], nat, gr, reg)]
                    new = {"composers": fmt(reg_of(d, reg)), "share_of_row": pct(reg_of(d, reg), rt), "row_total": fmt(rt),
                           "missing_birthyear": fmt(missing)}
                    for col, v in new.items():
                        check(o[col] == v, f"A: {name} {nat} {gr} {reg} {col}: {v} here, {o[col]} in ab6fa72")
                        n_cells += 1
    n_dist_rows = len(old_dist)
    check(n_dist_rows * 4 == n_cells, f"A: {n_dist_rows} rows of ab6fa72, {n_cells} cells compared")

    # ---- D. per region, adjusted for birth-year group (and A for outside Europe = sum of the five regions)
    ratios = {}
    for nat in NAT_SOURCES:
        for name in CORPORA:
            o_out, e_out = Fraction(0), Fraction(0)
            for reg in OUTSIDE:
                o_all, e_all, undefined = Fraction(0), Fraction(0), []
                for gr in GROUPS:
                    d, ref = cnt[(name, nat, gr)], cnt[(REF, nat, gr)]
                    n_g, r_g = tot(d), tot(ref)
                    if not n_g:
                        continue
                    if not r_g:
                        undefined.append(gr)
                        continue
                    o_all += reg_of(d, reg)
                    e_all += n_g * reg_of(ref, reg) / r_g
                check(not undefined, f"D: {name} {nat} {reg}: no reference composers in {undefined}")
                o_out += o_all
                e_out += e_all
                if e_all:
                    lo, hi = br.ulm(o_all, e_all)
                    ratio, cl, ch = half_up(o_all / e_all, 2), br.fl2(lo), br.fl2(hi)
                else:
                    ratio = cl = ch = ""
                note = "E = 0, ratio not defined" if not e_all else ("E < 5" if e_all < 5 else "")
                ratios[(name, nat, reg)] = (o_all, e_all, ratio, cl, ch, note)
                srow(table="region_ratio", list=outname[name], nationality_source=nat, birth_group="all groups", region=reg,
                     composers=fmt(o_all), expected=fmt(e_all), ratio=ratio, ci_low=cl, ci_high=ch, note=note)
            o = old_ratio[(outname[name], nat)]
            lo, hi = br.ulm(o_out, e_out)
            new = {"composers": fmt(o_out), "expected": fmt(e_out), "ratio": half_up(o_out / e_out, 2), "ci_low": br.fl2(lo),
                   "ci_high": br.fl2(hi)}
            for col, v in new.items():
                check(o[col] == v, f"A: outside Europe {name} {nat} {col}: {v} here, {o[col]} in ab6fa72")
                n_cells += 1
    n_ratio_cells = n_cells - n_dist_rows * 4

    # ---- check against table 2: MB nationality of all composers by country (column composers_musicbrainz_only)
    t2names = {REF: "IMSLP piano list (For piano category)", "GiantMIDI 作者作曲家表": "GiantMIDI-Piano composer table",
               "MAESTRO": "MAESTRO v3.0.0"}
    n_t2 = 0
    with open(TABLE2, encoding="utf-8", newline="") as f:
        t2 = list(csv.DictReader(f))
    for name, ln in t2names.items():
        allmb = defaultdict(Fraction)
        for gr in GROUPS + ["no birth year"]:
            for l, v in cnt[(name, "MB nationality", gr)].items():
                allmb[l] += v
        for r in t2:
            if r["list"] == ln and r["rank"]:
                check(fmt(allmb.get(r["nationality"], 0)) == r["composers_musicbrainz_only"],
                      f"table2 {ln} {r['nationality']}: {fmt(allmb.get(r['nationality'], 0))} vs {r['composers_musicbrainz_only']}")
                n_t2 += 1
    check(n_t2 > 0, "table2: no rows compared")

    # ---- B. country-level long table (rows with composers > 0)
    countries: list[dict] = []
    CCOLS = ["list", "nationality_source", "birthyear_source", "birth_group", "region", "country", "composers", "share_of_row", "row_total"]
    for name in LISTS:
        for nat in NAT_SOURCES:
            for gr in GROUPS + ["no birth year"]:
                d = cnt[(name, nat, gr)]
                rt = tot(d)
                for l in sorted(d, key=lambda l: (REGIONS.index(rmap[l]), -d[l], l)):
                    countries.append({"list": outname[name], "nationality_source": nat, "birthyear_source": BSRC, "birth_group": gr,
                                      "region": rmap[l], "country": l, "composers": fmt(d[l]), "share_of_row": pct(d[l], rt),
                                      "row_total": fmt(rt)})

    # ---- C.1 selection
    def shares_with_year(name, nat):
        acc = defaultdict(Fraction)
        for gr in GROUPS:
            for l, v in cnt[(name, nat, gr)].items():
                acc[l] += v
        return acc, tot(acc)

    sh = {(name, nat): shares_with_year(name, nat) for name in [REF] + SEL_CORPORA for nat in NAT_SOURCES}
    ref_c, ref_t = sh[(REF, SEL_NAT)]
    selected = {}
    for l in set(ref_c) | {l for n in SEL_CORPORA for l in sh[(n, SEL_NAT)][0]}:
        why = []
        if ref_c.get(l, 0) / ref_t >= SEL_REF_SHARE:
            why.append(EN[REF])
        for n in SEL_CORPORA:
            c, t = sh[(n, SEL_NAT)]
            if c.get(l, 0) / t >= SEL_CORPUS_SHARE:
                why.append(EN[n])
        if why:
            selected[l] = why
    # the same rule with the MB nationality, for information only (not used)
    mb_c, mb_t = sh[(REF, "MB nationality")]
    sel_mb = set()
    for l in set(mb_c) | {l for n in SEL_CORPORA for l in sh[(n, "MB nationality")][0]}:
        if mb_c.get(l, 0) / mb_t >= SEL_REF_SHARE or any(
                sh[(n, "MB nationality")][0].get(l, 0) / sh[(n, "MB nationality")][1] >= SEL_CORPUS_SHARE for n in SEL_CORPORA):
            sel_mb.add(l)

    # ---- C.2 group labels, stacking order and colours
    ref_order = lambda l: (-ref_c.get(l, Fraction(0)), l)
    items = []  # (region, label, members)
    all_labels = {l for k, d in cnt.items() for l in d}
    for reg in REGIONS:
        sel = sorted((l for l in selected if rmap[l] == reg), key=ref_order)
        regrest = {l for l in rmap if rmap[l] == reg and l not in selected}
        other = ("Other " + REGION_SHORT[reg]) if sel else REGION_SHORT[reg]
        for l in sel:
            items.append((reg, l, {l}))
        items.append((reg, other, regrest))
    group_of = {l: lab for reg, lab, mem in items for l in mem}
    check(all(l in group_of for l in all_labels), "a label without a group")
    colors = []
    contrast = {}
    for reg in REGIONS:
        its = [it for it in items if it[0] == reg]
        hx = shades(BASE_HEX[reg], len(its))
        des = [delta_e(hx[i], hx[i + 1]) for i in range(len(hx) - 1)]
        contrast[reg] = min(des) if des else None
        check(not des or min(des) >= MIN_DELTA_E, f"colours of {reg}: adjacent delta E {min(des) if des else None}")
        check(len(set(hx)) == len(hx), f"colours of {reg} repeat")
        for (r, lab, mem), h in zip(its, hx):
            colors.append({"group_label": lab, "region": r, "hex": h, "stack_order": str(len(colors) + 1)})
        srow(table="color_contrast", region=reg, label=f"{len(its)} shades", composers=str(len(its)),
             share=half_up(Fraction(repr(contrast[reg])), 1) if contrast[reg] is not None else "",
             note="share: smallest CIE76 delta E between adjacent shades" if des else "one shade")

    # selection rows (shares among composers with a nationality and a birth year)
    for reg, lab, mem in items:
        for nat in NAT_SOURCES:
            for n in [REF] + SEL_CORPORA:
                c, t = sh[(n, nat)]
                v = sum((c.get(l, Fraction(0)) for l in mem), Fraction(0))
                srow(table="selection", list=outname[n], nationality_source=nat, birth_group="all groups with a birth year", region=reg,
                     label=lab, composers=fmt(v), share=pct(v, t), row_total=fmt(t),
                     note=("selected by: " + "; ".join(selected[lab])) if lab in selected and nat == SEL_NAT else "")

    # ---- C.3 grouped long table
    groups: list[dict] = []
    GCOLS = ["list", "nationality_source", "birth_group", "region", "group_label", "composers", "share_of_row", "row_total"]
    sums = []
    for name in LISTS:
        for nat in NAT_SOURCES:
            for gr in GROUPS:
                d = cnt[(name, nat, gr)]
                rt = tot(d)
                exact, rounded = Fraction(0), Fraction(0)
                for reg, lab, mem in items:
                    v = sum((d.get(l, Fraction(0)) for l in mem), Fraction(0))
                    s = pct(v, rt)
                    groups.append({"list": outname[name], "nationality_source": nat, "birth_group": gr, "region": reg,
                                   "group_label": lab, "composers": fmt(v), "share_of_row": s, "row_total": fmt(rt)})
                    if rt:
                        exact += v / rt
                        rounded += Fraction(s)
                check(tot(d) == sum((sum((d.get(l, Fraction(0)) for l in mem), Fraction(0)) for _, _, mem in items), Fraction(0)),
                      f"groups of {name} {nat} {gr} do not add up")
                if rt:
                    check(exact == 1, f"shares of {name} {nat} {gr} add to {exact}")
                    sums.append((name, nat, gr, rounded))
                    srow(table="share_sum", list=outname[name], nationality_source=nat, birth_group=gr, share=half_up(rounded, 2),
                         row_total=fmt(rt), note="share: sum of the rounded share_of_row of the group labels")
    n_rows_empty = len(LISTS) * len(NAT_SOURCES) * len(GROUPS) - len(sums)
    rmin, rmax = min(s[3] for s in sums), max(s[3] for s in sums)

    # check rows (numbers named in the report)
    for lab, v in (("region cells compared with ab6fa72", n_cells - n_ratio_cells), ("distribution rows of ab6fa72", n_dist_rows),
                   ("outside-Europe ratio cells compared with ab6fa72", n_ratio_cells), ("table2 cells compared", n_t2),
                   ("reading-rule tests", n_read_tests), ("country rows", len(countries)), ("grouped rows", len(groups)),
                   ("group labels", len(items)), ("rows with composers (share sums checked)", len(sums)),
                   ("rows without composers", n_rows_empty),
                   ("list, source and birth-group rows", len(sums) + n_rows_empty), ("countries selected", len(selected)),
                   ("distinct country labels", len(all_labels))):
        srow(table="check", label=lab, composers=str(v))
    srow(table="check", label="smallest sum of rounded shares", share=half_up(rmin, 2))
    srow(table="check", label="largest sum of rounded shares", share=half_up(rmax, 2))

    text = report(locals())
    n_numbers = numbers_in_csv(text, [countries, groups, colors, summary])
    text = text.replace("NUMBERS_CHECKED", f"{n_numbers:,}")
    for path, cols, rows in ((CSV_COUNTRIES, CCOLS, countries), (CSV_GROUPS, GCOLS, groups),
                             (CSV_COLORS, ["group_label", "region", "hex", "stack_order"], colors), (CSV_SUMMARY, SCOLS, summary)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, cols, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    REPORT.write_text(text, encoding="utf-8")
    print(f"A: {n_cells} cells equal; selected {len(selected)}; wrote {REPORT.relative_to(BASE)} and four CSV files; "
          f"{n_numbers} numbers of the report found in the CSV files")


# ---------------------------------------------------------------- report

def md(header, rows):
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def report(c: dict) -> str:
    outname, items, selected, sh, ratios, colors = c["outname"], c["items"], c["selected"], c["sh"], c["ratios"], c["colors"]
    rel = lambda p: p.relative_to(BASE).as_posix()
    L = ["# Composers by birth-year group, country and region (2026-12-07)", "",
         "Purpose A (corpus bias analysis). Written by `bias_birthyear_country_2026-12-07.py`; no network, no database. "
         "Same scope and definitions as `out/bias_chapter/birthyear_region_2026-12-07.md` (commit `ab6fa72`): birth year from the IMSLP "
         "composer page (exact year, c. year and year with ? used; saved answers of `out/bias_chapter/imslp_birthyear_probe_2026-12-07/`), "
         "50-year groups, the MB nationality and the IMSLP nationality categories kept apart (n categories count 1/n each), the nine kept "
         "regions merged into their countries as in results/table2 and the figures, regions from `validation/region_map.csv`.", "",
         "Files written:", "",
         f"- `{rel(CSV_COUNTRIES)}`: country level (step B).",
         f"- `{rel(CSV_GROUPS)}`: grouped for the figure (step C).",
         f"- `{rel(CSV_COLORS)}`: colours and stacking order (step C).",
         f"- `{rel(CSV_SUMMARY)}`: checks, selection shares, colour contrast and the ratios by region (step D).", ""]

    L += ["## 1. Check against ab6fa72 (step A)", "",
          f"- The region-level rows of ab6fa72 with the IMSLP composer page as birth-year source ({c['n_dist_rows']} rows: 6 lists, "
          "2 nationality sources, 10 birth-year groups and no birth year, 6 regions) were computed again by summing the country "
          f"level: composers, share_of_row, row_total and missing_birthyear, {c['n_cells'] - c['n_ratio_cells']} cells, all equal.",
          f"- The outside-Europe O, E, O/E and interval of ab6fa72 (5 lists, 2 nationality sources) are the sums over the five regions "
          f"of section 4: {c['n_ratio_cells']} cells, all equal.",
          f"- MB nationality of all composers by country equals the column composers_musicbrainz_only of results/table2 for the IMSLP "
          f"piano list, the GiantMIDI-Piano composer table and MAESTRO: {c['n_t2']} cells.",
          f"- The reading rules of the IMSLP page pass the {c['n_read_tests']} test values of the earlier script.", ""]

    L += ["## 2. Country level (step B)", "",
          f"`{rel(CSV_COUNTRIES)}`: one row per list, nationality source, birth-year group and country with composers ({len(c['countries'])} "
          f"rows, {len(c['all_labels'])} different labels). share_of_row has the same denominator as the region level: the "
          "composers of the list in that birth-year group with a nationality from that source and a birth year. The group \"no birth "
          "year\" is included, with its own total. The column region is the region of the country.", ""]

    sel_rows = []
    for reg, lab, mem in items:
        if lab not in selected:
            continue
        cells = []
        for n in [REF] + SEL_CORPORA:
            cc, t = sh[(n, SEL_NAT)]
            cells.append(pct(cc.get(lab, Fraction(0)), t))
        sel_rows.append([lab, reg] + cells + ["; ".join(selected[lab])])
    mb_only = sorted(c["sel_mb"] - set(selected))
    sel_only = sorted(set(selected) - c["sel_mb"])
    L += ["## 3. Grouping and colours for the figure (step C)", "",
          "### 3.1 Countries shown on their own", "",
          f"Rule: a country is shown on its own if it has at least 2% of the reference (IMSLP piano list, IMSLP nationality categories, "
          f"composers with a birth year) or at least 5% of the GiantMIDI-Piano composer table, PBSCR 100 or MAESTRO (same nationality "
          f"source, composers with a birth year). The rule is applied once, with the IMSLP nationality categories, and the grouping is "
          f"shared by all lists and both nationality sources. {len(selected)} countries:", ""]
    L += md(["Country", "Region", "IMSLP piano list %", "GiantMIDI-Piano composer table %", "PBSCR 100 %", "MAESTRO %", "selected by"],
            sel_rows)
    mb_rows = []
    for reg, lab, mem in items:
        if lab not in selected:
            continue
        mb_rows.append([lab] + [pct(sh[(n, "MB nationality")][0].get(lab, Fraction(0)), sh[(n, "MB nationality")][1])
                                for n in [REF] + SEL_CORPORA])
    L += ["", "The same countries with the MB nationality (shares of the composers with an MB nationality and a birth year):", ""]
    L += md(["Country", "IMSLP piano list %", "GiantMIDI-Piano composer table %", "PBSCR 100 %", "MAESTRO %"], mb_rows)
    L += ["", "With the MB nationality instead of the IMSLP categories, the rule would also select: "
          + (", ".join(mb_only) if mb_only else "none") + "; and would not select: " + (", ".join(sel_only) if sel_only else "none")
          + ". Not used: one grouping for both sources.", ""]

    L += ["### 3.2 Group labels, stacking order and colours", "",
          "Every other country is put into \"Other\" plus its region; a region without a country of its own is one item with the "
          "region name. Stacking order: regions as listed, inside a region by composers in the reference (IMSLP nationality "
          "categories, with a birth year), \"Other\" last. Colours: one family per region; the first item has the base colour and the "
          "following ones are evenly lighter in CIELAB, down to a light tint for the last (\"Other\" or the region item). Europe has no "
          "given base colour: a dark neutral grey is used.", ""]
    L += md(["Order", "Group label", "Region", "Colour"], [[r["stack_order"], r["group_label"], r["region"], f"`{r['hex']}`"] for r in colors])
    L += ["", "Smallest colour difference (CIE76 delta E) between adjacent shades of one region:", ""]
    L += md(["Region", "shades", "smallest delta E"],
            [[s["region"], s["composers"], s["share"] or "one shade"] for s in c["summary"] if s["table"] == "color_contrast"])
    L += ["", "### 3.3 Grouped long table", "",
          f"`{rel(CSV_GROUPS)}`: columns list, nationality_source, birth_group, region, group_label, composers, share_of_row, row_total; "
          f"every group label in every row, zeros included ({len(c['groups'])} rows; composers without a birth year are left out, "
          f"they are in the country table). Of the {len(c['sums']) + c['n_rows_empty']} list, source and birth-group rows, "
          f"{len(c['sums'])} have composers: their shares add up to exactly 100% before rounding (checked with fractions), and the "
          f"rounded share_of_row values add up to between {half_up(c['rmin'], 2)} and {half_up(c['rmax'], 2)}. The other "
          f"{c['n_rows_empty']} rows have no composers (row_total 0, share_of_row empty).", ""]

    L += ["## 4. Expected and observed by region (step D)", "",
          "For each region outside Europe: O, composers of the list in the region with a birth year; E, the sum over birth-year groups "
          "of (composers of the list in the group x share of the region in the same group of the IMSLP piano list, same nationality "
          "source); O/E with the exact 95% interval of Ulm (1990), computed with the gamma quantile as in ab6fa72 (for the fractional "
          "O of the IMSLP categories the interval is an approximation). E below 5 is computed and marked.", ""]
    for i, nat in enumerate(NAT_SOURCES, 1):
        rows = []
        for name in CORPORA:
            for reg in OUTSIDE:
                o, e, ratio, cl, ch, note = ratios[(name, nat, reg)]
                rows.append([EN[name], reg, fmt(o), fmt(e), ratio, f"{cl} to {ch}" if ratio else "", note])
        L += [f"### 4.{i} Nationality: {nat}", ""]
        L += md(["List", "Region", "O", "E", "O/E", "95% interval", "note"], rows)
        L += [""]

    L += ["## 5. Checks", "",
          "- Section 1 (step A); the grouped table adds up (section 3.3); every label has exactly one group.",
          f"- Every number of sections 1 to 4 (NUMBERS_CHECKED in all) is a value of one of the four CSV files, apart from the rule "
          "constants (2%, 5%, 95%, 1990, 6 lists, 2 sources, 10 groups, 6 regions, 5 lists) and the section numbers.",
          f"- Inputs checked by fingerprint: the five inputs of ab6fa72 used here, the saved IMSLP answers (responses.json `fe06fca4`, "
          f"meta.json `a7ec2854`), the earlier script (`538289ae`), its long CSV (`7eab061e`) and results/table2 (`dd647160`).", ""]
    return "\n".join(L)


NOT_DATA = {"2", "5", "95", "1990", "6", "10", "1", "3", "4", "100"}


def numbers_in_csv(text: str, tables: list[list[dict]]) -> int:
    vals = {t.rstrip(".") for rows in tables for r in rows for v in r.values() for t in re.findall(r"\d[\d.]*", v)}
    body = text[text.index("## 1."):text.index("## 5.")]
    n = 0
    for line in body.split("\n"):
        if line.startswith("#"):
            continue
        line2 = re.sub(r"`[^`]*`", "", line)
        for t in re.findall(r"(?<![\w.#])\d[\d,]*(?:\.\d+)?(?![\w])", line2):
            x = t.replace(",", "")
            check(x in vals or x in NOT_DATA, f"report number {x} ({line[:90]!r}) is not in the CSV files")
            n += 1
    return n


if __name__ == "__main__":
    main()
