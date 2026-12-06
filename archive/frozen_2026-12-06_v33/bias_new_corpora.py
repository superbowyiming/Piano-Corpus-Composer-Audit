"""三个新语料库：SMD、MAPS（MUS 子集）、PBSCR（用途 A：会议报告的语料库偏差分析）。

只读：raw/SMD_files.csv、raw/maps_mus_pieces.csv、raw/PBSCR_all_metadata.json、r3 对照表（经复核修正表）、
MAESTRO 对照表、composer_master.csv、前几轮存盘的 IMSLP 国籍分类和时期分类成员名单，
以及本地 MB 数据库（只读连接，只查 MB 作曲家的 IMSLP 链接）。不联网，不改任何现有文件。

SMD、MAPS 的 MB 作曲家是 Claude 给的建议，全部待核对；MAPS 前缀对照是推测（raw/ 里没有 MAPS 说明文件）。
输出：out/bias_chapter/new_corpora.md 和 out/bias_chapter/new_corpora/ 下的 CSV。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import psycopg2

import bias_imslp_nationality_full as full
import bias_imslp_nationality_probe as nprobe
from bias_unmatched_check import md_table
from bias_wikidata_probe import normalize_p839
from stage1_composer_alignment import DB_CONFIG, is_excluded
from stage1_r3_review import load_reviewed_map

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "out" / "bias_chapter" / "new_corpora"
REPORT = BASE / "out" / "bias_chapter" / "new_corpora.md"  # the report of 2026-11-23, read by make_results_tables.py; not overwritten (2026-12-03, v20)
DEFAULT_OUT = BASE / "out" / "checks" / f"new_corpora_{datetime.now():%Y-%m-%d}.md"
DEFAULT_DIR = BASE / "out" / "checks" / f"new_corpora_{datetime.now():%Y-%m-%d}"
MASTER = BASE / "out" / "stage3_composer_r3" / "composer_master.csv"
MAESTRO_MAP = BASE / "out" / "stage1_composer" / "composer_map_maestro.csv"
RAW = {"SMD": "raw/SMD_files.csv", "MAPS": "raw/maps_mus_pieces.csv", "PBSCR": "raw/PBSCR_all_metadata.json"}
RAW_SHA = {"SMD": "86aba93c", "MAPS": "7dd0d6a8", "PBSCR": "cc32a24d"}
REF = {"SMD": "50 行", "MAPS": "270 行、piece_code 160 个、piano_code 9 个", "PBSCR": "3,729 个作曲家 key、17,785 首作品"}
FROZEN = full.FROZEN
# 2026-12-03 (v20): this script's own list of the files it reads, with the fingerprints it expects (raw/: RAW_SHA). The 14 files of
# bias_imslp_nationality_full.FROZEN (2026-11-21) are only checked not to change during the run.
EXPECTED_INPUTS = {
    "validation/stage1_r3_review.csv": "0873bc2d",  # 076255a0 before 0aaca5d (2026-12-01, Wesly reversal)
    "stage1_r3_review.py": "8ee53f4b",  # 36a2b040 before 0aaca5d
    "out/stage3_composer_r3/composer_master.csv": "1c9c6b27",  # acaf0568 before 00224e5, 8688f7e and 0aaca5d
    "out/stage1_composer/composer_map_imslp_r3.csv": "9156533d",
    "out/stage1_composer/composer_map_giantmidi_r3.csv": "f7c38c42",
    # read before without a fingerprint check
    "out/stage1_composer/composer_map_maestro.csv": "fc7ae104",
    "out/stage1_composer/composer_map_imslp_r2.csv": "ba54bb29",
    "out/stage1_composer/composer_map_giantmidi_r2.csv": "d3ab8d0c",
    "out/bias_chapter/imslp_nationality_probe/responses.json": "a3f498a6",
    "out/bias_chapter/imslp_period_probe/responses.json": "73c5f137",
    "bias_imslp_nationality_full.py": "d7a106e1",
    "bias_imslp_nationality_probe.py": "bc4f8c6d",
    "bias_unmatched_check.py": "98b2a895",
    "bias_wikidata_probe.py": "ac8d2847",
    "stage1_composer_alignment.py": "d466e8b8",
}
MB_REPLICATION_SEQUENCE = 190240  # the local MusicBrainz database (2026-11-04)

NAME = {"SMD": "SMD", "MAPS": "MAPS（MUS 子集）", "PBSCR": "PBSCR 元数据全集"}
UNIT = {"SMD": "演奏文件", "MAPS": "录音", "PBSCR": "作品"}
SRC_MB = "MB 国籍（nationality_approx）"
SRC_BY = "MB 出生年"
SRC_IM = "IMSLP 国籍分类"
SRC_PER = "IMSLP 时期分类"
GROUPS = ["1600 年以前"] + [f"{y}-{y + 49}" for y in range(1600, 2000, 50)] + ["2000 年及以后"]
WAIT = "待核对"

# SMD：文件名第一个下划线前的作曲家写法 -> (建议的 MB 作曲家名 mb_name_latin, 配对依据)
SMD_SUGGEST = {
    "Bach": ("Johann Sebastian Bach", "同姓；文件名里有 BWV（J. S. Bach 的目录号）；MAESTRO 对照表有这一位"),
    "Bartok": ("Béla Bartók", "同姓（文件名没有重音）；文件名里有 SZ（Sz.，Bartók 的目录号）；composer_master.csv 里有这一位"),
    "Beethoven": ("Ludwig van Beethoven", "同姓；文件名里有 Op.、WoO；MAESTRO 对照表有这一位"),
    "Brahms": ("Johannes Brahms", "同姓；MAESTRO 对照表有这一位"),
    "Chopin": ("Frédéric Chopin", "同姓；MAESTRO 对照表有这一位"),
    "Haydn": ("Joseph Haydn", "同姓；文件名里有 Hob（Joseph Haydn 的目录号）；MAESTRO 对照表有这一位"),
    "Liszt": ("Franz Liszt", "同姓；MAESTRO 对照表有这一位"),
    "Mozart": ("Wolfgang Amadeus Mozart", "同姓；文件名里有 KV（W. A. Mozart 的目录号）；MAESTRO 对照表有这一位"),
    "Rachmaninoff": ("Sergei Rachmaninoff", "同姓；MAESTRO 对照表有这一位"),
    "Rachmaninov": ("Sergei Rachmaninoff", "拼法不同（Rachmaninov / Rachmaninoff）；Op.39 是 Rachmaninoff 的《音画练习曲》作品号；MAESTRO 对照表有这一位"),
    "Ravel": ("Maurice Ravel", "同姓；曲名 Jeux d'eau、Valses nobles et sentimentales 是 Ravel 的；composer_master.csv 里有这一位"),
    "Skryabin": ("Alexander Scriabin", "拼法不同（Skryabin / Scriabin）；MAESTRO 对照表有这一位"),
}

# MAPS：piece_code 的字母前缀 -> (建议的作曲家 mb_name_latin 或 None, 依据, 把握程度)。全部是推测。
# 2026-11-29 (author's decision): br and bk are assigned. A value may now hold a list of composers instead of one
# mb_name_latin: each item is a dict with key (the person key in out/bias_chapter/nationality_merged_persons.csv),
# mb_gid (full MusicBrainz id, or "" if there is none) and imslp_key (the IMSLP category key from the archived IMSLP page,
# used for IMSLP categories when the MusicBrainz entry has no IMSLP link, or "" if there is none). The other prefixes keep
# one mb_name_latin and give the same results as before. Sources: validation/en/maps_prefixes_sources.csv; reasoning
# record: validation/en/maps_br_bk_identification_log.md. Since 2026-12-03 (v20) bias_new_corpora.py and
# bias_new_corpora_step2.py read both forms (maps_by_code); their reports of 2026-11-23 and 2026-11-24 are not overwritten.
MAPS_PREFIX = {
    "alb": ("Isaac Albéniz", "推测：alb 像 Albéniz；alb_esp、alb_se 像《西班牙》Op.165、《西班牙组曲》", "中"),
    "appass": ("Ludwig van Beethoven", "推测：appass 像 Appassionata（Beethoven Op.57）", "中"),
    "bach": ("Johann Sebastian Bach", "推测：bach_846、847、850 对得上 BWV 846、847、850", "高"),
    "bk": ([{"key": "bk: Lichner, Heinrich", "mb_gid": "e3877cf0-6855-41cf-85b2-fcbac3780552", "imslp_key": "Lichner, Heinrich"},
            {"key": "bk: Keller, Ferd. (unidentified)", "mb_gid": "", "imslp_key": ""},
            {"key": "bk: Leonard, Robert", "mb_gid": "45888e35-611f-4968-9c6b-b9255b7247da", "imslp_key": "Leonard, Robert"},
            {"key": "bk: Heller, Max Paul", "mb_gid": "", "imslp_key": "Heller, Max Paul"},
            {"key": "bk: Lange, Gustav", "mb_gid": "e901439c-78ea-4674-bbe7-462492de9a08", "imslp_key": "Lange, Gustav"}],
           "archived piano-midi.de page xmas.htm (Wayback 20080914153549): bk_xmas1 to bk_xmas5 are five pieces by Heinrich Lichner, "
           "Ferd. Keller, Robert Leonard, M. P. Heller and Gustav Lange; confirmed by the author 2026-11-29 (Keller unidentified)", "中"),
    "bor": ("Alexander Borodin", "推测：bor_ps 像 Borodin《小组曲》（Petite Suite）", "中"),
    "br": ([{"key": "br", "mb_gid": "c70d12a2-24fe-4f83-a6e6-57d84f8efb51", "imslp_key": "Brahms, Johannes"}],
           "archived piano-midi.de page brahms.htm (Wayback 20080407194246): br_im2, br_im5, br_im6 are Nos. 2, 5 and 6 of "
           "7 Fantasia, Opus 116 by Brahms; confirmed by the author 2026-11-29", "高"),
    "burg": ("Friedrich Burgmüller", "推测：burg_perlen、burg_quelle 像 Burgmüller 练习曲的曲名（Les perles、La source）；"
             "Burgmüller 有 Friedrich、Norbert 两位，按常见的钢琴教学曲推成 Friedrich", "中"),
    "chp": ("Frédéric Chopin", "推测：chp_op18、op31 对得上 Chopin 的作品号", "高"),
    "chpn": ("Frédéric Chopin", "推测：chpn-p 像 Op.28 前奏曲，chpn_op10、op25 等是 Chopin 的作品号", "高"),
    "deb": ("Claude Debussy", "推测：deb_clai、deb_menu、deb_pass 像 Clair de lune、Menuet、Passepied（《贝加莫组曲》）", "高"),
    "gra": ("Enrique Granados", "推测：gra_esp 像 Granados《西班牙舞曲》", "中"),
    "grieg": ("Edvard Grieg", "推测：前缀就是姓", "高"),
    "hay": ("Joseph Haydn", "推测：hay 像 Haydn；hay_40_1 是哪一首不确定", "中"),
    "liz": ("Franz Liszt", "推测：liz_et、liz_rhap 像 Liszt 的练习曲和匈牙利狂想曲", "高"),
    "mendel": ("Felix Mendelssohn", "推测：mendel_op62、op53 对得上 Felix Mendelssohn《无词歌》Op.62、Op.53", "高"),
    "mond": ("Ludwig van Beethoven", "推测：mond 像 Mondschein（《月光》Op.27 No.2），1 到 3 像乐章", "中"),
    "mos": ("Moritz Moszkowski", "推测：mos_op36_6 像 Moszkowski Op.36", "中"),
    "muss": ("Modest Mussorgsky", "推测：muss 像 Mussorgsky；1 到 5 是哪几首不知道", "中"),
    "mz": ("Wolfgang Amadeus Mozart", "推测：mz_311、330 到 333、545、570 对得上 Mozart 的 K. 号", "高"),
    "pathetique": ("Ludwig van Beethoven", "推测：Pathétique（Beethoven Op.13）", "高"),
    "schu": ("Franz Schubert", "推测：schu_143 像 Schubert 奏鸣曲 Op.143（D 784）；schu 也可能指 Schumann", "中"),
    "schub": ("Franz Schubert", "推测：schub_d760、d960 对得上 Schubert 的 D 号", "高"),
    "schuim": ("Franz Schubert", "推测：schuim 像 Schubert 即兴曲（Impromptus）", "中"),
    "schumm": ("Franz Schubert", "推测：schumm 像 Schubert《音乐的瞬间》（Moments musicaux）", "中"),
    "scn": ("Robert Schumann", "推测：scn15、scn16 像 Schumann Op.15（《童年情景》）、Op.16（《克莱斯勒偶记》）", "中"),
    "ty": ("Pyotr Ilyich Tchaikovsky", "推测：ty_ 后面是德语月份名，像 Tchaikovsky《四季》", "中"),
    "waldstein": ("Ludwig van Beethoven", "推测：Waldstein 奏鸣曲（Beethoven Op.53）", "高"),
}
MAPS_DUP_HINT = {("chpn-e01", "chpn_op10_e01"): "两个都像 Chopin Op.10 No.1（推测）"}


def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def stop(msg: str) -> None:
    print("停止：" + msg)
    sys.exit(1)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


def pct(a: float, b: float) -> str:
    return f"{a / b * 100:.2f}%" if b else "n/a"


def num(x: float) -> str:
    return f"{x:,.2f}" if abs(x - round(x)) > 1e-9 else f"{int(round(x)):,}"


def group_of(y: str) -> str:
    if not y:
        return ""
    y = int(y)
    if y < 1600:
        return GROUPS[0]
    if y >= 2000:
        return GROUPS[-1]
    lo = 1600 + (y - 1600) // 50 * 50
    return f"{lo}-{lo + 49}"


def maps_prefix(code: str) -> str:
    m = re.match(r"[a-z]+", code)
    return m.group(0) if m else ""


def maps_label(p: str) -> str:
    v = MAPS_PREFIX[p][0]
    return "；".join(e["key"] for e in v) if isinstance(v, list) else (v or "")


def maps_by_code(maps: list[dict], gid_of) -> dict[str, dict | None]:
    """piece_code -> composer (pid: the MB id, or the person key if there is none; gid; name; imslp_key), None if not assigned.
    A list of one composer takes every code of the prefix; a longer list has one composer per code, in the order of the codes."""
    codes: dict[str, set] = defaultdict(set)
    for r in maps:
        codes[maps_prefix(r["piece_code"])].add(r["piece_code"])
    out: dict[str, dict | None] = {}
    for p, cs in codes.items():
        v, _, conf = MAPS_PREFIX[p]
        if isinstance(v, list):
            check(len(v) in (1, len(cs)), f"前缀 {p} 有 {len(cs)} 个 piece_code，但列了 {len(v)} 位")
            for i, c in enumerate(sorted(cs)):
                e = v[0] if len(v) == 1 else v[i]
                out[c] = dict(pid=e["mb_gid"] or e["key"], gid=e["mb_gid"], name=e["key"], imslp_key=e["imslp_key"])
        elif conf == WAIT or v is None:
            out.update({c: None for c in cs})
        else:
            out.update({c: dict(pid=gid_of(v), gid=gid_of(v), name=v, imslp_key="") for c in cs})
    return out


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--out-dir", default=str(DEFAULT_DIR))
    args = ap.parse_args()
    check(Path(args.out).resolve() != REPORT.resolve() and Path(args.out_dir).resolve() != OUT_DIR.resolve(), "不覆盖原报告和原 CSV，请用别的 --out、--out-dir")
    out_dir = Path(args.out_dir)
    run_at = datetime.now()

    # ---- A
    before = {p: sha8(BASE / p) for p in FROZEN}
    inputs = {p: sha8(BASE / p) for p in EXPECTED_INPUTS}
    check(inputs == EXPECTED_INPUTS, f"输入文件的指纹不对：{ {p: v for p, v in inputs.items() if v != EXPECTED_INPUTS[p]} }")
    raw_sha = {s: sha8(BASE / p) for s, p in RAW.items()}
    check(raw_sha == RAW_SHA, f"三个原始文件的指纹变了：{raw_sha}")

    # ---- B inventory
    inv = {}
    with open(BASE / RAW["SMD"], encoding="utf-8-sig", newline="") as f:
        smd = list(csv.DictReader(f))
    inv["SMD"] = dict(cols=list(smd[0].keys()), n=f"{len(smd):,} 行")
    with open(BASE / RAW["MAPS"], encoding="utf-8-sig", newline="") as f:
        maps = list(csv.DictReader(f))
    n_pc = len({r["piece_code"] for r in maps})
    n_pn = len({r["piano_code"] for r in maps})
    inv["MAPS"] = dict(cols=list(maps[0].keys()),
                       n=f"{len(maps):,} 行、piece_code {n_pc} 个、piano_code {n_pn} 个、zip_name {len({r['zip_name'] for r in maps})} 个")
    pb = json.loads((BASE / RAW["PBSCR"]).read_text(encoding="utf-8"))
    check(isinstance(pb, dict), "PBSCR 不是按作曲家 key 分组的字典")
    n_works = sum(len(v) for v in pb.values())
    fields = Counter(fk for v in pb.values() for w in v.values() for fk in w)
    inv["PBSCR"] = dict(cols=[f"{k}（{c:,}）" for k, c in fields.most_common()],
                        n=f"{len(pb):,} 个作曲家 key、{n_works:,} 首作品")
    bad_prefix = sum(1 for v in pb.values() for w in v.values() if not str(w.get("bootleg_path", "")).startswith("imslp_bootleg_dir-v1.1/"))
    pb_dir = (BASE / RAW["PBSCR"]).parent
    siblings = sorted((p.name, p.stat().st_size) for p in pb_dir.iterdir() if p.is_file() and p.name != Path(RAW["PBSCR"]).name)
    label_like = [n for n, _ in siblings if re.search(r"label|composer.?class|9.?composer|100.?composer|split|train|test", n, re.I)]

    # ---- shared data
    master = pd.read_csv(MASTER, dtype=str, keep_default_na=False)
    by_name = master.groupby("mb_name_latin")["mb_gid"].apply(list).to_dict()
    mrow = master.set_index("mb_gid")

    def gid_of(name: str) -> str:
        gs = by_name.get(name, [])
        check(len(gs) == 1, f"composer_master.csv 里 mb_name_latin = {name} 不是正好一位：{gs}")
        return gs[0]

    maestro = pd.read_csv(MAESTRO_MAP, dtype=str, keep_default_na=False)
    maestro_gids = set(maestro.loc[maestro["usable_for_corpus"] == "yes", "mb_gid"])

    nlog = json.loads(nprobe.RESPONSES.read_text(encoding="utf-8"))
    nmembers, _, _ = nprobe.parse(nlog)
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, f"IMSLP 国籍分类不是 130 个：{len(nat_cats)}")
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    key_uncl = {normalize_p839(t) for t, m in nmembers[nprobe.UNCLASSIFIED].items() if m.get("ns") == 14}
    plog = json.loads(full.RESPONSES.read_text(encoding="utf-8"))
    pmembers, _, _ = nprobe.parse(plog)
    psub = [t for t, m in pmembers[full.PERIOD_ROOT].items() if m.get("ns") == 14]
    periods = full.match_periods(psub)
    check(bool(periods), "IMSLP 时期分类不是预期的 8 个")
    period_names = [full.short_cat(c) for c in periods]
    key_periods: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmembers[c].items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(full.short_cat(c))

    # ---- C1 SMD
    smd_comp = Counter(r["文件名"].split("_", 1)[0] for r in smd)
    check(set(smd_comp) <= set(SMD_SUGGEST), f"SMD 有没准备建议的作曲家写法：{set(smd_comp) - set(SMD_SUGGEST)}")
    smd_people = {}  # gid -> list of spellings
    for sp in smd_comp:
        smd_people.setdefault(gid_of(SMD_SUGGEST[sp][0]), []).append(sp)
    smd_merge = {g: sps for g, sps in smd_people.items() if len(sps) > 1}

    # ---- C2 MAPS
    pfx_rows = Counter()
    pfx_codes: dict[str, set] = defaultdict(set)
    for r in maps:
        p = maps_prefix(r["piece_code"])
        pfx_rows[p] += 1
        pfx_codes[p].add(r["piece_code"])
    check(set(pfx_codes) <= set(MAPS_PREFIX), f"MAPS 有没准备对照的前缀：{set(pfx_codes) - set(MAPS_PREFIX)}")
    codes = sorted({r["piece_code"] for r in maps})
    dups = []
    for c in codes:
        for d in codes:
            if d != c and d.startswith(c) and re.fullmatch(r"[-_]format\d+", d[len(c):]):
                dups.append((c, d, f"{d} 只是在 {c} 后面加了 {d[len(c):]}（像同一首曲子的另一个 MIDI 格式，推测）"))
    for (a, b), why in MAPS_DUP_HINT.items():
        if a in codes and b in codes:
            dups.append((a, b, why))
    maps_people: dict[str, dict] = {}
    maps_wait_rows = []
    code_rows = Counter(r["piece_code"] for r in maps)
    by_code = maps_by_code(maps, gid_of)
    for c in sorted(by_code):
        p, who = maps_prefix(c), by_code[c]
        if who is None:
            if p not in maps_wait_rows:
                maps_wait_rows.append(p)
            continue
        e = maps_people.setdefault(who["pid"], {"prefixes": [], "codes": set(), "rows": 0, "gid": who["gid"], "name": who["name"], "imslp_key": ""})
        e["imslp_key"] = e["imslp_key"] or who["imslp_key"]
        if p not in e["prefixes"]:
            e["prefixes"].append(p)
        e["codes"].add(c)
        e["rows"] += code_rows[c]

    # ---- links MB -> IMSLP key, for SMD and MAPS
    need = sorted(set(smd_people) | {e["gid"] for e in maps_people.values() if e["gid"]})
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT current_replication_sequence FROM musicbrainz.replication_control")
        check(cur.fetchall() == [(MB_REPLICATION_SEQUENCE,)], "本地 MB 库不是 2026-11-04 的快照")
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
        lt = cur.fetchall()
        check(len(lt) == 1, f"link_type IMSLP（artist→url）不是正好一个：{lt}")
        cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a
                       JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                       JOIN musicbrainz.link lk ON lk.id = l.link
                       JOIN musicbrainz.url u ON u.id = l.entity1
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

    def link_key(g: str) -> str:
        ks = gid_keys.get(g, set())
        return next(iter(ks)) if len(ks) == 1 else ""

    def person(g: str) -> dict:
        e = maps_people.get(g, {"gid": g, "imslp_key": ""})
        if not e["gid"]:  # a MAPS composer without an MB entry (2026-11-29)
            k = e["imslp_key"]
            return dict(pid=g, gid="", name=e["name"], birth="", death="", nat="", key=k, cats=sorted(key_cats.get(k, ())) if k else [], n_links=0)
        r = mrow.loc[g]
        k = link_key(g) or e["imslp_key"]
        return dict(pid=g, gid=g, name=r["mb_name_latin"], birth=r["mb_birth_year"], death=r["mb_death_year"],
                    nat=r["nationality_approx"], key=k, cats=sorted(key_cats.get(k, ())) if k else [],
                    n_links=len(gid_keys.get(g, ())))

    # ---- C3 / D2 PBSCR
    imslp_map = load_reviewed_map("imslp")[0]
    gm_map = load_reviewed_map("giantmidi")[0]
    im_usable = dict(zip(imslp_map.loc[imslp_map["usable_for_corpus"] == "yes", "source_key"],
                         imslp_map.loc[imslp_map["usable_for_corpus"] == "yes", "mb_gid"]))
    gm_usable = dict(zip(gm_map.loc[gm_map["usable_for_corpus"] == "yes", "source_key"],
                         gm_map.loc[gm_map["usable_for_corpus"] == "yes", "mb_gid"]))
    im_keys, gm_keys = set(imslp_map["source_key"]), set(gm_map["source_key"])
    pb_rows = []
    gid_conflict = 0
    for raw_key, works in pb.items():
        k = normalize_p839(raw_key)
        g_im, g_gm = im_usable.get(k, ""), gm_usable.get(k, "")
        if g_im and g_gm and g_im != g_gm:
            gid_conflict += 1
        g = g_im or g_gm
        via = "IMSLP 钢琴曲表" if g_im else ("GiantMIDI 候选表（2026 年复现）" if g_gm else "")
        pb_rows.append(dict(raw=raw_key, key=k, n=len(works), excluded=is_excluded(k), in_im=k in im_keys, in_gm=k in gm_keys,
                            gid=g, via=via, nat=mrow.at[g, "nationality_approx"] if g else "",
                            birth=mrow.at[g, "mb_birth_year"] if g else "",
                            cats=sorted(key_cats.get(k, ())), uncl=k in key_uncl, periods=sorted(key_periods.get(k, ()))))
    check(len({r["key"] for r in pb_rows}) == len(pb_rows), "PBSCR 解码后有重复的 key")
    pbp = [r for r in pb_rows if not r["excluded"]]

    # ---- per-corpus person lists for tables
    smd_files_by_gid = Counter()
    for sp, n in smd_comp.items():
        smd_files_by_gid[gid_of(SMD_SUGGEST[sp][0])] += n
    corp = {
        "SMD": [dict(person(g), rows=smd_files_by_gid[g]) for g in smd_people],
        "MAPS": [dict(person(g), rows=maps_people[g]["rows"]) for g in maps_people],
        "PBSCR": [dict(gid=r["gid"], name=r["key"], birth=r["birth"], nat=r["nat"], key=r["key"], cats=r["cats"],
                       periods=r["periods"], rows=r["n"]) for r in pbp],
    }
    den = {s: len(v) for s, v in corp.items()}
    rows_total = {s: sum(p["rows"] for p in v) for s, v in corp.items()}

    def nat_mb_table(s: str) -> tuple[list[list], dict]:
        ps = corp[s]
        c, cr = Counter(), Counter()
        for p in ps:
            lab = p["nat"] if p["gid"] and p["nat"] else ("没配 MB" if not p["gid"] else "MB 没有国籍")
            c[lab] += 1
            cr[lab] += p["rows"]
        order = sorted((k for k in c if k not in ("MB 没有国籍", "没配 MB")), key=lambda k: (-c[k], k)) + \
            [k for k in ("MB 没有国籍", "没配 MB") if k in c]
        rows = [[k, f"{c[k]:,}", pct(c[k], den[s]), f"{cr[k]:,}", pct(cr[k], rows_total[s])] for k in order]
        has = sum(v for k, v in c.items() if k not in ("MB 没有国籍", "没配 MB"))
        matched = sum(v for k, v in c.items() if k != "没配 MB")
        return rows, dict(has=has, matched=matched, birth=sum(1 for p in ps if p["gid"] and p["birth"]))

    def multi_table(s: str, field: str, total_label: str) -> tuple[list[list], int]:
        ps = corp[s]
        a, b = Counter(), Counter()
        has = 0
        for p in ps:
            labs = p.get(field) or []
            if not labs:
                continue
            has += 1
            for l in labs:
                a[l] += 1
                b[l] += 1 / len(labs)
        rows = [[i, l, num(b[l]), pct(b[l], has), f"{a[l]:,}", pct(a[l], has)]
                for i, l in enumerate(sorted(b, key=lambda x: (-b[x], x)), 1)]
        return rows, has

    def era_table(s: str) -> list[list]:
        ps = corp[s]
        c, cr = Counter(), Counter()
        for p in ps:
            lab = group_of(p["birth"]) if p["gid"] and p["birth"] else ("没配 MB" if not p["gid"] else "MB 没有出生年")
            c[lab] += 1
            cr[lab] += p["rows"]
        order = [g for g in GROUPS if c[g]] + [k for k in ("MB 没有出生年", "没配 MB") if c[k]]
        return [[k, f"{c[k]:,}", pct(c[k], den[s]), f"{cr[k]:,}", pct(cr[k], rows_total[s])] for k in order]

    # ---- write CSVs
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(out_dir / "smd_composers.csv", ["作曲家写法", "文件数", "建议的 MB 作曲家", "mb_gid", "MB 生卒年", "配对依据", "状态"],
              [[sp, smd_comp[sp], SMD_SUGGEST[sp][0], gid_of(SMD_SUGGEST[sp][0]),
                f"{mrow.at[gid_of(SMD_SUGGEST[sp][0]), 'mb_birth_year']}-{mrow.at[gid_of(SMD_SUGGEST[sp][0]), 'mb_death_year']}",
                SMD_SUGGEST[sp][1], WAIT] for sp in sorted(smd_comp)])
    write_csv(out_dir / "maps_prefixes.csv", ["前缀", "piece_code 数", "录音行数", "建议的作曲家", "依据", "把握程度", "piece_code"],
              [[p, len(pfx_codes[p]), pfx_rows[p], maps_label(p), MAPS_PREFIX[p][1], MAPS_PREFIX[p][2],
                ";".join(sorted(pfx_codes[p]))] for p in sorted(pfx_codes)])
    write_csv(out_dir / "pbscr_composers.csv",
              ["key_原样", "key_解码", "作品数", "非人名", "在 IMSLP 钢琴曲表", "在 GiantMIDI 候选表（2026 年复现）", "mb_gid", "MB 配对来源",
               SRC_MB, SRC_BY, SRC_IM, "在 IMSLP 未分类", SRC_PER],
              [[r["raw"], r["key"], r["n"], "是" if r["excluded"] else "", "是" if r["in_im"] else "", "是" if r["in_gm"] else "",
                r["gid"], r["via"], r["nat"], r["birth"], ";".join(r["cats"]), "是" if r["uncl"] else "", ";".join(r["periods"])]
               for r in sorted(pb_rows, key=lambda x: (-x["n"], x["key"]))])

    # ---- report
    L: list[str] = []
    w = L.append
    w("# 三个新语料库：SMD、MAPS（MUS 子集）、PBSCR 元数据全集")
    w("")
    w("**服务于用途 A（会议报告的语料库偏差分析）。** 只读、不联网；没有改冻结数据和任何现有文件，新结果只写进本报告和 "
      "out/bias_chapter/new_corpora/。SMD、MAPS 的 MB 作曲家都是建议，**全部待核对**；MAPS 前缀对照是推测。")
    w("")
    w(f"- 脚本：bias_new_corpora.py（SHA-256 前 8 位 {sha8(Path(__file__))}），运行时间 {run_at:%Y-%m-%d %H:%M}（本机时间）。")
    w(f"- 输入文件：{len(EXPECTED_INPUTS)} 个和脚本里的 EXPECTED_INPUTS 相同；14 个冻结文件开始和结束各算一次（见 G 节）。")
    w("")
    w("## 数据来源说明")
    w("")
    w(f"- **{NAME['SMD']}**：{RAW['SMD']}（{raw_sha['SMD']}），用户手工从 SMD 数据集文件夹整理的文件清单，每行一个演奏文件。")
    w(f"- **{NAME['MAPS']}**：{RAW['MAPS']}（{raw_sha['MAPS']}），用户手工从 MAPS 数据集文件夹整理，每行一个录音（一首曲子在一种钢琴设置下）。")
    w(f"- **{NAME['PBSCR']}**：{RAW['PBSCR']}（{raw_sha['PBSCR']}），作者发布的原文件，按作曲家 key 分组，路径前缀 imslp_bootleg_dir-v1.1。")
    w(f"- **{SRC_MB}、{SRC_BY}**：out/stage3_composer_r3/composer_master.csv（{inputs['out/stage3_composer_r3/composer_master.csv']}）。")
    w(f"- **{SRC_IM}**：前几轮存盘的分类成员名单 out/bias_chapter/imslp_nationality_probe/responses.json（130 个国籍分类），不联网。")
    w(f"- **{SRC_PER}**：存盘的 out/bias_chapter/imslp_period_probe/responses.json（8 个时期分类）。")
    w("- 配对方式：SMD、MAPS 按作曲家写法或前缀由 Claude 给出建议的 MB 作曲家（待核对）；IMSLP 分类经这位 MB 作曲家的 IMSLP 链接"
      "（link_type IMSLP，artist→url，只认正好一个分类页；查本地 MB 库，只读），和 MAESTRO 同一办法。PBSCR 的 key 解码"
      "（网址解码、下划线换空格）后逐字对 IMSLP 分类和 r3 对照表；MB 国籍只用 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）"
      "的 r3 对照表套用复核修正表后 usable 的配对，其余记\"没配 MB\"，不另做配对。")
    w("- 不同来源的标签不合并、不改名、不互相翻译。(a) 一个人有几个分类就各算一次；(b) 有 n 个分类的每个分类算 1/n。"
      "MB 国籍每人一个，(a)(b) 相同，只给一组数。百分比从原始分数舍入。")
    w("")
    w("## B. 盘点")
    w("")
    rows_b = []
    for s in ("SMD", "MAPS", "PBSCR"):
        p = BASE / RAW[s]
        rows_b.append([NAME[s], RAW[s], f"{p.stat().st_size:,}", inv[s]["n"], REF[s]])
    w(md_table(["名单", "位置", "大小（字节）", "实际行数或条目数", "参考数"], rows_b))
    w("")
    w(f"- SMD 的列：{'、'.join(inv['SMD']['cols'])}。")
    w(f"- MAPS 的列：{'、'.join(inv['MAPS']['cols'])}。")
    w(f"- PBSCR：顶层是 {len(pb):,} 个作曲家 key，每个 key 下是作品名到字段的字典。字段（括号里是有这个字段的作品数）："
      + "、".join(inv["PBSCR"]["cols"]) + "。")
    w(f"- PBSCR 的 bootleg_path 不以 imslp_bootleg_dir-v1.1/ 开头的作品：{bad_prefix}。")
    w("")
    w(f"PBSCR_all_metadata.json 同一个文件夹（{pb_dir.relative_to(BASE).as_posix()}/）里的其他文件：")
    w("")
    w(md_table(["文件名", "大小（字节）"], [[n, f"{s:,}"] for n, s in siblings]))
    w("")
    w("没有标签文件（文件名里没有 label、split、train、test、9 位或 100 位作曲家之类的字样，"
      "上面的文件都是本项目原有的原始表）。" if not label_like else f"可能是标签文件的：{'、'.join(label_like)}。")
    w("")

    w("## C. 作曲家清单")
    w("")
    w(f"### C.1 {NAME['SMD']}（作曲家取文件名第一个下划线前的部分）")
    w("")
    w(md_table(["作曲家写法", "文件数"], [[sp, smd_comp[sp]] for sp in sorted(smd_comp)]))
    w("")
    w(f"{len(smd_comp)} 种写法、{sum(smd_comp.values())} 个文件。合并建议（没有合并原表，只在下面的国籍和年代表里按建议的 MB 作曲家算一人）：")
    w("")
    for g, sps in smd_merge.items():
        w(f"- {' 和 '.join(sorted(sps))} 建议算同一人（{mrow.at[g, 'mb_name_latin']}），{WAIT}。")
    w("")
    w(f"### C.2 {NAME['MAPS']}")
    w("")
    w("前缀对照建议表（前缀 = piece_code 开头的字母；全部是推测，raw/ 里没有 MAPS 说明文件，没有读 MAPS 文件夹）：")
    w("")
    w(md_table(["前缀", "piece_code 数", "录音行数", "建议的作曲家", "依据", "把握程度"],
               [[p, len(pfx_codes[p]), pfx_rows[p], maps_label(p) or "（不填）", MAPS_PREFIX[p][1], MAPS_PREFIX[p][2]]
                for p in sorted(pfx_codes)]))
    w("")
    w("可能是同一首曲子的重复 piece_code：")
    w("")
    w(md_table(["piece_code 1", "piece_code 2", "理由"], [list(d) for d in dups]) if dups else "没有。")
    w("")
    w("按建议的作曲家（把握\"待核对\"的前缀单列，不算进去）：")
    w("")
    rows_c2 = sorted(([mrow.at[g, "mb_name_latin"] if e["gid"] else e["name"], "、".join(e["prefixes"]), len(e["codes"]), e["rows"]] for g, e in maps_people.items()),
                     key=lambda r: (-r[2], r[0]))
    w(md_table(["建议的作曲家", "前缀", "不重复的 piece_code", "录音行数"], rows_c2))
    w("")
    wait_codes = sum(len(pfx_codes[p]) for p in maps_wait_rows)
    wait_rows = sum(pfx_rows[p] for p in maps_wait_rows)
    w(f"待核对的前缀：{'、'.join(maps_wait_rows)}，piece_code {wait_codes} 个、录音 {wait_rows} 行："
      + "、".join(sorted(c for p in maps_wait_rows for c in pfx_codes[p])) + "。")
    w(f"不重复的 piece_code 合计 {len(codes)}（上表 {sum(r[2] for r in rows_c2)}、待核对 {wait_codes}；重复嫌疑没有去掉）。")
    w("")
    w(f"### C.3 {NAME['PBSCR']}")
    w("")
    n_both = sum(1 for r in pb_rows if r["in_im"] and r["in_gm"])
    n_im = sum(1 for r in pb_rows if r["in_im"])
    n_gm = sum(1 for r in pb_rows if r["in_gm"])
    n_none = [r for r in pb_rows if not r["in_im"] and not r["in_gm"]]
    w(f"key 解码后逐字比对（{len(pb_rows):,} 个 key）：")
    w("")
    w(md_table(["情况", "key 数", "占 PBSCR key"], [
        ["在 IMSLP 钢琴曲表", f"{n_im:,}", pct(n_im, len(pb_rows))],
        ["在 GiantMIDI 候选表（2026 年复现）", f"{n_gm:,}", pct(n_gm, len(pb_rows))],
        ["两边都在", f"{n_both:,}", pct(n_both, len(pb_rows))],
        ["只在 IMSLP 钢琴曲表", f"{n_im - n_both:,}", pct(n_im - n_both, len(pb_rows))],
        ["只在 GiantMIDI 候选表（2026 年复现）", f"{n_gm - n_both:,}", pct(n_gm - n_both, len(pb_rows))],
        ["两边都没对上", f"{len(n_none):,}", pct(len(n_none), len(pb_rows))]]))
    w("")
    w("两边都没对上的前 20 个（按作品数，再按 key）：")
    w("")
    w(md_table(["key（解码后）", "作品数"], [[r["key"], r["n"]] for r in sorted(n_none, key=lambda x: (-x["n"], x["key"]))[:20]]))
    w("")
    ex = [r["key"] for r in pb_rows if r["excluded"]]
    w(f"按 is_excluded 去掉非人名 {len(ex)} 个（{'、'.join(ex)}），下面各表的分母是 {len(pbp):,} 人、{rows_total['PBSCR']:,} 首作品。")
    w("")
    w("作品数前 30 位：")
    w("")
    top30 = sorted(pbp, key=lambda x: (-x["n"], x["key"]))[:30]
    w(md_table(["名次", "key（解码后）", "作品数", "在 IMSLP 钢琴曲表", "在 GiantMIDI 候选表（2026 年复现）"],
               [[i, r["key"], r["n"], "是" if r["in_im"] else "", "是" if r["in_gm"] else ""] for i, r in enumerate(top30, 1)]))
    w("")
    w(f"全部名单在 new_corpora/pbscr_composers.csv（{len(pb_rows):,} 行）。")
    w("")

    w("## D. MB 对照建议表（SMD、MAPS；全部待核对）")
    w("")
    for s, people in (("SMD", corp["SMD"]), ("MAPS", corp["MAPS"])):
        w(f"### D.{1 if s == 'SMD' else 2} {NAME[s]}")
        w("")
        rows_d = []
        for p in sorted(people, key=lambda x: x["name"]):
            if s == "SMD":
                basis = "；".join(f"{sp}：{SMD_SUGGEST[sp][1]}" for sp in sorted(smd_people[p["gid"]]))
                src = "、".join(sorted(smd_people[p["gid"]]))
            else:
                basis = "前缀 " + "、".join(maps_people[p["pid"]]["prefixes"]) + " 的推测（见 C.2）"
                src = "、".join(maps_people[p["pid"]]["prefixes"])
            basis += "；" + ("MAESTRO 对照表有这一位" if p["gid"] in maestro_gids and "MAESTRO" not in basis else "")
            basis = basis.rstrip("；")
            rows_d.append([src, p["name"], p["gid"], f"{p['birth']}-{p['death']}", basis, WAIT])
        w(md_table(["来源写法", "MB 名字（mb_name_latin）", "mb_gid", "MB 生卒年", "配对依据", "状态"], rows_d))
        w("")
        nolink = [p["name"] for p in people if not p["key"]]
        w(f"经 MB 作曲家的 IMSLP 链接对上 IMSLP key：{len(people) - len(nolink)}/{len(people)}"
          + (f"；没对上：{'、'.join(nolink)}" if nolink else "") + "。")
        w("")

    w("## E. 国籍表")
    w("")
    cov = {}
    for i, s in enumerate(("SMD", "MAPS", "PBSCR"), 1):
        rows_n, st = nat_mb_table(s)
        cov[s] = st
        how = ("建议的 MB 作曲家（待核对）" if s != "PBSCR"
               else "解码后的 key 在 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）r3 对照表（套用复核修正表）里 usable 的配对")
        w(f"### E.{i}a {NAME[s]}，{SRC_MB}，配对：{how}")
        w("")
        w(f"分母 {den[s]:,} 人、{rows_total[s]:,} 个{UNIT[s]}；有 MB 国籍 {st['has']:,} 人（{pct(st['has'], den[s])}）。")
        w("")
        w(md_table([SRC_MB, "人数", "占分母", f"{UNIT[s]}数", f"占{UNIT[s]}"], rows_n))
        w("")
        rows_i, has = multi_table(s, "cats", SRC_IM)
        cov[s]["im"] = has
        how_i = "经建议的 MB 作曲家的 IMSLP 链接" if s != "PBSCR" else "解码后的 key 逐字对"
        w(f"### E.{i}b {NAME[s]}，{SRC_IM}，配对：{how_i}")
        w("")
        w(f"分母 {den[s]:,} 人；有至少一个 {SRC_IM}的 {has:,} 人（{pct(has, den[s])}）。百分比的分母是有分类的 {has:,} 人。")
        if s == "PBSCR":
            nu = sum(1 for r in pbp if not r["cats"] and r["uncl"])
            w(f"没有国籍分类的里，在 IMSLP 未分类里的 {nu} 人，两边都不在的 {den[s] - has - nu} 人。")
        w("")
        w(md_table(["名次", SRC_IM, "(b) 人数", "(b) 占有分类者", "(a) 人次", "(a) 占有分类者"],
                   rows_i if s != "PBSCR" else rows_i[:30]))
        if s == "PBSCR" and len(rows_i) > 30:
            w("")
            w(f"（只列前 30 个，共 {len(rows_i)} 个分类；全部可由 new_corpora/pbscr_composers.csv 重算。）")
        w("")

    w("## F. 年代表")
    w("")
    for i, s in enumerate(("SMD", "MAPS", "PBSCR"), 1):
        w(f"### F.{i} {NAME[s]}，{SRC_BY}，50 年一组，配对同 E.{i}a")
        w("")
        w(md_table(["出生年组", "人数", "占分母", f"{UNIT[s]}数", f"占{UNIT[s]}"], era_table(s)))
        w("")
    rows_p, has_p = multi_table("PBSCR", "periods", SRC_PER)
    order = {n: i for i, n in enumerate(period_names)}
    rows_p = sorted(rows_p, key=lambda r: order.get(r[1], 99))
    w(f"### F.4 {NAME['PBSCR']}，{SRC_PER}，解码后的 key 逐字对")
    w("")
    w(f"分母 {den['PBSCR']:,} 人；有至少一个 {SRC_PER}的 {has_p:,} 人（{pct(has_p, den['PBSCR'])}）。百分比的分母是有分类的人。按时期先后排。")
    w("")
    w(md_table(["名次", SRC_PER, "(b) 人数", "(b) 占有分类者", "(a) 人次", "(a) 占有分类者"],
               [[i] + r[1:] for i, r in enumerate(rows_p, 1)]))
    w("")

    w("## 覆盖率总表：三个新语料库和已有四个名单")
    w("")
    w("已有四个名单的数照 out/bias_chapter/presentation_index.md 总表抄，没有重算。新语料库：SMD、MAPS 的分母是建议的 MB 作曲家"
      "（MAPS 不含待核对前缀），\"MB 配上\"是有建议（待核对）；PBSCR 的分母去掉了 3 个非人名。")
    w("")
    def c(a, b):
        return f"{a:,}（{pct(a, b)}）"
    tot = [
        ["分母", "10,485", "27,386", "2,783", "44", str(den["SMD"]), str(den["MAPS"]), f"{den['PBSCR']:,}"],
        ["MB 配上率", "3,066/10,485（29.24%）", "8,112/27,386（29.62%）", "1,625（报告没写百分比）", "44/44（100.00%）",
         c(cov["SMD"]["matched"], den["SMD"]) + "，待核对", c(cov["MAPS"]["matched"], den["MAPS"]) + "，待核对",
         c(cov["PBSCR"]["matched"], den["PBSCR"])],
        ["MB 国籍覆盖率", "2,830（26.99%）", "7,454（27.22%）", "1,557（55.95%）", "44（100.00%）",
         c(cov["SMD"]["has"], den["SMD"]), c(cov["MAPS"]["has"], den["MAPS"]), c(cov["PBSCR"]["has"], den["PBSCR"])],
        ["MB 出生年覆盖率", "2,900（报告没写百分比）", "7,330（报告没写百分比）", "1,589（报告没写百分比）", "44（报告没写百分比）",
         c(cov["SMD"]["birth"], den["SMD"]), c(cov["MAPS"]["birth"], den["MAPS"]), c(cov["PBSCR"]["birth"], den["PBSCR"])],
        ["加上 Wikidata 公民身份后", "3,858（36.80%）", "10,291（37.58%）", "没算过", "没算过", "没算过", "没算过", "没算过"],
        ["IMSLP 国籍分类覆盖率", "8,300（79.16%）", "21,554（78.70%）", "2,489（89.44%）", "44（100.00%）",
         c(cov["SMD"]["im"], den["SMD"]), c(cov["MAPS"]["im"], den["MAPS"]), c(cov["PBSCR"]["im"], den["PBSCR"])],
        ["三个国籍来源至少一个有", "8,372（79.85%）", "21,907（79.99%）", "没算过", "没算过", "没算过", "没算过", "没算过"],
    ]
    w(md_table(["指标", "IMSLP 钢琴曲表", "GiantMIDI 候选表（2026 年复现）", "GiantMIDI 作者作曲家表", "MAESTRO",
                NAME["SMD"], NAME["MAPS"], NAME["PBSCR"]], tot))
    w("")
    w("\"三个国籍来源至少一个有\"只数至少有一个来源带标签的人，各来源的标签没有合并；只能作覆盖率报，不能用来做国籍分布（用户 2026-11-23 决定）。")
    w("")
    w("## G. 自检")
    w("")
    after = {p: sha8(BASE / p) for p in FROZEN}
    check(after == before, "运行中冻结文件的指纹变了")
    w(f"- 14 个冻结文件开始和结束的指纹相同；三个原始文件 {raw_sha['SMD']}、{raw_sha['MAPS']}、{raw_sha['PBSCR']}。")
    w(f"- PBSCR 两张对照表 usable 但配到不同 MB 作曲家的 key：{gid_conflict}（有的话取 IMSLP 钢琴曲表那边）。")
    w("")
    Path(args.out).write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("ok", den, rows_total, {s: (cov[s]["has"], cov[s]["im"]) for s in cov})


if __name__ == "__main__":
    main()
