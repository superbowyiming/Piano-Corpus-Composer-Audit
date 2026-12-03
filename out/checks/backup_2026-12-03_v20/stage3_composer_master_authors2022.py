"""Stage 3 (composer part) rebuilt on the GiantMIDI authors' release. Purpose A.

Four sources, each aggregated on its own and joined with merge(validate="one_to_one"); no pd.concat:
  IMSLP            out/stage1_composer/composer_map_imslp.csv (the same file as the old table)
  MAESTRO          out/stage1_composer/composer_map_maestro.csv (the same file as the old table)
  authors2022      out/stage1_composer/composer_map_giantmidi_authors2022.csv (GiantMIDI candidate list, authors' release, 2022)
  piano_list       the GiantMIDI-Piano piece list rebuilt in memory by bias_giantmidi_corpus.py; composers matched through authors2022
The 2026 re-run (raw/full_music_pieces.tsv) is not a source here. The old table out/stage3_composer/ is only read.

Nationality rule: identical to stage3_composer_master.py (helpers imported; the decision chain is repeated here because it
lives inside that script's main()). The script stops if any MB column of a composer differs from the old table.
Writes only to out/stage3_composer_authors2022/: composer_master.csv, composer_not_in_master.csv, composer_master_report.md.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

from bias_data_provenance import AUTHOR_TABLE, UK_IE
from bias_giantmidi_corpus import connect_manual, load_manual, load_split, piece_list
from bias_unmatched_check import NATIONALITY_MAP
from stage3_composer_master import (
    NATIONALITY_TYPES_AS_IS,
    NATIONALITY_TYPES_CLIMB,
    NOTE_TAGS,
    STAGE2_ALIGNED,
    SUBDIVISIONS_KEPT,
    bucket,
    check,
    fetch_mb,
    md_table,
    nearest_countries,
    pct,
    read_csv,
    reason_of,
    stop,
    write_csv,
    year_text,
)

BASE_DIR = Path(__file__).resolve().parent
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"
OLD_DIR = BASE_DIR / "out" / "stage3_composer"
OUT_DIR = BASE_DIR / "out" / "stage3_composer_authors2022"
CHECK_MD = STAGE1_DIR / "composer_map_giantmidi_authors2022_check.md"

SOURCES = {"IMSLP": "imslp", "MAESTRO": "maestro", "作者候选表": "authors2022", "曲目清单": "piano_list"}
MAP_FILES = {"IMSLP": STAGE1_DIR / "composer_map_imslp.csv", "MAESTRO": STAGE1_DIR / "composer_map_maestro.csv",
             "作者候选表": STAGE1_DIR / "composer_map_giantmidi_authors2022.csv"}
OLD_GIANT_MAP = STAGE1_DIR / "composer_map_giantmidi.csv"
EXPECTED_OLD = {"IMSLP": (25969, 24952), "MAESTRO": (1276, 1276)}  # usable rows, rows with nationality_approx (old table)
EXPECTED_ARRANGER_ROWS_WITH_GID = 47
MB_COLUMNS = ["mb_name_latin", "mb_name", "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_ended", "nationality_approx",
              "nationality_note", "mb_area", "mb_area_type", "mb_area_ended", "mb_area_country", "mb_birth_place",
              "mb_birth_country"]
REASON_LABELS = {"no_artist": "no_artist（MB 里根本没有这个名字）", "artist_without_works": "artist_without_works",
                 "name_mismatch_candidate": "name_mismatch_candidate", "ambiguous_unresolved": "ambiguous_unresolved",
                 "alias_unverified": "alias_unverified"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    started = datetime.now()
    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]

    # ---- inputs
    split = load_split()
    plist = piece_list(split)
    check(len(plist) == 10855 and plist["key"].nunique() == 2786, "曲目清单不是 10,855 首、2,786 位，A 没有重建成，不做 C")
    maps: dict[str, pd.DataFrame] = {}
    for s, path in MAP_FILES.items():
        f = read_csv(path)
        f["n"] = f["n_rows"].astype(int)
        maps[s] = f
    auth = maps["作者候选表"].set_index("source_key", drop=False)
    list_counts = plist["key"].value_counts()
    check(set(list_counts.index) <= set(auth.index), "曲目清单有作者候选表 map 里没有的 key")
    pl = auth.loc[sorted(list_counts.index)].copy().reset_index(drop=True)
    pl["n"] = pl["source_key"].map(list_counts).astype(int)
    pl["n_rows"] = pl["n"].astype(str)
    maps["曲目清单"] = pl
    maps = {s: maps[s] for s in SOURCES}
    check(int(pl["n"].sum()) == 10855, "曲目清单的行数合计不是 10,855")
    usable = {s: m[m["usable_for_corpus"] == "yes"].copy() for s, m in maps.items()}
    for s, u in usable.items():
        check((u["mb_gid"] != "").all(), f"{s} 有 usable = yes 但没有 mb_gid 的行")
    for s, (rows_expected, _) in EXPECTED_OLD.items():
        check(int(usable[s]["n"].sum()) == rows_expected, f"{s} usable 行数和旧总表不同")

    old = read_csv(OLD_DIR / "composer_master.csv")
    gids = sorted(set().union(*(set(u["mb_gid"]) for u in usable.values())))
    all_gids = sorted(set(gids) | set(old["mb_gid"]))
    artists, areas, graph = fetch_mb(all_gids)
    parents = graph["parents"]

    names: dict[str, tuple[str, str, str]] = {}
    for s, u in usable.items():
        for gid, latin, name, sort_name in zip(u["mb_gid"], u["mb_name_latin"], u["mb_name"], u["mb_sort_name"]):
            value = (latin, name, sort_name)
            check(names.setdefault(gid, value) == value, f"{gid} 在不同来源里的名字不一致")

    # ---- nationality: the same decision chain as stage3_composer_master.main()
    subdivision_ids: dict[str, set[int]] = defaultdict(set)
    for gid in all_gids:  # kept subdivisions are identified on the union, so the ids are the old table's ids
        area_id = artists[gid]["area"]
        if area_id is not None and areas[area_id]["type"] == "Subdivision":
            subdivision_ids[areas[area_id]["name"]].add(area_id)
    for name in SUBDIVISIONS_KEPT:
        check(len(subdivision_ids.get(name, set())) == 1, f"保留的 Subdivision {name!r} 对应 {len(subdivision_ids.get(name, set()))} 个 area，应恰好 1 个")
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
    mb_part = pd.DataFrame(mb_rows)
    by_gid = mb_part.set_index("mb_gid")
    for s, u in usable.items():
        for col in ["mb_birth_year", "mb_death_year", "mb_area", "mb_birth_place"]:
            bad = int((u[col].values != by_gid.loc[u["mb_gid"], col].values).sum())
            check(bad == 0, f"{s} 的 {col} 有 {bad} 行和库里不一致")

    # self-check: every MB column equals the old table for composers present in both
    old_i = old.set_index("mb_gid")
    both = sorted(set(gids) & set(old["mb_gid"]))
    diff_cols = {c: int((by_gid.loc[both, c].values != old_i.loc[both, c].values).sum()) for c in MB_COLUMNS}
    check(not any(diff_cols.values()), f"和旧总表都有的作曲家，MB 的列不同：{ {k: v for k, v in diff_cols.items() if v} }")

    # ---- raw source values (one value per key, checked)
    author_raw = pd.read_csv(AUTHOR_TABLE, sep="\t", dtype=str, encoding="utf-8")
    author_raw["source_key"] = author_raw["surname"].fillna("") + ", " + author_raw["firstname"].fillna("")
    src_values = {}
    for col in ["nationality", "birth", "death"]:
        values = author_raw.groupby("source_key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((values.map(len) > 1).sum()) == 0, f"作者候选表里同一个 key 的 {col} 不止一个值")
        src_values[col] = values.map(lambda v: v[0])
    list_nat = plist.groupby("key")["nationality"].agg(lambda x: sorted(set(x)))
    check(int((list_nat.map(len) > 1).sum()) == 0, "曲目清单里同一个 key 的 nationality 不止一个值")
    list_nat = list_nat.map(lambda v: v[0])

    # ---- per-source aggregation by mb_gid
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
            if source == "作者候选表":
                for col in ["nationality", "birth", "death"]:
                    row[f"src_{col}_authors2022"] = "; ".join(src_values[col][k] for k in group["source_key"])
            if source == "曲目清单":
                row["src_nationality_piano_list"] = "; ".join(list_nat[k] for k in group["source_key"])
            rows.append(row)
        return pd.DataFrame(rows)

    master = mb_part
    for source in SOURCES:
        master = master.merge(aggregate(source), on="mb_gid", how="left", validate="one_to_one")

    aligned = read_csv(STAGE2_ALIGNED)
    arr = aligned[(aligned["arranger"] != "") & (aligned["arranger_mb_gid"] != "")]
    check(len(arr) == EXPECTED_ARRANGER_ROWS_WITH_GID, f"MAESTRO 有 gid 的改编行 {len(arr)}，应是 47")
    arr_counts = arr.groupby("arranger_mb_gid").size().rename("n_rows_maestro_arranger").reset_index().rename(columns={"arranger_mb_gid": "mb_gid"})
    master = master.merge(arr_counts[arr_counts["mb_gid"].isin(set(gids))], on="mb_gid", how="left", validate="one_to_one")
    for suffix in SOURCES.values():
        master[f"in_{suffix}"] = master[f"in_{suffix}"].fillna("no")
        master[f"n_rows_{suffix}"] = master[f"n_rows_{suffix}"].fillna(0).astype(int).astype(str)
    master["n_rows_maestro_arranger"] = master["n_rows_maestro_arranger"].fillna(0).astype(int).astype(str)
    conflict_cols = [f"_year_conflict_{s}" for s in SOURCES.values()]
    master["any_year_conflict"] = master[conflict_cols].fillna(False).astype(bool).any(axis=1).map({True: "yes", False: "no"})
    master = master.drop(columns=conflict_cols).fillna("")
    columns = ["mb_gid"] + MB_COLUMNS
    for suffix, extra in (("imslp", ["src_keys_imslp", "method_imslp", "confidence_imslp"]),
                          ("maestro", ["n_rows_maestro_arranger", "method_maestro"]),
                          ("authors2022", ["src_keys_authors2022", "method_authors2022", "confidence_authors2022",
                                           "src_nationality_authors2022", "src_birth_authors2022", "src_death_authors2022"]),
                          ("piano_list", ["src_keys_piano_list", "method_piano_list", "confidence_piano_list", "src_nationality_piano_list"])):
        columns += [f"in_{suffix}", f"n_rows_{suffix}"] + extra
    columns += ["src_year_first_min_imslp", "src_year_first_max_imslp", "any_year_conflict"]
    check(set(columns) == set(master.columns), f"列不对：{set(columns) ^ set(master.columns)}")
    master = master[columns].sort_values(["mb_sort_name", "mb_gid"]).reset_index(drop=True)
    check(master["mb_gid"].is_unique, "mb_gid 不唯一")

    # ---- self-check against the old table: IMSLP and MAESTRO, composer by composer
    m_i = master.set_index("mb_gid")
    self_check = {}
    for s, suffix in (("IMSLP", "imslp"), ("MAESTRO", "maestro")):
        old_part = old[old[f"n_rows_{suffix}"].astype(int) > 0].set_index("mb_gid")
        new_part = m_i[m_i[f"n_rows_{suffix}"].astype(int) > 0]
        check(set(old_part.index) == set(new_part.index), f"{s} 的作曲家集合和旧总表不同")
        idx = sorted(old_part.index)
        check((old_part.loc[idx, f"n_rows_{suffix}"].values == new_part.loc[idx, f"n_rows_{suffix}"].values).all(), f"{s} 有作曲家的行数和旧总表不同")
        check((old_part.loc[idx, "nationality_approx"].values == new_part.loc[idx, "nationality_approx"].values).all(), f"{s} 有作曲家的 nationality_approx 和旧总表不同")
        nat_rows = int(new_part.loc[new_part["nationality_approx"] != "", f"n_rows_{suffix}"].astype(int).sum())
        check(nat_rows == EXPECTED_OLD[s][1], f"{s} nationality_approx 非空行数 {nat_rows}，旧总表是 {EXPECTED_OLD[s][1]}")
        self_check[s] = (len(idx), int(new_part[f"n_rows_{suffix}"].astype(int).sum()))

    # ---- not in master
    not_rows = {}
    for s, m in maps.items():
        rest = m[m["usable_for_corpus"] != "yes"].copy()
        rest["reason"] = [reason_of(r) for _, r in rest.iterrows()]
        rest["source"] = s
        not_rows[s] = rest
    not_columns = ["source", "source_key", "n_rows", "reason", "method", "unmatched_reason", "mb_gid", "mb_name_latin", "alt_mb_gids", "alias_check"]
    not_frame_rows = []
    for s, r in not_rows.items():
        not_frame_rows += r.sort_values(["n", "source_key"], ascending=[False, True])[not_columns].to_dict("records")
    not_frame = pd.DataFrame(not_frame_rows, columns=not_columns)

    # ---- key-level frames
    attrs = master.set_index("mb_gid")
    key_frames = {}
    for s, u in usable.items():
        k = u[["source_key", "n", "mb_gid", "method"]].copy()
        for col in ["nationality_approx", "mb_birth_year", "mb_death_year", "mb_name_latin"]:
            k[col] = attrs.loc[k["mb_gid"], col].values
        key_frames[s] = k
    denom = {}
    for s, m in maps.items():
        d = m[m["method"] != "excluded_non_person"]
        denom[s] = (len(d), int(d["n"].sum()))

    # ======================================================================= report
    R: list[str] = []
    finished = datetime.now()
    R += ["# 阶段 3（作者发布版）：作曲家总表报告", "",
          "**服务于用途 A（语料库偏差分析）。**", "",
          f"- 脚本：stage3_composer_master_authors2022.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M:%S} 到 {finished:%H:%M:%S}。",
          f"- 输出（都在 out/stage3_composer_authors2022/）：composer_master.csv（{len(master):,} 行，一个 MB 作曲家一行）、composer_not_in_master.csv（{len(not_frame):,} 行）、本报告。",
          "- 四个来源：IMSLP（imslp_piano_solo.csv）、MAESTRO、**作者候选表** = GiantMIDI 作者候选表（2022 年仓库发布）、"
          "**曲目清单** = GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建，见 out/bias_chapter/giantmidi_corpus.md）。复现表（2026）不在这张总表里，旧总表 out/stage3_composer/ 没有改动。",
          "- 只用 usable_for_corpus = yes 的匹配。国籍规则和旧总表完全相同（stage3_composer_master.py 的规则，9 个保留的 Subdivision，其余上溯到国家）。"
          "曲目清单的作曲家配对直接用作者候选表的配对结果（同一个 key）。", ""]

    R += ["## 0. 自检和分母", "", "### 0.1 这张总表的自检 [已核对：不过脚本会停]", ""]
    R += md_table(["检查", "结果"], [
        ["IMSLP：每位作曲家的行数和 nationality_approx 和旧 composer_master.csv 相同", f"{self_check['IMSLP'][0]:,} 位、{self_check['IMSLP'][1]:,} 行，全部相同"],
        ["MAESTRO：同上", f"{self_check['MAESTRO'][0]:,} 位、{self_check['MAESTRO'][1]:,} 行，全部相同"],
        ["新旧总表都有的作曲家，MB 的 14 列（名字、生卒年、国籍、area 等）逐个相同", f"{len(both):,} 位，全部相同"],
        ["作曲家总数", f"新表 {len(master):,} 位；旧表 {len(old):,} 位；两表都有 {len(both):,} 位；只在新表 {len(set(gids) - set(old['mb_gid'])):,} 位；只在旧表 {len(set(old['mb_gid']) - set(gids)):,} 位"],
    ]) + [""]
    check_text = CHECK_MD.read_text(encoding="utf-8")
    sec1 = check_text.split("## 1. 自检：和 composer_map_giantmidi.csv 比", 1)[1].split("## 2. 分母为什么比文件行数少", 1)
    sec2 = sec1[1].split("## 3. 结果概况", 1)[0]
    R += ["### 0.2 作者候选表的作曲家配对（阶段 1）的自检", "",
          f"全文在 out/stage1_composer/composer_map_giantmidi_authors2022_check.md。", "", sec1[0].strip(), ""]
    R += ["### 0.3 分母为什么比文件行数少", "", sec2.strip(), ""]

    # ---- 1 coverage
    old_giant = read_csv(OLD_GIANT_MAP)
    old_giant["n"] = old_giant["n_rows"].astype(int)
    og_d = old_giant[old_giant["method"] != "excluded_non_person"]
    og_u = old_giant[old_giant["usable_for_corpus"] == "yes"]
    R += ["## 1. 覆盖率", "", "### 1.1 三份 GiantMIDI 表并排（usable_for_corpus = yes 的口径，分母不含 excluded_non_person）", ""]
    rows = [["GiantMIDI 候选表（2026 年复现，旧数字）", pct(len(og_u), len(og_d)), pct(int(og_u["n"].sum()), int(og_d["n"].sum()))]]
    for s, label in (("作者候选表", "GiantMIDI 作者候选表（2022 年仓库发布）"), ("曲目清单", "GiantMIDI-Piano 曲目清单（重建）")):
        rows.append([label, pct(len(usable[s]), denom[s][0]), pct(int(usable[s]["n"].sum()), denom[s][1])])
    R += md_table(["来源", "按作曲家（key）", "按行"], rows) + [""]
    R += ["### 1.2 覆盖率明细（格式同旧报告第 1 节）", "",
          "两个分母：(甲) usable 的 key 和行；(乙) 来源的全部 key 和行（排除 excluded_non_person）。**稿子用分母 (乙)。**"
          "\"作曲家数\"在各来源里按来源的 key 数；最后一行是四个来源合起来、按 MB 作曲家（mb_gid）数。", ""]
    metrics = [("nationality_approx", lambda f: f["nationality_approx"] != ""), ("生年", lambda f: f["mb_birth_year"] != ""),
               ("卒年", lambda f: f["mb_death_year"] != ""), ("生卒年都有", lambda f: (f["mb_birth_year"] != "") & (f["mb_death_year"] != ""))]
    for label, fn in metrics:
        rows = []
        for s, k in key_frames.items():
            hit = k[fn(k)]
            rows.append([s, pct(len(hit), len(k)), pct(int(hit["n"].sum()), int(k["n"].sum())), pct(len(hit), denom[s][0]), pct(int(hit["n"].sum()), denom[s][1])])
        hit_g = master[fn(master)]
        rows.append(["四个来源合起来（mb_gid）", pct(len(hit_g), len(master)), "", "", ""])
        R += [f"#### {label}", ""] + md_table(["来源", "(甲) key", "(甲) 行", "(乙) key", "(乙) 行"], rows) + [""]
    R += ["分母 (乙)：" + "；".join(f"{s} {denom[s][0]:,} 个 key、{denom[s][1]:,} 行" for s in SOURCES) + "。", ""]

    # ---- 2 strata and reasons
    R += ["## 2. 按 n_rows 分层，以及没进总表的原因", "", "### 2.1 分层（排除项不计入；括号里是占该层的比例）", ""]
    rows = []
    for s, m in maps.items():
        d = m[m["method"] != "excluded_non_person"].copy()
        d["b"] = d["n"].map(bucket)
        for b in ["1", "2-9", "10-99", "100+"]:
            g = d[d["b"] == b]
            if g.empty:
                continue
            us, hi = g[g["usable_for_corpus"] == "yes"], g[g["confidence"] == "high"]
            rows.append([s, b, f"{len(g):,}", f"{int(g['n'].sum()):,}", pct(len(us), len(g)), pct(int(us["n"].sum()), int(g["n"].sum())), pct(int(hi["n"].sum()), int(g["n"].sum()))])
    R += md_table(["来源", "n_rows", "key 数", "行数", "usable 的 key", "usable 的行", "high 的行"], rows) + [""]
    R += ["### 2.2 没进总表的原因（排除项单列）", ""]
    fmt = lambda g: f"{len(g):,} 个，{int(g['n'].sum()):,} 行"
    rows = [[lab] + [fmt(not_rows[s][not_rows[s]["reason"] == r]) for s in SOURCES] for r, lab in REASON_LABELS.items()]
    rows.append(["合计"] + [fmt(not_rows[s][not_rows[s]["reason"] != "excluded_non_person"]) for s in SOURCES])
    rows.append(["（另）excluded_non_person，不计入分母"] + [fmt(not_rows[s][not_rows[s]["reason"] == "excluded_non_person"]) for s in SOURCES])
    R += md_table(["原因"] + list(SOURCES), rows) + [""]

    # ---- 3 nationality distribution
    R += ["## 3. 按 nationality_approx 的分布", "",
          "分母是各来源的全部行和全部作曲家 key（排除 excluded_non_person）：" + "；".join(f"{s} {denom[s][1]:,} 行、{denom[s][0]:,} 位" for s in SOURCES) + "。"
          "\"没配上 MB\"是 usable_for_corpus 不是 yes 的（包括 MB 里没有这个人、候选不唯一、alias 未核实）；\"配上了但没有国籍\"是 usable、但 nationality_approx 为空的。排序按曲目清单的行数。", ""]
    table: dict[str, dict[str, tuple[int, int]]] = defaultdict(dict)
    for s, k in key_frames.items():
        for nat, g in k[k["nationality_approx"] != ""].groupby("nationality_approx"):
            table[nat][s] = (int(g["n"].sum()), len(g))
    order = sorted(table, key=lambda v: (-table[v].get("曲目清单", (0, 0))[0], -table[v].get("作者候选表", (0, 0))[0], v))
    def cell(s: str, rows_keys: tuple[int, int]) -> list[str]:
        r, c = rows_keys
        return [f"{r:,}（{r / denom[s][1]:.2%}）", f"{c:,}（{c / denom[s][0]:.2%}）"]
    rows = []
    for nat in order:
        row = [nat]
        for s in SOURCES:
            row += cell(s, table[nat].get(s, (0, 0)))
        rows.append(row)
    empty_row, un_row, total_row = ["配上了但没有国籍"], ["没配上 MB"], ["合计（分母）"]
    for s, k in key_frames.items():
        e = k[k["nationality_approx"] == ""]
        empty = (int(e["n"].sum()), len(e))
        un = (denom[s][1] - int(k["n"].sum()), denom[s][0] - len(k))
        empty_row += cell(s, empty)
        un_row += cell(s, un)
        total_row += [f"{denom[s][1]:,}", f"{denom[s][0]:,}"]
        named = sum(v.get(s, (0, 0))[0] for v in table.values())
        check(named + empty[0] + un[0] == denom[s][1], f"{s} 第 3 节的行数合计和分母不一致")
    rows += [empty_row, un_row, total_row]
    header = ["nationality_approx"]
    for s in SOURCES:
        header += [f"{s} 行", f"{s} 作曲家"]
    R += md_table(header, rows) + [""]

    # ---- 4 British
    uk = lambda nat: nat in UK_IE
    a_map = usable["作者候选表"].set_index("source_key")
    a_mb = a_map[["mb_gid"]].join(attrs[["nationality_approx", "mb_birth_year", "mb_death_year"]], on="mb_gid")
    a_mb = a_mb[a_mb["nationality_approx"] != ""]
    R += ["## 4. 标 British、但 MB 不是英国或爱尔兰", "",
          "口径同 out/bias_chapter/data_provenance.md 第 5.2 节：nationality 写 British，nationality_approx 不是 United Kingdom、England、Scotland、Wales、Northern Ireland、Ireland。"
          "这里的 MB 国家来自作者候选表自己的配对（第 0.2 节），所以作者候选表的数字可能和 data_provenance.md（当时借用复现表的配对）不同。移民作曲家按这个口径也算，不一定是错。", ""]
    def british(frame_nat: pd.Series, n_rows: pd.Series | None) -> pd.DataFrame:
        j = pd.DataFrame({"nat": frame_nat}).join(a_mb, how="inner")
        j = j[(j["nat"] == "British") & ~j["nationality_approx"].map(uk)].copy()
        j["n"] = n_rows.reindex(j.index).fillna(0).astype(int) if n_rows is not None else 0
        return j.sort_values(["n"], ascending=False)
    list_wrong = british(list_nat, list_counts)
    auth_counts = author_raw["source_key"].value_counts()
    auth_wrong = british(src_values["nationality"], auth_counts)
    manual = load_manual()
    list_keys = sorted(list_counts.index)
    conn, steps = connect_manual(list_keys, manual)
    manual_by_key = manual.assign(key=manual["composer_name"].map(conn)).dropna(subset=["key"]).set_index("key")
    man_wrong = british(manual_by_key["nationality"], list_counts)
    joined_list = pd.DataFrame({"nat": list_nat}).join(a_mb, how="inner")
    joined_man = pd.DataFrame({"nat": manual_by_key["nationality"]}).join(a_mb, how="inner")
    R += md_table(["表", "连上有国家的 MB 作曲家", "其中标 British", "British 但 MB 不是英国或爱尔兰", "这些人在该表的行数"], [
        ["曲目清单（表里自带的 nationality）", f"{len(joined_list):,}", f"{int((joined_list['nat'] == 'British').sum()):,}", f"**{len(list_wrong):,}**", f"**{int(list_wrong['n'].sum()):,}**"],
        ["作者候选表", f"{a_mb.shape[0]:,}", f"{int((src_values['nationality'].reindex(a_mb.index) == 'British').sum()):,}", f"**{len(auth_wrong):,}**", f"**{int(auth_wrong['n'].sum()):,}**"],
        ["人工核对表（新的连接）", f"{len(joined_man):,}", f"{int((joined_man['nat'] == 'British').sum()):,}", f"**{len(man_wrong):,}**", "（人工核对表没有行数；下表的行数是曲目清单的行数）"],
    ]) + [""]
    check(len(man_wrong) == 13 and "Albert, Eugen d'" in man_wrong.index, "人工核对表的 British 名单和预期不同")
    nat_diff = [k for k in list_nat.index if list_nat[k] != src_values["nationality"][k]]
    R += [f"人工核对表的新连接：按 out/bias_chapter/giantmidi_corpus.md 第 6.2 节，把曲目清单的 2,786 个 key 和人工核对表的名字一对一连，连上 {len(conn):,} 个（第 1 步 {steps['step1']:,}，第 2 步 {steps['step2']}）。"
          "data_provenance.md 第 5.2 节当时是 12 位，这里 13 位：多出的是 Albert, Eugen d'，旧的连接连不上 d' 开头的姓。", "",
          f"曲目清单的 nationality 是表里自带的；{len(list_nat):,} 位里有 {len(nat_diff):,} 位和作者候选表同一个 key 的 nationality 不同。", ""]
    R += ["**曲目清单：全部**", ""] + md_table(["作曲家 key", "曲目清单行数", "MB 的国家", "MB 生卒年", "人工核对表的国籍"],
        [[k, f"{int(r.n):,}", r.nationality_approx, f"{r.mb_birth_year}-{r.mb_death_year}", manual_by_key["nationality"].get(k, "（没连上）")] for k, r in list_wrong.iterrows()]) + [""]
    R += ["**人工核对表：全部**", ""] + md_table(["作曲家 key", "曲目清单行数", "MB 的国家", "MB 生卒年"],
        [[k, f"{int(r.n):,}", r.nationality_approx, f"{r.mb_birth_year}-{r.mb_death_year}"] for k, r in man_wrong.iterrows()]) + [""]

    # ---- 5 manual vs MB
    strict = {k: set(v[0]) for k, v in NATIONALITY_MAP.items()}
    cat = Counter()
    mismatch = Counter()
    outside = Counter()
    usable_list = usable["曲目清单"].set_index("source_key")
    for name, nat in zip(manual["composer_name"], manual["nationality"]):
        key = conn.get(name)
        if key is None:
            cat["a_not_connected"] += 1
        elif key not in usable_list.index:
            cat["b_no_mb"] += 1
        elif attrs.at[usable_list.at[key, "mb_gid"], "nationality_approx"] == "":
            cat["c_no_nat"] += 1
        else:
            mb_nat = attrs.at[usable_list.at[key, "mb_gid"], "nationality_approx"]
            if nat == "unknown":
                cat["d_unknown"] += 1
            elif nat not in strict:
                cat["e_outside"] += 1
                outside[nat] += 1
            elif mb_nat in strict[nat]:
                cat["f_agree"] += 1
            else:
                cat["g_disagree"] += 1
                mismatch[(nat, mb_nat)] += 1
    check(sum(cat.values()) == len(manual), "第 5 节的分类合计不是 2,786")
    comparable = cat["f_agree"] + cat["g_disagree"]
    R += ["## 5. 人工核对表的国籍和 MB 是否一致", "",
          "用 out/bias_chapter/unmatched_check.md C.2 节的严格对照表（国籍形容词对今天的国家和总表原样保留的地区），历史国家不算一致。", ""]
    R += md_table(["类别", "作曲家数"], [
        ["人工核对表的名字（合计）", f"{len(manual):,}"],
        ["没连上曲目清单的 key", f"{cat['a_not_connected']:,}"],
        ["连上了，但没配上 MB（usable 不是 yes）", f"{cat['b_no_mb']:,}"],
        ["配上了 MB，但 nationality_approx 为空", f"{cat['c_no_nat']:,}"],
        ["有 MB 国籍，人工核对表写 unknown", f"{cat['d_unknown']:,}"],
        ["有 MB 国籍，人工核对表的值不在对照表里", f"{cat['e_outside']:,}"],
        ["**可比：一致**", f"**{cat['f_agree']:,}**"],
        ["**可比：不一致**", f"**{cat['g_disagree']:,}**"],
    ]) + [""]
    R += [f"**一致率：{pct(cat['f_agree'], comparable)}**（分母是可比的 {comparable:,} 位，不含 unknown 和对照表外的值）。", ""]
    R += ["对照表外的值：" + ("、".join(f"{k}（{v}）" for k, v in outside.most_common()) or "（没有）") + "。", ""]
    R += ["不一致最多的 20 种组合：", ""] + md_table(["人工核对表的国籍", "MB 的 nationality_approx", "作曲家数"],
        [[a, b, c] for (a, b), c in mismatch.most_common(20)]) + [""]
    R += ["不一致不等于人工核对表错了：MB 的 area 和\"国籍\"不是同一回事，边界变动和移民都会造成不一致。", ""]

    text = "\n".join(R) + "\n"
    check("—" not in text, "报告里有 em dash")
    for col in ["mb_birth_year", "mb_death_year", "src_year_first_min_imslp", "src_year_first_max_imslp"]:
        check(master[col].str.fullmatch(r"\d{0,4}").all(), f"年份列 {col} 有不是整数字符串的值")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(master, args.out_dir / "composer_master.csv")
    write_csv(not_frame, args.out_dir / "composer_not_in_master.csv")
    (args.out_dir / "composer_master_report.md").write_text(text, encoding="utf-8")
    print(f"wrote {args.out_dir}: master {len(master):,} rows; not in master {len(not_frame):,}; script sha {script_sha}")
    for s in SOURCES:
        print(s, "usable keys", len(usable[s]), "rows", int(usable[s]["n"].sum()), "denom", denom[s])
    print("british wrong list/authors/manual:", len(list_wrong), int(list_wrong["n"].sum()), len(auth_wrong), int(auth_wrong["n"].sum()), len(man_wrong))
    print("manual agree", dict(cat))


if __name__ == "__main__":
    main()
