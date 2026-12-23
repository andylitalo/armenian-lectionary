"""The printed Տօնացոյց's own citations, served where they differ from the source's (#78).

The shipped tables (``data/lectionary_data.json``, ``saint_readings.json``, ...) keep
sacredtradition.am's citations, the way they keep its book heads (``book_names.py``). Where
the print numbers a reading otherwise, ``compute_armenian_lectionary`` replaces the source's
citation with the print's at output: after the labels and ``ObservanceIds`` are resolved
(both read the source's readings), before ``ReadingsRefs``, the Armenian translation and
the NKJV rename. So everything upstream still sees the source's citations, and the Armenian
and English outputs carry the same numbers.

A substitution applies on a day that serves its ``source`` citation and whose
``ObservanceIds`` hold any of its ``ids``: the proper the printed line belongs to. Neither
the citation alone nor the day's other readings would do. One citation is printed
differently in different propers (Hosea 14.6-7 for Sophia, Febronia and Juliana), and two
propers can serve the very same list (the Fathers of Egypt and Anthony the Hermit). The
substitutions are the projection of ``docs/sources/print-serve.tsv``, the reviewed register
of every printed line the engine serves otherwise, with ``line`` as provenance. They are
written by ``python -m dev.print_pass.serve``.

The numbers are the print's own, the Armenian Bible of its day's, which follows no single
edition. Where they differ from the KJV's, a consumer fetching English text needs the
alignment (``alignment.py``, served as ``ReadingsRefs[i]["alignment"]``), not these
numbers.

Where the print reads the Song of Songs' Armenian addition after 8:14, the substitution
adds it as a second piece of the same book, chapter 9 ("Song of Solomon 8.14, Song of
Solomon 9.1-6"), joined as the source joins its Daniel/Azariah composite. The 1895 text
numbers those verses a second 8:1-6; chapter 9 keeps the numbers unique. No English
Bible has a chapter 9.

A substitution whose ``to`` is empty drops the source's reading: the print reads it inside
another reading the day serves, as an excerpt of a cento (Palm Sunday's Song 4.16 and
6.9-11, inside 2.8-6.11), so serving it apart would read it twice.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Iterable

PRINT_CITATIONS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "data", "print_citations.json")


@dataclass(frozen=True)
class Substitution:
    line: str               # the printed line, e.g. "p468.012-013" (provenance only)
    ids: frozenset          # the proper's observance ids: any one of them selects the day
    source: str             # the source's citation, verbatim, in the source's book heads
    printed: str            # the print's citation, in the source's book heads; "" drops it


class PrintCitations:
    """The substitutions, indexed by the source's citation. Never written in place."""

    def __init__(self, substitutions: Iterable[Substitution] = ()):
        self.substitutions = tuple(substitutions)
        self._by_source: dict[str, tuple[Substitution, ...]] = {}
        for s in self.substitutions:
            self._by_source[s.source] = self._by_source.get(s.source, ()) + (s,)

    def __len__(self) -> int:
        return len(self.substitutions)

    def matches(self, readings: Iterable[str], observance_ids: Iterable[str]
                ) -> list[Substitution]:
        """The substitutions that apply to a day serving ``readings`` under
        ``observance_ids``, in reading order. More than one per citation is an error in
        the register (``tests/test_print_serve.py`` sweeps for it)."""
        ids = set(observance_ids)
        return [s for r in readings for s in self._by_source.get(r, ()) if s.ids & ids]

    def mapping(self, readings: Iterable[str], observance_ids: Iterable[str]
                ) -> dict[str, str]:
        """``{source citation: printed citation}`` for the day."""
        return {s.source: s.printed for s in self.matches(readings, observance_ids)}

    def apply(self, readings: Iterable[str], observance_ids: Iterable[str]) -> list[str]:
        """``readings`` with each citation the print numbers otherwise replaced, and each
        one the print reads inside another of the day's readings (``printed`` empty)
        left out."""
        readings = list(readings)
        swap = self.mapping(readings, observance_ids)
        return [c for c in (swap.get(r, r) for r in readings) if c]


def load(path: str = PRINT_CITATIONS_PATH) -> PrintCitations:
    """The shipped substitutions; none in a thin checkout (the source's citations are
    served, as before 3.0.0)."""
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)["substitutions"]
    except FileNotFoundError:
        return PrintCitations()
    return PrintCitations(Substitution(r["line"], frozenset(r["ids"]), r["from"], r["to"])
                          for r in rows)


def printed_readings(readings: Iterable[str], observance_ids: Iterable[str]) -> list[str]:
    """The source's ``readings`` (its citations and book heads, as the shipped tables and
    sacredtradition.am give them) as the print cites them on a day with ``observance_ids``:
    the print's citations, then the NKJV's heads. ``ReadingsRefs[i]["printed"]``, and what
    the print-pass registers are keyed on."""
    from . import engine
    from .book_names import served_citation
    observance_ids = list(observance_ids)
    return [served_citation(r)
            for r in engine._PRINT_CITATIONS.apply(readings, observance_ids)]


def served_readings(readings: Iterable[str], observance_ids: Iterable[str]) -> list[str]:
    """The source's ``readings`` as the engine serves them in ``ReadingsList`` on a day with
    ``observance_ids``: :func:`printed_readings`, each at its 1895 base
    (``alignment.py``). What a test or a dev script compares the served output with when
    it reads the source."""
    from . import engine
    observance_ids = list(observance_ids)
    out = []
    for p in printed_readings(readings, observance_ids):
        a = engine._PRINT_ALIGNMENT.align(p, observance_ids)
        out.append(a.citation if a else p)
    return out
