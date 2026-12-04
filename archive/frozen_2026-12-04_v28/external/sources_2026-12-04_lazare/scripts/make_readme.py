"""Writes external/sources_2026-12-04_lazare/README.md from manifest.csv (round v25, 2026-12-04).

Usage (from the project root): python external/sources_2026-12-04_lazare/scripts/make_readme.py"""
import csv
from pathlib import Path
D = Path("external/sources_2026-12-04_lazare")
rows = list(csv.DictReader(open(D / "manifest.csv", encoding="utf-8", newline="")))
L = ["# Sources on Martin Lazare (table 7, row 12), saved on 2026-12-04 (local date; the times below are UTC)", "",
     "Hortense Parent, Répertoire encyclopédique du pianiste: analyse raisonnée d'oeuvres choisies pour le piano, du XVIe siècle au XXe siècle, vol. 2 (Auteurs modernes) (Paris: Hachette, 1907), p. 170; "
     "archive.org item BSG_8QSUP1226_2. Volume and publisher are on the title page in the OCR text (\"TOME DEUXIÈME\", \"LIBRAIRIE HACHETTE\"); the year 1907 is in the item metadata, not on the title page of the OCR text.", "",
     "- Scan page n209: running head \"170 — Lange (Notice)\", printed page 170 (entry Lazare). Scan page n210: running head \"Lazare (Notice) — 171\", printed page 171 (end of the entry, a list of pieces).".replace("—", "-"),
     "- The download address of the plain OCR text redirected to dn760108.eu.archive.org, which is not one of the domains of this round; it was not followed. The OCR text was saved from the full-text page of the same item on archive.org.", "",
     "| URL | File | SHA-256 | Fetched (UTC) | HTTP status | Note |", "|---|---|---|---|---|---|"]
L += [f"| {r['url']} | {r['saved_file'] or 'none'} | {r['sha256'] or 'none'} | {r['fetched_at']} | {r['http_status']} | {r['notes'].replace('|', '/')} |" for r in rows]
(D / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
