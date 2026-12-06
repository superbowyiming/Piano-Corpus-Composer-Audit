"""Nationality by source, read-only analysis (Purpose A, 2026-12-01).

MusicBrainz nationality and IMSLP nationality categories are two different databases. This script recomputes the
regional measures of results tables 10, 13 and 14 three times: with the MusicBrainz nationality only (version MB), with
the IMSLP nationality categories only (version IMSLP; n categories count 1/n each, mapped to labels with
validation/imslp_category_map.csv), and with the merged nationality used in results/ (version merged: MusicBrainz where
present, otherwise IMSLP categories). In each version the reference is the IMSLP solo piano list restricted to the composers
who have a nationality in that version. Eras come from the IMSLP period categories (out/bias_chapter/era_periods_persons.csv);
a composer with n labels and m period groups counts 1/(n x m). No ratio where the expected count is below 5.

It imports no pipeline code. It reads out/bias_chapter/nationality_merged_persons.csv, out/bias_chapter/era_periods_persons.csv,
validation/imslp_category_map.csv, validation/region_map.csv, raw/pbscr/100_class_list.txt and, for the check of the merged
version, results/table10_representation.csv and results/table14_era_adjusted.csv. It writes only
out/checks/nationality_by_source_2026-12-01.md.

2026-12-02 (v16): the rows of the results tables are looked up by the list names of v14 and v15, taken from LIST_RENAME in
make_results_tables.py (read with ast, nothing is imported). The report keeps the internal names, because make_results_tables.py
reads the report by those names and checks its fingerprint.

Usage (from the project root): python out/checks/nationality_by_source_2026-12-01.py"""
import ast
import csv
from collections import Counter
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote

PERSONS = Path("out/bias_chapter/nationality_merged_persons.csv")
PERIODS = Path("out/bias_chapter/era_periods_persons.csv")
CATMAP = Path("validation/imslp_category_map.csv")
REGIONMAP = Path("validation/region_map.csv")
LIST100 = Path("raw/pbscr/100_class_list.txt")
OUT = Path("out/checks/nationality_by_source_2026-12-01.md")
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
PERIOD_GROUPS = ["Renaissance or earlier", "Baroque", "Classical", "Romantic", "Early 20th century", "Modern"]
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
REF = "IMSLP 钢琴曲表"
PB100 = "PBSCR 100-composer list"
LISTS = [REF, "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "PBSCR 元数据全集", PB100, "MAESTRO", "SMD", "MAPS（MUS 子集）"]
CORPORA = ["GiantMIDI 作者作曲家表", PB100, "MAESTRO", "SMD", "MAPS（MUS 子集）"]
EN = {REF: "IMSLP solo piano list", "GiantMIDI 候选表（2026 年复现）": "GiantMIDI candidate list (2026 re-run)",
      "GiantMIDI 作者作曲家表": "GiantMIDI-Piano composer list", "PBSCR 元数据全集": "PBSCR (full metadata)", PB100: PB100,
      "MAESTRO": "MAESTRO", "SMD": "SMD", "MAPS（MUS 子集）": "MAPS (MUS subset)"}
VERSIONS = ["MB", "IMSLP", "merged"]
LIST_RENAME = next(ast.literal_eval(n.value) for n in ast.parse(Path("make_results_tables.py").read_text(encoding="utf-8")).body
                   if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LIST_RENAME")


def normalize_p839(v):
    s = unquote(v).replace("_", " ").strip()
    return s[len("Category:"):] if s.startswith("Category:") else s


def load():
    cmap = {r["imslp_category"]: r["merged_label"] for r in csv.DictReader(open(CATMAP, encoding="utf-8-sig", newline=""))}
    rmap = {r["label"]: r["region"] for r in csv.DictReader(open(REGIONMAP, encoding="utf-8-sig", newline=""))}
    people = {}
    for r in csv.DictReader(open(PERSONS, encoding="utf-8-sig", newline="")):
        people.setdefault(r["名单"], []).append(r)
    keys100 = [normalize_p839(l) for l in LIST100.read_text(encoding="utf-8").splitlines() if l.strip()]
    pb = {r["key"]: r for r in people["PBSCR 元数据全集"]}
    assert len(keys100) == 100 and set(keys100) <= set(pb)
    people[PB100] = [pb[k] for k in keys100]
    per = {}
    for r in csv.DictReader(open(PERIODS, encoding="utf-8-sig", newline="")):
        per[(r["list"], r["key"])] = [g for g in r["period_groups"].split("; ") if g]
    return cmap, rmap, people, per


def weights(r, version, cmap):
    if version == "MB":
        return {r["MB 国籍原值"]: Fraction(1)} if r["MB 国籍原值"] else {}
    if version == "IMSLP":
        cats = r["IMSLP 原标签"].split("; ") if r["IMSLP 原标签"] else []
        labels = sorted({cmap[c] for c in cats if cmap[c]})
        return {l: Fraction(1, len(labels)) for l in labels}
    labels = r["合并后的标签"].split("; ") if r["合并后的标签"] else []
    if r["来源"] == "MB":
        return {labels[0]: Fraction(1)}
    return {l: Fraction(1, len(labels)) for l in labels}


def measures(people, per, cmap, rmap, version):
    out = {}
    for name in LISTS:
        src = "PBSCR 元数据全集" if name == PB100 else name
        rc, has = Counter(), 0
        cnt = {pg: Counter() for pg in PERIOD_GROUPS}
        for r in people[name]:
            w = weights(r, version, cmap)
            if not w:
                continue
            has += 1
            for l, v in w.items():
                rc[rmap[FIG_GROUP.get(l, l)]] += v
            groups = per[(src, r["key"])]
            for l, v in w.items():
                for pg in groups:
                    cnt[pg][rmap[FIG_GROUP.get(l, l)]] += v / len(groups)
        out[name] = {"has": has, "rc": rc, "era": cnt}
    return out


def outside(c):
    return sum(c.values()) - c["Europe"]


def ratios(m, name):
    ref, cor = m[REF], m[name]
    total = sum(sum(c.values()) for c in cor["era"].values())
    ref_total = sum(sum(c.values()) for c in ref["era"].values())
    actual = sum(outside(cor["era"][pg]) for pg in PERIOD_GROUPS)
    exp_all = total * sum(outside(ref["era"][pg]) for pg in PERIOD_GROUPS) / ref_total if ref_total else Fraction(0)
    exp_adj = Fraction(0)
    for pg in PERIOD_GROUPS:
        n_pg, ref_pg = sum(cor["era"][pg].values()), sum(ref["era"][pg].values())
        if n_pg:
            if not ref_pg:
                return actual, exp_all, None, total
            exp_adj += n_pg * outside(ref["era"][pg]) / ref_pg
    return actual, exp_all, exp_adj, total


def fmt_ratio(a, e):
    if e is None:
        return "n/a (a period without reference composers)"
    return f"{float(a / e):.2f}" if e >= 5 else f"too few (expected {float(e):.1f})"


def pct(x, d):
    return f"{float(Fraction(x) / d * 100):.2f}%" if d else ""


def main():
    cmap, rmap, people, per = load()
    M = {v: measures(people, per, cmap, rmap, v) for v in VERSIONS}
    # check: the merged version reproduces table 10 (Europe share, ratio) and table 14 (outside Europe ratios)
    t10 = {(r["list"], r["region"]): r for r in csv.DictReader(open("results/table10_representation.csv", encoding="utf-8", newline=""))}
    t14 = {(r["corpus"], r["region"]): r for r in csv.DictReader(open("results/table14_era_adjusted.csv", encoding="utf-8", newline=""))}
    checks = []
    m = M["merged"]
    for name in CORPORA:
        r10 = t10[(LIST_RENAME[EN[name]], "Europe")]
        mine = pct(m[name]["rc"]["Europe"], m[name]["has"]).rstrip("%")
        checks.append((EN[name], "table10 Europe share", r10["corpus_percent"], mine))
        a, e_all, e_adj, total = ratios(m, name)
        r14 = t14[(LIST_RENAME[EN[name]], "outside Europe")]
        checks.append((EN[name], "table14 ratio_overall", r14["ratio_overall"], f"{float(a / e_all):.2f}" if e_all >= 5 else ""))
        checks.append((EN[name], "table14 ratio_era_adjusted", r14["ratio_era_adjusted"], f"{float(a / e_adj):.2f}" if e_adj and e_adj >= 5 else ""))
        checks.append((EN[name], "table14 actual", r14["actual"], f"{float(a):g}" if a.denominator == 1 else f"{float(a):.2f}"))
    L = ["# Nationality by source: MusicBrainz, IMSLP categories and the merged version (2026-12-01)", "",
         "Purpose A. Read-only analysis, written by `out/checks/nationality_by_source_2026-12-01.py`; nothing in results/ was changed. "
         "Data: after the reversal of the Wesly rejects (2026-11-30).", "",
         "Versions: **MB** = MusicBrainz nationality only (nationality_approx). **IMSLP** = IMSLP nationality categories only, mapped with "
         "validation/imslp_category_map.csv, n categories 1/n each (categories that map to no nationality are left out). **merged** = the "
         "version of results/ (MusicBrainz where present, otherwise IMSLP categories). In each version the reference is the IMSLP solo "
         "piano list restricted to its composers with a nationality in that version. Regions: UN M49 through validation/region_map.csv.", "",
         "## 0. Where the merged version comes from", "",
         "- Introduced in commit 949715c (2026-11-25 01:27 +13:00, the round of 2026-11-24): `bias_nationality_merged.py`, "
         "`out/bias_chapter/nationality_merged.md`, `validation/imslp_category_map.csv` (commit message: '用途 A：MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布').",
         "- CLAUDE.md, section 0, line 159 (subsection 'MB 国籍为主、IMSLP 国籍分类补充的合并国籍分布（2026-11-24）'): "
         "'用户 2026-11-24 的决定（取代 2026-11-23 \"IMSLP 国籍分类不和 MB 国籍合并、'至少一个来源有'只作覆盖率\"的决定）：有 MB 国籍（nationality_approx）的用 MB；"
         "MB 没有的用对照后的 IMSLP 国籍分类；两边都有而不一致的一律用 MB，不逐个判断。'",
         "- The rule of 2026-11-23 is recorded in CLAUDE.md lines 79, 88, 98, 106 ('不和 MB 国籍合并') and line 140, decision (2); each of "
         "these lines carries the note that it was superseded on 2026-11-24 by the decision above.",
         "- The merged nationality is used in results tables 1 (column with_nationality_musicbrainz_or_imslp_category), 2 (merged columns), "
         "8 (rows with nationality_source merged), 9 (merged columns), 10, 13 and 14; in figures 1, 2, 3, 4 and 10; in README.md (Key findings, "
         "the table of regions and outside-Europe ratios, lines 18 to 27), docs/METHODS.md (section 8, results of tables 10, 13 and 14, lines 540 "
         "to 551) and docs/supervisor_summary_2026-12-02.md (section 3, items 1 to 3; section 4); results/README.md describes tables 8 to 10, 13 and 14.",
         "- Per-composer columns. `nationality_merged_persons.csv`: 名单 (list), key, mb_gid, MB 国籍原值 (MusicBrainz nationality), IMSLP 原标签 "
         "(IMSLP categories as found), 合并后的标签 (merged labels), 来源 (source: MB, IMSLP or none), 每个标签的权重 (weight of each label). "
         "`era_periods_persons.csv`: list, key, mb_gid, imslp_key, imslp_key_from, period_categories, period_groups. The MusicBrainz value, the "
         "raw IMSLP categories, the merged result and its source are separate columns; the IMSLP categories mapped to countries are not stored "
         "for composers whose merged value comes from MusicBrainz (this script maps them with validation/imslp_category_map.csv).", "",
         "## 1. Source of the merged nationality, by list", "",
         "| List | Composers | With a merged nationality | From MusicBrainz | From IMSLP categories | Both sources | Both: same region | Both: different region |",
         "|---|---|---|---|---|---|---|---|"]
    for name in LISTS:
        ps = people[name]
        merged_has = sum(1 for r in ps if weights(r, "merged", cmap))
        from_mb = sum(1 for r in ps if r["来源"] == "MB")
        from_im = sum(1 for r in ps if r["来源"] == "IMSLP" and weights(r, "merged", cmap))
        both = same = diff = 0
        for r in ps:
            wm, wi = weights(r, "MB", cmap), weights(r, "IMSLP", cmap)
            if wm and wi:
                both += 1
                reg_mb = rmap[FIG_GROUP.get(next(iter(wm)), next(iter(wm)))]
                regs_im = {rmap[FIG_GROUP.get(l, l)] for l in wi}
                if regs_im == {reg_mb}:
                    same += 1
                else:
                    diff += 1
        L.append(f"| {EN[name]} | {len(ps):,} | {merged_has:,} | {from_mb:,} | {from_im:,} | {both:,} | {same:,} | {diff:,} |")
    L += ["", "'Both sources': a MusicBrainz nationality and at least one IMSLP category that maps to a nationality. 'Same region': every "
          "IMSLP label is in the region of the MusicBrainz nationality.", "",
          "## 2. Composers with a nationality and the share in Europe", "",
          "| List | MB: with nationality | MB: Europe | IMSLP: with nationality | IMSLP: Europe | merged: with nationality | merged: Europe |",
          "|---|---|---|---|---|---|---|"]
    for name in LISTS:
        row = [EN[name]]
        for v in VERSIONS:
            x = M[v][name]
            row += [f"{x['has']:,}", pct(x["rc"]["Europe"], x["has"])]
        L.append("| " + " | ".join(row) + " |")
    L += ["", "## 3. Outside Europe: ratio of actual to expected (table 14 method)", "",
          "Composers with a nationality and an IMSLP period category; expected = their number times the reference's share outside Europe "
          "(overall), or the same period by period, added up (era-adjusted). No ratio where the expected count is below 5.", "",
          "| Corpus | Version | Composers with a period | Outside Europe | Expected overall | Ratio overall | Expected era-adjusted | Ratio era-adjusted |",
          "|---|---|---|---|---|---|---|---|"]
    for name in CORPORA:
        for v in VERSIONS:
            a, e_all, e_adj, total = ratios(M[v], name)
            L.append(f"| {EN[name]} | {v} | {float(total):g} | {float(a):.2f} | {float(e_all):.1f} | {fmt_ratio(a, e_all)} | "
                     f"{'' if e_adj is None else f'{float(e_adj):.1f}'} | {fmt_ratio(a, e_adj)} |")
    L += ["", "## 4. Romantic period: share outside Europe (table 13 method)", "", "| List | MB | IMSLP | merged |", "|---|---|---|---|"]
    for name in LISTS:
        row = [EN[name]]
        for v in VERSIONS:
            c = M[v][name]["era"]["Romantic"]
            n = sum(c.values())
            row.append(f"{pct(outside(c), n)} of {float(n):.2f}" if n else "")
        L.append("| " + " | ".join(row) + " |")
    L += ["", "## 6. Reading", "",
          "- In all three versions every corpus has a larger share in Europe than the IMSLP list, and the outside-Europe ratios with an "
          "expected count of 5 or more are below 1, overall and era-adjusted.",
          "- The reference differs most between the versions: the IMSLP list has 78.21% in Europe with MusicBrainz only, 66.00% with IMSLP "
          "categories only and 65.75% merged, because MusicBrainz nationalities cover mainly the composers matched to MusicBrainz (2,831 of "
          "10,485), whereas IMSLP categories cover 8,292 and include many Latin American composers (table 4).",
          "- So the ratios for the GiantMIDI-Piano composer list are closer to 1 with MusicBrainz only (0.76 overall, 0.87 era-adjusted) than "
          "with IMSLP categories only (0.61, 0.69) or merged (0.61, 0.69). For the PBSCR 100-composer list and MAESTRO the ratios stay far below "
          "1 in every version (0.09 to 0.24). SMD and MAPS have too few expected composers in most versions.",
          "- Romantic period, share outside Europe in the IMSLP list: 14.76% (MB), 23.64% (IMSLP), 23.93% (merged); the corpora are lower in "
          "each version.", ""]
    L += ["", "## 5. Check: the merged version against results/", "", "| Corpus | Measure | results/ | This script | Same |", "|---|---|---|---|---|"]
    for c, what, a, b in checks:
        L.append(f"| {c} | {what} | {a} | {b} | {'yes' if str(a) == str(b) else 'NO'} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("checks:", sum(str(a) == str(b) for *_, a, b in checks), "of", len(checks))
    for c, what, a, b in checks:
        if str(a) != str(b):
            print("DIFF", c, what, a, b)


if __name__ == "__main__":
    main()
