"""Independent check of the data change of 2026-11-29 (MAESTRO row Paganini / Liszt credited to Liszt; MAPS prefixes br and bk).

Does not import any pipeline code: only the Python standard library. Recomputes the MAESTRO and MAPS rows of results/ tables 1, 5,
10, 13 and 14 from the person-level files and compares them cell by cell with the tables:
  out/bias_chapter/nationality_merged_persons.csv   one row per list and composer (merged labels, source)
  out/bias_chapter/era_periods_persons.csv           IMSLP period groups per list and composer
  out/stage3_composer_r3/composer_master.csv         MusicBrainz birth years
  validation/region_map.csv                          label to UN M49 region
Table 11 has no MAESTRO or MAPS row and did not change, so no Wilson interval is recomputed.
Prints one line per check and a summary; exit code 1 if any check fails. Writes nothing. Not part of the frozen set.
Run from the project root: python out/checks/check_2026-11-29.py
"""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction

PERSONS = "out/bias_chapter/nationality_merged_persons.csv"
PERIODS = "out/bias_chapter/era_periods_persons.csv"
MASTER = "out/stage3_composer_r3/composer_master.csv"
REGIONS_MAP = "validation/region_map.csv"
NAMES = {"MAESTRO": "MAESTRO", "MAPS（MUS 子集）": "MAPS (MUS subset)"}
REF = "IMSLP 钢琴曲表"
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
PERIOD_GROUPS = ["Renaissance or earlier", "Baroque", "Classical", "Romantic", "Early 20th century", "Modern"]
ERA_REGIONS = ["outside Europe", "Latin America and the Caribbean", "Northern America", "Asia"]
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
fails = []
n_checks = 0


def ok(cond, what):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(what)
        print("FAIL", what)


def pct(a, b):
    return f"{float(a) / float(b) * 100:.2f}"


def num(x):
    x = float(x)
    return f"{x:.2f}" if abs(x - round(x)) > 1e-9 else str(int(round(x)))


def read(path, enc="utf-8-sig"):
    with open(path, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))


def table(name):
    return read(f"results/{name}.csv", "utf-8")


persons = defaultdict(list)
for r in read(PERSONS):
    persons[r["名单"]].append(r)
periods = {(r["list"], r["key"]): [g for g in r["period_groups"].split("; ") if g] for r in read(PERIODS)}
birth = {r["mb_gid"]: r["mb_birth_year"] for r in read(MASTER)}
rmap = {r["label"]: r["region"] for r in read(REGIONS_MAP)}


def weights(r):
    labels = [l for l in r["合并后的标签"].split("; ") if l]
    if r["来源"] == "MB":
        assert labels == [r["MB 国籍原值"]]
        return {labels[0]: Fraction(1)}
    if r["来源"] == "IMSLP":
        return {l: Fraction(1, len(labels)) for l in labels}
    assert r["来源"] == "无" and not labels
    return {}


def region_counts(lst):
    rc, has = Counter(), 0
    for r in persons[lst]:
        w = weights(r)
        has += bool(w)
        for l, v in w.items():
            ok(rmap[l] == rmap[FIG_GROUP.get(l, l)], f"region of {l} differs from its figure group")
            rc[rmap[l]] += v
    return rc, has


# ---- expected composition (the round's stated expectations)
ok(len(persons["MAESTRO"]) == 43 and not any("Paganini" in r["key"] for r in persons["MAESTRO"]), "MAESTRO: 43 composers, no Paganini key")
ok(sum(1 for r in persons["MAESTRO"] if r["MB 国籍原值"] == "Italy") == 2, "MAESTRO: Italy 2")
maps = persons["MAPS（MUS 子集）"]
ok(len(maps) == 24, "MAPS: 24 composers")
ok(sum(1 for r in maps if r["来源"] != "无") == 23, "MAPS: 23 with a merged nationality")
ok(sum(weights(r).get("Germany", 0) for r in maps) == 11, "MAPS: Germany 11")
expect_keys = {"br": "c70d12a2-24fe-4f83-a6e6-57d84f8efb51", "bk: Lichner, Heinrich": "e3877cf0-6855-41cf-85b2-fcbac3780552",
               "bk: Keller, Ferd. (unidentified)": "", "bk: Leonard, Robert": "45888e35-611f-4968-9c6b-b9255b7247da",
               "bk: Heller, Max Paul": "", "bk: Lange, Gustav": "e901439c-78ea-4674-bbe7-462492de9a08"}
got_keys = {r["key"]: r["mb_gid"] for r in maps if r["key"] in expect_keys}
ok(got_keys == expect_keys, "MAPS: keys and MB ids of br and bk")

# ---- table 1
t1 = {r["list"]: r for r in table("table1_coverage")}
for lst, en in NAMES.items():
    ps = persons[lst]
    den, matched = len(ps), sum(1 for r in ps if r["mb_gid"])
    mb, merged = sum(1 for r in ps if r["MB 国籍原值"]), sum(1 for r in ps if r["来源"] != "无")
    row = t1[en]
    ok([row["composers"], row["matched_to_musicbrainz"], row["matched_percent"], row["with_musicbrainz_nationality"],
        row["with_musicbrainz_nationality_percent"], row["with_nationality_musicbrainz_or_imslp_category"],
        row["with_nationality_musicbrainz_or_imslp_category_percent"]]
       == [str(den), str(matched), pct(matched, den), str(mb), pct(mb, den), str(merged), pct(merged, den)], f"table1 {en}")
ok((t1["MAPS (MUS subset)"]["matched_to_musicbrainz"], t1["MAPS (MUS subset)"]["with_musicbrainz_nationality"]) == ("22", "21"), "table1 MAPS 22 and 21")


# ---- table 5
def birth_group(y):
    y = int(y)
    if y < 1600:
        return "before 1600"
    if y >= 2000:
        return "2000 or later"
    lo = 1600 + (y - 1600) // 50 * 50
    return f"{lo}-{lo + 49}"


t5 = defaultdict(dict)
for r in table("table5_birth_years"):
    t5[r["list"]][r["musicbrainz_birth_year"]] = r
for lst, en in NAMES.items():
    ps = persons[lst]
    cnt = Counter()
    for r in ps:
        g = r["mb_gid"]
        cnt["not matched to MusicBrainz" if not g else ("matched, no MusicBrainz birth year" if not birth[g] else birth_group(birth[g]))] += 1
    with_year = sum(v for k, v in cnt.items() if not k.startswith(("matched,", "not matched")))
    ok(set(cnt) <= set(t5[en]), f"table5 {en}: groups")
    for grp, row in t5[en].items():
        n = cnt.get(grp, 0)
        exp = [str(n), str(len(ps)), pct(n, len(ps))]
        exp.append("" if grp.startswith(("matched,", "not matched")) else pct(n, with_year))
        ok([row["composers"], row["denominator"], row["percent"], row["percent_of_composers_with_birth_year"]] == exp, f"table5 {en} {grp}")
ok(t5["MAPS (MUS subset)"]["matched, no MusicBrainz birth year"]["composers"] == "1", "table5 MAPS: Leonard in matched, no MB birth year")
ok(t5["MAPS (MUS subset)"]["not matched to MusicBrainz"]["composers"] == "2", "table5 MAPS: Heller and Keller not matched")

# ---- table 10
rc_ref, has_ref = region_counts(REF)
t10 = {(r["list"], r["region"]): r for r in table("table10_representation")}
for lst, en in NAMES.items():
    rc, has = region_counts(lst)
    for reg in REGIONS + ["outside Europe"]:
        c = has - rc["Europe"] if reg == "outside Europe" else rc[reg]
        i = has_ref - rc_ref["Europe"] if reg == "outside Europe" else rc_ref[reg]
        ratio = f"{float((c / has) / (i / has_ref)):.2f}" if i else ""
        expected = f"{float(Fraction(has) * Fraction(i) / Fraction(has_ref)):.1f}"
        row = t10[(en, reg)]
        ok([row["corpus_percent"], row["imslp_solo_piano_list_percent"], row["ratio"], row["composers"], row["composers_with_nationality"],
            row["expected_if_like_imslp"]] == [pct(c, has), pct(i, has_ref), ratio, num(c), str(has), expected], f"table10 {en} {reg}")


# ---- tables 13 and 14
def era_counts(lst):
    cnt = {pg: Counter() for pg in PERIOD_GROUPS}
    has_nat = no_period = 0
    for r in persons[lst]:
        w = weights(r)
        if not w:
            continue
        has_nat += 1
        groups = periods[(lst, r["key"])]
        if not groups:
            no_period += 1
            continue
        for l, v in w.items():
            for pg in groups:
                cnt[pg][rmap[FIG_GROUP.get(l, l)]] += v / len(groups)
    return cnt, has_nat, no_period


def reg_val(c, reg):
    return sum(c.values()) - c["Europe"] if reg == "outside Europe" else c[reg]


t13 = {(r["list"], r["period"]): r for r in table("table13_era_region")}
for lst, en in NAMES.items():
    cnt, has_nat, no_period = era_counts(lst)
    total = sum(sum(c.values()) for c in cnt.values())
    ok(total == has_nat - no_period, f"table13 {en}: weights add up")
    for pg in PERIOD_GROUPS + ["all periods"]:
        c = sum((cnt[x] for x in PERIOD_GROUPS), Counter()) if pg == "all periods" else cnt[pg]
        n = sum(c.values())
        row = t13[(en, pg)]
        exp = [num(n), pct(n, total) if total else ""]
        got = [row["composers"], row["share_of_list"]]
        for reg in REGIONS:
            slug = reg.lower().replace(" ", "_")
            exp += [num(c[reg]), pct(c[reg], n) if n else ""]
            got += [row[f"{slug}_composers"], row[f"{slug}_share"]]
        exp += [pct(c["Europe"], n) if n else "", pct(n - c["Europe"], n) if n else ""]
        got += [row["europe_share"], row["outside_europe_share"]]
        ok(got == exp, f"table13 {en} {pg}")
ref_cnt, _, _ = era_counts(REF)
ref_total = sum(sum(c.values()) for c in ref_cnt.values())
t14 = {(r["corpus"], r["region"]): r for r in table("table14_era_adjusted")}
for lst, en in NAMES.items():
    cnt, _, _ = era_counts(lst)
    total = sum(sum(c.values()) for c in cnt.values())
    for reg in ERA_REGIONS:
        actual = sum(reg_val(cnt[pg], reg) for pg in PERIOD_GROUPS)
        exp_all = total * sum(reg_val(ref_cnt[pg], reg) for pg in PERIOD_GROUPS) / ref_total
        exp_adj = sum((sum(cnt[pg].values()) * reg_val(ref_cnt[pg], reg) / sum(ref_cnt[pg].values())
                       for pg in PERIOD_GROUPS if sum(cnt[pg].values())), Fraction(0))
        row = t14[(en, reg)]
        exp = [num(total), num(actual), f"{float(exp_all):.1f}", f"{float(exp_adj):.1f}",
               f"{float(actual / exp_all):.2f}" if exp_all >= 5 else "", f"{float(actual / exp_adj):.2f}" if exp_adj >= 5 else ""]
        got = [row["composers_with_nationality_and_period"], row["actual"], row["expected_overall"], row["expected_era_adjusted"],
               row["ratio_overall"], row["ratio_era_adjusted"]]
        ok(got == exp, f"table14 {en} {reg}")
        if reg == "outside Europe":
            print(f"{en}: outside Europe actual {num(actual)}, expected overall {float(exp_all):.2f}, era-adjusted {float(exp_adj):.2f}")
rc, has = region_counts("MAPS（MUS 子集）")
print(f"MAPS table10 outside Europe expected (IMSLP share): {float(Fraction(has) * (has_ref - rc_ref['Europe']) / has_ref):.2f}")
print(f"checks: {n_checks}, failed: {len(fails)}")
sys.exit(1 if fails else 0)
