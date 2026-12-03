"""Stage 2 title parser: one function for MAESTRO titles, MB work names and MB work aliases.

parse_title(text, scope) extracts catalogue numbers, "No." numbers, key, movement markers and genre words.
`scope` is the set of single-letter catalogues that are meaningful for the composers of the row
(e.g. {"k"} for Mozart, {"k", "l"} for Scarlatti, {"s", "r"} for Liszt); both sides of a comparison must be
parsed with the same scope. Run this file directly to execute the unit tests.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field

from stage1_composer_alignment import normalize

# single-letter catalogues are only read for these composers (surname after normalize())
LETTER_SCOPE = {
    "mozart": {"k"},
    "scarlatti": {"k", "l"},
    "schubert": {"d"},
    "liszt": {"s", "r"},
    "debussy": {"l"},
    "ravel": {"m"},
}
SUB = r"(?:\s*,?\s*(?:no|nr)\.?\s*(\d+)|\s*/\s*(\d+)(?![a-z0-9]))?"
# (catalogue, regex, kind)  kind: "sub" = optional sub-number groups 3/4, "alt" = slash gives alternative numbers
CATALOG_PATTERNS = [
    ("op", re.compile(r"\bop(?:us)?\.?\s*(?:posth(?:umous)?\.?\s*)?(\d+)([a-z]\b)?" + SUB), "sub"),
    ("bwv", re.compile(r"\bbwv\.?\s*(\d+)([a-z]\b)?"), "plain"),
    ("hob", re.compile(r"\bhob(?:oken)?\.?\s*([ivxl]+)\s*[:/ ]\s*(\d+)"), "hob"),
    ("woo", re.compile(r"\bwoo\.?\s*(\d+)"), "plain"),
    ("hwv", re.compile(r"\bhwv\.?\s*(\d+)([a-z]\b)?"), "plain"),
    ("bv", re.compile(r"\bbv\s*(?:b\s*)?(\d+)"), "plain"),
    ("sz", re.compile(r"\bsz\.?\s*(\d+)"), "plain"),
    ("k", re.compile(r"(?<![a-z])k(?:v|k)?\.?\s*(\d+)([a-z]\b)?((?:\s*/\s*\d+[a-z]?)*)"), "alt"),
    ("l", re.compile(r"(?<![a-z])l\.?\s*(\d+)"), "plain"),
    ("d", re.compile(r"(?<![a-z])d\.?\s*(\d{2,})([a-z]\b)?" + SUB), "sub"),
    ("s", re.compile(r"(?<![a-z])s\.?\s*(\d{2,})([a-z]\b)?" + SUB), "sub"),
    ("r", re.compile(r"(?<![a-z])r\.?\s*(\d{2,})([a-z]\b)?" + SUB), "sub"),
    ("m", re.compile(r"(?<![a-z])m\.?\s*(\d+)"), "plain"),
]
SCOPED = {"k", "l", "d", "s", "r", "m"}

GENRE_PATTERNS = {
    "sonatina": r"\bsonatin[ae]s?\b",
    "sonata": r"\bsonat[ae]s?\b",
    "etude": r"\betudes?\b|\bstud(?:y|ies)\b",
    "prelude": r"\bpreludes?\b|\bpraeludium\b|\bpreludio\b",
    "fugue": r"\bfug(?:ue|a|e)s?\b",
    "ballade": r"\bballades?\b",
    "nocturne": r"\bnocturnes?\b",
    "waltz": r"\bwaltz(?:es)?\b|\bvalses?\b|\bwalzer\b",
    "mazurka": r"\bmazurkas?\b",
    "polonaise": r"\bpolonaises?\b",
    "impromptu": r"\bimpromptus?\b",
    "scherzo": r"\bscherz[oi]\b",
    "variations": r"\bvariations?\b|\bvariationen\b|\bvar\.",
    "rhapsody": r"\brhapsod(?:y|ies|ie|ien)\b|\brapsod\w+\b",
    "fantasy": r"\bfantas(?:y|ia|ie|ies|ias)\b|\bfantaisie\b",
    "toccata": r"\btoccatas?\b",
    "partita": r"\bpartitas?\b",
    "suite": r"\bsuites?\b",
    "barcarolle": r"\bbarcaroll?es?\b",
    "berceuse": r"\bberceuses?\b",
    "rondo": r"\brond[oe]s?\b|\brondeau\b",
    "capriccio": r"\bcapric\w+\b",
    "intermezzo": r"\bintermezz[oi]\b",
    "bagatelle": r"\bbagatelles?\b",
    "concerto": r"\bconcert[oi]\b",
    "invention": r"\binventions?\b",
    "humoresque": r"\bhumores\w+\b",
    "arabesque": r"\barabes\w+\b",
    "tarantella": r"\btarantell?[ae]s?\b",
    "minuet": r"\bminuets?\b|\bmenuet\w*\b",
    "moment musical": r"\bmoments? musica\w+\b",
    "song without words": r"\bsongs? without words\b|\blied(?:er)? ohne worte\b",
    "transcendental": r"\btranscend\w+\b",
}
GENRES = {name: re.compile(pattern) for name, pattern in GENRE_PATTERNS.items()}  # whole words; used by key_genre
# genre check only (user rule 2026-11-16): genre words are matched as contained strings, not whole words
# (Konzertetüden contains etude, Fantasiestücke contains fantasie, Etüden contains etude), and two words are added:
# vals (waltz) and konzert (concerto). key_genre keeps the whole-word table GENRES above.
GENRE_CHECK_EXTRA = {"waltz": "vals", "concerto": "konzert"}
GENRES_CONTAINED = {name: re.compile(pattern.replace(r"\b", "") + (f"|{GENRE_CHECK_EXTRA[name]}" if name in GENRE_CHECK_EXTRA else ""))
                    for name, pattern in GENRE_PATTERNS.items()}
GENRE_NUMBER = re.compile(
    r"\b(?:sonata|sonate|etude|prelude|ballade|scherzo|impromptu|nocturne|mazurka|polonaise|waltz|rhapsody|partita|"
    r"suite|invention|sinfonia|toccata|barcarolle|concerto)\s+(\d{1,2})\b(?!\s*(?:etudes|preludes|pieces|variations|\.))"
)
NUMBER = re.compile(r"(?:\bno|\bnr|\bnum)\.?\s*(\d+)\b|#\s*(\d+)\b")
KEY = re.compile(r"\b([a-g])(?:[\s-]*(flat|sharp)|(b|#))?[\s-]*(major|minor|maj|min)\b")
# German key names: B = B flat, H = B, es / as / fis ... ; dur = major, moll = minor
KEY_GERMAN = re.compile(r"\b(cis|dis|fis|gis|ais|des|es|ges|as|[a-h])[\s-]?(dur|moll)\b")
GERMAN_TONIC = {"c": "c", "d": "d", "e": "e", "f": "f", "g": "g", "a": "a", "h": "b", "b": "b flat", "cis": "c sharp",
                "dis": "d sharp", "fis": "f sharp", "gis": "g sharp", "ais": "a sharp", "des": "d flat", "es": "e flat",
                "ges": "g flat", "as": "a flat"}
KEY_TONIC_ONLY = re.compile(r"\bin ([a-g])(?:[\s-]*(flat|sharp))?(?=\s*(?:[,;:(]|$|op\b|bwv|k\.?\s*\d|d\.?\s*\d|hob|s\.?\s*\d|woo|\"))")
ROMAN = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10, "xi": 11, "xii": 12}
MOVEMENT_ROMAN = re.compile(r"(?:^|[\s,:;(])(x?(?:ix|iv|v?i{1,3}|v|x))\.\s*(?=[a-z\"'(])")
ORDINALS = {"1st": 1, "2nd": 2, "3rd": 3, "4th": 4, "5th": 5, "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
MOVEMENT_WORD = re.compile(r"\b(1st|2nd|3rd|4th|5th|first|second|third|fourth|fifth)\b")
MOVEMENT_NOUN = re.compile(r"\b(mov(?:ement|t)?s?|mvts?)\b\.?")
# plural "Nos." (added 2026-11-14): "Nos. 8" is read like "No. 8"; "Nos. 4 & 5", "Nos. 1-5", "Nos. 2, 4 and 5" list several pieces
NOS_LIST = re.compile(r"\bnos\.?\s*(\d+(?:\s*(?:,|&|\band\b|-|\bto\b)\s*\d+)*)")
# any "No" / "Nos" / "Nr" / "#" followed by digits in a title (used to list titles whose number was not read)
NUMBER_MARK = re.compile(r"(?:\bnos?|\bnr|#)\.?\s*\d")
# movements listed with roman numerals or ordinals (user rule 2026-11-15), e.g. "I. and II.", "II., III. & IV.", "2nd & 3rd",
# "2nd, 3rd and 4th movements": handled like "Nos. 4 & 5" (the listed movements go into `listed`, the title is partial).
# Every roman numeral must carry its own full stop, so "Book II, III" (book 2, piece 3) and "Books I and II" are not listings.
ROMAN_NUMERAL = r"x?(?:ix|iv|v?i{1,3}|v|x)"
ROMAN_LISTING = re.compile(rf"(?<![a-z]){ROMAN_NUMERAL}\.(?:\s*(?:,|&|\band\b)\s*{ROMAN_NUMERAL}\.)+")
ORDINAL_WORD = r"1st|2nd|3rd|4th|5th|first|second|third|fourth|fifth"
ORDINAL_LISTING = re.compile(rf"\b(?:{ORDINAL_WORD})\b(?:\s*(?:,|&|\band\b)\s*\b(?:{ORDINAL_WORD})\b)+")


@dataclass
class Parsed:
    text: str = ""  # normalized text
    stripped: str = ""  # normalized text without catalogue numbers (used for fuzzy matching)
    catalogs: set = field(default_factory=set)  # {(catalogue, number)}
    subs: set = field(default_factory=set)  # {(catalogue, number, sub)}
    numbers: set = field(default_factory=set)  # every "No." style number, including sub-numbers
    key: tuple | None = None  # (tonic, mode) ; mode may be None
    movement: int | None = None  # single movement index
    partial: bool = False  # several movements of a larger work
    genres: set = field(default_factory=set)
    listed: set = field(default_factory=set)  # several pieces listed with "Nos." (e.g. "Nos. 4 & 5"); also sets partial


def norm_title(text: object) -> str:
    raw = str(text or "")
    for old, new in (("“", '"'), ("”", '"'), ("«", '"'), ("»", '"'), ("„", '"'),
                     ("♭", " flat "), ("♯", " sharp ")):
        raw = raw.replace(old, new)
    return normalize(raw)


def scope_for(*people: str) -> frozenset:
    letters: set = set()
    for person in people:
        if person:
            letters |= LETTER_SCOPE.get(normalize(person.split()[-1]), set())
    return frozenset(letters)


def parse_key(text: str) -> tuple | None:
    match = KEY_GERMAN.search(text)
    if match:
        return (GERMAN_TONIC[match.group(1)], "major" if match.group(2) == "dur" else "minor")
    match = KEY.search(text)
    if match:
        accidental = match.group(2) or {"b": "flat", "#": "sharp"}.get(match.group(3) or "", "")
        mode = {"maj": "major", "min": "minor"}.get(match.group(4), match.group(4))
        return (match.group(1) + (" " + accidental if accidental else ""), mode)
    match = KEY_TONIC_ONLY.search(text)
    if match:
        return (match.group(1) + (" " + match.group(2) if match.group(2) else ""), None)
    return None


def expand_listing(listing: str) -> list[int]:
    """'4 & 5' -> [4, 5]; '1-5' -> [1, 2, 3, 4, 5]; '2, 4 and 5' -> [2, 4, 5]."""
    numbers: list[int] = []
    for piece in re.split(r"\s*(?:,|&|\band\b)\s*", listing.strip()):
        span = re.match(r"^(\d+)\s*(?:-|\bto\b)\s*(\d+)$", piece)
        if span and 0 < int(span.group(2)) - int(span.group(1)) <= 30:
            numbers += list(range(int(span.group(1)), int(span.group(2)) + 1))
        elif span:
            numbers += [int(span.group(1)), int(span.group(2))]
        elif piece.isdigit():
            numbers.append(int(piece))
    return numbers


def parse_title(text: object, scope: frozenset = frozenset(), read_plural: bool = True) -> Parsed:
    """read_plural=False reproduces the reading before 2026-11-14, when "Nos." was not read at all (only used to explain old results)."""
    norm = norm_title(text)
    listed: set = set()
    if read_plural:
        for match in reversed(list(NOS_LIST.finditer(norm))):
            numbers = expand_listing(match.group(1))
            if len(set(numbers)) == 1:
                replacement = f"no. {numbers[0]}"  # a single number: same as "No."
            else:
                listed |= set(numbers)
                replacement = " "  # several pieces: kept in `listed`, not read as one number
            norm = norm[:match.start()] + replacement + norm[match.end():]
    # movements listed with roman numerals or ordinals (user rule 2026-11-15)
    for match in ROMAN_LISTING.finditer(norm):
        listed |= {ROMAN[r] for r in re.findall(rf"(?<![a-z])({ROMAN_NUMERAL})\.", match.group(0)) if r in ROMAN}
    for match in ORDINAL_LISTING.finditer(norm):
        listed |= {ORDINALS[w] for w in re.findall(rf"\b({ORDINAL_WORD})\b", match.group(0))}
    parsed = Parsed(text=norm, listed=listed)
    spans = []
    for catalogue, pattern, kind in CATALOG_PATTERNS:
        if catalogue in SCOPED and catalogue not in scope:
            continue
        for match in pattern.finditer(norm):
            if any(match.start() < end and start < match.end() for start, end in spans):
                continue  # already read as another catalogue
            spans.append(match.span())
            if kind == "hob":
                parsed.catalogs.add(("hob", f"{match.group(1)}:{int(match.group(2))}"))
                continue
            number = str(int(match.group(1)))
            if match.lastindex and match.lastindex >= 2 and kind != "plain" or (kind == "plain" and pattern.groups >= 2):
                number += match.group(2) or ""
            parsed.catalogs.add((catalogue, number))
            if kind == "alt" and match.group(3):
                for alternative in re.findall(r"\d+[a-z]?", match.group(3)):
                    parsed.catalogs.add((catalogue, alternative.lstrip("0") or "0"))
            if kind == "sub":
                sub = match.group(3) or match.group(4)
                if sub:
                    parsed.subs.add((catalogue, number, int(sub)))
                    parsed.numbers.add(int(sub))
    stripped = norm
    for start, end in sorted(spans, reverse=True):
        stripped = stripped[:start] + " " + stripped[end:]
    for match in NUMBER.finditer(stripped):
        parsed.numbers.add(int(match.group(1) or match.group(2)))
    for match in GENRE_NUMBER.finditer(stripped):
        parsed.numbers.add(int(match.group(1)))
    parsed.stripped = re.sub(r"[\s,;:()\[\]\"/]+", " ", stripped).strip()
    parsed.key = parse_key(norm)
    parsed.genres = {name for name, pattern in GENRES.items() if pattern.search(norm)}
    if "sonatina" in parsed.genres:
        parsed.genres.discard("sonata")
    romans = [ROMAN[m.group(1)] for m in MOVEMENT_ROMAN.finditer(norm) if m.group(1) in ROMAN]
    noun = MOVEMENT_NOUN.search(norm)
    ordinals = [ORDINALS[m.group(1)] for m in MOVEMENT_WORD.finditer(norm)] if noun else []
    indexes = romans + ordinals
    if listed or len(set(indexes)) > 1 or (noun and noun.group(1).endswith("s") and noun.group(1) not in {"mvts"} and len(indexes) != 1) \
            or (noun and noun.group(1) == "mvts"):
        parsed.partial = True
    elif len(indexes) >= 1:
        parsed.movement = indexes[0]
    return parsed


def keys_conflict(a: tuple | None, b: tuple | None) -> bool:
    if a is None or b is None:
        return False
    if a[0] != b[0]:
        return True
    return a[1] is not None and b[1] is not None and a[1] != b[1]


def keys_equal(a: tuple | None, b: tuple | None) -> bool:
    return a is not None and b is not None and a[0] == b[0] and a[1] is not None and a[1] == b[1]


def catalogs_conflict(source: Parsed, candidate: Parsed) -> bool:
    """Same catalogue on both sides but no common number."""
    for catalogue in {c for c, _ in source.catalogs} & {c for c, _ in candidate.catalogs}:
        if not ({n for c, n in source.catalogs if c == catalogue} & {n for c, n in candidate.catalogs if c == catalogue}):
            return True
    return False


def numbers_conflict(source: Parsed, candidate: Parsed) -> bool:
    return bool(source.numbers) and bool(candidate.numbers) and not source.numbers <= candidate.numbers


def no_shared_catalog(source: Parsed, candidate: Parsed) -> bool:
    """Both sides carry catalogue numbers but not a single one is the same (e.g. Op. 8 against WoO 22)."""
    return bool(source.catalogs) and bool(candidate.catalogs) and not (source.catalogs & candidate.catalogs)


def contradiction(source: Parsed, candidate: Parsed) -> bool:
    return catalogs_conflict(source, candidate) or no_shared_catalog(source, candidate) or numbers_conflict(source, candidate) or keys_conflict(source.key, candidate.key)


# whose catalogue a number belongs to (same rule as the stage-1 suggested_roles); Op. and WoO have no single owner
CATALOG_OWNERS = {"s": {"liszt"}, "r": {"liszt"}, "bv": {"busoni"}, "d": {"schubert"}, "bwv": {"bach"}, "hob": {"haydn"},
                  "hwv": {"handel"}, "k": {"mozart", "scarlatti"}, "l": {"debussy", "scarlatti"}, "m": {"ravel"},
                  "sz": {"bartok"}}
ALL_LETTERS = frozenset(SCOPED)
ENHARMONIC = {"c sharp": "d flat", "d sharp": "e flat", "f sharp": "g flat", "g sharp": "a flat", "a sharp": "b flat"}
ENHARMONIC.update({v: k for k, v in list(ENHARMONIC.items())})


def surnames(*people: str) -> frozenset:
    return frozenset(normalize(person.split()[-1]) for person in people if person)


def foreign_catalogs(text: object, people: frozenset) -> set:
    """Catalogues in a work name that belong to someone who is neither the composer nor the arranger of the row."""
    parsed = parse_title(text, ALL_LETTERS)
    return {c for c, _ in parsed.catalogs if c in CATALOG_OWNERS and not (CATALOG_OWNERS[c] & people)}


def keys_enharmonic(a: tuple | None, b: tuple | None) -> bool:
    return (a is not None and b is not None and a[0] != b[0] and ENHARMONIC.get(a[0]) == b[0]
            and (a[1] is None or b[1] is None or a[1] == b[1]))


def numbers_of(parsed: Parsed) -> set:
    """Every number a title or a work name carries: No. / Nos. / Nr. / # numbers, sub-numbers and a roman-numeral item number."""
    return set(parsed.numbers) | set(parsed.listed) | ({parsed.movement} if parsed.movement else set())


def number_check(title: Parsed, work_name: Parsed) -> str:
    """User rule 2026-11-14: a number read in the title must also be in the matched work's name (any one of its numbers).
    Returns 'no_title_number', 'work_has_no_number' (not a contradiction, counted separately), 'agree' or 'mismatch'."""
    title_numbers, work_numbers = numbers_of(title), numbers_of(work_name)
    if not title_numbers:
        return "no_title_number"
    if not work_numbers:
        return "work_has_no_number"
    return "agree" if title_numbers & work_numbers else "mismatch"


def contained_genres(text: object) -> set:
    """Genres for the genre check: genre words contained anywhere in the normalized text (GENRES_CONTAINED)."""
    norm = norm_title(text)
    found = {name for name, pattern in GENRES_CONTAINED.items() if pattern.search(norm)}
    if "sonatina" in found:
        found.discard("sonata")
    return found


def genre_check(title: Parsed, names: list) -> str:
    """User rule 2026-11-15 (exact catalogue matches): a genre read in the title must also be in the matched work's name or
    in its parent work's name (at least one genre in common). Returns 'no_title_genre', 'agree' or 'mismatch'.
    Since 2026-11-16 both sides are read with contained_genres (contained strings, plus vals and konzert)."""
    title_genres = contained_genres(title.text)
    if not title_genres:
        return "no_title_genre"
    found: set = set()
    for name in names:
        if name:
            found |= contained_genres(name)
    return "agree" if title_genres & found else "mismatch"


def exact_ok(source: Parsed, candidate: Parsed, check_key: bool = True) -> bool:
    """Step A: every catalogue number of the source is on the candidate; numbers and key agree."""
    if not source.catalogs or not source.catalogs <= candidate.catalogs:
        return False
    for catalogue, number, sub in source.subs:
        same = {s for c, n, s in candidate.subs if c == catalogue and n == number}
        if same and sub not in same:
            return False
        if not same and sub not in candidate.numbers:
            return False
    if source.numbers and not source.numbers <= candidate.numbers:
        return False
    return not (check_key and keys_conflict(source.key, candidate.key))


# ============================================================================ unit tests
def run_tests() -> list[tuple[str, bool, str]]:
    P = parse_title
    moz, sca, sch, lis, deb = (scope_for(x) for x in ("Mozart", "Scarlatti", "Schubert", "Liszt", "Debussy"))
    chopin_m = P("Sonata No. 2 in B-flat Minor, Op. 35")
    chopin_whole = P("Sonata for Piano no. 2 in B‐flat minor, op. 35 “Funeral March”")
    chopin_part = P("Sonata for Piano no. 2 in B‐flat minor, op. 35: III. Marche funèbre. Lento")
    schub_d = P("Sonata in A Major, D. 664, I. Allegro moderato", sch)
    schub_op = P("Sonata in A Major, Op. 120, I. Allegro moderato", sch)
    schub_mb = P("Sonata for Piano no. 13 in A major, op. posth. 120, D. 664", sch)
    schub_mb1 = P("Sonata for Piano no. 13 in A major, op. posth. 120, D. 664: I. Allegro moderato", sch)
    scar_m = P("Sonata in D Minor, K. 141", sca)
    scar_ok = P("Sonata in D minor, K 141, L 422: Allegro", sca)
    scar_bad = P("Sonata in B-flat major, K 332, L 141: Allegro", sca)
    liszt_m = P("Hungarian Rhapsody No. 2 (Horowitz Edition)", lis)
    liszt_part = P("19 Hungarian Rhapsodies, S. 244 / R. 106: No. 2 in C‐sharp minor", lis)
    liszt_coll = P("19 Hungarian Rhapsodies, S. 244 / R. 106", lis)
    liszt_alone = P("Hungarian Rhapsody no. 2 in C-sharp minor, S. 244 no. 2", lis)
    liszt_12 = P("19 Hungarian Rhapsodies, S. 244 / R. 106: No. 12 in C‐sharp minor, S. 244 no. 12", lis)
    danse = P("Danse Macabre S555/R240", lis)
    etude_m = P("Etude Op. 10 No. 3")
    etude_mb = P("12 Études, op. 10: No. 3 in E major")
    etude_mb4 = P("12 Études, op. 10: No. 4 in C-sharp minor")
    beet_m = P("Sonata No. 7 in D Major, Op. 10 No. 3")
    beet_mb = P("Sonata for Piano no. 7 in D major, op. 10 no. 3")
    beet_mb5 = P("Sonata for Piano no. 5 in C minor, op. 10 no. 1")
    moz_m = P("Sonata in G Major, K. 283", moz)
    moz_mb = P("Sonata for Piano no. 5 in G major, K. 189h/283", moz)
    lis_16 = P("Sonata No. 16 in G Major, Op. 31 No. 1, I. and II. ")
    adieux = P("Sonata No. 26 in E-flat Major, Op. 81a (2nd & 3rd Movements)")
    book_iii = P("Preludes, Book II, III - La puerta del vino")
    books = P("Paganini Variations, Op. 35 Books I and II")
    first_mov = P("Sonata No. 21 in C Major, Op. 53, First Movement")
    mb_mov = P("Sonata for Piano no. 16 in G major, op. 31 no. 1: I. Allegro vivace")
    checks = [
        ("Chopin Op.35: 目录号", chopin_m.catalogs == {("op", "35")}),
        ("Chopin Op.35: 编号 2", chopin_m.numbers == {2}),
        ("Chopin Op.35: 调性 b flat minor", chopin_m.key == ("b flat", "minor")),
        ("Chopin Op.35: 体裁 sonata", chopin_m.genres == {"sonata"}),
        ("Chopin MB 整首（U+2010、弯引号）与 MAESTRO 精确一致", exact_ok(chopin_m, chopin_whole)),
        ("Chopin MB 整首不是乐章", chopin_whole.movement is None and not chopin_whole.partial),
        ("Chopin MB 第三乐章: movement = 3", chopin_part.movement == 3),
        ("Chopin MB 第三乐章仍带 op.35 和调性", exact_ok(chopin_m, chopin_part)),
        ("Schubert D.664 标题: 目录号 d 664", schub_d.catalogs == {("d", "664")}),
        ("Schubert D.664 标题: 第一乐章", schub_d.movement == 1),
        ("Schubert Op.120 标题: 目录号 op 120", schub_op.catalogs == {("op", "120")}),
        ("Schubert MB 名字同时有 op 120 和 d 664", schub_mb.catalogs == {("op", "120"), ("d", "664")}),
        ("Schubert: D.664 和 Op.120 两种写法都能配到同一个 MB 作品", exact_ok(schub_d, schub_mb1) and exact_ok(schub_op, schub_mb1)),
        ("Schubert: 不在范围内时不读 D.", P("Sonata in A Major, D. 664").catalogs == set()),
        ("Scarlatti K. 141 = MB 'K 141, L 422'", exact_ok(scar_m, scar_ok)),
        ("Scarlatti K. 141 不能配到 'K 332, L 141'", not exact_ok(scar_m, scar_bad)),
        ("Scarlatti MB 名字两套编号", scar_ok.catalogs == {("k", "141"), ("l", "422")}),
        ("Scarlatti 调性冲突（d minor 对 b flat major）", keys_conflict(scar_m.key, scar_bad.key)),
        ("Liszt 标题: 编号 2，无目录号", liszt_m.numbers == {2} and liszt_m.catalogs == set()),
        ("Liszt 合集里的 No. 2: 目录号 s 244、r 106，编号 2", liszt_part.catalogs == {("s", "244"), ("r", "106")} and liszt_part.numbers == {2}),
        ("Liszt 合集本身没有编号", liszt_coll.numbers == set()),
        ("Liszt 'S. 244 no. 2': 子编号", liszt_alone.subs == {("s", "244", 2)} and 2 in liszt_alone.numbers),
        ("Liszt No. 2 与 No. 12 编号冲突", numbers_conflict(liszt_m, liszt_12)),
        ("Liszt No. 2 与合集里的 No. 2 不冲突", not contradiction(liszt_m, liszt_part)),
        ("Danse Macabre S555/R240: 两个目录号", danse.catalogs == {("s", "555"), ("r", "240")}),
        ("S.462/1: 子编号 1", P("Prelude and Fugue in A Minor, S.462/1", lis).subs == {("s", "462", 1)}),
        ("R245/7: 子编号 7", P("Staendchen from Schwannengesang, R245/7", lis).subs == {("r", "245", 7)}),
        ("Etude Op. 10 No. 3 配到 '12 Études, op. 10: No. 3'", exact_ok(etude_m, etude_mb)),
        ("Etude Op. 10 No. 3 不配 No. 4", not exact_ok(etude_m, etude_mb4)),
        ("Etude Op. 10 No. 3 不配合集本身", not exact_ok(etude_m, P("12 Études, op. 10"))),
        ("Beethoven Op. 10 No. 3 配到 no. 7", exact_ok(beet_m, beet_mb)),
        ("Beethoven Op. 10 No. 3 不配 op. 10 no. 1", not exact_ok(beet_m, beet_mb5)),
        ("Mozart K. 283 = MB 'K. 189h/283'", exact_ok(moz_m, moz_mb)),
        ("Mozart MB 两个 K 号都读到", moz_mb.catalogs == {("k", "189h"), ("k", "283")}),
        ("Debussy L 123 与第四首", P("Preludes, Book II, L 123, IV. «Les fées sont d'exquises danseuses»", deb).catalogs == {("l", "123")}
         and P("Preludes, Book II, L 123, IV. «Les fées sont d'exquises danseuses»", deb).movement == 4),
        ("BWV 1004", P("Chaconne in D Minor, BWV 1004").catalogs == {("bwv", "1004")}),
        ("BWV1004 无空格", P("Chaconne BWV1004").catalogs == {("bwv", "1004")}),
        ("Busoni BV284", P("Sonatina No. 6, BV284 “Fantasia da Camera super Carmen”").catalogs == {("bv", "284")}),
        ("sonatina 不算 sonata", P("Sonatina No. 6, BV284").genres == {"sonatina"}),
        ("Hob. XVI:52", P("Sonata in E-flat Major, Hob. XVI:52").catalogs == {("hob", "xvi:52")}),
        ("Hob XVI/52 另一种写法", P("Sonata Hob XVI/52").catalogs == {("hob", "xvi:52")}),
        ("WoO 80", P("32 Variations in C Minor, WoO 80").catalogs == {("woo", "80")}),
        ("部分乐章: '2nd, 3rd and 4th movements'", P("Sonata No. 1, 2nd, 3rd and 4th movements").partial),
        ("(Complete) 不算乐章", P("Sonata No. 2 in G-sharp Minor, Op. 19 (Complete)").movement is None
         and not P("Sonata No. 2 in G-sharp Minor, Op. 19 (Complete)").partial),
        ("'Sonata 3 Op. 58': 编号 3", P("Sonata 3 Op. 58").numbers == {3}),
        ("调性 'DMin.'", P("Toccata in DMin.").key == ("d", "minor")),
        ("调性 'F-sharp Major ,Op.30'", P("Sonata No. 4 in F-sharp Major ,Op.30").key == ("f sharp", "major")),
        ("调性 MB 属性 'B-flat minor'", parse_key(norm_title("B-flat minor")) == ("b flat", "minor")),
        ("调性 ♭ 符号", P("Piano Sonata No. 2 in B♭ minor, Op. 35").key == ("b flat", "minor")),
        ("'Op. 10 No. 3' 里的 I 不被当成乐章", etude_m.movement is None),
        ("去掉目录号后的文字", "35" not in chopin_m.stripped and "sonata" in chopin_m.stripped),
        ("目录号冲突: op 35 对 op 58", catalogs_conflict(chopin_m, P("Sonata for Piano no. 3 in B minor, op. 58"))),
        ("德语调名 B-dur = b flat major（Haydn Hob. XVI:41）", P("Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41").key == ("b flat", "major")),
        ("Haydn 'Hob.XVI:41' 配到德语名字的 MB 作品", exact_ok(P("Sonata in B-flat Major, Hob.XVI:41"), P("Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41"))),
        ("德语调名 es-Moll = e flat minor", P("6 Klavierstücke, op. 118: Nr. 6. Intermezzo in es-Moll").key == ("e flat", "minor")),
        ("德语调名 h-Moll = b minor，G-Dur = g major", P("Sonate h-Moll").key == ("b", "minor") and P("Sonate Nr. 1 G-Dur").key == ("g", "major")),
        ("德语 'Nr. 55' 读成编号 55", P("Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41").numbers == {55}),
        ("没有任何相同的作品号算矛盾: Op. 8 No. 13 对 WoO 22", contradiction(P("Etude Op. 8, No. 13"), P("Étude, WoO 22"))),
        ("一边没有作品号不算矛盾", not contradiction(P("Isolde's Liebestod"), P("Isoldens Liebestod, S. 447", lis))),
        ("目录号归属: Schubert 单独署名的行，候选带 Liszt 的 S. 算外人的", foreign_catalogs("Gretchen am Spinnrade, S. 558 Nr. 8", surnames("Franz Schubert")) == {"s"}),
        ("目录号归属: Schubert / Liszt 改编行，S. 不算外人的", foreign_catalogs("Gretchen am Spinnrade, S. 558 Nr. 8", surnames("Franz Schubert", "Franz Liszt")) == set()),
        ("目录号归属: Schubert 行的 D. 118 是自己的", foreign_catalogs("Gretchen am Spinnrade, D. 118", surnames("Franz Schubert")) == set()),
        ("目录号归属: Liszt 行的候选带 Busoni 的 BV 算外人的", foreign_catalogs("Mephisto Waltz, BV B 61", surnames("Franz Liszt")) == {"bv"}),
        ("目录号归属: Liszt 行的 S. 514 是自己的", foreign_catalogs("Mephisto Waltz no. 1, S. 514 \u201cDer Tanz in der Dorfschenke\u201d", surnames("Franz Liszt")) == set()),
        ("目录号归属: Bach 行的 'BWV 1004, BV B24' 带 Busoni 的 BV", foreign_catalogs("Chaconne, BWV 1004, BV B24", surnames("Johann Sebastian Bach")) == {"bv"}),
        ("目录号归属: Op. 和 WoO 不归任何人", foreign_catalogs("Variations on a Theme by Paganini, op. 35, WoO 1", surnames("Johannes Brahms")) == set()),
        ("目录号归属: Scarlatti 的 K 和 L 是自己的", foreign_catalogs("Sonata in D minor, K 141, L 422: Allegro", surnames("Domenico Scarlatti")) == set()),
        ("来源自相矛盾: 'Sonata in C Minor, D. 960' 按作品号能对上，按调性对不上",
         exact_ok(P("Sonata in C Minor, D. 960", sch), P("Sonata for Piano no. 21 in B-flat major, D. 960", sch), check_key=False)
         and not exact_ok(P("Sonata in C Minor, D. 960", sch), P("Sonata for Piano no. 21 in B-flat major, D. 960", sch))),
        ("等音调性: D-flat major 和 C-sharp major", keys_enharmonic(("d flat", "major"), ("c sharp", "major"))),
        ("等音调性: 大小调不同不算", not keys_enharmonic(("d flat", "major"), ("c sharp", "minor"))),
        # ---- plural "Nos." and the number check (2026-11-14)
        ("'Etudes Op. 10 Nos. 8': 读成 op 10 的第 8 首", P("Etudes Op. 10 Nos. 8").subs == {("op", "10", 8)} and P("Etudes Op. 10 Nos. 8").numbers == {8}),
        ("'Etudes Op. 10 Nos. 8' 配到 'op. 10 no. 8'", exact_ok(P("Etudes Op. 10 Nos. 8"), P("Étude in F major, op. 10 no. 8"))),
        ("'Etudes Op. 10 Nos. 8' 不配 Chopiniana 的 No. 12", not exact_ok(P("Etudes Op. 10 Nos. 8"), P("Chopiniana: I. Etude no. 12, op. 10 en ut mineur “Révolutionnaire”"))),
        ("'Etudes Op. 10 Nos. 8' 单个编号不算部分", not P("Etudes Op. 10 Nos. 8").partial),
        ("旧读法（read_plural=False）读不到 Nos. 的编号", P("Etudes Op. 10 Nos. 8", read_plural=False).numbers == set()),
        ("'Nos. 4 & 5': 列出两首、算部分、不当成一个编号", P("Etude Op. 42, Nos. 4 & 5").listed == {4, 5} and P("Etude Op. 42, Nos. 4 & 5").partial
         and P("Etude Op. 42, Nos. 4 & 5").numbers == set() and P("Etude Op. 42, Nos. 4 & 5").catalogs == {("op", "42")}),
        ("'Nos. 1-5' 展开成 1 到 5", P("Etudes Op. 25 Nos. 1-5").listed == {1, 2, 3, 4, 5}),
        ("'Nos. 15 and 24'", P("Two Preludes from Op. 28, Nos. 15 and 24").listed == {15, 24}),
        ("'Nos. 2, 4 and 5'", P("Preludes Op. 23, Nos. 2, 4 and 5").listed == {2, 4, 5}),
        ("编号检查: Nos. 8 对 Chopiniana 的 no. 12 不一致", number_check(P("Etudes Op. 10 Nos. 8"), P("Chopiniana: I. Etude no. 12, op. 10 en ut mineur")) == "mismatch"),
        ("编号检查: 作品名有两个编号，等于其中一个就算一致", number_check(P("Mazurka Op. 33 No. 4"), P("Mazurka no. 25, op. 33 no. 4")) == "agree"),
        ("编号检查: 罗马数字序号 VI 等于 No. 6", number_check(P("Prelude No. 6, Book I"), P("Préludes, Livre I, L. 117, CD 125: VI. Des pas sur la neige", deb)) == "agree"),
        ("编号检查: 作品名没有编号单独计", number_check(P("Etude Op. 42, Nos. 4 & 5"), P("8 Études, op. 42")) == "work_has_no_number"),
        ("编号检查: 标题没有编号不检查", number_check(P("Polonaise in A-flat Major, Op. 53"), P("Polonaise in A-flat major, op. 53")) == "no_title_number"),
        # ---- movement listings and the genre check (2026-11-15)
        ("乐章列举: 'Op. 31 No. 1, I. and II.' 算部分乐章，列出 1、2", lis_16.partial and lis_16.movement is None and lis_16.listed == {1, 2}
         and lis_16.numbers == {16, 1} and lis_16.catalogs == {("op", "31")}),
        ("乐章列举: 'Op. 2 No. 3, I. and II.'", P("Sonata No. 3 in C Major, Op. 2 No. 3, I. and II. ").listed == {1, 2}),
        ("乐章列举: 'II., III. & IV.'", P("Sonata in A Major, D. 959, II., III. & IV.", sch).listed == {2, 3, 4}),
        ("序数列举: '(2nd & 3rd Movements)' 记下 2、3", adieux.listed == {2, 3} and adieux.partial),
        ("序数列举: '2nd, 3rd and 4th movements'", P("Sonata No. 1, 2nd, 3rd and 4th movements").listed == {2, 3, 4}),
        ("不是乐章列举: 'Book II, III'（第二册第 3 首）", not book_iii.listed and not book_iii.partial),
        ("不是乐章列举: 'Books I and II'", not books.listed and not books.partial),
        ("单个乐章不变: 'First Movement' 仍是第一乐章", first_mov.movement == 1 and not first_mov.partial and not first_mov.listed),
        ("MB 乐章名不算列举: ': I. Allegro vivace'", mb_mov.movement == 1 and not mb_mov.listed and not mb_mov.partial),
        ("编号检查: 列举乐章的标题配整首算一致", number_check(lis_16, P("Sonata for Piano no. 16 in G major, op. 31 no. 1")) == "agree"),
        ("体裁检查: 'Sonata in C Major, D841' 对 '2 Deutsche Tänze, D. 841' 不一致", genre_check(P("Sonata in C Major, D841", sch), ["2 Deutsche Tänze, D. 841"]) == "mismatch"),
        ("体裁检查: 'Sonata in B-flat Major D. 962' 对 'Tantum ergo, D. 962' 不一致", genre_check(P("Sonata in B-flat Major D. 962", sch), ["Tantum ergo, D. 962"]) == "mismatch"),
        ("体裁检查: 德语 'Sonate' 算 sonata", genre_check(P("Sonata in B-flat Major, Hob.XVI:41"), ["Sonate für Klavier Nr. 55 B-dur, Hob. XVI:41"]) == "agree"),
        ("体裁检查: 作品名没有体裁时看上级作品", genre_check(P("Etude Op. 10 No. 3"), ["No. 3 in E major", "12 Études, op. 10"]) == "agree"),
        ("体裁检查: 标题没有体裁不检查", genre_check(P("Kreisleriana, Op. 16"), ["Kreisleriana, op. 16"]) == "no_title_genre"),
        # ---- genre check with contained words, vals and konzert (2026-11-16)
        ("体裁检查（包含）: Konzertetüden 里有 etude", genre_check(P("Concert Etude No. 2, \"Gnomenreigen\", S. 145/2", lis),
                                                    ["Zwei Konzertetüden, S. 145, Nr. 2: Gnomenreigen", "Zwei Konzertetüden, S. 145"]) == "agree"),
        ("体裁检查（包含）: Fantasiestücke 里有 fantasie", genre_check(P("Fantasy Pieces, Op. 12"), ["Fantasiestücke, op. 12"]) == "agree"),
        ("体裁检查（包含）: Symphonische Etüden 里有 etude", genre_check(P("Symphonic Etudes, Op. 13"), ["Symphonische Etüden, op. 13: Anhang"]) == "agree"),
        ("体裁检查: 挪威语 Vals 算 waltz", genre_check(P("Lyric Piece in A Minor, “Waltz,” Op. 12 No. 2"),
                                               ["Lyriske stykker, hefte I, op. 12: 2. Vals", "Lyriske stykker, hefte I, op. 12"]) == "agree"),
        ("体裁检查: 德语 Konzert 算 concerto", genre_check(P("Italian Concerto, BWV 971"), ["Italienisches Konzert F-Dur, BWV 971"]) == "agree"),
        ("体裁检查: 补词表后 D. 962 仍不一致", genre_check(P("Sonata in B-flat Major D. 962", sch), ["Tantum ergo, D. 962"]) == "mismatch"),
        ("体裁检查: 补词表后 K537 仍不一致", genre_check(P("Nine variations on a minuet by Duport, K537", moz),
                                              ["Concerto for Piano no. 26 in D major, K. 537 “Coronation”"]) == "mismatch"),
        ("体裁检查: 名字里没有体裁词的整套仍不一致（Tchaikovsky op. 1）", genre_check(P("Russian Scherzo Op. 1"), ["2 Pieces, op. 1"]) == "mismatch"),
        ("key_genre 用的整词词表没有变: Vals、Konzert、Etüden 仍读不到", P("Lyriske stykker, op. 12: 2. Vals").genres == set()
         and P("Italienisches Konzert F-Dur, BWV 971").genres == set() and P("Symphonische Etüden, op. 13").genres == set()),
    ]
    return [(name, bool(ok), "") for name, ok in checks]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    results = run_tests()
    for name, ok, _ in results:
        print("PASS" if ok else "FAIL", name)
    failed = [name for name, ok, _ in results if not ok]
    print(f"{len(results) - len(failed)}/{len(results)} passed")
    sys.exit(1 if failed else 0)
