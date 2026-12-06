"""List every wording change of round v15 (A1 and A2): before and after, by file and line.

Purpose A, read only except the report. Compares the backups in out/checks/backup_2026-12-02_v15/ (made before the round) with
the current files and writes out/checks/wording_changes_2026-12-02_v15.md. Each changed line is cut into the changed
stretches (word level), each shown with a little context.

Usage (from the project root): python out/checks/wording_changes_2026-12-02_v15.py
"""
import difflib
import re
from pathlib import Path

BACKUP = Path("out/checks/backup_2026-12-02_v15")
OUT = Path("out/checks/wording_changes_2026-12-02_v15.md")
FILES = ["README.md", "results/README.md", "docs/METHODS.md", "docs/supervisor_summary_2026-12-02.md", "validation/en/README.md",
         "make_release.py", "validation/en/arrangement_rule_rda.md", "validation/en/maps_prefixes_sources.csv",
         "validation/en/review_reversals.csv"]


def backup_of(f: str) -> Path:
    p = BACKUP / f
    assert p.exists(), p
    return p


def stretches(a: str, b: str):
    ta, tb = re.findall(r"\S+|\s+", a), re.findall(r"\S+|\s+", b)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        pre = "".join(ta[max(0, i1 - 6):i1])
        post = "".join(ta[i2:i2 + 6])
        out.append((pre + "".join(ta[i1:i2]) + post, "".join(tb[max(0, j1 - 6):j1]) + "".join(tb[j1:j2]) + "".join(tb[j2:j2 + 6])))
    return out


def cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").strip()


L = ["# Wording changes of round v15 (2026-12-02)", "",
     "Purpose A. Written by `out/checks/wording_changes_2026-12-02_v15.py`. Before = the backup in "
     "`out/checks/backup_2026-12-02_v15/`, made before this round; after = the current file. Only text changed; no number, "
     "match, nationality or judgement. Line numbers are those of the current file. Changes of round v15 part B (sources) are "
     "listed too, because they were made in the same files.", ""]
total = 0
for f in FILES:
    a = backup_of(f).read_text(encoding="utf-8").split("\n")
    b = Path(f).read_text(encoding="utf-8").split("\n")
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    rows = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "replace" and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                for x, y in stretches(a[i1 + k], b[j1 + k]):
                    rows.append((j1 + k + 1, x, y))
        else:
            rows.append((j1 + 1, " / ".join(a[i1:i2]) or "(none)", " / ".join(b[j1:j2]) or "(removed)"))
    total += len(rows)
    L += [f"## {f} ({len(rows)} changes)", "", "| Line | Before | After |", "|---|---|---|"]
    L += [f"| {ln} | {cell(x)} | {cell(y)} |" for ln, x, y in rows]
    L.append("")
L.insert(5, f"Changes listed: {total}.")
L.insert(6, "")
OUT.write_text("\n".join(L), encoding="utf-8")
print("wrote", OUT, total)
