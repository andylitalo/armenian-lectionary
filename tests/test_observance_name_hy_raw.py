"""Accuracy lock over the raw ARMENIAN feast name.

``tests/test_observance_name_raw.py`` does this for English and holds it at 9,496 of 9,496
days. Armenian had no equivalent, and the gap was not academic: consolidating display text
onto the id-keyed observance catalog (#17/#18) changed ``language="hy"`` on 145 days and
regressed it on ~118 of them, and every test in the suite stayed green. The old flat map
keyed *whole composite English strings* to Armenian; the catalog keys single components,
so wherever the source's Armenian segments differently from its English the component-wise
rejoin silently dropped the richer Armenian form. Nothing was watching.

This test watches. Classification lives in ``dev/hy_discrepancy`` so the test and the
report can never drift, mirroring how the English test delegates to
``dev/observance_discrepancy_report``.

Why these are ratchets and not zeroes
-------------------------------------
The English test can assert CONTRADICTIONS == 0 because every deliberate departure from
the source is registered in ``dev/source_corrections`` and folded on both sides before
comparing. Armenian now has such a registry too -- ``ground_truth_hy_fixes``, projected
from the ``approved_hy`` column -- and ``hy_discrepancy.source_feast`` folds it, so a
reviewed Armenian correction no longer reads as a defect. That is what took the count from
12 to 11 and the exact floor from 407 to 409; it was not expressible while ``approved_hy``
was an override filled on 3 rows of 397 rather than a decision stated on every one.

Armenian also has the second half of that now. The Tonats'oyts packs several First Volume
canons onto one line when the taregir leaves few days for them, and its preface (Sixth)
says it prints "only the name of the first saints ... for the sake of brevity". Splitting
those lines into one component per canon gave the Armenian both halves of what English gets
from ``canonical_commem``: the glued source spelling folds through ``approved_hy``, and a
canon the engine serves from the same declared pool reports as EXPANSION rather than as a
contradiction. 6 -> 3.

The 3 that remain are all source-side, and all accepted:

  * 1 word-form variant (2003-02-13, ``Առաջաւորի``/``Առաջաւորաց``) where the engine serves
    the source's dominant spelling, but which the DOMINANT_FORM classifier is deliberately
    too crude to group -- it compares spacing and case, not morphology. The minority
    spelling is not in the TSV to correct: a row holds ONE ``source_hy``, sampled from one
    day, and this is what the source printed on another. The engine serves the source's
    own dominant spelling, so it is the source disagreeing with itself, not a defect -- see
    docs/observance-name-corrections.md section 8;
  * 1 compound occurrence (2011-02-13) where BOTH of those same two variants land on the
    same day (``Ծննդեան``/``Ս. Ծննդեան`` in the Nativity-Sunday count, and the Catechumens
    eve). DOMINANT_FORM requires
    every mismatched component's normalized shape to also appear among that day's
    omissions with a matching dominant spelling; a morphological variant (``-աց``/``-ի``)
    is not the same normalized shape as its dominant form under this classifier's
    spacing/case-only ``normalized()``, so the day falls through to CONTRADICTION even
    though each half is individually the same accepted disagreement as above;
  * 1 segmentation difference (2005-01-01), where the source's Armenian glues ``Կաղանդ.
    տարեմուտ`` (New Year's Day) onto the saints that follow while the English carries it
    with the day count. Jan 1 now serves that as its own observance
    (``blessing_of_the_pomegranates``, docs section 9), which fixed the other two Jan 1 days
    outright; this one stays because the source glues the New Year to the SAINTS here rather
    than printing it as its own component, and a row holds one source_hy, not two.

A fourth, 2005-12-09, was the Conception printed with a capital «Սրբուհւոյ» beside the bare
fast marker. Since #100 a reviewed row also folds the case- and spacing-only variants of its
``source_hy`` (``hy_discrepancy.source_feast``), so that day now reads as the bare ``Պահք``
decline it is (HY_DECLINED_DAYS below).

(The deliberate ``Ա``-for-``Բ`` Sunday-after-Pentecost ordinal correction used to be a
twelfth. It is now folded, along with ``Սկիզբն պահոց`` -> ``Սկիզբն շաբաթական պահոց``.)

So the contract is "no NEW divergence", enforced by floors that may only move toward zero.
Lower them whenever a fix lands; never raise one to make a change pass. A deliberate
Armenian correction is not an exception to that -- register it in ``approved_hy``, where
the fold picks it up and the ceiling goes DOWN.

DOMINANT_FORM and INTERNAL_DELIMITER have ceilings too, for a different reason. Those days
are correct as served -- the source spells one name several ways and we serve the one it
uses most; or its Armenian glues a trailing note onto a name whose English has no such
piece, and the catalog keeps the text while changing the delimiter. Neither is a defect,
but a RISING count means the source grew a spelling or a glued note that nobody has looked
at, which is worth knowing.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev.hy_discrepancy import collect, counts                          # noqa: E402
from dev.observance_ids import _catalog                                 # noqa: E402
from tests._reference_cache import requires_reference_cache_hy          # noqa: E402

# Days where the engine emits an Armenian component the source does not have.
# Monotonic DOWN. The target is 0, as on the English side.
HY_CONTRADICTION_CEILING = int(os.environ.get("HY_CONTRADICTION_CEILING", "3"))

# Days where the engine drops an Armenian component the source states. Monotonic DOWN.
# 2: the Holy Saturdays' trailing «Նաւակատիք» and «Պահք» (2001-04-14, 2007-04-07; docs section 4b,
# "Known gap"). 4 -> 2 when it was set to the real count.
HY_OMISSION_CEILING = int(os.environ.get("HY_OMISSION_CEILING", "2"))

# Days carrying the right components in a different order. Monotonic DOWN.
# 1 -> 2 (2026-12-23): 2008-01-13 serves the Barekendan of the Catechumens ahead of the
# Nativity octave day, as the Second Volume prints it (p562.006-008); sacredtradition.am
# prints it last. The other is 2010-02-14.
HY_ORDER_CEILING = int(os.environ.get("HY_ORDER_CEILING", "2"))

# Days where the source states a component the engine deliberately does not serve. Four
# families, all declared:
#   * 2 -- the cached Jan 1 days before 2015 on which sacredtradition.am prints "Կաղանդ.
#     տարեմուտ", a civil New Year note the 1915 Tonatsoyts does not carry (docs section 9);
#   * 22 -- the bare "Պահք" marker, dropped on every day that has another name
#     (docs section 6e). 19 -> 22 in 3.0.0: the marker on 2001-05-30 and 2001-06-01
#     (Easter+45, +47) is folded to the weekly fast, which the engine now serves there;
#     inferred rule IR-25 lifts the weekly fast on 2001-02-14, 2001-09-19, 2001-09-21,
#     2006-09-08 and 2020-02-14, so the marker there is declined (2005-12-09 was already);
#   * 2 -- "ԽԱ օր Մեծի պահոց" on the cached Lazarus Saturdays (2001-04-07, 2002-03-23),
#     a Lenten day number the 1915 Tonatsoyts does not give the day (docs section 5,
#     issue #82);
#   * 11 -- the Genocide martyrs on the cached April 24s before 2015 (2001-2011; the cache
#     holds no April 24 of 2012-2014), which sacredtradition.am prints every year and the
#     engine serves only from their canonization in 2015 (the maintainer's decision,
#     2026-12-27; docs section 9). 26 -> 37 in 3.0.0. Pinned to the days themselves too,
#     HY_DECLINED_BEFORE_FIRST_YEAR_DAYS below.
# An EQUALITY: a decline is excluded from the omission count by construction, so nothing
# else would notice it spreading to days it was never meant to cover.
HY_DECLINED_DAYS = int(os.environ.get("HY_DECLINED_DAYS", "37"))

# The date-scoped declines (dev/observance_ids.is_declined_on): the cached April 24s before
# 2015 on which the source names the Genocide martyrs. The Armenian counterpart of
# tests/test_observance_name_raw.DECLINED_BEFORE_FIRST_YEAR_DAYS, on the days this cache
# samples.
HY_DECLINED_BEFORE_FIRST_YEAR_DAYS = [f"{y}-04-24" for y in range(2001, 2012)]

# Days where the source names one canon of a packed pool and the engine serves others from
# the same pool. Correct as served -- but only conditionally, which is why this keeps
# falling: the Second Volume prints only the first saints "for the sake of brevity" and its
# preface (Sixth) says to celebrate the companions the First Volume sets down, AND to
# commemorate them by that canon, which the First Volume sets down once. So the warrant
# holds only where the taregir left the companion no day of its own.
#
# 4 -> 2 when the Mark/Pionius canon stopped being packed unconditionally (docs 7b), and
# 2 -> 1 when engine._drop_owned_companions generalized that condition to the whole
# post-Theophany pool, and 1 -> 0 when it was set to the real count. Monotonic DOWN: a rise
# means a new packing nobody has looked at.
HY_EXPANSION_CEILING = int(os.environ.get("HY_EXPANSION_CEILING", "0"))

# Days where the source spells a name several ways and we serve its dominant form. Correct,
# but monotonic DOWN anyway: a rise means a new unreviewed spelling appeared in the source.
#
# It went 4 -> 7 once, the same exception the internal-delimiter ceiling below documents,
# because nothing got worse: naming the Fast of St. James the bishop of Nisibis gave
# dev/fetch_translations.py five new representative dates to sample, three of which land on
# Dec 9 and surface the ALREADY-registered Ս./ս. capitalization variant on the Conception
# feast (docs/observance-name-corrections.md section 4) -- not a new spelling, just three
# more days the cache had never sampled before.
#
# 7 -> 2 with #100: a reviewed row now folds the case-only variants of its source_hy, so the
# Conception's Dec 9 days and the Presentation of the Holy Mother's Nov 21 days compare
# exact.
HY_DOMINANT_FORM_CEILING = int(os.environ.get("HY_DOMINANT_FORM_CEILING", "2"))

# Days identical to the source except that a catalog entry's internal break uses the
# catalog's own delimiter rather than the component separator. Monotonic DOWN, but only
# reachable by a source change: these are correct as served.
#
# It went 6 -> 7 once, the single exception the "never raise a ceiling" rule allows, because
# nothing got worse: 2002-04-07 MOVED here out of CONTRADICTION when octave_of_easter_new's
# internal break was normalized to _INTERNAL_SEP. It is back down to 5 now that Jan 1's
# "Կաղանդ. տարեմուտ" is its own observance instead of a note glued inside the position
# label's Armenian (docs section 9). 5 -> 3 with #100: Shoghagat and the Holy Church's
# Saturday no longer carry the trailing «Նաւակատիք» (docs section 11a), and their reviewed
# rows fold the source's glued «… — Նաւակատիք» whole. 3 -> 1 the same way, when the Old
# Ark's Saturday (2001-07-21) and the Nativity eve (2001-01-05) lost the note too; the one
# left is the Octave of Easter (2002-04-07).
HY_INTERNAL_DELIMITER_CEILING = int(
    os.environ.get("HY_INTERNAL_DELIMITER_CEILING", "1"))

# Days whose Armenian name matches the source byte for byte (under the registered
# orthography reversal). Monotonic UP.
#
# Note this counts BYTE equality, so the internal-delimiter days above are excluded from it
# even though their text is identical: exact + INTERNAL_DELIMITER is the "same words"
# number, and it is what moves when a real fix lands.
#
# Counted as exact + DECLINED, so a declared decision to serve less does not read as a
# regression -- see test_exact_match_floor. The floor keeps a margin of 2 under what a full
# cache reports (413 + 23 = 436 once the Old Ark and the Nativity eve lost their trailing
# «Նաւակատիք», on a 445-day cache; 411 + 23 = 434 with #100; 415 before it).
HY_EXACT_FLOOR = int(os.environ.get("HY_EXACT_FLOOR", "434"))

# Days with a source Armenian name to compare against. Guards against a shrinking cache
# silently weakening every assertion above.
HY_EXPECTED_COMPARED = int(os.environ.get("HY_EXPECTED_COMPARED_DAYS", "433"))


@requires_reference_cache_hy
class TestRawArmenianObservanceName(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = collect()
        cls.tally = counts(cls.data)

    def _sample(self, kind):
        return [(f["iso"], f["contradictions"], f["omissions"])
                for f in self.data["findings"] if f["kind"] == kind][:10]

    def test_contradictions_within_ratchet(self):
        n = self.tally["CONTRADICTION"]
        self.assertLessEqual(
            n, HY_CONTRADICTION_CEILING,
            f"{n} days emit an Armenian component the source does not have (ceiling "
            f"{HY_CONTRADICTION_CEILING}); run `python dev/hy_discrepancy.py --list`. "
            f"First few: {self._sample('CONTRADICTION')}")

    def test_omissions_within_ratchet(self):
        n = self.tally["OMISSION"]
        self.assertLessEqual(
            n, HY_OMISSION_CEILING,
            f"{n} days drop an Armenian component the source states (ceiling "
            f"{HY_OMISSION_CEILING}); run `python dev/hy_discrepancy.py --list`. "
            f"First few: {self._sample('OMISSION')}")

    def test_ordering_within_ratchet(self):
        n = self.tally["ORDER"]
        self.assertLessEqual(
            n, HY_ORDER_CEILING,
            f"{n} days serve the right Armenian components in the wrong order (ceiling "
            f"{HY_ORDER_CEILING}); run `python dev/hy_discrepancy.py --list`")

    def test_declines_are_exactly_the_declared_days(self):
        n = self.tally["DECLINED"]
        self.assertEqual(
            n, HY_DECLINED_DAYS,
            f"{n} days drop a component the engine declines to serve, expected exactly "
            f"{HY_DECLINED_DAYS}. A decline is excluded from the omission count by "
            "construction, so a change either way means "
            "observance_ids._DECLINED_SOURCE_HY now covers days it should not, or has "
            "stopped covering days it should.")

    def test_first_year_declines_are_exactly_the_declared_days(self):
        martyrs = _catalog()["remembrance_of_the_armenian_genocide"]["hy"]
        days = [f["iso"] for f in self.data["findings"]
                if f["kind"] == "DECLINED" and martyrs in f["omissions"]]
        self.assertEqual(
            days, HY_DECLINED_BEFORE_FIRST_YEAR_DAYS,
            "the days on which the engine declines the Genocide martyrs are not the cached "
            "April 24s before 2015. Either they are served before their canonization "
            "again, or the decline covers days it should not.")

    def test_expansions_within_ratchet(self):
        n = self.tally["EXPANSION"]
        self.assertLessEqual(
            n, HY_EXPANSION_CEILING,
            f"{n} days expand the Second Volume's brevity into more First Volume canons "
            f"than the source printed (ceiling {HY_EXPANSION_CEILING}); these are not "
            "defects, but a rise means a packing nobody has reviewed -- run "
            "`python dev/hy_discrepancy.py --list`")

    def test_dominant_form_within_ratchet(self):
        n = self.tally["DOMINANT_FORM"]
        self.assertLessEqual(
            n, HY_DOMINANT_FORM_CEILING,
            f"{n} days serve a dominant spelling where the source varies (ceiling "
            f"{HY_DOMINANT_FORM_CEILING}); these are not defects, but a rise means the "
            "source grew a spelling nobody has reviewed -- run "
            "`python dev/audit_hy_variants.py`")

    def test_internal_delimiter_within_ratchet(self):
        n = self.tally["INTERNAL_DELIMITER"]
        self.assertLessEqual(
            n, HY_INTERNAL_DELIMITER_CEILING,
            f"{n} days differ from the source only by the catalog's internal delimiter "
            f"(ceiling {HY_INTERNAL_DELIMITER_CEILING}); a rise means the source glued a "
            "new trailing note onto a name, which is worth a look")

    def test_exact_match_floor(self):
        """Days reproducing the source's Armenian, counting a declared decline as reproduced.

        A decline is a decision to serve less than the source prints, so it makes a day
        non-exact by construction -- which would drag this floor down every time one lands
        and turn a monotonic-up ratchet into a record of how much we have stopped serving.
        Adding DECLINED back measures what the ratchet was always for: days where the engine
        reproduces the source **except where we said we would not**.

        This is not a weakening. HY_DECLINED_DAYS pins the decline count as an EQUALITY, so
        an exact day cannot quietly become a declined one to keep this sum up; the pair is
        exactly as strong as the bare floor was. Section 6e is the proof: 412 + 2 before,
        394 + 20 after -- the same 414.
        """
        n = self.data["exact"] + self.tally["DECLINED"]
        self.assertGreaterEqual(
            n, HY_EXACT_FLOOR,
            f"only {n} days reproduce the source's Armenian (exact {self.data['exact']} + "
            f"declined {self.tally['DECLINED']}; floor {HY_EXACT_FLOOR})")

    def test_oracle_did_not_shrink(self):
        self.assertGreaterEqual(
            self.data["compared"], HY_EXPECTED_COMPARED,
            f"only {self.data['compared']} days had a source Armenian name to compare "
            f"(expected >= {HY_EXPECTED_COMPARED}); a thinner cache quietly weakens every "
            "assertion in this file")

    def test_every_day_is_accounted_for(self):
        """No day escapes classification -- the sum must close."""
        classified = self.data["exact"] + len(self.data["findings"])
        self.assertEqual(
            classified, self.data["compared"],
            "some compared days were neither exact nor recorded as a finding")

    def test_no_entry_serves_a_minority_spelling(self):
        """Where the source spells a name several ways, ship the one it uses most.

        dev/fetch_translations.py pairs each English name with the Armenian of ONE
        representative day, so a name the source spells three ways ships whichever the
        pairing happened to sample. That is a coin flip, and it landed wrong once: the
        Presentation of the Theotokos shipped 'ս.Աստուածածնի' -- lowercase, no space after
        the abbreviation dot -- on every Nov 21, because that 1-of-7 day was the sample.

        Asserting the audit rather than pinning individual strings: this covers every entry,
        including names nobody has looked at yet, and it keeps working after a re-fetch
        resamples the cache.
        """
        from dev.audit_hy_variants import minority_variants
        findings = [(sid, shipped, majority)
                    for sid, shipped, _n, majority, _m, _all in minority_variants()]
        self.assertEqual(
            findings[:5], [],
            f"{len(findings)} catalog entr(y/ies) serve a minority Armenian spelling; "
            "run `python dev/audit_hy_variants.py` for the witness counts")


if __name__ == "__main__":
    unittest.main()
