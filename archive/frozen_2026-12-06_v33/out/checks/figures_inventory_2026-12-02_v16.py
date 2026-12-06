"""Inventory of the image files of the repository at commit fad4008 (round v16, part A1). Purpose A, read only except the report.

Lists every png, svg, pdf and jpg file tracked by git at fad4008 (git ls-tree), which script writes it, whether it is in release/,
where README.md, results/README.md, docs/METHODS.md, the supervisor summary, validation/en/README.md and release/ refer to it, and
the texts of make_results_figures.py at fad4008 that hold an old list name or use "solo" for one of the project's lists.
Writes out/checks/figures_inventory_2026-12-02_v16.md.
Usage (from the project root): python out/checks/figures_inventory_2026-12-02_v16.py
"""
import re
import subprocess
from collections import Counter
from pathlib import Path

C = "fad4008"
OUT = Path("out/checks/figures_inventory_2026-12-02_v16.md")
git = lambda *a: subprocess.run(["git", "-c", "core.quotepath=off", *a], capture_output=True, check=True).stdout.decode("utf-8")
files = git("ls-tree", "-r", "--name-only", C).splitlines()
img = [f for f in files if re.search(r"\.(png|svg|pdf|jpe?g)$", f, re.I)]
docs = ["README.md", "results/README.md", "results/figures/README.md", "docs/METHODS.md", "docs/supervisor_summary_2026-12-02.md",
        "validation/en/README.md", "make_release.py"] + [f for f in files if f.startswith("release/")]
text = {d: git("show", f"{C}:{d}").split("\n") for d in docs}
script = git("show", f"{C}:make_results_figures.py").split("\n")
OLD = ["IMSLP solo piano list", "GiantMIDI-Piano composer list", "GiantMIDI candidate list", "candidate list (2022)", "2026 re-run",
       "PBSCR 100-composer list", "100-composer list", "full metadata", "MAPS (MUS subset)"]


def who(f):
    if f.startswith("archive/"):
        return "archive copy (not written by a script that is run now)"
    if "/backup_" in f:
        return "backup copy"
    if f.startswith("results/figures/"):
        return "make_results_figures.py"
    return "fetched document (scripts/fetch.py of its folder)"


groups = Counter((re.sub(r"/[^/]*$", "", f), who(f)) for f in img)
L = ["# Inventory of image files (round v16, part A1, 2026-12-02)", "",
     f"Purpose A. Written by `out/checks/figures_inventory_2026-12-02_v16.py` from commit {C} (the state before this round).", "",
     "## 0. Start of the round (step 0)", "",
     "`git rev-parse HEAD`: fad4008a50d6444b2c67e45745000068e31fc7dc (fad4008, List names and sources of the lists (v15)). "
     "`git status --porcelain --untracked-files=all`: no output (clean). All 448 present files of archive/frozen_2026-12-02_v15/MANIFEST.csv have the "
     "SHA-256 given there.", "",
     f"## 1. All image files: {len(img)}", "",
     "No image file exists outside git. In release/: " + str(sum(f.startswith("release/") for f in img)) + ".", "",
     "| Folder | Files | Written by | In release/ |", "|---|---|---|---|"]
L += [f"| {d} | {n} | {w} | {'yes' if d.startswith('release') else 'no'} |" for (d, w), n in sorted(groups.items())]
L += ["", "`out/checks/nationality_by_source_2026-12-01.py` draws no figure: it writes one Markdown report.", "",
      "## 2. The figures of results/figures/", "",
      "References: lines that name the figure file. Besides these, lines that mention `results/figures/` or the script only are in section 4.", "",
      "| File | In release/ | Named in |", "|---|---|---|"]
for f in sorted((f for f in img if f.startswith("results/figures/")), key=lambda x: (int(re.search(r"fig(\d+)", x).group(1)), x)):
    stem = Path(f).stem
    refs = [f"{d}:{i}" for d, ls in text.items() for i, l in enumerate(ls, 1) if stem in l]
    L.append(f"| {f} | no | {', '.join(refs) or 'none'} |")
L += ["", "PDF files named in documents: " + (", ".join(sorted({f"{d}:{i} ({Path(f).name})" for f in img if f.endswith('.pdf') and f.startswith('external/')
      for d, ls in text.items() for i, l in enumerate(ls, 1) if Path(f).name in l})) or "none") + ".", "",
      "## 3. Texts of make_results_figures.py with an old list name or \"solo\"", "",
      "The names come from the constants and literals below; each is drawn in the figures given.", "", "| Line | Text | Drawn in |", "|---|---|---|"]
where = {30: "fig1, 2, 3, 4, 7, 10 (CORPORA)", 31: "fig1 to 7 (REF)", 32: "fig1, 2, 3, 4, 7 (REF_LABEL)", 250: "fig4", 256: "not drawn (a condition)",
         270: "not drawn", 271: "not drawn", 272: "not drawn", 307: "fig5", 330: "fig6", 348: "fig6", 405: "fig8", 407: "fig8", 409: "fig8",
         412: "not drawn (a comment)", 428: "fig9", 471: "fig10", 472: "fig10"}
for i, l in enumerate(script, 1):
    if any(o in l for o in OLD) or re.search("solo", l, re.I):
        L.append(f"| {i} | `{l.strip()[:150].replace('|', chr(92) + '|')}` | {where.get(i, '')} |")
L += ["", "Line 342 (fig6, axis label) writes the two lists as \"IMSLP / GiantMIDI\". File names of the figures hold no old list name. Figures with old names: all ten.", "",
      "results/figures/README.md (not changed in this round) has old names in lines: " +
      ", ".join(str(i) for i, l in enumerate(text["results/figures/README.md"], 1) if any(o in l for o in OLD)) + ".", "",
      "## 4. Lines that mention the figures folder, the script or figures in general", ""]
for d, ls in text.items():
    for i, l in enumerate(ls, 1):
        if re.search(r"results/figures|make_results_figures|\*\*Figures|[Ff]igures are", l) and d != "results/figures/README.md":
            m = re.search(r".{0,60}(results/figures|make_results_figures|[Ff]igures are).{0,60}", l)
            L.append(f"- {d}:{i}: {m.group(0) if m else l[:120]}")
OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
print(len(img), "images; written", OUT)
