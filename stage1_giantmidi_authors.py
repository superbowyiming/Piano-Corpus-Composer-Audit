"""Stage 1 rules applied to the GiantMIDI authors' candidate list (2022 repository release).

Purpose A. Uses the matching functions of stage1_composer_alignment.py unchanged (imported, not copied).
Reads (read only): E:\\Github\\GiantMIDI-Piano\\resources\\full_music_pieces.csv, overrides/composer_overrides.csv,
out/stage1_composer/composer_map_giantmidi.csv (for the self-check), the local MusicBrainz database.
Writes only:
  out/stage1_composer/composer_map_giantmidi_authors2022.csv        same columns as composer_map_giantmidi.csv
  out/stage1_composer/composer_map_giantmidi_authors2022_check.md   self-check and denominators
All checks run before either file is written. Nothing existing is overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from stage1_composer_alignment import (
    EXCLUDED_METHOD,
    MAP_COLUMNS,
    OVERRIDES_PATH,
    OverrideBook,
    apply_flags,
    apply_person_override,
    assert_normalize_tests,
    build_indexes,
    fetch_mb_data,
    is_excluded,
    read_overrides,
    resolve,
    result_row,
    write_csv,
)

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "out" / "stage1_composer"
OUT_MAP = OUT_DIR / "composer_map_giantmidi_authors2022.csv"
OUT_CHECK = OUT_DIR / "composer_map_giantmidi_authors2022_check.md"
OLD_MAP = OUT_DIR / "composer_map_giantmidi.csv"
AUTHOR_TABLE = Path(r"E:\Github\GiantMIDI-Piano\resources\full_music_pieces.csv")
REPRO_TABLE = BASE_DIR / "raw" / "full_music_pieces.tsv"
IMSLP_TABLE = BASE_DIR / "raw" / "imslp_piano_solo.csv"

SOURCE = "GiantMIDI"  # same rules, same override source name as the re-run
EXPECTED_ROWS, EXPECTED_KEYS, EXPECTED_COMMON = 144079, 18067, 16525
COMPARE_COLUMNS = [c for c in MAP_COLUMNS if c not in {"n_rows", "src_birth", "src_death"}]


def read_giant(path: Path) -> pd.DataFrame:
    """Exactly the call used by stage1_composer_alignment.read_sources for the GiantMIDI table."""
    frame = pd.read_csv(path, sep="\t", dtype=str, encoding="utf-8")
    frame["source_key"] = frame["surname"].fillna("") + ", " + frame["firstname"].fillna("")
    return frame


def years_by_key(frame: pd.DataFrame) -> dict[str, tuple[int | None, int | None]]:
    """Exactly the loop in stage1_composer_alignment.main: the first row of each key decides."""
    years: dict[str, tuple[int | None, int | None]] = {}
    for key, birth, death in zip(frame["source_key"], frame["birth"].fillna(""), frame["death"].fillna("")):
        if key not in years:
            years[key] = (int(birth) if birth.isdigit() else None, int(death) if death.isdigit() else None)
    return years


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-map", type=Path, default=OUT_MAP)
    ap.add_argument("--out-check", type=Path, default=OUT_CHECK)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]

    assert_normalize_tests()
    override_rows, status = read_overrides(OVERRIDES_PATH)
    print("Overrides:", status)
    book = OverrideBook(override_rows)
    giant_rows = [r for r in override_rows if r["source"].casefold() == SOURCE.casefold()]

    author = read_giant(AUTHOR_TABLE)
    if len(author) != EXPECTED_ROWS or author["source_key"].nunique() != EXPECTED_KEYS:
        raise SystemExit(f"停止：作者候选表 {len(author):,} 行、{author['source_key'].nunique():,} 个 key，"
                         f"预期 {EXPECTED_ROWS:,} 行、{EXPECTED_KEYS:,} 个")
    author_years = years_by_key(author)
    counts = Counter(author["source_key"])

    _, artists, aliases, imslp_urls = fetch_mb_data()
    indexes = build_indexes(artists, aliases, imslp_urls)
    by_gid = {str(artist["gid"]): artist for artist in artists}

    rows = []
    for key, n_rows in sorted(counts.items()):
        result = resolve(key, indexes, SOURCE)
        result["src_birth"], result["src_death"] = author_years.get(key, (None, None))
        apply_flags(result, SOURCE)
        apply_person_override(result, book, SOURCE, by_gid)
        rows.append(result_row(key, n_rows, result))
    applied = sum(1 for r in rows if r["override_decision"])

    with tempfile.TemporaryDirectory() as tmp:
        tmp_map = Path(tmp) / "map.csv"
        write_csv(tmp_map, rows, MAP_COLUMNS)
        new = pd.read_csv(tmp_map, dtype=str, keep_default_na=False, encoding="utf-8-sig").set_index("source_key")
        old = pd.read_csv(OLD_MAP, dtype=str, keep_default_na=False, encoding="utf-8-sig").set_index("source_key")
        common = new.index.intersection(old.index)
        if len(common) != EXPECTED_COMMON:
            raise SystemExit(f"停止：两张表共有 {len(common):,} 个 key，预期 {EXPECTED_COMMON:,}")

        # the only inputs resolve() and apply_flags() read for a key: the key itself and (src_birth, src_death)
        repro_years = years_by_key(read_giant(REPRO_TABLE))
        same_input = [k for k in common if author_years[k] == repro_years[k]]
        diff_input = [k for k in common if author_years[k] != repro_years[k]]
        columns = COMPARE_COLUMNS[0:]
        columns.remove("source_key")
        a, b = new.loc[same_input, columns], old.loc[same_input, columns]
        bad = (a.values != b.values)
        if bad.any():
            where = {c: int(bad[:, i].sum()) for i, c in enumerate(columns) if bad[:, i].any()}
            examples = [same_input[i] for i in bad.any(axis=1).nonzero()[0][:10]]
            raise SystemExit(f"停止：输入相同的 key 里有 {int(bad.any(axis=1).sum())} 个结果不同。列：{where}；例：{examples}")

        a2, b2 = new.loc[diff_input, columns], old.loc[diff_input, columns]
        differs = (a2.values != b2.values)
        changed_keys = [diff_input[i] for i in differs.any(axis=1).nonzero()[0]]
        change_kinds = Counter()
        for k in changed_keys:
            kinds = []
            if new.at[k, "mb_gid"] != old.at[k, "mb_gid"]:
                kinds.append("mb_gid 不同")
            if new.at[k, "usable_for_corpus"] != old.at[k, "usable_for_corpus"]:
                kinds.append(f"usable_for_corpus {old.at[k, 'usable_for_corpus']} → {new.at[k, 'usable_for_corpus']}")
            if new.at[k, "method"] != old.at[k, "method"]:
                kinds.append(f"method {old.at[k, 'method']} → {new.at[k, 'method']}")
            if new.at[k, "alias_check"] != old.at[k, "alias_check"] and not kinds:
                kinds.append(f"只有 alias_check 不同：{old.at[k, 'alias_check']} → {new.at[k, 'alias_check']}")
            change_kinds["；".join(kinds) or "其他列"] += 1
        input_kinds = Counter()
        for k in diff_input:
            ay, ry = author_years[k], repro_years[k]
            if ay == (None, None):
                input_kinds["作者候选表没有年份，复现表有"] += 1
            elif ry == (None, None):
                input_kinds["复现表没有年份，作者候选表有"] += 1
            else:
                input_kinds["两边都有年份，但数值不同"] += 1
        same_gid_in_changed = sum(new.at[k, "mb_gid"] == old.at[k, "mb_gid"] for k in changed_keys)

        # denominators
        ex = new[new["method"] == EXCLUDED_METHOD]
        ex_old = old[old["method"] == EXCLUDED_METHOD]
        imslp = pd.read_csv(IMSLP_TABLE, dtype=str, encoding="utf-8-sig").fillna("")
        imslp_ex = imslp[imslp["Composer"].map(is_excluded)]
        n_ex, n_ex_old = int(ex["n_rows"].astype(int).sum()), int(ex_old["n_rows"].astype(int).sum())
        usable = new[new["usable_for_corpus"] == "yes"]
        methods = new["method"].value_counts()

        L: list[str] = []
        w = L.append
        w("# 阶段 1：GiantMIDI 作者候选表（2022）的作曲家配对，自检和分母")
        w("")
        w("**服务于用途 A（语料库偏差分析）。**")
        w("")
        w(f"- 脚本：stage1_giantmidi_authors.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。")
        w("- 配对规则：从 stage1_composer_alignment.py 导入 resolve、apply_flags、apply_person_override、result_row，一行没改；来源名用 GiantMIDI，所以规则和复现表完全相同。")
        w(f"- 输入：作者候选表 {len(author):,} 行、{len(counts):,} 个 key。读表的方式和阶段 1 读复现表相同。")
        w(f"- 输出：out/stage1_composer/composer_map_giantmidi_authors2022.csv，{len(new):,} 行，列和 composer_map_giantmidi.csv 相同。")
        w(f"- 人工决定：overrides/composer_overrides.csv 共 {len(override_rows)} 条，source 是 GiantMIDI 的 **{len(giant_rows)}** 条（现有的 {len(override_rows)} 条都是 MAESTRO 的 set_roles），作用到作者候选表的 **{applied}** 个 key。")
        w("")
        w("## 1. 自检：和 composer_map_giantmidi.csv 比")
        w("")
        w("读代码确定 [已核对]：一个 key 的结果只取决于 key 本身（resolve 查 MB 索引）和这个 key 的 src_birth、src_death（apply_flags 的年份冲突和 alias 核实）。"
          "规则不看同一来源里的其他 key，所以\"因为别的 key 而结果不同\"这一类是 0。比较的是除 n_rows、src_birth、src_death 以外的全部 "
          f"{len(columns)} 列（n_rows 两张表本来就不同）。")
        w("")
        w(md_table(["类别", "key 数", "结果"], [
            ["两张表都有的 key", f"{len(common):,}", ""],
            ["其中输入完全相同（生卒年相同）", f"{len(same_input):,}", f"**全部相同**，不同的 0 个（有一个不同脚本就会停）"],
            ["其中输入不同（生卒年不同）", f"{len(diff_input):,}", f"结果相同 {len(diff_input) - len(changed_keys):,} 个，不同 {len(changed_keys):,} 个"],
            ["因为规则看同一来源里的其他 key 而不同", "0", "代码里没有这种规则"],
        ]))
        w("")
        w("生卒年不同的原因：")
        w("")
        w(md_table(["原因", "key 数"], [[k, f"{v:,}"] for k, v in input_kinds.most_common()]))
        w("")
        w(f"生卒年不同、结果也不同的 {len(changed_keys):,} 个 key（其中配到的 mb_gid 相同的 {same_gid_in_changed:,} 个），怎么不同：")
        w("")
        w(md_table(["怎么不同（旧 → 新，旧指复现表）", "key 数"], [[k, f"{v:,}"] for k, v in change_kinds.most_common()]) if changed_keys else "（没有）")
        w("")
        w("## 2. 分母为什么比文件行数少")
        w("")
        w("CLAUDE.md 第 8.7 节第 4 条：非人名排除，被排除的不计入覆盖率分母。代码是 stage1_composer_alignment.py 的 is_excluded：名字（不分大小写）等于 "
          "Anonymous、Various、Traditional，或以 \" - Pseudonym\" 结尾，或以 \"Folk Songs,\" 开头。[已核对：读代码]")
        w("")
        w(md_table(["来源", "文件行数", "排除的 key", "排除的行", "分母（行）"], [
            ["IMSLP（imslp_piano_solo.csv）", f"{len(imslp):,}", f"{imslp_ex['Composer'].nunique():,}", f"{len(imslp_ex):,}", f"{len(imslp) - len(imslp_ex):,}"],
            ["复现表（raw/full_music_pieces.tsv）", "213,556", f"{len(ex_old):,}", f"{n_ex_old:,}", f"{213556 - n_ex_old:,}"],
            ["作者候选表（2022）", f"{len(author):,}", f"{len(ex):,}", f"{n_ex:,}", f"{len(author) - n_ex:,}"],
        ]))
        w("")
        w("作者候选表被排除的 key：" + "；".join(f"{k}（{int(r.n_rows):,} 行）" for k, r in ex.sort_values("n_rows", key=lambda s: -s.astype(int)).iterrows()) + "。")
        w("")
        w("## 3. 结果概况")
        w("")
        w(f"- usable_for_corpus = yes：{len(usable):,} 个 key、{int(usable['n_rows'].astype(int).sum()):,} 行。")
        w("- method 分布：" + "，".join(f"{k} {v:,}" for k, v in methods.items()) + "。")
        w("")
        text = "\n".join(L) + "\n"
        assert "\u2014" not in text
        args.out_map.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tmp_map, args.out_map)
    args.out_check.write_text(text, encoding="utf-8")
    print(f"wrote {args.out_map} and {args.out_check}; script sha {script_sha}")
    print(f"common {len(common):,}; same input {len(same_input):,} all equal; different input {len(diff_input):,}, changed {len(changed_keys):,}")


def md_table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in row) + " |" for row in rows]
    return "\n".join(lines)


if __name__ == "__main__":
    main()
