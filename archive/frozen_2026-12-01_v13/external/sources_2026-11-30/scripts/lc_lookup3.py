"""Step 3, third set (2026-11-30): Liebesfreud (Kreisler / Rachmaninoff), put in B because its only marker is 'after'."""
import json, sys
from urllib.parse import quote
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
from fetch import fetch
for wid, q in [("W18", "Rachmaninoff Liebesfreud"), ("W18", "Kreisler Liebesfreud arranged"), ("W18", "Kreisler Alt-Wiener Tanzweisen")]:
    u = "https://id.loc.gov/authorities/names/suggest2?q=" + quote(q) + "&searchtype=keyword&count=50"
    s, b, p = fetch(u, f"lc_suggest2_{wid}_{q}", "json", f"LC NAF suggest2 keyword search for {wid}: {q}")
    hits = [(h.get("uri"), h.get("aLabel")) for h in json.loads(b).get("hits", [])] if s == 200 else []
    print("==", wid, q, s, len(hits))
    for h in hits[:30]:
        print("    ", h[0], "|", h[1])
