"""Tenth round of table 7 (Purpose A, round v27, 2026-12-04): the confidence of Martin Lazare (row 12), low -> high, by the author.

Part apply changes the confidence of row 12 in validation/manual_checked_vs_mb_review_r3.csv, its English copy and
out/bias_chapter/giantmidi_error_side.csv, and in validation/en/table7_classification_sources.csv the class column of his current rows (lines
870 to 886, "error, low" -> "error, high") with one sentence in the notes of lines 870 and 879. Nothing else changes. It stops, with the files
put back, unless the files are those of round v26, the confidence counts are the expected ones and the source-support counts stay the same.
Part report writes out/checks/table7_sourcing_v10_2026-12-04.md (computed only); it is refused when that file exists.

Usage (from the project root): python out/checks/table7_round10_2026-12-04.py apply|report"""
import csv
import hashlib
import importlib.util
import sys
from collections import Counter
from pathlib import Path

ZH, EN = Path("validation/manual_checked_vs_mb_review_r3.csv"), Path("validation/en/manual_checked_vs_mb_review_r3.csv")
SIDE, SRC = Path("out/bias_chapter/giantmidi_error_side.csv"), Path("validation/en/table7_classification_sources.csv")
BEFORE = {ZH: "15d13127", EN: "a6d15a86", SIDE: "51301369", SRC: "a96d0456"}
OUT = Path("out/checks/table7_sourcing_v10_2026-12-04.md")
NOTE = " Confidence changed from low to high by the author on 2026-12-04, after the printed source Parent 1907 had been checked against the scan images."


def sha8(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:8]


def rows_of(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))


def counts():
    spec = importlib.util.spec_from_file_location("round4", "out/checks/table7_round4_2026-11-30.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    src, cls = rows_of(SRC), {str(i): r for i, r in enumerate(rows_of(EN), 2)}
    st, sd = m.status_by_row(src, ZH.as_posix()), m.status_by_row(src, SIDE.as_posix())
    return (Counter(r["confidence"] for r in cls.values()), Counter(r["confidence"] for r in cls.values() if r["category"] == "error"), Counter(st.values()),
            Counter(st[i] for i, r in cls.items() if r["category"] == "error"), Counter(sd.values()), cls, st)


def apply():
    for p, h in BEFORE.items():
        assert sha8(p) == h, f"refused: {p} is not the one of round v26"
    raw = {p: p.read_bytes() for p in BEFORE}
    b_all = counts()[0]
    for p, a, b in ((ZH, "Martín Lazare,French,Belgium,错误,低,", "Martín Lazare,French,Belgium,错误,高,"), (EN, "Martín Lazare,French,Belgium,error,low,", "Martín Lazare,French,Belgium,error,high,"),
                    (SIDE, "Martín Lazare,French,Belgium,low,", "Martín Lazare,French,Belgium,high,")):
        assert raw[p].count(a.encode("utf-8")) == 1, p
        p.write_bytes(raw[p].replace(a.encode("utf-8"), b.encode("utf-8")))
    lines = raw[SRC].split(b"\r\n")
    for ln in range(870, 887):
        a = 'Martín Lazare,"error, low",'.encode("utf-8")
        assert lines[ln - 1].count(a) == 1, ln
        lines[ln - 1] = lines[ln - 1].replace(a, 'Martín Lazare,"error, high",'.encode("utf-8"))
        if ln in (870, 879):
            assert lines[ln - 1].endswith(b'BSG_8QSUP1226_2."'), ln
            lines[ln - 1] = lines[ln - 1][:-1] + NOTE.encode("utf-8") + b'"'
    SRC.write_bytes(b"\r\n".join(lines))
    c = counts()
    ok = (dict(c[1]) == {"high": 14, "medium": 3} and c[0]["high"] == b_all["high"] + 1 and c[0]["low"] == b_all["low"] - 1 and c[0]["medium"] == b_all["medium"] and sum(c[0].values()) == 130
          and dict(c[2]) == {"supported": 82, "partly supported": 48} and dict(c[3]) == dict(c[4]) == {"supported": 7, "partly supported": 10})
    if not ok:
        for p, b in raw.items():
            p.write_bytes(b)
        raise SystemExit(f"refused: counts {c[:5]}; the files were put back")
    print("confidence, 130 rows: before", dict(b_all), "after", dict(c[0]), "| error rows", dict(c[1]))
    for p in BEFORE:
        print(p.as_posix(), "now", sha8(p))


def report():
    if OUT.exists():
        raise SystemExit(f"refused: {OUT} exists")
    c = counts()
    cls = c[5]
    if next(r for r in cls.values() if r["composer_name"] == "Martín Lazare")["confidence"] != "high":
        raise SystemExit("refused: the table is not the one of the tenth round")
    order = ["supported", "partly supported", "contradicted", "unsourced"]
    L = ["# Table 7, tenth round (2026-12-04): confidence of Martín Lazare", "",
         "Purpose A. Written by `out/checks/table7_round10_2026-12-04.py report`; computed only. The confidence of row 12 (Martín Lazare) was changed from low to high by the author on 2026-12-04, after the printed source "
         "(Parent 1907) had been checked against the scan images. No class, reason or source-support status changed.", "",
         "| List | Rows | Supported | Partly supported | Contradicted | Unsourced |", "|---|---|---|---|---|---|"]
    for name, x in (("classification", c[2]), ("classification, rows of class error", c[3]), ("GiantMIDI-side errors", c[4])):
        L.append(f"| {name} | {sum(x.values())} | " + " | ".join(str(x[k]) for k in order) + " |")
    L += ["", "| Class | Rows | high | medium | low | Supported only | Supported or partly supported |", "|---|---|---|---|---|---|---|"]
    for k in ["error", "emigration or birthplace", "historical territory", "possibly a different person", "uncertain"]:
        rs = {i: r for i, r in cls.items() if r["category"] == k}
        x = Counter(r["confidence"] for r in rs.values())
        L.append(f"| {k} | {len(rs)} | {x['high']} | {x['medium']} | {x['low']} | {sum(c[6][i] == 'supported' for i in rs)} | {sum(c[6][i] in ('supported', 'partly supported') for i in rs)} |")
    L.append(f"| total | 130 | {c[0]['high']} | {c[0]['medium']} | {c[0]['low']} | {c[2]['supported']} | {c[2]['supported'] + c[2]['partly supported']} |")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L[9:]))


if __name__ == "__main__":
    {"apply": apply, "report": report}[sys.argv[1]]()
