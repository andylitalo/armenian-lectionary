"""The ``see`` parameter (3.1.0, #171): ``see=etchmiadzin`` serves the Etchmiadzin
Օրացոյց's Liturgy readings and fast marks in a held year, and in a year projected from the
held edition of its year type; with no ``see`` nothing changes.

The register (``docs/sources/oratsoyts-serve.tsv``) and its projection
(``armenian_lectionary/data/see_overrides.json``) are committed, so these need no cache.
The publishers' text is not: the parser and detector tests use synthetic calendars.
"""
import dataclasses
import datetime
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "dev"))

from armenian_lectionary import SUPPORTED_SEES, compute_armenian_lectionary  # noqa: E402
from armenian_lectionary import engine, sees  # noqa: E402
import oratsoyts_serve as serve  # noqa: E402
import verify_oratsoyts as v  # noqa: E402

D = datetime.date
SEE = "etchmiadzin"
HELD = (2013, 2014, 2015, 2016, 2019, 2020, 2022, 2023, 2024, 2025, 2026, 2027)


def c(d, see=None, language="en"):
    return compute_armenian_lectionary(d, language=language, see=see)


def calendar_entry(result):
    entry = result["Basis"][-1]
    assert entry["kind"] == "calendar", entry
    return entry


def readings_at(result, group_id):
    return [it for g in result["Services"] if g["id"] == group_id
            for it in g["items"] if it["type"] == "reading"]


def psalms(result):
    return sorted(it["index"] for g in result["Services"] for it in g["items"]
                  if it["type"] == "psalm")


def days(year):
    d = D(year, 1, 1)
    while d.year == year:
        yield d
        d += datetime.timedelta(days=1)


class TestNoSee(unittest.TestCase):
    """With no ``see`` the response is the default's, byte for byte (the full sweep,
    1924-2532 en and 2001-2027 hy, was run against main for the PR; ``test_basis``'s
    digests hold it)."""

    def test_no_see_is_see_none_and_carries_no_see_key(self):
        for d in (D(2027, 1, 1), D(2015, 8, 30), D(2027, 3, 20), D(2100, 1, 1)):
            with self.subTest(d=d):
                plain = c(d)
                self.assertEqual(plain, c(d, see=None))
                self.assertNotIn("See", plain)
                self.assertNotIn("calendar", [b["kind"] for b in plain["Basis"]])
                self.assertNotIn("calendar", [it["basis"] for g in plain["Services"]
                                              for it in g["items"]])

    def test_a_see_changes_nothing_but_its_own_keys_where_it_is_silent(self):
        d = D(2038, 1, 1)                  # a year type no held edition has
        plain, under = c(d), c(d, see=SEE)
        self.assertEqual(under["See"], SEE)
        self.assertEqual(under["Basis"][:-1], plain["Basis"])
        self.assertEqual(calendar_entry(under), {
            "kind": "calendar", "see": SEE, "edition": None, "page": None,
            "status": "not-held", "changes": [], "classes": []})
        strip = {k: val for k, val in under.items() if k not in ("See", "Basis")}
        self.assertEqual(strip, {k: val for k, val in plain.items() if k != "Basis"})


class TestValues(unittest.TestCase):
    def test_only_etchmiadzin_is_served(self):
        self.assertEqual(SUPPORTED_SEES, ("etchmiadzin",))
        for bad in ("antelias", "cilicia", "constantinople", "jerusalem", "rome", ""):
            with self.subTest(see=bad), self.assertRaises(ValueError):
                c(D(2027, 1, 1), see=bad)

    def test_cilicia_is_antelias(self):
        with self.assertRaisesRegex(ValueError, "not served yet"):
            sees.canonical_see("cilicia")


class TestHeldDay(unittest.TestCase):
    def test_the_design_example_2027_01_01(self):
        r = c(D(2027, 1, 1), see=SEE)
        self.assertEqual(r["ReadingsList"], ["Hebrews 12.5-17", "Luke 20.41-21.4"])
        midday = next(g for g in r["Services"] if g["id"] == "midday")
        self.assertEqual(midday["items"], [
            {"type": "psalm", "index": 0, "part": None, "basis": "inferred",
             "status": "inferred", "rules": ["IR-9"],
             "lines": ["p543.082-083", "p549.037", "p549.059"]},
            {"type": "reading", "index": 0, "part": None, "basis": "calendar",
             "status": "calendar", "rules": [], "lines": ["E2027:p22"]},
            {"type": "reading", "index": 1, "part": None, "basis": "calendar",
             "status": "calendar", "rules": [], "lines": ["E2027:p22"]}])
        self.assertEqual(r["Source"], "oratsoyts")
        self.assertNotIn("Confidence", r)
        self.assertIn("Etchmiadzin Օրացոյց for 2027 (PDF page 22)", r["Note"])
        kinds = [b.get("case") or b["kind"] for b in r["Basis"]]
        self.assertIn("IR-9.nativity-fast-psalm", kinds)   # its psalm stays
        self.assertNotIn("IR-14.liturgy-at-midday", kinds)  # its readings went
        self.assertEqual(calendar_entry(r), {
            "kind": "calendar", "see": SEE, "edition": "etchmiadzin-2027", "page": 22,
            "status": "overrides", "changes": ["readings"], "classes": ["practice"],
            "omitted": ["Hebrews 13.10-16", "Luke 21.34-38"]})
        keys = list(r)
        self.assertEqual(keys[keys.index("Language") + 1], "See")
        self.assertEqual(keys[keys.index("Source") + 1], "Note")

    def test_a_calendar_misprint_is_served_as_meant_with_its_correction(self):
        r = c(D(2015, 8, 30), see=SEE)
        self.assertEqual(r["ReadingsList"], c(D(2015, 8, 30))["ReadingsList"])
        isaiah = next(x for x in r["ReadingsRefs"] if x["printed"] == "Isaiah 9.8-19")
        self.assertEqual(isaiah["correction"], {
            "how": "calendar-misprint", "status": "printed", "as_printed": "Isaiah 19.8-19",
            "lines": ["E2015:p135"],
            "ref": "docs/verification/oratsoyts-errata.md#etchmiadzin-2015"})
        entry = calendar_entry(r)
        self.assertEqual((entry["status"], entry["changes"], entry["classes"]),
                         ("agrees", [], ["oratsoyts-misprint"]))

    def test_a_rubric_beside_the_citations_drops_nothing(self):
        d = D(2022, 4, 14)                 # Great Thursday, «Խրատ» beside the list
        plain, r = c(d), c(d, see=SEE)
        cites = lambda res: [res["ReadingsRefs"][it["index"]]["printed"]
                             for it in readings_at(res, "midday")]
        for cite in cites(plain):
            self.assertIn(cite, cites(r))
        self.assertNotIn("omitted", calendar_entry(r))

    def test_a_reading_no_longer_read_leaves_the_list(self):
        d = D(2013, 9, 8)                  # Nativity of the Theotokos: the feast's alone
        r = c(d, see=SEE)
        self.assertEqual(calendar_entry(r)["omitted"],
                         ["Isaiah 13.1-11", "2 Corinthians 7.4-16", "Mark 7.31-37"])
        self.assertNotIn("Mark 7.31-37", r["ReadingsList"])
        self.assertEqual(len(r["ReadingsRefs"]), len(r["ReadingsList"]))

    def test_the_evening_readings_are_not_a_liturgy(self):
        # Great Monday and Tuesday 2013 and 2014: the inline list runs on after
        # «Յերեկոյին» with the evening's readings; the default has no Midday.
        for d in (D(2013, 3, 25), D(2013, 3, 26), D(2014, 4, 14), D(2014, 4, 15)):
            with self.subTest(d=d):
                plain, r = c(d), c(d, see=SEE)
                self.assertEqual(readings_at(r, "midday"), [])
                self.assertEqual((r["ReadingsList"], r["Services"]),
                                 (plain["ReadingsList"], plain["Services"]))
                self.assertEqual(calendar_entry(r)["changes"], [])

    def test_no_midday_is_made_of_the_lamplighting_liturgy(self):
        # January 5 and Holy Saturday: the list is the lamplighting Liturgy's own readings.
        for d in (D(2013, 1, 5), D(2027, 1, 5), D(2013, 3, 30), D(2027, 3, 27)):
            with self.subTest(d=d):
                plain, r = c(d), c(d, see=SEE)
                self.assertNotIn("midday", [g["id"] for g in r["Services"]])
                self.assertEqual(r["Services"], plain["Services"])
                self.assertEqual(calendar_entry(r)["changes"], [])

    def test_a_rites_readings_are_not_the_liturgys(self):
        # Great Friday (the Crucifixion's and the Burial's groups), and Great Thursday,
        # whose 2015 inline list prints the washing of feet's readings after the Liturgy.
        for d in (D(2026, 4, 3), D(2019, 4, 19), D(2023, 4, 7), D(2015, 4, 2),
                  D(2026, 4, 2)):
            with self.subTest(d=d):
                plain, r = c(d), c(d, see=SEE)
                self.assertEqual(r["ReadingsList"], plain["ReadingsList"])
                self.assertNotIn("readings", calendar_entry(r)["changes"])
                washing = {plain["ReadingsRefs"][it["index"]]["printed"]
                           for it in readings_at(plain, "washing_of_feet")}
                midday = {r["ReadingsRefs"][it["index"]]["printed"]
                          for it in readings_at(r, "midday")}
                self.assertEqual(midday & washing, set())
        self.assertNotIn("1 Kings 7.40-51", c(D(2015, 4, 2), see=SEE)["ReadingsList"])

    def test_a_whole_days_list_governs_only_its_midday(self):
        # Option B (2026-12-30): Eastertide lists the morning Gospel, the Liturgy's readings
        # and the evening's; Great Thursday morning, (absolution,) Liturgy; the Second
        # Sunday of Lent the morning Gospel and the Liturgy. The other offices stay the
        # print's: no repeat at Midday, no move.
        for d in (D(2013, 4, 13), D(2024, 4, 27), D(2015, 4, 2), D(2019, 4, 18),
                  D(2019, 3, 10)):
            with self.subTest(d=d):
                plain, r = c(d), c(d, see=SEE)
                self.assertEqual((r["ReadingsList"], r["Services"]),
                                 (plain["ReadingsList"], plain["Services"]))
                self.assertEqual(calendar_entry(r)["changes"], [])
        # Lazarus Saturday 2013 to 2015: the list's Wisdom 10.9-20 is the morning's FIRST
        # reading, not its last, so the list is the Liturgy's own (OT, Epistle, Gospel):
        # Wisdom is read again at Midday, in place of Proverbs 14.27-35.
        for d in (D(2013, 3, 23), D(2014, 4, 12), D(2015, 3, 28)):
            with self.subTest(d=d):
                r = c(d, see=SEE)
                cites = [r["ReadingsRefs"][it["index"]]["printed"]
                         for it in readings_at(r, "midday")]
                self.assertEqual(cites, ["Wisdom 10.9-20", "1 Thessalonians 4.12-17",
                                         "John 11.55-12.11"])
                self.assertEqual(calendar_entry(r)["omitted"], ["Proverbs 14.27-35"])
                self.assertNotIn("unserved", calendar_entry(r))

    def test_a_list_of_one_offices_readings_is_the_liturgys(self):
        # September 8: the feast's readings alone, which the default reads at the morning
        # office; no Midday part, so not a whole day (decision 4: the see is followed).
        r = c(D(2027, 9, 8), see=SEE)
        cites = [r["ReadingsRefs"][it["index"]]["printed"] for it in readings_at(r, "midday")]
        self.assertEqual(cites, ["Proverbs 31.29-31", "Isaiah 61.9", "Galatians 3.24-29",
                                 "Matthew 1.1-17"])

    def test_the_whole_day_test(self):
        item = lambda serve, default=None: sees.Item(serve, serve, default or serve, "")
        services = [{"id": i, "items": [{"type": "reading", "index": k} for k in ks]}
                    for i, ks in (("morning", [0, 1]), ("midday", [2, 3, 4]),
                                  ("evening", [5, 6]))]
        printed = ["W", "M", "A", "B", "C", "E1", "E2"]
        whole = lambda names: engine._see_whole_day(tuple(item(*n) for n in names),
                                                    services, printed)
        self.assertEqual(whole([("M",), ("A",), ("B",), ("C",), ("E1",), ("E2",)]), (1, 4))
        self.assertEqual(whole([("M",), ("A",), ("B",)]), (1, 3))
        # A see span for an evening reading belongs to the evening: left to the print.
        self.assertEqual(whole([("A",), ("C",), ("X", "E2")]), (0, 2))
        # A new reading belongs to the Midday part.
        self.assertEqual(whole([("M",), ("A",), ("N", "")]), (1, 3))
        # Not a whole day: the Midday's alone, one office's alone, out of the day's
        # order, or a later office's reading among the Liturgy's (it moves).
        self.assertIsNone(whole([("A",), ("B",), ("C",)]))
        self.assertIsNone(whole([("M",)]))
        self.assertIsNone(whole([("E1",), ("A",)]))
        self.assertIsNone(whole([("A",), ("E1",), ("B",)]))
        # The earlier offices' run must end with its office's last reading (Lazarus
        # Saturday's Wisdom is the morning's first): else the list is the Liturgy's own.
        self.assertIsNone(whole([("W",), ("A",), ("B",)]))
        self.assertEqual(whole([("W",), ("M",), ("A",)]), (2, 3))
        # The later offices' run may start anywhere in its office (the Fortieth day).
        self.assertEqual(whole([("M",), ("A",), ("E2",)]), (1, 2))

    def test_a_see_span_for_another_office_is_unserved(self):
        read = engine._SEES.read(SEE, D(2013, 4, 13), engine._year_type(2013))
        day = read.day
        mark = sees.Item("Mark 2.23-3.6", "Mark 2.23-3.6", "Mark 2.23-3.5", "practice")
        items = tuple(mark if i.serve == "Mark 2.23-3.5" else i for i in day.items)
        fake = dataclasses.replace(read, day=sees.Day(items=items))
        plain = c(D(2013, 4, 13))
        r = engine._serve_see(plain, fake, [x["printed"] for x in plain["ReadingsRefs"]],
                              [None] * len(plain["ReadingsRefs"]), "en")[2]
        self.assertEqual((r.changes, r.unserved), ([], ["Mark 2.23-3.6"]))
        self.assertEqual(engine._see_entry(r)["unserved"], ["Mark 2.23-3.6"])

    def test_a_reading_in_place_of_the_defaults_takes_its_place(self):
        for d, order in ((D(2027, 6, 6), ["Isaiah 1.2-15", "Romans 6.12-23", "Matthew 12.1-8"]),
                         (D(2013, 1, 20), ["Luke 4.14-30", "Isaiah 54.1-14",
                                           "1 Timothy 1.1-11", "John 2.1-11"])):
            with self.subTest(d=d):
                self.assertEqual(c(d, see=SEE)["ReadingsList"], order)

    def test_a_misprint_on_a_day_served_as_the_default_has_its_correction(self):
        r = c(D(2023, 5, 14), see=SEE)     # unresolved: Matthew 11.25-30 means nothing here
        self.assertEqual(r["ReadingsList"], c(D(2023, 5, 14))["ReadingsList"])
        luke = next(x for x in r["ReadingsRefs"] if x["printed"] == "Luke 14.25-15.32")
        self.assertEqual((luke["correction"]["how"], luke["correction"]["as_printed"]),
                         ("calendar-misprint", "Luke 13.25-14.32"))

    def test_every_see_reading_is_aligned(self):
        for d in (D(2013, 1, 20), D(2027, 6, 6), D(2016, 6, 19), D(2016, 10, 30),
                  D(2022, 6, 16), D(2027, 11, 7)):
            for language in ("en", "hy"):
                with self.subTest(d=d, language=language):
                    r = c(d, see=SEE, language=language)
                    self.assertNotIn(None, [x["alignment"] for x in r["ReadingsRefs"]])


class TestFastMarks(unittest.TestCase):
    def test_lazarus_saturday_is_not_a_fast(self):
        for d in (D(2027, 3, 20), D(2017, 4, 8)):      # 2017: an edition without readings
            with self.subTest(d=d):
                self.assertTrue(any(o["is_fast"] for o in c(d)["Observances"]))
                r = c(d, see=SEE)
                self.assertFalse(any(o["is_fast"] for o in r["Observances"]))
                self.assertIn("fast", calendar_entry(r)["changes"])

    def test_2013_02_14(self):
        r = c(D(2013, 2, 14), see=SEE)
        self.assertEqual([o["id"] for o in r["Observances"] if o["is_fast"]], [])

    def test_2017_and_2018_are_not_projected(self):
        # They hold fast marks only: their types are read from editions with readings.
        for y in (2017, 2018):
            year_types = engine._year_type(y)
            self.assertNotIn(f"{SEE}-{y}", engine._SEES.sees[SEE]["types"].get(
                sees.type_key(year_types), []))


class TestProjection(unittest.TestCase):
    def test_the_design_example_2100_01_01(self):
        r, held = c(D(2100, 1, 1), see=SEE), c(D(2027, 1, 1), see=SEE)
        self.assertEqual(r["ReadingsList"], held["ReadingsList"])
        self.assertEqual(r["Services"], held["Services"])
        entry = calendar_entry(r)
        self.assertEqual((entry["status"], entry["edition"], entry["year"], entry["page"]),
                         ("projected", "etchmiadzin-2027", "2027-01-01", 22))
        self.assertIn("the held edition of this year's type", r["Note"])

    def test_a_projected_year_gets_no_misprint_correction(self):
        status, eid = engine._SEES.edition_for(SEE, 2015, engine._year_type(2015))
        self.assertEqual((status, eid), ("held", f"{SEE}-2015"))
        year = next(y for y in range(1924, 2533) if y != 2015 and engine._SEES.edition_for(
            SEE, y, engine._year_type(y)) == ("projected", f"{SEE}-2015"))
        r = c(D(year, 8, 30), see=SEE)
        self.assertFalse(any((x["correction"] or {}).get("how") == "calendar-misprint"
                             for x in r["ReadingsRefs"]))
        # Nor names the misprint's class: it belongs to the held edition's printing.
        self.assertEqual(calendar_entry(r)["classes"], [])
        self.assertEqual(calendar_entry(c(D(2015, 8, 30), see=SEE))["classes"],
                         ["oratsoyts-misprint"])

    def test_a_projected_year_keeps_the_engines_observances(self):
        # 2086 is read from Etchmiadzin 2013, which predates the Pomegranates on January 1;
        # the engine's dated observances govern, and a see changes no name in 3.1.0.
        d = D(2086, 1, 1)
        r = c(d, see=SEE)
        self.assertEqual((calendar_entry(r)["status"], calendar_entry(r)["edition"]),
                         ("projected", f"{SEE}-2013"))
        self.assertEqual(r["Observances"], c(d)["Observances"])
        self.assertEqual(r["Liturgical Day"], c(d)["Liturgical Day"])

    def test_a_projected_year_reads_its_edition_on_every_date(self):
        year = 2100                         # 2027's type
        self.assertEqual(engine._SEES.edition_for(SEE, year, engine._year_type(year)),
                         ("projected", f"{SEE}-2027"))
        for d in days(year):
            held = D(2027, d.month, d.day)
            a, b = c(d, see=SEE), c(held, see=SEE)
            with self.subTest(d=d):
                self.assertEqual(a["ReadingsList"], b["ReadingsList"])
                # Lines may differ: the Second Volume row cited is the year's own.
                shape = lambda r: [[(it["type"], it["index"], it["basis"], it["status"],
                                     it["rules"]) for it in g["items"]] for g in r["Services"]]
                self.assertEqual(shape(a), shape(b))
                self.assertEqual([o["is_fast"] for o in a["Observances"]],
                                 [o["is_fast"] for o in b["Observances"]])

    def test_years_covered(self):
        status = [engine._SEES.edition_for(SEE, y, engine._year_type(y))[0]
                  for y in range(1924, 2533)]
        # The twelve editions with readings and the 131 years of their types; 2017 and
        # 2018 are held for their fast marks.
        self.assertEqual((status.count("held"), status.count("projected")), (14, 131))
        self.assertEqual(engine._SEES.edition_for(SEE, 2038, engine._year_type(2038)),
                         ("not-held", None))

    def test_a_tie_goes_to_the_more_recent_edition(self):
        cal = sees.SeeCalendars({"sees": {"x": {"editions": {
            "x-2010": {"year": 2010, "printed": ["01-01"], "pages": [], "days": {}},
            "x-2020": {"year": 2020, "printed": ["01-01"], "pages": [], "days": {}}},
            "types": {"04-01": ["x-2010", "x-2020"]}}}})
        self.assertEqual(cal.edition_for("x", 2015, ("04-01", False)), ("projected", "x-2020"))
        self.assertEqual(cal.edition_for("x", 2014, ("04-01", False)), ("projected", "x-2010"))
        self.assertEqual(cal.edition_for("x", 2015, ("04-01", True)), ("not-held", None))


TONATSANK = f"{SEE}-2020-tonatsank"


def without_supplements():
    """The projection without its supplements: the build before the Տօնացանկ."""
    data = {"sees": {see: {"editions": {eid: ed for eid, ed in s["editions"].items()
                                        if not ed.get("of")}, "types": s["types"]}
                     for see, s in engine._SEES.sees.items()}}
    return sees.SeeCalendars(data)


class TestTheTonatsank(unittest.TestCase):
    """The Etchmiadzin 2020 Տօնացանկ, a supplement of the 2020 Օրացոյց: it serves the days
    the Օրացոյց prints no readings on, in 2020 and in the years projected from it
    (docs/verification/tonatsank-etchmiadzin-2020.md section 6)."""

    def test_it_is_a_supplement_not_an_edition_of_its_own(self):
        s = engine._SEES.sees[SEE]
        ed = s["editions"][TONATSANK]
        self.assertEqual((ed["code"], ed["prefix"], ed["of"], ed["book"]),
                         ("T20", "T2020", f"{SEE}-2020", "Տօնացանկ"))
        self.assertEqual(ed["sha256"], "1c51b286f8300e7503650bd4326b75794194652dbb8179cedb69"
                                       "fc92d8f6c1c9")
        self.assertNotIn(TONATSANK, [e for eids in s["types"].values() for e in eids])
        self.assertEqual(engine._SEES.edition_for(SEE, 2020, engine._year_type(2020)),
                         ("held", f"{SEE}-2020"))
        # The Օրացոյց's own SHA-256, printed days and pages are untouched.
        self.assertEqual(len(s["editions"][f"{SEE}-2020"]["printed"]), 121)
        self.assertEqual(len(ed["printed"]), 362)

    def test_a_weekday_reads_the_tonatsank(self):
        r = c(D(2020, 3, 17), see=SEE)
        self.assertEqual(r["ReadingsList"], ["Job 38.2-39.35"])
        entry = calendar_entry(r)
        self.assertEqual((entry["edition"], entry["page"], entry["status"], entry["classes"]),
                         (TONATSANK, 14, "overrides", ["practice"]))
        self.assertIn("Etchmiadzin Տօնացանկ for 2020 (PDF page 14)", r["Note"])
        lines = [it["lines"] for it in readings_at(r, "midday") if it["basis"] == "calendar"]
        self.assertEqual(lines, [["T2020:p14"]])
        self.assertIsNotNone(r["ReadingsRefs"][0]["alignment"])
        # Lent's fifth Tuesday lists the default's Isaiah 7.10-8.10 (ST-23): it agrees.
        self.assertEqual(calendar_entry(c(D(2020, 3, 24), see=SEE))["status"], "agrees")

    def test_the_oratsoyts_keeps_its_own_days(self):
        # Question 2: where both print, the Օրացոյց's rows serve (in 2020 the two agree).
        for d in (D(2020, 1, 1), D(2020, 4, 25), D(2020, 7, 5)):
            with self.subTest(d=d):
                self.assertEqual(calendar_entry(c(d, see=SEE))["edition"], f"{SEE}-2020")
        # February 3-6 list no citation: the Օրացոյց's silent day stands.
        entry = calendar_entry(c(D(2020, 2, 4), see=SEE))
        self.assertEqual((entry["edition"], entry["status"]), (f"{SEE}-2020", "silent"))

    def test_only_the_days_it_serves_change(self):
        before = without_supplements()
        served = {d for d in days(2020) if engine._SEES.read(
            SEE, d, engine._year_type(2020)).edition == TONATSANK}
        self.assertEqual(len(served), 241)
        changed = set()
        for d in days(2020):
            now = c(d, see=SEE)
            with mock.patch.object(engine, "_SEES", before):
                then = c(d, see=SEE)
            if now != then:
                changed.add(d)
        self.assertEqual(changed, served)

    def test_the_whole_days_evening_span_is_unserved(self):
        # 05-25: the Fifty Days' list; its Mark 11.12-25 is the evening's 11.12-26, which
        # stays the print's (section 6, item 2).
        r = c(D(2020, 5, 25), see=SEE)
        self.assertEqual(r["ReadingsList"], c(D(2020, 5, 25))["ReadingsList"])
        self.assertEqual(calendar_entry(r)["unserved"], ["Mark 11.12-25"])

    def test_the_holy_forefathers_drop_nothing(self):
        # 07-30 cites the print's outer bounds, Genesis 4.1-50.26 and 1 Samuel 15.34-16.13,
        # which stand for every excerpt IR-21 serves (section 6, item 3).
        d = D(2020, 7, 30)
        r, plain = c(d, see=SEE), c(d)
        self.assertEqual(r["ReadingsList"], plain["ReadingsList"])
        self.assertEqual(r["Services"], plain["Services"])
        entry = calendar_entry(r)
        self.assertEqual((entry["edition"], entry["status"]), (TONATSANK, "agrees"))
        self.assertNotIn("omitted", entry)
        self.assertEqual(len(serve.excerpts(plain, ("Genesis", 4, 1, 50, 26))), 10)
        self.assertEqual(serve.excerpts(plain, ("1 Samuel", 15, 34, 16, 13)),
                         ["1 Samuel 15.34-35", "1 Samuel 25.1"])
        self.assertEqual(serve.excerpts(plain, ("Hebrews", 11, 1, 11, 31)), [])

    def test_only_an_excerpt_line_stands_for_its_readings(self):
        """A line read as two readings stands for both only where print-serve.tsv's rows
        for it are the rule ``excerpt``."""
        def day(line, cites):
            return {"ReadingsRefs": [{"printed": c} for c in cites],
                    "Services": [{"id": "midday", "items": [
                        {"type": "reading", "index": n, "lines": [line]}
                        for n in range(len(cites))]}]}
        self.assertIn("p518.008-009", serve.excerpt_lines())
        self.assertEqual(serve.excerpts(day("p518.008-009", ["Genesis 4.1-8", "Genesis 5.32"]),
                                        ("Genesis", 4, 1, 50, 26)),
                         ["Genesis 4.1-8", "Genesis 5.32"])
        # Luke 2.8-14 (p457.016-017) has no excerpt rule: two readings on it are not its.
        self.assertNotIn("p457.016-017", serve.excerpt_lines())
        self.assertEqual(serve.excerpts(day("p457.016-017", ["Luke 2.8-10", "Luke 2.11-14"]),
                                        ("Luke", 2, 8, 2, 14)), [])

    def test_a_supplement_changes_no_fast_mark(self):
        rows = [{"edition": "E20", "date": "", "page": "", "what": "printed", "cited": "01-01",
                 "serve": "", "default": "", "class": "", "note": ""},
                {"edition": "E20", "date": "2020-01-02", "page": "1", "what": "fast",
                 "cited": "", "serve": "", "default": "f", "class": "practice", "note": ""},
                {"edition": "T20", "date": "", "page": "", "what": "printed",
                 "cited": "01-01 01-02", "serve": "", "default": "", "class": "", "note": ""}]
        with self.assertRaisesRegex(ValueError, "changes a fast mark"):
            serve.projection(rows)
        self.assertTrue(serve.projection(rows[:1] + rows[2:]))

    def test_a_projected_days_note_names_the_supplement(self):
        r = c(D(2172, 3, 17), see=SEE)
        self.assertIn("Etchmiadzin Տօնացանկ for 2020 (PDF page 14), which supplements the "
                      "held Օրացոյց of this year's type", r["Note"])

    def test_the_drops(self):
        # Question 5: applied as built, by the drop rule.
        self.assertEqual(calendar_entry(c(D(2020, 1, 21), see=SEE))["omitted"],
                         ["Wisdom 2.23-3.8", "Isaiah 16.9-12", "2 Corinthians 5.1-5",
                          "Luke 21.12-19"])
        self.assertEqual(calendar_entry(c(D(2020, 6, 16), see=SEE))["omitted"],
                         ["Song of Solomon 3.1-4"])

    def test_its_slip_is_served_as_meant_with_its_correction(self):
        # Question 3: 2 Timothy 2.3-14 on 10-26, a slip of the list for 2.3-10.
        r = c(D(2020, 10, 26), see=SEE)
        self.assertEqual(r["ReadingsList"], c(D(2020, 10, 26))["ReadingsList"])
        ref = next(x for x in r["ReadingsRefs"] if x["printed"] == "2 Timothy 2.3-10")
        self.assertEqual(ref["correction"], {
            "how": "calendar-misprint", "status": "printed", "as_printed": "2 Timothy 2.3-14",
            "lines": ["T2020:p38"],
            "ref": "docs/verification/tonatsank-etchmiadzin-2020.md#44-misprints"})
        self.assertEqual(calendar_entry(r)["classes"], ["oratsoyts-misprint"])
        # A projected year gets what is meant, with no correction and no class.
        p = c(D(2172, 10, 26), see=SEE)
        self.assertEqual(p["ReadingsList"], r["ReadingsList"])
        self.assertIsNone(next(x for x in p["ReadingsRefs"]
                               if x["printed"] == "2 Timothy 2.3-10")["correction"])
        self.assertEqual(calendar_entry(p)["classes"], [])

    def test_a_projected_year_reads_it(self):
        # Question 6: 2172 is 2020's type (Easter April 12, leap).
        self.assertEqual(engine._SEES.edition_for(SEE, 2172, engine._year_type(2172)),
                         ("projected", f"{SEE}-2020"))
        r, held = c(D(2172, 3, 17), see=SEE), c(D(2020, 3, 17), see=SEE)
        self.assertEqual(r["ReadingsList"], held["ReadingsList"])
        entry = calendar_entry(r)
        self.assertEqual((entry["status"], entry["edition"], entry["year"]),
                         ("projected", TONATSANK, "2020-03-17"))

    def test_the_flips(self):
        """Each open question is one value of the supplement: ``fills``, ``projects``,
        ``skip``."""
        def cal(**change):
            data = {"sees": {"x": {"editions": {
                "x-2020": {"year": 2020, "code": "E20", "prefix": "E2020", "printed": ["01-01"],
                           "pages": [["01-01", 5]], "days": {"01-02": {"unmark": ["f"]}}},
                "x-2020-t": dict({"year": 2020, "code": "T20", "prefix": "T2020",
                                  "of": "x-2020", "book": "Տօնացանկ", "errata": None,
                                  "fills": "silent", "projects": True, "skip": [],
                                  "printed": ["01-01", "01-02", "01-03"],
                                  "pages": [["01-01", 7]],
                                  "days": {"01-01": {"items": [["A 1.1", "A 1.1", "A 1.2",
                                                                "practice"]]},
                                           "01-02": {"items": [["B 1.1", "B 1.1", "B 1.2",
                                                                "practice"]]}}},
                                 **change)},
                "types": {"04-12 leap": ["x-2020"]}}}}
            return sees.SeeCalendars(data)
        read = lambda k, y, md: k.read("x", D(y, 1, md), ("04-12", True))
        k = cal()
        self.assertEqual(read(k, 2020, 1).edition, "x-2020")          # the Օրացոյց's day
        self.assertEqual(read(k, 2020, 2).edition, "x-2020-t")
        self.assertEqual(read(k, 2020, 2).day.unmark, ("f",))         # its fast marks
        self.assertIsNone(read(k, 2020, 3).day)                       # agrees
        self.assertEqual(read(k, 2172, 2).edition, "x-2020-t")
        self.assertEqual(read(cal(fills="all"), 2020, 1).edition, "x-2020-t")
        self.assertEqual(read(cal(projects=False), 2172, 2).edition, "x-2020")
        self.assertEqual(read(cal(projects=False), 2020, 2).edition, "x-2020-t")
        self.assertEqual(read(cal(skip=["01-02"]), 2020, 2).edition, "x-2020")


class TestHeldYears(unittest.TestCase):
    """Every day of three held years, the Midday is the calendar's list."""

    def test_midday_is_the_calendar_list_and_the_response_is_whole(self):
        for year in (2016, 2020, 2027):
            for d in days(year):
                plain, r = c(d), c(d, see=SEE)
                read = engine._SEES.read(SEE, d, engine._year_type(year))
                with self.subTest(d=d):
                    self.assertEqual(psalms(plain), psalms(r))
                    self.assertEqual(len(r["ReadingsRefs"]), len(r["ReadingsList"]))
                    idx = {it["index"] for g in r["Services"] for it in g["items"]
                           if it["type"] == "reading"}
                    self.assertEqual(idx, set(range(len(r["ReadingsList"]))))
                    day = read.day
                    if not read.printed or day is None or not day.items or day.unresolved:
                        self.assertEqual(r["ReadingsList"], plain["ReadingsList"])
                        continue
                    items = day.items
                    whole = engine._see_whole_day(
                        items, plain["Services"], [x["printed"] for x in plain["ReadingsRefs"]])
                    if whole:                # only the Midday part of a whole day's list
                        items = items[whole[0]:whole[1]]
                    listed = [i.serve for i in items if i.serve]
                    served = [r["ReadingsRefs"][it["index"]]["printed"]
                              for it in readings_at(r, "midday")]
                    if not readings_at(plain, "midday") and not served:
                        # No Midday is made of readings the day reads elsewhere.
                        everywhere = {x["printed"] for x in r["ReadingsRefs"]}
                        self.assertLessEqual(set(listed), everywhere)
                        continue
                    if day.rubric:
                        self.assertEqual([s for s in served if s in listed],
                                         list(dict.fromkeys(listed)))
                    else:
                        self.assertEqual(served, listed)
                    for it in readings_at(r, "midday"):
                        if it["basis"] == "calendar":
                            self.assertEqual((it["status"], it["rules"]), ("calendar", []))
                            self.assertEqual(it["lines"], [read.line])


class TestRegister(unittest.TestCase):
    def test_the_projection_is_current(self):
        with open(serve.JSON, encoding="utf-8") as f:
            self.assertEqual(f.read(), serve.render_json(serve.projection(serve.read())),
                             "run python dev/oratsoyts_serve.py")

    def test_the_register_holds_no_rubric_text(self):
        for row in serve.read():
            if row["what"] == "rubric":
                self.assertEqual(row["cited"], "")


class TestDraftTools(unittest.TestCase):
    def test_page_marks_number_each_day(self):
        lines = []
        for i in range(10):
            d = D(2025, 1, 1) + datetime.timedelta(days=i)
            lines.append(f"{d.day} {v.WEEKDAYS[d.weekday()]}. ԱՁ. Սրբոյն օր։ Օրհ. ակ. "
                         "Ճշ. ընթ. (Ես. 1.1-5: Մտ. 5.1-12)։\n")
        text = "".join(lines)
        marked = v.PAGE_MARK + "".join(lines[:3]) + v.PAGE_MARK + "".join(lines[3:])
        self.assertEqual([d["page"] for d in v.parse(marked, 2025)], [1] * 3 + [2] * 7)
        self.assertEqual([d["page"] for d in v.parse(text, 2025)], [None] * 10)
        strip = lambda ds: [(d["date"], d["readings"]) for d in ds]
        self.assertEqual(strip(v.parse(marked, 2025)), strip(v.parse(text, 2025)))

    def test_the_fast_detector(self):
        self.assertTrue(serve.fast_mark("Պահք։ Սրբոյն օր։ Ճշ. ընթ. (Ես. 1.1-5)"))
        self.assertTrue(serve.fast_mark("Պ ա հ ք։ Ճշ."))
        self.assertTrue(serve.fast_mark("Սկիզբն պա - հոց։ Օրհ. ակ."))
        self.assertFalse(serve.fast_mark("Բարեկենդան Առաջաւորաց պահոց։ Օրհ. ակ."))
        self.assertFalse(serve.fast_mark("Սրբոյն օր։ Օրհ. ակ. Պահք"))  # past its heading

    def test_the_rite_heading(self):
        self.assertTrue(serve._RITE_HEAD.search("Կարգ Ոտնլուայի -"))
        # Its ArmSCII-8 look-alikes, where a heading's font is not converted.
        self.assertTrue(serve._RITE_HEAD.search("x: Î³ñ· àïÝÉáõ³ÛÇ - "))
        self.assertTrue(serve._RITE_HEAD.search("Ï³ñ· -"))
        self.assertFalse(serve._RITE_HEAD.search("Կարգ Ոտնլուայի - Ճշ. ընթ. (Յհ. 13.1-11)"))
        self.assertFalse(serve._RITE_HEAD.search("Ճշ. ընթ. -"))


if __name__ == "__main__":
    unittest.main()
