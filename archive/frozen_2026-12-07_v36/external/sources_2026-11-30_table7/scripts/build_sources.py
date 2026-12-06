"""Build validation/en/table7_classification_sources.csv and out/checks/table7_sourcing_2026-11-30.md (Purpose A).

Reads the facts in facts.py (one entry per fact of the reasons of validation/en/manual_checked_vs_mb_review_r3.csv, with
the source compared and the judgement of support), the saved pages listed in external/sources_2026-11-30_table7/
manifest.csv (and two IMSLP pages saved in earlier rounds), mb_queries.json, raw/composers_manually_checked.csv and
out/bias_chapter/giantmidi_error_side.csv. Adds two label facts per row (the nationality in the GiantMIDI-Piano composer
list and the MusicBrainz nationality) and, for the 16 rows of giantmidi_error_side.csv, the fact of the side.
No network, no database; it changes no judgement table.

Usage (from the project root): python external/sources_2026-11-30_table7/scripts/build_sources.py [OUT_CSV] [OUT_MD]"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from facts import F, NOBIO  # noqa: E402

DIR = Path("external/sources_2026-11-30_table7")
OUT_CSV = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("validation/en/table7_classification_sources.csv")
OUT_MD = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("out/checks/table7_sourcing_2026-11-30.md")
CLASS = Path("validation/en/manual_checked_vs_mb_review_r3.csv")
CLASS_ORIG = Path("validation/manual_checked_vs_mb_review_r3.csv")
SIDE = Path("out/bias_chapter/giantmidi_error_side.csv")
GM = Path("raw/composers_manually_checked.csv")
EXPECT = {CLASS_ORIG: "84913f4c", SIDE: "7c73c2d0", GM: "4841903e"}
LABEL_KEY_ROWS = set(NOBIO) | set(range(82, 92))  # the reason of rows 82 to 91 is the two labels themselves
EARLIER = {  # IMSLP pages saved in earlier rounds, cited instead of fetched again
    38: ("https://imslp.org/wiki/Category:Wesly,_%C3%89mile", "external/sources_2026-11-30_docs/pages/050_imslp_Category_Wesly_mile.html",
         "external/sources_2026-11-30_docs/manifest.csv"),
    41: ("https://imslp.org/wiki/Category:Brahms,_Johannes", "external/sources_2026-11-29/pages/014_imslp_cat_Brahms_Johannes.html",
         "external/sources_2026-11-29/manifest.csv"),
}
SUP = {"Y": "yes", "P": "partial", "U": "unclear", "N": "no", "X": "none"}
CODE_NOTE = ("dataset.py (E:\\Github\\GiantMIDI-Piano\\dataset.py, lines 245 to 294, get_composer_info_from_wikipedia, repository "
             "commit 104bb00b, no local change) joins all names in the page's wgCategories and takes the first word tagged as an "
             "adjective that is in its nationality list; out/bias_chapter/data_provenance.md section 6.1 (lines 485 to 522) "
             "describes the British errors from 'Use British English' categories. The category list is today's page; the pages "
             "the authors read in 2020 to 2022 were not saved")


def sha8(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:8]


def stop(msg):
    raise SystemExit("STOP: " + msg)


def main():
    for p, h in EXPECT.items():
        if sha8(p) != h:
            stop(f"{p} fingerprint {sha8(p)} differs from {h}")
    with open(CLASS, encoding="utf-8-sig", newline="") as f:
        cls = {i: r for i, r in enumerate(csv.DictReader(f), 2)}
    if len(cls) != 130:
        stop("classification rows")
    gm_lines = {}
    for i, line in enumerate(GM.read_text(encoding="utf-8-sig").splitlines(), 1):
        gm_lines.setdefault(line.split("\t")[0], (i, line.split("\t")))
    mbq = json.loads((DIR / "mb_queries.json").read_text(encoding="utf-8"))
    mb = {c["row"]: c for c in mbq["composers"]}
    man = list(csv.DictReader(open(DIR / "manifest.csv", encoding="utf-8", newline="")))
    ok = [m for m in man if m["http_status"] == "200"]

    def page(row, kind):
        if kind == "IM":
            if row in EARLIER:
                url, saved, mf = EARLIER[row]
                rec = next(r for r in csv.DictReader(open(mf, encoding="utf-8-sig", newline="")) if r["url"] == url)
                return url, saved, rec.get("fetched_at", "")
            hits = [m for m in ok if re.search(rf"/\d+_r{row}_imslp_", m["saved_file"])]
        else:
            hits = [m for m in ok if re.search(rf"/\d+_r{row}_wparticle_", m["saved_file"])]
            if not hits:
                hits = [m for m in ok if re.search(rf"/\d+_r{row}_wp_", m["saved_file"]) and "action=parse" in m["url"]]
        if len(hits) < 1:
            stop(f"no saved {kind} page for row {row}")
        m = hits[-1]
        return m["url"], m["saved_file"], m["fetched_at"]

    def source(row, code):
        q = mbq["queried_at"]
        mbfile = str(DIR / "mb_queries.json").replace("\\", "/")
        fields = {"MBA": "artist.area", "MBB": "artist.begin_area", "MBE": "artist.end_area (and begin_area)",
                  "MBD": "artist.begin_date_year and end_date_year", "MBN": "artist.name and artist.aliases"}
        if code in fields:
            return "local MusicBrainz query", f"{mbfile}, composers, row {row}, {fields[code]} (gid {mb[row]['mb_gid']})", mbfile, q
        if code.startswith("MBX:"):
            return "local MusicBrainz query", f"{mbfile}, named_people, name pattern '{code[4:]}'", mbfile, q
        if code == "GM":
            ln = gm_lines[cls[row]["composer_name"]][0]
            return "project data", f"{GM.as_posix()}, line {ln}, columns nationality, birth, death", GM.as_posix(), ""
        if code == "GMMB":
            ln = gm_lines[cls[row]["composer_name"]][0]
            return ("project data and local MusicBrainz query",
                    f"{GM.as_posix()}, line {ln}, columns birth, death; {mbfile}, composers, row {row}, artist dates", f"{GM.as_posix()}; {mbfile}", q)
        if code.startswith("P:"):
            path, where = code[2:].split("|", 1)
            return "project data", f"{path}, {where}", path, ""
        if code == "IM":
            url, saved, at = page(row, "IM")
            return "IMSLP page", url, saved, at
        if code in ("WP", "WPC"):
            url, saved, at = page(row, "WP")
            return ("English Wikipedia article" if code == "WP" else "English Wikipedia article categories (wgCategories)"), url, saved, at
        if code == "X":
            return "none", "", "", ""
        stop(f"unknown source code {code}")

    out = []
    for i, r in cls.items():
        cat = f"{r['category']}, {r['confidence']}"
        ln, g = gm_lines[r["composer_name"]]
        if g[1] != r["manual_nationality"]:
            stop(f"row {i}: label differs from the GiantMIDI-Piano composer list")
        lk = i in LABEL_KEY_ROWS
        st, q, sv, at = source(i, "GM")
        out.append(["validation/manual_checked_vs_mb_review_r3.csv", i, r["composer_name"], cat,
                    f"the GiantMIDI-Piano composer list gives the nationality {r['manual_nationality']}", st, q, sv, at, "yes",
                    ("Key fact. " if lk else "") + f"line {ln}: {' / '.join(g[1:])}"])
        art = mb[i]["artist"]
        area = " < ".join(a["name"] for a in art["area"]) if art["area"] else ""
        st, q, sv, at = source(i, "MBA")
        out.append(["validation/manual_checked_vs_mb_review_r3.csv", i, r["composer_name"], cat,
                    f"the MusicBrainz nationality is {r['mb_nationality_approx']}", st, q, sv, at, "yes",
                    ("Key fact. " if lk else "") + f"MB area {area}; nationality_approx follows the area up to the country "
                    "(CLAUDE.md section 10, stage 3 rule)"])
        if area.split(" < ")[-1] != r["mb_nationality_approx"] and area.split(" < ")[0] != r["mb_nationality_approx"]:
            stop(f"row {i}: MB area {area} does not give {r['mb_nationality_approx']}")
    for row, key, fact, code, sup, note in F:
        r = cls[row]
        st, q, sv, at = source(row, code)
        out.append(["validation/manual_checked_vs_mb_review_r3.csv", row, r["composer_name"], f"{r['category']}, {r['confidence']}",
                    fact, st, q, sv, at, SUP[sup], ("Key fact. " if key else "") + note])
    # the 16 rows of giantmidi_error_side.csv: the same facts, plus the side
    with open(SIDE, encoding="utf-8-sig", newline="") as f:
        side = list(csv.DictReader(f))
    if len(side) != 16:
        stop("error side rows")
    by_name = {r["composer_name"]: i for i, r in cls.items()}
    imslp_mbid = {}
    for i in cls:
        try:
            _, saved, _ = page(i, "IM")
        except SystemExit:
            continue
        ids = set(re.findall(r"musicbrainz\.org/artist/([0-9a-f-]{36})", Path(saved).read_text(encoding="utf-8")))
        imslp_mbid[f"r{i}"] = "same" if mb[i]["mb_gid"] in ids else ("other" if ids else "none")
    cats = wp_categories(ok)
    labelcat = {}
    side_rows = []
    for j, s in enumerate(side, 2):
        i = by_name[s["composer_name"]]
        if cls[i]["category"] != "error" or s["basis"] != cls[i]["note"]:
            stop(f"error side row {j} does not match classification row {i}")
        for o in [o for o in out if o[0].startswith("validation/") and o[1] == i]:
            side_rows.append([str(SIDE).replace("\\", "/"), j] + o[2:])
        lab = s["giantmidi_nationality"]
        hit = [c for c in cats.get(i, []) if lab in c]
        same = imslp_mbid.get(f"r{i}") == "same"
        idnote = ("the IMSLP page carries the same MusicBrainz identifier" if same else
                  "the IMSLP page carries no MusicBrainz identifier" if imslp_mbid.get(f"r{i}") in (None, "none") else
                  "the IMSLP page carries another MusicBrainz identifier")
        fact = "the wrong value is the label in the GiantMIDI-Piano composer list, not the MusicBrainz match or its nationality"
        if hit:
            url, saved, at = page(i, "WP")
            labelcat[i] = hit
            sup = "yes"
            note = (f"Key fact. The composer's English Wikipedia page has the categor{'ies' if len(hit) > 1 else 'y'} "
                    + "; ".join(f"'{c}'" for c in hit) + f", which contain the word {lab}; {CODE_NOTE}; {idnote}")
            if i == 48:
                sup = "partial"
                note += "; here the word is part of the title 'The American Cyclopaedia', which the tagger may not read as an adjective"
            if i == 2:
                sup = "partial"
                note += "; this category says Irish descent, which the reason of the row denies"
            side_rows.append([str(SIDE).replace("\\", "/"), j, s["composer_name"], f"error, {s['confidence']}", fact,
                              "English Wikipedia article categories (wgCategories); GiantMIDI code", url, saved, at, sup, note])
        else:
            keys = [o for o in out if o[0].startswith("validation/") and o[1] == i and o[10].startswith("Key fact.")]
            ks = {o[9] for o in keys}
            sup = "yes" if ks == {"yes"} and same else ("partial" if ks <= {"yes", "partial"} else "unclear")
            src_type, q, sv, at = (("IMSLP page",) + page(i, "IM")) if f"r{i}" in imslp_mbid else ("project data and local MusicBrainz query", "facts of this row", "", "")
            side_rows.append([str(SIDE).replace("\\", "/"), j, s["composer_name"], f"error, {s['confidence']}", fact, src_type, q, sv, at, sup,
                              f"Key fact. Follows from the facts of this row (the composer's documented nationality differs from the label); {idnote}. "
                              f"No category of the composer's English Wikipedia page contains the word {lab}"
                              + ("" if i in cats else " (no English Wikipedia page was found)")])
    out.sort(key=lambda o: o[1])  # stable: within a row, the label facts first, then the facts in the order of the reason
    side_rows.sort(key=lambda o: o[1])
    rows = out + side_rows
    for o in rows:
        if any("\u2014" in str(c) for c in o):
            stop("em dash")
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["source_table", "row", "key", "class", "fact", "source_type", "source_url_or_query", "saved_file", "fetched_at",
                    "supports_judgement", "notes"])
        w.writerows(rows)
    # Wikipedia articles in other languages linked as 'Detailed biography' from the IMSLP pages of rows with no English article
    other = set()
    for i in cls:
        if 58 == i or 82 <= i <= 91:
            continue
        try:
            page(i, "WP")
            continue
        except SystemExit:
            pass
        try:
            _, saved, _ = page(i, "IM")
        except SystemExit:
            continue
        m = re.search(r'Detailed biography.{0,300}?href="(https?://[^"]+wikipedia\.org/wiki/[^"#]+)"', Path(saved).read_text(encoding="utf-8"), re.S)
        if m:
            other.add(m.group(1))
    report(rows, cls, side, man, labelcat, other)


def wp_categories(ok):
    res = {}
    for m in ok:
        mm = re.search(r"/\d+_r(\d+)_wparticle_", m["saved_file"])
        if not mm:
            continue
        raw = Path(m["saved_file"]).read_text(encoding="utf-8")
        c = re.search(r'"wgCategories":\[(.*?)\]', raw)
        if c:
            res[int(mm.group(1))] = json.loads("[" + c.group(1) + "]")
    return res


def status(facts):
    s = [f[9] for f in facts]
    key = [f[9] for f in facts if f[10].startswith("Key fact.")]
    if not key:
        stop(f"no key fact for {facts[0][:3]}")
    if "no" in s:
        return "contradicted"
    if all(x == "yes" for x in s):
        return "supported"
    if all(x in ("yes", "partial") for x in key):
        return "partly supported"
    return "unsourced"


def report(rows, cls, side, man, labelcat, other):
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    cats = ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]
    st = {}
    for o in rows:
        st.setdefault((o[0], o[1]), []).append(o)
    cl = {k[1]: status(v) for k, v in st.items() if k[0].startswith("validation/")}
    sd = {k[1]: status(v) for k, v in st.items() if not k[0].startswith("validation/")}
    fc = Counter(o[9] for o in rows if o[0].startswith("validation/"))
    L = ["# Sources for the classification behind table 7 (2026-11-30)", "",
         "Purpose A. Written by `external/sources_2026-11-30_table7/scripts/build_sources.py` "
         f"(run {datetime.now().strftime('%Y-%m-%d %H:%M')}). Nothing in table 7, the judgement tables or the classification was changed; "
         "the counts below are computed only.", "",
         "## Method", "",
         "- Each reason (column note, and era_entity and modern_location where filled) of `validation/en/manual_checked_vs_mb_review_r3.csv` "
         "was split into the facts it states. Statements of doubt (for example 'not sure whether ...', 'I do not know this person') and "
         "inferences marked as such (for example '... may reflect his last years', '... follows present-day borders', '... matches his "
         "father's nationality') are not facts and were not split. Two label facts were added to every row: the nationality in the "
         "GiantMIDI-Piano composer list and the MusicBrainz nationality.",
         "- Sources were tried in this order and the search stopped at the first that supports the fact: the local MusicBrainz mirror "
         "(`external/sources_2026-11-30_table7/mb_queries.json`), the IMSLP composer page, the English Wikipedia article (lead and "
         "infobox; the body of the same saved page where the lead does not cover the fact), project data. For the 11 rows derived from "
         "project data (rows 58 and 82 to 91), only project files and MusicBrainz were used.",
         "- supports_judgement: yes (the page or query states the fact), partial (it states part of it), unclear (the saved sources do "
         "not mention it), no (a saved source contradicts it), none (no source at all). Facts that are part of the reason for the class "
         "are marked 'Key fact.' in the notes.",
         "- Row status: supported (every fact yes); partly supported (every key fact yes or partial); contradicted (any fact no); "
         "unsourced (the rest).", "",
         "## 1. Rows by status", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|"]
    c1, c2 = Counter(cl.values()), Counter(sd.values())
    L.append(f"| classification (validation/manual_checked_vs_mb_review_r3.csv) | {len(cl)} | " + " | ".join(str(c1[k]) for k in order) + " |")
    L.append(f"| GiantMIDI-side errors (out/bias_chapter/giantmidi_error_side.csv) | {len(sd)} | " + " | ".join(str(c2[k]) for k in order) + " |")
    L += ["", f"Facts in the classification: {sum(fc.values())} (yes {fc['yes']}, partial {fc['partial']}, unclear {fc['unclear']}, "
          f"no {fc['no']}, none {fc['none']}). Facts of the 16 error rows (with the side): {sum(1 for o in rows if not o[0].startswith('validation/'))}.", "",
          "## 2. Table 7 counts in three versions", "",
          "Counts by class of the 130 rows; the second and third columns keep only the rows with that status. Not written into table 7.", "",
          "| Class | All 130 rows (table 7 now) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in cats:
        rs = [i for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(cl[i] == 'supported' for i in rs)} | {sum(cl[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {sum(v == 'supported' for v in cl.values())} | {sum(v in ('supported', 'partly supported') for v in cl.values())} |")
    for conf in ("high", "medium"):
        rs = [i for i, r in cls.items() if r["category"] == "error" and r["confidence"] == conf]
        L.append(f"| error, {conf} | {len(rs)} | {sum(cl[i] == 'supported' for i in rs)} | {sum(cl[i] in ('supported', 'partly supported') for i in rs)} |")
    L += ["", "## 3. The 16 GiantMIDI-side errors", "", "| Row | Composer | Label | Status | Category with the label word |", "|---|---|---|---|---|"]
    names = {r["composer_name"]: i for i, r in cls.items()}
    for j, s in enumerate(side, 2):
        i = names[s["composer_name"]]
        L.append(f"| {j} | {s['composer_name']} | {s['giantmidi_nationality']} | {sd[j]} | {'; '.join(labelcat.get(i, [])) or ''} |")
    L += ["", "## 4. Contradicted rows", ""]
    for i in sorted(k for k, v in cl.items() if v == "contradicted"):
        r = cls[i]
        extra = "".join(f"; {c}: {r[c]}" for c in ("era_entity", "modern_location") if r[c])
        L.append(f"- Row {i}, {r['composer_name']} ({r['category']}, {r['confidence']}). Reason: {r['note']}{extra}")
        for o in st[("validation/manual_checked_vs_mb_review_r3.csv", i)]:
            if o[9] == "no":
                L.append(f"  - Fact '{o[4]}': {o[10]} (`{o[7]}`)")
    L += ["", "## 5. Fetching", ""]
    mc = Counter(m["http_status"] or "not fetched" for m in man)
    urls = {m["url"] for m in man}
    L += [f"- Requests listed in `external/sources_2026-11-30_table7/manifest.csv`: {len(man)} ({len(urls)} distinct addresses): "
          + ", ".join(f"{k} {v}" for k, v in sorted(mc.items())) + ".",
          "- HTTP 429 came from the English Wikipedia API (search and parse); after five in a row the remaining API addresses were "
          "recorded as not fetched, and the articles were fetched as article pages instead.",
          "- Reused from earlier rounds, not fetched again: IMSLP pages of Wesly, Émile and Brahms, Johannes.",
          f"- Other domains, listed and not fetched: {len(other)} addresses ({', '.join(sorted(other))}), the Wikipedia articles in "
          "other languages that the IMSLP pages give as the detailed biography of a composer without an English article; and two "
          "sites named in the reason of row 31 without an address (Presto Music, musicanet).",
          f"- Facts by source type (classification): " + ", ".join(f"{k} {v}" for k, v in Counter(o[5] for o in rows if o[0].startswith('validation/')).most_common()) + "."]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("rows", len(rows), "classification", dict(c1), "side", dict(c2))


if __name__ == "__main__":
    main()
