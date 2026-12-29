"""The readings the Տօնացոյց appoints that are not scripture, and where it reads them (#135).

    python -m dev.print_pass.non_scripture           # the JSON from the catalog
    python -m dev.print_pass.non_scripture --check   # exit 1 if the JSON is not current

``docs/sources/non-scripture-readings.tsv`` is the catalog, reviewed by hand: one row per
reading, with its ``id``, its name (``en``, ``hy``: the print's own words), its ``source``
(``work``: ``haysmavurk`` or ``chashots``; ``date``: the Յայսմաւուրք's day, ``MM-DD``), the
observance ``ids`` (``|``-joined; any one of them picks out its day), the ``service``,
``part`` and ``basis`` of its place, ``rules`` (the inferred rules its place rests on, as
its note names them: IR-13, IR-15), and ``after``: the printed citation of the reading of
that service it comes after, empty for before them all. ``lines`` (the Տօնացոյց) and
``rubric`` (the line that sets the service) are served as the item's ``lines`` (#81), in
that order; ``chashots`` (the Ճաշոց PDF's lines, cited by id only), ``kind`` and ``note``
are evidence and are not served. The schema and the
evidence: ``docs/sources/tonatsooyts-reading-services.md``, "Readings the print appoints
that are not scripture".

``armenian_lectionary/data/non_scripture_readings.json`` is the projection
(``armenian_lectionary.non_scripture_readings`` reads it). It needs no book text and no
engine sweep; ``tests/test_non_scripture_readings.py`` checks where it puts each reading
over 1924-2532.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

from . import __main__ as cli

CATALOG = os.path.join(cli.REPO, "docs", "sources", "non-scripture-readings.tsv")
JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "non_scripture_readings.json")
COLUMNS = ("id", "en", "hy", "work", "date", "ids", "service", "part", "basis", "rules",
           "after", "lines", "rubric", "chashots", "kind", "note")
WORKS = ("haysmavurk", "chashots")


def read(path: str = CATALOG) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def projection(rows: list[dict]) -> dict:
    """``{"readings": {id: {en, hy, source}}, "placements": [{id, any, service, part,
    basis, rules, lines, after}]}``, in the catalog's order."""
    readings, placements = {}, []
    for r in rows:
        if r["work"] not in WORKS:
            raise ValueError(f"{r['id']}: work {r['work']!r} is not one of {WORKS}")
        readings[r["id"]] = {"en": r["en"], "hy": r["hy"],
                             "source": {"work": r["work"], "date": r["date"] or None}}
        placements.append({"id": r["id"], "any": r["ids"].split("|"),
                           "service": r["service"], "part": r["part"] or None,
                           "basis": r["basis"], "rules": r["rules"].split(),
                           "lines": list(dict.fromkeys(
                               c for c in (r["lines"], r["rubric"]) if c)),
                           "after": r["after"] or None})
    return {"readings": readings, "placements": placements}


def render(data: dict) -> str:
    return json.dumps({"meta": {"source": "docs/sources/non-scripture-readings.tsv "
                                          "(python -m dev.print_pass.non_scripture)"},
                       **data}, ensure_ascii=False, indent=1) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if the JSON is not the catalog's projection")
    args = ap.parse_args(argv)
    text = render(projection(read()))
    if args.check:
        with open(JSON, encoding="utf-8") as f:
            same = f.read() == text
        print("non_scripture_readings.json is current" if same else
              f"{JSON} is out of date: run python -m dev.print_pass.non_scripture")
        return 0 if same else 1
    with open(JSON, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
