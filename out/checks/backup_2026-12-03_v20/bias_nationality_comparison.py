"""Purpose A (corpus bias chapter): the nationality comparison table used in the paper (user decision 2026-11-18 afternoon).

GiantMIDI side of the paper = two tables only:
  - GiantMIDI candidate list (our 2026 re-run), raw/full_music_pieces.tsv, through composer_map_giantmidi.csv
  - the GiantMIDI authors' manually checked composer table, raw/composers_manually_checked.csv

Read-only. Never connects to the database (psycopg2 is only imported by the helper modules).
Reads: out/stage1_composer/composer_map_{imslp,maestro,giantmidi,giantmidi_authors2022}.csv,
       out/stage3_composer/composer_master.csv, out/stage3_composer_authors2022/composer_master.csv and its report,
       raw/composers_manually_checked.csv, and the list of 2,786 keys from the authors' split table
       (only as the name bridge of giantmidi_corpus.md section 6.2; its works and nationalities are not used).
       validation/manual_checked_vs_mb_review.csv (classification of the 129 disagreements, read-only) and
       archive/nationality_review_docs_pre/nationality_comparison.md (the report before the classification was added).
Writes exactly one file: out/bias_chapter/nationality_comparison.md (--out writes elsewhere for a test).
All checks run before the file is written. Apart from the added parts, the script fingerprint, the run time and
the wording of the 200-row cap in the opening line (CAP_OLD -> CAP_NEW, agreed by the user on 2026-11-18),
the report must stay line by line identical to the archived report.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

from bias_data_provenance import MANUAL_TABLE, load_tsv, sha8
from bias_giantmidi_corpus import connect_manual, load_split, piece_list
from bias_unmatched_check import NATIONALITY_MAP, md_table, pct
from stage1_composer_alignment import is_excluded

BASE_DIR = Path(__file__).resolve().parent
STAGE1 = BASE_DIR / "out" / "stage1_composer"
OLD_MASTER = BASE_DIR / "out" / "stage3_composer" / "composer_master.csv"
NEW_MASTER = BASE_DIR / "out" / "stage3_composer_authors2022" / "composer_master.csv"
NEW_REPORT = BASE_DIR / "out" / "stage3_composer_authors2022" / "composer_master_report.md"
RAW_MANUAL = BASE_DIR / "raw" / "composers_manually_checked.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "nationality_comparison.md"
REVIEW = BASE_DIR / "validation" / "manual_checked_vs_mb_review.csv"
OLD_REPORT = BASE_DIR / "archive" / "nationality_review_docs_pre" / "nationality_comparison.md"

OLD_REPORT_SHA = "6ccbddef"
EXPECTED_NAT_DEN = {"IMSLP": 2700, "MAESTRO": 44, "repro": 7234, "manual": 1525}
REVIEW_COLUMNS = ["composer_name", "manual_nationality", "mb_nationality_approx", "category", "confidence",
                  "era_entity", "modern_location", "follows_principle", "note"]
HISTORY = "历史疆域"
EXPECTED_CATEGORY = {"错误": 18, "移民或出生地": 67, HISTORY: 31, "可能不是同一个人": 4, "存疑": 9}
EXPECTED_ERROR_CONFIDENCE = {"高": 9, "中": 9}
EXPECTED_FOLLOWS = {"MB": 11, "人工核对表": 6, "两边都行": 10, "两边都不对": 4}
EXPECTED_NOT_VERBATIM = {"climbed": 78, "blank": 5}
REVIEW_ORIGIN = ("聊天里的 Claude 凭曲目知识起草，没有逐个查证，用户还没逐条确认；其中 Charles Collin 一行是用户查证过的。")
PRINCIPLE = ("国籍以作曲家主要创作时期所属的国家或政治文化实体为准，不按后来的国界改写（包括后来被吞并、占领的情况）；可以加注今天的位置。"
             "nationality_approx 是这条原则的近似，基本照 MB 的 area 记：area 是国家或保留的 9 个 Subdivision 的原样照抄，"
             "是城市或其他行政区的上溯到今天所属的国家（78 位），area 是 Europe 的留空（5 位）。"
             "MB 有时按今天的国界记，例如 Wilhelm Posse 记 Poland、August Heinrich von Weyrauch 记 Latvia、Sergei Bortkiewicz 记 Ukraine"
             "（见 out/bias_chapter/nationality_comparison.md 附录 A）；上溯这一步同样按今天的国家归，"
             "例如 Paolo Aretino（1508-1584）的 area 是 Venezia，nationality_approx 记 Italy。")
FINGERPRINT = re.compile(r"SHA-256 前 8 位 \*\*[0-9a-f]{8}\*\*；运行时间 \d{4}-\d{2}-\d{2} \d{2}:\d{2}")
CAP_OLD = "复现表每人最多 200 行（IMSLP 人机验证页造成，不是作者的方法），所以复现表按作曲家数用"
CAP_NEW = ("复现表每人最多 200 行，不是作者的方法。原因最可能是翻页请求被 IMSLP 的人机验证页挡住：最后一次翻页留下的 _tmp.html 是直接证据，"
           "其余翻页是推断（out/bias_chapter/data_provenance.md 第 6.1 节）。所以复现表按作曲家数用")

MANUAL_SHA = "4841903e"
EXPECTED_REPRO = {"keys": 27386, "usable": 7878, "usable_rows": 125674, "rows": 212614, "capped": 88}
EXPECTED_MANUAL_CATS = {"not_connected": 1, "no_mb": 1201, "no_nat": 59, "unknown": 70, "outside": 27, "agree": 1299, "disagree": 129}
EMPTY, UNMATCHED, TOTAL = "配上了但没有国籍", "没配上 MB", "合计（分母）"
LABELS = {"IMSLP": "IMSLP", "MAESTRO": "MAESTRO", "repro": "GiantMIDI 候选表（2026 年复现）", "manual": "GiantMIDI 作者人工核对的作曲家表"}


def stop(message: str) -> None:
    raise SystemExit("停止：" + message)


def check(condition: bool, message: str) -> None:
    if not condition:
        stop(message)


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def source_frame(map_path: Path, master: pd.DataFrame) -> pd.DataFrame:
    """One row per source key without the non-person keys: usable, mb_gid, nationality_approx."""
    m = read(map_path)
    m = m[m["method"] != "excluded_non_person"].copy()
    m["n"] = m["n_rows"].astype(int)
    m["usable"] = m["usable_for_corpus"] == "yes"
    check(m.loc[m["usable"], "mb_gid"].isin(master.index).all(), f"{map_path.name} 有 usable 的 mb_gid 不在总表里")
    m["nat"] = [master.at[g, "nationality_approx"] if u else "" for g, u in zip(m["mb_gid"], m["usable"])]
    return m


def tally(frame: pd.DataFrame, weight: str | None) -> dict[str, int]:
    """nationality -> number of keys (weight None) or rows; plus the EMPTY, UNMATCHED and TOTAL lines."""
    w = pd.Series(1, index=frame.index) if weight is None else frame[weight]
    usable = frame["usable"]
    out: dict[str, int] = {nat: int(v) for nat, v in w[usable & (frame["nat"] != "")].groupby(frame["nat"]).sum().items()}
    out[EMPTY] = int(w[usable & (frame["nat"] == "")].sum())
    out[UNMATCHED] = int(w[~usable].sum())
    out[TOTAL] = int(w.sum())
    check(sum(v for k, v in out.items() if k != TOTAL) == out[TOTAL], "分布表的合计和分母不一致")
    return out


def report_section3() -> dict[str, dict[str, int]]:
    """Section 3 of out/stage3_composer_authors2022/composer_master_report.md, column -> line -> number."""
    text = NEW_REPORT.read_text(encoding="utf-8").split("## 3. 按 nationality_approx 的分布", 1)[1].split("## 4. ", 1)[0]
    lines = [ln for ln in text.splitlines() if ln.startswith("| ")]
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    out: dict[str, dict[str, int]] = {c: {} for c in header[1:]}
    for ln in lines[1:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        for col, cell in zip(header[1:], cells[1:]):
            out[col][cells[0]] = int(re.match(r"[\d,]+", cell).group(0).replace(",", ""))
    return out


def same_counts(mine: dict[str, int], theirs: dict[str, int]) -> list[str]:
    return [k for k in sorted(set(mine) | set(theirs)) if mine.get(k, 0) != theirs.get(k, 0)]


def load_review(disagree: list[dict]) -> pd.DataFrame:
    """The classification table, checked row by row against the 129 disagreements; indexed by composer_name."""
    check(REVIEW.read_bytes()[:3] == b"\xef\xbb\xbf", "分类表不是 utf-8-sig")
    rev = read(REVIEW)
    check(list(rev.columns) == REVIEW_COLUMNS, f"分类表的列是 {list(rev.columns)}")
    check(len(rev) == 129 and rev["composer_name"].is_unique, f"分类表 {len(rev)} 行，或名字有重复")
    rev = rev.set_index("composer_name", drop=False)
    names = {d["composer_name"] for d in disagree}
    check(set(rev.index) == names, f"分类表和附录 A 的名字不是一一对应：{sorted(set(rev.index) ^ names)}")
    for d in disagree:
        row = rev.loc[d["composer_name"]]
        check(row["manual_nationality"] == d["nationality"] and row["mb_nationality_approx"] == d["nat"],
              f"{d['composer_name']} 的国籍和附录 A 不同")
    check(dict(Counter(rev["category"])) == EXPECTED_CATEGORY, f"category 计数 {dict(Counter(rev['category']))}")
    errors = rev[rev["category"] == "错误"]
    check(dict(Counter(errors["confidence"])) == EXPECTED_ERROR_CONFIDENCE, f"错误的 confidence 计数 {dict(Counter(errors['confidence']))}")
    for col in ("era_entity", "modern_location", "follows_principle"):
        check(((rev[col] != "") == (rev["category"] == HISTORY)).all(), f"{col} 不是只在历史疆域的行有值")
    follows = dict(Counter(rev.loc[rev["category"] == HISTORY, "follows_principle"]))
    check(follows == EXPECTED_FOLLOWS, f"follows_principle 计数 {follows}")
    return rev


def check_principle(master: pd.DataFrame, rev: pd.DataFrame) -> None:
    """Every number and example quoted in PRINCIPLE, against composer_master.csv and the classification table."""
    differs = master[master["nationality_approx"] != master["mb_area"]]
    blank = differs[differs["nationality_approx"] == ""]
    found = {"climbed": len(differs) - len(blank), "blank": len(blank)}
    check(found == EXPECTED_NOT_VERBATIM and set(blank["mb_area"]) == {"Europe"}, f"nationality_approx 和 mb_area 不同的人数 {found}")
    for name, nat in (("Wilhelm Posse", "Poland"), ("August Heinrich von Weyrauch", "Latvia"), ("Sergei Bortkiewicz", "Ukraine")):
        check(rev.at[name, "mb_nationality_approx"] == nat, f"{name} 的 MB 国家不是 {nat}")
    hit = master[master["mb_name_latin"] == "Paolo Aretino"]
    check(len(hit) == 1 and hit.iloc[0][["mb_birth_year", "mb_death_year", "mb_area", "nationality_approx"]].tolist() == ["1508", "1584", "Venezia", "Italy"],
          "Paolo Aretino 的记录和原则里写的不同")


def check_same_as_old(old_view: str) -> int:
    """The report without the added parts must equal the archived report, except the fingerprint and the run time."""
    check(sha8(OLD_REPORT) == OLD_REPORT_SHA, f"备份的旧报告指纹不是 {OLD_REPORT_SHA}")
    old_lines = OLD_REPORT.read_text(encoding="utf-8").split("\n")
    new_lines = old_view.split("\n")
    check(len(old_lines) == len(new_lines), f"去掉新加的部分后 {len(new_lines)} 行，旧报告 {len(old_lines)} 行")
    for no, (old, new) in enumerate(zip(old_lines, new_lines), 1):
        check(FINGERPRINT.sub("", old) == FINGERPRINT.sub("", new), f"第 {no} 行和旧报告不同：{old[:80]} / {new[:80]}")
    return len(old_lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    script_sha = sha8(Path(__file__))

    # ---- inputs
    check(sha8(RAW_MANUAL) == MANUAL_SHA and RAW_MANUAL.read_bytes() == MANUAL_TABLE.read_bytes(),
          "raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的那份不是逐字节相同")
    old_master = read(OLD_MASTER).set_index("mb_gid")
    new_master = read(NEW_MASTER).set_index("mb_gid")
    frames = {"IMSLP": source_frame(STAGE1 / "composer_map_imslp.csv", old_master),
              "MAESTRO": source_frame(STAGE1 / "composer_map_maestro.csv", old_master),
              "repro": source_frame(STAGE1 / "composer_map_giantmidi.csv", old_master)}
    repro_all = read(STAGE1 / "composer_map_giantmidi.csv")
    capped_all = repro_all[repro_all["n_rows"].astype(int) == 200]
    capped_ex = capped_all[capped_all["method"] == "excluded_non_person"]
    check(len(capped_all) == EXPECTED_REPRO["capped"], f"复现表恰好 200 行的 key 是 {len(capped_all)} 个，预期 88")
    check((repro_all["n_rows"].astype(int) <= 200).all(), "复现表有超过 200 行的 key")

    authors = read(STAGE1 / "composer_map_giantmidi_authors2022.csv").set_index("source_key", drop=False)
    manual = load_tsv(RAW_MANUAL, encoding="utf-8-sig").apply(lambda s: s.str.strip())
    check(list(manual.columns) == ["composer_name", "nationality", "birth", "death"] and len(manual) == 2786, "人工核对表的列或行数不对")
    bridge_keys = sorted(set(piece_list(load_split())["key"]))
    check(len(bridge_keys) == 2786, "名字连接用的 key 不是 2,786 个")
    conn, steps = connect_manual(bridge_keys, manual)
    check(len(conn) == 2785 and steps == {"step1": 2779, "step2": 6}, f"名字连接结果 {len(conn)}、{steps}，预期 2,785（2,779 + 6）")
    unconnected = [n for n in manual["composer_name"] if n not in conn]
    check(unconnected == ["British"], f"没连上的名字是 {unconnected}，预期只有 British")
    left_keys = sorted(set(bridge_keys) - set(conn.values()))
    check(left_keys == ["Anderson, George"], f"没连上的 key 是 {left_keys}")

    # ---- manual table joined to MB through the authors' map (bridge only)
    rows = []
    for rec in manual.to_dict("records"):
        key = conn.get(rec["composer_name"], "")
        a = authors.loc[key] if key else None
        usable = bool(key) and a["usable_for_corpus"] == "yes"
        gid = a["mb_gid"] if usable else ""
        rows.append({**rec, "source_key": key, "excluded": bool(key) and is_excluded(key), "usable": usable, "mb_gid": gid,
                     "nat": new_master.at[gid, "nationality_approx"] if usable else ""})
    man_all = pd.DataFrame(rows)
    removed = man_all[man_all["excluded"]]
    check(not removed["usable"].any(), "被排除的非人名 key 里有 usable 的")
    frames["manual"] = man_all[~man_all["excluded"]].copy()

    keys_tally = {s: tally(f, None) for s, f in frames.items()}
    rows_tally = {s: tally(frames[s], "n") for s in ("IMSLP", "MAESTRO", "repro")}

    # ---- self-checks
    sec3 = report_section3()
    for s in ("IMSLP", "MAESTRO"):
        bad = same_counts(keys_tally[s], sec3[f"{s} 作曲家"])
        check(not bad, f"{s} 的作曲家列和报告第 3 节不同：{bad}")
        bad = same_counts(rows_tally[s], sec3[f"{s} 行"])
        check(not bad, f"{s} 的行数列和报告第 3 节不同：{bad}")
    r = frames["repro"]
    check(len(r) == EXPECTED_REPRO["keys"] and int(r["usable"].sum()) == EXPECTED_REPRO["usable"],
          f"复现表 {len(r):,} 个 key、usable {int(r['usable'].sum()):,} 个，预期 27,386、7,878")
    check(int(r["n"].sum()) == EXPECTED_REPRO["rows"] and int(r.loc[r["usable"], "n"].sum()) == EXPECTED_REPRO["usable_rows"], "复现表的行数和旧总表不同")
    manual_diff = same_counts(keys_tally["manual"], sec3["曲目清单 作曲家"])
    anderson_usable = authors.at["Anderson, George", "usable_for_corpus"] == "yes"
    check(not anderson_usable, "Anderson, George 配上了 MB，和探查时不同")
    check(not manual_diff, f"人工核对表这一列和报告第 3 节的曲目清单作曲家列不同：{manual_diff}")
    check(keys_tally["manual"][TOTAL] == 2783, f"人工核对表的分母是 {keys_tally['manual'][TOTAL]}，预期 2,783")

    # ---- manual vs MB (the categories of composer_master_report.md section 5)
    strict = {k: v[0] for k, v in NATIONALITY_MAP.items()}
    cats: Counter = Counter()
    disagree = []
    for rec in man_all.to_dict("records"):
        if not rec["source_key"]:
            cats["not_connected"] += 1
        elif not rec["usable"]:
            cats["no_mb"] += 1
        elif rec["nat"] == "":
            cats["no_nat"] += 1
        elif rec["nationality"] == "unknown":
            cats["unknown"] += 1
        elif rec["nationality"] not in strict:
            cats["outside"] += 1
        elif rec["nat"] in strict[rec["nationality"]]:
            cats["agree"] += 1
        else:
            cats["disagree"] += 1
            disagree.append(rec)
    check(dict(cats) == EXPECTED_MANUAL_CATS, f"人工核对表和 MB 的比较结果 {dict(cats)}，和报告第 5 节不同")

    # ---- classification of the disagreements, and the table of composers with a nationality
    review = load_review(disagree)
    check_principle(old_master.reset_index(), review)
    nat_den = {s: keys_tally[s][TOTAL] - keys_tally[s][EMPTY] - keys_tally[s][UNMATCHED] for s in LABELS}
    check(nat_den == EXPECTED_NAT_DEN, f"只算有国籍的分母 {nat_den}，预期 {EXPECTED_NAT_DEN}")

    # ---- overlap by mb_gid
    gid_sets = {s: set(f.loc[f["usable"], "mb_gid"]) for s, f in frames.items()}
    M = gid_sets["manual"]
    repro_by_key = repro_all.set_index("source_key")
    m_usable = frames["manual"][frames["manual"]["usable"]]
    missing = m_usable[~m_usable["mb_gid"].isin(gid_sets["repro"])].copy()

    def status(key: str) -> str:
        if key not in repro_by_key.index:
            return "复现表里没有这个 key"
        row = repro_by_key.loc[key]
        if row["usable_for_corpus"] == "yes":
            return f"复现表有这个 key，配到另一位（{row['mb_name_latin']}）"
        return f"复现表有这个 key，没有 usable 的配对（{row['method']}）"

    missing["status"] = missing["source_key"].map(status)
    missing["mb_name"] = [new_master.at[g, "mb_name_latin"] for g in missing["mb_gid"]]
    missing["years"] = [f"{new_master.at[g, 'mb_birth_year']}-{new_master.at[g, 'mb_death_year']}" for g in missing["mb_gid"]]
    missing = missing.sort_values("source_key")

    r_u = r[r["usable"]].copy()
    r_u["in_manual"] = r_u["mb_gid"].isin(M)
    split_tally = {True: tally(r_u[r_u["in_manual"]], None), False: tally(r_u[~r_u["in_manual"]], None)}

    # ======================================================================= report
    L: list[str] = []
    w = L.append
    added: set[int] = set()  # positions in L that the archived report does not have
    before: dict[int, str] = {}  # position in L -> what the archived report has there

    def w_new(block: str) -> None:
        added.add(len(L))
        L.append(block)

    w("# 论文用的国籍对比表")
    w("")
    opening = ("**服务于用途 A（语料库偏差分析）。** 依据用户 2026-11-18 下午的决定：论文里 GiantMIDI 这一侧只用两样，"
               "**GiantMIDI 候选表（2026 年复现）**（raw/full_music_pieces.tsv）和 **GiantMIDI 作者人工核对的作曲家表**（raw/composers_manually_checked.csv）。"
               f"作者候选表（2022）和 YouTube 匹配表不作为论文数字的来源。{CAP_NEW}，按行数的数字只作参考。")
    check(opening.count(CAP_NEW) == 1, "开头那行的 200 行上限措辞不是恰好一处")
    before[len(L)] = opening.replace(CAP_NEW, CAP_OLD)  # the only wording allowed to differ from the archived report
    w(opening)
    w("")
    w(f"- 脚本：bias_nationality_comparison.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。只读现有输出，没有连数据库。")
    w("- 国籍是 MB 的 nationality_approx（阶段 3 的规则），只用 usable_for_corpus = yes 的配对。作曲家按来源的 key 计数，和现有报告一致。")
    w(f"- raw/composers_manually_checked.csv 和 GiantMIDI 文件夹里的 resources/composers_manually_checked.csv 逐字节相同（SHA-256 前 8 位 {MANUAL_SHA}）[已核对]。")
    w("")
    w("## 0. 自检（对不上脚本会停）")
    w("")
    w(md_table(["检查", "结果"], [
        ["IMSLP、MAESTRO 的作曲家数和行数，和 composer_master_report.md 第 3 节逐行相同", "相同"],
        ["复现表的分母和 usable", f"{len(r):,} 个 key，usable {int(r['usable'].sum()):,} 个（预期 27,386、7,878）"],
        ["人工核对表这一列，和那份报告第 3 节\"曲目清单 作曲家\"一列", f"逐行完全相同，分母 {keys_tally['manual'][TOTAL]:,}"],
        ["人工核对表和 MB 的比较，和那份报告第 5 节", f"一致 {cats['agree']:,}、不一致 {cats['disagree']}，相同"],
    ]))
    w("")
    w_new("### 0.1 加分类时新加的自检")
    w_new("")
    w_new(md_table(["检查", "结果"], [
        ["只算有国籍的分母", "；".join(f"{LABELS[s]} {nat_den[s]:,}" for s in LABELS)],
        ["分类表的名字、人工核对表的国籍、MB 的国家，和附录 A", f"{len(review)} 行，一一对应，逐行相同"],
        ["category 和 follows_principle 的计数", "和预期相同（见第 6 节）"],
        ["era_entity、modern_location、follows_principle", f"只在\"{HISTORY}\"的 {EXPECTED_CATEGORY[HISTORY]} 行有值"],
        ["除了新加的部分、脚本指纹、运行时间和开头那行 200 行上限的措辞（用户 2026-11-18 同意改的），和加分类之前的报告（archive/nationality_review_docs_pre/nationality_comparison.md）", "逐行相同"],
    ]))
    w_new("")
    w("## 1. 人工核对表怎么连到 MB")
    w("")
    w(f"1. 名字到 key：沿用 out/bias_chapter/giantmidi_corpus.md 第 6.2 节的连接（bias_giantmidi_corpus.py 的 connect_manual），{len(manual):,} 个名字连上 **{len(conn):,}** 个（第 1 步 {steps['step1']:,}，第 2 步 {steps['step2']}）。")
    w("2. key 到 MB：用 out/stage1_composer/composer_map_giantmidi_authors2022.csv 的配对。作者候选表在这里只当名字到 MB 的桥，不用它的作品和国籍。")
    w(f"3. 非人名：按连上的 key 用阶段 1 的 is_excluded 去掉 **{len(removed)}** 个，所以分母是 {len(manual):,} - {len(removed)} = **{keys_tally['manual'][TOTAL]:,}**：")
    w("")
    w(md_table(["人工核对表的名字", "连上的 key", "nationality"], removed[["composer_name", "source_key", "nationality"]].values.tolist()))
    w("")
    w("4. 没连上的 1 行（名字栏写成 \"British\"）留在分母里，算\"没配上 MB\"。曲目清单这边对应的 key 可能是 Anderson, George [推测]，它本来也没配上 MB，所以两列完全相同。原文见附录 B。")
    w("")

    # ---- main table
    den = {s: keys_tally[s][TOTAL] for s in LABELS}
    w("## 2. 主表：按作曲家数")
    w("")
    w("分母（作曲家 key，排除非人名）：" + "；".join(f"{LABELS[s]} **{den[s]:,}**" for s in LABELS) + "。百分比都以各自的分母计算。"
      "排序按人工核对表的人数，其次按复现表的人数。\"没配上 MB\"包括 MB 里没有这个人、候选不唯一、alias 未核实。")
    w("")
    named = sorted({k for t in keys_tally.values() for k in t} - {EMPTY, UNMATCHED, TOTAL},
                   key=lambda k: (-keys_tally["manual"].get(k, 0), -keys_tally["repro"].get(k, 0), k))
    def cell(t: dict[str, int], k: str, d: int) -> str:
        return f"{t.get(k, 0):,}（{pct(t.get(k, 0), d)}）"
    table = [[k] + [cell(keys_tally[s], k, den[s]) for s in LABELS] for k in named + [EMPTY, UNMATCHED]]
    table.append([TOTAL] + [f"{den[s]:,}" for s in LABELS])
    w(md_table(["nationality_approx"] + [LABELS[s] for s in LABELS], table))
    w("")
    w("**读这张表要注意：** 百分比的分母包括没配上 MB 的作曲家，而各来源没配上的比例差别很大（"
      + "、".join(f"{LABELS[s]} {pct(keys_tally[s][UNMATCHED], den[s])}" for s in LABELS)
      + "）。所以不同来源之间同一个国家的百分比，差别有一部分来自配上 MB 的比例不同，不全是选曲偏差。")
    w_new("**这张表和 2.1 的表要一起看：** 主表的分母包括没配上 MB 的作曲家，2.1 只算配上 MB 且有国籍的作曲家。"
          "2.1 的百分比不受各来源没配上比例的直接影响，但它只代表配上 MB 的作曲家：没配上的作曲家国籍可能不同，不能当作各来源全部作曲家的分布。")
    w("")
    w_new("### 2.1 只算有国籍的作曲家")
    w_new("")
    w_new("分母是各来源配上 MB 且 nationality_approx 有值的作曲家数：" + "；".join(f"{LABELS[s]} **{nat_den[s]:,}**" for s in LABELS)
          + "。百分比都以各自的分母计算，排序和主表相同。")
    w_new("")
    table = [[k] + [cell(keys_tally[s], k, nat_den[s]) for s in LABELS] for k in named]
    table.append(["合计（分母）"] + [f"{nat_den[s]:,}" for s in LABELS])
    w_new(md_table(["nationality_approx"] + [LABELS[s] for s in LABELS], table))
    w_new("")

    # ---- rows table
    den_r = {s: rows_tally[s][TOTAL] for s in rows_tally}
    w("## 3. 副表：按行数（只作参考）")
    w("")
    w(f"**复现表有 {len(capped_all)} 位作曲家被截在 200 行（其中 {len(capped_ex)} 个是非人名的 key：{'、'.join(capped_ex['source_key'])}，不计入下表），所以复现表的行数是下限，"
      "不代表作曲家的曲目多寡。**（这 88 位恰好 200 行，其中 87 位的 IMSLP 缓存页上有下一页的链接，见 data_provenance.md 第 6.1 节。）人工核对表没有行数，不列。分母（行，排除非人名）：" + "；".join(f"{LABELS[s]} {den_r[s]:,}" for s in den_r) + "。")
    w("")
    named_r = sorted({k for t in rows_tally.values() for k in t} - {EMPTY, UNMATCHED, TOTAL}, key=lambda k: (-rows_tally["repro"].get(k, 0), k))
    table = [[k] + [cell(rows_tally[s], k, den_r[s]) for s in rows_tally] for k in named_r + [EMPTY, UNMATCHED]]
    table.append([TOTAL] + [f"{den_r[s]:,}" for s in rows_tally])
    w(md_table(["nationality_approx", "IMSLP 行", "MAESTRO 行", "复现表行（下限）"], table))
    w("")

    # ---- authors' own nationality
    counts = manual["nationality"].value_counts()
    primary = {k: v[0] for k, v in strict.items()}
    merged: Counter = Counter()
    for nat, c in counts.items():
        if nat in primary:
            merged[primary[nat]] += int(c)
    w("## 4. 作者自己写的国籍")
    w("")
    in_map = int(sum(c for n, c in counts.items() if n in primary))
    out_map = {n: int(c) for n, c in counts.items() if n not in primary and n != "unknown"}
    w(f"人工核对表 nationality 列原样计数，全部 {len(manual):,} 行（包括第 1 节去掉的 {len(removed)} 个非人名和名字栏写成 British 的那一行）。"
      "\"换成的国家\"用 out/bias_chapter/unmatched_check.md C.2 节的严格对照表，一个形容词对应几个地区时取第一个（例如 British 取 United Kingdom）；\"换成国家后的人数\"是换成这个国家的全部形容词的人数之和。")
    w("")
    table = []
    for nat, c in counts.items():
        if nat == "unknown":
            continue
        if nat in primary:
            table.append([nat, f"{int(c):,}", pct(int(c), len(manual)), primary[nat], f"{merged[primary[nat]]:,}"])
        else:
            table.append([nat, f"{int(c):,}", pct(int(c), len(manual)), "（对照表外）", ""])
    table.append(["unknown", f"{int(counts['unknown']):,}", pct(int(counts["unknown"]), len(manual)), "（单列）", ""])
    table.append(["合计", f"{len(manual):,}", "100.00%", "", ""])
    w(md_table(["nationality（原样）", "人数", "占比", "换成的国家", "换成国家后的人数"], table))
    w("")
    w(f"对照表内 {in_map:,} 人，对照表外 {sum(out_map.values()):,} 人（{len(out_map)} 种取值），unknown {int(counts['unknown']):,} 人。")
    w("")

    # ---- overlap
    w("## 5. 重叠（按 MB 作曲家 mb_gid）")
    w("")
    w("只算 usable 的配对，因为同一个人在不同年份的 key 拼写可能不同。**没配上 MB 的作曲家无法比较**："
      + "；".join(f"{LABELS[s]} {keys_tally[s][UNMATCHED]:,} 个 key" for s in ("IMSLP", "repro", "manual")) + "。")
    w("")
    table = []
    for s in ("IMSLP", "MAESTRO", "repro"):
        n_both = len(gid_sets[s] & M)
        table.append([LABELS[s], f"{len(gid_sets[s]):,}", f"{n_both:,}", pct(n_both, len(gid_sets[s]))])
    w(md_table(["来源", "usable 的 MB 作曲家", "其中在人工核对表里", "占比"], table))
    w("")
    n_m_r = len(M & gid_sets["repro"])
    w(f"人工核对表 usable 的 MB 作曲家 {len(M):,} 位：在复现表里 {n_m_r:,} 位（{pct(n_m_r, len(M))}），不在复现表里 **{len(M - gid_sets['repro'])}** 位，全部列在 5.2。")
    w("")
    w("### 5.1 主表里的复现表，按在不在人工核对表里拆开")
    w("")
    d_in, d_out = split_tally[True][TOTAL], split_tally[False][TOTAL]
    w(f"分母是复现表 usable 的 key（{len(r_u):,} 个）：在人工核对表里 **{d_in:,}** 个，不在 **{d_out:,}** 个。复现表没配上 MB 的 {keys_tally['repro'][UNMATCHED]:,} 个 key 判断不了在不在，单列一行，不计入这两列的分母。")
    w("")
    named_s = sorted((set(split_tally[True]) | set(split_tally[False])) - {EMPTY, UNMATCHED, TOTAL},
                     key=lambda k: (-split_tally[True].get(k, 0), -split_tally[False].get(k, 0), k))
    table = [[k, cell(split_tally[True], k, d_in), cell(split_tally[False], k, d_out)] for k in named_s + [EMPTY]]
    table.append([f"{TOTAL}", f"{d_in:,}", f"{d_out:,}"])
    table.append([f"（另）{UNMATCHED}，无法判断", f"{keys_tally['repro'][UNMATCHED]:,}", ""])
    w(md_table(["nationality_approx", "复现表：在人工核对表里", "复现表：不在人工核对表里"], table))
    w("")
    w(f"### 5.2 人工核对表 usable 的作曲家里，不在复现表里的 {len(missing)} 位（全部）")
    w("")
    w(md_table(["作者当年的 key", "人工核对表的名字", "MB 名字", "MB 生卒年", "复现表里的情况"],
               missing[["source_key", "composer_name", "mb_name", "years", "status"]].values.tolist()))
    w("")

    # ---- classification of the disagreements
    n_rev = len(review)
    w_new(f"## 6. 人工核对表和 MB 不一致的分类（附录 A 的 {n_rev} 位）")
    w_new("")
    w_new(f"**分类的来历：** validation/manual_checked_vs_mb_review.csv（SHA-256 前 8 位 {sha8(REVIEW)}）。{REVIEW_ORIGIN}")
    w_new("")
    w_new(f"**判断的原则（用户 2026-11-18 重申）：** {PRINCIPLE}")
    w_new("")
    w_new("### 6.1 按 category 计数")
    w_new("")
    table = []
    for cat, n in EXPECTED_CATEGORY.items():
        table.append([cat, n, pct(n, n_rev)])
        if cat == "错误":
            table += [[f"其中 confidence {c}", v, pct(v, n_rev)] for c, v in EXPECTED_ERROR_CONFIDENCE.items()]
    table.append(["合计", n_rev, "100.00%"])
    w_new(md_table(["category", "人数", f"占 {n_rev} 位的比例"], table))
    w_new("")
    n_hist = EXPECTED_CATEGORY[HISTORY]
    w_new(f"### 6.2 {HISTORY}（{n_hist} 位）")
    w_new("")
    order = {k: i for i, k in enumerate(EXPECTED_FOLLOWS)}
    hist = review[review["category"] == HISTORY].reset_index(drop=True)
    hist["o"] = hist["follows_principle"].map(order)
    hist = hist.sort_values(["o", "composer_name"])
    w_new(md_table(["名字", "人工核对表的国籍", "MB 的国家", "era_entity", "modern_location", "follows_principle", "note"],
                   hist[["composer_name", "manual_nationality", "mb_nationality_approx", "era_entity", "modern_location", "follows_principle", "note"]].values.tolist()))
    w_new("")
    w_new("按 follows_principle 计数：")
    w_new("")
    w_new(md_table(["follows_principle", "人数", f"占 {n_hist} 位的比例"],
                   [[k, v, pct(v, n_hist)] for k, v in EXPECTED_FOLLOWS.items()] + [["合计", n_hist, "100.00%"]]))
    w_new("")

    # ---- appendices
    disagree.sort(key=lambda d: (d["nat"], d["source_key"]))
    w(f"## 附录 A. 人工核对表和 MB 不一致的完整名单（{len(disagree)} 位）")
    w("")
    w("和 composer_master_report.md 第 5 节同一个口径（严格对照表）。按 MB 的国家排序，供逐个判断是错误还是移民；不一致不等于人工核对表错了。")
    w_new("最后三列 category、confidence、follows_principle 来自分类表，来历见第 6 节。")
    w("")
    head_a = ["MB 的 nationality_approx", "人工核对表的名字", "人工核对表的国籍", "人工核对表的生卒年", "MB 名字", "MB 生卒年"]
    rows_a = [[d["nat"], d["composer_name"], d["nationality"], f"{d['birth']}-{d['death']}", new_master.at[d["mb_gid"], "mb_name_latin"],
               f"{new_master.at[d['mb_gid'], 'mb_birth_year']}-{new_master.at[d['mb_gid'], 'mb_death_year']}"] for d in disagree]
    before[len(L)] = md_table(head_a, rows_a)
    w(md_table(head_a + ["category", "confidence", "follows_principle"],
               [row + review.loc[d["composer_name"], ["category", "confidence", "follows_principle"]].tolist() for row, d in zip(rows_a, disagree)]))
    w("")
    raw_lines = RAW_MANUAL.read_text(encoding="utf-8-sig").splitlines()
    hit = [(i, ln) for i, ln in enumerate(raw_lines, 1) if ln.split("\t")[0].strip() == "British"]
    check(len(hit) == 1, "名字栏写成 British 的行不是恰好 1 行")
    w("## 附录 B. 名字栏写成 \"British\" 的那一行（原文）")
    w("")
    w(f"raw/composers_manually_checked.csv 第 {hit[0][0]} 行（表头是第 1 行），tab 分隔：")
    w("")
    w("```")
    w(hit[0][1])
    w("```")
    w("")

    text = "\n".join(L) + "\n"
    old_view = "\n".join(before.get(i, block) for i, block in enumerate(L) if i not in added) + "\n"
    n_same = check_same_as_old(old_view)
    check("—" not in text, "报告里有 em dash")
    check(not re.search(r"\b1\d{3}\.0\b", text), "报告里有带 .0 的年份")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    check(args.out.read_text(encoding="utf-8") == text, "写出的文件和内容不同")
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")
    print("denominators", den, "usable gids", {s: len(v) for s, v in gid_sets.items()}, "missing from repro", len(missing))
    print("with nationality", nat_den, "lines identical to the archived report", n_same)


if __name__ == "__main__":
    main()
