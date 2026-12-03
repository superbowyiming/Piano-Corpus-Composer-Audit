"""Fetch helper for the list-names round of 2026-12-02 (GiantMIDI-Piano paper, MAESTRO and SMD sources, IMSLP work pages
for the MAESTRO metadata errors). Every response is saved under external/sources_2026-12-02_names/pages/ and a
row is appended to external/sources_2026-12-02_names/manifest.csv (url, saved_file, sha256, fetched_at, http_status,
notes). Only the hosts in HOSTS may be contacted; redirects are followed by hand and every hop is checked. A URL already
in the manifest is not fetched again. Failures are recorded and do not stop the run; after 5 failures in a row on one
host, the remaining URLs of that host are recorded as "not fetched" without a request.

Usage (from the project root): python external/sources_2026-12-02_names/scripts/fetch.py LIST.tsv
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

DIR = Path("external/sources_2026-12-02_names")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"
HOSTS = {"doi.org", "transactions.ismir.net", "arxiv.org", "magenta.tensorflow.org", "zenodo.org", "openreview.net",
         "resources.mpi-inf.mpg.de", "www.audiolabs-erlangen.de", "www.audiolabs-erlangen.com", "imslp.org"}
UA = "PianoCorpusSourceCheck/0.2 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 2.0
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


def get(url):
    """Follow up to 5 redirects by hand; every hop must be on an allowed host. Returns (status, body, final_url, note)."""
    hops = []
    for _ in range(6):
        host = urlparse(url).hostname
        if host not in HOSTS:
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
        now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if host not in HOSTS:
            append({"url": url, "saved_file": "", "sha256": "", "fetched_at": now(), "http_status": "",
                    "notes": f"not fetched: host {host} is not allowed in this round. {item['notes']}".strip()})
            print("skip host", url)
            continue
        if fails.get(host, 0) >= 5:
            append({"url": url, "saved_file": "", "sha256": "", "fetched_at": now(), "http_status": "",
                    "notes": f"not fetched: 5 failures in a row on {host}. {item['notes']}".strip()})
            continue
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
            saved = f"{DIR.as_posix()}/pages/{fname}"
        ok = status == 200 and body
        fails[host] = 0 if ok else fails.get(host, 0) + 1
        notes = "; ".join(x for x in (note, item["notes"]) if x)
        append({"url": url, "saved_file": saved, "sha256": hashlib.sha256(body).hexdigest() if body else "",
                "fetched_at": now(), "http_status": status, "notes": notes})
        print(status, len(body), fname, final if final != url else "")


if __name__ == "__main__":
    main()
