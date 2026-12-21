"""Which service each reading is read in, from the printed Տօնացոյց's rubrics (#80).

``docs/sources/reading-services.tsv`` is the register: one row per printed reading with its
service, part and hour, and the rubric line that says so. ``docs/sources/service-catalog.tsv``
names the ids. ``armenian_lectionary/data/reading_services.json`` and
``service_catalog.json`` are their projections (``python -m dev.print_pass.services``), and
``armenian_lectionary.reading_services`` reads them for ``ReadingsRefs``.

``TestTheRegister`` needs nothing. ``TestTheRegisterIsTheDraft`` needs grabar-ocr's
``book.bookwide.txt`` and skips without it. ``TestEveryServedReading`` sweeps the engine over
1924-2532 once (about 60 s of CPU, spread over the machine's cores).
``TestTheEngineServesThem`` checks ``ReadingsRefs``.
"""
import csv
import datetime
import functools
import json
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.reading_services import (  # noqa: E402
    READING_SERVICES_PATH, SERVICE_CATALOG_PATH, ReadingServices, load_catalog)
from dev.print_pass import __main__ as cli  # noqa: E402
from dev.print_pass import services, text  # noqa: E402

# Readings a day serves with no service: services.DECLINED's and nothing else, on at most
# this many days of 1924-2532 (Palm Sunday's John 12.44-50 and Etchmiadzin's
# Matthew 14.27-36: 609 each).
NULL_DAYS_CAP = 1218


def _printed_lines() -> set[str]:
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        return {r["line"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                if r["line"]}


class TestTheRegister(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = services.read()
        cls.catalog = services.read_catalog()

    def test_columns(self):
        with open(services.REGISTER, encoding="utf-8") as f:
            self.assertEqual(tuple(f.readline().rstrip("\n").split("\t")), services.COLUMNS)
        with open(services.CATALOG, encoding="utf-8") as f:
            self.assertEqual(tuple(f.readline().rstrip("\n").split("\t")),
                             services.CATALOG_COLUMNS)

    def test_the_catalog(self):
        ids = [r["id"] for r in self.catalog]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(Counter(r["kind"] for r in self.catalog),
                         {"service": 13, "part": 4})
        for r in self.catalog:
            self.assertRegex(r["id"], r"^[a-z_]+$")
            self.assertTrue(r["en"] and r["hy"] and r["book"], r)
            self.assertNotEqual(r["en"], r["hy"], r)

    def test_every_row_names_catalog_ids(self):
        kinds = {r["id"]: r["kind"] for r in self.catalog}
        for r in self.rows:
            self.assertEqual(kinds.get(r["service"]), "service", r)
            self.assertIn(r["part"], {""} | {k for k, v in kinds.items() if v == "part"}, r)
            self.assertRegex(r["hour"], r"^(|[1-9]|1[0-2])$", r)
            self.assertIn(r["rule"], {"rubric", "items", "default", "decided", "reread"}, r)
            self.assertEqual(bool(r["rubric"]), r["rule"] != "default", r)
            self.assertEqual(bool(r["part_rubric"]), bool(r["part"]), r)

    def test_the_rules_counts(self):
        # The register's basis for each service, as the schema doc states it.
        self.assertEqual(Counter(r["rule"] for r in self.rows),
                         {"rubric": 1472, "items": 54, "reread": 42, "default": 12})

    def test_every_printed_reading_has_one_row(self):
        printed = Counter(r["line"] for r in self.rows if r["rule"] != "reread")
        self.assertEqual([line for line, n in printed.items() if n > 1], [])
        want = (_printed_lines() - set(services.NOT_READINGS)) | set(services.UNREAD)
        self.assertEqual(set(printed), want)

    def test_a_reread_points_at_a_printed_row(self):
        printed = {r["line"]: r for r in self.rows if r["rule"] != "reread"}
        rereads = [r for r in self.rows if r["rule"] == "reread"]
        self.assertEqual(len(rereads), sum(len(x[1]) for x in services.REREADS))
        for r in rereads:
            self.assertIn(r["repeat_of"], printed, r)
            self.assertEqual(r["citation"], printed[r["repeat_of"]]["citation"], r)

    def test_a_repeat_points_back_within_its_day(self):
        printed = {r["line"]: r for r in self.rows if r["rule"] != "reread"}
        for r in self.rows:
            if r["repeat_of"] and r["rule"] != "reread":
                first = printed[r["repeat_of"]]
                self.assertEqual((first["day"], first["citation"]), (r["day"], r["citation"]))

    def test_the_catalog_projection_is_current(self):
        with open(SERVICE_CATALOG_PATH, encoding="utf-8") as f:
            shipped = json.load(f)
        self.assertEqual(shipped, json.loads(services.render_json(
            services.catalog_projection(self.catalog), shipped["meta"]["source"])))
        self.assertEqual(set(load_catalog()["services"]) | set(load_catalog()["parts"]),
                         {r["id"] for r in self.catalog})

    def test_the_shipped_services_name_catalog_ids(self):
        catalog = load_catalog()
        data = ReadingServices.load()
        values = {"service", "part", "hour", "basis"}
        conditions = {"any", "all", "none", "nth"}
        for c, rules in data.rules.items():
            # Every rule is a value under conditions, and the last one has none: the default.
            self.assertFalse(rules[-1].keys() & conditions, c)
            for rule in rules:
                self.assertLessEqual(rule.keys(), values | conditions, c)
                self.assertEqual(rule.keys() & values, values, c)
                if rule["service"] is None:
                    self.assertEqual((rule["part"], rule["hour"], rule["basis"]),
                                     (None, None, None), c)
                    continue
                self.assertIn(rule["service"], catalog["services"], c)
                self.assertIn(rule["part"], {None} | set(catalog["parts"]), c)
                self.assertIn(rule["basis"], {"rubric", "items", "default", "reread"}, c)
        for x in data.extras:
            self.assertIn(x["service"], catalog["services"], x)
            self.assertIn(x["basis"], {"rubric", "items", "default", "reread"}, x)


@unittest.skipUnless(os.path.exists(text.bookwide_path()),
                     "grabar-ocr's book.bookwide.txt is not here (set $GRABAR_BOOKWIDE)")
class TestTheRegisterIsTheDraft(unittest.TestCase):
    """The register is what ``python -m dev.print_pass.services --draft`` writes from the
    book text by the rules and decisions in ``dev/print_pass/services.py``. A decision is an
    edit there, then a redraft and a review of the diff."""

    def test_the_draft_reproduces_the_register(self):
        self.assertEqual(services.render(services.draft()), services.render(services.read()))


@functools.lru_cache(maxsize=None)
def _days():
    return services.served_days()


@functools.lru_cache(maxsize=None)
def _paired():
    return services.paired_days(_days())


class TestEveryServedReading(unittest.TestCase):

    def test_the_projection_is_current(self):
        with open(READING_SERVICES_PATH, encoding="utf-8") as f:
            shipped = f.read()
        self.assertEqual(shipped, services.outputs(_days())[services.SERVICES_JSON],
                         "run python -m dev.print_pass.services")

    def test_the_shipped_rules_give_each_day_its_pairing(self):
        data = ReadingServices.load()
        wrong = []
        for (readings, ids), want in _paired().items():
            got = [(e.index, e.citation, e.assignment and
                    {"service": e.assignment.service, "part": e.assignment.part,
                     "hour": e.assignment.hour, "basis": e.assignment.basis})
                   for e in data.entries(readings, ids)]
            want = [(i, c, v and {k: v[k] for k in ("service", "part", "hour", "basis")})
                    for i, c, v in want]
            if got != want:
                wrong.append(ids)
        self.assertEqual(wrong, [])

    def test_every_served_reading_has_a_service(self):
        unexplained, declined, days = [], set(), 0
        for (readings, ids), entries in _paired().items():
            for i, c, v in entries:
                if v is not None:
                    continue
                days += _days()[(readings, ids)][0]
                why = {(sid, c) for sid in ids} & set(services.DECLINED)
                if why:
                    declined |= why
                else:
                    unexplained.append((ids, c))
        self.assertEqual(unexplained, [])
        self.assertEqual(declined, set(services.DECLINED))
        self.assertLessEqual(days, NULL_DAYS_CAP)

    def test_a_days_services_are_contiguous(self):
        # Where all of a day's readings come from one printed day, each service's readings
        # are together and in the book's order. A day that reads two printed days (a fixed
        # feast on a movable one) lists each day's readings in turn, so is exempt.
        register = services.Register()
        broken = []
        for (readings, ids), entries in _paired().items():
            paired, _ = register.pair_day(readings, ids)
            if len({r.day for r in paired if r}) > 1:
                continue
            seq = [v["service"] for _, _, v in entries if v]
            runs = [s for i, s in enumerate(seq) if i == 0 or seq[i - 1] != s]
            if len(runs) != len(set(runs)):
                broken.append((ids, runs))
        self.assertEqual(broken, [])

    def test_a_reading_read_again_is_listed_again(self):
        # Annunciation's Liturgy reads the morning's readings (p487.006): listed again.
        entries = [e for (readings, ids), es in _paired().items()
                   if "annunciation_to_the_virgin" in ids for e in es]
        again = [(c, v["service"]) for i, c, v in entries if i is None]
        self.assertIn(("Luke 1.26-38", "midday"), again)

    def test_some_days(self):
        def day(*ids):
            for (readings, key_ids), entries in _paired().items():
                if key_ids == ids:
                    return {(c, i is None): v for i, c, v in entries}
            raise KeyError(ids)
        palm = day("palm_sunday")
        self.assertEqual(palm[("Mark 10.46-11.11", False)],
                         {"service": "morning", "part": "blessing_of_the_fields",
                          "hour": None, "basis": "rubric"})
        self.assertEqual(palm[("John 11.1-46", False)]["part"], "requiem")
        self.assertEqual(palm[("Luke 19.29-48", False)],
                         {"service": "evening", "part": None, "hour": 9, "basis": "rubric"})
        self.assertIsNone(palm[("John 12.44-50", False)])
        thursday = day("great_thursday", "last_supper")
        self.assertEqual(thursday[("Luke 7.36-50", False)]["service"],
                         "absolution_of_penitents")
        self.assertEqual(thursday[("John 13.1-11", False)]["service"], "washing_of_feet")
        jan5 = day("eve_of_the_nativity")
        self.assertEqual(jan5[("Daniel 3.1-23, Azariah. 1-68", False)]["service"],
                         "lamplighting")
        self.assertEqual(jan5[("Luke 2.8-14", False)]["service"], "prefeast")
        # Easter's evening requiem (p484.065).
        easter = day("resurrection_of_our_lord")
        self.assertEqual(easter[("John 5.24-30", False)],
                         {"service": "evening", "part": "requiem", "hour": 10,
                          "basis": "rubric"})

    def test_a_lone_reading_from_another_observances_day_has_no_service(self):
        # Etchmiadzin serves Matthew 14.27-36, which only a Monday after Pentecost prints
        # (p512.086): it gets no service from that Monday.
        for (readings, ids), entries in _paired().items():
            if "feast_of_holy_etchmiadzin" in ids:
                got = {c: v for i, c, v in entries if i is not None}
                self.assertIsNone(got["Matthew 14.27-36"])
                self.assertEqual(got["John 10.22-30"]["service"], "morning")

    def test_another_days_liturgy_keeps_its_service(self):
        # On Nov 21 the Advent weekday's Epistle and Gospel are read too, though
        # ObservanceIds name the weekday only by its position label: two readings from
        # that printed day are its Liturgy, not a stray citation.
        for (readings, ids), entries in _paired().items():
            if ids == ("fifth_day_of_advent", "presentation_of_the_holy_mother"):
                got = {c: v for i, c, v in entries if i is not None}
                self.assertEqual(got["Colossians 4.5-18"]["service"], "midday")
                self.assertEqual(got["Luke 12.1-12"]["service"], "midday")

    def test_declined_must_state_what_the_pairing_declines(self):
        saved = dict(services.DECLINED)
        try:
            del services.DECLINED[("feast_of_holy_etchmiadzin", "Matthew 14.27-36")]
            with self.assertRaisesRegex(ValueError, "Matthew 14.27-36"):
                services.paired_days(_days())
            services.DECLINED.update(saved)
            services.DECLINED[("palm_sunday", "Luke 2.1-7")] = "declines nothing"
            with self.assertRaisesRegex(ValueError, "declining nothing"):
                services.paired_days(_days())
        finally:
            services.DECLINED.clear()
            services.DECLINED.update(saved)


class TestTheEngineServesThem(unittest.TestCase):
    """``ReadingsRefs`` carries each reading's ``kind``, ``service``, ``part`` and
    ``hour``, and lists again the readings the book reads again."""

    def refs(self, day, language="en"):
        return engine.compute_armenian_lectionary(day, language=language)["ReadingsRefs"]

    def test_easter(self):
        refs = self.refs(datetime.date(2026, 4, 5))
        first = refs[0]
        self.assertEqual((first["citation"], first["kind"], first["service"], first["part"],
                          first["hour"]),
                         ("John 20.1-18", "gospel", {"id": "morning", "name": "Morning Office"},
                          None, None))
        last = refs[-1]
        self.assertEqual((last["citation"], last["service"]["id"], last["part"]["id"],
                          last["hour"]), ("John 20.19-25", "evening", "dismissal", 10))
        # Mark 16.2-8, Acts 1.1-8 and John 20.1-18 are printed twice and listed twice.
        result = engine.compute_armenian_lectionary(datetime.date(2026, 4, 5))
        self.assertEqual(len(refs), len(result["ReadingsList"]) + 3)

    def test_names_are_in_the_language(self):
        hy = self.refs(datetime.date(2026, 4, 5), "hy")
        self.assertEqual(hy[0]["service"], {"id": "morning", "name": "Առաւօտեան ժամ"})
        self.assertEqual(hy[0]["book"], "John")

    def test_a_reading_with_no_service(self):
        palm = {r["citation"]: r for r in self.refs(datetime.date(2026, 3, 29))}
        self.assertEqual((palm["John 12.44-50"]["service"], palm["John 12.44-50"]["part"],
                          palm["John 12.44-50"]["hour"]), (None, None, None))

    def test_without_the_data_no_reading_has_a_service(self):
        saved = engine._READING_SERVICES
        engine._READING_SERVICES = ReadingServices()
        try:
            day = datetime.date(2026, 4, 5)
            refs = self.refs(day)
            self.assertEqual({r["service"] for r in refs}, {None})
            self.assertEqual([r["citation"] for r in refs],
                             engine.compute_armenian_lectionary(day)["ReadingsList"])
        finally:
            engine._READING_SERVICES = saved


if __name__ == "__main__":
    unittest.main()
