"""DEV-ONLY: verify ``engine._position_label`` against every position label in the cache.

The engine regenerates the source's calendar-position label per date rather than storing
it in the validated table (a table key is shared by civil years whose ordinals differ; see
``build_table.unanimous_feast``). This script is the evidence for that generator: for every
cached day it compares the regenerated label against the position component the source
actually printed, and reports

  * MISMATCH -- the engine emits a label the source contradicts. Must be 0: a wrong label
    is worse than none, since bahk persists it into ``Feast.name``.
  * MISSING  -- the source has a position label this GENERATOR does not produce. NOT data
    loss: the label may still be served from the validated table, which keeps a
    calendar-derived component whenever every year sharing the key states it identically
    (build_table.unanimous_feast). The whole residue is currently of that kind -- the
    "Fast day" marker on Mon/Tue/Thu/Sat/Sun -- so every source position label still
    reaches the served name. The end-to-end check is at the bottom of this report.
  * EXTRA    -- the engine emits a label where the source printed none. Also a defect.

Usage:
    python dev/verify_position_labels.py            # summary + residue by family
    python dev/verify_position_labels.py -v         # every mismatch
"""

import collections
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev.analyze import load_all                                       # noqa: E402
from dev.observance_names import is_position                           # noqa: E402
from dev.observance_ids import is_declined_en                          # noqa: E402
from armenian_lectionary.engine import (                               # noqa: E402
    _OBSERVANCE_SEP, _position_label, compute_armenian_lectionary,
)


def source_position(feast_str):
    """The position component the source printed for a day, or None."""
    for c in [x.strip() for x in (feast_str or "").split(_OBSERVANCE_SEP) if x.strip()]:
        if is_position(c):
            return c
    return None


def family_of(label):
    """Strip the ordinal word so labels group by family."""
    for sep in (" day of ", " Sunday"):
        if sep in label:
            return sep.strip() + " " + label.split(sep, 1)[1]
    return label


def collect():
    """Walk the whole cache once; return the rule's findings and the end-to-end tally.

    Split out of :func:`main` for the reason ``dev/observance_discrepancy_report.collect``
    was: the numbers this file prints are invariants (MISMATCH, EXTRA and END-TO-END LOST
    all 0), and an invariant a human reads off stdout is not enforced. They are asserted in
    ``tests/test_label_rules.py``, which imports this function so the report and the test
    can never measure different things.
    """
    days = load_all()
    mismatch, missing, extra = [], [], []
    matched = 0

    for iso in sorted(days):
        feast = (days[iso].get("feast") or "").strip()
        if not feast:
            continue          # no ground truth for this day (2027) -- nothing to check
        d = datetime.date.fromisoformat(iso)
        src = source_position(feast)
        got = _position_label(d)
        if src and got:
            if src == got:
                matched += 1
            else:
                mismatch.append((iso, src, got))
        elif src and not got:
            missing.append((iso, src))
        elif got and not src:
            extra.append((iso, got))

    # The question that actually matters downstream: does the SERVED name carry every
    # position label the source states? The generator is only one of its two sources; the
    # validated table supplies the rest. Anything counted here as "missing" above may
    # still be served, so report the end-to-end number too -- reading the generator's
    # residue as data loss is the obvious misreading of this tool.
    served_ok = served_declined = 0
    served_lost = []
    for iso in sorted(days):
        feast = (days[iso].get("feast") or "").strip()
        src = source_position(feast) if feast else None
        if not src:
            continue
        if is_declined_en(src):
            # A declared decline (dev/observance_ids): the bare fast marker, dropped
            # everywhere the day has another name (docs section 6e); "Seventh day of
            # Pentecost", which the table serves and the rule does not (6b); and "Forty
            # First day of Great Lent", served on no day (5). Counted separately: LOST
            # must stay 0 and means "a label went missing", which a declared decline is not.
            served_declined += 1
            continue
        served = compute_armenian_lectionary(
            datetime.date.fromisoformat(iso))["Liturgical Day"]
        if src in [c.strip() for c in served.split(_OBSERVANCE_SEP)]:
            served_ok += 1
        else:
            # The lost rows carry the served name too: a LOST count tells you a label went
            # missing, and the next question is always what the day was called instead.
            served_lost.append((iso, src, served))

    return {"matched": matched, "mismatch": mismatch, "missing": missing, "extra": extra,
            "served_ok": served_ok, "served_lost": served_lost,
            "served_declined": served_declined, "days": len(days)}


def main():
    data = collect()
    matched, mismatch = data["matched"], data["mismatch"]
    missing, extra = data["missing"], data["extra"]
    served_ok, served_lost = data["served_ok"], data["served_lost"]

    print(f"matched  {matched}")
    print(f"MISMATCH {len(mismatch)}   (must be 0 -- engine contradicts the source)")
    print(f"EXTRA    {len(extra)}   (must be 0 -- engine labels a day the source does not)")
    print(f"missing  {len(missing)}   (generator does not produce it; may still be served "
          f"from the table -- see below)")
    print()
    print(f"END-TO-END: {served_ok}/{served_ok + len(served_lost)} source position labels "
          f"reach the served name; {len(served_lost)} LOST (must be 0)")
    print(f"DECLINED:   {data['served_declined']} declared declines (docs sections 5, 6b, "
          f"6e)")

    if missing:
        print("\nmissing by family:")
        for fam, n in collections.Counter(
                family_of(s) for _, s in missing).most_common():
            print(f"  {n:5d}  {fam}")
    if mismatch:
        print("\nmismatches by family:")
        for fam, n in collections.Counter(
                family_of(s) for _, s, _ in mismatch).most_common():
            print(f"  {n:5d}  {fam}")
        show = mismatch if "-v" in sys.argv else mismatch[:15]
        for iso, src, got in show:
            print(f"  {iso}  src={src!r}  eng={got!r}")
    if extra:
        for iso, got in (extra if "-v" in sys.argv else extra[:15]):
            print(f"  EXTRA {iso}  eng={got!r}  src=(none)")
    for row in (served_lost if "-v" in sys.argv else served_lost[:15]):
        print("  LOST", *row)

    # LOST is in the exit status, not only in the report. It is the number this script
    # calls the one that matters downstream -- a fasting calendar is built from exactly
    # these components -- and it was the one condition a green exit code did not cover.
    return 1 if (mismatch or extra or served_lost) else 0


if __name__ == "__main__":
    sys.exit(main())
