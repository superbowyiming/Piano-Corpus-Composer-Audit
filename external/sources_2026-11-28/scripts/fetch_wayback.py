"""Fetch helper for the MAPS Wayback round of 2026-11-28. Only web.archive.org. Saves every response under
external/sources_2026-11-28/maps_wayback/ and appends to its manifest.csv (file, url, final_url, retrieved_utc,
http_status, bytes, sha256). A URL already in the manifest is read from disk and not fetched again.
At least 5 seconds between requests; one retry on error; stops after two failed requests in a row."""
import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

DIR = Path("external/sources_2026-11-28/maps_wayback")
MANIFEST = DIR / "manifest.csv"
HOSTS = {"web.archive.org"}
UA = "PianoCorpusSourceCheck/0.1 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 5.0
FIELDS = ["file", "url", "final_url", "retrieved_utc", "http_status", "bytes", "sha256"]
_last = [0.0]
_fail = [0]


def _manifest():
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
    """Return (status, bytes, final_url, file path)."""
    if urlparse(url).hostname not in HOSTS:
        raise SystemExit(f"STOP: host not allowed: {url}")
    DIR.mkdir(parents=True, exist_ok=True)
    m = _manifest()
    if url in m:
        p = DIR / m[url]["file"]
        return int(m[url]["http_status"]), p.read_bytes(), m[url]["final_url"], p
    status, body, final = _get(url)
    if status != 200:
        status, body, final = _get(url)  # one retry
    if urlparse(final).hostname not in HOSTS:
        raise SystemExit(f"STOP: redirected off web.archive.org: {final}")
    seq = len(m) + 1
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:80]
    fname = f"{seq:03d}_{safe}.{ext}"
    p = DIR / fname
    p.write_bytes(body)
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({"file": fname, "url": url, "final_url": final,
                    "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "http_status": status, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    if status != 200:
        _fail[0] += 1
        if _fail[0] >= 2:
            raise SystemExit(f"STOP: two failed requests in a row (last {status} {url})")
    else:
        _fail[0] = 0
    return status, body, final, p
