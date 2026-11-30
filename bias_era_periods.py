"""Purpose A: IMSLP period categories for every composer of the merged-nationality table (2026-11-27).

Read only, no network. Writes only out/bias_chapter/era_periods_persons.csv (--out writes elsewhere for a test), which
make_results_tables.py reads for tables 13 and 14 (so that script needs no database).

For each row of out/bias_chapter/nationality_merged_persons.csv (frozen): the IMSLP key, found the same way as for the IMSLP
nationality categories in bias_nationality_merged.py and as source (b) of bias_era_sources.py:
  - IMSLP solo piano list, GiantMIDI candidate list (2026 re-run), PBSCR: the key itself, letter for letter;
  - GiantMIDI-Piano composer list: its split key "Surname, Given" if that is an IMSLP member, otherwise the single IMSLP
    category link of its MusicBrainz composer;
  - MAESTRO, SMD, MAPS: the single IMSLP category link of the MusicBrainz composer; since 2026-11-29, for the MAPS
    composers of br and bk with no IMSLP link in MusicBrainz (or no MusicBrainz entry), the IMSLP key from the archived
    IMSLP category page, as listed in bias_new_corpora.MAPS_PREFIX (same as bias_nationality_merged.py).
The MusicBrainz IMSLP links are read from the local database (read-only session, SELECT only, closed).
Check: the IMSLP nationality categories of that key equal the column "IMSLP 原标签" of the merged table for every row.
Then the IMSLP period categories of the key (saved crawl out/bias_chapter/imslp_period_probe/responses.json) and the
period groups: Renaissance or earlier (Ancient, Medieval, Renaissance), Baroque, Classical, Romantic, Early 20th century,
Modern. Composers of MAESTRO, SMD and MAPS without a period are printed and kept without a period.
"""
from __future__ import annotations

import argparse
import contextlib
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import psycopg2

with contextlib.redirect_stdout(io.StringIO()):
    import bias_imslp_nationality_full as full
    import bias_imslp_nationality_probe as nprobe
    import bias_new_corpora as nc
from bias_wikidata_probe import normalize_p839
from stage1_composer_alignment import DB_CONFIG
from stage1_r3_review import load_reviewed_map

BASE = Path(__file__).resolve().parent
OUT = BASE / "out" / "bias_chapter" / "era_periods_persons.csv"
PERSONS = BASE / "out" / "bias_chapter" / "nationality_merged_persons.csv"
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
# 2026-11-29 data change (MAESTRO Paganini / Liszt credited to Liszt; MAPS br and bk added): b06ba8c3 and acaf0568 before
SHA = {PERSONS: "3af7e094", full.RESPONSES: "73c5f137", nprobe.RESPONSES: "a3f498a6", MASTER: "1c9c6b27"}  # 2026-11-30 Wesly reversal (persons 5d208200, master 324742b5 before); 2026-11-30 (62bf6292 on 2026-11-29)
FROZEN_DIR = BASE / "archive" / "frozen_2026-11-27"
GROUP_OF = {"Ancient": "Renaissance or earlier", "Medieval": "Renaissance or earlier", "Renaissance": "Renaissance or earlier",
            "Baroque": "Baroque", "Classical": "Classical", "Romantic": "Romantic", "Early 20th century": "Early 20th century",
            "Modern": "Modern"}
PERIOD_GROUPS = ["Renaissance or earlier", "Baroque", "Classical", "Romantic", "Early 20th century", "Modern"]
KEY_LISTS = {"IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "PBSCR 元数据全集"}
LINK_LISTS = {"MAESTRO", "SMD", "MAPS（MUS 子集）"}
MANUAL = "GiantMIDI 作者作曲家表"


def stop(msg: str) -> None:
    raise SystemExit("STOP: " + msg)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def sha8(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def period_name(cat: str) -> str:
    """'Category:People from the Early 20th century era' -> 'Early 20th century'."""
    s = full.short_cat(cat)
    check(s.startswith("People from the ") and s.endswith(" era"), f"unexpected period category {cat!r}")
    return s[len("People from the "):-len(" era")]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    for p, v in SHA.items():
        check(sha8(p) == v, f"{p.relative_to(BASE)} has fingerprint {sha8(p)}, expected {v}")
    frozen_before = {p.name: sha8(p) for p in FROZEN_DIR.iterdir()}
    check(len(frozen_before) == 23, "frozen set is not 23 files")

    with open(PERSONS, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    nmembers, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    key_nat: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_nat[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmembers[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    pmembers, _, _ = nprobe.parse(json.loads(full.RESPONSES.read_text(encoding="utf-8")))
    periods = full.match_periods([t for t, m in pmembers[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(len(periods) == 8, "period categories are not 8")
    check({period_name(c) for c in periods} == set(GROUP_OF), "period names differ from the expected 8")
    key_per: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmembers[c].items():
            if m.get("ns") == 14:
                key_per[normalize_p839(t)].add(period_name(c))
    universe = set(key_nat) | key_uncl | set(key_per)

    need = sorted({r["mb_gid"] for r in rows if r["名单"] in LINK_LISTS | {MANUAL} and r["mb_gid"]})
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, "link_type IMSLP (artist to url) is not unique")
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link JOIN musicbrainz.url u ON u.id = l.entity1
                       WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt[0][0], need))
        links = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    gid_keys: dict[str, set] = defaultdict(set)
    for g, url in links:
        tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
        if unquote(tail).startswith("Category:"):
            gid_keys[g].add(normalize_p839(tail))

    mm = load_reviewed_map("manual_checked")[0]
    split_key = dict(zip(mm["source_key"], mm["source_split_key"]))
    master = pd.read_csv(MASTER, dtype=str, keep_default_na=False).set_index("mb_gid")

    def via_link(g: str) -> str:
        ks = gid_keys.get(g, set()) if g else set()
        return next(iter(ks)) if len(ks) == 1 else ""

    # 2026-11-29: MAPS composers listed per prefix (br, bk) with their IMSLP key from the archived IMSLP category page
    maps_listed = {e["key"]: e for lab, _, _ in nc.MAPS_PREFIX.values() if isinstance(lab, list) for e in lab}

    out, missing = [], []
    for r in rows:
        name, key, gid = r["名单"], r["key"], r["mb_gid"]
        if name in KEY_LISTS:
            ik, how = key, "key"
        elif name == MANUAL:
            k1 = split_key[key]
            ik, how = (k1, "split key") if k1 in universe else (via_link(gid), "MB IMSLP link")
        elif name in LINK_LISTS:
            ik, how = via_link(gid), "MB IMSLP link"
            if name == "MAPS（MUS 子集）" and key in maps_listed:
                e = maps_listed[key]
                check(not (ik and e["imslp_key"]) or ik == e["imslp_key"], f"MAPS {key}: MB IMSLP link and IMSLP key differ")
                if not ik and e["imslp_key"]:
                    ik, how = e["imslp_key"], "IMSLP key from the archived IMSLP category page"
        else:
            stop(f"unknown list {name!r}")
        if not ik:
            how = "none"
        check("; ".join(sorted(key_nat.get(ik, ()))) == r["IMSLP 原标签"] if ik else r["IMSLP 原标签"] == "",
              f"{name} {key!r}: the IMSLP key gives other nationality categories than the merged table")
        per = sorted(key_per.get(ik, ()), key=list(GROUP_OF).index) if ik else []
        groups = sorted({GROUP_OF[p] for p in per}, key=PERIOD_GROUPS.index)
        out.append([name, key, gid, ik, how, "; ".join(per), "; ".join(groups)])
        if name in LINK_LISTS and not groups:
            mbn = master.at[gid, "mb_name_latin"] if gid in master.index else ""
            missing.append((name, key, gid, mbn, ik or "(no single IMSLP category link)"))
    frozen_after = {p.name: sha8(p) for p in FROZEN_DIR.iterdir()}
    check(frozen_after == frozen_before, "frozen files changed during the run")
    with open(args.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["list", "key", "mb_gid", "imslp_key", "imslp_key_from", "period_categories", "period_groups"])
        w.writerows(out)
    print(f"wrote {args.out}: {len(out)} rows")
    print("MAESTRO, SMD, MAPS composers without a period:", len(missing))
    for m in missing:
        print("   ", m)


if __name__ == "__main__":
    main()
