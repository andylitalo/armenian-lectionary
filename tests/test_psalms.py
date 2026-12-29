"""The psalms (3.1.0, issue #88; the design is docs/sources/psalms-design.md).

``docs/sources/psalm-cues.tsv`` is the register of the print's psalm and Մեսեդի cues, and
``armenian_lectionary/data/psalm_cues.json`` its projection (``python -m
dev.print_pass.psalms``). Where each is sung is in ``reading-services.tsv``'s psalm rows
and ``reading_services.json``'s ``psalms`` (``python -m dev.print_pass.services``). The
engine serves each psalm sung as an item ``{type: "psalm", index}`` in its ``Services``
group, ``index`` pointing into the top-level ``Psalms``.

``TestTheRegister`` needs nothing (``test_the_draft_reproduces`` needs the book text, the
witnesses and the Ճաշոց draft, and skips without them). ``TestTheShape`` reuses the sweep
of every kind of day in 1924-2532 that ``tests/test_reading_services.py`` makes.
``TestInferredRule9`` sweeps the Nativity fast of 1924-2532. The rest check single days.
"""
import csv
import datetime
import functools
import json
import os
import re
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.psalm_cues import PSALM_CUES_PATH, PsalmCues  # noqa: E402
from armenian_lectionary.reading_services import READING_SERVICES_PATH  # noqa: E402
from dev.print_pass import psalms, services  # noqa: E402
from tests.test_reading_services import _days  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The cues the register cannot read, listed for the maintainer (not served). Lower it as
# they are decided; a new one means a cue the machine stopped reading.
DOUBTFUL: set = set()

# The served cues no row of reading-services.tsv places: 29 Մեսեդի and 2 psalms of printed
# days whose own service reads nothing there (services.psalm_unplaced). Their entries are
# in Psalms' data and on no day. Lower it as they are placed; a new one means a cue lost
# its place.
UNPLACED = {
    "p508.030-031#1", "p509.086-087#1", "p510.072-074#1", "p510.086-p511.001#1",
    "p512.083-084#1", "p513.054-055#1", "p516.043#1", "p516.068-069#1", "p517.035#1",
    "p517.048#1", "p518.047#1", "p519.063#1", "p520.049#1", "p524.080-081#1",
    "p525.066-067#1", "p528.058-059#1", "p533.067-068#1", "p533.092#1", "p534.017-018#1",
    "p534.037-038#1", "p534.056-057#1", "p534.075#1", "p535.070-071#1", "p536.007-008#1",
    "p536.075#1", "p538.055#1", "p539.055-056#1", "p541.046#1", "p541.069-070#1",
    "p543.042-043#1", "p548.078-084#1",
}

# The Eastertide Midday's course (design §3): from Easter Sunday, whose rubric begins it
# (p484.023-026) and whose Midday sings Ps 1-3 (p484.027), to Pentecost (p497.045, scan
# page 497 in the book's place 503), in the book's order.
EASTERTIDE_COURSE = ("p484.027", "p497.045")

WEEKDAY_PSALM = {0: "Psalms 144.13", 1: "Psalms 5.8", 2: "Psalms 85.2", 3: "Psalms 98.5",
                 4: "Psalms 97.3"}


def compute(d, language="en"):
    return engine.compute_armenian_lectionary(d, language=language)


def items(r, service):
    """``[(type, citation)]`` of a group's items: the reading's or the psalm's citation.
    A Sunday's ``office_gospel`` items (``tests/test_office_gospels.py``) are left out."""
    lists = {"reading": r["ReadingsList"], "psalm": [p["citation"] for p in r["Psalms"]],
             "non_scripture_reading": [x["id"] for x in r["NonScriptureReadings"]]}
    g = next(g for g in r["Services"] if g["id"] == service)
    return [(it["type"], lists[it["type"]][it["index"]]) for it in g["items"]
            if it["type"] != "office_gospel"]


def psalms_of(r, service):
    return [c for t, c in items(r, service) if t == "psalm"]


def without_psalms(services_):
    return [{**g, "items": [it for it in g["items"] if it["type"] != "psalm"]}
            for g in services_]


@functools.lru_cache(maxsize=None)
def _register():
    return psalms.read()


class TestTheRegister(unittest.TestCase):

    def test_the_columns(self):
        with open(psalms.REGISTER, encoding="utf-8") as f:
            self.assertEqual(f.readline().rstrip("\n").split("\t"), list(psalms.COLUMNS))

    def test_every_check_is_known_and_the_doubtful_are_listed(self):
        rows = _register()
        self.assertEqual({r["check"] for r in rows} - set(psalms.CHECKS), set())
        self.assertEqual({r["id"] for r in rows if r["check"] == "doubtful"}, DOUBTFUL)

    def test_the_ids_are_unique(self):
        ids = [r["id"] for r in _register()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_no_chashots_text(self):
        # The Ճաշոց is private: its column cites PDF lines and verse numbers only.
        for r in _register():
            self.assertNotRegex(r["chashots"], r"[\u0531-\u0587]", r["id"])
            self.assertRegex(r["chashots"], r"^(p\d+\.\d+.*)?$", r["id"])

    def test_a_served_row_has_a_citation_and_its_alignments(self):
        for r in psalms.served_rows(_register()):
            self.assertTrue(r["citation"] and r["printed"] and r["extent"], r["id"])
            for col in ("kjv", "ne"):
                if not r[col]:
                    self.assertIn("no", r["note"], (r["id"], col))

    def test_the_projection_is_current(self):
        with open(PSALM_CUES_PATH, encoding="utf-8") as f:
            self.assertEqual(f.read(), psalms.render_json(psalms.projection()),
                             "run python -m dev.print_pass.psalms")

    @unittest.skipUnless(all(os.path.exists(p) for p in (
        os.environ.get("GRABAR_BOOKWIDE", ""), psalms.chashots_dir()))
        and os.environ.get("ARAK29_DIR"),
        "the draft needs the book text (GRABAR_BOOKWIDE), the 1895 Bible (ARAK29_DIR) and "
        "the private Ճաշոց draft (psalms.chashots_dir()), which are kept outside the "
        "repository")
    def test_the_draft_reproduces(self):
        self.assertEqual(psalms.render(psalms.draft(keep=psalms.read())),
                         psalms.render(psalms.read()))


class TestTheEastertideCourse(unittest.TestCase):
    """Each printed day's course continues where the previous printed day's ended (design
    §3, the course-continuity guard). The Ascension's Midday is part of it: «ՃԺԸ.
    Երանեալ են. Բաժին իմ. Արարի իրաւ. Ի նեղութեան. Համբարձի» (p503.041-042) names
    Ps 118 by its sections, then 119 and 120, between the Wednesday's 115-117 (p494.070-071)
    and the Friday's 121-123 (p498.013-015). No printed day breaks it."""

    def test_the_course_runs_from_1_to_151_without_a_break(self):
        lo, hi = (services._place(x) for x in EASTERTIDE_COURSE)
        cues: dict = {}
        for r in psalms.served_rows(_register()):
            start = r["line"].split("-")[0]
            if r["kind"] == "psalm" and lo <= services._place(start) <= hi:
                cues.setdefault(r["line"], []).append(int(r["citation"].split()[1]
                                                          .split(".")[0]))
        course = sorted(((services._place(line.split("-")[0]), line, ps)
                         for line, ps in cues.items() if len(ps) > 1))
        expect = 1
        for _, line, ps in course:
            self.assertEqual(ps, list(range(expect, expect + len(ps))), line)
            expect += len(ps)
        self.assertEqual(expect, 152)

    def test_the_cues_naming_three_are_courses(self):
        rows = {r["id"]: r["citation"] for r in _register()}
        for line, first in (("p491.054-055", 73), ("p493.082-083", 103),
                            ("p494.070-071", 115), ("p498.036-037", 124),
                            ("p503.041-042", 118)):
            self.assertEqual([rows[f"{line}#{k}"].split(".")[0] for k in (1, 2, 3)],
                             [f"Psalms {first + k}" for k in range(3)], line)


class TestTheAbsolution(unittest.TestCase):
    """Holy Thursday's Absolution reads the psalter in six sections (p475.004: «սաղմոսարանին
    թիւ՝ գոբղայս վեց»), each said whole."""

    def test_the_six_sections(self):
        rows = {r["id"]: r for r in _register()}
        self.assertEqual([rows[f"p475.005-008#{k}"]["citation"] for k in (1, 2, 3)],
                         ["Psalms 24.1-22", "Psalms 25.0-12", "Psalms 26.0-14"])
        self.assertEqual((rows["p475.018#1"]["citation"], rows["p475.018#1"]["extent"]),
                         ("Psalms 36.0-40", "whole"))


class TestTheAlignment(unittest.TestCase):
    """Bounds from ``tests/data/psalm_verse_counts.json`` (``--verse-counts``)."""

    @classmethod
    def setUpClass(cls):
        with open(psalms.VERSE_COUNTS, encoding="utf-8") as f:
            cls.counts = {col: {int(c): v for c, v in vc.items()}
                          for col, vc in json.load(f).items()}

    def test_the_served_verses_are_in_the_1895(self):
        for pid, e in PsalmCues.load().entries.items():
            if e["book"] != "Psalms":
                continue
            for c, v in ((e["start_chapter"], e["start_verse"]),
                         (e["end_chapter"], e["end_verse"])):
                self.assertLessEqual(v, self.counts["grabar"][c], pid)

    def test_the_target_ranges_are_in_bounds(self):
        for pid, e in PsalmCues.load().entries.items():
            for lang, col in (("en", "kjv"), ("hy", "ne")):
                for x in e["alignment"][lang] or ():
                    if x["usfm"] != "PSA":
                        continue
                    # Ps 151 under en is the 1895's own numbering (no English Bible has it).
                    numbering = "grabar" if (lang, x["start_chapter"]) == ("en", 151) else col
                    self.assertEqual(x["numbering"], numbering, pid)
                    self.assertLessEqual((x["start_chapter"], x["start_verse"]),
                                         (x["end_chapter"], x["end_verse"]), pid)
                    self.assertLessEqual(x["end_verse"],
                                         self.counts[numbering][x["end_chapter"]],
                                         pid)
                    self.assertGreaterEqual(x["start_verse"], 1, pid)

    def test_the_septuagint_splits_and_joins(self):
        # A psalm the Septuagint joins (9, 113) has two KJV ranges; one it splits (114 and
        # 115, 146 and 147) one each, in one KJV psalm.
        whole = {e["citation"]: e for e in PsalmCues.load().entries.values()
                 if e["extent"] == "whole"}

        def kjv(c):
            return [(x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"])
                    for x in whole[c]["alignment"]["en"]]
        self.assertEqual(kjv("Psalms 9.1-39"), [(9, 1, 9, 20), (10, 1, 10, 18)])
        self.assertEqual(kjv("Psalms 113.0-26"), [(114, 1, 114, 8), (115, 1, 115, 18)])
        self.assertEqual(kjv("Psalms 114.0-9"), [(116, 1, 116, 9)])
        self.assertEqual(kjv("Psalms 146.0-11"), [(147, 1, 147, 11)])
        self.assertEqual(kjv("Psalms 147.0-20"), [(147, 12, 147, 20)])
        # Ps 151, which no English Bible has: served in the 1895's own numbering, as the
        # Song's chapter 9 is (the maintainer, 2026-12-27). Not a KJV verse to fetch.
        self.assertEqual(whole["Psalms 151.1-7"]["alignment"]["en"],
                         [{"usfm": "PSA", "start_chapter": 151, "start_verse": 1,
                           "end_chapter": 151, "end_verse": 7, "numbering": "grabar",
                           "fit": "exact"}])

    def test_nor_ejmiatsin_runs_the_count_on(self):
        # Nor Ejmiatsin (bahk's bible_hy from bahk #644) numbers as the Septuagint does:
        # a joined psalm's count runs on (9:22-39, 113:9-26) and Ps 151 is chapter 151.
        whole = {e["citation"]: e for e in PsalmCues.load().entries.values()
                 if e["extent"] == "whole"}

        def ne(c):
            return [(x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"],
                     x["fit"]) for x in whole[c]["alignment"]["hy"]]
        self.assertEqual(ne("Psalms 9.1-39"), [(9, 1, 9, 39, "exact")])
        self.assertEqual(ne("Psalms 113.0-26"), [(113, 1, 113, 26, "exact")])
        self.assertEqual(ne("Psalms 150.0-6"), [(150, 1, 150, 6, "exact")])
        self.assertEqual(ne("Psalms 151.1-7"), [(151, 1, 151, 7, "exact")])
        # KJV 115:16, the 1895's second run of Ps 113, is Nor Ejmiatsin's 113:24.
        self.assertEqual([(x["start_chapter"], x["start_verse"], x["end_chapter"],
                           x["end_verse"], x["fit"])
                          for x in PsalmCues.load().entries["p541.046#1"]["alignment"]["hy"]],
                         [(113, 24, 113, 24, "exact")])

    @unittest.skipUnless(os.environ.get("NE_BIBLE_DIR")
                         and os.path.isdir(os.environ.get("NE_BIBLE_DIR", "")),
                         "needs bahk's Nor Ejmiatsin (NE_BIBLE_DIR), kept outside the "
                         "repository")
    def test_the_ne_verse_counts_are_the_witness(self):
        from dev.print_pass import align_witness as wit
        self.assertEqual(wit.verse_counts(wit.ne("Psalms")),
                         self.counts["ne"],
                         psalms.STALE_NE.format(wit.path("NE_BIBLE_DIR")))


class TestWhereTheyAreSung(unittest.TestCase):

    def test_every_psalm_row_is_a_served_cue(self):
        ids = services._psalm_ids()
        for r in services.read():
            if r["item"] != "psalm":
                continue
            line = r["repeat_of"] if r["rule"] in ("reread", "carried") else r["line"]
            self.assertIn((line, r["citation"]), ids, r)
            self.assertRegex(r["at"], r"^(before|after) ", r)

    def test_every_placement_names_an_entry(self):
        with open(READING_SERVICES_PATH, encoding="utf-8") as f:
            placed = json.load(f)["psalms"]
        cues = PsalmCues.load()
        for x in placed:
            self.assertIn(x["psalm"], cues, x)
            self.assertIn(x["where"], ("before", "after"))

    def test_the_unplaced_cues(self):
        ids = services._psalm_ids()
        placed = {(r["repeat_of"] if r["rule"] in ("reread", "carried") else r["line"],
                   r["citation"]) for r in services.read() if r["item"] == "psalm"}
        unplaced = {r["id"] for r in psalms.served_rows(_register())
                    if (r["line"], r["citation"]) not in placed}
        self.assertEqual(unplaced, UNPLACED)
        self.assertEqual(len(ids), len(psalms.served_rows(_register())))

    def test_every_psalm_row_of_a_paired_day_is_sung(self):
        # A printed day no kind of day is paired with (another printing of its proper is)
        # sings nothing, its psalms as its readings.
        rows: dict = {}
        services.paired_days(_days(), services.Register(), rows)
        paired = {row.day for entries in rows.values() for *_, row in entries if row}
        with open(READING_SERVICES_PATH, encoding="utf-8") as f:
            sung = {x["psalm"] for x in json.load(f)["psalms"]}
        ids = services._psalm_ids()
        unsung = []
        for r in services.read():
            if r["item"] == "psalm" and r["day"] in paired:
                line = r["repeat_of"] if r["rule"] in ("reread", "carried") else r["line"]
                if ids[(line, r["citation"])] not in sung:
                    unsung.append(r["line"])
        self.assertEqual(unsung, [])


@functools.lru_cache(maxsize=None)
def _served():
    """``{(readings, ids): (Services, Psalms)}`` for each kind of day in 1924-2532, in
    English, on the weekday of its first date."""
    out = {}
    for (readings, ids), (n, first) in _days().items():
        sv, _ = engine._services(list(readings), list(ids), "en")
        ps = engine._serve_psalms(sv, list(readings), list(ids),
                                  datetime.date.fromisoformat(first).weekday(), "en")
        out[(readings, ids)] = (sv, ps)
    return out


class TestTheShape(unittest.TestCase):
    """Over every kind of day in 1924-2532."""

    def test_dropping_the_psalms_gives_the_services_of_3_0_0(self):
        for (readings, ids), (sv, _) in _served().items():
            before, _ = engine._services(list(readings), list(ids), "en")
            self.assertEqual(without_psalms(sv), before, (readings, ids))

    def test_each_index_is_valid_and_every_entry_is_reached(self):
        for key, (sv, ps) in _served().items():
            used = [it["index"] for g in sv for it in g["items"] if it["type"] == "psalm"]
            self.assertEqual(sorted(set(used)), list(range(len(ps))), key)
            # Indexes follow the day's order: each first appearance is the next one.
            self.assertEqual(list(dict.fromkeys(used)), list(range(len(ps))), key)

    def test_every_placement_finds_its_service(self):
        # A placement whose entry is not in its service's group would not be sung.
        for (readings, ids), (sv, _) in _served().items():
            entries = engine._READING_SERVICES.entries(list(readings), list(ids))
            placed = engine._READING_SERVICES.psalms_for(entries, list(ids))
            # IR-9's Midday psalm is added at runtime, not placed (IR-28's is placed).
            n = sum(it["type"] == "psalm" and not (it["basis"] == "inferred"
                                                   and g["id"] == "midday")
                    for g in sv for it in g["items"])
            self.assertEqual(n, len(placed), (readings, ids))

    def test_no_reading_in_psalms_and_no_psalm_in_the_readings(self):
        for (readings, ids), (sv, ps) in _served().items():
            for p in ps:
                self.assertIn(p["kind"], ("psalm", "mesedi"))
                self.assertIn(p["extent"], ("verse", "part", "whole"))
            self.assertFalse(any(c.startswith("Psalms ") for c in readings), readings)


class TestTheResponse(unittest.TestCase):

    def test_psalms_is_served_on_every_day(self):
        for d in (datetime.date(2026, 4, 6), datetime.date(2026, 10, 18)):
            self.assertIsInstance(compute(d)["Psalms"], list)

    def test_the_keys_of_an_entry(self):
        p = compute(datetime.date(2026, 10, 18))["Psalms"][0]
        self.assertEqual(list(p), ["book", "start_chapter", "start_verse", "end_chapter",
                                   "end_verse", "citation", "printed", "kind", "ranges",
                                   "mid_verse", "alignment", "extent", "cue"])

    def test_the_cue_is_armenian_in_both_languages_and_the_alignment_follows(self):
        d = datetime.date(2026, 4, 19)
        en, hy = compute(d, "en"), compute(d, "hy")
        self.assertEqual([p["cue"] for p in en["Psalms"]], [p["cue"] for p in hy["Psalms"]])
        self.assertEqual([p["citation"] for p in en["Psalms"]],
                         [p["citation"] for p in hy["Psalms"]])
        for p in en["Psalms"]:
            self.assertTrue(all(x["numbering"] == "kjv" for x in p["alignment"] or ()))
        for p in hy["Psalms"]:
            self.assertTrue(all(x["numbering"] == "ne" for x in p["alignment"] or ()))

    def test_without_the_data_no_psalm_is_sung(self):
        saved = engine._PSALM_CUES
        engine._PSALM_CUES = PsalmCues()
        try:
            r = compute(datetime.date(2026, 10, 18))
            self.assertEqual(r["Psalms"], [])
            self.assertFalse(any(it["type"] == "psalm" for g in r["Services"]
                                 for it in g["items"]))
        finally:
            engine._PSALM_CUES = saved


class TestTheSampleDays(unittest.TestCase):
    """The design's sample days (docs/sources/psalms-design.md, "The sample days in 3.1.0")."""

    def test_an_ordinary_sunday(self):
        r = compute(datetime.date(2026, 10, 18))
        self.assertEqual(items(r, "midday")[0], ("psalm", "Psalms 64.2"))
        self.assertEqual(r["Psalms"][0]["cue"], "սաղ. ԿԴ. Քեզ վայել է")

    def test_eastertide(self):
        r = compute(datetime.date(2026, 4, 19))
        self.assertEqual(psalms_of(r, "midday"), ["Psalms 43.1-27", "Psalms 44.1-18",
                                                  "Psalms 45.1-12", "Psalms 64.2"])
        mid = items(r, "midday")
        self.assertEqual(mid[3][1][:4], "Acts")
        self.assertEqual(mid[4], ("psalm", "Psalms 64.2"))
        self.assertEqual([p["printed"] for p in r["Psalms"][1:4]],
                         ["Psalms 43.2", "Psalms 44.2", "Psalms 45.2"])
        self.assertEqual(psalms_of(r, "evening"), ["Psalms 79.18"])

    def test_a_lenten_weekday(self):
        r = compute(datetime.date(2026, 2, 18))
        mid = items(r, "midday")
        self.assertEqual(mid[0], ("psalm", "Psalms 37.22"))
        self.assertEqual(mid[-1], ("psalm", "Psalms 50.1-21"))
        self.assertEqual([p["kind"] for p in r["Psalms"]], ["mesedi", "psalm"])

    def test_great_friday(self):
        r = compute(datetime.date(2026, 4, 3))
        self.assertEqual(len(r["Psalms"]), 28)
        self.assertEqual(r["Psalms"][15]["extent"], "part")
        self.assertEqual(r["Psalms"][16]["citation"], "Psalms 108.1-31")
        self.assertEqual(r["Psalms"][23]["citation"], "Psalms 101.1-29")
        self.assertEqual(r["Psalms"][23]["printed"], "Psalms 101.7")
        self.assertEqual([p["citation"] for p in r["Psalms"][25:]],
                         ["Psalms 68.22", "Psalms 21.1-32", "Psalms 15.10"])
        night = items(r, "night")
        self.assertEqual([t for t, _ in night[:4]], ["psalm"] * 3 + ["reading"])

    def test_the_appearance_of_the_holy_cross(self):
        # Ps 96, then the Letter of St. Cyril, then Galatians (p492.039-042).
        r = compute(datetime.date(2026, 5, 3))
        self.assertEqual([t for t, _ in items(r, "morning")[:3]],
                         ["psalm", "non_scripture_reading", "reading"])
        self.assertEqual(items(r, "morning")[0], ("psalm", "Psalms 96.6"))
        self.assertEqual(psalms_of(r, "midday"), ["Psalms 85.0-17", "Psalms 86.1-7",
                                                  "Psalms 87.1-19", "Psalms 64.2"])


class TestReviewFixes(unittest.TestCase):

    def test_the_nativity_sings_its_morning_psalm_once(self):
        # The octave's rubric (p458.045-049) is declined: each octave day prints its own.
        r = compute(datetime.date(2026, 1, 6))
        self.assertEqual(psalms_of(r, "morning"), ["Psalms 109.3"])

    def test_the_served_cue_has_the_printed_number(self):
        # The OCR reads ԻԴ at p498.028 and ԽԳ at p489.044; the scans print ԻԳ and ԽԴ.
        # The register keeps the OCR's text; the served cue has the printed number.
        entries = PsalmCues.load().entries
        for pid, printed, read in (("p498.028#1", "ԻԳ", "ԻԴ"),
                                   ("p489.044-045#1", "ԽԴ", "ԽԳ")):
            self.assertIn(printed, entries[pid]["cue"], pid)
            self.assertNotIn(read, entries[pid]["cue"], pid)

    def test_the_chashots_stops_at_its_abbreviation(self):
        # Ps 18 is 18:5: p555.016-017 prints it whole, and other printings cut it short
        # with «և մինչեւ.», "and so on" (p588.040, p637.028, p689.068). The Lenten
        # Thursday Մեսեդի prints 70:9 whole and stops (p90.025-027, p133.040-042,
        # p160.013-015); p120.002, which prints Ps 50:13 under «Հ.», is no evidence for it.
        served = {r["citation"] for r in psalms.served_rows(_register())}
        self.assertNotIn("Psalms 18.5-7", served)
        self.assertNotIn("Psalms 70.9-11", served)
        self.assertIn("Psalms 18.5", served)
        self.assertIn("Psalms 70.9", served)

    def test_the_evening_psalm_of_p505_is_44_8(self):
        # «Վասն այսորիկ» (p505.035-036) fits 44:3 and 44:8; the day's Alleluia reads
        # «Վասն այսորիկ էօծ» (p505.024-025), and the Ճաշոց prints the evening's first
        # psalm as 44:8 (PDF p502.038-041). The maintainer's decision, 2026-12-28.
        r = next(r for r in _register() if r["id"] == "p505.035-036#1")
        self.assertEqual((r["citation"], r["mid_verse"], r["kjv"], r["ne"], r["check"]),
                         ("Psalms 44.8", "start", "PSA 45:7", "PSA 44:8", "decided"))
        cues = PsalmCues.load()
        en = cues.item("p505.035-036#1", "en")
        hy = cues.item("p505.035-036#1", "hy")
        self.assertEqual((en["citation"], en["mid_verse"]), ("Psalms 44.8", ["start"]))
        self.assertEqual([(a["usfm"], a["start_chapter"], a["start_verse"])
                          for a in en["alignment"]], [("PSA", 45, 7)])
        self.assertEqual([(a["usfm"], a["start_chapter"], a["start_verse"])
                          for a in hy["alignment"]], [("PSA", 44, 8)])


class TestRereadsAndTheCarriedPsalms(unittest.TestCase):

    def test_a_reread_psalm_keeps_its_index(self):
        # The Assumption's Midday: «Սաղմոս եւ գիրք առաւօտեանն է» (p523.043-044).
        r = compute(datetime.date(2026, 8, 16))
        g = {g["id"]: [it for it in g["items"] if it["type"] != "office_gospel"]
             for g in r["Services"]}      # a Sunday: its office Gospels left out
        morning = g["morning"][0]
        midday = g["midday"][0]
        self.assertEqual((morning["type"], midday["type"]), ("psalm", "psalm"))
        self.assertEqual(midday["index"], morning["index"])
        self.assertEqual(midday["basis"], "reread")

    def test_the_assumptions_fourth_and_seventh_days_reread_the_morning_psalm(self):
        # The nine days' rubric (p524.087-093) gives these days the cue at the morning and
        # at Midday; the Midday sings the morning's again (p523.043-044).
        for d in (datetime.date(2026, 8, 19), datetime.date(2026, 8, 22)):
            r = compute(d)
            g = {g["id"]: g for g in r["Services"]}
            morning = [it for it in g["morning"]["items"] if it["type"] == "psalm"]
            midday = [it for it in g["midday"]["items"] if it["type"] == "psalm"]
            self.assertEqual([it["basis"] for it in morning], ["rubric"], d)
            self.assertEqual([it["basis"] for it in midday], ["reread"], d)
            self.assertEqual(midday[0]["index"], morning[0]["index"], d)
            self.assertEqual(len(r["Psalms"]), 1, d)

    def test_the_saturday_evenings_to_the_ascension(self):
        # «Մինչեւ ցՀամբարձումն շաբաթ երեկոյեան սաղմոսքն սոքա են» (p486.043-044).
        for d in (datetime.date(2026, 4, 18), datetime.date(2026, 4, 25),
                  datetime.date(2026, 5, 2), datetime.date(2026, 5, 9)):
            ev = items(compute(d), "evening")
            self.assertEqual(ev[0], ("psalm", "Psalms 66.2"), d)
            self.assertEqual(ev[-2], ("psalm", "Psalms 80.2"), d)
            self.assertEqual(ev[-3], ("psalm", "Psalms 117.26"), d)


@functools.lru_cache(maxsize=None)
def _nativity_fast():
    out = []
    for y in range(1924, 2533):
        for d in [datetime.date(y, 1, k) for k in range(1, 7)] + [
                datetime.date(y, 12, k) for k in range(24, 32)]:
            r = compute(d)
            if any(i.startswith("nativity_fast_day_") for i in r["ObservanceIds"]):
                out.append((d, r))
    return out


class TestInferredRule9(unittest.TestCase):
    """docs/sources/inferred-rules.md#ir-9."""

    def test_the_weekday_psalm_heads_the_midday(self):
        n = 0
        for d, r in _nativity_fast():
            g = next((g for g in r["Services"] if g["id"] == "midday"), None)
            inferred = [it for g_ in r["Services"] for it in g_["items"]
                        if it["type"] == "psalm" and it["basis"] == "inferred"]
            if not inferred:
                continue
            n += 1
            self.assertLess(d.weekday(), 5, d)
            self.assertIs(g["items"][0], inferred[0])
            self.assertEqual(r["Psalms"][inferred[0]["index"]]["citation"],
                             WEEKDAY_PSALM[d.weekday()], d)
            self.assertEqual(sum(it["type"] == "psalm" for it in g["items"]), 1, d)
        self.assertEqual(n, 2612)

    def test_in_2001_2027(self):
        n = sum(1 for d, r in _nativity_fast() if 2001 <= d.year <= 2027
                and any(it["type"] == "psalm" and it["basis"] == "inferred"
                        for g in r["Services"] for it in g["items"]))
        self.assertEqual(n, 118)

    def test_no_other_day_is_inferred(self):
        # IR-28's Absolution psalm is the one other inferred psalm.
        for (readings, ids), (sv, _) in _served().items():
            if any(i.startswith("nativity_fast_day_") for i in ids):
                continue
            self.assertFalse(any(it["type"] == "psalm" and it["basis"] == "inferred"
                                 for g in sv if g["id"] != "absolution_of_penitents"
                                 for it in g["items"]), ids)


class TestInferredRule28(unittest.TestCase):
    """docs/sources/inferred-rules.md#ir-28: the Absolution opens with Ps 50:3."""

    def test_the_register(self):
        r = next(r for r in _register() if r["id"] == "p474.093-p475.001#1")
        self.assertEqual((r["citation"], r["extent"], r["check"]),
                         ("Psalms 50.3", "verse", "decided"))
        self.assertIn("IR-28", r["note"])

    def test_great_thursday(self):
        r = compute(datetime.date(2026, 4, 2))
        g = next(g for g in r["Services"] if g["id"] == "absolution_of_penitents")
        first = g["items"][0]
        self.assertEqual((first["type"], first["basis"]), ("psalm", "inferred"))
        self.assertEqual(r["Psalms"][first["index"]]["citation"], "Psalms 50.3")
        self.assertEqual(r["Psalms"][first["index"]]["printed"], "Psalms 50.3")

    def test_only_great_thursday(self):
        days = []
        for (readings, ids), (sv, _) in _served().items():
            if any(it["type"] == "psalm" and it["basis"] == "inferred"
                   for g in sv if g["id"] == "absolution_of_penitents" for it in g["items"]):
                days.append(ids)
        self.assertTrue(days)
        self.assertTrue(all("great_thursday" in ids for ids in days), days)


class TestStructure(unittest.TestCase):

    def test_the_lenten_weekday_mesedi(self):
        # Ծ, ՃԻԷ, ԼԷ, Հ, ՃԺԸ (p466.084-p467.034): Monday to Friday of Lent's first week.
        got = [psalms_of(compute(datetime.date(2026, 2, 16) + datetime.timedelta(days=k)),
                         "midday")[0] for k in range(5)]
        self.assertEqual([g.split(" ")[1].split(".")[0] for g in got],
                         ["50", "127", "37", "70", "118"])

    def test_an_ordinary_sundays_midday_psalm(self):
        # 64:2 on the Sundays after the Holy Cross of 2026 that keep no feast of their own.
        for d in (datetime.date(2026, 10, 4), datetime.date(2026, 10, 18)):
            self.assertIn("Psalms 64.2", psalms_of(compute(d), "midday"), d)


if __name__ == "__main__":
    unittest.main()
