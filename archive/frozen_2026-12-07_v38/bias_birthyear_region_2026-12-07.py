"""Purpose A: composers by birth-year group and world region, against the IMSLP piano list (round of 2026-12-07).

Three steps, each started by hand:
  python bias_birthyear_region_2026-12-07.py fetch --sample   one request of 50 IMSLP composer pages (trial), then stop
  python bias_birthyear_region_2026-12-07.py fetch            all other pages, 50 titles per request
  python bias_birthyear_region_2026-12-07.py analyse          no network; writes the report and the long CSV

Network (fetch only): https://imslp.org/api.php, GET, action=query, prop=revisions, rvprop=content, up to 50 titles per request, at
least 1.5 seconds between requests, a generic research User-Agent. Every request and its whole response is saved in
out/bias_chapter/imslp_birthyear_probe_2026-12-07/responses.json; meta.json holds the requests, times and the flag "complete".
A response that is not JSON stops the run at once; two failed requests in a row stop it. Titles already saved are not requested again.

Composers: the six lists of this round (IMSLP piano list, the reference; GiantMIDI-Piano composer table; PBSCR 100; MAESTRO; SMD;
MAPS MUS). The IMSLP key of every composer is the one of out/bias_chapter/era_periods_persons.csv (written by bias_era_periods.py
for tables 13 and 14): the key itself for the IMSLP list and PBSCR; the split key or the single IMSLP link of the MB composer for the
GiantMIDI-Piano composer table; the single IMSLP link of the MB composer for MAESTRO, SMD and MAPS, and for the two MAPS composers
without one the key from the archived IMSLP category page. PBSCR 100 is the 100 keys of raw/pbscr/100_class_list.txt.

Nationality (as in tables 15 to 17): the MB nationality (nationality_approx) and the IMSLP nationality categories are kept apart;
a composer with n mapped IMSLP categories counts 1/n in each (validation/imslp_category_map.csv). The nine kept regions are merged
into their countries and mapped to the six UN M49 regions with validation/region_map.csv. The per-region totals are checked against
results/table15_europe_share_by_source.csv.

Birth-year sources: (1) the IMSLP composer page (field "Born Year" of the person template, see the report for the forms found);
(2) the MB birth year of the usable match (frozen composer master table, or the reviewed match table of the list); (3) the Wikidata
birth year (P569 of the items whose IMSLP ID equals the IMSLP key, saved query out/bias_chapter/wikidata_probe/main.json).
Birth-year groups as in results/table5_birth_years.csv.

Writes only new dated files: out/bias_chapter/imslp_birthyear_probe_2026-12-07/ (fetch), out/bias_chapter/birthyear_region_2026-12-07.md
and out/bias_chapter/birthyear_region_2026-12-07.csv (analyse). Refuses to overwrite the report or the CSV.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import csv
import hashlib
import io
import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

import requests

from half_up import half_up, percent

BASE = Path(__file__).resolve().parent
PROBE_DIR = BASE / "out" / "bias_chapter" / "imslp_birthyear_probe_2026-12-07"
RESPONSES = PROBE_DIR / "responses.json"
META = PROBE_DIR / "meta.json"
TRIAL = PROBE_DIR / "trial.md"
REPORT = BASE / "out" / "bias_chapter" / "birthyear_region_2026-12-07.md"
CSV_OUT = BASE / "out" / "bias_chapter" / "birthyear_region_2026-12-07.csv"
NOT_GROUPED = BASE / "out" / "bias_chapter" / "birthyear_region_2026-12-07_not_grouped.csv"
PERIODS = BASE / "out" / "bias_chapter" / "era_periods_persons.csv"
PERSONS = BASE / "out" / "bias_chapter" / "nationality_merged_persons.csv"
CATMAP = BASE / "validation" / "imslp_category_map.csv"
REGIONMAP = BASE / "validation" / "region_map.csv"
LIST100 = BASE / "raw" / "pbscr" / "100_class_list.txt"
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
MAESTRO_MAP = BASE / "out" / "stage1_composer" / "composer_map_maestro.csv"
WD_MAIN = BASE / "out" / "bias_chapter" / "wikidata_probe" / "main.json"
TABLE5 = BASE / "results" / "table5_birth_years.csv"
TABLE15 = BASE / "results" / "table15_europe_share_by_source.csv"
SHA = {PERIODS: "d0c140da", PERSONS: "3af7e094", CATMAP: "76201c4a", REGIONMAP: "ec94acdf", LIST100: "600c61ff",
       MASTER: "1c9c6b27", WD_MAIN: "e8f72d8c"}

API_URL = "https://imslp.org/api.php"
USER_AGENT = ("PianoCorpusBiasProbe/0.2 (academic research on classical piano corpus metadata; "
              "read-only, one-off probe of IMSLP composer birth years)")
INTERVAL = 1.5
TIMEOUT = 60
BATCH = 50
SAMPLE_SEED = 20261207

REF = "IMSLP 钢琴曲表"
PB100 = "PBSCR 100"
LISTS = [REF, "GiantMIDI 作者作曲家表", PB100, "MAESTRO", "SMD", "MAPS（MUS 子集）"]
CORPORA = LISTS[1:]
EN = {REF: "IMSLP piano list", "GiantMIDI 作者作曲家表": "GiantMIDI-Piano composer table", PB100: "PBSCR 100",
      "MAESTRO": "MAESTRO", "SMD": "SMD", "MAPS（MUS 子集）": "MAPS MUS"}
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
FIG_GROUP = {"England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom", "Northern Ireland": "United Kingdom",
             "Flanders": "Belgium", "Wallonie": "Belgium", "Québec": "Canada", "País Vasco": "Spain", "Galicia": "Spain"}
NAT_SOURCES = ["MB nationality", "IMSLP nationality category"]
BIRTH_SOURCES = ["IMSLP composer page", "MusicBrainz", "Wikidata"]
GROUPS = (["before 1600"] + [f"{y}-{y + 49}" for y in range(1600, 2000, 50)] + ["2000 or later"])


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def rel(p: Path) -> str:
    return p.relative_to(BASE).as_posix() if p.is_relative_to(BASE) else str(p)


def birth_group(y: int) -> str:
    if y < 1600:
        return "before 1600"
    if y >= 2000:
        return "2000 or later"
    lo = 1600 + (y - 1600) // 50 * 50
    return f"{lo}-{lo + 49}"


# ---------------------------------------------------------------- composers and IMSLP keys

def load_keys() -> dict[str, list[dict]]:
    """Per list: rows {key, gid, ikey}. Uses the IMSLP keys of era_periods_persons.csv (the join of table 13)."""
    for p in (PERIODS, LIST100):
        check(sha8(p) == SHA[p], f"{p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {SHA[p]}")
    rows = defaultdict(list)
    with open(PERIODS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows[r["list"]].append({"key": r["key"], "gid": r["mb_gid"], "ikey": r["imslp_key"], "ikey_from": r["imslp_key_from"]})
    from urllib.parse import unquote

    def norm(v: str) -> str:  # as normalize_p839 in bias_wikidata_probe.py
        s = unquote(v).replace("_", " ").strip()
        return s[len("Category:"):] if s.startswith("Category:") else s
    keys100 = [norm(l) for l in LIST100.read_text(encoding="utf-8").splitlines() if l.strip()]
    pb = {r["key"]: r for r in rows["PBSCR 元数据全集"]}
    check(len(keys100) == 100 and set(keys100) <= set(pb), "PBSCR 100 keys")
    rows[PB100] = [pb[k] for k in keys100]
    out = {name: rows[name] for name in LISTS}
    expected = {REF: 10485, "GiantMIDI 作者作曲家表": 2783, PB100: 100, "MAESTRO": 43, "SMD": 11, "MAPS（MUS 子集）": 24}
    for name, n in expected.items():
        check(len(out[name]) == n, f"{name}: {len(out[name])} composers, expected {n}")
    return out


def all_titles(keys: dict[str, list[dict]]) -> list[str]:
    return sorted({"Category:" + r["ikey"] for name in LISTS for r in keys[name] if r["ikey"]})


# ---------------------------------------------------------------- fetch

def load_log() -> list[dict]:
    return json.loads(RESPONSES.read_text(encoding="utf-8")) if RESPONSES.exists() else []


def page_texts(log: list[dict]) -> dict[str, dict]:
    """Requested title -> {"status": "ok"|"missing"|"invalid"|"no content", "text": wikitext, "final": title after normalisation}."""
    got: dict[str, dict] = {}
    for rec in log:
        if "response" not in rec:
            continue
        q = rec["response"].get("query", {})
        norm = {n["from"]: n["to"] for n in q.get("normalized", [])}
        by_title = {p["title"]: p for p in q.get("pages", {}).values()}
        for t in rec["titles"]:
            final = norm.get(t, t)
            p = by_title.get(final)
            if p is None:
                continue
            if "missing" in p:
                got[t] = {"status": "missing", "text": "", "final": final}
            elif "invalid" in p:
                got[t] = {"status": "invalid", "text": "", "final": final}
            elif p.get("revisions"):
                rv = p["revisions"][0]
                text = rv.get("*") if "*" in rv else rv.get("slots", {}).get("main", {}).get("*", "")
                got[t] = {"status": "ok", "text": text, "final": final}
            elif t not in got:
                got[t] = {"status": "no content", "text": "", "final": final}
    return got


class Fetcher:
    def __init__(self, log: list[dict]) -> None:
        self.log = log
        self.last = 0.0
        self.errors_in_row = 0

    def save(self) -> None:
        PROBE_DIR.mkdir(parents=True, exist_ok=True)
        RESPONSES.write_text(json.dumps(self.log, ensure_ascii=False), encoding="utf-8")

    def get(self, titles: list[str]) -> None:
        params = {"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json",
                  "titles": "|".join(titles)}
        while True:
            wait = self.last + INTERVAL - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            rec = {"n": len(self.log) + 1, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "titles": titles}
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
                    self.save()
                    stop(f"request {rec['n']}: the answer is not JSON (HTTP {r.status_code}, {rec['content_type']}); start: {r.text[:300]!r}")
                if r.status_code != 200 or not isinstance(data, dict) or "error" in data:
                    raise RuntimeError(f"HTTP {r.status_code}; {str(data.get('error') if isinstance(data, dict) else data)[:300]}")
            except (requests.RequestException, RuntimeError) as e:
                self.last = time.monotonic()
                rec["error"] = f"{type(e).__name__}: {e}"
                self.log.append(rec)
                self.save()
                self.errors_in_row += 1
                print(f"  request {rec['n']} failed: {rec['error']}", flush=True)
                if self.errors_in_row >= 2:
                    stop(f"two failed requests in a row; last: {rec['error']}")
                continue
            self.errors_in_row = 0
            rec["response"] = data
            self.log.append(rec)
            self.save()
            return


def write_meta(log: list[dict], titles: list[str], complete: bool, note: str) -> None:
    got = page_texts(log)
    meta = {"complete": complete, "api": API_URL, "user_agent": USER_AGENT, "interval_seconds": INTERVAL, "batch": BATCH,
            "titles_wanted": len(titles), "titles_answered": sum(1 for t in titles if t in got),
            "status_counts": dict(Counter(got[t]["status"] for t in titles if t in got)),
            "requests": len(log), "requests_failed": sum(1 for r in log if "error" in r),
            "first_request_utc": log[0]["time_utc"] if log else "", "last_request_utc": log[-1]["time_utc"] if log else "",
            "sample_seed": SAMPLE_SEED, "note": note,
            "request_list": [{"n": r["n"], "time_utc": r["time_utc"], "titles": len(r["titles"]), "status": r.get("status"),
                              "error": r.get("error", "")} for r in log]}
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


def fetch(sample: bool) -> None:
    keys = load_keys()
    titles = all_titles(keys)
    log = load_log()
    if META.exists() and json.loads(META.read_text(encoding="utf-8")).get("complete"):
        print("meta.json says complete; nothing to fetch")
        return
    f = Fetcher(log)
    if sample:
        if log:
            stop("responses already saved; the trial is the first request only")
        pick = sorted(random.Random(SAMPLE_SEED).sample(titles, BATCH))
        f.get(pick)
        write_meta(f.log, titles, False, "trial of 50 pages done; full run not yet")
        print(f"trial: 1 request, {len(pick)} titles; {len(titles)} titles in all")
        return
    for attempt in range(2):
        got = page_texts(f.log)
        # pass 1: titles never answered; pass 2: titles answered without content (a response cut by the API size limit)
        todo = ([t for t in titles if t not in got] if attempt == 0
                else [t for t in titles if t in got and got[t]["status"] == "no content"])
        print(f"pass {attempt + 1}: {len(todo)} titles to request", flush=True)
        for i in range(0, len(todo), BATCH):
            f.get(todo[i:i + BATCH])
            if (i // BATCH) % 20 == 0:
                print(f"  {i + BATCH} of {len(todo)}", flush=True)
    got = page_texts(f.log)
    missing = [t for t in titles if t not in got]
    write_meta(f.log, titles, not missing, "full run" + (f"; {len(missing)} titles without an answer" if missing else ""))
    check(not missing, f"{len(missing)} titles without an answer, e.g. {missing[:5]}")
    print(f"done: {len(f.log)} requests in all; status counts {Counter(got[t]['status'] for t in titles)}")


# ---------------------------------------------------------------- reading the birth year of an IMSLP composer page

FIELD_RX = {f: re.compile(r"\|\s*" + f + r"\s*=([^|\n]*)") for f in ("Born Year", "Birth Date", "Flourished")}
CLASSES = ["exact year", "c. year", "year with ?", "fl. only", "century or decade only", "range or alternatives", "other text", "no birth year"]
GROUPED = {"exact year", "c. year", "year with ?"}


def clean(v: str) -> str:
    v = re.sub(r"<!--.*?-->", "", v).replace("&nbsp;", " ").replace("[[", "").replace("]]", "")
    return re.sub(r"\s+", " ", v).strip()


def read_value(v: str) -> tuple[str, int | None]:
    """One field value -> (class, year). Only a single stated year is read; nothing is guessed."""
    s = clean(v)
    if not s or s in ("?", "??", "???"):  # "?" alone states that the year is not known
        return "no birth year", None
    low = s.casefold()
    if re.fullmatch(r"\d{3,4}", s):
        return "exact year", int(s)
    m = (re.fullmatch(r"(\d{4})[-.](\d{1,2})[-.](\d{1,2})", s)  # a full date: 1850-03-12, 1927.11.08
         or re.fullmatch(r"(\d{4}) [A-Za-z]+ (\d{1,2})", s))  # 1738 April 10
    if m:
        return "exact year", int(m.group(1))
    m = re.fullmatch(r"(?:\d{1,2}\.? )?(?:[A-Za-z]+\.? )?(\d{1,2},? )?(\d{4})", s)  # "12 March 1850", "March 12, 1850"
    if m and re.search(r"[A-Za-z]", s) and not re.search(r"c\.|ca\b|circa|fl|century|cent\.|before|after|or\b", low):
        return "exact year", int(m.group(2))
    if re.search(r"\bfl\b|fl\.|flourish", low):
        return "fl. only", None
    # a "?" is accepted after a four-digit year only: "185?" is a decade, not the year 185
    m = (re.fullmatch(r"(?:c\.a\.|c\.|ca\.?|circa|c)\s*(\d{3,4})", low)
         or re.fullmatch(r"(?:c\.a\.|c\.|ca\.?|circa|c)\s*(\d{4})\s*\?", low)
         or re.fullmatch(r"(\d{3,4})\s*(?:c\.|ca\.?|circa)", low))
    if m:
        return "c. year", int(m.group(1))
    m = re.fullmatch(r"(\d{4})\s*\?", s)
    if m:
        return "year with ?", int(m.group(1))
    # "18" is the first two digits of the year (18__): only the century is known
    if (re.fullmatch(r"\d{2}(\?\?|__|xx)?", low) or re.fullmatch(r"\d{3}(\?|_|x)", low)
            or re.search(r"century|cent\.|\d{1,2}(st|nd|rd|th)\b|\d{3}0s\b", low)):
        return "century or decade only", None
    if re.search(r"\d{3,4}\s*(-|–|/|or\b|to\b)\s*\d{1,4}|\bor\b|between|before|after", low):
        return "range or alternatives", None
    return "other text", None


READ_TESTS = [("1850", "exact year", 1850), ("ca.1850", "c. year", 1850), ("c. 1850", "c. year", 1850), ("1774 ca.", "c. year", 1774),
              ("c.a.1830", "c. year", 1830), ("ca.1877?", "c. year", 1877), ("ca.950", "c. year", 950), ("1850?", "year with ?", 1850),
              ("185?", "century or decade only", None), ("18", "century or decade only", None), ("18??", "century or decade only", None),
              ("19th century", "century or decade only", None), ("1850s", "century or decade only", None),
              ("1850 or 1851", "range or alternatives", None), ("1881/2", "range or alternatives", None),
              ("1850-1851", "range or alternatives", None), ("before 1874", "range or alternatives", None),
              ("1850-03-12", "exact year", 1850), ("1927.11.08", "exact year", 1927), ("1738 April 10", "exact year", 1738), ("12 March 1850", "exact year", 1850), ("March 12, 1850", "exact year", 1850),
              ("fl.1872", "fl. only", None), ("{{fl}}1868", "fl. only", None), ("?", "no birth year", None),
              ("bap. 31 June 1831", "other text", None), ("by 28 January 1740", "other text", None), ("<1996>", "other text", None)]


def read_tests() -> int:
    for v, cls, y in READ_TESTS:
        check(read_value(v) == (cls, y), f"read_value({v!r}) = {read_value(v)}, expected {(cls, y)}")
    return len(READ_TESTS)


def read_page(text: str) -> dict:
    """The birth year of one page: field "Born Year" first, else "Birth Date"; "Flourished" only for the class "fl. only"."""
    vals = {f: (rx.search(text).group(1) if rx.search(text) else None) for f, rx in FIELD_RX.items()}
    out = {"born_year": vals["Born Year"], "birth_date": vals["Birth Date"], "flourished": vals["Flourished"]}
    used = None
    for f in ("Born Year", "Birth Date"):
        if vals[f] is not None and clean(vals[f]):
            used = f
            break
    if used is None:
        cls, y = "no birth year", None
        if vals["Flourished"] is not None and clean(vals["Flourished"]):
            cls = "fl. only"
    else:
        cls, y = read_value(vals[used])
        if cls == "no birth year" and vals["Flourished"] is not None and clean(vals["Flourished"]):
            cls = "fl. only"  # birth field "?" and a flourished date
    out.update({"field": used or "", "value": clean(vals[used]) if used else "", "class": cls, "year": y})
    if used == "Born Year" and vals["Birth Date"] is not None and clean(vals["Birth Date"]):
        c2, y2 = read_value(vals["Birth Date"])
        out["second"] = (c2, y2)
    return out


def trial_report() -> None:
    log = load_log()
    check(len(log) >= 1 and "response" in log[0] and len(log[0]["titles"]) == BATCH, "no saved trial request")
    got = page_texts(log[:1])
    rows = [(t, read_page(g["text"])) for t, g in sorted(got.items()) if g["status"] == "ok"]
    has = {f: sum(1 for g in got.values() if rx.search(g["text"])) for f, rx in FIELD_RX.items()}
    both = sum(1 for g in got.values() if FIELD_RX["Born Year"].search(g["text"]) and FIELD_RX["Birth Date"].search(g["text"]))
    filled = {f: sum(1 for g in got.values() if rx.search(g["text"]) and clean(rx.search(g["text"]).group(1))) for f, rx in FIELD_RX.items()}
    L = ["# Trial of 50 IMSLP composer pages (2026-12-07)", "",
         "Purpose A. The first request of bias_birthyear_region_2026-12-07.py (`fetch --sample`): 50 titles drawn from the "
         f"{len(all_titles(load_keys())):,} IMSLP keys of the six lists with random.Random({SAMPLE_SEED}), one API request at "
         f"{log[0]['time_utc']} (UTC). Pages answered: {len(got)}, with content: {len(rows)}.", "",
         "## Fields", "",
         "The pages use the template `{{#fte:person ...}}`. The birth date is in one of two fields:", "",
         f"- `|Born Year=...|Born Month=...|Born Day=...` (and the same for Died): field present on {has['Born Year']} pages, "
         f"filled on {filled['Born Year']};",
         f"- a free-text `|Birth Date=...` (with `|Death Date=...`): present on {has['Birth Date']} pages, filled on {filled['Birth Date']};",
         f"- both fields present: {both} pages.", "",
         "A separate field `|Flourished=...` holds the years of activity. It is not a birth year; this round uses it only to "
         "count pages whose only date is a flourished date.", "",
         "## Forms seen in the trial", "",
         "| Composer page | Field used | Value | Flourished | Class | Year |", "|---|---|---|---|---|---|"]
    for t, r in rows:
        L.append(f"| {t[9:]} | {r['field'] or '(none)'} | {r['value']} | {clean(r['flourished'] or '')} | {r['class']} | {r['year'] or ''} |")
    cnt = Counter(r["class"] for _, r in rows)
    vals = Counter((r["field"], r["value"]) for _, r in rows if r["field"] and r["class"] != "exact year")
    flv = sorted({clean(r["flourished"] or "") for _, r in rows if r["class"] == "fl. only"} - {""})
    L += ["", "Classes: " + "; ".join(f"{c} {cnt[c]}" for c in CLASSES if cnt[c]) + ".", "",
          f"Forms in a birth field other than a plain year: " + "; ".join(f"`{v}` in {f}" for (f, v) in sorted(vals)) + ". "
          f"Values of `Flourished` on pages without a birth year: " + "; ".join(f"`{v}`" for v in flv) + ". "
          "The reading rules for the full run are in the main report.", ""]
    TRIAL.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {TRIAL.relative_to(BASE)}; classes {dict(cnt)}")


# ---------------------------------------------------------------- exact Poisson interval (Ulm 1990)

def gamma_p(a: float, x: float) -> float:
    """Regularised lower incomplete gamma P(a, x) (series or continued fraction, as in Numerical Recipes)."""
    if x <= 0:
        return 0.0
    lg = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(100000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return s * math.exp(-x + a * math.log(x) - lg)
    b, c, d = x + 1 - a, 1e300, 1.0 / (x + 1 - a)
    h = d
    for i in range(1, 100000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        h *= d * c
        if abs(d * c - 1) < 1e-15:
            break
    return 1.0 - math.exp(-x + a * math.log(x) - lg) * h


def gamma_ppf(p: float, a: float) -> float:
    lo, hi = 0.0, max(10.0, a * 4 + 50)
    for _ in range(200):
        mid = (lo + hi) / 2
        if gamma_p(a, mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ulm(o: Fraction, e: Fraction) -> tuple[float, float]:
    """95% interval of O/E: lower chi2(2O, 0.025)/2/E, upper chi2(2(O+1), 0.975)/2/E (Ulm 1990), written with the gamma
    quantile, which is the same for an integer O and is defined for a fractional O (counts with 1/n weights)."""
    of, ef = float(o), float(e)
    lo = gamma_ppf(0.025, of) / ef if of > 0 else 0.0
    return lo, gamma_ppf(0.975, of + 1) / ef


# ---------------------------------------------------------------- analysis

def fmt(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else half_up(x, 2)


def fl2(x: float) -> str:
    """A float bound rounded half up to 2 decimals (from its shortest decimal form)."""
    return half_up(Fraction(repr(x)), 2)


def pct(a, b) -> str:
    return percent(a, b) if b else ""


def md_table(header: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]


def analyse() -> None:
    import pandas as pd
    with contextlib.redirect_stdout(io.StringIO()):
        from bias_wikidata_birthcheck import wd_year
        from bias_wikidata_probe import qid
        from stage1_composer_alignment_pbscr import load_reviewed_pbscr
        from stage1_r3_review import load_reviewed_map
    for p in (REPORT, CSV_OUT, NOT_GROUPED):
        check(not p.exists(), f"{rel(p)} exists; this script does not overwrite")
    for p, v in SHA.items():
        check(sha8(p) == v, f"{p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    n_read_tests = read_tests()
    meta = json.loads(META.read_text(encoding="utf-8"))
    check(meta.get("complete") is True, "meta.json is not complete; run fetch first")
    log = load_log()
    pages = page_texts(log)
    keys = load_keys()
    titles = all_titles(keys)
    check(all(t in pages for t in titles), "a title without a saved answer")
    list_rename = next(ast.literal_eval(n.value) for n in ast.parse((BASE / "make_results_tables.py").read_text(encoding="utf-8")).body
                       if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "LIST_RENAME")
    internal = {REF: "IMSLP solo piano list", "GiantMIDI 作者作曲家表": "GiantMIDI-Piano composer list", PB100: "PBSCR 100-composer list",
                "MAESTRO": "MAESTRO", "SMD": "SMD", "MAPS（MUS 子集）": "MAPS (MUS subset)"}
    OUTNAME = {k: list_rename[v] for k, v in internal.items()}

    # ---- nationality and regions
    with open(CATMAP, encoding="utf-8-sig", newline="") as f:
        cmap = {r["imslp_category"]: r["merged_label"] for r in csv.DictReader(f)}
    with open(REGIONMAP, encoding="utf-8-sig", newline="") as f:
        rmap = {r["label"]: r["region"] for r in csv.DictReader(f)}
    nat_rows: dict[tuple, dict] = {}
    with open(PERSONS, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            nat_rows[(r["名单"], r["key"])] = r

    def regions_of(r: dict, src: str) -> dict[str, Fraction]:
        if src == "MB nationality":
            w = {r["MB 国籍原值"]: Fraction(1)} if r["MB 国籍原值"] else {}
        else:
            cats = r["IMSLP 原标签"].split("; ") if r["IMSLP 原标签"] else []
            labels = sorted({cmap[c] for c in cats if cmap[c]})
            w = {l: Fraction(1, len(labels)) for l in labels}
        out: dict[str, Fraction] = defaultdict(Fraction)
        for l, v in w.items():
            g = FIG_GROUP.get(l, l)
            check(g in rmap, f"label {g!r} not in the region map")
            out[rmap[g]] += v
        return dict(out)

    # ---- MB birth years (as source (a) of bias_era_sources.py)
    master = pd.read_csv(MASTER, dtype=str, keep_default_na=False).set_index("mb_gid")
    mb_birth = {g: master.at[g, "mb_birth_year"] for g in master.index}
    with contextlib.redirect_stdout(io.StringIO()):
        extra = {"manual": load_reviewed_map("manual_checked")[0], "pbscr": load_reviewed_pbscr(),
                 "maestro": pd.read_csv(MAESTRO_MAP, dtype=str, keep_default_na=False)}
    for name, m in extra.items():
        u = m[m["usable_for_corpus"] == "yes"]
        for g, b in zip(u["mb_gid"], u["mb_birth_year"]):
            if g in mb_birth:
                check(mb_birth[g] == b, f"MB birth year of {g} differs between the master table and the {name} map")
            else:
                mb_birth[g] = b

    # ---- Wikidata birth years by IMSLP key (as source (e) of bias_era_sources.py)
    wd = json.loads(WD_MAIN.read_text(encoding="utf-8"))
    item_p839, item_birth = defaultdict(set), defaultdict(set)
    for bnd in wd["results"]["bindings"]:
        it = qid(bnd["item"]["value"])
        item_p839[it].add(bnd["imslp"]["value"])
        if "dob" in bnd and bnd["dob"]["type"] == "literal":
            y = wd_year(bnd["dob"]["value"])
            if y is not None:
                item_birth[it].add(y)
    from urllib.parse import unquote
    key_wd: dict[str, set] = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            s = unquote(v).replace("_", " ").strip()
            key_wd[s[len("Category:"):] if s.startswith("Category:") else s] |= item_birth[it]

    # ---- one record per composer and list
    people: dict[str, list[dict]] = {}
    for name in LISTS:
        src_list = "PBSCR 元数据全集" if name == PB100 else name
        recs = []
        for k in keys[name]:
            nr = nat_rows[(src_list, k["key"])]
            check(nr["mb_gid"] == k["gid"], f"{name} {k['key']}: gid differs between the two persons tables")
            rec = {"key": k["key"], "gid": k["gid"], "ikey": k["ikey"],
                   "regions": {s: regions_of(nr, s) for s in NAT_SOURCES}}
            # IMSLP composer page
            if not k["ikey"]:
                rec["imslp"] = {"class": "no IMSLP key", "year": None}
            else:
                pg = pages["Category:" + k["ikey"]]
                rec["imslp"] = read_page(pg["text"]) if pg["status"] == "ok" else {"class": f"page {pg['status']}", "year": None}
            # MB
            b = mb_birth.get(k["gid"], "") if k["gid"] else ""
            check(not k["gid"] or k["gid"] in mb_birth, f"{name}: gid {k['gid']} without an MB record")
            rec["mb"] = int(b) if b else None
            # Wikidata
            ys = sorted(key_wd.get(k["ikey"], ())) if k["ikey"] else []
            rec["wd_n"] = len(ys)
            rec["wd"] = ys[0] if len(ys) == 1 else None
            rec["year"] = {"IMSLP composer page": rec["imslp"]["year"] if rec["imslp"]["class"] in GROUPED else None,
                           "MusicBrainz": rec["mb"], "Wikidata": rec["wd"]}
            recs.append(rec)
        people[name] = recs

    # ---- check 1: regions against table 15 (MB and IMSLP versions)
    with open(TABLE15, encoding="utf-8", newline="") as f:
        t15 = {(r["list"], r["version"]): r for r in csv.DictReader(f)}
    n15 = 0
    for name in LISTS:
        for src, ver in (("MB nationality", "mb"), ("IMSLP nationality category", "imslp")):
            row = t15[(OUTNAME[name], ver)]
            has = [p for p in people[name] if p["regions"][src]]
            check(str(len(has)) == row["composers_with_nationality"], f"table15 {name} {ver}: persons")
            for reg in REGIONS:
                tot = sum((p["regions"][src].get(reg, Fraction(0)) for p in has), Fraction(0))
                col = reg.lower().replace(" ", "_") + "_composers"
                check(fmt(tot) == row[col], f"table15 {name} {ver} {reg}: {fmt(tot)} vs {row[col]}")
                n15 += 1
    # ---- check 2: MB birth groups of all composers against table 5
    with open(TABLE5, encoding="utf-8", newline="") as f:
        t5 = [r for r in csv.DictReader(f)]
    t5_groups = [r["musicbrainz_birth_year"] for r in t5 if r["list"] == OUTNAME[REF]][:len(GROUPS)]
    check(t5_groups == GROUPS, f"table5 groups {t5_groups}")
    n5 = 0
    for name in LISTS:
        c = Counter(birth_group(p["mb"]) for p in people[name] if p["mb"] is not None)
        for r in t5:
            if r["list"] == OUTNAME[name] and r["musicbrainz_birth_year"] in GROUPS:
                # table5 leaves the empty groups of SMD blank (the report it copies did not list them)
                check(str(c[r["musicbrainz_birth_year"]]) == (r["composers"] or "0"), f"table5 {name} {r['musicbrainz_birth_year']}")
                n5 += 1
    print(f"checks: table15 {n15} cells, table5 {n5} cells, all equal")

    # ---- the long CSV, built first; the report reads its numbers from these rows
    rows: list[dict] = []
    COLS = ["table", "list", "nationality_source", "birthyear_source", "birth_group", "region", "composers", "share_of_row",
            "row_total", "missing_birthyear", "reference_share", "expected", "ratio", "ci_low", "ci_high", "note"]

    def add(**kw):
        rows.append({c: kw.get(c, "") for c in COLS})

    cov = {}  # (name, nat, region) -> (total, {bsrc: with})
    dist = {}  # (name, nat, bsrc) -> {group: {region: Fraction}}, missing
    for name in LISTS:
        for nat in NAT_SOURCES:
            has = [p for p in people[name] if p["regions"][nat]]
            for reg in REGIONS + ["all regions"]:
                w = (lambda p: Fraction(1)) if reg == "all regions" else (lambda p, reg=reg: p["regions"][nat].get(reg, Fraction(0)))
                tot = sum((w(p) for p in has), Fraction(0))
                withs = {b: sum((w(p) for p in has if p["year"][b] is not None), Fraction(0)) for b in BIRTH_SOURCES}
                cov[(name, nat, reg)] = (tot, withs)
                for b in BIRTH_SOURCES:
                    add(table="coverage", list=OUTNAME[name], nationality_source=nat, birthyear_source=b, birth_group="any",
                        region=reg, composers=fmt(withs[b]), share_of_row=pct(withs[b], tot), row_total=fmt(tot),
                        missing_birthyear=fmt(tot - withs[b]))
            for b in BIRTH_SOURCES:
                g: dict[str, dict] = {gr: defaultdict(Fraction) for gr in GROUPS + ["no birth year"]}
                for p in has:
                    y = p["year"][b]
                    gr = birth_group(y) if y is not None else "no birth year"
                    for reg, v in p["regions"][nat].items():
                        g[gr][reg] += v
                missing = sum(g["no birth year"].values(), Fraction(0))
                dist[(name, nat, b)] = (g, missing)
                for gr in GROUPS + ["no birth year"]:
                    rt = sum(g[gr].values(), Fraction(0))
                    for reg in REGIONS:
                        add(table="distribution", list=OUTNAME[name], nationality_source=nat, birthyear_source=b, birth_group=gr,
                            region=reg, composers=fmt(g[gr][reg]), share_of_row=pct(g[gr][reg], rt), row_total=fmt(rt),
                            missing_birthyear=fmt(missing))

    # ---- outside Europe by group and the era-adjusted ratio
    ratios = {}
    outside = lambda d: sum(d.values(), Fraction(0)) - d.get("Europe", Fraction(0))
    for nat in NAT_SOURCES:
        for b in BIRTH_SOURCES:
            ref, _ = dist[(REF, nat, b)]
            for name in LISTS:
                g, missing = dist[(name, nat, b)]
                o_all, e_all, undefined = Fraction(0), Fraction(0), []
                for gr in GROUPS:
                    n_g = sum(g[gr].values(), Fraction(0))
                    r_g = sum(ref[gr].values(), Fraction(0))
                    o_g = outside(g[gr])
                    s_ref = outside(ref[gr]) / r_g if r_g else None
                    add(table="outside_europe", list=OUTNAME[name], nationality_source=nat, birthyear_source=b, birth_group=gr,
                        region="outside Europe", composers=fmt(o_g), share_of_row=pct(o_g, n_g), row_total=fmt(n_g),
                        missing_birthyear=fmt(missing), reference_share=pct(outside(ref[gr]), r_g))
                    if name == REF or not n_g:
                        continue
                    if s_ref is None:
                        undefined.append(gr)
                        continue
                    o_all += o_g
                    e_all += n_g * s_ref
                if name == REF:
                    continue
                if undefined:
                    ratios[(name, nat, b)] = None
                    add(table="ratio", list=OUTNAME[name], nationality_source=nat, birthyear_source=b, birth_group="all groups",
                        region="outside Europe", note="no reference composers in " + ", ".join(undefined))
                    continue
                lo, hi = ulm(o_all, e_all) if e_all else (None, None)
                note = "E < 5" if e_all < 5 else ""
                ratios[(name, nat, b)] = (o_all, e_all, lo, hi, note)
                n_all = sum(sum(g[gr].values(), Fraction(0)) for gr in GROUPS)
                add(table="ratio", list=OUTNAME[name], nationality_source=nat, birthyear_source=b, birth_group="all groups",
                    region="outside Europe", composers=fmt(o_all), row_total=fmt(n_all), missing_birthyear=fmt(missing),
                    expected=fmt(e_all), ratio=half_up(o_all / e_all, 2) if e_all else "",
                    ci_low=fl2(lo) if lo is not None else "", ci_high=fl2(hi) if hi is not None else "", note=note)

    # ---- forms on the IMSLP composer pages, per list (all composers of the list)
    form_classes = ["exact year", "c. year", "year with ?", "fl. only", "century or decade only", "range or alternatives", "other text",
                    "no birth year", "page missing", "no IMSLP key"]
    forms = {}
    for name in LISTS:
        c = Counter(p["imslp"]["class"] for p in people[name])
        check(set(c) <= set(form_classes), f"unexpected classes {set(c) - set(form_classes)}")
        forms[name] = c
        for fc in form_classes:
            add(table="imslp_page_forms", list=OUTNAME[name], nationality_source="all composers of the list",
                birthyear_source="IMSLP composer page", birth_group=fc, composers=str(c[fc]), share_of_row=pct(c[fc], len(people[name])),
                row_total=str(len(people[name])))
    # ---- statistics of the IMSLP pages, the choice and Wikidata, also written to the CSV
    ok = [pages[t] for t in titles if pages[t]["status"] == "ok"]
    has = {f: sum(1 for g in ok if rx.search(g["text"])) for f, rx in FIELD_RX.items()}
    filled = {f: sum(1 for g in ok if rx.search(g["text"]) and clean(rx.search(g["text"]).group(1))) for f, rx in FIELD_RX.items()}
    readings = {t: read_page(pages[t]["text"]) for t in titles if pages[t]["status"] == "ok"}
    both = [r for r in readings.values() if "second" in r]
    both_diff = [(t, r) for t, r in readings.items() if "second" in r and r["second"][1] != r["year"]]
    for f in FIELD_RX:
        add(table="imslp_page_fields", list="all IMSLP pages read", birthyear_source="IMSLP composer page", birth_group=f,
            composers=str(filled[f]), row_total=str(has[f]), note="composers: pages with the field filled; row_total: pages with the field")
    add(table="imslp_page_fields", list="all IMSLP pages read", birthyear_source="IMSLP composer page",
        birth_group="Born Year and Birth Date both filled", composers=str(len(both)),
        note=f"{len(both_diff)} with a different reading")
    vals = defaultdict(Counter)
    for t, r in readings.items():
        if r["class"] not in ("exact year", "no birth year") and r["field"]:
            vals[r["class"]][r["value"]] += 1
    for cl in vals:
        add(table="imslp_page_values", list="all IMSLP pages read", birthyear_source="IMSLP composer page", birth_group=cl,
            composers=str(sum(vals[cl].values())), row_total=str(len(vals[cl])),
            note="all values of this class; composers: pages; row_total: different values")
        for v, n in vals[cl].most_common():
            add(table="imslp_page_values", list="all IMSLP pages read", birthyear_source="IMSLP composer page", birth_group=cl,
                composers=str(n), note=v)
    exact_forms = Counter("plain year" if re.fullmatch(r"\d{3,4}", r["value"]) else "date" for r in readings.values()
                          if r["class"] == "exact year")
    nfl = sum(1 for r in readings.values() if r["class"] == "fl. only" and not r["field"])
    for k, v in (("exact year: plain year", exact_forms["plain year"]), ("exact year: full date", exact_forms["date"]),
                 ("fl. only: empty birth field, Flourished filled", nfl)):
        add(table="imslp_page_values", list="all IMSLP pages read", birthyear_source="IMSLP composer page", birth_group=k,
            composers=str(v))
    n_wd_conf = {n: sum(1 for p in people[n] if p["wd_n"] > 1) for n in LISTS}
    for n in LISTS:
        add(table="wikidata_multiple_years", list=OUTNAME[n], nationality_source="all composers of the list",
            birthyear_source="Wikidata", composers=str(n_wd_conf[n]), row_total=str(len(people[n])),
            note="IMSLP keys with more than one different Wikidata birth year (counted as without one)")
    # composers whose IMSLP page gives no single birth year but a flourished date, a century, a range or other text
    with open(NOT_GROUPED, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["imslp_key", "lists", "class", "field", "value", "flourished"])
        seen: dict[str, list] = {}
        for name in LISTS:
            for p in people[name]:
                if p["imslp"]["class"] in ("fl. only", "century or decade only", "range or alternatives", "other text"):
                    seen.setdefault(p["ikey"], [p, []])[1].append(OUTNAME[name])
        for k in sorted(seen):
            p, ls = seen[k]
            w.writerow([k, "; ".join(ls), p["imslp"]["class"], p["imslp"].get("field", ""), p["imslp"].get("value", ""),
                        clean(p["imslp"].get("flourished") or "")])

    # ---- choice of the main birth-year source (from the coverage of the IMSLP piano list)
    choice = {}
    for nat in NAT_SOURCES:
        tot_all, w_all = cov[(REF, nat, "all regions")]
        spread = {}
        for b in BIRTH_SOURCES:
            shares = [cov[(REF, nat, reg)][1][b] / cov[(REF, nat, reg)][0] for reg in REGIONS if cov[(REF, nat, reg)][0] >= 5]
            # (absolute spread, lowest region, lowest region / highest region); evenness is the last one: an absolute spread
            # would call a source even that is low in every region
            spread[b] = (max(shares) - min(shares), min(shares), min(shares) / max(shares) if max(shares) else Fraction(0))
        # highest coverage, a tie broken by evenness; most even: highest lowest/highest ratio
        best_cov = max(BIRTH_SOURCES, key=lambda b: (w_all[b], spread[b][2]))
        best_even = max(BIRTH_SOURCES, key=lambda b: spread[b][2])
        choice[nat] = (best_cov, best_even, spread, w_all, tot_all)
    for nat, ch in choice.items():
        check(ch[0] == ch[1], f"{nat}: the source with the highest coverage ({ch[0]}) is not the most even one ({ch[1]})")
    MAIN = {nat: choice[nat][0] for nat in NAT_SOURCES}
    ALT = {nat: [b for b in BIRTH_SOURCES if b != MAIN[nat]] for nat in NAT_SOURCES}
    for nat in NAT_SOURCES:
        for b in BIRTH_SOURCES:
            sp = choice[nat][2][b]
            add(table="source_choice", list=OUTNAME[REF], nationality_source=nat, birthyear_source=b, birth_group="any",
                region="all regions", composers=fmt(choice[nat][3][b]), share_of_row=pct(choice[nat][3][b], choice[nat][4]),
                row_total=fmt(choice[nat][4]), ratio=half_up(sp[2], 4), ci_low=half_up(sp[1] * 100, 2),
                ci_high=half_up(sp[0] * 100, 2),
                note="ratio: evenness (lowest region / highest region); ci_low: lowest region %; ci_high: highest minus lowest, "
                     "percentage points (regions with at least 5 composers)" + ("; main source" if b == MAIN[nat] else ""))
    for name in LISTS:
        used = sum(forms[name][x] for x in GROUPED)
        add(table="imslp_page_forms", list=OUTNAME[name], nationality_source="all composers of the list",
            birthyear_source="IMSLP composer page", birth_group="used (exact year, c. year, year with ?)", composers=str(used),
            share_of_row=pct(used, len(people[name])), row_total=str(len(people[name])))
    for k, v in (("requests", meta["requests"]), ("requests failed", meta["requests_failed"]), ("titles", meta["titles_wanted"]),
                 ("titles answered", meta["titles_answered"])) + tuple((f"pages {k2}", v2) for k2, v2 in sorted(meta["status_counts"].items())):
        add(table="imslp_requests", list="all IMSLP pages read", birthyear_source="IMSLP composer page", birth_group=k,
            composers=str(v), note="from out/bias_chapter/imslp_birthyear_probe_2026-12-07/meta.json")
    text = write_report(locals())
    n_numbers = numbers_in_csv(text, rows)
    text = text.replace("NUMBERS_CHECKED", f"{n_numbers:,}")
    with open(CSV_OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    REPORT.write_text(text, encoding="utf-8")
    print(f"wrote {rel(REPORT)}, {rel(CSV_OUT)} ({len(rows)} rows), {rel(NOT_GROUPED)}; "
          f"main source {MAIN}")


# ---------------------------------------------------------------- report

def write_report(c: dict) -> None:
    people, pages, meta, OUTNAME = c["people"], c["pages"], c["meta"], c["OUTNAME"]
    cov, dist, ratios, forms, choice, MAIN, ALT = c["cov"], c["dist"], c["ratios"], c["forms"], c["choice"], c["MAIN"], c["ALT"]
    titles = c["titles"]
    short = EN
    L: list[str] = []
    w = L.append
    w("# Composers by birth-year group and world region (2026-12-07)")
    w("")
    w("Purpose A (conference presentation and thesis corpus chapter). New analysis; no existing data, match, results table, release file "
      "or outward document was changed. Whether any of it goes into results/ is decided by the author after reading this report.")
    w("")
    w(f"- Script: bias_birthyear_region_2026-12-07.py (SHA-256 {sha8(Path(__file__))}), analysis run {datetime.now():%Y-%m-%d %H:%M} "
      "(New Zealand time). The analysis step has no network; the IMSLP pages were fetched before by the same script (section 2).")
    w("- Long table with every number of this report: out/bias_chapter/birthyear_region_2026-12-07.csv (column `table`: coverage, "
      "distribution, outside_europe, ratio, source_choice, imslp_requests, imslp_page_fields, imslp_page_forms, imslp_page_values, "
      "wikidata_multiple_years). Composers whose IMSLP page has a flourished date, a century, a range or "
      "other text instead of a birth year: out/bias_chapter/birthyear_region_2026-12-07_not_grouped.csv.")
    w("- Inputs (SHA-256, first 8): " + "; ".join(f"{p.relative_to(BASE).as_posix()} {v}" for p, v in SHA.items()) + ".")
    w("- Lists: " + "; ".join(f"{short[n]} ({OUTNAME[n]}, {len(people[n]):,} composers)" for n in LISTS) +
      ". The IMSLP piano list is the reference.")
    w("- Nationality, kept apart as in results/table15 to 17: the MusicBrainz nationality (nationality_approx; one label per composer) and the "
      "IMSLP nationality categories (mapped with validation/imslp_category_map.csv; a composer with n mapped categories counts 1/n in "
      "each, so counts can be fractional). The nine kept regions (England, Flanders and so on) are merged into their countries, then mapped "
      "to the six UN M49 regions with validation/region_map.csv. Only composers with a nationality from the source in question are counted.")
    w("- Birth-year sources: (1) IMSLP composer page (section 2); (2) MusicBrainz birth year of the usable match (frozen composer master "
      "table, or the reviewed match table of the list), as in results/table5; (3) Wikidata birth year: P569 of the Wikidata items whose IMSLP "
      "ID (P839) equals the IMSLP key letter for letter (saved query of 2026-11-20, out/bias_chapter/wikidata_probe/main.json); a key with "
      "more than one different Wikidata birth year counts as without one.")
    w("- IMSLP key of each composer: the key of out/bias_chapter/era_periods_persons.csv (the join of results/table13): the key itself for the "
      "IMSLP list and PBSCR; the split key \"Surname, Given\" or the single IMSLP link of the MusicBrainz composer for the GiantMIDI-Piano "
      "composer table; the single IMSLP link of the MusicBrainz composer for MAESTRO, SMD and MAPS MUS, and for two MAPS MUS composers "
      "without one the key from the archived IMSLP category page.")
    w("- Birth-year groups: the 50-year groups of results/table5 (" + ", ".join(GROUPS) + ").")
    w("- Percentages are rounded half up from the exact fractions.")
    w("")

    # ---- 1
    w("## 1. Existing tables by birth-year group and region (step A)")
    w("")
    w("Searched in results/ and out/ (read only) for a table that splits composers by birth-year group and by region. None was found:")
    w("")
    for line in EXISTING:
        w("- " + line)
    w("")

    # ---- 2
    w("## 2. Birth years on IMSLP composer pages (step B)")
    w("")
    st = meta["status_counts"]
    w(f"- Requests: {meta['requests']} to {API_URL} (action=query, prop=revisions, rvprop=content; up to {BATCH} titles each; at least "
      f"{INTERVAL} seconds apart; User-Agent `{USER_AGENT}`), from {meta['first_request_utc']} to {meta['last_request_utc']} (UTC); "
      f"failed requests {meta['requests_failed']}; meta.json complete: {str(meta['complete']).lower()}. Saved in "
      "out/bias_chapter/imslp_birthyear_probe_2026-12-07/ (responses.json, meta.json).")
    w(f"- Titles: {meta['titles_wanted']:,} different IMSLP keys of the six lists, all answered: " +
      ", ".join(f"{k} {v:,}" for k, v in sorted(st.items())) + ".")
    w("- Trial (first request, 50 pages drawn at random): out/bias_chapter/imslp_birthyear_probe_2026-12-07/trial.md.")
    has, filled, readings, both, both_diff = c["has"], c["filled"], c["readings"], c["both"], c["both_diff"]
    w("")
    w("Fields. The pages use the template `{{#fte:person ...}}`. The birth date stands in one of two fields:")
    w("")
    w(f"- `Born Year` (with `Born Month`, `Born Day`): present on {has['Born Year']:,} pages, filled on {filled['Born Year']:,};")
    w(f"- `Birth Date` (free text, an older layout): present on {has['Birth Date']:,} pages, filled on {filled['Birth Date']:,};")
    w(f"- both filled: {len(both):,} pages, with a different reading on {len(both_diff):,}" +
      (" (" + "; ".join(f"{t[9:]}: Born Year `{r['value']}`, Birth Date `{clean(r['birth_date'])}`" for t, r in both_diff[:10]) + ")" if both_diff else "") + ";")
    w(f"- `Flourished` (years of activity, not a birth year): filled on {filled['Flourished']:,} pages.")
    w("")
    w("Reading rules (nothing is guessed): `Born Year` is read if filled, otherwise `Birth Date`. A value is read as")
    w("")
    w("- exact year: a plain year (\"1850\"), or a full date with one year (\"1850-03-12\", \"1927.11.08\", \"12 March 1850\", "
      "\"1738 April 10\"); used (a date marked \"by\" or \"bap.\" is a baptism or a limit, read as other text);")
    w("- c. year: \"c.\", \"ca.\", \"c.a.\" or \"circa\" before one year (also with \"?\" after the year), or \"ca.\" after the year; "
      "used, and counted separately;")
    w("- year with ?: one year followed by \"?\" (\"1850?\"); used, and counted separately (the instructions name only \"c.\"; this form "
      "states one year with a doubt, like \"c.\");")
    w("- fl. only: \"fl.\" in the birth field, or an empty birth field and a filled `Flourished`; not put in a group;")
    w("- century or decade only (\"18th century\", \"1850s\", or the first two digits such as \"18\" for 18__), range or alternatives "
      "(\"1850-1851\", \"1850 or 1851\", \"before 1850\"), other text: not put in a group;")
    w("- no birth year: both birth fields and `Flourished` empty or absent, or the birth field only \"?\" (stated as unknown) and "
      "`Flourished` empty.")
    w("")
    w("Forms by list (all composers of the list, with or without a nationality):")
    w("")
    fc = ["exact year", "c. year", "year with ?", "fl. only", "century or decade only", "range or alternatives", "other text", "no birth year",
          "page missing", "no IMSLP key"]
    w("")
    L += md_table(["List", "composers"] + fc + ["used (first three)"],
                  [[short[n], f"{len(people[n]):,}"] + [f"{forms[n][x]:,}" for x in fc] +
                   [f"{sum(forms[n][x] for x in GROUPED):,} ({pct(sum(forms[n][x] for x in GROUPED), len(people[n]))}%)"] for n in LISTS])
    w("")
    vals = c["vals"]
    for cl in ("c. year", "year with ?", "fl. only", "century or decade only", "range or alternatives", "other text"):
        if vals[cl]:
            items = vals[cl].most_common()
            shown = items if len(items) <= 25 else items[:25]
            w(f"- Values read as {cl} in a birth field ({sum(vals[cl].values()):,} pages, {len(items):,} different values"
              + ("; the 25 most frequent" if len(items) > 25 else "") + "): " + "; ".join(f"`{v}` {n}" for v, n in shown) + ".")
    exact_forms = c["exact_forms"]
    w(f"- Exact years: plain year {exact_forms['plain year']:,} pages, full date {exact_forms['date']:,}.")
    nfl = c["nfl"]
    w(f"- fl. only with an empty birth field and a filled `Flourished`: {nfl:,} pages.")
    w("")

    # ---- 3
    w("## 3. Coverage of the three birth-year sources (step C)")
    w("")
    w("Composers with a nationality from the given source, by region (weighted counts), and how many of them have a birth year from each "
      "birth-year source (a year that is put in a group; for the IMSLP page: exact, c. and ? years).")
    for nat in NAT_SOURCES:
        w("")
        w(f"### 3.{NAT_SOURCES.index(nat) + 1} Nationality: {nat}")
        w("")
        rows = []
        for n in LISTS:
            for reg in REGIONS + ["all regions"]:
                tot, withs = cov[(n, nat, reg)]
                rows.append([short[n], reg, fmt(tot)] + [f"{fmt(withs[b])} ({pct(withs[b], tot)}%)" if tot else "0" for b in BIRTH_SOURCES])
        L += md_table(["List", "Region", "with nationality"] + BIRTH_SOURCES, rows)
    w("")

    # ---- 4
    w("## 4. Main birth-year source")
    w("")
    w("The main birth-year source is chosen for each nationality source from the coverage of the reference list, the IMSLP piano list "
      "(section 3). Two measures: coverage over all regions, and evenness, the coverage of the lowest region divided by that of the "
      "highest region (regions with at least 5 composers). The source must be first on both, a tie in coverage being broken by "
      "evenness; the script stops otherwise. Evenness is a ratio and not the difference between highest and lowest, because the "
      "difference is small for a source that is low in every region (MusicBrainz with the IMSLP nationality categories below). "
      + " ".join(f"With the {nat}: **{MAIN[nat]}**." for nat in NAT_SOURCES) +
      " The other sources are kept as comparisons (appendix A, and the ratio table in section 6.3).")
    w("")
    for nat in NAT_SOURCES:
        best_cov, best_even, spread, w_all, tot_all = choice[nat]
        w(f"- Nationality {nat} ({fmt(tot_all)} composers of the IMSLP piano list): " + "; ".join(
            f"{b} {fmt(w_all[b])} ({pct(w_all[b], tot_all)}%), lowest region {half_up(spread[b][1] * 100, 2)}%, evenness "
            f"{half_up(spread[b][2], 4)}, difference highest minus lowest {half_up(spread[b][0] * 100, 2)} percentage points"
            for b in BIRTH_SOURCES) + ".")
    w("")
    tie = [nat for nat in NAT_SOURCES if len({choice[nat][3][b] for b in BIRTH_SOURCES}) < len(BIRTH_SOURCES)
           and sum(1 for b in BIRTH_SOURCES if choice[nat][3][b] == choice[nat][3][MAIN[nat]]) > 1]
    for nat in tie:
        others = [b for b in BIRTH_SOURCES if b != MAIN[nat] and choice[nat][3][b] == choice[nat][3][MAIN[nat]]]
        w(f"- With the {nat} the coverage of the {MAIN[nat]} equals that of " + ", ".join(others) + "; the evenness decides, and "
          "the two are nearly equal (with the MB nationality every composer is matched to MusicBrainz, so the MusicBrainz birth year is "
          "available for almost all of them).")
    lat = "Latin America and the Caribbean"
    for nat in NAT_SOURCES:
        tot, withs = cov[(REF, nat, lat)]
        w(f"- Coverage of {lat} with the main source, nationality {nat}: the IMSLP piano list has a birth year for "
          f"{fmt(withs[MAIN[nat]])} of {fmt(tot)} composers ({pct(withs[MAIN[nat]], tot)}%), against "
          f"{pct(cov[(REF, nat, 'Europe')][1][MAIN[nat]], cov[(REF, nat, 'Europe')][0])}% of the composers in Europe.")
    w("")

    # ---- 5
    def dist_table(name, nat, b) -> list[str]:
        g, missing = dist[(name, nat, b)]
        rows = []
        for gr in GROUPS:
            rt = sum(g[gr].values(), Fraction(0))
            rows.append([gr] + [f"{fmt(g[gr][r])} ({pct(g[gr][r], rt)}%)" if rt else "0" for r in REGIONS] + [fmt(rt)])
        nb = g["no birth year"]
        rows.append(["no birth year"] + [fmt(nb[r]) for r in REGIONS] + [fmt(missing)])
        return md_table(["Birth year"] + REGIONS + ["composers"], rows)

    w("## 5. Distribution by birth-year group and region, main birth-year source (step D)")
    w("")
    w("Counts and shares of the row (the birth-year group). The last row gives the composers with a nationality but without a birth "
      "year from this source, by region (not part of the shares).")
    for nat in NAT_SOURCES:
        for n in LISTS:
            w("")
            w(f"### 5.{NAT_SOURCES.index(nat) + 1}.{LISTS.index(n) + 1} {short[n]}, nationality: {nat}, birth year: {MAIN[nat]}")
            w("")
            L.extend(dist_table(n, nat, MAIN[nat]))
    w("")

    # ---- 6
    def out_table(nat, b) -> list[str]:
        ref, _ = dist[(REF, nat, b)]
        rows = []
        for gr in GROUPS:
            r_g = sum(ref[gr].values(), Fraction(0))
            ro = sum(ref[gr].values(), Fraction(0)) - ref[gr].get("Europe", Fraction(0))
            row = [gr, f"{pct(ro, r_g)}%" if r_g else "", fmt(r_g)]
            for n in CORPORA:
                g, _ = dist[(n, nat, b)]
                n_g = sum(g[gr].values(), Fraction(0))
                o_g = n_g - g[gr].get("Europe", Fraction(0))
                row.append(f"{fmt(o_g)} of {fmt(n_g)} ({pct(o_g, n_g)}%)" if n_g else "")
            rows.append(row)
        return md_table(["Birth year", "IMSLP piano list: outside Europe", "IMSLP piano list: composers"] +
                        [f"{short[n]}: outside Europe" for n in CORPORA], rows)

    w("## 6. Outside Europe against the reference (step E)")
    w("")
    w("Per birth-year group: composers outside Europe (all regions except Europe) and their share of the group, beside the share of the "
      "IMSLP piano list in the same group, with the same nationality source and the same birth-year source. Composers without a birth "
      "year are left out.")
    for nat in NAT_SOURCES:
        w("")
        w(f"### 6.{NAT_SOURCES.index(nat) + 1} Nationality: {nat}, birth year: {MAIN[nat]}")
        w("")
        L.extend(out_table(nat, MAIN[nat]))
    w("")
    w("### 6.3 Ratio adjusted for birth-year group")
    w("")
    w("O: composers outside Europe with a birth year. E = sum over birth-year groups of (composers of the list in the group x share outside "
      "Europe of the IMSLP piano list in the group). Ratio O/E with the exact 95% interval of Ulm (1990): lower chi2(2O, 0.025)/(2E), "
      "upper chi2(2(O+1), 0.975)/(2E); computed with the gamma quantile, which equals this for a whole O and is also defined for the "
      "fractional O of the IMSLP nationality categories (there the interval is an approximation, not exact). E below 5 is computed and "
      "marked.")
    w("")
    rows = []
    for nat in NAT_SOURCES:
        for b in [MAIN[nat]] + ALT[nat]:
            for n in CORPORA:
                rr = ratios[(n, nat, b)]
                if rr is None:
                    rows.append([short[n], nat, b + (" (main)" if b == MAIN[nat] else ""), "", "", "n/a", "", "no reference composers in a group"])
                    continue
                o, e, lo, hi, note = rr
                rows.append([short[n], nat, b + (" (main)" if b == MAIN[nat] else ""), fmt(o), fmt(e), half_up(o / e, 2) if e else "",
                             f"{fl2(lo)} to {fl2(hi)}" if e else "", note])
    L += md_table(["List", "Nationality", "Birth year", "O", "E", "O/E", "95% interval", "note"], rows)
    w("")

    # ---- 7
    w("## 7. Checks")
    w("")
    w(f"- Composers with a nationality and their regional counts, both nationality sources, equal results/table15_europe_share_by_source.csv "
      f"(versions mb and imslp) for the six lists: {c['n15']} region cells and 12 composer counts.")
    w(f"- MusicBrainz birth years of all composers of each list, by birth-year group, equal results/table5_birth_years.csv: {c['n5']} cells.")
    w("- Every IMSLP key of the six lists has a saved answer; the analysis reads only saved files.")
    w("- Every number of sections 2 to 6, 8 and appendix A (NUMBERS_CHECKED in all) is a value of the CSV, apart from constants of the "
      "method, examples in the reading rules and a section number (NOT_DATA in the script); every quoted page value with a count is "
      "in the CSV column note. The request counts come from meta.json and are copied to the CSV (table imslp_requests).")
    w(f"- The reading rules of section 2 pass {c['n_read_tests']} test values written into the script (READ_TESTS).")
    w("- The exact interval was compared with scipy.stats.chi2 (Python of miniconda, not the project Python) for "
      "O in 0, 1, 2.5, 7, 40.33, 300 with E = 10: both bounds agree to 6 decimals.")
    w("")
    w("## 8. Notes")
    w("")
    n_wd_conf = c["n_wd_conf"]
    w("- Wikidata: the saved query has the date value without its precision, so a date stored to the century or decade is read as a "
      "single year; keys with more than one different Wikidata birth year (counted as without one): " +
      ", ".join(f"{short[n]} {n_wd_conf[n]}" for n in LISTS) + ".")
    w("- MusicBrainz gives a birth year without any \"c.\" mark; the IMSLP page does (section 2).")
    w("- The share outside Europe is a share of the composers with a nationality and a birth year from the sources named; how complete "
      "each source is differs by region (section 3).")
    w("- This report does not use the IMSLP period categories (results/table13, table14, table17, table18).")
    w("")

    # ---- appendix
    w("## Appendix A. Distribution with the other birth-year sources")
    for nat in NAT_SOURCES:
        for b in ALT[nat]:
            w("")
            w(f"### Birth year from {b}, nationality: {nat}, outside Europe")
            w("")
            L.extend(out_table(nat, b))
            for n in LISTS:
                w("")
                w(f"#### {short[n]}, birth year from {b}, nationality: {nat}")
                w("")
                L.extend(dist_table(n, nat, b))
    w("")
    return "\n".join(L)


# numbers of the report that are not data: constants of the method, examples in the reading rules, a section number
NOT_DATA = {"1.5", "1927.11", "1738", "1990", "0.025", "0.975", "6.3"}


def numbers_in_csv(text: str, rows: list[dict]) -> int:
    """Every number of sections 2 to 6, 8 and appendix A (not headings, not quoted values, not times) must be a value of the CSV;
    every quoted value followed by a count must be a note of the CSV. Returns the count of numbers checked."""
    vals = {t.rstrip(".") for r in rows for v in r.values() for t in re.findall(r"\d[\d.]*", v)}
    notes = {r["note"] for r in rows}
    body = text[text.index("## 2."):]
    body = body[:body.index("## 7.")] + body[body.index("## 8."):]
    n = 0
    for line in body.split("\n"):
        if line.startswith("#"):
            continue
        for q in re.findall(r"`([^`]*)` \d+", line):
            check(q in notes, f"report value {q!r} is not in the CSV")
        line2 = re.sub(r"\d{4}-\d{2}-\d{2}T[\d:+]+", "", re.sub(r"`[^`]*`", "", line))
        for t in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", line2):
            x = t.replace(",", "")
            check(x in vals or x in NOT_DATA, f"report number {x} ({line[:80]!r}) is not in the CSV")
            n += 1
    return n


EXISTING = [
    "results/table5_birth_years.csv: MusicBrainz birth year in 50-year groups for each list; no region.",
    "results/table13_era_region.csv and table14_era_adjusted.csv: region by IMSLP period category (merged nationality); no birth year.",
    "results/table15 to table17: region by nationality source; table17 is the Romantic period category only; table18 period shares without region.",
    "out/bias_chapter/era_sources_coverage.md (2026-12-01; copy out/checks/era_sources_coverage_2026-12-03_v18.md): coverage of the "
    "birth-year and era sources (MusicBrainz birth year, IMSLP period category, earliest work year, birth year in the list, Wikidata birth "
    "year) by region, merged nationality; its section 3.1 crosses IMSLP period categories with MusicBrainz birth-year groups, without "
    "region. Coverage only, no distribution by birth-year group and region.",
    "out/bias_chapter/era_comparison.md: birth-year groups (MusicBrainz, and the lists' own birth years) by list; no region.",
    "No output of an analysis by IMSLP period dated 2026-12-06 exists in results/ or out/ (that analysis was not run).",
]


# ---------------------------------------------------------------- main

def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    fp = sub.add_parser("fetch")
    fp.add_argument("--sample", action="store_true")
    sub.add_parser("trial-report")
    sub.add_parser("analyse")
    args = ap.parse_args()
    if args.cmd == "fetch":
        fetch(args.sample)
    elif args.cmd == "trial-report":
        trial_report()
    else:
        analyse()


if __name__ == "__main__":
    main()
