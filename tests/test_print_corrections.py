"""Corrections decided from the printed Տօնացոյց: on 2026-12-09 where the official Օրացոյց
agrees with it; on 2026-12-10 from the day-by-day check of seven Օրացոյցներ (Ezekiel for
David and James, James and Simon on September 2); and on 2026-12-11 where the print's own
words settle a clear misprint (Pentecost week); and on 2026-12-30 where a Second Volume
rubric reads another canon's Book and Gospel against every source (Abgar's Tuesday). One
class pins behaviour the engine already
had: the Marian feasts' Midday rubric keeps the day's pair on a fast weekday, which the
withdrawal of inferred rule IR-8 (2026-12-11) left unchanged from 2.2.0.

One class per correction. Each states what the print has, on which lines, and checks the
engine over the whole supported range. The few tests that compare with the source
skip without the reference cache. The decisions and the calendar entries behind them are
in ``docs/sources/inferred-rules.md``, ``docs/verification/`` and, outside this
repository, ``church/docs/lectionary-verification/`` (``decisions.json``,
``oratsuyts-checks.md``).

Where a correction departs from sacredtradition.am it is registered in
``dev/source_corrections.py``, so the oracle tests compare against the corrected source
and nothing passes silently.
"""
import collections
import datetime
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.book_names import served_citation  # noqa: E402
from dev import source_corrections  # noqa: E402
from armenian_lectionary.print_citations import served_readings  # noqa: E402
from tests._reference_cache import (  # noqa: E402
    REF_DIR, reference_day, requires_reference_cache)
from tests.test_reading_services import readings_of  # noqa: E402


def _days(first=None, last=None):
    d = datetime.date(first or engine.REFERENCE_MIN_YEAR, 1, 1)
    end = datetime.date(last or engine.REFERENCE_MAX_YEAR, 12, 31)
    while d <= end:
        yield d
        d += datetime.timedelta(days=1)


def _raw_source(iso):
    """The cached day as sacredtradition.am published it, before any correction."""
    with open(os.path.join(REF_DIR, f"{iso}.json"), encoding="utf-8") as f:
        return json.load(f)


def _served(iso):
    return engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso))


def _as_served(readings, iso=None):
    """``readings`` (in the source's citations and book heads, as the tables, the cache and
    source_corrections hold them) with the NKJV heads the engine serves. Given the day,
    also with the print's citations where it numbers a reading otherwise (print_citations,
    keyed on that day's observance ids)."""
    if iso is None:
        return [served_citation(r) for r in readings]
    return served_readings(readings, _served(iso)["ObservanceIds"])


class TestGregoryTheTheologianReadsActs20(unittest.TestCase):
    """First Volume p462.023-025: «Գործք. Ի. 25 ... վ. 32». Chapter Ի is 20."""

    CANON = ["Proverbs 8.33-36", "Hosea 10.12", "Amos 5.10-14",
             "Acts of the Apostles 20.25-32", "John 10.11-16"]

    def test_his_own_day_in_winter_and_in_summer(self):
        for iso in ("2020-02-01", "2021-07-31", "2025-02-01", "2016-07-30"):
            self.assertEqual(_served(iso)["ReadingsList"], _as_served(self.CANON), iso)

    def test_acts_2_is_served_on_no_day(self):
        days = 0
        for d in _days():
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertNotIn("Acts of the Apostles 2.25-32", got, d.isoformat())
            days += "Acts of the Apostles 20.25-32" in got
        self.assertEqual(days, 18)

    def test_every_tier_holds_the_same_canon(self):
        for zone, saints in engine._SAINT_READINGS.items():
            if "gregory_of_theologian" in saints:
                self.assertEqual(saints["gregory_of_theologian"], self.CANON, zone)

    def test_the_source_is_corrected_only_inside_the_canon(self):
        fix = source_corrections.apply_citation_corrections
        site = [r.replace("20.25-32", "2.25-32") for r in self.CANON]
        self.assertEqual(fix(site), self.CANON)
        self.assertEqual(fix(self.CANON), self.CANON)
        alone = ["Acts of the Apostles 2.25-32", "John 1.1-17"]
        self.assertEqual(fix(alone), alone)


class TestSaturdayOfEasterWeekReadsJamesToVerse26(unittest.TestCase):
    """First Volume p486.036-037: the Midday Catholic epistle ends «վ. 26 մեռեալ են»."""

    def test_every_saturday_of_easter_week(self):
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1):
            d = engine.calculate_gregorian_easter(year) + datetime.timedelta(days=6)
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertIn("St. James General Epistle 2.14-26", got, d.isoformat())
            self.assertNotIn("St. James General Epistle 2.14-20", got, d.isoformat())
            # Between the day's Acts and its Midday Gospel, as the print has it.
            i = got.index("St. James General Epistle 2.14-26")
            self.assertEqual(got[i - 1], "Acts of the Apostles 5.12-33", d.isoformat())
            self.assertEqual(got[i + 1], "John 21.15-25", d.isoformat())

    def test_the_short_reading_is_served_on_no_day(self):
        for d in _days():
            self.assertNotIn("St. James General Epistle 2.14-20",
                             engine._compute_lectionary(d)["ReadingsList"], d.isoformat())

    def test_the_source_is_corrected_only_on_that_day(self):
        fix = source_corrections.apply_citation_corrections
        site = ["Acts of the Apostles 5.12-33", "St. James General Epistle 2.14-20",
                "John 21.15-25"]
        self.assertEqual(fix(site)[1], "St. James General Epistle 2.14-26")
        alone = ["St. James General Epistle 2.14-20"]
        self.assertEqual(fix(alone), alone)


class TestPentecostWeekReadsChapterFour(unittest.TestCase):
    """First Volume p505.022-024 «Գաղ. Գ. 1. Զայս ասեմ … ժառանգ աստուծոյ» and p506.023-025
    «Ղուկ. Գ. 14. Եւ դարձաւ յիսուս … ՚ի բերանոյ նորա»: the chapter is misprinted Գ (3) for
    Դ (4); the words are Galatians 4.1-7 and Luke 4.14-22."""

    WEDNESDAY = ["1 Samuel 16.12-14", "Zechariah 12.8-10",
                 "St. Paul's Epistle to the Galatians 4.1-7", "Matthew 1.18-21"]
    SATURDAY = ["Wisdom 7.21-24", "Isaiah 11.1-4", "St. John's First Epistle General 4.1-6",
                "Luke 4.14-22"]

    def _week(self, years):
        for year in years:
            easter = engine.calculate_gregorian_easter(year)
            yield (year,
                   engine._compute_lectionary(easter + datetime.timedelta(days=52)),
                   engine._compute_lectionary(easter + datetime.timedelta(days=55)))

    def test_every_wednesday_and_saturday_of_pentecost_week(self):
        years = list(range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1))
        years += [1924, 1981, 2100, 2285, 2532]
        for year, wed, sat in self._week(years):
            self.assertEqual(wed["ReadingsList"][:4], self.WEDNESDAY, msg=str(year))
            self.assertEqual(sat["ReadingsList"][:4], self.SATURDAY, msg=str(year))

    def test_chapter_three_is_served_on_no_day(self):
        wednesdays = saturdays = 0
        for d in _days():
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertNotIn("St. Paul's Epistle to the Galatians 3.1-7", got, d.isoformat())
            self.assertNotIn("Luke 3.14-22", got, d.isoformat())
            wednesdays += got[:4] == self.WEDNESDAY
            saturdays += got[:4] == self.SATURDAY
        self.assertEqual((wednesdays, saturdays), (27, 27))

    def test_the_source_is_corrected_only_inside_the_canon(self):
        fix = source_corrections.apply_citation_corrections
        for canon, right, wrong in (
                (self.WEDNESDAY, "St. Paul's Epistle to the Galatians 4.1-7",
                 "St. Paul's Epistle to the Galatians 3.1-7"),
                (self.SATURDAY, "Luke 4.14-22", "Luke 3.14-22")):
            site = [wrong if r == right else r for r in canon]
            self.assertEqual(fix(site), canon)
            self.assertEqual(fix(canon), canon)
            self.assertEqual(fix([wrong]), [wrong])

    @requires_reference_cache
    def test_the_source_has_chapter_three_and_is_corrected_on_read(self):
        # Stops before REFERENCE_MAX_YEAR: sacredtradition.am publishes nothing for 2027,
        # so its cached days have no readings to check.
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR):
            easter = engine.calculate_gregorian_easter(year)
            for offset, wrong, right in (
                    (52, "St. Paul's Epistle to the Galatians 3.1-7",
                     "St. Paul's Epistle to the Galatians 4.1-7"),
                    (55, "Luke 3.14-22", "Luke 4.14-22")):
                iso = (easter + datetime.timedelta(days=offset)).isoformat()
                self.assertIn(wrong, _raw_source(iso)["readings"], iso)
                self.assertIn(right, reference_day(iso)["readings"], iso)


class TestEtchmiadzinReadsMatthew24AtTheEvening(unittest.TestCase):
    """First Volume p508.073-081: the feast of Holy Etchmiadzin's evening office, at the
    tenth hour, reads «Աւետարան Մատթ. ԻԴ. 27. Զի որպէս փայլակն. վ. 36. բանք իմ մի
    անցցեն», Matthew 24.27-35 («36» a misprint). The Ճաշոց reads the same Gospel there
    (Ճաշոց PDF p522.077-p523.025). The site's Matthew 14.27-36 is read on neither book's
    feast (decided 2026-12-22)."""

    CANON = ["Proverbs 9.1-6", "Zechariah 3.7-4.9", "St. Paul's Epistle to the Hebrews 9.1-10",
             "John 10.22-30", "Matthew 13.31-35", "Matthew 24.27-35"]
    WRONG = "Matthew 14.27-36"

    def _feast(self, year):
        return engine.calculate_gregorian_easter(year) + datetime.timedelta(days=63)

    def test_every_feast_reads_matthew_24_at_the_evening(self):
        years = list(range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1))
        years += [1924, 1981, 2100, 2285, 2532]
        for year in years:
            d = self._feast(year)
            r = engine.compute_armenian_lectionary(d)
            self.assertIn("feast_of_holy_etchmiadzin", r["ObservanceIds"], d)
            self.assertEqual(r["ReadingsList"], _as_served(self.CANON), d)
            self.assertEqual(r["Source"], "validated-table", d)
            self.assertNotIn(None, [g["id"] for g in r["Services"]], d)
            evening = next(g for g in r["Services"] if g["id"] == "evening")
            self.assertEqual(evening["hour"], 10, d)
            self.assertIn({"type": "reading", "index": 5,
                           "part": {"id": "blessing_of_the_fields",
                                    "name": "Blessing of the Fields"},
                           "basis": "rubric"},
                          [{k: x[k] for k in ("type", "index", "part", "basis")}
                           for x in readings_of(evening)], d)
            # Served only there: the morning and Midday read the feast's other readings.
            self.assertEqual([g["id"] for g in r["Services"]
                              if 5 in {x["index"] for x in readings_of(g)}], ["evening"], d)

    def test_matthew_14_27_36_is_served_on_no_day(self):
        feasts = 0
        for d in _days():
            got = engine._compute_lectionary(d)["ReadingsList"]
            self.assertNotIn(self.WRONG, got, d.isoformat())
            feasts += got == self.CANON
        self.assertEqual(feasts, 27)

    def test_the_source_is_corrected_only_inside_the_canon(self):
        fix = source_corrections.apply_citation_corrections
        site = self.CANON[:-1] + [self.WRONG]
        self.assertEqual(fix(site), self.CANON)
        self.assertEqual(fix(self.CANON), self.CANON)
        self.assertEqual(fix([self.WRONG]), [self.WRONG])

    @requires_reference_cache
    def test_the_source_has_matthew_14_and_is_corrected_on_read(self):
        # Stops before REFERENCE_MAX_YEAR: sacredtradition.am publishes nothing for 2027.
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR):
            iso = self._feast(year).isoformat()
            self.assertEqual(_raw_source(iso)["readings"], self.CANON[:-1] + [self.WRONG],
                             iso)
            self.assertEqual(reference_day(iso)["readings"], self.CANON, iso)


class TestGreatSaturdayReadsThePreFeastGospel(unittest.TestCase):
    """First Volume p480.084-093: after the Ճրագալոյց Liturgy of Great Saturday («Իսկ զկնի
    արձակման պատարագին՝ սկսանիցին նախատօնակ առնել անպատճառ») the pre-feast office reads
    «Աւետարան Մատթ. ԻԸ. 16 … վ. 20», Matthew 28.16-20, its only reading. The Ճաշոց reads
    the same (Ճաշոց PDF p272.062-086). The site ends the day at the Liturgy's Matthew 28.1-20;
    the Gospel is added on read, last (decided 2026-12-23)."""

    LITURGY = list(source_corrections.GREAT_SATURDAY_LITURGY)
    GOSPEL = source_corrections.GREAT_SATURDAY_PREFEAST_GOSPEL

    def _day(self, year):
        return engine.calculate_gregorian_easter(year) - datetime.timedelta(days=1)

    def test_every_great_saturday_reads_it_last_in_the_pre_feast_office(self):
        years = list(range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1))
        years += [1924, 1939, 2100, 2285, 2532]
        for year in years:
            d = self._day(year)
            r = engine.compute_armenian_lectionary(d)
            self.assertIn("great_saturday", r["ObservanceIds"], d)
            self.assertEqual(r["Source"], "validated-table", d)
            self.assertEqual(r["ReadingsList"][-3:], _as_served(self.LITURGY + [self.GOSPEL]),
                             d)
            self.assertEqual(r["ReadingsList"].count(self.GOSPEL), 1, d)
            self.assertEqual(r["Services"][-1]["id"], "prefeast", d)
            self.assertEqual([x["index"] for x in readings_of(r["Services"][-1])],
                             [len(r["ReadingsList"]) - 1], d)

    def test_the_source_is_completed_only_in_great_saturdays_shape(self):
        fix = source_corrections.apply_great_saturday_prefeast
        site = ["Matthew 27.62-66"] + self.LITURGY
        self.assertEqual(fix(site), site + [self.GOSPEL])
        self.assertEqual(fix(site + [self.GOSPEL]), site + [self.GOSPEL])
        self.assertEqual(fix(self.LITURGY[::-1]), self.LITURGY[::-1])
        self.assertEqual(fix(["Matthew 28.1-20"]), ["Matthew 28.1-20"])
        self.assertEqual(fix([]), [])

    @requires_reference_cache
    def test_the_source_lacks_it_on_every_great_saturday_and_nowhere_else_is_touched(self):
        fired = []
        for name in sorted(os.listdir(REF_DIR)):
            iso = name[:-len(".json")]
            raw = _raw_source(iso)["readings"]
            read = reference_day(iso)["readings"]
            if self.GOSPEL in read and self.GOSPEL not in raw:
                self.assertEqual(read, raw + [self.GOSPEL], iso)
                fired.append(iso)
        # Stops before REFERENCE_MAX_YEAR: sacredtradition.am publishes nothing for 2027.
        self.assertEqual(fired, [self._day(y).isoformat()
                                 for y in range(engine.REFERENCE_MIN_YEAR,
                                                engine.REFERENCE_MAX_YEAR)])


class TestSaturdayOfEasterWeekReadsItsEveningGospel(unittest.TestCase):
    """First Volume p486.041-053: the evening of the Saturday of Easter week reads, after
    its first psalm, «Աւետարան Յովհ. ԻԱ. 1. Յետ այսորիկ. վ. 14», John 21.1-14, and at the
    dismissal the Midday's John 21.15-25 again. The site ends the day at John 21.15-25 but on
    2018-04-07; the Gospel is added on read, last (decided 2026-12-23)."""

    DISMISSAL = source_corrections.EASTER_SATURDAY_DISMISSAL_GOSPEL
    GOSPEL = source_corrections.EASTER_SATURDAY_EVENING_GOSPEL

    def _day(self, year):
        return engine.calculate_gregorian_easter(year) + datetime.timedelta(days=6)

    def test_every_saturday_of_easter_week_reads_it_in_the_evening(self):
        # 1934 and 2018 are April 7 (the Annunciation); 2285 a year type with no cached year.
        years = list(range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1))
        years += [1924, 1934, 2100, 2285, 2532]
        for year in years:
            d = self._day(year)
            r = engine.compute_armenian_lectionary(d)
            refs = [x["citation"] for x in r["ReadingsRefs"]]
            self.assertEqual(refs[-2:], [self.DISMISSAL, self.GOSPEL], d)
            self.assertEqual(refs.count(self.GOSPEL), 1, d)
            evening = r["Services"][-1]
            self.assertEqual(evening["id"], "evening", d)
            self.assertEqual([(x["index"], (x["part"] or {}).get("id"), x["basis"])
                              for x in readings_of(evening)],
                             [(len(refs) - 1, None, "rubric"),
                              (len(refs) - 2, "dismissal", "rubric")], d)

    def test_the_source_is_completed_only_in_that_days_shape(self):
        fix = source_corrections.apply_easter_saturday_evening
        site = ["Acts of the Apostles 5.12-33", "St. James General Epistle 2.14-20",
                self.DISMISSAL]
        saturday = self._day(2026).isoformat()
        self.assertEqual(fix(saturday, site), site + [self.GOSPEL])
        self.assertEqual(fix(saturday, site + [self.GOSPEL]), site + [self.GOSPEL])
        self.assertEqual(fix(saturday, [self.GOSPEL] + site), [self.GOSPEL] + site)
        self.assertEqual(fix(saturday, site[:-1]), site[:-1])
        self.assertEqual(fix(saturday, []), [])
        for other in ("2026-04-10", "2026-04-12", "2026-07-11", ""):
            self.assertEqual(fix(other, site), site, other)

    @requires_reference_cache
    def test_the_source_lacks_it_on_every_plain_saturday_and_nowhere_else_is_touched(self):
        fired = []
        for name in sorted(os.listdir(REF_DIR)):
            iso = name[:-len(".json")]
            raw = _raw_source(iso)["readings"]
            read = reference_day(iso)["readings"]
            if read.count(self.GOSPEL) != raw.count(self.GOSPEL):
                self.assertEqual(read[-1], self.GOSPEL, iso)
                self.assertEqual(len(read), len(raw) + 1, iso)
                fired.append(iso)
        # Every cached Saturday of Easter week but 2018-04-07, where the site has it; none
        # in 2027, which sacredtradition.am does not publish.
        self.assertEqual(fired, [self._day(y).isoformat()
                                 for y in range(engine.REFERENCE_MIN_YEAR,
                                                engine.REFERENCE_MAX_YEAR) if y != 2018])
        self.assertIn(self.GOSPEL, _raw_source("2018-04-07")["readings"])


class TestBunBarekendanReadsTheMyrrhbearersGospel(unittest.TestCase):
    """First Volume p466.044-047: on the Bun Barekendan, after the Blessing «Ահ. դկ.», the
    print cites «Իւղաբերից աւետարան Մատթ. ԻԷ. 57 … վ. 61», Matthew 27.57-61, then the
    morning Gospel Matthew 6.22-7.27 (p466.054-056). Its service is the morning's by
    inferred rule IR-13. The site starts the day at Matthew 6.22-7.27; the Gospel is put
    first on read (decided 2026-12-23, #85's cited case). The Presentation on that Sunday
    (IR-7) is TestPresentationOnABarekendanSunday."""

    GOSPEL = source_corrections.BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL
    MORNING = source_corrections.BUN_BAREKENDAN_MORNING_GOSPEL

    def _day(self, year):
        return engine.calculate_gregorian_easter(year) - datetime.timedelta(days=49)

    def test_every_bun_barekendan_reads_it_first_at_the_morning_office(self):
        # 1972 and 2056 are February 13, the eve of the Presentation after the day's own.
        years = list(range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1))
        years += [1924, 1972, 2056, 2100, 2285, 2532]
        for year in years:
            d = self._day(year)
            if (d.month, d.day) == (2, 14):
                continue
            r = engine.compute_armenian_lectionary(d)
            refs = [x["citation"] for x in r["ReadingsRefs"]]
            self.assertEqual(refs[:2], [self.GOSPEL, self.MORNING], d)
            self.assertEqual(refs.count(self.GOSPEL), 1, d)
            self.assertEqual(r["ReadingsRefs"][0]["kind"], "gospel", d)
            morning = r["Services"][0]
            self.assertEqual(morning["id"], "morning", d)
            self.assertEqual([(x["index"], x["basis"]) for x in readings_of(morning)],
                             [(0, "office_items"), (1, "rubric")], d)

    def test_the_source_is_completed_only_in_that_days_shape(self):
        fix = source_corrections.apply_bun_barekendan_myrrhbearers
        site = [self.MORNING, "Isaiah 58.1-14",
                "St. Paul's Epistle to the Romans 13.11-14.26", "Matthew 6.1-21"]
        sunday = self._day(2026).isoformat()
        self.assertEqual(fix(sunday, site), [self.GOSPEL] + site)
        self.assertEqual(fix(sunday, [self.GOSPEL] + site), [self.GOSPEL] + site)
        self.assertEqual(fix(sunday, site[1:]), site[1:])
        self.assertEqual(fix(sunday, []), [])
        for other in ("2026-02-08", "2026-02-22", "2026-04-02", ""):
            self.assertEqual(fix(other, site), site, other)

    @requires_reference_cache
    def test_the_source_lacks_it_on_every_cached_bun_barekendan_and_nowhere_else(self):
        fired = []
        for name in sorted(os.listdir(REF_DIR)):
            iso = name[:-len(".json")]
            raw = _raw_source(iso)["readings"]
            read = reference_day(iso)["readings"]
            if read.count(self.GOSPEL) != raw.count(self.GOSPEL):
                self.assertEqual(read[:2], [self.GOSPEL, self.MORNING], iso)
                self.assertEqual(len(read), len(raw) + 1, iso)
                fired.append(iso)
        # Every cached Bun Barekendan but the Presentation's 2010 and 2021, where the site
        # has the feast alone (IR-7 adds the Sunday's readings to those two).
        self.assertEqual(fired, [self._day(y).isoformat()
                                 for y in range(engine.REFERENCE_MIN_YEAR,
                                                engine.REFERENCE_MAX_YEAR)
                                 if y not in (2010, 2021)])


class TestAnnunciationInEastertideKeepsTheDaysBooks(unittest.TestCase):
    """Canon of the Annunciation, First Volume p487.037-038: in the Fifty Days the Midday
    Books "are of the Resurrection". The three table keys that lacked them are withheld
    (source_corrections.WITHHELD_TABLE_KEYS); this pins what the engine now serves beyond
    the source on each of the six cached days."""

    PROPER = list(engine._ANNUNCIATION_PROPER)
    ADDED = {
        "2015-04-07": ["Acts of the Apostles 2.42-3.21"],
        "2026-04-07": ["Acts of the Apostles 2.42-3.21"],
        "2010-04-07": ["Acts of the Apostles 3.22-4.12", "St. James General Epistle 1.1-12"],
        "2021-04-07": ["Acts of the Apostles 3.22-4.12", "St. James General Epistle 1.1-12"],
        "2005-04-07": ["Acts of the Apostles 8.14-25", "St. James General Epistle 5.12-20"],
        "2016-04-07": ["Acts of the Apostles 8.14-25", "St. James General Epistle 5.12-20"],
    }

    def test_the_keys_are_not_in_the_shipped_table(self):
        for ks, key in source_corrections.WITHHELD_TABLE_KEYS:
            self.assertNotIn(key, engine._TABLES.get(ks, {}), (ks, key))

    def test_the_days_books_are_served_with_the_seven(self):
        for iso, added in self.ADDED.items():
            res = _served(iso)
            got = res["ReadingsList"]
            self.assertEqual(got[:7], _as_served(self.PROPER, iso), iso)
            for r in _as_served(added, iso):
                self.assertIn(r, got, iso)
            self.assertEqual((res["Source"], res["Confidence"]),
                             ("first-volume-canon", "source-derived"), iso)

    @requires_reference_cache
    def test_the_engine_differs_from_the_source_by_exactly_those_books(self):
        for iso, added in self.ADDED.items():
            got = _served(iso)["ReadingsList"]
            site = _as_served(reference_day(iso)["readings"], iso)
            self.assertEqual([r for r in got if r not in _as_served(added, iso)], site, iso)
            self.assertEqual(len(got), len(site) + len(added), iso)

    def test_antelias_2021(self):
        # Antelias Օրացոյց 2021-04-07: Acts 3.22-4.12, James 1.1-12, Luke 24.36-40 and the
        # Annunciation's seven (the calendar lists the day's three first).
        got = _served("2021-04-07")["ReadingsList"]
        for r in ("Acts 3.22-4.12", "James 1.1-12", "Luke 24.36-40"):
            self.assertIn(r, got)


class TestDecember5NicholasIsNamedFirstAndRead(unittest.TestCase):
    """Second Volume p559.070, p575.024, p590.016, p605.021: "5. Sat. Nicholas, - and
    Gregory the wonderworker patriarchs ...". Nicholas's canon is First Volume
    p545.060-071; by inferred rule IR-2 the first-named canon's readings are read, and the
    Etchmiadzin Օրացոյց for 2026-12-05 lists exactly these three."""

    NICHOLAS = ["Ezekiel 3.16-19", "St. Paul's Second Epistle to Timothy 3.10-15",
                "John 10.11-16"]
    GREGORY = ["Wisdom 10.9-12", "Malachi 2.5-7",
               "St. Peter's First Epistle General 5.1-7", "John 10.11-16"]
    JOINED_YEARS = (2009, 2015, 2020, 2026)

    def _saturdays(self):
        for year in range(engine.REFERENCE_MIN_YEAR, engine.REFERENCE_MAX_YEAR + 1):
            d = datetime.date(year, 12, 5)
            if d.weekday() == 5:
                yield d

    def test_the_joined_years_are_those_whose_advent_begins_on_november_15(self):
        years = [d.year for d in self._saturdays()]
        self.assertEqual(tuple(years), self.JOINED_YEARS)
        for y in years:
            self.assertEqual(engine.anchors(y)["HE"], datetime.date(y, 11, 15))
            # Gregory's own Saturday is the Presentation of the Mother of God that year.
            self.assertNotIn("gregory_the_wonderworker",
                             _served(f"{y}-11-21")["ObservanceIds"])

    def test_nicholas_first_with_his_readings(self):
        for d in self._saturdays():
            res = engine.compute_armenian_lectionary(d)
            self.assertEqual(res["ObservanceIds"],
                             ["nicholas_wonderworker_the_bishop", "gregory_the_wonderworker"],
                             d.isoformat())
            self.assertEqual(res["ReadingsList"], _as_served(self.NICHOLAS), d.isoformat())

    def test_his_readings_are_those_of_his_own_saturday(self):
        self.assertEqual(_served("2025-12-06")["ReadingsList"], _as_served(self.NICHOLAS))
        self.assertEqual(_served("2025-12-06")["ObservanceIds"],
                         ["nicholas_wonderworker_the_bishop"])

    def test_november_25_keeps_gregory_first_and_his_readings(self):
        # p568.018 and its four parallels: Gregory named first on his own Saturday.
        for iso in ("2006-11-25", "2017-11-25", "2023-11-25"):
            res = _served(iso)
            self.assertEqual(res["ObservanceIds"], ["gregory_and_nicholas_wonderworkers"])
            # in the canon's order, the Gospel last (p544.006-013)
            self.assertEqual(res["ReadingsList"], _as_served(self.GREGORY), iso)

    def test_each_canon_is_kept_once_in_those_years(self):
        for y in self.JOINED_YEARS:
            seen = []
            d = datetime.date(y, 11, 15)
            while d <= datetime.date(y, 12, 31):
                seen += engine.compute_armenian_lectionary(d)["ObservanceIds"]
                d += datetime.timedelta(days=1)
            for sid in ("nicholas_wonderworker_the_bishop", "gregory_the_wonderworker"):
                self.assertEqual(seen.count(sid), 1, (y, sid))
            self.assertNotIn("gregory_and_nicholas_wonderworkers", seen, y)

    def test_the_source_is_corrected_on_that_saturday_only(self):
        joined = ("Sts. Gregory and Nicholas the Wonderworkers, and the Other Nicholas "
                  "the Bishop and Myron the Bishop")
        site = ["Wisdom 10.9-12", "John 10.11-16", "Malachi 2.5-7",
                "St. Peter's First Epistle General 5.1-7"]
        fix = source_corrections.apply_nicholas_joined_saturday
        day = fix({"date": "2026-12-05", "feast": joined, "readings": list(site)})
        self.assertEqual(day["readings"], self.NICHOLAS)
        self.assertEqual(day["feast"].split(engine._OBSERVANCE_SEP),
                         ["St. Nicholas the Wonderworker, Bishop of Myra",
                          "Sts. Gregory the Wonderworker, Nicholas the Bishop and Myron "
                          "the Bishop"])
        # idempotent, and November 25 is left as the source has it
        self.assertEqual(fix(dict(day)), day)
        nov = {"date": "2023-11-25", "feast": joined, "readings": list(site)}
        self.assertEqual(fix(dict(nov)), nov)

    def test_section_s_names_gregory_first_and_reads_his_canon(self):
        """Section Ս (Easter April 19) prints "5. Sat. Gregory and Nicholas the wonderworker
        patriarchs, and the other Nicholas ..." (p621.024-027), the wording of November 25
        (p568.018). Followed as printed (maintainer, 2026-12-10): the joined canon, with
        Gregory's readings, in all 23 such years of 1924-2532."""
        years = [y for y in range(1924, 2533)
                 if engine.anchors(y)["E"] == datetime.date(y, 4, 19)]
        self.assertEqual(23, len(years))
        self.assertEqual([1981, 1987, 1992, 2071], years[:4])
        for y in years:
            res = engine.compute_armenian_lectionary(datetime.date(y, 12, 5))
            self.assertEqual(res["ObservanceIds"], ["gregory_and_nicholas_wonderworkers"], y)
            self.assertEqual(res["ReadingsList"], _as_served(self.GREGORY), y)
            self.assertEqual(res["Source"], "second-volume-cycle", y)
            # Nicholas keeps his own Saturday nowhere else that year: Gregory's is the
            # Presentation (November 21), so the joined day is the only one.
            self.assertEqual(engine.anchors(y)["HE"], datetime.date(y, 11, 15))

    @requires_reference_cache
    def test_the_source_has_the_other_canon_on_all_four_days(self):
        for y in self.JOINED_YEARS:
            raw = _raw_source(f"{y}-12-05")
            self.assertEqual(sorted(raw["readings"]), sorted(self.GREGORY), y)
            self.assertEqual(reference_day(f"{y}-12-05")["readings"], self.NICHOLAS, y)


FEAST_OF_THE_PRESENTATION = [
    "Matthew 5.17-20", "Mark 13.32-37", "Luke 12.49-59", "John 1.1-17",
    "Leviticus 12.6-8", "Proverbs 8.22-34", "Ezekiel 44.1-2", "Malachi 3.1-4",
    "St. Paul's Epistle to the Galatians 3.24-29", "Luke 2.22-40",
    "Isaiah 24.21-25.8", "Acts of the Apostles 7.47-50",
    "St. Paul's Epistle to the Galatians 4.1-7", "Luke 2.41-52",
]


def _feb14_by_offset(first=2001, last=2532):
    out = {}
    for y in range(first, last + 1):
        d = datetime.date(y, 2, 14)
        out.setdefault((d - engine.calculate_gregorian_easter(y)).days, []).append(y)
    return out


class TestPresentationOnABarekendanSunday(unittest.TestCase):
    """Inferred rule IR-7 (docs/sources/inferred-rules.md), re-examined against the print
    and kept 2026-12-13. The canon's Sunday clause adds the Myrrhbearers' Gospel at the
    night office (p463.045-047) and gives the Midday to the feast (p463.056-068) without a
    word on the Sunday's own readings; the Second Volume names both on the day
    (p586.064-066; section Փ p636.017-019). The Antelias Օրացոյց for 2021-02-14 lists the
    feast's four and then Isaiah 58.1-14, Romans 13.11-14.25, Matthew 6.1-21, and at the
    morning office the evening's Book and Gospel. The Bun Barekendan's morning Gospel,
    Matthew 6.22-7.27, is not read: the canon's morning office reads the feast's evening
    Book and Gospel (p463.051-053), by this rule the Sunday's gives way, and Antelias has
    no Matthew 6.22-7.27 (maintainer, 2026-12-16, reversing 2026-12-15). The Barekendan
    of the Catechumens prints a Midday set only (p462.038-049).

    From 3.0.0 the Bun Barekendan's Myrrhbearers' Gospel, Matthew 27.57-61 (p466.045-047), is
    read after the feast's four night Gospels: the canon's Sunday clause adds one there
    (p463.045-047), and this is the one the print cites for the Sunday."""

    BUN = ["Isaiah 58.1-14", "St. Paul's Epistle to the Romans 13.11-14.26",
           "Matthew 6.1-21"]
    MYRRHBEARERS = source_corrections.BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL
    CATECHUMENS = ["Isaiah 61.10-62.9", "St. Paul's Second Epistle to Timothy 2.15-26",
                   "John 6.15-21"]
    YEARS = _feb14_by_offset()

    def _feast(self, myrrhbearers):
        night = FEAST_OF_THE_PRESENTATION[:4]
        return night + ([self.MYRRHBEARERS] if myrrhbearers else []) + \
            FEAST_OF_THE_PRESENTATION[4:]

    def _check(self, year, sunday, myrrhbearers=False):
        res = engine._compute_lectionary(datetime.date(year, 2, 14))
        self.assertEqual(res["ReadingsList"], self._feast(myrrhbearers) + sunday, year)
        self.assertEqual((res["Source"], res["Confidence"]),
                         ("generative-composite", "inferred-rule"), year)
        self.assertIn("IR-7", res["Note"])
        self.assertIn("docs/sources/inferred-rules.md", res["Note"])
        # Every IR-7 day carries the one Note, which names the Bun Barekendan's
        # Myrrhbearers' Gospel and says its placement is our reading.
        self.assertIn("Matthew 27.57-61", res["Note"])
        self.assertIn("our reading of the two rubrics", res["Note"])

    def test_the_engine_and_the_correction_name_the_same_gospel(self):
        self.assertEqual(engine._BUN_BAREKENDAN_MYRRHBEARERS, self.MYRRHBEARERS)

    def test_a_slot_without_the_myrrhbearers_gospel_fails_loudly(self):
        d = datetime.date(2021, 2, 14)
        tables = json.loads(json.dumps(engine._TABLES))
        entry = engine._movable_slot_entry(d, tables)
        entry["readings"].remove(source_corrections.BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL)
        with self.assertRaisesRegex(ValueError, "Myrrhbearers"):
            engine._presentation_on_barekendan(d, tables)

    def test_the_bun_barekendan_sunday(self):
        self.assertEqual(self.YEARS[-49][:2], [2010, 2021])
        self.assertEqual(len(self.YEARS[-49]), 21)
        for y in self.YEARS[-49]:
            self._check(y, self.BUN, myrrhbearers=True)

    def test_2021_drops_the_sundays_morning_gospel(self):
        self.assertNotIn("Matthew 6.22-7.27", _served("2021-02-14")["ReadingsList"])

    def test_the_barekendan_of_the_catechumens(self):
        # Easter April 25. Extended to this Sunday by analogy (2026-12-09).
        self.assertEqual(self.YEARS[-70], [2038, 2190, 2258, 2326, 2410])
        for y in self.YEARS[-70]:
            self._check(y, self.CATECHUMENS)

    def test_the_sundays_three_are_the_engines_own_citations_for_that_sunday(self):
        # The Bun Barekendan in a year the feast does not meet it: its Myrrhbearers' and
        # morning Gospels, then the three. And the Barekendan of the Catechumens' own three.
        self.assertEqual(_served("2022-02-27")["ReadingsList"],
                         _as_served([self.MYRRHBEARERS, "Matthew 6.22-7.27"] + self.BUN,
                                    "2022-02-27"))
        self.assertEqual(_served("2022-02-06")["ReadingsList"], _as_served(self.CATECHUMENS))

    def test_the_name_is_the_days_as_before(self):
        self.assertEqual(_served("2021-02-14")["ObservanceIds"],
                         _served("2010-02-14")["ObservanceIds"])
        self.assertEqual(_served("2021-02-14")["Liturgical Day"],
                         "PRESENTATION OF OUR LORD TO THE TEMPLE — Eve of Great Lent")

    def test_every_february_14_on_a_weekday_is_the_feast_alone(self):
        # Every weekday offset (TestPresentationOnAWeekday). Every Sunday is IR-7 or IR-10
        # (TestPresentationWithTheSundaysReadings).
        sundays = [-70, -63, -56, -49, -42]
        alone = sorted(set(self.YEARS) - set(sundays))
        self.assertEqual(len(alone), 29)          # Easter-69 .. -36 but -37
        for off in alone:
            for y in self.YEARS[off]:
                res = engine._compute_lectionary(datetime.date(y, 2, 14))
                self.assertEqual(res["ReadingsList"], FEAST_OF_THE_PRESENTATION, y)
                self.assertEqual(res["Source"], "validated-table", y)

    def test_the_additions_are_registered_against_the_source(self):
        added = source_corrections.INFERRED_RULE_ADDITIONS
        for iso in ("2010-02-14", "2021-02-14"):
            self.assertEqual(added[iso], ("IR-7", ((self.MYRRHBEARERS, "Leviticus 12.6-8"),),
                                          tuple(self.BUN)))
            self.assertEqual(
                _as_served(source_corrections.apply_inferred_rule_additions(
                    iso, FEAST_OF_THE_PRESENTATION), iso),
                _served(iso)["ReadingsList"])

    @requires_reference_cache
    def test_the_source_has_the_feast_alone_on_both_cached_days(self):
        for iso in ("2010-02-14", "2021-02-14"):
            self.assertEqual(reference_day(iso)["readings"], FEAST_OF_THE_PRESENTATION)


class TestAnnunciationOnTheSixthSundayOfLent(unittest.TestCase):
    """Inferred rule IR-5, re-examined against the print and kept 2026-12-13: the
    Sunday's morning Gospel, the Annunciation's seven, then the Sunday's three Midday
    readings. The canon names the Sunday only for a hymn (p486.088-089) and states the
    feast's Midday (p487.005-006) without mentioning the Sunday's readings."""

    def test_2019(self):
        res = _served("2019-04-07")
        self.assertEqual(res["ReadingsList"], [
            "Luke 21.5-38",
            # The Song as the print numbers it (p486.073).
            "Song of Solomon 1.1-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
            "Zechariah 2.10-13", "Malachi 3.1-2",
            "2 Corinthians 6.16-7.1", "Luke 1.26-38",
            "Isaiah 66.1-24", "Colossians 2.8-3.17",
            "Matthew 22.34-23.39"])
        self.assertEqual((res["Source"], res["Confidence"]),
                         ("generative-composite", "inferred-rule"))
        self.assertIn("IR-5", res["Note"])

    def test_the_sundays_readings_are_those_of_the_sunday_in_another_year(self):
        # Sixth Sunday of Great Lent 2022 (April 3): Gospel, then the three.
        sunday = _served("2022-04-03")["ReadingsList"]
        got = _served("2019-04-07")["ReadingsList"]
        self.assertEqual([got[0]] + got[8:], sunday)

    def test_twenty_days_to_2532(self):
        days = [y for y in range(2001, 2533)
                if (datetime.date(y, 4, 7) - engine.calculate_gregorian_easter(y)).days == -14]
        self.assertEqual(len(days), 20)
        for y in days:
            res = engine._compute_lectionary(datetime.date(y, 4, 7))
            self.assertEqual(res["Confidence"], "inferred-rule", y)
            self.assertEqual(len(res["ReadingsList"]), 11, y)


class TestPresentationWithTheSundaysReadings(unittest.TestCase):
    """Inferred rule IR-10 (docs/sources/inferred-rules.md), provisional, adopted
    2026-12-13 under the maintainer's stance: "I'd rather err on the side of keeping
    readings than omitting them if it's not clear". The canon gives the Midday to the
    feast (p463.056-068), and its Sunday clause adds the Myrrhbearers' Gospel at the
    night office (p463.045-047); it never says the Sunday's own readings are dropped. So
    they are kept: the Sunday's Midday after the feast's readings. The Sunday's
    morning-office Gospel is not read: the canon's morning office reads the feast's
    evening Book and Gospel (p463.051-053), and by this rule the Sunday's gives way
    (maintainer, 2026-12-16). Narrowed to
    the Sundays on 2026-12-15. Open questions in docs/sources/unresolved-conflicts.md."""

    YEARS = _feb14_by_offset(1924, 2532)
    SECOND_SUNDAY_OF_LENT = ["Isaiah 33.2-22",
                             "St. Paul's Epistle to the Romans 12.1-13.10",
                             "Matthew 5.17-48"]

    def _check(self, iso, after):
        # The feast's readings, then the Sunday's Midday.
        res = _served(iso)
        self.assertEqual(res["ReadingsList"],
                         _as_served(FEAST_OF_THE_PRESENTATION + after), iso)
        self.assertEqual((res["Source"], res["Confidence"]),
                         ("generative-composite", "inferred-rule"), iso)
        self.assertIn("IR-10", res["Note"])
        self.assertIn("docs/sources/unresolved-conflicts.md", res["Note"])

    def test_2027_second_sunday_of_lent(self):
        # The feast's readings, then the Sunday's three Midday readings; its
        # morning-office Gospel (Luke 4.42-5.11, p467.062-066) gives way to the feast's.
        self.assertNotIn("Luke 4.42-5.11", _served("2027-02-14")["ReadingsList"])
        self._check("2027-02-14", self.SECOND_SUNDAY_OF_LENT)

    def test_the_second_sunday_of_lent_in_every_year(self):
        self.assertEqual(len(self.YEARS[-42]), 17)
        for y in self.YEARS[-42]:
            self._check(f"{y}-02-14", self.SECOND_SUNDAY_OF_LENT)

    def test_the_sundays_after_the_nativity(self):
        # Easter-63 and -56: no year in 2001-2027; the Sunday's three after the feast's.
        self.assertEqual(len(self.YEARS[-63] + self.YEARS[-56]), 41)
        self._check("2044-02-14", ["Isaiah 63.7-18",
                                       "St. Paul's Second Epistle to Timothy 3.1-12",
                                       "John 6.22-38"])
        for y in self.YEARS[-63] + self.YEARS[-56]:
            d = datetime.date(y, 2, 14)
            self._check(d.isoformat(), engine._movable_slot_readings(d))

    def test_the_addition_is_registered_against_the_source(self):
        added = source_corrections.INFERRED_RULE_ADDITIONS
        self.assertEqual(sorted(i for i, v in added.items() if v[0] == "IR-10"),
                         ["2016-02-14"])
        self.assertEqual(
            _as_served(source_corrections.apply_inferred_rule_additions(
                "2016-02-14", FEAST_OF_THE_PRESENTATION)),
            _served("2016-02-14")["ReadingsList"])


class TestPresentationOnAWeekday(unittest.TestCase):
    """The Presentation on a weekday with readings of its own is the feast alone
    (maintainer, 2026-12-15). The print does not say the day's readings are dropped, but
    the sources agree on the feast alone except Antelias: the Armenian Liturgical
    Companion serves the feast alone on every such date in 2001-2027 and marks the day
    "fast lifted"; sacredtradition.am serves the feast alone on every cached one; the
    Etchmiadzin Օրացոյց for 2020-02-14 prints the feast's four alone. The Antelias one
    prints the Friday's pair before the feast (2 Timothy 4.9-22, John 7.14-23,
    p464.093-p465.006), recorded as an open question in
    docs/sources/unresolved-conflicts.md."""

    def test_2020_friday(self):
        res = _served("2020-02-14")
        self.assertEqual(res["ReadingsList"], _as_served(FEAST_OF_THE_PRESENTATION))
        self.assertEqual(res["Source"], "validated-table")
        self.assertNotIn("John 7.14-23", res["ReadingsList"])

    def test_every_weekday(self):
        for y in range(1924, 2533):
            d = datetime.date(y, 2, 14)
            if d.weekday() != 6:
                self.assertEqual(engine._compute_lectionary(d)["ReadingsList"],
                                 FEAST_OF_THE_PRESENTATION, y)


class TestAnnunciationOnLazarusSaturday(unittest.TestCase):
    """Inferred rule IR-11 (docs/sources/inferred-rules.md), adopted 2026-12-13 under the
    same stance as IR-10 and kept by default since 2026-12-22. On Lazarus Saturday the canon reads the
    day's Book and Gospel first (p487.017-028) and gives the Midday to the feast
    (p487.005-006); it never says the Saturday's Midday readings are dropped. So they are
    read after the Annunciation's seven, as the Armenian Liturgical Companion has
    2001-04-07. On a Lenten weekday the Annunciation is read alone (maintainer,
    2026-12-15). Open questions in docs/sources/unresolved-conflicts.md."""

    PROPER = list(engine._ANNUNCIATION_PROPER)

    def test_2001_lazarus_saturday(self):
        res = _served("2001-04-07")
        self.assertEqual(res["ReadingsList"],
                         # 1 Thessalonians as the print numbers it (p471.012).
                         ["Wisdom 10.9-20", "1 Thessalonians 4.12-17", "John 11.1-54"]
                         + _as_served(self.PROPER, "2001-04-07")
                         + ["Proverbs 14.27-35", "John 11.55-12.11"])
        self.assertEqual((res["Source"], res["Confidence"]),
                         ("generative-composite", "inferred-rule"))
        self.assertIn("IR-11", res["Note"])

    def test_lenten_weekdays_are_the_feast_alone(self):
        # Etchmiadzin 2025-04-07 and the Companion (every such date in 2001-2027, "fast
        # lifted") read the feast alone; Antelias 2022 and 2025 print the day's two first.
        for iso in ("2022-04-07", "2025-04-07"):
            self.assertEqual(_served(iso)["ReadingsList"], _as_served(self.PROPER, iso), iso)

    def test_the_addition_is_registered_against_the_source(self):
        added = source_corrections.INFERRED_RULE_ADDITIONS
        self.assertEqual(sorted(i for i, v in added.items() if v[0] == "IR-11"),
                         ["2001-04-07"])
        self.assertEqual(_served("2001-04-07")["ReadingsList"][-2:],
                         list(added["2001-04-07"][2]))


class TestInferredRuleDaysSayWhichRule(unittest.TestCase):
    """A day that rests on an adopted inferred rule is labelled ``inferred-rule`` and its
    Note names the rule and the register. Counts are over 2001-2532. The tiers label IR-1,
    IR-3, IR-4 (January 13), IR-5, IR-7, IR-10 and IR-11; the joined-day post-pass
    (engine._serve_joined_days) labels IR-4 (January 11; January 12 has no day in
    2001-2532), IR-23 and IR-24. IR-34 labels no day here: its 24 are past 2532
    (tests/test_second_volume_row.py, TestTheBorrowedWinterWeekday)."""

    # IR-1 has sixteen days in all; five fall in the months this scan visits (the summer).
    EXPECTED = {"IR-1": 5, "IR-3": 156, "IR-4": 7, "IR-5": 20, "IR-7": 26, "IR-10": 50,
                "IR-11": 22}
    # The post-pass's: IR-4 on January 11 in type Ա (2285, 2353, 2437, 2505), IR-23 on the
    # First Sunday after the octave on the Barekendan of the Catechumens, IR-24 on every day
    # that names Gordius after another canon (January, July, August).
    EXPECTED_JOINED = {"IR-4": 4, "IR-23": 110, "IR-24": 532}

    def _count(self, compute, keep):
        import re
        counts = {}
        d, end = datetime.date(2001, 1, 1), datetime.date(2532, 12, 31)
        while d <= end:
            if keep(d):
                res = compute(d)
                if res.get("Confidence") == "inferred-rule":
                    self.assertIn("docs/sources/inferred-rules.md", res["Note"], d)
                    rule = re.search(r"inferred rule (IR-\d+)", res["Note"]).group(1)
                    counts[rule] = counts.get(rule, 0) + 1
            d += datetime.timedelta(days=1)
        return counts

    def test_counts_and_notes(self):
        # Only the days these rules can reach: Jan 13, Feb 14, Apr 7 and the summer.
        self.assertEqual(self._count(
            engine._compute_lectionary,
            lambda d: (d.month, d.day) in ((1, 13), (2, 14), (4, 7))
            or d.month in (7, 8)), self.EXPECTED)

    def test_the_joined_days_counts_and_notes(self):
        # The served day less the tier's: what the post-pass labels, in its windows (below).
        def joined(d):
            res = engine.compute_armenian_lectionary(d)
            tier = engine._compute_lectionary(d)
            return res if res.get("Note") != tier.get("Note") else {}
        self.assertEqual(self._count(joined, _in_joined_day_windows), self.EXPECTED_JOINED)

    def test_no_other_day_in_the_served_range_is_so_labelled(self):
        got = [d.isoformat() for d in _days()
               if engine.compute_armenian_lectionary(d).get("Confidence") == "inferred-rule"]
        self.assertEqual(got, [
            "2001-01-22", "2001-04-07", "2002-01-20", "2002-07-29", "2003-01-21",
            "2004-01-22", "2005-01-16", "2005-07-28", "2006-01-23", "2007-01-22",
            "2008-01-13", "2008-07-28", "2009-01-22", "2010-02-14", "2010-08-02",
            "2010-08-06", "2011-01-24", "2012-01-23", "2013-01-20", "2013-07-29",
            "2014-01-21", "2015-01-22", "2015-08-05", "2015-08-07", "2016-01-17",
            "2016-02-14", "2016-07-28", "2017-01-23", "2018-07-30", "2019-01-21",
            "2019-04-07", "2020-01-21", "2021-02-14", "2021-08-02", "2021-08-06",
            "2022-01-24", "2023-01-23", "2024-07-29", "2025-01-21", "2026-01-22",
            "2026-08-05", "2026-08-07", "2027-01-17", "2027-02-14", "2027-07-29"])


# Where the joined days of engine._serve_joined_days fall: January 11 and 12 (IR-4), January 14-20
# (IR-23), January 21-24 and July 26 to August 2 (IR-24). Windows with a margin.
_JOINED_DAY_WINDOWS = ((1, 10, 31), (7, 20, 31), (8, 1, 10))


def _in_joined_day_windows(d):
    return any(m == d.month and a <= d.day <= b for m, a, b in _JOINED_DAY_WINDOWS)


def _rule_days(predicate, first=1924, last=2532):
    """The served days of ``first``-``last`` in the joined-day windows whose ObservanceIds
    meet ``predicate``."""
    out = []
    for y in range(first, last + 1):
        for m, a, b in _JOINED_DAY_WINDOWS:
            for day in range(a, b + 1):
                res = engine.compute_armenian_lectionary(datetime.date(y, m, day))
                if predicate(res["ObservanceIds"]):
                    out.append(res)
    return out


class TestTheSixthDayOnTheBarekendanReadsBothSets(unittest.TestCase):
    """Inferred rule IR-4 (iii), widened on 2026-12-23 to January 11 in type Ա: section Ա
    names the Barekendan of the Catechumens and the sixth day of the octave on the Sunday
    (p557.008-010) and gives no order of readings. The sixth day's three (p459.020-031),
    then the Barekendan's three (p462.038-049), as on January 13 in type Գ."""

    SIXTH = ["John 1.29-34", "1 Thessalonians 4.12-17", "John 11.1-46"]
    BAREKENDAN = ["Isaiah 61.10-62.9", "2 Timothy 2.15-26", "John 6.15-21"]

    def test_the_four_days(self):
        for y in (2285, 2353, 2437, 2505):
            res = engine.compute_armenian_lectionary(datetime.date(y, 1, 11))
            self.assertEqual(res["ReadingsList"], self.SIXTH + self.BAREKENDAN, y)
            self.assertEqual((res["Source"], res["Confidence"]),
                             ("generative-composite", "inferred-rule"), y)
            self.assertIn("inferred rule IR-4", res["Note"])
            self.assertEqual([(g["id"], [r["index"] for r in readings_of(g)])
                              for g in res["Services"]],
                             [("morning", [0]), ("midday", [1, 2, 3, 4, 5])], y)

    def test_every_other_january_11_is_the_sixth_day_alone(self):
        for y in range(1924, 2533):
            res = engine.compute_armenian_lectionary(datetime.date(y, 1, 11))
            if y in (2285, 2353, 2437, 2505):
                continue
            self.assertEqual(res["ReadingsList"][:3], self.SIXTH, y)
            self.assertNotEqual(res.get("Confidence"), "inferred-rule", y)


class TestTheSeventhDayOnTheBarekendanReadsBothSets(unittest.TestCase):
    """Inferred rule IR-4 (iii), widened on 2026-12-30 to January 12 in type Բ: section Բ
    names the Barekendan of the Catechumens and the seventh day of the octave on the Sunday
    (p560.026-028), as Ա names the sixth on January 11, and gives no order of readings. The
    seventh day's three (p459.032-043), then the Barekendan's three (p462.038-049). No day
    in 1924-2532; the first two are 2600-01-12 and 2972-01-12."""

    SEVENTH = ["John 1.35-51", "Romans 1.1-7", "Luke 2.1-7"]
    BAREKENDAN = TestTheSixthDayOnTheBarekendanReadsBothSets.BAREKENDAN

    def test_the_first_two_days(self):
        for y in (2600, 2972):
            res = engine.compute_armenian_lectionary(datetime.date(y, 1, 12))
            self.assertEqual(res["ObservanceIds"],
                             ["eve_of_fast_of_catechumens", "seventh_day_of_nativity"], y)
            self.assertEqual(res["ReadingsList"], self.SEVENTH + self.BAREKENDAN, y)
            self.assertEqual((res["Source"], res["Confidence"]),
                             ("generative-composite", "inferred-rule"), y)
            self.assertIn("inferred rule IR-4", res["Note"])
            self.assertIn("seventh day of the Nativity octave (Jan 12)", res["Note"])
            self.assertEqual([(g["id"], [r["index"] for r in readings_of(g)])
                              for g in res["Services"]],
                             [("morning", [0]), ("midday", [1, 2, 3, 4, 5])], y)
            self.assertEqual(res["Basis"][0]["case"], "IR-4.seventh-day-on-barekendan", y)
            self.assertEqual(res["Basis"][0]["lines"], ["p560.026-028"], y)

    def test_every_january_12_in_the_range_is_the_seventh_day_alone(self):
        for y in range(1924, 2533):
            res = engine.compute_armenian_lectionary(datetime.date(y, 1, 12))
            self.assertEqual(res["ReadingsList"][:3], self.SEVENTH, y)
            self.assertNotEqual(res.get("Confidence"), "inferred-rule", y)
            self.assertNotIn("eve_of_fast_of_catechumens", res["ObservanceIds"], y)


class TestTheFirstSundayOnTheBarekendanReadsBothMiddays(unittest.TestCase):
    """Inferred rule IR-23 (adopted 2026-12-23). In types Դ to Ժ the First Sunday after the
    octave (p459.077-090) falls on the Barekendan Sunday of the Catechumens (p462.038-049);
    the print gives both propers and no rule. The First Sunday's morning Gospel and Midday,
    then the Barekendan's Midday."""

    FIRST = ["Luke 4.14-30", "Isaiah 54.1-13", "1 Timothy 1.1-11", "John 2.1-11"]
    BAREKENDAN = ["Isaiah 61.10-62.9", "2 Timothy 2.15-26", "John 6.15-21"]
    IDS = ["first_sunday_after_nativity", "eve_of_fast_of_catechumens"]

    def test_every_such_day(self):
        days = _rule_days(lambda ids: ids == self.IDS)
        self.assertEqual(len(days), 126)
        self.assertEqual([r["Date"] for r in days if "2001" <= r["Date"][:4] <= "2027"],
                         ["2002-01-20", "2005-01-16", "2013-01-20", "2016-01-17",
                          "2027-01-17"])
        for res in days:
            self.assertEqual(res["ReadingsList"], self.FIRST + self.BAREKENDAN, res["Date"])
            self.assertEqual((res["Source"], res["Confidence"]),
                             ("generative-composite", "inferred-rule"), res["Date"])
            self.assertIn("inferred rule IR-23", res["Note"])
            self.assertEqual([(g["id"], [r["index"] for r in readings_of(g)])
                              for g in res["Services"]],
                             [("morning", [0]), ("midday", [1, 2, 3, 4, 5, 6])])

    def test_the_first_sunday_alone_is_unchanged(self):
        res = _served("2026-01-18")
        self.assertEqual(res["ReadingsList"], self.FIRST)
        self.assertEqual(res["Source"], "validated-table")

    def test_the_additions_are_registered_against_the_source(self):
        added = source_corrections.INFERRED_RULE_ADDITIONS
        self.assertEqual(sorted(i for i, v in added.items() if v[0] == "IR-23"),
                         ["2002-01-20", "2005-01-16", "2013-01-20", "2016-01-17"])

    @requires_reference_cache
    def test_the_source_has_the_mix(self):
        for iso in ("2002-01-20", "2005-01-16", "2013-01-20", "2016-01-17"):
            source = _raw_source(iso)["readings"]
            self.assertEqual(_as_served(source), ["Luke 4.14-30"] + self.BAREKENDAN, iso)
            self.assertEqual(_served(iso)["ReadingsList"], _as_served(
                source_corrections.apply_inferred_rule_additions(iso, source), iso), iso)


class TestGordiusIsReadAfterTheFirstCanon(unittest.TestCase):
    """Inferred rule IR-24 (adopted 2026-12-23). Sts. Gordius, Polyeuctus and Grigoris are
    always named after another canon (Cyricus and Julitta, or Vahan of Goghtn), and their
    canon is a Midday alone (p461.084-093). The first-named canon's readings, then their
    four; on the days that name Vahan as well, Vahan's set is not added."""

    GORDIUS = ["Wisdom 2.23-3.8", "Isaiah 16.9-12", "2 Corinthians 5.1-5", "Luke 21.12-19"]
    CYRICUS = ["Proverbs 14.1-6", "Zechariah 8.4-5", "Isaiah 60.8-9", "Hebrews 2.14-18",
               "Luke 9.44-48"]
    VAHAN = ["Proverbs 7.1-7", "Ezekiel 12.17-19", "Romans 8.12-27", "Luke 9.23-27"]

    @classmethod
    def setUpClass(cls):
        cls.days = _rule_days(lambda ids: engine._GORDIUS in ids)

    def test_every_day_that_names_them(self):
        heads = {}
        for res in self.days:
            ids = res["ObservanceIds"]
            self.assertNotEqual(ids[0], engine._GORDIUS, res["Date"])
            head = self.CYRICUS if ids[0] == "cyricus_and_his_mother" else self.VAHAN
            self.assertEqual(ids[0] in ("cyricus_and_his_mother", "vahan_of_goghtn"), True)
            self.assertEqual(res["ReadingsList"], head + self.GORDIUS, res["Date"])
            self.assertEqual((res["Source"], res["Confidence"]),
                             ("generative-composite", "inferred-rule"), res["Date"])
            self.assertIn("inferred rule IR-24", res["Note"])
            # All at Midday, by the print's rubrics, and Isaiah 16.9-12 aligned.
            self.assertEqual([(g["id"], [r["index"] for r in readings_of(g)])
                              for g in res["Services"]],
                             [("midday", list(range(len(head) + 4)))], res["Date"])
            self.assertTrue(all(r["alignment"] for r in res["ReadingsRefs"]), res["Date"])
            heads[ids[0]] = heads.get(ids[0], 0) + 1
        self.assertEqual(heads, {"cyricus_and_his_mother": 556, "vahan_of_goghtn": 53})
        self.assertEqual(sum(1 for r in self.days if "2001" <= r["Date"][:4] <= "2027"), 27)

    def test_the_three_canon_days_do_not_add_vahans_set(self):
        three = [r for r in self.days if len(r["ObservanceIds"]) == 3]
        self.assertEqual(len(three), 22)
        for res in three:
            self.assertEqual(res["ReadingsList"], self.CYRICUS + self.GORDIUS, res["Date"])

    def test_isaiah_16_is_served_on_their_days_only(self):
        for res in self.days:
            self.assertIn("Isaiah 16.9-12", res["ReadingsList"])
        self.assertNotIn("Isaiah 16.9-12", _served("2026-01-21")["ReadingsList"])

    def test_the_additions_are_registered_against_the_source(self):
        added = source_corrections.INFERRED_RULE_ADDITIONS
        cached = sorted(r["Date"] for r in self.days if "2001" <= r["Date"][:4] <= "2026")
        self.assertEqual(sorted(i for i, v in added.items() if v[0] == "IR-24"), cached)
        self.assertEqual(len(cached), 26)

    @requires_reference_cache
    def test_the_source_has_the_first_canon_alone(self):
        for res in self.days:
            iso = res["Date"]
            if not "2001" <= iso[:4] <= "2026":
                continue
            source = _raw_source(iso)["readings"]
            self.assertFalse(set(_as_served(source)) & set(self.GORDIUS), iso)
            self.assertEqual(res["ReadingsList"], _as_served(
                source_corrections.apply_inferred_rule_additions(iso, source), iso), iso)


class TestPackedDaysAreNamedByTheYearsSecondVolumeRow(unittest.TestCase):
    """A validated saint-day keeps the table's readings and is named as the Second Volume
    row for the year's own type names it (verification-verify-second-volume.md, 6.5)."""

    VAHAN, EUGENIA = "vahan_of_goghtn", "eugenia_the_virgin_and_family"
    CYRICUS, GORDIUS = "cyricus_and_his_mother", "gordius_polyeuctus_and_grigoris"
    ATHANASIUS, THEOLOGIAN = "fathers_athanasius_and_cyril", "gregory_the_theologian"

    def _ids(self, iso):
        return [i for i in _served(iso)["ObservanceIds"]
                if engine.packed_pool(i) is not None]

    def test_the_four_days(self):
        # Ն p603.046-047; Կ p588.039-042 (twice); Ի p580.051-052.
        self.assertEqual(self._ids("2009-01-26"), [self.VAHAN, self.EUGENIA])
        self.assertEqual(self._ids("2015-01-22"), [self.CYRICUS, self.VAHAN, self.GORDIUS])
        self.assertEqual(self._ids("2026-01-22"), [self.CYRICUS, self.VAHAN, self.GORDIUS])
        self.assertEqual(self._ids("2018-07-28"), [self.ATHANASIUS, self.THEOLOGIAN])

    def test_the_readings_are_the_head_canons_and_the_tier_is_unchanged(self):
        for iso, head in (("2009-01-26", "Proverbs 7.1-7"), ("2015-01-22", "Proverbs 14.1-6"),
                          ("2018-07-28", "Proverbs 11.2-11")):
            # The tier's answer, before the overlays. On 2015-01-22 the served day also
            # reads Gordius's four after Cyricus's five (IR-24, TestGordiusIsRead...).
            tier = engine._compute_lectionary(datetime.date.fromisoformat(iso))
            self.assertEqual(tier["Source"], "validated-table", iso)
            self.assertEqual(_served(iso)["ReadingsList"][0], head, iso)

    def test_2024_01_18_is_anton_alone(self):
        # Inferred rule IR-1 (b): Tryphon keeps his own day, August 1.
        self.assertEqual(self._ids("2024-01-18"), ["hermit_st_anton"])
        self.assertEqual(self._ids("2024-08-01"), ["hermit_sts_tryphon_barsauma"])

    def test_2022_02_15_names_the_atomians_and_the_sukiasians(self):
        self.assertEqual(_served("2022-02-15")["ObservanceIds"], ["atom", "sukiasian"])

    def test_a_row_with_another_head_or_other_readings_changes_nothing(self):
        f = engine._named_by_second_volume_row
        d = datetime.date(2015, 1, 22)
        label = engine._TABLES["PnSaintMD"]["cyricus_and_his:01-22"]["feast"]
        self.assertEqual(f(label, d, ["Genesis 1.1-5"]), label)
        self.assertEqual(f("St. Vahan of Goghtn", d, engine._cycle_saint(d)[3]),
                         "St. Vahan of Goghtn")
        self.assertEqual(f("Wednesday Fast", d, []), "Wednesday Fast")

    def test_a_row_that_names_fewer_canons_withdraws_nothing(self):
        # Withdrawing a companion is _drop_owned_companions' decision, which checks that
        # the canon really has a day of its own that year.
        d = datetime.date(2024, 1, 18)
        row = engine._cycle_saint(d)
        self.assertEqual(row[2], "St. Anthony the Hermit")
        both = engine._TABLES["PnSaintMD"]["hermits_saints_anton:01-18"]["feast"]
        self.assertEqual(len(engine._pool_components(both)), 2)
        self.assertEqual(engine._named_by_second_volume_row(both, d, row[3]), both)

    def test_no_day_to_2532_loses_a_canon_by_the_row(self):
        for d in _days(2001, 2532):
            if d.weekday() not in (0, 1, 3, 5):
                continue
            ks, key, entry = engine._lookup(d)
            if entry is None or not entry["readings"]:
                continue
            stored = {s for _t, s in engine._pool_components(entry["feast"] or "")}
            if not stored:
                continue
            named = engine._named_by_second_volume_row(entry["feast"], d, entry["readings"])
            self.assertLessEqual(stored, {s for _t, s in engine._pool_components(named)},
                                 d.isoformat())

    @requires_reference_cache
    def test_every_cached_day_with_a_row_names_the_canons_the_source_names(self):
        from armenian_lectionary.observance_name import ObservanceName
        checked = 0
        for d in _days(2001, 2026):
            row = engine._cycle_saint(d)
            if row is None:
                continue
            res = engine._compute_lectionary(d)
            if res["Source"] != "validated-table":
                continue
            pool = lambda text: [sid for _t, sid in engine._pool_components(text)]
            site = reference_day(d.isoformat())["feast"]
            served = engine.compute_armenian_lectionary(d)["Liturgical Day"]
            self.assertEqual(pool(served), pool(site), d.isoformat())
            checked += 1
        # 284 since Sahak's January 31 row in section Ն (p603.064-066), on 2004 and 2009.
        self.assertEqual(checked, 284)


class TestDavidAndJamesReadEzekiel34From23(unittest.TestCase):
    """First Volume p548.040-042: «Եզեկ. ԼԳ. 23. Այսպէս ասէ տէր. վ. 27. ՚ի
    ծառայեցուցչաց իւրեանց». The chapter is misprinted ԼԳ for ԼԴ; the explicit closes
    Ezekiel 34.27. Both Օրացոյցներ list 34.23-27. Decided 2026-12-10."""

    def test_no_day_serves_34_20(self):
        for d in _days():
            if d.month == 12:
                self.assertNotIn("Ezekiel 34.20-27",
                                 engine._compute_lectionary(d)["ReadingsList"], d)

    def test_the_canon(self):
        self.assertEqual(_served("2001-12-24")["ReadingsList"],
                         ["2 Samuel 5.1-10", "1 Kings 2.1-11", "Ezekiel 34.23-27",
                          "James 1.1-12", "Matthew 22.41-46"])

    @requires_reference_cache
    def test_the_source_has_34_20(self):
        self.assertIn("Ezekiel 34.20-27", _raw_source("2001-12-24")["readings"])


class TestJamesAndSimonReadTheTuesdayOfStJamessFast(unittest.TestCase):
    """Second Volume p567.068-071 (and p583.018, p598.023, p613.042, p631.043): «Զգիրք և
    զաւետարանն սուրբ Յակոբայ պահոց երեքշաբաթի աւուրն կարդա». The Tuesday of the
    Nisibis fast is Cornelius and Simeon (p546.037). Antelias Օրացոյց 2023-09-02.
    Decided 2026-12-10."""

    TUESDAY = ["Wisdom 1.1-7", "Jeremiah 16.16-21", "Acts of the Apostles 1.12-14",
               "Mark 6.6-13"]

    def test_the_split_days(self):
        # 2028 is past the reference cache: the table serves it by replaying the
        # coordinate the three cached years corrected.
        for iso in ("2006-09-02", "2017-09-02", "2023-09-02", "2028-09-02"):
            res = _served(iso)
            self.assertEqual(res["Liturgical Day"], "Holy Apostles James and Simon", iso)
            self.assertEqual(res["ReadingsList"], _as_served(self.TUESDAY), iso)
            self.assertEqual(res["Source"], "validated-table", iso)

    def test_the_tuesday_itself(self):
        self.assertEqual(_served("2020-12-08")["ReadingsList"], _as_served(self.TUESDAY))

    def test_thomass_canon_is_not_read_without_thomas(self):
        for d in _days():
            if (d.month, d.day) == (9, 2):
                res = engine._compute_lectionary(d)
                if "Thomas" not in res["Liturgical Day"]:
                    self.assertNotIn("John 20.24-31", res["ReadingsList"], d)

    @requires_reference_cache
    def test_the_source_has_thomass_canon(self):
        self.assertEqual(_raw_source("2023-09-02")["readings"][-1], "John 20.24-31")


class TestAbgarsMovedTuesdayReadsTheodosiussBookAndGospel(unittest.TestCase):
    """Second Volume: where 14 sections move Abgar from his Saturday (p547.065) to a
    Tuesday, his row adds «Գիրք և աւետարան Թէոդոսինն են», "the Book and Gospel are
    Theodosius's" (p612.009 and variants). Theodosius's canon (p461.017-031) ends Isaiah
    at 45:2 (p461.026), Abgar's at 45:3 (p547.074). The psalm, which the rubric does not
    name, stays Abgar's (p547.070). The six sections that move him without the rubric and
    his own Saturdays read his own canon. Decided 2026-12-30: printed, no inferred rule."""

    THEODOSIUS = ["Wisdom 6.2-10", "Isaiah 45.1-2", "1 Timothy 2.1-7", "Luke 7.1-10"]
    ABGAR = ["Wisdom 6.2-10", "Isaiah 45.1-3", "1 Timothy 2.1-7", "Luke 7.1-10"]
    THEODOSIUS_LINES = ["p461.023-024", "p461.025-026", "p461.027-028", "p461.030-031"]
    # Gregorian Easter of the section -> (letter, Abgar's date, the rubric's lines).
    RUBRIC = {
        "04-02": ("Լ", "12-05", ("p583.078",)),
        "04-03": ("Խ", "12-06", ("p586.013", "p586.014")),
        "04-04": ("Ծ", "12-21", ("p588.011",)),
        "04-08": ("Ղ", "12-04", ("p596.082",)),
        "04-10": ("Մ", "12-06", ("p601.009",)),
        "04-11": ("Յ", "12-21", ("p603.009",)),
        "04-15": ("Չ", "12-04", ("p612.009",)),
        "04-16": ("Պ", "12-05", ("p614.018", "p614.019")),
        "04-17": ("Ջ", "12-06", ("p616.071",)),
        "04-18": ("Ռ", "12-21", ("p618.081",)),
        "04-22": ("Ր", "12-04", ("p629.055",)),
        "04-23": ("Ց", "12-05", ("p632.017",)),
        "04-24": ("Ւ", "12-06", ("p634.083",)),
        "04-25": ("Փ", "12-21", ("p637.051",)),
    }

    @classmethod
    def setUpClass(cls):
        # Every day of December 1-25 in 1924-2532 that serves Abgar alone.
        cls.days = {}
        for year in range(1924, 2533):
            for day in range(1, 26):
                d = datetime.date(year, 12, day)
                res = engine.compute_armenian_lectionary(d)
                if res["ObservanceIds"] == ["abgar_the_witness_and_king"]:
                    cls.days[d] = res

    def test_the_rubric_days_read_theodosiuss_book_and_gospel(self):
        n = 0
        for d, res in self.days.items():
            easter = engine._year_type(d.year)[0]
            if easter not in self.RUBRIC:
                continue
            letter, md, rubric = self.RUBRIC[easter]
            if f"{d.month:02d}-{d.day:02d}" != md:
                continue
            n += 1
            with self.subTest(date=d.isoformat(), section=letter):
                self.assertEqual(d.weekday(), 1)
                self.assertEqual(res["ReadingsList"], self.THEODOSIUS)
                self.assertEqual(res["Source"], "validated-table")
                self.assertEqual(res["Basis"], [])
                items = [it for g in res["Services"] for it in g["items"]]
                readings = [it for it in items if it["type"] == "reading"]
                self.assertEqual([it["lines"][0] for it in readings], self.THEODOSIUS_LINES)
                psalm = [it for it in items if it["type"] == "psalm"]
                self.assertEqual([it["lines"][0] for it in psalm], ["p547.070"])
                for it in items:
                    self.assertEqual(it["status"], "printed")
                    self.assertTrue(set(rubric) <= set(it["lines"]), it)
        self.assertEqual(n, 244)

    def test_every_other_abgar_day_reads_his_own(self):
        """His Saturdays (262 days in 1924-2532), and the Tuesdays of Դ, Ե, Զ, Է, Ի and Ճ,
        which print no rubric (103)."""
        n = collections.Counter()
        for d, res in self.days.items():
            if engine._second_volume_reads(d) is not None:
                continue
            n[d.weekday()] += 1
            self.assertEqual(res["ReadingsList"], self.ABGAR, d)
            psalm = [it for g in res["Services"] for it in g["items"] if it["type"] == "psalm"]
            self.assertEqual(psalm[0]["lines"][0], "p547.070", d)
            self.assertEqual(engine._proper_ids(d, res["ObservanceIds"]),
                             res["ObservanceIds"], d)
        self.assertEqual(dict(n), {5: 262, 1: 103})

    def test_the_laydown_rows_that_read_it_are_the_rubric_rows(self):
        reads = {}
        for easter in sorted({engine._year_type(y)[0] for y in range(1924, 2533)}):
            for d, res in self.days.items():
                if engine._year_type(d.year)[0] == easter and engine._second_volume_reads(d):
                    reads[easter] = (f"{d.month:02d}-{d.day:02d}",
                                     engine._second_volume_reads(d))
        self.assertEqual({e: md for e, (md, _r) in reads.items()},
                         {e: md for e, (_l, md, _r) in self.RUBRIC.items()})
        for _md, (canons, read) in reads.values():
            self.assertEqual((canons, read),
                             (["abgar_the_witness_and_king"], "theodosius_and_the_children"))

    def test_the_cached_days_are_registered_against_the_source(self):
        """``source_corrections.SECOND_VOLUME_READS_DAYS`` is exactly the cached days the
        rubric reaches, each with its section."""
        cached = {d.isoformat(): self.RUBRIC[engine._year_type(d.year)[0]][0]
                  for d, res in self.days.items()
                  if engine.REFERENCE_MIN_YEAR <= d.year <= 2026
                  and engine._proper_ids(d, res["ObservanceIds"])
                  != res["ObservanceIds"]}
        self.assertEqual(cached, source_corrections.SECOND_VOLUME_READS_DAYS)
        self.assertEqual(
            source_corrections.apply_second_volume_reads(
                "2021-12-21", list(source_corrections.ABGAR_READINGS)),
            list(source_corrections.THEODOSIUS_READINGS))
        self.assertEqual(
            source_corrections.apply_second_volume_reads(
                "2020-12-19", list(source_corrections.ABGAR_READINGS)),
            list(source_corrections.ABGAR_READINGS))

    def test_the_see_keeps_them_where_its_calendar_is_silent(self):
        """Etchmiadzin's held 2017 and 2022 print no readings on the day (2017-12-05, Պ;
        2022-12-06, Ջ), so ``see=etchmiadzin`` serves the default there, and in the 14 years
        projected from 2022; the other days fall in year types with no held edition that
        prints readings (2017 prints none, so it is never projected)."""
        for iso, edition in (("2017-12-05", "etchmiadzin-2017"),
                             ("2022-12-06", "etchmiadzin-2022"),
                             ("1927-12-06", "etchmiadzin-2022"),
                             ("2021-12-21", None)):
            d = datetime.date.fromisoformat(iso)
            for language in ("en", "hy"):
                with self.subTest(date=iso, language=language):
                    served = engine.compute_armenian_lectionary(d, language=language,
                                                                see="etchmiadzin")
                    default = engine.compute_armenian_lectionary(d, language=language)
                    self.assertEqual(served["ReadingsList"], default["ReadingsList"])
                    if language == "en":
                        self.assertEqual(served["ReadingsList"], self.THEODOSIUS)
                    see = [b for b in served["Basis"] if b.get("kind") == "calendar"]
                    self.assertEqual([(b["edition"], b["status"]) for b in see],
                                     [(edition, "silent" if edition else "not-held")])

    @requires_reference_cache
    def test_the_source_has_abgars_canon_on_those_days(self):
        for iso in source_corrections.SECOND_VOLUME_READS_DAYS:
            source = _raw_source(iso)["readings"]
            self.assertEqual(sorted(source), sorted(source_corrections.ABGAR_READINGS), iso)
            self.assertEqual(
                _as_served(source_corrections.apply_second_volume_reads(iso, source), iso),
                _served(iso)["ReadingsList"], iso)


class TestTheMarianFeastsKeepTheDaysPairAtMidday(unittest.TestCase):
    """The canons of the Birth of the Virgin and of the Conception set the feast's four in
    the morning office (First Volume p527.071-080; p546.004-012) and close the Midday hour
    with «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" (p527.084-086;
    p546.015-017). So on a weekday the feast's four are followed by the day's own pair:
    in the Holy Cross fast (p528.007-037), and on the Wednesday and Friday of Advent and
    after the Assumption, which the print sets out week by week in the same form (the
    Friday after the Assumption p527.042-047; the Advent Friday p545.054-059; the
    Wednesday of St. James's fast p546.051-056). The Antelias and Etchmiadzin Օրացոյցներ
    that print the feast's four alone on such a Wednesday or Friday depart from the print
    (docs/verification/oratsoyts.md 5.4); inferred rule IR-8, which followed them, was
    withdrawn on 2026-12-11, and inferred rule IR-19, which read the Conception alone on a
    Wednesday, on 2026-12-27."""

    CONCEPTION = ["Song of Solomon 6.3-8", "Malachi 3.1-2",
                  "St. Paul's Epistle to the Galatians 3.24-29", "Luke 1.39-56"]
    BIRTH = ["Proverbs 31.29-31", "Isaiah 61.9",
             "St. Paul's Epistle to the Galatians 3.24-29", "Matthew 1.1-17"]
    # 2 Thessalonians as the print numbers it (p546.053; the source's is 2.1-17).
    ADVENT_WEDNESDAY = ["St. Paul's Second Epistle to the Thessalonians 2.1-16",
                        "Luke 14.25-27"]
    ADVENT_FRIDAY = ["St. Paul's First Epistle to the Thessalonians 5.12-28", "Luke 14.1-11"]
    AFTER_ASSUMPTION_FRIDAY = ["St. Paul's Second Epistle to the Corinthians 1.23-2.11",
                               "Mark 6.1-6"]

    def _check(self, iso, feast, pair):
        res = _served(iso)
        self.assertEqual(res["ReadingsList"], _as_served(feast + pair, iso), iso)
        self.assertEqual(res["Source"], "validated-composite", iso)
        self.assertNotEqual(res.get("Confidence"), "inferred-rule", iso)

    def test_the_conception_on_a_wednesday_of_st_jamess_fast(self):
        for iso in ("2009-12-09", "2015-12-09", "2020-12-09", "2026-12-09"):
            self._check(iso, self.CONCEPTION, self.ADVENT_WEDNESDAY)

    def test_the_conception_on_an_advent_friday(self):
        for iso in ("2005-12-09", "2011-12-09", "2016-12-09", "2022-12-09"):
            self._check(iso, self.CONCEPTION, self.ADVENT_FRIDAY)

    def test_the_birth_of_the_virgin_on_a_friday_after_the_assumption(self):
        for iso in ("2006-09-08", "2017-09-08", "2023-09-08"):
            self._check(iso, self.BIRTH, self.AFTER_ASSUMPTION_FRIDAY)

    def test_the_birth_of_the_virgin_in_the_holy_cross_fast(self):
        # 2020-09-08, a Tuesday of the Holy Cross fast: 2 Corinthians 8.16-24, Mark 8.10-21.
        self._check("2020-09-08", self.BIRTH, [
            "St. Paul's Second Epistle to the Corinthians 8.16-24", "Mark 8.10-21"])

    def test_on_a_sunday_the_sundays_three_follow(self):
        for iso in ("2001-12-09", "2007-12-09", "2012-12-09", "2018-12-09"):
            res = _served(iso)
            self.assertEqual(res["ReadingsList"][:4], _as_served(self.CONCEPTION), iso)
            self.assertEqual(len(res["ReadingsList"]), 7, iso)
        for iso in ("2002-09-08", "2013-09-08", "2019-09-08", "2024-09-08"):
            self.assertEqual(_served(iso)["ReadingsList"], _as_served(self.BIRTH + [
                # Isaiah as the print numbers it (p527.055; the source's is 13.2-11).
                "Isaiah 13.1-11", "St. Paul's Second Epistle to the Corinthians 7.4-16",
                "Mark 7.31-37"], iso), iso)


if __name__ == "__main__":
    unittest.main()
