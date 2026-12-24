"""The Annunciation (Apr 7) at every position it can take against Easter.

Easter runs Mar 22 - Apr 25, so Apr 7 falls anywhere from Easter-18 to Easter+16. The
cache (2001-2026) saw 17 of those 35 positions; this test covers all of them, and needs
no cache: it states, per position, how the Canon of the Annunciation (Tonatsooyts First
Volume p486.055-p487.041) combines the feast's proper with the movable day's readings,
and checks the engine against that. The rubric is quoted clause by clause in
docs/sources/verification-verify-annunciation.md.

Positions served from the validated table are checked only for the properties the canon
and the table share. Three Eastertide positions (Easter+2, +3, +11) used to be served
from the table without the day's Midday Acts and Catholic epistle; they are withheld from
the table build (dev/source_corrections.WITHHELD_TABLE_KEYS) and served by the canon.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.print_citations import served_readings  # noqa: E402

PROPER = list(engine._ANNUNCIATION_PROPER)
EASTER_FIRST, EASTER_LAST = (3, 22), (4, 25)


def _years_by_offset(first=2001, last=2532):
    out = {}
    for y in range(first, last + 1):
        off = (datetime.date(y, 4, 7) - engine.calculate_gregorian_easter(y)).days
        out.setdefault(off, []).append(y)
    return out


YEARS = _years_by_offset()


def _served(y, day=7):
    return engine._compute_lectionary(datetime.date(y, 4, day))


def _day(y):
    """The movable day's own readings, as the engine holds them for Apr 7 of ``y``."""
    return engine._movable_slot_readings(datetime.date(y, 4, 7)) or []


class TestEveryPositionIsCovered(unittest.TestCase):
    def test_all_35_positions_occur(self):
        self.assertEqual(sorted(YEARS), list(range(-18, 17)))

    def test_every_year_serves_the_whole_proper_in_order(self):
        for off, years in YEARS.items():
            for y in years:
                got = _served(y)["ReadingsList"]
                idx = [got.index(r) for r in PROPER]
                self.assertEqual(idx, list(range(idx[0], idx[0] + 7)), f"{y} ({off:+d})")


class TestTheCanonPerPosition(unittest.TestCase):
    """One assertion per clause of the canon, over every year of each position that the
    composite (not the validated table) serves."""

    def _composite_years(self, offsets):
        for off in offsets:
            for y in YEARS[off]:
                res = _served(y)
                if res["Source"] != "validated-table":
                    yield off, y, res

    def test_lenten_weekdays_are_the_proper_alone(self):
        # p487.005-006: "at the Midday office the Psalm, Book and Gospel are the
        # morning's" -- and Midday readings are all a Lenten weekday has.
        weekdays = [o for o in range(-18, -8) if o != -14]
        for off, y, res in self._composite_years(weekdays):
            self.assertEqual(res["ReadingsList"], PROPER, f"{y} ({off:+d})")

    def test_sixth_sunday_reads_its_gospel_the_proper_then_its_midday(self):
        # Inferred rule IR-5 (not printed; adopted 2026-12-09): the Sunday's morning
        # Gospel (p470.046-048), the proper, then the Sunday's Midday Prophet, Apostle
        # and Gospel (p470.048-056).
        for off, y, res in self._composite_years([-14]):
            self.assertEqual(
                res["ReadingsList"],
                ["Luke 21.5-38"] + PROPER
                + ["Isaiah 66.1-24", "St. Paul's Epistle to the Colossians 2.8-3.17",
                   "Matthew 22.34-23.39"], str(y))

    def test_lazarus_saturday_is_its_morning_readings_the_proper_then_its_midday(self):
        # p487.017-028; morning p471.007-015, Midday p471.021-028, kept after the proper
        # by inferred rule IR-11 (adopted, kept by default 2026-12-22).
        for off, y, res in self._composite_years([-8]):
            day = _day(y)
            self.assertEqual(day[2], "John 11.1-54")
            self.assertEqual(day[3:], ["Proverbs 14.27-35", "John 11.55-12.11"])
            self.assertEqual(res["ReadingsList"], day[:3] + PROPER + day[3:], str(y))

    def test_great_monday_to_wednesday_are_morning_proper_evening(self):
        # p487.017-028; these days have no Midday readings (p473.093-p474.003). Listed in
        # the order of the offices: the morning Gospel, the proper, the evening Books and
        # Gospel (p474.004-073).
        for off, y, res in self._composite_years([-6, -5, -4]):
            day = _day(y)
            self.assertEqual(res["ReadingsList"], day[:1] + PROPER + day[1:],
                             f"{y} ({off:+d})")

    def test_great_tuesday_validated_entry_is_in_the_order_of_the_offices(self):
        # Easter-5 is served by the validated table (2009, 2020), corrected on read to the
        # same order (dev/source_corrections.READING_ORDER_FIXES). Served, so PROPER's
        # citations are the print's and its book heads the NKJV's (served_readings).
        for y in (2009, 2020):
            res = engine.compute_armenian_lectionary(datetime.date(y, 4, 7))
            self.assertEqual(
                res["ReadingsList"],
                served_readings(["Mark 12.13-44"] + PROPER
                                + ["Genesis 6.9-9.17", "Proverbs 9.1-10.6", "Isaiah 40.9-17",
                                   "Matthew 24.1-26.2"], res["ObservanceIds"]), str(y))

    def test_the_great_days_are_the_proper_then_the_whole_day(self):
        # p487.009-017: Palm Sunday, Great Thursday, Friday, Saturday, Easter.
        for off, y, res in self._composite_years([-7, -3, -2, -1, 0]):
            self.assertEqual(res["ReadingsList"], PROPER + _day(y), f"{y} ({off:+d})")

    def test_the_fifty_days_are_the_proper_then_the_whole_day(self):
        # p487.028-041: the day's Gospel after the Annunciation's Book and Gospel; Midday
        # and evening "of the Resurrection". Nothing is borrowed from Apr 6.
        for off, y, res in self._composite_years([o for o in range(1, 17) if o != 6]):
            self.assertEqual(res["ReadingsList"], PROPER + _day(y), f"{y} ({off:+d})")

    def test_easter_saturday_reads_the_beheading_books_first(self):
        # "Do likewise" (p487.028) keeps the day's Books before the proper; only its
        # Gospel moves after (p487.029-031). The day's own evening Gospel (p486.041-046)
        # closes the day: the day's slot holds it since 3.0.0
        # (dev/source_corrections.apply_easter_saturday_evening), so it is read once.
        for off, y, res in self._composite_years([6]):
            day = _day(y)
            self.assertEqual(day[4], "Mark 6.14-29")
            self.assertEqual(day[-2:], ["John 21.15-25", "John 21.1-14"])
            self.assertEqual(res["ReadingsList"], day[:4] + PROPER + day[4:], str(y))
            self.assertEqual(res["ReadingsList"].count("John 21.1-14"), 1, str(y))

    def test_easter_monday_does_not_repeat_easter_sundays_gospels(self):
        for off, y, res in self._composite_years([1]):
            self.assertNotIn("John 20.1-18", res["ReadingsList"], str(y))
            self.assertEqual(len(res["ReadingsList"]), 7 + len(_day(y)), str(y))


class TestSourceAndConfidence(unittest.TestCase):
    def test_the_positions_the_canon_does_not_settle(self):
        for off, years in YEARS.items():
            for y in years:
                res = _served(y)
                if res["Source"] == "validated-table":
                    continue
                if off == -15:
                    # Easter April 22: the Second Volume's own row for April 7 is served
                    # (p628.024-025, the Annunciation alone; tests/test_second_volume_row).
                    want = ("second-volume-cycle", "source-derived")
                elif off == -14:
                    # Inferred rule IR-5.
                    want = ("generative-composite", "inferred-rule")
                    self.assertIn("IR-5", res["Note"])
                    self.assertIn("docs/sources/inferred-rules.md", res["Note"])
                elif off == -8:
                    # Inferred rule IR-11 (kept by default): Lazarus Saturday.
                    want = ("generative-composite", "inferred-rule")
                    self.assertIn("IR-11", res["Note"])
                    self.assertIn("docs/sources/unresolved-conflicts.md", res["Note"])
                else:
                    want = ("first-volume-canon", "source-derived")
                self.assertEqual((res["Source"], res.get("Confidence")), want,
                                 f"{y} ({off:+d})")

    def test_the_validated_positions_are_unchanged(self):
        validated = sorted(off for off, ys in YEARS.items()
                           if _served(ys[0])["Source"] == "validated-table")
        # Easter+2, +3 and +11 were validated entries until 2026-12; see
        # dev/source_corrections.WITHHELD_TABLE_KEYS.
        self.assertEqual(validated, [-13, -9, -5, -1, 7])


class TestTheEastertideDayKeepsItsMiddayBooks(unittest.TestCase):
    """The canon keeps the Eastertide day's Midday Books (p487.037-038, "psalms and Books
    and Gospels are of the Resurrection"). sacredtradition.am drops Acts and the Catholic
    epistle on three of the four Eastertide positions it published twice, and keeps them
    on the fourth; the Antelias Օրացոյց for 2021-04-07 lists them. The three positions are
    withheld from the table and follow the canon like their neighbours."""

    def test_no_eastertide_position_drops_a_reading_of_the_day(self):
        for off in range(1, 17):
            for y in YEARS[off]:
                res = _served(y)
                missing = [r for r in _day(y) if r not in res["ReadingsList"]]
                self.assertEqual(missing, [], f"{y} ({off:+d})")

    def test_the_three_positions_are_served_by_the_canon(self):
        for off in (2, 3, 11):
            for y in YEARS[off]:
                res = _served(y)
                self.assertEqual(res["Source"], "first-volume-canon", f"{y} ({off:+d})")
                self.assertEqual(res["ReadingsList"], PROPER + _day(y), f"{y} ({off:+d})")

    def test_new_sunday_is_still_the_validated_entry_and_agrees(self):
        y = YEARS[7][0]
        res = _served(y)
        self.assertEqual(res["Source"], "validated-table")
        self.assertEqual(res["ReadingsList"], PROPER + _day(y))


class TestTheEveIsTheDayItself(unittest.TestCase):
    def test_april_6_serves_the_movable_days_readings_unchanged(self):
        # p486.059-064: on Apr 6, "after the day's own order", the forefeast is a hymn,
        # a proclamation and a prayer -- no reading. So Apr 6 never carries the proper.
        for y in range(2001, 2533):
            got = _served(y, day=6)["ReadingsList"]
            self.assertNotIn("Luke 1.26-38", got, str(y))


if __name__ == "__main__":
    unittest.main()
