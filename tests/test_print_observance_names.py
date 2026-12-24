"""The Armenian observance names checked against the printed Տօնացոյց (issue #100):
``dev/print_pass/names.py`` and its table, ``docs/sources/print-observance-names.tsv``.

The classifier and the book reader are tested on names and lines typed here. The committed
table is checked against ``dev/observance_name_review.tsv`` and against its own classes in
CI; where grabar-ocr's book-wide text is to hand (``dev.print_pass.text.bookwide_path``),
every row's print wording is also found on the lines it cites. That class skips without it.
"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dev.print_pass import names, text  # noqa: E402

CORRECTIONS_DOC = os.path.join(names.REPO, "docs", "observance-name-corrections.md")
# The great-feast titles the maintainer keeps in their modern form (2026-12-18).
GREAT_FEASTS = ("pentecost", "feast_of_naming_of_our_lord", "annunciation_to_the_virgin",
                "nativity_and_theophany", "resurrection_of_our_lord",
                "transfiguration_of_our_lord", "eve_of_fast_of_transfiguration")


class TestClassify(unittest.TestCase):

    def test_same_but_for_punctuation_and_the_conjunction(self):
        self.assertEqual(names.classify("Սրբոց առաքելոցն Անդրէի եւ Փիլիպպոսի",
                                        "Սրբոց առաքելոցն՝ Անդրէի, եւ Փիլիպպոսի"), "S")

    def test_the_prints_syllable_break_letter_is_not_a_difference(self):
        self.assertEqual(names.classify("Սրբոցն Դեմետրեայ վկային",
                                        "Սրբոցն՝ Դեմետրեայ վըկային"), "S")

    def test_spelling_only(self):
        self.assertEqual(names.classify("Սրբոց առաքելոցն Թովմայի, Յակովբայ եւ Շմաւոնի",
                                        "Սրբոց Առաքելոցն՝ Թովմայի, Յակոբայ, եւ Շմաւոնի"), "O")

    def test_the_prints_conventions(self):
        self.assertEqual(names.classify("Սրբոյն Թովմայի առաքելոյն", "Թովմայի առաքելոյն"), "H")
        self.assertEqual(names.classify("Սրբոյն Եղիսէի մարգարէին",
                                        "Տօն է սրբոյն Եղիսէի մարգարէին"), "H")

    def test_our_longer_form_may_expand_the_prints_etc(self):
        self.assertEqual(names.classify("Սրբոցն Ադրիանոսի եւ կնոջ նորա Անատոլայ",
                                        "Ադրիանոսի եւ կնոջն, եւայլն"), "H")

    def test_our_dating_is_not_a_difference(self):
        self.assertEqual(names.classify(
            "Կոստանդնուպոլսոյ ս. ժողովոյն հարիւր յիսուն հայրապետացն (381 թ.)",
            "սրբոցն Կոստանդնուպոլսոյ սուրբ ժողովոյն հարիւր եւ յիսուն հայրապետացն"), "H")

    def test_a_numeral_reads_as_the_ordinal_the_print_spells(self):
        self.assertEqual(names.classify("Բ կիւրակէ Մեծի պահոց",
                                        "Երկրորդ կիւրակէ մեծի պահոց"), "S")

    def test_a_trailing_note_is_a_difference(self):
        self.assertIsNone(names.classify("Տօն է Ս. Խաչի — Նաւակատիք", "Տօն է Խաչի"))

    def test_the_pieces_of_a_stitched_wording_read_as_one(self):
        self.assertEqual(names.classify("Է կիւրակէ. Երկրորդ ծաղկազարդ",
                                        "Եօթներորդ Կիւրակէ … Երկրորդ Ծաղկազարդ"), "S")

    def test_an_added_word_or_a_changed_order_is_for_a_reviewer(self):
        self.assertIsNone(names.classify("Բ կիւրակէ Մեծի պահոց (Արտաքսման)",
                                         "Երկրորդ կիւրակէ մեծի պահոց"))
        self.assertIsNone(names.classify("Գիւտ նշխարաց սրբոյն Գրիգորի Լուսաւորչին մերոյ",
                                         "Տօն է սրբոյն Գրիգորի Լուսաւորչին մերոյ Գիւտի նըշխարաց"))


BOOK_LINES = [
    "p900.001\tԵրեքշաբաթ. Սրբոցն՝ Ղուկիանոսի քա-",
    "p900.002\tհանային, Տարագոսի, եւ այլոց։ ահ. դկ.\t⟪opus: հանային, Տարագոի, եւ այլոց։ ահ. դկ. ⟫",
    "p901.001\tՇաբաթ. Տօն է Խաչի։ Հարց",
]


def _book():
    first, others, order = {}, {}, []
    for raw in BOOK_LINES:
        lid, first_col, *rest = raw.split("\t")
        first[lid], order = first_col, order + [lid]
        if rest:
            others[lid] = rest[0]
    return names.Book(first, others, order)


class TestBook(unittest.TestCase):

    def test_a_span_joins_its_lines_and_their_hyphens(self):
        self.assertEqual(_book().joined("p900.001-002"),
                         "Երեքշաբաթ. Սրբոցն՝ Ղուկիանոսի քահանային, Տարագոսի, եւ այլոց։ ահ. դկ.")
        self.assertEqual(_book().span("p900.002-p901.001"), ["p900.002", "p901.001"])

    def test_a_span_must_run_forwards(self):
        with self.assertRaises(ValueError):
            _book().span("p900.002-001")

    def test_the_wording_is_found_piece_by_piece(self):
        row = {"lines": "p900.001-002; p901.001",
               "print_hy": "Սրբոցն՝ Ղուկիանոսի քահանային … Տօն է Խաչի"}
        self.assertTrue(names.found_in_print(_book(), row))
        row["print_hy"] = "Տօն է Խաչի … Սրբոցն՝ Ղուկիանոսի"
        self.assertFalse(names.found_in_print(_book(), row))

    def test_a_reading_that_disagrees_inside_the_wording_is_disputed(self):
        row = {"lines": "p900.001-002", "print_hy": "Սրբոցն՝ Ղուկիանոսի քահանային, Տարագոսի"}
        self.assertEqual(names.disputed_lines(_book(), row), ["p900.002"])
        row["print_hy"] = "Սրբոցն՝ Ղուկիանոսի"
        self.assertEqual(names.disputed_lines(_book(), row), [])


class TestTable(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = names.read_table()
        cls.by_id = {r["id"]: r for r in cls.rows}

    def test_the_table_is_consistent(self):
        self.assertEqual(names.problems(self.rows, names.served_names()), [])

    def test_it_is_written_as_rendered(self):
        with open(names.TABLE, encoding="utf-8") as f:
            self.assertEqual(f.read(), names.render(self.rows))

    def test_every_exception_says_why(self):
        bare = [r["id"] for r in names.exceptions(self.rows) if not r["note"]]
        self.assertEqual(bare, [])

    def test_a_correction_moves_the_name_towards_the_print(self):
        for r in self.rows:
            if r["was_hy"]:
                with self.subTest(r["id"]):
                    self.assertTrue(r["note"])
                    self.assertNotEqual(r["was_hy"], r["approved_hy"])

    def test_every_correction_is_a_documented_discrepancy(self):
        with open(CORRECTIONS_DOC, encoding="utf-8") as f:
            doc = f.read()
        missing = [r["id"] for r in self.rows if r["was_hy"] and f"`{r['id']}`" not in doc]
        self.assertEqual(missing, [])

    def test_the_great_feast_titles_are_kept_and_their_print_form_recorded(self):
        with open(CORRECTIONS_DOC, encoding="utf-8") as f:
            doc = f.read()
        for i in GREAT_FEASTS:
            with self.subTest(i):
                r = self.by_id[i]
                self.assertFalse(r["was_hy"])
                self.assertTrue(r["print_hy"] and r["lines"])
        self.assertEqual([i for i in GREAT_FEASTS if f"`{i}`" not in doc], [])

    def test_a_joined_id_without_its_canons_fails(self):
        for i in ("gregory_and_nicholas_wonderworkers",          # class H, «եւ» on Nov 25
                  "abraham_and_khoren_moneyless_with_asdvadzadour",   # class S, no mark
                  "hipparchus_and_companions_with_severianus_and_babylas"):   # class C
            with self.subTest(i):
                rows = [dict(r, canons="") if r["id"] == i else r for r in self.rows]
                self.assertIn(f"{i}: a joined id lists its canons",
                              names.problems(rows, names.served_names()))

    def test_line_ids_are_well_formed(self):
        for r in self.rows:
            for part in names.line_ids(r["lines"]):
                with self.subTest(r["id"]):
                    self.assertRegex(part, r"^p\d{3}\.\d{3}(-(p\d{3}\.)?\d{3})?$")


BOOKWIDE = text.bookwide_path()


@unittest.skipUnless(os.path.exists(BOOKWIDE), f"no book text at {BOOKWIDE}")
class TestAgainstTheBook(unittest.TestCase):

    def test_every_wording_stands_on_its_lines(self):
        book = names.load_book()
        self.assertEqual(names.problems(names.read_table(), names.served_names(), book), [])

    def test_the_colophon_names_the_corrected_spellings(self):
        # p642.024-027: the 1915 editors list the names whose spelling they corrected.
        colophon = re.sub(r"\s+", " ", names.load_book().joined("p642.024-027"))
        for right, wrong in (("Ղուկիանոսի", "Ղունկիանոսի"), ("Ադրիանոսի", "Անդրիանոսի"),
                             ("Պեղագեայ", "Պեղիքեայ"), ("Տարագոսի", "Տարագրոսի"),
                             ("Եւգրափոսի", "Գրաբոսի")):
            self.assertIn(f"{right} փոխանակ {wrong}", colophon)


if __name__ == "__main__":
    unittest.main()
