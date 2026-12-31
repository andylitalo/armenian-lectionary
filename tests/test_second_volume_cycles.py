"""The Second Volume cycle artifact still comes out of its generator.

``armenian_lectionary/data/second_volume_cycles.json`` feeds the ``second-volume-cycle``
tier, which sits above the generative laydown because it reads the Tonatsoyts' per-year-type
calendar directly. It is built dev-time by ``dev/build_cycles_from_laydown.py`` from
``docs/sources/second_volume_laydown.tsv`` -- one row per printed day, with the line ids it
was read from -- then committed.

Committed build products rot quietly, so the artifact is pinned to its generator here. The
two failure modes this catches:

  * the laydown or the generator changes and the artifact is not rebuilt (or the reverse);
  * the artifact is hand-edited, which would be invisible otherwise.

This used to re-run ``dev/build_second_volume_cycles.py``, which parsed the old OCR's
English translation and filtered it against the sacredtradition.am cache. That build is
superseded: checked against the book-wide transcription (grabar-ocr, 2026-12-04) its output
named a different saint from the printed line on 419 of the cycle tier's days in 2001-2532,
all in year-types the cache never saw (docs/sources/verification-verify-second-volume.md).
The test now needs neither the OCR nor the cache, so it runs in CI.
"""

import csv
import datetime
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACT = os.path.join(REPO, "armenian_lectionary", "data", "second_volume_cycles.json")
LAYDOWN = os.path.join(REPO, "docs", "sources", "second_volume_laydown.tsv")
INFERRED_RULES = os.path.join(REPO, "docs", "sources", "inferred-rules.md")
SECTION_INDEX = os.path.join(REPO, "docs", "sources", "second_volume_index.csv")


class TestCycleSelectionIsGregorianNotTrueTaregir(unittest.TestCase):
    """The cycle tier is keyed by this year's REFORMED (Gregorian) Easter, never by the
    year's true Taregir letter -- see dev/build_cycles_from_laydown.py's module
    docstring and dev/paschal_index.taregir_for's warning. Both answer real questions;
    they are just DIFFERENT questions, and confusing them once nearly reverted a correct
    fix (docs/observance-name-corrections.md section 7d). This pins the distinction so it
    cannot happen silently again. Needs no ground truth or grabar-ocr -- source-
    independent, so it also covers 2027.
    """

    def test_true_taregir_and_served_easter_key_disagree_every_year(self):
        """Checked across the whole supported range: 0/27 years share a letter between
        dev.paschal_index.taregir_for(y) and ALPHA[k-1] computed from y's REFORMED
        Easter -- i.e. these are never interchangeable, not merely "usually different".
        """
        import datetime

        from dev.paschal_index import ALPHA, taregir_for
        from armenian_lectionary.engine import (
            REFERENCE_MAX_YEAR as MAX_YEAR, REFERENCE_MIN_YEAR as MIN_YEAR, calculate_gregorian_easter,
        )

        agree = 0
        for y in range(MIN_YEAR, MAX_YEAR + 1):
            k = (calculate_gregorian_easter(y) - datetime.date(y, 3, 21)).days
            if taregir_for(y) == ALPHA[k - 1]:
                agree += 1
        self.assertEqual(0, agree)

    def test_2010_is_governed_by_its_reformed_easter_not_its_true_taregir(self):
        """2010's true Taregir is Ա (Julian Easter Mar 22); what's actually served comes
        from the section whose OWN printed label is 04-04 -- 2010's REFORMED Easter.
        Ա's own pages (First Volume p.558) print this canon on July 23/27, dates that
        never appear in what 2010 serves; the section matched by 04-04 prints January 21
        and August 2, exactly what 2010 serves, verbatim against sacredtradition.am.
        """
        import datetime

        from dev.paschal_index import taregir_for
        from armenian_lectionary.engine import _OBSERVANCE_SEP, compute_armenian_lectionary
        from tests._catalog_expectations import text

        self.assertEqual("Ա", taregir_for(2010))
        self.assertEqual(
            text("cyricus_and_his_mother"),
            compute_armenian_lectionary(datetime.date(2010, 1, 21))["Liturgical Day"])
        self.assertEqual(
            text("vahan_of_goghtn") + _OBSERVANCE_SEP + text("gordius_polyeuctus_and_grigoris"),
            compute_armenian_lectionary(datetime.date(2010, 8, 2))["Liturgical Day"])


class TestSecondVolumeCyclesReproduce(unittest.TestCase):
    def test_build_reproduces_the_committed_artifact(self):
        from dev import build_cycles_from_laydown as build
        with open(ARTIFACT, encoding="utf-8") as fh:
            committed = json.load(fh)
        self.assertEqual(
            build.build(build.load_laydown()), committed,
            "dev/build_cycles_from_laydown.py no longer reproduces "
            "second_volume_cycles.json from docs/sources/second_volume_laydown.tsv. "
            "Rebuild and review the diff -- this artifact decides which readings the "
            "second-volume-cycle tier serves.")

    def test_every_printed_row_cites_its_lines(self):
        """A laydown row is a reading of the print, so it names the lines it was read
        from. The only rows without any are leap-year rows the print does not have: they
        rest on an inferred rule, name it in ``basis``, and the rule is written up in
        docs/sources/inferred-rules.md."""
        with open(INFERRED_RULES, encoding="utf-8") as fh:
            register = fh.read()
        with open(LAYDOWN, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(taregir=row["taregir"], date=row["date"], parity=row["parity"]):
                if row["line_ids"]:
                    for lid in row["line_ids"].split():
                        self.assertRegex(lid, r"^p\d{3}\.\d{3}$")
                else:
                    self.assertRegex(row["basis"], r"^not printed: inferred rule IR-\d+")
                    self.assertEqual("leap", row["parity"])
                    rule = re.match(r"not printed: inferred rule (IR-\d+)", row["basis"]).group(1)
                    self.assertIn(f"## {rule}.", register)
                    self.assertTrue(row["note"])

    def test_every_row_names_its_section_as_the_index_does(self):
        """Each row's section, its ``taregir`` and the Easter month-day it prints, is a
        row of docs/sources/second_volume_index.csv (``taregir``, ``easter_md_julian``).
        Section Ք prints no Easter of its own, so both sides leave it blank."""
        with open(SECTION_INDEX, encoding="utf-8", newline="") as fh:
            index = {r["taregir"]: r["easter_md_julian"] for r in csv.DictReader(fh)}
        self.assertEqual(36, len(index))
        self.assertEqual("", index["Ք"])
        with open(LAYDOWN, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(taregir=row["taregir"], date=row["date"], parity=row["parity"]):
                self.assertIn(row["taregir"], index)
                self.assertEqual(index[row["taregir"]], row["easter_md"])


def _day(y, m, d):
    """Past MAX_YEAR on purpose: the year-types the cache never saw start there, and
    ``_compute_lectionary`` has no range guard."""
    from armenian_lectionary.engine import _compute_lectionary
    return _compute_lectionary(datetime.date(y, m, d))


def _name(*ids):
    from armenian_lectionary.engine import _OBSERVANCE_CATALOG, _OBSERVANCE_SEP
    return _OBSERVANCE_SEP.join(_OBSERVANCE_CATALOG[i]["en"] for i in ids)


class TestTheLaydownIsWhatThePrintSays(unittest.TestCase):
    """Days of year-types the sacredtradition.am cache never saw, pinned to the printed
    line. Each was served differently before the artifact was re-derived from the
    book-wide transcription; the line ids are the print's.
    """

    def _assert(self, date, *ids):
        served = _day(*date)
        self.assertEqual("second-volume-cycle", served["Source"])
        self.assertEqual(_name(*ids), served["Liturgical Day"])

    def test_common_years_read_their_own_section(self):
        # Easter March 22 (2285), section Ա: p558.061-063 "30. Thursday. Eugenia ...".
        self._assert((2285, 7, 30), "eugenia_the_virgin_and_family")
        # Easter April 6 (2042), section Հ: p591.035, .039, .042, .044.
        self._assert((2042, 8, 2), "gregory_the_theologian")
        self._assert((2042, 8, 4), "eugenius_macarius_valerius_candidus")
        self._assert((2042, 8, 5), "andrew_the_general_and_martyrs")
        self._assert((2042, 8, 7), "adrian_and_his_wife")
        # Easter April 2 (2051), section Լ: p582.057 Gregory the Theologian on July 29.
        self._assert((2051, 7, 29), "gregory_the_theologian")

    def test_a_cross_referenced_section_reads_the_one_it_points_to(self):
        """Section Յ (Easter April 11) prints no last week before Advent: "the feasts of
        the last week as in letter Մ" (p602.046-052), whose rows are p600.063-073."""
        self._assert((2066, 11, 15), "abraham_and_khoren_moneyless_with_asdvadzadour")
        self._assert((2066, 11, 16), "andrew_the_general_and_martyrs")
        self._assert((2066, 11, 18), "adrian_and_his_wife")

    def test_a_leap_year_reads_january_from_its_first_letter(self):
        """Preface, Third (p555.057-073): the first letter serves until the end of
        February.
        2152 has Easter April 23 and reads January from section Ւ (Easter April 24)."""
        # Section Ւ: p633.004 Eugenios, p633.016 Athenogenes, p633.020 Forefathers,
        # p633.035 Thaddeus.
        self._assert((2152, 1, 27), "eugenius_macarius_valerius_candidus")
        self._assert((2152, 2, 1), "athenogenes_the_bishop_disciples_martyrs")
        self._assert((2152, 2, 3), "forefathers_adam_abel_seth")
        self._assert((2152, 2, 12), "thaddeus_and_sandoukht")

    def test_a_leap_year_with_easter_april_25_reads_january_and_february_from_section_q(self):
        """Section Ք has no Easter of its own: it is the first letter of ՔՓ (3784 is the
        first such year). p639.001-009 lists the Forefathers alone; its Աբրահամու is the
        patriarch, so Abraham and Khoren are kept only on Փ's November 18 (p634.053-056,
        by p636.079-085)."""
        self._assert((3784, 2, 5), "forefathers_adam_abel_seth")
        self._assert((3784, 11, 18), "abraham_and_khoren_moneyless_with_asdvadzadour")

    def test_a_leap_note_replaces_the_sections_row(self):
        # ՂՁ (p593.044-056), leap Easter April 7 (2080): August 5 is Abraham and Khoren
        # with Theodoron, in place of Eugenios.
        self._assert((2080, 8, 5), "abraham_and_khoren_moneyless_with_asdvadzadour")
        # ... and the same section in a common year (2075) keeps Eugenios.
        self._assert((2075, 8, 5), "eugenius_macarius_valerius_candidus")
        # ԼԻ (p580.039-050), leap Easter April 1 (2040): July 28 is the Theologian alone.
        self._assert((2040, 7, 28), "gregory_the_theologian")
        # ՆՅ (p603.051-063), leap Easter April 11 (2004): sacredtradition.am agrees.
        self._assert((2004, 1, 27), "eugenia_the_virgin_and_family")
        self._assert((2004, 1, 29), "eugenius_macarius_valerius_candidus")

    def test_the_winter_days_that_were_a_best_guess(self):
        """January 30 in a common year of Easter April 11 was served by the generative
        laydown as a best guess. Section Յ prints it (p601.063): Gregory the Theologian."""
        self._assert((2066, 1, 30), "gregory_the_theologian")

    def test_february_13_is_the_printed_saint_with_the_presentation_eve(self):
        """Easter April 25 (2038): p636.015-016 puts Thaddeus and Sandoukht on Saturday
        February 13, which is also the eve of the Presentation (First Volume
        p462.052-056). The cycle tier stands aside; the eve composite takes the printed
        saint's canon as its base and appends the eve's block -- the shape
        sacredtradition.am serves on 2010-02-13 and 2021-02-13 for the saint of those
        years. Before, the day was an unnamed estimate with no readings."""
        served = _day(2038, 2, 13)
        self.assertEqual("first-volume-composite", served["Source"])
        self.assertEqual(_name("thaddeus_and_sandoukht"), served["Liturgical Day"])
        self.assertEqual(
            ["Wisdom 1.1-7", "Jeremiah 16.16-21",
             "St. Paul's First Epistle to the Corinthians 12.28-13.10", "Luke 9.1-6",
             "Leviticus 12.6-8", "Proverbs 8.22-34", "Ezekiel 44.1-2", "Malachi 3.1-4",
             "St. Paul's Epistle to the Galatians 3.24-29", "Luke 2.22-40"],
            served["ReadingsList"])
        # The rest of that February as printed (p636.006-014), from the table.
        self.assertEqual(_name("twelve_prophets_hosea_amos"),
                         _day(2038, 2, 9)["Liturgical Day"])


if __name__ == "__main__":
    unittest.main()
