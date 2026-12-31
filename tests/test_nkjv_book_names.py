"""The engine serves NKJV book names in English (issue #77, 3.0.0).

The shipped tables keep the source's heads ("St. Paul's Epistle to the Romans"); the
rename happens once, where the result is assembled (book_names.served_citation, applied
in engine.compute_armenian_lectionary). These tests hold both halves of that: every
English citation string the engine serves carries the NKJV head, and nothing that reads
the source's heads -- the Armenian translation -- sees the rename.

Self-contained: sweeps the reference range 2001-2027 with no cache needed.
"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.book_names import (  # noqa: E402
    NKJV_BOOK_NAMES, served_citation, served_head)


def unaligned(refs: list) -> list:
    """``ReadingsRefs`` without ``alignment``, the one key of it that follows ``language``
    (the KJV's ranges under ``en``, Nor Ejmiatsin's under ``hy``)."""
    return [{k: v for k, v in ref.items() if k != "alignment"} for ref in refs]


def unnamed(result: dict) -> dict:
    """``result`` without what ``language`` changes: the day's name, ``ReadingsList``,
    the observance, service and non-scripture reading names, ``ReadingsRefs``' and
    ``Psalms``' and ``OfficeGospels``' ``alignment``, ``Basis``' ``text`` (and
    ``text_language``, which says it is not yet in Armenian) and ``Language``."""
    out = {k: v for k, v in result.items()
           if k not in ("Liturgical Day", "ReadingsList", "Language")}
    out["ReadingsRefs"] = unaligned(result["ReadingsRefs"])
    out["Psalms"] = unaligned(result["Psalms"])
    out["Observances"] = [{**o, "name": None} for o in result["Observances"]]
    out["NonScriptureReadings"] = [{**x, "name": None}
                                   for x in result["NonScriptureReadings"]]
    out["OfficeGospels"] = unaligned(result["OfficeGospels"])
    out["Basis"] = [{k: v for k, v in b.items() if k not in ("text", "text_language")}
                    for b in result["Basis"]]

    def unparted(places):
        return [{**r, "part": r["part"] and r["part"]["id"]} for r in places]
    out["Services"] = [{**g, "name": None, "items": unparted(g["items"])}
                       for g in result["Services"]]
    return out


SOURCE_HEADS = frozenset(NKJV_BOOK_NAMES)
SERVED_HEADS = frozenset(NKJV_BOOK_NAMES.values())


def _pieces(citation):
    return citation.split(", ")


def _starts_with_source_head(piece):
    return any(piece.startswith(h + " ") for h in SOURCE_HEADS)


class TestTheRenameTable(unittest.TestCase):
    def test_the_issue_77_renames(self):
        self.assertEqual(len(NKJV_BOOK_NAMES), 21)
        self.assertEqual(NKJV_BOOK_NAMES["Acts of the Apostles"], "Acts")
        self.assertEqual(NKJV_BOOK_NAMES["St. Paul's Epistle to the Romans"], "Romans")
        self.assertEqual(NKJV_BOOK_NAMES["St. John's First Epistle General"], "1 John")
        self.assertEqual(NKJV_BOOK_NAMES["St. Jude's General Epistle"], "Jude")

    def test_one_served_head_per_source_head(self):
        self.assertEqual(len(SERVED_HEADS), len(NKJV_BOOK_NAMES))
        self.assertFalse(SOURCE_HEADS & SERVED_HEADS)

    def test_books_outside_the_nkjv_keep_their_names(self):
        for head in ("Wisdom", "Baruch", "Judith", "2 Maccabees", "Azariah"):
            self.assertEqual(served_head(head), head)
        # The Song's Armenian addition is served as its chapter 9, under the Song's own
        # head, in both pieces of the composite (#79).
        self.assertEqual(served_citation("Song of Solomon 8.14, Song of Solomon 9.1-6"),
                         "Song of Solomon 8.14, Song of Solomon 9.1-6")

    def test_the_armenian_map_stays_keyed_on_the_source_heads(self):
        # language="hy" translates BEFORE the rename, so book_names_hy.json is not
        # re-keyed: every renamed head must still be one of its keys.
        if not engine._BOOK_NAMES_HY:
            self.skipTest("book_names_hy.json not present")
        self.assertLessEqual(SOURCE_HEADS, set(engine._BOOK_NAMES_HY))
        self.assertFalse(SERVED_HEADS & set(engine._BOOK_NAMES_HY))


class TestServedCitation(unittest.TestCase):
    def test_only_the_head_moves(self):
        self.assertEqual(served_citation("St. Paul's Epistle to the Hebrews 12.18-27"),
                         "Hebrews 12.18-27")
        self.assertEqual(served_citation("Acts of the Apostles 2.42-3.21"),
                         "Acts 2.42-3.21")

    def test_every_piece_of_a_composite(self):
        self.assertEqual(
            served_citation("Daniel 3.1-23, Azariah. 1-68"), "Daniel 3.1-23, Azariah. 1-68")
        self.assertEqual(
            served_citation("St. James General Epistle 1.1-12, Acts of the Apostles 1.1"),
            "James 1.1-12, Acts 1.1")

    def test_other_heads_pass_through(self):
        for citation in ("John 3.16", "1 Kings 2.1-11", "Romans 8.12-27",
                         "Պողոս առաքեալի թուղթը հռոմեացիներին 8.12-27"):
            self.assertEqual(served_citation(citation), citation)

    def test_idempotent(self):
        for source in SOURCE_HEADS:
            once = served_citation(source + " 1.1")
            self.assertEqual(served_citation(once), once)


class TestServedOutput(unittest.TestCase):
    """One sweep of 2001-2027 in both languages."""

    @classmethod
    def setUpClass(cls):
        cls.days = []
        d = datetime.date(engine.REFERENCE_MIN_YEAR, 1, 1)
        end = datetime.date(engine.REFERENCE_MAX_YEAR, 12, 31)
        while d <= end:
            en = engine.compute_armenian_lectionary(d, language="en")
            # The source's list in its own heads, with a joined day's second proper
            # (engine._serve_joined_days: IR-4 on January 11 and 12, IR-23, IR-24) and the
            # proper a Second Volume row's rubric reads (engine._serve_second_volume_reads:
            # Abgar's Tuesday), with the print's citations where it numbers a reading
            # otherwise (print_citations.py), which come first, then each at its 1895 base
            # (alignment.py), still in the source's heads; both keyed on the proper's ids.
            base = dict(engine._compute_lectionary(d), ObservanceIds=en["ObservanceIds"])
            engine._serve_joined_days(base)
            proper = engine._serve_second_volume_reads(base, d)
            source = engine._PRINT_CITATIONS.apply(base["ReadingsList"], proper)
            day = {"ReadingsList": source, "ObservanceIds": en["ObservanceIds"]}
            engine._serve_print_alignment(day, [served_citation(r) for r in source], proper)
            source = day["ReadingsList"]
            cls.days.append((d, source, en,
                             engine.compute_armenian_lectionary(d, language="hy")))
            d += datetime.timedelta(days=1)

    def test_every_renamed_head_is_served_and_no_source_head_is(self):
        served = set()
        for d, _source, en, _hy in self.days:
            strings = list(en["ReadingsList"])
            strings += [ref["citation"] for ref in en["ReadingsRefs"]]
            for citation in strings:
                for piece in _pieces(citation):
                    self.assertFalse(_starts_with_source_head(piece), (d, piece))
                    served.update(h for h in SERVED_HEADS if piece.startswith(h + " "))
            for ref in en["ReadingsRefs"]:
                self.assertNotIn(ref["book"], SOURCE_HEADS, d)
                if ref["book"] in SERVED_HEADS:
                    served.add(ref["book"])
        self.assertEqual(served, SERVED_HEADS)

    def test_english_is_the_source_list_renamed(self):
        for d, source, en, _hy in self.days:
            self.assertEqual(en["ReadingsList"], [served_citation(r) for r in source], d)

    def test_a_short_head_has_its_own_kind(self):
        # A prefix match on the heads would file "1 John" under the Gospels.
        for d, _source, en, _hy in self.days:
            for ref in en["ReadingsRefs"]:
                if ref["book"] in ("1 John", "2 John", "3 John"):
                    self.assertEqual(ref["kind"], "epistle", d)

    def test_armenian_is_translated_from_the_source_heads(self):
        for d, source, _en, hy in self.days:
            self.assertEqual(
                hy["ReadingsList"],
                [engine._translate_reading(r, engine._BOOK_NAMES_HY) for r in source], d)

    def test_readings_refs_do_not_vary_by_language(self):
        # But for ``alignment``, which is in the language's Bible's numbering.
        for d, _source, en, hy in self.days:
            self.assertEqual(unaligned(en["ReadingsRefs"]), unaligned(hy["ReadingsRefs"]), d)

    def test_only_the_names_vary_by_language(self):
        for d, _source, en, hy in self.days:
            self.assertEqual(unnamed(en), unnamed(hy), d)
            self.assertEqual(len(en["ReadingsList"]), len(hy["ReadingsList"]), d)


if __name__ == "__main__":
    unittest.main()
