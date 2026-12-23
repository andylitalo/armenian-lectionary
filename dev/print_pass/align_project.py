"""The alignment the engine ships: ``armenian_lectionary/data/print_alignment.json``, the
projection of the alignment register (``docs/sources/print-alignment.tsv``).

    python -m dev.print_pass.align_project           # write the JSON from the register
    python -m dev.print_pass.align_project --check   # exit 1 if it is not the projection

One entry per (served sub-reference, ids) of the register (its first row; the printings of
one entry agree, ``tests/test_print_alignment.py``), with:

- ``to``: the base's citation, where it differs from ``served`` (``null`` where serving the
  base changes nothing, so the served text is kept verbatim);
- ``mid_verse``: ``start``, ``end``, ``inner`` for the register's ``partial-*`` flags (the
  verses the reading starts or ends inside; not a ``fit``);
- ``kjv``, ``ne``: the cell's ranges, each ``{usfm, start_chapter, start_verse,
  end_chapter, end_verse, numbering, fit}``. ``numbering`` is the column's (``kjv``,
  ``ne``), or ``grabar`` for a range the target has no verses for (the register's
  ``armenian``: the Song's chapter 9), kept in the 1895's numbers.

A range's ``fit`` comes from the ``kjv_fit`` / ``ne_fit`` cell, which is either one fit,
for every range of the cell, or one fit per range, joined by `` + `` in the ranges' order,
as the ranges are: ``kjv`` ``DAN 3:1-23 + S3Y 1:1-68`` with ``kjv_fit`` ``exact +
approximate`` (``range_fits``).

Needs no witness and no book text: it reads the register only.
"""
from __future__ import annotations

import argparse
import json
import sys

from armenian_lectionary.alignment import LANGUAGE_COLUMNS, PRINT_ALIGNMENT_PATH

from . import align

# The register's flags -> the served ``mid_verse`` values (``heading`` is not served).
MID_VERSE_FLAGS = {"partial-start": "start", "partial-end": "end", "partial-inner": "inner"}
GRABAR = "grabar"


def range_fits(cell: str, n: int) -> list[str]:
    """A fit cell as one fit per range of an ``n``-range cell: a single fit applies to every
    range; a `` + ``-joined list gives each range its own, in order."""
    fits = cell.split(align.JOIN)
    if len(fits) == 1:
        fits = fits * n
    if len(fits) != n or not all(f in align.FITS for f in fits):
        raise ValueError(f"fit cell {cell!r} does not fit {n} range(s)")
    return fits


def _ranges(row: dict, col: str) -> list[dict]:
    spans = align.parse_cell(row[col])
    if spans is None:
        raise ValueError(f"{row['line']} {row['served']}: no {col} range: {row[col]!r}")
    fits = range_fits(row[f"{col}_fit"], len(spans))
    return [{"usfm": s.code, "start_chapter": s.c1, "start_verse": s.v1,
             "end_chapter": s.c2, "end_verse": s.v2,
             "numbering": GRABAR if s.armenian else col, "fit": fit}
            for s, fit in zip(spans, fits)]


def projection(rows: list[dict]) -> dict:
    out = []
    for (served, ids), r in align.entries(rows).items():
        flags = [f for f in r["flags"].split(",") if f]
        out.append({"served": served, "ids": ids.split("|") if ids else [],
                    "to": r["to"] or None,
                    "mid_verse": [MID_VERSE_FLAGS[f] for f in flags if f in MID_VERSE_FLAGS],
                    **{col: _ranges(r, col) for col in LANGUAGE_COLUMNS.values()}})
    return {"meta": {"source": "docs/sources/print-alignment.tsv "
                               "(python -m dev.print_pass.align_project)",
                     "entries": len(out)},
            "entries": out}


def render_json(rows: list[dict]) -> str:
    """One entry per line, so a review reads the diff by entry."""
    p = projection(rows)
    body = ",\n".join(json.dumps(e, ensure_ascii=False) for e in p["entries"])
    return ('{"meta": ' + json.dumps(p["meta"], ensure_ascii=False)
            + ',\n"entries": [\n' + body + "\n]}\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if print_alignment.json is not the register's projection")
    args = ap.parse_args(argv)
    text = render_json(align.read())
    if args.check:
        with open(PRINT_ALIGNMENT_PATH, encoding="utf-8") as f:
            same = f.read() == text
        print("print_alignment.json is current" if same else
              f"{PRINT_ALIGNMENT_PATH} is out of date: run python -m dev.print_pass.align_project")
        return 0 if same else 1
    with open(PRINT_ALIGNMENT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {PRINT_ALIGNMENT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
