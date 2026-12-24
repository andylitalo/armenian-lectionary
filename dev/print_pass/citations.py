"""Every scripture citation printed in the Տօնացոյց, read from the joined text.

A citation is an Armenian-numeral chapter and an Arabic verse after a book abbreviation
(«Ղուկ. Բ. 8»), usually followed by its incipit, «վ.» and the closing verse, then the
explicit (the reading's last words). The book is resolved from the last few words before
the chapter, after the heading «Աւետարան» where one stands among them; a book named in
prose may carry the object prefix «զ» («զԴանիէլի գիրքն»), and «զմնացորդ աւետարանն» ("the
rest of the Gospel") reads on in the book of the citation before. The closing verse is
searched to the next citation and the sentence's «։», unless the «։» stands right before
«վ.». The print's one-offs are stated in ``END_PAST_STOP``, ``UNNUMBERED``,
``BOOK_AS_MEANT`` and ``END_IN_WORDS``. Ported from the 2026-12-10 print pass
(versification ledger §9).
"""
from __future__ import annotations

import bisect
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
# Up to two periods between them: the OCR doubles one at p494.022, «ԻԷ.. 36».
_ANCHOR = re.compile(rf"(?<![{_LETTER}])([{NUMERALS}]{{1,3}})\s*\.{{0,2}}\s*(\d{{1,3}})"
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


# The stems read through the object prefix «զ» as well: the books the print names in prose.
_PROSE_PREFIXED = ("դան",)
_GOSPEL_BOOKS = {book for _, book in _GOSPELS} - {"Acts of the Apostles"}


def resolve_book(words: list[str]) -> tuple[str | None, str | None]:
    """The engine's English name for the book the words before a chapter name, and a note
    where the reading is doubtful. (None, note) when no book is named."""
    lower = [w.lower() for w in words]
    ordinals = [_ORDINAL_WORDS[w] for w in lower if w in _ORDINAL_WORDS]
    ordinal = ordinals[-1] if ordinals else None
    no_ordinal = None if ordinal else "no ordinal"
    nth = _ORDINAL_NAMES.get(ordinal, "?")

    def has(*stems):
        # Daniel, named in prose, carries the object prefix «զ»: «զԴանիէլի գիրքն» (p480.059),
        # «զԴանիելին» (p550.066). No other book is read through the prefix.
        return any(w.startswith(s) or (s in _PROSE_PREFIXED and w[:1] == "զ"
                                       and w[1:].startswith(s))
                   for w in lower for s in stems)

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
    book_printed: str       # the words naming the book: «Ա. Կորն.»; in prose, the words
                            # that name it: «զԴանիէլի», «զմնացորդ աւետարանն»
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


# A Gospel read on from a citation before it, with no book named: «զմնացորդ աւետարանն
# կարդասցեն, Բ. 15» ("let them read the rest of the Gospel", p457.022, p459.053). The book is
# the one of the citation before.
_REST_OF = re.compile(r"^զ?մնացորդ$")
_GOSPEL_WORD = "աւետարան"

# The print's one-offs, each checked against the line (``tests/test_print_pass.py``).
# A closing verse that stands past a «։» inside the reading, other than right before «վ.»:
# the line of the chapter -> why.
END_PAST_STOP = {
    "p480.060": "a rubric on singing the canticle stands inside the reading, before «վ. 90»",
}
# A citation with no chapter and no first verse: the line of the book's name -> (the book as
# printed, the book, chapter and first verse the incipit gives, why).
UNNUMBERED = {
    "p459.086": ("ա. Տիմ.", "St. Paul's First Epistle to Timothy", 1, 1,
                 "no chapter or first verse printed; the incipit «Պօղոս առաքեալ» is 1:1"),
}
# A book printed under another's name: the line of the chapter -> (the book meant, why).
BOOK_AS_MEANT = {
    "p469.008": ("Baruch", "printed «Երեմ.»: the print heads Baruch under Jeremiah "
                           "(«Երեմ. Բարուք.», p472.008); the incipit «Քաջալերեցարուք» is "
                           "Baruch 4:21"),
}
# A closing verse given in words, not by number: the line of the chapter -> (its chapter,
# its verse, the words that give it, the reading's last words among them, why).
END_IN_WORDS = {
    "p459.048": (2, 14, "մինչ գայ յայն տեղին զոր ասէ՝ Փառք ՚ի բարձունս Աստուծոյ",
                 "Փառք ՚ի բարձունս Աստուծոյ",
                 "the end is given in words: «Փառք ՚ի բարձունս Աստուծոյ» opens 2:14"),
}


def _after_heading(words: list[re.Match]) -> list[re.Match]:
    """The words after the reading's heading «Աւետարան», where one stands among them: the
    words before it belong to the Alleluia («Կարապետն յովհաննէս. Աւետարան Մատթ.»,
    p458.088)."""
    last = max((i for i, w in enumerate(words)
                if w.group().lower().startswith(_GOSPEL_WORD)), default=-1)
    return words[last + 1:]


def _rest_of_gospel(words: list[re.Match]) -> tuple[re.Match, re.Match] | None:
    """The words «զմնացորդ աւետարանն» among ``words``, else None."""
    for a, b in zip(words, words[1:]):
        if _REST_OF.match(a.group().lower()) and b.group().lower().startswith(_GOSPEL_WORD):
            return a, b
    return None


def _closing(seg: str, line: str) -> re.Match | None:
    """The closing verse in ``seg``, the text after the first verse up to the next citation:
    «վ. 20», «վ. Գ. 5». A «։» ends the citation's sentence, so a «վ.» past one is another
    reading's, unless the «։» stands right before it («Եւ յաւուրն երրորդի։ վ. 11»,
    p459.089) or ``END_PAST_STOP`` names the line."""
    end = _VERSE_END.search(seg)
    if end is None:
        return None
    stop = seg.find("։")
    if (stop != -1 and end.start() > stop and line not in END_PAST_STOP
            and not (seg.count("։", 0, end.start()) == 1
                     and not seg[stop + 1:end.start()].strip())):
        return None                                     # past the citation's sentence
    if end.group(1) and armenian_number(end.group(1)) is None:
        return None                                     # a closing chapter with no value
    return end


def _unnumbered(pt: PrintText) -> list[tuple[int, str, str, str, int, int]]:
    """``UNNUMBERED``'s citations: (offset of the book's name, line, book as printed, book,
    chapter, first verse)."""
    out = []
    for line, (printed, book, ch, v1, _why) in UNNUMBERED.items():
        if line not in pt.line_ids:
            continue
        lo = pt.start_of(line)
        at = pt.text.find(printed, lo, lo + 120)
        if at == -1:
            raise ValueError(f"{line}: «{printed}» is not on the line")
        out.append((at, line, printed, book, ch, v1))
    return out


def extract(pt: PrintText) -> list[PrintedCitation]:
    """Every citation printed in the text, in book order."""
    text = pt.text
    anchors = []
    for m in _ANCHOR.finditer(text):
        words = _book_words(pt, m.start())
        if words and words[-1].group() == "վ":      # a closing verse in another chapter
            continue
        anchors.append((m, words))
    starts = sorted([m.start() for m, _ in anchors]
                    + [u[0] for u in _unnumbered(pt)])
    found: list[tuple[int, PrintedCitation]] = []

    def next_start(offset: int) -> int:
        i = bisect.bisect_right(starts, offset)
        return starts[i] if i < len(starts) else len(text)

    def cite(offset, line, book_printed, from_printed, seg_start, book, ch, v1, note):
        seg = text[seg_start:min(next_start(offset), seg_start + _LOOKAHEAD)]
        incipit = explicit = to_printed = ""
        end_line, v2, ch2 = line, None, ch
        words_end = END_IN_WORDS.get(line)
        end = None if words_end else _closing(seg, line)
        if words_end:
            ch2, v2, said, last, why = words_end
            at = seg.find(said)
            if at == -1 or last not in said:
                raise ValueError(f"{line}: the closing words are not in the citation")
            note = "; ".join(n for n in (note, why) if n)
            end_line = pt.line_at(seg_start + at + len(said) - 1)
            to_printed, explicit = said, last
            incipit = _clean(seg[:at]).strip(" .")
        elif end:
            ch2 = armenian_number(end.group(1)) if end.group(1) else ch
            v2 = int(end.group(2))
            end_line = pt.line_at(seg_start + end.end() - 1)
            to_printed = _clean(end.group())
            # The incipit stops at a «։» inside the reading (``END_PAST_STOP``).
            head = seg[:end.start()].split("։")[0] if line in END_PAST_STOP else seg[:end.start()]
            incipit = _clean(head).strip(" .։")
            explicit = _clean(seg[end.end():].split("։")[0]).strip(" .")
        found.append((offset, PrintedCitation(
            line=line, end_line=end_line, book_printed=book_printed,
            from_printed=from_printed, to_printed=to_printed,
            range=Range(book, ch, v1, ch2, v2), note=note, incipit=incipit,
            explicit=explicit)))

    last_gospel = None
    for m, all_words in anchors:
        line = pt.line_at(m.start())
        words = _after_heading(all_words)[-_BOOK_WORDS:]
        book, note = resolve_book([w.group() for w in words])
        ch = armenian_number(m.group(1))
        if ch is None or ch > _MAX_CHAPTER:              # Ռ has no value here
            continue
        rest = _rest_of_gospel(all_words[-_BOOK_WORDS:])
        if rest:
            if last_gospel is None:                      # no Gospel before it to read on
                continue
            book, note = last_gospel, "the Gospel read on from the citation before"
            book_printed = _clean(text[rest[0].start():rest[1].end()])
        elif book is None:
            continue
        else:
            # The fewest closing words that still name the same book: «Ա. Կորն.», not
            # «Առաքեալն Ա. Կորն.». A book named in prose is the word that names it.
            k = next(k for k in range(len(words) - 1, -1, -1)
                     if resolve_book([w.group() for w in words[k:]]) == (book, note))
            book_printed = (words[k].group() if words[k].group()[:1] == "զ"
                            else _clean(text[words[k].start():m.start()]))
        if line in BOOK_AS_MEANT:
            book, why = BOOK_AS_MEANT[line]
            note = "; ".join(n for n in (note, why) if n)
        if book in _GOSPEL_BOOKS:
            last_gospel = book
        cite(m.start(), line, book_printed, _clean(m.group()), m.end(), book, ch,
             int(m.group(2)), note)
    for at, line, printed, book, ch, v1 in _unnumbered(pt):
        cite(at, line, printed, "", at + len(printed), book, ch, v1, UNNUMBERED[line][4])
    return [pc for _, pc in sorted(found, key=lambda f: f[0])]
