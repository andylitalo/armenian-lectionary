"""Compare the engine's output for one year against a printed Օրացոյց (annual
liturgical calendar), given as the plain text copied out of the publication.

Dev-only. The publication's text is NOT committed (it is the publisher's
copyright); pass the path of your local copy:

    python dev/verify_oratsoyts.py ~/church/resources/oratsoyts/<publisher>/<year>.txt
    python dev/verify_oratsoyts.py ~/church/resources/oratsoyts/<publisher>/<year>.pdf

Given a PDF it extracts the text itself, with ``dev/oratsoyts_pdf.py`` (which
needs PyMuPDF). A text copied out of the PDF in another way, or extracted before
that script read a landscape sheet as two pages, can run a sheet's right page
before its left, so that days come out of order; when the day numbers the
edition prints disagree with the sequence on more than a few days, the tool
stops and says so rather than compare misdated days.

What a printed Օրացոյց lets us check, per new-calendar day:

* weekday  -- the parse's own sanity check (dates are assigned by sequence);
* tone     -- the day's ձայն (e.g. ԳՁ), against ``Mode.Tone``;
* readings -- the Liturgy readings (``Ճշ. ընթ. (...)``), printed only on days
              with a Divine Liturgy, against ``ReadingsRefs``. The engine also
              serves vigil/Nocturn readings on great feasts, so the printed
              set must be a SUBSET of the engine's, in the engine's order;
* name     -- the day's heading, printed against the engine's ``hy``
              ``Liturgical Day``, reported for reading (wording differs
              legitimately; not scored).

Only the new-calendar (Gregorian) year is read: parsing stops after Dec 31, so
the old-calendar section some editions append (``Ըստ հին տոմարի``) is skipped.
Extract the text with ``dev/oratsoyts_pdf.py``, which converts ArmSCII-8 text
and reads a sheet of two pages as two pages, or pass the PDF itself.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from armenian_lectionary import compute_armenian_lectionary  # noqa: E402
from armenian_lectionary.book_names import served_head  # noqa: E402

WEEKDAYS = ["Բշ", "Գշ", "Դշ", "Եշ", "Ուր", "Շբ", "Կիր"]  # Monday=0, as date.weekday()
# Holy Week spelled out (Antelias: "ԱՒԱԳ ԵՐԿՈՒՇԱԲԹԻ. ԲՁ.", "ԱՒԱԳ ԵՐԿՈՒՇԱԲԱԹ։ ԲՁ.")
# -> the abbreviation. Keys are the stems; the ending varies by edition.
_SPELLED = {"ԵՐԿՈՒՇԱԲ": "Բշ", "ԵՐԵՔՇԱԲ": "Գշ", "ՉՈՐԵՔՇԱԲ": "Դշ",
            "ՀԻՆԳՇԱԲ": "Եշ", "ՈՒՐԲԱԹ": "Ուր", "ՇԱԲԱԹ": "Շբ"}
MONTHS = ["ՅՈՒՆՈՒԱՐ", "ՓԵՏՐՈՒԱՐ", "ՄԱՐՏ", "ԱՊՐԻԼ", "ՄԱՅԻՍ", "ՅՈՒՆԻՍ",
          "ՅՈՒԼԻՍ", "ՕԳՈՍՏՈՍ", "ՍԵՊՏԵՄԲԵՐ", "ՀՈԿՏԵՄԲԵՐ", "ՆՈՅԵՄԲԵՐ", "ԴԵԿՏԵՄԲԵՐ"]

# The source's English book head -> every printed abbreviation seen for it,
# written as printed. BOOKS maps each abbreviation to the head the engine
# SERVES in ReadingsRefs (book_names.served_head: "Romans", not the source's
# long head). Lookups ignore periods, spaces and "՝", so "Բ Կորնթ.", "Բ.Կր" and
# "Բ Կր." need only be listed once each by their letters.
_BOOK_ABBREVIATIONS = {
    "Genesis": "Ծննդ Ծնն Ծն", "Exodus": "Ելք Ելց", "Leviticus": "Ղեւտ Ղւ",
    "Numbers": "Թուոց Թւք Թւ",
    "Deuteronomy": "ԲՕրին ԲՕրն ԲՕր", "Joshua": "Յեսու Յես Յսւ Յս",
    "1 Samuel": "ԱԹագ ԱԹգ", "2 Samuel": "ԲԹագ ԲԹգ", "1 Kings": "ԳԹագ ԳԹգ", "2 Kings": "ԴԹագ ԴԹգ",
    "2 Chronicles": "ԲՄնաց ԲՄնց ԲՄն", "Esther": "Եսթ", "Judith": "Յդթ", "2 Maccabees": "ԲՄկբ ԲՄկ",
    "Job": "Յոբ", "Proverbs": "Առակ Առկ Առ", "Ecclesiastes": "Ժող", "Song of Solomon": "Երգ",
    "Wisdom": "Իմաստ Իմաս Իմստ Իմս", "Isaiah": "Ես Եսյ Եսա", "Jeremiah": "Երեմ Երմ Եր",
    "Baruch": "Բարուք Բրք", "Lamentations": "Ողբ ԵրեմՈղբք", "Ezekiel": "Եզեկ Եզկ Եզ",
    "Daniel": "Դան Դնլ Դն",
    "Hosea": "Ովսէ Ովս", "Joel": "Յովէլ Յվլ", "Amos": "Ամովս Ամս", "Obadiah": "Աբդ",
    "Jonah": "Յովն Յվն", "Micah": "Միք Մք", "Nahum": "Նաւում Նամ Նւ Նհ", "Habakkuk": "Ամբակ Ամբ",
    "Zephaniah": "Սոփ Սփն Սփ", "Haggai": "Անգ", "Zechariah": "Զաք Զքր Զք",
    "Malachi": "Մաղաք Մղք Մղ", "Matthew": "Մատթ Մտթ Մտ", "Mark": "Մարկ Մրկ Մր Մկ",
    "Luke": "Ղուկ Ղկս Ղկ", "John": "Յովհ Յվհ Յհ",
    "Acts of the Apostles": "Գործք Գործ Գրծ",
    "St. James General Epistle": "Յակ Յկբ Յկ",
    "St. Peter's First Epistle General": "ԱՊետր ԱՊտր ԱՊտ",
    "St. Peter's Second Epistle General": "ԲՊետր ԲՊետ ԲՊտր ԲՊտ",
    "St. John's First Epistle General": "ԱՅովհ ԱՅվհ ԱՅհ",
    "St. John's Second Epistle General": "ԲՅովհ ԲՅվհ ԲՅհ",
    "St. John's Third Epistle": "ԳՅովհ ԳՅվհ ԳՅհ",
    "St. Jude's General Epistle": "Յուդա Յդյ Յդ",
    "St. Paul's Epistle to the Romans": "Հռոմ Հռմ Հռ",
    "St. Paul's First Epistle to the Corinthians": "ԱԿորնթ ԱԿորն ԱԿոր ԱԿրն ԱԿր",
    "St. Paul's Second Epistle to the Corinthians": "ԲԿորնթ ԲԿորն ԲԿոր ԲԿրն ԲԿր",
    "St. Paul's Epistle to the Galatians": "Գաղ Գղտ Գղ",
    "St. Paul's Epistle to the Ephesians": "Եփես Եփս Եփ",
    "St. Paul's Epistle to the Philippians": "Փիլ Փլպ Փպ",
    "St. Paul's Epistle to the Colossians": "Կող Կղս Կղ",
    "St. Paul's First Epistle to the Thessalonians": "ԱԹեսաղ ԱԹես ԱԹսղ ԱԹս",
    "St. Paul's Second Epistle to the Thessalonians": "ԲԹեսաղ ԲԹես ԲԹսղ ԲԹս",
    "St. Paul's First Epistle to Timothy": "ԱՏիմ ԱՏմթ ԱՏմ",
    "St. Paul's Second Epistle to Timothy": "ԲՏիմ ԲՏմթ ԲՏմ",
    "St. Paul's Epistle to Titus": "Տիտ Տտս",
    "St. Paul's Epistle to the Hebrews": "Եբր Եբ",
}
BOOKS = {abbr: served_head(book)
         for book, abbrs in _BOOK_ABBREVIATIONS.items() for abbr in abbrs.split()}


def book_of(printed: str) -> str | None:
    return BOOKS.get(re.sub(r"[.\s՝]", "", printed))


# Page furniture interleaved with the day entries: a line made only of the
# running head's tokens -- "Օ Լ", "Օ 22 ՅՈՒՆՈՒԱՐ", "Օ. ՅՈՒՆՈՒԱՐ 19 Լ.", a page number --
# or the page's foot ("12 - Պաշտօնական Օրացոյց 2020"). Etchmiadzin 2019 sets its
# running heads in a font whose capitals partly extract as digits and brackets:
# a month comes out as one word of capitals broken by them ("ՅՈՒՆ" + two digits),
# the Լ corner mark as a lone "(", and the foot's words garbled.
_HEAD_TOKEN = r"(?:[ՕԼ0]\.?|%s|\d+)" % "|".join(MONTHS)   # Antelias sets Օ as a zero
_GARBLED_HEAD = r"\(|(?=[Ա-Ֆ\d()]*(?:[Ա-Ֆ][\d()][Ա-Ֆ\d]|\d[Ա-Ֆ]))[Ա-Ֆ\d()]+"
_JUNK = re.compile(r"^(?:%s(?:\s+%s)*|[ \t]*(?:%s)[ \t]*|\d+ - +\S+ \S+ \d{4})\s*$"
                   % (_HEAD_TOKEN, _HEAD_TOKEN, _GARBLED_HEAD), re.M)
# Constantinople prints the weekday in capitals: "ՈՒՐ.", "ԿԻՐ.".
_UPPER = {wd.upper(): wd for wd in WEEKDAYS}
# The great-feast dagger is "†" in Etchmiadzin's text layer; Antelias sets it in a
# symbol font that extracts as "@" or the private-use U+F040, Constantinople as
# U+F058 (Wingdings). Holy Week is spelled out, in capitals or not, or prefixed to the
# abbreviation ("Աւագ Բշ.", letter-spaced "Ա ւագ" in Etchmiadzin). The day's number is
# on the header's line or the line before it, never further up (a running head's
# stray digits are). The tone's period is sometimes left out ("Եշ. ԱՁ …").
_DAY = re.compile(r"(?:(?<!\d)(\d{1,2})[^\S\n]*\n?)?[^\S\n]*(?:([†@\uf040\uf058])\s*)?"
                  r"(?:Ա ?ւագ[^\S\n]+)?(%s|(?:ԱՒԱԳ|Աւագ) (?:%s)[^\W\d_]*)[.։]"
                  r"\s*([ԱԲԳԴ])\s?([ՁԿ])(?:\s?\.|(?=\s))"
                  % ("|".join(WEEKDAYS + list(_UPPER)),
                     "|".join(_SPELLED) + "|" + "|".join(s.capitalize() for s in _SPELLED)))
# The Liturgy's readings: "Ճշ. ընթ. (...)", Constantinople also "Ընթ. (...)" and,
# once, the list with no parentheses.
_READ = re.compile(r"(?:Ճշ\.?\s*ը|Ը)նթ\.\s*(\()?")
# A group the print leaves unclosed (or never opens) is the run of citations after it.
_RUN = re.compile(r"(?:[ԱԲԳԴ]\.?\s?)?(?:[Ա-Ֆ][ա-ֆւ]*\.?\s*)?\d[\d.\s-]*"
                  r"(?:[,:։]\s*(?:[ԱԲԳԴ]\.?\s?)?(?:[Ա-Ֆ][ա-ֆւ]*\.?\s*)?\d[\d.\s-]*)*")
# A day that does not label them (Constantinople's Holy Week and some feasts) gives
# each service's readings as a parenthesised list: "Գիրք (...)", "Աւտրն. (...)", or
# bare. Only a group that opens with a citation is read.
_GROUP = re.compile(r"\(((?:[ԱԲԳԴ]\.\s?)?[Ա-Ֆ][ա-ֆւ]+\.?\s*\d[^()]*)\)")
# Etchmiadzin 2013-2017 label none: the citations follow the hymns, colon-separated.
# A book is abbreviated with a period, or without one if the abbreviation is known.
_STEMS = sorted({k[1:] if k[0] in "ԱԲԳԴ" and k[1:2].isupper() else k for k in BOOKS},
                key=len, reverse=True)
_CIT_INLINE = (r"(?:[ԱԲԳԴ]\.?\s*)?(?:[Ա-Ֆ][ա-ֆւ]{0,6}\.|(?:%s)(?![ա-ֆւ]))\s*\d+\.\d+"
               r"(?:\s*-\s*\d+(?:\.\d+)?)?" % "|".join(_STEMS))
_INLINE = re.compile(r"%s(?:\s*[:։,]\s*(?:%s|\d+\.\d+(?:-\d+(?:\.\d+)?)?)(?![\d.]))*"
                     % (_CIT_INLINE, _CIT_INLINE))
_CIT = re.compile(r"^(?:(\D+?)\s*)?(\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?$")
_BOOK_AHEAD = r"(?:[ԱԲԳԴ][.\s]\s?)?[^\W\d_]+\.?\s*\d"
# Where the day's heading ends and its rubrics begin.
_RUBRIC = re.compile(r"\b(?:Պահք|Օրհ|Հետ|Զկնի|Ի գիշերին|Հրց|Ժմտ|Ճշ|Մնկ|Ընթ)\b|Պահք:")


def clean(text: str) -> str:
    # A range's dash: a soft hyphen in Etchmiadzin 2015, an en or em dash in 2014.
    text = re.sub("(?<=\\d)[\u00ad\u2013\u2014]\\s*(?=\\d)", "-", text)
    text = re.sub("\u00ad ?", "", text)                 # soft hyphens (+ the space the copy adds)
    text = text.replace("\x00", " ")             # Constantinople 2021 extracts a space as NUL
    # Etchmiadzin 2013's fonts map ArmSCII-8's բ (0xB5) to the Greek mu; a text
    # copied out of the PDF has "Շμ." for "Շբ." (oratsoyts_pdf.py converts it).
    text = text.replace("\u03bc", "բ")
    text = re.sub(r"(?<=[^\W\d_])-\n(?=[^\W\d_])", "", text)  # words hyphenated at line end
    return _JUNK.sub("", text)


def _weekday(m: re.Match) -> str:
    name = m.group(3).upper().removeprefix("ԱՒԱԳ ")
    name = _UPPER.get(name, name)
    return next((wd for stem, wd in _SPELLED.items() if name.startswith(stem)), name)


def _year_start(heads: list[re.Match], year: int) -> int:
    """Index of Jan 1: the first day header that begins a run of seven in the
    right weekday order. Robust to front matter (Easter tables, feast lists)
    and to however a PDF splits the January heading."""
    first = datetime.date(year, 1, 1).weekday()
    want = [WEEKDAYS[(first + k) % 7] for k in range(7)]
    for i in range(len(heads) - 6):
        if [_weekday(m) for m in heads[i:i + 7]] == want:
            return i
    raise ValueError(f"no run of seven day headers starting on {want[0]} (Jan 1 {year})")


# Range punctuation the print got wrong, repaired so the reading can be compared.
# Each repair is recorded on the reading ("repaired"), never silent.
_PRINT_REPAIRS = [
    (re.compile(r"\b(\d+)\.(\d+)\.(\d+)-(\d+)\b"), r"\1.\2-\3.\4"),  # 20.29.21-17
    (re.compile(r"\b(\d+)\.(\d+)-(\d+)-(\d+)\b"), r"\1.\2-\3.\4"),  # 9.10-10-6
    (re.compile(r"\b(\d+)\.(\d+)\.(\d+)\b(?![-.]\d)"), r"\1.\2-\3"),  # 8.3.13
    (re.compile(r"\b(\d+)-(\d+)-(\d+)\b"), r"\1.\2-\3"),                  # 9-11-15
    # A space for the chapter's point, in a citation with no other point before its
    # dash: "Ղուկ. 1 39-56", "Առակ. 11 30-12.4" (Etchmiadzin 2027-11-21).
    (re.compile(r"^(\D*?)\b(\d+) (\d+)(?=-|$)"), r"\1\2.\3"),
]


def _repair(part: str) -> str:
    for pattern, repl in _PRINT_REPAIRS:
        part = pattern.sub(repl, part)
    return part


def _book_after_label(abbr: str) -> tuple[str | None, str]:
    """The book an abbreviation names, and any label printed before it:
    ``զկնի լուացման Յվհ.`` -> (John, "զկնի լուացման"), ``Աւտրն.՝ Ղկս.`` -> (Luke,
    "Աւտրն.՝"). (None, "") if no tail of the words is a known book."""
    words = abbr.split()
    for k in range(len(words)):
        if book := book_of(" ".join(words[k:])):
            return book, " ".join(words[:k])
    return None, ""


def parse_citations(group: str) -> list[dict]:
    """``Առակ. 11.2-11: Ես. 4.2-6: 61.6-7`` -> one dict per reading. A part with
    no book continues the previous one's; a part that does not parse is kept
    with ``error`` set, so it surfaces as a disagreement rather than vanishing.
    A part with no digit is a rubric, not a citation («Կարգ Ոտնլուայի», «որք
    գտանին ի ճաշոցի …», «Առաւօտեանն է»): it is kept with ``rubric`` set, and
    not compared. Words printed before a citation's book or after its verses
    are such rubrics too, and are dropped from the citation (``label``)."""
    group = re.sub(r"\s+", " ", group)
    group = re.sub(r"[^:։,()]*\.-\s*", "", group)   # "Նախատօնակի Աւետարան.- Ղկ 2.22-40"
    group = re.sub(r"(?<=\d)\s*([-.])\s*(?=\d)", r"\1", group)   # "4.2- 6" -> "4.2-6"
    group = re.sub(r"(?<=\d) եւ (?=\d)", ":", group)              # "4.9-15 եւ 8.14"
    group = re.sub(r"(?<=\d) (?=%s)" % _BOOK_AHEAD, ":", group)     # a colon the print dropped
    group = re.sub(r"(?<=\d) (?=\d+\.\d)", ":", group)            # "1.1-10 38.1-13"
    out, book = [], None
    for part in (p.strip() for p in re.split(r"[:։,]", group)):
        if not part:
            continue
        if not re.search(r"\d", part):
            out.append({"raw": part, "rubric": True})
            continue
        label = []
        if tail := re.match(r"^(.*\d)\.?\s+([^\d]*[^\W\d_][^\d]*)$", part):  # "12.4-9 որք …"
            label.append(tail.group(2))
        core = (tail.group(1) if tail else part).rstrip(".")
        fixed = _repair(core)
        c = _CIT.match(fixed)
        if not c:
            out.append({"raw": part, "error": "unparsed"})
            continue
        abbr, sc, sv, ec, ev = c.groups()
        if abbr:
            named, before = _book_after_label(abbr)
            book = named or f"?{abbr}"
            if before:
                label.insert(0, before)
        out.append({"raw": part, "book": book, "sc": int(sc), "sv": int(sv),
                    "ec": int(ec or sc), "ev": int(ev or sv),
                    **({"repaired": fixed} if fixed != core else {}),
                    **({"label": " ".join(label)} if label else {})})
    return out


def _liturgy_groups(body: str) -> list[str]:
    """The text of each labelled Liturgy group: up to its closing parenthesis, as
    far off as that is, or, where the day has none, the citations that open it."""
    out = []
    for m in _READ.finditer(body):
        rest = body[m.end():]
        close = rest.find(")") if m.group(1) else -1
        if close >= 0:
            out.append(rest[:close])
        elif run := _RUN.match(rest.lstrip()):
            out.append(run.group())
    return out


# More days than this whose printed number is not the sequence's date mean the
# text is out of order (a sheet read right page first), not that the edition
# misprints a number; a misprinted weekday or number is a day or two a year.
MAX_MISNUMBERED = 5


class OutOfOrder(ValueError):
    """The edition's printed day numbers disagree with the sequence's dates."""


# A text extracted with ``dev/oratsoyts_pdf.py --pages`` opens each PDF page with this line.
PAGE_MARK = "\f\n"
# The page mark while the pages are counted: no regex here reads it as space or a letter.
_PAGE_TOKEN = "\ue000\n"


def parse(text: str, year: int) -> list[dict]:
    """One dict per day of ``year``, dated by sequence from Jan 1. Raises
    ``OutOfOrder`` when more than ``MAX_MISNUMBERED`` days print another number.

    A text with page marks (``dev/oratsoyts_pdf.py --pages``) is parsed with the marks
    taken out, so the days are as from the plain text, and each day gets ``page``, the
    PDF page its header is printed on (1-based); ``page`` is ``None`` without marks."""
    if PAGE_MARK not in text:
        return _parse(text, year)
    days = _parse(text.replace(PAGE_MARK, ""), year)
    paged = _parse(text.replace(PAGE_MARK, _PAGE_TOKEN), year, pages=True)
    if [d["date"] for d in paged] != [d["date"] for d in days]:
        raise ValueError("the page marks moved the day headers; extract the text again")
    for d, p in zip(days, paged):
        d["page"] = p["page"]
    return days


def _parse(text: str, year: int, pages: bool = False) -> list[dict]:
    text = clean(text)
    heads = list(_DAY.finditer(text))
    heads = heads[_year_start(heads, year):]
    inline = not _READ.search(text)      # an edition that never labels the readings
    days, date = [], datetime.date(year, 1, 1)
    for i, m in enumerate(heads):
        if date.year != year:      # an old-calendar section or appendix follows Dec 31
            break
        body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        num, _, _, t1, t2 = m.groups()
        wd = _weekday(m)
        problems = []
        if WEEKDAYS[date.weekday()] != wd:
            problems.append(f"weekday {wd} != {WEEKDAYS[date.weekday()]}")
        if num and int(num) != date.day:
            problems.append(f"printed day {num}")
        groups = (_liturgy_groups(body) or _GROUP.findall(body)
                  or (_INLINE.findall(body) if inline else []))
        parts = [x for g in groups for x in parse_citations(g)]
        rubrics = [x["raw"] for x in parts if x.get("rubric")]
        readings = [x for x in parts if not x.get("rubric")] or None   # rubrics alone: nothing to compare
        head = re.sub(r"\s+", " ", body)
        cut = _RUBRIC.search(head)
        days.append({"date": date, "tone": t1 + t2, "great": bool(m.group(2)),
                     "name": head[: cut.start() if cut else 200].strip(" :"), "text": head.strip(),
                     "readings": readings, "rubrics": rubrics, "problems": problems,
                     "page": text.count(_PAGE_TOKEN[0], 0, m.start()) if pages else None})
        date += datetime.timedelta(days=1)
    misnumbered = [str(d["date"]) for d in days
                   if any(p.startswith("printed day") for p in d["problems"])]
    if len(misnumbered) > MAX_MISNUMBERED:
        raise OutOfOrder(
            f"{len(misnumbered)} days print another day's number (first {misnumbered[0]}): "
            "the text is out of order. Extract it again with dev/oratsoyts_pdf.py, "
            "or pass the PDF")
    return days


def read_edition(path: Path) -> str:
    """The edition's text: a ``.txt`` as it is, a ``.pdf`` through
    ``dev/oratsoyts_pdf.py`` (PyMuPDF)."""
    if path.suffix.lower() != ".pdf":
        return path.read_text(encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        from oratsoyts_pdf import extract  # noqa: E402  (needs PyMuPDF)
    except ModuleNotFoundError as e:
        raise NeedsPyMuPDF(
            f"{path.name}: reading a PDF needs PyMuPDF ({e}); install it (pip install "
            "pymupdf), or pass the .txt dev/oratsoyts_pdf.py writes") from e
    return extract(path)


class NeedsPyMuPDF(RuntimeError):
    """A PDF was passed and PyMuPDF is not installed."""


def key(ref: dict) -> tuple:
    return (ref["book"], ref["sc"], ref["sv"], ref["ec"], ref["ev"])


def _overlaps(a: tuple, b: tuple) -> bool:
    """Same book and the two ranges share at least one verse."""
    return a[0] == b[0] and (a[1], a[2]) <= (b[3], b[4]) and (b[1], b[2]) <= (a[3], a[4])


def compare(days: list[dict]) -> dict:
    out = {"days": len(days), "parse_problems": [], "tone_mismatch": [],
           "readings_checked": 0, "readings_exact": [], "readings_subset": [],
           "readings_reordered": [], "print_repairs": [], "rubrics": [], "labels": [],
           "readings_mismatch": [], "names": []}
    for d in days:
        e = compute_armenian_lectionary(d["date"], language="hy")
        if d["problems"]:
            out["parse_problems"].append((str(d["date"]), d["problems"]))
        if e["Mode"]["Tone"] != d["tone"]:
            out["tone_mismatch"].append((str(d["date"]), d["tone"], e["Mode"]["Tone"]))
        out["names"].append((str(d["date"]), d["name"], e["Liturgical Day"]))
        out["rubrics"] += [(str(d["date"]), r) for r in d["rubrics"]]
        if d["readings"] is None:
            continue
        out["labels"] += [(str(d["date"]), r["raw"], r["label"]) for r in d["readings"] if "label" in r]
        out["readings_checked"] += 1
        out["print_repairs"] += [(str(d["date"]), r["raw"], r["repaired"])
                                 for r in d["readings"] if "repaired" in r]
        eng = [(x["book"], x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"])
               for ref in e["ReadingsRefs"] for x in ref["ranges"]]
        printed = [key(r) if "book" in r else r["raw"] for r in d["readings"]]
        row = (str(d["date"]), d["name"][:60], [r["raw"] for r in d["readings"]], e["ReadingsList"],
               e["Source"])
        if printed == eng:
            out["readings_exact"].append(row)
        elif all(p in eng for p in printed):
            idx = [eng.index(p) for p in printed]
            out["readings_subset" if idx == sorted(idx) else "readings_reordered"].append(row)
        else:
            missing = []
            for r, p in zip(d["readings"], printed):
                if p in eng:
                    continue
                near = [x for x in eng if isinstance(p, tuple) and _overlaps(p, x)]
                missing.append((r["raw"], "boundary" if near else "no counterpart"))
            out["readings_mismatch"].append(row + (missing,))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("text", type=Path, help="the edition's .txt, or its .pdf")
    ap.add_argument("--year", type=int, default=None,
                    help="calendar year (default: the first 4-digit year in the file)")
    ap.add_argument("--json", type=Path, help="write the full comparison here")
    args = ap.parse_args()
    try:
        raw = read_edition(args.text)
    except NeedsPyMuPDF as e:
        sys.exit(str(e))
    year = args.year or int(re.search(r"\b(19|20)\d\d\b", raw).group())
    try:
        days = parse(raw, year)
    except ValueError as e:      # no Jan 1 found, or the days out of order
        sys.exit(f"{args.text.name}: {e}")
    res = compare(days)
    n = res["readings_checked"]
    print(f"{args.text.name}: {res['days']} days parsed for {year}")
    print(f"  parse problems : {len(res['parse_problems'])}")
    print(f"  tone           : {res['days'] - len(res['tone_mismatch'])}/{res['days']} agree")
    print(f"  readings       : {n} printed days; {len(res['readings_exact'])} exact, "
          f"{len(res['readings_subset'])} printed set within engine's, "
          f"{len(res['readings_reordered'])} within it in another order, "
          f"{len(res['readings_mismatch'])} disagree")
    kinds = [k for row in res["readings_mismatch"] for _, k in row[5]]
    print(f"    disagreeing readings: {kinds.count('boundary')} same passage with a different "
          f"first/last verse, {kinds.count('no counterpart')} with no counterpart in the engine")
    print(f"  print typos repaired before comparing: {len(res['print_repairs'])}")
    print(f"  rubrics among the citations, not compared: {len(res['rubrics'])}; "
          f"labels dropped from a citation: {len(res['labels'])}")
    for date, raw, fixed in res["print_repairs"]:
        print(f"  TYPO  {date} {raw!r} read as {fixed!r}")
    for date, raw in res["rubrics"]:
        print(f"  RUBRIC {date} {raw!r}")
    for date, raw, label in res["labels"]:
        print(f"  LABEL {date} {raw!r} less {label!r}")
    for p in res["parse_problems"]:
        print("  PARSE", *p)
    for t in res["tone_mismatch"]:
        print("  TONE ", *t)
    for row in res["readings_reordered"]:
        print(f"  ORDER {row[0]} printed: {row[2]}\n        engine : {row[3]}")
    for row in res["readings_mismatch"]:
        date, name, printed, engine, source, missing = row
        print(f"  READ  {date} [{source}] {name}\n        printed: {printed}\n"
              f"        engine : {engine}\n        not in engine: {missing}")
    if args.json:
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
