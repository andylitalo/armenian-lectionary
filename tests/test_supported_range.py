"""The supported-year guard on ``compute_armenian_lectionary``.

The engine serves 1924 onward (the Armenian Church's Gregorian calendar). The guard was
once 2001-2027, because outside it the engine fell through to its internal
absence-markers and returned them as if they were names --
``compute_armenian_lectionary(date(2038, 2, 28))["Liturgical Day"]`` was
``"(commemoration)"``, and 2038-02-13 was ``"Feast (day not yet in validated table)"``.

``tests/test_observance_contract.py`` forbids exactly those strings *inside* the range, on the
grounds that an internal marker is not a name and a consumer can only discard it. Outside
the range it was the same defect with nothing looking.

Self-contained -- no reference cache.
"""

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import (                                       # noqa: E402
    MAX_YEAR, MIN_YEAR, REFERENCE_MAX_YEAR, REFERENCE_MIN_YEAR,
    calculate_gregorian_easter, calculate_liturgical_mode, compute_armenian_lectionary,
)


class TestSupportedRange(unittest.TestCase):
    def test_range_is_the_documented_window(self):
        """1924 onward: the Armenian Church adopted the Gregorian calendar on 1 January
        1924. No upper limit. The reference range is the years checked day by day."""
        self.assertEqual((MIN_YEAR, MAX_YEAR), (1924, datetime.MAXYEAR - 1))
        self.assertEqual((REFERENCE_MIN_YEAR, REFERENCE_MAX_YEAR), (2001, 2027))

    def test_boundary_years_are_served(self):
        for d in (datetime.date(MIN_YEAR, 1, 1), datetime.date(2532, 12, 31),
                  datetime.date(MAX_YEAR, 12, 31)):
            with self.subTest(date=d):
                self.assertIn("Liturgical Day", compute_armenian_lectionary(d))

    def test_before_the_gregorian_calendar_raises(self):
        d = datetime.date(MIN_YEAR - 1, 12, 31)
        with self.assertRaises(ValueError) as caught:
            compute_armenian_lectionary(d)
        message = str(caught.exception)
        self.assertIn(d.isoformat(), message)
        self.assertIn("1924 onward", message)

    def test_the_placeholder_days_that_motivated_the_old_guard_are_named(self):
        """A 1990-2060 sweep once found these two serving an internal marker, and the
        range was closed at 2027 because of them. Both are served by name now."""
        self.assertEqual(
            "St. Thaddeus, Apostle to the Armenians, and St. Santookht the Virgin",
            compute_armenian_lectionary(datetime.date(2038, 2, 13))["Liturgical Day"]
            .split(" — ")[0])
        for language, name in (("en", "Seventh Sunday after Nativity"),
                               ("hy", "Է կիւրակէ զկնի Ս. Ծննդեան")):
            with self.subTest(language=language):
                self.assertEqual(name, compute_armenian_lectionary(
                    datetime.date(2038, 2, 28), language=language)["Liturgical Day"])

    def test_no_year_type_serves_a_placeholder_or_an_unresolved_day(self):
        """One year of each Easter date and leap parity that occurs in 1924-2800: no
        internal marker as a name, and every component resolves to a catalog id."""
        seen = {}
        for year in range(MIN_YEAR, 2801):
            easter = calculate_gregorian_easter(year)
            leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
            seen.setdefault((easter.month, easter.day, leap), year)
        for year in sorted(seen.values()):
            d = datetime.date(year, 1, 1)
            while d.year == year:
                res = compute_armenian_lectionary(d)
                with self.subTest(date=d):
                    self.assertNotIn("(", res["Liturgical Day"][:1])
                    self.assertNotIn("not yet in validated table", res["Liturgical Day"])
                    self.assertTrue(res["Observances"])
                d += datetime.timedelta(days=1)

    def test_the_guard_applies_in_every_language(self):
        for language in ("en", "hy"):
            with self.subTest(language=language):
                with self.assertRaises(ValueError):
                    compute_armenian_lectionary(
                        datetime.date(1923, 12, 31), language=language)

    def test_language_is_validated_before_the_date(self):
        """Both are ValueError, so pin which one a caller passing two bad arguments sees.

        The language check is the cheaper, more obviously-wrong failure, and it was here
        first; leaving the order to chance would make the message depend on argument
        evaluation order.
        """
        with self.assertRaises(ValueError) as caught:
            compute_armenian_lectionary(datetime.date(1900, 1, 1), language="fr")
        self.assertIn("unsupported language", str(caught.exception))

    def test_liturgical_mode_is_not_restricted(self):
        """Pure arithmetic on the paschal cycle, correct for any date the calendar allows.

        Guarding it would be scope creep with a cost: it is the one part of the result that
        needs no validated data, and callers computing a tone for an out-of-range date are
        not getting anything unvalidated.
        """
        for d in (datetime.date(1900, 1, 1), datetime.date(2038, 2, 28),
                  datetime.date(2400, 6, 1)):
            with self.subTest(date=d):
                mode = calculate_liturgical_mode(d)
                self.assertIn("Tone", mode)
                self.assertTrue(1 <= mode["Number"] <= 8)


if __name__ == "__main__":
    unittest.main()
