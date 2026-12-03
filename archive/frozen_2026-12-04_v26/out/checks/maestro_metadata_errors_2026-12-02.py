"""MAESTRO metadata errors: examples where MAESTRO's own composer or title is wrong (not merely ambiguous).

Purpose A, read only. Reads raw/maestro-v3.0.0.csv, overrides/work_overrides.csv (the notes of the author's work-level
decisions of 2026-11-15 and 2026-11-16), the IMSLP work pages archived on 2026-12-02 in
external/sources_2026-12-02_names/pages/ and, read only, the local MusicBrainz mirror (work names of the MB works chosen in
work_overrides.csv). Writes out/checks/maestro_metadata_errors_2026-12-02.md. No override or data file is changed.

Usage (from the project root): python out/checks/maestro_metadata_errors_2026-12-02.py
"""
import csv
import hashlib
import re
from collections import Counter
from pathlib import Path

import psycopg2

from stage1_composer_alignment import DB_CONFIG

OUT = Path("out/checks/maestro_metadata_errors_2026-12-02.md")
PAGES = "external/sources_2026-12-02_names/pages/"

maestro = list(csv.DictReader(open("raw/maestro-v3.0.0.csv", encoding="utf-8", newline="")))
overrides = list(csv.DictReader(open("overrides/work_overrides.csv", encoding="utf-8-sig", newline="")))


def n_rec(composer, title):
    return sum(1 for r in maestro if r["canonical_composer"].strip() == composer and r["canonical_title"].strip() == title.strip())


def override(composer, title):
    hits = [o for o in overrides if o["canonical_composer"].strip() == composer and o["canonical_title"].strip() == title.strip()]
    assert len(hits) == 1, (composer, title, len(hits))
    return hits[0]


def page(name):
    p = Path(PAGES + name)
    assert p.exists(), p
    return f"`{PAGES}{name}`"


# type, MAESTRO composer, MAESTRO title, what is wrong, correct, IMSLP evidence (archived file, quoted field), suggested
ITEMS = [
    ("composer", "Claude Debussy", "Barcarolle, Op. 60", "credited to Debussy", "Frédéric Chopin, Barcarolle in F-sharp major, Op. 60",
     page("013_imslp_Chopin_Barcarolle_Op60.html") + ": 'Barcarolle, Op.60 (Chopin, Frédéric)', Key 'F-sharp major'", True),
    ("composer", "Frédéric Chopin", 'Variations and Fugue in E-flat Major, Op. 35, "Eroica"', "credited to Chopin",
     "Ludwig van Beethoven, Variations and Fugue in E-flat major, Op. 35 ('Eroica Variations')",
     page("014_imslp_Beethoven_Op35.html") + ": 'Variations and Fugue in E-flat major, Op.35 (Beethoven, Ludwig van)', Work Title 'Eroica Variations'", True),
    ("composer", "Frédéric Chopin", "Preludes, Book II, L 123, VI. Général Lavine - eccentric", "credited to Chopin",
     "Claude Debussy, Préludes, Book 2, No. 6 'Général Lavine, eccentric'",
     page("017_imslp_Debussy_Preludes_Livre2.html") + ": 'Préludes, Livre 2, CD 131 (Debussy, Claude)', contents 'General Lavine, eccentric (No.6)'", False),
    ("composer", "Domenico Scarlatti", "Sonata in D Major, K. 576", "credited to Scarlatti (whose sonatas are also numbered K.)",
     "Wolfgang Amadeus Mozart, Piano Sonata No. 18 in D major, K. 576",
     page("015_imslp_Mozart_K576.html") + ": 'Piano Sonata No.18 in D major, K.576 (Mozart, Wolfgang Amadeus)'", True),
    ("catalogue number", "Wolfgang Amadeus Mozart", "Nine variations on a minuet by Duport, K537", "K. 537 is a piano concerto",
     "9 Variations on a Minuet by Duport, K. 573",
     page("016_imslp_Mozart_K573.html") + ": '9 Variations on a Minuet by Duport, K.573'; " + page("028_imslp_Mozart_K537_guess.html") +
     ": 'Piano Concerto No.26 in D major, K.537', Instrumentation 'piano, orchestra'", True),
    ("catalogue number", "Alexander Scriabin", "Etude Op. 8, No. 13", "Op. 8 has 12 etudes, so there is no No. 13",
     "one of the 12 Etudes, Op. 8 (which one cannot be told from the title)",
     page("027_imslp_Scriabin_Op8.html") + ": '12 Etudes, Op.8', Movements/Sections '12 etudes'", False),
    ("key", "Frédéric Chopin", "Scherzo No. 2 in B-flat Major, Op. 31", "major instead of minor", "Scherzo No. 2 in B-flat minor, Op. 31",
     page("024_imslp_Chopin_Scherzo2_Op31.html") + ": Key 'B-flat minor (ends in D-flat)'", False),
    ("key", "Franz Liszt", "Hungarian Rhapsody No. 10 in E-flat Major, S. 244/10", "E-flat instead of E", "Hungarian Rhapsody No. 10 in E major, S. 244/10",
     page("025_imslp_Liszt_HR10.html") + ": 'Hungarian Rhapsody No.10 in E major'", False),
    ("key", "Johann Sebastian Bach", "Prelude from English Suite No. 3 in G Major", "major instead of minor",
     "English Suite No. 3 in G minor, BWV 808",
     page("029_imslp_Bach_English_Suite3_guess.html") + ": 'English Suite No.3 in G minor, BWV 808', Key 'G minor'", False),
    ("key", "Ludwig van Beethoven", "Sonata No. 11 in E-flat Major, Op. 22 (Complete)", "E-flat instead of B-flat",
     "Piano Sonata No. 11 in B-flat major, Op. 22",
     page("026_imslp_Beethoven_Op22.html") + ": Key 'B-flat major'", False),
]
SCHUBERT_PAGE = {"D. 958": "018_imslp_Schubert_D958.html", "D. 959": "019_imslp_Schubert_D959.html", "D. 960": "020_imslp_Schubert_D960.html",
                 "D. 894": "021_imslp_Schubert_D894.html", "D. 845": "022_imslp_Schubert_D845.html", "D. 840": "023_imslp_Schubert_D840.html"}


def main():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    def mb_work(gid):
        if not gid:
            return ""
        cur.execute("SELECT name FROM musicbrainz.work WHERE gid = %s", (gid,))
        r = cur.fetchone()
        return f"MB work {gid[:8]} '{r[0]}'" if r else f"MB work {gid[:8]} (not found)"

    rows = []
    for typ, comp, title, wrong, correct, imslp, sugg in ITEMS:
        o = override(comp, title)
        rows.append((typ, comp, title, wrong, correct, imslp + ("; " + mb_work(o["mb_work_gid"]) if o["mb_work_gid"] else "") +
                     f"; work_overrides.csv decision {o['decision']}, note '{o['note'][:120]}'", n_rec(comp, title), sugg))
    # Schubert sonatas: catalogue numbers counted up movement by movement
    sch = [o for o in overrides if o["canonical_composer"].strip() == "Franz Schubert" and "auto-incremented" in o["note"]]
    groups = {}
    for o in sch:
        correct = re.search(r"is (D\. \d+)", o["note"]).group(1)
        groups.setdefault(correct, []).append(o)
    sch_rows = []
    for correct, os_ in sorted(groups.items()):
        titles = sorted({o["canonical_title"].strip() for o in os_})
        n = sum(n_rec("Franz Schubert", t) for t in titles)
        gid = os_[0]["mb_work_gid"]
        sch_rows.append((correct, titles, n, page(SCHUBERT_PAGE[correct]), mb_work(gid)))
    conn.close()

    L = ["# MAESTRO metadata errors (2026-12-02)", "",
         "Purpose A. Read-only list, written by `out/checks/maestro_metadata_errors_2026-12-02.py`. It collects cases where the MAESTRO "
         "metadata itself is wrong (composer, catalogue number or key), not cases that are only ambiguous. Sources: the MAESTRO metadata "
         "file `raw/maestro-v3.0.0.csv` (identical to `maestro-v3.0.0.csv` of Zenodo record 4734828, version 3.0.0: md5 "
         "a58880e1f235de49a5914979dcc543ee in both), the notes of the work-level decisions in `overrides/work_overrides.csv`, IMSLP work "
         "pages archived on 2026-12-02 in `external/sources_2026-12-02_names/pages/` (manifest in the same folder), and the local "
         "MusicBrainz mirror (read only). Recordings = rows of the MAESTRO file with the same composer and title. No override or data "
         "file was changed.", "",
         "## 1. Errors other than the Schubert catalogue numbers", "",
         "| # | Type | MAESTRO composer | MAESTRO title | What is wrong | Correct | Evidence | Recordings | Suggested for the talk |",
         "|---|---|---|---|---|---|---|---|---|"]
    for i, (typ, comp, title, wrong, correct, ev, n, sugg) in enumerate(rows, 1):
        L.append(f"| {i} | {typ} | {comp} | {title} | {wrong} | {correct} | {ev} | {n} | {'yes' if sugg else ''} |")
    L += ["", "## 2. Schubert sonatas: catalogue numbers counted up movement by movement", "",
          "In these titles each movement of one sonata carries the next Deutsch number, so the number names another sonata (in another key). "
          "The key in the title is right; the number is wrong. The correct number, from the note of the decision, agrees with the key on the "
          "archived IMSLP page.", "",
          "| Correct sonata | MAESTRO titles (composer Franz Schubert) | Recordings | Evidence |", "|---|---|---|---|"]
    for correct, titles, n, ev, mbw in sch_rows:
        L.append(f"| {correct} | {'; '.join(titles)} | {n} | {ev}; {mbw} |")
    n_sch_titles = sum(len(t) for _, t, _, _, _ in sch_rows)
    n_sch_rec = sum(n for _, _, n, _, _ in sch_rows)
    cnt = Counter(r[0] for r in rows)
    rec = Counter()
    for r in rows:
        rec[r[0]] += r[6]
    L += ["", "## 3. Count by type", "", "| Type | Titles | Recordings |", "|---|---|---|"]
    for typ in ("composer", "catalogue number", "key"):
        extra_t = n_sch_titles if typ == "catalogue number" else 0
        extra_r = n_sch_rec if typ == "catalogue number" else 0
        L.append(f"| {typ} | {cnt[typ] + extra_t} | {rec[typ] + extra_r} |")
    L.append(f"| all | {len(rows) + n_sch_titles} | {sum(rec.values()) + n_sch_rec} |")
    L += ["", f"The catalogue-number row includes the {n_sch_titles} Schubert titles of section 2 ({n_sch_rec} recordings).", "",
          "## 4. Suggested for the talk", "",
          "The five clearest cases, each with an archived IMSLP page: Barcarolle, Op. 60 under Debussy (it is Chopin's); the Eroica "
          "Variations, Op. 35 under Chopin (Beethoven's); Sonata in D major, K. 576 under Scarlatti (Mozart's); the Duport Variations "
          "numbered K537 (K. 537 is a piano concerto; the variations are K. 573); and Schubert's C minor sonata D. 958, whose movements "
          "are numbered D. 959, D. 960 and D. 961.", "",
          "## 5. Not counted", "",
          "- Ambiguous, not errors: 'Prelude and Fugue in D-flat Major, WTC I, BWV 848' (D-flat and C-sharp are enharmonic); the Schubert / "
          "Godowsky Moment Musical labelled F-sharp minor (an arrangement may be transposed); 'Tarantella, Venezia e Napoli in G Minor, S.159' "
          "(the decision note says only that the label may be wrong); 'Sonata in A Min.' under Schubert (three A minor sonatas exist); "
          "'Valse-Caprice No. 6 from Soirees de Vienne' under Schubert (Liszt's piece on Schubert's waltz; credited to Liszt under the RDA "
          "rule, `validation/en/arrangement_rule_rda.md`).",
          "- No spelling errors are recorded in `overrides/work_overrides.csv`; the many spellings of one title (for example of Chopin's "
          "Op. 22) are variants, not errors.", ""]
    OUT.write_text("\n".join(L), encoding="utf-8")
    print("wrote", OUT, hashlib.sha256(OUT.read_bytes()).hexdigest()[:8], dict(cnt), "schubert titles", n_sch_titles, "recordings", n_sch_rec)


if __name__ == "__main__":
    main()
