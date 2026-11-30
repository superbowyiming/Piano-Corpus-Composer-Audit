"""Read-only checks behind the MAPS br and bk claims (data-change round of 2026-11-29).

Runs SELECT queries against the local MusicBrainz mirror (connection settings imported from stage1_composer_alignment.DB_CONFIG;
read-only session; closed at the end) and looks up surnames in the project's own composer lists (raw/imslp_piano_solo.csv,
raw/full_music_pieces.tsv, the reviewed r3 maps). No network. Writes only external/sources_2026-11-29/mb_queries.json
(every query text, its parameters and its result rows, the run time in UTC and the mirror's replication sequence).
Run from the project root: python external/sources_2026-11-29/scripts/mb_queries.py
"""
import contextlib
import csv
import io
import json
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import psycopg2  # noqa: E402

from stage1_composer_alignment import DB_CONFIG  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    from stage1_r3_review import load_reviewed_map  # noqa: E402

OUT = Path("external/sources_2026-11-29/mb_queries.json")
GIDS = {"Johannes Brahms": "c70d12a2-24fe-4f83-a6e6-57d84f8efb51", "Heinrich Lichner": "e3877cf0-6855-41cf-85b2-fcbac3780552",
        "Gustav Lange": "e901439c-78ea-4674-bbe7-462492de9a08", "Robert Leonard": "45888e35-611f-4968-9c6b-b9255b7247da"}
NAMES = ["Johannes Brahms", "Heinrich Lichner", "Gustav Lange", "Robert Leonard", "Robert Léonard", "Robert Leonhardt", "Max Paul Heller",
         "M. P. Heller", "M.P. Heller", "Paul Heller", "Max Heller", "Ferd. Keller", "Ferdinand Keller"]
SORT_NAMES = ["Brahms, Johannes", "Lichner, Heinrich", "Lange, Gustav", "Leonard, Robert", "Léonard, Robert", "Heller, Max Paul",
              "Heller, M. P.", "Keller, Ferd.", "Keller, Ferdinand"]
IMSLP_KEYS = ["Brahms,_Johannes", "Lichner,_Heinrich", "Lange,_Gustav", "Leonard,_Robert", "Heller,_Max_Paul"]

log = []


def run(cur, label, sql, args=()):
    cur.execute(sql, args)
    rows = [[str(x) if x is not None else None for x in r] for r in cur.fetchall()]
    log.append({"label": label, "sql": " ".join(sql.split()), "args": [str(a) for a in args], "rows": rows})
    return rows


def fold(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def main():
    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    c = psycopg2.connect(**DB_CONFIG)
    try:
        c.set_session(readonly=True, autocommit=True)
        cur = c.cursor()
        cur.execute("SET search_path TO musicbrainz")
        rep = run(cur, "replication_control", "SELECT current_schema_sequence, current_replication_sequence, last_replication_date FROM replication_control")
        lt_imslp = run(cur, "link_type IMSLP artist-url", "SELECT id FROM link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt_comp = run(cur, "link_type composer artist-work", "SELECT id FROM link_type WHERE name = 'composer' AND entity_type0 = 'artist' AND entity_type1 = 'work'")
        assert len(lt_imslp) == 1 and len(lt_comp) == 1
        li, lc = int(lt_imslp[0][0]), int(lt_comp[0][0])
        art = """SELECT a.gid::text, a.name, a.sort_name, t.name AS type, a.begin_date_year, a.begin_date_month, a.begin_date_day,
                        a.end_date_year, a.end_date_month, a.end_date_day, ar.name AS area, ba.name AS begin_area, a.comment,
                        (SELECT count(*) FROM l_artist_work l JOIN link k ON k.id = l.link WHERE l.entity0 = a.id AND k.link_type = %s) AS n_composer_works,
                        (SELECT string_agg(u.url, ' ' ORDER BY u.url) FROM l_artist_url l JOIN link k ON k.id = l.link JOIN url u ON u.id = l.entity1
                          WHERE l.entity0 = a.id AND k.link_type = %s) AS imslp_urls
                 FROM artist a LEFT JOIN artist_type t ON t.id = a.type LEFT JOIN area ar ON ar.id = a.area LEFT JOIN area ba ON ba.id = a.begin_area"""
        for name, g in GIDS.items():
            run(cur, f"artist by gid: {name}", art + " WHERE a.gid = %s::uuid", (lc, li, g))
        run(cur, "composer works of 45888e35 (Robert Léonard)",
            """SELECT w.gid::text, w.name FROM l_artist_work l JOIN link k ON k.id = l.link JOIN work w ON w.id = l.entity1
               JOIN artist a ON a.id = l.entity0 WHERE k.link_type = %s AND a.gid = %s::uuid ORDER BY w.name""", (lc, GIDS["Robert Leonard"]))
        for nm in NAMES:
            run(cur, f"artist by name (case-insensitive): {nm}", art + " WHERE lower(a.name) = lower(%s)", (lc, li, nm))
        for sn in SORT_NAMES:
            run(cur, f"artist by sort name (case-insensitive): {sn}", art + " WHERE lower(a.sort_name) = lower(%s)", (lc, li, sn))
        for nm in ["Lichner", "Leonhardt", "Ferd% Keller", "Keller, Ferd%", "M. P. Heller", "M.P. Heller", "Max Paul Heller", "Heller, Max Paul"]:
            run(cur, f"artist alias like: {nm}",
                """SELECT a.gid::text, a.name, al.name, al.sort_name FROM artist_alias al JOIN artist a ON a.id = al.artist
                   WHERE al.name ILIKE %s OR al.sort_name ILIKE %s ORDER BY a.name""", (f"%{nm}%", f"%{nm}%"))
        run(cur, "artists with surname Keller and given name starting Ferd",
            "SELECT a.gid::text, a.name, a.sort_name, a.begin_date_year, a.end_date_year FROM artist a "
            "WHERE a.sort_name ILIKE 'Keller, Ferd%%' OR a.name ILIKE 'Ferd%% Keller'")
        for k in IMSLP_KEYS:
            run(cur, f"artists whose IMSLP link is Category:{k}",
                """SELECT a.gid::text, a.name, u.url FROM l_artist_url l JOIN link k ON k.id = l.link JOIN url u ON u.id = l.entity1
                   JOIN artist a ON a.id = l.entity0 WHERE k.link_type = %s AND u.url ILIKE %s""", (li, f"%/Category:{k}"))
        cur.close()
    finally:
        c.close()

    # project composer lists (local files, no database)
    imslp = Counter(r["Composer"] for r in csv.DictReader(open("raw/imslp_piano_solo.csv", encoding="utf-8-sig")))
    gm = Counter()
    with open("raw/full_music_pieces.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            gm[f"{r['surname']}, {r['firstname']}"] += 1
    lists = {}
    for sur in ("Brahms", "Lichner", "Lange", "Leonard", "Leonhardt", "Heller", "Keller"):
        lists[sur] = {"IMSLP solo piano list": sorted(k for k in imslp if fold(k).startswith(fold(sur) + ",")),
                      "GiantMIDI candidate list (2026 re-run)": sorted(k for k in gm if fold(k).startswith(fold(sur) + ","))}
    reviewed = {}
    for src in ("imslp", "giantmidi"):
        m = load_reviewed_map(src)[0]
        sel = m[m["source_key"].isin(["Brahms, Johannes", "Lichner, Heinrich", "Lange, Gustav", "Leonard, Robert", "Heller, Max Paul"])]
        reviewed[src] = [{c: r[c] for c in ("source_key", "method", "usable_for_corpus", "mb_gid", "mb_name", "mb_birth_year", "mb_death_year")}
                         for _, r in sel.iterrows()]
    OUT.write_text(json.dumps({"run_at_utc": started, "replication": rep, "queries": log, "local_lists": lists,
                               "reviewed_r3_maps": reviewed}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("wrote", OUT, len(log), "queries")


if __name__ == "__main__":
    main()
