"""The Gospels the offices read outside the lectionary: the Sunday morning office's (#85,
#128), the Rest hour's and the Liturgy's Last Gospel.

The Ժամագիրք (the Book of Hours, Jerusalem, 1915; scans 179-452 of the same PDF as the
Տօնացոյց) prints two Gospels in the Sunday morning office that the Տօնացոյց mostly does
not cite:

- **the Myrrhbearers' Gospel** («Իւղաբերից աւետարան», p278.001-283.013), the burial and
  resurrection accounts of the four Evangelists, after the office's «Հարց». One is read a
  Sunday, chosen by the tone (inferred rule IR-29): ``Mode.Number % 4`` 1 John, 2 Luke,
  3 Mark, 0 Matthew. In Lent, from the Bun Barekendan through Palm Sunday, only its burial
  part is read (printed, p466.047-048, p471.047-049; Matthew's is 27.57-61, IR-30); at
  Easter and on the Sundays of the Fifty Days its resurrection part, or Matthew's in full
  (printed, p483.010-015; Pentecost included, IR-31). Luke's, John's and Mark's two parts
  are the Ժամագիրք's own paragraphs;
- **the Healing Gospel** («աւետարան բժշկութեան», p304.010-306.013), after Psalm 112, by the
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

Two more are read on every day they apply, whatever its weekday:

- **the Rest hour's Gospel**, John 12.24-26 («… որ ըստ Յովհաննու», no chapter given; the
  words, p443.027-041), printed in the Ժամագիրք's Rest office (Հանգստեան ժամ, p437.001,
  the last hour of the day, after the Peace office of p414). It is part of the hour's
  fixed order: no rubric governs it and none drops the hour, so it is served every day
  (``rest_hour``), the only item of a ``rest`` group, last in the day;
- **the Last Gospel of the Divine Liturgy**, John 1.1-14, which the Liturgy book reads at
  the end of every Liturgy (the 1915 PDF has no Liturgy book: Missakian, Boston 1960,
  p. 52-53; London 1908, pp. 109-110). It is served last in the day's Liturgy group: the
  ``lamplighting`` group, or else the ``midday`` group, where that group reads a Gospel
  (``LITURGY_SERVICES``; which days have a Liturgy is inferred rule IR-33, proposed), and
  not in ``last_gospel["withheld"]``, the Fifty Days, for which Catergian's Vienna text
  (1897, p. 719) names another Gospel by its first words only.

An entry carries ``ReadingsRefs``' keys (the 1895's numbering, ``printed``, ``ranges``,
``mid_verse``, ``alignment`` in the language's Bible), then ``id``, ``kind``
(``myrrhbearers``, ``healing``, ``rest_hour`` or ``last_gospel``), ``extent`` (``whole``,
``burial`` or ``resurrection``), ``source`` (the book that prints the passage:
``zhamagirk``, ``tonatsooyts`` for the Bun Barekendan's Matthew 27.57-61, or
``pataragamatoyts``, the Liturgy book, for the Last Gospel) and ``text_lines`` (where it is
printed: line ids of the 1915 PDF, the Ժամագիրք's being the research OCR's and liable to
move by a line or two; for the Liturgy book, which is not in that PDF, an edition's
prefix and its pages, ``B1960:p52-53``).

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
         "printed", "kind", "ranges", "mid_verse", "alignment",
         "id", "extent", "source", "text_lines")

# The Myrrhbearers' Gospel's form by the Sunday's distance from Easter: the burial part
# from the Bun Barekendan (Easter-49) through Palm Sunday (Easter-7); the resurrection part
# (Matthew's in full) from Easter through Pentecost (Easter+49); else the whole.
LENT = (-49, -7)
FIFTY_DAYS = (0, 49)

# The services that hold a day's Liturgy, in the order they are looked for (inferred rule
# IR-33): the Ճրագալոյց, whose «Ճաշու ժամամուտ» opens its Liturgy (p480.070; January 5
# and Great Saturday), then the Midday office, whose readings on a day with a Liturgy are
# the Liturgy's. Either holds the Liturgy only where it reads a Gospel.
LITURGY_SERVICES = ("lamplighting", "midday")


@dataclass(frozen=True)
class Placement:
    id: str                 # an entry id of office_gospels.json
    basis: str              # as ``Services[].items[].basis``: "inferred" or "rubric"
    where: str              # "first" (head of its group) or "last" (its end)
    after: str | None = None    # "first" only: the printed citation of the morning
                                # reading it follows, where the print reads one before it
    service: str = "morning"    # the group: a service id, or "liturgy" for the day's
                                # Liturgy group (LITURGY_SERVICES)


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
        # {"id", "basis"}: the Rest hour's Gospel, read every day.
        self.rest_hour: dict = data.get("rest_hour", {})
        # {"id", "basis", "withheld": [first, last]}: the Last Gospel, read at the end of
        # each Liturgy but on the days ``withheld`` from Easter.
        self.last_gospel: dict = data.get("last_gospel", {})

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
        out = {**e, "id": gospel_id, "alignment": (e.get("alignment") or {}).get(language)}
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
            found.append(Placement(myrrh, "inferred", "first", after))
        healing = self.healing.get(tone)
        gospel = any(k == "gospel" and c != own for c, k in morning)
        if healing and not gospel and not (self.yields_to & set(ids)):
            found.append(Placement(healing, "rubric", "last"))
        return found

    def for_every_day(self, date: datetime.date, easter: datetime.date,
                      liturgy: bool) -> list:
        """The :class:`Placement` s of the Gospels read whatever the weekday: the Last
        Gospel, at the end of the day's Liturgy where it has one (``liturgy``) and the day
        is not ``withheld``, then the Rest hour's, at the end of the day (a ``rest``
        group)."""
        found = []
        last = self.last_gospel
        if last and liturgy:
            first, end = last["withheld"]
            if not first <= (date - easter).days <= end:
                found.append(Placement(last["id"], last["basis"], "last",
                                       service="liturgy"))
        if self.rest_hour:
            found.append(Placement(self.rest_hour["id"], self.rest_hour["basis"], "last",
                                   service="rest"))
        return found
