"""Purpose A (corpus bias chapter): rebuild the GiantMIDI-Piano piece list from the authors' released metadata.

Read-only. Reads the GiantMIDI folder (E:\\Github\\GiantMIDI-Piano): resources/*.csv, code files, the cached
Category_Composers.html and a few cached Wikipedia pages, plus read-only git commands (--no-optional-locks).
Reads raw/full_music_pieces.tsv, out/stage1_composer/composer_map_giantmidi.csv, out/stage3_composer/composer_master.csv.
Runs nothing inside the external folder and copies nothing from it into this project: the piece list is rebuilt in
memory each time (other scripts call load_split / piece_list).
Writes exactly one file: out/bias_chapter/giantmidi_corpus.md (--out writes elsewhere for a test).
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import pandas as pd

from bias_data_provenance import (
    AUTHOR_COMMIT,
    AUTHOR_TABLE,
    DEMO,
    GM,
    MANUAL_TABLE,
    MASTER_PATH,
    RAW_DIR,
    STAGE1_MAP,
    UK_IE,
    UPSTREAM_HEAD,
    encoding_of,
    first_nationality_category,
    git,
    load_pieces,
    load_tsv,
    mtime,
    per_key,
    sha8,
    wg_categories,
)
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import flip_comma_name, normalize

BASE_DIR = Path(__file__).resolve().parent
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "giantmidi_corpus.md"
RES = GM / "resources"
YT_TABLE = RES / "full_music_pieces_youtube.csv"
SIM_TABLE = RES / "full_music_pieces_youtube_similarity.csv"
PROB_TABLE = RES / "full_music_pieces_youtube_similarity_pianosoloprob.csv"
SPLIT_TABLE = RES / "full_music_pieces_youtube_similarity_pianosoloprob_split.csv"

# Expected numbers (README of the repository and the paper; the paper text is not checkable here).
EXPECTED_PIECES, EXPECTED_COMPOSERS = 10855, 2786
EXPECTED_CURATED = (7236, 1787)
SIM_THRESHOLD, PROB_THRESHOLD = 0.6, 0.5

# file, text that must appear on the line (searched in the upstream commit), what the line does
RULE_LINES = [
    ("dataset.py", "if float(meta_dict['similarity'][n]) > 0.6:",
     "download_youtube：相似度严格大于 0.6 才下载音频"),
    ("audios_to_midis.py", "if os.path.exists(mp3_path):",
     "calculate_piano_solo_prob：只有下载到音频的行才算钢琴独奏概率，否则 piano_solo_prob 留空"),
    ("create_split.py", 'if meta_dict[\'piano_solo_prob\'][n] == "":',
     "create_piano_split：概率为空的行，giant_midi_piano 留空"),
    ("create_split.py", "if float(meta_dict['piano_solo_prob'][n]) >= 0.5:",
     "create_piano_split：概率大于等于 0.5，giant_midi_piano 记 1，否则记 0"),
    ("create_split.py", "if meta_dict['surname'][n] in meta_dict['youtube_title'][n]:",
     "create_piano_split：YouTube 标题含姓（区分大小写）的，surname_in_youtube_title 记 1"),
    ("create_split.py", "if int(meta_dict['surname_in_youtube_title'][n]) == 1:",
     "create_surname_checked_subset：精选子集只要 surname_in_youtube_title = 1 的行"),
    ("calculate_statistics.py", "if meta_dict['audio_name'][n] != \"\" and int(meta_dict['giant_midi_piano'][n]):",
     "meta_info：统计曲目数和作曲家数时用的条件"),
]

COMMIT_NOTES = {
    "bbb31759": ((0, 0), "没有改 dataset.py（只加了 project_structure.txt）。"),
    "6be70a9a": ((88, 19), "把 wget 换成 urllib 的 download_url，加 read_text_file、normalize_wikipedia_url，读写文件指定编码。"
                           "作曲家首字母仍是 A 到 Z 循环（string.ascii_uppercase）。这个提交同时加入了 demo_full/full_music_pieces.csv。"),
    "8fe5c332": ((17, 3), "作曲家首字母从 A 到 Z 扩到 \\uXXXX 形式的键（带重音的首字母）；作曲家页已存在就跳过。"),
    "f77174d0": ((0, 0), "没有改 dataset.py（加了 All_Composers_by_Country.csv 和国家比较脚本及结果）。"),
    "104bb00b": ((0, 0), "没有改 dataset.py（把 demo_full/ 改名为 demo_full 2026-09-16/）。"),
}


# ============================================================================ loaders used by other scripts too
def load_split() -> pd.DataFrame:
    """The authors' split table, parsed literally (quoting off: titles contain quote characters)."""
    df = load_tsv(SPLIT_TABLE)
    df["key"] = df["surname"] + ", " + df["firstname"]
    return df


def piece_list(split: pd.DataFrame) -> pd.DataFrame:
    """Rows of the GiantMIDI-Piano piece list: the authors' own flag, as used by calculate_statistics.meta_info."""
    return split[(split["audio_name"] != "") & (split["giant_midi_piano"] == "1")].copy()


def load_manual() -> pd.DataFrame:
    manual = load_tsv(MANUAL_TABLE, encoding="utf-8-sig").apply(lambda s: s.str.strip())
    assert list(manual.columns) == ["composer_name", "nationality", "birth", "death"], manual.columns
    return manual


def connect_manual(keys: list[str], manual: pd.DataFrame) -> tuple[dict[str, str], dict[str, int]]:
    """manual composer_name -> piece-list key.

    Step 1 (data_provenance.md section 5.1): normalize(flip_comma_name(key)) == normalize(composer_name), one-to-one.
    Step 2: the remaining names against "firstname surname" exactly as the authors' columns spell it.
    """
    by_flip: dict[str, list[str]] = {}
    for k in keys:
        by_flip.setdefault(normalize(flip_comma_name(k)), []).append(k)
    names = manual["composer_name"].tolist()
    norm_count = Counter(normalize(n) for n in names)
    out: dict[str, str] = {}
    for n in names:
        hit = by_flip.get(normalize(n), [])
        if len(hit) == 1 and norm_count[normalize(n)] == 1:
            out[n] = hit[0]
    step1 = len(out)
    used = set(out.values())
    plain = {}
    for k in keys:
        if k not in used and ", " in k:
            sur, first = k.split(", ", 1)
            plain.setdefault(normalize(f"{first} {sur}"), []).append(k)
    for n in names:
        if n not in out:
            hit = plain.get(normalize(n), [])
            if len(hit) == 1:
                out[n] = hit[0]
    assert len(set(out.values())) == len(out), "two manual names reached the same key"
    return out, {"step1": step1, "step2": len(out) - step1}


# ============================================================================ helpers
def earliest_commit(path: str) -> str:
    lines = git("log", "--diff-filter=A", "--format=%h|%ad|%an", "--date=iso-strict", "--", path).strip().splitlines()
    return lines[-1].replace("|", "，")


def upstream_lines(fname: str) -> list[str]:
    return git("show", f"{UPSTREAM_HEAD}:{fname}").splitlines()


def stop_with_distribution(split: pd.DataFrame, sim: pd.Series, prob: pd.Series, n: int, c: int) -> None:
    print(f"停止：按规则得到 {n:,} 首、{c:,} 位，预期 {EXPECTED_PIECES:,} 首、{EXPECTED_COMPOSERS:,} 位")
    print("similarity:", sim.describe().to_dict())
    print("piano_solo_prob:", prob.describe().to_dict())
    print("giant_midi_piano:", split["giant_midi_piano"].value_counts().to_dict())
    raise SystemExit(1)


# ============================================================================ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    git_mtime_before = (GM / ".git").stat().st_mtime
    script_sha = sha8(Path(__file__))

    author = load_pieces(AUTHOR_TABLE)
    yt = load_tsv(YT_TABLE)
    simt = load_tsv(SIM_TABLE)
    prob_t = load_tsv(PROB_TABLE)
    split = load_split()
    manual = load_manual()
    for df in (yt, simt, prob_t):
        df["key"] = df["surname"] + ", " + df["firstname"]

    sim = pd.to_numeric(split["similarity"], errors="raise")
    prob = pd.to_numeric(split["piano_solo_prob"].where(split["piano_solo_prob"] != ""), errors="raise")
    flag = split["giant_midi_piano"] == "1"
    by_rule = (sim > SIM_THRESHOLD) & (prob >= PROB_THRESHOLD)
    n_rule, c_rule = int(by_rule.sum()), split.loc[by_rule, ["surname", "firstname"]].drop_duplicates().shape[0]
    if abs(n_rule - EXPECTED_PIECES) > 1 or c_rule != EXPECTED_COMPOSERS:
        stop_with_distribution(split, sim, prob, n_rule, c_rule)
    assert (by_rule == flag).all(), "the flag column disagrees with the rule"
    plist = piece_list(split)
    assert len(plist) == n_rule and plist["key"].nunique() == c_rule

    L: list[str] = []
    w = L.append

    # ---------------------------------------------------------------- header
    w("# GiantMIDI-Piano 曲目清单的重建")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 只读检查：外部文件夹里的脚本一个都没运行，表也没有复制进本项目，曲目清单每次在内存里重建。")
    w("")
    w(f"- 脚本：bias_giantmidi_corpus.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。")
    w(f"- 外部文件夹：{GM}（只读）。git 命令都加了 --no-optional-locks。")
    w("- 标记：[已核对] 是脚本算出或读代码看到的；[推测] 是推断；**[论文原文]** 是聊天里的 Claude 从 arXiv 2010.07061v3 和 GitHub README 查到、"
      "由用户转述的，本脚本没法核对论文本身。")
    w("")
    w("**结论先写：** 按作者代码里的规则，正好得到 "
      f"**{n_rule:,} 首、{c_rule:,} 位作曲家**，和 README 的数字相同；精选子集 7,236 首、1,787 位也相同。所以这份清单可以叫"
      "\"GiantMIDI-Piano 曲目清单（据作者发布的 YouTube 匹配表重建）\"。它只是清单，不含 MIDI 文件。")
    w("")

    # ---------------------------------------------------------------- 1
    w("## 1. 文件清单")
    w("")
    w("修改时间是这台电脑上检出文件的时间，不是作者生成表的时间。这些表的标题里有引号字符，必须关掉引号解析来读"
      "（用默认方式读 split 表只得到 143,572 行，会把若干行并到一起）。")
    w("")
    rows = []
    for label, p, df in (("full_music_pieces.csv（作者候选表）", AUTHOR_TABLE, author),
                         ("full_music_pieces_youtube.csv", YT_TABLE, yt),
                         ("full_music_pieces_youtube_similarity.csv", SIM_TABLE, simt),
                         ("full_music_pieces_youtube_similarity_pianosoloprob.csv", PROB_TABLE, prob_t),
                         ("full_music_pieces_youtube_similarity_pianosoloprob_split.csv", SPLIT_TABLE, split)):
        rel = "resources/" + p.name
        cols = [c for c in df.columns if c != "key"]
        rows.append([label, f"{len(df):,}", f"{df['key'].nunique():,}", "、".join(cols), encoding_of(p), f"{p.stat().st_size:,}",
                     sha8(p), mtime(p), earliest_commit(rel)])
    w(md_table(["resources/ 下的文件", "行数", "作曲家 key", "列", "编码", "大小（字节）", "SHA-256 前 8 位", "修改时间", "最早出现的提交"], rows))
    w("")
    shared = [c for c in prob_t.columns if c != "key"]
    assert len(prob_t) == len(split)
    diff_cells = {c: int((prob_t[c].values != split[c].values).sum()) for c in shared}
    assert not any(diff_cells.values()), diff_cells
    added = [c for c in split.columns if c not in shared and c != "key"]
    w(f"**两份表的关系** [已核对]：行数相同（{len(split):,} 行）、行的顺序相同，pianosoloprob 表的 {len(shared)} 列在 split 表里逐格相同；"
      f"split 表只多了 {len(added)} 列：{'、'.join(added)}。这三列由 create_split.py 的 create_piano_split 写入。下面都用 split 表。")
    w("")

    # ---------------------------------------------------------------- 2
    w("## 2. 选曲规则")
    w("")
    w(f"规则在上游最后一个提交 {UPSTREAM_HEAD} 的代码里（行号是该提交里的行号）[已核对：读代码]：")
    w("")
    rows = []
    for fname, needle, what in RULE_LINES:
        lines = upstream_lines(fname)
        hits = [i for i, t in enumerate(lines, 1) if needle in t]
        assert hits, (fname, needle)
        rows.append([f"{fname}:{hits[0]}", f"`{lines[hits[0] - 1].strip()}`", what])
    w(md_table(["位置", "代码原文", "作用"], rows))
    w("")
    w("所以规则是两步：相似度严格大于 0.6 的才下载音频；下载到的音频里，钢琴独奏概率大于等于 0.5 的算进 GiantMIDI-Piano。")
    w("")
    n_eq_prob = int((prob == PROB_THRESHOLD).sum())
    n_eq_sim = int((sim == SIM_THRESHOLD).sum())
    prob_without_sim = int((prob.notna() & (sim <= SIM_THRESHOLD)).sum())
    rows = [
        ["代码：钢琴独奏概率 >= 0.5；**[论文原文]**：严格大于 0.5", f"概率恰好等于 0.5 的行有 {n_eq_prob} 行，两种写法结果相同"],
        ["相似度严格大于 0.6（代码和 **[论文原文]** 相同）", f"相似度恰好等于 0.6 的有 {n_eq_sim:,} 行，都不算"],
        ["有概率的行都过了相似度阈值", f"有概率但相似度 <= 0.6 的行：{prob_without_sim}"],
        ["现成的标记列 giant_midi_piano = 1 和规则是否一致", f"不一致的行：{int((by_rule != flag).sum())}"],
    ]
    w(md_table(["核对项", "结果"], rows))
    w("")

    # ---------------------------------------------------------------- 3
    readme = (GM / "README.md").read_text(encoding="utf-8")
    assert "10,855 MIDI files of 2,786 composers" in readme and "7,236 MIDI files of 1,787 composers" in readme
    w("## 3. 曲目数和作曲家数")
    w("")
    w(md_table(["", "曲目", "作曲家（surname、firstname 去重）"],
               [["按规则重建", f"**{n_rule:,}**", f"**{c_rule:,}**"],
                ["仓库 README（本地文件，已核对）", "10,855", "2,786"],
                ["**[论文原文]** v3", "10,855", "2,786"],
                ["**[论文原文]** arXiv 第一版摘要", "10,854", ""]]))
    w("")
    w("create_split.py 的函数说明里写的也是 10,854（\"7,236 MIDI files from 10,854 MIDI files\"），和表里的 10,855 差 1 首；原因没有查到。")
    w("")

    # ---------------------------------------------------------------- 4
    cur = plist[plist["surname_in_youtube_title"] == "1"]
    assert (len(cur), cur["key"].nunique()) == EXPECTED_CURATED
    cs = [s in t for s, t in zip(plist["surname"], plist["youtube_title"])]
    ci = [s.lower() in t.lower() for s, t in zip(plist["surname"], plist["youtube_title"])]
    cs_s, ci_s = pd.Series(cs, index=plist.index), pd.Series(ci, index=plist.index)
    assert (cs_s == (plist["surname_in_youtube_title"] == "1")).all()
    w("## 4. 精选子集")
    w("")
    w(f"表里有现成的列 surname_in_youtube_title。取值 1 的是 **{len(cur):,} 首、{cur['key'].nunique():,} 位**，和 README、**[论文原文]** 的 7,236 首、1,787 位相同 [已核对]。")
    w(f"- 这一列按代码是区分大小写的子串判断，脚本按同样方法重算，{len(plist):,} 行全部一致。")
    w(f"- 如果不分大小写，会得到 {int(ci_s.sum()):,} 首、{plist.loc[ci_s, 'key'].nunique():,} 位，比作者的多 {int(ci_s.sum()) - len(cur):,} 首。论文的数字对应的是区分大小写的版本。")
    w("")

    # ---------------------------------------------------------------- 5
    w("## 5. 筛选的每一层")
    w("")
    has_yt = split["youtube_id"] != "none"
    over = sim > SIM_THRESHOLD
    audio = split["audio_name"] != ""
    layers = [
        ("作者候选表（resources/full_music_pieces.csv）", len(author), author["key"].nunique(), "比下一层多 378 行，见 5.1"),
        ("YouTube 匹配表（split 表全部行）", len(split), split["key"].nunique(), "**[论文原文]** 143,701 首、18,067 位"),
        ("其中搜到了 YouTube 结果（youtube_id 不是 none）", int(has_yt.sum()), split.loc[has_yt, "key"].nunique(), ""),
        ("相似度过阈值（> 0.6）", int(over.sum()), split.loc[over, "key"].nunique(), "**[论文原文]** 下载 60,724 个录音"),
        ("其中真的有音频（audio_name 非空）", int(audio.sum()), split.loc[audio, "key"].nunique(), "表里实际有音频的行数"),
        ("钢琴独奏过阈值（>= 0.5）= 曲目清单", len(plist), plist["key"].nunique(), "**[论文原文]** 10,855 首、2,786 位"),
        ("精选子集（标题含姓）", len(cur), cur["key"].nunique(), "**[论文原文]** 7,236 首、1,787 位"),
    ]
    w(md_table(["层", "行数", "作曲家 key", "对照"], [[a, f"{b:,}", f"{c:,}", d] for a, b, c, d in layers]))
    w("")
    w(f"论文说的 60,724 是相似度过阈值的行数；其中 {int(over.sum()) - int(audio.sum()):,} 行表里没有音频（audio_name 为空），实际有音频的是 {int(audio.sum()):,} 行 [已核对]。")
    w("")
    ca, cq = Counter(zip(author["key"], author["music"])), Counter(zip(split["key"], split["music"]))
    only_a, only_q = ca - cq, cq - ca
    n_a, n_q = sum(only_a.values()), sum(only_q.values())
    assert n_a - n_q == len(author) - len(split)
    w(f"### 5.1 作者候选表比 YouTube 匹配表多 {len(author) - len(split)} 行，差在哪里")
    w("")
    w(f"按（作曲家 key, music）逐行比，算上重复行：只在作者候选表的 **{n_a}** 行，只在 YouTube 匹配表的 **{n_q}** 行，相减正好是 {n_a - n_q} [已核对]。两张表的作曲家 key 完全相同（都是 {author['key'].nunique():,} 个）。")
    w("")
    by_comp = Counter()
    for (k, _), c in only_a.items():
        by_comp[k] += c
    w(f"只在作者候选表的 {n_a} 行集中在 {len(by_comp)} 位作曲家：")
    w("")
    w(md_table(["作曲家 key", "行数"], [[k, c] for k, c in by_comp.most_common()]))
    w("")
    w(f"只在 YouTube 匹配表的 {n_q} 行（作者候选表里没有完全相同的标题）：")
    w("")
    w(md_table(["作曲家 key", "music"], [[k, m] for (k, m) in sorted(only_q.elements())]))
    w("")
    w("其中有的只是写法不同（例如 Bach 的 \"Gleichwie der Regen und Schnee vom Himmel fällt, BWV 18\" 对作者候选表的 \"Gleich wie der Regen ...\"）。"
      "[推测] 两张表不是同一次抓取的结果：split 表最早在 2020-09 提交，作者候选表 2022-01 才提交；YouTube 匹配表用的可能是较早的作品名单，作者候选表是之后重抓的，所以多出了新作品，也有几个标题改了写法。仓库里没有文字说明这一点。")
    w("")

    # ---------------------------------------------------------------- 6
    w("## 6. 曲目清单和别的表的关系")
    w("")
    pa = set(zip(author["key"], author["music"]))
    in_a = pd.Series([(k, m) in pa for k, m in zip(plist["key"], plist["music"])], index=plist.index)
    w(f"### 6.1 每一行能不能在作者候选表里找到（作曲家 key 加 music 完全相同）")
    w("")
    w(f"{len(plist):,} 行里 **{int(in_a.sum()):,}** 行能找到，{int((~in_a).sum())} 行找不到 [已核对]。全部 {plist['key'].nunique():,} 位作曲家的 key 都在作者候选表里。找不到的行：")
    w("")
    w(md_table(["作曲家 key", "music"], plist.loc[~in_a, ["key", "music"]].values.tolist()))
    w("")
    assert set(plist["key"]) <= set(author["key"])
    keys = sorted(set(plist["key"]))
    conn, steps = connect_manual(keys, manual)
    un_names = [n for n in manual["composer_name"] if n not in conn]
    un_keys = sorted(set(keys) - set(conn.values()))
    w("### 6.2 2,786 位作曲家和人工核对表的 2,786 个名字")
    w("")
    w(f"人工核对表有 {len(manual):,} 行，名字互不相同。**[论文原文]**：\"we manually check the nationalities, births, and deaths for 2,786 composers\"。")
    w("")
    w(md_table(["连接方法", "一对一对上的名字"],
               [["第 1 步：data_provenance.md 第 5.1 节的方法（key 翻成\"名 姓\"，两边都规范化）", f"{steps['step1']:,}"],
                ["第 2 步：剩下的，按作者的 firstname、surname 直接拼成\"名 姓\"再规范化", f"{steps['step2']:,}"],
                ["合计", f"**{len(conn):,}** / {len(manual):,}"]]))
    w("")
    w("第 2 步补上的都是 d' 开头的姓：阶段 1 的翻转函数把 \"Indy, Vincent d'\" 翻成 \"Vincent d'Indy\"，而人工核对表写的是 \"Vincent d' Indy\"。")
    w("")
    row = manual[manual["composer_name"].isin(un_names)]
    w(f"剩下对不上的：人工核对表 {len(un_names)} 行，曲目清单 {len(un_keys)} 位。")
    w("")
    w(md_table(["人工核对表的 composer_name", "nationality", "birth", "death"], row.values.tolist()))
    w("")
    w(f"曲目清单这边对不上的 key：{'；'.join(un_keys)}。[推测] 这是同一位：人工核对表的这一行名字一栏被写成了国籍 \"British\"，生卒年 1793-1876。脚本没有把它们连起来，后面的统计都按没连上算。")
    w("")

    # ---------------------------------------------------------------- 7
    w("## 7. 来历补充")
    w("")
    repro = load_pieces(RAW_DIR / "full_music_pieces.tsv")
    kr = per_key(repro)
    cmap = pd.read_csv(STAGE1_MAP, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    master = pd.read_csv(MASTER_PATH, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    usable = cmap[cmap["usable_for_corpus"] == "yes"][["source_key", "mb_gid"]]
    mb = usable.merge(master[["mb_gid", "nationality_approx"]], on="mb_gid", how="inner", validate="many_to_one").set_index("source_key")
    j = kr.join(mb[mb["nationality_approx"] != ""], how="inner")
    wrong = j[(j["nat"] == "British") & ~j["nationality_approx"].isin(UK_IE)].sort_values("n", ascending=False)
    assert len(wrong) == 88
    nationalities = ast.literal_eval((GM / "config.py").read_text(encoding="utf-8").split("=", 1)[1].strip())
    others = []
    n_maint = 0
    for k, r in wrong.iterrows():
        cats = wg_categories(DEMO / "wikipedias" / f"{k}.html")
        assert cats is not None, k
        word, cat = first_nationality_category(cats, nationalities)
        if word == "British" and "British English" in cat:
            n_maint += 1
        else:
            others.append([k, f"{int(r.n):,}", r.nationality_approx, word or "（没有）", cat or "（没有）"])
    assert n_maint == 78 and len(others) == 10, (n_maint, len(others))
    w("### 7.1 复现表标错 British 的 88 位里，第一个国籍词不是出自维护分类的 10 位")
    w("")
    w("方法同 data_provenance.md 第 6.1 节：按缓存 Wikipedia 页的分类顺序找第一个整词是 config.py 国籍词的分类（近似，没有跑 NLTK 词性标注）。"
      f"88 位里 {n_maint} 位出自 \"Use British English\" 这类维护分类，其余 {len(others)} 位如下 [已核对]：")
    w("")
    w(md_table(["作曲家 key", "复现表行数", "MB 的国家", "第一个国籍词", "它所在的分类"], others))
    w("")
    n_br = sum(1 for r in others if r[3] == "British")
    assert n_br == 8 and sum(1 for r in others if r[3] == "Dutch") == 2
    w(f"- {n_br} 位的 British 出自内容分类（多是 \"British emigrants to the United States\" 这类）。这些人确实和英国有关，按 MB 的国家算\"标错\"不一定是错。")
    w("- Huygens、Hellendaal 两位，这里的近似得到 Dutch，复现表写的却是 British。说明实际结果还取决于 NLTK 的词性标注（Dutch 这个词可能没有被标成形容词），这里的近似没有复现。")
    w("")

    w("### 7.2 复现表是哪一版 dataset.py 跑出来的")
    w("")
    log = git("log", "--reverse", "--format=%h|%ad|%cd|%s", "--date=iso-strict", f"{UPSTREAM_HEAD}..HEAD").strip().splitlines()
    assert len(log) == 5
    rows = []
    for line in log:
        h, ad, cd, msg = line.split("|", 3)
        num = git("show", "--numstat", "--format=", h, "--", "dataset.py").strip()
        got = tuple(int(x) for x in num.split()[:2]) if num else (0, 0)
        assert got == COMMIT_NOTES[h][0], (h, got)
        rows.append([h, ad, cd, msg, f"+{got[0]} -{got[1]}", COMMIT_NOTES[h][1]])
    w(md_table(["提交", "作者时间", "提交时间", "说明", "dataset.py 增删行", "对 dataset.py 改了什么"], rows))
    w("")
    raw_path = RAW_DIR / "full_music_pieces.tsv"
    raw_blob = git("hash-object", "--no-filters", str(raw_path)).strip()
    blobs = {c: git("rev-parse", f"{c}:{p}").strip() for c, p in (("6be70a9a", "demo_full/full_music_pieces.csv"),
                                                                  ("8fe5c332", "demo_full/full_music_pieces.csv"),
                                                                  ("HEAD", "demo_full 2026-09-16/full_music_pieces.csv"))}
    assert set(blobs.values()) == {raw_blob}
    text = (DEMO / "Category_Composers.html").read_text(encoding="utf-8", errors="replace")
    groups: dict[str, list[str]] = {}
    for m in re.finditer(r'"([^"\\]+|\\u[0-9a-fA-F]{4})":\[', text):
        k = m.group(1)
        if k in groups or k == "0":
            continue
        s = text[m.end():]
        groups[k] = s[:s.index("]")].encode("utf8").decode("unicode_escape")[1:-1].split('","')
    u_groups = {k: v for k, v in groups.items() if k.startswith("\\u")}
    az_names = {n for k, v in groups.items() if not k.startswith("\\u") for n in v}
    u_names = [n for v in u_groups.values() for n in v]
    rk = set(kr.index)
    added_pages = [os.path.basename(line.split("\t", 1)[1])[:-5] for line in git("diff", "--name-status", "6be70a9a", "8fe5c332").splitlines()
                   if line.startswith("A") and "/htmls/" in line]
    cut = raw_path.stat().st_mtime
    newer = [e.name[:-5] for e in os.scandir(DEMO / "htmls") if e.is_file() and e.stat().st_mtime > cut]
    assert set(newer) == set(added_pages)
    non_az = lambda ks: sorted(k for k in ks if not ("A" <= k[0] <= "Z"))
    na_r, na_a = non_az(rk), non_az(set(author["key"]))
    assert all(k in az_names for k in na_r)
    w("证据 [已核对]：")
    w("")
    w(f"- 复现表 raw/full_music_pieces.tsv 的修改时间是 {datetime.fromtimestamp(cut):%Y-%m-%d %H:%M:%S}（新西兰时间）。"
      f"它的内容在提交 6be70a9a、8fe5c332 和 HEAD 里是同一个 git 对象（{raw_blob[:8]}），也就是说 6be70a9a 之后没有重新生成过。")
    w(f"- 首字母不是 A 到 Z 的作曲家 key：复现表 **{len(na_r)}** 个，作者候选表 **{len(na_a)}** 个。这个数字本身说明不了问题："
      f"复现表的 {len(na_r)} 个全部在 IMSLP 作曲家页 A 到 Z 的分组里（例如 Á、Č 开头的人归在 A、C 组），不需要首字母扩展也能抓到。")
    w(f"- IMSLP 作曲家页（Category_Composers.html）里，只有靠首字母扩展才抓得到的分组有 {len(u_groups)} 个（{'、'.join(u_groups)}），共 {len(u_names)} 位作曲家。"
      f"这 {len(u_names)} 位在复现表里有 **{sum(n in rk for n in u_names)}** 位。")
    w(f"- 提交 8fe5c332 新加了 {len(added_pages)} 个作曲家页，修改时间都在 2026-09-16 00:09 到 00:10，都晚于复现表；这 {len(added_pages)} 位在复现表里有 **{sum(p in rk for p in added_pages)}** 位。htmls/ 里晚于复现表的文件正好就是这 {len(added_pages)} 个。")
    w("")
    w("结论：")
    w("")
    w("- [已核对] 复现表写出时，带重音首字母的扩展**还没有生效**：扩展专门抓的 13 位一位都不在复现表里。所以复现表不是现在 HEAD 的 dataset.py（最后修改 2026-09-16 00:09）跑出来的。")
    w("- [已核对] 复现表写出后，dataset.py 至少又改过一次（8fe5c332，+17 -3），改的是抓取名单，没有碰取国籍、生卒年和翻页的代码。")
    w("- [推测] 复现表最可能是提交 6be70a9a 的 dataset.py（或和它很接近的工作区版本）跑出来的。6be70a9a 提交于 23:57:39，比复现表晚约 3 小时，这 3 小时里工作区有没有改过，git 里看不出来。")
    w("")

    text_out = "\n".join(L) + "\n"
    assert "\u2014" not in text_out, "em dash in report"
    assert not re.search(r"\b1\d{3}\.0\b", text_out), "year with .0 in report"
    assert (GM / ".git").stat().st_mtime == git_mtime_before, "GiantMIDI .git changed during the run"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text_out, encoding="utf-8")
    assert args.out.read_text(encoding="utf-8") == text_out
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print(f"pieces {len(plist):,}, composers {plist['key'].nunique():,}, curated {len(cur):,}/{cur['key'].nunique():,}")


if __name__ == "__main__":
    main()
