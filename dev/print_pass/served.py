"""Every citation the engine serves, as the print cites it (``ReadingsRefs[i]["printed"]``,
which is ``ReadingsList`` before the 1895 bases), with the first date it is served.

Sweeps 1924-2532 by default: the engine's first year, and the span the 2026-12-10 print
pass swept. The set stops growing in 1933, so the end is generous, not tight.
"""
from __future__ import annotations

import datetime
from concurrent.futures import ProcessPoolExecutor

FIRST_YEAR = 1924
LAST_YEAR = 2532


def _one_year(year: int) -> dict[str, str]:
    from armenian_lectionary.engine import compute_armenian_lectionary

    first: dict[str, str] = {}
    d = datetime.date(year, 1, 1)
    while d.year == year:
        for citation in printed(compute_armenian_lectionary(d)):
            first.setdefault(citation, d.isoformat())
        d += datetime.timedelta(days=1)
    return first


def printed(result: dict) -> list[str]:
    """A day's readings as the print cites them: what ``print-citations.tsv``, the
    services register and the alignment register are keyed on. ``ReadingsList`` serves
    each at its 1895 base (``armenian_lectionary/alignment.py``)."""
    return [ref["printed"] for ref in result["ReadingsRefs"]]


def served_citations(first_year: int = FIRST_YEAR, last_year: int = LAST_YEAR,
                     workers: int | None = None) -> dict[str, str]:
    """``{citation: first ISO date served}``, the citation verbatim as ``printed``
    has it. Years run in parallel; the result does not depend on the order."""
    out: dict[str, str] = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for year_first in pool.map(_one_year, range(first_year, last_year + 1), chunksize=8):
            for citation, iso in year_first.items():
                if citation not in out or iso < out[citation]:
                    out[citation] = iso
    return out
