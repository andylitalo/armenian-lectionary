"""The printed Տօնացոյց's citations, served where they differ from the source's (#78).

``docs/sources/print-serve.tsv`` is the register: one row per printed line whose own day
serves another citation, with the citation served from 3.0.0 and why.
``armenian_lectionary/data/print_citations.json`` is its projection, and the engine
substitutes it at output (``armenian_lectionary/print_citations.py``). Needs no cache and
no book text. One engine sweep over 1924-2532 (``TestTheRegisterIsTheDraft``) takes about
70 s of CPU, spread over the machine's cores.
"""
import csv
import datetime
import functools
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.book_names import served_citation  # noqa: E402
from armenian_lectionary.print_citations import (  # noqa: E402
    PRINT_CITATIONS_PATH, PrintCitations)
from dev.print_pass import __main__ as cli  # noqa: E402
from dev.print_pass import serve  # noqa: E402
from dev.print_pass.citations import parse  # noqa: E402
from tests.test_reading_services import readings_of  # noqa: E402


# The source's composite, which the print reads as one reading, Daniel 3.1-90.
DANIEL_COMPOSITE = "Daniel 3.1-23, Azariah. 1-68"


def _register():
    return serve.read()


def _printed_lines():
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    lines: dict[str, list[dict]] = {}
    for r in rows:
        if r["line"]:
            lines.setdefault(r["line"], []).append(r)
    return lines


def _printed(result):
    """A day's readings as the print cites them (``ReadingsRefs[i]["printed"]``): what this
    register substitutes, before ``ReadingsList`` serves each at its 1895 base
    (``alignment.py``)."""
    return [r["printed"] for r in result["ReadingsRefs"]]


def _day(iso, language="en", substitute=True):
    if substitute:
        return engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso),
                                                  language=language)
    shipped = engine._PRINT_CITATIONS
    engine._PRINT_CITATIONS = PrintCitations()
    try:
        return engine.compute_armenian_lectionary(datetime.date.fromisoformat(iso),
                                                  language=language)
    finally:
        engine._PRINT_CITATIONS = shipped


class TestTheRegister(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _register()

    def test_columns_and_rules(self):
        self.assertTrue(self.rows)
        for r in self.rows:
            self.assertEqual(tuple(r), serve.COLUMNS, r)
            self.assertIn(r["rule"], serve.RULES, r)
            self.assertTrue(r["ids"] and r["from"] and r["date"], r)
            # Only the print, a misprint's meaning, a decision and a cento's piece change
            # what is served; only a piece serves nothing.
            if r["rule"] not in serve.CHANGING:
                self.assertEqual(r["to"], r["from"], r)
            self.assertEqual(r["to"] == "", r["rule"] == "piece", r)
            for c in (r["from"], r["to"]) if r["to"] else (r["from"],):
                if c == DANIEL_COMPOSITE:
                    continue
                # A composite (the Song with its chapter 9) parses piece by piece, each piece
                # in the first one's book.
                pieces = [parse(p) for p in c.split(", ")]
                self.assertTrue(all(pieces), r)
                self.assertEqual({p.book for p in pieces}, {pieces[0].book}, r)
                self.assertNotIn("  ", c, r)

    def test_every_id_is_an_observance(self):
        for r in self.rows:
            for i in r["ids"].split("|"):
                self.assertIn(i, engine._OBSERVANCE_CATALOG, r)

    def test_every_line_is_a_printed_citation(self):
        printed = _printed_lines()
        for r in self.rows:
            self.assertIn(r["line"], printed, r)

    def test_one_row_per_line_and_reading(self):
        keys = [(r["line"], r["from"]) for r in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_the_decisions_are_registered_as_decided(self):
        # A decision is keyed on a line (all its rows) or on a line and the source's citation.
        for keys, want in ((serve.HOLDS, "hold"), (serve.DECIDED, "decided"),
                           (serve.EXCERPT, "excerpt"), (serve.PIECES, "piece")):
            for key in keys:
                rows = [r for r in self.rows if key in (r["line"], (r["line"], r["from"]))]
                self.assertTrue(rows, key)
                for r in rows:
                    self.assertEqual(r["rule"], want, key)
        for line, (to, _why) in serve.DECIDED.items():
            (row,) = [r for r in self.rows if r["line"] == line]
            self.assertEqual(row["to"], to, line)

    def test_a_partial_verse_is_noted_on_its_line(self):
        for r in self.rows:
            self.assertEqual(r["partial"], serve.partial(r["line"], r["from"]), r)

    def test_every_printed_line_that_is_not_served_is_accounted_for(self):
        # A line with no exact reading is in the register, or needs none
        # (serve.UNREGISTERED), or is a misprint whose meaning is served.
        registered = {r["line"] for r in self.rows}
        self.assertFalse(registered & set(serve.UNREGISTERED))
        for line, rows in _printed_lines().items():
            if any(r["match"] == "exact" for r in rows):
                continue
            if line in registered or line in serve.UNREGISTERED:
                continue
            self.assertTrue(all(r["how"] == "misprint" for r in rows), line)

    def test_the_projection_is_current(self):
        with open(PRINT_CITATIONS_PATH, encoding="utf-8") as f:
            self.assertEqual(f.read(), serve.render_json(self.rows),
                             "print_citations.json is stale: "
                             "run python -m dev.print_pass.serve")

    def test_no_hold_or_kept_reading_is_shipped(self):
        # Keyed on (line, the source's citation): one line can hold a changed reading and
        # another that is not (Palm Sunday's morning cento, p471.058, and its pieces).
        shipped = {(s.line, s.source) for s in engine._PRINT_CITATIONS.substitutions}
        for r in self.rows:
            self.assertEqual((r["line"], r["from"]) in shipped, r["from"] != r["to"], r)
        held = [(r["line"], r["from"]) for r in self.rows if r["rule"] == "hold"]
        self.assertEqual(len(held), len(serve.HOLDS))
        self.assertFalse(set(held) & shipped)


class TestEachRowOnItsDay(unittest.TestCase):
    """On the row's date the source's citation is served under one of the row's ids, and
    the row's citation is served in its place."""

    def test_before_and_after(self):
        for r in _register():
            before = _day(r["date"], substitute=False)
            self.assertIn(served_citation(r["from"]), _printed(before), r)
            self.assertTrue(set(r["ids"].split("|")) & set(before["ObservanceIds"]), r)
            after = _printed(_day(r["date"]))
            if r["to"]:
                self.assertIn(served_citation(r["to"]), after, r)
            if r["to"] != r["from"]:
                self.assertNotIn(served_citation(r["from"]), after, r)


@functools.lru_cache(maxsize=None)
def _sweep():
    """Each day of 2001-2027, in both languages."""
    days = []
    d = datetime.date(engine.REFERENCE_MIN_YEAR, 1, 1)
    while d.year <= engine.REFERENCE_MAX_YEAR:
        days.append((d, engine._compute_lectionary(d)["ReadingsList"],
                     engine.compute_armenian_lectionary(d),
                     engine.compute_armenian_lectionary(d, language="hy")))
        d += datetime.timedelta(days=1)
    return days


class TestTheSubstitutions(unittest.TestCase):

    def test_at_most_one_substitution_per_reading(self):
        for d, source, en, _hy in _sweep():
            hits = [s.source for s in engine._PRINT_CITATIONS.matches(source,
                                                                       en["ObservanceIds"])]
            self.assertEqual(len(hits), len(set(hits)), d)

    def test_a_substituted_list_is_not_substituted_again(self):
        for d, source, en, _hy in _sweep():
            once = engine._PRINT_CITATIONS.apply(source, en["ObservanceIds"])
            self.assertEqual(engine._PRINT_CITATIONS.apply(once, en["ObservanceIds"]),
                             once, d)

    def test_both_languages_carry_the_same_numbers(self):
        numbers = re.compile(r"\d[\d.,\-]*$")
        for d, _source, en, hy in _sweep():
            self.assertEqual([numbers.search(r).group() for r in en["ReadingsList"]],
                             [numbers.search(r).group() for r in hy["ReadingsList"]], d)
            # ``alignment`` alone is in the language's Bible's numbering.
            self.assertEqual([{k: v for k, v in x.items() if k != "alignment"}
                              for x in en["ReadingsRefs"]],
                             [{k: v for k, v in x.items() if k != "alignment"}
                              for x in hy["ReadingsRefs"]], d)

    def test_no_served_citation_has_a_double_space(self):
        for d, _source, en, hy in _sweep():
            for r in en["ReadingsList"] + hy["ReadingsList"]:
                self.assertNotIn("  ", r, d)

    def test_great_friday_is_served_with_single_spaces(self):
        got = _day("2026-04-03")["ReadingsList"]
        self.assertIn("Hebrews 9.11-28", got)
        self.assertIn("1 Peter 3.17-20", got)

    def test_one_citation_printed_three_ways(self):
        # Hosea 14.6-7 in the source: Sophia (p519.029), the Varag fast (p535.023) and
        # Juliana (p544.029, a misprinted chapter) print three different ends. All three
        # are served at one 1895 base, 14.6-8 (alignment.py).
        for iso, want in (("2026-07-30", "Hosea 14.6-9"), ("2026-09-22", "Hosea 14.6-8"),
                          ("2026-11-23", "Hosea 14.6-8")):
            got = _day(iso)
            hosea = [r for r in _printed(got) if r.startswith("Hosea")]
            self.assertEqual(hosea, [want], (iso, got["ObservanceIds"]))
            self.assertEqual([r for r in got["ReadingsList"] if r.startswith("Hosea")],
                             ["Hosea 14.6-8"], iso)

    def test_two_propers_serving_one_list_are_told_apart(self):
        # The Fathers of Egypt (p545.046) print Proverbs 21.15-25, Anthony the Hermit
        # (p461.007, a misprinted start) 21.15-24; the source serves both one list.
        self.assertIn("Proverbs 21.15-25", _day("2026-12-03")["ReadingsList"])
        self.assertIn("Proverbs 21.15-24", _day("2027-07-24")["ReadingsList"])

    def test_the_armenian_reads_the_prints_citation(self):
        # 1 Samuel from 3:21's last sentence (p468.012), in both languages.
        self.assertIn("1 Samuel 3.21-4.18", _day("1924-03-13")["ReadingsList"])
        self.assertIn("Ա Թագաւորութիւններ 3.21-4.18",
                      _day("1924-03-13", language="hy")["ReadingsList"])

    def test_the_held_readings_are_the_sources(self):
        self.assertIn("Exodus 15.22-27", _day("2026-01-06")["ReadingsList"])


class TestTheSongOfSongs(unittest.TestCase):
    """Issue #79: the Armenian addition after 8:14, served as the Song's chapter 9 (the 1895
    text numbers it a second 8:1-6), and the Song's other readings in the print's numbers."""

    ASSUMPTION = "Song of Solomon 4.9-15, Song of Solomon 9.6"
    VIRGINS = "Song of Solomon 8.14, Song of Solomon 9.1-6"

    def test_the_assumption_and_its_fourth_and_seventh_days(self):
        # p523.019-022: 4:9-15, then «Ը. 14. Տէր արար զքեզ … անտխեղծ», the addition's 6.
        for iso in ("2026-08-16", "2026-08-19", "2026-08-22"):
            got = _day(iso)["ReadingsList"]
            self.assertIn(self.ASSUMPTION, got, iso)
            self.assertNotIn("Song of Solomon 4.9-15", got, iso)
        # The third, sixth and ninth days read 6.3-8 (p524.071), with no addition.
        self.assertIn("Song of Solomon 6.3-8", _day("2026-08-18")["ReadingsList"])

    def test_the_virgins_days(self):
        # Nune and Mane (p509.024), Thecla, Barbara and Pelagia (p537.013), Juliana and
        # Basilla (p544.027): «Ը. 14. Փախիր եղբօրորդի … անտխեղծ».
        for iso in ("2026-06-09", "2026-10-06", "2026-11-23"):
            got = _day(iso)
            self.assertIn(self.VIRGINS, got["ReadingsList"], (iso, got["ObservanceIds"]))
            self.assertNotIn("Song of Solomon 8.14", got["ReadingsList"], iso)

    def test_chapter_9_is_a_second_piece_in_readings_refs(self):
        # One entry, as for every ReadingsList entry, naming both ranges.
        (ref,) = [r for r in _day("2026-11-23")["ReadingsRefs"] if r["citation"] == self.VIRGINS]
        self.assertEqual([(r["book"], r["start_chapter"], r["start_verse"], r["end_chapter"],
                           r["end_verse"]) for r in ref["ranges"]],
                         [("Song of Solomon", 8, 14, 8, 14), ("Song of Solomon", 9, 1, 9, 6)])
        self.assertEqual((ref["start_chapter"], ref["end_chapter"], ref["end_verse"]),
                         (8, 8, 14))

    def test_the_armenian_names_both_pieces(self):
        self.assertIn("Երգ երգոց 4.9-15, Երգ երգոց 9.6",
                      _day("2026-08-16", language="hy")["ReadingsList"])
        self.assertIn("Երգ երգոց 8.14, Երգ երգոց 9.1-6",
                      _day("2026-11-23", language="hy")["ReadingsList"])

    def test_the_songs_numbers_are_the_prints(self):
        palm = _printed(_day("2026-03-29"))
        # The morning cento at its outer bounds (p471.058), without the source's 4.16 and
        # 6.9-11, which the Ճաշոց reads inside it, and the Midday's 1:1-2:3 (p471.086), in
        # the 1895 numbering. ReadingsList serves each as the Ճաշոց's pieces (alignment.py;
        # inferred rule IR-20).
        self.assertEqual([r for r in palm if r.startswith("Song")],
                         ["Song of Solomon 2.8-6.11", "Song of Solomon 1.1-2.3"])
        # The Annunciation (p486.073) and the Presentation (p543.020).
        self.assertIn("Song of Solomon 1.1-11", _day("2026-04-07")["ReadingsList"])
        self.assertIn("Song of Solomon 1.1-11", _day("2026-11-21")["ReadingsList"])

    def test_every_song_reading_has_its_service(self):
        # Each Song reading served in the print's numbers, with or without its chapter 9,
        # is in a named group of Services (reading_services.json keys the served citation).
        for iso in ("2026-03-29", "2026-04-07", "2026-06-09", "2026-08-16", "2026-08-19",
                    "2026-08-22", "2026-10-06", "2026-11-21", "2026-11-23"):
            got = _day(iso)
            named = {x["index"] for g in got["Services"] if g["id"] for x in readings_of(g)}
            songs = [i for i, c in enumerate(got["ReadingsList"]) if c.startswith("Song")]
            self.assertTrue(songs, iso)
            for i in songs:
                self.assertIn(i, named, (iso, got["ReadingsList"][i]))


class TestDaniel(unittest.TestCase):
    """The print reads Daniel 3:1-90 as one reading, «Գ. 1 … վ. 90», at the lamplighting of
    Great Saturday (p480.060-065) and of the eve of the Theophany (p550.066-067); it is
    served so in place of the source's composite (maintainer, 2026-12-22)."""

    def test_the_two_rows(self):
        rows = {r["line"]: r for r in _register() if r["from"] == DANIEL_COMPOSITE}
        self.assertEqual({line: (r["ids"], r["to"], r["rule"]) for line, r in rows.items()},
                         {"p480.060-065": ("great_saturday", "Daniel 3.1-90", "print"),
                          "p550.066-067": ("eve_of_the_nativity", "Daniel 3.1-90", "print")})

    def test_no_day_serves_the_composite(self):
        for d, source, en, hy in _sweep():
            for r in (en, hy):
                self.assertFalse([c for c in r["ReadingsList"] if "Azariah" in c
                                  or "Ազարիա" in c], d)
            if DANIEL_COMPOSITE in source:
                i = source.index(DANIEL_COMPOSITE)
                self.assertEqual(en["ReadingsList"][i], "Daniel 3.1-90", d)
                self.assertTrue(hy["ReadingsList"][i].endswith(" 3.1-90"), d)
                self.assertTrue({"great_saturday", "eve_of_the_nativity"}
                                & set(en["ObservanceIds"]), d)


@functools.lru_cache(maxsize=None)
def _source_days():
    """Every distinct day of 1924-2532 as the source has it, swept once (about 70 s of CPU,
    spread over the machine's cores)."""
    return serve.source_days()


class TestTheRegisterIsTheDraft(unittest.TestCase):
    """The register is what ``python -m dev.print_pass.serve --draft`` writes from the
    engine and the decisions in ``dev/print_pass/serve.py``. A change to what the engine
    serves, or to a decision, fails here until both are reviewed and the register is
    rewritten; it is also what would see a substitution start to fire on a day the
    printed line is not for, or a new day serve a citation the print numbers otherwise."""

    def test_the_draft_reproduces_the_register(self):
        self.assertEqual(serve.draft(_source_days()), _register())

    def test_every_day_reads_its_own_printed_proper(self):
        # Day first, and not trusting print-citations.tsv's exact matches, which pair a
        # citation with a line on any page: a served reading that its own proper prints
        # otherwise is in the register, or is said to need no row, or belongs to another
        # proper the day also reads (serve.NOT_OWN_DAY).
        rows = _register()
        explained = {(r["line"], served_citation(r["to"])) for r in rows if r["to"]}
        explained |= set(serve.NOT_OWN_DAY)
        unexplained = [
            (first, n, ids, reading, cands)
            for first, n, ids, reading, cands in serve.day_gaps(_source_days(),
                                                                engine._PRINT_CITATIONS)
            if not any((line, reading) in explained or line in serve.UNREGISTERED
                       for line, _ in cands)]
        self.assertEqual(unexplained, [])


if __name__ == "__main__":
    unittest.main()
