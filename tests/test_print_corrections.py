"""Corrections decided on 2026-12-09 from the printed Տօնացոյց and the official Օրացոյց.

One class per correction. Each states what the print has, on which lines, and checks the
engine over the whole supported range; none needs the reference cache. The decisions and
the calendar entries behind them are in ``docs/sources/inferred-rules.md`` and, outside
this repository, ``church/docs/lectionary-verification/`` (``decisions.json``,
``oratsuyts-checks.md``).

Where a correction departs from sacredtradition.am it is registered in
``dev/source_corrections.py``, so the oracle tests compare against the corrected source
and nothing passes silently.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from armenian_lectionary import engine  # noqa: E402
from dev import source_corrections  # noqa: E402


def _days(first=None, last=None):
    d = datetime.date(first or engine.MIN_YEAR, 1, 1)
    end = datetime.date(last or engine.MAX_YEAR, 12, 31)
    while d <= end:
        yield d
        d += datetime.timedelta(days=1)


def _served(iso):
    return engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso))


class TestGregoryTheTheologianReadsActs20(unittest.TestCase):
    """First Volume p462.023-025: «Գործք. Ի. 25 ... վ. 32». Chapter Ի is 20."""

    CANON = ["Proverbs 8.33-36", "Hosea 10.12", "Amos 5.10-14",
             "Acts of the Apostles 20.25-32", "John 10.11-16"]

    def test_his_own_day_in_winter_and_in_summer(self):
        for iso in ("2020-02-01", "2021-07-31", "2025-02-01", "2016-07-30"):
            self.assertEqual(_served(iso)["ReadingsList"], self.CANON, iso)

    def test_acts_2_is_served_on_no_day(self):
        days = 0
        for d in _days():
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertNotIn("Acts of the Apostles 2.25-32", got, d.isoformat())
            days += "Acts of the Apostles 20.25-32" in got
        self.assertEqual(days, 18)

    def test_every_tier_holds_the_same_canon(self):
        for zone, saints in engine._SAINT_READINGS.items():
            if "gregory_of_theologian" in saints:
                self.assertEqual(saints["gregory_of_theologian"], self.CANON, zone)

    def test_the_source_is_corrected_only_inside_the_canon(self):
        fix = source_corrections.apply_citation_corrections
        site = [r.replace("20.25-32", "2.25-32") for r in self.CANON]
        self.assertEqual(fix(site), self.CANON)
        self.assertEqual(fix(self.CANON), self.CANON)
        alone = ["Acts of the Apostles 2.25-32", "John 1.1-17"]
        self.assertEqual(fix(alone), alone)


class TestSaturdayOfEasterWeekReadsJamesToVerse26(unittest.TestCase):
    """First Volume p486.036-037: the Midday Catholic epistle ends «վ. 26 մեռեալ են»."""

    def test_every_saturday_of_easter_week(self):
        for year in range(engine.MIN_YEAR, engine.MAX_YEAR + 1):
            d = engine.calculate_gregorian_easter(year) + datetime.timedelta(days=6)
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertIn("St. James General Epistle 2.14-26", got, d.isoformat())
            self.assertNotIn("St. James General Epistle 2.14-20", got, d.isoformat())
            # Between the day's Acts and its Midday Gospel, as the print has it.
            i = got.index("St. James General Epistle 2.14-26")
            self.assertEqual(got[i - 1], "Acts of the Apostles 5.12-33", d.isoformat())
            self.assertEqual(got[i + 1], "John 21.15-25", d.isoformat())

    def test_the_short_reading_is_served_on_no_day(self):
        for d in _days():
            self.assertNotIn("St. James General Epistle 2.14-20",
                             engine._compute_lectionary(d)["ReadingsList"], d.isoformat())

    def test_the_source_is_corrected_only_on_that_day(self):
        fix = source_corrections.apply_citation_corrections
        site = ["Acts of the Apostles 5.12-33", "St. James General Epistle 2.14-20",
                "John 21.15-25"]
        self.assertEqual(fix(site)[1], "St. James General Epistle 2.14-26")
        alone = ["St. James General Epistle 2.14-20"]
        self.assertEqual(fix(alone), alone)


if __name__ == "__main__":
    unittest.main()
