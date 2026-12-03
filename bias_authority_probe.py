"""Purpose A, a probe: can composers with no nationality in any of the three nationality sources get one elsewhere?

Read only, sample only, a probe: no full matching, no existing data file is changed, the frozen data (CLAUDE.md
section 0) are not touched, and the numbers do not go into the conference report. The 14 frozen files are fingerprinted
at the start and again at the end.

No-nationality group: keys of the IMSLP piano table (non-person names removed, 10,485) with none of MB nationality
(nationality_approx), Wikidata citizenship (P27) and IMSLP nationality categories; computed exactly as
bias_imslp_nationality_full.py does (its functions and the saved responses are reused; nothing is fetched again for
this). Sample: random.Random(20261126), 50 keys from the group sorted by key.

Network (each request is saved before the next one; a saved response is never requested again; a source marked
stopped or complete never goes online again): the IMSLP MediaWiki API (wikitext and external links of "Category:<key>",
one page per request), lobid-gnd search (type Person, JSON), VIAF SRU search (local.personalNames, JSON) plus the full
record of each person's first VIAF candidate, Wikidata wbsearchentities and wbgetentities. 1.5 seconds between any two
requests. A source is stopped (the others go on) on a non-JSON response, a login or API-key demand, HTTP 403 or 429, or
two errors in a row; all sources stop at 500 requests in total. Candidates are only listed, never judged.

Writes only out/bias_chapter/authority_probe/ (raw responses, metadata) and a new dated report in out/checks/ (--out; existing files are refused).
Usage: python bias_authority_probe.py [--offline] [--test SOURCE] [--out FILE]
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests

import bias_imslp_nationality_full as full
import bias_nationality_merged as merged
import bias_imslp_nationality_probe as nprobe
from bias_data_provenance import sha8
from bias_nationality_comparison_r3 import NEW_MASTER, frame_from, read
from bias_unmatched_check import md_table, pct
from bias_wikidata_probe import USER_AGENT as WD_USER_AGENT, normalize_p839
from stage1_composer_alignment import flip_comma_name
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "authority_probe"
REPORT = BASE_DIR / "out" / "checks" / f"authority_probe_{datetime.now():%Y-%m-%d}.md"  # v26: the report out/bias_chapter/authority_probe.md is kept; the default is a new file, existing files are refused

FROZEN = merged.FROZEN  # 2026-12-04 (v26): the current fingerprints of the same files (full.FROZEN has those of 2026-11-21)
# bias_imslp_page_dates.py was 9f9fc13e until 2026-12-03 (v20): since then it has its own list of input fingerprints and writes
# its report to out/checks/; the functions imported here are unchanged.
PREVIOUS = {"bias_imslp_page_dates.py": "ae62c1a3", "out/bias_chapter/imslp_page_dates.md": "6d809fc4",
            "out/bias_chapter/imslp_nationality_probe/responses.json": "a3f498a6",
            "out/bias_chapter/imslp_period_probe/responses.json": "73c5f137",
            "out/bias_chapter/wikidata_probe/main.json": "e8f72d8c"}
SEED = 20261126
N_SAMPLE = 50
EXPECTED_DEN = 10485
MAX_CAND = 3
WD_SEARCH_LIMIT = 10
MAX_TOTAL = 500
INTERVAL = nprobe.INTERVAL
TIMEOUT = 60
IMSLP_UA = nprobe.USER_AGENT
OTHER_UA = WD_USER_AGENT

LOBID_URL = "https://lobid.org/gnd/search"
VIAF_URL = "https://viaf.org/viaf/search"
WD_URL = "https://www.wikidata.org/w/api.php"
SOURCES = ("imslp", "lobid", "viaf", "wikidata")
SOURCE_NAMES = {"imslp": "IMSLP 作曲家页", "lobid": "lobid-gnd（GND）", "viaf": "VIAF", "wikidata": "Wikidata"}
AUTH_PATTERNS = [("viaf.org", "viaf.org"), ("d-nb.info", "d-nb.info"), ("id.loc.gov", "id.loc.gov"),
                 ("wikidata.org", "wikidata.org"), ("wikipedia.org", "wikipedia.org"), ("isni.org", "isni.org"),
                 ("rism", "rism")]
LIST_NAME = "IMSLP 钢琴曲表"
ROW_BINS = [("1", 1, 1), ("2 到 9", 2, 9), ("10 到 99", 10, 99), ("100 以上", 100, 10 ** 9)]


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths: dict[str, str]) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


def ident(url: str, params: dict, headers: dict | None = None) -> str:
    return json.dumps([url, sorted(params.items()), sorted((headers or {}).items())], ensure_ascii=False)


class TotalLimit(Exception):
    pass


class Store:
    """All requests of all sources: one log file and one meta file per source, written after every request."""

    def __init__(self, allow_network: bool) -> None:
        self.allow = allow_network
        self.logs: dict[str, list[dict]] = {}
        self.meta: dict[str, dict] = {}
        self.last = 0.0
        for s in SOURCES:
            lp, mp = RAW_DIR / f"{s}.json", RAW_DIR / f"{s}_meta.json"
            self.logs[s] = json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else []
            self.meta[s] = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {"state": "open"}
        self.errors_in_row = Counter()

    def total(self) -> int:
        return sum(len(v) for v in self.logs.values())

    def save(self, s: str) -> None:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        (RAW_DIR / f"{s}.json").write_text(json.dumps(self.logs[s], ensure_ascii=False), encoding="utf-8")
        (RAW_DIR / f"{s}_meta.json").write_text(json.dumps(self.meta[s], ensure_ascii=False, indent=1), encoding="utf-8")

    def cached(self, s: str, url: str, params: dict, headers: dict | None = None) -> dict | None:
        key = ident(url, params, headers)
        for rec in self.logs[s]:
            if rec.get("ident") == key and "json" in rec:
                return rec
        return None

    def stop_source(self, s: str, reason: str, head: str) -> None:
        self.meta[s].update(state="stopped", reason=reason, body_head_300=head[:300],
                            stopped_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        self.save(s)
        print(f"  停掉 {s}：{reason}；开头：{head[:300]!r}", flush=True)

    def get(self, s: str, url: str, params: dict, headers: dict | None = None) -> dict | None:
        """The JSON of a request (from the saved log when there), or None when the source is (now) stopped."""
        rec = self.cached(s, url, params, headers)
        if rec is not None:
            return rec["json"]
        if self.meta[s].get("state") in ("stopped", "complete"):
            return None
        check(self.allow, f"{s} 有没存盘的请求，但这次运行不许联网")
        while True:
            if self.total() >= MAX_TOTAL:
                raise TotalLimit()
            wait = self.last + INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            ua = IMSLP_UA if s == "imslp" else OTHER_UA
            rec = {"n": len(self.logs[s]) + 1, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "url": url, "params": dict(params), "headers": dict(headers or {}), "ident": ident(url, params, headers)}
            if self.meta[s].get("first_utc") is None:
                self.meta[s]["first_utc"] = rec["time_utc"]
            try:
                r = requests.get(url, params=params, headers={"User-Agent": ua, **(headers or {})}, timeout=TIMEOUT)
                self.last = time.monotonic()
                rec.update(status=r.status_code, content_type=r.headers.get("Content-Type", ""), final_url=r.url)
                text = r.text
                if r.status_code in (403, 429):
                    rec["body_head"] = text[:2000]
                    self.logs[s].append(rec)
                    self.stop_source(s, f"HTTP {r.status_code}", text)
                    return None
                if r.status_code == 401 or re.search(r"api[ _-]?key|log ?in required|please log ?in|wskey", text[:3000], re.I):
                    rec["body_head"] = text[:2000]
                    self.logs[s].append(rec)
                    self.stop_source(s, f"要求登录或 API key（HTTP {r.status_code}）", text)
                    return None
                try:
                    data = r.json()
                except ValueError:
                    rec["body_head"] = text[:2000]
                    self.logs[s].append(rec)
                    self.stop_source(s, f"不是 JSON（HTTP {r.status_code}，{rec['content_type']}）", text)
                    return None
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code}; {text[:300]}")
                if s in ("imslp", "wikidata") and isinstance(data, dict) and "error" in data:
                    raise RuntimeError(f"API error; {str(data['error'])[:300]}")
            except (requests.RequestException, RuntimeError) as e:
                self.last = time.monotonic()
                rec["error"] = f"{type(e).__name__}: {e}"
                self.logs[s].append(rec)
                self.errors_in_row[s] += 1
                self.meta[s]["last_utc"] = rec["time_utc"]
                self.save(s)
                print(f"  {s} 请求 {rec['n']} 出错：{rec['error'][:200]}", flush=True)
                if self.errors_in_row[s] >= 2:
                    self.stop_source(s, f"连续两次出错，最后一次：{rec['error'][:200]}", rec["error"])
                    return None
                continue
            self.errors_in_row[s] = 0
            rec["json"] = data
            self.logs[s].append(rec)
            self.meta[s]["last_utc"] = rec["time_utc"]
            self.save(s)
            return data


# ---- requests (one function per request type; the same function builds the test request and the run request)
def req_imslp(k: str) -> tuple[str, dict, dict]:
    return nprobe.API_URL, {"action": "query", "prop": "revisions|extlinks", "titles": "Category:" + k, "rvprop": "content",
                            "rvslots": "main", "ellimit": "max", "format": "json"}, {}


def req_lobid(k: str) -> tuple[str, dict, dict]:
    return LOBID_URL, {"q": k, "filter": "type:Person", "format": "json", "size": str(MAX_CAND)}, {}


def req_viaf(k: str) -> tuple[str, dict, dict]:
    return VIAF_URL, {"query": f'local.personalNames all "{k}"', "maximumRecords": str(MAX_CAND),
                      "httpAccept": "application/json"}, {"Accept": "application/json"}


def req_viaf_record(vid: str) -> tuple[str, dict, dict]:
    return f"https://viaf.org/viaf/{vid}/viaf.json", {}, {"Accept": "application/json"}


def wd_query(k: str) -> str:
    return flip_comma_name(k)


def req_wd_search(k: str) -> tuple[str, dict, dict]:
    return WD_URL, {"action": "wbsearchentities", "search": wd_query(k), "language": "en", "uselang": "en", "type": "item",
                    "limit": str(WD_SEARCH_LIMIT), "format": "json"}, {}


def req_wd_entities(ids: list[str]) -> tuple[str, dict, dict]:
    return WD_URL, {"action": "wbgetentities", "ids": "|".join(ids), "props": "labels|descriptions|claims", "languages": "en",
                    "format": "json"}, {}


def req_wd_labels(ids: list[str]) -> tuple[str, dict, dict]:
    return WD_URL, {"action": "wbgetentities", "ids": "|".join(ids), "props": "labels", "languages": "en", "format": "json"}, {}


# ---- parsing (records what is written; nothing inferred)
def parse_imslp(data: dict | None) -> dict:
    out = {"found": False, "born": "", "died": "", "flourished": "", "nationality_field": "", "links": []}
    if not data:
        return out
    for pg in data.get("query", {}).get("pages", {}).values():
        if "missing" in pg or not pg.get("revisions"):
            continue
        rv = pg["revisions"][0]
        wt = rv.get("slots", {}).get("main", {}).get("*", rv.get("*", ""))
        flds = full.template_fields(wt)
        out.update(found=True, born=full.ymd(flds, "Born") or full.pick(flds, "Birth Date"),
                   died=full.ymd(flds, "Died") or full.pick(flds, "Death Date"), flourished=full.pick(flds, "Flourished"),
                   nationality_field=" / ".join(x for x in (full.pick(flds, "Nationality"), full.pick(flds, "Nationality2")) if x))
        for el in pg.get("extlinks", []):
            u = el.get("*", el.get("url", ""))
            for pat, lab in AUTH_PATTERNS:
                if pat in u.lower():
                    out["links"].append((lab, u))
                    break
    return out


def as_list(v) -> list:
    return v if isinstance(v, list) else ([] if v is None else [v])


def parse_lobid(data: dict | None) -> tuple[list[dict], int | None]:
    if not data:
        return [], None
    out = []
    for m in as_list(data.get("member"))[:MAX_CAND]:
        out.append({"gnd": m.get("gndIdentifier", ""), "name": m.get("preferredName", ""),
                    "birth": "; ".join(as_list(m.get("dateOfBirth"))), "death": "; ".join(as_list(m.get("dateOfDeath"))),
                    "area": [(a.get("id", ""), a.get("label", "")) for a in as_list(m.get("geographicAreaCode"))],
                    "prof": [p.get("label", "") for p in as_list(m.get("professionOrOccupation"))]})
    return out, data.get("totalItems")


def area_short(a: tuple[str, str]) -> str:
    code = a[0].rsplit("#", 1)[-1] if "#" in a[0] else a[0]
    return f"{a[1]}（{code}）"


# VIAF parsing is written against the structure seen in the test request (see the report's data-source section).
def viaf_records(data: dict | None) -> list[dict]:
    if not data:
        return []
    sr = data.get("searchRetrieveResponse", data)
    recs = sr.get("records", []) if isinstance(sr, dict) else []
    if not isinstance(recs, (dict, list)):
        recs = []
    if isinstance(recs, dict):
        recs = as_list(recs.get("record"))
    out = []
    for r in as_list(recs)[:MAX_CAND]:
        rec = r.get("record", r)
        rd = rec.get("recordData", rec)
        if isinstance(rd, dict):
            cl = [v for kk, v in rd.items() if kk.split(":")[-1] == "VIAFCluster"]
            rd = cl[0] if cl else rd
        out.append(rd if isinstance(rd, dict) else {"_raw": rd})
    return out


def text_of(v) -> list[str]:
    """Strings inside a VIAF value (dicts with 'text', '#text', 'content', or plain strings), in order."""
    if v is None:
        return []
    if isinstance(v, str):
        return [v]
    if isinstance(v, (int, float)):
        return [str(v)]
    if isinstance(v, list):
        return [t for x in v for t in text_of(x)]
    if isinstance(v, dict):
        for k in ("text", "#text", "content", "value"):
            hit = [x for kk, x in v.items() if kk.split(":")[-1] == k]
            if hit:
                return text_of(hit[0])
        return [t for x in v.values() for t in text_of(x)]
    return []


def find_key(obj, name: str):
    """First value under a key called `name` (any namespace prefix), depth first."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.split(":")[-1] == name:
                return v
        for v in obj.values():
            r = find_key(v, name)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for x in obj:
            r = find_key(x, name)
            if r is not None:
                return r
    return None


def parse_viaf_cluster(c: dict) -> dict:
    vid = text_of(find_key(c, "viafID"))
    heads = find_key(c, "mainHeadings")
    names = []
    if heads is not None:
        for d in as_list(find_key(heads, "data")):
            t = text_of(find_key(d, "text") if isinstance(d, dict) else d)
            if t:
                names.append(t[0])
    srcs = []
    if heads is not None:
        for d in as_list(find_key(heads, "data")):
            s = find_key(d, "sources") if isinstance(d, dict) else None
            for x in text_of(find_key(s, "s") if s is not None else None):
                if x not in srcs:
                    srcs.append(x)
    return {"viaf": vid[0] if vid else "", "names": names[:3], "birth": "; ".join(text_of(find_key(c, "birthDate"))),
            "death": "; ".join(text_of(find_key(c, "deathDate"))), "sources": srcs,
            "nationality": "; ".join(dict.fromkeys(viaf_nat(find_key(c, "nationalityOfEntity"))))}


def viaf_nat(v) -> list[str]:
    """nationalityOfEntity as written: each data element's text, with its source codes in brackets."""
    if v is None:
        return []
    out = []
    for d in as_list(find_key(v, "data") if isinstance(v, dict) else v):
        t = text_of(find_key(d, "text") if isinstance(d, dict) else d)
        src = find_key(d, "sources") if isinstance(d, dict) else None
        ss = text_of(find_key(src, "s")) if src is not None else []
        if t:
            out.append(t[0] + (f" [{', '.join(ss)}]" if ss else ""))
    return out


def claim_values(ent: dict, prop: str) -> list:
    out = []
    for c in ent.get("claims", {}).get(prop, []):
        ms = c.get("mainsnak", {})
        if ms.get("snaktype") != "value":
            out.append(ms.get("snaktype", ""))
            continue
        out.append(ms.get("datavalue", {}).get("value"))
    return out


def wd_time(v) -> str:
    if isinstance(v, dict) and "time" in v:
        return f"{v['time']}（precision {v.get('precision')}）"
    return str(v)


def main() -> None:
    global REPORT
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--out", type=Path, default=REPORT)
    ap.add_argument("--test", choices=["imslp", "lobid", "viaf", "viaf_record", "wikidata"])
    args = ap.parse_args()
    REPORT = args.out
    if REPORT.exists():
        raise SystemExit(f"refused: {REPORT} exists")
    script_sha = sha8(Path(__file__))
    run_at = datetime.now()

    # ---- A
    before = fp(FROZEN)
    check(before == FROZEN, f"冻结文件的指纹不对：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")
    prev = fp(PREVIOUS)
    check(prev == PREVIOUS, f"上一轮或存盘文件的指纹不对：{ {p: v for p, v in prev.items() if v != PREVIOUS[p]} }")

    # ---- saved IMSLP categories (as in bias_imslp_nationality_full.py)
    nlog = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
    nmem, _, _ = nprobe.parse(nlog)
    nat_cats = sorted(t for t, m in nmem[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, "国籍分类不是 130 个")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmem[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmem[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    plog = json.loads(full.RESPONSES.read_text(encoding="utf-8"))
    pmem, _, _ = nprobe.parse(plog)
    periods = full.match_periods([t for t, m in pmem[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(len(periods) == 8, "时期分类不是 8 个")
    period_names = [full.short_cat(c) for c in periods]
    key_periods: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmem[c].items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(full.short_cat(c))

    with contextlib.redirect_stdout(io.StringIO()):
        import bias_wikidata_recount as recount
    master = read(NEW_MASTER).set_index("mb_gid")
    fi = frame_from(load_reviewed_map("imslp")[0], master)
    fi["key"] = fi["source_key"]
    fi["mb_nat"] = fi["usable"] & (fi["nat"] != "")
    fi["wd_cit"] = fi["key"].map(lambda k: any(recount.item_cit[it] for it in recount.key_items.get(k, ())))
    fi["im_cat"] = fi["key"].map(lambda k: bool(key_cats.get(k)))
    check(len(fi) == EXPECTED_DEN, f"IMSLP 钢琴曲表的分母不是 {EXPECTED_DEN}：{len(fi)}")
    any3 = int((fi["mb_nat"] | fi["wd_cit"] | fi["im_cat"]).sum())
    check(any3 == 8372, f"三个来源至少一个有的人数不是 8,372（bias_imslp_nationality_full.py 的结果）：{any3}")

    # ---- B
    g = fi[~fi["mb_nat"] & ~fi["wd_cit"] & ~fi["im_cat"]]
    group = sorted(g["key"])
    check(len(group) == EXPECTED_DEN - any3, "无国籍组人数和分母减三个来源至少一个有的人数不同")
    nrows = dict(zip(fi["key"], fi["n"]))
    usable = dict(zip(fi["key"], fi["usable"]))
    rng = random.Random(SEED)
    sample = sorted(rng.sample(group, N_SAMPLE))

    def bins(keys: list[str]) -> list[list]:
        rows = []
        for lab, lo, hi in ROW_BINS:
            n = sum(1 for k in keys if lo <= nrows[k] <= hi)
            rows.append([lab, f"{n:,}", pct(n, len(keys))])
        return rows

    def per_dist(keys: list[str]) -> list[list]:
        c = Counter(p for k in keys for p in key_periods.get(k, ()))
        rows = [[p, f"{c[p]:,}", pct(c[p], len(keys))] for p in period_names]
        nop = sum(1 for k in keys if not key_periods.get(k))
        rows.append(["（没有时期分类）", f"{nop:,}", pct(nop, len(keys))])
        return rows

    group_stats = dict(n=len(group), usable=sum(1 for k in group if usable[k]), uncl=sum(1 for k in group if k in key_uncl),
                       rows=int(sum(nrows[k] for k in group)))

    def periods_of(k: str) -> str:
        return "; ".join(sorted(key_periods.get(k, ()), key=period_names.index))

    print(json.dumps(dict(group=group_stats, bins=bins(group), periods=per_dist(group), sample_bins=bins(sample)),
                     ensure_ascii=False, indent=1))
    if args.offline:
        for k in sample:
            print(f"{k}\t{nrows[k]}\t{periods_of(k)}")
        check(fp(FROZEN) == FROZEN, "冻结文件的指纹变了")
        return

    # ---- C, D: network (saved; never asked again)
    store = Store(allow_network=True)
    if args.test:
        k = sample[0]
        if args.test == "imslp":
            u, p, h = req_imslp(k); src = "imslp"
        elif args.test == "lobid":
            u, p, h = req_lobid(k); src = "lobid"
        elif args.test == "viaf":
            u, p, h = req_viaf(k); src = "viaf"
        elif args.test == "viaf_record":
            recs = viaf_records(store.get("viaf", *req_viaf(k)))
            check(bool(recs), "VIAF 第 1 人没有候选，换不了测试对象")
            vid = parse_viaf_cluster(recs[0])["viaf"]
            check(bool(vid), "VIAF 第 1 个候选读不出编号")
            u, p, h = req_viaf_record(vid); src = "viaf"
        else:
            u, p, h = req_wd_search(k); src = "wikidata"
        data = store.get(src, u, p, h)
        print(f"测试 {args.test}（{k}）：总请求 {store.total()}；状态 {store.meta[src].get('state')}")
        print(json.dumps(data, ensure_ascii=False)[:3000] if data is not None else "(无)")
        return

    limit_hit = False
    try:
        for s in SOURCES:
            if store.meta[s].get("state") in ("stopped", "complete"):
                continue
            print(f"联网：{s}", flush=True)
            for i, k in enumerate(sample, 1):
                if store.meta[s].get("state") == "stopped":
                    break
                if s == "imslp":
                    store.get(s, *req_imslp(k))
                elif s == "lobid":
                    store.get(s, *req_lobid(k))
                elif s == "viaf":
                    recs = viaf_records(store.get(s, *req_viaf(k)))
                    if recs and store.meta[s].get("state") != "stopped":
                        vid = parse_viaf_cluster(recs[0])["viaf"]
                        if vid:
                            store.get(s, *req_viaf_record(vid))
                else:
                    sr = store.get(s, *req_wd_search(k))
                    ids = [x["id"] for x in (sr or {}).get("search", [])]
                    if ids and store.meta[s].get("state") != "stopped":
                        store.get(s, *req_wd_entities(ids))
                if i % 10 == 0:
                    print(f"  {s} {i}/{N_SAMPLE}，总请求 {store.total()}", flush=True)
            if s == "wikidata" and store.meta[s].get("state") != "stopped":
                p27 = set()
                for k in sample:
                    sr = store.cached(s, *req_wd_search(k))
                    ids = [x["id"] for x in (sr["json"] if sr else {}).get("search", [])]
                    er = store.cached(s, *req_wd_entities(ids)) if ids else None
                    for ent in (er["json"].get("entities", {}) if er else {}).values():
                        if any(isinstance(v, dict) and v.get("id") == "Q5" for v in claim_values(ent, "P31")):
                            p27 |= {v["id"] for v in claim_values(ent, "P27") if isinstance(v, dict) and "id" in v}
                p27 = sorted(p27, key=lambda q: int(q[1:]))
                for j in range(0, len(p27), 50):
                    if store.meta[s].get("state") == "stopped":
                        break
                    store.get(s, *req_wd_labels(p27[j:j + 50]))
            if store.meta[s].get("state") != "stopped":
                store.meta[s]["state"] = "complete"
                store.save(s)
    except TotalLimit:
        limit_hit = True
        for s in SOURCES:
            if store.meta[s].get("state") == "open":
                store.meta[s].update(state="stopped", reason=f"总请求数到 {MAX_TOTAL}")
                store.save(s)

    # ---- parse
    rows_main, detail = [], []
    summary = Counter()
    link_types = Counter()
    wd_p27_label: dict[str, str] = {}
    for rec in store.logs["wikidata"]:
        if rec.get("params", {}).get("props") == "labels" and "json" in rec:
            for q, ent in rec["json"].get("entities", {}).items():
                wd_p27_label[q] = ent.get("labels", {}).get("en", {}).get("value", "")
    lobid_total: dict[str, int | None] = {}
    for k in sample:
        r_im = store.cached("imslp", *req_imslp(k))
        im = parse_imslp(r_im["json"] if r_im else None)
        r_lo = store.cached("lobid", *req_lobid(k))
        lo, lobid_total[k] = parse_lobid(r_lo["json"] if r_lo else None)
        r_vi = store.cached("viaf", *req_viaf(k))
        vrecs = [parse_viaf_cluster(c) for c in viaf_records(r_vi["json"] if r_vi else None)]
        vfull = None
        if vrecs and vrecs[0]["viaf"]:
            r_vf = store.cached("viaf", *req_viaf_record(vrecs[0]["viaf"]))
            if r_vf:
                vfull = parse_viaf_cluster(r_vf["json"])
        r_ws = store.cached("wikidata", *req_wd_search(k))
        ids = [x["id"] for x in (r_ws["json"] if r_ws else {}).get("search", [])]
        r_we = store.cached("wikidata", *req_wd_entities(ids)) if ids else None
        ents = r_we["json"].get("entities", {}) if r_we else {}
        wds = []
        n_nonhuman = 0
        for q in ids:
            ent = ents.get(q, {})
            if not any(isinstance(v, dict) and v.get("id") == "Q5" for v in claim_values(ent, "P31")):
                n_nonhuman += 1
                continue
            if len(wds) >= MAX_CAND:
                continue
            p839 = [v for v in claim_values(ent, "P839") if isinstance(v, str)]
            p27 = [(v["id"], wd_p27_label.get(v["id"], "")) if isinstance(v, dict) and "id" in v else (str(v), "")
                   for v in claim_values(ent, "P27")]
            wds.append({"qid": q, "label": ent.get("labels", {}).get("en", {}).get("value", ""),
                        "desc": ent.get("descriptions", {}).get("en", {}).get("value", ""),
                        "birth": "; ".join(wd_time(v) for v in claim_values(ent, "P569")),
                        "death": "; ".join(wd_time(v) for v in claim_values(ent, "P570")), "p27": p27, "p839": p839,
                        "p839_other": bool(p839) and all(normalize_p839(v) != k for v in p839),
                        "p839_same": any(normalize_p839(v) == k for v in p839)})
        # summary
        summary["imslp_found"] += im["found"]
        summary["imslp_dates"] += bool(im["born"] or im["died"])
        summary["imslp_natfield"] += bool(im["nationality_field"])
        summary["imslp_anylink"] += bool(im["links"])
        for lab in {lab for lab, _ in im["links"]}:
            link_types[lab] += 1
        summary["lobid_any"] += bool(lo)
        summary["lobid_area"] += any(c["area"] for c in lo)
        summary["viaf_any"] += bool(vrecs)
        summary["viaf_queried"] += r_vi is not None
        summary["viaf_nat"] += bool(vfull and vfull["nationality"])
        summary["viaf_nat_search"] += any(c["nationality"] for c in vrecs)
        summary["wd_any"] += bool(wds)
        summary["wd_queried"] += r_ws is not None
        summary["wd_p27"] += any(c["p27"] for c in wds)
        summary["wd_p839_other"] += any(c["p839_other"] for c in wds)
        summary["wd_p839_same"] += any(c["p839_same"] for c in wds)
        im_dates = " / ".join(x for x in (im["born"], im["died"]) if x) + (f"（Flourished: {im['flourished']}）" if im["flourished"] else "")
        if not im["found"]:
            im_dates = "（页面没取到）" if r_im is None else "（页面不存在）"
        cell_lo = "; ".join(f"{c['gnd']} / {c['birth'] or '?'}–{c['death'] or '?'} / {', '.join(area_short(a) for a in c['area']) or '无'}" for c in lo)
        cell_vi = "; ".join(f"{c['viaf']} / {c['birth'] or '?'}–{c['death'] or '?'} / 检索结果：{c['nationality'] or '无'}"
                            + (("，完整记录：" + (vfull["nationality"] or "无")) if (i == 0 and vfull) else ("，完整记录没取到" if i == 0 else ""))
                            for i, c in enumerate(vrecs))
        cell_wd = "; ".join(f"{c['qid']} / {c['birth'][:11] or '?'}–{c['death'][:11] or '?'} / "
                            + (", ".join((f"{lab}（{q}）" if lab else q) for q, lab in c["p27"]) or "无")
                            + (" ⚑P839≠key" if c["p839_other"] else "") for c in wds)
        def empty(src: str, rec) -> str:
            return "无候选" if rec is not None else f"（{SOURCE_NAMES[src]}已停，没查）"

        rows_main.append([k, nrows[k], periods_of(k) or "（无）", im_dates or "（页上没写）",
                          ("; ".join(u for _, u in im["links"]) or "无") if r_im else "（没查）",
                          cell_lo or empty("lobid", r_lo), cell_vi or empty("viaf", r_vi), cell_wd or empty("wikidata", r_ws)])
        detail.append(dict(key=k, im=im, lo=lo, lo_total=lobid_total[k], vi=vrecs, vi_queried=r_vi is not None, vfull=vfull, wd=wds, wd_ids=ids,
                           wd_nonhuman=n_nonhuman))

    after = fp(FROZEN)
    check(after == before, "冻结文件的指纹在运行中变了")
    n_req = {s: len(store.logs[s]) for s in SOURCES}

    # ---- report
    L: list[str] = []
    w = L.append
    w("# 无国籍组的其他国籍来源试探（用途 A，试探）")
    w("")
    w("**用途 A（会议报告的语料库偏差分析）。这是一次试探：只抽样，不全量配对；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，"
      "archive/frozen_2026-11-21/），也没有改任何现有数据文件；这里的数字不进报告。** 目的：三个国籍来源都没有国籍的作曲家，"
      "能不能从别的来源找到国籍。这里只列候选，不判断哪个候选是同一个人。")
    w("")
    w(f"- 脚本：bias_authority_probe.py（SHA-256 前 8 位 {script_sha}），运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w("")
    w("## 0. 数据来源说明")
    w("")
    w(f"- 名单：{LIST_NAME}（raw/imslp_piano_solo.csv，经 IMSLP r3 对照表套用复核修正表；去掉非人名后 {EXPECTED_DEN:,} 个 key）。")
    w("- 三个国籍来源（判断\"有没有\"的口径和 bias_imslp_nationality_full.py 相同，导入它的函数、读存盘结果，不重新联网）："
      "MB 国籍（nationality_approx，usable 的配对、新总表）；Wikidata 公民身份（P27，存盘的 out/bias_chapter/wikidata_probe/main.json，"
      "按 P839 逐字对 IMSLP key）；IMSLP 国籍分类（存盘的 out/bias_chapter/imslp_nationality_probe/responses.json，逐字对 IMSLP key）。"
      "IMSLP 时期分类读存盘的 out/bias_chapter/imslp_period_probe/responses.json。")
    w(f"- 无国籍组：三个国籍来源都没有的 key；样本：random.Random({SEED})，无国籍组按 key 排序后抽 {N_SAMPLE} 个。")
    w("- 这次联网的四个来源（原始回应全部存在 out/bias_chapter/authority_probe/，每个来源一个 .json 和一个 _meta.json；存盘的请求不再发）：")
    for s in SOURCES:
        m = store.meta[s]
        st = {"complete": "做完", "stopped": f"停掉（{' '.join(m.get('reason', '').split())}）", "open": "没做完"}[m.get("state", "open")]
        w(f"  - {SOURCE_NAMES[s]}：请求 {n_req[s]} 次（失败 {sum(1 for r in store.logs[s] if 'error' in r)} 次），"
          f"{m.get('first_utc', '')} 到 {m.get('last_utc', '')}（UTC），状态：{st}。")
    w(f"  - 一共 {store.total()} 次（上限 {MAX_TOTAL}{'，到了上限' if limit_hit else ''}）；任意两次请求之间至少 {INTERVAL} 秒。")
    w(f"- User-Agent：IMSLP 用前几轮的 `{IMSLP_UA}`；lobid-gnd、VIAF、Wikidata 用前几轮 Wikidata 的 `{OTHER_UA}`。都只写通用的研究用途，没有个人信息。")
    w("- 每个来源先只发 1 次试请求（第 1 个样本），确认格式后再跑 50 人；试请求的回应就是第 1 个样本的结果，没有重发。")
    w(f"- IMSLP 作曲家页：{nprobe.API_URL}，action=query、prop=revisions|extlinks、rvprop=content、rvslots=main、ellimit=max，"
      "一次一页 \"Category:<key>\"。生卒按上一轮的字段原样摘（Born Year/Month/Day、Died Year/Month/Day，没有时用 Birth Date、Death Date；"
      "有 Flourished 的另外写上；去掉维基标记，不推断）。外部链接只记网址里含 viaf.org、d-nb.info、id.loc.gov、wikidata.org、wikipedia.org、isni.org、rism 的，照原样记。")
    w(f"- lobid-gnd：{LOBID_URL}，q=IMSLP key 原样，filter=type:Person，format=json，size={MAX_CAND}（前 {MAX_CAND} 个候选）。")
    w(f"- VIAF：{VIAF_URL}（SRU），query=local.personalNames all \"IMSLP key 原样\"，maximumRecords={MAX_CAND}，httpAccept=application/json；"
      "每人只对第 1 个候选再取一次完整记录 https://viaf.org/viaf/<编号>/viaf.json，看有没有国籍字段（nationalityOfEntity）。")
    w(f"- Wikidata：{WD_URL}，wbsearchentities（language=en、type=item、limit={WD_SEARCH_LIMIT}），再用 wbgetentities 一次取回这些候选的"
      "英文标签、描述和全部 claims；只留 P31 = Q5 的，按搜索结果的顺序最多记 3 个。P27 的英文标签另用 wbgetentities（props=labels）批量取。"
      "**查询字符串不是 key 原样**：wbsearchentities 按标签和别名的开头匹配，英文标签是\"名 姓\"，所以把\"姓, 名\"翻成\"名 姓\""
      "（阶段 1 的 flip_comma_name；只有一个逗号时才翻），每人实际用的字符串列在附录。"
      + ("" if store.meta["wikidata"].get("state") == "complete" else
         "这次 Wikidata 中途停掉（见\"停掉的来源\"），P27 的英文标签没有取，表里只写 QID。"))
    w("")
    w("## A、最后的指纹")
    w("")
    w(md_table(["文件", "预期", "运行开始", "运行结束"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN]))
    w("")
    w(md_table(["上一轮和存盘文件", "预期", "运行时"], [[p, PREVIOUS[p], prev[p]] for p in PREVIOUS]))
    w("")
    w(f"## B. 无国籍组（{LIST_NAME}，逐字对 IMSLP key）")
    w("")
    gs = group_stats
    w(f"- {LIST_NAME}去掉非人名 {EXPECTED_DEN:,} 个 key；三个国籍来源至少一个有的 {any3:,}（{pct(any3, EXPECTED_DEN)}）；"
      f"**无国籍组 {gs['n']:,} 个（{pct(gs['n'], EXPECTED_DEN)}）**，合计 {gs['rows']:,} 行。")
    w(f"- 无国籍组里配上 MB（usable）的 {gs['usable']:,} 个（MB 国籍 nationality_approx 为空）；在 IMSLP 的 Category:People unclassified by nationality 里的 {gs['uncl']:,} 个。")
    w("")
    w(f"### B.1 {LIST_NAME}里的行数")
    w("")
    w(md_table(["行数", "无国籍组人数", "比例"], bins(group)))
    w("")
    w(md_table(["行数", "样本人数", "比例"], bins(sample)))
    w("")
    w("### B.2 IMSLP 时期分类（逐字对 IMSLP key；一人几个分类各算一次，比例的分母是人数）")
    w("")
    w(md_table(["IMSLP 时期分类", "无国籍组人数", "比例"], per_dist(group)))
    w("")
    w(md_table(["IMSLP 时期分类", "样本人数", "比例"], per_dist(sample)))
    w("")
    w("## C、D. 50 人的表")
    w("")
    w("GND 的国家代码是 geographicAreaCode 的 label，括号里是 id 里 # 后面的部分（完整 id 见附录）；VIAF 的国籍字段只看第 1 个候选的完整记录；"
      "Wikidata 的生卒是 P569、P570 的 time 值的前 11 个字符（完整值和 precision 见附录）；⚑P839≠key 表示这个候选有 P839、而且没有一个等于这个 key。"
      "\"?\" 表示这个来源没写。候选只按名字查到，**没有判断是不是同一个人**。")
    w("")
    w(md_table(["key", f"{LIST_NAME}行数", "IMSLP 时期分类", "IMSLP 页上写的生卒", "IMSLP 页上的外部规范档链接",
                "GND 候选（编号 / 生卒 / 国家代码）", "VIAF 候选（编号 / 生卒 / 国籍字段）", "Wikidata 候选（QID / 生卒 / P27）"],
               rows_main))
    w("")
    w("## E. 汇总（50 人）")
    w("")
    sm = summary
    w(md_table(["来源", "至少有 1 个候选（IMSLP：页面取到）", "至少有 1 个候选带国家或国籍字段", "说明"], [
        [SOURCE_NAMES["imslp"], sm["imslp_found"], sm["imslp_natfield"], f"页上写了生卒的 {sm['imslp_dates']}；\"国籍字段\"指页面模板的 Nationality 字段非空"],
        [SOURCE_NAMES["lobid"], sm["lobid_any"], sm["lobid_area"], "国家字段 = geographicAreaCode"],
        [SOURCE_NAMES["viaf"], sm["viaf_any"], sm["viaf_nat"], f"国籍字段 = 第 1 个候选完整记录的 nationalityOfEntity（完整记录一个也没取到，见\"停掉的来源\"）；检索结果里至少 1 个候选带这个字段的 {sm['viaf_nat_search']}；只查了 {sm['viaf_queried']} 人"],
        [SOURCE_NAMES["wikidata"], sm["wd_any"], sm["wd_p27"], f"只算 P31 = Q5；候选有 P839 且没有一个等于 key 的 {sm['wd_p839_other']} 人，有 P839 等于 key 的 {sm['wd_p839_same']} 人；只查了 {sm['wd_queried']} 人"],
    ]))
    w("")
    w(md_table(["IMSLP 页上的外部链接类型", "有这类链接的人数"],
               [[lab, link_types[lab]] for _, lab in AUTH_PATTERNS] + [["至少一类", sm["imslp_anylink"]]]))
    w("")
    w("## 停掉的来源")
    w("")
    stopped = [s for s in SOURCES if store.meta[s].get("state") == "stopped"]
    if not stopped:
        w("- 没有。")
    for s in stopped:
        m = store.meta[s]
        w(f"- {SOURCE_NAMES[s]}：{' '.join(m.get('reason', '').split())}（{m.get('stopped_utc', '')} UTC）。那次回应的前 300 个字符：")
        w("")
        w("```")
        w(m.get("body_head_300", ""))
        w("```")
        bad = [r for r in store.logs[s] if "error" in r or r.get("status") in (403, 429)]
        w("")
        w("  出错或被拒的请求：" + "; ".join(f"第 {r['n']} 次 {r['time_utc']} HTTP {r.get('status')} {r.get('final_url', r['url'])}" for r in bad)
          + f"。停掉之前这个来源成功的请求 {sum(1 for r in store.logs[s] if 'json' in r)} 次。")
    w("")
    w("## 附录：每人的候选明细")
    w("")
    for d in detail:
        k = d["key"]
        w(f"### {k}")
        w("")
        im = d["im"]
        w(f"- IMSLP 页：{'取到' if im['found'] else '没取到或不存在'}；生 `{im['born']}`，卒 `{im['died']}`"
          + (f"，Flourished `{im['flourished']}`" if im["flourished"] else "")
          + (f"；Nationality 字段 `{im['nationality_field']}`" if im["nationality_field"] else "") + "；外部规范档链接："
          + ("; ".join(f"{lab} {u}" for lab, u in im["links"]) or "无"))
        w(f"- GND（lobid-gnd，查询 `{k}`，命中总数 {d['lo_total']}）：" + ("无候选" if not d["lo"] else ""))
        for c in d["lo"]:
            w(f"  - {c['gnd']}｜{c['name']}｜生 {c['birth'] or '?'}｜卒 {c['death'] or '?'}｜geographicAreaCode "
              + ("; ".join(f"{a[1]} <{a[0]}>" for a in c["area"]) or "无") + f"｜professionOrOccupation {', '.join(c['prof']) or '无'}")
        w(f"- VIAF（查询 `local.personalNames all \"{k}\"`）：" + (("无候选" if d["vi_queried"] else "VIAF 已停，没查") if not d["vi"] else ""))
        for i, c in enumerate(d["vi"]):
            extra = ""
            if i == 0:
                extra = f"｜完整记录的国籍字段 {(d['vfull']['nationality'] or '无') if d['vfull'] else '没取到'}"
            w(f"  - {c['viaf']}｜{' / '.join(c['names']) or '?'}｜birthDate {c['birth'] or '?'}｜deathDate {c['death'] or '?'}｜来源机构 {', '.join(c['sources']) or '?'}"
              f"｜检索结果的 nationalityOfEntity {c['nationality'] or '无'}{extra}")
        w(f"- Wikidata（查询 `{wd_query(k)}`，搜索结果 {len(d['wd_ids'])} 个，其中不是 P31 = Q5 的 {d['wd_nonhuman']} 个）：" + ("无候选" if not d["wd"] else ""))
        for c in d["wd"]:
            w(f"  - {c['qid']}｜{c['label']}｜{c['desc'] or '（无描述）'}｜P569 {c['birth'] or '无'}｜P570 {c['death'] or '无'}｜P27 "
              + (", ".join((f"{lab}（{q}）" if lab else q) for q, lab in c["p27"]) or "无") + f"｜P839 {', '.join(c['p839']) or '无'}"
              + ("｜⚑P839 不等于这个 key" if c["p839_other"] else ""))
        w("")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    check(fp(FROZEN) == FROZEN, "写报告之后冻结文件的指纹变了")
    print(json.dumps(dict(requests=n_req, total=store.total(), states={s: store.meta[s].get("state") for s in SOURCES},
                          summary=summary, links=link_types), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
