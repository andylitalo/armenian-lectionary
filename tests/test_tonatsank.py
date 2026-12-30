"""The Etchmiadzin 2020 Տօնացանկ's reader (`dev/tonatsank.py`) and its register
(`docs/verification/tonatsank-etchmiadzin-2020.tsv`).

The Տօնացանկ has no licence and its text is not committed, so the layout tests use
synthetic pages written for the test in its format. The register is checked against the
engine without the PDF. Where the maintainer's copies are present (``TONATSANK_SOURCE``, the
PDF or the text ``dev/tonatsank.py --extract`` writes, and ``ORATSOYTS_E20``, the
Etchmiadzin 2020 Օրացոյց), the register is redrafted and compared byte for byte.
"""
import datetime
import os
import sys
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "dev"))

import tonatsank as t  # noqa: E402
import verify_oratsoyts as v  # noqa: E402
from armenian_lectionary import compute_armenian_lectionary  # noqa: E402

M = t.PAGE_MARK


def header(day: int) -> str:
    """The header of January ``day`` 2020 (January 1 is a Wednesday), tone ԱՁ."""
    d = datetime.date(2020, 1, day)
    return f"{day} {v.WEEKDAYS[d.weekday()]}. ԱՁ."


# Two pages in the Տօնացանկ's layout: page furniture (the page number, the year, the
# title-case running head, the month's day count), a day whose citations cross the page
# («Բ» at the foot, «Մնաց.» at the head of the next), a comma for a period, the
# abbreviations the Օրացոյցներ do not use, a citation continuing the previous book, and
# days that list no citation.
PAGES = (
    M + "ՅՈՒՆՈՒԱՐ \n(31 օր)\n"
    + header(1) + " Գ օր Ս. Ծնն դեան պա հոց: Եբր. 12.5-17: Ղուկ. 20.41-21.4: \n"
    + header(2) + " Սր բոցն: Օսէէ 10.11-12: Ամոս 5.10-14: Յովն, 4.2: \n"
    + header(3) + " Պահք: Իմաստ. 5.16-23: Ես. 35.1-2: 61.6-7: Գ Թագ. 7.38-40: Բ \n"
    + " \n2020 \n7\n"
    + M + "8 \nՅունուար\n"
    + "Մնաց. 4.2-6: Ղուկ. 2.21: \n"
    + header(4) + " Ա օր Ա ռա ջա ւո րաց պա հոց:\n"
    + header(5) + " Բ օր: Բ օր. 6.4-7.10: Բ Մակ. 6.18-7.42: \n"
    + header(6) + " Ժողովոյն 381.4 թ.: \n"
    + header(7) + " Գ կիր.: Ես. 61.10-\n62.9: Բ Տիմ. 2.15-26: \n"
)


class TestTheLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.days = t.parse(PAGES, 2020)

    def cited(self, i):
        return [t.cross.fmt(v.key(r)) for r in self.days[i]["readings"]]

    def test_every_day_is_read_and_dated(self):
        self.assertEqual([d["date"].day for d in self.days], [1, 2, 3, 4, 5, 6, 7])
        self.assertTrue(all(not d["problems"] for d in self.days))
        self.assertEqual([d["tone"] for d in self.days], ["ԱՁ"] * 7)
        self.assertFalse(t.whole_year(self.days))

    def test_the_page_is_the_page_the_header_is_on(self):
        self.assertEqual([d["page"] for d in self.days], [1, 1, 1, 2, 2, 2, 2])

    def test_citations_in_order(self):
        self.assertEqual(self.cited(0), ["Hebrews 12.5-17", "Luke 20.41-21.4"])

    def test_the_abbreviations_the_oratsoyts_does_not_use(self):
        self.assertEqual(self.cited(1), ["Hosea 10.11-12", "Amos 5.10-14", "Jonah 4.2"])
        self.assertEqual(self.cited(4), ["Deuteronomy 6.4-7.10", "2 Maccabees 6.18-7.42"])

    def test_a_comma_for_the_period_is_repaired_and_reported(self):
        self.assertEqual(self.days[1]["repaired"], ["Յովն,"])

    def test_a_citation_run_crossing_the_page_and_its_furniture(self):
        # «Բ» at the foot of page 1, then the page number, the year, the running head.
        self.assertEqual(self.cited(2), ["Wisdom 5.16-23", "Isaiah 35.1-2", "Isaiah 61.6-7",
                                         "1 Kings 7.38-40", "2 Chronicles 4.2-6", "Luke 2.21"])

    def test_a_day_with_no_citation(self):
        self.assertIsNone(self.days[3]["readings"])
        self.assertEqual(self.days[3]["name"], "Ա օր Ա ռա ջա ւո րաց պա հոց")

    def test_a_part_with_a_verse_that_is_not_a_citation_is_reported(self):
        self.assertIsNone(self.days[5]["readings"])
        self.assertEqual(self.days[5]["unread"], ["Ժողովոյն 381.4 թ."])

    def test_a_range_broken_at_the_line_end(self):
        self.assertEqual(self.cited(6), ["Isaiah 61.10-62.9", "2 Timothy 2.15-26"])

    def test_faults_name_what_the_parse_left_unread(self):
        # The test's comma is on January 2, so it is not the repair REPAIRS lists.
        self.assertEqual(t.faults(self.days), ["2020-01-02 REPAIRED 'Յովն,'",
                                               "2020-01-06 UNREAD 'Ժողովոյն 381.4 թ.'"])
        self.assertFalse(t.faults([d for d in self.days if d["date"].day not in (2, 6)]))

    def test_a_text_without_page_marks_has_no_pages(self):
        days = t.parse(PAGES.replace(M, ""), 2020)
        self.assertEqual(len(days), 7)
        self.assertEqual({d["page"] for d in days}, {None})


class TestTheComparisons(unittest.TestCase):
    A, B, C = ("Isaiah", 1, 1, 1, 5), ("Romans", 1, 1, 1, 7), ("Luke", 1, 1, 1, 4)

    def test_status(self):
        A, B, C = self.A, self.B, self.C
        self.assertEqual(t.status([A, B], [A, B]), "exact")
        self.assertEqual(t.status([A, C], [A, B, C]), "within")
        self.assertEqual(t.status([C, A], [A, B, C]), "order")
        self.assertEqual(t.status([A, ("Isaiah", 1, 2, 1, 5)], [A, B]), "disagree")

    @staticmethod
    def listed(*keys):
        return [{"raw": "", "book": k[0], "sc": k[1], "sv": k[2], "ec": k[3], "ev": k[4]}
                for k in keys]

    def test_against_the_oratsoyts(self):
        A, B, C = self.A, self.B, self.C
        mine = self.listed(A, B, C)
        self.assertEqual(t.oratsoyts_status(mine, None), "silent")
        self.assertEqual(t.oratsoyts_status(None, self.listed(A)), "none")
        self.assertEqual(t.oratsoyts_status(mine, self.listed(A, B, C)), "exact")
        self.assertEqual(t.oratsoyts_status(mine, self.listed(A, C)), "more")
        self.assertEqual(t.oratsoyts_status(self.listed(B), self.listed(A, B)), "fewer")
        self.assertEqual(t.oratsoyts_status(mine, self.listed(C, B, A)), "order")
        self.assertEqual(t.oratsoyts_status(mine, self.listed(A, ("Mark", 1, 1, 1, 8))),
                         "disagree")

    def test_match_against_the_engines_day(self):
        # 2020-01-14: the print's Malachi 4.5-7, served as its 1895 base 4:5-6 then 4:4.
        e = compute_armenian_lectionary(datetime.date(2020, 1, 14))
        same = self.listed(("Isaiah", 40, 3, 40, 5))[0]
        base = self.listed(("Malachi", 4, 5, 4, 7))[0]
        near = self.listed(("Malachi", 4, 4, 4, 6))[0]
        none = self.listed(("Jonah", 1, 1, 1, 2))[0]
        self.assertEqual(t.match(same, e), ("Isaiah 40.3-5", "midday", "same"))
        self.assertEqual(t.match(base, e), ("Malachi 4.5-7", "midday", "base"))
        self.assertEqual(t.match(near, e)[2], "overlap")
        self.assertEqual(t.match(none, e), ("", "", "none"))


class TestTheRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = t.load_register()

    def test_it_holds_every_day_with_a_page_and_its_classes(self):
        self.assertEqual(t.verify_register(self.rows), [])

    def test_the_counts(self):
        cited = [r for r in self.rows if r["cited"]]
        self.assertEqual(len(cited), 1274)
        self.assertEqual(len({r["date"] for r in cited}), 362)
        self.assertEqual(sum(1 for r in cited if r["class"]), 47)
        self.assertEqual(len({r["date"] for r in cited if r["oratsoyts"] == "silent"}), 241)
        self.assertEqual({r["oratsoyts"] for r in cited}, {"=", "silent"})

    def test_every_hand_made_class_is_used_where_it_says(self):
        """Each row of tonatsank-classes.tsv classes the register's citation on each of its
        days, so no row is stale."""
        cited = {(r["date"][5:], r["cited"], r["engine"]): r["class"] for r in self.rows}
        for c in t.cross.load_classes(t.CLASSES_TSV):
            for day in sorted(c["days"]):
                with self.subTest(day=day, cited=c["calendar"]):
                    self.assertEqual(cited.get((day[4:], c["calendar"], c["engine"])),
                                     c["class"])

    def test_the_sha256_is_the_one_read(self):
        with open(t.REGISTER, encoding="utf-8") as f:
            self.assertIn(f"sha256:{t.SHA256}", f.read())

    def test_the_engine_still_serves_what_the_register_says(self):
        """Each row's engine citation is among the day's readings, in the row's office, and
        a row with no class is one of its ranges: a change to what the engine serves on a
        listed day fails here, and the register is redrafted (dev/tonatsank.py --write)."""
        by_date = {}
        for r in self.rows:
            by_date.setdefault(r["date"], []).append(r)
        for date, rows in by_date.items():
            e = compute_armenian_lectionary(datetime.date.fromisoformat(date))
            printed = [x["printed"] for x in e["ReadingsRefs"]]
            svc = t._services(e)
            for r in rows:
                if not r["engine"]:
                    continue
                with self.subTest(date=date, cited=r["cited"]):
                    self.assertIn(r["engine"], printed)
                    self.assertEqual(r["service"], svc[printed.index(r["engine"])])
                    if not r["class"]:
                        ref = e["ReadingsRefs"][printed.index(r["engine"])]
                        self.assertIn(r["cited"], [t.cross.fmt(k) for k in t._ranges(ref)])


SOURCE = os.environ.get("TONATSANK_SOURCE")
E20 = os.environ.get("ORATSOYTS_E20")


@unittest.skipUnless(SOURCE and E20 and os.path.exists(SOURCE) and os.path.exists(E20),
                     "TONATSANK_SOURCE and ORATSOYTS_E20 (the maintainer's copies) not set")
class TestTheRedraft(unittest.TestCase):
    def test_the_register_is_the_redraft(self):
        days = t.parse(t.read_source(Path(SOURCE)))
        self.assertTrue(t.whole_year(days))
        self.assertEqual(t.faults(days), [])
        e20 = t.oratsoyts_days(v.read_edition(Path(E20)))
        rows, unclassified = t.draft(days, e20)
        self.assertEqual(unclassified, [])
        self.assertEqual(t.render(rows), t.REGISTER.read_text(encoding="utf-8"))


@unittest.skipUnless(SOURCE and os.path.exists(SOURCE),
                     "TONATSANK_SOURCE (the maintainer's copy) not set")
class TestTheSeeRegistersRows(unittest.TestCase):
    """The see register's T20 rows (``docs/sources/oratsoyts-serve.tsv``) are the
    drafter's, from the Տօնացանկ and the Օրացոյց's printed days the register holds."""

    def test_the_t20_rows_are_the_redraft(self):
        import oratsoyts_serve as serve  # noqa: E402
        held = [[r[c] for c in serve.COLUMNS] for r in serve.read()]
        primary = [r for r in held if r[0] != "T20"]
        rows = serve.draft_supplement(Path(SOURCE), "T20", primary)
        self.assertEqual(rows, [r for r in held if r[0] == "T20"])


if __name__ == "__main__":
    unittest.main()
