"""The Sunday morning office's Myrrhbearers' and Healing Gospels (#85, #128).

``docs/sources/office-gospels.tsv`` is the register and
``armenian_lectionary/data/office_gospels.json`` its projection
(``python -m dev.print_pass.office_gospels``). The engine serves them in a top-level
``OfficeGospels`` and, in the Sunday ``morning`` group, items of type ``office_gospel``:
the Myrrhbearers' Gospel first, the Healing Gospel last.

``TestTheRegister`` needs nothing. ``TestEverySunday`` sweeps every Sunday of 1924-2532 once,
with the data and without it, and every day of 2001-2027 the same way; it is the only class
that sweeps. ``TestTheDays`` pins one date of each form and kind of Sunday.

The register's other two rows, the Rest hour's Gospel and the Liturgy's Last Gospel, are
read on every day they apply, whatever the weekday: ``tests/test_every_day_gospels.py``.
Here a Sunday's office Gospels are its ``myrrhbearers`` and ``healing`` entries
(``sunday_gospels``), and ``strip`` leaves the other two in place.
"""
import copy
import datetime
import functools
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary import office_gospels as og  # noqa: E402
from armenian_lectionary.office_gospels import (  # noqa: E402
    OFFICE_GOSPELS_PATH, OfficeGospels)
from dev.print_pass import office_gospels as register  # noqa: E402

FIRST, LAST = 1924, 2532
# The kinds the Sunday morning office reads; the register's others are every day's.
SUNDAY_KINDS = ("myrrhbearers", "healing")
# The key, Mode.Number % 4 (IR-29 for the Myrrhbearers'; printed for the Healing).
EVANGELIST = {1: "john", 2: "luke", 3: "mark", 0: "matthew"}

# (kind, season, extent, evangelist) -> Sundays, 1924-2532 and 2001-2027. ``season`` is the
# Myrrhbearers' form by the distance from Easter (``office_gospels.form``).
FORMS = {
    ("myrrhbearers", "whole", "whole", "john"): (5706, 252),
    ("myrrhbearers", "whole", "whole", "luke"): (5525, 245),
    ("myrrhbearers", "whole", "whole", "mark"): (5705, 253),
    ("myrrhbearers", "whole", "whole", "matthew"): (5705, 253),
    ("myrrhbearers", "burial", "burial", "john"): (609, 27),
    ("myrrhbearers", "burial", "burial", "luke"): (1218, 54),
    ("myrrhbearers", "burial", "burial", "mark"): (1218, 54),
    ("myrrhbearers", "burial", "burial", "matthew"): (609, 27),
    ("myrrhbearers", "resurrection", "resurrection", "john"): (609, 27),
    ("myrrhbearers", "resurrection", "resurrection", "luke"): (1218, 54),
    ("myrrhbearers", "resurrection", "resurrection", "mark"): (1218, 54),
    ("myrrhbearers", "resurrection", "whole", "matthew"): (1218, 54),
    ("healing", "sunday", "whole", "john"): (3809, 169),
    ("healing", "sunday", "whole", "luke"): (4168, 186),
    ("healing", "sunday", "whole", "mark"): (3739, 163),
    ("healing", "sunday", "whole", "matthew"): (3743, 168),
}
# The Myrrhbearers' Gospel by Evangelist, every form (IR-29).
EVANGELISTS = {"john": (6924, 306), "luke": (7961, 353), "mark": (8141, 361),
               "matthew": (7532, 334)}
# What a Sunday reads: both, the Myrrhbearers' only, or neither.
READS = {("healing", "myrrhbearers"): (15459, 686), ("myrrhbearers",): (15099, 668),
         (): (1218, 54)}
# The Sundays with no office Gospel: the print cites the day's Myrrhbearers' Gospel as a
# reading (Easter's John 20.1-18, p483.010-012; the Bun Barekendan's Matthew 27.57-61,
# p466.045-046, with the Presentation on it in 24 years), and each has a morning Gospel.
NONE = {"resurrection_of_our_lord": (609, 27), "eve_of_great_lent": (585, 25),
        "presentation_of_our_lord": (24, 2)}


def sunday_gospels(result):
    """The day's ``OfficeGospels`` entries of the Sunday kinds."""
    return [g for g in result["OfficeGospels"] if g["kind"] in SUNDAY_KINDS]


def office_items(result):
    """``[(group id, place in items, item)]`` for the items of type ``office_gospel`` of the
    Sunday kinds. A swept day's ``OfficeGospels`` holds the Sunday kinds only, and its
    ``AllOfficeGospels`` what the items index."""
    og_ = result.get("AllOfficeGospels", result["OfficeGospels"])
    return [(g["id"], k, it) for g in result["Services"] for k, it in enumerate(g["items"])
            if it["type"] == "office_gospel" and og_[it["index"]]["kind"] in SUNDAY_KINDS]


def strip(result):
    """``result`` without what #85/#128 add: the Sunday kinds' ``OfficeGospels`` entries and
    ``office_gospel`` items, and a group only those open. The other kinds' entries and
    items stay, renumbered."""
    og_ = result["OfficeGospels"]
    keep = [i for i, g in enumerate(og_) if g["kind"] not in SUNDAY_KINDS]
    out = {k: v for k, v in result.items() if k != "OfficeGospels"}
    out["OfficeGospels"] = [og_[i] for i in keep]
    out["Services"] = []
    for g in result["Services"]:
        items = [it if it["type"] != "office_gospel" else {**it, "index": keep.index(it["index"])}
                 for it in g["items"]
                 if it["type"] != "office_gospel" or og_[it["index"]]["kind"] not in SUNDAY_KINDS]
        if items or not g["items"]:
            out["Services"].append({**g, "items": items})
    return out


class _Without:
    """The engine with no Sunday office Gospels: what it served before #85/#128, with the
    every-day Gospels kept."""

    def __enter__(self):
        self.saved = engine._OFFICE_GOSPELS
        data = OfficeGospels.load()
        engine._OFFICE_GOSPELS = OfficeGospels({
            "gospels": data.entries, "rest_hour": data.rest_hour,
            "last_gospel": data.last_gospel})

    def __exit__(self, *exc):
        engine._OFFICE_GOSPELS = self.saved


def _sundays(first, last):
    d = datetime.date(first, 1, 1)
    d += datetime.timedelta(days=(6 - d.weekday()) % 7)
    while d.year <= last:
        yield d
        d += datetime.timedelta(days=7)


@functools.lru_cache(maxsize=None)
def _sweep():
    """Every Sunday of 1924-2532: ``{date: (result, stripped result is the one without the
    data)}``, the results trimmed to what the tests read."""
    out = {}
    for d in _sundays(FIRST, LAST):
        r = engine.compute_armenian_lectionary(d)
        with _Without():
            plain = engine.compute_armenian_lectionary(d)
        out[d] = ({**{k: r[k] for k in ("Mode", "ObservanceIds", "ReadingsRefs",
                                        "Services")}, "OfficeGospels": sunday_gospels(r),
                   "AllOfficeGospels": r["OfficeGospels"]},
                  strip(r) == strip(plain) and sunday_gospels(plain) == [])
    return out


class TestTheRegister(unittest.TestCase):

    def setUp(self):
        self.rows = register.read()

    def test_the_json_is_the_registers_projection(self):
        with open(OFFICE_GOSPELS_PATH, encoding="utf-8") as f:
            self.assertEqual(f.read(), register.render_json(register.projection(self.rows)),
                             "run python -m dev.print_pass.office_gospels")

    def test_the_register_is_consistent(self):
        self.assertEqual(register.check(self.rows), [])

    def test_the_rows(self):
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(len({r["id"] for r in self.rows}), 17)
        for r in self.rows:
            if r["kind"] not in SUNDAY_KINDS:
                continue        # tests/test_every_day_gospels.py
            with self.subTest(r["id"]):
                self.assertTrue(r["id"].startswith(f"{r['kind']}_{r['evangelist']}"))
                # Lines of the 1915 PDF: the Ժամագիրք's scans 179-452, or the Տօնացոյց's.
                for piece in r["lines"].split("; "):
                    self.assertRegex(piece, r"^p\d{3}\.\d{3}-(\d{3}\.)?\d{3}$")
                    start, end = piece.split("-")
                    if "." in end:       # a range on one page is written p304.013-047
                        self.assertNotEqual(start[:4], f"p{end[:3]}", piece)
                page = int(r["lines"][1:4])
                if r["id"] == "myrrhbearers_matthew_burial":
                    # The Ժամագիրք prints no Matthew burial: the Տօնացոյց's.
                    self.assertEqual((page, r["source"]), (466, "tonatsooyts"))
                else:
                    self.assertTrue(179 <= page <= 452, page)
                    self.assertEqual(r["source"], "zhamagirk")
                self.assertTrue(r["note"] and r["days"])

    def test_the_spans_follow_the_1915_book(self):
        # The maintainer's decision, 2026-12-27. Mark's division is printed in both 1915
        # books: the Ժամագիրք's paragraph break at p280.027/028, the Տօնացոյց's
        # p483.043-045 and p483.029-031. Matthew's burial part is IR-30.
        cites = {r["id"]: r["citation"] for r in self.rows}
        self.assertEqual(cites, {
            "myrrhbearers_matthew": "Matthew 28.1-20",
            "myrrhbearers_matthew_burial": "Matthew 27.57-61",
            "myrrhbearers_mark": "Mark 15.42-16.8",
            "myrrhbearers_mark_burial": "Mark 15.42-16.1",
            "myrrhbearers_mark_resurrection": "Mark 16.2-8",
            "myrrhbearers_luke": "Luke 23.50-24.12",
            "myrrhbearers_luke_burial": "Luke 23.50-56",
            "myrrhbearers_luke_resurrection": "Luke 24.1-12",
            "myrrhbearers_john": "John 19.38-20.18",
            "myrrhbearers_john_burial": "John 19.38-42",
            "myrrhbearers_john_resurrection": "John 20.1-18",
            "healing_matthew": "Matthew 15.21-28",
            "healing_mark": "Mark 7.31-37",
            "healing_luke": "Luke 9.37-44",       # the KJV's 9.37-43a
            "healing_john": "John 4.46-54",
            "rest_hour_john": "John 12.24-26",
            "last_gospel_john": "John 1.1-14",
        })

    def test_the_alignment_check_catches_a_wrong_range(self):
        rows = copy.deepcopy(self.rows)
        bad = next(r for r in rows if r["id"] == "healing_luke")
        bad["kjv"] = "LUK 9:37-44"
        self.assertTrue(register.check_alignment(rows))
        rows = copy.deepcopy(self.rows)
        bad = next(r for r in rows if r["id"] == "myrrhbearers_john")
        bad["ne"] = "JHN 19:38-20:19"
        self.assertTrue(register.check_alignment(rows))

    def test_the_choices(self):
        data = OfficeGospels.load()
        for form in og.LENT, og.FIFTY_DAYS:
            self.assertEqual(len(form), 2)
        for tone, ev in EVANGELIST.items():
            self.assertEqual(data.myrrhbearers["whole"][tone], f"myrrhbearers_{ev}")
            self.assertEqual(data.myrrhbearers["burial"][tone], f"myrrhbearers_{ev}_burial")
            self.assertEqual(data.healing[tone], f"healing_{ev}")
        # In the Fifty Days Matthew's is read in full (p483.014-015).
        self.assertEqual(data.myrrhbearers["resurrection"][0], "myrrhbearers_matthew")
        self.assertEqual(data.yields_to, frozenset({*register.DOMINICAL, *register.CROSS}))
        self.assertEqual(data.myrrhbearers_after, register.MYRRHBEARERS_AFTER)

    def test_the_forms_by_distance_from_easter(self):
        self.assertEqual([og.form(o) for o in (-56, -49, -7, -1, 0, 49, 56)],
                         ["whole", "burial", "burial", "whole", "resurrection",
                          "resurrection", "whole"])

    def test_without_the_data_no_day_serves_one(self):
        self.assertEqual(len(OfficeGospels.load("/nonexistent.json")), 0)
        with _Without():
            r = engine.compute_armenian_lectionary(datetime.date(2026, 6, 21))
        self.assertEqual(sunday_gospels(r), [])
        self.assertEqual([g["id"] for g in r["Services"]], ["midday", "rest"])


class TestEverySunday(unittest.TestCase):
    """Every Sunday of 1924-2532, and every day of 2001-2027."""

    @classmethod
    def setUpClass(cls):
        cls.days = _sweep()

    def test_the_counts(self):
        forms, reads, none = Counter(), Counter(), Counter()
        forms_, reads_, none_ = Counter(), Counter(), Counter()
        for d, (r, _) in self.days.items():
            season = og.form((d - engine.calculate_gregorian_easter(d.year)).days)
            got = r["OfficeGospels"]
            keys = [(g["kind"], season if g["kind"] == "myrrhbearers" else "sunday",
                     g["extent"], g["id"].split("_")[1]) for g in got]
            kinds = tuple(sorted(g["kind"] for g in got))
            forms.update(keys)
            reads[kinds] += 1
            if not got:
                none[r["ObservanceIds"][0]] += 1
            if 2001 <= d.year <= 2027:
                forms_.update(keys)
                reads_[kinds] += 1
                if not got:
                    none_[r["ObservanceIds"][0]] += 1
        for k, (whole, recent) in EVANGELISTS.items():
            self.assertEqual(sum(n for f, n in forms.items()
                                 if f[0] == "myrrhbearers" and f[3] == k), whole, k)
            self.assertEqual(sum(n for f, n in forms_.items()
                                 if f[0] == "myrrhbearers" and f[3] == k), recent, k)
        self.assertEqual(dict(forms), {k: v[0] for k, v in FORMS.items()})
        self.assertEqual(dict(forms_), {k: v[1] for k, v in FORMS.items()})
        self.assertEqual(dict(reads), {k: v[0] for k, v in READS.items()})
        self.assertEqual(dict(reads_), {k: v[1] for k, v in READS.items()})
        self.assertEqual(dict(none), {k: v[0] for k, v in NONE.items()})
        self.assertEqual(dict(none_), {k: v[1] for k, v in NONE.items()})

    def test_the_tone_chooses_the_evangelist(self):
        for d, (r, _) in self.days.items():
            ev = EVANGELIST[r["Mode"]["Number"] % 4]
            for g in r["OfficeGospels"]:
                self.assertEqual(g["id"].split("_")[1], ev, d)

    def test_the_place_and_the_basis(self):
        after = OfficeGospels.load().myrrhbearers_after
        for d, (r, _) in self.days.items():
            items = office_items(r)
            self.assertEqual([it["index"] for _, _, it in items],
                             list(range(len(r["OfficeGospels"]))), d)
            morning = next((g for g in r["Services"] if g["id"] == "morning"), None)
            for (sid, k, it), g in zip(items, r["OfficeGospels"]):
                self.assertEqual(sid, "morning", d)
                self.assertIsNone(it["part"], d)
                if g["kind"] == "myrrhbearers":
                    follows = [after[i] for i in r["ObservanceIds"] if i in after]
                    printed = [r["ReadingsRefs"][x["index"]]["printed"] if x["type"] == "reading"
                               else None for x in morning["items"]]
                    want = printed.index(follows[0]) + 1 if follows else 0
                    self.assertEqual((k, it["basis"]), (want, "inferred"), d)
                else:
                    self.assertEqual((k, it["basis"]), (len(morning["items"]) - 1, "rubric"),
                                     d)

    def test_the_healing_gospel_gives_way(self):
        # To a morning Gospel of the Տօնացոյց's (IR-32), and on a dominical or Cross feast;
        # and every Sunday of one of those has a morning Gospel, so the feast list,
        # «Գալստեան» and «Տնօրէնութեան» with it, changes no served day. IR-32's yield: the
        # Sundays without the Healing Gospel that are not a dominical or Cross feast, by
        # season (Lent, the Fifty Days, the rest).
        yields = OfficeGospels.load().yields_to
        ir32, ir32_ = Counter(), Counter()
        for d, (r, _) in self.days.items():
            refs = r["ReadingsRefs"]
            morning = next((g for g in r["Services"] if g["id"] == "morning"), {"items": []})
            gospels = [refs[it["index"]]["printed"] for it in morning["items"]
                       if it["type"] == "reading" and refs[it["index"]]["kind"] == "gospel"]
            healing = any(g["kind"] == "healing" for g in r["OfficeGospels"])
            self.assertEqual(healing, not gospels, d)
            if yields & set(r["ObservanceIds"]) or "presentation_of_our_lord" in r[
                    "ObservanceIds"]:
                self.assertTrue(gospels, d)
            if not healing and not yields & set(r["ObservanceIds"]):
                season = og.form((d - engine.calculate_gregorian_easter(d.year)).days)
                ir32[season] += 1
                if 2001 <= d.year <= 2027:
                    ir32_[season] += 1
        self.assertEqual(dict(ir32), {"burial": 3654, "resurrection": 3045, "whole": 4657})
        self.assertEqual(dict(ir32_), {"burial": 162, "resurrection": 135, "whole": 205})

    def test_where_the_print_cites_it_it_is_a_reading(self):
        for d, (r, _) in self.days.items():
            if any(g["kind"] == "myrrhbearers" for g in r["OfficeGospels"]):
                continue
            refs = r["ReadingsRefs"]
            morning = next(g for g in r["Services"] if g["id"] == "morning")
            printed = [refs[it["index"]]["printed"] for it in morning["items"]
                       if it["type"] == "reading"]
            want = ("John 20.1-18" if "resurrection_of_our_lord" in r["ObservanceIds"]
                    else "Matthew 27.57-61")
            self.assertIn(want, printed, d)

    def test_nothing_else_moves_on_any_sunday(self):
        # Dropping the Sunday kinds' OfficeGospels, their items and a morning group only
        # they open gives what the engine served before: ReadingsList and ReadingsRefs
        # above all.
        for d, (_, same) in self.days.items():
            self.assertTrue(same, d)

    def test_nothing_moves_on_any_day_of_2001_2027(self):
        d = datetime.date(2001, 1, 1)
        while d.year <= 2027:
            for language in ("en", "hy"):
                r = engine.compute_armenian_lectionary(d, language)
                with _Without():
                    plain = engine.compute_armenian_lectionary(d, language)
                self.assertEqual(strip(r), strip(plain), (d, language))
                self.assertEqual(sunday_gospels(plain), [], d)
                if d.weekday() != 6:
                    self.assertEqual(sunday_gospels(r), [], d)
            d += datetime.timedelta(days=1)


class TestTheDays(unittest.TestCase):

    def morning(self, d, language="en", psalms=False):
        """The day's morning items as ``office_gospel citation`` (``*`` and its basis) or
        a reading's printed citation, and the result. Items of type ``psalm`` are left out
        unless ``psalms`` (as ``Ps citation``): most of these tests pin the Gospels' places
        among the readings."""
        r = engine.compute_armenian_lectionary(d, language)
        g = next((g for g in r["Services"] if g["id"] == "morning"), {"items": []})
        out = []
        for it in g["items"]:
            if it["type"] == "office_gospel":
                x = r["OfficeGospels"][it["index"]]
                out.append(f"*{x['citation']} {x['kind']} {it['basis']}")
            elif it["type"] == "reading":
                out.append(r["ReadingsRefs"][it["index"]]["printed"])
            elif it["type"] == "psalm":
                if psalms:
                    out.append("Ps " + r["Psalms"][it["index"]]["citation"])
            else:
                out.append(it["type"])
        return out, r

    def test_an_ordinary_sunday_of_each_evangelist(self):
        # The Companion's window (companion-recurring.md, 2026-12-13 to 2027-01-31).
        cases = {
            datetime.date(2026, 12, 13): ["*John 19.38-20.18 myrrhbearers inferred",
                                          "*John 4.46-54 healing rubric"],
            datetime.date(2026, 12, 20): ["*Matthew 28.1-20 myrrhbearers inferred",
                                          "*Matthew 15.21-28 healing rubric"],
            datetime.date(2026, 12, 27): ["*Mark 15.42-16.8 myrrhbearers inferred",
                                          "*Mark 7.31-37 healing rubric"],
            datetime.date(2027, 1, 3): ["*Luke 23.50-24.12 myrrhbearers inferred",
                                        "*Luke 9.37-44 healing rubric"],
        }
        for d, want in cases.items():
            got, r = self.morning(d)
            self.assertEqual(got, want, d)
            # A Sunday with only a Midday gets a morning group before it (and the Rest
            # hour's, tests/test_every_day_gospels.py, after it).
            self.assertEqual([g["id"] for g in r["Services"]], ["morning", "midday", "rest"],
                             d)

    def test_the_entry(self):
        _, en = self.morning(datetime.date(2027, 1, 3))
        _, hy = self.morning(datetime.date(2027, 1, 3), "hy")
        luke = en["OfficeGospels"][1]
        self.assertEqual(list(luke), ["book", "start_chapter", "start_verse", "end_chapter",
                                      "end_verse", "citation", "printed", "kind", "ranges",
                                      "mid_verse", "alignment", "id", "extent", "source",
                                      "text_lines"])
        self.assertEqual((luke["id"], luke["citation"], luke["printed"], luke["mid_verse"]),
                         ("healing_luke", "Luke 9.37-44", "Luke 9.37-44", ["end"]))
        self.assertEqual((luke["source"], luke["text_lines"], luke["extent"]),
                         ("zhamagirk", ["p305.012-043"], "whole"))
        self.assertEqual(luke["alignment"][0]["end_verse"], 43)                 # KJV 9.43a
        self.assertEqual(hy["OfficeGospels"][1]["alignment"][0]["end_verse"], 44)   # NE
        # Only the alignment follows the language.
        self.assertEqual([{**x, "alignment": None} for x in en["OfficeGospels"]],
                         [{**x, "alignment": None} for x in hy["OfficeGospels"]])
        keys = list(en)
        self.assertEqual(keys[keys.index("Psalms") + 1], "OfficeGospels")

    def test_easter_reads_john_as_printed(self):
        got, r = self.morning(datetime.date(2026, 4, 5))
        self.assertEqual(sunday_gospels(r), [])
        self.assertEqual(got[0], "John 20.1-18")

    def test_the_bun_barekendan_reads_matthew_as_printed(self):
        for d in (datetime.date(2026, 2, 15), datetime.date(2021, 2, 14)):   # 2021: IR-7
            got, r = self.morning(d)
            self.assertEqual(sunday_gospels(r), [], d)
            self.assertIn("Matthew 27.57-61", got, d)

    def test_the_sundays_of_lent_read_the_burial(self):
        cases = {datetime.date(2026, 2, 22): ("Mark 15.42-16.1", "Luke 4.42-5.11"),
                 datetime.date(2026, 3, 1): ("Luke 23.50-56", "Luke 6.12-49"),
                 datetime.date(2026, 3, 8): ("John 19.38-42", "Luke 12.32-48"),
                 datetime.date(2026, 3, 15): ("Matthew 27.57-61", "Mark 13.1-37"),  # IR-30
                 datetime.date(2026, 3, 22): ("Mark 15.42-16.1", "Luke 21.5-38")}
        for d, (myrrh, gospel) in cases.items():
            got, r = self.morning(d)
            self.assertEqual(got, [f"*{myrrh} myrrhbearers inferred", gospel], d)
            self.assertEqual(sunday_gospels(r)[0]["extent"], "burial", d)

    def test_palm_sunday(self):
        got, r = self.morning(datetime.date(2026, 3, 29))
        self.assertEqual(got[:2], ["*Luke 23.50-56 myrrhbearers inferred",
                                   "Song of Solomon 2.8-6.11"])
        self.assertEqual(len(sunday_gospels(r)), 1)

    def test_the_fifty_days_read_the_resurrection(self):
        cases = {datetime.date(2026, 4, 12): ("Matthew 28.1-20", "whole"),
                 datetime.date(2026, 4, 19): ("Mark 16.2-8", "resurrection"),
                 datetime.date(2026, 4, 26): ("Luke 24.1-12", "resurrection"),
                 datetime.date(2026, 5, 3): ("John 20.1-18", "resurrection"),
                 datetime.date(2026, 5, 10): ("Matthew 28.1-20", "whole")}
        for d, (myrrh, extent) in cases.items():
            got, r = self.morning(d)
            self.assertEqual(got[0], f"*{myrrh} myrrhbearers inferred", d)
            self.assertEqual([x["extent"] for x in sunday_gospels(r)], [extent], d)
        # Before the Andastan's Letter of St. Cyril, after the office's «Հարց».
        got, _ = self.morning(datetime.date(2026, 5, 3))
        self.assertEqual(got[1], "non_scripture_reading")

    def test_pentecost_keeps_the_fifty_days_form(self):
        got, r = self.morning(datetime.date(2026, 5, 24))      # IR-31
        self.assertEqual(got, ["*Luke 24.1-12 myrrhbearers inferred", "Acts 2.1-21",
                               "John 14.15-24", "Luke 12.49-59"])
        got, _ = self.morning(datetime.date(2026, 5, 31))      # the full form again
        self.assertEqual(got, ["*John 19.38-20.18 myrrhbearers inferred",
                               "*John 4.46-54 healing rubric"])

    def test_a_sunday_with_its_own_proper(self):
        # The Theophany octave's fifth day: the Myrrhbearers' Gospel stays (decision 6);
        # the octave's morning Gospel takes the Healing Gospel's place.
        got, _ = self.morning(datetime.date(2027, 1, 10))
        self.assertEqual(got, ["*John 19.38-20.18 myrrhbearers inferred", "John 1.18-28"])
        got, _ = self.morning(datetime.date(2027, 1, 17))
        self.assertEqual(got, ["*Matthew 28.1-20 myrrhbearers inferred", "Luke 4.14-30"])

    def test_a_dominical_feast_on_a_sunday(self):
        got, _ = self.morning(datetime.date(2026, 7, 12))     # the Transfiguration
        self.assertEqual(got, ["*Mark 15.42-16.8 myrrhbearers inferred",
                               "Ecclesiastes 11.9-12.7", "Isaiah 33.20-22", "2 Peter 1.12-19",
                               "Mark 8.27-9.12"])
        got, _ = self.morning(datetime.date(2026, 9, 13))     # the Exaltation
        self.assertEqual(got[0], "*Luke 23.50-24.12 myrrhbearers inferred")
        self.assertNotIn("healing", " ".join(got))
        got, r = self.morning(datetime.date(2019, 1, 6))      # the Nativity on a Sunday
        self.assertIn("nativity_and_theophany", r["ObservanceIds"])
        self.assertEqual([x["kind"] for x in sunday_gospels(r)], ["myrrhbearers"])

    def test_where_the_print_reads_it_after_a_morning_gospel(self):
        # «Իսկ թէ ՚ի կիւրակէի հանդիպի, Իւղաբերից աւետարանն կարդասցեն» (p457.028-029).
        got, _ = self.morning(datetime.date(2019, 1, 6))
        self.assertEqual(got[:4], ["Luke 2.8-14", "Luke 2.15-20",
                                   "*John 19.38-20.18 myrrhbearers inferred", "Luke 1.1-25"])
        got, _ = self.morning(datetime.date(2025, 1, 5))      # p550.015-021
        self.assertEqual(got, ["Luke 1.26-38", "*John 19.38-20.18 myrrhbearers inferred"])
        got, _ = self.morning(datetime.date(2002, 1, 13))     # January 6's order, p459.046-058
        self.assertEqual(got, ["Luke 2.8-14", "Luke 2.15-20",
                               "*Luke 23.50-24.12 myrrhbearers inferred", "Luke 3.1-4.13"])
        # The Presentation reads it after the Hart, before the morning (p463.044-051).
        got, _ = self.morning(datetime.date(2044, 2, 14))
        self.assertTrue(got[0].startswith("*"), got)

    def test_among_the_psalms(self):
        # January 6: the Sunday clause (p457.028-029) follows the morning song and its
        # refrain «Ի վայելչութիւն սրբոց» (p457.025-027), not Ps 109.3 «Սաղմոս ՃԹ. կցորդ՝
        # Ի վայելչութիւն», which the print sings before Matthew 1.1-17 (p457.045-046).
        got, _ = self.morning(datetime.date(2019, 1, 6), psalms=True)
        self.assertEqual(got, ["Luke 2.8-14", "Luke 2.15-20",
                               "*John 19.38-20.18 myrrhbearers inferred", "Luke 1.1-25",
                               "Luke 1.26-38", "Luke 1.39-80", "Luke 2.1-7", "Ps Psalms 109.3",
                               "Matthew 1.1-17"])
        # January 13, in January 6's order: after the morning song, which Ps 109.3 follows
        # directly (p459.058-059).
        got, _ = self.morning(datetime.date(2002, 1, 13), psalms=True)
        self.assertEqual(got, ["Luke 2.8-14", "Luke 2.15-20",
                               "*Luke 23.50-24.12 myrrhbearers inferred", "Ps Psalms 109.3",
                               "Luke 3.1-4.13"])
        # Elsewhere the Myrrhbearers' Gospel heads the morning, ahead of its psalms.
        got, _ = self.morning(datetime.date(2026, 6, 28), psalms=True)
        self.assertEqual(got, ["*John 19.38-20.18 myrrhbearers inferred", "Ps Psalms 109.3",
                               "Luke 1.26-38"])

    def test_the_presentation_on_a_sunday_of_lent(self):
        got, _ = self.morning(datetime.date(2027, 2, 14))
        self.assertEqual(got[:2], ["*Mark 15.42-16.1 myrrhbearers inferred",
                                   "Leviticus 12.6-8"])


if __name__ == "__main__":
    unittest.main()
