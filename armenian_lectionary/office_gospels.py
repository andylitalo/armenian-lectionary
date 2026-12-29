"""The Gospels the Sunday morning office reads outside the Liturgy (#85, #128).

The Ժամագիրք (the Book of Hours, Jerusalem, 1915; scans 179-452 of the same PDF as the
Տօնացոյց) prints two Gospels in the Sunday morning office that the Տօնացոյց mostly does
not cite:

- **the Myrrhbearers' Gospel** («Իւղաբերից աւետարան», p278.001-p283.013), the burial and
  resurrection accounts of the four Evangelists, after the office's «Հարց». One is read a
  Sunday, chosen by the tone (inferred rule IR-29): ``Mode.Number % 4`` 1 John, 2 Luke,
  3 Mark, 0 Matthew. In Lent, from the Bun Barekendan through Palm Sunday, only its burial
  part is read (printed, p466.047-048, p471.047-049; Matthew's is 27.57-61, IR-30); at
  Easter and on the Sundays of the Fifty Days its resurrection part, or Matthew's in full
  (printed, p483.010-015; Pentecost included, IR-31). Luke's, John's and Mark's two parts
  are the Ժամագիրք's own paragraphs;
- **the Healing Gospel** («աւետարան բժշկութեան», p304.010-p306.013), after Psalm 112, by the
  tone labels printed beside each of the four, with the same key. On the dominical feasts
  the day's own readings are read instead (printed, p304.010-012; the feasts, p232.064-070).
  That it also gives way to any morning Gospel the Տօնացոյց prints for the day, and on the
  feasts of the Cross (p216.010), is inferred rule IR-32.

They are never entries of ``ReadingsList`` or ``ReadingsRefs``, which bahk persists entry by
entry. The engine serves them as a top-level ``OfficeGospels`` list and, at the head of the
day's ``morning`` group (the Myrrhbearers'; after the day's first morning Gospel on January
5 and 6, as printed, and on January 13, which runs in January 6's order:
``myrrhbearers_after``) or at its end (the Healing), an item ``{type:
"office_gospel", index, part, basis}``. Where the Տօնացոյց cites the day's Myrrhbearers'
Gospel itself (Easter's John 20.1-18, the Bun Barekendan's Matthew 27.57-61), it is the
day's reading already and no ``office_gospel`` is added.

An entry carries ``ReadingsRefs``' keys (the 1895's numbering, ``printed``, ``ranges``,
``mid_verse``, ``alignment`` in the language's Bible), then ``id``, ``kind``
(``myrrhbearers`` or ``healing``), ``extent`` (``whole``, ``burial`` or ``resurrection``),
``source`` (the book that prints the passage: ``zhamagirk``, or ``tonatsooyts`` for the
Bun Barekendan's Matthew 27.57-61) and ``text_lines`` (where the 1915 PDF prints it, by line
id; the Ժամագիրք's ids are the research OCR's and may move by a line or two).

The data are the projection of the reviewed register ``docs/sources/office-gospels.tsv``,
written by ``python -m dev.print_pass.office_gospels``. The file degrades to empty if
absent: no day then serves one.
"""
from __future__ import annotations

import datetime
import json
import os
from dataclasses import dataclass
from typing import Iterable

OFFICE_GOSPELS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "data", "office_gospels.json")

# The keys of a served entry, in order: ReadingsRefs' keys, then the five of its own.
_KEYS = ("book", "start_chapter", "start_verse", "end_chapter", "end_verse", "citation",
         "printed", "correction", "kind", "ranges", "mid_verse", "alignment",
         "id", "extent", "source", "text_lines")

# The Myrrhbearers' Gospel's form by the Sunday's distance from Easter: the burial part
# from the Bun Barekendan (Easter-49) through Palm Sunday (Easter-7); the resurrection part
# (Matthew's in full) from Easter through Pentecost (Easter+49); else the whole.
LENT = (-49, -7)
FIFTY_DAYS = (0, 49)


@dataclass(frozen=True)
class Placement:
    id: str                 # an entry id of office_gospels.json
    basis: str              # as ``Services[].items[].basis``: "inferred" or "rubric"
    where: str              # "first" (head of the morning group) or "last" (its end)
    after: str | None = None    # "first" only: the printed citation of the morning
                                # reading it follows, where the print reads one before it
    rules: tuple | None = None  # the inferred rules the item rests on (#81)
    lines: tuple | None = None  # its text_lines, then the line that sets its slot (#81)


# Pentecost, Easter+49: the one day inferred rule IR-31 decides (the Fifty Days' form of
# the Myrrhbearers' Gospel), added to its item by date, not from its row (#81).
PENTECOST = 49
IR31 = "IR-31"


def form(offset: int) -> str:
    """The Myrrhbearers' Gospel's form on a Sunday ``offset`` days from Easter."""
    if LENT[0] <= offset <= LENT[1]:
        return "burial"
    if FIFTY_DAYS[0] <= offset <= FIFTY_DAYS[1]:
        return "resurrection"
    return "whole"


class OfficeGospels:
    """The entries by id, the choice of each by form and tone class, and the observance ids
    the Healing Gospel gives way to. Never written in place."""

    def __init__(self, data: dict | None = None):
        data = data or {}
        self.entries: dict[str, dict] = data.get("gospels", {})
        self.myrrhbearers: dict[str, dict[int, str]] = {
            f: {int(k): v for k, v in by.items()}
            for f, by in data.get("myrrhbearers", {}).items()}
        self.healing: dict[int, str] = {int(k): v for k, v in data.get("healing", {}).items()}
        self.yields_to: frozenset = frozenset(data.get("healing_yields_to", ()))
        # {observance id: the printed citation the Myrrhbearers' Gospel follows}
        self.myrrhbearers_after: dict[str, str] = data.get("myrrhbearers_after", {})
        # #81: the days the Healing Gospel gives way to by inferred rule IR-32 (the Cross
        # feasts; the dominical feasts' giving way is printed), each entry's served rules,
        # and the line that sets each kind's slot.
        self.yields_by_ir32: frozenset = frozenset(data.get("healing_yields_by_ir32", ()))
        self.item_rules: dict | None = data.get("item_rules")
        self.slot_lines: dict = data.get("slot_lines", {})

    @classmethod
    def load(cls, path: str = OFFICE_GOSPELS_PATH) -> "OfficeGospels":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __len__(self) -> int:
        return len(self.entries)

    def item(self, gospel_id: str, language: str) -> dict:
        """The ``OfficeGospels`` entry of ``gospel_id``, its ``alignment`` in ``language``'s
        numbering (``en``: the KJV's, ``hy``: Nor Ejmiatsin's)."""
        e = self.entries[gospel_id]
        # No office Gospel's number is corrected: ``correction`` is always None (#81).
        out = {**e, "id": gospel_id, "correction": None,
               "alignment": (e.get("alignment") or {}).get(language)}
        return {k: out[k] for k in _KEYS}

    def for_sunday(self, date: datetime.date, easter: datetime.date, mode_number: int,
                   observance_ids: Iterable[str], morning: Iterable[tuple]) -> list:
        """The :class:`Placement` s of a day: none but on a Sunday.

        ``mode_number`` is the day's ``Mode["Number"]``, ``easter`` the Easter of
        ``date``'s year, and ``morning`` the day's ``morning`` readings as ``(printed
        citation, ReadingsRefs kind)``. The Myrrhbearers' Gospel is left out where the
        Տօնացոյց reads it in the morning already (its citation is there); the Healing
        Gospel where the morning reads another Gospel, or the day is one of
        ``yields_to``. The Myrrhbearers' Gospel heads the morning but where the print reads
        it after one of the day's morning readings (``myrrhbearers_after``)."""
        if date.weekday() != 6 or not self.entries:
            return []
        tone = mode_number % 4
        ids = list(observance_ids)
        morning = list(morning)
        cited = {c for c, _ in morning}
        found = []
        myrrh = self.myrrhbearers.get(form((date - easter).days), {}).get(tone)
        own = self.entries[myrrh]["printed"] if myrrh else None
        if myrrh and own not in cited:
            after = next((self.myrrhbearers_after[i] for i in ids
                          if i in self.myrrhbearers_after
                          and self.myrrhbearers_after[i] in cited), None)
            extra = (IR31,) if (date - easter).days == PENTECOST else ()
            found.append(Placement(myrrh, "inferred", "first", after,
                                   *self._keys(myrrh, "myrrhbearers", extra)))
        healing = self.healing.get(tone)
        if healing and not self._healing_yields(own, ids, morning):
            found.append(Placement(healing, "rubric", "last",
                                   None, *self._keys(healing, "healing")))
        return found

    def _healing_yields(self, own, ids, morning) -> bool:
        gospel = any(k == "gospel" and c != own for c, k in morning)
        return gospel or bool(self.yields_to & set(ids))

    def _keys(self, gospel_id: str, kind: str, extra: tuple = ()) -> tuple:
        """An item's ``(rules, lines)`` (#81), ``(None, None)`` in data without them."""
        if self.item_rules is None:
            return None, None
        lines = (*self.entries[gospel_id]["text_lines"], self.slot_lines.get(kind))
        return (tuple(dict.fromkeys((*self.item_rules.get(gospel_id, ()), *extra))),
                tuple(x for x in lines if x))

    def withheld_by_ir32(self, date: datetime.date, easter: datetime.date,
                         mode_number: int, observance_ids: Iterable[str],
                         morning: Iterable[tuple]) -> tuple | None:
        """``(id, why)``: the Healing Gospel inferred rule IR-32 withholds on a Sunday, and
        ``"cross"`` where it gives way to a Cross feast or ``"gospel"`` where it gives way
        to a morning Gospel of the day; None on any other day, where it is read, and where
        it gives way to a dominical feast, which is printed (p304.010-012). Arguments as
        :meth:`for_sunday`'s."""
        if date.weekday() != 6 or not self.entries:
            return None
        ids = set(observance_ids)
        healing = self.healing.get(mode_number % 4)
        if not healing or ids & (self.yields_to - self.yields_by_ir32):
            return None
        myrrh = self.myrrhbearers.get(form((date - easter).days), {}).get(mode_number % 4)
        own = self.entries[myrrh]["printed"] if myrrh else None
        if ids & self.yields_by_ir32:
            return healing, "cross"
        return (healing, "gospel") if self._healing_yields(own, ids, list(morning)) else None
