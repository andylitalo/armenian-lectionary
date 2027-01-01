"""The witness texts the alignment draft reads, and a fuzzy locator for the print's words.

Each witness is ``{(chapter, verse): Verse}`` in that witness's own numbering:

- ``arak``: the Grabar Bible of 1895, as arak29.am pages (the Armenian cells only, by their own
  ``c:v`` label). Each word keeps its arak29 English gloss, which bridges it to the KJV.
- ``ne``: Nor Ejmiatsin (1994), bahk's ``hub/data/bible_hy`` corpus: the ``ne`` ranges must
  match the text bahk serves. shavigh.am's copy of the same translation (dumped 2026-12-31 to
  ``docs/versification-tools/shavigh_ne_raw/``, parsed beside it) was checked as a second
  witness: pointing ``NE_BIBLE_DIR`` at a cleaned copy of it changes no
  ``print-alignment.tsv`` row, nor the machine's reading of a reviewed one. It numbers Mark 9,
  1 Thess 4, 2 Thess 2 and Romans 14 as bahk's copy does, has the Ps 9, 113 and 151 verses
  bahk's copy lost (the source of bahk PR #644's fill, so not a second confirmation of it),
  and gives Ps 16 fifteen verses where bahk's copy has 14. Its own verse markers are faulty
  in about 50 chapters, so it is not used as is.
- ``kjv``: eBible's ``eng-kjv`` USFM with the Apocrypha (the zip itself, not unpacked).
- ``shav``: shavigh.am's Grabar (``/gl/``), WordPress API dumps. A supporting witness for the
  review sheet; it covers only some books.

None of them is in this repository, and none is committed: the texts are not ours to publish.
Each path comes from an environment variable, else the place the church workspace keeps it
(beside this repository's checkout). Every file is read as data; nothing in them is executed.
"""
from __future__ import annotations

import glob
import html
import json
import os
import re
import zipfile
from difflib import SequenceMatcher
from functools import lru_cache

from armenian_lectionary.book_names import served_head

_WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
PATHS = {
    "ARAK29_DIR": os.path.join(_WORKSPACE, "docs", "versification-tools", "arak29_raw"),
    "NE_BIBLE_DIR": os.path.join(_WORKSPACE, "bahk", "hub", "data", "bible_hy"),
    "KJV_USFM_ZIP": os.path.join(_WORKSPACE, "hye_pray", "pipeline", "cache", "scripture",
                                 "eng-kjv_usfm.zip"),
    "SHAVIGH_DIR": os.path.join(_WORKSPACE, "docs", "versification-tools", "shavigh_raw"),
}


def path(var: str) -> str:
    """``$var``, else its default. It may not exist."""
    return os.environ.get(var) or PATHS[var]


def missing() -> list[str]:
    """The witnesses the draft needs and cannot find (shavigh is optional)."""
    return [f"{v} ({path(v)})" for v in ("ARAK29_DIR", "NE_BIBLE_DIR", "KJV_USFM_ZIP")
            if not os.path.exists(path(v))]


# Served (NKJV) head -> (arak29 code, USFM, shavigh file stem). The source's heads are mapped
# through ``served_head`` below, so either may be used.
_BOOKS_BY_SOURCE_HEAD = {
    "Genesis": ("Gen", "GEN", "gen"), "Exodus": ("Ex", "EXO", "ex"),
    "Leviticus": ("Lev", "LEV", "lev"), "Numbers": ("Num", "NUM", "num"),
    "Deuteronomy": ("Deut", "DEU", "deut"), "Joshua": ("Josh", "JOS", "josh"),
    "1 Samuel": ("1Kings", "1SA", "1kgdm"), "2 Samuel": ("2Kings", "2SA", "2kgdm"),
    "1 Kings": ("3Kings", "1KI", "3kgdm"), "2 Kings": ("4Kings", "2KI", "4kgdm"),
    "2 Chronicles": ("2Chron", "2CH", "2chr"), "Job": ("Job", "JOB", "job"),
    "Proverbs": ("Prov", "PRO", "prov"), "Ecclesiastes": ("Eccles", "ECC", "eccl"),
    "Song of Solomon": ("Song", "SNG", "song"), "Wisdom": ("Wis", "WIS", "wis"),
    "Isaiah": ("Is", "ISA", "isa"), "Jeremiah": ("Jer", "JER", "jer"),
    "Lamentations": ("Lam", "LAM", "lam"), "Baruch": ("Bar", "BAR", "bar"),
    "Ezekiel": ("Ezek", "EZK", "ezek"), "Daniel": ("Dan", "DAN", "dan"),
    "Hosea": ("Hos", "HOS", "hos"), "Joel": ("Joel", "JOL", "joel"),
    "Amos": ("Amos", "AMO", "amos"), "Obadiah": ("Obad", "OBA", "obad"),
    "Jonah": ("Jon", "JON", "jon"), "Micah": ("Mic", "MIC", "mic"),
    "Nahum": ("Nahum", "NAM", "nah"), "Habakkuk": ("Hab", "HAB", "hab"),
    "Zephaniah": ("Zeph", "ZEP", "zeph"), "Haggai": ("Hag", "HAG", "hag"),
    "Zechariah": ("Zech", "ZEC", "zech"), "Malachi": ("Mal", "MAL", "mal"),
    "Judith": ("Judith", "JDT", "jdt"), "Esther": ("Esther", "EST", "esth"),
    "2 Maccabees": ("2Mac", "2MA", "2mac"),
    "Matthew": ("Mt", "MAT", "mt"), "Mark": ("Mk", "MRK", "mk"),
    "Luke": ("Lk", "LUK", "lk"), "John": ("Jn", "JHN", "jn"),
    "Acts of the Apostles": ("Acts", "ACT", "acts"),
    "St. Paul's Epistle to the Romans": ("Rom", "ROM", "rom"),
    "St. Paul's First Epistle to the Corinthians": ("1Cor", "1CO", "1cor"),
    "St. Paul's Second Epistle to the Corinthians": ("2Cor", "2CO", "2cor"),
    "St. Paul's Epistle to the Galatians": ("Gal", "GAL", "gal"),
    "St. Paul's Epistle to the Ephesians": ("Eph", "EPH", "eph"),
    "St. Paul's Epistle to the Philippians": ("Phil", "PHP", "phil"),
    "St. Paul's Epistle to the Colossians": ("Col", "COL", "col"),
    "St. Paul's First Epistle to the Thessalonians": ("1Thess", "1TH", "1thess"),
    "St. Paul's Second Epistle to the Thessalonians": ("2Thess", "2TH", "2thess"),
    "St. Paul's First Epistle to Timothy": ("1Tim", "1TI", "1tim"),
    "St. Paul's Second Epistle to Timothy": ("2Tim", "2TI", "2tim"),
    "St. Paul's Epistle to Titus": ("Tit", "TIT", "tit"),
    "St. Paul's Epistle to the Hebrews": ("Heb", "HEB", "heb"),
    "St. James General Epistle": ("Jas", "JAS", "jas"),
    "St. Peter's First Epistle General": ("1Pet", "1PE", "1pet"),
    "St. Peter's Second Epistle General": ("2Pet", "2PE", "2pet"),
    "St. John's First Epistle General": ("1Jn", "1JN", "1jn"),
    "St. John's Second Epistle General": ("2Jn", "2JN", "2jn"),
    "St. John's Third Epistle": ("3Jn", "3JN", "3jn"),
    "St. Jude's General Epistle": ("Jude", "JUD", "jude"),
}
BOOKS = {served_head(k): v for k, v in _BOOKS_BY_SOURCE_HEAD.items()}
# The Psalter, which no reading cites: the psalm register's (``psalms``) only. Kept out of
# ``BOOKS``, which ``align_plus`` trains its tables on and ``align`` reads its heads from, so
# adding it changes neither.
PSALTER = {"Psalms": ("Ps", "PSA", "ps")}


def _book(book: str) -> tuple | None:
    head = served_head(book)
    return BOOKS.get(head) or PSALTER.get(head)


def usfm(book: str) -> str | None:
    """The USFM code of a served (or source) head; None for one with no witness book."""
    b = _book(book)
    return b[1] if b else None


def hnorm(s: str) -> list[str]:
    """Armenian words, normalized: lower case, ՚ and punctuation dropped, և→եւ, օ→աւ."""
    s = s.lower().replace("՚", "").replace("'", "").replace("`", "").replace("և", "եւ")
    s = s.replace("օ", "աւ")
    s = re.sub(r"[^ա-ֆ]+", " ", s)
    return s.split()


class Verse:
    """One verse: its text, normalized words, the words' English glosses (1895 only), and
    ``pos``, its place on its chapter's page (1895 only: the order a repeated label keeps)."""
    __slots__ = ("text", "words", "gloss", "pos")

    def __init__(self, text, words, gloss=None, pos=None):
        self.text, self.words, self.gloss, self.pos = text, words, gloss, pos


def ordered(vmap: dict) -> list[tuple[int, int]]:
    """``vmap``'s keys in reading order: by chapter, then by place on the page where the
    witness records one (the 1895), else by verse number."""
    return sorted(vmap, key=lambda k: (k[0], vmap[k].pos if vmap[k].pos is not None else k[1],
                                       k[1]))


# ----------------------------------------------------------------------------- 1895 (arak29)
_A_CELL = re.compile(r"<td[^>]*bgcolor='(?:#FFFFCC|#EEEEFF)'[^>]*>(.*?)</td>", re.S)
_A_TOK = re.compile(r"<a title='([^']*)'[^>]*>(.*?)</a>|<sup>.*?</sup>|<[^>]+>|([^<]+)", re.S)


def _gloss(title: str) -> frozenset:
    m = re.search(r"Eng:\s*(.*)", title, re.S)
    if not m:
        return frozenset()
    return frozenset(re.findall(r"[a-z]+", m.group(1).lower()))


# A chapter page of arak29 may label two runs of verses alike: the 1895 numbers the Song's
# Armenian addition a second 8:1-6 after 8:14, Proverbs 24's Septuagint plus a second 24:1-5,
# Psalms 9 and 113 a second run for the Hebrew Psalms 10 and 115, Psalm 150 a second run for
# Psalm 151; Exodus 39 and Sirach 16, 17, 29 and 39 repeat one label. The first verse with a
# label keeps it. A later one is never dropped: a run listed here takes its own chapter (the
# addition is served as the Song's chapter 9, #79), any other is keyed ``(chapter, DUPLICATE
# * n + verse)`` for the label's ``n``-th repeat (Proverbs' second 24:1 is ``(24, 1001)``), and
# keeps its place on the page (``Verse.pos``).
REPEATED_RUN_CHAPTER = {("Song of Solomon", 8): 9}
DUPLICATE = 1000


@lru_cache(None)
def arak(book: str) -> dict:
    b = _book(book)
    if not b:
        return {}
    out = {}
    for f in sorted(glob.glob(os.path.join(path("ARAK29_DIR"), f"t{b[0]}_*.htm"))):
        with open(f, encoding="utf-8", errors="replace") as fh:
            page = fh.read()
        seen: dict = {}
        for pos, cell in enumerate(_A_CELL.findall(page)):
            lab = re.search(r"<b>(\d+):(\d+)</b>", cell)
            if not lab:
                continue
            c, v = int(lab.group(1)), int(lab.group(2))
            n = seen[(c, v)] = seen.get((c, v), 0) + 1
            if n == 1:
                key = (c, v)
            elif (served_head(book), c) in REPEATED_RUN_CHAPTER and n == 2:
                key = (REPEATED_RUN_CHAPTER[(served_head(book), c)], v)
            else:
                key = (c, DUPLICATE * (n - 1) + v)
            words, gloss, raw = [], [], []
            for m in _A_TOK.finditer(cell[lab.end():]):
                if m.group(2) is not None:
                    t = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
                    g = _gloss(html.unescape(m.group(1)))
                elif m.group(3) is not None:
                    t, g = html.unescape(m.group(3)), frozenset()
                else:
                    continue
                raw.append(t)
                for w in hnorm(t):
                    words.append(w)
                    gloss.append(g)
            # A renumbered run is a chapter of its own: it reads after the page's verses.
            place = pos if key[0] == c else len(page) + pos
            out[key] = Verse(re.sub(r"\s+", " ", "".join(raw)).strip(), words, gloss, place)
    return out


# ----------------------------------------------------------------------------- Nor Ejmiatsin
@lru_cache(None)
def _ne_manifest() -> dict:
    with open(os.path.join(path("NE_BIBLE_DIR"), "usfm_mapping.json"), encoding="utf-8") as f:
        return {x["usfm"]: x["idArt"] for x in json.load(f)}


@lru_cache(None)
def ne(book: str) -> dict:
    code = usfm(book)
    ida = _ne_manifest().get(code) if code else None
    f = os.path.join(path("NE_BIBLE_DIR"), "books", f"{ida}.json")
    if ida is None or not os.path.exists(f):
        return {}
    with open(f, encoding="utf-8") as fh:
        d = json.load(fh)
    out = {}
    for c, vs in d["chapters"].items():
        for v, t in vs.items():
            try:
                out[(int(c), int(v))] = Verse(t, hnorm(t))
            except ValueError:
                pass
    return out


# ----------------------------------------------------------------------------- shavigh /gl/
@lru_cache(None)
def shav(book: str) -> dict:
    b = _book(book)
    f = os.path.join(path("SHAVIGH_DIR"), f"{b[2]}_api.json") if b else ""
    if not f or not os.path.exists(f):
        return {}
    try:
        with open(f, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError:
        return {}
    out = {}
    for p in data:
        m = re.search(r"(\d+)", html.unescape(p["title"]["rendered"]))
        if not m:
            continue
        ch = int(m.group(1))
        c = html.unescape(p["content"]["rendered"])
        c = re.sub(r"<br\s*/?>", "\n", c)
        c = re.sub(r"</p>", "\n", c)
        c = re.sub(r"<[^>]+>", "", c)
        cur, vs = None, {}
        for line in c.split("\n"):
            line = line.replace("\xa0", " ").strip()
            if not line:
                continue
            mm = re.match(r"^(\d+)\s*[\.․։:]?\s*(.*)", line)
            if mm:
                cur = int(mm.group(1))
                vs[cur] = mm.group(2)
            elif cur is not None:
                vs[cur] += " " + line
        for v, tx in vs.items():
            out.setdefault((ch, v), Verse(tx, hnorm(tx)))      # a chapter's first post wins
    return out


# ----------------------------------------------------------------------------- KJV
STOP = set("a an the and of to in at from be is are was were he she it they them him her his "
           "their its that which who whom this these those for with not unto upon i you ye thou "
           "thee thy thine we us our my me all by on as but or so then there s out up have has "
           "had shall will would should do did say said saith also into one even o what when"
           .split())


def stem(w: str) -> str:
    w = w.lower()
    for suf in ("eth", "est", "ing", "ed", "es", "s", "y"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            w = w[:-len(suf)]
            break
    return w[:5]


@lru_cache(None)
def _kjv_names() -> dict:
    with zipfile.ZipFile(path("KJV_USFM_ZIP")) as z:
        return {m.group(1): n for n in z.namelist()
                if (m := re.match(r"^\d+-(\w+?)eng-kjv\.usfm$", os.path.basename(n)))}


@lru_cache(None)
def kjv_book(code: str) -> dict:
    """A KJV book by USFM code (``ESG``, ``S3Y`` included)."""
    name = _kjv_names().get(code)
    if not name:
        return {}
    with zipfile.ZipFile(path("KJV_USFM_ZIP")) as z:
        text = z.read(name).decode("utf-8")
    out, ch = {}, 0
    for line in text.splitlines():
        m = re.match(r"\\c (\d+)", line)
        if m:
            ch = int(m.group(1))
            continue
        for vm in re.finditer(r"\\v (\d+)\s+(.*?)(?=\\v \d+|$)", line.strip()):
            t = re.sub(r"\\f .*?\\f\*", "", vm.group(2))
            t = re.sub(r"\|[a-z]+=\"[^\"]*\"", "", t)
            t = re.sub(r"\\\+?[a-z0-9]+\*?", " ", t)
            t = re.sub(r"\s+", " ", t).strip()
            ws = re.findall(r"[a-z]+", t.lower())
            out[(ch, int(vm.group(1)))] = Verse(t, ws, [stem(w) for w in ws])
    return out


def kjv(book: str) -> dict:
    code = usfm(book)
    return kjv_book(code) if code else {}


def verse_counts(vmap: dict) -> dict[int, int]:
    """``{chapter: last verse}``; a repeated label's later verses (``DUPLICATE``) are not
    counted."""
    out: dict[int, int] = {}
    for c, v in vmap:
        out[c] = max(out.get(c, 0), v % DUPLICATE)
    return out


# ----------------------------------------------------------------------------- the locator
@lru_cache(maxsize=500000)
def wsim(a: str, b: str) -> float:
    return 1.0 if a == b else SequenceMatcher(None, a, b, autojunk=False).ratio()


def stream(vmap: dict, chapters) -> list[tuple]:
    """The verses of ``chapters`` as one word stream: (word, (c, v), index in verse, length)."""
    out = []
    for key in (k for k in ordered(vmap) if k[0] in chapters):
        ws = vmap[key].words
        for i, w in enumerate(ws):
            out.append((w, key, i, len(ws)))
    return out


def _score_at(ph: list[str], st: list[tuple], i: int) -> tuple[float, int, int]:
    """The phrase aligned to the stream from ``i``, allowing one skipped word on either side."""
    k, tot = len(ph), sum(len(w) for w in ph)
    best = (0.0, i, i)
    for mode in ("exact", "skip_text", "skip_ph"):
        for g in range(k + 1 if mode != "exact" else 1):
            j, s, first, last, ok = i, 0.0, None, None, True
            for p in range(k):
                if mode == "skip_ph" and p == g:
                    continue
                if mode == "skip_text" and p == g and g > 0:
                    j += 1
                if j >= len(st):
                    ok = False
                    break
                s += wsim(ph[p], st[j][0]) * len(ph[p])
                first = j if first is None else first
                last = j
                j += 1
            if not ok or first is None:
                continue
            if mode == "skip_ph" and k >= 3 and g < k:
                # A word the lectionary adds («յիսուս» in «Յետ այսորիկ էջ յիսուս») is
                # left out of the measure, at a fixed cost.
                sc = s / (tot - len(ph[g])) - 0.1
            else:
                sc = s / tot - (0.04 if mode != "exact" else 0)
            if sc > best[0]:
                best = (sc, first, last)
    return best


def locate(vmap: dict, chapters, words: list[str], near: tuple[int, int], where: str,
           eps: float = 0.1, amb: float = 0.12) -> dict | None:
    """Where ``words`` sit in ``vmap`` (in ``chapters``), as the verse holding the first word
    (``where="start"``) or the last (``"end"``).

    Candidates within ``eps`` of the best go to the verse nearest ``near``, in its chapter
    first: the lectionary edits its incipits (it supplies the subject «յիսուս» at John
    2:12), so a verse elsewhere may match the edited words a little better. ``printed_ok`` is
    set
    when ``near`` holds the words almost as well (at least max(0.75, best - ``amb``)): then
    the words cannot tell the two apart, and the printed verse stands."""
    st = stream(vmap, chapters)
    if not st or not words:
        return None
    per: dict = {}
    for i in range(len(st)):
        if wsim(words[0], st[i][0]) < 0.5 and (
                len(words) < 2 or i + 1 >= len(st) or wsim(words[1], st[i + 1][0]) < 0.5):
            continue
        sc, a, b = _score_at(words, st, i)
        if sc < 0.6:
            continue
        k = st[a][1] if where == "start" else st[b][1]
        # In one verse, the first place for a start, the last for an end (an explicit's
        # words may recur in its verse).
        if sc > per.get(k, (0,))[0] or (where == "end" and sc == per[k][0]):
            per[k] = (sc, a, b)
    if not per:
        return None
    top = max(x[0] for x in per.values())
    good = [k for k, x in per.items() if x[0] >= top - eps]

    def dist(k):
        return (k[0] != near[0], abs((k[0] - near[0]) * 100 + (k[1] - near[1])))
    best = min(good, key=lambda k: (dist(k), -per[k][0]))
    pv = per.get(tuple(near))

    def pack(k):
        sc, a, b = per[k]
        w = a if where == "start" else b
        return {"verse": k, "score": round(sc, 3), "widx": st[w][2]}
    out = pack(best)
    out["alts"] = sorted(good)
    out["printed_ok"] = bool(pv and pv[0] >= max(0.75, top - amb))
    out["printed"] = pack(tuple(near)) if pv else None
    return out
