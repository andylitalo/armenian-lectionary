"""Every scripture citation printed in the Տօնացոյց, read from the joined text.

A citation is an Armenian-numeral chapter and an Arabic verse after a book abbreviation
(«Ղուկ. Բ. 8»), usually followed by its incipit, «վ.» and the closing verse, then the
explicit (the reading's last words). The book is resolved from the last few words before
the chapter. Ported from the 2026-12-10 print pass (versification ledger §9).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .text import NUMERALS, PrintText

_LETTER = "Ա-Ֆա-ֆ"
_WORD = re.compile(r"[Ա-Ֆա-ֆև]+")

# Armenian numerals are additive: ԺԳ = 10 + 3.
_VALUE = {
    **dict(zip("ԱԲԳԴԵԶԷԸԹ", range(1, 10))),
    **dict(zip("ԺԻԼԽԾԿՀՁՂ", range(10, 100, 10))),
    **dict(zip("ՃՄՅՆՇՈՉՊՋ", range(100, 1000, 100))),
}

# A chapter numeral and a verse, followed by the incipit: «Բ. 8. Եւ հովիւքն».
_ANCHOR = re.compile(rf"(?<![{_LETTER}])([{NUMERALS}]{{1,3}})\s*\.?\s*(\d{{1,3}})"
                     rf"(?=\s*\.?\s*[{_LETTER}«(])")
# The closing verse, with its chapter when the reading crosses one: «վ. 20», «վ. Գ. 5».
_VERSE_END = re.compile(rf"(?<![{_LETTER}])(?:վ|վերջ)\s*\.?\s*"
                        rf"(?:([{NUMERALS}]{{1,3}})\s*\.?\s*)?(\d{{1,3}})")
_LOOKBACK = 40      # characters before a chapter searched for the book's name
_BOOK_WORDS = 4     # words of that stretch the book is resolved from
_LOOKAHEAD = 260    # characters after a chapter searched for the closing verse
_MAX_CHAPTER = 150  # more is not a chapter: «Ո33» in the title page's garble (p554.004)


def armenian_number(numeral: str) -> int | None:
    """The value of an Armenian numeral, or None if it holds another letter."""
    if not numeral or any(ch not in _VALUE for ch in numeral):
        return None
    return sum(_VALUE[ch] for ch in numeral)


_ORDINAL_WORDS = {"ա": 1, "բ": 2, "գ": 3, "դ": 4,
                  "առաջին": 1, "երկրորդ": 2, "երրորդ": 3, "չորրորդ": 4}
_ORDINAL_NAMES = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
_KINGDOMS = {1: "1 Samuel", 2: "2 Samuel", 3: "1 Kings", 4: "2 Kings"}

# Books named without an ordinal, by the stems of their Armenian names; the first match in
# each list wins. The Gospels and Acts are tried before the Pauline epistles, the Paulines
# before the Old Testament.
_GOSPELS = [(("յովհ",), "John"), (("ղուկ",), "Luke"), (("մատթ",), "Matthew"),
            (("մարկ",), "Mark"), (("գործ",), "Acts of the Apostles")]
_PAULINE = [(("հռոմ", "հռով"), "Romans"), (("եբր",), "Hebrews"), (("գաղ",), "Galatians"),
            (("եփես",), "Ephesians"), (("փիլիպ",), "Philippians"), (("կողոս",), "Colossians")]
_OLD_TESTAMENT = [
    (("բարուք",), "Baruch"), (("ողբ",), "Lamentations"), (("իմաս",), "Wisdom"),
    (("ժողով",), "Ecclesiastes"), (("օրի",), "Deuteronomy"),
]
_PROPHETS_AND_REST = [
    (("եսայ",), "Isaiah"), (("երեմ",), "Jeremiah"), (("եզեկ", "եղեկ"), "Ezekiel"),
    (("դան",), "Daniel"), (("ովսէ",), "Hosea"), (("յովէլ", "յովել"), "Joel"),
    (("ամովս",), "Amos"), (("միքիա",), "Micah"), (("նաւում",), "Nahum"),
    (("սոփոն",), "Zephaniah"), (("զաք",), "Zechariah"), (("մաղաք",), "Malachi"),
    (("յովնան",), "Jonah"), (("աբդիու",), "Obadiah"), (("ամբակ",), "Habakkuk"),
    (("անգէ",), "Haggai"), (("առակ",), "Proverbs"), (("յոբ", "յովբ"), "Job"),
    (("երգ",), "Song of Solomon"), (("ծնն",), "Genesis"), (("ելից",), "Exodus"),
    (("ղեւտ",), "Leviticus"), (("թուոց",), "Numbers"), (("յեսու",), "Joshua"),
    (("եսթեր",), "Esther"),
]


def resolve_book(words: list[str]) -> tuple[str | None, str | None]:
    """The engine's English name for the book the words before a chapter name, and a note
    where the reading is doubtful. (None, note) when no book is named."""
    lower = [w.lower() for w in words]
    ordinals = [_ORDINAL_WORDS[w] for w in lower if w in _ORDINAL_WORDS]
    ordinal = ordinals[-1] if ordinals else None
    no_ordinal = None if ordinal else "no ordinal"
    nth = _ORDINAL_NAMES.get(ordinal, "?")

    def has(*stems):
        return any(w.startswith(s) for w in lower for s in stems)

    if has("կաթ"):              # «Կաթողիկէ», the Catholic epistles
        if has("յովհ", "յով"):
            n = ordinal or 1
            return (f"St. John's {_ORDINAL_NAMES[n]} Epistle General" if n < 3
                    else "St. John's Third Epistle"), None
        if has("պետ"):
            return f"St. Peter's {_ORDINAL_NAMES[ordinal or 1]} Epistle General", None
        if has("յակ"):
            return "St. James General Epistle", None
        if has("յուդ"):
            return "St. Jude's General Epistle", None
        if ordinal:
            return (f"St. Peter's {_ORDINAL_NAMES[ordinal]} Epistle General",
                    "Կաթ+ordinal read as Peter")
    if has("յակոբ") and not has("մարգարէ", "եսայ"):
        return "St. James General Epistle", None
    if has("յուդիթ"):
        return "Judith", None
    if has("յուդա"):
        return "St. Jude's General Epistle", None
    if has("պետ"):
        return f"St. Peter's {_ORDINAL_NAMES[ordinal or 1]} Epistle General", None
    for stems, book in _GOSPELS:
        if has(*stems):
            return book, None
    if has("կորն"):
        return f"St. Paul's {nth} Epistle to the Corinthians", no_ordinal
    if has("թես"):
        return f"St. Paul's {nth} Epistle to the Thessalonians", no_ordinal
    if has("տիմ"):
        return f"St. Paul's {nth} Epistle to Timothy", no_ordinal
    for stems, name in _PAULINE:
        if has(*stems):
            return f"St. Paul's Epistle to the {name}", None
    if has("տիտ"):
        return "St. Paul's Epistle to Titus", None
    for stems, book in _OLD_TESTAMENT:
        if has(*stems):
            return book, None
    if has("թագ"):              # «Թագաւորութեանց», the four books of Kingdoms
        return _KINGDOMS.get(ordinal, "? Kingdoms"), no_ordinal
    if has("մնաց"):
        return f"{ordinal or '?'} Chronicles", None
    if has("մակաբ"):
        return f"{ordinal or '?'} Maccabees", None
    for stems, book in _PROPHETS_AND_REST:
        if has(*stems):
            return book, None
    return None, "unresolved book"


@dataclass(frozen=True)
class Range:
    """A reading's verses, chapter.verse to chapter.verse; ``v2`` is None when the print
    gives no closing verse."""
    book: str
    ch: int
    v1: int
    ch2: int
    v2: int | None

    @property
    def ends_before_start(self) -> bool:
        """The closing verse comes before the first: «ԻԴ. 29 … վ. 23» (p518.014)."""
        return self.v2 is not None and (self.ch2, self.v2) < (self.ch, self.v1)

    def __str__(self) -> str:
        """In the engine's ``ReadingsList`` form: ``Luke 2.8-20``, ``Mark 8.27-9.13``,
        ``Luke 2.21`` (printed «Բ. 21 … վ. 21»)."""
        if self.v2 is None or (self.ch2, self.v2) == (self.ch, self.v1):
            return f"{self.book} {self.ch}.{self.v1}"
        end = f"{self.v2}" if self.ch2 == self.ch else f"{self.ch2}.{self.v2}"
        return f"{self.book} {self.ch}.{self.v1}-{end}"


_SERVED = re.compile(r"^(.*?) +(\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?$")


def parse(citation: str) -> Range | None:
    """A ``ReadingsList`` citation as a Range, or None for one of another shape (a
    composite such as ``Daniel 3.1-23, Azariah. 1-68``)."""
    m = _SERVED.match(re.sub(r"\s+", " ", citation.strip()))
    if not m:
        return None
    book, c1, v1, c2, v2 = m.groups()
    return Range(book, int(c1), int(v1), int(c2 or c1), int(v2 or v1))


@dataclass(frozen=True)
class PrintedCitation:
    """One citation as the print gives it, and as read."""
    line: str               # the line of the chapter numeral
    end_line: str           # the line of the closing verse's number (else ``line``)
    book_printed: str       # the words naming the book: «Ա. Կորն.»
    from_printed: str       # the chapter and first verse: «Բ. 8»
    to_printed: str         # the closing verse: «վ. 20»; "" if none is printed
    range: Range
    note: str | None        # a doubt in the reading: "no ordinal", ...
    incipit: str = ""       # the words between the first verse and «վ.» (the alignment's)
    explicit: str = ""      # the words after the closing verse, to the sentence's end

    @property
    def lines(self) -> str:
        """``p505.022``, or ``p505.022-023`` / ``p476.095-p477.001`` across lines."""
        if self.end_line == self.line:
            return self.line
        if self.end_line[:5] == self.line[:5]:
            return f"{self.line}-{self.end_line[5:]}"
        return f"{self.line}-{self.end_line}"


def _book_words(pt: PrintText, start: int) -> list[re.Match]:
    """The words, as matches in the text, before offset ``start`` in its own sentence."""
    lo = max(0, start - _LOOKBACK)
    stretch = pt.text[lo:start]
    cut = max(stretch.rfind("։"), stretch.rfind(":")) + 1
    return list(_WORD.finditer(pt.text, lo + cut, start))


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def extract(pt: PrintText) -> list[PrintedCitation]:
    """Every citation printed in the text, in book order."""
    text = pt.text
    anchors = []
    for m in _ANCHOR.finditer(text):
        words = _book_words(pt, m.start())
        if words and words[-1].group() == "վ":      # a closing verse in another chapter
            continue
        anchors.append((m, words[-_BOOK_WORDS:]))
    out = []
    for i, (m, words) in enumerate(anchors):
        book, note = resolve_book([w.group() for w in words])
        ch = armenian_number(m.group(1))
        if book is None or ch is None or ch > _MAX_CHAPTER:     # Ռ has no value here
            continue
        # The fewest closing words that still name the same book: «Ա. Կորն.», not
        # «Առաքեալն Ա. Կորն.».
        k = next(k for k in range(len(words) - 1, -1, -1)
                 if resolve_book([w.group() for w in words[k:]]) == (book, note))
        book_printed = _clean(text[words[k].start():m.start()])
        nxt = anchors[i + 1][0].start() if i + 1 < len(anchors) else len(text)
        seg_start = m.end()
        seg = text[seg_start:min(nxt, seg_start + _LOOKAHEAD)]
        end = _VERSE_END.search(seg)
        stop = seg.find("։")
        if end and stop != -1 and end.start() > stop:
            end = None                                  # past the citation's sentence
        if end and end.group(1) and armenian_number(end.group(1)) is None:
            end = None                                  # a closing chapter with no value
        if end:
            ch2 = armenian_number(end.group(1)) if end.group(1) else ch
            rng = Range(book, ch, int(m.group(2)), ch2, int(end.group(2)))
            end_line = pt.line_at(seg_start + end.end() - 1)
            to_printed = _clean(end.group())
            incipit = _clean(seg[:end.start()]).strip(" .")
            explicit = _clean(seg[end.end():].split("։")[0]).strip(" .")
        else:
            rng = Range(book, ch, int(m.group(2)), ch, None)
            end_line = pt.line_at(m.start())
            to_printed = incipit = explicit = ""
        out.append(PrintedCitation(
            line=pt.line_at(m.start()), end_line=end_line, book_printed=book_printed,
            from_printed=_clean(m.group()), to_printed=to_printed, range=rng, note=note,
            incipit=incipit, explicit=explicit))
    return out
