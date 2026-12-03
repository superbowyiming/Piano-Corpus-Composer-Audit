"""Purpose A, a probe: were the composers with Brazilian people added to IMSLP after the GiantMIDI authors' crawl?

Read only, counts only, a probe: no existing file is changed, the frozen data (CLAUDE.md section 0) are not touched, and
the numbers do not go into the paper. The 14 frozen files are fingerprinted at the start and again at the end.

Groups (letter-by-letter keys, as in bias_imslp_nationality_2022.py): in the GiantMIDI candidate list (2026 re-run),
composers with the IMSLP nationality category Brazilian people that are not in the GiantMIDI authors' candidate list
(2022) ("new group", 907) and that are in it ("control group", 188). Threshold day 2021-11-02: the day the GiantMIDI
authors' composer table first appeared in the authors' repository (commit f00c0723); the authors' candidate list was
crawled no later than that day.

Network (only when the saved result is missing): IMSLP MediaWiki API, the earliest revision timestamp of
"Category:<key>" (prop=revisions, rvdir=newer, rvlimit=1, rvprop=timestamp; one page per request), for 40 + 40 sampled
composers; the fetcher of bias_imslp_nationality_probe.py is imported (interval, User-Agent, error rules), only its
partial-save path is redirected here. Saved in out/bias_chapter/imslp_page_dates/; when saved, the API is not contacted.

Writes only out/bias_chapter/imslp_page_dates/ (when nothing is saved there) and out/checks/imslp_page_dates_<date>.md (--out writes
elsewhere; the report of 2026-11-22 in out/bias_chapter/ is never overwritten since 2026-12-03).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import bias_imslp_nationality_full as full
import bias_imslp_nationality_probe as nprobe
from bias_data_provenance import sha8
from bias_nationality_comparison_r3 import read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import normalize_p839
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "imslp_page_dates"
RESPONSES = RAW_DIR / "responses.json"
META = RAW_DIR / "meta.json"
PARTIAL = RAW_DIR / "responses_partial.json"
REPORT = BASE_DIR / "out" / "bias_chapter" / "imslp_page_dates.md"  # the report of 2026-11-22, read by make_results_tables.py; not overwritten (2026-12-03, v20)
DEFAULT_OUT = BASE_DIR / "out" / "checks" / f"imslp_page_dates_{datetime.now():%Y-%m-%d}.md"
MAP_2022 = BASE_DIR / "out" / "stage1_composer" / "composer_map_giantmidi_authors2022.csv"

# 2026-12-03 (v20): this script's own list of the files it reads, with the fingerprints it expects. bias_imslp_nationality_full.FROZEN (the 14
# files frozen on 2026-11-21) is only checked not to change during the run: eleven of them were changed on purpose in 1f2fe7b, 00224e5, 8688f7e
# and 0aaca5d. Of these this script reads the review table (through load_reviewed_map); a full run on 2026-12-03 from the saved answers of
# 2026-11-22 gave the report of that day again, apart from fingerprints and times. The other saved answers are in PREVIOUS.
EXPECTED_INPUTS = {
    "validation/stage1_r3_review.csv": "0873bc2d",  # 076255a0 before 0aaca5d (2026-12-01, Wesly reversal; the keys of the map do not change)
    "stage1_r3_review.py": "8ee53f4b",  # 36a2b040 before 0aaca5d
    "out/stage1_composer/composer_map_giantmidi_r3.csv": "f7c38c42",
    "bias_nationality_comparison_r3.py": "89caa3e4",  # 75c73588 in v26; e43b0122 in v25; 93acf88e until 2026-12-04 (v25: class of one row of the classification table); 971a0289 until 2026-12-03 (v21: fingerprint of the classification table); 2cb75fbd before 1f2fe7b, 00224e5, 8688f7e and 0aaca5d; read is imported
    # read before without a fingerprint check
    "out/stage1_composer/composer_map_giantmidi_r2.csv": "d3ab8d0c",
    "out/stage1_composer/composer_map_giantmidi_authors2022.csv": "44105a4f",
    "out/bias_chapter/imslp_page_dates/responses.json": "39064d04",
    "out/bias_chapter/imslp_page_dates/meta.json": "4c9f9c4c",
    "out/bias_chapter/imslp_nationality_probe/meta.json": "58a84449",
    "out/bias_chapter/imslp_period_probe/meta.json": "0ae1001b",
    "bias_imslp_nationality_full.py": "d7a106e1",
    "bias_imslp_nationality_probe.py": "bc4f8c6d",
    "bias_data_provenance.py": "a1d1aa9c",
    "bias_unmatched_check.py": "98b2a895",
    "bias_wikidata_probe.py": "ac8d2847",
}
FROZEN = full.FROZEN
PREVIOUS = {"bias_imslp_nationality_2022.py": "5a34d359",  # 2026-12-03: b5d27e56 before v18, 54ca475f in v18, f76e679b in v19 (own list of inputs, MAESTRO 43; v20: default output)
            "out/bias_chapter/imslp_nationality_2022.md": "deb35b66",
            "out/bias_chapter/imslp_nationality_probe/responses.json": "a3f498a6",
            "out/bias_chapter/imslp_period_probe/responses.json": "73c5f137"}
BRAZIL = "Brazilian people"
SEED = 20261125
N_SAMPLE = 40
THRESHOLD = "2021-11-02T00:00:00Z"
TOP_B = 15
EXPECTED = {"repro_den": 27386, "den22": 18032, "br": 1095, "new": 907, "control": 188}
REPRO = "GiantMIDI 候选表（2026 年复现）"
A2022 = "GiantMIDI 作者候选表（2022）"


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths: dict[str, str]) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


class Fetcher(nprobe.Fetcher):
    def save_partial(self) -> None:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        PARTIAL.write_text(json.dumps(self.log, ensure_ascii=False), encoding="utf-8")


def fetch_or_load(keys: list[str]) -> tuple[list[dict], dict]:
    if META.exists() and RESPONSES.exists():
        meta = json.loads(META.read_text(encoding="utf-8"))
        check(meta.get("complete") is True, "存盘的 meta.json 不是完整的一次运行")
        check(meta.get("keys") == keys, "存盘的页面和这次的抽样不同，不再联网，停下等用户决定")
        meta["reused"] = True
        return json.loads(RESPONSES.read_text(encoding="utf-8")), meta
    check(not PARTIAL.exists() and not META.exists() and not RESPONSES.exists(),
          f"{RAW_DIR} 里有上次没跑完的存盘结果，等用户决定，不再联网")
    started = datetime.now(timezone.utc)
    f = Fetcher()
    for i, k in enumerate(keys, 1):
        f.get({"action": "query", "prop": "revisions", "titles": "Category:" + k, "rvdir": "newer", "rvlimit": "1",
               "rvprop": "timestamp", "format": "json"})
        if i % 20 == 0:
            print(f"  已请求 {len(f.log)} 次", flush=True)
    ended = datetime.now(timezone.utc)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    RESPONSES.write_text(json.dumps(f.log, ensure_ascii=False), encoding="utf-8")
    meta = {"complete": True, "api": nprobe.API_URL, "user_agent": nprobe.USER_AGENT, "interval_seconds": nprobe.INTERVAL,
            "started_utc": started.isoformat(timespec="seconds"), "ended_utc": ended.isoformat(timespec="seconds"),
            "n_requests": len(f.log), "n_failed": sum(1 for r in f.log if "error" in r), "keys": keys}
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["reused"] = False
    return f.log, meta


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    check(args.out.resolve() != REPORT.resolve(), "不覆盖原报告，请用别的 --out")
    run_at = datetime.now()
    before = fp(FROZEN)
    inputs = fp(EXPECTED_INPUTS)
    check(inputs == EXPECTED_INPUTS, f"输入文件的指纹不对：{ {p: v for p, v in inputs.items() if v != EXPECTED_INPUTS[p]} }")
    prev = fp(PREVIOUS)
    check(prev == PREVIOUS, f"上一轮文件的指纹不对：{ {p: v for p, v in prev.items() if v != PREVIOUS[p]} }")

    # IMSLP categories (saved)
    nlog = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
    nmeta = json.loads(nprobe.META.read_text(encoding="utf-8"))
    nmem, _, _ = nprobe.parse(nlog)
    nat_cats = sorted(t for t, m in nmem[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, "国籍分类不是 130 个")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmem[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    plog = json.loads(full.RESPONSES.read_text(encoding="utf-8"))
    pmeta = json.loads(full.META.read_text(encoding="utf-8"))
    pmem, _, _ = nprobe.parse(plog)
    periods = full.match_periods([t for t, m in pmem[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(len(periods) == 8, "时期分类不是 8 个")
    period_names = [full.short_cat(c) for c in periods]
    key_periods: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmem[c].items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(full.short_cat(c))

    # lists
    rm = load_reviewed_map("giantmidi")[0]
    repro = rm[rm["method"] != "excluded_non_person"]
    m22 = read(MAP_2022)
    keys22 = set(m22.loc[m22["method"] != "excluded_non_person", "source_key"])
    rkeys = list(repro["source_key"])
    check(len(rkeys) == EXPECTED["repro_den"] and len(keys22) == EXPECTED["den22"], f"分母不对：{len(rkeys)}、{len(keys22)}")

    # ---- B
    not22 = [k for k in rkeys if k not in keys22]
    cat_all, cat_not = Counter(), Counter()
    for k in rkeys:
        for c in key_cats.get(k, ()):
            cat_all[c] += 1
            if k not in keys22:
                cat_not[c] += 1
    top = sorted(cat_all, key=lambda c: (-cat_all[c], c))[:TOP_B]
    b_rows = [[i, c, f"{cat_all[c]:,}", f"{cat_not[c]:,}", pct(cat_not[c], cat_all[c])] for i, c in enumerate(top, 1)]
    has = [k for k in rkeys if key_cats.get(k)]
    no_cat = [k for k in rkeys if not key_cats.get(k)]
    b_summary = dict(den=len(rkeys), not22=len(not22), has=len(has), has_not22=sum(1 for k in has if k not in keys22),
                     nocat=len(no_cat), nocat_not22=sum(1 for k in no_cat if k not in keys22))
    check(BRAZIL in top, f"{BRAZIL} 不在复现表人数最多的 {TOP_B} 个分类里")

    # ---- groups and sample
    br = sorted(k for k in rkeys if BRAZIL in key_cats.get(k, ()))
    new = [k for k in br if k not in keys22]
    control = [k for k in br if k in keys22]
    check((len(br), len(new), len(control)) == (EXPECTED["br"], EXPECTED["new"], EXPECTED["control"]),
          f"组的人数不对：{len(br)}、{len(new)}、{len(control)}")
    rng = random.Random(SEED)
    s_new = sorted(rng.sample(new, N_SAMPLE))
    s_ctl = sorted(rng.sample(control, N_SAMPLE))
    keys = s_new + s_ctl

    # ---- C
    log, meta = fetch_or_load(keys)
    first: dict[str, str] = {}
    status: dict[str, str] = {}
    for rec in log:
        if "response" not in rec:
            continue
        for pg in rec["response"].get("query", {}).get("pages", {}).values():
            k = full.short_cat(pg.get("title", ""))
            if "missing" in pg:
                status[k] = "不存在"
            elif pg.get("revisions"):
                first[k] = pg["revisions"][0]["timestamp"]
                status[k] = "取到"
            else:
                status[k] = "没有版本"
    check(set(status) == set(keys), f"取到的页面和样本对不上：少 {sorted(set(keys) - set(status))}，多 {sorted(set(status) - set(keys))}")

    # ---- D
    def year_table(group: list[str]) -> Counter:
        return Counter(first[k][:4] for k in group if k in first)

    yt = {"new": year_table(s_new), "control": year_table(s_ctl)}
    years = sorted(set(yt["new"]) | set(yt["control"]))
    d_rows = [[y, yt["new"][y], yt["control"][y]] for y in years]
    d_rows.append(["不存在或没有版本", sum(1 for k in s_new if k not in first), sum(1 for k in s_ctl if k not in first)])

    def split(group: list[str]) -> tuple[int, int, int]:
        b = sum(1 for k in group if k in first and first[k] < THRESHOLD)
        a = sum(1 for k in group if k in first and first[k] >= THRESHOLD)
        return b, a, len(group) - a - b

    sp = {"new": split(s_new), "control": split(s_ctl)}
    list_rows = []
    for k in keys:
        g = "新增组" if k in set(s_new) else "对照组"
        ts = first.get(k, status[k])
        side = ("阈值日以前" if first[k] < THRESHOLD else "阈值日以后") if k in first else ""
        list_rows.append([g, k, ts, side, "; ".join(sorted(key_periods.get(k, ()), key=period_names.index))])

    after = fp(FROZEN)
    check(after == before, "冻结文件的指纹在运行中变了")
    check(fp(EXPECTED_INPUTS) == EXPECTED_INPUTS, "输入文件的指纹在运行中变了")

    # ---- report
    L: list[str] = []
    w = L.append
    w("# IMSLP 作曲家页的创建时间（用途 A，试探）")
    w("")
    w("**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，"
      "archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。** 目的：核实\"带 Brazilian people 的作曲家多是 IMSLP 后来才收进的\"这个推测。")
    w("")
    w(f"- 脚本：bias_imslp_page_dates.py（SHA-256 前 8 位 {script_sha}），运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w("")
    w("## 0. 数据来源说明")
    w("")
    w(f"- {REPRO}：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表；作曲家 key 是\"姓, 名\"，"
      f"去掉非人名后 {len(rkeys):,} 个（composer_map_giantmidi_r3.csv）。")
    w(f"- {A2022}：GiantMIDI 作者仓库的 resources/full_music_pieces.csv（上游提交 3d22a5d3，2022-01-21）；作曲家 key 用项目里的 "
      f"out/stage1_composer/composer_map_giantmidi_authors2022.csv，去掉非人名后 {len(keys22):,} 个。两张表之间逐字对 key。")
    w(f"- IMSLP 国籍分类：存盘的 out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），IMSLP API {nmeta['started_utc']} 到 {nmeta['ended_utc']}（UTC）取的；逐字对 IMSLP key。")
    w(f"- IMSLP 时期分类：存盘的 out/bias_chapter/imslp_period_probe/responses.json（73c5f137），IMSLP API {pmeta['started_utc']} 到 {pmeta['ended_utc']}（UTC）取的；逐字对 IMSLP key。")
    w(f"- IMSLP 作曲家页的创建时间：这次联网取的 \"Category:<key>\" 页最早一个版本的时间（prop=revisions、rvdir=newer、rvlimit=1、rvprop=timestamp，每次一页，只取时间），"
      f"存在 out/bias_chapter/imslp_page_dates/。")
    w(f"- 阈值日 2021-11-02：GiantMIDI 作者作曲家表最早出现在作者仓库的日期（上游提交 f00c0723）；作者候选表的抓取不会晚于这一天。比较时按 {THRESHOLD}（UTC）分：早于它算\"以前\"，等于或晚于它算\"以后\"。")
    w("")
    w("## A、E. 指纹")
    w("")
    w(md_table(["文件", "预期", "运行开始", "运行结束"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN]))
    w("")
    w(md_table(["上一轮和存盘文件", "预期", "运行时"], [[p, PREVIOUS[p], prev[p]] for p in PREVIOUS]))
    w("")
    w(md_table(["这个脚本读的文件（EXPECTED_INPUTS）", "预期", "运行时"], [[p, EXPECTED_INPUTS[p], inputs[p]] for p in EXPECTED_INPUTS]))
    w("")
    w(f"## B. {REPRO}里不在{A2022}里的作曲家（逐字对 key，不联网）")
    w("")
    bs = b_summary
    w(md_table(["范围", f"{REPRO}的作曲家", f"其中不在{A2022}里", "比例"], [
        ["全部（去掉非人名）", f"{bs['den']:,}", f"{bs['not22']:,}", pct(bs['not22'], bs['den'])],
        ["有至少一个 IMSLP 国籍分类", f"{bs['has']:,}", f"{bs['has_not22']:,}", pct(bs['has_not22'], bs['has'])],
        ["没有 IMSLP 国籍分类", f"{bs['nocat']:,}", f"{bs['nocat_not22']:,}", pct(bs['nocat_not22'], bs['nocat'])],
    ]))
    w("")
    w(f"{REPRO}里人数最多的 {TOP_B} 个 IMSLP 国籍分类（逐字对 IMSLP key；一人有几个分类就各算一次）：")
    w("")
    w(md_table(["名次", "IMSLP 国籍分类", f"{REPRO}里的人数", f"其中不在{A2022}里", "比例"], b_rows))
    w("")
    w("## C. 联网")
    w("")
    w(f"- 取法和前两轮相同（导入 bias_imslp_nationality_probe.py 的 Fetcher：GET {nprobe.API_URL}，间隔 {nprobe.INTERVAL} 秒，"
      f"User-Agent `{nprobe.USER_AGENT}`，不是 JSON 立刻停，连续两次出错停）。")
    if meta.get("reused"):
        w("- 这次运行读的是存盘结果，没有联网。联网那次：")
    w(f"- 请求 {meta['n_requests']} 次，失败 {meta['n_failed']} 次，时间 {meta['started_utc']} 到 {meta['ended_utc']}（UTC）。")
    w(f"- 抽样：random.Random({SEED})，新增组（{len(new):,} 人，按 key 排序）先抽 {N_SAMPLE} 人，同一个生成器接着从对照组（{len(control)} 人，按 key 排序）抽 {N_SAMPLE} 人。")
    w(f"- 页面状态：取到 {sum(1 for v in status.values() if v == '取到')}、不存在 {sum(1 for v in status.values() if v == '不存在')}、没有版本 {sum(1 for v in status.values() if v == '没有版本')}。")
    w("")
    w("## D. 创建时间")
    w("")
    w("新增组：带 Brazilian people、不在作者候选表（2022）里；对照组：带 Brazilian people、也在作者候选表（2022）里（都是逐字对 key）。")
    w("")
    w(f"### D.1 按创建年份数人数（IMSLP \"Category:<key>\" 页最早一个版本的年份，UTC）")
    w("")
    w(md_table(["年份", f"新增组（抽 {N_SAMPLE}）", f"对照组（抽 {N_SAMPLE}）"], d_rows))
    w("")
    w("### D.2 阈值日（2021-11-02）前后")
    w("")
    w(md_table(["", f"新增组（抽 {N_SAMPLE}）", f"对照组（抽 {N_SAMPLE}）"], [
        ["阈值日以前创建", sp["new"][0], sp["control"][0]],
        ["阈值日以后创建", sp["new"][1], sp["control"][1]],
        ["不存在或没有版本", sp["new"][2], sp["control"][2]]]))
    w("")
    w("### D.3 两组创建时间的范围（只列事实，不推断作者抓取的日期）")
    w("")
    rng_rows = []
    for g, grp in (("新增组", s_new), ("对照组", s_ctl)):
        ts = sorted(first[k] for k in grp if k in first)
        rng_rows.append([g, ts[0], ts[len(ts) // 2 - 1] + " / " + ts[len(ts) // 2], ts[-1]])
    w(md_table(["", "最早", "中位（第 20 / 21 个）", "最晚"], rng_rows))
    w("")
    w("### D.4 80 人清单")
    w("")
    w(md_table(["组别", "key（逐字对 IMSLP key）", "IMSLP 作曲家页创建时间（UTC）", "和阈值日比", "IMSLP 时期分类（逐字对 IMSLP key）"], list_rows))
    w("")
    w("## 局限")
    w("")
    w("- \"创建时间\"是现在这个页面名最早一个版本的时间。页面改过名的，历史一般跟着移动，最早版本仍是最初创建；页面删过再重建的，看到的是重建时间。没有逐个核对。")
    w("- 页面创建早于阈值日，不等于作者抓取时这个作曲家已经在 Category:For_piano 里、或已经有钢琴作品；创建晚于阈值日的，作者那次一定抓不到这一页。")
    w("- 抽样各 40 人，只是试探；key 只按名字逐字比较，没有核对是不是同一个人。")
    args.out.write_text("\n".join(L) + "\n", encoding="utf-8")
    check(fp(FROZEN) == before, "写报告之后冻结文件的指纹变了")
    print(json.dumps(dict(B=b_summary, years=yt, split=sp, status=Counter(status.values()), n_requests=meta["n_requests"]),
                     ensure_ascii=False, indent=1, default=dict))


if __name__ == "__main__":
    main()
