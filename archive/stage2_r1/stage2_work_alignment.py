"""Stage 2: work-level alignment, MAESTRO only (decisions recorded in CLAUDE.md section 10).

Reads: raw/maestro-v3.0.0.csv, out/maestro_composer_review.csv, out/maestro_composite_roles.csv (stage 1 results),
overrides/work_overrides.csv (read only) and the local MusicBrainz database (read-only session, SELECT only).
Writes (fixed names, out/): work_map_maestro.csv, maestro_aligned.csv, work_candidates_maestro.csv,
work_review_queue_maestro.csv, work_overrides_log.csv, work_acceptance_sample_maestro.csv, stage2_maestro_summary.md.
"""
from __future__ import annotations

import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import psycopg2
from rapidfuzz import fuzz, process

from stage1_composer_alignment import DB_CONFIG, normalize
from stage2_title_parser import (Parsed, contradiction, exact_ok, keys_equal, norm_title, parse_key, parse_title,
                                 run_tests, scope_for)

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR, OUT_DIR = BASE_DIR / "raw", BASE_DIR / "out"
OVERRIDES_PATH = BASE_DIR / "overrides" / "work_overrides.csv"
FUZZY_MIN, FUZZY_GAP = 90, 8  # initial thresholds, to be confirmed by the user
SEED = 20261113
LINK_TYPES = {
    "composer": ("composer", "artist", "work"),
    "arranger": ("arranger", "artist", "work"),
    "instrument arranger": ("instrument arranger", "artist", "work"),
    "orchestrator": ("orchestrator", "artist", "work"),
    "parts": ("parts", "work", "work"),
}
POOL_RELATIONS = ("composer", "arranger", "instrument arranger")
OVERRIDE_COLUMNS = ["source", "canonical_composer", "canonical_title", "decision", "mb_work_gid", "note"]
# a comment that only says "for piano" / "piano solo" / "original ..." describes the piano original, not an arrangement
PIANO_COMMENT = re.compile(r"^(?:for (?:solo )?piano(?: solo)?|piano solo|original(?: piano)?(?: solo)? version|original)$", re.IGNORECASE)
ARRANGEMENT_COMMENT = re.compile(r"arr|orch|transcri|\bfor\b|catch|version|reduction", re.IGNORECASE)
MULTI_MOVEMENT_GENRES = {"sonata", "sonatina", "concerto", "suite", "partita"}


def plain_comment(comment: str) -> bool:
    return comment == "" or bool(PIANO_COMMENT.match(comment.strip()))

MAP_COLUMNS = [
    "canonical_composer", "canonical_title", "n_rows", "composer_main", "composer_mb_gid", "arranger", "arranger_mb_gid",
    "roles_source", "row_type", "is_arrangement",
    "parsed_catalog", "parsed_number", "parsed_key", "parsed_movement", "partial_movements",
    "mb_work_gid", "mb_work_name", "mb_work_comment", "mb_work_composer_gid", "mb_work_composer_name",
    "mb_parent_work_gid", "mb_parent_work_name", "mb_top_work_gid", "mb_top_work_name", "granularity", "relation_used",
    "match_method", "match_basis", "score_1", "score_2", "n_candidates", "cand2_gid", "cand2_name", "confidence",
    "needs_review", "review_reason", "auto_method", "auto_mb_work_gid", "override_decision", "override_note",
]


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    frame = pd.DataFrame(rows, columns=columns)
    for column in frame.columns:
        frame[column] = frame[column].map(lambda v: "" if v is None or (isinstance(v, float) and math.isnan(v)) else
                                          (str(int(v)) if isinstance(v, float) and v == int(v) and column not in {"score_1", "score_2"} else v))
    frame.to_csv(path, index=False, encoding="utf-8-sig")


# ============================================================================ database (read only)
def fetch_pool(person_gids: list[str], extra_work_gids: list[str]) -> dict[str, Any]:
    connection = psycopg2.connect(**DB_CONFIG)
    connection.set_session(readonly=True)
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT id, name, entity_type0, entity_type1 FROM musicbrainz.link_type")
            by_triple = defaultdict(list)
            for link_id, name, type0, type1 in cur.fetchall():
                by_triple[(name, type0, type1)].append(int(link_id))
            link_ids = {}
            for label, triple in LINK_TYPES.items():
                if len(by_triple[triple]) != 1:
                    raise RuntimeError(f"link_type {triple}: expected exactly one id, found {by_triple[triple]}")
                link_ids[label] = by_triple[triple][0]
            rel_ids = [link_ids[name] for name in POOL_RELATIONS]
            rel_name = {link_ids[name]: name for name in POOL_RELATIONS}

            cur.execute(
                """SELECT a.gid::text, l.link_type, law.entity1 FROM musicbrainz.l_artist_work law
                   JOIN musicbrainz.link l ON l.id = law.link JOIN musicbrainz.artist a ON a.id = law.entity0
                   WHERE l.link_type = ANY(%s) AND a.gid::text = ANY(%s)""", (rel_ids, person_gids))
            person_works: dict[str, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
            for gid, link_type, work_id in cur.fetchall():
                person_works[gid][int(work_id)].add(rel_name[int(link_type)])
            work_ids = sorted({w for works in person_works.values() for w in works})
            if extra_work_gids:
                cur.execute("SELECT id FROM musicbrainz.work WHERE gid::text = ANY(%s)", (extra_work_gids,))
                work_ids = sorted(set(work_ids) | {int(r[0]) for r in cur.fetchall()})

            # parents (281: entity0 = whole, entity1 = part), walked up level by level
            parent: dict[int, tuple[int, int]] = {}
            frontier = list(work_ids)
            for _ in range(8):
                if not frontier:
                    break
                cur.execute(
                    """SELECT x.entity1, x.entity0, x.link_order FROM musicbrainz.l_work_work x
                       JOIN musicbrainz.link l ON l.id = x.link WHERE l.link_type = %s AND x.entity1 = ANY(%s)
                       ORDER BY x.entity1, x.entity0""", (link_ids["parts"], frontier))
                found = []
                for child, whole, order in cur.fetchall():
                    if int(child) not in parent:
                        parent[int(child)] = (int(whole), int(order or 0))
                        found.append(int(whole))
                frontier = [w for w in set(found) if w not in parent and w not in frontier]
            all_ids = sorted(set(work_ids) | {p for p, _ in parent.values()})
            cur.execute(
                """SELECT w.id, w.gid::text, w.name, w.comment, wt.name FROM musicbrainz.work w
                   LEFT JOIN musicbrainz.work_type wt ON wt.id = w.type WHERE w.id = ANY(%s)""", (all_ids,))
            works = {int(r[0]): {"id": int(r[0]), "gid": r[1], "name": r[2], "comment": r[3] or "", "type": r[4] or "",
                                 "aliases": [], "key_attr": "", "recordings": 0, "composers": [], "has_children": False}
                     for r in cur.fetchall()}
            cur.execute("SELECT work, name FROM musicbrainz.work_alias WHERE work = ANY(%s)", (work_ids,))
            for work_id, name in cur.fetchall():
                works[int(work_id)]["aliases"].append(name)
            cur.execute(
                """SELECT a.work, v.value FROM musicbrainz.work_attribute a
                   JOIN musicbrainz.work_attribute_type t ON t.id = a.work_attribute_type
                   JOIN musicbrainz.work_attribute_type_allowed_value v ON v.id = a.work_attribute_type_allowed_value
                   WHERE t.name = 'Key' AND a.work = ANY(%s)""", (work_ids,))
            for work_id, value in cur.fetchall():
                works[int(work_id)]["key_attr"] = value
            cur.execute("SELECT entity1, count(*) FROM musicbrainz.l_recording_work WHERE entity1 = ANY(%s) GROUP BY 1", (work_ids,))
            for work_id, count in cur.fetchall():
                works[int(work_id)]["recordings"] = int(count)
            cur.execute(
                """SELECT DISTINCT x.entity0 FROM musicbrainz.l_work_work x JOIN musicbrainz.link l ON l.id = x.link
                   WHERE l.link_type = %s AND x.entity0 = ANY(%s)""", (link_ids["parts"], work_ids))
            for (work_id,) in cur.fetchall():
                works[int(work_id)]["has_children"] = True
            cur.execute(
                """SELECT DISTINCT law.entity1, a.gid::text, a.name FROM musicbrainz.l_artist_work law
                   JOIN musicbrainz.link l ON l.id = law.link JOIN musicbrainz.artist a ON a.id = law.entity0
                   WHERE l.link_type = %s AND law.entity1 = ANY(%s) ORDER BY 1, 3""", (link_ids["composer"], work_ids))
            for work_id, gid, name in cur.fetchall():
                works[int(work_id)]["composers"].append((gid, name))
            cur.execute(
                """SELECT a.gid::text, count(DISTINCT law.entity1) FROM musicbrainz.l_artist_work law
                   JOIN musicbrainz.link l ON l.id = law.link JOIN musicbrainz.artist a ON a.id = law.entity0
                   WHERE l.link_type = %s AND a.gid::text = ANY(%s) AND NOT (law.entity1 = ANY(%s)) GROUP BY 1""",
                (link_ids["orchestrator"], person_gids, work_ids))
            orchestrator_only = {gid: int(count) for gid, count in cur.fetchall()}
    finally:
        connection.close()
    for work_id, (whole, order) in parent.items():
        if work_id in works:
            works[work_id]["parent"], works[work_id]["link_order"] = whole, order
    return {"link_ids": link_ids, "person_works": person_works, "works": works, "orchestrator_only": orchestrator_only}


# ============================================================================ matching
class Matcher:
    def __init__(self, pool: dict[str, Any]):
        self.works = pool["works"]
        self.person_works = pool["person_works"]
        self.cache: dict[tuple[int, frozenset], dict[str, Any]] = {}

    def ancestors(self, work_id: int) -> list[int]:
        chain, current = [], work_id
        while "parent" in self.works.get(current, {}) and len(chain) < 10:
            current = self.works[current]["parent"]
            chain.append(current)
        return chain

    def view(self, work_id: int, scope: frozenset) -> dict[str, Any]:
        """Parsed view of one MB work: name and aliases merged, catalogue numbers inherited from ancestors."""
        key = (work_id, scope)
        if key not in self.cache:
            work = self.works[work_id]
            parsed_names = [parse_title(name, scope) for name in [work["name"]] + work["aliases"]]
            merged = Parsed(text=parsed_names[0].text, stripped=parsed_names[0].stripped)
            for parsed in parsed_names:
                merged.catalogs |= parsed.catalogs
                merged.subs |= parsed.subs
                merged.numbers |= parsed.numbers
                merged.genres |= parsed.genres
            for ancestor in self.ancestors(work_id):
                if ancestor in self.works:
                    merged.catalogs |= parse_title(self.works[ancestor]["name"], scope).catalogs
            merged.key = (parse_key(norm_title(work["key_attr"])) if work["key_attr"] else None) or parsed_names[0].key
            merged.movement = parsed_names[0].movement
            if "parent" in work and merged.movement is not None:
                # MB numbers the items of a collection with roman numerals ("S. 139: XII. Chasse-neige");
                # sources write the same thing as "No. 12" or "S. 139/12"
                merged.numbers.add(merged.movement)
            index = merged.movement or (work.get("link_order") if "parent" in work else None)
            self.cache[key] = {"parsed": merged, "names": [p.stripped for p in parsed_names if p.stripped],
                               "movement_index": index, "numbered_movement": parsed_names[0].movement is not None}
        return self.cache[key]

    def tops(self, ids: list[int]) -> list[int]:
        chosen = set(ids)
        return [w for w in ids if not (set(self.ancestors(w)) & chosen)]

    def order_key(self, work_id: int, prefer_plain: bool) -> tuple:
        work = self.works[work_id]
        plain = plain_comment(work["comment"])
        structured = "parent" in work or work["has_children"]
        return (0 if plain == prefer_plain else 1, 0 if structured else 1, -work["recordings"])

    def narrow(self, source: Parsed, ids: list[int], scope: frozenset, prefer_plain: bool) -> dict[str, Any]:
        """Granularity, then comment / parts structure / recordings. Returns pick (or None when tied) and flags."""
        flags = []
        with_key = [w for w in ids if keys_equal(source.key, self.view(w, scope)["parsed"].key)]
        if with_key:
            ids = with_key
        if source.movement is not None:
            parts = [w for w in ids if "parent" in self.works[w] and self.view(w, scope)["movement_index"] == source.movement]
            if parts:
                ids = parts
            else:
                ids = self.tops(ids)
                flags.append("granularity_title_movement_matched_whole")
        else:
            ids = self.tops(ids)
        ranked = sorted(ids, key=lambda w: (self.order_key(w, prefer_plain), w))
        if len(ranked) > 1 and self.order_key(ranked[0], prefer_plain) == self.order_key(ranked[1], prefer_plain):
            return {"pick": None, "ranked": ranked, "flags": flags + ["exact_multiple_tied"], "deduped": True}
        return {"pick": ranked[0], "ranked": ranked, "flags": flags, "deduped": len(ranked) > 1}

    def run(self, source: Parsed, pool_ids: list[int], scope: frozenset, prefer_plain: bool) -> dict[str, Any]:
        """Steps A, B, C on one pool. Returns method, pick, ranked candidates, scores, flags."""
        result: dict[str, Any] = {"method": "none", "pick": None, "ranked": [], "flags": [], "score_1": None, "score_2": None}
        if not pool_ids:
            result["flags"] = ["no_candidate"]
            return result
        views = {w: self.view(w, scope) for w in pool_ids}
        # ---- step A: exact catalogue match
        if source.catalogs:
            exact = [w for w in pool_ids if exact_ok(source, views[w]["parsed"])]
            if exact:
                narrowed = self.narrow(source, exact, scope, prefer_plain)
                result.update(pick=narrowed["pick"], ranked=narrowed["ranked"], flags=narrowed["flags"],
                              method=("exact_catalog_dedup" if narrowed["deduped"] else "exact_catalog") if narrowed["pick"] else "none")
                return result
        # ---- step B: no catalogue number; genre + key (+ number) must agree and be unique
        elif source.genres and source.key and source.key[1]:
            same = [w for w in pool_ids
                    if source.genres <= views[w]["parsed"].genres and keys_equal(source.key, views[w]["parsed"].key)
                    and (not source.numbers or source.numbers <= views[w]["parsed"].numbers)]
            if same:
                if source.movement is not None:
                    parts = [w for w in same if "parent" in self.works[w] and views[w]["movement_index"] == source.movement]
                    same = parts or self.tops(same)
                else:
                    same = self.tops(same)
                ranked = sorted(same, key=lambda w: (self.order_key(w, prefer_plain), w))
                if len(ranked) == 1:
                    result.update(pick=ranked[0], ranked=ranked, method="key_genre")
                else:
                    result.update(ranked=ranked, flags=["key_genre_multiple"])
                return result
        # ---- step C: fuzzy fallback inside the pool
        allowed = [w for w in pool_ids if not contradiction(source, views[w]["parsed"])]
        choices, owners = [], []
        for w in allowed:
            for name in views[w]["names"]:
                choices.append(name)
                owners.append(w)
        if not choices or not source.stripped:
            result["flags"] = ["no_candidate"]
            return result
        scores_a = process.cdist([source.stripped], choices, scorer=fuzz.token_sort_ratio)[0]
        scores_b = process.cdist([source.stripped], choices, scorer=fuzz.WRatio)[0]
        best: dict[int, float] = {}
        for owner, a, b in zip(owners, scores_a, scores_b):
            best[owner] = max(best.get(owner, 0.0), float(max(a, b)))
        ranked_all = sorted(best, key=lambda w: (-best[w], w))
        top = ranked_all[0]
        top_name = normalize(self.works[top]["name"])
        family = {w for w in ranked_all if normalize(self.works[w]["name"]) == top_name
                  or top in self.ancestors(w) or w in self.ancestors(top)}
        others = [w for w in ranked_all if w not in family]
        score_1, score_2 = best[top], (best[others[0]] if others else 0.0)
        result.update(score_1=round(score_1, 1), score_2=round(score_2, 1), ranked=ranked_all[:5])
        if score_1 < FUZZY_MIN:
            result["flags"] = ["fuzzy_below_threshold"]
        elif score_1 - score_2 < FUZZY_GAP:
            result["flags"] = ["fuzzy_gap_too_small"]
        else:
            group = [w for w in family if best[w] >= score_1 - 0.01]
            narrowed = self.narrow(source, group, scope, prefer_plain)
            rest = [w for w in ranked_all[:5] if w not in narrowed["ranked"]]
            result.update(pick=narrowed["pick"], ranked=narrowed["ranked"] + rest, flags=narrowed["flags"],
                          method="fuzzy" if narrowed["pick"] else "none")
        return result


# ============================================================================ main
def wilson(successes: int, total: int) -> tuple[float, float]:
    if total == 0:
        return (0.0, 0.0)
    z, p = 1.96, successes / total
    centre = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return (centre - half, centre + half)


def read_overrides() -> list[dict[str, str]]:
    if not OVERRIDES_PATH.exists() or OVERRIDES_PATH.stat().st_size == 0:
        return []
    try:
        frame = pd.read_csv(OVERRIDES_PATH, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise SystemExit(f"{OVERRIDES_PATH} 不是 UTF-8 编码。请在 Excel 里另存为“CSV UTF-8（逗号分隔）”。({error})")
    missing = [c for c in OVERRIDE_COLUMNS if c not in frame.columns]
    if missing:
        raise SystemExit(f"{OVERRIDES_PATH} 缺少列 {missing}")
    rows = []
    for index, record in enumerate(frame.to_dict("records")):
        record = {c: unicodedata.normalize("NFC", str(record[c]).strip()) for c in OVERRIDE_COLUMNS}
        if any(record.values()):
            rows.append({**record, "row_no": str(index + 2), "status": "pending", "reason": ""})
    return rows


def md_table(columns: list[str], rows: list[list[object]]) -> list[str]:
    def cell(value: object) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")
    return ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)] + ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]


def pct(a: int, b: int) -> str:
    return f"{a:,}/{b:,} ({a / b:.1%})" if b else "0/0"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tests = run_tests()
    failed = [name for name, ok, _ in tests if not ok]
    print(f"Title parser tests: {len(tests) - len(failed)}/{len(tests)} passed")
    if failed:
        raise SystemExit("解析函数单元测试没有全部通过，停止：" + "；".join(failed))

    overrides = read_overrides()
    maestro = pd.read_csv(RAW_DIR / "maestro-v3.0.0.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    people = read_csv(OUT_DIR / "maestro_composer_review.csv").set_index("source_key")
    roles = read_csv(OUT_DIR / "maestro_composite_roles.csv").set_index(["canonical_composer", "canonical_title"])

    # ---- combos: distinct (canonical_composer, canonical_title) with the stage-1 roles
    combos = []
    for (composer, title), group in maestro.groupby(["canonical_composer", "canonical_title"], sort=True):
        if " / " in composer:
            role = roles.loc[(composer, title)]
            main_name, arranger, source = role["composer_main"], role["arranger"], role["roles_source"]
            note = role["override_note"]
            row_type = "arrangement" if arranger else "new_work_on_others_theme"
        else:
            main_name, arranger, source, note, row_type = composer, "", "single", "", "single"
        if not main_name:
            raise SystemExit(f"阶段 1 里这个字符串还没有作曲家（roles_unresolved）：{composer}")
        combos.append({"canonical_composer": composer, "canonical_title": title, "n_rows": len(group),
                       "composer_main": main_name, "arranger": arranger, "roles_source": source, "roles_note": note,
                       "row_type": row_type,
                       "composer_mb_gid": people.loc[main_name, "mb_gid"],
                       "arranger_mb_gid": people.loc[arranger, "mb_gid"] if arranger and arranger in people.index else ""})
    person_gids = sorted({c["composer_mb_gid"] for c in combos} | {c["arranger_mb_gid"] for c in combos if c["arranger_mb_gid"]})
    if "" in person_gids:
        raise SystemExit("有作曲家没有 mb_gid，阶段 1 的结果不完整")

    pool = fetch_pool(person_gids, [o["mb_work_gid"] for o in overrides if o["mb_work_gid"]])
    works, person_works = pool["works"], pool["person_works"]
    by_gid = {w["gid"]: w["id"] for w in works.values()}
    matcher = Matcher(pool)
    print("link types:", pool["link_ids"], "| works loaded:", len(works))

    # ---- match every combo
    results, candidate_rows = [], []
    for combo in combos:
        scope = scope_for(combo["composer_main"], combo["arranger"])
        source = parse_title(combo["canonical_title"], scope)
        main_gid, arr_gid = combo["composer_mb_gid"], combo["arranger_mb_gid"]
        main_works = person_works.get(main_gid, {})
        basis = ""
        if combo["row_type"] == "arrangement":
            arr_works = person_works.get(arr_gid, {}) if arr_gid else {}
            tier1 = [w for w, rels in main_works.items() if "composer" in rels and w in arr_works
                     and arr_works[w] & {"arranger", "instrument arranger"}]
            outcome = matcher.run(source, tier1, scope, prefer_plain=False)
            if outcome["pick"] is None:
                tier2 = [w for w, rels in main_works.items() if "composer" in rels and w not in set(tier1)]
                fallback = matcher.run(source, tier2, scope, prefer_plain=True)
                if fallback["pick"] is not None or not outcome["ranked"]:
                    basis = fallback["method"] if fallback["pick"] is not None else ""
                    outcome = fallback
                    if outcome["pick"] is not None:
                        outcome["method"] = "original_work_of_arrangement"
                        outcome["flags"] = outcome["flags"] + ["original_work_of_arrangement"]
        else:
            outcome = matcher.run(source, list(main_works), scope, prefer_plain=True)
        pick = outcome["pick"]
        row = {**{k: combo[k] for k in ("canonical_composer", "canonical_title", "n_rows", "composer_main", "composer_mb_gid",
                                         "arranger", "arranger_mb_gid", "roles_source", "row_type")},
               "parsed_catalog": "; ".join(f"{c} {n}" for c, n in sorted(source.catalogs)),
               "parsed_number": "; ".join(str(n) for n in sorted(source.numbers)),
               "parsed_key": " ".join(x for x in (source.key or ()) if x),
               "parsed_movement": source.movement or "", "partial_movements": "yes" if source.partial else "no",
               "match_method": outcome["method"], "match_basis": basis, "score_1": outcome["score_1"], "score_2": outcome["score_2"],
               "n_candidates": len(outcome["ranked"]), "_flags": list(outcome["flags"]), "_ranked": outcome["ranked"], "_pick": pick}
        results.append(row)

    # ---- overrides (priority over automatic rules)
    index = {(r["canonical_composer"], r["canonical_title"]): r for r in results}
    seen = Counter((o["canonical_composer"], o["canonical_title"]) for o in overrides)
    for row in results:
        row["auto_method"], row["auto_mb_work_gid"] = row["match_method"], works[row["_pick"]]["gid"] if row["_pick"] else ""
        row["override_decision"], row["override_note"] = "", ""
    for o in overrides:
        key = (o["canonical_composer"], o["canonical_title"])
        decision = o["decision"].casefold()
        target = index.get(key)
        if o["source"].casefold() != "maestro":
            o.update(status="not_applied", reason="目前只处理 source = MAESTRO")
        elif decision not in {"accept", "reject", "use_work_gid"}:
            o.update(status="not_applied", reason=f"decision 无法识别：{o['decision']!r}")
        elif seen[key] > 1:
            o.update(status="not_applied", reason="同一组合有多条记录，全部不应用")
        elif target is None:
            o.update(status="not_applied", reason="找不到这个 canonical_composer 加 canonical_title 的组合")
        elif decision == "accept" and not target["auto_mb_work_gid"]:
            o.update(status="not_applied", reason="自动结果没有选出作品，accept 无对象；请用 use_work_gid")
        elif decision == "accept" and o["mb_work_gid"] and o["mb_work_gid"] != target["auto_mb_work_gid"]:
            o.update(status="not_applied", reason="mb_work_gid 与当前自动结果不一致，未应用")
        elif decision == "use_work_gid" and o["mb_work_gid"] not in by_gid:
            o.update(status="not_applied", reason="MB 里找不到这个作品 gid")
        else:
            if decision == "reject":
                target["_pick"] = None
            elif decision == "use_work_gid":
                target["_pick"] = by_gid[o["mb_work_gid"]]
            target.update(match_method=f"override_{decision}", override_decision=decision, override_note=o["note"], _flags=[])
            o.update(status="applied")
    write_csv(OUT_DIR / "work_overrides_log.csv", overrides, ["row_no"] + OVERRIDE_COLUMNS + ["status", "reason"])

    # ---- finish rows: work fields, granularity, flags, checks
    violations = []
    for row in results:
        pick = row["_pick"]
        flags = row.pop("_flags")
        main_gid = row["composer_mb_gid"]
        rels = person_works.get(main_gid, {}).get(pick, set()) if pick else set()
        is_arrangement = row["row_type"] == "arrangement"
        row.update({k: "" for k in ("mb_work_gid", "mb_work_name", "mb_work_comment", "mb_work_composer_gid", "mb_work_composer_name",
                                     "mb_parent_work_gid", "mb_parent_work_name", "mb_top_work_gid", "mb_top_work_name",
                                     "granularity", "relation_used", "cand2_gid", "cand2_name")})
        if pick:
            work = works[pick]
            chain = matcher.ancestors(pick)
            row.update(mb_work_gid=work["gid"], mb_work_name=work["name"], mb_work_comment=work["comment"],
                       mb_work_composer_gid="; ".join(g for g, _ in work["composers"]),
                       mb_work_composer_name="; ".join(n for _, n in work["composers"]),
                       relation_used="composer" if "composer" in rels else "; ".join(sorted(rels)))
            if chain:
                row.update(mb_parent_work_gid=works[chain[0]]["gid"], mb_parent_work_name=works[chain[0]]["name"])
            top = chain[-1] if chain else pick
            row.update(mb_top_work_gid=works[top]["gid"], mb_top_work_name=works[top]["name"])
            row["granularity"] = "partial_movements" if row["partial_movements"] == "yes" else ("part" if chain else "whole")
            if rels and "composer" not in rels:
                is_arrangement = True  # point A: the person only arranged this work
            if not rels and not row["override_decision"]:
                violations.append(row)
            numbered = matcher.view(pick, scope_for(row["composer_main"], row["arranger"]))["numbered_movement"]
            if not row["override_decision"]:
                source_genres = parse_title(row["canonical_title"]).genres
                if (numbered and chain and row["parsed_movement"] == "" and row["partial_movements"] == "no"
                        and source_genres & MULTI_MOVEMENT_GENRES):
                    flags.append("granularity_title_whole_matched_movement")
                if not is_arrangement and not plain_comment(work["comment"]) and ARRANGEMENT_COMMENT.search(work["comment"]):
                    flags.append("matched_work_comment_suggests_arrangement")
        others = [w for w in row.pop("_ranked") if w != pick]
        if others:
            row.update(cand2_gid=works[others[0]]["gid"], cand2_name=works[others[0]]["name"])
        for number, w in enumerate(([pick] if pick else []) + others[:4], 1):
            candidate_rows.append({"canonical_composer": row["canonical_composer"], "canonical_title": row["canonical_title"],
                                   "n_rows": row["n_rows"], "match_method": row["match_method"], "candidate_no": number,
                                   "is_current_pick": "是" if w == pick else "", "mb_work_gid": works[w]["gid"],
                                   "mb_work_name": works[w]["name"], "mb_work_comment": works[w]["comment"],
                                   "mb_parent_work_name": works[works[w]["parent"]]["name"] if "parent" in works[w] else "",
                                   "recordings": works[w]["recordings"],
                                   "mb_work_composer_name": "; ".join(n for _, n in works[w]["composers"]),
                                   "score_1": row["score_1"], "score_2": row["score_2"]})
        row["is_arrangement"] = "yes" if is_arrangement else "no"
        flags = list(dict.fromkeys(flags))
        if not pick and not flags and not row["override_decision"]:
            flags = ["no_candidate"]
        row["needs_review"] = "yes" if flags else "no"
        row["review_reason"] = "; ".join(flags)
        row["confidence"] = ("manual" if row["override_decision"] else "" if not pick else
                             "low" if row["match_method"] in {"fuzzy", "original_work_of_arrangement"} else "high")
        row["_pick_id"] = row.pop("_pick")

    write_csv(OUT_DIR / "work_map_maestro.csv", results, MAP_COLUMNS)
    candidate_columns = ["canonical_composer", "canonical_title", "n_rows", "match_method", "candidate_no", "is_current_pick",
                         "mb_work_gid", "mb_work_name", "mb_work_comment", "mb_parent_work_name", "recordings",
                         "mb_work_composer_name", "score_1", "score_2"]
    write_csv(OUT_DIR / "work_candidates_maestro.csv", candidate_rows, candidate_columns)
    review_keys = {(r["canonical_composer"], r["canonical_title"]): r for r in results if r["needs_review"] == "yes"}
    queue = []
    for c in candidate_rows:
        r = review_keys.get((c["canonical_composer"], c["canonical_title"]))
        if r:
            queue.append({**c, "review_reason": r["review_reason"], "composer_main": r["composer_main"], "arranger": r["arranger"],
                          "decision": "", "chosen_mb_work_gid": "", "note": ""})
    listed = {(q["canonical_composer"], q["canonical_title"]) for q in queue}
    for key, r in review_keys.items():
        if key not in listed:  # nothing to show, but the combo must not disappear from the queue
            queue.append({"canonical_composer": key[0], "canonical_title": key[1], "n_rows": r["n_rows"], "match_method": r["match_method"],
                          "candidate_no": 1, "review_reason": r["review_reason"], "composer_main": r["composer_main"],
                          "arranger": r["arranger"], "decision": "", "chosen_mb_work_gid": "", "note": ""})
    queue.sort(key=lambda q: (-int(q["n_rows"]), q["canonical_composer"], q["canonical_title"], int(q["candidate_no"])))
    write_csv(OUT_DIR / "work_review_queue_maestro.csv", queue,
              ["canonical_composer", "canonical_title", "n_rows", "composer_main", "arranger", "review_reason"] + candidate_columns[3:]
              + ["decision", "chosen_mb_work_gid", "note"])

    # ---- alignment layer: every MAESTRO row
    joined = maestro.rename(columns={"year": "performance_year"}).merge(
        pd.DataFrame([{c: r[c] for c in MAP_COLUMNS if c != "n_rows"} for r in results]),
        on=["canonical_composer", "canonical_title"], how="left", validate="many_to_one")
    assert len(joined) == len(maestro) and joined["composer_main"].notna().all()
    joined.fillna("").to_csv(OUT_DIR / "maestro_aligned.csv", index=False, encoding="utf-8-sig")

    # ---- acceptance sample: 100 auto-accepted combos, stratified by match_method, at least 15 fuzzy
    accepted = [r for r in results if r["mb_work_gid"] and r["needs_review"] == "no" and not r["override_decision"]]
    rng = random.Random(SEED)
    by_method = defaultdict(list)
    for r in accepted:
        by_method[r["match_method"]].append(r)
    target = min(100, len(accepted))
    quota = {m: round(target * len(v) / len(accepted)) for m, v in by_method.items()} if accepted else {}
    if "fuzzy" in quota:
        quota["fuzzy"] = min(len(by_method["fuzzy"]), max(15, quota["fuzzy"]))
    while sum(quota.values()) > target:
        biggest = max((m for m in quota if m != "fuzzy"), key=lambda m: quota[m])
        quota[biggest] -= 1
    while sum(quota.values()) < target:
        room = [m for m in quota if quota[m] < len(by_method[m])]
        if not room:
            break
        quota[max(room, key=lambda m: len(by_method[m]) - quota[m])] += 1
    sample = []
    for method, k in sorted(quota.items()):
        sample += rng.sample(by_method[method], min(k, len(by_method[method])))
    rng.shuffle(sample)
    write_csv(OUT_DIR / "work_acceptance_sample_maestro.csv",
              [{**{c: r[c] for c in ("canonical_composer", "canonical_title", "n_rows", "composer_main", "arranger", "match_method",
                                      "mb_work_name", "mb_work_comment", "mb_parent_work_name", "mb_work_composer_name",
                                      "granularity", "is_arrangement", "score_1", "mb_work_gid")},
                "sample_no": i, "correct_yes_no": "", "note": ""} for i, r in enumerate(sample, 1)],
              ["sample_no", "canonical_composer", "canonical_title", "n_rows", "composer_main", "arranger", "match_method",
               "mb_work_name", "mb_work_comment", "mb_parent_work_name", "mb_work_composer_name", "granularity", "is_arrangement",
               "score_1", "mb_work_gid", "correct_yes_no", "note"])

    # ---- summary
    def rows_of(items: list[dict]) -> int:
        return sum(int(r["n_rows"]) for r in items)

    total_rows = rows_of(results)
    review = [r for r in results if r["needs_review"] == "yes"]
    review_with_work = [r for r in review if r["mb_work_gid"]]
    overridden = [r for r in results if r["override_decision"]]
    reason_counter, reason_rows = Counter(), Counter()
    for r in review:
        for reason in r["review_reason"].split("; "):
            reason_counter[reason] += 1
            reason_rows[reason] += int(r["n_rows"])
    reason_text = {
        "no_candidate": "候选池里找不到任何可比的作品",
        "fuzzy_below_threshold": f"模糊匹配第一名低于 {FUZZY_MIN}",
        "fuzzy_gap_too_small": f"模糊匹配第一名够高，但比第二名只高不到 {FUZZY_GAP}",
        "exact_multiple_tied": "作品号一致的候选有多个，按规则仍然并列，没有硬选",
        "key_genre_multiple": "没有作品号，体裁和调性一致的候选不止一个",
        "original_work_of_arrangement": "改编行没找到改编版作品，退回了原作（已配上，待你确认）",
        "granularity_title_movement_matched_whole": "标题是单个乐章，却只配到整首（已配上，待确认）",
        "granularity_title_whole_matched_movement": "标题像整首，却配到了某个乐章（已配上，待确认）",
        "matched_work_comment_suggests_arrangement": "这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认）",
    }
    methods = Counter(r["match_method"] for r in results)
    fuzzy_tried = [r for r in results if r["score_1"] is not None]
    bins = Counter()
    for r in fuzzy_tried:
        s = r["score_1"]
        bins["100" if s >= 99.95 else "95-99.9" if s >= 95 else "90-94.9" if s >= 90 else "85-89.9" if s >= 85 else "80-84.9" if s >= 80 else "70-79.9" if s >= 70 else "<70"] += 1
    passed = sorted((r for r in fuzzy_tried if r["score_1"] >= FUZZY_MIN and r["score_1"] - (r["score_2"] or 0) >= FUZZY_GAP),
                    key=lambda r: (r["score_1"], r["score_1"] - (r["score_2"] or 0)))[:10]
    failed_rows = sorted((r for r in fuzzy_tried if not (r["score_1"] >= FUZZY_MIN and r["score_1"] - (r["score_2"] or 0) >= FUZZY_GAP)),
                         key=lambda r: -r["score_1"])[:10]
    unmatched = [r for r in results if not r["mb_work_gid"]]
    orch = pool["orchestrator_only"]
    orch_affected = [r for r in unmatched if orch.get(r["composer_mb_gid"], 0) > 0]
    multi_parent_note = ""
    lines = [
        "# 阶段 2（MAESTRO 作品层对齐）第一次运行的摘要",
        "",
        f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。这是第一次运行，阈值是初始值，结果还没有经过人工验收。",
        "",
        "## 0. 先看这几个数",
        "",
        f"MAESTRO 共 {len(results)} 个（canonical_composer, canonical_title）组合，{total_rows:,} 行。",
        "",
        *md_table(["类别", "组合数", "行数"], [
            ["自动接受（配到作品，不需要人工核对）", pct(len(accepted), len(results)), pct(rows_of(accepted), total_rows)],
            ["needs_review（需要人工核对）", pct(len(review), len(results)), pct(rows_of(review), total_rows)],
            ["　其中：已经配到一个作品，等你确认", len(review_with_work), f"{rows_of(review_with_work):,}"],
            ["　其中：没有配到作品", len(review) - len(review_with_work), f"{rows_of(review) - rows_of(review_with_work):,}"],
            ["由 work_overrides 决定", len(overridden), f"{rows_of(overridden):,}"],
        ]),
        "",
        "review_reason 的分布（一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数）：",
        "",
        *md_table(["review_reason", "含义", "组合数", "行数"],
                  [[k, reason_text.get(k, ""), v, reason_rows[k]] for k, v in reason_counter.most_common()]),
        "",
        "人工核对的文件：out/work_review_queue_maestro.csv（每个候选一行，同一组合排在一起）。决定请写进 overrides/work_overrides.csv，不要填在队列文件里。",
        "",
        "## 1. 单元测试和运行前检查",
        "",
        f"- 解析函数单元测试：{len(tests) - len(failed)}/{len(tests)} 通过（stage2_title_parser.py，测试不过脚本会停）。",
        f"- link_type 按（名字, 两端类型）查到并断言唯一：{pool['link_ids']}。",
        f"- 候选池：{len(person_gids)} 个人（作曲家和改编者），载入 {len(works):,} 个作品（含上级作品）。",
        f"- work_overrides：读到 {len(overrides)} 条，应用 {sum(o['status'] == 'applied' for o in overrides)} 条。",
        "",
        "## 2. 匹配方式的分布",
        "",
        *md_table(["match_method", "组合数", "行数", "其中自动接受的组合"],
                  [[m, k, rows_of([r for r in results if r["match_method"] == m]),
                    sum(1 for r in accepted if r["match_method"] == m)] for m, k in methods.most_common()]),
        "",
        "- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。",
        "- exact_catalog_dedup：作品号一致的候选有多个，按\"粒度、comment 是否为空、是否挂在 parts 结构里、录音数\"选出一个。",
        "- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。",
        f"- fuzzy：模糊兜底，第一名 >= {FUZZY_MIN} 且比第二名高出 >= {FUZZY_GAP}。",
        "- original_work_of_arrangement：改编行退回原作，全部进人工核对。",
        "- none：没有配到。",
        "",
        "按行的类型：",
        "",
        *md_table(["行的类型", "组合数", "配到作品", "自动接受"],
                  [[t, sum(1 for r in results if r["row_type"] == t), sum(1 for r in results if r["row_type"] == t and r["mb_work_gid"]),
                    sum(1 for r in accepted if r["row_type"] == t)] for t in ("single", "arrangement", "new_work_on_others_theme")]),
        "",
        "粒度和改编标记（配到作品的组合）：",
        "",
        *md_table(["项目", "组合数"],
                  [[f"granularity = {g}", k] for g, k in Counter(r["granularity"] for r in results if r["mb_work_gid"]).most_common()]
                  + [["is_arrangement = yes", sum(1 for r in results if r["mb_work_gid"] and r["is_arrangement"] == "yes")],
                     ["　其中单个作曲家的行、只通过 arranger 或 instrument arranger 关系配到（补充点 A）",
                      sum(1 for r in results if r["mb_work_gid"] and r["row_type"] == "single" and r["relation_used"] != "composer")]]),
        "",
        "## 3. 模糊兜底的分数",
        "",
        f"走到模糊兜底这一步的组合有 {len(fuzzy_tried)} 个（前两步没有结论的）。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。",
        "",
        "要提醒的一点：WRatio 内部包含\"子集也给高分\"的成分（和已淘汰的 token_set_ratio 类似，只是打了折扣），所以高分不一定可靠。"
        "现在靠三样东西防它：只在这个作曲家的作品里找；要求比第二名高出一截；作品号、编号、调性有矛盾的候选先排除。请重点看下面阈值附近的例子。",
        "",
        "\"第二名\"指的是另一个不同的作品：和第一名同名的重复条目、它的上级或下级不算第二名。",
        "",
        *md_table(["第一名分数", "组合数"], [[b, bins.get(b, 0)] for b in ("100", "95-99.9", "90-94.9", "85-89.9", "80-84.9", "70-79.9", "<70")]),
        "",
        "刚好过线的 10 个（按分数从低到高）：",
        "",
        *md_table(["composer_main", "MAESTRO 标题", "配到的 MB 作品", "第一名", "第二名"],
                  [[r["composer_main"], r["canonical_title"], r["mb_work_name"] or r["cand2_name"], r["score_1"], r["score_2"]] for r in passed]),
        "",
        "没过线里分数最高的 10 个：",
        "",
        *md_table(["composer_main", "MAESTRO 标题", "第一名候选", "第一名", "第二名", "原因"],
                  [[r["composer_main"], r["canonical_title"], r["cand2_name"], r["score_1"], r["score_2"], r["review_reason"]] for r in failed_rows]),
        "",
        "## 4. 自动检查",
        "",
        f"- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**{len(violations)}** 个（必须是 0）。",
        f"- 一个组合配到的作品数：全部是 0 或 1 个（每个组合只有一行结果，共 {len(results)} 行）。",
        f"- 连回 MAESTRO：maestro_aligned.csv 有 {len(joined):,} 行，原表 {len(maestro):,} 行；year 列已改名为 performance_year，没有进入任何创作年份字段。",
        f"- 上下级方向：上级作品都取自 parts 关系的 entity0（整体）。配到的作品里有上级的 {sum(1 for r in results if r['mb_parent_work_gid'])} 个。",
        "",
        "## 5. orchestrator 没进候选池的影响（只统计）",
        "",
        f"这些人里有 orchestrator 关系、且不在候选池里的作品：{sum(orch.values())} 个，涉及 {len(orch)} 个人。"
        f"没有配到作品的 {len(unmatched)} 个组合里，作曲家名下有这种作品的有 {len(orch_affected)} 个。这只是上限：不代表这些组合加了 orchestrator 就能配上。",
        "",
        "## 6. 验收抽样",
        "",
        f"已从 {len(accepted)} 个自动接受的组合里抽出 {len(sample)} 个（随机种子 {SEED}，按 match_method 分层，模糊匹配至少 15 个或全部）：",
        "",
        *md_table(["match_method", "自动接受的组合", "抽中"], [[m, len(by_method[m]), sum(1 for r in sample if r["match_method"] == m)] for m in sorted(by_method)]),
        "",
        "文件：out/work_acceptance_sample_maestro.csv。请在 correct_yes_no 列填 yes 或 no。这个文件每次运行会被覆盖，填之前请另存一份。"
        "你填完后，我再计算按组合和按行加权的准确率，以及 Wilson 95% 置信区间。现在还没有任何准确率数字。",
        "",
        "## 7. 没有配到作品的组合（按行数降序，前 40）",
        "",
        *md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "原因", "最接近的候选", "分数"],
                  [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"], r["review_reason"], r["cand2_name"], r["score_1"] if r["score_1"] is not None else ""]
                   for r in sorted(unmatched, key=lambda r: -int(r["n_rows"]))[:40]]),
        "",
        "## 8. 输出文件",
        "",
        "- out/work_map_maestro.csv：每个组合一行，主结果。",
        "- out/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。",
        "- out/work_candidates_maestro.csv：每个组合最多 5 个候选。",
        "- out/work_review_queue_maestro.csv：需要人工核对的组合。",
        "- out/work_acceptance_sample_maestro.csv：验收抽样。",
        "- out/work_overrides_log.csv：作品层 overrides 的处理结果。",
        "",
    ]
    (OUT_DIR / "stage2_maestro_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"combos {len(results)} | accepted {len(accepted)} | review {len(review)} | violations {len(violations)}")
    print("methods:", dict(methods))
    print("reasons:", dict(reason_counter))


if __name__ == "__main__":
    main()
