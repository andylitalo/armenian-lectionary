"""The 1895 bases, the print's citations and the alignment, as served (#78, A2).

``armenian_lectionary/alignment.py`` serves ``ReadingsList`` and ``ReadingsRefs`` at the
1895 base of each printed reading, keeps the print's citation as ``printed``, and gives the
target ranges in ``alignment`` (KJV under ``en``, Nor Ejmiatsin under ``hy``), from
``data/print_alignment.json``, the projection of ``docs/sources/print-alignment.tsv``.
Needs no cache, no witness and no book text. The coverage sweep is ``test_print_serve``'s,
paid once.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import alignment, engine  # noqa: E402
from armenian_lectionary.alignment import PrintAlignment  # noqa: E402
from armenian_lectionary.print_citations import printed_readings  # noqa: E402
from dev.print_pass import align, align_project  # noqa: E402
from dev.print_pass.serve import source_citation  # noqa: E402
from tests.test_reading_services import readings_of  # noqa: E402

SPAN = ("start_chapter", "start_verse", "end_chapter", "end_verse")
RANGE_KEYS = ("usfm", *SPAN, "numbering", "fit")


def _day(iso, language="en"):
    return engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso),
                                              language=language)


def _ref(iso, printed, language="en"):
    """The ``ReadingsRefs`` entry of ``iso`` the print cites as ``printed``."""
    (ref,) = [r for r in _day(iso, language)["ReadingsRefs"] if r["printed"] == printed]
    return ref


def _ranges(ref):
    """``alignment`` as ``(usfm, c1, v1, c2, v2, numbering, fit)`` tuples."""
    return [tuple(a[k] for k in RANGE_KEYS) for a in ref["alignment"]]


class TestTheProjectionIsCurrent(unittest.TestCase):
    """``python -m dev.print_pass.align_project --check``."""

    def test_the_json_is_the_registers_projection(self):
        with open(alignment.PRINT_ALIGNMENT_PATH, encoding="utf-8") as f:
            self.assertEqual(f.read(), align_project.render_json(align.read()),
                             "run python -m dev.print_pass.align_project")

    def test_one_entry_per_register_entry(self):
        self.assertEqual(len(engine._PRINT_ALIGNMENT), len(align.entries(align.read())))


class TestCoverage(unittest.TestCase):
    """Every reading served in 1924-2532 is aligned, by exactly one entry per piece."""

    def test_every_served_reading_is_aligned(self):
        from tests.test_print_serve import _source_days
        pa = engine._PRINT_ALIGNMENT
        unaligned, ambiguous = set(), set()
        for readings, ids in _source_days():
            # The days hold the source's citations in served (NKJV) heads.
            for c in printed_readings([source_citation(r) for r in readings], ids):
                if pa.align(c, ids) is None:
                    unaligned.add(c)
                for ref in engine._parse_citation_ref(c):
                    found = [e for e in pa._by_served.get(alignment.label(ref), ())
                             if e.ids & set(ids)]
                    if len(found) > 1:
                        ambiguous.add((alignment.label(ref), tuple(ids)))
        self.assertEqual(unaligned, set())
        self.assertEqual(ambiguous, set())


class TestTheResponse(unittest.TestCase):

    def test_every_entry_carries_the_new_keys(self):
        for lang in ("en", "hy"):
            for ref in _day("2026-04-05", lang)["ReadingsRefs"]:
                self.assertEqual(list(ref), ["book", *SPAN, "citation", "printed", "correction",
                                             "kind", "ranges", "mid_verse", "alignment"])
                for a in ref["alignment"]:
                    self.assertEqual(tuple(a), RANGE_KEYS)

    def test_readings_list_and_refs_serve_the_base(self):
        # Sixth Sunday of Eastertide: the print numbers it 27.36, but its incipit «Եւ հանեալ»
        # opens the 1895's 27:35 (p494.022).
        got = _day("2026-05-10")
        i = got["ReadingsList"].index("Matthew 27.35-50")
        ref = got["ReadingsRefs"][i]
        self.assertEqual((ref["citation"], ref["printed"]), ("Matthew 27.35-50", "Matthew 27.36-50"))
        self.assertEqual((ref["start_chapter"], ref["start_verse"], ref["end_verse"]), (27, 35, 50))
        self.assertEqual(_ranges(ref), [("MAT", 27, 35, 27, 50, "kjv", "exact")])
        (group,) = [g for g in got["Services"] if i in [r["index"] for r in readings_of(g)]]
        self.assertEqual(group["id"], "evening")

    def test_daniel_is_one_reading_with_two_english_ranges(self):
        # The print cites it in rubric prose, 3.1 to 90 (p480.058-066, p550.065-068).
        for iso in ("2026-01-05", "2026-04-04"):
            ref = _ref(iso, "Daniel 3.1-90")
            self.assertEqual(ref["citation"], "Daniel 3.1-90")
            self.assertEqual(ref["mid_verse"], [])
            self.assertEqual(_ranges(ref), [("DAN", 3, 1, 3, 23, "kjv", "exact"),
                                            ("S3Y", 1, 1, 1, 68, "kjv", "approximate")])

    def test_a_cento_is_served_as_its_pieces(self):
        got = _day("2026-03-29")       # Palm Sunday
        ref = _ref("2026-03-29", "Song of Solomon 2.8-6.11")
        self.assertEqual(ref["citation"], "Song of Solomon 2.8-16, Song of Solomon 4.16, "
                                          "Song of Solomon 6.8-11")
        self.assertIn(ref["citation"], got["ReadingsList"])
        self.assertEqual(ref["mid_verse"], ["end", "inner"])

    def test_an_unchanged_citation_keeps_its_text(self):
        ref = _ref("2026-06-01", "Romans 15.30-16.2")
        self.assertEqual(ref["citation"], ref["printed"])
        self.assertEqual(ref["mid_verse"], [])
        self.assertEqual(_ranges(ref), [("ROM", 15, 30, 16, 2, "kjv", "exact")])
        # The Gospel starts inside 10:26 (p507.009): flagged, its numbers unchanged.
        ref = _ref("2026-06-01", "Matthew 10.26-33")
        self.assertEqual((ref["citation"], ref["mid_verse"]), ("Matthew 10.26-33", ["start"]))

    def test_the_armenian_serves_the_same_base(self):
        en, hy = _day("2026-05-10"), _day("2026-05-10", "hy")
        self.assertIn("Աւետարան ըստ Մատթէոսի 27.35-50", hy["ReadingsList"])
        for e, h in zip(en["ReadingsRefs"], hy["ReadingsRefs"]):
            self.assertEqual({k: v for k, v in e.items() if k != "alignment"},
                             {k: v for k, v in h.items() if k != "alignment"})

    def test_alignment_follows_the_language(self):
        en = _ref("2026-01-05", "Daniel 3.1-90")
        hy = _ref("2026-01-05", "Daniel 3.1-90", "hy")
        self.assertEqual(_ranges(en), [("DAN", 3, 1, 3, 23, "kjv", "exact"),
                                       ("S3Y", 1, 1, 1, 68, "kjv", "approximate")])
        self.assertEqual(_ranges(hy), [("DAN", 3, 1, 3, 90, "ne", "exact")])

    def test_services_point_at_the_same_places(self):
        # The base never moves a reading, so Services' indexes are the print's.
        for iso in ("2026-03-29", "2026-04-05", "2026-01-05", "2023-04-07"):
            got = _day(iso)
            n = len(got["ReadingsRefs"])
            self.assertEqual(n, len(got["ReadingsList"]), iso)
            self.assertEqual({r["index"] for s in got["Services"] for r in readings_of(s)},
                             set(range(n)), iso)


class TestPins(unittest.TestCase):
    """The answers known independently of the aligner (alignment-design.md section 3.3),
    and the rulings, as served."""

    PINS = {
        # (date, printed): (served citation, mid_verse, en alignment)
        ("2001-01-20", "Wisdom 6.2-10"): ("Wisdom 6.2-10", [],
                                          [("WIS", 6, 1, 6, 9, "kjv", "exact")]),
        ("2001-05-20", "Mark 8.27-9.12"): ("Mark 8.27-9.12", [],
                                           [("MRK", 8, 27, 9, 13, "kjv", "exact")]),
        # The 1895's 14:9 holds a plus the KJV lacks (#122's word-level scan).
        ("2001-05-08", "Acts 14.7-17"): ("Acts 14.7-17", [],
                                         [("ACT", 14, 8, 14, 18, "kjv", "partial")]),
        # Printed 27.36, read from 27:35's first word (p494.022).
        ("2026-05-10", "Matthew 27.36-50"): ("Matthew 27.35-50", [],
                                             [("MAT", 27, 35, 27, 50, "kjv", "exact")]),
        # The heading verse is counted (decision 4): KJV 38:1 opens the range.
        ("2001-03-20", "Job 38.1-39.35"): ("Job 38.1-39.35", [],
                                           [("JOB", 38, 1, 40, 5, "kjv", "partial")]),
        # A maintainer's decision: the reading includes 8:48.
        ("2001-11-11", "Luke 8.48-57"): ("Luke 8.48-57", [],
                                         [("LUK", 8, 48, 8, 56, "kjv", "exact")]),
        # The doxology the KJV files at 16:25-27: two ranges.
        ("2001-02-25", "Romans 13.11-14.25"): (
            "Romans 13.11-14.25", [], [("ROM", 13, 11, 14, 23, "kjv", "exact"),
                                       ("ROM", 16, 25, 16, 27, "kjv", "exact")]),
        ("2001-08-21", "Esther 10.4-9"): ("Esther 10.4-9", [],
                                          [("ESG", 10, 4, 10, 9, "kjv", "exact")]),
        ("2001-03-08", "1 Samuel 3.21-4.18"): ("1 Samuel 3.21-4.18", ["start"],
                                               [("1SA", 4, 1, 4, 18, "kjv", "partial")]),
        # The three Hosea 14 printings: Sophia's 14.6-9 and the virgins' 14.6-8 are one
        # base; Demetrios's 14.9-10 is its own.
        ("2001-02-01", "Hosea 14.6-9"): ("Hosea 14.6-8", [],
                                         [("HOS", 14, 5, 14, 7, "kjv", "partial")]),
        ("2001-09-25", "Hosea 14.6-8"): ("Hosea 14.6-8", [],
                                         [("HOS", 14, 5, 14, 7, "kjv", "partial")]),
        ("2001-11-13", "Hosea 14.9-10"): ("Hosea 14.9-10", [],
                                          [("HOS", 14, 8, 14, 9, "kjv", "exact")]),
        # One citation, two propers: Sarkis's printing reads into 41:4.
        ("2001-02-10", "Isaiah 41.1-3"): ("Isaiah 41.1-4", ["end"],
                                          [("ISA", 41, 1, 41, 3, "kjv", "partial")]),
        ("2001-07-09", "Isaiah 41.1-3"): ("Isaiah 41.1-3", [],
                                          [("ISA", 41, 1, 41, 3, "kjv", "exact")]),
        # The Song's Armenian addition has no KJV verses: kept in the 1895's numbers.
        ("2001-06-19", "Song of Solomon 8.14, Song of Solomon 9.1-6"): (
            "Song of Solomon 8.14, Song of Solomon 9.1-6", [],
            [("SNG", 8, 14, 8, 14, "kjv", "exact"), ("SNG", 9, 1, 9, 6, "grabar", "exact")]),
    }

    def test_pins(self):
        for (iso, printed), (citation, mid_verse, ranges) in self.PINS.items():
            ref = _ref(iso, printed)
            self.assertEqual((ref["citation"], ref["mid_verse"], _ranges(ref)),
                             (citation, mid_verse, ranges), (iso, printed))

    def test_malachi_4_in_the_septuagints_order(self):
        # The 1895 reads 4:5-6 then 4:4: two KJV ranges; NE prints that order as 4:4-6.
        en = _ref("2026-01-15", "Malachi 4.5-7")
        hy = _ref("2026-01-15", "Malachi 4.5-7", "hy")
        self.assertEqual(en["citation"], "Malachi 4.5-6, Malachi 4.4")
        self.assertEqual(_ranges(en), [("MAL", 4, 5, 4, 6, "kjv", "exact"),
                                       ("MAL", 4, 4, 4, 4, "kjv", "exact")])
        self.assertEqual(_ranges(hy), [("MAL", 4, 4, 4, 6, "ne", "exact")])

    def test_the_lamentations_cento(self):
        ref = _ref("2026-08-06", "Lamentations 3.22-56")
        self.assertEqual(ref["citation"], "Lamentations 3.22-34, Lamentations 4.20, "
                                          "Lamentations 3.55-56")
        self.assertEqual(ref["mid_verse"], ["end", "inner"])
        # The top-level span is the first piece only.
        self.assertEqual(tuple(ref[k] for k in SPAN), (3, 22, 3, 34))
        self.assertEqual(_ranges(ref), [("LAM", 3, 22, 3, 34, "kjv", "exact"),
                                        ("LAM", 4, 20, 4, 20, "kjv", "exact"),
                                        ("LAM", 3, 55, 3, 56, "kjv", "exact")])

    def test_the_midday_song_cento(self):
        # Palm Sunday's Midday 1.1-2.3 (p471.086): six excerpts; the KJV numbers chapter 1
        # one higher.
        en = _ref("2026-03-29", "Song of Solomon 1.1-2.3")
        hy = _ref("2026-03-29", "Song of Solomon 1.1-2.3", "hy")
        self.assertEqual(en["citation"], "Song of Solomon 1.1-4, Song of Solomon 1.6, Song of "
                                         "Solomon 1.9-11, Song of Solomon 1.2, Song of Solomon "
                                         "5.10, Song of Solomon 2.3")
        self.assertEqual(en["mid_verse"], ["inner"])
        self.assertEqual(_ranges(en), [("SNG", 1, 2, 1, 5, "kjv", "exact"),
                                       ("SNG", 1, 7, 1, 7, "kjv", "exact"),
                                       ("SNG", 1, 10, 1, 12, "kjv", "exact"),
                                       ("SNG", 1, 3, 1, 3, "kjv", "exact"),
                                       ("SNG", 5, 10, 5, 10, "kjv", "exact"),
                                       ("SNG", 2, 3, 2, 3, "kjv", "exact")])
        self.assertEqual([r[:5] for r in _ranges(hy)],
                         [("SNG", 1, 1, 1, 4), ("SNG", 1, 6, 1, 6), ("SNG", 1, 9, 1, 11),
                          ("SNG", 1, 2, 1, 2), ("SNG", 5, 10, 5, 10), ("SNG", 2, 3, 2, 3)])

    def test_the_languages_may_need_different_numbers_of_ranges(self):
        # Proverbs 15.27-32: the 1895 interleaves verses the KJV files in chapter 16, so the
        # KJV needs seven ranges; NE holds it as one.
        en = _ref("2026-10-19", "Proverbs 15.27-32")
        hy = _ref("2026-10-19", "Proverbs 15.27-32", "hy")
        self.assertEqual([r[:5] for r in _ranges(en)],
                         [("PRO", 16, 6, 16, 6), ("PRO", 15, 28, 15, 28), ("PRO", 16, 7, 16, 7),
                          ("PRO", 15, 29, 15, 29), ("PRO", 16, 8, 16, 9),
                          ("PRO", 15, 30, 15, 30), ("PRO", 15, 32, 15, 32)])
        self.assertEqual([r[:5] for r in _ranges(hy)], [("PRO", 15, 27, 15, 32)])
        self.assertEqual((en["citation"], en["ranges"]), (hy["citation"], hy["ranges"]))

    def test_azariah_in_armenian_is_nor_ejmiatsins_daniel(self):
        ref = _ref("2026-04-04", "Daniel 3.1-90", "hy")
        self.assertEqual(_ranges(ref), [("DAN", 3, 1, 3, 90, "ne", "exact")])

    def test_the_songs_addition_in_armenian(self):
        ref = _ref("2001-06-19", "Song of Solomon 8.14, Song of Solomon 9.1-6", "hy")
        self.assertEqual(_ranges(ref), [("SNG", 8, 14, 8, 14, "ne", "exact"),
                                        ("SNG", 9, 1, 9, 6, "grabar", "exact")])


class TestPieces(unittest.TestCase):
    """How a citation of several pieces takes its entries' flags."""

    def _pa(self, **flags):
        target = {"usfm": "LUK", "start_chapter": 1, "start_verse": 1, "end_chapter": 1,
                  "end_verse": 1, "numbering": "kjv", "fit": "exact"}
        return PrintAlignment(
            alignment.Entry(served, frozenset(), None, tuple(p), {"kjv": (target,),
                                                                   "ne": (target,)})
            for served, p in flags.items())

    def test_an_inner_edge_is_inner(self):
        pa = self._pa(**{"Luke 1.1-4": ["start", "end"], "Luke 1.6": ["start", "end"]})
        self.assertEqual(pa.align("Luke 1.1-4, Luke 1.6", []).mid_verse,
                         ["start", "end", "inner"])
        pa = self._pa(**{"Luke 1.1-4": ["end"], "Luke 1.6": []})
        self.assertEqual(pa.align("Luke 1.1-4, Luke 1.6", []).mid_verse, ["inner"])

    def test_a_piece_with_no_entry_aligns_nothing(self):
        pa = self._pa(**{"Luke 1.1-4": []})
        self.assertIsNone(pa.align("Luke 1.1-4, Luke 1.6", []))


class TestFitsPerRange(unittest.TestCase):
    """A register fit cell is one fit for every range of its cell, or one per range, joined
    by `` + `` in the ranges' order (``align.range_fits``)."""

    ROW = {"line": "", "served": "Daniel 3.1-90", "kjv": "DAN 3:1-23 + S3Y 1:1-68",
           "ne": "DAN 3:1-90"}

    def test_one_fit_is_every_ranges(self):
        self.assertEqual(align.range_fits("exact", 3), ["exact"] * 3)

    def test_a_list_gives_each_range_its_own(self):
        got = align_project._ranges(dict(self.ROW, kjv_fit="exact + approximate"), "kjv")
        self.assertEqual([(r["usfm"], r["fit"]) for r in got],
                         [("DAN", "exact"), ("S3Y", "approximate")])
        got = align_project._ranges(dict(self.ROW, ne_fit="exact"), "ne")
        self.assertEqual([(r["usfm"], r["end_verse"], r["fit"]) for r in got],
                         [("DAN", 90, "exact")])

    def test_an_empty_cell_is_not_exact(self):
        self.assertFalse(align.all_exact({"kjv": "", "kjv_fit": ""}, "kjv"))

    def test_a_list_that_does_not_match_the_ranges_is_refused(self):
        for cell in ("exact + exact + exact", "exact + nearly", "nearly"):
            with self.assertRaises(ValueError, msg=cell):
                align.range_fits(cell, 2)

    def test_the_runtime_serves_each_ranges_fit(self):
        rows = [dict(self.ROW, kjv_fit="exact + approximate", ne_fit="exact")]
        (e,) = align_project.projection(
            [dict(r, ids="", to="", flags="") for r in rows])["entries"]
        pa = PrintAlignment([alignment.Entry(e["served"], frozenset(), None,
                                             tuple(e["mid_verse"]),
                                             {c: tuple(e[c]) for c in ("kjv", "ne")})])
        got = pa.align("Daniel 3.1-90", [])
        self.assertEqual([t["fit"] for t in got.targets["kjv"]], ["exact", "approximate"])
        self.assertEqual([t["fit"] for t in got.targets["ne"]], ["exact"])


class TestAThinCheckout(unittest.TestCase):
    """Without ``print_alignment.json`` the print's citations are served, with ``mid_verse``
    and ``alignment`` ``None``."""

    def test_no_projection(self):
        shipped = engine._PRINT_ALIGNMENT
        engine._PRINT_ALIGNMENT = alignment.load("/nonexistent/print_alignment.json")
        try:
            got = _day("2026-05-10")
        finally:
            engine._PRINT_ALIGNMENT = shipped
        self.assertIn("Matthew 27.36-50", got["ReadingsList"])
        for ref in got["ReadingsRefs"]:
            self.assertEqual(ref["citation"], ref["printed"])
            self.assertIsNone(ref["mid_verse"])
            self.assertIsNone(ref["alignment"])


if __name__ == "__main__":
    unittest.main()
