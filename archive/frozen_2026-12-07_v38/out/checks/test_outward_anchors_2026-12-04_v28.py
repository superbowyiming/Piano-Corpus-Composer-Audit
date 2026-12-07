"""Test of the v28 anchors in check_outward_numbers.py (Purpose A, 2026-12-04): copy the six text files to a temporary folder,
change one randomly chosen anchored number at a time (seed given on the command line, default 28), and check that the check reports it.
The project files are not changed; the temporary folder is deleted. Usage: python out/checks/test_outward_anchors_2026-12-04_v28.py [SEED]"""
import csv
import importlib.util
import random
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("con", ROOT / "out/checks/check_outward_numbers.py")
con = importlib.util.module_from_spec(spec)
spec.loader.exec_module(con)
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 28
anchors = list(csv.DictReader(open(ROOT / con.ANCHORS, encoding="utf-8", newline="")))
picked = random.Random(seed).sample(anchors, 3)
failed = 0
for a in picked:
    with tempfile.TemporaryDirectory() as tmp:
        for name in con.FILES:
            (Path(tmp) / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, Path(tmp) / name)
        p = Path(tmp) / a["file"]
        text = p.read_text(encoding="utf-8-sig")
        spans = con.history(text, a["file"])
        ms = [m for m in re.finditer(a["before"] + con.DOCNUM, text) if not any(x <= m.start() < y for x, y in spans)]
        m = ms[int(a["occurrence"])]
        old = m.group(1)
        last = max(i for i, ch in enumerate(old) if ch.isdigit())
        new = old[:last] + str((int(old[last]) + 1) % 10) + old[last + 1:]
        p.write_text(text[:m.start(1)] + new + text[m.end(1):], encoding="utf-8")
        errors, _ = con.run(tmp, ROOT)
        hit = [e for e in errors if f"'{new}'" in e]
        ln = text.count("\n", 0, m.start(1)) + 1
        print(f"{a['file']} line {ln}: {old} -> {new} ({a['kind']}); errors {len(errors)}; reported: {'yes' if hit else 'NO'}")
        for e in hit:
            print("   ", e[:200])
        failed += not hit or len(errors) != 1
print("all three reported, no other error" if not failed else "TEST FAILED")
sys.exit(1 if failed else 0)
