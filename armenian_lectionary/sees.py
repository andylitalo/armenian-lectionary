"""A see's calendar: the ``see`` parameter (3.1.0, issue #171).

A parish reads its see's yearly Օրացոյց, not the Տօնացոյց directly. Under ``see``, in a
year whose Օրացոյց we hold, the day follows what that calendar lists for it: its Liturgy
readings (the ``midday`` group) and its fast mark. A year we do not hold is read from the
see's held edition of the same **year type** (Gregorian Easter MM-DD and leap year,
``engine._year_type``; not the taregir, which is Julian), the nearest such edition by year,
a tie to the more recent. A year whose type no held edition covers is ``not-held``, and the
default is served. The design and its decisions are ``docs/sources/traditions-design.md``.

What a calendar lists is the register ``docs/sources/oratsoyts-serve.tsv``, drafted by
``python dev/oratsoyts_serve.py --draft`` from the maintainer's copies of the calendars and
the class record ``docs/verification/oratsoyts-classes.tsv``; it holds citations, classes,
fast marks and PDF pages, never the publishers' text. ``data/see_overrides.json`` is its
projection. This module reads it and says, for a see and a date, which edition the day is
read from and what that edition lists; ``engine._serve_see`` applies it. In a thin checkout
there is no projection: a ``see`` is still accepted, and every day is ``not-held``.

An edition may have a **supplement**: another of the see's lists for the same year, read on
the days the edition prints no readings. The Etchmiadzin 2020 Տօնացանկ
(``etchmiadzin-2020-tonatsank``, code ``T20``) lists every day's readings, weekdays
included; Etchmiadzin's Օրացոյց prints the Liturgy's on 121 days of 2020, and the
Տօնացանկ serves the other days it lists (its ``fills``: ``silent``), in 2020 and in the
years projected from it (its ``projects``), but for the days in its ``skip``. The fast
marks stay the edition's own, which prints every day's heading
(``docs/verification/tonatsank-etchmiadzin-2020.md``).

Only ``etchmiadzin`` is served in 3.1.0. ``antelias`` (alias ``cilicia``) and
``constantinople`` come from the same build after it, and ``jerusalem`` is reserved (it
keeps the Julian calendar); each is refused until its data ships.
"""
from __future__ import annotations

import datetime
import json
import os
from dataclasses import dataclass
from typing import Optional

SEE_OVERRIDES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data",
                                  "see_overrides.json")

# The sees ``see`` accepts, and the values reserved for a later release.
SUPPORTED_SEES = ("etchmiadzin",)
RESERVED_SEES = ("antelias", "constantinople", "jerusalem")
SEE_ALIASES = {"cilicia": "antelias"}

# The classes of a reading that is what the calendar means, not what it prints.
MISPRINT_CLASSES = ("oratsoyts-misprint", "tonatsooyts-misprint")

# The register's reading classes that change what is served (``numbering`` does not).
CHANGE_CLASSES = ("practice", "question", *MISPRINT_CLASSES)


def canonical_see(see: Optional[str]) -> Optional[str]:
    """``see`` as served (an alias resolved), or ``ValueError`` for a value not served."""
    if see is None:
        return None
    name = SEE_ALIASES.get(see, see)
    if name in SUPPORTED_SEES:
        return name
    if name in RESERVED_SEES:
        raise ValueError(f"see {see!r} is not served yet; supported: "
                         f"{', '.join(SUPPORTED_SEES)}")
    raise ValueError(f"unsupported see {see!r}; expected one of {', '.join(SUPPORTED_SEES)}")


@dataclass(frozen=True)
class Item:
    """One citation of a calendar's Liturgy list, as the register resolves it.

    ``cited`` is the calendar's citation as the checker reads it (English heads);
    ``serve`` the citation served (NKJV heads, the print's form), ``None`` where the
    calendar's citation stands for nothing that can be served (a misprint whose meant
    reading the record does not give, or a piece of a reading already listed); ``default``
    the default's citation this one is or replaces, ``None`` for a reading the default does
    not serve; ``klass`` its class (``""`` for an exact match)."""
    cited: str
    serve: Optional[str]
    default: Optional[str]
    klass: str


@dataclass(frozen=True)
class Day:
    """What a held edition lists for one date: its Liturgy readings (``items``, in order;
    ``()`` where only its fast mark changes anything), whether a rubric is printed beside
    them (then nothing is dropped), and the default's fast observances it does not mark."""
    items: tuple = ()
    rubric: bool = False
    unmark: tuple = ()

    @property
    def unresolved(self) -> bool:
        """A misprint the record gives no meant reading for: the default is served."""
        return any(i.serve is None and i.klass in MISPRINT_CLASSES for i in self.items)


@dataclass(frozen=True)
class Reading:
    """Where a day is read from under a see.

    ``status`` is ``held`` (the edition is the date's own year), ``projected`` (the
    edition of the date's year type) or ``not-held``. ``edition`` is the served edition id
    (``etchmiadzin-2027``; a supplement's on a day it serves, ``etchmiadzin-2020-tonatsank``),
    ``prefix`` its line-id prefix (``E2027``, ``T2020``), ``code`` its register code
    (``E27``, ``T20``), ``date`` the date the edition printed (the requested date re-dated
    by MM-DD), ``page`` its PDF page, ``printed`` whether it prints readings that day,
    ``day`` its register entry (``None`` where it changes nothing), ``book`` what the
    edition is (``Օրացոյց``, ``Տօնացանկ``), ``errata`` where its own slips are written
    up (``None``: ``oratsoyts-errata.md``'s section for the see and year) and ``of``, for a
    supplement, the edition it supplements. A supplement's day never carries a fast change
    (``dev/oratsoyts_serve.projection`` refuses one), so the entry it names is always the
    one the day's changes rest on."""
    see: str
    status: str
    edition: Optional[str] = None
    code: Optional[str] = None
    prefix: Optional[str] = None
    date: Optional[datetime.date] = None
    page: Optional[int] = None
    printed: bool = False
    readings: bool = False
    day: Optional[Day] = None
    book: str = "Օրացոյց"
    errata: Optional[str] = None
    of: Optional[str] = None

    @property
    def line(self) -> Optional[str]:
        """The calendar page as a line id: ``E2027:p22``."""
        return f"{self.prefix}:p{self.page}" if self.prefix and self.page else None


def type_key(year_type) -> str:
    """``("03-28", False)`` -> ``"03-28"``; a leap year ``"03-31 leap"``."""
    md, leap = year_type
    return f"{md} leap" if leap else md


class SeeCalendars:
    """The projection, by see. Never written in place."""

    def __init__(self, data: Optional[dict] = None):
        self.sees: dict = (data or {}).get("sees", {})
        self._days, self._printed = {}, {}
        self._supplements: dict = {}          # edition id -> its supplements' ids
        for see, s in self.sees.items():
            for eid, ed in s["editions"].items():
                if ed.get("of"):
                    self._supplements.setdefault(ed["of"], []).append(eid)
                self._printed[eid] = frozenset(ed["printed"])
                self._days[eid] = {
                    md: Day(items=tuple(Item(*i) for i in day.get("items", ())),
                            rubric=bool(day.get("rubric")),
                            unmark=tuple(day.get("unmark", ())))
                    for md, day in ed.get("days", {}).items()}

    @classmethod
    def load(cls, path: str = SEE_OVERRIDES_PATH) -> "SeeCalendars":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __bool__(self) -> bool:
        return bool(self.sees)

    def edition_for(self, see: str, year: int, year_type) -> tuple:
        """``(status, edition id)`` for ``year``: the year's own edition (``held``), else
        the nearest held edition with readings of its year type (``projected``; a tie to
        the more recent), else ``("not-held", None)``."""
        s = self.sees.get(see)
        if not s:
            return "not-held", None
        own = next((eid for eid, ed in s["editions"].items()
                    if ed["year"] == year and not ed.get("of")), None)
        if own is not None:
            return "held", own
        found = s.get("types", {}).get(type_key(year_type), ())
        if not found:
            return "not-held", None
        best = min(found, key=lambda eid: (abs(s["editions"][eid]["year"] - year),
                                           -s["editions"][eid]["year"]))
        return "projected", best

    def supplement_for(self, see: str, eid: str, md: str, status: str) -> Optional[str]:
        """The supplement of edition ``eid`` that serves ``md``, or None: one that prints
        readings on ``md`` where ``eid`` prints none (``fills`` ``silent``) or on every day
        it prints them (``all``), not in its ``skip``, and in a projected year only if it
        ``projects``."""
        for sid in self._supplements.get(eid, ()):
            sup = self.sees[see]["editions"][sid]
            if (md in self._printed[sid] and md not in sup.get("skip", ())
                    and (sup["fills"] == "all" or md not in self._printed[eid])
                    and (status == "held" or sup["projects"])):
                return sid
        return None

    def read(self, see: str, date: datetime.date, year_type) -> Reading:
        """Where ``date`` is read from under ``see``: the edition of its year, or the
        supplement serving the date (its readings, with the edition's fast marks)."""
        status, eid = self.edition_for(see, date.year, year_type)
        if eid is None:
            return Reading(see, status)
        md = f"{date.month:02d}-{date.day:02d}"
        day = self._days[eid].get(md)
        sid = self.supplement_for(see, eid, md, status)
        if sid is not None:
            own = self._days[sid].get(md)
            unmark = day.unmark if day else ()
            day = (Day(items=own.items if own else (), rubric=bool(own and own.rubric),
                       unmark=unmark) if own or unmark else None)
            eid = sid
        ed = self.sees[see]["editions"][eid]
        page = None
        for first, p in ed["pages"]:
            if first > md:
                break
            page = p
        return Reading(see, status, eid, ed["code"], ed["prefix"],
                       datetime.date(ed["year"], date.month, date.day), page,
                       md in self._printed[eid], bool(ed["printed"]), day,
                       ed.get("book", "Օրացոյց"), ed.get("errata"), ed.get("of"))
