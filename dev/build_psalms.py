"""Build the psalm of the day: ``armenian_lectionary/data/psalms.json`` and the reviewed cue
table ``dev/psalm_cue_review.tsv``.

The Midday (Ճաշու) psalm is a property of the DAY, not of its readings: over 2001–2027 the
day's ``ObservanceIds`` (plus, where needed, its weekday) fix it. So the shipped file is
keyed by observances, and the runtime (``armenian_lectionary.psalms``) never looks at the
readings. The readings are used only HERE, as a bridge from a date to its entry in the
Tōnats'oyts, First Volume:

    date -> served readings -> the print lines where they are printed (the print pass's
    table.json) -> the entry -> the Midday psalm cue in that entry -> the arak29 verse
    holding the cue's incipit -> the KJV verse, by aligning arak29's English column.

Inputs, all outside this repo (dev-time only; the engine never reads them):

    --book-text   the book-wide OCR of the Tōnats'oyts, one ``pNNN.LLL<TAB>text`` per line
    --print-table the print pass's ``table.json`` (served citation -> print line ids)
    --arak29      arak29.org chapter pages for the Psalms, ``tPs_<n>.htm``
    --kjv-zip     eng-kjv_usfm.zip (the KJV, USFM)

Method and every decision: ``docs/sources/tonatsooyts-psalm-of-the-day.md``.

The cue table is the human layer. Each row is one distinct printed cue; the build fills in
the verse it resolves to. A reviewer may set ``status`` to ``approved`` (the build then
fails if it would resolve the cue differently) or ``override`` (the build takes the
row's ``hy_psalm``/``hy_verse`` and says why in ``note``). Re-running never discards
those edits.

    python dev/build_psalms.py            # rebuild both files
    python dev/build_psalms.py --check    # rebuild in memory; exit 1 if either file differs
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import difflib
import html
import io
import json
import os
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from armenian_lectionary.engine import compute_armenian_lectionary  # noqa: E402

CHURCH = Path(os.environ.get("CHURCH_WORKSPACE", Path.home() / "church"))
DEFAULTS = {
    "book_text": CHURCH / "docs/lectionary-verification/book.bookwide.txt",
    "print_table": CHURCH / "docs/versification-tools/print_pass/table.json",
    "arak29": CHURCH / "docs/versification-tools/arak29_raw",
    "kjv_zip": CHURCH / "hye_pray/pipeline/cache/scripture/eng-kjv_usfm.zip",
}
OUT_JSON = REPO / "armenian_lectionary/data/psalms.json"
OUT_TSV = REPO / "dev/psalm_cue_review.tsv"
BUILD_YEARS = (2001, 2027)

# ---------------------------------------------------------------------------------------
# Decisions that are not in the print (docs/sources/tonatsooyts-psalm-of-the-day.md)
# ---------------------------------------------------------------------------------------

# Decision 6: the great feasts and Holy Week have several services, each with its own
# psalm; until a later release says which is "the psalm of the day", they serve none.
NO_PSALM_IDS = frozenset({
    "eve_of_the_nativity", "nativity_and_theophany", "resurrection_of_our_lord",
    "transfiguration_of_our_lord", "assumption_of_the_holy",
    "exaltation_of_the_holy_cross",
    "palm_sunday", "great_monday", "great_tuesday", "great_wednesday", "great_thursday",
    "great_friday", "great_saturday",
})

# Observances the engine adds on a civil date that the Tōnats'oyts does not carry
# (dev/observance_ids._ADDED_OBSERVANCES). They have no psalm and do not change the day's.
ADDED_IDS = frozenset({"blessing_of_the_pomegranates"})

# IR-9: a Nativity-fast weekday with no psalm of its own takes the weekday psalm the
# book prints for the other week-long fasts. The Advent week (p.543) is the precedent
# cited in docs/sources/inferred-rules.md; its cue lines name the cues.
IR9_PRECEDENT = {"Mon": "p543.055", "Tue": "p543.062", "Wed": "p543.070",
                 "Thu": "p543.076", "Fri": "p543.082"}

# ---------------------------------------------------------------------------------------
# Armenian numerals and text normalization
# ---------------------------------------------------------------------------------------

WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

LETTER = {"Ա": 1, "Բ": 2, "Գ": 3, "Դ": 4, "Ե": 5, "Զ": 6, "Է": 7, "Ը": 8, "Թ": 9,
          "Ժ": 10, "Ի": 20, "Լ": 30, "Խ": 40, "Ծ": 50, "Կ": 60, "Հ": 70, "Ձ": 80, "Ղ": 90,
          "Ճ": 100}
# Letters the print (and the OCR) confuse; a printed number whose psalm has no verse
# with the incipit is retried with one of these swapped (the words win).
CONFUSABLE = [set("ԳԴ"), set("ԵԶԷԸ"), set("ԻԽ")]


def numeral(s: str) -> int | None:
    """An Armenian numeral, one letter per decimal place, largest first; else None."""
    s = (s or "").upper()
    if not s or any(c not in LETTER for c in s):
        return None
    v = [LETTER[c] for c in s]
    places = [len(str(x)) for x in v]
    if places != sorted(places, reverse=True) or len(set(places)) != len(places):
        return None
    return sum(v)


def confusable_variants(s: str) -> list[int]:
    out, s = [], s.upper()
    for i, c in enumerate(s):
        for group in CONFUSABLE:
            if c in group:
                for alt in sorted(group - {c}):
                    n = numeral(s[:i] + alt + s[i + 1:])
                    if n is not None and n not in out:
                        out.append(n)
    return out


def norm(s: str) -> str:
    s = s.lower().replace("վայել է", "վայելէ").replace("և", "եւ")
    s = re.sub(r"[՚`'’]", "", s)
    s = re.sub(r"\s+", " ", re.sub(r"[^ա-ֆ ]", " ", s)).strip()
    # spelling variants the print uses for one word: epenthetic ը, քոյ/քո
    return re.sub(r"(?<![ա-ֆ])ըզ", "զ", re.sub(r"(?<![ա-ֆ])քոյ(?![ա-ֆ])", "քո", s))


# ---------------------------------------------------------------------------------------
# The book text
# ---------------------------------------------------------------------------------------

class Book:
    def __init__(self, path: Path):
        self.ids: list[str] = []
        self.text: list[str] = []
        for line in path.open(encoding="utf-8"):
            m = re.match(r"^(p\d{3}\.\d{3})\t(.*)$", line.rstrip("\n"))
            if m:
                self.ids.append(m.group(1))
                self.text.append(re.sub(r"\s*⟪.*$", "", m.group(2)))
        self.pos = {x: i for i, x in enumerate(self.ids)}

    def stream(self, lo: int, hi: int) -> tuple[str, list[int]]:
        """Lines lo..hi joined into one string (a hyphen at a line end joins the word);
        returns the string and, per character, the index of the line it came from."""
        out, owner = [], []
        for i in range(lo, hi + 1):
            t = self.text[i]
            t = t[:-1] if t.endswith("-") else t + " "
            out.append(t)
            owner.extend([i] * len(t))
        return "".join(out), owner


# ---------------------------------------------------------------------------------------
# The psalter: arak29 rows and their KJV verses
# ---------------------------------------------------------------------------------------

_ROW = re.compile(r"<td[^>]*bgcolor='(?:#FFFFCC|#EEEEFF)'[^>]*>(?P<hy>.*?)</td>\s*"
                  r"<td[^>]*bgcolor='#DDFFDD'[^>]*>(?P<en>.*?)</td>", re.S)
_LABEL = re.compile(r"<a name=(\d+)></a>\s*<b>(\d+):(\d+)</b>")


def _cell(c: str) -> str:
    c = re.sub(r"<sup>.*?</sup>", "", c, flags=re.S)
    c = _LABEL.sub("", c).replace("<br>", " ")
    c = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
    return re.sub(r"^\s*KJV(?:\s*Chapter\s*\[\d+\])?\s*(?:\[[^\]]+\]|:)\s*", "", c)


def _words(s: str) -> list[str]:
    return re.findall(r"[a-z]+", s.lower().replace("’", "").replace("'", ""))


class Psalter:
    """arak29's Psalms (LXX numbering) with each verse's KJV (Hebrew-numbered) verses."""

    def __init__(self, arak_dir: Path, kjv_zip: Path):
        self.verse: dict[tuple[int, int], dict] = {}
        rows = []
        for n in range(1, 152):
            f = arak_dir / f"tPs_{n}.htm"
            if not f.exists():
                continue
            for m in _ROW.finditer(f.read_text(encoding="utf-8", errors="replace")):
                lab = _LABEL.search(m.group("hy"))
                if lab:
                    rows.append((int(lab.group(2)), int(lab.group(3)),
                                 _cell(m.group("hy")), _cell(m.group("en"))))
        kjv = collections.defaultdict(list)
        with zipfile.ZipFile(kjv_zip) as z:
            name = next(x for x in z.namelist() if x.endswith("PSAeng-kjv.usfm"))
            ch = 0
            for line in io.TextIOWrapper(z.open(name), encoding="utf-8"):
                m = re.match(r"\\c (\d+)", line)
                if m:
                    ch = int(m.group(1))
                    continue
                for vm in re.finditer(r"\\v (\d+)\s+(.*?)(?=\\v \d+|$)", line.strip()):
                    t = re.sub(r"\\f .*?\\f\*", "", vm.group(2))
                    t = re.sub(r'\|[a-z]+="[^"]*"', "", t)
                    t = re.sub(r"\\\+?[a-z0-9]+\*?", " ", t)
                    for w in _words(t):
                        kjv[ch].append((w, (ch, int(vm.group(1)))))
        for c, v, hy, en in rows:
            self.verse[(c, v)] = {"hy": hy, "en": en, "kjv": []}
        by_ch = collections.defaultdict(list)
        for c, v, hy, en in rows:
            for w in _words(en):
                by_ch[c].append((w, (c, v)))
        # LXX and Hebrew chapters drift by up to two (LXX 9 = Heb 9+10, LXX 113 = Heb
        # 114+115, LXX 146+147 = Heb 147), so align each arak29 chapter to KJV c-1..c+2.
        for c, items in by_ch.items():
            win = sum((kjv.get(x, []) for x in (c - 1, c, c + 1, c + 2)), [])
            sm = difflib.SequenceMatcher(None, [w for w, _ in items], [w for w, _ in win],
                                         autojunk=False)
            for blk in sm.get_matching_blocks():
                if blk.size < 2:
                    continue
                for k in range(blk.size):
                    e = self.verse[items[blk.a + k][1]]
                    kv = win[blk.b + k][1]
                    if kv not in e["kjv"]:
                        e["kjv"].append(kv)
        for e in self.verse.values():
            e["kjv"].sort()
        self.norm = {k: norm(e["hy"]) for k, e in self.verse.items()}

    def verses(self, p: int) -> list[int]:
        return sorted(v for (c, v) in self.verse if c == p)

    def find(self, p: int, incipit: str) -> tuple[int, str] | None:
        """The FIRST verse of psalm p that starts with the incipit, else the first that
        contains it at a word boundary, else the first fuzzy match (>= 0.85)."""
        inc = norm(incipit)
        if not inc:
            return None
        vs = self.verses(p)
        for v in vs:
            if self.norm[(p, v)].startswith(inc):
                return v, "starts"
        for v in vs:
            if f" {inc}" in f" {self.norm[(p, v)]}":
                return v, "inside"
        w = inc.split()
        best = None
        for v in vs:
            t = self.norm[(p, v)].split()
            for i in range(max(1, len(t) - len(w) + 1)):
                r = difflib.SequenceMatcher(None, inc, " ".join(t[i:i + len(w)])).ratio()
                if r >= 0.85 and (best is None or r > best[0] + 1e-9):
                    best = (r, v)
        return (best[1], "fuzzy") if best else None

    def opens(self, incipit: str) -> set[int]:
        """Psalms whose first or second verse (after a superscription) starts with it."""
        inc = norm(incipit)
        return {c for (c, v), t in self.norm.items()
                if v <= 2 and inc and len(inc) >= 4 and t.startswith(inc)}


# ---------------------------------------------------------------------------------------
# Finding the Midday cue in a day's entry
# ---------------------------------------------------------------------------------------

_NUM = r"[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃաբգդեզէըթժիլխծկհձղճ]{1,4}"
# A reading is a citation: the book, then a chapter numeral and a verse number within a
# few words ("Առակ. ԺԵ. 27.", "Առաքեալն ա. Կորն. Բ. 6."). Without it a hymn title such as
# «Իմաստութիւն երկնային» or «Թագաւոր յաւիտեան» would pass for Wisdom or Kings.
_CITES = r"(?=[^։:]{0,40}?(?<![ա-ֆԱ-Ֆ])[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃ]{1,4}\s*[.,․]?\s*\d)"
_GOSPEL = r"(?<![ա-ֆԱ-Ֆ])Աւետարան(?!եց)" + _CITES
_READING = (r"(?<![ա-ֆԱ-Ֆ])(?:Մարգարէ|Առաքեալն|Գործք|Կաթ\s*\.|Առակ|Եսայ|"
    r"Երեմ|Եզեկ|Դանիէլ|Յոբ|Ծննդոց|Ելից|Թագաւոր|Իմաստ|Ժողով|Զաքար|Միքի|Յովէլ|Յովնան|"
    r"Մաղաք|Ամովս|Ովսէ|Սոփոն|Նաւում|Յեսու|Դատաւոր|Թուոց|Ղեւտ|Երկրորդ\s+օրին|Գիրք|"
    r"Ընթերցուած)" + _CITES)
# A cue with no full stop before the next reading runs on into it
# («Ճաշու սաղմոս ԿԴ. Քեզ վայելէ. Մարգարէ Եսայ. ԾԴ. 1.», p459.084).
READING_IN_CUE = re.compile(r"(?P<gospel>" + _GOSPEL + r")|" + _READING)
TOKEN = re.compile(
    r"(?P<jashoo>Ճաշու|Սուրբ\s+[Աա]ստուած)"
    r"|(?P<morning>[Աա]ռաւօտու|յառաւօտուն)"
    r"|(?P<other>[Յյ]?[Եե]րեկոյի|Արձակման|Հսկման)"
    r"|(?P<proper>սաղմոս\s+ըստ\s+աւուր\s+պատշաճին)"
    r"|(?P<mesedi>Մեսե(?:դի|դ)?\s*\.?\s*(?P<mnum>" + _NUM + r")\s*[.․])"
    r"|(?P<alleluia>Ալէ\s*\.)"
    r"|(?P<gospel>" + _GOSPEL + r")"
    r"|(?P<reading>" + _READING + r")"
    r"|(?P<cue>(?<![ա-ֆԱ-Ֆ])[Սս]աղ(?:մոս)?(?![ա-ֆ])\s*[.․,]?\s*(?:(?:կց)\s*[.․]\s*)?"
    r"(?:(?P<num>" + _NUM + r")\s*[.․՝]\s*|(?P<num2>[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃ]{2,4})\s+(?=[Ա-Ֆ]))?"
    r"(?P<body>[^։:]{2,120}))"
)
# The heading that opens a day's entry: a weekday, optionally ordinal ("Երրորդ Կիւրակէ",
# "Առաջին չորեքշաբաթ"), or a feast's day ("Յերկրորդում աւուր"), at a line start or
# after a full stop.
HEADING = re.compile(
    r"(?:^|(?<=[։:]))\s*(?:(?:Առաջին|Երկրորդ|Երրորդ|Չորրորդ|Հինգերորդ|Վեցերորդ|Եօթներորդ|"
    r"Ութերորդ)\s+)?(?:[Կկ]իւրակէ|[Եե]րկուշաբաթ|[Եե]րեքշաբաթ|[Չչ]որեքշաբաթ|[Հհ]ինգշաբաթ|"
    r"[Ոո]ւրբաթ|[Շշ]աբաթ(?![ա-ֆ]))|(?:^|(?<=[։:]))\s*Յ[ա-ֆ]+ում\s+աւուր")
READING_START = re.compile(
    r"^(?:Մարգարէ|Առաքեալն|Գործք|Աւետարան(?!եց)|Կաթ|Առակ|Եսայ|Երեմ|Եզեկ|Դանիէլ|Յոբ|Ծննդոց|"
    r"Ելից|Թագաւոր|Իմաստ|Ժողով|Զաքար|Միքի|Յովէլ|Յովնան|Մաղաք|Ամովս|Ովսէ|Սոփոն|Նաւում|"
    r"Յեսու|Դատաւոր|Թուոց|Ղեւտ|Ալէ|Քարոզ|Աղօթք|Հմբ|Շարական|Մեծ)")
TRAILING_RUBRIC = re.compile(r"\s*(?:զփոխն?|զփոխս)?\s*լման\s+ասա.*$|\s*օրհ\s*$")


def parse_cue(num: str | None, body: str) -> dict:
    """-> {"num": str|None, "verse": incipit sung, "extra": [other non-refrain incipits]}"""
    segs = [s.strip(" ,") for s in re.split(r"[.․]", body)]
    verse, extra, refrain_next, kc_next = None, [], False, False
    for s in segs:
        if not s:
            continue
        m = re.match(r"^(կցորդ|կց|փոխ)\s*,?\s*(.*)$", s)
        if m:
            kind, s = m.group(1), m.group(2).strip()
            refrain_next, kc_next = kind == "փոխ", kind != "փոխ"
            if not s:
                continue
        if READING_START.match(s):
            break
        # performance rubrics before the incipit: "ողբաձայն" (lamenting), "ստողոգի"
        s = re.sub(r"^(?:(?:ողբաձայն|ստողոգի|ձայնիւ\s+\S+)\s*,?\s*)+", "", s).strip()
        s = TRAILING_RUBRIC.sub("", s).strip()
        if not s:
            continue
        if refrain_next:
            refrain_next = False
            continue
        if kc_next or verse is None:
            if kc_next and verse is not None:
                extra.append(verse)
            verse, kc_next = s, False
        else:
            extra.append(s)
        if len(extra) >= 3:
            break
    return {"num": num, "verse": verse, "extra": extra}


def midday_item(book: Book, lo: int, hi: int, first: int | None = None) -> dict | None:
    """The psalm item of the day's Midday (Ճաշու) readings in the entry lines lo..hi: a
    psalm cue, a Մեսեդի, "the psalm proper to the day", or a rubric naming another
    hour's psalm. None when the entry has none.

    It is the last such item before the entry's first Midday reading. The entry opens at
    the last day heading before ``first`` (its first served reading). Hours are tracked
    as the entry runs: a morning marker ("Առաւօտու", "յառաւօտուն") makes the next Gospel
    the morning Gospel, and any cue before it the morning psalm; "Ճաշու" or the
    Trisagion ("Սուրբ աստուած") opens the Midday; an evening, dismissal or vigil marker
    voids the cue before it. A cue right after "Ալէ." is an Alleluia verse."""
    s, owner = book.stream(lo, hi)
    start = 0
    if first is not None and first in owner:
        at = owner.index(first)
        heads = [h.start() for h in HEADING.finditer(s) if h.start() < at]
        start = heads[-1] if heads else 0
    hour, cand, after_alleluia = None, None, False
    for m in TOKEN.finditer(s, start):
        kind = next(k for k in ("jashoo", "morning", "other", "proper", "mesedi", "alleluia",
                                "gospel", "reading", "cue") if m.group(k))
        line = book.ids[owner[m.start()]]
        was_alleluia, after_alleluia = after_alleluia, kind == "alleluia"
        if kind == "jashoo":
            hour = "jashoo"
        elif kind == "morning":
            hour, cand = "morning", None
        elif kind == "other":
            hour, cand = None, None
        elif kind in ("gospel", "reading"):
            if kind == "gospel" and hour != "jashoo":
                # The Midday readings never open with the Gospel (the Apostle comes
                # first), so a Gospel before the Midday is the morning's or the vigil's,
                # marked or not, and so is the psalm before it.
                cand = None
                continue
            return cand              # the first Midday reading
        elif kind in ("proper", "mesedi"):
            cand = {"kind": kind, "line": line, "printed": m.group(0)}
        elif kind == "cue" and not was_alleluia:
            if re.match(r"^[\s,]*(?:եւ\s+)?[Գգ]իրք[\s,]", m.group("body")):
                cand = {"kind": "rubric", "line": line, "printed": m.group(0)[:60]}
                continue
            num = m.group("num") or m.group("num2")
            if num and numeral(num) is None and m.group("num2"):
                num = None
            cue = parse_cue(num, m.group("body") if num or not m.group("num2")
                            else m.group("num2") + " " + m.group("body"))
            body_reading = READING_IN_CUE.search(m.group("body"))
            if cue["verse"]:
                end = m.start("body") + body_reading.start() if body_reading else m.end()
                printed = re.sub(r"\s+", " ", s[m.start():end]).strip(" .")
                cand = {"kind": "psalm", "line": line, "printed": printed, **cue}
            if body_reading:         # the cue ran on into a reading
                if body_reading.group("gospel") and hour != "jashoo":
                    cand = None      # a morning or vigil Gospel, as above
                    continue
                return cand
    return None


# ---------------------------------------------------------------------------------------
# Date -> entry, via the readings (build time only)
# ---------------------------------------------------------------------------------------

class Bridge:
    def __init__(self, book: Book, table_path: Path):
        self.book = book
        rows = json.loads(table_path.read_text(encoding="utf-8"))
        self.table = {r["served"]: [book.pos[l] for l in r["lines"] if l in book.pos]
                      for r in rows}
        self.all_lines = sorted({i for v in self.table.values() for i in v})

    def entry(self, readings: list[str]) -> tuple[int, int, int] | None:
        """(lo, hi, first): the lines around the day's entry and the line it was anchored
        on, or None if no reading is placed.

        Anchor on a printed line of the first served reading and count how many of the
        following readings are printed after it, in order, within 45 lines. When the
        first reading (often the morning Gospel) is printed elsewhere but not as a
        citation in the day's own entry, anchoring on the second reading explains more
        of the day; that anchor is used only when it does strictly better."""
        def run(k: int, a: int) -> list[int]:
            out, pos = [a], a
            for x in readings[k + 1:]:
                nxt = [i for i in self.table.get(x, []) if pos < i <= a + 45]
                if nxt:
                    pos = min(nxt)
                    out.append(pos)
            return out

        best = None
        for k in range(min(3, len(readings))):
            for a in self.table.get(readings[k], []):
                r = run(k, a)
                score = len(r) + (k == 0) * 0.5      # ties go to the first reading
                if best is None or score > best[0] or (score == best[0] and a < best[1][0]):
                    best = (score, r)
        if best is None:
            return None
        mine = set(best[1])
        first, hi = min(mine), max(mine)
        prev = [j for j in self.all_lines if j < first and j not in mine]
        lo = max(first - 14, (prev[-1] + 1) if prev else 0)
        return lo, hi, first


# ---------------------------------------------------------------------------------------
# The build
# ---------------------------------------------------------------------------------------

TSV_COLS = ["key", "printed_number", "incipit", "hy_psalm", "hy_verse", "kjv_psalm",
            "kjv_verse", "method", "status", "days", "lines", "printed", "note"]


def cue_key(num: int | None, incipit: str) -> str:
    return f"{num if num is not None else '?'}|{norm(incipit)}"


def load_review() -> dict[str, dict]:
    if not OUT_TSV.exists():
        return {}
    with OUT_TSV.open(encoding="utf-8") as f:
        return {r["key"]: r for r in csv.DictReader(f, delimiter="\t")}


def build(args) -> tuple[dict, list[dict], list[str]]:
    book = Book(args.book_text)
    psalter = Psalter(args.arak29, args.kjv_zip)
    bridge = Bridge(book, args.print_table)
    review = load_review()
    problems: list[str] = []
    catalog = json.loads((REPO / "armenian_lectionary/data/observance_catalog.json")
                         .read_text(encoding="utf-8"))
    problems += [f"NO_PSALM_IDS names {i!r}, which is not an observance id"
                 for i in sorted((NO_PSALM_IDS | ADDED_IDS) - set(catalog))]

    # 1. Every day in the build range: its observances and its Midday item.
    days = []
    d = datetime.date(BUILD_YEARS[0], 1, 1)
    while d <= datetime.date(BUILD_YEARS[1], 12, 31):
        r = compute_armenian_lectionary(d)
        span = bridge.entry(r["ReadingsList"])
        item = midday_item(book, *span) if span else None
        days.append({"date": d, "wd": WEEKDAYS[d.weekday()], "ids": tuple(r["ObservanceIds"]),
                     "item": item})
        d += datetime.timedelta(1)

    # 2. Each printed cue. Its number, if printed; whether it names several psalms (an
    #    extra incipit that opens another psalm: Eastertide's three-psalm cues).
    ir9_items = {wd: midday_item(book, book.pos[l] - 3, book.pos[l] + 2, book.pos[l] + 1)
                 for wd, l in IR9_PRECEDENT.items()}
    psalm_items = [x["item"] for x in days if x["item"] and x["item"]["kind"] == "psalm"]
    psalm_items += [it for it in ir9_items.values() if it and it["kind"] == "psalm"]
    for it in psalm_items:
        it["n"] = numeral(it["num"]) if it["num"] else None
        if it["num"] and it["n"] is None:
            problems.append(f"{it['line']}: {it['num']!r} is not a numeral ({it['printed']})")
        others = set().union(*(psalter.opens(e) for e in it["extra"])) if it["extra"] else set()
        if others - {it["n"]}:
            it["kind"] = "multi"
    single = [it for it in psalm_items if it["kind"] == "psalm"]

    # 3. Canonical cues. A short incipit ("Կեցո") is the same cue as the longer ones of
    #    the same psalm it begins ("Կեցո զծառայս", "Կեցո զծառայս քո") as long as those
    #    form one chain; two that branch ("Որպէս իւղ", "Որպէս ցօղ") stay apart. A
    #    numberless cue ("Ճաշու Սաղ. Քեզ վայելէ") takes the number its chain has elsewhere.
    def chain(forms: set[str], v: str) -> set[str]:
        words = v.split()
        for k in range(1, len(words) + 1):
            u = " ".join(words[:k])
            ext = sorted((w for w in forms if w == u or w.startswith(u + " ")), key=len)
            if all(b == a or b.startswith(a + " ") for a, b in zip(ext, ext[1:])):
                return set(ext)
        return {v}

    forms = collections.defaultdict(set)
    for it in single:
        if it["n"] is not None:
            forms[it["n"]].add(norm(it["verse"]))
    for it in single:
        if it["n"] is None:
            v = norm(it["verse"])
            hits = collections.Counter()
            for n, fs in forms.items():
                for w in fs:
                    if w == v or w.startswith(v + " ") or v.startswith(w + " "):
                        hits[n] += 1
            it["n"] = hits.most_common(1)[0][0] if len(hits) == 1 else None
    forms = collections.defaultdict(set)
    for it in single:
        forms[it["n"]].add(norm(it["verse"]))

    cues: dict[str, dict] = {}
    for it in single:
        ch = chain(forms[it["n"]], norm(it["verse"]))
        it["key"] = cue_key(it["n"], min(ch, key=len))
        c = cues.setdefault(it["key"], {"n": it["n"], "incipit": max(ch, key=len),
                                        "printed": collections.Counter(), "lines": set(),
                                        "days": 0, "numbers": collections.Counter()})
        c["printed"][it["printed"]] += 1
        c["lines"].add(it["line"])
        c["days"] += 1
        c["numbers"][(it["num"] or "—").upper()] += 1
    for it in ir9_items.values():   # the precedent lines are not days: don't count them
        if it and it.get("key"):
            cues[it["key"]]["days"] -= 1

    # 4. Resolve each cue to a verse: the named psalm; else the same words printed under
    #    a confusable number elsewhere in the book; else a confusable number in arak29.
    incipits_of = collections.defaultdict(set)
    for c in cues.values():
        if c["n"] is not None:
            incipits_of[c["n"]].add(c["incipit"])
    for key, c in cues.items():
        rv = review.get(key, {})
        n, inc = c["n"], c["incipit"]
        res, method = None, None
        if n is not None:
            hit = psalter.find(n, inc)
            if hit:
                res, method = (n, hit[0]), hit[1]
            else:
                printed = max(c["numbers"], key=c["numbers"].get)
                alts = confusable_variants(printed) if printed != "—" else []
                for alt in alts:
                    if any(w == inc or w.startswith(inc + " ") or inc.startswith(w + " ")
                           for w in incipits_of[alt]) and psalter.find(alt, inc):
                        res, method = (alt, psalter.find(alt, inc)[0]), "renumbered"
                        break
                else:
                    for alt in alts:
                        hit = psalter.find(alt, inc)
                        if hit and hit[1] == "starts":
                            res, method = (alt, hit[0]), "renumbered"
                            break
        status = rv.get("status") or "auto"
        if status == "override":
            res = (int(rv["hy_psalm"]), int(rv["hy_verse"]))
            method = "override"
        elif status == "approved" and (str(res[0]) if res else "", str(res[1]) if res else "") \
                != (rv.get("hy_psalm"), rv.get("hy_verse")):
            problems.append(f"approved cue {key} now resolves to {res}, "
                            f"not {rv.get('hy_psalm')}:{rv.get('hy_verse')}")
        c["res"], c["method"], c["status"], c["note"] = res, method or "unresolved", \
            status, rv.get("note", "")
        kj = psalter.verse[res]["kjv"] if res else []
        c["kjv"] = kj[0] if kj else None
        if res and not kj:
            problems.append(f"cue {key}: no KJV verse aligned to {res}")

    # 4. Observances (+ weekday) -> cue. Unanimous or nothing.
    def served(x) -> str | None:
        it = x["item"]
        if not it:
            return None
        if it["kind"] != "psalm":
            return it["kind"]
        return it["key"] if cues[it["key"]]["res"] else "unresolved"

    def verse(v: str):
        return tuple(cues[v]["res"]) if v in cues else v

    groups = collections.defaultdict(list)
    for x in days:
        groups[x["ids"]].append(x)
    by_obs: dict[str, object] = {}
    conflicts = []
    for ids, xs in sorted(groups.items()):
        if not ids or set(ids) & NO_PSALM_IDS:
            continue
        vals = collections.Counter(served(x) for x in xs if served(x))
        if not vals:
            continue
        if len({verse(v) for v in vals}) == 1:
            v = vals.most_common(1)[0][0]
            if v in cues:
                by_obs["|".join(ids)] = _entry(v, xs)
            continue
        per_wd = collections.defaultdict(collections.Counter)
        for x in xs:
            if served(x):
                per_wd[x["wd"]][served(x)] += 1
        if all(len({verse(v) for v in c}) == 1 for c in per_wd.values()):
            m = {wd: _entry(c.most_common(1)[0][0], [x for x in xs if x["wd"] == wd])
                 for wd, c in per_wd.items() if c.most_common(1)[0][0] in cues}
            if m:
                by_obs["|".join(ids)] = {"by_weekday": m}
            continue
        conflicts.append(f"{'|'.join(ids)}: {dict(vals)}")
    for c in conflicts:
        print(f"note: observances disagree, nothing served: {c}", file=sys.stderr)

    # 5. IR-9's weekday cues, read off the precedent lines.
    ir9 = {}
    for wd, line in IR9_PRECEDENT.items():
        it = ir9_items[wd]
        if not it or it["kind"] != "psalm":
            problems.append(f"IR-9 precedent {line} ({wd}) has no psalm cue")
            continue
        key = it["key"]
        if key not in cues or not cues[key]["res"]:
            problems.append(f"IR-9 precedent {line}: cue {key} is not resolved")
            continue
        ir9[wd] = {"cue": key, "line": line}

    out = {
        "about": "Midday (Ճաշու) psalm of the day, keyed by ObservanceIds. Built by "
                 "dev/build_psalms.py; see docs/sources/tonatsooyts-psalm-of-the-day.md.",
        "cues": {k: {"hy": list(c["res"]), "kjv": list(c["kjv"]),
                     "printed": c["printed"].most_common(1)[0][0]}
                 for k, c in sorted(cues.items())
                 if c["res"] and c["kjv"]},
        "by_observances": by_obs,
        "ir9": ir9,
    }
    rows = []
    for k, c in sorted(cues.items(), key=lambda kv: (kv[1]["n"] or 0, kv[0])):
        rows.append({
            "key": k, "printed_number": ",".join(sorted(c["numbers"])), "incipit": c["incipit"],
            "hy_psalm": c["res"][0] if c["res"] else "", "hy_verse": c["res"][1] if c["res"] else "",
            "kjv_psalm": c["kjv"][0] if c["kjv"] else "", "kjv_verse": c["kjv"][1] if c["kjv"] else "",
            "method": c["method"], "status": c["status"], "days": c["days"],
            "lines": " ".join(sorted(c["lines"])[:4]) + (" …" if len(c["lines"]) > 4 else ""),
            "printed": c["printed"].most_common(1)[0][0], "note": c["note"],
        })
    # What each day of the build range gets, and why not when nothing (the doc's
    # "Coverage" table). IR-9 days are counted by the runtime's own test.
    conflicted = {c.split(":")[0] for c in conflicts}
    stats = collections.Counter()
    for x in days:
        key, it = "|".join(x["ids"]), x["item"]
        entry = by_obs.get(key)
        if entry and ("by_weekday" not in entry or x["wd"] in entry["by_weekday"]):
            why = "served"
        elif set(x["ids"]) & NO_PSALM_IDS:
            why = "great feast or Holy Week (decision 6)"
        elif x["ids"] and all(re.fullmatch(r"nativity_fast_day_\d+", i)
                              for i in set(x["ids"]) - ADDED_IDS):
            why = "Nativity fast (IR-9 at runtime)"
        elif not it:
            why = "no Midday item found"
        elif it["kind"] == "psalm" and not cues[it["key"]]["res"]:
            why = "cue unresolved"
        elif it["kind"] == "psalm":
            why = "observances disagree" if key in conflicted else "psalm (other)"
        else:
            why = it["kind"]
        stats[why] += 1
    print(json.dumps(dict(stats.most_common()), ensure_ascii=False), file=sys.stderr)
    return out, rows, problems


def _entry(key: str, xs: list[dict]) -> dict:
    lines = collections.Counter(x["item"]["line"] for x in xs
                                if x["item"] and x["item"].get("key") == key)
    return {"cue": key, "line": lines.most_common(1)[0][0] if lines else None}


def render(out: dict, rows: list[dict]) -> tuple[str, str]:
    # One record per line, so a rebuild's diff shows which cue or day changed.
    def block(d: dict) -> str:
        return "{\n" + ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: "
                                   f"{json.dumps(v, ensure_ascii=False)}"
                                   for k, v in d.items()) + "\n }"
    js = ("{\n" f' "about": {json.dumps(out["about"], ensure_ascii=False)},\n'
          f' "cues": {block(out["cues"])},\n'
          f' "by_observances": {block(out["by_observances"])},\n'
          f' "ir9": {block(out["ir9"])}\n' "}\n")
    buf = io.StringIO()
    w = csv.DictWriter(buf, TSV_COLS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return js, buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k, v in DEFAULTS.items():
        ap.add_argument("--" + k.replace("_", "-"), type=Path, default=v)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    missing = [str(getattr(args, k)) for k in DEFAULTS if not getattr(args, k).exists()]
    if missing:
        print("missing inputs:\n  " + "\n  ".join(missing), file=sys.stderr)
        return 2
    out, rows, problems = build(args)
    for p in problems:
        print("PROBLEM", p, file=sys.stderr)
    if problems:
        print(f"{len(problems)} problems; nothing written", file=sys.stderr)
        return 1
    js, tsv = render(out, rows)
    if args.check:
        same = OUT_JSON.exists() and OUT_JSON.read_text(encoding="utf-8") == js and \
            OUT_TSV.exists() and OUT_TSV.read_text(encoding="utf-8") == tsv
        print("up to date" if same else "OUT OF DATE", file=sys.stderr)
        return 0 if same else 1
    OUT_JSON.write_text(js, encoding="utf-8")
    OUT_TSV.write_text(tsv, encoding="utf-8")
    print(f"wrote {OUT_JSON.relative_to(REPO)} ({len(out['cues'])} cues, "
          f"{len(out['by_observances'])} observance keys) and {OUT_TSV.relative_to(REPO)} "
          f"({len(rows)} rows); {len(problems)} problems", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
