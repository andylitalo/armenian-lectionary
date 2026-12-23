"""The alignment register (#78): for every served reading, its 1895 Grabar base and the
ranges a consumer fetches it by in the KJV's and Nor Ejmiatsin's numbering.

``docs/sources/print-alignment.tsv`` is written by ``python -m dev.print_pass.align
--draft`` and reviewed by hand; the engine serves its projection
(``tests/test_alignment.py``). CI needs no witness text: the register's own invariants, its
coverage (on the engine sweep ``test_print_serve`` already pays for) and its bounds
(``tests/data/*_verse_counts.json``) need none. Where the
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
from armenian_lectionary.print_citations import printed_readings  # noqa: E402
from dev.print_pass import align, align_plus as plus, align_witness as wit, text  # noqa: E402
from dev.print_pass.align_map import KJV, NE  # noqa: E402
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
                # One fit, or one per range joined by " + " (align.range_fits raises if not).
                self.assertTrue(align.cell_fits(r, lang), r)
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

    def test_only_the_songs_addition_is_in_grabar_numbering(self):
        for r in self.rows:
            for lang in align.LANGUAGES:
                for s in align.parse_cell(r[lang]):
                    if s.grabar:
                        self.assertEqual((s.code, s.c1, s.c2), ("SNG", 9, 9), r)

    def test_ranges_run_forward_inside_their_books(self):
        bounds = {col: align.read_verse_counts(col) for col in align.VERSE_COUNTS}
        for r in self.rows:
            for col in bounds:
                for s in align.parse_cell(r[col]):
                    where = (col, r["line"], r["served"], r[col])
                    self.assertLessEqual((s.c1, s.v1), (s.c2, s.v2), where)
                    if s.grabar:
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
            # One reading, as printed (p480.060-065, p550.066-067; maintainer, 2026-12-22).
            "Daniel 3.1-90": ("DAN 3:1-90", "DAN 3:1-23 + S3Y 1:1-68", "DAN 3:1-90", "decided"),
            # «Եւ հանեալ» opens 27:35; the print numbers it 36 (p494.022).
            "Matthew 27.36-50": ("MAT 27:35-50", "MAT 27:35-50", "MAT 27:35-50", "confirmed"),
            "Malachi 4.5-7": ("MAL 4:5-6 + MAL 4:4", "MAL 4:5-6 + MAL 4:4", "MAL 4:4-6",
                              "decided"),
            "Hosea 14.6-9": ("HOS 14:6-8", "HOS 14:5-7", "HOS 14:6-9", "confirmed"),
            "Hosea 14.6-8": ("HOS 14:6-8", "HOS 14:5-7", "HOS 14:6-9", "confirmed"),
            "Hosea 14.9-10": ("HOS 14:9-10", "HOS 14:8-9", "HOS 14:9-10", "confirmed"),
            "Song of Solomon 9.1-6": ("SNG 9:1-6", "grabar SNG 9:1-6", "grabar SNG 9:1-6",
                                      "decided"),
        }
        ents = align.entries(self.rows)
        for served, want in pins.items():
            r = ents[(served, "")]
            self.assertEqual((r["grabar"], r["kjv"], r["ne"], r["check"]), want, served)
        self.assertEqual(ents[("Daniel 3.1-90", "")]["kjv_fit"], "exact + approximate")
        self.assertEqual(ents[("Daniel 3.1-90", "")]["ne_fit"], "exact")
        # The end given in words, 2:14's opening, reads 2:14 whole (p459.048-050, p457.016).
        self.assertEqual(ents[("Luke 2.8-14", "")]["flags"], "")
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
        # The short-plus scan's finds, read by hand (align_plus): the served sub-reference
        # -> (KJV fit, NE fit).
        pins = {
            "Acts 14.7-17": ("partial", "exact"),          # 14:9, in the Lord's name
            "Deuteronomy 7.11-8.1": ("partial", "exact"),  # 7:22, lest the land be desolate
            "Ezekiel 1.3-11": ("partial", "exact"),        # 1:7, their wings were swift
            "Ezekiel 1.1-20": ("partial", "exact"),
            "Isaiah 2.5-11": ("partial", "exact"),         # 2:10, when he rises to shake
            "Jeremiah 32.19-44": ("partial", "exact"),     # 32:25, I wrote the deed
            "Joshua 24.29-33": ("partial", "exact"),       # 24:31, the knives of stone
            "Luke 10.1-24": ("partial", "exact"),          # 10:16, he that heareth me
            "Luke 10.16-20": ("partial", "exact"),
            "Mark 14.27-72": ("partial", "exact"),         # 14:65, who struck thee
            "Proverbs 1.10-19": ("partial", "exact"),
            "Proverbs 8.22-34": ("partial", "exact"),      # the explicit is the plus
            "Proverbs 10.1-7": ("partial", "exact"),
            "Proverbs 10.1-6": ("partial", "exact"),
            "Proverbs 14.27-35": ("partial", "exact"),     # the explicit is the plus
            "Proverbs 16.9-17": ("partial", "exact"),      # the explicit ends the plus
            "Proverbs 9.1-6": ("partial", "exact"),        # 9:6, seek wisdom (#122 review)
            "Proverbs 31.29-31": ("partial", "exact"),     # 31:31, the ways of the man
            # content, whatever its syntax (maintainer, 2026-12-22)
            "Isaiah 49.13-23": ("partial", "exact"),       # 49:13, the hills righteousness
            "Isaiah 48.16-17": ("partial", "exact"),       # 48:16, nor in a dark place
            "Isaiah 33.22-34.1": ("partial", "exact"),     # the incipit's "our father"
            "Matthew 27.1-56": ("partial", "exact"),       # 27:16-17, Jesus Barabbas
            "Mark 15.1-41": ("partial", "exact"),          # 15:13, stirred up by the priests
            "Acts 4.13-31": ("partial", "exact"),          # 4:25, by the Holy Spirit
            "2 Peter 1.1-11": ("partial", "exact"),        # 1:10, by good works
            "Jude 1.17-25": ("partial", "exact"),          # 1:25, before all ages
            "Deuteronomy 34.5-12": ("partial", "exact"),   # 34:8, by the Jordan
            "Song of Solomon 3.1-4": ("partial", "exact"),  # 3:1, I called him
            "Song of Solomon 6.9-8.13": ("partial", "exact"),  # 6:11, my breasts
            "Ephesians 1.15-2.3": ("exact", "partial"),    # NE 1:19
            # read and left exact: rewording, or the plus is not read
            "Exodus 2.11-22": ("exact", "exact"),
            "Job 38.1-29": ("exact", "exact"),             # the plus is in the heading verse
            "Proverbs 15.27-32": ("exact", "exact"),       # the KJV has it in 16:6-9
            "Romans 13.11-14.25": ("exact", "exact"),      # the KJV has it in 16:25-27
        }
        for served, want in pins.items():
            r = ents[(served, "")]
            self.assertEqual((r["kjv_fit"], r["ne_fit"]), want, served)
        sarkis = ents[("Isaiah 41.1-3", "sarkis")]
        self.assertEqual((sarkis["grabar"], sarkis["flags"]), ("ISA 41:1-4", "partial-end"))
        self.assertEqual(ents[("Isaiah 41.1-3", "")]["grabar"], "ISA 41:1-3")


class TestTheShortPlusScan(unittest.TestCase):
    """``align_plus``: the word-level scan for pluses the verse-length scan cannot see."""

    def test_the_segment_is_where_unlinked_words_most_outnumber_linked_ones(self):
        T, F = True, False
        self.assertEqual(plus.segment([T, T, T], 0.5), (0.0, -1, -1))
        self.assertEqual(plus.segment([T, F, F, T, F, T], 0.5), (2.5, 1, 4))
        self.assertEqual(plus.segment([F, T, T, T, F], 0.5), (1.0, 0, 0))
        self.assertEqual(plus.segment([T, F, F, T, F, T], 2.0), (2.0, 1, 2))

    def test_an_epistles_subscription_is_not_scanned(self):
        v = wit.Verse("", ["շնորհք", "ընդ", "ձեզ", "առ", "կորնթացիս", "առաջին", "թուղթ",
                           "գրեցաւ", "յեփեսոսէ"])
        self.assertEqual(plus.subscription(v), 3)
        v = wit.Verse("", ["ողջոյն", "տաջիք", "առ", "նոսա", "առ", "տիտոս", "գրեցաւ"])
        self.assertEqual(plus.subscription(v), 4)        # the last before the verb
        v = wit.Verse("", ["եւ", "եկն", "առ", "նա"])
        self.assertEqual(plus.subscription(v), 4)

    def test_function_words_are_not_content(self):
        v = wit.Verse("", ["իմ", "տեսիլ", "եւ"], [{"my"}, {"vision"}, set()])
        self.assertEqual([plus.is_arm_content(v, i) for i in range(3)], [False, True, False])
        v = wit.Verse("", ["իսրայէլ", "ի"])              # no gloss: by length and stop list
        self.assertEqual([plus.is_arm_content(v, i) for i in range(2)], [True, False])
        self.assertFalse(plus.is_eng_content("unto"))
        self.assertTrue(plus.is_eng_content("vision"))

    def test_words_link_directly_by_gloss_or_shared_stem(self):
        a = plus.a_tokens((1, 1), wit.Verse("", ["տեսիլ"], [{"vision"}]), KJV)[0]
        self.assertTrue(plus.direct(
            a, plus.t_tokens((1, 1), wit.Verse("", ["visions"]), KJV)[0], KJV))
        self.assertFalse(plus.direct(
            a, plus.t_tokens((1, 1), wit.Verse("", ["house"]), KJV)[0], KJV))
        a = plus.a_tokens((1, 1), wit.Verse("", ["զտեսիլն"], [{"vision"}]), NE)[0]
        self.assertTrue(plus.direct(
            a, plus.t_tokens((1, 1), wit.Verse("", ["տեսիլքը"]), NE)[0], NE))
        self.assertFalse(plus.direct(
            a, plus.t_tokens((1, 1), wit.Verse("", ["տունը"]), NE)[0], NE))

    def test_linking_is_one_to_one_and_leaves_what_the_target_lacks(self):
        A = wit.Verse("", ["տեսիլ", "տուն", "տեսիլ"], [{"vision"}, {"house"}, {"vision"}])
        a = plus.a_tokens((1, 1), A, KJV)
        t = plus.t_tokens((1, 1), wit.Verse("", ["vision", "house"]), KJV)
        used: set = set()
        self.assertEqual(plus.link(a, t, KJV, None, 0, used), {0, 1})   # the nearer vision
        self.assertEqual(used, {0, 1})

    def test_model_1_learns_which_word_translates_which(self):
        pairs = [(["a", "b"], ["x", "y"]), (["a", "c"], ["x", "z"]), (["a"], ["x"])]
        t = plus.ibm1(pairs)
        self.assertGreater(t[("a", "x")], 0.9)
        self.assertGreater(t[("b", "y")], t.get(("b", "x"), 0.0))
        self.assertNotIn(None, {a for a, _ in t})          # the null word is not kept

    def test_a_verse_is_scored_by_the_table_of_the_other_fold(self):
        # fold 0 pairs say a -> x, fold 1 pairs say a -> y
        pairs = [(0, ["a"], ["x"])] * 3 + [(1, ["a"], ["y"])] * 3
        tabs = {(f, d): plus._train((KJV, f, d, pairs))[3] for f in (0, 1)
                for d in ("a2t", "t2a")}
        tab = plus.Tables({f: tabs[(f, "a2t")] for f in (0, 1)},
                          {f: tabs[(f, "t2a")] for f in (0, 1)})
        a = plus.Token((1, 1), 0, ("a",), frozenset())
        x = plus.Token((1, 1), 0, ("x",), frozenset())
        y = plus.Token((1, 1), 0, ("y",), frozenset())
        self.assertEqual((tab.score(0, a, x), tab.score(0, a, y)), (0.0, 1.0))
        self.assertEqual((tab.score(1, a, x), tab.score(1, a, y)), (1.0, 0.0))

    def test_a_candidate_must_lie_in_an_exact_entry(self):
        rows = [{"line": "p1", "served": "Luke 10.16-20", "ids": "", "grabar": "LUK 10:16-20",
                 "kjv_fit": "exact", "ne_fit": "partial", "kjv": "LUK 10:16-20",
                 "ne": "LUK 10:16-20"}]
        g = plus.GroupScan(((10, 16),), ((10, 16),),
                           [plus.Token((10, 16), i, ("x",), frozenset()) for i in range(4)],
                           [False, False, False, True])
        with mock.patch.object(plus.wit, "arak",
                               return_value={(10, v): None for v in range(1, 43)}):
            cs = plus.candidates(rows, {("Luke", KJV): [g], ("Luke", NE): [g]})
        self.assertEqual([(c["lang"], c["verses"], c["score"]) for c in cs],
                         [(KJV, [(10, 16)], 3.0)])


# The pluses the scan is measured on: the #121 register's (its 54 KJV partials, the
# reviewer's Matthew 10:12 and Proverbs 8:34 among them; its NE minuses) and this scan's
# own finds, every one read by hand.
KNOWN_PLUSES = {
    KJV: {
        "Proverbs": ["7:1", "11:4", "8:34", "3:15", "3:16", "22:9", "1:7", "2:2", "2:19", "2:20",
                     "3:6", "3:22", "3:28", "20:10", "9:12", "9:18", "4:27", "12:11", "12:13",
                     "8:21", "16:3", "16:5", "28:17"],
        "Isaiah": ["41:4", "33:21", "45:17", "1:25"], "Exodus": ["1:11", "4:19"],
        "1 Samuel": ["1:5", "1:8", "1:13", "1:14", "1:18", "1:25", "2:10", "3:21"],
        "Job": ["39:34", "19:4", "42:17"], "Wisdom": ["2:19"], "Song of Solomon": ["6:11", "6:6"],
        "Genesis": ["1:9", "7:3"], "Luke": ["22:47"], "Matthew": ["28:18", "10:12"],
        "Acts": ["9:40", "14:18"], "John": ["7:30"], "1 Kings": ["18:29"],
        "2 Maccabees": ["7:3", "7:22"], "Haggai": ["2:9"], "Ezekiel": ["18:32"],
    },
    NE: {"Genesis": ["7:8"], "Mark": ["11:26"], "Proverbs": ["2:21"], "John": ["7:30"],
         "Wisdom": ["2:19"]},
}
FOUND_PLUSES = {
    KJV: {"Acts": ["14:9", "4:25"], "Deuteronomy": ["7:22", "34:8"], "Ezekiel": ["1:7"],
          "Isaiah": ["2:10", "33:22", "48:16", "49:13"],
          "Jeremiah": ["32:25"], "Joshua": ["24:31"], "Luke": ["10:16"], "Mark": ["14:65", "15:13"],
          "Proverbs": ["1:18", "8:34", "9:6", "10:5", "14:35", "16:17", "31:31"],
          "Song of Solomon": ["3:1", "6:11", "8:4"], "Matthew": ["27:16"],
          "2 Peter": ["1:10"], "Jude": ["1:25"]},
    NE: {"Ephesians": ["1:19"]},
}


def _verses(d):
    return {(b, tuple(map(int, x.split(":")))) for b, xs in d.items() for x in xs}


@unittest.skipIf(wit.missing(), "the witnesses are not here (ARAK29_DIR, NE_BIBLE_DIR, "
                                 "KJV_USFM_ZIP)")
class TestTheShortPlusScanFindsThePluses(unittest.TestCase):
    """The scan's recall on the pluses known before it (a ratchet: lower ``MISSED`` when a
    change finds more), and every find of its own."""

    MISSED = {KJV: 10, NE: 1}   # of 56 and 5 verses

    @classmethod
    def setUpClass(cls):
        books = sorted({b for d in (KNOWN_PLUSES, FOUND_PLUSES) for x in d.values() for b in x})
        scans = plus.scan(books)
        cls.flagged = {lang: {(b, v) for (b, l), gs in scans.items() if l == lang for g in gs
                              if plus.score(g) >= plus.RUN for v in g.segment_verses()}
                       for lang in plus.LANGUAGES}

    def test_the_recall_on_the_known_pluses(self):
        for lang, n in self.MISSED.items():
            known = _verses(KNOWN_PLUSES[lang])
            self.assertLessEqual(len(known - self.flagged[lang]), n,
                                 sorted(known - self.flagged[lang]))
        self.assertIn(("Proverbs", (8, 34)), self.flagged[KJV])    # a reviewer's miss

    def test_every_find_is_flagged(self):
        for lang, d in FOUND_PLUSES.items():
            self.assertEqual(_verses(d) - self.flagged[lang], set(), lang)


class TestCoverage(unittest.TestCase):
    """Every reading served in 1924-2532 has exactly one register entry (the sweep is
    ``test_print_serve``'s, paid once)."""

    def test_every_served_sub_reference_has_an_entry(self):
        from tests.test_print_serve import _source_days
        ents = align.entries(_rows())
        missing = set()
        for readings, ids in _source_days():
            # The days hold served (NKJV) heads; the substitutions read the source's.
            for c in printed_readings([source_citation(r) for r in readings], ids):
                for ref in align.sub_references(c):
                    if align.entry_for(ents, ref["label"], ids) is None:
                        missing.add(ref["label"])
        self.assertEqual(missing, set())

    def test_what_serving_the_bases_changes_in_2001_2027(self):
        # 3.0.0's A2 serves the ``grabar`` column. Reconciled with
        # docs/lectionary-verification base1895-verification.md: its 27 citations on 832
        # days, plus the two Palm Sunday Song centos (27 days) and the Sixth Sunday of
        # Eastertide's Matthew 27.35-50 (27 days, p494.022).
        ch = align.served_changes(_rows())
        self.assertEqual(len({(s, t) for _, s, t in ch}), 30)
        self.assertEqual(len({d for d, _, _ in ch}), 886)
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
