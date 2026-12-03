"""Second round of the table 7 sources (Purpose A, 2026-11-30): appends rows to validation/en/table7_classification_sources.csv
and writes validation/en/table7_author_corrections.csv and out/checks/table7_sourcing_v2_2026-11-30.md.

The 695 rows of the first round (lines 2 to 696) are kept byte for byte. Appended rows:
- "Recheck of line N (...)": the fact of line N judged again, under the author's rule of 2026-11-30 (MusicBrainz alone cannot
  support a nationality, a place of birth, residence or work, or a naturalization) or in a second search; the recheck
  replaces the support of line N.
- "Author correction, validation/en/table7_author_corrections.csv line K; replaces line N" (or "added fact"): a fact of a
  reason as corrected by the author; it replaces the fact of line N.
- source_type wayback_2020, "Recheck of line N (2020 snapshot)": the side fact of an error row judged again from the English
  Wikipedia page as archived near 2020-03-01.
A row's status: supported (every fact yes), contradicted (any fact no), partly supported (every key fact yes or partial),
unsourced (the rest); key facts carry "Key fact." in their notes. Nothing else is changed; no network, no database.

Usage (from the project root): python external/sources_2026-11-30_table7b/scripts/build_sources_v2.py [OUT_CSV] [OUT_CORR] [OUT_MD]"""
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
from facts_v2 import CORRECTIONS, RECHECK  # noqa: E402

SRC = Path("validation/en/table7_classification_sources.csv")
OUT_CSV = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC
OUT_CORR = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("validation/en/table7_author_corrections.csv")
OUT_MD = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("out/checks/table7_sourcing_v2_2026-11-30.md")
FIRST_SHA = "00a0ff2d"  # the first-round file (lines 1 to 696)
CLASS_T = "validation/manual_checked_vs_mb_review_r3.csv"
SIDE_T = "out/bias_chapter/giantmidi_error_side.csv"
D1, D2 = Path("external/sources_2026-11-30_table7"), Path("external/sources_2026-11-30_table7b")
SUP = {"Y": "yes", "P": "partial", "U": "unclear", "N": "no", "X": "none"}
FIELDS = ["source_table", "row", "key", "class", "fact", "source_type", "source_url_or_query", "saved_file", "fetched_at",
          "supports_judgement", "notes"]
DATE = "2026-11-30"


def stop(msg):
    raise SystemExit("STOP: " + msg)


def manifest(d):
    return list(csv.DictReader(open(d / "manifest.csv", encoding="utf-8", newline="")))


def first_round_text():
    raw = SRC.read_bytes()
    lines = raw.split(b"\r\n")
    first = b"\r\n".join(lines[:696]) + b"\r\n"
    if hashlib.sha256(first).hexdigest()[:8] != FIRST_SHA:
        stop("the first 696 lines differ from the first-round file")
    return first


def status(facts):
    s = [f["supports_judgement"] for f in facts]
    key = [f["supports_judgement"] for f in facts if "Key fact." in f["notes"]]
    if not key:
        stop(f"no key fact: {facts[0]['source_table']} row {facts[0]['row']}")
    if "no" in s:
        return "contradicted"
    if all(x == "yes" for x in s):
        return "supported"
    if all(x in ("yes", "partial") for x in key):
        return "partly supported"
    return "unsourced"


def effective(rows):
    """rows: list of (line, dict). Returns {(table, row): [fact dicts]} after rechecks and corrections."""
    base, rech, repl, corr = {}, {}, set(), []
    for ln, r in rows:
        n = r["notes"]
        m = re.match(r"Recheck of line (\d+)", n)
        if m:
            rech[int(m.group(1))] = r
            continue
        m = re.match(r"Author correction, [^;]*; (replaces line (\d+)|added fact)", n)
        if m:
            if m.group(2):
                repl.add(int(m.group(2)))
            corr.append(r)
            continue
        base[ln] = r
    out = {}
    for ln, r in base.items():
        if ln in repl:
            continue
        f = rech.get(ln, r)
        out.setdefault((r["source_table"], r["row"]), []).append(f)
    for r in corr:
        out.setdefault((r["source_table"], r["row"]), []).append(r)
    return out


def main():
    first = first_round_text()
    rows1 = list(csv.DictReader(io.StringIO(first.decode("utf-8-sig"))))
    numbered = list(enumerate(rows1, 2))
    by_line = dict(numbered)
    m1, m2 = manifest(D1), manifest(D2)
    ok1 = [m for m in m1 if m["http_status"] == "200"]
    ok2 = [m for m in m2 if m["http_status"] == "200"]

    def find(ms, pattern):
        hits = [m for m in ms if re.search(pattern, m["saved_file"])]
        if not hits:
            stop(f"no saved page for {pattern}")
        return hits[-1]

    def source(row, code):
        if code in ("WP", "WPC"):
            m = find(ok1, rf"/\d+_r{row}_wparticle_")
            st = "English Wikipedia article" if code == "WP" else "English Wikipedia article categories (wgCategories)"
            return st, m["url"], m["saved_file"], m["fetched_at"]
        if code.startswith("WPL:"):
            lang = code[4:].split(":")[0]
            title = code[4:].split(":", 1)[1] if code.count(":") > 1 else ""
            pat = rf"/\d+_r{row}_wp{lang}_" + (re.escape(title) if title else "")
            m = find(ok2, pat)
            return f"Wikipedia article ({lang})", m["url"], m["saved_file"], m["fetched_at"]
        if code == "IM":
            ms = [m for m in ok2 if re.search(rf"/\d+_r{row}_imslp_", m["saved_file"])] or \
                 [m for m in ok1 if re.search(rf"/\d+_r{row}_imslp_", m["saved_file"])]
            if not ms:
                stop(f"no IMSLP page for row {row}")
            return "IMSLP page", ms[-1]["url"], ms[-1]["saved_file"], ms[-1]["fetched_at"]
        if code == "MBWP":
            m = find(ok1, rf"/\d+_r{row}_wparticle_")
            q = json.loads((D1 / "mb_queries.json").read_text(encoding="utf-8"))["queried_at"]
            return ("local MusicBrainz query and English Wikipedia article",
                    f"{D1.as_posix()}/mb_queries.json, composers, row {row}, artist.begin_area; {m['url']}",
                    f"{D1.as_posix()}/mb_queries.json; {m['saved_file']}", f"{q}; {m['fetched_at']}")
        stop(f"unknown code {code}")

    # side-table copies of classification facts: (composer, fact) -> side line
    side_line = {}
    for ln, r in numbered:
        if r["source_table"] == SIDE_T:
            side_line.setdefault((r["key"], r["fact"]), ln)

    new = []

    def add(base_ln, support, code, why, note, table_row=None):
        b = by_line[base_ln]
        st, url, saved, at = source(int(b["row"]) if b["source_table"] == CLASS_T else table_row, code)
        key = "Key fact. " if "Key fact." in b["notes"] else ""
        new.append({**{k: b[k] for k in ("source_table", "row", "key", "class", "fact")}, "source_type": st,
                    "source_url_or_query": url, "saved_file": saved, "fetched_at": at, "supports_judgement": SUP[support],
                    "notes": f"Recheck of line {base_ln} ({why}). {key}{note}"})

    for ln, sup, code, why, note in RECHECK:
        b = by_line[ln]
        if b["source_table"] != CLASS_T:
            stop(f"recheck of line {ln} is not a classification fact")
        add(ln, sup, code, why, note)
        sl = side_line.get((b["key"], b["fact"]))
        if sl:
            add(sl, sup, code, why, note + f" (same fact as line {ln})", table_row=int(b["row"]))

    # corrections file and correction facts
    corr_rows = []
    cls = {i: r for i, r in enumerate(csv.DictReader(open("validation/en/manual_checked_vs_mb_review_r3.csv", encoding="utf-8-sig", newline="")), 2)}
    side = {j: r for j, r in enumerate(csv.DictReader(open(SIDE_T, encoding="utf-8-sig", newline="")), 2)}
    side_of = {r["composer_name"]: j for j, r in side.items()}
    for row, field, orig, corrected, files, facts in CORRECTIONS:
        if cls[row][field] != orig:
            stop(f"row {row} {field}: original text differs")
        corr_rows.append([CLASS_T, row, cls[row]["composer_name"], field, orig, corrected, "; ".join(files), "the author", DATE])
        targets = [(CLASS_T, row, len(corr_rows) + 1)]
        name = cls[row]["composer_name"]
        if name in side_of:
            j = side_of[name]
            if side[j]["basis"] != orig:
                stop(f"error side row {j}: basis differs from the classification note")
            corr_rows.append([SIDE_T, j, name, "basis", orig, corrected, "; ".join(files), "the author", DATE])
            targets.append((SIDE_T, j, len(corr_rows) + 1))
        for table, trow, k in targets:
            for repl, fact, sup, code, key, note in facts:
                if repl is not None and table == SIDE_T:
                    rl = side_line[(name, by_line[repl]["fact"])]
                else:
                    rl = repl
                if rl is not None and by_line[rl]["key"] != name:
                    stop(f"replaced line {rl} is not about {name}")
                st, url, saved, at = source(row, code)
                b = next(r for _, r in numbered if r["source_table"] == table and r["row"] == str(trow))
                head = f"Author correction, validation/en/table7_author_corrections.csv line {k}; " + (f"replaces line {rl}" if rl else "added fact")
                new.append({"source_table": table, "row": str(trow), "key": name, "class": b["class"], "fact": fact, "source_type": st,
                            "source_url_or_query": url, "saved_file": saved, "fetched_at": at, "supports_judgement": SUP[sup],
                            "notes": f"{head}. {'Key fact. ' if key else ''}{note}"})

    # 2020 snapshots: side fact of each error row
    wb_report = wayback(numbered, m2, side, new)

    # write
    buf = io.StringIO()
    w = csv.DictWriter(buf, FIELDS, lineterminator="\r\n")
    w.writerows(new)
    text = buf.getvalue()
    if chr(0x2014) in text:  # em dash
        stop("em dash")
    OUT_CSV.write_bytes(first + text.encode("utf-8"))
    cb = io.StringIO()
    cw = csv.writer(cb, lineterminator="\r\n")
    cw.writerow(["source_table", "row", "key", "field", "original_text", "corrected_text", "source_file", "decided_by", "date"])
    cw.writerows(corr_rows)
    OUT_CORR.write_bytes(b"\xef\xbb\xbf" + cb.getvalue().encode("utf-8"))

    all_rows = list(csv.DictReader(io.StringIO(OUT_CSV.read_bytes().decode("utf-8-sig"))))
    eff1 = effective(numbered)
    eff2 = effective(list(enumerate(all_rows, 2)))
    report(eff1, eff2, cls, side, wb_report, len(new), m2, corr_rows)



def wayback(numbered, m2, side, new):
    res = []
    for j, s in side.items():
        lab = s["giantmidi_nationality"]
        name = s["composer_name"]
        sl = next(ln for ln, r in numbered if r["source_table"] == SIDE_T and r["row"] == str(j) and r["fact"].startswith("the wrong value"))
        prev = next(r for ln, r in numbered if ln == sl)
        hits = [m for m in m2 if "web.archive.org" in m["url"] and f"classification row {ROWS_OF_SIDE[j]})" in m["notes"]]
        if not hits:
            res.append((j, name, lab, None, None, None, prev["supports_judgement"]))
            continue
        m = hits[-1]
        if m["http_status"] != "200":
            res.append((j, name, lab, "failed", m["http_status"], None, prev["supports_judgement"]))
            continue
        raw = Path(m["saved_file"]).read_text(encoding="utf-8", errors="replace")
        ts = snapshot_ts(m)
        c = re.search(r'"wgCategories":\[(.*?)\]', raw, re.S)  # archived pages may break the list over lines
        cats = json.loads("[" + c.group(1) + "]") if c else []
        if not c:
            stop(f"no wgCategories in {m['saved_file']}")
        hit = [x for x in cats if lab in x]
        if not ts or not ("2019" <= ts[:4] <= "2021"):
            sup = prev["supports_judgement"]
            note = f"no snapshot between 2019 and 2021 (nearest {ts or 'none'})"
        elif hit:
            sup = "partial" if ("Cyclopaedia" in " ".join(hit)) else "yes"
            note = (f"snapshot {ts}: the categories contain {'; '.join(repr(x) for x in hit)}, with the word {lab}"
                    + ("; here the word is part of the title 'The American Cyclopaedia'" if sup == "partial" else ""))
        else:
            sup = prev["supports_judgement"]
            note = f"snapshot {ts}: no category contains the word {lab}; the support of the first round is kept"
        new.append({"source_table": SIDE_T, "row": str(j), "key": name, "class": prev["class"], "fact": prev["fact"],
                    "source_type": "wayback_2020", "source_url_or_query": m["url"], "saved_file": m["saved_file"], "fetched_at": m["fetched_at"],
                    "supports_judgement": sup, "notes": f"Recheck of line {sl} (2020 snapshot). Key fact. {note}"})
        res.append((j, name, lab, ts, hit, len(cats), sup))
    return res


def snapshot_ts(m):
    """Timestamp of the capture: the last /web/<14 digits>id_/ address in the redirect chain recorded in the notes."""
    t = [x for x in re.findall(r"/web/(\d{14})id_/", m["notes"]) if x != "20200301000000"]
    return t[-1] if t else None


ROWS_OF_SIDE = {}


def report(eff1, eff2, cls, side, wb, n_new, m2, corr_rows):
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    cats = ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]
    s1 = {k: status(v) for k, v in eff1.items()}
    s2 = {k: status(v) for k, v in eff2.items()}
    cl1 = {int(k[1]): v for k, v in s1.items() if k[0] == CLASS_T}
    cl2 = {int(k[1]): v for k, v in s2.items() if k[0] == CLASS_T}
    sd1 = {int(k[1]): v for k, v in s1.items() if k[0] == SIDE_T}
    sd2 = {int(k[1]): v for k, v in s2.items() if k[0] == SIDE_T}
    L = ["# Sources for the classification behind table 7, second round (2026-11-30)", "",
         f"Purpose A. Written by `external/sources_2026-11-30_table7b/scripts/build_sources_v2.py` (run {datetime.now().strftime('%Y-%m-%d %H:%M')}). "
         "Only computed; table 7 and the classification are not changed. First round: `out/checks/table7_sourcing_2026-11-30.md`.", "",
         "## What changed", "",
         "- The author's rule of 2026-11-30: MusicBrainz alone cannot support a nationality, a place of birth, of residence or of work, or a "
         "naturalization; such a fact needs an IMSLP or Wikipedia page (any language). MusicBrainz alone may support dates, identity and links. "
         "Every such fact that rested on MusicBrainz alone, and every fact that was unclear or had no source, was judged again from the saved "
         "IMSLP and Wikipedia pages (first round) and from pages saved in this round in `external/sources_2026-11-30_table7b/` (Wikipedia "
         "articles in other languages linked from IMSLP pages, the IMSLP pages and articles of rows 82 to 91, and the article on Delphin Alard). "
         "A page that names the city and the country, or calls the person by the nationality, counts as yes; a page that names only the city "
         "counts as partial. The two label facts of every row (the value in the GiantMIDI-Piano composer list and the value in MusicBrainz) are "
         "facts about these two records and keep their sources.",
         "- The author's corrections of five reasons (`validation/en/table7_author_corrections.csv`) replace the facts they correct.",
         "- The side fact of the 16 errors was judged again from the English Wikipedia page as archived near 2020-03-01 (Wayback Machine).",
         f"- `validation/en/table7_classification_sources.csv`: the 695 rows of the first round are unchanged; {n_new} rows were appended "
         "(rechecks, corrections, 2020 snapshots), each naming the line it replaces.", "",
         "## 1. Rows by status, first round and this round", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|"]
    for lab, a in (("classification, first round", cl1), ("classification, this round", cl2), ("GiantMIDI-side errors, first round", sd1),
                   ("GiantMIDI-side errors, this round", sd2)):
        c = Counter(a.values())
        L.append(f"| {lab} | {len(a)} | " + " | ".join(str(c[k]) for k in order) + " |")
    L += ["", "### Rows whose status changed", "", "| List | Row | Composer | First round | This round | Why |", "|---|---|---|---|---|---|"]
    for tab, a, b, names in ((CLASS_T, cl1, cl2, {i: r["composer_name"] for i, r in cls.items()}),
                             (SIDE_T, sd1, sd2, {j: r["composer_name"] for j, r in side.items()})):
        for i in sorted(a):
            if a[i] != b[i]:
                L.append(f"| {'classification' if tab == CLASS_T else 'error side'} | {i} | {names[i]} | {a[i]} | {b[i]} | {why(eff1[(tab, str(i))], eff2[(tab, str(i))])} |")
    L += ["", "## 2. Table 7 counts in three versions (this round)", "",
          "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in cats:
        rs = [i for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(cl2[i] == 'supported' for i in rs)} | {sum(cl2[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {sum(v == 'supported' for v in cl2.values())} | {sum(v in ('supported', 'partly supported') for v in cl2.values())} |")
    L += ["", "## 3. The 16 errors: 2020 snapshots", "",
          "Snapshot of the English Wikipedia page nearest to 2020-03-01 (`web.archive.org/web/20200301000000id_/...`, which returns the "
          "capture nearest to that time). The label word is looked for in the page's wgCategories.", "",
          "| Row | Composer | Label | Snapshot | Categories with the label word | Side fact now |", "|---|---|---|---|---|---|"]
    n_with = 0
    for j, name, lab, ts, hit, ncat, sup in wb:
        if ts is None:
            L.append(f"| {j} | {name} | {lab} | no English Wikipedia page | | {sup} |")
        elif ts == "failed":
            L.append(f"| {j} | {name} | {lab} | not fetched (HTTP {hit}) | | {sup} |")
        else:
            inside = "2019" <= ts[:4] <= "2021"
            n_with += bool(hit) and inside
            L.append(f"| {j} | {name} | {lab} | {ts}{'' if inside else ' (outside 2019 to 2021: no capture in that period)'} | "
                     f"{'; '.join(hit) if (hit and inside) else 'none' if inside else ''} | {sup} |")
    L += ["", f"Errors whose 2020 snapshot has a category containing the label word: {n_with}.", "",
          "## 4. The author's corrections", ""]
    for r in corr_rows:
        L.append(f"- {r[0]} row {r[1]} ({r[2]}), {r[3]}: '{r[4]}' -> '{r[5]}' (sources: {r[6]})")
    L += ["", "## 5. Fetching in this round", ""]
    kinds = Counter()
    okc = Counter()
    for m in m2:
        u = m["url"]
        k = "Wayback Machine" if "web.archive.org" in u else "IMSLP" if "imslp.org" in u else "Wikipedia (" + u.split("//")[1].split(".")[0] + ")"
        kinds[k] += 1
        okc[k] += m["http_status"] == "200"
    for k in sorted(kinds):
        L.append(f"- {k}: {kinds[k]} requests, {okc[k]} with HTTP 200.")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("classification", dict(Counter(cl2.values())), "side", dict(Counter(sd2.values())), "new rows", n_new)


def why(f1, f2):
    a = {(f["fact"]): f["supports_judgement"] for f in f1}
    b = {(f["fact"]): f["supports_judgement"] for f in f2}
    out = []
    for k in a:
        if k not in b:
            out.append(f"'{k}' replaced by the author's correction")
        elif a[k] != b[k]:
            out.append(f"'{k}' {a[k]} -> {b[k]}")
    for k in b:
        if k not in a:
            out.append(f"'{k}' added ({b[k]})")
    return "; ".join(out).replace("|", "/")


if __name__ == "__main__":
    side_rows = list(csv.DictReader(open(SIDE_T, encoding="utf-8-sig", newline="")))
    cls_names = {r["composer_name"]: i for i, r in enumerate(csv.DictReader(open("validation/en/manual_checked_vs_mb_review_r3.csv", encoding="utf-8-sig", newline="")), 2)}
    ROWS_OF_SIDE.update({j: cls_names[r["composer_name"]] for j, r in enumerate(side_rows, 2)})
    main()
