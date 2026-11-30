"""Purpose A: the stage-3 composer table rebuilt on the accepted r3 maps (user decision 2026-11-19).

Same sources as the old table (out/stage3_composer/composer_master.csv): IMSLP, MAESTRO, GiantMIDI (the 2026 re-run).
- IMSLP and GiantMIDI: the r3 maps with validation/stage1_r3_review.csv applied (stage1_r3_review.load_reviewed_map)
- MAESTRO: the existing out/stage1_composer/composer_map_maestro.csv (not rerun)
Same rules as stage3_composer_master.py: only usable_for_corpus = yes, one row per mb_gid, standard values from MB only.
The nationality decision chain is inside stage3_composer_master.main() and cannot be imported, so it is copied into
build_mb_part() below; the self-check requires every MB column to equal the old table for composers in both tables.
build_mb_part() is also used by bias_nationality_comparison_r3.py for the manual table's composers.

Read only: the maps above, out/stage2_work/maestro_aligned.csv, raw/full_music_pieces.tsv, the old table and its
composer_not_in_master.csv, and the local MusicBrainz database (SELECT only, through stage3_composer_master.fetch_mb,
which closes the connection).
Writes only to OUT_DIR (out/stage3_composer_r3/): composer_master.csv, composer_master_report.md,
composer_not_in_master.csv. --out-dir writes elsewhere for a test. All checks run before any file is written.
"""
from __future__ import annotations

import argparse
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

from stage1_r3_review import EXPECTED_USABLE, NEW_METHODS, R3_MAPS, REVIEW_SHA, load_reviewed_map, read_map, read_review
from stage3_composer_master import (
    GIANTMIDI_RAW,
    MASTER_COLUMNS,
    NATIONALITY_TYPES_AS_IS,
    NATIONALITY_TYPES_CLIMB,
    NOTE_TAGS,
    SRC_YEAR_TEXT_COLUMNS,
    STAGE2_ALIGNED,
    SUBDIVISIONS_KEPT,
    YEAR_COLUMNS,
    check,
    fetch_mb,
    md_table,
    nearest_countries,
    pct,
    read_csv,
    stop,
    write_csv,
    year_text,
)

BASE_DIR = Path(__file__).resolve().parent
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"
OLD_DIR = BASE_DIR / "out" / "stage3_composer"
OUT_DIR = BASE_DIR / "out" / "stage3_composer_r3"

SOURCES = {"IMSLP": "imslp", "MAESTRO": "maestro", "GiantMIDI": "giantmidi"}
REVIEW_SOURCE = {"IMSLP": "imslp", "GiantMIDI": "giantmidi"}
MAESTRO_MAP = STAGE1_DIR / "composer_map_maestro.csv"
OLD_MAPS = {"IMSLP": STAGE1_DIR / "composer_map_imslp.csv", "MAESTRO": MAESTRO_MAP,
            "GiantMIDI": STAGE1_DIR / "composer_map_giantmidi.csv"}
OLD_MASTER_SHA = "cc568f88"  # checked in main(); out/stage3_composer/composer_master.csv is never written here
EXPECTED_OLD_GIDS = 7930
EXPECTED_USABLE_ROWS = {"IMSLP": 26879, "MAESTRO": 1276, "GiantMIDI": 127214}  # 2026-11-30: Wesly reject reversed (before: 26877, 1276, 127208); 2026-11-21 (before: 26888, 1276, 127253; then 26927, 1276, 127445; first: 26992, 1276, 127559)
# previous version of this table (before the 10 rejects of 2026-11-21); composers not hit by a reject of this round must
# stay identical. Rounds before: archive/review_r5_pre/ (2a690e30, 70 rejects, 8,346 -> 8,295, 51 dropped, 6 kept with
# one key fewer); archive/review_r4_pre/ (8b82291d, 36 rejects, 8,368 -> 8,346, 22 dropped).
PREVIOUS_R3_MASTER = BASE_DIR / "archive" / "review_r6_pre" / "composer_master.csv"
PREVIOUS_R3_MASTER_SHA = "0940acdb"
PREVIOUS_MASTER_ROWS = 8295
PREVIOUS_REVIEW = BASE_DIR / "archive" / "review_r6_pre" / "stage1_r3_review.csv"  # 111 rows; the rows after them are this round
PREVIOUS_REVIEW_SHA = "76042586"
# this round: the table must have exactly PREVIOUS_MASTER_ROWS minus the dropped composers; a composer of this round's
# rejects that another key still matches stays, and only its key-related columns may change (MB columns must not)
KEY_COLUMN_PREFIXES = ("in_", "n_rows_", "src_keys_", "method_", "confidence_", "src_year_first_", "src_nationality_", "src_birth_", "src_death_")
KEY_COLUMNS_OTHER = {"any_year_conflict"}
EXPECTED_ARRANGER_ROWS_WITH_GID = 47  # 2026-11-30: 46 before (Liszt is the arranger of the Tristan Liebestod row); 2026-11-29: 47 before that, the Paganini / Franz Liszt row lost its arranger
# 2026-11-29 (author's decision of 2026-11-28): the MAESTRO row "Niccolo Paganini / Franz Liszt" is credited to Liszt
# (overrides/composer_overrides.csv row 20). Only the MAESTRO columns of these two composers may differ from the old table
# and from the previous r3 table, and they must equal these values.
MAESTRO_CHANGE_2026_11_29 = {
    "2cd475bb-1abd-40c4-9904-6d4b691c752c": {"in_maestro": "yes", "n_rows_maestro": "136", "n_rows_maestro_arranger": "18"},  # Franz Liszt (2026-11-30: arranger rows 17 -> 18)
    "d581b2f2-f945-4566-a249-2d0171466993": {"in_maestro": "no", "n_rows_maestro": "0", "method_maestro": "", "n_rows_maestro_arranger": "0"},  # Niccolo Paganini
}
# 2026-11-30 (author's decision, RDA rule, validation/en/arrangement_rule_rda.md): MAESTRO "Franz Liszt, Tristan and Isolde -
# Liebestod, S.447" is credited to Wagner with Liszt as arranger (override row 30) and "Franz Schubert, Valse-Caprice No. 6 from
# Soirees de Vienne" to Liszt (override row 31); Liszt's MAESTRO row count stays 136 (one row out, one in)
MAESTRO_CHANGE_2026_11_30 = {
    "eefd7c1e-abcf-4ccc-ba60-0fd435c9061f": {"in_maestro": "yes", "n_rows_maestro": "3", "n_rows_maestro_arranger": "0"},  # Richard Wagner (2 before)
    "f91e3a88-24ee-4563-8963-fab73d2765ed": {"in_maestro": "yes", "n_rows_maestro": "196", "n_rows_maestro_arranger": "0"},  # Franz Schubert (197 before)
}
MB_COLUMNS = ["mb_name_latin", "mb_name", "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_ended", "nationality_approx",
              "nationality_note", "mb_area", "mb_area_type", "mb_area_ended", "mb_area_country", "mb_birth_place",
              "mb_birth_country"]
MAESTRO_COLUMNS = ["in_maestro", "n_rows_maestro", "method_maestro"]
CLIMB_TAGS = ("city_to_country", "subdivision_to_country")
RULE_LABELS = {"r2_rule1": "规则一", "r2_rule2": "规则二", "r3_review_accept": "复核修正表 accept"}
SAMPLE_SEED = 20261119


def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def build_mb_part(names: dict[str, tuple[str, str, str]], reference_gids: list[str]) -> tuple[pd.DataFrame, dict]:
    """MB columns for every gid in names, with the stage-3 nationality rules (copied from stage3_composer_master.main()).

    names: gid -> (mb_name_latin, mb_name, mb_sort_name) from the stage-1 maps.
    The 9 kept Subdivisions are identified on the union of these gids and reference_gids (the old table's gids),
    so the area ids are the old table's ids even when a subset of gids is passed.
    """
    gids = sorted(names)
    all_gids = sorted(set(gids) | set(reference_gids))
    artists, areas, graph = fetch_mb(all_gids)
    parents = graph["parents"]
    subdivision_ids: dict[str, set[int]] = defaultdict(set)
    for gid in all_gids:
        area_id = artists[gid]["area"]
        if area_id is not None and areas[area_id]["type"] == "Subdivision":
            subdivision_ids[areas[area_id]["name"]].add(area_id)
    for name in SUBDIVISIONS_KEPT:
        check(len(subdivision_ids.get(name, set())) == 1,
              f"保留的 Subdivision {name!r} 对应 {len(subdivision_ids.get(name, set()))} 个 area，应恰好 1 个")
    kept_ids = {next(iter(subdivision_ids[name])) for name in SUBDIVISIONS_KEPT}
    mb_rows = []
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
    climbed = sorted({areas[artists[g]["area"]]["name"] for g in gids if artists[g]["area"] is not None
                      and areas[artists[g]["area"]]["type"] == "Subdivision" and artists[g]["area"] not in kept_ids})
    return pd.DataFrame(mb_rows), {"part_of": graph["part_of"], "climbed_subdivisions": climbed, "areas": areas}


def reason_of(row) -> str:
    if row["method"] == "excluded_non_person":
        return "excluded_non_person"
    if row["method"] == "r3_review_reject":
        return "r3_review_reject"
    if row["method"].startswith("alias_unverified"):
        return "alias_unverified"
    if row["method"] == "ambiguous_unresolved":
        return "ambiguous_unresolved"
    if row["method"] == "unmatched" and row["unmatched_reason"]:
        return row["unmatched_reason"]
    stop(f"没进总表的 key 出现了没见过的类别：{row['source_key']!r} method={row['method']!r}")


def tag_count(frame: pd.DataFrame, tags) -> int:
    return int(frame["nationality_note"].str.split("; ").map(lambda t: any(x in t for x in tags)).sum())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    started = datetime.now()
    script_sha = sha8(Path(__file__))

    # ---- inputs
    check(sha8(OLD_DIR / "composer_master.csv") == OLD_MASTER_SHA, "旧总表的指纹变了")
    maps: dict[str, pd.DataFrame] = {}
    review_log: dict[str, list[dict]] = {}
    for s in SOURCES:
        if s in REVIEW_SOURCE:
            frame, review_log[s] = load_reviewed_map(REVIEW_SOURCE[s])
        else:
            frame = read_csv(MAESTRO_MAP)
        frame["n"] = frame["n_rows"].astype(int)
        frame["source"] = s
        maps[s] = frame
    usable = {s: m[m["usable_for_corpus"] == "yes"].copy() for s, m in maps.items()}
    for s, u in usable.items():
        check(int(u["n"].sum()) == EXPECTED_USABLE_ROWS[s], f"{s} usable 行数 {u['n'].sum()}，应是 {EXPECTED_USABLE_ROWS[s]}")
        check((u["mb_gid"] != "").all(), f"{s} 有 usable = yes 但没有 mb_gid 的行")

    # old keys: every key usable in the old map must still be usable with the same gid, unless the review table rejects it
    old_maps = {s: read_csv(p) for s, p in OLD_MAPS.items()}
    kept_old, rejected_old = {}, {}
    for s, om in old_maps.items():
        check(list(om["source_key"]) == list(maps[s]["source_key"]), f"{s} 的 key 和旧对照表不同")
        ou = om["usable_for_corpus"] == "yes"
        now = maps[s].loc[ou.values]
        same = (now["usable_for_corpus"].values == "yes") & (now["mb_gid"].values == om.loc[ou, "mb_gid"].values)
        rej = now["method"].values == "r3_review_reject"
        check((same | rej).all(), f"{s} 有旧对照表 usable 的 key 现在不 usable 或 gid 变了，而且不是复核修正表 reject 的")
        kept_old[s], rejected_old[s] = int(same.sum()), int(rej.sum())
    new_keys = {s: u[u["method"].isin(NEW_METHODS)] for s, u in usable.items()}
    for s, u in usable.items():
        check(len(u) == kept_old[s] + len(new_keys[s]), f"{s} usable 的 key 不等于旧的加新的")
    review = read_review()
    reject_rows = review[review["action"] == "reject"]
    rejected_gids = set(reject_rows["mb_gid"])  # MB composers named in a reject row (any source)

    old = read_csv(OLD_DIR / "composer_master.csv")
    check(len(old) == EXPECTED_OLD_GIDS and old["mb_gid"].is_unique, "旧总表不是 7,930 行")
    old_i = old.set_index("mb_gid")

    names: dict[str, tuple[str, str, str]] = {}
    for s, u in usable.items():
        for gid, latin, name, sort_name in zip(u["mb_gid"], u["mb_name_latin"], u["mb_name"], u["mb_sort_name"]):
            value = (latin, name, sort_name)
            check(names.setdefault(gid, value) == value, f"{gid} 在不同来源里的名字不一致：{names[gid]} 对 {value}")
    gids = sorted(names)
    mb_part, info = build_mb_part(names, list(old["mb_gid"]))
    by_gid = mb_part.set_index("mb_gid")
    for s, u in usable.items():
        for col in ["mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place"]:
            bad = int((u[col].values != by_gid.loc[u["mb_gid"], col].values).sum())
            check(bad == 0, f"{s} 的 {col} 有 {bad} 行和库里不一致")
    both = sorted(set(gids) & set(old["mb_gid"]))
    diff_cols = {c: int((by_gid.loc[both, c].values != old_i.loc[both, c].values).sum()) for c in MB_COLUMNS}
    check(not any(diff_cols.values()), f"新旧总表都有的作曲家，MB 的列不同：{ {k: v for k, v in diff_cols.items() if v} }")

    # ---- GiantMIDI raw values (one value per key, checked), as in the old script
    giant_raw = pd.read_csv(GIANTMIDI_RAW, sep="\t", dtype=str, encoding="utf-8")
    giant_raw["source_key"] = giant_raw["surname"].fillna("") + ", " + giant_raw["firstname"].fillna("")
    giant_src = {}
    for col in ["nationality", "birth", "death"]:
        values = giant_raw.groupby("source_key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((values.map(len) > 1).sum()) == 0, f"GiantMIDI 原表里同一个 key 的 {col} 不止一个值")
        giant_src[col] = values.map(lambda v: v[0])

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

    # ---- MAESTRO arranger rows, as in the old script
    aligned = read_csv(STAGE2_ALIGNED)
    check(len(aligned) == 1276, f"maestro_aligned.csv 有 {len(aligned)} 行，应是 1,276")
    arr = aligned[aligned["arranger"] != ""]
    arr_with_gid = arr[arr["arranger_mb_gid"] != ""]
    check(len(arr_with_gid) == EXPECTED_ARRANGER_ROWS_WITH_GID, f"MAESTRO 有 gid 的改编行 {len(arr_with_gid)}，应是 {EXPECTED_ARRANGER_ROWS_WITH_GID}")
    arr_counts = arr_with_gid.groupby("arranger_mb_gid").agg(arranger=("arranger", "first"), n=("arranger", "size")).reset_index()
    in_master = arr_counts["arranger_mb_gid"].isin(set(gids))
    arranger_only = arr_counts[~in_master].sort_values(["n", "arranger"], ascending=[False, True])
    arr_join = arr_counts[in_master].rename(columns={"arranger_mb_gid": "mb_gid", "n": "n_rows_maestro_arranger"})
    master = master.merge(arr_join[["mb_gid", "n_rows_maestro_arranger"]], on="mb_gid", how="left", validate="one_to_one")

    for suffix in SOURCES.values():
        master[f"in_{suffix}"] = master[f"in_{suffix}"].fillna("no")
        master[f"n_rows_{suffix}"] = master[f"n_rows_{suffix}"].fillna(0).astype(int).astype(str)
    master["n_rows_maestro_arranger"] = master["n_rows_maestro_arranger"].fillna(0).astype(int).astype(str)
    conflict_cols = [f"_year_conflict_{s}" for s in SOURCES.values()]
    master["any_year_conflict"] = master[conflict_cols].fillna(False).astype(bool).any(axis=1).map({True: "yes", False: "no"})
    master = master.drop(columns=conflict_cols).fillna("")
    check(set(master.columns) == set(MASTER_COLUMNS), "列和旧总表不同")
    master = master[MASTER_COLUMNS].sort_values(["mb_sort_name", "mb_gid"]).reset_index(drop=True)

    # ---- assertions on the table
    check(master["mb_gid"].is_unique and len(master) == len(gids), "mb_gid 不唯一或行数不对")
    for s, suffix in SOURCES.items():
        total = int(master[f"n_rows_{suffix}"].astype(int).sum())
        check(total == EXPECTED_USABLE_ROWS[s], f"总表 n_rows_{suffix} 合计 {total}，应是 {EXPECTED_USABLE_ROWS[s]}")
    for col in YEAR_COLUMNS:
        check(master[col].str.fullmatch(r"\d{0,4}").all(), f"年份列 {col} 有不是整数字符串的值")
    for col in SRC_YEAR_TEXT_COLUMNS:
        check(master[col].str.fullmatch(r"((\d{1,4}|unknown)(; (\d{1,4}|unknown))*)?").all(), f"{col} 有既不是整数也不是 unknown 的值")
    check(all(isinstance(v, str) for col in master.columns for v in master[col]), "总表里有不是文字的值")
    check(int(master["n_rows_maestro_arranger"].astype(int).sum()) + int(arranger_only["n"].sum()) == EXPECTED_ARRANGER_ROWS_WITH_GID,
          f"改编行在总表和只当改编者两部分的合计不是 {EXPECTED_ARRANGER_ROWS_WITH_GID}")

    # ---- comparison with the old table
    new_i = master.set_index("mb_gid")
    # 2026-11-29: the two composers of the MAESTRO change are compared without their MAESTRO columns, which are checked here
    mae_cols = [c for c in MASTER_COLUMNS[1:] if "maestro" in c]
    non_mae_cols = [c for c in MASTER_COLUMNS[1:] if c not in mae_cols]
    changed_gids = set(MAESTRO_CHANGE_2026_11_29) | set(MAESTRO_CHANGE_2026_11_30)
    check(changed_gids <= set(gids) and changed_gids <= set(old["mb_gid"]), "2026-11-29: Liszt or Paganini not in both tables")
    for g, vals in {**MAESTRO_CHANGE_2026_11_29, **MAESTRO_CHANGE_2026_11_30}.items():
        for c, v in vals.items():
            check(new_i.at[g, c] == v, f"2026-11-29: {new_i.at[g, 'mb_name_latin']} {c} is {new_i.at[g, c]!r}, expected {v!r}")
        check((new_i.loc[g, non_mae_cols].values == old_i.loc[g, non_mae_cols].values).all(), f"2026-11-29: {g} changed outside the MAESTRO columns (old table)")
    touched = set()  # gids that received a new key from IMSLP or GiantMIDI
    for s, k in new_keys.items():
        touched |= set(k["mb_gid"])
    untouched = sorted(set(both) - touched - rejected_gids - changed_gids)
    differs = (new_i.loc[untouched, MASTER_COLUMNS[1:]].values != old_i.loc[untouched, MASTER_COLUMNS[1:]].values)
    check(not differs.any(), f"没有新 key、也不是 reject 涉及的 {len(untouched)} 位作曲家里有 {int(differs.any(axis=1).sum())} 位的列变了")
    # previous version of this table: only composers named in a reject row may drop out or change
    check(sha8(PREVIOUS_R3_MASTER) == PREVIOUS_R3_MASTER_SHA, f"上一版 r3 总表的指纹不是 {PREVIOUS_R3_MASTER_SHA}")
    prev = read_csv(PREVIOUS_R3_MASTER)
    prev_i = prev.set_index("mb_gid")
    check(sha8(PREVIOUS_REVIEW) == PREVIOUS_REVIEW_SHA, f"上一版复核修正表的指纹不是 {PREVIOUS_REVIEW_SHA}")
    prev_review = pd.read_csv(PREVIOUS_REVIEW, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    head = review.iloc[:len(prev_review)].reset_index(drop=True)[list(prev_review.columns)]
    check(prev_review.equals(head), "复核修正表的前几行和上一版不同")
    round_rows = review.iloc[len(prev_review):]
    check((round_rows["action"] == "reject").all(), "这一轮加的行不全是 reject")
    round_gids = set(round_rows["mb_gid"])
    dropped = sorted(set(prev["mb_gid"]) - set(gids))
    check(not (set(gids) - set(prev["mb_gid"])), "这一版有上一版 r3 总表没有的作曲家")
    check(set(dropped) <= round_gids, f"有作曲家从上一版消失，但不是这一轮 reject 配到的：{sorted(set(dropped) - round_gids)}")
    check(len(prev) == PREVIOUS_MASTER_ROWS, f"上一版 r3 总表是 {len(prev)} 位，应是 {PREVIOUS_MASTER_ROWS:,}")
    check(len(master) == PREVIOUS_MASTER_ROWS - len(dropped), f"这一版 {len(master)} 位，不等于 {PREVIOUS_MASTER_ROWS:,} 减消失的 {len(dropped)} 位")
    partial = sorted(round_gids & set(gids))
    remaining = {g: [(SOURCES_LABEL, k, m) for SOURCES_LABEL, u in usable.items() for k, m in zip(u.loc[u["mb_gid"] == g, "source_key"], u.loc[u["mb_gid"] == g, "method"])]
                 for g in sorted(round_gids)}
    check(all(remaining[g] for g in partial) and not any(remaining[g] for g in round_gids - set(partial)),
          "这一轮 reject 配到的作曲家，在不在总表里和还有没有别的 usable key 对不上")
    key_cols = [c for c in MASTER_COLUMNS[1:] if c.startswith(KEY_COLUMN_PREFIXES) or c in KEY_COLUMNS_OTHER]
    mb_diff = (new_i.loc[partial, MB_COLUMNS].values != prev_i.loc[partial, MB_COLUMNS].values)
    check(not mb_diff.any(), "只去掉一个 key 的作曲家，MB 的列变了")
    partial_changes = {}
    for g in partial:
        changed = [c for c in MASTER_COLUMNS[1:] if new_i.at[g, c] != prev_i.at[g, c]]
        check(bool(changed) and set(changed) <= set(key_cols), f"{new_i.at[g, 'mb_name_latin']} 变了和来源 key 无关的列，或者一列都没变：{changed}")
        partial_changes[g] = [(c, prev_i.at[g, c], new_i.at[g, c]) for c in changed]
    stay = sorted(set(gids) - round_gids - changed_gids)
    for g in sorted(changed_gids):
        check((new_i.loc[g, non_mae_cols].values == prev_i.loc[g, non_mae_cols].values).all(), f"2026-11-29: {g} changed outside the MAESTRO columns (previous r3 table)")
    prev_diff = (new_i.loc[stay, MASTER_COLUMNS[1:]].values != prev_i.loc[stay, MASTER_COLUMNS[1:]].values)
    check(not prev_diff.any(), f"不涉及这一轮 reject 的 {len(stay)} 位作曲家里有 {int(prev_diff.any(axis=1).sum())} 位和上一版 r3 总表不同")
    rejected_still = sorted(rejected_gids & set(gids))  # named in a reject row but still used by another key
    both_kept = sorted(set(both) - changed_gids)
    mae = (new_i.loc[both_kept, MAESTRO_COLUMNS].values != old_i.loc[both_kept, MAESTRO_COLUMNS].values)
    check(not mae.any(), "新旧都有的作曲家，MAESTRO 的列变了")
    touched_old = sorted(touched & set(both))
    lost = sorted(set(old["mb_gid"]) - set(gids))
    added_gids = sorted(set(gids) - set(old["mb_gid"]))
    check(len(gids) == len(old) - len(lost) + len(added_gids), "新旧作曲家数对不上")
    touched_cols = Counter()
    for gid in touched_old:
        for col in MASTER_COLUMNS[1:]:
            if new_i.at[gid, col] != old_i.at[gid, col]:
                touched_cols[col] += 1

    # ---- not in master
    not_rows = []
    for s, m in maps.items():
        rest = m[m["usable_for_corpus"] != "yes"].copy()
        rest["reason"] = [reason_of(r) for _, r in rest.iterrows()]
        not_rows.append(rest)
    not_columns = ["source", "source_key", "n_rows", "reason", "method", "unmatched_reason", "mb_gid",
                   "mb_name_latin", "alt_mb_gids", "alias_check"]
    not_parts = [r.sort_values(["n", "source_key"], ascending=[False, True])[not_columns] for r in not_rows]
    not_in = dict(zip(maps, not_rows))
    old_not = read_csv(OLD_DIR / "composer_not_in_master.csv")

    # ======================================================================= report
    R: list[str] = []

    def w(block) -> None:  # md_table of stage3_composer_master returns a list of lines
        R.extend(block) if isinstance(block, list) else R.append(block)
    finished = datetime.now()
    out_rel = args.out_dir.resolve()
    try:
        out_rel = out_rel.relative_to(BASE_DIR)
    except ValueError:
        pass
    w("# 阶段 3 作曲家总表（r3 对照表）")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-19 的决定：r3 对照表加上复核修正表验收通过，第 3、4 处改动保留；"
      "用户 2026-11-20 决定复核修正表加 36 行 reject，同一天又加 70 行 reject（聊天里的 Claude 审 out/bias_chapter/risky_matches.md 的结果）；"
      "2026-11-21 再加 10 行 reject（Wikidata 出生年核对 out/bias_chapter/wikidata_birthcheck.md 之后，聊天里的 Claude 上 IMSLP 逐个查证的结果）。重跑后的这一版是论文用的最终版本，重新冻结。"
      "这份总表用阶段 3 现有的规则（stage3_composer_master.py）重跑，来源和旧总表相同：IMSLP、MAESTRO、GiantMIDI 候选表（2026 年复现）。"
      "旧总表 out/stage3_composer/ 没有改动。")
    w("")
    w(f"- 脚本：stage3_composer_master_r3.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M:%S} 到 {finished:%H:%M:%S}。")
    w(f"- 输出：{out_rel.as_posix()}/composer_master.csv（{len(master):,} 行，一个 MB 作曲家一行，列和旧总表相同）、composer_not_in_master.csv、本报告。")
    w("- 输入：IMSLP 和复现表是 r3 对照表套用复核修正表（stage1_r3_review.py 的 load_reviewed_map，不另存对照表）；MAESTRO 是现有的 composer_map_maestro.csv。")
    w(f"- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 {REVIEW_SHA}。")
    w("- 国籍的判断照抄 stage3_composer_master.py 的 main()（那一段没法导入），所以有下面第 0 节的自检：新旧都有的作曲家，MB 的列逐个相同。")
    w(f"- link_type 'part of'（area→area）按名字查到唯一的 id {info['part_of']}。数据库只做 SELECT 查询，用完关闭（沿用旧脚本的 fetch_mb）。")
    w("")

    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        [f"复核修正表（{len(review)} 行，标准 CSV，每行 6 列）：key 都在对应来源的 r3 对照表里；reject 的 {len(reject_rows)} 行现在 usable、配到所写的 gid；accept 的 {int((review['action'] == 'accept').sum())} 行现在 r3 不接受、r2 接受过且配到所写的 gid", "通过"],
        ["套用后 usable（key、行）和预期相同", f"IMSLP {EXPECTED_USABLE['imslp'][0]:,}、{EXPECTED_USABLE['imslp'][1]:,}；复现表 {EXPECTED_USABLE['giantmidi'][0]:,}、{EXPECTED_USABLE['giantmidi'][1]:,}；人工核对表 {EXPECTED_USABLE['manual_checked'][0]:,}（第 1 节）"],
        ["旧对照表 usable 的 key 在新输入里仍 usable、gid 相同，复核修正表 reject 的除外", "；".join(f"{s} {kept_old[s]:,} 个（reject {rejected_old[s]} 个）" for s in SOURCES)],
        ["同一个 gid 在不同来源里的名字（mb_name_latin、mb_name、mb_sort_name）相同，且和库里一致", "相同"],
        ["对照表里的生卒年、mb_area、mb_birth_place 和库里一致", "一致"],
        [f"新旧都有的 {len(both):,} 位作曲家，MB 的 {len(MB_COLUMNS)} 列（国籍、area、生卒年等）", "逐个相同"],
        [f"新旧都有、没有新 key、也不是复核修正表 reject 涉及的 {len(untouched):,} 位作曲家，全部 {len(MASTER_COLUMNS) - 1} 列", "逐个相同"],
        [f"和上一版 r3 总表（2026-11-21 的 10 行 reject 之前，{len(prev):,} 位，archive/review_r6_pre/）比：不涉及这一轮 reject 的 {len(stay):,} 位作曲家全部列", "逐个相同"],
        ["消失的作曲家", f"{len(dropped)} 位，都是这一轮 reject 配到、又没有别的 usable key 的；这一版 {len(master):,} 位 = {PREVIOUS_MASTER_ROWS:,} - {len(dropped)}（第 4.1 节）"],
        ["这一轮 reject 配到、但别的 key 仍配到的作曲家", f"{len(partial)} 位；MB 的 {len(MB_COLUMNS)} 列和上一版相同，变了的只有和来源 key 有关的列（第 4.2 节）"],
        ["新旧都有的作曲家，MAESTRO 的列（in_maestro、n_rows_maestro、method_maestro）", "逐个相同"],
        ["n_rows 合计", f"IMSLP {EXPECTED_USABLE_ROWS['IMSLP']:,}、MAESTRO {EXPECTED_USABLE_ROWS['MAESTRO']:,}、GiantMIDI {EXPECTED_USABLE_ROWS['GiantMIDI']:,}"],
        ["MAESTRO 有 gid 的改编行", f"{EXPECTED_ARRANGER_ROWS_WITH_GID}"],
        ["2026-11-30 MAESTRO change (author's decision, RDA rule in validation/en/arrangement_rule_rda.md)",
         "Liszt's Tristan Liebestod S.447 row credited to Wagner with Liszt as arranger, and the Schubert row of Liszt's Soirees de Vienne No. 6 credited "
         "to Liszt; Wagner n_rows_maestro 2 -> 3, Schubert 197 -> 196, Liszt 136 (unchanged) and n_rows_maestro_arranger 17 -> 18; these three are "
         "compared without their MAESTRO columns in the three checks above; MAESTRO arranger rows with a gid 46 -> 47"],
        ["2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt)",
         "Franz Liszt and Niccolo Paganini are compared without their MAESTRO columns in the three checks above; their MAESTRO columns "
         "equal the expected values (Liszt n_rows_maestro 135 -> 136, n_rows_maestro_arranger 18 -> 17; Paganini in_maestro yes -> no, "
         "n_rows_maestro 1 -> 0) and all their other columns are unchanged; MAESTRO arranger rows with a gid 47 -> 46"],
        ["2026-11-20 按新数字改了的自检", "n_rows 合计 IMSLP 26,992、GiantMIDI 127,559 → 26,927、127,445；\"旧对照表 usable 的 key 仍 usable\"和\"新旧都有的作曲家逐列相同\"两条，"
         "把复核修正表 reject 的 key 和它们配到的作曲家除外；新加\"和上一版 r3 总表比，不涉及 reject 的作曲家逐列相同\"一条"],
        ["最后一轮（2026-11-20）按新数字改了的自检", "n_rows 合计 IMSLP 26,927、GiantMIDI 127,445 → 26,888、127,253；上一版 r3 总表换成 archive/review_r5_pre/composer_master.csv（2a690e30）；"
         "\"和上一版比\"只把这一轮 reject 配到的作曲家除外（以前是全部 reject）；消失的人数和总人数从只报告改成对不上就停；新加只去掉一个 key 的 6 位的检查"],
        ["2026-11-21 按新数字改了的自检", "n_rows 合计 IMSLP 26,888、GiantMIDI 127,253 → 26,877、127,208；上一版 r3 总表换成 archive/review_r6_pre/composer_master.csv（0940acdb），"
         "上一版复核修正表换成 archive/review_r6_pre/stage1_r3_review.csv（76042586）；消失人数不再写死，改成\"这一版人数 = 8,295 - 消失的人数\"，"
         "并检查这一轮 reject 配到的作曲家在不在总表里，和它还有没有别的 usable key 一致；保留的作曲家不再按名单核对，改成列出剩下的 key 和 method（第 4.2 节）"],
        ["年份列只有整数或空；src_birth_giantmidi、src_death_giantmidi 只有整数或 unknown", "通过"],
    ]))
    w("")

    # ---- 1 step A
    w("## 1. 复核修正表和覆盖率（步骤 A）")
    w("")
    w(f"复核修正表是标准 CSV（{len(review)} 行，每行 6 列），stage1_r3_review.py 用标准 CSV 读法读。2026-11-19 的 5 行（3 行 reject、2 行 accept）是 r3 验收时定的；"
      f"2026-11-20 用户决定加了 36 行 reject（IMSLP 13、复现表 22、人工核对表 1），来自 out/bias_chapter/era_year_mismatch.md 的审阅，其中复现表 12 行用 IMSLP 那边的作品年份作人工复核的证据（用户同意）。"
      "同一天又加了 70 行 reject（IMSLP 19、复现表 51、人工核对表 0），来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅（含 unverified_matches_sample.md 抽样里查出的 3 个配错）；reason 里写明了把握程度（已查证、据报告判断高把握、较高把握）。"
      f"2026-11-21 这一轮加了 {len(round_rows)} 行 reject（IMSLP {int((round_rows['source'] == 'imslp').sum())}、复现表 {int((round_rows['source'] == 'giantmidi').sum())}、人工核对表 {int((round_rows['source'] == 'manual_checked').sum())}），"
      "来自 Wikidata 出生年核对（out/bias_chapter/wikidata_birthcheck.md 第 3.1 节）之后聊天里的 Claude 上 IMSLP 逐个查证的结果。"
      "reject 可以针对阶段 1 就配上的 key，也可以针对 r3 规则新接受的 key，下表\"套用前\"一列写明是哪一种。")
    w("")
    rows = []
    for s, log in review_log.items():
        for line in log:
            rows.append([s, line["key"], line["n_rows"], line["action"], line["mb_gid"][:8], line["before"],
                         "没配上（method = r3_review_reject）" if line["action"] == "reject" else "usable（method = r3_review_accept，confidence = manual）"])
    w(md_table(["来源", "key", "行数", "action", "gid", "套用前", "套用后"], rows))
    w("")
    w("accept 的 key 用 r2 对照表里那一行（同一个 gid）的 mb_ 列；confidence 记 manual，沿用阶段 1 人工决定的记法。")
    w("")
    rows = []
    review_all = {"imslp": None, "giantmidi": None, "manual_checked": None}
    for src in review_all:
        frame, _ = load_reviewed_map(src)
        r3 = read_map(R3_MAPS[src])
        u0 = r3[r3["usable_for_corpus"] == "yes"]
        u1 = frame[frame["usable_for_corpus"] == "yes"]
        d = frame[frame["method"] != "excluded_non_person"]
        label = {"imslp": "IMSLP", "giantmidi": "GiantMIDI 候选表（2026 年复现）", "manual_checked": "GiantMIDI 作者人工核对的作曲家表"}[src]
        rows.append([label, f"{len(u0):,}", f"{int(u0['n_rows'].astype(int).sum()):,}" if src != "manual_checked" else "（无行数）",
                     f"{len(u1):,}", f"{int(u1['n_rows'].astype(int).sum()):,}" if src != "manual_checked" else "（无行数）",
                     pct(len(u1), len(d)), pct(int(u1["n_rows"].astype(int).sum()), int(d["n_rows"].astype(int).sum())) if src != "manual_checked" else ""])
    w(md_table(["来源", "r3 usable key", "r3 usable 行", "套用后 usable key", "套用后 usable 行", "套用后 key 覆盖率（排除非人名）", "套用后行覆盖率（排除非人名）"], rows))
    w("")
    w("人工核对表不进这份总表（旧总表也没有它），它的结果用在 out/bias_chapter/nationality_comparison_r3.md。")
    w("")

    # ---- 2 old vs new
    w("## 2. 新旧总表的作曲家数")
    w("")
    rows = [["作曲家（mb_gid）", f"{len(old):,}", f"{len(master):,}", f"{len(master) - len(old):+,}"]]
    for s, suffix in SOURCES.items():
        o, n = int((old[f"in_{suffix}"] == "yes").sum()), int((master[f"in_{suffix}"] == "yes").sum())
        rows.append([f"其中在 {s}", f"{o:,}", f"{n:,}", f"{n - o:+,}"])
    for s, suffix in SOURCES.items():
        o, n = int(old[f"n_rows_{suffix}"].astype(int).sum()), int(master[f"n_rows_{suffix}"].astype(int).sum())
        rows.append([f"{s} 的 n_rows 合计", f"{o:,}", f"{n:,}", f"{n - o:+,}"])
    o, n = int((old["nationality_approx"] != "").sum()), int((master["nationality_approx"] != "").sum())
    rows.append(["nationality_approx 有值的作曲家", f"{o:,}（{o / len(old):.2%}）", f"{n:,}（{n / len(master):.2%}）", f"{n - o:+,}"])
    w(md_table(["", "旧总表", "新总表", "差"], rows))
    w("")
    w(f"- 新总表比旧总表多 **{len(added_gids)}** 位作曲家（第 3 节），少 **{len(lost)}** 位（第 4 节）。")
    if touched_old:
        w(f"- 旧总表已有、这次又多了 IMSLP 或复现表的 key 的作曲家：{len(touched_old)} 位。它们变了的列："
          + "、".join(f"{c}（{v}）" for c, v in sorted(touched_cols.items(), key=lambda kv: -kv[1])) + "。")
    else:
        w("- 旧总表已有的作曲家，这次没有一位多了 IMSLP 或复现表的 key：新 usable 的 key 配到的都是旧总表没有的作曲家（第 3.1 节）。"
          f"旧总表的 {len(old):,} 位里，除了复核修正表 reject 涉及、因此不在新总表里的 {len(lost)} 位（第 4 节），其余 {len(untouched):,} 位在新总表里逐列不变（第 0 节）。")
    w("")

    # ---- 3 added
    w("## 3. 新加的作曲家")
    w("")
    w("### 3.1 按来源和规则：新 usable 的 key")
    w("")
    w("\"新 usable 的 key\" 是旧对照表不 usable、这次 usable 的 key（规则一、规则二，或复核修正表 accept）。一个 key 配到的 MB 作曲家可能旧总表已经有了（因为别的来源早就配上了）。")
    w("")
    rows = []
    for s in ("IMSLP", "GiantMIDI"):
        k = new_keys[s]
        for method in ["r2_rule1", "r2_rule2", "r3_review_accept"]:
            g = k[k["method"] == method]
            if not len(g):
                continue
            is_new = ~g["mb_gid"].isin(set(old["mb_gid"]))
            rows.append([s, RULE_LABELS[method], f"{len(g):,}", f"{int(g['n'].sum()):,}", f"{int(is_new.sum()):,}", f"{int((~is_new).sum()):,}"])
        is_new = ~k["mb_gid"].isin(set(old["mb_gid"]))
        rows.append([s, "合计", f"{len(k):,}", f"{int(k['n'].sum()):,}", f"{int(is_new.sum()):,}", f"{int((~is_new).sum()):,}"])
    w(md_table(["来源", "规则", "key 数", "行数", "配到旧总表没有的作曲家", "配到旧总表已有的作曲家"], rows))
    w("")
    w("### 3.2 新加的作曲家按来源分")
    w("")
    combo = Counter()
    combo_rule = Counter()
    for gid in added_gids:
        srcs = tuple(s for s in ("IMSLP", "GiantMIDI") if gid in set(new_keys[s]["mb_gid"]))
        combo[srcs] += 1
        rules = "、".join(sorted({RULE_LABELS[m] for s in srcs for m in new_keys[s].loc[new_keys[s]["mb_gid"] == gid, "method"]}))
        combo_rule[(srcs, rules)] += 1
    check(all(c for c in combo), "有新加的作曲家不是由新 key 带进来的")
    names_combo = {("IMSLP",): "只在 IMSLP", ("GiantMIDI",): "只在复现表", ("IMSLP", "GiantMIDI"): "两边都有"}
    rows = [[names_combo[c], rules, n] for (c, rules), n in sorted(combo_rule.items(), key=lambda kv: (list(names_combo).index(kv[0][0]), kv[0][1]))]
    rows.append(["合计", "", len(added_gids)])
    w(md_table(["来源", "规则", "作曲家数"], rows))
    w("")
    w(f"新加的 {len(added_gids)} 位里，MAESTRO 只当改编者的人：" + ("、".join(sorted(arr_join.loc[arr_join['mb_gid'].isin(added_gids), 'arranger'])) or "没有") + "。")
    w("")

    # ---- 4 lost
    w("## 4. 旧总表有、新总表没有的作曲家")
    w("")
    if not lost:
        w(f"没有。旧总表的 {len(old):,} 位全部在新总表里（旧对照表 usable 的 key 在新输入里全部仍 usable、gid 相同，见第 0 节）。")
    else:
        check(set(lost) <= rejected_gids, f"旧总表有、新总表没有的作曲家里有不在 reject 里的：{sorted(set(lost) - rejected_gids)}")
        w(f"共 {len(lost)} 位，都是复核修正表 reject 的 key 配到的、别的 key 也不再用到的作曲家：")
        w("")
        rows = []
        for gid in lost:
            why = []
            for s, om in old_maps.items():
                for key in om.loc[(om["usable_for_corpus"] == "yes") & (om["mb_gid"] == gid), "source_key"]:
                    now = maps[s].set_index("source_key").loc[key]
                    why.append(f"{s} {key}：现在 {now['method']}，gid {now['mb_gid'][:8] or '（空）'}")
            rows.append([gid[:8], old_i.at[gid, "mb_name_latin"], "；".join(why)])
        w(md_table(["mb_gid", "作曲家", "原因"], rows))
    w("")

    w(f"### 4.1 和上一版 r3 总表比：去掉的作曲家（{len(dropped)} 位，全部）")
    w("")
    w(f"上一版是 2026-11-21 的 10 行 reject 之前的 out/stage3_composer_r3/composer_master.csv（备份在 archive/review_r6_pre/，{len(prev):,} 位）；这一版 {len(master):,} 位，"
      f"去掉 {len(dropped)} 位（脚本检查 {len(master):,} = {PREVIOUS_MASTER_ROWS:,} - {len(dropped)}）。更早两轮：70 行 reject 那一轮 8,346 → 8,295（去掉 51 位、6 位少一个 key），"
      "36 行 reject 那一轮 8,368 → 8,346（去掉 22 位）。")
    w("")
    rows = []
    for gid in dropped:
        hits = reject_rows[reject_rows["mb_gid"] == gid]
        r = prev_i.loc[gid]
        rows.append([gid, r["mb_name_latin"], f"{r['mb_birth_year']}-{r['mb_death_year']}", r["nationality_approx"] or "（空）",
                     "；".join(f"{x['source']}：{x['key']}" for _, x in hits.iterrows()),
                     "在" if gid in set(old["mb_gid"]) else "不在（r3 新加的）"])
    w(md_table(["mb_gid", "MB 名字", "MB 生卒年", "nationality_approx", "reject 的 key", "在不在 7,930 位的旧总表里"], rows))
    w("")
    w(f"### 4.2 这一轮 reject 配到、但别的 key 仍配到的作曲家（{len(partial)} 位）")
    w("")
    w("这些作曲家只去掉了配错的 key，本人仍在总表里。MB 的列和上一版相同（第 0 节）；下表列出剩下的 key 和变了的每一列（上一版 → 这一版）。")
    w("")
    if not partial:
        w("没有：这一轮 reject 配到的作曲家，没有一位还被别的 IMSLP、MAESTRO 或复现表的 usable key 配到，所以全部从总表里去掉（第 4.1 节）。")
        w("")
    rows = []
    for g in sorted(partial, key=lambda g: new_i.at[g, "mb_name_latin"]):
        hits = round_rows[round_rows["mb_gid"] == g]
        rows.append([g, new_i.at[g, "mb_name_latin"], "；".join(f"{x['source']}：{x['key']}" for _, x in hits.iterrows()),
                     "；".join(f"{src}：{k}（{m}）" for src, k, m in remaining[g]),
                     "；".join(f"{c}：{a or '（空）'} → {b or '（空）'}" for c, a, b in partial_changes[g])])
    if rows:
        w(md_table(["mb_gid", "MB 名字", "这一轮 reject 的 key", "剩下的 key（method）", "变了的列"], rows))
    w("")
    w(f"复核修正表全部 reject 涉及、但仍在总表里的作曲家共 {len(rejected_still)} 位：" + ("、".join(new_i.at[g, "mb_name_latin"] for g in rejected_still) or "没有") + "。其余作曲家和上一版逐列相同（第 0 节）。")
    w("")

    # ---- 5 nationality notes
    w("## 5. nationality_approx：上溯到国家的、area 是 Europe 留空的")
    w("")
    w("规则和旧总表相同：area 是城市（City、Municipality）或保留的 9 个以外的 Subdivision 的，上溯到最近的 Country（标记 city_to_country、subdivision_to_country）；area 是没有类型的 Europe 的，上溯不到国家，留空（标记 no_country）。")
    w("")
    rows = []
    for label, fn in [("城市上溯到国家（city_to_country）", lambda f: tag_count(f, ("city_to_country",))),
                      ("行政区上溯到国家（subdivision_to_country）", lambda f: tag_count(f, ("subdivision_to_country",))),
                      ("上溯到国家，合计", lambda f: tag_count(f, CLIMB_TAGS)),
                      ("area 是 Europe，留空（no_country）", lambda f: tag_count(f, ("no_country",))),
                      ("保留的 9 个 Subdivision（subdivision）", lambda f: tag_count(f, ("subdivision",))),
                      ("已不存在的国家（historical_state）", lambda f: tag_count(f, ("historical_state",)))]:
        o, n = fn(old), fn(master)
        rows.append([label, o, n, f"{n - o:+}"])
    w(md_table(["", "旧总表", "新总表", "差"], rows))
    w("")
    for frame, label in ((old, "旧"), (master, "新")):
        differs_n = frame[frame["nationality_approx"] != frame["mb_area"]]
        check(int((differs_n["nationality_approx"] != "").sum()) == tag_count(frame, CLIMB_TAGS), f"{label}总表上溯的人数和标记数不同")
        check(set(differs_n.loc[differs_n["nationality_approx"] == "", "mb_area"]) <= {"Europe"}, f"{label}总表留空的 area 不只是 Europe")
        check(int((differs_n["nationality_approx"] == "").sum()) == tag_count(frame, ("no_country",)), f"{label}总表留空的人数和 no_country 不同")
    w("核对：\"nationality_approx 和 mb_area 不同、且不为空\" 的人数等于上溯的合计；\"不同、且为空\" 的都是 Europe，人数等于 no_country（新旧两版都核对过）。")
    w("")
    old_climbed = sorted(set(old.loc[old["nationality_note"].str.contains("subdivision_to_country"), "mb_area"]))
    w(f"上溯的 Subdivision：旧总表 {len(old_climbed)} 个（{'、'.join(old_climbed)}）；新总表 {len(info['climbed_subdivisions'])} 个"
      + (f"，新多出 {'、'.join(sorted(set(info['climbed_subdivisions']) - set(old_climbed)))}" if set(info['climbed_subdivisions']) - set(old_climbed) else "，相同") + "。")
    w("")
    w("新加的作曲家里上溯或留空的（全部）：")
    w("")
    add_i = new_i.loc[added_gids]
    sel = add_i[add_i["nationality_note"].str.split("; ").map(lambda t: any(x in t for x in CLIMB_TAGS + ("no_country",)))]
    rows = [[g[:8], r["mb_name_latin"], f"{r['mb_birth_year']}-{r['mb_death_year']}", f"{r['mb_area']}（{r['mb_area_type'] or '无类型'}）",
             r["nationality_approx"] or "（空）", r["nationality_note"]] for g, r in sel.sort_values("mb_sort_name").iterrows()]
    w(md_table(["mb_gid", "作曲家", "生卒", "area", "nationality_approx", "nationality_note"], rows) if rows else "没有。")
    w("")

    # ---- 6 coverage of nationality, both denominators
    w("## 6. nationality_approx 的覆盖率（和旧总表比）")
    w("")
    w("分母 (乙) 是来源的全部 key 和行（排除 excluded_non_person），和旧总表报告第 1 节相同。")
    w("")
    rows = []
    for s, suffix in SOURCES.items():
        d = maps[s][maps[s]["method"] != "excluded_non_person"]
        for frame, label, m in ((old, "旧", old_maps[s]), (master, "新", maps[s])):
            att = frame.set_index("mb_gid")["nationality_approx"]
            u = m[m["usable_for_corpus"] == "yes"]
            nat = u[u["mb_gid"].map(att) != ""]
            rows.append([s, label, pct(len(u), len(d)), pct(len(nat), len(d)), pct(int(nat["n_rows"].astype(int).sum()), int(d["n_rows"].astype(int).sum()))])
    w(md_table(["来源", "总表", "usable 的 key", "有 nationality_approx 的 key", "有 nationality_approx 的行"], rows))
    w("")

    # ---- 7 reasons
    w("## 7. 没进总表的 key 的原因（和旧版比）")
    w("")
    order = ["no_artist", "artist_without_works", "name_mismatch_candidate", "ambiguous_unresolved", "alias_unverified", "r3_review_reject", "excluded_non_person"]
    rows = []
    for reason in order:
        row = [reason]
        for s in SOURCES:
            o = old_not[(old_not["source"] == s) & (old_not["reason"] == reason)]
            n = not_in[s][not_in[s]["reason"] == reason]
            row.append(f"{len(o):,} 个、{int(o['n_rows'].astype(int).sum()):,} 行 → {len(n):,} 个、{int(n['n'].sum()):,} 行" if len(o) or len(n) else "")
        rows.append(row)
    check(set().union(*(set(r["reason"]) for r in not_rows)) <= set(order), "没进总表的原因里有没列出的类别")
    w(md_table(["原因", "IMSLP（旧 → 新）", "MAESTRO（旧 → 新）", "GiantMIDI（旧 → 新）"], rows))
    w("")
    w("r3 新接受的 key 原来都在 no_artist、artist_without_works 等类别里，所以这些类别变少；r3_review_reject 是复核修正表 reject 的 3 个。")
    w("")

    # ---- write
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(master, args.out_dir / "composer_master.csv")
    with open(args.out_dir / "composer_not_in_master.csv", "w", encoding="utf-8-sig", newline="") as handle:
        for i, part in enumerate(not_parts):
            part.to_csv(handle, index=False, header=(i == 0), lineterminator="\n")
    written = read_csv(args.out_dir / "composer_master.csv")
    check(len(written) == len(master) and (written.values == master.values).all(), "写出后读回的 composer_master.csv 和内存里的表不一致")
    check(not written[YEAR_COLUMNS + SRC_YEAR_TEXT_COLUMNS].apply(lambda c: c.str.contains(r"\.")).any().any(), "写出后年份列里有小数点")
    check(len(read_csv(args.out_dir / "composer_not_in_master.csv")) == sum(len(p) for p in not_parts), "写出的 composer_not_in_master.csv 行数不对")
    sample = written.iloc[sorted(random.Random(SAMPLE_SEED).sample(range(len(written)), 10))]
    w("## 8. 写出后随机抽 10 行核对年份")
    w("")
    w(f"重新读入写出的 composer_master.csv，随机种子 {SAMPLE_SEED}。全表的年份列都检查过，没有小数点。")
    w("")
    cols = ["mb_name_latin", "mb_birth_year", "mb_death_year", "src_year_first_min_imslp", "src_year_first_max_imslp",
            "src_birth_giantmidi", "src_death_giantmidi", "nationality_approx"]
    w(md_table(["行号"] + cols, [[i + 2] + [r[c] for c in cols] for i, r in sample.iterrows()]))
    w("")
    text = "\n".join(R) + "\n"
    check("—" not in text, "报告里有 em dash")
    (args.out_dir / "composer_master_report.md").write_text(text, encoding="utf-8")
    print(f"done: {len(master)} rows (old {len(old)}, previous r3 {len(prev)}), added {len(added_gids)}, lost {len(lost)}, dropped vs previous r3 {len(dropped)}, rejected still {len(rejected_still)}; script {script_sha}")


if __name__ == "__main__":
    sys.exit(main())
