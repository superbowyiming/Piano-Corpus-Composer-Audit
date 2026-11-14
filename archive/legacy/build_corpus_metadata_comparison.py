from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import psycopg2


BASE_DIR = Path(__file__).resolve().parent
RAW_OUTPUT_PATH = BASE_DIR / "raw_combined_corpus.csv"
MB_OUTPUT_PATH = BASE_DIR / "musicbrainz_aligned_database_2.csv"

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
SELECT pw.mb_composer, pw.mb_nationality, pw.mb_birth_place, pw.mb_birth_year,
       pw.mb_death_year, cw.name AS mb_work_title, pw.composition_start_year,
       pw.composition_end_year
FROM parent_works pw
JOIN musicbrainz.l_work_work lww ON pw.work_id = lww.entity0
JOIN musicbrainz.work cw ON lww.entity1 = cw.id
JOIN musicbrainz.link l2 ON lww.link = l2.id
JOIN musicbrainz.link_type lt2 ON l2.link_type = lt2.id
WHERE lt2.id = 278
"""


def clean_composer_name(name: Any) -> str | None:
    if pd.isna(name):
        return None

    text = str(name).strip()
    if not text:
        return None
    if "," in text:
        surname, given_names = (part.strip() for part in text.split(",", 1))
        text = f"{given_names} {surname}".strip()
    return text or None


def clean_series(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip()


def read_core_frame(
    path: Path,
    composer_column: str,
    title_column: str,
    year_column: str,
    source: str,
) -> pd.DataFrame:
    frame = pd.read_csv(path, encoding="utf-8")
    return pd.DataFrame(
        {
            "unified_composer": clean_series(frame[composer_column]),
            "unified_work_title": clean_series(frame[title_column]),
            "original_year": clean_series(frame[year_column]),
            "dataset_source": source,
        }
    )


def read_giantmidi(path: Path) -> pd.DataFrame:
    # Detect the delimiter because the checked-in file is tab-delimited, while
    # some GiantMIDI exports use commas.
    with path.open("r", encoding="utf-8", newline="") as handle:
        header = handle.readline()
    delimiter = "\t" if header.count("\t") > header.count(",") else ","
    frame = pd.read_csv(path, sep=delimiter, encoding="utf-8")
    first_name = clean_series(frame["firstname"]).fillna("")
    surname = clean_series(frame["surname"]).fillna("")
    composer = (first_name + " " + surname).str.replace(r"\s+", " ", regex=True).str.strip()
    return pd.DataFrame(
        {
            "unified_composer": composer,
            "unified_work_title": clean_series(frame["music"]),
            "original_year": pd.NA,
            "dataset_source": "GiantMIDI",
        }
    )


def load_raw_combined() -> pd.DataFrame:
    frames = [
        read_core_frame(
            BASE_DIR / "imslp_piano_solo.csv",
            "Composer",
            "Work Title",
            "Year",
            "IMSLP",
        ),
        read_core_frame(
            BASE_DIR / "imslp_piano_solo_with_year.csv",
            "Composer",
            "Work Title",
            "Year",
            "IMSLP",
        ),
        read_core_frame(
            BASE_DIR / "maestro-v3.0.0.csv",
            "canonical_composer",
            "canonical_title",
            "year",
            "MAESTRO",
        ),
        read_giantmidi(BASE_DIR / "full_music_pieces.csv"),
    ]
    return pd.concat(frames, ignore_index=True)


def fetch_musicbrainz_clean(composers: tuple[str, ...]) -> pd.DataFrame:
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
    if not composers:
        return pd.DataFrame(columns=columns)

    connection = None
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            cursor.execute(MB_QUERY, (composers,))
            rows = cursor.fetchall()
            result_columns = [description[0] for description in cursor.description]
        return pd.DataFrame(rows, columns=result_columns)
    except psycopg2.Error as error:
        raise RuntimeError("MusicBrainz PostgreSQL query failed") from error
    finally:
        if connection is not None:
            connection.close()


def main() -> None:
    df_raw_combined = load_raw_combined()
    print("Raw row counts by source:")
    print(df_raw_combined["dataset_source"].value_counts())
    df_raw_combined.to_csv(RAW_OUTPUT_PATH, index=False, encoding="utf-8-sig")

    cleaned_composers = (
        df_raw_combined["unified_composer"]
        .map(clean_composer_name)
        .dropna()
        .drop_duplicates()
    )
    clean_composers_list = tuple(cleaned_composers.tolist())
    print(f"Unique cleaned composers: {len(clean_composers_list):,}")

    df_mb_clean = fetch_musicbrainz_clean(clean_composers_list)
    df_mb_clean.to_csv(MB_OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"MusicBrainz rows: {len(df_mb_clean):,}")
    print(f"Wrote raw corpus to {RAW_OUTPUT_PATH}")
    print(f"Wrote MusicBrainz dictionary to {MB_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
