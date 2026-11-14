from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Iterable, Optional

import pandas as pd


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATTERN = "*_mb_aligned.csv"

NAME_COLUMN_NAMES = {
    "composer",
    "canonical_composer",
    "__combined_composer__",
    "mb_composer",
    "__clean_composer__",
}

YEAR_COLUMN_NAMES = {
    "year",
    "mb_birth_year",
    "mb_death_year",
    "composition_start_year",
    "composition_end_year",
    "birth",
    "death",
}


def force_clean_name(name: object) -> object:
    """Convert `Lastname, Firstname` to `Firstname Lastname`."""
    if pd.isna(name):
        return pd.NA

    text = re.sub(r"\s+", " ", str(name).strip())
    if not text:
        return pd.NA

    if "," in text:
        last_name, first_name = text.split(",", 1)
        last_name = last_name.strip()
        first_name = first_name.strip()
        text = f"{first_name} {last_name}".strip()

    return re.sub(r"\s+", " ", text)


def force_clean_year(year_val: object) -> object:
    """Extract the first four-digit year and return it as a string."""
    if pd.isna(year_val):
        return pd.NA

    match = re.search(r"(\d{4})", str(year_val))
    if match is None:
        return pd.NA

    return match.group(1)


def present(value: object) -> bool:
    return not pd.isna(value) and str(value).strip() != ""


def first_existing_column(
    dataframe: pd.DataFrame,
    candidates: Iterable[str],
) -> Optional[str]:
    columns_by_lower_name = {
        column.casefold(): column for column in dataframe.columns
    }
    for candidate in candidates:
        if candidate.casefold() in columns_by_lower_name:
            return columns_by_lower_name[candidate.casefold()]
    return None


def clean_columns(dataframe: pd.DataFrame) -> pd.DataFrame:
    name_columns = [
        column
        for column in dataframe.columns
        if column.casefold() in {name.casefold() for name in NAME_COLUMN_NAMES}
        or "composer" in column.casefold()
    ]
    for column in name_columns:
        dataframe[column] = dataframe[column].apply(force_clean_name)

    year_columns = [
        column
        for column in dataframe.columns
        if column.casefold() in {year.casefold() for year in YEAR_COLUMN_NAMES}
    ]
    for column in year_columns:
        dataframe[column] = dataframe[column].apply(force_clean_year)

    return dataframe


def make_final_composition_year(dataframe: pd.DataFrame) -> None:
    start_column = first_existing_column(
        dataframe,
        ("composition_start_year",),
    )
    end_column = first_existing_column(
        dataframe,
        ("composition_end_year",),
    )
    source_year_column = first_existing_column(dataframe, ("Year", "year"))

    def select_composition_year(row: pd.Series) -> object:
        start = row[start_column] if start_column else pd.NA
        end = row[end_column] if end_column else pd.NA

        if present(start) and present(end):
            return start if str(start) == str(end) else f"{start}-{end}"
        if present(start):
            return start
        if present(end):
            return end

        if source_year_column:
            source_year = row[source_year_column]
            if present(source_year):
                return source_year

        return pd.NA

    dataframe["final_composition_year"] = dataframe.apply(
        select_composition_year,
        axis=1,
    )

    columns_to_drop = [
        column
        for column in (start_column, end_column, source_year_column)
        if column is not None
    ]
    if columns_to_drop:
        dataframe.drop(columns=columns_to_drop, inplace=True)


def apply_birth_death_priority(dataframe: pd.DataFrame) -> None:
    for mb_name, source_name in (
        ("mb_birth_year", "birth"),
        ("mb_death_year", "death"),
    ):
        mb_column = first_existing_column(dataframe, (mb_name,))
        source_column = first_existing_column(dataframe, (source_name,))
        if mb_column is None or source_column is None:
            continue

        dataframe[source_name] = dataframe[mb_column].where(
            dataframe[mb_column].apply(present),
            dataframe[source_column],
        )


def clean_file(path: Path) -> None:
    dataframe = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=True,
        encoding="utf-8",
        encoding_errors="replace",
    )

    dataframe = clean_columns(dataframe)
    make_final_composition_year(dataframe)
    apply_birth_death_priority(dataframe)

    temporary_columns = [
        column
        for column in dataframe.columns
        if column.casefold() in {"__combined_composer__", "__clean_composer__"}
    ]
    if temporary_columns:
        dataframe.drop(columns=temporary_columns, inplace=True)

    dataframe.to_csv(path, index=False, encoding="utf-8-sig")
    logging.info("Cleaned and overwritten %s (%d rows)", path.name, len(dataframe))


def main() -> None:
    files = sorted(BASE_DIR.glob(INPUT_PATTERN))
    if len(files) != 4:
        raise FileNotFoundError(
            f"Expected exactly 4 files matching {INPUT_PATTERN!r}, "
            f"found {len(files)}: {[file.name for file in files]}"
        )

    for path in files:
        clean_file(path)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        logging.exception("Required `_mb_aligned_2.csv` files are missing.")
        raise
    except (pd.errors.ParserError, UnicodeError, ValueError):
        logging.exception("CSV parsing or data cleaning failed.")
        raise
    except Exception:
        logging.exception("Unexpected cleaning failure.")
        raise
