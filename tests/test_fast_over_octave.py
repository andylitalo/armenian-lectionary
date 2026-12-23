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

    def test_armenian_and_the_observances(self):
        hy = {12: "Ա օր Առաջաւորաց պահոց — Է օր Ս. Ծննդեան",
              13: "Բ օր Առաջաւորաց պահոց — Ը օր Ս. Ծննդեան — "
                  "Տօն Անուանակոչութեան Տեառն մերոյ Յիսուսի Քրիստոսի"}
        for y in TWO_DAY_YEARS:
            for day in (12, 13):
                with self.subTest(year=y, day=day):
                    en, arm = _day(D(y, 1, day)), _day(D(y, 1, day), "hy")
                    self.assertEqual(arm["Liturgical Day"], hy[day])
                    self.assertEqual(arm["ObservanceIds"], en["ObservanceIds"])
                    for got in (en, arm):
                        self.assertEqual([o["id"] for o in got["Observances"]],
                                         got["ObservanceIds"])
                        self.assertEqual(" — ".join(o["name"] for o in got["Observances"]),
                                         got["Liturgical Day"])

    def test_the_fast_alone_after_the_octave(self):
        self.assertEqual(_day(D(2285, 1, 14))["Liturgical Day"].split(" — ")[0],
                         f"Third day of {FAST}")


class TestTheEveLeadsOnAnOctaveDay(unittest.TestCase):
    """The Barekendan of the Catechumens on a Nativity octave day is named first, as the
    Second Volume prints it: «11. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոցն։ Վեցերորդ օր
    Ծննդեան» (p557.008-010) and «13. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոց։ Ը. օր Ծննդեան եւ
    Թըլփատութիւն» (p562.006-008); also «12. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոցն։ - Է. օր
    ծննդեան» (p560.026-028), a year type outside 1924-2532. Elsewhere the eve is last."""

    EVE = f"Eve of {FAST}"
    ON_JANUARY_11 = TWO_DAY_YEARS
    ON_JANUARY_13 = (2008, 2160, 2228, 2380, 2391, 2475, 2532)

    def test_the_eve_days_on_the_octave(self):
        found = [d for y in range(1924, 2533) for d in (D(y, 1, day) for day in range(6, 14))
                 if (engine.calculate_gregorian_easter(y) - d).days == 70]
        self.assertEqual(found, sorted([D(y, 1, 11) for y in self.ON_JANUARY_11]
                                       + [D(y, 1, 13) for y in self.ON_JANUARY_13]))

    JAN_11_IDS = ["eve_of_fast_of_catechumens", "sixth_day_of_nativity"]
    JAN_13_IDS = ["eve_of_fast_of_catechumens", "eighth_day_of_nativity",
                  "feast_of_naming_of_our_lord"]
    JAN_11_HY = "Բարեկենդան Առաջաւորաց պահոց — Զ օր Ս. Ծննդեան"
    JAN_13_HY = ("Բարեկենդան Առաջաւորաց պահոց — Ը օր Ս. Ծննդեան — "
                 "Տօն Անուանակոչութեան Տեառն մերոյ Յիսուսի Քրիստոսի")

    def _assert_day(self, d, en, ids, hy):
        for language, name in (("en", en), ("hy", hy)):
            with self.subTest(date=d, language=language):
                day = _day(d, language)
                self.assertEqual(day["Liturgical Day"], name)
                self.assertEqual(day["ObservanceIds"], ids)
                self.assertEqual([o["id"] for o in day["Observances"]], ids)
                self.assertEqual(" — ".join(o["name"] for o in day["Observances"]), name)

    def test_january_11(self):
        for y in self.ON_JANUARY_11:
            self._assert_day(D(y, 1, 11), f"{self.EVE} — Sixth day of Nativity",
                             self.JAN_11_IDS, self.JAN_11_HY)

    def test_january_13(self):
        for y in self.ON_JANUARY_13:
            self._assert_day(D(y, 1, 13), f"{self.EVE} — Eighth day of Nativity — {NAMING}",
                             self.JAN_13_IDS, self.JAN_13_HY)

    def test_a_stored_eve_is_moved_to_the_head(self):
        # No day in 1924-2532 reaches the overlay with the eve already in its name; this is
        # the branch that would serve one (a table entry or a composite naming the eve).
        d = D(2285, 1, 11)
        stored = f"Sixth day of Nativity — {self.EVE}"
        readings = engine._compute_lectionary(d)["ReadingsList"]
        for given in (None, readings):
            with self.subTest(readings=given is not None):
                self.assertEqual(engine._apply_eve_label(stored, d, given),
                                 f"{self.EVE} — Sixth day of Nativity")
        self.assertEqual(engine._apply_eve_label(f"{self.EVE} — Sixth day of Nativity", d),
                         f"{self.EVE} — Sixth day of Nativity")

    def test_the_eve_is_last_off_the_octave(self):
        # 2026: Easter April 5, the eve January 25.
        self.assertEqual(_day(D(2026, 1, 25))["Liturgical Day"].split(" — ")[-1], self.EVE)


if __name__ == "__main__":
    unittest.main()
