"""Calendar positions the full sweep of 2026-12 found wrong only in year types with no cached
year, so no oracle test can see them. Each is stated here over 1924-2532 against the print.

- The Wednesdays and Fridays after the Nativity octave are read by their own ordinal
  (p460.005, p460.026), also in section Լ, where the octave ends on a Friday.
- The Barekendan of the Catechumens (Easter-70) and the two Sundays after it are numbered
  from the first Sunday after January 13 (p459.077; Second Volume p591.005, p593.005,
  p608.016).
- April 6 keeps the movable day's season (p486.057-064), and Pre-Lent begins with the
  Barekendan of the Catechumens.
- The weekly fast, by inferred rule IR-25: served on the Wednesday and Friday after the
  Ascension, not on the Assumption octave's, and lifted by five feasts on an ordinary
  Wednesday or Friday.
- November 25 in pair ՂՁ names Juliana alone (inferred rule IR-1).

Self-contained but for one partition test, which needs the reference cache.
"""

import collections
import datetime
import glob
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine                                  # noqa: E402
from armenian_lectionary.engine import (                                # noqa: E402
    calculate_gregorian_easter, compute_armenian_lectionary)
from armenian_lectionary.observance_name import ObservanceName          # noqa: E402
from armenian_lectionary.engine import _OBSERVANCE_SEP                  # noqa: E402
from dev.analyze import REF_DIR                                         # noqa: E402
from tests._reference_cache import requires_reference_cache             # noqa: E402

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


class TestPreLentBeginsWithTheBarekendan(unittest.TestCase):
    """The Sundays after the Nativity run to the Barekendan of the Catechumens (Easter-70;
    p459.077, p591.005), and Pre-Lent begins with it. A day before it looked up by an
    Easter key (a Friday at -72 with no ordinal row, a Saturday at -71) has the Season after
    Nativity, as its neighbours on the winter grid do; until 3.0.0 it read Pre-Lent."""

    def test_no_day_before_easter_minus_70_is_pre_lent(self):
        for year in range(FROM, TO + 1):
            easter = calculate_gregorian_easter(year)
            for offset in (-72, -71):
                d = easter + datetime.timedelta(days=offset)
                with self.subTest(date=d):
                    self.assertNotEqual(_day(d)["Season"], "Pre-Lent")

    def test_the_boundary(self):
        for iso, season in (("1954-02-05", "Season after Nativity"),   # Fri -72, EB
                            ("2001-02-03", "Season after Nativity"),   # Sat -71
                            ("2001-02-04", "Pre-Lent")):               # Sun -70
            with self.subTest(date=iso):
                self.assertEqual(_day(datetime.date.fromisoformat(iso))["Season"], season)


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


class TestWhereTheCountOutranksTheStoredOrdinal(unittest.TestCase):
    """``engine._counted_otherwise`` lets the count win over a stored ordinal of its own
    family. In 1924-2532 that is so on exactly the 177 Sundays-after-Nativity at Easter-70,
    -63 and -56 in sections Հ, Ձ and Ո (Easter April 6, 7 and 14; April 5 and 13 in a leap
    year). A table rebuild that made it fire on any other day
    would change a served name with nothing else failing, so where it fires is pinned."""

    @classmethod
    def setUpClass(cls):
        hits = []
        for d in _days(datetime.date(FROM, 1, 1), datetime.date(TO, 12, 31)):
            _ks, _key, entry = engine._lookup(d)
            if not (entry and entry.get("feast")):
                continue
            stored = ObservanceName.parse(
                entry["feast"], drop=engine._POSITION_OVERLAY_DROPS).find(
                    engine._is_position_component)
            if stored is None:
                continue
            position = engine._position_label(d)
            if position is not None and engine._counted_otherwise(stored, position):
                hits.append((d, stored, position))
        cls.hits = hits

    def test_it_fires_on_the_177_days_only(self):
        self.assertEqual(len(self.hits), 177)
        offsets = collections.Counter(
            (d - calculate_gregorian_easter(d.year)).days for d, _s, _p in self.hits)
        self.assertEqual(offsets, {-70: 59, -63: 59, -56: 59})
        self.assertEqual(collections.Counter((s, p) for _d, s, p in self.hits), {
            ("Third Sunday after Nativity", "Second Sunday after Nativity"): 37,
            ("Fourth Sunday after Nativity", "Third Sunday after Nativity"): 59,
            ("Fifth Sunday after Nativity", "Fourth Sunday after Nativity"): 59,
            ("Sixth Sunday after Nativity", "Fifth Sunday after Nativity"): 22,
        })
        self.assertEqual(sorted({str(calculate_gregorian_easter(d.year))[5:]
                                 for d, _s, _p in self.hits}),
                         ["04-05", "04-06", "04-07", "04-13", "04-14"])

    def test_the_serving_path_asks_it_there(self):
        """The sweep reads the stored component as the overlay does: each hit is served
        under the counted id."""
        for d, _stored, position in self.hits[::20]:
            with self.subTest(date=d):
                self.assertEqual(_day(d)["ObservanceIds"][0],
                                 engine._POSITION_IDS["{ord} Sunday after Nativity"][
                                     ORDINALS.index(position.split()[0]) + 1])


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


class TestInferredRule25TheWeeklyFast(unittest.TestCase):
    """Inferred rule IR-25 (docs/sources/inferred-rules.md), tier by tier.

    1. Inside Great Lent, Holy Week or a named fast week the fast stands, even for a feast
       of the Lord (p464.003-008, p504.040-043, p463.073-075).
    2. The festal seasons lift the weekly fast: the Fifty Days to the Friday after the
       Ascension, the Nativity octave, the Assumption octave (p498.005, p524.087-089).
       The weekly fasts begin again on that Friday, so Easter+45 and +47 keep them beside
       the Eastertide day count.
    3. On an ordinary Wednesday or Friday, the Presentation (Feb 14), the Birth (Sept 8) and
       the Conception (Dec 9) of the Mother of God, and the Exaltation's Feast of the Holy
       Church and Feast of the Holy Cross lift it. The print gives no decision; the engine
       follows Etchmiadzin. The readings do not change.
    4. Nothing else lifts it: a saint's day, a Barekendan.
    """

    def _fast_ids(self, d):
        return [o["id"] for o in _day(d)["Observances"] if o["is_fast"]]

    def test_tier_2_easter_plus_45_and_47_keep_the_weekly_fast(self):
        for year in (1924, 2026, 2027, 2532):
            easter = calculate_gregorian_easter(year)
            for offset, sid, count in ((45, "wednesday_fast", "forty_sixth_day_of_eastertide"),
                                       (47, "friday_fast", "forty_eighth_day_of_eastertide")):
                d = easter + datetime.timedelta(days=offset)
                with self.subTest(date=d):
                    res = _day(d)
                    self.assertEqual(res["ObservanceIds"], [count, sid])
                    self.assertEqual(self._fast_ids(d), [sid])

    def test_tier_2_not_the_assumption_octave(self):
        for d in (datetime.date(2020, 8, 19), datetime.date(2020, 8, 21),
                  datetime.date(2026, 8, 19), datetime.date(2026, 8, 21)):
            with self.subTest(date=d):
                self.assertIn(d.weekday(), (2, 4))
                self.assertEqual(self._fast_ids(d), [])

    def test_tier_3_and_tier_1_over_the_range(self):
        """Each feast on a Wednesday or Friday in 1924-2532: no fast outside the named
        fasts and Lent, the named fast's own day inside them."""
        lifted, kept = collections.Counter(), collections.Counter()
        for year in range(FROM, TO + 1):
            exaltation = engine.sunday_closest_to(year, 9, 14)
            for name, d in (("Feb 14", datetime.date(year, 2, 14)),
                            ("Sept 8", datetime.date(year, 9, 8)),
                            ("Dec 9", datetime.date(year, 12, 9)),
                            ("Holy Church", exaltation + datetime.timedelta(days=3)),
                            ("Holy Cross", exaltation + datetime.timedelta(days=5))):
                if d.weekday() not in (2, 4):
                    continue
                fasts = self._fast_ids(d)
                with self.subTest(date=d):
                    self.assertFalse({"wednesday_fast", "friday_fast"} & set(fasts))
                (kept if fasts else lifted)[name] += 1
        self.assertEqual(lifted, {"Feb 14": 78, "Sept 8": 85, "Dec 9": 88,
                                  "Holy Church": 609, "Holy Cross": 609})
        self.assertEqual(kept, {"Feb 14": 93, "Sept 8": 86, "Dec 9": 88})

    def test_tier_1_the_fast_stands(self):
        for iso, fast in (("2014-02-14", "catechumens_fast_day_5"),
                          ("2024-02-14", "third_day_of_great_lent"),
                          ("2021-09-08", "holy_cross_fast_day_3"),
                          ("2020-12-09", "james_nisibis_fast_day_3")):
            with self.subTest(date=iso):
                self.assertIn(fast, self._fast_ids(datetime.date.fromisoformat(iso)))

    def test_tier_3_examples(self):
        for iso, ids in (("2020-02-14", ["presentation_of_our_lord"]),
                         ("2023-09-08", ["feast_of_the_birth_of_st_mary"]),
                         ("2022-12-09", ["feast_of_the_conception_of_st_mary"]),
                         ("2026-09-16", ["feast_of_the_holy_church"]),
                         ("2026-09-18", ["feast_of_the_holy_cross"])):
            with self.subTest(date=iso):
                self.assertEqual(_day(datetime.date.fromisoformat(iso))["ObservanceIds"], ids)

    def test_tier_4_a_barekendan_keeps_the_weekly_fast(self):
        """The Eve of the Fast of Nativity on a Friday (Antelias 2023-12-29: «Պահք»)."""
        self.assertEqual(_day(datetime.date(2023, 12, 29))["ObservanceIds"],
                         ["friday_fast", "eve_of_fast_of_nativity"])


@requires_reference_cache
class TestNoMarkedFastDayGoesUnaccounted(unittest.TestCase):
    """Every cached day on which sacredtradition.am prints the bare fast marker ("Fast
    day", or its "Feast day" typo) serves a fast observance, or is one IR-25 or an earlier
    decision leaves unmarked: the Assumption octave's fourth and sixth days (tier 2), a
    lifting feast (tier 3), or Palm Sunday (not marked, a feast of the Lord; CLAUDE.md).
    This is what closes the old `fast_day` hole: no marked day falls between the rules."""

    def test_the_partition(self):
        unmarked = collections.Counter()
        for path in sorted(glob.glob(os.path.join(REF_DIR, "*.json"))):
            with open(path, encoding="utf-8") as f:
                raw = json.load(f)
            parts = [p.strip() for p in (raw.get("feast") or "").split(_OBSERVANCE_SEP)]
            if not {"Fast day", "Feast day"} & set(parts):
                continue
            d = datetime.date.fromisoformat(raw["date"])
            observances = _day(d)["Observances"]
            if any(o["is_fast"] for o in observances):
                continue
            ids = [o["id"] for o in observances]
            if engine._weekly_fast_lifted(d):
                unmarked["IR-25 tier 3"] += 1
            elif ids in (["fourth_day_of_assumption"], ["sixth_day_of_assumption"]):
                unmarked["Assumption octave"] += 1
            elif ids == ["palm_sunday"]:
                unmarked["Palm Sunday"] += 1
            else:
                unmarked[str(d)] += 1
        self.assertEqual(unmarked, {"IR-25 tier 3": 62, "Assumption octave": 52,
                                    "Palm Sunday": 26})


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
                                 ["abraham_and_khoren_moneyless_with_asdvadzadour"])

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
