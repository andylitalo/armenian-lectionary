"""The Second Volume's printed row, served in the year types the reference cache never saw.

``engine._tier_second_volume_row`` is first on the ladder and is consulted only for a year
type -- an Easter month-day and a leap parity -- with no year in 2001-2026. There the
validated table can only replay a coordinate it was never compared on, and on the movable
saint days it replayed a saint the year type's own section of the Tōnats'oyts Second
Volume does not put on that date (docs/sources/verification-verify-second-volume.md,
sections 6.2-6.4). The rows are ``docs/sources/second_volume_laydown.tsv``.

Every case below states a printed line (its ids are in the laydown) and what is served on
it. The year types are those of the section 6.2 table, the rows those of section 6.3, and
the leap-year rows of inferred rule IR-1 (docs/sources/inferred-rules.md).

Needs no ground-truth cache: the oracle is the printed book. ``_compute_lectionary`` has
no range guard, which is how years past ``MAX_YEAR`` are reached.
"""
import calendar
import csv
import datetime
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from dev import build_cycles_from_laydown as build  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACT = os.path.join(REPO, "armenian_lectionary", "data", "second_volume_cycles.json")
LAYDOWN = os.path.join(REPO, "docs", "sources", "second_volume_laydown.tsv")
LAST_YEAR = 2532          # the end of the Great Paschal cycle the verification covered

D = datetime.date
SOURCE = "second-volume-cycle"

# The first reading of each canon's proper, as the engine cites it (First Volume lines in
# verification-verify-second-volume.md section 3 and verification-verify-prelent.md).
FIRST_READING = {
    "peter_the_patriarch_blaise": "Wisdom 5.1-8",
    "hermit_st_anton": "Proverbs 21.15-24",
    "theodosius_and_the_children": "Wisdom 6.1-9",
    "cyricus_and_his_mother": "Proverbs 14.1-6",
    "vahan_of_goghtn": "Proverbs 7.1-7",
    "hermit_sts_tryphon_barsauma": "Isaiah 41.15-20",
    "fathers_athanasius_and_cyril": "Proverbs 11.2-11",
    "eugenia_the_virgin_and_family": "Proverbs 1.20-25",
    "gregory_the_theologian": "Proverbs 8.33-36",
    "eugenius_macarius_valerius_candidus": "Zephaniah 3.19-20",
    "andrew_the_general_and_martyrs": "Proverbs 4.10-27",
    "adrian_and_his_wife": "Lamentations 3.22-56",
    "abraham_and_khoren_moneyless_with_asdvadzadour": "Wisdom 5.15-17",
}


def _day(d):
    return engine._compute_lectionary(d)


def _name(*ids):
    return engine._OBSERVANCE_SEP.join(engine._OBSERVANCE_CATALOG[i]["en"] for i in ids)


def _served_ids(d):
    """The observance ids of the day as served, i.e. after the name overlay that drops a
    packed companion the year gave a day of its own."""
    return engine._observance_ids(
        engine._drop_owned_companions(_day(d)["Liturgical Day"], d))


def _of_the_eve(it, row_lines=()):
    """Whether item ``it`` stands under the Presentation's printed day (p462.050), the
    eve February 13 reads beside its own day: the last of its lines but the row's."""
    own = [x for x in it["lines"] if x not in row_lines]
    return bool(own) and own[-1] == "p462.050"


class TestOnlyYearTypesTheCacheNeverSaw(unittest.TestCase):
    def test_the_reference_cache_has_twenty_year_types(self):
        self.assertEqual(range(2001, 2027), engine._REFERENCE_CACHE_YEARS)
        self.assertEqual(20, len(engine._REFERENCE_CACHE_YEAR_TYPES))
        # A leap year and a common year with one Easter date are different year types:
        # 2016 (leap, March 27) and 2005 (common, March 27) are both in the cache, 2024
        # (leap, March 31) is, and a leap year with Easter April 1 (2040) is not although
        # the common year 2018 is.
        self.assertIn(("03-27", True), engine._REFERENCE_CACHE_YEAR_TYPES)
        self.assertIn(("04-01", False), engine._REFERENCE_CACHE_YEAR_TYPES)
        self.assertNotIn(("04-01", True), engine._REFERENCE_CACHE_YEAR_TYPES)

    def test_the_tier_is_silent_in_every_year_of_a_cached_year_type(self):
        """Which is what keeps "0 wrong table hits" untouched: in 2001-2026, and in every
        later year of one of those twenty types, the ladder is what it was."""
        for year in range(2001, LAST_YEAR + 1):
            if engine._year_type(year) not in engine._REFERENCE_CACHE_YEAR_TYPES:
                continue
            d = D(year, 1, 1)
            while d.year == year:
                if engine._tier_second_volume_row(d) is not None:
                    self.fail(f"the Second Volume row tier fires on {d}, a cached year type")
                d += datetime.timedelta(days=1)

    def test_the_range_does_not_follow_the_supported_range(self):
        """MIN_YEAR/MAX_YEAR are env-overridable; what the table was validated against is
        not. 2027 is in the supported range and is not a cached year type."""
        self.assertNotIn(engine._year_type(2027), engine._REFERENCE_CACHE_YEAR_TYPES)

    def test_a_row_the_ladder_already_serves_keeps_its_provenance(self):
        """Where the table (or any tier below) already gives the printed row, name and
        readings, the tier stands aside: two witnesses agree and nothing is corrected.
        2027 (Easter March 28) reads section Է; January 16 is Peter there (p571.010-012)
        and in the table."""
        d = D(2027, 1, 16)
        self.assertIsNotNone(engine._second_volume_row(d))
        self.assertIsNone(engine._tier_second_volume_row(d))
        self.assertEqual("validated-table", _day(d)["Source"])
        # ... and 2285-01-17, where the John the Forerunner tier already makes the
        # transfer section Ա prints (p557.021-022).
        d = D(2285, 1, 17)
        self.assertIsNotNone(engine._second_volume_row(d))
        self.assertEqual("validated-composite", _day(d)["Source"])
        self.assertEqual(_name("feast_of_the_birth_of_st_john_the_forerunner"),
                         _day(d)["Liturgical Day"])

    def test_february_13_is_left_to_the_presentation_eve(self):
        # Easter April 25 (2038): p636.015-016, Thaddeus with the eve's block.
        self.assertIsNone(engine._tier_second_volume_row(D(2038, 2, 13)))
        self.assertEqual("first-volume-composite", _day(D(2038, 2, 13))["Source"])


class TestThePoolSaintsOfSection62(unittest.TestCase):
    """One year of each year type in the section 6.2 table, with the days the table used
    to replay differently. (year, {(month, day): canons the printed line names})."""

    CASES = (
        # Easter March 25, common; section Դ, p564: Peter on July 21, not Anton.
        (2035, {(7, 21): ("peter_the_patriarch_blaise",)}),
        # Easter March 26, common and leap; section Ե.
        (2062, {(7, 22): ("peter_the_patriarch_blaise",)}),
        (2084, {(7, 22): ("peter_the_patriarch_blaise",)}),
        # Easter March 28, leap: January from section Ը, the rest from Է.
        (2032, {(1, 17): ("peter_the_patriarch_blaise",),
                (7, 24): ("hermit_st_anton",),
                (7, 31): ("fathers_athanasius_and_cyril", "gregory_the_theologian"),
                (8, 3): ("hermit_sts_tryphon_barsauma",),
                (8, 5): ("eugenius_macarius_valerius_candidus",)}),
        # Easter March 29, common; section Ը.
        (2043, {(1, 17): ("peter_the_patriarch_blaise",),
                (7, 25): ("hermit_st_anton", "hermit_sts_tryphon_barsauma"),
                (7, 27): ("theodosius_and_the_children",),
                (8, 1): ("fathers_athanasius_and_cyril", "gregory_the_theologian")}),
        # Easter March 29, leap: January from Թ, summer from Ը with the ԹԸ note.
        (2116, {(1, 18): ("hermit_st_anton",),
                (7, 25): ("theodosius_and_the_children",),
                (8, 1): ("fathers_athanasius_and_cyril", "gregory_the_theologian")}),
        # Easter March 30, common; section Թ.
        (2059, {(1, 18): ("hermit_st_anton",),
                (7, 26): ("theodosius_and_the_children",),
                (8, 2): ("fathers_athanasius_and_cyril", "gregory_the_theologian")}),
        # Easter April 6, leap (January from Ձ) and April 7, common (Ձ).
        (2064, {(1, 24): ("hermit_sts_tryphon_barsauma",)}),
        (2075, {(1, 24): ("hermit_sts_tryphon_barsauma",)}),
        # Easter April 10, common; section Մ, the last week before Advent (p600.063-073).
        (2039, {(11, 14): ("abraham_and_khoren_moneyless_with_asdvadzadour",),
                (11, 15): ("andrew_the_general_and_martyrs",),
                (11, 17): ("adrian_and_his_wife",)}),
        # Easter April 10, leap: January from Յ.
        (2072, {(1, 26): ("eugenia_the_virgin_and_family",),
                (11, 14): ("abraham_and_khoren_moneyless_with_asdvadzadour",),
                (11, 15): ("andrew_the_general_and_martyrs",),
                (11, 17): ("adrian_and_his_wife",)}),
        # Easter April 11, common; section Յ.
        (2066, {(1, 26): ("eugenia_the_virgin_and_family",)}),
        # Easter April 13, leap (January from Ո) and April 14, common (Ո).
        (2036, {(1, 24): ("hermit_sts_tryphon_barsauma",),
                (2, 2): ("gregory_the_theologian",)}),
        (2047, {(1, 24): ("hermit_sts_tryphon_barsauma",),
                (2, 2): ("gregory_the_theologian",)}),
        # Easter April 14, leap: January from Չ with the ՉՈ note (p610.034-051).
        (2120, {(1, 29): ("eugenia_the_virgin_and_family",),
                (1, 30): ("andrew_the_general_and_martyrs",),
                (2, 1): ("adrian_and_his_wife",),
                (2, 3): ("gregory_the_theologian",)}),
        # Easter April 17, leap (January from Ռ) and April 18, common (Ռ).
        (2044, {(1, 26): ("hermit_sts_tryphon_barsauma",)}),
        (2049, {(1, 26): ("hermit_sts_tryphon_barsauma",)}),
        # Easter April 18, leap (January from Ս) and April 19, common (Ս).
        (2060, {(1, 31): ("gregory_the_theologian",)}),
        (2071, {(1, 31): ("gregory_the_theologian",)}),
        # Easter April 25, common; section Փ.
        (2038, {(1, 26): ("hermit_sts_tryphon_barsauma",)}),
    )

    def test_each_year_type_serves_the_printed_saint(self):
        for year, days in self.CASES:
            self.assertNotIn(engine._year_type(year), engine._REFERENCE_CACHE_YEAR_TYPES)
            for (month, day), canons in days.items():
                d = D(year, month, day)
                with self.subTest(date=d.isoformat()):
                    served = _day(d)
                    self.assertEqual(SOURCE, served["Source"])
                    self.assertEqual("source-derived", served["Confidence"])
                    self.assertEqual(engine._NOTE_SECOND_VOLUME_ROW, served["Note"])
                    self.assertEqual(_name(*canons), served["Liturgical Day"])
                    # A joined line reads the first-named canon's proper.
                    self.assertEqual(FIRST_READING[canons[0]], served["ReadingsList"][0])

    def test_the_cases_cover_every_year_type_of_the_table(self):
        """Twenty of the table's twenty-one year types. The twenty-first, Easter March 22
        in a common year, no longer differs: the summer pins were since taken from the
        source and the table now agrees with section Ա (p558.016-043)."""
        self.assertEqual(20, len({engine._year_type(year) for year, _ in self.CASES}))
        for (month, day), canon in {(7, 6): "cyprian_martyrs_and_virgins",
                                    (7, 18): "peter_the_patriarch_blaise"}.items():
            self.assertEqual(_name(canon), _day(D(2285, month, day))["Liturgical Day"])

    def test_no_pool_saint_is_kept_twice_in_these_years(self):
        """What the replayed coordinates used to do: Eugenius on January 24 and again on
        the 28th (2036), Theodosius in January and in July (2032)."""
        for year, _ in self.CASES:
            seen = {}
            d = D(year, 1, 1)
            while d.year == year:
                for sid in _served_ids(d):
                    if engine.packed_pool(sid) is not None:
                        self.assertNotIn(sid, seen, f"{sid} on {seen.get(sid)} and {d}")
                        seen[sid] = d
                d += datetime.timedelta(days=1)


class TestRowsThatRestOnAnInferredRule(unittest.TestCase):
    """IR-1: in a leap year no pooled saint is kept twice and none is omitted. Its rows
    are not printed, and the day says so."""

    CASES = (
        # pair ՀԿ (Easter April 5, leap): the Theologian alone on August 1; Vahan alone
        # on January 23.
        (D(2048, 8, 1), ("gregory_the_theologian",)),
        (D(2048, 1, 23), ("vahan_of_goghtn",)),
        # pair ԿԾ (Easter April 4, leap; only 2488).
        (D(2488, 7, 31), ("fathers_athanasius_and_cyril", "gregory_the_theologian")),
        (D(2488, 1, 22), ("cyricus_and_his_mother",)),
        # pair ՂՁ (Easter April 7, leap): Athanasius and Cyril alone on January 27.
        (D(2080, 1, 27), ("fathers_athanasius_and_cyril",)),
    )

    def test_the_day_is_marked_as_an_inferred_rule_and_names_it(self):
        for d, canons in self.CASES:
            with self.subTest(date=d.isoformat()):
                served = _day(d)
                self.assertEqual(SOURCE, served["Source"])
                self.assertEqual("inferred-rule", served["Confidence"])
                self.assertIn("IR-1", served["Note"])
                self.assertIn("docs/sources/inferred-rules.md", served["Note"])
                self.assertNotIn("printed line names", served["Note"])
                self.assertEqual(_name(*canons), served["Liturgical Day"])
                self.assertEqual(FIRST_READING[canons[0]], served["ReadingsList"][0])

    def test_the_readings_the_register_said_would_change(self):
        """inferred-rules.md, IR-1, "Not yet served": August 1 in the ՀԿ years takes the
        Theologian's proper, July 31, 2488 Athanasius and Cyril's."""
        for year in (2048, 2268, 2336, 2420):
            self.assertEqual("Proverbs 8.33-36", _day(D(year, 8, 1))["ReadingsList"][0])
        self.assertEqual("Proverbs 11.2-11", _day(D(2488, 7, 31))["ReadingsList"][0])

    def test_every_rule_in_the_artifact_has_a_note_and_a_laydown_basis(self):
        with open(ARTIFACT, encoding="utf-8") as fh:
            artifact = json.load(fh)
        rules = set()
        for section in artifact.values():
            for rec in section.values():
                for one in (rec.values() if isinstance(rec, dict) else (rec,)):
                    # A printed row with a fifth element (``reads``) has None here.
                    if one and len(one) > 3 and one[3] is not None:
                        rules.add(one[3])
        self.assertEqual({"IR-1"}, rules)
        self.assertEqual(rules, set(engine._NOTE_SECOND_VOLUME_INFERRED_RULES))
        with open(LAYDOWN, encoding="utf-8", newline="") as fh:
            unprinted = [row for row in csv.DictReader(fh, delimiter="\t")
                         if not row["line_ids"]]
        self.assertTrue(unprinted)
        for row in unprinted:
            self.assertTrue(row["basis"].startswith("not printed: inferred rule IR-1"))

    def test_the_two_cached_pairs_are_not_touched(self):
        """Pairs ԷԶ (2016) and ԻԺ (2024) are cached year types: the tier does not fire in
        any of their years, so what they serve is what it was."""
        for d in (D(2016, 7, 23), D(2016, 7, 30), D(2024, 1, 18), D(2168, 7, 23),
                  D(2176, 1, 18)):
            self.assertTrue(calendar.isleap(d.year))
            self.assertIsNone(engine._tier_second_volume_row(d), d)


class TestPrintedTransfersAndJoinedDays(unittest.TestCase):
    """Section 6.3 and the pre-Lent cohort days that were a best guess: rows that move or
    join a feast outside the saint pools. Each feast's readings are its own First Volume
    canon; a joined line reads the first-named canon's (IR-2)."""

    SARKIS = ["Proverbs 3.13-17", "Isaiah 41.1-3",
              "St. Paul's Epistle to the Ephesians 6.10-17", "Luke 21.10-19"]
    ATOM = ["Wisdom 6.12-21", "Isaiah 18.7-19.7",
            "St. Paul's Second Epistle to the Corinthians 4.10-5.5", "John 16.1-5"]
    SUKIASIAN = ["Proverbs 22.1-12", "Isaiah 56.6-7",
                 "St. Paul's Epistle to the Hebrews 11.32-40", "Luke 12.4-8"]
    # p460.064-074 (the print numbers Malachi 4.5-7; the engine cites it as the site does).
    JOHN = ["Proverbs 8.4-11", "Malachi 4.4-6", "Isaiah 40.3-5",
            "Acts of the Apostles 13.25-33", "Luke 1.57-80"]
    # p465.073-080.
    VARDANANK = ["Wisdom 3.1-8", "Isaiah 49.8-9",
                 "St. Paul's Epistle to the Hebrews 12.1-7", "Luke 6.20-26"]
    # p468.036-043.
    CYRIL = ["Proverbs 11.2-11", "Isaiah 61.3-7",
             "St. Paul's Second Epistle to Timothy 4.1-8", "John 10.11-16"]
    # p470.034-042.
    PIT = ["Wisdom 1.15-2.22", "Micah 7.7-10",
           "St. Paul's Epistle to the Philippians 1.12-21", "Matthew 16.24-28"]
    # p486.065-p487.008, the seven of the Annunciation's proper.
    ANNUNCIATION = ["Song of Solomon 1.2-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
                    "Zechariah 2.10-13", "Malachi 3.1-2",
                    "St. Paul's Second Epistle to the Corinthians 6.16-7.1", "Luke 1.26-38"]

    CYRIL_AND_JOHNS = ("cyril_of_jerusalem_cyril_and_anna",
                       "john_the_patriarch_of_jerusalem")
    JOHN_ID = "feast_of_the_birth_of_st_john_the_forerunner"

    def _assert(self, d, canons, readings):
        with self.subTest(date=d.isoformat()):
            served = _day(d)
            self.assertEqual(SOURCE, served["Source"])
            self.assertEqual("source-derived", served["Confidence"])
            self.assertEqual(_name(*canons), served["Liturgical Day"])
            self.assertEqual(readings, served["ReadingsList"])

    def _kept_once(self, year, sid):
        days = []
        d = D(year, 1, 1)
        while d < D(year, 6, 1):
            if sid in _served_ids(d):
                days.append(d)
            d += datetime.timedelta(days=1)
        self.assertEqual(1, len(days), f"{sid} in {year}: {days}")
        return days[0]

    def test_section_a_cyril_joins_the_patriarchs_john(self):
        # Ա p557.039-044 (Easter March 22): February 14, Cyril's Saturday, is the
        # Presentation (p557.038); he is kept with the patriarchs John on the 21st.
        self._assert(D(2285, 2, 21), self.CYRIL_AND_JOHNS, self.CYRIL)
        self.assertEqual(D(2285, 2, 21), self._kept_once(2285, self.CYRIL_AND_JOHNS[0]))

    def test_section_d_john_takes_sargis_saturday(self):
        # Դ p564.023-030 (Easter March 25): "20. Sat. St. John the Forerunner"; "22. Mon.
        # Sargis ..., - and the Atomian Generals". A common year, and the same section in
        # no leap year (none has Easter March 24).
        for year in (2035, 2046):
            self._assert(D(year, 1, 20), (self.JOHN_ID,), self.JOHN)
            self._assert(D(year, 1, 22), ("sarkis", "atom"), self.SARKIS)
            self._kept_once(year, self.JOHN_ID)
            self._kept_once(year, "sarkis")

    def test_section_e_theodore_joins_the_atomians(self):
        # Ը p573.049-050 (Easter March 29; printed "28. Mon.", the Monday is the 26th):
        # Theodore's Saturday is February 14, the Presentation (p573.054). 2032 is a leap
        # year with Easter March 28, which reads January from Ը.
        for year in (2043, 2032):
            self._assert(D(year, 1, 26), ("atom", "theodore_the_general"), self.ATOM)
            self.assertEqual(D(year, 1, 26), self._kept_once(year, "theodore_the_general"))
            # Mark and his companions keep their own Monday, a week on.
            self.assertEqual(D(year, 2, 2), self._kept_once(year, "mark_the_bishop_pionius"))

    def test_section_dz_the_vardanank_on_monday(self):
        # Ձ p593.010-014 (Easter April 7): "4. Mon. The Atomian Generals, - and Bishop
        # Mark, Pionius, and the rest. 11. Mon. The Vardanank Generals. 14. Thu. The
        # Presentation." 2064 is a leap year with Easter April 6.
        for year in (2075, 2064):
            self._assert(D(year, 2, 4), ("atom", "mark_the_bishop_pionius"), self.ATOM)
            self._assert(D(year, 2, 11), ("vartan_the_general",), self.VARDANANK)
            self.assertEqual(D(year, 2, 11), self._kept_once(year, "vartan_the_general"))
            self.assertEqual(D(year, 2, 4), self._kept_once(year, "mark_the_bishop_pionius"))

    def test_section_o_the_voskians_join_the_sukiasians(self):
        # Ո p608.018-020 (Easter April 14): the Voskians' Thursday is the Presentation.
        # 2036 is a leap year with Easter April 13.
        for year in (2047, 2036):
            self._assert(D(year, 2, 12), ("sukiasian", "voskian"), self.SUKIASIAN)
            self.assertEqual(D(year, 2, 12), self._kept_once(year, "voskian"))

    def test_section_s_the_atomians_are_named_before_sargis(self):
        # Ս p619.062-065 (Easter April 19): "14. Sat. The Presentation ... 16. Mon. The
        # Atomian Generals, - and Sargis and his son, and the rest." The first-named
        # canon's readings are read (IR-2). 2060 is a leap year with Easter April 18.
        for year in (2071, 2060):
            self._assert(D(year, 2, 16), ("atom", "sarkis"), self.ATOM)
            self.assertEqual(D(year, 2, 16), self._kept_once(year, "sarkis"))

    def test_sections_a_b_g_sargis_joins_the_atomians_on_their_monday(self):
        # Ա p557.021-029, Բ p560.034-041, Գ p562.011-018: John the Forerunner on Sargis's
        # Saturday, "Mon. Sargis and his son ..., - and the Atomian Generals". Year types
        # no cached year has: Easter March 22 (2285), March 22 in a leap year, which reads
        # January from Բ (2972), March 23 (2600) and March 24 (2391).
        for d in (D(2285, 1, 19), D(2972, 1, 20), D(2600, 1, 20), D(2391, 1, 21)):
            self._assert(d, ("sarkis", "atom"), self.SARKIS)
            self.assertEqual(d, self._kept_once(d.year, "sarkis"))
            self.assertEqual(d, self._kept_once(d.year, "atom"))

    def test_section_j_the_atomians_join_the_sukiasians_on_their_tuesday(self):
        # Ջ p615.032-035: "14. Mon. The Presentation. 15. Tue. The Atomians, - and the
        # Sukiasians." 2028 is a leap year with Easter April 16, which reads February
        # from Ջ.
        self._assert(D(2028, 2, 15), ("atom", "sukiasian"), self.ATOM)
        self.assertEqual(D(2028, 2, 15), self._kept_once(2028, "atom"))
        self.assertEqual(D(2028, 2, 15), self._kept_once(2028, "sukiasian"))

    def test_the_cohort_rows_are_cited_where_the_ladder_already_serves_them(self):
        """The rows added 2026-12-30 change no reading: where a lower tier serves the day
        as printed, the day keeps its Source and its items cite the row's lines. On
        February 13 only the row's canon's items do: the eve of the Presentation's
        (p462.050) are cited by their own lines (TestTheRowsLinesAreItsCanonsOwn)."""
        cases = {
            D(2008, 1, 21): ("p562.015", "p562.016", "p562.017", "p562.018"),  # Գ
            D(2023, 2, 6): ("p597.046", "p597.047", "p597.048"),               # Ճ
            D(2023, 2, 13): ("p597.049",),                                     # Ճ
            D(2039, 2, 7): ("p599.042", "p599.043"),                           # Մ
            D(2017, 2, 13): ("p613.004",),                                     # Պ
            D(2022, 2, 15): ("p615.033", "p615.034", "p615.035"),              # Ջ
            D(2009, 1, 31): ("p603.064", "p603.065", "p603.066"),              # Ն
        }
        for d, lines in cases.items():
            with self.subTest(date=d.isoformat()):
                served = engine.compute_armenian_lectionary(d)
                self.assertNotEqual(SOURCE, served["Source"])
                items = [it for g in served["Services"] for it in g["items"]
                         if it["type"] != "office_gospel" and not _of_the_eve(it, lines)]
                self.assertTrue(items)
                for it in items:
                    self.assertTrue(set(lines) <= set(it["lines"]), it)

    def test_the_saint_rows_are_cited_where_the_ladder_already_serves_them(self):
        """The Assumption-season, Advent and John the Forerunner rows added 2026-12-30
        change no name or Source: the ladder below already serves each day as printed, and
        its items cite the row's lines. One day per canon that heads a row, each in a year
        type the reference cache does not hold, where the row tier is asked. (On Abgar's
        rubric rows, Ծ here, the post-pass then reads Theodosius's Book and Gospel:
        tests/test_print_corrections.TestAbgarsMovedTuesdayReadsTheodosiussBookAndGospel.)"""
        cases = {
            D(2285, 12, 5): ("p559.070", "p559.071", "p559.072", "p559.073"),  # Ա Nicholas
            D(2600, 12, 1): ("p561.047", "p561.048", "p561.049"),            # Բ Gennaro
            D(2600, 12, 2): ("p561.050", "p561.051", "p561.052", "p561.053"),  # Բ Cornelius
            D(2600, 12, 22): ("p561.068", "p561.069", "p561.070", "p561.071",
                              "p561.072"),                                   # Բ Abraham
            D(1940, 11, 25): ("p563.055", "p563.056", "p563.057", "p563.058",
                              "p563.059"),                                   # Գ Juliana
            D(1940, 12, 3): ("p563.066", "p563.067", "p563.068", "p563.069"),  # Գ Menas
            D(1951, 12, 4): ("p566.023",),                                   # Դ Abgar
            D(1951, 12, 22): ("p566.033", "p566.034"),                       # Դ Basil
            D(1967, 8, 26): ("p567.063",),                                   # Ե Thomas
            D(1967, 9, 2): ("p567.068", "p567.069", "p567.070", "p567.071"),  # Ե James, Simon
            D(1967, 9, 9): ("p567.086", "p567.087", "p567.088"),             # Ե Nicaea
            D(1967, 11, 25): ("p568.018", "p568.019", "p568.020", "p568.021",
                              "p568.022", "p568.023"),                       # Ե Gregory
            D(2027, 11, 29): ("p572.076", "p572.077", "p572.078", "p572.079"),  # Է Juliana
            D(2027, 12, 7): ("p573.001", "p573.002"),                        # Է Egypt
            D(2027, 12, 20): ("p573.013", "p573.014", "p573.015", "p573.016"),  # Է Ignatius
            D(2488, 12, 21): ("p588.010", "p588.011"),                       # Ծ Abgar
            D(2600, 1, 18): ("p560.034", "p560.035"),                        # Բ John
            D(2391, 1, 19): ("p562.011", "p562.012"),                        # Գ John
        }
        for d, lines in cases.items():
            with self.subTest(date=d.isoformat()):
                served = engine.compute_armenian_lectionary(d)
                self.assertNotEqual(SOURCE, served["Source"])
                items = [it for g in served["Services"] for it in g["items"]
                         if it["type"] != "office_gospel"]
                self.assertTrue(items)
                for it in items:
                    self.assertTrue(set(lines) <= set(it["lines"]), it)

    def test_section_r_the_pit_moves_and_the_annunciation_stands_alone(self):
        # Ր p628.017-025 (Easter April 22, both parities; printed "7. Sat." for the
        # 17th): Cyril with the patriarchs John on March 17, the Descent into the Pit on
        # March 24, the Annunciation on April 7.
        for year in (2057, 2068):
            self._assert(D(year, 3, 17), self.CYRIL_AND_JOHNS, self.CYRIL)
            self._assert(D(year, 3, 24), ("gregory_the_illuminator_descent",), self.PIT)
            self._assert(D(year, 4, 7), ("annunciation_to_the_virgin",), self.ANNUNCIATION)
            # Each moved feast is withdrawn from the day it left.
            self.assertEqual(D(year, 3, 24),
                             self._kept_once(year, "gregory_the_illuminator_descent"))
            self.assertEqual(D(year, 3, 17),
                             self._kept_once(year, "john_the_patriarch_of_jerusalem"))
            self.assertEqual(D(year, 4, 7),
                             self._kept_once(year, "annunciation_to_the_virgin"))

    def test_every_april_7_of_that_year_type_is_the_annunciation_alone(self):
        """Thirteen years of 2001-2532 have Easter April 22. Each used to be served as a
        best guess naming St. Gregory's Descent into the Pit beside the Annunciation."""
        years = [y for y in range(2001, LAST_YEAR + 1)
                 if engine._year_type(y)[0] == "04-22"]
        self.assertEqual(13, len(years))
        for year in years:
            self._assert(D(year, 4, 7), ("annunciation_to_the_virgin",), self.ANNUNCIATION)


class TestTheRowsLinesAreItsCanonsOwn(unittest.TestCase):
    """A Second Volume row's lines say why its canons' readings are read today
    (basis-design.md decision 11), so they go on the items of those canons only. On
    February 13 the day also reads the eve of the Presentation (p462.050-083), which no
    row names: its items cite their own lines and not the row's (#186). A row that joins
    two canons both read, or whose rubric reads another canon's Book and Gospel, is cited
    on all the day's items."""

    def _items(self, d):
        served = engine.compute_armenian_lectionary(d)
        return [it for g in served["Services"] for it in g["items"]
                if it["type"] != "office_gospel"]

    def test_february_13_cites_the_row_on_the_saints_items_only(self):
        cases = {
            D(2023, 2, 13): ("p597.049",),             # Ճ, the Ghevondians
            D(2012, 2, 13): ("p597.049",),             # Ճ read in a leap year (04-08L)
            D(2017, 2, 13): ("p613.004",),             # Պ, the Atomians and Sukiasians
            D(2038, 2, 13): ("p636.015", "p636.016"),  # Փ, Thaddeus and Sandoukht
        }
        for d, lines in cases.items():
            with self.subTest(date=d.isoformat()):
                items = self._items(d)
                eve = [it for it in items if _of_the_eve(it, lines)]
                own = [it for it in items if not _of_the_eve(it, lines)]
                self.assertTrue(eve)
                self.assertTrue(own)
                for it in own:
                    self.assertEqual(list(lines), it["lines"][-len(lines):], it)
                for it in eve:
                    self.assertFalse(set(lines) & set(it["lines"]), it)
                    self.assertEqual("p462.050", it["lines"][-1], it)

    def test_a_row_of_two_read_canons_is_cited_on_both(self):
        # Ճ p597.034-036 (Easter April 9): Cyricus and Julitta with Gordius, Polyeuctus
        # and Grigoris, each canon's proper read (p461.032, p461.084).
        lines = ("p597.034", "p597.035", "p597.036")
        items = self._items(D(2023, 1, 23))
        days = {[x for x in it["lines"] if x not in lines][-1] for it in items}
        self.assertEqual({"p461.032", "p461.084"}, days)
        for it in items:
            self.assertEqual(list(lines), it["lines"][-3:], it)

    def test_a_row_whose_rubric_reads_another_canon_is_cited_on_its_readings(self):
        # Չ p612.008-009 (Easter April 15): Abgar on Tuesday, «Գիրք և աւետարան Թէոդոսինն
        # են»: the Book and the Gospel are Theodosius's (p461.017), the psalm Abgar's.
        lines = ("p612.008", "p612.009")
        items = self._items(D(2001, 12, 4))
        days = {[x for x in it["lines"] if x not in lines][-1] for it in items}
        self.assertEqual({"p547.065", "p461.017"}, days)
        for it in items:
            self.assertEqual(list(lines), it["lines"][-2:], it)


class TestTheCanonsBehindTheRows(unittest.TestCase):
    def test_a_table_held_canon_is_that_canons_entry(self):
        """A feast row's readings are the validated table's entry at the canon's usual
        coordinate. The entry must name that canon, or the row is not served."""
        for canon, held in engine._SECOND_VOLUME_FEAST_CANONS.items():
            if held[0] != "table":
                continue
            entry = engine._TABLES[held[1]][held[2]]
            self.assertIn(canon, entry["observance_ids"], canon)
            self.assertEqual(entry["readings"],
                             engine._second_volume_feast_readings(canon, D(2057, 3, 24)))

    def test_every_feast_row_is_headed_by_a_canon_the_engine_can_read(self):
        """Every canon the engine holds heads a feast row or is read by one's rubric (the
        fifth element, the laydown's ``reads``), and each such canon is held."""
        with open(ARTIFACT, encoding="utf-8") as fh:
            artifact = json.load(fh)
        heads, read = set(), set()
        for section in artifact.values():
            for rec in section.values():
                for one in (rec.values() if isinstance(rec, dict) else (rec,)):
                    if one and one[0] == engine._SECOND_VOLUME_FEAST_ZONE:
                        heads.add(one[1])
                        if len(one) > 4:
                            read.add(one[4])
        self.assertEqual({"theodosius_and_the_children"}, read)
        self.assertEqual(heads | read, set(engine._SECOND_VOLUME_FEAST_CANONS))

    def test_a_pool_row_reads_no_other_canon(self):
        """``reads`` is a feast row's: the build refuses it on a pool row, and on a canon
        the engine does not hold."""
        with self.assertRaises(SystemExit):
            build._record("01-19", ["theodosius_and_the_children"], None,
                          "theodosius_and_the_children")
        with self.assertRaises(SystemExit):
            build._record("12-21", ["abgar_the_witness_and_king"], None, "cyricus_and_his_mother")
        self.assertEqual(
            ["FV", "abgar_the_witness_and_king", ["abgar_the_witness_and_king"], None,
             "theodosius_and_the_children"],
            build._record("12-21", ["abgar_the_witness_and_king"], None,
                          "theodosius_and_the_children"))

    def test_the_older_cycle_tier_does_not_read_a_feast_row(self):
        """``_cycle_saint`` knows the saint pools only; a feast row means nothing to it."""
        self.assertIsNone(engine._cycle_saint(D(2075, 2, 11)))
        self.assertIsNone(engine._cycle_saint(D(2057, 3, 24)))


class TestTheBorrowedWinterWeekday(unittest.TestCase):
    """Inferred rule IR-34 (docs/sources/inferred-rules.md): once the three numbered
    Wednesdays and Fridays after the octave are spent, a winter Wednesday or Friday reads
    the pair of the week the year type's section borrows from after Vardavar. Only an Easter April
    25 leap year (section Ք for January and February, p638.054-p639.032) reaches the
    Cyprian week's Wednesday, and there the table replays the Maccabees week's pair, read
    again on February 11 and 13."""

    YEARS = (3784, 4088, 4156, 4224, 4376, 4528, 4680, 4748, 5120, 9288, 9660, 9880)
    PAIRS = {
        (2, 4): ["1 Corinthians 2.12-3.10", "Matthew 18.15-22"],      # p517.077-083
        (2, 6): ["1 Corinthians 5.9-6.10", "Matthew 18.23-35"],       # p518.023-028
        (2, 11): ["1 Corinthians 7.25-35", "Matthew 19.13-26"],       # p519.017-023
    }
    HEADINGS = {(2, 4): "p517.077", (2, 6): "p518.023", (2, 11): "p519.017"}

    def test_the_years_of_the_type(self):
        self.assertEqual(self.YEARS, tuple(y for y in range(1924, 9999)
                                           if engine._year_type(y) == ("04-25", True)))

    def test_february_4_and_6_read_the_cyprian_week(self):
        for year in self.YEARS:
            for md in ((2, 4), (2, 6)):
                d = D(year, *md)
                with self.subTest(date=d.isoformat()):
                    r = engine.compute_armenian_lectionary(d)
                    self.assertEqual(self.PAIRS[md], r["ReadingsList"])
                    self.assertEqual(("first-volume-continua", "inferred-rule"),
                                     (r["Source"], r["Confidence"]))
                    self.assertIn("IR-34", r["Note"])
                    self.assertIn("docs/sources/inferred-rules.md", r["Note"])
                    self.assertEqual([engine._WEEKLY_FAST_IDS[d.weekday()]],
                                     r["ObservanceIds"])

    def test_the_maccabees_week_keeps_its_days(self):
        # February 11 and 13 read it as 3.0.0 does (the 13th with the Presentation's eve).
        for year in self.YEARS:
            r = engine.compute_armenian_lectionary(D(year, 2, 11))
            self.assertEqual(self.PAIRS[(2, 11)], r["ReadingsList"])
            self.assertEqual("source-derived", r["Confidence"])
            r = engine.compute_armenian_lectionary(D(year, 2, 13))
            self.assertEqual(["1 Corinthians 11.1-16", "Mark 1.35-45"], r["ReadingsList"][:2])
            self.assertEqual("first-volume-composite", r["Source"])

    def test_the_items_stand_under_the_week_and_name_the_rule(self):
        for md, heading in self.HEADINGS.items():
            r = engine.compute_armenian_lectionary(D(3784, *md))
            items = [it for g in r["Services"] for it in g["items"]]
            self.assertTrue(items)
            for it in items:
                self.assertEqual(heading, it["lines"][-1], md)
                self.assertEqual((["IR-34"], "inferred"), (it["rules"], it["status"]), md)
            self.assertEqual(["IR-34.borrowed-week"], [e["case"] for e in r["Basis"]], md)

    def test_no_other_weekday_to_2532_is_served_by_the_rule(self):
        """In 1924-2532 the ladder below already reads the borrowed pair wherever the rule
        gives one, so the days keep their Source and Confidence."""
        for year in range(1924, LAST_YEAR + 1):
            if engine._year_type(year) in engine._REFERENCE_CACHE_YEAR_TYPES:
                continue
            d = D(year, 1, 14)
            while d < engine.calculate_gregorian_easter(year) - datetime.timedelta(days=70):
                if d.weekday() in (2, 4):
                    self.assertIsNone(engine._borrowed_weekday(d), d)
                d += datetime.timedelta(days=1)


if __name__ == "__main__":
    unittest.main()
