"""Stage 2 acceptance report for the MAESTRO work alignment, fourth run. Read only.

Reads: validation/maestro_work_acceptance_run4.csv (the user's judgments, never written by any script) and the
fourth-run work map (archive/pre_reorg_2026-11-14/out/work_map_maestro.csv) for the stratum sizes among the
auto-accepted combinations.
Writes out/checks/acceptance_report_maestro_<date>.md (--out writes elsewhere; the accepted report
out/stage2_work/acceptance_report_maestro.md and other existing files are refused, 2026-12-03).

Rule (set by the user, 2026-11-15): yes = correct; unsure and no = not correct. The question judged is
"is it the same piece".
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import math
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
VALIDATION_FILE = BASE_DIR / "validation" / "maestro_work_acceptance_run4.csv"
RUN4_MAP = BASE_DIR / "archive" / "pre_reorg_2026-11-14" / "out" / "work_map_maestro.csv"
OUT_DIR = BASE_DIR / "out" / "stage2_work"
OUT_FILE = OUT_DIR / "acceptance_report_maestro.md"  # the accepted report; not overwritten (2026-12-03, v21)
DEFAULT_OUT = BASE_DIR / "out" / "checks" / f"acceptance_report_maestro_{datetime.now():%Y-%m-%d}.md"
Z = 1.959963984540054  # two-sided 95 %
VALID = {"yes", "no", "unsure"}


def read(path: Path) -> list[dict[str, str]]:
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return centre - half, centre + half


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def esc(x: object) -> str:
    return str(x).replace("|", "\\|").replace("\n", " ")


def md_table(header: list[str], rows: list[list[object]]) -> list[str]:
    return (["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
            + ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()
    if args.out.resolve() == OUT_FILE.resolve() or (args.out.resolve() != DEFAULT_OUT.resolve() and args.out.exists()):
        raise SystemExit("不覆盖已有的报告，请用别的 --out")
    sample = read(VALIDATION_FILE)
    run4 = read(RUN4_MAP)
    judgments = Counter(r["correct_yes_no"].strip() for r in sample)
    bad_values = set(judgments) - VALID
    if bad_values:
        raise SystemExit(f"correct_yes_no 里有无法识别的值：{sorted(bad_values)}，停止。")
    if len(sample) != 100:
        raise SystemExit(f"样本应为 100 行，实际 {len(sample)} 行，停止。")

    # every sampled combination must be an auto-accepted combination of the fourth run, with the same work
    by_key = {(r["canonical_composer"], r["canonical_title"]): r for r in run4}
    accepted = [r for r in run4 if r["needs_review"] == "no"]
    problems = []
    for s in sample:
        m = by_key.get((s["canonical_composer"], s["canonical_title"]))
        if m is None or m["needs_review"] != "no" or m["mb_work_gid"] != s["mb_work_gid"] \
                or m["match_method"] != s["match_method"] or m["n_rows"] != s["n_rows"]:
            problems.append(s["sample_no"])
    if problems:
        raise SystemExit(f"这些样本和第四轮的 work_map 对不上：{problems}，停止。")

    correct = [s for s in sample if s["correct_yes_no"].strip() == "yes"]
    k, n = len(correct), len(sample)
    lo, hi = wilson(k, n)
    rows_total = sum(int(s["n_rows"]) for s in sample)
    rows_correct = sum(int(s["n_rows"]) for s in correct)

    strata_population = Counter(r["match_method"] for r in accepted)
    strata_sample = defaultdict(list)
    for s in sample:
        strata_sample[s["match_method"]].append(s)
    order = sorted(strata_population, key=lambda m: -strata_population[m])
    stratified = 0.0
    strata_rows = []
    for m in order:
        group = strata_sample.get(m, [])
        n_h = len(group)
        k_h = sum(1 for s in group if s["correct_yes_no"].strip() == "yes")
        w_h = strata_population[m] / len(accepted)
        p_h = k_h / n_h if n_h else float("nan")
        stratified += w_h * p_h if n_h else 0.0
        l_h, h_h = wilson(k_h, n_h)
        r_tot = sum(int(s["n_rows"]) for s in group)
        r_ok = sum(int(s["n_rows"]) for s in group if s["correct_yes_no"].strip() == "yes")
        strata_rows.append([m, strata_population[m], pct(w_h), n_h, k_h, pct(p_h) if n_h else "",
                            f"{pct(l_h)} 到 {pct(h_h)}" if n_h else "", f"{r_ok}/{r_tot}"])
    missing_strata = [m for m in order if not strata_sample.get(m)]

    def row_out(s: dict[str, str]) -> list[object]:
        return [s["sample_no"], s["correct_yes_no"], s["canonical_composer"], s["canonical_title"], s["n_rows"],
                s["match_method"], s["mb_work_name"], s["note"] or "（空）"]

    columns = ["sample_no", "判断", "canonical_composer", "canonical_title", "行数", "match_method", "所配作品", "你的备注（原样）"]
    not_yes = [s for s in sample if s["correct_yes_no"].strip() != "yes"]
    noted = [s for s in sample if s["note"].strip()]

    lines = [
        "# 阶段 2（MAESTRO）验收报告：第四次运行的自动接受结果",
        "",
        f"生成时间：{datetime.now():%Y-%m-%d %H:%M}。由 stage2_acceptance_report.py 自动生成，只读。",
        "",
        "## 1. 输入和口径",
        "",
        f"- 人工判断：validation/maestro_work_acceptance_run4.csv（SHA-256 {sha(VALIDATION_FILE)[:8]}），用户亲手填写。",
        f"- 第四次运行的 work_map：archive/pre_reorg_2026-11-14/out/work_map_maestro.csv（SHA-256 {sha(RUN4_MAP)[:8]}），"
        f"用来取各层在 {len(accepted)} 个自动接受组合里的比例。",
        "- 样本的 100 个组合逐个核对过：都是第四次运行自动接受的组合，所配作品、match_method、行数都和 work_map 一致。",
        "- 口径：yes 算正确，unsure 和 no 都不算正确。判断标准是\"是不是同一首曲子\"。",
        f"- 判断分布：yes {judgments.get('yes', 0)}，unsure {judgments.get('unsure', 0)}，no {judgments.get('no', 0)}。",
        "",
        "## 2. 准确率",
        "",
        f"- 按组合：**{k}/{n} = {pct(k / n)}**，Wilson 95% 置信区间 **{pct(lo)} 到 {pct(hi)}**。",
        f"- 按行加权（每个组合按它在 MAESTRO 里的行数 n_rows 计）：**{rows_correct}/{rows_total} = {pct(rows_correct / rows_total)}**。"
        "同一组合的多行不是独立样本，所以这里不给置信区间。",
        f"- 按层加权的估计值：**{pct(stratified)}**。做法：每层（match_method）样本里的正确比例，乘以这一层在 {len(accepted)} 个自动接受组合里的比例，再相加。"
        "抽样时模糊匹配按要求至少抽 15 个，比它在总体里的比例高，所以按层加权更能代表全部自动接受的组合。",
        "",
        "按 match_method 分层：",
        "",
        *md_table(["match_method", "自动接受的组合数", "占比", "样本数", "正确数", "正确比例", "Wilson 95% 区间", "按行（正确/全部）"],
                  strata_rows),
        "",
    ]
    if missing_strata:
        lines += [f"- 注意：这些层在样本里没有组合，按层加权时它们没有贡献：{', '.join(missing_strata)}。", ""]
    lines += [
        f"## 3. 不是 yes 的行（{len(not_yes)} 个）",
        "",
        *md_table(columns, [row_out(s) for s in not_yes]),
        "",
        f"## 4. 备注不为空的行（{len(noted)} 个）",
        "",
        *md_table(columns, [row_out(s) for s in noted]),
        "",
    ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"combos {k}/{n} = {pct(k / n)} | Wilson {pct(lo)} to {pct(hi)} | rows {rows_correct}/{rows_total} = "
          f"{pct(rows_correct / rows_total)} | stratified {pct(stratified)} ({stratified:.6f}) | strata {dict(strata_population)}")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
