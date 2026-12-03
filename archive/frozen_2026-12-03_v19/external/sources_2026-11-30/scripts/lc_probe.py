"""Step 3 probe (2026-11-30): one test query against the id.loc.gov Name Authority File suggest2 API."""
import json, sys
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
from fetch import fetch
from urllib.parse import quote
q = "Liszt, Franz, 1811-1886. Grandes études de Paganini"
u = "https://id.loc.gov/authorities/names/suggest2?q=" + quote(q) + "&searchtype=keyword&count=20"
s, b, p = fetch(u, "lc_suggest2_probe_Liszt_Grandes_etudes_de_Paganini", "json", "LC NAF suggest2 keyword search (probe)")
print(s, p)
d = json.loads(b)
for h in d.get("hits", [])[:20]:
    print(h.get("uri"), "|", h.get("aLabel"), "|", h.get("vLabel", "")[:60] if isinstance(h.get("vLabel"), str) else h.get("vLabel"))
