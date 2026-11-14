from __future__ import annotations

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
OUT_DIR = BASE_DIR / "out"

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "musicbrainz_db",
    "user": "musicbrainz",
    "password": "musicbrainz",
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
    "n_candidates",
    "unmatched_reason",
]
YEAR_COLUMNS = {"mb_birth_year", "mb_death_year", "src_birth", "src_death"}
EXCLUDED_METHOD = "excluded_non_person"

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


def read_sources() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    return (
        pd.read_csv(RAW_DIR / "imslp_piano_solo.csv", dtype=str, encoding="utf-8-sig"),
        pd.read_csv(RAW_DIR / "maestro-v3.0.0.csv", dtype=str, encoding="utf-8-sig"),
        pd.read_csv(RAW_DIR / "full_music_pieces.tsv", sep="\t", dtype=str, encoding="utf-8"),
    )


def fetch_mb_data() -> tuple[
    dict[str, int],
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
]:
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
                SELECT a.id, a.gid, a.name, a.sort_name, a.begin_date_year,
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

            cursor.execute(
                """
                SELECT artist, name, sort_name, locale, primary_for_locale
                FROM musicbrainz.artist_alias
                """
            )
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

            direct_names = [
                "Joseph Haydn",
                "Domenico Scarlatti",
                "Muzio Clementi",
                "Alban Berg",
                "Edvard Grieg",
                "Georges Bizet",
            ]
            cursor.execute(
                """
                SELECT a.id, a.gid, a.name, a.sort_name,
                       COALESCE(c.n_composer_works, 0) AS n_composer_works
                FROM musicbrainz.artist AS a
                LEFT JOIN (
                    SELECT law.entity0 AS artist_id, COUNT(DISTINCT law.entity1) AS n_composer_works
                    FROM musicbrainz.l_artist_work AS law
                    JOIN musicbrainz.link AS l ON l.id = law.link
                    WHERE l.link_type = %s
                    GROUP BY law.entity0
                ) AS c ON c.artist_id = a.id
                WHERE a.name = ANY(%s)
                ORDER BY a.name, a.id
                """,
                (composer_id, direct_names),
            )
            direct_columns = [column.name for column in cursor.description]
            direct_rows = [dict(zip(direct_columns, row)) for row in cursor.fetchall()]
    finally:
        connection.close()

    alias_by_artist: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for alias in aliases:
        alias_by_artist[int(alias["artist"])].append(alias)
    for artist in artists:
        aliases_for_artist = alias_by_artist.get(int(artist["id"]), [])
        primary_latin = [
            alias
            for alias in aliases_for_artist
            if alias.get("primary_for_locale") and alias.get("locale") and is_latin_text(alias.get("name"))
        ]
        # priority: locale 'en', then 'en_*', then any other locale (alphabetical, deterministic)
        primary_latin.sort(
            key=lambda alias: (
                0 if alias["locale"] == "en" else 1 if str(alias["locale"]).startswith("en_") else 2,
                str(alias["locale"]),
                str(alias["name"]),
            )
        )
        artist["mb_name_latin"] = (
            primary_latin[0]["name"] if primary_latin else flip_comma_name(artist["sort_name"])
        )
        artist["mb_name_latin_source"] = (
            f"alias:{primary_latin[0]['locale']}" if primary_latin else "sort_name_flipped"
        )
    for row in imslp_urls:
        row["key"] = imslp_key_from_url(row["url"])
    print("Direct artist.name diagnostic:")
    for row in direct_rows:
        print(
            row["id"],
            row["gid"],
            row["name"],
            row["sort_name"],
            "n_composer_works=",
            row["n_composer_works"],
        )
    return link_ids, artists, aliases, imslp_urls, direct_rows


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


def unmatched_reason(
    source_key: str, indexes: dict[str, dict[str, list[dict[str, Any]]]]
) -> tuple[str, list[dict[str, Any]]]:
    all_index = indexes["all"]
    composer_index = indexes["composer"]
    forms = [source_key]
    if "," in source_key:
        forms.append(flip_comma_name(source_key))
    exact_all = []
    for form in forms:
        for field in ("name", "sort_name", "alias"):
            exact_all.extend(all_index[field].get(normalize(form), []))
    exact_all = list({int(row["id"]): row for row in exact_all}.values())
    if exact_all and not any(int(row["n_composer_works"]) > 0 for row in exact_all):
        return "artist_without_works", exact_all
    source_soft = {soft_name(form) for form in forms}
    near = []
    for key in source_soft:
        near.extend(all_index["soft_name"].get(key, []))
    exact_keys = {normalize(form) for form in forms}
    near = [candidate for candidate in near if normalize(candidate["name"]) not in exact_keys and normalize(candidate["sort_name"]) not in exact_keys]
    near = list({int(row["id"]): row for row in near}.values())
    if near:
        return "name_mismatch_candidate", near
    return "no_artist", []


def resolve(
    source_key: str,
    indexes: dict[str, dict[str, list[dict[str, Any]]]],
    source_kind: str,
) -> dict[str, Any]:
    if is_excluded(source_key):
        return {"source_key": source_key, "method": EXCLUDED_METHOD, "n_candidates": 0}
    composer_index = indexes["composer"]
    methods: list[tuple[str, list[dict[str, Any]]]] = []
    if source_kind in {"imslp", "giantmidi"}:
        methods.append(("imslp_url", indexes["all"]["imslp_url"].get(normalize(source_key), [])))
    forms = [source_key]
    if "," in source_key:
        forms.append(flip_comma_name(source_key))
        methods.append(("sort_name", composer_index["sort_name"].get(normalize(source_key), [])))
    for form in forms:
        methods.append(("name", composer_index["name"].get(normalize(form), [])))
    for form in forms:
        methods.append(("alias", composer_index["alias"].get(normalize(form), [])))
    for method, candidates in methods:
        if candidates:
            best = max(candidates, key=lambda row: int(row["n_composer_works"]))
            result = dict(best)
            result.update(
                source_key=source_key,
                method=method + ("_ambiguous" if len(candidates) > 1 else ""),
                n_candidates=len(candidates),
                _candidates=candidates,
            )
            return result
    reason, candidates = unmatched_reason(source_key, indexes)
    return {
        "source_key": source_key,
        "method": "unmatched",
        "n_candidates": 0,
        "unmatched_reason": reason,
        "_candidates": candidates,
    }


def result_row(source_key: str, n_rows: int, result: dict[str, Any]) -> dict[str, Any]:
    return {
        "source_key": source_key,
        "n_rows": n_rows,
        "mb_artist_id": result.get("id", ""),
        "mb_gid": result.get("gid", ""),
        "mb_name": result.get("name", ""),
        "mb_name_latin": result.get("mb_name_latin", ""),
        "mb_name_latin_source": result.get("mb_name_latin_source", ""),
        "mb_sort_name": result.get("sort_name", ""),
        "mb_birth_year": result.get("begin_date_year", ""),
        "mb_death_year": result.get("end_date_year", ""),
        "mb_area": result.get("mb_area", ""),
        "mb_birth_place": result.get("mb_birth_place", ""),
        "n_composer_works": result.get("n_composer_works", 0),
        "method": result["method"],
        "n_candidates": result["n_candidates"],
        "unmatched_reason": result.get("unmatched_reason", ""),
    }


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    frame = pd.DataFrame(rows, columns=columns)
    for column in YEAR_COLUMNS.intersection(columns):
        frame[column] = frame[column].map(
            lambda value: "" if pd.isna(value) or value == "" else str(int(float(value)))
        )
    frame = frame.fillna("")
    frame.to_csv(path, index=False, encoding="utf-8-sig")


def report_section(label: str, rows: list[dict[str, Any]]) -> str:
    eligible = [row for row in rows if row["method"] != EXCLUDED_METHOD]
    hits = [row for row in eligible if row["method"] != "unmatched"]
    weighted_total = sum(int(row["n_rows"]) for row in eligible)
    weighted_hit = sum(int(row["n_rows"]) for row in hits)
    methods = Counter(row["method"] for row in rows)
    lines = [
        f"## {label}",
        f"- 作曲家总数：{len(rows):,}",
        f"- 命中数：{len(hits):,}",
        f"- 排除作曲家数：{sum(row['method'] == EXCLUDED_METHOD for row in rows):,}",
        f"- 排除行数：{sum(int(row['n_rows']) for row in rows if row['method'] == EXCLUDED_METHOD):,}",
        f"- 按行数加权覆盖率（排除项不计入分母）：{weighted_hit:,}/{weighted_total:,} ({weighted_hit / weighted_total:.2%})",
        f"- method 数量：{dict(sorted(methods.items()))}",
        "",
        "### n_rows 分层命中率",
    ]
    for name, predicate in (("1", lambda n: n == 1), ("2 到 9", lambda n: 2 <= n <= 9), ("10 到 99", lambda n: 10 <= n <= 99), ("100 以上", lambda n: n >= 100)):
        bucket = [row for row in eligible if predicate(int(row["n_rows"]))]
        bucket_hits = [row for row in bucket if row["method"] != "unmatched"]
        lines.append(f"- {name}：{len(bucket_hits):,}/{len(bucket):,} ({len(bucket_hits) / len(bucket):.2%})" if bucket else f"- {name}：0/0 (N/A)")
    lines.extend(["", "### 未命中作曲家（按 n_rows 降序，前 50）", ""])
    for row in sorted((row for row in rows if row["method"] == "unmatched"), key=lambda row: (-int(row["n_rows"]), row["source_key"]))[:50]:
        lines.append(f"- `{row['source_key']}` — {row['n_rows']} — {row['unmatched_reason']}")
    lines.extend(["", "### 随机 30 个命中样本", ""])
    sample = pd.DataFrame(hits).sample(n=min(30, len(hits)), random_state=20261110)
    for _, row in sample.iterrows():
        birth = "" if pd.isna(row["mb_birth_year"]) else str(row["mb_birth_year"]).removesuffix(".0")
        death = "" if pd.isna(row["mb_death_year"]) else str(row["mb_death_year"]).removesuffix(".0")
        lines.append(f"- `{row['source_key']}` → `{row['mb_name']}`, {birth}–{death}")
    return "\n".join(lines)


def print_unmatched_report(label: str, rows: list[dict[str, Any]]) -> None:
    print(f"\n{label} unmatched_reason:")
    for reason in ("no_artist", "artist_without_works", "name_mismatch_candidate"):
        subset = sorted((row for row in rows if row.get("unmatched_reason") == reason), key=lambda row: (-int(row["n_rows"]), row["source_key"]))
        print(reason, "keys=", len(subset), "rows=", sum(int(row["n_rows"]) for row in subset))
        for row in subset[:30]:
            print(" ", row["source_key"], row["n_rows"])


def build_validation(
    imslp: pd.DataFrame,
    giant: pd.DataFrame,
    source_rows: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    giant_by_key = giant.groupby("source_key", sort=False)
    for result in source_rows["GiantMIDI"]:
        if result["method"] in {"unmatched", EXCLUDED_METHOD}:
            continue
        group = giant_by_key.get_group(result["source_key"])
        births = [int(value) for value in group["birth"] if str(value).lower() != "unknown" and str(value).isdigit()]
        deaths = [int(value) for value in group["death"] if str(value).lower() != "unknown" and str(value).isdigit()]
        if not births or not deaths:
            continue
        src_birth, src_death = births[0], deaths[0]
        mb_birth, mb_death = result.get("mb_birth_year"), result.get("mb_death_year")
        if mb_birth == "" or mb_death == "" or pd.isna(mb_birth) or pd.isna(mb_death):
            category = "mb_year_missing"
        elif src_birth == int(mb_birth) and src_death == int(mb_death):
            category = "相等"
        elif abs(src_birth - int(mb_birth)) <= 1 and abs(src_death - int(mb_death)) <= 1:
            category = "相差 1 年以内"
        else:
            category = "不一致"
        rows.append({"validation_type": "GiantMIDI_birth_death", "source_key": result["source_key"], "n_rows": result["n_rows"], "mb_gid": result.get("mb_gid", ""), "mb_name": result.get("mb_name", ""), "method": result["method"], "src_birth": src_birth, "src_death": src_death, "mb_birth_year": mb_birth, "mb_death_year": mb_death, "category": category})

    imslp_years = imslp.assign(src_year_first=imslp["Year"].map(first_year)).groupby("Composer")
    for result in source_rows["IMSLP"]:
        mb_birth = result.get("mb_birth_year")
        mb_death = result.get("mb_death_year")
        if result["method"] in {"unmatched", EXCLUDED_METHOD} or mb_birth == "" or pd.isna(mb_birth):
            continue
        group = imslp_years.get_group(result["source_key"])
        valid = [int(value) for value in group["src_year_first"].dropna()]
        if not valid:
            continue
        below = sum(value < int(mb_birth) + 5 for value in valid)
        share = below / len(valid)
        if share > 0.30:
            rows.append({"validation_type": "IMSLP_year_before_birth_plus_5", "source_key": result["source_key"], "n_rows": result["n_rows"], "mb_gid": result.get("mb_gid", ""), "mb_name": result.get("mb_name", ""), "method": result["method"], "src_year_first_count": len(valid), "src_year_first_below_count": below, "share": round(share, 4), "mb_birth_year": mb_birth, "mb_death_year": mb_death, "category": "超过 30%"})

    def missing(value: object) -> bool:
        return value is None or value == "" or pd.isna(value)

    for label, source_result in source_rows.items():
        for result in source_result:
            method = result["method"]
            if (
                (method in {"name", "alias"} or method.endswith("_ambiguous"))
                and missing(result.get("mb_birth_year"))
                and missing(result.get("mb_death_year"))
            ):
                rows.append({"validation_type": "hit_without_mb_life_years", "source_key": result["source_key"], "n_rows": result["n_rows"], "mb_gid": result.get("mb_gid", ""), "mb_name": result.get("mb_name", ""), "method": method, "category": label})
    return rows


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    OUT_DIR.mkdir(exist_ok=True)
    assert_normalize_tests()
    imslp, maestro, giant = read_sources()
    link_ids, artists, aliases, imslp_urls, _ = fetch_mb_data()
    indexes = build_indexes(artists, aliases, imslp_urls)

    imslp_counts = Counter(imslp["Composer"].fillna("").astype(str))
    imslp_results = {key: resolve(key, indexes, "imslp") for key in imslp_counts}
    imslp_rows = [result_row(key, count, imslp_results[key]) for key, count in sorted(imslp_counts.items())]

    maestro = maestro.copy()
    split = maestro["canonical_composer"].str.split(" / ", n=1, expand=True)
    maestro["composer_main"] = split[0]
    maestro["arranger"] = split[1] if split.shape[1] > 1 else ""
    maestro_counts = Counter(maestro["composer_main"].fillna("").astype(str))
    maestro_results = {key: resolve(key, indexes, "maestro") for key in maestro_counts}
    maestro_rows = [result_row(key, count, maestro_results[key]) for key, count in sorted(maestro_counts.items())]

    giant = giant.copy()
    giant["source_key"] = giant["surname"].fillna("") + ", " + giant["firstname"].fillna("")
    giant_counts = Counter(giant["source_key"].astype(str))
    giant_results = {key: resolve(key, indexes, "giantmidi") for key in giant_counts}
    giant_rows = [result_row(key, count, giant_results[key]) for key, count in sorted(giant_counts.items())]

    write_csv(OUT_DIR / "composer_map_imslp.csv", imslp_rows, MAP_COLUMNS)
    write_csv(OUT_DIR / "composer_map_maestro.csv", maestro_rows, MAP_COLUMNS)
    write_csv(OUT_DIR / "composer_map_giantmidi.csv", giant_rows, MAP_COLUMNS)

    component_counts: Counter[tuple[str, str]] = Counter()
    component_titles: dict[str, list[str]] = defaultdict(list)
    for row in maestro.itertuples():
        parts = str(row.canonical_composer).split(" / ", 1)
        component_counts[(parts[0], "composer_main")] += 1
        component_titles[parts[0]].append(row.canonical_title)
        if len(parts) == 2:
            component_counts[(parts[1], "arranger")] += 1
            component_titles[parts[1]].append(row.canonical_title)
    review_rows = []
    for (key, role), count in sorted(component_counts.items()):
        result = resolve(key, indexes, "maestro")
        row = result_row(key, count, result)
        row.update(role=role, example_title=component_titles[key][0], title_count=len(component_titles[key]))
        review_rows.append(row)
    review_columns = ["source_key", "role", "example_title", "title_count"] + MAP_COLUMNS[1:]
    write_csv(OUT_DIR / "maestro_composer_review.csv", review_rows, review_columns)

    composite_rows = []
    for canonical, group in maestro.groupby("canonical_composer", sort=True):
        if " / " not in canonical:
            continue
        main, arranger = canonical.split(" / ", 1)
        titles = list(dict.fromkeys(group["canonical_title"]))[:3]
        main_result, arranger_result = maestro_results[main], resolve(arranger, indexes, "maestro")
        composite_rows.append({
            "canonical_composer": canonical,
            "composer_main_mb_name": main_result.get("name", ""),
            "arranger_mb_name": arranger_result.get("name", ""),
            "composer_main_method": main_result["method"],
            "arranger_method": arranger_result["method"],
            "canonical_title_example_1": titles[0] if titles else "",
            "canonical_title_example_2": titles[1] if len(titles) > 1 else "",
            "canonical_title_example_3": titles[2] if len(titles) > 2 else "",
        })
    write_csv(
        OUT_DIR / "maestro_composite_review.csv",
        composite_rows,
        ["canonical_composer", "composer_main_mb_name", "arranger_mb_name", "composer_main_method", "arranger_method", "canonical_title_example_1", "canonical_title_example_2", "canonical_title_example_3"],
    )

    ambiguous_rows = []
    for label, result_map in (("IMSLP", imslp_results), ("MAESTRO", maestro_results), ("GiantMIDI", giant_results)):
        for key, result in result_map.items():
            if not result["method"].endswith("_ambiguous"):
                continue
            for candidate in result["_candidates"]:
                ambiguous_rows.append({
                    "source": label,
                    "source_key": key,
                    "method": result["method"],
                    "n_candidates": result["n_candidates"],
                    "mb_artist_id": candidate["id"],
                    "mb_gid": candidate["gid"],
                    "mb_name": candidate["name"],
                    "mb_name_latin": candidate["mb_name_latin"],
                    "mb_sort_name": candidate["sort_name"],
                    "mb_birth_year": candidate["begin_date_year"],
                    "mb_death_year": candidate["end_date_year"],
                    "n_composer_works": candidate["n_composer_works"],
                })
    write_csv(OUT_DIR / "composer_ambiguous_review.csv", ambiguous_rows, list(ambiguous_rows[0].keys()) if ambiguous_rows else ["source", "source_key"])

    source_rows = {"IMSLP": imslp_rows, "MAESTRO": maestro_rows, "GiantMIDI": giant_rows}
    validation_rows = build_validation(imslp, giant, source_rows)
    validation_columns = ["validation_type", "source_key", "n_rows", "mb_gid", "mb_name", "method", "src_birth", "src_death", "mb_birth_year", "mb_death_year", "src_year_first_count", "src_year_first_below_count", "share", "category"]
    write_csv(OUT_DIR / "composer_validation.csv", validation_rows, validation_columns)

    # Stage 1c: every MB candidate behind each unmatched key (for artist_without_works / name_mismatch review)
    candidate_rows = []
    for label, result_map, counts in (
        ("IMSLP", imslp_results, imslp_counts),
        ("MAESTRO", maestro_results, maestro_counts),
        ("GiantMIDI", giant_results, giant_counts),
    ):
        for key, result in sorted(result_map.items()):
            if result["method"] != "unmatched":
                continue
            for candidate in result.get("_candidates", []) or [{}]:
                candidate_rows.append({
                    "source": label,
                    "source_key": key,
                    "n_rows": counts[key],
                    "unmatched_reason": result.get("unmatched_reason", ""),
                    "mb_artist_id": candidate.get("id", ""),
                    "mb_gid": candidate.get("gid", ""),
                    "mb_name": candidate.get("name", ""),
                    "mb_sort_name": candidate.get("sort_name", ""),
                    "mb_birth_year": candidate.get("begin_date_year", ""),
                    "mb_death_year": candidate.get("end_date_year", ""),
                    "mb_area": candidate.get("mb_area", ""),
                    "n_composer_works": candidate.get("n_composer_works", ""),
                })
    write_csv(
        OUT_DIR / "composer_unmatched_candidates.csv",
        candidate_rows,
        ["source", "source_key", "n_rows", "unmatched_reason", "mb_artist_id", "mb_gid", "mb_name", "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_area", "n_composer_works"],
    )

    report = "\n\n".join(["# Composer alignment report", report_section("IMSLP", imslp_rows), report_section("MAESTRO", maestro_rows), report_section("GiantMIDI", giant_rows)])
    (OUT_DIR / "composer_report.md").write_text(report + "\n", encoding="utf-8")

    for label, rows in source_rows.items():
        excluded = [row for row in rows if row["method"] == EXCLUDED_METHOD]
        print(f"\n{label} excluded_non_person: keys={len(excluded)}, rows={sum(int(row['n_rows']) for row in excluded)}")
        for row in excluded:
            print(" ", row["source_key"], row["n_rows"])
        print_unmatched_report(label, rows)

    print("\nAmbiguous review rows:", len(ambiguous_rows))
    giant_validation = Counter(row["category"] for row in validation_rows if row["validation_type"] == "GiantMIDI_birth_death")
    print("GiantMIDI birth/death validation:", dict(giant_validation))
    inconsistent = [row for row in validation_rows if row["validation_type"] == "GiantMIDI_birth_death" and row["category"] == "不一致"]
    print("GiantMIDI inconsistent first 50:")
    for row in inconsistent[:50]:
        print(" ", row["source_key"], row["src_birth"], row["src_death"], "vs", row["mb_birth_year"], row["mb_death_year"])
    imslp_validation = [row for row in validation_rows if row["validation_type"] == "IMSLP_year_before_birth_plus_5"]
    print("IMSLP >30% year validation:", len(imslp_validation))
    for row in imslp_validation:
        print(" ", row["source_key"], row["src_year_first_below_count"], "/", row["src_year_first_count"], row["share"])
    no_life_years = [row for row in validation_rows if row["validation_type"] == "hit_without_mb_life_years"]
    print("Hit without MB life years:", len(no_life_years))
    for row in no_life_years:
        print(" ", row["category"], row["source_key"], row["method"])
    print("\nReport summary:")
    print(report)
    print("\nRandom integer-year output verification:")
    for path in (OUT_DIR / "composer_map_imslp.csv", OUT_DIR / "composer_map_maestro.csv", OUT_DIR / "composer_map_giantmidi.csv"):
        sample = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig").sample(n=10, random_state=20261110)
        print(path.name, sample[["mb_birth_year", "mb_death_year"]].to_dict("records"))


if __name__ == "__main__":
    main()
