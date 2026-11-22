"""Purpose A, a probe (step 2 of the IMSLP probe): IMSLP time-period categories, the full distribution of IMSLP
nationality categories over the four lists, and sampled evidence for judging the three nationality sources.

Read only, counts only, a probe: no existing file is changed, the frozen data (CLAUDE.md section 0) are not touched, and
the numbers do not go into the paper. The 14 frozen files are fingerprinted at the start and again at the end.

The four lists: the IMSLP piano table (raw/imslp_piano_solo.csv, via the IMSLP r3 map); the GiantMIDI candidate list
(2026 re-run, via the repro r3 map); the GiantMIDI authors' composer table (raw/composers_manually_checked.csv, via
composer_map_manual_checked_r3.csv; the old short name in CLAUDE.md is "人工核对表"); MAESTRO (composer_map_maestro.csv).
The three nationality sources: MB nationality (nationality_approx), Wikidata citizenship (P27), IMSLP nationality
categories. Plus the IMSLP time-period categories. Labels of different sources are never merged or renamed.

Reused, not changed: IMSLP nationality categories are read from the saved responses of bias_imslp_nationality_probe.py
(its Fetcher and parse are imported; the partial-save path is redirected to this probe's own folder); Wikidata
citizenship from bias_wikidata_recount.py (which reads out/bias_chapter/wikidata_probe/main.json); usable and MB
nationality from bias_nationality_comparison_r3.frame_from and bias_nationality_comparison.source_frame.

Network (only when the saved results are missing): IMSLP MediaWiki API for Category:People by time period, its 8
subcategories, categoryinfo, and the wikitext of the 60 sampled composer category pages; one small Wikidata query for the
English label and description of the sample-1 items (no retry). MB: read-only SELECTs (IMSLP links of artists, comments).

Writes only: out/bias_chapter/imslp_period_probe/ (raw responses and metadata), out/bias_chapter/imslp_nationality_full.md,
out/bias_chapter/nationality_accuracy_sample.md.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import psycopg2
import requests

import bias_imslp_nationality_probe as nprobe
from bias_data_provenance import sha8
from bias_nationality_comparison import source_frame
from bias_nationality_comparison_r3 import NEW_MASTER, NEW_MASTER_SHA, frame_from, read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import ENDPOINT as WD_ENDPOINT, Q_SAMPLE, USER_AGENT as WD_USER_AGENT, normalize_p839, qid
from stage1_composer_alignment import DB_CONFIG
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "imslp_period_probe"
RESPONSES = RAW_DIR / "responses.json"
META = RAW_DIR / "meta.json"
PARTIAL = RAW_DIR / "responses_partial.json"
WD_BODY = RAW_DIR / "wikidata_sample_labels.json"
WD_META = RAW_DIR / "wikidata_sample_labels_meta.json"
REPORT = BASE_DIR / "out" / "bias_chapter" / "imslp_nationality_full.md"
SAMPLE_REPORT = BASE_DIR / "out" / "bias_chapter" / "nationality_accuracy_sample.md"
MAESTRO_MAP = BASE_DIR / "out" / "stage1_composer" / "composer_map_maestro.csv"

PERIOD_ROOT = "Category:People by time period"
# keyword in the subcategory name -> IMSLP's own range (as given by the user)
PERIOD_KEYWORDS = [("Ancient", ""), ("Medieval", "476-1400"), ("Renaissance", "1400-1600"), ("Baroque", "1600-1760"),
                   ("Classical", "1730-1820"), ("Romantic", "1815-1910"), ("Early 20th century", "1900-1945"),
                   ("Modern", "1945 至今")]
SEED = 20261124
SAMPLE_SIZE = 30
TOP_REPLY = 30
TOP_E3 = 25
MISC_MAX = 300
BRAZIL = "Brazilian people"
WD_TIMEOUT = 180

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
PROBE_FILES = {
    "bias_imslp_nationality_probe.py": "bc4f8c6d",
    "out/bias_chapter/imslp_nationality_probe.md": "6063aada",
    "out/bias_chapter/imslp_nationality_probe_sample.md": "259485c9",
    "out/bias_chapter/imslp_nationality_probe/responses.json": "a3f498a6",
    "out/bias_chapter/imslp_nationality_probe/meta.json": "58a84449",
    "out/bias_chapter/wikidata_probe/main.json": "e8f72d8c",
    "bias_wikidata_recount.py": "f72fcc4b",
}
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386, "author": 2783, "MAESTRO": 44}
EXPECTED_MB_NAT = {"IMSLP": 2830, "repro": 7454}
EXPECTED_SUPP = {"IMSLP": 1028, "repro": 2837}
EXPECTED_IM_CAT = {"IMSLP": 8300, "repro": 21554}
EXPECTED_ONLY_IMSLP = {"IMSLP": 4514, "repro": 11616}
EXPECTED_ALL_THREE = {"IMSLP": 2234, "repro": 5155}

LIST_NAMES = {
    "IMSLP": "IMSLP 钢琴曲表",
    "repro": "GiantMIDI 候选表（2026 年复现）",
    "author": "GiantMIDI 作者作曲家表",
    "MAESTRO": "MAESTRO",
}
MATCH_KEY = "逐字对 IMSLP key"
MATCH_LINK = "经 MB 作曲家的 IMSLP 链接"
SRC_MB = "MB 国籍（nationality_approx）"
SRC_WD = "Wikidata 公民身份（P27）"
SRC_IM = "IMSLP 国籍分类"
SRC_PER = "IMSLP 时期分类"


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths: dict[str, str]) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


def short_cat(title: str) -> str:
    return title[len("Category:"):] if title.startswith("Category:") else title


class Fetcher(nprobe.Fetcher):
    """The probe's fetcher (interval, User-Agent, error rules, sortkey paging), saving partial results here."""

    def save_partial(self) -> None:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        PARTIAL.write_text(json.dumps(self.log, ensure_ascii=False), encoding="utf-8")


def match_periods(subcats: list[str]) -> list[str]:
    """The 8 period subcategories in PERIOD_KEYWORDS order; each keyword must match exactly one subcategory."""
    out = []
    for kw, _ in PERIOD_KEYWORDS:
        hits = [c for c in subcats if kw.casefold() in c.casefold()]
        if kw == "Classical":
            hits = [c for c in hits if "neo" not in c.casefold()]
        if len(hits) != 1:
            return []
        out.append(hits[0])
    return out if len(set(out)) == 8 and len(subcats) == 8 else []


def fetch_or_load(sample_keys: list[str]) -> tuple[list[dict], dict]:
    if META.exists() and RESPONSES.exists():
        meta = json.loads(META.read_text(encoding="utf-8"))
        check(meta.get("complete") is True, "存盘的 meta.json 不是完整的一次运行")
        check(meta.get("sample_keys") == sample_keys, "存盘的作曲家页和这次的抽样不同，不再联网，停下等用户决定")
        meta["reused"] = True
        return json.loads(RESPONSES.read_text(encoding="utf-8")), meta
    check(not PARTIAL.exists() and not META.exists() and not RESPONSES.exists(),
          f"{RAW_DIR} 里有上次没跑完的存盘结果，等用户决定，不再联网")
    started = datetime.now(timezone.utc)
    f = Fetcher()
    print("联网：取时期分类列表", flush=True)
    root = f.members(PERIOD_ROOT)
    subcats = [m["title"] for m in root if m.get("ns") == 14]
    periods = match_periods(subcats)
    if not periods:
        f.save_partial()
        stop(f"{PERIOD_ROOT} 的子分类不是预期的 8 个：{subcats}")
    for c in periods:
        f.members(c)
        print(f"  {short_cat(c)}：已请求 {len(f.log)} 次", flush=True)
    f.categoryinfo([PERIOD_ROOT] + periods)
    print("联网：取样本作曲家页原文", flush=True)
    titles = ["Category:" + k for k in sample_keys]
    for i in range(0, len(titles), 50):
        f.get({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
               "titles": "|".join(titles[i:i + 50]), "format": "json"})
    ended = datetime.now(timezone.utc)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    RESPONSES.write_text(json.dumps(f.log, ensure_ascii=False), encoding="utf-8")
    meta = {"complete": True, "api": nprobe.API_URL, "user_agent": nprobe.USER_AGENT, "interval_seconds": nprobe.INTERVAL,
            "started_utc": started.isoformat(timespec="seconds"), "ended_utc": ended.isoformat(timespec="seconds"),
            "n_requests": len(f.log), "n_failed": sum(1 for r in f.log if "error" in r), "sample_keys": sample_keys}
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["reused"] = False
    return f.log, meta


def wikidata_sample(items: list[str]) -> tuple[dict | None, dict]:
    """One small query for English label and description; on failure leave empty, never retry (the meta is saved)."""
    if WD_META.exists():
        meta = json.loads(WD_META.read_text(encoding="utf-8"))
        check(meta.get("items") == items, "存盘的 Wikidata 样本查询和这次的条目不同，不再查询，停下等用户决定")
        meta["reused"] = True
        return (json.loads(WD_BODY.read_text(encoding="utf-8")) if WD_BODY.exists() else None), meta
    query = Q_SAMPLE % " ".join(f"wd:{q}" for q in items)
    started = datetime.now(timezone.utc)
    meta = {"query": query, "endpoint": WD_ENDPOINT, "user_agent": WD_USER_AGENT, "items": items,
            "started_utc": started.isoformat(timespec="seconds")}
    data, r = None, None
    try:
        r = requests.post(WD_ENDPOINT, data={"query": query, "format": "json"},
                          headers={"User-Agent": WD_USER_AGENT, "Accept": "application/sparql-results+json"}, timeout=WD_TIMEOUT)
        meta["status"] = r.status_code
        if r.status_code == 200:
            data = r.json()
    except (requests.RequestException, ValueError) as e:
        meta["error"] = f"{type(e).__name__}: {e}"
    meta["seconds"] = round((datetime.now(timezone.utc) - started).total_seconds(), 1)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if data is not None:
        WD_BODY.write_bytes(r.content)
        meta["rows"] = len(data["results"]["bindings"])
    else:
        meta["error_body"] = r.text[:2000] if r is not None else ""
    WD_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["reused"] = False
    return data, meta


# ---- wikitext extraction (only what is written in the page; nothing inferred)
def clean_wiki(text: str) -> str:
    t = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    t = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", "", t, flags=re.S)
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[(https?://\S+)\s+([^\]]*)\]", r"\2 (\1)", t)
    t = t.replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", t).strip()


def template_fields(wikitext: str) -> dict[str, str]:
    """Top-level |Name=value fields of every template in the page (values may span lines; nested {{...}} kept whole)."""
    fields: dict[str, str] = {}
    depth, i, n = 0, 0, len(wikitext)
    cur_name, cur_val, in_field = None, [], False
    while i < n:
        two = wikitext[i:i + 2]
        if two in ("{{", "[["):
            depth += 1
            if in_field and depth > 1:
                cur_val.append(two)
            i += 2
            continue
        if two in ("}}", "]]"):
            if in_field and depth > 1:
                cur_val.append(two)
            elif in_field and depth == 1 and two == "}}":
                fields.setdefault(cur_name, "".join(cur_val))
                in_field, cur_name, cur_val = False, None, []
            depth = max(depth - 1, 0)
            i += 2
            continue
        ch = wikitext[i]
        if ch == "|" and depth == 1:
            if in_field:
                fields.setdefault(cur_name, "".join(cur_val))
            j = wikitext.find("=", i + 1)
            k = min([x for x in (wikitext.find("|", i + 1), wikitext.find("}}", i + 1)) if x != -1] or [n])
            if j != -1 and j < k:
                cur_name, cur_val, in_field = wikitext[i + 1:j].strip(), [], True
                i = j + 1
            else:
                in_field, cur_name, cur_val = False, None, []
                i += 1
            continue
        if in_field:
            cur_val.append(ch)
        i += 1
    return {k: v for k, v in fields.items() if k}


def pick(fields: dict[str, str], *names: str) -> str:
    low = {k.casefold(): v for k, v in fields.items()}
    for nm in names:
        if nm.casefold() in low and low[nm.casefold()].strip():
            return clean_wiki(low[nm.casefold()])
    return ""


def ymd(fields: dict[str, str], prefix: str) -> str:
    """'Born Year', 'Born Month', 'Born Day' written as Y-M-D (only the parts present)."""
    parts = [pick(fields, f"{prefix} {p}") for p in ("Year", "Month", "Day")]
    if not parts[0]:
        return ""
    return "-".join(p for p in parts if p)


def raw_field(fields: dict[str, str], name: str) -> str:
    """A field's text as written (whitespace collapsed, at most MISC_MAX characters), markup not removed."""
    low = {k.casefold(): v for k, v in fields.items()}
    v = re.sub(r"\s+", " ", low.get(name.casefold(), "")).strip()
    return v[:MISC_MAX] + ("…" if len(v) > MISC_MAX else "")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    run_at = datetime.now()

    # ---- A
    before = fp(FROZEN)
    check(before == FROZEN, f"冻结文件的指纹和 CLAUDE.md 第 0 节不同：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")
    probe_fp = fp(PROBE_FILES)
    check(probe_fp == PROBE_FILES, f"国籍试探或 Wikidata 存盘文件的指纹不对：{ {p: v for p, v in probe_fp.items() if v != PROBE_FILES[p]} }")
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, "总表指纹不对")

    # ---- IMSLP nationality categories (saved, not fetched again)
    nlog = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
    nmeta = json.loads(nprobe.META.read_text(encoding="utf-8"))
    nmembers, _, _ = nprobe.parse(nlog)
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, f"国籍分类不是 130 个：{len(nat_cats)}")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmembers[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}

    # ---- frames: IMSLP piano table, GiantMIDI candidate list
    with contextlib.redirect_stdout(io.StringIO()):
        import bias_wikidata_recount as recount
    master = read(NEW_MASTER).set_index("mb_gid")
    frames: dict[str, pd.DataFrame] = {}
    for s, src in (("IMSLP", "imslp"), ("repro", "giantmidi")):
        f = frame_from(load_reviewed_map(src)[0], master)
        f["key"] = f["source_key"]
        f["match"] = MATCH_KEY
        f["mb_nat"] = f["usable"] & (f["nat"] != "")
        f["wd_cit"] = f["key"].map(lambda k: any(recount.item_cit[it] for it in recount.key_items.get(k, ())))
        frames[s] = f

    # ---- GiantMIDI authors' composer table and MAESTRO
    mm = load_reviewed_map("manual_checked")[0]
    au = mm[mm["method"] != "excluded_non_person"].copy()
    au["usable"] = au["usable_for_corpus"] == "yes"
    maestro = source_frame(MAESTRO_MAP, master)
    check(len(au) == EXPECTED_DEN["author"] and len(maestro) == EXPECTED_DEN["MAESTRO"] and maestro["usable"].all(),
          f"GiantMIDI 作者作曲家表或 MAESTRO 的分母不对：{len(au)}、{len(maestro)}")

    # sample (F 1-2) is drawn before any fetching; it uses only saved data
    fi = frames["IMSLP"]
    fi["im_cat"] = fi["key"].map(lambda k: bool(key_cats.get(k)))
    pool1 = sorted(fi.loc[fi["mb_nat"] & fi["wd_cit"] & fi["im_cat"], "key"])
    pool2 = sorted(fi.loc[~fi["mb_nat"] & ~fi["wd_cit"] & fi["im_cat"], "key"])
    check(len(pool1) == EXPECTED_ALL_THREE["IMSLP"] and len(pool2) == EXPECTED_ONLY_IMSLP["IMSLP"],
          f"抽样池不对：三个都有 {len(pool1)}，只有 IMSLP 国籍分类 {len(pool2)}")
    rng = random.Random(SEED)
    s1 = rng.sample(pool1, SAMPLE_SIZE)
    s2 = rng.sample([k for k in pool2 if k not in set(s1)], SAMPLE_SIZE)
    s1, s2 = sorted(s1), sorted(s2)
    sample_keys = s1 + s2

    # ---- B: period categories (+ wikitext of the sampled pages)
    plog, pmeta = fetch_or_load(sample_keys)
    pmembers, pinfo, pkinds = nprobe.parse(plog)
    psub = [t for t, m in pmembers[PERIOD_ROOT].items() if m.get("ns") == 14]
    periods = match_periods(psub)
    check(bool(periods), f"时期分类不是预期的 8 个：{psub}")
    period_rows = []
    key_periods: dict[str, set] = defaultdict(set)
    for c, (kw, rng_txt) in zip(periods, PERIOD_KEYWORDS):
        ms = pmembers[c]
        n14 = sum(1 for m in ms.values() if m.get("ns") == 14)
        inf = pinfo.get(c, {})
        period_rows.append([short_cat(c), rng_txt, n14, len(ms) - n14, inf.get("subcats", "缺"), "一致" if inf.get("subcats") == n14 else "不一致"])
        for t, m in ms.items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(short_cat(c))
    period_names = [short_cat(c) for c in periods]
    pre1945 = set(period_names[:-1])
    modern = period_names[-1]
    check("Modern" in modern, "最后一个时期分类不是 Modern")
    wikitext: dict[str, str] = {}
    missing_pages = []
    for rec in plog:
        p = rec["params"]
        if p.get("prop") == "revisions" and "response" in rec:
            q = rec["response"].get("query", {})
            for pg in q.get("pages", {}).values():
                k = short_cat(pg.get("title", ""))
                if "missing" in pg or not pg.get("revisions"):
                    missing_pages.append(k)
                    continue
                rv = pg["revisions"][0]
                wikitext[k] = rv.get("slots", {}).get("main", {}).get("*", rv.get("*", ""))
    n_wikitext_requests = sum(1 for r in plog if r["params"].get("prop") == "revisions")
    universe = set(key_cats) | key_uncl | set(key_periods)

    # ---- C: connect the authors' table and MAESTRO
    au["key1"] = au["source_split_key"]
    au["step1"] = au["key1"].isin(universe)
    need = sorted(set(au.loc[~au["step1"] & au["usable"], "mb_gid"]) | set(maestro["mb_gid"]))
    sample_gids = sorted({g for g in fi.loc[fi["key"].isin(sample_keys) & fi["usable"], "mb_gid"]})
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, f"link_type IMSLP（artist→url）不是正好一个：{lt}")
        lt_id = lt[0][0]
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a
                       JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link
                       JOIN musicbrainz.url u ON u.id = l.entity1
                       WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt_id, need))
        links = cur.fetchall()
        cur.execute("SELECT gid::text, comment FROM musicbrainz.artist WHERE gid = ANY(%s::uuid[])", (sample_gids,))
        comments = dict(cur.fetchall())
        cur.close()
    finally:
        conn.close()
    gid_keys: dict[str, set] = defaultdict(set)
    gid_other: Counter = Counter()
    for g, url in links:
        tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
        if unquote(tail).startswith("Category:"):
            gid_keys[g].add(normalize_p839(tail))
        else:
            gid_other[g] += 1

    def via_link(g: str) -> str:
        ks = gid_keys.get(g, set())
        return next(iter(ks)) if len(ks) == 1 else ""

    c_stats = {}
    keys, methods = [], []
    for k1, s1ok, u, g in zip(au["key1"], au["step1"], au["usable"], au["mb_gid"]):
        if s1ok:
            keys.append(k1); methods.append(MATCH_KEY)
        elif u and via_link(g):
            keys.append(via_link(g)); methods.append(MATCH_LINK)
        else:
            keys.append(""); methods.append("")
    au["key"], au["match"] = keys, methods
    au_two = au[~au["step1"] & au["usable"]]
    c_stats["author"] = dict(
        den=len(au), step1=int(au["step1"].sum()), split_uncertain=int((au["split_uncertain"] != "").sum()),
        step2_try=len(au_two), step2_ok=int(sum(1 for g in au_two["mb_gid"] if via_link(g))),
        step2_none=int(sum(1 for g in au_two["mb_gid"] if not gid_keys.get(g))),
        step2_multi=int(sum(1 for g in au_two["mb_gid"] if len(gid_keys.get(g, ())) > 1)),
        no_mb=int((~au["step1"] & ~au["usable"]).sum()),
        step2_not_in_universe=int(sum(1 for g in au_two["mb_gid"] if via_link(g) and via_link(g) not in universe)))
    c_stats["author"]["left"] = c_stats["author"]["den"] - c_stats["author"]["step1"] - c_stats["author"]["step2_ok"]
    maestro["key"] = [via_link(g) for g in maestro["mb_gid"]]
    maestro["match"] = [MATCH_LINK if k else "" for k in maestro["key"]]
    c_stats["MAESTRO"] = dict(den=len(maestro), ok=int((maestro["key"] != "").sum()),
                              none=int(sum(1 for g in maestro["mb_gid"] if not gid_keys.get(g))),
                              multi=int(sum(1 for g in maestro["mb_gid"] if len(gid_keys.get(g, ())) > 1)),
                              not_in_universe=int(sum(1 for k in maestro["key"] if k and k not in universe)))
    frames["author"] = au
    frames["MAESTRO"] = maestro

    for s, f in frames.items():
        f["cats"] = f["key"].map(lambda k: sorted(key_cats.get(k, ())) if k else [])
        f["im_cat"] = f["cats"].map(bool)
        f["periods"] = f["key"].map(lambda k: sorted(key_periods.get(k, ())) if k else [])
        check(len(f) == EXPECTED_DEN[s], f"{s} 分母 {len(f)}，预期 {EXPECTED_DEN[s]}")
    for s in ("IMSLP", "repro"):
        f = frames[s]
        check(int(f["mb_nat"].sum()) == EXPECTED_MB_NAT[s], f"{s} MB 国籍 {int(f['mb_nat'].sum())}")
        check(int((~f["mb_nat"] & f["wd_cit"]).sum()) == EXPECTED_SUPP[s], f"{s} 补充组不对")
        check(int(f["im_cat"].sum()) == EXPECTED_IM_CAT[s], f"{s} 有 IMSLP 国籍分类 {int(f['im_cat'].sum())}")
        f["only_im"] = ~f["mb_nat"] & ~f["wd_cit"] & f["im_cat"]
        check(int(f["only_im"].sum()) == EXPECTED_ONLY_IMSLP[s], f"{s} 只有 IMSLP 国籍分类 {int(f['only_im'].sum())}")
        check(int((f["mb_nat"] & f["wd_cit"] & f["im_cat"]).sum()) == EXPECTED_ALL_THREE[s], f"{s} 三个都有的人数不对")

    # ---- D
    def dist(f: pd.DataFrame) -> tuple[list, Counter, Counter, dict]:
        a, b = Counter(), Counter()
        bm: dict[str, Counter] = defaultdict(Counter)
        for cs, m in zip(f["cats"], f["match"]):
            for c in cs:
                a[c] += 1
                b[c] += 1 / len(cs)
                bm[m][c] += 1 / len(cs)
        order = sorted(b, key=lambda c: (-b[c], c))
        return order, a, b, bm

    d_tables, d_stats = {}, {}
    for s, f in frames.items():
        order, a, b, bm = dist(f)
        has = int(f["im_cat"].sum())
        multi = int((f["cats"].map(len) > 1).sum())
        check(abs(sum(b.values()) - has) < 1e-6, f"{s} 按 (b) 合计不等于有分类的人数")
        d_stats[s] = dict(den=len(f), has=has, multi=multi, ncat=len(order),
                          by_match={m: int(((f["match"] == m) & f["im_cat"]).sum()) for m in (MATCH_KEY, MATCH_LINK)})
        rows = []
        for i, c in enumerate(order, 1):
            row = [i, c, f"{b[c]:,.2f}", pct(b[c], has), f"{a[c]:,}", pct(a[c], has)]
            if s == "author":
                row += [f"{bm[MATCH_KEY][c]:,.2f}", f"{bm[MATCH_LINK][c]:,.2f}"]
            rows.append(row)
        d_tables[s] = rows

    # ---- E (IMSLP piano table, GiantMIDI candidate list)
    e = {}
    for s in ("IMSLP", "repro"):
        f = frames[s]
        per_cnt = Counter(p for ps in f["periods"] for p in ps)
        no_per = int((f["periods"].map(len) == 0).sum())
        g = f[f["only_im"]]
        cls_pre = g["periods"].map(lambda ps: bool(set(ps) & pre1945))
        cls_mod = g["periods"].map(lambda ps: ps == [modern])
        cls_none = g["periods"].map(len) == 0
        check(int(cls_pre.sum() + cls_mod.sum() + cls_none.sum()) == len(g), f"{s} E2 三类加起来不等于该组人数")
        gp = g[cls_pre]
        order, a, b, _ = dist(gp)
        br = f[f["cats"].map(lambda cs: BRAZIL in cs)]
        br_cnt = Counter(p for ps in br["periods"] for p in ps)
        e[s] = dict(per_cnt=per_cnt, no_per=no_per, with_per=len(f) - no_per, n_only=len(g), pre=int(cls_pre.sum()),
                    mod=int(cls_mod.sum()), none=int(cls_none.sum()), e3=[[i, c, f"{b[c]:,.2f}", pct(b[c], len(gp)), f"{a[c]:,}"]
                                                                    for i, c in enumerate(order[:TOP_E3], 1)],
                    n_br=len(br), br_cnt=br_cnt, br_none=int((br["periods"].map(len) == 0).sum()),
                    multi_per=int((f["periods"].map(len) > 1).sum()))

    # ---- F 3-5: evidence
    wd_labels: dict[str, set] = defaultdict(set)
    data_main = json.loads((recount.RAW_DIR / "main.json").read_text(encoding="utf-8"))
    for bnd in data_main["results"]["bindings"]:
        if "cit" in bnd:
            c = bnd["cit"]
            lab = bnd["citLabel"]["value"] if "citLabel" in bnd else (qid(c["value"]) if c["type"] == "uri" else "unknown value")
            wd_labels[qid(bnd["item"]["value"])].add(lab)
    s1_items = sorted({it for k in s1 for it in recount.key_items.get(k, ())}, key=lambda q: int(q[1:]))
    wdata, wmeta = wikidata_sample(s1_items)
    wd_en: dict[str, tuple[str, str]] = {}
    if wdata is not None:
        for bnd in wdata["results"]["bindings"]:
            wd_en[qid(bnd["item"]["value"])] = (bnd.get("label", {}).get("value", ""), bnd.get("desc", {}).get("value", ""))
    fi_idx = fi.set_index("key")
    ev_rows, judge_rows, extract_stats = [], [], Counter()
    for no, k in enumerate(sample_keys, 1):
        r = fi_idx.loc[k]
        gid = r["mb_gid"] if r["usable"] else ""
        items = sorted(recount.key_items.get(k, ()), key=lambda q: int(q[1:]))
        wt = wikitext.get(k, "")
        flds = template_fields(wt) if wt else {}
        born = ymd(flds, "Born") or pick(flds, "Birth Date")
        died = ymd(flds, "Died") or pick(flds, "Death Date")
        fl = pick(flds, "Flourished")
        nat_raw = " / ".join(x for x in (pick(flds, "Nationality"), pick(flds, "Nationality2")) if x)
        tp = pick(flds, "Time Period")
        misc = pick(flds, "Extra Information")
        bio = raw_field(flds, "Biography Link")
        extract_stats["fl"] += bool(fl)
        for nm, v in (("born", born), ("died", died), ("nat", nat_raw), ("tp", tp), ("misc", misc), ("bio", bio)):
            extract_stats[nm] += bool(v)
        ev_rows.append([
            no, "样本 1" if k in s1 else "样本 2", k, f"{int(r['n']):,}",
            r["nat"] if r["usable"] else "", master.at[gid, "mb_area"] if gid else "", comments.get(gid, "") if gid else "",
            "; ".join(f"{it}: " + ", ".join(sorted(wd_labels.get(it, ()))) for it in items if wd_labels.get(it)),
            "; ".join(f"{it}: {wd_en[it][0]}" for it in items if it in wd_en and wd_en[it][0]) if k in s1 else "",
            "; ".join(f"{it}: {wd_en[it][1]}" for it in items if it in wd_en and wd_en[it][1]) if k in s1 else "",
            "; ".join(sorted(key_cats.get(k, ()))), "; ".join(sorted(key_periods.get(k, ()), key=period_names.index)),
            " / ".join(x for x in (born, died) if x) + (f"（Flourished: {fl}）" if fl else ""), nat_raw, tp, (misc[:MISC_MAX] + ("…" if len(misc) > MISC_MAX else "")), bio,
            "取到" if wt else ("页面不存在" if k in missing_pages else "没有原文")])
        judge_rows.append([no, k, "", "", ""])

    after = fp(FROZEN)
    check(after == before, f"冻结文件的指纹在运行中变了：{ {p: (before[p], after[p]) for p in FROZEN if before[p] != after[p]} }")
    check(fp(PROBE_FILES) == PROBE_FILES, "国籍试探或 Wikidata 存盘文件在运行中变了")

    # ---- report
    src_lines = data_source_lines(nmeta, pmeta, wmeta, c_stats)
    L: list[str] = []
    w = L.append
    w("# IMSLP 国籍分类完整分布和时期分类（IMSLP 试探第二步，用途 A）")
    w("")
    w("**用途 A（会议论文的语料库偏差分析）。这是一次试探：只读、只数；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，"
      "archive/frozen_2026-11-21/），也没有改任何现有文件；这里的数字不进论文。**")
    w("")
    w(f"- 脚本：bias_imslp_nationality_full.py（SHA-256 前 8 位 {script_sha}），运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w("- 名字的用法：\"GiantMIDI 作者作曲家表\"就是 CLAUDE.md 里的旧简称\"人工核对表\"；作者论文称人工核对过，本项目没有核对过，并已发现明显错误。"
      "不同来源的标签原样列，不合并、不改名、不互相翻译。")
    w("")
    w("## 0. 数据来源说明")
    w("")
    L.extend(src_lines)
    w("")
    w("## A. 指纹")
    w("")
    w(md_table(["文件", "预期", "运行开始", "运行结束"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN]))
    w("")
    w(md_table(["国籍试探和 Wikidata 存盘文件", "预期", "运行时"], [[p, PROBE_FILES[p], probe_fp[p]] for p in PROBE_FILES]))
    w("")
    w("## B. IMSLP 时期分类（Category:People by time period 的子分类）")
    w("")
    w(f"- 取法和国籍试探完全相同（导入它的 Fetcher：GET {nprobe.API_URL}，间隔 {nprobe.INTERVAL} 秒，User-Agent "
      f"`{nprobe.USER_AGENT}`，满 500 个按最后一个 sortkey 翻页，categoryinfo 核对）。")
    if pmeta.get("reused"):
        w("- 这次运行读的是存盘结果（out/bias_chapter/imslp_period_probe/），没有联网。联网那次：")
    w(f"- 请求 {pmeta['n_requests']} 次（分类成员 {pkinds['categorymembers']} 次、categoryinfo {pkinds['categoryinfo']} 次、"
      f"作曲家页原文 {n_wikitext_requests} 次、失败 {pmeta['n_failed']} 次），时间 {pmeta['started_utc']} 到 {pmeta['ended_utc']}（UTC）。")
    w(f"- {PERIOD_ROOT} 的子分类正好 8 个。时期范围是 IMSLP 自己写的（用户给的）。")
    w("")
    w(md_table(["IMSLP 时期分类", "IMSLP 写的范围", "人（namespace 14）", "其他成员", "categoryinfo subcats", "核对"], period_rows))
    w("")
    w(f"有时期分类的不同的人 {len(key_periods):,} 个。")
    w("")
    w("## C. GiantMIDI 作者作曲家表和 MAESTRO 怎么接上 IMSLP 分类")
    w("")
    w("\"已取的 IMSLP 分类成员\"指国籍试探取到的 130 个 IMSLP 国籍分类和未分类，加这次取到的 8 个 IMSLP 时期分类，"
      f"它们的成员（namespace 14）合计 {len(universe):,} 个不同的 key。")
    w("")
    ca = c_stats["author"]
    w(f"**GiantMIDI 作者作曲家表**（分母 {ca['den']:,}，去掉 3 个非人名）：")
    w("")
    w(f"1. {MATCH_KEY}：作曲家名用 r3 对照表的 source_split_key（把\"名 姓\"拆成\"姓, 名\"，拆法不确定的有 {ca['split_uncertain']:,} 个），"
      f"和已取的 IMSLP 分类成员逐字比较：对上 {ca['step1']:,} 个。")
    w(f"2. {MATCH_LINK}：第 1 步没对上、但配上了 MB 作曲家的 {ca['step2_try']:,} 个，查 MB 里这位作曲家的 IMSLP 链接"
      f"（link_type IMSLP，artist→url，按名字查到唯一的 id {lt_id}），只有链接正好指向一个 IMSLP 作曲家分类页时才算对上："
      f"对上 {ca['step2_ok']:,} 个；没有 IMSLP 分类页链接的 {ca['step2_none']:,} 个；指向不止一个分类页的 {ca['step2_multi']:,} 个。"
      f"对上的 key 里不在已取的 IMSLP 分类成员里的 {ca['step2_not_in_universe']:,} 个（算对上，但没有任何 IMSLP 分类）。")
    w(f"3. 第 1 步没对上、也没配上 MB 的 {ca['no_mb']:,} 个，没有办法接上。")
    w(f"4. 两种办法合计对上 {ca['step1'] + ca['step2_ok']:,} 个，还剩 {ca['left']:,} 个没对上。")
    w("")
    cm = c_stats["MAESTRO"]
    w(f"**MAESTRO**（分母 {cm['den']}，全部配上了 MB）：{MATCH_LINK} 对上 {cm['ok']} 个；没有 IMSLP 分类页链接的 {cm['none']} 个；"
      f"指向不止一个分类页的 {cm['multi']} 个；对上的 key 里不在已取的 IMSLP 分类成员里的 {cm['not_in_universe']} 个。")
    w("")
    w("IMSLP 钢琴曲表和 GiantMIDI 候选表的 key 本来就是 IMSLP 分类页名的写法，和国籍试探一样逐字对 IMSLP key。")
    w("")
    w("## D. 四个名单的 IMSLP 国籍分类完整分布")
    w("")
    w("国籍来源只用 IMSLP 国籍分类。(a) 一个作曲家有几个分类就各算一次；(b) 有 n 个分类的每个分类算 1/n，合计等于有分类的人数。"
      "百分比的分母是该名单里有至少一个 IMSLP 国籍分类的人数。按 (b) 从大到小排。")
    w("")
    w(md_table(["名单", "怎么对上 IMSLP", "分母（全部作曲家）", "有至少一个 IMSLP 国籍分类", "有多个 IMSLP 国籍分类", "出现的 IMSLP 国籍分类数"],
               [[LIST_NAMES[s], match_desc(s, d_stats[s]), f"{d_stats[s]['den']:,}", f"{d_stats[s]['has']:,}（{pct(d_stats[s]['has'], d_stats[s]['den'])}）",
                 f"{d_stats[s]['multi']:,}", d_stats[s]["ncat"]] for s in ("IMSLP", "repro", "author", "MAESTRO")]))
    w("")
    for s in ("IMSLP", "repro", "author", "MAESTRO"):
        w(f"### D.{list(LIST_NAMES).index(s) + 1} {LIST_NAMES[s]}：{SRC_IM}（{match_desc(s, d_stats[s])}）")
        w("")
        head = ["名次", SRC_IM, "(b) 人数", "(b) 占有分类者", "(a) 人次", "(a) 占有分类者"]
        if s == "author":
            head += [f"(b) 其中{MATCH_KEY}", f"(b) 其中{MATCH_LINK}"]
        w(md_table(head, d_tables[s]))
        w("")
    w("## E. 按 IMSLP 时期分类拆开（IMSLP 钢琴曲表、GiantMIDI 候选表，都是逐字对 IMSLP key）")
    w("")
    w(f"1945 年以前的时期分类指 {', '.join(sorted(pre1945, key=period_names.index))}；\"只有 Modern\"指唯一的时期分类是 {modern}。"
      "\"只有 IMSLP 国籍分类\"指 MB 国籍和 Wikidata 公民身份都没有、IMSLP 国籍分类有。")
    w("")
    w(f"### E.1 每个名单按 {SRC_PER} 数人数（一人可以有多个时期）")
    w("")
    rows = []
    for pn in period_names:
        rows.append([pn] + [f"{e[s]['per_cnt'][pn]:,}（{pct(e[s]['per_cnt'][pn], EXPECTED_DEN[s])}）" for s in ("IMSLP", "repro")])
    rows.append(["没有 IMSLP 时期分类"] + [f"{e[s]['no_per']:,}（{pct(e[s]['no_per'], EXPECTED_DEN[s])}）" for s in ("IMSLP", "repro")])
    rows.append(["有多个 IMSLP 时期分类"] + [f"{e[s]['multi_per']:,}" for s in ("IMSLP", "repro")])
    w(md_table([SRC_PER, f"{LIST_NAMES['IMSLP']}（分母 {EXPECTED_DEN['IMSLP']:,}）", f"{LIST_NAMES['repro']}（分母 {EXPECTED_DEN['repro']:,}）"], rows))
    w("")
    w(f"### E.2 \"只有 {SRC_IM}\"这一组按 {SRC_PER} 分三类")
    w("")
    w(md_table(["类", LIST_NAMES["IMSLP"], LIST_NAMES["repro"]], [
        ["这一组的人数", f"{e['IMSLP']['n_only']:,}", f"{e['repro']['n_only']:,}"],
        ["有 1945 年以前的 IMSLP 时期分类", f"{e['IMSLP']['pre']:,}（{pct(e['IMSLP']['pre'], e['IMSLP']['n_only'])}）", f"{e['repro']['pre']:,}（{pct(e['repro']['pre'], e['repro']['n_only'])}）"],
        ["只有 Modern", f"{e['IMSLP']['mod']:,}（{pct(e['IMSLP']['mod'], e['IMSLP']['n_only'])}）", f"{e['repro']['mod']:,}（{pct(e['repro']['mod'], e['repro']['n_only'])}）"],
        ["没有 IMSLP 时期分类", f"{e['IMSLP']['none']:,}（{pct(e['IMSLP']['none'], e['IMSLP']['n_only'])}）", f"{e['repro']['none']:,}（{pct(e['repro']['none'], e['repro']['n_only'])}）"]]))
    w("")
    for s in ("IMSLP", "repro"):
        w(f"### E.3 {LIST_NAMES[s]}：\"只有 {SRC_IM}\"且有 1945 年以前的 {SRC_PER}（{e[s]['pre']:,} 人），{SRC_IM}前 {TOP_E3}（按 (b)）")
        w("")
        w(md_table(["名次", SRC_IM, "(b) 人数", "(b) 占这组", "(a) 人次"], e[s]["e3"]))
        w("")
    w(f"### E.4 全部带 {BRAZIL}（{SRC_IM}）的作曲家，按 {SRC_PER} 数人数")
    w("")
    rows = [[pn] + [f"{e[s]['br_cnt'][pn]:,}（{pct(e[s]['br_cnt'][pn], e[s]['n_br'])}）" for s in ("IMSLP", "repro")] for pn in period_names]
    rows.append(["没有 IMSLP 时期分类"] + [f"{e[s]['br_none']:,}（{pct(e[s]['br_none'], e[s]['n_br'])}）" for s in ("IMSLP", "repro")])
    w(md_table([SRC_PER, f"{LIST_NAMES['IMSLP']}（{e['IMSLP']['n_br']:,} 人）", f"{LIST_NAMES['repro']}（{e['repro']['n_br']:,} 人）"], rows))
    w("")
    w("## F. 准确度抽样")
    w("")
    w(f"证据表在 out/bias_chapter/nationality_accuracy_sample.md。样本 1：{LIST_NAMES['IMSLP']}里三个国籍来源都有的 {len(pool1):,} 人中抽 {SAMPLE_SIZE} 人；"
      f"样本 2：\"只有 {SRC_IM}\"的 {len(pool2):,} 人中抽 {SAMPLE_SIZE} 人；random.Random({SEED})，各自的池按 key 排序，先抽样本 1，同一个生成器接着抽样本 2（不和样本 1 重复）。")
    w(f"作曲家页原文取到 {len(wikitext)}/{len(sample_keys)} 个；摘出的项：生年 {extract_stats['born']}、卒年 {extract_stats['died']}、Nationality {extract_stats['nat']}、"
      f"Time Period {extract_stats['tp']}、Extra Information（原文没有 Miscellaneous 字段，用它代替）{extract_stats['misc']}、"
      f"Biography Link {extract_stats['bio']}、Flourished {extract_stats['fl']}。")
    w(f"Wikidata 英文名和描述：{'取到 ' + str(wmeta.get('rows', 0)) + ' 行' if wdata is not None else '没取到（' + str(wmeta.get('status') or wmeta.get('error')) + '），留空，没有重试'}。")
    w("")
    w("## 局限")
    w("")
    w("- 三个国籍来源的标准不同（MB area、Wikidata 公民身份、IMSLP 编者加的分类），这里分开列，没有判断对错，也没有合并。")
    w("- IMSLP 分类只取了直接成员；key 只按整理后的名字逐字比较，GiantMIDI 作者作曲家表的拆名可能拆错（拆法不确定的数见 C 节），"
      "逐字对上的也可能是同名的另一个人（没有核对）。")
    w(f"- 时期分类和作曲家页用的 User-Agent 是从国籍试探导入的同一个（字面写着 nationality categories），没有另写。")
    w("- IMSLP、Wikidata 是取数那天的状态，以后再取可能不同。")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")

    S: list[str] = []
    S.append("# 国籍来源准确度抽样证据（IMSLP 试探第二步，用途 A）")
    S.append("")
    S.append("**用途 A。试探，只读；没有改冻结数据；数字不进论文。这张表只整理证据，不下判断。**")
    S.append("")
    S.append("## 0. 数据来源说明")
    S.append("")
    S.extend(src_lines)
    S.append("")
    S.append("## 1. 抽样办法")
    S.append("")
    S.append(f"- 名单：{LIST_NAMES['IMSLP']}（raw/imslp_piano_solo.csv，经 IMSLP r3 对照表套用复核修正表），分母 {EXPECTED_DEN['IMSLP']:,} 个作曲家 key。")
    S.append(f"- 样本 1（样本号 1 到 {SAMPLE_SIZE}）：{SRC_MB}、{SRC_WD}、{SRC_IM}三个都有的 {len(pool1):,} 人。")
    S.append(f"- 样本 2（样本号 {SAMPLE_SIZE + 1} 到 {2 * SAMPLE_SIZE}）：只有 {SRC_IM}（MB 国籍和 Wikidata 公民身份都没有）的 {len(pool2):,} 人。")
    S.append(f"- random.Random({SEED})：两个池各按 key 排序；先从池 1 抽 {SAMPLE_SIZE} 个，同一个生成器接着从池 2（去掉样本 1 的 key）抽 {SAMPLE_SIZE} 个；每个样本内按 key 排序编号。")
    S.append(f"- 作曲家页原文：IMSLP API 取 \"Category:<key>\" 页的 wikitext（{n_wikitext_requests} 次请求，原文存在 out/bias_chapter/imslp_period_probe/responses.json）。"
             "页面是 {{#fte:person ...}} 一类的模板。从模板字段里原样摘出（去掉维基标记，不推断）：生卒年（Born Year/Month/Day、Died Year/Month/Day，"
             "没有时用 Birth Date、Death Date；有 Flourished 的另外写上）、Nationality（有 Nationality2 的用 \" / \" 接在后面）、Time Period、"
             f"Extra Information（最多 {MISC_MAX} 字）、Biography Link（字段原文，不去标记，最多 {MISC_MAX} 字）；摘不出的留空。"
             "60 页的原文里没有叫 Miscellaneous 的字段，任务要的 Miscellaneous information 用 Extra Information 字段代替，两者是不是同一项没有核对。")
    S.append("- Wikidata 公民身份：存盘的 main.json（P27 的英文名；没有英文名的写 QID），按 key 逐字对上的全部条目。Wikidata 英文名和英文描述只对样本 1 取（一次小查询）。")
    S.append("- MB 国籍、MB area 原值来自冻结总表（acaf0568）；MB comment 来自本地库（只读 SELECT）。样本 2 里配上 MB 但 MB 国籍为空的，照样列出 area 原值和 comment。")
    S.append("")
    S.append(f"## 2. 证据（{LIST_NAMES['IMSLP']}；三个国籍来源各占一列，不合并）")
    S.append("")
    S.append(md_table(["样本号", "样本", "key（逐字对 IMSLP key）", f"{LIST_NAMES['IMSLP']}行数",
                       f"{SRC_MB}（经 MB 配对）", "MB area 原值", "MB comment",
                       f"{SRC_WD}（逐字对 IMSLP key；条目: 公民身份英文名）", "Wikidata 英文名", "Wikidata 英文描述",
                       f"{SRC_IM}（逐字对 IMSLP key）", f"{SRC_PER}（逐字对 IMSLP key）",
                       "IMSLP 作曲家页：生卒年", "IMSLP 作曲家页：Nationality 原文", "IMSLP 作曲家页：Time Period",
                       f"IMSLP 作曲家页：Extra Information 字段（≤{MISC_MAX} 字）", "IMSLP 作曲家页：Biography Link 字段原文", "作曲家页原文"], ev_rows))
    S.append("")
    S.append("## 3. 判断栏（空白，由聊天里的 Claude 填）")
    S.append("")
    S.append(md_table(["样本号", "key", f"{SRC_MB} 判断", f"{SRC_WD} 判断", f"{SRC_IM} 判断"], judge_rows))
    SAMPLE_REPORT.write_text("\n".join(S) + "\n", encoding="utf-8")

    check(fp(FROZEN) == FROZEN, "写报告之后冻结文件的指纹变了")
    out = {"requests": pmeta["n_requests"], "periods": {r[0]: r[2] for r in period_rows}, "period_check": [r[-1] for r in period_rows],
           "C": c_stats, "D": {s: d_stats[s] for s in d_stats}, "E": {s: {k: v for k, v in e[s].items() if k not in ("e3", "per_cnt", "br_cnt")} for s in e},
           "extract": dict(extract_stats), "wikitext": len(wikitext), "missing": missing_pages, "wd": wmeta.get("rows"), "wd_status": wmeta.get("status")}
    print(json.dumps(out, ensure_ascii=False, default=str, indent=1))


def match_desc(s: str, st: dict) -> str:
    if s in ("IMSLP", "repro"):
        return MATCH_KEY
    if s == "MAESTRO":
        return MATCH_LINK
    return f"{MATCH_KEY} {st['by_match'][MATCH_KEY]:,} 人有分类、{MATCH_LINK} {st['by_match'][MATCH_LINK]:,} 人有分类"


def data_source_lines(nmeta: dict, pmeta: dict, wmeta: dict, c_stats: dict) -> list[str]:
    ca, cm = c_stats["author"], c_stats["MAESTRO"]
    return [
        "**四个名单：**",
        "",
        f"1. {LIST_NAMES['IMSLP']}：raw/imslp_piano_solo.csv，用户用自己的 imslp_crawler.py 经 IMSLP API 从 Category:For_piano 抓的；"
        "文件最后写入 2026-10-14 18:08（+13:00，文件系统时间，推断约等于抓取结束）。作曲家 key 是 Composer 列，就是 IMSLP 作曲家分类页名；"
        f"去掉非人名后 {EXPECTED_DEN['IMSLP']:,} 个。MB 配对：out/stage1_composer/composer_map_imslp_r3.csv 套用复核修正表。",
        f"2. {LIST_NAMES['repro']}：raw/full_music_pieces.tsv，用户 2026-09-15 用改过的 GiantMIDI dataset.py 跑出来的候选表（不是 GiantMIDI-Piano 语料库）。"
        f"作曲家 key 是\"姓, 名\"，和 IMSLP 分类页名同一写法；去掉非人名后 {EXPECTED_DEN['repro']:,} 个。MB 配对：composer_map_giantmidi_r3.csv 套用复核修正表。",
        f"3. {LIST_NAMES['author']}：raw/composers_manually_checked.csv，GiantMIDI 作者在仓库里发布的作曲家表（resources/ 下，上游提交 3d22a5d3，2022-01-21；"
        "最早出现于提交 f00c0723，2021-11-02）。作者论文称人工核对过；本项目没有核对过这张表，并已发现明显错误（例如 Brahms、Poulenc 标成 British）。"
        f"2,786 行，去掉 3 个非人名后 {EXPECTED_DEN['author']:,} 个。MB 配对：composer_map_manual_checked_r3.csv 套用复核修正表（CLAUDE.md 旧简称\"人工核对表\"）。"
        "这张表自带的国籍列这次不用。",
        f"4. {LIST_NAMES['MAESTRO']}：raw/maestro-v3.0.0.csv（v3.0.0），作曲家 {EXPECTED_DEN['MAESTRO']} 位（composer_map_maestro.csv，全部配上 MB）。",
        "",
        "**三个国籍来源和一个时期来源：**",
        "",
        f"- {SRC_MB}：冻结总表 out/stage3_composer_r3/composer_master.csv（acaf0568）的 nationality_approx，由 MB 的 area 按阶段 3 的规则得出；"
        "本地 MB 库是 2026-11-04 00:22 UTC 的快照（replication_control）。对上名单的办法：经 MB 配对（usable）。",
        f"- {SRC_WD}：out/bias_chapter/wikidata_probe/main.json（e8f72d8c），Wikidata Query Service 2026-11-20 10:32:18 UTC 的一次查询；"
        "对上名单的办法：P839（IMSLP ID）网址解码、下划线换空格、去掉 \"Category:\" 后逐字对 IMSLP key。",
        f"- {SRC_IM}：Category:People by nationality 的 130 个子分类，out/bias_chapter/imslp_nationality_probe/responses.json（a3f498a6），"
        f"IMSLP API {nmeta['started_utc']} 到 {nmeta['ended_utc']}（UTC）取的。对上名单的办法：{LIST_NAMES['IMSLP']}、{LIST_NAMES['repro']}逐字对 IMSLP key；"
        f"{LIST_NAMES['author']}先逐字对 IMSLP key、再经 MB 作曲家的 IMSLP 链接；MAESTRO 经 MB 作曲家的 IMSLP 链接（见 C 节）。",
        f"- {SRC_PER}：Category:People by time period 的 8 个子分类，out/bias_chapter/imslp_period_probe/responses.json，"
        f"IMSLP API {pmeta['started_utc']} 到 {pmeta['ended_utc']}（UTC）取的。对上名单的办法同 IMSLP 国籍分类。",
        "",
        "**抽样证据另用的：**",
        "",
        f"- IMSLP 作曲家页原文（wikitext）：同一次联网（{pmeta['started_utc']} 到 {pmeta['ended_utc']} UTC），存在 out/bias_chapter/imslp_period_probe/responses.json。",
        f"- Wikidata 英文名和描述：out/bias_chapter/imslp_period_probe/wikidata_sample_labels.json，{wmeta.get('started_utc', '')}（UTC）的一次小查询。",
        "- MB comment 和 MB 作曲家的 IMSLP 链接：本地 MB 库（同上快照），只读 SELECT。",
    ]


if __name__ == "__main__":
    main()
