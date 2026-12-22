"""Which service each reading is read in, from the printed Տօնացոյց's rubrics (#80).

``docs/sources/reading-services.tsv`` is the register: one row per printed reading with its
service, part and hour, and the rubric line that says so. ``docs/sources/service-catalog.tsv``
names the ids. ``armenian_lectionary/data/reading_services.json`` and
``service_catalog.json`` are their projections (``python -m dev.print_pass.services``), and
``armenian_lectionary.reading_services`` reads them for the engine's ``Services``.

``TestTheRegister`` needs nothing. ``TestTheRegisterIsTheDraft`` needs grabar-ocr's
``book.bookwide.txt`` and skips without it. ``TestEveryServedReading`` sweeps the engine over
1924-2532 once (about 60 s of CPU, spread over the machine's cores), and
``TestTheServicesShape`` reuses that sweep. ``TestTheEngineServesThem`` checks ``Services``
on single days.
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
            got = [(None if e.again else e.index, e.citation, e.assignment and
                    {"service": e.assignment.service, "part": e.assignment.part,
                     "hour": e.assignment.hour, "basis": e.assignment.basis})
                   for e in data.entries(readings, ids)]
            want = [(i, c, v and {k: v[k] for k in ("service", "part", "hour", "basis")})
                    for i, c, v in want]
            if got != want:
                wrong.append(ids)
        self.assertEqual(wrong, [])

    def test_a_reading_listed_again_has_one_place_to_point_at(self):
        # An entry listed again points at the first place its citation has in the day's
        # list (ReadingServices.entries). No day lists such a citation twice, so the
        # choice never matters; a day that did would need a rule for which copy it is.
        data = ReadingServices.load()
        twice = [(ids, e.citation) for (readings, ids) in _days()
                 for e in data.entries(readings, ids)
                 if e.again and readings.count(e.citation) > 1]
        self.assertEqual(twice, [])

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


# The 17 service and part ids. Ids are append-only: adding one is allowed, removing or
# renaming one is a breaking change for every consumer that maps them.
FROZEN_IDS = {
    "services": {"night", "morning", "midday", "evening", "lamplighting", "prefeast",
                 "absolution_of_penitents", "washing_of_feet", "crucifixion", "burial",
                 "elevation_of_the_cross", "blessing_of_water", "blessing_of_grapes"},
    "parts": {"procession", "blessing_of_the_fields", "requiem", "dismissal"},
}
BASES = {"rubric", "items", "default", "reread"}
COMPOSITE = "Daniel 3.1-23, Azariah. 1-68"

# Kinds of day in 1924-2532 (by ObservanceIds) where one service's readings come back
# after another service's: the Annunciation on a movable day. Each merges into its
# service's first group.
MERGED = {
    ("great_saturday", "eve_of_the_resurrection", "annunciation_to_the_virgin"),
    ("octave_of_easter_new", "annunciation_to_the_virgin"),
    ("twelfth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("seventh_day_of_easter", "annunciation_to_the_virgin", "beheading_of_st_john"),
    ("eleventh_day_of_eastertide", "annunciation_to_the_virgin"),
    ("great_friday", "passion_crucifixion_burial", "annunciation_to_the_virgin"),
    ("third_sunday_of_eastertide", "annunciation_to_the_virgin"),
    ("fourteenth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("great_thursday", "last_supper", "annunciation_to_the_virgin"),
    ("tenth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("sixth_day_of_easter", "annunciation_to_the_virgin"),
    ("palm_sunday", "annunciation_to_the_virgin"),
    ("thirteenth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("ninth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("resurrection_of_our_lord", "annunciation_to_the_virgin"),
    ("sixteenth_day_of_eastertide", "annunciation_to_the_virgin"),
    ("seventeenth_day_of_eastertide", "annunciation_to_the_virgin"),
}
# Merged services whose entries state an hour in one place and none in another: Great
# Thursday's Midday at the sixth hour (p475.086) and the Annunciation's, which states none.
MIXED_HOURS = {(("great_thursday", "last_supper", "annunciation_to_the_virgin"), "midday")}

# The 11 dates of 2001-2027 that merge.
MERGED_DATES = {datetime.date(y, 4, 7) for y in (
    2002, 2005, 2007, 2008, 2012, 2013, 2016, 2018, 2023, 2024, 2027)}

# Kinds of day whose Services meet a reading (its first place in Services) before a reading
# ReadingsList lists earlier. A reading the source serves once and the book prints in an
# earlier service as well is placed at the earlier service (Easter week, the Ascension's
# Andastan, the Assumption's 4th and 7th days); the Annunciation's merges; and Great
# Friday's services led before the Annunciation's.
OUT_OF_LIST_ORDER = {
    ("second_day_of_easter", "remembrance_of_the_dead"),
    ("second_day_of_easter", "annunciation_to_the_virgin", "remembrance_of_the_dead"),
    ("second_day_of_easter", "remembrance_of_the_dead",
     "remembrance_of_the_armenian_genocide"),
    ("third_day_of_easter",), ("third_day_of_easter", "annunciation_to_the_virgin"),
    ("third_day_of_easter", "remembrance_of_the_armenian_genocide"),
    ("fourth_day_of_easter",), ("fourth_day_of_easter", "annunciation_to_the_virgin"),
    ("fourth_day_of_easter", "remembrance_of_the_armenian_genocide"),
    ("fifth_day_of_easter",), ("fifth_day_of_easter", "annunciation_to_the_virgin"),
    ("fifth_day_of_easter", "remembrance_of_the_armenian_genocide"),
    ("fortieth_day_of_eastertide", "ascension_of_our_lord"),
    ("fourth_day_of_assumption",), ("seventh_day_of_assumption",),
    ("great_thursday", "last_supper", "annunciation_to_the_virgin"),
    ("great_friday", "passion_crucifixion_burial", "annunciation_to_the_virgin"),
}

# Kinds of day where a service's items leave a part and come back to it (F7 of the schema
# review): Palm Sunday's evening (unparted readings, the procession, the Andastan, then
# unparted again) and the Transfiguration's evening; the Annunciation's merges add two.
RECURRING_PARTS = {
    (("palm_sunday",), "evening", None),
    (("palm_sunday", "annunciation_to_the_virgin"), "evening", None),
    (("transfiguration_of_our_lord",), "evening", None),
    (("third_sunday_of_eastertide", "annunciation_to_the_virgin"), "morning", None),
}

# Register repeats in 1924-2532: Services items beyond one per reading, summed over days
# (2,052 in 2001-2027).
REPEATS = 46284
# Days in 1924-2532 with an item whose basis is our reading of the book, not a rubric:
# ratchets, which may only go down (457 and 117 days in 2001-2027).
ITEMS_DAYS_CAP = 10336
DEFAULT_DAYS_CAP = 2612


@functools.lru_cache(maxsize=None)
def _served_services():
    """``{(readings, ids): Services}`` for each kind of day in 1924-2532, in English."""
    return {key: engine._services(list(key[0]), list(key[1]), "en") for key in _days()}


def _items(services_):
    return [i for g in services_ for i in g["items"]]


class TestTheServicesShape(unittest.TestCase):
    """``Services`` over every kind of day in 1924-2532."""

    def test_readings_refs_is_one_entry_per_reading(self):
        # The Daniel/Azariah composite is the one exception: two entries, one citation.
        for (readings, ids) in _days():
            refs = engine._readings_refs(list(readings))
            want = [c for c in readings for _ in range(2 if c == COMPOSITE else 1)]
            self.assertEqual([ref["citation"] for ref in refs], want, ids)
            for ref in refs:
                self.assertEqual(set(ref), {"book", "start_chapter", "start_verse",
                                            "end_chapter", "end_verse", "citation", "kind"},
                                 ids)

    def test_every_reading_is_covered_and_every_index_is_in_range(self):
        for (readings, ids), sv in _served_services().items():
            indexes = [i["index"] for i in _items(sv)]
            self.assertTrue(all(0 <= i < len(readings) for i in indexes), ids)
            self.assertEqual(set(indexes), set(range(len(readings))), ids)
            for i in _items(sv):
                self.assertEqual(set(i), {"type", "index", "part", "basis"}, ids)
                self.assertEqual(i["type"], "reading", ids)

    def test_the_null_group_holds_the_declined_readings(self):
        held, days = set(), 0
        for (readings, ids), sv in _served_services().items():
            for g in sv[:-1]:
                self.assertIsNotNone(g["service"], ids)
            if sv and sv[-1]["service"] is None:
                g = sv[-1]
                self.assertIsNone(g["hour"], ids)
                for i in g["items"]:
                    self.assertEqual((i["part"], i["basis"]), (None, None), ids)
                    held |= {(sid, readings[i["index"]]) for sid in ids}
                days += _days()[(readings, ids)][0]
        self.assertEqual(held & set(services.DECLINED), set(services.DECLINED))
        self.assertEqual({c for _, c in held}, {c for _, c in services.DECLINED})
        self.assertLessEqual(days, NULL_DAYS_CAP)

    def test_repeats_are_the_registers(self):
        data = ReadingServices.load()
        total = 0
        for (readings, ids), sv in _served_services().items():
            again = sum(e.again for e in data.entries(readings, ids))
            self.assertEqual(len(_items(sv)) - len(readings), again, ids)
            total += again * _days()[(readings, ids)][0]
        self.assertEqual(total, REPEATS)

    def test_one_group_per_service_and_one_hour_per_service(self):
        data = ReadingServices.load()
        merged, mixed = set(), set()
        for (readings, ids), sv in _served_services().items():
            sids = [g["service"] and g["service"]["id"] for g in sv]
            self.assertEqual(len(sids), len(set(sids)), ids)
            # A service's hour is the same wherever the day states one; a merge may join
            # a stated hour to none (MIXED_HOURS), and the group takes the stated one.
            hours = {}
            for e in data.entries(readings, ids):
                if e.assignment:
                    hours.setdefault(e.assignment.service, set()).add(e.assignment.hour)
            for g in sv:
                if g["service"]:
                    sid = g["service"]["id"]
                    stated = hours[sid] - {None}
                    self.assertLessEqual(len(stated), 1, (ids, sid))
                    self.assertEqual(g["hour"], min(stated) if stated else None, ids)
                    if len(hours[sid]) > 1:
                        mixed.add((ids, sid))
            seq = [e.assignment.service for e in data.entries(readings, ids) if e.assignment]
            runs = [s for k, s in enumerate(seq) if k == 0 or seq[k - 1] != s]
            if len(runs) != len(set(runs)):
                merged.add(ids)
        self.assertEqual(merged, MERGED)
        self.assertEqual(mixed, MIXED_HOURS)

    def test_order(self):
        out_of_order, recurring = set(), set()
        for (readings, ids), sv in _served_services().items():
            first = list(dict.fromkeys(i["index"] for i in _items(sv)))
            if first != sorted(first):
                out_of_order.add(ids)
            for g in sv:
                parts = [i["part"] and i["part"]["id"] for i in g["items"]]
                runs = [p for k, p in enumerate(parts) if k == 0 or parts[k - 1] != p]
                for p in set(runs):
                    if runs.count(p) > 1:
                        recurring.add((ids, g["service"] and g["service"]["id"], p))
        self.assertEqual(out_of_order, OUT_OF_LIST_ORDER)
        self.assertEqual(recurring, RECURRING_PARTS)

    def test_basis(self):
        items_days = default_days = 0
        for (readings, ids), sv in _served_services().items():
            bases = {i["basis"] for g in sv if g["service"] for i in g["items"]}
            self.assertLessEqual(bases, BASES, ids)
            n = _days()[(readings, ids)][0]
            items_days += n * ("items" in bases)
            default_days += n * ("default" in bases)
        self.assertLessEqual(items_days, ITEMS_DAYS_CAP)
        self.assertLessEqual(default_days, DEFAULT_DAYS_CAP)

    def test_every_served_id_is_in_the_catalog(self):
        catalog = load_catalog()
        for kind in FROZEN_IDS:
            self.assertLessEqual(FROZEN_IDS[kind], set(catalog[kind]), kind)
        for (readings, ids), sv in _served_services().items():
            for g in sv:
                if g["service"]:
                    self.assertIn(g["service"]["id"], catalog["services"], ids)
                for i in g["items"]:
                    if i["part"]:
                        self.assertIn(i["part"]["id"], catalog["parts"], ids)


class TestTheEngineServesThem(unittest.TestCase):
    """``Services`` on single days, through ``compute_armenian_lectionary``."""

    @staticmethod
    def result(day, language="en"):
        return engine.compute_armenian_lectionary(day, language=language)

    @staticmethod
    def shape(services_):
        """``[(service id, hour, [(index, part id, basis)])]``."""
        return [(g["service"] and g["service"]["id"], g["hour"],
                 [(i["index"], i["part"] and i["part"]["id"], i["basis"])
                  for i in g["items"]]) for g in services_]

    def test_a_simple_day(self):
        r = self.result(datetime.date(2026, 6, 1))
        self.assertEqual(r["Services"], [
            {"service": {"id": "midday", "name": "Midday Office"}, "hour": None,
             "items": [{"type": "reading", "index": k, "part": None, "basis": "rubric"}
                       for k in range(4)]}])

    def test_easter(self):
        r = self.result(datetime.date(2026, 4, 5))
        self.assertEqual(len(r["ReadingsRefs"]), len(r["ReadingsList"]))
        self.assertEqual(r["ReadingsRefs"][0]["kind"], "gospel")
        P, B, R, D = "procession", "blessing_of_the_fields", "requiem", "dismissal"
        self.assertEqual(self.shape(r["Services"]), [
            ("morning", None, [(0, None, "items")] + [(k, P, "items") for k in range(1, 7)]
             + [(7, B, "items"), (8, R, "items")]),
            ("midday", None, [(9, None, "rubric"), (2, None, "rubric")]),
            ("evening", 10, [(1, None, "rubric"), (10, None, "rubric"), (0, P, "rubric"),
                             (11, R, "rubric"), (12, B, "rubric"), (13, D, "rubric")]),
        ])

    def test_great_friday(self):
        # The source serves Jeremiah 11.18-12.8 and Isaiah 52.13-53.12 twice: two readings
        # each, one in the Crucifixion service and one in the Burial.
        r = self.result(datetime.date(2026, 4, 3))
        shape = self.shape(r["Services"])
        self.assertEqual([(s, h) for s, h, _ in shape],
                         [("night", None), ("morning", None), ("crucifixion", 6),
                          ("burial", 10)])
        self.assertEqual(sum(len(items) for _, _, items in shape), len(r["ReadingsList"]))
        crucifixion = [r["ReadingsList"][k] for k, _, _ in shape[2][2]]
        burial = [r["ReadingsList"][k] for k, _, _ in shape[3][2]]
        for c in ("Jeremiah 11.18-12.8", "Isaiah 52.13-53.12"):
            self.assertIn(c, crucifixion)
            self.assertIn(c, burial)

    def test_the_annunciation_on_great_friday_comes_after_its_services(self):
        # Maintainer's ruling (2026-12-21): Great Friday's services lead. The proper
        # (ReadingsList 0-6) is read at the merged morning, after Great Friday's own
        # morning Gospel, and again at Midday, which closes the day.
        r = self.result(datetime.date(2023, 4, 7))
        shape = self.shape(r["Services"])
        self.assertEqual([s for s, _, _ in shape],
                         ["night", "morning", "crucifixion", "burial", "midday"])
        self.assertEqual([k for k, _, _ in shape[1][2]], [13, 0, 1, 2, 3, 4, 5, 6])
        self.assertEqual(shape[4][2], [(k, None, "reread") for k in range(7)])

    def test_merge_days(self):
        # A service the day comes back to merges into its first group, and only on these
        # 11 days in 2001-2027, every one of them April 7.
        for year in range(2001, 2028):
            day = datetime.date(year, 4, 7)
            data = ReadingServices.load()
            r = self.result(day)
            seq = [e.assignment.service
                   for e in data.entries(r["ReadingsList"], r["ObservanceIds"])
                   if e.assignment]
            runs = [s for k, s in enumerate(seq) if k == 0 or seq[k - 1] != s]
            self.assertEqual(len(runs) != len(set(runs)), day in MERGED_DATES, day)
        r = self.result(datetime.date(2002, 4, 7))
        self.assertEqual([s for s, _, _ in self.shape(r["Services"])],
                         ["morning", "midday", "evening"])

    def test_a_reading_read_twice_in_one_service(self):
        # Palm Sunday's evening reads John 12.12-23 at the door and again after the
        # Andastan (p472.029, p473.072): its index appears twice in one group.
        r = self.result(datetime.date(2026, 3, 29))
        evening = next(g for g in r["Services"] if g["service"]
                       and g["service"]["id"] == "evening")
        indexes = [i["index"] for i in evening["items"]]
        twice = [k for k in set(indexes) if indexes.count(k) > 1]
        self.assertEqual([r["ReadingsList"][k] for k in twice], ["John 12.12-23"])

    def test_readings_with_no_service(self):
        for day, citation in ((datetime.date(2026, 3, 29), "John 12.44-50"),
                              (datetime.date(2026, 6, 7), "Matthew 14.27-36")):
            r = self.result(day)
            last = r["Services"][-1]
            self.assertEqual((last["service"], last["hour"]), (None, None), day)
            self.assertEqual([(r["ReadingsList"][i["index"]], i["part"], i["basis"])
                              for i in last["items"]], [(citation, None, None)], day)

    def test_names_are_in_the_language_and_nothing_else_is(self):
        def unnamed(services_):
            return [{**g, "service": g["service"] and g["service"]["id"],
                     "items": [{**i, "part": i["part"] and i["part"]["id"]}
                               for i in g["items"]]} for g in services_]
        day = datetime.date(2026, 4, 5)
        en, hy = self.result(day), self.result(day, "hy")
        self.assertEqual(hy["Services"][0]["service"], {"id": "morning", "name": "Առաւօտեան ժամ"})
        self.assertEqual(unnamed(en["Services"]), unnamed(hy["Services"]))
        self.assertNotEqual(en["Services"], hy["Services"])
        self.assertEqual(en["ReadingsRefs"], hy["ReadingsRefs"])

    def test_without_the_data_every_reading_is_in_one_null_group(self):
        saved = engine._READING_SERVICES
        engine._READING_SERVICES = ReadingServices()
        try:
            r = self.result(datetime.date(2026, 4, 5))
            self.assertEqual(r["Services"], [
                {"service": None, "hour": None,
                 "items": [{"type": "reading", "index": k, "part": None, "basis": None}
                           for k in range(len(r["ReadingsList"]))]}])
        finally:
            engine._READING_SERVICES = saved

    def test_a_day_with_no_readings_has_no_services(self):
        for year in range(2026, 2028):
            day = datetime.date(year, 1, 1)
            while day.year == year:
                r = self.result(day)
                if not r["ReadingsList"]:
                    self.assertEqual(r["Services"], [], day)
                    return
                day += datetime.timedelta(days=1)
        self.fail("no day without readings in 2026-2027")


if __name__ == "__main__":
    unittest.main()
