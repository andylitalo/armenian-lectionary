"""DEV-ONLY: what the tiers that never win in range actually serve, and whether it holds up.

``_tier_second_volume_row``, ``_tier_generative_saint`` and ``_tier_fallback`` win on no
date in ``MIN_YEAR``-``MAX_YEAR``, so every reading test in the suite -- all of which compare the SERVED answer
to ground truth -- says nothing about either body. Neither is dead code: the range is
env-overridable and ``_compute_lectionary`` has no range guard.

This walks past ``MAX_YEAR``, finds the days each of those tiers is the one that answers,
and classifies what it serves against the validated table:

  twin        another IN-RANGE date carries the same zone-saint coordinate (identity x
              civil date) and is served from the validated table with the same name and
              readings. Compared on the SERVED output, so the ``_drop_owned_companions``
              overlay is included.
  attested    no twin, but the saint identity the tier placed has a dominant reading set
              across its own validated-table days, and the tier serves that set.
  no-claim    no readings at all -- ``_tier_fallback``'s whole contract.
  printed     ``_tier_second_volume_row`` only. That tier serves the Second Volume's row
              INSTEAD of the table, in year types the table was never compared on, so the
              table cannot attest it; its oracle is the laydown
              (``docs/sources/second_volume_laydown.tsv``, laid onto year types by
              ``dev/build_cycles_from_laydown.py``). The day's first commemoration is the
              first canon of the row that file has for the year type and date.
  inferred-rule  the same, for a row the print does not have: it rests on an inferred
              rule registered in ``docs/sources/inferred-rules.md``, and the day is served
              with ``Confidence: inferred-rule``. Also a winter Wednesday or Friday the
              laydown has no row for, served the First Volume's pair of the week the
              section borrows from after Vardavar (IR-34), held to the printed pair.
  unverified  none of the above: the tier serving a reading nothing attests.

Run this after a change to the tier ladder or its data, ``--to`` well past ``PROBE_TO``
(the served range has no upper limit by default); it must report
``Unverified win days: 0`` (which is also this script's exit status).

    python dev/audit_shadowed_tiers.py [--to YEAR]

Needs no ``dev/reference_data/`` cache: it compares the engine to itself.
"""

import collections
import contextlib
import datetime
import os
import sys
from dataclasses import dataclass
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine                                       # noqa: E402
from armenian_lectionary.engine import (                                     # noqa: E402
    REFERENCE_MAX_YEAR as MAX_YEAR, REFERENCE_MIN_YEAR as MIN_YEAR, coords_for,
)

# How far past MAX_YEAR the assertions reach: to 2532, the last year the tests and the
# CHANGELOG count over. The three 2152 days this used to stop short of (2152-02-01,
# -02-03, -02-12, where the PN zone runs out of saint coordinates) are served since 2.2.0
# by the Second Volume's printed rows (`second-volume-cycle`), so neither shadowed tier
# wins on any day to 2532.
PROBE_TO = 2532

VALIDATED = "validated-table"
ATTESTED = {"twin", "attested"}
# Verdicts of the Second Volume row tier, whose oracle is the laydown, not the table.
SOURCED = {"printed", "inferred-rule"}
SECOND_VOLUME_ROW = "_tier_second_volume_row"


@dataclass(frozen=True)
class WinDay:
    """One date a tier is the ladder's winner on, with what it served and the verdict."""
    date: datetime.date
    tier: str
    coordinate: Optional[str]      # e.g. "cyricus_and_his:07-30"
    name: str
    readings: tuple
    verdict: str
    detail: str


@dataclass(frozen=True)
class _Claim:
    """What a tier served on a date, before it is classified.

    Gathering these first is what lets ``validated_index`` be built for the handful of
    coordinates and identities the claims actually ask about, instead of for the whole
    supported range.
    """
    date: datetime.date
    tier: str
    keyspace: Optional[str]        # e.g. "TrSaintMD"
    coordinate: Optional[str]      # e.g. "cyricus_and_his:07-30"
    identity: Optional[str]        # e.g. "cyricus_and_his"
    name: str
    readings: tuple


@dataclass
class Report:
    min_year: int
    max_year: int
    probe_to: int
    wins: dict              # tier name -> win count in range
    win_days: dict          # tier name -> [WinDay], for tiers that win nothing in range


@contextlib.contextmanager
def widened_range(probe_to):
    """Let ``compute_armenian_lectionary`` answer past ``MAX_YEAR``.

    The guard is a plain comparison against the module global, which is exactly what
    ``LECTIONARY_MAX_YEAR`` sets. Restored on exit.
    """
    saved = engine.REFERENCE_MAX_YEAR
    engine.REFERENCE_MAX_YEAR = max(saved, probe_to)
    try:
        yield
    finally:
        engine.REFERENCE_MAX_YEAR = saved


def _days(first_year, last_year):
    d = datetime.date(first_year, 1, 1)
    end = datetime.date(last_year, 12, 31)
    while d <= end:
        yield d
        d += datetime.timedelta(days=1)


def _winner(d):
    """The name of the tier the ladder serves ``d`` from."""
    for tier in engine._TIERS:
        if tier(d) is not None:
            return tier.__name__
    raise RuntimeError(f"no tier resolved {d.isoformat()}")   # _tier_fallback prevents this


def _saint_coordinate(d, cs=None):
    """``d``'s ``*SaintMD`` coordinate as ``(keyspace, value)``, or ``(None, None)``.

    Identity x civil date: the finest zone-saint coordinate the engine keys on, and the
    one a cross-year twin must share to be evidence about this DAY rather than this saint.
    ``cs`` lets a caller that already has ``coords_for(d)`` avoid recomputing it.
    """
    for keyspace, value in sorted((cs if cs is not None else coords_for(d)).items()):
        if keyspace.endswith("SaintMD"):
            return keyspace, value
    return None, None


def validated_index(min_year, max_year, coordinates, identities):
    """What the validated table serves in range, for the keys the claims ask about.

    ``twins``  ``*SaintMD`` coordinate -> [(date, name, readings)]
    ``attest`` saint identity -> Counter of reading sets

    Restricted to those keys on purpose. ``coords_for`` is ~4x cheaper than a full
    ``compute_armenian_lectionary``, so filtering on the coordinate first and serving only
    the candidate days is the difference between a 2.4s pass and a 0.4s one -- and the
    entries it skips are ones no claim can reach. The cost is worth naming because this
    runs in CI, where the ground-truth tests that would otherwise notice a served-reading
    regression are exactly the ones that skip.
    """
    twins = collections.defaultdict(list)
    attest = collections.defaultdict(collections.Counter)
    for d in _days(min_year, max_year):
        cs = coords_for(d)
        keyspace, coordinate = _saint_coordinate(d, cs)
        wanted = {v for k, v in cs.items() if k.endswith("Saint")} & identities
        if coordinate not in coordinates and not wanted:
            continue
        served = engine.compute_armenian_lectionary(d)
        if served["Source"] != VALIDATED:
            continue
        readings = tuple(served["ReadingsList"])
        if coordinate in coordinates:
            twins[coordinate].append((d, served["Liturgical Day"], readings))
        for identity in wanted:
            attest[identity][readings] += 1
    return twins, attest


def _claim(d, tier_name, probe_to):
    """What ``tier_name`` serves on ``d``, with the two keys its verdict will turn on."""
    keyspace, coordinate = _saint_coordinate(d)
    # The identity comes from the tier, not from coords_for: the tier is what placed the
    # saint, and the zone coordinate can be absent on exactly the days worth checking.
    placed = engine._generative_saint(d)
    with widened_range(probe_to):
        served = engine.compute_armenian_lectionary(d)
    return _Claim(d, tier_name, keyspace, coordinate, placed[1] if placed else None,
                  served["Liturgical Day"], tuple(served["ReadingsList"]))


_LAYDOWN = None


def _laydown_record(d):
    """The record the laydown TSV gives ``d``'s year type for the date, laid out afresh by
    the build (not read from the shipped artifact), or None."""
    global _LAYDOWN
    if _LAYDOWN is None:
        from dev import build_cycles_from_laydown as build
        _LAYDOWN = build.build(build.load_laydown())
    easter, leap = engine._year_type(d.year)
    rec = _LAYDOWN.get(easter, {}).get(f"{d.month:02d}-{d.day:02d}")
    if isinstance(rec, dict):
        rec = rec.get("leap" if leap else "common")
    return rec or None


# Inferred rule IR-34: the First Volume's pair for each borrowed winter weekday, by Easter
# offset, as the print cites it (p517.077-083, p518.023-028, p519.017-023, p519.035-040).
_BORROWED_WEEKDAYS = {
    -81: ("1 Corinthians 2.12-3.10", "Matthew 18.15-22"),
    -79: ("1 Corinthians 5.9-6.10", "Matthew 18.23-35"),
    -74: ("1 Corinthians 7.25-35", "Matthew 19.13-26"),
    -72: ("1 Corinthians 11.1-16", "Mark 1.35-45"),
}


def _classify_second_volume_row(claim, win):
    """Judge a day the Second Volume row tier served against the laydown."""
    rec = _laydown_record(claim.date)
    if rec is None:
        offset = (claim.date - engine.calculate_gregorian_easter(claim.date.year)).days
        if claim.date.month <= 2 and claim.readings == _BORROWED_WEEKDAYS.get(offset):
            return win("inferred-rule", f"no laydown row; the borrowed week's pair for "
                                        f"Easter{offset}, resting on IR-34")
        return win("unverified", "the laydown has no row for this year type and date")
    served = engine._observance_ids(claim.name)
    if rec[2][0] not in served:
        return win("unverified", f"the laydown row names {rec[2]}, not what is served")
    rule = rec[3] if len(rec) > 3 else None
    if rule:
        return win("inferred-rule", f"laydown row {'+'.join(rec[2])}, resting on {rule}")
    return win("printed", f"laydown row {'+'.join(rec[2])}")


def _classify(claim, twins, attest):
    """Judge a claim against the validated table. Routes are in the module docstring."""
    def win(verdict, detail):
        return WinDay(claim.date, claim.tier, claim.coordinate, claim.name,
                      claim.readings, verdict, detail)

    if claim.tier == SECOND_VOLUME_ROW:
        return _classify_second_volume_row(claim, win)

    if not claim.readings:
        # _tier_fallback: an explicit "not yet modeled", with no readings to be wrong about.
        return win("no-claim", "serves no readings and says so")

    candidates = twins.get(claim.coordinate, ())
    for twin_date, twin_name, twin_readings in candidates:
        if (twin_name, twin_readings) == (claim.name, claim.readings):
            return win("twin", f"byte-identical to {twin_date.isoformat()} "
                               f"({VALIDATED}, same {claim.keyspace})")
    if candidates:
        # A coordinate whose twins disagreed with EACH OTHER would already have failed the
        # table's cross-year consistency rule, so reporting the first says all there is.
        twin_date, twin_name, twin_readings = candidates[0]
        return win("unverified",
                   f"twin {twin_date.isoformat()} at the same {claim.keyspace} serves "
                   f"{twin_name!r} / {len(twin_readings)} readings, not this")

    counts = attest.get(claim.identity)
    if counts:
        (modal, modal_n), = counts.most_common(1)
        if modal == claim.readings:
            return win("attested", f"{claim.identity}'s dominant reading set across "
                                   f"{modal_n} {VALIDATED} days in range")
        return win("unverified",
                   f"{claim.identity} is attested {modal_n}x in range with a different set")
    return win("unverified",
               f"no twin at {claim.keyspace or 'any saint coordinate'} and no validated "
               f"attestation for {claim.identity!r}")


def collect(min_year=MIN_YEAR, max_year=MAX_YEAR, probe_to=PROBE_TO):
    """Wins per tier in range, plus every verified win day past it for tiers with none."""
    wins = collections.Counter(_winner(d) for d in _days(min_year, max_year))
    wins = {tier.__name__: wins[tier.__name__] for tier in engine._TIERS}

    claims = []
    for d in _days(max_year + 1, probe_to):
        name = _winner(d)
        if wins[name]:
            continue        # it wins in range too; the rest of the suite reaches it there
        claims.append(_claim(d, name, probe_to))

    # Gathered before the index is built, so the index covers these keys and nothing else.
    twins, attest = validated_index(
        min_year, max_year,
        {claim.coordinate for claim in claims if claim.coordinate},
        {claim.identity for claim in claims if claim.identity})

    win_days = {name: [] for name in wins}
    for claim in claims:
        win_days[claim.tier].append(_classify(claim, twins, attest))

    return Report(min_year, max_year, probe_to, wins, win_days)


def _applies_counts(min_year, max_year):
    """How many days each tier CLAIMS, whether or not it is reached. Report-only: it costs
    a full 13-tiers-per-day pass, and nothing is asserted about it."""
    counts = collections.Counter()
    for d in _days(min_year, max_year):
        for tier in engine._TIERS:
            if tier(d) is not None:
                counts[tier.__name__] += 1
    return counts


def main():
    args = sys.argv[1:]
    probe_to = int(args[args.index("--to") + 1]) if "--to" in args else PROBE_TO
    report = collect(probe_to=probe_to)
    applies = _applies_counts(report.min_year, report.max_year)

    print(f"Tier ladder over {report.min_year}-{report.max_year}\n")
    print(f"  {'tier':<42} {'applies':>8} {'wins':>8}")
    for tier in engine._TIERS:
        name = tier.__name__
        print(f"  {name:<42} {applies[name]:>8} {report.wins[name]:>8}")

    for name, days in report.win_days.items():
        if report.wins[name]:
            continue
        print(f"\n{name}: wins on no date in range; "
              f"{len(days)} day(s) in {report.max_year + 1}-{report.probe_to}")
        for day in days:
            if day.verdict == "no-claim":       # the fallback: one line, it claims nothing
                print(f"    {day.date.isoformat()} [no-claim]")
                continue
            print(f"    {day.date.isoformat()} {day.date:%a}  [{day.verdict}] "
                  f"{day.coordinate or '-'}\n"
                  f"        {day.name}\n        {day.detail}")

    unverified = [day for days in report.win_days.values() for day in days
                  if day.verdict not in ATTESTED | SOURCED and day.verdict != "no-claim"]
    print(f"\nUnverified win days: {len(unverified)}")
    for day in unverified:
        print(f"  {day.date.isoformat()} {day.tier}: {day.detail}")
    return 1 if unverified else 0


if __name__ == "__main__":
    sys.exit(main())
