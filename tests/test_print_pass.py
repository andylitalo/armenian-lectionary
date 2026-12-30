"""The print-pass extractor (``dev/print_pass``) and its table,
``docs/sources/print-citations.tsv``.

The parser and the matcher are tested on lines typed here. The committed table is tested as
committed; its served citations are checked against the engine (in CI too: no book text is
needed); and, where grabar-ocr's book-wide text is to hand (``dev.print_pass.text.
bookwide_path``), it is re-built from it byte for byte. That last class skips without the
text.
"""
import csv
import functools
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from armenian_lectionary.book_names import served_citation  # noqa: E402
from dev.print_pass import __main__ as cli  # noqa: E402
from dev.print_pass import citations, match, served, text  # noqa: E402
from dev.print_pass.citations import Range  # noqa: E402

# Lines in book.bookwide.txt's format: id, first reading, the other readings if they differ.
FIXTURE = """\
p900.001	ձայնիւ։ Աւետարան Ղուկ. Բ. 8. Եւ հովիւքն էին. վ. 20. փառս տային։
p900.002	Աւետարան Մարկ. Ը. 27. Եւ ել յիսուս. վ.
p900.003	Թ. 13. որպէս եւ գրեալ է ՚ի վերայ նորա։
p900.004	Առաքեալն Ա. Կորն. ԺԵ. 20. Բայց այժմ քրիս-
p900.005	տոս յարեաւ. վ. 32. բանք չարք։	⟪opus: տոս յարեաւ. վ. 33. բանք չարք։⟫
p900.006	Առակ. Ը. 22. Տէր հաստատեաց զիս։ Ովսէ Ժ. 12.
p900.007	Սերմանեցէք. վ. 12. արդարութեան։ Կաթողիկէ
p900.008	Պետրոսի ա. Բ. 1. Ընկեցէք. վ. 10. ողորմութիւն։
p900.009	Ընթերցուած Ղուկ։ Բ. 22. Եւ իբրեւ լցան. վ. 40. ՚ի վերայ նորա։
p512.051	սրտմտութեամբ։ Աւետարան Մատթ. ԺԳ.	⟪opus: սրտմտութեամբ։ Աւետարան Մատթ. ԺԴ. ⟫
p512.052	43. Յայնժամ արդարքն. վ. 52. զնոր
p516.055	անդր մովսէս։ Գիրք գ. Թագ. ԺԹ. 11.	⟪gpt: անդր մովսէս։ Գիրք դ. Թագ. ԺԹ. 11. ⟫
p516.056	Եւ ասէ տէր ցեղիա. վ. 16. փոխանակ
p554.003	ՍՐԲԱԶՆԱԳՈՅՆ ԿԱԹՈՂԻԿՈՍԻ
p554.004	աա-նեաSR4 ա3Ո33
p554.005	Ի ՊԱՏՐԻԱՐՔՈՒԹԵԱՆ Ս. ԵՐՈՒՍԱՂԵՄԻ
"""

# line, book as printed, from, to, the citation read
EXPECTED = [
    ("p900.001", "Ղուկ.", "Բ. 8", "վ. 20", "Luke 2.8-20"),
    ("p900.002-003", "Մարկ.", "Ը. 27", "վ. Թ. 13", "Mark 8.27-9.13"),
    ("p900.004-005", "Ա. Կորն.", "ԺԵ. 20", "վ. 32",
     "St. Paul's First Epistle to the Corinthians 15.20-32"),
    ("p900.006", "Առակ.", "Ը. 22", "", "Proverbs 8.22"),
    ("p900.006-007", "Ովսէ", "Ժ. 12", "վ. 12", "Hosea 10.12"),
    ("p900.008", "Պետրոսի ա.", "Բ. 1", "վ. 10", "St. Peter's First Epistle General 2.1-10"),
    ("p900.009", "Ղուկ.", "Բ. 22", "վ. 40", "Luke 2.22-40"),
    ("p512.051-052", "Մատթ.", "ԺԴ. 43", "վ. 52", "Matthew 14.43-52"),
    ("p516.055-056", "դ. Թագ.", "ԺԹ. 11", "վ. 16", "2 Kings 19.11-16"),
]


def _printed():
    return citations.extract(text.from_lines(FIXTURE.splitlines()))


class TestParser(unittest.TestCase):

    def test_every_fixture_citation_reads_as_expected(self):
        got = [(p.lines, p.book_printed, p.from_printed, p.to_printed, str(p.range))
               for p in _printed()]
        self.assertEqual(got, EXPECTED)

    def test_the_first_column_is_read_not_the_others(self):
        # p900.005's other reading has «վ. 33»; the first column's 32 is what is read.
        self.assertEqual(_printed()[2].range.v2, 32)

    def test_image_readings_correct_the_first_column(self):
        # p512.051 and p516.055: the first column has ԺԳ and գ, the line image ԺԴ and դ.
        by_line = {p.line: p for p in _printed()}
        self.assertEqual(by_line["p512.051"].range.ch, 14)
        self.assertEqual(by_line["p516.055"].range.book, "2 Kings")

    def test_a_number_too_large_for_a_chapter_is_not_a_citation(self):
        self.assertNotIn("p554.004", [p.line for p in _printed()])

    def test_a_numeral_with_no_value_is_not_a_chapter(self):
        # Ռ is read as a numeral letter but has no value here.
        lines = ["p901.001\tԱւետարան Ղուկ. Ռ. 8. Եւ հովիւքն. վ. 20. փառս։",
                 "p901.002\tԱւետարան Մարկ. Ը. 27. Եւ ել. վ. Ռ. 13. որպէս։"]
        got = [(p.line, str(p.range), p.to_printed)
               for p in citations.extract(text.from_lines(lines))]
        self.assertEqual(got, [("p901.002", "Mark 8.27", "")])

    def test_a_closing_verse_before_the_first_is_flagged(self):
        self.assertTrue(Range("Joshua", 24, 29, 24, 23).ends_before_start)
        self.assertFalse(Range("Mark", 8, 27, 9, 13).ends_before_start)
        self.assertFalse(Range("Proverbs", 8, 22, 8, None).ends_before_start)

    def test_armenian_numerals_add(self):
        for numeral, value in [("Ա", 1), ("Ժ", 10), ("ԺԳ", 13), ("ԻԱ", 21), ("ԽԴ", 44),
                               ("ՃԺԹ", 119)]:
            self.assertEqual(citations.armenian_number(numeral), value, numeral)
        self.assertIsNone(citations.armenian_number("ԺX"))

    def test_kingdoms_are_samuel_and_kings(self):
        for ordinal, book in [("ա.", "1 Samuel"), ("բ.", "2 Samuel"), ("գ.", "1 Kings"),
                              ("դ.", "2 Kings")]:
            self.assertEqual(citations.resolve_book(["Գիրք", ordinal.rstrip("."), "Թագ"]),
                             (book, None))

    def test_served_citations_parse(self):
        self.assertEqual(citations.parse("Mark 15.42-16.1"), Range("Mark", 15, 42, 16, 1))
        self.assertEqual(citations.parse("St. Paul's Epistle to the Hebrews  9.11-28"),
                         Range("St. Paul's Epistle to the Hebrews", 9, 11, 9, 28))
        self.assertEqual(citations.parse("Luke 2.21"), Range("Luke", 2, 21, 2, 21))
        self.assertIsNone(citations.parse("Daniel 3.1-23, Azariah. 1-68"))


class TestRubricProse(unittest.TestCase):
    """The citations the print gives in a rubric's prose or in a shape the plain reader
    missed (docs/sources/print-citations.tsv, #78): read on lines typed here, in the
    print's words."""

    def read(self, *lines):
        return [(p.lines, p.book_printed, p.from_printed, p.to_printed, str(p.range))
                for p in citations.extract(text.from_lines(lines))]

    def test_a_closing_verse_right_after_a_full_stop_is_read(self):
        self.assertEqual(
            self.read("p902.001\tԱւետարան Յովհ. Բ. 1. Եւ յաւուրն եր-",
                      "p902.002\tրորդի։ վ. 11. աշակերտքն նորա։"),
            [("p902.001-002", "Յովհ.", "Բ. 1", "վ. 11", "John 2.1-11")])

    def test_a_full_stop_with_words_after_it_still_ends_the_citation(self):
        self.assertEqual(
            self.read("p902.001\tԱռակ. Ը. 22. Տէր ստացաւ զիս։ Եւ ապա. վ. 31. մարդկան։"),
            [("p902.001", "Առակ.", "Ը. 22", "", "Proverbs 8.22")])

    def test_a_book_in_prose_with_the_object_prefix(self):
        self.assertEqual(
            self.read("p902.001\tանդ ընթեռնուցուն զԴանիելին Գ 1. Յամին ու-",
                      "p902.002\tթուտասաներորդի. վ. 90. ողորմութիւն նորա։"),
            [("p902.001-002", "զԴանիելին", "Գ 1", "վ. 90", "Daniel 3.1-90")])

    def test_the_rest_of_the_gospel_reads_on_in_its_book(self):
        # «զմնացորդ» is not Chronicles («Մնացորդաց») here: the Gospel read on.
        got = citations.extract(text.from_lines([
            "p902.001\tԱւետարան Ղուկ. Բ. 8. Եւ հովիւքն. վ. 14. Աստուծոյ։ Եւ ապա",
            "p902.002\tզմնացորդ աւետարանն կարդասցեն, Բ. 15. Եւ եղեւ իբ-",
            "p902.003\tրեւ. վ. 20. որպէս պատմեցաւ նոցա։"]))
        self.assertEqual([(p.lines, str(p.range), p.note) for p in got],
                         [("p902.001", "Luke 2.8-14", None),
                          ("p902.002-003", "Luke 2.15-20",
                           "the Gospel read on from the citation before")])

    def test_the_rest_of_the_gospel_needs_a_gospel_before_it(self):
        # The citation before is no Gospel (an Isaiah), or there is none: nothing is read.
        self.assertEqual(self.read(
            "p902.001\tԵսայ. Թ. 6. Մանուկ ծնաւ. վ. 7. զայս։ Եւ ապա",
            "p902.002\tզմնացորդ աւետարանն կարդասցեն, Բ. 15. Եւ եղեւ. վ. 20. նոցա։"),
            [("p902.001", "Եսայ.", "Թ. 6", "վ. 7", "Isaiah 9.6-7")])
        self.assertEqual(self.read(
            "p902.001\tզմնացորդ աւետարանն կարդասցեն, Բ. 15. Եւ եղեւ. վ. 20. նոցա։"), [])

    def test_only_daniel_is_read_through_the_object_prefix(self):
        self.assertEqual(citations.resolve_book(["զԴանիէլի", "գիրքն"]), ("Daniel", None))
        for words in (["զՂուկասու"], ["զյովհաննէս"], ["զերգս"], ["զմնացորդ", "աւետարանն"]):
            self.assertEqual(citations.resolve_book(words), (None, "unresolved book"), words)

    def test_a_book_named_in_prose_is_printed_as_its_naming_words(self):
        got = citations.extract(text.from_lines([
            "p902.001\tԱւետարան Ղուկ. Բ. 8. Եւ հովիւքն. վ. 14. Աստուծոյ։ Ընթերցցի",
            "p902.002\tզԴանիէլի գիրքն, Գ. 1. Յամին. վ. 90. նորա։ Եւ ապա",
            "p902.003\tզմնացորդ աւետարանն կարդասցեն, Բ. 15. Եւ եղեւ. վ. 20. նոցա։"]))
        self.assertEqual([(p.book_printed, str(p.range)) for p in got],
                         [("Ղուկ.", "Luke 2.8-14"), ("զԴանիէլի", "Daniel 3.1-90"),
                          ("զմնացորդ աւետարանն", "Luke 2.15-20")])

    def test_a_doubled_period_after_the_chapter(self):
        self.assertEqual(self.read("p902.001\tԱւետարան Մատթ. ԻԷ.. 36. Եւ հանեալ. վ. 50. "
                                   "արձակեաց զոգին։"),
                         [("p902.001", "Մատթ.", "ԻԷ.. 36", "վ. 50", "Matthew 27.36-50")])

    def test_the_book_is_read_after_the_gospel_heading(self):
        # «յովհաննէս» closes the Alleluia: the book is «Մատթ.», after «Աւետարան».
        self.assertEqual(
            self.read("p902.001\tԱլէ. Կարապետն յովհաննէս. Աւետարան Մատթ. Բ. 13. Եւ իբրեւ "
                      "գնացին. վ. 23. նազովրեցի կոչեսցի։"),
            [("p902.001", "Մատթ.", "Բ. 13", "վ. 23", "Matthew 2.13-23")])

    def test_the_one_offs(self):
        # Each is keyed on its line id, so the lines are typed under the print's ids.
        got = {p.line: p for p in citations.extract(text.from_lines([
            "p459.048\tԱւետարան Ղուկ. Բ.",
            "p459.049\t8. Եւ հովիւքն էին. մինչ գայ յայն տեղին",
            "p459.050\tզոր ասէ՝ Փառք ՚ի բարձունս Աստուծոյ։",
            "p459.086\tմանկունք քո։ Առաքեալն ա. Տիմ. Պօղոս",
            "p459.087\tառաքեալ յիսուսի քրիստոսի. վ. 11. որոյ",
            "p459.088\tեղէ ես հաւատարիմ։",
            "p469.008\tլիցի։ Մարգարէ Երեմ. Դ. 21. Քաջա-",
            "p469.009\tլերեցարուք. վ 24. յաւիտենականին։",
            "p480.059\tրայ բեմին ընթերցցի զԴանիէլի գիրքն,",
            "p480.060\tԳ. 1. Յամին ութուտասաներորդի։ Եւ",
            "p480.061\tյորժամ եկեսցէ յայն տունն յորում ասէ՝",
            "p480.062\tՕրհնեցէք գովեցէք եւ բարձր արարէք",
            "p480.063\tզնա յաւիտեան. վ. 90. ողորմութիւն",
            "p480.064\tնորա։"]))}
        self.assertEqual(sorted(got), ["p459.048", "p459.086", "p469.008", "p480.060"])
        words = got["p459.048"]
        self.assertEqual((words.lines, str(words.range), words.explicit),
                         ("p459.048-050", "Luke 2.8-14", "Փառք ՚ի բարձունս Աստուծոյ"))
        tim = got["p459.086"]
        self.assertEqual((tim.lines, tim.book_printed, tim.from_printed, tim.to_printed,
                          str(tim.range), tim.incipit),
                         ("p459.086-087", "ա. Տիմ.", "", "վ. 11",
                          "St. Paul's First Epistle to Timothy 1.1-11",
                          "Պօղոս առաքեալ յիսուսի քրիստոսի"))
        self.assertEqual(str(got["p469.008"].range), "Baruch 4.21-24")
        self.assertIn("Երեմ.", got["p469.008"].note)
        dan = got["p480.060"]
        self.assertEqual((dan.lines, str(dan.range), dan.incipit),
                         ("p480.060-063", "Daniel 3.1-90", "Յամին ութուտասաներորդի"))

    def test_a_one_off_that_misses_its_line_raises(self):
        with self.assertRaises(ValueError):
            citations.extract(text.from_lines(["p459.086\tԱռաքեալն Պօղոս. վ. 11. որոյ։"]))


class TestMatch(unittest.TestCase):

    def near(self, served, printed):
        return match.near_kind(citations.parse(served), citations.parse(printed))

    def test_near_kinds(self):
        self.assertEqual(self.near("Exodus 15.22-27", "Exodus 15.22-26"), (1, "shift"))
        self.assertEqual(self.near("Job 21.1-34", "Job 21.1-24")[1], "same start")
        self.assertEqual(self.near("Matthew 13.53-58", "Matthew 14.53-58")[1], "chapter")
        self.assertEqual(self.near("Genesis 5.3-11", "Genesis 4.1-50.26")[1], "contains")
        self.assertIsNone(self.near("Mark 9.1-13", "Mark 1.1-13"))
        self.assertIsNone(self.near("Matthew 26.17-30", "Mark 26.17-30"))

    def test_a_printed_end_before_its_start_still_shares_the_start(self):
        self.assertEqual(self.near("Joshua 24.29-33", "Joshua 24.29-23")[1], "same start")

    def test_rows(self):
        printed = _printed()
        served = {
            "Luke 2.8-20": "2026-12-25",                     # exact
            "Mark 8.27-9.12": "2026-03-01",                  # near: shift
            "1 Corinthians 15.20-33": "2026-08-01",          # near, under its NKJV head
            "Luke  2.22-40": "2026-02-14",                   # exact, spacing aside
            "Matthew 13.43-52": "2026-07-01",                # near: a registered misprint
            "1 Kings 19.11-16": "2026-07-02",                # near: a registered misprint
            "Hosea 10.12": "2026-01-01",                     # exact: one verse
            "Baruch 4.21-24": "2026-03-22",                  # printed nowhere in these lines
        }
        rows = {(r.printed.line if r.printed else "", r.served): (r.match, r.how)
                for r in match.match(printed, served)}
        self.assertEqual(rows[("p900.001", "Luke 2.8-20")], ("exact", ""))
        self.assertEqual(rows[("p900.002", "Mark 8.27-9.12")], ("near", "shift"))
        self.assertEqual(rows[("p900.009", "Luke  2.22-40")], ("exact", ""))
        self.assertEqual(rows[("p512.051", "Matthew 13.43-52")], ("near", "misprint"))
        self.assertEqual(rows[("p516.055", "1 Kings 19.11-16")], ("near", "misprint"))
        self.assertEqual(rows[("p900.006", "Hosea 10.12")], ("exact", ""))
        self.assertEqual(rows[("", "Baruch 4.21-24")], ("none", ""))
        # Proverbs 8.22 and 1 Peter 2.1-10 match nothing served.
        self.assertEqual(rows[("p900.006", "")], ("none", ""))
        self.assertEqual(rows[("p900.008", "")], ("none", ""))
        self.assertEqual(match.served_counts(match.match(printed, served)),
                         {"exact": 3, "near": 4, "none": 1})

    def test_a_printed_source_head_matches_its_served_nkjv_head(self):
        # The print is read into the source's heads; the engine serves the NKJV's.
        printed = [pc for pc in _printed() if pc.line == "p900.008"]
        self.assertEqual(str(printed[0].range), "St. Peter's First Epistle General 2.1-10")
        for served, how in (("1 Peter 2.1-10", ("exact", "")),
                            ("1 Peter 2.1-11", ("near", "shift"))):
            (row,) = match.match(printed, {served: "2026-06-29"})
            self.assertEqual((row.served, row.match, row.how), (served,) + how)

    def test_two_misprints_meaning_one_citation_are_both_matched(self):
        # Mark 4.26 «… վ. 24» is printed twice, each meaning 4.26-34.
        misprints = {"p900.001": ("Luke 2.8-20", "Luke 2.8-21"),
                     "p900.009": ("Luke 2.22-40", "Luke 2.8-21")}
        rows = {(r.printed.line, r.how) for r in match.match(
            _printed(), {"Luke 2.8-21": "2026-12-25"}, misprints) if r.served}
        self.assertEqual(rows, {("p900.001", "misprint"), ("p900.009", "misprint")})

    def test_a_printed_citation_is_matched_from_its_side_when_nothing_served_chose_it(self):
        # p499.063 prints Mark 12.17-34; the engine serves 12.18-34, which another day
        # prints exactly, so the served side never reaches p499.063.
        lines = ["p499.063\tԱւետարան Մարկ. ԺԲ. 17. Գան առ նա. վ. 34. հարցանել։",
                 "p537.044\tԱւետարան Մարկ. ԺԲ. 18. Գան առ նա. վ. 34. հարցանել։"]
        printed = citations.extract(text.from_lines(lines))
        rows = [(r.printed.line, r.served, r.match, r.how)
                for r in match.match(printed, {"Mark 12.18-34": "2026-06-02"}, {})]
        self.assertEqual(rows, [("p499.063", "Mark 12.18-34", "near", "shift"),
                                ("p537.044", "Mark 12.18-34", "exact", "")])


@functools.lru_cache(maxsize=None)
def _served_now():
    """The engine's served citations, swept once for the whole module (about 8 s)."""
    return served.served_citations()


ERRATA = os.path.join(cli.REPO, "docs", "verification", "tonatsooyts-errata.md")


def _span(line):
    """The first and last line ids of a ``line`` cell: p505.022-023, p476.095-p477.001."""
    first, _, last = line.partition("-")
    if not last:
        return first, first
    return first, last if last.startswith("p") else first[:5] + last


def _table():
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


class TestCommittedTable(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _table()

    def find(self, line):
        return [r for r in self.rows if r["line"].startswith(line)]

    def test_columns_and_values(self):
        self.assertEqual(tuple(self.rows[0].keys()), cli.COLUMNS)
        for r in self.rows:
            self.assertIn(r["match"], (match.EXACT, match.NEAR, match.NONE), r)
            self.assertEqual(bool(r["how"]), r["match"] == match.NEAR, r)
            if r["how"]:
                self.assertIn(r["how"], match.NEAR_KINDS, r)
            self.assertTrue(r["line"] or r["served"], r)

    def test_a_decided_difference_is_recorded_as_it_is(self):
        # Exodus 15.22 «… վ. 26»: the source's 15.22-27 is served, as the Ճաշոց reads it
        # (decided, docs/sources/print-serve.tsv).
        (row,) = self.find("p458.010")
        self.assertEqual((row["citation"], row["served"], row["how"]),
                         ("Exodus 15.22-26", "Exodus 15.22-27", "shift"))

    def test_a_misprint_is_matched_to_its_meaning(self):
        for line, printed, served in [("p512.051", "Matthew 14.43-52", "Matthew 13.43-52"),
                                      ("p516.055", "2 Kings 19.11-16", "1 Kings 19.11-16"),
                                      ("p499.063", "Mark 12.17-34", "Mark 12.18-34"),
                                      ("p541.036", "Luke 8.40-47", "Luke 8.40-48"),
                                      ("p520.003",
                                       "St. Paul's First Epistle to the Corinthians 15.20-32",
                                       "1 Corinthians 15.20-33")]:
            (row,) = self.find(line)
            self.assertEqual((row["citation"], row["served"], row["how"]),
                             (printed, served, "misprint"), line)
            self.assertIn(served, row["note"])

    def test_every_misprint_line_is_in_the_table(self):
        lines = {r["line"].split("-")[0] for r in self.rows}
        self.assertLessEqual(set(text.MISPRINTS), lines)

    def test_the_errata_misprints_are_text_misprints(self):
        # Errata section 1 (with 1.1, the margin-number slips) and text.MISPRINTS are one
        # set. The errata names the line its comment is on, which may be the line before
        # the citation starts (p476.019 for p476.020) or after (p489.041 for the citation
        # p489.040-041). Its last cell, what the engine serves, gives the meaning.
        with open(ERRATA, encoding="utf-8") as f:
            errata = f.read()
        section1 = errata[errata.index("\n## 1. "):errata.index("\n## 2. ")]
        rows = re.findall(r"^\| (p\d{3}\.\d{3}) \|.*\| ([^|]+) \|$", section1, re.M)
        self.assertTrue(rows)
        registered = set()
        for line, engine_cell in rows:
            page, n = line[:5], int(line[5:])
            keys = [k for k in (line, f"{page}{n - 1:03d}", f"{page}{n + 1:03d}")
                    if k in text.MISPRINTS]
            self.assertTrue(keys, line)
            registered.add(keys[0])
            meant = served_citation(text.MISPRINTS[keys[0]][1])
            self.assertIn(meant.rpartition(" ")[2], engine_cell, (line, meant))
        self.assertEqual(registered, set(text.MISPRINTS))
        self.assertEqual(len(rows), len(text.MISPRINTS))

    def test_every_reviewed_line_falls_inside_a_row(self):
        spans = [_span(r["line"]) for r in self.rows if r["line"]]
        for line in sorted(text.REVIEWED_LINES):
            self.assertTrue(any(a <= line <= b for a, b in spans), line)

    def test_a_closing_verse_before_the_first_is_noted(self):
        for r in self.rows:
            rng = citations.parse(r["citation"]) if r["citation"] else None
            backwards = "end before start" in r["note"]
            if rng and r["citation"].count("-") == 1:
                self.assertEqual(backwards, rng.v2 < rng.v1 and rng.ch2 == rng.ch, r)
        (row,) = self.find("p518.014")
        self.assertIn("end before start", row["note"])

    def test_every_image_reading_is_registered_in_the_errata(self):
        with open(ERRATA, encoding="utf-8") as f:
            errata = f.read()
        section5 = errata[errata.index("## 5."):]
        registered = set(re.findall(r"^\| (p\d{3}\.\d{3}) \|", section5, re.M))
        self.assertLessEqual(set(text.IMAGE_READINGS), registered)


# The citations the print gives in rubric prose or in a shape the reader once missed, as
# the committed table reads them: line -> (citation, closing verse as printed, served).
RUBRIC_PROSE = {
    "p457.022-023": ("Luke 2.15-20", "վ. 20", "Luke 2.15-20"),
    "p458.088-089": ("Matthew 2.13-23", "վ. 23", "Matthew 2.13-23"),
    "p459.048-050": ("Luke 2.8-14", "մինչ գայ յայն տեղին զոր ասէ՝ Փառք ՚ի բարձունս Աստուծոյ",
                     "Luke 2.8-14"),
    "p459.053-054": ("Luke 2.15-20", "վ. 20", "Luke 2.15-20"),
    "p459.086-087": ("St. Paul's First Epistle to Timothy 1.1-11", "վ. 11", "1 Timothy 1.1-11"),
    "p459.089-090": ("John 2.1-11", "վ. 11", "John 2.1-11"),
    "p463.066-067": ("Luke 2.41-52", "վ. 52", "Luke 2.41-52"),
    "p469.008-009": ("Baruch 4.21-24", "վ 24", "Baruch 4.21-24"),
    "p472.006-007": ("Proverbs 8.22-31", "վ. 31", "Proverbs 8.22-31"),
    "p479.093-094": ("Matthew 27.62-66", "վ. 66", "Matthew 27.62-66"),
    "p480.060-065": ("Daniel 3.1-90", "վ. 90", "Daniel 3.1-90"),
    "p494.022": ("Matthew 27.36-50", "վ. 50", "Matthew 27.36-50"),
    "p539.049-050": ("Isaiah 61.3-7", "վ. 7", "Isaiah 61.3-7"),
    "p550.066-067": ("Daniel 3.1-90", "վ. 90", "Daniel 3.1-90"),
}


class TestRubricProseRows(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _table()

    def test_each_is_one_exact_row(self):
        for line, (cited, to, served) in RUBRIC_PROSE.items():
            rows = [r for r in self.rows if r["line"] == line]
            self.assertEqual([(r["citation"], r["to_printed"], r["served"], r["match"])
                              for r in rows], [(cited, to, served, "exact")], line)

    def test_every_printed_citation_has_its_end(self):
        self.assertEqual([r["line"] for r in self.rows if r["line"] and not r["to_printed"]],
                         [])

    def test_every_one_off_is_a_row(self):
        starts = {r["line"].split("-")[0] for r in self.rows if r["line"]}
        for table in (citations.END_PAST_STOP, citations.UNNUMBERED,
                      citations.BOOK_AS_MEANT, citations.END_IN_WORDS):
            self.assertLessEqual(set(table), starts)

    def test_no_served_citation_is_printed_nowhere_but_25_1(self):
        # 1 Samuel 25.1 is the Holy Forefathers' second 1 Samuel excerpt, which the Ճաշոց
        # supplies and no line prints (inferred rule IR-21).
        self.assertEqual([r["served"] for r in self.rows if not r["line"]], ["1 Samuel 25.1"])


class TestServedColumnIsCurrent(unittest.TestCase):
    """The table's served citations, with their first dates, are what the engine serves
    now. Needs no book text, so it runs in CI; a change to the served citations fails here
    until the table is regenerated (python -m dev.print_pass). About 8 s."""

    def test_served_citations_and_first_dates(self):
        table = {(r["served"], r["first_served"]) for r in _table() if r["served"]}
        self.assertEqual(table, set(_served_now().items()),
                         "docs/sources/print-citations.tsv is stale: "
                         "run python -m dev.print_pass")


@unittest.skipUnless(os.path.exists(text.bookwide_path()),
                     "grabar-ocr's book.bookwide.txt is not here (set $GRABAR_BOOKWIDE)")
class TestTableRoundTrips(unittest.TestCase):
    """Re-running the extractor on the local text reproduces the committed table. Shares
    the engine sweep with TestServedColumnIsCurrent."""

    def test_byte_for_byte(self):
        table, _, _ = cli.build(text.bookwide_path(), _served_now())
        with open(cli.TABLE, encoding="utf-8", newline="") as f:
            self.assertEqual(f.read(), table,
                             "docs/sources/print-citations.tsv is stale: "
                             "run python -m dev.print_pass")

    def test_every_image_reading_applies(self):
        with open(text.bookwide_path(), encoding="utf-8") as f:
            first = {lid: t for lid, t, *_ in (ln.rstrip("\n").split("\t") for ln in f
                                                if "\t" in ln)}
        for lid, fixes in text.IMAGE_READINGS.items():
            for wrong, _ in fixes:
                self.assertIn(wrong, first[lid], lid)


if __name__ == "__main__":
    unittest.main()
