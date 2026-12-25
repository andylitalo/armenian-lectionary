"""The readings the printed Տօնացոյց appoints that are not scripture (#135).

``docs/sources/non-scripture-readings.tsv`` is the catalog, and
``armenian_lectionary/data/non_scripture_readings.json`` its projection
(``python -m dev.print_pass.non_scripture``). The engine serves each by reference: the day's
``NonScriptureReadings`` and each ``Services`` group's ``non_scripture_readings``.

``TestTheCatalog`` needs nothing. ``TestWhereTheyAreRead`` reuses the sweep of every kind of
day in 1924-2532 that ``tests/test_reading_services.py`` makes (``services.served_days``),
and sweeps 2001-2027 once more for the counts there. ``TestTheShape`` checks single days.
"""
import datetime
import functools
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.non_scripture_readings import (  # noqa: E402
    NON_SCRIPTURE_READINGS_PATH, NonScriptureReadings)
from armenian_lectionary.reading_services import load_catalog  # noqa: E402
from dev.print_pass import non_scripture, services  # noqa: E402
from tests.test_reading_services import _days  # noqa: E402

# Each reading: its service, part and basis, and ``after``, the place in that group's
# ``readings`` it follows (None: before them all), the same on every day it is read.
WHERE = {
    "testament_of_great_friday": ("morning", None, "rubric", 0),        # after John 18.28-19.16
    "letter_of_cyril_to_constantius": ("morning", "blessing_of_the_fields", "rubric", None),
    "death_of_zechariah": ("midday", None, "rubric", 0),                # after Zechariah 3.7-4.9
    "hosea_oak_of_shiloh": ("midday", None, "rubric", 1),               # after Exodus 15.23-27
    "jeremiah_hides_the_ark": ("midday", None, "rubric", 3),            # after 2 Samuel 6.12-19
    "death_of_isaiah": ("midday", None, "rubric", 0),                   # after Isaiah 6.1-10
    "repose_of_john_the_evangelist": ("morning", None, "items", None),  # a morning of its own
}
DAYS_1924_2532 = 609    # each reading, once a year
DAYS_2001_2027 = 27
# One date of each, 2026.
DATES = {
    "testament_of_great_friday": datetime.date(2026, 4, 3),
    "letter_of_cyril_to_constantius": datetime.date(2026, 5, 3),
    "death_of_zechariah": datetime.date(2026, 6, 30),
    "hosea_oak_of_shiloh": datetime.date(2026, 7, 4),
    "jeremiah_hides_the_ark": datetime.date(2026, 7, 11),
    "death_of_isaiah": datetime.date(2026, 7, 16),
    "repose_of_john_the_evangelist": datetime.date(2026, 12, 29),
}


def strip(result):
    """``result`` without what #135 adds: ``NonScriptureReadings``, each group's
    ``non_scripture_readings``, and a group only those open."""
    out = {k: v for k, v in result.items() if k != "NonScriptureReadings"}
    if "Services" in out:
        out["Services"] = [{k: v for k, v in g.items() if k != "non_scripture_readings"}
                           for g in out["Services"]
                           if g["readings"] or not g["non_scripture_readings"]]
    return out


class _Without:
    """The engine with no non-scripture readings: what it served before #135."""

    def __enter__(self):
        self.saved = engine._NON_SCRIPTURE_READINGS
        engine._NON_SCRIPTURE_READINGS = NonScriptureReadings()

    def __exit__(self, *exc):
        engine._NON_SCRIPTURE_READINGS = self.saved


@functools.lru_cache(maxsize=None)
def _served():
    """``{(readings, ids): (Services, NonScriptureReadings)}`` for each kind of day."""
    return {key: engine._services(list(key[0]), list(key[1]), "en") for key in _days()}


class TestTheCatalog(unittest.TestCase):

    def setUp(self):
        self.rows = non_scripture.read()

    def test_the_json_is_the_catalogs_projection(self):
        with open(NON_SCRIPTURE_READINGS_PATH, encoding="utf-8") as f:
            self.assertEqual(f.read(), non_scripture.render(non_scripture.projection(self.rows)),
                             "run python -m dev.print_pass.non_scripture")

    def test_the_rows(self):
        self.assertEqual([r["id"] for r in self.rows], list(WHERE))
        catalog, observances = load_catalog(), engine._OBSERVANCE_CATALOG
        for r in self.rows:
            with self.subTest(r["id"]):
                self.assertEqual(list(r), list(non_scripture.COLUMNS))
                self.assertEqual((r["service"], r["part"] or None, r["basis"]),
                                 WHERE[r["id"]][:3])
                self.assertIn(r["service"], catalog["services"])
                if r["part"]:
                    self.assertIn(r["part"], catalog["parts"])
                for sid in r["ids"].split("|"):
                    self.assertIn(sid, observances)
                self.assertIn(r["work"], non_scripture.WORKS)
                # A date for the Յայսմաւուրք only, MM-DD.
                if r["work"] == "haysmavurk":
                    self.assertRegex(r["date"], r"^(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
                else:
                    self.assertEqual(r["date"], "")
                self.assertTrue(r["en"] and r["hy"] and r["kind"] and r["note"])
                self.assertRegex(r["lines"], r"^p\d{3}\.\d{3}(-\d{3})?$")
                self.assertRegex(r["rubric"], r"^p\d{3}\.\d{3}$")
                # The Ճաշոց is cited by line id only.
                self.assertRegex(r["chashots"], r"^p\d{3}\.\d{3}-(p\d{3}\.)?\d{3}$")
                self.assertRegex(r["hy"], r"^[Ա-և .]+$")

    def test_without_the_file_no_day_serves_one(self):
        self.assertEqual(len(NonScriptureReadings.load("/nonexistent.json")), 0)
        with _Without():
            r = engine.compute_armenian_lectionary(DATES["testament_of_great_friday"])
        self.assertEqual(r["NonScriptureReadings"], [])
        self.assertTrue(all(g["non_scripture_readings"] == [] for g in r["Services"]))


class TestWhereTheyAreRead(unittest.TestCase):
    """Every kind of day in 1924-2532."""

    def test_the_counts(self):
        days = Counter()
        for key, (sv, listed) in _served().items():
            for x in listed:
                days[x["id"]] += _days()[key][0]
        self.assertEqual(days, {sid: DAYS_1924_2532 for sid in WHERE})
        recent = Counter()
        for (readings, ids), (n, _) in services.served_days(2001, 2027).items():
            for x in engine._services(list(readings), list(ids), "en")[1]:
                recent[x["id"]] += n
        self.assertEqual(recent, {sid: DAYS_2001_2027 for sid in WHERE})

    def test_every_day_with_the_ids_reads_it(self):
        data = engine._NON_SCRIPTURE_READINGS
        for (readings, ids), (sv, listed) in _served().items():
            self.assertEqual([x["id"] for x in listed], [p.id for p in data.for_day(ids)], ids)

    def test_the_places(self):
        data = {p.id: p for p in engine._NON_SCRIPTURE_READINGS.placements}
        for (readings, ids), (sv, listed) in _served().items():
            placed = [(g, x) for g in sv for x in g["non_scripture_readings"]]
            self.assertEqual(sorted(x["index"] for _, x in placed), list(range(len(listed))),
                             ids)
            for g, x in placed:
                sid = listed[x["index"]]["id"]
                service, part, basis, after = WHERE[sid]
                self.assertEqual((g["id"], x["part"] and x["part"]["id"], x["basis"],
                                  x["after"]), (service, part, basis, after), (ids, sid))
                # ``after`` is a place in the group's ``readings``, and that reading is the
                # catalog's printed citation.
                if after is not None:
                    self.assertLess(after, len(g["readings"]), ids)
                    self.assertEqual(readings[g["readings"][after]["index"]],
                                     data[sid].after, ids)
                elif sid == "letter_of_cyril_to_constantius":
                    self.assertEqual(readings[g["readings"][0]["index"]], "Galatians 6.14-18")

    def test_only_the_repose_of_john_opens_a_group(self):
        opened = set()
        for (readings, ids), (sv, listed) in _served().items():
            for k, g in enumerate(sv):
                if not g["readings"]:
                    opened.add(listed[g["non_scripture_readings"][0]["index"]]["id"])
                    # The day's morning, before its Midday (p548.073-089).
                    self.assertEqual((g["id"], g["hour"]), ("morning", None), ids)
                    self.assertEqual([h["id"] for h in sv[k + 1:]], ["midday"], ids)
        self.assertEqual(opened, {"repose_of_john_the_evangelist"})

    def test_nothing_else_changes(self):
        """Without what #135 adds, ``Services`` is what the engine served before it, on
        every kind of day: no index or list moves."""
        with _Without():
            before = {key: engine._services(list(key[0]), list(key[1]), "en")
                      for key in _days()}
        for key, (sv, listed) in _served().items():
            self.assertEqual(strip({"Services": sv}), strip({"Services": before[key][0]}), key)
            self.assertEqual(before[key][1], [], key)


class TestTheShape(unittest.TestCase):

    def test_each_day(self):
        catalog = engine._NON_SCRIPTURE_READINGS.readings
        for sid, day in DATES.items():
            for language in ("en", "hy"):
                with self.subTest(sid=sid, language=language):
                    r = engine.compute_armenian_lectionary(day, language)
                    keys = list(r)
                    self.assertEqual(keys[keys.index("Services") + 1], "NonScriptureReadings")
                    self.assertEqual(r["NonScriptureReadings"], [
                        {"id": sid, "name": catalog[sid][language],
                         "source": catalog[sid]["source"]}])
                    self.assertEqual(list(r["NonScriptureReadings"][0]["source"]),
                                     ["work", "date"])
                    for g in r["Services"]:
                        self.assertEqual(list(g), ["id", "name", "hour", "readings",
                                                   "non_scripture_readings"])
                        for x in g["non_scripture_readings"]:
                            self.assertEqual(list(x), ["index", "after", "part", "basis"])
                    with _Without():
                        self.assertEqual(strip(r), strip(engine.compute_armenian_lectionary(
                            day, language)))

    def test_only_the_name_follows_the_language(self):
        for sid, day in DATES.items():
            en = engine.compute_armenian_lectionary(day)
            hy = engine.compute_armenian_lectionary(day, "hy")
            self.assertEqual([{**x, "name": None} for x in en["NonScriptureReadings"]],
                             [{**x, "name": None} for x in hy["NonScriptureReadings"]])
            self.assertEqual([x["id"] for x in en["NonScriptureReadings"]], [sid])
            self.assertNotEqual(en["NonScriptureReadings"][0]["name"],
                                hy["NonScriptureReadings"][0]["name"])

            def unnamed(services_):
                return [[{**x, "part": x["part"] and x["part"]["id"]}
                         for x in g["non_scripture_readings"]] for g in services_]
            self.assertEqual(unnamed(en["Services"]), unnamed(hy["Services"]))

    def test_a_day_without_one(self):
        r = engine.compute_armenian_lectionary(datetime.date(2026, 6, 1))
        self.assertEqual(r["NonScriptureReadings"], [])
        self.assertEqual([g["non_scripture_readings"] for g in r["Services"]], [[]])

    def test_after_is_a_place_in_the_group_not_an_index(self):
        # Palm Sunday's evening reads John 12.12-23 twice, in the procession and at the
        # Opening of the Doors, so an index can occur twice in one group. A placement after
        # it (none is printed: this one is made up) points at the group's first place
        # holding that reading, not at ReadingsRefs.
        made_up = NonScriptureReadings({
            "readings": {"x": {"en": "X", "hy": "Խ", "source": {"work": "chashots",
                                                                "date": None}}},
            "placements": [{"id": "x", "any": ["palm_sunday"], "service": "evening",
                            "part": None, "basis": "rubric", "after": "John 12.12-23"}]})
        saved = engine._NON_SCRIPTURE_READINGS
        engine._NON_SCRIPTURE_READINGS = made_up
        try:
            r = engine.compute_armenian_lectionary(datetime.date(2026, 3, 29))
        finally:
            engine._NON_SCRIPTURE_READINGS = saved
        index = [x["printed"] for x in r["ReadingsRefs"]].index("John 12.12-23")
        evening = next(g for g in r["Services"] if g["id"] == "evening")
        places = [k for k, x in enumerate(evening["readings"]) if x["index"] == index]
        self.assertEqual(len(places), 2)
        (x,) = evening["non_scripture_readings"]
        self.assertEqual(x["after"], places[0])
        self.assertNotEqual(x["after"], index)


if __name__ == "__main__":
    unittest.main()
