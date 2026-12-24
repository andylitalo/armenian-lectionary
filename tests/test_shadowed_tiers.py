"""The tiers that never win in range: that their bodies run, and what they serve.

``_tier_second_volume_row``, ``_tier_generative_saint`` and ``_tier_fallback`` win on no
date in ``MIN_YEAR``-``MAX_YEAR``, so every reading test here -- all of which compare the SERVED answer to
ground truth -- says nothing about either body. ``tests/test_tier_ladder.py`` asserts their
PLACE on the ladder, not that either produces anything. Neither is dead code: the range is
env-overridable and ``_compute_lectionary`` has no range guard, so both run for real
consumers.

Pinned here: every tier is reachable and is what ``_compute_lectionary`` serves; every
reading ``_tier_generative_saint`` serves is attested by the validated table; and
``_tier_fallback`` serves none. NOT pinned: the shadowing itself, which is a fact about the
current data -- one more validated coordinate would change it, and an improvement should
not read as a regression. ``dev/audit_shadowed_tiers.py`` reports that.

Needs no ``dev/reference_data/`` cache, so it runs in CI -- which is the point, since the
ground-truth tests that would notice a served-reading regression are the ones CI skips.
"""

import datetime
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev.audit_shadowed_tiers import ATTESTED, PROBE_TO, SOURCED, collect    # noqa: E402
from armenian_lectionary import engine                                       # noqa: E402

_REPORT = None


def _scan():
    """One scan for the module: it walks 2001-PROBE_TO and costs about 20 seconds."""
    global _REPORT
    if _REPORT is None:
        _REPORT = collect()
    return _REPORT


def _saint_days_without_a_printed_row(first_year, last_year):
    """Dates the generative saint tier would claim that no higher tier serves."""
    out = []
    d = datetime.date(first_year, 1, 1)
    while d.year <= last_year:
        if engine._tier_generative_saint(d) is not None and \
                engine._compute_lectionary(d)["Source"] == "generative-saint":
            out.append(d)
        d += datetime.timedelta(days=1)
    return out


class TierScan(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.report = _scan()

    def _win_dates(self, name):
        """Dates the tier is the ladder's answer on, or None if it wins in range (where
        the rest of the suite already reaches it)."""
        if self.report.wins[name]:
            return None
        return [day.date for day in self.report.win_days[name]]


class TestEveryTierBodyIsReachable(TierScan):

    def test_every_tier_wins_on_some_date(self):
        """Winning nowhere in range is fine and true of two of them. Winning nowhere at
        ALL means the body never runs, anywhere, for anyone -- and the ladder test passes
        on it regardless."""
        for tier in engine._TIERS:
            with self.subTest(tier=tier.__name__):
                dates = self._win_dates(tier.__name__)
                if tier is engine._tier_generative_saint and dates == []:
                    self._assert_shadowed_only_by_the_second_volume()
                    continue
                if tier is engine._tier_fallback and dates == []:
                    # Every day of the scan now has a tier above the terminator (the
                    # summer weeks and February 13 were the last it won). Its body is
                    # still the ladder's unconditional end, so run it directly.
                    self.assertEqual(
                        [], engine._tier_fallback(datetime.date(2001, 7, 25)).readings)
                    continue
                self.assertTrue(dates is None or dates,
                                f"{tier.__name__} wins on no date in "
                                f"{self.report.min_year}-{PROBE_TO}")

    def _assert_shadowed_only_by_the_second_volume(self):
        """``_tier_generative_saint`` now wins on no date at all with the shipped data:
        second_volume_cycles.json carries every row the Second Volume prints for the
        movable saint pools (docs/sources/second_volume_laydown.tsv), and the cycle tier
        sits above this one. Its body still runs wherever that artifact is absent (a thin
        checkout), which is what is asserted: withhold the artifact and it serves the
        day the laydown names -- 2066-01-30, section Յ p601.063, Gregory the
        Theologian -- with the same readings."""
        d = datetime.date(2066, 1, 30)
        with_cycle = engine._compute_lectionary(d)
        self.assertEqual("second-volume-cycle", with_cycle["Source"])
        with mock.patch.object(engine, "_CYCLE_SAINTS", {}):
            result = engine._tier_generative_saint(d)
            self.assertIsInstance(result, engine._TierResult)
            without = engine._compute_lectionary(d)
        self.assertEqual(result.source, without["Source"])
        self.assertEqual(with_cycle["ReadingsList"], without["ReadingsList"])

    def test_a_tier_that_never_wins_in_range_still_serves_what_it_returns(self):
        """End to end on a date it wins: the body returns a ``_TierResult`` and
        ``_compute_lectionary`` hands that tier's ``Source`` to the consumer."""
        for tier in engine._TIERS:
            dates = self._win_dates(tier.__name__)
            if not dates:
                continue
            d = dates[0]
            with self.subTest(tier=tier.__name__, date=d.isoformat()):
                result = tier(d)
                self.assertIsInstance(result, engine._TierResult)
                self.assertEqual(engine._compute_lectionary(d)["Source"], result.source)


class TestWhatTheGenerativeSaintTierServesIsAttested(TierScan):
    """Its readings must be ones the validated table attests, on every day it serves.

    Its territory is the complement of two deliberate conservatism rules --
    ``build_table``'s ``_consistent(items, 2)`` drops a coordinate seen in only one year,
    and ``_CYCLE_SAINTS`` carries only the days each year-type's Second Volume page prints
    -- and since 2.2.0 the Second Volume's printed rows cover all of it, so with the
    shipped data it wins on no day to 3200. The test still holds it to the table should
    one appear.
    """

    def test_every_win_day_is_twinned_or_attested(self):
        days = self.report.win_days["_tier_generative_saint"]
        # An empty list is what a tier quietly ceasing to fire looks like, so it is only
        # accepted for the stated reason: the Second Volume laydown now covers every day
        # this tier used to win (see the reachability test, which asserts that reason).
        if not days:
            self.assertEqual(
                [], [d for d in _saint_days_without_a_printed_row(self.report.min_year, PROBE_TO)],
                "the generative saint tier wins nowhere, yet some saint-zone weekday is "
                "served by neither the table nor the Second Volume cycle")
        for day in days:
            with self.subTest(date=day.date.isoformat(), coordinate=day.coordinate):
                self.assertIn(day.verdict, ATTESTED,
                              f"{day.date.isoformat()} ({day.coordinate}) serves "
                              f"{day.name!r} with readings the validated table does not "
                              f"attest: {day.detail}")


class TestWhatTheSecondVolumeRowTierServesIsInTheLaydown(TierScan):
    """It wins on no date in range by design: it is consulted only for year types with no
    year in the reference cache. It serves the print in place of the table, so the table
    cannot attest it; every day it wins is held to the laydown instead
    (docs/sources/second_volume_laydown.tsv), laid onto year types afresh."""

    def test_every_win_day_is_a_laydown_row(self):
        days = self.report.win_days["_tier_second_volume_row"]
        self.assertTrue(days, "the Second Volume row tier wins nowhere in the scan")
        for day in days:
            with self.subTest(date=day.date.isoformat()):
                self.assertIn(day.verdict, SOURCED, day.detail)

    def test_an_inferred_rule_day_is_among_them_and_says_so(self):
        days = [day for day in self.report.win_days["_tier_second_volume_row"]
                if day.verdict == "inferred-rule"]
        self.assertTrue(days)
        for day in days:
            served = engine._compute_lectionary(day.date)
            self.assertEqual("inferred-rule", served["Confidence"], day.date)


class TestTheFallbackNeverInventsReadings(TierScan):
    """Its whole contract: name the season, serve nothing, flag the day as not modeled.

    It cannot be wrong about readings because it claims none -- but only while that stays
    true. A future edit giving it a best guess would make the ladder's terminator an
    unvalidated reading source with no tier below it to be filtered down to."""

    def test_every_fallback_win_serves_no_readings(self):
        days = self.report.win_days["_tier_fallback"]
        if not days:
            # It wins nowhere in the scan (see the reachability test). The contract is
            # then asserted on the body itself, over a spread of dates.
            for year in (2001, 2040, 2100):
                for month in (1, 4, 7, 10):
                    r = engine._tier_fallback(datetime.date(year, month, 15))
                    self.assertEqual([], r.readings)
                    self.assertEqual("algorithmic-estimate", r.source)
            return
        for day in days:
            with self.subTest(date=day.date.isoformat()):
                self.assertEqual(day.verdict, "no-claim")
                self.assertEqual(day.readings, ())


if __name__ == "__main__":
    unittest.main()
