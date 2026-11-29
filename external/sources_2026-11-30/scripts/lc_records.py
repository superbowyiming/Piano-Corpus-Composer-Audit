"""Step 3 (2026-11-30): archive the LC name authority records used for the B works (MARC XML) and print the 1XX heading."""
import sys, re
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
import xml.etree.ElementTree as ET
from fetch import fetch
IDS = [("W01", "n2024032511"), ("W02", "n81133655"), ("W03", "no99044093"), ("W03", "n99833979"), ("W04", "n88615511"),
       ("W05", "no00092285"), ("W06", "n2024026959"), ("W07", "no97065357"), ("W08", "no2004110491"), ("W09", "nr97035204"),
       ("W10", "n85077515"), ("W11", "n2003080565"), ("W12", "n2020066565"), ("W13", "n81133547"), ("W13", "n2016028211"),
       ("W13", "no97072996"), ("W13", "n84149852"), ("W13", "no97076280"), ("W13", "no96056209"), ("W13", "no97072997"),
       ("W14", "n97101581"), ("W15", "no98005636"), ("W16", "no2003057852"), ("W17", "n83013700")]
NS = {"m": "http://www.loc.gov/MARC21/slim"}
for wid, i in IDS:
    u = f"https://id.loc.gov/authorities/names/{i}.marcxml.xml"
    s, b, p = fetch(u, f"lc_record_{wid}_{i}", "xml", f"LC name authority record {i} (MARC XML) for {wid}")
    head = ""
    if s == 200:
        try:
            root = ET.fromstring(b)
            for df in root.iter("{http://www.loc.gov/MARC21/slim}datafield"):
                if df.get("tag", "").startswith("1"):
                    head = " ".join(f"${sf.get('code')} {sf.text}" for sf in df.findall("m:subfield", NS))
                    break
        except ET.ParseError as e:
            head = f"unreadable: {e}"
    print(wid, i, s, p.name, "|", head)
