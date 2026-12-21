"""Write docs/sources/print-citations.tsv: every citation the Տօնացոյց prints, matched to
the citations the engine serves.

    python -m dev.print_pass [--bookwide PATH] [--check]

The book text is grabar-ocr's ``book.bookwide.txt``, kept outside this repository
(``text.bookwide_path``). ``--check`` writes nothing and exits 1 if the committed table
differs from what the text and the engine give now.
"""
from __future__ import annotations

import argparse
import os
import sys
from collections import Counter

from armenian_lectionary.book_names import served_citation

from . import citations, match, served, text

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = os.path.join(REPO, "docs", "sources", "print-citations.tsv")
COLUMNS = ("line", "book_printed", "from_printed", "to_printed", "citation", "note",
           "served", "first_served", "match", "how")


def _note(pc: citations.PrintedCitation) -> str:
    notes = [pc.note or "", "end before start" if pc.range.ends_before_start else ""]
    if pc.line in text.MISPRINTS:
        notes.append(f"misprint for {served_citation(text.MISPRINTS[pc.line][1])} "
                     "(tonatsooyts-errata.md)")
    return "; ".join(n for n in notes if n)


def render(rows: list[match.Row]) -> str:
    out = ["\t".join(COLUMNS)]
    for r in rows:
        pc = r.printed
        cells = ([pc.lines, pc.book_printed, pc.from_printed, pc.to_printed, str(pc.range),
                  _note(pc)] if pc else [""] * 6)
        cells += [r.served, r.first_served, r.match, r.how]
        out.append("\t".join(cells))
    return "\n".join(out) + "\n"


def build(bookwide: str | None = None, served_now: dict[str, str] | None = None
          ) -> tuple[str, list[citations.PrintedCitation], list[match.Row]]:
    """The table, from the book text and the served citations (swept if not given)."""
    printed = citations.extract(text.load(bookwide))
    rows = match.match(printed, served_now or served.served_citations())
    return render(rows), printed, rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--bookwide", help=f"book.bookwide.txt (default ${text.ENV_VAR}, "
                                       f"else {text.DEFAULT_PATH})")
    ap.add_argument("--check", action="store_true", help="compare with the committed table")
    args = ap.parse_args(argv)
    path = text.bookwide_path(args.bookwide)
    if not os.path.exists(path):
        print(f"no book text at {path}; pass --bookwide or set ${text.ENV_VAR}",
              file=sys.stderr)
        return 2
    table, printed, rows = build(path)
    counts = match.served_counts(rows)
    near = Counter(r.how for r in rows if r.match == match.NEAR)
    print(f"{len(printed)} printed citations, {sum(counts.values())} served: "
          f"{counts['exact']} exact, {counts['near']} near, {counts['none']} none")
    print("near rows by kind: " + ", ".join(f"{k} {near[k]}" for k in match.NEAR_KINDS if near[k]))
    if args.check:
        with open(TABLE, encoding="utf-8") as f:
            same = f.read() == table
        print("table is current" if same else f"{TABLE} is out of date")
        return 0 if same else 1
    with open(TABLE, "w", encoding="utf-8", newline="") as f:
        f.write(table)
    print(f"wrote {TABLE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
