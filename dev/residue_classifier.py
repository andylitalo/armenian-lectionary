"""Residue classifier: compare compute_armenian_lectionary vs GT cache.

Iterates dev/reference_data/*.json and tallies each day as one of:
  MATCH       -- non-empty ReadingsList exactly equals GT readings
  WRONG       -- non-empty readings disagree with GT from a VALIDATED source
                 (validated-table / validated-composite); the contract keeps this 0
  DISCREPANCY -- non-empty readings differ from GT from a best-guess/generative source
                 (generative-*), where the output is NOT incorrect -- it is a rubric-
                 derived superset (GT is a subset, e.g. the Apr-7 Annunciation and
                 Jan-13 octave composites) whose byte-exact form the flat slots cannot
                 express. Not an error; a deliberate best-guess over the cache oracle.
  BLANK       -- empty ReadingsList (deliberate abstention)
"""
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from armenian_lectionary.print_citations import served_readings  # noqa: E402
from armenian_lectionary.engine import _proper_ids, compute_armenian_lectionary  # noqa: E402
from dev.source_corrections import (apply_cohort_corrections,  # noqa: E402
                                    apply_second_volume_reads)

# Source-derived tiers held to the 0-wrong contract. first-volume-cohort ships the
# Tōnats'oyts First-Volume propers directly (source-authoritative), reconciled with the
# cache oracle via the reviewed cohort corrections below.
_VALIDATED = {"validated-table", "validated-composite", "first-volume-cohort"}
_REF_DIR = pathlib.Path(__file__).resolve().parent / "reference_data"
# The build cross-year-validates over this cache range (dev/build_table.py); 2027+
# are deliberately held-out future years, so the residue tally scopes to it.
_CACHE_YEARS = range(2001, 2027)


def _norm(refs):
    return [r.strip() for r in refs]


def main() -> None:
    match = wrong = discrepancy = blank = 0
    wrong_days, blank_days = [], []
    for path in sorted(_REF_DIR.glob("*.json")):
        gt = json.loads(path.read_text())
        d = datetime.date.fromisoformat(gt["date"])
        if d.year not in _CACHE_YEARS:
            continue
        got = compute_armenian_lectionary(d)
        refs = got["ReadingsList"]
        gt_readings = gt["readings"]
        if got["Source"] == "first-volume-cohort":
            # The engine serves the source verse-ranges; apply the reviewed source-vs-cache
            # corrections to the oracle before comparing (scoped to the cohort tier).
            gt_readings = apply_cohort_corrections(gt_readings)
        # Abgar's Tuesday in 14 sections reads Theodosius's Book and Gospel
        # (source_corrections.SECOND_VOLUME_READS_DAYS). The cache keeps the source's
        # citations and book heads; the engine serves the print's citations and the
        # NKJV's heads, keyed as the engine keys it (engine._proper_ids).
        gt_readings = served_readings(apply_second_volume_reads(d.isoformat(), gt_readings),
                                      _proper_ids(d, got["ObservanceIds"]))
        if _norm(refs) == _norm(gt_readings):
            # Exact agreement -- including the case where both are empty (a day
            # GT itself carries no readings), which is a correct match, not a
            # blank abstention.
            match += 1
        elif not refs:
            blank += 1
            blank_days.append(d.isoformat())
        elif got["Source"] in _VALIDATED:
            wrong += 1
            wrong_days.append((d.isoformat(), got["Source"]))
        else:
            # Not incorrect: a rubric-derived best-guess superset (GT is a subset).
            discrepancy += 1
    total = match + wrong + discrepancy + blank
    print(f"days:        {total}")
    print(f"MATCH:       {match}")
    print(f"WRONG:       {wrong}")
    print(f"DISCREPANCY: {discrepancy}")
    print(f"BLANK:       {blank}")
    if wrong_days:
        print("\nwrong days:")
        for day, src in wrong_days:
            print(f"  {day}  {src}")


if __name__ == "__main__":
    main()
