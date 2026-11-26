"""Write the English results tables in results/ (purpose A: conference presentation and thesis corpus chapter).

Read-only: copies numbers from existing reports and tables, and checks every copied number against its source;
stops on any mismatch. No new analysis, no network, no database. Writes only results/table1..7 CSV files.

Sources (all in this repository):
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
Percentages are rounded directly from the raw fractions to two decimals, as in the reports.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "results"
BC = BASE / "out" / "bias_chapter"
NM = BC / "nationality_merged.md"
PERSONS = BC / "nationality_merged_persons.csv"
NC = BC / "new_corpora.md"
S2 = BC / "new_corpora_step2.md"
ERA = BC / "era_comparison.md"
N22 = BC / "imslp_nationality_2022.md"
PD = BC / "imslp_page_dates.md"
NCR3 = BC / "nationality_comparison_r3.md"
FULL = BC / "imslp_nationality_full.md"
EN_CLASS = BASE / "validation" / "en" / "manual_checked_vs_mb_review_r3.csv"
SOURCES_SHA = {NM: "eb7502e3", PERSONS: "3b50fc19", NC: "5465ee2b", S2: "2d4ef46a", ERA: "81199dc0",
               N22: "deb35b66", PD: "6d809fc4", NCR3: "00b345ac", EN_CLASS: "0d64463f",
               FULL: "fb65ef95"}
CATMAP = BASE / "validation" / "imslp_category_map.csv"
REGIONMAP = BASE / "validation" / "region_map.csv"
LIST100 = BASE / "raw" / "pbscr" / "100_class_list.txt"
SOURCES_SHA.update({CATMAP: "76201c4a", REGIONMAP: "db5bf4e1", LIST100: "600c61ff"})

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
    """Percent with two decimals, rounded from the raw fraction (same formula as the reports)."""
    return f"{float(a) / float(b) * 100:.2f}"


def num(x) -> str:
    x = float(x)
    return f"{x:.2f}" if abs(x - round(x)) > 1e-9 else str(int(round(x)))


def num_report(x) -> str:
    """Number as printed in the reports (thousands separator)."""
    x = float(x)
    return f"{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"{int(round(x)):,}"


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


def write(name: str, header: list[str], rows: list[list]) -> None:
    for r in rows:
        check(len(r) == len(header), f"{name}: row length")
        check(not any("—" in str(c) for c in r), f"{name}: em dash")
    with open(OUT_DIR / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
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
    for i, name in enumerate(LISTS7):
        den, mb, merged = int(cell(summ[name][1])[0]), int(cell(summ[name][2])[0]), cell(summ[name][5])
        check(int(cell(cov["分母"][i])[0]) == den, f"table1 {name}: denominator differs between reports")
        mt = re.match(r"([\d,]+)(?:/([\d,]+))?（([\d.]+)%）|([\d,]+)（报告没写百分比）", cov["MB 配上率"][i])
        check(bool(mt), f"table1 {name}: cannot read matched cell {cov['MB 配上率'][i]!r}")
        matched = int((mt.group(1) or mt.group(4)).replace(",", ""))
        if mt.group(3):
            check(pct(matched, den) == mt.group(3), f"table1 {name}: matched percent")
        n_mb, p_mb = cell(cov["MB 国籍覆盖率"][i])
        check(int(n_mb) == mb and pct(mb, den) == p_mb, f"table1 {name}: MB nationality differs from new_corpora.md")
        check(pct(int(merged[0]), den) == merged[1], f"table1 {name}: merged percent")
        note = {"SMD": "matched = suggested MusicBrainz composers, checked by Claude (in chat) and confirmed by the user on 2026-11-25",
                "MAPS（MUS 子集）": "matched = suggested MusicBrainz composers, checked by Claude (in chat)"}.get(name, "")
        if name == "MAPS（MUS 子集）":
            note += "; 8 pieces of unknown origin (prefixes bk, br) not counted"
        t1.append([EN[name], den, matched, pct(matched, den), mb, pct(mb, den), int(merged[0]), merged[1], note])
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
            check(num_report(total[row[0]]) == row[3] and pct(total[row[0]], has_nat) + "%" == row[5], f"table2 {name} {row[0]}: merged value differs from the report")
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
                check(pct(gt[r[0]], has_nat) + "%" == r[1] and pct(gm.get(r[0], 0), g1) + "%" == r[2], f"table2 {name} {r[0]}: grouped share differs from the report")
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
            check(pct(int(m), n) == p, f"table3 {name} {r[0]}: percent")
            t3.append([EN[name], groups[r[0]], n, int(m), p])
            findings[f"t3 {name} {groups[r[0]]}"] = int(m) / n * 100
    check(t3[4][2] == 10485 and t3[4][3] == 3066 and t3[9][2] == 27386 and t3[9][3] == 8112, "table3: totals differ from table1")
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
        check(pct(Fraction(w_), den) == p, f"table4 {name}: Brazilian share")
        t4.append(["share of Brazilian people", EN[name], num(Fraction(w_)), den, p, int(cell(b_count[name])[0]),
                   "Brazilian people weighted 1/n among composers with at least one IMSLP nationality category; count = composers with the category"])
        findings[f"t4 share {name}"] = float(Fraction(w_)) / den * 100
    ov = {r[0].strip("\u3000 "): r[1] for r in table(n22, "## 4. 只对 Brazilian people（IMSLP 国籍分类）：名单之间的重叠（逐字对 key）")}
    sel_n, sel_p = cell(ov["其中在GiantMIDI 作者作曲家表里的（按上一轮的对上办法得到的 key）"])
    b22 = int(cell(ov["GiantMIDI 作者候选表（2022）里带 Brazilian people 的"])[0])
    check(b22 == int(cell(b_count["GiantMIDI 作者候选表（2022）"])[0]) and pct(int(sel_n), b22) == sel_p, "table4: selection of Brazilian people")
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
    check(pct(int(notin), b26) == notin_p and b26 - int(notin) == 188, "table4: Brazilian people not in the 2022 list")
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
            check(pct(int(n), dens[name]) == p, f"table5 {name} {r[0]}: percent")
            t5.append([EN[name], grp_en.get(r[0], r[0]), int(n), dens[name], p])
            s += int(n)
        check(s == dens[name], f"table5 {name}: groups do not add up")
    findings["t5 MAESTRO after 1900"] = [r for r in t5 if r[0] == "MAESTRO" and r[1] in ("1900-1949", "1950-1999", "2000 or later")]
    for name, rows, den in (("SMD", table(nc, "### F.1 "), 11), ("MAPS（MUS 子集）", table(s2, "### C.5 MB 出生年，50 年一组"), 18),
                            ("PBSCR 元数据全集", table(nc, "### F.3 "), 3726)):
        got = {r[0]: cell(r[1])[0] for r in rows}
        pcs = {r[0]: r[2].rstrip("%") for r in rows}
        check(set(got) <= set(groups5) | {"MB 没有出生年", "没配 MB"}, f"table5 {name}: unknown group")
        for g in groups5:
            g_src = {"配上了但 MB 没有出生年": "MB 没有出生年", "没配上 MB": "没配 MB"}.get(g, g)
            if g_src in got:
                check(pct(int(got[g_src]), den) == pcs[g_src], f"table5 {name} {g}: percent")
                t5.append([EN[name], grp_en.get(g, g), int(got[g_src]), den, pcs[g_src]])
            else:
                t5.append([EN[name], grp_en.get(g, g), "", den, ""])
        check(sum(int(v) for v in got.values()) == den, f"table5 {name}: groups do not add up")
    # percent of composers with a MusicBrainz birth year (user 2026-11-25); the two rows without a birth year stay empty
    # PBSCR 100-composer list (2026-11-25): column "100 位" of new_corpora_step2.md section E.2c
    e2c = {r[0]: r[2] for r in table(s2, "### E.2c MB 出生年，50 年一组，三层并排")}
    s = 0
    for g in groups5:
        g_src = {"配上了但 MB 没有出生年": "MB 没有出生年", "没配上 MB": "没配 MB"}.get(g, g)
        if g_src in e2c:
            n, p = cell(e2c[g_src])
            check(pct(int(n), 100) == p, f"table5 {PB100} {g}: percent")
            t5.append([PB100, grp_en.get(g, g), int(n), 100, p])
            s += int(n)
        else:
            t5.append([PB100, grp_en.get(g, g), "", 100, ""])
    check(s == 100 and set(e2c) <= set(groups5) | {"MB 没有出生年", "没配 MB"}, f"table5 {PB100}: groups")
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
        check(with_year[EN[name]] == int(cell(by_year_cov[i].split("（")[0])[0]), f"table5 {name}: birth-year denominator differs from new_corpora.md")
    sec2 = {(EN[name], grp_en.get(r[0], r[0])): cell(r[i + 1]) for i, name in enumerate(era_lists) for r in era2[:-1]}
    for r in t5:
        if r[1] in no_year or r[2] == "":
            r.append("")
        else:
            p = pct(r[2], with_year[r[0]])
            if (r[0], r[1]) in sec2:
                check(sec2[(r[0], r[1])] == (str(r[2]), p), f"table5 {r[0]} {r[1]}: differs from era_comparison.md section 2")
            r.append(p)
    imslp19 = sum(r[2] for r in t5 if r[0] == EN["IMSLP 钢琴曲表"] and r[1] in ("1800-1849", "1850-1899"))
    maestro19 = sum(r[2] for r in t5 if r[0] == "MAESTRO" and r[1] in ("1800-1849", "1850-1899"))
    check((imslp19, with_year[EN["IMSLP 钢琴曲表"]], maestro19, with_year["MAESTRO"]) == (2239, 2900, 28, 44), "table5: 19th-century check")
    write("table5_birth_years.csv", ["list", "musicbrainz_birth_year", "composers", "denominator", "percent", "percent_of_composers_with_birth_year"], t5)

    # ---------------- table 6: PBSCR 100-composer list ----------------
    t6 = []
    for r in table(s2, "### E.2e "):
        full, sel, rate = int(cell(r[1])[0]), int(cell(r[2])[0]), r[3].rstrip("%")
        check(full >= 10 and pct(sel, full) == rate, f"table6 {r[0]}: rate")
        t6.append([r[0], full, sel, rate])
        findings[f"t6 {r[0]}"] = (sel, full, sel / full * 100)
    m = re.search(r"全部：100/3,726（([\d.]+)%）；有国籍分类的：100/3,114（([\d.]+)%）。", s2)
    check(bool(m) and pct(100, 3726) == m.group(1) and pct(100, 3114) == m.group(2), "table6: totals line")
    t6.append(["all composers", 3726, 100, m.group(1)])
    t6.append(["composers with at least one IMSLP nationality category", 3114, 100, m.group(2)])
    findings["t6 all"] = 100 / 3726 * 100
    write("table6_pbscr_selection.csv", ["imslp_nationality_category", "composers_in_full_metadata", "composers_in_100_composer_list", "selection_percent"], t6)

    # ---------------- table 7: GiantMIDI-Piano composer list errors ----------------
    with open(EN_CLASS, encoding="utf-8-sig", newline="") as f:
        cls = list(csv.DictReader(f))
    check(len(cls) == 130, "table7: classification rows")
    rep = {r[0]: r[2] for r in table(ncr3, "### 6.1 按 category 计数")}
    zh = {"error": "错误", "emigration or birthplace": "移民或出生地", "historical territory": "历史疆域",
          "possibly a different person": "可能不是同一个人", "uncertain": "存疑"}
    cat_n = Counter(r["category"] for r in cls)
    err_conf = Counter(r["confidence"] for r in cls if r["category"] == "error")
    check(set(cat_n) == set(zh), "table7: categories")
    t7 = []
    for en_c, zh_c in zh.items():
        check(str(cat_n[en_c]) == rep[zh_c], f"table7 {en_c}: count differs from nationality_comparison_r3.md 6.1")
        t7.append(["count", en_c, "", "", "", "", cat_n[en_c], 130, pct(cat_n[en_c], 130), ""])
        if en_c == "error":
            for c_en, c_zh in (("high", "高"), ("medium", "中")):
                check(str(err_conf[c_en]) == rep[f"其中 confidence {c_zh}"], f"table7 error {c_en}")
                t7.append(["count", "error", c_en, "", "", "", err_conf[c_en], 130, pct(err_conf[c_en], 130), ""])
    order = {"high": 0, "medium": 1}
    errs = sorted((r for r in cls if r["category"] == "error"), key=lambda r: (order[r["confidence"]], r["composer_name"]))
    check(len(errs) == 16, "table7: error rows")
    for r in errs:
        t7.append(["error row", "error", r["confidence"], r["composer_name"], r["manual_nationality"], r["mb_nationality_approx"], "", "", "", r["note"]])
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
    e2a = {r[0]: r[2] for r in table(s2, "### E.2a MB 国籍（nationality_approx），三层并排")}
    ps = people[PB100]
    matched = sum(1 for r in ps if r["mb_gid"])
    mb_has = sum(1 for r in ps if r["MB 国籍原值"])
    merged_has = region_counts[(PB100, "merged")][1]
    ger = sum(1 for r in ps if r["MB 国籍原值"] == "Germany")
    check(pct(ger, 100) + "%" == cell(e2a["Germany"])[1] + "%" and str(ger) == cell(e2a["Germany"])[0], "table9: Germany differs from new_corpora_step2.md E.2a")
    check(pct(100 - matched, 100) == cell(e2a["没配 MB"])[1] and 100 - matched == int(cell(e2a["没配 MB"])[0]), "table9: unmatched differs from E.2a")
    check(mb_has == 100 - int(cell(e2a["没配 MB"])[0]) - int(cell(e2a["MB 没有国籍"])[0]), "table9: MB nationality differs from E.2a")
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
    t10 = []
    for name in CORPORA:
        rc, has, _ = region_counts[(name, "merged")]
        for reg in REGIONS + ["outside Europe"]:
            c = has - rc["Europe"] if reg == "outside Europe" else rc[reg]
            i = has_ref - rc_ref["Europe"] if reg == "outside Europe" else rc_ref[reg]
            ratio = f"{float((c / has) / (i / has_ref)):.2f}" if i else ""
            t10.append([EN[name], reg, pct(c, has), pct(i, has_ref), ratio, num(c), has])
    write("table10_representation.csv", ["list", "region", "corpus_percent", "imslp_solo_piano_list_percent", "ratio",
                                         "composers", "composers_with_nationality"], t10)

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


if __name__ == "__main__":
    main()
