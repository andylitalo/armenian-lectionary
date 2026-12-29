"""Unit tests for the structured ``ReadingsRefs`` citation parser (engine.py).

Pure-function tests over ``_parse_citation_ref``/``_build_readings_refs``, plus a
corpus-wide smoke test over every citation the engine actually serves 2001-2027.
Self-contained: no ground-truth cache needed.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import compute_armenian_lectionary  # noqa: E402
from armenian_lectionary import engine  # noqa: E402
from tests.test_reading_services import readings_of  # noqa: E402


# Every served citation that names two ranges: the Song of Songs with its chapter 9 (#79).
# The source's Daniel/Azariah composite is served as the print cites it, Daniel 3.1-90.
COMPOSITES = {"Song of Solomon 4.9-15, Song of Solomon 9.6",
              "Song of Solomon 8.14, Song of Solomon 9.1-6"}
SPAN = ("book", "start_chapter", "start_verse", "end_chapter", "end_verse")
KEYS = (*SPAN, "citation", "printed", "correction", "kind", "ranges", "mid_verse", "alignment")


class TestParseCitationRef(unittest.TestCase):
    def test_single_verse(self):
        self.assertEqual(
            engine._parse_citation_ref("John 3.16"),
            [{"book": "John", "start_chapter": 3, "start_verse": 16,
              "end_chapter": 3, "end_verse": 16, "citation": "John 3.16"}])

    def test_same_chapter_range(self):
        self.assertEqual(
            engine._parse_citation_ref("Daniel 3.1-23"),
            [{"book": "Daniel", "start_chapter": 3, "start_verse": 1,
              "end_chapter": 3, "end_verse": 23, "citation": "Daniel 3.1-23"}])

    def test_cross_chapter_range(self):
        self.assertEqual(
            engine._parse_citation_ref("Job 9.1-10.2"),
            [{"book": "Job", "start_chapter": 9, "start_verse": 1,
              "end_chapter": 10, "end_verse": 2, "citation": "Job 9.1-10.2"}])

    def test_multiword_book_head(self):
        ref = engine._parse_citation_ref("Song of Solomon 6.3-8")[0]
        self.assertEqual(ref["book"], "Song of Solomon")
        self.assertEqual((ref["start_chapter"], ref["start_verse"]), (6, 3))
        self.assertEqual((ref["end_chapter"], ref["end_verse"]), (6, 8))

    def test_numbered_nkjv_head(self):
        ref = engine._parse_citation_ref("1 John 4.1-6")[0]
        self.assertEqual(ref["book"], "1 John")
        self.assertEqual((ref["start_chapter"], ref["start_verse"]), (4, 1))

    def test_source_head_is_not_a_served_head(self):
        # ReadingsRefs is parsed from the served (NKJV-headed) citations, so a source
        # head reaching the parser means the rename was skipped: fail, do not serve it.
        with self.assertRaises(ValueError):
            engine._parse_citation_ref("St. Paul's Epistle to the Hebrews 12.18-27")

    def test_azariah_composite_splits_and_shares_citation(self):
        citation = "Daniel 3.1-23, Azariah. 1-68"
        refs = engine._parse_citation_ref(citation)
        self.assertEqual(len(refs), 2)
        self.assertEqual(refs[0]["book"], "Daniel")
        self.assertEqual((refs[0]["start_chapter"], refs[0]["start_verse"],
                          refs[0]["end_chapter"], refs[0]["end_verse"]), (3, 1, 3, 23))
        # Azariah is single-chapter: the bare "1-68" tail (no dot) defaults chapter to 1.
        self.assertEqual(refs[1]["book"], "Azariah")
        self.assertEqual((refs[1]["start_chapter"], refs[1]["start_verse"],
                          refs[1]["end_chapter"], refs[1]["end_verse"]), (1, 1, 1, 68))
        # Both sub-refs carry the original, unsplit citation as their back-pointer.
        self.assertEqual(refs[0]["citation"], citation)
        self.assertEqual(refs[1]["citation"], citation)

    def test_song_with_its_chapter_9_splits_into_two_pieces(self):
        # The Armenian addition after 8:14, served as chapter 9 (#79).
        citation = "Song of Solomon 4.9-15, Song of Solomon 9.6"
        refs = engine._parse_citation_ref(citation)
        self.assertEqual([(r["book"], r["start_chapter"], r["start_verse"], r["end_chapter"],
                           r["end_verse"], r["citation"]) for r in refs],
                         [("Song of Solomon", 4, 9, 4, 15, citation),
                          ("Song of Solomon", 9, 6, 9, 6, citation)])

    def test_unrecognized_book_raises(self):
        with self.assertRaises(ValueError):
            engine._parse_citation_ref("Nonesuch 1.1")

    def test_unparseable_tail_raises(self):
        with self.assertRaises(ValueError):
            engine._parse_citation_ref("John chapter three")


class TestBuildReadingsRefs(unittest.TestCase):
    def test_empty_list(self):
        self.assertEqual(engine._build_readings_refs([]), [])

    def test_one_entry_per_citation(self):
        refs = engine._build_readings_refs(["John 3.16", "Mark 1.1-8"])
        self.assertEqual([r["book"] for r in refs], ["John", "Mark"])
        self.assertEqual([len(r["ranges"]) for r in refs], [1, 1])

    def test_the_composite_is_one_entry_with_its_ranges(self):
        citation = "Daniel 3.1-23, Azariah. 1-68"
        (ref,) = engine._build_readings_refs([citation])
        self.assertEqual(ref["citation"], citation)
        self.assertEqual([r["book"] for r in ref["ranges"]], ["Daniel", "Azariah"])
        # The top-level span is the first range.
        self.assertEqual((ref["book"], ref["start_chapter"], ref["start_verse"],
                          ref["end_chapter"], ref["end_verse"]), ("Daniel", 3, 1, 3, 23))


class TestReadingsRefsCorpus(unittest.TestCase):
    """Every citation the engine actually serves, 2001-2027, must parse without error
    and stay aligned with ReadingsList -- mirrors the 1,125-citation audit done while
    designing this parser."""

    def test_every_served_citation_parses(self):
        d = datetime.date(2001, 1, 1)
        end = datetime.date(2027, 12, 31)
        one = datetime.timedelta(days=1)
        no_service = set()
        while d <= end:
            result = compute_armenian_lectionary(d)
            refs = result.get("ReadingsRefs", [])
            readings_list = result.get("ReadingsList", [])
            if not readings_list:
                self.assertEqual(refs, [], f"non-empty ReadingsRefs on aliturgical {d}")
            else:
                # One entry per ReadingsList entry, in its order; a composite (the Song with
                # its chapter 9) is one entry whose "ranges" hold its two.
                self.assertEqual([r["citation"] for r in refs], readings_list,
                                 f"ReadingsRefs diverges from ReadingsList on {d}")
                for r in refs:
                    self.assertEqual(tuple(r), KEYS, d)
                    self.assertIn(r["kind"], {"old_testament", "acts", "epistle", "gospel"})
                    self.assertEqual({k: r[k] for k in SPAN}, r["ranges"][0], d)
                    # The print's composites name two ranges; a reading whose 1895 base is
                    # a list (a cento, Malachi 4's order) names each of its pieces.
                    self.assertEqual(len(r["ranges"]), len(r["citation"].split(", ")), d)
                    if r["printed"] == r["citation"]:
                        self.assertEqual(len(r["ranges"]),
                                         2 if r["citation"] in COMPOSITES else 1, d)
                for g in result["Services"]:
                    if g["id"] is None:
                        no_service |= {readings_list[x["index"]] for x in readings_of(g)}
            d += one
        # services.DECLINED is empty: every reading has a service (IR-17 gives Palm
        # Sunday's John 12.44-50 the Opening of the Doors).
        self.assertEqual(no_service, set())


class TestReadingsRefsLanguageIndependence(unittest.TestCase):
    DATE = datetime.date(2026, 4, 5)  # Easter: a validated-table day

    def test_book_stays_english_under_hy(self):
        en = compute_armenian_lectionary(self.DATE, language="en")
        hy = compute_armenian_lectionary(self.DATE, language="hy")
        # All but ``alignment``, which is in the language's Bible's numbering.
        self.assertEqual([{k: v for k, v in r.items() if k != "alignment"}
                          for r in en["ReadingsRefs"]],
                         [{k: v for k, v in r.items() if k != "alignment"}
                          for r in hy["ReadingsRefs"]])
        self.assertNotEqual(en["ReadingsRefs"], hy["ReadingsRefs"])
        self.assertTrue(any("Աւետարան" in r for r in hy["ReadingsList"]))
        self.assertTrue(any(ref["book"] == "John" for ref in hy["ReadingsRefs"]))

    def test_aliturgical_day_yields_empty_refs(self):
        result = compute_armenian_lectionary(datetime.date(2001, 1, 1))
        if not result.get("ReadingsList"):
            self.assertEqual(result["ReadingsRefs"], [])


if __name__ == "__main__":
    unittest.main()
