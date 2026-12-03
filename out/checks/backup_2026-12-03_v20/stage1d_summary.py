"""Stage 1d summary.

Reads the stage-1 outputs in out/stage1_composer/ (after the stage-1d rules), the stage-1c backup in archive/out_stage1c/ and raw/
(read only). Does not connect to the database. Writes:
  out/stage1_composer/stage1d_summary.md
  out/stage1_composer/composer_changes_1d.csv
Run after stage1_composer_alignment.py.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUT_DIR = BASE_DIR / "out" / "stage1_composer"
BACKUP_DIR = BASE_DIR / "archive" / "out_stage1c"
BACKUP_1D_DIR = BASE_DIR / "archive" / "out_stage1d"  # 1d results before the first user-confirmed revision
BACKUP_R2_DIR = BASE_DIR / "archive" / "out_stage1d_r2"  # results after the first revision = before the second
ALIAS_CHECK_LABELS = {
    "verified": "verified：来源和 MB 的年份实际比对过且一致",
    "unverified_no_mb_dates": "MB 没有任何生卒年",
    "unverified_no_src_years": "来源没有年份",
    "unverified_not_comparable": "两边年份对不上同一项",
    "unverified_conflict": "比对后不一致",
    # values used before the revision
    "verified_checked": "（修订前）MB 生卒年齐全，比对过不冲突",
    "verified_no_src_years": "（修订前）MB 生卒年齐全，来源没有年份可比",
    "unverified_year_conflict": "（修订前）与来源年份冲突",
    "old_unverified_incomplete": "（修订前）MB 生卒年不全",
}
OVERRIDES_PATH = BASE_DIR / "overrides" / "composer_overrides.csv"
SOURCES = {
    "IMSLP": "composer_map_imslp.csv",
    "MAESTRO": "composer_map_maestro.csv",
    "GiantMIDI": "composer_map_giantmidi.csv",
}
EXCLUDED = "excluded_non_person"
YEAR_LIKE = re.compile(r"^-?\d+\.\d+$")
CATEGORY_ORDER = [
    "ambiguous_unresolved",
    "year_conflict",
    "alias_unverified",
    "ambiguous_picked",
    "no_dates_name_match",
    "name_mismatch_candidate",
    "artist_without_works",
    "maestro_composite",
]


# ---------------------------------------------------------------- helpers
def read_out(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def year(value: object) -> str:
    text = str(value).strip() if value is not None else ""
    return "" if text in {"", "nan"} else str(int(float(text)))


def dates(birth: object, death: object) -> str:
    return f"{year(birth)}-{year(death)}"


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def md_table(columns: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(cell(value) for value in row) + " |" for row in rows]
    return lines


def pct(numerator: int, denominator: int) -> str:
    return f"{numerator:,}/{denominator:,} ({numerator / denominator:.2%})" if denominator else f"{numerator}/0 (N/A)"


def is_latin_text(value: object) -> bool:
    letters = [char for char in str(value or "") if char.isalpha()]
    return bool(letters) and all("LATIN" in unicodedata.name(char, "") for char in letters)


def n(frame: pd.DataFrame) -> int:
    return int(frame["n_rows"].astype(int).sum()) if len(frame) else 0


# ---------------------------------------------------------------- sections
def alias_frame(maps: dict[str, pd.DataFrame]) -> pd.DataFrame:
    frame = pd.concat([maps[s].assign(source=s) for s in ("IMSLP", "GiantMIDI")], ignore_index=True)
    return frame[frame["alias_check"] != ""].copy()


def section_revision(before: dict[str, pd.DataFrame], after: dict[str, pd.DataFrame], queue: pd.DataFrame,
                     counts_before: pd.DataFrame, counts_after: pd.DataFrame) -> list[str]:
    old_alias, new_alias = alias_frame(before), alias_frame(after)
    # before the revision "unverified_no_mb_dates" meant "MB birth or death missing"; it now means "no MB year at all"
    old_alias["alias_check"] = old_alias["alias_check"].replace({"unverified_no_mb_dates": "old_unverified_incomplete"})
    lines = [
        "## 0B. 第一次修订（你确认 1d 之后）：改了什么，数字怎么变",
        "",
        "改动只有两处，其余规则不变：",
        "",
        "1. alias 的核实改为\"实际比对过且一致\"才算 verified：来源有年份、MB 至少有一个年份、所有能比对的年份都不冲突。"
        "GiantMIDI 比生年和卒年，每一对相差不超过 10 年算一致（第二次修订已收紧为不超过 1 年，见 0A）；"
        "IMSLP 要求该作曲家每一个 src_year_first 都落在 [MB 生年 + 5, MB 卒年 + 10] 之间，MB 缺哪一端就不看那一端。"
        "来源没有年份或 MB 没有年份，都算无法比对，保持 alias_unverified。",
        "2. 复核队列新增 suggested_roles 列，只给 MAESTRO 的 27 个 \" / \" 字符串，依据写在 note 列；只作建议，没有应用，decision 仍为空。",
        "",
        "\"修订前\" = archive/out_stage1d/ 里备份的 1d 结果，\"修订后\" = archive/out_stage1d_r2/（第一次修订完成时的备份，第二次修订之前）。",
        "",
        "### 0B.1 alias 命中：verified 与 unverified 的数量",
        "",
    ]
    rows = []
    for source in ("IMSLP", "GiantMIDI"):
        o, w = old_alias[old_alias["source"] == source], new_alias[new_alias["source"] == source]
        o_ver = o[~o["method"].str.contains("_unverified")]
        w_ver = w[~w["method"].str.contains("_unverified")]
        rows.append([source, len(o), f"{len(o_ver)} 个 / {n(o_ver):,} 行", f"{len(o) - len(o_ver)} 个 / {n(o) - n(o_ver):,} 行",
                     f"{len(w_ver)} 个 / {n(w_ver):,} 行", f"{len(w) - len(w_ver)} 个 / {n(w) - n(w_ver):,} 行"])
    lines += md_table(["来源", "alias 命中 key", "修订前 verified", "修订前 unverified", "修订后 verified", "修订后 unverified"], rows)
    lines += ["", "按 alias_check 细分（key 数）：", ""]
    checks = list(dict.fromkeys(list(old_alias["alias_check"]) + list(new_alias["alias_check"])))
    lines += md_table(["alias_check", "IMSLP 修订前", "IMSLP 修订后", "GiantMIDI 修订前", "GiantMIDI 修订后"],
                      [[ALIAS_CHECK_LABELS.get(c, c),
                        int(((old_alias["source"] == "IMSLP") & (old_alias["alias_check"] == c)).sum()),
                        int(((new_alias["source"] == "IMSLP") & (new_alias["alias_check"] == c)).sum()),
                        int(((old_alias["source"] == "GiantMIDI") & (old_alias["alias_check"] == c)).sum()),
                        int(((new_alias["source"] == "GiantMIDI") & (new_alias["alias_check"] == c)).sum())] for c in checks])
    merged = old_alias.merge(new_alias, on=["source", "source_key"], suffixes=("_old", "_new"))
    merged["ver_old"] = ~merged["method_old"].str.contains("_unverified")
    merged["ver_new"] = ~merged["method_new"].str.contains("_unverified")
    flips = merged[merged["ver_old"] != merged["ver_new"]].copy()
    flips["n"] = flips["n_rows_new"].astype(int)
    transitions = Counter(zip(flips["source"], flips["alias_check_old"], flips["alias_check_new"]))
    lines += ["", f"### 0B.2 核实状态发生变化的 alias：{len(flips)} 个（verified → unverified {int((flips['ver_old'] & ~flips['ver_new']).sum())} 个，"
              f"unverified → verified {int((~flips['ver_old'] & flips['ver_new']).sum())} 个）", ""]
    lines += md_table(["来源", "修订前 → 修订后", "个数"],
                      [[s, f"{ALIAS_CHECK_LABELS.get(a, a)} → {ALIAS_CHECK_LABELS.get(b, b)}", k] for (s, a, b), k in sorted(transitions.items())])
    lines += ["", "逐个列出（按行数降序）：", ""]
    lines += md_table(["来源", "source_key", "n_rows", "mb_name", "MB 生卒", "来源年份", "修订前", "修订后"],
                      [[r.source, r.source_key, r.n_rows_new, r.mb_name_new, dates(r.mb_birth_year_new, r.mb_death_year_new),
                        (dates(r.src_birth_new, r.src_death_new) if r.source == "GiantMIDI" else dates(r.src_year_first_min_new, r.src_year_first_max_new)),
                        r.method_old, r.method_new] for r in flips.sort_values("n", ascending=False).itertuples()])
    g = new_alias[(new_alias["source"] == "GiantMIDI") & (new_alias["alias_check"] == "verified")]
    strict = 0
    for r in g.itertuples():
        diffs = [abs(int(s) - int(m)) for s, m in ((r.src_birth, r.mb_birth_year), (r.src_death, r.mb_death_year)) if s and m]
        strict += all(d <= 1 for d in diffs)
    lines += ["", f"参考：GiantMIDI 修订后 verified 的 {len(g)} 个里，所有可比年份都相差不超过 1 年的有 {strict} 个；"
              f"如果把 GiantMIDI 的\"一致\"收紧到 1 年以内，verified 会从 {len(g)} 个降到 {strict} 个。第二次修订已按你的决定收紧到 1 年。", ""]
    imslp_conflict = new_alias[(new_alias["source"] == "IMSLP") & (new_alias["alias_check"] == "unverified_conflict")]
    if len(imslp_conflict):
        lines += ["IMSLP 修订后\"比对后不一致\"的 alias（年份范围对照允许区间）：", ""]
        lines += md_table(["source_key", "n_rows", "IMSLP 年份范围", "MB 生卒", "允许区间", "mb_name"],
                          [[r.source_key, r.n_rows, dates(r.src_year_first_min, r.src_year_first_max), dates(r.mb_birth_year, r.mb_death_year),
                            f"{int(r.mb_birth_year) + 5 if r.mb_birth_year else '无下限'} 到 {int(r.mb_death_year) + 10 if r.mb_death_year else '无上限'}", r.mb_name]
                           for r in imslp_conflict.itertuples()])
        lines.append("")

    lines += ["### 0B.3 覆盖率变化（行加权）", ""]
    rows = []
    for source in SOURCES:
        o, w = coverage_stats(before[source], True), coverage_stats(after[source], True)
        total = w["eligible"][1]
        rows.append([source, pct(o["high"][1], total), pct(w["high"][1], total), pct(o["unverified"][1], total), pct(w["unverified"][1], total),
                     pct(w["hit"][1], total)])
    lines += md_table(["来源", "高置信度 修订前", "高置信度 修订后", "alias_unverified 修订前", "alias_unverified 修订后", "合计（高加低，不变）"], rows)

    lines += ["", "### 0B.4 复核队列变化（进队列的 key 数，n_rows >= 10 加例外）", ""]
    cb = counts_before.assign(k=counts_before["keys_in_queue"].astype(int)).groupby("category")["k"].sum()
    ca = counts_after.assign(k=counts_after["keys_in_queue"].astype(int)).groupby("category")["k"].sum()
    lines += md_table(["category", "修订前", "修订后"], [[c, int(cb.get(c, 0)), int(ca.get(c, 0))] for c in CATEGORY_ORDER])
    lines += ["", f"合计：修订前 {int(cb.sum())} 个 key，修订后 {int(ca.sum())} 个 key。", ""]

    comp = queue[(queue["category"] == "maestro_composite") & (queue["candidate_no"] == "1")]
    has = comp[comp["suggested_roles"] != ""]
    conflict = comp[comp["note"].str.startswith("不同标题")]
    lines += [f"### 0B.5 MAESTRO 27 个 \" / \" 字符串的 suggested_roles：有建议 {len(has)} 个，不同标题互相矛盾 {len(conflict)} 个，无法判断 {len(comp) - len(has) - len(conflict)} 个",
              "",
              "规则：标题里的编号归谁（S.、R. 属于 Liszt，BV 属于 Busoni，这两人的目录收了他们自己做的改编，所以出现就说明这一版是他们做的；"
              "BWV、K.、D. 等属于原作者的目录，出现就说明素材是那个人的；Op. 无法判断归属，不用）；人名在标题里的位置（by / after / from / on / 's 表示素材来源，"
              "\"X edition\" 表示 X 做的版本）；有 Variations / Fantasia / Paraphrase / super 类词时，按基于别人主题的新作品处理，建议 composer_main 是做这一版的人、arranger 空，"
              "主题来源写进 note；否则按改编处理（原作者是 composer_main，另一个是 arranger）。方向判断不出来的留空。",
              "",
              "你提供的两个已知反例，规则给出的建议与你的结论一致：Franz Liszt / Camille Saint-Saëns → composer_main=Camille Saint-Saëns, arranger=Franz Liszt；"
              "Johann Christian Fischer / Wolfgang Amadeus Mozart → composer_main=Wolfgang Amadeus Mozart, arranger 空。",
              ""]
    lines += md_table(["canonical_composer", "行数", "suggested_roles", "note（依据）"],
                      [[r.source_key, r.n_rows, r.suggested_roles or "（空）", r.note] for r in comp.sort_values("source_key").itertuples()])
    return lines + [""]


def section_revision2(before: dict[str, pd.DataFrame], after: dict[str, pd.DataFrame], log: pd.DataFrame,
                      roles: pd.DataFrame, counts_before: pd.DataFrame, counts_after: pd.DataFrame) -> list[str]:
    lines = [
        "## 0A. 第二次修订（最新）：改了什么，数字怎么变",
        "",
        "改动：",
        "",
        "1. alias 核实里，GiantMIDI 的\"一致\"收紧为每一对可比的生年、卒年相差不超过 1 年。年份冲突标记（_year_conflict）仍然是相差超过 10 年，两条规则用途不同，没有合并。IMSLP 的核实规则不变。",
        "2. set_roles 支持按行指定：overrides 新增可选列 canonical_title（在 note 之前）。填了 canonical_title 的 set_roles 只作用于该字符串下标题完全相同的行，"
        "并优先于同一字符串的整体 set_roles；没填的照旧作用于整个字符串。日志新增 rows_matched 列，按行规则命中 0 行记为 not_applied。",
        "3. 按你的一次性授权，overrides/composer_overrides.csv 加了 canonical_title 列，写入 27 条 set_roles：你给的 25 条整体规则，加 Johann Sebastian Bach / Franz Liszt 的 2 条按行规则。"
        "Sergei Rachmaninoff / György Cziffra 当时按你的要求暂不写。写入前的文件备份在 archive/out_stage1d_r2/composer_overrides.csv。之后脚本仍然只读这个文件。",
        "4. 补充（第二次授权写入）：你看过标题后，追加了 Sergei Rachmaninoff / György Cziffra 一行，composer_main = Nikolai Rimsky-Korsakov，arranger = György Cziffra。"
        "composer_main 不是字符串里的人名，规则本来就允许（照常去 MB 匹配），日志里标 composer_not_in_string。追加前的文件备份在 archive/out_stage1d_r3/composer_overrides.csv。"
        "下面的数字是第二次修订加这次补充的合计效果（修订前仍是 archive/out_stage1d_r2/）。",
        "",
        "\"修订前\" = archive/out_stage1d_r2/（第一次修订后的结果），\"修订后\" = out/stage1_composer/。",
        "",
        "### 0A.1 alias verified 数量的变化",
        "",
    ]
    old_alias, new_alias = alias_frame(before), alias_frame(after)
    rows = []
    for source in ("IMSLP", "GiantMIDI"):
        o, w = old_alias[old_alias["source"] == source], new_alias[new_alias["source"] == source]
        o_ver, w_ver = o[o["alias_check"] == "verified"], w[w["alias_check"] == "verified"]
        rows.append([source, len(w), f"{len(o_ver)} 个 / {n(o_ver):,} 行", f"{len(w_ver)} 个 / {n(w_ver):,} 行",
                     f"{len(o) - len(o_ver)} 个", f"{len(w) - len(w_ver)} 个"])
    lines += md_table(["来源", "alias 命中 key", "修订前 verified", "修订后 verified", "修订前 unverified", "修订后 unverified"], rows)
    merged = old_alias.merge(new_alias, on=["source", "source_key"], suffixes=("_old", "_new"))
    flips = merged[merged["alias_check_old"] != merged["alias_check_new"]]
    lines += ["", f"alias_check 发生变化的 key：{len(flips)} 个。", ""]
    if len(flips):
        lines += md_table(["来源", "source_key", "n_rows", "mb_name", "来源生卒", "MB 生卒", "修订前", "修订后"],
                          [[r.source, r.source_key, r.n_rows_new, r.mb_name_new, dates(r.src_birth_new, r.src_death_new),
                            dates(r.mb_birth_year_new, r.mb_death_year_new), r.alias_check_old, r.alias_check_new] for r in flips.itertuples()])
        lines.append("")

    status = Counter(log["status"])
    set_roles = log[log["decision"].str.casefold() == "set_roles"]
    lines += [
        "### 0A.2 overrides 应用情况",
        "",
        f"读到 {len(log)} 条记录：应用 {status.get('applied', 0)} 条，未应用（not_applied）{status.get('not_applied', 0)} 条。"
        f"set_roles 一共命中 {pd.to_numeric(set_roles['rows_matched'], errors='coerce').fillna(0).astype(int).sum()} 行 MAESTRO 数据。",
        "",
    ]
    not_applied = log[log["status"] == "not_applied"]
    if len(not_applied):
        lines += ["not_applied 的原因：", ""]
        lines += md_table(["原因", "条数"], [[reason, k] for reason, k in Counter(not_applied["reason"]).most_common()])
        lines.append("")
    else:
        lines += ["日志里没有 not_applied 的记录，所以没有需要说明的原因。", ""]
    lines += md_table(["行", "source_key", "canonical_title", "composer_main", "arranger", "note", "结果", "命中行数", "说明"],
                      [[r.row_no, r.source_key, r.canonical_title, r.composer_main, r.arranger, r.note, r.status, r.rows_matched, r.reason]
                       for r in log.itertuples()])

    o_m, w_m = before["MAESTRO"], after["MAESTRO"]
    o_cov, w_cov = coverage_stats(o_m, True), coverage_stats(w_m, True)
    gaps = w_m[w_m["mb_gid"] == ""]
    lines += [
        "",
        "### 0A.3 MAESTRO 覆盖率",
        "",
        f"- 修订前：{pct(o_cov['hit'][1], o_cov['eligible'][1])}（高置信度 {pct(o_cov['high'][1], o_cov['eligible'][1])}）。",
        f"- 修订后：{pct(w_cov['hit'][1], w_cov['eligible'][1])}（高置信度 {pct(w_cov['high'][1], w_cov['eligible'][1])}）。",
        f"- 缺的 {n(gaps)} 行，逐个说明：" if len(gaps) else "- 没有缺的行。",
        "",
    ]
    for r in gaps.itertuples():
        titles = roles[roles["canonical_composer"] == r.source_key]
        title_text = "；".join(f"《{t.canonical_title}》{t.n_rows} 行" for t in titles.itertuples()) if len(titles) else ""
        why = "你决定看过标题再定，这次没有写 set_roles" if r.source_key == "Sergei Rachmaninoff / György Cziffra" else f"unmatched_reason={r.unmatched_reason}"
        lines.append(f"  - `{r.source_key}`：{r.n_rows} 行，method={r.method}。标题：{title_text}。原因：{why}。")
    resolved = roles[roles["roles_source"] != "unresolved"].copy()
    resolved["k"] = resolved["n_rows"].astype(int)
    by_main = resolved.groupby("composer_main").agg(rows=("k", "sum"), strings=("canonical_composer", lambda s: "；".join(sorted(set(s))))).reset_index()
    w_idx = w_m.set_index("source_key")
    lines += ["", "set_roles 指定的 composer_main 在 MB 里的匹配（这些人名的匹配本来就有，这里列出来方便你核对）：", ""]
    lines += md_table(["composer_main", "由 set_roles 得到的行数", "来自的字符串", "mb_name", "MB 生卒", "method", "composer 作品数"],
                      [[r.composer_main, r.rows, r.strings,
                        w_idx.loc[r.composer_main, "mb_name"] if r.composer_main in w_idx.index else "",
                        dates(w_idx.loc[r.composer_main, "mb_birth_year"], w_idx.loc[r.composer_main, "mb_death_year"]) if r.composer_main in w_idx.index else "",
                        w_idx.loc[r.composer_main, "method"] if r.composer_main in w_idx.index else "（不在 map 里）",
                        w_idx.loc[r.composer_main, "n_composer_works"] if r.composer_main in w_idx.index else ""]
                       for r in by_main.sort_values("rows", ascending=False).itertuples()])

    cb = counts_before.assign(k=counts_before["keys_in_queue"].astype(int)).groupby("category")["k"].sum()
    ca = counts_after.assign(k=counts_after["keys_in_queue"].astype(int)).groupby("category")["k"].sum()
    lines += ["", "### 0A.4 复核队列变化（进队列的 key 数）", ""]
    lines += md_table(["category", "修订前", "修订后"], [[c, int(cb.get(c, 0)), int(ca.get(c, 0))] for c in CATEGORY_ORDER])
    lines += ["", f"合计：修订前 {int(cb.sum())} 个 key，修订后 {int(ca.sum())} 个 key。", ""]
    return lines


def section_rules(new_maps: dict[str, pd.DataFrame]) -> list[str]:
    no_dates = pd.concat([new_maps[s].assign(source=s) for s in SOURCES], ignore_index=True)
    no_dates = no_dates[
        (no_dates["mb_gid"] != "")
        & no_dates["match_step"].isin(["sort_name", "name", "alias"])
        & (no_dates["mb_birth_year"] == "")
        & (no_dates["mb_death_year"] == "")
    ]
    by_step = "，".join(f"{step} {len(g)} 个（{n(g):,} 行）" for step, g in no_dates.groupby("match_step"))
    return [
        "## 1. 本轮规则，以及我在你的规则之外做的解释",
        "",
        "规则（全部在 stage1_composer_alignment.py 里，参数在文件开头）：",
        "",
        "- **平手规则**（取代\"选作品数最多\"）：某一步匹配出多个候选时，若所有候选的 MB 生卒年完全相同，视为同一人的重复条目，"
        "按\"composer 作品数多者优先，再 mb_artist_id 小者\"确定性选择，method 保持 *_ambiguous，其余候选的 gid 写进 alt_mb_gids；"
        "否则 method = ambiguous_unresolved，mb_ 列留空，全部候选的 gid 写进 alt_mb_gids，并进复核队列。",
        "- **Johann Strauss 例外**（MAESTRO）：保持 1c 的选择（作品数最多的 1825-1899），脚本断言这个人的生卒年必须是 1825-1899，否则停止运行；同时进复核队列（ambiguous_picked）。",
        "- **alias 降级**（只对 IMSLP 和 GiantMIDI）：alias 命中默认是 alias_unverified，confidence = low，usable_for_corpus = no，mb_ 列保留；"
        "只有来源和 MB 的年份实际比对过且一致时才保持 alias（修订后的定义见第 0 节）。MAESTRO 的 alias 不变。",
        "- **年份冲突只标记**：非 URL 匹配（sort_name、name、alias 及其 *_ambiguous）才检查，imslp_url 和 imslp_url_ambiguous 不受影响。"
        "GiantMIDI：来源与 MB 的生年、卒年都相差超过 10 年；IMSLP：src_year_first < mb_birth_year + 5 的行占该作曲家有年份行的 30% 以上。"
        "命中的 method 加后缀 _year_conflict。",
        "- **confidence 与 usable_for_corpus**：high = 正常命中；low = alias_unverified 或 *_year_conflict；manual = overrides 决定；没有 mb_gid 的为空。"
        "usable_for_corpus = no 的只有 alias_unverified 和没有 mb_gid 的；year_conflict 只标记不拒绝，所以仍是 yes。",
        "- **overrides**：每次运行读取 overrides/composer_overrides.csv（只读，脚本从不写它），优先于所有自动规则。"
        "每条记录的处理结果写在 out/stage1_composer/composer_overrides_log.csv。地图里新增 auto_method、auto_mb_gid 两列保存自动规则的原结果，override_decision、override_note 记录人工决定。",
        "- **MAESTRO 的 \" / \"**：不再默认第一项是原作曲家。没有 set_roles 的组合字符串，method = roles_unresolved，这些行暂时没有作曲家；"
        "两边的人名仍分别在 MB 里匹配（见 maestro_composite_review.csv）。",
        "- **mb_name_latin**：en 主别名 → mb_name（若已是拉丁字母）→ 其他 locale 的拉丁别名（主别名优先）→ sort_name 翻转。来源记在 mb_name_latin_source。",
        "",
        "**实现时的解释（你已确认，2 和 3 按你的决定改了规则）：**",
        "",
        "1. 候选生卒年**都为空**时，按\"不同的人\"处理（ambiguous_unresolved），清单在第 7 节。已确认。",
        "2. 和 3. alias 的核实改为\"实际比对过且一致\"，见第 0 节。年份冲突的\"相差 10 年以上\"按 > 10 实现。",
        f"4. 复核队列\"只收 n_rows >= 10\"与你点名的例子冲突（Albero, Sebastián 只有 1 行、Rouget de Lisle 7 行）。我让三类不受行数限制："
        "候选作品数 >= 10 的 name_mismatch_candidate（共 11 个）、MAESTRO 的 27 个组合字符串、Johann Strauss。其余类别按 >= 10 筛。已确认。",
        "5. 一个 key 可能同时属于多个类别（例如 alias_unverified 又有年份冲突）。队列里每个 key 只出现在一个主类别下，按"
        " ambiguous_unresolved > year_conflict > alias_unverified > ambiguous_picked > no_dates_name_match > name_mismatch_candidate > artist_without_works 的优先级取，其余写在 other_flags 列。",
        "6. no_dates_name_match = 非 URL 匹配（sort_name、name、alias）命中、且 MB 生卒年都为空。比 1c 的口径（只算 name、alias、*_ambiguous）多算了 sort_name，因为 sort_name 也是名字匹配。"
        f"按匹配步骤（三个来源合计）：{by_step}。其中 alias 的这些都已经是 alias_unverified，在队列里归到 alias_unverified 类别下；"
        "已确认保持现状。",
        "7. MAESTRO 组合字符串在队列里的类别名叫 maestro_composite（你的类别清单里没有对应项，这是我加的）。",
        "8. 队列文件是普通表格，没有在文件顶部插入汇总行（插入非表格行会让 Excel 和 pandas 读错列），各类别总数在本文第 4 节，"
        "也写在 out/stage1_composer/composer_review_queue_counts.csv。",
        "",
    ]


def coverage_stats(frame: pd.DataFrame, new: bool) -> dict[str, tuple[int, int]]:
    eligible = frame[frame["method"] != EXCLUDED]
    hit = eligible[eligible["mb_gid"] != ""]
    stats = {"eligible": (len(eligible), n(eligible)), "hit": (len(hit), n(hit))}
    if new:
        high = hit[hit["confidence"].isin(["high", "manual"])]
        unverified = hit[hit["method"].str.contains("_unverified")]
        conflict_only = hit[hit["method"].str.endswith("_year_conflict") & ~hit["method"].str.contains("_unverified")]
        stats.update(high=(len(high), n(high)), unverified=(len(unverified), n(unverified)), conflict=(len(conflict_only), n(conflict_only)))
    return stats


def section_coverage(old_maps: dict[str, pd.DataFrame], new_maps: dict[str, pd.DataFrame]) -> list[str]:
    rows = []
    for source in SOURCES:
        old, new = coverage_stats(old_maps[source], False), coverage_stats(new_maps[source], True)
        total = new["eligible"][1]
        rows.append([
            source,
            f"{old['hit'][0]:,} 个；{pct(old['hit'][1], old['eligible'][1])}",
            f"{new['high'][0]:,} 个；{pct(new['high'][1], total)}",
            f"{new['unverified'][0]:,} 个；{pct(new['unverified'][1], total)}",
            f"{new['conflict'][0]:,} 个；{pct(new['conflict'][1], total)}",
            f"{new['hit'][0]:,} 个；{pct(new['hit'][1], total)}",
        ])
    maestro = new_maps["MAESTRO"]
    roles_unresolved = maestro[maestro["method"] == "roles_unresolved"]
    return [
        "## 2. 覆盖率（行加权，排除项不计入分母）",
        "",
        *md_table(["来源", "重跑前 1c（有 mb_gid）", "1d 高置信度", "1d 低：alias_unverified", "1d 低：只有 year_conflict", "1d 合计（高加低）"], rows),
        "",
        "说明：",
        "- 1c 没有置信度区分，\"重跑前\"一列就是 1c 的全部命中。",
        f"- MAESTRO 下降是因为 {len(roles_unresolved)} 个含 \" / \" 的字符串（{n(roles_unresolved)} 行）在你用 set_roles 指定之前没有作曲家（roles_unresolved）。"
        "这些字符串两边的人名在 MB 里都已分别匹配，见第 10 节。",
        "- IMSLP 和 GiantMIDI 下降主要来自新平手规则：候选不是同一人的 ambiguous 不再自动选，见第 6、7 节。",
        "",
    ]


def section_methods(old_maps: dict[str, pd.DataFrame], new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 3. method 数量（key 数）", ""]
    for source in SOURCES:
        old, new = Counter(old_maps[source]["method"]), Counter(new_maps[source]["method"])
        methods = sorted(set(old) | set(new))
        lines += [f"### {source}", ""]
        lines += md_table(["method", "1c", "1d"], [[m, old.get(m, 0), new.get(m, 0)] for m in methods])
        lines.append("")
    return lines


def section_queue(queue: pd.DataFrame, counts: pd.DataFrame) -> list[str]:
    counts = counts.copy()
    for column in ("keys_all", "rows_all", "keys_in_queue", "rows_in_queue"):
        counts[column] = counts[column].astype(int)
    rows = []
    for category in CATEGORY_ORDER:
        sub = counts[counts["category"] == category]
        if not len(sub):
            continue
        detail = "；".join(f"{r.source} {r.keys_in_queue}/{r.keys_all}" for r in sub.itertuples())
        rows.append([category, f"{sub['keys_in_queue'].sum():,}", f"{sub['rows_in_queue'].sum():,}",
                     f"{sub['keys_all'].sum():,}", f"{sub['rows_all'].sum():,}", detail])
    queue_keys = queue.drop_duplicates(["source", "source_key"])
    multi = queue_keys[queue_keys["other_flags"] != ""]
    return [
        "## 4. 复核队列（out/stage1_composer/composer_review_queue.csv）",
        "",
        f"队列共 {len(queue_keys):,} 个 key、{len(queue):,} 行（一个候选一行，同一个 key 的候选排在一起，按 n_rows 降序）。"
        f"其中 {len(multi)} 个 key 同时有其他标记（other_flags 列）。",
        "",
        *md_table(["category", "进队列 key", "进队列行数（来源行）", "全部 key（不限行数）", "全部来源行数", "各来源 进队列/全部 key"], rows),
        "",
        "怎么用：队列文件每次运行都会被覆盖，**不要直接在队列文件里填决定**。请把决定写进 overrides/composer_overrides.csv（列：source、source_key、decision、mb_gid、composer_main、arranger、note），"
        "队列里的 chosen_mb_gid 对应 overrides 的 mb_gid。decision 的含义：",
        "",
        "- accept：接受自动结果。建议同时填 mb_gid，若下次运行自动结果变了，这条不会被应用，会在日志里说明。",
        "- reject：拒绝，mb_ 列清空。",
        "- use_gid：指定 MB artist，mb_gid 必填，必须在 MB 里存在。",
        "- set_roles：只用于 MAESTRO 含 \" / \" 的字符串，source_key 填整个字符串，composer_main 必填，arranger 可空。",
        "",
        "文件请用 Excel 另存为\"CSV UTF-8（逗号分隔）\"，否则带音符的名字会乱码，脚本会停下来提示。",
        "",
    ]


def section_overrides(log: pd.DataFrame, test_log: pd.DataFrame | None) -> list[str]:
    status = Counter(log["status"]) if len(log) else Counter()
    exists = OVERRIDES_PATH.exists()
    lines = [
        "## 5. overrides 应用情况",
        "",
        f"- 文件：overrides/composer_overrides.csv，{'存在' if exists else '不存在'}。1d 时由我新建（只有表头）；第二次修订时按你的授权写入了 MAESTRO 的 set_roles，见第 0A 节。",
        f"- 本次运行：读到 {len(log)} 条记录，应用 {status.get('applied', 0)} 条，未应用 {status.get('not_applied', 0)} 条（明细：out/stage1_composer/composer_overrides_log.csv）。",
        "",
    ]
    if test_log is not None:
        test_status = Counter(test_log["status"])
        lines += [
            f"机制测试（证据文件：out/stage1_composer/stage1d_overrides_test_input.csv 和 out/stage1_composer/stage1d_overrides_test_log.csv）：用 15 条测试记录跑了一次完整的阶段 1，输出写在临时目录，没有碰 out/stage1_composer/ 的正式结果。"
            f"应用 {test_status.get('applied', 0)} 条，拒绝 {test_status.get('not_applied', 0)} 条，与预期一致：",
            "",
            *md_table(["行", "source", "source_key", "decision", "结果", "原因"],
                      [[r.row_no, r.source, r.source_key, r.decision, r.status, r.reason] for r in test_log.itertuples()]),
            "",
            "测试文件里第 9 行和第 13 行用了同一个 key，被\"重复记录\"规则一起拦下，所以\"gid 不存在\"和\"set_roles 用在非 MAESTRO\"两种情况另外直接调用函数测过：分别得到\"MB 里找不到 gid\"和\"set_roles 只用于 MAESTRO 里含 ' / ' 的字符串\"，都没有应用。",
            "",
        ]
    return lines


def change_reason(source: str, key: str, old: pd.Series | None, new: pd.Series | None, ctx: dict) -> str:
    if old is None:
        if new["method"] == "roles_unresolved":
            return "新 key：MAESTRO 含 ' / ' 的字符串，不再默认第一项是原作曲家，待 set_roles"
        if source == "MAESTRO" and key in ctx["set_roles_mains"]:
            return "新 key：set_roles 把含 ' / ' 字符串的行指定给这个人作为 composer_main（" + "；".join(ctx["set_roles_mains"][key]) + "）"
        return "未解释：新 key"
    if new is None:
        if source == "MAESTRO" and key in ctx["first_only"]:
            strings = ctx["first_only"][key]
            if any(s in ctx["unresolved_strings"] for s in strings):
                return ("该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现（" + "；".join(strings)
                        + "）。不再默认第一项是原作曲家，这些行现归入 roles_unresolved 的字符串 key，待 set_roles")
            mains = "；".join(f"{s} → composer_main = {ctx['string_mains'].get(s, '')}" for s in strings)
            return ("该作曲家在 MAESTRO 里只作为含 ' / ' 字符串的第一项出现；你用 set_roles 把这些行的 composer_main 指定为别人（"
                    + mains + "），所以这个 key 不再有行")
        return "未解释：key 消失"
    old_hit, new_hit = old["mb_gid"] != "", new["mb_gid"] != ""
    method = new["method"]
    if method.startswith("override_"):
        return f"overrides：{new['override_decision']}"
    if old_hit and not new_hit:
        if method == "ambiguous_unresolved":
            cands = ctx["ambiguous"].get((source, key), [])
            date_set = sorted({dates(b, d) for b, d in cands})
            if date_set == ["-"]:
                return f"新平手规则：{len(cands)} 个候选生卒年都为空，无法判断是否同一人，留空待人工"
            return f"新平手规则：{len(cands)} 个候选不是同一人（生卒年 {' / '.join(date_set)}），留空待人工"
        return "未解释：丢失命中"
    if old_hit and new_hit and old["mb_gid"] != new["mb_gid"]:
        if new["resolution"] == "picked_duplicate":
            return ("同一人的重复条目（候选生卒年都是 " + dates(new["mb_birth_year"], new["mb_death_year"])
                    + "）。1c 选作品数最多者、平手时取数据库返回顺序；1d 改为作品数多者、再 mb_artist_id 小者")
        return "未解释：mb_gid 变化"
    if old_hit and new_hit:
        parts = []
        if "_unverified" in method:
            parts.append("alias 降级：" + ALIAS_CHECK_LABELS.get(new["alias_check"], new["alias_check"]))
        if method.endswith("_year_conflict"):
            if source == "GiantMIDI":
                parts.append(f"年份冲突：GiantMIDI {dates(new['src_birth'], new['src_death'])} vs MB {dates(new['mb_birth_year'], new['mb_death_year'])}")
            else:
                parts.append(f"年份冲突：IMSLP 年份早于 MB 生年+5 的占 {float(new['src_share_before_birth_plus_5']):.0%}（MB 生年 {year(new['mb_birth_year'])}）")
        return "；".join(parts) if parts else "未解释：method 变化"
    if not old_hit and new_hit:
        return f"新增命中（method={method}）"
    return "未命中，method 变化：" + f"{old['method']} → {method}"


def build_changes(old_maps, new_maps, ctx) -> pd.DataFrame:
    rows = []
    for source, filename in SOURCES.items():
        old = old_maps[source].set_index("source_key")
        new = new_maps[source].set_index("source_key")
        for key in sorted(set(old.index) | set(new.index)):
            o = old.loc[key] if key in old.index else None
            w = new.loc[key] if key in new.index else None
            old_method, new_method = ("" if o is None else o["method"]), ("" if w is None else w["method"])
            old_gid, new_gid = ("" if o is None else o["mb_gid"]), ("" if w is None else w["mb_gid"])
            if old_method == new_method and old_gid == new_gid:
                continue
            rows.append({
                "source_file": filename, "source": source, "source_key": key,
                "n_rows": int((w if w is not None else o)["n_rows"]),
                "old_method": old_method, "new_method": new_method, "old_mb_gid": old_gid, "new_mb_gid": new_gid,
                "change_reason": change_reason(source, key, o, w, ctx),
            })
    return pd.DataFrame(rows, columns=["source_file", "source", "source_key", "n_rows", "old_method", "new_method",
                                       "old_mb_gid", "new_mb_gid", "change_reason"])


def section_changes(changes: pd.DataFrame, new_maps: dict[str, pd.DataFrame]) -> list[str]:
    old_hit, new_hit = changes["old_mb_gid"] != "", changes["new_mb_gid"] != ""
    lost = changes[old_hit & ~new_hit]
    gained = changes[~old_hit & new_hit]
    gid_changed = changes[old_hit & new_hit & (changes["old_mb_gid"] != changes["new_mb_gid"])]
    method_only = changes[old_hit & new_hit & (changes["old_mb_gid"] == changes["new_mb_gid"])]
    other = changes[~old_hit & ~new_hit]
    unexplained = changes[changes["change_reason"].str.startswith("未解释")]
    summary = []
    for source in SOURCES:
        s = changes["source"] == source
        summary.append([
            source,
            f"{(s & ~old_hit & new_hit).sum()} 个 / {changes.loc[s & ~old_hit & new_hit, 'n_rows'].sum():,} 行",
            f"{(s & old_hit & ~new_hit).sum()} 个 / {changes.loc[s & old_hit & ~new_hit, 'n_rows'].sum():,} 行",
            f"{(s & old_hit & new_hit & (changes['old_mb_gid'] != changes['new_mb_gid'])).sum()}",
            f"{(s & old_hit & new_hit & (changes['old_mb_gid'] == changes['new_mb_gid'])).sum()}",
            f"{(s & ~old_hit & ~new_hit).sum()}",
        ])

    def reason_group(text: str) -> str:
        return text.split("：", 1)[0] if "：" in text else text.split("（", 1)[0]

    lines = [
        "## 6. 重跑前后变化清单（1c → 1d）",
        "",
        f"逐个 key 比较 archive/out_stage1c/ 的旧 map 和 out/stage1_composer/ 的新 map（只看 method 和 mb_gid）。有变化的 key 共 {len(changes):,} 个，全部写在 out/stage1_composer/composer_changes_1d.csv，"
        "格式同 1c，末尾多一列 change_reason（自动生成的原因）。",
        "",
        *md_table(["来源", "新增命中", "丢失命中", "mb_gid 变化", "method 变但 gid 不变", "仍未命中、method 变化（含新 key）"], summary),
        "",
        f"**没有自动解释的变化：{len(unexplained)} 个。**",
        "",
        f"### 6.1 丢失命中：{len(lost)} 个、{lost['n_rows'].sum():,} 行（预期内，原因如下，逐个见 6.1.1）",
        "",
        "丢失命中不是 0，原因全部来自本轮你定下的两条规则：候选不是同一人的 ambiguous 不再自动选；MAESTRO 不再默认第一项是原作曲家。",
        "",
    ]
    grouped = lost.assign(group=lost["change_reason"].map(reason_group)).groupby(["source", "group"])
    lines += md_table(["来源", "原因", "key 数", "行数"], [[s, g, len(sub), f"{sub['n_rows'].sum():,}"] for (s, g), sub in grouped])
    lines += ["", "#### 6.1.1 丢失命中逐个列出（按来源、行数降序）", ""]
    lost_sorted = lost.sort_values(["source", "n_rows", "source_key"], ascending=[True, False, True])
    lines += md_table(["来源", "source_key", "n_rows", "old_method", "new_method", "old_mb_gid", "原因"],
                      [[r.source, r.source_key, r.n_rows, r.old_method, r.new_method, r.old_mb_gid[:8], r.change_reason] for r in lost_sorted.itertuples()])
    lines += ["", f"### 6.2 mb_gid 发生变化：{len(gid_changed)} 个", ""]
    if len(gid_changed):
        lines += md_table(["来源", "source_key", "n_rows", "method", "old_mb_gid", "new_mb_gid", "原因"],
                          [[r.source, r.source_key, r.n_rows, r.new_method, r.old_mb_gid, r.new_mb_gid, r.change_reason] for r in gid_changed.itertuples()])
    else:
        lines.append("没有 mb_gid 变化。")
    lines += ["", f"### 6.3 method 变了但 mb_gid 没变：{len(method_only)} 个", ""]
    transitions = Counter(zip(method_only["source"], method_only["old_method"], method_only["new_method"]))
    lines += md_table(["来源", "old_method → new_method", "个数"], [[s, f"{a} → {b}", k] for (s, a, b), k in sorted(transitions.items())])
    lines += ["", "按行数降序前 30 个：", ""]
    lines += md_table(["来源", "source_key", "n_rows", "old_method", "new_method", "原因"],
                      [[r.source, r.source_key, r.n_rows, r.old_method, r.new_method, r.change_reason]
                       for r in method_only.sort_values("n_rows", ascending=False).head(30).itertuples()])
    lines += ["", f"### 6.4 仍未命中、method 有变化（含新出现的 key）：{len(other)} 个", ""]
    if len(other):
        lines += md_table(["来源", "source_key", "n_rows", "old_method", "new_method", "原因"],
                          [[r.source, r.source_key, r.n_rows, r.old_method or "（1c 无此 key）", r.new_method, r.change_reason]
                           for r in other.sort_values(["source", "n_rows"], ascending=[True, False]).itertuples()])
    risky = gained[gained["new_method"].map(lambda m: m in {"name", "alias"} or "_ambiguous" in m)]
    lines += ["", f"### 6.5 新增命中：{len(gained)} 个；其中 method 为 name、alias 或 *_ambiguous 的 {len(risky)} 个", ""]
    if len(risky):
        lines += md_table(["来源", "source_key", "n_rows", "method", "new_mb_gid"],
                          [[r.source, r.source_key, r.n_rows, r.new_method, r.new_mb_gid] for r in risky.head(30).itertuples()])
    if len(unexplained):
        lines += ["", "### 没有自动解释的变化（需要人工看）", ""]
        lines += md_table(["来源", "source_key", "old_method", "new_method", "原因"],
                          [[r.source, r.source_key, r.old_method, r.new_method, r.change_reason] for r in unexplained.itertuples()])
    return lines + [""]


def section_ties(ambiguous: pd.DataFrame, new_maps: dict[str, pd.DataFrame], old_maps: dict[str, pd.DataFrame]) -> list[str]:
    keys = ambiguous.drop_duplicates(["source", "source_key"])
    lines = ["## 7. 平手规则明细", ""]
    lines += md_table(["来源", "picked_duplicate（同一人重复条目）", "picked_exception", "unresolved"],
                      [[s, (g["resolution"] == "picked_duplicate").sum(), (g["resolution"] == "picked_exception").sum(), (g["resolution"] == "unresolved").sum()]
                       for s, g in keys.groupby("source")])
    picked = keys[keys["resolution"].isin(["picked_duplicate", "picked_exception"])]
    rows = []
    for r in picked.sort_values(["source", "source_key"]).itertuples():
        cands = ambiguous[(ambiguous["source"] == r.source) & (ambiguous["source_key"] == r.source_key)]
        chosen = cands[cands["is_current_pick"] == "是"].iloc[0]
        old = old_maps[r.source].set_index("source_key")
        old_gid = old.loc[r.source_key, "mb_gid"] if r.source_key in old.index else ""
        others = "；".join(f"{c.mb_name}（{dates(c.mb_birth_year, c.mb_death_year)}，作品 {c.n_composer_works}，id {c.mb_artist_id}）"
                          for c in cands[cands["is_current_pick"] != "是"].itertuples())
        rows.append([r.source, r.source_key, r.n_rows, r.resolution,
                     f"{chosen.mb_name}（{dates(chosen.mb_birth_year, chosen.mb_death_year)}，作品 {chosen.n_composer_works}，id {chosen.mb_artist_id}）",
                     others, "相同" if old_gid == chosen.mb_gid else ("1c 不在 map" if not old_gid else "不同")])
    lines += ["", f"### 7.1 自动选定的 {len(picked)} 个（全部列出）", ""]
    lines += md_table(["来源", "source_key", "n_rows", "resolution", "选中", "其余候选", "与 1c 的选择"], rows)
    unresolved = keys[keys["resolution"] == "unresolved"]
    empty_keys = []
    for r in unresolved.itertuples():
        cands = ambiguous[(ambiguous["source"] == r.source) & (ambiguous["source_key"] == r.source_key)]
        if (cands["mb_birth_year"] == "").all() and (cands["mb_death_year"] == "").all():
            empty_keys.append([r.source, r.source_key, r.n_rows, len(cands), "；".join(f"{c.mb_name}（作品 {c.n_composer_works}）" for c in cands.itertuples())])
    lines += ["", f"### 7.2 留空待人工（ambiguous_unresolved）：{len(unresolved)} 个；其中候选生卒年都为空的 {len(empty_keys)} 个（按我的解释算作不同的人，全部列出）", ""]
    lines += md_table(["来源", "source_key", "n_rows", "候选数", "候选"], empty_keys)
    lines += ["", "生卒年不同的 ambiguous_unresolved 按行数降序前 20 个（全部在 composer_ambiguous_review.csv；n_rows >= 10 的在复核队列里）：", ""]
    diff = unresolved[~unresolved.set_index(["source", "source_key"]).index.isin([(e[0], e[1]) for e in empty_keys])].copy()
    diff["n"] = diff["n_rows"].astype(int)
    rows = []
    for r in diff.sort_values("n", ascending=False).head(20).itertuples():
        cands = ambiguous[(ambiguous["source"] == r.source) & (ambiguous["source_key"] == r.source_key)]
        rows.append([r.source, r.source_key, r.n_rows, r.match_step,
                     "；".join(f"{c.mb_name}（{dates(c.mb_birth_year, c.mb_death_year)}，作品 {c.n_composer_works}）" for c in cands.itertuples())])
    lines += md_table(["来源", "source_key", "n_rows", "匹配步骤", "候选"], rows)
    return lines + [""]


def section_alias(new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 8. alias 降级明细（IMSLP、GiantMIDI）", ""]
    rows = []
    labels = {
        "verified": "保持 alias：来源和 MB 的年份实际比对过且一致",
        "unverified_no_mb_dates": "alias_unverified：MB 没有任何生卒年",
        "unverified_no_src_years": "alias_unverified：来源没有年份",
        "unverified_not_comparable": "alias_unverified：两边年份对不上同一项",
        "unverified_conflict": "alias_unverified：比对后不一致",
    }
    for source in ("IMSLP", "GiantMIDI"):
        frame = new_maps[source]
        for check, label in labels.items():
            sub = frame[frame["alias_check"] == check]
            rows.append([source, label, len(sub), f"{n(sub):,}"])
    lines += md_table(["来源", "情况", "key 数", "行数"], rows)
    lines += ["", "注意：alias_check（是否核实）和 method 后缀 _year_conflict（第 9 节的年份冲突标记）是两条独立的规则。"
              "年份冲突标记更宽松（GiantMIDI 要生卒都差 10 年以上；IMSLP 要 30% 以上的行早于 MB 生年 + 5），所以被标 _year_conflict 的 alias 一定是\"比对后不一致\"，反过来不一定。"]
    both = pd.concat([new_maps[s].assign(source=s) for s in ("IMSLP", "GiantMIDI")], ignore_index=True)
    unv = both[both["method"].str.contains("_unverified")].copy()
    unv["n"] = unv["n_rows"].astype(int)
    lines += ["", "alias_unverified 按行数降序前 15 个（Alexander, Robert → Salis 在其中）：", ""]
    lines += md_table(["来源", "source_key", "n_rows", "mb_name", "MB 生卒", "method", "alias_check"],
                      [[r.source, r.source_key, r.n_rows, r.mb_name, dates(r.mb_birth_year, r.mb_death_year), r.method, r.alias_check]
                       for r in unv.sort_values("n", ascending=False).head(15).itertuples()])
    return lines + [""]


def section_year_conflict(new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 9. 年份冲突标记（全部列出；只标记，没有拒绝）", ""]
    for source in ("GiantMIDI", "IMSLP"):
        frame = new_maps[source]
        sub = frame[frame["method"].str.endswith("_year_conflict")].copy()
        sub["n"] = sub["n_rows"].astype(int)
        sub = sub.sort_values("n", ascending=False)
        lines += [f"### {source}：{len(sub)} 个，{n(sub):,} 行", ""]
        if source == "GiantMIDI":
            lines += md_table(["source_key", "n_rows", "GiantMIDI 生卒", "MB 生卒", "mb_name", "method"],
                              [[r.source_key, r.n_rows, dates(r.src_birth, r.src_death), dates(r.mb_birth_year, r.mb_death_year), r.mb_name, r.method] for r in sub.itertuples()])
        else:
            lines += md_table(["source_key", "n_rows", "IMSLP 年份范围", "早于 MB 生年+5 的占比", "MB 生卒", "mb_name", "method"],
                              [[r.source_key, r.n_rows, dates(r.src_year_first_min, r.src_year_first_max), f"{float(r.src_share_before_birth_plus_5):.0%}",
                                dates(r.mb_birth_year, r.mb_death_year), r.mb_name, r.method] for r in sub.itertuples()])
        lines.append("")
    return lines


def section_maestro(composite: pd.DataFrame, review: pd.DataFrame) -> list[str]:
    status = Counter(composite["roles_status"])
    strauss = review[review["source_key"] == "Johann Strauss"]
    lines = [
        "## 10. MAESTRO",
        "",
        f"- 含 \" / \" 的字符串 {len(composite)} 个：整体 set_roles {status.get('override', 0)} 个，按行 set_roles {status.get('override_by_title', 0)} 个，"
        f"部分按行 {status.get('partial', 0)} 个，roles_unresolved {status.get('unresolved', 0)} 个。每个\"字符串加标题\"的最终角色在 out/stage1_composer/maestro_composite_roles.csv。",
    ]
    if len(strauss):
        s = strauss.iloc[0]
        lines.append(f"- Johann Strauss：只出现在 \"Johann Strauss / Alfred Grünfeld\" 里（{s['n_rows']} 行），你用 set_roles 指定 composer_main = Alfred Grünfeld。"
                     f"人名层面仍按例外匹配到 {s['mb_name']}（{dates(s['mb_birth_year'], s['mb_death_year'])}，method={s['method']}），只用于记录主题来源，不再作为这一行的作曲家；"
                     "它在复核队列里仍是 ambiguous_picked，可以 accept 或忽略。")
    myra = review[review["method"] == "unmatched"]
    for r in myra.itertuples():
        lines.append(f"- {r.source_key}：只作为第二项出现（{r.n_rows} 行），在 MB 里是 {r.unmatched_reason}（有同名 artist 但没有 composer 作品），"
                     "这不影响作曲家归属（若它是改编者，本来就不该有 composer 作品），只在 maestro_composite 的队列行里显示为 unmatched。")
    lines += ["", "27 个字符串的角色状态和两边人名在 MB 里的匹配（maestro_composite_review.csv）：", ""]
    lines += md_table(["canonical_composer", "行数", "角色状态", "composer_main", "arranger", "第一项 → MB", "第二项 → MB"],
                      [[r.canonical_composer, r.n_rows, r.roles_status, r.composer_main, r.arranger,
                        f"{r.first_mb_name}（{r.first_method}）", f"{r.second_mb_name}（{r.second_method}）"]
                       for r in composite.itertuples()])
    return lines + [""]


def section_latin(old_maps: dict[str, pd.DataFrame], new_maps: dict[str, pd.DataFrame], old_review: pd.DataFrame, new_review: pd.DataFrame) -> list[str]:
    lines = ["## 11. mb_name_latin", "", "已命中 key 的 mb_name_latin 来源：", ""]
    rows = []
    for source in SOURCES:
        hits = new_maps[source][new_maps[source]["mb_gid"] != ""]
        kinds = hits["mb_name_latin_source"].map(lambda s: s if s in {"alias:en", "mb_name", "sort_name_flipped"} else "其他 locale 别名")
        c = Counter(kinds)
        non_latin = hits[~hits["mb_name_latin"].map(is_latin_text)]
        old = old_maps[source].set_index("source_key")
        changed = sum(1 for r in hits.itertuples() if r.source_key in old.index and old.loc[r.source_key, "mb_gid"] == r.mb_gid
                      and old.loc[r.source_key, "mb_name_latin"] != r.mb_name_latin)
        rows.append([source, len(hits), c.get("alias:en", 0), c.get("mb_name", 0), c.get("其他 locale 别名", 0), c.get("sort_name_flipped", 0), changed, len(non_latin)])
    lines += md_table(["来源", "命中 key", "alias:en", "mb_name", "其他 locale 别名", "sort_name 翻转", "与 1c 相比 mb_name_latin 变了（同一 gid）", "仍不是拉丁字母"], rows)
    examples = ["Franz Liszt", "Niccolò Paganini", "Antonio Soler", "George Enescu", "Frédéric Chopin", "Pyotr Ilyich Tchaikovsky"]
    old_first = old_review.drop_duplicates("source_key").set_index("source_key")
    new_idx = new_review.set_index("source_key")
    lines += ["", "你点名的 4 个例子（另加 Chopin、Tchaikovsky 两个对照），MAESTRO：", ""]
    lines += md_table(["source_key", "mb_name", "1c 的 mb_name_latin", "1d 的 mb_name_latin", "1d 来源"],
                      [[k, new_idx.loc[k, "mb_name"] if k in new_idx.index else "",
                        old_first.loc[k, "mb_name_latin"] if k in old_first.index else "",
                        new_idx.loc[k, "mb_name_latin"] if k in new_idx.index else "",
                        new_idx.loc[k, "mb_name_latin_source"] if k in new_idx.index else ""] for k in examples])
    non_latin_rows = []
    for source in SOURCES:
        hits = new_maps[source][new_maps[source]["mb_gid"] != ""]
        for r in hits[~hits["mb_name_latin"].map(is_latin_text)].head(5).itertuples():
            non_latin_rows.append([source, r.source_key, r.mb_name, r.mb_name_latin, r.mb_name_latin_source])
    if non_latin_rows:
        lines += ["", "mb_name_latin 仍不是拉丁字母的例子（每个来源最多 5 个；MB 里没有任何拉丁写法时只能用 sort_name 翻转）：", ""]
        lines += md_table(["来源", "source_key", "mb_name", "mb_name_latin", "来源"], non_latin_rows)
    return lines + [""]


def section_years() -> list[str]:
    files = ["composer_map_imslp.csv", "composer_map_maestro.csv", "composer_map_giantmidi.csv", "composer_ambiguous_review.csv",
             "composer_validation.csv", "composer_unmatched_candidates.csv", "composer_artist_without_works_review.csv",
             "maestro_composer_review.csv", "composer_review_queue.csv"]
    rows = []
    for name in files:
        frame = read_out(OUT_DIR / name)
        cols = [c for c in frame.columns if c.endswith("_year") or c in {"src_birth", "src_death", "src_year_first_min", "src_year_first_max"}]
        bad = sum(int(frame[c].str.match(YEAR_LIKE).sum()) for c in cols)
        rows.append([name, len(frame), ", ".join(cols), bad])
    return ["## 12. 年份格式检查", "", "统计每个文件所有年份列里形如 \"1810.0\" 的值：", "",
            *md_table(["文件", "行数", "年份列", "含小数点的值"], rows), ""]


# ---------------------------------------------------------------- main
def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    old_maps = {s: read_out(BACKUP_DIR / f) for s, f in SOURCES.items()}
    new_maps = {s: read_out(OUT_DIR / f) for s, f in SOURCES.items()}
    ambiguous = read_out(OUT_DIR / "composer_ambiguous_review.csv")
    queue = read_out(OUT_DIR / "composer_review_queue.csv")
    queue_counts = read_out(OUT_DIR / "composer_review_queue_counts.csv")
    override_log = read_out(OUT_DIR / "composer_overrides_log.csv")
    test_log_path = OUT_DIR / "stage1d_overrides_test_log.csv"
    test_log = read_out(test_log_path) if test_log_path.exists() else None
    composite = read_out(OUT_DIR / "maestro_composite_review.csv")
    new_review = read_out(OUT_DIR / "maestro_composer_review.csv")
    old_review = read_out(BACKUP_DIR / "maestro_composer_review.csv")
    maestro_raw = pd.read_csv(RAW_DIR / "maestro-v3.0.0.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")

    plain = set(maestro_raw.loc[~maestro_raw["canonical_composer"].str.contains(" / ", regex=False), "canonical_composer"])
    first_only = defaultdict(list)
    for canonical in sorted(set(maestro_raw["canonical_composer"])):
        if " / " in canonical:
            first = canonical.split(" / ", 1)[0]
            if first not in plain:
                first_only[first].append(canonical)
    roles = read_out(OUT_DIR / "maestro_composite_roles.csv")
    set_roles_mains = defaultdict(set)
    string_mains = defaultdict(set)
    for r in roles[roles["roles_source"] != "unresolved"].itertuples():
        set_roles_mains[r.composer_main].add(r.canonical_composer)
        string_mains[r.canonical_composer].add(r.composer_main)
    ctx = {
        "set_roles_mains": {k: sorted(v) for k, v in set_roles_mains.items()},
        "string_mains": {k: "、".join(sorted(v)) for k, v in string_mains.items()},
        "unresolved_strings": set(roles.loc[roles["roles_source"] == "unresolved", "canonical_composer"]),
        "first_only": first_only,
        "ambiguous": {key: list(zip(g["mb_birth_year"], g["mb_death_year"])) for key, g in ambiguous.groupby(["source", "source_key"])},
    }
    changes = build_changes(old_maps, new_maps, ctx)
    changes.drop(columns=["source"]).to_csv(OUT_DIR / "composer_changes_1d.csv", index=False, encoding="utf-8-sig")

    lines = [
        "# 阶段 1d 摘要",
        "",
        f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1d_summary.py 自动生成。\"重跑前\"= archive/out_stage1c/ 里备份的 1c 结果，\"重跑后\"= out/stage1_composer/ 里的新结果。",
        "",
        "运行顺序：stage1_composer_alignment.py（阶段 1，按 1d 规则）→ stage1d_summary.py（本文件）。",
        "",
        "本轮新建的输出：composer_review_queue.csv、composer_review_queue_counts.csv、composer_overrides_log.csv、composer_changes_1d.csv、"
        "stage1d_overrides_test_input.csv、stage1d_overrides_test_log.csv、stage1d_summary.md。"
        "覆盖更新：composer_map_imslp/maestro/giantmidi.csv、composer_report.md、composer_ambiguous_review.csv、composer_validation.csv、"
        "composer_unmatched_candidates.csv、composer_artist_without_works_review.csv（现在由阶段 1 脚本生成）、maestro_composer_review.csv、maestro_composite_review.csv。",
        "",
    ]
    r2_maps = {s: read_out(BACKUP_R2_DIR / f) for s, f in SOURCES.items()}
    lines += section_revision2(r2_maps, new_maps, override_log, roles,
                               read_out(BACKUP_R2_DIR / "composer_review_queue_counts.csv"), queue_counts)
    # first revision: before = archive/out_stage1d (1d), after = archive/out_stage1d_r2 (state right after the first revision)
    before_maps = {s: read_out(BACKUP_1D_DIR / f) for s, f in SOURCES.items()}
    lines += section_revision(before_maps, r2_maps, read_out(BACKUP_R2_DIR / "composer_review_queue.csv"),
                              read_out(BACKUP_1D_DIR / "composer_review_queue_counts.csv"),
                              read_out(BACKUP_R2_DIR / "composer_review_queue_counts.csv"))
    lines += section_rules(new_maps)
    lines += section_coverage(old_maps, new_maps)
    lines += section_methods(old_maps, new_maps)
    lines += section_queue(queue, queue_counts)
    lines += section_overrides(override_log, test_log)
    lines += section_changes(changes, new_maps)
    lines += section_ties(ambiguous, new_maps, old_maps)
    lines += section_alias(new_maps)
    lines += section_year_conflict(new_maps)
    lines += section_maestro(composite, new_review)
    lines += section_latin(old_maps, new_maps, old_review, new_review)
    lines += section_years()
    (OUT_DIR / "stage1d_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    unexplained = changes["change_reason"].str.startswith("未解释").sum()
    print("wrote", OUT_DIR / "stage1d_summary.md", "lines:", len(lines), "| changes:", len(changes), "| unexplained:", unexplained)


if __name__ == "__main__":
    main()
