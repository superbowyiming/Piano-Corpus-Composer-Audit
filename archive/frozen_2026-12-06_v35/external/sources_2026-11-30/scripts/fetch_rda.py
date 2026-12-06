"""Step 1 of the RDA round (2026-11-30): archive the RDA rule texts. Run from the project root."""
import sys
sys.path.insert(0, "external/sources_2026-11-30/scripts")
from fetch import fetch

URLS = [
    ("https://web.library.yale.edu/printpdf/book/export/html/3437", "yale_rda_6.28.1.5_adaptations", "html", "RDA 6.28.1.5 adaptations (Yale print view)"),
    ("https://web.library.yale.edu/print/book/export/html/3440", "yale_rda_6.28.3.2_arrangements", "html", "RDA 6.28.3.2 arrangements (Yale print view)"),
    ("https://web.library.yale.edu/printpdf/book/export/html/3426", "yale_rda_composer_relationship", "html", "relationship designator composer (Yale print view)"),
    ("https://www.rdatoolkit.org/archivedsite/docs/6JSC-MusicWG-4-rev-Sec-final.pdf", "jsc_6JSC-MusicWG-4-rev-Sec-final", "pdf", "6JSC/MusicWG/4/rev/Sec final"),
    ("https://www.rdatoolkit.org/archivedsite/docs/6JSC-ALA-14-LC-response.pdf", "jsc_6JSC-ALA-14-LC-response", "pdf", "6JSC/ALA/14 LC response"),
]
for u, n, e, note in URLS:
    s, b, p = fetch(u, n, e, note)
    print(s, len(b), p)
