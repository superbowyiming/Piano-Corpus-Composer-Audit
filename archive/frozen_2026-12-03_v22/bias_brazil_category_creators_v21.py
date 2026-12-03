"""Who created the IMSLP category pages of the 882 composers of the IMSLP piano list (For piano category) with Brazilian people
(Purpose A, round v21, part E; complements bias_brazil_category_creators.py of round v20, which covers the 1,095 of the
GiantMIDI-Piano candidate list (re-created 2026)). A new, read-only count; not part of results/ or release/.

Reads the answers saved in round v20 (external/sources_2026-12-03_brazil_creators/, not changed) and, for the keys that are not among
the 1,095, the answers of step fetch. No database.

Usage (from the project root):
  python bias_brazil_category_creators_v21.py fetch   asks imslp.org (API, at most one request per second) for the missing keys; saves
      external/sources_2026-12-03_brazil_creators_v21/responses.jsonl and manifest.csv; a key already there is not asked again; stops for
      good at a 403, 429 or an answer that is not JSON
  python bias_brazil_category_creators_v21.py         writes out/bias_chapter/brazil_category_creators_2026-12-03_v21.md (no network);
      refuses to write over an existing file other than that one
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import bias_brazil_category_creators as v20
import bias_imslp_nationality_full as full
import bias_imslp_nationality_probe as nprobe
from bias_wikidata_probe import normalize_p839
from half_up import percent
from stage1_r3_review import load_reviewed_map

OLD_RAW, OLD_MANIFEST = v20.RAW, v20.MANIFEST
NEW_DIR = v20.BASE / "external" / "sources_2026-12-03_brazil_creators_v21"
REPORT = v20.BASE / "out" / "bias_chapter" / "brazil_category_creators_2026-12-03_v21.md"
V20_REPORT = v20.REPORT
N_PIANO, N_GIANT = 882, v20.N_EXPECTED
CREATOR, DAY = v20.CREATOR, v20.DAY


def piano_keys() -> list[str]:
    if hashlib.sha256(nprobe.RESPONSES.read_bytes()).hexdigest()[:8] != v20.PROBE_SHA:
        v20.stop("saved IMSLP categories changed")
    mem, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    br = {normalize_p839(t) for c, ms in mem.items() if full.short_cat(c) == v20.BRAZIL for t, m in ms.items() if m.get("ns") == 14}
    m = load_reviewed_map("imslp")[0]
    out = sorted(k for k in m.loc[m["method"] != "excluded_non_person", "source_key"] if k in br)
    if len(out) != N_PIANO:
        v20.stop(f"{len(out)} composers with {v20.BRAZIL}, expected {N_PIANO}")
    return out


def records(raw: Path, manifest: Path) -> dict:
    if not raw.exists():
        return {}
    v20.MANIFEST = manifest
    man = v20.manifest()
    recs = [json.loads(x) for x in raw.read_text(encoding="utf-8").splitlines()]
    if len(recs) != len(man) or any(r["url"] != m["url"] or (r["body"] and hashlib.sha256(r["body"].encode("utf-8")).hexdigest() != m["sha256"]) for r, m in zip(recs, man)):
        v20.stop(f"responses and manifest differ: {raw}")
    return {r["key"]: r for r in recs}


def fetch(missing: list[str]) -> None:
    v20.DIR, v20.RAW, v20.MANIFEST = NEW_DIR, NEW_DIR / "responses.jsonl", NEW_DIR / "manifest.csv"
    v20.keys = lambda: missing
    v20.fetch()


def first_of(ks: list[str], rec: dict) -> tuple[dict, Counter]:
    first, why = {}, Counter()
    for k in ks:
        r = rec.get(k)
        if r is None:
            why["not asked"] += 1
            continue
        if r["http_status"] != 200:
            why[f"HTTP {r['http_status'] or 'no answer'}"] += 1
            continue
        pages = json.loads(r["body"]).get("query", {}).get("pages", {})
        pg = next(iter(pages.values())) if len(pages) == 1 else {}
        if "missing" in pg:
            why["page missing"] += 1
        elif not pg.get("revisions") or "user" not in pg["revisions"][0]:
            why["no user in the answer"] += 1
        else:
            first[k] = (pg["revisions"][0]["user"], pg["revisions"][0]["timestamp"])
    return first, why


def counts(first: dict) -> dict:
    users = Counter(u for u, _ in first.values())
    when = {"before": [], "on": [], "after": []}
    for u, t in first.values():
        when["before" if t[:10] < DAY else "on" if t[:10] == DAY else "after"].append(u)
    return {"n": len(first), "users": users, "top": sorted(users.items(), key=lambda t: (-t[1], t[0])),
            "when": {k: (len(v), sum(u == CREATOR for u in v)) for k, v in when.items()}}


def analyse(out: Path) -> None:
    piano, giant = piano_keys(), v20.keys()
    old, new = records(OLD_RAW, OLD_MANIFEST), records(NEW_DIR / "responses.jsonl", NEW_DIR / "manifest.csv")
    rec = {**old, **new}
    missing = sorted(set(piano) - set(giant))
    if set(old) != set(giant) or set(old) & set(new) or set(new) - set(missing):
        v20.stop("the saved answers do not belong to the keys")
    fp, wp = first_of(piano, rec)
    fg, wg = first_of(giant, rec)
    cp, cg = counts(fp), counts(fg)
    if (cg["n"], cg["users"][CREATOR]) != (1095, 860):
        v20.stop(f"the numbers of round v20 are not found again: {cg['n']}, {cg['users'][CREATOR]}")
    nf, _ = first_of(missing, rec)
    cn = counts(nf)
    new_times = sorted(r["fetched_at"] for r in new.values())
    L = ["# Who created the IMSLP category pages of composers with Brazilian people: the IMSLP piano list (2026-12-03, round v21)", "",
         "Purpose A. A new, read-only count; it is not part of results/ or release/ and changes no existing table. Written by `bias_brazil_category_creators_v21.py`; it adds to `brazil_category_creators_2026-12-03.md` (round v20), which is not changed.", "",
         "**Two lists, not the same one:**", "",
         f"- **IMSLP piano list (For piano category):** this project's crawl of the IMSLP category For piano; {len(piano):,} of its composers have the IMSLP nationality category Brazilian people (categories crawled on 2026-11-21). **This report counts these {len(piano):,}.**",
         f"- **GiantMIDI-Piano candidate list (re-created 2026):** this project's rerun of the candidate list of GiantMIDI-Piano, which covers works for all instruments; {len(giant):,} of its composers have Brazilian people. These are the pages counted in round v20.", "",
         f"- Overlap: {len(set(piano) & set(giant)):,} of the {len(piano):,} are among the {len(giant):,} (keys compared letter for letter); {len(missing):,} are not.",
         f"- Data: first revision (user and time, UTC) of the page \"Category:<key>\". The answers for {len(set(piano) & set(giant)):,} pages were saved in round v20 (`external/sources_2026-12-03_brazil_creators/`); for the other {len(missing)} they were asked from imslp.org in this round"
         + (f" ({len(new)} requests, {new_times[0]} to {new_times[-1]}, HTTP status " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["http_status"] for r in new.values()).items())) + "; `external/sources_2026-12-03_brazil_creators_v21/`)." if new else " (not asked)."),
         f"- First revision found: {cp['n']:,}; not found: {len(piano) - cp['n']:,}" + (" (" + ", ".join(f"{k} {v}" for k, v in sorted(wp.items())) + ")" if wp else "") + ". Percentages are of the pages with a first revision, rounded half up.",
         "- **Limitation:** the user who created a category page is not necessarily the user who uploaded all the works of that composer. Further limitations are at the end.", "",
         "## 1. Creators", "", f"{len(cp['users']):,} different users. The ten with the most pages:", "", "| Rank | User | Pages | Percent |", "|---|---|---|---|"]
    L += [f"| {i} | {u} | {c:,} | {percent(c, cp['n'])}% |" for i, (u, c) in enumerate(cp["top"][:10], 1)]
    rest = cp["top"][10:]
    L += [f"| | all other users ({len(rest)}) | {sum(c for _, c in rest):,} | {percent(sum(c for _, c in rest), cp['n'])}% |", "",
          f"{CREATOR}: {cp['users'][CREATOR]:,} of {cp['n']:,} pages ({percent(cp['users'][CREATOR], cp['n'])}%).", "",
          f"Pages with the same count as rank 10: {sum(c == cp['top'][9][1] for _, c in cp['top'])} users have {cp['top'][9][1]} page(s); among equal counts the users are listed by name.", "",
          f"## 2. Before and after {DAY} (date of the first revision, UTC)", "", f"| | Pages | Percent | Of these by {CREATOR} |", "|---|---|---|---|"]
    L += [f"| {k} {DAY} | {a:,} | {percent(a, cp['n'])}% | {b:,} |" for k, (a, b) in cp["when"].items()]
    L += ["", "## 3. The two lists side by side", "", "| | IMSLP piano list (For piano category) | GiantMIDI-Piano candidate list (re-created 2026) |", "|---|---|---|",
          f"| Composers with Brazilian people | {len(piano):,} | {len(giant):,} |",
          f"| Users who created the pages | {len(cp['users']):,} | {len(cg['users']):,} |",
          f"| Pages by {CREATOR} | {cp['users'][CREATOR]:,} ({percent(cp['users'][CREATOR], cp['n'])}%) | {cg['users'][CREATOR]:,} ({percent(cg['users'][CREATOR], cg['n'])}%) |"]
    L += [f"| {k} {DAY} (of these by {CREATOR}) | {cp['when'][k][0]:,} ({cp['when'][k][1]:,}) | {cg['when'][k][0]:,} ({cg['when'][k][1]:,}) |" for k in cp["when"]]
    L += ["", f"## 4. The {len(missing)} composers of the IMSLP piano list that are not among the {len(giant):,}", "",
          f"First revision found: {cn['n']}; by {CREATOR}: {cn['users'][CREATOR]}; before {DAY} {cn['when']['before'][0]}, on that day {cn['when']['on'][0]}, after it {cn['when']['after'][0]}.", "",
          "| Key | Creator | First revision |", "|---|---|---|"]
    L += [f"| {k} | {nf[k][0] if k in nf else 'not found'} | {nf[k][1] if k in nf else ''} |" for k in missing]
    L += ["", "## Limitations", "",
          "- The user who created a category page is not necessarily the user who uploaded the composer's works; a page may have been created by one user and the works added by others.",
          "- The first revision is the first one under the present page name that IMSLP still shows: history normally moves with a renamed page, and a page deleted and made again shows the second creation. Not checked page by page.",
          "- A user name is an account on IMSLP. It was not identified with any person, and one person can have several accounts.",
          "- The composers are those whose category page had Brazilian people on 2026-11-21; keys are compared letter for letter.", ""]
    text = "\n".join(L)
    if "\u2014" in text:
        v20.stop("em dash in the report")
    out.write_text(text, encoding="utf-8", newline="\n")
    print(len(piano), len(missing), cp["n"], cp["users"][CREATOR], cp["when"], dict(wp), cp["top"][:12])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["fetch"])
    ap.add_argument("--out", type=Path, default=REPORT)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "fetch":
        fetch(sorted(set(piano_keys()) - set(v20.keys())))
    else:
        if a.out.resolve() == V20_REPORT.resolve() or (a.out.resolve() != REPORT.resolve() and a.out.exists()):
            v20.stop("not writing over an existing report")
        analyse(a.out)
