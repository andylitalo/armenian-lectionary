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
    # The maintainer's checks for #78 part 2 (2026-12-21). p469.069 is the same reading as
    # p512.051, but here the print has ԺԳ and the transcription is wrong. p499.077: the
    # chapter letter is Գ, with an ink speck. p550.064: the top of the crop is cut off,
    # which garbled the first column; the lower halves of the letters read as given.
    "p469.069": [("ԺԴ.", "ԺԳ.")],
    "p499.077": [("ԺԴ.", "ԺԳ.")],
    "p550.064": [("Յահոռ ծառաւ եմ. մ. 8. ոոօ.եոո։", "Յակոբ ծառայ իմ. վ. 8. դրօշելոց։")],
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
    "p469.069", "p499.077", "p550.063",
})

# Citations the print states wrongly, as its own words show: every row of
# docs/verification/tonatsooyts-errata.md section 1, margin-number slips (1.1) included.
# Each is the print-citations.tsv line
# (the line of the chapter numeral; a comment gives the errata's line where it registers
# the wrong numeral on another) -> (as printed, as meant), in the source's book heads. The
# meaning is in the print's own numbering, and #78 serves it (docs/sources/print-serve.tsv).
# Why each is a misprint is said once, in the errata.
MISPRINTS = {
    "p458.081": ("Matthew 3.1-11", "Matthew 3.1-4.11"),  # errata p458.082
    "p459.015": ("St. Paul's Epistle to the Hebrews 12.17-27", "St. Paul's Epistle to the Hebrews 12.18-27"),
    "p459.026": ("St. Paul's First Epistle to the Thessalonians 4.12-18", "St. Paul's First Epistle to the Thessalonians 4.12-17"),  # errata p459.027
    "p461.007": ("Proverbs 21.16-24", "Proverbs 21.15-24"),
    "p461.066": ("St. Peter's First Epistle General 2.9-15", "St. Peter's Second Epistle General 2.9-15"),
    "p462.073": ("Proverbs 8.22-24", "Proverbs 8.22-34"),
    "p463.062": ("Acts of the Apostles 5.47-50", "Acts of the Apostles 7.47-50"),
    "p466.001": ("Ezekiel 4.16-19", "Ezekiel 3.16-19"),
    "p467.018": ("Exodus 1.10-2.10", "Exodus 1.1-2.10"),
    "p467.036": ("Job 6.13-7.13", "Job 6.2-7.13"),
    "p468.006": ("Micah 3.1-7", "Micah 4.1-7"),
    "p468.054": ("St. Paul's Second Epistle to the Corinthians 6.1-18", "St. Paul's Second Epistle to the Corinthians 6.1-7.1"),
    "p469.036": ("Job 38.1-39.36", "Job 38.1-39.35"),  # errata p469.037
    "p469.055": ("Isaiah 44.22-8", "Isaiah 43.22-44.8"),
    "p470.084": ("Job 21.1-24", "Job 21.1-34"),
    "p472.001": ("Matthew 20.29-21.47", "Matthew 20.29-21.17"),  # errata p472.002
    "p472.018": ("Matthew 21.1-10", "Matthew 21.1-9"),  # errata p472.019
    "p475.057": ("St. Paul's Epistle to the Hebrews 10.19-21", "St. Paul's Epistle to the Hebrews 10.19-31"),
    "p476.005": ("Mark 13.1-26", "Mark 14.1-26"),
    "p476.020": ("Mark 26.17-30", "Matthew 26.17-30"),  # errata p476.019
    "p476.095": ("John 14.12-15", "John 13.12-15"),
    "p477.066": ("Matthew 26.47-75", "Matthew 26.57-75"),
    "p478.078": ("Isaiah 52.13-54.12", "Isaiah 52.13-53.12"),  # errata p478.079
    "p479.057": ("Matthew 27.57-11", "Matthew 27.57-61"),
    "p480.037": ("Exodus 13.24-15.21", "Exodus 14.24-15.21"),
    "p480.046": ("Job 38.1-28", "Job 38.1-29"),  # errata p480.047
    "p480.051": ("1 Kings 2.1-22", "2 Kings 2.1-22"),  # errata p480.050
    "p484.056": ("Luke 24.13-36", "Luke 24.13-35"),  # errata p484.057
    "p485.069": ("Acts of the Apostles 3.13-31", "Acts of the Apostles 4.13-31"),
    "p486.024": ("Acts of the Apostles 13.26-33", "Acts of the Apostles 13.25-33"),  # errata p486.025
    "p487.061": ("Acts of the Apostles 5.31-6.7", "Acts of the Apostles 5.34-6.7"),
    "p489.010": ("St. Peter's First Epistle General 1.13-23", "St. Peter's First Epistle General 1.13-25"),  # errata p489.011
    "p489.016": ("Matthew 7.1-17", "Matthew 7.1-8.17"),
    "p489.040": ("Luke 6.12-45", "Luke 6.12-49"),  # errata p489.041
    "p490.002": ("Mark 4.20-30", "Mark 3.20-30"),
    "p490.006": ("Luke 7.30-50", "Luke 7.36-50"),
    "p490.012": ("St. Peter's First Epistle General 4.1-9", "St. Peter's First Epistle General 3.1-9"),
    "p490.020": ("Mark 3.31-15", "Mark 3.31-35"),  # errata p490.021
    "p490.032": ("John 4.16-42", "John 4.24-42"),
    "p490.035": ("Matthew 9.23-10.15", "Matthew 9.35-10.15"),
    "p490.048": ("St. Peter's First Epistle General 4.3-11", "St. Peter's First Epistle General 4.1-11"),  # errata p490.049
    "p490.051": ("John 4.53-54", "John 4.43-54"),
    "p490.075": ("Mark 4.21-23", "Mark 4.21-25"),  # errata p490.076
    "p491.011": ("Mark 4.26-24", "Mark 4.26-34"),  # errata p491.012
    "p491.037": ("Acts of the Apostles 14.7-18", "Acts of the Apostles 14.7-17"),  # errata p491.038
    "p491.073": ("Acts of the Apostles 15.1-20", "Acts of the Apostles 15.1-29"),  # errata p491.074
    "p491.081": ("Matthew 14.1-23", "Matthew 13.1-23"),
    "p492.004": ("John 6.39-12", "John 6.39-71"),  # errata p492.005
    "p492.015": ("Luke 11.14-52", "Luke 11.14-32"),  # errata p492.016
    "p492.020": ("St. Peter's Second Epistle General 4.10-18", "St. Peter's Second Epistle General 3.10-18"),
    "p492.023": ("John 7.1-14", "John 7.1-13"),  # errata p492.024
    "p492.029": ("Mark 6.14-23", "Mark 6.14-29"),  # errata p492.030
    "p492.055": ("St. John's First Epistle General 1.1-16", "St. John's First Epistle General 1.1-10"),  # errata p492.056
    "p492.061": ("Matthew 14.53-58", "Matthew 13.53-58"),  # errata p492.060
    "p493.015": ("Matthew 13.12-20", "Matthew 14.13-21"),
    "p493.034": ("Matthew 14.1-36", "Matthew 14.22-36"),
    "p493.043": ("Luke 14.10-21", "Luke 13.10-21"),
    "p493.063": ("Luke 14.22-35", "Luke 13.22-35"),
    "p494.029": ("Mark 8.27-9.13", "Mark 8.27-9.12"),  # errata p494.030
    "p494.036": ("Acts of the Apostles 21.1-15", "Acts of the Apostles 21.1-14"),
    "p494.053": ("Acts of the Apostles 21.15-29", "Acts of the Apostles 21.15-26"),  # errata p494.054
    "p498.076": ("Acts of the Apostles 23.12-25", "Acts of the Apostles 23.12-35"),  # errata p498.077
    "p499.010": ("Acts of the Apostles 24.1-20", "Acts of the Apostles 24.1-26"),  # errata p499.011
    "p499.063": ("Mark 12.17-34", "Mark 12.18-34"),  # errata p499.064
    "p499.068": ("Luke 20.28-21.4", "Luke 20.27-21.4"),
    "p499.080": ("Matthew 22.16-46", "Matthew 22.15-46"),
    "p500.001": ("St. Jude's General Epistle 1.16-19", "St. Jude's General Epistle 1.16"),  # errata p500.002
    "p505.023": ("St. Paul's Epistle to the Galatians 3.1-7", "St. Paul's Epistle to the Galatians 4.1-7"),
    "p505.061": ("St. Paul's Epistle to the Romans 2.12-21", "St. Paul's Epistle to the Romans 2.12-24"),  # errata p505.062
    "p506.017": ("Wisdom 7.31-21", "Wisdom 7.21-24"),  # errata p506.018
    "p506.024": ("Luke 3.14-22", "Luke 4.14-22"),
    "p506.043": ("John 3.32-34", "John 3.22-34"),
    "p507.074": ("Proverbs 15.21-25", "Proverbs 15.21-26"),  # errata p507.075
    "p508.079": ("Matthew 24.27-36", "Matthew 24.27-35"),  # errata p508.080
    "p511.010": ("St. Paul's Second Epistle to Timothy 3.10-16", "St. Paul's Second Epistle to Timothy 3.10-15"),  # errata p511.011
    "p511.023": ("Daniel 2.1-19", "Daniel 2.1-49"),  # errata p511.024
    "p512.051": ("Matthew 14.43-52", "Matthew 13.43-52"),
    "p513.017": ("St. Paul's Epistle to the Romans 15.30-16.10", "St. Paul's Epistle to the Romans 15.30-16.16"),  # errata p513.018
    "p515.024": ("Isaiah 34.20-22", "Isaiah 33.20-22"),
    "p516.055": ("2 Kings 19.11-16", "1 Kings 19.11-16"),
    "p516.092": ("Luke 4.14-23", "Luke 4.14-22"),  # errata p516.093
    "p518.014": ("Joshua 24.29-23", "Joshua 24.29-33"),  # errata p518.015
    "p518.016": ("1 Samuel 15.34-16.13", "1 Samuel 15.34-35"),  # errata p518.017; and 25.1
    "p519.082": ("St. Paul's First Epistle to the Corinthians 13.18-25", "St. Paul's First Epistle to the Corinthians 14.18-25"),  # errata p519.081
    "p520.003": ("St. Paul's First Epistle to the Corinthians 15.20-32", "St. Paul's First Epistle to the Corinthians 15.20-33"),  # errata p520.004
    "p523.057": ("St. Paul's Epistle to the Hebrews 6.16-7.7", "St. Paul's Epistle to the Hebrews 6.18-7.7"),  # errata p523.058
    "p525.019": ("Esther 10.9", "Esther 10.4-9"),
    "p525.051": ("Mark 4.26-24", "Mark 4.26-34"),  # errata p525.052
    "p525.088": ("St. Paul's Second Epistle to the Corinthians 1.1-12", "St. Paul's Second Epistle to the Corinthians 1.1-11"),  # errata p525.089
    "p526.033": ("Matthew 24.34-39", "Matthew 23.34-39"),
    "p526.053": ("Acts of the Apostles 14.25-33", "Acts of the Apostles 13.25-33"),
    "p528.024": ("Mark 8.23-26", "Mark 8.22-26"),
    "p528.028": ("St. Paul's Second Epistle to the Corinthians 9.19-10.6", "St. Paul's Second Epistle to the Corinthians 9.10-10.6"),
    "p532.015": ("John 12.23-33", "John 12.28-33"),  # errata p532.016
    "p534.015": ("Matthew 16.13-12", "Matthew 16.13-19"),  # errata p534.016
    "p534.054": ("John 19.10-22", "John 19.16-22"),
    "p535.053": ("Mark 10.28-33", "Mark 10.28-34"),
    "p536.050": ("St. Paul's Epistle to the Romans 8.10-26", "St. Paul's Epistle to the Romans 8.18-26"),
    "p537.002": ("Isaiah 44.16-21", "Isaiah 43.16-21"),
    "p537.057": ("St. Paul's First Epistle to the Corinthians 12.5-11", "St. Paul's First Epistle to the Corinthians 12.4-11"),
    "p537.088": ("St. Paul's Epistle to the Hebrews 10.32-30", "St. Paul's Epistle to the Hebrews 10.32-36"),  # errata p537.089
    "p537.090": ("Luke 10.21-23", "Luke 10.21-24"),  # errata p537.091
    "p538.051": ("St. Paul's Epistle to the Ephesians 3.7-13", "St. Paul's Epistle to the Ephesians 4.7-13"),
    "p540.038": ("Proverbs 15.27-22", "Proverbs 15.27-32"),  # errata p540.039
    "p540.083": ("St. Paul's Epistle to the Ephesians 4.1-10", "St. Paul's Epistle to the Ephesians 3.1-10"),
    "p541.036": ("Luke 8.40-47", "Luke 8.40-48"),  # errata p541.037
    "p542.033": ("Matthew 19.27-23", "Matthew 19.27-29"),  # errata p542.034
    "p542.045": ("Wisdom 9.12-10.2", "Wisdom 9.13-10.2"),  # errata p542.046
    "p542.051": ("John 1.35-31", "John 1.35-51"),  # errata p542.052
    "p544.029": ("Hosea 13.6-8", "Hosea 14.6-8"),
    "p544.064": ("St. Paul's Epistle to the Philippians 3.1-7", "St. Paul's Epistle to the Philippians 4.1-7"),
    "p545.002": ("St. Paul's First Epistle to the Thessalonians 3.1-11", "St. Paul's First Epistle to the Thessalonians 4.1-11"),
    "p547.021": ("St. Paul's First Epistle to the Corinthians 3.9-16", "St. Paul's First Epistle to the Corinthians 4.9-16"),
    "p547.023": ("Mark 9.32-37", "Mark 9.32-36"),  # errata p547.024
    "p547.085": ("St. Paul's Epistle to the Hebrews 3.16-5.10", "St. Paul's Epistle to the Hebrews 4.16-5.10"),
    "p548.041": ("Ezekiel 33.23-27", "Ezekiel 34.23-27"),
    "p549.038": ("St. Paul's Epistle to the Hebrews 7.20-8.13", "St. Paul's Epistle to the Hebrews 7.26-8.13"),
}

# The status of each misprint's correction (#81, ``ReadingsRefs[i].correction``): ``printed``
# where the print's own words settle the number, as for every row of MISPRINTS but these,
# whose correction another book settles or which the errata infers: line -> why.
INFERRED_MISPRINTS = {
    "p518.016": "errata section 1: inferred from the print's own evidence, not seen; the "
                "words close 25:1 too, and the Ճաշոց reads 15:34-35 and 25:1",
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
