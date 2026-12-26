"""The Օրացոյց checker (`dev/verify_oratsoyts.py`) and the cross-edition table's class
record (`dev/oratsoyts_cross_edition.py`, `docs/verification/oratsoyts-classes.tsv`).

The publishers' text is not committed, so every calendar here is synthetic: day headers
and citations written for the test, in the calendars' format. Needs no cache.
"""
import builtins
import datetime
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "dev"))

import oratsoyts_cross_edition as cross  # noqa: E402
import verify_oratsoyts as v  # noqa: E402

YEAR = 2025          # January 1 is a Wednesday


def calendar(days=14, numbers=None, saturday="Շբ", readings="Ճշ. ընթ. (Ես. 1.1-5: Մտ. 5.1-12)։"):
    """A synthetic edition: `days` day headers from January 1, each with one Liturgy
    group. `numbers` overrides the printed day numbers."""
    out = []
    for i in range(days):
        d = datetime.date(YEAR, 1, 1) + datetime.timedelta(days=i)
        wd = v.WEEKDAYS[d.weekday()]
        wd = saturday if wd == "Շբ" else wd
        n = numbers[i] if numbers else d.day
        out.append(f"{n} {wd}. ԱՁ. Սրբոյն օր։ Օրհ. ակ. {readings}")
    return "\n".join(out) + "\n"


class TestParse(unittest.TestCase):
    def test_a_well_ordered_edition_parses_every_day(self):
        days = v.parse(calendar(), YEAR)
        self.assertEqual(len(days), 14)
        self.assertEqual(days[0]["date"], datetime.date(YEAR, 1, 1))
        self.assertTrue(all(not d["problems"] for d in days))
        self.assertEqual([r["book"] for r in days[0]["readings"]], ["Isaiah", "Matthew"])

    def test_the_greek_mu_reads_as_ben(self):
        # Etchmiadzin 2013's fonts give Saturday's «Շբ.» as «Շμ.».
        days = v.parse(calendar(saturday="Շμ"), YEAR)
        self.assertEqual(len(days), 14)
        self.assertTrue(all(not d["problems"] for d in days))

    def test_a_misprinted_day_number_is_a_problem_not_a_failure(self):
        numbers = list(range(1, 15))
        numbers[3] = 9
        days = v.parse(calendar(numbers=numbers), YEAR)
        self.assertEqual(days[3]["problems"], ["printed day 9"])

    def test_a_text_out_of_order_stops(self):
        # A sheet read right page first: the numbers of a run of days are not their dates.
        numbers = list(range(1, 15))
        numbers[4:11] = [11, 10, 9, 8, 7, 6, 5]     # six of the seven misnumbered
        with self.assertRaises(v.OutOfOrder):
            v.parse(calendar(numbers=numbers), YEAR)

    def test_the_limit_is_five_misnumbered_days(self):
        def misnumbered(n):
            numbers = list(range(1, 15))
            for k in range(n):
                numbers[2 + 2 * k] = 30     # a day number no early-January day has
            return calendar(numbers=numbers)
        self.assertEqual(v.MAX_MISNUMBERED, 5)
        days = v.parse(misnumbered(5), YEAR)
        self.assertEqual(sum(bool(d["problems"]) for d in days), 5)
        with self.assertRaises(v.OutOfOrder):
            v.parse(misnumbered(6), YEAR)

    def test_rubrics_alone_leave_nothing_to_compare(self):
        days = v.parse(calendar(readings="Ճշ. ընթ. (Առաւօտեանն է)։"), YEAR)
        self.assertIsNone(days[0]["readings"])
        self.assertEqual(days[0]["rubrics"], ["Առաւօտեանն է"])


class TestReadEdition(unittest.TestCase):
    def setUp(self):
        self._saved = sys.modules.get("oratsoyts_pdf", ...)

    def tearDown(self):
        if self._saved is ...:
            sys.modules.pop("oratsoyts_pdf", None)
        else:
            sys.modules["oratsoyts_pdf"] = self._saved

    def test_a_pdf_goes_through_the_extractor(self):
        fake = types.ModuleType("oratsoyts_pdf")
        fake.extract = lambda path: f"text of {path.name}"
        sys.modules["oratsoyts_pdf"] = fake
        self.assertEqual(v.read_edition(Path("2025.pdf")), "text of 2025.pdf")

    def test_a_pdf_without_pymupdf_says_what_to_do(self):
        sys.modules.pop("oratsoyts_pdf", None)
        real_import = builtins.__import__

        def no_fitz(name, *args, **kwargs):
            if name == "fitz":
                raise ModuleNotFoundError("No module named 'fitz'", name="fitz")
            return real_import(name, *args, **kwargs)
        with mock.patch("builtins.__import__", no_fitz):
            with self.assertRaises(v.NeedsPyMuPDF) as cm:
                v.read_edition(Path("2025.pdf"))
        self.assertIn("PyMuPDF", str(cm.exception))
        self.assertIn("2025.pdf", str(cm.exception))

    def test_a_text_is_read_as_it_is(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "2025.txt"
            path.write_text("Օրացոյց", encoding="utf-8")
            self.assertEqual(v.read_edition(path), "Օրացոյց")


class TestParseCitations(unittest.TestCase):
    def test_a_dash_for_a_point_is_repaired_and_reported(self):
        (r,) = v.parse_citations("Մտ. 9.10-10-6")
        self.assertEqual(v.key(r), ("Matthew", 9, 10, 10, 6))
        self.assertEqual(r["repaired"], "Մտ. 9.10-10.6")

    def test_a_space_for_the_chapters_point_is_repaired_and_reported(self):
        a, b, c = v.parse_citations("Երգ. 1 1-11, Առակ. 11 30-12. 4, Բ Կորնթ. 6 16-7.1")
        self.assertEqual(v.key(a), ("Song of Solomon", 1, 1, 1, 11))
        self.assertEqual(a["repaired"], "Երգ. 1.1-11")
        self.assertEqual(v.key(b), ("Proverbs", 11, 30, 12, 4))
        self.assertEqual(v.key(c), ("2 Corinthians", 6, 16, 7, 1))
        (d,) = v.parse_citations("Մաղաք. 3 1")
        self.assertEqual(v.key(d), ("Malachi", 3, 1, 3, 1))

    def test_a_dropped_colon_between_two_citations_of_one_book(self):
        a, b = v.parse_citations("Առ. 1.1-10 38.1-13")
        self.assertEqual(v.key(a), ("Proverbs", 1, 1, 1, 10))
        self.assertEqual(v.key(b), ("Proverbs", 38, 1, 38, 13))

    def test_a_part_with_no_digit_is_a_rubric(self):
        self.assertEqual(v.parse_citations("Կարգ Ոտնլուայի"),
                         [{"raw": "Կարգ Ոտնլուայի", "rubric": True}])

    def test_words_before_the_book_or_after_the_verses_are_a_label(self):
        (after,) = v.parse_citations("Ղկ. 12.4-9 որք գտանին ի ճաշոցի")
        self.assertEqual((v.key(after), after["label"]),
                         (("Luke", 12, 4, 12, 9), "որք գտանին ի ճաշոցի"))
        (before,) = v.parse_citations("զկնի լուացման Յվհ. 13.16-30")
        self.assertEqual((v.key(before), before["label"]),
                         (("John", 13, 16, 13, 30), "զկնի լուացման"))


class TestTheClassRecord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cross.load_classes()

    def test_every_row_has_a_known_class_and_a_note(self):
        for r in self.rows:
            self.assertIn(r["class"], cross.CLASSES, r["calendar"])
            self.assertTrue(r["note"], r["calendar"])

    def test_no_two_rows_class_the_same_item(self):
        seen = set()
        for r in self.rows:
            for day in sorted(r["days"]) if r["days"] else [None]:
                k = (r["calendar"], r["engine"], day)
                self.assertNotIn(k, seen, k)
                seen.add(k)

    def test_a_row_naming_its_days_wins(self):
        item = {"cal": "John 9.39-10.10", "engine": None}
        self.assertEqual(cross.classify(item, "C21:01-18", self.rows)["class"], "question")
        self.assertEqual(cross.classify(item, "E24:12-15", self.rows)["class"],
                         "oratsoyts-misprint")
        self.assertIsNone(cross.classify(item, "E20:12-15", self.rows))

    def test_citations_round_trip(self):
        for c in ("Isaiah 1.2-15", "Matthew 22.34-23.39", "Obadiah 1.21"):
            (k,) = cross.keys_of(c)
            self.assertEqual(cross.fmt(k), c)


if __name__ == "__main__":
    unittest.main()
