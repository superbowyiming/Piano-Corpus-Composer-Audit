"""Stage 1: composer-level alignment of the three sources to the local MusicBrainz database.

Rules as of stage 1d (see CLAUDE.md sections 6 to 8):
- matching steps in order: imslp_url (IMSLP, GiantMIDI) -> sort_name -> name -> alias; first step with candidates decides
- ties: identical non-empty MB birth/death years = duplicate entries of one person -> deterministic pick
  (more composer works, then smaller mb_artist_id); otherwise method = ambiguous_unresolved, mb_ columns empty
- IMSLP/GiantMIDI alias hits -> alias_unverified (confidence low, not usable for corpus attributes) unless
  MB birth AND death years are present and do not conflict with the source years
- year conflicts on non-URL matches are flagged with the suffix _year_conflict (never rejected automatically)
- human decisions are read from overrides/composer_overrides.csv (read only) and take priority over all rules
- MAESTRO " / " strings: roles come only from set_roles overrides; without one the rows are roles_unresolved

Usage:
  python stage1_composer_alignment.py
  python stage1_composer_alignment.py --overrides OTHER.csv --out-dir OTHER_DIR   (test runs)
"""
from __future__ import annotations

import argparse
import random
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import psycopg2


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUT_DIR = BASE_DIR / "out" / "stage1_composer"
OVERRIDES_PATH = BASE_DIR / "overrides" / "composer_overrides.csv"

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "musicbrainz_db",
    "user": "musicbrainz",
    "password": "musicbrainz",
}

SOURCES = ("IMSLP", "MAESTRO", "GiantMIDI")
SOURCE_FILES = {
    "IMSLP": "composer_map_imslp.csv",
    "MAESTRO": "composer_map_maestro.csv",
    "GiantMIDI": "composer_map_giantmidi.csv",
}

MAP_COLUMNS = [
    "source_key",
    "n_rows",
    "mb_artist_id",
    "mb_gid",
    "mb_name",
    "mb_name_latin",
    "mb_name_latin_source",
    "mb_sort_name",
    "mb_birth_year",
    "mb_death_year",
    "mb_area",
    "mb_birth_place",
    "n_composer_works",
    "method",
    "confidence",
    "usable_for_corpus",
    "match_step",
    "resolution",
    "n_candidates",
    "alt_mb_gids",
    "alias_check",
    "auto_method",
    "auto_mb_gid",
    "override_decision",
    "override_note",
    "src_birth",
    "src_death",
    "src_year_first_min",
    "src_year_first_max",
    "src_share_before_birth_plus_5",
    "unmatched_reason",
]
YEAR_COLUMNS = {
    "mb_birth_year",
    "mb_death_year",
    "src_birth",
    "src_death",
    "src_year_first_min",
    "src_year_first_max",
}
# integer-valued count / id columns: written without ".0" even when the column has empty cells
COUNT_COLUMNS = {
    "n_rows",
    "mb_artist_id",
    "n_composer_works",
    "n_candidates",
    "candidate_no",
    "src_year_first_count",
    "src_year_first_below_count",
    "keys_all",
    "rows_all",
    "keys_in_queue",
    "rows_in_queue",
}
EXCLUDED_METHOD = "excluded_non_person"
UNRESOLVED_METHOD = "ambiguous_unresolved"
ROLES_UNRESOLVED_METHOD = "roles_unresolved"
ARTIST_FIELDS = (
    "id",
    "gid",
    "name",
    "sort_name",
    "begin_date_year",
    "end_date_year",
    "mb_area",
    "mb_birth_place",
    "n_composer_works",
    "mb_name_latin",
    "mb_name_latin_source",
)

# ---- stage 1d rule parameters -------------------------------------------------------------
YEAR_CONFLICT_GAP = 10  # GiantMIDI: |src - mb| > 10 for BOTH birth and death
IMSLP_EARLY_MARGIN = 5  # IMSLP: src_year_first < mb_birth_year + 5 ...
IMSLP_EARLY_SHARE = 0.30  # ... in more than 30% of the composer's rows that have a year
IMSLP_LATE_MARGIN = 10  # alias check (user decision after 1d): IMSLP years must lie in [mb_birth + 5, mb_death + 10]
# alias check for GiantMIDI (user decision, 1d revision 2): every comparable year pair differs by at most 1.
# This is deliberately NOT the same as YEAR_CONFLICT_GAP (> 10), which only flags suspicious matches.
ALIAS_GIANTMIDI_TOLERANCE = 1
QUEUE_MIN_ROWS = 10
NAME_MISMATCH_MIN_WORKS = 10
STRAUSS_KEY = ("MAESTRO", "Johann Strauss")
STRAUSS_EXPECTED_DATES = (1825, 1899)
CATEGORY_PRIORITY = [
    "ambiguous_unresolved",
    "year_conflict",
    "alias_unverified",
    "ambiguous_picked",
    "no_dates_name_match",
    "name_mismatch_candidate",
    "artist_without_works",
    "maestro_composite",
]

OVERRIDE_COLUMNS = ["source", "source_key", "decision", "mb_gid", "composer_main", "arranger", "canonical_title", "note"]
OPTIONAL_OVERRIDE_COLUMNS = {"canonical_title"}  # older files without this column are still accepted
OVERRIDE_SOURCES = {
    "imslp": "IMSLP",
    "imslp_piano_solo": "IMSLP",
    "maestro": "MAESTRO",
    "giantmidi": "GiantMIDI",
}
OVERRIDE_DECISIONS = {"accept", "reject", "use_gid", "set_roles"}

# Stage 1c: link types are looked up by (name, entity_type0, entity_type1), never by name alone,
# because e.g. "composer" exists for artist-release (55) and artist-work (168).
REQUIRED_LINK_TYPES = {
    "composer": ("composer", "artist", "work"),
    "arranger": ("arranger", "artist", "work"),
    "imslp_artist": ("IMSLP", "artist", "url"),
}
LINK_TYPE_QUERY = """
    SELECT id, name, entity_type0, entity_type1, link_phrase
    FROM musicbrainz.link_type
    WHERE name IN ('IMSLP', 'composer', 'arranger')
       OR (entity_type0 = 'work' AND entity_type1 = 'work')
       OR (entity_type0 = 'url' AND entity_type1 = 'work')
       OR (entity_type0 = 'artist' AND entity_type1 = 'url')
    ORDER BY id
"""

DASH_CHARS = {"‐": "-", "‑": "-", "‒": "-", "–": "-", "−": "-"}
APOSTROPHE_CHARS = {"’": "'", "‘": "'", "ʼ": "'"}


# ============================================================================ text helpers
def normalize(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(char for char in text if not unicodedata.combining(char))
    replacements = {
        **DASH_CHARS,
        **APOSTROPHE_CHARS,
        "ø": "o",
        "Ø": "o",
        "ł": "l",
        "Ł": "l",
        "đ": "d",
        "Đ": "d",
        "ð": "d",
        "Ð": "d",
        "þ": "th",
        "Þ": "th",
        "æ": "ae",
        "Æ": "ae",
        "œ": "oe",
        "Œ": "oe",
        "ß": "ss",
    }
    text = "".join(replacements.get(char, char) for char in text)
    return re.sub(r"\s+", " ", text.strip()).casefold()


def is_excluded(value: str) -> bool:
    lowered = value.strip().casefold()
    return (
        lowered in {"anonymous", "various", "traditional"}
        or lowered.endswith(" - pseudonym")
        or lowered.startswith("folk songs,")
    )


def imslp_key_from_url(url: str) -> str:
    decoded = urllib.parse.unquote(url).replace("_", " ")
    if "Category:" not in decoded:
        return ""
    return decoded.split("Category:", 1)[1].rsplit("/", 1)[-1].strip()


def flip_comma_name(value: str) -> str:
    if value.count(",") != 1:
        return value
    family, given = (part.strip() for part in value.split(",", 1))
    if not (family and given):
        return value
    # "Albert, Charles d'" -> "Charles d'Albert" (no space after a trailing apostrophe particle)
    if given[-1] in {"'", *APOSTROPHE_CHARS}:
        return f"{given}{family}"
    return f"{given} {family}"


# (description, left, right): normalize(left) must equal normalize(right)
NORMALIZE_TESTS = [
    ("U+2010 连字符: Jean-Philippe Rameau", "Jean-Philippe Rameau", "Jean‐Philippe Rameau"),
    ("U+2019 撇号: Charles d'Albert", "Charles d'Albert", "Charles d’Albert"),
    ("U+2011 不换行连字符", "Jean-Philippe", "Jean‑Philippe"),
    ("U+2012 数字连字符", "a-b", "a‒b"),
    ("U+2013 短破折号", "a-b", "a–b"),
    ("U+2212 减号", "a-b", "a−b"),
    ("U+2018 左单引号", "d'Albert", "d‘Albert"),
    ("U+02BC 修饰字母撇号", "d'Albert", "dʼAlbert"),
    ("西里尔名中的 U+2010", "Николай Андреевич Римский-Корсаков", "Николай Андреевич Римский‐Корсаков"),
    ("音符: Frédéric Chopin", "frederic chopin", "Frédéric Chopin"),
    ("ø: Grøndahl", "grondahl", "Grøndahl"),
    ("ł/Ł: Łukaszewski", "lukaszewski", "Łukaszewski"),
    ("đ/Đ: Đorđević", "dordevic", "Đorđević"),
    ("þ/ð: Þórðarson", "thordarson", "Þórðarson"),
    ("æ: Cæsar", "caesar", "Cæsar"),
    ("œ: Œuvre", "oeuvre", "Œuvre"),
    ("ß: Strauß", "strauss", "Strauß"),
    ("空格与大小写", "franz liszt", "  Franz   LISZT "),
]
# (description, input, expected flip_comma_name output)
FLIP_TESTS = [
    ("翻转: Liszt, Franz", "Liszt, Franz", "Franz Liszt"),
    ("翻转撇号小品词: Albert, Charles d'", "Albert, Charles d'", "Charles d'Albert"),
    ("翻转弯撇号小品词: Albert, Charles d’", "Albert, Charles d’", "Charles d’Albert"),
]


def run_normalize_tests() -> list[tuple[str, bool, str]]:
    results = []
    for description, left, right in NORMALIZE_TESTS:
        a, b = normalize(left), normalize(right)
        results.append((description, a == b, f"{a!r} vs {b!r}"))
    for description, value, expected in FLIP_TESTS:
        got = flip_comma_name(value)
        results.append((description, got == expected, f"{got!r} (expected {expected!r})"))
    return results


def assert_normalize_tests() -> None:
    results = run_normalize_tests()
    failed = [row for row in results if not row[1]]
    print(f"Normalization tests: {len(results) - len(failed)}/{len(results)} passed")
    if failed:
        for description, _, detail in failed:
            print("  FAILED:", description, detail)
        raise AssertionError(f"{len(failed)} normalization test(s) failed")


def is_latin_text(value: object) -> bool:
    text = str(value or "")
    letters = [char for char in text if char.isalpha()]
    return bool(letters) and all("LATIN" in unicodedata.name(char, "") for char in letters)


def first_year(value: object) -> int | None:
    match = re.search(r"(?<!\d)(1\d{3}|20[0-2]\d)(?!\d)", str(value or ""))
    return int(match.group(1)) if match else None


def year_text(value: object) -> str:
    if value is None or value == "" or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(int(float(value)))


# ============================================================================ data loading
def read_sources() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    return (
        pd.read_csv(RAW_DIR / "imslp_piano_solo.csv", dtype=str, encoding="utf-8-sig"),
        pd.read_csv(RAW_DIR / "maestro-v3.0.0.csv", dtype=str, encoding="utf-8-sig"),
        pd.read_csv(RAW_DIR / "full_music_pieces.tsv", sep="\t", dtype=str, encoding="utf-8"),
    )


def choose_latin_name(artist: dict[str, Any], aliases_for_artist: list[dict[str, Any]]) -> tuple[str, str]:
    """Stage 1d order: en primary alias -> mb_name if Latin -> other-locale Latin alias -> sort_name flipped."""
    en_primary = sorted(
        (
            alias
            for alias in aliases_for_artist
            if alias.get("locale") == "en" and alias.get("primary_for_locale") and is_latin_text(alias.get("name"))
        ),
        key=lambda alias: str(alias["name"]),
    )
    if en_primary:
        return en_primary[0]["name"], "alias:en"
    if is_latin_text(artist["name"]):
        return artist["name"], "mb_name"
    others = [alias for alias in aliases_for_artist if alias.get("locale") and is_latin_text(alias.get("name"))]
    if others:
        others.sort(
            key=lambda alias: (
                0 if alias.get("primary_for_locale") else 1,
                0 if str(alias["locale"]).startswith("en") else 1,
                str(alias["locale"]),
                str(alias["name"]),
            )
        )
        best = others[0]
        prefix = "alias:" if best.get("primary_for_locale") else "alias_nonprimary:"
        return best["name"], prefix + str(best["locale"])
    return flip_comma_name(artist["sort_name"]), "sort_name_flipped"


def fetch_mb_data() -> tuple[dict[str, int], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    connection = psycopg2.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(LINK_TYPE_QUERY)
            link_rows = cursor.fetchall()
            by_triple: dict[tuple[str, str, str], list[int]] = defaultdict(list)
            for row in link_rows:
                by_triple[(row[1], row[2], row[3])].append(int(row[0]))
            link_ids: dict[str, int] = {}
            for label, triple in REQUIRED_LINK_TYPES.items():
                ids = by_triple.get(triple, [])
                if len(ids) != 1:
                    raise RuntimeError(f"link_type {triple} expected exactly 1 id, found {ids}")
                link_ids[label] = ids[0]
            print("Resolved link_type ids:", link_ids)
            composer_id = link_ids["composer"]

            cursor.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'musicbrainz' AND table_name = 'artist_alias'"
            )
            alias_cols = {row[0] for row in cursor.fetchall()}
            for required_col in ("locale", "primary_for_locale", "name", "sort_name", "artist"):
                if required_col not in alias_cols:
                    raise RuntimeError(f"artist_alias column missing: {required_col}")

            cursor.execute(
                """
                SELECT a.id, a.gid::text AS gid, a.name, a.sort_name, a.begin_date_year,
                       a.end_date_year, area.name AS mb_area,
                       begin_area.name AS mb_birth_place,
                       COALESCE(c.n_composer_works, 0) AS n_composer_works
                FROM musicbrainz.artist AS a
                LEFT JOIN (
                    SELECT law.entity0 AS artist_id, COUNT(DISTINCT law.entity1) AS n_composer_works
                    FROM musicbrainz.l_artist_work AS law
                    JOIN musicbrainz.link AS l ON l.id = law.link
                    WHERE l.link_type = %s
                    GROUP BY law.entity0
                ) AS c ON c.artist_id = a.id
                LEFT JOIN musicbrainz.area AS area ON area.id = a.area
                LEFT JOIN musicbrainz.area AS begin_area ON begin_area.id = a.begin_area
                """,
                (composer_id,),
            )
            artist_columns = [column.name for column in cursor.description]
            artists = [dict(zip(artist_columns, row)) for row in cursor.fetchall()]

            cursor.execute("SELECT artist, name, sort_name, locale, primary_for_locale FROM musicbrainz.artist_alias")
            alias_columns = [column.name for column in cursor.description]
            aliases = [dict(zip(alias_columns, row)) for row in cursor.fetchall()]

            cursor.execute(
                """
                SELECT la.entity0 AS artist_id, u.url
                FROM musicbrainz.l_artist_url AS la
                JOIN musicbrainz.url AS u ON u.id = la.entity1
                JOIN musicbrainz.link AS l ON l.id = la.link
                WHERE l.link_type = %s AND u.url LIKE '%%imslp.org%%'
                """,
                (link_ids["imslp_artist"],),
            )
            url_columns = [column.name for column in cursor.description]
            imslp_urls = [dict(zip(url_columns, row)) for row in cursor.fetchall()]
    finally:
        connection.close()

    alias_by_artist: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for alias in aliases:
        alias_by_artist[int(alias["artist"])].append(alias)
    for artist in artists:
        artist["mb_name_latin"], artist["mb_name_latin_source"] = choose_latin_name(
            artist, alias_by_artist.get(int(artist["id"]), [])
        )
    for row in imslp_urls:
        row["key"] = imslp_key_from_url(row["url"])
    return link_ids, artists, aliases, imslp_urls


# ============================================================================ matching
def deduplicate(index: dict[str, list[dict[str, Any]]]) -> None:
    for key, values in index.items():
        index[key] = list({int(value["id"]): value for value in values}.values())


def build_indexes(
    artists: list[dict[str, Any]], aliases: list[dict[str, Any]], imslp_urls: list[dict[str, Any]]
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    all_indexes = {key: defaultdict(list) for key in ("name", "sort_name", "alias", "imslp_url", "soft_name")}
    composer_indexes = {key: defaultdict(list) for key in ("name", "sort_name", "alias")}
    by_id = {int(artist["id"]): artist for artist in artists}
    for artist in artists:
        for field in ("name", "sort_name"):
            all_indexes[field][normalize(artist[field])].append(artist)
            all_indexes["soft_name"][soft_name(artist[field])].append(artist)
            if int(artist["n_composer_works"]) > 0:
                composer_indexes[field][normalize(artist[field])].append(artist)
    for alias in aliases:
        artist = by_id[int(alias["artist"])]
        for value in (alias["name"], alias["sort_name"]):
            key = normalize(value)
            if key:
                all_indexes["alias"][key].append(artist)
                if int(artist["n_composer_works"]) > 0:
                    composer_indexes["alias"][key].append(artist)
    for row in imslp_urls:
        key = normalize(row["key"])
        if key and int(row["artist_id"]) in by_id:
            all_indexes["imslp_url"][key].append(by_id[int(row["artist_id"])])
    for index in (all_indexes, composer_indexes):
        for subindex in index.values():
            deduplicate(subindex)
    return {"all": all_indexes, "composer": composer_indexes}


def soft_name(value: str) -> str:
    stop_words = {"de", "da", "del", "der", "den", "van", "von", "la", "le", "du"}
    words = re.sub(r"[^\w\s]", " ", normalize(value), flags=re.UNICODE).split()
    return " ".join(word for word in words if word not in stop_words)


def rank(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deterministic order: more composer works first, then smaller mb_artist_id."""
    return sorted(candidates, key=lambda row: (-int(row["n_composer_works"]), int(row["id"])))


def unmatched_reason(
    source_key: str, indexes: dict[str, dict[str, list[dict[str, Any]]]]
) -> tuple[str, list[dict[str, Any]]]:
    all_index = indexes["all"]
    forms = [source_key]
    if "," in source_key:
        forms.append(flip_comma_name(source_key))
    exact_all = []
    for form in forms:
        for field in ("name", "sort_name", "alias"):
            exact_all.extend(all_index[field].get(normalize(form), []))
    exact_all = list({int(row["id"]): row for row in exact_all}.values())
    if exact_all and not any(int(row["n_composer_works"]) > 0 for row in exact_all):
        return "artist_without_works", rank(exact_all)
    source_soft = {soft_name(form) for form in forms}
    near = []
    for key in source_soft:
        near.extend(all_index["soft_name"].get(key, []))
    exact_keys = {normalize(form) for form in forms}
    near = [
        candidate
        for candidate in near
        if normalize(candidate["name"]) not in exact_keys and normalize(candidate["sort_name"]) not in exact_keys
    ]
    near = list({int(row["id"]): row for row in near}.values())
    if near:
        return "name_mismatch_candidate", rank(near)
    return "no_artist", []


def candidate_steps(
    source_key: str, indexes: dict[str, dict[str, list[dict[str, Any]]]], source: str
) -> list[tuple[str, list[dict[str, Any]]]]:
    composer_index = indexes["composer"]
    steps: list[tuple[str, list[dict[str, Any]]]] = []
    if source in {"IMSLP", "GiantMIDI"}:
        steps.append(("imslp_url", indexes["all"]["imslp_url"].get(normalize(source_key), [])))
    forms = [source_key]
    if "," in source_key:
        forms.append(flip_comma_name(source_key))
        steps.append(("sort_name", composer_index["sort_name"].get(normalize(source_key), [])))
    for form in forms:
        steps.append(("name", composer_index["name"].get(normalize(form), [])))
    for form in forms:
        steps.append(("alias", composer_index["alias"].get(normalize(form), [])))
    return steps


def same_person_dates(candidates: list[dict[str, Any]]) -> bool:
    """All candidates share the same (birth, death) years and at least one of them is not empty."""
    dates = {(row["begin_date_year"], row["end_date_year"]) for row in candidates}
    if len(dates) != 1:
        return False
    birth, death = next(iter(dates))
    return birth is not None or death is not None


def resolve(source_key: str, indexes: dict[str, dict[str, list[dict[str, Any]]]], source: str) -> dict[str, Any]:
    if is_excluded(source_key):
        return {"source_key": source_key, "method": EXCLUDED_METHOD, "n_candidates": 0, "_candidates": []}
    for step, candidates in candidate_steps(source_key, indexes, source):
        if not candidates:
            continue
        ranked = rank(candidates)
        base = {"source_key": source_key, "match_step": step, "n_candidates": len(ranked), "_candidates": ranked}
        if len(ranked) == 1:
            return {**ranked[0], **base, "method": step, "resolution": "single"}
        if same_person_dates(ranked):
            resolution = "picked_duplicate"
        elif (source, source_key) == STRAUSS_KEY:
            resolution = "picked_exception"
            picked_dates = (ranked[0]["begin_date_year"], ranked[0]["end_date_year"])
            if picked_dates != STRAUSS_EXPECTED_DATES:
                raise RuntimeError(f"Johann Strauss exception expected {STRAUSS_EXPECTED_DATES}, got {picked_dates}")
        else:
            return {
                **base,
                "method": UNRESOLVED_METHOD,
                "resolution": "unresolved",
                "alt_mb_gids": ";".join(str(row["gid"]) for row in ranked),
            }
        return {
            **ranked[0],
            **base,
            "method": step + "_ambiguous",
            "resolution": resolution,
            "alt_mb_gids": ";".join(str(row["gid"]) for row in ranked[1:]),
        }
    reason, candidates = unmatched_reason(source_key, indexes)
    return {
        "source_key": source_key,
        "method": "unmatched",
        "n_candidates": 0,
        "unmatched_reason": reason,
        "_candidates": candidates,
    }


# ============================================================================ flags (stage 1d)
def imslp_early_share(years: list[int], mb_birth: int | None) -> float | None:
    if mb_birth is None or not years:
        return None
    return sum(year < mb_birth + IMSLP_EARLY_MARGIN for year in years) / len(years)


def year_conflict(result: dict[str, Any], source: str) -> bool:
    birth, death = result.get("begin_date_year"), result.get("end_date_year")
    if source == "GiantMIDI":
        src_birth, src_death = result.get("src_birth"), result.get("src_death")
        if None in (src_birth, src_death, birth, death):
            return False
        return abs(src_birth - birth) > YEAR_CONFLICT_GAP and abs(src_death - death) > YEAR_CONFLICT_GAP
    if source == "IMSLP":
        share = imslp_early_share(result.get("_src_years", []), birth)
        return share is not None and share > IMSLP_EARLY_SHARE
    return False


def has_source_years(result: dict[str, Any], source: str) -> bool:
    if source == "GiantMIDI":
        return result.get("src_birth") is not None or result.get("src_death") is not None
    if source == "IMSLP":
        return bool(result.get("_src_years"))
    return False


def alias_verification(result: dict[str, Any], source: str) -> str:
    """Verified only if the years were actually compared and agree (user decision after 1d).

    GiantMIDI: every comparable pair (src_birth vs mb_birth, src_death vs mb_death) differs by at most 1 year.
    IMSLP: every src_year_first lies in [mb_birth + 5, mb_death + 10]; a missing MB year drops that bound.
    """
    birth, death = result.get("begin_date_year"), result.get("end_date_year")
    if birth is None and death is None:
        return "unverified_no_mb_dates"
    if not has_source_years(result, source):
        return "unverified_no_src_years"
    if source == "GiantMIDI":
        pairs = [
            (src, mb)
            for src, mb in ((result.get("src_birth"), birth), (result.get("src_death"), death))
            if src is not None and mb is not None
        ]
        if not pairs:
            return "unverified_not_comparable"
        return "unverified_conflict" if any(abs(src - mb) > ALIAS_GIANTMIDI_TOLERANCE for src, mb in pairs) else "verified"
    years = result.get("_src_years") or []
    low = birth + IMSLP_EARLY_MARGIN if birth is not None else None
    high = death + IMSLP_LATE_MARGIN if death is not None else None
    outside = [year for year in years if (low is not None and year < low) or (high is not None and year > high)]
    return "unverified_conflict" if outside else "verified"


def apply_flags(result: dict[str, Any], source: str) -> None:
    if not result.get("gid"):
        result["confidence"] = ""
        result["usable_for_corpus"] = "no"
    else:
        step = result["match_step"]
        conflict = step != "imslp_url" and year_conflict(result, source)
        unverified = False
        if step == "alias" and source in {"IMSLP", "GiantMIDI"}:
            result["alias_check"] = alias_verification(result, source)
            unverified = result["alias_check"] != "verified"
        method = result["method"]
        if unverified:
            method += "_unverified"
        if conflict:
            method += "_year_conflict"
        result["method"] = method
        result["confidence"] = "low" if (unverified or conflict) else "high"
        result["usable_for_corpus"] = "no" if unverified else "yes"
    result["auto_method"] = result["method"]
    result["auto_mb_gid"] = str(result.get("gid") or "")


# ============================================================================ overrides
def read_overrides(path: Path) -> tuple[list[dict[str, str]], str]:
    if not path.exists():
        return [], f"文件不存在（{path}），按空文件处理"
    if path.stat().st_size == 0:
        return [], f"文件为空（{path}）"
    try:
        frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise SystemExit(f"{path} 不是 UTF-8 编码。请在 Excel 里另存为“CSV UTF-8（逗号分隔）”。({error})")
    frame.columns = [str(column).strip() for column in frame.columns]
    missing = [column for column in OVERRIDE_COLUMNS if column not in frame.columns and column not in OPTIONAL_OVERRIDE_COLUMNS]
    if missing:
        raise SystemExit(f"{path} 缺少列 {missing}。应有的列：{OVERRIDE_COLUMNS}（canonical_title 可省略）")
    rows = []
    for index, record in enumerate(frame.to_dict("records")):
        # NFC so that text pasted in a decomposed form still matches the (NFC) source strings exactly
        record = {
            column: unicodedata.normalize("NFC", str(record.get(column, "")).strip()) for column in OVERRIDE_COLUMNS
        }
        if not any(record.values()):
            continue
        record["row_no"] = str(index + 2)  # spreadsheet row number, header is row 1
        rows.append(record)
    return rows, f"读取 {path}：{len(rows)} 条非空记录"


class OverrideBook:
    """Validates override rows, hands them out per key, and records what happened to each row."""

    def __init__(self, rows: list[dict[str, str]]):
        self.log: dict[str, dict[str, str]] = {}
        self.by_key: dict[tuple[str, str], dict[str, str]] = {}
        self.by_title: dict[tuple[str, str], dict[str, dict[str, str]]] = defaultdict(dict)
        keys = Counter(
            (OVERRIDE_SOURCES.get(row["source"].casefold(), row["source"]), row["source_key"], row["canonical_title"])
            for row in rows
        )
        for row in rows:
            entry = {**row, "status": "pending", "reason": "", "rows_matched": ""}
            self.log[row["row_no"]] = entry
            source = OVERRIDE_SOURCES.get(row["source"].casefold())
            decision = row["decision"].casefold()
            title = row["canonical_title"]
            if source is None:
                self.reject(row, f"source 无法识别：{row['source']!r}（可用 IMSLP、MAESTRO、GiantMIDI）")
            elif decision not in OVERRIDE_DECISIONS:
                self.reject(row, f"decision 无法识别：{row['decision']!r}（可用 accept、reject、use_gid、set_roles）")
            elif not row["source_key"]:
                self.reject(row, "source_key 为空")
            elif keys[(source, row["source_key"], title)] > 1:
                self.reject(row, "同一 source、source_key、canonical_title 有多条记录，全部不应用")
            elif title and decision != "set_roles":
                self.reject(row, "canonical_title 只用于 set_roles")
            elif title:
                self.by_title[(source, row["source_key"])][title] = {**row, "_source": source, "_decision": decision}
            else:
                self.by_key[(source, row["source_key"])] = {**row, "_source": source, "_decision": decision}

    def reject(self, row: dict[str, str], reason: str) -> None:
        self.log[row["row_no"]].update(status="not_applied", reason=reason, rows_matched="0")

    def applied(self, row: dict[str, str], reason: str = "", rows_matched: int | None = None) -> None:
        self.log[row["row_no"]].update(
            status="applied", reason=reason, rows_matched="" if rows_matched is None else str(rows_matched)
        )

    def get(self, source: str, key: str) -> dict[str, str] | None:
        return self.by_key.get((source, key))

    def title_rules(self, source: str, key: str) -> dict[str, dict[str, str]]:
        return self.by_title.get((source, key), {})

    def finish(self) -> list[dict[str, str]]:
        for entry in self.log.values():
            if entry["status"] == "pending":
                entry["rows_matched"] = "0"
                if entry["decision"].casefold() == "set_roles":
                    entry.update(status="not_applied", reason="set_roles 只用于 MAESTRO 里含 ' / ' 的 canonical_composer 字符串（或 source_key 在 MAESTRO 里找不到）；命中 0 行")
                else:
                    entry.update(status="not_applied", reason="在该来源里找不到这个 source_key")
        return sorted(self.log.values(), key=lambda entry: int(entry["row_no"]))


def clear_artist(result: dict[str, Any]) -> None:
    for field in ARTIST_FIELDS:
        result.pop(field, None)


def apply_person_override(
    result: dict[str, Any], book: OverrideBook, source: str, by_gid: dict[str, dict[str, Any]]
) -> None:
    override = book.get(source, result["source_key"])
    if override is None:
        return
    decision = override["_decision"]
    if decision == "set_roles":
        return  # handled (or reported) elsewhere
    gid = str(result.get("gid") or "")
    if decision == "accept":
        if not gid:
            book.reject(override, f"自动结果没有选出 artist（method={result['method']}），accept 无对象；请改用 use_gid")
            return
        if override["mb_gid"] and override["mb_gid"] != gid:
            book.reject(override, f"mb_gid {override['mb_gid']} 与当前自动结果 {gid} 不一致（自动结果可能已变化），未应用")
            return
        result["method"], result["confidence"], result["usable_for_corpus"] = "override_accept", "manual", "yes"
    elif decision == "reject":
        clear_artist(result)
        result["method"], result["confidence"], result["usable_for_corpus"] = "override_reject", "", "no"
        result["unmatched_reason"] = "rejected_by_override"
    elif decision == "use_gid":
        if not override["mb_gid"]:
            book.reject(override, "use_gid 需要填写 mb_gid")
            return
        artist = by_gid.get(override["mb_gid"])
        if artist is None:
            book.reject(override, f"MB 里找不到 gid {override['mb_gid']}")
            return
        clear_artist(result)
        result.update({field: artist[field] for field in ARTIST_FIELDS})
        result["method"], result["confidence"], result["usable_for_corpus"] = "override_use_gid", "manual", "yes"
        result["unmatched_reason"] = ""
    result["override_decision"] = decision
    result["override_note"] = override["note"]
    book.applied(override)


def assign_maestro_roles(maestro: pd.DataFrame, book: OverrideBook) -> pd.DataFrame:
    """Give every MAESTRO row a composer_main / arranger.

    Strings without " / " are single composers. For " / " strings the roles come only from set_roles overrides:
    a rule with canonical_title applies to rows with exactly that title and beats the whole-string rule;
    rows covered by neither are left unresolved. Adds columns composer_main, arranger, roles_source,
    roles_note, roles_override_row.
    """
    titles_by_string = {canonical: set(group["canonical_title"]) for canonical, group in maestro.groupby("canonical_composer")}
    string_roles: dict[str, dict[str, Any]] = {}
    title_roles: dict[tuple[str, str], dict[str, Any]] = {}
    for canonical in sorted(titles_by_string):
        override = book.get("MAESTRO", canonical)
        rules = book.title_rules("MAESTRO", canonical)
        if " / " not in canonical:
            string_roles[canonical] = {"source": "single", "composer_main": canonical, "arranger": "", "note": "", "override": None}
            if override is not None and override["_decision"] == "set_roles":
                book.reject(override, "set_roles 只用于含 ' / ' 的字符串，这个字符串只有一个人名")
            # 2026-11-30 (author's decision, RDA rule in validation/en/arrangement_rule_rda.md): a set_roles row with
            # canonical_title may re-credit one piece of a single-composer string; the other rows of the string are unchanged
            for title, rule in rules.items():
                if not rule["composer_main"]:
                    book.reject(rule, "set_roles 需要填写 composer_main；命中 0 行")
                elif title not in titles_by_string[canonical]:
                    book.reject(rule, "该字符串下没有标题完全相同的行，命中 0 行。现有标题：" + " | ".join(sorted(titles_by_string[canonical])))
                else:
                    title_roles[(canonical, title)] = {"source": "title_override", "composer_main": rule["composer_main"],
                                                       "arranger": rule["arranger"], "note": rule["note"], "override": rule}
            continue
        role = {"source": "unresolved", "composer_main": "", "arranger": "", "note": "", "override": None}
        if override is not None:
            if override["_decision"] != "set_roles":
                book.reject(override, "含 ' / ' 的字符串只接受 set_roles；对其中某个人名的决定请用那个人名作 source_key")
            elif not override["composer_main"]:
                book.reject(override, "set_roles 需要填写 composer_main")
            else:
                role = {"source": "string_override", "composer_main": override["composer_main"],
                        "arranger": override["arranger"], "note": override["note"], "override": override}
        string_roles[canonical] = role
        for title, rule in rules.items():
            if not rule["composer_main"]:
                book.reject(rule, "set_roles 需要填写 composer_main；命中 0 行")
            elif title not in titles_by_string[canonical]:
                book.reject(rule, "该字符串下没有标题完全相同的行，命中 0 行。现有标题：" + " | ".join(sorted(titles_by_string[canonical])))
            else:
                title_roles[(canonical, title)] = {"source": "title_override", "composer_main": rule["composer_main"],
                                                   "arranger": rule["arranger"], "note": rule["note"], "override": rule}
    assigned = [
        title_roles.get((canonical, title)) or string_roles[canonical]
        for canonical, title in zip(maestro["canonical_composer"], maestro["canonical_title"])
    ]
    maestro = maestro.assign(
        composer_main=[role["composer_main"] for role in assigned],
        arranger=[role["arranger"] for role in assigned],
        roles_source=[role["source"] for role in assigned],
        roles_note=[role["note"] for role in assigned],
        roles_override_row=[role["override"]["row_no"] if role["override"] else "" for role in assigned],
    )
    hits = Counter(maestro["roles_override_row"])
    for (canonical, role) in [(c, r) for c, r in string_roles.items()] + [(c, r) for (c, _), r in title_roles.items()]:
        override = role["override"]
        if override is None:
            continue
        rows = hits.get(override["row_no"], 0)
        notes = []
        if role["composer_main"] not in canonical.split(" / "):
            notes.append("composer_not_in_string：composer_main 不是字符串里的两个人名之一，照常去 MB 匹配")
        if role["source"] == "title_override" and rows == 0:
            book.reject(override, "命中 0 行")
            continue
        if role["source"] == "string_override" and rows == 0:
            notes.append("整个字符串的行都已被按行规则覆盖，这条整体规则没有作用到任何行")
        book.applied(override, "；".join(notes), rows_matched=rows)
    return maestro


# ============================================================================ outputs
def result_row(source_key: str, n_rows: int, result: dict[str, Any]) -> dict[str, Any]:
    gid = str(result.get("gid") or "")
    share = None
    if gid and result.get("_src_years") is not None:
        share = imslp_early_share(result["_src_years"], result.get("begin_date_year"))
    years = result.get("_src_years") or []
    return {
        "source_key": source_key,
        "n_rows": n_rows,
        "mb_artist_id": result.get("id", "") if gid else "",
        "mb_gid": gid,
        "mb_name": result.get("name", "") if gid else "",
        "mb_name_latin": result.get("mb_name_latin", "") if gid else "",
        "mb_name_latin_source": result.get("mb_name_latin_source", "") if gid else "",
        "mb_sort_name": result.get("sort_name", "") if gid else "",
        "mb_birth_year": result.get("begin_date_year") if gid else "",
        "mb_death_year": result.get("end_date_year") if gid else "",
        "mb_area": (result.get("mb_area") or "") if gid else "",
        "mb_birth_place": (result.get("mb_birth_place") or "") if gid else "",
        "n_composer_works": result.get("n_composer_works", "") if gid else "",
        "method": result["method"],
        "confidence": result.get("confidence", ""),
        "usable_for_corpus": result.get("usable_for_corpus", "no"),
        "match_step": result.get("match_step", ""),
        "resolution": result.get("resolution", ""),
        "n_candidates": result.get("n_candidates", 0),
        "alt_mb_gids": result.get("alt_mb_gids", ""),
        "alias_check": result.get("alias_check", ""),
        "auto_method": result.get("auto_method", result["method"]),
        "auto_mb_gid": result.get("auto_mb_gid", ""),
        "override_decision": result.get("override_decision", ""),
        "override_note": result.get("override_note", ""),
        "src_birth": result.get("src_birth"),
        "src_death": result.get("src_death"),
        "src_year_first_min": min(years) if years else None,
        "src_year_first_max": max(years) if years else None,
        "src_share_before_birth_plus_5": "" if share is None else round(share, 4),
        "unmatched_reason": result.get("unmatched_reason", ""),
    }


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    frame = pd.DataFrame(rows, columns=columns)
    for column in (YEAR_COLUMNS | COUNT_COLUMNS).intersection(columns):
        frame[column] = frame[column].map(year_text)
    frame = frame.fillna("")
    frame.to_csv(path, index=False, encoding="utf-8-sig")


def candidate_record(candidate: dict[str, Any]) -> dict[str, Any]:
    return {
        "mb_artist_id": candidate["id"],
        "mb_gid": str(candidate["gid"]),
        "mb_name": candidate["name"],
        "mb_sort_name": candidate["sort_name"],
        "mb_birth_year": candidate["begin_date_year"],
        "mb_death_year": candidate["end_date_year"],
        "mb_area": candidate.get("mb_area") or "",
        "n_composer_works": candidate["n_composer_works"],
    }


def pct(numerator: int, denominator: int) -> str:
    return f"{numerator:,}/{denominator:,} ({numerator / denominator:.2%})" if denominator else f"{numerator}/0 (N/A)"


def report_section(label: str, rows: list[dict[str, Any]]) -> str:
    eligible = [row for row in rows if row["method"] != EXCLUDED_METHOD]
    hits = [row for row in eligible if row["mb_gid"]]
    high = [row for row in hits if row["confidence"] in {"high", "manual"}]
    low = [row for row in hits if row["confidence"] == "low"]

    def rows_of(items: list[dict[str, Any]]) -> int:
        return sum(int(row["n_rows"]) for row in items)

    excluded = [row for row in rows if row["method"] == EXCLUDED_METHOD]
    lines = [
        f"## {label}",
        f"- 作曲家 key 总数：{len(rows):,}",
        f"- 有 mb_gid 的 key：{len(hits):,}（高置信度 {len(high):,}，低置信度 {len(low):,}）",
        f"- 排除 key / 行：{len(excluded):,} / {rows_of(excluded):,}",
        f"- 行加权覆盖率（排除项不计入分母）：高置信度 {pct(rows_of(high), rows_of(eligible))}；高加低 {pct(rows_of(hits), rows_of(eligible))}",
        f"- method 数量：{dict(sorted(Counter(row['method'] for row in rows).items()))}",
        "",
        "### n_rows 分层命中率（有 mb_gid，高加低）",
    ]
    for name, predicate in (
        ("1", lambda n: n == 1),
        ("2 到 9", lambda n: 2 <= n <= 9),
        ("10 到 99", lambda n: 10 <= n <= 99),
        ("100 以上", lambda n: n >= 100),
    ):
        bucket = [row for row in eligible if predicate(int(row["n_rows"]))]
        lines.append(f"- {name}：{pct(sum(1 for row in bucket if row['mb_gid']), len(bucket))}")
    lines.extend(["", "### 没有 mb_gid 的作曲家（按 n_rows 降序，前 50）", ""])
    for row in sorted((row for row in eligible if not row["mb_gid"]), key=lambda row: (-int(row["n_rows"]), row["source_key"]))[:50]:
        lines.append(f"- `{row['source_key']}`：{row['n_rows']} 行，method={row['method']}，{row['unmatched_reason']}")
    lines.extend(["", "### 随机 30 个有 mb_gid 的样本", ""])
    for row in random.Random(20261112).sample(hits, min(30, len(hits))):
        lines.append(
            f"- `{row['source_key']}` → `{row['mb_name']}`，{year_text(row['mb_birth_year'])}-{year_text(row['mb_death_year'])}，"
            f"method={row['method']}，confidence={row['confidence']}"
        )
    return "\n".join(lines)


def queue_categories(source: str, result: dict[str, Any]) -> list[str]:
    if result.get("override_decision"):
        return []  # already decided by a human
    method = result["method"]
    categories = []
    if method == UNRESOLVED_METHOD:
        categories.append("ambiguous_unresolved")
    if method.endswith("_year_conflict"):
        categories.append("year_conflict")
    if "_unverified" in method:
        categories.append("alias_unverified")
    if result.get("resolution") in {"picked_duplicate", "picked_exception"}:
        categories.append("ambiguous_picked")
    if (
        result.get("gid")
        and result.get("match_step") != "imslp_url"
        and result.get("begin_date_year") is None
        and result.get("end_date_year") is None
    ):
        categories.append("no_dates_name_match")
    if method == "unmatched":
        reason = result.get("unmatched_reason")
        if reason == "name_mismatch_candidate" and any(
            int(row["n_composer_works"]) >= NAME_MISMATCH_MIN_WORKS for row in result["_candidates"]
        ):
            categories.append("name_mismatch_candidate")
        if reason == "artist_without_works":
            categories.append("artist_without_works")
    return sorted(categories, key=CATEGORY_PRIORITY.index)


QUEUE_CONTEXT = {
    "ambiguous_picked:picked_duplicate": "候选生卒年完全相同，视为 MB 里同一人的重复条目，已按作品数多者、再 mb_artist_id 小者选定",
    "ambiguous_picked:picked_exception": "例外：保持 1c 的选择（composer 作品数最多，1825-1899），请确认",
    "year_conflict": "来源年份与 MB 生卒年冲突（只标记，没有拒绝）",
    "alias_unverified:unverified_no_mb_dates": "alias 命中，MB 没有任何生卒年，无法比对",
    "alias_unverified:unverified_no_src_years": "alias 命中，来源没有年份，无法比对",
    "alias_unverified:unverified_not_comparable": "alias 命中，来源和 MB 的年份对不上同一项（例如来源只有生年、MB 只有卒年），无法比对",
    "alias_unverified:unverified_conflict": "alias 命中，比对后与来源年份不一致",
    "no_dates_name_match": "名字匹配，但 MB 没有生卒年，常见名字容易误配",
    "name_mismatch_candidate": f"名字只差标点或小品词，未自动采用；只列 composer 作品数 >= {NAME_MISMATCH_MIN_WORKS} 的候选",
    "artist_without_works": "MB 有同名 artist，但在 composer 关系下没有作品，未自动采用",
}


def ambiguous_context(result: dict[str, Any]) -> str:
    dates = {(row["begin_date_year"], row["end_date_year"]) for row in result["_candidates"]}
    if dates == {(None, None)}:
        return "候选生卒年都为空，无法判断是否同一人，自动规则不选"
    return "候选是不同的人（生卒年不同），自动规则不选"


def src_years_text(source: str, result: dict[str, Any]) -> str:
    if source == "GiantMIDI":
        birth, death = result.get("src_birth"), result.get("src_death")
        return f"GiantMIDI 生卒 {birth}-{death}" if birth is not None and death is not None else "GiantMIDI 生卒 unknown"
    if source == "IMSLP":
        years = result.get("_src_years") or []
        if not years:
            return "IMSLP 无年份"
        text = f"IMSLP 年份 {min(years)}-{max(years)}（{len(years)} 行有年份）"
        share = imslp_early_share(years, result.get("begin_date_year")) if result.get("gid") else None
        return text + (f"，早于当前 mb 生年+5 的占 {share:.0%}" if share is not None else "")
    return ""


def queue_rows_for(
    source: str, key: str, n_rows: int, categories: list[str], result: dict[str, Any]
) -> list[dict[str, Any]]:
    primary, others = categories[0], categories[1:]
    candidates = list(result.get("_candidates") or [])
    if primary == "name_mismatch_candidate":
        candidates = [row for row in candidates if int(row["n_composer_works"]) >= NAME_MISMATCH_MIN_WORKS]
    if not candidates and result.get("gid"):
        candidates = [result]
    if primary == "ambiguous_unresolved":
        context = ambiguous_context(result)
    elif primary == "ambiguous_picked":
        context = QUEUE_CONTEXT[f"ambiguous_picked:{result.get('resolution')}"]
    elif primary == "alias_unverified":
        context = QUEUE_CONTEXT[f"alias_unverified:{result.get('alias_check')}"]
    else:
        context = QUEUE_CONTEXT[primary]
    base = {
        "source": source,
        "source_key": key,
        "n_rows": n_rows,
        "category": primary,
        "other_flags": ";".join(others),
        "method": result["method"],
        "src_years": src_years_text(source, result),
        "n_candidates": len(candidates),
        "context": context,
        "decision": "",
        "chosen_mb_gid": "",
        "note": "",
    }
    current = str(result.get("gid") or "")
    if not candidates:  # never let a queued key disappear silently
        return [{**base, "candidate_no": 1, "is_current_pick": ""}]
    rows = []
    for number, candidate in enumerate(candidates, 1):
        rows.append(
            {
                **base,
                "candidate_no": number,
                "is_current_pick": "是" if current and str(candidate["gid"]) == current else "",
                **candidate_record(candidate),
            }
        )
    return rows


# ---- MAESTRO " / " strings: suggested roles (suggestion only, never applied automatically)
# catalogs whose owner usually MADE the piece in question (their catalogues include their own transcriptions)
MAKER_CATALOGS = {
    "S.": ("liszt", r"(?<![a-z])s\.?\s?\d{2,}"),
    "R.": ("liszt", r"(?<![a-z])r\.?\s?\d{2,}"),
    "BV": ("busoni", r"(?<![a-z])bv\s?b?\s?\d{2,}"),
}
# catalogs of original works: the owner is the composer of the source material
SOURCE_CATALOGS = {
    "BWV": ("bach", r"(?<![a-z])bwv\s?\d"),
    "K.": ("mozart", r"(?<![a-z])kv?\.\s?\d"),
    "D.": ("schubert", r"(?<![a-z])d\.\s?\d{2,}"),
    "Hob.": ("haydn", r"(?<![a-z])hob\."),
    "HWV": ("handel", r"(?<![a-z])hwv\s?\d"),
    "WoO": ("beethoven", r"(?<![a-z])woo\s?\d"),
}
NEW_WORK_WORDS = re.compile(
    r"\b(variations?|var\.|fantas(?:y|ia|ie)|paraphrase|parap\b|reminiscences?|illustrations?|super)", re.IGNORECASE
)
TRANSCRIPTION_WORDS = re.compile(r"\b(transcriptions?|transcribed|arr\.|arranged|bearbeitung)", re.IGNORECASE)


def title_role_evidence(title: str, first: str, second: str) -> tuple[tuple[str, str, str] | None, str]:
    """Return ((composer_main, arranger, theme_source), evidence) for one title, or (None, evidence)."""
    text = normalize(title)
    people = {first: normalize(first.split()[-1]), second: normalize(second.split()[-1])}
    makers, sources, reasons = set(), set(), []
    for label, (owner, pattern) in MAKER_CATALOGS.items():
        for person, surname in people.items():
            if surname == owner and re.search(pattern, text):
                makers.add(person)
                reasons.append(f"含 {label} 编号（属于 {person}，说明这一版是他做的）")
    for label, (owner, pattern) in SOURCE_CATALOGS.items():
        for person, surname in people.items():
            if surname == owner and re.search(pattern, text):
                sources.add(person)
                reasons.append(f"含 {label} 编号（属于 {person}，说明素材是他的作品）")
    for person, surname in people.items():
        name = re.escape(surname)
        if re.search(rf"\b{name}\s+(edition|version|transcription|arrangement)\b", text) or re.search(
            rf"\b(arr\.?|arranged by|transcribed by|transcription by|edited by)\s+(\S+\s+){{0,2}}{name}\b", text
        ):
            makers.add(person)
            reasons.append(f"标题写着 {person} 的版本或改编")
        elif re.search(rf"\b(by|after|from|on|de|of)\s+(\S+\s+){{0,2}}{name}\b", text) or re.search(rf"\b{name}'s\b", text):
            sources.add(person)
            reasons.append(f"标题里 {person} 作为素材来源出现（by / after / from / on / 's）")
    kind = "new_work" if NEW_WORK_WORDS.search(text) else ("transcription" if TRANSCRIPTION_WORDS.search(text) else "")
    if kind == "new_work":
        reasons.append("有 Variations / Fantasia / Paraphrase 类词，按基于别人主题的新作品处理")
    elif kind == "transcription":
        reasons.append("有 Transcription / arr. 类词")
    if makers & sources or len(makers) > 1 or len(sources) > 1:
        return None, "；".join(reasons + ["证据互相矛盾"])
    if sources:
        source = next(iter(sources))
        maker = second if source == first else first
    elif makers:
        maker = next(iter(makers))
        source = second if maker == first else first
    else:
        return None, "；".join(reasons) if reasons else "没有编号、人名或关键词可用"
    if kind == "new_work":
        return (maker, "", source), "；".join(reasons)
    return (source, maker, ""), "；".join(reasons)


def suggest_roles(first: str, second: str, titles: list[str]) -> tuple[str, str]:
    """Aggregate per-title evidence for one MAESTRO " / " string. Returns (suggested_roles, note)."""
    per_title = [(title, *title_role_evidence(title, first, second)) for title in titles]
    suggestions = {suggestion for _, suggestion, _ in per_title if suggestion is not None}
    evidence = " | ".join(f"《{title}》：{text}" for title, _, text in per_title)
    if len(suggestions) == 1:
        main, arranger, theme = next(iter(suggestions))
        note = f"依据：{evidence}"
        if theme:
            note += f"。主题来自 {theme}，不算 arranger"
        return f"composer_main={main}; arranger={arranger}", note + "。只作建议，未自动应用"
    if len(suggestions) > 1:
        options = "；".join(f"composer_main={m}, arranger={a}" for m, a, _ in sorted(suggestions))
        return "", (f"不同标题给出不同建议（{options}），set_roles 只能按整个字符串指定，可能需要按行处理。依据：{evidence}")
    return "", f"无法判断，留空。{evidence}"


QUEUE_COLUMNS = [
    "source",
    "source_key",
    "n_rows",
    "category",
    "other_flags",
    "method",
    "src_years",
    "n_candidates",
    "candidate_no",
    "is_current_pick",
    "mb_gid",
    "mb_name",
    "mb_sort_name",
    "mb_birth_year",
    "mb_death_year",
    "mb_area",
    "n_composer_works",
    "context",
    "suggested_roles",
    "decision",
    "chosen_mb_gid",
    "note",
]


# ============================================================================ main
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stage 1 composer alignment (stage 1d rules)")
    parser.add_argument("--overrides", default=str(OVERRIDES_PATH), help="人工决定文件，只读")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="输出目录")
    return parser.parse_args()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    out_dir = Path(args.out_dir)
    overrides_path = Path(args.overrides)
    out_dir.mkdir(parents=True, exist_ok=True)
    if overrides_path.resolve().parent == out_dir.resolve():
        raise SystemExit("overrides 文件不能放在输出目录里（输出目录会被覆盖）")

    assert_normalize_tests()
    override_rows, override_status = read_overrides(overrides_path)
    print("Overrides:", override_status)
    book = OverrideBook(override_rows)

    imslp, maestro, giant = read_sources()
    link_ids, artists, aliases, imslp_urls = fetch_mb_data()
    indexes = build_indexes(artists, aliases, imslp_urls)
    by_gid = {str(artist["gid"]): artist for artist in artists}

    # ---- source years (kept as-is from the sources; only used for flags and review)
    imslp = imslp.fillna("")
    imslp_years: dict[str, list[int]] = defaultdict(list)
    for composer, raw_year in zip(imslp["Composer"], imslp["Year"]):
        year = first_year(raw_year)
        if year is not None:
            imslp_years[composer].append(year)
    giant = giant.copy()
    giant["source_key"] = giant["surname"].fillna("") + ", " + giant["firstname"].fillna("")
    giant_years: dict[str, tuple[int | None, int | None]] = {}
    for key, birth, death in zip(giant["source_key"], giant["birth"].fillna(""), giant["death"].fillna("")):
        if key not in giant_years:
            giant_years[key] = (int(birth) if birth.isdigit() else None, int(death) if death.isdigit() else None)

    # ---- MAESTRO roles: " / " strings get roles only from set_roles overrides
    maestro = maestro.fillna("")
    if maestro["canonical_composer"].str.count(" / ").max() > 1:
        raise RuntimeError("MAESTRO canonical_composer 出现两个以上 ' / '，与 CLAUDE.md 第 5 节不一致")
    maestro = assign_maestro_roles(maestro, book)
    composite_strings = {canonical for canonical in maestro["canonical_composer"] if " / " in canonical}
    maestro["map_key"] = [main or canonical for main, canonical in zip(maestro["composer_main"], maestro["canonical_composer"])]

    # ---- person-level resolution (cached per source)
    results: dict[str, dict[str, dict[str, Any]]] = {source: {} for source in SOURCES}

    def person(source: str, key: str) -> dict[str, Any]:
        if key not in results[source]:
            result = resolve(key, indexes, source)
            if source == "IMSLP":
                result["_src_years"] = imslp_years.get(key, [])
            if source == "GiantMIDI":
                result["src_birth"], result["src_death"] = giant_years.get(key, (None, None))
            apply_flags(result, source)
            apply_person_override(result, book, source, by_gid)
            results[source][key] = result
        return results[source][key]

    counts = {
        "IMSLP": Counter(imslp["Composer"]),
        "GiantMIDI": Counter(giant["source_key"]),
        "MAESTRO": Counter(maestro["map_key"]),
    }
    # MAESTRO person strings in any position, with the number of rows each one appears in
    maestro_person_rows: Counter[str] = Counter()
    maestro_positions: dict[str, Counter[str]] = defaultdict(Counter)
    maestro_titles: dict[str, list[str]] = defaultdict(list)
    for canonical, title, main, arranger in zip(
        maestro["canonical_composer"], maestro["canonical_title"], maestro["composer_main"], maestro["arranger"]
    ):
        names = {}
        if " / " in canonical:
            first, second = canonical.split(" / ", 1)
            names[first], names[second] = "first", "second"
        else:
            names[canonical] = "plain"
        for name in (main, arranger):
            if name and name not in names:
                names[name] = "override_only"
        for name, position in names.items():
            maestro_person_rows[name] += 1
            maestro_positions[name][position] += 1
            maestro_titles[name].append(title)
        if main:
            maestro_positions[main]["as_composer_main"] += 1
        if arranger:
            maestro_positions[arranger]["as_arranger"] += 1
    person_rows = {"IMSLP": counts["IMSLP"], "GiantMIDI": counts["GiantMIDI"], "MAESTRO": maestro_person_rows}

    for source in ("IMSLP", "GiantMIDI"):
        for key in counts[source]:
            person(source, key)
    for name in maestro_person_rows:
        person("MAESTRO", name)

    # ---- composer maps
    map_rows: dict[str, list[dict[str, Any]]] = {}
    for source in SOURCES:
        rows = []
        for key, n_rows in sorted(counts[source].items()):
            if source == "MAESTRO" and key in composite_strings:  # rows of a " / " string whose roles are not set
                result = {
                    "source_key": key,
                    "method": ROLES_UNRESOLVED_METHOD,
                    "auto_method": ROLES_UNRESOLVED_METHOD,
                    "n_candidates": 0,
                    "confidence": "",
                    "usable_for_corpus": "no",
                    "unmatched_reason": "maestro_roles_unresolved",
                }
            else:
                result = person(source, key)
            rows.append(result_row(key, n_rows, result))
        map_rows[source] = rows
        write_csv(out_dir / SOURCE_FILES[source], rows, MAP_COLUMNS)

    # ---- ambiguous review: every key whose deciding step had more than one candidate
    ambiguous_rows = []
    for source in SOURCES:
        for key, result in sorted(results[source].items()):
            if result.get("resolution") not in {"picked_duplicate", "picked_exception", "unresolved"}:
                continue
            for number, candidate in enumerate(result["_candidates"], 1):
                ambiguous_rows.append(
                    {
                        "source": source,
                        "source_key": key,
                        "n_rows": person_rows[source][key],
                        "match_step": result["match_step"],
                        "resolution": result["resolution"],
                        "auto_method": result["auto_method"],
                        "candidate_no": number,
                        "is_current_pick": "是" if str(candidate["gid"]) == result["auto_mb_gid"] else "",
                        **candidate_record(candidate),
                        "mb_name_latin": candidate["mb_name_latin"],
                    }
                )
    write_csv(
        out_dir / "composer_ambiguous_review.csv",
        ambiguous_rows,
        ["source", "source_key", "n_rows", "match_step", "resolution", "auto_method", "candidate_no", "is_current_pick",
         "mb_artist_id", "mb_gid", "mb_name", "mb_name_latin", "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_area",
         "n_composer_works"],
    )

    # ---- unmatched candidates and artist_without_works review (automatic result, before overrides)
    candidate_rows = []
    for source in SOURCES:
        for key, result in sorted(results[source].items()):
            if result.get("auto_method") != "unmatched":
                continue
            for candidate in result["_candidates"] or [None]:
                record = candidate_record(candidate) if candidate else {}
                candidate_rows.append(
                    {"source": source, "source_key": key, "n_rows": person_rows[source][key],
                     "unmatched_reason": result.get("unmatched_reason", ""), **record}
                )
    candidate_columns = ["source", "source_key", "n_rows", "unmatched_reason", "mb_artist_id", "mb_gid", "mb_name",
                         "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_area", "n_composer_works"]
    write_csv(out_dir / "composer_unmatched_candidates.csv", candidate_rows, candidate_columns)
    without_works = []
    for row in candidate_rows:
        if row["unmatched_reason"] != "artist_without_works":
            continue
        years = imslp_years.get(row["source_key"], []) if row["source"] == "IMSLP" else []
        without_works.append({**row, "src_year_first_min": min(years) if years else None,
                              "src_year_first_max": max(years) if years else None})
    without_works.sort(key=lambda row: (row["source"], -int(row["n_rows"]), row["source_key"]))
    write_csv(
        out_dir / "composer_artist_without_works_review.csv",
        without_works,
        ["source", "source_key", "n_rows", "src_year_first_min", "src_year_first_max", "mb_gid", "mb_name",
         "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_area", "n_composer_works"],
    )

    # ---- validation (final results)
    validation_rows = []
    for key, result in sorted(results["GiantMIDI"].items()):
        if not result.get("gid") or result.get("src_birth") is None or result.get("src_death") is None:
            continue
        birth, death = result.get("begin_date_year"), result.get("end_date_year")
        if birth is None or death is None:
            category = "mb_year_missing"
        elif (result["src_birth"], result["src_death"]) == (birth, death):
            category = "相等"
        elif abs(result["src_birth"] - birth) <= 1 and abs(result["src_death"] - death) <= 1:
            category = "相差 1 年以内"
        else:
            category = "不一致"
        validation_rows.append({"validation_type": "GiantMIDI_birth_death", "source_key": key,
                                "n_rows": counts["GiantMIDI"][key], "mb_gid": result["gid"], "mb_name": result["name"],
                                "method": result["method"], "src_birth": result["src_birth"], "src_death": result["src_death"],
                                "mb_birth_year": birth, "mb_death_year": death, "category": category})
    for key, result in sorted(results["IMSLP"].items()):
        share = imslp_early_share(result.get("_src_years", []), result.get("begin_date_year")) if result.get("gid") else None
        if share is not None and share > IMSLP_EARLY_SHARE:
            validation_rows.append({"validation_type": "IMSLP_year_before_birth_plus_5", "source_key": key,
                                    "n_rows": counts["IMSLP"][key], "mb_gid": result["gid"], "mb_name": result["name"],
                                    "method": result["method"], "src_year_first_count": len(result["_src_years"]),
                                    "src_year_first_below_count": round(share * len(result["_src_years"])),
                                    "share": round(share, 4), "mb_birth_year": result.get("begin_date_year"),
                                    "mb_death_year": result.get("end_date_year"), "category": "超过 30%"})
    for source in SOURCES:
        for key, result in sorted(results[source].items()):
            if (result.get("gid") and result.get("match_step") != "imslp_url"
                    and result.get("begin_date_year") is None and result.get("end_date_year") is None):
                validation_rows.append({"validation_type": "hit_without_mb_life_years", "source_key": key,
                                        "n_rows": person_rows[source][key], "mb_gid": result["gid"],
                                        "mb_name": result["name"], "method": result["method"], "category": source})
    write_csv(
        out_dir / "composer_validation.csv",
        validation_rows,
        ["validation_type", "source_key", "n_rows", "mb_gid", "mb_name", "method", "src_birth", "src_death", "mb_birth_year",
         "mb_death_year", "src_year_first_count", "src_year_first_below_count", "share", "category"],
    )

    # ---- MAESTRO review files
    maestro_review = []
    for name in sorted(maestro_person_rows):
        positions = maestro_positions[name]
        row = result_row(name, maestro_person_rows[name], results["MAESTRO"][name])
        row.update(
            n_rows_plain=positions["plain"], n_rows_first=positions["first"], n_rows_second=positions["second"],
            n_rows_as_composer_main=positions["as_composer_main"], n_rows_as_arranger=positions["as_arranger"],
            example_title=maestro_titles[name][0], title_count=len(maestro_titles[name]),
        )
        maestro_review.append(row)
    write_csv(
        out_dir / "maestro_composer_review.csv",
        maestro_review,
        ["source_key", "n_rows", "n_rows_plain", "n_rows_first", "n_rows_second", "n_rows_as_composer_main",
         "n_rows_as_arranger", "example_title", "title_count"] + MAP_COLUMNS[2:],
    )
    composite_rows = []
    composite_role_rows = []
    for canonical, group in maestro[maestro["canonical_composer"].isin(composite_strings)].groupby("canonical_composer"):
        first, second = canonical.split(" / ", 1)
        first_result, second_result = results["MAESTRO"][first], results["MAESTRO"][second]
        titles = list(dict.fromkeys(group["canonical_title"]))[:3]
        sources = set(group["roles_source"])
        unresolved_rows = int((group["roles_source"] == "unresolved").sum())
        if sources == {"unresolved"}:
            status = "unresolved"
        elif "unresolved" in sources:
            status = "partial"
        elif "title_override" in sources:
            status = "override_by_title"
        else:
            status = "override"
        resolved = group[group["roles_source"] != "unresolved"]
        pairs = set(zip(resolved["composer_main"], resolved["arranger"]))
        main, arranger = next(iter(pairs)) if len(pairs) == 1 else (("按行不同，见 maestro_composite_roles.csv", "") if pairs else ("", ""))
        for title, rows_of_title in group.groupby("canonical_title", sort=True):
            first_row = rows_of_title.iloc[0]
            composite_role_rows.append({
                "canonical_composer": canonical, "canonical_title": title, "n_rows": len(rows_of_title),
                "roles_source": first_row["roles_source"], "composer_main": first_row["composer_main"],
                "arranger": first_row["arranger"], "override_row_no": first_row["roles_override_row"],
                "override_note": first_row["roles_note"],
            })
        composite_rows.append({
            "canonical_composer": canonical,
            "n_rows": len(group),
            "n_rows_unresolved": unresolved_rows,
            "first_component": first,
            "second_component": second,
            "roles_status": status,
            "composer_main": main,
            "arranger": arranger,
            "first_mb_gid": first_result.get("gid") or "",
            "first_mb_name": first_result.get("name") or "",
            "first_method": first_result["method"],
            "second_mb_gid": second_result.get("gid") or "",
            "second_mb_name": second_result.get("name") or "",
            "second_method": second_result["method"],
            "canonical_title_example_1": titles[0] if titles else "",
            "canonical_title_example_2": titles[1] if len(titles) > 1 else "",
            "canonical_title_example_3": titles[2] if len(titles) > 2 else "",
        })
    write_csv(
        out_dir / "maestro_composite_review.csv",
        composite_rows,
        ["canonical_composer", "n_rows", "n_rows_unresolved", "first_component", "second_component", "roles_status",
         "composer_main", "arranger", "first_mb_gid", "first_mb_name", "first_method", "second_mb_gid", "second_mb_name",
         "second_method", "canonical_title_example_1", "canonical_title_example_2", "canonical_title_example_3"],
    )
    # 2026-11-30: pieces of single-composer strings re-credited by a set_roles row with canonical_title (RDA rule) are added
    # after the " / " strings, so that stage 2 uses the same roles; rows of other single-composer strings are not listed
    single_titled = maestro[~maestro["canonical_composer"].isin(composite_strings) & (maestro["roles_source"] == "title_override")]
    for (canonical, title), rows_of_title in single_titled.groupby(["canonical_composer", "canonical_title"], sort=True):
        first_row = rows_of_title.iloc[0]
        composite_role_rows.append({
            "canonical_composer": canonical, "canonical_title": title, "n_rows": len(rows_of_title),
            "roles_source": first_row["roles_source"], "composer_main": first_row["composer_main"],
            "arranger": first_row["arranger"], "override_row_no": first_row["roles_override_row"],
            "override_note": first_row["roles_note"],
        })
    write_csv(
        out_dir / "maestro_composite_roles.csv",
        composite_role_rows,
        ["canonical_composer", "canonical_title", "n_rows", "roles_source", "composer_main", "arranger",
         "override_row_no", "override_note"],
    )

    # ---- review queue
    queue_rows: list[dict[str, Any]] = []
    queue_counts: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0, 0, 0])  # all keys, all rows, queued keys, queued rows
    for source in SOURCES:
        for key, result in results[source].items():
            categories = queue_categories(source, result)
            if not categories:
                continue
            n_rows = person_rows[source][key]
            stats = queue_counts[(source, categories[0])]
            stats[0] += 1
            stats[1] += n_rows
            exempt = categories[0] == "name_mismatch_candidate" or (source, key) == STRAUSS_KEY
            if n_rows < QUEUE_MIN_ROWS and not exempt:
                continue
            stats[2] += 1
            stats[3] += n_rows
            queue_rows.extend(queue_rows_for(source, key, n_rows, categories, result))
    unresolved_titles = {
        canonical: list(dict.fromkeys(group["canonical_title"]))
        for canonical, group in maestro[maestro["roles_source"] == "unresolved"].groupby("canonical_composer")
    }
    for row in composite_rows:
        if row["n_rows_unresolved"] == 0:
            continue
        titles_left = unresolved_titles[row["canonical_composer"]]
        suggested, suggestion_note = suggest_roles(row["first_component"], row["second_component"], titles_left)
        if row["roles_status"] == "partial":
            suggestion_note = "部分标题已由按行规则指定，下面只针对还没指定的标题。" + suggestion_note
        stats = queue_counts[("MAESTRO", "maestro_composite")]
        stats[0] += 1
        stats[1] += row["n_rows_unresolved"]
        stats[2] += 1
        stats[3] += row["n_rows_unresolved"]
        titles = " | ".join(titles_left[:3])
        for number, (label, component) in enumerate((("第一项", row["first_component"]), ("第二项", row["second_component"])), 1):
            component_result = results["MAESTRO"][component]
            record = candidate_record(component_result) if component_result.get("gid") else {}
            queue_rows.append({
                "source": "MAESTRO", "source_key": row["canonical_composer"], "n_rows": row["n_rows_unresolved"],
                "category": "maestro_composite", "other_flags": "", "method": ROLES_UNRESOLVED_METHOD, "src_years": "",
                "n_candidates": 2, "candidate_no": number, "is_current_pick": "",
                **record,
                "context": f"{label}：{component}（method={component_result['method']}）；谁是原作曲家请用 set_roles 指定；标题示例：{titles}",
                "suggested_roles": suggested,
                "decision": "", "chosen_mb_gid": "", "note": suggestion_note,
            })
    queue_rows.sort(key=lambda row: (-int(row["n_rows"]), row["source"], row["source_key"], int(row["candidate_no"])))
    write_csv(out_dir / "composer_review_queue.csv", queue_rows, QUEUE_COLUMNS)
    write_csv(
        out_dir / "composer_review_queue_counts.csv",
        [{"source": source, "category": category, "keys_all": stats[0], "rows_all": stats[1],
          "keys_in_queue": stats[2], "rows_in_queue": stats[3]}
         for (source, category), stats in sorted(queue_counts.items(), key=lambda item: (item[0][0], CATEGORY_PRIORITY.index(item[0][1])))],
        ["source", "category", "keys_all", "rows_all", "keys_in_queue", "rows_in_queue"],
    )

    # ---- overrides log and report
    override_log = book.finish()
    write_csv(out_dir / "composer_overrides_log.csv", override_log,
              ["row_no"] + OVERRIDE_COLUMNS + ["status", "rows_matched", "reason"])
    report = "\n\n".join(
        ["# Composer alignment report（阶段 1 脚本自动生成）",
         f"overrides：{override_status}；应用 {sum(entry['status'] == 'applied' for entry in override_log)} 条，"
         f"未应用 {sum(entry['status'] == 'not_applied' for entry in override_log)} 条（见 composer_overrides_log.csv）。"]
        + [report_section(source, map_rows[source]) for source in SOURCES]
    )
    (out_dir / "composer_report.md").write_text(report + "\n", encoding="utf-8")

    print("Overrides applied:", sum(entry["status"] == "applied" for entry in override_log),
          "not applied:", sum(entry["status"] == "not_applied" for entry in override_log))
    for source in SOURCES:
        methods = Counter(row["method"] for row in map_rows[source])
        print(source, dict(sorted(methods.items())))
    print("Review queue rows:", len(queue_rows), "keys:", len({(row["source"], row["source_key"]) for row in queue_rows}))
    print("Wrote outputs to", out_dir)


if __name__ == "__main__":
    main()
