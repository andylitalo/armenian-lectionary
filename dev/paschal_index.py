"""Decoder / validator for the Տօնացոյց Great Paschal Cycle index
(`docs/sources/great_paschal_cycle_index.csv`).

What the table is
-----------------
A perpetual (532-year) index from the Տօնացոյց's appendix. For each civil year it
gives two Armenian-letter codes:

* **Veradir** (Վերադիր, "epact") — the lunar position in the 19-year Metonic cycle.
  Purely periodic with period 19; fully determined by ``(year - 1909) % 19``.
* **Taregir** (Տարեգիր, "year-letter" / Dominical letter) — decoded below.

Key finding: the Taregir is an **Armenian-alphabet code for the JULIAN-calendar
Easter date**. Letter position k (Ա=1 … Փ=35) == Julian Easter on (March 21 + k):

    Ա→Mar22  Բ→Mar23  Գ→Mar24 … Ժ→Mar31  Ի→Apr1 … Փ→Apr25

i.e. the 35 possible Julian Easter dates in order. Leap years carry **two** letters;
the *second* is the Easter-date code, the first is the bissextile/solar (weekday)
adjustment: always the letter after the second, with ``Ք`` (the leap-year twin of ``Փ``,
see ``docs/sources/second_volume_index.md``) after ``Փ``. ``taregir_pair_for`` gives
both. This is verified against the OCR'd CSV, now 171 / 171. The transcription had
three errors the closed form caught: 2034 (CSV ``Ջ`` vs computed ``Զ``; independently
confirmed because 2062, also ``Ջ``, has Julian Easter Apr 17, the true ``Ջ`` date), and
1956 and 2040 (CSV ``ԻՑ`` vs ``ՒՑ``: the first letter of a leap pair, which this
validator once left unchecked).

Consequence for the engine (Julian vs Gregorian)
------------------------------------------------
The Taregir tracks **Orthodox/Julian** Easter, while the engine (and
sacredtradition.am) target **Gregorian** Easter — so same-Taregir years can have
different Gregorian Easters and the Taregir is NOT a usable Gregorian year-key.

BUT the lectionary splits cleanly:
  * MOVABLE propers are indexed by **Easter-OFFSET** (days from Easter) and are
    CALENDAR-INDEPENDENT — "Easter-40" is the same liturgical day with the same
    readings in either reckoning. The engine already keys these (``E``/``EB``).
  * FIXED feasts (civil dates) and their COLLISIONS with movable days are
    calendar-specific (the canon rules in ``docs/sources/``).

So a *Julian* source of movable propers (the Տօնացոյց's per-letter "Second Volume"),
re-indexed by Easter-offset via this decoder, transfers to the *Gregorian* engine for
free — the practical route to fill the Easter-offsets the Gregorian cache
under-samples (the single-sample 2008 / 2011 ceiling) without more Gregorian data.
"""
from __future__ import annotations

import csv
import datetime
import os

# Armenian alphabet, in order; position k (1-based) == Julian Easter on Mar 21 + k.
ALPHA = "ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌՍՎՏՐՑՒՓ"
# The 36 calendar letters (as docs/sources/second_volume_index.csv): ALPHA plus Ք, which
# is never an Easter-date code, only the first letter of the leap pair whose second is Փ.
LEAP_ALPHA = ALPHA + "Ք"

CSV_PATH = os.path.join(os.path.dirname(__file__), os.pardir,
                        "docs", "sources", "great_paschal_cycle_index.csv")


def julian_easter(year: int) -> datetime.date:
    """Easter in the JULIAN calendar (Meeus's Julian algorithm), returned as a
    `date` whose (month, day) are the Julian-calendar values."""
    a, b, c = year % 4, year % 7, year % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    f = d + e + 114
    return datetime.date(year, f // 31, f % 31 + 1)


def julian_easter_gregorian(year: int) -> datetime.date:
    """The Julian (Orthodox) Easter expressed as the equivalent GREGORIAN date
    (valid 1900-2099, where the Julian-Gregorian gap is 13 days)."""
    return julian_easter(year) + datetime.timedelta(days=13)


def taregir_for(year: int) -> str:
    """The Easter-date Taregir letter for `year` (the second letter in leap years),
    computed from the Julian Easter date — a closed form for the whole table.

    Do NOT use this to pick which Second Volume SECTION a civil year serves (the laydown,
    docs/sources/second_volume_laydown.tsv) -- that answers a different
    question and gives a different letter in EVERY supported year (0/27 agree, checked).
    `taregir_for` reports what the OLD Julian perpetual table (printed p.637; p.641 of the scanned PDF) would have called
    `year`; the engine serves the REFORMED Gregorian Easter instead (Armenian since 1923,
    see engine.calculate_gregorian_easter), so the section to use is the one whose OWN
    printed Easter label -- itself just an alphabetic encoding of "days after March 21"
    (see ALPHA above) -- matches `year`'s REFORMED Easter, not its Julian one. That is what
    the laydown's ``easter_md`` keys do (dev/build_cycles_from_laydown.py,
    engine._cycle_record); see docs/observance-name-corrections.md section 7d."""
    k = (julian_easter(year) - datetime.date(year, 3, 21)).days
    return ALPHA[k - 1]


def taregir_pair_for(year: int) -> str:
    """The Taregir as the table prints it: one letter in a common year; in a Julian leap
    year two, the letter after ``taregir_for(year)`` (Ք after Փ) and then that letter."""
    code = taregir_for(year)
    if year % 4:
        return code
    return LEAP_ALPHA[LEAP_ALPHA.index(code) + 1] + code


def validate_csv(path: str = CSV_PATH) -> list[tuple[int, str, str]]:
    """Compare the closed-form Taregir against the OCR'd CSV, both letters of a leap
    pair; return the list of (year, csv_taregir, expected_taregir) mismatches."""
    mism = []
    with open(path, encoding="utf-8") as f:
        next(f)
        for row in csv.reader(f):
            if not row or not row[0].strip():
                continue
            year, tar = int(row[0]), row[1].strip()
            exp = taregir_pair_for(year)
            if tar != exp:
                mism.append((year, tar, exp))
    return mism


if __name__ == "__main__":
    bad = validate_csv()
    n = sum(1 for _ in open(CSV_PATH, encoding="utf-8")) - 1
    print(f"validated {n} years; {len(bad)} mismatch(es)")
    for year, tar, exp in bad:
        je = julian_easter_gregorian(year)
        print(f"  {year}: CSV {tar!r} vs computed {exp!r} "
              f"[Julian Easter = {je:%b %d} Gregorian]")
