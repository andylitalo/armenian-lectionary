"""The see register: what each held Օրացոյց lists where it changes the day (#171).

    python dev/oratsoyts_serve.py                       # see_overrides.json from the register
    python dev/oratsoyts_serve.py --check               # exit 1 if the JSON is not current
    python dev/oratsoyts_serve.py --draft DIR [--tonatsank T20]   # redraft the register
    python dev/oratsoyts_serve.py --check-draft DIR [--tonatsank T20]  # exit 1 if it differs
    python dev/oratsoyts_serve.py --counts              # the counts of the design's tables

``DIR`` is the maintainer's folder of one see's editions, named for its publisher as
``dev/oratsoyts_cross_edition.py`` reads them (``Էջմիածին``): ``<year>.pdf`` for each
edition, and beside it either ``<year>.pages.txt`` (the text ``dev/oratsoyts_pdf.py
--pages`` writes) or nothing, in which case the PDF is read (PyMuPDF). The PDFs and their
text are the publishers' and are never committed; the register holds facts only (design
section 7, decision 15): citations as the checker reads them, classes, fast marks,
resolved ids, PDF pages and each PDF's SHA-256.

A see may hold a **supplement** to one edition (``SUPPLEMENTS``): the Etchmiadzin 2020
Տօնացանկ, code ``T20``, which lists every day's readings and fills the days the 2020
Օրացոյց prints none on (``docs/verification/tonatsank-etchmiadzin-2020.md`` section 6).
``--tonatsank`` (else ``$TONATSANK_SOURCE``) is its PDF, or the text ``dev/tonatsank.py
--extract`` writes; it is read with ``dev/tonatsank.py``, its classes from
``tonatsank-classes.tsv`` and then ``oratsoyts-classes.tsv``. Its rows are written for the
days it serves (``fills``), as an edition's are, with no fast rows: the edition, which
prints every day's heading, keeps the fast marks.

``docs/sources/oratsoyts-serve.tsv`` is the register, one row per fact, columns ``edition
date page what cited serve default class note``. ``edition`` is the register code
(``E27``, ``T20``). ``what``:

- ``edition``: the edition (``cited`` its PDF's SHA-256); one per edition held;
- ``printed``: the dates (MM-DD) on which the edition prints Liturgy readings, in
  ``cited``; a day it prints none on is ``silent``, and a printed day with no ``reading``
  rows lists the default's Midday (``agrees``);
- ``pages``: the PDF page each run of dates is printed on, ``MM-DD:page`` in ``cited``,
  the first date of each page;
- ``reading``: one row per citation of the Liturgy list, in the calendar's order, on every
  printed day whose list is not the default's Midday (or holds a misprint or one of the
  publisher's spans). ``cited`` is the citation as the checker reads it; ``serve`` what is
  served for it (the print's citation, NKJV heads), empty where it stands for nothing that
  can be served; ``default`` the default's citation it is or replaces (a span the
  publisher reads otherwise), empty for a reading the default does not serve; on a
  misprint with no ``serve``, the default's reading of the same book it stands for, where
  just one does (the reading its correction goes on). ``class`` is the class record's
  (``oratsoyts-classes.tsv``), empty for an exact match; ``note`` is its note;
- ``rubric``: an uncited rubric printed beside the citations (its text is not kept): the
  day then drops nothing (decision 11);
- ``fast``: the edition prints no fast where the default marks one; ``default`` the ids
  the see leaves unmarked. (A fast the see marks where the default has no fast
  observance is deferred, design section 3, and written with an empty ``default``.)

The drop rule (decision 3) is the engine's: a default Midday reading the calendar's list
leaves out is dropped on a clear day. A day whose list holds a misprint the class record
gives no meant reading for is served as the default (design section 3, "misprint day,
default served").
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import io
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dev"))

import oratsoyts_cross_edition as cross  # noqa: E402
import verify_oratsoyts as v  # noqa: E402
from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary import sees  # noqa: E402

REGISTER = ROOT / "docs" / "sources" / "oratsoyts-serve.tsv"
JSON = ROOT / "armenian_lectionary" / "data" / "see_overrides.json"
COLUMNS = ("edition", "date", "page", "what", "cited", "serve", "default", "class", "note")

# Publisher folder -> (see, register letter, the edition id's and errata's name).
SEES = {"Էջմիածին": ("etchmiadzin", "E")}

# Another list of a see's for one year, beside its Օրացոյց (register code -> facts). ``of``
# is the edition it supplements; ``name`` the edition id's suffix; ``book`` what the Note
# calls it; ``errata`` where its slips are written up; ``fills`` the days it serves:
# ``silent``, those the edition prints no readings on (the Օրացոյց keeps its own days,
# tonatsank-etchmiadzin-2020.md question 2), or ``all``, every day it lists (the drafter
# then also needs its rites cut, which it refuses to guess: see ``draft_supplement``);
# ``projects`` whether it serves the years projected from the edition (question 6); ``skip``
# the MM-DD it does not serve (there the edition, silent, gives the default).
SUPPLEMENTS = {
    "T20": {"see": "etchmiadzin", "of": "E20", "name": "tonatsank", "book": "Տօնացանկ",
            "errata": "docs/verification/tonatsank-etchmiadzin-2020.md#44-misprints",
            "fills": "silent", "projects": True, "skip": ()},
}
LETTERS = {letter: see for see, letter in SEES.values()}
LETTERS.update({code[0]: sup["see"] for code, sup in SUPPLEMENTS.items()})


def edition_id(see: str, year: int, code: str = "") -> str:
    """``etchmiadzin-2027``; a supplement's ``etchmiadzin-2020-tonatsank``."""
    sup = SUPPLEMENTS.get(code)
    return f"{see}-{year}-{sup['name']}" if sup else f"{see}-{year}"


# ------------------------------------------------------------------ the fast detector

def _spaced(word: str) -> str:
    """``word`` as the extracted text may letter-space or hyphenate it («Պա հոց», «պա - հոց»)."""
    return r"\s*-?\s*".join(word)


# Where a day's heading ends: its first rubric (the fast mark is not one here).
_HEAD_END = re.compile(r"\b(?:Օրհ|Հետ|Զկնի|Ի գիշերին|Հրց|Ժմտ|Ճշ|Մնկ|Ընթ|Առաւօտու)\b")
_FAST = re.compile(_spaced("Պահք") + "|[Պպ]" + _spaced("ահոց"))
_BAREKENDAN = re.compile(_spaced("Բարեկենդան"))


def fast_mark(text: str) -> bool:
    """Whether a day's text marks it a fast (design section 3): «Պահք», or a fast named in
    a component of its heading («… պահոց»), not a Barekendan («Բարեկենդան … պահոց»)."""
    m = _HEAD_END.search(text)
    head = text[:m.start()] if m else text[:200]
    return any(_FAST.search(c) and not _BAREKENDAN.search(c) for c in re.split(r"[:։]", head))


# ------------------------------------------------------------------ the draft

def _default_fasts(e: dict) -> list:
    return [o["id"] for o in e["Observances"] if o["is_fast"]]


def _midday(e: dict) -> list:
    """The default's Midday readings, as the print cites them."""
    return [e["ReadingsRefs"][it["index"]]["printed"] for g in e["Services"]
            if g["id"] == "midday" for it in g["items"] if it["type"] == "reading"]


# ------------------------------------------------------------------ the Liturgy's block

def _letters(word: str) -> str:
    """``word`` as the extracted text may space or hyphenate it («Յե րե կո յին»)."""
    return r"[\s-]*".join(word)


# A labelled group the calendar heads with a rite's order («Կարգ Ոտնլուայի - Ճշ. ընթ.»),
# Great Thursday and Great Friday in the labelled editions (2019-2020, 2022-2027). The word
# is matched in Unicode and as its ArmSCII-8 look-alikes («Î³ñ·»), in case a heading's
# font is not converted (dev/oratsoyts_pdf.py converts per span).
_RITE_HEAD = re.compile(r"(?:[Կկ]" + _letters("արգ") + r"|[ÎÏ]" + _letters("³ñ·")
                        + r")[^:։]*-\s*$")
# The evening office's cue, and the cues of a Liturgy that may follow it on the same day
# (the lamplighting Liturgy of January 5 and Holy Saturday: «Ժմտ.», «Ճշ. շրկ.»).
_EVENING = re.compile(_letters("Յերեկոյին"))
_LITURGY_CUE = re.compile(r"Ճշ\.\s*(?:շրկ|ընթ)|Ժմտ\.|Սրբ\.")
# The offices that are rites: their own readings are never the Liturgy's.
# The Midday («Ի Ճաշու», «Ի Ճաշուն»), and its Book («Գիրք») named with no citation.
_MIDDAY = re.compile(r"Ի\s*Ճա[\s-]*շ")
_BOOK = re.compile(_letters("Գիրք"))
RITES = frozenset({"absolution_of_penitents", "washing_of_feet", "crucifixion", "burial",
                   "elevation_of_the_cross", "blessing_of_water", "blessing_of_grapes"})


def blocks(day: dict) -> list[tuple[str, list[dict]]]:
    """The day's citations as the parser reads them, in blocks ``(kind, parts)``: ``rite``
    (a group the calendar heads «Կարգ … -»), ``evening`` (citations printed after the
    evening's «Յերեկոյին» with no Liturgy cue between, in an edition that does not label
    the Liturgy's group) or ``liturgy``. The parts are ``parse_citations``' (rubric parts
    included); together they are the day's ``readings`` and ``rubrics``."""
    text = day["text"]
    labelled = list(v._READ.finditer(text))
    found = []
    if labelled and v._liturgy_groups(text):
        for m in labelled:
            group = v._liturgy_groups(text[m.start():])
            if not group:
                continue
            kind = "rite" if _RITE_HEAD.search(text[:m.start()]) else "liturgy"
            found.append((kind, v.parse_citations(group[0])))
    else:
        runs = list(v._GROUP.finditer(text)) or list(v._INLINE.finditer(text))
        prev = 0
        for m in runs:
            before = text[prev:m.start()]
            ev = [x.end() for x in _EVENING.finditer(before)]
            cue = [x.end() for x in _LITURGY_CUE.finditer(before)]
            kind = "evening" if ev and (not cue or cue[-1] < ev[-1]) else "liturgy"
            found.append((kind, v.parse_citations(m.group(1) if m.re is v._GROUP else m.group())))
            prev = m.end()
    parts = [x for _, ps in found for x in ps]
    readings = [x["raw"] for x in parts if not x.get("rubric")]
    if readings != [x["raw"] for x in day["readings"] or []]:
        return [("liturgy", list(day["readings"] or []) + [{"raw": r, "rubric": True}
                                                            for r in day["rubrics"]])]
    return found


def names_the_book(day: dict) -> bool:
    """Whether the calendar names the Midday's Book («Ի Ճաշուն … Գիրք, Աւետարան») before
    the citations it gives, without citing it: Great Thursday, whose Liturgy group cites only
    the Epistle and Gospel after the office's Book. Read as a rubric beside the citations
    (decision 11): nothing is dropped."""
    text = day["text"]
    m = _MIDDAY.search(text)
    first = next(iter(list(v._READ.finditer(text)) or list(v._GROUP.finditer(text))
                      or list(v._INLINE.finditer(text))), None)
    return bool(m and first and m.start() < first.start()
                and _BOOK.search(text[m.start():first.start()]))


def _where(e: dict) -> dict:
    """``{printed citation: [service ids]}``, the default's services that read it."""
    out: dict = {}
    for g in e["Services"]:
        for it in g["items"]:
            if it["type"] == "reading":
                out.setdefault(e["ReadingsRefs"][it["index"]]["printed"], []).append(g["id"])
    return out


def resolve(day: dict, e: dict, code: str, classes: list) -> tuple:
    """The calendar's Liturgy list on one day as register items ``(cited, serve, default,
    class, note)``, and whether a rubric is printed beside it. Only the Liturgy's block is
    read (``blocks``): a rite's group and the evening office's citations are not, nor a
    citation that is or replaces a reading the default reads only in a rite (an edition
    that does not label the Liturgy prints a rite's readings after it, Great Thursday's
    washing of feet in 2015, and lists the Liturgy with the absolution's)."""
    where = _where(e)

    def only(ps):
        return dict(day, readings=[x for x in ps if not x.get("rubric")],
                    rubrics=[x["raw"] for x in ps if x.get("rubric")])

    def is_liturgy(kind, ps):
        # A run after «Յերեկոյին» is the evening's, unless what it reads is the default's
        # Midday: the evening cue there is a hymn's («Լոյս զուարթ», 2015-04-25, 2016-05-01).
        if kind != "evening":
            return kind == "liturgy"
        defaults = [i[2] for i in _resolve(only(ps), e, code, classes)[0] if i[2]]
        return bool(defaults) and all("midday" in where.get(d, ()) for d in defaults)

    liturgy = [x for kind, ps in blocks(day) if is_liturgy(kind, ps) for x in ps]
    day = only(liturgy)
    items, rubric = resolve_list(day, e, code, classes)
    return items, rubric or names_the_book(day)


def resolve_list(day: dict, e: dict, code: str, classes: list) -> tuple:
    """A Liturgy list already cut (``day``'s ``readings`` and ``rubrics``) as register
    items, without a citation that is or replaces a reading the default reads only in a
    rite, and whether a rubric is printed beside it."""
    where = _where(e)
    items, rubric = _resolve(day, e, code, classes)
    keep = [i for i in items
            if not (i[2] and where.get(i[2]) and set(where[i[2]]) <= RITES)]
    return keep, rubric


PRINT_CITATIONS = ROOT / "docs" / "sources" / "print-citations.tsv"
PRINT_SERVE = ROOT / "docs" / "sources" / "print-serve.tsv"
_EXCERPT_LINES: dict = {}


def excerpt_lines() -> dict:
    """``{printed line: its citations}`` for the lines the engine serves as excerpts: every
    row of the line in ``print-serve.tsv`` has the rule ``excerpt`` (the outer bounds of a
    set of excerpts, served one entry each), and its citations are ``print-citations.tsv``'s
    for the line."""
    if not _EXCERPT_LINES:
        rules: dict = {}
        with open(PRINT_SERVE, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                rules.setdefault(r["line"], set()).add(r["rule"])
        with open(PRINT_CITATIONS, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if r["line"] and rules.get(r["line"]) == {"excerpt"}:
                    _EXCERPT_LINES.setdefault(r["line"], set()).add(r["citation"])
    return _EXCERPT_LINES


def excerpts(e: dict, k: tuple) -> list:
    """The readings a calendar citation stands for when it is the print's outer bounds of
    a set of excerpts: where a printed line the engine serves as excerpts
    (``excerpt_lines``: ``print-serve.tsv``'s rule ``excerpt``; the Holy Forefathers'
    Genesis «Դ. 1 … Ծ. 26», p518.008-009, and 1 Samuel «ԺԵ. 34 … ԺԶ. 13», p518.016-017,
    under IR-21) cites ``k``, and the day reads two or more readings on it, the citations
    read on that line, in the day's order. A calendar that cites the print's bounds cites
    all of them. Else ``[]``: a line read as several readings for another reason does not
    make its citation stand for them."""
    lines = excerpt_lines()
    line_of = {}
    for g in e["Services"]:
        for it in g["items"]:
            if it["type"] == "reading" and it.get("lines"):
                line_of.setdefault(it["index"], it["lines"][0])
    on = []
    for n, ref in enumerate(e["ReadingsRefs"]):
        cites = lines.get(line_of.get(n, ""), ())
        if any(k in cross.keys_of(c) for c in cites) and ref["printed"] not in on:
            on.append(ref["printed"])
    return on if len(on) > 1 else []


def _resolve(day: dict, e: dict, code: str, classes: list) -> tuple:
    refs = e["ReadingsRefs"]
    ranges = [[(x["book"], x["start_chapter"], x["start_verse"], x["end_chapter"],
                x["end_verse"]) for x in ref["ranges"]] for ref in refs]
    printed_keys = [(k, ref["printed"]) for ref in refs for k in cross.keys_of(ref["printed"])]
    ed_day = f"{code}:{day['date']:%m-%d}"
    out = []
    for r in day["readings"]:
        if "book" not in r or r["book"].startswith("?"):      # unparsed, or a garbled book
            item = {"cal": r["raw"] if "book" not in r else cross.fmt(v.key(r)), "engine": None}
            row = cross.classify(item, ed_day, classes)
            if row is None:
                raise ValueError(f"{ed_day}: {item['cal']!r} has no class")
            out.append([item["cal"], "", "", row["class"], row["note"]])
            continue
        k = v.key(r)
        cal = cross.fmt(k)
        hit = next((i for i, rs in enumerate(ranges) if k in rs), None)
        if hit is not None:
            out.append([cal, refs[hit]["printed"], refs[hit]["printed"], "", ""])
            continue
        same = [p for kk, p in printed_keys if kk == k]
        if same:
            out.append([cal, same[0], same[0], "numbering", "the print's number; the engine "
                        "serves its 1895 base"])
            continue
        near = [p for kk, p in printed_keys if v._overlaps(k, kk)]
        item = {"cal": cal, "engine": near[0] if near else None}
        row = cross.classify(item, ed_day, classes)
        if row is None:
            raise ValueError(f"{ed_day}: {cal!r} (engine {item['engine']!r}) has no class")
        c, eng = row["class"], item["engine"]
        if c in ("numbering", "rubric"):
            # The same words as a reading the day serves; with no counterpart, a piece of
            # one already listed (the Song of Songs' addition after 8:14). The print's
            # outer bounds of a set of excerpts stand for every excerpt (``excerpts``).
            for p in (excerpts(e, k) if c == "numbering" else []) or [eng or ""]:
                out.append([cal, p, p, c, row["note"]])
        elif c in sees.MISPRINT_CLASSES:
            out.append([cal, eng or "", eng or "", c, row["note"]])
        else:                                  # practice, question: the see's reading
            out.append([cal, cal, eng or "", c, row["note"]])
    # A misprint with nothing to serve stands for the default's reading of its book, where
    # just one Midday reading of that book is left unlisted (the reading its correction
    # goes on).
    listed = {o[2] for o in out if o[2]}
    left = [c for c in _midday(e) if c not in listed]
    for o in out:
        if o[1] or o[3] not in sees.MISPRINT_CLASSES:
            continue
        book = re.match(r"^(.+?) \d", o[0])
        mine = [c for c in left if book and c.startswith(book.group(1) + " ")]
        peers = [x for x in out if not x[1] and x[3] in sees.MISPRINT_CLASSES
                 and book and x[0].startswith(book.group(1) + " ")]
        if len(mine) == 1 and len(peers) == 1:
            o[2] = mine[0]
    return out, bool(day["rubrics"])


def _changes_nothing(items: list, e: dict) -> bool:
    """A list that is the default's Midday, read as it means, with no class to record."""
    if any(c in sees.CHANGE_CLASSES for _, _, _, c, _ in items):
        return False
    served = [s for _, s, _, c, _ in items if s and c != "rubric"]
    # A piece of a listed reading (numbering, no serve) adds nothing.
    return served == _midday(e) or (not served and not _midday(e))


def draft_edition(path_dir: Path, year: int, code: str, classes: list) -> list:
    """The register rows of one edition."""
    marked = path_dir / f"{year}.pages.txt"
    pdf = path_dir / f"{year}.pdf"
    text = marked.read_text(encoding="utf-8") if marked.exists() else None
    if text is None:
        sys.path.insert(0, str(ROOT / "dev"))
        from oratsoyts_pdf import extract  # noqa: E402  (needs PyMuPDF)
        text = extract(pdf, pages=True)
    days = v.parse(text, year)
    if any(d["page"] is None for d in days):
        raise ValueError(f"{year}: the text has no page marks (dev/oratsoyts_pdf.py --pages)")
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    rows = [[code, "", "", "edition", f"sha256:{sha}", "", "", "", ""]]
    printed = [f"{d['date']:%m-%d}" for d in days if d["readings"] is not None]
    rows.append([code, "", "", "printed", " ".join(printed), "", "", "", ""])
    pages, last = [], None
    for d in days:
        if d["page"] != last:
            pages.append(f"{d['date']:%m-%d}:{d['page']}")
            last = d["page"]
    rows.append([code, "", "", "pages", " ".join(pages), "", "", "", ""])
    for d in days:
        e = engine.compute_armenian_lectionary(d["date"])
        date, page = d["date"].isoformat(), str(d["page"])
        if d["readings"] is not None:
            items, rubric = resolve(d, e, code, classes)
            if items and not _changes_nothing(items, e):
                if rubric:
                    rows.append([code, date, page, "rubric", "", "", "", "rubric",
                                 "an uncited rubric beside the citations"])
                rows += [[code, date, page, "reading", *i] for i in items]
        see_fast, ours = fast_mark(d["text"]), _default_fasts(e)
        if ours and not see_fast:
            rows.append([code, date, page, "fast", "", "", " ".join(ours), "practice",
                         "the calendar prints no fast"])
        elif see_fast and not ours:
            rows.append([code, date, page, "fast", "fast", "", "", "practice",
                         "deferred: the see marks a fast and no observance of the day is "
                         "one (design section 3)"])
    return rows


def draft_supplement(source: Path, code: str, primary: list) -> list:
    """The register rows of a supplement (``SUPPLEMENTS``), read from ``source`` with
    ``dev/tonatsank.py``: its edition, printed days and pages, and the reading rows of the
    days it serves (``fills``, less ``skip``) whose list is not the default's Midday. A day
    whose default has no Midday is skipped: the engine makes none there (Great Monday and
    Great Wednesday, whose list is the morning's and the evening's Gospels). ``primary``
    is the supplemented edition's rows (its ``printed``)."""
    import tonatsank as t  # noqa: E402
    sup = SUPPLEMENTS[code]
    year = _year_of(code)
    days = t.parse(t.read_source(source), year)
    problems = t.faults(days)
    if not t.whole_year(days) or problems:
        raise ValueError(f"{source.name}: not the whole of {year}, or parse faults: "
                         f"{problems[:5]}")
    sha = (hashlib.sha256(source.read_bytes()).hexdigest()
           if source.suffix.lower() == ".pdf" else t.SHA256)
    if sha != t.SHA256:
        raise ValueError(f"{source.name}: SHA-256 {sha}, not the register's {t.SHA256}")
    own = next(r for r in primary if r[0] == sup["of"] and r[3] == "printed")[4].split()
    classes = t.load_classes()
    rows = [[code, "", "", "edition", f"sha256:{sha}", "", "", "", ""]]
    printed = [f"{d['date']:%m-%d}" for d in days if d["readings"] is not None]
    rows.append([code, "", "", "printed", " ".join(printed), "", "", "", ""])
    pages, last = [], None
    for d in days:
        if d["page"] != last:
            pages.append(f"{d['date']:%m-%d}:{d['page']}")
            last = d["page"]
    rows.append([code, "", "", "pages", " ".join(pages), "", "", "", ""])
    for d in days:
        md = f"{d['date']:%m-%d}"
        if d["readings"] is None or md in sup["skip"] or (
                sup["fills"] == "silent" and md in own):
            continue
        if any(w.startswith("Կարգ") for w in d["words"]):
            # A rite's readings follow the mark, and the parse does not keep where it
            # stands; only the Օրացոյց's own days (Great Thursday, Great Friday) have one.
            raise ValueError(f"{code}:{md}: a rite's mark; cut its readings before serving")
        e = engine.compute_armenian_lectionary(d["date"])
        items, rubric = resolve_list({"date": d["date"], "readings": d["readings"],
                                      "rubrics": []}, e, code, classes)
        if not _midday(e):
            # The engine makes no Midday here, so the day is recorded as agreeing: only
            # where the list is the day's readings, as read (04-06, 04-08).
            if ([i[1] for i in items] != [x["printed"] for x in e["ReadingsRefs"]]
                    or any(i[3] for i in items)):
                raise ValueError(f"{code}:{md}: no Midday, and the list is not the day's "
                                 "readings")
            continue
        if items and not _changes_nothing(items, e):
            date, page = d["date"].isoformat(), str(d["page"])
            rows += [[code, date, page, "reading", *i] for i in items]
    return rows


def supplements_of(see: str) -> list:
    return [code for code, sup in SUPPLEMENTS.items() if sup["see"] == see]


def draft(path_dir: Path, sources: dict | None = None) -> str:
    """The register from the see's folder, and each supplement's source (code -> path)."""
    see, letter = SEES[path_dir.name]
    classes = cross.load_classes()
    years = sorted(int(p.stem) for p in path_dir.glob("*.pdf") if p.stem.isdigit())
    rows = []
    for y in years:
        rows += draft_edition(path_dir, y, f"{letter}{y % 100:02d}", classes)
    for code in supplements_of(see):
        source = (sources or {}).get(code)
        if source is None:
            raise SystemExit(f"{code} needs its source: --tonatsank PATH or $TONATSANK_SOURCE")
        rows += draft_supplement(Path(source), code, rows)
    return render(rows)


def render(rows: list) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    w.writerow(COLUMNS)
    w.writerows(rows)
    return buf.getvalue()


# ------------------------------------------------------------------ the projection

def read(path: Path = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _year_of(code: str) -> int:
    """``E27`` -> 2027: the editions held are all of this century."""
    return 2000 + int(code[1:])


def projection(rows: list[dict]) -> dict:
    """``see_overrides.json``: per see, each edition (its year, codes, SHA-256, printed
    dates, page runs and changed days; a supplement also its ``of``, ``book``, ``errata``,
    ``fills``, ``projects`` and ``skip``) and the year types its editions with readings hold
    (type -> edition ids, supplements not among them), from which a year not held is
    projected."""
    out: dict = {}
    for r in rows:
        code = r["edition"]
        see = LETTERS[code[0]]
        year = _year_of(code)
        s = out.setdefault(see, {"editions": {}, "types": {}})
        eid = edition_id(see, year, code)
        if eid not in s["editions"]:
            ed = {"year": year, "code": code, "prefix": f"{code[0]}{year}"}
            sup = SUPPLEMENTS.get(code)
            if sup:
                ed.update({"of": edition_id(see, _year_of(sup["of"]), sup["of"]),
                           "book": sup["book"], "errata": sup["errata"],
                           "fills": sup["fills"], "projects": sup["projects"],
                           "skip": list(sup["skip"])})
            ed.update({"sha256": None, "printed": [], "pages": [], "days": {}})
            s["editions"][eid] = ed
        ed = s["editions"][eid]
        what = r["what"]
        if what == "edition":
            ed["sha256"] = r["cited"].removeprefix("sha256:")
        elif what == "printed":
            ed["printed"] = r["cited"].split()
        elif what == "pages":
            ed["pages"] = [[x.split(":")[0], int(x.split(":")[1])] for x in r["cited"].split()]
        else:
            day = ed["days"].setdefault(r["date"][5:], {})
            if what == "reading":
                day.setdefault("items", []).append(
                    [r["cited"], r["serve"] or None, r["default"] or None, r["class"]])
            elif what == "rubric":
                day["rubric"] = True
            elif what == "fast" and r["default"]:
                day["unmark"] = r["default"].split()
            elif what == "fast":
                day.setdefault("deferred", ["fast"])
    for see, s in out.items():
        for eid, ed in s["editions"].items():
            of = s["editions"].get(ed.get("of"))
            # A supplement's day takes its edition's fast marks; its Basis entry names the
            # supplement, so no day it serves may change one (none does).
            clash = sorted(md for md, day in (of or {}).get("days", {}).items()
                           if day.get("unmark") and md in ed["printed"]
                           and (ed.get("fills") == "all" or md not in of["printed"])
                           and md not in ed.get("skip", ()))
            if clash:
                raise ValueError(f"{eid}: serves {clash}, where {ed['of']} changes a fast mark")
            if ed["printed"] and not ed.get("of"):     # a supplement is read through its edition
                key = sees.type_key(engine._year_type(ed["year"]))
                s["types"].setdefault(key, []).append(eid)
        s["types"] = dict(sorted(s["types"].items()))
    return {"sees": out}


def render_json(data: dict) -> str:
    """One edition's fields, and one changed day, per line, for review."""
    out = ['{"sees": {']
    sees_ = list(data["sees"].items())
    for si, (see, s) in enumerate(sees_):
        out.append(f' {json.dumps(see)}: {{"editions": {{')
        eds = list(s["editions"].items())
        for ei, (eid, ed) in enumerate(eds):
            out.append(f'  {json.dumps(eid)}: {{')
            fields = [(k, val) for k, val in ed.items() if k != "days"]
            for k, val in fields:
                out.append(f'   {json.dumps(k)}: {json.dumps(val, ensure_ascii=False)},')
            days = list(ed["days"].items())
            out.append('   "days": {' + ("" if days else "}"))
            for di, (md, day) in enumerate(days):
                sep = "," if di < len(days) - 1 else ""
                out.append(f'    {json.dumps(md)}: {json.dumps(day, ensure_ascii=False)}{sep}')
            if days:
                out.append("   }")
            out.append("  }" + ("," if ei < len(eds) - 1 else ""))
        out.append(f' }}, "types": {json.dumps(s["types"], ensure_ascii=False)}}}'
                   + ("," if si < len(sees_) - 1 else ""))
    out.append("}}")
    text = "\n".join(out) + "\n"
    assert json.loads(text) == data
    return text


# ------------------------------------------------------------------ counts

COUNT_ROWS = ("printed days", "readings change", "services only",
              "misprint day, default served", "unchanged", "clear drops", "whole days",
              "unserved spans", "days repeating an earlier office's reading",
              "days moving a later office's reading", "readings moved", "fast marks change")


def counts() -> dict:
    """The design's tables, from the engine under ``see``: per see, the held and the held
    and projected years' printed days by what the see changes, the clear drops, the whole
    days (``engine._see_whole_day``) and their unserved spans, the days whose Midday reads
    again a reading an earlier office reads (beyond the default's own), the readings moved
    to Midday from a later office, and the fast marks changed, every row in
    ``COUNT_ROWS`` (a zero too); and the years covered, projected and not held in
    1924-2532. A misprint day is a printed day the edition's list leaves as the default's
    because of a misprint (no correction is served in a projected year, nor its class
    named, but the day is the same). ``supplements`` counts the same rows over the days a
    supplement serves (the Տօնացանկ's), which the totals include."""
    out = {}
    for see in sees.SUPPORTED_SEES:
        tally = {"held": collections.Counter(), "all": collections.Counter(),
                 "sup held": collections.Counter(), "sup all": collections.Counter()}
        years = collections.Counter()
        for y in range(1924, 2533):
            status, eid = engine._SEES.edition_for(see, y, engine._year_type(y))
            years[status] += 1
            if eid is None:
                continue
            d = datetime.date(y, 1, 1)
            while d.year == y:
                e = engine.compute_armenian_lectionary(d, see=see)
                plain = engine.compute_armenian_lectionary(d)
                cal = e["Basis"][-1]
                read = engine._SEES.read(see, d, engine._year_type(y))
                misprint = bool(read.day) and any(
                    i.klass in sees.MISPRINT_CLASSES for i in read.day.items)
                moved = _moved(plain, e)
                whole = (read.day is not None and bool(read.day.items)
                         and not read.day.unresolved and engine._see_whole_day(
                             read.day.items, plain["Services"],
                             [x["printed"] for x in plain["ReadingsRefs"]]) is not None)
                repeats = _repeats(e) > _repeats(plain)
                keys = ["all"] + (["held"] if status == "held" else [])
                if engine._SEES.sees[see]["editions"][read.edition].get("of"):
                    keys += ["sup " + k for k in keys]
                for k in keys:
                    t = tally[k]
                    if read.printed:
                        t["printed days"] += 1
                        ch = cal["changes"]
                        if "readings" in ch:
                            t["readings change"] += 1
                        elif "services" in ch:
                            t["services only"] += 1
                        elif misprint:
                            t["misprint day, default served"] += 1
                        else:
                            t["unchanged"] += 1
                        t["clear drops"] += len(cal.get("omitted", ()))
                        t["whole days"] += whole
                        t["unserved spans"] += len(cal.get("unserved", ()))
                        t["days repeating an earlier office's reading"] += repeats
                        if moved:
                            t["days moving a later office's reading"] += 1
                            t["readings moved"] += moved
                    if "fast" in cal["changes"]:
                        t["fast marks change"] += 1
                d += datetime.timedelta(days=1)
        out[see] = {"years": dict(years),
                    "held": {k: tally["held"][k] for k in COUNT_ROWS},
                    "held and projected": {k: tally["all"][k] for k in COUNT_ROWS},
                    "supplements": {
                        "held": {k: tally["sup held"][k] for k in COUNT_ROWS},
                        "held and projected": {k: tally["sup all"][k] for k in COUNT_ROWS}}}
    return out


def _repeats(r: dict) -> int:
    """How many of the Midday's readings an office before it reads too."""
    ids = [g["id"] for g in r["Services"]]
    if "midday" not in ids:
        return 0
    cites = [{r["ReadingsRefs"][it["index"]]["printed"] for it in g["items"]
              if it["type"] == "reading"} for g in r["Services"]]
    m = ids.index("midday")
    return len(cites[m] & set().union(*cites[:m]))


def _moved(plain: dict, e: dict) -> int:
    """How many of the day's readings are at Midday and no longer at a later office."""
    def later(r):
        return sorted(r["ReadingsRefs"][it["index"]]["printed"] for g in r["Services"]
                      if g["id"] in engine._SEE_LATER_OFFICES
                      for it in g["items"] if it["type"] == "reading")
    gone = collections.Counter(later(plain)) - collections.Counter(later(e))
    return sum(gone.values())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if the JSON is not the register's projection")
    ap.add_argument("--draft", type=Path, metavar="DIR", help="redraft the register from DIR")
    ap.add_argument("--check-draft", type=Path, metavar="DIR",
                    help="exit 1 if a redraft from DIR differs from the register")
    ap.add_argument("--tonatsank", type=Path, metavar="T20",
                    help="the Etchmiadzin 2020 Տօնացանկ (PDF, or dev/tonatsank.py --extract's "
                         "text); default $TONATSANK_SOURCE")
    ap.add_argument("--counts", action="store_true", help="print the design's counts")
    args = ap.parse_args(argv)
    if args.draft or args.check_draft:
        source = args.tonatsank or os.environ.get("TONATSANK_SOURCE")
        text = draft(args.draft or args.check_draft, {"T20": source} if source else {})
        if args.check_draft:
            same = REGISTER.read_text(encoding="utf-8") == text
            print("oratsoyts-serve.tsv is current" if same else
                  f"{REGISTER} differs from a redraft: run --draft and review the diff")
            return 0 if same else 1
        REGISTER.write_text(text, encoding="utf-8")
        print(f"wrote {REGISTER.relative_to(ROOT)}")
        return 0
    if args.counts:
        print(json.dumps(counts(), indent=1))
        return 0
    text = render_json(projection(read()))
    if args.check:
        same = JSON.exists() and JSON.read_text(encoding="utf-8") == text
        print("see_overrides.json is current" if same else
              f"{JSON} is out of date: run python dev/oratsoyts_serve.py")
        return 0 if same else 1
    JSON.write_text(text, encoding="utf-8")
    print(f"wrote {JSON.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
