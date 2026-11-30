"""Fetch helper for the Jack Ailau check of 2026-11-30 (round of the source audit). Saves every response under
external/sources_2026-11-30_ailau/pages/ and appends to external/sources_2026-11-30_ailau/manifest.csv
(url, saved_file, sha256, fetched_at, http_status, notes). Only imslp.org and en.wikipedia.org are allowed.
A URL already in the manifest is not fetched again. Two failed requests in a row stop the run.

Usage (from the project root): python external/sources_2026-11-30_ailau/scripts/fetch.py NAME EXT URL [NOTES]"""
import csv
import hashlib
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

DIR = Path("external/sources_2026-11-30_ailau")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"
HOSTS = {"imslp.org", "en.wikipedia.org"}
UA = "PianoCorpusSourceCheck/0.1 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 1.5
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "notes"]
STATE = DIR / "scripts" / ".fail_count"


def manifest():
    if not MANIFEST.exists():
        return []
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    name, ext, url = sys.argv[1], sys.argv[2], sys.argv[3]
    notes = sys.argv[4] if len(sys.argv) > 4 else ""
    if urlparse(url).hostname not in HOSTS:
        raise SystemExit(f"STOP: host not allowed: {urlparse(url).hostname}")
    fails = int(STATE.read_text()) if STATE.exists() else 0
    if fails >= 2:
        raise SystemExit("STOP: two failed requests in a row")
    m = manifest()
    if any(r["url"] == url for r in m):
        print("already fetched:", url)
        return
    PAGES.mkdir(parents=True, exist_ok=True)
    time.sleep(INTERVAL)
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
        status, body = r.status_code, r.content
    except requests.RequestException as e:
        status, body = 0, repr(e).encode()
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    seq = len(m) + 1
    fname = f"{seq:03d}_{re.sub(r'[^A-Za-z0-9._-]+', '_', name)[:80]}.{ext}"
    (PAGES / fname).write_bytes(body)
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"url": url, "saved_file": f"external/sources_2026-11-30_ailau/pages/{fname}",
                    "sha256": hashlib.sha256(body).hexdigest(), "fetched_at": fetched, "http_status": status, "notes": notes})
    STATE.write_text(str(fails + 1 if status != 200 else 0))
    print(status, len(body), fname)


if __name__ == "__main__":
    main()
