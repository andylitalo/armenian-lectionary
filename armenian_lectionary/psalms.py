"""The psalms of the day.

``psalms_of_the_day(date)`` returns the psalm verses sung on a date, one item per sung
psalm, in service order. Today it serves one kind of item, the **Midday (Ճաշու) psalm**:
the single verse the Tōnats'oyts cues before the Midday readings.

The psalm is a property of the DAY, not of its readings, so it is looked up from the
day's ``ObservanceIds`` (and, for a few observances, its weekday) in
``data/psalms.json``, built by ``dev/build_psalms.py``. Nothing here reads the readings.

An item::

    {"hour": "jashoo", "kind": "psalm",
     "refs":    [{"book": "Psalms", "start_chapter": 86, "start_verse": 2, ...}],  # KJV
     "hy_refs": [{"book": "Psalms", "start_chapter": 85, "start_verse": 2, ...}],  # LXX
     "cue": "սաղ. ՁԵ. Կեցո զծառայս", "line": "p545.031", "basis": "printed"}

``refs`` number the verse as the KJV does (Hebrew numbering), ``hy_refs`` as the
Armenian Bible does (LXX). ``cue`` is the cue as the book prints it; ``line`` the
grabar-ocr line id of the day's entry; ``basis`` is ``"printed"`` or names the inferred
rule it rests on (``docs/sources/inferred-rules.md``).

The list is empty, by design, on days whose psalm is not served yet: the Lenten weekdays
(a Մեսեդի, not a psalm), Holy Week and the great feasts (several services), cues that
name several psalms (Eastertide), and any combination of observances the build never saw.
Method and decisions: ``docs/sources/tonatsooyts-psalm-of-the-day.md``.
"""
from __future__ import annotations

import datetime
import json
import os
import re

from .engine import compute_armenian_lectionary

PSALMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "psalms.json")
_WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")

# IR-9 applies on a day whose only observances are a Nativity-fast day (plus an
# observance the engine adds on a civil date, which has no psalm of its own).
_NATIVITY_FAST_DAY = re.compile(r"^nativity_fast_day_\d+$")
_ADDED_IDS = frozenset({"blessing_of_the_pomegranates"})


def _load() -> dict:
    try:
        with open(PSALMS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


_DATA = _load()


def _ref(chapter: int, verse: int) -> dict:
    return {"book": "Psalms", "start_chapter": chapter, "start_verse": verse,
            "end_chapter": chapter, "end_verse": verse,
            "citation": f"Psalms {chapter}.{verse}"}


def _item(cue_key: str, line: str | None, basis: str) -> dict | None:
    cue = _DATA.get("cues", {}).get(cue_key)
    if not cue:
        return None
    return {"hour": "jashoo", "kind": "psalm",
            "refs": [_ref(*cue["kjv"])], "hy_refs": [_ref(*cue["hy"])],
            "cue": cue["printed"], "line": line, "basis": basis}


def psalms_for_observances(observance_ids: list[str], weekday: int) -> list[dict]:
    """The psalms for a day given its ``ObservanceIds`` and ``date.weekday()``."""
    if not observance_ids:
        return []
    wd = _WEEKDAYS[weekday]
    entry = _DATA.get("by_observances", {}).get("|".join(observance_ids))
    if entry is not None:
        if "by_weekday" in entry:
            entry = entry["by_weekday"].get(wd)
        item = _item(entry["cue"], entry["line"], "printed") if entry else None
        return [item] if item else []
    core = [i for i in observance_ids if i not in _ADDED_IDS]
    if core and all(_NATIVITY_FAST_DAY.match(i) for i in core):
        rule = _DATA.get("ir9", {}).get(wd)
        item = _item(rule["cue"], None, "inferred rule IR-9") if rule else None
        return [item] if item else []
    return []


def psalms_of_the_day(date: datetime.date) -> list[dict]:
    """The psalms sung on ``date`` (see the module docstring). Raises ``ValueError``
    outside the supported range, as ``compute_armenian_lectionary`` does."""
    ids = compute_armenian_lectionary(date)["ObservanceIds"]
    return psalms_for_observances(ids, date.weekday())
