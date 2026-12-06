"""Fetch helper for the RDA classification round of 2026-11-30. Allowed hosts only. Every response is saved under
external/sources_2026-11-30/pages/ and recorded in external/sources_2026-11-30/manifest.csv
(url, saved_file, sha256, fetched_at to the second in UTC, http_status, final_url, bytes, notes).
A URL already in the manifest is read from disk and not fetched again. At least 5 seconds between requests;
one retry on error; stops after three failed requests in a row. Run from the project root."""
import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path("external/sources_2026-11-30")
PAGES = ROOT / "pages"
MANIFEST = ROOT / "manifest.csv"
HOSTS = {"id.loc.gov", "web.library.yale.edu", "www.rdatoolkit.org", "imslp.org"}
UA = "PianoCorpusSourceCheck/0.1 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 5.0
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "final_url", "bytes", "notes"]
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


def fetch(url, name, ext, notes=""):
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
                    "final_url": final, "bytes": len(body), "notes": notes if status == 200 else (notes + " " if notes else "") + f"failed: HTTP {status}"})
    if status != 200:
        _fail[0] += 1
        if _fail[0] >= 3:
            raise SystemExit(f"STOP: three failed requests in a row (last {status} {url})")
    else:
        _fail[0] = 0
    return status, body, p
