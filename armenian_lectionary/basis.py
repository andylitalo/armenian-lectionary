"""The basis of a day's readings (3.1.0, issue #81): the cases a ``Basis`` entry names.

A day's facts that no ``Services`` item can carry are the top-level ``Basis`` list
(``docs/sources/basis-design.md``): a printed statement no item holds (``kind`` ``print``),
each case of an inferred rule applied to the day (``rule``), and each recorded conflict of
the sources that touches it (``conflict``). Its entries come in a fixed order: ``print``,
then ``rule`` by rule number, then ``conflict`` (and, with the ``see`` parameter, #171, a
``calendar`` entry last).

Each entry names a **case**, one row of the reviewed register
``docs/sources/basis-cases.tsv``: its ``kind``, ``rule`` (the inferred rule of a ``rule``
case), ``status`` (``printed``, ``inferred`` or ``provisional``; a ``conflict`` has none),
``about`` (what it decides: ``readings``, ``citation``, ``services``, ``fast`` or
``observances``), ``ref`` (the rule whose printed tier a ``print`` case is, or the section
of ``unresolved-conflicts.md`` a ``conflict`` cites), its own printed ``lines``, and the
explanation, ``en`` and ``hy``, stated by hand. The engine (``engine._serve_basis``)
decides which cases a day has; this module only states them.

``basis_cases.json`` is the projection, written by ``python -m dev.print_pass.basis``. On an
install without it ``Basis`` is ``None``, so ``[]`` always means "served from the print
alone".
"""
from __future__ import annotations

import json
import os
import re
from typing import Iterable

BASIS_CASES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data",
                                "basis_cases.json")

# A served print line id: ``p546.005``, a range on one page ``p546.053-054``, or across pages
# ``p474.093-p475.001`` (the 1915 PDF's scans; the Ժամագիրք's research-OCR ids alike). A
# range names its second page only where it is another page (not ``p546.053-p546.054``).
# Its named group ``page`` means it can be embedded only once in a larger pattern.
LINE_ID = r"p(?P<page>\d{3})\.\d{3}(?:-(?:(?!p(?P=page)\.)p\d{3}\.)?\d{3})?"

# The order of the kinds in ``Basis``.
KINDS = ("print", "rule", "conflict", "calendar")


def rule_number(rule: str) -> int:
    """``IR-26`` -> 26."""
    return int(re.fullmatch(r"IR-(\d+)", rule).group(1))


class BasisCases:
    """The cases by id, in the register's order. Never written in place."""

    def __init__(self, data: dict | None = None):
        data = data or {}
        self.cases: dict[str, dict] = data.get("cases", {})
        # {easter md: {date: line ids, or {"common", "leap"}}}: the Second Volume's rows,
        # keyed as second_volume_cycles.json.
        self.second_volume_rows: dict = data.get("second_volume_rows", {})
        # The same for the rows no laydown entry holds (second_volume_feast_rows.tsv).
        self.second_volume_feast_rows: dict = data.get("second_volume_feast_rows", {})
        # IR-2: canon id -> its proper's day lines; day line -> the citations it prints.
        self.canon_days: dict = data.get("canon_days", {})
        self.day_readings: dict = data.get("day_readings", {})
        self._order = {c: k for k, c in enumerate(self.cases)}
        self.by_rule: dict[str, list[str]] = {}
        for cid, c in self.cases.items():
            if c["kind"] == "rule":
                self.by_rule.setdefault(c["rule"], []).append(cid)

    @classmethod
    def load(cls, path: str = BASIS_CASES_PATH) -> "BasisCases":
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except FileNotFoundError:
            return cls()

    def __bool__(self) -> bool:
        return bool(self.cases)

    def __contains__(self, case: str) -> bool:
        return case in self.cases

    def only_case(self, rule: str) -> str:
        """The one case of ``rule``; a rule with several is chosen by the engine."""
        found = self.by_rule.get(rule, [])
        if len(found) != 1:
            raise KeyError(f"{rule} has {len(found)} cases in basis_cases.json, not one")
        return found[0]

    def rule_status(self, rule: str) -> str | None:
        """The status of ``rule``'s cases (``inferred`` or ``provisional``), or None."""
        found = self.by_rule.get(rule)
        return self.cases[found[0]]["status"] if found else None

    def sort_key(self, entry: dict):
        kind = entry["kind"]
        rule = rule_number(entry["rule"]) if kind == "rule" else 0
        return KINDS.index(kind), rule, self._order.get(entry.get("case"), 0)

    def entry(self, case: str, language: str, lines: Iterable[str] = (),
              observances: Iterable[str] | None = None,
              omitted: Iterable[str] | None = None) -> dict:
        """The ``Basis`` entry of ``case`` on a day: the case's own ``lines``, then the
        day's (``lines``, each once), ``text`` in ``language`` (the English, with
        ``text_language: "en"``, where the case has no text in it; never a machine
        translation). ``observances`` and ``omitted`` are set only where given and not
        empty. Keys per ``kind``, in the order of the design (section 2)."""
        c = self.cases[case]
        kind = c["kind"]
        out: dict = {"kind": kind}
        if kind == "rule":
            out["rule"] = c["rule"]
        out["case"] = case
        if kind != "conflict":
            out["status"] = c["status"]
        out["about"] = c["about"]
        if kind in ("print", "conflict"):
            out["ref"] = c["ref"]       # None on a print case that is no rule's tier
        if observances:
            out["observances"] = list(observances)
        out["lines"] = list(dict.fromkeys((*c["lines"], *lines)))
        if omitted:
            out["omitted"] = list(omitted)
        text = c.get(language) or c["en"]
        out["text"] = text
        if not c.get(language):
            out["text_language"] = "en"
        return out
