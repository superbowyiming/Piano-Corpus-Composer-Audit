"""Fetch helper of round v20 (2026-12-03), part E: sources for the five rows of the classification behind table 7 that had none.
Every response is saved under external/sources_2026-12-03_table7/pages/ and a row is appended to manifest.csv (url, saved_file, sha256,
fetched_at, http_status, content_type, notes). Only the eight hosts below; redirects are followed by hand and every hop is checked.
A URL already in the manifest is not fetched again. Nothing is retried: a 403, 429, login or bot-check page, timeout or error is
recorded and skipped; after a 403 or 429 the host is not asked again in the same run.

Usage (from the project root): python external/sources_2026-12-03_table7/scripts/fetch.py LIST.tsv   (columns name, url, notes)"""
import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

DIR = Path("external/sources_2026-12-03_table7")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"
HOSTS = {"imslp.org", "web.archive.org"} | {f"{x}.wikipedia.org" for x in ("en", "de", "fr", "es", "nl", "pt")}
UA = "PianoCorpusSourceCheck/0.5 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 3.0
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


def allowed(url):
    return urlparse(url).hostname in HOSTS and urlparse(url).scheme == "https"


def get_once(url):
    """Follow up to 5 redirects by hand; every hop must be on an allowed host. Returns (status, body, final_url, note)."""
    hops = []
    for _ in range(6):
        host = urlparse(url).hostname
        if not allowed(url):
            return 0, b"", "", url, f"not fetched: redirect to a host that is not allowed ({host}); hops: {' -> '.join(hops)}"
        time.sleep(INTERVAL)
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60, allow_redirects=False)
        except requests.RequestException as e:
            return 0, b"", "", url, f"request failed: {type(e).__name__}"
        if r.status_code in (301, 302, 303, 307, 308) and "Location" in r.headers:
            hops.append(f"{r.status_code} {url}")
            url = urljoin(url, r.headers["Location"])
            continue
        note = ("redirects: " + " -> ".join(hops) + f" -> {url}") if hops else ""
        return r.status_code, r.content, r.headers.get("Content-Type", ""), url, note
    return 0, b"", "", url, "too many redirects"


def main():
    with open(sys.argv[1], encoding="utf-8", newline="") as f:
        todo = list(csv.DictReader(f, delimiter="\t"))
    PAGES.mkdir(parents=True, exist_ok=True)
    blocked = {}
    for item in todo:
        url = item["url"]
        m = manifest()
        if any(r["url"] == url for r in m):
            print("already fetched:", url)
            continue
        host = urlparse(url).hostname
        now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # to the second, UTC
        if not allowed(url):
            append({"url": url, "saved_file": "", "sha256": "", "fetched_at": now(), "http_status": "", "content_type": "",
                    "notes": f"not fetched: host {host} is not allowed in this round. {item['notes']}".strip()})
            print("skip host", url)
            continue
        if blocked.get(host):
            append({"url": url, "saved_file": "", "sha256": "", "fetched_at": now(), "http_status": "", "content_type": "", "notes": f"not fetched: {host} answered {blocked[host]} before. {item['notes']}".strip()})
            continue
        status, body, ctype, final, note = get_once(url)
        if status in (403, 429):
            blocked[host] = status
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
            saved = f"external/sources_2026-12-03_table7/pages/{fname}"
        notes = "; ".join(x for x in (note, item["notes"]) if x)
        append({"url": url, "saved_file": saved, "sha256": hashlib.sha256(body).hexdigest() if body else "",
                "fetched_at": now(), "http_status": status, "content_type": ctype, "notes": notes})
        print(status, len(body), fname, final if final != url else "")


if __name__ == "__main__":
    main()
