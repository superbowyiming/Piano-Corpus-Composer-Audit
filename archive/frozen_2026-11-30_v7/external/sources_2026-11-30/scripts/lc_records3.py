"""Data-change round of 2026-11-30, step 1: archive the LC records for W19 (Rigoletto), W20 (Soirée de Vienne) and check W18 (Liebesfreud)."""
import sys, glob
sys.path.insert(0, "external/sources_2026-11-30/scripts")
sys.stdout.reconfigure(encoding="utf-8")
import xml.etree.ElementTree as ET
from fetch import fetch
NS = "{http://www.loc.gov/MARC21/slim}"
for wid, i in [("W19", "n81066640"), ("W19", "n95114112"), ("W20", "no2008104794"), ("W20", "n82117812")]:
    s, b, p = fetch(f"https://id.loc.gov/authorities/names/{i}.marcxml.xml", f"lc_record_{wid}_{i}", "xml", f"LC name authority record {i} (MARC XML) for {wid}")
    print("==", wid, i, s, p.name)
    for df in ET.fromstring(b).iter(NS + "datafield"):
        if df.get("tag")[0] in "1456" and df.get("tag") != "040":
            print("  ", df.get("tag"), " ".join(f"${x.get('code')} {x.text}" for x in df.findall(NS + "subfield"))[:300])
f = glob.glob("external/sources_2026-11-30/pages/*_lc_record_W18_no96051797.xml")[0]
print("== W18 no96051797 (already archived)", f)
for df in ET.parse(f).getroot().iter(NS + "datafield"):
    if df.get("tag")[0] in "1456" and df.get("tag") != "040":
        print("  ", df.get("tag"), " ".join(f"${x.get('code')} {x.text}" for x in df.findall(NS + "subfield"))[:300])
