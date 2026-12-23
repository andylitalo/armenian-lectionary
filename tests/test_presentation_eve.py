"""The winter fixed-feast collisions, against the Tōnats'oyts rather than the cache.

Three rules, each stated by the printed book and each reaching year types the 2001-2026
ground truth never saw, so none of this needs ``dev/reference_data/``:

* **Feb 13, the eve of the Presentation of the Lord.** The day's own readings, then the six
  readings of the eve (First Volume p462.056-p463.009). Every position Feb 13 can take
  against Easter is swept: Easter-37 (Easter Mar 22, common year) to Easter-71 (Apr 25).
* **Jan 13, the eighth day of the Nativity.** The octave day's own office whatever movable
  day it meets, the first two days of the Fast of the Catechumens included (p464.003-008;
  Second Volume p557.013, p560.029, p564.017, p566.058) -- all but the one position where
  it is the Barekendan Sunday itself, which stays a labeled best guess.
* **The Nativity of John the Forerunner**, moved to the Saturday after the Fast of the
  Catechumens in the three earliest year types (Second Volume p557.021, p560.034, p562.011).

Source record: docs/sources/verification-verify-presentation-eve.md.
"""

import calendar
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine                                       # noqa: E402
from dev import source_corrections                                           # noqa: E402

EVE = list(engine._PRESENTATION_EVE_BLOCK)
OCTAVE = ["Luke 2.8-14", "Luke 2.15-20", "Luke 3.1-4.13",
          "St. Paul's Epistle to the Colossians 2.8-15", "Luke 2.21"]
JOHN = ["Proverbs 8.4-11", "Malachi 4.4-6", "Isaiah 40.3-5",
        "Acts of the Apostles 13.25-33", "Luke 1.57-80"]


def _offset(d):
    return (d - engine.calculate_gregorian_easter(d.year)).days


def _years_by_offset(month, day, first=1900, last=2700):
    """Easter offset of (month, day) -> the years in [first, last] it occurs in."""
    out = {}
    for y in range(first, last + 1):
        out.setdefault(_offset(datetime.date(y, month, day)), []).append(y)
    return out


FEB13 = _years_by_offset(2, 13)
JAN13 = _years_by_offset(1, 13)


class TestEveOfThePresentation(unittest.TestCase):

    def test_every_position_feb_13_can_take_occurs_in_the_sweep(self):
        # Easter Mar 22 (common) .. Apr 25 (common) = Easter-37 .. Easter-71: the 35 year
        # types Ա-Փ. Easter-72 would be a leap year with Easter on Apr 25 (the leap-only
        # type Ք, p.638); the Gregorian calendar has none in 1583-3000.
        self.assertEqual(sorted(FEB13), list(range(-71, -36)))

    def test_feb_13_is_the_days_own_readings_then_the_eve(self):
        for off, years in sorted(FEB13.items()):
            for y in (years[0], years[-1]):
                d = datetime.date(y, 2, 13)
                res = engine._compute_lectionary(d)
                with self.subTest(offset=off, year=y):
                    self.assertIn(res["Source"],
                                  ("validated-table", "first-volume-composite"))
                    refs = res["ReadingsList"]
                    self.assertEqual(refs[-len(EVE):], EVE,
                                     "the six readings of the eve close the day, in order")
                    own = refs[:-len(EVE)]
                    self.assertFalse(set(own) & set(EVE))
                    base = engine._presentation_eve_base(d)
                    self.assertIsNotNone(base)
                    fold = source_corrections.apply_cohort_corrections
                    self.assertEqual(fold(own), fold(base[1]),
                                     "the day's own readings are the rule's, unreduced")

    def test_the_rule_reproduces_every_validated_entry(self):
        # The PrLE entries were learned from sacredtradition.am; the rule is the book's.
        # They must say the same thing wherever both speak (up to the reviewed cohort
        # versification, which the table keeps in the source site's numbering).
        fold = source_corrections.apply_cohort_corrections
        table = engine._TABLES["PrLE"]
        self.assertTrue(table)
        for key, entry in table.items():
            off = int(key.split(":")[1])
            d = datetime.date(FEB13[off][0], 2, 13)
            with self.subTest(key=key):
                self.assertEqual(fold(engine._presentation_eve_composite(d)),
                                 fold(entry["readings"]))

    def test_the_rule_tier_is_source_derived_not_a_guess(self):
        d = datetime.date(2027, 2, 13)                 # Easter-43, St. Theodore
        res = engine._compute_lectionary(d)
        self.assertEqual(res["Source"], "first-volume-composite")
        self.assertEqual(res["Confidence"], "source-derived")
        self.assertIn("pp.462-463", res["Note"])

    def test_no_feb_13_is_withheld(self):
        for off, years in FEB13.items():
            for y in years:
                res = engine._compute_lectionary(datetime.date(y, 2, 13))
                self.assertNotEqual(res["Source"], "algorithmic-estimate", (off, y))

    def test_thaddeus_and_sandukht_on_the_latest_easter(self):
        # Second Volume, year type Փ, p636.015-016: "13. Շբ. ԲՁ. Թադէոսի առաքելոյն եւ
        # Սանդխտոյ կուսին". Proper: First Volume p517.026-034.
        for y in FEB13[-71]:
            res = engine._compute_lectionary(datetime.date(y, 2, 13))
            self.assertEqual(res["Source"], "first-volume-composite", y)
            self.assertEqual(res["ReadingsList"], [
                "Wisdom 1.1-7", "Jeremiah 16.16-21",
                "St. Paul's First Epistle to the Corinthians 12.28-13.10",
                "Luke 9.1-6"] + EVE, y)
            self.assertIn("Thaddeus", res["Liturgical Day"], y)

    def test_the_observances_the_second_volume_moves_onto_feb_13(self):
        # Ճ p597.049: the Ghevondians, from Tuesday. Վ p622.060: Jonah, from Friday.
        ghevond = engine._compute_lectionary(datetime.date(FEB13[-55][0], 2, 13))
        self.assertIn("Ghevond", ghevond["Liturgical Day"])
        self.assertEqual(ghevond["ReadingsList"][-6:], EVE)
        self.assertEqual(len(ghevond["ReadingsList"]), 5 + 6)
        jonah = engine._compute_lectionary(datetime.date(FEB13[-66][0], 2, 13))
        self.assertEqual(jonah["ReadingsList"], ["Jonah 1.1-4.11"] + EVE)

    def test_the_days_of_the_fast_with_no_readings_carry_the_eve_alone(self):
        # "ընթերցմունք ոչ գոն" (p463.083): Monday-Wednesday of the Fast of the Catechumens.
        for off in (-69, -68, -67):
            res = engine._compute_lectionary(datetime.date(FEB13[off][0], 2, 13))
            self.assertEqual(res["ReadingsList"], EVE, off)


class TestTheTruncatedEveIsCompletedOnRead(unittest.TestCase):

    _GHEVOND = ["Wisdom 5.15-22", "Isaiah 35.1-2", "Isaiah 61.6-7",
                "St. Peter's First Epistle General 1.3-9", "Luke 12.4-10"]

    def test_the_cut_record_is_completed(self):
        fixed = source_corrections.apply_presentation_eve_completion(
            "2012-02-13", self._GHEVOND + ["Leviticus 12.6-8"])
        self.assertEqual(fixed, self._GHEVOND + EVE)

    def test_nothing_else_is_touched(self):
        f = source_corrections.apply_presentation_eve_completion
        whole = self._GHEVOND + EVE
        self.assertEqual(f("2012-02-13", whole), whole)            # already complete
        cut = self._GHEVOND + ["Leviticus 12.6-8"]
        self.assertEqual(f("2013-02-13", cut), cut)                # not a registered day
        self.assertEqual(f("2012-02-13", self._GHEVOND), self._GHEVOND)
        self.assertEqual(f("2012-02-13", []), [])

    def test_the_registry_and_the_engine_name_the_same_six_readings(self):
        self.assertEqual(list(source_corrections.PRESENTATION_EVE_BLOCK), EVE)


class TestEighthDayOfTheNativity(unittest.TestCase):

    def test_jan_13_is_the_octave_day_wherever_it_is_not_the_barekendan(self):
        for off, years in sorted(JAN13.items()):
            if off == -70:
                continue
            for y in (years[0], years[-1]):
                res = engine._compute_lectionary(datetime.date(y, 1, 13))
                with self.subTest(offset=off, year=y):
                    self.assertEqual(res["Source"], "validated-table")
                    self.assertEqual(res["ReadingsList"], OCTAVE)

    def test_the_year_types_the_cache_never_saw(self):
        # Easter-72, a Friday (Ե, p566.058): not the ferial Friday the Easter key holds.
        # Easter-69 / -68, in the Fast of the Catechumens (Բ p560.029, Ա p557.013): the
        # Nativity is kept "with office and Liturgies" (p464.006-007), not an empty day.
        for off in (-72, -71, -69, -68):
            self.assertIn(off, JAN13)
            y = JAN13[off][0]
            res = engine._compute_lectionary(datetime.date(y, 1, 13))
            self.assertEqual(res["ReadingsList"], OCTAVE, (off, y))
            self.assertIn("Eighth day of Nativity", res["Liturgical Day"], (off, y))

    def test_the_other_days_of_that_fast_stay_without_readings(self):
        y = JAN13[-68][0]                                # year type Ա: fast Jan 12-16
        for day in (14, 15):
            res = engine._compute_lectionary(datetime.date(y, 1, day))
            self.assertEqual(res["ReadingsList"], [], day)

    def test_the_barekendan_collision_follows_inferred_rule_ir4(self):
        # Գ p562.006-008 names both on the day and prints no rubric for which Midday
        # is read. Inferred rule IR-4 (adopted 2026-12-09): both sets whole, the octave
        # day's first, then the Barekendan's three.
        for y in JAN13[-70]:
            res = engine._compute_lectionary(datetime.date(y, 1, 13))
            self.assertEqual(res["Source"], "generative-composite")
            self.assertEqual(res["Confidence"], "inferred-rule")
            self.assertIn("IR-4", res["Note"])
            self.assertIn("docs/sources/inferred-rules.md", res["Note"])
            self.assertEqual(res["ReadingsList"], [
                "Luke 2.8-14", "Luke 2.15-20", "Luke 3.1-4.13",
                "St. Paul's Epistle to the Colossians 2.8-15", "Luke 2.21",
                "Isaiah 61.10-62.9", "St. Paul's Second Epistle to Timothy 2.15-26",
                "John 6.15-21"], y)

    def test_the_addition_is_registered_against_the_source(self):
        # sacredtradition.am's 2008-01-13 (the one cached day): the octave's Gospels and
        # the Barekendan's three, without the Naming's Epistle and Gospel.
        source = ["Luke 2.8-14", "Luke 2.15-20", "Luke 3.1-4.13", "Isaiah 61.10-62.9",
                  "St. Paul's Second Epistle to Timothy 2.15-26", "John 6.15-21"]
        added = source_corrections.INFERRED_RULE_ADDITIONS
        self.assertEqual(sorted(i for i, v in added.items() if v[0] == "IR-4"),
                         ["2008-01-13"])
        self.assertEqual(
            source_corrections.apply_inferred_rule_additions("2008-01-13", source),
            engine._compute_lectionary(datetime.date(2008, 1, 13))["ReadingsList"])


class TestJohnTheForerunnerMovedOutOfTheFast(unittest.TestCase):

    def test_the_saturday_after_the_fast_in_the_three_earliest_year_types(self):
        seen = set()
        for y in range(1900, 2701):
            eve = engine._fast_of_catechumens_eve(y)
            if eve.month != 1 or eve.day > 13:
                continue
            seen.add(eve.day)
            d = eve + datetime.timedelta(days=6)        # the Saturday after the fast
            res = engine._compute_lectionary(d)
            with self.subTest(year=y):
                self.assertEqual(res["Source"], "validated-composite")
                self.assertEqual(res["ReadingsList"], JOHN)
                self.assertIn("John the Forerunner", res["Liturgical Day"])
        self.assertEqual(seen, {11, 12, 13})             # Ա p557.021, Բ p560.034, Գ p562.011

    def test_an_ordinary_year_is_untouched(self):
        self.assertFalse(any(
            engine._john_forerunner_displaced_by_fast(datetime.date(2019, 1, day))
            for day in range(1, 32)))
        self.assertTrue(calendar.isleap(2008))           # 2008: Easter Mar 23, leap
        self.assertTrue(
            engine._john_forerunner_displaced_by_fast(datetime.date(2008, 1, 19)))


if __name__ == "__main__":
    unittest.main()
