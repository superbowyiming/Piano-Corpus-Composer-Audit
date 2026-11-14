from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import pandas as pd
import psycopg2
from thefuzz import fuzz, process


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

BASE_DIR = Path(__file__).resolve().parent

FILES = [
    ("imslp_piano_solo.csv", "imslp_piano_solo_mb_aligned.csv", ","),
    ("imslp_piano_solo_with_year.csv", "imslp_piano_solo_with_year_mb_aligned.csv", ","),
    ("maestro-v3.0.0.csv", "maestro-v3.0.0_mb_aligned.csv", ","),
    ("full_music_pieces.tsv", "full_music_pieces_mb_aligned.csv", "\t"),
]

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "musicbrainz_db",
    "user": "musicbrainz",
    "password": "musicbrainz",
}

MB_QUERY = """
WITH parent_works AS (
    SELECT a.id AS artist_id, a.name AS mb_composer, area.name AS mb_nationality,
           birth_area.name AS mb_birth_place,
           a.begin_date_year AS mb_birth_year, a.end_date_year AS mb_death_year,
           w.id AS work_id, w.name AS mb_work_title,
           l.begin_date_year AS composition_start_year,
           l.end_date_year AS composition_end_year
    FROM musicbrainz.artist a
    LEFT JOIN musicbrainz.area ON a.area = area.id
    LEFT JOIN musicbrainz.area birth_area ON a.begin_area = birth_area.id
    JOIN musicbrainz.l_artist_work law ON a.id = law.entity0
    JOIN musicbrainz.work w ON law.entity1 = w.id
    JOIN musicbrainz.link l ON law.link = l.id
    JOIN musicbrainz.link_type lt ON l.link_type = lt.id
    WHERE lt.id = 168 AND a.name IN %s
)
SELECT mb_composer, mb_nationality, mb_birth_place, mb_birth_year, mb_death_year,
       mb_work_title, composition_start_year, composition_end_year
FROM parent_works
UNION ALL
SELECT pw.mb_composer, pw.mb_nationality, pw.mb_birth_place, pw.mb_birth_year, pw.mb_death_year,
       cw.name AS mb_work_title, pw.composition_start_year,
       pw.composition_end_year
FROM parent_works pw
JOIN musicbrainz.l_work_work lww ON pw.work_id = lww.entity0
JOIN musicbrainz.work cw ON lww.entity1 = cw.id
JOIN musicbrainz.link l2 ON lww.link = l2.id
JOIN musicbrainz.link_type lt2 ON l2.link_type = lt2.id
WHERE lt2.id = 278
"""


def normalize_text(value: object) -> str:
    if pd.isna(value):
        return ""
    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def clean_composer_name(value: object) -> str:
    if pd.isna(value):
        return ""

    name = re.sub(r"\s+", " ", str(value).strip())
    if name.count(",") == 1:
        last_name, first_name = [part.strip() for part in name.split(",", 1)]
        if last_name and first_name:
            return f"{first_name} {last_name}"
    return name


def infer_column(
    columns: Iterable[str],
    exact_names: Iterable[str],
    keywords: Iterable[str],
) -> Optional[str]:
    columns = list(columns)
    lower_to_original = {column.casefold(): column for column in columns}

    for name in exact_names:
        if name.casefold() in lower_to_original:
            return lower_to_original[name.casefold()]

    ranked_columns = []
    for column in columns:
        lowered = column.casefold()
        score = sum(keyword in lowered for keyword in keywords)
        if score:
            ranked_columns.append((score, -len(column), column))

    if ranked_columns:
        ranked_columns.sort(reverse=True)
        return ranked_columns[0][2]
    return None


def infer_source_columns(df: pd.DataFrame) -> Tuple[str, str]:
    columns = list(df.columns)

    firstname_column = next(
        (
            column
            for column in columns
            if column.casefold() in {"firstname", "first_name", "given_name"}
        ),
        None,
    )
    surname_column = next(
        (
            column
            for column in columns
            if column.casefold() in {"surname", "last_name", "family_name"}
        ),
        None,
    )

    if firstname_column and surname_column:
        composer_column = "__combined_composer__"
        df[composer_column] = (
            df[firstname_column].fillna("").astype(str).str.strip()
            + " "
            + df[surname_column].fillna("").astype(str).str.strip()
        ).str.strip()
    else:
        composer_column = infer_column(
            columns,
            exact_names=(
                "composer",
                "canonical_composer",
                "composer_name",
                "artist",
                "author",
                "name",
            ),
            keywords=("composer", "artist", "author", "performer", "name"),
        )

    title_column = infer_column(
        columns,
        exact_names=(
            "work title",
            "work_title",
            "canonical_title",
            "title",
            "music",
            "piece",
            "work",
        ),
        keywords=("title", "music", "work", "piece"),
    )

    if composer_column is None:
        raise ValueError(f"Unable to infer composer column from {columns}")
    if title_column is None:
        raise ValueError(f"Unable to infer title column from {columns}")

    return composer_column, title_column


def load_source_file(path: Path, separator: str) -> pd.DataFrame:
    return pd.read_csv(
        path,
        sep=separator,
        dtype=str,
        keep_default_na=True,
        encoding="utf-8",
        encoding_errors="replace",
    )


def fetch_musicbrainz_data(composer_names: List[str]) -> pd.DataFrame:
    columns = [
        "mb_composer",
        "mb_nationality",
        "mb_birth_place",
        "mb_birth_year",
        "mb_death_year",
        "mb_work_title",
        "composition_start_year",
        "composition_end_year",
    ]
    if not composer_names:
        return pd.DataFrame(columns=columns)

    connection = None
    cursor = None
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        cursor = connection.cursor()
        cursor.execute(MB_QUERY, (tuple(composer_names),))
        rows = cursor.fetchall()
        result_columns = [description[0] for description in cursor.description]
        return pd.DataFrame(rows, columns=result_columns)
    except psycopg2.Error:
        logging.exception("MusicBrainz database query failed.")
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


def remove_movement_suffix(title: str) -> str:
    patterns = (
        r"\s*:\s*(?:[IVXLCDM]+|[A-Z])\.\s+.+$",
        r"\s*[-–—]\s*(?:movement|mvt\.?|part|book)\s+\d+.*$",
        r"\s*\(\s*(?:[IVXLCDM]+|[A-Z])\.\s+.+\)$",
    )
    result = title.strip()
    for pattern in patterns:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE)
    return result.strip()


def is_movement_title(title: str) -> bool:
    return bool(
        re.search(
            r"\s*:\s*(?:[IVXLCDM]+|[A-Z])\.\s+",
            title,
            flags=re.IGNORECASE,
        )
    )


def build_musicbrainz_index(
    df_mb: pd.DataFrame,
) -> Dict[str, List[Dict[str, object]]]:
    index: Dict[str, List[Dict[str, object]]] = {}
    for record in df_mb.to_dict(orient="records"):
        composer_key = normalize_text(record.get("mb_composer", ""))
        title = str(record.get("mb_work_title", "") or "").strip()
        if not composer_key or not title:
            continue
        record["_title_key"] = normalize_text(title)
        record["_parent_title"] = remove_movement_suffix(title)
        index.setdefault(composer_key, []).append(record)
    return index


def choose_work_match(
    source_title: str,
    composer_records: List[Dict[str, object]],
) -> Optional[Dict[str, object]]:
    if not composer_records:
        return None

    source_title = str(source_title).strip()
    if not source_title:
        return None

    source_key = normalize_text(source_title)
    exact_matches = [
        record for record in composer_records
        if record["_title_key"] == source_key
    ]
    if exact_matches:
        return exact_matches[0]

    if is_movement_title(source_title):
        movement_records = [
            record for record in composer_records
            if is_movement_title(str(record.get("mb_work_title", "")))
        ]
        movement_titles = [
            str(record["mb_work_title"]) for record in movement_records
        ]
        if movement_titles:
            movement_match = process.extractOne(
                source_title,
                movement_titles,
                scorer=fuzz.token_set_ratio,
            )
            if movement_match and movement_match[1] > 85:
                return movement_records[movement_titles.index(movement_match[0])]

    titles = [str(record["mb_work_title"]) for record in composer_records]
    best_match = process.extractOne(
        source_title,
        titles,
        scorer=fuzz.token_set_ratio,
    )
    if best_match and best_match[1] > 85:
        return composer_records[titles.index(best_match[0])]

    parent_source_title = remove_movement_suffix(source_title)
    parent_source_key = normalize_text(parent_source_title)
    parent_records = [
        record for record in composer_records
        if normalize_text(str(record["_parent_title"])) == parent_source_key
        and normalize_text(str(record["mb_work_title"]))
        == normalize_text(str(record["_parent_title"]))
    ]
    if parent_records:
        return parent_records[0]

    parent_records = [
        record for record in composer_records
        if normalize_text(str(record["mb_work_title"]))
        == normalize_text(str(record["_parent_title"]))
    ] or composer_records
    parent_titles = [str(record["_parent_title"]) for record in parent_records]
    parent_match = process.extractOne(
        parent_source_title,
        parent_titles,
        scorer=fuzz.token_set_ratio,
    )
    if parent_match and parent_match[1] > 85:
        return parent_records[parent_titles.index(parent_match[0])]
    return None


def align_dataframe(
    df: pd.DataFrame,
    composer_column: str,
    title_column: str,
    mb_index: Dict[str, List[Dict[str, object]]],
) -> pd.DataFrame:
    mb_columns = [
        "mb_composer",
        "mb_nationality",
        "mb_birth_place",
        "mb_birth_year",
        "mb_death_year",
        "mb_work_title",
        "composition_start_year",
        "composition_end_year",
    ]
    aligned_records = []
    for _, row in df.iterrows():
        composer = clean_composer_name(row[composer_column])
        title = "" if pd.isna(row[title_column]) else str(row[title_column])
        matched = choose_work_match(
            title,
            mb_index.get(normalize_text(composer), []),
        )
        aligned_records.append(
            {
                column: matched.get(column, pd.NA) if matched else pd.NA
                for column in mb_columns
            }
        )
    return pd.concat(
        [df, pd.DataFrame(aligned_records, index=df.index)],
        axis=1,
    )


def main() -> None:
    loaded_files = []
    all_composers = set()

    for input_name, output_name, separator in FILES:
        input_path = BASE_DIR / input_name
        df = load_source_file(input_path, separator)
        composer_column, title_column = infer_source_columns(df)
        df["__clean_composer__"] = df[composer_column].map(clean_composer_name)
        all_composers.update(
            composer for composer in df["__clean_composer__"] if composer
        )
        loaded_files.append(
            (
                df,
                "__clean_composer__",
                title_column,
                BASE_DIR / output_name,
            )
        )
        logging.info(
            "Loaded %s: %d rows; composer=%s; title=%s",
            input_name,
            len(df),
            composer_column,
            title_column,
        )

    df_mb = fetch_musicbrainz_data(sorted(all_composers))
    logging.info("Retrieved %d MusicBrainz rows.", len(df_mb))
    mb_index = build_musicbrainz_index(df_mb)

    for df, composer_column, title_column, output_path in loaded_files:
        aligned_df = align_dataframe(
            df,
            composer_column,
            title_column,
            mb_index,
        )
        aligned_df.drop(columns=["__clean_composer__"], inplace=True)
        aligned_df.to_csv(output_path, index=False, encoding="utf-8-sig")
        logging.info("Created %s", output_path)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.exception("Alignment process failed.")
        raise
