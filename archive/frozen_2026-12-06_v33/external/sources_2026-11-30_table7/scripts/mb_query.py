"""Local MusicBrainz queries for the table 7 sourcing round (2026-11-30).

For each composer of validation/en/manual_checked_vs_mb_review_r3.csv (130 rows), the MusicBrainz entry matched to the
GiantMIDI-Piano composer list (r3 map with the review table applied, stage1_r3_review.load_reviewed_map) is read from the
local mirror: name, dates, area, begin area (birth place), end area, aliases, the chain of each area up to a Country by the
relationship "part of", and the URLs of the relationships IMSLP, wikipedia and wikidata. Read only (SELECT); the
connection settings are imported from stage1_composer_alignment.DB_CONFIG and are not written anywhere. The queries and
results go to external/sources_2026-11-30_table7/mb_queries.json.

Usage (from the project root): python external/sources_2026-11-30_table7/scripts/mb_query.py"""
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import psycopg2  # noqa: E402

from stage1_composer_alignment import DB_CONFIG  # noqa: E402
from stage1_r3_review import load_reviewed_map  # noqa: E402

OUT = Path("external/sources_2026-11-30_table7/mb_queries.json")
CLASS = Path("validation/en/manual_checked_vs_mb_review_r3.csv")

Q_ARTIST = """SELECT a.gid::text, a.name, a.sort_name, a.comment, a.begin_date_year, a.begin_date_month, a.begin_date_day,
       a.end_date_year, a.end_date_month, a.end_date_day, a.ended, at.name AS type,
       a.area, a.begin_area, a.end_area
FROM musicbrainz.artist a LEFT JOIN musicbrainz.artist_type at ON at.id = a.type
WHERE a.gid = %s"""

Q_AREA_CHAIN = """WITH RECURSIVE chain(id, depth) AS (
  SELECT %s::int, 0
  UNION ALL
  SELECT laa.entity0, chain.depth + 1
  FROM chain JOIN musicbrainz.l_area_area laa ON laa.entity1 = chain.id
  JOIN musicbrainz.link l ON l.id = laa.link JOIN musicbrainz.link_type lt ON lt.id = l.link_type
  WHERE lt.name = 'part of' AND chain.depth < 10
)
SELECT chain.depth, ar.name, aty.name AS type, ar.ended
FROM chain JOIN musicbrainz.area ar ON ar.id = chain.id LEFT JOIN musicbrainz.area_type aty ON aty.id = ar.type
ORDER BY chain.depth"""

Q_URLS = """SELECT lt.name, u.url
FROM musicbrainz.artist a JOIN musicbrainz.l_artist_url lau ON lau.entity0 = a.id
JOIN musicbrainz.link l ON l.id = lau.link JOIN musicbrainz.link_type lt ON lt.id = l.link_type
JOIN musicbrainz.url u ON u.id = lau.entity1
WHERE a.gid = %s AND lt.name IN ('IMSLP', 'wikipedia', 'wikidata')
ORDER BY lt.name, u.url"""

Q_ALIASES = """SELECT aa.name, aa.sort_name, aat.name AS type, aa.locale, aa.primary_for_locale
FROM musicbrainz.artist a JOIN musicbrainz.artist_alias aa ON aa.artist = a.id
LEFT JOIN musicbrainz.artist_alias_type aat ON aat.id = aa.type
WHERE a.gid = %s ORDER BY aa.name"""

Q_BY_NAME = """SELECT a.gid::text, a.name, a.comment, a.begin_date_year, a.end_date_year, at.name AS type,
       ar.name AS area, ba.name AS begin_area
FROM musicbrainz.artist a LEFT JOIN musicbrainz.artist_type at ON at.id = a.type
LEFT JOIN musicbrainz.area ar ON ar.id = a.area LEFT JOIN musicbrainz.area ba ON ba.id = a.begin_area
WHERE a.name ILIKE %s ORDER BY a.begin_date_year NULLS LAST, a.gid"""

# People named in the reasons of the classification (not the matched composer), looked up by name.
NAMED = [(29, "Charles Collin"), (29, "Charles%Collin"), (9, "%Delphin Alard%"), (100, "Procida Bucalossi"),
         (16, "Jos_ Soro%")]


def main():
    with open(CLASS, encoding="utf-8-sig", newline="") as f:
        names = [r["composer_name"] for r in csv.DictReader(f)]
    assert len(names) == 130 and len(set(names)) == 130
    m, _ = load_reviewed_map("manual_checked")
    m = m.set_index("source_key")
    conn = psycopg2.connect(**DB_CONFIG)
    conn.set_session(readonly=True)
    out = {"purpose": "Purpose A. Table 7 sourcing round, 2026-11-30. Read-only queries of the local MusicBrainz mirror "
                      "(snapshot of 2026-11-04 00:22 UTC, see CLAUDE.md section 6).",
           "queried_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "queries": {"artist": Q_ARTIST, "area_chain": Q_AREA_CHAIN, "urls": Q_URLS, "aliases": Q_ALIASES, "by_name": Q_BY_NAME},
           "match_table": "out/stage1_composer/composer_map_manual_checked_r3.csv with validation/stage1_r3_review.csv applied "
                          "(stage1_r3_review.load_reviewed_map('manual_checked'))",
           "composers": []}
    try:
        cur = conn.cursor()
        for i, name in enumerate(names, 2):
            row = m.loc[name]
            gid = row["mb_gid"]
            rec = {"row": i, "composer_name": name, "imslp_key": row["source_split_key"], "mb_gid": gid,
                   "usable_for_corpus": row["usable_for_corpus"], "method": row["method"]}
            cur.execute(Q_ARTIST, (gid,))
            a = cur.fetchone()
            assert a, name
            cols = [d[0] for d in cur.description]
            art = dict(zip(cols, a))
            for k in ("area", "begin_area", "end_area"):
                aid = art.pop(k)
                if aid is None:
                    art[k] = None
                    continue
                cur.execute(Q_AREA_CHAIN, (aid,))
                art[k] = [{"depth": d, "name": n, "type": t, "ended": e} for d, n, t, e in cur.fetchall()]
            cur.execute(Q_URLS, (gid,))
            art["urls"] = [{"link_type": lt, "url": u} for lt, u in cur.fetchall()]
            cur.execute(Q_ALIASES, (gid,))
            art["aliases"] = [{"name": n, "sort_name": sn, "type": t, "locale": lc, "primary_for_locale": p}
                              for n, sn, t, lc, p in cur.fetchall()]
            rec["artist"] = art
            out["composers"].append(rec)
        out["named_people"] = []
        for row, pat in NAMED:
            cur.execute(Q_BY_NAME, (pat,))
            cols = [d[0] for d in cur.description]
            out["named_people"].append({"row": row, "name_pattern": pat, "results": [dict(zip(cols, r)) for r in cur.fetchall()]})
    finally:
        conn.close()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    print("wrote", OUT, len(out["composers"]))


if __name__ == "__main__":
    main()
