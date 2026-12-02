"""Local MusicBrainz area hierarchy for place names in the reasons of table 7 (Purpose A, 2026-11-30).

For each place name as written in a saved page, find the MusicBrainz areas whose name or alias equals it (case-insensitive),
and follow the relationship "part of" (area to area; entity0 is the larger area) up to the top, keeping the type of every
area. This is data about the place, not about a composer. Read only (SELECT); the connection settings are imported from
stage1_composer_alignment.DB_CONFIG and are not written anywhere. Output: external/sources_2026-11-30_table7c/mb_area_queries.json.

Usage (from the project root): python external/sources_2026-11-30_table7c/scripts/mb_area_query.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import psycopg2  # noqa: E402

from stage1_composer_alignment import DB_CONFIG  # noqa: E402

OUT = Path("external/sources_2026-11-30_table7c/mb_area_queries.json")
NAMES = ["Krásná Lípa", "Schönlinde", "Brno", "Brünn", "Graz", "Litomyšl", "Skuteč", "Brugge", "Bruges", "Głubczyce", "Leobschütz",
         "Kaliningrad", "Königsberg", "Leipzig", "Stuttgart", "Rīga", "Riga", "Witzhelden", "Soposzyn", "Soposhyn", "Zhovkva",
         "Bydgoszcz", "Bromberg", "Kyïv", "Kyiv", "Kiev", "Saratov", "Sankt-Peterburg", "Saint Petersburg", "Leningrad", "Moscow",
         "Peredelkino", "Kurgan", "Hlukhiv", "Glukhov", "Warsaw", "Omsk", "Novocherkassk", "Balta",
         "Киев", "Саратов", "Ленинград", "Курган", "Москва", "Новочеркасск", "Riia"]

Q_FIND = """SELECT DISTINCT a.id, a.gid::text, a.name, t.name AS type, a.ended
FROM musicbrainz.area a LEFT JOIN musicbrainz.area_type t ON t.id = a.type
LEFT JOIN musicbrainz.area_alias al ON al.area = a.id
WHERE lower(a.name) = lower(%s) OR lower(al.name) = lower(%s)
ORDER BY a.id"""

Q_CHAIN = """WITH RECURSIVE chain(id, depth) AS (
  SELECT %s::int, 0
  UNION ALL
  SELECT laa.entity0, chain.depth + 1
  FROM chain JOIN musicbrainz.l_area_area laa ON laa.entity1 = chain.id
  JOIN musicbrainz.link l ON l.id = laa.link JOIN musicbrainz.link_type lt ON lt.id = l.link_type
  WHERE lt.name = 'part of' AND chain.depth < 10
)
SELECT chain.depth, ar.gid::text, ar.name, aty.name AS type, ar.ended
FROM chain JOIN musicbrainz.area ar ON ar.id = chain.id LEFT JOIN musicbrainz.area_type aty ON aty.id = ar.type
ORDER BY chain.depth"""

Q_ALIAS = """SELECT al.name, al.locale, aat.name FROM musicbrainz.area_alias al
LEFT JOIN musicbrainz.area_alias_type aat ON aat.id = al.type WHERE al.area = %s AND lower(al.name) = lower(%s)"""


def main():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.set_session(readonly=True)
    out = {"purpose": "Purpose A. Table 7 sources, third round (2026-11-30): place names to countries through the MusicBrainz "
                      "area hierarchy of the local mirror (snapshot of 2026-11-04 00:22 UTC).",
           "queried_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "queries": {"find": Q_FIND, "chain": Q_CHAIN, "alias": Q_ALIAS}, "places": []}
    try:
        cur = conn.cursor()
        for name in NAMES:
            cur.execute(Q_FIND, (name, name))
            found = []
            for aid, gid, aname, atype, ended in cur.fetchall():
                cur.execute(Q_ALIAS, (aid, name))
                alias = [{"name": n, "locale": lc, "type": t} for n, lc, t in cur.fetchall()]
                cur.execute(Q_CHAIN, (aid,))
                chain = [{"depth": d, "gid": g, "name": n, "type": t, "ended": e} for d, g, n, t, e in cur.fetchall()]
                found.append({"gid": gid, "name": aname, "type": atype, "ended": ended, "matched_alias": alias, "chain": chain,
                              "country": next((c["name"] for c in chain if c["type"] == "Country"), None)})
            out["places"].append({"name_as_written": name, "areas": found})
    finally:
        conn.close()
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
