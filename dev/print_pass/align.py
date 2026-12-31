"""The alignment register: for every served reading, where its words sit in the 1895 Grabar
Bible, the 1895 range (its base) 3.0.0 serves, and the ranges a consumer fetches it by in
each language's numbering.

    python -m dev.print_pass.align --draft PATH   # a fresh draft for the reviewer
    python -m dev.print_pass.align --check        # exit 1 if the draft differs from the register
    python -m dev.print_pass.align --sheet PATH   # the review sheet (witness text: keep it
                                                  # out of the repository)
    python -m dev.print_pass.align --pluses PATH  # short-plus candidates to read (align_plus;
                                                  # witness text: keep it out too)
    python -m dev.print_pass.align --counts       # the register's counts
    python -m dev.print_pass.align --changes      # what serving the bases changes, 2001-2027
    python -m dev.print_pass.align --verse-counts # rewrite tests/data/*_verse_counts.json

``docs/sources/print-alignment.tsv`` has one row per (printed line, served citation) pair of
``print-citations.tsv``, plus one per served sub-reference printed nowhere. A row's columns:

- ``line``, ``served``: the key. ``served`` is one range of a ``ReadingsRefs`` entry (a
  composite's pieces are rows of their own: ``Song of Solomon 8.14``, ``Song of Solomon
  9.1-6``).
- ``ids``: empty, unless printings of one served citation have different bases; then the
  observance ids that pick out the line's own proper, ``|``-joined, as in ``print-serve.tsv``.
- ``words``: where the print's incipit and explicit sit in the 1895 Grabar Bible (arak29).
  The evidence: the printed number is only a check on it. Empty where the base is not found
  from the words (no printing, a first verse only, the outer bounds of excerpts, a book
  arak29 lacks); the note says why.
- ``grabar``: the 1895 range or ranges 3.0.0 serves as the reading's citation. It is
  ``words``, with the heading verse before the words where the print counts it, and the
  maintainer's rulings beyond the words (``check`` ``decided``; ``words`` keeps what the
  words give).
- ``to``: the citation ``grabar`` serves, in ``ReadingsList``'s form, where it differs from
  ``served``; empty where serving the base changes nothing.
- ``flags``: ``heading`` (the base includes the heading verse before the words),
  ``partial-start`` / ``partial-end`` (the reading starts or ends inside a verse, which is
  served whole), ``partial-inner`` (a piece of a cento starts or ends inside a verse). The
  draft sets the partial flags from where the print's words sit in their verses (and from
  ``print-serve.tsv``'s ``partial``): a start after more than a dropped formula, a
  conjunction or the Song's speaker rubric; an end more than ``END_SLACK`` words before the
  verse's close, an epistle's subscription aside. An incipit that leaves out a temporal
  clause (the opening of Ezekiel 3:16) is not partial: like the formulas, the lectionary
  drops it (maintainer, 2026-12-22). Printings of one entry carry the same flags: every flag
  any of them calls for, the note naming which.
- ``kjv``: the ranges in the KJV's numbering (eBible ``eng-kjv`` with the Apocrypha; the
  NKJV has the same verse numbers): the English text, under ``language=en``. ``ESG`` is
  Greek Esther, ``S3Y`` the Song of the Three Children.
- ``ne``: the ranges in Nor Ejmiatsin's numbering: the Armenian text, under ``language=hy``.
- ``kjv_fit`` / ``ne_fit``: ``exact`` (the ranges hold the reading, verse for verse; a
  reading that starts or ends inside a verse fetches the whole verse), ``partial`` (the
  target lacks content the print reads: words of the 1895 inside the range, read by the
  print, whose content the target has nowhere in it, such as a Septuagint plus the KJV
  lacks or a verse NE omits. It is a test of content, not of syntax: a clause, a phrase or
  a name counts alike. A rewording or an amplification (the 1895 restating what the target
  says) does not, nor do the Song's speaker rubrics, the epistles' subscriptions and section
  titles; maintainer, 2026-12-22) or ``approximate`` (the closest ranges, not verse for
  verse). A cell of several ranges takes one fit for them all, or one per range, joined by
  `` + `` in the ranges' order (``DAN 3:1-23 + S3Y 1:1-68``: ``exact + approximate``;
  ``range_fits``).
- ``check``: ``auto`` (the base is the served citation, and both maps are identity, found
  and checked by the machine), ``confirmed`` (read by a reviewer from the words: every row
  that is not identity, and every row the machine could not settle), ``decided`` (a
  maintainer's ruling: the note names it).
- ``note``: required unless ``auto``: the evidence, and anything missing.

A range is ``USFM c:v-c:v`` (``WIS 6:1-9``, ``MRK 8:27-9:13``, ``HOS 10:12``), each naming its
own book; a cell holds one or more, in reading order, joined by `` + `` (``MAL 4:5-6 + MAL
4:4``: the 1895 reads Malachi 4 in the Septuagint's order). ``grabar SNG 9:1-6`` is a range
in the 1895's numbering for text the target has no verses for (the Song's Armenian addition).

The draft maps ``words`` verse by verse to each target (``align_map``) and keeps a row
``auto`` only when every rule of ``_auto_reasons`` is met. It never touches the register: a
reviewed row (``confirmed`` or ``decided``) of the current register whose key is still
called for is kept as it is, and the draft lists where the machine now reads it otherwise.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from typing import NamedTuple

from armenian_lectionary.alignment import label
from armenian_lectionary.book_names import served_citation

from . import __main__ as cli
from . import serve
from .align_witness import BOOKS

REGISTER = os.path.join(cli.REPO, "docs", "sources", "print-alignment.tsv")
# The see register (#171): a see's calendar may serve a span the print reads nowhere.
SEE_REGISTER = os.path.join(cli.REPO, "docs", "sources", "oratsoyts-serve.tsv")
COLUMNS = ("line", "served", "ids", "words", "grabar", "to", "flags", "kjv", "kjv_fit", "ne",
           "ne_fit", "check", "note")
FITS = ("exact", "partial", "approximate")
CHECKS = ("auto", "confirmed", "decided")
FLAGS = ("heading", "partial-start", "partial-end", "partial-inner")
GRABAR = "grabar"            # a range in the 1895's own numbering (served ``numbering``)
LANGUAGES = ("kjv", "ne")
JOIN = " + "

# --------------------------------------------------------------------------- ranges


class Span(NamedTuple):
    code: str
    c1: int
    v1: int
    c2: int
    v2: int
    grabar: bool = False


_RANGE = re.compile(r"^(?:(?P<grabar>grabar) )?(?P<code>[0-9A-Z]{3}) (?P<c1>\d+):(?P<v1>\d+)"
                    r"(?:-(?:(?P<c2>\d+):)?(?P<v2>\d+))?$")


def parse_range(text: str) -> Span | None:
    """``"MRK 8:27-9:13"`` -> ``Span("MRK", 8, 27, 9, 13)``; ``"grabar SNG 9:1-6"`` ->
    ``Span("SNG", 9, 1, 9, 6, grabar=True)``. None if it is not one."""
    m = _RANGE.match(text)
    if not m:
        return None
    c1, v1 = int(m["c1"]), int(m["v1"])
    return Span(m["code"], c1, v1, int(m["c2"] or c1), int(m["v2"] or v1), bool(m["grabar"]))


def parse_cell(text: str) -> list[Span] | None:
    """A cell's ranges, or None if it is empty or any piece is not a range."""
    pieces = [parse_range(p) for p in text.split(JOIN)] if text else []
    return pieces if pieces and all(pieces) else None


def range_fits(cell: str, n: int) -> list[str]:
    """A fit cell as one fit per range of an ``n``-range cell: a single fit applies to every
    range; a `` + ``-joined list gives each range its own, in order. ValueError if the list
    does not match the ranges or names an unknown fit."""
    fits = cell.split(JOIN)
    if len(fits) == 1:
        fits = fits * n
    if len(fits) != n or not all(f in FITS for f in fits):
        raise ValueError(f"fit cell {cell!r} does not fit {n} range(s)")
    return fits


def cell_fits(r: dict, col: str) -> list[str]:
    """The row's ``col`` fits, one per range of its ``col`` cell."""
    return range_fits(r[f"{col}_fit"], len(parse_cell(r[col]) or ()))


def all_exact(r: dict, col: str) -> bool:
    """The row's ``col`` cell has ranges, and every one fits ``exact``."""
    fits = cell_fits(r, col)
    return bool(fits) and all(f == "exact" for f in fits)


def fmt_range(code: str, c1: int, v1: int, c2: int, v2: int, grabar: bool = False) -> str:
    head = f"{GRABAR} {code}" if grabar else code
    if (c1, v1) == (c2, v2):
        return f"{head} {c1}:{v1}"
    if c1 == c2:
        return f"{head} {c1}:{v1}-{v2}"
    return f"{head} {c1}:{v1}-{c2}:{v2}"


def fmt_cell(spans) -> str:
    return JOIN.join(fmt_range(*s) for s in spans)


# The served (NKJV) head of each USFM code the 1895 has.
HEADS = {v[1]: k for k, v in BOOKS.items()}


def citation(cell: str) -> str:
    """A ``grabar`` cell as the citation ``ReadingsList`` serves: ``"MAL 4:5-6 + MAL 4:4"``
    -> ``"Malachi 4.5-6, Malachi 4.4"``."""
    out = []
    for s in parse_cell(cell) or []:
        head = HEADS[s.code]
        if (s.c1, s.v1) == (s.c2, s.v2):
            out.append(f"{head} {s.c1}.{s.v1}")
        elif s.c1 == s.c2:
            out.append(f"{head} {s.c1}.{s.v1}-{s.v2}")
        else:
            out.append(f"{head} {s.c1}.{s.v1}-{s.c2}.{s.v2}")
    return ", ".join(out)


# --------------------------------------------------------------------------- sub-references

def sub_references(citation: str) -> list[dict]:
    """The ranges of a served citation's ``ReadingsRefs`` entry, each with its register
    label: ``"Daniel 3.1-23, Azariah. 1-68"`` -> ``Daniel 3.1-23`` and ``Azariah 1.1-68``."""
    from armenian_lectionary.engine import _parse_citation_ref
    return [dict(ref, label=label(ref))
            for ref in _parse_citation_ref(served_citation(citation))]


def served_ref(served: str) -> dict:
    """The one range a register ``served`` label names."""
    (ref,) = sub_references(served)
    return ref


def _served_rows() -> list[dict]:
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                if r["served"]]


def see_spans() -> list[str]:
    """The citations a see's calendar serves (``oratsoyts-serve.tsv``'s ``serve``), in
    register order, the print's served citations among them."""
    if not os.path.exists(SEE_REGISTER):
        return []
    with open(SEE_REGISTER, encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        return list(dict.fromkeys(r["serve"] for r in rows
                                  if r["what"] == "reading" and r["serve"]))


def expected_keys(rows: list[dict] | None = None) -> list[tuple[str, str]]:
    """``(line, served sub-reference)`` for every register row ``print-citations.tsv``
    calls for, in its order: each printed line paired with a served citation, and each
    served sub-reference printed nowhere (line ``""``); then each sub-reference only a
    see's calendar serves (``see_spans``), line ``""`` too."""
    keys: dict = {}
    for r in rows if rows is not None else _served_rows():
        for ref in sub_references(r["served"]):
            keys.setdefault((r["line"], ref["label"]), None)
    labels = {lab for _, lab in keys}
    for c in see_spans():
        for ref in sub_references(c):
            if ref["label"] not in labels:
                keys.setdefault(("", ref["label"]), None)
    return list(keys)


# --------------------------------------------------------------------------- the register

def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def render(rows: list[dict]) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n"
                   for r in [dict(zip(COLUMNS, COLUMNS))] + rows)


def write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(render(rows))


def identity_range(served: str) -> Span:
    from .align_witness import usfm
    ref = served_ref(served)
    return Span(usfm(ref["book"]) or "", ref["start_chapter"], ref["start_verse"],
                ref["end_chapter"], ref["end_verse"])


def is_identity(r: dict, col: str) -> bool:
    """The row's ``col`` cell is one range, the served citation's own numbers in its own
    book (and, for a target, fits exactly)."""
    return (parse_cell(r[col]) == [identity_range(r["served"])]
            and (col == "grabar" or all_exact(r, col)))


def to_cell(r: dict) -> str:
    """What the row's ``to`` is: the base's citation, if it is not the served one."""
    c = citation(r["grabar"])
    return "" if not c or c == served_citation(r["served"]) else c


# --------------------------------------------------------------------------- the draft

_FORMULA = re.compile(
    r"^\s*(Այսպէս\s*ասէ\s*տէր(?:\s*աստուած)?[.,]?|Եղբարք[.,]?|Ի ժամանակին յայնմիկ[.,]?|"
    r"՚Ի ժամանակին յայնմիկ[.,]?|Սիրելիք[.,]?|Որդեակ[.,]?)\s*", re.I)
_CUT = re.compile(r"\s(?:Ալէ|Ալլէ|Աւետարան|Մարգարէ|Առաքեալն|Սաղ|Քարոզ|Մեսեդի|փոխ|Հմբ|Տես|Գիրք|"
                  r"Երգ|Գործք|Կաթ|Աղօթք|Ճաշու|Եւ\s+ասի)[\s.,]")
_HEAD = re.compile(r"(ասէ|ասաց|պատասխանի|խօսեցաւ|խաւսեցաւ|տեսիլ|բան տեառն|բանն որ|առակք|"
                   r"կրկնեալ)", re.I)
SCORE_FLOOR = 0.8
# Words of a verse the print may leave out without the reading starting inside the verse: the
# address and speech formulas the lectionary supplies or drops (normalized, as ``hnorm``), and
# a temporal clause before the main clause (the opening of Ezekiel 3:16; maintainer,
# 2026-12-22).
_DROPPED_START = re.compile(
    r"^(?:այսպէս ասէ տէր(?: աստուած)?|եղբարք|սիրելիք|որդեակք?)(?: իմ)?(?: |$)")
_TEMPORAL = re.compile(r"^(?:եւ )?եղեւ (?:յետ|իբրեւ|ի|յ\S+|զկնի|մինչդեռ|ընդ)(?: |$)")
TEMPORAL_MAX = 8
# The Song's speaker rubrics, which the 1895 prints inside its verses: a verse's first
# sentence that names a speaker (the bride, the bridegroom, the daughters, the maidens).
_SONG_RUBRIC = re.compile(
    r"^([^.:]*(?:Հարսն|հարսն|Փեսայ|փեսայ|Դստերք|դստերք|Օրիորդ|օրիորդ)[^.:]*)[.:]")
RUBRIC_MAX = 10
# More words than this left after the print's last word: the reading ends inside the verse.
END_SLACK = 2


def song_rubric(book: str, text: str) -> list[str]:
    """The Song verse's opening speaker rubric, as normalized words; ``[]`` if none."""
    from .align_witness import hnorm
    m = _SONG_RUBRIC.match(text) if book == "Song of Solomon" else None
    words = hnorm(m.group(1)) if m else []
    return words if len(words) <= RUBRIC_MAX else []


def partial_start(skip: list[str], rubric: list[str] | None = None) -> str:
    """``"partial"`` if the print starts after ``skip``, the verse's first words, and they are
    more than a dropped formula, the Song's ``rubric``, a conjunction or a temporal clause;
    ``"temporal"`` for a temporal clause (not partial); else ``""``."""
    if rubric and skip[:len(rubric)] == rubric:
        skip = skip[len(rubric):]
    rest = _DROPPED_START.sub("", " ".join(w for w in skip if len(w) > 1)).split()
    if len(rest) <= 1:
        return ""
    if len(rest) <= TEMPORAL_MAX and _TEMPORAL.match(" ".join(rest)):
        return "temporal"
    return "partial"


def partial_end(left: list[str], last_verse: bool) -> bool:
    """Whether the print ends before ``left``, the verse's last words: more than
    ``END_SLACK`` of them, and not an epistle's subscription (the note in its last verse of
    where the letter was written)."""
    rest = [w for w in left if len(w) > 1]
    if last_verse and "գրեցաւ" in rest:
        return False
    return len(rest) > END_SLACK


def phrases(incipit: str, explicit: str) -> tuple[list[str], list[str]]:
    """The incipit's first five words with a liturgical formula stripped, and the
    explicit's last five, normalized."""
    from .align_witness import hnorm
    inc = _FORMULA.sub("", re.sub(r"\(.*?\)|\[.*?\]", " ", incipit))
    exp = _CUT.split(" " + re.sub(r"\(.*?\)|\[.*?\]", " ", explicit))[0]
    exp = re.split(r"\s[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋ]{1,3}\.\s", " " + exp + " ")[0]
    return hnorm(inc)[:5], hnorm(exp)[-5:]


def _locate(vm: dict, chapters: set, words: list[str], near: tuple, where: str,
            head: list[str] | None = None) -> dict | None:
    from .align_witness import locate
    tries = [(words, 0)]
    if where == "start":
        tries += ([(words[1:4], 1)] if len(words) >= 3 else []) + (
            [(words[:3], 0)] if len(words) > 3 else [])
    elif head and head != words:
        tries.append((head, None))
    best = None
    for w, lead in tries:
        found = locate(vm, chapters, w, near, where) if w else None
        if found and (best is None or found["score"] > best["score"] + 0.05):
            best = found | {"lead": lead}
        if best and best["score"] >= SCORE_FLOOR:
            break
    return best


def _is_heading(vm: dict, verse: tuple[int, int]) -> bool:
    v = vm.get(verse)
    return bool(v) and (verse[1] == 1 or (len(v.words) <= 16 and bool(_HEAD.search(v.text))))


def _printed_by_line() -> dict:
    from . import citations, text
    return {pc.lines: pc for pc in citations.extract(text.load())}


def _map(book: str, s_v, s_w, e_v, e_w) -> dict:
    """``{lang: (cell, reasons)}``: the 1895 range mapped to each target. A range in a
    chapter the target lacks (the Song's chapter 9) keeps the 1895's numbers."""
    from . import align_map as am
    from . import align_witness as wit
    code, A = wit.usfm(book), wit.arak(book)
    if e_w is None:
        e_w = max(0, len(A[e_v].words) - 1) if e_v in A else 0
    out = {}
    for lang, target in (("kjv", am.KJV), ("ne", am.NE)):
        bounds = wit.verse_counts(wit.kjv(book) if lang == "kjv" else wit.ne(book))
        if s_v[0] == e_v[0] and s_v[0] not in bounds and s_v in A and e_v in A:
            out[lang] = (fmt_range(code, *s_v, *e_v, grabar=True), [])
            continue
        why = []
        a = am.map_pos(book, target, s_v, s_w, "start")[0] if s_v in A else None
        b = am.map_pos(book, target, e_v, e_w, "end")[0] if e_v in A else None
        if a is None or b is None:
            out[lang] = ("", [f"no {lang} map"])
            continue
        if b < a:
            why.append(f"{lang} range not forward")
        if any(c not in bounds or v > bounds[c] for c, v in (a, b)):
            why.append(f"{lang} range out of bounds")
        for where, v, t in (("start", s_v, a), ("end", e_v, b)):
            if not am.local_check(book, target, v, t):
                why.append(f"{lang} {where} unconfirmed by its neighbours")
        out[lang] = (fmt_range(code, *a, *b), why)
    return out


def machine(ref: dict, pc, partial: str) -> dict:
    """The machine's reading of one printing of one served sub-reference: the row's
    ``words``, ``grabar``, ``flags``, ``kjv``, ``ne`` and fits, and ``why`` it is not
    ``auto``."""
    from . import align_witness as wit
    from .align_witness import hnorm, wsim
    book = ref["book"]
    served = ((ref["start_chapter"], ref["start_verse"]), (ref["end_chapter"], ref["end_verse"]))
    code, A = wit.usfm(book), wit.arak(book)
    out = {"why": [], "words": "", "grabar": "", "flags": [], "kjv": "", "ne": "",
           "fit": "exact", "skip": [], "left": []}
    if not code or not A:
        out["why"].append("no witness book")
        return out
    s_v, s_w, e_v, e_w = served[0], 0, served[1], None
    if pc is None or not pc.incipit or not pc.explicit:
        out["why"].append("no printing with incipit and explicit: mapped by its numbers")
    else:
        iw, ew = phrases(pc.incipit, pc.explicit)
        r = pc.range
        chs_s = {r.ch - 1, r.ch, r.ch + 1, served[0][0] - 1, served[0][0], served[0][0] + 1}
        chs_e = {r.ch2 - 1, r.ch2, r.ch2 + 1, served[1][0] - 1, served[1][0], served[1][0] + 1}
        s = _locate(A, chs_s, iw, served[0], "start") if iw else None
        e = _locate(A, chs_e, ew, served[1], "end", head=hnorm(pc.explicit)[:3])
        if not iw:
            out["why"].append("start: the print gives a formula only, the number stands")
        elif not s:
            out["why"].append("start words not found")
        if not e:
            out["why"].append("end words not found")
        if (s and s["score"] < SCORE_FLOOR) or (e and e["score"] < SCORE_FLOOR):
            out["why"].append("weak match")
        if s:
            use = s["printed"] if s["printed_ok"] else s
            s_v, s_w = tuple(use["verse"]), use["widx"]
            if s["lead"] and s_w and wsim(iw[0], A[s_v].words[s_w - 1]) >= 0.5:
                s_w -= 1
            out["skip"] = A[s_v].words[:s_w]
        if e:
            use = e["printed"] if e["printed_ok"] else e
            e_v, e_w = tuple(use["verse"]), use["widx"]
            if e["lead"] is not None:
                out["left"] = A[e_v].words[e_w + 1:]
        out["words"] = fmt_range(code, *s_v, *e_v)
    # The number check. A heading verse the print counts as the first is included in the
    # base (maintainer, 2026-12-21).
    if s_v != served[0]:
        if (s_v[0] == served[0][0] and s_v[1] == served[0][1] + 1
                and _is_heading(A, served[0])):
            out["flags"].append("heading")
            s_v, s_w = served[0], 0
        else:
            out["why"].append(f"start words at {s_v[0]}:{s_v[1]}")
    if e_v != served[1]:
        out["why"].append(f"end words at {e_v[0]}:{e_v[1]}")
    out["grabar"] = fmt_range(code, *s_v, *e_v)
    # Partial verses: from where the words sit in their verses, and from print-serve.
    start = "" if "heading" in out["flags"] else partial_start(
        out["skip"], song_rubric(book, A[s_v].text) if s_v in A else None)
    out["temporal"] = start == "temporal"
    if start == "partial" or partial.startswith("start"):
        out["flags"].append("partial-start")
    if partial_end(out["left"], e_v == max(A)) or partial.startswith("end"):
        out["flags"].append("partial-end")
    for lang, (c, why) in _map(book, s_v, s_w, e_v, e_w).items():
        out[lang] = c
        out["why"] += why
    return out


def _blank(key) -> dict:
    return {c: "" for c in COLUMNS} | {"line": key[0], "served": key[1]}


def _auto_reasons(row: dict, m: dict, rule: str, partial: str) -> list[str]:
    """Why a machine row is not ``auto``: none means it is."""
    why = list(m["why"])
    if not is_identity(row, "grabar"):
        why.append("the base is not the served citation")
    if not all(is_identity(row, lang) for lang in LANGUAGES):
        why.append("not identity")
    if rule in ("excerpt", "no-end", "hold", "decided", "piece"):
        why.append(f"print-serve rule {rule}")
    if partial:
        why.append("partial: " + partial)
    elif any(f.startswith("partial") for f in m["flags"]):
        why.append("the words start or end inside a verse")
    return why


def draft(keep: list[dict] | None = None) -> tuple[list[dict], list[str]]:
    """(the draft rows in ``expected_keys`` order, messages for the reviewer)."""
    served_rows = _served_rows()
    printed = _printed_by_line()
    reg = {r["line"]: r for r in serve.read()}
    refs = {(r["line"], x["label"]): x for r in served_rows for x in sub_references(r["served"])}
    for c in see_spans():
        for x in sub_references(c):
            refs.setdefault(("", x["label"]), x)
    rows = []
    for key in expected_keys(served_rows):
        line, _served = key
        row = _blank(key)
        partial = reg[line]["partial"] if line in reg else ""
        m = machine(refs[key], printed.get(line) if line else None, partial)
        row.update(words=m["words"], grabar=m["grabar"], flags=",".join(m["flags"]),
                   kjv=m["kjv"], ne=m["ne"], kjv_fit=m["fit"] if m["kjv"] else "",
                   ne_fit=m["fit"] if m["ne"] else "")
        row["to"] = to_cell(row)
        why = _auto_reasons(row, m, reg[line]["rule"] if line in reg else "", partial)
        row["check"] = "" if why else "auto"
        row["note"] = "; ".join(why)
        rows.append(row)
    # Every printing of one served sub-reference must give the same ranges.
    groups = defaultdict(list)
    for r in rows:
        groups[r["served"]].append(r)
    for rs in groups.values():
        if len({(r["grabar"], r["kjv"], r["ne"]) for r in rs}) > 1:
            for r in rs:
                if r["check"] in ("auto", ""):
                    r["check"] = ""
                    r["note"] = "; ".join(x for x in (r["note"], "printings disagree") if x)
    return _keep_reviewed(rows, keep or [], served_rows)


def _keep_reviewed(rows, keep, served_rows):
    """The draft with the register's reviewed rows put back in place of the machine's."""
    msgs = []
    called = set(expected_keys(served_rows))
    reviewed = defaultdict(list)
    for r in keep:
        if r["check"] in ("confirmed", "decided"):
            reviewed[(r["line"], r["served"])].append(r)
    out = []
    for r in rows:
        key = (r["line"], r["served"])
        olds = reviewed.pop(key, None)
        if not olds:
            out.append(r)
            continue
        out.extend(olds)
        if len(olds) == 1 and any(olds[0][c] != r[c] for c in ("grabar", "kjv", "ne")):
            msgs.append(f"kept {key}: the machine reads {r['grabar']} / {r['kjv']} / {r['ne']}")
    for key in reviewed:
        if key not in called:
            msgs.append(f"dropped {key}: no longer called for")
    return out, msgs


def entries(rows: list[dict]) -> dict:
    """``{(served, ids): row}``, one per projection entry (its first row)."""
    out: dict = {}
    for r in rows:
        out.setdefault((r["served"], r["ids"]), r)
    return out


def entry_for(ents: dict, served: str, day_ids) -> dict | None:
    """The register entry a day serving ``served`` with observance ids ``day_ids`` reads:
    the one whose ``ids`` the day has, else the one with none."""
    day_ids = set(day_ids)
    for (s, ids), r in ents.items():
        if s == served and ids and set(ids.split("|")) & day_ids:
            return r
    return ents.get((served, ""))


# --------------------------------------------------------------------------- verse counts

VERSE_COUNTS = {col: os.path.join(cli.REPO, "tests", "data", f"{col}_verse_counts.json")
                for col in ("grabar", "kjv", "ne")}


def verse_counts(rows: list[dict]) -> dict[str, str]:
    """``{column: file text}``: each witness's last verse per chapter, for the books the
    register's ``grabar``, ``kjv`` and ``ne`` ranges name (the tests' bounds, kept so CI
    needs no witness text). Needs the witnesses."""
    from . import align_witness as wit
    load = {"grabar": lambda c: wit.arak(HEADS[c]), "kjv": wit.kjv_book,
            "ne": lambda c: wit.ne(HEADS[c])}
    out = {}
    for col, get in load.items():
        codes = sorted({s.code for r in rows for s in parse_cell(r[col]) or []
                        if not s.grabar})
        lines = []
        for code in codes:
            vc = wit.verse_counts(get(code))
            body = ", ".join(f'"{c}": {v}' for c, v in sorted(vc.items()))
            lines.append(f'"{code}": {{{body}}}')
        out[col] = "{\n" + ",\n".join(lines) + "\n}\n"
    return out


def read_verse_counts(col: str) -> dict[str, dict[int, int]]:
    import json
    with open(VERSE_COUNTS[col], encoding="utf-8") as f:
        return {code: {int(c): v for c, v in vc.items()} for code, vc in json.load(f).items()}


def counts(rows: list[dict]) -> dict:
    """Projection entries by check, base and flag, and per language by identity, fit (per
    range) and numbering."""
    ent = entries(rows).values()
    out = {"rows": len(rows), "entries": len(ent), "check": dict(Counter(r["check"] for r in ent)),
           "base changes": sum(1 for r in ent if r["to"]),
           "base lists": sum(1 for r in ent if JOIN in r["grabar"]),
           "flags": dict(Counter(f for r in ent for f in r["flags"].split(",") if f))}
    for lang in LANGUAGES:
        ident = sum(1 for r in ent if is_identity(r, lang))
        out[lang] = {"identity": ident, "non-identity": len(ent) - ident,
                     "fit": dict(Counter(f for r in ent for f in cell_fits(r, lang))),
                     "lists": sum(1 for r in ent if JOIN in r[lang]),
                     "grabar": sum(1 for r in ent if any(s.grabar for s in parse_cell(r[lang]) or []))}
    return out


# --------------------------------------------------------------------------- what changes

def _one_year_changes(args) -> list[tuple]:
    year, rows = args
    from armenian_lectionary.engine import _proper_ids, compute_armenian_lectionary
    ents = entries(rows)
    out = []
    d = datetime.date(year, 1, 1)
    while d.year == year:
        r = compute_armenian_lectionary(d)
        # The ids the engine keys the alignment on (engine._proper_ids).
        ids = _proper_ids(d, r["ObservanceIds"])
        for c in (x["printed"] for x in r["ReadingsRefs"]):
            for ref in sub_references(c):
                e = entry_for(ents, ref["label"], ids)
                if e is None:
                    out.append((d.isoformat(), ref["label"], None))
                elif e["to"]:
                    out.append((d.isoformat(), ref["label"], e["to"]))
        d += datetime.timedelta(days=1)
    return out


def served_changes(rows: list[dict], first: int = 2001, last: int = 2027) -> list[tuple]:
    """``[(date, served sub-reference, base citation)]``: every sub-reference served in
    ``first``-``last`` whose base differs (base None: no register entry)."""
    with ProcessPoolExecutor() as pool:
        return [x for res in pool.map(_one_year_changes,
                                      [(y, rows) for y in range(first, last + 1)])
                for x in res]


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--draft", metavar="PATH", help="write a draft register to PATH")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if a fresh draft is not the register")
    ap.add_argument("--sheet", metavar="PATH", help="write the review sheet to PATH")
    ap.add_argument("--pluses", metavar="PATH",
                    help="write the short-plus candidates (align_plus) to PATH")
    ap.add_argument("--counts", action="store_true", help="print the register's counts")
    ap.add_argument("--changes", action="store_true",
                    help="list the served sub-references whose base differs, 2001-2027")
    ap.add_argument("--verse-counts", action="store_true",
                    help="rewrite the witnesses' verse counts the tests read")
    args = ap.parse_args(argv)
    if args.draft or args.sheet or args.pluses or args.check or args.verse_counts:
        from . import align_witness as wit
        if wit.missing():
            print("witness texts missing: " + ", ".join(wit.missing()), file=sys.stderr)
            return 2
    status = 0
    if args.draft or args.check:
        rows, msgs = draft(read() if os.path.exists(REGISTER) else None)
        for m in msgs:
            print(m)
        if args.draft:
            write(rows, args.draft)
            print(f"wrote {len(rows)} rows to {args.draft}")
            print(counts(rows))
        if args.check:
            with open(REGISTER, encoding="utf-8") as f:
                same = f.read() == render(rows)
            print("register is current" if same else f"{REGISTER} differs from the draft")
            status = 0 if same else 1
    if args.sheet:
        from . import align_sheet
        print(f"wrote {align_sheet.write_sheet(read(), args.sheet)} entries to {args.sheet}")
    if args.pluses:
        from . import align_plus
        print(f"wrote {align_plus.write_sheet(read(), args.pluses)} candidates to "
              f"{args.pluses}")
    if args.verse_counts:
        for col, text in verse_counts(read()).items():
            with open(VERSE_COUNTS[col], "w", encoding="utf-8") as f:
                f.write(text)
            print(f"wrote {VERSE_COUNTS[col]}")
    if args.counts:
        print(counts(read()))
    if args.changes:
        ch = served_changes(read())
        by = defaultdict(set)
        for d, served, to in ch:
            by[(served, to)].add(d)
        for (served, to), ds in sorted(by.items(), key=lambda x: (x[0][0], str(x[0][1]))):
            print(f"{len(ds):4d}  {served}  ->  {to}")
        print(f"{len(by)} (served, base) pairs; {len({d for d, _, _ in ch})} distinct days")
    return status


if __name__ == "__main__":
    sys.exit(main())
