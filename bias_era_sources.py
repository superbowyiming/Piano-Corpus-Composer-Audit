"""Purpose A: coverage of the possible birth-year and era sources by world region (2026-11-27), before any era x region table.

Read only, no network. Writes only out/bias_chapter/era_sources_coverage.md (--out writes elsewhere for a test).

Scope: for each of eight lists, the composers with a merged nationality (out/bias_chapter/nationality_merged_persons.csv,
frozen), counted by M49 region with the 1/n weights of the merged nationality (the nine kept regions first merged into their
countries, then validation/region_map.csv), as in results/table10_representation.csv.

Year sources:
  (a) MusicBrainz birth year of the usable match (frozen composer master; for composers not in it, the reviewed match table of
      the list: GiantMIDI-Piano composer list r3 map, PBSCR map; MAESTRO map).
  (b) IMSLP period categories (saved crawl out/bias_chapter/imslp_period_probe/responses.json, 8 categories under
      Category:People by time period), joined to the key the same way as the IMSLP nationality categories in
      bias_nationality_merged.py: letter-for-letter key for the IMSLP list, the GiantMIDI re-run and PBSCR; for the GiantMIDI-Piano
      composer list its split key, or, if that is not an IMSLP member, the single IMSLP category link of its MB composer
      (read-only query of the local MB database).
  (c) the list's own earliest work year (stage 1 first_year): IMSLP list (raw Year column) and PBSCR (map column, PBSCR work fields).
  (d) the list's own birth year (bias_era_comparison.parse_birth: "unknown" and empty are none, "A or B" is A): GiantMIDI re-run and
      GiantMIDI-Piano composer list.
  (e) Wikidata birth year (P569 dates, saved response out/bias_chapter/wikidata_probe/main.json), item linked by P839 equal to the
      IMSLP key letter for letter (same IMSLP key as in (b)).
  (f) any of (a) to (e).
MAESTRO, SMD and MAPS: only (a).
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote

import numpy as np
import pandas as pd
import psycopg2

with contextlib.redirect_stdout(io.StringIO()):
    import bias_imslp_nationality_full as full
    import bias_imslp_nationality_probe as nprobe
from bias_era_comparison import GROUPS, group, parse_birth
from bias_wikidata_birthcheck import wd_year
from bias_wikidata_probe import RAW_DIR as WD_DIR, normalize_p839, qid
from half_up import half_up
from stage1_composer_alignment import DB_CONFIG, first_year
from stage1_composer_alignment_pbscr import load_reviewed_pbscr
from stage1_r3_review import load_reviewed_map

BASE = Path(__file__).resolve().parent
OUT = BASE / "out" / "bias_chapter" / "era_sources_coverage.md"
PERSONS = BASE / "out" / "bias_chapter" / "nationality_merged_persons.csv"
REGIONMAP = BASE / "validation" / "region_map.csv"
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
MAESTRO_MAP = BASE / "out" / "stage1_composer" / "composer_map_maestro.csv"
LIST100 = BASE / "raw" / "pbscr" / "100_class_list.txt"
RAW_IMSLP = BASE / "raw" / "imslp_piano_solo.csv"
RAW_REPRO = BASE / "raw" / "full_music_pieces.tsv"
RAW_MANUAL = BASE / "raw" / "composers_manually_checked.csv"
TABLE8 = BASE / "results" / "table8_regions.csv"
FROZEN_DIR = BASE / "archive" / "frozen_2026-11-27"
# 2026-11-29 data change (MAESTRO Paganini / Liszt credited to Liszt; MAPS br and bk added): b06ba8c3 and acaf0568 before
SHA = {PERSONS: "3af7e094", REGIONMAP: "ec94acdf",  # 2026-11-30 source audit: note column only (db5bf4e1 before)
       MASTER: "1c9c6b27",  # 2026-11-30 Wesly reversal (persons 5d208200, master 324742b5 before); 2026-11-30 (62bf6292 on 2026-11-29)
       LIST100: "600c61ff",
       full.RESPONSES: "73c5f137", nprobe.RESPONSES: "a3f498a6", WD_DIR / "main.json": "e8f72d8c"}
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
ZH = {"IMSLP": "IMSLP 钢琴曲表", "REPRO": "GiantMIDI 候选表（2026 年复现）", "MANUAL": "GiantMIDI 作者作曲家表",
      "PBSCR": "PBSCR 元数据全集", "MAESTRO": "MAESTRO", "SMD": "SMD", "MAPS": "MAPS（MUS 子集）"}
LISTS = [("IMSLP", "IMSLP solo piano list"), ("REPRO", "GiantMIDI candidate list (2026 re-run)"),
         ("MANUAL", "GiantMIDI-Piano composer list"), ("PBSCR", "PBSCR (full metadata)"), ("PB100", "PBSCR 100-composer list"),
         ("MAESTRO", "MAESTRO"), ("SMD", "SMD"), ("MAPS", "MAPS (MUS subset)")]
EN = dict(LISTS)
# 2026-12-03 (v18): names of the lists in results/table8_regions.csv, from LIST_RENAME in make_results_tables.py (read with ast, as in
# make_results_figures.py); before, this script had its own copy of the old names, and the check against table 8 was skipped
LIST_RENAME = next(ast.literal_eval(n.value) for n in ast.parse((BASE / "make_results_tables.py").read_text(encoding="utf-8")).body
                   if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LIST_RENAME")
SOURCES = {"a": "MusicBrainz birth year", "b": "IMSLP period category", "c": "earliest work year in the list",
           "d": "birth year in the list", "e": "Wikidata birth year", "f": "any of (a) to (e)"}
HAS = {"IMSLP": "abce", "REPRO": "abde", "MANUAL": "abde", "PBSCR": "abce", "PB100": "abce", "MAESTRO": "a", "SMD": "a", "MAPS": "a"}
# MB birth years in existing reports (all composers of the list, not only those with a nationality)
EXPECTED_MB_BIRTH = {"IMSLP": 2901, "REPRO": 7331, "MANUAL": 1589, "MAESTRO": 43, "PBSCR": 1697}  # 2026-11-30: Wesly reversal (before: 2900, 7330, 1589, 43, 1696); 2026-11-29: MAESTRO 44 -> 43
GROUP_EN = {"1600 年以前": "before 1600", "2000 年及以后": "2000 or later"}


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def num(x) -> str:
    x = float(x)
    return f"{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"{int(round(x)):,}"


def pct(a, b) -> str:
    return f"{float(a) / float(b) * 100:.2f}%" if b else ""


def md_table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    for p, v in SHA.items():
        check(sha8(p) == v, f"{p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    frozen_before = {p.name: sha8(p) for p in FROZEN_DIR.iterdir()}
    check(len(frozen_before) == 23, "frozen set is not 23 files")

    # ---- regions
    with open(REGIONMAP, encoding="utf-8-sig", newline="") as f:
        rmap = {r["label"]: r["region"] for r in csv.DictReader(f)}
    check(set(rmap.values()) == set(REGIONS), "region map regions")

    # ---- persons
    people: dict[str, list[dict]] = defaultdict(list)
    with open(PERSONS, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    zh2code = {v: k for k, v in ZH.items()}
    for r in rows:
        w = {}
        if r["每个标签的权重"]:
            for part in r["每个标签的权重"].split("; "):
                lab, val = part.rsplit("=", 1)
                w[lab] = Fraction(val).limit_denominator(1000)
        regions: dict[str, Fraction] = defaultdict(Fraction)
        for lab, val in w.items():
            g = FIG_GROUP.get(lab, lab)
            check(g in rmap, f"label {g!r} not in the region map")
            regions[rmap[g]] += val
        check(not w or sum(regions.values()) == 1, f"weights of {r['key']!r} do not add up to 1")
        people[zh2code[r["名单"]]].append({"key": r["key"], "gid": r["mb_gid"], "regions": dict(regions), "cats": r["IMSLP 原标签"]})
    keys100 = [normalize_p839(l) for l in LIST100.read_text(encoding="utf-8").splitlines() if l.strip()]
    pb = {p["key"]: p for p in people["PBSCR"]}
    check(set(keys100) <= set(pb), "PBSCR 100 keys not in PBSCR")
    people["PB100"] = [pb[k] for k in keys100]

    # check region totals against results/table8_regions.csv (merged)
    with open(TABLE8, encoding="utf-8", newline="") as f:
        t8 = {(r["list"], r["region"]): r for r in csv.DictReader(f) if r["nationality_source"] == "merged"}
    n_t8 = 0
    for code, name in LISTS:
        check(name in LIST_RENAME, f"list {name!r} is not in LIST_RENAME of make_results_tables.py")
        t8_name = LIST_RENAME[name]
        tot = defaultdict(Fraction)
        for p in people[code]:
            for reg, v in p["regions"].items():
                tot[reg] += v
        for reg in REGIONS:
            check((t8_name, reg) in t8, f"{code}: no merged row for {t8_name!r}, {reg!r} in {TABLE8.name}")
            check(half_up(tot[reg], 2 if tot[reg].denominator != 1 else 0) == t8[(t8_name, reg)]["composers"],
                  f"{code} {reg}: {num(tot[reg])} differs from table8 ({t8[(t8_name, reg)]['composers']})")
            n_t8 += 1
    check(n_t8 == len(LISTS) * len(REGIONS), f"table8: {n_t8} cells compared")
    check({n for n, _ in t8} == {LIST_RENAME[name] for _, name in LISTS}, f"table8 has other lists: {sorted({n for n, _ in t8})}")
    print(f"check against {TABLE8.name}: {n_t8} cells (8 lists x 6 regions) compared, all equal")

    # ---- (a) MB birth years
    master = pd.read_csv(MASTER, dtype=str, keep_default_na=False).set_index("mb_gid")
    mb_birth = {g: master.at[g, "mb_birth_year"] for g in master.index}
    extra_maps = {"manual": load_reviewed_map("manual_checked")[0], "pbscr": load_reviewed_pbscr(),
                  "maestro": pd.read_csv(MAESTRO_MAP, dtype=str, keep_default_na=False)}
    for name, m in extra_maps.items():
        u = m[m["usable_for_corpus"] == "yes"]
        for g, b in zip(u["mb_gid"], u["mb_birth_year"]):
            if g in mb_birth:
                check(mb_birth[g] == b, f"MB birth year of {g} differs between the master table and the {name} map")
            else:
                mb_birth[g] = b
    mb_count_all = {}
    for code, _ in LISTS:
        for p in people[code]:
            check(not p["gid"] or p["gid"] in mb_birth, f"{code}: gid {p['gid']} without an MB record")
            b = mb_birth.get(p["gid"], "") if p["gid"] else ""
            p["a"] = int(b) if b else None
        mb_count_all[code] = sum(1 for p in people[code] if p["a"] is not None)
    for code, n in EXPECTED_MB_BIRTH.items():
        check(mb_count_all[code] == n, f"{code}: {mb_count_all[code]} composers with an MB birth year, reports say {n}")

    # ---- IMSLP key per person (same join as the IMSLP nationality categories)
    nmembers, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    key_nat: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_nat[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmembers[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    pmembers, pinfo, _ = nprobe.parse(json.loads(full.RESPONSES.read_text(encoding="utf-8")))
    periods = full.match_periods([t for t, m in pmembers[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(len(periods) == 8, "period categories are not 8")
    key_per: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmembers[c].items():
            if m.get("ns") == 14:
                key_per[normalize_p839(t)].add(full.short_cat(c))
    universe = set(key_nat) | key_uncl | set(key_per)
    for code in ("IMSLP", "REPRO", "PBSCR", "PB100"):
        for p in people[code]:
            p["ikey"] = p["key"]
    mm = load_reviewed_map("manual_checked")[0]
    mm = mm[mm["method"] != "excluded_non_person"].set_index("source_key")
    need = sorted({p["gid"] for p in people["MANUAL"] if p["gid"]})
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, "link_type IMSLP (artist to url) is not unique")
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link JOIN musicbrainz.url u ON u.id = l.entity1
                       WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt[0][0], need))
        links = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    gid_keys: dict[str, set] = defaultdict(set)
    for g, url in links:
        tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
        if unquote(tail).startswith("Category:"):
            gid_keys[g].add(normalize_p839(tail))
    for p in people["MANUAL"]:
        k1 = mm.at[p["key"], "source_split_key"]
        ks = gid_keys.get(p["gid"], set()) if p["gid"] else set()
        p["ikey"] = k1 if k1 in universe else (next(iter(ks)) if len(ks) == 1 else "")
        rebuilt = "; ".join(sorted(key_nat.get(p["ikey"], ()))) if p["ikey"] else ""
        check(rebuilt == p["cats"], f"MANUAL {p['key']!r}: rebuilt IMSLP key gives other nationality categories than the merged table")
    for code in ("IMSLP", "REPRO", "PBSCR"):
        for p in people[code]:
            check("; ".join(sorted(key_nat.get(p["ikey"], ()))) == p["cats"], f"{code} {p['key']!r}: nationality categories differ")

    # ---- (b) periods, (e) Wikidata
    wd = json.loads((WD_DIR / "main.json").read_text(encoding="utf-8"))
    item_p839, item_birth = defaultdict(set), defaultdict(set)
    for bnd in wd["results"]["bindings"]:
        it = qid(bnd["item"]["value"])
        item_p839[it].add(bnd["imslp"]["value"])
        if "dob" in bnd and bnd["dob"]["type"] == "literal":
            y = wd_year(bnd["dob"]["value"])
            if y is not None:
                item_birth[it].add(y)
    key_wd: dict[str, set] = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            key_wd[normalize_p839(v)] |= item_birth[it]

    # ---- (c) earliest work year, (d) own birth year
    imslp_raw = pd.read_csv(RAW_IMSLP, dtype=str, encoding="utf-8-sig").fillna("")
    earliest_imslp: dict[str, int] = {}
    for comp, y in zip(imslp_raw["Composer"], imslp_raw["Year"]):
        fy = first_year(y)
        if fy is not None:
            earliest_imslp[comp] = min(fy, earliest_imslp.get(comp, fy))
    imap = load_reviewed_map("imslp")[0].set_index("source_key")
    for k, y in earliest_imslp.items():
        check(imap.at[k, "src_year_first_min"] == str(y), f"IMSLP {k}: earliest work year differs from the map")
    pmap = load_reviewed_pbscr().set_index("source_key")
    earliest_pbscr = {k: int(v) for k, v in pmap["src_year_first_min"].items() if v}
    repro = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, encoding="utf-8").fillna("")
    repro_birth: dict[str, int | None] = {}
    for s, fn, b in zip(repro["surname"], repro["firstname"], repro["birth"]):
        k = f"{s}, {fn}"
        if k not in repro_birth:
            repro_birth[k] = parse_birth(b)[0]
    manual_raw = pd.read_csv(RAW_MANUAL, sep="\t", dtype=str, encoding="utf-8-sig").fillna("")
    manual_birth = {n.strip(): parse_birth(b)[0] for n, b in zip(manual_raw["composer_name"], manual_raw["birth"])}

    for code, _ in LISTS:
        for p in people[code]:
            ik = p.get("ikey", "")
            p["b"] = sorted(key_per.get(ik, ())) if ik and "b" in HAS[code] else []
            p["c"] = (earliest_imslp.get(p["key"]) if code == "IMSLP" else earliest_pbscr.get(p["key"]) if code in ("PBSCR", "PB100") else None)
            p["d"] = repro_birth.get(p["key"]) if code == "REPRO" else manual_birth.get(p["key"]) if code == "MANUAL" else None
            p["e"] = sorted(key_wd.get(ik, ())) if ik and "e" in HAS[code] else []
            have = {"a": p["a"] is not None, "b": bool(p["b"]), "c": p["c"] is not None, "d": p["d"] is not None, "e": bool(p["e"])}
            have["f"] = any(have[s] for s in HAS[code])
            p["have"] = have

    # ---- report
    L: list[str] = []
    w = L.append
    w("# Coverage of birth-year and era sources by world region")
    w("")
    w("Purpose A (conference presentation and thesis corpus chapter). Read only: no frozen file, table, figure or document was changed; "
      "no network (saved responses only); the local MusicBrainz database was read once, read-only, for the IMSLP links of the "
      "GiantMIDI-Piano composer list. This report prepares a table of composers by era and region; it does not make that table.")
    w("")
    w(f"- Script: bias_era_sources.py (SHA-256 {sha8(Path(__file__))}), run {datetime.now():%Y-%m-%d %H:%M} (local time).")
    w(f"- Composers and regions: out/bias_chapter/nationality_merged_persons.csv ({SHA[PERSONS]}, frozen), only composers with a merged "
      "nationality. A composer with n merged labels counts 1/n in each (as in results/table10_representation.csv). The nine kept regions "
      f"(England, Flanders and so on) are first merged into their countries, then mapped to the six UN M49 regions with validation/region_map.csv ({SHA[REGIONMAP]}). "
      "The regional totals equal the merged rows of results/table8_regions.csv (checked by the script).")
    w("- The eight lists: IMSLP solo piano list; GiantMIDI candidate list (2026 re-run); GiantMIDI-Piano composer list; PBSCR (full metadata); "
      "PBSCR 100-composer list (the 100 keys of raw/pbscr/100_class_list.txt); MAESTRO; SMD; MAPS (MUS subset).")
    w("- Year sources:")
    w("  - (a) MusicBrainz birth year of the usable match: frozen composer master table, or the reviewed match table of the list for composers "
      "not in the master table. Composers with an MB birth year (all composers, not only those with a nationality) equal the existing reports: "
      + ", ".join(f"{EN[c]} {num(n)}" for c, n in EXPECTED_MB_BIRTH.items()) + ".")
    w("  - (b) IMSLP period category: members of the 8 subcategories of Category:People by time period, saved crawl of 2026-11-22 "
      "(out/bias_chapter/imslp_period_probe/responses.json). Joined to the key as the IMSLP nationality categories are: letter for letter "
      "for the IMSLP list, the GiantMIDI re-run and PBSCR; for the GiantMIDI-Piano composer list its split key \"Surname, Given\", or, if that "
      "key is not an IMSLP member, the single IMSLP category link of its MusicBrainz composer. The script checks that this join gives the "
      "same IMSLP nationality categories as the merged table for every composer of these lists.")
    w("  - (c) Earliest work year in the list: the first year of each work (stage 1 first_year) and the earliest over the composer's works. "
      "IMSLP list: the Year column (composition or first publication). PBSCR: the work fields \"Year/Date of Composition\", \"First Publication\", "
      "\"First Publication.\" (stage1_composer_alignment_pbscr.py). Not available for the other lists.")
    w("  - (d) Birth year in the list: GiantMIDI re-run (birth column, first row of the composer) and GiantMIDI-Piano composer list (birth column); "
      "\"unknown\" and empty are no year, \"A or B\" is read as A (bias_era_comparison.parse_birth). Not available for the other lists.")
    w("  - (e) Wikidata birth year: P569 dates of the Wikidata items whose IMSLP ID (P839) equals the IMSLP key of (b) letter for letter "
      "(saved query of 2026-11-20, out/bias_chapter/wikidata_probe/main.json).")
    w("  - (f) Any of the sources available for the list.")
    w("- MAESTRO, SMD and MAPS: only (a).")
    w("- Percentages are of the region's composers with a merged nationality (weighted), rounded from the raw fractions.")
    w("")

    w("## 1. Coverage by region")
    w("")
    for code, name in LISTS:
        ps = [p for p in people[code] if p["regions"]]
        tot = defaultdict(Fraction)
        cnt = {s: defaultdict(Fraction) for s in "abcdef"}
        multi = defaultdict(Fraction)
        for p in ps:
            for reg, v in p["regions"].items():
                tot[reg] += v
                for s in "abcdef":
                    if s in HAS[code] or s == "f":
                        if p["have"][s]:
                            cnt[s][reg] += v
                if len(p["b"]) > 1:
                    multi[reg] += v
        all_n = sum(tot.values())
        w(f"### 1.{[c for c, _ in LISTS].index(code) + 1} {name}")
        w("")
        w(f"Composers with a merged nationality: {num(all_n)} of {len(people[code]):,}.")
        w("")
        cols = ["Region", "With nationality"]
        srcs = [s for s in "abcdef" if (s in HAS[code] or s == "f") and not (HAS[code] == "a" and s == "f")]
        for s in srcs:
            cols.append(f"({s}) {SOURCES[s]}")
        if "b" in srcs:
            cols.append("(b) more than one period category")
        rows = []
        for reg in REGIONS + ["all regions"]:
            t = all_n if reg == "all regions" else tot[reg]
            row = [reg, num(t)]
            for s in srcs:
                c = sum(cnt[s].values()) if reg == "all regions" else cnt[s][reg]
                row.append(f"{num(c)} ({pct(c, t)})" if t else "0")
            if "b" in srcs:
                c = sum(multi.values()) if reg == "all regions" else multi[reg]
                row.append(f"{num(c)} ({pct(c, t)})" if t else "0")
            rows.append(row)
        L.extend(md_table(cols, rows))
        if HAS[code] != "a":
            na = [f"({s}) {SOURCES[s]}" for s in "bcde" if s not in HAS[code]]
            w("")
            w("Not available for this list: " + "; ".join(na) + ".")
        w("")

    w("## 2. IMSLP period categories")
    w("")
    w("The 8 subcategories of Category:People by time period, with the number of member categories (composer pages) that IMSLP's own "
      "categoryinfo gave on 2026-11-22. The saved responses hold only the member lists and these counts, not the text of the category "
      "pages, so the year range that IMSLP may write on each category page is not in the saved data; it was not fetched (no network in this round).")
    w("")
    L.extend(md_table(["Category", "Members (categoryinfo)", "Year range on the category page"],
                      [[full.short_cat(c), f"{pinfo.get(c, {}).get('size', 0):,}", "not in the saved responses"] for c in periods]))
    w("")

    w("## 3. Comparison with the MusicBrainz birth year (composers with both, among those with a merged nationality)")
    w("")
    w("### 3.1 IMSLP period category by MusicBrainz birth year (50-year groups)")
    w("")
    w("Composers, not weighted. A composer with more than one period category is counted once in each of its rows.")
    w("")
    gnames = [GROUP_EN.get(g, g) for g in GROUPS]
    for code, name in LISTS:
        if "b" not in HAS[code]:
            continue
        ps = [p for p in people[code] if p["regions"] and p["a"] is not None and p["b"]]
        tab = {c: Counter() for c in periods}
        for p in ps:
            for c in p["b"]:
                tab["Category:" + c][group(p["a"])] += 1
        w(f"**{name}** ({len(ps):,} composers with both)")
        w("")
        rows = [[full.short_cat(c)] + [f"{tab[c].get(g, 0):,}" for g in GROUPS] + [f"{sum(tab[c].values()):,}"] for c in periods]
        L.extend(md_table(["Period category"] + gnames + ["total"], rows))
        w("")

    w("### 3.2 Earliest work year in the list minus MusicBrainz birth year")
    w("")
    w("Years; median and quartiles (numpy percentile, linear interpolation). Composers, not weighted; a composer whose merged nationality "
      "falls in more than one region is counted under \"several regions\". A negative value means a work year before the MB birth year.")
    w("")
    for code, name in LISTS:
        if "c" not in HAS[code]:
            continue
        by = defaultdict(list)
        for p in people[code]:
            if p["regions"] and p["a"] is not None and p["c"] is not None:
                reg = next(iter(p["regions"])) if len(p["regions"]) == 1 else "several regions"
                by[reg].append(p["c"] - p["a"])
                by["all regions"].append(p["c"] - p["a"])
        rows = []
        for reg in REGIONS + ["several regions", "all regions"]:
            v = by.get(reg, [])
            if v:
                q1, med, q3 = np.percentile(v, [25, 50, 75])
                rows.append([reg, f"{len(v):,}", f"{med:g}", f"{q1:g}", f"{q3:g}", min(v), max(v)])
            else:
                rows.append([reg, "0", "", "", "", "", ""])
        w(f"**{name}**")
        w("")
        L.extend(md_table(["Region", "Composers", "Median", "Lower quartile", "Upper quartile", "Minimum", "Maximum"], rows))
        w("")

    w("### 3.3 Birth year in the list and Wikidata birth year against the MusicBrainz birth year")
    w("")
    w("Composers, not weighted. For Wikidata, if a key has several birth years (several items or dates), the one closest to MB is used, "
      "as in bias_wikidata_birthcheck.py.")
    w("")
    rows = []
    for code, name in LISTS:
        for s in ("d", "e"):
            if s not in HAS[code]:
                continue
            c = Counter()
            for p in people[code]:
                if not p["regions"] or p["a"] is None:
                    continue
                if s == "d" and p["d"] is not None:
                    y = p["d"]
                elif s == "e" and p["e"]:
                    y = min(p["e"], key=lambda v: (abs(v - p["a"]), v))
                else:
                    continue
                d = abs(y - p["a"])
                c["same" if d == 0 else "1 to 10 years" if d <= 10 else "more than 10 years"] += 1
            n = sum(c.values())
            rows.append([name, f"({s}) {SOURCES[s]}", f"{n:,}", f"{c['same']:,} ({pct(c['same'], n)})",
                         f"{c['1 to 10 years']:,} ({pct(c['1 to 10 years'], n)})", f"{c['more than 10 years']:,} ({pct(c['more than 10 years'], n)})"])
    L.extend(md_table(["List", "Source", "Composers with both", "Same year", "1 to 10 years apart", "More than 10 years apart"], rows))
    w("")
    w("## 4. Checks")
    w("")
    w("- Fingerprints of the inputs checked at the start; the 23 files of archive/frozen_2026-11-27/ have the same fingerprints at the start and at the end.")
    w("- Regional totals equal the merged rows of results/table8_regions.csv for every list.")
    w("- Composers with an MB birth year (all composers of the list) equal era_comparison.md and results/table5_birth_years.csv.")
    w("- The IMSLP key used for (b) and (e) gives, for every composer of the IMSLP list, the GiantMIDI re-run, PBSCR and the GiantMIDI-Piano "
      "composer list, the same IMSLP nationality categories as the merged nationality table.")
    w("- IMSLP list: the earliest work year recomputed from the raw Year column equals the src_year_first_min column of the IMSLP match table.")
    frozen_after = {p.name: sha8(p) for p in FROZEN_DIR.iterdir()}
    check(frozen_after == frozen_before, "frozen files changed during the run")
    text = "\n".join(L) + "\n"
    check("—" not in text and "–" not in text, "dash in the report")
    args.out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
