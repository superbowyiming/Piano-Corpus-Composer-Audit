"""Purpose A, a probe: how much could Wikidata's citizenship (P27) add where MusicBrainz has no nationality?

Read only, counts only, a probe: no existing file is changed, the frozen data (CLAUDE.md section 0) are not touched, and
the numbers do not go into the paper. The 14 frozen files are fingerprinted at the start and again at the end; both
must equal the fingerprints in CLAUDE.md section 0.

Usable and MB nationality come from bias_nationality_comparison_r3.frame_from (imported, not changed) on the reviewed r3
maps (stage1_r3_review.load_reviewed_map) and the frozen master, so they are the same as in nationality_comparison_r3.md.

Wikidata Query Service: one query for every human (P31 = Q5) with an IMSLP ID (P839): item, P839, date of birth (P569),
citizenship (P27, item and English label). On a timeout the query runs once more without the labels and the labels are
fetched with one small query. One more small query gets the English label and description of the sampled items.
Each raw response is saved in out/bias_chapter/wikidata_probe/; when a saved response exists it is read instead of
querying again, so rerunning the script does not query Wikidata. The User-Agent names a generic research client only.

Writes only: out/bias_chapter/wikidata_probe/ (raw responses and their metadata), out/bias_chapter/wikidata_probe.md,
out/bias_chapter/wikidata_probe_sample.md.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import requests

from bias_data_provenance import sha8
from bias_nationality_comparison_r3 import NEW_MASTER, NEW_MASTER_SHA, frame_from, read
from bias_unmatched_check import md_table, pct
from stage1_r3_review import load_reviewed_map

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "wikidata_probe"
REPORT = BASE_DIR / "out" / "bias_chapter" / "wikidata_probe.md"
SAMPLE_REPORT = BASE_DIR / "out" / "bias_chapter" / "wikidata_probe_sample.md"

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "PianoCorpusBiasProbe/0.1 (academic research on classical piano corpus metadata; read-only, one-off probe)"
TIMEOUT = 180
SEED = 20261122
SAMPLE_SIZE = 30
TOP = 20
N_EXAMPLES = 20

# CLAUDE.md section 0
FROZEN = {
    "validation/stage1_r3_review.csv": "76042586",
    "out/stage1_composer/composer_map_imslp_r3.csv": "9156533d",
    "out/stage1_composer/composer_map_giantmidi_r3.csv": "f7c38c42",
    "out/stage1_composer/composer_map_manual_checked_r3.csv": "2506ccd9",
    "out/stage3_composer_r3/composer_master.csv": "0940acdb",
    "out/stage3_composer_r3/composer_master_report.md": "26a01ec6",
    "out/stage3_composer_r3/composer_not_in_master.csv": "e360dd50",
    "out/bias_chapter/nationality_comparison_r3.md": "c36297d3",
    "out/bias_chapter/era_comparison.md": "90ad12e9",
    "validation/manual_checked_vs_mb_review_r3.csv": "72a9d82d",
    "stage1_r3_review.py": "811412f6",
    "stage3_composer_master_r3.py": "69b025e0",
    "bias_nationality_comparison_r3.py": "9e02b4d9",
    "bias_era_comparison.py": "db95b5b6",
}
EXPECTED_DEN = {"IMSLP": 10485, "repro": 27386}
EXPECTED_MB_NAT = {"IMSLP": 2833, "repro": 7459}
EXPECTED_IMSLP_ROWS = 53825
LABELS = {"IMSLP": "IMSLP", "repro": "GiantMIDI 候选表（2026 年复现）"}
SHORT = {"IMSLP": "IMSLP", "repro": "复现表"}

Q_MAIN = """SELECT ?item ?imslp ?dob ?cit ?citLabel WHERE {
  ?item wdt:P839 ?imslp ;
        wdt:P31 wd:Q5 .
  OPTIONAL { ?item wdt:P569 ?dob . }
  OPTIONAL {
    ?item wdt:P27 ?cit .
    OPTIONAL { ?cit rdfs:label ?citLabel . FILTER(LANG(?citLabel) = "en") }
  }
}"""
Q_MAIN_NOLABEL = """SELECT ?item ?imslp ?dob ?cit WHERE {
  ?item wdt:P839 ?imslp ;
        wdt:P31 wd:Q5 .
  OPTIONAL { ?item wdt:P569 ?dob . }
  OPTIONAL { ?item wdt:P27 ?cit . }
}"""
Q_LABELS = """SELECT ?cit ?citLabel WHERE {
  VALUES ?cit { %s }
  ?cit rdfs:label ?citLabel . FILTER(LANG(?citLabel) = "en")
}"""
Q_SAMPLE = """SELECT ?item ?label ?desc WHERE {
  VALUES ?item { %s }
  OPTIONAL { ?item rdfs:label ?label . FILTER(LANG(?label) = "en") }
  OPTIONAL { ?item schema:description ?desc . FILTER(LANG(?desc) = "en") }
}"""


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fingerprints() -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in FROZEN}


def run_query(name: str, query: str) -> tuple[dict | None, dict]:
    """POST one query, or read the saved response. Returns (json or None on failure, metadata)."""
    body, meta_path = RAW_DIR / f"{name}.json", RAW_DIR / f"{name}_meta.json"
    if meta_path.exists():  # saved before: success (body exists) or a recorded failure; never query again
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["reused"] = True
        return (json.loads(body.read_text(encoding="utf-8")) if body.exists() else None), meta
    started = datetime.now(timezone.utc)
    meta = {"name": name, "query": query, "endpoint": ENDPOINT, "user_agent": USER_AGENT, "started_utc": started.isoformat(timespec="seconds")}
    try:
        r = requests.post(ENDPOINT, data={"query": query, "format": "json"},
                          headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"}, timeout=TIMEOUT)
        meta.update(status=r.status_code, seconds=round((datetime.now(timezone.utc) - started).total_seconds(), 1))
        ok = r.status_code == 200
        data = r.json() if ok else None
    except (requests.RequestException, ValueError) as e:
        meta.update(status=None, error=f"{type(e).__name__}: {e}", seconds=round((datetime.now(timezone.utc) - started).total_seconds(), 1))
        ok, data, r = False, None, None
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if ok:
        body.write_bytes(r.content)
        meta["rows"] = len(data["results"]["bindings"])
    else:
        meta["error_body"] = (r.text[:2000] if r is not None else "")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    meta["reused"] = False
    return data, meta


def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def normalize_p839(v: str) -> str:
    s = unquote(v).replace("_", " ").strip()
    return s[len("Category:"):] if s.startswith("Category:") else s


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))
    run_at = datetime.now()

    # ---- A
    before = fingerprints()
    check(before == FROZEN, f"冻结文件的指纹和 CLAUDE.md 第 0 节不同：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")

    # ---- B
    queries = []
    data, meta = run_query("main", Q_MAIN)
    queries.append(meta)
    labels_from = "main"
    if data is None:
        data, meta = run_query("main_nolabel", Q_MAIN_NOLABEL)
        queries.append(meta)
        check(data is not None, f"两次查询都失败：{[q.get('status') or q.get('error') for q in queries]}")
        labels_from = "labels"
    rows = data["results"]["bindings"]
    item_p839 = defaultdict(set)
    item_dob = defaultdict(set)
    item_cit = defaultdict(set)
    cit_label: dict[str, str] = {}
    for b in rows:
        it = qid(b["item"]["value"])
        item_p839[it].add(b["imslp"]["value"])
        if "dob" in b:
            d = b["dob"]
            item_dob[it].add(d["value"][:10] if d["type"] == "literal" else "unknown value")
        if "cit" in b:
            c = b["cit"]
            cq = qid(c["value"]) if c["type"] == "uri" and "/entity/" in c["value"] else "unknown value"
            item_cit[it].add(cq)
            if "citLabel" in b:
                cit_label[cq] = b["citLabel"]["value"]
    if labels_from == "labels":
        cits = sorted(c for c in {c for s in item_cit.values() for c in s} if c.startswith("Q"))
        ldata, lmeta = run_query("citizenship_labels", Q_LABELS % " ".join(f"wd:{c}" for c in cits))
        queries.append(lmeta)
        check(ldata is not None, f"国家英文名的查询失败：{lmeta.get('status') or lmeta.get('error')}")
        for b in ldata["results"]["bindings"]:
            cit_label[qid(b["cit"]["value"])] = b["citLabel"]["value"]
    items = sorted(item_p839)

    def label(c: str) -> str:
        return cit_label.get(c, c)

    # ---- C
    raw_values = sorted({v for s in item_p839.values() for v in s})
    forms = Counter()
    for v in raw_values:
        forms["以 Category: 开头"] += v.startswith("Category:")
        forms["含下划线"] += "_" in v
        forms["含 % 编码"] += bool(re.search(r"%[0-9A-Fa-f]{2}", v))
        forms["含空格"] += " " in v
    norm_of = {v: normalize_p839(v) for v in raw_values}
    key_items = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            key_items[norm_of[v]].add(it)
    value_items = defaultdict(set)
    for it, vals in item_p839.items():
        for v in vals:
            value_items[v].add(it)
    multi_value = sum(1 for s in value_items.values() if len(s) > 1)
    multi_key = sum(1 for s in key_items.values() if len(s) > 1)
    multi_cit_items = sum(1 for it in items if len({c for c in item_cit[it]}) > 1)
    items_multi_p839 = sum(1 for it in items if len(item_p839[it]) > 1)
    distinct_norm_collide = sum(1 for k in key_items if len({v for v in raw_values if norm_of[v] == k}) > 1)

    # examples: % encoded first, then values without the prefix, then a seeded random fill
    rng_ex = random.Random(SEED)
    enc = [v for v in raw_values if "%" in v][:5]
    nopre = [v for v in raw_values if not v.startswith("Category:")][:3]
    rest = [v for v in raw_values if v not in enc and v not in nopre]
    examples = enc + nopre + sorted(rng_ex.sample(rest, N_EXAMPLES - len(enc) - len(nopre)))

    # ---- D
    master = read(NEW_MASTER).set_index("mb_gid")
    check(sha8(NEW_MASTER) == NEW_MASTER_SHA, "新总表指纹不对")
    frames = {"IMSLP": frame_from(load_reviewed_map("imslp")[0], master), "repro": frame_from(load_reviewed_map("giantmidi")[0], master)}
    all_map_keys = {s: set(load_reviewed_map(m)[0]["source_key"]) for s, m in (("IMSLP", "imslp"), ("repro", "giantmidi"))}
    match_counts = {}
    for s, f in frames.items():
        check(len(f) == EXPECTED_DEN[s], f"{s} 分母是 {len(f)}，应是 {EXPECTED_DEN[s]}")
        f["mb_nat"] = f["usable"] & (f["nat"] != "")
        check(int(f["mb_nat"].sum()) == EXPECTED_MB_NAT[s], f"{s} MB 有国籍的是 {int(f['mb_nat'].sum())}，应是 {EXPECTED_MB_NAT[s]}")
        f["wd_items"] = f["source_key"].map(lambda k: sorted(key_items.get(k, ())))
        f["wd_cits"] = f["wd_items"].map(lambda its: sorted({c for it in its for c in item_cit[it]}))
        f["wd_match"] = f["wd_items"].map(bool)
        f["wd_cit"] = f["wd_cits"].map(bool)
        match_counts[s] = (len(set(key_items) & all_map_keys[s]), int(f["wd_match"].sum()))
    check(int(frames["IMSLP"]["n"].sum()) == EXPECTED_IMSLP_ROWS, "IMSLP 行数分母不对")

    def four(f: pd.DataFrame, weight: str | None) -> list[int]:
        w = pd.Series(1, index=f.index) if weight is None else f[weight]
        return [int(w[f["mb_nat"] & f["wd_cit"]].sum()), int(w[f["mb_nat"] & ~f["wd_cit"]].sum()),
                int(w[~f["mb_nat"] & f["wd_cit"]].sum()), int(w[~f["mb_nat"] & ~f["wd_cit"]].sum())]

    # ---- F sample
    rng = random.Random(SEED)
    supp = {s: sorted(f.loc[~f["mb_nat"] & f["wd_cit"], "source_key"]) for s, f in frames.items()}
    pick = {"IMSLP": sorted(rng.sample(supp["IMSLP"], SAMPLE_SIZE)) if len(supp["IMSLP"]) > SAMPLE_SIZE else supp["IMSLP"]}
    pool = [k for k in supp["repro"] if k not in set(pick["IMSLP"])]
    pick["repro"] = sorted(rng.sample(pool, SAMPLE_SIZE)) if len(pool) > SAMPLE_SIZE else pool
    sample_items = sorted({it for s in pick for k in pick[s] for it in key_items[k]}, key=lambda q: int(q[1:]))
    sdata, smeta = run_query("sample_labels", Q_SAMPLE % " ".join(f"wd:{q}" for q in sample_items))
    queries.append(smeta)
    check(sdata is not None, f"样本英文名和描述的查询失败：{smeta.get('status') or smeta.get('error')}")
    s_label, s_desc = defaultdict(set), defaultdict(set)
    for b in sdata["results"]["bindings"]:
        it = qid(b["item"]["value"])
        if "label" in b:
            s_label[it].add(b["label"]["value"])
        if "desc" in b:
            s_desc[it].add(b["desc"]["value"])

    # ---- G: end fingerprints
    after = fingerprints()
    check(after == before, f"冻结文件的指纹在运行中变了：{ {p: (before[p], after[p]) for p in FROZEN if before[p] != after[p]} }")

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    w("# Wikidata 公民身份试探：MB 没有国籍的作曲家，Wikidata 能补多少")
    w("")
    w("**服务于用途 A（语料库偏差分析）。这是一次试探：只读、只数、只抽查，没有改任何现有文件，没有动冻结的数据（CLAUDE.md 第 0 节），这里的数字不进论文。**")
    w("")
    w(f"- 脚本：bias_wikidata_probe.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {run_at:%Y-%m-%d %H:%M}。")
    w("- usable 和 MB 国籍：导入 bias_nationality_comparison_r3.py 的 frame_from（没有改它），用复核修正表套用后的 r3 对照表和冻结的新总表，口径和 nationality_comparison_r3.md 相同。")
    w("- Wikidata 的 key 只按 P839 的值整理后和对照表 key **逐字**比较；对不上的不按名字猜，当作 Wikidata 没有。")
    w("- 原始结果在 out/bias_chapter/wikidata_probe/（每次查询一个 .json 和一个 _meta.json）。存盘的结果已存在时脚本直接读，不再查询 Wikidata。")
    w(f"- User-Agent：`{USER_AGENT}`（只写通用的研究用途，没有写个人信息）。")
    w("")
    w("## 0. 冻结文件的指纹（A 和 G）")
    w("")
    w(md_table(["文件", "CLAUDE.md 第 0 节", "运行开始（A）", "运行结束（G）"], [[p, FROZEN[p], before[p], after[p]] for p in FROZEN]))
    w("")
    w("14 个文件开始和结束时的指纹逐个相同，也和 CLAUDE.md 第 0 节相同。")
    w("")
    w("## 1. 查询（B）")
    w("")
    w("写脚本之前，为了看 P839 的写法，发过一次只取 5 行的测试查询（`SELECT ?item ?v WHERE { ?item wdt:P839 ?v ; wdt:P31 wd:Q5 . } LIMIT 5`，GET，成功），结果没有存盘、没有用在下面的数字里。")
    w("")
    for q in queries:
        w(f"### {q['name']}")
        w("")
        w(f"- 查询时间（UTC）：{q['started_utc']}；用时 {q.get('seconds')} 秒；HTTP 状态 {q.get('status')}；返回 {q.get('rows', '（失败）')} 行"
          + ("；这次运行读的是存盘结果" if q.get("reused") else "；这次运行实际查询") + "。")
        if q.get("error"):
            w(f"- 错误：{q['error']}")
        w("")
        w("```sparql")
        w(q["query"] if len(q["query"]) < 3000 else q["query"][:3000] + "\n...（VALUES 列表太长，截断；全文在 _meta.json）")
        w("```")
        w("")
    w(f"主查询返回 **{len(rows):,}** 行、**{len(items):,}** 个条目（人，P31 = Q5）、{len(raw_values):,} 个不同的 P839 值。"
      f"有出生日期的条目 {sum(1 for it in items if item_dob[it]):,} 个，有公民身份的条目 {sum(1 for it in items if item_cit[it]):,} 个，"
      f"公民身份的不同条目 {len({c for s in item_cit.values() for c in s}):,} 个，其中没有英文名的 {len([c for c in {c for s in item_cit.values() for c in s} if c not in cit_label]):,} 个（表里用条目 ID 代替）。")
    w("")
    w("## 2. P839 整理成 key（C）")
    w("")
    w("整理办法：网址解码（unquote）→ 下划线换成空格 → 去掉开头的 \"Category:\"。不改大小写、不去重音、不做其他规范化。P839 值的写法：")
    w("")
    w(md_table(["写法", "P839 值个数"], [[k, f"{v:,}"] for k, v in forms.items()] + [["P839 值合计", f"{len(raw_values):,}"]]))
    w("")
    w("整理前后的 20 个例子（先列含 % 编码的、再列不以 Category: 开头的，其余用种子 20261122 随机抽）：")
    w("")
    w(md_table(["#", "P839 原值", "整理后"], [[i, f"`{v}`", f"`{norm_of[v]}`"] for i, v in enumerate(examples, 1)]))
    w("")
    nopre_all = [v for v in raw_values if not normalize_p839(v) or not unquote(v).startswith("Category:")]
    w(f"不以 Category: 开头（解码后）的 P839 值 {len(nopre_all)} 个：有的是数字，有的像作品页名（例如上表第 3 到 5 个），整理后照样和 key 逐字比较，没有特别处理。")
    w("")
    rows_c = [[LABELS[s], f"{len(all_map_keys[s]):,}", f"{match_counts[s][0]:,}", f"{EXPECTED_DEN[s]:,}", f"{match_counts[s][1]:,}（{pct(match_counts[s][1], EXPECTED_DEN[s])}）"] for s in frames]
    w(md_table(["来源", "对照表全部 key（含非人名）", "逐字对上的 key", "分母（排除非人名）", "其中对上的"], rows_c))
    w("")
    w(f"- 一个 P839 值对应多个 Wikidata 条目的：**{multi_value}** 个值；整理后一个 key 对应多个条目的：{multi_key} 个。")
    w(f"- 有多个公民身份的条目：**{multi_cit_items:,}** 个（占 {len(items):,} 个条目的 {pct(multi_cit_items, len(items))}）。")
    w(f"- 一个条目有多个 P839 值的：{items_multi_p839:,} 个；不同的原值整理后变成同一个 key 的：{distinct_norm_collide} 个。")
    w("- 一个 key 对应几个条目时，公民身份取这几个条目的并集（第 3、4 节都这样算），样本表列出全部条目。")
    w("")
    w("## 3. 四类计数（D）")
    w("")
    w("分母是排除非人名后的全部 key（和 nationality_comparison_r3.md 相同）。\"MB 有国籍\" = usable 且 nationality_approx 非空；\"Wikidata 有公民身份\" = key 逐字对上的条目里至少一个有 P27。")
    w("")
    head = ["来源", "分母", "MB 有、Wikidata 有", "MB 有、Wikidata 没有", "MB 没有、Wikidata 有（补充组）", "两边都没有"]
    rows_d = []
    for s, f in frames.items():
        c = four(f, None)
        rows_d.append([f"{LABELS[s]}（key）", f"{len(f):,}"] + [f"{x:,}（{pct(x, len(f))}）" for x in c])
    fi = frames["IMSLP"]
    c = four(fi, "n")
    rows_d.append(["IMSLP（行）", f"{EXPECTED_IMSLP_ROWS:,}"] + [f"{x:,}（{pct(x, EXPECTED_IMSLP_ROWS)}）" for x in c])
    w(md_table(head, rows_d))
    w("")
    for s, f in frames.items():
        mb, wd = int(f["mb_nat"].sum()), int((f["mb_nat"] | f["wd_cit"]).sum())
        w(f"- {LABELS[s]}：MB 有国籍 {mb:,}（{pct(mb, len(f))}）；MB 或 Wikidata 至少一边有 {wd:,}（{pct(wd, len(f))}）。"
          f"对上了 Wikidata 条目、但条目没有公民身份的 key {int((f['wd_match'] & ~f['wd_cit']).sum()):,} 个。")
    w("")
    w("## 4. Wikidata 公民身份的分布（E）")
    w("")
    w("只看 Wikidata 有公民身份的 key，按 MB 有没有国籍分两组。用 Wikidata 的英文名原样列（不合并、不改成今天的国家）；一个 key 有几个公民身份就各算一次，所以百分比加起来可以超过 100%。百分比的分母是这一组的 key 数。")
    w("")
    sub = 0
    for s, f in frames.items():
        for gname, sel in (("MB 有国籍", f["mb_nat"] & f["wd_cit"]), ("MB 没有国籍（补充组）", ~f["mb_nat"] & f["wd_cit"])):
            sub += 1
            g = f[sel]
            cnt = Counter(c for cs in g["wd_cits"] for c in cs)
            multi = int((g["wd_cits"].map(len) > 1).sum())
            w(f"### 4.{sub} {LABELS[s]}：{gname}（{len(g):,} 个 key；有多个公民身份的 {multi:,} 个，{pct(multi, len(g))}）")
            w("")
            top = sorted(cnt.items(), key=lambda kv: (-kv[1], label(kv[0])))[:TOP]
            w(md_table(["#", "公民身份（英文名）", "Wikidata ID", "key 数", "占这一组"], [[i, label(c), c, f"{n:,}", pct(n, len(g))] for i, (c, n) in enumerate(top, 1)]))
            w("")
    w("## 5. 抽查样本（F）")
    w("")
    w(f"补充组 IMSLP {len(supp['IMSLP']):,} 个 key、复现表 {len(supp['repro']):,} 个 key。用 random.Random({SEED}) 先从 IMSLP 补充组（按 key 排序）抽 {SAMPLE_SIZE} 个，"
      f"再用同一个随机数生成器从复现表补充组里去掉和 IMSLP 样本同名的 key 之后（剩 {len(pool):,} 个）抽 {SAMPLE_SIZE} 个。实际抽到 IMSLP {len(pick['IMSLP'])} 个、复现表 {len(pick['repro'])} 个，"
      f"涉及 {len(sample_items)} 个 Wikidata 条目。样本表在 out/bias_chapter/wikidata_probe_sample.md。")
    w("")
    text = "\n".join(L) + "\n"

    S: list[str] = []
    S.append("# Wikidata 试探的抽查样本")
    S.append("")
    S.append("**服务于用途 A（语料库偏差分析）。试探，没有改冻结数据，数字不进论文。** 补充组 = MB 没有国籍、Wikidata 有公民身份的 key。"
             f"种子 {SEED}；规则见 out/bias_chapter/wikidata_probe.md 第 5 节。英文名和英文描述来自查询 sample_labels，出生日期和公民身份来自主查询；"
             "一个 key 对应几个条目时，条目之间用 ‖ 隔开，一个条目有几个值时用；隔开。行数是这个 key 在来源里的行数（n_rows）。")
    S.append("")
    srows = []
    for s in ("IMSLP", "repro"):
        nmap = dict(zip(frames[s]["source_key"], frames[s]["n"]))
        for k in pick[s]:
            its = sorted(key_items[k], key=lambda q: int(q[1:]))
            srows.append([SHORT[s], k, " ‖ ".join(its), " ‖ ".join("；".join(sorted(s_label[i])) or "（没有英文名）" for i in its),
                          " ‖ ".join("；".join(sorted(s_desc[i])) or "（没有英文描述）" for i in its),
                          " ‖ ".join("；".join(sorted(item_dob[i])) or "（没有）" for i in its),
                          " ‖ ".join("；".join(label(c) for c in sorted(item_cit[i], key=label)) for i in its), f"{nmap[k]:,}"])
    S.append(md_table(["来源", "key", "Wikidata 条目 ID", "英文名", "英文描述", "出生日期", "全部公民身份（英文名原样）", "行数"], srows))
    S.append("")
    sample_text = "\n".join(S) + "\n"

    for t in (text, sample_text):
        check("—" not in t, "报告里有 em dash")
    REPORT.write_text(text, encoding="utf-8")
    SAMPLE_REPORT.write_text(sample_text, encoding="utf-8")
    check(fingerprints() == FROZEN, "写报告之后冻结文件的指纹变了")
    print(f"wrote {REPORT} and {SAMPLE_REPORT}; script {script_sha}; queries {[ (q['name'], q.get('status'), q.get('rows'), q.get('reused')) for q in queries]}")
    print("rows", len(rows), "items", len(items), "values", len(raw_values), "match", match_counts)
    for s, f in frames.items():
        print(s, four(f, None), "rows" if s == "IMSLP" else "", four(f, "n") if s == "IMSLP" else "")


if __name__ == "__main__":
    main()
