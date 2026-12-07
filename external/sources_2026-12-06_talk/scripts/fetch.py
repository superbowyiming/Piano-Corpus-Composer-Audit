"""Fetch helper for three references of the talk (round of 2026-12-07; folder name as given in the instructions).
Each listed URL is requested once (GET, no redirect followed, no retry); the response body is saved under
external/sources_2026-12-06_talk/pages/ and one row is written to external/sources_2026-12-06_talk/manifest.csv (url, saved_file,
sha256, fetched_at, http_status, content_type, notes). A refusal (403, bot check, redirect) is recorded as it is.
For the OUP contact page the notes hold the text of the section "Text and Data Mining Reservation Policy" as found in the saved
page (tags removed, whitespace joined), or a note that it was not found.

Usage (from the project root): python external/sources_2026-12-06_talk/scripts/fetch.py"""
import csv
import hashlib
import html
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

DIR = Path("external/sources_2026-12-06_talk")
PAGES = DIR / "pages"
MANIFEST = DIR / "manifest.csv"
UA = "PianoCorpusSourceCheck/0.2 (academic research on classical piano corpus metadata; read-only)"
INTERVAL = 2.0
FIELDS = ["url", "saved_file", "sha256", "fetched_at", "http_status", "content_type", "notes"]
LIST = [("oup_contact_us", "https://academic.oup.com/pages/contact-us"),
        ("un_m49", "https://unstats.un.org/unsd/methodology/m49/"),
        ("pmc_PMC3406211", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3406211")]


def tdm_section(body: bytes) -> str:
    text = body.decode("utf-8", errors="replace")
    i = text.find("Text and Data Mining Reservation Policy")
    if i < 0:
        return "section 'Text and Data Mining Reservation Policy' not found in the saved page"
    part = text[i:]
    # the section ends at the next heading
    m = re.search(r"<h[1-6][\s>]", part[60:])
    part = part[:60 + m.start()] if m else part[:6000]
    plain = html.unescape(re.sub(r"<[^>]+>", " ", part))
    return "excerpt of the section: " + re.sub(r"\s+", " ", plain).strip()


def main():
    if MANIFEST.exists():
        raise SystemExit("STOP: manifest.csv exists; every URL is requested only once")
    PAGES.mkdir(parents=True, exist_ok=True)
    rows = []
    for seq, (name, url) in enumerate(LIST, 1):
        time.sleep(INTERVAL)
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        note = ""
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60, allow_redirects=False)
            status, body, ctype = r.status_code, r.content, r.headers.get("Content-Type", "")
            if status in (301, 302, 303, 307, 308):
                note = f"redirect to {r.headers.get('Location', '')} not followed (one request per URL)"
        except requests.RequestException as e:
            status, body, ctype, note = 0, b"", "", f"request failed: {type(e).__name__}"
        ext = "pdf" if body[:5] == b"%PDF-" else "html"
        saved = ""
        if body:
            fname = f"{seq:03d}_{name}.{ext}"
            (PAGES / fname).write_bytes(body)
            saved = f"{DIR.as_posix()}/pages/{fname}"
        if name == "oup_contact_us":
            note = "; ".join(x for x in (note, tdm_section(body) if status == 200 else "section not read: no page") if x)
        rows.append({"url": url, "saved_file": saved, "sha256": hashlib.sha256(body).hexdigest() if body else "",
                     "fetched_at": now, "http_status": status, "content_type": ctype, "notes": note})
        print(status, len(body), ctype, saved, note[:200])
    with open(MANIFEST, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
