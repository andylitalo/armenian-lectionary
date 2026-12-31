"""The pre-Lent days served straight from the First Volume, held to the print.

Two tiers, both verified line by line against the 1915 Jerusalem Tōnats'oyts (see
docs/sources/verification-verify-prelent.md, which quotes every line id used here):

* ``first-volume-cohort`` -- the martyrs' canons of pp.464-465, laid at their First Volume
  weekdays and moved the way the Second Volume's 36 calendars move them;
* ``first-volume-continua`` in winter -- the Fourth Sunday and the borrowed Wednesdays and
  Fridays of the latest-Easter winters (p460.052-054 with pp.517-519), and the Barekendan of
  the Catechumens (p462.038-049).

Needs no ground-truth cache: the oracle here is the printed book, restated as literals.
``_compute_lectionary`` has no range guard, so the year types the 2001-2027 range never
reaches are exercised too.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402

D = datetime.date
EPH = "St. Paul's Epistle to the Ephesians"
COR1 = "St. Paul's First Epistle to the Corinthians"
COR2 = "St. Paul's Second Epistle to the Corinthians"
TIM2 = "St. Paul's Second Epistle to Timothy"

# canon id -> (Easter offset, weekday, readings as printed, line ids of the readings)
FIRST_VOLUME_CANONS = {
    "sarkis": (-64, 5, ["Proverbs 3.13-17", "Isaiah 41.1-3", f"{EPH} 6.10-17",
                        "Luke 21.10-19"], "p464.018-025"),
    "atom": (-62, 0, ["Wisdom 6.12-21", "Isaiah 18.7-19.7", f"{COR2} 4.10-5.5",
                      "John 16.1-5"], "p464.050-059"),
    "sukiasian": (-61, 1, ["Proverbs 22.1-12", "Isaiah 56.6-7",
                           "St. Paul's Epistle to the Hebrews 11.32-40", "Luke 12.4-8"],
                  "p464.065-073"),
    "voskian": (-59, 3, ["Proverbs 24.1-12", "Jeremiah 30.18-22", f"{TIM2} 3.10-12",
                         "Matthew 5.1-12"], "p464.084-092"),
    "ghevond": (-54, 1, ["Wisdom 5.16-23", "Isaiah 35.1-2", "Isaiah 61.6-7",
                         "St. Peter's First Epistle General 1.3-9", "Luke 12.4-10"],
                "p465.048-057"),
}


def _day(d):
    return engine._compute_lectionary(d)


class TestTheCohortCanonsAreThePrinted(unittest.TestCase):
    def test_readings_and_weekdays(self):
        table = {sid: (off, reads) for sid, off, _s, _l, reads in engine._PRELENT_COHORT}
        self.assertEqual(set(table), set(FIRST_VOLUME_CANONS))
        for sid, (off, weekday, reads, lines) in FIRST_VOLUME_CANONS.items():
            self.assertEqual(table[sid], (off, reads), f"{sid} ({lines})")
            easter = engine.calculate_gregorian_easter(2001)
            self.assertEqual((easter + datetime.timedelta(days=off)).weekday(), weekday,
                             sid)

    def test_an_undisturbed_year_serves_each_canon_on_its_day(self):
        # 2001 (Easter Apr 15, year letter Չ): Feb 14 is a Wednesday, nothing moves.
        easter = engine.calculate_gregorian_easter(2001)
        for sid, (off, _wd, reads, lines) in FIRST_VOLUME_CANONS.items():
            if sid == "sukiasian":
                continue    # Feb 13 that year: the eve of the Presentation is added
            res = _day(easter + datetime.timedelta(days=off))
            self.assertEqual(res["Source"], "first-volume-cohort", sid)
            self.assertEqual(res["Confidence"], "source-derived", sid)
            self.assertEqual(res["ReadingsList"], reads, f"{sid} ({lines})")


class TestTheSecondVolumeMovesTheCohort(unittest.TestCase):
    """Each case is one Second Volume day row, quoted in the verification document."""

    def _cohort(self, d, *ids, readings_of, confidence="source-derived",
                source="first-volume-cohort"):
        # By observance id, resolved to its current name through the catalog, not by a
        # quoted name: a rename of a canon must not break the claim that the Second
        # Volume moved it here.
        res = _day(d)
        self.assertEqual(res["Source"], source, d)
        self.assertEqual(res["Confidence"], confidence, d)
        for sid in ids:
            self.assertIn(engine._OBSERVANCE_CATALOG[sid]["en"], res["Liturgical Day"], d)
        self.assertEqual(res["ReadingsList"], FIRST_VOLUME_CANONS[readings_of][2], d)

    def test_sarkis_joins_the_atomians_when_john_takes_his_saturday(self):
        # Ա p557.021-029 (Easter Mar 22: 2285) and Գ p562.011-018 (Easter Mar 24: 2391,
        # and the January of a leap year with Easter Mar 23: 2008). Բ p560.034-041 prints
        # the same, but no year of 2001-2532 follows it. The rows are in the laydown, so
        # in the year types no cached year has (2285, 2391) the Second Volume's tier
        # serves them; the cohort serves the same day (tests/test_second_volume_row.py).
        self._cohort(D(2008, 1, 21), "sarkis", "atom", readings_of="sarkis")
        for d in (D(2285, 1, 19), D(2391, 1, 21)):
            self._cohort(d, "sarkis", "atom", readings_of="sarkis",
                         source="second-volume-cycle")

    def test_the_atomians_move_to_the_sukiasians_when_feb_14_is_their_monday(self):
        # Ջ p615.032-035: "14. Բշ. Տեառնընդառաջ։ 15. Գշ. Ատովմեանց, - և Սուքիասանց։
        # Հարց գկ. Զինուորութիւնք" -- the Harts' is the Atomians' own (p464.047-048).
        self._cohort(D(2022, 2, 15), "atom", "sukiasian", readings_of="atom")

    def test_a_junior_canon_under_feb_14_is_not_served_on_its_own_day(self):
        # Ո p608.018-020 (Voskians, Thursday) and Պ p613.004-005 (Sukiasians, Tuesday).
        for d in (D(2036, 2, 14), D(2006, 2, 14)):
            self.assertNotEqual(_day(d)["Source"], "first-volume-cohort", d)

    def test_days_the_layout_does_not_model_are_served_from_the_printed_row(self):
        """The five year types whose section sets a cohort day out differently from the
        layout. The layout still calls them a best guess; the Second Volume row above it
        on the ladder is what is served (tests/test_second_volume_row.py states each)."""
        cases = (
            D(2035, 1, 20),    # Դ p564.023-030: John's day, Sarkis moves
            D(2035, 1, 22),    # Դ: Sarkis and the Atomians
            D(2060, 2, 16),    # Ս p619.064-065: Atomians named first
            D(2032, 1, 26),    # Ը p573.049-050: and Theodore
            D(2064, 2, 4),     # Ձ p593.010-012: and Mark, Pionius
            D(2036, 2, 12),    # Ո p608.018-019: and the Voskians
        )
        for d in cases:
            self.assertEqual(engine._prelent_cohort_confidence(d), "best-guess", d)
            res = _day(d)
            self.assertEqual(res["Source"], "second-volume-cycle", d)
            self.assertEqual(res["Confidence"], "source-derived", d)

    def test_no_cohort_day_is_served_as_a_guess(self):
        """All 94 such days in 2001-2532 have a printed row; none is left to the layout."""
        for year in range(engine.REFERENCE_MIN_YEAR, 2533):
            for d in engine._prelent_cohort_layout(year):
                res = _day(d)
                if res["Source"] == "first-volume-cohort":
                    self.assertEqual(res["Confidence"], "source-derived", d)

    def test_nothing_in_the_served_range_is_a_guess(self):
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1):
            for d, _entry in engine._prelent_cohort_layout(year).items():
                self.assertEqual(engine._prelent_cohort_confidence(d), "source-derived", d)


class TestWinterContinua(unittest.TestCase):
    FRI_CYPRIAN = [f"{COR1} 5.9-6.10", "Matthew 18.23-35"]            # p518.023-028
    FOURTH_SUNDAY = ["Isaiah 3.16-4.1", f"{COR1} 1.25-30", "Matthew 18.10-14"]  # p517.037-047
    WED_MACCABEES = [f"{COR1} 7.25-35", "Matthew 19.13-26"]           # p519.017-023
    FRI_MACCABEES = [f"{COR1} 11.1-16", "Mark 1.35-45"]               # p519.035-040
    BAREKENDAN = ["Isaiah 61.10-62.9", f"{TIM2} 2.15-26", "John 6.15-21"]  # p462.038-049

    def test_the_winter_sunday_count_is_the_second_volumes(self):
        # Չ p610.052 "4. Կիր. Չորրորդ։ Բարեկենդան", Ջ p615.025, Ր p628.003 "Հինգերորդ",
        # Ւ p633.037, Փ p636.017; Ղ p595.027 "Երրորդ", Խ p584.033 "Երկրորդ".
        for year, n in ((2001, 4), (2022, 4), (2057, 5), (2011, 5), (2038, 5),
                        (2007, 3), (2067, 2), (2035, 1), (2008, 0)):
            self.assertEqual(engine._winter_sundays(year), n, year)

    def test_served_days(self):
        cases = (
            (D(2011, 2, 4), self.FRI_CYPRIAN), (D(2038, 2, 5), self.FRI_CYPRIAN),
            (D(2057, 2, 4), self.FOURTH_SUNDAY), (D(2079, 2, 5), self.FOURTH_SUNDAY),
            (D(2011, 2, 6), self.FOURTH_SUNDAY), (D(2038, 2, 7), self.FOURTH_SUNDAY),
            (D(2011, 2, 9), self.WED_MACCABEES), (D(2038, 2, 10), self.WED_MACCABEES),
            (D(2022, 2, 4), self.FRI_MACCABEES), (D(2011, 2, 11), self.FRI_MACCABEES),
            (D(2038, 2, 12), self.FRI_MACCABEES),
            (D(2057, 2, 11), self.BAREKENDAN), (D(2079, 2, 12), self.BAREKENDAN),
        )
        for d, reads in cases:
            res = _day(d)
            self.assertEqual(res["Source"], "first-volume-continua", d)
            self.assertEqual(res["Confidence"], "source-derived", d)
            self.assertEqual(res["ReadingsList"], reads, d)

    def test_the_rule_does_not_reach_past_the_position_it_names(self):
        # Four-Sunday winters have no Cyprian week and no Fourth Sunday of this kind.
        self.assertIsNone(engine._first_volume_continua(D(2022, 1, 28)))   # Easter-79
        self.assertIsNone(engine._first_volume_continua(D(2022, 1, 30)))   # Easter-77
        # The third Wednesday/Friday since the octave is still the First Volume's own
        # "Third Wednesday"/"Third Friday" (p460.040-051), even inside the Maccabees week.
        self.assertIsNone(engine._first_volume_continua(D(2022, 2, 2)))    # Easter-74
        self.assertIsNone(engine._first_volume_continua(D(2001, 2, 2)))    # Easter-72
        # A three-Sunday winter borrows nothing.
        self.assertIsNone(engine._first_volume_continua(D(2007, 1, 26)))   # Easter-72
        # The Cyprian week's Wednesday (Easter-81) is the third Wednesday in every
        # five-Sunday winter but an Easter April 25 leap year's (IR-34).
        self.assertIsNone(engine._first_volume_continua(D(2011, 2, 2)))    # Easter-81
        self.assertIsNone(engine._first_volume_continua(D(2038, 2, 3)))    # Easter-81
        self.assertEqual(engine._first_volume_continua(D(3784, 2, 4)),    # p517.077-083
                         [f"{COR1} 2.12-3.10", "Matthew 18.15-22"])


if __name__ == "__main__":
    unittest.main()
