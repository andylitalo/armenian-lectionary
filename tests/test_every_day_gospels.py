"""The office Gospels read whatever the weekday: the Rest hour's and the Liturgy's Last Gospel.

Two rows of ``docs/sources/office-gospels.tsv`` (``kind`` ``rest_hour`` and
``last_gospel``), projected to ``armenian_lectionary/data/office_gospels.json``'s
``rest_hour`` and ``last_gospel`` (``python -m dev.print_pass.office_gospels``):

- the Rest hour's Gospel, John 12.24-26, printed in the Ժամագիրք's Rest office
  (p443.015-041), is the only item of a ``rest`` group, the day's last, on every day;
- the Last Gospel, John 1.1-14, from the Liturgy book (Missakian, Boston 1960, pp. 52-53;
  London 1908, pp. 109-110), is the last item of the day's Liturgy group, the first of
  ``office_gospels.LITURGY_SERVICES`` that reads a Gospel (inferred rule IR-33, proposed),
  but in the Fifty Days, which Catergian (Vienna 1897, p. 719) gives another Gospel.

``TestEveryDay`` sweeps every day of 1924-2532 once (English), and every day of 2001-2027
in both languages with and without the two; ``TestTheDays`` pins one day of each kind. The
Sunday morning office's Gospels are ``tests/test_office_gospels.py``'s.
"""
import datetime
import functools
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary import office_gospels as og  # noqa: E402
from armenian_lectionary.office_gospels import OfficeGospels  # noqa: E402
from dev.print_pass import office_gospels as register  # noqa: E402

FIRST, LAST = 1924, 2532
EVERY_DAY = ("rest_hour", "last_gospel")


def every_day_items(result):
    """``[(group id, place in its items, place of the group, entry, item)]`` for the items
    of the two kinds."""
    og_ = result["OfficeGospels"]
    return [(g["id"], k, n, og_[it["index"]], it)
            for n, g in enumerate(result["Services"]) for k, it in enumerate(g["items"])
            if it["type"] == "office_gospel" and og_[it["index"]]["kind"] in EVERY_DAY]


def liturgy_group(result):
    """The id of the day's Liturgy group by IR-33, or ``None``."""
    refs = result["ReadingsRefs"]
    groups = {g["id"]: g for g in result["Services"]}
    return next((sid for sid in og.LITURGY_SERVICES if sid in groups and any(
        it["type"] == "reading" and refs[it["index"]]["kind"] == "gospel"
        for it in groups[sid]["items"])), None)


def strip(result):
    """``result`` without the two kinds' entries and items, and a group only they open."""
    og_ = result["OfficeGospels"]
    keep = [i for i, g in enumerate(og_) if g["kind"] not in EVERY_DAY]
    out = {**result, "OfficeGospels": [og_[i] for i in keep], "Services": []}
    for g in result["Services"]:
        items = [it if it["type"] != "office_gospel" else {**it, "index": keep.index(it["index"])}
                 for it in g["items"]
                 if it["type"] != "office_gospel" or og_[it["index"]]["kind"] not in EVERY_DAY]
        if items or not g["items"]:
            out["Services"].append({**g, "items": items})
    return out


class _Without:
    """The engine without the two: what it served before them."""

    def __enter__(self):
        self.saved = engine._OFFICE_GOSPELS
        data = OfficeGospels.load()
        engine._OFFICE_GOSPELS = OfficeGospels({
            "gospels": data.entries,
            "myrrhbearers": {f: {str(k): v for k, v in by.items()}
                             for f, by in data.myrrhbearers.items()},
            "healing": {str(k): v for k, v in data.healing.items()},
            "healing_yields_to": sorted(data.yields_to),
            "myrrhbearers_after": data.myrrhbearers_after})

    def __exit__(self, *exc):
        engine._OFFICE_GOSPELS = self.saved


@functools.lru_cache(maxsize=None)
def _sweep():
    """Every day of 1924-2532: ``{date: (Liturgy group, [(group id, place, group place,
    kind, id, basis)], number of groups, every office_gospel index in order)}``."""
    out = {}
    d = datetime.date(FIRST, 1, 1)
    while d.year <= LAST:
        r = engine.compute_armenian_lectionary(d)
        items = [(sid, k, n, x["kind"], x["id"], it["basis"])
                 for sid, k, n, x, it in every_day_items(r)]
        groups = [(g["id"], len(g["items"])) for g in r["Services"]]
        order = [it["index"] for g in r["Services"] for it in g["items"]
                 if it["type"] == "office_gospel"]
        out[d] = (liturgy_group(r), items, groups, order)
        d += datetime.timedelta(days=1)
    return out


class TestTheRegister(unittest.TestCase):

    def setUp(self):
        self.rows = {r["kind"]: r for r in register.read() if r["kind"] in EVERY_DAY}

    def test_the_rows(self):
        rest, last = self.rows["rest_hour"], self.rows["last_gospel"]
        self.assertEqual(
            (rest["id"], rest["citation"], rest["source"], rest["lines"], rest["basis"],
             rest["rules"], rest["tones"]),
            ("rest_hour_john", "John 12.24-26", "zhamagirk", "p443.015-041", "rubric", "",
             ""))
        self.assertEqual(
            (last["id"], last["citation"], last["source"], last["lines"], last["basis"],
             last["rules"], last["tones"]),
            ("last_gospel_john", "John 1.1-14", "pataragamatoyts",
             "B1960:p52-53; L1908:p109-110", "inferred", "IR-33", ""))
        # The Liturgy book's lines name editions by prefix and page, never a bare 1915 id.
        for piece in last["lines"].split("; "):
            self.assertIn(piece.split(":")[0], register.EDITIONS)

    def test_the_lines_check(self):
        for lines, source in (("p443.015-041", "pataragamatoyts"),
                              ("X1960:p52", "pataragamatoyts"),
                              ("B1960:p52", "zhamagirk"),
                              ("p466.045-046", "zhamagirk")):
            row = {**self.rows["last_gospel"], "lines": lines, "source": source}
            self.assertTrue(register._check_lines(row), (lines, source))
        self.assertEqual(register._check_lines(self.rows["last_gospel"]), [])
        self.assertEqual(register._check_lines(self.rows["rest_hour"]), [])

    def test_the_projection(self):
        data = OfficeGospels.load()
        self.assertEqual(data.rest_hour, {"id": "rest_hour_john", "basis": "rubric"})
        self.assertEqual(data.last_gospel, {"id": "last_gospel_john", "basis": "inferred",
                                            "withheld": list(og.FIFTY_DAYS)})
        self.assertEqual(tuple(data.last_gospel["withheld"]), register.LAST_GOSPEL_WITHHELD)
        self.assertEqual(og.LITURGY_SERVICES, ("lamplighting", "midday"))

    def test_the_entries(self):
        data = OfficeGospels.load()
        rest = data.item("rest_hour_john", "en")
        last = data.item("last_gospel_john", "hy")
        self.assertEqual((rest["kind"], rest["extent"], rest["source"], rest["text_lines"]),
                         ("rest_hour", "whole", "zhamagirk", ["p443.015-041"]))
        self.assertEqual((last["kind"], last["source"], last["text_lines"]),
                         ("last_gospel", "pataragamatoyts", ["B1960:p52-53", "L1908:p109-110"]))
        self.assertEqual([(a["start_verse"], a["end_verse"], a["numbering"], a["fit"])
                          for a in last["alignment"]], [(1, 14, "ne", "exact")])
        self.assertEqual([(a["start_verse"], a["end_verse"], a["numbering"])
                          for a in rest["alignment"]], [(24, 26, "kjv")])

    def test_the_catalog_names_the_rest_office(self):
        self.assertEqual(engine._named("services", "rest", "en"),
                         {"id": "rest", "name": "Rest Office"})
        self.assertEqual(engine._named("services", "rest", "hy"),
                         {"id": "rest", "name": "Հանգստեան ժամ"})
        self.assertEqual(engine._DAY_ORDER[-1], "rest")


class TestEveryDay(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.days = _sweep()

    def test_the_counts(self):
        served, withheld, days = Counter(), Counter(), Counter()
        served_, withheld_, days_ = Counter(), Counter(), Counter()
        for d, (liturgy, items, groups, _) in self.days.items():
            ids = [g for g, _ in groups]
            kind = liturgy or ("midday-without-a-gospel" if "midday" in ids else "none")
            off = (d - engine.calculate_gregorian_easter(d.year)).days
            gone = liturgy and og.FIFTY_DAYS[0] <= off <= og.FIFTY_DAYS[1]
            days[kind] += 1
            withheld[liturgy] += bool(gone)
            served.update((x[3], x[0]) for x in items)
            if 2001 <= d.year <= 2027:
                days_[kind] += 1
                withheld_[liturgy] += bool(gone)
                served_.update((x[3], x[0]) for x in items)
        self.assertEqual(dict(days), {"midday": 197890, "lamplighting": 1218,
                                      "midday-without-a-gospel": 18601, "none": 4725})
        self.assertEqual(dict(days_), {"midday": 8775, "lamplighting": 54,
                                       "midday-without-a-gospel": 824, "none": 208})
        self.assertEqual(dict(served), {("rest_hour", "rest"): 222434,
                                        ("last_gospel", "midday"): 167440,
                                        ("last_gospel", "lamplighting"): 1218})
        self.assertEqual(dict(served_), {("rest_hour", "rest"): 9861,
                                         ("last_gospel", "midday"): 7425,
                                         ("last_gospel", "lamplighting"): 54})
        self.assertEqual(+withheld, Counter({"midday": 30450}))
        self.assertEqual(+withheld_, Counter({"midday": 1350}))

    def test_the_rest_hour_ends_every_day(self):
        for d, (_, items, groups, _) in self.days.items():
            rest = [x for x in items if x[3] == "rest_hour"]
            self.assertEqual(len(rest), 1, d)
            sid, k, n, _, gid, basis = rest[0]
            self.assertEqual((sid, k, n, gid, basis),
                             ("rest", 0, len(groups) - 1, "rest_hour_john", "rubric"), d)
            self.assertEqual(groups[-1], ("rest", 1), d)

    def test_the_last_gospel_ends_the_liturgy(self):
        for d, (liturgy, items, groups, _) in self.days.items():
            last = [x for x in items if x[3] == "last_gospel"]
            off = (d - engine.calculate_gregorian_easter(d.year)).days
            if liturgy is None or og.FIFTY_DAYS[0] <= off <= og.FIFTY_DAYS[1]:
                self.assertEqual(last, [], d)
                continue
            self.assertEqual(len(last), 1, d)
            sid, k, n, _, gid, basis = last[0]
            self.assertEqual((sid, gid, basis), (liturgy, "last_gospel_john", "inferred"), d)
            self.assertEqual(k, dict(groups)[liturgy] - 1, d)      # the group's last item

    def test_the_indexes_follow_the_order_of_the_day(self):
        for d, (_, _, _, order) in self.days.items():
            self.assertEqual(order, list(range(len(order))), d)

    def test_nothing_else_moves_in_2001_2027(self):
        d = datetime.date(2001, 1, 1)
        while d.year <= 2027:
            for language in ("en", "hy"):
                r = engine.compute_armenian_lectionary(d, language)
                with _Without():
                    plain = engine.compute_armenian_lectionary(d, language)
                self.assertEqual(strip(r), plain, (d, language))
            d += datetime.timedelta(days=1)


class TestTheDays(unittest.TestCase):

    def day(self, iso, language="en"):
        """``[(group id, [item summaries])]``: a reading's printed citation, an office
        Gospel's ``*id basis``, other items by type."""
        r = engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso), language)
        out = []
        for g in r["Services"]:
            got = []
            for it in g["items"]:
                if it["type"] == "reading":
                    got.append(r["ReadingsRefs"][it["index"]]["printed"])
                elif it["type"] == "office_gospel":
                    got.append(f"*{r['OfficeGospels'][it['index']]['id']} {it['basis']}")
                else:
                    got.append(it["type"])
            out.append((g["id"], got))
        return out, r

    def test_an_ordinary_sunday(self):
        got, r = self.day("2026-11-01")
        self.assertEqual([g for g, _ in got], ["morning", "midday", "rest"])
        self.assertEqual(got[1][1][-1], "*last_gospel_john inferred")
        self.assertEqual(got[2][1], ["*rest_hour_john rubric"])
        self.assertEqual([x["id"] for x in r["OfficeGospels"]],
                         ["myrrhbearers_mark", "healing_mark", "last_gospel_john",
                          "rest_hour_john"])

    def test_the_entry_and_the_group_follow_the_language(self):
        _, en = self.day("2026-11-02")
        _, hy = self.day("2026-11-02", "hy")
        self.assertEqual([g["name"] for g in en["Services"]][-1], "Rest Office")
        self.assertEqual([g["name"] for g in hy["Services"]][-1], "Հանգստեան ժամ")
        last = en["OfficeGospels"][0]
        self.assertEqual(list(last), ["book", "start_chapter", "start_verse", "end_chapter",
                                      "end_verse", "citation", "printed", "kind", "ranges",
                                      "mid_verse", "alignment", "id", "extent", "source",
                                      "text_lines"])
        self.assertEqual([{**x, "alignment": None} for x in en["OfficeGospels"]],
                         [{**x, "alignment": None} for x in hy["OfficeGospels"]])

    def test_a_day_without_a_liturgy(self):
        for iso in ("2026-03-04",     # a Lenten weekday: the Book alone at Midday
                    "2026-03-30",     # Great Monday: «ոչ պատարագ մատուցանելոյ» (p473.094)
                    "2026-04-03"):    # Great Friday: no Midday
            got, r = self.day(iso)
            self.assertEqual([x["kind"] for x in r["OfficeGospels"]], ["rest_hour"], iso)
            self.assertEqual(got[-1], ("rest", ["*rest_hour_john rubric"]), iso)

    def test_a_day_without_readings_has_the_rest_hour(self):
        # The Monday of the Catechumens' fast: «զի ընթերցմունք ոչ գոն» (p463.081-083).
        got, r = self.day("2026-01-26")
        self.assertEqual(r["ReadingsList"], [])
        self.assertEqual(got, [("rest", ["*rest_hour_john rubric"])])

    def test_the_lamplighting_liturgy(self):
        # Great Saturday and January 5: the Liturgy's group is the Ճրագալոյց; the
        # pre-feast office follows it, after the Liturgy's dismissal (p480.084, p550.084).
        for iso in ("2026-04-04", "2026-01-05"):
            got, _ = self.day(iso)
            ids = [g for g, _ in got]
            self.assertEqual(ids[-3:], ["lamplighting", "prefeast", "rest"], iso)
            self.assertEqual(got[-3][1][-1], "*last_gospel_john inferred", iso)
            self.assertNotIn("*last_gospel_john inferred", got[-2][1], iso)

    def test_the_theophany_reads_it_before_the_blessing_of_water(self):
        got, _ = self.day("2026-01-06")
        ids = [g for g, _ in got]
        self.assertEqual(ids[-3:], ["midday", "blessing_of_water", "rest"])
        self.assertEqual(got[-3][1][-1], "*last_gospel_john inferred")

    def test_great_thursday(self):
        got, _ = self.day("2026-04-02")
        self.assertEqual([g for g, _ in got], ["morning", "absolution_of_penitents", "midday",
                                               "washing_of_feet", "rest"])
        self.assertEqual(got[2][1][-1], "*last_gospel_john inferred")

    def test_the_fifty_days_withhold_it(self):
        # Catergian: «Իսկ ի Յինանսն. Եւ իբրեւ ճաշեցին, եւն» (V1897 p. 719).
        for iso in ("2026-04-05", "2026-04-06", "2026-05-14", "2026-05-24"):
            _, r = self.day(iso)
            self.assertNotIn("last_gospel", [x["kind"] for x in r["OfficeGospels"]], iso)
        _, r = self.day("2026-05-25")                 # the Monday after Pentecost
        self.assertIn("last_gospel", [x["kind"] for x in r["OfficeGospels"]])
        _, r = self.day("2026-04-04")                 # Great Saturday, Easter-1
        self.assertIn("last_gospel", [x["kind"] for x in r["OfficeGospels"]])


if __name__ == "__main__":
    unittest.main()
