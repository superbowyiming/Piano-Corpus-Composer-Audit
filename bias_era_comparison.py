"""Purpose A: composers by birth-year period (50-year groups) in the four sources, on the accepted r3 maps.

Sources, maps and denominators are the same as bias_nationality_comparison_r3.py (the paper's nationality table):
- IMSLP and the GiantMIDI candidate list (2026 re-run): r3 maps with validation/stage1_r3_review.csv applied
  (stage1_r3_review.load_reviewed_map); MB birth year from out/stage3_composer_r3/composer_master.csv
- MAESTRO: the existing composer_map_maestro.csv; MB birth year from the same table
- the GiantMIDI authors' manually checked table: its own direct alignment (composer_map_manual_checked_r3.csv with the
  review table applied); MB birth year from the table, and for composers not in it from MB through
  stage3_composer_master_r3.build_mb_part (SELECT only, connection closed by fetch_mb), as in the nationality table
- unit: source key (composer), non-person keys excluded
Source years: re-run table birth from raw/full_music_pieces.tsv, manual table birth from raw/composers_manually_checked.csv,
IMSLP earliest work year with stage 1's first_year on raw/imslp_piano_solo.csv (not a birth year).
Read only. Writes exactly one file: out/bias_chapter/era_comparison.md (--out writes elsewhere for a test).
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from bias_data_provenance import load_tsv, sha8
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import first_year
from stage1_r3_review import REVIEW_SHA, load_reviewed_map
from stage3_composer_master_r3 import build_mb_part

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
NEW_MASTER = BASE_DIR / "out" / "stage3_composer_r3" / "composer_master.csv"
RAW_IMSLP = BASE_DIR / "raw" / "imslp_piano_solo.csv"
RAW_REPRO = BASE_DIR / "raw" / "full_music_pieces.tsv"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "era_comparison.md"

NEW_MASTER_SHA = "1c9c6b27"  # 2026-11-30 after the Wesly reversal (324742b5 before); 2026-11-30 after the RDA change (62bf6292 on 2026-11-29); 2026-11-29 after the MAESTRO change (acaf0568 before); 2026-11-21 (0940acdb before the 10 rejects; 2a690e30 before the 70; 8b82291d before the 36)
EXPECTED_USABLE = {"IMSLP": 3067, "MAESTRO": 43, "repro": 8113, "manual": 1625}  # 2026-11-30: Wesly reversal (before: 3066, 43, 8112, 1625); 2026-11-29: MAESTRO 44 -> 43 (Paganini / Liszt row credited to Liszt); 2026-11-21 (before: 3069, 44, 8119, 1625; then 3088, 44, 8170, 1625; first: 3101, 44, 8192, 1626); same as nationality_comparison_r3.md
EXPECTED_DEN = {"IMSLP": 10485, "MAESTRO": 43, "repro": 27386, "manual": 2783}  # 2026-11-29: MAESTRO 44 -> 43
EXPECTED_DEN_ROWS = {"IMSLP": 53825, "MAESTRO": 1276, "repro": 212614}
LABELS = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表"}
SHORT = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "复现表", "manual": "人工核对表"}
GROUPS = ["1600 年以前"] + [f"{y}-{y + 49}" for y in range(1600, 2000, 50)] + ["2000 年及以后"]
NO_MB_BIRTH, UNMATCHED, TOTAL = "配上了但 MB 没有出生年", "没配上 MB", "合计（分母）"
NO_SRC_BIRTH, UNPARSED, NO_WORK_YEAR = "来源没有出生年", "解析不了", "作品一个年份都解析不出"
YEAR = re.compile(r"\d{4}")
OR_YEARS = re.compile(r"(\d{4}) or (\d{4})")
N_FAR = 30
# section 7: hit rate by n_rows, first reported in the stage-1b report (same buckets and same eligible keys)
STAGE1B_REPORT = BASE_DIR / "archive" / "out_stage1b" / "composer_report.md"
STAGE1B_SECTIONS = {"IMSLP": "## IMSLP", "repro": "## GiantMIDI"}
BUCKETS = [("1", lambda n: n == 1), ("2 到 9", lambda n: 2 <= n <= 9), ("10 到 99", lambda n: 10 <= n <= 99), ("100 以上", lambda n: n >= 100)]


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def group(year: int) -> str:
    if year < 1600:
        return GROUPS[0]
    if year >= 2000:
        return GROUPS[-1]
    start = 1600 + (year - 1600) // 50 * 50
    return f"{start}-{start + 49}"


def parse_birth(value: str) -> tuple[int | None, str]:
    """Source birth text -> (year, how). 'unknown' and '' are no year; 'A or B' takes A."""
    v = value.strip()
    if v in ("", "unknown"):
        return None, "none"
    if YEAR.fullmatch(v):
        return int(v), "year"
    m = OR_YEARS.fullmatch(v)
    if m:
        return int(m.group(1)), "or"
    return None, "unparsed"


def tally(values: pd.Series, weight: pd.Series, extra: dict[str, pd.Series]) -> dict[str, int]:
    """values: group label or ''; extra: label -> boolean mask counted separately (rows where values == '')."""
    out = {g: int(weight[values == g].sum()) for g in GROUPS}
    for label, mask in extra.items():
        out[label] = int(weight[mask].sum())
    out[TOTAL] = int(weight.sum())
    check(sum(v for k, v in out.items() if k != TOTAL) == out[TOTAL], f"分组加起来 {sum(v for k, v in out.items() if k != TOTAL)}，不等于分母 {out[TOTAL]}")
    return out


def cell(t: dict[str, int], k: str, d: int) -> str:
    return f"{t.get(k, 0):,}（{pct(t.get(k, 0), d)}）"


def stage1b_strata() -> dict[str, dict[str, tuple[int, int]]]:
    """The 'n_rows 分层命中率' lines of the stage-1b report: source -> bucket -> (hits, keys)."""
    text = STAGE1B_REPORT.read_text(encoding="utf-8")
    out = {}
    for s, head in STAGE1B_SECTIONS.items():
        part = text.split(head + "\n", 1)[1].split("\n## ", 1)[0].split("### n_rows 分层命中率", 1)[1]
        out[s] = {}
        for name, _ in BUCKETS:
            m = re.search(rf"^- {re.escape(name)}：([\d,]+)/([\d,]+) \(", part, re.M)
            check(m is not None, f"阶段 1b 报告 {head} 里找不到分层 {name}")
            out[s][name] = (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", "")))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    started = datetime.now()

    # ---- maps and MB birth years
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, f"新总表的指纹不是 {NEW_MASTER_SHA}")
    master = read(NEW_MASTER).set_index("mb_gid")
    maps = {"IMSLP": load_reviewed_map("imslp")[0], "MAESTRO": read(STAGE1 / "composer_map_maestro.csv"),
            "repro": load_reviewed_map("giantmidi")[0], "manual": load_reviewed_map("manual_checked")[0]}
    m_use = maps["manual"][maps["manual"]["usable_for_corpus"] == "yes"]
    names = {g: (l, n, s) for g, l, n, s in zip(m_use["mb_gid"], m_use["mb_name_latin"], m_use["mb_name"], m_use["mb_sort_name"])}
    check(len(names) == len(m_use), "人工核对表里有两个名字配到同一位 MB 作曲家")
    missing = {g: v for g, v in names.items() if g not in master.index}
    man_mb = build_mb_part(missing, list(master.index))[0].set_index("mb_gid") if missing else pd.DataFrame()
    mb_birth = {g: master.at[g, "mb_birth_year"] for g in master.index}
    mb_death = {g: master.at[g, "mb_death_year"] for g in master.index}
    mb_name = {g: master.at[g, "mb_name_latin"] for g in master.index}
    for g in missing:
        mb_birth[g], mb_death[g], mb_name[g] = man_mb.at[g, "mb_birth_year"], man_mb.at[g, "mb_death_year"], man_mb.at[g, "mb_name_latin"]

    frames = {}
    for s, m in maps.items():
        f = m[m["method"] != "excluded_non_person"].copy()
        f["n"] = f["n_rows"].astype(int)
        f["usable"] = f["usable_for_corpus"] == "yes"
        check(f.loc[f["usable"], "mb_gid"].isin(set(mb_birth)).all(), f"{s} 有 usable 的 gid 找不到 MB 出生年")
        f["mb_birth"] = [mb_birth[g] if u else "" for g, u in zip(f["mb_gid"], f["usable"])]
        check((f.loc[f["usable"], "mb_birth"] == f.loc[f["usable"], "mb_birth_year"]).all(), f"{s} 对照表里的 MB 出生年和总表或库里不一致")
        f["mb_group"] = [group(int(y)) if y else "" for y in f["mb_birth"]]
        frames[s] = f

    # ---- source years
    manual_raw = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda c: c.str.strip())
    check(list(maps["manual"]["source_key"]) == list(manual_raw["composer_name"]), "人工核对表 r3 对照表和原表不是逐行对应")
    repro_raw = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, encoding="utf-8")
    repro_raw["key"] = repro_raw["surname"].fillna("") + ", " + repro_raw["firstname"].fillna("")
    src_text = {}
    for col in ("birth", "death"):
        v = repro_raw.groupby("key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((v.map(len) > 1).sum()) == 0, f"复现表同一个 key 的 {col} 不止一个值")
        src_text[col] = v.map(lambda x: x[0])
    rf = frames["repro"]
    rf["src_birth_text"] = rf["source_key"].map(src_text["birth"])
    rf["src_death_text"] = rf["source_key"].map(src_text["death"])
    check(rf["src_birth_text"].notna().all(), "复现表对照表有原表里没有的 key")
    mf = frames["manual"]
    by_name = manual_raw.set_index("composer_name")
    mf["src_birth_text"] = mf["source_key"].map(by_name["birth"])
    mf["src_death_text"] = mf["source_key"].map(by_name["death"])
    parse_stats = {}
    for s in ("repro", "manual"):
        f = frames[s]
        parsed = f["src_birth_text"].map(parse_birth)
        f["src_birth"] = parsed.map(lambda t: t[0])
        f["src_how"] = parsed.map(lambda t: t[1])
        f["src_group"] = [group(int(y)) if pd.notna(y) else "" for y in f["src_birth"]]
        parse_stats[s] = Counter(f["src_how"])
        examples = {how: list(f.loc[f["src_how"] == how, "src_birth_text"].drop_duplicates().head(5)) for how in parse_stats[s]}
        parse_stats[s + "_examples"] = examples
        years = f["src_birth"].dropna().astype(int)
        parse_stats[s + "_range"] = (int(years.min()), int(years.max()))

    # IMSLP earliest work year (first_year of stage 1), checked against the map's src_year_first_min
    imslp_raw = pd.read_csv(RAW_IMSLP, dtype=str, encoding="utf-8-sig").fillna("")
    imslp_raw["fy"] = imslp_raw["Year"].map(first_year)
    earliest = imslp_raw.dropna(subset=["fy"]).groupby("Composer")["fy"].min().astype(int)
    imf = frames["IMSLP"]
    imf["earliest"] = imf["source_key"].map(earliest)
    check(((imf["earliest"].fillna(-1).astype(int).astype(str).replace("-1", "")) == imf["src_year_first_min"]).all(),
          "IMSLP 最早作品年份和对照表的 src_year_first_min 不同")
    imf["work_group"] = [group(int(y)) if pd.notna(y) else "" for y in imf["earliest"]]

    # ---- tables
    ones = {s: pd.Series(1, index=f.index) for s, f in frames.items()}
    main_t = {s: tally(f["mb_group"], ones[s], {NO_MB_BIRTH: f["usable"] & (f["mb_group"] == ""), UNMATCHED: ~f["usable"]}) for s, f in frames.items()}
    with_birth = {s: f[f["mb_group"] != ""] for s, f in frames.items()}
    only_t = {s: tally(f["mb_group"], ones[s][f.index], {}) for s, f in with_birth.items()}
    src_t = {s: tally(frames[s]["src_group"], ones[s], {NO_SRC_BIRTH: frames[s]["src_how"] == "none", UNPARSED: frames[s]["src_how"] == "unparsed"})
             for s in ("repro", "manual")}
    work_t = tally(imf["work_group"], ones["IMSLP"], {NO_WORK_YEAR: imf["work_group"] == ""})
    rows_t = {s: tally(frames[s]["mb_group"], frames[s]["n"], {NO_MB_BIRTH: frames[s]["usable"] & (frames[s]["mb_group"] == ""), UNMATCHED: ~frames[s]["usable"]})
              for s in ("IMSLP", "MAESTRO", "repro")}

    # ---- self-checks
    for s, f in frames.items():
        check(int(f["usable"].sum()) == EXPECTED_USABLE[s], f"{s} 配上 MB 的 key {int(f['usable'].sum())}，国籍对比 r3 是 {EXPECTED_USABLE[s]}")
        check(len(f) == EXPECTED_DEN[s] and main_t[s][TOTAL] == EXPECTED_DEN[s], f"{s} 的分母 {len(f)}，国籍对比 r3 是 {EXPECTED_DEN[s]}")
    for s, n in EXPECTED_DEN_ROWS.items():
        check(rows_t[s][TOTAL] == n, f"{s} 的行数分母 {rows_t[s][TOTAL]}，预期 {n}")
    for s in src_t:
        check(src_t[s][TOTAL] == EXPECTED_DEN[s], f"{s} 来源出生年那张表的分母不对")
    check(work_t[TOTAL] == EXPECTED_DEN["IMSLP"], "IMSLP 最早作品年份那张表的分母不对")

    # ---- item 5: source birth vs MB birth
    compare = {}
    for s in ("repro", "manual"):
        f = frames[s]
        both = f[f["usable"] & (f["mb_birth"] != "") & f["src_birth"].notna()].copy()
        both["mb_b"] = both["mb_birth"].astype(int)
        both["src_b"] = both["src_birth"].astype(int)
        both["diff"] = (both["src_b"] - both["mb_b"]).abs()
        both["same_group"] = both["src_group"] == both["mb_group"]
        compare[s] = both

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 作曲家的年代对比表")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 用户 2026-11-20 决定复核修正表再加 36 行 reject，同一天又加 70 行 reject（IMSLP 19、复现表 51、人工核对表 0，来自聊天里的 Claude 对 out/bias_chapter/risky_matches.md 的审阅）；2026-11-21 再加 10 行 reject（IMSLP 3、复现表 7、人工核对表 0，来自 Wikidata 出生年核对后聊天里的 Claude 上 IMSLP 逐个查证的结果）。重跑后的这一版是论文用的最终版本，重新冻结。四个来源、对照表和分母都和论文用的国籍对比表 out/bias_chapter/nationality_comparison_r3.md 相同："
      "IMSLP 和 GiantMIDI 候选表（2026 年复现）用 r3 对照表套用复核修正表；MAESTRO 用现有对照表；GiantMIDI 作者人工核对的作曲家表用它自己直接对齐 MB 的结果；"
      "单位是作曲家 key，排除非人名。复现表每人最多 200 行，不是作者的方法，所以复现表按作曲家数用，按行数的数字只作参考。")
    w("")
    w(f"- 脚本：bias_era_comparison.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M}。")
    w(f"- MB 出生年取自新总表 out/stage3_composer_r3/composer_master.csv（SHA-256 前 8 位 {NEW_MASTER_SHA}）；人工核对表里不在新总表的 {len(missing)} 位，"
      "照国籍对比 r3 的做法用 stage3_composer_master_r3.py 的 build_mb_part 从 MB 取（只做 SELECT 查询）。对照表里记的 MB 出生年和这里取的逐个相同。")
    w(f"- 复核修正表 validation/stage1_r3_review.csv，SHA-256 前 8 位 {REVIEW_SHA}。")
    w("- 分组按出生年 50 年一组：" + "、".join(GROUPS) + "。")
    w("")
    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        ["配上 MB 的作曲家 key，和国籍对比 r3 相同", "；".join(f"{SHORT[s]} {EXPECTED_USABLE[s]:,}" for s in LABELS)],
        ["分母（作曲家 key，排除非人名），和国籍对比 r3 相同", "；".join(f"{SHORT[s]} {EXPECTED_DEN[s]:,}" for s in LABELS)],
        ["每张表每一列加起来等于分母", "通过"],
        ["对照表里的 MB 出生年和总表（或库里）相同", "相同"],
        ["IMSLP 用 first_year 重算的最早作品年份，和对照表的 src_year_first_min", "逐个相同"],
        ["复现表原表里同一个 key 的出生年、卒年只有一个值", "是"],
        ["第 7 节每组的作曲家数，和阶段 1b 报告逐组相同", "相同"],
        ["2026-11-20 按新数字改了的自检", "配上 MB 的 key 3,101、44、8,192、1,626 → 3,088、44、8,170、1,625；新总表指纹 8b82291d → 2a690e30"],
        ["最后一轮（2026-11-20）按新数字改了的自检", "配上 MB 的 key 3,088、44、8,170、1,625 → 3,069、44、8,119、1,625；新总表指纹 2a690e30 → 0940acdb"],
        ["2026-11-21 按新数字改了的自检", "配上 MB 的 key 3,069、44、8,119、1,625 → 3,066、44、8,112、1,625；新总表指纹 0940acdb → acaf0568"],
        ["2026-11-29 MAESTRO change (author's decision of 2026-11-28: the row Niccolo Paganini / Franz Liszt is credited to Liszt)",
         "MAESTRO matched keys and denominator 44 -> 43; master fingerprint acaf0568 -> 62bf6292"],
    ]))
    w("")

    w("## 1. 主表：按 MB 出生年")
    w("")
    w("分母（作曲家 key，排除非人名）：" + "；".join(f"{LABELS[s]} **{EXPECTED_DEN[s]:,}**" for s in LABELS)
      + "。和国籍主表同口径：分母包括没配上 MB 的作曲家，百分比都以各自的分母计算。")
    w("")
    w(md_table(["MB 出生年"] + [LABELS[s] for s in LABELS],
               [[g] + [cell(main_t[s], g, EXPECTED_DEN[s]) for s in LABELS] for g in GROUPS + [NO_MB_BIRTH, UNMATCHED]]
               + [[TOTAL] + [f"{EXPECTED_DEN[s]:,}" for s in LABELS]]))
    w("")
    w("**读这张表要注意：** 和国籍主表一样，各来源没配上 MB 的比例差别很大（"
      + "、".join(f"{LABELS[s]} {pct(main_t[s][UNMATCHED], EXPECTED_DEN[s])}" for s in LABELS)
      + "），所以不同来源之间同一组的百分比，差别有一部分来自配上 MB 的比例不同。没配上 MB 的作曲家年代可能不同（例如当代作曲家在 MB 里更少），要和第 2 节一起看。")
    w("")
    den2 = {s: only_t[s][TOTAL] for s in LABELS}
    w("## 2. 只算有 MB 出生年的作曲家")
    w("")
    w("分母是各来源配上 MB 且 MB 有出生年的作曲家数：" + "；".join(f"{LABELS[s]} **{den2[s]:,}**" for s in LABELS) + "。和国籍第 2.1 节同口径。")
    w("")
    w(md_table(["MB 出生年"] + [LABELS[s] for s in LABELS],
               [[g] + [cell(only_t[s], g, den2[s]) for s in LABELS] for g in GROUPS] + [[TOTAL] + [f"{den2[s]:,}" for s in LABELS]]))
    w("")

    w("## 3. 来源自己的出生年（参考）")
    w("")
    w("全部作曲家都算，包括没配上 MB 的；分母和第 1 节相同（排除非人名）。MAESTRO 没有出生年，不列；IMSLP 见第 4 节。")
    w("")
    w("**怎么解析：** 复现表用 raw/full_music_pieces.tsv 的 birth 列（同一个 key 的所有行只有一个值，已检查）；人工核对表用 raw/composers_manually_checked.csv 的 birth 列。"
      "4 位数字照用；\"unknown\" 和空值算\"来源没有出生年\"；\"A or B\" 取前一个年份 A。其他写法算\"解析不了\"。"
      "出生年栏实际只有下表这几种写法；\"1968-\" 这种写法是人工核对表的卒年栏写了 \"-\"，只出现在卒年栏，不影响出生年。")
    w("")
    rows = []
    for s in ("repro", "manual"):
        st, ex = parse_stats[s], parse_stats[s + "_examples"]
        rows.append([LABELS[s], f"{st.get('year', 0):,}", f"{st.get('or', 0):,}" + (f"（{'、'.join(ex.get('or', []))}）" if st.get("or") else ""),
                     f"{st.get('none', 0):,}" + (f"（{'、'.join(sorted(set(ex.get('none', []))))}）" if st.get("none") else ""),
                     f"{st.get('unparsed', 0):,}" + (f"（{'、'.join(ex.get('unparsed', []))}）" if st.get("unparsed") else ""),
                     f"{parse_stats[s + '_range'][0]} 到 {parse_stats[s + '_range'][1]}"])
    w(md_table(["来源", "4 位数字", "\"A or B\"（取 A）", "unknown 或空", "解析不了", "解析出的出生年范围"], rows))
    w("")
    w(md_table(["来源的出生年"] + [LABELS[s] for s in src_t],
               [[g] + [cell(src_t[s], g, EXPECTED_DEN[s]) for s in src_t] for g in GROUPS + [NO_SRC_BIRTH, UNPARSED]]
               + [[TOTAL] + [f"{EXPECTED_DEN[s]:,}" for s in src_t]]))
    w("")

    w("## 4. IMSLP：最早作品年份，不是出生年")
    w("")
    w("IMSLP 没有作曲家的生卒年。这里用阶段 1 的 first_year（正则 (?<!\\d)(1\\d{3}|20[0-2]\\d)(?!\\d)，取 Year 栏里第一个合法年份）取每一行的年份，"
      "每位作曲家取最早的一个，按同样的组分。IMSLP 的 Year 混着创作年份和出版年份（CLAUDE.md 第 5 节 A），作品年份一般比出生年晚（作曲家成年后才写作、出版），所以**不能和第 1 到 3 节的出生年直接比**。"
      f"分母是 IMSLP 全部作曲家 key（排除非人名）{EXPECTED_DEN['IMSLP']:,} 个，包括没配上 MB 的。")
    w("")
    w(md_table(["最早作品年份（不是出生年）", "IMSLP 作曲家"],
               [[g, cell(work_t, g, EXPECTED_DEN["IMSLP"])] for g in GROUPS + [NO_WORK_YEAR]] + [[TOTAL, f"{EXPECTED_DEN['IMSLP']:,}"]]))
    w("")

    w("## 5. 核对：来源出生年和 MB 出生年")
    w("")
    w("范围：配上 MB、两边都有出生年的作曲家。\"同一组\"指两个出生年落在第 1 节的同一个 50 年组里。")
    w("")
    rows = []
    for s in ("repro", "manual"):
        b = compare[s]
        rows.append([LABELS[s], f"{len(b):,}", pct(int(b["same_group"].sum()), len(b)) + f"（{int(b['same_group'].sum()):,}）",
                     pct(int((b["diff"] == 0).sum()), len(b)) + f"（{int((b['diff'] == 0).sum()):,}）",
                     pct(int((b["diff"] > 10).sum()), len(b)) + f"（{int((b['diff'] > 10).sum()):,}）"])
    w(md_table(["来源", "两边都有出生年的作曲家", "落在同一组", "出生年完全相同", "相差超过 10 年"], rows))
    w("")
    for s in ("repro", "manual"):
        b = compare[s].sort_values(["diff", "source_key"], ascending=[False, True]).head(N_FAR)
        w(f"### 5.{1 if s == 'repro' else 2} {LABELS[s]}：两边出生年相差最多的 {len(b)} 位（全部列出）")
        w("")
        w(md_table(["来源的名字", "来源出生年", "来源卒年", "MB 生卒年", "相差", "MB 名字", "gid", "规则（method）"],
                   [[r["source_key"], r["src_birth_text"], r["src_death_text"], f"{r['mb_birth']}-{mb_death[r['mb_gid']]}", int(r["diff"]),
                     mb_name[r["mb_gid"]], r["mb_gid"], r["method"]] for _, r in b.iterrows()]))
        w("")
    w("相差很大的多半是一边的年份写错，或配错了人；这里只列，不判断，也不改配对。")
    w("")

    den_r = {s: rows_t[s][TOTAL] for s in rows_t}
    w("## 6. 副表：按行数（只作参考）")
    w("")
    w("IMSLP、MAESTRO、复现表按 MB 出生年分组，和国籍第 3 节同口径（行，排除非人名）。**复现表有 88 位作曲家被截在 200 行，所以复现表的行数是下限，不代表作曲家的曲目多寡。**"
      "人工核对表没有行数，不列。分母：" + "；".join(f"{LABELS[s]} {den_r[s]:,}" for s in den_r) + "。")
    w("")
    w(md_table(["MB 出生年", "IMSLP 行", "MAESTRO 行", "复现表行（下限）"],
               [[g] + [cell(rows_t[s], g, den_r[s]) for s in rows_t] for g in GROUPS + [NO_MB_BIRTH, UNMATCHED]]
               + [[TOTAL] + [f"{den_r[s]:,}" for s in rows_t]]))
    w("")

    # ---- 7 hit rate by n_rows (the 18% / 68% figures of the stage-1b report, recomputed on the current maps)
    old_strata = stage1b_strata()
    w("## 7. 按作曲家在来源里的行数分层：配上 MB 的比例")
    w("")
    w("**出处：** \"IMSLP 只有 1 首作品的作曲家配上 18%，100 首以上的 68%\" 这组数最早出自阶段 1b 的报告 archive/out_stage1b/composer_report.md（\"n_rows 分层命中率\"一节，"
      "脚本 archive/out_stage1b/stage1_composer_alignment_stage1b.py 的 report_section），CLAUDE.md 第 7 节\"第二版报告（阶段 1b）的结果\"引用的就是它："
      "IMSLP 1 行 18.72%、100 行以上 67.57%。")
    w("")
    w("**分组口径（和阶段 1b 相同）：** 按作曲家在来源里的行数 n_rows 分 4 组：1、2 到 9、10 到 99、100 以上；IMSLP 的一行是一首作品，复现表的一行是候选表里的一行（每人最多 200 行）。"
      "分母是排除非人名之后的全部 key（阶段 1b 的 eligible）。**\"配上\"的口径不同：** 阶段 1b 是 method 不是 unmatched（包括后来降级的 alias、平手的 ambiguous、年份冲突）；"
      "这里用现在论文的口径 usable_for_corpus = yes（r3 对照表套用复核修正表）。")
    w("")
    for s in ("IMSLP", "repro"):
        f = frames[s]
        rows, tot, tot_u = [], 0, 0
        for name, pred in BUCKETS:
            sel = f[f["n"].map(pred)]
            n, nu = len(sel), int(sel["usable"].sum())
            ob_hit, ob_n = old_strata[s][name]
            check(n == ob_n, f"{s} 分层 {name} 的作曲家数 {n}，和阶段 1b 的 {ob_n} 不同")
            tot, tot_u = tot + n, tot_u + nu
            rows.append([name, f"{n:,}", f"{ob_hit:,}（{pct(ob_hit, ob_n)}）", f"{nu:,}（{pct(nu, n)}）"])
        check(tot == EXPECTED_DEN[s] and tot_u == EXPECTED_USABLE[s], f"{s} 分层合计 {tot}、{tot_u}，应是 {EXPECTED_DEN[s]}、{EXPECTED_USABLE[s]}")
        rows.append(["合计", f"{tot:,}", f"{sum(v[0] for v in old_strata[s].values()):,}（{pct(sum(v[0] for v in old_strata[s].values()), tot)}）", f"{tot_u:,}（{pct(tot_u, tot)}）"])
        w(f"### 7.{1 if s == 'IMSLP' else 2} {LABELS[s]}")
        w("")
        w(md_table(["n_rows", "作曲家", "阶段 1b 配上（method 不是 unmatched）", "现在配上（usable，r3 加复核修正表）"], rows))
        w("")
    w("自检：每组的作曲家数和阶段 1b 报告逐组相同（两次都排除同样的非人名、用同一份原表），合计等于分母，配上的合计等于 usable 数。")
    w("")

    text = "\n".join(L) + "\n"
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print("with MB birth", den2, "parse", {s: dict(parse_stats[s]) for s in ("repro", "manual")})
    print("same group", {s: (int(compare[s]["same_group"].sum()), len(compare[s])) for s in compare})


if __name__ == "__main__":
    main()
