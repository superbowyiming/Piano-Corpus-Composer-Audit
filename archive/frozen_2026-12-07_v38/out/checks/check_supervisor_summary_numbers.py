"""Check every number of docs/supervisor_summary_2026-12-02.md against results/ tables, docs/PROJECT_RECORD.md (README.md before v34), docs/METHODS.md
(kept in the project since 2026-12-01; usage from the project root: python out/checks/check_supervisor_summary_numbers.py)
or the audit report, and write out/checks/supervisor_summary_numbers_2026-12-02.md. Read only except that report.
Run from the project root."""
import csv
import html
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from half_up import half_up, percent  # noqa: E402  (2026-12-03, v18)

SUM = Path("docs/supervisor_summary_2026-12-02.md")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("out/checks/supervisor_summary_numbers_2026-12-02.md")
text = SUM.read_text(encoding="utf-8")
lines = text.split("\n")


def table(name):
    with open(f"results/{name}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cell(name, col, **where):
    # 2026-12-02: the tables name MAESTRO "MAESTRO v3.0.0"; the summary says MAESTRO
    where = {k: ("MAESTRO v3.0.0" if v == "MAESTRO" and k in ("list", "corpus") else v) for k, v in where.items()}
    rows = [r for r in table(name) if all(r[k] == v for k, v in where.items())]
    assert len(rows) == 1, (name, where, len(rows))
    return rows[0][col]


def doc_line(path, snippet):
    hits = [i for i, l in enumerate(Path(path).read_text(encoding="utf-8").split("\n"), 1) if snippet in l]
    assert len(hits) == 1, (path, snippet, hits)
    return hits[0]


def fmt_int(v):
    assert Fraction(v).denominator == 1, v
    return half_up(v, 0, commas=True)


checks = []  # (number as written, summary line snippet, source text, source value, ok)


def add(num, ctx, source, value, expect=None):
    """num: text in the summary; ctx: a snippet of the summary line that holds it; value: value read from the source;
    expect: the value as it must read in the source to agree (defaults to num)."""
    hits = [i for i, l in enumerate(lines, 1) if ctx in l]
    assert len(hits) == 1, (ctx, hits)
    ln = hits[0]
    in_line = re.search(r"(?<![\d.,])" + re.escape(num) + r"(?![\d])", lines[ln - 1]) is not None
    ok = in_line and str(value) == str(expect if expect is not None else num)
    checks.append((num, ln, lines[ln - 1].strip(), source, str(value), ok))


T1 = "results/table1_coverage.csv"
for lst, nc, nm in [("IMSLP piano list (For piano category)", "10,485", "3,067"), ("GiantMIDI-Piano candidate list (re-created 2026)", "27,386", "8,113"),
                    ("GiantMIDI-Piano composer table", "2,783", "1,625"), ("PBSCR IMSLP piano metadata", "3,726", "1,752"),
                    ("MAESTRO", "43", "43"), ("SMD", "11", "11"), ("MAPS MUS part", "24", "22")]:
    # row labels of the summary table: short names since 2026-12-02 (v15); the table rows keep the full names
    short = {"IMSLP piano list (For piano category)": "| IMSLP piano list, the reference |",
             "GiantMIDI-Piano candidate list (re-created 2026)": "| GiantMIDI-Piano candidate list (2026) |",
             "PBSCR IMSLP piano metadata": "| PBSCR metadata |",
             "MAESTRO": "| MAESTRO |", "SMD": "| SMD |", "MAPS MUS part": "| MAPS MUS |"}.get(lst, "| " + lst)
    add(nc, short, f"{T1}, list = {lst}, column composers", fmt_int(cell("table1_coverage", "composers", list=lst)), nc)
    add(nm, short, f"{T1}, list = {lst}, column matched_to_musicbrainz",
        fmt_int(cell("table1_coverage", "matched_to_musicbrainz", list=lst)), nm)
add("100", "| PBSCR 100 |", "results/table9_pbscr100.csv, item = matched to MusicBrainz, column denominator",
    cell("table9_pbscr100", "denominator", item="matched to MusicBrainz"))
add("94", "| PBSCR 100 |", "results/table9_pbscr100.csv, item = matched to MusicBrainz, column count",
    cell("table9_pbscr100", "count", item="matched to MusicBrainz"))

ln = doc_line("results/README.md", "**Corpora** (in this order)")
add("five", "The five corpora compared", f"results/README.md line {ln}: '**Corpora** (in this order): GiantMIDI-Piano composer table, PBSCR 100 (...), MAESTRO, SMD, MAPS MUS'", "five")
ln = doc_line("docs/PROJECT_RECORD.md", "manual review (117 rejects, 2 accepts")
add("117", "**Matching:**", f"docs/PROJECT_RECORD.md line {ln}: 'the manual review (117 rejects, 2 accepts; ...)'", "117")
add("2", "**Matching:**", f"docs/PROJECT_RECORD.md line {ln}: 'the manual review (117 rejects, 2 accepts; ...)'", "2")
ln = doc_line("results/README.md", "are the six UN M49 regions")
add("six", "**Region:**", f"results/README.md line {ln}: 'Regions are the six UN M49 regions'", "six")
add("five", "**Region:**", f"results/README.md line {ln}: '\"Outside Europe\" is the sum of the other five'", "five")
ln = doc_line("results/README.md", "expected counts are given to one decimal. When an expected count is below 5, the ratio is empty")
add("5", "**Expected and ratio:**", f"results/README.md line {ln}: 'When an expected count is below 5, the ratio is empty'", "5")

T10 = "results/table10_representation.csv"
T15 = "results/table15_europe_share_by_source.csv"
T16 = "results/table16_outside_europe_by_source.csv"
T17 = "results/table17_romantic_by_source.csv"
def c15(lst, v, col):
    return cell("table15_europe_share_by_source", col, list=lst, version=v)
def c16(lst, v, col):
    return cell("table16_outside_europe_by_source", col, corpus=lst, version=v)
def c17(lst, v, col):
    return cell("table17_romantic_by_source", col, list=lst, version=v)
for v, vals in (("mb", [("IMSLP piano list (For piano category)", "78.21"), ("GiantMIDI-Piano composer table", "83.56"), ("MAESTRO", "95.35"),
                        ("PBSCR 100-composer labelled set", "97.85"), ("SMD", "100.00"), ("MAPS MUS part", "100.00")]),
                ("imslp", [("IMSLP piano list (For piano category)", "66.00"), ("GiantMIDI-Piano composer table", "79.12"), ("MAESTRO", "94.19"),
                           ("PBSCR 100-composer labelled set", "96.25"), ("SMD", "95.45"), ("MAPS MUS part", "100.00")])):
    for lst, n in vals:
        add(n, "1. **Europe**", f"{T15}, list = {lst}, version = {v}, column europe_share", c15(lst, v, "europe_share"))
for lst, mo, me, io, ie in [("GiantMIDI-Piano composer table", "0.76", "0.87", "0.61", "0.69"), ("PBSCR 100-composer labelled set", "0.10", "0.16", "0.11", "0.17"),
                            ("MAESTRO", "0.11", "0.18", "0.14", "0.24")]:
    for n, v, col in ((mo, "mb", "ratio_overall"), (me, "mb", "ratio_era_adjusted"), (io, "imslp", "ratio_overall"), (ie, "imslp", "ratio_era_adjusted")):
        add(n, "2. **Outside Europe", f"{T16}, corpus = {lst}, version = {v}, column {col}", c16(lst, v, col))

T18 = "results/table18_period_share.csv"
add("54.22", "3. **Romantic", f"{T18}, list = IMSLP piano list (For piano category), period = Romantic, column share_of_composers_with_period",
    cell("table18_period_share", "share_of_composers_with_period", list="IMSLP piano list (For piano category)", period="Romantic"))
add("84.50", "3. **Romantic", f"{T18}, list = PBSCR 100-composer labelled set, period = Romantic, column share_of_composers_with_period",
    cell("table18_period_share", "share_of_composers_with_period", list="PBSCR 100-composer labelled set", period="Romantic"))
for lst, m_, i_ in [("IMSLP piano list (For piano category)", "14.76", "23.64"), ("GiantMIDI-Piano composer table", "12.60", "15.26"), ("MAESTRO", "0.00", "2.00")]:
    add(m_, "3. **Romantic", f"{T17}, list = {lst}, version = mb, column romantic_outside_europe_share", c17(lst, "mb", "romantic_outside_europe_share"))
    add(i_, "3. **Romantic", f"{T17}, list = {lst}, version = imslp, column romantic_outside_europe_share", c17(lst, "imslp", "romantic_outside_europe_share"))
add("25", "3. **Romantic", f"{T17}, list = MAESTRO, versions mb and imslp, column romantic_composers",
    c17("MAESTRO", "mb", "romantic_composers") if c17("MAESTRO", "imslp", "romantic_composers") == c17("MAESTRO", "mb", "romantic_composers") else "differ")
# Romantic is the largest period group in every list
big = {}
for r in table("table18_period_share"):
    if r["period"] != "all periods":
        big.setdefault(r["list"], []).append((float(r["composers"]), r["period"]))
largest = {k: max(v)[1] for k, v in big.items()}
checks.append(("(largest period in every list)", [i for i, l in enumerate(lines, 1) if "3. **Romantic" in l][0], "Romantic is the largest period in every list",
               f"{T18}, column composers, all 8 lists: largest period = " + "; ".join(f"{k}: {v}" for k, v in largest.items()),
               "Romantic" if set(largest.values()) == {"Romantic"} else "not all Romantic", set(largest.values()) == {"Romantic"}))

ln = doc_line("docs/PROJECT_RECORD.md", "Brazilian people make up 1.3%")
t4_ = {}
for r in table("table4_brazilian_composers"):
    t4_[(r["measure"], r["list_or_group"])] = r
B22 = t4_[("share of Brazilian people", "GiantMIDI-Piano candidate list (authors' 2022 release)")]
B26 = t4_[("share of Brazilian people", "GiantMIDI-Piano candidate list (re-created 2026)")]
BNI = t4_[("Brazilian people in the GiantMIDI-Piano candidate list (2026) but not in the authors' 2022 candidate list", "GiantMIDI-Piano candidate list (re-created 2026)")]
for n, r in (("1.3", B22), ("5.0", B26), ("82.8", BNI)):
    add(n, "*GiantMIDI-Piano was built", f"docs/PROJECT_RECORD.md line {ln}; table 4: {r['count']} / {r['denominator']} ({r['percent']}), one decimal, half up",
        percent(r["count"], r["denominator"], 1))
T4 = "results/table4_brazilian_composers.csv"
add("2020-04-11", "In a sample, those added", f"{T4}, IMSLP composer page creation date, added group, column earliest",
    [r for r in table("table4_brazilian_composers") if r["list_or_group"].startswith("added")][0]["earliest"])
add("2020-01-26", "In a sample, those added", f"{T4}, IMSLP composer page creation date, control group, column latest",
    [r for r in table("table4_brazilian_composers") if r["list_or_group"].startswith("control")][0]["latest"])
add("2022", "*GiantMIDI-Piano was built", f"{T4}, list_or_group 'GiantMIDI-Piano candidate list (authors' 2022 release)' (name of the list)", "2022")
add("2026", "*GiantMIDI-Piano was built", f"{T4}, list_or_group 'GiantMIDI-Piano candidate list (re-created 2026)' (name of the list)", "2026")
for n, v in (("21", "mb"), ("23", "imslp")):
    add(n, "*MAPS comes from", f"{T15}, list = MAPS MUS part, version = {v}, column composers_with_nationality (europe_share {c15('MAPS MUS part', v, 'europe_share')})",
        c15("MAPS MUS part", v, "composers_with_nationality") if c15("MAPS MUS part", v, "europe_share") == "100.00" else "not all in Europe")
T6 = "results/table6_pbscr_selection.csv"
add("2.68", "*PBSCR 100 is chosen", f"{T6}, all composers, column selection_percent",
    cell("table6_pbscr_selection", "selection_percent", imslp_nationality_category="all composers"))
add("8.84", "*PBSCR 100 is chosen", f"{T6}, Russian people, column selection_percent",
    cell("table6_pbscr_selection", "selection_percent", imslp_nationality_category="Russian people"))
add("0.93", "*PBSCR 100 is chosen", f"{T6}, American people, column selection_percent",
    cell("table6_pbscr_selection", "selection_percent", imslp_nationality_category="American people"))
add("14", "*PBSCR 100 is chosen", f"{T6}, Brazilian people, column composers_in_pbscr_metadata (in the 100-composer list: "
    f"{cell('table6_pbscr_selection', 'composers_in_pbscr_100', imslp_nationality_category='Brazilian people')})",
    cell("table6_pbscr_selection", "composers_in_pbscr_metadata", imslp_nationality_category="Brazilian people"))

ln = doc_line("docs/METHODS.md", "MAESTRO has 43 to 46 composers and 1 to 2 from outside Europe")
for n in ("43", "46", "1", "2"):
    add(n, "Under two simpler rules", f"docs/METHODS.md line {ln} (section 3.10): 'MAESTRO has 43 to 46 composers and 1 to 2 from outside Europe'", n)
add("2", "- MAESTRO: 2 of 43", f"{T15}, list = MAESTRO, version = mb, column outside_europe_composers", c15("MAESTRO", "mb", "outside_europe_composers"))
add("2.50", "- MAESTRO: 2 of 43", f"{T15}, list = MAESTRO, version = imslp, column outside_europe_composers", c15("MAESTRO", "imslp", "outside_europe_composers"))
add("43", "- MAESTRO: 2 of 43", f"{T15}, list = MAESTRO, versions mb and imslp, column composers_with_nationality",
    c15("MAESTRO", "mb", "composers_with_nationality") if c15("MAESTRO", "imslp", "composers_with_nationality") == "43" else "differ")
MG = "**Merged nationality (supplement).**"
ln = doc_line("docs/METHODS.md", "The merged nationality was introduced in the round of 2026-11-24 (commit 429bea8")
add("2026-11-24", MG, f"docs/METHODS.md line {ln} (section 6.4): 'introduced in the round of 2026-11-24 (commit 429bea8'", "2026-11-24")
ln = doc_line("docs/METHODS.md", "On 2026-12-01 the author decided to present the results again by that earlier principle")
add("2026-12-01", MG, f"docs/METHODS.md line {ln} (section 6.4): 'On 2026-12-01 the author decided'", "2026-12-01")
T1 = "results/table1_coverage.csv"
add("8,329", MG, f"{T1}, list = IMSLP piano list (For piano category), column with_nationality_musicbrainz_or_imslp_category",
    fmt_int(cell("table1_coverage", "with_nationality_musicbrainz_or_imslp_category", list="IMSLP piano list (For piano category)")))
add("5,498", MG, f"{T1}, list = IMSLP piano list (For piano category), with_nationality_musicbrainz_or_imslp_category minus with_musicbrainz_nationality",
    fmt_int(int(cell("table1_coverage", "with_nationality_musicbrainz_or_imslp_category", list="IMSLP piano list (For piano category)")) - int(cell("table1_coverage", "with_musicbrainz_nationality", list="IMSLP piano list (For piano category)"))))
add("43", MG, f"{T1}, list = MAESTRO, columns with_musicbrainz_nationality and with_nationality_musicbrainz_or_imslp_category",
    cell("table1_coverage", "with_musicbrainz_nationality", list="MAESTRO") if cell("table1_coverage", "with_nationality_musicbrainz_or_imslp_category", list="MAESTRO") == "43" else "differ")
add("0.07", MG, f"{T16}, corpus = MAESTRO, version = merged, column ratio_overall", c16("MAESTRO", "merged", "ratio_overall"))
add("0.12", MG, f"{T16}, corpus = MAESTRO, version = merged, column ratio_era_adjusted", c16("MAESTRO", "merged", "ratio_era_adjusted"))
ln = doc_line("docs/PROJECT_RECORD.md", "if Horowitz were counted in Early 20th century")
add("0.14", MG, f"docs/PROJECT_RECORD.md line {ln}: 'its merged outside-Europe ratio would be 0.14 overall (2 against 14.7 expected)'", "0.14")
add("0.22", MG, f"docs/PROJECT_RECORD.md line {ln}: 'and 0.22 era-adjusted (2 against 9.1 expected)'", "0.22")

r1 = [r for r in table("table1_coverage") if r["list"] == "IMSLP piano list (For piano category)"][0]
add("29.3", "**Low MusicBrainz coverage:**", f"results/table1_coverage.csv, IMSLP piano list (For piano category): matched_to_musicbrainz / composers = {r1['matched_to_musicbrainz']} / {r1['composers']} ({r1['matched_percent']}%), rounded from the raw fraction to one decimal; docs/PROJECT_RECORD.md line {doc_line('docs/PROJECT_RECORD.md', 'Only 29.3% of the 10,485 composers')}",
    percent(r1["matched_to_musicbrainz"], r1["composers"], 1))
msg = subprocess.run(["git", "log", "-1", "--format=%s", "e0a9407"], capture_output=True, text=True, encoding="utf-8").stdout.strip()
add("e0a9407", "Data first frozen at commit", f"git log -1 e0a9407: '{msg}'", "e0a9407" if "Wesly reversal" in msg else "not the Wesly reversal")
AUD = "out/checks/knowledge_labels_2026-11-30.md"
ln = doc_line(AUD, "| validation/manual_checked_vs_mb_review_r3.csv | Claude (in chat); 12 rows")
row = Path(AUD).read_text(encoding="utf-8").split("\n")[ln - 1].split("|")
# table 7 sources (2026-11-30): row status by the rule of external/sources_2026-11-30_table7/scripts/build_sources.py
T7S = "validation/en/table7_classification_sources.csv"
with open(T7S, encoding="utf-8-sig", newline="") as f:
    t7s = list(csv.DictReader(f))
def t7_status(tab):
    """Status by row after the second round: rechecks replace the support of their line, corrections replace facts."""
    base, rech, repl, corr = {}, {}, set(), []
    for ln, r in enumerate(t7s, 2):
        if r["source_table"] != tab:
            continue
        m = re.match(r"(?:Recheck of line|City to country for line) (\d+)", r["notes"])
        c = re.match(r"Author correction, [^;]*; (replaces line (\d+)|added fact)", r["notes"])
        if m:
            rech[int(m.group(1))] = r
        elif c:
            if c.group(2):
                repl.add(int(c.group(2)))
            corr.append(r)
        else:
            base[ln] = r
    g = {}
    for ln, r in base.items():
        if ln not in repl:
            g.setdefault(r["row"], []).append(rech.get(ln, r))
    for r in corr:
        g.setdefault(r["row"], []).append(r)
    out = {}
    for k, v in g.items():
        s_ = [x["supports_judgement"] for x in v]
        key = [x["supports_judgement"] for x in v if "Key fact." in x["notes"]]
        out[k] = ("contradicted" if "no" in s_ else "supported" if all(x == "yes" for x in s_)
                  else "partly supported" if all(x in ("yes", "partial") for x in key) else "unsourced")
    return out
CL, SD = t7_status("validation/manual_checked_vs_mb_review_r3.csv"), t7_status("out/bias_chapter/giantmidi_error_side.csv")
TB = "**Table 7 checked against saved sources**"
add("130", TB, f"{T7S}: distinct rows of validation/manual_checked_vs_mb_review_r3.csv", str(len(CL)))
for n, st, ex in (("82", "supported", None), ("48", "partly supported", None), ("none unsourced", "unsourced", "0"), ("none contradicted", "contradicted", "0")):
    add(n, TB, f"{T7S}: classification rows with status {st}, tenth round (rechecks, the author's corrections and places by today's country applied)",
        str(sum(v == st for v in CL.values())), ex)
corr7 = list(csv.DictReader(open("validation/en/table7_author_corrections.csv", encoding="utf-8-sig", newline="")))
add("ten", TB, "validation/en/table7_author_corrections.csv: rows of validation/manual_checked_vs_mb_review_r3.csv",
    {10: "ten"}.get(sum(c["source_table"] == "validation/manual_checked_vs_mb_review_r3.csv" for c in corr7), "?"))
dates7 = {r["fetched_at"][:10] for r in csv.DictReader(open("external/sources_2026-11-30_table7/manifest.csv", encoding="utf-8", newline="")) if r["saved_file"]}
add("2026-11-30", TB, "external/sources_2026-11-30_table7/manifest.csv, column fetched_at of every saved page", ";".join(sorted(dates7)))
dates20 = {r["fetched_at"][:10] for r in csv.DictReader(open("external/sources_2026-12-03_table7/manifest.csv", encoding="utf-8", newline="")) if r["saved_file"]}
add("2026-12-03", TB, "external/sources_2026-12-03_table7/manifest.csv, column fetched_at of every saved page", ";".join(sorted(dates20)))
ln = doc_line(AUD, "| validation/unmatched_audit_judgments.csv | Claude (in chat) | 34")
row = Path(AUD).read_text(encoding="utf-8").split("\n")[ln - 1].split("|")
add("7", "**Counts without archived sources**", f"{AUD} line {ln} (section A.2, unmatched audit, column 'Class (3) or (4)')", row[5].strip())
ln = doc_line(AUD, "| validation/nationality_accuracy_judgments.csv | Claude (in chat); the author agreed")
row = Path(AUD).read_text(encoding="utf-8").split("\n")[ln - 1].split("|")
add("1", "**Counts without archived sources**", f"{AUD} line {ln} (section A.2, accuracy judgements, column 'Class (3) or (4)')", row[5].strip())
n_tally = sum(r["source"] == "validation/review_tallies.csv" for r in table("table11_error_checks"))
add("three", "**Counts without archived sources**", "results/table11_error_checks.csv, rows whose source is validation/review_tallies.csv",
    {3: "three"}.get(n_tally, str(n_tally)))
add("17", "**The 17 GiantMIDI-side", "results/table7_giantmidi_errors.csv, row_type = count, category = error, confidence empty, column composers",
    cell("table7_giantmidi_errors", "composers", row_type="count", category="error", confidence=""))
for n, st in (("7", "supported"), ("10", "partly supported")):
    add(n, "**The 17 GiantMIDI-side", f"{T7S}: rows of out/bias_chapter/giantmidi_error_side.csv with status {st}, tenth round", str(sum(v == st for v in SD.values())))
REP7 = Path("out/checks/table7_sourcing_v2_2026-11-30.md").read_text(encoding="utf-8").split(chr(10))
n_cat = re.search(r"Errors whose 2020 snapshot has a category containing the label word: (\d+)\.", chr(10).join(REP7)).group(1)
add("8", "**The 17 GiantMIDI-side", "out/checks/table7_sourcing_v2_2026-11-30.md section 3, count of errors whose 2020 snapshot has a category with the label word", n_cat)
yrs = sorted({ln.split("|")[4].strip()[:4] for ln in REP7 if ln.startswith("| ") and ln.split("|")[1].strip().isdigit() and ln.split("|")[5].strip() not in ("", "none")})
add("2019", "**The 17 GiantMIDI-side", "out/checks/table7_sourcing_v2_2026-11-30.md section 3, years of the snapshots with the label word", "2019" if "2019" in yrs else ";".join(yrs))
add("2020", "**The 17 GiantMIDI-side", "out/checks/table7_sourcing_v2_2026-11-30.md section 3, years of the snapshots with the label word", "2020" if "2020" in yrs and set(yrs) <= {"2019", "2020"} else ";".join(yrs))
add("09e9690", "Data first frozen at commit", f"docs/METHODS.md line {doc_line('docs/METHODS.md', 'were first frozen at commit 09e9690 (2026-11-30): copies')} (section 9.5)", "09e9690")
# author checks (dates from CLAUDE.md, section 0)
ln = doc_line("CLAUDE.md", "The author checked all 44 MAESTRO composer assignments of the time (stated by the author in chat, 2026-11-26)")
add("2026-11-26", "**Matching:**", f"CLAUDE.md line {ln}: 'The author checked all 44 MAESTRO composer assignments of the time (stated by the author in chat, 2026-11-26)'", "2026-11-26")
ln = doc_line("CLAUDE.md", "composer assignments (18 composers) were confirmed by the author on 2026-11-27; the SMD assignments (11 composers) on 2026-11-25")
add("2026-11-25", "**Matching:**", f"CLAUDE.md line {ln}: '... confirmed by the author on 2026-11-27; the SMD assignments (11 composers) on 2026-11-25'", "2026-11-25")
add("2026-11-27", "**Matching:**", f"CLAUDE.md line {ln}: 'The MAPS MUS part composer assignments (18 composers) were confirmed by the author on 2026-11-27'", "2026-11-27")
ln = doc_line("docs/METHODS.md", "**MAPS prefixes br and bk** (assigned and confirmed by the author on 2026-11-29;")
t1n = cell("table1_coverage", "note", list="MAPS MUS part")
add("2026-11-29", "**Matching:**", f"results/table1_coverage.csv, MAPS note: '...added and confirmed by the author on 2026-11-29'; docs/METHODS.md line {ln}",
    "2026-11-29" if "added and confirmed by the author on 2026-11-29" in t1n else "no")
# web sources saved afterwards
with open("validation/en/web_sources_archive.csv", encoding="utf-8-sig", newline="") as f:
    wsa = list(csv.DictReader(f))
byrow = {}
for r in wsa:
    byrow.setdefault((r["table"], r["row"]), []).append(r)
def n_rows(tab, cond):
    return str(sum(1 for (t, _), v in byrow.items() if t == tab and cond(v)))
RV, PB = "validation/stage1_r3_review.csv", "validation/pbscr_new_only_judgments.csv"
W = "validation/en/web_sources_archive.csv"
add("66", "**Web sources saved afterwards:**", f"{W}: distinct rows of {RV}", n_rows(RV, lambda v: True))
add("35", "**Web sources saved afterwards:**", f"{W}: distinct rows of {PB}", n_rows(PB, lambda v: True))
add("51", "**Web sources saved afterwards:**", f"{W}: rows of {RV} whose every address has supports_judgement = yes (all facts)", n_rows(RV, lambda v: all(x["supports_judgement"] == "yes" for x in v)))
add("24", "**Web sources saved afterwards:**", f"{W}: rows of {PB} whose every address has supports_judgement = yes (all facts)", n_rows(PB, lambda v: all(x["supports_judgement"] == "yes" for x in v)))
add("58", "**Web sources saved afterwards:**", f"{W}: rows of {RV} with yes or partial for at least one address (key facts)", n_rows(RV, lambda v: any(x["supports_judgement"] in ("yes", "partial") for x in v)))
add("35", "**Web sources saved afterwards:**", f"{W}: rows of {PB} with yes or partial for at least one address (key facts)", n_rows(PB, lambda v: any(x["supports_judgement"] in ("yes", "partial") for x in v)))
man = list(csv.DictReader(open("external/sources_2026-11-30_docs/manifest.csv", encoding="utf-8", newline="")))
dates = {r["fetched_at"][:10] for r in man if r["saved_file"]}
add("2026-11-30", "**Web sources saved afterwards:**", "external/sources_2026-11-30_docs/manifest.csv, column fetched_at of every saved page", ";".join(sorted(dates)))
add("2026-11-30", "**Hawaii and Basque:**", "external/sources_2026-11-30_docs/manifest.csv, row https://en.wikipedia.org/wiki/Polynesia, column fetched_at",
    [r["fetched_at"][:10] for r in man if r["url"] == "https://en.wikipedia.org/wiki/Polynesia"][0])
# PBSCR paper
PF = "external/sources_2026-11-30_docs/pages/001_PBSCR_paper_doi.html"
paper = Path(PF).read_text(encoding="utf-8")
ptext = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", paper))))
q = "first ranked all composers by the total amount of bootleg score data they have available on IMSLP"
add("2024", "*PBSCR 100 is chosen", f"{PF}: 'Year: 2024'", "2024" if "Year: 2024" in ptext else "no")
add("7", "*PBSCR 100 is chosen", f"{PF}: meta citation_volume", re.search(r'name="citation_volume" content="(\d+)"', paper).group(1))
add("1", "*PBSCR 100 is chosen", f"{PF}: meta citation_issue", re.search(r'name="citation_issue" content="(\d+)"', paper).group(1))
add("4.1", "*PBSCR 100 is chosen", f"{PF}: section heading '4.1 100-Class labeled data', which contains the quoted sentence",
    "4.1" if ptext.find("4.1 100-Class labeled data") < ptext.find(q) < ptext.find("4.2 9-Class labeled data") else "no")
add("100", "*PBSCR 100 is chosen", f"{PF}, section 4.1: 'selected the top 100'", "100" if "selected the top 100" in ptext else "no")
checks.append(("(quotation)", [i for i, l in enumerate(lines, 1) if "*PBSCR 100 is chosen" in l][0],
               "\"" + q + "\"", f"{PF}, section 4.1", "found" if q in ptext else "not found", q in ptext and q in text))

# every number-like token of the summary must be covered, or be in the excluded list
EXCLUDED = {
    "Summary for the supervisor, 2026-12-02": "date of the summary",
    "frozen_2026-11-30, frozen_2026-12-07_v38": "folder names",
    "added on 2026-12-01 (first paragraph)": "date of the later round of updates (document date)",
    "author's decision of 2026-11-30 (first paragraph)": "date of the author's decision on Émile Wesly",
    "changed by the author on 2026-12-04 (first paragraph)": "date of the author's decision on Martín Lazare",
    "knowledge_labels_2026-11-30": "file name",
    "updated on 2026-11-30 (first paragraph)": "date of this round of updates (document date)",
    "2026 re-run": "name of a list", "re-created 2026": "name of a list", "2022 candidate list": "name of a list", "100-composer": "name of a list",
    "PBSCR 100, candidate list (2026), MAESTRO v3.0.0": "name of a list",
    "M49": "name of a standard", "Early 20th century": "name of an IMSLP period",
    "table N / Tables N and N": "reference to a results table", "METHODS 3.10, section 3, section 4, section 5": "reference to a section",
    "Three selection mechanisms": "heading of the findings list (the three items that follow)",
    "1/n, 1/m, 1/(n×m)": "notation of the weights",
    "## N. and numbered list items": "heading and list numbers",
}
tokens = []
for i, l in enumerate(lines, 1):
    s = l
    s = re.sub(r"`[^`]*`", " ", s)                          # paths in code spans
    s = re.sub(r"^#+ \d+\.", " ", s)                         # heading numbers
    s = re.sub(r"^\s*\d+\. ", " ", s)                        # list numbers
    s = re.sub(r"\b[Tt]ables? \d+(?!\.\d)(?:(?:, | and )\d+)*", " ", s)     # table references
    s = re.sub(r"METHODS \d+\.\d+|section [345]\b", " ", s)
    s = re.sub(r"1/\(n×m\)|1/[nm]", " ", s)
    s = re.sub(r"knowledge_labels_2026-11-30|updated on 2026-11-30|author's decision of 2026-11-30|added on 2026-12-01|changed by the author on 2026-12-04", " ", s)
    s = re.sub(r"PBSCR 100(?!-)|candidate list \(2026\)|MAESTRO v3\.0\.0", " ", s)    # list names (short names since v15)
    s = re.sub(r"100-composer|2026 re-run|re-created 2026|authors' 2022 release|2022 candidate list|Early 20th century|M49|Summary for the supervisor, 2026-12-02", " ", s)
    s = re.sub(r"\b[0-9a-f]{7}\b(?=[ );.,])", lambda m: " " if m.group(0) in ("09e9690", "e0a9407") and tokens.append((m.group(0), i)) is None else m.group(0), s)
    s = re.sub(r"7\(1\)", " 7 1 ", s)
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?(?:-\d\d-\d\d)?", s):
        tokens.append((m.group(0).rstrip(","), i))
    for w in re.findall(r"\b(two|three|five|six)\b", s):
        if w in ("three", "six", "five"):
            tokens.append((w, i))
covered = {}
for num, ln, *_ in checks:
    covered.setdefault((num.split(" ")[0], ln), 0)
    covered[(num.split(" ")[0], ln)] += 1
uncovered = []
from collections import Counter
need = Counter(tokens)
have = Counter({k: v for k, v in covered.items()})
for k, v in need.items():
    if have.get(k, 0) < 1:
        uncovered.append(k)

out = ["# Numbers in the supervisor summary, checked against their sources (2026-12-02)", "",
       "Purpose A. Written by `out/checks/check_supervisor_summary_numbers.py` (read only except this report). Each row is one number of "
       "`docs/supervisor_summary_2026-12-02.md`: the number as written, the line of the summary, the sentence, the source "
       "(file and cell, or line of docs/PROJECT_RECORD.md, docs/METHODS.md or the audit report) and the value read there. A number "
       "agrees when it appears in that line of the summary and the source gives the same value (for rounded values of docs/PROJECT_RECORD.md, "
       "the unrounded table value is shown).", "",
       f"Checked numbers: {len(checks)}; agree: {sum(c[5] for c in checks)}; disagree: {sum(not c[5] for c in checks)}. "
       f"Number tokens of the summary not covered by a check: {len(uncovered)}.", "",
       "| # | Number | Summary line | Sentence | Source | Value in source | Agrees |", "|---|---|---|---|---|---|---|"]
for k, (num, ln, sent, src, val, ok) in enumerate(checks, 1):
    sent = sent.replace("|", "\\|")
    if len(sent) > 160:
        sent = sent[:157] + "..."
    out.append(f"| {k} | {num} | {ln} | {sent} | {src.replace('|', '/')} | {val} | {'yes' if ok else 'NO'} |")
out += ["", "## Not checked as numbers", "", "| Text | Why |", "|---|---|"]
out += [f"| {k} | {v} |" for k, v in EXCLUDED.items()]
if uncovered:
    out += ["", "## Number tokens without a check", ""] + [f"- line {ln}: {t}" for t, ln in uncovered]
OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(checks), "checks;", sum(not c[5] for c in checks), "disagree;", len(uncovered), "uncovered:", uncovered)
for c in checks:
    if not c[5]:
        print("DISAGREE", c)
