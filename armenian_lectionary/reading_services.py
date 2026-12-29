"""Which service of the day each reading is read in, as the printed Տօնացոյց says (#80).

The Տօնացոյց (Jerusalem, 1915) prints a day's readings under its offices: the morning
office, the Midday office (Ճաշու: the third, sixth and ninth hours said together, then the
day's readings, the Liturgy's on a day with a Liturgy), the evening office, and rites of
their own (the Blessing of Water, the Washing of Feet, the Ճրագալոյց). Inside a service it names parts with readings
of their own (a procession, the Andastan, a requiem, the Eastertide dismissal), and for some
gatherings the hour. ``ReadingServices.entries`` gives each reading a day serves that
``service``, ``part`` and ``hour``, and lists again, in the book's place, a reading the book
has read twice in the day («… առաւօտեանն է», "… is the morning's") or prints twice where
the source serves it once. :func:`groups` gathers the entries by service, which is the
shape of the engine's ``Services`` field.

The data are the projection of the reviewed register ``docs/sources/reading-services.tsv``
(one row per printed reading, its line as evidence), written by
``python -m dev.print_pass.services``. A rule is keyed by the served citation. Where one
citation is read in different services on different days, a rule names the observance ids
that pick its day (``any``: one of them; ``all``: every one; ``none``: not one), and
``nth`` the occurrence
where a day reads it twice; the rule with neither is the default. ``extras`` are the
readings listed again, each after a reading of the day (``after``: citation and occurrence)
or before them all; one marked ``last`` only where that reading is the day's last (the
days of inferred rule IR-26, whose ids are also a day's that reads more after it).
``psalms`` (3.1.0) are the psalms sung in a service, each a ``psalm_cues.json`` entry
(``psalm``) sung ``before`` or ``after`` (``where``) one of the day's entries (``at``: its
citation and its occurrence among the day's entries), picked out by the same conditions
(:meth:`ReadingServices.psalms_for`).

The ids are the catalog's (``observance_catalog.json``), the service and part ids
``service_catalog.json``'s. Both files degrade to empty if absent: every reading then has
no service.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Iterable, Sequence

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
READING_SERVICES_PATH = os.path.join(_DATA, "reading_services.json")
SERVICE_CATALOG_PATH = os.path.join(_DATA, "service_catalog.json")


@dataclass(frozen=True)
class Assignment:
    service: str            # a service id of service_catalog.json
    part: str | None        # a part id, or None
    hour: int | None        # the hour the book gathers the service at, or None
    basis: str | None = None  # what sets the service: "rubric" (a service word or a
    #                           stated gathering), "office_items" (morning-office items before
    #                           the reading, no service word), "default" (no rubric: the
    #                           Liturgy's readings), "reread" (a rubric reading it again)
    #                           or "inferred" (an inferred rule moves it from the service
    #                           its printed row gives it, IR-16, services.ir16; gives it
    #                           one no printed row gives it, IR-17; or reads it again,
    #                           IR-26)
    # Since 3.1.0 (#81): the inferred rules the item rests on, and the print's lines it
    # rests on (``Services[].items[].rules`` and ``lines``); ``None`` in data without them.
    rules: tuple | None = None
    lines: tuple | None = None
    # The correction of the print's number of the reading, on its own printed row:
    # ``ReadingsRefs[i].correction`` (``{how, status, as_printed, lines, ref}``), or None.
    correction: dict | None = field(default=None, compare=False)


@dataclass(frozen=True)
class PsalmPlacement:
    psalm: str              # an entry id of psalm_cues.json
    service: str
    part: str | None
    basis: str              # "rubric", "office_items", "default" or "reread"
    entry: int              # the place in ``entries`` of the entry it is sung next to
    where: str              # "before" or "after" it
    rules: tuple | None = None   # as ``Assignment.rules`` (#81)
    lines: tuple | None = None   # as ``Assignment.lines`` (#81)


@dataclass(frozen=True)
class Entry:
    index: int              # the reading's place in the day's list
    citation: str
    assignment: Assignment | None
    again: bool = False     # a place the reading is read again, not its own printed place


def _tuple(value) -> tuple | None:
    return None if value is None else tuple(value)


# A correction's keys, in the order it is served (``ReadingsRefs[i].correction``).
CORRECTION_KEYS = ("how", "status", "as_printed", "lines", "ref")


def _assignment(d: dict) -> Assignment | None:
    if d.get("service") is None:
        return None
    c = d.get("correction")
    return Assignment(d["service"], d.get("part"), d.get("hour"), d.get("basis"),
                      _tuple(d.get("rules")), _tuple(d.get("lines")),
                      {k: c[k] for k in CORRECTION_KEYS} if c else None)


def _applies(rule: dict, ids: set) -> bool:
    if "any" in rule and not ids.intersection(rule["any"]):
        return False
    if "all" in rule and not ids.issuperset(rule["all"]):
        return False
    return not ids.intersection(rule.get("none", ()))


class ReadingServices:
    """The rules and extras, indexed by citation. Never written in place."""

    def __init__(self, data: dict | None = None):
        data = data or {}
        self.rules: dict[str, list[dict]] = data.get("rules", {})
        self.extras: list[dict] = data.get("extras", [])
        self.psalms: list[dict] = data.get("psalms", [])
        # The placements by the citation of the entry they are sung next to.
        self._psalms_at: dict[str, list[dict]] = {}
        for k, x in enumerate(self.psalms):
            self._psalms_at.setdefault(x["at"][0], []).append({**x, "_order": k})

    @classmethod
    def load(cls, path: str = READING_SERVICES_PATH) -> "ReadingServices":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __len__(self) -> int:
        return len(self.rules)

    def assignment(self, citation: str, nth: int, ids: set) -> Assignment | None:
        for rule in self.rules.get(citation, ()):
            if "nth" in rule and rule["nth"] != nth:
                continue
            if _applies(rule, ids):
                return _assignment(rule)
        return None

    def entries(self, readings: Sequence[str], observance_ids: Iterable[str]) -> list[Entry]:
        """The day's readings in order, each with its service, and the readings listed
        again in their place (``again``), each with the ``index`` of the reading it
        repeats: the first place its citation has in ``readings``. ``readings`` are the
        served English citations (NKJV heads, print numbers), whatever the response's
        language; ``observance_ids`` the day's ``ObservanceIds``."""
        ids = set(observance_ids)
        seen: dict[str, int] = {}
        place: dict[tuple[str, int], int] = {}
        out: list[Entry] = []
        for i, c in enumerate(readings):
            nth = seen.get(c, 0)
            seen[c] = nth + 1
            place[(c, nth)] = i
            out.append(Entry(i, c, self.assignment(c, nth, ids)))
        served = set(readings)
        after: dict[int, list[Entry]] = {}
        for x in self.extras:
            if x["citation"] not in served or not _applies(x, ids):
                continue
            anchor = -1
            if x.get("after") is not None:
                key = (x["after"][0], x["after"][1])
                if key not in place:
                    continue
                anchor = place[key]
            if x.get("last") and anchor != len(readings) - 1:
                continue
            after.setdefault(anchor, []).append(
                Entry(readings.index(x["citation"]), x["citation"], _assignment(x), True))
        result = list(after.get(-1, ()))
        for e in out:
            result.append(e)
            result.extend(after.get(e.index, ()))
        return result


    def psalms_for(self, entries: Sequence[Entry],
                   observance_ids: Iterable[str]) -> list[PsalmPlacement]:
        """The psalms sung on a day whose :meth:`entries` are ``entries``, in printed order:
        each placement whose conditions the day's ids meet and whose ``at`` entry the day
        has."""
        ids = set(observance_ids)
        seen: dict[str, int] = {}
        found = []
        for j, e in enumerate(entries):
            nth = seen.get(e.citation, 0)
            seen[e.citation] = nth + 1
            for x in self._psalms_at.get(e.citation, ()):
                if x["at"][1] == nth and _applies(x, ids):
                    found.append((x["_order"], j, x))
        found.sort(key=lambda f: f[0])
        return [PsalmPlacement(x["psalm"], x["service"], x.get("part"), x["basis"], j,
                               x["where"], _tuple(x.get("rules")), _tuple(x.get("lines")))
                for _, j, x in found]


@dataclass(frozen=True)
class Group:
    service: str | None     # a service id, or None: the readings no rule gives a service
    hour: int | None
    entries: tuple[Entry, ...]


def groups(entries: Sequence[Entry]) -> list[Group]:
    """``entries`` gathered by service: one group per service id, in the order the ids
    first appear, each holding its entries in their order. A service the day came back to
    would be merged into its first group; no day in 1924-2532 does today
    (``tests/test_reading_services.py``, ``MERGED``). The entries with no service close the
    list, in one group with service ``None``. A group's hour is the hour its entries state,
    or ``None``; no day states two hours for one service, and should a group's entries
    state an hour in one place and none in another, the group takes the stated one."""
    by: dict[str | None, list[Entry]] = {}
    for e in entries:
        by.setdefault(e.assignment and e.assignment.service, []).append(e)
    order = [s for s in by if s is not None] + ([None] if None in by else [])
    return [Group(s, _hour(by[s]), tuple(by[s])) for s in order]


def _hour(entries: Sequence[Entry]) -> int | None:
    stated = {e.assignment.hour for e in entries if e.assignment and e.assignment.hour}
    return min(stated) if stated else None


def load_catalog(path: str = SERVICE_CATALOG_PATH) -> dict:
    """``{"services": {id: {en, hy}}, "parts": {id: {en, hy}}}``, or empty ones."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"services": {}, "parts": {}}
