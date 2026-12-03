"""Stage 1c baseline: statistics of the stage-1b composer maps, read from the backup in archive/out_stage1b/.

Writes out/stage1_composer/stage1c_baseline.csv (long format: source, metric, value). Reads nothing from the database.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
BACKUP_DIR = BASE_DIR / "archive" / "out_stage1b"
OUT_DIR = BASE_DIR / "out" / "stage1_composer"
SOURCES = {
    "IMSLP": "composer_map_imslp.csv",
    "MAESTRO": "composer_map_maestro.csv",
    "GiantMIDI": "composer_map_giantmidi.csv",
}
EXCLUDED = "excluded_non_person"


def map_stats(frame: pd.DataFrame) -> dict[str, int]:
    n_rows = frame["n_rows"].astype(int)
    excluded = frame["method"] == EXCLUDED
    hit = ~excluded & (frame["method"] != "unmatched")
    stats = {
        "composer_keys": len(frame),
        "excluded_keys": int(excluded.sum()),
        "excluded_rows": int(n_rows[excluded].sum()),
        "hit_keys": int(hit.sum()),
        "eligible_rows": int(n_rows[~excluded].sum()),
        "hit_rows": int(n_rows[hit].sum()),
    }
    for method, count in Counter(frame["method"]).items():
        stats[f"method:{method}"] = count
    for reason, group in frame[frame["method"] == "unmatched"].groupby("unmatched_reason"):
        stats[f"reason_keys:{reason}"] = len(group)
        stats[f"reason_rows:{reason}"] = int(group["n_rows"].astype(int).sum())
    return stats


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = []
    for source, filename in SOURCES.items():
        frame = pd.read_csv(BACKUP_DIR / filename, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        for metric, value in map_stats(frame).items():
            rows.append({"source": source, "metric": metric, "value": value})
    pd.DataFrame(rows).to_csv(OUT_DIR / "stage1c_baseline.csv", index=False, encoding="utf-8-sig")
    for row in rows:
        if row["metric"] in {"composer_keys", "hit_keys", "hit_rows", "eligible_rows", "excluded_keys", "excluded_rows"}:
            print(row["source"], row["metric"], row["value"])


if __name__ == "__main__":
    main()
