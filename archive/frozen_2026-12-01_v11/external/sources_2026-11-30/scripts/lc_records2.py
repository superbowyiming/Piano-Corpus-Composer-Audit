"""Step 3 (2026-11-30): archive the LC record found for Liebesfreud (W18)."""
import sys
sys.path.insert(0, "external/sources_2026-11-30/scripts")
from fetch import fetch
s, b, p = fetch("https://id.loc.gov/authorities/names/no96051797.marcxml.xml", "lc_record_W18_no96051797", "xml", "LC name authority record no96051797 (MARC XML) for W18")
print(s, p)
