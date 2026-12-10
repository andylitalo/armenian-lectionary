"""The weeks between the Transfiguration and the Fast of the Assumption.

What is asserted here comes from the printed Tōnats'oyts, cited by line id; the reasoning
is in ``docs/sources/verification-verify-summer.md``. Most of it concerns year-types the
reference years (2001-2026) never reach, so these tests go through
``engine._compute_lectionary``, which has no range guard.
"""

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine                                     # noqa: E402
from tests._reference_cache import (                                       # noqa: E402
    reference_day, requires_reference_cache)

_TIM1 = "St. Paul's First Epistle to Timothy "
_TIM2 = "St. Paul's Second Epistle to Timothy "
SUN = {1: ["Luke 4.14-30", "Isaiah 54.1-13", _TIM1 + "1.1-11", "John 2.1-11"],
       2: ["Isaiah 58.13-59.7", _TIM1 + "4.12-5.10", "John 3.13-21"],
       3: ["Isaiah 62.1-11", _TIM2 + "2.15-19", "John 6.39-47"]}
WED = {1: [_TIM1 + "2.8-3.13", "John 2.12-22"],
       2: [_TIM1 + "5.17-6.5", "John 3.22-36"],
       3: [_TIM2 + "2.20-26", "John 6.48-54"]}
FRI = {1: [_TIM1 + "4.1-12", "John 2.23-3.12"],
       2: [_TIM2 + "2.3-14", "John 5.31-47"],
       3: [_TIM2 + "3.1-7", "John 6.64-71"]}


def _day(y, m, d):
    return engine._compute_lectionary(datetime.date(y, m, d))


def _is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def _first_year(month, day, leap):
    """The first year from 2001 whose Gregorian Easter is month/day, leap or common."""
    for y in range(2001, 2533):
        if (_is_leap(y) == leap
                and engine.calculate_gregorian_easter(y) == datetime.date(y, month, day)):
            return y
    raise AssertionError((month, day, leap))


class TestSixWeekInterval(unittest.TestCase):
    """Easter March 22-24. p519.045-049: when a sixth Sunday is needed, the first, second
    and third Sundays after the Octave stand in the place of the fourth, fifth and sixth.
    p558.045/.055/.069 mark those Sundays «Ապայից առաջին / երկրորդ / երրորդ կիրակէ» under
    Easter March 22; p561.003-006 and p562.050-053 refer March 23 and 24 to that section
    with the dates one and two higher."""

    def test_sundays_and_their_wednesdays_and_fridays(self):
        for month_day, leap, first_sunday in (((3, 22), False, datetime.date(1, 7, 19)),
                                              ((3, 23), True, datetime.date(1, 7, 20)),
                                              ((3, 24), False, datetime.date(1, 7, 21))):
            y = _first_year(*month_day, leap)
            start = first_sunday.replace(year=y)
            for week in (1, 2, 3):
                sunday = start + datetime.timedelta(days=7 * (week - 1))
                for delta, table in ((0, SUN), (3, WED), (5, FRI)):
                    d = sunday + datetime.timedelta(days=delta)
                    with self.subTest(date=d):
                        r = engine._compute_lectionary(d)
                        self.assertEqual(r["ReadingsList"], table[week])
                        self.assertEqual(r["Source"], "first-volume-continua")
                        self.assertEqual(r["Confidence"], "source-derived")
                        self.assertEqual(r["Season"], "After Transfiguration")

    def test_the_sundays_are_named_fourth_to_sixth(self):
        y = _first_year(3, 22, False)
        self.assertEqual(
            [_day(y, 7, 19)["Liturgical Day"], _day(y, 7, 26)["Liturgical Day"],
             _day(y, 8, 2)["Liturgical Day"]],
            ["Fourth Sunday of the Transfiguration", "Fifth Sunday of the Transfiguration",
             "Sixth Sunday of the Transfiguration"])


class TestFourWeekInterval(unittest.TestCase):
    """Easter April 1-7: one borrowed week, the second of the pattern (p519.041-043). Its
    Wednesday and Friday are the Second ones unless January already read them, and then
    the next (see the note above ``engine._APA_SUNDAYS``)."""

    # Easter (month, day), leap -> (Wednesday number, Friday number)
    EXPECTED = {
        ((4, 1), False): (2, 2), ((4, 2), False): (2, 2),
        ((4, 3), False): (2, 3), ((4, 4), False): (2, 3),
        ((4, 5), False): (3, 3), ((4, 6), False): (3, 3), ((4, 7), False): (3, 3),
        ((4, 1), True): (2, 2),
        ((4, 2), True): (2, 3), ((4, 3), True): (2, 3),
        ((4, 4), True): (3, 3), ((4, 5), True): (3, 3), ((4, 6), True): (3, 3),
        ((4, 7), True): (3, 3),
    }

    def test_every_year_type(self):
        for (month_day, leap), (w, f) in self.EXPECTED.items():
            y = _first_year(*month_day, leap)
            sunday = engine._hinge_anchors(y)["TR"] + datetime.timedelta(days=21)
            for delta, table, number in ((3, WED, w), (5, FRI, f)):
                d = sunday + datetime.timedelta(days=delta)
                with self.subTest(date=d):
                    r = engine._compute_lectionary(d)
                    self.assertEqual(r["ReadingsList"], table[number])
                    if r["Source"] != "validated-table":
                        self.assertEqual(r["Source"], "first-volume-continua")
                        # As the rubric names it -> source-derived; moved on to the
                        # next unread one -> inferred rule IR-3.
                        self.assertEqual(r["Confidence"],
                                         "source-derived" if number == 2 else "inferred-rule")
                        if number != 2:
                            self.assertIn("IR-3", r["Note"])
                            self.assertIn("docs/sources/inferred-rules.md", r["Note"])

    def test_no_day_of_these_weeks_is_withheld(self):
        """164 Wednesdays and Fridays of 2001-2532 used to be served without readings."""
        for y in range(2001, 2533):
            a = engine._hinge_anchors(y)
            d = a["TR"]
            while d < a["AS"]:
                if d.weekday() in (2, 4, 6):
                    self.assertTrue(engine._compute_lectionary(d)["ReadingsList"], d)
                d += datetime.timedelta(days=1)


@requires_reference_cache
class TestTheRuleReproducesTheReferenceYears(unittest.TestCase):
    """The validated table outranks the rule, so the rule is checked on its own: on every
    day of 2001-2026 it claims, it gives the reference calendar's readings."""

    def test_summer(self):
        claimed = 0
        for y in range(2001, 2027):
            a = engine._hinge_anchors(y)
            d = a["TR"]
            while d < a["AS"]:
                got = engine._first_volume_summer_continua(d)
                if got is not None:
                    claimed += 1
                    self.assertEqual(got[1], reference_day(d.isoformat())["readings"], d)
                d += datetime.timedelta(days=1)
        self.assertEqual(claimed, 54)

    def test_january_reads_the_pattern_by_number(self):
        """What the 'already read' count rests on: the k-th Wednesday and Friday after the
        octave read the k-th of the pattern, for as many as it has."""
        for y in range(2001, 2027):
            seen = {2: 0, 4: 0}
            d = datetime.date(y, 1, 14)
            while d < engine._fast_of_catechumens_eve(y):
                if d.weekday() in seen:
                    seen[d.weekday()] += 1
                    table = WED if d.weekday() == 2 else FRI
                    if seen[d.weekday()] in table:
                        self.assertEqual(reference_day(d.isoformat())["readings"],
                                         table[seen[d.weekday()]], d)
                d += datetime.timedelta(days=1)
            self.assertEqual(engine._apa_weekdays_read_after_theophany(y), seen)


class TestEarliestEasterSaints(unittest.TestCase):
    """Easter March 22, section Ա (p558), and the two sections that refer to it."""

    def test_the_saturdays_after_vardavar_keep_their_weeks(self):
        """p517.016-017: Thaddeus and Sandukht on the Saturday of Vardavar week; p558.030:
        «11. Շբ. ... Որդւոց եւ Թոռանց սրբոյն Գրիգորի Լուսաւորչին». The mined pin windows
        began a day too late for either to land, and every saint behind slid a slot."""
        y = _first_year(3, 22, False)
        expected = {
            (7, 4): "Thaddeus", (7, 6): "Cyprian", (7, 7): "Athenogenes",
            (7, 9): "Forefathers", (7, 11): "grandsons of St. Gregory", (7, 13): "Maccabees",
            (7, 14): "Twelve Prophets",
        }
        for (m, dd), name in expected.items():
            with self.subTest(month=m, day=dd):
                self.assertIn(name, _day(y, m, dd)["Liturgical Day"])

    def test_monday_of_the_sixth_week_is_eugenius(self):
        """p558.071: «3. Բշ. ... Եւգինէոսի հօրն, Մակարիոսի, Վաղերիոսի, Կանդիդեայ եւ
        Ակիւղասայ»; the same day under March 24 is two days later (p562.050-053)."""
        for month_day, when in (((3, 22), (8, 3)), ((3, 24), (8, 5))):
            y = _first_year(*month_day, False)
            with self.subTest(year=y):
                r = _day(y, *when)
                self.assertIn("Eugenius", r["Liturgical Day"])
                self.assertNotIn("Tryphon", r["Liturgical Day"])


class TestThreeWeekIntervalIsNotServedTheFastEarly(unittest.TestCase):
    """Easter April 14 (and leap April 13), section Ո: «Միջոց ուտիքն երեք շաբաթ է»
    (p608.043-044), Third Sunday August 4 (p608.052), eve of the fast August 11
    (p608.054-056), fast from August 12 (p608.057). An Easter-offset key learned from
    April 15-17 used to start the fast on August 5."""

    def test_the_third_week_is_an_ordinary_week(self):
        for month_day, leap in (((4, 14), False), ((4, 13), True), ((4, 14), True)):
            y = _first_year(*month_day, leap)
            a = engine._hinge_anchors(y)
            third_sunday = a["TR"] + datetime.timedelta(days=14)
            with self.subTest(year=y):
                self.assertEqual(a["AS"] - a["TR"], datetime.timedelta(days=28))
                for delta in range(-1, 5):
                    name = engine._compute_lectionary(
                        third_sunday + datetime.timedelta(days=delta))["Liturgical Day"]
                    self.assertNotIn("Fast of the Assumption", name)
                    self.assertNotIn("Ephesus", name)
                self.assertIn("Third Sunday", engine._compute_lectionary(
                    third_sunday)["Liturgical Day"])
                self.assertIn("Fast of the Assumption", engine._compute_lectionary(
                    a["AS"] - datetime.timedelta(days=6))["Liturgical Day"])
                self.assertIn("Ephesus", engine._compute_lectionary(
                    a["AS"] - datetime.timedelta(days=8))["Liturgical Day"])


if __name__ == "__main__":
    unittest.main()
