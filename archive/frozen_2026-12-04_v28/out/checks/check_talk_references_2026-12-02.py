"""Find every quotation of docs/talk_references_2026-12-02.md in its saved file, on the PDF page given (round v16, part B).

Purpose A, read only, prints only. Needs PyMuPDF (miniconda base interpreter). A quotation is written as
Quote (place, archive): "..."; archive is the three-digit number of a file of external/sources_2026-12-02_talk/pages/, or
"v15 NNN" for external/sources_2026-12-02_names/pages/. Compared after removing white space, hyphens, quotation-mark
shapes and ligatures. Also checks the SHA-256 of every saved file against the manifest.

Usage (from the project root): python out/checks/check_talk_references_2026-12-02.py
"""
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

import fitz

TALK, NAMES = Path("external/sources_2026-12-02_talk/pages"), Path("external/sources_2026-12-02_names/pages")
OFFSET = {"001": 294, "002": 80, "003": 453, "004": 0, "006": -2, "007": -1}  # printed page = PDF page + offset


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("‘", "'").replace("’", "'")
    return re.sub(r"[\s­\-‐‑–]+", "", s)


def pages(p):
    if p.suffix == ".pdf":
        return [pg.get_text() for pg in fitz.open(p)]
    s = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".json":
        return [html.unescape(re.sub(r"<[^>]+>", " ", json.loads(s)["message"].get("abstract", "")))]
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    return [html.unescape(re.sub(r"<[^>]+>", " ", s))]


bad = n = 0
text = Path("docs/talk_references_2026-12-02.md").read_text(encoding="utf-8")
for m in re.finditer(r'[Qq]uote \(([^()]*?)((?:v15 )?\d{3})\): "([^"]+)"', text):
    place, arc, q = m.groups()
    n += 1
    folder = NAMES if arc.startswith("v15") else TALK
    p = next(folder.glob(arc[-3:] + "_*"))
    ps = [norm(x) for x in pages(p)]
    hits = [i for i, x in enumerate(ps, 1) if norm(q) in x]
    if not hits:  # a footnote or sentence may run over a page end
        hits = [i for i in range(1, len(ps)) if norm(q) in ps[i - 1] + ps[i]]
    pg = re.search(r"p\. (\d+)", place)
    ok = bool(hits) and (not pg or int(pg.group(1)) in [i + OFFSET[arc] for i in hits])
    bad += not ok
    print("ok " if ok else "BAD", arc, place.strip(" ,"), "PDF page", hits if p.suffix == ".pdf" else "")
print(n, "quotations;", text.count("uote ("), "places with a quotation;", bad, "not found")
rows = list(csv.DictReader(open(TALK.parent / "manifest.csv", encoding="utf-8", newline="")))
wrong = [r["saved_file"] for r in rows if r["saved_file"] and hashlib.sha256(Path(r["saved_file"]).read_bytes()).hexdigest() != r["sha256"]]
print(len(rows), "manifest rows;", sum(bool(r["saved_file"]) for r in rows), "files; wrong SHA-256:", wrong)
sys.exit(bool(bad or wrong))
