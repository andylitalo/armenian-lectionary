"""The 1895 base each printed reading is served at, and the ranges to fetch its text by (#78).

The citations the engine reaches by the earlier steps are the printed Տօնացոյց's
(``print_citations.py``). Their numbers are the print's own, which follow no one edition.
The alignment register, ``docs/sources/print-alignment.tsv``, locates each reading's words
in the 1895 Grabar Bible and gives, per served sub-reference (and, where printings differ,
per proper's observance ids):

- the 1895 range the reading is served at: its **base**. It is the printed citation on
  most rows. Where the words give another range, the base replaces it (``John 16.1-5`` ->
  ``John 16.1-4``); where they give several (a cento, a reading out of the 1895's order),
  it is a list of ranges, served as a citation of several pieces (``Malachi 4.5-6, Malachi
  4.4``). The Prayer of Azariah's base is its place in the 1895, Daniel 3:24-90.
- the verses the reading starts or ends inside (the register's ``partial-*`` flags),
  served as ``mid_verse``. A citation names whole verses, so these are a flag, not in the
  numbers. (``partial`` is a ``fit``, a different thing.)
- the ranges in the KJV's numbering (the NKJV's verse numbers; the Apocrypha as the
  eBible ``eng-kjv`` files them, ``ESG`` for Greek Esther, ``S3Y`` for the Song of the
  Three Children) and in Nor Ejmiatsin's, each with its book's USFM code and a ``fit``.

``compute_armenian_lectionary`` applies it after ``Services`` (which, like every register
behind the earlier steps, is keyed on the print's citations) and before ``ReadingsRefs``,
the Armenian translation and the NKJV rename. So ``ReadingsList`` and ``ReadingsRefs``
serve the base in both languages, ``ReadingsRefs[i]["printed"]`` keeps the print's
citation, and ``ReadingsRefs[i]["alignment"]`` gives the target ranges in the response's
``language``: ``en`` the KJV's, ``hy`` Nor Ejmiatsin's.

The entries are the projection of the register, ``data/print_alignment.json``, written by
``python -m dev.print_pass.align_project``. In a thin checkout there are none: the print's
citations are served, and ``mid_verse`` and ``alignment`` are ``None``.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Iterable, Optional

PRINT_ALIGNMENT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "data", "print_alignment.json")

# The response's language -> the register column whose ranges it is served.
LANGUAGE_COLUMNS = {"en": "kjv", "hy": "ne"}

# The mid-verse flags, in the order they are served.
MID_VERSE = ("start", "end", "inner")

# A citation's pieces are joined with this, as ``book_names._PIECE_SEP``.
_PIECE_SEP = ", "


def label(ref: dict) -> str:
    """A parsed sub-reference as the register's ``served`` label: ``Luke 2.8-14``,
    ``Mark 8.27-9.12``, ``Obadiah 1.21``, ``Azariah 1.1-68``."""
    b, c1, v1, c2, v2 = (ref["book"], ref["start_chapter"], ref["start_verse"],
                         ref["end_chapter"], ref["end_verse"])
    if (c1, v1) == (c2, v2):
        return f"{b} {c1}.{v1}"
    return f"{b} {c1}.{v1}-{v2}" if c1 == c2 else f"{b} {c1}.{v1}-{c2}.{v2}"


@dataclass(frozen=True)
class Entry:
    served: str                 # the register's served sub-reference, NKJV head
    ids: frozenset              # the proper's observance ids; empty: any day
    to: Optional[str]           # the base's citation, where it is not ``served``
    mid_verse: tuple            # of MID_VERSE: where the reading starts or ends inside a verse
    targets: dict               # column ("kjv", "ne") -> tuple of range dicts


@dataclass(frozen=True)
class Aligned:
    citation: str               # the base, as ``ReadingsList`` serves it (NKJV heads)
    mid_verse: list             # of MID_VERSE, for the whole citation
    targets: dict               # column -> list of range dicts, for the whole citation


class PrintAlignment:
    """The entries, indexed by served sub-reference. Never written in place."""

    def __init__(self, entries: Iterable[Entry] = ()):
        self.entries = tuple(entries)
        self._by_served: dict[str, tuple[Entry, ...]] = {}
        for e in self.entries:
            self._by_served[e.served] = self._by_served.get(e.served, ()) + (e,)

    def __len__(self) -> int:
        return len(self.entries)

    def entry(self, served: str, observance_ids: Iterable[str]) -> Optional[Entry]:
        """The entry a day with ``observance_ids`` reads ``served`` by: the one whose ids
        the day has, else the one with none."""
        ids = set(observance_ids)
        found = self._by_served.get(served, ())
        return (next((e for e in found if e.ids & ids), None)
                or next((e for e in found if not e.ids), None))

    def align(self, citation: str, observance_ids: Iterable[str]) -> Optional[Aligned]:
        """``citation`` (served, NKJV heads) at its base, with its mid-verse flags and target
        ranges; ``None`` if any of its pieces has no entry (then nothing about it moves)."""
        from .engine import _parse_citation_ref
        ids = list(observance_ids)
        pieces = citation.split(_PIECE_SEP)
        refs = _parse_citation_ref(citation)
        if len(pieces) != len(refs):
            return None
        entries = [self.entry(label(r), ids) for r in refs]
        if not entries or None in entries:
            return None
        mid_verse = set()
        for i, e in enumerate(entries):
            for flag in e.mid_verse:
                at_edge = ((flag == "start" and i == 0)
                           or (flag == "end" and i == len(entries) - 1))
                mid_verse.add(flag if at_edge or flag == "inner" else "inner")
        targets = {col: [dict(t) for e in entries for t in e.targets[col]]
                   for col in LANGUAGE_COLUMNS.values()}
        return Aligned(
            citation=_PIECE_SEP.join(e.to or p.strip() for p, e in zip(pieces, entries)),
            mid_verse=[f for f in MID_VERSE if f in mid_verse],
            targets=targets)


def load(path: str = PRINT_ALIGNMENT_PATH) -> PrintAlignment:
    """The shipped entries; none in a thin checkout."""
    try:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)["entries"]
    except FileNotFoundError:
        return PrintAlignment()
    return PrintAlignment(
        Entry(r["served"], frozenset(r["ids"]), r["to"], tuple(r["mid_verse"]),
              {col: tuple(r[col]) for col in LANGUAGE_COLUMNS.values()})
        for r in rows)
