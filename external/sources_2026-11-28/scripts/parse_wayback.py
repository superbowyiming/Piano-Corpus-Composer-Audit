"""Parse the saved Wayback copies of piano-midi.de composer pages (external/sources_2026-11-28/maps_wayback/):
for every .mid link, the page heading (h1, composer), the nearest preceding h2 (work) and the link text (part).
Prints JSON {basename: [ {page_file, final_url, composer, work, part} ]} to stdout. Reads saved files only."""
import csv
import html
import json
import re
import sys
from pathlib import Path

DIR = Path("external/sources_2026-11-28/maps_wayback")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse(text):
    h1 = [clean(m) for m in re.findall(r"<h1[^>]*>(.*?)</h1>", text, re.S | re.I)]
    out = []
    events = [(m.start(), "h2", clean(m.group(1))) for m in re.finditer(r"<h2[^>]*>(.*?)</h2>", text, re.S | re.I)]
    events += [(m.start(), "a", (m.group(1), clean(m.group(2))))
               for m in re.finditer(r'<a[^>]+href="([^"]+\.mid)"[^>]*>(.*?)</a>', text, re.S | re.I)]
    work = ""
    for _, kind, v in sorted(events, key=lambda e: e[0]):
        if kind == "h2":
            work = v
        else:
            out.append(dict(href=v[0], composer=" / ".join(h1), work=work, part=v[1]))
    return out


def main():
    with open(DIR / "manifest.csv", encoding="utf-8", newline="") as f:
        man = [r for r in csv.DictReader(f) if r["http_status"] == "200" and r["file"].endswith(".html")]
    res = {}
    for r in man:
        t = (DIR / r["file"]).read_bytes().decode("utf-8", errors="replace")
        for e in parse(t):
            e.update(page_file=r["file"], final_url=r["final_url"])
            res.setdefault(Path(e["href"]).name, []).append(e)
    sys.stdout.reconfigure(encoding="utf-8")
    json.dump(res, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
