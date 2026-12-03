"""Purpose A (corpus bias chapter): stage 1 revision r2, two more composer rules, one source at a time.

User principle (2026-11-18): each source is aligned to MB on its own, with the same rule functions, in separate runs with
separate maps; sources are compared only after each has its own MB match, by MB composer id. One source's table must never
be used to match another source.

Rule 1: accept an MB artist that has no works, if exactly one Person (or untyped) artist has the same name and the years pass.
Rule 2: same, for written variants of the source name (drop middle names, first initial, drop prefix, drop suffix).

Reads: out/stage1_composer/composer_map_{imslp,giantmidi,giantmidi_authors2022}.csv, raw/, validation/unmatched_audit_judgments.csv,
       the local MusicBrainz database, and the authors' key list (only to rebuild the old manual-table bridge for comparison).
Writes (only in the folder --out-dir, by default out/checks/stage1_r2_<date>/, 2026-12-03): composer_map_imslp_r2.csv, composer_map_giantmidi_r2.csv, composer_map_manual_checked.csv, stage1_r2_report.md. The accepted files in OUT_DIR and other existing files are refused.
The old maps, stage 3 and out/bias_chapter/nationality_comparison.md are not changed. The new maps have not been accepted yet.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import psycopg2

from bias_data_provenance import load_tsv, sha8
from bias_giantmidi_corpus import connect_manual, load_split, piece_list
from bias_unmatched_audit import SAMPLE_SIZE as AUDIT_SAMPLE, SEED as AUDIT_SEED, artist_counts, artist_details
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import (
    DB_CONFIG,
    MAP_COLUMNS,
    apply_flags,
    assert_normalize_tests,
    build_indexes,
    fetch_mb_data,
    first_year,
    flip_comma_name,
    imslp_early_share,
    is_excluded,
    normalize,
    read_sources,
    resolve,
    result_row,
    write_csv,
    year_conflict,
)

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "out" / "stage1_composer"  # input folder; its accepted maps and report are not overwritten (2026-12-03, v21)
DEFAULT_OUT_DIR = BASE_DIR / "out" / "checks" / f"stage1_r2_{datetime.now():%Y-%m-%d}"
OUT_NAMES = ["composer_map_imslp_r2.csv", "composer_map_giantmidi_r2.csv", "composer_map_manual_checked.csv", "stage1_r2_report.md"]
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
JUDGMENTS = BASE_DIR / "validation" / "unmatched_audit_judgments.csv"
AUTHORS_MAP = OUT_DIR / "composer_map_giantmidi_authors2022.csv"

SAMPLE_SEED = 20261119
SAMPLE_N = 30
R2_COLUMNS = ["r2_rule", "r2_variant"]
MANUAL_EXTRA = ["source_split_key", "split_uncertain"]
SOURCES = {"IMSLP": ("composer_map_imslp.csv", "composer_map_imslp_r2.csv", "IMSLP"),
           "repro": ("composer_map_giantmidi.csv", "composer_map_giantmidi_r2.csv", "GiantMIDI")}
LABELS = {"IMSLP": "IMSLP", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表"}
JUDGMENT_SOURCE = {"IMSLP": "IMSLP", "GiantMIDI 候选表（2026 年复现）": "repro"}
EXPECTED = {"IMSLP": {"keys": 10492, "excluded": 7, "eligible": 7579, "rows": 53825},
            "repro": {"keys": 27427, "excluded": 41, "eligible": 19508, "rows": 212614},
            "manual": {"rows": 2786, "denominator": 2783, "bridge_gids": 1584}}
EXPECTED_JUDGMENTS = {"是": 12, "很可能": 5, "可能": 6, "无法判断": 11}
MANUAL_NON_PERSON = {"Malay Folk Songs", "French Folk Songs", "Czech Folk Songs"}
MANUAL_NAME_ERROR = "British"

PREFIX_WORDS = {"sir", "dame", "lord", "lady", "rev", "revd", "reverend", "dr", "doctor", "prof", "professor", "mr", "mrs", "ms",
                "miss", "mme", "madame", "mlle", "mgr", "msgr", "monsignor", "abbe", "fr", "father"}
SUFFIX_WORDS = {"jr", "sr", "junior", "senior", "jnr", "snr"}
SUFFIX_ROMAN = {"II", "III", "IV"}  # upper case only, so that the surname "Ii" is not read as a suffix
PARTICLES = {"van", "von", "de", "di", "da", "del", "della", "dello", "dei", "degli", "du", "des", "la", "le", "der", "den", "ter",
             "ten", "te", "vom", "zu", "zur", "af", "av", "dos", "das", "do", "aus", "d'", "l'", "dall'", "dell'"}
UNCERTAIN_WORDS = PARTICLES | {"of", "the", "y", "e", "el", "al"}

STATUS = {"accepted": "接受",
          "no_exact_person": "MB 没有同名的 Person 或没标类型的 artist",
          "no_variant": "生成不出新写法",
          "no_hit": "新写法在 MB 里没有对上 Person 或没标类型的 artist",
          "multiple": "对上不止一位，不接受",
          "no_src_birth": "来源没有出生年",
          "no_mb_birth": "MB 没有出生年",
          "no_src_years": "这位作曲家的作品一个年份都解析不出",
          "year_conflict": "年份冲突（阶段 1 的规则）",
          "work_before_birth": "最早的作品年份早于 MB 出生年",
          "unparsed": "名字拆不开",
          "split_uncertain": "人工核对表的名字拆不确定，不用规则二"}
RULE_NAMES = {"rule1": "规则一（同名，MB 名下没有作品也接受）", "rule2": "规则二（名字写法）"}
VARIANT_NAMES = {"drop_middle": "去掉中间名", "first_initial": "第一个名写成首字母", "drop_prefix": "去掉前缀", "drop_suffix": "去掉后缀"}


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def to_year(value: str) -> int | None:
    """Same reading as stage 1: only a plain digit string is a year."""
    return int(value) if str(value).isdigit() else None


# ============================================================================ name variants
def plain(token: str) -> str:
    return normalize(token).strip(".,")


def is_prefix(token: str) -> bool:
    return plain(token) in PREFIX_WORDS


def is_suffix(token: str) -> bool:
    return token.strip(".,") in SUFFIX_ROMAN or plain(token) in SUFFIX_WORDS


def is_particle(token: str) -> bool:
    return normalize(token) in PARTICLES


def is_initial(token: str) -> bool:
    return len(token.strip(".")) == 1


def parse_source_name(key: str) -> dict[str, list[str]] | None:
    """"Surname, Given names" (or a plain "Given Surname") -> its parts; None if it cannot be split safely."""
    parts = [part.strip() for part in key.split(",")]
    if len(parts) > 3 or not all(parts):
        return None
    prefixes: list[str] = []
    suffixes: list[str] = []
    if len(parts) == 1:
        tokens = parts[0].split()
        if len(tokens) < 2:
            return None
        cut = -2 if is_suffix(tokens[-1]) and len(tokens) >= 3 else -1
        surname, given = tokens[cut:], tokens[:cut]
    else:
        surname, given = parts[0].split(), parts[1].split()
    for extra in parts[2:]:
        if is_suffix(extra):
            suffixes.append(extra)
        elif is_prefix(extra):
            prefixes.append(extra)
        else:
            return None
    while len(surname) > 1 and is_suffix(surname[-1]):
        suffixes.insert(0, surname.pop())
    while len(given) > 1 and is_suffix(given[-1]):
        suffixes.insert(0, given.pop())
    while len(given) > 1 and is_prefix(given[0]):
        prefixes.append(given.pop(0))
    particles: list[str] = []
    while len(given) > 1 and is_particle(given[-1]):
        particles.insert(0, given.pop())
    return {"surname": surname, "given": given, "particles": particles, "prefixes": prefixes, "suffixes": suffixes}


def render(given: list[str], parsed: dict[str, list[str]], prefixes: list[str], suffixes: list[str]) -> tuple[str, str]:
    """(name form "Given Surname", sort form "Surname, Given")."""
    surname = " ".join(parsed["surname"] + suffixes)
    particle = " ".join(parsed["particles"])
    front = " ".join(prefixes + given)
    joined = f"{front} {particle}".strip()
    gap = "" if joined.endswith(("'", "’")) else " "
    return f"{joined}{gap}{surname}", f"{surname}, {joined}"


def name_variants(key: str) -> dict[str, tuple[str, str]] | None:
    """The four written variants of rule 2. None if the name cannot be split."""
    parsed = parse_source_name(key)
    if parsed is None:
        return None
    given, prefixes, suffixes = parsed["given"], parsed["prefixes"], parsed["suffixes"]
    out: dict[str, tuple[str, str]] = {}
    if len(given) >= 2 and not is_initial(given[0]):
        out["drop_middle"] = render(given[:1], parsed, prefixes, suffixes)
        out["first_initial"] = render([given[0][0].upper() + "."] + given[1:], parsed, prefixes, suffixes)
    if prefixes:
        out["drop_prefix"] = render(given, parsed, [], suffixes)
    if suffixes:
        out["drop_suffix"] = render(given, parsed, prefixes, [])
    return out


def split_manual(name: str) -> tuple[str, str]:
    """"Given Surname" of the manual table -> ("Surname, Given", why the split is uncertain, empty if it is not)."""
    tokens = name.split()
    why = []
    if len(tokens) == 1:
        why.append("只有一个词")
    if any(normalize(t) in UNCERTAIN_WORDS for t in tokens):
        why.append("带 " + "、".join(t for t in tokens if normalize(t) in UNCERTAIN_WORDS))
    if any(re.match(r"[dl]'.", normalize(t)) for t in tokens):
        why.append("带 d' 或 l' 开头的词")
    if any(is_suffix(t) or re.fullmatch(r"[IVX]{2,}", t.strip(".,")) for t in tokens):
        why.append("带后缀或罗马数字")
    if is_prefix(tokens[0]) and len(tokens) > 1:
        why.append("带前缀")
    if re.search(r"[(),&/\d]", name):
        why.append("带符号或数字")
    if len(tokens) == 1:
        return name, "；".join(why)
    cut = -2 if is_suffix(tokens[-1]) and len(tokens) >= 3 else -1
    return f"{' '.join(tokens[cut:])}, {' '.join(tokens[:cut])}", "；".join(why)


# ============================================================================ the two rules
def years_status(source: str, artist: dict[str, Any], src: dict[str, Any]) -> str:
    birth = artist["begin_date_year"]
    if source == "IMSLP":
        if birth is None:
            return "no_mb_birth"
        if not src["years"]:
            return "no_src_years"
        return "accepted" if min(src["years"]) >= birth else "work_before_birth"
    if src["birth"] is None:
        return "no_src_birth"
    if birth is None:
        return "no_mb_birth"
    probe = {"begin_date_year": birth, "end_date_year": artist["end_date_year"], "src_birth": src["birth"], "src_death": src["death"]}
    return "year_conflict" if year_conflict(probe, "GiantMIDI") else "accepted"


def lookup(form: str, all_index: dict, non_person: set[int]) -> dict[int, tuple[dict[str, Any], set[str]]]:
    hits: dict[int, tuple[dict[str, Any], set[str]]] = {}
    text = normalize(form)
    for field in ("name", "sort_name", "alias"):
        for artist in all_index[field].get(text, []):
            if int(artist["id"]) not in non_person:
                hits.setdefault(int(artist["id"]), (artist, set()))[1].add(field)
    return hits


def evaluate(source: str, key: str, forms: list[str], src: dict[str, Any], indexes: dict, non_person: set[int], use_rule2: bool = True) -> dict[str, Any]:
    """Both rules for one key. Rule 1 wins when both can accept."""
    all_index = indexes["all"]
    exact: dict[int, tuple[dict[str, Any], set[str]]] = {}
    for form in forms:
        for artist_id, (artist, fields) in lookup(form, all_index, non_person).items():
            exact.setdefault(artist_id, (artist, set()))[1].update(fields)
    out: dict[str, Any] = {"r1_n": len(exact), "r2_n": 0, "r1_artist": None, "r2_artist": None, "r1_variant": "", "r2_variant": ""}
    if not exact:
        out["r1_status"] = "no_exact_person"
    elif len(exact) > 1:
        out["r1_status"] = "multiple"
    else:
        artist, fields = next(iter(exact.values()))
        out["r1_status"] = years_status(source, artist, src)
        out["r1_variant"] = "+".join(sorted(fields))
        if out["r1_status"] == "accepted":
            out["r1_artist"] = artist

    variants = name_variants(key) if use_rule2 else None
    if not use_rule2:
        out["r2_status"] = "split_uncertain"
    elif variants is None:
        out["r2_status"] = "unparsed"
    else:
        originals = {normalize(form) for form in forms}
        hits: dict[int, tuple[dict[str, Any], list[str]]] = {}
        made = 0
        for label, pair in variants.items():
            for text in pair:
                if normalize(text) in originals:
                    continue
                made += 1
                for artist_id, (artist, _) in lookup(text, all_index, non_person).items():
                    entry = hits.setdefault(artist_id, (artist, []))
                    tag = f"{label}: {pair[0]}"
                    if tag not in entry[1]:
                        entry[1].append(tag)
        out["r2_n"] = len(hits)
        if not made:
            out["r2_status"] = "no_variant"
        elif not hits:
            out["r2_status"] = "no_hit"
        elif len(hits) > 1:
            out["r2_status"] = "multiple"
        else:
            artist, tags = next(iter(hits.values()))
            out["r2_status"] = years_status(source, artist, src)
            out["r2_variant"] = "; ".join(tags)
            if out["r2_status"] == "accepted":
                out["r2_artist"] = artist
    out["both"] = out["r1_artist"] is not None and out["r2_artist"] is not None
    if out["r1_artist"] is not None:
        out.update(rule="rule1", artist=out["r1_artist"], variant=out["r1_variant"])
    elif out["r2_artist"] is not None:
        out.update(rule="rule2", artist=out["r2_artist"], variant=out["r2_variant"])
    else:
        out.update(rule="", artist=None, variant="")
    return out


def accepted_fields(row: dict[str, Any], decision: dict[str, Any], source: str, src: dict[str, Any]) -> None:
    """Fill a map row for a newly accepted key. auto_method, auto_mb_gid and unmatched_reason keep the stage 1 result."""
    artist = decision["artist"]
    text = lambda value: "" if value is None else str(int(value))
    row.update({"mb_artist_id": text(artist["id"]), "mb_gid": str(artist["gid"]), "mb_name": artist["name"], "mb_name_latin": artist["mb_name_latin"],
                "mb_name_latin_source": artist["mb_name_latin_source"], "mb_sort_name": artist["sort_name"],
                "mb_birth_year": text(artist["begin_date_year"]), "mb_death_year": text(artist["end_date_year"]),
                "mb_area": artist["mb_area"] or "", "mb_birth_place": artist["mb_birth_place"] or "", "n_composer_works": text(artist["n_composer_works"]),
                "method": f"r2_{decision['rule']}", "confidence": "low", "usable_for_corpus": "yes", "match_step": f"r2_{decision['rule']}",
                "resolution": "single", "n_candidates": "1", "alt_mb_gids": "", "r2_rule": decision["rule"], "r2_variant": decision["variant"]})
    if source == "IMSLP":
        share = imslp_early_share(src["years"], artist["begin_date_year"])
        row["src_share_before_birth_plus_5"] = "" if share is None else str(round(share, 4))


# ============================================================================ known answers (no database)
def self_tests() -> int:
    def artist(i: int, name: str, sort: str, birth: int | None, death: int | None, works: int = 0) -> dict[str, Any]:
        return {"id": i, "gid": f"g{i}", "name": name, "sort_name": sort, "begin_date_year": birth, "end_date_year": death, "mb_area": "", "mb_birth_place": "",
                "n_composer_works": works, "mb_name_latin": name, "mb_name_latin_source": "mb_name"}

    fixture = [artist(1, "Josef Proksch", "Proksch, Josef", 1794, 1864), artist(2, "Same Name", "Name, Same", 1800, 1870), artist(3, "Same Name", "Name, Same", 1900, 1970),
               artist(4, "Band Person", "Person, Band", 1850, 1900), artist(5, "Band Person", "Band Person", 1990, None), artist(6, "Edgar Bainton", "Bainton, Edgar", 1880, 1956, 56),
               artist(7, "J. Airlie Dix", "Airlie Dix, J.", 1862, 1911), artist(8, "Edgar Girtain", "Girtain, Edgar", 1950, None), artist(9, "John Knox", "Knox, John", 1800, 1860),
               artist(10, "No Birth", "Birth, No", None, 1900), artist(11, "Late Person", "Person, Late", 1950, None), artist(12, "Conflict Case", "Case, Conflict", 1700, 1750),
               artist(13, "Henry Wood", "Wood, Henry", 1869, 1944), artist(14, "Two Hits", "Hits, Two", 1800, 1860), artist(15, "T. Middle Hits", "Hits, T. Middle", 1801, 1861)]
    aliases = [{"artist": 13, "name": "Henry Joseph Alias", "sort_name": "Alias, Henry Joseph", "locale": None, "primary_for_locale": False}]
    indexes = build_indexes(fixture, aliases, [])
    groups = {5}
    gm = lambda b, d: {"birth": b, "death": d, "years": []}
    im = lambda years: {"birth": None, "death": None, "years": years}
    cases = [("repro", "Proksch, Josef", gm(1794, 1864), "rule1", 1, "r1_status", "accepted"),
             ("repro", "Name, Same", gm(1800, 1870), "", None, "r1_status", "multiple"),
             ("repro", "Person, Band", gm(1850, 1900), "rule1", 4, "r1_status", "accepted"),
             ("repro", "Proksch, Josef", gm(None, 1864), "", None, "r1_status", "no_src_birth"),
             ("repro", "Birth, No", gm(1850, 1900), "", None, "r1_status", "no_mb_birth"),
             ("repro", "Case, Conflict", gm(1800, 1860), "", None, "r1_status", "year_conflict"),
             ("repro", "Person, Late", gm(1800, 1870), "rule1", 11, "r1_status", "accepted"),  # stage 1 rule compares nothing when a death year is missing
             ("IMSLP", "Proksch, Josef", im([1820, 1850]), "rule1", 1, "r1_status", "accepted"),
             ("IMSLP", "Proksch, Josef", im([1780, 1850]), "", None, "r1_status", "work_before_birth"),
             ("IMSLP", "Proksch, Josef", im([]), "", None, "r1_status", "no_src_years"),
             ("repro", "Bainton, Edgar Leslie", gm(1880, 1956), "rule2", 6, "r2_status", "accepted"),
             ("repro", "Dix, Joshua Airlie", gm(1862, 1911), "rule2", 7, "r2_status", "accepted"),
             ("repro", "Girtain IV, Edgar", gm(1950, None), "rule2", 8, "r2_status", "accepted"),
             ("repro", "Knox, Sir John", gm(1800, 1860), "rule2", 9, "r2_status", "accepted"),
             ("repro", "Wood, Henry Joseph", gm(1869, 1944), "rule2", 13, "r2_status", "accepted"),
             ("repro", "Hits, Two Middle", gm(1800, 1860), "", None, "r2_status", "multiple"),
             ("repro", "Ii, Naosuke", gm(1800, 1860), "", None, "r2_status", "no_variant"),
             ("repro", "Beethoven, Ludwig van", gm(1770, 1827), "", None, "r2_status", "no_variant"),
             ("repro", "Bach, J. S.", gm(1685, 1750), "", None, "r2_status", "no_variant")]
    for source, key, src, rule, artist_id, field, expected in cases:
        got = evaluate(source, key, [key, flip_comma_name(key)], src, indexes, groups)
        picked = None if got["artist"] is None else int(got["artist"]["id"])
        check(got["rule"] == rule and picked == artist_id and got[field] == expected, f"规则自检没通过：{key}，得到 {got['rule']}、{picked}、{got[field]}")
    splits = [("Frédéric Chopin", "Chopin, Frédéric", False), ("Ludwig van Beethoven", "Beethoven, Ludwig van", True), ("Eugen d' Albert", "Albert, Eugen d'", True),
              ("Johann Strauss Jr.", "Strauss Jr., Johann", True), ("Francesco D'Ambrosio", "D'Ambrosio, Francesco", True), ("Louis XIII King of France", "France, Louis XIII King of", True)]
    for name, comma, uncertain in splits:
        got_key, why = split_manual(name)
        check(got_key == comma and bool(why) == uncertain, f"拆名字自检没通过：{name} 得到 {got_key}、{why}")
    return len(cases) + len(splits)


# ============================================================================ runs
def run_source(source: str, frames: dict, indexes: dict, non_person: set[int]) -> dict[str, Any]:
    old_name, new_name, stage1_source = SOURCES[source]
    old = read(OUT_DIR / old_name)
    check(list(old.columns) == MAP_COLUMNS, f"{old_name} 的列和阶段 1 不同")
    check(len(old) == EXPECTED[source]["keys"], f"{old_name} 有 {len(old):,} 行")
    excluded = old["source_key"].map(is_excluded)
    check(int(excluded.sum()) == EXPECTED[source]["excluded"], f"{old_name} 的非人名 key 数不对")
    eligible = (old["usable_for_corpus"] != "yes") & ~excluded
    check(int(eligible.sum()) == EXPECTED[source]["eligible"], f"{old_name} 没配上的 key 是 {int(eligible.sum()):,}")
    check((old["override_decision"] == "").all(), f"{old_name} 有人工决定，这个脚本没有处理")

    years = frames[source]
    rows, evaluations, n_same = [], {}, 0
    for rec in old.to_dict("records"):
        key = rec["source_key"]
        src = years[key]
        check(int(rec["n_rows"]) == src["n_rows"], f"{key} 的 n_rows 和原始表不同")
        again = resolve(key, indexes, stage1_source)
        again.update({"_src_years": src["years"]} if source == "IMSLP" else {"src_birth": src["birth"], "src_death": src["death"]})
        apply_flags(again, stage1_source)
        check((again["auto_method"], again["auto_mb_gid"]) == (rec["auto_method"], rec["auto_mb_gid"]),
              f"用现有函数重算 {key} 得到 {again['auto_method']}、{again['auto_mb_gid']}，旧对照表是 {rec['auto_method']}、{rec['auto_mb_gid']}")
        n_same += 1
        new = {**rec, "r2_rule": "", "r2_variant": ""}
        if rec["usable_for_corpus"] != "yes" and not is_excluded(key):
            decision = evaluate(source, key, [key, flip_comma_name(key)], src, indexes, non_person)
            evaluations[key] = decision
            if decision["rule"]:
                accepted_fields(new, decision, source, src)
        rows.append(new)
    frame = pd.DataFrame(rows, columns=MAP_COLUMNS + R2_COLUMNS).fillna("")
    accepted = frame["r2_rule"] != ""
    check(frame.loc[~accepted, MAP_COLUMNS].reset_index(drop=True).equals(old.loc[~accepted.values, MAP_COLUMNS].reset_index(drop=True)), "没有新接受的 key 里有列变了")
    usable_before = old["usable_for_corpus"] == "yes"
    check(not accepted[usable_before.values].any(), "现在 usable 的 key 被改动了")
    return {"old": old, "frame": frame, "evaluations": evaluations, "new_file": new_name, "recomputed": n_same}


def run_manual(indexes: dict, non_person: set[int]) -> dict[str, Any]:
    manual = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda s: s.str.strip())
    check(list(manual.columns) == ["composer_name", "nationality", "birth", "death"] and len(manual) == EXPECTED["manual"]["rows"], "人工核对表的列或行数不对")
    check(manual["composer_name"].is_unique, "人工核对表有重复的名字")
    check(MANUAL_NON_PERSON <= set(manual["composer_name"]) and MANUAL_NAME_ERROR in set(manual["composer_name"]), "人工核对表里找不到预期的非人名行")
    rows, evaluations, uncertain, stage1 = [], {}, [], {}
    for rec in manual.to_dict("records"):
        name = rec["composer_name"]
        comma, why = split_manual(name)
        src = {"birth": to_year(rec["birth"]), "death": to_year(rec["death"]), "years": []}
        if name not in MANUAL_NON_PERSON and name != MANUAL_NAME_ERROR:
            check(normalize(flip_comma_name(comma)).replace("' ", "'") == normalize(name).replace("' ", "'"), f"{name} 拆开再翻回来不是原来的名字：{comma}")
        if why:
            uncertain.append({"name": name, "comma": comma, "why": why})
        if name in MANUAL_NON_PERSON:
            result = {"source_key": name, "method": "excluded_non_person", "n_candidates": 0, "_candidates": []}
        elif name == MANUAL_NAME_ERROR:
            result = {"source_key": name, "method": "unmatched", "n_candidates": 0, "_candidates": [], "unmatched_reason": "name_field_error"}
        else:
            result = resolve(comma, indexes, "GiantMIDI")
        result.update({"src_birth": src["birth"], "src_death": src["death"]})
        apply_flags(result, "GiantMIDI")
        row = result_row(name, 1, result)
        row.update({"r2_rule": "", "r2_variant": "", "source_split_key": comma, "split_uncertain": why})
        stage1[name] = {"usable": row["usable_for_corpus"] == "yes", "gid": row["mb_gid"] if row["usable_for_corpus"] == "yes" else ""}
        if row["usable_for_corpus"] != "yes" and name not in MANUAL_NON_PERSON and name != MANUAL_NAME_ERROR:
            decision = evaluate("manual", comma, [comma, flip_comma_name(comma), name], src, indexes, non_person, use_rule2=not why)
            evaluations[name] = decision
            if decision["rule"]:
                accepted_fields(row, decision, "manual", src)
        rows.append(row)
    return {"manual": manual, "rows": rows, "evaluations": evaluations, "uncertain": uncertain, "stage1": stage1}


def bridge_result(manual: pd.DataFrame) -> dict[str, dict[str, str]]:
    """The old result: name -> key of the authors' list -> its MB match (used only for the comparison in section 7)."""
    keys = sorted(set(piece_list(load_split())["key"]))
    connected, _ = connect_manual(keys, manual)
    authors = read(AUTHORS_MAP).set_index("source_key", drop=False)
    out = {}
    for name in manual["composer_name"]:
        key = connected.get(name, "")
        hit = authors.loc[key] if key else None
        usable = bool(key) and hit["usable_for_corpus"] == "yes"
        out[name] = {"key": key, "excluded": bool(key) and is_excluded(key), "gid": hit["mb_gid"] if usable else "",
                     "mb": f"{hit['mb_name_latin']}（{hit['mb_birth_year']}-{hit['mb_death_year']}）" if usable else ""}
    check(len({v["gid"] for v in out.values() if v["gid"]}) == EXPECTED["manual"]["bridge_gids"], "借桥连出的 usable MB 作曲家不是 1,584 位")
    return out


def sensitivity(source: str, src: dict[str, Any], artist_birth: int, artist_death: int | None) -> dict[str, bool]:
    gap_birth = abs(src["birth"] - artist_birth)
    comparable_death = src["death"] is not None and artist_death is not None
    gap_death = abs(src["death"] - artist_death) if comparable_death else None
    return {"plan_a": not comparable_death and gap_birth > 10,
            "plan_c": gap_birth > 1 or (comparable_death and gap_death > 1),
            "one_pair_far": comparable_death and (gap_birth > 10 or gap_death > 10)}


# ============================================================================ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = ap.parse_args()
    check(args.out_dir.resolve() != OUT_DIR.resolve() and (args.out_dir.resolve() == DEFAULT_OUT_DIR.resolve()
          or not any((args.out_dir / n).exists() for n in OUT_NAMES)), "不覆盖已有的对照表和报告，请用别的 --out-dir")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    assert_normalize_tests()
    n_tests = self_tests()
    print(f"self tests passed: {n_tests}", flush=True)

    judgments = read(JUDGMENTS)
    check(list(judgments.columns) == ["source", "seq", "key", "stage1_reason", "judgment", "mb_candidate", "mb_gid", "cause", "note"], "判断表的列和预期不同")
    check(len(judgments) == 34 and dict(Counter(judgments["judgment"])) == EXPECTED_JUDGMENTS, f"判断表的计数 {dict(Counter(judgments['judgment']))}")

    # ---- source years, read the way stage 1 reads them
    imslp, _, giant = read_sources()
    imslp = imslp.fillna("")
    imslp_years: dict[str, list[int]] = defaultdict(list)
    for composer, raw_year in zip(imslp["Composer"], imslp["Year"]):
        year = first_year(raw_year)
        if year is not None:
            imslp_years[composer].append(year)
    counts = Counter(imslp["Composer"])
    frames: dict[str, dict] = {"IMSLP": {k: {"birth": None, "death": None, "years": imslp_years.get(k, []), "n_rows": n} for k, n in counts.items()}}
    giant = giant.copy()
    giant["source_key"] = giant["surname"].fillna("") + ", " + giant["firstname"].fillna("")
    first: dict[str, tuple] = {}
    for key, birth, death in zip(giant["source_key"], giant["birth"].fillna(""), giant["death"].fillna("")):
        first.setdefault(key, (to_year(birth), to_year(death)))
    giant_counts = Counter(giant["source_key"])
    frames["repro"] = {k: {"birth": first[k][0], "death": first[k][1], "years": [], "n_rows": n} for k, n in giant_counts.items()}

    # ---- MB, through the stage 1 functions
    print("loading MB", flush=True)
    link_ids, artists, aliases, imslp_urls = fetch_mb_data()
    indexes = build_indexes(artists, aliases, imslp_urls)
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.artist_type WHERE name = 'Person'")
        person = cur.fetchall()
        check(len(person) == 1, "artist_type 里 Person 不是一个")
        cur.execute("SELECT id FROM musicbrainz.artist WHERE type IS NOT NULL AND type <> %s", (person[0][0],))
        non_person = {int(r[0]) for r in cur.fetchall()}

        print("running sources", flush=True)
        results = {s: run_source(s, frames, indexes, non_person) for s in SOURCES}
        manual_run = run_manual(indexes, non_person)
        bridge = bridge_result(manual_run["manual"])

        # ---- details for every newly accepted artist
        accepted_rows: dict[str, list[dict[str, Any]]] = {}
        for s, res in results.items():
            accepted_rows[s] = res["frame"][res["frame"]["r2_rule"] != ""].to_dict("records")
        accepted_rows["manual"] = [r for r in manual_run["rows"] if r["r2_rule"]]
        ids = sorted({int(r["mb_artist_id"]) for rows in accepted_rows.values() for r in rows})
        details = artist_details(cur, ids) if ids else {}
        numbers = artist_counts(cur, ids, link_ids["composer"]) if ids else {}
        cur.close()
    finally:
        conn.close()

    # ---- self-checks that need every result
    src_lookup = {s: frames[s] for s in SOURCES}
    src_lookup["manual"] = {r["composer_name"]: {"birth": to_year(r["birth"]), "death": to_year(r["death"]), "years": []} for r in manual_run["manual"].to_dict("records")}
    evaluations = {s: results[s]["evaluations"] for s in SOURCES}
    evaluations["manual"] = manual_run["evaluations"]
    drawn = {}
    for s in SOURCES:
        pop = results[s]["old"]
        pop = pop[(pop["usable_for_corpus"] != "yes") & ~pop["source_key"].map(is_excluded)]
        drawn[s] = random.Random(AUDIT_SEED).sample(sorted(pop["source_key"]), AUDIT_SAMPLE)
    reason_of = {s: {r["source_key"]: r["unmatched_reason"] or r["method"] for r in results[s]["old"].to_dict("records")} for s in SOURCES}
    for rec in judgments.to_dict("records"):
        s = JUDGMENT_SOURCE[rec["source"]]
        check(drawn[s][int(rec["seq"]) - 1] == rec["key"], f"判断表第 {rec['seq']} 号和抽样报告的 key 不同：{rec['key']}")
        check(reason_of[s][rec["key"]] == rec["stage1_reason"], f"判断表 {rec['key']} 的阶段 1 原因和对照表不同")
    judged = {s: {r["key"]: r for r in judgments.to_dict("records") if JUDGMENT_SOURCE[r["source"]] == s} for s in SOURCES}
    not_listed = {s: [k for k in drawn[s] if k not in judged[s]] for s in SOURCES}
    check(sum(len(v) for v in not_listed.values()) == 166, "抽样报告里不在判断表的 key 不是 166 个")

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 阶段 1 修订 r2：两条新规则的验收材料")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 用户 2026-11-18 的原则：每个来源各自和 MB 对齐，用同一套规则函数，但分开跑、分开出对照表；来源之间只在各自配上 MB 之后，按 MB 的作曲家 ID 比较。不能用一个来源的表去帮另一个来源配对。")
    w("")
    w("**这些新对照表还没有验收。** 阶段 3 和 out/bias_chapter/nationality_comparison.md 仍然用旧对照表。这份报告不判断新配对对不对，判断交给聊天里的 Claude 和用户。")
    w("")
    w(f"- 脚本：stage1_composer_alignment_r2.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。")
    w(f"- 新对照表：out/stage1_composer/{SOURCES['IMSLP'][1]}、{SOURCES['repro'][1]}、composer_map_manual_checked.csv。")
    w("")
    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        ["已知答案的例子（不连数据库）", f"{n_tests} 条通过"],
        ["用阶段 1 现有函数重算旧对照表的全部 key，method 和 gid 和旧表相同", "；".join(f"{LABELS[s]} {results[s]['recomputed']:,} 个" for s in SOURCES)],
        ["现在 usable 的 key，以及没有新接受的 key，全部列和旧对照表相同", "；".join(f"{LABELS[s]} {int((results[s]['old']['usable_for_corpus'] == 'yes').sum()):,} 个 usable" for s in SOURCES)],
        ["判断表 34 行的序号、key、阶段 1 原因，和抽样报告的样本相同", f"相同；不在判断表的样本 {sum(len(v) for v in not_listed.values())} 个"],
    ]))
    w("")
    w("## 1. 规则是怎么实现的")
    w("")
    w("只处理现在 usable_for_corpus 不是 yes 的 key，排除非人名。比较都用阶段 1 的 normalize（去重音、不分大小写），比 MB 的 name、sort_name、alias。候选只算类型是 Person 或没标类型的 artist。")
    w("")
    w("- **规则一：** 和来源名字完全相同的 artist 只有一位，而且年份核对通过。")
    w("- **规则二：** 下面四种写法各生成\"名 姓\"和\"姓, 名\"两种形式，全部写法对上的 artist 合起来只有一位，而且年份核对通过。写法不组合使用。")
    w("  - drop_middle：去掉中间名。第一个名本身是首字母的不用（\"Bach, J. S.\" 不会变成 \"J. Bach\"）。")
    w("  - first_initial：第一个名写成首字母，其余照留。**只用在至少有两个名的 key 上**：只有一个名时写成 \"J. Smith\" 太容易对上别人，这是实现时的取舍。")
    w(f"  - drop_prefix：去掉 {'、'.join(sorted(PREFIX_WORDS))}。")
    w(f"  - drop_suffix：去掉 {'、'.join(sorted(SUFFIX_WORDS | SUFFIX_ROMAN))}。罗马数字只认大写。")
    w("- **年份，复现表和人工核对表：** 两边都要有出生年，再用阶段 1 的 year_conflict 函数：出生年和卒年都相差超过 10 年才算冲突；**任一边没有卒年时，这个函数不比较，直接算不冲突**。影响见第 6 节。")
    w("- **年份，IMSLP：** 用阶段 1 的 first_year 从每行 Year 取年份，最早的一年不能早于 MB 出生年。MB 没有出生年或一个年份都解析不出的不接受。")
    w("- 新接受的行：method 和 match_step 写 r2_rule1 或 r2_rule2，confidence 写 low（还没验收），usable_for_corpus 写 yes；auto_method、auto_mb_gid、unmatched_reason 保留阶段 1 的结果。")
    w("")

    # ---- C1
    w("## 2. 新接受的数量和没接受的原因")
    w("")
    w("### 2.1 新接受")
    w("")
    table = []
    for s in LABELS:
        rows = accepted_rows[s]
        for rule in RULE_NAMES:
            part = [r for r in rows if r["r2_rule"] == rule]
            table.append([LABELS[s], RULE_NAMES[rule], f"{len(part):,}", "不适用" if s == "manual" else f"{sum(int(r['n_rows']) for r in part):,}"])
        table.append([LABELS[s], "合计", f"{len(rows):,}", "不适用" if s == "manual" else f"{sum(int(r['n_rows']) for r in rows):,}"])
    table_c1 = md_table(["来源", "规则", "新接受的 key", "行"], table)
    w(table_c1)
    w("")
    w("两条规则都能接受的 key 记规则一：" + "；".join(f"{LABELS[s]} {sum(1 for e in evaluations[s].values() if e['both'])} 个" for s in LABELS) + "。")
    w("")
    w("规则二按写法：")
    w("")
    table = []
    for s in LABELS:
        tally: Counter = Counter()
        for r in accepted_rows[s]:
            if r["r2_rule"] == "rule2":
                tally["+".join(sorted({t.split(":")[0] for t in r["r2_variant"].split("; ")}))] += 1
        for variant, n in tally.most_common():
            table.append([LABELS[s], "、".join(VARIANT_NAMES[v] for v in variant.split("+")), n])
    w(md_table(["来源", "写法", "key"], table))
    w("")
    w("### 2.2 每条规则的结果")
    w("")
    w("分母是这个来源现在没配上的全部 key，两条规则各算一遍，所以规则二这一列也包括规则一已经接受的 key。")
    w("")
    table = []
    n_rows_of = {s: {k: frames[s][k]["n_rows"] for k in frames[s]} for s in SOURCES}
    for s in LABELS:
        for code, title in (("r1_status", "规则一"), ("r2_status", "规则二")):
            tally, weight = Counter(), Counter()
            for key, e in evaluations[s].items():
                tally[e[code]] += 1
                weight[e[code]] += n_rows_of[s][key] if s != "manual" else 0
            for status, n in tally.most_common():
                table.append([LABELS[s], title, STATUS[status], f"{n:,}", "不适用" if s == "manual" else f"{weight[status]:,}"])
            table.append([LABELS[s], title, "合计", f"{sum(tally.values()):,}", "不适用" if s == "manual" else f"{sum(weight.values()):,}"])
    table_reason = md_table(["来源", "规则", "结果", "key", "行"], table)
    w(table_reason)
    w("")
    w("### 2.3 对上不止一位的 key：候选有几位")
    w("")
    table = []
    for s in LABELS:
        for code, n_code, title in (("r1_status", "r1_n", "规则一"), ("r2_status", "r2_n", "规则二")):
            values = [e[n_code] for e in evaluations[s].values() if e[code] == "multiple"]
            if values:
                buckets = Counter("2" if v == 2 else "3" if v == 3 else "4 到 5" if v <= 5 else "6 到 10" if v <= 10 else "11 以上" for v in values)
                table.append([LABELS[s], title, f"{len(values):,}", buckets["2"], buckets["3"], buckets["4 到 5"], buckets["6 到 10"], buckets["11 以上"], max(values)])
    w(md_table(["来源", "规则", "key", "2 位", "3 位", "4 到 5 位", "6 到 10 位", "11 位以上", "最多"], table))
    w("")
    w("### 2.4 新接受的 key 和同来源另一个 key 配到同一位 MB 作曲家")
    w("")
    table = []
    for s in SOURCES:
        gid_keys: dict[str, list[str]] = defaultdict(list)
        frame = results[s]["frame"]
        for key, gid, usable in zip(frame["source_key"], frame["mb_gid"], frame["usable_for_corpus"]):
            if usable == "yes":
                gid_keys[gid].append(key)
        for r in accepted_rows[s]:
            if len(gid_keys[r["mb_gid"]]) > 1:
                table.append([LABELS[s], r["source_key"], "；".join(k for k in gid_keys[r["mb_gid"]] if k != r["source_key"]), r["mb_name_latin"], r["r2_rule"]])
    gid_keys_manual: dict[str, list[str]] = defaultdict(list)
    for r in manual_run["rows"]:
        if r["usable_for_corpus"] == "yes":
            gid_keys_manual[str(r["mb_gid"])].append(r["source_key"])
    for r in accepted_rows["manual"]:
        if len(gid_keys_manual[r["mb_gid"]]) > 1:
            table.append([LABELS["manual"], r["source_key"], "；".join(k for k in gid_keys_manual[r["mb_gid"]] if k != r["source_key"]), r["mb_name_latin"], r["r2_rule"]])
    w(f"共 {len(table)} 个。可能是同一个人的两种写法，也可能有一个配错。")
    w("")
    if table:
        w(md_table(["来源", "新接受的 key", "同一位 MB 作曲家的另一个 key", "MB 名字", "规则"], table))
        w("")

    # ---- C2
    w("## 3. 和判断表核对")
    w("")
    w("判断表 validation/unmatched_audit_judgments.csv 是聊天里的 Claude 凭名字、生卒年和曲目知识写的，没有逐个查证。人工核对表不在抽样报告里，判断表没有它的样本，这一节不适用。")
    w("")
    for s in SOURCES:
        frame = results[s]["frame"].set_index("source_key")
        w(f"### 3.{1 if s == 'IMSLP' else 2} {LABELS[s]}")
        w("")
        w("判断为\"是、很可能\"的 key：")
        w("")
        table, right, wrong, missed = [], 0, 0, 0
        for key, rec in judged[s].items():
            if rec["judgment"] not in ("是", "很可能"):
                continue
            e = evaluations[s][key]
            got = frame.at[key, "mb_gid"] if e["rule"] else ""
            if e["rule"]:
                same = got == rec["mb_gid"]
                right += same
                wrong += not same
                table.append([rec["seq"], key, rec["judgment"], rec["mb_candidate"], e["rule"], e["variant"], "相同" if same else f"不同：{got}", ""])
            else:
                missed += 1
                table.append([rec["seq"], key, rec["judgment"], rec["mb_candidate"], "没配上", "", "", f"规则一：{STATUS[e['r1_status']]}；规则二：{STATUS[e['r2_status']]}"])
        w(md_table(["序号", "key", "判断", "判断表写的 MB 作曲家", "规则", "写法", "gid 和判断表", "没配上的原因"], table))
        w("")
        w(f"配上且 gid 相同 **{right}** 个，配上但 gid 不同 **{wrong}** 个，没配上 **{missed}** 个。")
        w("")
        rows = [[key, e["rule"], e["variant"], frame.at[key, "mb_name_latin"], f"{frame.at[key, 'mb_birth_year']}-{frame.at[key, 'mb_death_year']}", frame.at[key, "mb_gid"]]
                for key, e in ((k, evaluations[s][k]) for k in not_listed[s]) if e["rule"]]
        w(f"判断为\"MB 里没有这个人\"的 {len(not_listed[s])} 个 key 里，新规则配上了 **{len(rows)}** 个（这些可能是配错）：")
        w("")
        w(md_table(["key", "规则", "写法", "MB 名字", "MB 生卒年", "gid"], rows) if rows else "（没有）")
        w("")
        rows = [[rec["seq"], key, rec["judgment"], rec["mb_candidate"], evaluations[s][key]["rule"], frame.at[key, "mb_name_latin"], frame.at[key, "mb_gid"], "相同" if frame.at[key, "mb_gid"] == rec["mb_gid"] else "判断表没写或不同"]
                for key, rec in judged[s].items() if rec["judgment"] in ("可能", "无法判断") and evaluations[s][key]["rule"]]
        w(f"判断为\"可能、无法判断\"的 key 里，新规则配上了 **{len(rows)}** 个：")
        w("")
        w(md_table(["序号", "key", "判断", "判断表写的 MB 作曲家", "规则", "配到的 MB 名字", "gid", "gid 和判断表"], rows) if rows else "（没有）")
        w("")

    # ---- C3
    w("## 4. 抽样（每个来源、每条规则最多 30 个，种子 20261119）")
    w("")
    w("不判断对错。来源的年份：IMSLP 是最早和最晚的作品年份，另外两个来源是生卒年。作品数括号里是 composer 关系的作品数。")
    w("")
    no = 0
    for s in LABELS:
        for rule in RULE_NAMES:
            part = sorted((r for r in accepted_rows[s] if r["r2_rule"] == rule), key=lambda r: r["source_key"])
            no += 1
            picked = random.Random(SAMPLE_SEED).sample(part, min(SAMPLE_N, len(part)))
            w(f"### 4.{no} {LABELS[s]}，{RULE_NAMES[rule]}（新接受 {len(part):,} 个，列 {len(picked)} 个）")
            w("")
            table = []
            for i, r in enumerate(picked, 1):
                src = src_lookup[s][r["source_key"]]
                if s == "IMSLP":
                    years = f"{min(src['years'])}-{max(src['years'])}"
                elif s == "repro":
                    years = f"{'' if src['birth'] is None else src['birth']}-{'' if src['death'] is None else src['death']}"
                else:
                    raw = manual_run["manual"].set_index("composer_name").loc[r["source_key"]]
                    years = f"{raw['birth']}-{raw['death']}"
                d = details[int(r["mb_artist_id"])]
                works, composer, recordings = numbers[int(r["mb_artist_id"])]
                table.append([i, r["source_key"], years, "" if s == "manual" else r["n_rows"], d["name"], d["type"], d["years"], d["area"], f"{works:,}（{composer:,}）", f"{recordings:,}", d["gid"], r["r2_rule"], r["r2_variant"]])
            w(md_table(["序号", "来源的名字", "来源的年份", "n_rows", "MB 名字", "类型", "MB 生卒年", "area", "作品数", "录音数", "gid", "规则", "写法"], table) if table else "（没有）")
            w("")

    # ---- C4
    w("## 5. 覆盖率")
    w("")
    w("分母和现有报告相同：作曲家 key 排除非人名，行也排除非人名。\"现在\"是旧对照表；人工核对表的\"现在\"是 out/bias_chapter/nationality_comparison.md 借桥连出的结果，\"加上新规则后\"是这次用它自己的名字、不借桥的结果。")
    w("")
    table = []
    for s in SOURCES:
        old = results[s]["old"]
        frame = results[s]["frame"]
        keep = ~old["source_key"].map(is_excluded)
        den_k, den_r = int(keep.sum()), int(old.loc[keep, "n_rows"].astype(int).sum())
        check(den_r == EXPECTED[s]["rows"], f"{s} 的行分母是 {den_r:,}")
        now_k = int(((old["usable_for_corpus"] == "yes") & keep).sum())
        now_r = int(old.loc[(old["usable_for_corpus"] == "yes") & keep, "n_rows"].astype(int).sum())
        new_k = int(((frame["usable_for_corpus"] == "yes") & keep.values).sum())
        new_r = int(frame.loc[(frame["usable_for_corpus"] == "yes") & keep.values, "n_rows"].astype(int).sum())
        table.append([LABELS[s], f"{den_k:,}", f"{now_k:,}（{pct(now_k, den_k)}）", f"{new_k:,}（{pct(new_k, den_k)}）", f"{den_r:,}", f"{now_r:,}（{pct(now_r, den_r)}）", f"{new_r:,}（{pct(new_r, den_r)}）"])
    den_m = EXPECTED["manual"]["rows"] - len(MANUAL_NON_PERSON)
    check(den_m == EXPECTED["manual"]["denominator"], "人工核对表的分母不是 2,783")
    now_m = sum(1 for v in bridge.values() if v["gid"] and not v["excluded"])
    stage1_m = sum(1 for n, v in manual_run["stage1"].items() if v["usable"] and n not in MANUAL_NON_PERSON)
    new_m = sum(1 for r in manual_run["rows"] if r["usable_for_corpus"] == "yes" and r["source_key"] not in MANUAL_NON_PERSON)
    table.append([LABELS["manual"], f"{den_m:,}", f"{now_m:,}（{pct(now_m, den_m)}）", f"{new_m:,}（{pct(new_m, den_m)}）", "不适用", "不适用", "不适用"])
    table_c4 = md_table(["来源", "作曲家分母", "现在 usable 作曲家", "加上新规则后 usable 作曲家", "行分母", "现在 usable 行", "加上新规则后 usable 行"], table)
    w(table_c4)
    w("")
    w(f"人工核对表用自己的名字、只跑阶段 1 现有规则：usable **{stage1_m:,}** 位（{pct(stage1_m, den_m)}）；再加两条新规则：**{new_m:,}** 位（{pct(new_m, den_m)}）。")
    w("")

    # ---- sensitivity
    w("## 6. 年份口径的敏感性")
    w("")
    w("这次按 prompt 原文用阶段 1 现有的年份冲突规则。下面只统计，**没有改变上面的结果**。")
    w("")
    w("- 方案 A：任一边没有卒年时，出生年相差超过 10 年就不接受。")
    w("- 方案 C：能比的年份每一对都不能相差超过 1 年（阶段 1 核实 alias 的标准）。")
    w("")
    table, listed = [], []
    for s in ("repro", "manual"):
        for rule in RULE_NAMES:
            part = [r for r in accepted_rows[s] if r["r2_rule"] == rule]
            flags = []
            for r in part:
                d = evaluations[s][r["source_key"]]["artist"]
                f = sensitivity(s, src_lookup[s][r["source_key"]], d["begin_date_year"], d["end_date_year"])
                flags.append(f)
                if f["plan_a"]:
                    src = src_lookup[s][r["source_key"]]
                    listed.append([LABELS[s], r["source_key"], r["r2_rule"], f"{src['birth']}-{'' if src['death'] is None else src['death']}", d["name"], f"{d['begin_date_year']}-{'' if d['end_date_year'] is None else d['end_date_year']}", d["gid"]])
            table.append([LABELS[s], RULE_NAMES[rule], f"{len(part):,}", sum(f["plan_a"] for f in flags), sum(f["plan_c"] for f in flags), sum(f["one_pair_far"] for f in flags)])
    w(md_table(["来源", "规则", "现在接受", "方案 A 下不接受", "方案 C 下不接受", "生卒年都能比，有一对相差超过 10 年（现行规则和方案 A 都接受）"], table))
    w("")
    w(f"方案 A 下不接受的 {len(listed)} 个（全部）：")
    w("")
    w(md_table(["来源", "key", "规则", "来源生卒年", "MB 名字", "MB 生卒年", "gid"], listed) if listed else "（没有）")
    w("")
    early = sum(1 for r in accepted_rows["IMSLP"] if r["src_share_before_birth_plus_5"] not in ("",) and float(r["src_share_before_birth_plus_5"]) > 0.3)
    w(f"IMSLP 只查最早年份不早于 MB 出生年。新接受的 {len(accepted_rows['IMSLP']):,} 个 key 里，有 **{early}** 个超过 30% 的作品年份早于 MB 出生年加 5 年（阶段 1 对这种情况只标记 year_conflict）。")
    w("")

    # ---- manual table
    w("## 7. 人工核对表：拆名字，以及和借桥结果的比较")
    w("")
    w("### 7.1 怎么拆")
    w("")
    w("阶段 1 的 imslp_url 和 sort_name 两步要\"姓, 名\"，所以把\"名 姓\"拆开：最后一个词当姓，其余当名；最后一个词是 Jr.、Sr.、II 这类后缀时，它和前一个词一起当姓。d'、van 这类前缀留在名的后面，和 IMSLP 的写法相同（\"Albert, Eugen d'\"）。翻回\"名 姓\"后和原来的名字相同（脚本断言）。")
    w("")
    w("姓是几个词的（例如 Ralph Vaughan Williams）从名字本身看不出来，会拆错。拆错只影响 imslp_url 和 sort_name 两步，name 和 alias 两步用的是完整的名字，不受影响；规则二的写法可能生成错的形式。")
    w("")
    w(f"下面 {len(manual_run['uncertain'])} 个名字拆不确定，**这些名字不用规则二**：")
    w("")
    w(md_table(["名字", "拆成", "为什么不确定"], [[u["name"], u["comma"], u["why"]] for u in manual_run["uncertain"]]))
    w("")
    both_same, diff, only_bridge, only_new = [], [], [], []
    manual_rows = {r["source_key"]: r for r in manual_run["rows"]}
    raw_manual = manual_run["manual"].set_index("composer_name")
    for name, old in bridge.items():
        if old["excluded"] or name in MANUAL_NON_PERSON:
            continue
        new = manual_rows[name]
        new_gid = str(new["mb_gid"]) if new["usable_for_corpus"] == "yes" else ""
        years = f"{raw_manual.at[name, 'birth']}-{raw_manual.at[name, 'death']}"
        how = new["r2_rule"] or new["method"]
        new_text = f"{new['mb_name_latin']}（{'' if new['mb_birth_year'] is None else new['mb_birth_year']}-{'' if new['mb_death_year'] is None else new['mb_death_year']}）" if new_gid else ""
        if old["gid"] and new_gid and old["gid"] == new_gid:
            both_same.append(name)
        elif old["gid"] and new_gid:
            diff.append([name, years, old["mb"], old["gid"], new_text, new_gid, how])
        elif old["gid"]:
            only_bridge.append([name, years, old["mb"], old["gid"], new["method"], STATUS.get(evaluations["manual"].get(name, {}).get("r1_status", ""), ""), STATUS.get(evaluations["manual"].get(name, {}).get("r2_status", ""), "")])
        elif new_gid:
            only_new.append([name, years, new_text, new_gid, how, new["r2_variant"]])
    w("### 7.2 和借桥结果的比较")
    w("")
    w(md_table(["情况", "人数"], [["两边都配上，MB 作曲家相同", f"{len(both_same):,}"], ["两边都配上，MB 作曲家不同", len(diff)], ["只有借桥配上", len(only_bridge)], ["只有这次配上", len(only_new)]]))
    w("")
    w(f"**两边配到不同 MB 作曲家的 {len(diff)} 位：**")
    w("")
    w(md_table(["名字", "人工核对表生卒年", "借桥配到", "借桥 gid", "这次配到", "这次 gid", "这次的方法"], diff) if diff else "（没有）")
    w("")
    w(f"**只有借桥配上的 {len(only_bridge)} 位：**")
    w("")
    w(md_table(["名字", "人工核对表生卒年", "借桥配到", "借桥 gid", "这次阶段 1 的 method", "规则一的结果", "规则二的结果"], only_bridge) if only_bridge else "（没有）")
    w("")
    w(f"**只有这次配上的 {len(only_new)} 位：**")
    w("")
    w(md_table(["名字", "人工核对表生卒年", "这次配到", "这次 gid", "方法", "写法"], only_new) if only_new else "（没有）")
    w("")

    text = "\n".join(L) + "\n"
    check(not any("—" in ln for ln in text.split("\n") if not ln.startswith("| ")), "报告的说明文字里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")

    # ---- write everything only after all checks
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for s in SOURCES:
        path = args.out_dir / results[s]["new_file"]
        results[s]["frame"].to_csv(path, index=False, encoding="utf-8-sig")
        back = read(path)
        check(back.equals(results[s]["frame"].astype(str).reset_index(drop=True)), f"{path.name} 写出后读回来不同")
        old = results[s]["old"]
        keep = old["usable_for_corpus"] == "yes"
        check(back.loc[keep.values, MAP_COLUMNS].reset_index(drop=True).equals(old.loc[keep, MAP_COLUMNS].reset_index(drop=True)), f"{path.name} 里现在 usable 的 key 有列不同")
        check(not (back.loc[keep.values, R2_COLUMNS] != "").any().any(), f"{path.name} 里现在 usable 的 key 有 r2 标记")
    write_csv(args.out_dir / "composer_map_manual_checked.csv", manual_run["rows"], MAP_COLUMNS + R2_COLUMNS + MANUAL_EXTRA)
    report = args.out_dir / "stage1_r2_report.md"
    report.write_text(text, encoding="utf-8")
    check(report.read_text(encoding="utf-8") == text, "报告写出后读回来不同")
    print(f"wrote {report} ({report.stat().st_size:,} bytes); script sha {script_sha}")
    for s in LABELS:
        print(s, "accepted", Counter(r["r2_rule"] for r in accepted_rows[s]))


if __name__ == "__main__":
    main()
