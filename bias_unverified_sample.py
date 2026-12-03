"""Purpose A: matches whose years cannot be checked, listed and sampled for review (lists only, no match is changed).

Maps are the ones of the paper's final version (2026-11-20): the three r3 maps with validation/stage1_r3_review.csv applied
(stage1_r3_review.load_reviewed_map); MAESTRO's map only to show other sources. Unit: source key, non-person keys excluded.
Scope: usable_for_corpus = yes, method is neither imslp_url nor r3_review_accept, and the years cannot be checked:
- IMSLP: MB has no birth year, or not one work year can be parsed (stage 1 first_year on raw/imslp_piano_solo.csv)
- GiantMIDI candidate list (2026 re-run) and the authors' manually checked table: the source has no birth year
  ("unknown" or empty; parsed as in bias_era_comparison.py), or MB has no birth year
(1) counts by source and method; (2) a simple random sample of 30 per source (all when fewer), seed 20261121.
Read only: the maps, raw/imslp_piano_solo.csv, raw/full_music_pieces.tsv, raw/composers_manually_checked.csv and the local
MusicBrainz database (read-only session, SELECT only, closed). Writes exactly one file:
out/checks/unverified_matches_sample_<date>.md (--out writes elsewhere; the reviewed report out/bias_chapter/unverified_matches_sample.md and other existing files are refused).
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg2

from bias_data_provenance import load_tsv, sha8
from bias_era_comparison import parse_birth
from bias_era_year_mismatch import link_type_id
from bias_unmatched_audit import artist_counts
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import DB_CONFIG, first_year, imslp_key_from_url, normalize
from stage1_r3_review import EXPECTED_USABLE, REVIEW_SHA, load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
RAW_IMSLP = BASE_DIR / "raw" / "imslp_piano_solo.csv"
RAW_REPRO = BASE_DIR / "raw" / "full_music_pieces.tsv"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "unverified_matches_sample.md"  # the reviewed report; not overwritten (2026-12-03, v21)
DEFAULT_OUT = BASE_DIR / "out" / "checks" / f"unverified_matches_sample_{datetime.now():%Y-%m-%d}.md"

SEED = 20261121
SAMPLE_SIZE = 30
EXCLUDED_METHODS = {"imslp_url", "r3_review_accept"}
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386, "manual": 2783}
EXPECTED_USABLE_KEYS = {"IMSLP": EXPECTED_USABLE["imslp"][0], "repro": EXPECTED_USABLE["giantmidi"][0], "manual": EXPECTED_USABLE["manual_checked"][0]}
LABELS = {"IMSLP": "IMSLP", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表", "MAESTRO": "MAESTRO"}
SHORT = {"IMSLP": "IMSLP", "repro": "复现表", "manual": "人工核对表", "MAESTRO": "MAESTRO"}


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)  # v21: the default is a new file in out/checks/
    args = ap.parse_args()
    check(args.out.resolve() != OUT_FILE.resolve() and (args.out.resolve() == DEFAULT_OUT.resolve() or not args.out.exists()),
          "不覆盖已有的报告，请用别的 --out")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    started = datetime.now()

    maps = {"IMSLP": load_reviewed_map("imslp")[0], "repro": load_reviewed_map("giantmidi")[0],
            "manual": load_reviewed_map("manual_checked")[0], "MAESTRO": read(STAGE1 / "composer_map_maestro.csv")}
    frames = {}
    for s, m in maps.items():
        f = m[m["method"] != "excluded_non_person"].copy()
        f["usable"] = f["usable_for_corpus"] == "yes"
        frames[s] = f
    for s in EXPECTED_DEN:
        check(len(frames[s]) == EXPECTED_DEN[s] and int(frames[s]["usable"].sum()) == EXPECTED_USABLE_KEYS[s],
              f"{s} 的分母或 usable 不对：{len(frames[s])}、{int(frames[s]['usable'].sum())}")

    # ---- source years
    imslp_raw = pd.read_csv(RAW_IMSLP, dtype=str, encoding="utf-8-sig").fillna("")
    imslp_raw["fy"] = imslp_raw["Year"].map(first_year)
    yrs = imslp_raw.dropna(subset=["fy"]).groupby("Composer")["fy"]
    imf = frames["IMSLP"]
    imf["earliest"], imf["latest"] = imf["source_key"].map(yrs.min()), imf["source_key"].map(yrs.max())
    check((imf["earliest"].fillna(-1).astype(int).astype(str).replace("-1", "") == imf["src_year_first_min"]).all(), "IMSLP 最早作品年份和对照表不同")
    imf["src_years"] = [f"作品 {int(a)}-{int(b)}" if pd.notna(a) else "作品没有年份" for a, b in zip(imf["earliest"], imf["latest"])]
    repro_raw = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, encoding="utf-8")
    repro_raw["key"] = repro_raw["surname"].fillna("") + ", " + repro_raw["firstname"].fillna("")
    for col in ("birth", "death"):
        v = repro_raw.groupby("key")[col].agg(lambda x: sorted(set(x.fillna(""))))
        check(int((v.map(len) > 1).sum()) == 0, f"复现表同一个 key 的 {col} 不止一个值")
        frames["repro"][f"src_{col}_text"] = frames["repro"]["source_key"].map(v.map(lambda x: x[0]))
    manual_raw = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda c: c.str.strip())
    check(list(maps["manual"]["source_key"]) == list(manual_raw["composer_name"]), "人工核对表 r3 对照表和原表不是逐行对应")
    by_name = manual_raw.set_index("composer_name")
    for col in ("birth", "death"):
        frames["manual"][f"src_{col}_text"] = frames["manual"]["source_key"].map(by_name[col])
    for s in ("repro", "manual"):
        f = frames[s]
        check(f["src_birth_text"].notna().all(), f"{s} 有 key 在原表里找不到")
        f["src_birth"] = f["src_birth_text"].map(lambda v: parse_birth(v)[0])
        f["src_years"] = f["src_birth_text"] + "-" + f["src_death_text"]

    # ---- scope
    scope, why = {}, {}
    for s in ("IMSLP", "repro", "manual"):
        f = frames[s]
        base = f["usable"] & ~f["method"].isin(EXCLUDED_METHODS)
        no_mb = f["mb_birth_year"] == ""
        no_src = f["earliest"].isna() if s == "IMSLP" else f["src_birth"].isna()
        sel = f[base & (no_mb | no_src)].copy()
        sel["why"] = ["两边都没有" if a and b else ("MB 没有出生年" if a else ("作品一个年份都解析不出" if s == "IMSLP" else "来源没有出生年"))
                      for a, b in zip(no_mb[sel.index], no_src[sel.index])]
        scope[s] = sel.sort_values("source_key")
        why[s] = (int(base.sum()), Counter(sel["why"]))

    samples = {}
    for s, sel in scope.items():
        keys = list(sel["source_key"])
        pick = sorted(random.Random(SEED).sample(keys, SAMPLE_SIZE)) if len(keys) > SAMPLE_SIZE else keys
        samples[s] = sel.set_index("source_key").loc[pick].reset_index()

    # ---- MB facts for the sampled rows
    ids = sorted({int(x) for df in samples.values() for x in df["mb_artist_id"]})
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        composer_type = link_type_id(cur, "composer", "artist", "work")
        imslp_type = link_type_id(cur, "IMSLP", "artist", "url")
        counts = artist_counts(cur, ids, composer_type) if ids else {}
        cur.execute("SELECT la.entity0, u.url FROM musicbrainz.l_artist_url la JOIN musicbrainz.url u ON u.id = la.entity1 "
                    "JOIN musicbrainz.link l ON l.id = la.link WHERE l.link_type = %s AND la.entity0 = ANY(%s)", (imslp_type, ids))
        links = defaultdict(list)
        for a, url in cur.fetchall():
            links[a].append(url)
    finally:
        conn.close()

    def imslp_cell(artist_id: int, key: str) -> str:
        urls = links.get(artist_id, [])
        if not urls:
            return "没有"
        targets = [imslp_key_from_url(u) for u in urls]
        if any(normalize(t) == normalize(key) for t in targets):
            return "有，指向这个 key"
        return "有，指向别处：" + "；".join(t or u for t, u in zip(targets, urls))

    usable_by_gid = defaultdict(list)
    for s, f in frames.items():
        for _, r in f[f["usable"]].iterrows():
            yr = r["src_years"] if s != "MAESTRO" else "没有年份"
            usable_by_gid[r["mb_gid"]].append((s, r["source_key"], yr))

    def others(source: str, gid: str) -> str:
        hits = [f"{SHORT[s]}：{k}（{y}）" for s, k, y in usable_by_gid[gid] if s != source]
        return "；".join(hits) if hits else "（没有）"

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 无法核对年份的配对：人数和随机样本")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 只列不改：这份报告不改任何配对，清单给聊天里的 Claude 审。对照表是论文用的最终版本"
      "（2026-11-20：三张 r3 对照表套用复核修正表），和 out/bias_chapter/nationality_comparison_r3.md、era_comparison.md 相同；单位是作曲家 key，排除非人名。")
    w("")
    w(f"- 脚本：bias_unverified_sample.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {started:%Y-%m-%d %H:%M}。复核修正表 SHA-256 前 8 位 {REVIEW_SHA}。")
    w("- 范围：usable 的配对，method 不是 imslp_url 也不是 r3_review_accept，而且年份无法核对："
      "IMSLP 指 MB 没有出生年，或作品一个年份都解析不出（阶段 1 的 first_year）；复现表、人工核对表指来源没有出生年（\"unknown\" 或空；解析和年代对比第 3 节相同），或 MB 没有出生年。"
      "MAESTRO 没有年份可比，不在范围里，只在\"其他来源\"一列出现。")
    w("- method 按字面排除 imslp_url；imslp_url_ambiguous（同样靠 IMSLP 链接配上，只是有几个候选）不是 imslp_url，所以留在范围里，单独计数。")
    w(f"- 随机样本：每个来源在范围内的 key 按名字排序后，用 random.Random({SEED}).sample 抽 {SAMPLE_SIZE} 个（不足 {SAMPLE_SIZE} 个就全列），再按名字排序。")
    w("- MB 作品数是 composer 关系下的作品数，录音数是署名或关系里有这位 artist 的录音数（bias_unmatched_audit.artist_counts，和 stage1_r3_report.md 的口径相同）。"
      "IMSLP 链接是 MB 里这位 artist 的 IMSLP 关系；\"指向这个 key\" 指链接里 Category: 后面的名字规范化后等于来源的 key（人工核对表用名字拆成的\"姓, 名\"）。数据库只读，用完关闭。")
    w("")

    w("## 1. 按来源和 method 的人数")
    w("")
    rows = []
    for s, sel in scope.items():
        n_base, reasons = why[s]
        for method, n in sorted(Counter(sel["method"]).items(), key=lambda kv: (-kv[1], kv[0])):
            rows.append([LABELS[s], method, n])
        rows.append([LABELS[s], "合计", len(sel)])
    w(md_table(["来源", "method", "人数"], rows))
    w("")
    rows = []
    for s, sel in scope.items():
        n_base, reasons = why[s]
        rows.append([LABELS[s], f"{EXPECTED_USABLE_KEYS[s]:,}", f"{n_base:,}", f"{len(sel):,}（{pct(len(sel), n_base)}）",
                     "；".join(f"{k} {v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))])
    w(md_table(["来源", "usable", "其中 method 不是 imslp_url、r3_review_accept", "其中年份无法核对", "原因"], rows))
    w("")

    w("## 2. 随机样本")
    w("")
    for i, (s, df) in enumerate(samples.items(), 1):
        w(f"### 2.{i} {LABELS[s]}（范围内 {len(scope[s]):,} 个，" + (f"随机抽 {len(df)} 个" if len(scope[s]) > SAMPLE_SIZE else f"不足 {SAMPLE_SIZE} 个，全部列出") + "）")
        w("")
        rows = []
        for j, (_, r) in enumerate(df.iterrows(), 1):
            aid = int(r["mb_artist_id"])
            _, comp, rec = counts[aid]
            link_key = r["source_split_key"] if s == "manual" else r["source_key"]
            rows.append([j, r["source_key"], r["src_years"], r["mb_name_latin"], f"{r['mb_birth_year']}-{r['mb_death_year']}", r["mb_area"] or "（空）",
                         comp, rec, r["n_rows"] if s != "manual" else "（无）", imslp_cell(aid, link_key), others(s, r["mb_gid"]), r["mb_gid"], r["method"], r["why"]])
        w(md_table(["#", "来源的名字", "来源的年份", "MB 名字", "MB 生卒年", "MB area", "MB 作品数（composer）", "MB 录音数", "n_rows",
                    "MB 的 IMSLP 链接", "其他来源", "gid", "method", "为什么无法核对"], rows))
        w("")

    text = "\n".join(L) + "\n"
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print({s: (len(v), dict(Counter(v['method']))) for s, v in scope.items()})


if __name__ == "__main__":
    main()
