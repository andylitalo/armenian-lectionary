"""The psalms the printed Տօնացոյց has sung in a service (3.1.0, issue #88).

The Տօնացոյց (Jerusalem, 1915) cues each psalm by its number and its opening words
(«Ճաշու սաղ. ԿԴ. Քեզ վայել է»), and a Մեսեդի, a verse sung with a refrain, the same way.
``psalm_cues.json`` holds one entry per printed psalm item: the verses sung, in the 1895
Bible's numbering (for the psalms, the Septuagint's, a title counted as a verse), the verse
the print's incipit begins (``printed``), ``mid_verse``, the KJV's and Nor Ejmiatsin's
ranges (``alignment``, by language), ``kind`` (``psalm`` or ``mesedi``), ``extent``
(``verse``, ``part`` or ``whole``) and the ``cue`` as printed, in Armenian in both
languages. Where the print gives only the incipit, the verse sung is the 1967 Ճաշոց's (the
register cites its lines, never its text).

Where each is sung is ``reading_services.json``'s ``psalms`` (:mod:`reading_services`).
``ir9`` is inferred rule IR-9 (``docs/sources/inferred-rules.md``): on a weekday of the
Nativity fast whose Midday has no psalm of its own, the psalm the other week-long fasts
print for that weekday.

The data are the projection of the reviewed register ``docs/sources/psalm-cues.tsv``,
written by ``python -m dev.print_pass.psalms``. The file degrades to empty if absent: no
day then sings a psalm.
"""
from __future__ import annotations

import json
import os

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
PSALM_CUES_PATH = os.path.join(_DATA, "psalm_cues.json")

# The keys of a served entry, in order: ReadingsRefs' keys, then the two of its own.
_KEYS = ("book", "start_chapter", "start_verse", "end_chapter", "end_verse", "citation",
         "printed", "correction", "kind", "ranges", "mid_verse", "alignment", "extent", "cue")


class PsalmCues:
    """The entries by id and IR-9's weekday psalms. Never written in place."""

    def __init__(self, data: dict | None = None):
        data = data or {}
        self.entries: dict[str, dict] = data.get("psalms", {})
        ir9 = data.get("ir9", {})
        self.ir9_days: str = ir9.get("days", "")
        self.ir9_weekdays: dict[int, str] = {int(k): v
                                             for k, v in ir9.get("weekdays", {}).items()}
        # The rubric IR-9 reads («սաղմոս ըստ աւուր պատշաճին», p549.037; #81), or None.
        self.ir9_rubric: str | None = ir9.get("rubric")

    @classmethod
    def load(cls, path: str = PSALM_CUES_PATH) -> "PsalmCues":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __len__(self) -> int:
        return len(self.entries)

    def __contains__(self, psalm_id: str) -> bool:
        return psalm_id in self.entries

    def item(self, psalm_id: str, language: str) -> dict:
        """The ``Psalms`` entry of ``psalm_id``, its ``alignment`` in ``language``'s
        numbering (``en``: the KJV's, ``hy``: Nor Ejmiatsin's)."""
        e = self.entries[psalm_id]
        out = {"correction": None, **e,
               "alignment": (e.get("alignment") or {}).get(language)}
        return {k: out[k] for k in _KEYS}

    def ir9_psalm(self, observance_ids, weekday: int) -> str | None:
        """IR-9's psalm for a day with ``observance_ids`` on ``weekday`` (0 = Monday), or
        ``None``: a weekday of the Nativity fast only."""
        if not self.ir9_days or not any(i.startswith(self.ir9_days) for i in observance_ids):
            return None
        return self.ir9_weekdays.get(weekday)
