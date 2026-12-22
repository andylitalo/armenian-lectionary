"""The alignment register (#78): for every served reading, its 1895 Grabar base and the
ranges a consumer fetches it by in the KJV's and Nor Ejmiatsin's numbering.

``docs/sources/print-alignment.tsv`` is written by ``python -m dev.print_pass.align
--draft`` and reviewed by hand. Nothing at runtime reads it yet. CI needs no witness text:
the register's own invariants, its coverage (on the engine sweep ``test_print_serve``
already pays for) and its bounds (``tests/data/*_verse_counts.json``) need none. Where the
witnesses and grabar-ocr's book text are to hand, the draft is re-built and must reproduce
the register byte for byte.
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.print_citations import served_readings  # noqa: E402
from dev.print_pass import align, align_witness as wit, text  # noqa: E402
from dev.print_pass.serve import source_citation  # noqa: E402


def _rows():
    return align.read()


class TestTheWitnessLoader(unittest.TestCase):
    """A chapter page of arak29 may label two runs of verses alike; neither is dropped."""

    PAGES = {
        "tSong_8.htm": [(8, 1), (8, 2), (8, 14), (8, 1), (8, 2)],
        "tProv_24.htm": [(24, 1), (24, 2), (24, 3), (24, 1), (24, 2)],
    }

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        for name, labels in self.PAGES.items():
            cells = "".join(
                f"<tr><td bgcolor='#FFFFCC'><b>{c}:{v}</b> "
                f"<a title='Eng: word'>բառ{i}</a></td></tr>"
                for i, (c, v) in enumerate(labels))
            with open(os.path.join(self.dir.name, name), "w", encoding="utf-8") as f:
                f.write(f"<html><table>{cells}</table></html>")
        patch = mock.patch.dict(os.environ, {"ARAK29_DIR": self.dir.name})
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(self.dir.cleanup)
        wit.arak.cache_clear()
        self.addCleanup(wit.arak.cache_clear)

    def test_the_songs_second_run_is_chapter_9(self):
        song = wit.arak("Song of Solomon")
        self.assertEqual(len(song), 5)
        self.assertEqual([song[k].text for k in ((8, 1), (8, 2), (8, 14), (9, 1), (9, 2))],
                         [f"բառ{i}" for i in range(5)])
        self.assertEqual(wit.ordered(song), [(8, 1), (8, 2), (8, 14), (9, 1), (9, 2)])
        self.assertEqual(wit.verse_counts(song), {8: 14, 9: 2})

    def test_another_repeated_label_keeps_its_place(self):
        prov = wit.arak("Proverbs")
        self.assertEqual(len(prov), 5)
        self.assertEqual(prov[(24, 1001)].text, "բառ3")
        self.assertEqual(prov[(24, 1002)].text, "բառ4")
        self.assertEqual(wit.ordered(prov), [(24, 1), (24, 2), (24, 3), (24, 1001), (24, 1002)])
        self.assertEqual(wit.verse_counts(prov), {24: 3})


class TestPartialVerses(unittest.TestCase):
    """Where the print's words sit in their verses gives the partial flags (#121 review)."""

    def test_a_start_after_more_than_dropped_words_is_partial(self):
        self.assertEqual(align.partial_start([]), "")
        self.assertEqual(align.partial_start(["եւ"]), "")                 # a conjunction
        self.assertEqual(align.partial_start(["այսպէս", "ասէ", "տէր"]), "")  # a formula
        self.assertEqual(align.partial_start(["որդեակ", "իմ"]), "")
        self.assertEqual(align.partial_start(["չ", "ի"]), "")              # split letters
        self.assertEqual(align.partial_start(["բառ", "բառ"]), "partial")
        self.assertEqual(align.partial_start(["այսպէս", "ասէ", "տէր", "բառ", "բառ"]), "partial")

    def test_a_dropped_temporal_clause_is_not_partial(self):
        # The maintainer, 2026-12-22: the Ezekiel 3:16 type, like a formula.
        self.assertEqual(align.partial_start(["եւ", "եղեւ", "յետ", "բառ", "բառ"]), "temporal")
        self.assertEqual(align.partial_start(["եւ", "եղեւ", "յետ"] + ["բառ"] * 9), "partial")

    def test_the_songs_speaker_rubric_is_not_partial(self):
        rubric = align.song_rubric("Song of Solomon", "Հարսնն ասէ. Բառ բառ:")
        self.assertEqual(rubric, ["հարսնն", "ասէ"])
        self.assertEqual(align.partial_start(rubric, rubric), "")
        self.assertEqual(align.partial_start(rubric + ["բառ", "բառ"], rubric), "partial")
        self.assertEqual(align.song_rubric("Isaiah", "Հարսնն ասէ. Բառ:"), [])

    def test_an_end_more_than_two_words_short_is_partial(self):
        self.assertFalse(align.partial_end(["բառ", "բառ"], False))
        self.assertTrue(align.partial_end(["բառ", "բառ", "բառ"], False))
        # An epistle's subscription is not read.
        self.assertFalse(align.partial_end(["առ", "բառ", "գրեցաւ", "բառ"], True))
        self.assertTrue(align.partial_end(["առ", "բառ", "գրեցաւ", "բառ"], False))

    def test_an_explicit_that_recurs_in_its_verse_ends_at_the_last(self):
        vm = {(1, 1): wit.Verse("", ["սկիզբն", "վերջն", "մէջն", "վերջն"], pos=0)}
        self.assertEqual(wit.locate(vm, {1}, ["վերջն"], (1, 1), "end")["widx"], 3)
        self.assertEqual(wit.locate(vm, {1}, ["վերջն"], (1, 1), "start")["widx"], 1)


class TestTheRegister(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _rows()

    def test_columns(self):
        with open(align.REGISTER, encoding="utf-8") as f:
            self.assertEqual(f.readline().rstrip("\n").split("\t"), list(align.COLUMNS))

    def test_one_row_per_printed_line_and_served_sub_reference(self):
        keys = [(r["line"], r["served"]) for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))
        expected = align.expected_keys()
        self.assertEqual(sorted(set(keys)), sorted(expected))
        self.assertEqual(list(dict.fromkeys(keys)), expected)

    def test_vocabularies(self):
        for r in self.rows:
            self.assertIn(r["check"], align.CHECKS, r)
            self.assertLessEqual(set(filter(None, r["flags"].split(","))), set(align.FLAGS), r)
            for col in ("grabar", "kjv", "ne"):
                self.assertTrue(align.parse_cell(r[col]), (col, r))
            for lang in align.LANGUAGES:
                self.assertIn(r[f"{lang}_fit"], align.FITS, r)
            if r["words"]:
                self.assertTrue(align.parse_cell(r["words"]), r)

    def test_only_an_identity_row_is_auto(self):
        for r in self.rows:
            if r["check"] == "auto":
                for col in ("grabar",) + align.LANGUAGES:
                    self.assertTrue(align.is_identity(r, col), (col, r))
                self.assertEqual((r["flags"], r["kjv_fit"], r["ne_fit"]), ("", "exact", "exact"), r)

    def test_every_reviewed_row_says_why(self):
        for r in self.rows:
            if r["check"] != "auto":
                self.assertTrue(r["note"], r)

    def test_to_is_the_base_where_it_differs_from_the_served_citation(self):
        for r in self.rows:
            self.assertEqual(r["to"], align.to_cell(r), r)
            if r["to"]:
                self.assertEqual(r["to"], align.citation(r["grabar"]), r)

    def test_ids_are_observances(self):
        for r in self.rows:
            for i in filter(None, r["ids"].split("|")):
                self.assertIn(i, engine._OBSERVANCE_CATALOG, r)

    def test_printings_of_one_entry_agree(self):
        seen = {}
        for r in self.rows:
            val = tuple(r[c] for c in ("grabar", "flags", "kjv", "kjv_fit", "ne", "ne_fit"))
            seen.setdefault((r["served"], r["ids"]), set()).add(val)
        self.assertEqual({k: v for k, v in seen.items() if len(v) > 1}, {})

    def test_only_the_songs_addition_is_in_armenian_numbering(self):
        for r in self.rows:
            for lang in align.LANGUAGES:
                for s in align.parse_cell(r[lang]):
                    if s.armenian:
                        self.assertEqual((s.code, s.c1, s.c2), ("SNG", 9, 9), r)

    def test_ranges_run_forward_inside_their_books(self):
        bounds = {col: align.read_verse_counts(col) for col in align.VERSE_COUNTS}
        for r in self.rows:
            for col in bounds:
                for s in align.parse_cell(r[col]):
                    where = (col, r["line"], r["served"], r[col])
                    self.assertLessEqual((s.c1, s.v1), (s.c2, s.v2), where)
                    if s.armenian:
                        continue
                    vc = bounds[col][s.code]
                    if col == "grabar" and s.code == "EST" and s.c1 == 10:
                        continue                 # arak29 has no Esther 5-10 (a ruling keeps it)
                    for c, v in ((s.c1, s.v1), (s.c2, s.v2)):
                        self.assertIn(c, vc, where)
                        self.assertTrue(1 <= v <= vc[c], where)

    def test_pins(self):
        # Answers known apart from the machine (design section 3.3, and the maintainer's
        # decisions): the served sub-reference -> (base, KJV, NE, check).
        pins = {
            "Wisdom 6.2-10": ("WIS 6:2-10", "WIS 6:1-9", "WIS 6:1-10", "confirmed"),
            "Mark 8.27-9.12": ("MRK 8:27-9:12", "MRK 8:27-9:13", "MRK 8:27-9:12", "confirmed"),
            "Acts 14.7-17": ("ACT 14:7-17", "ACT 14:8-18", "ACT 14:7-17", "confirmed"),
            "Job 38.1-39.35": ("JOB 38:1-39:35", "JOB 38:1-40:5", "JOB 38:1-39:35", "decided"),
            "Luke 8.48-57": ("LUK 8:48-57", "LUK 8:48-56", "LUK 8:48-56", "decided"),
            "Romans 13.11-14.25": ("ROM 13:11-14:25", "ROM 13:11-14:23 + ROM 16:25-27",
                                   "ROM 13:11-14:26", "confirmed"),
            "Esther 10.4-9": ("EST 10:4-9", "ESG 10:4-9", "EST 10:4-9", "decided"),
            "Azariah 1.1-68": ("DAN 3:24-90", "S3Y 1:1-68", "DAN 3:24-90", "decided"),
            "Malachi 4.5-7": ("MAL 4:5-6 + MAL 4:4", "MAL 4:5-6 + MAL 4:4", "MAL 4:4-6",
                              "decided"),
            "Hosea 14.6-9": ("HOS 14:6-8", "HOS 14:5-7", "HOS 14:6-9", "confirmed"),
            "Hosea 14.6-8": ("HOS 14:6-8", "HOS 14:5-7", "HOS 14:6-9", "confirmed"),
            "Hosea 14.9-10": ("HOS 14:9-10", "HOS 14:8-9", "HOS 14:9-10", "confirmed"),
            "Song of Solomon 9.1-6": ("SNG 9:1-6", "armenian SNG 9:1-6", "armenian SNG 9:1-6",
                                      "decided"),
        }
        ents = align.entries(self.rows)
        for served, want in pins.items():
            r = ents[(served, "")]
            self.assertEqual((r["grabar"], r["kjv"], r["ne"], r["check"]), want, served)
        self.assertEqual(ents[("Azariah 1.1-68", "")]["kjv_fit"], "approximate")
        # The #121 review and the maintainer's rulings of 2026-12-22: the served
        # sub-reference -> (flags, KJV, KJV fit).
        pins = {
            "Luke 9.37-44": ("partial-end", "LUK 9:37-43", "exact"),
            "Luke 9.44-50": ("partial-start", "LUK 9:43-50", "exact"),
            "1 Samuel 3.21-4.18": ("partial-start", "1SA 4:1-18", "partial"),
            "Isaiah 45.16-26": ("", "ISA 45:17-25", "partial"),
            "Proverbs 15.27-32": ("partial-start", "PRO 16:6 + PRO 15:28 + PRO 16:7 + PRO 15:29 "
                                  "+ PRO 16:8-9 + PRO 15:30 + PRO 15:32", "exact"),
            "Romans 16.17-27": ("", "ROM 16:17-23 + ROM 16:25-27", "exact"),
            "Malachi 3.1-2": ("partial-end", "MAL 3:1-2", "exact"),
            "Colossians 3.15-4.4": ("partial-start", "COL 3:15-4:4", "exact"),
            "Ezekiel 3.16-19": ("", "EZK 3:16-19", "exact"),
            "Proverbs 8.12-21": ("", "PRO 8:12-21", "partial"),
            "Proverbs 20.6-22": ("", "PRO 20:6-22", "partial"),
            "Proverbs 2.1-3.10": ("", "PRO 2:1-3:10", "partial"),
            "Proverbs 8.33-36": ("", "PRO 8:33-36", "partial"),
            "Matthew 9.35-10.15": ("", "MAT 9:35-10:15", "partial"),
        }
        for served, want in pins.items():
            r = ents[(served, "")]
            self.assertEqual((r["flags"], r["kjv"], r["kjv_fit"]), want, served)
        # The same definition for NE (2026-12-22): the served sub-reference -> (NE, NE fit).
        pins = {
            "Genesis 6.9-9.17": ("GEN 6:9-9:17", "partial"),
            "Mark 11.12-26": ("MRK 11:12-25", "partial"),
            "John 7.24-36": ("JHN 7:24-36", "partial"),
            "Song of Solomon 2.8-6.11": ("SNG 2:8-16 + SNG 5:1 + SNG 6:8-11", "exact"),
            "Joel 2.21-32": ("JOL 2:21-31", "exact"),
        }
        for served, want in pins.items():
            r = ents[(served, "")]
            self.assertEqual((r["ne"], r["ne_fit"]), want, served)
        sarkis = ents[("Isaiah 41.1-3", "sarkis")]
        self.assertEqual((sarkis["grabar"], sarkis["flags"]), ("ISA 41:1-4", "partial-end"))
        self.assertEqual(ents[("Isaiah 41.1-3", "")]["grabar"], "ISA 41:1-3")


class TestCoverage(unittest.TestCase):
    """Every reading served in 1924-2532 has exactly one register entry (the sweep is
    ``test_print_serve``'s, paid once)."""

    def test_every_served_sub_reference_has_an_entry(self):
        from tests.test_print_serve import _source_days
        ents = align.entries(_rows())
        missing = set()
        for readings, ids in _source_days():
            # The days hold served (NKJV) heads; the substitutions read the source's.
            for c in served_readings([source_citation(r) for r in readings], ids):
                for ref in align.sub_references(c):
                    if align.entry_for(ents, ref["label"], ids) is None:
                        missing.add(ref["label"])
        self.assertEqual(missing, set())

    def test_what_serving_the_bases_changes_in_2001_2027(self):
        # 3.0.0's A2 serves the ``grabar`` column. Reconciled with
        # docs/lectionary-verification base1895-verification.md: its 27 citations on 832
        # days, plus the two Palm Sunday Song centos (27 days) and Azariah's base (54 days).
        ch = align.served_changes(_rows())
        self.assertEqual(len({(s, t) for _, s, t in ch}), 30)
        self.assertEqual(len({d for d, _, _ in ch}), 913)
        self.assertNotIn(None, {t for _, _, t in ch})


@unittest.skipIf(wit.missing() or not os.path.exists(text.bookwide_path()),
                 "the witnesses or grabar-ocr's book.bookwide.txt are not here "
                 "(ARAK29_DIR, NE_BIBLE_DIR, KJV_USFM_ZIP, GRABAR_BOOKWIDE)")
class TestTheDraft(unittest.TestCase):
    """``python -m dev.print_pass.align --check``: the machine plus the reviewed rows is the
    register, and the verse counts are the witnesses'."""

    def test_the_draft_reproduces_the_register(self):
        rows, _ = align.draft(_rows())
        with open(align.REGISTER, encoding="utf-8") as f:
            self.assertEqual(align.render(rows), f.read())

    def test_the_verse_counts_are_the_witnesses(self):
        for col, body in align.verse_counts(_rows()).items():
            with open(align.VERSE_COUNTS[col], encoding="utf-8") as f:
                self.assertEqual(body, f.read(), col)


if __name__ == "__main__":
    unittest.main()
