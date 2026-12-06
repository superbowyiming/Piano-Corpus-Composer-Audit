"""新语料库第二步（用途 A：会议报告的语料库偏差分析）。

- MAPS：在内存里读 bk、br 开头和两对疑似重复的 MUS 曲子的 .mid、.txt（zipfile，不解压到硬盘），列 meta 事件文字、比较音符；
  meta 说不清时查 piano-midi.de（最多 10 次请求，存盘回应）。
- PBSCR：从 GitHub 取 100_class_list.txt（最多 5 次请求，原样存到 raw/pbscr/），和 9 位名单一起对上 PBSCR 元数据全集，
  三层比较国籍和年代。
联网只经 fetch 子命令，每次请求存盘、计数，超过上限就停；分析（不带子命令运行）只读存盘，不联网。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "out" / "bias_chapter" / "new_corpora_step2"
NET_DIR = OUT_DIR / "net"
MAPS_DIR = Path(r"D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\MAPS")
USER_AGENT = "PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata)"
INTERVAL = 1.5
LIMITS = {"pmd": 10, "gh": 5}
HOSTS = {"pmd": ("piano-midi.de", "www.piano-midi.de"),
         "gh": ("api.github.com", "github.com", "raw.githubusercontent.com")}


def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def stop(msg: str) -> None:
    print("停止：" + msg)
    sys.exit(1)


def check(cond: bool, msg: str) -> None:
    if not cond:
        stop(msg)


# ---------------------------------------------------------------- network (stored, counted)
def store_path(kind: str) -> Path:
    return NET_DIR / f"{kind}_responses.json"


def load_store(kind: str) -> list[dict]:
    p = store_path(kind)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def fetch(kind: str, url: str) -> dict:
    """GET url once; stored with time, status, headers and body. A stored url is never requested again."""
    from urllib.parse import urlparse
    check(kind in LIMITS, f"未知的来源 {kind}")
    check(urlparse(url).hostname in HOSTS[kind], f"{url} 不是 {kind} 允许的网站")
    log = load_store(kind)
    for rec in log:
        if rec["url"] == url:
            print(f"已存盘，不再请求：{url}")
            return rec
    check(len(log) < LIMITS[kind], f"{kind} 已请求 {len(log)} 次，到上限 {LIMITS[kind]}")
    if log:
        last = datetime.fromisoformat(log[-1]["time_utc"]).timestamp()
        wait = last + INTERVAL - time.time()
        if wait > 0:
            time.sleep(wait)
    rec = {"n": len(log) + 1, "url": url, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    headers = {"User-Agent": USER_AGENT}
    if kind == "gh" and "api.github.com" in url:
        headers["Accept"] = "application/vnd.github+json"
    try:
        r = requests.get(url, headers=headers, timeout=60)
        rec.update(status=r.status_code, content_type=r.headers.get("Content-Type", ""),
                   final_url=r.url, encoding=r.encoding or "", body_b64=None)
        import base64
        rec["body_b64"] = base64.b64encode(r.content).decode("ascii")
        rec["sha256"] = hashlib.sha256(r.content).hexdigest()
    except requests.RequestException as e:
        rec["error"] = f"{type(e).__name__}: {e}"
    log.append(rec)
    NET_DIR.mkdir(parents=True, exist_ok=True)
    store_path(kind).write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"请求 {kind} #{rec['n']}：{url} -> {rec.get('status', rec.get('error'))}")
    return rec


def body(rec: dict) -> bytes:
    import base64
    return base64.b64decode(rec["body_b64"]) if rec.get("body_b64") else b""


# ---------------------------------------------------------------- MIDI (in memory)
META_TEXT = {1: "Text", 2: "Copyright", 3: "Track name", 4: "Instrument name", 5: "Lyric", 6: "Marker", 7: "Cue point",
             8: "Program name", 9: "Device name"}


def _vlq(b: bytes, i: int) -> tuple[int, int]:
    v = 0
    while True:
        c = b[i]
        i += 1
        v = (v << 7) | (c & 0x7F)
        if not c & 0x80:
            return v, i


def midi_scan(data: bytes) -> dict:
    """Header, every meta event (type, text for text types), note-on count. Raises on a malformed file."""
    check(data[:4] == b"MThd", "不是 MIDI 文件")
    hl = struct.unpack(">I", data[4:8])[0]
    fmt, ntr, div = struct.unpack(">HHH", data[8:14])
    i = 8 + hl
    metas, notes, track = [], 0, 0
    while i < len(data) and data[i:i + 4] == b"MTrk":
        length = struct.unpack(">I", data[i + 4:i + 8])[0]
        b = data[i + 8:i + 8 + length]
        i += 8 + length
        track += 1
        j, rs = 0, None
        while j < len(b):
            _, j = _vlq(b, j)
            s = b[j]
            if s == 0xFF:
                ty = b[j + 1]
                ln, k = _vlq(b, j + 2)
                payload = b[k:k + ln]
                j = k + ln
                metas.append((track, ty, META_TEXT.get(ty, f"0x{ty:02X}"),
                              payload.decode("latin-1") if ty in META_TEXT else payload.hex()))
            elif s in (0xF0, 0xF7):
                ln, k = _vlq(b, j + 1)
                j = k + ln
            else:
                if s & 0x80:
                    rs = s
                    j += 1
                if rs >> 4 == 9 and b[j + 1] > 0:
                    notes += 1
                j += 1 if (rs >> 4) in (0xC, 0xD) else 2
    return dict(format=fmt, tracks=ntr, division=div, metas=metas, note_on=notes)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_DIR)
    sub = ap.add_subparsers(dest="cmd")
    f = sub.add_parser("fetch")
    f.add_argument("kind", choices=sorted(LIMITS))
    f.add_argument("url")
    args = ap.parse_args()
    if args.cmd == "fetch":
        rec = fetch(args.kind, args.url)
        b = body(rec)
        print(rec.get("status"), rec.get("content_type"), len(b))
        return
    check(args.out.resolve() != REPORT.resolve() and args.out_dir.resolve() != OUT_DIR.resolve(), "不覆盖原报告和原 CSV，请用别的 --out、--out-dir")
    analyse(args.out, args.out_dir)


# ---------------------------------------------------------------- analysis (offline)
PREV = {"bias_new_corpora.py": "944759dd", "out/bias_chapter/new_corpora.md": "5465ee2b"}  # bias_new_corpora.py: 8f151532 on 2026-11-24, f9454930 from 2026-11-29 to 2026-12-03
LIST100 = BASE / "raw" / "pbscr" / "100_class_list.txt"
LIST100_SHA = "600c61ff"
STORE_SHA = {"gh": "dc7221b0", "pmd": "24920daa"}  # saved answers, read before without a check; the other inputs: bias_new_corpora.EXPECTED_INPUTS
REPORT = BASE / "out" / "bias_chapter" / "new_corpora_step2.md"  # the report of 2026-11-24, read by make_results_tables.py; not overwritten (2026-12-03, v20)
DEFAULT_OUT = BASE / "out" / "checks" / f"new_corpora_step2_{datetime.now():%Y-%m-%d}.md"
DEFAULT_DIR = BASE / "out" / "checks" / f"new_corpora_step2_{datetime.now():%Y-%m-%d}"
NINE = ["Bach", "Beethoven", "Chopin", "Haydn", "Liszt", "Mozart", "Schubert", "Schumann", "Scriabin"]
NINE_KEY = {"Bach": "Bach, Johann Sebastian", "Beethoven": "Beethoven, Ludwig van", "Chopin": "Chopin, Frédéric",
            "Haydn": "Haydn, Joseph", "Liszt": "Liszt, Franz", "Mozart": "Mozart, Wolfgang Amadeus",
            "Schubert": "Schubert, Franz", "Schumann": "Schumann, Robert", "Scriabin": "Scriabin, Aleksandr"}
# 聊天里的 Claude 2026-11-23 的核对（凭曲目知识，没有逐个上网查证）：这些前缀的把握提高为"高"
RAISED = {"schu", "schuim", "schumm", "scn", "ty", "alb", "deb", "bor", "gra", "mos"}
RAISED_NOTE = {"schu": "schu_143 是 Schubert 的 A 小调奏鸣曲 D.784，出版时是 Op.143，不是 Schumann",
               "schuim": "Schubert 即兴曲", "schumm": "Schubert《音乐的瞬间》",
               "scn": "scn15 是 Schumann《童年情景》Op.15，scn16 是《克莱斯勒偶记》Op.16", "ty": "Tchaikovsky《四季》"}
DUP_PAIRS = [("chpn-p11", "chpn-p11-format0"), ("chpn-e01", "chpn_op10_e01")]
LATIN = ["Argentinian people", "Bolivian people", "Brazilian people", "Chilean people", "Colombian people",
         "Costa Rican people", "Cuban people", "Dominican people", "Ecuadorian people", "Guatemalan people",
         "Haitian people", "Honduran people", "Mexican people", "Panamanian people", "Paraguayan people",
         "Peruvian people", "Puerto Rican people", "Salvadoran people", "Uruguayan people", "Venezuelan people"]
# out/bias_chapter/imslp_nationality_2022.md 第 3.2 节（按 (b)，括号里是占该名单有分类者），照抄
LATIN_PREV = {
    "Brazilian people": ("872.33（10.51%）", "185.83（1.25%）", "1,080.33（5.01%）"),
    "Argentinian people": ("75.83（0.91%）", "70.17（0.47%）", "138.67（0.64%）"),
    "Mexican people": ("51.50（0.62%）", "48.00（0.32%）", "95.50（0.44%）"),
    "Cuban people": ("24.75（0.30%）", "18.25（0.12%）", "43.75（0.20%）"),
    "Ecuadorian people": ("51.83（0.62%）", "5.00（0.03%）", "66.83（0.31%）"),
    "Chilean people": ("22.50（0.27%）", "16.00（0.11%）", "32.00（0.15%）"),
}


def read_txt_notes(z, name: str) -> list[tuple[float, float, int]]:
    lines = z.read(name).decode("latin-1").splitlines()
    check(lines and lines[0].split() == ["OnsetTime", "OffsetTime", "MidiPitch"], f"{name} 的表头不对：{lines[:1]}")
    out = []
    for ln in lines[1:]:
        if ln.strip():
            a, b, c = ln.split()
            out.append((float(a), float(b), int(c)))
    return sorted(out, key=lambda x: (x[0], x[2]))


def analyse(out: Path, out_dir: Path) -> None:
    import csv
    import re
    import zipfile
    from collections import Counter, defaultdict
    from urllib.parse import unquote

    import pandas as pd
    import psycopg2

    import bias_new_corpora as nc
    from bias_unmatched_check import md_table
    from bias_wikidata_probe import normalize_p839
    from stage1_composer_alignment import DB_CONFIG, is_excluded
    from stage1_r3_review import load_reviewed_map

    pct, num, group_of = nc.pct, nc.num, nc.group_of
    run_at = datetime.now()

    # ---- A
    before = {p: sha8(BASE / p) for p in nc.FROZEN}
    inputs = {p: sha8(BASE / p) for p in nc.EXPECTED_INPUTS}
    check(inputs == nc.EXPECTED_INPUTS, f"输入文件的指纹不对：{ {p: v for p, v in inputs.items() if v != nc.EXPECTED_INPUTS[p]} }")
    store_sha = {k: sha8(store_path(k)) for k in STORE_SHA}
    check(store_sha == STORE_SHA, f"存盘的回应变了：{store_sha}")
    prev = {p: sha8(BASE / p) for p in PREV}
    check(prev == PREV, f"上一轮文件的指纹不对：{prev}")
    raw_sha = {s: sha8(BASE / p) for s, p in nc.RAW.items()}
    check(raw_sha == nc.RAW_SHA, f"三个原始文件的指纹变了：{raw_sha}")
    check(LIST100.exists() and sha8(LIST100) == LIST100_SHA, "raw/pbscr/100_class_list.txt 不在或指纹不对")
    gh, pmd = load_store("gh"), load_store("pmd")
    check(len(gh) <= LIMITS["gh"] and len(pmd) <= LIMITS["pmd"], "存盘的请求次数超过上限")

    # ---- B1, B4: MAPS MIDI and note lists, in memory
    with open(BASE / nc.RAW["MAPS"], encoding="utf-8-sig", newline="") as f:
        maps = list(csv.DictReader(f))
    targets = [r for r in maps if nc.maps_prefix(r["piece_code"]) in ("bk", "br")]
    dup_codes = {c for p in DUP_PAIRS for c in p}
    dup_rows = [r for r in maps if r["piece_code"] in dup_codes]
    midi_rows, notes = [], {}
    zcache: dict[str, list[str]] = {}
    for r in targets + dup_rows:
        with zipfile.ZipFile(MAPS_DIR / r["zip_name"]) as z:
            names = zcache.setdefault(r["zip_name"], z.namelist())
            stem = r["original_filename"]
            mid = [n for n in names if n.endswith("/" + stem + ".mid")]
            txt = [n for n in names if n.endswith("/" + stem + ".txt")]
            check(len(mid) == 1 and len(txt) == 1, f"{r['zip_name']} 里 {stem} 的 .mid 或 .txt 不是正好一个")
            sc = midi_scan(z.read(mid[0]))
            notes[(r["zip_name"], r["piece_code"])] = read_txt_notes(z, txt[0])
        texts = [m for m in sc["metas"] if m[1] in META_TEXT]
        others = Counter(m[2] for m in sc["metas"] if m[1] not in META_TEXT)
        midi_rows.append(dict(zip=r["zip_name"], code=r["piece_code"], file=mid[0], fmt=sc["format"], tracks=sc["tracks"],
                              texts=texts, others=others, note_on=sc["note_on"], txt_notes=len(notes[(r["zip_name"], r["piece_code"])])))
    n_text = sum(len(m["texts"]) for m in midi_rows)

    dup_cmp = []
    for a, b in DUP_PAIRS:
        ra = [r for r in dup_rows if r["piece_code"] == a]
        rb = [r for r in dup_rows if r["piece_code"] == b]
        for x in ra:
            for y in rb:
                na, nb = notes[(x["zip_name"], a)], notes[(y["zip_name"], b)]
                pa, pb = [n[2] for n in na], [n[2] for n in nb]
                ta = [t[:2] for t in na[:50]]
                tb = [t[:2] for t in nb[:50]]
                same_t = len(ta) == len(tb) and all(abs(p - q) < 1e-6 and abs(s - u) < 1e-6 for (p, s), (q, u) in zip(ta, tb))
                pos = sum(1 for u, v in zip(pa, pb) if u == v)
                dup_cmp.append(dict(a=a, za=x["zip_name"], b=b, zb=y["zip_name"], na=len(na), nb=len(nb),
                                    p50=pa[:50] == pb[:50], t50=same_t, pall=pa == pb, multi=Counter(pa) == Counter(pb),
                                    pos=pos, maxdt=max((abs(u[0] - v[0]) for u, v in zip(na, nb)), default=0.0)))
    dup_same = {(a, b): all(d["na"] == d["nb"] and d["multi"] for d in dup_cmp if (d["a"], d["b"]) == (a, b))
                and any(d["pall"] for d in dup_cmp if (d["a"], d["b"]) == (a, b)) for a, b in DUP_PAIRS}
    pmd_status = [(r["n"], r["url"], r.get("status", r.get("error")), len(body(r))) for r in pmd]

    # ---- C: MAPS recount with raised confidence and de-duplication
    prefix = {p: list(v) for p, v in nc.MAPS_PREFIX.items()}
    for p in RAISED:
        prefix[p][2] = "高"
    canon = {}
    for a, b in DUP_PAIRS:
        if dup_same[(a, b)]:
            canon[b] = a
    master = pd.read_csv(nc.MASTER, dtype=str, keep_default_na=False)
    mrow = master.set_index("mb_gid")
    by_name = master.groupby("mb_name_latin")["mb_gid"].apply(list).to_dict()

    def gid_of(name: str) -> str:
        gs = by_name.get(name, [])
        check(len(gs) == 1, f"mb_name_latin = {name} 不是正好一位")
        return gs[0]

    by_code = nc.maps_by_code(maps, gid_of)
    people: dict[str, dict] = {}
    wait = {"codes": set(), "rows": 0, "prefixes": set()}
    for r in maps:
        p = nc.maps_prefix(r["piece_code"])
        who = by_code[r["piece_code"]]
        piece = canon.get(r["piece_code"], r["piece_code"])
        if who is None:
            wait["codes"].add(piece)
            wait["rows"] += 1
            wait["prefixes"].add(p)
            continue
        e = people.setdefault(who["pid"], {"prefixes": set(), "pieces": set(), "rows": 0, "rec": set(), "gid": who["gid"], "name": who["name"], "imslp_key": ""})
        e["imslp_key"] = e["imslp_key"] or who["imslp_key"]
        e["prefixes"].add(p)
        e["pieces"].add(piece)
        e["rows"] += 1
        e["rec"].add((piece, r["piano_code"]))

    def imslp_link_keys(gids: list[str]) -> dict[str, set]:
        conn = psycopg2.connect(**DB_CONFIG)
        try:
            conn.set_session(readonly=True, autocommit=True)
            cur = conn.cursor()
            cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'IMSLP' AND entity_type0 = 'artist' AND entity_type1 = 'url'")
            lt = cur.fetchall()
            check(len(lt) == 1, "link_type IMSLP 不是正好一个")
            cur.execute("""SELECT a.gid::text, u.url FROM musicbrainz.artist a
                           JOIN musicbrainz.l_artist_url l ON l.entity0 = a.id
                           JOIN musicbrainz.link lk ON lk.id = l.link
                           JOIN musicbrainz.url u ON u.id = l.entity1
                           WHERE lk.link_type = %s AND a.gid = ANY(%s::uuid[])""", (lt[0][0], gids))
            rows = cur.fetchall()
            cur.close()
        finally:
            conn.close()
        out: dict[str, set] = defaultdict(set)
        for g, url in rows:
            tail = url.split("/wiki/", 1)[1] if "/wiki/" in url else ""
            if unquote(tail).startswith("Category:"):
                out[g].add(normalize_p839(tail))
        return out

    # IMSLP categories (saved)
    import bias_imslp_nationality_full as full
    import bias_imslp_nationality_probe as nprobe
    nmembers, _, _ = nprobe.parse(json.loads(nprobe.RESPONSES.read_text(encoding="utf-8")))
    nat_cats = sorted(t for t, m in nmembers[nprobe.ROOT].items() if m.get("ns") == 14 and t != nprobe.UNCLASSIFIED)
    check(len(nat_cats) == 130, "IMSLP 国籍分类不是 130 个")
    cat_names = {full.short_cat(c) for c in nat_cats}
    key_cats: dict[str, set] = defaultdict(set)
    for c in nat_cats:
        for t, m in nmembers[c].items():
            if m.get("ns") == 14:
                key_cats[normalize_p839(t)].add(full.short_cat(c))
    pmembers, _, _ = nprobe.parse(json.loads(full.RESPONSES.read_text(encoding="utf-8")))
    periods = full.match_periods([t for t, m in pmembers[full.PERIOD_ROOT].items() if m.get("ns") == 14])
    check(bool(periods), "IMSLP 时期分类不是 8 个")
    period_names = [full.short_cat(c) for c in periods]
    key_periods: dict[str, set] = defaultdict(set)
    for c in periods:
        for t, m in pmembers[c].items():
            if m.get("ns") == 14:
                key_periods[normalize_p839(t)].add(full.short_cat(c))

    links = imslp_link_keys(sorted(e["gid"] for e in people.values() if e["gid"]))
    for g, e in people.items():
        ks = links.get(g, set())
        e["key"] = next(iter(ks)) if len(ks) == 1 else e["imslp_key"]
        e["cats"] = sorted(key_cats.get(e["key"], ())) if e["key"] else []
    maps_den = len(people)
    maps_pieces = sum(len(e["pieces"]) for e in people.values())
    maps_rows = sum(e["rows"] for e in people.values())
    maps_rec = sum(len(e["rec"]) for e in people.values())

    # ---- E: PBSCR
    pb = json.loads((BASE / nc.RAW["PBSCR"]).read_text(encoding="utf-8"))
    imslp_map = load_reviewed_map("imslp")[0]
    gm_map = load_reviewed_map("giantmidi")[0]
    im_u = dict(zip(imslp_map.loc[imslp_map["usable_for_corpus"] == "yes", "source_key"], imslp_map.loc[imslp_map["usable_for_corpus"] == "yes", "mb_gid"]))
    gm_u = dict(zip(gm_map.loc[gm_map["usable_for_corpus"] == "yes", "source_key"], gm_map.loc[gm_map["usable_for_corpus"] == "yes", "mb_gid"]))
    im_keys = set(imslp_map["source_key"])
    pbr = {}
    for raw_key, works in pb.items():
        k = normalize_p839(raw_key)
        g = im_u.get(k, "") or gm_u.get(k, "")
        pbr[k] = dict(raw=raw_key, key=k, n=len(works), excluded=is_excluded(k), in_im=k in im_keys, gid=g,
                      nat=mrow.at[g, "nationality_approx"] if g else "", birth=mrow.at[g, "mb_birth_year"] if g else "",
                      cats=sorted(key_cats.get(k, ())), periods=sorted(key_periods.get(k, ())), works=works)
    full_keys = [k for k, r in pbr.items() if not r["excluded"]]
    lines100 = [ln for ln in LIST100.read_text(encoding="utf-8").splitlines() if ln.strip()]
    dec100 = [(ln, normalize_p839(ln)) for ln in lines100]
    raw_keys = set(pb)
    m100 = []
    for ln, k in dec100:
        if ln in raw_keys:
            how = "和元数据 key 原样相同"
        elif k in pbr:
            how = "解码后相同"
        else:
            how = "没对上"
        m100.append((ln, k, how))
    keys100 = [k for _, k, h in m100 if h != "没对上"]
    m9 = [(n, NINE_KEY[n], "在" if NINE_KEY[n] in pbr else "不在", "是" if NINE_KEY[n] in keys100 else "否") for n in NINE]
    keys9 = [k for _, k, inn, _ in m9 if inn == "在"]
    layers = {"全集": full_keys, "100 位": keys100, "9 位": keys9}
    lden = {L: len(v) for L, v in layers.items()}

    def layer_counts(field: str, multi: bool) -> tuple[dict, dict, dict]:
        a, b, has = {}, {}, {}
        for L, ks in layers.items():
            ca, cb, h = Counter(), Counter(), 0
            for k in ks:
                r = pbr[k]
                if multi:
                    labs = r[field]
                    if labs:
                        h += 1
                        for l in labs:
                            ca[l] += 1
                            cb[l] += 1 / len(labs)
                else:
                    lab = r[field]
                    ca[lab] += 1
            a[L], b[L], has[L] = ca, cb, h
        return a, b, has

    # ---- report
    L: list[str] = []
    w = L.append
    w("# 新语料库第二步：MAPS 前缀核实、PBSCR 100 位作曲家名单")
    w("")
    w("**服务于用途 A（会议报告的语料库偏差分析）。** 没有改冻结数据和任何现有文件；上一轮的 new_corpora.md 不改。"
      "新结果只写进本报告、out/bias_chapter/new_corpora_step2/ 和 raw/pbscr/100_class_list.txt（下载的原文件）。")
    w("")
    w(f"- 脚本：bias_new_corpora_step2.py（SHA-256 前 8 位 {sha8(Path(__file__))}），运行时间 {run_at:%Y-%m-%d %H:%M}（本机时间）。")
    w("")
    w("## 数据来源说明")
    w("")
    w(f"- **MAPS（MUS 子集）**：raw/maps_mus_pieces.csv（{raw_sha['MAPS']}）。来历：用户整理，可能借助另一个项目里的 Claude Code 生成；"
      "和本项目之前删掉的盘点输出列相同，原因没有查。MIDI 和音符表（.txt）用 Python 的 zipfile 在内存里从 MAPS 文件夹的压缩包读，没有解压到硬盘。")
    w("- **MAPS_doc.pdf 的要点**（聊天里的 Claude 读过，本脚本没有读；第 3.4 节和脚注 3）：MUS 的曲子取自 B. Krueger 的 piano-midi.de 上手工制作的 MIDI 文件；"
      "建库时约有 238 首\"古典和传统音乐\"可用；每种录音条件从中随机抽 30 首。文档里没有曲目和作曲家的对照。")
    w(f"- **PBSCR 元数据全集**：raw/PBSCR_all_metadata.json（{raw_sha['PBSCR']}），作者发布的原文件。")
    w(f"- **PBSCR 100 位作曲家名单**：raw/pbscr/100_class_list.txt（{LIST100_SHA}），作者仓库 HMC-MIR/PBSCR 的原文件，原样保存。"
      "论文写明：先把所有作曲家按 IMSLP 上可用的 bootleg score 数据总量排序，人工检查后取前 100，并去掉主要不是作曲家的人。")
    w("- **PBSCR 9 位作曲家名单**：论文正文写明的 " + "、".join(NINE) + "（沿用 Tsai and Ji 2020，不是按数据量选的）。名字到 key 的对照是 Claude 的建议，待核对。")
    w("- **MB 国籍（nationality_approx）、MB 出生年**：composer_master.csv（冻结）。PBSCR 只用 IMSLP 钢琴曲表或 GiantMIDI 候选表（2026 年复现）"
      "r3 对照表套用复核修正表后 usable 的配对；MAPS 用建议的 MB 作曲家（待核对）。")
    w("- **IMSLP 国籍分类、IMSLP 时期分类**：前几轮存盘的成员名单，不联网。PBSCR 按解码后的 key 逐字对；MAPS 经 MB 作曲家的 IMSLP 链接（本地 MB 库，只读）。")
    w("- 不同来源的标签不合并、不改名。(a) 有几个分类各算一次；(b) 有 n 个分类的每个算 1/n。百分比从原始分数舍入。")
    w("")
    w("## 联网")
    w("")
    w(md_table(["来源", "次数", "上限", "结果"], [
        ["GitHub", len(gh), LIMITS["gh"], "；".join(f"#{r['n']} {r['url']} → HTTP {r.get('status')}" for r in gh)],
        ["piano-midi.de", len(pmd), LIMITS["pmd"], "；".join(f"#{n} {u} → HTTP {s}，内容 {ln} 字节" for n, u, s, ln in pmd_status)]]))
    w("")
    w("piano-midi.de 第 1 次请求就返回 HTTP 418、空内容，判为网站拒绝自动请求，停掉；没有换 User-Agent 再试。"
      "User-Agent 只写通用的研究用途，没有个人信息。回应存在 new_corpora_step2/net/。")
    w("")

    w("## B. MAPS：bk、br 前缀和两对疑似重复")
    w("")
    w(f"### B.1 bk、br 开头的 MUS 曲子的 MIDI meta 事件（{len(targets)} 个 .mid）")
    w("")
    w(f"文字类 meta 事件（Text、Copyright、Track name、Instrument name、Lyric、Marker、Cue point 等）一共 {n_text} 个。")
    w("")
    rows_b = []
    for m in midi_rows[:len(targets)]:
        other = "、".join(f"{k} ×{v}" for k, v in sorted(m["others"].items()))
        rows_b.append([m["zip"], m["code"], m["fmt"], m["tracks"], "；".join(f"{t[2]}：{t[3]}" for t in m["texts"]) or "没有",
                       other.replace("0x51", "0x51 Set Tempo").replace("0x2F", "0x2F End of Track"), m["note_on"], m["txt_notes"]])
    w(md_table(["压缩包", "piece_code", "MIDI 格式", "轨道数", "文字 meta 事件原文", "其他 meta 事件", "note-on 数", ".txt 音符数"], rows_b))
    w("")
    w("结论：MIDI 里没有曲名、作曲家、版权或轨道名，说不清是谁；piano-midi.de 拒绝请求（见\"联网\"），所以 bk、br **维持待核对**。"
      "bk 没有确认是传统歌曲，所以没有按非人名处理，也没有改编者可记；它和 br 一样只单列，不算进作曲家统计。")
    w("")
    w("### B.2 两对疑似重复（.mid meta 曲名、.txt 音符表）")
    w("")
    for m in midi_rows[len(targets):]:
        pass
    dm = [m for m in midi_rows[len(targets):]]
    w("这些 .mid 也没有文字 meta 事件（" + "、".join(f"{m['zip']} {m['code']}" for m in dm) + f"：文字事件 {sum(len(m['texts']) for m in dm)} 个），所以没有 meta 曲名可比。"
      ".txt 音符表按起始时间、音高排序后比较：")
    w("")
    w(md_table(["piece_code 1（压缩包）", "piece_code 2（压缩包）", "音符数 1", "音符数 2", "前 50 个音高相同", "前 50 个起止时间相同（差 < 1e-6 秒）",
                "全部音高序列相同", "音高的多重集合相同", "逐个位置音高相同的比例", "起始时间最大差（秒）"],
               [[f"{d['a']}（{d['za']}）", f"{d['b']}（{d['zb']}）", f"{d['na']:,}", f"{d['nb']:,}", "是" if d["p50"] else "否",
                 "是" if d["t50"] else "否", "是" if d["pall"] else "否", "是" if d["multi"] else "否",
                 pct(d["pos"], max(d["na"], d["nb"])), f"{d['maxdt']:.3f}"] for d in dup_cmp]))
    w("")
    for (a, b), same in dup_same.items():
        w(f"- {a} 和 {b}：" + ("每一组比较的音符数和音高的多重集合都相同，至少一组的全部音高序列逐个相同，判为同一首曲子（下面重算时合并成 " + a + "）。" if same
                              else "音符数或音高的多重集合不同，判为不能确定是同一首，不合并。"))
    w("- 起止时间不同的那一组（ENSTDkCl）音符数和音高的多重集合相同，起始时间最多差 0.037 秒，逐个位置比有一部分音高不同；推测是时间有出入后按时间排序的先后变了，没有逐个核对。原表没有删任何行。")
    w("")

    w("## C. MAPS 重出的表（聊天里的 Claude 的核对，去重后）")
    w("")
    w("聊天里的 Claude 2026-11-23 凭曲目知识核对（没有逐个上网查证）：SMD 11 位 MB 对照全部判为对，Rachmaninoff 和 Rachmaninov 合并为同一人；"
      "MAPS 已填的 18 位全部判为对，" + "、".join(sorted(RAISED)) + " 的把握提高为\"高\"，burg、hay、muss 维持\"中\"。")
    w("")
    w("### C.1 前缀对照（更新后的把握程度）")
    w("")
    pcodes, prows = defaultdict(set), Counter()
    for r in maps:
        p = nc.maps_prefix(r["piece_code"])
        pcodes[p].add(canon.get(r["piece_code"], r["piece_code"]))
        prows[p] += 1
    w(md_table(["前缀", "不重复的曲子（去重后）", "录音行", "建议的作曲家", "把握（上一轮 → 这一轮）", "依据"],
               [[p, len(pcodes[p]), prows[p], nc.maps_label(p) or "（不填）", f"{nc.MAPS_PREFIX[p][2]} → {prefix[p][2]}",
                 nc.MAPS_PREFIX[p][1] + (f"；核对：{RAISED_NOTE[p]}" if p in RAISED_NOTE else "")] for p in sorted(pcodes)]))
    w("")
    w(f"### C.2 作曲家清单（{maps_den} 人；不算待核对的 " + "、".join(sorted(wait["prefixes"])) + f"：{len(wait['codes'])} 首、{wait['rows']} 行录音）")
    w("")
    rows_c = sorted(([mrow.at[g, "mb_name_latin"] if e["gid"] else e["name"], "、".join(sorted(e["prefixes"])), len(e["pieces"]), len(e["rec"]), e["rows"]]
                     for g, e in people.items()), key=lambda r: (-r[2], r[0]))
    w(md_table(["建议的作曲家（MB）", "前缀", "不重复的曲子", "不重复的（曲子, 钢琴）", "录音行"], rows_c))
    w("")
    w(f"合计：曲子 {maps_pieces}，（曲子, 钢琴）{maps_rec}，录音行 {maps_rows}。全部 MAPS：去重后曲子 "
      f"{len({canon.get(r['piece_code'], r['piece_code']) for r in maps})}（去重前 {len({r['piece_code'] for r in maps})}），录音行 {len(maps)}。")
    w("")

    def maps_tab(labf):
        c = defaultdict(lambda: [0, 0, 0])
        for g, e in people.items():
            lab = labf(g)
            c[lab][0] += 1
            c[lab][1] += len(e["pieces"])
            c[lab][2] += e["rows"]
        return c
    w(f"### C.3 MB 国籍（nationality_approx），配对：建议的 MB 作曲家（待核对，已经聊天里的 Claude 核对）")
    w("")
    c = maps_tab(lambda g: (mrow.at[g, "nationality_approx"] or "MB 没有国籍") if people[g]["gid"] else "没配 MB")
    w(md_table(["MB 国籍", "人数", "占人数", "曲子", "占曲子", "录音行", "占录音"],
               [[k, v[0], pct(v[0], maps_den), v[1], pct(v[1], maps_pieces), v[2], pct(v[2], maps_rows)]
                for k, v in sorted(c.items(), key=lambda x: (-x[1][0], -x[1][1], x[0]))]))
    w("")
    w("### C.4 IMSLP 国籍分类，配对：经建议的 MB 作曲家的 IMSLP 链接")
    w("")
    a, b = Counter(), Counter()
    has = 0
    for e in people.values():
        if e["cats"]:
            has += 1
            for l in e["cats"]:
                a[l] += 1
                b[l] += 1 / len(e["cats"])
    w(f"有分类的 {has}/{maps_den} 人；百分比的分母是有分类的人。")
    w("")
    w(md_table(["IMSLP 国籍分类", "(b) 人数", "(b) 占有分类者", "(a) 人次", "(a) 占有分类者"],
               [[l, num(b[l]), pct(b[l], has), a[l], pct(a[l], has)] for l in sorted(b, key=lambda x: (-b[x], x))]))
    w("")
    w("### C.5 MB 出生年，50 年一组")
    w("")
    c = maps_tab(lambda g: (group_of(mrow.at[g, "mb_birth_year"]) or "MB 没有出生年") if people[g]["gid"] else "没配 MB")
    order = {gname: i for i, gname in enumerate(nc.GROUPS + ["MB 没有出生年", "没配 MB"])}
    w(md_table(["出生年组", "人数", "占人数", "曲子", "占曲子", "录音行", "占录音"],
               [[k, v[0], pct(v[0], maps_den), v[1], pct(v[1], maps_pieces), v[2], pct(v[2], maps_rows)]
                for k, v in sorted(c.items(), key=lambda x: order[x[0]])]))
    w("")

    w("## D. 下载的 PBSCR 100 位作曲家名单")
    w("")
    g3 = [r for r in gh if r["url"].endswith("100_class_list.txt")]
    check(len(g3) == 1, "存盘里没有 100_class_list.txt 的下载")
    w(md_table(["项", "值"], [
        ["网址", g3[0]["url"]], ["下载时间（UTC）", g3[0]["time_utc"]], ["HTTP", g3[0]["status"]],
        ["所属提交", "16fbe00f530e3651eee4c8779ef271d5f55f20f0（2024-09-12T21:37:10Z，\"Update README.md\"；GitHub API commits/HEAD）"],
        ["仓库里的路径", "100_class_list.txt（仓库根目录；git blob 03b31838ba7a07b754b7cbadde2d494c5a4f81e5，和下载内容算出的相同）"],
        ["存到", "raw/pbscr/100_class_list.txt（原样，没有改）"], ["大小", f"{LIST100.stat().st_size:,} 字节，{len(lines100)} 行"],
        ["SHA-256", hashlib.sha256(LIST100.read_bytes()).hexdigest()]]))
    w("")
    w("仓库根目录还有 9_class_list.txt（176 字节）、100_class_dataset.zip、9_class_dataset.zip，Metadata/ 下有 100_class_metadata.json、9_class_metadata.json、"
      "all_metadata.json（18,470,528 字节，和 raw/PBSCR_all_metadata.json 大小相同，没有下载比对）。这些都没有下载。")
    w("")

    w("## E. PBSCR 的筛选分析")
    w("")
    w("### E.1 名单对上 PBSCR 元数据全集的 key")
    w("")
    hm = Counter(h for _, _, h in m100)
    w(f"100 位名单 {len(lines100)} 行：" + "、".join(f"{k} {v}" for k, v in hm.items()) + "。")
    bad = [(ln, k) for ln, k, h in m100 if h == "没对上"]
    if bad:
        w("")
        w(md_table(["名单原文", "解码后", "对照建议"], [[ln, k, "待核对"] for ln, k in bad]))
    w("")
    w("9 位名单（名字到 key 的对照是建议，待核对）：")
    w("")
    w(md_table(["论文写法", "建议的 key", "在 PBSCR 元数据全集", "在 100 位名单", "状态"], [list(x) + ["待核对"] for x in m9]))
    w("")
    w(f"三层的分母：全集 {lden['全集']:,} 人（去掉 3 个非人名），100 位 {lden['100 位']}，9 位 {lden['9 位']}。")
    w("")

    def three(rows_lab, a, b, has, multi, extra_note=""):
        head = ["", ] + [f"{L}" for L in layers]
        return head

    # E.2a MB nationality
    w("### E.2a MB 国籍（nationality_approx），三层并排")
    w("")
    nat = {L: Counter((pbr[k]["nat"] if pbr[k]["gid"] and pbr[k]["nat"] else ("没配 MB" if not pbr[k]["gid"] else "MB 没有国籍")) for k in ks)
           for L, ks in layers.items()}
    shown = [k for k, _ in nat["全集"].most_common() if k not in ("没配 MB", "MB 没有国籍")][:15]
    shown += [k for L in ("100 位", "9 位") for k in nat[L] if k not in shown and k not in ("没配 MB", "MB 没有国籍")]
    shown = list(dict.fromkeys(shown))
    rows_e = []
    for k in shown + ["其他", "MB 没有国籍", "没配 MB"]:
        row = [k]
        for Lname in layers:
            v = sum(n for kk, n in nat[Lname].items() if kk not in shown and kk not in ("MB 没有国籍", "没配 MB")) if k == "其他" else nat[Lname].get(k, 0)
            row.append(f"{v:,}（{pct(v, lden[Lname])}）")
        rows_e.append(row)
    w("每格：人数（占这一层人数）。列出全集前 15 个和在 100 位、9 位里出现的国籍，其余并成\"其他\"。")
    w("")
    w(md_table(["MB 国籍"] + [f"{Lname}（{lden[Lname]:,} 人）" for Lname in layers], rows_e))
    w("")

    # E.2b IMSLP categories
    ca, cb, ch = layer_counts("cats", True)
    w("### E.2b IMSLP 国籍分类，三层并排（解码后的 key 逐字对）")
    w("")
    w("有至少一个分类的人：" + "，".join(f"{Lname} {ch[Lname]:,}/{lden[Lname]:,}（{pct(ch[Lname], lden[Lname])}）" for Lname in layers)
      + "。每格：(b) 人数（占这一层有分类者）／(a) 人次。列出全集前 15 个和在 100 位、9 位里出现的分类。")
    w("")
    shown = [k for k, _ in sorted(cb["全集"].items(), key=lambda x: -x[1])[:15]]
    shown += [k for Lname in ("100 位", "9 位") for k in sorted(cb[Lname], key=lambda x: -cb[Lname][x]) if k not in shown]
    shown = list(dict.fromkeys(shown))
    rows_e = [[k] + [f"{num(cb[Lname].get(k, 0))}（{pct(cb[Lname].get(k, 0), ch[Lname])}）／{ca[Lname].get(k, 0):,}" for Lname in layers] for k in shown]
    w(md_table(["IMSLP 国籍分类"] + list(layers), rows_e))
    w("")

    # E.2c birth
    w("### E.2c MB 出生年，50 年一组，三层并排")
    w("")
    br = {L: Counter((group_of(pbr[k]["birth"]) if pbr[k]["gid"] and pbr[k]["birth"] else ("没配 MB" if not pbr[k]["gid"] else "MB 没有出生年")) for k in ks)
          for L, ks in layers.items()}
    order = nc.GROUPS + ["MB 没有出生年", "没配 MB"]
    w(md_table(["出生年组"] + [f"{Lname}（{lden[Lname]:,} 人）" for Lname in layers],
               [[gname] + [f"{br[Lname].get(gname, 0):,}（{pct(br[Lname].get(gname, 0), lden[Lname])}）" for Lname in layers]
                for gname in order if any(br[Lname].get(gname) for Lname in layers)]))
    w("")

    # E.2d periods
    pa, pbb, ph = layer_counts("periods", True)
    w("### E.2d IMSLP 时期分类，三层并排")
    w("")
    w("有时期分类的人：" + "，".join(f"{Lname} {ph[Lname]:,}/{lden[Lname]:,}" for Lname in layers) + "。每格：(b) 人数（占有分类者）／(a) 人次。")
    w("")
    w(md_table(["IMSLP 时期分类"] + list(layers),
               [[pn] + [f"{num(pbb[Lname].get(pn, 0))}（{pct(pbb[Lname].get(pn, 0), ph[Lname])}）／{pa[Lname].get(pn, 0):,}" for Lname in layers]
                for pn in period_names if any(pa[Lname].get(pn) for Lname in layers)]))
    w("")

    # E.2e selection rate
    w("### E.2e 每个 IMSLP 国籍分类的入选率（在 100 位里的人数 ÷ 在全集里的人数；只列全集 10 人以上的分类；人数按 (a)）")
    w("")
    sel = [(k, ca["全集"][k], ca["100 位"].get(k, 0)) for k in ca["全集"] if ca["全集"][k] >= 10]
    sel.sort(key=lambda x: (-x[1], x[0]))
    w(md_table(["IMSLP 国籍分类", "全集人数", "100 位人数", "入选率"], [[k, f"{n:,}", m, pct(m, n)] for k, n, m in sel]))
    w("")
    w(f"全部：{lden['100 位']}/{lden['全集']:,}（{pct(lden['100 位'], lden['全集'])}）；有国籍分类的：{ch['100 位']}/{ch['全集']:,}（{pct(ch['100 位'], ch['全集'])}）。")
    w("")

    # E.3 Latin
    w("### E.3 拉美 IMSLP 国籍分类")
    w("")
    present = [c for c in LATIN if c in cat_names]
    check(set(present) == set(LATIN), f"拉美分类有不在 130 个里的：{set(LATIN) - cat_names}")
    w("拉美分类按 Claude 定的清单取（130 个分类里的中南美和讲西、葡、法语的加勒比国家；Dominican people 可能指多米尼加共和国或多米尼克，没有核对；"
      "Jamaican、Curaçolean 没有算进去）。PBSCR 元数据全集的占比分母是有国籍分类的 "
      f"{ch['全集']:,} 人。其他名单照 out/bias_chapter/imslp_nationality_2022.md 第 3.2 节抄（(b) 人数和占有分类者），那里没有的写\"没算过\"。")
    w("")
    rows_l = []
    for c in LATIN:
        prevv = LATIN_PREV.get(c, ("没算过", "没算过", "没算过"))
        rows_l.append([c, ca["全集"].get(c, 0), f"{num(cb['全集'].get(c, 0))}（{pct(cb['全集'].get(c, 0), ch['全集'])}）",
                       ca["100 位"].get(c, 0), prevv[0], prevv[1], prevv[2]])
    w(md_table(["IMSLP 国籍分类", "PBSCR 全集 (a) 人数", "PBSCR 全集 (b)（占有分类者）", "100 位 (a)", "IMSLP 钢琴曲表 (b)",
                "GiantMIDI 作者候选表（2022）(b)", "GiantMIDI 候选表（2026 年复现）(b)"], rows_l))
    w("")
    lat_a = sum(1 for k in full_keys if set(pbr[k]["cats"]) & set(LATIN))
    w(f"PBSCR 全集里至少带一个拉美分类的 {lat_a} 人（占有分类者 {pct(lat_a, ch['全集'])}）；100 位里 "
      f"{sum(1 for k in keys100 if set(pbr[k]['cats']) & set(LATIN))} 人。")
    w("")

    # E.4 not in IMSLP piano table
    w("### E.4 全集里作品多、但不在 IMSLP 钢琴曲表里的作曲家（前 10 位，按作品数；每人最多 3 首，照原文）")
    w("")
    top = sorted((k for k in full_keys if not pbr[k]["in_im"]), key=lambda k: (-pbr[k]["n"], k))[:10]
    rows4 = []
    for k in top:
        for title, wk in list(pbr[k]["works"].items())[:3]:
            rows4.append([k, pbr[k]["n"], "是" if k in keys100 else "", wk.get("Work Title") or f"（没有 Work Title；元数据里的作品 key：{title}）",
                          wk.get("Instrumentation", "（没有这个字段）"), wk.get("Genre Categories", "（没有这个字段）")])
    w(md_table(["key", "作品数", "在 100 位", "Work Title", "Instrumentation", "Genre Categories"], rows4))
    w("")
    w("每人取 PBSCR 元数据里排在前面的 3 首（JSON 里的原顺序），没有挑选，不判断。")
    w("")

    # ---- CSVs and checks
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "pbscr_layers.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["key_解码", "作品数", "非人名", "在 100 位", "在 9 位", "在 IMSLP 钢琴曲表", "mb_gid", "MB 国籍（nationality_approx）",
                     "MB 出生年", "IMSLP 国籍分类", "IMSLP 时期分类"])
        for k, r in sorted(pbr.items(), key=lambda x: (-x[1]["n"], x[0])):
            cw.writerow([k, r["n"], "是" if r["excluded"] else "", "是" if k in keys100 else "", "是" if k in keys9 else "",
                         "是" if r["in_im"] else "", r["gid"], r["nat"], r["birth"], ";".join(r["cats"]), ";".join(r["periods"])])
    with open(out_dir / "maps_midi_check.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["压缩包", "piece_code", "包内 .mid", "MIDI 格式", "轨道数", "文字 meta 事件", "其他 meta 事件", "note-on 数", ".txt 音符数"])
        for m in midi_rows:
            cw.writerow([m["zip"], m["code"], m["file"], m["fmt"], m["tracks"], "；".join(f"{t[2]}：{t[3]}" for t in m["texts"]),
                         "；".join(f"{k} ×{v}" for k, v in sorted(m["others"].items())), m["note_on"], m["txt_notes"]])
    after = {p: sha8(BASE / p) for p in nc.FROZEN}
    check(after == before, "运行中冻结文件的指纹变了")
    w("## 自检")
    w("")
    w(f"- 14 个冻结文件开始和结束相同；上一轮 2 个文件 {PREV['bias_new_corpora.py']}、{PREV['out/bias_chapter/new_corpora.md']} 相同；"
      f"三个原始文件和 100_class_list.txt（{LIST100_SHA}）相同。")
    w(f"- 联网次数：GitHub {len(gh)}、piano-midi.de {len(pmd)}（分析时只读存盘）。")
    w("")
    out.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("ok", maps_den, maps_pieces, maps_rows, maps_rec, lden, dict(hm), dup_same)


if __name__ == "__main__":
    main()
