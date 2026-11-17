"""Purpose A (corpus bias chapter): read-only provenance check of the raw source tables.

Reads (never writes) these inputs:
  - raw/ (4 files)
  - out/stage1_composer/composer_map_giantmidi.csv, out/stage3_composer/composer_master.csv
  - two external folders, read-only:
      GiantMIDI: E:\\Github\\GiantMIDI-Piano
        resources/full_music_pieces.csv, resources/composers_manually_checked.csv,
        code files, a few cached pages under "demo_full 2026-09-16/"
        and read-only git commands (--no-optional-locks)
      IMSLP: D:\\Uni of Auckland Dropbox\\Li Yiming\\Reportoire_Dictionary\\imslp_dataset
        imslp_crawler.py
Runs nothing inside the external folders (config.py is parsed with ast, not imported).
Writes exactly one file: out/bias_chapter/data_provenance.md (--out writes elsewhere for a test).
"""
from __future__ import annotations

import argparse
import ast
import gzip
import hashlib
import random
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import pandas as pd

from bias_unmatched_check import NATIONALITY_MAP, md_table, pct
from stage1_composer_alignment import flip_comma_name, normalize

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
STAGE1_MAP = BASE_DIR / "out" / "stage1_composer" / "composer_map_giantmidi.csv"
MASTER_PATH = BASE_DIR / "out" / "stage3_composer" / "composer_master.csv"
OUT_FILE = BASE_DIR / "out" / "bias_chapter" / "data_provenance.md"

GM = Path(r"E:\Github\GiantMIDI-Piano")
IM = Path(r"D:\Uni of Auckland Dropbox\Li Yiming\Reportoire_Dictionary\imslp_dataset")
DEMO = GM / "demo_full 2026-09-16"
AUTHOR_TABLE = GM / "resources" / "full_music_pieces.csv"
MANUAL_TABLE = GM / "resources" / "composers_manually_checked.csv"
MANUAL_TABLE_OLD = GM / "manual_labels" / "composers_manually_checked.csv"
REPRO_COPY = DEMO / "full_music_pieces.csv"

UPSTREAM_HEAD = "930d535a"  # last bytedance commit (2022-01-21)
AUTHOR_COMMIT = "3d22a5d3"  # commit that added resources/full_music_pieces.csv
MANUAL_FIRST_COMMIT = "f00c0723"  # commit that first added manual_labels/composers_manually_checked.csv

UK_IE = {"United Kingdom", "England", "Scotland", "Wales", "Northern Ireland", "Ireland"}
SEED = 20261118

# Numbers found before this script existed (scratchpad, 2026-11-17); the script stops if they change.
EXPECTED = {
    "sha_raw_giantmidi": "88db2e21", "sha_author": "d8c57ea3", "sha_manual": "4841903e",
    "author_rows": 144079, "author_keys": 18067, "repro_rows": 213556, "repro_keys": 27427,
    "manual_rows": 2786, "author_british_wrong": (32, 2776), "repro_british_wrong": (88, 4589),
    "imslp_rows": 54203, "dataset_py_hunks": 12,
}

# What each hunk of `git diff 930d535a HEAD -- dataset.py` does (read by Claude, 2026-11-18).
# The script stops if the number of hunks differs, so the text cannot silently drift from the code.
HUNK_NOTES = [
    "开头的 import：加了 urllib.request 和 quote；NLTK 多下载 punkt_tab、averaged_perceptron_tagger_eng 两个资源（新版 NLTK 要的名字）。",
    "新增三个函数：download_url（用 urllib 下载，User-Agent 写 Mozilla/5.0，失败重试 3 次，仍失败就抛异常）；"
    "normalize_wikipedia_url（见第 6 处）；read_text_file（按 utf-8、utf-8-sig、gbk、gb18030、cp1252、latin-1 的顺序试着解码，都不行就 utf-8 替换乱码）。",
    "download_imslp_htmls：Category:Composers 页用 download_url 下载，存成 Category_Composers.html（Windows 文件名不能有冒号）；"
    "读文件改用 read_text_file；作曲家按首字母分组的键从 A 到 Z 扩到所有 \\uXXXX 形式的键（带重音的首字母，对应提交 8fe5c332 \"add non-English alphabet composers\"）。",
    "download_imslp_htmls：每位作曲家页的 wget 改成 download_url；文件已存在就跳过（可以断点续跑）；下载失败打印 SKIP 后继续。",
    "download_wikipedia_htmls：列 htmls/ 时只取文件，不取文件夹。",
    "download_wikipedia_htmls：读 IMSLP 页改用 read_text_file；IMSLP 页上 \"Detailed biography\" 的链接先经 normalize_wikipedia_url："
    "http 改 https，去掉 \"en:\" 前缀，wiki/ 后面如果有冒号就只取冒号后的部分，最后一律拼成 en.wikipedia.org 的地址"
    "（所以原来指向别的语言版 Wikipedia 的链接，会变成英文版同名页）；已存在就跳过；失败打印后继续。",
    "create_meta_csv：列 htmls/ 时只取文件，不取文件夹。",
    "get_composer_info_from_wikipedia：读文件改用 read_text_file。判断国籍和生卒年的逻辑一行没改。",
    "get_music_names_from_imslp：读文件改用 read_text_file。",
    "get_music_names_from_imslp 的翻页（\"next 200\"）：wget 改成 download_url 写到 _tmp.html；下载失败打印 \"Skip IMSLP pagination page\" 后继续"
    "（上游用 os.system 调 wget，失败时同样不报错）。",
    "write_meta_dict_to_csv：写文件指定 encoding='utf-8'、newline=''。",
    "read_csv_to_meta_dict：读文件指定 encoding='utf-8'、errors='replace'。",
]

# Section 3 keyword table: (label, regex, added_by_claude). Case-insensitive, word start.
KEYWORDS = [
    ("Symphony", r"\bsymphon", False), ("Quartet", r"\bquartet", False), ("Trio", r"\btrios?\b", False),
    ("Concerto", r"\bconcert[oi]\b", False), ("Mass", r"\bmass(?:e|es)?\b", False), ("Opera", r"\bopera\b", False),
    ("Cantata", r"\bcantat", False), ("Song", r"\bsongs?\b", False), ("Lied", r"\blied(?:er)?\b", False),
    ("Choir", r"\bchoir", False), ("Chorus", r"\bchorus", False), ("Orchestra", r"\borchest", False),
    ("Violin", r"\bviolin", False), ("Cello", r"\b(?:violon)?cell(?:o|os|i)\b", False), ("Flute", r"\bflut", False),
    ("Organ", r"\borgan\b", False), ("Guitar", r"\bguitar", False), ("Voice", r"\bvoices?\b", False),
    ("Quintet", r"\bquintet", True), ("Sextet", r"\bsextet", True), ("Octet", r"\boctet", True),
    ("Duet", r"\bduets?\b", True), ("4 Hands", r"\b(?:4|four) hands\b", True), ("Viola", r"\bviolas?\b", True),
    ("Clarinet", r"\bclarinet", True), ("Harp", r"\bharps?\b", True), ("Motet", r"\bmotet", True),
    ("Requiem", r"\brequiem", True), ("Oratorio", r"\boratori", True), ("Psalm", r"\bpsalm", True),
]
WITHOUT_WORDS = re.compile(r"\b(songs?|lieder?|romances?|chansons?)?\s*(without words|ohne worte|sans paroles)",
                           re.I)


# ============================================================================ helpers
def sha8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def mtime(path: Path) -> str:
    return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")


def git(*args: str) -> str:
    """Read-only git command in the GiantMIDI folder (no optional locks, so the index is not refreshed)."""
    cmd = ["git", "--no-optional-locks", "-c", "core.quotepath=false", "-C", str(GM), *args]
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def encoding_of(path: Path) -> str:
    data = path.read_bytes()
    bom = data.startswith(b"\xef\xbb\xbf")
    try:
        data.decode("utf-8")
        enc = "utf-8-sig（有 BOM）" if bom else "utf-8"
    except UnicodeDecodeError:
        enc = "不是合法 utf-8"
    crlf = data.count(b"\r\n")
    lf = data.count(b"\n")
    return f"{enc}；换行 {'CRLF' if crlf and crlf == lf else ('LF' if crlf == 0 else 'CRLF 和 LF 混合')}"


def load_tsv(path: Path, encoding: str = "utf-8") -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding=encoding,
                     on_bad_lines="error")
    df.columns = [c.strip() for c in df.columns]
    for c in df.columns:
        df[c] = df[c].str.rstrip("\r")
    return df


def load_pieces(path: Path) -> pd.DataFrame:
    df = load_tsv(path)
    assert list(df.columns) == ["surname", "firstname", "music", "nationality", "birth", "death"], df.columns
    df["key"] = df["surname"] + ", " + df["firstname"]
    return df


def per_key(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("key").agg(nat=("nationality", "unique"), birth=("birth", "unique"), death=("death", "unique"),
                              n=("music", "size"))
    for c in ("nat", "birth", "death"):
        assert g[c].map(len).max() == 1, f"a key has more than one {c}"
        g[c] = g[c].map(lambda v: v[0])
    return g


def src_title(url: str, composer: str) -> tuple[str, bool]:
    t = unquote(url.split("/wiki/", 1)[1]).replace("_", " ")
    suffix = f" ({composer})"
    if t.endswith(suffix):
        return t[: -len(suffix)], True
    return t, False


def keyword_hits(titles: pd.Series) -> pd.DataFrame:
    cleaned = titles.map(lambda s: WITHOUT_WORDS.sub(" ", s))
    return pd.DataFrame({lab: cleaned.str.contains(rx, case=False, regex=True) for lab, rx, _ in KEYWORDS})


def year_of(v: str):
    return int(v) if re.fullmatch(r"\d{4}", v) else None


def year_problems(df: pd.DataFrame) -> pd.DataFrame:
    """df has columns birth, death (strings). Returns boolean columns for the four problem types."""
    b = df["birth"].map(year_of)
    d = df["death"].map(year_of)
    both = b.notna() & d.notna()
    out = pd.DataFrame(index=df.index)
    out["卒年早于生年"] = both & (d.fillna(0) < b.fillna(0))
    out["寿命超过 110 年"] = both & ((d.fillna(0) - b.fillna(0)) > 110)
    out["生年或卒年晚于 2026"] = (b.fillna(0) > 2026) | (d.fillna(0) > 2026)
    out["不是 unknown 却不是四位数"] = df.apply(
        lambda r: any(v != "unknown" and not re.fullmatch(r"\d{4}", v) for v in (r["birth"], r["death"])), axis=1)
    return out


def wg_categories(path: Path) -> list[str] | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace").replace(": ", ":").replace('", "', '","')
    m = re.search(r'wgCategories":\[(.*?)\]', text, flags=re.S)
    if not m:
        return None
    return [c.strip('"') for c in m.group(1).split('","')]


def first_nationality_category(cats: list[str], nationalities: list[str]) -> tuple[str, str]:
    """Approximation of dataset.py: first whole-word nationality adjective in wgCategories order
    (dataset.py additionally requires NLTK to tag the word JJ, which is not reproduced here)."""
    single = [n for n in nationalities if " " not in n]
    for cat in cats:
        for tok in cat.split():
            if tok in single:
                return tok, cat
    return "", ""


# ============================================================================ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    for p in (GM, IM, AUTHOR_TABLE, MANUAL_TABLE, MANUAL_TABLE_OLD, REPRO_COPY, IM / "imslp_crawler.py"):
        assert p.exists(), f"missing: {p}"
    gm_git_mtime_before = (GM / ".git").stat().st_mtime

    L: list[str] = []
    w = L.append
    script_sha = sha8(Path(__file__))
    rng = random.Random(SEED)

    # ------------------------------------------------------------------ load
    raw_files = {
        "raw/imslp_piano_solo.csv": RAW_DIR / "imslp_piano_solo.csv",
        "raw/imslp_piano_solo_with_year.csv": RAW_DIR / "imslp_piano_solo_with_year.csv",
        "raw/maestro-v3.0.0.csv": RAW_DIR / "maestro-v3.0.0.csv",
        "raw/full_music_pieces.tsv": RAW_DIR / "full_music_pieces.tsv",
    }
    imslp = pd.read_csv(raw_files["raw/imslp_piano_solo.csv"], dtype=str, keep_default_na=False, encoding="utf-8-sig")
    imslp_wy = pd.read_csv(raw_files["raw/imslp_piano_solo_with_year.csv"], dtype=str, keep_default_na=False,
                           encoding="utf-8-sig")
    maestro = pd.read_csv(raw_files["raw/maestro-v3.0.0.csv"], dtype=str, keep_default_na=False)
    repro = load_pieces(raw_files["raw/full_music_pieces.tsv"])
    author = load_pieces(AUTHOR_TABLE)
    manual = load_tsv(MANUAL_TABLE, encoding="utf-8-sig")
    manual = manual.apply(lambda s: s.str.strip())
    assert list(manual.columns) == ["composer_name", "nationality", "birth", "death"], manual.columns

    assert sha8(raw_files["raw/full_music_pieces.tsv"]) == EXPECTED["sha_raw_giantmidi"]
    assert sha8(AUTHOR_TABLE) == EXPECTED["sha_author"]
    assert sha8(MANUAL_TABLE) == sha8(MANUAL_TABLE_OLD) == EXPECTED["sha_manual"]
    assert len(author) == EXPECTED["author_rows"] and author["key"].nunique() == EXPECTED["author_keys"]
    assert len(repro) == EXPECTED["repro_rows"] and repro["key"].nunique() == EXPECTED["repro_keys"]
    assert len(manual) == EXPECTED["manual_rows"]
    assert len(imslp) == EXPECTED["imslp_rows"]

    ka, kr = per_key(author), per_key(repro)

    cmap = pd.read_csv(STAGE1_MAP, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    master = pd.read_csv(MASTER_PATH, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    usable = cmap[cmap["usable_for_corpus"] == "yes"][["source_key", "mb_gid"]]
    mb = usable.merge(master[["mb_gid", "nationality_approx", "mb_birth_year", "mb_death_year"]], on="mb_gid",
                      how="inner", validate="many_to_one").set_index("source_key")
    assert mb.index.is_unique
    mb_nat = mb[mb["nationality_approx"] != ""]

    # git facts
    remotes = git("remote", "-v")
    commits_local = git("log", "--format=%h|%ad|%an|%s", "--date=short", f"{UPSTREAM_HEAD}..HEAD").strip().splitlines()
    status = git("status", "--short")
    changed = git("diff", "--name-status", UPSTREAM_HEAD, "HEAD").strip().splitlines()
    changed_small = [c for c in changed if "/htmls/" not in c and "/wikipedias/" not in c]
    n_cached_pages = len(changed) - len(changed_small)
    ds_diff = git("diff", UPSTREAM_HEAD, "HEAD", "--", "dataset.py")
    hunks = re.findall(r"^@@ -(\d+),\d+ \+(\d+),\d+ @@", ds_diff, flags=re.M)
    assert len(hunks) == EXPECTED["dataset_py_hunks"] == len(HUNK_NOTES), (len(hunks), len(HUNK_NOTES))
    added_author = git("log", "--diff-filter=A", "--format=%h|%ad|%an", "--date=iso", "--",
                       "resources/full_music_pieces.csv").strip()
    added_manual_old = git("log", "--diff-filter=A", "--format=%h|%ad|%an", "--date=iso", "--",
                           "manual_labels/composers_manually_checked.csv").strip()
    added_manual_res = git("log", "--diff-filter=A", "--format=%h|%ad|%an", "--date=iso", "--",
                           "resources/composers_manually_checked.csv").strip()
    assert added_author.startswith(AUTHOR_COMMIT) and added_manual_res.startswith(AUTHOR_COMMIT)
    assert added_manual_old.startswith(MANUAL_FIRST_COMMIT)
    blob_author = git("ls-tree", "-l", UPSTREAM_HEAD, "resources/full_music_pieces.csv").split()
    blob_author_size = int(blob_author[3])
    autocrlf = git("config", "--get", "core.autocrlf").strip()
    root_split = GM / "full_music_pieces_youtube_similarity_pianosoloprob_split.csv"
    root_split_blob = git("hash-object", "--no-filters", str(root_split)).strip()
    upstream_split_blob = git("rev-parse", f"{UPSTREAM_HEAD}:resources/full_music_pieces_youtube_similarity_pianosoloprob_split.csv").strip()
    manual_users = git("grep", "-n", "composers_manually_checked", UPSTREAM_HEAD, "--", ".", ":!*.csv").strip().splitlines()
    nationalities = ast.literal_eval((GM / "config.py").read_text(encoding="utf-8").split("=", 1)[1].strip())
    assert "British" in nationalities

    # ================================================================== header
    w("# 原始数据表的来历检查")
    w("")
    w("**服务于用途 A（语料库偏差分析）。** 只读检查，没有改任何匹配，没有运行外部文件夹里的任何脚本。")
    w("")
    w(f"- 脚本：bias_data_provenance.py，SHA-256 前 8 位 **{script_sha}**；运行时间 {datetime.now():%Y-%m-%d %H:%M}。")
    w("- 名字（用户 2026-11-18 定的）：")
    w("  - **作者候选表**：GiantMIDI 作者候选表（2022 年仓库发布），GiantMIDI candidate list (authors' release, 2022)。文件 resources/full_music_pieces.csv。")
    w("  - **复现表**：GiantMIDI 候选表（2026 年复现），GiantMIDI candidate list (our 2026 re-run)。就是 raw/full_music_pieces.tsv。"
      "项目里其他报告和总表写的 \"GiantMIDI\" 都指这一份。")
    w("  - **人工核对表**：GiantMIDI 作者人工核对的作曲家表，文件 composers_manually_checked.csv。")
    w("  - 三样都不是 GiantMIDI-Piano（作者最终发布的 MIDI 语料库）。错误只算到实际出现它的那张表头上。")
    w("- 外部文件夹只读：")
    w(f"  - GiantMIDI：{GM}")
    w(f"  - IMSLP：{IM}")
    w("  - git 命令都加了 --no-optional-locks，只用 remote、log、status、diff、ls-tree、grep、rev-parse、hash-object（不写对象）、config --get。")
    w("- [已核对] 表示脚本直接算出或读代码看到的；[推测] 表示推断，没有直接证据。")
    w("")

    # ================================================================== 1
    w("## 1. 文件清单")
    w("")
    w("修改时间是文件系统记的最后修改时间，**不一定是生成时间**（例如从 git 检出的文件，修改时间是检出那天）。")
    w("")
    rows = []
    for label, p in raw_files.items():
        df = {"raw/imslp_piano_solo.csv": imslp, "raw/imslp_piano_solo_with_year.csv": imslp_wy,
              "raw/maestro-v3.0.0.csv": maestro, "raw/full_music_pieces.tsv": repro}[label]
        cols = [c for c in df.columns if c != "key"]
        rows.append([label, f"{len(df):,}", "、".join(cols), encoding_of(p), f"{p.stat().st_size:,}", sha8(p), mtime(p)])
    for label, p, df in (("（外部）GiantMIDI/resources/full_music_pieces.csv", AUTHOR_TABLE, author),
                         ("（外部）GiantMIDI/resources/composers_manually_checked.csv", MANUAL_TABLE, manual)):
        cols = [c for c in df.columns if c != "key"]
        rows.append([label, f"{len(df):,}", "、".join(cols), encoding_of(p), f"{p.stat().st_size:,}", sha8(p), mtime(p)])
    w(md_table(["文件", "行数（不含表头）", "列", "编码", "大小（字节）", "SHA-256 前 8 位", "修改时间"], rows))
    w("")
    crlf_extra = AUTHOR_TABLE.stat().st_size - blob_author_size
    w(f"- 作者候选表：git 里的版本（提交 {AUTHOR_COMMIT}）是 {blob_author_size:,} 字节、LF 换行；这台电脑上的文件是 "
      f"{AUTHOR_TABLE.stat().st_size:,} 字节、CRLF 换行，多出 {crlf_extra:,} 字节，正好等于行数加表头 "
      f"{len(author) + 1:,}（core.autocrlf = {autocrlf}，检出时把 LF 换成 CRLF）。所以 d8c57ea3 是检出后文件的指纹，"
      "内容和作者提交的一样，只是换行符不同。[已核对]")
    assert crlf_extra == len(author) + 1
    w(f"- 作者候选表最早出现在提交 {added_author.replace('|', '，')}。")
    w(f"- 人工核对表：最早出现在 manual_labels/composers_manually_checked.csv（提交 {added_manual_old.replace('|', '，')}）；"
      f"提交 {added_manual_res.replace('|', '，')} 又在 resources/ 放了一份，两份 SHA-256 都是 {sha8(MANUAL_TABLE)}。")
    w(f"- 复现表 raw/full_music_pieces.tsv 和 GiantMIDI 文件夹里的 demo_full 2026-09-16/full_music_pieces.csv 逐字节相同"
      f"（都是 {sha8(REPRO_COPY)}）。[已核对]")
    assert sha8(REPRO_COPY) == sha8(raw_files["raw/full_music_pieces.tsv"])
    for name in ("imslp_piano_solo.csv", "imslp_piano_solo_with_year.csv"):
        assert sha8(IM / name) == sha8(RAW_DIR / name)
    w("- raw/imslp_piano_solo.csv、raw/imslp_piano_solo_with_year.csv 和 IMSLP 文件夹里的同名文件逐字节相同。[已核对]")
    # with_year subset check
    wy_set = set(map(tuple, imslp_wy[["Work Title", "Composer", "Year", "URL"]].values.tolist()))
    sub = imslp[imslp["Year"] != ""]
    sub_set = set(map(tuple, sub[["Work Title", "Composer", "Year", "URL"]].values.tolist()))
    w(f"- imslp_piano_solo_with_year.csv 的 {len(imslp_wy):,} 行，和 imslp_piano_solo.csv 里 Year 非空的 {len(sub):,} 行，"
      f"四列完全相同的集合{'一致' if wy_set == sub_set else '不一致'}。它的表头每个列名带引号，和 imslp_crawler.py 写出的格式不同，"
      "IMSLP 文件夹里没有写它的脚本，所以它是用别的工具从总表筛出来的，不是另一次抓取。[已核对：集合比较；工具是什么不知道]")
    assert wy_set == sub_set and len(imslp_wy) == len(sub)
    w("")

    # ================================================================== 2
    w("## 2. 作者候选表和复现表的比较")
    w("")
    rows = []
    for label, df, k in (("作者候选表（2022）", author, ka), ("复现表（2026）", repro, kr)):
        n = k["n"]
        rows.append([label, f"{len(df):,}", f"{len(k):,}", f"{int(n.max()):,}", f"{int((n == 200).sum()):,}",
                     f"{int((n > 200).sum()):,}", f"{int(n.median())}", f"{int((n == 1).sum()):,}"])
    w(md_table(["表", "行数", "作曲家 key", "每人最多几行", "恰好 200 行", "超过 200 行", "中位数", "只有 1 行"], rows))
    w("")
    both_keys = ka.index.intersection(kr.index)
    w(f"- 作曲家 key（\"姓, 名\"，字符串完全相同）：两边都有 {len(both_keys):,} 个；只在作者候选表 {len(ka) - len(both_keys):,} 个；"
      f"只在复现表 {len(kr) - len(both_keys):,} 个。")
    pa = set(zip(author["key"], author["music"]))
    pr = set(zip(repro["key"], repro["music"]))
    a_in_r = int(pd.Series([(k, m) in pr for k, m in zip(author["key"], author["music"])]).sum())
    r_in_a = int(pd.Series([(k, m) in pa for k, m in zip(repro["key"], repro["music"])]).sum())
    w(f"- （作曲家 key, music）完全相同的行：作者候选表 {len(author):,} 行里有 {a_in_r:,} 行（{pct(a_in_r, len(author))}）在复现表出现；"
      f"复现表 {len(repro):,} 行里有 {r_in_a:,} 行（{pct(r_in_a, len(repro))}）在作者候选表出现。")
    w(f"- 每张表内部（key, music）重复的行：作者候选表 {len(author) - len(pa):,}，复现表 {len(repro) - len(pr):,}。")
    w("")
    for label, k_this, k_other in (("只在作者候选表", ka, kr), ("只在复现表", kr, ka)):
        only = k_this.loc[k_this.index.difference(k_other.index)].sort_values("n", ascending=False).head(20)
        w(f"**{label}的作曲家，按行数前 20：**")
        w("")
        w(md_table(["作曲家 key", "行数"], [[k, f"{int(r.n):,}"] for k, r in only.iterrows()]))
        w("")
    diff = pd.DataFrame({"a": ka.loc[both_keys, "n"], "r": kr.loc[both_keys, "n"]})
    diff["d"] = diff["r"] - diff["a"]
    top = diff.reindex(diff["d"].abs().sort_values(ascending=False).index).head(20)
    w("**两边都有、行数差最多的前 20：**")
    w("")
    w(md_table(["作曲家 key", "作者候选表行数", "复现表行数", "差（复现减作者）"],
               [[k, f"{int(r.a):,}", f"{int(r.r):,}", f"{int(r.d):+,}"] for k, r in top.iterrows()]))
    w("")
    over200_author = int((ka["n"] > 200).sum())
    capped = kr[kr["n"] == 200]
    capped_more = int((ka.reindex(capped.index)["n"] > 200).sum())
    w(f"复现表里恰好 200 行的 {len(capped):,} 位，在作者候选表里有 {capped_more:,} 位超过 200 行。作者候选表超过 200 行的共 "
      f"{over200_author:,} 位，复现表 0 位。原因见第 6.1 节。")
    w("")

    # ================================================================== 3
    w("## 3. 是不是只有钢琴曲（关键词粗查）")
    w("")
    w("**这只是粗略证据。** 标题里出现 Song、Organ 之类的词，不一定说明不是钢琴曲（例如钢琴改编的歌曲、写给\"organ or piano\"的曲子）；"
      "没出现也不说明就是钢琴独奏。匹配不分大小写，按词首匹配（Symphony 也算 Symphonie，Lied 也算 Lieder）。"
      "\"without words\"、\"ohne Worte\"、\"sans paroles\"（连同前面的 Song、Lied、Romance、Chanson）先从标题里去掉再匹配。")
    w("")
    w("IMSLP 用的标题是 src_title（URL 解码、去掉末尾 \"(作曲家)\"）。两张 GiantMIDI 表的 music 列，按 dataset.py 的代码也是 IMSLP "
      "作品页的页名去掉 \"(姓, 名)\"，所以三者是同一种标题。")
    w("")
    st = [src_title(u, c) for u, c in zip(imslp["URL"], imslp["Composer"])]
    imslp["src_title"] = [t for t, _ in st]
    n_suffix_missing = sum(1 for _, ok in st if not ok)
    hits = {"作者候选表": keyword_hits(author["music"]), "复现表": keyword_hits(repro["music"]),
            "imslp_piano_solo（src_title）": keyword_hits(imslp["src_title"])}
    totals = {"作者候选表": len(author), "复现表": len(repro), "imslp_piano_solo（src_title）": len(imslp)}
    rows = []
    for lab, rx, added in KEYWORDS:
        rows.append([lab + ("（Claude 补）" if added else ""), f"`{rx}`"]
                    + [f"{int(h[lab].sum()):,}（{pct(int(h[lab].sum()), totals[t])}）" for t, h in hits.items()])
    rows.append(["**至少命中一个**", ""] + [f"**{int(h.any(axis=1).sum()):,}（{pct(int(h.any(axis=1).sum()), totals[t])}）**"
                                          for t, h in hits.items()])
    rows.append(["只算用户给的 18 个词", ""]
                + [f"{int(h[[k for k, _, a in KEYWORDS if not a]].any(axis=1).sum()):,}" for h in hits.values()])
    w(md_table(["词", "正则"] + list(hits), rows))
    w("")
    w(f"Claude 补的词：{'、'.join(k for k, _, a in KEYWORDS if a)}。IMSLP 有 {n_suffix_missing:,} 行的 URL 末尾不是 \"(Composer)\"，"
      "这些行的 src_title 就是整个页名。")
    w("")
    for t, df in (("作者候选表", author), ("复现表", repro)):
        h = hits[t]
        idx = list(h.index[h.any(axis=1)])
        pick = sorted(rng.sample(idx, 20))
        w(f"**{t}：随机 20 行命中的（随机种子 {SEED}）**")
        w("")
        w(md_table(["作曲家 key", "music", "命中的词"],
                   [[df.at[i, "key"], df.at[i, "music"], "、".join(c for c in h.columns if h.at[i, c])] for i in pick]))
        w("")

    # ================================================================== 4
    w("## 4. imslp_piano_solo.csv 的行在两张 GiantMIDI 表里出现了多少")
    w("")
    w("作曲家 key（IMSLP 的 Composer 原样，对 GiantMIDI 的 \"姓, 名\"）和标题都完全相同才算，不做任何规范化。")
    w("")
    rows = []
    for t, df in (("作者候选表", author), ("复现表", repro)):
        pairs = set(zip(df["key"], df["music"]))
        by_src = pd.Series([(c, s) in pairs for c, s in zip(imslp["Composer"], imslp["src_title"])])
        by_wt = pd.Series([(c, s) in pairs for c, s in zip(imslp["Composer"], imslp["Work Title"])])
        keys_in = imslp["Composer"].isin(set(df["key"]))
        rows.append([t, f"{int(keys_in.sum()):,}（{pct(int(keys_in.sum()), len(imslp))}）",
                     f"{int(by_src.sum()):,}（{pct(int(by_src.sum()), len(imslp))}）",
                     f"{int(by_wt.sum()):,}（{pct(int(by_wt.sum()), len(imslp))}）",
                     f"{int((by_src | by_wt).sum()):,}（{pct(int((by_src | by_wt).sum()), len(imslp))}）"])
    w(md_table(["表", "作曲家 key 在表里的行", "src_title 相同", "Work Title 相同", "两者之一"], rows))
    w("")
    w(f"分母是 imslp_piano_solo.csv 的 {len(imslp):,} 行。")
    w("")

    # ================================================================== 5
    w("## 5. 国籍和生卒年")
    w("")
    w("\"标错\"的口径：nationality 写 British，但阶段 3 作曲家总表的 nationality_approx 不是 United Kingdom、England、Scotland、"
      "Wales、Northern Ireland、Ireland。MB 的国家只来自 usable_for_corpus = yes 的阶段 1 匹配（composer_map_giantmidi.csv），"
      "那张表的 key 是复现表的 key。注意：移民作曲家（例如生在德国、在英国发展）按这个口径也会算\"标错\"，不一定是错。")
    w("")

    # connect author keys and manual names to MB
    def mb_of(keys) -> pd.DataFrame:
        return pd.DataFrame(index=list(keys)).join(mb_nat, how="left")

    # manual table -> key via flipped name
    flip_index: dict[str, set[str]] = {}
    for k in set(ka.index) | set(kr.index):
        flip_index.setdefault(normalize(flip_comma_name(k)), set()).add(k)
    manual["norm"] = manual["composer_name"].map(normalize)
    manual["keys"] = manual["norm"].map(lambda n: flip_index.get(n, set()))
    manual["n_keys"] = manual["keys"].map(len)
    m_one = manual[manual["n_keys"] == 1].copy()
    m_one["key"] = m_one["keys"].map(lambda s: next(iter(s)))
    m_none, m_many = int((manual["n_keys"] == 0).sum()), int((manual["n_keys"] > 1).sum())
    dup_key = m_one["key"].duplicated(keep=False)
    m_one_u = m_one[~dup_key]

    def british_wrong(k: pd.DataFrame) -> pd.DataFrame:
        j = k.join(mb_nat, how="inner")
        return j[(j["nat"] == "British") & ~j["nationality_approx"].isin(UK_IE)]

    wa, wr = british_wrong(ka), british_wrong(kr)
    m_k = m_one_u.set_index("key")[["composer_name", "nationality", "birth", "death"]].rename(columns={"nationality": "nat"})
    m_k["n"] = ka["n"].reindex(m_k.index).fillna(kr["n"].reindex(m_k.index)).fillna(0).astype(int)
    wm = british_wrong(m_k)
    assert (len(wa), int(wa["n"].sum())) == EXPECTED["author_british_wrong"], (len(wa), int(wa["n"].sum()))
    assert (len(wr), int(wr["n"].sum())) == EXPECTED["repro_british_wrong"], (len(wr), int(wr["n"].sum()))

    w("### 5.1 怎么连到 MB")
    w("")
    a_in_map = ka.index.isin(mb_nat.index)
    w(f"- 作者候选表：key 格式和复现表相同，直接按 key 连。{len(ka):,} 个 key 里 {int(a_in_map.sum()):,} 个连上有国家的 MB 作曲家；"
      f"{int((~ka.index.isin(kr.index)).sum()):,} 个 key 复现表里没有，所以连不上；其余是复现表里有、但阶段 1 没配上或配上了没有国家。")
    w(f"- 人工核对表：composer_name 是 \"名 姓\"。做法：把两张候选表的全部 key 用阶段 1 的 flip_comma_name 翻成 \"名 姓\"，"
      f"两边都用阶段 1 的 normalize 规范化后比。{len(manual):,} 个名字里：对上恰好一个 key 的 {len(m_one):,} 个；"
      f"对上多个 key 的 {m_many:,} 个；一个都对不上的 {m_none:,} 个；"
      f"对上一个 key、但那个 key 同时被别的名字对上的 {int(dup_key.sum()):,} 个。只用 {len(m_one_u):,} 个一对一的；"
      f"其中 {int(m_one_u['key'].isin(mb_nat.index).sum()):,} 个连上有国家的 MB 作曲家。")
    w("")
    w("### 5.2 British 但 MB 不是英国或爱尔兰")
    w("")
    rows = []
    for t, wdf, base in (("作者候选表", wa, ka), ("复现表", wr, kr), ("人工核对表", wm, m_k)):
        jb = base.join(mb_nat, how="inner")
        rows.append([t, f"{len(jb):,}", f"{int((jb['nat'] == 'British').sum()):,}", f"{len(wdf):,}",
                     f"{int(wdf['n'].sum()):,}" if t != "人工核对表" else "（没有行数）"])
    w(md_table(["表", "连上有国家的 MB 作曲家", "其中标 British", "British 但 MB 不是英国或爱尔兰", "行数"], rows))
    w("")
    w(f"两张候选表都标错的 {len(wa.index.intersection(wr.index)):,} 位；只有作者候选表标错的 {len(wa.index.difference(wr.index)):,} 位；"
      f"只有复现表标错的 {len(wr.index.difference(wa.index)):,} 位。")
    w("")

    def wrong_rows(wdf: pd.DataFrame, n_label: str, top: int) -> list[list]:
        out = []
        for k, r in wdf.sort_values(["n", "nationality_approx"], ascending=[False, True]).head(top).iterrows():
            out.append([k, f"{int(r.n):,}", r.nationality_approx, f"{r.mb_birth_year}-{r.mb_death_year}"])
        return out

    for t, wdf in (("作者候选表", wa), ("复现表", wr)):
        w(f"**{t}：按行数前 30**")
        w("")
        w(md_table(["作曲家 key", "行数", "MB 的国家", "MB 生卒年"], wrong_rows(wdf, "n", 30)))
        w("")
    w("**人工核对表：全部（行数取作者候选表的行数，作者候选表没有就取复现表的）**")
    w("")
    w(md_table(["作曲家 key", "人工核对表的名字", "行数", "MB 的国家", "MB 生卒年"],
               [[k, r.composer_name, f"{int(r.n):,}", r.nationality_approx, f"{r.mb_birth_year}-{r.mb_death_year}"]
                for k, r in wm.sort_values("n", ascending=False).iterrows()]))
    w("")

    w("### 5.3 作者候选表标错的，人工核对表改了没有")
    w("")
    fixed, changed_bad, still, absent = [], [], [], []
    for k, r in wa.iterrows():
        if k not in m_k.index:
            absent.append(k)
            continue
        mn = m_k.at[k, "nat"]
        strict = NATIONALITY_MAP.get(mn, ([], []))[0]
        if mn == "British":
            still.append(k)
        elif r.nationality_approx in strict:
            fixed.append(k)
        else:
            changed_bad.append(k)
    w(f"作者候选表标错的 {len(wa):,} 位里：人工核对表里找不到（或没能一对一连上）的 {len(absent):,} 位；"
      f"改成和 MB 一致的 {len(fixed):,} 位；改了但仍和 MB 不一致（含 unknown 和对照表外的值）的 {len(changed_bad):,} 位；"
      f"仍是 British 的 {len(still):,} 位。国籍形容词和 MB 国家的对照表沿用 out/bias_chapter/unmatched_check.md C.2 节的严格口径。")
    w("")
    rows = []
    for k in sorted(still + changed_bad, key=lambda x: -int(wa.at[x, "n"])):
        rows.append([k, f"{int(wa.at[k, 'n']):,}", m_k.at[k, "nat"], wa.at[k, "nationality_approx"],
                     "仍是 British" if k in still else "改了，仍不一致"])
    w("**人工核对后仍不对的（全部）：**")
    w("")
    w(md_table(["作曲家 key", "作者候选表行数", "人工核对表的国籍", "MB 的国家", "情况"], rows) if rows else "（没有）")
    w("")
    if absent:
        w("人工核对表里找不到的：" + "；".join(f"{k}（{int(wa.at[k, 'n']):,} 行）" for k in absent) + "。")
        w("")

    w("### 5.4 生卒年明显不可能的")
    w("")
    w("按作曲家算（每个 key 只有一组生卒年，脚本已断言）。unknown 不算问题；\"不是四位数\"指既不是 unknown 也不是四位数字。")
    w("")
    probs = {}
    for t, base in (("作者候选表", ka), ("复现表", kr), ("人工核对表", manual.set_index("composer_name"))):
        b = base.rename(columns={"nat": "nationality"})[["birth", "death"]]
        probs[t] = (base, year_problems(b))
    cats = list(next(iter(probs.values()))[1].columns)
    rows = []
    for c in cats:
        row = [c]
        for t, (base, p) in probs.items():
            n_keys = int(p[c].sum())
            row.append(f"{n_keys:,}" + (f"（{int(base.loc[p[c], 'n'].sum()):,} 行）" if "n" in base.columns else ""))
        rows.append(row)
    w(md_table(["问题", "作者候选表", "复现表", "人工核对表"], rows))
    w("")
    for c in cats:
        for t, (base, p) in probs.items():
            sel = base.loc[p[c]]
            if sel.empty:
                continue
            if "n" in sel.columns:
                sel = sel.sort_values("n", ascending=False).head(10)
                body = [[k, f"{int(r.n):,}", r.birth, r.death] for k, r in sel.iterrows()]
                head = ["作曲家 key", "行数", "birth", "death"]
            else:
                sel = sel.sort_index().head(10)
                body = [[k, "", r.birth, r.death] for k, r in sel.iterrows()]
                head = ["名字", "（没有行数，按名字排）", "birth", "death"]
            w(f"**{c}：{t}，前 10**")
            w("")
            w(md_table(head, body))
            w("")

    w("### 5.5 人工核对表在作者流程里是干什么用的")
    w("")
    w("只看仓库里的 README、文档和引用它的代码：")
    w("")
    for u in manual_users:
        w(f"- 上游代码里引用它的地方：`{u}`")
    w("- calculate_statistics.py 的 plot_nationalities 读它，画作曲家国籍的柱状图（输出 results/nationalities.pdf）；函数说明写着 "
      "\"All composers nationalities, birhs, and deaths are manually checked.\"。[已核对：读代码]")
    w(f"- 上游 README 写 GiantMIDI-Piano 有 \"10,855 MIDI files of 2,786 composers\"；人工核对表正好 {len(manual):,} 行。"
      "所以它很可能是最终语料库里那 2,786 位作曲家的人工核对名单，用于论文里的国籍统计。[推测：只是数字相同]")
    w("- 仓库里没有代码用它去改写候选表的 nationality、birth、death；dataset.py 不读它。[已核对：上游代码里只有上面这一处引用]")
    w("")

    # ================================================================== 6
    w("## 6. 生成脚本")
    w("")
    w("### 6.1 GiantMIDI 文件夹")
    w("")
    w("**git 状态** [已核对]")
    w("")
    w("```")
    w(remotes.strip())
    w("```")
    w("")
    w(f"- 工作区：git status 有 {len(status.strip().splitlines()) if status.strip() else 0} 处未提交的改动，也就是你的改动都已提交。")
    w(f"- 上游（bytedance）最后一个提交是 {UPSTREAM_HEAD}（2022-01-21）。之后是你的 {len(commits_local)} 个提交：")
    w("")
    w(md_table(["提交", "日期", "作者", "说明"], [c.split("|", 3) for c in commits_local]))
    w("")
    w(f"- 和上游 {UPSTREAM_HEAD} 比，改动的文件（不列 demo_full 2026-09-16/ 下缓存的 {n_cached_pages:,} 个 IMSLP 页和 Wikipedia 页）：")
    w("")
    w(md_table(["状态", "文件"], [c.split("\t", 1) for c in changed_small]))
    w("")
    w("  - M 是修改，A 是新加。代码只改了 dataset.py；新加的 .py 有 IMSLP Parsel.py（用 IMSLP API 取一个作品页的 wikitext、打印前 1000 字，"
      "不写文件）和 scripts/ 下两个比较脚本（把生成的表和参考表按作曲家比国籍、生卒年），都不参与生成复现表。")
    same_split = root_split_blob.startswith(upstream_split_blob[:40])
    w(f"  - 根目录的 full_music_pieces_youtube_similarity_pianosoloprob_split.csv 是你在 6be70a9a 加的；按原始字节算的 git 对象号"
      f"{'和' if same_split else '不同于'}上游 resources/ 下同名文件的对象号{'相同，也就是同一份内容（LF 换行）' if same_split else ''}。[已核对]")
    w("")
    w(f"**dataset.py 的改动，逐处列出**（`git diff {UPSTREAM_HEAD} HEAD -- dataset.py`，共 {len(hunks)} 处）[已核对：读 diff]")
    w("")
    w(md_table(["#", "上游行号", "现在行号", "改了什么"], [[i + 1, a, b, note] for i, ((a, b), note) in enumerate(zip(hunks, HUNK_NOTES))]))
    w("")
    w("**候选表是怎么生成的**（create_meta_csv）[已核对：读代码，上游和你的版本这部分逻辑相同]")
    w("")
    w("- 写表的是 dataset.py 的 create_meta_csv，输出 workspace/full_music_pieces.csv，tab 分隔，列 surname、firstname、music、nationality、birth、death。"
      "函数说明写着 \"This csv collects 144,079 music pieces\"，和作者候选表的行数相同。")
    w("- 作曲家：download_imslp_htmls 下载 IMSLP 的 Category:Composers 页，从页里的 JavaScript 数据取全部 \"姓, 名\"，再逐个下载作曲家分类页"
      "（https://imslp.org/wiki/Category:姓,_名）。surname、firstname 来自这个文件名。")
    w("- music：get_music_names_from_imslp 从作曲家分类页里取所有 class 为 categorypagelink 的链接的 title（即作品页名），"
      "再去掉末尾的 \"(姓, 名)\"。只看 catpagejs 脚本之前的部分。页上有 \"next 200\" 链接就下载下一页，递归地读下去。"
      "它不判断是不是钢琴曲，作曲家分类页上的全部作品都收。")
    w("- nationality、birth、death：download_wikipedia_htmls 在 IMSLP 作曲家页上找 \"Detailed biography\" 的链接，下载那个 Wikipedia 页。"
      "get_composer_info_from_wikipedia 只读 Wikipedia 页源码里的 wgCategories（页面底部分类表的机器版本），把全部分类名连成一句话，"
      "用 NLTK 分词、标词性，然后：")
    w("  - nationality = 第一个被标成形容词（JJ）、而且在 config.py 的 nationalities 列表里的词；")
    w("  - 所有被标成数字（CD）的词取前 4 位，落在 1000 到 9999 的都算年份；排序后最小的是 birth，第二小的是 death；")
    w("  - 没有 Wikipedia 页、页里没有 wgCategories、或者找不到，就写 unknown（年份少于 2 个时 birth 和 death 都写 unknown）。")
    w("- 分类表里不只有\"波兰作曲家\"这类内容分类，还有 Wikipedia 自己的维护分类，例如 \"Use British English from July 2019\""
      "（这篇条目用英式拼写）、\"Use dmy dates from November 2025\"（日期格式）、\"Pages with German IPA\"。代码不区分这两种。")
    w("")
    # wiki evidence
    w("**British 错误的来源：看缓存的 Wikipedia 页** [已核对：读 demo_full 2026-09-16/wikipedias/ 里对应作曲家的缓存页]")
    w("")
    w("下面只是近似：按分类表的顺序找第一个整词是 config.py 国籍词的分类，没有跑 NLTK 的词性标注（dataset.py 还要求这个词被标成 JJ）。")
    w("")
    ev_rows = []
    n_first_british_eng = 0
    n_have_page = 0
    for k in wr.sort_values("n", ascending=False).index:
        cats = wg_categories(DEMO / "wikipedias" / f"{k}.html")
        if cats is None:
            continue
        n_have_page += 1
        word, cat = first_nationality_category(cats, nationalities)
        if word == "British" and "British English" in cat:
            n_first_british_eng += 1
        if len(ev_rows) < 15:
            ev_rows.append([k, word or "（无）", cat or "（无）"])
    w(f"复现表标错的 {len(wr):,} 位里，{n_have_page:,} 位有缓存的 Wikipedia 页；其中 {n_first_british_eng:,} 位分类表里第一个带国籍词的分类是"
      "\"Use British English ...\"或\"All Wikipedia articles written in British English\"这类维护分类。按行数前 15：")
    w("")
    w(md_table(["作曲家 key", "第一个国籍词", "它所在的分类"], ev_rows))
    w("")
    for k in ("Chopin, Frédéric", "Liszt, Franz"):
        cats = wg_categories(DEMO / "wikipedias" / f"{k}.html") or []
        word, cat = first_nationality_category(cats, nationalities)
        w(f"- {k}：复现表写 {kr.at[k, 'nat']}，作者候选表写 {ka.at[k, 'nat']}；缓存页里第一个国籍词是 {word}，在分类 \"{cat}\"。")
    w("")
    w("所以：")
    w("- [已核对：读代码] British 这类错误出自 dataset.py 原本的取国籍方法：它把 Wikipedia 的维护分类（\"Use British English\"，"
      "说的是条目用英式拼写）当成国籍。你的改动没有碰这段逻辑。作者候选表里 Bach、Saint-Saëns 等也是 British，说明 2022 年作者自己跑时就有这个问题。")
    w("- [推测] 复现表比作者候选表多出的 British 错误（例如 Chopin、Beethoven、Mozart），最可能是 Wikipedia 页面变了：这几年更多条目加了"
      "\"Use British English\" 标记，或者分类表的顺序变了。代码看不出别的原因。作者 2020 到 2022 年抓的 Wikipedia 页不在仓库里，没法直接核对。")
    w("- [已核对：读代码] 生卒年也有同样的问题：\"Use dmy dates from November 2025\" 这类维护分类里的年份也会被当成生卒年。复现表 Byrd 的 1623-2013、"
      "作者候选表的 1623-1911 都是这种情况的典型表现 [推测：没有逐个查 Byrd 的缓存页]。")
    w("- [推测] 你的改动里，normalize_wikipedia_url 把指向其他语言版 Wikipedia 的链接换成英文版同名页，可能让少数作曲家取到另一个页面；"
      "影响多大没有算。")
    w("")
    # cap 200
    w("**每人最多 200 行是怎么来的**")
    w("")
    tmp = GM / "_tmp.html"
    tmp_bytes = tmp.read_bytes()
    is_gzip = tmp_bytes[:2] == b"\x1f\x8b"
    tmp_title = ""
    if is_gzip:
        t = gzip.decompress(tmp_bytes).decode("utf-8", errors="replace")
        m = re.search(r"<title>(.*?)</title>", t, flags=re.S)
        tmp_title = m.group(1).strip() if m else ""
    n_capped_page, n_capped_next = 0, 0
    for k in capped.index:
        p = DEMO / "htmls" / f"{k}.html"
        if not p.is_file():
            continue
        n_capped_page += 1
        text = p.read_text(encoding="utf-8", errors="replace")
        cut = re.search(r"</div><script>if\(typeof catpagejs=='undefined'\)", text)
        head = text[: cut.start()] if cut else text
        if "next 200" in head:
            n_capped_next += 1
    w("- [已核对：读代码] 上游代码没有 200 行上限：IMSLP 分类页每页列 200 个作品，代码看到 \"next 200\" 就下载下一页、递归读下去。"
      f"作者候选表有 {over200_author:,} 位超过 200 行（Bach {int(ka.at['Bach, Johann Sebastian', 'n']):,} 行）。")
    w(f"- [已核对] 复现表恰好 200 行的 {len(capped):,} 位里，{n_capped_page:,} 位有缓存的 IMSLP 作曲家页，其中 {n_capped_next:,} 位的页上"
      "（catpagejs 之前）确实有 \"next 200\" 链接，也就是说下一页存在，代码也会去下载。")
    w(f"- [已核对] 翻页下载写到 GiantMIDI 文件夹根目录的 _tmp.html（每次覆盖）。留下的这个文件 {len(tmp_bytes):,} 字节，"
      f"{'是 gzip 压缩的' if is_gzip else '不是 gzip'}，解压后标题是 \"{tmp_title}\"，是 IMSLP 的人机验证页，不是作品列表。"
      "修改时间 " + mtime(tmp) + "，和复现表的修改时间同一分钟。")
    w("- [已核对：读代码] download_url 用 urllib 下载，不处理 gzip；read_text_file 解不出 utf-8 时会退到别的编码，得到乱码；"
      "乱码里找不到作品链接，于是这一页贡献 0 行，而且不报错。")
    w("- [推测] 所以 200 行上限不是上游代码本来就有的，也不是你改动的逻辑造成的，而是 2026 年复现时 IMSLP 对翻页请求返回了人机验证页"
      "（只有最后一次翻页留下了证据，前面的翻页是不是都被拦，只能从\"没有一个人超过 200 行\"推断）。上游用 wget 时如果遇到同样的验证页，结果也会一样。")
    w("")
    # single-name bug
    html_names = sorted(p.name for p in (DEMO / "htmls").iterdir() if p.is_file())
    single = [n[:-5] for n in html_names if len(n[:-5].split(", ")) != 2]
    single_set = set(single)
    pat = re.compile(r" \(([^(),]+)\)$")
    rows_single = {}
    for t, df in (("作者候选表", author), ("复现表", repro)):
        m = df["music"].str.extract(pat, expand=False)
        rows_single[t] = int(m.isin(single_set).sum())
    # exact signature in the re-run: rows of single-name page S sit under the last two-part name before S
    # (same sort as create_meta_csv) and still end with " (S)"
    prev_key, n_sig_pages, n_sig_rows = None, 0, 0
    sig_examples = []
    repro_keyed = repro.assign(tail=repro["music"].str.extract(pat, expand=False).fillna(""))
    tail_counts = repro_keyed.groupby(["key", "tail"]).size()
    for n in html_names:
        stem = n[:-5]
        parts = stem.split(", ")
        if len(parts) == 2:
            prev_key = stem
            continue
        if prev_key is None:
            continue
        c = int(tail_counts.get((prev_key, stem), 0))
        if c:
            n_sig_pages += 1
            n_sig_rows += c
            if len(sig_examples) < 5:
                sig_examples.append(f"\"{stem}\" 的 {c} 行记在 {prev_key} 名下")
    w("**另一个上游代码的问题：只有一个名字的作曲家** [已核对：读代码；行数是脚本算的]")
    w("")
    w("- create_meta_csv 里，文件名不能按 \", \" 拆成姓和名的（例如 \"Abing.html\"、\"Anglicanus.html\"），surname 和 firstname 不会被重新赋值，"
      "沿用上一位作曲家的值。所以这些页上的作品被记到按字母排在它前面的那位作曲家名下，国籍和生卒年也用那位的；"
      "去掉 \"(姓, 名)\" 的那一步也对不上，作品名末尾会留下 \"(Abing)\" 这样的括号。上游和你的版本这里一样。")
    w(f"- 复现时缓存的 IMSLP 页里，这种只有一个名字的有 {len(single):,} 个。按代码的排序找\"排在前面的那位\"，再看他名下有没有末尾是 "
      f"\"(这个名字)\" 的作品：复现表里 {n_sig_pages:,} 个单名页的 {n_sig_rows:,} 行确实记在前一位作曲家名下 [已核对]。例："
      + "；".join(sig_examples) + "。")
    w(f"- 只按 music 末尾是 \"(这些名字之一)\" 粗数：作者候选表 {rows_single['作者候选表']:,} 行，复现表 {rows_single['复现表']:,} 行。"
      "这是上限：作曲家分类页上也列着他改编别人的作品，页名末尾是原作者，可能正好是这些名字之一。作者候选表没有缓存页，没法按排序精确核对。")
    w("")

    w("### 6.2 IMSLP 文件夹")
    w("")
    w("[已核对：读代码] 写 imslp_piano_solo.csv 的是 imslp_crawler.py（OUTPUT_FILE = \"imslp_piano_solo.csv\"），文件夹里只有这一个脚本：")
    w("")
    w("- 钢琴独奏的范围：用 IMSLP 的 MediaWiki API（https://imslp.org/api.php，list=categorymembers）取 **Category:For_piano** 里命名空间 0 的全部页面"
      "（作品页）。分类本身的含义是 IMSLP 定的，这里没有核对。")
    w("- 再按批（每批 50 页）用 API 取每页的 wikitext，从 GeneralInformation 模板里取字段：")
    w("  - 必须有 Instrumentation 字段；它（转小写后）含有 arr、4 hands、2 pianos、duet、orchestra、strings 任何一个子串的，丢掉。"
      "注意这是子串匹配，例如 \"arr\" 也会挡掉含有这三个字母的其他词。")
    w("  - Work Title：模板的 Work Title 字段（去掉 wiki 标记）。所以它没有作品号，作品号在页名里。")
    w("  - Composer：模板的 Composer 字段；没有就取页名末尾括号里的名字。")
    w("  - Year：依次取 \"Year/Date of Composition\"、\"First Publication\"、\"Year of First Publication\"，取到第一个非空的为止。"
      "**所以 Year 有时是创作年份，有时是首次出版信息**，这就是 CLAUDE.md 第 5 节里看到 \"1830 Mainz: Schott\" 这类值的原因。")
    w("  - URL：https://imslp.org/wiki/ 加页名（空格换下划线，再 URL 编码）。")
    w("- 没有每位作曲家的行数上限，也不碰 Wikipedia 和 YouTube，没有国籍和生卒年。")
    w("- 和 GiantMIDI 的 dataset.py 比：两者都从 IMSLP 出发，但代码没有共用部分。dataset.py 是下载 HTML 页面、从作曲家分类页取全部作品，"
      "不分乐器；imslp_crawler.py 用 API、从 Category:For_piano 取作品、按 Instrumentation 过滤。GiantMIDI 文件夹里的 IMSLP Parsel.py"
      "（取一个作品页的 wikitext 打印出来）和 imslp_crawler.py 用同样的 API 和请求头写法，看起来是它的试验版。[推测]")
    w("- IMSLP 文件夹里没有生成 imslp_piano_solo_with_year.csv 的脚本（见第 1 节）。")
    w("")

    w("### 6.3 读过的文件（方便引用确切版本）")
    w("")
    read_files = [
        (GM / "dataset.py", "全文"), (GM / "config.py", "全文（用 ast 读出国籍列表，没有 import）"),
        (GM / "README.md", "全文"), (GM / "calculate_statistics.py", "plot_nationalities 一段和 grep"),
        (GM / "IMSLP Parsel.py", "全文"), (GM / "scripts" / "compare_composer_metadata.py", "全文"),
        (GM / "scripts" / "compare_composers_by_country.py", "全文"), (GM / "_tmp.html", "解压后的标题"),
        (IM / "imslp_crawler.py", "全文"),
    ]
    w(md_table(["完整路径", "修改时间", "SHA-256 前 8 位", "读了什么"],
               [[str(p), mtime(p), sha8(p), how] for p, how in read_files]))
    w("")
    w(f"另外读了：作者候选表和人工核对表（全文，只出汇总）；demo_full 2026-09-16/wikipedias/ 下复现表标错作曲家的缓存页的 wgCategories"
      f"（{n_have_page:,} 个，另加 Chopin、Liszt）；demo_full 2026-09-16/htmls/ 下复现表恰好 200 行作曲家的缓存页（{n_capped_page:,} 个，只找 \"next 200\"）；"
      "htmls/ 的文件名列表。")
    w("")

    # ================================================================== 7
    w("## 7. 结论")
    w("")
    any_a = int(hits["作者候选表"].any(axis=1).sum())
    any_r = int(hits["复现表"].any(axis=1).sum())
    any_i = int(hits["imslp_piano_solo（src_title）"].any(axis=1).sum())
    w("- **三张表各是什么、不是什么。** [已核对：读代码和计数] 作者候选表（2022）和复现表（2026）都是 dataset.py 从 IMSLP 作曲家分类页取的全部作品名单，"
      "在搜 YouTube、判断钢琴独奏之前，所以是候选名单，不是 GiantMIDI-Piano 语料库，也不只有钢琴曲：标题命中非钢琴关键词的，"
      f"作者候选表 {pct(any_a, len(author))}、复现表 {pct(any_r, len(repro))}，而 imslp_piano_solo.csv 只有 {pct(any_i, len(imslp))}（粗略证据）。"
      "两张候选表的国籍和生卒年是从 Wikipedia 分类表自动猜的。人工核对表只有作曲家、没有作品，作者的统计脚本画国籍图时读的是它"
      "（它是不是最终语料库的作曲家名单，只是从 2,786 这个数字推测的）。imslp_piano_solo.csv 是你用 API 从 Category:For_piano 抓的，"
      "按编制字段过滤过，没有国籍和生卒年，Year 混着创作和出版信息。")
    w(f"- **对作者发布的数据能说什么。** [已核对] 作者候选表的自动国籍有系统性错误，原因是代码把 Wikipedia 的维护分类当成国籍。"
      f"作者候选表标错的 {len(wa):,} 位里，人工核对表能一对一连上的 {len(wa) - len(absent):,} 位，改对了 {len(fixed):,} 位，"
      f"仍是 British 的 {len(still):,} 位（其中 Benedict、Hopekirk 这类移民可能本来就算英国人，Brahms、Poulenc、Messager 明显是错的）。"
      "所以能说\"作者的自动国籍不可靠，人工核对表改掉了一部分\"，不能说人工核对表没有错误。")
    w("- **对复现表能说什么。** [已核对] 复现表和作者候选表不是同一份：作曲家更多（代码把首字母扩到带重音的字母；IMSLP 这几年也可能新增了作曲家，[推测]），"
      "但每人最多 200 行，原因是翻页请求拿到的是 IMSLP 的人机验证页（最后一次翻页的证据确凿，其余是推断）。所以复现表的行数不能代表作曲家的曲目多寡，"
      "它的国籍错误也比作者候选表多。本项目作曲家总表的国籍只用 MB，不受这些错误影响；但 out/bias_chapter/unmatched_check.md 的 C.4 节"
      "给 IMSLP 作曲家借用了复现表的国籍，会带上这些错误。")
    w("- **还不能说的。** 复现表多出的 British 错误是不是全由 Wikipedia 页面变化造成，作者 2020 到 2022 年抓的页面没有保存，没法证实；"
      "你记得作者回复\"只提供了 dataset.py\"，和仓库里有作者候选表这件事怎么对上，也还没弄清。")
    w("")

    # ------------------------------------------------------------------ checks and write
    text = "\n".join(L) + "\n"
    assert "\u2014" not in text, "em dash in report"
    assert not re.search(r"\b1\d{3}\.0\b", text), "year with .0 in report"
    assert (GM / ".git").stat().st_mtime == gm_git_mtime_before, "GiantMIDI .git changed during the run"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    assert args.out.read_text(encoding="utf-8") == text
    print(f"wrote {args.out} ({args.out.stat().st_size:,} bytes); script sha {script_sha}")


if __name__ == "__main__":
    main()
