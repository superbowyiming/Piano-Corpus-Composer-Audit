"""Build validation/en/maps_prefixes_sources.csv from the saved Wayback copies of piano-midi.de
(external/sources_2026-11-28/maps_wayback/) and the MIDI check of the previous round (kept as columns).
Reads saved files only; no network. Stops on any mismatch."""
import csv
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import parse_wayback as pw  # noqa: E402

DIR = pw.DIR
OUT = Path("validation/en/maps_prefixes_sources.csv")
PREFIXES = Path("validation/en/maps_prefixes.csv")
# the version of OUT written by the MIDI round (before this round), kept unchanged in the backup
BEFORE = Path("archive/maps_wayback_pre_2026-11-28/maps_prefixes_sources.csv")
CDX_FORMAT0 = "http://piano-midi.de/midis/format0/chpn-p11-format0.mid"


def stop(msg):
    raise SystemExit("STOP: " + msg)


def fold(s):
    s = s.replace("ü", "ue").replace("Ü", "Ue")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def page_text(name):
    return pw.clean((DIR / name).read_bytes().decode("utf-8", errors="replace"))


def main():
    with open(DIR / "manifest.csv", encoding="utf-8", newline="") as f:
        man = list(csv.DictReader(f))
    pages = [r for r in man if r["http_status"] == "200" and r["file"].endswith(".html")]
    links = {}
    for r in pages:
        raw = (DIR / r["file"]).read_bytes().decode("utf-8", errors="replace")
        big = [pw.clean(m) for m in re.findall(r'<TD CLASS="big"[^>]*>(.*?)</TD>', raw, re.S | re.I)]
        for e in pw.parse(raw):
            if not e["composer"]:
                e["composer"] = big[0] if big else ""
            e.update(page_file=r["file"], final_url=r["final_url"])
            links.setdefault(Path(e["href"]).name, []).append(e)
    cdx = [r for r in man if "cdx_midis_missing" in r["file"]]
    if len(cdx) != 1:
        stop("CDX file of missing names not found")
    cdx_rows = json.loads((DIR / cdx[0]["file"]).read_bytes())
    cdx_hit = [x for x in cdx_rows[1:] if x[1] == CDX_FORMAT0]
    if len(cdx_hit) != 1:
        stop("chpn-p11-format0 not in the saved CDX listing")

    with open(PREFIXES, encoding="utf-8-sig", newline="") as f:
        pref = list(csv.DictReader(f))
    with open(BEFORE, encoding="utf-8-sig", newline="") as f:
        old = {r["prefix"]: r for r in csv.DictReader(f)}
    if len(pref) != 27 or set(old) != {p["prefix"] for p in pref}:
        stop("prefix sets differ")

    rows, wordmax = [], 0
    for p in pref:
        pr, cur = p["prefix"], p["suggested_composer"]
        codes = p["piece_codes"].split(";")
        found, missing, pieces, urls, comps = [], [], [], [], []
        for c in codes:
            es = sorted(links.get(c + ".mid", []), key=lambda e: e["page_file"])
            # prefer the 2008 pages; the 2000 Chopin page only where the 2008 pages do not have the file
            es08 = [e for e in es if "2000" not in e["page_file"]] or es
            if not es08:
                missing.append(c)
                continue
            e = es08[0]
            found.append(c)
            comps.append(e["composer"])
            pieces.append(f"{c}.mid = {e['work']} / {e['part']}" if e["work"] else f"{c}.mid = {e['part']}")
            if e["final_url"] not in urls:
                urls.append(e["final_url"])
        note_extra = []
        if "chpn-p11-format0" in missing:
            missing.remove("chpn-p11-format0")
            found.append("chpn-p11-format0")
            pieces.append(f"chpn-p11-format0.mid = no page; the saved CDX listing has {cdx_hit[0][1]} at {cdx_hit[0][0]}")
            note_extra.append("chpn-p11-format0 is on no saved page; the saved Wayback CDX listing records the file under midis/format0/ "
                              f"(timestamp {cdx_hit[0][0]}); out/bias_chapter/new_corpora_step2.md (B.2) found its note list to be the same piece as chpn-p11, which is on the Chopin page.")
        first = next((x for x in pieces if "no page" not in x), "")
        cand = [e for c in found for e in links.get(c + ".mid", []) if c != "chpn-p11-format0"]
        e0 = next((e for e in cand if "2000" not in e["page_file"]), cand[0])
        heads = sorted(set(comps))
        if pr == "bk":
            quote = " | ".join(sorted({e["work"].split(":")[0] for c in found for e in links[c + ".mid"]}))
            quote = "Christmas: " + quote
        else:
            quote = f"{e0['composer']}: {e0['work']}, {e0['part']}" if e0["work"] else f"{e0['composer']}: {e0['part']}"
        nw = len(quote.split())
        wordmax = max(wordmax, nw)
        if nw > 30:
            stop(f"{pr}: quote has {nw} words")
        # every quoted fragment must be in the saved page text
        for frag in [x.strip() for x in re.split(r" \| |: |, ", quote) if x.strip()]:
            if not any(frag in page_text(f) for f in {e["page_file"] for c in found for e in links.get(c + ".mid", [])}):
                stop(f"{pr}: fragment {frag!r} not in the saved page")
        if missing:
            supports = "not found" if not found else "partly found"
            stop(f"{pr}: codes not found {missing}")
        if not cur:
            supports = "not assigned"
        else:
            sur = fold(cur.split()[-1])
            supports = "yes" if all(sur in fold(h) for h in heads) else "no"
        note = old[pr]["note"]
        if pr == "bk":
            note_extra.append("On the archived Christmas page (xmas.htm) the five files are five pieces by five composers, named on the page as "
                              "Heinrich Lichner, Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange (see pieces_on_page); "
                              "the page does not say what bk stands for.")
        if pr == "br":
            note_extra.append("On the archived Brahms page the three files are Nos. 2, 5 and 6 (Intermezzo) of 7 Fantasia, Opus 116 by Brahms.")
        if any("2000" in e["page_file"] for c in found for e in links.get(c + ".mid", []) if c == "chpn-e01"):
            note_extra.append("chpn-e01 is not on the 2008 Chopin page (it lists chpn_op10_e01 instead); it is on the archived Chopin page of "
                              "2000 as Etude Op. 10, No.1.")
            if "chpn-e01" in found:
                pass
        rows.append([pr, cur or "not assigned", "; ".join(urls), quote, supports, ";".join(found), ";".join(missing),
                     "; ".join(pieces), old[pr]["meta_event_text"], old[pr]["source"], old[pr]["n_mid_files"],
                     " ".join([note] + note_extra)])
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["prefix", "current_assignment", "source", "quote", "supports_current", "codes_found", "codes_not_found",
                    "pieces_on_page", "meta_event_text", "midi_source", "n_mid_files", "note"])
        w.writerows(rows)
    t = OUT.read_text(encoding="utf-8-sig")
    if "\u2014" in t or "\u2013" in t:
        stop("dash in output")
    print(len(rows), "rows; longest quote", wordmax, "words")
    for r in rows:
        print(r[0], "|", r[1], "|", r[4], "|", r[3], "|", r[2])


if __name__ == "__main__":
    main()
