"""Calendar positions the full sweep of 2026-12 found wrong only in year types with no cached
year, so no oracle test can see them. Each is stated here over 1924-2532 against the print.

- The Wednesdays and Fridays after the Nativity octave are read by their own ordinal
  (p460.005, p460.026), also in section Լ, where the octave ends on a Friday.
- The Barekendan of the Catechumens (Easter-70) and the two Sundays after it are numbered
  from the first Sunday after January 13 (p459.077; Second Volume p591.005, p593.005,
  p608.016).
- April 6 keeps the movable day's season (p486.057-064).
- The weekly fast is served on the Wednesday and Friday after the Ascension and on a Friday
  December 9, and not on the Assumption octave's Wednesday and Friday.
- November 25 in pair ՂՁ names Juliana alone (inferred rule IR-1).

Self-contained: no reference cache.
"""

import collections
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine                                  # noqa: E402
from armenian_lectionary.engine import (                                # noqa: E402
    calculate_gregorian_easter, compute_armenian_lectionary)

FROM, TO = 1924, 2532
ORDINALS = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh")


def _day(d):
    return compute_armenian_lectionary(d)


def _days(start, end):
    d = start
    while d <= end:
        yield d
        d += datetime.timedelta(days=1)


class TestTheAfterOctaveWeekdaysAreReadByTheirOrdinal(unittest.TestCase):
    """The n-th Wednesday (Friday) after the octave reads the pattern's n-th, n <= 3.

    Section Լ (Easter April 2; April 1 in a leap year): the octave day, January 13, is a
    Friday, so Friday January 20 is the FIRST Friday (p582.017-036) and reads 1 Timothy
    4.1-12 and John 2.23-3.12 (p460.005-011). The Easter-band key served the Second Friday's
    set there until 3.0.0; the forward Wednesday/Friday key now outranks it.
    """

    LAMED_YEARS = (1956, 1961, 2040, 2051, 2108, 2113, 2192, 2260, 2265, 2271, 2328, 2333,
                   2412, 2417, 2423, 2496)
    FIRST_FRIDAY = ["1 Timothy 4.1-12", "John 2.23-3.12"]
    SECOND_FRIDAY = ["2 Timothy 2.3-14", "John 5.31-47"]

    def _printed(self, d):
        return [r["printed"] for r in _day(d)["ReadingsRefs"]]

    def test_january_20_in_section_lamed_is_the_first_friday(self):
        for year in self.LAMED_YEARS:
            d = datetime.date(year, 1, 20)
            with self.subTest(date=d):
                self.assertEqual((calculate_gregorian_easter(year) - d).days, 72)
                self.assertEqual(self._printed(d), self.FIRST_FRIDAY)

    def test_the_summer_borrowing_still_reads_the_second_friday_once(self):
        """IR-3 counts what January read, so it does not shift: the summer still reads the
        Second Friday. Each of the two is now read once in the year (before 3.0.0 the
        Second was read twice and the First never)."""
        for year in self.LAMED_YEARS:
            with self.subTest(year=year):
                served = [(d.month, self._printed(d))
                          for d in _days(datetime.date(year, 1, 1),
                                         datetime.date(year, 12, 31))
                          if d.weekday() == 4
                          and self._printed(d) in (self.FIRST_FRIDAY, self.SECOND_FRIDAY)]
                self.assertEqual(served, [(1, self.FIRST_FRIDAY), (8, self.SECOND_FRIDAY)])

    def test_every_nth_wednesday_and_friday_reads_one_set(self):
        sets = collections.defaultdict(set)
        for year in range(FROM, TO + 1):
            eve = calculate_gregorian_easter(year) - datetime.timedelta(days=70)
            count = {2: 0, 4: 0}
            for d in _days(datetime.date(year, 1, 14), eve):
                if d.weekday() not in count:
                    continue
                count[d.weekday()] += 1
                n = count[d.weekday()]
                if n > 3:
                    continue
                res = _day(d)
                # A day another observance shares (the Presentation, the eve of it, John
                # the Forerunner's feast) reads that observance's readings too.
                if res["ObservanceIds"] not in (["wednesday_fast"], ["friday_fast"]):
                    continue
                sets[(d.weekday(), n)].add(tuple(r["printed"] for r in res["ReadingsRefs"]))
        self.assertEqual(sorted(sets), [(2, 1), (2, 2), (2, 3), (4, 1), (4, 2), (4, 3)])
        for key, found in sets.items():
            with self.subTest(weekday=key[0], n=key[1]):
                self.assertEqual(len(found), 1, sorted(found))


class TestTheSundaysAfterTheOctaveAreCountedFromIt(unittest.TestCase):
    """Every Sunday from January 14 to Easter-56 that carries a "Sunday after Nativity"
    label carries the count of Sundays from the first after January 13.

    The Barekendan of the Catechumens (Easter-70) is the Second Sunday in sections Հ
    (p591.005) and Ձ (p593.005), the Third in Ո (p608.016). The Easter-band keys it is
    looked up by also hold other sections' years, whose Barekendan is the Third or Fourth;
    until 3.0.0 the stored ordinal was served, one too high, and carried on to -63 and -56.
    """

    CASES = (
        ("1947-01-26", "second_sunday_after_nativity"),   # Հ, -70
        ("1947-02-02", "third_sunday_after_nativity"),    # Հ, -63
        ("1947-02-09", "fourth_sunday_after_nativity"),   # Հ, -56
        ("1985-01-27", "second_sunday_after_nativity"),   # Ձ, -70
        ("1963-02-03", "third_sunday_after_nativity"),    # Ո, -70
        ("1963-02-10", "fourth_sunday_after_nativity"),   # Ո, -63
        ("1963-02-17", "fifth_sunday_after_nativity"),    # Ո, -56
        ("2036-02-03", "third_sunday_after_nativity"),    # Ո, -70: the next in range
        ("2042-01-26", "second_sunday_after_nativity"),   # Հ, -70
    )

    def test_the_three_sections(self):
        for iso, sid in self.CASES:
            with self.subTest(date=iso):
                self.assertEqual(_day(datetime.date.fromisoformat(iso))["ObservanceIds"][0],
                                 sid)

    def test_the_readings_did_not_move(self):
        """The Barekendan's readings follow its stored coordinate, which was right."""
        base = _day(datetime.date(2014, 2, 9))      # Ո-like band, cached: Third, -70
        for iso in ("1963-02-03", "1952-02-03"):
            with self.subTest(date=iso):
                self.assertEqual(_day(datetime.date.fromisoformat(iso))["ReadingsList"],
                                 base["ReadingsList"])

    def test_every_sunday_carries_the_count(self):
        checked = 0
        for year in range(FROM, TO + 1):
            last = calculate_gregorian_easter(year) - datetime.timedelta(days=56)
            n = 0
            for d in _days(datetime.date(year, 1, 14), last):
                if d.weekday() != 6:
                    continue
                n += 1
                ids = _day(d)["ObservanceIds"]
                family = [i for i in ids if i.endswith("_sunday_after_nativity")]
                if not family:
                    continue
                checked += 1
                with self.subTest(date=d):
                    self.assertEqual(family, [f"{ORDINALS[n - 1].lower()}_sunday_after_nativity"])
        self.assertEqual(checked, 2849)


class TestAprilSixthKeepsTheMovableDaysSeason(unittest.TestCase):
    """April 6 has a նախատօնակ in its evening and no reading, "on whatever day it falls"
    (p486.057-064): the day is the movable day's, and so is its season. Its AnnE coordinate
    gave it "Annunciation" at the eight offsets the table holds until 3.0.0."""

    def test_every_april_sixth(self):
        for year in range(FROM, TO + 1):
            d = datetime.date(year, 4, 6)
            offset = (d - calculate_gregorian_easter(year)).days
            with self.subTest(date=d, offset=offset):
                self.assertEqual(_day(d)["Season"], engine._easter_season(offset))

    def test_april_seventh_is_still_the_annunciation(self):
        for year in (2001, 2015, 2026, 2027):
            with self.subTest(year=year):
                self.assertEqual(_day(datetime.date(year, 4, 7))["Season"], "Annunciation")


class TestTheWeeklyFastAfterTheAscension(unittest.TestCase):
    """The weekly fasts begin again on the Friday after the Ascension (p498.005); its
    Wednesday and Friday (Easter+45, +47) keep them beside the Eastertide day count. A
    Friday December 9 is the weekly Friday fast. The Assumption octave names no fast
    (p524.087-089), so its Wednesday and Friday carry none."""

    def _fast_ids(self, d):
        return [o["id"] for o in _day(d)["Observances"] if o["is_fast"]]

    def test_easter_plus_45_and_47(self):
        for year in (1924, 2026, 2027, 2532):
            easter = calculate_gregorian_easter(year)
            for offset, sid, count in ((45, "wednesday_fast", "forty_sixth_day_of_eastertide"),
                                       (47, "friday_fast", "forty_eighth_day_of_eastertide")):
                d = easter + datetime.timedelta(days=offset)
                with self.subTest(date=d):
                    res = _day(d)
                    self.assertEqual(res["ObservanceIds"], [count, sid])
                    self.assertEqual(self._fast_ids(d), [sid])

    def test_a_friday_december_ninth(self):
        for year in (2005, 2011, 2016, 2022):
            d = datetime.date(year, 12, 9)
            with self.subTest(date=d):
                self.assertEqual(_day(d)["ObservanceIds"],
                                 ["friday_fast", "feast_of_the_conception_of_st_mary"])

    def test_not_the_assumption_octave(self):
        for d in (datetime.date(2020, 8, 19), datetime.date(2020, 8, 21),
                  datetime.date(2026, 8, 19), datetime.date(2026, 8, 21)):
            with self.subTest(date=d):
                self.assertEqual(d.weekday() in (2, 4), True)
                self.assertEqual(self._fast_ids(d), [])


class TestJulianaAloneInPairGhatDza(unittest.TestCase):
    """Pair ՂՁ (Easter April 7, leap year): the ՂՁ note keeps Abraham, Khoren and
    Astvatsatur on August 5 (p593.046-056), so November 25 (p594.041-044) names Juliana
    alone, by inferred rule IR-1. Her readings, as before."""

    YEARS = (1996, 2080, 2148, 2216, 2368, 2452, 2520)

    def test_november_25(self):
        for year in self.YEARS:
            d = datetime.date(year, 11, 25)
            with self.subTest(date=d):
                res = _day(d)
                self.assertEqual(res["ObservanceIds"], ["virgins_juliana_and_basilla"])
                self.assertEqual(res["Confidence"], "inferred-rule")
                self.assertIn("IR-1", res["Note"])
                self.assertEqual(res["ReadingsList"],
                                 _day(datetime.date(2026, 11, 23))["ReadingsList"])

    def test_august_5_keeps_them(self):
        for year in self.YEARS:
            with self.subTest(year=year):
                self.assertEqual(_day(datetime.date(year, 8, 5))["ObservanceIds"],
                                 ["abraham_and_khoren_moneyless_and_theodoron"])

    def test_a_common_year_of_the_section_keeps_the_printed_row(self):
        """Easter April 7 in a common year (1985, 2075): Aug 5 is Eugenius's, so Nov 25 names
        Juliana's companions as printed."""
        for year in (1985, 2075):
            with self.subTest(year=year):
                self.assertEqual(calculate_gregorian_easter(year), datetime.date(year, 4, 7))
                self.assertEqual(_day(datetime.date(year, 11, 25))["ObservanceIds"],
                                 ["virgins_juliana_and_basilla_with_abraham_and_khoren"])


if __name__ == "__main__":
    unittest.main()
