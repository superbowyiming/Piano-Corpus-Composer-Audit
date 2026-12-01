"""Data-change round of 2026-11-30, step 1: LC searches for the pieces that became B when the step 2 rule
(an A marker together with a visibly different medium of the original gives B) was applied in full."""
import json, sys
from urllib.parse import quote
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
from fetch import fetch
Q = [("W19", "Liszt Rigoletto"), ("W19", "Liszt Paraphrase de concert sur Rigoletto"), ("W19", "Verdi Rigoletto arranged"),
     ("W20", "Grünfeld Soirée de Vienne"), ("W20", "Grünfeld, Alfred, 1852-1924"), ("W20", "Strauss Fledermaus arranged"),
     ("W21", "Lange, Gustav, 1830-1889 Fantasien"), ("W21", "Lange Fantasien über beliebte Lieder"), ("W21", "Lange, Gustav, 1830-1889")]
for wid, q in Q:
    u = "https://id.loc.gov/authorities/names/suggest2?q=" + quote(q) + "&searchtype=keyword&count=50"
    s, b, p = fetch(u, f"lc_suggest2_{wid}_{q}", "json", f"LC NAF suggest2 keyword search for {wid}: {q}")
    hits = [(h.get("uri"), h.get("aLabel")) for h in json.loads(b).get("hits", [])] if s == 200 else []
    print("==", wid, q, s, len(hits))
    for h in hits[:40]:
        print("    ", h[0], "|", h[1])
