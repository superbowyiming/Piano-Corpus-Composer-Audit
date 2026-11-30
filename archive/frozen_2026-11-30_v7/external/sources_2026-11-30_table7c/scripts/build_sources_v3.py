"""Third round of the table 7 sources (Purpose A, 2026-11-30): place names to countries.

Appends one row per fact of facts_v3.CITY to validation/en/table7_classification_sources.csv, with notes beginning
"City to country for line N"; the 818 rows of the first two rounds (lines 2 to 819) are kept byte for byte. A row
"City to country for line N", like "Recheck of line N", replaces the support of line N; where several rows refer to the
same line, the last one counts. Writes out/checks/table7_sourcing_v3_2026-11-30.md (computed only; table 7 is not changed).
No network, no database.

Usage (from the project root): python external/sources_2026-11-30_table7c/scripts/build_sources_v3.py [OUT_CSV] [OUT_MD]"""
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from facts_v3 import CITY  # noqa: E402

SRC = Path("validation/en/table7_classification_sources.csv")
OUT_CSV = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC
OUT_MD = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("out/checks/table7_sourcing_v3_2026-11-30.md")
PREV_LINES, PREV_SHA = 819, "3640dfd3"  # the file after the second round
CLASS_T = "validation/manual_checked_vs_mb_review_r3.csv"
SIDE_T = "out/bias_chapter/giantmidi_error_side.csv"
D3 = Path("external/sources_2026-11-30_table7c")
FIELDS = ["source_table", "row", "key", "class", "fact", "source_type", "source_url_or_query", "saved_file", "fetched_at",
          "supports_judgement", "notes"]
SUP = {"Y": "yes", "P": "partial", "U": "unclear", "N": "no"}
REPLACES = re.compile(r"(?:Recheck of line|City to country for line) (\d+)")
CORR = re.compile(r"Author correction, [^;]*; (replaces line (\d+)|added fact)")


def stop(msg):
    raise SystemExit("STOP: " + msg)


def previous():
    raw = SRC.read_bytes()
    lines = raw.split(b"\r\n")
    prev = b"\r\n".join(lines[:PREV_LINES]) + b"\r\n"
    if hashlib.sha256(prev).hexdigest()[:8] != PREV_SHA:
        stop("lines 1 to 819 differ from the file of the second round")
    return prev


def effective(numbered):
    """numbered: list of (line, row dict) in file order. Returns {(table, row): [current facts]}."""
    base, latest, repl, corr = {}, {}, set(), []
    for ln, r in numbered:
        m, c = REPLACES.match(r["notes"]), CORR.match(r["notes"])
        if m:
            latest[int(m.group(1))] = r  # file order: the last row for a line counts
        elif c:
            if c.group(2):
                repl.add(int(c.group(2)))
            corr.append(r)
        else:
            base[ln] = r
    out = {}
    for ln, r in base.items():
        if ln not in repl:
            out.setdefault((r["source_table"], r["row"]), []).append(latest.get(ln, r))
    for r in corr:
        out.setdefault((r["source_table"], r["row"]), []).append(r)
    return out


def status(facts):
    s = [f["supports_judgement"] for f in facts]
    key = [f["supports_judgement"] for f in facts if "Key fact." in f["notes"]]
    if not key:
        stop("no key fact")
    if "no" in s:
        return "contradicted"
    if all(x == "yes" for x in s):
        return "supported"
    if all(x in ("yes", "partial") for x in key):
        return "partly supported"
    return "unsourced"


def main():
    prev = previous()
    rows_prev = list(csv.DictReader(io.StringIO(prev.decode("utf-8-sig"))))
    numbered = list(enumerate(rows_prev, 2))
    by_line = dict(numbered)
    eff_prev = effective(numbered)
    areas = json.loads((D3 / "mb_area_queries.json").read_text(encoding="utf-8"))
    man = [m for m in csv.DictReader(open(D3 / "manifest.csv", encoding="utf-8", newline="")) if m["http_status"] == "200"]
    side_line = {(r["key"], r["fact"]): ln for ln, r in numbered if r["source_table"] == SIDE_T}
    current = {}
    for ln, r in numbered:
        m = REPLACES.match(r["notes"])
        if m:
            current[int(m.group(1))] = r
    new = []
    for line, sup, sources, note in CITY:
        b = by_line[line]
        if b["source_table"] != CLASS_T or REPLACES.match(b["notes"]) or CORR.match(b["notes"]):
            stop(f"line {line} is not a first-round classification fact")
        cur = current.get(line, b)
        if cur["supports_judgement"] != "partial":
            stop(f"line {line}: the current support is {cur['supports_judgement']}, not partial")
        types, urls, files, times = [], [], [], []
        for s in sources:
            if s[0] == "MB":
                place = next(p for p in areas["places"] if p["name_as_written"] == s[1])
                ar = [a for a in place["areas"] if a["name"] == s[2] and a["country"] == s[3]]
                if len(ar) != 1 or not ar[0]["country"]:
                    stop(f"MusicBrainz area {s[2]} for '{s[1]}' not found once")
                chain = " < ".join(c["name"] for c in ar[0]["chain"])
                types.append("local MusicBrainz area hierarchy")
                urls.append(f"{D3.as_posix()}/mb_area_queries.json, place '{s[1]}', area {ar[0]['gid']}: {chain}")
                files.append(f"{D3.as_posix()}/mb_area_queries.json")
                times.append(areas["queried_at"])
            else:
                m = [x for x in man if s[1] in x["saved_file"]]
                if len(m) != 1:
                    stop(f"saved page {s[1]} not found once")
                lang = m[0]["url"].split("//")[1].split(".")[0]
                types.append(f"Wikipedia article on the place ({lang})")
                urls.append(m[0]["url"])
                files.append(m[0]["saved_file"])
                times.append(m[0]["fetched_at"])
        key = "Key fact. " if "Key fact." in b["notes"] else ""
        rec = {**{k: b[k] for k in ("source_table", "row", "key", "class", "fact")},
               "source_type": "; ".join(dict.fromkeys(types)), "source_url_or_query": "; ".join(urls),
               "saved_file": "; ".join(dict.fromkeys(files)), "fetched_at": "; ".join(dict.fromkeys(times)),
               "supports_judgement": SUP[sup], "notes": f"City to country for line {line}. {key}{note}"}
        new.append(rec)
        sl = side_line.get((b["key"], b["fact"]))
        if sl:
            new.append({**rec, "source_table": SIDE_T, "row": by_line[sl]["row"],
                        "notes": f"City to country for line {sl}. {key}{note} (same fact as line {line})"})
    buf = io.StringIO()
    csv.DictWriter(buf, FIELDS, lineterminator="\r\n").writerows(new)
    text = buf.getvalue()
    if chr(0x2014) in text:
        stop("em dash")
    OUT_CSV.write_bytes(prev + text.encode("utf-8"))
    all_rows = list(csv.DictReader(io.StringIO(OUT_CSV.read_bytes().decode("utf-8-sig"))))
    report(eff_prev, effective(list(enumerate(all_rows, 2))), new)


def report(e1, e2, new):
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    cats = ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]
    cls = {i: r for i, r in enumerate(csv.DictReader(open("validation/en/manual_checked_vs_mb_review_r3.csv", encoding="utf-8-sig", newline="")), 2)}
    s1 = {k: status(v) for k, v in e1.items()}
    s2 = {k: status(v) for k, v in e2.items()}
    L = ["# Sources for the classification behind table 7, third round: place names to countries (2026-11-30)", "",
         f"Purpose A. Written by `external/sources_2026-11-30_table7c/scripts/build_sources_v3.py` (run {datetime.now().strftime('%Y-%m-%d %H:%M')}). "
         "Only computed; table 7 and the classification are not changed. Earlier rounds: `out/checks/table7_sourcing_2026-11-30.md`, "
         "`out/checks/table7_sourcing_v2_2026-11-30.md`.", "",
         "## Rule", "",
         "The author's rule (decided earlier, applied in this round): place names are kept as written and assigned to the country they "
         "belong to, with the assignment sourced from the MusicBrainz area hierarchy (`external/sources_2026-11-30_table7c/mb_area_queries.json`: "
         "areas whose name or alias equals the name as written, followed up by the relationship 'part of') or, where the place is not there, "
         "from the place's Wikipedia article (`external/sources_2026-11-30_table7c/pages/`). The country is the country of today. A historical "
         "affiliation named in a reason (for example 'then Prussia') is a separate fact and keeps its earlier judgement. The facts concerned are "
         "those judged partial in the second round because the composer's page names the place but not the country. A fact whose place is "
         "today in the country named in the reason is now yes; one whose place is today in another country is no (contradicted); one that names "
         "two places, of which only one is in that country, stays partial.", "",
         f"`validation/en/table7_classification_sources.csv`: {len(new)} rows appended, notes 'City to country for line N'; lines 2 to 819 unchanged.", "",
         "## 1. Each place", "", "| Line | Row | Composer | Fact | Place as written and country | Source | Now |", "|---|---|---|---|---|---|---|"]
    for r in new:
        if r["source_table"] != CLASS_T:
            continue
        ln = re.match(r"City to country for line (\d+)", r["notes"]).group(1)
        src = "MusicBrainz area hierarchy" if r["source_type"] == "local MusicBrainz area hierarchy" else (
            "Wikipedia" if "MusicBrainz" not in r["source_type"] else "MusicBrainz area hierarchy and Wikipedia")
        L.append(f"| {ln} | {r['row']} | {r['key']} | {r['fact']} | {r['notes'].split('. ', 1)[1].replace('Key fact. ', '').replace('|', '/')} | {src} | {r['supports_judgement']} |")
    L += ["", "## 2. Rows by status, second round and this round", "", "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|"]
    for tab, lab in ((CLASS_T, "classification"), (SIDE_T, "GiantMIDI-side errors")):
        for rnd, s in (("second round", s1), ("this round", s2)):
            v = [x for k, x in s.items() if k[0] == tab]
            c = Counter(v)
            L.append(f"| {lab}, {rnd} | {len(v)} | " + " | ".join(str(c[k]) for k in order) + " |")
    L += ["", "### Rows whose status changed", "", "| Row | Composer | Class | Second round | This round |", "|---|---|---|---|---|"]
    for k in sorted(s1, key=lambda k: (k[0], int(k[1]))):
        if s1[k] != s2[k]:
            L.append(f"| {k[1]} | {cls[int(k[1])]['composer_name'] if k[0] == CLASS_T else k[1]} | {cls[int(k[1])]['category'] if k[0] == CLASS_T else ''} | {s1[k]} | {s2[k]} |")
    L += ["", "### Contradicted facts", ""]
    for r in new:
        if r["supports_judgement"] == "no" and r["source_table"] == CLASS_T:
            ln = re.match(r"City to country for line (\d+)", r["notes"]).group(1)
            L.append(f"- Line {ln}, row {r['row']}, {r['key']} ({r['class']}), fact '{r['fact']}': {r['notes'].split('. ', 1)[1].replace('Key fact. ', '')}")
    cl2 = {int(k[1]): v for k, v in s2.items() if k[0] == CLASS_T}
    L += ["", "## 3. Table 7 counts in three versions (this round)", "",
          "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in cats:
        rs = [i for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(cl2[i] == 'supported' for i in rs)} | {sum(cl2[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {sum(v == 'supported' for v in cl2.values())} | {sum(v in ('supported', 'partly supported') for v in cl2.values())} |")
    L += ["", "## 4. validation/en/web_sources_archive.csv", "",
          "No row of that table is partial because a page names a place but not its country (its partial rows lack a year, a "
          "profession or a work); no row was appended there, and its two measures are unchanged."]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("classification", dict(Counter(v for k, v in s2.items() if k[0] == CLASS_T)),
          "side", dict(Counter(v for k, v in s2.items() if k[0] == SIDE_T)), "new", len(new))


if __name__ == "__main__":
    main()
