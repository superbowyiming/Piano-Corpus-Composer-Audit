"""Build the source files of 2026-11-28 from the saved responses in external/sources_2026-11-28/ only (no network)."""
import contextlib
import csv
import html
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    import bias_imslp_nationality_probe as nprobe

DIR = Path("external/sources_2026-11-28")
OUTDIR = Path(sys.argv[1]) if len(sys.argv) > 1 else None   # test folder; default = project paths
MAN = {r["file"]: r for r in csv.DictReader(open(DIR / "manifest.csv", encoding="utf-8"))}
REPORT = []


def stop(m):
    raise SystemExit("STOP: " + m)


def check(c, m):
    if not c:
        stop(m)


def rows_of(p):
    return list(csv.DictReader(io.StringIO(Path(p).read_text(encoding="utf-8-sig"))))


def retrieved(f):
    return MAN[f]["retrieved_utc"]


# ---------- M49 ----------
M49_FILE = "001_m49_overview.html"
t = (DIR / M49_FILE).read_text(encoding="utf-8")
i = t.index('id = "downloadTableEN"')
tb = t[i:t.index("</table>", i)]
trs = [[html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
       for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tb, re.S)]
hdr = trs[0]
check(hdr[3] == "Region Name" and hdr[5] == "Sub-region Name" and hdr[7] == "Intermediate Region Name" and hdr[8] == "Country or Area" and hdr[9] == "M49 Code", "M49 header")
M49 = {r[8]: {"code": r[9], "region": r[3], "sub": r[5], "inter": r[7]} for r in trs[1:]}
check(len(M49) == 248, f"M49 has {len(M49)} rows")
M49_URL = MAN[M49_FILE]["url"]


def six(m):
    return m["sub"] if m["region"] == "Americas" else m["region"]


ALIAS = {"United States": "United States of America", "United Kingdom": "United Kingdom of Great Britain and Northern Ireland",
         "Russia": "Russian Federation", "Bolivia": "Bolivia (Plurinational State of)", "Iran": "Iran (Islamic Republic of)",
         "Moldova": "Republic of Moldova", "Syria": "Syrian Arab Republic", "Venezuela": "Venezuela (Bolivarian Republic of)",
         "Vietnam": "Viet Nam", "North Korea": "Democratic People's Republic of Korea", "South Korea": "Republic of Korea",
         "Netherlands": "Netherlands (Kingdom of the)", "Türkiye": "Türkiye"}

# ---------- Wikipedia and IMSLP saved texts ----------
WIKI = {}   # title -> (text, file)
for f in sorted(MAN):
    if "_wikipedia_" in f and MAN[f]["http_status"] == "200":
        d = json.loads((DIR / f).read_text(encoding="utf-8"))
        for pg in d["query"]["pages"].values():
            WIKI[pg["title"]] = (pg["extract"], f)
check(len(WIKI) == 32, f"Wikipedia intros: {len(WIKI)}")
IMSLP = {}  # title -> (wikitext, file, redirects)
for f in sorted(MAN):
    if f.split("_", 1)[1].startswith(("imslp_category_", "imslp_work_", "imslp_person_")) and MAN[f]["http_status"] == "200":
        d = json.loads((DIR / f).read_text(encoding="utf-8"))
        IMSLP[f] = (d["parse"]["wikitext"]["*"], d["parse"]["title"], d["parse"].get("redirects") or [])


def wiki_url(title):
    return "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")


def quote_check(text, q, where):
    check(q in text, f"quote not in the saved text ({where}): {q!r}")
    check(len(q.split()) <= 30, f"quote over 30 words ({where})")
    return q


def m49_of(names):
    ms = [M49[n] for n in names]
    return ("; ".join(m["code"] for m in ms), "; ".join(sorted({m["region"] for m in ms})), "; ".join(sorted({m["sub"] for m in ms})),
            "; ".join(names), {six(m) for m in ms})


# ---------- A: region map ----------
rm = rows_of("validation/region_map.csv")
check(len(rm) == 125, "region map rows")
RM_B = {  # label: (Wikipedia title, quote, present-day M49 names or [])
    "Czechoslovakia": ("Czechoslovakia", "was a country in Central Europe. The country was bordered by Austria and Hungary to the south, Germany to the west and northwest, Poland to the northeast", ["Czechia", "Slovakia"]),
    "East Germany": ("East Germany", "East Germany, officially the German Democratic Republic (GDR), was a country in Central Europe from its formation on 7 October 1949 until its reunification with West Germany", ["Germany"]),
    "Soviet Union": ("Soviet Union", "a federal union of national republics, with the largest and most populous being the Russian Soviet Federative Socialist Republic (SFSR)", ["Russian Federation"]),
    "England": ("England", "England is a country that is part of the United Kingdom.", ["United Kingdom of Great Britain and Northern Ireland"]),
    "Scotland": ("Scotland", "is a country that is part of the United Kingdom, consisting of the northern part of the island of Great Britain", ["United Kingdom of Great Britain and Northern Ireland"]),
    "Wales": ("Wales", "is a country that is part of the United Kingdom. Located on the island of Great Britain", ["United Kingdom of Great Britain and Northern Ireland"]),
    "Northern Ireland": ("Northern Ireland", "Northern Ireland is a part of the United Kingdom in the north-east of the island of Ireland.", ["United Kingdom of Great Britain and Northern Ireland"]),
    "Flanders": ("Flanders", "is the Dutch-speaking northern part of Belgium.", ["Belgium"]),
    "Wallonie": ("Wallonia", "officially the Walloon Region (French: Région wallonne; German: Wallonische Region) is one of the three regions of Belgium", ["Belgium"]),
    "Québec": ("Quebec", "Quebec (French: Québec) is Canada's largest province by area.", ["Canada"]),
    "País Vasco": ("Basque Country (autonomous community)", "The Basque Country or Basque Autonomous Community, also officially called Euskadi, is an autonomous community in northern Spain.", ["Spain"]),
    "Galicia": ("Galicia (Spain)", "is an autonomous community of Spain and historic nationality under Spanish law.", ["Spain"]),
    "Kingdom of the Netherlands": ("Kingdom of the Netherlands", "the Kingdom itself is administered in the constituent country of the Netherlands, which comprises roughly 98% of the Kingdom's land area and population", ["Netherlands (Kingdom of the)"]),
    "Taiwan": ("Taiwan", "Taiwan, officially the Republic of China (ROC), is a country in East Asia.", []),
    "Hong Konger people": ("Hong Kong", "Hong Kong is a special administrative region of China.", ["China, Hong Kong Special Administrative Region"]),
    "Puerto Rico": ("Puerto Rico", "is a self-governing Caribbean archipelago and island organized as an unincorporated territory of the United States", ["Puerto Rico"]),
    "Curaçao": ("Curaçao", "is a constituent country within the Kingdom of the Netherlands. It is an island country located in the southern Caribbean Sea", ["Curaçao"]),
    "Isle of Man": ("Isle of Man", "is a self-governing British Crown Dependency in the Irish Sea, between Great Britain and Ireland.", ["Isle of Man"]),
    "Palestine": ("Palestine", "Palestine, officially the State of Palestine, is a country in the Southern Levant region of West Asia.", ["State of Palestine"]),
    "Friulian people": ("Friuli", "is a historical region of northeast Italy.", ["Italy"]),
    "Gascon people": ("Gascony", "was a province of the southwestern Kingdom of France", ["France"]),
    "Korean people": ("Korea", "Korea is a peninsular region in East Asia consisting of the Korean Peninsula, Jeju Island, and smaller islands.", ["Democratic People's Republic of Korea", "Republic of Korea"]),
    "Roman people": ("Ancient Rome", "the Roman civilisation from the founding of the Italian city of Rome in the 8th century BC", ["Italy"]),
    "Slovincian people": ("Slovincians", "who originated from the north western Kashubia, located in the Pomeranian Voivodeship, Poland", ["Poland"]),
}
RM_NOTES = {
    "Kingdom of the Netherlands": "The M49 table lists this state as 'Netherlands (Kingdom of the)' (528); the note in region_map.csv says it is not an M49 entry, which the saved table does not support (region unchanged).",
    "Taiwan": "Not listed in the saved M49 table; Asia by location (East Asia in the quote).",
    "Soviet Union": "Present-day country by the region_map rule (most of its territory): the Russian SFSR named in the quote, now the Russian Federation, which M49 places in Eastern Europe.",
    "Czechoslovakia": "Present-day countries Czechia and Slovakia, both M49 Eastern Europe; the quote supports the region only.",
}
check(set(RM_B) <= {r["label"] for r in rm}, "region (b) labels")
a_rows, a_mismatch, a_note_mismatch = [], [], []
for r in rm:
    lab, reg = r["label"], r["region"]
    if lab in RM_B:
        title, q, names = RM_B[lab]
        text, f = WIKI[title]
        quote_check(text, q, lab)
        if names:
            code, mreg, msub, mname, sx = m49_of(names)
            sup = "yes" if sx == {reg} else "no"
        else:
            code = mreg = msub = mname = ""
            sup = "yes" if reg == "Asia" else "no"
        if lab == "Soviet Union" or lab == "Czechoslovakia":
            sup = "yes" if sup == "yes" else sup
        a_rows.append([lab, reg, "outside knowledge", code, mreg, msub, wiki_url(title), retrieved(f), q, sup, mname, str(DIR / f).replace("\\", "/"), RM_NOTES.get(lab, "")])
    else:
        name = ALIAS.get(lab, lab)
        check(name in M49, f"mechanical label {lab!r} not found in M49 as {name!r}")
        m = M49[name]
        ok = six(m) == reg
        if not ok:
            a_mismatch.append((lab, reg, six(m)))
        nsub = r["note"].split(";")[0].replace("M49 ", "").strip()
        msubs = {m["sub"], m["inter"], f"{m['sub']}, {m['inter']}"}
        note = ""
        if nsub not in msubs:
            a_note_mismatch.append((lab, nsub, m["sub"], m["inter"]))
            note = f"The note in region_map.csv names the sub-region '{nsub}'; M49 has '{m['sub']}'" + (f" / '{m['inter']}'" if m["inter"] else "") + "."
        a_rows.append([lab, reg, "mechanical", m["code"], m["region"], m["sub"] + (f" ({m['inter']})" if m["inter"] else ""), M49_URL, retrieved(M49_FILE),
                       f"{m['region']}; {m['sub']}{'; ' + m['inter'] if m['inter'] else ''}; {name}; {m['code']}", "yes" if ok else "no", name,
                       str(DIR / M49_FILE).replace("\\", "/"), note])
if a_mismatch:
    stop(f"region mismatches: {a_mismatch}")
REGION_OF = {r["label"]: r["region"] for r in rm}
M49_OF_LABEL = {row[0]: row for row in a_rows}

# ---------- B: IMSLP category map ----------
cm = rows_of("validation/imslp_category_map.csv")
check(len(cm) == 130, "category map rows")
nmembers, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
crawl_cats = {tt.replace("Category:", "", 1) for tt, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14}


def imslp_q(fname_part, q):
    f = next(k for k in IMSLP if fname_part in k)
    quote_check(IMSLP[f][0], q, fname_part)
    return f, q


CM_B = {  # category: ("wiki", title, quote) or ("imslp", file part, quote); present-day M49 names
    "English people": ("wiki", "England", "England is a country that is part of the United Kingdom."),
    "Scottish people": ("wiki", "Scotland", "is a country that is part of the United Kingdom, consisting of the northern part of the island of Great Britain"),
    "Welsh people": ("wiki", "Wales", "is a country that is part of the United Kingdom. Located on the island of Great Britain"),
    "Flemish people": ("wiki", "Flanders", "The demonym associated with Flanders is Fleming, while the corresponding adjective is Flemish"),
    "Walloon people": ("wiki", "Wallonia", "officially the Walloon Region (French: Région wallonne; German: Wallonische Region) is one of the three regions of Belgium"),
    "Galician people": ("imslp", "imslp_category_Galician", "The following is a list of people represented on IMSLP from the region of Galicia. All people in this category are also included in the list of {{cat|Spanish people}}."),
    "Basque people": ("imslp", "imslp_category_Basque", "All are also classified as either Spanish or French, depending on which portion of the region they originated from."),
    "Bohemian people": ("wiki", "Bohemia", "is the westernmost and largest historical region of the Czech Republic."),
    "Catalan people": ("wiki", "Catalonia", "Catalonia is an autonomous community of Spain, designated as a nationality by its Statute of Autonomy."),
    "Corsican people": ("wiki", "Corsica", "Corsica is an island in the Mediterranean Sea and one of the 18 regions of France."),
    "Hawaiian people": ("wiki", "Hawaii", "is an island state of the United States, in the Pacific Ocean"),
    "Neapolitan people": ("wiki", "Kingdom of Naples", "was a state that ruled the part of the Italian Peninsula south of the Papal States between 1282 and 1816."),
    "Prussian people": ("wiki", "Prussia", "was a German state centred on the North European Plain."),
    "Sorbian people": ("wiki", "Sorbs", "are a West Slavic ethnic group indigenous to parts of Lusatia located in the German states of Saxony and Brandenburg."),
    "Soviet people": ("wiki", "Soviet Union", "a federal union of national republics, with the largest and most populous being the Russian Soviet Federative Socialist Republic (SFSR)"),
    "Transnistrian people": ("wiki", "Transnistria", "is a landlocked breakaway state internationally recognised as part of Moldova."),
    "Friulian people": ("wiki", "Friuli", "is a historical region of northeast Italy."),
    "Gascon people": ("wiki", "Gascony", "was a province of the southwestern Kingdom of France"),
    "Hong Konger people": ("wiki", "Hong Kong", "Hong Kong is a special administrative region of China."),
    "Korean people": ("wiki", "Korea", "Korea is a peninsular region in East Asia consisting of the Korean Peninsula, Jeju Island, and smaller islands."),
    "Roman people": ("imslp", "imslp_category_Roman", "The following is a list of people on IMSLP from ancient Rome."),
    "Slovincian people": ("wiki", "Slovincians", "who originated from the north western Kashubia, located in the Pomeranian Voivodeship, Poland"),
    "Curaçolean people": ("wiki", "Curaçao", "is a constituent country within the Kingdom of the Netherlands. It is an island country located in the southern Caribbean Sea"),
    "Manx people": ("wiki", "Isle of Man", "is a self-governing British Crown Dependency in the Irish Sea, between Great Britain and Ireland."),
    "Puerto Rican people": ("wiki", "Puerto Rico", "is a self-governing Caribbean archipelago and island organized as an unincorporated territory of the United States"),
    "Palestinian people": ("wiki", "Palestine", "Palestine, officially the State of Palestine, is a country in the Southern Levant region of West Asia."),
    "Taiwanese people": ("wiki", "Taiwan", "Taiwan, officially the Republic of China (ROC), is a country in East Asia."),
    "Dominican people": ("imslp", "imslp_category_Dominican", "The following is a list of people represented on IMSLP from Dominican Republic."),
    "Macedonian people": ("imslp", "imslp_category_Macedonian", "The following is a list of people represented on IMSLP from North Macedonia."),
}
CM_PRESENT = {"English people": "England", "Scottish people": "Scotland", "Welsh people": "Wales", "Flemish people": "Flanders", "Walloon people": "Wallonie",
              "Galician people": "Galicia", "Basque people": "País Vasco", "Friulian people": "Friulian people", "Gascon people": "Gascon people",
              "Hong Konger people": "Hong Konger people", "Korean people": "Korean people", "Roman people": "Roman people", "Slovincian people": "Slovincian people",
              "Curaçolean people": "Curaçao", "Manx people": "Isle of Man", "Puerto Rican people": "Puerto Rico", "Palestinian people": "Palestine",
              "Taiwanese people": "Taiwan", "Soviet people": "Soviet Union"}
CM_SUPPORT = {"Basque people": "unclear"}
CM_NOTES = {
    "Basque people": "The IMSLP category covers the whole Basque Country, including the French part; it is mapped to País Vasco, the autonomous community in Spain. No composer without an MB nationality has both Basque people and French people (CLAUDE.md, 2026-11-25), so no result changes.",
    "Hawaiian people": "Hawaii is a US state today and M49 places the United States in Northern America; Hawaii itself lies in Oceania, and composers active before 1898 belonged to the Kingdom of Hawaii.",
    "Prussian people": "Mapped to Germany as a German state; much of the former territory of Prussia is now in Poland and Russia.",
    "Catalan people": "Catalonia is in Spain; the quoted article also notes that part of the historical Principality is now in France.",
    "Soviet people": "Kept as the label Soviet Union; region by the region_map rule (the Russian SFSR, now the Russian Federation, M49 Eastern Europe).",
    "Taiwanese people": "Not listed in the saved M49 table; Asia by location.",
}
check(set(CM_B) <= {r["imslp_category"] for r in cm}, "category (b) names")
b_rows, b_missing = [], []
for r in cm:
    cat, to = r["imslp_category"], r["merged_label"]
    in_crawl = cat in crawl_cats
    if not in_crawl:
        b_missing.append(cat)
    url = "https://imslp.org/wiki/Category:" + cat.replace(" ", "_")
    region_label = CM_PRESENT.get(cat, to)
    reg = REGION_OF.get(region_label, "") if to else ""
    if cat in CM_B:
        kind, src, q = CM_B[cat]
        if kind == "wiki":
            text, f = WIKI[src]
            quote_check(text, q, cat)
            surl = wiki_url(src)
        else:
            f, q = imslp_q(src, q)
            surl = url
        mrow = M49_OF_LABEL.get(region_label)
        code, mreg, msub, mname = (mrow[3], mrow[4], mrow[5], mrow[10]) if mrow else ("", "", "", "")
        b_rows.append([cat, to or "(no nationality)", reg, "outside knowledge", code, mreg, msub, surl, retrieved(f), q, CM_SUPPORT.get(cat, "yes"),
                       mname, "yes" if in_crawl else "no", str(DIR / f).replace("\\", "/"), CM_NOTES.get(cat, "")])
    else:
        if to:
            mrow = M49_OF_LABEL[to]
            check(mrow[2] == "mechanical", f"{cat}: mapped label {to} is not a mechanical region_map row")
            code, mreg, msub, mname = mrow[3], mrow[4], mrow[5], mrow[10]
        else:
            code = mreg = msub = mname = ""
        b_rows.append([cat, to or "(no nationality)", reg, "mechanical", code, mreg, msub, url, "category present in the IMSLP crawl of 2026-11-21 (not downloaded again)",
                       "", "yes" if in_crawl else "no", mname, "yes" if in_crawl else "no", Path(nprobe.RESPONSES).resolve().relative_to(Path.cwd().resolve()).as_posix(),
                       "Rule 4: counted as no nationality." if not to else ""])
if b_missing:
    stop(f"categories not in the 2026-11-21 crawl: {b_missing}")

# ---------- C: MAESTRO roles ----------
ov = rows_of("overrides/composer_overrides.csv")
check(len(ov) == 28, "overrides rows")
C = {  # csv row: (file part, [snippets], support, note)
    2: ("imslp_work_Valse_de_l", ["=====For Piano (Liszt)=====", "|Arranger={{LinkArr|Franz|Liszt|1811|1886}}", "|File Name 1=Liszt_-_Faust_Waltz_S407.pdf"], "yes",
        "IMSLP lists Liszt's waltz as an arrangement on Gounod's page."),
    7: ("imslp_work_Moments_musicaux", ["=====For Piano (Godowsky)=====", "|File Name 1=Godowsky_-_Trans_-_Moment_Musicaux_(Schubert).pdf", "|Arranger={{LinkArr|Leopold|Godowsky|1870|1938}}"], "yes", ""),
    8: ("imslp_work_Liebesfreud", ["=====For Piano (Rachmaninoff)=====", "|File Name 1=PMLP245136-Kreisler-Rachmaninoff--Liebesfreud.pdf", "|Arranger={{LinkArr|Sergei|Rachmaninoff|1873|1943}}"], "yes", ""),
    11: (None, [], "not found", "IMSLP searches 'Horowitz Carmen' and 'Carmen Variations Horowitz' returned no work page."),
    12: ("imslp_work_Paraphrase_de_concert", ["|Work Title=Paraphrase de concert sur 'Rigoletto'", "based on the quartet \"Bella figlia dell'amore\" (Act III, No.18) from the opera {{LinkWork|Rigoletto||Verdi|Giuseppe}}"], "yes",
         "Liszt's own work page, based on Verdi."),
    13: ("imslp_work_Espa", ["====Tango (No.2)====", "=====For Piano (Godowsky)=====", "|File Name 1=Albeniz-Godowsky_Tango.pdf", "|Arranger={{LinkArr|Leopold|Godowsky|1870|1938}}"], "yes", ""),
    18: ("imslp_work_Soir", ["|Work Title=Soiree de Vienne", "Concert paraphrase on Johann Strass' Waltz-motives from ''Die Fledermaus'' and other works"], "yes", "Grünfeld's own work page."),
    19: ("imslp_work_Transcription_of_Glinka", ["====The Lark (No.10)====", "=====For Piano (Balakirev)=====", "|Arranger={{LinkArr|Mily|Balakirev|1837|1910}}"], "yes",
         "IMSLP lists Balakirev's transcription as an arrangement on Glinka's page."),
    20: ("imslp_work_Grandes", ["|Work Title=Grandes études de Paganini", "|Extra Information=[*] Based on Paganini works:", "[[Category:Pieces based on Paganini's '24 Caprices for Solo Violin', Op.1]]"], "no",
         "IMSLP gives the work its own page under Liszt, based on Paganini; the current setting has Paganini as composer and Liszt as arranger."),
    21: ("imslp_work_The_Tale_of_Tsar_Saltan", ["====Flight of the Bumblebee (Act III)====", "=====For Piano (Rachmaninoff)=====", "|Arranger={{LinkArr|Sergei|Rachmaninoff|1874|1943}}"], "yes", ""),
    22: (None, [], "not found", "IMSLP searches 'Pletnev Nutcracker' and 'Nutcracker Suite Pletnev' returned no work page."),
    23: ("imslp_work_6_Romances", ["====Cradle Song (No.1)====", "=====For Piano (Rachmaninoff)=====", "|File Name 1=PMLP44968-Tchaikovski-Rachmaninoff--Lullaby.pdf", "|Arranger={{LinkArr|Sergei|Rachmaninoff}}"], "yes", ""),
    24: ("imslp_work_Isoldens", ["=====For Piano (Liszt)=====", "|File Name 1=Liszt_-_S447_Tristan_Isoldens_Liebestod.pdf"], "yes",
         "IMSLP lists Liszt's transcription as an arrangement on Wagner's page."),
    25: ("imslp_work_Widmung", ["=====For Piano (Liszt)=====", "|File Name 1=Liszt_Schumann_Widmung.pdf"], "yes",
         "IMSLP lists Liszt's transcription as an arrangement on Schumann's page."),
    26: ("imslp_work_Polka_italienne", ["|Work Title=Polka italienne", "|Instrumentation=piano 4-hands"], "not found",
         "Rachmaninoff's original for piano 4 hands is on IMSLP; Gryaznov's arrangement is not on the page."),
    29: ("imslp_work_Flight_of_the_Bumblebee_-_Cziffra", ["====Flight of the Bumblebee (Act III)===="], "unclear",
         "The IMSLP title 'Flight of the Bumblebee - Cziffra (He, Jiaju)' redirects to Rimsky-Korsakov's opera page, which supports Rimsky-Korsakov as composer; Cziffra is not named on the page."),
}
c_rows = []
for rown, (fpart, snips, sup, note) in C.items():
    o = ov[rown - 2]
    key = o["source_key"]
    setting = f"composer_main={o['composer_main']}; arranger={o['arranger'] or '(none)'}"
    if fpart is None:
        c_rows.append([rown, key, "", setting, "", "", "", "", sup, note]); continue
    f = next(k for k in IMSLP if fpart in k)
    wt, title, redir = IMSLP[f]
    for s in snips:
        check(s in wt, f"row {rown}: snippet not in page: {s!r}")
    extra = []
    if rown in (24, 25):  # first Arranger line after the Liszt section header
        j = wt.index("=====For Piano (Liszt)=====")
        mm = re.search(r"\|Arranger=[^\n]*", wt[j:])
        check(mm and "Liszt" in mm.group(0), f"row {rown}: no Liszt arranger line")
        extra.append(mm.group(0).strip())
    if rown == 29:
        check("Cziffra" not in wt, "row 29: Cziffra is on the page")
    page = f"Page: {title}" + (f" (redirected from: {redir[0]['from']})" if redir else "")
    fields = " | ".join([page] + snips + extra)
    c_rows.append([rown, key, "", setting, "https://imslp.org/wiki/" + title.replace(" ", "_"), retrieved(f), fields, str(DIR / f).replace("\\", "/"), sup, note])
titles = {}
for r in csv.DictReader(open("raw/maestro-v3.0.0.csv", encoding="utf-8")):
    titles.setdefault(r["canonical_composer"], set()).add(r["canonical_title"])
for row in c_rows:
    row[2] = " / ".join(sorted(titles[row[1]]))
    row[1] = f"{row[1]}"

# ---------- E ----------
s1 = rows_of("validation/stage1_r3_review.csv")
check(s1[4]["key"] == "Droste-Hülshoff, Annette von" and s1[4]["evidence"] == "", "review table row 6")
master = {r["mb_gid"]: r for r in rows_of("out/stage3_composer_r3/composer_master.csv")}
e_rows = []
for fpart, fname, rowdesc, key, judg, gid in [
        ("imslp_person_Droste", "validation/stage1_r3_review.csv", "row 6", "Droste-Hülshoff, Annette von", "accept", s1[4]["mb_gid"]),
        ("imslp_person_Rossini", "validation/pbscr_new_only_judgments.csv", "row 29", "Rossini, Gioacchino", "correct", "846be3c9-5f94-46ab-97b9-531335dd3658")]:
    f = next(k for k in IMSLP if fpart in k)
    wt, title, _ = IMSLP[f]
    b = re.search(r"\|Born Year=(\d*)\|Born Month=(\d*)\|Born Day=(\d*)", wt)
    d = re.search(r"\|Died Year=(\d*)\|Died Month=(\d*)\|Died Day=(\d*)", wt)
    q = quote_check(wt, b.group(0), key) + " " + quote_check(wt, d.group(0), key)
    mb = master[gid]
    mbd = f"{mb['mb_birth_year']}-{mb['mb_death_year']}"
    sup = "yes" if (b.group(1), d.group(1)) == (mb["mb_birth_year"], mb["mb_death_year"]) else "no"
    e_rows.append([fname, rowdesc, key, judg, gid, "https://imslp.org/wiki/" + title.replace(" ", "_"), retrieved(f), q, mbd, sup, str(DIR / f).replace("\\", "/")])

# ---------- write ----------
def out(p):
    return (OUTDIR / Path(p).name) if OUTDIR else Path(p)


def write(p, header, rows):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    s = buf.getvalue()
    for ch in ("–", "—"):
        check(ch not in s, f"dash in {p}: {s[s.index(ch) - 80:s.index(ch) + 20] if ch in s else ''}")
    out(p).write_text(s, encoding="utf-8", newline="\n")
    print("wrote", out(p), len(rows), "rows")


write("validation/region_map_sources.csv",
      ["label", "region_in_map", "check_type", "m49_code", "m49_region", "m49_subregion", "source_url", "retrieved", "quote", "supports_current",
       "m49_country_or_area", "saved_file", "note"], a_rows)
write("validation/imslp_category_map_sources.csv",
      ["imslp_category", "mapped_to", "region_in_map", "check_type", "m49_code", "m49_region", "m49_subregion", "source_url", "retrieved", "quote",
       "supports_current", "m49_country_or_area", "in_imslp_crawl_2026_11_21", "saved_file", "note"], b_rows)
write("overrides/composer_overrides_sources.csv",
      ["row", "maestro_composer", "maestro_title", "current_setting", "source_url", "retrieved", "page_fields", "saved_file", "supports_current", "note"], c_rows)
write("validation/review_extra_sources.csv",
      ["file", "row", "key", "judgement", "mb_gid", "source_url", "retrieved", "quote", "mb_birth_death", "supports_current", "saved_file"], e_rows)
print("A mechanical:", sum(1 for r in a_rows if r[2] == "mechanical"), "region mismatches:", len(a_mismatch), "note sub-region differences:", a_note_mismatch)
print("A outside:", [(r[0], r[9]) for r in a_rows if r[2] != "mechanical"])
print("B:", sum(1 for r in b_rows if r[3] == "mechanical"), "mechanical,", sum(1 for r in b_rows if r[3] != "mechanical"), "outside; support:", [(r[0], r[10]) for r in b_rows if r[10] != "yes"])
print("C:", [(r[0], r[8]) for r in c_rows])
print("E:", [(r[2], r[7], r[8], r[9]) for r in e_rows])
