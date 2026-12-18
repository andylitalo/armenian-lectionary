"""DEV-ONLY: learn a validated, multi-keyspace lectionary table from ground truth.

Idea: every day has several candidate liturgical coordinates (civil date,
Easter-offset, days-since-solar-anchor, days-since-Theophany). For each
coordinate we keep an entry ONLY if every historical year that hit that
coordinate agrees on the readings (cross-year consistent). At runtime we
compute a date's coordinates and resolve by precedence + a date window,
returning the first reliable hit.

This script:
  1. builds the validated entries per keyspace,
  2. defines lookup(date) over them,
  3. self-validates against all historical days and prints accuracy + misses.

The resulting tables get exported to ../lectionary_data.json by export_table().
"""

import collections
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dev.analyze import load_all  # noqa: E402
# Reuse the runtime calendar math (and key-resolution) so the table is built and
# keyed exactly as the app reads it.
from armenian_lectionary.engine import (  # noqa: E402
    coords_for, WINDOWS, PRECEDENCE, _lookup, DATA_PATH, _OBSERVANCE_SEP as OBSERVANCE_SEP,
)


def rsig(day):
    """Readings-only signature (the app cares about scripture refs, not the
    exact feast label, which sometimes gets a movable suffix like Remembrance)."""
    return tuple(day["readings"])


def modal_feast(items):
    """Most common feast label among items (list of (year, day))."""
    c = collections.Counter(day["feast"].strip() for _, day in items)
    return c.most_common(1)[0][0]


def unanimous_feast(items):
    """Modal feast label with any NON-unanimous calendar-derived component removed.

    A table key is a liturgical *coordinate*, shared by many civil years. The
    commemoration is invariant across them; the calendar-position label the source packs
    into the same string ("Fourth Sunday after Nativity", "Third day of Advent") is not --
    it counts from an anchor whose distance to this coordinate changes year to year.
    Shipping ``modal_feast`` therefore asserted the *modal* year's ordinal for every year,
    which is wrong wherever the ordinal differs (34 days across 2001-2026; see
    dev/observance_discrepancy_report.py).

    So a calendar-derived component (``observance_names.is_calendar_component``: position label
    or eve note) survives only if EVERY year sharing the key states it identically. The
    table then never asserts a label it cannot reproduce -- the same discipline the
    readings side already enforces via the 0-wrong contract -- and the dropped labels are
    regenerated per civil year at runtime (``engine._position_label``), which is where the
    year is actually known.

    Commemorations are deliberately NOT subject to unanimity. The source varies a saint's
    companion list across years ("Holy Apostles Thomas, James and Simon" vs. "Holy Apostle
    Thomas"), and dropping on disagreement would leave those days with no name at all --
    strictly worse than a longer-or-shorter companion list, and not a defect the runtime
    can regenerate its way out of. Those variants are reconciled where reviewed, by
    ``source_corrections.canonical_commem``.
    """
    from dev.observance_names import is_calendar_component
    from armenian_lectionary.engine import _UNSERVED_POSITION_LABELS

    per_year = [[c.strip() for c in day["feast"].strip().split(OBSERVANCE_SEP) if c.strip()]
                for _, day in items]
    if not per_year:
        return ""

    kept = []
    for component in [c.strip() for c in modal_feast(items).split(OBSERVANCE_SEP) if c.strip()]:
        if component in _UNSERVED_POSITION_LABELS:
            continue        # the print does not support it; see engine._UNSERVED_POSITION_LABELS
        if is_calendar_component(component) and not all(component in comps
                                                        for comps in per_year):
            continue
        kept.append(component)
    return OBSERVANCE_SEP.join(kept)


def _consistent(items, min_years):
    """True if all years agree on the readings and >= min_years support it."""
    sigs = {rsig(day) for _, day in items}
    years = {yr for yr, _ in items}
    return len(sigs) == 1 and len(years) >= min_years


CIVIL_MIN_YEARS = 5  # support needed to declare a civil date an immovable feast


def build(days):
    """Two-pass build.

    Pass 1: discover immovable feasts = civil (month,day) whose READINGS are
            consistent across >= CIVIL_MIN_YEARS years. These outrank everything.
    Pass 2: build the movable/anchored keyspaces from the REMAINING days
            (days not claimed by an immovable feast), keyed by readings.
    """
    valid = {iso: day for iso, day in days.items()
             if day["readings"] or day["feast"]}

    # ---- Pass 1: civil-fixed feasts ----
    civ = collections.defaultdict(list)
    for iso, day in valid.items():
        d = datetime.date.fromisoformat(iso)
        civ[(d.month, d.day)].append((iso[:4], day))
    civil_table = {}
    fixed_dates = set()  # (month,day) that are immovable feasts
    for md, items in civ.items():
        if _consistent(items, CIVIL_MIN_YEARS):
            day0 = items[0][1]
            civil_table[md] = {
                "feast": unanimous_feast(items),
                "readings": list(day0["readings"]),
                "support_years": sorted({yr for yr, _ in items}),
            }
            fixed_dates.add(md)

    # ---- Pass 2: anchored keyspaces over unclaimed days ----
    anchored = [ks for ks in PRECEDENCE if ks != "C"]
    buckets = {ks: collections.defaultdict(list) for ks in anchored}
    for iso, day in valid.items():
        d = datetime.date.fromisoformat(iso)
        if (d.month, d.day) in fixed_dates:
            continue  # claimed by an immovable feast
        cs = coords_for(d)
        for ks in anchored:
            if ks not in cs:        # winter keyspace not applicable to this date
                continue
            key = cs[ks]
            win = WINDOWS[ks]
            if win is not None and not (win[0] <= key <= win[1]):
                continue
            buckets[ks][key].append((iso[:4], day))

    # Keys the source states consistently but not as the print has them, and which a rule
    # of the engine derives from the print instead (source_corrections.WITHHELD_TABLE_KEYS).
    from dev.source_corrections import WITHHELD_TABLE_KEYS

    tables = {"C": {f"{m:02d}-{dd:02d}": v for (m, dd), v in civil_table.items()}}
    stats = {"C": (len(civil_table), len(civ) - len(civil_table))}
    for ks in anchored:
        kept = dropped = 0
        tables[ks] = {}
        for key, items in buckets[ks].items():
            if _consistent(items, 2) and (ks, str(key)) not in WITHHELD_TABLE_KEYS:
                day0 = items[0][1]
                tables[ks][key] = {
                    "feast": unanimous_feast(items),
                    "readings": list(day0["readings"]),
                    "support_years": sorted({yr for yr, _ in items}),
                }
                kept += 1
            else:
                dropped += 1
        stats[ks] = (kept, dropped)
    return tables, stats


def validate(days, tables):
    ok = miss = nodata = 0
    misses = []
    for iso, day in sorted(days.items()):
        if not day["readings"] and not day["feast"]:
            continue
        d = datetime.date.fromisoformat(iso)
        ks, key, entry = _lookup(d, tables)
        if entry is None:
            nodata += 1
            misses.append((iso, "NO-ENTRY", day["feast"][:40], day["readings"]))
        elif tuple(entry["readings"]) == rsig(day):
            ok += 1
        else:
            miss += 1
            misses.append((iso, f"WRONG via {ks}:{key}", day["feast"][:40],
                           f"got={entry['readings']} want={day['readings']}"))
    total = ok + miss + nodata
    return ok, miss, nodata, total, misses


def _dates_by_entry(days, tables):
    """``(keyspace, key) -> one date the entry is served on``.

    An entry's stored feast may carry a calendar-derived component whose text has been
    renamed since the table was built from the cache; that component resolves by id, and
    the id route needs a date (``observance_ids.ids_for_text``). The table itself is keyed
    by liturgical coordinate, so a date is recovered the same way ``validate`` recovers
    one -- by asking ``_lookup`` which entry each cached day lands in.
    """
    out = {}
    for iso in sorted(days):
        ks, key, entry = _lookup(datetime.date.fromisoformat(iso), tables)
        if entry is not None:
            out.setdefault((ks, key), datetime.date.fromisoformat(iso))
    return out


def slim_tables(tables, dates=None):
    """The shipped shape of ``tables``: string keys and ``{feast, observance_ids,
    readings}`` only, with ``support_years`` stripped to keep the file lean.

    Its own function because tests/test_table_build.py asserts the shipped table is
    reproducible and so must slim a freshly built table exactly as the export does. It used
    to keep a copy of this loop, which silently diverged the moment ``dates`` was added
    here -- the copy went on resolving ids by text alone, which is right until a rename
    lands and then quietly wrong. One implementation cannot drift from itself.

    ``dates`` maps ``(keyspace, key) -> a date the entry is served on``; see
    :func:`_dates_by_entry`. Without it a calendar-derived component that has been renamed
    resolves by text only, which is why the export always passes it.
    """
    from dev.observance_ids import ids_for_text
    dates = dates or {}
    slim = {}
    for ks, entries in tables.items():
        slim[ks] = {}
        for key, v in entries.items():
            keystr = key if isinstance(key, str) else str(key)
            slim[ks][keystr] = {
                "feast": v["feast"],
                "observance_ids": ids_for_text(v["feast"], dates.get((ks, key))),
                "readings": v["readings"],
            }
    return slim


def export_table(tables, stats, path=None, days=None):
    """Write the validated tables to the runtime's shipped data file
    (armenian_lectionary/data/lectionary_data.json)."""
    if path is None:
        path = DATA_PATH
    slim = slim_tables(tables, _dates_by_entry(days, tables) if days else {})
    # Gate: no shipped feast label may carry a contaminant (Cyrillic/Greek homoglyph,
    # curly quote, ...). Fold known ones upstream (normalize_confusables); anything else
    # fails here so the maintainer decides fold-vs-allow rather than shipping it silently.
    from dev.source_corrections import unexpected_chars
    dirty = []
    for ks, entries in slim.items():
        for key, v in entries.items():
            bad = unexpected_chars(v["feast"])
            if bad:
                dirty.append(f"{ks}/{key} {v['feast']!r}: unexpected {bad}")
    if dirty:
        raise ValueError("shipped table feast labels contain unexpected characters:\n  "
                         + "\n  ".join(dirty[:20]))

    meta = {
        "source": "Distilled & cross-year-validated from sacredtradition.am "
                  "(Tonatsooyts), 2014-2026. Offline; no runtime network use.",
        "entries_per_keyspace": {ks: stats[ks][0] for ks in stats},
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "tables": slim}, f, ensure_ascii=False, indent=1)
    return path


if __name__ == "__main__":
    days = load_all()
    tables, stats = build(days)
    print("Validated entries kept per keyspace (kept/dropped):")
    for ks in PRECEDENCE:
        print(f"  {ks:4}: {stats[ks][0]:4} kept, {stats[ks][1]:4} dropped")
    ok, miss, nodata, total, misses = validate(days, tables)
    print(f"\nSelf-validation over {total} historical days:")
    print(f"  correct:  {ok}  ({ok/total*100:.1f}%)")
    print(f"  wrong:    {miss}")
    print(f"  no-entry: {nodata}")
    path = export_table(tables, stats, days=days)
    print(f"\nExported validated table -> {path}")
    show = sys.argv[1] if len(sys.argv) > 1 else None
    if show:
        print("\nSample misses:")
        n = 0
        for iso, kind, feast, detail in misses:
            if show != "all" and not iso.startswith(show):
                continue
            print(f"  {iso} [{kind}] {feast}")
            n += 1
            if n >= 50:
                break
