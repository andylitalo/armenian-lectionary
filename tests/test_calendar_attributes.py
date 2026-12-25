"""Contracts for language-independent calendar routing attributes."""

import datetime
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import calendar_facts, compute_armenian_lectionary  # noqa: E402
from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.observance_catalog import ObservanceCatalog  # noqa: E402


CALENDAR_KEYS = {
    "weekday",
    "is_sunday",
    "is_dominical",
    "is_fast_day",
    "fast_context",
    "is_saints_day",
    "saint_classes",
    "is_cross_feast",
    "is_marian_feast",
    "is_memorial",
}

FAST_CONTEXTS = {
    None,
    "weekly_fast",
    "great_lent",
    "holy_week",
    "fast_of_catechumens",
    "fast_of_prophet_elijah",
    "fast_of_saint_gregory",
    "fast_of_transfiguration",
    "fast_of_assumption",
    "fast_of_holy_cross",
    "fast_of_varaga_cross",
    "fast_of_advent",
    "fast_of_saint_james",
    "fast_of_nativity",
}

SAINT_CLASSES = {
    "archangel",
    "apostle",
    "prophet",
    "forefather",
    "martyr",
    "hierarch",
    "vartapet",
    "monastic",
    "virgin",
    "king",
    "illuminator",
    "hripsimian",
}

# Commemorations that belong to no saints, Cross, Marian or memorial table. Stated, so a new
# commemoration must be classified or added here; it cannot be missed.
OTHER_COMMEMORATIONS = {
    "blessing_of_the_pomegranates", "eve_of_fast_of_advent", "eve_of_fast_of_assumption",
    "eve_of_fast_of_catechumens", "eve_of_fast_of_exaltation",
    "eve_of_fast_of_holy_cross_of_varag", "eve_of_fast_of_illuminator",
    "eve_of_fast_of_nativity", "eve_of_fast_of_nisibis", "eve_of_fast_of_prophet_elijah",
    "eve_of_fast_of_transfiguration", "eve_of_great_lent", "feast_of_holy_etchmiadzin",
    "fifth_sunday_of_great_lent", "fourth_sunday_of_great_lent", "fourth_sunday_red_sunday",
    "lazarus", "octave_of_easter_new", "palm_sunday",
    "remembrance_of_the_armenian_genocide", "second_sunday_of_great_lent",
    "seventh_sunday_of_eastertide", "sixth_sunday_of_great_lent", "ten_virgins",
    "third_sunday_of_eastertide", "third_sunday_of_great_lent",
    "twenty_fourth_day_of_great_lent",
}


class TestCalendarAttributes(unittest.TestCase):
    def test_contract_for_every_supported_date(self):
        day = datetime.date(2001, 1, 1)
        end = datetime.date(2027, 12, 31)
        while day <= end:
            result = compute_armenian_lectionary(day)
            attributes = result["Calendar"]
            self.assertEqual(set(attributes), CALENDAR_KEYS, day)
            self.assertEqual(attributes["weekday"], day.strftime("%A"), day)
            self.assertEqual(attributes["is_sunday"], day.weekday() == 6, day)
            for key in (
                    "is_sunday", "is_dominical", "is_fast_day", "is_saints_day",
                    "is_cross_feast", "is_marian_feast", "is_memorial"):
                self.assertIs(type(attributes[key]), bool, (day, key))
            self.assertIn(attributes["fast_context"], FAST_CONTEXTS, day)
            self.assertIs(type(attributes["saint_classes"]), list, day)
            self.assertTrue(set(attributes["saint_classes"]) <= SAINT_CLASSES, day)
            self.assertEqual(
                len(attributes["saint_classes"]),
                len(set(attributes["saint_classes"])),
                day,
            )
            if attributes["saint_classes"]:
                self.assertTrue(attributes["is_saints_day"], day)
            if attributes["is_fast_day"]:
                self.assertIsNotNone(attributes["fast_context"], day)
            # The date's fact and the observances' marks part on Great Lent's Sundays only:
            # the season's observance is a fast, the Sunday is not a fast day.
            marked = any(o["is_fast"] for o in result["Observances"])
            lenten_sunday = (
                day.weekday() == 6 and attributes["fast_context"] == "great_lent")
            self.assertEqual(marked, attributes["is_fast_day"] or lenten_sunday, day)
            day += datetime.timedelta(days=1)

    def test_language_does_not_change_calendar_identifiers(self):
        day = datetime.date(2026, 6, 1)
        en = compute_armenian_lectionary(day, language="en")
        hy = compute_armenian_lectionary(day, language="hy")
        self.assertEqual(en["Calendar"], hy["Calendar"])

    def test_great_lent_context_does_not_make_sunday_a_fast_day(self):
        sunday = compute_armenian_lectionary(datetime.date(2026, 3, 22))["Calendar"]
        monday = compute_armenian_lectionary(datetime.date(2026, 3, 23))["Calendar"]
        self.assertTrue(sunday["is_sunday"])
        self.assertFalse(sunday["is_fast_day"])
        self.assertEqual(sunday["fast_context"], "great_lent")
        self.assertTrue(monday["is_fast_day"])
        self.assertEqual(monday["fast_context"], "great_lent")

    def test_named_and_weekly_fast_contexts(self):
        catechumens = compute_armenian_lectionary(
            datetime.date(2026, 1, 26))["Calendar"]
        weekly = compute_armenian_lectionary(datetime.date(2026, 1, 14))["Calendar"]
        self.assertEqual(catechumens["fast_context"], "fast_of_catechumens")
        self.assertEqual(weekly["fast_context"], "weekly_fast")

    def test_fast_collisions_preserve_both_calendar_identities(self):
        nativity = compute_armenian_lectionary(
            datetime.date(2026, 9, 8))["Calendar"]
        conception = compute_armenian_lectionary(
            datetime.date(2026, 12, 9))["Calendar"]
        annunciation = compute_armenian_lectionary(
            datetime.date(2023, 4, 7))["Calendar"]

        self.assertTrue(nativity["is_fast_day"])
        self.assertEqual(nativity["fast_context"], "fast_of_holy_cross")
        self.assertTrue(nativity["is_marian_feast"])
        self.assertTrue(conception["is_fast_day"])
        self.assertEqual(conception["fast_context"], "fast_of_saint_james")
        self.assertTrue(conception["is_marian_feast"])
        self.assertTrue(annunciation["is_fast_day"])
        self.assertEqual(annunciation["fast_context"], "holy_week")
        self.assertTrue(annunciation["is_marian_feast"])

    def test_source_derived_varaga_and_saint_james_fast_windows(self):
        varaga = compute_armenian_lectionary(
            datetime.date(2026, 9, 21))["Calendar"]
        saint_james = compute_armenian_lectionary(
            datetime.date(2026, 12, 7))["Calendar"]

        self.assertTrue(varaga["is_fast_day"])
        self.assertEqual(varaga["fast_context"], "fast_of_varaga_cross")
        self.assertTrue(saint_james["is_fast_day"])
        self.assertEqual(saint_james["fast_context"], "fast_of_saint_james")

    def test_saint_day_and_broad_classes(self):
        hripsime = compute_armenian_lectionary(
            datetime.date(2026, 6, 1))["Calendar"]
        hermits = compute_armenian_lectionary(
            datetime.date(2026, 1, 19))["Calendar"]
        self.assertTrue(hripsime["is_saints_day"])
        self.assertEqual(
            hripsime["saint_classes"], ["martyr", "virgin", "hripsimian"])
        self.assertTrue(hermits["is_saints_day"])
        self.assertEqual(hermits["saint_classes"], ["monastic"])

    def test_cross_feast_is_not_the_cross_season(self):
        feast = compute_armenian_lectionary(datetime.date(2026, 9, 13))["Calendar"]
        sunday_after = compute_armenian_lectionary(
            datetime.date(2026, 9, 20))["Calendar"]
        self.assertTrue(feast["is_cross_feast"])
        self.assertTrue(feast["is_dominical"])
        self.assertFalse(sunday_after["is_cross_feast"])

    def test_marian_feast_is_not_a_fast_named_for_mary(self):
        fast = compute_armenian_lectionary(datetime.date(2026, 8, 10))["Calendar"]
        feast = compute_armenian_lectionary(datetime.date(2026, 8, 16))["Calendar"]
        self.assertFalse(fast["is_marian_feast"])
        self.assertTrue(fast["is_fast_day"])
        self.assertTrue(feast["is_marian_feast"])
        self.assertTrue(feast["is_dominical"])

    def test_assumption_observance_ends_before_later_sundays(self):
        postfeast = compute_armenian_lectionary(
            datetime.date(2026, 8, 23))["Calendar"]
        belt = compute_armenian_lectionary(
            datetime.date(2026, 8, 30))["Calendar"]
        later_sunday = compute_armenian_lectionary(
            datetime.date(2026, 9, 6))["Calendar"]

        self.assertTrue(postfeast["is_marian_feast"])
        self.assertTrue(belt["is_marian_feast"])
        self.assertFalse(later_sunday["is_marian_feast"])

    def test_church_dedication_is_dominical_but_not_a_cross_feast(self):
        attributes = compute_armenian_lectionary(
            datetime.date(2026, 9, 12))["Calendar"]

        self.assertFalse(attributes["is_cross_feast"])
        self.assertTrue(attributes["is_dominical"])

    def test_the_last_supper_is_dominical_and_elijahs_fast_is_not(self):
        """The Mother See's Ժամագիրք (2016, pp. 5-6) names the Last Supper among the dominical
        days and counts Elijah's fast, Monday to Friday after Pentecost, among the fasts."""
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1):
            easter = engine.calculate_gregorian_easter(year)
            day = lambda n: compute_armenian_lectionary(
                easter + datetime.timedelta(days=n))["Calendar"]
            self.assertTrue(day(-3)["is_dominical"], year)
            self.assertTrue(day(49)["is_dominical"], year)
            for n in range(50, 55):
                self.assertFalse(day(n)["is_dominical"], (year, n))
                self.assertEqual(day(n)["fast_context"], "fast_of_prophet_elijah")

    def test_memorial_can_overlap_a_feast_family(self):
        attributes = compute_armenian_lectionary(
            datetime.date(2026, 9, 14))["Calendar"]
        self.assertTrue(attributes["is_memorial"])
        self.assertTrue(attributes["is_cross_feast"])
        self.assertTrue(attributes["is_dominical"])

    def test_vardanants_source_memorial_marker_is_exposed(self):
        attributes = compute_armenian_lectionary(
            datetime.date(2026, 2, 12))["Calendar"]

        self.assertTrue(attributes["is_saints_day"])
        self.assertTrue(attributes["is_memorial"])

    def test_genocide_commemoration_has_a_source_era_change(self):
        before = compute_armenian_lectionary(
            datetime.date(2015, 4, 24))["Calendar"]
        after = compute_armenian_lectionary(
            datetime.date(2016, 4, 24))["Calendar"]

        self.assertFalse(before["is_saints_day"])
        self.assertTrue(after["is_saints_day"])
        self.assertIn("martyr", after["saint_classes"])

    def test_source_explicit_saint_titles_and_classes(self):
        john = compute_armenian_lectionary(
            datetime.date(2026, 1, 15))["Calendar"]
        translators = compute_armenian_lectionary(
            datetime.date(2026, 10, 10))["Calendar"]
        doctors = compute_armenian_lectionary(
            datetime.date(2026, 10, 24))["Calendar"]

        self.assertTrue(john["is_saints_day"])
        self.assertTrue(translators["is_saints_day"])
        self.assertIn("vartapet", translators["saint_classes"])
        self.assertTrue(doctors["is_saints_day"])
        self.assertIn("vartapet", doctors["saint_classes"])

    def test_the_classes_the_zhamagirk_adds(self):
        """Ժամագիրք (Etchmiadzin, 2016): pp. 359-361 give archangels, forefathers and kings
        propers of their own; the litany on p. 491 names these four kings and no others."""
        def having(name):
            return {i for i, c in calendar_facts.SAINT_CLASSES.items() if name in c}

        self.assertEqual(having("archangel"), {"archangels_gabriel_and_michael"})
        self.assertEqual(having("forefather"), {"forefathers_adam_abel_seth"})
        self.assertEqual(having("king"), {
            "abgar_the_witness_and_king", "constantine_and_helen",
            "theodosius_and_the_children", "tiridates_trdat_the_king"})
        self.assertNotIn("hierarch", calendar_facts.SAINT_CLASSES["forefathers_adam_abel_seth"])

    def test_a_feast_lifts_the_weekly_fast_but_not_a_named_one(self):
        """IR-25: the Exaltation's Wednesday and the Assumption octave are not fast days;
        the Birth of the Mother of God inside the Holy Cross fast is."""
        for date in ((2026, 9, 16), (2026, 9, 18), (2026, 8, 19), (2023, 9, 8)):
            with self.subTest(date=date):
                calendar = compute_armenian_lectionary(datetime.date(*date))["Calendar"]
                self.assertFalse(calendar["is_fast_day"])
                self.assertIsNone(calendar["fast_context"])
        inside = compute_armenian_lectionary(datetime.date(2026, 9, 8))["Calendar"]
        self.assertTrue(inside["is_fast_day"])

    def test_gregorys_sons_and_grandsons_claim_no_class(self):
        """Whether ``illuminator`` covers Gregory's family is undecided, so the day uses the
        general saints' branch; Gregory's own days keep the class."""
        family = compute_armenian_lectionary(datetime.date(2026, 7, 25))
        self.assertEqual(
            family["ObservanceIds"], ["gregory_the_illuminator_sons_and_grandsons"])
        self.assertTrue(family["Calendar"]["is_saints_day"])
        self.assertEqual(family["Calendar"]["saint_classes"], [])
        for sid in ("gregory_the_illuminator_descent",
                    "gregory_the_illuminator_coming_out_of_pit"):
            self.assertEqual(calendar_facts.SAINT_CLASSES[sid], ("illuminator",))

    def test_an_approved_title_that_says_martyrs_has_the_class(self):
        titled = [i for i in calendar_facts.SAINT_CLASSES
                  if re.search(r"\bmartyrs?\b", engine._OBSERVANCE_CATALOG[i]["en"], re.I)]
        self.assertIn("saintly_princes_sahak_and_hamazasp", titled)
        for i in titled:
            self.assertIn("martyr", calendar_facts.SAINT_CLASSES[i], i)

    def test_eastertide_is_dominical_on_the_eve_of_the_annunciation(self):
        """April 6 is served by a tier with its own ``Season`` label; the fifty days are
        counted from Easter, not read from that label."""
        for year in (2005, 2010, 2015):
            calendar = compute_armenian_lectionary(datetime.date(year, 4, 6))["Calendar"]
            self.assertTrue(calendar["is_dominical"], year)

    def test_an_unresolved_day_has_no_calendar(self):
        """Without a catalog the ids are unknown, so nothing is claimed: not ``False``."""
        shipped = engine._OBSERVANCE_CATALOG
        engine._OBSERVANCE_CATALOG = ObservanceCatalog({})
        try:
            result = compute_armenian_lectionary(datetime.date(2026, 6, 1))
        finally:
            engine._OBSERVANCE_CATALOG = shipped
        self.assertEqual(result["Observances"], [])
        self.assertIsNone(result["Calendar"])

    def test_a_rename_does_not_move_a_fact(self):
        shipped = engine._OBSERVANCE_CATALOG
        engine._OBSERVANCE_CATALOG = shipped.replacing("wednesday_fast", en="Renamed")
        try:
            result = compute_armenian_lectionary(datetime.date(2026, 1, 14))
        finally:
            engine._OBSERVANCE_CATALOG = shipped
        self.assertEqual(result["Liturgical Day"], "Renamed")
        self.assertEqual(result["Calendar"]["fast_context"], "weekly_fast")

    def test_service_selection_data_is_out_of_scope(self):
        result = compute_armenian_lectionary(datetime.date(2026, 4, 7))
        for key in (
                "Service Data", "Service Profile", "Trisagion", "Karoz", "Mesedi",
                "Hamparsum"):
            self.assertNotIn(key, result)


class TestTheTablesCoverTheCatalog(unittest.TestCase):
    TABLES = (
        set(calendar_facts.SAINT_CLASSES), calendar_facts.CROSS_FEASTS,
        calendar_facts.MARIAN_FEASTS, calendar_facts.MEMORIALS,
        calendar_facts.DOMINICAL_OBSERVANCES, calendar_facts.WEEKLY_FASTS,
        {calendar_facts.GENOCIDE_REMEMBRANCE},
    )

    def test_every_id_is_in_the_catalog(self):
        for table in self.TABLES:
            for sid in table:
                self.assertIn(sid, engine._OBSERVANCE_CATALOG)

    def test_every_commemoration_is_classified_or_declared_other(self):
        classified = set().union(*self.TABLES[:5])
        commemorations = {
            sid for sid, entry in engine._OBSERVANCE_CATALOG.items() if entry["is_comm"]}
        self.assertEqual(commemorations - classified, OTHER_COMMEMORATIONS)

    def test_saint_classes_are_known_and_in_served_order(self):
        self.assertEqual(set(calendar_facts.SAINT_CLASS_ORDER), SAINT_CLASSES)
        for sid, classes in calendar_facts.SAINT_CLASSES.items():
            order = [calendar_facts.SAINT_CLASS_ORDER.index(name) for name in classes]
            self.assertEqual(order, sorted(set(order)), sid)


if __name__ == "__main__":
    unittest.main()
