"""Fourth round of the table 7 sources (Purpose A, 2026-11-30): the author's corrections of five reasons (part A) and the
facts of the new reason of classification row 38, Emile Wesly (part B, with the class changed by the author).

Part A appends five rows to validation/en/table7_author_corrections.csv and the corrected facts to
validation/en/table7_classification_sources.csv. Part B38 appends the facts of row 38. Earlier rows of both files are kept
byte for byte (checked against their fingerprints). Notes follow the earlier rounds: "Author correction, <file> line K;
replaces line N" (or "added fact"). No network; the MusicBrainz facts come from saved query files.

Parts A and B38 were run on 2026-11-30 and are refused since 2026-12-03 (they write to existing tables).
Part report writes out/checks/table7_sourcing_v4_rerun_<date>.md (status by row and table 7 counts; computed only; since 2026-12-03 the
report of the fourth round, out/checks/table7_sourcing_v4_2026-11-30.md, is not overwritten).

Usage (from the project root): python out/checks/table7_round4_2026-11-30.py A|B38|report"""
import csv
import datetime
import hashlib
import io
import json
import sys
from pathlib import Path

SRC = Path("validation/en/table7_classification_sources.csv")
CORR = Path("validation/en/table7_author_corrections.csv")
CLASS_EN = Path("validation/en/manual_checked_vs_mb_review_r3.csv")
CLASS_T = "validation/manual_checked_vs_mb_review_r3.csv"
FIELDS = ["source_table", "row", "key", "class", "fact", "source_type", "source_url_or_query", "saved_file", "fetched_at",
          "supports_judgement", "notes"]
P1, P2 = "external/sources_2026-11-30_table7/pages/", "external/sources_2026-11-30_table7b/pages/"
AREAS = "external/sources_2026-11-30_table7c/mb_area_queries.json"
MAAS = "out/checks/mb_area_maastricht_2026-11-30.json"
DATE = "2026-11-30"

# (row, field, original text, corrected text, source files, facts: (replaced line or None, fact, key, sources, note))
# sources: list of ("page", file) or ("area", query file, name as written, area name)
A = [
 (7, "note", "Born in Austria, emigrated to the United States and became a citizen",
  "Born in Brünn, Moravia, Austria-Hungary (today Brno, Czech Republic), emigrated to the United States and became a citizen",
  [P1 + "339_r7_wparticle_Erich_Wolfgang_Korngold.html"],
  [(29, "born in Brünn, Moravia, Austria-Hungary (today Brno, Czech Republic)", True, [("page", P1 + "339_r7_wparticle_Erich_Wolfgang_Korngold.html")],
    "infobox: 'Brünn, Moravia, Austria-Hungary'; body: 'born to a Jewish family in Brünn, Austria-Hungary (present-day Brno, Czech Republic)'")]),
 (49, "note", "Born in Germany, taught at the Moscow Conservatory",
  "Born in Königsberg, East Prussia (today Kaliningrad, Russia), taught at the Moscow Conservatory",
  [P1 + "273_r49_wparticle_Pavel_Pabst.html"],
  [(225, "born in Königsberg, East Prussia (today Kaliningrad, Russia)", True, [("page", P1 + "273_r49_wparticle_Pavel_Pabst.html")],
    "body: born 'in Königsberg, the capital of East Prussia (present-day Kaliningrad, Russia)'")]),
 (87, "modern_location", "Russia", "born in Glukhov (today Ukraine), worked in Moscow (Russia)",
  [P2 + "033_r87_wpen_Yuri_Shaporin.html", AREAS],
  [(399, "born in Glukhov (today Ukraine)", False, [("page", P2 + "033_r87_wpen_Yuri_Shaporin.html")],
    "body: 'Shaporin was born in Glukhov in the Russian Empire (now in Ukraine)'"),
   (None, "worked in Moscow (Russia)", False, [("page", P2 + "033_r87_wpen_Yuri_Shaporin.html"), ("area", AREAS, "Moscow", "Moscow")],
    "body: in 1938 'he moved to Moscow' to teach at the Moscow Conservatory; MusicBrainz area Moscow < Russia")]),
 (88, "modern_location", "Russia", "born in Warsaw (today Poland), worked in Leningrad (today Saint Petersburg, Russia)",
  [P2 + "034_r88_wpen_Vladimir_Shcherbachov.html", AREAS],
  [(403, "born in Warsaw (today Poland)", False, [("page", P2 + "034_r88_wpen_Vladimir_Shcherbachov.html"), ("area", AREAS, "Warsaw", "Warsaw")],
    "lead: '25 January 1889, in Warsaw'; MusicBrainz area Warsaw < Mazowieckie < Poland"),
   (None, "worked in Leningrad (today Saint Petersburg, Russia)", False, [("page", P2 + "034_r88_wpen_Vladimir_Shcherbachov.html"), ("area", AREAS, "Leningrad", "Sankt-Peterburg")],
    "lead: 'a professor at the Leningrad Conservatory (1923-1931 and 1944-1948)'; MusicBrainz area Sankt-Peterburg (alias Leningrad) < Russia")]),
 (91, "modern_location", "Russia", "born in Balta, Podolia Governorate (today Ukraine), worked in Moscow (Russia)",
  [P2 + "037_r91_wpen_Alexander_Veprik.html", AREAS],
  [(415, "born in Balta, Podolia Governorate (today Ukraine)", False, [("page", P2 + "037_r91_wpen_Alexander_Veprik.html"), ("area", AREAS, "Balta", "Balta")],
    "infobox: 'Balta, Podolia Governorate, Russian Empire'; MusicBrainz area Balta < Odes'ka Oblast' < Ukraine"),
   (None, "worked in Moscow (Russia)", False, [("page", P2 + "037_r91_wpen_Alexander_Veprik.html"), ("area", AREAS, "Moscow", "Moscow")],
    "body: 'He taught at the Moscow Conservatory (1923-1941; professor from 1930; dean from 1938)'; MusicBrainz area Moscow < Russia")]),
]
COUNTRY = {"Moscow": "Russia", "Warsaw": "Poland", "Sankt-Peterburg": "Russia", "Balta": "Ukraine", "Maastricht": "Netherlands"}

# Part B: classification row 38 (Emile Wesly); the class and reason were changed in the classification table by the author.
DE = P2 + "021_r38_wpde__mile_Wesly.html"
IM = "external/sources_2026-11-30_docs/pages/050_imslp_Category_Wesly_mile.html"
MBQ = "external/sources_2026-11-30_table7/mb_queries.json"
B38_REPLACES = "the two sides give different death years"
B38 = [
 ("born in Maastricht (Netherlands)", True, [("page", DE), ("area", MAAS, "Maastricht", "Maastricht")],
  "German article: '* 1. November 1858 in Maastricht'; MusicBrainz area Maastricht < Limburg < Netherlands"),
 ("lived in Brussels and Paris", True, [("page", DE)],
  "German article: 'Komponist und Journalist, der in Brüssel und später in Paris tätig war'"),
 ("naturalised French in 1925", True, [("page", DE)], "German article: 'Am 26. Mai 1925 erhielt er die französische Staatsbürgerschaft'"),
 ("IMSLP category Belgian people", False, [("page", IM)], "the IMSLP page has the category Belgian people"),
 ("the MusicBrainz life dates 1887 to 1939 are not supported by the archived sources", False, [("page", IM), ("page", DE), ("query", MBQ)],
  "MusicBrainz gives 1887 to 1939 (mb_queries.json, composers, row 38); the IMSLP page gives 1 November 1858 to 26 March 1926 and the German "
  "article 1858 to 1926; no saved source gives 1887 or 1939 as his dates (out/checks/wesly_identity_2026-11-30.md)"),
]


def sha8(b):
    return hashlib.sha256(b).hexdigest()[:8]


def manifest_rows():
    out = {}
    for m in ["external/sources_2026-11-30_table7/manifest.csv", "external/sources_2026-11-30_table7b/manifest.csv",
              "external/sources_2026-11-30_docs/manifest.csv"]:
        for r in csv.DictReader(open(m, encoding="utf-8", newline="")):
            if r.get("saved_file"):
                out[r["saved_file"]] = r
    return out


def source(sources):
    man = manifest_rows()
    types, urls, files, times = [], [], [], []
    for s in sources:
        if s[0] == "page":
            r = man[s[1]]
            lang = r["url"].split("//")[1].split(".")[0]
            types.append("IMSLP page" if "imslp.org" in r["url"] else f"Wikipedia article ({lang})")
            urls.append(r["url"]); files.append(s[1]); times.append(r["fetched_at"])
        elif s[0] == "area":
            d = json.loads(Path(s[1]).read_text(encoding="utf-8"))
            place = next(p for p in d["places"] if p["name_as_written"] == s[2])
            ar = [a for a in place["areas"] if a["name"] == s[3] and a["country"] == COUNTRY[s[3]]]
            assert len(ar) == 1, (s, ar)
            types.append("local MusicBrainz area hierarchy")
            urls.append(f"{s[1]}, place '{s[2]}', area {ar[0]['gid']}: " + " < ".join(c["name"] for c in ar[0]["chain"]))
            files.append(s[1]); times.append(d["queried_at"])
        else:
            d = json.loads(Path(s[1]).read_text(encoding="utf-8"))
            types.append("local MusicBrainz query")
            urls.append(f"{s[1]}, composers, row 38, artist dates"); files.append(s[1]); times.append(d["queried_at"])
    j = lambda xs: "; ".join(dict.fromkeys(xs))
    return j(types), j(urls), j(files), j(times)


def rows_of(path):
    return list(csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8-sig"))))


def append(path, header, rows):
    buf = io.StringIO()
    csv.DictWriter(buf, header, lineterminator="\r\n").writerows(rows)
    text = buf.getvalue()
    assert chr(0x2014) not in text, "em dash"
    raw = path.read_bytes()
    assert raw.endswith(b"\r\n")
    path.write_bytes(raw + text.encode("utf-8"))


def part_a():
    assert sha8(SRC.read_bytes()) == "7a53b27a", f"sources table changed: {sha8(SRC.read_bytes())}"
    assert sha8(CORR.read_bytes()) == "126c02a4", f"corrections table changed: {sha8(CORR.read_bytes())}"
    src = rows_of(SRC)
    by_line = dict(enumerate(src, 2))
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    n_corr = len(rows_of(CORR)) + 1  # last line number so far
    corr_new, src_new = [], []
    for row, field, orig, corrected, files, facts in A:
        assert cls[row][field] == orig, (row, field, cls[row][field])
        corr_new.append({"source_table": CLASS_T, "row": row, "key": cls[row]["composer_name"], "field": field, "original_text": orig,
                         "corrected_text": corrected, "source_file": "; ".join(files), "decided_by": "the author", "date": DATE})
        k = n_corr + len(corr_new)
        for repl, fact, key, sources, note in facts:
            if repl is not None:
                b = by_line[repl]
                assert b["source_table"] == CLASS_T and b["row"] == str(row), (repl, b["row"])
                assert ("Key fact." in b["notes"]) == key, repl
            st, url, sv, at = source(sources)
            head = f"Author correction, validation/en/table7_author_corrections.csv line {k}; " + (f"replaces line {repl}" if repl else "added fact")
            src_new.append({"source_table": CLASS_T, "row": str(row), "key": cls[row]["composer_name"],
                            "class": f"{cls[row]['category']}, {cls[row]['confidence']}", "fact": fact, "source_type": st,
                            "source_url_or_query": url, "saved_file": sv, "fetched_at": at, "supports_judgement": "yes",
                            "notes": f"{head}. {'Key fact. ' if key else ''}{note}"})
    append(CORR, ["source_table", "row", "key", "field", "original_text", "corrected_text", "source_file", "decided_by", "date"], corr_new)
    append(SRC, FIELDS, src_new)
    print("part A:", len(corr_new), "corrections,", len(src_new), "facts")


def part_b38():
    src = rows_of(SRC)
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    r38 = cls[38]
    assert r38["composer_name"] == "Émile Wesly" and r38["category"] == "emigration or birthplace", r38
    old = [ln for ln, r in enumerate(src, 2) if r["source_table"] == CLASS_T and r["row"] == "38" and r["fact"] == B38_REPLACES]
    assert len(old) == 1, old
    new = []
    for i, (fact, key, sources, note) in enumerate(B38):
        st, url, sv, at = source(sources)
        head = ("Author correction, validation/manual_checked_vs_mb_review_r3.csv row 38 (class and reason changed by the author on "
                f"{DATE}); " + (f"replaces line {old[0]}" if i == 0 else "added fact"))
        new.append({"source_table": CLASS_T, "row": "38", "key": r38["composer_name"], "class": f"{r38['category']}, {r38['confidence']}",
                    "fact": fact, "source_type": st, "source_url_or_query": url, "saved_file": sv, "fetched_at": at,
                    "supports_judgement": "yes", "notes": f"{head}. {'Key fact. ' if key else ''}{note}"})
    append(SRC, FIELDS, new)
    print("part B38:", len(new), "facts; replaces line", old[0])


def status_by_row(rows, tab):
    import re
    base, latest, repl, corr = {}, {}, set(), []
    for ln, r in enumerate(rows, 2):
        if r["source_table"] != tab:
            continue
        m = re.match(r"(?:Recheck of line|City to country for line) (\d+)", r["notes"])
        c = re.match(r"Author correction, [^;]*; (replaces line (\d+)|added fact)", r["notes"])
        if m:
            latest[int(m.group(1))] = r
        elif c:
            if c.group(2):
                repl.add(int(c.group(2)))
            corr.append(r)
        else:
            base[ln] = r
    g = {}
    for ln, r in base.items():
        if ln not in repl:
            g.setdefault(r["row"], []).append(latest.get(ln, r))
    for r in corr:
        g.setdefault(r["row"], []).append(r)
    out = {}
    for k, v in g.items():
        s_ = [x["supports_judgement"] for x in v]
        key = [x["supports_judgement"] for x in v if "Key fact." in x["notes"]]
        out[k] = ("contradicted" if "no" in s_ else "supported" if all(x == "yes" for x in s_)
                  else "partly supported" if all(x in ("yes", "partial") for x in key) else "unsourced")
    return out


def report():
    from collections import Counter
    rows = rows_of(SRC)
    cls = {i: r for i, r in enumerate(csv.DictReader(open(CLASS_EN, encoding="utf-8-sig", newline="")), 2)}
    cl = {int(k): v for k, v in status_by_row(rows, CLASS_T).items()}
    sd = status_by_row(rows, "out/bias_chapter/giantmidi_error_side.csv")
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    c1, c2 = Counter(cl.values()), Counter(sd.values())
    L = ["# Sources for the classification behind table 7, fourth round (2026-11-30)", "",
         "Purpose A. Written by `out/checks/table7_round4_2026-11-30.py report`; computed only. Changes in this round: the author's "
         "corrections of five reasons (Korngold, Pabst, Shaporin, Shcherbachyov, Veprik; `validation/en/table7_author_corrections.csv` "
         "lines 9 to 13) and the change of classification row 38 (Emile Wesly) from uncertain to emigration or birthplace with a new "
         "reason (author's decision; `validation/en/review_reversals.csv` for the related reversal of three rejects). Third round: "
         "73 supported, 50 partly supported, 2 contradicted, 5 unsourced.", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|",
         f"| classification | {len(cl)} | " + " | ".join(str(c1[k]) for k in order) + " |",
         f"| GiantMIDI-side errors | {len(sd)} | " + " | ".join(str(c2[k]) for k in order) + " |", "",
         "| Row | Composer | Status |", "|---|---|---|"]
    for i in (7, 38, 49, 87, 88, 91):
        L.append(f"| {i} | {cls[i]['composer_name']} | {cl[i]} |")
    L += ["", "## Table 7 counts in three versions", "", "| Class | All 130 rows (table 7) | Supported only | Supported or partly supported |", "|---|---|---|---|"]
    for c in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = [i for i, r in cls.items() if r["category"] == c]
        L.append(f"| {c} | {len(rs)} | {sum(cl[i] == 'supported' for i in rs)} | {sum(cl[i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {sum(v == 'supported' for v in cl.values())} | {sum(v in ('supported', 'partly supported') for v in cl.values())} |")
    Path(f"out/checks/table7_sourcing_v4_rerun_{datetime.date.today().isoformat()}.md").write_text(chr(10).join(L) + chr(10), encoding="utf-8")
    print(dict(c1), dict(c2))


if __name__ == "__main__":
    if sys.argv[1] in ("A", "B38"):
        raise SystemExit("refused: parts A and B38 were run on 2026-11-30 and write to existing tables")
    {"report": report}[sys.argv[1]]()
