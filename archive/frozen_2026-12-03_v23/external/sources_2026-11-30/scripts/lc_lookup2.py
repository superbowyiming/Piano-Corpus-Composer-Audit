"""Step 3, second set of searches (2026-11-30): refined keyword searches for B works without a usable hit in lc_lookup.py."""
import json, sys
from urllib.parse import quote
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
from fetch import fetch
Q = [("W02", "Saint-Saëns Danse macabre"), ("W02", "Saint-Saëns, Camille, 1835-1921. Danse macabre"),
     ("W03", "Liszt Rhapsodies hongroises No 15"), ("W03", "Liszt Rhapsodies hongroises No 2"),
     ("W15", "Liszt Rhapsodies hongroises No 13"),
     ("W04", "Schubert Forelle"), ("W04", "Schubert, Franz, 1797-1828. Forelle"),
     ("W09", "Bach Chaconne arranged"), ("W09", "Bach Partitas violin arranged"),
     ("W10", "Bach Toccatas and fugues organ arranged"), ("W10", "Busoni Bach Toccata"),
     ("W11", "Bach Preludes and fugues organ arranged"), ("W11", "Liszt Bach Preludes and fugues"),
     ("W14", "Rachmaninoff Polka italienne"), ("W14", "Rachmaninoff, Sergei, 1873-1943. Polka italienne")]
for wid, q in Q:
    u = "https://id.loc.gov/authorities/names/suggest2?q=" + quote(q) + "&searchtype=keyword&count=50"
    s, b, p = fetch(u, f"lc_suggest2_{wid}_{q}", "json", f"LC NAF suggest2 keyword search for {wid}: {q}")
    hits = [(h.get("uri"), h.get("aLabel")) for h in json.loads(b).get("hits", [])] if s == 200 else []
    print("==", wid, q, s, len(hits))
    for h in hits[:30]:
        print("    ", h[0], "|", h[1])
