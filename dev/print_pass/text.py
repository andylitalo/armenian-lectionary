"""The printed Տօնացոյց as one searchable string, with every offset traceable to its line id.

Reads grabar-ocr's Phase 11 book-wide text (``book.bookwide.txt``; not in this repo). Each
line there is ``pNNN.LLL<TAB>text``, optionally followed by a third column
``⟪opus: …⟫⟪gpt: …⟫`` holding two correctors' readings where they differ from the first.
The text used is the first column, with the lines checked on the page image corrected
(``IMAGE_READINGS``). The correctors' readings were worse on citations: they confuse Գ and
Դ and lowercase the numeral ժ.

Page and line ids number the scan of the 1915 Jerusalem printing (issue #89).
"""
from __future__ import annotations

import bisect
import os
import re
from dataclasses import dataclass, field
from typing import Iterable

ENV_VAR = "GRABAR_BOOKWIDE"
# Where the church workspace keeps it: beside this repository's checkout, under docs/.
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))), "docs", "lectionary-verification", "book.bookwide.txt")

# Lines where the page image disproves the OCR's verse number, checked against the image
# 2026-12-10 (Գ has a closed loop at the top left, Դ an open hook). Each pair is
# (as OCR'd, as printed). Every line is registered in docs/verification/
# tonatsooyts-errata.md §5. p486.036 (James «Բ. 11», the second digit damaged) is there too
# but not here: the image gives no definite reading.
IMAGE_READINGS = {
    "p486.024": [("Գործք ԺԴ.", "Գործք ԺԳ.")],
    "p492.007": [("ԺԴ. 24.", "ԺԳ. 24.")],
    "p469.084": [("ԺԸ. 11.", "ԺԸ. 14.")],
    "p527.055": [("ԺԴ. 1.", "ԺԳ. 1.")],
    "p467.071": [("վ. ԺԴ. 10.", "վ. ԺԳ. 10.")],
    "p470.084": [("վ. 21.", "վ. 24.")],
    # The maintainer's review of the 31 citation lines the three OCR readings disagreed on
    # (2026-12-16). The other 26 read as the first column already has them.
    "p458.008": [("Դ. 14.", "Գ. 14.")],
    "p499.064": [("վ. 31.", "վ. 34.")],          # the 4 is smudged
    "p512.051": [("ԺԳ.", "ԺԴ.")],                # printed so: a misprint, see MISPRINTS
    "p516.055": [("Գիրք գ. Թագ.", "Գիրք դ. Թագ.")],  # printed so: a misprint, see MISPRINTS
    "p527.006": [("վ. 41.", "վ. 44.")],
}

# Citation lines checked on the page image, all of them read as this module now gives them.
REVIEWED_LINES = frozenset({
    "p458.006", "p458.008", "p458.010", "p459.063", "p464.069", "p478.046", "p478.080",
    "p478.092", "p479.008", "p490.054", "p491.018", "p499.015", "p499.022", "p499.063",
    "p505.021", "p512.012", "p512.051", "p516.055", "p518.027", "p519.013", "p520.003",
    "p523.034", "p526.057", "p526.074", "p526.076", "p527.005", "p532.085", "p533.012",
    "p543.003", "p543.008", "p543.086",
    "p492.007", "p469.084", "p527.055", "p467.071", "p470.084",
    "p486.024", "p499.064", "p527.006",
})

# Citations the print states wrongly, as its own incipit shows. Each is
# line -> (as printed, as meant, why).
MISPRINTS = {
    "p512.051": ("Matthew 14.43-52", "Matthew 13.43-52",
                 "Matthew 14 has 36 verses; the incipit «Յայնժամ արդարքն» is Matthew 13.43"),
    "p516.055": ("2 Kings 19.11-16", "1 Kings 19.11-16",
                 "the incipit «Եւ ասէ տէր ցեղիա» is 1 Kings (3 Kingdoms) 19.11; "
                 "2 Kings 19 has no Elijah"),
}

NUMERALS = "ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌ"
_LINE = re.compile(r"^(p\d{3}\.\d{3})\t([^\t]*)(?:\t(.*))?$")


def _same_length_period(text: str) -> str:
    """Read «։» as «.» where it stands inside a citation. Each rule keeps the length, so
    offsets still map to lines."""
    n = NUMERALS
    swap = lambda pat, t: re.sub(pat, lambda m: m.group(0).replace("։", "."), t)  # noqa: E731
    text = swap(rf"։(?=\s*[{n}]{{1,3}}\s*[.։]\s*\d)", text)                         # Ղուկ։ Բ. 22
    text = swap(rf"(?<![Ա-Ֆա-ֆ])[{n}]{{1,3}}\s*։(?=\s*\d)", text)                    # ԺԴ։ 27
    text = swap(rf"(?<![Ա-Ֆա-ֆ])[{n}]{{1,3}}\s*\.\s*\d{{1,3}}\s*։(?=\s*[Ա-Ֆ])", text)  # Զ. 18։ Փախ
    text = swap(r"Կաթ\.?\s*[աբգ]\s*։", text)                                          # Կաթ. ա։ Յովհ.
    return text


@dataclass
class PrintText:
    """The joined text. Line-final hyphens are joined; other line breaks become a space."""
    text: str
    starts: list[int] = field(repr=False)
    line_ids: list[str] = field(repr=False)

    def line_at(self, offset: int) -> str:
        return self.line_ids[bisect.bisect_right(self.starts, offset) - 1]

    def start_of(self, line_id: str) -> int:
        return self.starts[self.line_ids.index(line_id)]


def bookwide_path(path: str | None = None) -> str:
    """``path``, else ``$GRABAR_BOOKWIDE``, else ``DEFAULT_PATH``. It may not exist."""
    return path or os.environ.get(ENV_VAR) or DEFAULT_PATH


def from_lines(lines: Iterable[str]) -> PrintText:
    """Join ``pNNN.LLL<TAB>text[<TAB>readings]`` lines, first column only, with
    ``IMAGE_READINGS`` applied. Other lines are skipped."""
    buf, starts, ids, n = [], [], [], 0
    for raw in lines:
        m = _LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        lid = m.group(1)
        t = m.group(2).strip().replace("'", "՚")
        for wrong, right in IMAGE_READINGS.get(lid, ()):
            t = t.replace(wrong, right)
        starts.append(n)
        ids.append(lid)
        piece = t[:-1] if t.endswith("-") else t + " "
        buf.append(piece)
        n += len(piece)
    return PrintText(_same_length_period("".join(buf)), starts, ids)


def load(path: str | None = None) -> PrintText:
    with open(bookwide_path(path), encoding="utf-8") as f:
        return from_lines(f)
