"""Check (Purpose A, 2026-12-04, v25) that the numbers written in the files for outside readers equal the current tables.

Run by make_release.py before release/ is rebuilt (it stops when a number differs); can be run on its own.
Computed from the current files: table 7 counts (class, confidence) from validation/en/manual_checked_vs_mb_review_r3.csv, compared with
results/table7_giantmidi_errors.csv; source support (supported, partly supported, unsourced, contradicted) of the 130 rows, of the error rows
(classification and out/bias_chapter/giantmidi_error_side.csv) and of the classes from validation/en/table7_classification_sources.csv, with
the rule of docs/METHODS.md section 4.7; the number of MAESTRO composers from results/table1_coverage.csv; Ukrainian people from table 6; the
disagreements of the merged nationality from out/bias_chapter/nationality_merged_persons.csv (v27), the matched composers and their shares from table 1, and the
birth-year coverage of section 1.1 of era_sources_coverage.md; the 1,459 comparable composers as the sum of agreements and disagreements of the nationality report, and that table 11 has no row for them.
Read: README.md, docs/PROJECT_RECORD.md (since v34), results/README.md, results/figures/README.md, docs/METHODS.md, validation/en/README.md, the summary. Text of earlier rounds is
history and is not compared: in METHODS and validation/en/README.md the paragraphs or sections that begin with "Nth round (date)" except the
last one, and the paragraph "Sources for the classification behind table 7 (2026-11-30)". Anything that looks like a support count and is not
recognised is an error, and so is a file that has lost a statement this script expects (EXPECTED_MIN).
Not checked here: the numbers drawn in figures 9 and 10 (percentages such as 23.8%, expected counts such as 360.3) are not written in these
files; out/checks/check_figures.py recomputes them from the tables. The name of the current frozen set is checked by make_release.py.

Since v28 (2026-12-04) also: every number listed in out/checks/outward_number_anchors_2026-12-04_v28.csv (the numbers of the trace
out/checks/number_trace_2026-12-04_v28.csv that could be tied to a results-table cell or to a value recomputed here, see computed()) is
compared with its source; an anchor whose sentence is gone is an error, so a reworded sentence needs its anchor row updated.
Since v29 (2026-12-04) also the numbers that describe the size of the checks (check_scale): the number of results tables, of traced
numbers, of statements of this check (counted in this run, these statements included), of numbers of the summary check (its latest
report), of frozen files checked by the probe scripts and of files in three early frozen sets.

Usage (from the project root): python out/checks/check_outward_numbers.py [--base DIR] [--data DIR]"""
import argparse
import ast
import csv
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from half_up import half_up  # noqa: E402

FILES = ["README.md", "docs/PROJECT_RECORD.md", "results/README.md", "results/figures/README.md", "docs/METHODS.md", "validation/en/README.md", "docs/supervisor_summary_2026-12-02.md"]
CLASSES = ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]
NUM = r"(\d+|none)"
# statements each file must hold at least (name of the pattern: number), so that a reworded sentence does not escape the check
EXPECTED_MIN = {
    # v34 (2026-12-06): the README was rewritten and its earlier text moved unchanged to docs/PROJECT_RECORD.md, which keeps the earlier minimums
    "README.md": {"support of the 130 rows": 1, "number of errors": 2, "MAESTRO composers": 1},
    "docs/PROJECT_RECORD.md": {"support of the 130 rows": 2, "classes": 1, "confidence of errors": 1, "support of the errors": 1, "number of errors": 2, "MAESTRO composers": 2},
    "results/README.md": {"support of the 130 rows": 2, "classes, supported only": 1, "classes, supported or partly": 1, "number of errors": 4, "MAESTRO composers": 2, "matched composers": 1},
    "results/figures/README.md": {"support of the 130 rows": 1},
    "docs/METHODS.md": {"support of the 130 rows": 3, "classes": 2, "classes, supported only": 1, "classes, supported or partly": 1, "confidence of errors": 1, "support of the errors": 2,
                        "number of errors": 5, "rows without a source": 1, "emigration, birthplace or historical": 1, "cannot be judged": 1, "MAESTRO composers": 2, "Ukrainian people": 1, "comparable": 1, "disagreements of the merged nationality": 3, "matched composers": 5, "birth years by region": 1},
    "validation/en/README.md": {"support of the 130 rows": 1, "support of the errors": 1, "number of errors": 1},
    "docs/supervisor_summary_2026-12-02.md": {"support of the 130 rows": 1, "support of the errors": 1, "number of errors": 1, "MAESTRO composers": 1},
}


def rows_of(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def status_by_row(rows, tab):
    """Same rule as make_results_figures.table7_sourcing and out/checks/table7_round4_2026-11-30.py."""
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
        s = [x["supports_judgement"] for x in v]
        key = [x["supports_judgement"] for x in v if "Key fact." in x["notes"]]
        out[k] = ("contradicted" if "no" in s else "supported" if all(x == "yes" for x in s)
                  else "partly supported" if all(x in ("yes", "partial") for x in key) else "unsourced")
    return out


def history(text, name):
    """Spans of the text that report earlier rounds."""
    if name == "docs/METHODS.md":
        starts = [(m.start(), "round" in m.group(0)) for m in re.finditer(r"(?m)^\*\*(?:Sources for the classification behind table 7 \(2026-11-30\)|\w+ round \(\d{4}-\d\d-\d\d\))", text)]
        spans = [(s, text.find("\n", s)) for s, _ in starts]
    elif name == "validation/en/README.md":
        heads = [m for m in re.finditer(r"(?m)^#{2,3} (.*)$", text)]
        spans = [(m.start(), heads[i + 1].start() if i + 1 < len(heads) else len(text)) for i, m in enumerate(heads) if re.match(r"\w+ round \(|.*[Ss]ources for the classification|.*table 7.*\(2026-11-30\)", m.group(1))]
    else:
        return []
    rounds = [s for s in spans if re.match(r"[*#\s]*\w+ round \(", text[s[0]:s[0] + 60])]
    if not rounds:
        raise SystemExit(f"STOP: no rounds found in {name}")
    last = rounds[-1]
    return [s for s in spans if s != last]


ANCHORS = "out/checks/outward_number_anchors_2026-12-07_v38.csv"  # v28: one row per traced number (where it stands, what it must equal); v34: regenerated after the README was rewritten; v37: one anchor remade after the times were removed from the dates; v38: 49 anchors added for the birth-year section of docs/METHODS.md
TRACE = "out/checks/number_trace_2026-12-04_v28.csv"  # v34: named here, because it is no longer the ANCHORS name with "number_trace" in it
DOCNUM = r"((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?)"


def computed(data):
    """Values recomputed from the project files (2026-12-04, v28), by name: int counts, or Fraction for percentages.
    Each is computed here, not written down; the anchors file says which number of which file must equal which value."""
    import contextlib
    import io
    import json
    import os
    data = Path(data).resolve()
    old_cwd, old_path = os.getcwd(), list(sys.path)
    os.chdir(data)
    sys.path.insert(0, str(data))
    try:
        from stage1_composer_alignment import is_excluded, normalize, flip_comma_name
        from stage1_r3_review import load_reviewed_map
        import stage1_composer_alignment_pbscr as pbm
        import bias_imslp_nationality_probe as nprobe
        from bias_wikidata_probe import normalize_p839
        V = {}
        pct = lambda a, b: Fraction(100 * a, b)
        im = rows_of("raw/imslp_piano_solo.csv")
        ck = Counter(r["Composer"] for r in im)
        ex = [k for k in ck if is_excluded(k)]
        V.update(imslp_rows=len(im), imslp_keys=len(ck), imslp_excl_keys=len(ex), imslp_excl_rows=sum(ck[k] for k in ex),
                 imslp_rows_kept=len(im) - sum(ck[k] for k in ex), imslp_keys_kept=len(ck) - len(ex))
        with open("raw/full_music_pieces.tsv", encoding="utf-8", newline="") as f:
            gm = list(csv.DictReader(f, delimiter="\t"))
        gk = Counter(r["surname"] + ", " + r["firstname"] for r in gm)
        gex = [k for k in gk if is_excluded(k)]
        brit = lambda k: sum(1 for r in gm if r["surname"] + ", " + r["firstname"] == k and r["nationality"] == "British")
        V.update(gm_rows=len(gm), gm_keys=len(gk), gm_excl_keys=len(gex), gm_excl_rows=sum(gk[k] for k in gex), gm_rows_kept=len(gm) - sum(gk[k] for k in gex),
                 gm_keys_kept=len(gk) - len(gex), gm_max_rows=max(gk.values()), gm_n200=sum(1 for v in gk.values() if v == 200),
                 gm_unknown_nat_pct=pct(sum(1 for r in gm if r["nationality"] == "unknown"), len(gm)), gm_unknown_birth_pct=pct(sum(1 for r in gm if r["birth"] == "unknown"), len(gm)),
                 gm_chopin_british=brit("Chopin, Frédéric"), gm_bach_british=brit("Bach, Johann Sebastian"), gm_ailau_rows=gk["Ailau, Jack"])
        with open("raw/composers_manually_checked.csv", encoding="utf-8-sig", newline="") as f:
            V["manual_rows"] = sum(1 for _ in csv.DictReader(f, delimiter="\t"))
        ma = rows_of("raw/maestro-v3.0.0.csv")
        sl = [r for r in ma if " / " in r["canonical_composer"]]
        V.update(maestro_rows=len(ma), maestro_strings=len({r["canonical_composer"] for r in ma}), maestro_slash_strings=len({r["canonical_composer"] for r in sl}), maestro_slash_rows=len(sl))
        mp = rows_of("raw/maps_mus_pieces.csv")
        bkbr = [r for r in mp if r["piece_code"].startswith(("bk", "br"))]
        V.update(maps_rows=len(mp), maps_bkbr_rows=len(bkbr), maps_bkbr_pieces=len({r["piece_code"] for r in bkbr}), smd_rows=len(rows_of("raw/SMD_files.csv")))
        pbj = json.loads(Path("raw/PBSCR_all_metadata.json").read_text(encoding="utf-8"))
        n_works, years, dated = pbm.read_source()
        V.update(pbscr_keys_raw=len(pbj), pbscr_keys=sum(1 for k in pbj if not is_excluded(normalize_p839(k))), pbscr_works=sum(n_works.values()), pbscr_works_dated=dated,
                 pbscr_keys_dated=sum(1 for k in n_works if years[k] and not is_excluded(k)), pbscr_100=sum(1 for l in open("raw/pbscr/100_class_list.txt", encoding="utf-8") if l.strip()))
        pm = rows_of("out/stage1_composer/composer_map_pbscr.csv")
        pu = [r for r in pm if r["usable_for_corpus"] == "yes"]
        V.update(pbscr_stage1_usable=sum(1 for r in pu if not r["r2_rule"]), pbscr_r3_added=sum(1 for r in pu if r["r2_rule"]), pbscr_r3_rule1=sum(1 for r in pu if r["r2_rule"] == "rule1"),
                 pbscr_r3_rule2=sum(1 for r in pu if r["r2_rule"] == "rule2"), pbscr_usable_before_review=len(pu))
        n_cmp = 0
        for name in ("composer_map_imslp.csv", "composer_map_giantmidi.csv"):
            old = {r["source_key"]: r for r in rows_of("out/stage1_composer/" + name)}
            n_cmp += sum(1 for r in pm if r["source_key"] in old and old[r["source_key"]]["override_decision"] == "")
        V["pbscr_selfcheck"] = n_cmp
        with contextlib.redirect_stdout(io.StringIO()):
            maps = {"imslp": load_reviewed_map("imslp")[0], "giantmidi": load_reviewed_map("giantmidi")[0], "manual": load_reviewed_map("manual_checked")[0], "pbscr": pbm.load_reviewed_pbscr()}
        recs = {k: m.to_dict("records") for k, m in maps.items()}
        for k, rs in recs.items():
            u = [r for r in rs if r["usable_for_corpus"] == "yes"]
            V[f"usable_{k}"] = len(u)
            mc = Counter(r["method"] for r in u)
            for meth in ("imslp_url", "imslp_url_ambiguous", "sort_name", "name", "alias", "r2_rule1", "r2_rule2"):
                V[f"method_{k}_{meth}"] = mc[meth]
            V[f"method_{k}_year_conflict"] = sum(v for m_, v in mc.items() if m_.endswith("_year_conflict"))
            V[f"method_{k}_review_accept"] = mc["r3_review_accept"] + mc["review_accept"]
        iu = {r["source_key"]: r for r in recs["imslp"] if r["usable_for_corpus"] == "yes"}
        gu = {r["source_key"]: r for r in recs["giantmidi"] if r["usable_for_corpus"] == "yes"}
        cls = Counter()
        old_methods = Counter()
        for r in recs["pbscr"]:
            k = r["source_key"]
            if is_excluded(k):
                continue
            o = iu.get(k) or gu.get(k)
            ok = r["usable_for_corpus"] == "yes"
            c = "same" if ok and o and r["mb_gid"] == o["mb_gid"] else "diff" if ok and o else "new" if ok else "old" if o else "neither"
            cls[c] += 1
            if c == "old":
                old_methods["r3" if o["method"].startswith("r2_rule") else o["method"]] += 1
        V.update(pbscr_cmp_same=cls["same"], pbscr_cmp_diff=cls["diff"], pbscr_cmp_new=cls["new"], pbscr_cmp_old=cls["old"], pbscr_old_r3=old_methods["r3"], pbscr_old_alias=old_methods["alias"])
        lk = {r["source_key"] for r in recs["imslp"]} | {r["source_key"] for r in recs["giantmidi"]}
        nb = [r["source_key"] for r in recs["pbscr"] if not is_excluded(r["source_key"]) and r["source_key"] not in lk]
        nl = {normalize(k) for k in lk}
        V.update(pbscr_in_neither=len(nb), pbscr_neither_norm=sum(1 for k in nb if normalize(k) in nl),
                 pbscr_neither_flip=sum(1 for k in nb if normalize(k) not in nl and normalize(flip_comma_name(k)) in nl))
        log = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
        mem, _, _ = nprobe.parse(log)
        cats = [t for t, m in mem[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED]
        kc = {normalize_p839(t) for c in cats for t, m in mem[c].items() if m.get("ns") == 14}
        nk = {normalize(k) for k in kc}
        pk = [normalize_p839(k) for k in pbj if not is_excluded(normalize_p839(k))]
        V.update(pbscr_cat_letter=sum(k in kc for k in pk), pbscr_cat_norm=sum(normalize(k) in nk or normalize(flip_comma_name(k)) in nk for k in pk))
        V["pbscr_cat_missed"] = V["pbscr_cat_norm"] - V["pbscr_cat_letter"]
        pr = rows_of("validation/pbscr_review.csv")
        V.update(pbscr_review_rejects=sum(1 for r in pr if r["action"] == "reject"), pbscr_review_accepts=sum(1 for r in pr if r["action"] == "accept"))
        V["pbscr_review_carried_rejects"] = V["pbscr_review_rejects"] - sum(1 for r in rows_of("validation/pbscr_new_only_judgments.csv") if r["judgement"] == "wrong")
        pj = rows_of("validation/pbscr_new_only_judgments.csv")
        pmk = {r["source_key"]: r for r in pm}
        jc = Counter(r["judgement"] for r in pj)
        V.update(pbscr_judg_rows=len(pj), pbscr_judg_correct=jc["correct"], pbscr_judg_wrong=jc["wrong"], pbscr_judg_cannot=jc["cannot judge"],
                 pbscr_judg_url=sum(1 for r in pj if pmk.get(r["key"], {}).get("method") == "imslp_url"))
        rv = rows_of("validation/stage1_r3_review.csv")
        rc = Counter((r["action"], r["source"]) for r in rv)
        V.update(review_rows=len(rv), review_rejects=sum(v for (a, _), v in rc.items() if a == "reject"), review_accepts=sum(v for (a, _), v in rc.items() if a == "accept"),
                 review_rejects_imslp=rc[("reject", "imslp")], review_rejects_giantmidi=rc[("reject", "giantmidi")], review_rejects_manual=rc[("reject", "manual_checked")])
        uj = Counter(r["judgment"] for r in rows_of("validation/en/unmatched_audit_judgments.csv"))
        V.update(unmatched_rows=sum(uj.values()), unmatched_yes=uj["yes"], unmatched_very_likely=uj["very likely"], unmatched_possible=uj["possibly"], unmatched_cannot=uj["cannot judge"])
        ws = rows_of("validation/en/web_sources_archive.csv")
        wc = Counter(r["supports_judgement"] for r in ws)
        byrow = {}
        for r in ws:
            byrow.setdefault((r["table"], r["row"]), []).append(r["supports_judgement"])
        rt = lambda t, f: sum(1 for (tt, _), v in byrow.items() if tt == t and f(v))
        RT, PT = "validation/stage1_r3_review.csv", "validation/pbscr_new_only_judgments.csv"
        V.update(web_refs=len(ws), web_urls=len({r["url"] for r in ws}), web_fetched=len({r["url"] for r in ws if r["http_status"] == "200"}),
                 web_not_fetched=len({r["url"] for r in ws if r["http_status"] != "200"}), web_yes=wc["yes"], web_partial=wc["partial"], web_unclear=wc["unclear"], web_no=wc["no"],
                 web_rows=len(byrow), web_rows_review=rt(RT, lambda v: True), web_rows_pbscr=rt(PT, lambda v: True),
                 web_allyes_review=rt(RT, lambda v: all(x == "yes" for x in v)), web_allyes_pbscr=rt(PT, lambda v: all(x == "yes" for x in v)),
                 web_key_review=rt(RT, lambda v: any(x in ("yes", "partial") for x in v)), web_key_pbscr=rt(PT, lambda v: any(x in ("yes", "partial") for x in v)))
        V["web_nokey_review"] = V["web_rows_review"] - V["web_key_review"]
        rs = rows_of("validation/region_map_sources.csv")
        rg = Counter(r["region"] for r in rows_of("validation/region_map.csv"))
        V.update(region_rows=len(rs), region_mechanical=sum(1 for r in rs if r["check_type"] == "mechanical"), region_outside=sum(1 for r in rs if r["check_type"] == "outside knowledge"),
                 region_europe=rg["Europe"], region_asia=rg["Asia"], region_latin=rg["Latin America and the Caribbean"], region_africa=rg["Africa"],
                 region_northern_america=rg["Northern America"], region_oceania=rg["Oceania"])
        ms = rows_of("out/stage3_composer_r3/composer_master.csv")
        nn = Counter(t for r in ms for t in r["nationality_note"].split("; ") if t)
        V.update(master_rows=len(ms), note_city=nn["city_to_country"], note_subdivision_to_country=nn["subdivision_to_country"], note_up=nn["city_to_country"] + nn["subdivision_to_country"],
                 note_no_country=nn["no_country"], note_subdivision=nn["subdivision"], note_historical=nn["historical_state"])
        mg = {r["mb_gid"] for r in ms}
        V["manual_not_in_master"] = len({r["mb_gid"] for r in recs["manual"] if r["usable_for_corpus"] == "yes"} - mg)
        cm = rows_of("validation/imslp_category_map.csv")
        V.update(category_map_rows=len(cm), category_map_rule1=sum(1 for r in cm if r["rule"] == "1"))
        pers = [r for r in rows_of("out/bias_chapter/nationality_merged_persons.csv") if r["名单"] == "IMSLP 钢琴曲表"]
        V.update(persons_imslp_only=sum(1 for r in pers if r["来源"] == "IMSLP"), persons_imslp_mb=sum(1 for r in pers if r["来源"] == "MB"))
        return V
    finally:
        os.chdir(old_cwd)
        sys.path[:] = old_path


def check_anchors(base, data, hist_of):
    """Each row of ANCHORS names a file, the text before a number (digits written as \\d), which occurrence, and a source:
    func (a value of computed()), cell (a cell of a results table, given by the non-numeric columns of its row and a column), or
    pct (100 x numerator / denominator from two cells of one row). The number in the file must equal the source; percentages and
    ratios with fewer decimals than the source are rounded half up from counts (half_up.py), never from a rounded cell."""
    import json
    errors, lines_out = [], []
    rows = rows_of(Path(data) / ANCHORS)
    vals = computed(data) if any(r["kind"] == "func" for r in rows) else {}
    tables = {}
    texts = {}

    def cell(ref):
        t = tables.setdefault(ref["table"], rows_of(Path(data) / ref["table"]))
        hit = [r for r in t if all(r.get(k) == v for k, v in ref["row"].items())]
        if len(hit) != 1:
            raise KeyError(f"{ref['table']}: {len(hit)} rows for {ref['row']}")
        return hit[0]

    for a in rows:
        name = a["file"]
        text = texts.setdefault(name, (base / name).read_text(encoding="utf-8-sig"))
        ms = [m for m in re.finditer(a["before"] + DOCNUM, text) if not any(x <= m.start() < y for x, y in hist_of(name, text))]
        k = int(a["occurrence"])
        if k >= len(ms):
            errors.append(f"{name}: number not found after '{a['before'][-60:]}' (occurrence {k}; the sentence was removed or reworded; update {ANCHORS})")
            continue
        m = ms[k]
        doc = m.group(1)
        dn = doc.replace(",", "").rstrip("%")
        d = len(dn.split(".")[1]) if "." in dn else 0
        ref = json.loads(a["ref"])
        try:
            if a["kind"] == "func":
                v = vals[ref["name"]]
                want = str(half_up(v, d)) if isinstance(v, Fraction) else str(v)
            elif a["kind"] == "cell":
                c = cell(ref)[ref["col"]].replace(",", "")
                cd = len(c.split(".")[1]) if "." in c else 0
                if cd != d:
                    raise KeyError(f"decimals differ ({c}); use a pct row")
                want = c
            else:
                r = cell(ref)
                num, den = Fraction(r[ref["num"]].replace(",", "")), Fraction(r[ref["den"]].replace(",", ""))
                want = str(half_up(Fraction(100) * num / den, d))
        except KeyError as e:
            errors.append(f"{name} line {text.count(chr(10), 0, m.start()) + 1}: source of '{doc}' not found ({e})")
            continue
        ok = Fraction(dn) == Fraction(want) and (d == 0 or len(want.split(".")[-1]) == d or "." not in want)
        ln = text.count("\n", 0, m.start()) + 1
        lines_out.append((name, ln, "traced number (v28)", m.group(0)[-100:].replace("|", "/"), want, "agree" if ok else "DIFFERENT"))
        if not ok:
            errors.append(f"{name} line {ln}: '{doc}' after '{a['before'][-50:]}', the source gives {want} ({a['kind']} {a['ref'][:100]})")
    return errors, lines_out


def check_scale(base, data, n_before, hist_of):
    """Numbers that describe the size of the checks (2026-12-04, v29): results tables, traced numbers, statements of this check,
    numbers of the summary check, frozen files of the probe scripts and of three early frozen sets. Each is counted from a file
    or from this run, not written down. The number of statements of this check counts these statements too."""
    data = Path(data)
    tr = rows_of(data / TRACE)
    reps = sorted((data / "out/checks").glob("supervisor_summary_numbers_*.md"))
    m = re.search(r"Checked numbers: (\d+); agree: (\d+); disagree: 0\.", reps[-1].read_text(encoding="utf-8")) if reps else None
    probe = ast.literal_eval(re.search(r"^FROZEN\s*=\s*(\{.*?\n\})", (data / "bias_imslp_nationality_probe.py").read_text(encoding="utf-8"), re.S | re.M).group(1))
    man = lambda d: len(rows_of(data / d / "MANIFEST.csv"))
    S = [  # name, pattern, value (None: the number of statements of this check, known at the end)
        ("results tables", r"\b(\d+) (?:English )?results tables", len(list((data / "results").glob("table*.csv")))),
        ("traced numbers", r"number_trace_2026-12-04_v28\.csv` \(([\d,]+) numbers", len(tr)),
        ("statements of this check", r"compares ([\d,]+) numbers and statements", None),
        ("numbers of the summary check", r"checks the (\d+) numbers of the summary", int(m.group(1)) if m and m.group(1) == m.group(2) else "no complete report"),
        ("frozen files of the probe scripts", r"check the (\d+) frozen files", len(probe)),
        ("files of a frozen set", r"copies of the (\d+) files frozen then", man("archive/frozen_2026-11-30")),
        ("files of a frozen set", r"`archive/frozen_2026-11-27/` \((\d+) files", sum(1 for x in (data / "archive/frozen_2026-11-27").iterdir() if x.is_file())),
        ("files of a frozen set", r"`archive/frozen_2026-11-29/` \((\d+) files", man("archive/frozen_2026-11-29")),
    ]
    found = []
    for name in FILES:
        text = (base / name).read_text(encoding="utf-8-sig")
        for sname, pat, want in S:
            for mm in re.finditer(pat, text):
                if not any(a <= mm.start() < b for a, b in hist_of(name, text)):
                    found.append((name, text.count("\n", 0, mm.start()) + 1, sname, mm, want))
    total = n_before + len(found)
    errors, lines_out, seen = [], [], Counter()
    for name, ln, sname, mm, want in found:
        want = total if want is None else want
        got = mm.group(1).replace(",", "")
        ok = got == str(want)
        seen[(name, sname)] += 1
        lines_out.append((name, ln, sname + " (v29)", mm.group(0)[-100:].replace("|", "/"), str(want), "agree" if ok else "DIFFERENT"))
        if not ok:
            errors.append(f"{name} line {ln}: '{mm.group(0)[:100]}' ({sname}), the current files give {want}")
    for (name, sname), n in SCALE_MIN.items():
        if seen[(name, sname)] < n:
            errors.append(f"{name}: {seen[(name, sname)]} statements of '{sname}' found, at least {n} expected (a sentence was removed or reworded)")
    return errors, lines_out


# statements of check_scale each file must hold at least (2026-12-04, v29)
SCALE_MIN = {("README.md", "results tables"): 1, ("docs/PROJECT_RECORD.md", "results tables"): 3, ("docs/METHODS.md", "traced numbers"): 1, ("docs/METHODS.md", "statements of this check"): 1,
             ("docs/METHODS.md", "numbers of the summary check"): 1, ("docs/METHODS.md", "frozen files of the probe scripts"): 1,
             ("docs/METHODS.md", "files of a frozen set"): 3}


def run(base, data=None):
    base = Path(base)
    data = Path(data) if data else base
    errors, lines_out = [], []
    cls = {str(i): r for i, r in enumerate(rows_of(data / "validation/en/manual_checked_vs_mb_review_r3.csv"), 2)}
    src = rows_of(data / "validation/en/table7_classification_sources.csv")
    st = status_by_row(src, "validation/manual_checked_vs_mb_review_r3.csv")
    sd = status_by_row(src, "out/bias_chapter/giantmidi_error_side.csv")
    side = rows_of(data / "out/bias_chapter/giantmidi_error_side.csv")
    cat = Counter(r["category"] for r in cls.values())
    conf = Counter(r["confidence"] for r in cls.values() if r["category"] == "error")
    sup = Counter(st.values())
    err = Counter(st[k] for k, r in cls.items() if r["category"] == "error")
    sds = Counter(sd.values())
    only = Counter(cls[k]["category"] for k, v in st.items() if v == "supported")
    both = Counter(cls[k]["category"] for k, v in st.items() if v in ("supported", "partly supported"))
    if set(st) != set(cls) or len(sd) != len(side) or err != sds or {r["composer_name"] for r in side} != {r["composer_name"] for r in cls.values() if r["category"] == "error"}:
        errors.append("the classification, the side table and the sources table do not cover the same rows")
    t7 = {(r["category"], r["confidence"]): r["composers"] for r in rows_of(data / "results/table7_giantmidi_errors.csv") if r["row_type"] == "count"}
    if t7 != {**{(c, ""): str(cat[c]) for c in CLASSES}, **{("error", c): str(conf[c]) for c in ("high", "medium", "low")}}:  # low is listed with 0
        errors.append(f"results/table7_giantmidi_errors.csv differs from the classification: {t7}")
    maestro = next(r for r in rows_of(data / "results/table1_coverage.csv") if r["list"].startswith("MAESTRO"))
    n_maestro = maestro["composers"]
    t6 = next(r for r in rows_of(data / "results/table6_pbscr_selection.csv") if r["imslp_nationality_category"].startswith("Ukrainian"))["selection_percent"]
    if any("1459" in str(v).replace(",", "") for r in rows_of(data / "results/table11_error_checks.csv") for v in r.values()):
        errors.append("results/table11_error_checks.csv has a row for the 1,459 comparable composers")
    rep = (data / "out/bias_chapter/nationality_comparison_r3.md").read_text(encoding="utf-8")
    sec = rep[rep.index("### 7.4"):rep.index("### 7.5")]
    comparable = sum(int(re.search(rf"\| {k} \|[^|]*\| ([\d,]+) \|", sec).group(1).replace(",", "")) for k in ("一致", "不一致"))
    # merged nationality: disagreements, recounted from the per-composer table (2026-12-04, v27; same rule as bias_nationality_merged.py)
    fig = ast.literal_eval(re.search(r"FIG_GROUP = (\{.*?\})\n", (data / "make_results_tables.py").read_text(encoding="utf-8"), re.S).group(1))
    cmap = {r["imslp_category"]: r["merged_label"] for r in rows_of(data / "validation/imslp_category_map.csv")}
    dis = {}
    for r in rows_of(data / "out/bias_chapter/nationality_merged_persons.csv"):
        mapped = {cmap[c] for c in r["IMSLP 原标签"].split("; ") if cmap.get(c)}
        if r["MB 国籍原值"] and mapped:
            d = dis.setdefault(r["名单"], [0, 0, 0])
            d[0] += 1
            d[1] += r["MB 国籍原值"] not in mapped
            d[2] += fig.get(r["MB 国籍原值"], r["MB 国籍原值"]) not in {fig.get(x, x) for x in mapped}
    D4 = [dis[k] for k in ("IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "PBSCR 元数据全集")]
    grouped = [f"{v:,}" if i % 3 < 2 else v for d in D4 for i, v in enumerate((d[2], d[0], half_up(Fraction(100 * d[2], d[0]), 2)))]
    shares = [Fraction(100 * d[2], d[0]) for d in D4[:3]]
    t1 = {r["list"]: r for r in rows_of(data / "results/table1_coverage.csv")}
    n_im, n_gm = t1["IMSLP piano list (For piano category)"], t1["GiantMIDI-Piano candidate list (re-created 2026)"]
    pb = t1["PBSCR IMSLP piano metadata"]
    com = lambda x: f"{int(x):,}"
    era = (data / "out/bias_chapter/era_sources_coverage.md").read_text(encoding="utf-8")
    sec_e = era[era.index("### 1.1 "):era.index("### 1.2 ")]
    pc = lambda reg: [re.search(r"\(([\d.]+)%\)", c).group(1) for c in next(l for l in sec_e.split("\n") if l.startswith(f"| {reg} |")).split("|")[3:7]]
    eu, la = pc("Europe"), pc("Latin America and the Caribbean")
    order = ["supported", "partly supported", "unsourced", "contradicted"]
    full = [cat[c] for c in CLASSES]
    C5 = r"error (\d+)(?: \([^)]*\))?, emigration or birthplace (\d+), historical territory (\d+), possibly a different person (\d+),? uncertain (\d+)"
    P = [  # name, pattern, expected values of its groups
        ("support of the 130 rows", rf"{NUM} (?:rows )?(?:are )?supported, {NUM} partly supported, {NUM} unsourced and {NUM} contradicted", [sup[k] for k in order]),
        ("classes, supported only", rf"supported rows only, the classes are {C5}", [only[c] for c in CLASSES]),
        ("classes", rf"(?<!the classes are ){C5}", full),
        ("classes, supported or partly", r"supported and partly supported rows, (\d+), (\d+), (\d+), (\d+) and (\d+)", [both[c] for c in CLASSES]),
        ("confidence of errors", r"high confidence (\d+), medium (\d+), low (\d+)", [conf[c] for c in ("high", "medium", "low")]),
        ("confidence of errors", r"\((\d+) high, (\d+) medium and (\d+) low confidence\)", [conf[c] for c in ("high", "medium", "low")]),
        ("support of the errors", rf"(?<!, ){NUM} (?:are )?supported and {NUM} partly supported", [err["supported"], err["partly supported"]]),
        ("support of the errors", rf"errors, {NUM} (?:are )?supported and {NUM} partly supported", [err["supported"], err["partly supported"]]),
        ("number of errors", r"\b(\d+) (?:nationality errors|GiantMIDI-side nationality errors|composers classified as error\b|classified as errors|were classified as errors)", [cat["error"]]),
        ("number of errors", r"\b(?:[Aa]ll|[Oo]f the|for each:) (\d+) (?:errors|are errors)", [cat["error"]]),
        ("number of errors", r"\b8 of the (\d+) have a category", [cat["error"]]),
        ("number of errors", r"\b(\d+) were classified as errors", [cat["error"]]),
        ("emigration, birthplace or historical", r"(\d+) emigration, birthplace or historical territory", [cat["emigration or birthplace"] + cat["historical territory"]]),
        ("cannot be judged", r"and (\d+) that cannot be judged \(\"possibly a different person\" (\d+), \"uncertain\" (\d+)\)", [cat[CLASSES[3]] + cat[CLASSES[4]], cat[CLASSES[3]], cat[CLASSES[4]]]),
        ("cannot be judged", r"\"possibly a different person\" \((\d+)\) and \"uncertain\" \((\d+)\) cannot be judged", [cat[CLASSES[3]], cat[CLASSES[4]]]),
        ("rows without a source", rf"and {NUM}(?: rows?)?(?: \([^)]*\))? lacks? a source for a key fact", [sup["unsourced"]]),
        ("MAESTRO composers", r"(?:[Aa]ll|of the) (\d+) (?:MAESTRO composers|of MAESTRO)", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO has (\d+) composers(?=: the row| instead of)", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO (\d+) composers", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO(?:: 2 of| has 2 of) (\d+) composers", [n_maestro]),
        ("MAESTRO composers", r"MAESTRO (\d+) of (\d+)", [n_maestro, n_maestro]),
        ("MAESTRO composers", r"number of MAESTRO composers \((\d+)\)", [n_maestro]),
        ("disagreements of the merged nationality", r"(\d+) of the ([\d,]+) composers with both disagree in the IMSLP piano list \(([\d.]+)%\), (\d+) of ([\d,]+) \(([\d.]+)%\) in the GiantMIDI-Piano candidate list \(2026\), (\d+) of ([\d,]+) in the GiantMIDI-Piano composer table \(([\d.]+)%\) and (\d+) of ([\d,]+) in PBSCR \(([\d.]+)%", grouped),
        ("disagreements of the merged nationality", r"the numbers are larger \((\d+), (\d+), (\d+) and (\d+)\)", [d[1] for d in D4]),
        ("disagreements of the merged nationality", r"([\d.]+) to ([\d.]+)% of persons disagree .*?\((\d+) of ([\d,]+) in the IMSLP piano list, (\d+) of ([\d,]+) in the GiantMIDI-Piano candidate list \(2026\), (\d+) of ([\d,]+) in the GiantMIDI-Piano composer table\)",
         [half_up(min(shares), 1), half_up(max(shares), 1)] + [x for d in D4[:3] for x in (d[2], f"{d[0]:,}")]),
        ("matched composers", r"Only ([\d.]+)% of IMSLP composers and ([\d.]+)% of the GiantMIDI-Piano candidate list", [n_im["matched_percent"], n_gm["matched_percent"]]),
        ("matched composers", r"\| IMSLP piano list \| ([\d,]+) \| [\d,]+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \|", [com(n_im["matched_to_musicbrainz"])]),
        ("matched composers", r"\| GiantMIDI-Piano candidate list \(2026\) \| ([\d,]+) \| [\d,]+ \| \d+ \| [\d,]+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \|", [com(n_gm["matched_to_musicbrainz"])]),
        ("matched composers", r"([\d,]+) of ([\d,]+) keys (?:are )?usable", [com(pb["matched_to_musicbrainz"]), com(pb["composers"])]),
        ("matched composers", r"of ([\d,]+) usable IMSLP matches", [com(n_im["matched_to_musicbrainz"])]),
        ("birth years by region", r"an MB birth year exists for ([\d.]+)% of the European composers but only ([\d.]+)% of those from Latin America and the Caribbean; a Wikidata birth year for ([\d.]+)% and ([\d.]+)%; an IMSLP period category for ([\d.]+)% and ([\d.]+)%",
         [eu[0], la[0], eu[3], la[3], eu[1], la[1]]),
        ("Ukrainian people", r"Ukrainian people in table 6 is (\d\.\d\d)", [t6]),
        ("comparable", r"(?:Of the|the) ([\d,]+) composers (?:with a comparable|comparable with)", [f"{comparable:,}"]),
    ]
    catch = re.compile(r"\b(?:\d+|none)\s+(?:rows\s+)?(?:are\s+|is\s+)?(?:partly\s+)?(?:supported|unsourced|contradicted)\b|\berror \d+,|emigration or birthplace \d+")
    old44 = ("as written", "before 2026-11-29", "instead of 44", "at the time", "the report of 2026-11-22 had 44", "MAESTRO 44. The reports are the versions of")
    for name in FILES:
        text = (base / name).read_text(encoding="utf-8-sig")
        hist = history(text, name)
        in_hist = lambda p: any(a <= p < b for a, b in hist)
        line = lambda p: text.count("\n", 0, p) + 1
        covered, seen = [], Counter()
        for pname, pat, want in P:
            for m in re.finditer(pat, text):
                if in_hist(m.start()):
                    continue
                if pname == "classes" and "supported rows only" in text[max(0, m.start() - 60):m.start()]:
                    continue
                if pname == "support of the errors" and any(a <= m.start() < b for a, b in covered):
                    continue
                got = [g.replace("none", "0") for g in m.groups()]
                ok = got == [str(x) for x in want]
                covered.append(m.span())
                seen[pname] += 1
                lines_out.append((name, line(m.start()), pname, m.group(0).replace("|", "/")[:150], ", ".join(str(x) for x in want), "agree" if ok else "DIFFERENT"))
                if not ok:
                    errors.append(f"{name} line {line(m.start())}: '{m.group(0)[:120]}' ({pname}), the current files give {want}")
        for m in catch.finditer(text):
            if not in_hist(m.start()) and not any(a <= m.start() < b for a, b in covered):
                errors.append(f"{name} line {line(m.start())}: '{text[max(0, m.start() - 40):m.end() + 40]}' looks like a table 7 count and is not recognised by this check")
        for m in re.finditer(r"\b44\b", text):
            near = text[max(0, m.start() - 90):m.end() + 90]
            if "MAESTRO" in near and not any(k in near for k in old44):
                errors.append(f"{name} line {line(m.start())}: MAESTRO with 44 composers: '{near}'")
        for k, n in EXPECTED_MIN[name].items():
            if seen[k] < n:
                errors.append(f"{name}: {seen[k]} statements of '{k}' found, at least {n} expected (a sentence was removed or reworded)")
    spans = {}
    hist_of = lambda name, text: spans.setdefault(name, history(text, name))
    a_err, a_lines = check_anchors(base, data, hist_of)
    s_err, s_lines = check_scale(base, data, len(lines_out) + len(a_lines), hist_of)
    return errors + a_err + s_err, lines_out + a_lines + s_lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=".", help="folder of the text files to check")
    ap.add_argument("--data", default=None, help="folder of the tables and data (default: --base); used by the test of v28")
    a = ap.parse_args()
    errors, lines_out = run(a.base, a.data)
    for e in errors:
        print("DIFFERENT:", e)
    print(f"{len(lines_out)} statements compared, {len(errors)} problems")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
