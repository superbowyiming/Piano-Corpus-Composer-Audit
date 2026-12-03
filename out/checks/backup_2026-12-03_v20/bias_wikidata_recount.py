"""Read-only recount for step G (2026-11-21): the probe's step-D four classes and the birth check's step-C tables on the
new usable. Same logic as bias_wikidata_probe.py and bias_wikidata_birthcheck.py (their helpers imported, the counting
copied line for line from their main()); no network; writes nothing.
Moved into the project from the scratchpad (recount_wikidata_r6.py) on 2026-11-21; only the sys.path line changed."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from bias_nationality_comparison_r3 import NEW_MASTER, frame_from, read
from bias_wikidata_probe import RAW_DIR, normalize_p839, qid
from bias_wikidata_birthcheck import BINS, bin_of, wd_year
from stage1_r3_review import load_reviewed_map

data = json.loads((RAW_DIR / "main.json").read_text(encoding="utf-8"))
item_p839, item_cit, item_birth = defaultdict(set), defaultdict(set), defaultdict(set)
for b in data["results"]["bindings"]:
    it = qid(b["item"]["value"])
    item_p839[it].add(b["imslp"]["value"])
    if "cit" in b:
        c = b["cit"]
        item_cit[it].add(qid(c["value"]) if c["type"] == "uri" and "/entity/" in c["value"] else "unknown value")
    if "dob" in b and b["dob"]["type"] == "literal":
        y = wd_year(b["dob"]["value"])
        if y is not None:
            item_birth[it].add(y)
assert len(data["results"]["bindings"]) == 21200 and len(item_p839) == 17794
key_items = defaultdict(set)
for it, vals in item_p839.items():
    for v in vals:
        key_items[normalize_p839(v)].add(it)

master = read(NEW_MASTER).set_index("mb_gid")
out = {}
for s, src in (("IMSLP", "imslp"), ("repro", "giantmidi")):
    f = frame_from(load_reviewed_map(src)[0], master)
    f["mb_nat"] = f["usable"] & (f["nat"] != "")
    f["wd_cit"] = f["source_key"].map(lambda k: any(item_cit[it] for it in key_items.get(k, ())))
    def four(w):
        w = pd.Series(1, index=f.index) if w is None else f[w]
        return [int(w[f["mb_nat"] & f["wd_cit"]].sum()), int(w[f["mb_nat"] & ~f["wd_cit"]].sum()),
                int(w[~f["mb_nat"] & f["wd_cit"]].sum()), int(w[~f["mb_nat"] & ~f["wd_cit"]].sum())]
    print(s, "den", len(f), "usable", int(f["usable"].sum()), "mb_nat", int(f["mb_nat"].sum()), "four keys", four(None),
          "four rows", four("n") if s == "IMSLP" else "", "either", int((f["mb_nat"] | f["wd_cit"]).sum()))
    # birth check C
    u = f[f["usable"]].copy()
    u["mb_birth"] = [master.at[g, "mb_birth_year"] for g in u["mb_gid"]]
    cnt, by_m = Counter(), defaultdict(Counter)
    extra = rest = multi = 0
    for _, r in u.iterrows():
        wb = sorted({y for it in key_items.get(r["source_key"], ()) for y in item_birth[it]})
        if not wb:
            rest += 1; continue
        if not r["mb_birth"]:
            extra += 1; continue
        mb = int(r["mb_birth"])
        best = min(wb, key=lambda y: (abs(y - mb), y))
        multi += len(wb) > 1
        bn = bin_of(abs(best - mb)); cnt[bn] += 1; by_m[r["method"]][bn] += 1
    assert sum(cnt.values()) + extra + rest == len(u)
    print(s, "usable", len(u), "comparable", sum(cnt.values()), {b: cnt[b] for b in BINS}, "extra", extra, "rest", rest, "multi", multi)
    for m, c in sorted(by_m.items(), key=lambda kv: -sum(kv[1].values())):
        print("   ", m, sum(c.values()), [c[b] for b in BINS])
