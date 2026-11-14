from __future__ import annotations

import glob
import logging
import os
import re
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

BASE_DIR = Path(__file__).resolve().parent
STANDARD_COLUMNS = [
    "composer",
    "work_title",
    "nationality",
    "birth_place",
    "birth_year",
    "death_year",
    "composition_year",
]


def normalize_name(value: object) -> object:
    if pd.isna(value):
        return pd.NA

    text = re.sub(r"\s+", " ", str(value).strip())
    if not text:
        return pd.NA

    if "," in text:
        last_name, first_name = text.split(",", 1)
        text = f"{first_name.strip()} {last_name.strip()}".strip()

    return re.sub(r"\s+", " ", text)


def normalize_text(value: object) -> object:
    if pd.isna(value):
        return pd.NA

    text = re.sub(r"\s+", " ", str(value).strip())
    return text if text else pd.NA


def extract_year(value: object) -> object:
    if pd.isna(value):
        return pd.NA

    match = re.search(r"(\d{4})", str(value))
    return match.group(1) if match else pd.NA


def has_value(value: object) -> bool:
    return not pd.isna(value) and str(value).strip() != ""


def find_column(
    dataframe: pd.DataFrame,
    candidates: Iterable[str],
) -> Optional[str]:
    by_name = {column.casefold(): column for column in dataframe.columns}
    for candidate in candidates:
        column = by_name.get(candidate.casefold())
        if column is not None:
            return column
    return None


def first_available(
    dataframe: pd.DataFrame,
    candidates: Iterable[str],
    converter,
) -> pd.Series:
    result = pd.Series(pd.NA, index=dataframe.index, dtype="object")

    for candidate in candidates:
        column = find_column(dataframe, (candidate,))
        if column is None:
            continue

        values = dataframe[column].apply(converter)
        result = result.where(result.apply(has_value), values)

    return result


def build_metadata(dataframe: pd.DataFrame) -> pd.DataFrame:
    composer = first_available(
        dataframe,
        (
            "mb_composer",
            "composer",
            "canonical_composer",
            "__clean_composer__",
            "__combined_composer__",
        ),
        normalize_name,
    )
    work_title = first_available(
        dataframe,
        (
            "mb_work_title",
            "Work Title",
            "work_title",
            "canonical_title",
            "title",
            "music",
        ),
        normalize_text,
    )

    nationality_column = find_column(dataframe, ("mb_nationality",))
    birth_place_column = find_column(dataframe, ("mb_birth_place",))
    nationality = (
        dataframe[nationality_column].apply(normalize_text)
        if nationality_column is not None
        else pd.Series(pd.NA, index=dataframe.index, dtype="object")
    )
    birth_place = (
        dataframe[birth_place_column].apply(normalize_text)
        if birth_place_column is not None
        else pd.Series(pd.NA, index=dataframe.index, dtype="object")
    )

    mb_birth_year = first_available(
        dataframe,
        ("mb_birth_year",),
        extract_year,
    )
    mb_death_year = first_available(
        dataframe,
        ("mb_death_year",),
        extract_year,
    )
    birth_year = first_available(dataframe, ("birth",), extract_year)
    death_year = first_available(dataframe, ("death",), extract_year)
    birth_year = mb_birth_year.where(mb_birth_year.apply(has_value), birth_year)
    death_year = mb_death_year.where(mb_death_year.apply(has_value), death_year)

    start_year = first_available(
        dataframe,
        ("composition_start_year",),
        extract_year,
    )
    end_year = first_available(
        dataframe,
        ("composition_end_year",),
        extract_year,
    )
    source_year = first_available(
        dataframe,
        ("Year", "year"),
        extract_year,
    )

    composition_year = pd.Series(pd.NA, index=dataframe.index, dtype="object")
    for index in dataframe.index:
        start = start_year.loc[index]
        end = end_year.loc[index]
        if has_value(start) and has_value(end):
            composition_year.loc[index] = (
                start if str(start) == str(end) else f"{start}-{end}"
            )
        elif has_value(start):
            composition_year.loc[index] = start
        elif has_value(end):
            composition_year.loc[index] = end
        elif has_value(source_year.loc[index]):
            composition_year.loc[index] = source_year.loc[index]

    return pd.DataFrame(
        {
            "composer": composer,
            "work_title": work_title,
            "nationality": nationality,
            "birth_place": birth_place,
            "birth_year": birth_year,
            "death_year": death_year,
            "composition_year": composition_year,
        },
        index=dataframe.index,
    )


def payload_columns(input_path: Path) -> list[str]:
    filename = input_path.name.casefold()
    if filename.startswith("imslp"):
        return ["URL"]
    if filename.startswith("maestro"):
        return ["split", "midi_filename", "audio_filename", "duration"]
    return []


def corpus_path(input_path: Path) -> Path:
    core_name = re.sub(
        r"_mb_aligned(?:_\d+)?$",
        "",
        input_path.stem,
        flags=re.IGNORECASE,
    )
    return input_path.with_name(f"{core_name}_corpus.csv")


def process_file(input_path: Path) -> None:
    dataframe = pd.read_csv(
        input_path,
        dtype=str,
        keep_default_na=True,
        encoding="utf-8",
        encoding_errors="replace",
    )
    metadata = build_metadata(dataframe)
    requested_payload = payload_columns(input_path)
    available_payload = [
        column for column in requested_payload if column in dataframe.columns
    ]

    result = pd.concat(
        [metadata, dataframe[available_payload]],
        axis=1,
    )
    output_path = corpus_path(input_path)
    result.to_csv(output_path, index=False, encoding="utf-8-sig")
    logging.info(
        "Created %s: %d rows, %d columns",
        output_path.name,
        len(result),
        len(result.columns),
    )


def main() -> None:
    os.chdir(BASE_DIR)
    input_paths = sorted(
        Path(path)
        for path in glob.glob("*mb_aligned*.csv")
        if not path.casefold().endswith("_corpus.csv")
    )
    if not input_paths:
        raise FileNotFoundError("No files matched '*mb_aligned*.csv'.")

    for input_path in input_paths:
        process_file(input_path)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        logging.exception("Aligned input files were not found.")
        raise
    except (pd.errors.ParserError, UnicodeError, ValueError):
        logging.exception("CSV parsing or schema conversion failed.")
        raise
    except Exception:
        logging.exception("Unexpected corpus processing failure.")
        raise
