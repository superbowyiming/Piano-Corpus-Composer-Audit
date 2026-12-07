"""Write the English results tables in results/ (purpose A: conference presentation and thesis corpus chapter).

Read-only: copies numbers from existing reports and tables, and checks every copied number against its source;
stops on any mismatch. No network, no database. Writes only the CSV tables in results/ (tables 1 to 21 and two figure files; tables 8 to 21 are computed, see results/README.md;
tables 15 to 17, added 2026-12-01, give the regional measures for each nationality source and are checked against
out/checks/nationality_by_source_2026-12-01.md; table 18, added 2026-12-01, gives the period shares of all composers with an
IMSLP period category and is checked against table 13).

Sources (all in this repository):
  (since 2026-12-04, v26, the reruns in out/checks/ of nationality_merged, nationality_merged_persons, imslp_nationality_2022 and imslp_page_dates)
  out/bias_chapter/nationality_merged.md          summary table; per-list section 2/3 tables; section "图用的分组"
  out/bias_chapter/nationality_merged_persons.csv one row per composer and list (merged labels and source),
                                                  used only to rebuild the grouped distribution and its Other row;
                                                  every rebuilt top-15 share is checked against the report
  out/bias_chapter/new_corpora.md                 coverage table (matched to MusicBrainz); F.1 SMD; F.3 PBSCR
  out/bias_chapter/new_corpora_step2.md           C.5 MAPS birth years; E.2e PBSCR selection rates
  out/bias_chapter/era_comparison.md              section 1 (MB birth year); sections 7.1 and 7.2 (matching by rows)
  out/bias_chapter/imslp_nationality_2022.md      sections 3.1, 3.2, 3.3 and 4 (Brazilian people)
  out/bias_chapter/imslp_page_dates.md            sections D.2 and D.3 (page creation dates)
  out/bias_chapter/nationality_comparison_r3.md   section 6.1 (classification counts)
  out/bias_chapter/imslp_nationality_full.md      section D (how the GiantMIDI-Piano composer list reaches IMSLP categories)
  validation/en/manual_checked_vs_mb_review_r3.csv English copy of the classification table (error rows)
Numbers are rounded half up, directly from the raw fractions (half_up.py; 2026-12-03). The reports were written with format
strings of floats, so numbers copied from them are compared in that format and then rounded again from the raw fractions.

2026-11-29 data change (MAESTRO row Paganini / Liszt credited to Liszt, author's decision of 2026-11-28; MAPS prefixes br and bk
assigned, author's decision of 2026-11-29): bias_new_corpora.py and bias_new_corpora_step2.py were not rerun, so new_corpora.md,
new_corpora_step2.md and imslp_nationality_2022.md still have the old MAESTRO and MAPS numbers. The MAESTRO and MAPS rows that
used to be read from them (table 1 coverage, table 4 MAESTRO, table 5 MAPS, the table 5 check of birth-year counts) are now
computed from out/bias_chapter/nationality_merged_persons.csv and the master table, as for PBSCR since 2026-11-26; the
differences from those reports are printed, not asserted. Other rows are read and checked as before.
"""
from __future__ import annotations

import ast
import contextlib
import csv
import hashlib
import io
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path

from bias_era_comparison import group as era_group
from half_up import half_up, percent
from stage1_composer_alignment import is_excluded
from stage1_composer_alignment_pbscr import OUT as PBSCR_MAP, REVIEW as PBSCR_REVIEW, load_reviewed_pbscr

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "results"
BC = BASE / "out" / "bias_chapter"
CHK = BASE / "out" / "checks"
# 2026-12-04 (v26): the reruns of these four reports; the earlier ones in out/bias_chapter/ (d6008749, 3af7e094, deb35b66, 6d809fc4) are kept
NM = CHK / "nationality_merged_2026-12-04_v26.md"
PERSONS = CHK / "nationality_merged_persons_2026-12-04_v26.csv"  # byte-identical to out/bias_chapter/nationality_merged_persons.csv
NC = BC / "new_corpora.md"
S2 = BC / "new_corpora_step2.md"
ERA = BC / "era_comparison.md"
N22 = CHK / "imslp_nationality_2022_2026-12-04_v26.md"
PD = CHK / "imslp_page_dates_2026-12-04_v26.md"
NCR3 = BC / "nationality_comparison_r3.md"
NCR3_CLASSES = BASE / "out" / "checks" / "nationality_comparison_r3_2026-12-04_v27.md"  # the same report with the current classification (v25 to v27; row of Martín Lazare); used for section 6.1 only
FULL = BC / "imslp_nationality_full.md"
EN_CLASS = BASE / "validation" / "en" / "manual_checked_vs_mb_review_r3.csv"
AUTHOR_CORR = BASE / "validation" / "en" / "table7_author_corrections.csv"  # the author's corrections of reasons (2026-11-30)
SOURCES_SHA = {NM: "df0fbafb",  # 2026-11-30 Wesly reversal (ca916237 before); 2026-11-30 (c98a20e8 on 2026-11-29)
               PERSONS: "3af7e094",  # 2026-11-30 Wesly reversal (5d208200 before); 2026-11-29 data change (894afda6, b06ba8c3 on 2026-11-27; ad923bcc, eea1f984 on 2026-11-26; eb7502e3, 3b50fc19 before)
               NC: "5465ee2b", S2: "2d4ef46a", ERA: "6cb0cce1",  # 2026-11-30 Wesly reversal (f9c58e86 before); 2026-11-30 (4103fbae on 2026-11-29)
                # ERA 81199dc0 before 2026-11-29
               N22: "7e979bf6", PD: "48a088d9", NCR3: "18d59edb", NCR3_CLASSES: "ee3e57f9",  # 2026-11-30 Wesly reversal (3e5eea5c before); 2026-11-30 (2455d441 on 2026-11-29)
               EN_CLASS: "170a1022",  # 2026-12-04 v25: row 12 (Martín Lazare) changed to error by the author (fb87d53c before); 2026-12-03 v20: note of Viëtor, Alba Rosa (dd343660 before); 2026-12-01 v11: drafting labels replaced by sources (9a77fcd6 before); 2026-12-01 judge-naming phrases reworded by basis (93b3a0d1 before); 2026-11-30 row 38 (Wesly) changed by the author (0d64463f before); NCR3 00b345ac before 2026-11-29
               FULL: "fb65ef95"}
CATMAP = BASE / "validation" / "imslp_category_map.csv"
REGIONMAP = BASE / "validation" / "region_map.csv"
LIST100 = BASE / "raw" / "pbscr" / "100_class_list.txt"
SOURCES_SHA.update({CATMAP: "76201c4a", REGIONMAP: "ec94acdf", LIST100: "600c61ff"})
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
TALLIES = BASE / "validation" / "review_tallies.csv"
UNM_J = BASE / "validation" / "unmatched_audit_judgments.csv"
ACC_J = BASE / "validation" / "nationality_accuracy_judgments.csv"
WD_MAIN = BASE / "out" / "bias_chapter" / "wikidata_probe" / "main.json"
WD_RECOUNT = BASE / "bias_wikidata_recount.py"
# 2026-11-26: PBSCR's own map and review; inputs of table 11
SOURCES_SHA.update({MASTER: "1c9c6b27",  # 2026-11-30 Wesly reversal (324742b5 before); 2026-11-30 (62bf6292 on 2026-11-29)
                     PBSCR_MAP: "9ce7c76b", PBSCR_REVIEW: "10e709cc",  # 2026-11-30 Wesly reject removed (54d537cd before)
                     TALLIES: "59872c7e",
                    UNM_J: "c0ecf5a2", ACC_J: "e374c915", WD_MAIN: "e8f72d8c", WD_RECOUNT: "f72fcc4b"})
ERROR_SIDE = BASE / "out" / "bias_chapter" / "giantmidi_error_side.csv"
PBSCR_JUDG = BASE / "validation" / "pbscr_new_only_judgments.csv"
WD_REPORT = BASE / "out" / "bias_chapter" / "wikidata_birthcheck.md"
# 2026-11-27: inputs of the new table 11 rows and of table 12
# 2026-11-30 source audit (label columns only): region map db5bf4e1, accuracy judgements 40397286, PBSCR judgements e14b3a8c before
SOURCES_SHA.update({ERROR_SIDE: "a7bedc5c", PBSCR_JUDG: "6023f849", WD_REPORT: "1f3521da"})
SIDES = ["MusicBrainz matched the wrong person", "MusicBrainz match right, MusicBrainz nationality wrong",
         "GiantMIDI-Piano composer list label wrong", "cannot tell"]
ERA_PERIODS = BASE / "out" / "bias_chapter" / "era_periods_persons.csv"
NBS = BASE / "out" / "checks" / "nationality_by_source_2026-12-01.md"  # 2026-12-01: tables 15 to 17 are checked against it
SOURCES_SHA.update({ERA_PERIODS: "d0c140da", NBS: "66696d73"})  # 2026-11-30 Wesly reversal (00ecbc60 before); written by bias_era_periods.py; 2026-11-29 (6ca629d8 on 2026-11-27)
# 2026-11-29: lists whose table 1, 4 and 5 rows are computed from the person-level and master tables instead of being read
# from reports that were not rerun (new_corpora.md, new_corpora_step2.md, imslp_nationality_2022.md)
FROM_PERSONS_2026_11_29 = {"MAESTRO", "MAPS（MUS 子集）"}
# 2026-11-30: the IMSLP list and the GiantMIDI re-run too, after the reversal of the rejects of Wesly, Emile (table 1 only)
FROM_PERSONS_2026_11_30 = {"IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）"}
PERIOD_GROUPS = ["Renaissance or earlier", "Baroque", "Classical", "Romantic", "Early 20th century", "Modern"]
PERIOD_RANGES = {"Renaissance or earlier": "Ancient before 0 to 476; Medieval 476-1400; Renaissance 1400-1600", "Baroque": "1600-1760",
                 "Classical": "1730-1820", "Romantic": "1815-1910", "Early 20th century": "1900-1945", "Modern": "1945 to present"}
ERA_REGIONS = ["outside Europe", "Latin America and the Caribbean", "Northern America", "Asia"]
# composers with a merged nationality and an IMSLP period category, from out/bias_chapter/era_sources_coverage.md section 1
EXPECTED_WITH_PERIOD = {"IMSLP 钢琴曲表": 8313, "GiantMIDI 候选表（2026 年复现）": 21652, "GiantMIDI 作者作曲家表": 2495,
                        "PBSCR 元数据全集": 3125, "PBSCR 100-composer list": 100}
NO_EXPECTED_PERIOD = {"MAESTRO", "SMD", "MAPS（MUS 子集）"}  # 2026-12-03 (v18): lists without a number in that report; any other missing list stops the script
AUDIT_SAMPLE = 100  # bias_unmatched_audit.SAMPLE_SIZE, per list
Z95 = Decimal("1.959963984540054")  # two-sided 95% normal quantile


def wilson(k: int, n: int) -> tuple[str, str]:
    """Wilson score interval for k successes in n trials, as percentages with two decimals ("" if n is 0)."""
    if n == 0:
        return "", ""
    with localcontext() as ctx:
        ctx.prec = 60
        p = Decimal(k) / n
        denom = 1 + Z95 * Z95 / n
        centre = (p + Z95 * Z95 / (2 * n)) / denom
        half = Z95 * (p * (1 - p) / n + Z95 * Z95 / (4 * n * n)).sqrt() / denom
        low, high = max(Decimal(0), centre - half) * 100, min(Decimal(1), centre + half) * 100
    return half_up(low, 2), half_up(high, 2)


def wikidata_recount() -> dict:
    """Run bias_wikidata_recount.py (import; reads the saved Wikidata response, no network, no database) and parse its
    printed output: list -> {"all": [same, 1-2, 3-10, >10], method -> [...]}"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        import bias_wikidata_recount  # noqa: F401
    out, cur = {}, None
    for line in buf.getvalue().splitlines():
        m = re.match(r"(IMSLP|repro) usable \d+ comparable (\d+) (\{.*\}) extra", line)
        if m:
            cur = m.group(1)
            vals = list(ast.literal_eval(m.group(3)).values())  # dict literal printed by the script
            check(sum(vals) == int(m.group(2)), "table11: Wikidata comparable count")
            out[cur] = {"all": vals}
            continue
        m = re.match(r"\s{4}(\S+) (\d+) \[(\d+), (\d+), (\d+), (\d+)\]$", line)
        if m and cur:
            out[cur][m.group(1)] = [int(m.group(i)) for i in range(3, 7)]
    check(set(out) == {"IMSLP", "repro"}, "table11: could not read the Wikidata recount")
    return out


EN = {"IMSLP 钢琴曲表": "IMSLP solo piano list", "GiantMIDI 候选表（2026 年复现）": "GiantMIDI candidate list (2026 re-run)",
      "GiantMIDI 作者作曲家表": "GiantMIDI-Piano composer list", "MAESTRO": "MAESTRO", "SMD": "SMD",
      "MAPS（MUS 子集）": "MAPS (MUS subset)", "PBSCR 元数据全集": "PBSCR (full metadata)",
      "GiantMIDI 作者候选表（2022）": "GiantMIDI authors' candidate list (2022)"}
LISTS7 = ["IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "MAESTRO", "SMD", "MAPS（MUS 子集）", "PBSCR 元数据全集"]
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
TOP = 15
PB100 = "PBSCR 100-composer list"
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
# order used in tables 8 and 10: five corpora, the reference, then two intermediate lists
CORPORA = ["GiantMIDI 作者作曲家表", PB100, "MAESTRO", "SMD", "MAPS（MUS 子集）"]
REFERENCE = "IMSLP 钢琴曲表"
INTERMEDIATE = ["GiantMIDI 候选表（2026 年复现）", "PBSCR 元数据全集"]
EN[PB100] = PB100


def normalize_p839(v: str) -> str:
    """Copied from bias_wikidata_probe.normalize_p839: URL-decode, underscores to spaces, drop \"Category:\"."""
    from urllib.parse import unquote
    s = unquote(v).replace("_", " ").strip()
    return s[len("Category:"):] if s.startswith("Category:") else s


def stop(msg: str) -> None:
    print("STOP: " + msg)
    sys.exit(1)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def pct(a, b) -> str:
    """Percent with two decimals, rounded half up from the raw fraction (2026-12-03, v18; before, a format string of a float)."""
    return percent(a, b)


def num(x) -> str:
    x = Fraction(x)
    return half_up(x, 2) if x.denominator != 1 else str(x.numerator)


def num_report(x) -> str:
    """Number as printed in the reports (thousands separator); used only to compare with the reports."""
    x = float(x)
    return f"{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"{int(round(x)):,}"


def report_pct(a, b) -> str:
    """Percent as printed in the reports (format string of a float); used only to compare with the reports, never written."""
    return f"{float(a) / float(b) * 100:.2f}"


def table(md: str, heading: str) -> list[list[str]]:
    """Data rows of the first markdown table after the line equal to heading (or starting with it if it ends with a space)."""
    lines = md.splitlines()
    hits = [i for i, l in enumerate(lines) if (l.startswith(heading) if heading.endswith(" ") else l == heading)]
    check(len(hits) == 1, f"heading not found exactly once: {heading!r} ({len(hits)})")
    rows, started = [], False
    for l in lines[hits[0] + 1:]:
        if l.startswith("|"):
            started = True
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if not set("".join(cells)) <= set("-: "):
                rows.append(cells)
        elif started:
            break
    check(len(rows) >= 2, f"no table after {heading!r}")
    return rows[1:]


def cell(s: str) -> tuple[str, str]:
    """'8,329（79.44%）' -> ('8329', '79.44'); '1,625' -> ('1625', '')."""
    m = re.fullmatch(r"([\d,]+(?:\.\d+)?)(?:（([\d.]+)%）)?", s)
    check(bool(m), f"cannot read cell {s!r}")
    return m.group(1).replace(",", ""), m.group(2) or ""


# 2026-12-02 (author's decision): names of the lists as printed in results/. The script keeps its internal English names
# (EN above), which other reports also use; only the list column of each table (list, corpus or list_or_group) is renamed
# when the table is written. Other values of those columns (samples, groups) are not list names and are left as they are.
LIST_RENAME = {
    "IMSLP solo piano list": "IMSLP piano list (For piano category)",
    "GiantMIDI candidate list (2026 re-run)": "GiantMIDI-Piano candidate list (re-created 2026)",
    "GiantMIDI authors' candidate list (2022)": "GiantMIDI-Piano candidate list (authors' 2022 release)",
    "GiantMIDI-Piano composer list": "GiantMIDI-Piano composer table",
    "PBSCR (full metadata)": "PBSCR IMSLP piano metadata",
    "PBSCR 100-composer list": "PBSCR 100-composer labelled set",
    "MAESTRO": "MAESTRO v3.0.0",
    "SMD": "SMD",
    "MAPS (MUS subset)": "MAPS MUS part",
}
LIST_COLUMNS = ("list", "corpus", "list_or_group")
# 2026-12-02 (v15): old list names inside other text cells and in one column name, renamed when the table is written; the
# texts the script compares with its sources are not changed. Applied in order to every text cell and header of every table.
TEXT_RENAME = [
    ("imslp_solo_piano_list_percent", "imslp_piano_list_percent"),
    ("IMSLP solo piano list", "IMSLP piano list"),
    ("GiantMIDI-Piano composer list", "GiantMIDI-Piano composer table"),
    ("the 2022 candidate list", "the authors' 2022 candidate list"),
    ("in the 2026 re-run", "in the GiantMIDI-Piano candidate list (2026)"),
    # 2026-12-03 (v17): the cells of table 4 that say "the 2022 list", and column names of tables 6 and 7
    ("the 2022 list", "the authors' 2022 candidate list"),
    ("composers_in_full_metadata", "composers_in_pbscr_metadata"),
    ("composers_in_100_composer_list", "composers_in_pbscr_100"),
    ("nationality_in_giantmidi_piano_composer_list", "nationality_in_giantmidi_piano_composer_table"),
]


# 2026-12-03 (v19): values of the list columns that are samples or groups, not lists, so they are not in LIST_RENAME; any other
# value that is not in LIST_RENAME stops write(). Texts as used inside the script, before TEXT_RENAME.
NOT_LIST_NAMES = {
    # table 4, list_or_group: groups of composers
    "Brazilian people": "the composers with that IMSLP category",
    "all composers with at least one IMSLP nationality category": "all composers of the list that can be selected from",
    "added: Brazilian people in the 2026 re-run, not in the 2022 list": "page-date sample, added group",
    "control: Brazilian people in both lists": "page-date sample, control group",
    # table 11, list: the samples of the nationality accuracy check
    "sample 1 (all three sources): MusicBrainz nationality": "accuracy sample 1",
    "sample 1 (all three sources): Wikidata citizenship": "accuracy sample 1",
    "sample 1 (all three sources): IMSLP nationality category": "accuracy sample 1",
    "sample 2 (IMSLP category only): IMSLP nationality category": "accuracy sample 2",
}


def text_rename(v: str) -> str:
    for a, b in TEXT_RENAME:
        v = v.replace(a, b)
    return v


def write(name: str, header: list[str], rows: list[list]) -> None:
    for r in rows:
        check(len(r) == len(header), f"{name}: row length")
        check(not any("—" in str(c) for c in r), f"{name}: em dash")
    cols = [i for i, h in enumerate(header) if h in LIST_COLUMNS]
    check(len(cols) <= 1, f"{name}: more than one list column")
    unknown = sorted({str(r[i]) for r in rows for i in cols if r[i] not in LIST_RENAME and r[i] not in NOT_LIST_NAMES})
    check(not unknown, f"{name}: names in the list column that are neither in LIST_RENAME nor in NOT_LIST_NAMES: {unknown}")
    out = [[LIST_RENAME.get(c, c) if i in cols else c for i, c in enumerate(r)] for r in rows]  # copies; rows stay unchanged
    out = [[text_rename(c) if isinstance(c, str) else c for c in r] for r in out]
    header = [text_rename(h) for h in header]
    with open(OUT_DIR / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(out)
    print(f"wrote results/{name} ({len(rows)} rows, sha {sha8(OUT_DIR / name)})")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for p, v in SOURCES_SHA.items():
        check(sha8(p) == v, f"source {p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    OUT_DIR.mkdir(exist_ok=True)
    nm = NM.read_text(encoding="utf-8")
    nc = NC.read_text(encoding="utf-8")
    s2 = S2.read_text(encoding="utf-8")
    era = ERA.read_text(encoding="utf-8")
    n22 = N22.read_text(encoding="utf-8")
    pd_ = PD.read_text(encoding="utf-8")
    ncr3 = NCR3.read_text(encoding="utf-8")
    findings = {}

    # ---------------- table 1: coverage ----------------
    summ = {r[0]: r for r in table(nm, "## 总表")}
    check(list(summ) == LISTS7, "nationality_merged.md summary table: lists or order differ")
    cov = {r[0]: r[1:] for r in table(nc, "## 覆盖率总表：三个新语料库和已有四个名单")}
    t1 = []
    # PBSCR (2026-11-26): its own MB matching; new_corpora.md has the numbers of the borrowed matching, so PBSCR is not
    # checked against it and the differences are only printed
    pmap = load_reviewed_pbscr()
    pmap = pmap[~pmap["source_key"].map(is_excluded)].reset_index(drop=True)
    pb_matched = int((pmap["usable_for_corpus"] == "yes").sum())
    persons_t1: dict[str, list[dict]] = defaultdict(list)  # 2026-11-29: MAESTRO and MAPS rows of table 1 from the person-level table
    with open(PERSONS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            persons_t1[r["名单"]].append(r)
    for i, name in enumerate(LISTS7):
        den, mb, merged = int(cell(summ[name][1])[0]), int(cell(summ[name][2])[0]), cell(summ[name][5])
        if name in FROM_PERSONS_2026_11_29:
            ps = persons_t1[name]
            p_matched = sum(1 for r in ps if r["mb_gid"])
            p_mb = sum(1 for r in ps if r["MB 国籍原值"])
            p_merged = sum(1 for r in ps if r["来源"] != "无")
            check(len(ps) == den and p_mb == mb and p_merged == int(merged[0]), f"table1 {name}: person-level table differs from nationality_merged.md")
            print(f"table1 {name} new_corpora.md -> person-level table: composers {cell(cov['分母'][i])[0]} -> {den}; "
                  f"matched {cov['MB 配上率'][i]} -> {p_matched}; MB nationality {cov['MB 国籍覆盖率'][i]} -> {p_mb}")
            note = {"MAESTRO": "row Niccolò Paganini / Franz Liszt credited to Liszt (author's decision 2026-11-28)",
                    "MAPS（MUS 子集）": "matched = MusicBrainz composers assigned from the archived piano-midi.de pages (validation/en/maps_prefixes_sources.csv), confirmed by the author on 2026-11-27; "
                                       "prefixes br (Brahms) and bk (five composers, one unidentified) added and confirmed by the author on 2026-11-29"}[name]
            check(report_pct(int(merged[0]), den) == merged[1], f"table1 {name}: merged percent")
            t1.append([EN[name], den, p_matched, pct(p_matched, den), mb, pct(mb, den), int(merged[0]), pct(int(merged[0]), den), note])
            findings[f"t1 {name}"] = (p_matched / den * 100, mb / den * 100, int(merged[0]) / den * 100)
            continue
        if name in FROM_PERSONS_2026_11_30:
            # 2026-11-30 (Wesly reversal): new_corpora.md is not rerun, so these rows are counted from the person-level table;
            # they must differ from new_corpora.md by exactly one composer (Wesly, Emile: matched and MB nationality France)
            ps = persons_t1[name]
            p_matched = sum(1 for r in ps if r["mb_gid"])
            p_mb = sum(1 for r in ps if r["MB 国籍原值"])
            p_merged = sum(1 for r in ps if r["来源"] != "无")
            check(len(ps) == den and p_mb == mb and p_merged == int(merged[0]), f"table1 {name}: person-level table differs from nationality_merged.md")
            nc_matched = int(re.match(r"([\d,]+)", cov["MB 配上率"][i]).group(1).replace(",", ""))
            nc_mb = int(cell(cov["MB 国籍覆盖率"][i])[0])
            check(int(cell(cov["分母"][i])[0]) == den and p_matched == nc_matched + 1 and p_mb == nc_mb + 1,
                  f"table1 {name}: differs from new_corpora.md by more than Wesly, Emile")
            print(f"table1 {name} new_corpora.md -> person-level table (2026-11-30): matched {nc_matched} -> {p_matched}; MB nationality {nc_mb} -> {p_mb}")
            check(report_pct(int(merged[0]), den) == merged[1], f"table1 {name}: merged percent")
            t1.append([EN[name], den, p_matched, pct(p_matched, den), mb, pct(mb, den), int(merged[0]), pct(int(merged[0]), den), ""])
            findings[f"t1 {name}"] = (p_matched / den * 100, mb / den * 100, int(merged[0]) / den * 100)
            continue
        check(int(cell(cov["分母"][i])[0]) == den, f"table1 {name}: denominator differs between reports")
        mt = re.match(r"([\d,]+)(?:/([\d,]+))?（([\d.]+)%）|([\d,]+)（报告没写百分比）", cov["MB 配上率"][i])
        check(bool(mt), f"table1 {name}: cannot read matched cell {cov['MB 配上率'][i]!r}")
        matched = int((mt.group(1) or mt.group(4)).replace(",", ""))
        if mt.group(3):
            check(report_pct(matched, den) == mt.group(3), f"table1 {name}: matched percent")
        n_mb, p_mb = cell(cov["MB 国籍覆盖率"][i])
        if name == "PBSCR 元数据全集":
            check(den == len(pmap), "table1 PBSCR: denominator differs from the PBSCR map")
            print(f"PBSCR borrowed -> own matching: matched {matched} -> {pb_matched}; MB nationality {n_mb} -> {mb}; merged {merged[0]}")
            matched = pb_matched
        else:
            check(int(n_mb) == mb and report_pct(mb, den) == p_mb, f"table1 {name}: MB nationality differs from new_corpora.md")
        check(report_pct(int(merged[0]), den) == merged[1], f"table1 {name}: merged percent")
        note = {"SMD": "matched = MusicBrainz composer assigned to each file prefix, citing the file names and the MusicBrainz entry used (validation/en/smd_composers.csv); confirmed by the author on 2026-11-25",
                "GiantMIDI 作者作曲家表": "", "PBSCR 元数据全集": ""}
        check(name in note, f"table1 {name}: no entry in the notes (2026-12-03, v19: before, the note was left empty)")
        note = note[name]
        t1.append([EN[name], den, matched, pct(matched, den), mb, pct(mb, den), int(merged[0]), pct(int(merged[0]), den), note])
        findings[f"t1 {name}"] = (matched / den * 100, mb / den * 100, int(merged[0]) / den * 100)
    write("table1_coverage.csv", ["list", "composers", "matched_to_musicbrainz", "matched_percent",
                                  "with_musicbrainz_nationality", "with_musicbrainz_nationality_percent",
                                  "with_nationality_musicbrainz_or_imslp_category", "with_nationality_musicbrainz_or_imslp_category_percent", "note"], t1)

    # ---------------- table 2: nationality distribution (grouping for figures) ----------------
    people: dict[str, list[dict]] = defaultdict(list)
    with open(PERSONS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            people[r["名单"]].append(r)
    t2 = []
    for name in ["IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "PBSCR 元数据全集", "MAESTRO"]:
        total, mb_only = Counter(), Counter()
        for r in people[name]:
            labels = r["合并后的标签"].split("; ") if r["合并后的标签"] else []
            if r["来源"] == "MB":
                check(labels == [r["MB 国籍原值"]], f"table2 {name}: MB row label")
                total[labels[0]] += Fraction(1)
                mb_only[labels[0]] += 1
            elif r["来源"] == "IMSLP":
                for l in labels:
                    total[l] += Fraction(1, len(labels))
            else:
                check(r["来源"] == "无" and not labels, f"table2 {name}: source column")
        has_nat, g1 = sum(total.values()), sum(mb_only.values())
        check(has_nat == int(cell(summ[name][5])[0]) and g1 == int(cell(summ[name][2])[0]), f"table2 {name}: totals differ from the summary table")
        # ungrouped labels must equal the report's per-list table (section 2/3)
        lines = nm.splitlines()
        start = lines.index(f"## {name}")
        end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
        sub = "\n".join(lines[start:end])
        for row in table(sub, "### 2、3. 合并后的分布（按 1/n 计），旁边并列只用 MB 国籍"):
            if row[0].startswith("其余") or row[0].startswith("合计"):
                continue
            check(num_report(total[row[0]]) == row[3] and report_pct(total[row[0]], has_nat) + "%" == row[5], f"table2 {name} {row[0]}: merged value differs from the report")
            check(f"{mb_only.get(row[0], 0):,}" == row[6], f"table2 {name} {row[0]}: MB-only count differs from the report")
        gt, gm = Counter(), Counter()
        for l, v in total.items():
            gt[FIG_GROUP.get(l, l)] += v
        for l, v in mb_only.items():
            gm[FIG_GROUP.get(l, l)] += v
        order = sorted(gt, key=lambda l: (-gt[l], l))
        top = order[:TOP]
        if name != "MAESTRO":
            rep = table(nm, f"### {name}")
            check([r[0] for r in rep] == top, f"table2 {name}: top-15 labels differ from section 图用的分组")
            for r in rep:
                check(report_pct(gt[r[0]], has_nat) + "%" == r[1] and report_pct(gm.get(r[0], 0), g1) + "%" == r[2], f"table2 {name} {r[0]}: grouped share differs from the report")
        for rank, l in enumerate(top, 1):
            t2.append([EN[name], rank, l, num(gt[l]), num(has_nat), pct(gt[l], has_nat), gm.get(l, 0), g1, pct(gm.get(l, 0), g1)])
        ot, om = has_nat - sum(gt[l] for l in top), g1 - sum(gm.get(l, 0) for l in top)
        t2.append([EN[name], "", f"Other ({len(order) - len(top)} labels)", num(ot), num(has_nat), pct(ot, has_nat), om, g1, pct(om, g1)])
        findings[f"t2 {name}"] = {l: (float(gt[l] / has_nat * 100), gm.get(l, 0) / g1 * 100) for l in top}
    write("table2_nationality.csv", ["list", "rank", "nationality", "composers_merged", "composers_with_nationality_merged",
                                     "merged_percent", "composers_musicbrainz_only", "composers_with_musicbrainz_nationality",
                                     "musicbrainz_only_percent"], t2)

    # ---------------- table 3: matching by number of rows ----------------
    t3 = []
    groups = {"1": "1", "2 到 9": "2-9", "10 到 99": "10-99", "100 以上": "100 or more", "合计": "all"}
    for name, head in (("IMSLP 钢琴曲表", "### 7.1 IMSLP"), ("GiantMIDI 候选表（2026 年复现）", "### 7.2 GiantMIDI 候选表（2026 年复现）")):
        rows = table(era, head)
        check([r[0] for r in rows] == list(groups), f"table3 {name}: groups")
        for r in rows:
            n = int(cell(r[1])[0])
            m, p = cell(r[3])
            check(report_pct(int(m), n) == p, f"table3 {name} {r[0]}: percent")
            t3.append([EN[name], groups[r[0]], n, int(m), pct(int(m), n)])
            findings[f"t3 {name} {groups[r[0]]}"] = int(m) / n * 100
    check(t3[4][2] == 10485 and t3[4][3] == 3067 and t3[9][2] == 27386 and t3[9][3] == 8113,  # 2026-11-30: Wesly (3066, 8112 before)
           "table3: totals differ from table1")
    write("table3_matching_by_works.csv", ["list", "rows_per_composer_in_list", "composers", "matched_to_musicbrainz", "matched_percent"], t3)

    # ---------------- table 4: Brazilian people ----------------
    t4 = []
    with_cat = {r[0]: cell(r[3]) for r in table(n22, "### 3.1 ")}
    b_share = {k: v for k, v in zip(["IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者候选表（2022）", "GiantMIDI 作者作曲家表", "MAESTRO"],
                                     table(n22, "### 3.2 ")[0][1:])}
    check(table(n22, "### 3.2 ")[0][0] == "Brazilian people" and table(n22, "### 3.3 ")[0][0] == "Brazilian people", "table4: Brazilian row")
    b_count = dict(zip(b_share, table(n22, "### 3.3 ")[0][1:]))
    for name in b_share:
        w_, p = cell(b_share[name])
        den = int(with_cat[name][0])
        check(report_pct(Fraction(w_), den) == p, f"table4 {name}: Brazilian share")
        p = pct(Fraction(w_), den)
        bc = int(cell(b_count[name])[0])
        if name in FROM_PERSONS_2026_11_29:  # 2026-11-29: MAESTRO from the person-level table (raw IMSLP categories, 1/n)
            cats_l = [r["IMSLP 原标签"].split("; ") for r in persons_t1[name] if r["IMSLP 原标签"]]
            w_new = sum((Fraction(1, len(c)) for c in cats_l if "Brazilian people" in c), Fraction(0))
            den_new, bc_new = len(cats_l), sum(1 for c in cats_l if "Brazilian people" in c)
            print(f"table4 {name} imslp_nationality_2022.md -> person-level table: with a category {den} -> {den_new}; "
                  f"Brazilian weighted {w_} -> {num(w_new)}; count {bc} -> {bc_new}")
            w_, den, bc, p = w_new, den_new, bc_new, pct(w_new, den_new)
        t4.append(["share of Brazilian people", EN[name], num(Fraction(w_)), den, p, bc,
                   "Brazilian people weighted 1/n among composers with at least one IMSLP nationality category; count = composers with the category"])
        findings[f"t4 share {name}"] = float(Fraction(w_)) / den * 100
    ov = {r[0].strip("\u3000 "): r[1] for r in table(n22, "## 4. 只对 Brazilian people（IMSLP 国籍分类）：名单之间的重叠（逐字对 key）")}
    sel_n, sel_p = cell(ov["其中在GiantMIDI 作者作曲家表里的（按上一轮的对上办法得到的 key）"])
    b22 = int(cell(ov["GiantMIDI 作者候选表（2022）里带 Brazilian people 的"])[0])
    check(b22 == int(cell(b_count["GiantMIDI 作者候选表（2022）"])[0]) and report_pct(int(sel_n), b22) == sel_p, "table4: selection of Brazilian people")
    sel_p = pct(int(sel_n), b22)
    t4.append(["selection from the 2022 candidate list into the GiantMIDI-Piano composer list", "Brazilian people", int(sel_n), b22, sel_p, "",
               "composers of the 2022 candidate list with Brazilian people whose key is in the GiantMIDI-Piano composer list"])
    a_all, a22 = int(with_cat["GiantMIDI 作者作曲家表"][0]), int(with_cat["GiantMIDI 作者候选表（2022）"][0])
    check("逐字对 IMSLP key 2,464 人有分类、经 MB 作曲家的 IMSLP 链接 25 人有分类" in FULL.read_text(encoding="utf-8") and 2464 + 25 == a_all,
          "table4: 2,464 + 25 not found in imslp_nationality_full.md")
    t4.append(["selection from the 2022 candidate list into the GiantMIDI-Piano composer list", "all composers with at least one IMSLP nationality category",
               a_all, a22, pct(a_all, a22), "",
               "upper bound: numerator counts all composers of the GiantMIDI-Piano composer list with a category (2,464 by key, 25 through the MusicBrainz IMSLP link), not only those found in the 2022 list"])
    findings["t4 selection"] = (int(sel_n) / b22 * 100, a_all / a22 * 100)
    b26 = int(cell(ov["GiantMIDI 候选表（2026 年复现）里带 Brazilian people 的"])[0])
    notin, notin_p = cell(ov["其中 key 不在GiantMIDI 作者候选表（2022）里的"])
    check(report_pct(int(notin), b26) == notin_p and b26 - int(notin) == 188, "table4: Brazilian people not in the 2022 list")
    notin_p = pct(int(notin), b26)
    check("新增组（抽 40）" in pd_ and "对照组（抽 40）" in pd_ and "random.Random(20261125)" in pd_, "table4: page-date samples")
    t4.append(["Brazilian people in the 2026 re-run but not in the 2022 list", EN["GiantMIDI 候选表（2026 年复现）"], int(notin), b26, notin_p, "",
               "keys compared exactly"])
    findings["t4 notin"] = int(notin) / b26 * 100
    d2 = {r[0]: r[1:] for r in table(pd_, "### D.2 阈值日（2021-11-02）前后")}
    d3 = {r[0]: r[1:] for r in table(pd_, "### D.3 两组创建时间的范围（只列事实，不推断作者抓取的日期）")}
    check(sum(int(d2[k][0]) for k in d2) == 40 and sum(int(d2[k][1]) for k in d2) == 40, "table4: page-date samples are not 40")
    for row in t4:
        row[6:6] = ["", ""]
    for grp, en_grp, den in (("新增组", "added: Brazilian people in the 2026 re-run, not in the 2022 list", int(notin)),
                             ("对照组", "control: Brazilian people in both lists", b26 - int(notin))):
        earliest, latest = d3[grp][0], d3[grp][2]
        check(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", earliest) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", latest), "table4: dates")
        t4.append(["IMSLP composer page creation date", en_grp, 40, den, "", "", earliest[:10], latest[:10], "random sample of 40; UTC dates"])
    write("table4_brazilian_composers.csv", ["measure", "list_or_group", "count", "denominator", "percent", "composers_count", "earliest", "latest", "note"], t4)

    # ---------------- table 5: MB birth years ----------------
    t5 = []
    era_rows = table(era, "## 1. 主表：按 MB 出生年")
    grp_en = {"1600 年以前": "before 1600", "配上了但 MB 没有出生年": "matched, no MusicBrainz birth year", "没配上 MB": "not matched to MusicBrainz",
              "MB 没有出生年": "matched, no MusicBrainz birth year", "没配 MB": "not matched to MusicBrainz", "2000 年及以后": "2000 or later"}
    era_lists = ["IMSLP 钢琴曲表", "MAESTRO", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表"]
    dens = {name: int(cell(era_rows[-1][i + 1])[0]) for i, name in enumerate(era_lists)}
    check(era_rows[-1][0] == "合计（分母）", "table5: total row")
    groups5 = [r[0] for r in era_rows[:-1]]
    for i, name in enumerate(era_lists):
        check(dens[name] == int(cell(summ[name][1])[0]), f"table5 {name}: denominator")
        s = 0
        for r in era_rows[:-1]:
            n, p = cell(r[i + 1])
            check(report_pct(int(n), dens[name]) == p, f"table5 {name} {r[0]}: percent")
            t5.append([EN[name], grp_en.get(r[0], r[0]), int(n), dens[name], pct(int(n), dens[name])])
            s += int(n)
        check(s == dens[name], f"table5 {name}: groups do not add up")
    findings["t5 MAESTRO after 1900"] = [r for r in t5 if r[0] == "MAESTRO" and r[1] in ("1900-1949", "1950-1999", "2000 or later")]
    for name, rows, den in (("SMD", table(nc, "### F.1 "), 11),):  # 2026-11-29: MAPS is computed below from the person-level table
        got = {r[0]: cell(r[1])[0] for r in rows}
        pcs = {r[0]: r[2].rstrip("%") for r in rows}
        check(set(got) <= set(groups5) | {"MB 没有出生年", "没配 MB"}, f"table5 {name}: unknown group")
        for g in groups5:
            g_src = {"配上了但 MB 没有出生年": "MB 没有出生年", "没配上 MB": "没配 MB"}.get(g, g)
            if g_src in got:
                check(report_pct(int(got[g_src]), den) == pcs[g_src], f"table5 {name} {g}: percent")
                t5.append([EN[name], grp_en.get(g, g), int(got[g_src]), den, pct(int(got[g_src]), den)])
            else:
                t5.append([EN[name], grp_en.get(g, g), "", den, ""])
        check(sum(int(v) for v in got.values()) == den, f"table5 {name}: groups do not add up")
    # PBSCR full metadata and 100-composer list (2026-11-26): MB birth years from PBSCR's own reviewed map
    # (new_corpora.md F.3 and new_corpora_step2.md E.2c have the numbers of the borrowed matching; differences are printed)
    master_birth = {}
    with open(MASTER, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            master_birth[r["mb_gid"]] = r["mb_birth_year"]
    # MAPS (2026-11-29): MB birth years from the master table for the composers of the person-level table
    # (new_corpora_step2.md C.5 has the 18 composers before br and bk; differences are printed)
    old_maps = {r[0]: cell(r[1])[0] for r in table(s2, "### C.5 MB 出生年，50 年一组")}
    maps_ps = persons_t1["MAPS（MUS 子集）"]
    cnt = Counter()
    for r in maps_ps:
        g = r["mb_gid"]
        check(not g or g in master_birth, f"table5 MAPS {r['key']}: MB id not in the master table")
        cnt["没配上 MB" if not g else ("配上了但 MB 没有出生年" if not master_birth[g] else era_group(int(master_birth[g])))] += 1
    check(sum(cnt.values()) == len(maps_ps) and set(cnt) <= set(groups5), "table5 MAPS: groups")
    for g in groups5:
        t5.append([EN["MAPS（MUS 子集）"], grp_en.get(g, g), cnt.get(g, 0), len(maps_ps), pct(cnt.get(g, 0), len(maps_ps))])
    diff = {g: (old_maps.get({"配上了但 MB 没有出生年": "MB 没有出生年", "没配上 MB": "没配 MB"}.get(g, g), "0"), cnt.get(g, 0)) for g in groups5}
    print("table5 MAPS new_corpora_step2.md C.5 -> person-level table:", {g: f"{a}->{b}" for g, (a, b) in diff.items() if str(a) != str(b)})
    keys100_t5 = [normalize_p839(l) for l in LIST100.read_text(encoding="utf-8").splitlines() if l.strip()]
    pb_birth = {}
    for k, u, g, b in zip(pmap["source_key"], pmap["usable_for_corpus"], pmap["mb_gid"], pmap["mb_birth_year"]):
        if u == "yes":
            check(g not in master_birth or master_birth[g] == b, f"table5 PBSCR {k}: MB birth year differs from the master table")
        pb_birth[k] = ("matched", b) if u == "yes" else ("unmatched", "")
    check(set(keys100_t5) <= set(pb_birth), "table5: PBSCR 100-composer keys not in the PBSCR map")
    old_pb = {"PBSCR 元数据全集": {r[0]: cell(r[1])[0] for r in table(nc, "### F.3 ")},
              PB100: {r[0]: cell(r[2])[0] for r in table(s2, "### E.2c MB 出生年，50 年一组，三层并排")}}
    for name, keys in (("PBSCR 元数据全集", list(pb_birth)), (PB100, keys100_t5)):
        cnt = Counter()
        for k in keys:
            state, b = pb_birth[k]
            cnt["没配上 MB" if state == "unmatched" else ("配上了但 MB 没有出生年" if not b else era_group(int(b)))] += 1
        check(sum(cnt.values()) == len(keys) and set(cnt) <= set(groups5), f"table5 {name}: groups")
        for g in groups5:
            t5.append([EN[name], grp_en.get(g, g), cnt.get(g, 0), len(keys), pct(cnt.get(g, 0), len(keys))])
        diff = {g: (old_pb[name].get({"配上了但 MB 没有出生年": "MB 没有出生年", "没配上 MB": "没配 MB"}.get(g, g), "0"), cnt.get(g, 0))
                for g in groups5}
        print(f"table5 {name} borrowed -> own:", {g: f"{a}->{b}" for g, (a, b) in diff.items() if str(a) != str(b)})
    no_year = {"matched, no MusicBrainz birth year", "not matched to MusicBrainz"}
    with_year = Counter()
    for r in t5:
        if r[1] not in no_year and r[2] != "":
            with_year[r[0]] += r[2]
    era2 = table(era, "## 2. 只算有 MB 出生年的作曲家")
    check(era2[-1][0] == "合计（分母）", "table5: section 2 total row")
    for i, name in enumerate(era_lists):
        check(with_year[EN[name]] == int(cell(era2[-1][i + 1])[0]), f"table5 {name}: birth-year denominator differs from era_comparison.md section 2")
    by_year_cov = cov["MB 出生年覆盖率"]
    for i, name in enumerate(LISTS7):
        if name == "PBSCR 元数据全集":
            print(f"table5 PBSCR composers with an MB birth year: borrowed {cell(by_year_cov[i].split('（')[0])[0]} -> own {with_year[EN[name]]}")
            continue
        if name in FROM_PERSONS_2026_11_29:  # 2026-11-29: new_corpora.md has the numbers before the data change
            print(f"table5 {name} composers with an MB birth year: new_corpora.md {cell(by_year_cov[i].split('（')[0])[0]} -> {with_year[EN[name]]}")
            continue
        if name in FROM_PERSONS_2026_11_30:  # 2026-11-30: one more composer with an MB birth year (Wesly, Emile, 1887)
            check(with_year[EN[name]] == int(cell(by_year_cov[i].split("（")[0])[0]) + 1, f"table5 {name}: differs from new_corpora.md by more than Wesly, Emile")
            continue
        check(with_year[EN[name]] == int(cell(by_year_cov[i].split("（")[0])[0]), f"table5 {name}: birth-year denominator differs from new_corpora.md")
    sec2 = {(EN[name], grp_en.get(r[0], r[0])): cell(r[i + 1]) for i, name in enumerate(era_lists) for r in era2[:-1]}
    SEC2_LISTS = {EN[name] for name in era_lists}
    NOT_IN_SEC2 = {EN[name] for name in ("SMD", "MAPS（MUS 子集）", "PBSCR 元数据全集", PB100)}
    sec2_used: set[tuple] = set()
    for r in t5:
        if r[1] in no_year or r[2] == "":
            r.append("")
        else:
            p = pct(r[2], with_year[r[0]])
            # 2026-12-03 (v18): a row of a list of section 2 that is not found there stops the script (it was skipped before)
            check(r[0] in SEC2_LISTS or r[0] in NOT_IN_SEC2, f"table5 {r[0]}: list neither in era_comparison.md section 2 nor in NOT_IN_SEC2")
            if r[0] in SEC2_LISTS:
                check((r[0], r[1]) in sec2, f"table5 {r[0]} {r[1]}: not found in era_comparison.md section 2")
                sec2_used.add((r[0], r[1]))
                check(sec2[(r[0], r[1])] == (str(r[2]), report_pct(r[2], with_year[r[0]])), f"table5 {r[0]} {r[1]}: differs from era_comparison.md section 2")
            r.append(p)
    check(sec2_used == set(sec2), f"table5: rows of era_comparison.md section 2 not compared: {set(sec2) - sec2_used}")
    imslp19 = sum(r[2] for r in t5 if r[0] == EN["IMSLP 钢琴曲表"] and r[1] in ("1800-1849", "1850-1899"))
    maestro19 = sum(r[2] for r in t5 if r[0] == "MAESTRO" and r[1] in ("1800-1849", "1850-1899"))
    check((imslp19, with_year[EN["IMSLP 钢琴曲表"]], maestro19, with_year["MAESTRO"]) == (2240, 2901, 28, 43), "table5: 19th-century check")  # 2026-11-30: Wesly (2239, 2900 before)  # 2026-11-29: MAESTRO 44 -> 43
    write("table5_birth_years.csv", ["list", "musicbrainz_birth_year", "composers", "denominator", "percent", "percent_of_composers_with_birth_year"], t5)

    # ---------------- table 6: PBSCR 100-composer list ----------------
    t6 = []
    for r in table(s2, "### E.2e "):
        full, sel, rate = int(cell(r[1])[0]), int(cell(r[2])[0]), r[3].rstrip("%")
        check(full >= 10 and report_pct(sel, full) == rate, f"table6 {r[0]}: rate")
        t6.append([r[0], full, sel, pct(sel, full)])
        findings[f"t6 {r[0]}"] = (sel, full, sel / full * 100)
    m = re.search(r"全部：100/3,726（([\d.]+)%）；有国籍分类的：100/3,114（([\d.]+)%）。", s2)
    check(bool(m) and report_pct(100, 3726) == m.group(1) and report_pct(100, 3114) == m.group(2), "table6: totals line")
    t6.append(["all composers", 3726, 100, pct(100, 3726)])
    t6.append(["composers with at least one IMSLP nationality category", 3114, 100, pct(100, 3114)])
    findings["t6 all"] = 100 / 3726 * 100
    write("table6_pbscr_selection.csv", ["imslp_nationality_category", "composers_in_full_metadata", "composers_in_100_composer_list", "selection_percent"], t6)

    # ---------------- table 7: GiantMIDI-Piano composer list errors ----------------
    with open(EN_CLASS, encoding="utf-8-sig", newline="") as f:
        cls = list(csv.DictReader(f))
    check(len(cls) == 130, "table7: classification rows")
    rep = {r[0]: r[2] for r in table(NCR3_CLASSES.read_text(encoding="utf-8"), "### 6.1 按 category 计数")}
    zh = {"error": "错误", "emigration or birthplace": "移民或出生地", "historical territory": "历史疆域",
          "possibly a different person": "可能不是同一个人", "uncertain": "存疑"}
    cat_n = Counter(r["category"] for r in cls)
    err_conf = Counter(r["confidence"] for r in cls if r["category"] == "error")
    check(set(cat_n) == set(zh), "table7: categories")
    t7 = []
    for en_c, zh_c in zh.items():
        check(str(cat_n[en_c]) == rep[zh_c], f"table7 {en_c}: count differs from nationality_comparison_r3_2026-12-04_v27.md 6.1")
        t7.append(["count", en_c, "", "", "", "", cat_n[en_c], 130, pct(cat_n[en_c], 130), ""])
        if en_c == "error":
            for c_en, c_zh in (("high", "高"), ("medium", "中"), ("low", "低")):
                check(str(err_conf[c_en]) == rep.get(f"其中 confidence {c_zh}", "0"), f"table7 error {c_en}")  # a confidence with no row is not in the report
                t7.append(["count", "error", c_en, "", "", "", err_conf[c_en], 130, pct(err_conf[c_en], 130), ""])
    order = {"high": 0, "medium": 1, "low": 2}
    errs = sorted((r for r in cls if r["category"] == "error"), key=lambda r: (order[r["confidence"]], r["composer_name"]))
    check(len(errs) == 17, "table7: error rows")  # 2026-12-04 (v25): Lazare (16 before)
    # The English copy of the classification table says "Checked by the author" in the note of Charles Collin since 2026-12-01
    # (it said "Checked by the user" before, and table 7 replaced the words; the table 7 note is the same either way).
    # The author's corrections of 2026-11-30 (validation/en/table7_author_corrections.csv): the reason of an error row,
    # where corrected, is written in its corrected form; each must replace exactly one note (only the error rows are in table 7).
    with open(AUTHOR_CORR, encoding="utf-8-sig", newline="") as f:
        corr = [c for c in csv.DictReader(f) if c["source_table"] == "validation/manual_checked_vs_mb_review_r3.csv" and c["field"] == "note"]
    err_names = {r["composer_name"] for r in errs}
    corrected = {c["key"]: {c["original_text"]: c["corrected_text"]} for c in corr if c["key"] in err_names}
    check(sorted(corrected) == ["Alberto Williams", "André Messager"], "table7: author's corrections of error notes")
    check(all(sum(r["composer_name"] == k and r["note"] in v for r in errs) == 1 for k, v in corrected.items()), "table7: corrected note not found")
    by_author = [r for r in errs if r["note"].startswith("Checked by the author: ")]
    check(len(by_author) == 1 and by_author[0]["composer_name"] == "Charles Collin", "table7: note checked by the author")
    for r in errs:
        note = r["note"]
        note = corrected.get(r["composer_name"], {}).get(note, note)
        t7.append(["error row", "error", r["confidence"], r["composer_name"], r["manual_nationality"], r["mb_nationality_approx"], "", "", "", note])
    findings["t7"] = (cat_n["error"], err_conf["high"])
    write("table7_giantmidi_errors.csv", ["row_type", "category", "confidence", "composer_name", "nationality_in_giantmidi_piano_composer_list",
                                          "musicbrainz_nationality", "composers", "denominator", "percent", "note"], t7)

    # ---------------- tables 8 to 10: regions (2026-11-25) ----------------
    with open(CATMAP, encoding="utf-8-sig", newline="") as f:
        cmap = {r["imslp_category"]: r["merged_label"] for r in csv.DictReader(f)}
    with open(REGIONMAP, encoding="utf-8-sig", newline="") as f:
        rmap = {r["label"]: r["region"] for r in csv.DictReader(f)}
    check(set(rmap.values()) == set(REGIONS), "region map: regions")
    keys100 = [normalize_p839(l) for l in LIST100.read_text(encoding="utf-8").splitlines() if l.strip()]
    check(len(keys100) == 100 and len(set(keys100)) == 100, "PBSCR 100-composer list: not 100 distinct keys")
    pb_rows = {r["key"]: r for r in people["PBSCR 元数据全集"]}
    check(set(keys100) <= set(pb_rows), "PBSCR 100-composer list: keys not all in the PBSCR full metadata")
    people[PB100] = [pb_rows[k] for k in keys100]

    def weights(r: dict, source: str) -> dict:
        """Label weights of one person under one nationality source."""
        if source == "musicbrainz_only":
            return {r["MB 国籍原值"]: Fraction(1)} if r["MB 国籍原值"] else {}
        if source == "imslp_category_only":
            cats = r["IMSLP 原标签"].split("; ") if r["IMSLP 原标签"] else []
            check(all(c in cmap for c in cats), "unknown IMSLP category")
            labels = sorted({cmap[c] for c in cats if cmap[c]})
            return {l: Fraction(1, len(labels)) for l in labels}
        labels = r["合并后的标签"].split("; ") if r["合并后的标签"] else []
        if r["来源"] == "MB":
            return {labels[0]: Fraction(1)}
        return {l: Fraction(1, len(labels)) for l in labels}

    SOURCES = ["musicbrainz_only", "imslp_category_only", "merged"]
    region_counts: dict[tuple, tuple] = {}
    t8 = []
    t1_merged = {r[0]: (r[6], r[4]) for r in t1}
    for name in CORPORA + [REFERENCE] + INTERMEDIATE:
        ps = people[name]
        for src in SOURCES:
            rc, has = Counter(), 0
            for r in ps:
                w_ = weights(r, src)
                if w_:
                    has += 1
                    check(sum(w_.values()) == 1, f"table8 {name}: weights")
                for l, v in w_.items():
                    check(l in rmap, f"table8: label {l!r} not in the region map")
                    rc[rmap[l]] += v
            check(sum(rc.values()) == has, f"table8 {name} {src}: regions do not add up to composers with a nationality")
            if name != PB100:
                if src == "merged":
                    check(has == t1_merged[EN[name]][0], f"table8 {name}: merged composers with a nationality differ from table1")
                if src == "musicbrainz_only":
                    check(has == t1_merged[EN[name]][1], f"table8 {name}: MusicBrainz composers with a nationality differ from table1")
            region_counts[(name, src)] = (rc, has, len(ps))
            for reg in REGIONS:
                t8.append([EN[name], src, reg, num(rc[reg]), has, len(ps), pct(rc[reg], has) if has else ""])
            out_eu = has - rc["Europe"]
            t8.append([EN[name], src, "outside Europe", num(out_eu), has, len(ps), pct(out_eu, has) if has else ""])
    write("table8_regions.csv", ["list", "nationality_source", "region", "composers", "composers_with_nationality", "composers_total", "percent"], t8)

    # table 9: PBSCR 100-composer list
    # 2026-11-26: PBSCR's own matching; new_corpora_step2.md E.2a has the borrowed numbers, only printed for comparison
    e2a = {r[0]: r[2] for r in table(s2, "### E.2a MB 国籍（nationality_approx），三层并排")}
    ps = people[PB100]
    matched = sum(1 for r in ps if r["mb_gid"])
    mb_has = sum(1 for r in ps if r["MB 国籍原值"])
    merged_has = region_counts[(PB100, "merged")][1]
    ger = sum(1 for r in ps if r["MB 国籍原值"] == "Germany")
    p100 = pmap.set_index("source_key")
    check(matched == sum(1 for k in keys100 if p100.at[k, "usable_for_corpus"] == "yes"), "table9: matched differs from the PBSCR map")
    print(f"table9 PBSCR 100 borrowed -> own: matched {100 - int(cell(e2a['没配 MB'])[0])} -> {matched}; "
          f"MB nationality {100 - int(cell(e2a['没配 MB'])[0]) - int(cell(e2a['MB 没有国籍'])[0])} -> {mb_has}; Germany {cell(e2a['Germany'])[0]} -> {ger}")
    t9 = [["coverage", "", "matched to MusicBrainz", matched, 100, pct(matched, 100), "", "", ""],
          ["coverage", "", "with MusicBrainz nationality", mb_has, 100, pct(mb_has, 100), "", "", ""],
          ["coverage", "", "with nationality (MusicBrainz or IMSLP category)", merged_has, 100, pct(merged_has, 100), "", "", ""]]
    gt, gm = Counter(), Counter()
    for r in ps:
        for l, v in weights(r, "merged").items():
            gt[FIG_GROUP.get(l, l)] += v
        if r["MB 国籍原值"]:
            gm[FIG_GROUP.get(r["MB 国籍原值"], r["MB 国籍原值"])] += 1
    check(sum(gt.values()) == merged_has and sum(gm.values()) == mb_has, "table9: totals")
    order = sorted(gt, key=lambda l: (-gt[l], l))
    for rank, l in enumerate(order[:TOP], 1):
        t9.append(["nationality (figure grouping)", rank, l, num(gt[l]), merged_has, pct(gt[l], merged_has), gm.get(l, 0), mb_has, pct(gm.get(l, 0), mb_has)])
    ot, om = merged_has - sum(gt[l] for l in order[:TOP]), mb_has - sum(gm.get(l, 0) for l in order[:TOP])
    t9.append(["nationality (figure grouping)", "", f"Other ({max(len(order) - TOP, 0)} labels)", num(ot), merged_has, pct(ot, merged_has), om, mb_has, pct(om, mb_has)])
    write("table9_pbscr100.csv", ["section", "rank", "item", "count", "denominator", "percent",
                                  "musicbrainz_only_count", "musicbrainz_only_denominator", "musicbrainz_only_percent"], t9)

    # table 10: representation relative to the IMSLP solo piano list (merged)
    rc_ref, has_ref, _ = region_counts[(REFERENCE, "merged")]
    expected_check: dict[tuple, str] = {}
    t10 = []
    for name in CORPORA:
        rc, has, _ = region_counts[(name, "merged")]
        for reg in REGIONS + ["outside Europe"]:
            c = has - rc["Europe"] if reg == "outside Europe" else rc[reg]
            i = has_ref - rc_ref["Europe"] if reg == "outside Europe" else rc_ref[reg]
            ratio = half_up((Fraction(c) / has) / (Fraction(i) / has_ref), 2) if i else ""
            # expected count if the corpus had the IMSLP list's share (unrounded share, one decimal) (2026-11-26)
            expected = Fraction(has) * Fraction(i) / Fraction(has_ref)
            t10.append([EN[name], reg, pct(c, has), pct(i, has_ref), ratio, num(c), has, half_up(expected, 1)])
            expected_check[(EN[name], reg)] = half_up(expected, 1)
    # 2026-11-29: 15.1 before (MAESTRO 44 -> 43 composers)
    check(expected_check[("MAESTRO", "outside Europe")] == "14.7", f"table10: MAESTRO outside Europe expected {expected_check[('MAESTRO', 'outside Europe')]}")
    check(expected_check[(PB100, "outside Europe")] == ("34.2" if region_counts[(PB100, "merged")][1] == 100 else expected_check[(PB100, "outside Europe")]),
          "table10: PBSCR 100 outside Europe expected")
    write("table10_representation.csv", ["list", "region", "corpus_percent", "imslp_solo_piano_list_percent", "ratio",
                                         "composers", "composers_with_nationality", "expected_if_like_imslp"], t10)

    # ---------------- table 11: error checks (2026-11-26) ----------------
    t11 = []

    def add11(check_name, list_name, n, correct, wrong, cannot, other, source, note, intervals=True):
        check(correct + wrong + cannot + other == n, f"table11 {check_name} {list_name}: counts do not add up to {n}")
        judged = correct + wrong
        lo_j, hi_j = wilson(wrong, judged) if intervals else ("", "")
        lo_s, hi_s = wilson(wrong, n) if intervals else ("", "")
        t11.append([check_name, list_name, n, correct, wrong, cannot, other, pct(wrong, judged) if judged else "", pct(wrong, n),
                    lo_j, hi_j, lo_s, hi_s, source, note])

    with open(TALLIES, encoding="utf-8-sig", newline="") as f:
        tal = list(csv.DictReader(f))
    for lst in ("IMSLP solo piano list", "GiantMIDI candidate list (2026 re-run)", "GiantMIDI-Piano composer list"):
        rows = {r["outcome"]: r for r in tal if r["check"] == "unverified_sample" and r["list"] == lst}
        n = int(rows["correct"]["size"])
        add11("random sample of matches whose years cannot be checked", lst, n, int(rows["correct"]["count"]), int(rows["wrong"]["count"]),
              int(rows["cannot judge"]["count"]), 0, "validation/review_tallies.csv",
              "wrong = matched to a different person; tallies only, the judgement of each sampled key is not recorded")
    check([r[4] for r in t11] == [0, 3, 0], "table11: wrong counts of the random samples differ from risky_matches.md (3 in the GiantMIDI sample)")
    with open(UNM_J, encoding="utf-8-sig", newline="") as f:
        unm = list(csv.DictReader(f))
    check(len(unm) == 34, "table11: unmatched audit judgements")
    for src, lst in (("IMSLP", "IMSLP solo piano list"), ("GiantMIDI 候选表（2026 年复现）", "GiantMIDI candidate list (2026 re-run)")):
        c = Counter(r["judgment"] for r in unm if r["source"] == src)
        check(set(c) <= {"是", "很可能", "可能", "无法判断"}, "table11: unmatched audit judgement values")
        in_mb, possible, cannot = c["是"] + c["很可能"], c["可能"], c["无法判断"]
        add11("random sample of unmatched composers: actually in MusicBrainz", lst, AUDIT_SAMPLE, AUDIT_SAMPLE - in_mb - possible - cannot,
              in_mb, cannot, possible, "validation/unmatched_audit_judgments.csv",
              f"wrong = in MusicBrainz ('yes' {c['是']}, 'very likely' {c['很可能']}), i.e. a missed match; other = 'possible' {possible}; "
              "correct = judged not in MusicBrainz; seed 20261118; based on the names, dates and MusicBrainz candidates listed in out/bias_chapter/unmatched_audit.md")
    with open(ACC_J, encoding="utf-8", newline="") as f:
        acc = list(csv.DictReader(f))
    check(len(acc) == 60, "table11: accuracy judgements")
    for sample, col, label, n_exp in (("样本1", "MB国籍判断", "sample 1 (all three sources): MusicBrainz nationality", 30),
                                      ("样本1", "Wikidata公民身份判断", "sample 1 (all three sources): Wikidata citizenship", 30),
                                      ("样本1", "IMSLP国籍分类判断", "sample 1 (all three sources): IMSLP nationality category", 30),
                                      ("样本2", "IMSLP国籍分类判断", "sample 2 (IMSLP category only): IMSLP nationality category", 30)):
        c = Counter(r[col] for r in acc if r["样本"] == sample)
        check(set(c) <= {"符合", "错", "判断不了", "标准不同"} and sum(c.values()) == n_exp, f"table11: accuracy {label}")
        add11("nationality accuracy sample (IMSLP solo piano list)", label, n_exp, c["符合"], c["错"], c["判断不了"], c["标准不同"],
              "validation/nationality_accuracy_judgments.csv",
              f"other = 'different standard' {c['标准不同']} (a true but different fact, e.g. birthplace); seed 20261124; based on the evidence collected by script in out/bias_chapter/nationality_accuracy_sample.md")
    # The 16 "error" rows were assigned a side in out/bias_chapter/giantmidi_error_side.csv (2026-11-27); a 17th row (Martín Lazare) was added on 2026-12-04 (v25). The row of table 11 for all
    # comparable composers was removed on 2026-12-03 (v19, author's decision): it is not an error rate. The checks are kept.
    v74 = {r[0]: r[2] for r in table(ncr3, "### 7.4 人工核对表和 MB 的国籍比较")}
    disagree = int(cell(v74["不一致"])[0])
    with open(ERROR_SIDE, encoding="utf-8-sig", newline="") as f:
        side = list(csv.DictReader(f))
    check(len(side) == cat_n["error"] == 17 and {r["composer_name"] for r in side} == {r["composer_name"] for r in errs},
          "table11: error-side file does not list the 17 error rows")
    sides = Counter(r["side"] for r in side)
    check(set(sides) <= set(SIDES), f"table11: unknown side values {set(sides)}")
    check(sum(cat_n.values()) == disagree == 130, "table11: classification count differs from section 7.4")
    # PBSCR new matches: all 37 checked (2026-11-27)
    with open(PBSCR_JUDG, encoding="utf-8-sig", newline="") as f:
        pj = Counter(r["judgement"] for r in csv.DictReader(f))
    check(dict(pj) == {"correct": 34, "wrong": 1, "cannot judge": 2}, f"table11: PBSCR judgements {dict(pj)}")
    add11("PBSCR new matches (all 37 checked)", "PBSCR (full metadata)", 37, pj["correct"], pj["wrong"], pj["cannot judge"], 0,
          "validation/pbscr_new_only_judgments.csv",
          "all 37 checked, not a sample; Szopski, Felicjan (carried over as an accept) is not one of the 37; checked online, web addresses in the evidence column, archived on 2026-11-30 in validation/en/web_sources_archive.csv",
          intervals=False)
    write("table11_error_checks.csv", ["check", "list", "sample", "correct", "wrong", "cannot_judge", "other",
                                       "error_percent_of_judged", "error_percent_of_sample",
                                       "wilson95_low_of_judged", "wilson95_high_of_judged", "wilson95_low_of_sample", "wilson95_high_of_sample",
                                       "source", "note"], t11)

    # ---------------- table 12: Wikidata birth years (2026-11-27) ----------------
    wd = wikidata_recount()
    check(wd["IMSLP"]["all"][0] == 2365 and sum(wd["IMSLP"]["all"]) == 2431 and wd["repro"]["all"][0] == 5704 and sum(wd["repro"]["all"]) == 5974,  # 2026-11-30: Wesly (2430, 5973 before)
          
          "table12: Wikidata recount differs from the frozen-state numbers")
    url_methods = {"imslp_url", "imslp_url_ambiguous"}
    bc = WD_REPORT.read_text(encoding="utf-8")
    before_all = {r[0]: r for r in table(bc, "## 1. 核对一：usable 的 MB 配对（C）")}
    before_m = {"IMSLP": table(bc, "### 1.1 IMSLP：按 method"), "repro": table(bc, "### 1.2 GiantMIDI 候选表（2026 年复现）：按 method")}
    t12 = []
    for key, lst, zh_row in (("IMSLP", "IMSLP solo piano list", "IMSLP"), ("repro", "GiantMIDI candidate list (2026 re-run)", "GiantMIDI 候选表（2026 年复现）")):
        r = before_all[zh_row]
        b_all = [int(cell(r[2])[0])] + [int(cell(x)[0]) for x in r[3:7]]  # comparable, same, 1-2, 3-10, >10
        check(sum(b_all[1:]) == b_all[0], f"table12 {key}: before-round-4 bins do not add up")
        rows_m = [[int(cell(x)[0]) for x in row[1:6]] for row in before_m[key] if row[0] not in url_methods]
        b_name = [sum(x[i] for x in rows_m) for i in range(5)]
        check(sum(int(cell(row[1])[0]) for row in before_m[key]) == b_all[0], f"table12 {key}: before-round-4 methods do not add up")
        f_all = [sum(wd[key]["all"])] + wd[key]["all"]
        f_name = [sum(v[i] for m, v in wd[key].items() if m not in url_methods | {"all"}) for i in range(4)]
        f_name = [sum(f_name)] + f_name
        for matches, b, fi in (("all", b_all, f_all), ("not through an IMSLP link", b_name, f_name)):
            t12.append([lst, matches, "before review round 4", b[0], b[1], b[0] - b[1], b[4],
                        "out/bias_chapter/wikidata_birthcheck.md, sections 1, 1.1 and 1.2"])
            t12.append([lst, matches, "final", fi[0], fi[1], fi[0] - fi[1], fi[4],
                        "bias_wikidata_recount.py output; review round 4 removed matches found by this check, so this is not an independent error rate"])
    check([r[6] for r in t12 if r[2] == "final" and r[1] == "all"] == [5, 26], "table12: final keys more than 10 years apart differ from 5 and 26")  # 2026-11-30: Wesly (4, 25 before)
    write("table12_wikidata_birthyear.csv", ["list", "matches", "stage", "comparable", "same_year", "different_year",
                                            "more_than_10_years_apart", "note"], t12)

    # ---------------- tables 13 and 14: era by region from IMSLP period categories (2026-11-27) ----------------
    # Periods per composer from out/bias_chapter/era_periods_persons.csv (bias_era_periods.py). A composer with n merged
    # nationality labels and m period groups counts 1/(n x m) in each label and period group.
    per_rows: dict[tuple, list] = {}
    with open(ERA_PERIODS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            per_rows[(r["list"], r["key"])] = [g for g in r["period_groups"].split("; ") if g]
    check(len(per_rows) == sum(len(people[n]) for n in LISTS7), "table13: the period file does not match the merged table")
    era_lists = [REFERENCE, "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "PBSCR 元数据全集", PB100, "MAESTRO", "SMD", "MAPS（MUS 子集）"]
    era: dict[str, tuple] = {}
    for name in era_lists:
        src = "PBSCR 元数据全集" if name == PB100 else name
        cnt = {pg: Counter() for pg in PERIOD_GROUPS}
        has_nat = no_period = 0
        for r in people[name]:
            check((src, r["key"]) in per_rows, f"table13 {name} {r['key']!r}: no row in the period file")
            w_ = weights(r, "merged")
            if not w_:
                continue
            has_nat += 1
            groups = per_rows[(src, r["key"])]
            if not groups:
                no_period += 1
                continue
            for lab, v in w_.items():
                reg = rmap[FIG_GROUP.get(lab, lab)]
                for pg in groups:
                    cnt[pg][reg] += v / len(groups)
        check(has_nat == region_counts[(name, "merged")][1], f"table13 {name}: composers with a nationality differ from table8")
        total = sum(sum(c.values()) for c in cnt.values())
        check(total == has_nat - no_period, f"table13 {name}: weights do not add up")
        check((name in EXPECTED_WITH_PERIOD) != (name in NO_EXPECTED_PERIOD), f"table13 {name}: no expected number and not in NO_EXPECTED_PERIOD")
        check(name in NO_EXPECTED_PERIOD or total == EXPECTED_WITH_PERIOD[name], f"table13 {name}: {total} with a period, expected {EXPECTED_WITH_PERIOD.get(name)}")
        era[name] = (cnt, has_nat, no_period, total)

    def reg_val(c: Counter, reg: str):
        return sum(c.values()) - c["Europe"] if reg == "outside Europe" else c[reg]

    t13 = []
    range_note = ("IMSLP's own range from https://imslp.org/wiki/Browse_people_by_time_period (checked on 2026-11-27); "
                  "style periods, the ranges overlap")
    for name in era_lists:
        cnt, has_nat, no_period, total = era[name]
        for pg in PERIOD_GROUPS + ["all periods"]:
            c = sum((cnt[x] for x in PERIOD_GROUPS), Counter()) if pg == "all periods" else cnt[pg]
            n = sum(c.values())
            row = [EN[name], pg, PERIOD_RANGES.get(pg, ""), num(n), pct(n, total) if total else ""]
            for reg in REGIONS:
                row += [num(c[reg]), pct(c[reg], n) if n else ""]
            row += [pct(c["Europe"], n) if n else "", pct(n - c["Europe"], n) if n else ""]
            if pg == "all periods":
                row.append(f"{has_nat:,} composers with a merged nationality (table 8); {no_period:,} without an IMSLP period category, not counted here")
            else:
                row.append(range_note)
            t13.append(row)
    hdr13 = ["list", "period", "imslp_range", "composers", "share_of_list"]
    for reg in REGIONS:
        slug = reg.lower().replace(" ", "_")
        hdr13 += [f"{slug}_composers", f"{slug}_share"]
    write("table13_era_region.csv", hdr13 + ["europe_share", "outside_europe_share", "note"], t13)

    # table 14: five corpora against the IMSLP solo piano list, overall and era-adjusted
    ref_cnt, _, _, ref_total = era[REFERENCE]
    t10_exp = {(r[0], r[1]): r[7] for r in t10}
    t14, c4 = [], []
    for name in CORPORA:
        cnt, _, _, total = era[name]
        for reg in ERA_REGIONS:
            actual = sum(reg_val(cnt[pg], reg) for pg in PERIOD_GROUPS)
            exp_all = Fraction(total) * sum(reg_val(ref_cnt[pg], reg) for pg in PERIOD_GROUPS) / ref_total
            exp_adj = Fraction(0)
            for pg in PERIOD_GROUPS:
                n_pg = sum(cnt[pg].values())
                ref_pg = sum(ref_cnt[pg].values())
                if n_pg:
                    check(ref_pg > 0, f"table14 {name}: period {pg} has composers but the IMSLP list has none")
                    exp_adj += n_pg * reg_val(ref_cnt[pg], reg) / ref_pg
            notes = []
            r_all = half_up(actual / exp_all, 2) if exp_all >= 5 else ""
            r_adj = half_up(actual / exp_adj, 2) if exp_adj >= 5 else ""
            if exp_all < 5:
                notes.append("too few (overall expected count below 5)")
            if exp_adj < 5:
                notes.append("too few (era-adjusted expected count below 5)")
            t14.append([EN[name], reg, num(total), num(actual), half_up(exp_all, 1), half_up(exp_adj, 1), r_all, r_adj, "; ".join(notes)])
            c4.append((EN[name], reg, half_up(exp_all, 1), t10_exp[(EN[name], reg)]))
    write("table14_era_adjusted.csv", ["corpus", "region", "composers_with_nationality_and_period", "actual", "expected_overall",
                                       "expected_era_adjusted", "ratio_overall", "ratio_era_adjusted", "note"], t14)
    print("C4: expected_overall (table14) against expected_if_like_imslp (table10):")
    for a, b, x, y in c4:
        print(f"   {a} | {b} | {x} | {y} | diff {float(x) - float(y):+.1f}")

    # ---------------- tables 15 to 17: nationality by source (2026-12-01, author's decision of 2026-12-01) ----------------
    # MusicBrainz nationality and IMSLP nationality categories are two databases. These tables give the regional measures of
    # tables 8, 13 and 14 for each source on its own (versions mb and imslp) and for the merged nationality (version merged),
    # each against the IMSLP solo piano list restricted to its composers with a nationality in that version. Every value is
    # checked against out/checks/nationality_by_source_2026-12-01.md, and each version against table 8 (and the merged version
    # against tables 13 and 14).
    VERS = [("mb", "musicbrainz_only", "MB"), ("imslp", "imslp_category_only", "IMSLP"), ("merged", "merged", "merged")]
    nbs = NBS.read_text(encoding="utf-8")
    by_v: dict[str, dict] = {}
    for short, src, _ in VERS:
        d = {}
        for name in era_lists:
            psrc = "PBSCR 元数据全集" if name == PB100 else name
            rc, has = Counter(), 0
            cnt = {pg: Counter() for pg in PERIOD_GROUPS}
            for r in people[name]:
                w_ = weights(r, src)
                if not w_:
                    continue
                has += 1
                groups = per_rows[(psrc, r["key"])]
                for lab, v in w_.items():
                    check(rmap[FIG_GROUP.get(lab, lab)] == rmap[lab], f"table15: region of {lab!r} changes with the grouping")
                    reg = rmap[lab]
                    rc[reg] += v
                    for pg in groups:
                        cnt[pg][reg] += v / len(groups)
            check((rc, has) == region_counts[(name, src)][:2], f"table15 {name} {short}: differs from table8")
            if short == "merged":
                check(cnt == era[name][0], f"table15 {name}: era counts differ from table13")
            d[name] = (rc, has, len(people[name]), cnt)
        by_v[short] = d

    note15 = {"mb": "MusicBrainz nationality (nationality_approx) only; one label per composer",
              "imslp": ("IMSLP nationality categories only, mapped with validation/imslp_category_map.csv; a composer with n categories "
                        "counts 1/n in each, so regional counts can be fractional; composers_with_nationality counts persons"),
              "merged": ("MusicBrainz nationality where present, otherwise IMSLP categories (1/n), as in tables 8, 10, 13 and 14; "
                         "the share of composers whose label comes from each source differs between lists")}
    rep2 = {r[0]: r for r in table(nbs, "## 2. Composers with a nationality and the share in Europe")}
    t15 = []
    for name in era_lists:
        for i, (short, _, _) in enumerate(VERS):
            rc, has, tot, _ = by_v[short][name]
            out_eu = has - rc["Europe"]
            row = [EN[name], short, tot, has, pct(rc["Europe"], has), num(out_eu), pct(out_eu, has)]
            for reg in REGIONS:
                row += [num(rc[reg]), pct(rc[reg], has)]
            row.append(note15[short])
            t15.append(row)
            rr = rep2[EN[name]]
            check(rr[1 + 2 * i] == f"{has:,}" and rr[2 + 2 * i] == f"{report_pct(rc['Europe'], has)}%",
                  f"table15 {name} {short}: differs from nationality_by_source_2026-12-01.md section 2 ({rr})")
    hdr15 = ["list", "version", "composers_total", "composers_with_nationality", "europe_share", "outside_europe_composers", "outside_europe_share"]
    for reg in REGIONS:
        slug = reg.lower().replace(" ", "_")
        hdr15 += [f"{slug}_composers", f"{slug}_share"]
    write("table15_europe_share_by_source.csv", hdr15 + ["note"], t15)

    rep3 = {(r[0], r[1]): r for r in table(nbs, "## 3. Outside Europe: ratio of actual to expected (table 14 method)")}
    t14_out = {r[0]: r for r in t14 if r[1] == "outside Europe"}
    t16 = []
    for name in CORPORA:
        for short, _, rep_v in VERS:
            cnt = by_v[short][name][3]
            ref_cnt_v = by_v[short][REFERENCE][3]
            total = sum(sum(c.values()) for c in cnt.values())
            ref_total_v = sum(sum(c.values()) for c in ref_cnt_v.values())
            actual = sum(reg_val(cnt[pg], "outside Europe") for pg in PERIOD_GROUPS)
            exp_all = Fraction(total) * sum(reg_val(ref_cnt_v[pg], "outside Europe") for pg in PERIOD_GROUPS) / ref_total_v
            exp_adj = Fraction(0)
            for pg in PERIOD_GROUPS:
                n_pg, ref_pg = sum(cnt[pg].values()), sum(ref_cnt_v[pg].values())
                if n_pg:
                    check(ref_pg > 0, f"table16 {name} {short}: period {pg} has composers but the reference has none")
                    exp_adj += n_pg * reg_val(ref_cnt_v[pg], "outside Europe") / ref_pg
            r_all = half_up(actual / exp_all, 2) if exp_all >= 5 else ""
            r_adj = half_up(actual / exp_adj, 2) if exp_adj >= 5 else ""
            notes = []
            if exp_all < 5:
                notes.append("too few (overall expected count below 5)")
            if exp_adj < 5:
                notes.append("too few (era-adjusted expected count below 5)")
            t16.append([EN[name], short, num(total), num(ref_total_v), num(actual), half_up(exp_all, 1), r_all,
                        half_up(exp_adj, 1), r_adj, "; ".join(notes)])
            rr = rep3[(EN[name], rep_v)]
            rep_r = lambda e: f"{float(actual / e):.2f}" if e >= 5 else f"too few (expected {float(e):.1f})"  # the report's own format
            want = [f"{float(total):g}", f"{float(actual):.2f}", f"{float(exp_all):.1f}",
                    rep_r(exp_all), f"{float(exp_adj):.1f}", rep_r(exp_adj)]
            check(rr[2:8] == want, f"table16 {name} {short}: differs from nationality_by_source_2026-12-01.md section 3 ({rr[2:8]} vs {want})")
            if short == "merged":
                r14 = t14_out[EN[name]]
                check([r14[2], r14[3], r14[4], r14[5], r14[6], r14[7]] == [num(total), num(actual), half_up(exp_all, 1),
                      half_up(exp_adj, 1), r_all, r_adj], f"table16 {name}: merged version differs from table14")
    write("table16_outside_europe_by_source.csv", ["corpus", "version", "composers_with_nationality_and_period",
                                                   "reference_composers_with_nationality_and_period", "actual_outside_europe",
                                                   "expected_overall", "ratio_overall", "expected_era_adjusted",
                                                   "ratio_era_adjusted", "note"], t16)

    rep4 = {r[0]: r for r in table(nbs, "## 4. Romantic period: share outside Europe (table 13 method)")}
    t13_rom = {r[0]: r for r in t13 if r[1] == "Romantic"}
    t17 = []
    for name in era_lists:
        for i, (short, _, _) in enumerate(VERS):
            c = by_v[short][name][3]["Romantic"]
            n = sum(c.values())
            out_eu = n - c["Europe"]
            t17.append([EN[name], short, num(n), num(out_eu), pct(out_eu, n) if n else "",
                        "IMSLP period category Romantic; a composer with n nationality labels and m period groups counts 1/(n x m); "
                        "composers without an IMSLP period category are not counted"])
            check(rep4[EN[name]][1 + i] == (f"{report_pct(out_eu, n)}% of {float(n):.2f}" if n else ""),
                  f"table17 {name} {short}: differs from nationality_by_source_2026-12-01.md section 4")
            if short == "merged":
                check(t13_rom[EN[name]][3] == num(n) and t13_rom[EN[name]][-2] == pct(out_eu, n), f"table17 {name}: merged version differs from table13")
    write("table17_romantic_by_source.csv", ["list", "version", "romantic_composers", "romantic_outside_europe_composers",
                                            "romantic_outside_europe_share", "note"], t17)

    # ---------------- table 18: period shares of all composers with an IMSLP period category (2026-12-01) ----------------
    # Author's decision of 2026-12-01: the period distribution does not depend on nationality, so it is counted over every
    # composer of the list with an IMSLP period category, whatever their nationality (m period groups count 1/m each).
    # Check: the same count restricted to the composers with a merged nationality gives the counts and share_of_list of table 13,
    # so the two tables differ only in the denominator.
    t13_by = {(r[0], r[1]): r for r in t13}
    t18 = []
    for name in era_lists:
        psrc = "PBSCR 元数据全集" if name == PB100 else name
        all_c, nat_c = Counter(), Counter()
        no_period = 0
        for r in people[name]:
            groups = per_rows[(psrc, r["key"])]
            if not groups:
                no_period += 1
                continue
            for pg in groups:
                check(pg in PERIOD_GROUPS, f"table18 {name}: unknown period group {pg!r}")
                all_c[pg] += Fraction(1, len(groups))
                if weights(r, "merged"):
                    nat_c[pg] += Fraction(1, len(groups))
        total, nat_total = sum(all_c.values()), sum(nat_c.values())
        check(total == len(people[name]) - no_period, f"table18 {name}: weights do not add up")
        check(nat_total == era[name][3], f"table18 {name}: composers with a merged nationality and a period differ from table13")
        for pg in PERIOD_GROUPS:
            r13 = t13_by[(EN[name], pg)]
            check(r13[3] == num(nat_c[pg]) and r13[4] == pct(nat_c[pg], nat_total),
                  f"table18 {name} {pg}: restricted to a merged nationality, differs from table13 ({r13[3]}, {r13[4]})")
            t18.append([EN[name], pg, PERIOD_RANGES.get(pg, ""), num(all_c[pg]), pct(all_c[pg], total), num(total),
                        len(people[name]), no_period,
                        "all composers of the list with an IMSLP period category, whatever their nationality; m period groups count "
                        "1/m each; table 13 gives the same count among composers with a merged nationality"])
    write("table18_period_share.csv", ["list", "period", "imslp_range", "composers", "share_of_composers_with_period",
                                       "composers_with_period", "composers_in_list", "composers_without_period", "note"], t18)
    print("table18: restricted to the composers with a merged nationality, every count and share equals table13")

    birthyear_tables()
    for p, v in SOURCES_SHA.items():
        check(sha8(p) == v, f"source {p.relative_to(BASE)} changed during the run")
    print("--- one-decimal values for the README key findings (rounded from raw fractions) ---")
    for k, v in findings.items():
        if isinstance(v, float):
            print(k, f"{v:.1f}")
        elif isinstance(v, tuple):
            print(k, " / ".join(f"{x:.1f}" if isinstance(x, float) else str(x) for x in v))
        elif isinstance(v, dict):
            print(k, "; ".join(f"{l} {a:.1f} {b:.1f}" for l, (a, b) in v.items()))
        else:
            print(k, v)


# ---------------- tables 19 to 21 and the two figure files: birth year by region and country (2026-12-07, v38) ----------------
# Author's decision of 2026-12-07: the birth-year results of commits ab6fa72 and 2761b0a are part of results/. The numbers are
# computed again here from the per-composer tables, the saved IMSLP composer pages, the composer master table and match tables
# and the saved Wikidata query, with the functions of the two scripts that wrote them, and every cell is checked against
# their CSV files in out/bias_chapter/; any difference stops the script before anything is written.
BY_REGION_SCRIPT = BASE / "bias_birthyear_region_2026-12-07.py"
BY_COUNTRY_SCRIPT = BASE / "bias_birthyear_country_2026-12-07.py"
BY_REGION = BC / "birthyear_region_2026-12-07.csv"
BY_COUNTRIES = BC / "birthyear_country_2026-12-07_countries.csv"
BY_GROUPS = BC / "birthyear_country_2026-12-07_groups.csv"
BY_COLORS = BC / "birthyear_country_2026-12-07_colors.csv"
BY_SUMMARY = BC / "birthyear_country_2026-12-07_summary.csv"
BY_SHA = {BY_REGION_SCRIPT: "538289ae", BY_COUNTRY_SCRIPT: "53bba0a2", BY_REGION: "7eab061e", BY_COUNTRIES: "310aa8cf",
          BY_GROUPS: "882a73e2", BY_COLORS: "e169a748", BY_SUMMARY: "3b08161e"}
BY_VERSIONS = [("mb", "MB nationality"), ("imslp", "IMSLP nationality category")]
BY_SOURCES = [("imslp_composer_page", "IMSLP composer page"), ("musicbrainz", "MusicBrainz"), ("wikidata", "Wikidata")]
BY_SOURCE_NOTE = {
    "imslp_composer_page": "main birth-year source: field Born Year (or Birth Date) of the IMSLP composer page; exact years, c. years "
                           "and single years with ? are used",
    "musicbrainz": "comparison: MusicBrainz birth year of the usable match",
    "wikidata": "comparison: Wikidata date of birth (P569) of the item with this IMSLP key; a key with more than one different year "
                "counts as without one"}


def _load_script(path: Path, name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def birthyear_tables() -> None:
    import json
    from urllib.parse import unquote
    for p, v in BY_SHA.items():
        check(sha8(p) == v, f"source {p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    with contextlib.redirect_stdout(io.StringIO()):
        cty = _load_script(BY_COUNTRY_SCRIPT, "bias_birthyear_country")
        from bias_wikidata_birthcheck import wd_year
        from bias_wikidata_probe import qid
        from stage1_r3_review import load_reviewed_map
    br = cty.br
    rows_of = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))
    # names: the lists of the two scripts -> the internal names of this script (renamed by write())
    by_name = {n: (PB100 if n == br.PB100 else EN[n]) for n in br.LISTS}
    out_name = {n: LIST_RENAME[by_name[n]] for n in br.LISTS}   # as printed in the CSV files of the two scripts

    # ---- per composer: country labels of both versions, and the three birth years
    with contextlib.redirect_stdout(io.StringIO()):
        people, rmap = cty.load_people(None)
        keys = br.load_keys()
    mb_birth = {r["mb_gid"]: r["mb_birth_year"] for r in rows_of(MASTER)}
    with contextlib.redirect_stdout(io.StringIO()):
        extra = [load_reviewed_map("manual_checked")[0], load_reviewed_pbscr()]
    maestro_map = rows_of(BASE / "out" / "stage1_composer" / "composer_map_maestro.csv")
    pairs = [(g, b) for m in extra for g, b, u in zip(m["mb_gid"], m["mb_birth_year"], m["usable_for_corpus"]) if u == "yes"]
    pairs += [(r["mb_gid"], r["mb_birth_year"]) for r in maestro_map if r["usable_for_corpus"] == "yes"]
    for g, b in pairs:
        check(mb_birth.setdefault(g, b) == b, f"birth-year tables: MB birth year of {g} differs between the master table and a map")
    wd = json.loads(WD_MAIN.read_text(encoding="utf-8"))
    item_p839, item_birth = defaultdict(set), defaultdict(set)
    for bnd in wd["results"]["bindings"]:
        it = qid(bnd["item"]["value"])
        item_p839[it].add(bnd["imslp"]["value"])
        if "dob" in bnd and bnd["dob"]["type"] == "literal":
            y = wd_year(bnd["dob"]["value"])
            if y is not None:
                item_birth[it].add(y)
    key_wd = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            s = unquote(v).replace("_", " ").strip()
            key_wd[s[len("Category:"):] if s.startswith("Category:") else s] |= item_birth[it]
    for n in br.LISTS:
        check(len(people[n]) == len(keys[n]) and all(p["key"] == k["key"] for p, k in zip(people[n], keys[n])),
              f"birth-year tables: {n}: composers out of order")
        for p, k in zip(people[n], keys[n]):
            check(not k["gid"] or k["gid"] in mb_birth, f"birth-year tables: {n}: gid {k['gid']} without an MB record")
            b = mb_birth.get(k["gid"], "") if k["gid"] else ""
            ys = sorted(key_wd.get(k["ikey"], ())) if k["ikey"] else []
            p["years"] = {"imslp_composer_page": p["year"], "musicbrainz": int(b) if b else None,
                          "wikidata": ys[0] if len(ys) == 1 else None}

    G = br.GROUPS
    NB = "no birth year"
    tot = lambda d: sum(d.values(), Fraction(0))
    reg = lambda d, r: sum((v for l, v in d.items() if rmap[l] == r), Fraction(0))
    # counts by country: (list, version, source) -> {group: {country: weight}}
    cnt = {}
    for n in br.LISTS:
        for v, nat in BY_VERSIONS:
            for s, _ in BY_SOURCES:
                g = {gr: defaultdict(Fraction) for gr in G + [NB]}
                for p in people[n]:
                    if p["labels"][nat]:
                        y = p["years"][s]
                        for l, w in p["labels"][nat].items():
                            g[br.birth_group(y) if y is not None else NB][l] += w
                cnt[(n, v, s)] = g
    n_checked = 0

    def same(got, want, what):
        nonlocal n_checked
        check(got == want, f"birth-year tables: {what}: {got} here, {want} in out/bias_chapter/")
        n_checked += len(want) if isinstance(want, list) and not isinstance(want[0], list) else 1

    # ---- table 19, checked against the distribution and coverage rows of birthyear_region_2026-12-07.csv
    old = rows_of(BY_REGION)
    dist = {(r["list"], r["nationality_source"], r["birthyear_source"], r["birth_group"], r["region"]): r for r in old if r["table"] == "distribution"}
    cov = {(r["list"], r["nationality_source"], r["birthyear_source"], r["region"]): r for r in old if r["table"] == "coverage"}
    check(len(dist) == len(br.LISTS) * 2 * 3 * (len(G) + 1) * len(REGIONS), f"birth-year tables: {len(dist)} distribution rows")
    t19 = []
    for n in br.LISTS:
        for v, nat in BY_VERSIONS:
            for s, sname in BY_SOURCES:
                g = cnt[(n, v, s)]
                missing = tot(g[NB])
                for r in REGIONS + ["all regions"]:
                    rt = (lambda gr: tot(g[gr])) if r == "all regions" else (lambda gr, r=r: reg(g[gr], r))
                    with_y = sum((rt(gr) for gr in G), Fraction(0))
                    o = cov[(out_name[n], nat, sname, r)]
                    same([o["composers"], o["row_total"], o["missing_birthyear"]], [num(with_y), num(with_y + rt(NB)), num(rt(NB))],
                         f"coverage {n} {nat} {sname} {r}")
                for gr in G + [NB]:
                    rtot = tot(g[gr])
                    for r in REGIONS:
                        c = reg(g[gr], r)
                        o = dist[(out_name[n], nat, sname, gr, r)]
                        same([o["composers"], o["share_of_row"], o["row_total"], o["missing_birthyear"]],
                             [num(c), pct(c, rtot) if rtot else "", num(rtot), num(missing)], f"distribution {n} {nat} {sname} {gr} {r}")
                        if gr == NB:
                            continue
                        rw = sum((reg(g[x], r) for x in G), Fraction(0))
                        t19.append([by_name[n], v, s, gr, r, num(c), pct(c, rtot) if rtot else "", num(rtot), num(missing),
                                    num(rw + reg(g[NB], r)), num(rw), BY_SOURCE_NOTE[s]])
    write("table19_birthyear_region.csv",
          ["list", "version", "birth_year_source", "birth_year_group", "region", "composers", "share_of_row", "row_total",
           "composers_without_birth_year", "region_composers_with_nationality", "region_composers_with_birth_year", "note"], t19)

    # ---- table 20, checked against birthyear_country_2026-12-07_countries.csv (all rows, in order)
    old_c = rows_of(BY_COUNTRIES)
    t20, mine = [], []
    for n in br.LISTS:
        for v, nat in BY_VERSIONS:
            for gr in G + [NB]:
                d = cnt[(n, v, "imslp_composer_page")][gr]
                rtot = tot(d)
                for l in sorted(d, key=lambda l: (REGIONS.index(rmap[l]), -d[l], l)):
                    mine.append([out_name[n], nat, "IMSLP composer page", gr, rmap[l], l, num(d[l]), pct(d[l], rtot), num(rtot)])
                    t20.append([by_name[n], v, gr, rmap[l], l, num(d[l]), pct(d[l], rtot), num(rtot)])
    same(len(mine), len(old_c), "rows of the country table")
    ccols = ["list", "nationality_source", "birthyear_source", "birth_group", "region", "country", "composers", "share_of_row", "row_total"]
    for a, o in zip(mine, old_c):
        same(a, [o[c] for c in ccols], "country row")
    write("table20_birthyear_country.csv",
          ["list", "version", "birth_year_group", "region", "country", "composers", "share_of_row", "row_total"], t20)

    # ---- table 21: outside Europe (three birth-year sources) and the five regions (IMSLP composer page)
    old_ratio = {(r["list"], r["nationality_source"], r["birthyear_source"]): r for r in old if r["table"] == "ratio"}
    summ = rows_of(BY_SUMMARY)
    old_reg = {(r["list"], r["nationality_source"], r["region"]): r for r in summ if r["table"] == "region_ratio"}
    corpora = br.CORPORA
    t21 = []
    for n in corpora:
        for v, nat in BY_VERSIONS:
            for s, sname in BY_SOURCES:
                g, ref = cnt[(n, v, s)], cnt[(br.REF, v, s)]
                n_all = sum((tot(g[gr]) for gr in G), Fraction(0))
                targets = ["outside Europe"] + (REGIONS[1:] if s == "imslp_composer_page" else [])
                for r in targets:
                    val = (lambda d: tot(d) - reg(d, "Europe")) if r == "outside Europe" else (lambda d, r=r: reg(d, r))
                    o_, e_ = Fraction(0), Fraction(0)
                    for gr in G:
                        if tot(g[gr]):
                            check(tot(ref[gr]) > 0, f"birth-year tables: {n} {v} {s}: group {gr} has composers, the reference none")
                            o_ += val(g[gr])
                            e_ += tot(g[gr]) * val(ref[gr]) / tot(ref[gr])
                    if e_:
                        lo, hi = br.ulm(o_, e_)
                        ratio, cl, ch = half_up(o_ / e_, 2), br.fl2(lo), br.fl2(hi)
                    else:
                        ratio = cl = ch = ""
                    note = "E = 0, ratio not defined" if not e_ else ("E < 5" if e_ < 5 else "")
                    if r == "outside Europe":
                        o = old_ratio[(out_name[n], nat, sname)]
                        same([o["composers"], o["row_total"], o["expected"], o["ratio"], o["ci_low"], o["ci_high"], o["note"]],
                             [num(o_), num(n_all), num(e_), ratio, cl, ch, note], f"outside Europe {n} {nat} {sname}")
                    else:
                        o = old_reg[(out_name[n], nat, r)]
                        same([o["composers"], o["expected"], o["ratio"], o["ci_low"], o["ci_high"], o["note"]],
                             [num(o_), num(e_), ratio, cl, ch, note], f"region {n} {nat} {r}")
                    t21.append([by_name[n], v, s, r, num(n_all), num(o_), num(e_), ratio, cl, ch, note])
    write("table21_birthyear_expected.csv",
          ["corpus", "version", "birth_year_source", "region", "composers_with_nationality_and_birth_year", "observed", "expected",
           "ratio", "ci_low", "ci_high", "note"], t21)

    # ---- figure files: the grouping is made again with the rule of bias_birthyear_country_2026-12-07.py and checked
    colors = rows_of(BY_COLORS)
    sel_nat = cty.SEL_NAT
    def shares(n):
        acc = defaultdict(Fraction)
        for gr in G:
            for l, w in cnt[(n, "imslp", "imslp_composer_page")][gr].items():
                acc[l] += w
        return acc, tot(acc)
    check(sel_nat == "IMSLP nationality category", "birth-year tables: selection source")
    ref_c, ref_t = shares(br.REF)
    sel_corp = [shares(n) for n in cty.SEL_CORPORA]
    selected = {l for l in set(ref_c) | {l for c, _ in sel_corp for l in c}
                if ref_c.get(l, 0) / ref_t >= cty.SEL_REF_SHARE or any(c.get(l, 0) / t >= cty.SEL_CORPUS_SHARE for c, t in sel_corp)}
    items = []
    for r in REGIONS:
        sel = sorted((l for l in selected if rmap[l] == r), key=lambda l: (-ref_c.get(l, Fraction(0)), l))
        items += [(r, l, {l}) for l in sel]
        items.append((r, ("Other " + cty.REGION_SHORT[r]) if sel else cty.REGION_SHORT[r], {l for l in rmap if rmap[l] == r and l not in selected}))
    same([[c["group_label"], c["region"], c["stack_order"]] for c in colors], [[lab, r, str(i)] for i, (r, lab, _) in enumerate(items, 1)],
         "group labels, regions and stacking order of the colour file")
    for c in colors:
        check(re.fullmatch(r"#[0-9A-F]{6}", c["hex"]) is not None, f"birth-year tables: colour {c['hex']}")
    check(len({c["hex"] for c in colors}) == len(colors), "birth-year tables: colours repeat")
    old_g = rows_of(BY_GROUPS)
    fg, mine = [], []
    for n in br.LISTS:
        for v, nat in BY_VERSIONS:
            for gr in G:
                d = cnt[(n, v, "imslp_composer_page")][gr]
                rtot = tot(d)
                exact = Fraction(0)
                for r, lab, mem in items:
                    x = sum((d.get(l, Fraction(0)) for l in mem), Fraction(0))
                    exact += x
                    mine.append([out_name[n], nat, gr, r, lab, num(x), pct(x, rtot) if rtot else "", num(rtot)])
                    fg.append([by_name[n], v, gr, r, lab, num(x), pct(x, rtot) if rtot else "", num(rtot)])
                check(exact == rtot, f"birth-year tables: groups of {n} {v} {gr} do not add up")
    gcols = ["list", "nationality_source", "birth_group", "region", "group_label", "composers", "share_of_row", "row_total"]
    same(len(mine), len(old_g), "rows of the grouped table")
    for a, o in zip(mine, old_g):
        same(a, [o[c] for c in gcols], "grouped row")
    write("fig11_birthyear_country_groups.csv",
          ["list", "version", "birth_year_group", "region", "group_label", "composers", "share_of_row", "row_total"], fg)
    write("fig11_birthyear_country_colors.csv", ["group_label", "region", "hex", "stack_order"],
          [[c["group_label"], c["region"], c["hex"], c["stack_order"]] for c in colors])
    for p, v in BY_SHA.items():
        check(sha8(p) == v, f"source {p.relative_to(BASE)} changed during the run")
    print(f"tables 19 to 21 and the two figure files: {n_checked} values compared with out/bias_chapter/, all equal")


if __name__ == "__main__":
    main()
