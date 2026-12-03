"""Purpose A, read only: IMSLP nationality categories over the GiantMIDI authors' candidate list (2022), next to the
other four lists, to tell "composers IMSLP added later" apart from "the GiantMIDI authors' selection".

Read only, no network: no existing file is changed and the frozen data (CLAUDE.md section 0) are not touched; the 14
frozen files are fingerprinted at the start and again at the end.

Five lists: the IMSLP piano table; the GiantMIDI candidate list (2026 re-run); the GiantMIDI authors' candidate list
(2022; keys from out/stage1_composer/composer_map_giantmidi_authors2022.csv); the GiantMIDI authors' composer table
(the paper of the authors says it was checked by hand; this project has not checked it and has found clear errors);
MAESTRO. The first three are matched to IMSLP keys letter by letter; the authors' composer table and MAESTRO are
matched as in bias_imslp_nationality_full.py (letter by letter first, then through the IMSLP link of the matched MB
composer; only a link to exactly one IMSLP composer category page counts). The counts of that script are re-checked.

IMSLP nationality categories: saved out/bias_chapter/imslp_nationality_probe/responses.json; IMSLP time-period
categories: saved out/bias_chapter/imslp_period_probe/responses.json. MB: read-only SELECTs, connection closed.

Writes only out/checks/imslp_nationality_2022_<date>.md (--out writes elsewhere; the report of 2026-11-22 in
out/bias_chapter/ is never overwritten since 2026-12-03).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import psycopg2

import bias_imslp_nationality_full as full
import bias_imslp_nationality_probe as nprobe
from bias_data_provenance import sha8
from bias_nationality_comparison import source_frame
from bias_nationality_comparison_r3 import NEW_MASTER, NEW_MASTER_SHA, read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import normalize_p839
from stage1_composer_alignment import DB_CONFIG
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
REPORT = BASE_DIR / "out" / "bias_chapter" / "imslp_nationality_2022.md"  # the reviewed report of 2026-11-22, read by make_results_tables.py; not overwritten (2026-12-03, v20)
DEFAULT_OUT = BASE_DIR / "out" / "checks" / f"imslp_nationality_2022_{datetime.now():%Y-%m-%d}.md"
MAP_2022 = BASE_DIR / "out" / "stage1_composer" / "composer_map_giantmidi_authors2022.csv"
CHECK_2022 = BASE_DIR / "out" / "stage1_composer" / "composer_map_giantmidi_authors2022_check.md"
JUDGMENTS = BASE_DIR / "validation" / "nationality_accuracy_judgments.csv"

# 2026-12-03 (v19): this script's own list of the files it reads, with the fingerprints it expects; bias_imslp_nationality_full.FROZEN (the
# 14 files frozen on 2026-11-21) stays as it is for the other scripts. Eleven of those 14 files were changed on purpose in 1f2fe7b, 00224e5,
# 8688f7e and 0aaca5d; the only input that changes a number here is composer_map_maestro.csv (00224e5: Paganini / Liszt credited to Liszt,
# author's decision of 2026-11-28), MAESTRO 44 -> 43. The responses.json files and bias_imslp_nationality_full.py are in PREVIOUS.
EXPECTED_INPUTS = {
    "validation/stage1_r3_review.csv": "0873bc2d",  # 076255a0 before 0aaca5d (2026-12-01, Wesly reversal)
    "stage1_r3_review.py": "8ee53f4b",  # 36a2b040 before 0aaca5d
    "out/stage1_composer/composer_map_imslp_r3.csv": "9156533d",
    "out/stage1_composer/composer_map_giantmidi_r3.csv": "f7c38c42",
    "out/stage1_composer/composer_map_manual_checked_r3.csv": "2506ccd9",
    "out/stage3_composer_r3/composer_master.csv": "1c9c6b27",  # acaf0568 before 00224e5, 8688f7e and 0aaca5d; only nationality_approx of the MAESTRO composers is read, and it is not used in the report
    "bias_nationality_comparison_r3.py": "89caa3e4",  # 75c73588 in v26; e43b0122 in v25; 93acf88e until 2026-12-04 (v25: class of one row of the classification table); 971a0289 until 2026-12-03 (v21: fingerprint of the classification table); 2cb75fbd before 1f2fe7b, 00224e5, 8688f7e and 0aaca5d; NEW_MASTER, NEW_MASTER_SHA and read are imported
    # read before without a fingerprint check
    "out/stage1_composer/composer_map_maestro.csv": "fc7ae104",  # changed in 00224e5 and 8688f7e
    "out/stage1_composer/composer_map_giantmidi_authors2022.csv": "44105a4f",
    "out/stage1_composer/composer_map_imslp_r2.csv": "ba54bb29",
    "out/stage1_composer/composer_map_giantmidi_r2.csv": "d3ab8d0c",
    "out/stage1_composer/composer_map_manual_checked.csv": "a385c4e2",
    "out/bias_chapter/imslp_nationality_probe/meta.json": "58a84449",
    "out/bias_chapter/imslp_period_probe/meta.json": "0ae1001b",
    "bias_imslp_nationality_probe.py": "bc4f8c6d",
    "bias_nationality_comparison.py": "7682bf09",
    "bias_data_provenance.py": "a1d1aa9c",
    "bias_unmatched_check.py": "98b2a895",
    "bias_wikidata_probe.py": "ac8d2847",
    "stage1_composer_alignment.py": "d466e8b8",
}
MB_REPLICATION_SEQUENCE = 190240  # the local MusicBrainz database (2026-11-04), read before without a check
FROZEN = full.FROZEN  # the 14 files; only checked not to change during the run
PREVIOUS = {
    "bias_imslp_nationality_full.py": "d7a106e1",
    "out/bias_chapter/imslp_nationality_full.md": "fb65ef95",
    "out/bias_chapter/nationality_accuracy_sample.md": "0c46cc6b",
    "out/bias_chapter/imslp_period_probe/responses.json": "73c5f137",
    "out/bias_chapter/imslp_nationality_probe/responses.json": "a3f498a6",
    "validation/nationality_accuracy_judgments.csv": "e374c915",  # not read; 9629124e before 1f2fe7b and 2222fba (explanation column only)
}
LATIN = ["Brazilian people", "Argentinian people", "Mexican people", "Cuban people", "Ecuadorian people", "Chilean people"]
BRAZIL = "Brazilian people"
ORDER = ["IMSLP", "repro", "a2022", "author", "MAESTRO"]
NAMES = {
    "IMSLP": "IMSLP 钢琴曲表",
    "repro": "GiantMIDI 候选表（2026 年复现）",
    "a2022": "GiantMIDI 作者候选表（2022）",
    "author": "GiantMIDI 作者作曲家表",
    "MAESTRO": "MAESTRO",
}
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386, "a2022": 18067 - 35, "author": 2783, "MAESTRO": 43}  # MAESTRO 44 before 00224e5 (Paganini / Liszt credited to Liszt, author's decision of 2026-11-28)
EXPECTED_HAS = {"IMSLP": 8300, "repro": 21554, "author": 2489, "MAESTRO": 43}  # MAESTRO 44 before 00224e5, as above
NO_PREVIOUS_HAS = {"a2022"}  # 2026-12-03 (v18): lists without a number of the previous round; any other missing list stops the script
EXPECTED_AUTHOR_BY = {full.MATCH_KEY: 2464, full.MATCH_LINK: 25}
EXPECTED_BRAZIL_A = {"IMSLP": 882, "repro": 1095}
TOP_REPLY = 30


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths: dict[str, str]) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


def non_person_dropped(m: pd.DataFrame) -> pd.DataFrame:
    return m[m["method"] != "excluded_non_person"].copy()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)  # 2026-12-03: v19 --out; v20 the default is a new file in out/checks/
    args = ap.parse_args()
    check(args.out.resolve() != REPORT.resolve(), "不覆盖已审的报告，请用别的 --out")
    run_at = datetime.now()
    before = fp(FROZEN)
    inputs = fp(EXPECTED_INPUTS)
    check(inputs == EXPECTED_INPUTS, f"输入文件的指纹不对：{ {p: v for p, v in inputs.items() if v != EXPECTED_INPUTS[p]} }")
    prev = fp(PREVIOUS)
    check(prev == PREVIOUS, f"上一轮文件的指纹不对：{ {p: v for p, v in prev.items() if v != PREVIOUS[p]} }")
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, "总表指纹不对")

    # ---- IMSLP categories (saved)
    nlog = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
    nmeta = json.loads(nprobe.META.read_text(encoding="utf-8"))
    nmem, _, _ = nprobe.parse(nlog)
    nat_cats = sorted(t for t, m in nmem[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, "国籍分类不是 130 个")
    names = {full.short_cat(c) for c in nat_cats}
    missing = [c for c in LATIN if c not in names]
    check(not missing, f"这些分类不在 130 个 IMSLP 国籍分类里：{missing}")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmem[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmem[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    plog = json.loads(full.RESPONSES.read_text(encoding="utf-8"))
    pmeta = json.loads(full.META.read_text(encoding="utf-8"))
    pmem, _, _ = nprobe.parse(plog)
    periods = full.match_periods([t for t, m in pmem[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(len(periods) == 8, "时期分类不是 8 个")
    period_names = [full.short_cat(c) for c in periods]
    pre1945 = set(period_names[:-1])
    key_periods: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmem[c].items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(full.short_cat(c))
    universe = set(key_cats) | key_uncl | set(key_periods)

    # ---- the five lists
    master = read(NEW_MASTER).set_index("mb_gid")
    frames: dict[str, pd.DataFrame] = {}
    for s, src in (("IMSLP", "imslp"), ("repro", "giantmidi")):
        f = non_person_dropped(load_reviewed_map(src)[0])
        f["key"], f["match"] = f["source_key"], full.MATCH_KEY
        frames[s] = f
    m22 = read(MAP_2022)
    check(len(m22) == 18067 and m22["source_key"].is_unique, f"作者候选表（2022）的对照表不是 18,067 个不重复的 key：{len(m22)}")
    f = non_person_dropped(m22)
    f["key"], f["match"] = f["source_key"], full.MATCH_KEY
    frames["a2022"] = f
    au = non_person_dropped(load_reviewed_map("manual_checked")[0])
    au["usable"] = au["usable_for_corpus"] == "yes"
    au["step1"] = au["source_split_key"].isin(universe)
    maestro = source_frame(full.MAESTRO_MAP, master)
    need = sorted(set(au.loc[~au["step1"] & au["usable"], "mb_gid"]) | set(maestro["mb_gid"]))
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT current_replication_sequence FROM musicbrainz.replication_control")
        check(cur.fetchall() == [(MB_REPLICATION_SEQUENCE,)], "本地 MB 库不是 2026-11-04 的快照")
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, f"link_type IMSLP（artist→url）不是正好一个：{lt}")
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a
                       JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link
                       JOIN musicbrainz.url u ON u.id = l.entity1
                       WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt[0][0], need))
        links = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    gid_keys: dict[str, set] = defaultdict(set)
    for g, url in links:
        tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
        if unquote(tail).startswith("Category:"):
            gid_keys[g].add(normalize_p839(tail))

    def via_link(g: str) -> str:
        ks = gid_keys.get(g, set())
        return next(iter(ks)) if len(ks) == 1 else ""

    keys, methods = [], []
    for k1, ok1, u, g in zip(au["source_split_key"], au["step1"], au["usable"], au["mb_gid"]):
        if ok1:
            keys.append(k1); methods.append(full.MATCH_KEY)
        elif u and via_link(g):
            keys.append(via_link(g)); methods.append(full.MATCH_LINK)
        else:
            keys.append(""); methods.append("")
    au["key"], au["match"] = keys, methods
    frames["author"] = au
    maestro["key"] = [via_link(g) for g in maestro["mb_gid"]]
    maestro["match"] = [full.MATCH_LINK if k else "" for k in maestro["key"]]
    frames["MAESTRO"] = maestro

    n_lists_checked = 0
    for s, f in frames.items():
        f["cats"] = f["key"].map(lambda k: sorted(key_cats.get(k, ())) if k else [])
        f["im_cat"] = f["cats"].map(bool)
        f["periods"] = f["key"].map(lambda k: sorted(key_periods.get(k, ())) if k else [])
        check(len(f) == EXPECTED_DEN[s], f"{s} 分母 {len(f)}，预期 {EXPECTED_DEN[s]}")
        n_lists_checked += 1
        check((s in EXPECTED_HAS) != (s in NO_PREVIOUS_HAS), f"{s} 没有上一轮的人数可核对，也不在 NO_PREVIOUS_HAS 里")
        if s not in NO_PREVIOUS_HAS:
            check(int(f["im_cat"].sum()) == EXPECTED_HAS[s], f"{s} 有 IMSLP 国籍分类 {int(f['im_cat'].sum())}，和上一轮的 {EXPECTED_HAS[s]} 不同")
    by = {m: int(((au["match"] == m) & au["im_cat"]).sum()) for m in EXPECTED_AUTHOR_BY}
    check(by == EXPECTED_AUTHOR_BY, f"GiantMIDI 作者作曲家表按办法分的有分类人数 {by}，和上一轮不同")

    def dist(f: pd.DataFrame) -> tuple[list, Counter, Counter]:
        a, b = Counter(), Counter()
        for cs in f["cats"]:
            for c in cs:
                a[c] += 1
                b[c] += 1 / len(cs)
        return sorted(b, key=lambda c: (-b[c], c)), a, b

    dists = {s: dist(f) for s, f in frames.items()}
    for s in ("IMSLP", "repro"):
        check(dists[s][1][BRAZIL] == EXPECTED_BRAZIL_A[s], f"{s} 带 {BRAZIL} 的人数 {dists[s][1][BRAZIL]}，和上一轮不同")
    for s, f in frames.items():
        check(abs(sum(dists[s][2].values()) - int(f["im_cat"].sum())) < 1e-6, f"{s} 按 (b) 合计不等于有分类的人数")

    # ---- C
    f22 = frames["a2022"]
    has22 = int(f22["im_cat"].sum())
    order, a, b = dists["a2022"]
    c_rows = [[i, c, f"{b[c]:,.2f}", pct(b[c], has22), f"{a[c]:,}", pct(a[c], has22)] for i, c in enumerate(order, 1)]
    c_stats = dict(den=len(f22), has=has22, multi=int((f22["cats"].map(len) > 1).sum()), ncat=len(order),
                   in_universe=int(f22["key"].isin(universe).sum()), uncl=int(f22["key"].isin(key_uncl).sum()),
                   rows=int(f22["n_rows"].astype(int).sum()))

    # ---- D
    d_has = [[NAMES[s], frames[s]["match"].replace("", pd.NA).dropna().unique().tolist(), f"{len(frames[s]):,}",
              f"{int(frames[s]['im_cat'].sum()):,}（{pct(int(frames[s]['im_cat'].sum()), len(frames[s]))}）"] for s in ORDER]
    for r in d_has:
        r[1] = "、".join(r[1])
    latin_rows = []
    for c in LATIN:
        row = [c]
        for s in ORDER:
            has = int(frames[s]["im_cat"].sum())
            bb = dists[s][2][c]
            row.append(f"{bb:,.2f}（{pct(bb, has)}）")
        latin_rows.append(row)
    latin_a = [[c] + [f"{dists[s][1][c]:,}" for s in ORDER] for c in LATIN]
    br = {s: set(frames[s].loc[frames[s]["cats"].map(lambda cs: BRAZIL in cs), "key"]) for s in ORDER}
    keys22 = set(f22["key"])
    keys_author = set(k for k in au["key"] if k)
    repro_br_in22 = br["repro"] & keys22
    repro_br_not22 = br["repro"] - keys22
    not22_pre = {k for k in repro_br_not22 if set(key_periods.get(k, ())) & pre1945}
    not22_per = Counter(p for k in repro_br_not22 for p in key_periods.get(k, ()))
    in22_per = Counter(p for k in repro_br_in22 for p in key_periods.get(k, ()))
    br22_in_author = br["a2022"] & keys_author
    imslp_br_in22 = br["IMSLP"] & keys22
    overlap = dict(repro_br=len(br["repro"]), repro_in22=len(repro_br_in22), repro_not22=len(repro_br_not22),
                   not22_pre=len(not22_pre), not22_nopre=len(repro_br_not22) - len(not22_pre),
                   br22=len(br["a2022"]), br22_in_author=len(br22_in_author), imslp_br=len(br["IMSLP"]), imslp_in22=len(imslp_br_in22),
                   br22_in_repro=len(br["a2022"] & set(frames["repro"]["key"])))
    check(overlap["repro_br"] == 1095 and overlap["imslp_br"] == 882, "带 Brazilian people 的人数和上一轮不同")

    after = fp(FROZEN)
    check(after == before, "冻结文件的指纹在运行中变了")
    check(fp(EXPECTED_INPUTS) == EXPECTED_INPUTS, "输入文件的指纹在运行中变了")
    check(fp(PREVIOUS) == PREVIOUS, "上一轮文件在运行中变了")

    # ---- report
    L: list[str] = []
    w = L.append
    w("# GiantMIDI 作者候选表（2022）在 IMSLP 国籍分类下的分布（用途 A）")
    w("")
    w("**用途 A（会议论文的语料库偏差分析）。只读，不联网；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，archive/frozen_2026-11-21/），"
      "也没有改任何现有文件；这里的数字暂时不进论文。** 目的：区分\"IMSLP 后来才收进的作曲家\"和\"GiantMIDI 作者的筛选\"。")
    w("")
    w(f"- 脚本：bias_imslp_nationality_2022.py（SHA-256 前 8 位 {script_sha}），运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w("- 名单、来源分开叫；标签原样列，不合并、不改名、不翻译；几个分类分开列，不相加。")
    w("")
    w("## 0. 数据来源说明")
    w("")
    w("**五个名单（作曲家 key 都去掉非人名）：**")
    w("")
    w(f"1. {NAMES['IMSLP']}：raw/imslp_piano_solo.csv，用户用 imslp_crawler.py 经 IMSLP API 从 Category:For_piano 抓的，"
      f"文件最后写入 2026-10-14 18:08（+13:00）。key 是 IMSLP 作曲家分类页名，{EXPECTED_DEN['IMSLP']:,} 个。逐字对 IMSLP key。")
    w(f"2. {NAMES['repro']}：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表。key 是\"姓, 名\"，"
      f"{EXPECTED_DEN['repro']:,} 个。逐字对 IMSLP key。")
    w(f"3. {NAMES['a2022']}：GiantMIDI 作者在仓库里发布的 resources/full_music_pieces.csv（上游提交 3d22a5d3，2022-01-21；144,079 行），"
      f"CLAUDE.md 里叫\"作者候选表（2022）\"。**这次用的是项目里的 out/stage1_composer/composer_map_giantmidi_authors2022.csv 的作曲家 key**"
      f"（stage1_giantmidi_authors.py 2026-11-18 从外部 GiantMIDI 文件夹的原文件读出，读法和复现表相同，key 是\"姓, 名\"；18,067 个，"
      f"去掉 35 个非人名后 {c_stats['den']:,} 个，和 composer_map_giantmidi_authors2022_check.md 的口径相同）；没有再读外部文件夹。逐字对 IMSLP key。")
    w(f"4. {NAMES['author']}：raw/composers_manually_checked.csv，GiantMIDI 作者在仓库里发布的作曲家表（resources/，上游提交 3d22a5d3）。"
      f"作者论文称人工核对过；本项目没有核对过，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。去掉 3 个非人名后 {EXPECTED_DEN['author']:,} 个。"
      f"对上办法同上一轮：先用 r3 对照表的 source_split_key {full.MATCH_KEY}，再{full.MATCH_LINK}（只认正好一个分类页）。")
    w(f"5. {NAMES['MAESTRO']}：raw/maestro-v3.0.0.csv，作曲家 {EXPECTED_DEN['MAESTRO']} 位（composer_map_maestro.csv）。{full.MATCH_LINK}。")
    w("")
    w("**来源：**")
    w("")
    w(f"- IMSLP 国籍分类：Category:People by nationality 的 130 个子分类，存盘的 out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），"
      f"IMSLP API {nmeta['started_utc']} 到 {nmeta['ended_utc']}（UTC）取的。没有再联网。")
    w(f"- IMSLP 时期分类：Category:People by time period 的 8 个子分类，存盘的 out/bias_chapter/imslp_period_probe/responses.json（73c5f137），"
      f"IMSLP API {pmeta['started_utc']} 到 {pmeta['ended_utc']}（UTC）取的。没有再联网。")
    w("- MB 作曲家的 IMSLP 链接：本地 MB 库（2026-11-04 00:22 UTC 的快照），只读 SELECT；MB 配对用冻结的 r3 对照表套用复核修正表。")
    w("")
    w("## 1. 自检（都通过）")
    w("")
    w(md_table(["检查", "结果"], [
        ["14 个冻结文件运行开始、结束", "运行中没有变"],
        [f"这个脚本读的 {len(EXPECTED_INPUTS)} 个文件（EXPECTED_INPUTS）", "指纹和脚本里写的相同"],
        ["上一轮文件和判断表", "、".join(f"{p} {v}" for p, v in prev.items())],
        ["有至少一个 IMSLP 国籍分类（和上一轮相同）", "、".join(f"{NAMES[s]} {EXPECTED_HAS[s]:,}" for s in EXPECTED_HAS)],
        [f"{NAMES['author']}按办法分", f"{full.MATCH_KEY} {by[full.MATCH_KEY]:,}、{full.MATCH_LINK} {by[full.MATCH_LINK]:,}（和上一轮相同）"],
        [f"带 {BRAZIL}（(a) 人次）", f"{NAMES['IMSLP']} 882、{NAMES['repro']} 1,095（和上一轮相同）"],
        ["六个拉美分类都在 130 个 IMSLP 国籍分类里", "是"],
    ]))
    w("")
    w(f"## 2. {NAMES['a2022']}：IMSLP 国籍分类（逐字对 IMSLP key）")
    w("")
    w(f"分母 {c_stats['den']:,} 个作曲家（去掉非人名）；在已取的 IMSLP 分类成员（国籍分类、未分类、时期分类）里的 {c_stats['in_universe']:,} 个；"
      f"有至少一个 IMSLP 国籍分类的 {c_stats['has']:,} 个（{pct(c_stats['has'], c_stats['den'])}）；在 IMSLP 未分类里的 {c_stats['uncl']:,} 个；"
      f"有多个 IMSLP 国籍分类的 {c_stats['multi']:,} 个；出现的 IMSLP 国籍分类 {c_stats['ncat']} 个。"
      "(b) 有 n 个分类的每个分类算 1/n，合计等于有分类的人数；(a) 一个作曲家有几个分类就各算一次；百分比的分母是有分类的人数。按 (b) 从大到小排。")
    w("")
    w(md_table(["名次", "IMSLP 国籍分类", "(b) 人数", "(b) 占有分类者", "(a) 人次", "(a) 占有分类者"], c_rows))
    w("")
    w("## 3. 六个拉美 IMSLP 国籍分类在五个名单里（每个分类分开列，不相加）")
    w("")
    w("### 3.1 每个名单有至少一个 IMSLP 国籍分类的人数")
    w("")
    w(md_table(["名单", "怎么对上 IMSLP", "分母（全部作曲家）", "有至少一个 IMSLP 国籍分类"], d_has))
    w("")
    w("### 3.2 IMSLP 国籍分类按 (b) 的人数（括号里是占该名单有分类者的百分比）")
    w("")
    w(md_table(["IMSLP 国籍分类"] + [NAMES[s] for s in ORDER], latin_rows))
    w("")
    w("### 3.3 同上，按 (a) 的人次")
    w("")
    w(md_table(["IMSLP 国籍分类"] + [NAMES[s] for s in ORDER], latin_a))
    w("")
    w(f"## 4. 只对 {BRAZIL}（IMSLP 国籍分类）：名单之间的重叠（逐字对 key）")
    w("")
    o = overlap
    w(md_table(["问题", "人数"], [
        [f"{NAMES['repro']}里带 {BRAZIL} 的", f"{o['repro_br']:,}"],
        [f"　其中 key 也在{NAMES['a2022']}里的", f"{o['repro_in22']:,}（{pct(o['repro_in22'], o['repro_br'])}）"],
        [f"　其中 key 不在{NAMES['a2022']}里的", f"{o['repro_not22']:,}（{pct(o['repro_not22'], o['repro_br'])}）"],
        ["　　不在的人里，带 1945 年以前的 IMSLP 时期分类的", f"{o['not22_pre']:,}（{pct(o['not22_pre'], o['repro_not22'])}）"],
        ["　　不在的人里，没有 1945 年以前的 IMSLP 时期分类的", f"{o['not22_nopre']:,}"],
        [f"{NAMES['a2022']}里带 {BRAZIL} 的", f"{o['br22']:,}"],
        [f"　其中在{NAMES['author']}里的（按上一轮的对上办法得到的 key）", f"{o['br22_in_author']:,}（{pct(o['br22_in_author'], o['br22'])}）"],
        [f"　其中 key 也在{NAMES['repro']}里的", f"{o['br22_in_repro']:,}"],
        [f"{NAMES['IMSLP']}里带 {BRAZIL} 的", f"{o['imslp_br']:,}"],
        [f"　其中 key 也在{NAMES['a2022']}里的", f"{o['imslp_in22']:,}（{pct(o['imslp_in22'], o['imslp_br'])}）"],
    ]))
    w("")
    w(f"{NAMES['repro']}里带 {BRAZIL} 的人，按是否在{NAMES['a2022']}里分，再按 IMSLP 时期分类数人数（一人可以有多个时期）：")
    w("")
    w(md_table(["IMSLP 时期分类", f"key 也在{NAMES['a2022']}里（{o['repro_in22']:,} 人）", f"key 不在{NAMES['a2022']}里（{o['repro_not22']:,} 人）"],
               [[p, f"{in22_per[p]:,}", f"{not22_per[p]:,}"] for p in period_names]))
    w("")
    w("## 局限")
    w("")
    w("- key 只按名字逐字比较，同名的另一个人会被当成同一个人，写法不同的同一个人会被当成两个人；没有核对。")
    w("- IMSLP 分类是 2026-11 取的状态；2022 年作者生成候选表时，IMSLP 的分类和作曲家页可能不同，这里看不出来。")
    w("- 只取了分类的直接成员。")
    args.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    check(fp(FROZEN) == before, "写报告之后冻结文件的指纹变了")
    print(f"EXPECTED_HAS or NO_PREVIOUS_HAS checked for {n_lists_checked} lists: {list(frames)}")
    print(json.dumps(dict(C=c_stats, has={s: int(f["im_cat"].sum()) for s, f in frames.items()}, overlap=overlap,
                          latin_b={c: {s: round(dists[s][2][c], 2) for s in ORDER} for c in LATIN}), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
