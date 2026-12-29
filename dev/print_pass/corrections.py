"""The corrections of a printed citation (#81): ``ReadingsRefs[i].correction``.

A served reading's ``printed`` is the print's citation as meant. Where that differs from the
number the print gives, the entry's ``correction`` says so: ``{how, status, as_printed,
lines, ref}``.

- ``how``: ``misprint`` (``docs/verification/tonatsooyts-errata.md`` section 1: the rows of
  ``text.MISPRINTS``, which ``print-citations.tsv`` marks ``how`` ``misprint``) or
  ``decided`` (a number its own words disagree with, errata section 4: the ``decided``
  rows of ``print-serve.tsv``);
- ``status``: ``printed`` where the print's own words settle the number, ``inferred`` where
  another book settles it or the misprint is inferred (``text.INFERRED_MISPRINTS``,
  ``serve.INFERRED_DECISIONS``);
- ``as_printed``: the citation as printed, ``print-citations.tsv``'s ``citation`` (not
  ``print-serve.tsv``'s ``from``, which is sacredtradition.am's), in the served (NKJV) book
  heads, as ``printed`` is;
- ``lines``: the printed line;
- ``ref``: the errata's section.

``reading-services.tsv``'s ``correction`` cell is ``how status`` on the row of the printed
line (``cell``); its projection serves the whole object on that row's items
(``services._value``). A row's line is keyed with the served citation, since one line may
stand for several (the Holy Forefathers' excerpts): 1 Samuel 25.1, which no line prints, has
none. The psalm numbers the print gives wrongly (P1-P12) are ``psalms.RENUMBERED``'s, and
``psalm_cues.json`` carries their corrections.
"""
from __future__ import annotations

import csv
import os
import re

from armenian_lectionary.book_names import served_citation

from . import __main__ as cli
from . import serve
from .text import INFERRED_MISPRINTS

ERRATA = os.path.join(cli.REPO, "docs", "verification", "tonatsooyts-errata.md")
_ERRATA_REF = "docs/verification/tonatsooyts-errata.md"
REF_MISPRINT = f"{_ERRATA_REF}#1-misprints-in-a-citation"
REF_MARGIN_SLIP = f"{_ERRATA_REF}#11-margin-number-slips"
REF_DECIDED = f"{_ERRATA_REF}#4-a-printed-number-its-own-words-disagree-with"


def _place(line: str) -> tuple[int, int]:
    return int(line[1:4]), int(line[5:8])


def span(cell: str) -> tuple[tuple[int, int], tuple[int, int]]:
    """A line cell's first and last line, as (page, line)."""
    a, b = serve._span(cell)
    return _place(a), _place(b)


def _overlaps(cell: str, line: str) -> bool:
    (a, b), at = span(cell), _place(line)
    return a <= at <= b


def margin_slips(path: str = ERRATA) -> list[str]:
    """The lines errata section 1.1 lists (the margin-number slips)."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    start = text.index("### 1.1 ")
    end = text.index("\n## ", start)
    return re.findall(r"^\| (p\d{3}\.\d{3}) \|", text[start:end], re.M)


def _citations() -> list[dict]:
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def corrections() -> dict[tuple[str, str], dict]:
    """``{(printed line, served citation): correction}`` for every corrected printed
    citation, the served citation in NKJV heads."""
    slips = margin_slips()
    rows = _citations()
    out: dict[tuple[str, str], dict] = {}
    for r in rows:
        if r["how"] != "misprint":
            continue
        start = serve._span(r["line"])[0]
        out[(r["line"], r["served"])] = {
            "how": "misprint",
            "status": "inferred" if start in INFERRED_MISPRINTS else "printed",
            "as_printed": served_citation(r["citation"]),
            "lines": [r["line"]],
            "ref": REF_MARGIN_SLIP if any(_overlaps(r["line"], s) for s in slips)
            else REF_MISPRINT}
    printed_at = {}
    for r in rows:
        if r["line"]:
            printed_at.setdefault((r["line"], r["served"]), r["citation"])
            printed_at.setdefault(r["line"], r["citation"])
    for r in serve.read():
        if r["rule"] != "decided":
            continue
        served = served_citation(r["to"])
        as_printed = printed_at.get((r["line"], served), printed_at.get(r["line"]))
        out[(r["line"], served)] = {
            "how": "decided",
            "status": "inferred" if r["line"] in serve.INFERRED_DECISIONS else "printed",
            "as_printed": served_citation(as_printed),
            "lines": [r["line"]],
            "ref": REF_DECIDED}
    return out


def cell(found: dict[tuple[str, str], dict], line: str, citation: str) -> str:
    """``reading-services.tsv``'s ``correction`` cell for a reading row (its line and its
    citation as the register reads it): ``how status``, or empty."""
    c = found.get((line, citation))
    if c is None:
        # A decided row's register citation is the printed one; its served one differs.
        c = next((v for (at, _), v in found.items() if at == line and v["how"] == "decided"),
                 None)
    return f"{c['how']} {c['status']}" if c else ""
