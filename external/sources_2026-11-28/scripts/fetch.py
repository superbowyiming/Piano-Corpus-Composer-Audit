"""Fetch helper for the source round of 2026-11-28. Saves every response under external/sources_2026-11-28/ and
appends to manifest.csv (file, url, retrieved_utc, http_status, bytes, sha256). A URL already in the manifest is
read from disk and not fetched again."""
import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

DIR = Path("external/sources_2026-11-28")
MANIFEST = DIR / "manifest.csv"
HOSTS = {"unstats.un.org", "imslp.org", "en.wikipedia.org", "piano-midi.de", "www.piano-midi.de"}
UA = "PianoCorpusSourceCheck/0.1 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 1.5
FIELDS = ["file", "url", "retrieved_utc", "http_status", "bytes", "sha256"]
_last = [0.0]
_fail = {}


def _manifest():
    if not MANIFEST.exists():
        return {}
    with open(MANIFEST, encoding="utf-8", newline="") as f:
        return {r["url"]: r for r in csv.DictReader(f)}


def fetch(url, name, ext):
    """Return (status, bytes, file path)."""
    host = urlparse(url).hostname
    if host not in HOSTS:
        raise SystemExit(f"STOP: host not allowed: {host}")
    DIR.mkdir(parents=True, exist_ok=True)
    m = _manifest()
    if url in m:
        p = DIR / m[url]["file"]
        return int(m[url]["http_status"]), p.read_bytes(), p
    wait = INTERVAL - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
        status, body = r.status_code, r.content
    except requests.RequestException as e:
        status, body = 0, repr(e).encode()
    _last[0] = time.time()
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
        w.writerow({"file": fname, "url": url, "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "http_status": status, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    if status != 200:
        _fail[host] = _fail.get(host, 0) + 1
        if _fail[host] >= 2:
            raise SystemExit(f"STOP: two failed requests in a row for {host} (last {status} {url})")
    else:
        _fail[host] = 0
    return status, body, p
