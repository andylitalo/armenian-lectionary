"""The readings the printed Տօնացոյց appoints that are not scripture, and where (#135).

The Տօնացոյց (Jerusalem, 1915) appoints seven readings with no Bible reference: a
«Կտակ» on Great Friday, a letter of Cyril, two Deaths from the Յայսմաւուրք, two prophet
readings it says are not in the Bible, and the repose of St. John. They are never entries
of ``ReadingsList`` or ``ReadingsRefs``, which hold only lectionary readings. The engine
serves them by reference only, never their text: the day's ``NonScriptureReadings``
(``{id, name, source}``) and, in a ``Services`` group's ``items``, an item ``{type:
"non_scripture_reading", index, part, basis}`` at the place the print reads it, where
``index`` points into ``NonScriptureReadings``.

A placement applies on a day whose ``ObservanceIds`` hold any of its ``any`` ids. It names
its ``service`` and ``part``, and ``after``: the printed citation (``ReadingsRefs[i]
["printed"]``) of the reading of that service it comes after, ``None`` for first. The
response has no ``after``: the item's place in ``items`` says it. A day that reads a
placement's service nowhere gets a new group for it.

The data are the projection of the reviewed catalog
``docs/sources/non-scripture-readings.tsv`` (``python -m dev.print_pass.non_scripture``).
The file degrades to empty if absent: no day then serves one.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Iterable

NON_SCRIPTURE_READINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "data", "non_scripture_readings.json")


@dataclass(frozen=True)
class Placement:
    id: str                 # the reading's id, a key of ``NonScriptureReadings.readings``
    any: frozenset          # observance ids: any one of them picks out the day
    service: str            # a service id of service_catalog.json
    part: str | None        # a part id, or None
    basis: str              # what sets the service, as ``Services[].items[].basis``
    after: str | None       # the printed citation it follows in its service; None: first
    rules: tuple | None = None  # the inferred rules its place rests on (#81)
    lines: tuple | None = None  # the print's lines: its own, then the rubric (#81)


class NonScriptureReadings:
    """The readings (``id -> {en, hy, source}``) and their placements. Never written in
    place."""

    def __init__(self, data: dict | None = None):
        data = data or {}
        self.readings: dict[str, dict] = data.get("readings", {})
        self.placements = tuple(
            Placement(p["id"], frozenset(p["any"]), p["service"], p.get("part"),
                      p["basis"], p.get("after"),
                      None if p.get("rules") is None else tuple(p["rules"]),
                      None if p.get("lines") is None else tuple(p["lines"]))
            for p in data.get("placements", ()))

    @classmethod
    def load(cls, path: str = NON_SCRIPTURE_READINGS_PATH) -> "NonScriptureReadings":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __len__(self) -> int:
        return len(self.placements)

    def for_day(self, observance_ids: Iterable[str]) -> list[Placement]:
        """The placements a day with these ``ObservanceIds`` reads, in the catalog's
        order."""
        ids = set(observance_ids)
        return [p for p in self.placements if ids & p.any]

    def item(self, sid: str, language: str) -> dict:
        """``{"id", "name", "source"}``, ``name`` in ``language``."""
        entry = self.readings[sid]
        return {"id": sid, "name": entry.get(language) or entry["en"],
                "source": dict(entry["source"])}
