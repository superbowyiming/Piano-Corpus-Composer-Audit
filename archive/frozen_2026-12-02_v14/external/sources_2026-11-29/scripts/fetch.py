"""Fetch helper for the data-change round of 2026-11-29. Allowed hosts only. Every response is saved under
external/sources_2026-11-29/pages/ and recorded in external/sources_2026-11-29/manifest.csv
(url, saved_file, sha256, fetched_at to the second in UTC, http_status, final_url, bytes, notes).
A URL already in the manifest is read from disk and not fetched again. At least 5 seconds between requests;
one retry on error; stops after two failed requests in a row."""
import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path("external/sources_2026-11-29")
PAGES = ROOT / "pages"
MANIFEST = ROOT / "manifest.csv"
HOSTS = {"imslp.org", "web.archive.org", "en.wikipedia.org", "www.genuin.de", "heinrichshofen.de", "www.heinrichshofen.de"}  # heinrichshofen.de added 2026-11-29
UA = "PianoCorpusSourceCheck/0.1 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 5.0
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "final_url", "bytes", "notes"]  # notes added 2026-11-29
_last = [0.0]
_fail = [0]


def manifest():
    if not MANIFEST.exists():
        return {}
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        return {r["url"]: r for r in csv.DictReader(f)}


def _get(url):
    wait = INTERVAL - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=90)
        out = (r.status_code, r.content, r.url)
    except requests.RequestException as e:
        out = (0, repr(e).encode(), url)
    _last[0] = time.time()
    return out


def fetch(url, name, ext):
    """Return (status, bytes, path)."""
    if urlparse(url).hostname not in HOSTS:
        raise SystemExit(f"STOP: host not allowed: {url}")
    PAGES.mkdir(parents=True, exist_ok=True)
    m = manifest()
    if url in m:
        p = ROOT / m[url]["saved_file"]
        return int(m[url]["http_status"]), p.read_bytes(), p
    status, body, final = _get(url)
    if status != 200:
        status, body, final = _get(url)
    if urlparse(final).hostname not in HOSTS:
        raise SystemExit(f"STOP: redirected to a host not allowed: {final}")
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:80]
    p = PAGES / f"{len(m) + 1:03d}_{safe}.{ext}"
    p.write_bytes(body)
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"url": url, "saved_file": p.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(body).hexdigest(),
                    "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "http_status": status,
                    "final_url": final, "bytes": len(body)})
    if status != 200:
        _fail[0] += 1
        if _fail[0] >= 2:
            raise SystemExit(f"STOP: two failed requests in a row (last {status} {url})")
    else:
        _fail[0] = 0
    return status, body, p
