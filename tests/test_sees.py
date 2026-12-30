"""The ``see`` parameter (3.1.0, #171): ``see=etchmiadzin`` serves the Etchmiadzin
Օրացոյց's Liturgy readings and fast marks in a held year, and in a year projected from the
held edition of its year type; with no ``see`` nothing changes.

The register (``docs/sources/oratsoyts-serve.tsv``) and its projection
(``armenian_lectionary/data/see_overrides.json``) are committed, so these need no cache.
The publishers' text is not: the parser and detector tests use synthetic calendars.
"""
import datetime
import os
import sys
import unittest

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

    def test_a_midday_is_made_where_the_default_has_none(self):
        d = D(2013, 3, 25)                 # Great Monday: the calendar lists a Liturgy
        self.assertEqual(readings_at(c(d), "midday"), [])
        r = c(d, see=SEE)
        self.assertEqual(len(readings_at(r, "midday")), 5)
        self.assertEqual(calendar_entry(r)["changes"], ["services"])
        ids = [g["id"] for g in r["Services"]]
        self.assertLess(ids.index("morning"), ids.index("midday"))
        self.assertLess(ids.index("midday"), ids.index("evening"))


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


class TestHeldYears(unittest.TestCase):
    """Every day of two held years, the Midday is the calendar's list."""

    def test_midday_is_the_calendar_list_and_the_response_is_whole(self):
        for year in (2016, 2027):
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
                    listed = [i.serve for i in day.items if i.serve]
                    served = [r["ReadingsRefs"][it["index"]]["printed"]
                              for it in readings_at(r, "midday")]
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


if __name__ == "__main__":
    unittest.main()
