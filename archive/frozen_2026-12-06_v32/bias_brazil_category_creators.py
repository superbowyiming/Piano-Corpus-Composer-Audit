"""Purpose A, read-only count (round v20, 2026-12-03): who created the IMSLP composer category pages of the composers with the
IMSLP nationality category Brazilian people in the GiantMIDI-Piano candidate list (re-created 2026) (1,095 keys).

  python bias_brazil_category_creators.py fetch    asks the IMSLP MediaWiki API for the first revision (user, time) of each
                                                   "Category:<key>" page: one page per request, at least 1.1 seconds apart, only
                                                   imslp.org. A page already in the manifest is not asked again. Stops for good at a
                                                   403 or 429, at an answer that is not JSON, or after three failures in a row.
  python bias_brazil_category_creators.py          counts, offline; writes out/bias_chapter/brazil_category_creators_2026-12-03.md
                                                   (--out writes elsewhere).

Saved in external/sources_2026-12-03_brazil_creators/: responses.jsonl (one line per request with the raw body) and manifest.csv
(n, url, fetched_at, http_status, content_type, sha256 of the body, saved_file, notes). Not part of results/ or release/. The same
composers as in bias_imslp_nationality_2022.py: keys of the reviewed r3 map, letter for letter, categories of the crawl of 2026-11-21.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import bias_imslp_nationality_full as full
import bias_imslp_nationality_probe as nprobe
from bias_wikidata_probe import normalize_p839
from half_up import percent
from stage1_r3_review import load_reviewed_map

BASE = Path(__file__).resolve().parent
DIR = BASE / "external" / "sources_2026-12-03_brazil_creators"
RAW, MANIFEST = DIR / "responses.jsonl", DIR / "manifest.csv"
REPORT = BASE / "out" / "bias_chapter" / "brazil_category_creators_2026-12-03.md"
API = "https://imslp.org/api.php"
INTERVAL = 1.1
FIELDS = ["n", "url", "fetched_at", "http_status", "content_type", "sha256", "saved_file", "notes"]
BRAZIL, N_EXPECTED, CREATOR, DAY = "Brazilian people", 1095, "Lucas-coelho", "2020-05-13"
PROBE_SHA = "a3f498a6"


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def keys() -> list[str]:
    if hashlib.sha256(nprobe.RESPONSES.read_bytes()).hexdigest()[:8] != PROBE_SHA:
        stop("saved IMSLP categories changed")
    mem, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    br = {normalize_p839(t) for c, ms in mem.items() if full.short_cat(c) == BRAZIL for t, m in ms.items() if m.get("ns") == 14}
    m = load_reviewed_map("giantmidi")[0]
    out = sorted(k for k in m.loc[m["method"] != "excluded_non_person", "source_key"] if k in br)
    if len(out) != N_EXPECTED:
        stop(f"{len(out)} composers with {BRAZIL}, expected {N_EXPECTED}")
    return out


def url_of(key: str) -> str:
    return API + "?" + urlencode({"action": "query", "prop": "revisions", "titles": "Category:" + key, "rvdir": "newer", "rvlimit": "1",
                                  "rvprop": "timestamp|user", "format": "json"})


def manifest() -> list[dict]:
    if not MANIFEST.exists():
        return []
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fetch() -> None:
    import requests
    DIR.mkdir(parents=True, exist_ok=True)
    done = {r["url"] for r in manifest()}
    n, bad = len(done), 0
    ua = nprobe.USER_AGENT
    for k in keys():
        u = url_of(k)
        if u in done:
            continue
        time.sleep(INTERVAL)
        at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        status, ctype, body, note = 0, "", "", ""
        try:
            r = requests.get(u, headers={"User-Agent": ua}, timeout=60, allow_redirects=False)
            status, ctype, body = r.status_code, r.headers.get("Content-Type", ""), r.text
        except requests.RequestException as e:
            note = f"request failed: {type(e).__name__}"
        n += 1
        with open(RAW, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"n": n, "key": k, "url": u, "fetched_at": at, "http_status": status, "content_type": ctype, "body": body}, ensure_ascii=False) + "\n")
        new = not MANIFEST.exists()
        with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            if new:
                w.writeheader()
            w.writerow({"n": n, "url": u, "fetched_at": at, "http_status": status, "content_type": ctype,
                        "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest() if body else "", "saved_file": f"responses.jsonl line {n}", "notes": note})
        if status in (403, 429) or (status == 200 and "json" not in ctype):
            stop(f"request {n}: status {status}, {ctype}; not asking again")
        bad = 0 if status == 200 else bad + 1
        if bad >= 3:
            stop("three failures in a row")
        if n % 100 == 0:
            print(n, flush=True)
    print("done", n)


def analyse(out: Path) -> None:
    ks = keys()
    if not RAW.exists():
        stop("no saved responses; run fetch first")
    rec = {}
    for line in RAW.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        rec[r["key"]] = r
    man = manifest()
    if len(man) != len(rec) or any(hashlib.sha256(r["body"].encode("utf-8")).hexdigest() != m["sha256"] for r, m in zip(rec.values(), man) if r["body"]):
        stop("responses and manifest differ")
    first, why = {}, Counter()
    for k in ks:
        r = rec.get(k)
        if r is None:
            why["not asked"] += 1
            continue
        if r["http_status"] != 200:
            why[f"HTTP {r['http_status'] or 'no answer'}"] += 1
            continue
        pages = json.loads(r["body"]).get("query", {}).get("pages", {})
        pg = next(iter(pages.values())) if len(pages) == 1 else {}
        if "missing" in pg:
            why["page missing"] += 1
        elif not pg.get("revisions"):
            why["no revision in the answer"] += 1
        elif "user" not in pg["revisions"][0]:
            why["user hidden"] += 1
        else:
            first[k] = (pg["revisions"][0]["user"], pg["revisions"][0]["timestamp"])
    n = len(first)
    users = Counter(u for u, _ in first.values())
    months = Counter(t[:7] for _, t in first.values())
    ms = Counter(t[:7] for u, t in first.values() if u == CREATOR)
    before = [k for k, (_, t) in first.items() if t[:10] < DAY]
    on = [k for k, (_, t) in first.items() if t[:10] == DAY]
    after = [k for k, (_, t) in first.items() if t[:10] > DAY]
    c_by = {x: sum(1 for k in g if first[k][0] == CREATOR) for x, g in (("before", before), ("on", on), ("after", after))}
    top = sorted(users.items(), key=lambda t: (-t[1], t[0]))
    status = Counter(m["http_status"] for m in man)
    L = ["# Who created the IMSLP category pages of composers with Brazilian people (2026-12-03)", "",
         "Purpose A. A new, read-only count; it is not part of results/ or release/ and changes no existing table. Written by `bias_brazil_category_creators.py`.", "",
         f"- Composers: the {len(ks):,} keys of the GiantMIDI-Piano candidate list (re-created 2026) with the IMSLP nationality category Brazilian people "
         "(the 1,095 of `out/bias_chapter/imslp_nationality_2022.md`, section 4; categories crawled on 2026-11-21). The IMSLP piano list (For piano category) has 882 such composers.",
         f"- Data: IMSLP MediaWiki API, first revision (user and time) of the page \"Category:<key>\", one request per page, fetched {man[0]['fetched_at']} to {man[-1]['fetched_at']} (UTC). "
         f"Requests: {len(man):,}; HTTP status: " + ", ".join(f"{k or 'none'} {v:,}" for k, v in sorted(status.items())) + ". Raw answers and manifest: `external/sources_2026-12-03_brazil_creators/`. "
         "The creation times saved on 2026-11-22 (`out/bias_chapter/imslp_page_dates/`, 80 pages) have no user names, so they were not used.",
         f"- First revision found: {n:,}; not found: {len(ks) - n:,}" + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(why.items())) + ")" if why else "") + ". Percentages are of the pages with a first revision, rounded half up.", "",
         "## 1. Creators", "", f"{len(users):,} different users. The ten with the most pages:", "", "| Rank | User | Pages | Percent |", "|---|---|---|---|"]
    L += [f"| {i} | {u} | {c:,} | {percent(c, n)}% |" for i, (u, c) in enumerate(top[:10], 1)]
    L += [f"| | all other users ({len(top) - 10}) | {sum(c for _, c in top[10:]):,} | {percent(sum(c for _, c in top[10:]), n)}% |" if len(top) > 10 else "", "",
          f"{CREATOR}: {users[CREATOR]:,} of {n:,} pages ({percent(users[CREATOR], n)}%).", "",
          f"## 2. Before and after {DAY} (date of the first revision, UTC)", "", f"| | Pages | Percent | Of these by {CREATOR} |", "|---|---|---|---|",
          f"| before {DAY} | {len(before):,} | {percent(len(before), n)}% | {c_by['before']:,} |",
          f"| on {DAY} | {len(on):,} | {percent(len(on), n)}% | {c_by['on']:,} |",
          f"| after {DAY} | {len(after):,} | {percent(len(after), n)}% | {c_by['after']:,} |", "",
          "## 3. Pages created per month", "", f"| Month | Pages | Of these by {CREATOR} |", "|---|---|---|"]
    L += [f"| {m} | {months[m]:,} | {ms[m]:,} |" for m in sorted(months)]
    L += ["", "## Limitations", "",
          "- The user who created a category page is not necessarily the user who uploaded the composer's works; a page may have been created by one user and the works added by others.",
          "- The first revision is the first one under the present page name that IMSLP still shows: history normally moves with a renamed page, and a page deleted and made again shows the second creation. Not checked page by page.",
          "- A user name is an account on IMSLP. It was not identified with any person, and one person can have several accounts.",
          "- The composers are those of the list re-created in 2026 whose category page had Brazilian people on 2026-11-21; keys are compared letter for letter.", ""]
    out.write_text("\n".join(L), encoding="utf-8", newline="\n")
    print(n, users[CREATOR], len(before), len(on), len(after), dict(why))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["fetch"])
    ap.add_argument("--out", type=Path, default=REPORT)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    fetch() if a.cmd == "fetch" else analyse(a.out)
