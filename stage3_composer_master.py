"""Stage 3 (composer part): one row per MusicBrainz composer, for the conference table.

Reads (read only):
  out/stage1_composer/composer_map_imslp.csv, composer_map_maestro.csv, composer_map_giantmidi.csv
  out/stage2_work/maestro_aligned.csv          (MAESTRO arranger rows, same source as plan section 2.6)
  raw/full_music_pieces.tsv                    (GiantMIDI src_nationality, birth, death, kept as-is)
  the local MusicBrainz database               (area types, part-of chain, artist ended flag)
Writes (only to OUT_DIR):
  composer_master.csv, composer_master_report.md, composer_not_in_master.csv

Rules (user decisions 2026-11-16, out/stage3_composer/stage3_composer_plan.md section 10):
- only usable_for_corpus = yes matches enter the table; one row per mb_gid
- every standard value comes from MB only; source values stay in src_*_<source> columns
- nationality_approx: mb_area as-is when its type is Country, or when it is one of the 9 kept Subdivisions
  (SUBDIVISIONS_KEPT, user 2026-11-17); other Subdivisions, City and Municipality -> nearest Country along
  "part of"; area without type (e.g. Europe) -> empty; no birth-place fallback
- sources are aggregated by mb_gid separately and joined with merge(validate="one_to_one"); no pd.concat
"""
from __future__ import annotations

import hashlib
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg2

from stage1_composer_alignment import DB_CONFIG

BASE_DIR = Path(__file__).resolve().parent
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"
STAGE2_ALIGNED = BASE_DIR / "out" / "stage2_work" / "maestro_aligned.csv"
GIANTMIDI_RAW = BASE_DIR / "raw" / "full_music_pieces.tsv"
OUT_DIR = BASE_DIR / "out" / "stage3_composer"

SOURCES = {"IMSLP": "imslp", "MAESTRO": "maestro", "GiantMIDI": "giantmidi"}
MAP_FILES = {s: STAGE1_DIR / f"composer_map_{suffix}.csv" for s, suffix in SOURCES.items()}

# ---- numbers from the plan (stage3_composer_plan.md); any difference stops the script
EXPECTED_GIDS = 7930
EXPECTED_USABLE_ROWS = {"IMSLP": 25969, "MAESTRO": 1276, "GiantMIDI": 125674}
EXPECTED_ARRANGER_ROWS_WITH_GID = 47
EXPECTED_NATIONALITY_ROWS = {"IMSLP": 24952, "MAESTRO": 1276, "GiantMIDI": 121898}
EXPECTED_EXCLUDED = {"IMSLP": (7, 378), "MAESTRO": (0, 0), "GiantMIDI": (41, 942)}
EXPECTED_STRATA = {  # bucket: (keys, rows, usable keys, usable rows, high rows)
    "IMSLP": {"1": (5347, 5347, 971, 971, 965), "2-9": (3992, 14750, 1301, 5178, 5156),
              "10-99": (1109, 27357, 609, 15993, 15957), "100+": (37, 6371, 25, 3827, 3827)},
    "MAESTRO": {"1": (16, 16, 16, 16, 16), "2-9": (13, 55, 13, 55, 55),
                "10-99": (10, 371, 10, 371, 371), "100+": (5, 834, 5, 834, 834)},
    "GiantMIDI": {"1": (11986, 11986, 1660, 1660, 1656), "2-9": (10931, 41924, 3463, 14926, 14902),
                  "10-99": (4176, 113558, 2537, 75312, 75203), "100+": (293, 45146, 218, 33776, 33776)},
}
EXPECTED_REASONS = {  # reason: (keys, rows); excluded_non_person is reported separately
    "IMSLP": {"no_artist": (6881, 25178), "artist_without_works": (588, 2360), "name_mismatch_candidate": (62, 157),
              "ambiguous_unresolved": (24, 61), "alias_unverified": (24, 100)},
    "MAESTRO": {},
    "GiantMIDI": {"no_artist": (17149, 75178), "artist_without_works": (2003, 10160),
                  "name_mismatch_candidate": (164, 566), "ambiguous_unresolved": (85, 513),
                  "alias_unverified": (107, 523)},
}
EXPECTED_YEAR_CONFLICT = {"IMSLP": (12, 64), "MAESTRO": (0, 0), "GiantMIDI": (17, 137)}
EXPECTED_MULTI_KEY_GROUPS = 9
# MAESTRO rows whose composer is mislabelled (user decision 5 = (b): not corrected, listed as known errors)
MAESTRO_LABEL_ERRORS = [
    ("Claude Debussy", "Barcarolle, Op. 60", "Frédéric Chopin"),
    ("Frédéric Chopin", 'Variations and Fugue in E-flat Major, Op. 35, "Eroica"', "Ludwig van Beethoven"),
    ("Frédéric Chopin", "Preludes, Book II, L 123, VI. Général Lavine - eccentric", "Claude Debussy"),
    ("Domenico Scarlatti", "Sonata in D Major, K. 576", "Wolfgang Amadeus Mozart"),
    ("Franz Schubert", "Valse-Caprice No. 6 from Soirees de Vienne", "Franz Liszt (based on Schubert)"),
]
NATIONALITY_TYPES_AS_IS = {"Country"}
NATIONALITY_TYPES_CLIMB = {"City", "Municipality"}
# Subdivisions kept as-is (user 2026-11-17; matched by area name AND type Subdivision); all other Subdivisions climb
SUBDIVISIONS_KEPT = ["Flanders", "England", "Scotland", "Wales", "Northern Ireland", "Québec", "Wallonie",
                     "País Vasco", "Galicia"]
EXPECTED_SUBDIVISIONS_CLIMBED = {"Missouri", "New York", "New Jersey", "Michigan", "Louisiana", "Georgia", "Pennsylvania",
                                 "Baden-Württemberg", "Lancashire", "Orkney Islands", "Napoli", "Verona"}
EXPECTED_NOTE_KEYS_ROWS = {  # tag: source: (keys, rows)
    "subdivision": {"IMSLP": (20, 170), "MAESTRO": (1, 6), "GiantMIDI": (239, 3417)},
    "subdivision_to_country": {"IMSLP": (5, 20), "MAESTRO": (0, 0), "GiantMIDI": (10, 71)},
}
# previous version of the table (backup before the 2026-11-17 revision): only these columns may differ
PREVIOUS_MASTER = BASE_DIR / "archive" / "stage3_r1" / "composer_master.csv"
COLUMNS_ALLOWED_TO_CHANGE = {"nationality_approx", "nationality_note"}
NOTE_TAGS = ["historical_state", "subdivision", "subdivision_to_country", "city_to_country", "no_country",
             "birth_country_differs"]
YEAR_COLUMNS = ["mb_birth_year", "mb_death_year", "src_year_first_min_imslp", "src_year_first_max_imslp"]
SRC_YEAR_TEXT_COLUMNS = ["src_birth_giantmidi", "src_death_giantmidi"]  # raw GiantMIDI text: digits or "unknown"
SAMPLE_SEED = 20261116

MASTER_COLUMNS = [
    "mb_gid", "mb_name_latin", "mb_name", "mb_sort_name",
    "mb_birth_year", "mb_death_year", "mb_ended",
    "nationality_approx", "nationality_note",
    "mb_area", "mb_area_type", "mb_area_ended", "mb_area_country", "mb_birth_place", "mb_birth_country",
    "in_imslp", "n_rows_imslp", "src_keys_imslp", "method_imslp", "confidence_imslp",
    "in_maestro", "n_rows_maestro", "n_rows_maestro_arranger", "method_maestro",
    "in_giantmidi", "n_rows_giantmidi", "src_keys_giantmidi", "method_giantmidi", "confidence_giantmidi",
    "src_nationality_giantmidi", "src_birth_giantmidi", "src_death_giantmidi",
    "src_year_first_min_imslp", "src_year_first_max_imslp",
    "any_year_conflict",
]


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    frame.to_csv(path, index=False, encoding="utf-8-sig", lineterminator="\n")


def year_text(value) -> str:
    return "" if value is None else str(int(value))


def pct(a: int, b: int) -> str:
    return f"{a:,}/{b:,}（{a / b:.2%}）" if b else f"{a:,}/0"


def bucket(n: int) -> str:
    return "1" if n == 1 else "2-9" if n < 10 else "10-99" if n < 100 else "100+"


def reason_of(row) -> str:
    if row["method"] == "excluded_non_person":
        return "excluded_non_person"
    if row["method"].startswith("alias_unverified"):
        return "alias_unverified"
    if row["method"] == "ambiguous_unresolved":
        return "ambiguous_unresolved"
    if row["method"] == "unmatched" and row["unmatched_reason"]:
        return row["unmatched_reason"]
    stop(f"没进总表的 key 出现了没见过的类别：{row['source_key']!r} method={row['method']!r}")


def md_table(header: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return lines


# --------------------------------------------------------------------------- inputs
def load_maps() -> dict[str, pd.DataFrame]:
    maps = {}
    for source, path in MAP_FILES.items():
        frame = read_csv(path)
        frame["n"] = frame["n_rows"].astype(int)
        frame["source"] = source
        maps[source] = frame
    return maps


def fetch_mb(gids: list[str]) -> tuple[dict, dict, dict]:
    connection = psycopg2.connect(**DB_CONFIG)
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'part of' "
                       "AND entity_type0 = 'area' AND entity_type1 = 'area'")
        ids = cursor.fetchall()
        check(len(ids) == 1, f"link_type 'part of'（area→area）应唯一，查到 {ids}")
        part_of = ids[0][0]
        cursor.execute("""SELECT a.gid::text, a.name, a.sort_name, a.begin_date_year, a.end_date_year,
                                 a.ended, a.area, a.begin_area
                          FROM musicbrainz.artist a WHERE a.gid::text = ANY(%s)""", (gids,))
        artists = {r[0]: dict(name=r[1], sort_name=r[2], birth=r[3], death=r[4], ended=r[5], area=r[6], begin_area=r[7])
                   for r in cursor.fetchall()}
        check(len(artists) == len(gids), f"库里找到 {len(artists)} 个 artist，应是 {len(gids)}")
        cursor.execute("""SELECT ar.id, ar.name, t.name, ar.ended, ar.begin_date_year, ar.end_date_year
                          FROM musicbrainz.area ar LEFT JOIN musicbrainz.area_type t ON t.id = ar.type""")
        areas = {r[0]: dict(name=r[1], type=r[2] or "", ended=r[3], begin=r[4], end=r[5]) for r in cursor.fetchall()}
        cursor.execute("""SELECT l.entity0, l.entity1 FROM musicbrainz.l_area_area l
                          JOIN musicbrainz.link k ON k.id = l.link WHERE k.link_type = %s""", (part_of,))
        parents: dict[int, set[int]] = defaultdict(set)
        for whole, part in cursor.fetchall():  # entity0 = whole, entity1 = part
            parents[part].add(whole)
    finally:
        connection.close()
    return artists, areas, {"parents": parents, "part_of": part_of}


def nearest_countries(area_id, areas, parents) -> frozenset:
    """Nearest Country-type areas along every part-of path; the area itself when it is a Country."""
    if area_id is None:
        return frozenset()
    if areas[area_id]["type"] == "Country":
        return frozenset([area_id])
    found, seen, stack = set(), {area_id}, [area_id]
    while stack:
        current = stack.pop()
        for parent in parents.get(current, ()):
            if parent in seen:
                continue
            seen.add(parent)
            if areas[parent]["type"] == "Country":
                found.add(parent)
            else:
                stack.append(parent)
    return frozenset(found)


# --------------------------------------------------------------------------- main
def main() -> None:
    started = datetime.now()
    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    maps = load_maps()
    usable = {s: m[m["usable_for_corpus"] == "yes"].copy() for s, m in maps.items()}
    for s, u in usable.items():
        check(int(u["n"].sum()) == EXPECTED_USABLE_ROWS[s], f"{s} usable 行数 {u['n'].sum()}，应是 {EXPECTED_USABLE_ROWS[s]}")
        check((u["mb_gid"] != "").all(), f"{s} 有 usable = yes 但没有 mb_gid 的行")

    gids = sorted(set().union(*(set(u["mb_gid"]) for u in usable.values())))
    check(len(gids) == EXPECTED_GIDS, f"不同 mb_gid {len(gids)} 个，应是 {EXPECTED_GIDS}")
    artists, areas, graph = fetch_mb(gids)
    parents = graph["parents"]

    # ---- names: the same gid must carry the same names in every map
    names: dict[str, tuple[str, str, str]] = {}
    for s, u in usable.items():
        for gid, latin, name, sort_name in zip(u["mb_gid"], u["mb_name_latin"], u["mb_name"], u["mb_sort_name"]):
            value = (latin, name, sort_name)
            check(names.setdefault(gid, value) == value, f"{gid} 在不同来源里的名字不一致：{names[gid]} 对 {value}")

    # ---- MB part (one row per gid)
    mb_rows = []
    subdivision_ids: dict[str, set[int]] = defaultdict(set)  # Subdivision name -> area ids used in the table
    for gid in gids:
        if artists[gid]["area"] is not None and areas[artists[gid]["area"]]["type"] == "Subdivision":
            subdivision_ids[areas[artists[gid]["area"]]["name"]].add(artists[gid]["area"])
    for name in SUBDIVISIONS_KEPT:
        check(len(subdivision_ids.get(name, set())) == 1,
              f"保留的 Subdivision {name!r} 在总表里对应 {len(subdivision_ids.get(name, set()))} 个 area，应恰好 1 个")
    kept_ids = {next(iter(subdivision_ids[name])) for name in SUBDIVISIONS_KEPT}
    climbed = sorted(set(subdivision_ids) - set(SUBDIVISIONS_KEPT))
    check(set(climbed) == EXPECTED_SUBDIVISIONS_CLIMBED,
          f"被上溯的 Subdivision 是 {climbed}，预期是 {sorted(EXPECTED_SUBDIVISIONS_CLIMBED)}")
    for gid in gids:
        a = artists[gid]
        latin, name, sort_name = names[gid]
        check(name == a["name"] and sort_name == a["sort_name"], f"{gid} 的名字和库里不一致")
        area_id, birth_id = a["area"], a["begin_area"]
        area = areas[area_id] if area_id is not None else None
        area_type = area["type"] if area else ""
        area_c = nearest_countries(area_id, areas, parents)
        birth_c = nearest_countries(birth_id, areas, parents)
        notes = []
        if not area:
            nationality = ""
        elif area_type in NATIONALITY_TYPES_AS_IS:
            nationality = area["name"]
        elif area_type == "Subdivision" and area_id in kept_ids:
            nationality = area["name"]
            notes.append("subdivision")
        elif area_type in NATIONALITY_TYPES_CLIMB or area_type == "Subdivision":
            check(len(area_c) == 1, f"{gid} 的 area {area['name']}（{area_type}）上溯到 {len(area_c)} 个国家，应恰好 1 个")
            nationality = areas[next(iter(area_c))]["name"]
            notes.append("subdivision_to_country" if area_type == "Subdivision" else "city_to_country")
        elif area_type == "":
            nationality = ""
        else:
            stop(f"{gid} 的 area {area['name']} 类型是 {area_type}，用户的规则里没有这种类型")
        if area and area_type == "Country" and area["ended"]:
            notes.append("historical_state")
        if area and not area_c:
            notes.append("no_country")
        if area_c and birth_c and not (area_c & birth_c):
            notes.append("birth_country_differs")
        notes = [t for t in NOTE_TAGS if t in notes]
        mb_rows.append({
            "mb_gid": gid, "mb_name_latin": latin, "mb_name": name, "mb_sort_name": sort_name,
            "mb_birth_year": year_text(a["birth"]), "mb_death_year": year_text(a["death"]),
            "mb_ended": "yes" if a["ended"] else "no",
            "nationality_approx": nationality, "nationality_note": "; ".join(notes),
            "mb_area": area["name"] if area else "", "mb_area_type": area_type,
            "mb_area_ended": ("yes" if area["ended"] else "no") if area else "",
            "mb_area_country": "; ".join(sorted(areas[c]["name"] for c in area_c)),
            "mb_birth_place": areas[birth_id]["name"] if birth_id is not None else "",
            "mb_birth_country": "; ".join(sorted(areas[c]["name"] for c in birth_c)),
        })
    mb_part = pd.DataFrame(mb_rows)

    # the stage-1 map values must equal the database values
    by_gid = mb_part.set_index("mb_gid")
    for s, u in usable.items():
        for col in ["mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place"]:
            bad = int((u[col].values != by_gid.loc[u["mb_gid"], col].values).sum())
            check(bad == 0, f"{s} 的 {col} 有 {bad} 行和库里不一致")

    # ---- GiantMIDI raw values (one value per key, checked)
    giant_raw = pd.read_csv(GIANTMIDI_RAW, sep="\t", dtype=str, encoding="utf-8")
    giant_raw["source_key"] = giant_raw["surname"].fillna("") + ", " + giant_raw["firstname"].fillna("")
    giant_src = {}
    for col in ["nationality", "birth", "death"]:
        values = giant_raw.groupby("source_key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((values.map(len) > 1).sum()) == 0, f"GiantMIDI 原表里同一个 key 的 {col} 不止一个值")
        giant_src[col] = values.map(lambda v: v[0])

    # ---- per-source aggregation by mb_gid (each source on its own; joined below with merge)
    def aggregate(source: str) -> pd.DataFrame:
        suffix = SOURCES[source]
        u = usable[source].sort_values(["mb_gid", "n", "source_key"], ascending=[True, False, True])
        rows = []
        for gid, group in u.groupby("mb_gid", sort=True):
            row = {"mb_gid": gid, f"in_{suffix}": "yes", f"n_rows_{suffix}": int(group["n"].sum()),
                   f"method_{suffix}": "; ".join(group["method"]),
                   f"_year_conflict_{suffix}": any(m.endswith("_year_conflict") for m in group["method"])}
            if source != "MAESTRO":
                row[f"src_keys_{suffix}"] = "; ".join(group["source_key"])
                row[f"confidence_{suffix}"] = "; ".join(group["confidence"])
            if source == "IMSLP":
                mins = [int(x) for x in group["src_year_first_min"] if x]
                maxs = [int(x) for x in group["src_year_first_max"] if x]
                row["src_year_first_min_imslp"] = str(min(mins)) if mins else ""
                row["src_year_first_max_imslp"] = str(max(maxs)) if maxs else ""
            if source == "GiantMIDI":
                for col, out in [("nationality", "src_nationality_giantmidi"), ("birth", "src_birth_giantmidi"),
                                 ("death", "src_death_giantmidi")]:
                    row[out] = "; ".join(giant_src[col][k] for k in group["source_key"])
            rows.append(row)
        return pd.DataFrame(rows)

    master = mb_part
    for source in SOURCES:
        master = master.merge(aggregate(source), on="mb_gid", how="left", validate="one_to_one")

    # ---- MAESTRO arranger rows (maestro_aligned.csv, as in plan section 2.6)
    aligned = read_csv(STAGE2_ALIGNED)
    check(len(aligned) == 1276, f"maestro_aligned.csv 有 {len(aligned)} 行，应是 1,276")
    pairs = aligned.groupby(["composer_main", "composer_mb_gid"]).size()
    cmap = maps["MAESTRO"].set_index("source_key")
    check(all(cmap.loc[k, "mb_gid"] == g for k, g in pairs.index), "maestro_aligned.csv 的 composer_mb_gid 和 composer_map 不一致")
    arr = aligned[aligned["arranger"] != ""]
    arr_with_gid = arr[arr["arranger_mb_gid"] != ""]
    check(len(arr_with_gid) == EXPECTED_ARRANGER_ROWS_WITH_GID,
          f"MAESTRO 有 gid 的改编行 {len(arr_with_gid)}，应是 {EXPECTED_ARRANGER_ROWS_WITH_GID}")
    arr_counts = arr_with_gid.groupby("arranger_mb_gid").agg(
        arranger=("arranger", "first"), n=("arranger", "size")).reset_index()
    in_master = arr_counts["arranger_mb_gid"].isin(set(gids))
    arranger_only = arr_counts[~in_master].sort_values(["n", "arranger"], ascending=[False, True])
    arranger_no_gid = arr[arr["arranger_mb_gid"] == ""].groupby("arranger").size()
    arr_join = arr_counts[in_master].rename(columns={"arranger_mb_gid": "mb_gid", "n": "n_rows_maestro_arranger"})
    master = master.merge(arr_join[["mb_gid", "n_rows_maestro_arranger"]], on="mb_gid", how="left", validate="one_to_one")
    check(int(master["n_rows_maestro_arranger"].fillna(0).sum()) + int(arranger_only["n"].sum())
          == EXPECTED_ARRANGER_ROWS_WITH_GID, "改编行在总表和只当改编者两部分的合计不是 47")

    # ---- fill and format
    for suffix in SOURCES.values():
        master[f"in_{suffix}"] = master[f"in_{suffix}"].fillna("no")
        master[f"n_rows_{suffix}"] = master[f"n_rows_{suffix}"].fillna(0).astype(int).astype(str)
    master["n_rows_maestro_arranger"] = master["n_rows_maestro_arranger"].fillna(0).astype(int).astype(str)
    conflict_cols = [f"_year_conflict_{s}" for s in SOURCES.values()]
    master["any_year_conflict"] = master[conflict_cols].fillna(False).astype(bool).any(axis=1).map({True: "yes", False: "no"})
    master = master.drop(columns=conflict_cols).fillna("")
    check(set(master.columns) == set(MASTER_COLUMNS), f"列不对：多 {set(master.columns) - set(MASTER_COLUMNS)}，少 {set(MASTER_COLUMNS) - set(master.columns)}")
    master = master[MASTER_COLUMNS].sort_values(["mb_sort_name", "mb_gid"]).reset_index(drop=True)

    # ---- assertions on the table
    check(master["mb_gid"].is_unique and len(master) == EXPECTED_GIDS, "mb_gid 不唯一或行数不是 7,930")
    for s, suffix in SOURCES.items():
        total = int(master[f"n_rows_{suffix}"].astype(int).sum())
        check(total == EXPECTED_USABLE_ROWS[s], f"总表 n_rows_{suffix} 合计 {total}，应是 {EXPECTED_USABLE_ROWS[s]}")
        nat = int(master.loc[master["nationality_approx"] != "", f"n_rows_{suffix}"].astype(int).sum())
        check(nat == EXPECTED_NATIONALITY_ROWS[s], f"{s} nationality_approx 非空 {nat} 行，应是 {EXPECTED_NATIONALITY_ROWS[s]}")
    for col in YEAR_COLUMNS:
        check(master[col].str.fullmatch(r"\d{0,4}").all(), f"年份列 {col} 有不是整数字符串的值")
    for col in SRC_YEAR_TEXT_COLUMNS:
        check(master[col].str.fullmatch(r"((\d{1,4}|unknown)(; (\d{1,4}|unknown))*)?").all(),
              f"{col} 有既不是整数也不是 unknown 的值")
    check(all(isinstance(v, str) for col in master.columns for v in master[col]), "总表里有不是文字的值")

    # ---- compare with the previous version of the table (only COLUMNS_ALLOWED_TO_CHANGE may differ)
    check(PREVIOUS_MASTER.exists(), f"找不到上一版总表 {PREVIOUS_MASTER}")
    previous = read_csv(PREVIOUS_MASTER)
    check(list(previous.columns) == list(master.columns), "新旧总表的列不同")
    check(list(previous["mb_gid"]) == list(master["mb_gid"]), "新旧总表的行（mb_gid 和顺序）不同")
    differs = previous.values != master.values
    changed_cols = {col: int(differs[:, i].sum()) for i, col in enumerate(master.columns) if differs[:, i].any()}
    check(set(changed_cols) <= COLUMNS_ALLOWED_TO_CHANGE, f"除了 {sorted(COLUMNS_ALLOWED_TO_CHANGE)} 还有列变了：{changed_cols}")
    changed_rows = master[differs.any(axis=1)].copy()
    changed_rows["old_nationality_approx"] = previous.loc[changed_rows.index, "nationality_approx"]
    changed_rows["old_nationality_note"] = previous.loc[changed_rows.index, "nationality_note"]

    # ---- not in master
    not_rows = []
    for s, m in maps.items():
        rest = m[m["usable_for_corpus"] != "yes"].copy()
        rest["reason"] = [reason_of(r) for _, r in rest.iterrows()]
        not_rows.append(rest)
    not_in = {s: r for s, r in zip(maps, not_rows)}
    not_columns = ["source", "source_key", "n_rows", "reason", "method", "unmatched_reason", "mb_gid",
                   "mb_name_latin", "alt_mb_gids", "alias_check"]
    not_frame_parts = [r.sort_values(["n", "source_key"], ascending=[False, True])[not_columns] for r in not_rows]

    # ======================================================================= report (all checks run before any file is written)
    R: list[str] = []
    finished = datetime.now()
    R += ["# 阶段 3：作曲家总表报告", "",
          f"- 脚本：stage3_composer_master.py，SHA-256 前 8 位 **{script_sha}**",
          f"- 运行时间：{started:%Y-%m-%d %H:%M:%S} 到 {finished:%H:%M:%S}",
          f"- 输出：out/stage3_composer/composer_master.csv（{len(master):,} 行，一个 MB 作曲家一行）、"
          "composer_not_in_master.csv、本报告。",
          f"- link_type 'part of'（area→area）按名字查到唯一的 id {graph['part_of']}；方向 entity0 是整体、entity1 是部分。",
          "- 只用 usable_for_corpus = yes 的匹配。标准列的值都只来自 MB；来源自己的值放在带来源后缀的 src_ 列里。",
          "- 所有断言都通过了（不过会停，不会写出报告）：mb_gid 唯一且 7,930 行；n_rows 合计 IMSLP 25,969、MAESTRO 1,276、"
          "GiantMIDI 125,674；MAESTRO 有 gid 的改编行 47；nationality_approx 非空 IMSLP 24,952、MAESTRO 1,276、"
          "GiantMIDI 121,898 行；年份列只有整数或空；第 2 节的分层和原因表和计划一致；"
          "保留的 9 个 Subdivision 各自只对应一个 area，被上溯的 Subdivision 正好是预期的 12 个，"
          "subdivision 和 subdivision_to_country 的 key 数和行数和预期一致；和上一版总表比，只有 nationality_approx、nationality_note 变了。",
          "- composer_map 里的生卒年、mb_area、mb_birth_place 和库里逐个比过，一致。", ""]

    R += ["## 0. 和上一版总表的差异", "",
          f"上一版：{PREVIOUS_MASTER.relative_to(BASE_DIR).as_posix()}（2026-11-17 修改前的备份）。这次的改动：Subdivision 只原样保留 9 个"
          f"（{'、'.join(SUBDIVISIONS_KEPT)}），其余上溯到最近的 Country，标记 subdivision_to_country。", "",
          f"- 行数：两版都是 {len(master):,} 行，mb_gid 和顺序完全相同。",
          f"- 变了的行：{len(changed_rows)} 行（{len(changed_rows)} 位作曲家）。",
          "- 变了的列：" + "、".join(f"{c}（{n} 行）" for c, n in changed_cols.items()) + "；其他 "
          f"{len(master.columns) - len(changed_cols)} 列逐个值不变。", ""]
    R += md_table(["mb_gid", "作曲家", "mb_area", "nationality_approx（旧 → 新）", "nationality_note（旧 → 新）"],
                  [[r["mb_gid"][:8], r["mb_name_latin"], r["mb_area"],
                    f"{r['old_nationality_approx']} → {r['nationality_approx']}",
                    f"{r['old_nationality_note'] or '（空）'} → {r['nationality_note'] or '（空）'}"]
                   for _, r in changed_rows.sort_values(["mb_area", "mb_sort_name"]).iterrows()]) + [""]

    # per-source key-level frame joined with master attributes
    attrs = master.set_index("mb_gid")
    key_frames = {}
    for s, u in usable.items():
        k = u[["source_key", "n", "mb_gid", "method"]].copy()
        for col in ["nationality_approx", "nationality_note", "mb_birth_year", "mb_death_year", "mb_area",
                    "mb_area_type", "mb_area_country", "mb_name_latin"]:
            k[col] = attrs.loc[k["mb_gid"], col].values
        key_frames[s] = k

    # ---- 1 coverage
    R += ["## 1. 覆盖率", "",
          "两个分母：(甲) usable 的 key 和行；(乙) 来源的全部 key 和行（排除 excluded_non_person）。"
          "**稿子用分母 (乙)。** \"作曲家数\" 在各来源里按来源的 key 数（一个 key 是来源里的一个作曲家字符串）；"
          "最后一行是三个来源合起来、按 MB 作曲家（mb_gid）数。", ""]
    denom = {}
    for s, m in maps.items():
        d = m[m["method"] != "excluded_non_person"]
        ex = m[m["method"] == "excluded_non_person"]
        check((len(ex), int(ex["n"].sum())) == EXPECTED_EXCLUDED[s], f"{s} 排除项和计划不一致")
        denom[s] = (len(d), int(d["n"].sum()))
    metrics = [("nationality_approx", lambda f: f["nationality_approx"] != ""),
               ("生年", lambda f: f["mb_birth_year"] != ""),
               ("卒年", lambda f: f["mb_death_year"] != ""),
               ("生卒年都有", lambda f: (f["mb_birth_year"] != "") & (f["mb_death_year"] != ""))]
    for label, fn in metrics:
        rows = []
        for s, k in key_frames.items():
            hit = k[fn(k)]
            rows.append([s, pct(len(hit), len(k)), pct(int(hit["n"].sum()), int(k["n"].sum())),
                         pct(len(hit), denom[s][0]), pct(int(hit["n"].sum()), denom[s][1])])
        hit_g = master[fn(master)]
        rows.append(["三个来源合起来（mb_gid）", pct(len(hit_g), len(master)), "", "", ""])
        R += [f"### {label}", ""] + md_table(["来源", "(甲) key", "(甲) 行", "(乙) key", "(乙) 行"], rows) + [""]
    R += ["分母 (乙)：IMSLP " + f"{denom['IMSLP'][0]:,} 个 key、{denom['IMSLP'][1]:,} 行；MAESTRO {denom['MAESTRO'][0]} 个、"
          f"{denom['MAESTRO'][1]:,} 行；GiantMIDI {denom['GiantMIDI'][0]:,} 个、{denom['GiantMIDI'][1]:,} 行。", ""]

    # ---- 2 strata and reasons
    R += ["## 2. 按 n_rows 分层，以及没进总表的原因", "",
          "### 2.1 分层（排除项不计入；括号里是占该层的比例）", ""]
    rows = []
    for s, m in maps.items():
        d = m[m["method"] != "excluded_non_person"].copy()
        d["b"] = d["n"].map(bucket)
        for b in ["1", "2-9", "10-99", "100+"]:
            g = d[d["b"] == b]
            us, hi = g[g["usable_for_corpus"] == "yes"], g[g["confidence"] == "high"]
            got = (len(g), int(g["n"].sum()), len(us), int(us["n"].sum()), int(hi["n"].sum()))
            check(got == EXPECTED_STRATA[s][b], f"{s} 分层 {b} 是 {got}，计划里是 {EXPECTED_STRATA[s][b]}")
            rows.append([s, b, f"{got[0]:,}", f"{got[1]:,}", pct(got[2], got[0]), pct(got[3], got[1]), pct(got[4], got[1])])
    R += md_table(["来源", "n_rows", "key 数", "行数", "usable 的 key", "usable 的行", "high 的行"], rows) + [""]
    R += ["### 2.2 没进总表的原因（排除项单列）", ""]
    rows = []
    order = ["no_artist", "artist_without_works", "name_mismatch_candidate", "ambiguous_unresolved", "alias_unverified"]
    labels = {"no_artist": "no_artist（MB 里根本没有这个名字）", "artist_without_works": "artist_without_works",
              "name_mismatch_candidate": "name_mismatch_candidate", "ambiguous_unresolved": "ambiguous_unresolved",
              "alias_unverified": "alias_unverified"}
    for s, r in not_in.items():
        rr = r[r["reason"] != "excluded_non_person"]
        got = {reason: (len(g), int(g["n"].sum())) for reason, g in rr.groupby("reason")}
        check(got == EXPECTED_REASONS[s], f"{s} 没进总表的原因 {got}，计划里是 {EXPECTED_REASONS[s]}")
    for reason in order:
        rows.append([labels[reason]] + [
            (lambda g: f"{len(g):,} 个，{int(g['n'].sum()):,} 行")(not_in[s][not_in[s]["reason"] == reason]) for s in SOURCES])
    rows.append(["合计"] + [(lambda g: f"{len(g):,} 个，{int(g['n'].sum()):,} 行")(not_in[s][not_in[s]["reason"] != "excluded_non_person"]) for s in SOURCES])
    rows.append(["（另）excluded_non_person，不计入分母"] + [
        (lambda g: f"{len(g):,} 个，{int(g['n'].sum()):,} 行")(not_in[s][not_in[s]["reason"] == "excluded_non_person"]) for s in SOURCES])
    R += md_table(["原因", "IMSLP", "MAESTRO", "GiantMIDI"], rows) + [""]
    for s in ["IMSLP", "GiantMIDI"]:
        rr = not_in[s][not_in[s]["reason"] != "excluded_non_person"]
        na = rr[rr["reason"] == "no_artist"]
        R.append(f"- {s}：没进总表的 {int(rr['n'].sum()):,} 行里，{int(na['n'].sum()):,} 行"
                 f"（{na['n'].sum() / rr['n'].sum():.1%}）是 MB 里根本没有这个人。")
    R += ["- alias_unverified 的 key 不进总表（CLAUDE.md 第 8 节），mb_ 列保留在 composer_map 里，也列在 composer_not_in_master.csv。", ""]

    # ---- 3 nationality distribution
    R += ["## 3. nationality_approx 的分布", "", "空值写作（空）。", ""]
    for s, k in key_frames.items():
        kk = k.assign(nat=k["nationality_approx"].replace("", "（空）"))
        by_keys = kk.groupby("nat").size().sort_values(ascending=False)
        by_rows = kk.groupby("nat")["n"].sum().sort_values(ascending=False)
        nk, nr = len(kk), int(kk["n"].sum())
        R += [f"### 3.{list(SOURCES).index(s) + 1} {s}（{nk:,} 个 key，{nr:,} 行；共 {kk['nat'].nunique()} 个取值）", ""]
        left = [[i + 1, v, f"{c:,}", f"{c / nk:.2%}"] for i, (v, c) in enumerate(by_keys.head(30).items())]
        right = [[i + 1, v, f"{c:,}", f"{c / nr:.2%}"] for i, (v, c) in enumerate(by_rows.head(30).items())]
        R += ["按 key 数：", ""] + md_table(["#", "nationality_approx", "key 数", "占比"], left) + [""]
        R += ["按行数：", ""] + md_table(["#", "nationality_approx", "行数", "占比"], right) + [""]
    g = master.assign(nat=master["nationality_approx"].replace("", "（空）")).groupby("nat").size().sort_values(ascending=False)
    R += [f"### 3.4 三个来源合起来，按 MB 作曲家数（{len(master):,} 位；共 {len(g)} 个取值）", ""]
    R += md_table(["#", "nationality_approx", "作曲家数", "占比"],
                  [[i + 1, v, f"{c:,}", f"{c / len(master):.2%}"] for i, (v, c) in enumerate(g.head(30).items())]) + [""]

    # ---- 4 note tags
    R += ["## 4. nationality_note 的标记", "",
          "一个作曲家可以有几个标记。行数按各来源分列（不加总）。", ""]
    rows = []
    for tag in NOTE_TAGS:
        has = master[master["nationality_note"].str.split("; ").map(lambda t: tag in t)]
        rows.append([tag, f"{len(has):,}"] + [
            f"{int((has[f'in_{x}'] == 'yes').sum()):,} 个，{int(has[f'n_rows_{x}'].astype(int).sum()):,} 行" for x in SOURCES.values()])
    none = master[master["nationality_note"] == ""]
    rows.append(["（没有标记）", f"{len(none):,}"] + [
        f"{int((none[f'in_{x}'] == 'yes').sum()):,} 个，{int(none[f'n_rows_{x}'].astype(int).sum()):,} 行" for x in SOURCES.values()])
    R += md_table(["标记", "作曲家数", "IMSLP", "MAESTRO", "GiantMIDI"], rows) + [""]
    for tag, expected in EXPECTED_NOTE_KEYS_ROWS.items():
        for s, k in key_frames.items():
            hit = k[k["nationality_note"].str.split("; ").map(lambda t: tag in t)]
            got = (len(hit), int(hit["n"].sum()))
            check(got == expected[s], f"{s} 的 {tag} 是 {got[0]} 个 key、{got[1]} 行，预期 {expected[s][0]} 个、{expected[s][1]} 行")
    R += ["- historical_state：area 是已不存在的国家（类型 Country 且 ended）。",
          "- subdivision：area 是保留的 9 个 Subdivision 之一（" + "、".join(SUBDIVISIONS_KEPT) + "），nationality_approx 原样照抄。",
          "- subdivision_to_country：area 是其他 Subdivision（例如美国的州），nationality_approx 是上溯到的最近的 Country（2026-11-17 起）。",
          "- city_to_country：area 是 City 或 Municipality，nationality_approx 是上溯到的最近的 Country。",
          "- no_country：area 上溯不到国家（都是没有类型的 Europe），nationality_approx 留空。",
          "- birth_country_differs：出生地今天所属的国家和 area 所属的国家没有交集（口径同计划第 2.4 节）。只作标注。", ""]

    # ---- 5 three lists
    def area_list(mask_fn, value_fn) -> list[list]:
        rows = []
        values = defaultdict(lambda: {s: [0, 0] for s in SOURCES})
        for s, k in key_frames.items():
            for _, r in k[mask_fn(k)].iterrows():
                values[value_fn(r)][s][0] += 1
                values[value_fn(r)][s][1] += int(r["n"])
        for value, per in sorted(values.items(), key=lambda kv: (-sum(v[1] for v in kv[1].values()), kv[0])):
            rows.append(list(value) + [f"{per[s][0]} 个，{per[s][1]:,} 行" if per[s][0] else "" for s in SOURCES])
        return rows

    R += ["## 5. 清单", "", "排序按三个来源的行数之和（只用于排序，不是表里的列）。", "",
          "### 5.1 类型是 Subdivision 的 area", "",
          "#### 5.1.1 原样保留的 9 个（nationality_approx = area，标记 subdivision）", ""]
    sub_rows = area_list(lambda k: (k["mb_area_type"] == "Subdivision") & k["mb_area"].isin(SUBDIVISIONS_KEPT),
                         lambda r: (r["mb_area"], r["mb_area_country"]))
    check(len(sub_rows) == len(SUBDIVISIONS_KEPT), f"保留的 Subdivision 清单有 {len(sub_rows)} 个，应是 9 个")
    R += md_table(["area", "今天所属的国家（mb_area_country，只作参考）", "IMSLP", "MAESTRO", "GiantMIDI"], sub_rows) + [""]
    R += ["#### 5.1.2 上溯到国家的（原 area → nationality_approx，标记 subdivision_to_country）", ""]
    climb_rows = area_list(lambda k: (k["mb_area_type"] == "Subdivision") & ~k["mb_area"].isin(SUBDIVISIONS_KEPT),
                           lambda r: (r["mb_area"], r["nationality_approx"]))
    check({r[0] for r in climb_rows} == EXPECTED_SUBDIVISIONS_CLIMBED, "上溯的 Subdivision 清单和预期的 12 个不同")
    R += md_table(["原来的 area", "nationality_approx", "IMSLP", "MAESTRO", "GiantMIDI"], climb_rows) + [""]
    R += ["### 5.2 由城市上溯的（City 或 Municipality → Country）", ""]
    city_rows = area_list(lambda k: k["mb_area_type"].isin(NATIONALITY_TYPES_CLIMB),
                          lambda r: (f"{r['mb_area']}（{r['mb_area_type']}）", r["nationality_approx"]))
    R += md_table(["原来的 area", "nationality_approx", "IMSLP", "MAESTRO", "GiantMIDI"], city_rows) + [""]
    R += ["### 5.3 已不存在的国家（原样保留）", ""]
    hist_rows = area_list(lambda k: k["nationality_note"].str.contains("historical_state"),
                          lambda r: (r["mb_area"], next(f"{a['begin']} 到 {a['end']}" for a in areas.values()
                                                         if a["name"] == r["mb_area"] and a["type"] == "Country" and a["ended"])))
    R += md_table(["area", "存在年份（MB 的 area 记录）", "IMSLP", "MAESTRO", "GiantMIDI"], hist_rows) + [""]

    # ---- 6 Russia vs Soviet Union
    R += ["## 6. 苏联时期的记法不统一（只列，不改）", "",
          "条件：MB 生年在 1880 到 1960 之间（含两端），mb_area 是 Russia 或 Soviet Union。", ""]
    by = pd.to_numeric(master["mb_birth_year"].where(master["mb_birth_year"] != ""), errors="raise")
    soviet = master[by.between(1880, 1960) & master["mb_area"].isin(["Russia", "Soviet Union"])]
    rows = []
    for area_name in ["Russia", "Soviet Union"]:
        g = soviet[soviet["mb_area"] == area_name]
        rows.append([area_name, f"{len(g):,}"] + [
            f"{int((g[f'in_{x}'] == 'yes').sum())} 个，{int(g[f'n_rows_{x}'].astype(int).sum()):,} 行" for x in SOURCES.values()])
    R += md_table(["mb_area", "作曲家数", "IMSLP", "MAESTRO", "GiantMIDI"], rows) + [""]
    soviet_counts = {a: int((soviet["mb_area"] == a).sum()) for a in ["Russia", "Soviet Union"]}
    soviet_examples = {}
    for area_name in ["Russia", "Soviet Union"]:
        g = soviet[soviet["mb_area"] == area_name].copy()
        g["_sum"] = sum(g[f"n_rows_{x}"].astype(int) for x in SOURCES.values())
        g = g.sort_values(["_sum", "mb_sort_name"], ascending=[False, True]).head(15)
        soviet_examples[area_name] = list(g["mb_name_latin"].head(3))
        R += [f"{area_name}，按行数前 15（排序用三个来源行数之和）：", ""]
        R += md_table(["#", "作曲家", "生卒", "IMSLP", "MAESTRO", "GiantMIDI"],
                      [[i + 1, r["mb_name_latin"], f"{r['mb_birth_year']}-{r['mb_death_year']}",
                        r["n_rows_imslp"], r["n_rows_maestro"], r["n_rows_giantmidi"]]
                       for i, (_, r) in enumerate(g.iterrows())]) + [""]

    # ---- 7 birth-year bins
    R += ["## 7. 生年分布（50 年一段）", ""]
    bins = sorted({(int(y) // 50) * 50 for y in master["mb_birth_year"] if y})
    rows = []
    for b0 in bins + [None]:
        label = f"{b0} 到 {b0 + 49}" if b0 is not None else "（生年空）"
        row = [label]
        for s, k in key_frames.items():
            sel = k[k["mb_birth_year"] == ""] if b0 is None else \
                k[k["mb_birth_year"].map(lambda y: bool(y) and (int(y) // 50) * 50 == b0)]
            row += [f"{len(sel):,}", f"{int(sel['n'].sum()):,}"]
        rows.append(row)
    R += md_table(["生年", "IMSLP key", "IMSLP 行", "MAESTRO key", "MAESTRO 行", "GiantMIDI key", "GiantMIDI 行"], rows) + [""]

    # ---- 8 known issues
    R += ["## 8. 已知问题", "", "### 8.1 area 是 Europe（上溯不到国家，nationality_approx 留空）", ""]
    eu = []
    for s, k in key_frames.items():
        for _, r in k[k["nationality_note"].str.contains("no_country")].sort_values("n", ascending=False).iterrows():
            eu.append([s, r["source_key"], r["mb_area"], r["n"]])
    R += md_table(["来源", "key", "mb_area", "行数"], eu) + [""]

    R += ["### 8.2 MAESTRO 标错作曲家的 5 行（用户决定不改，方案 (b)）", "",
          "这 5 行在总表里仍算在 MAESTRO 写的作曲家名下；作曲家集合、国籍、生卒年不受影响，有关作曲家的 MAESTRO 行数最多差 2 行。", ""]
    rows = []
    for composer, title, actual in MAESTRO_LABEL_ERRORS:
        hit = aligned[(aligned["canonical_composer"] == composer) & (aligned["canonical_title"] == title)]
        check(len(hit) == 1, f"MAESTRO 标错的那一行找不到或不止一行：{composer} / {title}")
        r = hit.iloc[0]
        rows.append([composer, title, actual, r["composer_main"], r["match_method"],
                     r["mb_work_name"] or "（无）"])
    R += md_table(["MAESTRO 写的作曲家", "标题", "实际", "总表里算在", "作品层", "作品"], rows) + [""]

    R += ["### 8.3 一个 mb_gid 对应几个 key（总表里合并成一行，这次不改）", ""]
    rows = []
    for s, u in usable.items():
        for gid, g in u.groupby("mb_gid"):
            if len(g) > 1:
                rows.append([s, gid[:8], names[gid][0], "；".join(f"{k}（{n} 行，{m}）" for k, n, m in
                                                             zip(g["source_key"], g["n"], g["method"]))])
    check(len(rows) == EXPECTED_MULTI_KEY_GROUPS, f"一个 gid 对应几个 key 的有 {len(rows)} 组，计划里是 9 组")
    R += md_table(["来源", "mb_gid", "MB 名字", "key"], rows) + [""]
    R += ["其中 Höller, Georg / Höller, Karl 和 Legrant, Guillaume / Legrant, Johannes 看起来是两个人配到了同一个 MB 条目"
          "（Claude 的推测，没有查证），留给作曲家层复核。", ""]

    R += ["### 8.4 只当改编者的人（不进总表）", ""]
    rows = [[r["arranger"], r["arranger_mb_gid"][:8], int(r["n"])] for _, r in arranger_only.iterrows()]
    rows += [[name, "（阶段 1 没有匹配）", int(n)] for name, n in arranger_no_gid.items()]
    R += md_table(["改编者", "mb_gid", "MAESTRO 改编行"], rows) + [""]
    in_master_arr = int(master["n_rows_maestro_arranger"].astype(int).sum())
    R += [f"MAESTRO 有 gid 的改编行共 {EXPECTED_ARRANGER_ROWS_WITH_GID} 行：{in_master_arr} 行挂在总表里已有的作曲家上"
          f"（n_rows_maestro_arranger），{int(arranger_only['n'].sum())} 行属于上面只当改编者的 {len(arranger_only)} 位。"
          f"另有 Myra Hess {int(arranger_no_gid.sum())} 行没有 gid。", ""]

    R += ["### 8.5 带 year_conflict 的 key（usable，进总表，any_year_conflict = yes）", ""]
    rows = []
    for s, u in usable.items():
        yc = u[u["method"].str.endswith("_year_conflict")]
        got = (len(yc), int(yc["n"].sum()))
        check(got == EXPECTED_YEAR_CONFLICT[s], f"{s} year_conflict 是 {got}，计划里是 {EXPECTED_YEAR_CONFLICT[s]}")
        rows.append([s, f"{got[0]} 个", f"{got[1]:,} 行"])
    R += md_table(["来源", "key 数", "行数"], rows) + [
        f"", f"总表里 any_year_conflict = yes 的作曲家：{int((master['any_year_conflict'] == 'yes').sum())} 位。", ""]

    R += ["### 8.6 MB 生年早于 1250 或晚于 1999 的作曲家（只列，不改）", "",
          "每个来源一格：key（method，行数），一个 gid 对应几个 key 时用 \"；\" 分开。", ""]
    odd = master[by.notna() & ((by < 1250) | (by > 1999))].copy()
    odd["_by"] = by[odd.index]
    rows = []
    for _, r in odd.sort_values(["_by", "mb_sort_name"]).iterrows():
        cells = []
        for s, u in usable.items():
            g = u[u["mb_gid"] == r["mb_gid"]]
            cells.append("；".join(f"{k}（{m}，{n} 行）" for k, m, n in zip(g["source_key"], g["method"], g["n"])))
        rows.append([r["mb_gid"], r["mb_name_latin"], f"{r['mb_birth_year']}-{r['mb_death_year']}"] + cells)
    R += md_table(["mb_gid", "MB 名字", "生卒", "IMSLP", "MAESTRO", "GiantMIDI"], rows) + [
        "", f"共 {len(odd)} 位：早于 1250 的 {int((odd['_by'] < 1250).sum())} 位，晚于 1999 的 {int((odd['_by'] > 1999).sum())} 位。", ""]

    # ---- 9 limitation statement
    ex_sov = "、".join(soviet_examples["Soviet Union"][:2])
    ex_rus = "、".join(soviet_examples["Russia"][:2])
    R += ["## 9. 稿子里的局限说明（草稿）", "",
          "### 中文", "",
          "MusicBrainz 没有国籍字段。本文用 MusicBrainz 的 area 字段近似国籍：按 MusicBrainz 的说明，area 是该艺人最主要被认同的地区，"
          "常常但不一定是其出生国家（https://musicbrainz.org/doc/Artist）。我们照 MusicBrainz 的记录使用这一字段，没有按今天的国界改写："
          "England、Flanders 这类地区和 Soviet Union 这样已不存在的国家都原样保留；记录为城市或普通行政区（例如美国的州）的，归到其所在的国家。"
          "MusicBrainz 对早期作曲家多半仍使用现代国名（例如 Buxtehude，1637-1707，记为 Germany；Dufay，1397-1474，记为 France），"
          f"同一时期的作曲家记法也不完全统一（在 area 记为 Russia 或 Soviet Union、生于 1880 到 1960 年的作曲家中，"
          f"{soviet_counts['Russia']} 位记为 Russia，{soviet_counts['Soviet Union']} 位记为 Soviet Union）。"
          "因此这一列反映的是 MusicBrainz 的认定，而不是严格的历史政治归属。", "",
          "### English", "",
          "MusicBrainz does not record nationality. We approximate it with the MusicBrainz area field, which MusicBrainz describes as "
          "the area with which an artist is primarily identified; this is often, but not always, the artist's country of birth "
          "(https://musicbrainz.org/doc/Artist). We use the area as recorded and do not map it onto present-day borders: regions such as "
          "England or Flanders and former states such as the Soviet Union are kept as they are, while areas recorded as cities or as "
          "ordinary administrative subdivisions (e.g. US states) are assigned to the country that contains them. For early composers "
          "MusicBrainz mostly uses modern country names (e.g. Buxtehude, 1637-1707, is listed under Germany and Dufay, 1397-1474, "
          "under France), and composers of the same period are not recorded consistently (among the composers born between 1880 "
          f"and 1960 whose area is Russia or the Soviet Union, {soviet_counts['Russia']} are listed under Russia and "
          f"{soviet_counts['Soviet Union']} under the Soviet Union). The column therefore reflects MusicBrainz's attribution rather "
          "than a strict historical or political affiliation.", "",
          f"（第 6 节两组的例子：Russia 有 {ex_rus}；Soviet Union 有 {ex_sov}。）", ""]

    # ---- write the two CSV files (sources written one after another with the same columns; no pd.concat)
    write_csv(master, OUT_DIR / "composer_master.csv")
    with open(OUT_DIR / "composer_not_in_master.csv", "w", encoding="utf-8-sig", newline="") as handle:
        for i, part in enumerate(not_frame_parts):
            part.to_csv(handle, index=False, header=(i == 0), lineterminator="\n")

    # ---- re-read the written file and check years on 10 random rows
    written = read_csv(OUT_DIR / "composer_master.csv")
    check(len(written) == EXPECTED_GIDS, "写出的 composer_master.csv 行数不对")
    check((written.values == master.values).all(), "写出后读回的 composer_master.csv 和内存里的表不一致")
    for col in YEAR_COLUMNS:
        check(written[col].str.fullmatch(r"\d{0,4}").all(), f"写出后 {col} 有不是整数字符串的值")
    check(not written[YEAR_COLUMNS + SRC_YEAR_TEXT_COLUMNS].apply(lambda c: c.str.contains(r"\.")).any().any(),
          "写出后年份列里有小数点")
    not_written = read_csv(OUT_DIR / "composer_not_in_master.csv")
    check(len(not_written) == sum(len(p) for p in not_frame_parts), "写出的 composer_not_in_master.csv 行数不对")
    sample_idx = sorted(random.Random(SAMPLE_SEED).sample(range(len(written)), 10))
    sample = written.iloc[sample_idx]

    # ---- 10 sample rows
    R += ["## 10. 写出后随机抽 10 行核对年份", "",
          f"重新读入写出的 composer_master.csv，用固定的随机种子 {SAMPLE_SEED} 抽 10 行。全表的年份列也检查过：没有小数点，"
          "mb_birth_year、mb_death_year、src_year_first_min_imslp、src_year_first_max_imslp 只有整数或空；"
          "src_birth_giantmidi、src_death_giantmidi 是 GiantMIDI 原表的文字，只有整数或 \"unknown\"（几个 key 合并时用 \"; \" 连接）。", ""]
    cols = ["mb_name_latin", "mb_birth_year", "mb_death_year", "src_year_first_min_imslp", "src_year_first_max_imslp",
            "src_birth_giantmidi", "src_death_giantmidi", "nationality_approx"]
    R += md_table(["行号"] + cols, [[i + 2] + [r[c] for c in cols] for i, r in sample.iterrows()]) + [""]
    has_dot = sample[cols].apply(lambda c: c.str.contains(r"\.\d")).any().any()
    R += [f"这 10 行里有没有 \"数字.数字\" 形式的年份：{'有' if has_dot else '没有'}。（行号是 CSV 文件里的行号，表头是第 1 行。）", ""]

    (OUT_DIR / "composer_master_report.md").write_text("\n".join(R), encoding="utf-8")
    print(f"done: {len(master)} rows; script {script_sha}")


if __name__ == "__main__":
    sys.exit(main())
