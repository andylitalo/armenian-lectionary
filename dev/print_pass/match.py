"""Match each citation the engine serves to the citations the Տօնացոյց prints.

A served citation is

- ``exact`` where the print has the same book, chapters and verses;
- ``near`` where it has none, but a printed citation of the same book is close to it (the
  ``how`` column says how: see ``NEAR_KINDS``); the closest is taken, on every line it is printed;
- ``none`` where no printed citation is close.

A printed citation no served one is matched to is then matched from its own side, to the
closest served citation by the same rules (``near``), or listed with match ``none``.
Nothing but the two citations is compared: no Bible text is read. A served composite
(``Song of Solomon 8.14, Song of Solomon 9.1-6``) is matched by its pieces, split on ", "
as the engine splits it; a piece that is no plain range (``Azariah. 1-68``) is skipped,
and every row keeps the whole composite in ``served``.

A printed citation is read into the source's English book heads (``citations``), and the
engine serves the NKJV's (``armenian_lectionary.book_names``): each comparison takes the
printed side to the served head first, so the ``citation`` column keeps the source's head
and the ``served`` column is verbatim.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from armenian_lectionary.book_names import served_citation, served_head

from .citations import PrintedCitation, Range, parse
from .text import MISPRINTS

EXACT, NEAR, NONE = "exact", "near", "none"

# Kinds of near match, best first. ``score`` below orders candidates within and across them.
NEAR_KINDS = {
    "misprint": "the line is a misprint registered in text.MISPRINTS, meant as served",
    "shift": "both ends within 3 verses of the served ends",
    "same start": "the same first verse; the print's end differs or is not printed",
    "chapter": "the same verses one or two chapters off (a Գ/Դ or Ե/Է slip)",
    "contains": "one range lies inside the other",
}
_SHIFT = 3
_CHAPTER = 2
_STRIDE = 1000      # verses per chapter in a position: more than any chapter has


def normalize(citation: str) -> str:
    return re.sub(r"\s+", " ", citation.strip())


def ranges(served: str) -> list[Range]:
    """The parseable pieces of a served citation, as ranges: one for a plain citation."""
    return [r for r in (parse(p) for p in normalize(served).split(", ")) if r]


def _pos(ch: int, v: int) -> int:
    return ch * _STRIDE + v


def near_kind(served: Range, printed: Range) -> tuple[int, str] | None:
    """(score, kind) when the printed range is near the served one, else None. A lower
    score is closer."""
    if served.book != served_head(printed.book):
        return None
    s0, s1 = _pos(served.ch, served.v1), _pos(served.ch2, served.v2)
    p0 = _pos(printed.ch, printed.v1)
    if printed.v2 is None:
        return (100, "same start") if p0 == s0 else None
    p1 = _pos(printed.ch2, printed.v2)
    overlap = p0 <= p1 and max(s0, p0) <= min(s1, p1)
    if overlap and abs(s0 - p0) <= _SHIFT and abs(s1 - p1) <= _SHIFT:
        return abs(s0 - p0) + abs(s1 - p1), "shift"
    if p0 == s0:
        return 100 + min(abs(s1 - p1), 99), "same start"
    dch = printed.ch - served.ch
    if (0 < abs(dch) <= _CHAPTER and printed.ch2 - served.ch2 == dch
            and (printed.v1, printed.v2) == (served.v1, served.v2)):
        return 200 + abs(dch), "chapter"
    if overlap and ((p0 <= s0 and s1 <= p1) or (s0 <= p0 and p1 <= s1)):
        return 300 + min(abs(s0 - p0) + abs(s1 - p1), 99), "contains"
    return None


@dataclass(frozen=True)
class Row:
    printed: PrintedCitation | None     # None: a served citation printed nowhere
    served: str                         # verbatim; "" for a printed citation not served
    first_served: str                   # the first date ``served`` is served; ""
    match: str                          # exact | near | none
    how: str                            # for near: a key of NEAR_KINDS; else ""


def _misprint_meanings(printed: list[PrintedCitation],
                       misprints: dict[str, tuple[str, str]]) -> dict[str, list[int]]:
    """``{citation meant: indexes of the printed citations}`` for the misprinted lines.
    Several lines may mean one citation (Mark 4.26 «… վ. 24» is printed twice); a
    misprinted line holding two citations raises, since one meaning cannot serve both."""
    meant: dict[str, list[int]] = {}
    seen: set[str] = set()
    for i, pc in enumerate(printed):
        if pc.line in misprints:
            if pc.line in seen:
                raise ValueError(f"misprinted line {pc.line} holds two citations")
            seen.add(pc.line)
            meant.setdefault(served_citation(misprints[pc.line][1]), []).append(i)
    return meant


def match(printed: list[PrintedCitation], served: dict[str, str],
          misprints: dict[str, tuple[str, str]] = MISPRINTS) -> list[Row]:
    """One row per (printed citation, served citation) matched, plus one per printed or
    served citation left unmatched. Printed rows in book order, then served-only rows."""
    by_citation: dict[str, list[int]] = {}
    for i, pc in enumerate(printed):
        by_citation.setdefault(served_citation(str(pc.range)), []).append(i)
    meant = _misprint_meanings(printed, misprints)

    links: dict[int, list[Row]] = {i: [] for i in range(len(printed))}
    unprinted: list[Row] = []
    for s in sorted(served):
        key, first = normalize(s), served[s]
        pieces = ranges(s)
        exact = [i for k in dict.fromkeys([key] + [str(r) for r in pieces])
                 for i in by_citation.get(k, [])]
        for i in exact:
            links[i].append(Row(printed[i], s, first, EXACT, ""))
        if key in meant:
            for i in meant[key]:
                links[i].append(Row(printed[i], s, first, NEAR, "misprint"))
            continue
        if exact:
            continue
        best, kind, hits = None, "", []
        for i, pc in enumerate(printed):
            found = min((f for f in (near_kind(r, pc.range) for r in pieces) if f),
                        default=None)
            if found is None:
                continue
            score = (found[0], str(pc.range))
            if best is None or score < best:
                best, kind, hits = score, found[1], [i]
            elif score == best:
                hits.append(i)
        for i in hits:
            links[i].append(Row(printed[i], s, first, NEAR, kind))
        if not hits:
            unprinted.append(Row(None, s, first, NONE, ""))

    # A printed citation still unmatched may differ from a citation served exactly
    # elsewhere: Mark 12.17-34 at p499.063, where the engine serves 12.18-34, which another
    # day prints. Search the served citations from its side, the same way.
    served_ranges = [(s, r) for s in sorted(served) for r in ranges(s)]
    for i, pc in enumerate(printed):
        if links[i]:
            continue
        best = None
        for s, rng in served_ranges:
            found = near_kind(rng, pc.range)
            if found is not None and (best is None or (found[0], s) < best[:2]):
                best = (found[0], s, found[1])
        if best:
            links[i].append(Row(pc, best[1], served[best[1]], NEAR, best[2]))

    rows = []
    for i, pc in enumerate(printed):
        mine = sorted(links[i], key=lambda r: (r.match != EXACT, r.served))
        rows.extend(mine or [Row(pc, "", "", NONE, "")])
    return rows + unprinted


def served_counts(rows: list[Row]) -> dict[str, int]:
    """Distinct served citations by match. A served citation exact on any line is exact."""
    rank = {EXACT: 0, NEAR: 1, NONE: 2}
    best: dict[str, str] = {}
    for r in rows:
        if r.served:
            best[r.served] = min(best.get(r.served, NONE), r.match, key=rank.get)
    counts = {EXACT: 0, NEAR: 0, NONE: 0}
    for m in best.values():
        counts[m] += 1
    return counts
