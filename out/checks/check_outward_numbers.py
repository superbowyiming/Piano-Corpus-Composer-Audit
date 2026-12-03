"""Check (Purpose A, 2026-12-04, v25) that the numbers written in the files for outside readers equal the current tables.

Run by make_release.py before release/ is rebuilt (it stops when a number differs); can be run on its own.
Computed from the current files: table 7 counts (class, confidence) from validation/en/manual_checked_vs_mb_review_r3.csv, compared with
results/table7_giantmidi_errors.csv; source support (supported, partly supported, unsourced, contradicted) of the 130 rows, of the error rows
(classification and out/bias_chapter/giantmidi_error_side.csv) and of the classes from validation/en/table7_classification_sources.csv, with
the rule of docs/METHODS.md section 4.7; the number of MAESTRO composers from results/table1_coverage.csv; Ukrainian people from table 6; the
1,459 comparable composers as the sum of agreements and disagreements of the nationality report, and that table 11 has no row for them.
Read: README.md, results/README.md, results/figures/README.md, docs/METHODS.md, validation/en/README.md, the summary. Text of earlier rounds is
history and is not compared: in METHODS and validation/en/README.md the paragraphs or sections that begin with "Nth round (date)" except the
last one, and the paragraph "Sources for the classification behind table 7 (2026-11-30)". Anything that looks like a support count and is not
recognised is an error, and so is a file that has lost a statement this script expects (EXPECTED_MIN).
Not checked here: the numbers drawn in figures 9 and 10 (percentages such as 23.8%, expected counts such as 360.3) are not written in these
files; out/checks/check_figures.py recomputes them from the tables. The name of the current frozen set is checked by make_release.py.

Usage (from the project root): python out/checks/check_outward_numbers.py [--base DIR]"""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

FILES = ["README.md", "results/README.md", "results/figures/README.md", "docs/METHODS.md", "validation/en/README.md", "docs/supervisor_summary_2026-12-02.md"]
CLASSES = ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]
NUM = r"(\d+|none)"
# statements each file must hold at least (name of the pattern: number), so that a reworded sentence does not escape the check
EXPECTED_MIN = {
    "README.md": {"support of the 130 rows": 2, "classes": 1, "confidence of errors": 1, "support of the errors": 1, "number of errors": 2, "MAESTRO composers": 2},
    "results/README.md": {"support of the 130 rows": 2, "classes, supported only": 1, "classes, supported or partly": 1, "number of errors": 4, "MAESTRO composers": 2},
    "results/figures/README.md": {"support of the 130 rows": 1},
    "docs/METHODS.md": {"support of the 130 rows": 3, "classes": 2, "classes, supported only": 1, "classes, supported or partly": 1, "confidence of errors": 1, "support of the errors": 2,
                        "number of errors": 5, "rows without a source": 1, "emigration, birthplace or historical": 1, "cannot be judged": 1, "MAESTRO composers": 2, "Ukrainian people": 1, "comparable": 1},
    "validation/en/README.md": {"support of the 130 rows": 1, "support of the errors": 1, "number of errors": 1},
    "docs/supervisor_summary_2026-12-02.md": {"support of the 130 rows": 1, "support of the errors": 1, "number of errors": 1, "MAESTRO composers": 1},
}


def rows_of(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def status_by_row(rows, tab):
    """Same rule as make_results_figures.table7_sourcing and out/checks/table7_round4_2026-11-30.py."""
    base, latest, repl, corr = {}, {}, set(), []
    for ln, r in enumerate(rows, 2):
        if r["source_table"] != tab:
            continue
        m = re.match(r"(?:Recheck of line|City to country for line) (\d+)", r["notes"])
        c = re.match(r"Author correction, [^;]*; (replaces line (\d+)|added fact)", r["notes"])
        if m:
            latest[int(m.group(1))] = r
        elif c:
            if c.group(2):
                repl.add(int(c.group(2)))
            corr.append(r)
        else:
            base[ln] = r
    g = {}
    for ln, r in base.items():
        if ln not in repl:
            g.setdefault(r["row"], []).append(latest.get(ln, r))
    for r in corr:
        g.setdefault(r["row"], []).append(r)
    out = {}
    for k, v in g.items():
        s = [x["supports_judgement"] for x in v]
        key = [x["supports_judgement"] for x in v if "Key fact." in x["notes"]]
        out[k] = ("contradicted" if "no" in s else "supported" if all(x == "yes" for x in s)
                  else "partly supported" if all(x in ("yes", "partial") for x in key) else "unsourced")
    return out


def history(text, name):
    """Spans of the text that report earlier rounds."""
    if name == "docs/METHODS.md":
        starts = [(m.start(), "round" in m.group(0)) for m in re.finditer(r"(?m)^\*\*(?:Sources for the classification behind table 7 \(2026-11-30\)|\w+ round \(\d{4}-\d\d-\d\d\))", text)]
        spans = [(s, text.find("\n", s)) for s, _ in starts]
    elif name == "validation/en/README.md":
        heads = [m for m in re.finditer(r"(?m)^#{2,3} (.*)$", text)]
        spans = [(m.start(), heads[i + 1].start() if i + 1 < len(heads) else len(text)) for i, m in enumerate(heads) if re.match(r"\w+ round \(|.*[Ss]ources for the classification|.*table 7.*\(2026-11-30\)", m.group(1))]
    else:
        return []
    rounds = [s for s in spans if re.match(r"[*#\s]*\w+ round \(", text[s[0]:s[0] + 60])]
    if not rounds:
        raise SystemExit(f"STOP: no rounds found in {name}")
    last = rounds[-1]
    return [s for s in spans if s != last]


def run(base):
    base = Path(base)
    errors, lines_out = [], []
    cls = {str(i): r for i, r in enumerate(rows_of(base / "validation/en/manual_checked_vs_mb_review_r3.csv"), 2)}
    src = rows_of(base / "validation/en/table7_classification_sources.csv")
    st = status_by_row(src, "validation/manual_checked_vs_mb_review_r3.csv")
    sd = status_by_row(src, "out/bias_chapter/giantmidi_error_side.csv")
    side = rows_of(base / "out/bias_chapter/giantmidi_error_side.csv")
    cat = Counter(r["category"] for r in cls.values())
    conf = Counter(r["confidence"] for r in cls.values() if r["category"] == "error")
    sup = Counter(st.values())
    err = Counter(st[k] for k, r in cls.items() if r["category"] == "error")
    sds = Counter(sd.values())
    only = Counter(cls[k]["category"] for k, v in st.items() if v == "supported")
    both = Counter(cls[k]["category"] for k, v in st.items() if v in ("supported", "partly supported"))
    if set(st) != set(cls) or len(sd) != len(side) or err != sds or {r["composer_name"] for r in side} != {r["composer_name"] for r in cls.values() if r["category"] == "error"}:
        errors.append("the classification, the side table and the sources table do not cover the same rows")
    t7 = {(r["category"], r["confidence"]): r["composers"] for r in rows_of(base / "results/table7_giantmidi_errors.csv") if r["row_type"] == "count"}
    if t7 != {**{(c, ""): str(cat[c]) for c in CLASSES}, **{("error", c): str(conf[c]) for c in ("high", "medium", "low")}}:
        errors.append(f"results/table7_giantmidi_errors.csv differs from the classification: {t7}")
    maestro = next(r for r in rows_of(base / "results/table1_coverage.csv") if r["list"].startswith("MAESTRO"))
    n_maestro = maestro["composers"]
    t6 = next(r for r in rows_of(base / "results/table6_pbscr_selection.csv") if r["imslp_nationality_category"].startswith("Ukrainian"))["selection_percent"]
    if any("1459" in str(v).replace(",", "") for r in rows_of(base / "results/table11_error_checks.csv") for v in r.values()):
        errors.append("results/table11_error_checks.csv has a row for the 1,459 comparable composers")
    rep = (base / "out/bias_chapter/nationality_comparison_r3.md").read_text(encoding="utf-8")
    sec = rep[rep.index("### 7.4"):rep.index("### 7.5")]
    comparable = sum(int(re.search(rf"\| {k} \|[^|]*\| ([\d,]+) \|", sec).group(1).replace(",", "")) for k in ("一致", "不一致"))
    order = ["supported", "partly supported", "unsourced", "contradicted"]
    full = [cat[c] for c in CLASSES]
    C5 = r"error (\d+)(?: \([^)]*\))?, emigration or birthplace (\d+), historical territory (\d+), possibly a different person (\d+),? uncertain (\d+)"
    P = [  # name, pattern, expected values of its groups
        ("support of the 130 rows", rf"{NUM} (?:rows )?(?:are )?supported, {NUM} partly supported, {NUM} unsourced and {NUM} contradicted", [sup[k] for k in order]),
        ("classes, supported only", rf"supported rows only, the classes are {C5}", [only[c] for c in CLASSES]),
        ("classes", rf"(?<!the classes are ){C5}", full),
        ("classes, supported or partly", r"supported and partly supported rows, (\d+), (\d+), (\d+), (\d+) and (\d+)", [both[c] for c in CLASSES]),
        ("confidence of errors", r"high confidence (\d+), medium (\d+), low (\d+)", [conf[c] for c in ("high", "medium", "low")]),
        ("confidence of errors", r"\((\d+) high, (\d+) medium and (\d+) low confidence\)", [conf[c] for c in ("high", "medium", "low")]),
        ("support of the errors", rf"(?<!, ){NUM} (?:are )?supported and {NUM} partly supported", [err["supported"], err["partly supported"]]),
        ("support of the errors", rf"errors, {NUM} (?:are )?supported and {NUM} partly supported", [err["supported"], err["partly supported"]]),
        ("number of errors", r"\b(\d+) (?:nationality errors|GiantMIDI-side nationality errors|composers classified as error\b|classified as errors|were classified as errors)", [cat["error"]]),
        ("number of errors", r"\b(?:[Aa]ll|[Oo]f the|for each:) (\d+) (?:errors|are errors)", [cat["error"]]),
        ("number of errors", r"\b8 of the (\d+) have a category", [cat["error"]]),
        ("number of errors", r"\b(\d+) were classified as errors", [cat["error"]]),
        ("emigration, birthplace or historical", r"(\d+) emigration, birthplace or historical territory", [cat["emigration or birthplace"] + cat["historical territory"]]),
        ("cannot be judged", r"and (\d+) that cannot be judged \(\"possibly a different person\" (\d+), \"uncertain\" (\d+)\)", [cat[CLASSES[3]] + cat[CLASSES[4]], cat[CLASSES[3]], cat[CLASSES[4]]]),
        ("cannot be judged", r"\"possibly a different person\" \((\d+)\) and \"uncertain\" \((\d+)\) cannot be judged", [cat[CLASSES[3]], cat[CLASSES[4]]]),
        ("rows without a source", rf"and {NUM}(?: rows?)?(?: \([^)]*\))? lacks? a source for a key fact", [sup["unsourced"]]),
        ("MAESTRO composers", r"(?:[Aa]ll|of the) (\d+) (?:MAESTRO composers|of MAESTRO)", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO has (\d+) composers(?=: the row| instead of)", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO (\d+) composers", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO(?:: 2 of| has 2 of) (\d+) composers", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO (\d+) of (\d+)", [n_maestro, n_maestro]),
        ("MAESTRO composers", r"number of MAESTRO composers \((\d+)\)", [n_maestro]),
        ("Ukrainian people", r"Ukrainian people in table 6 is (\d\.\d\d)", [t6]),
        ("comparable", r"(?:Of the|the) ([\d,]+) composers (?:with a comparable|comparable with)", [f"{comparable:,}"]),
    ]
    catch = re.compile(r"\b(?:\d+|none)\s+(?:rows\s+)?(?:are\s+|is\s+)?(?:partly\s+)?(?:supported|unsourced|contradicted)\b|\berror \d+,|emigration or birthplace \d+")
    old44 = ("as written", "before 2026-11-29", "instead of 44", "at the time", "the report of 2026-11-22 had 44", "MAESTRO 44. The reports are the versions of")
    for name in FILES:
        text = (base / name).read_text(encoding="utf-8-sig")
        hist = history(text, name)
        in_hist = lambda p: any(a <= p < b for a, b in hist)
        line = lambda p: text.count("\n", 0, p) + 1
        covered, seen = [], Counter()
        for pname, pat, want in P:
            for m in re.finditer(pat, text):
                if in_hist(m.start()):
                    continue
                if pname == "classes" and "supported rows only" in text[max(0, m.start() - 60):m.start()]:
                    continue
                if pname == "support of the errors" and any(a <= m.start() < b for a, b in covered):
                    continue
                got = [g.replace("none", "0") for g in m.groups()]
                ok = got == [str(x) for x in want]
                covered.append(m.span())
                seen[pname] += 1
                lines_out.append((name, line(m.start()), pname, m.group(0).replace("|", "/")[:150], ", ".join(str(x) for x in want), "agree" if ok else "DIFFERENT"))
                if not ok:
                    errors.append(f"{name} line {line(m.start())}: '{m.group(0)[:120]}' ({pname}), the current files give {want}")
        for m in catch.finditer(text):
            if not in_hist(m.start()) and not any(a <= m.start() < b for a, b in covered):
                errors.append(f"{name} line {line(m.start())}: '{text[max(0, m.start() - 40):m.end() + 40]}' looks like a table 7 count and is not recognised by this check")
        for m in re.finditer(r"\b44\b", text):
            near = text[max(0, m.start() - 90):m.end() + 90]
            if "MAESTRO" in near and not any(k in near for k in old44):
                errors.append(f"{name} line {line(m.start())}: MAESTRO with 44 composers: '{near}'")
        for k, n in EXPECTED_MIN[name].items():
            if seen[k] < n:
                errors.append(f"{name}: {seen[k]} statements of '{k}' found, at least {n} expected (a sentence was removed or reworded)")
    return errors, lines_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=".")
    errors, lines_out = run(ap.parse_args().base)
    for e in errors:
        print("DIFFERENT:", e)
    print(f"{len(lines_out)} statements compared, {len(errors)} problems")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
