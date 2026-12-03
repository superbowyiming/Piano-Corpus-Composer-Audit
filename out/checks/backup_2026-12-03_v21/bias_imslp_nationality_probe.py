"""Purpose A, a probe: IMSLP's own nationality categories next to MusicBrainz and Wikidata.

Read only, counts only, a probe: no existing file is changed, the frozen data (CLAUDE.md section 0) are not touched, and
the numbers do not go into the paper. The 14 frozen files are fingerprinted at the start and again at the end; both
must equal the fingerprints in CLAUDE.md section 0.

Usable and MB nationality: bias_nationality_comparison_r3.frame_from (imported, not changed) on the reviewed r3 maps
(stage1_r3_review.load_reviewed_map) and the frozen master, the same as the Wikidata probe.
Wikidata citizenship: the module-level results of bias_wikidata_recount.py (imported; it reads the saved
out/bias_chapter/wikidata_probe/main.json and prints its recount, which is captured and not shown).

IMSLP MediaWiki API (https://imslp.org/api.php, the entry point of the external imslp_crawler.py; that script was only
read, never run): the subcategories of Category:People by nationality, every member of each of them, and every member
of Category:People unclassified by nationality (list=categorymembers, cmtype page|subcat|file, so non-category members
are seen and counted; only namespace 14 members are people), plus prop=categoryinfo for these categories as a check.
At least 1.5 s between requests; a generic User-Agent naming the purpose only. A response that is not JSON stops the
run at once; two failed requests in a row stop it. The raw responses are saved in out/bias_chapter/imslp_nationality_probe/;
when a complete saved set exists it is read and the API is not contacted again; a partial saved set also stops the run.

Writes only: out/bias_chapter/imslp_nationality_probe/ (raw responses and metadata),
out/bias_chapter/imslp_nationality_probe.md, out/bias_chapter/imslp_nationality_probe_sample.md.
"""
from __future__ import annotations

import binascii
import contextlib
import hashlib
import io
import json
import random
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import pandas as pd
import requests

from bias_data_provenance import sha8
from bias_nationality_comparison_r3 import NEW_MASTER, NEW_MASTER_SHA, frame_from, read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import normalize_p839
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "imslp_nationality_probe"
RESPONSES = RAW_DIR / "responses.json"
META = RAW_DIR / "meta.json"
PARTIAL = RAW_DIR / "responses_partial.json"
REPORT = BASE_DIR / "out" / "bias_chapter" / "imslp_nationality_probe.md"
SAMPLE_REPORT = BASE_DIR / "out" / "bias_chapter" / "imslp_nationality_probe_sample.md"

API_URL = "https://imslp.org/api.php"
USER_AGENT = ("PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; "
              "read-only, one-off probe of IMSLP nationality categories)")
INTERVAL = 1.5
TIMEOUT = 60
LIMIT = 500
ROOT = "Category:People by nationality"
UNCLASSIFIED = "Category:People unclassified by nationality"
SEED = 20261123
SAMPLE_SIZE = 30
TOP = 25
CROSS_TOP = 12

FROZEN = {
    "validation/stage1_r3_review.csv": "076255a0",
    "out/stage1_composer/composer_map_imslp_r3.csv": "9156533d",
    "out/stage1_composer/composer_map_giantmidi_r3.csv": "f7c38c42",
    "out/stage1_composer/composer_map_manual_checked_r3.csv": "2506ccd9",
    "out/stage3_composer_r3/composer_master.csv": "acaf0568",
    "out/stage3_composer_r3/composer_master_report.md": "9595cdd6",
    "out/stage3_composer_r3/composer_not_in_master.csv": "428ffa5f",
    "out/bias_chapter/nationality_comparison_r3.md": "ae9da0e7",
    "out/bias_chapter/era_comparison.md": "81199dc0",
    "validation/manual_checked_vs_mb_review_r3.csv": "72a9d82d",
    "stage1_r3_review.py": "36a2b040",
    "stage3_composer_master_r3.py": "54a06c2d",
    "bias_nationality_comparison_r3.py": "2cb75fbd",
    "bias_era_comparison.py": "2e20a47d",
}
RECOUNT_SHA = "f72fcc4b"
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386}
EXPECTED_MB_NAT = {"IMSLP": 2830, "repro": 7454}
EXPECTED_SUPP = {"IMSLP": 1028, "repro": 2837}
EXPECTED_IMSLP_ROWS = 53825
SOURCES = (("IMSLP", "imslp"), ("repro", "giantmidi"))
SHORT = {"IMSLP": "IMSLP", "repro": "复现表"}
LABELS = {"IMSLP": "IMSLP 对照表", "repro": "复现表对照表（GiantMIDI 候选表，2026 年复现）"}


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fingerprints() -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in FROZEN}


def short_cat(title: str) -> str:
    return title[len("Category:"):] if title.startswith("Category:") else title


class Fetcher:
    """GET requests to the IMSLP API, at least INTERVAL seconds apart; every request is logged."""

    def __init__(self) -> None:
        self.log: list[dict] = []
        self.last = 0.0
        self.errors_in_row = 0

    def save_partial(self) -> None:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        PARTIAL.write_text(json.dumps(self.log, ensure_ascii=False), encoding="utf-8")

    def get(self, params: dict) -> dict:
        while True:
            wait = self.last + INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            rec = {"n": len(self.log) + 1, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "params": dict(params)}
            try:
                r = requests.get(API_URL, params=params, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
                self.last = time.monotonic()
                rec["status"] = r.status_code
                rec["content_type"] = r.headers.get("Content-Type", "")
                try:
                    data = r.json()
                except ValueError:
                    rec["error"] = "not JSON"
                    rec["body_head"] = r.text[:2000]
                    self.log.append(rec)
                    self.save_partial()
                    stop(f"第 {rec['n']} 次请求收到的不是 JSON（HTTP {r.status_code}，{rec['content_type']}），开头：{r.text[:300]!r}")
                if r.status_code != 200 or not isinstance(data, dict) or "error" in data:
                    raise RuntimeError(f"HTTP {r.status_code}; {str(data.get('error') if isinstance(data, dict) else data)[:300]}")
            except (requests.RequestException, RuntimeError) as e:
                self.last = time.monotonic()
                rec["error"] = f"{type(e).__name__}: {e}"
                self.log.append(rec)
                self.errors_in_row += 1
                print(f"  请求 {rec['n']} 出错：{rec['error']}", flush=True)
                if self.errors_in_row >= 2:
                    self.save_partial()
                    stop(f"连续两次请求出错，最后一次：{rec['error']}")
                continue
            self.errors_in_row = 0
            rec["response"] = data
            self.log.append(rec)
            return data

    def members(self, cat: str) -> list[dict]:
        params = {"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": str(LIMIT), "format": "json",
                  "cmtype": "page|subcat|file", "cmprop": "ids|title|sortkey|type", "continue": ""}
        seen, out = set(), []
        while True:
            data = self.get(params)
            ms = data.get("query", {}).get("categorymembers", [])
            new = [m for m in ms if m.get("title") and m["title"] not in seen]
            for m in new:
                seen.add(m["title"])
                out.append(m)
            cont = data.get("continue")
            if cont:
                check(bool(new), f"{cat} 翻页后没有新成员，停止以免重复请求")
                params.update(cont)
            elif len(ms) == LIMIT:  # same fallback as imslp_crawler.py: page on by the last sort key
                check(bool(new), f"{cat} 翻页后没有新成员，停止以免重复请求")
                sk = ms[-1].get("sortkey")
                check(bool(sk), f"{cat} 返回了 {LIMIT} 个成员但没有 continue，也没有 sortkey，无法安全翻页")
                try:
                    nxt = binascii.unhexlify(sk).decode("utf-8") + "\x00"
                except (binascii.Error, UnicodeDecodeError):
                    stop(f"{cat} 的 sortkey 解码失败，无法安全翻页")
                check(params.get("cmstartsortkey") != nxt, f"{cat} 的 sortkey 没有前进")
                params["cmstartsortkey"] = nxt
            else:
                return out

    def categoryinfo(self, titles: list[str]) -> None:
        for i in range(0, len(titles), 50):
            self.get({"action": "query", "prop": "categoryinfo", "titles": "|".join(titles[i:i + 50]), "format": "json"})


def fetch_or_load() -> tuple[list[dict], dict]:
    if META.exists() and RESPONSES.exists():
        meta = json.loads(META.read_text(encoding="utf-8"))
        check(meta.get("complete") is True, "存盘的 meta.json 不是完整的一次运行")
        meta["reused"] = True
        return json.loads(RESPONSES.read_text(encoding="utf-8")), meta
    check(not PARTIAL.exists() and not META.exists() and not RESPONSES.exists(),
          f"{RAW_DIR} 里有上次没跑完的存盘结果，等用户决定，不再联网")
    started = datetime.now(timezone.utc)
    f = Fetcher()
    print("联网：取国籍分类列表", flush=True)
    root = f.members(ROOT)
    cats = [m["title"] for m in root if m.get("ns") == 14]
    nat_cats = [c for c in cats if c != UNCLASSIFIED]
    for i, c in enumerate(nat_cats, 1):
        f.members(c)
        if i % 10 == 0:
            print(f"  {i}/{len(nat_cats)} 个国籍分类，已请求 {len(f.log)} 次", flush=True)
    print("联网：取未分类", flush=True)
    f.members(UNCLASSIFIED)
    f.categoryinfo([ROOT, UNCLASSIFIED] + nat_cats)
    ended = datetime.now(timezone.utc)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    RESPONSES.write_text(json.dumps(f.log, ensure_ascii=False), encoding="utf-8")
    meta = {"complete": True, "api": API_URL, "user_agent": USER_AGENT, "interval_seconds": INTERVAL,
            "started_utc": started.isoformat(timespec="seconds"), "ended_utc": ended.isoformat(timespec="seconds"),
            "n_requests": len(f.log), "n_failed": sum(1 for r in f.log if "error" in r)}
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["reused"] = False
    return f.log, meta


def parse(log: list[dict]) -> tuple[dict, dict, Counter]:
    """Members per category (title -> member dict, first seen kept) and categoryinfo per title, from the raw log."""
    members: dict[str, dict] = defaultdict(dict)
    info: dict[str, dict] = {}
    kinds: Counter = Counter()
    for rec in log:
        if "response" not in rec:
            kinds["failed"] += 1
            continue
        p, data = rec["params"], rec["response"]
        if p.get("list") == "categorymembers":
            kinds["categorymembers"] += 1
            for m in data.get("query", {}).get("categorymembers", []):
                members[p["cmtitle"]].setdefault(m["title"], m)
        elif p.get("prop") == "categoryinfo":
            kinds["categoryinfo"] += 1
            for pg in data.get("query", {}).get("pages", {}).values():
                info[pg["title"]] = pg.get("categoryinfo", {"missing": True})
    return members, info, kinds


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    run_at = datetime.now()

    # ---- A
    before = fingerprints()
    check(before == FROZEN, f"冻结文件的指纹和 CLAUDE.md 第 0 节不同：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")
    check(sha8(BASE_DIR / "bias_wikidata_recount.py") == RECOUNT_SHA, "bias_wikidata_recount.py 的指纹不对")
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA == FROZEN["out/stage3_composer_r3/composer_master.csv"], "总表指纹不对")

    # ---- B
    log, meta = fetch_or_load()
    members, info, kinds = parse(log)
    check(ROOT in members and UNCLASSIFIED in members, "存盘结果里缺少根分类或未分类")
    root_sub = [t for t, m in members[ROOT].items() if m.get("ns") == 14]
    root_other = [t for t, m in members[ROOT].items() if m.get("ns") != 14]
    nat_cats = sorted(t for t in root_sub if t != UNCLASSIFIED)
    check(all(c in members for c in nat_cats), "有国籍分类没有取到成员")
    times = [r["time_utc"] for r in log]
    gaps = []  # seconds between consecutive request start times (logged to the second)
    cat_rows = []
    for c in nat_cats + [UNCLASSIFIED]:
        ms = members[c]
        n14 = sum(1 for m in ms.values() if m.get("ns") == 14)
        n_other = len(ms) - n14
        inf = info.get(c, {})
        cat_rows.append([short_cat(c), n14, n_other, inf.get("subcats", "缺"), inf.get("pages", "缺"), inf.get("files", "缺"),
                         "一致" if inf.get("subcats") == n14 else "不一致"])
    n_info_mismatch = sum(1 for r in cat_rows if r[-1] != "一致")
    nested = sorted({(short_cat(c), short_cat(t)) for c in nat_cats + [UNCLASSIFIED] for t, m in members[c].items()
                     if m.get("ns") == 14 and (t in members or t == ROOT)})

    # ---- key -> categories
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in members[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in members[UNCLASSIFIED].items() if m.get("ns") == 14}
    nfc_cats = {unicodedata.normalize("NFC", k) for k in key_cats} | {unicodedata.normalize("NFC", k) for k in key_uncl}

    # ---- frames, Wikidata (imported recount)
    with contextlib.redirect_stdout(io.StringIO()):
        import bias_wikidata_recount as recount
    master = read(NEW_MASTER).set_index("mb_gid")
    frames = {}
    for s, src in SOURCES:
        f = frame_from(load_reviewed_map(src)[0], master)
        f["mb_nat"] = f["usable"] & (f["nat"] != "")
        f["wd_cit"] = f["source_key"].map(lambda k: any(recount.item_cit[it] for it in recount.key_items.get(k, ())))
        f["cats"] = f["source_key"].map(lambda k: sorted(key_cats.get(k, ())))
        f["im_cat"] = f["cats"].map(bool)
        f["uncl"] = f["source_key"].isin(key_uncl)
        check(len(f) == EXPECTED_DEN[s], f"{s} 分母 {len(f)}，不是 {EXPECTED_DEN[s]}")
        check(int(f["mb_nat"].sum()) == EXPECTED_MB_NAT[s], f"{s} MB 有国籍 {int(f['mb_nat'].sum())}，不是 {EXPECTED_MB_NAT[s]}")
        supp = int((~f["mb_nat"] & f["wd_cit"]).sum())
        check(supp == EXPECTED_SUPP[s], f"{s} 补充组 {supp}，不是 {EXPECTED_SUPP[s]}")
        frames[s] = f
    check(int(frames["IMSLP"]["n"].sum()) == EXPECTED_IMSLP_ROWS, "IMSLP 行数分母不是 53,825")

    # ---- C
    c_rows, c_stats = [], {}
    for s, f in frames.items():
        has, unc = f["im_cat"], f["uncl"]
        both = int((has & unc).sum())
        neither = int((~has & ~unc).sum())
        multi = int((f["cats"].map(len) > 1).sum())
        nfc_only = int(sum(1 for k, h, u in zip(f["source_key"], has, unc)
                           if not h and not u and unicodedata.normalize("NFC", k) in nfc_cats))
        check(int(has.sum()) + int(unc.sum()) - both + neither == len(f), f"{s} C 的计数加不起来")
        c_stats[s] = dict(has=int(has.sum()), unc=int(unc.sum()), both=both, neither=neither, multi=multi, nfc_only=nfc_only)
        d = len(f)
        c_rows.append([SHORT[s], f"{d:,}", f"{int(has.sum()):,}（{pct(int(has.sum()), d)}）", f"{int(unc.sum()):,}（{pct(int(unc.sum()), d)}）",
                       f"{both:,}", f"{neither:,}（{pct(neither, d)}）", f"{multi:,}", f"{nfc_only:,}"])

    # ---- D
    combos = list(product([True, False], repeat=3))
    yn = {True: "有", False: "没有"}

    def cell(f, mb, wd, im, w=None):
        mask = (f["mb_nat"] == mb) & (f["wd_cit"] == wd) & (f["im_cat"] == im)
        return int(mask.sum()) if w is None else int(f.loc[mask, w].sum())

    fi, fr = frames["IMSLP"], frames["repro"]
    rows_total = int(fi["n"].sum())
    d_rows = []
    for mb, wd, im in combos:
        a, b, c = cell(fi, mb, wd, im), cell(fr, mb, wd, im), cell(fi, mb, wd, im, "n")
        d_rows.append([yn[mb], yn[wd], yn[im], f"{a:,}（{pct(a, len(fi))}）", f"{b:,}（{pct(b, len(fr))}）", f"{c:,}（{pct(c, rows_total)}）"])
    for f in (fi, fr):
        check(sum(cell(f, *k) for k in combos) == len(f), "D 的 8 格加起来不等于分母")
    check(sum(cell(fi, *k, "n") for k in combos) == rows_total, "D 的 IMSLP 行数 8 格加起来不等于 53,825")

    def at_least(f, cols, w=None):
        mask = f[cols].any(axis=1)
        return int(mask.sum()) if w is None else int(f.loc[mask, w].sum())

    al_rows = []
    for label, cols in (("只算 MB", ["mb_nat"]), ("MB 或 Wikidata", ["mb_nat", "wd_cit"]), ("只算 IMSLP 国籍分类", ["im_cat"]),
                        ("MB 或 IMSLP 国籍分类", ["mb_nat", "im_cat"]), ("三边至少一边", ["mb_nat", "wd_cit", "im_cat"])):
        a, b, c = at_least(fi, cols), at_least(fr, cols), at_least(fi, cols, "n")
        al_rows.append([label, f"{a:,}（{pct(a, len(fi))}）", f"{b:,}（{pct(b, len(fr))}）", f"{c:,}（{pct(c, rows_total)}）"])
    three = {s: at_least(f, ["mb_nat", "wd_cit", "im_cat"]) for s, f in frames.items()}
    three_rows = at_least(fi, ["mb_nat", "wd_cit", "im_cat"], "n")

    # ---- E
    e_tables, e_stats = {}, {}
    for s, f in frames.items():
        g1 = f[f["im_cat"] & f["mb_nat"]]
        g2 = f[f["im_cat"] & ~f["mb_nat"] & ~f["wd_cit"]]
        cnt1 = Counter(c for cs in g1["cats"] for c in cs)
        cnt2 = Counter(c for cs in g2["cats"] for c in cs)
        t1 = sorted(cnt1.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]
        t2 = sorted(cnt2.items(), key=lambda kv: (-kv[1], kv[0]))[:TOP]
        rows = []
        for i in range(TOP):
            a = t1[i] if i < len(t1) else ("", "")
            b = t2[i] if i < len(t2) else ("", "")
            rows.append([i + 1, a[0], f"{a[1]:,}" if a[1] != "" else "", pct(a[1], len(g1)) if a[1] != "" else "",
                         b[0], f"{b[1]:,}" if b[1] != "" else "", pct(b[1], len(g2)) if b[1] != "" else ""])
        e_tables[s] = rows
        e_stats[s] = dict(n1=len(g1), n2=len(g2), multi1=int((g1["cats"].map(len) > 1).sum()),
                          multi2=int((g2["cats"].map(len) > 1).sum()), ncat1=len(cnt1), ncat2=len(cnt2))
    cross = {}
    for s, f in frames.items():
        g = f[f["im_cat"] & f["mb_nat"]]
        mb_top = [k for k, _ in sorted(Counter(g["nat"]).items(), key=lambda kv: (-kv[1], kv[0]))[:CROSS_TOP]]
        im_top = [k for k, _ in sorted(Counter(c for cs in g["cats"] for c in cs).items(), key=lambda kv: (-kv[1], kv[0]))[:CROSS_TOP]]
        tab = Counter((n, c) for n, cs in zip(g["nat"], g["cats"]) for c in cs)
        cross[s] = (mb_top, im_top, [[n] + [f"{tab[(n, c)]:,}" if tab[(n, c)] else "0" for c in im_top] for n in mb_top], len(g))

    # ---- F
    rng = random.Random(SEED)
    pools = {s: sorted(f.loc[f["im_cat"] & ~f["mb_nat"] & ~f["wd_cit"], "source_key"]) for s, f in frames.items()}
    pick = {"IMSLP": sorted(rng.sample(pools["IMSLP"], SAMPLE_SIZE)) if len(pools["IMSLP"]) > SAMPLE_SIZE else pools["IMSLP"]}
    pool_r = [k for k in pools["repro"] if k not in set(pick["IMSLP"])]
    pick["repro"] = sorted(rng.sample(pool_r, SAMPLE_SIZE)) if len(pool_r) > SAMPLE_SIZE else pool_r
    sample_rows = []
    for s in ("IMSLP", "repro"):
        f = frames[s].set_index("source_key")
        for k in pick[s]:
            sample_rows.append([SHORT[s], k, "; ".join(f.at[k, "cats"]), f"{int(f.at[k, 'n']):,}"])

    after = fingerprints()
    check(after == before, f"冻结文件的指纹在运行中变了：{ {p: (before[p], after[p]) for p in FROZEN if before[p] != after[p]} }")

    # ---- report
    lines: list[str] = []
    w = lines.append
    w("# IMSLP 国籍分类试探（用途 A）")
    w("")
    w("**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数、只抽查；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，"
      "archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。**")
    w("")
    w(f"- 脚本：bias_imslp_nationality_probe.py（SHA-256 前 8 位 {script_sha}），运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w("- usable 和 MB 国籍：和 Wikidata 试探相同，导入 bias_nationality_comparison_r3.frame_from，套用复核修正表的 r3 对照表，"
      f"新总表 {NEW_MASTER_SHA}。Wikidata 公民身份：导入 bias_wikidata_recount.py（{RECOUNT_SHA}）的结果，读存盘的 main.json，不联网。")
    w(f"- 自检（都通过）：分母 IMSLP {EXPECTED_DEN['IMSLP']:,}、复现表 {EXPECTED_DEN['repro']:,}；MB 有国籍 {EXPECTED_MB_NAT['IMSLP']:,}、"
      f"{EXPECTED_MB_NAT['repro']:,}；补充组（MB 没有、Wikidata 有）{EXPECTED_SUPP['IMSLP']:,}、{EXPECTED_SUPP['repro']:,}；IMSLP 行数分母 {EXPECTED_IMSLP_ROWS:,}。")
    w("")
    w("## A、G. 冻结文件的指纹")
    w("")
    w(md_table(["文件", "CLAUDE.md 第 0 节", "运行开始（A）", "运行结束（G）"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN]))
    w("")
    w("## B. 从 IMSLP 取到的分类")
    w("")
    w(f"- 入口：{API_URL}（和 imslp_crawler.py 相同；那个脚本只读了调用方式，没有运行）。请求方式：GET，list=categorymembers，"
      f"cmlimit={LIMIT}，cmtype=page|subcat|file（三种成员都取，好看见有没有不是分类的成员；只有 namespace 14 的成员算人），"
      "翻页先用 continue，没有 continue 但满 500 个时照 imslp_crawler.py 的办法用最后一个 sortkey 往下翻；最后用 prop=categoryinfo 取这些分类的成员数做核对。")
    w(f"- User-Agent：`{USER_AGENT}`（只写通用的研究用途，没有个人信息）。每次请求之间至少隔 {INTERVAL} 秒。")
    if meta.get("reused"):
        w(f"- 这次运行读的是存盘结果（out/bias_chapter/imslp_nationality_probe/），没有联网。联网那次：")
    w(f"- 请求 {meta['n_requests']} 次（categorymembers {kinds['categorymembers']} 次、categoryinfo {kinds['categoryinfo']} 次、失败 {kinds['failed']} 次），"
      f"时间 {meta['started_utc']} 到 {meta['ended_utc']}（UTC）；第一次请求 {times[0]}，最后一次 {times[-1]}。")
    w(f"- Category:People by nationality 的成员：子分类 {len(root_sub)} 个（其中国籍分类 {len(nat_cats)} 个，"
      f"{'另有' if UNCLASSIFIED in root_sub else '不含'} People unclassified by nationality），不是分类的成员 {len(root_other)} 个。")
    w(f"- 国籍分类的人（namespace 14 成员）合计 {sum(r[1] for r in cat_rows[:-1]):,} 人次，不同的 {len(key_cats):,} 个；"
      f"未分类 {cat_rows[-1][1]:,} 个；同时在国籍分类和未分类里的 {len(set(key_cats) & key_uncl):,} 个。")
    w(f"- categoryinfo 核对：{len(cat_rows)} 个分类里，取到的子分类数和 categoryinfo 的 subcats {'全部一致' if n_info_mismatch == 0 else f'有 {n_info_mismatch} 个不一致（见下表）'}。")
    w(f"- 成员里本身也是这次取过的分类的（嵌套）：{len(nested)} 个" + ("。" if not nested else "：" + "；".join(f"{a} 里有 {b}" for a, b in nested) + "。"))
    w("")
    w("每个分类的成员数（分类名去掉 \"Category:\" 前缀，其余原样）：")
    w("")
    w(md_table(["分类", "人（namespace 14）", "其他成员", "categoryinfo subcats", "categoryinfo pages", "categoryinfo files", "核对"], cat_rows))
    w("")
    w("## C. 对照表 key 有没有 IMSLP 国籍分类")
    w("")
    w("成员名去掉 \"Category:\"，其余照 Wikidata 试探的办法整理（bias_wikidata_probe.normalize_p839：网址解码、下划线换空格），"
      "和对照表 key 逐字比较，不按名字猜。最后一列只是诊断：两边都转成 NFC 后才对上的 key，不算进前面各列。")
    w("")
    w(md_table(["来源", "分母（key）", "有至少一个国籍分类", "在未分类里", "两边都在", "两边都不在", "有多个国籍分类", "NFC 后才对上（不算）"], c_rows))
    w("")
    w("## D. 和 MB、Wikidata 交叉")
    w("")
    w("MB 有国籍 = usable 且 nationality_approx 不空；Wikidata = 补充试探时的公民身份（P27）；IMSLP = 有至少一个国籍分类（未分类不算）。")
    w("")
    w(md_table(["MB 国籍", "Wikidata 公民身份", "IMSLP 国籍分类", f"IMSLP（key，分母 {len(fi):,}）", f"复现表（key，分母 {len(fr):,}）",
                f"IMSLP（行，分母 {rows_total:,}）"], d_rows))
    w("")
    w(md_table(["口径", "IMSLP（key）", "复现表（key）", "IMSLP（行）"], al_rows))
    w("")
    w("## E. IMSLP 国籍分类的分布")
    w("")
    w(f"只看有 IMSLP 国籍分类的 key。组 1：MB 有国籍；组 2：MB、Wikidata 都没有。分类名原样，不合并；一个 key 有几个分类就各算一次，"
      f"所以百分比（占该组的 key 数）加起来可以超过 100%。每组列前 {TOP} 个。")
    w("")
    for s in ("IMSLP", "repro"):
        st = e_stats[s]
        w(f"### {LABELS[s]}")
        w("")
        w(f"组 1 {st['n1']:,} 个 key（{st['ncat1']} 个不同分类，有多个分类的 {st['multi1']:,} 个）；"
          f"组 2 {st['n2']:,} 个 key（{st['ncat2']} 个不同分类，有多个分类的 {st['multi2']:,} 个）。")
        w("")
        w(md_table(["名次", "组 1 分类", "人数", "占组 1", "组 2 分类", "人数", "占组 2"], e_tables[s]))
        w("")
    w(f"### 交叉表：MB 国籍前 {CROSS_TOP} 乘 IMSLP 国籍分类前 {CROSS_TOP}")
    w("")
    w("只算 MB 有国籍、也有 IMSLP 国籍分类的 key；前 12 都在这批 key 里数；一个 key 有几个 IMSLP 分类就在几格里各算一次。")
    w("")
    for s in ("IMSLP", "repro"):
        mb_top, im_top, rows, n = cross[s]
        w(f"**{LABELS[s]}**（{n:,} 个 key）")
        w("")
        w(md_table(["MB 国籍 \\ IMSLP 分类"] + im_top, rows))
        w("")
    w("## F. 抽查样本")
    w("")
    w(f"\"MB、Wikidata 都没有，只有 IMSLP 国籍分类\"的组：IMSLP {len(pools['IMSLP']):,} 个 key，复现表 {len(pools['repro']):,} 个。"
      f"样本表在 out/bias_chapter/imslp_nationality_probe_sample.md（random.Random({SEED})，IMSLP 30 个，复现表先去掉和 IMSLP 样本同名的 key 再抽 30 个）。")
    w("")
    w("## 局限")
    w("")
    w("- IMSLP 的国籍分类是 IMSLP 编者加的，标准和 MB 的 area、Wikidata 的公民身份都不同；分类名原样列，没有对到国家，也没有判断对错。")
    w("- 只取了每个国籍分类的直接成员，没有往下展开嵌套的分类（嵌套情况见 B 节）。")
    w("- key 只按整理后的名字逐字比较；IMSLP 分类页改过名、或对照表 key 的写法和分类名不同的，算没有分类。")
    w("- 数据是联网那天 IMSLP 的状态（时间见 B 节），以后再取可能不同。")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    sl: list[str] = []
    sl.append("# IMSLP 国籍分类试探：抽查样本（用途 A）")
    sl.append("")
    sl.append("**用途 A。试探，只读；没有改冻结数据；数字不进论文。** 不再联网查别的信息。")
    sl.append("")
    sl.append(f"范围：MB 没有国籍（没配上 MB，或配上但 nationality_approx 为空）、Wikidata 没有公民身份、但有 IMSLP 国籍分类的 key："
              f"IMSLP {len(pools['IMSLP']):,} 个、复现表 {len(pools['repro']):,} 个。random.Random({SEED})：先从 IMSLP 这组（按 key 排序）抽 {SAMPLE_SIZE} 个，"
              f"再从复现表这组去掉和 IMSLP 样本同名的 key 后抽 {SAMPLE_SIZE} 个；表里按来源、key 排序。行数是这个 key 在来源表里的行数。")
    sl.append("")
    sl.append(md_table(["来源", "key", "IMSLP 国籍分类（全部）", "来源里的行数"], sample_rows))
    SAMPLE_REPORT.write_text("\n".join(sl) + "\n", encoding="utf-8")

    check(fingerprints() == FROZEN, "写报告之后冻结文件的指纹变了")
    print("完成。请求", meta["n_requests"], "次；国籍分类", len(nat_cats), "个；报告", REPORT, flush=True)
    for s in frames:
        print(s, c_stats[s], "三边至少一边", three[s], e_stats[s], "样本池", len(pools[s]))
    print("IMSLP 行 三边至少一边", three_rows)


if __name__ == "__main__":
    main()
