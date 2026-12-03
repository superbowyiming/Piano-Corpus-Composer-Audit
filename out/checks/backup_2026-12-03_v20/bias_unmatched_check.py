"""Purpose A (corpus bias chapter): read-only check of the composer layer.

Questions:
  A. no_artist keys (IMSLP, GiantMIDI, n_rows >= 5): does MB have a similar name (spelling)?
  B. artist_without_works keys: exact-name MB artists without composer works (rule too strict?).
  C. Nationality: GiantMIDI src_nationality vs MB, and matched vs unmatched composers.

Read-only: reads out/stage1_composer/composer_map_*.csv, out/stage3_composer/composer_master.csv,
raw/imslp_piano_solo.csv, raw/full_music_pieces.tsv and the local MusicBrainz database.
Writes exactly one file: out/bias_chapter/unmatched_check.md. Adopts no match.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from rapidfuzz import fuzz, process

from stage1_composer_alignment import (
    ALIAS_GIANTMIDI_TOLERANCE,
    DB_CONFIG,
    IMSLP_EARLY_MARGIN,
    IMSLP_LATE_MARGIN,
    first_year,
    flip_comma_name,
    normalize,
)

BASE_DIR = Path(__file__).resolve().parent
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"
MASTER_PATH = BASE_DIR / "out" / "stage3_composer" / "composer_master.csv"
RAW_DIR = BASE_DIR / "raw"
OUT_DIR = BASE_DIR / "out" / "bias_chapter"
OUT_FILE = OUT_DIR / "unmatched_check.md"

MIN_ROWS = 5  # A: only no_artist keys with n_rows >= 5
RATIO_CUTOFF = 88  # A1: rapidfuzz fuzz.ratio on normalized strings
YEAR_TOLERANCE = ALIAS_GIANTMIDI_TOLERANCE  # GiantMIDI: |src - mb| <= 1 counts as agreeing (stage 1 alias rule)
CHUNK = 64  # queries per cdist call

# Numbers given by the user; the script stops if the stage-1 maps disagree.
EXPECTED_AWW = {"IMSLP": (588, 2360), "GiantMIDI": (2003, 10160)}

TIER_OK, TIER_CONFLICT, TIER_NA = "年份一致", "年份冲突", "没法比"
TIERS = [TIER_OK, TIER_CONFLICT, TIER_NA]
TIER_RANK = {TIER_OK: 0, TIER_NA: 1, TIER_CONFLICT: 2}  # best tier of a key: agree > not comparable > conflict

# C2: GiantMIDI nationality adjective -> MB nationality_approx values.
# "strict": today's country plus the subdivisions kept as-is in composer_master (England, Flanders, ...).
# "historical": additionally counted as agreeing in the lenient rate (former states that contained the country).
NATIONALITY_MAP: dict[str, tuple[list[str], list[str]]] = {
    "German": (["Germany"], ["East Germany", "West Germany"]),
    "French": (["France"], []),
    "American": (["United States"], []),
    "Italian": (["Italy"], []),
    "British": (["United Kingdom", "England", "Scotland", "Wales", "Northern Ireland"], []),
    "Austrian": (["Austria"], []),
    "Spanish": (["Spain", "País Vasco", "Galicia"], []),
    "Russian": (["Russia"], ["Soviet Union"]),
    "Danish": (["Denmark"], []),
    "Belgian": (["Belgium", "Flanders", "Wallonie"], []),
    "Polish": (["Poland"], []),
    "Hungarian": (["Hungary"], []),
    "Swedish": (["Sweden"], []),
    "Norwegian": (["Norway"], []),
    "Brazilian": (["Brazil"], []),
    "Portuguese": (["Portugal"], []),
    "Swiss": (["Switzerland"], []),
    "Finnish": (["Finland"], []),
    "Canadian": (["Canada", "Québec"], []),
    "Ukrainian": (["Ukraine"], ["Soviet Union"]),
    "Czech": (["Czechia"], ["Czechoslovakia"]),
    "Mexican": (["Mexico"], []),
    "Japanese": (["Japan"], []),
    "Romanian": (["Romania"], []),
    "Irish": (["Ireland", "Northern Ireland"], []),
    "Australian": (["Australia"], []),
    "Dutch": (["Netherlands", "Kingdom of the Netherlands"], []),
    "Croatian": (["Croatia"], ["Yugoslavia"]),
    "Serbian": (["Serbia"], ["Yugoslavia"]),
    "Armenian": (["Armenia"], ["Soviet Union"]),
    "Scottish": (["Scotland", "United Kingdom"], []),
    "Latvian": (["Latvia"], ["Soviet Union"]),
    "Turkish": (["Türkiye"], []),
    "Greek": (["Greece"], []),
    "Chinese": (["China"], []),
    "Lithuanian": (["Lithuania"], ["Soviet Union"]),
    "Uruguayan": (["Uruguay"], []),
    "Estonian": (["Estonia"], ["Soviet Union"]),
    "Bulgarian": (["Bulgaria"], []),
    "Chilean": (["Chile"], []),
    "Peruvian": (["Peru"], []),
    "Israeli": (["Israel"], []),
    "Albanian": (["Albania"], []),
    "Slovenian": (["Slovenia"], ["Yugoslavia"]),
    "Georgian": (["Georgia"], ["Soviet Union"]),
    "Haitian": (["Haiti"], []),
    "Belarusian": (["Belarus"], ["Soviet Union"]),
    "Iranian": (["Iran"], []),
    "Indian": (["India"], []),
}
MAP_COVERAGE_MIN = 0.95


# ============================================================================ helpers
def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def yt(value) -> str:
    """Year as an integer string, or empty."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return ""
    return str(int(value))


def pct(a: int, b: int) -> str:
    return f"{a / b * 100:.2f}%" if b else "n/a"


def md_table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in rows:
        lines.append("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |")
    return "\n".join(lines)


def int_or_none(text: str):
    text = (text or "").strip()
    return int(text) if re.fullmatch(r"-?\d+", text) else None


def given_tokens(text: str) -> list[str]:
    return [t for t in re.sub(r"[.\-,']", " ", normalize(text)).split() if t]


def token_match(a: str, b: str) -> bool:
    if a == b:
        return True
    if len(a) == 1 and b.startswith(a) or len(b) == 1 and a.startswith(b):
        return True  # initial
    if min(len(a), len(b)) >= 3 and (a.startswith(b) or b.startswith(a)):
        return True  # prefix variant: Johann / Johannes, Alex / Alexander
    return False


def given_compatible(src: list[str], mb: list[str]) -> bool:
    """Same surname assumed. First given names must correspond; at most one extra (middle) name on either side."""
    if not src or not mb or abs(len(src) - len(mb)) > 1:
        return False
    short, long_ = (src, mb) if len(src) <= len(mb) else (mb, src)
    if not token_match(short[0], long_[0]):
        return False
    i = 1
    for token in short[1:]:
        while i < len(long_) and not token_match(token, long_[i]):
            i += 1
        if i == len(long_):
            return False
        i += 1
    return True


GIVEN_TESTS = [
    (["j"], ["john"], True),
    (["john"], ["john", "william"], True),
    (["john", "w"], ["john", "william"], True),
    (["johann"], ["johannes"], True),
    (["john"], ["james"], False),
    (["john", "william", "henry"], ["john"], False),
    (["william", "john"], ["john"], False),
    (["al"], ["alexander"], False),
]


def tier_giantmidi(sb, sd, mb, md) -> str:
    pairs = [(s, m) for s, m in ((sb, mb), (sd, md)) if s is not None and m is not None]
    if not pairs:
        return TIER_NA
    return TIER_CONFLICT if any(abs(s - m) > YEAR_TOLERANCE for s, m in pairs) else TIER_OK


def tier_imslp(years: list[int], mb, md) -> str:
    if not years or (mb is None and md is None):
        return TIER_NA
    low = mb + IMSLP_EARLY_MARGIN if mb is not None else None
    high = md + IMSLP_LATE_MARGIN if md is not None else None
    outside = [y for y in years if (low is not None and y < low) or (high is not None and y > high)]
    return TIER_CONFLICT if outside else TIER_OK


# ============================================================================ data
def load_sources():
    maps = {}
    for source, name in (("IMSLP", "composer_map_imslp.csv"), ("GiantMIDI", "composer_map_giantmidi.csv")):
        m = pd.read_csv(STAGE1_DIR / name, dtype=str, keep_default_na=False)
        m["n"] = m["n_rows"].astype(int)
        maps[source] = m

    imslp = pd.read_csv(RAW_DIR / "imslp_piano_solo.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False)
    years_by_key: dict[str, list[int]] = defaultdict(list)
    for composer, year in zip(imslp["Composer"], imslp["Year"]):
        y = first_year(year)
        if y is not None:
            years_by_key[composer].append(y)
    m = maps["IMSLP"]
    for key, ymin, ymax in zip(m["source_key"], m["src_year_first_min"], m["src_year_first_max"]):
        ys = years_by_key.get(key, [])
        got = (str(min(ys)), str(max(ys))) if ys else ("", "")
        assert got == (ymin, ymax), f"IMSLP src_year_first mismatch for {key!r}: {got} vs {(ymin, ymax)}"

    giant = pd.read_csv(RAW_DIR / "full_music_pieces.tsv", sep="\t", dtype=str, keep_default_na=False)
    giant["key"] = giant["surname"] + ", " + giant["firstname"]
    per_key = giant.groupby("key").agg(
        nationality=("nationality", "first"), birth=("birth", "first"), death=("death", "first"),
        n_nat=("nationality", "nunique"), n_birth=("birth", "nunique"), n_death=("death", "nunique"),
    )
    assert (per_key[["n_nat", "n_birth", "n_death"]] == 1).all().all(), "GiantMIDI key with several nat/birth/death"
    assert set(maps["GiantMIDI"]["source_key"]) == set(per_key.index), "GiantMIDI map keys differ from raw keys"
    master = pd.read_csv(MASTER_PATH, dtype=str, keep_default_na=False)
    return maps, years_by_key, per_key, master


def fetch_mb():
    connection = psycopg2.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cur:
            cur.execute(
                "SELECT id FROM musicbrainz.link_type WHERE name = 'composer' "
                "AND entity_type0 = 'artist' AND entity_type1 = 'work'"
            )
            ids = [r[0] for r in cur.fetchall()]
            assert len(ids) == 1, f"composer link_type not unique: {ids}"
            composer_id = ids[0]
            cur.execute("SELECT id, name FROM musicbrainz.artist_type")
            types = {r[1]: r[0] for r in cur.fetchall()}
            assert "Person" in types, f"artist_type Person missing: {types}"
            cur.execute(
                """
                SELECT a.id, a.gid::text, a.name, a.sort_name, a.begin_date_year, a.end_date_year,
                       t.name AS type_name, COALESCE(c.n, 0) AS n_composer_works, COALESCE(w.n, 0) AS n_any_work
                FROM musicbrainz.artist AS a
                LEFT JOIN musicbrainz.artist_type AS t ON t.id = a.type
                LEFT JOIN (
                    SELECT law.entity0 AS aid, COUNT(DISTINCT law.entity1) AS n
                    FROM musicbrainz.l_artist_work AS law JOIN musicbrainz.link AS l ON l.id = law.link
                    WHERE l.link_type = %s GROUP BY law.entity0
                ) AS c ON c.aid = a.id
                LEFT JOIN (
                    SELECT entity0 AS aid, COUNT(DISTINCT entity1) AS n
                    FROM musicbrainz.l_artist_work GROUP BY entity0
                ) AS w ON w.aid = a.id
                """,
                (composer_id,),
            )
            artists = pd.DataFrame(
                cur.fetchall(),
                columns=["id", "gid", "name", "sort_name", "birth", "death", "type", "n_composer_works", "n_any_work"],
            )
            cur.execute("SELECT artist, name, sort_name FROM musicbrainz.artist_alias")
            aliases = pd.DataFrame(cur.fetchall(), columns=["artist", "name", "sort_name"])
    finally:
        connection.close()
    artists["birth"] = artists["birth"].astype("Int64")
    artists["death"] = artists["death"].astype("Int64")
    return composer_id, artists, aliases


def artist_years(row) -> tuple:
    b, d = row["birth"], row["death"]
    return (None if pd.isna(b) else int(b), None if pd.isna(d) else int(d))


# ============================================================================ A
def part_a(maps, years_by_key, per_key, artists, aliases, log):
    pool = artists[(artists["n_composer_works"] > 0) & (artists["type"].isna() | (artists["type"] == "Person"))]
    pool_ids = set(pool["id"])
    strings: dict[str, set[int]] = defaultdict(set)
    surname_index: dict[str, list[tuple[list[str], int, str]]] = defaultdict(list)

    def add(text, aid):
        if not isinstance(text, str) or not text.strip():
            return
        n = normalize(text)
        strings[n].add(aid)
        if text.count(",") == 1:
            fam, giv = text.split(",", 1)
            fam_n = normalize(fam)
            toks = given_tokens(giv)
            if fam_n and toks:
                surname_index[fam_n].append((toks, aid, text))

    for aid, name, sort_name in zip(pool["id"], pool["name"], pool["sort_name"]):
        add(name, aid)
        add(sort_name, aid)
    al = aliases[aliases["artist"].isin(pool_ids)]
    for aid, name, sort_name in zip(al["artist"], al["name"], al["sort_name"]):
        add(name, aid)
        add(sort_name, aid)
    choice_list = list(strings.keys())
    choice_ids = [strings[c] for c in choice_list]
    log(f"A: MB pool artists {len(pool):,}, distinct strings {len(choice_list):,}")
    by_id = pool.set_index("id")

    results = {}
    scope_info = {}
    for source in ("IMSLP", "GiantMIDI"):
        m = maps[source]
        na = m[m["unmatched_reason"] == "no_artist"]
        scope = na[na["n"] >= MIN_ROWS].reset_index(drop=True)
        scope_info[source] = (len(scope), int(scope["n"].sum()), len(na), int(na["n"].sum()),
                              int((~scope["source_key"].str.contains(",")).sum()))
        queries, owner = [], []
        for i, key in enumerate(scope["source_key"]):
            forms = {normalize(key)}
            if "," in key:
                forms.add(normalize(flip_comma_name(key)))
            for f in forms:
                queries.append(f)
                owner.append(i)
        pair_score: dict[tuple[int, int], tuple[float, str]] = {}
        t0 = time.time()
        for start in range(0, len(queries), CHUNK):
            block = queries[start:start + CHUNK]
            mat = process.cdist(block, choice_list, scorer=fuzz.ratio, score_cutoff=RATIO_CUTOFF,
                                workers=-1, dtype=np.uint8)
            qi, ci = np.nonzero(mat)
            for q, c in zip(qi, ci):
                score = float(mat[q, c])
                i = owner[start + q]
                for aid in choice_ids[c]:
                    prev = pair_score.get((i, aid))
                    if prev is None or prev[0] < score:
                        pair_score[(i, aid)] = (score, choice_list[c])
        log(f"A {source}: {len(scope):,} keys, {len(queries):,} query strings, ratio pass {time.time() - t0:.0f}s, "
            f"{len(pair_score):,} pairs >= {RATIO_CUTOFF}")

        cands_by_key: dict[int, dict[int, tuple[int, str]]] = defaultdict(dict)
        for (i, aid), (score, matched) in pair_score.items():
            cands_by_key[i][aid] = (1, matched)
        for i, key in enumerate(scope["source_key"]):
            if "," not in key:
                continue
            fam, giv = key.split(",", 1)
            src_toks = given_tokens(giv)
            for toks, aid, text in surname_index.get(normalize(fam), []):
                if aid not in cands_by_key[i] and given_compatible(src_toks, toks):
                    cands_by_key[i][aid] = (2, text)

        records = []
        for i, key in enumerate(scope["source_key"]):
            n = int(scope.at[i, "n"])
            src_forms = {normalize(key), normalize(flip_comma_name(key))}
            for aid, (cat, matched) in cands_by_key.get(i, {}).items():
                a = by_id.loc[aid]
                mb_b, mb_d = artist_years(a)
                if source == "GiantMIDI":
                    sb, sd = int_or_none(per_key.at[key, "birth"]), int_or_none(per_key.at[key, "death"])
                    tier = tier_giantmidi(sb, sd, mb_b, mb_d)
                    src_years = f"{yt(sb)}-{yt(sd)}"
                else:
                    ys = years_by_key.get(key, [])
                    tier = tier_imslp(ys, mb_b, mb_d)
                    src_years = f"{min(ys)}-{max(ys)}" if ys else ""
                if (i, aid) in pair_score:
                    score = pair_score[(i, aid)][0]
                else:
                    mb_strings = [normalize(a["name"]), normalize(a["sort_name"]), normalize(matched)]
                    score = max(fuzz.ratio(s, t) for s in src_forms for t in mb_strings)
                records.append({
                    "source_key": key, "n_rows": n, "category": cat, "tier": tier, "mb_gid": a["gid"],
                    "mb_name": a["name"], "mb_sort_name": a["sort_name"], "mb_type": a["type"] if isinstance(a["type"], str) else "",
                    "mb_years": f"{yt(mb_b)}-{yt(mb_d)}", "src_years": src_years, "score": round(score, 1),
                    "n_composer_works": int(a["n_composer_works"]), "matched": matched,
                    "mb_full": mb_b is not None and mb_d is not None,
                })
        results[source] = (scope, pd.DataFrame(records))
    return results, scope_info, len(pool), len(choice_list)


def best_tier(tiers) -> str:
    return min(tiers, key=lambda t: TIER_RANK[t])


def key_level(scope: pd.DataFrame, rec: pd.DataFrame, categories) -> pd.DataFrame:
    if rec.empty:
        return pd.DataFrame(columns=["source_key", "n_rows", "tier", "n_ok"])
    r = rec[rec["category"].isin(categories)]
    r = r.assign(ok_full=(r["tier"] == TIER_OK) & r["mb_full"])
    g = r.groupby("source_key").agg(tier=("tier", best_tier), n_ok=("tier", lambda s: int((s == TIER_OK).sum())),
                                    n_cand=("mb_gid", "nunique"), n_ok_full=("ok_full", "sum"))
    g = g.join(scope.set_index("source_key")["n"].rename("n_rows"))
    return g.reset_index()


# ============================================================================ B
def part_b(maps, years_by_key, per_key, artists, aliases, log):
    out = {}
    needed: dict[str, set[str]] = {}
    for source in ("IMSLP", "GiantMIDI"):
        m = maps[source]
        aww = m[m["unmatched_reason"] == "artist_without_works"]
        exp = EXPECTED_AWW[source]
        got = (len(aww), int(aww["n"].sum()))
        assert got == exp, f"{source} artist_without_works {got} != expected {exp}"
        for key in aww["source_key"]:
            forms = {normalize(key)}
            if "," in key:
                forms.add(normalize(flip_comma_name(key)))
            needed[(source, key)] = forms
    all_forms = set().union(*needed.values())
    hit: dict[str, set[int]] = defaultdict(set)
    for aid, name, sort_name in zip(artists["id"], artists["name"], artists["sort_name"]):
        for t in (name, sort_name):
            n = normalize(t)
            if n in all_forms:
                hit[n].add(aid)
    for aid, name, sort_name in zip(aliases["artist"], aliases["name"], aliases["sort_name"]):
        for t in (name, sort_name):
            if isinstance(t, str):
                n = normalize(t)
                if n in all_forms:
                    hit[n].add(aid)
    by_id = artists.set_index("id")
    for source in ("IMSLP", "GiantMIDI"):
        m = maps[source]
        aww = m[m["unmatched_reason"] == "artist_without_works"]
        records = []
        for key, n in zip(aww["source_key"], aww["n"]):
            ids = set().union(*(hit.get(f, set()) for f in needed[(source, key)]))
            assert ids, f"{source} {key!r}: no exact MB artist found (stage 1 said artist_without_works)"
            for aid in ids:
                a = by_id.loc[aid]
                assert int(a["n_composer_works"]) == 0, f"{source} {key!r}: candidate {a['gid']} has composer works"
                mb_b, mb_d = artist_years(a)
                if source == "GiantMIDI":
                    sb, sd = int_or_none(per_key.at[key, "birth"]), int_or_none(per_key.at[key, "death"])
                    tier, src_years = tier_giantmidi(sb, sd, mb_b, mb_d), f"{yt(sb)}-{yt(sd)}"
                else:
                    ys = years_by_key.get(key, [])
                    tier, src_years = tier_imslp(ys, mb_b, mb_d), (f"{min(ys)}-{max(ys)}" if ys else "")
                records.append({
                    "source_key": key, "n_rows": int(n), "n_candidates": len(ids), "tier": tier, "mb_gid": a["gid"],
                    "mb_name": a["name"], "mb_type": a["type"] if isinstance(a["type"], str) else "(空)",
                    "mb_years": f"{yt(mb_b)}-{yt(mb_d)}", "src_years": src_years, "n_any_work": int(a["n_any_work"]),
                    "mb_full": mb_b is not None and mb_d is not None,
                })
        out[source] = pd.DataFrame(records)
        log(f"B {source}: {aww.shape[0]} keys, {len(records)} candidate rows")
    return out


# ============================================================================ C
def nationality_dist(keys: pd.DataFrame, top: int) -> list[list]:
    """keys: columns nat, n. Returns rows [rank, value, keys, key share, rows, row share]."""
    tk, tr = len(keys), int(keys["n"].sum())
    g = keys.groupby("nat").agg(k=("n", "size"), r=("n", "sum")).sort_values(["k", "r"], ascending=False)
    rows = []
    for i, (val, row) in enumerate(g.head(top).iterrows(), 1):
        rows.append([i, val, f"{int(row.k):,}", pct(int(row.k), tk), f"{int(row.r):,}", pct(int(row.r), tr)])
    return rows


def unknown_line(keys: pd.DataFrame) -> str:
    u = keys[keys["nat"] == "unknown"]
    return (f"unknown：{len(u):,}/{len(keys):,} 个 key（{pct(len(u), len(keys))}），"
            f"{int(u['n'].sum()):,}/{int(keys['n'].sum()):,} 行（{pct(int(u['n'].sum()), int(keys['n'].sum()))}）")


def known_share_rows(groups: dict[str, pd.DataFrame], values: list[str]) -> list[list]:
    rows = []
    for v in values:
        row = [v]
        for name, df in groups.items():
            known = df[df["nat"] != "unknown"]
            k = int((known["nat"] == v).sum())
            row.append(f"{pct(k, len(known))}")
        rows.append(row)
    rows.append(["（去掉 unknown 后的 key 数，即分母）"] + [f"{int((df['nat'] != 'unknown').sum()):,}" for df in groups.values()])
    return rows


# ============================================================================ main
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", help="test run: write the report here instead of out/bias_chapter/unmatched_check.md")
    args = parser.parse_args()
    t_start = time.time()
    messages: list[str] = []

    def log(msg):
        print(msg, flush=True)
        messages.append(msg)

    for src, mb, expected in GIVEN_TESTS:
        assert given_compatible(src, mb) == expected, f"given_compatible test failed: {src} {mb}"
    log(f"given_compatible tests: {len(GIVEN_TESTS)}/{len(GIVEN_TESTS)} passed")
    script_sha = sha8(Path(__file__))
    maps, years_by_key, per_key, master = load_sources()
    composer_id, artists, aliases = fetch_mb()
    log(f"MB: composer link_type id {composer_id}; artists {len(artists):,}; aliases {len(aliases):,}")

    a_results, scope_info, n_pool, n_strings = part_a(maps, years_by_key, per_key, artists, aliases, log)
    b_results = part_b(maps, years_by_key, per_key, artists, aliases, log)

    # ---------------- C data
    gm = maps["GiantMIDI"].copy()
    gm["nat"] = gm["source_key"].map(per_key["nationality"])
    nat_master = master.set_index("mb_gid")["nationality_approx"]
    usable = gm[gm["usable_for_corpus"] == "yes"].copy()
    usable["nationality_approx"] = usable["mb_gid"].map(nat_master)
    assert usable["nationality_approx"].notna().all(), "usable GiantMIDI gid missing from composer_master"
    rel = usable[(usable["nationality_approx"] != "") & (usable["nat"] != "unknown")].copy()
    adj_counts = rel["nat"].value_counts()
    mapped_keys = int(rel["nat"].isin(NATIONALITY_MAP).sum())
    coverage = mapped_keys / len(rel)
    assert coverage >= MAP_COVERAGE_MIN, f"nationality map covers only {coverage:.2%}"
    for adj, (strict, hist) in NATIONALITY_MAP.items():
        assert not set(strict) & set(hist)
    rel["mapped"] = rel["nat"].isin(NATIONALITY_MAP)
    rel["strict_ok"] = [nat in NATIONALITY_MAP and a in NATIONALITY_MAP[nat][0]
                        for nat, a in zip(rel["nat"], rel["nationality_approx"])]
    rel["lenient_ok"] = [nat in NATIONALITY_MAP and a in NATIONALITY_MAP[nat][0] + NATIONALITY_MAP[nat][1]
                         for nat, a in zip(rel["nat"], rel["nationality_approx"])]
    all_mb_values = sorted(set(rel["nationality_approx"]))

    imslp = maps["IMSLP"].copy()
    imslp_excluded = imslp["method"] == "excluded_non_person"
    imslp["nat"] = imslp["source_key"].map(per_key["nationality"])

    # ---------------- report
    L: list[str] = []
    w = L.append
    w("# 作曲家层只读检查：没配上的作曲家和国籍")
    w("")
    w("**服务于：用途 A（语料库偏差分析：会议论文，也是博士论文的语料库章节）。**")
    w("")
    w(f"- 生成脚本：bias_unmatched_check.py，SHA-256 前 8 位 **{script_sha}**（项目根目录，只读）。")
    w(f"- 生成日期：{time.strftime('%Y-%m-%d')}；运行耗时约 {time.time() - t_start:.0f} 秒（写报告前）。")
    w("- 读的文件：out/stage1_composer/composer_map_imslp.csv、composer_map_giantmidi.csv，"
      "out/stage3_composer/composer_master.csv，raw/imslp_piano_solo.csv，raw/full_music_pieces.tsv，本地 MusicBrainz 库。")
    w("- 只写这一个文件。没有改任何匹配，没有采用任何候选；下面的候选都只是\"可能\"，没有人工核对过。")
    w("- 规范化用阶段 1 的同一个函数（stage1_composer_alignment.normalize 和 flip_comma_name，直接导入）；"
      f"年份规则用阶段 1 的常量：GiantMIDI 相差不超过 {YEAR_TOLERANCE} 年算一致；"
      f"IMSLP 要求该作曲家每个 src_year_first 都落在 MB 生年 + {IMSLP_EARLY_MARGIN} 到卒年 + {IMSLP_LATE_MARGIN} 之间"
      "（MB 卒年为空只看下限，生年为空只看上限）。")
    w("- 三档的定义：")
    w(f"  - {TIER_OK}：两边至少有一对年份实际比过，而且都不冲突。")
    w(f"  - {TIER_CONFLICT}：比过，至少一个不符合上面的条件。")
    w(f"  - {TIER_NA}：来源没有年份，或 MB 没有任何年份，或两边的年份对不上同一项（例如来源只有生年、MB 只有卒年）。")
    w(f"  - 一个 key 有几个候选时，key 的档取最好的那个：{TIER_OK} 优先，其次 {TIER_NA}，最后 {TIER_CONFLICT}。")
    w("- 运行记录：")
    for msg in messages:
        w(f"  - {msg}")
    w("")

    # ======== A
    w("## A. 拼写：no_artist 的作曲家在 MB 里有没有名字相近的人")
    w("")
    w("### A.0 范围和做法")
    w("")
    rows = []
    for source in ("IMSLP", "GiantMIDI"):
        k, r, ka, ra, nocomma = scope_info[source]
        rows.append([source, f"{ka:,}", f"{ra:,}", f"{k:,}", f"{r:,}", pct(r, ra), nocomma])
    w(md_table(["来源", "no_artist 全部 key", "no_artist 全部行", f"范围内 key（n_rows >= {MIN_ROWS}）", "范围内行",
                "范围内行占 no_artist 全部行", "范围内不含逗号的 key"], rows))
    w("")
    w(f"- MB 一侧：名下至少有一个 composer 关系作品、类型是 Person 或为空的 artist，共 {n_pool:,} 个；"
      f"比它们的 name、sort_name 和全部 alias（name 和 sort_name），规范化后去重 {n_strings:,} 个字符串。")
    w("- 来源一侧：key 原样（\"姓, 名\"）和翻转后（\"名 姓\"）两种写法都比，取最高分。")
    w(f"- 第 1 类，整个名字很像：rapidfuzz 的 fuzz.ratio（不是 token_set_ratio）>= {RATIO_CUTOFF}。")
    w("- 第 2 类，姓完全相同、名字是缩写或另一种写法：MB 一侧取含一个逗号的 sort_name 或 alias（\"姓, 名\"），"
      "规范化后的姓和来源 key 逗号前的部分完全相同，名字逐词比较。规则（脚本里的 given_compatible，8 条单元测试）：")
    w("  - 名字的词数最多差 1（多一个或少一个中间名）；")
    w("  - 第一个名字必须对应，其余的词按顺序对应；")
    w("  - 两个词\"对应\"指：完全相同；或一方只有首字母且和另一方开头相同（J 对 John）；"
      "或较短的一方至少 3 个字母、是另一方的开头（Johann 对 Johannes，Alex 对 Alexander）；")
    w("  - 句点、连字符、撇号当作空格，所以 \"J.-B.\" 和 \"J. B.\" 一样。")
    w("  - 读不到的另一种写法：完全不同的拼法（Pyotr 对 Peter、Wilhelm 对William）不算第 2 类，只能靠第 1 类的 ratio。")
    w("- 同一对（key, MB artist）两类都符合的，只算第 1 类。下表里一个 key 可以同时出现在两类（有第 1 类候选，也有另一个第 2 类候选）；"
      "\"两类合计\"按 key 去重，取所有候选里最好的档。")
    w("- 范围内不含逗号的 key 没法分出姓，只参加第 1 类。")
    w("")

    w("### A.1 每个来源、每一类、每一档的 key 数和行数")
    w("")
    a_union = {}
    for source in ("IMSLP", "GiantMIDI"):
        scope, rec = a_results[source]
        k_all, r_all = len(scope), int(scope["n"].sum())
        rows = []
        for label, cats in (("第 1 类：整个名字很像", [1]), ("第 2 类：姓相同、名字缩写或变体", [2]), ("两类合计（按 key 去重）", [1, 2])):
            kl = key_level(scope, rec, cats)
            if cats == [1, 2]:
                a_union[source] = kl
            for tier in TIERS:
                sub = kl[kl["tier"] == tier]
                rows.append([label, tier, f"{len(sub):,}", pct(len(sub), k_all), f"{int(sub['n_rows'].sum()):,}",
                             pct(int(sub["n_rows"].sum()), r_all)])
            rows.append([label, "有候选的合计", f"{len(kl):,}", pct(len(kl), k_all), f"{int(kl['n_rows'].sum()):,}",
                         pct(int(kl["n_rows"].sum()), r_all)])
        w(f"**{source}**（范围内 {k_all:,} 个 key、{r_all:,} 行；百分比的分母是范围内）")
        w("")
        w(md_table(["类", "档", "key", "占范围 key", "行", "占范围行"], rows))
        w("")
        kl = a_union[source]
        ok = kl[kl["tier"] == TIER_OK]
        multi = ok[ok["n_ok"] > 1]
        w(f"- {TIER_OK}的 {len(ok):,} 个 key 里，有不止一个年份一致候选的 {len(multi):,} 个（{int(multi['n_rows'].sum()):,} 行），"
          "这些即使采用也要人工挑。")
        full = ok[ok["n_ok_full"] > 0]
        w(f"- {TIER_OK}的 {len(full):,} 个 key（{int(full['n_rows'].sum()):,} 行）至少有一个一致候选的 MB 生年和卒年都有；"
          f"其余 {len(ok) - len(full):,} 个只靠 MB 的一个年份。")
        if not rec.empty:
            pc = rec.groupby("category").size()
            w(f"- 候选对（key, MB artist）数：第 1 类 {int(pc.get(1, 0)):,}，第 2 类 {int(pc.get(2, 0)):,}。")
        w("")

    w(f"### A.2 \"{TIER_OK}\"的 key，按行数列前 50")
    w("")
    w("每个 key 只列一个候选：年份一致的候选里分数最高的（并列取 MB 作品数多的）。\"一致候选数\"大于 1 的要人工挑。"
      "类：1 = 整个名字很像，2 = 姓相同、名字缩写或变体。分数是 fuzz.ratio（规范化后，两种写法取最高）。"
      "\"命中的 MB 字符串\"是实际比上的那个字符串：第 1 类是规范化后的形式（可能是 alias，所以会和 MB 名字不一样），"
      "第 2 类是 MB 的\"姓, 名\"原文。\"来源年份\"：IMSLP 是该作曲家 src_year_first 的最小到最大，GiantMIDI 是自带的生卒年。")
    w("")
    for source in ("IMSLP", "GiantMIDI"):
        scope, rec = a_results[source]
        kl = a_union[source]
        ok_keys = kl[kl["tier"] == TIER_OK].sort_values(["n_rows", "source_key"], ascending=[False, True])
        rows = []
        for _, k in ok_keys.head(50).iterrows():
            c = rec[(rec["source_key"] == k["source_key"]) & (rec["tier"] == TIER_OK)]
            c = c.sort_values(["score", "n_composer_works"], ascending=False).iloc[0]
            rows.append([k["source_key"], k["n_rows"], c["mb_name"], c["matched"], c["mb_gid"], c["src_years"],
                         c["mb_years"], c["score"], c["category"], int(k["n_ok"]), c["n_composer_works"]])
        w(f"**{source}**（共 {len(ok_keys):,} 个）")
        w("")
        w(md_table(["来源 key", "行数", "候选 MB 名字", "命中的 MB 字符串", "gid", "来源年份", "MB 生卒", "分数", "类",
                    "一致候选数", "MB composer 作品数"], rows))
        w("")

    w(f"### A.3 \"{TIER_NA}\"的 key，按行数列前 30")
    w("")
    w("每个 key 列分数最高的候选（并列取 MB 作品数多的）。")
    w("")
    for source in ("IMSLP", "GiantMIDI"):
        scope, rec = a_results[source]
        kl = a_union[source]
        na_keys = kl[kl["tier"] == TIER_NA].sort_values(["n_rows", "source_key"], ascending=[False, True])
        rows = []
        for _, k in na_keys.head(30).iterrows():
            c = rec[rec["source_key"] == k["source_key"]].sort_values(["score", "n_composer_works"], ascending=False).iloc[0]
            rows.append([k["source_key"], k["n_rows"], c["mb_name"], c["matched"], c["mb_gid"], c["src_years"] or "（无）",
                         c["mb_years"], c["score"], c["category"], int(k["n_cand"]), c["n_composer_works"]])
        w(f"**{source}**（共 {len(na_keys):,} 个）")
        w("")
        w(md_table(["来源 key", "行数", "候选 MB 名字", "命中的 MB 字符串", "gid", "来源年份", "MB 生卒", "分数", "类",
                    "候选数", "MB composer 作品数"], rows))
        w("")

    # ======== B
    w("## B. 规则太严：artist_without_works")
    w("")
    w("阶段 1 的 unmatched_reason = artist_without_works：MB 里有名字精确相同（规范化后比 name、sort_name、alias）的 artist，"
      "但这些 artist 名下都没有 composer 关系的作品，所以没采用。这里重新按同一个规范化函数在 MB 里找回这些 artist"
      "（脚本断言：每个 key 都找得到，找到的都没有 composer 作品）。年份按 A 的办法分三档。"
      "\"MB 任意作品关系数\"是该 artist 在 l_artist_work 里任何关系（作词、改编、演奏等）连到的作品数，只作参考。")
    w("")
    w(md_table(["来源", "key", "行"], [[s, f"{EXPECTED_AWW[s][0]:,}", f"{EXPECTED_AWW[s][1]:,}"] for s in EXPECTED_AWW]))
    w("")
    w("（和用户给的数字一致，脚本断言过。）")
    w("")
    b_keylevel = {}
    for source in ("IMSLP", "GiantMIDI"):
        rec = b_results[source]
        k_all, r_all = EXPECTED_AWW[source]
        kl = rec.groupby("source_key").agg(n_rows=("n_rows", "first"), n_candidates=("n_candidates", "first"),
                                           tier=("tier", best_tier),
                                           n_ok=("tier", lambda s: int((s == TIER_OK).sum()))).reset_index()
        b_keylevel[source] = kl
        w(f"### B.{1 if source == 'IMSLP' else 2} {source}")
        w("")
        cand_dist = kl["n_candidates"].value_counts().sort_index()
        w("候选个数：" + "；".join(f"{int(n)} 个候选 {int(c):,} 个 key" for n, c in cand_dist.items()) + "。")
        w("")
        type_counts = rec.groupby("mb_type").size().sort_values(ascending=False)
        w("候选的 MB 类型（按候选计）：" + "；".join(f"{t} {int(c):,}" for t, c in type_counts.items()) + "。")
        w("")
        rows = []
        for single_label, sub_all in (("只有 1 个候选", kl[kl["n_candidates"] == 1]), ("有 2 个以上候选", kl[kl["n_candidates"] > 1]),
                                      ("合计", kl)):
            for tier in TIERS:
                sub = sub_all[sub_all["tier"] == tier]
                rows.append([single_label, tier, f"{len(sub):,}", pct(len(sub), k_all), f"{int(sub['n_rows'].sum()):,}",
                             pct(int(sub["n_rows"].sum()), r_all)])
        w(md_table(["候选个数", "档", "key", "占全部 key", "行", "占全部行"], rows))
        w("")
        one_ok = kl[(kl["n_candidates"] == 1) & (kl["tier"] == TIER_OK)].sort_values(["n_rows", "source_key"],
                                                                                      ascending=[False, True])
        full_keys = set(rec.loc[rec["mb_full"], "source_key"])
        one_ok_full = one_ok[one_ok["source_key"].isin(full_keys)]
        w(f"只有一个候选且年份一致的 {len(one_ok):,} 个 key 里，MB 生年和卒年都有的 {len(one_ok_full):,} 个"
          f"（{int(one_ok_full['n_rows'].sum()):,} 行）；其余只靠 MB 的一个年份。")
        w("")
        w(f"**只有一个候选且年份一致，按行数前 50**（共 {len(one_ok):,} 个 key、{int(one_ok['n_rows'].sum()):,} 行）")
        w("")
        rows = []
        for _, k in one_ok.head(50).iterrows():
            c = rec[rec["source_key"] == k["source_key"]].iloc[0]
            rows.append([k["source_key"], k["n_rows"], c["mb_name"], c["mb_gid"], c["mb_type"], c["src_years"],
                         c["mb_years"], c["n_any_work"]])
        w(md_table(["来源 key", "行数", "MB 名字", "gid", "MB 类型", "来源年份", "MB 生卒", "MB 任意作品关系数"], rows))
        w("")

    # ======== C
    w("## C. 国籍：配上的和没配上的是不是不一样")
    w("")
    w("### C.1 GiantMIDI 的 src_nationality 取值")
    w("")
    gk = gm[["nat", "n"]]
    n_values = gk["nat"].nunique()
    w(f"全部 {len(gk):,} 个 GiantMIDI 作曲家 key（{int(gk['n'].sum()):,} 行），src_nationality 共 {n_values} 种取值"
      f"（每个 key 只有一个值，脚本断言过）。按 key 数排，前 100（不足 100 种，全部列出）：")
    w("")
    w(md_table(["名次", "src_nationality", "key", "占 key", "行", "占行"], nationality_dist(gk, 100)))
    w("")

    w("### C.2 可靠性：src_nationality 和 MB 的国家是否一致")
    w("")
    w(f"范围：GiantMIDI 里 usable_for_corpus = yes、composer_master 的 nationality_approx 非空、src_nationality 不是 unknown 的作曲家 key，"
      f"共 **{len(rel):,}** 个 key、{int(rel['n'].sum()):,} 行。（用户估计约 4,459 个；实际是 {len(rel):,}。）"
      "\"MB 的国家\"用阶段 3 总表的 nationality_approx（Country 原样；保留的 9 个 Subdivision 原样；其他上溯到国家）。")
    w("")
    w(f"对照表覆盖这个范围里出现的 {adj_counts.size} 种取值中的 {int(rel['nat'].drop_duplicates().isin(NATIONALITY_MAP).sum())} 种，"
      f"按 key 覆盖 {pct(mapped_keys, len(rel))}（要求 >= {MAP_COVERAGE_MIN:.0%}）。没进对照表的 key 都算不一致。")
    w("")
    w("对照表（请检查）。\"严格\"列是今天的国家和总表原样保留的地区；\"宽松另加\"列是已不存在、但包含该国的国家，只在宽松口径里算一致：")
    w("")
    rows = []
    for adj in adj_counts.index:
        strict, hist = NATIONALITY_MAP.get(adj, ([], []))
        rows.append([adj, f"{int(adj_counts[adj]):,}", "; ".join(strict) or "（未映射）", "; ".join(hist)])
    w(md_table(["src_nationality", "范围内 key", "严格：算一致的 nationality_approx", "宽松另加"], rows))
    w("")
    w("范围内出现过的 nationality_approx 全部取值（检查对照表有没有漏）：" + "、".join(all_mb_values) + "。")
    w("")
    rows = []
    for label, col in (("严格", "strict_ok"), ("宽松（加历史国家）", "lenient_ok")):
        ok = rel[rel[col]]
        rows.append([label, f"{len(ok):,}/{len(rel):,}", pct(len(ok), len(rel)),
                     f"{int(ok['n'].sum()):,}/{int(rel['n'].sum()):,}", pct(int(ok["n"].sum()), int(rel["n"].sum()))])
    w(md_table(["口径", "一致 key", "按 key", "一致行", "按行"], rows))
    w("")
    bad = rel[~rel["lenient_ok"]]
    combos = bad.groupby(["nat", "nationality_approx"]).agg(k=("n", "size"), r=("n", "sum")).sort_values(
        ["k", "r"], ascending=False).head(20)
    w(f"宽松口径下不一致的 {len(bad):,} 个 key 里，最多的 20 种组合：")
    w("")
    rows = [[i, nat, a, f"{int(v.k):,}", f"{int(v.r):,}"] for i, ((nat, a), v) in enumerate(combos.iterrows(), 1)]
    w(md_table(["名次", "src_nationality", "MB nationality_approx", "key", "行"], rows))
    w("")
    ex = bad[bad["nat"] == "British"].sort_values("n", ascending=False).head(10)
    if len(ex):
        w("例：src_nationality = British 而 MB 不是英国的、行数最多的 10 位：" +
          "；".join(f"{k}（{a}，{n} 行）" for k, a, n in zip(ex["source_key"], ex["nationality_approx"], ex["n"])) + "。")
        w("")

    w("### C.3 GiantMIDI：配上的和没配上的，src_nationality 分布")
    w("")
    groups = {
        "usable": gm[gm["usable_for_corpus"] == "yes"],
        "没配上（method = unmatched）": gm[gm["method"] == "unmatched"],
        "其中 no_artist": gm[gm["unmatched_reason"] == "no_artist"],
    }
    other = gm[(gm["usable_for_corpus"] != "yes") & (gm["method"] != "unmatched")]
    w("分组：usable = usable_for_corpus 为 yes；没配上 = method 为 unmatched（no_artist、artist_without_works、"
      f"name_mismatch_candidate 三种原因）；no_artist 是没配上的一部分。另有 {len(other):,} 个 key（{int(other['n'].sum()):,} 行）"
      "两组都不算：alias_unverified、ambiguous_unresolved、excluded_non_person，分布见下面一行。")
    w("")
    w("其他（两组都不算）的方法：" + "；".join(f"{m} {c:,}" for m, c in other["method"].value_counts().items()) + "。")
    w("")
    for name, df in groups.items():
        w(f"**{name}**：{len(df):,} 个 key、{int(df['n'].sum()):,} 行。{unknown_line(df[['nat', 'n']])}。")
        w("")
        w(md_table(["名次", "src_nationality", "key", "占 key", "行", "占行"], nationality_dist(df[["nat", "n"]], 25)))
        w("")
    top_vals = list(groups["usable"]["nat"][groups["usable"]["nat"] != "unknown"].value_counts().head(15).index)
    w("**去掉 unknown 后各组的占比（按 key）**，取 usable 组最多的 15 种，方便横向比较：")
    w("")
    w(md_table(["src_nationality"] + list(groups.keys()), known_share_rows(groups, top_vals)))
    w("")
    w("同一张表按行算：")
    w("")
    rows = []
    for v in top_vals:
        row = [v]
        for df in groups.values():
            known = df[df["nat"] != "unknown"]
            row.append(pct(int(known.loc[known["nat"] == v, "n"].sum()), int(known["n"].sum())))
        rows.append(row)
    rows.append(["（去掉 unknown 后的行数，即分母）"]
                + [f"{int(df.loc[df['nat'] != 'unknown', 'n'].sum()):,}" for df in groups.values()])
    w(md_table(["src_nationality"] + list(groups.keys()), rows))
    w("")

    w("### C.4 IMSLP：从 GiantMIDI 借 src_nationality")
    w("")
    w("IMSLP 的 Composer 和 GiantMIDI 的\"surname, firstname\"同格式，按 key 字符串完全相同连接（不做规范化）。")
    w("")
    ig = {
        "usable": imslp[imslp["usable_for_corpus"] == "yes"],
        "没配上（method = unmatched）": imslp[imslp["method"] == "unmatched"],
        "其中 no_artist": imslp[imslp["unmatched_reason"] == "no_artist"],
    }
    rows = []
    for name, df in ig.items():
        miss = df[df["nat"].isna()]
        unk = df[df["nat"] == "unknown"]
        rows.append([name, f"{len(df):,}", f"{int(df['n'].sum()):,}",
                     f"{len(miss):,}（{pct(len(miss), len(df))}）", f"{int(miss['n'].sum()):,}（{pct(int(miss['n'].sum()), int(df['n'].sum()))}）",
                     f"{len(unk):,}（{pct(len(unk), len(df))}）"])
    w(md_table(["组", "key", "行", "借不到的 key（GiantMIDI 没有这个 key）", "借不到的行", "借到但是 unknown 的 key"], rows))
    w("")
    w(f"IMSLP 全部 {len(imslp):,} 个 key 里借不到的 {int(imslp['nat'].isna().sum()):,} 个；"
      f"排除项 {int(imslp_excluded.sum())} 个不在上面三组里。")
    w("")
    for name, df in ig.items():
        d = df[df["nat"].notna()][["nat", "n"]]
        w(f"**{name}，借到的部分**：{len(d):,} 个 key、{int(d['n'].sum()):,} 行。{unknown_line(d)}。")
        w("")
        w(md_table(["名次", "src_nationality", "key", "占 key", "行", "占行"], nationality_dist(d, 25)))
        w("")
    ig_b = {k: v[v["nat"].notna()] for k, v in ig.items()}
    w("**去掉 unknown 和借不到的之后各组的占比（按 key）**，取 usable 组最多的 15 种：")
    w("")
    top_i = list(ig_b["usable"]["nat"][ig_b["usable"]["nat"] != "unknown"].value_counts().head(15).index)
    w(md_table(["src_nationality"] + list(ig_b.keys()), known_share_rows(ig_b, top_i)))
    w("")

    # ======== D
    w("## D. 结论")
    w("")
    concl_rows = []
    for source in ("IMSLP", "GiantMIDI"):
        a_ok = a_union[source][a_union[source]["tier"] == TIER_OK]
        b_ok = b_keylevel[source][(b_keylevel[source]["n_candidates"] == 1) & (b_keylevel[source]["tier"] == TIER_OK)]
        b_ok_any = b_keylevel[source][b_keylevel[source]["tier"] == TIER_OK]
        concl_rows.append([source, f"{len(a_ok):,} 个、{int(a_ok['n_rows'].sum()):,} 行",
                           f"{len(b_ok):,} 个、{int(b_ok['n_rows'].sum()):,} 行",
                           f"{len(b_ok_any):,} 个、{int(b_ok_any['n_rows'].sum()):,} 行",
                           f"{len(a_ok) + len(b_ok_any):,} 个、{int(a_ok['n_rows'].sum()) + int(b_ok_any['n_rows'].sum()):,} 行"])
    w("算出来的上限（年份一致的才算；A 和 B 的 key 不重叠，可以相加）：")
    w("")
    w(md_table(["来源", "A：拼写，年份一致", "B：只有 1 个候选且年份一致", "B：年份一致（含多候选）", "最多（A + B 含多候选）"],
               concl_rows))
    w("")
    # numbers for the conclusion
    den = {}
    for source in ("IMSLP", "GiantMIDI"):
        m = maps[source]
        den[source] = int(m.loc[m["method"] != "excluded_non_person", "n"].sum())
    assert den == {"IMSLP": 53825, "GiantMIDI": 212614}, f"source row denominators changed: {den}"
    up = {}
    for source in ("IMSLP", "GiantMIDI"):
        a_ok = a_union[source][a_union[source]["tier"] == TIER_OK]
        b_ok = b_keylevel[source][b_keylevel[source]["tier"] == TIER_OK]
        scope_k, scope_r = scope_info[source][0], scope_info[source][1]
        no_cand = scope_k - len(a_union[source])
        no_cand_r = scope_r - int(a_union[source]["n_rows"].sum())
        up[source] = (len(a_ok) + len(b_ok), int(a_ok["n_rows"].sum()) + int(b_ok["n_rows"].sum()), no_cand, no_cand_r,
                      scope_k, scope_r)
    gk_known = {name: df[df["nat"] != "unknown"] for name, df in groups.items()}

    def share(df, v, by_rows):
        if by_rows:
            return pct(int(df.loc[df["nat"] == v, "n"].sum()), int(df["n"].sum()))
        return pct(int((df["nat"] == v).sum()), len(df))

    gu, gn = gk_known["usable"], gk_known["没配上（method = unmatched）"]
    ik_known = {name: df[df["nat"] != "unknown"] for name, df in ig_b.items()}
    iu, inn = ik_known["usable"], ik_known["没配上（method = unmatched）"]
    unk = {name: (int((df["nat"] == "unknown").sum()), len(df)) for name, df in groups.items()}

    # Claude's reading of names (not computed): IMSLP A keys that look like a different person.
    imslp_a_doubtful = ["Hellemans, Thomas", "Kram, Richard", "Köhne, Michael", "Chevalet, Albert", "Alwens, Charles",
                        "Junck, Christian", "Pasquil, Justin", "Anderson, Ezra", "Haslinger, Carl", "Noll, Jürgen",
                        "Costa, Marius"]
    imslp_a_ok_keys = set(a_union["IMSLP"].loc[a_union["IMSLP"]["tier"] == TIER_OK, "source_key"])
    assert set(imslp_a_doubtful) <= imslp_a_ok_keys, "doubtful-name list no longer matches the IMSLP A list"
    g_full = a_union["GiantMIDI"][(a_union["GiantMIDI"]["tier"] == TIER_OK) & (a_union["GiantMIDI"]["n_ok_full"] > 0)]

    w("**算出来的（来自上面各节的表）：**")
    w("")
    for source in ("IMSLP", "GiantMIDI"):
        k, r, nc, ncr, sk, sr = up[source]
        w(f"- {source}：按 A 和 B，年份一致的最多 {k:,} 个 key、{r:,} 行，占来源全部行（排除项不计入，{den[source]:,} 行）的 "
          f"{pct(r, den[source])}。A 的范围（no_artist、n_rows >= {MIN_ROWS}）里，{nc:,}/{sk:,} 个 key（{ncr:,}/{sr:,} 行，"
          f"{pct(ncr, sr)}）用两类办法在 MB 里一个相近的名字都找不到。")
    w(f"- GiantMIDI 的 src_nationality 和 MB 的国家，在能比的 {len(rel):,} 个作曲家里按 key 一致 "
      f"{pct(int(rel['strict_ok'].sum()), len(rel))}（严格）到 {pct(int(rel['lenient_ok'].sum()), len(rel))}（宽松）；"
      "不一致的有已知的错误（Bach、Beethoven 等标成 British）。")
    w(f"- 国籍对比，GiantMIDI：unknown 的比例 usable 组 {pct(*unk['usable'])}，没配上组 "
      f"{pct(*unk['没配上（method = unmatched）'])}（按 key）。去掉 unknown 后（usable {len(gu):,} 个 key，没配上 {len(gn):,} 个），"
      f"American 在没配上组占 {share(gn, 'American', False)}（按 key）/ {share(gn, 'American', True)}（按行），"
      f"usable 组是 {share(gu, 'American', False)} / {share(gu, 'American', True)}；"
      f"German 按行 {share(gn, 'German', True)} 对 {share(gu, 'German', True)}，"
      f"Italian 按行 {share(gn, 'Italian', True)} 对 {share(gu, 'Italian', True)}，"
      f"Austrian 按行 {share(gn, 'Austrian', True)} 对 {share(gu, 'Austrian', True)}。"
      f"IMSLP 借来的国籍方向相同：American 按 key 在没配上组 {share(inn, 'American', False)}，usable 组 {share(iu, 'American', False)}。")
    w("")
    w("**我的推测（没有查证）：**")
    w("")
    w(f"- A 的\"年份一致\"在两个来源里分量不一样。GiantMIDI 的 {len(g_full):,} 个（{int(g_full['n_rows'].sum()):,} 行）"
      "生卒年两边都有、相差不超过 1 年，看名字基本都是同一个人（多半是来源写了中间名，MB 没写）。"
      "IMSLP 的年份检查本来就宽：只要作品年份落在 MB 生年加 5 到卒年加 10 之间就算一致，一个活跃几十年的同时代人很容易通过；"
      "MB 只有生年时更宽，任何晚于生年加 5 年的年份都算。按名字看，IMSLP 的 "
      f"{len(imslp_a_ok_keys)} 个里至少 {len(imslp_a_doubtful)} 个明显是另一个人（" + "、".join(imslp_a_doubtful) + "）。"
      "所以 IMSLP 那一列的上限偏高。")
    w("- B 的候选名字和来源完全相同，问题只是 MB 里这个人名下没有作品。只有一个候选、而且 MB 生卒年都有的那部分最可信；"
      "要不要放宽\"名下必须有作品\"这条规则，是作曲家层规则的改动，需要你决定，这次没有动。")
    w(f"- 上限即使全部捞回，也只占来源全部行的 {pct(up['IMSLP'][1], den['IMSLP'])}（IMSLP）和 "
      f"{pct(up['GiantMIDI'][1], den['GiantMIDI'])}（GiantMIDI）；没配上的主体仍然是 MB 里本来就没有的人。"
      "所以稿子里\"没配上主要是因为 MB 没有这个人\"的说法，这次检查没有推翻（只看了 n_rows >= 5 的部分，n_rows < 5 的长尾没查）。")
    w("- 国籍上，没配上的作曲家里 GiantMIDI 自己也大多不知道国籍（unknown 九成以上），所以\"没配上的一组国籍分布\"只能看到"
      "很小的已知部分。在这部分里，美国作曲家明显偏多，德、意、奥按行明显偏少。我猜这和 MB 收录的偏好有关"
      "（欧洲艺术音乐作曲家收得多，美国的流行歌曲、拉格泰姆、沙龙作曲家收得少），但已知部分可能代表不了九成多的 unknown，"
      "也没有排除 GiantMIDI 自己标注的偏差（可比部分约有 12% 和 MB 不一致）。")
    w("")

    text = "\n".join(L) + "\n"
    # all checks above ran before writing
    out_file = Path(args.out) if args.out else OUT_FILE
    assert out_file.parent.exists(), f"output folder missing: {out_file.parent}"
    out_file.write_text(text, encoding="utf-8")
    assert out_file.read_text(encoding="utf-8") == text
    print("Wrote", out_file, out_file.stat().st_size, "bytes")


if __name__ == "__main__":
    sys.exit(main())
