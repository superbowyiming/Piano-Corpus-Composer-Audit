"""Draw the figures in results/figures/ from the tables in results/ (purpose A: conference presentation and GitHub).

Reads results/table*.csv and, for the caption of figure 9, validation/en/table7_classification_sources.csv
(2026-11-30, with the rows of the second and third rounds); writes PNG (200 dpi) and SVG files to results/figures/. No network, no database.
Needs matplotlib. On this machine run it with the miniconda base interpreter:
    C:\\Users\\Symin\\miniconda3\\python.exe make_results_figures.py
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize  # noqa: E402
from matplotlib.gridspec import GridSpec  # noqa: E402

BASE = Path(__file__).resolve().parent
RES = BASE / "results"
FIG = RES / "figures"

COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
REGIONS = ["Europe", "Northern America", "Latin America and the Caribbean", "Asia", "Africa", "Oceania"]
REGION_COLOR = dict(zip(REGIONS, COLORS))
TEXT, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
CORPORA = ["GiantMIDI-Piano composer list", "PBSCR 100-composer list", "MAESTRO", "SMD", "MAPS (MUS subset)"]
REF = "IMSLP solo piano list"
REF_LABEL = "IMSLP solo piano list (reference)"
NEITHER_GREY = "#c2c2c2"
MIN_EXPECTED = 5  # fig10: cells whose expected count is below this are not coloured (2026-11-26)
FIG4_TOP = 10
OUTSIDE_GAP = 0.35  # fig10: extra space before the "outside Europe" column  # fig4: top 10 plus every country tied with the 10th (2026-11-26)
SOURCE_LABEL = {"musicbrainz_only": "MusicBrainz only", "imslp_category_only": "IMSLP categories only", "merged": "Merged"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": TEXT, "axes.labelcolor": TEXT,
    "axes.edgecolor": "#bfbfbf", "xtick.color": MUTED, "ytick.color": TEXT, "axes.titlecolor": TEXT,
    "svg.fonttype": "none",
})


def stop(msg: str) -> None:
    print("STOP: " + msg)
    sys.exit(1)


def read(name: str) -> list[dict]:
    with open(RES / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def f(x: str) -> float:
    return float(x) if x != "" else 0.0


def display(name: str) -> str:
    return REF_LABEL if name == REF else name


def table7_sourcing(n_rows: int) -> dict[str, int]:
    """Rows of the classification behind table 7 by status, from validation/en/table7_classification_sources.csv.

    The rows appended in the second and third rounds (2026-11-30) replace earlier ones: "Recheck of line N" and "City to
    country for line N" replace the support of line N (the last such row counts), and "Author correction ...; replaces line N" replaces the fact of line N (an "added fact" is a new fact).
    Supported: every fact yes; contradicted: any fact no; partly supported: every key fact yes or partial; unsourced:
    the rest. The same rule as external/sources_2026-11-30_table7b/scripts/build_sources_v2.py."""
    import re
    path = BASE / "validation" / "en" / "table7_classification_sources.csv"
    base: dict[int, dict] = {}
    rech: dict[int, dict] = {}
    repl: set[int] = set()
    corr: list[dict] = []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            if r["source_table"] != "validation/manual_checked_vs_mb_review_r3.csv":
                continue
            m = re.match(r"(?:Recheck of line|City to country for line) (\d+)", r["notes"])  # the last row for a line counts
            c = re.match(r"Author correction, [^;]*; (replaces line (\d+)|added fact)", r["notes"])
            if m:
                rech[int(m.group(1))] = r
            elif c:
                if c.group(2):
                    repl.add(int(c.group(2)))
                corr.append(r)
            else:
                base[ln] = r
    rows: dict[str, list[dict]] = {}
    for ln, r in base.items():
        if ln not in repl:
            rows.setdefault(r["row"], []).append(rech.get(ln, r))
    for r in corr:
        rows.setdefault(r["row"], []).append(r)
    if len(rows) != n_rows:
        stop(f"table7 sources: {len(rows)} rows, table 7 has {n_rows}")
    out = {"supported": 0, "partly supported": 0, "contradicted": 0, "unsourced": 0}
    for facts in rows.values():
        s = [r["supports_judgement"] for r in facts]
        key = [r["supports_judgement"] for r in facts if "Key fact." in r["notes"]]
        if not key:
            stop("table7 sources: a row without a key fact")
        if "no" in s:
            out["contradicted"] += 1
        elif all(x == "yes" for x in s):
            out["supported"] += 1
        elif all(x in ("yes", "partial") for x in key):
            out["partly supported"] += 1
        else:
            out["unsourced"] += 1
    return out


def order_with_gap() -> list[str | None]:
    """Five corpora, an empty slot, then the reference."""
    return CORPORA + [None, REF]


def header(fig, title: str, subtitle: str, source: str) -> None:
    fig.text(0.01, 0.985, title, ha="left", va="top", fontsize=14, fontweight="bold", color=TEXT)
    fig.text(0.01, 0.935, subtitle, ha="left", va="top", fontsize=9.5, color=MUTED, wrap=True)
    fig.text(0.01, 0.012, f"Source: {source}", ha="left", va="bottom", fontsize=8, color=MUTED)


def style(ax, grid_axis: str = "x") -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, stem: str) -> None:
    for ext in ("png", "svg"):
        kw = {"dpi": 200} if ext == "png" else {}
        fig.savefig(FIG / f"{stem}.{ext}", **kw)
    plt.close(fig)
    print(f"wrote results/figures/{stem}.png and .svg")


def pct_text(v: float) -> str:
    return f"{v:.1f}%"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    FIG.mkdir(exist_ok=True)
    t2, t3, t4, t5, t6, t7 = (read(f"table{i}_{n}.csv") for i, n in
                              ((2, "nationality"), (3, "matching_by_works"), (4, "brazilian_composers"), (5, "birth_years"),
                               (6, "pbscr_selection"), (7, "giantmidi_errors")))
    t8, t9, t10 = read("table8_regions.csv"), read("table9_pbscr100.csv"), read("table10_representation.csv")
    reg = {(r["list"], r["nationality_source"], r["region"]): r for r in t8}
    for name in CORPORA + [REF]:
        if (name, "merged", "Europe") not in reg:
            stop(f"table8 has no rows for {name}")

    def counts(name: str, src: str) -> tuple[int, int]:
        r = reg[(name, src, "Europe")]
        return int(r["composers_with_nationality"]), int(r["composers_total"])

    slots = order_with_gap()
    ypos = {name: i for i, name in enumerate(slots) if name}

    # ---------------- fig1: coverage ----------------
    fig, ax = plt.subplots(figsize=(11, 4.8))
    fig.subplots_adjust(left=0.30, right=0.80, top=0.74, bottom=0.17)
    parts = ["with a MusicBrainz nationality", "only an IMSLP nationality category", "neither"]
    PART_COLORS = [COLORS[0], COLORS[1], NEITHER_GREY]  # "neither" in light grey (2026-11-26)
    for name, y in ypos.items():
        mb, total = counts(name, "musicbrainz_only")
        merged, _ = counts(name, "merged")
        vals = [mb / total * 100, (merged - mb) / total * 100, (total - merged) / total * 100]
        left = 0.0
        for k, v in enumerate(vals):
            ax.barh(y, v, left=left, color=PART_COLORS[k], height=0.7, label=parts[k] if name == CORPORA[0] else None)
            left += v
        if vals[0] >= 9:
            ax.text(vals[0] / 2, y, pct_text(vals[0]), ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax.text(101.5, y, f"{pct_text(vals[0] + vals[1])} with a nationality", ha="left", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(list(ypos.values()), [f"{display(n)}  (n = {counts(n, 'merged')[1]:,})" for n in ypos])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of all composers in the list (%)", color=MUTED)
    ax.invert_yaxis()
    style(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, frameon=False, fontsize=9)
    header(fig, "Nationality coverage by corpus",
           "Share of composers with a MusicBrainz nationality, with only an IMSLP nationality category, or with neither. "
           "n = all composers in the list.", "results/table8_regions.csv")
    save(fig, "fig1_coverage")

    # ---------------- fig2: regions by corpus ----------------
    fig, ax = plt.subplots(figsize=(11, 4.8))
    fig.subplots_adjust(left=0.30, right=0.86, top=0.72, bottom=0.17)
    for name, y in ypos.items():
        left = 0.0
        for k, rg in enumerate(REGIONS):
            v = f(reg[(name, "merged", rg)]["percent"])
            ax.barh(y, v, left=left, color=REGION_COLOR[rg], height=0.7, label=rg if name == CORPORA[0] else None)
            left += v
        out = f(reg[(name, "merged", "outside Europe")]["percent"])
        ax.text(101.5, y, f"outside Europe {pct_text(out)}", ha="left", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(list(ypos.values()), [f"{display(n)}  {counts(n, 'merged')[0]:,} / {counts(n, 'merged')[1]:,}" for n in ypos])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of composers with a nationality (%)", color=MUTED)
    ax.invert_yaxis()
    style(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, frameon=False, fontsize=9)
    header(fig, "World regions of composers by corpus",
           "Merged nationality (MusicBrainz, otherwise IMSLP nationality category), grouped into UN M49 regions. "
           "Left: composers with a nationality / all composers.", "results/table8_regions.csv")
    save(fig, "fig2_regions_by_corpus")

    # ---------------- fig3: regions by nationality source ----------------
    srcs = ["musicbrainz_only", "imslp_category_only", "merged"]
    fig, ax = plt.subplots(figsize=(11.5, 8.2))
    fig.subplots_adjust(left=0.40, right=0.97, top=0.83, bottom=0.09)
    yt, yl, step = [], [], 0.0
    for slot in slots:
        if slot is None:
            step += 0.8
            continue
        ax.text(-0.01, step - 0.3, display(slot), transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=9.5, fontweight="bold", color=TEXT)
        for s in srcs:
            has, total = counts(slot, s)
            left = 0.0
            for rg in REGIONS:
                v = f(reg[(slot, s, rg)]["percent"])
                ax.barh(step, v, left=left, color=REGION_COLOR[rg], height=0.28,
                        label=rg if (slot == CORPORA[0] and s == "merged") else None)
                left += v
            yt.append(step)
            yl.append(f"{SOURCE_LABEL[s]}  {has:,} / {total:,}")
            step += 0.3
        step += 0.75
    ax.set_yticks(yt, yl, fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of composers with a nationality under each source (%)", color=MUTED)
    ax.invert_yaxis()
    style(ax)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, frameon=False, fontsize=9)
    header(fig, "World regions by nationality source",
           "Three nationality sources per list, grouped into UN M49 regions. Labels: composers with a nationality under that source / all composers.",
           "results/table8_regions.csv")
    save(fig, "fig3_regions_by_source")

    # ---------------- fig4: top countries ----------------
    panels = ["GiantMIDI-Piano composer list", "PBSCR 100-composer list", "MAESTRO", REF]  # no blank panel (2026-11-27)
    fig = plt.figure(figsize=(17, 6.2))
    gs = GridSpec(1, 4, figure=fig, width_ratios=[1, 1, 1, 1], left=0.07, right=0.97, top=0.70, bottom=0.12, wspace=0.75)
    xmax = 0.0
    data = {}
    for name in [p for p in panels if p]:
        if name == "PBSCR 100-composer list":
            rows = [r for r in t9 if r["section"] == "nationality (figure grouping)" and r["rank"]]
            items = [(r["item"], f(r["percent"]), f(r["musicbrainz_only_percent"]), r["denominator"], r["musicbrainz_only_denominator"]) for r in rows]
            counts_ = [f(r["count"]) for r in rows]
        else:
            rows = [r for r in t2 if r["list"] == name and r["rank"]]
            items = [(r["nationality"], f(r["merged_percent"]), f(r["musicbrainz_only_percent"]),
                      r["composers_with_nationality_merged"], r["composers_with_musicbrainz_nationality"]) for r in rows]
            counts_ = [f(r["composers_merged"]) for r in rows]
        if len(items) < FIG4_TOP:
            stop(f"fig4: fewer than {FIG4_TOP} countries for {name}")
        keep = FIG4_TOP
        while keep < len(items) and abs(counts_[keep] - counts_[FIG4_TOP - 1]) < 1e-9:
            keep += 1
        other = [r for r in (t9 if name == "PBSCR 100-composer list" else t2)
                 if (name == "PBSCR 100-composer list" and r["section"] == "nationality (figure grouping)" and not r["rank"])
                 or (name != "PBSCR 100-composer list" and r.get("list") == name and not r["rank"])]
        truncated = len(other) == 1 and not (other[0].get("item") or other[0].get("nationality", "")).startswith("Other (0 labels)")
        if keep == len(items) and keep > FIG4_TOP and truncated:
            stop(f"fig4: the tie with rank {FIG4_TOP} for {name} reaches the last listed row, so it may continue beyond the table")
        if keep > FIG4_TOP:
            print(f"fig4 {name}: {keep - FIG4_TOP} more countries tied with rank {FIG4_TOP}: {[c for c, *_ in items[FIG4_TOP - 1:keep]]}")
        data[name] = items[:keep]
        xmax = max(xmax, max(max(a, b) for _, a, b, _, _ in items[:keep]))
    for col, name in enumerate(panels):
        if name is None:
            continue
        ax = fig.add_subplot(gs[0, col])
        items = data[name]
        ys = range(len(items))
        ax.barh([y - 0.2 for y in ys], [a for _, a, _, _, _ in items], height=0.38, color=COLORS[0], label="Merged")
        ax.barh([y + 0.2 for y in ys], [b for _, _, b, _, _ in items], height=0.38, color=COLORS[1], label="MusicBrainz only")
        ax.set_yticks(list(ys), [c for c, *_ in items], fontsize=8.5)
        ax.invert_yaxis()
        ax.set_xlim(0, math.ceil(xmax / 5) * 5)
        style(ax)
        top = items[0]
        ax.text(top[1] + 0.5, -0.2, pct_text(top[1]), va="center", fontsize=8, color=TEXT)
        d_m, d_b = int(float(items[0][3])), int(float(items[0][4]))
        ax.set_title(f"{display(name)}\nmerged n = {d_m:,}\nMusicBrainz n = {d_b:,}", fontsize=9, loc="left", color=TEXT)
        ax.set_xlabel("% of composers with a nationality", color=MUTED, fontsize=8.5)
        if col == 0:
            fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.005, 0.865), ncol=2, frameon=False, fontsize=9)
    header(fig, "Top 10 countries by corpus",
           "Share of composers with a nationality: merged (MusicBrainz, otherwise IMSLP category) and MusicBrainz only. "
           "Countries tied with the 10th are also shown. "
           "The nine kept regions are counted in their present-day countries (for example England in United Kingdom).",
           "results/table2_nationality.csv, results/table9_pbscr100.csv")
    save(fig, "fig4_countries_by_corpus")

    # ---------------- fig5: Brazilian people ----------------
    order5 = ["GiantMIDI authors' candidate list (2022)", "GiantMIDI-Piano composer list", "GiantMIDI candidate list (2026 re-run)",
              REF, "MAESTRO"]
    share = {r["list_or_group"]: r for r in t4 if r["measure"] == "share of Brazilian people"}
    if set(order5) != set(share):
        stop("fig5: lists in table4 differ")
    fig, ax = plt.subplots(figsize=(11, 4.6))
    fig.subplots_adjust(left=0.40, right=0.94, top=0.76, bottom=0.17)
    vals = [f(share[n]["percent"]) for n in order5]
    ax.barh(range(5), vals, color=COLORS[0], height=0.62)
    for y, (n, v) in enumerate(zip(order5, vals)):
        ax.text(v + 0.15, y, f"{v:.2f}%  ({int(share[n]['composers_count']):,} composers)", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(5), [f"{n}  (n = {int(share[n]['denominator']):,})" for n in order5])
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.35)
    ax.set_xlabel("% of composers with at least one IMSLP nationality category", color=MUTED)
    style(ax)
    header(fig, "Composers in the IMSLP category Brazilian people",
           "Weighted 1/n when a composer has several IMSLP nationality categories. "
           "n = composers with at least one IMSLP nationality category.", "results/table4_brazilian_composers.csv")
    save(fig, "fig5_brazil")

    # ---------------- fig6: long tail ----------------
    groups = ["1", "2-9", "10-99", "100 or more"]
    lists6 = [REF, "GiantMIDI candidate list (2026 re-run)"]
    by = {(r["list"], r["rows_per_composer_in_list"]): r for r in t3}
    fig, ax = plt.subplots(figsize=(9.5, 5))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.74, bottom=0.18)
    w = 0.38
    for k, name in enumerate(lists6):
        xs = [i + (k - 0.5) * w for i in range(4)]
        vs = [f(by[(name, g)]["matched_percent"]) for g in groups]
        ax.bar(xs, vs, width=w, color=COLORS[k], label=f"{name}  (n = {int(by[(name, 'all')]['composers']):,})")
        for i in (0, 3):
            ax.text(xs[i], vs[i] + 1.2, pct_text(vs[i]), ha="center", fontsize=8.5, color=TEXT)
    ax.set_xticks(range(4), [f"{g}\n" + " / ".join(f"{int(by[(n, g)]['composers']):,}" for n in lists6) for g in groups])
    ax.set_xlabel("Rows per composer in the list (composers in each group: IMSLP / GiantMIDI)", color=MUTED)
    ax.set_ylabel("% matched to MusicBrainz", color=MUTED)
    ax.set_ylim(0, 85)
    style(ax, "y")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    header(fig, "Share matched to MusicBrainz by rows per composer",
           "IMSLP solo piano list: one row per work. GiantMIDI candidate list (2026 re-run): one row per candidate entry, "
           "at most 200 per composer.", "results/table3_matching_by_works.csv")
    save(fig, "fig6_long_tail")

    # ---------------- fig7: birth years ----------------
    yr = ["before 1600", "1600-1649", "1650-1699", "1700-1749", "1750-1799", "1800-1849", "1850-1899", "1900-1949",
          "1950-1999", "2000 or later"]
    short = ["<1600", "1600", "1650", "1700", "1750", "1800", "1850", "1900", "1950", "2000+"]
    by5 = {(r["list"], r["musicbrainz_birth_year"]): r for r in t5}
    panels7 = CORPORA + [None, REF]
    missing = [n for n in panels7 if n and (n, "1800-1849") not in by5]
    if missing:
        stop(f"fig7: no birth-year rows for {missing}")
    fig = plt.figure(figsize=(18, 4.9))
    gs = GridSpec(1, 7, figure=fig, width_ratios=[1, 1, 1, 1, 1, 0.15, 1], left=0.045, right=0.995, top=0.72, bottom=0.2, wspace=0.18)
    first = None
    for col, name in enumerate(panels7):
        if name is None:
            continue
        ax = fig.add_subplot(gs[0, col], sharey=first)
        first = first or ax
        vs = [f(by5[(name, g)]["percent_of_composers_with_birth_year"]) for g in yr]
        n_year = sum(int(by5[(name, g)]["composers"]) for g in yr if by5[(name, g)]["composers"] != "")
        ax.bar(range(10), vs, color=COLORS[0], width=0.78)
        ax.set_xticks(range(10), short, rotation=90, fontsize=8)
        ax.set_title(f"{display(name)}\nn = {n_year:,} with a birth year", fontsize=8.8, loc="left", color=TEXT)
        if col:
            plt.setp(ax.get_yticklabels(), visible=False)
        else:
            ax.set_ylabel("% of composers with a MusicBrainz birth year", color=MUTED, fontsize=8.5)
        style(ax, "y")
        k = max(range(10), key=lambda i: vs[i])
        ax.text(k, vs[k] + 1.2, pct_text(vs[k]), ha="center", fontsize=8, color=TEXT)
    first.set_ylim(0, 60)
    header(fig, "Birth years of composers by corpus",
           "MusicBrainz birth year in 50-year groups (label = first year of the group), as a share of composers with a MusicBrainz birth year.",
           "results/table5_birth_years.csv")
    save(fig, "fig7_birth_years")

    # ---------------- fig8: PBSCR selection ----------------
    rows8 = [r for r in t6 if not r["imslp_nationality_category"].startswith(("all composers", "composers with"))]
    allr = [r for r in t6 if r["imslp_nationality_category"] == "all composers"]
    if len(allr) != 1:
        stop("fig8: no total row")
    ref8 = f(allr[0]["selection_percent"])
    rows8.sort(key=lambda r: (-f(r["selection_percent"]), r["imslp_nationality_category"]))
    fig, ax = plt.subplots(figsize=(9.5, 9))
    fig.subplots_adjust(left=0.36, right=0.96, top=0.86, bottom=0.08)
    vals = [f(r["selection_percent"]) for r in rows8]
    ax.barh(range(len(rows8)), vals, color=COLORS[0], height=0.66)
    ax.set_yticks(range(len(rows8)), [f"{r['imslp_nationality_category']}  ({r['composers_in_100_composer_list']} / {r['composers_in_full_metadata']})"
                                      for r in rows8], fontsize=8.5)
    ax.invert_yaxis()
    ax.axvline(ref8, color=MUTED, linestyle="--", linewidth=1)
    ax.text(ref8 + 0.15, len(rows8) - 0.6, f"all composers {ref8:.2f}%", color=MUTED, fontsize=8.5, va="bottom")
    for y, v in enumerate(vals[:3]):
        ax.text(v + 0.15, y, pct_text(v), va="center", fontsize=8.5, color=TEXT)
    ax.set_xlabel("% of composers in the category that are in the 100-composer list", color=MUTED)
    style(ax)
    header(fig, "Selection into the PBSCR 100-composer list",
           "By IMSLP nationality category (categories with at least 10 composers in the PBSCR metadata). "
           "Labels: in the 100-composer list / in the full metadata.", "results/table6_pbscr_selection.csv")
    save(fig, "fig8_pbscr_selection")

    # ---------------- fig9: GiantMIDI-Piano composer list disagreements ----------------
    cats = [r for r in t7 if r["row_type"] == "count" and r["confidence"] == ""]
    if len(cats) != 5:
        stop("fig9: expected five classes")
    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    fig.subplots_adjust(left=0.27, right=0.95, top=0.74, bottom=0.17)
    vals = [int(r["composers"]) for r in cats]
    ax.barh(range(5), vals, color=COLORS[0], height=0.62)
    for y, r in enumerate(cats):
        ax.text(int(r["composers"]) + 1, y, f"{r['composers']} ({f(r['percent']):.1f}%)", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(5), [r["category"] for r in cats])
    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.2)
    ax.set_xlabel("Composers", color=MUTED)
    style(ax)
    st = table7_sourcing(int(cats[0]["denominator"]))
    header(fig, "Nationality disagreements: GiantMIDI-Piano composer list vs MusicBrainz",
           f"The {cats[0]['denominator']} composers whose nationality differs between the two, by class. "
           f"Facts of the reasons checked against saved IMSLP and Wikipedia pages (places by today's country): {st['supported']} rows "
           f"supported, {st['partly supported']} partly supported, {st['unsourced']} unsourced, {st['contradicted']} contradicted.",
           "results/table7_giantmidi_errors.csv")
    save(fig, "fig9_giantmidi_disagreements")

    # ---------------- fig10: representation heatmap ----------------
    cols = REGIONS + ["outside Europe"]
    xpos = [float(j) for j in range(len(REGIONS))] + [len(REGIONS) + OUTSIDE_GAP]  # a small gap before "outside Europe" (2026-11-27)
    rep = {(r["list"], r["region"]): r for r in t10}
    cmap = LinearSegmentedColormap.from_list("div", ["#ec4647", "#efefef", "#257de0"])
    lim = 3.0  # log2 range shown: ratio 1/8 to 8
    norm = Normalize(-lim, lim)
    fig, ax = plt.subplots(figsize=(12, 4.6))
    fig.subplots_adjust(left=0.27, right=0.99, top=0.72, bottom=0.2)
    for i, name in enumerate(CORPORA):
        for j, c in enumerate(cols):
            x = xpos[j]
            r = rep[(name, c)]
            expected = f(r["expected_if_like_imslp"])
            actual = f(r["composers"])
            actual_text = f"{actual:.0f}" if abs(actual - round(actual)) < 1e-9 else f"{actual:.1f}"
            if r["ratio"] == "" or expected < MIN_EXPECTED:
                ax.add_patch(plt.Rectangle((x - 0.5, i - 0.5), 1, 1, facecolor="white", edgecolor="#d0d0d0"))
                ax.text(x, i - 0.12, "too few", ha="center", va="center", fontsize=8.5, color=MUTED)
                ax.text(x, i + 0.2, f"expected {r['expected_if_like_imslp']}", ha="center", va="center", fontsize=7, color=MUTED)
                continue
            v = f(r["ratio"])
            lv = max(-lim, min(lim, math.log2(v))) if v > 0 else -lim
            ax.add_patch(plt.Rectangle((x - 0.5, i - 0.5), 1, 1, facecolor=cmap(norm(lv)), edgecolor="white", linewidth=1.5))
            tc = "white" if abs(lv) > 2 else TEXT
            ax.text(x, i - 0.12, f"{v:.2f}", ha="center", va="center", fontsize=9.5, color=tc)
            ax.text(x, i + 0.2, f"{actual_text} / {r['expected_if_like_imslp']}", ha="center", va="center", fontsize=7, color=tc)
    ax.set_xlim(-0.5, xpos[-1] + 0.5)
    ax.set_ylim(len(CORPORA) - 0.5, -0.5)
    wrap = {"Northern America": "Northern\nAmerica", "Latin America and the Caribbean": "Latin America and\nthe Caribbean",
            "outside Europe": "outside\nEurope"}
    ax.set_xticks(xpos, [wrap.get(c, c) for c in cols], fontsize=8.8)
    ax.set_yticks(range(len(CORPORA)), [f"{n}  (n = {int(rep[(n, 'Europe')]['composers_with_nationality']):,})" for n in CORPORA])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    header(fig, "Regional representation relative to the IMSLP solo piano list",
           "Region's share in the corpus divided by its share in the IMSLP solo piano list (merged nationality); small text: actual / expected "
           "composers if the corpus had the IMSLP shares. Blue: above 1; red: below 1; 'too few': expected count below 5. "
           "n = composers with a nationality. "
           "Counts can be fractional: a composer with n IMSLP nationality categories counts 1/n in each.",
           "results/table10_representation.csv")
    save(fig, "fig10_representation")


if __name__ == "__main__":
    main()
