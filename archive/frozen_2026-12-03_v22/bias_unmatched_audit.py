"""Purpose A (corpus bias chapter): random-sample audit of the composers that did not match MusicBrainz.

Question: of the composers without a usable MB match, how many have a plausible candidate in MB when the search is
looser than stage 1? The script only lists candidates. It does not judge whether a candidate is the same person,
and it adopts no match.

Read-only. Reads out/stage1_composer/composer_map_{imslp,giantmidi}.csv, out/bias_chapter/nationality_comparison.md,
raw/full_music_pieces.tsv and the local MusicBrainz database (read-only session, closed explicitly).
Writes exactly one file: out/checks/unmatched_audit_<date>.md (--out writes elsewhere; the judged report out/bias_chapter/unmatched_audit.md and other existing files are refused).
All checks run before the file is written.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from rapidfuzz import fuzz, process

from bias_data_provenance import sha8
from bias_unmatched_check import md_table, pct
from stage1_composer_alignment import DB_CONFIG, flip_comma_name, is_excluded, normalize

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
COMPARISON = BASE_DIR / "out" / "bias_chapter" / "nationality_comparison.md"
RAW_REPRO = BASE_DIR / "raw" / "full_music_pieces.tsv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "unmatched_audit.md"  # the reviewed report; not overwritten (2026-12-03, v21)
DEFAULT_OUT = BASE_DIR / "out" / "checks" / f"unmatched_audit_{datetime.now():%Y-%m-%d}.md"

SEED = 20261118
SAMPLE_SIZE = 100
MAX_CANDIDATES = 3
SIMILARITY_CUTOFF = 0.85  # difflib ratio; only applies to candidates found by similarity alone
FETCH = 50_000
CHUNK = 100_000

SOURCES = {"IMSLP": ("composer_map_imslp.csv", "IMSLP"), "repro": ("composer_map_giantmidi.csv", "GiantMIDI 候选表（2026 年复现）")}
EXPECTED_UNMATCHED = {"IMSLP": 7579, "repro": 19508}
EXPECTED_SCOPE = {"IMSLP": (6881, 1067), "repro": (17149, 3136)}  # no_artist keys; of those with n_rows >= 5 (unmatched_check.md A.0)

PARTICLES = {"d", "de", "di", "da", "del", "della", "dello", "dei", "degli", "du", "des", "la", "le", "van", "von", "vom",
             "zu", "zur", "der", "den", "ter", "ten", "te", "af", "av", "dos", "das", "do", "el", "al"}
METHODS = {"exact": "去重音、不分大小写后完全相同（name、sort_name 或 alias）",
           "word_order": "词序颠倒后相同",
           "particle": "去掉 d'、van、von、de 等前缀后相同",
           "hyphen_space": "连字符、空格、撇号互换或去掉后相同",
           "surname_firstname": "姓相同，第一个名相同",
           "surname_initial": "姓相同，第一个名的首字母相同",
           "surname_only": "来源只有一个词，只比姓",
           "similar": f"difflib 相似度 >= {SIMILARITY_CUTOFF}"}
RANK = {m: i for i, m in enumerate(METHODS)}
TOKEN = re.compile(r"[^\W_]+")


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text)


def core(items: list[str]) -> list[str]:
    """Tokens without name particles; the tokens themselves if nothing else is left."""
    return [t for t in items if t not in PARTICLES] or items


def parse_key(key: str) -> dict:
    """Search forms of one source key ("Surname, Given" or a single string)."""
    text = normalize(key)
    forms = {text, normalize(flip_comma_name(key))}
    if "," in text:
        surname, given = (part.strip() for part in text.split(",", 1))
        forms.add(f"{given} {surname}".strip())
        sur, giv = core(tokens(surname)), core(tokens(given))
    else:
        all_tokens = core(tokens(text))
        sur, giv = all_tokens[-1:], all_tokens[:-1]
    forms.discard("")
    every = tokens(text)
    flipped = tokens(normalize(flip_comma_name(key)))
    return {"key": key, "forms": sorted(forms), "sur": sur, "first": giv[0] if giv else "",
            "sorted": " ".join(sorted(every)), "no_particle": " ".join(sorted(core(every))),
            "compact": {"".join(every), "".join(flipped)}}


class Search:
    """Collects, for every sampled key, the MB artists found by each loose method."""

    def __init__(self, parsed: list[dict]):
        self.parsed = parsed
        self.hits: dict[int, dict[int, dict]] = defaultdict(dict)
        self.exact, self.sorted, self.no_particle, self.compact, self.queries = (defaultdict(set) for _ in range(5))
        self.surnames = defaultdict(list)
        for i, p in enumerate(parsed):
            for form in p["forms"]:
                self.exact[form].add(i)
                self.queries[form].add(i)
            self.sorted[p["sorted"]].add(i)
            self.no_particle[p["no_particle"]].add(i)
            for c in p["compact"]:
                self.compact[c].add(i)
            if p["sur"]:
                self.surnames[p["sur"][-1]].append(i)
        self.query_list = sorted(self.queries)
        self.chunk: dict[str, list[tuple]] = defaultdict(list)
        self.n_strings = 0

    def add(self, i: int, rec: tuple, method: str) -> None:
        artist, kind, raw, norm = rec
        hit = self.hits[i].setdefault(artist, {"methods": set(), "strings": {}})
        hit["methods"].add(method)
        hit["strings"][(kind, raw)] = norm

    def surname_methods(self, norm: str, toks: list[str], rec: tuple) -> None:
        if "," in norm:
            left, right = norm.split(",", 1)
            sur_side, giv_side = core(tokens(left)), core(tokens(right))
            options = [(sur_side, giv_side)]
        else:
            plain = core(toks)
            options = None
        last = (options[0][0][-1] if options[0][0] else "") if options else (core(toks)[-1] if toks else "")
        for i in self.surnames.get(last, ()):
            p = self.parsed[i]
            if options:
                sur_side, giv_side = options[0]
                if sur_side != p["sur"]:
                    continue
            else:
                n = len(p["sur"])
                if plain[-n:] != p["sur"]:
                    continue
                giv_side = plain[:-n]
            if not p["first"]:
                self.add(i, rec, "surname_only")
            elif giv_side and giv_side[0] == p["first"]:
                self.add(i, rec, "surname_firstname")
            elif giv_side and giv_side[0][0] == p["first"][0]:
                self.add(i, rec, "surname_initial")

    def feed(self, artist: int, kind: str, raw: str) -> None:
        norm = normalize(raw)
        if not norm:
            return
        self.n_strings += 1
        rec = (artist, kind, raw, norm)
        toks = tokens(norm)
        for i in self.exact.get(norm, ()):
            self.add(i, rec, "exact")
        for i in self.sorted.get(" ".join(sorted(toks)), ()):
            self.add(i, rec, "word_order")
        for i in self.no_particle.get(" ".join(sorted(core(toks))), ()):
            self.add(i, rec, "particle")
        for i in self.compact.get("".join(toks), ()):
            self.add(i, rec, "hyphen_space")
        if toks:
            self.surname_methods(norm, toks, rec)
        self.chunk[norm].append(rec)
        if len(self.chunk) >= CHUNK:
            self.flush()

    def flush(self) -> None:
        if not self.chunk:
            return
        names = list(self.chunk)
        scores = process.cdist(self.query_list, names, scorer=fuzz.ratio, score_cutoff=SIMILARITY_CUTOFF * 100, dtype=np.uint8, workers=-1)
        for q, c in zip(*np.nonzero(scores)):
            for i in self.queries[self.query_list[q]]:
                for rec in self.chunk[names[c]]:
                    self.add(i, rec, "similar")
        self.chunk = defaultdict(list)


SEARCH_TESTS = [  # (source key, MB string, method that must be found; None = nothing may be found)
    ("Beethoven, Ludwig van", "Ludwig van Beethoven", "exact"),
    ("Albert, Eugen d'", "Eugen d’Albert", "exact"),
    ("Dvořák, Antonín", "ANTONIN DVORAK", "exact"),
    ("Liszt, Ferenc", "Liszt Ferenc", "word_order"),
    ("Falla, Manuel de", "Manuel Falla", "particle"),
    ("Saint-Saëns, Camille", "Camille Saint Saens", "hyphen_space"),
    ("Vanderbilt, Anne", "Anne Van der Bilt", "hyphen_space"),
    ("Smith, John Henry", "John Smith", "surname_firstname"),
    ("Smith, John Henry", "J. Smith", "surname_initial"),
    ("Smith, John Henry", "Smith, Jonathan", "surname_initial"),
    ("Tchaikovsky, Pyotr", "Pyotr Tchaikovski", "similar"),
    ("Smith, John", "Smith, Mary", None),
    ("Smith, John", "Robert Jones", None),
]


def search_tests() -> int:
    """Known answers for the loose search; the script stops if one fails."""
    for key, mb_string, expected in SEARCH_TESTS:
        search = Search([parse_key(key)])
        search.feed(1, "name", mb_string)
        search.flush()
        found = search.hits.get(0, {}).get(1, {}).get("methods", set())
        check((not found) if expected is None else expected in found, f"搜索自检没通过：{key} 对 {mb_string}，找到 {sorted(found)}，预期 {expected}")
    return len(SEARCH_TESTS)


def similarity(forms: list[str], norm: str) -> float:
    return max(SequenceMatcher(None, f, norm, autojunk=False).ratio() for f in forms)


def scan(conn, search: Search, limit: int | None) -> dict[str, int]:
    counts = {}
    for label, sql, kinds in (("artist", "SELECT id, name, sort_name FROM musicbrainz.artist", ("name", "sort_name")),
                              ("artist_alias", "SELECT artist, name, sort_name FROM musicbrainz.artist_alias", ("alias", "alias_sort_name"))):
        cur = conn.cursor(name=f"scan_{label}")
        cur.itersize = FETCH
        cur.execute(sql + (f" LIMIT {int(limit)}" if limit else ""))
        n = 0
        for artist, first, second in cur:
            search.feed(artist, kinds[0], first)
            if second and second != first:
                search.feed(artist, kinds[1], second)
            n += 1
            if n % 500_000 == 0:
                print(f"  {label}: {n:,}", flush=True)
        cur.close()
        counts[label] = n
    search.flush()
    return counts


def artist_counts(cur, ids: list[int], composer_type: int) -> dict[int, tuple[int, int, int]]:
    """artist id -> (works in any relation, works as composer, recordings credited or linked)."""
    cur.execute("SELECT entity0, count(DISTINCT entity1) FROM musicbrainz.l_artist_work WHERE entity0 = ANY(%s) GROUP BY 1", (ids,))
    works = dict(cur.fetchall())
    cur.execute("SELECT w.entity0, count(DISTINCT w.entity1) FROM musicbrainz.l_artist_work w JOIN musicbrainz.link l ON l.id = w.link "
                "WHERE w.entity0 = ANY(%s) AND l.link_type = %s GROUP BY 1", (ids, composer_type))
    composer = dict(cur.fetchall())
    cur.execute("SELECT artist, count(DISTINCT rec) FROM ("
                "SELECT acn.artist, r.id AS rec FROM musicbrainz.artist_credit_name acn JOIN musicbrainz.recording r ON r.artist_credit = acn.artist_credit "
                "WHERE acn.artist = ANY(%s) UNION SELECT entity0, entity1 FROM musicbrainz.l_artist_recording WHERE entity0 = ANY(%s)) x GROUP BY 1", (ids, ids))
    recordings = dict(cur.fetchall())
    return {a: (int(works.get(a, 0)), int(composer.get(a, 0)), int(recordings.get(a, 0))) for a in ids}


def artist_details(cur, ids: list[int]) -> dict[int, dict]:
    cur.execute("SELECT a.id, a.gid::text, a.name, t.name, a.begin_date_year, a.end_date_year, ar.name FROM musicbrainz.artist a "
                "LEFT JOIN musicbrainz.artist_type t ON t.id = a.type LEFT JOIN musicbrainz.area ar ON ar.id = a.area WHERE a.id = ANY(%s)", (ids,))
    return {r[0]: {"gid": r[1], "name": r[2], "type": r[3] or "（没有标类型）", "years": f"{'' if r[4] is None else int(r[4])}-{'' if r[5] is None else int(r[5])}", "area": r[6] or "（空）"}
            for r in cur.fetchall()}


def rank_candidates(search: Search, cur, composer_type: int) -> list[dict]:
    """For every sampled key: the number of candidates and the best MAX_CANDIDATES, by similarity."""
    pools = []
    for i, p in enumerate(search.parsed):
        pool = []
        for artist, hit in search.hits.get(i, {}).items():
            scored = {s: similarity(p["forms"], n) for s, n in hit["strings"].items()}
            best_string = max(sorted(scored, key=lambda s: (s[0], s[1])), key=lambda s: scored[s])
            score = scored[best_string]
            methods = set(hit["methods"])
            if score < SIMILARITY_CUTOFF:
                methods.discard("similar")
            if methods:
                exact_kinds = {s[0] for s, n in hit["strings"].items() if n in p["forms"]}
                pool.append({"artist": artist, "score": score, "methods": sorted(methods, key=RANK.get), "rank": min(RANK[m] for m in methods),
                             "string": best_string, "exact_kinds": exact_kinds})
        pools.append(sorted(pool, key=lambda c: (-c["score"], c["rank"], c["artist"])))
    tied = sorted({c["artist"] for pool in pools for c in pool if len(pool) and c["score"] >= pool[min(MAX_CANDIDATES, len(pool)) - 1]["score"]})
    counts = artist_counts(cur, tied, composer_type) if tied else {}
    results = []
    for pool in pools:
        limit = pool[min(MAX_CANDIDATES, len(pool)) - 1]["score"] if pool else 0
        top = [c for c in pool if c["score"] >= limit]
        top.sort(key=lambda c: (-c["score"], c["rank"], -counts[c["artist"]][1], -counts[c["artist"]][2], c["artist"]))
        results.append({"n_pool": len(pool), "top": top[:MAX_CANDIDATES],
                        "exact_name": any(c["exact_kinds"] & {"name", "sort_name"} for c in pool),
                        "exact_alias": any(c["exact_kinds"] & {"alias", "alias_sort_name"} for c in pool),
                        "best_rank": min((c["rank"] for c in pool), default=None)})
    shown = sorted({c["artist"] for r in results for c in r["top"]})
    details = artist_details(cur, shown) if shown else {}
    for r in results:
        for c in r["top"]:
            c.update(details[c["artist"]])
            c["counts"] = counts[c["artist"]]
    return results


def candidate_text(c: dict, no: int) -> str:
    works, composer, recordings = c["counts"]
    kind, raw = c["string"]
    via = "" if raw == c["name"] else f"；命中的写法（{kind}）：{raw}"
    return (f"{no}. {c['name']}；{c['type']}；{c['years']}；{c['area']}；作品 {works:,}（composer {composer:,}）；录音 {recordings:,}；"
            f"相似度 {c['score']:.3f}；办法 {', '.join(c['methods'])}{via}；gid {c['gid']}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)  # v21: the default is a new file in out/checks/
    ap.add_argument("--max-mb-rows", type=int, default=None, help="test only: scan the first N rows of each MB table")
    args = ap.parse_args()
    check(args.out.resolve() != OUT_FILE.resolve() and (args.out.resolve() == DEFAULT_OUT.resolve() or not args.out.exists()),
          "不覆盖已有的报告，请用别的 --out")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    check(args.max_mb_rows is None or args.out.resolve() != DEFAULT_OUT.resolve(), "--max-mb-rows 只能和 --out 一起用来测试")
    script_sha = sha8(Path(__file__))
    n_tests = search_tests()

    # ---- populations
    main_table = COMPARISON.read_text(encoding="utf-8").split("## 2. 主表：按作曲家数", 1)[1].split("### 2.1", 1)[0]
    line = re.search(r"^\| 没配上 MB \| ([\d,]+)（[^|]*\| [\d,]+（[^|]*\| ([\d,]+)（", main_table, re.M)
    check(line is not None, "nationality_comparison.md 的主表里找不到\"没配上 MB\"这一行")
    in_report = {"IMSLP": int(line.group(1).replace(",", "")), "repro": int(line.group(2).replace(",", ""))}
    check(in_report == EXPECTED_UNMATCHED, f"主表里没配上的总数是 {in_report}，预期 {EXPECTED_UNMATCHED}")

    pops, samples = {}, {}
    for s, (file_name, _) in SOURCES.items():
        m = pd.read_csv(STAGE1 / file_name, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        m["n"] = m["n_rows"].astype(int)
        pop = m[(m["usable_for_corpus"] != "yes") & ~m["source_key"].map(is_excluded)].copy()
        check(len(pop) == EXPECTED_UNMATCHED[s], f"{s} 没配上的 key 是 {len(pop):,}，预期 {EXPECTED_UNMATCHED[s]:,}")
        check(pop["source_key"].is_unique, f"{s} 的 key 有重复")
        pop["reason"] = [r or meth for r, meth in zip(pop["unmatched_reason"], pop["method"])]
        no_artist = pop[pop["reason"] == "no_artist"]
        scope = (len(no_artist), int((no_artist["n"] >= 5).sum()))
        check(scope == EXPECTED_SCOPE[s], f"{s} 的 no_artist 范围是 {scope}，预期 {EXPECTED_SCOPE[s]}")
        pops[s] = pop.set_index("source_key", drop=False)
        drawn = random.Random(SEED).sample(sorted(pop["source_key"]), SAMPLE_SIZE)
        samples[s] = pops[s].loc[drawn].reset_index(drop=True)

    # ---- years of the re-run table, straight from raw/
    raw = pd.read_csv(RAW_REPRO, sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding="utf-8")
    check(list(raw.columns) == ["surname", "firstname", "music", "nationality", "birth", "death"], f"复现表的列是 {list(raw.columns)}")
    raw["key"] = raw["surname"].str.strip() + ", " + raw["firstname"].str.strip()
    wanted = set(samples["repro"]["source_key"])
    raw_years = {k: sorted(set(zip(g["birth"], g["death"]))) for k, g in raw[raw["key"].isin(wanted)].groupby("key")}
    check(wanted == set(raw_years), f"这些样本 key 在复现表里找不到：{sorted(wanted - set(raw_years))[:5]}")
    check(all(len(v) == 1 for v in raw_years.values()), "有样本 key 在复现表里有不止一种生卒年")
    years_text = {k: f"{v[0][0]}-{v[0][1]}" for k, v in raw_years.items()}
    check(not any(re.search(r"\.0\b", t) for t in years_text.values()), "复现表的生卒年里有小数点")

    # ---- MB search
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        conn.set_session(readonly=True)
        cur = conn.cursor()
        cur.execute("SELECT extname FROM pg_extension WHERE extname = 'pg_trgm'")
        check(not cur.fetchall(), "数据库已经启用了 pg_trgm，这个脚本是按没有启用写的")
        cur.execute("SELECT installed_version IS NULL, default_version FROM pg_available_extensions WHERE name = 'pg_trgm'")
        trgm = cur.fetchone()
        cur.execute("SELECT id FROM musicbrainz.link_type WHERE name = 'composer' AND entity_type0 = 'artist' AND entity_type1 = 'work'")
        ids = cur.fetchall()
        check(len(ids) == 1, f"composer（artist 到 work）的 link_type 有 {len(ids)} 个")
        composer_type = ids[0][0]
        conn.rollback()
        results, scanned, n_strings = {}, {}, {}
        for s in SOURCES:
            print(f"scanning MB for {s}", flush=True)
            search = Search([parse_key(k) for k in samples[s]["source_key"]])
            scanned[s] = scan(conn, search, args.max_mb_rows)
            n_strings[s] = search.n_strings
            conn.rollback()
            results[s] = rank_candidates(search, cur, composer_type)
            conn.rollback()
        cur.close()
    finally:
        conn.close()
    if args.max_mb_rows is None:
        check(scanned["IMSLP"] == scanned["repro"], f"两次扫描的 MB 行数不同：{scanned}")

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# 没配上 MB 的作曲家：随机抽样检查")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 用户不相信 IMSLP 和 GiantMIDI 候选表（2026 年复现，下面简称复现表）各有七成作曲家配不上 MB，怀疑是拼写写法等匹配问题。"
      "这份报告从两边没配上的作曲家里各随机抽 100 个，用比阶段 1 宽松的办法在本地 MB 里找候选。")
    w("")
    w(f"- 脚本：bias_unmatched_audit.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}；随机种子 {SEED}。")
    w("- 只读：没有改任何匹配、override、现有脚本和现有输出，数据库连接是只读的。")
    w("- **候选只是名字相近，不等于同一个人。** 这份报告不判断是不是同一个人，判断交给聊天里的 Claude 和用户。")
    w("")
    w("## 0. 和 unmatched_check.md 的关系")
    w("")
    w("[已核对] out/bias_chapter/unmatched_check.md 的相近名字检查（A 节）范围是 no_artist 且 n_rows >= 5 的 key，n_rows < 5 的长尾没有查。这份报告的抽样不按行数筛选，长尾也会抽到。")
    w("")
    w(md_table(["来源", "no_artist 全部 key", "其中 n_rows >= 5（unmatched_check.md 查过的范围）", "占比"],
               [[SOURCES[s][1], f"{EXPECTED_SCOPE[s][0]:,}", f"{EXPECTED_SCOPE[s][1]:,}", pct(EXPECTED_SCOPE[s][1], EXPECTED_SCOPE[s][0])] for s in SOURCES]))
    w("")
    w("## 1. 没配上的总数和原因分布")
    w("")
    w("没配上 = usable_for_corpus 不是 yes，按 is_excluded 排除非人名。总数和 out/bias_chapter/nationality_comparison.md 主表的\"没配上 MB\"一行相同："
      + "；".join(f"{SOURCES[s][1]} **{EXPECTED_UNMATCHED[s]:,}**" for s in SOURCES) + "。原因取 composer_map 的 unmatched_reason，这一列为空的（配到了但不能用）写 method。")
    w("")
    table = []
    for s in SOURCES:
        pop, smp = pops[s], samples[s]
        order = pop["reason"].value_counts()
        for reason, n in order.items():
            n_smp = int((smp["reason"] == reason).sum())
            table.append([SOURCES[s][1], reason, f"{int(n):,}", pct(int(n), len(pop)), f"{int(pop.loc[pop['reason'] == reason, 'n'].sum()):,}", n_smp])
        table.append([SOURCES[s][1], "合计", f"{len(pop):,}", "100.00%", f"{int(pop['n'].sum()):,}", len(smp)])
    w(md_table(["来源", "原因", "全部 key", "占全部 key", "全部行", "样本 key（共 100）"], table))
    w("")
    w("## 2. 找候选的办法")
    w("")
    w(f"每个样本 key 和 MB 全部 artist 的 name、sort_name，以及全部 alias 的 name、sort_name 比较（artist {scanned['IMSLP']['artist']:,} 行，alias {scanned['IMSLP']['artist_alias']:,} 行）。不限类型，Person、Group 都算。比较前用阶段 1 的 normalize（去重音、不分大小写）。")
    w("")
    w(md_table(["办法", "含义"], [[m, t] for m, t in METHODS.items()]))
    w("")
    w(f"- 自检：{n_tests} 条已知答案的例子（例如 \"Albert, Eugen d'\" 对 \"Eugen d’Albert\"、\"Vanderbilt, Anne\" 对 \"Anne Van der Bilt\"）全部通过，不通过脚本会停。")
    w(f"- 前缀表：{'、'.join(sorted(PARTICLES))}。")
    state = "可以安装但没有启用" if trgm and trgm[0] else "状态不明"
    w(f"- **pg_trgm：** 这个数据库里{state}（可用版本 {trgm[1] if trgm else '无'}）。这一步只读，没有执行 CREATE EXTENSION，所以用 Python 的 difflib 代替：先用 rapidfuzz 的 fuzz.ratio >= {SIMILARITY_CUTOFF * 100:.0f} 预筛（这个分数不低于 difflib 的分数，不会漏掉 difflib 过线的），再用 difflib 打分。")
    w(f"- 相似度：key 的几种写法（\"姓, 名\"、\"名 姓\"）和命中字符串的 difflib ratio 取最大值。只靠相似度找到的候选要 >= {SIMILARITY_CUTOFF}（这个门槛是这次选的，门槛越低候选越多，偶然相近的也越多）。")
    w(f"- 每个 key 最多列 {MAX_CANDIDATES} 个候选，按相似度从高到低；相似度相同时依次看办法的先后、composer 作品数、录音数、artist id。\"候选总数\"是没有截断之前的数。")
    w("- 作品数是 artist 在任何关系下连到的不同作品，括号里是其中 composer 关系的；录音数是 artist credit 署名的录音和 artist 到 recording 关系连到的录音的并集。生卒年是 MB 的 begin、end 年份（Group 是成立和解散年份）。")
    w("")
    w("## 3. 汇总")
    w("")
    w("\"名字完全相同\"：候选的 name、sort_name 或 alias 去重音、不分大小写后，和 key 的 \"姓, 名\" 或 \"名 姓\" 写法完全相同。")
    w("")
    table = []
    for s in SOURCES:
        res = results[s]
        has = sum(1 for r in res if r["n_pool"])
        exact_any = sum(1 for r in res if r["exact_name"] or r["exact_alias"])
        exact_name = sum(1 for r in res if r["exact_name"])
        table.append([SOURCES[s][1], len(res), has, exact_any, exact_name, exact_any - exact_name, len(res) - has])
    w(md_table(["来源", "样本 key", "有候选的 key", "候选名字完全相同的 key", "其中 name 或 sort_name 相同", "其中只有 alias 相同", "没有候选的 key"], table))
    w("")
    w("### 3.1 按每个 key 最强的办法")
    w("")
    w("一个 key 可能被几种办法找到，这里只算排在最前的一种。")
    w("")
    labels = list(METHODS)
    table = [[m] + [sum(1 for r in results[s] if r["best_rank"] == RANK[m]) for s in SOURCES] for m in labels]
    table.append(["无"] + [sum(1 for r in results[s] if r["best_rank"] is None) for s in SOURCES])
    table.append(["合计"] + [len(results[s]) for s in SOURCES])
    w(md_table(["最强的办法"] + [SOURCES[s][1] for s in SOURCES], table))
    w("")
    w("### 3.2 按阶段 1 的原因")
    w("")
    table = []
    for s in SOURCES:
        groups: dict[str, list] = defaultdict(list)
        for reason, r in zip(samples[s]["reason"], results[s]):
            groups[reason].append(r)
        for reason, rs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            table.append([SOURCES[s][1], reason, len(rs), sum(1 for r in rs if r["n_pool"]), sum(1 for r in rs if r["exact_name"] or r["exact_alias"])])
    w(md_table(["来源", "阶段 1 的原因", "样本 key", "有候选的 key", "候选名字完全相同的 key"], table))
    w("")
    w("## 4. 样本逐行")
    w("")
    for no, s in enumerate(SOURCES, 1):
        w(f"### 4.{no} {SOURCES[s][1]}（{SAMPLE_SIZE} 个，按抽样顺序）")
        w("")
        w("候选的字段顺序：MB 名字；类型；生卒年；area；作品数（composer 关系）；录音数；相似度；办法；gid。")
        w("")
        head = ["序号", "来源", "key", "n_rows", "阶段 1 的原因"] + (["复现表的生卒年"] if s == "repro" else []) + ["候选总数", "候选"]
        table = []
        for i, (rec, r) in enumerate(zip(samples[s].to_dict("records"), results[s]), 1):
            cands = "<br>".join(candidate_text(c, j) for j, c in enumerate(r["top"], 1)) or "无"
            table.append([i, SOURCES[s][1], rec["source_key"], rec["n"], rec["reason"]] + ([years_text[rec["source_key"]]] if s == "repro" else []) + [r["n_pool"], cands])
        w(md_table(head, table))
        w("")

    text = "\n".join(L) + "\n"
    check(not any("—" in ln for ln in text.split("\n") if not ln.startswith("| ")), "报告的说明文字里有 em dash")  # table cells quote MB names as they are
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    for s in SOURCES:
        res = results[s]
        print(s, "with candidates", sum(1 for r in res if r["n_pool"]), "exact", sum(1 for r in res if r["exact_name"] or r["exact_alias"]), "strings", n_strings[s], "scanned", scanned[s])


if __name__ == "__main__":
    main()
