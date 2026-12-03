"""Purpose A, a small probe: follow the authority-file links that IMSLP composer pages carry themselves.

Read only, a probe: no existing data file is changed, the frozen data (CLAUDE.md section 0) are not touched, and the
numbers do not go into the conference report. The 14 frozen files are fingerprinted at the start and again at the end.

Link group: the people in the previous probe's 50-person sample (out/bias_chapter/authority_probe/imslp.json, not
fetched again) whose IMSLP page has an external link containing viaf.org, id.loc.gov, isni.org or rism. Expected 18
people (VIAF 17, id.loc.gov 5, RISM 5, ISNI 1); anything else stops the script. Records are fetched only by the
identifiers in those links, never by name.

Network (each response is saved before the next request; a saved request is never sent again; a stopped source never
goes online again): VIAF cluster records, id.loc.gov name-authority JSON, one SPARQL query to the Wikidata Query
Service, RISM Online person records. At least 1.5 seconds between any two requests, 5 seconds before a Wikidata query.
A source is stopped (the others go on) on HTTP 404, 403 or 429, a login or API-key demand, a non-JSON response, or two
errors in a row; an errored request is never re-sent automatically. Exception, as instructed: while finding the VIAF
address, up to 3 forms are each tried once, and a 404 or non-JSON answer only moves on to the next form. All sources
stop at 60 requests in total. Records are only listed, never judged to be the same person or not.

Writes only out/bias_chapter/authority_links/ (raw responses, metadata) and a new dated report in out/checks/ (--out; existing files are refused).
Usage: python bias_authority_links.py [--offline] [--test viaf|loc|rism|wikidata]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests

import bias_authority_probe as prev
import bias_imslp_nationality_full as full
import bias_nationality_merged as merged
from bias_data_provenance import sha8
from bias_unmatched_check import md_table

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "out" / "bias_chapter" / "authority_links"
REPORT = BASE_DIR / "out" / "checks" / f"authority_links_{datetime.now():%Y-%m-%d}.md"  # v26: the report out/bias_chapter/authority_links.md is kept; the default is a new file, existing files are refused
PREV_IMSLP = BASE_DIR / "out" / "bias_chapter" / "authority_probe" / "imslp.json"

FROZEN = merged.FROZEN  # 2026-12-04 (v26): the current fingerprints of the same files (full.FROZEN has those of 2026-11-21)
# bias_authority_probe.py was 626412dc until 2026-12-03 (v20): only its fingerprint of bias_imslp_page_dates.py was changed.
PREVIOUS = {"bias_authority_probe.py": "b6cb8bce", "out/bias_chapter/authority_probe.md": "7ce6e0c1",
            "out/bias_chapter/authority_probe/imslp.json": "8dd7bb76"}
EXPECTED_PEOPLE = 18
EXPECTED_LINKS = {"viaf.org": 17, "id.loc.gov": 5, "rism": 5, "isni.org": 1}
LINK_KINDS = tuple(EXPECTED_LINKS)
MAX_TOTAL = 60
INTERVAL = 1.5
WD_INTERVAL = 5.0
TIMEOUT = 60
USER_AGENT = prev.OTHER_UA  # the generic research User-Agent of the previous rounds (no personal information)

SOURCES = ("viaf", "loc", "wikidata", "rism")
SOURCE_NAMES = {"viaf": "VIAF", "loc": "id.loc.gov（美国国会图书馆）", "wikidata": "Wikidata 查询服务", "rism": "RISM Online"}
VIAF_DOC = "https://developer.api.oclc.org/docs/viaf/openapi-external-prod.yaml"
VIAF_FORMS = [  # (label, url template, headers); tried in this order, each once, until one gives JSON
    ("A", "https://viaf.org/viaf/{id}", {"Accept": "application/json"}),
    ("B", "https://viaf.org/viaf/{id}/", {"Accept": "application/json"}),
    ("C", "https://viaf.org/viaf/{id}", {"Accept": "application/ld+json"}),
]
LOC_URL = "https://id.loc.gov/authorities/names/{id}.json"
RISM_URL = "https://rism.online/people/{id}"
RISM_HEADERS = {"Accept": "application/ld+json"}
WD_URL = "https://query.wikidata.org/sparql"
WD_HEADERS = {"Accept": "application/sparql-results+json"}


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def fp(paths) -> dict[str, str]:
    return {p: hashlib.sha256((BASE_DIR / p).read_bytes()).hexdigest()[:8] for p in paths}


def ident(url: str, params: dict, headers: dict | None = None) -> str:
    return json.dumps([url, sorted(params.items()), sorted((headers or {}).items())], ensure_ascii=False)


class TotalLimit(Exception):
    pass


class Store:
    """All requests of all sources: one log file and one meta file per source, written after every request."""

    def __init__(self, allow_network: bool) -> None:
        self.allow = allow_network
        self.logs: dict[str, list[dict]] = {}
        self.meta: dict[str, dict] = {}
        self.last = 0.0
        for s in SOURCES:
            lp, mp = RAW_DIR / f"{s}.json", RAW_DIR / f"{s}_meta.json"
            self.logs[s] = json.loads(lp.read_text(encoding="utf-8")) if lp.exists() else []
            self.meta[s] = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {"state": "open"}
        self.errors_in_row = Counter()

    def total(self) -> int:
        return sum(len(v) for v in self.logs.values())

    def save(self, s: str) -> None:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        (RAW_DIR / f"{s}.json").write_text(json.dumps(self.logs[s], ensure_ascii=False), encoding="utf-8")
        (RAW_DIR / f"{s}_meta.json").write_text(json.dumps(self.meta[s], ensure_ascii=False, indent=1), encoding="utf-8")

    def find(self, s: str, url: str, params: dict, headers: dict | None = None) -> dict | None:
        """The saved record of this exact request (successful or not), or None if it was never sent."""
        key = ident(url, params, headers)
        for rec in self.logs[s]:
            if rec.get("ident") == key:
                return rec
        return None

    def stop_source(self, s: str, reason: str, url: str, head: str) -> None:
        self.meta[s].update(state="stopped", reason=reason, stop_url=url, body_head_300=head[:300],
                            stopped_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        self.save(s)
        print(f"  停掉 {s}：{reason}；网址 {url}；开头：{head[:300]!r}", flush=True)

    def get(self, s: str, url: str, params: dict | None = None, headers: dict | None = None,
            probe: bool = False) -> dict | None:
        """The JSON of a request, or None. A request is sent at most once, ever (saved errors are not re-sent).
        probe=True (VIAF address forms only): a 404, non-JSON or other error does not stop the source."""
        params = params or {}
        rec = self.find(s, url, params, headers)
        if rec is not None:
            return rec.get("json")
        if self.meta[s].get("state") in ("stopped", "complete"):
            return None
        check(self.allow, f"{s} 有没存盘的请求，但这次运行不许联网")
        if self.total() >= MAX_TOTAL:
            raise TotalLimit()
        gap = WD_INTERVAL if s == "wikidata" else INTERVAL
        wait = self.last + gap - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        rec = {"n": len(self.logs[s]) + 1, "n_total": self.total() + 1,
               "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "url": url, "params": dict(params), "headers": dict(headers or {}), "ident": ident(url, params, headers)}
        if self.meta[s].get("first_utc") is None:
            self.meta[s]["first_utc"] = rec["time_utc"]
        reason, head = None, ""
        try:
            r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT, **(headers or {})}, timeout=TIMEOUT)
            rec.update(status=r.status_code, content_type=r.headers.get("Content-Type", ""), final_url=r.url,
                       redirects=[h.url for h in r.history])
            text = r.text
            head = text[:300]
            hard = None
            if r.status_code in (403, 429):
                hard = f"HTTP {r.status_code}"
            elif r.status_code == 401 or re.search(r"api[ _-]?key|log ?in required|please log ?in|wskey", text[:3000], re.I):
                hard = f"要求登录或 API key（HTTP {r.status_code}）"
            data = None
            if hard is None:
                try:
                    data = r.json()
                except ValueError:
                    data = None
            if hard:
                reason = hard
            elif r.status_code == 404:
                reason = "HTTP 404"
            elif data is None:
                reason = f"不是 JSON（HTTP {r.status_code}，{rec['content_type']}）"
            elif r.status_code != 200:
                reason = f"HTTP {r.status_code}"
            if reason:
                rec["body_head"] = text[:2000]
                rec["failure"] = reason
            else:
                rec["json"] = data
        except requests.RequestException as e:
            reason = f"{type(e).__name__}: {e}"
            rec["failure"] = reason
            head = reason
            hard = None
        self.last = time.monotonic()
        self.logs[s].append(rec)
        self.meta[s]["last_utc"] = rec["time_utc"]
        self.save(s)
        if reason is None:
            self.errors_in_row[s] = 0
            return rec["json"]
        print(f"  {s} 请求 {rec['n']} 失败：{reason}；{url}", flush=True)
        if probe and not (hard and hard.startswith("HTTP 4")):
            return None
        self.errors_in_row[s] += 1
        if (not probe) and (reason.startswith("HTTP 404") or hard or reason.startswith("不是 JSON")):
            self.stop_source(s, reason, url, head)
        elif self.errors_in_row[s] >= 2:
            self.stop_source(s, f"连续两次出错，最后一次：{reason}", url, head)
        elif probe and hard:
            self.stop_source(s, reason, url, head)
        return None


# ---- link group (from the previous probe's saved IMSLP responses; nothing fetched)
def link_group() -> list[dict]:
    logs = json.loads(PREV_IMSLP.read_text(encoding="utf-8"))
    out = []
    for r in logs:
        k = r["params"]["titles"][len("Category:"):]
        p = prev.parse_imslp(r.get("json"))
        links = [(lab, u) for lab, u in p["links"] if lab in LINK_KINDS]
        if not links:
            continue
        ids = {"viaf": [], "loc": [], "rism": [], "isni": []}
        for lab, u in links:
            if lab == "viaf.org":
                m = re.search(r"/viaf/(\d+)", u)
                check(m is not None, f"VIAF 链接取不出编号：{u}")
                ids["viaf"].append(m.group(1))
            elif lab == "id.loc.gov":
                m = re.search(r"/(no?\d+)(?:\.html)?$", u)
                check(m is not None, f"id.loc.gov 链接取不出编号：{u}")
                ids["loc"].append(m.group(1))
            elif lab == "rism":
                m = re.search(r"pe(\d+)", u)
                check(m is not None, f"RISM 链接取不出编号：{u}")
                ids["rism"].append(m.group(1))
            elif lab == "isni.org":
                m = re.search(r"isni/(\d{15}[\dX])", u)
                ids["isni"].append(m.group(1) if m else "")
        out.append({"key": k, "sample_n": r["n"], "born": p["born"], "died": p["died"], "flourished": p["flourished"],
                    "links": links, "all_links": p["links"], "ids": ids})
    return out


# ---- request builders
def viaf_req(form: tuple, vid: str) -> tuple[str, dict, dict]:
    return form[1].format(id=vid), {}, dict(form[2])


def loc_req(lid: str) -> tuple[str, dict, dict]:
    return LOC_URL.format(id=lid), {}, {}


def rism_req(rid: str) -> tuple[str, dict, dict]:
    return RISM_URL.format(id=rid), {}, dict(RISM_HEADERS)


def sparql(viaf_ids: list[str], qids: list[str]) -> str:
    vv = " ".join(f'"{v}"' for v in viaf_ids)
    parts = [f"{{ VALUES ?matchedViaf {{ {vv} }} ?item wdt:P214 ?matchedViaf . }}"]
    if qids:
        parts.append(f"{{ VALUES ?item {{ {' '.join('wd:' + q for q in qids)} }} }}")
    return ("SELECT ?item ?itemLabel ?matchedViaf ?p214 ?birth ?death ?cit ?citLabel ?p839 WHERE {\n  "
            + "\n  UNION\n  ".join(parts)
            + "\n  OPTIONAL { ?item wdt:P214 ?p214 . }\n  OPTIONAL { ?item wdt:P569 ?birth . }\n"
            "  OPTIONAL { ?item wdt:P570 ?death . }\n  OPTIONAL { ?item wdt:P27 ?cit . }\n"
            "  OPTIONAL { ?item wdt:P839 ?p839 . }\n"
            '  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }\n}')


def wd_req(query: str) -> tuple[str, dict, dict]:
    return WD_URL, {"query": query, "format": "json"}, dict(WD_HEADERS)


def viaf_json(store: Store, vid: str) -> dict | None:
    form = viaf_form(store)
    return store.find("viaf", *viaf_req(form, vid)) if form else None


def wkp_qids(store: Store, viaf_ids: list[str]) -> dict[str, list[str]]:
    """QIDs of WKP (Wikidata) sources inside each fetched VIAF cluster, as written ("WKP|Q123")."""
    out = {}
    for vid in viaf_ids:
        rec = viaf_json(store, vid)
        if rec and rec.get("json") is not None:
            out[vid] = list(dict.fromkeys(re.findall(r"WKP\|(Q\d+)", json.dumps(rec["json"]))))
    return out


# ---- parsing (records what is written; nothing inferred, nothing judged)
def parse_viaf(rec: dict | None, requested: str) -> dict:
    out = {"fetched": rec is not None and rec.get("json") is not None, "abandoned_to": "", "names": [], "birth": "",
           "death": "", "date_type": "", "nationality": [], "countries": [], "occupation": [], "field": [],
           "sources": [], "wkp": []}
    if not out["fetched"]:
        return out
    data = rec["json"]
    out["kind"] = "cluster"
    ab = data.get("ns0:abandoned_viaf_record")
    if ab is not None:
        parts = sorted(k for k in ab if not k.startswith("xmlns"))
        check(parts in (["ns0:redirect"], ["ns0:scavenged"]), f"VIAF {requested} 的废弃记录有没见过的结构：{parts}")
        if parts == ["ns0:redirect"]:
            red = ab["ns0:redirect"]
            check(prev.text_of(prev.find_key(red, "viafID")) == [requested], f"VIAF {requested} 的废弃记录里编号不对")
            out["kind"] = "redirect"
            out["abandoned_to"] = "; ".join(prev.text_of(prev.find_key(red, "directto")))
            return out
        out["kind"] = "scavenged"
        data = ab["ns0:scavenged"]
    else:
        check(list(data) == ["ns1:VIAFCluster"], f"VIAF {requested} 的回应有没见过的结构：{list(data)}")
    c = data.get("ns1:VIAFCluster", data)
    p = prev.parse_viaf_cluster(c)
    check(p["viaf"] == requested, f"VIAF {requested} 取回的聚类编号是 {p['viaf']}")
    out.update(names=p["names"], birth=p["birth"], death=p["death"],
               date_type="; ".join(prev.text_of(prev.find_key(c, "dateType"))),
               nationality=prev.viaf_nat(prev.find_key(c, "nationalityOfEntity")),
               countries=prev.viaf_nat(prev.find_key(c, "countries")),
               occupation=prev.viaf_nat(prev.find_key(c, "occupation")),
               field=prev.viaf_nat(prev.find_key(c, "fieldOfActivity")),
               sources=[x.get("content", "") if isinstance(x, dict) else str(x)
                        for x in prev.as_list(prev.find_key(prev.find_key(c, "sources"), "source"))])
    out["wkp"] = list(dict.fromkeys(re.findall(r"WKP\|(Q\d+)", json.dumps(c))))
    return out


def local(uri: str) -> str:
    return re.split(r"[#/]", uri)[-1]


LOC_PLACE = re.compile(r"(Locale|Place|Country|Residence|Address)", re.I)
LOC_DATE = re.compile(r"(birthDate|deathDate|Date$)", re.I)
LOC_SKIP_DATE = {"recordChangeDate", "createdDate"}


def parse_loc(rec: dict | None, lid: str) -> dict:
    out = {"fetched": rec is not None and rec.get("json") is not None, "label": "", "dates": [], "places": [],
           "field": [], "occupation": [], "sources_cited": [], "props": []}
    if not out["fetched"]:
        return out
    g = rec["json"]
    by = {n.get("@id"): n for n in g}
    auth = by.get(f"http://id.loc.gov/authorities/names/{lid}")
    rwo = by.get(f"http://id.loc.gov/rwo/agents/{lid}")
    check(auth is not None, f"id.loc.gov {lid} 的回应里没有这条权威记录")

    def labels(node_id: str, depth: int = 0) -> list[str]:
        n = by.get(node_id)
        if n is None or depth > 3:
            return [node_id]
        for k, v in n.items():
            if local(k) in ("authoritativeLabel", "label", "prefLabel", "elementValue"):
                return [x.get("@value", "") for x in v]
        hits = []
        for k, v in n.items():
            if k.startswith("@"):
                continue
            for x in v:
                hits += labels(x["@id"], depth + 1) if "@id" in x else [x.get("@value", "")]
        return hits

    def values(v: list) -> list[str]:
        res = []
        for x in v:
            res += labels(x["@id"]) if "@id" in x else [str(x.get("@value", x))]
        return res

    out["label"] = "; ".join(x["@value"] for x in auth.get("http://www.loc.gov/mads/rdf/v1#authoritativeLabel", []))
    for node in (auth, rwo):
        if node is None:
            continue
        for k, v in node.items():
            if k.startswith("@"):
                continue
            name = local(k)
            out["props"].append(name)
            if name in ("fieldOfActivity",):
                out["field"] += values(v)
            elif name == "occupation":
                out["occupation"] += values(v)
            elif name == "hasSource":
                for x in v:
                    out["sources_cited"].append(" ".join(labels(x["@id"])))
            elif LOC_PLACE.search(name):
                out["places"].append(f"{name}: {'; '.join(values(v))}")
            elif LOC_DATE.search(name) and name not in LOC_SKIP_DATE:
                out["dates"].append(f"{name}: {'; '.join(values(v))}")
    # anything place- or date-like anywhere else in the graph is counted too (none is expected to be missed)
    out["graph_place_props"] = sorted({local(k) for n in g for k in n if not k.startswith("@") and LOC_PLACE.search(local(k))})
    out["graph_date_props"] = sorted({local(k) for n in g for k in n if not k.startswith("@") and LOC_DATE.search(local(k))
                                      and local(k) not in LOC_SKIP_DATE})
    return out


def en(d: dict) -> list[str]:
    return d.get("en") or d.get("none") or next(iter(d.values()), [])


def parse_rism(rec: dict | None, rid: str) -> dict:
    out = {"fetched": rec is not None and rec.get("json") is not None, "label": "", "summary": [], "life": "",
           "other_life": "", "profession": [], "places": [], "external": []}
    if not out["fetched"]:
        return out
    d = rec["json"]
    check(d.get("id") == f"https://rism.online/people/{rid}", f"RISM {rid} 取回的 id 是 {d.get('id')}")
    out["label"] = "; ".join(en(d.get("label", {})))
    for it in d.get("biographicalDetails", {}).get("summary", []):
        lab = "; ".join(en(it.get("label", {})))
        val = "; ".join(en(it.get("value", {})))
        out["summary"].append(f"{lab}: {val}")
        if lab == "Life dates":
            out["life"] = val
        elif lab == "Other life dates":
            out["other_life"] = val
        elif lab == "Profession or function":
            out["profession"] = en(it.get("value", {}))
    for it in d.get("relationships", {}).get("items", []):
        role = "; ".join(en(it.get("role", {}).get("label", {})))
        rel = it.get("relatedTo", {})
        txt = f"{role}: {'; '.join(en(rel.get('label', {})))}（{rel.get('type', '')}）"
        if rel.get("type") == "rism:Place":
            out["places"].append(txt)
        else:
            out["summary"].append(txt)
    for it in d.get("externalAuthorities", {}).get("items", []):
        out["external"].append("; ".join(en(it.get("label", {}))))
    extra = set(d) - {"@context", "id", "type", "typeLabel", "label", "recordHistory", "biographicalDetails", "nameVariants",
                      "notes", "sources", "properties", "included", "relationships", "externalAuthorities"}
    check(not extra, f"RISM {rid} 有没处理的部分：{sorted(extra)}")
    return out


def parse_wd(store: Store) -> tuple[dict[str, dict], dict | None]:
    rec = store.logs["wikidata"][0] if store.logs["wikidata"] else None
    items: dict[str, dict] = {}
    if not rec or rec.get("json") is None:
        return items, rec
    for b in rec["json"]["results"]["bindings"]:
        q = local(b["item"]["value"])
        it = items.setdefault(q, {"label": b.get("itemLabel", {}).get("value", ""), "p214": set(), "matched": set(),
                                  "birth": set(), "death": set(), "p27": set(), "p839": set()})
        for var, key in (("p214", "p214"), ("matchedViaf", "matched"), ("birth", "birth"), ("death", "death"), ("p839", "p839")):
            if var in b:
                it[key].add(b[var]["value"])
        if "cit" in b:
            it["p27"].add(f"{local(b['cit']['value'])} {b.get('citLabel', {}).get('value', '')}".strip())
    return items, rec


def cell(xs: list[str], empty: str = "无") -> str:
    xs = [x for x in xs if x]
    return "; ".join(xs) if xs else empty


def report(store: Store, group: list[dict], viaf_ids: list[str], loc_ids: list[str], rism_ids: list[str],
           before: dict, prev_fp: dict, run_at: datetime) -> None:
    form = viaf_form(store)
    V = {vid: parse_viaf(store.find("viaf", *viaf_req(form, vid)) if form else None, vid) for vid in viaf_ids}
    LC = {lid: parse_loc(store.find("loc", *loc_req(lid)), lid) for lid in loc_ids}
    R = {rid: parse_rism(store.find("rism", *rism_req(rid)), rid) for rid in rism_ids}
    W, wrec = parse_wd(store)
    qids_from_viaf = {vid: v["wkp"] for vid, v in V.items()}
    if wrec is not None:  # the saved query must be exactly the one built from the saved VIAF responses
        expect = sparql(viaf_ids, sorted({q for v in qids_from_viaf.values() for q in v}, key=lambda q: int(q[1:])))
        check(wrec["params"]["query"] == expect, "存盘的 SPARQL 和按存盘 VIAF 结果重建的不同")

    rows, detail, sm = [], [], Counter()
    per_person = []
    for i, g in enumerate(group, 1):
        ids = g["ids"]
        imslp_life = " / ".join(x for x in (f"Born {g['born'] or '?'}", f"Died {g['died'] or '?'}") if x)
        if g["flourished"]:
            imslp_life += f" / Flourished {g['flourished']}"
        # VIAF
        vc, v_nat, v_any, v_scav = [], False, False, False
        for vid in ids["viaf"]:
            v = V[vid]
            if not v["fetched"]:
                vc.append(f"{vid} / 没取到")
            elif v["kind"] == "redirect":
                done = "已取到" if v["abandoned_to"] in ids["viaf"] else "没有取"
                vc.append(f"{vid} / 已废弃记录（abandoned_viaf_record，redirect），跳转到 {v['abandoned_to']}（{done}）")
            else:
                if v["kind"] == "cluster":
                    v_any = True
                    v_nat = v_nat or bool(v["nationality"])
                else:
                    v_scav = True
                life = f"birthDate {v['birth'] or '无'}，deathDate {v['death'] or '无'}，dateType {v['date_type'] or '无'}"
                tag = "已废弃记录（abandoned_viaf_record，scavenged，下面是里面保留的聚类内容）/ " if v["kind"] == "scavenged" else ""
                vc.append(f"{vid} / {tag}{life} / nationalityOfEntity：{cell(v['nationality'])} / 来源机构：{cell(v['sources'])}")
        # id.loc.gov
        lc_cells, lc_place = [], False
        for lid in ids["loc"]:
            x = LC[lid]
            if not x["fetched"]:
                lc_cells.append(f"{lid} / 没取到")
                continue
            lc_place = lc_place or bool(x["places"])
            lc_cells.append(f"{lid} / {cell(x['dates'])} / {cell(x['places'])}")
        # Wikidata
        qset = set()
        for vid in ids["viaf"]:
            qset |= {q for q, it in W.items() if vid in it["matched"]}
            qset |= set(V[vid]["wkp"])
        wd_cells, wd_p27 = [], False
        for q in sorted(qset, key=lambda q: int(q[1:])):
            it = W.get(q)
            if it is None:
                wd_cells.append(f"{q} / 查询没有返回")
                continue
            how = []
            if it["matched"] & set(ids["viaf"]):
                how.append("P214 = " + ", ".join(sorted(it["matched"] & set(ids["viaf"]))))
            if any(q in V[vid]["wkp"] for vid in ids["viaf"]):
                how.append("VIAF 聚类里的 WKP")
            wd_p27 = wd_p27 or bool(it["p27"])
            wd_cells.append(f"{q}（{'；'.join(how)}）/ P569 {cell(sorted(it['birth']))}，P570 {cell(sorted(it['death']))} / "
                            f"P27 {cell(sorted(it['p27']))}")
        # RISM
        r_cells, r_place = [], False
        for rid in ids["rism"]:
            x = R[rid]
            if not x["fetched"]:
                r_cells.append(f"{rid} / 没取到")
                continue
            r_place = r_place or bool(x["places"])
            life = f"Life dates {x['life'] or '无'}" + (f"，Other life dates {x['other_life']}" if x["other_life"] else "")
            r_cells.append(f"{rid} / {life} / {cell(x['places'])}")
        rows.append([i, g["key"], imslp_life, "<br>".join(vc) or "（没有链接）", "<br>".join(lc_cells) or "（没有链接）",
                     "<br>".join(wd_cells) or ("（没有对上的条目）" if ids["viaf"] else "（没有 VIAF 编号可查）"),
                     "<br>".join(r_cells) or "（没有链接）"])
        per_person.append({"viaf_any": v_any, "viaf_scav": v_scav and not v_any, "viaf_nat": v_nat, "loc": bool(ids["loc"]) and any(LC[l]["fetched"] for l in ids["loc"]),
                           "loc_place": lc_place, "wd": bool(wd_cells) and any(q in W for q in qset), "wd_p27": wd_p27,
                           "rism": bool(ids["rism"]) and any(R[r]["fetched"] for r in ids["rism"]), "rism_place": r_place,
                           "viaf_nat_not_only_xx": any(n.split(" [")[0] != "XX" for vid in ids["viaf"] for n in V[vid]["nationality"])})

    n_people = {"viaf": sum(1 for g in group if g["ids"]["viaf"]), "loc": sum(1 for g in group if g["ids"]["loc"]),
                "rism": sum(1 for g in group if g["ids"]["rism"])}
    got = {k: sum(p[k] for p in per_person) for k in ("viaf_any", "loc", "wd", "rism")}
    nat = {k: sum(p[k] for p in per_person) for k in ("viaf_nat", "loc_place", "wd_p27", "rism_place", "viaf_nat_not_only_xx")}
    any_nat = sum(p["viaf_nat"] or p["loc_place"] or p["wd_p27"] for p in per_person)
    any_nat_or_place = sum(p["viaf_nat"] or p["loc_place"] or p["wd_p27"] or p["rism_place"] for p in per_person)
    any_nat_no_xx = sum(p["viaf_nat_not_only_xx"] or p["loc_place"] or p["wd_p27"] for p in per_person)
    abandoned = [(vid, V[vid]["abandoned_to"]) for vid in viaf_ids if V[vid].get("kind") == "redirect"]
    scavenged = [vid for vid in viaf_ids if V[vid].get("kind") == "scavenged"]

    after = fp(FROZEN)
    check(after == before, f"冻结文件的指纹在运行中变了：{ {p: v for p, v in after.items() if v != before[p]} }")
    check(fp(PREVIOUS) == prev_fp, "上一轮文件的指纹在运行中变了")

    L: list[str] = []
    w = L.append
    w("# 跟着 IMSLP 作曲家页自己挂的规范档链接取记录（试探）")
    w("")
    w("**服务于用途 A（会议报告的语料库偏差分析）。这是试探：只读、只列；没有改冻结数据（CLAUDE.md 第 0 节的 14 个文件，"
      "开头和结尾各算一次 SHA-256，相同），也没有改任何现有数据文件；这里的数字暂时不进会议报告。"
      "只跟着 IMSLP 页上的链接取记录，不按名字查；不判断各来源的记录是不是同一个人（留给聊天里的 Claude）。**")
    w("")
    w(f"- 脚本：bias_authority_links.py（SHA-256 前 8 位 {sha8(Path(__file__))}）；运行时间 {run_at:%Y-%m-%d %H:%M:%S}（本机时间）。")
    w(f"- 上一轮文件（脚本开头断言）：{'、'.join(f'{p} {v}' for p, v in prev_fp.items())}。")
    w("")
    w("## 数据来源说明")
    w("")
    w("- **链接组**：上一轮（out/bias_chapter/authority_probe.md）无国籍组 50 个样本里，IMSLP 作曲家页的外部链接含 viaf.org、"
      "id.loc.gov、isni.org 或 rism 的人，从上一轮存盘的 out/bias_chapter/authority_probe/imslp.json 读（用上一轮的 parse_imslp），"
      f"没有重新取 IMSLP。{len(group)} 人：VIAF 17、id.loc.gov 5、RISM 5、ISNI 1（和预期相同，脚本断言）。"
      "IMSLP 页上写的生卒也来自上一轮的摘取（Born、Died、Flourished 字段，去掉维基标记，不推断）。")
    w("- **编号的取法**：VIAF 取链接里 /viaf/ 后面的数字；id.loc.gov 取 n 或 no 开头的编号；RISM 取 pe 后面的数字。"
      "ISNI 链接只列出，没有取 ISNI 记录（这次的来源里没有 ISNI）。")
    w("- **User-Agent**：前几轮 Wikidata 那个通用的研究用途字符串 "
      f"`{USER_AGENT}`，没有个人信息。")
    w(f"- **间隔**：任意两次请求之间至少 {INTERVAL} 秒；Wikidata 查询服务那 1 次之前至少 {WD_INTERVAL} 秒。")
    w("- **出错规则**：收到 404、403、429、要求登录或 API key、不是 JSON，或连续两次出错，就停掉这个来源；出错的请求不自动重发；"
      f"总数到 {MAX_TOTAL} 就全部停。VIAF 找地址时最多试 3 种写法，每种 1 次。")
    w("")
    rows_src = []
    for s in SOURCES:
        lg, m = store.logs[s], store.meta[s]
        ok = sum(1 for r in lg if r.get("json") is not None)
        rows_src.append([SOURCE_NAMES[s], len(lg), ok, len(lg) - ok, m.get("first_utc", ""), m.get("last_utc", ""),
                         {"complete": "做完", "stopped": "停掉", "open": "没做完"}.get(m.get("state"), m.get("state"))])
    w(md_table(["来源", "请求数", "成功（JSON）", "失败", "第一次（UTC）", "最后一次（UTC）", "状态"], rows_src))
    w("")
    w(f"一共 {store.total()} 次请求（上限 {MAX_TOTAL}），都在 2026-11-22。")
    w("")
    w("各来源是什么、取数地址怎么写：")
    w("")
    w("- **VIAF**（Virtual International Authority File，OCLC 维护，把各国图书馆的人名规范档聚成一个聚类）："
      "GET `https://viaf.org/viaf/<编号>`，请求头 `Accept: application/json`（写法 A）。"
      "用户给的 OCLC 说明页 https://oclc.org/developer/api/oclc-apis/viaf/authority-cluster.en.html 和 www.oclc.org 下的同一路径"
      "在 2026-11-22 都是 HTTP 404；从上级页 https://www.oclc.org/developer/api/oclc-apis/viaf.en.html 找到现在的接口说明 "
      f"{VIAF_DOC}（VIAF API 1.22.1）：`/viaf/{{id}}` 的 Accept 请求头必填，可选 application/json 等，"
      "security 里有空项（匿名可用）。这几次只取说明文档，不算在上面的请求数里。"
      "原定 3 种写法：A 上面这个；B 末尾加斜杠；C 改用 `Accept: application/ld+json`。A 第 1 次就返回 JSON，B、C 没有发。"
      "回应的键带命名空间前缀（ns1:），解析用上一轮的函数（不认前缀）。"
      "记下的字段：mainHeadings（主标目）、birthDate、deathDate、dateType、nationalityOfEntity（连同来源机构代码）、"
      "sources（来源机构代码和本地编号）、WKP（Wikidata）来源的 QID；另外照原样列出 countries、occupation、fieldOfActivity 三个字段"
      "（含义没有查 VIAF 文档核对，不算国籍字段）。")
    w("- **id.loc.gov**（美国国会图书馆的规范档，LC Name Authority File）：GET `https://id.loc.gov/authorities/names/<编号>.json`，"
      "返回 JSON-LD（MADS/RDF 和 RWO 节点）。记下 authoritativeLabel（权威标目）；权威节点和 RWO 节点上名字里带 Date 的属性"
      "（birthDate、deathDate 之类）算生卒，带 Locale、Place、Country、Residence、Address 的算国家或地点字段，"
      "fieldOfActivity、occupation 照原样记；hasSource（引用的出处）也列出。这些属性大致对应 MARC 046、370、372、374、670，没有逐字段核对。")
    w("- **Wikidata 查询服务**：GET `https://query.wikidata.org/sparql`（`format=json`，"
      "`Accept: application/sparql-results+json`），只发 1 次。查 P214（VIAF ID）等于链接组任一 VIAF 编号（18 个，"
      "含两个已废弃的编号）的条目，加上 VIAF 聚类里 WKP 来源的 QID；返回 QID、英文标签、P569、P570、P27（QID 和英文标签）、"
      "P839。不按名字搜。P569、P570 用 wdt: 简单值，没有取精度（例如 1840-01-01 可能只是年份精度）。查询原文见附录 C。")
    w("- **RISM Online**（国际音乐资料目录的人物记录）：GET `https://rism.online/people/<编号>`，请求头 "
      "`Accept: application/ld+json`。记下 label（名字）、biographicalDetails 的各项（Life dates、Other life dates、"
      "Profession or function 等，取英文标签）、relationships 里指向 rism:Place 的项（地点字段），externalAuthorities 照列。")
    w("")
    w("## 1. 链接组 18 人（不联网，读上一轮存盘）")
    w("")
    w(md_table(["#", "上一轮样本号", "key", "IMSLP 页上的生卒", "外部链接原文", "取出的编号"],
               [[i, g["sample_n"], g["key"], f"Born {g['born'] or '?'} / Died {g['died'] or '?'}"
                 + (f" / Flourished {g['flourished']}" if g["flourished"] else ""),
                 "<br>".join(f"{lab}: {u}" for lab, u in g["links"]),
                 "; ".join(f"{k} {v}" for k, vs in (("VIAF", g["ids"]["viaf"]), ("LCCN", g["ids"]["loc"]),
                                                    ("RISM", g["ids"]["rism"]), ("ISNI", g["ids"]["isni"])) for v in vs)]
                for i, g in enumerate(group, 1)]))
    w("")
    w("## 2. 18 人逐行（照原样记，不判断是不是同一个人）")
    w("")
    w("每格写法：VIAF 是\"编号 / 生卒 / nationalityOfEntity / 来源机构\"；id.loc.gov 是\"编号 / 生卒字段 / 国家或地点字段\"；"
      "Wikidata 是\"QID（怎么对上的）/ P569、P570 / P27\"；RISM 是\"编号 / 生卒 / 地点字段\"。\"无\"指记录里没有这个字段。"
      "VIAF 的 birthDate、deathDate 照原样写，0 也照写。")
    w("")
    w(md_table(["#", "key", "IMSLP 页上的生卒", "VIAF", "id.loc.gov", "Wikidata", "RISM"], rows))
    w("")
    w("## 3. 汇总")
    w("")
    w(md_table(["来源", "有链接的人", "取到记录的人", "其中带国籍、国家或地点字段的人", "说明"], [
        ["VIAF", n_people["viaf"], got["viaf_any"], nat["viaf_nat"],
         f"取到 = 至少一个编号返回现行聚类（只返回已废弃记录的不算；只有 scavenged 废弃记录的 {sum(p['viaf_scav'] for p in per_person)} 人，"
         f"只有 redirect 废弃记录、跳转目标没取的 {sum(1 for g, p in zip(group, per_person) if g['ids']['viaf'] and not p['viaf_any'] and not p['viaf_scav'])} 人）；"
         f"字段 = 现行聚类的 nationalityOfEntity 非空（scavenged 内容里带这个字段的 {sum(1 for v in V.values() if v.get('kind') == 'scavenged' and v['nationality'])} 条）；"
         f"其中只有 XX 的 {nat['viaf_nat'] - nat['viaf_nat_not_only_xx']} 人（XX 照原样记，含义没有核对）"],
        ["id.loc.gov", n_people["loc"], got["loc"], nat["loc_place"], "字段 = 名字里带 Locale、Place、Country、Residence、Address 的属性"],
        ["Wikidata 查询服务", n_people["viaf"], got["wd"], nat["wd_p27"],
         "有链接的人 = 有 VIAF 编号可查的人；取到 = 查询返回了对上的条目；字段 = P27"],
        ["RISM Online", n_people["rism"], got["rism"], nat["rism_place"], "字段 = relationships 里指向 rism:Place 的项（例如 Place active）"],
    ]))
    w("")
    w(f"- 18 人里至少一个来源带国籍或国家字段（VIAF nationalityOfEntity、id.loc.gov 国家或地点字段、Wikidata P27）："
      f"**{any_nat}** 人；不算只有 XX 的：{any_nat_no_xx} 人；再算上 RISM 的地点字段：{any_nat_or_place} 人。")
    w("- 这些字段来自各机构的编目，记的可能是国籍、出版国、活动地，这里没有区分，也没有和 IMSLP、MB 的标签对照。")
    w("")
    w("## 4. 停掉的来源和其他情况")
    w("")
    stopped = [s for s in SOURCES if store.meta[s].get("state") == "stopped"]
    if stopped:
        for s in stopped:
            m = store.meta[s]
            w(f"- {SOURCE_NAMES[s]}：{m.get('reason')}；网址 {m.get('stop_url', '')}；回应前 300 个字符：`{(m.get('body_head_300') or '').replace(chr(10), ' ')}`")
    else:
        w("- 没有停掉的来源；所有请求都是 HTTP 200、JSON。")
    for vid, to in abandoned:
        who = next(g["key"] for g in group if vid in g["ids"]["viaf"])
        w(f"- VIAF {vid}（{who}）返回的是已废弃记录（abandoned_viaf_record），写着跳转到 {to}。"
          + ("这个编号就是同一页上的另一个 VIAF 编号，已经取到。" if to in viaf_ids else
             "跳转目标不在 IMSLP 页上，这次没有取（只按页上的编号各取一次）。"))
    for vid in scavenged:
        who = next(g["key"] for g in group if vid in g["ids"]["viaf"])
        w(f"- VIAF {vid}（{who}）返回的也是已废弃记录（abandoned_viaf_record），但没有跳转，里面是 scavenged 的旧聚类内容；"
          "第 2 节照列这些内容，汇总里不算\"取到记录\"。")
    w("- OCLC 说明页的旧地址 404，见上面\"数据来源说明\"。")
    w("")
    w("## 附录 A. 各来源记录的其他字段（照原样）")
    w("")
    for i, g in enumerate(group, 1):
        w(f"### {i}. {g['key']}")
        w("")
        for vid in g["ids"]["viaf"]:
            v = V[vid]
            if v.get("kind") == "redirect":
                w(f"- VIAF {vid}：已废弃记录，跳转到 {v['abandoned_to']}")
                continue
            if not v["fetched"]:
                w(f"- VIAF {vid}：没取到")
                continue
            w(f"- VIAF {vid}：mainHeadings {cell(v['names'])}｜countries {cell(v['countries'])}｜occupation {cell(v['occupation'])}"
              f"｜fieldOfActivity {cell(v['field'])}｜WKP {cell(v['wkp'])}")
        for lid in g["ids"]["loc"]:
            x = LC[lid]
            w(f"- id.loc.gov {lid}：authoritativeLabel {x['label'] or '无'}｜fieldOfActivity {cell(x['field'])}"
              f"｜occupation {cell(x['occupation'])}｜hasSource {cell(x['sources_cited'])}")
        for rid in g["ids"]["rism"]:
            x = R[rid]
            w(f"- RISM {rid}：label {x['label'] or '无'}｜{cell(x['summary'])}｜externalAuthorities {cell(x['external'])}")
        for q in sorted({q for q, it in W.items() if it["matched"] & set(g["ids"]["viaf"])}
                        | {q for vid in g["ids"]["viaf"] for q in V[vid]["wkp"]}, key=lambda q: int(q[1:])):
            it = W.get(q)
            if it:
                w(f"- Wikidata {q}：英文标签 {it['label'] or '无'}｜P214 {cell(sorted(it['p214']))}｜P839 {cell(sorted(it['p839']))}")
        if not (g["ids"]["viaf"] or g["ids"]["loc"] or g["ids"]["rism"]):
            w("- 没有可取的链接")
        w("")
    w("## 附录 B. 字段检查")
    w("")
    w(f"- id.loc.gov 5 条回应的整张图里，名字带 Locale、Place、Country、Residence、Address 的属性："
      f"{cell(sorted({p for x in LC.values() for p in x.get('graph_place_props', [])}))}；"
      f"带 Date 的（不算 recordChangeDate、createdDate）：{cell(sorted({p for x in LC.values() for p in x.get('graph_date_props', [])}))}。")
    w(f"- Wikidata 查询返回 {len(W)} 个条目：{cell([f'{q} {it['label']}' for q, it in sorted(W.items())])}。")
    w("")
    w("## 附录 C. Wikidata 查询原文")
    w("")
    w("```sparql")
    w(wrec["params"]["query"] if wrec else "（没有发）")
    w("```")
    w("")
    w(f"冻结文件指纹（开头和结尾相同）：{'、'.join(f'{p} {v}' for p, v in after.items())}。")
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print(f"报告写到 {REPORT}")
    print(md_table(["来源", "有链接", "取到", "带字段"], [[s, n_people.get(s if s != 'wd' else 'viaf', ''), got[k], nat[f]] for s, k, f in
                   (("viaf", "viaf_any", "viaf_nat"), ("loc", "loc", "loc_place"), ("wd", "wd", "wd_p27"), ("rism", "rism", "rism_place"))]))
    print(f"至少一个来源带国籍或国家字段 {any_nat}；不算只有 XX {any_nat_no_xx}；加 RISM 地点 {any_nat_or_place}")


def viaf_form(store: Store) -> tuple | None:
    """The first VIAF address form whose saved response is JSON."""
    for form in VIAF_FORMS:
        for rec in store.logs["viaf"]:
            if rec.get("json") is not None and rec["headers"] == form[2] and rec["url"].endswith("/") == form[1].endswith("/"):
                return form
    return None


def main() -> None:
    global REPORT
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--out", type=Path, default=REPORT)
    ap.add_argument("--test", choices=list(SOURCES))
    ap.add_argument("--fetch-only", action="store_true")
    args = ap.parse_args()
    REPORT = args.out
    if REPORT.exists():
        raise SystemExit(f"refused: {REPORT} exists")
    run_at = datetime.now()

    before = fp(FROZEN)
    check(before == FROZEN, f"冻结文件的指纹和 CLAUDE.md 第 0 节不同：{ {p: v for p, v in before.items() if v != FROZEN[p]} }")
    prev_fp = fp(PREVIOUS)
    check(prev_fp == PREVIOUS, f"上一轮文件的指纹不对：{prev_fp}")

    group = link_group()
    check(len(group) == EXPECTED_PEOPLE, f"链接组 {len(group)} 人，预期 {EXPECTED_PEOPLE}")
    cnt = Counter(lab for g in group for lab in {l for l, _ in g["links"]})
    check(dict(cnt) == EXPECTED_LINKS, f"链接组各类链接人数 {dict(cnt)}，预期 {EXPECTED_LINKS}")
    viaf_ids = [v for g in group for v in g["ids"]["viaf"]]
    loc_ids = [v for g in group for v in g["ids"]["loc"]]
    rism_ids = [v for g in group for v in g["ids"]["rism"]]
    check(len(viaf_ids) == len(set(viaf_ids)) == 18, f"VIAF 编号 {len(viaf_ids)} 个（不同的 {len(set(viaf_ids))}），预期 18")
    check(len(loc_ids) == 5 and len(rism_ids) == 5, f"id.loc.gov {len(loc_ids)}、RISM {len(rism_ids)} 个编号，预期各 5")

    store = Store(allow_network=not args.offline)
    try:
        if args.test == "viaf":
            for form in VIAF_FORMS:
                if store.get("viaf", *viaf_req(form, viaf_ids[0]), probe=True) is not None:
                    break
                if store.meta["viaf"].get("state") == "stopped":
                    break
            else:
                store.stop_source("viaf", "3 种写法都不行", viaf_req(VIAF_FORMS[-1], viaf_ids[0])[0],
                                  store.logs["viaf"][-1].get("body_head", store.logs["viaf"][-1].get("failure", "")))
        elif args.test == "loc":
            store.get("loc", *loc_req(loc_ids[0]))
        elif args.test == "rism":
            store.get("rism", *rism_req(rism_ids[0]))
        elif args.test == "wikidata":
            stop("Wikidata 只发正式那 1 次，不另外试")
        if args.test:
            print(f"试请求做完；总请求 {store.total()}；各来源状态 { {s: store.meta[s].get('state') for s in SOURCES} }")
            return
        form = viaf_form(store)
        if form is not None:
            for vid in viaf_ids:
                store.get("viaf", *viaf_req(form, vid))
        if store.meta["viaf"].get("state") == "open":
            store.meta["viaf"]["state"] = "complete"; store.save("viaf")
        for lid in loc_ids:
            store.get("loc", *loc_req(lid))
        if store.meta["loc"].get("state") == "open":
            store.meta["loc"]["state"] = "complete"; store.save("loc")
        for rid in rism_ids:
            store.get("rism", *rism_req(rid))
        if store.meta["rism"].get("state") == "open":
            store.meta["rism"]["state"] = "complete"; store.save("rism")
        qids = wkp_qids(store, viaf_ids)
        store.get("wikidata", *wd_req(sparql(viaf_ids, sorted(set(q for v in qids.values() for q in v), key=lambda q: int(q[1:])))))
        if store.meta["wikidata"].get("state") == "open":
            store.meta["wikidata"]["state"] = "complete"; store.save("wikidata")
    except TotalLimit:
        print(f"总请求数到 {MAX_TOTAL}，全部停下")
        for s in SOURCES:
            if store.meta[s].get("state") == "open":
                store.meta[s].update(state="stopped", reason=f"总请求数到 {MAX_TOTAL}"); store.save(s)
    print(f"取数做完；总请求 {store.total()}；各来源状态 { {s: store.meta[s].get('state') for s in SOURCES} }")
    if args.fetch_only:
        return
    report(store, group, viaf_ids, loc_ids, rism_ids, before, prev_fp, run_at)


if __name__ == "__main__":
    main()
