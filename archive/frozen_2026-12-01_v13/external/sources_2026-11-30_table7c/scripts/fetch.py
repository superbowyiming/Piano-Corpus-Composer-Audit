"""Fetch helper for the third table 7 sourcing round of 2026-11-30 (Wikipedia articles on places named in the reasons, and
pages for the check of Wesly, Emile; Wikipedia article pages in any language, IMSLP and the Wayback Machine only). Every response is saved under
external/sources_2026-11-30_table7c/pages/ and a row is appended to external/sources_2026-11-30_table7c/manifest.csv (url, saved_file, sha256, fetched_at, http_status,
notes). Only imslp.org, web.archive.org and Wikipedia article pages (*.wikipedia.org/wiki/) may be contacted; redirects are followed by hand and every hop is checked. A URL already
in the manifest is not fetched again. A request that fails with a network error, HTTP 429 or a server error is retried three times after 15, 45 and 120
seconds (until 2026-11-30 21:10 also after HTTP 404), and after
failures in a row on one host the next request to it waits longer; failures are recorded and do not stop the run.

Usage (from the project root): python external/sources_2026-11-30_table7c/scripts/fetch.py LIST.tsv
LIST.tsv has the columns name, url, notes (tab separated, header line)."""
import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

DIR = Path("external/sources_2026-11-30_table7c")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"
HOSTS = {"imslp.org", "web.archive.org"}  # plus any *.wikipedia.org, article pages (/wiki/) only
UA = "PianoCorpusSourceCheck/0.5 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 3.0
RETRY_WAITS = (15, 45, 120)  # slower retries after a failure on the same address
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "notes"]


def manifest():
    if not MANIFEST.exists():
        return []
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def append(row):
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)


def allowed(url):
    p = urlparse(url)
    if p.hostname in HOSTS:
        return True
    return bool(p.hostname and p.hostname.endswith(".wikipedia.org") and p.path.startswith("/wiki/") and not p.query)


def get(url):
    status, body, final, note = get_once(url)
    for wait in RETRY_WAITS:
        if (status == 200 and body) or status in (301, 302, 303, 307, 308, 400, 401, 403, 404, 410):
            break  # a definite answer; retry only network errors, HTTP 429 and server errors
        time.sleep(wait)
        s2, b2, f2, n2 = get_once(url)
        note = (note + "; " if note else "") + f"retried after {wait} s (previous status {status or 'none'})"
        status, body, final = s2, b2, f2
        if n2:
            note += "; " + n2
    return status, body, final, note


def get_once(url):
    """Follow up to 5 redirects by hand; every hop must be on an allowed host. Returns (status, body, final_url, note)."""
    hops = []
    for _ in range(6):
        host = urlparse(url).hostname
        if not allowed(url):
            return 0, b"", url, f"not fetched: redirect to a host that is not allowed ({host}); hops: {' -> '.join(hops)}"
        time.sleep(INTERVAL)
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60, allow_redirects=False)
        except requests.RequestException as e:
            return 0, repr(e).encode(), url, "request failed"
        if r.status_code in (301, 302, 303, 307, 308) and "Location" in r.headers:
            hops.append(f"{r.status_code} {url}")
            url = urljoin(url, r.headers["Location"])
            continue
        note = ("redirects: " + " -> ".join(hops) + f" -> {url}") if hops else ""
        return r.status_code, r.content, url, note
    return 0, b"", url, "too many redirects"


def main():
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        todo = list(csv.DictReader(f, delimiter="\t"))
    PAGES.mkdir(parents=True, exist_ok=True)
    fails = {}
    for item in todo:
        url = item["url"]
        m = manifest()
        if any(r["url"] == url for r in m):
            print("already fetched:", url)
            continue
        host = urlparse(url).hostname
        now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # to the second, UTC
        if not allowed(url):
            append({"url": url, "saved_file": "", "sha256": "", "fetched_at": now(), "http_status": "",
                    "notes": f"not fetched: host {host} is not allowed in this round. {item['notes']}".strip()})
            print("skip host", url)
            continue
        if fails.get(host, 0):
            time.sleep(min(30 * fails[host], 300))  # slow down after failures in a row on the same host
        status, body, final, note = get(url)
        seq = len(m) + 1
        ext = "html"
        if body[:5] == b"%PDF-":
            ext = "pdf"
        elif body[:1] in (b"{", b"["):
            ext = "json"
        fname = f"{seq:03d}_{re.sub(r'[^A-Za-z0-9._-]+', '_', item['name'])[:80]}.{ext}"
        saved = ""
        if body:
            (PAGES / fname).write_bytes(body)
            saved = f"external/sources_2026-11-30_table7c/pages/{fname}"
        ok = status == 200 and body
        fails[host] = 0 if ok else fails.get(host, 0) + 1
        notes = "; ".join(x for x in (note, item["notes"]) if x)
        append({"url": url, "saved_file": saved, "sha256": hashlib.sha256(body).hexdigest() if body else "",
                "fetched_at": now(), "http_status": status, "notes": notes})
        print(status, len(body), fname, final if final != url else "")


if __name__ == "__main__":
    main()
