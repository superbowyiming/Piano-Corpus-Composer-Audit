"""Fetch helper for the references of the talk (round v16, 2026-12-02). Every response is saved under
external/sources_2026-12-02_talk/pages/ and a row is appended to external/sources_2026-12-02_talk/manifest.csv (url, saved_file,
sha256, fetched_at, http_status, content_type, notes). Only the URLs of the list are requested, once each; a redirect is
followed only inside the site of the listed URL (the same registrable domain), otherwise it is recorded and not followed.
Failures (403, bot checks, logins, timeouts) are recorded and skipped; nothing is retried or fetched from another place.

Usage (from the project root): python external/sources_2026-12-02_talk/scripts/fetch.py LIST.tsv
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

DIR = Path("external/sources_2026-12-02_talk")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"


def site(url):
    """Registrable domain of a listed URL (enough for the hosts of this list)."""
    h = urlparse(url).hostname.split(".")
    return ".".join(h[-3:] if h[-2:] in (["ac", "uk"], ["com", "au"]) else h[-2:])


UA = "PianoCorpusSourceCheck/0.2 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 2.0
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "content_type", "notes"]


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
    """Follow up to 5 redirects inside the site of the URL. Returns (status, body, final_url, note, content_type)."""
    hops, first = [], site(url)
    for _ in range(6):
        time.sleep(INTERVAL)
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60, allow_redirects=False)
        except requests.RequestException as e:
            return 0, b"", url, f"request failed: {type(e).__name__}", ""
        if r.status_code in (301, 302, 303, 307, 308) and "Location" in r.headers:
            hops.append(f"{r.status_code} {url}")
            nxt = urljoin(url, r.headers["Location"])
            if site(nxt) != first:
                return r.status_code, b"", url, f"redirect to another site not followed: {' -> '.join(hops)} -> {nxt}", r.headers.get("Content-Type", "")
            url = nxt
            continue
        note = ("redirects: " + " -> ".join(hops) + f" -> {url}") if hops else ""
        return r.status_code, r.content, url, note, r.headers.get("Content-Type", "")
    return 0, b"", url, "too many redirects", ""


def main():
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        todo = list(csv.DictReader(f, delimiter="\t"))
    PAGES.mkdir(parents=True, exist_ok=True)
    for item in todo:
        url = item["url"]
        m = manifest()
        if any(r["url"] == url for r in m):
            print("already fetched:", url)
            continue
        now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        status, body, final, note, ctype = get(url)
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
        notes = "; ".join(x for x in (note, item["notes"]) if x)
        append({"url": url, "saved_file": saved, "sha256": hashlib.sha256(body).hexdigest() if body else "",
                "fetched_at": now(), "http_status": status, "content_type": ctype, "notes": notes})
        print(status, len(body), ctype, fname, note)


if __name__ == "__main__":
    main()
