"""The Fast of the Catechumens on the Nativity octave days it reaches (issue #86).

"When the year's letter is Ա the octave of the Nativity takes two days into the fast, and
when it is Բ one day, on which, although they keep the feast of the Nativity with office and
Liturgies, the fast is not broken" (First Volume p464.003-008). The Second Volume names the
fast first: «12. Բշ. ԱԿ. պահոց։ Եօթներորդ օր Ծննդեան» and «13. Գշ. ԲՁ. պահոց։ Ութերորդ օր
Ծննդեան» (p557.011-014). The readings stay the octave's.

In 1924-2532 the two-day case is January 12 and 13 of the four common years with Easter on
March 22; the one-day case (Easter March 23 in a common year, or March 22 in a leap year)
falls in none of them.

Needs no ground-truth cache: the oracle is the printed book, restated as literals.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402

D = datetime.date
FAST = "the Fast of the Catechumens (Arachavorats)"
NAMING = "Feast of the Naming of Our Lord Jesus Christ"
TWO_DAY_YEARS = (2285, 2353, 2437, 2505)


def _day(d, language="en"):
    return engine.compute_armenian_lectionary(d, language=language)


class TestTheFastIsNamedOnTheOctaveDaysItReaches(unittest.TestCase):
    def test_the_two_day_years_are_easter_march_22_in_a_common_year(self):
        found = [y for y in range(1924, 2533)
                 if (engine.calculate_gregorian_easter(y) - D(y, 1, 12)).days == 69]
        self.assertEqual(found, list(TWO_DAY_YEARS))
        for y in found:
            self.assertEqual(engine.calculate_gregorian_easter(y), D(y, 3, 22))
            self.assertNotEqual(y % 4, 0)

    def test_no_year_in_the_range_has_the_one_day_case(self):
        self.assertEqual([y for y in range(1924, 2533)
                          if (engine.calculate_gregorian_easter(y) - D(y, 1, 13)).days == 69],
                         [])

    def test_the_fast_leads_and_the_octave_keeps_its_readings(self):
        for y in TWO_DAY_YEARS:
            with self.subTest(year=y):
                twelfth, thirteenth = _day(D(y, 1, 12)), _day(D(y, 1, 13))
                self.assertEqual(twelfth["Liturgical Day"],
                                 f"First day of {FAST} — Seventh day of Nativity")
                self.assertEqual(thirteenth["Liturgical Day"],
                                 f"Second day of {FAST} — Eighth day of Nativity — {NAMING}")
                self.assertEqual(twelfth["ObservanceIds"],
                                 ["catechumens_fast_day_1", "seventh_day_of_nativity"])
                self.assertEqual(thirteenth["ObservanceIds"],
                                 ["catechumens_fast_day_2", "eighth_day_of_nativity",
                                  "feast_of_naming_of_our_lord"])

    def test_the_readings_are_the_octave_days_of_another_year(self):
        # 2026: the octave lies wholly before the fast (Easter April 5).
        for y in TWO_DAY_YEARS:
            for day in (12, 13):
                with self.subTest(year=y, day=day):
                    self.assertEqual(_day(D(y, 1, day))["ReadingsList"],
                                     _day(D(2026, 1, day))["ReadingsList"])

    def test_armenian(self):
        self.assertEqual(_day(D(2285, 1, 12), "hy")["Liturgical Day"],
                         "Ա օր Առաջաւորաց պահոց — Է օր Ս. Ծննդեան")

    def test_the_fast_alone_after_the_octave(self):
        self.assertEqual(_day(D(2285, 1, 14))["Liturgical Day"].split(" — ")[0],
                         f"Third day of {FAST}")


if __name__ == "__main__":
    unittest.main()
