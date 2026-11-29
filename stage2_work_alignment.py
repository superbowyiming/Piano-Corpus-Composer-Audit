"""Stage 2: work-level alignment, MAESTRO only (decisions recorded in CLAUDE.md section 10).

Reads: raw/maestro-v3.0.0.csv, out/stage1_composer/maestro_composer_review.csv, out/stage1_composer/maestro_composite_roles.csv (stage 1 results),
overrides/work_overrides.csv (read only), archive/stage2_r5/work_map_maestro.csv (previous run, for the before/after table)
and the local MusicBrainz database (read-only session, SELECT only).
Writes (fixed names, out/stage2_work/): work_map_maestro.csv, maestro_aligned.csv, work_candidates_maestro.csv,
work_review_queue_maestro.csv, work_overrides_log.csv, work_acceptance_sample_maestro.csv, stage2_maestro_summary.md.
"""
from __future__ import annotations

import hashlib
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
from stage2_title_parser import (NUMBER_MARK, ORDINAL_LISTING, ROMAN_LISTING, Parsed, catalogs_conflict, contradiction, exact_ok,
                                 contained_genres, foreign_catalogs, genre_check, keys_conflict, keys_enharmonic, keys_equal, norm_title, number_check,
                                 numbers_of, parse_key, parse_title, run_tests, scope_for, surnames)

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR, OUT_DIR = BASE_DIR / "raw", BASE_DIR / "out" / "stage2_work"
STAGE1_DIR = BASE_DIR / "out" / "stage1_composer"  # stage 1 results (read only)
OVERRIDES_PATH = BASE_DIR / "overrides" / "work_overrides.csv"
PREVIOUS_MAP = BASE_DIR / "archive" / "stage2_r6" / "work_map_maestro.csv"  # sixth run, before the Brahms accept (2026-11-16)
SCRIPTS = [BASE_DIR / "stage2_title_parser.py", BASE_DIR / "stage2_work_alignment.py"]
FUZZY_MIN, FUZZY_GAP = 90, 8  # kept by the user for now
SEED = 2026111404  # new draw for the fourth run (date + run number)
LINK_TYPES = {
    "composer": ("composer", "artist", "work"),
    "arranger": ("arranger", "artist", "work"),
    "instrument arranger": ("instrument arranger", "artist", "work"),
    "orchestrator": ("orchestrator", "artist", "work"),
    "parts": ("parts", "work", "work"),
}
POOL_RELATIONS = ("composer", "arranger", "instrument arranger")
ARRANGER_RELATIONS = {"arranger", "instrument arranger"}
ARRANGER_PRESENT = {"yes", "yes_on_parent"}
# Confirmed by the user 2026-11-14: in the fuzzy step, entries with exactly the same catalogue number as the
# first candidate count as the same work (duplicates / other versions), not as the "second place". Set False to switch off.
SAME_CATALOG_IS_SAME_WORK = True
OVERRIDE_COLUMNS = ["source", "canonical_composer", "canonical_title", "decision", "mb_work_gid", "note"]
# optional column (user 2026-11-16): is_arrangement = yes makes the result is_arrangement = yes; empty = the usual rules
OPTIONAL_OVERRIDE_COLUMNS = ["is_arrangement"]
# a comment that only says "for piano" / "piano solo" / "original ..." describes the piano original, not an arrangement
PIANO_COMMENT = re.compile(r"^(?:for (?:solo )?piano(?: solo)?|piano solo|original(?: piano)?(?: solo)? version|original)$", re.IGNORECASE)
ARRANGEMENT_COMMENT = re.compile(r"arr|orch|transcri|\bfor\b|catch|version|reduction", re.IGNORECASE)
OTHER_INSTRUMENT = re.compile(r"violin|cello|orchestra|orch\.|organ|voice|guitar|4 hand|four hand|two pianos|2 pianos|quartet|trio|flute", re.IGNORECASE)
MULTI_MOVEMENT_GENRES = {"sonata", "sonatina", "concerto", "suite", "partita"}
# user rule 2026-11-14: a single-composer title that says it is an arrangement is never auto-accepted ("arrangement" added 2026-11-15)
TITLE_ARRANGED = re.compile(r"\barr\b|\barranged\b|\barrangement\b|\btranscription|\btranscribed\b")
# only counted and listed (no effect on results): "edition" / "version" (user's list)
TITLE_EDITION = re.compile(r"\bedition\b|\bversion\b")
# user rule 2026-11-15 (E.1): for exact catalogue matches, a genre read in the title must also be in the matched work's name or
# in its parent work's name; a mismatch is not auto-accepted (review_reason = source_label_conflict).
# 2026-11-15 it stayed off (26 hits, several of them gaps in the genre word list). 2026-11-16 (user): genre words are compared
# as contained strings and vals / konzert are added (stage2_title_parser.genre_check, contained_genres); the rule is switched
# on with no cap on the number of hits.
GENRE_CHECK_ENABLED = True
GENRE_CHECK_METHODS = {"exact_catalog", "exact_catalog_dedup"}
# user request 2026-11-15 (E.3, only counted): titles written as "a movement from a whole work"
# one-off log of the 2026-11-16 import of the user's review decisions (written by Claude's import step, read here for the summary)
OVERRIDE_IMPORT_LOG = BASE_DIR / "out" / "stage2_work" / "override_import_maestro.csv"
FROM_TITLE = re.compile(r"\bfrom\b")

# ---- collection name -> catalogue (user decision: tiny table, max 10 entries, every entry listed in the summary)
WTC = re.compile(r"\bwtc\s*(ii|i|2|1)\b|well[\s-]*tempered\s+clavier(?:[\s,]*(?:book|bk\.?|volume|vol\.?))?\s*(ii|i|2|1)\b")
TRANSCENDENTAL = re.compile(r"\btranscend\w*\s+etudes?\b|\betudes?\s+d'execution\s+transcendante\b")
HUNGARIAN = re.compile(r"\bhungarian rhapsod\w*\b")
BALLADE = re.compile(r"\bballades?\b")
SCHERZO = re.compile(r"\bscherz[oi]\b")
PRELUDE = re.compile(r"\bpreludes?\b")
BOOK = re.compile(r"\b(?:book|livre)\s*(ii|i|2|1)\b")
NO_N = re.compile(r"(?:\bno|\bnr)\.?\s*(\d+)\b")
# "S. 244 no. 10 bis" is another version of No. 10, never the No. 10 itself (user decision 2026-11-14)
BIS = re.compile(r"(?:\bno|\bnr)\.?\s*\d+\s*bis\b")
CHOPIN_OPUS = {"Chopin Ballade": ["23", "38", "47", "52"], "Chopin Scherzo": ["20", "31", "39", "54"]}
COLLECTION_RULES = [
    ("WTC I", "标题含 \"WTC I\" 或 \"Well-Tempered Clavier Book I\"，加调性", "Bach 的 BWV 846 到 869 里调性相同的那首"),
    ("WTC II", "标题含 \"WTC II\" 或 \"Well-Tempered Clavier Book II\"，加调性", "Bach 的 BWV 870 到 893 里调性相同的那首"),
    ("Transcendental Etude", "标题含 \"Transcendental Etude No. N\"（Liszt）", "S. 139 的第 N 首"),
    ("Hungarian Rhapsody", "标题含 \"Hungarian Rhapsody No. N\"（Liszt）", "S. 244 的第 N 首；\"No. N bis\" 之类的另一版本不算"),
    ("Chopin Ballade", "标题含 \"Ballade No. N\"（Chopin）", "Op. 23、38、47、52"),
    ("Chopin Scherzo", "标题含 \"Scherzo No. N\"（Chopin）", "Op. 20、31、39、54"),
    ("Debussy Preludes", "标题含 Prelude，同时写明 Book I 或 II 和 \"No. N\"（Debussy）；只有曲名没有编号的不用", "L. 117 或 L. 123 的第 N 首"),
]
# rules that work by adding a catalogue number to the title (then the normal exact-catalogue step runs)
CATALOG_RULE_NAMES = {"Transcendental Etude", "Hungarian Rhapsody", "Chopin Ballade", "Chopin Scherzo", "Debussy Preludes"}
# NOT enabled: the user decided (2026-11-14) not to enable these; such titles go to manual review (counted in the summary only)
PROPOSED_RULES = [
    ("Paganini Etude No. N（Liszt）", r"paganini etude|grandes? etudes? de paganini|etudes? d'apres paganini", "S. 141 的第 N 首"),
    ("Images Book I / II（Debussy）", r"\bimages\b", "L. 110 / L. 111"),
    ("Iberia Book N（Albéniz）", r"\biberia\b", "Iberia 第 N 册"),
    ("Sonata No. N，没有作品号（Beethoven、Mozart、Scriabin、Prokofiev 等）", r"\bsonata no\.? ?\d+", "各作曲家的奏鸣曲编号对应的作品号"),
    ("Etudes-Tableaux（Rachmaninoff）", r"etudes?[- ]tableaux", "Op. 33 / Op. 39"),
]

def plain_comment(comment: str) -> bool:
    return comment == "" or bool(PIANO_COMMENT.match(comment.strip()))


MAP_COLUMNS = [
    "canonical_composer", "canonical_title", "n_rows", "composer_main", "composer_mb_gid", "arranger", "arranger_mb_gid",
    "roles_source", "row_type", "is_arrangement", "arranger_in_work_relations",
    "parsed_catalog", "parsed_number", "parsed_listed", "parsed_key", "parsed_movement", "partial_movements", "collection_rule",
    "mb_work_gid", "mb_work_name", "mb_work_comment", "mb_work_composer_gid", "mb_work_composer_name",
    "mb_parent_work_gid", "mb_parent_work_name", "mb_top_work_gid", "mb_top_work_name", "granularity", "relation_used",
    "title_numbers", "work_numbers", "number_check", "genre_check", "work_other_arrangers",
    "match_method", "match_basis", "score_1", "score_2", "score_token_sort", "score_wratio", "fuzzy_best_text",
    "n_candidates", "cand2_gid", "cand2_name", "confidence",
    "needs_review", "review_reason", "auto_method", "auto_mb_work_gid", "override_decision", "override_note",
]
FLOAT_COLUMNS = {"score_1", "score_2", "score_token_sort", "score_wratio"}


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    frame = pd.DataFrame(rows, columns=columns)
    for column in frame.columns:
        frame[column] = frame[column].map(lambda v: "" if v is None or (isinstance(v, float) and math.isnan(v)) else
                                          (str(int(v)) if isinstance(v, float) and v == int(v) and column not in FLOAT_COLUMNS else v))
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
                                 "aliases": [], "key_attr": "", "recordings": 0, "composers": [], "has_children": False,
                                 "arrangers": []}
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
            arranger_ids = [link_ids[name] for name in ("arranger", "instrument arranger")]
            cur.execute(
                """SELECT DISTINCT law.entity1, l.link_type, a.gid::text, a.name FROM musicbrainz.l_artist_work law
                   JOIN musicbrainz.link l ON l.id = law.link JOIN musicbrainz.artist a ON a.id = law.entity0
                   WHERE l.link_type = ANY(%s) AND law.entity1 = ANY(%s) ORDER BY 1, 4""", (arranger_ids, all_ids))
            for work_id, link_type, gid, name in cur.fetchall():
                if int(work_id) in works:
                    works[int(work_id)]["arrangers"].append((gid, name, rel_name[int(link_type)]))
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


def fetch_composer_years(work_ids: list[int], composer_link: int) -> set[int]:
    """User request 2026-11-16 (E, only counted): works that carry a composer relation with a begin or end year."""
    if not work_ids:
        return set()
    connection = psycopg2.connect(**DB_CONFIG)
    connection.set_session(readonly=True)
    try:
        with connection.cursor() as cur:
            cur.execute("""SELECT DISTINCT law.entity1 FROM musicbrainz.l_artist_work law JOIN musicbrainz.link l ON l.id = law.link
                           WHERE l.link_type = %s AND law.entity1 = ANY(%s)
                             AND (l.begin_date_year IS NOT NULL OR l.end_date_year IS NOT NULL)""", (composer_link, work_ids))
            return {int(r[0]) for r in cur.fetchall()}
    finally:
        connection.close()


# ============================================================================ matching
class Matcher:
    def __init__(self, pool: dict[str, Any]):
        self.works = pool["works"]
        self.person_works = pool["person_works"]
        self.cache: dict[tuple[int, frozenset], dict[str, Any]] = {}
        self.foreign_cache: dict[tuple[int, frozenset], bool] = {}
        self.numbers_cache: dict[tuple[int, frozenset], set] = {}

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

    def is_foreign(self, work_id: int, people: frozenset) -> bool:
        """The work name carries a catalogue number of someone who is neither composer_main nor arranger of the row."""
        key = (work_id, people)
        if key not in self.foreign_cache:
            self.foreign_cache[key] = bool(foreign_catalogs(self.works[work_id]["name"], people))
        return self.foreign_cache[key]

    def tops(self, ids: list[int]) -> list[int]:
        chosen = set(ids)
        return [w for w in ids if not (set(self.ancestors(w)) & chosen)]

    def order_key(self, work_id: int, prefer_plain: bool) -> tuple:
        work = self.works[work_id]
        plain = plain_comment(work["comment"])
        structured = "parent" in work or work["has_children"]
        return (0 if plain == prefer_plain else 1, 0 if structured else 1, -work["recordings"])

    def native_first(self, ids: list[int], people: frozenset) -> list[int]:
        native = [w for w in ids if not self.is_foreign(w, people)]
        return native or ids

    def own_numbers(self, work_id: int, scope: frozenset) -> set:
        """Numbers in the work's own name (No. / Nr. / sub-numbers / roman-numeral item number)."""
        key = (work_id, scope)
        if key not in self.numbers_cache:
            self.numbers_cache[key] = numbers_of(parse_title(self.works[work_id]["name"], scope))
        return self.numbers_cache[key]

    def other_arranged(self, work_id: int, own_gid: str) -> bool:
        return any(gid != own_gid for gid, _, _ in self.works[work_id]["arrangers"])

    def own_arranger_first(self, ids: list[int], own_gid: str | None) -> list[int]:
        """User rule 2026-11-14 (non-arrangement rows only, own_gid = composer_main): works carrying an arranger or
        instrument arranger relation of somebody else go to the back; if any other candidate is left, only those count."""
        if own_gid is None:
            return ids
        kept = [w for w in ids if not self.other_arranged(w, own_gid)]
        return kept or ids

    def different_pieces(self, ids: list[int], scope: frozenset) -> list[tuple[int, int, str]]:
        """Pairs of candidates that cannot be the same piece: both names carry numbers and none is shared, or both keys
        are known and conflict (enharmonic spellings excepted). Empty list = all candidates may be entries of one piece."""
        pairs = []
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                na, nb = self.own_numbers(a, scope), self.own_numbers(b, scope)
                ka, kb = self.view(a, scope)["parsed"].key, self.view(b, scope)["parsed"].key
                if na and nb and not (na & nb):
                    pairs.append((a, b, "number"))
                elif keys_conflict(ka, kb) and not keys_enharmonic(ka, kb):
                    pairs.append((a, b, "key"))
        return pairs

    def narrow(self, source: Parsed, ids: list[int], scope: frozenset, prefer_plain: bool, people: frozenset,
               own_gid: str | None = None, check_pieces: bool = False) -> dict[str, Any]:
        """Catalogue ownership, other people's arrangements (non-arrangement rows), granularity, then comment / parts
        structure / recordings. pick is None when tied. With check_pieces (the exact-catalogue dedup), choosing one piece
        among candidates that are different pieces is flagged (user rule 2026-11-14); choosing the whole collection is kept."""
        flags = []
        ids = self.native_first(ids, people)
        ids = self.own_arranger_first(ids, own_gid)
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
            return {"pick": None, "ranked": ranked, "flags": flags + ["exact_multiple_tied"], "deduped": True, "different": []}
        different = self.different_pieces(ranked, scope) if check_pieces and len(ranked) > 1 else []
        if different and not self.works[ranked[0]]["has_children"]:
            flags.append("dedup_among_different_pieces")
        return {"pick": ranked[0], "ranked": ranked, "flags": flags, "deduped": len(ranked) > 1, "different": different}

    def key_genre_set(self, source: Parsed, pool_ids: list[int], scope: frozenset) -> list[int]:
        if not (source.genres and source.key and source.key[1]):
            return []
        return [w for w in pool_ids
                if source.genres <= self.view(w, scope)["parsed"].genres and keys_equal(source.key, self.view(w, scope)["parsed"].key)
                and (not source.numbers or source.numbers <= self.view(w, scope)["parsed"].numbers)]

    def run(self, source: Parsed, pool_ids: list[int], scope: frozenset, prefer_plain: bool, people: frozenset,
            collection_ids: list[int] | None = None, own_gid: str | None = None) -> dict[str, Any]:
        """Collection map, then steps A, B, C on one pool. own_gid: composer_main of a non-arrangement row (rule 2026-11-14)."""
        result: dict[str, Any] = {"method": "none", "pick": None, "ranked": [], "flags": [], "score_1": None, "score_2": None,
                                  "tsr": None, "wr": None, "best_text": "", "bases": {}, "different": []}
        if not pool_ids:
            result["flags"] = ["no_candidate"]
            return result
        pool_set = set(pool_ids)
        views = {w: self.view(w, scope) for w in pool_ids}
        in_collection = [w for w in (collection_ids or []) if w in pool_set]
        # ---- collection name -> catalogue (only for titles without a catalogue number)
        if in_collection and not source.catalogs:
            narrowed = self.narrow(source, in_collection, scope, prefer_plain, people, own_gid, check_pieces=True)
            result.update(pick=narrowed["pick"], ranked=narrowed["ranked"], flags=narrowed["flags"], different=narrowed["different"],
                          method="collection_map" if narrowed["pick"] else "none")
            return result
        # ---- step A: exact catalogue match
        if source.catalogs:
            exact = [w for w in pool_ids if exact_ok(source, views[w]["parsed"])]
            if exact:
                narrowed = self.narrow(source, exact, scope, prefer_plain, people, own_gid, check_pieces=True)
                result.update(pick=narrowed["pick"], ranked=narrowed["ranked"], flags=narrowed["flags"], different=narrowed["different"],
                              method=("exact_catalog_dedup" if narrowed["deduped"] else "exact_catalog") if narrowed["pick"] else "none")
                return result
            # the catalogue number exists in the pool but its key contradicts the title: the source label conflicts with itself
            loose = [w for w in pool_ids if exact_ok(source, views[w]["parsed"], check_key=False)]
            if loose and source.key:
                keyless = Parsed(catalogs=source.catalogs, subs=source.subs, numbers=source.numbers, movement=source.movement)
                by_catalog = self.narrow(keyless, loose, scope, prefer_plain, people, own_gid)["ranked"][:3]
                by_key_all = in_collection or self.key_genre_set(source, pool_ids, scope)
                by_key = sorted(self.tops(self.native_first(by_key_all, people)), key=lambda w: (self.order_key(w, prefer_plain), w))[:3]
                bases = {w: "by_key" for w in by_key}
                bases.update({w: "by_catalog" for w in by_catalog})
                result.update(ranked=by_catalog + [w for w in by_key if w not in by_catalog], flags=["source_label_conflict"], bases=bases)
                return result
        # ---- step B: no catalogue number; genre + key (+ number) must agree and be unique
        elif source.genres and source.key and source.key[1]:
            same = self.native_first(self.key_genre_set(source, pool_ids, scope), people)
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
        # ---- step C: fuzzy fallback inside the pool (candidates with someone else's catalogue number are set aside)
        allowed = self.own_arranger_first(self.native_first([w for w in pool_ids if not contradiction(source, views[w]["parsed"])], people), own_gid)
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
        best: dict[int, tuple[float, float, float, str]] = {}
        for owner, a, b, text in zip(owners, scores_a, scores_b, choices):
            score = float(max(a, b))
            if owner not in best or score > best[owner][0]:
                best[owner] = (score, float(a), float(b), text)
        # among candidates tied at the best score, the first one is a work that has no ancestor in the tie (the whole,
        # not one of its movements), then comment / parts structure / recordings; never the accident of database ids
        best_score = max(v[0] for v in best.values())
        tied = [w for w in best if best[w][0] >= best_score - 0.01]
        top = min(self.tops(tied), key=lambda w: (self.order_key(w, prefer_plain), w))
        ranked_all = [top] + sorted((w for w in best if w != top), key=lambda w: (-best[w][0], self.order_key(w, prefer_plain), w))
        top_name = normalize(self.works[top]["name"])
        top_parsed = views[top]["parsed"]
        family = {w for w in ranked_all if normalize(self.works[w]["name"]) == top_name
                  or top in self.ancestors(w) or w in self.ancestors(top)}
        score_2_strict = max((best[w][0] for w in ranked_all if w not in family), default=0.0)
        if SAME_CATALOG_IS_SAME_WORK and top_parsed.catalogs:
            # entries with exactly the same catalogue number, sub-number and numbering as the first one are
            # duplicates or other versions of that same work (orchestrations etc.), not a different "second place"
            family |= {w for w in ranked_all if (views[w]["parsed"].catalogs & top_parsed.catalogs)
                       and not catalogs_conflict(top_parsed, views[w]["parsed"])
                       and views[w]["parsed"].subs == top_parsed.subs and views[w]["parsed"].numbers == top_parsed.numbers}
        others = [w for w in ranked_all if w not in family]
        score_1, score_2 = best[top][0], (best[others[0]][0] if others else 0.0)
        result["same_catalog_rule"] = score_1 >= FUZZY_MIN and score_1 - score_2 >= FUZZY_GAP and score_1 - score_2_strict < FUZZY_GAP
        result.update(score_1=round(score_1, 1), score_2=round(score_2, 1), ranked=ranked_all[:5],
                      tsr=round(best[top][1], 1), wr=round(best[top][2], 1), best_text=best[top][3],
                      top=top, second=others[0] if others else None, family=sorted(family),
                      scores={w: (round(best[w][0], 1), round(best[w][1], 1), round(best[w][2], 1), best[w][3]) for w in ranked_all[:8]})
        if score_1 < FUZZY_MIN:
            result["flags"] = ["fuzzy_below_threshold"]
        elif score_1 - score_2 < FUZZY_GAP:
            result["flags"] = ["fuzzy_gap_too_small"]
        else:
            group = [w for w in family if best[w][0] >= score_1 - 0.01]
            narrowed = self.narrow(source, group, scope, prefer_plain, people, own_gid)
            rest = [w for w in ranked_all[:5] if w not in narrowed["ranked"]]
            result.update(pick=narrowed["pick"], ranked=narrowed["ranked"] + rest, flags=narrowed["flags"],
                          method="fuzzy" if narrowed["pick"] else "none")
        return result


def collection_candidates(source: Parsed, composer_main: str, matcher: Matcher | None, pool_ids: list[int], scope: frozenset) -> tuple[str, list[int] | None]:
    """Collection name -> catalogue. Returns (rule name, candidate ids) ; may add a catalogue number to `source`.
    Only used when the title carries no catalogue number."""
    surname = normalize(composer_main.split()[-1])
    match = WTC.search(source.text)
    if match and surname == "bach" and source.key and source.key[1]:
        book = (match.group(1) or match.group(2))
        second = book in {"ii", "2"}
        low, high = (870, 893) if second else (846, 869)
        ids = []
        for w in pool_ids:
            parsed = matcher.view(w, scope)["parsed"]
            own = parse_title(matcher.works[w]["name"], scope).catalogs
            numbers = [int(re.match(r"\d+", n).group()) for c, n in own if c == "bwv"]
            if any(low <= n <= high for n in numbers) and keys_equal(source.key, parsed.key):
                ids.append(w)
        return ("WTC II" if second else "WTC I"), ids
    if source.catalogs:
        return "", None
    if TRANSCENDENTAL.search(source.text) and surname == "liszt" and len(source.numbers) == 1:
        source.catalogs.add(("s", "139"))
        return "Transcendental Etude", None
    written = {int(n) for n in NO_N.findall(source.text)}  # numbers written as "No. N" in the title
    if len(written) != 1 or source.numbers != written:
        return "", None
    number = next(iter(written))
    if HUNGARIAN.search(source.text) and surname == "liszt":
        source.catalogs.add(("s", "244"))
        return "Hungarian Rhapsody", None
    if surname == "chopin" and 1 <= number <= 4:
        for rule, pattern in (("Chopin Ballade", BALLADE), ("Chopin Scherzo", SCHERZO)):
            if pattern.search(source.text):
                source.catalogs.add(("op", CHOPIN_OPUS[rule][number - 1]))
                return rule, None
    book = BOOK.search(source.text)
    if surname == "debussy" and PRELUDE.search(source.text) and book:
        source.catalogs.add(("l", "123" if book.group(1) in {"ii", "2"} else "117"))
        return "Debussy Preludes", None
    return "", None


def collection_rule_tests() -> list[tuple[str, bool]]:
    """Self-checks of the collection rules (titles taken from MAESTRO and MB). The script stops if one fails."""
    def apply(title: str, composer: str) -> tuple[str, set]:
        source = parse_title(title, scope_for(composer))
        rule, _ = collection_candidates(source, composer, None, [], scope_for(composer))
        return rule, source.catalogs
    cases = [
        ("Hungarian Rhapsody No. 13 (arr. Volodos)", "Franz Liszt", ("Hungarian Rhapsody", {("s", "244")})),
        ("Hungarian Rhapsody No. 15 in A Minor", "Franz Liszt", ("Hungarian Rhapsody", {("s", "244")})),
        ("Hungarian Rhapsody No. 10, S. 244/10", "Franz Liszt", ("", {("s", "244")})),
        ("Hungarian Rhapsody", "Franz Liszt", ("", set())),
        ("Ballade No. 2 in F Major", "Frédéric Chopin", ("Chopin Ballade", {("op", "38")})),
        ("Scherzo No. 3", "Frédéric Chopin", ("Chopin Scherzo", {("op", "39")})),
        ("Ballade No. 2 in F Major", "Johannes Brahms", ("", set())),
        ("Prelude No. 6, Book I, \"Des pas sur la neige\"", "Claude Debussy", ("Debussy Preludes", {("l", "117")})),
        ("Prelude No. 7, Book II, La terrasse des audiences du clair de lune", "Claude Debussy", ("Debussy Preludes", {("l", "123")})),
        ("Prelude No. 24 \"Fireworks\"", "Claude Debussy", ("", set())),
        ("Preludes No. 2, 6, 12", "Claude Debussy", ("", set())),
        ("Preludes, Book II, III - La puerta del vino", "Claude Debussy", ("", set())),
        ("Transcendental Etude No. 4 \"Mazeppa\"", "Franz Liszt", ("Transcendental Etude", {("s", "139")})),
    ]
    results = [(f"合集规则: {title} ({composer})", apply(title, composer) == expected) for title, composer, expected in cases]
    results.append(("合集规则: 'S. 244 no. 10 bis' 算另一版本", bool(BIS.search(norm_title("Hungarian Rhapsody no. 10 in E major, S. 244 no. 10 bis")))))
    results.append(("合集规则: 'No. 10 in E major' 不算 bis", not BIS.search(norm_title("19 Hungarian Rhapsodies, S. 244 / R. 106: No. 10 in E major"))))
    return results


# ============================================================================ main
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
        record = {c: unicodedata.normalize("NFC", str(record[c]).strip()) if c in frame.columns else ""
                  for c in OVERRIDE_COLUMNS + OPTIONAL_OVERRIDE_COLUMNS}
        if any(record.values()):
            rows.append({**record, "row_no": str(index + 2), "n_combos": "0", "status": "pending", "reason": ""})
    return rows


def override_key(composer: object, title: object) -> tuple[str, str]:
    """User decision 2026-11-16: overrides are matched with leading and trailing spaces removed on both sides (inner spaces are
    kept) and in NFC form. Two pairs of MAESTRO titles differ only by trailing spaces (Bach BWV 854, Beethoven WoO 80); they are
    the same title, and one override applies to every combo with the same key."""
    return unicodedata.normalize("NFC", str(composer).strip()), unicodedata.normalize("NFC", str(title).strip())


def override_key_tests() -> list[tuple[str, bool]]:
    return [
        ("末尾空格去掉后相同（Janáček）", override_key("Leoš Janáček", "In the Mists, I. Andante  ") == override_key("Leoš Janáček", "In the Mists, I. Andante")),
        ("开头空格也去掉", override_key(" Franz Liszt", " Widmung") == override_key("Franz Liszt", "Widmung")),
        ("中间的两个空格不合并", override_key("X", "Sonata in C  Minor") != override_key("X", "Sonata in C Minor")),
        ("composer 两边也去空格", override_key("Franz Schubert ", "Erlkoenig") == override_key("Franz Schubert", "Erlkoenig")),
        ("NFC：分解写法的 é 和合成写法相同", override_key("Frédéric Chopin", "x") == override_key("Frédéric Chopin", "x")),
    ]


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
    rule_tests = collection_rule_tests()
    rule_failed = [name for name, ok in rule_tests if not ok]
    print(f"Collection rule tests: {len(rule_tests) - len(rule_failed)}/{len(rule_tests)} passed")
    if rule_failed:
        raise SystemExit("合集规则自检没有全部通过，停止：" + "；".join(rule_failed))
    key_tests = override_key_tests()
    key_failed = [name for name, ok in key_tests if not ok]
    print(f"Override key tests: {len(key_tests) - len(key_failed)}/{len(key_tests)} passed")
    if key_failed:
        raise SystemExit("override 键的单元测试没有全部通过，停止：" + "；".join(key_failed))
    if not PREVIOUS_MAP.exists():  # user rule 2026-11-15: never skip the before/after comparison silently
        raise SystemExit(f"找不到上一轮的结果 {PREVIOUS_MAP}，停止。请先确认备份位置，再改脚本开头的 PREVIOUS_MAP。")

    overrides = read_overrides()
    maestro = pd.read_csv(RAW_DIR / "maestro-v3.0.0.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    people_table = read_csv(STAGE1_DIR / "maestro_composer_review.csv").set_index("source_key")
    roles = read_csv(STAGE1_DIR / "maestro_composite_roles.csv").set_index(["canonical_composer", "canonical_title"])

    # ---- combos: distinct (canonical_composer, canonical_title) with the stage-1 roles
    combos = []
    for (composer, title), group in maestro.groupby(["canonical_composer", "canonical_title"], sort=True):
        if " / " in composer:
            role = roles.loc[(composer, title)]
            main_name, arranger, source = role["composer_main"], role["arranger"], role["roles_source"]
            row_type = "arrangement" if arranger else "new_work_on_others_theme"
        elif (composer, title) in roles.index:  # 2026-11-30: one piece of a single-composer string re-credited by title (RDA rule)
            role = roles.loc[(composer, title)]
            main_name, arranger, source = role["composer_main"], role["arranger"], role["roles_source"]
            row_type = "arrangement" if arranger else "new_work_on_others_theme"
        else:
            main_name, arranger, source, row_type = composer, "", "single", "single"
        if not main_name:
            raise SystemExit(f"阶段 1 里这个字符串还没有作曲家（roles_unresolved）：{composer}")
        combos.append({"canonical_composer": composer, "canonical_title": title, "n_rows": len(group),
                       "composer_main": main_name, "arranger": arranger, "roles_source": source, "row_type": row_type,
                       "composer_mb_gid": people_table.loc[main_name, "mb_gid"],
                       "arranger_mb_gid": people_table.loc[arranger, "mb_gid"] if arranger and arranger in people_table.index else ""})
    person_gids = sorted({c["composer_mb_gid"] for c in combos} | {c["arranger_mb_gid"] for c in combos if c["arranger_mb_gid"]})
    if "" in person_gids:
        raise SystemExit("有作曲家没有 mb_gid，阶段 1 的结果不完整")

    pool = fetch_pool(person_gids, [o["mb_work_gid"] for o in overrides if o["mb_work_gid"]])
    works, person_works = pool["works"], pool["person_works"]
    by_gid = {w["gid"]: w["id"] for w in works.values()}
    matcher = Matcher(pool)
    print("link types:", pool["link_ids"], "| works loaded:", len(works))

    def arranger_level(work_id: int | None, arranger_gid: str) -> str:
        """Is the arranger on the work (or one of its parent works) as arranger / instrument arranger?"""
        if not work_id:
            return ""
        if not arranger_gid:
            return "unknown"  # the arranger has no MB match in stage 1, so nothing can be checked: never auto-accept
        arranged = person_works.get(arranger_gid, {})
        if arranged.get(work_id, set()) & ARRANGER_RELATIONS:
            return "yes"
        if any(arranged.get(a, set()) & ARRANGER_RELATIONS for a in matcher.ancestors(work_id)):
            return "yes_on_parent"
        return "no"

    # ---- match every combo
    results, candidate_rows, converted = [], [], []
    fallback_effect = []  # arrangement rows where excluding other people's arrangements changed the fallback result
    demotion_effect = []  # non-arrangement rows whose result changed because other people's arrangements went to the back

    def brief(o: dict[str, Any]) -> dict[str, Any]:
        return {k: o.get(k) for k in ("method", "flags", "pick", "score_1", "score_2", "top", "second", "scores")}
    debug: dict[tuple[str, str], dict[str, Any]] = {}
    for combo in combos:
        scope = scope_for(combo["composer_main"], combo["arranger"])
        people = surnames(combo["composer_main"], combo["arranger"])
        source = parse_title(combo["canonical_title"], scope)
        main_gid, arr_gid = combo["composer_mb_gid"], combo["arranger_mb_gid"]
        main_works = person_works.get(main_gid, {})
        had_catalogs = bool(source.catalogs)
        rule, collection_ids = collection_candidates(source, combo["composer_main"], matcher, list(main_works), scope)
        # "S. 244 no. N bis" and similar are other versions, never the No. N of the collection (user decision)
        excluded = ({w for w in main_works if BIS.search(norm_title(works[w]["name"])) and ("s", "244") in matcher.view(w, scope)["parsed"].catalogs}
                    if rule == "Hungarian Rhapsody" else set())
        allowed = [w for w in main_works if w not in excluded]
        basis = ""
        if combo["row_type"] == "arrangement":
            tier1 = [w for w in allowed if "composer" in main_works[w] and arranger_level(w, arr_gid) in ARRANGER_PRESENT]
            outcome = matcher.run(source, tier1, scope, False, people, collection_ids)
            tiers = {"tier1": brief(outcome)}
            if outcome["pick"] is None:
                tier1_set = set(tier1)
                tier2_all = [w for w in allowed if "composer" in main_works[w] and w not in tier1_set]
                # user decision 2026-11-14: the "original" must not be somebody else's arrangement. This row's arranger is not
                # on these works by definition, so any arranger / instrument arranger relation belongs to another person.
                tier2 = [w for w in tier2_all if not works[w]["arrangers"]]
                fallback = matcher.run(source, tier2, scope, True, people, collection_ids)
                unfiltered = matcher.run(source, tier2_all, scope, True, people, collection_ids)  # the round-2 behaviour
                tiers.update(tier2_all=brief(unfiltered), tier2=brief(fallback))
                if fallback["pick"] is None and unfiltered["pick"] is not None and works[unfiltered["pick"]]["arrangers"]:
                    fallback = {**unfiltered, "pick": None, "method": "none", "flags": ["only_other_arrangement_found"]}
                if unfiltered["pick"] != fallback["pick"]:
                    fallback_effect.append({"combo": combo, "before": unfiltered["pick"], "after": fallback["pick"],
                                            "after_method": fallback["method"], "after_flags": list(fallback["flags"])})
                if fallback["pick"] is not None or not outcome["ranked"] or "only_other_arrangement_found" in fallback["flags"]:
                    outcome = fallback
        else:
            tiers = {}
            outcome = matcher.run(source, allowed, scope, True, people, collection_ids, own_gid=main_gid)
            without = matcher.run(source, allowed, scope, True, people, collection_ids)  # same run without the 2026-11-14 demotion
            if (without["pick"], without["method"], without["flags"]) != (outcome["pick"], outcome["method"], outcome["flags"]):
                demotion_effect.append({"combo": combo, "before": without["pick"], "after": outcome["pick"],
                                        "before_method": without["method"], "after_method": outcome["method"],
                                        "before_flags": list(without["flags"]), "after_flags": list(outcome["flags"])})
        pick = outcome["pick"]
        if rule in CATALOG_RULE_NAMES and pick and outcome["method"].startswith("exact_catalog"):
            outcome["method"] = "collection_map"
        debug[(combo["canonical_composer"], combo["canonical_title"])] = {
            "top": outcome.get("top"), "second": outcome.get("second"), "family": outcome.get("family", []),
            "scores": outcome.get("scores", {}), "scope": scope, "excluded": excluded, "tiers": tiers,
            "different": outcome.get("different", []), "ranked": list(outcome["ranked"])}
        # decision 3 (user): an arrangement row matched to a work without the arranger is the ORIGINAL work, whatever the step
        level = arranger_level(pick, arr_gid) if combo["row_type"] == "arrangement" else ""
        if combo["row_type"] == "arrangement" and pick and level not in ARRANGER_PRESENT:
            basis = outcome["method"]
            outcome["method"] = "original_work_of_arrangement"
            outcome["flags"] = list(outcome["flags"]) + ["original_work_of_arrangement"]
            converted.append((combo["canonical_composer"], combo["canonical_title"], basis))
        row = {**{k: combo[k] for k in ("canonical_composer", "canonical_title", "n_rows", "composer_main", "composer_mb_gid",
                                         "arranger", "arranger_mb_gid", "roles_source", "row_type")},
               # the column records a rule only when it was actually used (a WTC title that already carries a BWV number is not)
               "arranger_in_work_relations": level, "collection_rule": rule if (rule in CATALOG_RULE_NAMES or not had_catalogs) else "",
               "parsed_catalog": "; ".join(f"{c} {n}" for c, n in sorted(source.catalogs)),
               "parsed_number": "; ".join(str(n) for n in sorted(source.numbers)),
               "parsed_listed": "; ".join(str(n) for n in sorted(source.listed)),
               "parsed_key": " ".join(x for x in (source.key or ()) if x),
               "parsed_movement": source.movement or "", "partial_movements": "yes" if source.partial else "no",
               "match_method": outcome["method"],
               "match_basis": basis or (rule if outcome["method"] == "collection_map" else
                                        "fuzzy_same_catalog_dedup" if outcome["method"] == "fuzzy" and outcome.get("same_catalog_rule") else ""),
               "score_1": outcome["score_1"], "score_2": outcome["score_2"], "score_token_sort": outcome["tsr"],
               "score_wratio": outcome["wr"], "fuzzy_best_text": outcome["best_text"], "_source_stripped": source.stripped,
               "_source_key": source.key, "n_candidates": len(outcome["ranked"]), "_flags": list(outcome["flags"]),
               "_ranked": outcome["ranked"], "_pick": pick, "_bases": outcome["bases"], "_scope": scope, "_source": source}
        results.append(row)

    # ---- overrides (priority over automatic rules)
    index = {(r["canonical_composer"], r["canonical_title"]): r for r in results}
    # overrides are matched by override_key (no leading / trailing spaces, NFC); one key may cover several combos (user 2026-11-16)
    override_index: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in results:
        override_index[override_key(r["canonical_composer"], r["canonical_title"])].append(r)
    shared_keys = {k: v for k, v in override_index.items() if len(v) > 1}
    seen = Counter(override_key(o["canonical_composer"], o["canonical_title"]) for o in overrides)
    for row in results:
        row["auto_method"], row["auto_mb_work_gid"] = row["match_method"], works[row["_pick"]]["gid"] if row["_pick"] else ""
        row["override_decision"], row["override_note"], row["_override_is_arrangement"] = "", "", ""
    for o in overrides:
        key = override_key(o["canonical_composer"], o["canonical_title"])
        decision = o["decision"].casefold()
        targets = override_index.get(key, [])
        o["n_combos"] = str(len(targets))
        if o["source"].casefold() != "maestro":
            o.update(status="not_applied", reason="目前只处理 source = MAESTRO")
        elif decision not in {"accept", "reject", "use_work_gid"}:
            o.update(status="not_applied", reason=f"decision 无法识别：{o['decision']!r}")
        elif o["is_arrangement"] not in {"", "yes"}:
            o.update(status="not_applied", reason=f"is_arrangement 只能是 yes 或空：{o['is_arrangement']!r}")
        elif seen[key] > 1:
            o.update(status="not_applied", reason="同一组合有多条记录，全部不应用")
        elif not targets:
            o.update(status="not_applied", reason="找不到这个 canonical_composer 加 canonical_title 的组合（已去掉首尾空格再比）")
        elif decision == "accept" and not all(t["auto_mb_work_gid"] for t in targets):
            o.update(status="not_applied", reason="自动结果没有选出作品，accept 无对象；请用 use_work_gid")
        elif decision == "accept" and o["mb_work_gid"] and any(o["mb_work_gid"] != t["auto_mb_work_gid"] for t in targets):
            o.update(status="not_applied", reason="mb_work_gid 与当前自动结果不一致，未应用")
        elif decision == "use_work_gid" and o["mb_work_gid"] not in by_gid:
            o.update(status="not_applied", reason="MB 里找不到这个作品 gid")
        else:
            for target in targets:
                if decision == "reject":
                    target["_pick"] = None
                elif decision == "use_work_gid":
                    target["_pick"] = by_gid[o["mb_work_gid"]]
                target.update(match_method=f"override_{decision}", override_decision=decision, override_note=o["note"], _flags=[],
                              _override_is_arrangement=o["is_arrangement"])
            o.update(status="applied")
    write_csv(OUT_DIR / "work_overrides_log.csv", overrides,
              ["row_no"] + OVERRIDE_COLUMNS + OPTIONAL_OVERRIDE_COLUMNS + ["n_combos", "status", "reason"])

    # ---- genre check (user rule 2026-11-15, E.1; contained genre words and no cap since 2026-11-16)
    genre_info: dict[tuple[str, str], tuple[set, set]] = {}
    genre_hits_overridden = []  # the automatic result would be hit, but the combination is decided by an override
    for row in results:
        row["genre_check"] = ""
        if row["override_decision"] and row["auto_method"] in GENRE_CHECK_METHODS and row["auto_mb_work_gid"] in by_gid:
            auto_pick = by_gid[row["auto_mb_work_gid"]]
            auto_chain = matcher.ancestors(auto_pick)
            auto_names = [works[auto_pick]["name"]] + ([works[auto_chain[0]]["name"]] if auto_chain else [])
            if genre_check(row["_source"], auto_names) == "mismatch":
                genre_hits_overridden.append((row, works[auto_pick]["name"]))
        if row["_pick"] and row["match_method"] in GENRE_CHECK_METHODS:
            chain = matcher.ancestors(row["_pick"])
            names = [works[row["_pick"]]["name"]] + ([works[chain[0]]["name"]] if chain else [])
            row["genre_check"] = genre_check(row["_source"], names)
            genre_info[(row["canonical_composer"], row["canonical_title"])] = (
                contained_genres(row["_source"].text), set().union(*(contained_genres(n) for n in names)))
    genre_hits = [r for r in results if r["genre_check"] == "mismatch"]
    genre_rule_on = GENRE_CHECK_ENABLED  # no cap on the number of hits (user 2026-11-16)
    print("genre check:", dict(Counter(r["genre_check"] for r in results if r["genre_check"])), "| rule on:", genre_rule_on)

    # ---- finish rows: work fields, granularity, flags, checks, suggestions
    violations, suggestions = [], {}
    for row in results:
        pick = row["_pick"]
        flags = row.pop("_flags")
        bases = row.pop("_bases")
        scope = row.pop("_scope")
        title_parsed = row.pop("_source")
        main_gid = row["composer_mb_gid"]
        rels = person_works.get(main_gid, {}).get(pick, set()) if pick else set()
        is_arrangement = row["row_type"] == "arrangement"
        row.update({k: "" for k in ("mb_work_gid", "mb_work_name", "mb_work_comment", "mb_work_composer_gid", "mb_work_composer_name",
                                     "mb_parent_work_gid", "mb_parent_work_name", "mb_top_work_gid", "mb_top_work_name",
                                     "granularity", "relation_used", "cand2_gid", "cand2_name", "work_numbers", "number_check",
                                     "work_other_arrangers")})
        row["title_numbers"] = "; ".join(str(n) for n in sorted(numbers_of(title_parsed)))
        # point 5 (user rule 2026-11-14): a single-composer title that says "arr." / "transcription" is an arrangement
        if row["row_type"] == "single" and not row["override_decision"] and TITLE_ARRANGED.search(norm_title(row["canonical_title"])):
            is_arrangement = True
            flags.append("title_suggests_arrangement")
        if pick:
            work = works[pick]
            chain = matcher.ancestors(pick)
            row.update(mb_work_gid=work["gid"], mb_work_name=work["name"], mb_work_comment=work["comment"],
                       mb_work_composer_gid="; ".join(g for g, _ in work["composers"]),
                       mb_work_composer_name="; ".join(n for _, n in work["composers"]),
                       relation_used="composer" if "composer" in rels else "; ".join(sorted(rels)))
            if row["row_type"] == "arrangement":
                row["arranger_in_work_relations"] = arranger_level(pick, row["arranger_mb_gid"])
            if chain:
                row.update(mb_parent_work_gid=works[chain[0]]["gid"], mb_parent_work_name=works[chain[0]]["name"])
            top = chain[-1] if chain else pick
            row.update(mb_top_work_gid=works[top]["gid"], mb_top_work_name=works[top]["name"])
            row["granularity"] = "partial_movements" if row["partial_movements"] == "yes" else ("part" if chain else "whole")
            if rels and "composer" not in rels:
                is_arrangement = True  # point A: the person only arranged this work
            # user rule 2026-11-15: a use_work_gid override pointing at a work arranged by somebody other than composer_main
            if row["override_decision"] == "use_work_gid" and any(g != main_gid for g, _, _ in work["arrangers"]):
                is_arrangement = True
            # user rule 2026-11-16: the override itself says is_arrangement = yes
            if row["override_decision"] and row["_override_is_arrangement"] == "yes":
                is_arrangement = True
            if not rels and not row["override_decision"]:
                violations.append(row)
            numbered = matcher.view(pick, scope)["numbered_movement"]
            if not row["override_decision"]:
                source_genres = parse_title(row["canonical_title"]).genres
                if (numbered and chain and row["parsed_movement"] == "" and row["partial_movements"] == "no"
                        and source_genres & MULTI_MOVEMENT_GENRES):
                    flags.append("granularity_title_whole_matched_movement")
                if not is_arrangement and not plain_comment(work["comment"]) and ARRANGEMENT_COMMENT.search(work["comment"]):
                    flags.append("matched_work_comment_suggests_arrangement")
            # point 2 (user rule 2026-11-14): a number read in the title must be in the matched work's name
            work_parsed = parse_title(work["name"], scope)
            row["work_numbers"] = "; ".join(str(n) for n in sorted(numbers_of(work_parsed)))
            row["number_check"] = number_check(title_parsed, work_parsed)
            other_arrangers = [(n, rel) for g, n, rel in work["arrangers"] if g not in {main_gid, row["arranger_mb_gid"]}]
            row["work_other_arrangers"] = "; ".join(f"{n} ({rel})" for n, rel in other_arrangers)
            if not row["override_decision"]:
                if row["number_check"] == "mismatch":
                    flags.append("number_mismatch")
                # point 4 (user rule 2026-11-14): a non-arrangement row still matched to somebody else's arrangement
                if row["row_type"] != "arrangement" and other_arrangers:
                    flags.append("matched_work_has_other_arranger")
                # E.1 (user rule 2026-11-15): the catalogue number points at a work of another genre
                if genre_rule_on and row["genre_check"] == "mismatch":
                    flags.append("source_label_conflict")
        others = [w for w in row.pop("_ranked") if w != pick]
        if others:
            row.update(cand2_gid=works[others[0]]["gid"], cand2_name=works[others[0]]["name"])
        row["is_arrangement"] = "yes" if is_arrangement else "no"
        flags = list(dict.fromkeys(flags))
        if not pick and not flags and not row["override_decision"]:
            flags = ["no_candidate"]
        row["needs_review"] = "yes" if flags else "no"
        row["review_reason"] = "; ".join(flags)
        row["confidence"] = ("manual" if row["override_decision"] else "" if not pick else
                             "low" if row["match_method"] in {"fuzzy", "original_work_of_arrangement"} else "high")
        # ---- suggested decision for the review queue (a suggestion only, never applied)
        suggestion, why = "", ""
        if flags and pick:
            work = works[pick]
            if "matched_work_comment_suggests_arrangement" in flags and OTHER_INSTRUMENT.search(work["comment"]):
                suggestion, why = "reject", f"配到的作品备注是 \"{work['comment']}\"，不是钢琴独奏的原作"
            elif flags == ["original_work_of_arrangement"] and row["arranger_in_work_relations"] == "unknown" and row["match_basis"].startswith("exact_catalog"):
                surname = normalize(row["arranger"].split()[-1])
                named = [w for w in [pick] + others[:5] if surname in normalize(works[w]["comment"]).split()]
                if len(named) == 1:
                    suggestion = f"accept {works[named[0]]['gid']}"
                    why = (f"改编者 {row['arranger']} 在阶段 1 没有配到 MB 的人，所以无法按关系检查；但作品号相同的候选里，"
                           f"只有这一个的备注写着这位改编者（\"{works[named[0]]['comment']}\"）。注意它不是当前自动选的那一个，写进 overrides 时用 use_work_gid")
            elif flags == ["original_work_of_arrangement"] and row["match_basis"].startswith(("exact_catalog", "collection_map")) and plain_comment(work["comment"]) and row["arranger_in_work_relations"] == "no":
                suggestion, why = f"accept {work['gid']}", "按作品号找到了原作；作品号对得上的作品里，没有一个挂着这位改编者的关系。接受后这一行记为原作，is_arrangement 仍是 yes"
        elif flags == ["source_label_conflict"]:
            for w in others:
                if bases.get(w) == "by_catalog" and keys_enharmonic(row["_source_key"], matcher.view(w, scope)["parsed"].key):
                    suggestion, why = f"accept {works[w]['gid']}", "标题的调性和作品号对应的调性是等音关系（例如降 D 和升 C），是同一个调"
                    break
        suggestions[(row["canonical_composer"], row["canonical_title"])] = (suggestion, why)
        for number, w in enumerate(([pick] if pick else []) + others[:5], 1):
            candidate_rows.append({"canonical_composer": row["canonical_composer"], "canonical_title": row["canonical_title"],
                                   "n_rows": row["n_rows"], "match_method": row["match_method"], "candidate_no": number,
                                   "is_current_pick": "是" if w == pick else "", "candidate_basis": bases.get(w, ""),
                                   "mb_work_gid": works[w]["gid"],
                                   "mb_work_name": works[w]["name"], "mb_work_comment": works[w]["comment"],
                                   "mb_parent_work_name": works[works[w]["parent"]]["name"] if "parent" in works[w] else "",
                                   "recordings": works[w]["recordings"],
                                   "mb_work_composer_name": "; ".join(n for _, n in works[w]["composers"]),
                                   "score_1": row["score_1"], "score_2": row["score_2"]})

    write_csv(OUT_DIR / "work_map_maestro.csv", results, MAP_COLUMNS)
    candidate_columns = ["canonical_composer", "canonical_title", "n_rows", "match_method", "candidate_no", "is_current_pick",
                         "candidate_basis", "mb_work_gid", "mb_work_name", "mb_work_comment", "mb_parent_work_name", "recordings",
                         "mb_work_composer_name", "score_1", "score_2"]
    write_csv(OUT_DIR / "work_candidates_maestro.csv", candidate_rows, candidate_columns)
    review_keys = {(r["canonical_composer"], r["canonical_title"]): r for r in results if r["needs_review"] == "yes"}
    queue = []
    for c in candidate_rows:
        key = (c["canonical_composer"], c["canonical_title"])
        r = review_keys.get(key)
        if r:
            queue.append({**c, "review_reason": r["review_reason"], "composer_main": r["composer_main"], "arranger": r["arranger"],
                          "suggested_decision": suggestions[key][0], "suggestion_reason": suggestions[key][1],
                          "decision": "", "chosen_mb_work_gid": "", "note": ""})
    listed = {(q["canonical_composer"], q["canonical_title"]) for q in queue}
    for key, r in review_keys.items():
        if key not in listed:  # nothing to show, but the combo must not disappear from the queue
            queue.append({"canonical_composer": key[0], "canonical_title": key[1], "n_rows": r["n_rows"], "match_method": r["match_method"],
                          "candidate_no": 1, "review_reason": r["review_reason"], "composer_main": r["composer_main"],
                          "arranger": r["arranger"], "suggested_decision": "", "suggestion_reason": "",
                          "decision": "", "chosen_mb_work_gid": "", "note": ""})
    queue.sort(key=lambda q: (-int(q["n_rows"]), q["canonical_composer"], q["canonical_title"], int(q["candidate_no"])))
    write_csv(OUT_DIR / "work_review_queue_maestro.csv", queue,
              ["canonical_composer", "canonical_title", "n_rows", "composer_main", "arranger", "review_reason"] + candidate_columns[3:]
              + ["suggested_decision", "suggestion_reason", "decision", "chosen_mb_work_gid", "note"])

    # ---- alignment layer: every MAESTRO row
    joined = maestro.rename(columns={"year": "performance_year"}).merge(
        pd.DataFrame([{c: r[c] for c in MAP_COLUMNS if c != "n_rows"} for r in results]),
        on=["canonical_composer", "canonical_title"], how="left", validate="many_to_one")
    assert len(joined) == len(maestro) and joined["composer_main"].notna().all()
    write_csv(OUT_DIR / "maestro_aligned.csv", joined.to_dict("records"), list(joined.columns))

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
    sample_columns = ["canonical_composer", "canonical_title", "n_rows", "composer_main", "arranger", "match_method",
                      "mb_work_name", "mb_work_comment", "mb_parent_work_name", "mb_work_composer_name", "granularity",
                      "is_arrangement", "arranger_in_work_relations", "score_1", "mb_work_gid"]
    write_csv(OUT_DIR / "work_acceptance_sample_maestro.csv",
              [{**{c: r[c] for c in sample_columns}, "sample_no": i, "correct_yes_no": "", "note": ""} for i, r in enumerate(sample, 1)],
              ["sample_no"] + sample_columns + ["correct_yes_no", "note"])

    # ============================================================================ summary
    def rows_of(items: list[dict]) -> int:
        return sum(int(r["n_rows"]) for r in items)

    def is_accepted(r) -> bool:
        return bool(r["mb_work_gid"]) and r["needs_review"] == "no"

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
        "original_work_of_arrangement": "改编行配到的作品上没有这位改编者，算作原作（已配上，待你确认）",
        "source_label_conflict": "标题自相矛盾：作品号和调性对不上（没有配，两种候选都列出），或作品号配到的作品和标题的体裁对不上（已配上，2026-11-15 起），由你判断",
        "granularity_title_movement_matched_whole": "标题是单个乐章，却只配到整首（已配上，待确认）",
        "granularity_title_whole_matched_movement": "标题像整首，却配到了某个乐章（已配上，待确认）",
        "matched_work_comment_suggests_arrangement": "这一行不是改编，但配到的作品备注显示是改编版（已配上，待确认）",
        "only_other_arrangement_found": "改编行退回原作时，只找到别人的改编版，没有可退回的原作（没有配）",
        "number_mismatch": "标题里的编号和所配作品名里的编号对不上（已配上，待确认）",
        "dedup_among_different_pieces": "作品号一致的候选不是同一首（编号或调性不同），却选了其中一首（已配上，待确认）",
        "matched_work_has_other_arranger": "非改编行配到的作品上挂着别人的 arranger 或 instrument arranger 关系（已配上，待确认）",
        "title_suggests_arrangement": "单个作曲家的行，标题里写着 arr. / arranged / arrangement / transcription / transcribed（已配上，待确认）",
    }
    methods = Counter(r["match_method"] for r in results)

    # ---- fuzzy statistics
    fuzzy_tried = [r for r in results if r["score_1"] is not None]

    def passes(r) -> bool:
        return r["score_1"] >= FUZZY_MIN and r["score_1"] - (r["score_2"] or 0) >= FUZZY_GAP

    bins = Counter()
    for r in fuzzy_tried:
        s = r["score_1"]
        bins["100" if s >= 99.95 else "95-99.9" if s >= 95 else "90-94.9" if s >= 90 else "85.5（恰好）" if abs(s - 85.5) < 0.05
             else "85-89.9" if s >= 85 else "80-84.9" if s >= 80 else "70-79.9" if s >= 70 else "<70"] += 1
    passed = sorted((r for r in fuzzy_tried if passes(r)), key=lambda r: (r["score_1"], r["score_1"] - (r["score_2"] or 0)))[:10]
    failed_rows = sorted((r for r in fuzzy_tried if not passes(r)), key=lambda r: -r["score_1"])[:10]
    at_855 = [r for r in fuzzy_tried if not passes(r) and abs(r["score_1"] - 85.5) < 0.05]
    from_wratio = [r for r in at_855 if r["score_wratio"] > r["score_token_sort"]]
    partial_full = [r for r in from_wratio if fuzz.partial_token_set_ratio(r["_source_stripped"], r["fuzzy_best_text"]) >= 99.9]
    token_sort_855 = sorted(r["score_token_sort"] for r in at_855)
    unmatched = [r for r in results if not r["mb_work_gid"]]
    orch = pool["orchestrator_only"]
    orch_affected = [r for r in unmatched if orch.get(r["composer_mb_gid"], 0) > 0]
    arrangement_rows = [r for r in results if r["row_type"] == "arrangement"]
    # only auto-accepted rows (2026-11-16: manual decisions are not "auto-accepted"; is_accepted() also counts override rows)
    accepted_ids = {id(r) for r in accepted}
    accepted_arr_bad = [r for r in arrangement_rows if id(r) in accepted_ids and r["arranger_in_work_relations"] not in ARRANGER_PRESENT]
    same_catalog_changed = [r for r in results if r["match_basis"] == "fuzzy_same_catalog_dedup"]
    by_rule = Counter(r["collection_rule"] for r in results if r["match_method"] == "collection_map")
    conflicts = [r for r in results if "source_label_conflict" in r["review_reason"]]
    cand_by_key = defaultdict(list)
    for c in candidate_rows:
        cand_by_key[(c["canonical_composer"], c["canonical_title"])].append(c)
    still_open_titles = [norm_title(r["canonical_title"]) for r in review if not r["mb_work_gid"]]
    with_suggestion = Counter(s[0].split(" ")[0] for k, s in suggestions.items() if s[0] and k in review_keys)

    # ---- before / after (previous run = archive/stage2_r5, the fifth run)
    old = read_csv(PREVIOUS_MAP)  # its existence is checked at the start of main() (user rule 2026-11-15)
    compare_lines, changed, lost_accept, gid_changed = [], [], [], []
    old_index = {}
    if old is not None:
        old_index = {(r.canonical_composer, r.canonical_title): r for r in old.itertuples()}
        old_accept = [r for r in old.itertuples() if r.mb_work_gid and r.needs_review == "no"]
        old_methods = Counter(old["match_method"])
        table = [["自动接受的组合", len(old_accept), len(accepted)],
                 ["自动接受的行数", sum(int(r.n_rows) for r in old_accept), rows_of(accepted)],
                 ["需要人工核对的组合", int((old["needs_review"] == "yes").sum()), len(review)],
                 ["需要人工核对的行数", int(old.loc[old["needs_review"] == "yes", "n_rows"].astype(int).sum()), rows_of(review)]]
        for m in sorted(set(old_methods) | set(methods)):
            table.append([f"match_method = {m}", old_methods.get(m, 0), methods.get(m, 0)])
        compare_lines = md_table(["项目", "第五轮（archive/stage2_r5）", "这一轮"], table)
        for r in results:
            o = old_index[(r["canonical_composer"], r["canonical_title"])]
            was = bool(o.mb_work_gid) and o.needs_review == "no"
            if (o.match_method, o.mb_work_gid, o.needs_review, o.review_reason) != (r["match_method"], r["mb_work_gid"], r["needs_review"], r["review_reason"]):
                changed.append((r, o))
            if was and not is_accepted(r):
                lost_accept.append((r, o))
            if was and is_accepted(r) and o.mb_work_gid != r["mb_work_gid"]:
                gid_changed.append((r, o))

    def old_state(r) -> tuple[str, str]:
        o = old_index.get((r["canonical_composer"], r["canonical_title"]))
        if o is None:
            return "", ""
        return o.match_method, ("是" if o.mb_work_gid and o.needs_review == "no" else "否")

    def work_label(work_id: int | None) -> str:
        if not work_id:
            return "（不配）"
        work = works[work_id]
        return work["name"] + (f"（备注：{work['comment']}）" if work["comment"] else "")

    def arrangers_label(work_id: int | None, skip_gid: str = "") -> str:
        if not work_id:
            return ""
        return "；".join(f"{name}（{rel}）" for gid, name, rel in works[work_id]["arrangers"] if gid != skip_gid) or "（没有）"

    # ---- checks that must be 0
    original_with_other_arrangement = [r for r in results if r["match_method"] == "original_work_of_arrangement"
                                       and r["mb_work_gid"] and works[by_gid[r["mb_work_gid"]]]["arrangers"]]
    accepted_other_arranger = [r for r in accepted if r["row_type"] != "arrangement"
                               and any(g != r["composer_mb_gid"] for g, _, _ in works[by_gid[r["mb_work_gid"]]]["arrangers"])]
    accepted_mismatch = [r for r in accepted if r["number_check"] == "mismatch"]
    # ---- every auto-accepted collection_map / key_genre / fuzzy combo (kept from round 3)
    listed_methods = ("collection_map", "key_genre", "fuzzy")
    listed_all = sorted((r for r in accepted if r["match_method"] in listed_methods),
                        key=lambda r: (listed_methods.index(r["match_method"]), r["composer_main"], r["canonical_title"]))

    # ---- point 7: script versions
    script_info = [[path.name, datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                    hashlib.sha256(path.read_bytes()).hexdigest()[:8]] for path in SCRIPTS]

    # ---- rules of earlier rounds, kept as counts (number check, dedup, demotion; 2026-11-14)
    matched = [r for r in results if r["mb_work_gid"]]
    check_counts = Counter(r["number_check"] for r in matched)
    unread_numbers = [r for r in results if NUMBER_MARK.search(norm_title(r["canonical_title"])) and not r["parsed_number"] and not r["parsed_listed"]]
    dedup_flagged = [r for r in results if "dedup_among_different_pieces" in r["review_reason"]]
    dedup_kept_collection = [r for r in results if debug[(r["canonical_composer"], r["canonical_title"])]["different"]
                             and r["mb_work_gid"] and "dedup_among_different_pieces" not in r["review_reason"]]
    other_arranger_flagged = [r for r in results if "matched_work_has_other_arranger" in r["review_reason"]]
    title_arranged = [r for r in results if "title_suggests_arrangement" in r["review_reason"]]
    title_edition = [r for r in results if r["row_type"] == "single" and TITLE_EDITION.search(norm_title(r["canonical_title"]))]

    # ---- round 5 (2026-11-15)
    genre_counts = Counter(r["genre_check"] for r in results if r["genre_check"])
    accepted_genre_mismatch = [r for r in accepted if r["genre_check"] == "mismatch"]

    def genres_of(r: dict[str, Any], i: int) -> str:
        return "、".join(sorted(genre_info.get((r["canonical_composer"], r["canonical_title"]), (set(), set()))[i])) or "（没有）"

    def old_work(r: dict[str, Any]) -> tuple[str, str]:
        o = old_index.get((r["canonical_composer"], r["canonical_title"]))
        return (o.mb_work_name, o.granularity) if o is not None else ("", "")

    listing_rows = [r for r in results if ROMAN_LISTING.search(norm_title(r["canonical_title"])) or ORDINAL_LISTING.search(norm_title(r["canonical_title"]))]
    listing_changed = [r for r in listing_rows if old_work(r) != (r["mb_work_name"], r["granularity"])]
    from_titles = [r for r in results if FROM_TITLE.search(norm_title(r["canonical_title"]))]
    from_whole = [r for r in from_titles if r["mb_work_gid"] and works[by_gid[r["mb_work_gid"]]]["has_children"]]
    applied_overrides = [o for o in overrides if o.get("status") == "applied"]

    def override_state(o: dict[str, str]) -> list[str]:
        hits = override_index.get(override_key(o["canonical_composer"], o["canonical_title"]), [])
        r = hits[0] if hits else None
        if o.get("status") != "applied" or r is None:
            return ["", "", "", ""]
        return [r["is_arrangement"], r["relation_used"] or "（没有关系）", r["arranger_in_work_relations"] or "（不是改编行）",
                r["work_other_arrangers"] or "（没有）"]

    # ---- round 6 (2026-11-16): overrides import, composition years, remaining review list
    multi_combo_overrides = [o for o in overrides if int(o["n_combos"]) > 1]
    not_applied = [o for o in overrides if o["status"] != "applied"]
    arrangement_required = [(o, t) for o in overrides if o["status"] == "applied" and o["is_arrangement"] == "yes"
                            for t in override_index.get(override_key(o["canonical_composer"], o["canonical_title"]), [])]
    arrangement_required_bad = [(o, t) for o, t in arrangement_required if t["is_arrangement"] != "yes"]
    no_relation_overrides = [r for r in results if r["override_decision"] == "use_work_gid" and not r["relation_used"]]
    import_rows = read_csv(OVERRIDE_IMPORT_LOG).to_dict("records") if OVERRIDE_IMPORT_LOG.exists() else None
    import_lookups = [e for e in (import_rows or []) if e["lookup_instruction"]]
    import_not_written = [e for e in (import_rows or []) if e["written"] != "yes"]
    import_not_in_map = [e for e in (import_rows or []) if "在 work_map 里找到" in e["reason"]]

    matched_ids = sorted({by_gid[r["mb_work_gid"]] for r in results if r["mb_work_gid"]})
    year_ids = fetch_composer_years(sorted(set(matched_ids) | {a for w in matched_ids for a in matcher.ancestors(w)}), pool["link_ids"]["composer"])

    def year_state(r: dict[str, Any]) -> str:
        w = by_gid[r["mb_work_gid"]]
        if w in year_ids:
            return "work"
        return "parent" if any(a in year_ids for a in matcher.ancestors(w)) else "none"

    year_rows = []
    matched_rows = [r for r in results if r["mb_work_gid"]]
    for m in sorted({r["match_method"] for r in matched_rows}, key=lambda m: -sum(1 for r in matched_rows if r["match_method"] == m)):
        group = [r for r in matched_rows if r["match_method"] == m]
        cells = []
        for state in ("work", "parent", "none"):
            sub = [r for r in group if year_state(r) == state]
            cells += [len(sub), rows_of(sub)]
        year_rows.append([m, len(group), rows_of(group), *cells])
    totals = [sum(row[i] for row in year_rows) for i in range(1, 9)]
    year_rows.append(["合计", *totals])

    def why_still_in_review(r: dict[str, Any]) -> str:
        meaning = "；".join(reason_text.get(x, x) for x in r["review_reason"].split("; ") if x)
        if r["genre_check"] == "mismatch" and "source_label_conflict" in r["review_reason"]:
            meaning += f"。这一个是体裁检查拦下的：标题读到 {genres_of(r, 0)}，所配作品名和上级名里读到 {genres_of(r, 1)}"
        o = old_index.get((r["canonical_composer"], r["canonical_title"]))
        before = "第五轮也在核对" if o is not None and o.needs_review == "yes" else "第五轮不在核对，这一轮新进来"
        return f"{meaning}（{before}；work_overrides 里没有这个组合的决定）"

    rach = [o for o in overrides if "Rachmaninoff's transcription" in o["note"]]
    rach_gids = sorted({o["mb_work_gid"] for o in rach})
    rach_lines = ([f"- Mendelssohn / Rachmaninoff 的 {len(rach)} 条用的作品："
                   + "；".join(f"{g}（{works[by_gid[g]]['name'] if g in by_gid else 'MB 里没有'}）" for g in rach_gids)
                   + "。这个 gid 是 2026-11-15 写入 overrides 之前用只读查询找的：在整个 MB 里找名字以 \"Scherzo in G minor, TN iii/7\" 开头的作品，"
                   "恰好 1 个，并确认它挂在 Rachmaninoff 名下。它在 MB 里的关系："
                   + "；".join(f"{works[by_gid[g]]['name'][:40]}…：composer " + ("、".join(n for _, n in works[by_gid[g]]["composers"]) or "（没有）")
                               + "；" + ("、".join(f"{rel} {n}" for _, n, rel in works[by_gid[g]]["arrangers"]) or "没有改编关系")
                               for g in rach_gids if g in by_gid) + "。", ""] if rach else [])

    lines = [
        "# 阶段 2（MAESTRO 作品层对齐）摘要：第六次运行（2026-11-16，MAESTRO 作品层收尾）",
        "",
        "这次运行用的脚本：",
        "",
        *md_table(["脚本", "修改时间", "SHA-256 前 8 位"], script_info),
        "",
        f"单元测试：解析函数 {len(tests) - len(failed)}/{len(tests)} 条通过，合集规则自检 {len(rule_tests) - len(rule_failed)}/{len(rule_tests)} 条通过，"
        f"override 键 {len(key_tests) - len(key_failed)}/{len(key_tests)} 条通过。",
        "",
        f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage2_work_alignment.py 自动生成。数据库连接是只读的。第四次运行的自动接受结果已经人工验收（见第 7 节）；这一轮的结果没有另外验收。",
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
        "### 这次修改前后（和第五轮比）",
        "",
        *compare_lines,
        "",
        f"和第五轮相比，match_method、所配作品、是否核对或核对原因有变化的组合：{len(changed)} 个，全部列出。",
        "",
        *(md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "第五轮", "这一轮", "第五轮配到的作品", "这一轮配到的作品"],
                   [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"],
                     f"{o.match_method}，核对={o.needs_review}" + (f"（{o.review_reason}）" if o.review_reason else ""),
                     f"{r['match_method']}，核对={r['needs_review']}" + (f"（{r['review_reason']}）" if r["review_reason"] else ""),
                     o.mb_work_name, r["mb_work_name"]] for r, o in changed]) if changed else ["没有。"]),
        "",
        f"- 第五轮自动接受、这一轮不再自动接受的：{len(lost_accept)} 个"
        + ("（" + "；".join(r["canonical_title"] for r, _ in lost_accept) + "）。" if lost_accept else "。"),
        f"- 第五轮自动接受、这一轮所配作品变了的：{len(gid_changed)} 个"
        + ("（" + "；".join(r["canonical_title"] for r, _ in gid_changed) + "）。" if gid_changed else "。"),
        "",
        "### review_reason 的分布",
        "",
        "一个组合可以有多个原因，所以合计可能大于 needs_review 的组合数。",
        "",
        *md_table(["review_reason", "含义", "组合数", "行数"],
                  [[k, reason_text.get(k, ""), v, reason_rows[k]] for k, v in reason_counter.most_common()]),
        "",
        f"人工核对的文件：out/stage2_work/work_review_queue_maestro.csv，按行数从多到少排，每个候选一行。新增 suggested_decision 列："
        f"我有把握的给了建议（accept {with_suggestion.get('accept', 0)} 个，reject {with_suggestion.get('reject', 0)} 个），其余留空。"
        "建议只是建议，没有自动应用。决定请写进 overrides/work_overrides.csv。",
        "",
        "## 1. 这次修改的逐项结果",
        "",
        "### 1.1 体裁检查（C，规则已启用）",
        "",
        "规则：只检查 match_method 是 exact_catalog 或 exact_catalog_dedup 的组合。标题里读到体裁词时，所配作品的名字或它上级作品的名字里"
        "至少要有一个相同的体裁；不一致的不自动接受，review_reason = source_label_conflict。列 genre_check：agree、mismatch、no_title_genre；"
        "不在检查范围内的组合留空。2026-11-16 起（你的决定）：体裁词按\"包含\"来比，不要求是独立的词（Konzertetüden 里有 etude，Fantasiestücke 里有 fantasie），"
        "并补上 vals（waltz）、konzert（concerto）；规则打开，不设命中数量的上限。"
        "这两处只用于体裁检查；key_genre 那一步找候选用的整词词表没有改（有单元测试确认）。",
        "",
        ("**规则已启用。**" if genre_rule_on else "**开关 GENRE_CHECK_ENABLED 是关的**，下面只列清单，结果没有因此改变。")
        + f"这一轮检查范围内命中 {len(genre_hits)} 个；另有 {len(genre_hits_overridden)} 个组合的自动结果会命中，但已由 overrides 决定（列在表后）。",
        "",
        *md_table(["检查范围内的组合", "组合数"],
                  [["标题没有体裁词，不检查（no_title_genre）", genre_counts.get("no_title_genre", 0)],
                   ["一致（agree）", genre_counts.get("agree", 0)],
                   ["不一致（mismatch）", genre_counts.get("mismatch", 0)]]),
        "",
        f"不一致的全部组合（{len(genre_hits)} 个）：",
        "",
        *(md_table(["composer_main", "MAESTRO 标题", "行数", "标题的体裁", "所配作品", "上级作品", "作品名和上级名里的体裁", "match_method",
                    "第五轮自动接受", "这一轮核对"],
                   [[r["composer_main"], r["canonical_title"], r["n_rows"], genres_of(r, 0), r["mb_work_name"], r["mb_parent_work_name"] or "（没有）",
                     genres_of(r, 1), r["match_method"], old_state(r)[1], r["needs_review"]] for r in genre_hits]) if genre_hits else ["没有。"]),
        "",
        (f"自动结果命中、但已由 overrides 决定的组合（{len(genre_hits_overridden)} 个）："
         + "；".join(f"{r['composer_main']}《{r['canonical_title']}》（{r['n_rows']} 行）的自动结果是 {name}" for r, name in genre_hits_overridden) + "。"
         if genre_hits_overridden else "自动结果命中、但已由 overrides 决定的组合：没有。"),
        "",
        f"- 自动检查：自动接受的组合里体裁不一致的：**{len(accepted_genre_mismatch)}** 个"
        + ("（规则启用，必须是 0）。" if genre_rule_on else "（规则关闭，只统计）。"),
        "",
        "### 1.2 人工决定（D，overrides/work_overrides.csv）",
        "",
        f"读到 {len(overrides)} 条，应用 {len(overrides) - len(not_applied)} 条，没应用 {len(not_applied)} 条（每条的结果在 out/stage2_work/work_overrides_log.csv，"
        "列 n_combos 是这条决定作用到了几个组合）。决定：" + "，".join(f"{d} {n} 条" for d, n in Counter(o["decision"] for o in overrides).most_common()) + "。",
        "2026-11-16 起：匹配 override 时两边都去掉首尾空格（并统一成 NFC）再比，对上几个组合就作用于几个；可选列 is_arrangement 写着 yes 的，结果记 yes。",
        "",
        "没应用的：" + ("；".join(f"第 {o['row_no']} 行 {o['canonical_composer']}《{o['canonical_title']}》：{o['reason']}" for o in not_applied) + "。"
                     if not_applied else "没有。"),
        "",
        f"作用到不止一个组合的（{len(multi_combo_overrides)} 条）："
        + ("；".join(f"第 {o['row_no']} 行《{o['canonical_title']}》作用到 {o['n_combos']} 个组合" for o in multi_combo_overrides) + "。"
           if multi_combo_overrides else "没有。"),
        "",
        f"- 自动检查：override 写着 is_arrangement = yes 的组合 {len(arrangement_required)} 个，结果不是 yes 的：**{len(arrangement_required_bad)}** 个（必须是 0）。",
        "",
        f"composer_main 和所配作品没有 composer、arranger、instrument arranger 关系的人工决定（{len(no_relation_overrides)} 个，照你的决定仍然写入并应用，单独列出）：",
        "",
        *(md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "所配作品", "作品的 composer", "作品上的改编关系", "is_arrangement", "note"],
                   [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"], r["mb_work_name"], r["mb_work_composer_name"] or "（没有）",
                     "；".join(f"{n}（{rel}）" for _, n, rel in works[by_gid[r["mb_work_gid"]]]["arrangers"]) or "（没有）",
                     r["is_arrangement"], r["override_note"]] for r in no_relation_overrides]) if no_relation_overrides else ["没有。"]),
        "",
        *(["导入记录 out/stage2_work/override_import_maestro.csv 不存在，下面两项没有生成。"] if import_rows is None else [
            f"2026-11-16 从 work_overrides_proposed_maestro.csv（已移到 archive/stage2_r5/）导入 {len(import_rows)} 行，写入 "
            f"{len(import_rows) - len(import_not_written)} 行，没写入 {len(import_not_written)} 行；组合在 work_map 里找不到的 {len(import_not_in_map)} 行"
            + ("：" + "；".join(f"{e['canonical_composer']}《{e['canonical_title']}》" for e in import_not_in_map) if import_not_in_map else "") + "。",
            "",
            f"没有 gid、按 lookup_instruction 在 MB 里查找的 {len(import_lookups)} 行（\"查找条件\"是 Claude 照指示写成的条件；"
            "找到多个的按那一行的备用做法或你 2026-11-16 的指定处理）：",
            "",
            *md_table(["proposed 行号", "canonical_composer", "canonical_title", "查找条件", "找到几个", "找到的作品（gid、名字、备注）",
                       "备用做法或你的指定", "写入的 gid", "写入的作品", "is_arrangement"],
                      [[e["proposed_row"], e["canonical_composer"], e["canonical_title"], e["lookup_rule"], e["lookup_found_n"],
                        e["lookup_found"].replace(" || ", "；"), e["fallback_used"] or "（不需要）", e["written_gid"], e["written_work_name"],
                        e["is_arrangement"] or "（空）"] for e in import_lookups]),
        ]),
        "",
        "### 1.3 所配作品有没有创作年份（E，只统计）",
        "",
        "看所配作品在 MB 的 composer 关系上有没有起止日期的年份（link 表的 begin_date_year 或 end_date_year）。作品自己没有、但上级作品有的另外计数。"
        "范围是这一轮配到作品的全部组合（自动接受、人工决定、配到了但还在核对的都算）。只统计，不改结果。",
        "",
        *md_table(["match_method", "组合数", "行数", "作品自己有年份：组合", "行", "只有上级作品有：组合", "行", "都没有：组合", "行"], year_rows),
        "",
        "### 1.4 还留在\"需要人工核对\"里的组合（F）",
        "",
        f"共 {len(review)} 个组合（{rows_of(review)} 行），全部列出。",
        "",
        *(md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "match_method", "配到的作品", "review_reason", "为什么还在"],
                   [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"], r["match_method"], r["mb_work_name"] or "（没有配）",
                     r["review_reason"], why_still_in_review(r)] for r in sorted(review, key=lambda r: (-int(r["n_rows"]), r["composer_main"], r["canonical_title"]))])
          if review else ["没有。"]),
        "",
        "### 1.5 全部列出：自动接受的 collection_map、key_genre、fuzzy",
        "",
        f"一共 {len(listed_all)} 个组合：" + "，".join(f"{m} {sum(1 for r in listed_all if r['match_method'] == m)} 个" for m in listed_methods)
        + "。\"规则或依据\"一列：collection_map 写 collection_rule，其余写 match_basis（fuzzy_same_catalog_dedup 是同目录号规则，空白表示没有特别依据）。",
        "",
        *md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "match_method", "配到的作品", "作品备注", "上级作品", "规则或依据",
                   "第一名", "第二名", "第五轮 match_method", "第五轮自动接受"],
                  [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"], r["match_method"], r["mb_work_name"], r["mb_work_comment"],
                    r["mb_parent_work_name"], r["collection_rule"] if r["match_method"] == "collection_map" else r["match_basis"],
                    "" if r["score_1"] is None else r["score_1"], "" if r["score_2"] is None else r["score_2"], *old_state(r)] for r in listed_all]),
        "",
        "### 1.6 合集对照表的现状",
        "",
        *md_table(["规则", "换成", "用上的组合", "配上（collection_map）", "其中自动接受"],
                  [[n_, to, sum(1 for r in results if r["collection_rule"] == n_),
                    sum(1 for r in results if r["collection_rule"] == n_ and r["match_method"] == "collection_map"),
                    sum(1 for r in accepted if r["collection_rule"] == n_ and r["match_method"] == "collection_map")]
                   for n_, _, to in COLLECTION_RULES]),
        "",
        "### 1.7 全部改编行的现状",
        "",
        *md_table(["composer_main", "arranger", "标题", "配到的作品", "备注", "改编者在关系里", "match_method", "核对", "原因"],
                  [[r["composer_main"], r["arranger"], r["canonical_title"], r["mb_work_name"], r["mb_work_comment"],
                    r["arranger_in_work_relations"], r["match_method"], r["needs_review"], r["review_reason"]] for r in arrangement_rows]),
        "",
        f"- 自动检查：自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**{len(accepted_arr_bad)}** 个（必须是 0）。",
        f"- 自动检查：original_work_of_arrangement 的作品上挂着别人改编关系的：**{len(original_with_other_arrangement)}** 个（必须是 0）。",
        "",
        "### 1.8 标题自相矛盾（source_label_conflict）的现状",
        "",
        "两种情况：作品号和调性对不上（没有配，按作品号和按调性找到的候选都列出）；作品号配到的作品和标题的体裁对不上（见 1.1，已配上，等你确认）。",
        "",
        *md_table(["composer_main", "MAESTRO 标题", "行数", "类型", "已配上的作品", "按作品号找到的", "按调性找到的", "我的建议"],
                  [[r["composer_main"], r["canonical_title"], r["n_rows"],
                    "体裁对不上" if r["genre_check"] == "mismatch" and r["mb_work_gid"] else "作品号和调性对不上",
                    r["mb_work_name"] or "（没有配）",
                    "；".join(c["mb_work_name"] for c in cand_by_key[(r["canonical_composer"], r["canonical_title"])] if c["candidate_basis"] == "by_catalog")[:160] or "（没有）",
                    "；".join(c["mb_work_name"] for c in cand_by_key[(r["canonical_composer"], r["canonical_title"])] if c["candidate_basis"] == "by_key")[:160] or "（没有）",
                    suggestions[(r["canonical_composer"], r["canonical_title"])][1] or "（留空）"] for r in conflicts]),
        "",
        "### 1.9 前几轮规则的现状（只计数）",
        "",
        *md_table(["项目", "组合数"], [
            ["编号检查：配到作品、标题没有编号", check_counts.get("no_title_number", 0)],
            ["编号检查：一致", check_counts.get("agree", 0)],
            ["编号检查：作品名里没有编号（不算矛盾）", check_counts.get("work_has_no_number", 0)],
            ["编号检查：不一致（number_mismatch）", check_counts.get("mismatch", 0)],
            ["标题里有 No / Nos / Nr / # 加数字，但解析函数没读出编号", len(unread_numbers)],
            ["去重：候选不是同一首、选了其中一首（dedup_among_different_pieces）", len(dedup_flagged)],
            ["去重：候选不是同一首、选的是整套合集而保留", len(dedup_kept_collection)],
            ["别人的改编版排到后面：结果因此改变", len(demotion_effect)],
            ["非改编行最后仍配到别人的改编版（matched_work_has_other_arranger）", len(other_arranger_flagged)],
        ]),
        "",
        "## 2. 单元测试和运行前检查",
        "",
        f"- 解析函数单元测试：{len(tests) - len(failed)}/{len(tests)} 通过（stage2_title_parser.py，测试不过脚本会停）。",
        f"- 合集规则自检：{len(rule_tests) - len(rule_failed)}/{len(rule_tests)} 通过（stage2_work_alignment.py 的 collection_rule_tests，不过脚本会停）。",
        f"- link_type 按（名字, 两端类型）查到并断言唯一：{pool['link_ids']}。",
        f"- 候选池：{len(person_gids)} 个人（作曲家和改编者），载入 {len(works):,} 个作品（含上级作品）。",
        f"- work_overrides：读到 {len(overrides)} 条，应用 {sum(o['status'] == 'applied' for o in overrides)} 条。",
        "",
        "## 3. 匹配方式的分布",
        "",
        *md_table(["match_method", "组合数", "行数", "其中自动接受的组合"],
                  [[m, k, rows_of([r for r in results if r["match_method"] == m]),
                    sum(1 for r in accepted if r["match_method"] == m)] for m, k in methods.most_common()]),
        "",
        "- exact_catalog：作品号（以及编号、调性）一致，只有一个候选。",
        "- exact_catalog_dedup：作品号一致的候选有多个，按\"目录号归属、粒度、comment、是否挂在 parts 结构里、录音数\"选出一个。",
        "- collection_map：用 1.6 的对照表把合集名换成作品号后配上。",
        "- key_genre：标题没有作品号，体裁和调性（以及编号）一致，且只有一个候选。",
        f"- fuzzy：模糊兜底，第一名 >= {FUZZY_MIN} 且比第二名高出 >= {FUZZY_GAP}。",
        "- original_work_of_arrangement：改编行配到的作品上没有改编者，算作原作，全部进人工核对；挂着别人改编关系的作品不能当原作。",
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
        "## 4. 模糊兜底的分数",
        "",
        f"走到模糊兜底这一步的组合有 {len(fuzzy_tried)} 个。打分取 token_sort_ratio 和 WRatio 中较高的一个，打分前去掉了作品号。",
        "\"第二名\"指另一个不同的作品：和第一名同名的重复条目、它的上级或下级、带外人目录号而被排到后面的候选，都不算第二名。",
        "",
        *md_table(["第一名分数", "组合数"], [[b, bins.get(b, 0)] for b in ("100", "95-99.9", "90-94.9", "85-89.9", "85.5（恰好）", "80-84.9", "70-79.9", "<70")]),
        "",
        "刚好过线的 10 个（按分数从低到高）。最后两列是最终结果：过了分数线的改编行如果配到的是原作，仍然进人工核对。",
        "",
        *md_table(["composer_main", "arranger", "MAESTRO 标题", "配到的 MB 作品", "第一名", "第二名", "最终 match_method", "需要核对"],
                  [[r["composer_main"], r["arranger"], r["canonical_title"], r["mb_work_name"] or r["cand2_name"], r["score_1"], r["score_2"],
                    r["match_method"], r["needs_review"]] for r in passed]),
        "",
        "没过线里分数最高的 10 个：",
        "",
        *md_table(["composer_main", "MAESTRO 标题", "第一名候选", "第一名", "第二名", "原因"],
                  [[r["composer_main"], r["canonical_title"], r["cand2_name"], r["score_1"], r["score_2"], r["review_reason"]] for r in failed_rows]),
        "",
        "## 5. 自动检查",
        "",
        f"- composer_main 不在所配作品的 composer、arranger、instrument arranger 关系里的组合：**{len(violations)}** 个（必须是 0）。",
        f"- 自动接受的改编行里，改编者不在所配作品（或上级）关系里的：**{len(accepted_arr_bad)}** 个（必须是 0）。",
        f"- 标成 original_work_of_arrangement 的作品上挂着别人改编关系的：**{len(original_with_other_arrangement)}** 个（必须是 0）。",
        f"- 自动接受的组合里，标题编号和作品名编号不一致的：**{len(accepted_mismatch)}** 个（必须是 0）。",
        f"- 自动接受的非改编行里，所配作品挂着别人改编关系的：**{len(accepted_other_arranger)}** 个（必须是 0）。",
        f"- 自动接受的 exact_catalog / exact_catalog_dedup 组合里，体裁不一致的：**{len(accepted_genre_mismatch)}** 个"
        + ("（必须是 0）。" if genre_rule_on else "（体裁检查规则关闭，只统计）。"),
        f"- 每个组合只有一行结果，共 {len(results)} 行；配到的作品数是 0 或 1 个。",
        f"- 连回 MAESTRO：maestro_aligned.csv 有 {len(joined):,} 行，原表 {len(maestro):,} 行；year 列已改名为 performance_year。",
        f"- 配到的作品里有上级的 {sum(1 for r in results if r['mb_parent_work_gid'])} 个，上级都取自 parts 关系的 entity0。",
        "",
        "## 6. orchestrator 没进候选池的影响（只统计）",
        "",
        f"这些人里有 orchestrator 关系、且不在候选池里的作品：{sum(orch.values())} 个，涉及 {len(orch)} 个人。"
        f"没有配到作品的 {len(unmatched)} 个组合里，作曲家名下有这种作品的有 {len(orch_affected)} 个。这只是上限。",
        "",
        "## 7. 验收抽样",
        "",
        "- 已经人工验收的是第四次运行的样本：validation/maestro_work_acceptance_run4.csv（你亲手填写，脚本只读，永远不覆盖）。"
        "准确率报告在 out/stage2_work/acceptance_report_maestro.md（由 stage2_acceptance_report.py 生成，用的是第四次运行的结果）。",
        f"- 这一轮按同样的方法（随机种子 {SEED}，按 match_method 分层，模糊匹配至少 15 个或全部）从 {len(accepted)} 个自动接受的组合里新抽了 "
        f"{len(sample)} 个，写在 out/stage2_work/work_acceptance_sample_maestro.csv。**这一份不需要填。**",
        "",
        *md_table(["match_method", "自动接受的组合", "抽中"], [[m, len(by_method[m]), sum(1 for r in sample if r["match_method"] == m)] for m in sorted(by_method)]),
        "",
        "## 8. 没有配到作品的组合（按行数降序，前 40）",
        "",
        *md_table(["composer_main", "arranger", "MAESTRO 标题", "行数", "原因", "最接近的候选", "分数"],
                  [[r["composer_main"], r["arranger"], r["canonical_title"], r["n_rows"], r["review_reason"], r["cand2_name"], r["score_1"] if r["score_1"] is not None else ""]
                   for r in sorted(unmatched, key=lambda r: -int(r["n_rows"]))[:40]]),
        "",
        "## 9. 输出文件",
        "",
        "- out/stage2_work/work_map_maestro.csv：每个组合一行，主结果。",
        "- out/stage2_work/maestro_aligned.csv：MAESTRO 全部行，原列加作曲家层和作品层的列。",
        "- out/stage2_work/work_candidates_maestro.csv：每个组合最多 6 个候选；candidate_basis 列标明 by_catalog 或 by_key。",
        "- out/stage2_work/work_review_queue_maestro.csv：需要人工核对的组合，含 suggested_decision 和 suggestion_reason。",
        "- out/stage2_work/work_acceptance_sample_maestro.csv：验收抽样。",
        "- out/stage2_work/work_overrides_log.csv：作品层 overrides 的处理结果。",
        "- out/stage2_work/acceptance_report_maestro.md：第四次运行的验收报告，由 stage2_acceptance_report.py 生成（本脚本不写这个文件）。",
        "- out/stage2_work/override_import_maestro.csv：2026-11-16 导入你的核对决定时的逐行记录（Claude 的导入步骤写的，本脚本只读）。",
        "- 第五轮的结果备份在 archive/stage2_r5/（还有你的 work_overrides_proposed_maestro.csv），第四轮在 archive/stage2_r4/，"
        "第三轮在 archive/stage2_r3/，第二轮在 archive/stage2_r2/，第一轮在 archive/stage2_r1/。",
        "",
    ]
    (OUT_DIR / "stage2_maestro_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"combos {len(results)} | accepted {len(accepted)} | review {len(review)} | violations {len(violations)} | accepted arrangement without arranger {len(accepted_arr_bad)}")
    print("methods:", dict(methods))
    print("reasons:", dict(reason_counter))
    print("changed vs round 5", len(changed), "| overrides", f"{len(overrides) - len(not_applied)}/{len(overrides)} applied",
          "| multi-combo", len(multi_combo_overrides), "| is_arrangement required but not yes", len(arrangement_required_bad),
          "| overrides without composer_main relation", len(no_relation_overrides), "| lookups", len(import_lookups), "| gid changed", len(gid_changed), "| lost accept", len(lost_accept),
          "| genre checks", dict(genre_counts), "| genre rule on", genre_rule_on, "| accepted genre mismatch", len(accepted_genre_mismatch),
          "| listings", len(listing_rows), "changed", len(listing_changed), "| from-whole", len(from_whole),
          "| title arranged", len(title_arranged), "| overrides applied", f"{len(applied_overrides)}/{len(overrides)}",
          "| accepted mismatch", len(accepted_mismatch), "| accepted with other arranger", len(accepted_other_arranger),
          "| original with other arrangement", len(original_with_other_arrangement), "| listed", len(listed_all))


if __name__ == "__main__":
    main()
