"""Purpose A: read-only check of MB matches against Wikidata birth years (saved probe results, no network).

Read only: no existing file is changed, the frozen data (CLAUDE.md section 0) and the review table are not touched.
The 14 frozen files and the 5 probe files are fingerprinted at the start; the frozen files again at the end.

- Key to Wikidata item: exactly as step C of bias_wikidata_probe.py (normalize_p839, exact string match).
- Wikidata birth year: the year of P569 in out/bias_chapter/wikidata_probe/main.json (literal dates only). A key with
  several birth years (several items or dates) is compared with the one closest to MB; such keys are counted.
- MB birth year: mb_birth_year of the frozen master (the same as era_comparison.md) for usable keys; for the review
  table's rejects, the MB birth year of the rejected gid (the r3 map row before the review, checked against MB).
- Usable: bias_nationality_comparison_r3.frame_from (imported, not changed) on the reviewed r3 maps.
Database: SELECT only (comment and birth year of the listed artists), read-only session, closed.
Writes exactly one file: out/bias_chapter/wikidata_birthcheck.md.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg2

from bias_data_provenance import sha8
from bias_nationality_comparison_r3 import NEW_MASTER, NEW_MASTER_SHA, frame_from, read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import FROZEN, RAW_DIR, normalize_p839, qid
from stage1_composer_alignment import DB_CONFIG
from stage1_r3_review import R3_MAPS, load_reviewed_map, read_map, read_review

BASE_DIR = Path(__file__).resolve().parent
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "wikidata_birthcheck.md"
PROBE = {
    "bias_wikidata_probe.py": "ac8d2847",
    "out/bias_chapter/wikidata_probe.md": "6e1d9e7f",
    "out/bias_chapter/wikidata_probe_sample.md": "b7984e31",
    "out/bias_chapter/wikidata_probe/main.json": "e8f72d8c",
    "out/bias_chapter/wikidata_probe/sample_labels.json": "944655f2",
}
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386}
EXPECTED_USABLE = {"IMSLP": 3069, "repro": 8119}
EXPECTED_REJECTS = {"IMSLP": 35, "repro": 73}
SRC = {"IMSLP": "imslp", "repro": "giantmidi"}
LABELS = {"IMSLP": "IMSLP", "repro": "GiantMIDI 候选表（2026 年复现）"}
SHORT = {"IMSLP": "IMSLP", "repro": "复现表"}
BINS = ["相同", "差 1 到 2 年", "差 3 到 10 年", "差 10 年以上"]


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


def bin_of(d: int) -> str:
    return BINS[0] if d == 0 else BINS[1] if d <= 2 else BINS[2] if d <= 10 else BINS[3]


def wd_year(value: str) -> int | None:
    m = re.match(r"^(-?\d{1,4})-", value)
    return int(m.group(1)) if m else None


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    run_at = datetime.now()

    # ---- A
    before = fp(FROZEN)
    check(before == FROZEN, f"冻结文件的指纹和 CLAUDE.md 第 0 节不同：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")
    probe = fp(PROBE)
    check(probe == PROBE, f"试探文件的指纹不同：{ {p: v for p, v in probe.items() if v != PROBE[p]} }")

    # ---- Wikidata (saved main query, same reading as the probe)
    data = json.loads((RAW_DIR / "main.json").read_text(encoding="utf-8"))
    item_p839, item_birth = defaultdict(set), defaultdict(set)
    for b in data["results"]["bindings"]:
        it = qid(b["item"]["value"])
        item_p839[it].add(b["imslp"]["value"])
        if "dob" in b and b["dob"]["type"] == "literal":
            y = wd_year(b["dob"]["value"])
            if y is not None:
                item_birth[it].add(y)
    check(len(data["results"]["bindings"]) == 21200 and len(item_p839) == 17794, "main.json 的行数或条目数和试探不同")
    key_items = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            key_items[normalize_p839(v)].add(it)

    def wd_births(key: str) -> list[int]:
        return sorted({y for it in key_items.get(key, ()) for y in item_birth[it]})

    # ---- usable keys
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, "新总表指纹不对")
    master = read(NEW_MASTER).set_index("mb_gid")
    frames = {}
    for s in SRC:
        f = frame_from(load_reviewed_map(SRC[s])[0], master)
        check(len(f) == EXPECTED_DEN[s] and int(f["usable"].sum()) == EXPECTED_USABLE[s], f"{s} 的分母或 usable 不对")
        u = f[f["usable"]].copy()
        u["mb_birth"] = [master.at[g, "mb_birth_year"] for g in u["mb_gid"]]
        check((u["mb_birth"] == u["mb_birth_year"]).all(), f"{s} 对照表的 MB 出生年和总表不同")
        frames[s] = u

    # ---- C
    c_counts, c_method, c_extra, c_rest, c_multi, c_far = {}, {}, {}, {}, {}, []
    for s, u in frames.items():
        cnt, by_m = Counter(), defaultdict(Counter)
        extra = rest = multi = 0
        for _, r in u.iterrows():
            wb = wd_births(r["source_key"])
            if not wb:
                rest += 1
                continue
            if not r["mb_birth"]:
                extra += 1
                continue
            mb = int(r["mb_birth"])
            best = min(wb, key=lambda y: (abs(y - mb), y))
            multi += len(wb) > 1
            bn = bin_of(abs(best - mb))
            cnt[bn] += 1
            by_m[r["method"]][bn] += 1
            if bn == BINS[3]:
                c_far.append({"source": s, "key": r["source_key"], "method": r["method"], "gid": r["mb_gid"], "name": r["mb_name_latin"],
                              "mb_years": f"{r['mb_birth_year']}-{r['mb_death_year']}", "items": sorted(key_items[r["source_key"]], key=lambda q: int(q[1:])),
                              "wd": best, "diff": abs(best - mb), "n": int(r["n"])})
        check(sum(cnt.values()) + extra + rest == len(u), f"{s} 的分档加起来不等于 usable")
        c_counts[s], c_method[s], c_extra[s], c_rest[s], c_multi[s] = cnt, by_m, extra, rest, multi

    # ---- D
    review = read_review()
    rej = review[review["action"] == "reject"]
    d_counts, d_rows, d_info = {}, [], {}
    for s in SRC:
        rs = rej[rej["source"] == SRC[s]]
        check(len(rs) == EXPECTED_REJECTS[s], f"{s} 的 reject 是 {len(rs)} 行，应是 {EXPECTED_REJECTS[s]}")
        raw = read_map(R3_MAPS[SRC[s]]).set_index("source_key")
        cnt = Counter()
        no_wd = no_mb = multi = 0
        for _, x in rs.iterrows():
            r = raw.loc[x["key"]]
            check(r["mb_gid"] == x["mb_gid"], f"{s} {x['key']} 在 r3 对照表里的 gid 和复核修正表不同")
            wb = wd_births(x["key"])
            if not wb:
                no_wd += 1
                continue
            if not r["mb_birth_year"]:
                no_mb += 1
                continue
            mb = int(r["mb_birth_year"])
            best = min(wb, key=lambda y: (abs(y - mb), y))
            multi += len(wb) > 1
            bn = bin_of(abs(best - mb))
            cnt[bn] += 1
            if bn != BINS[3]:
                d_rows.append({"source": s, "key": x["key"], "method": r["method"], "gid": x["mb_gid"], "name": r["mb_name_latin"],
                               "mb_years": f"{r['mb_birth_year']}-{r['mb_death_year']}", "items": sorted(key_items[x["key"]], key=lambda q: int(q[1:])),
                               "wd": best, "diff": abs(best - mb), "n": int(r["n_rows"]), "reason": x["reason"], "mb_birth": r["mb_birth_year"]})
        d_counts[s] = cnt
        d_info[s] = (len(rs), no_wd, no_mb, multi)

    # ---- MB comment (and birth year check) for the listed artists
    gids = sorted({r["gid"] for r in c_far + d_rows})
    comments, births = {}, {}
    if gids:
        conn = psycopg2.connect(**DB_CONFIG)
        try:
            conn.set_session(readonly=True, autocommit=True)
            cur = conn.cursor()
            cur.execute("SELECT gid::text, comment, begin_date_year FROM musicbrainz.artist WHERE gid = ANY(%s::uuid[])", (gids,))
            for g, c, by in cur.fetchall():
                comments[g], births[g] = c or "", "" if by is None else str(int(by))
        finally:
            conn.close()
        check(set(comments) == set(gids), "有 gid 在库里找不到")
        for r in d_rows:
            check(births[r["gid"]] == r["mb_birth"], f"{r['key']} 被 reject 的 MB 作曲家的出生年和库里不同")

    # ---- F
    after = fp(FROZEN)
    check(after == before, "冻结文件的指纹在运行中变了")

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# Wikidata 出生年核对：MB 配对准不准")
    w("")
    w("**服务于用途 A（语料库偏差分析）。只读核对：没有改冻结数据（CLAUDE.md 第 0 节），没有改复核修正表，没有联网（只读存盘的 out/bias_chapter/wikidata_probe/main.json）。**")
    w("")
    w(f"- 脚本：bias_wikidata_birthcheck.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {run_at:%Y-%m-%d %H:%M}。")
    w("- key 和 Wikidata 条目的对应和 wikidata_probe.md 第 2 节完全相同（P839 网址解码、下划线换空格、去掉 Category: 后逐字比较）。")
    w("- Wikidata 出生年是 P569 的年份（只用有具体日期的值，\"unknown value\" 不算）。一个 key 有几个出生年（几个条目或几个日期）时，取和 MB 最接近的那个。")
    w("- MB 出生年：usable 的 key 用冻结的新总表的 mb_birth_year（和 era_comparison.md 相同）；复核修正表 reject 的 key 用被 reject 的那位 MB 作曲家（复核修正表的 mb_gid）的出生年，"
      "取自 r3 对照表套用复核修正表之前的那一行，并和数据库核对过。")
    w("- usable：导入 bias_nationality_comparison_r3.py 的 frame_from（没有改它），口径和 nationality_comparison_r3.md 相同。")
    w("- 分档按两个出生年之差的绝对值：相同（0）；差 1 到 2 年；差 3 到 10 年；差 10 年以上（大于 10）。")
    w("- MB comment 用数据库只读查询（只 SELECT，用完关闭）。")
    w("")
    w("## 0. 指纹（A 和 F）")
    w("")
    w(md_table(["文件", "应是", "开始（A）", "结束（F）"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN] + [[p, PROBE[p], probe[p], "（不检查）"] for p in PROBE]))
    w("")
    w("## 1. 核对一：usable 的 MB 配对（C）")
    w("")
    rows = []
    for s in SRC:
        n = sum(c_counts[s].values())
        rows.append([LABELS[s], f"{len(frames[s]):,}", f"{n:,}"] + [f"{c_counts[s][b]:,}（{pct(c_counts[s][b], n)}）" for b in BINS] + [f"{c_extra[s]:,}", f"{c_rest[s]:,}"])
    w(md_table(["来源", "usable", "能比较的", *BINS, "Wikidata 有出生年、MB 没有", "没对上 Wikidata 或 Wikidata 没有出生年"], rows))
    w("")
    w("\"能比较的\" = usable、MB 那位有出生年、key 对上 Wikidata 条目且有出生年。三列加起来等于 usable。"
      + "；".join(f"{LABELS[s]}能比较的 key 里有几个 Wikidata 出生年的 {c_multi[s]} 个" for s in SRC) + "。")
    w("")
    w("**读这张表要注意：** method 是 imslp_url 的配对，MB 和 Wikidata 都是用 IMSLP 作曲家页作键连上的，两边一致不等于独立的旁证（MB 的 IMSLP 链接和 Wikidata 的 P839 可能出自同一来源）。"
      "例子见第 3.2 节：Höller, Georg 这一页，Wikidata 也把 P839 挂在 1907 年生的 Karl Höller 条目上，和 MB 的错一样。按名字配上的 method（sort_name、name、alias、r2_rule1、r2_rule2）的比较更有参考价值。")
    w("")
    for i, s in enumerate(SRC, 1):
        w(f"### 1.{i} {LABELS[s]}：按 method")
        w("")
        rows = []
        for m, c in sorted(c_method[s].items(), key=lambda kv: -sum(kv[1].values())):
            n = sum(c.values())
            rows.append([m, f"{n:,}"] + [f"{c[b]:,}（{pct(c[b], n)}）" for b in BINS])
        w(md_table(["method", "能比较的", *BINS], rows))
        w("")
    w("## 2. 核对二：复核修正表 reject 的配对（D）")
    w("")
    rows = []
    for s in SRC:
        n_rej, no_wd, no_mb, multi = d_info[s]
        n = sum(d_counts[s].values())
        rows.append([LABELS[s], f"{n_rej}", f"{n}"] + [f"{d_counts[s][b]}" for b in BINS] + [f"{no_wd}", f"{no_mb}"])
    w(md_table(["来源", "reject 的 key", "能比较的", *BINS, "没对上 Wikidata 或 Wikidata 没有出生年", "被 reject 的 MB 作曲家没有出生年"], rows))
    w("")
    w("这里比较的是 Wikidata 出生年和**被 reject 掉的**那位 MB 作曲家的出生年：差距大，说明 reject 有 Wikidata 的旁证；差距小，说明 Wikidata 那位和被 reject 的 MB 那位出生年接近，值得再看（第 3.2 节）。"
      + "；".join(f"{LABELS[s]}能比较的里有几个 Wikidata 出生年的 {d_info[s][3]} 个" for s in SRC) + "。")
    w("")

    head = ["#", "来源", "key", "method", "MB 名字", "MB 生卒年", "MB comment", "Wikidata 条目 ID", "Wikidata 出生年", "差距", "行数"]
    w(f"## 3.1 核对一里差 10 年以上的 key（{len(c_far)} 个，全部）")
    w("")
    c_far.sort(key=lambda r: (list(SRC).index(r["source"]), -r["diff"], r["key"]))
    w(md_table(head, [[i, SHORT[r["source"]], r["key"], r["method"], r["name"], r["mb_years"], comments.get(r["gid"], ""), "；".join(r["items"]), r["wd"], r["diff"], f"{r['n']:,}"]
                      for i, r in enumerate(c_far, 1)]))
    w("")
    w(f"## 3.2 核对二里差 10 年以内的 key（{len(d_rows)} 个，全部）")
    w("")
    d_rows.sort(key=lambda r: (list(SRC).index(r["source"]), -r["diff"], r["key"]))
    w(md_table(head + ["复核修正表的 reason"], [[i, SHORT[r["source"]], r["key"], r["method"], r["name"], r["mb_years"], comments.get(r["gid"], ""), "；".join(r["items"]), r["wd"], r["diff"], f"{r['n']:,}", r["reason"]]
                                              for i, r in enumerate(d_rows, 1)]))
    w("")
    text = "\n".join(L) + "\n"
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    OUT_FILE.write_text(text, encoding="utf-8")
    check(fp(FROZEN) == FROZEN, "写报告之后冻结文件的指纹变了")
    print(f"wrote {OUT_FILE}; script {script_sha}")
    for s in SRC:
        print(s, dict(c_counts[s]), "extra", c_extra[s], "rest", c_rest[s], "| D", dict(d_counts[s]), d_info[s])
    print("far", len(c_far), "d_near", len(d_rows))


if __name__ == "__main__":
    main()
