"""Step 3 of the RDA round (2026-11-30): keyword searches of the LC Name Authority File (id.loc.gov suggest2 API) for the
borderline (B) works, one search under the person who made the piano version and one under the original composer.
Saves every response; prints the hits. Run from the project root."""
import json
import sys
from urllib.parse import quote

sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
from fetch import fetch

Q = [  # (work id, query)
    ("W01", "Rachmaninoff Scherzo Mendelssohn"), ("W01", "Mendelssohn-Bartholdy Sommernachtstraum Scherzo arranged"),
    ("W02", "Liszt Danse macabre"), ("W02", "Saint-Saëns Danse macabre arranged"),
    ("W03", "Horowitz, Vladimir, 1903-1989 Liszt"), ("W03", "Liszt Ungarische Rhapsodien arranged"),
    ("W04", "Liszt Forelle"), ("W04", "Schubert Forelle arranged"),
    ("W05", "Liszt Schwanengesang"), ("W05", "Schubert Schwanengesang arranged"),
    ("W06", "Godowsky Moments musicaux"), ("W06", "Schubert Moments musicaux arranged"),
    ("W07", "Godowsky Tango"), ("W07", "Albéniz España arranged"),
    ("W08", "Busoni Wachet auf"), ("W08", "Bach Wachet auf ruft uns die Stimme arranged"),
    ("W09", "Busoni Chaconne"), ("W09", "Bach Partitas violin BWV 1004 Chaconne arranged"),
    ("W10", "Busoni Toccata"), ("W10", "Bach Toccata und Fuge BWV 565 arranged"),
    ("W11", "Liszt Präludien und Fugen Bach"), ("W11", "Bach Präludien und Fugen organ BWV 543 arranged"),
    ("W12", "Hess, Myra Jesu"), ("W12", "Bach Herz und Mund und Tat und Leben arranged"),
    ("W13", "Liszt Grandes études de Paganini"), ("W13", "Paganini Capricci violin arranged"),
    ("W14", "Gryaznov Polka"), ("W14", "Rachmaninoff Polka italienne arranged"),
    ("W15", "Volodos Liszt"), ("W15", "Liszt Ungarische Rhapsodien Nr. 13 arranged"),
    ("W16", "Liszt Soirées de Vienne"), ("W16", "Schubert Soirées de Vienne"),
    ("W17", "Rachmaninoff Polka de W.R."), ("W17", "Behr, Franz Polka arranged"),
]
out = {}
for wid, q in Q:
    u = "https://id.loc.gov/authorities/names/suggest2?q=" + quote(q) + "&searchtype=keyword&count=50"
    s, b, p = fetch(u, f"lc_suggest2_{wid}_{q}", "json", f"LC NAF suggest2 keyword search for {wid}: {q}")
    hits = []
    if s == 200:
        try:
            hits = [(h.get("uri"), h.get("aLabel")) for h in json.loads(b).get("hits", [])]
        except ValueError:
            hits = [("unreadable", "")]
    out.setdefault(wid, []).append((q, s, str(p), hits))
    print("==", wid, q, s, len(hits))
    for h in hits[:25]:
        print("    ", h[0], "|", h[1])
