"""Stage 1c summary.

Reads the stage-1 outputs in out/stage1_composer/, the stage-1b backup in archive/out_stage1b/, raw/ (read only) and the local
MusicBrainz database (SELECT only). Writes:
  out/stage1_composer/stage1c_summary.md
  out/stage1_composer/composer_changes_1c.csv
  out/stage1_composer/composer_artist_without_works_review.csv
Run after stage1c_baseline.py and stage1_composer_alignment.py.
"""
from __future__ import annotations

import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pandas as pd
import psycopg2

from stage1_composer_alignment import (
    DB_CONFIG,
    EXCLUDED_METHOD,
    LINK_TYPE_QUERY,
    REQUIRED_LINK_TYPES,
    first_year,
    run_normalize_tests,
)
from stage1c_baseline import map_stats

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUT_DIR = BASE_DIR / "out" / "stage1_composer"
BACKUP_DIR = BASE_DIR / "archive" / "out_stage1b"
SOURCES = {
    "IMSLP": "composer_map_imslp.csv",
    "MAESTRO": "composer_map_maestro.csv",
    "GiantMIDI": "composer_map_giantmidi.csv",
}
SEED = 20261112
YEAR_LIKE = re.compile(r"^-?\d+\.\d+$")


# ---------------------------------------------------------------- helpers
def read_out(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def year(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text == "" or text.lower() == "nan":
        return ""
    return str(int(float(text)))


def cell(value: object) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def md_table(columns: list[str], rows: list[list[object]]) -> list[str]:
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        lines.append("| " + " | ".join(cell(value) for value in row) + " |")
    return lines


def pct(numerator: int, denominator: int) -> str:
    return f"{numerator:,}/{denominator:,} ({numerator / denominator:.2%})" if denominator else f"{numerator}/0 (N/A)"


def is_hit(method: str) -> bool:
    return method not in {"unmatched", EXCLUDED_METHOD, ""}


def norm_url(url: str) -> str:
    """lower-case scheme and host, percent-decode, '_' -> ' ', drop #fragment and trailing '/'."""
    parts = urlsplit(str(url).strip())
    path = unquote(parts.path).replace("_", " ")
    query = unquote(parts.query).replace("_", " ")
    text = f"{parts.scheme.lower()}://{parts.netloc.lower()}{path}"
    if query:
        text += "?" + query
    return text.rstrip("/")


# ---------------------------------------------------------------- database
def fetch_db() -> dict:
    connection = psycopg2.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(LINK_TYPE_QUERY)
            link_rows = cursor.fetchall()
            triples = defaultdict(list)
            for row in link_rows:
                triples[(row[1], row[2], row[3])].append(int(row[0]))
            ids = {}
            for label, triple in REQUIRED_LINK_TYPES.items():
                assert len(triples.get(triple, [])) == 1, f"link_type {triple}: {triples.get(triple)}"
                ids[label] = triples[triple][0]

            cursor.execute(
                "SELECT locale, primary_for_locale, count(*) FROM musicbrainz.artist_alias "
                "GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 15"
            )
            alias_locales = cursor.fetchall()

            cursor.execute("SELECT count(*) FROM musicbrainz.url WHERE url ILIKE '%imslp.org%'")
            imslp_url_total = cursor.fetchone()[0]

            link_stats = {}
            for table, url_col, other in (("l_artist_url", "entity1", "entity0"), ("l_url_work", "entity0", "entity1")):
                cursor.execute(
                    f"""
                    SELECT lt.id, lt.name, lt.entity_type0, lt.entity_type1, u.url
                    FROM musicbrainz.{table} AS x
                    JOIN musicbrainz.url AS u ON u.id = x.{url_col}
                    JOIN musicbrainz.link AS l ON l.id = x.link
                    JOIN musicbrainz.link_type AS lt ON lt.id = l.link_type
                    WHERE u.url ILIKE '%%imslp.org%%'
                    ORDER BY u.url
                    """
                )
                link_stats[table] = cursor.fetchall()

            cursor.execute(
                """
                SELECT w.id, w.gid, w.name, u.url, lt.name
                FROM musicbrainz.l_url_work AS x
                JOIN musicbrainz.url AS u ON u.id = x.entity0
                JOIN musicbrainz.work AS w ON w.id = x.entity1
                JOIN musicbrainz.link AS l ON l.id = x.link
                JOIN musicbrainz.link_type AS lt ON lt.id = l.link_type
                WHERE u.url ILIKE '%%imslp.org%%'
                """
            )
            work_urls = cursor.fetchall()

            cursor.execute(
                """
                SELECT law.entity1 AS work_id, a.gid
                FROM musicbrainz.l_artist_work AS law
                JOIN musicbrainz.link AS l ON l.id = law.link
                JOIN musicbrainz.artist AS a ON a.id = law.entity0
                WHERE l.link_type = %s
                  AND law.entity1 IN (
                      SELECT x.entity1 FROM musicbrainz.l_url_work AS x
                      JOIN musicbrainz.url AS u ON u.id = x.entity0
                      WHERE u.url ILIKE '%%imslp.org%%')
                """,
                (ids["composer"],),
            )
            work_composers = defaultdict(set)
            for work_id, gid in cursor.fetchall():
                work_composers[int(work_id)].add(str(gid))

            # every artist-work relation (any type) on the IMSLP-linked works, to explain disagreements
            cursor.execute(
                """
                SELECT law.entity1 AS work_id, a.gid::text, a.name, lt.name
                FROM musicbrainz.l_artist_work AS law
                JOIN musicbrainz.link AS l ON l.id = law.link
                JOIN musicbrainz.link_type AS lt ON lt.id = l.link_type
                JOIN musicbrainz.artist AS a ON a.id = law.entity0
                WHERE law.entity1 IN (
                      SELECT x.entity1 FROM musicbrainz.l_url_work AS x
                      JOIN musicbrainz.url AS u ON u.id = x.entity0
                      WHERE u.url ILIKE '%%imslp.org%%')
                """
            )
            work_relations = defaultdict(lambda: defaultdict(set))
            artist_names = {}
            for work_id, gid, name, lt_name in cursor.fetchall():
                work_relations[int(work_id)][gid].add(lt_name)
                artist_names[gid] = name
    finally:
        connection.close()
    return {
        "link_rows": link_rows,
        "ids": ids,
        "alias_locales": alias_locales,
        "imslp_url_total": imslp_url_total,
        "link_stats": link_stats,
        "work_urls": work_urls,
        "work_composers": work_composers,
        "work_relations": work_relations,
        "artist_names": artist_names,
    }


def fetch_artist_details(gids: set[str]) -> dict[str, dict]:
    """name, dates, n_composer_works and IMSLP link types for a small set of artist gids."""
    if not gids:
        return {}
    connection = psycopg2.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT a.gid::text, a.name, a.sort_name, a.begin_date_year, a.end_date_year,
                       (SELECT count(DISTINCT law.entity1) FROM musicbrainz.l_artist_work law
                          JOIN musicbrainz.link l ON l.id = law.link
                          JOIN musicbrainz.link_type lt ON lt.id = l.link_type
                         WHERE law.entity0 = a.id AND lt.name = 'composer'
                           AND lt.entity_type0 = 'artist' AND lt.entity_type1 = 'work') AS n_works,
                       (SELECT string_agg(lt.name || ':' || u.url, ' ; ') FROM musicbrainz.l_artist_url lau
                          JOIN musicbrainz.url u ON u.id = lau.entity1
                          JOIN musicbrainz.link l ON l.id = lau.link
                          JOIN musicbrainz.link_type lt ON lt.id = l.link_type
                         WHERE lau.entity0 = a.id AND u.url ILIKE '%%imslp.org%%') AS imslp_links
                FROM musicbrainz.artist a WHERE a.gid::text = ANY(%s)
                """,
                (list(gids),),
            )
            return {
                row[0]: {"name": row[1], "sort_name": row[2], "birth": row[3], "death": row[4], "n_works": row[5], "imslp_links": row[6] or ""}
                for row in cursor.fetchall()
            }
    finally:
        connection.close()


# ---------------------------------------------------------------- sections
def section_normalize() -> list[str]:
    results = run_normalize_tests()
    passed = sum(ok for _, ok, _ in results)
    lines = ["## 1. 规范化函数测试", "", f"结果：**{passed}/{len(results)} 通过**。阶段 1 脚本运行时先跑这组断言，任何一条失败脚本就停止。", ""]
    lines += md_table(["测试", "结果", "规范化后的值"], [[d, "通过" if ok else "失败", detail] for d, ok, detail in results])
    lines += [
        "",
        "说明：",
        "- 来源和 MB 两侧用的是同一个 `normalize()`（在 stage1_composer_alignment.py 里）。",
        "- 新增：连字符 U+2010、U+2011、U+2012、U+2013、U+2212 统一为 `-`；撇号 U+2019、U+2018、U+02BC 统一为 `'`。",
        "- 新增：翻转 \"姓, 名\" 时，如果名字部分以撇号结尾（如 `Albert, Charles d'`），翻转后不加空格，得到 `Charles d'Albert`。"
        "核对数据库后发现 MB 里这个人叫 `\"Charles d'Albert\"`（普通 ASCII 撇号），所以 CLAUDE.md 里\"很可能是弯撇号\"的推测不成立，真正原因是翻转时多出的空格。",
        "- 已知副作用（旧版就有）：NFKD 会把西里尔字母 `й` 拆成 `и` 加短音符，然后音符被去掉，所以 `Римский` 变成 `римскии`。两侧一致，不影响匹配。",
        "",
    ]
    return lines


def section_link_types(db: dict) -> list[str]:
    lines = [
        "## 2. link_type 查询（第 8 节第 2 项）",
        "",
        "查询原文：",
        "```sql",
        LINK_TYPE_QUERY.strip(),
        "```",
        "",
        f"阶段 1 按 (name, entity_type0, entity_type1) 取 id 并断言唯一，结果：{db['ids']}。",
        "",
        "要点（均来自下表）：",
        "- `composer` 这个名字有两个 id：55（artist→release）和 168（artist→work）。旧版脚本只按名字建字典，能取到 168 只是因为它排在后面。现在改为三元组取 id。",
        "- work→work 的 `parts` 是 **281**，不是另一个 AI 说的 278。哪一端是整体、哪一端是部分仍**未核对**，阶段 2 再查。",
        "- MB 里挂在 work 上的 IMSLP 链接用的是 `download for free`（url→work），不是名为 IMSLP 的关系，见第 10 节。",
        "- 阶段 1 取 artist 的 IMSLP 链接时，现在限定为 link_type 754（IMSLP, artist→url），旧版只看 URL 是否含 imslp.org。",
        "",
        f"完整结果（{len(db['link_rows'])} 行）：",
        "",
    ]
    lines += md_table(["id", "name", "entity_type0", "entity_type1", "link_phrase"], [list(row) for row in db["link_rows"]])
    return lines + [""]


def section_exclusions(new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 3. 非人名排除清单（第 8 节第 4 项）", "", "规则：Anonymous、Various、Traditional、以 \" - Pseudonym\" 结尾、以 \"Folk Songs,\" 开头（不区分大小写）。被排除的不计入覆盖率分母。", ""]
    for source, frame in new_maps.items():
        excluded = frame[frame["method"] == EXCLUDED_METHOD].copy()
        excluded["n"] = excluded["n_rows"].astype(int)
        lines.append(f"### {source}：{len(excluded)} 个 key，{excluded['n'].sum():,} 行")
        lines.append("")
        if len(excluded):
            lines += md_table(["source_key", "n_rows"], excluded.sort_values(["n", "source_key"], ascending=[False, True])[["source_key", "n_rows"]].values.tolist())
        lines.append("")
    return lines


def build_changes(old_maps: dict[str, pd.DataFrame], new_maps: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for source, filename in SOURCES.items():
        old = old_maps[source].set_index("source_key")
        new = new_maps[source].set_index("source_key")
        for key in sorted(set(old.index) | set(new.index)):
            o = old.loc[key] if key in old.index else None
            n = new.loc[key] if key in new.index else None
            old_method, new_method = ("" if o is None else o["method"]), ("" if n is None else n["method"])
            old_gid, new_gid = ("" if o is None else o["mb_gid"]), ("" if n is None else n["mb_gid"])
            if old_method != new_method or old_gid != new_gid:
                rows.append({
                    "source_file": filename,
                    "source": source,
                    "source_key": key,
                    "n_rows": int((n if n is not None else o)["n_rows"]),
                    "old_method": old_method,
                    "new_method": new_method,
                    "old_mb_gid": old_gid,
                    "new_mb_gid": new_gid,
                })
    return pd.DataFrame(rows, columns=["source_file", "source", "source_key", "n_rows", "old_method", "new_method", "old_mb_gid", "new_mb_gid"])


def explain_change(row, details: dict[str, dict], new_map_row: pd.Series | None) -> str:
    old = details.get(row.old_mb_gid, {})
    new = details.get(row.new_mb_gid, {})
    notes = []
    if row.old_method.startswith("imslp_url"):
        links = old.get("imslp_links", "")
        if links and not any(part.startswith("IMSLP:") for part in links.split(" ; ")):
            notes.append(f"旧 artist 的 imslp.org 链接不属于 IMSLP 关系类型（{links}），新版只认 link_type 754")
    if new_map_row is not None and new_map_row["method"] == "unmatched":
        notes.append(f"新 unmatched_reason={new_map_row['unmatched_reason']}")
    if old and new:
        notes.append(f"旧 {old['name']!r}（作品 {old['n_works']}）→ 新 {new['name']!r}（作品 {new['n_works']}）")
    return "；".join(notes) or "未能自动判断，需人工看"


def section_changes(changes: pd.DataFrame, new_maps: dict[str, pd.DataFrame]) -> list[str]:
    old_hit = changes["old_method"].map(is_hit)
    new_hit = changes["new_method"].map(is_hit)
    gained = changes[~old_hit & new_hit]
    lost = changes[old_hit & ~new_hit]
    gid_changed = changes[old_hit & new_hit & (changes["old_mb_gid"] != changes["new_mb_gid"])]
    method_only = changes[old_hit & new_hit & (changes["old_mb_gid"] == changes["new_mb_gid"])]
    other = changes[~old_hit & ~new_hit]

    detail_gids = set(lost["old_mb_gid"]) | set(gid_changed["old_mb_gid"]) | set(gid_changed["new_mb_gid"])
    details = fetch_artist_details({gid for gid in detail_gids if gid})
    new_index = {source: frame.set_index("source_key") for source, frame in new_maps.items()}

    lines = [
        "## 4. 重跑前后变化清单",
        "",
        f"逐个 key 比较 archive/out_stage1b/ 的旧 map 和 out/stage1_composer/ 的新 map。有变化的 key 共 {len(changes):,} 个，全部写在 `out/stage1_composer/composer_changes_1c.csv`。",
        "",
    ]
    summary_rows = []
    for source in SOURCES:
        s = changes["source"] == source
        summary_rows.append([
            source,
            f"{(s & ~old_hit & new_hit).sum():,} 个 / {changes.loc[s & ~old_hit & new_hit, 'n_rows'].sum():,} 行",
            f"{(s & old_hit & ~new_hit).sum():,}",
            f"{(s & old_hit & new_hit & (changes['old_mb_gid'] != changes['new_mb_gid'])).sum():,}",
            f"{(s & old_hit & new_hit & (changes['old_mb_gid'] == changes['new_mb_gid'])).sum():,}",
            f"{(s & ~old_hit & ~new_hit).sum():,}",
        ])
    lines += md_table(["来源", "新增命中（作曲家 / 行）", "丢失命中", "mb_gid 变化", "method 变但 gid 不变", "仍未命中、method 有变化"], summary_rows)
    lines += ["", "注意：这张表只比较 method 和 mb_gid（与 composer_changes_1c.csv 一致）。未命中 key 的 unmatched_reason 变化不在这里，见第 5 节各来源的 b 小节。", ""]

    lines += [f"### 4.1 丢失命中：{len(lost)} 个", ""]
    if len(lost):
        lines += md_table(
            ["来源", "source_key", "n_rows", "old_method", "new_method", "old_mb_gid", "自动诊断"],
            [[r.source, r.source_key, r.n_rows, r.old_method, r.new_method, r.old_mb_gid,
              explain_change(r, details, new_index[r.source].loc[r.source_key] if r.source_key in new_index[r.source].index else None)]
             for r in lost.itertuples()],
        )
    else:
        lines.append("没有丢失命中。")
    lines.append("")

    lines += [f"### 4.2 mb_gid 发生变化：{len(gid_changed)} 个", ""]
    if len(gid_changed):
        lines += md_table(
            ["来源", "source_key", "n_rows", "old_method", "new_method", "old_mb_gid", "new_mb_gid", "自动诊断"],
            [[r.source, r.source_key, r.n_rows, r.old_method, r.new_method, r.old_mb_gid, r.new_mb_gid,
              explain_change(r, details, new_index[r.source].loc[r.source_key])]
             for r in gid_changed.itertuples()],
        )
    else:
        lines.append("没有 mb_gid 变化。")
    lines.append("")

    lines += [f"### 4.3 method 变了但 mb_gid 没变：{len(method_only)} 个", ""]
    if len(method_only):
        transitions = Counter(zip(method_only["old_method"], method_only["new_method"]))
        lines += md_table(["old_method → new_method", "个数"], [[f"{a} → {b}", n] for (a, b), n in transitions.most_common()])
        lines.append("")
        lines += md_table(["来源", "source_key", "n_rows", "old_method", "new_method"], method_only.sort_values("n_rows", ascending=False)[["source", "source_key", "n_rows", "old_method", "new_method"]].head(30).values.tolist())
    lines.append("")

    if len(other):
        lines += [f"### 4.4 仍未命中，但 method 有变化：{len(other)} 个（前 30）", ""]
        lines += md_table(["来源", "source_key", "n_rows", "old_method", "new_method"], other.sort_values("n_rows", ascending=False)[["source", "source_key", "n_rows", "old_method", "new_method"]].head(30).values.tolist())
        lines.append("")

    risky = gained[gained["new_method"].map(lambda m: m in {"name", "alias"} or m.endswith("_ambiguous"))].copy()
    risky = risky.sort_values(["n_rows", "source_key"], ascending=[False, True])
    lines += [f"### 4.5 新增命中里 method 为 name、alias 或 *_ambiguous 的：共 {len(risky)} 个，前 30 个供人工核对", ""]
    rows = []
    for r in risky.head(30).itertuples():
        m = new_index[r.source].loc[r.source_key]
        rows.append([r.source, r.source_key, r.n_rows, r.new_method, m["mb_name"], m["mb_sort_name"], year(m["mb_birth_year"]), year(m["mb_death_year"]), m["n_composer_works"], r.new_mb_gid])
    lines += md_table(["来源", "source_key", "n_rows", "method", "mb_name", "mb_sort_name", "mb 生", "mb 卒", "composer 作品数", "mb_gid"], rows)
    lines.append("")

    gained_methods = Counter(gained["new_method"])
    lines += ["### 4.6 新增命中按 method 分布", ""]
    lines += md_table(["method", "个数"], [[k, v] for k, v in gained_methods.most_common()])
    return lines + [""]


def section_source(source: str, old_stats: dict[str, int], new_frame: pd.DataFrame, validation: pd.DataFrame, candidates: pd.DataFrame) -> list[str]:
    new_stats = map_stats(new_frame)
    lines = [f"## 5.{list(SOURCES).index(source) + 1} {source}", ""]

    lines += ["### a. 重跑前后对比", ""]
    lines += md_table(
        ["指标", "重跑前（archive/out_stage1b）", "重跑后（out/stage1_composer/）"],
        [
            ["作曲家 key 数", f"{old_stats['composer_keys']:,}", f"{new_stats['composer_keys']:,}"],
            ["排除 key / 行", f"{old_stats['excluded_keys']} / {old_stats['excluded_rows']:,}", f"{new_stats['excluded_keys']} / {new_stats['excluded_rows']:,}"],
            ["命中作曲家数", f"{old_stats['hit_keys']:,}", f"{new_stats['hit_keys']:,}"],
            ["行加权覆盖率（排除项不计入分母）", pct(old_stats["hit_rows"], old_stats["eligible_rows"]), pct(new_stats["hit_rows"], new_stats["eligible_rows"])],
        ],
    )
    lines.append("")

    lines += ["### b. unmatched_reason 分类", ""]
    reason_rows = []
    for reason in ("no_artist", "artist_without_works", "name_mismatch_candidate"):
        reason_rows.append([
            reason,
            f"{old_stats.get('reason_keys:' + reason, 0):,} / {old_stats.get('reason_rows:' + reason, 0):,}",
            f"{new_stats.get('reason_keys:' + reason, 0):,} / {new_stats.get('reason_rows:' + reason, 0):,}",
        ])
    lines += md_table(["reason", "重跑前 key / 行", "重跑后 key / 行"], reason_rows)
    lines.append("")

    lines += ["### c. method 分布", ""]
    methods = sorted({k.split(":", 1)[1] for k in list(old_stats) + list(new_stats) if k.startswith("method:")})
    lines += md_table(["method", "重跑前", "重跑后"], [[m, old_stats.get("method:" + m, 0), new_stats.get("method:" + m, 0)] for m in methods])
    n_amb = sum(v for k, v in new_stats.items() if k.startswith("method:") and k.endswith("_ambiguous"))
    lines += ["", f"重跑后 *_ambiguous 合计：**{n_amb}** 个 key（所有候选见 `out/stage1_composer/composer_ambiguous_review.csv`，随机 20 个见第 6 节）。", ""]

    lines += ["### d. 精度校验", ""]
    if source == "GiantMIDI":
        g = validation[validation["validation_type"] == "GiantMIDI_birth_death"].copy()
        counts = Counter(g["category"])
        lines.append(f"已命中、且 src_birth 和 src_death 都不是 \"unknown\" 的作曲家共 {len(g):,} 个：")
        lines.append("")
        lines += md_table(["类别", "个数", "占比"], [[c, counts.get(c, 0), f"{counts.get(c, 0) / len(g):.2%}" if len(g) else ""] for c in ("相等", "相差 1 年以内", "不一致", "mb_year_missing")])
        lines += ["", "（mb_year_missing = MB 的生年或卒年为空，无法比较。）", ""]
        bad = g[g["category"] == "不一致"].copy()
        bad["n"] = bad["n_rows"].astype(int)
        bad = bad.sort_values(["n", "source_key"], ascending=[False, True])
        d_birth = (bad["src_birth"].astype(int) - bad["mb_birth_year"].astype(int)).abs()
        d_death = (bad["src_death"].astype(int) - bad["mb_death_year"].astype(int)).abs()
        both_far = bad[(d_birth > 10) & (d_death > 10)]
        lines += [
            f"不一致的细分：只有生年或只有卒年差 1 年以上的 {((d_birth <= 1) ^ (d_death <= 1)).sum()} 个；生卒都差 1 年以上的 {((d_birth > 1) & (d_death > 1)).sum()} 个；"
            f"生卒都差 10 年以上的 {len(both_far)} 个，其 method 分布 {dict(Counter(both_far['method']))}。",
            "imslp_url 是精确键，这类不一致多半是 GiantMIDI 自带年份有错（例如下表 Byrd 1623-2013、Milhaud 1500-1892）；"
            "基于名字的（sort_name、alias、*_ambiguous）且生卒都差 10 年以上的，最值得人工看，全部列在本表之后。",
            "",
        ]
        lines.append(f"不一致共 {len(bad)} 个，按 n_rows 降序前 30：")
        lines.append("")
        lines += md_table(["source_key", "n_rows", "src 生-卒", "mb 生-卒", "mb_name", "method"],
                          [[r.source_key, r.n_rows, f"{year(r.src_birth)}-{year(r.src_death)}", f"{year(r.mb_birth_year)}-{year(r.mb_death_year)}", r.mb_name, r.method] for r in bad.head(30).itertuples()])
        name_based = both_far[~both_far["method"].str.startswith("imslp_url")]
        lines += ["", f"基于名字匹配、生卒都差 10 年以上的全部 {len(name_based)} 个（疑似误配，需人工判断）：", ""]
        lines += md_table(["source_key", "n_rows", "src 生-卒", "mb 生-卒", "mb_name", "method", "mb_gid"],
                          [[r.source_key, r.n_rows, f"{year(r.src_birth)}-{year(r.src_death)}", f"{year(r.mb_birth_year)}-{year(r.mb_death_year)}", r.mb_name, r.method, r.mb_gid] for r in name_based.itertuples()])
        lines.append("")
    if source == "IMSLP":
        imslp_v = validation[validation["validation_type"] == "IMSLP_year_before_birth_plus_5"].copy()
        imslp_v["s"] = imslp_v["share"].astype(float)
        imslp_v = imslp_v.sort_values("s", ascending=False)
        lines.append(f"已命中且 mb_birth_year 非空的作曲家中，src_year_first < mb_birth_year + 5 的行占比超过 30% 的共 **{len(imslp_v)}** 个（全部列出）。"
                     "注意 src_year_first 可能是出版年或修订年，不一定是创作年，这里只用来找可疑匹配：")
        lines.append("")
        lines += md_table(["source_key", "n_rows", "mb_name", "mb 生-卒", "可疑行 / 有年份行", "占比", "method"],
                          [[r.source_key, r.n_rows, r.mb_name, f"{year(r.mb_birth_year)}-{year(r.mb_death_year)}", f"{r.src_year_first_below_count}/{r.src_year_first_count}", f"{r.s:.0%}", r.method] for r in imslp_v.itertuples()])
        lines.append("")
    if source == "MAESTRO":
        lines += ["MAESTRO 没有来源自带的生卒年或创作年，只做下面\"命中但 MB 无生卒年\"一项（见第 7 节）。", ""]

    lines += ["### e. 重跑后仍是\"只差标点的候选\"（name_mismatch_candidate），按 n_rows 降序前 30", ""]
    nm = candidates[(candidates["source"] == source) & (candidates["unmatched_reason"] == "name_mismatch_candidate")].copy()
    nm["n"] = nm["n_rows"].astype(int)
    keys = nm.drop_duplicates("source_key").sort_values(["n", "source_key"], ascending=[False, True])["source_key"].head(30)
    lines.append(f"共 {nm['source_key'].nunique()} 个 key。repr 显示原样字符串，ascii 把非 ASCII 字符写成 \\uXXXX 码位：")
    lines.append("")
    rows = []
    for key in keys:
        group = nm[nm["source_key"] == key]
        cands = "; ".join(f"{c.mb_name!r} / sort={c.mb_sort_name!r} / ascii={ascii(c.mb_name)} / 作品 {c.n_composer_works}" for c in group.itertuples())
        rows.append([repr(key), group["n_rows"].iloc[0], cands])
    lines += md_table(["source_key (repr)", "n_rows", "候选 MB 名字"], rows)
    return lines + [""]


def section_ambiguous_sample() -> list[str]:
    amb = read_out(OUT_DIR / "composer_ambiguous_review.csv")
    keys = sorted(set(zip(amb["source"], amb["source_key"])))
    sample = random.Random(SEED).sample(keys, min(20, len(keys)))
    maps = {source: read_out(OUT_DIR / filename).set_index("source_key") for source, filename in SOURCES.items()}
    lines = ["## 6. *_ambiguous 随机 20 个（第 8 节第 5c 项）", "",
             f"`out/stage1_composer/composer_ambiguous_review.csv` 共 {len(amb)} 行候选、{len(keys)} 个 key。下面随机抽 20 个 key（种子 {SEED}），列出全部候选；\"选中\"是当前规则选的那个（composer 作品数最多）。", ""]
    rows = []
    for source, key in sorted(sample):
        chosen = maps[source].loc[key, "mb_gid"]
        for r in amb[(amb["source"] == source) & (amb["source_key"] == key)].itertuples():
            rows.append([source, key, r.method, "是" if r.mb_gid == chosen else "", r.mb_name, r.mb_sort_name, year(r.mb_birth_year), year(r.mb_death_year), r.n_composer_works, r.mb_gid])
    lines += md_table(["来源", "source_key", "method", "选中", "mb_name", "mb_sort_name", "生", "卒", "composer 作品数", "mb_gid"], rows)

    amb["w"] = amb["n_composer_works"].astype(int)
    top = amb.groupby(["source", "source_key"])["w"].transform("max")
    tie_counts = amb[amb["w"] == top].groupby(["source", "source_key"]).size()
    ties = tie_counts[tie_counts > 1].reset_index()
    lines += ["", f"**平手问题**：{len(ties)} 个 ambiguous key 的最高 composer 作品数并列（{dict(Counter(ties['source']))}）。"
              "当前规则对平手没有确定的取舍，选哪个取决于数据库返回的行顺序，所以重跑可能换人（第 4.2 节的 Went, Johann 就是这样）。全部列出：", ""]
    tie_rows = []
    for r in ties.itertuples():
        group = amb[(amb["source"] == r.source) & (amb["source_key"] == r.source_key) & (amb["w"] == top)]
        tie_rows.append([r.source, r.source_key, group["method"].iloc[0], group["w"].iloc[0],
                         "; ".join(f"{c.mb_name} ({year(c.mb_birth_year)}-{year(c.mb_death_year)}, {c.mb_gid[:8]})" for c in group.itertuples())])
    lines += md_table(["来源", "source_key", "method", "并列的作品数", "并列候选"], tie_rows)
    return lines + [""]


def section_no_life_years(validation: pd.DataFrame) -> list[str]:
    v = validation[validation["validation_type"] == "hit_without_mb_life_years"].copy()
    v["n"] = v["n_rows"].astype(int)
    v = v.sort_values(["n", "source_key"], ascending=[False, True])
    per_source = Counter(v["category"])
    lines = ["## 7. 命中但 MB 生卒年都为空（method 为 name、alias 或 *_ambiguous）", "",
             f"总数：**{len(v)}** 个 key（{', '.join(f'{k} {per_source.get(k, 0)}' for k in SOURCES)}）。按 n_rows 降序前 50：", ""]
    lines += md_table(["来源", "source_key", "n_rows", "mb_name", "method", "mb_gid"], [[r.category, r.source_key, r.n_rows, r.mb_name, r.method, r.mb_gid] for r in v.head(50).itertuples()])
    return lines + [""]


def build_without_works(candidates: pd.DataFrame, imslp: pd.DataFrame) -> pd.DataFrame:
    years = imslp.assign(y=imslp["Year"].map(first_year)).dropna(subset=["y"]).groupby("Composer")["y"].agg(["min", "max"])
    aww = candidates[candidates["unmatched_reason"] == "artist_without_works"].copy()
    aww["src_year_first_min"] = ""
    aww["src_year_first_max"] = ""
    is_imslp = aww["source"] == "IMSLP"
    aww.loc[is_imslp, "src_year_first_min"] = aww.loc[is_imslp, "source_key"].map(years["min"]).map(year)
    aww.loc[is_imslp, "src_year_first_max"] = aww.loc[is_imslp, "source_key"].map(years["max"]).map(year)
    for column in ("mb_birth_year", "mb_death_year"):
        aww[column] = aww[column].map(year)
    aww["n"] = aww["n_rows"].astype(int)
    aww = aww.sort_values(["source", "n", "source_key"], ascending=[True, False, True])
    return aww[["source", "source_key", "n_rows", "src_year_first_min", "src_year_first_max", "mb_gid", "mb_name", "mb_sort_name", "mb_birth_year", "mb_death_year", "mb_area", "n_composer_works"]]


def section_without_works(aww: pd.DataFrame) -> list[str]:
    lines = ["## 8. artist_without_works 复核表（第 8 节第 6 项）", "",
             "文件：`out/stage1_composer/composer_artist_without_works_review.csv`。每行是一个来源 key 和一个同名 MB artist（同名的 artist 在 composer 关系下都没有作品）。"
             "src_year_first_min/max 只有 IMSLP 有，GiantMIDI 和 MAESTRO 留空。**没有自动采用任何一个。**", ""]
    lines += md_table(["来源", "key 数", "候选 artist 行数", "涉及来源行数"],
                      [[s, g["source_key"].nunique(), len(g), f"{g.drop_duplicates('source_key')['n_rows'].astype(int).sum():,}"] for s, g in aww.groupby("source")])
    lines += ["", "按 n_rows 降序前 15 行：", ""]
    top = aww.assign(n=aww["n_rows"].astype(int)).sort_values("n", ascending=False).head(15)
    lines += md_table(["来源", "source_key", "n_rows", "src 年份范围", "mb_name", "mb 生-卒", "mb_area"],
                      [[r.source, r.source_key, r.n_rows, f"{r.src_year_first_min}-{r.src_year_first_max}" if r.src_year_first_min else "", r.mb_name, f"{r.mb_birth_year}-{r.mb_death_year}", r.mb_area] for r in top.itertuples()])
    return lines + [""]


def section_maestro() -> list[str]:
    review = read_out(OUT_DIR / "maestro_composer_review.csv")
    comp = read_out(OUT_DIR / "maestro_composite_review.csv")
    lines = ["## 9. MAESTRO 复核（第 8 节第 7 项）", "",
             f"- `out/stage1_composer/maestro_composer_review.csv`：{len(review)} 行（composer_main 和 arranger 各算一个角色），已含 example_title、title_count 列：{'example_title' in review.columns and 'title_count' in review.columns}。",
             f"- `out/stage1_composer/maestro_composite_review.csv`：{len(comp)} 个含 \" / \" 的字符串。标题示例已改为去重后的前三个不同标题。**没有自动判断谁是原作曲家。**", ""]
    lines += md_table(["canonical_composer", "composer_main → MB", "method", "arranger → MB", "method", "标题示例 1"],
                      [[r.canonical_composer, r.composer_main_mb_name, r.composer_main_method, r.arranger_mb_name, r.arranger_method, r.canonical_title_example_1] for r in comp.itertuples()])
    return lines + [""]


def section_latin(db: dict, new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 10. mb_name_latin（第 8 节第 8 项）", "",
             "核对过 artist_alias 的列：有 locale（text）和 primary_for_locale（boolean）。取法：primary_for_locale 为真、locale 非空、名字全是拉丁字母的别名，"
             "优先 locale=en，其次 en_*，再其次按 locale 字母序；都没有就用 sort_name 翻转。来源记在新列 mb_name_latin_source。mb_name 保持 MB 原样。", "",
             "artist_alias 中最常见的 (locale, primary_for_locale) 组合：", ""]
    lines += md_table(["locale", "primary_for_locale", "行数"], [[r[0], r[1], f"{r[2]:,}"] for r in db["alias_locales"]])
    lines += ["", "已命中作曲家的 mb_name_latin_source 分布：", ""]
    rows = []
    for source, frame in new_maps.items():
        hits = frame[frame["method"].map(is_hit)]
        counts = Counter(hits["mb_name_latin_source"].map(lambda s: s if not s.startswith("alias:") or s in {"alias:en"} else "alias:其他 locale"))
        rows.append([source, len(hits)] + [counts.get(k, 0) for k in ("alias:en", "alias:其他 locale", "sort_name_flipped")])
    lines += md_table(["来源", "命中数", "alias:en", "alias:其他 locale", "sort_name_flipped"], rows)
    maestro = new_maps["MAESTRO"]
    lines += ["", "MAESTRO 全部命中作曲家的 mb_name 与 mb_name_latin 对照（mb_name 不是拉丁字母或与来源写法不同的，才需要 mb_name_latin）：", ""]
    lines += md_table(["source_key", "mb_name", "mb_name_latin", "来源"], maestro[maestro["method"].map(is_hit)][["source_key", "mb_name", "mb_name_latin", "mb_name_latin_source"]].values.tolist())
    return lines + [""]


def section_years() -> list[str]:
    files = ["composer_map_imslp.csv", "composer_map_maestro.csv", "composer_map_giantmidi.csv", "composer_ambiguous_review.csv",
             "composer_validation.csv", "composer_unmatched_candidates.csv", "composer_artist_without_works_review.csv", "maestro_composer_review.csv"]
    lines = ["## 11. 年份格式检查（第 8 节第 9 项）", "", "对每个文件里所有年份列，统计形如 \"1810.0\" 的值的个数；再随机抽 10 行原样列出。", ""]
    rows = []
    samples = []
    for name in files:
        frame = read_out(OUT_DIR / name)
        cols = [c for c in frame.columns if c.endswith("_year") or c in {"src_birth", "src_death", "src_year_first_min", "src_year_first_max"}]
        bad = sum(frame[c].str.match(YEAR_LIKE).sum() for c in cols)
        rows.append([name, ", ".join(cols), bad])
        if name.startswith("composer_map") or name == "composer_validation.csv":
            sample = frame.sample(n=min(10, len(frame)), random_state=SEED)
            samples.append((name, cols, sample))
    lines += md_table(["文件", "年份列", "含小数点的值个数"], rows)
    for name, cols, sample in samples:
        lines += ["", f"随机 10 行：{name}", ""]
        lines += md_table(["source_key"] + cols, sample[["source_key"] + cols].values.tolist())
    return lines + [""]


def section_imslp_links(db: dict, imslp: pd.DataFrame, new_maps: dict[str, pd.DataFrame]) -> list[str]:
    lines = ["## 12. MB 里的 IMSLP 链接（第 8 节第 10 项）", "", "### a. 数量与类型", "",
             f"musicbrainz.url 表里含 imslp.org 的 URL 共 **{db['imslp_url_total']:,}** 个（一个 URL 可以连多个实体，所以下面两表的条数之和可以和它不同）。", ""]
    for table, label in (("l_artist_url", "挂在 artist 上"), ("l_url_work", "挂在 work 上")):
        rows = db["link_stats"][table]
        groups = defaultdict(list)
        for lt_id, name, et0, et1, url in rows:
            groups[(lt_id, name, et0, et1)].append(url)
        lines += [f"**{table}（{label}）**：共 {len(rows):,} 条", ""]
        table_rows = []
        for (lt_id, name, et0, et1), urls in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            examples = random.Random(SEED).sample(urls, min(5, len(urls)))
            table_rows.append([f"{name} ({lt_id}, {et0}→{et1})", f"{len(urls):,}", "<br>".join(examples)])
        lines += md_table(["link_type", "条数", "5 个示例 URL"], table_rows)
        lines.append("")

    work_urls = db["work_urls"]
    hosts = Counter(urlsplit(u).netloc.lower() for _, _, _, u, _ in work_urls)
    raw_norm = imslp["URL"].map(norm_url)
    raw_set = set(raw_norm)
    mb_by_norm = defaultdict(list)
    for work_id, gid, name, url, lt_name in work_urls:
        mb_by_norm[norm_url(url)].append((int(work_id), str(gid), name, url))
    inter = sorted(set(mb_by_norm) & raw_set)
    rows_covered = raw_norm.isin(inter)
    inter_works = {w for key in inter for w in mb_by_norm[key]}
    multi = sum(1 for key in inter if len({w[0] for w in mb_by_norm[key]}) > 1)
    ci_raw = {u.casefold() for u in raw_set}
    ci_inter = len({k.casefold() for k in mb_by_norm} & ci_raw)

    # consistency with stage-1 composer match
    imslp_map = new_maps["IMSLP"].set_index("source_key")
    covered = imslp[rows_covered].assign(norm=raw_norm[rows_covered])
    agree = no_stage1 = no_mb_composer = 0
    disagree_rows = []
    for r in covered.itertuples():
        stage1_gid = imslp_map.loc[r.Composer, "mb_gid"] if r.Composer in imslp_map.index else ""
        work_gids = set()
        other_roles = set()
        for work_id, *_ in mb_by_norm[r.norm]:
            work_gids |= db["work_composers"].get(work_id, set())
            other_roles |= db["work_relations"].get(work_id, {}).get(stage1_gid, set())
        if not stage1_gid:
            no_stage1 += 1
        elif not work_gids:
            no_mb_composer += 1
        elif stage1_gid in work_gids:
            agree += 1
        else:
            role = ("阶段 1 的作曲家在该作品上是：" + ", ".join(sorted(other_roles))) if other_roles else "阶段 1 的作曲家与该作品无任何关系"
            mb_names = ", ".join(sorted(f"{db['artist_names'].get(g, g)} ({g[:8]})" for g in work_gids))
            disagree_rows.append([r.Composer, imslp_map.loc[r.Composer, "mb_name"], stage1_gid[:8], mb_names, role, r.URL])
    disagree = len(disagree_rows)
    role_counts = Counter(row[4] for row in disagree_rows)

    lines += [
        "### b. MB work 上的 IMSLP URL 与 raw/imslp_piano_solo.csv 的 URL 列的交集", "",
        "两边用同一个规范化函数 `norm_url()`：scheme 和 host 转小写，percent 解码，下划线换成空格，去掉 # 片段和末尾斜杠。路径部分保留大小写（IMSLP 页面名区分大小写）。", "",
        f"- MB 挂在 work 上的 imslp.org 链接：{len(work_urls):,} 条，规范化后不同 URL {len(mb_by_norm):,} 个。host 分布：{dict(hosts.most_common())}。",
        f"- raw/imslp_piano_solo.csv：{len(imslp):,} 行，规范化后不同 URL {len(raw_set):,} 个。",
        f"- **交集：{len(inter):,} 个不同 URL，覆盖 IMSLP 表 {pct(int(rows_covered.sum()), len(imslp))} 行，对应 {len({w[0] for w in inter_works}):,} 个 MB work。**",
        f"- 交集中一个 URL 连到多个 MB work 的：{multi} 个 URL。",
        f"- 参考（未采用）：如果路径也忽略大小写，交集是 {ci_inter:,} 个 URL。",
        "",
        "交集行与阶段 1 作曲家匹配的一致性（这是对阶段 1 精度的一个独立检验）：",
        "",
    ]
    lines += md_table(["情况", "IMSLP 行数"], [
        ["MB 作品的 composer 里包含阶段 1 匹配到的 mb_gid（一致）", f"{agree:,}"],
        ["不一致", f"{disagree:,}"],
        ["阶段 1 没匹配到这个作曲家", f"{no_stage1:,}"],
        ["MB 作品没有 composer 关系", f"{no_mb_composer:,}"],
    ])
    if disagree_rows:
        lines += ["", "\"不一致\"按阶段 1 作曲家在该 MB 作品上的实际关系分类（改编、配器等关系下，MB 的 composer 是原作者，这不代表阶段 1 匹配错）：", ""]
        lines += md_table(["分类", "行数"], [[k, v] for k, v in role_counts.most_common()])
        lines += ["", f"不一致的全部 {disagree} 行（gid 只显示前 8 位）：", ""]
        lines += md_table(["Composer", "阶段 1 mb_name", "阶段 1 gid", "MB 作品的 composer", "分类", "URL"], disagree_rows)
    lines += ["", "10 个交集示例：", ""]
    ex_rows = []
    for key in random.Random(SEED).sample(inter, min(10, len(inter))):
        work_id, gid, name, url = mb_by_norm[key][0]
        ex_rows.append([gid, url, name])
    lines += md_table(["MB work gid", "MB URL", "MB work 名称"], ex_rows)
    return lines + [""]


# ---------------------------------------------------------------- main
def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    old_maps = {s: read_out(BACKUP_DIR / f) for s, f in SOURCES.items()}
    new_maps = {s: read_out(OUT_DIR / f) for s, f in SOURCES.items()}
    baseline = read_out(OUT_DIR / "stage1c_baseline.csv")
    old_stats = {s: {r.metric: int(r.value) for r in g.itertuples()} for s, g in baseline.groupby("source")}
    validation = read_out(OUT_DIR / "composer_validation.csv")
    candidates = read_out(OUT_DIR / "composer_unmatched_candidates.csv")
    imslp = pd.read_csv(RAW_DIR / "imslp_piano_solo.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False)

    db = fetch_db()

    changes = build_changes(old_maps, new_maps)
    changes.drop(columns=["source"]).to_csv(OUT_DIR / "composer_changes_1c.csv", index=False, encoding="utf-8-sig")

    aww = build_without_works(candidates, imslp)
    aww.to_csv(OUT_DIR / "composer_artist_without_works_review.csv", index=False, encoding="utf-8-sig")

    lines = [
        "# 阶段 1c 摘要",
        "",
        f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage1c_summary.py 自动生成，所有数字来自 out/stage1_composer/ 下的文件、archive/out_stage1b/ 的备份、raw/ 和本地 MusicBrainz 库。",
        "",
        "运行顺序：stage1c_baseline.py（基于备份算重跑前数字）→ stage1_composer_alignment.py（重跑阶段 1）→ stage1c_summary.py（本文件）。",
        "",
        "本阶段生成或更新的文件：composer_map_imslp/maestro/giantmidi.csv、composer_report.md、composer_ambiguous_review.csv、composer_validation.csv、"
        "composer_unmatched_candidates.csv（新）、composer_artist_without_works_review.csv（新）、composer_changes_1c.csv（新）、maestro_composer_review.csv、"
        "maestro_composite_review.csv、stage1c_baseline.csv（新）。",
        "",
    ]
    lines += section_normalize()
    lines += section_link_types(db)
    lines += section_exclusions(new_maps)
    lines += section_changes(changes, new_maps)
    lines += ["## 5. 各来源结果", ""]
    for source in SOURCES:
        lines += section_source(source, old_stats[source], new_maps[source], validation, candidates)
    lines += section_ambiguous_sample()
    lines += section_no_life_years(validation)
    lines += section_without_works(aww)
    lines += section_maestro()
    lines += section_latin(db, new_maps)
    (OUT_DIR / "stage1c_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")  # partial write, in case below fails
    lines += section_years()
    lines += section_imslp_links(db, imslp, new_maps)
    (OUT_DIR / "stage1c_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", OUT_DIR / "stage1c_summary.md", "lines:", len(lines))
    print("changes:", len(changes), " without_works rows:", len(aww))


if __name__ == "__main__":
    main()
