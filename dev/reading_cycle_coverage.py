"""Measure the reading cycles of docs/sources/reading-cycles.md against the engine.

Two figures (#147):

1. **Coverage**: of the readings the engine serves (`ReadingsRefs` entries) in each
   season, how many are a step of a series.
2. **Gaps**: for each series, the verses between its first and last step that no step
   reads, and of those, the ones no day of the range reads at all (any reading, any
   service, and the Sunday office Gospels). For the series that read their books through
   (`WHOLE_BOOKS`), also the unread verses before the first step and after the last.

A series' steps are collected from the engine's output: each series is a rule naming its
books, its service and the days that carry it (`SERIES` below, the days and services of
the doc's sections 1-3). Three exclusions are typed in by hand: `EASTERTIDE_NOT_STEPS`
(seven Eastertide Gospels, the Sundays' Passion Gospels and the Ascension's own), the
Ascension's Acts 1.1-14, and 1 Timothy 3.14-16, kept out of Cyril's course. The collected step counts are printed beside the
counts the doc gives from the print (`EXPECTED`), and the script exits 1 if any differs.

A served reading is in a series if its citation (`ReadingsRefs[].printed`) is a step of
a series and the day is in that series' season (its window in `SERIES`). Verses are counted on the
1895 base the engine serves (`ReadingsRefs[].ranges`), against
`tests/data/grabar_verse_counts.json`; a reading that starts or ends inside a verse counts
the whole verse.

Run (about 90 s for the default range):

    python dev/reading_cycle_coverage.py [--first 1924] [--last 2532]
"""
import argparse
import collections
import datetime
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from armenian_lectionary.engine import (  # noqa: E402
    calculate_gregorian_easter, compute_armenian_lectionary, sunday_closest_to)

DAY = datetime.timedelta(days=1)

SEASONS = ("Nativity octave", "After the octave", "Great Lent", "Holy Week",
           "Eastertide", "After Pentecost", "After Vardavar", "After the Assumption",
           "After the Holy Cross", "Advent")
YEAR_LONG = {"After Pentecost", "After Vardavar", "After the Assumption",
             "After the Holy Cross", "Advent", "After the octave"}


def anchors(year):
    e = calculate_gregorian_easter(year)
    return {"E": e, "TR": e + 98 * DAY, "AS": sunday_closest_to(year, 8, 15),
            "EX": sunday_closest_to(year, 9, 14), "HE": sunday_closest_to(year, 11, 18)}


def season(d):
    """The interval a date falls in, by the movable and fixed feasts that bound it."""
    a = anchors(d.year)
    if d < datetime.date(d.year, 1, 6):
        return "Advent"                       # Heesnak to the Nativity, incl. its fast
    if d <= datetime.date(d.year, 1, 13):
        return "Nativity octave"
    if d < a["E"] - 49 * DAY:
        return "After the octave"             # to the Saturday before the Bun Barekendan
    if d < a["E"] - 7 * DAY:
        return "Great Lent"                   # the Bun Barekendan to Lazarus Saturday
    if d < a["E"]:
        return "Holy Week"
    if d <= a["E"] + 49 * DAY:
        return "Eastertide"                   # Easter to Pentecost
    if d < a["TR"]:
        return "After Pentecost"
    if d < a["AS"]:
        return "After Vardavar"
    if d < a["EX"]:
        return "After the Assumption"
    if d < a["HE"]:
        return "After the Holy Cross"
    return "Advent"


PAUL = ("Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
        "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "Hebrews",
        "1 Timothy", "2 Timothy", "Titus")
GOSPELS = ("Matthew", "Mark", "Luke", "John")
CATHOLIC = ("James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude")

# Fast weeks whose every weekday carries the year-long series (doc section 1.1).
DAILY_FASTS = ("second_day_of_pentecost", "third_day_of_pentecost",
               "fourth_day_of_pentecost", "fifth_day_of_pentecost",
               "sixth_day_of_pentecost", "transfiguration_fast_day",
               "assumption_fast_day", "holy_cross_fast_day", "advent_fast_day",
               "nativity_fast_day")
# Commemorations that sit on a series Sunday without displacing it.
SERIES_SUNDAY_COMMEMORATIONS = {"discovery_of_the_belt",
                                "feast_of_the_discovery_of_st_mary_box"}
# Eastertide Gospels that are not steps of the four-Gospel course (doc section 2): the
# Sundays' evening Passion Gospels, and the Ascension's own Luke and Mark.
EASTERTIDE_NOT_STEPS = {"Matthew 27.50-61", "Luke 23.32-46", "John 19.25-30",
                        "Matthew 27.36-50", "Mark 15.20-37", "Luke 24.41-53",
                        "Mark 16.9-20"}


def year_long_day(day):
    """Sunday, Wednesday, Friday, or a weekday of a daily fast week; not a proper."""
    d, obs = day["date"], day["obs"]
    a = anchors(d.year)
    if a["AS"] <= d <= a["AS"] + 8 * DAY:      # the Assumption's octave: its Marian sets
        return False
    allowed = SERIES_SUNDAY_COMMEMORATIONS if d.weekday() == 6 else set()
    if any(comm and not oid.startswith("eve_of") and oid not in allowed
           for oid, _, comm in obs):
        return False
    return d.weekday() in (2, 4, 6) or any(oid.startswith(DAILY_FASTS)
                                          for oid, _, _ in obs)


# The Presentation and the Annunciation, whose propers can fall in Lent or Eastertide.
GREAT_FEAST_DATES = {(2, 14), (4, 7)}


def great_feast(d):
    return (d.month, d.day) in GREAT_FEAST_DATES


def easter_offset(d):
    return (d - calculate_gregorian_easter(d.year)).days


def lent_week(d):
    """1-6 for Monday to Friday of Lent's six weeks, else None."""
    off = easter_offset(d)
    if -48 <= off <= -9 and d.weekday() < 5:
        return (off + 48) // 7 + 1
    return None


# (id, label, window seasons, step rule (day, ref, services) -> bool)
def _yl(books, sundays_only=False):
    def rule(day, ref, services):
        return (season(day["date"]) in YEAR_LONG and year_long_day(day)
                and "midday" in services and ref["book"] in books
                and (not sundays_only or day["date"].weekday() == 6))
    return rule


def _easter(books, service, first):
    def rule(day, ref, services):
        off = easter_offset(day["date"])
        if great_feast(day["date"]):
            return False
        if not first <= off <= 48 or service not in services or ref["book"] not in books:
            return False
        if off == 39 and ref["book"] == "Acts":   # the Ascension reads Acts 1.1-14 as its own
            return False
        return ref["printed"] not in EASTERTIDE_NOT_STEPS
    return rule


def _lent(weekdays, books=None, weeks=range(1, 7), exclude=()):
    def rule(day, ref, services):
        wk = lent_week(day["date"])
        return (not great_feast(day["date"]) and wk in weeks and day["date"].weekday() in weekdays
                and "midday" in services and (books is None or ref["book"] in books)
                and ref["printed"] not in exclude)
    return rule


YL = YEAR_LONG
SERIES = [
    ("apostle", "Apostle, Romans to Titus", YL, _yl(PAUL)),
    ("gospel", "Gospel, Matthew to John", YL, _yl(GOSPELS)),
    ("isaiah_sundays", "Sunday Isaiah", YL, _yl(("Isaiah",), sundays_only=True)),
    ("eastertide_acts", "Eastertide Acts", {"Eastertide"},
     _easter(("Acts",), "midday", 1)),
    ("eastertide_catholic", "Eastertide Catholic Epistles", {"Eastertide"},
     _easter(CATHOLIC, "midday", 1)),
    ("eastertide_luke", "Eastertide Luke (morning)", {"Eastertide"},
     _easter(("Luke",), "morning", 7)),
    ("eastertide_john", "Eastertide John (midday)", {"Eastertide"},
     _easter(("John",), "midday", 7)),
    ("eastertide_matthew", "Eastertide Matthew (evening)", {"Eastertide"},
     _easter(("Matthew",), "evening", 8)),
    ("eastertide_mark", "Eastertide Mark (evening)", {"Eastertide"},
     _easter(("Mark",), "evening", 8)),
    ("lent_exodus", "Lent Wednesdays, Exodus", {"Great Lent"}, _lent((2,), ("Exodus",))),
    ("lent_joel", "Lent Wednesdays, Joel", {"Great Lent"}, _lent((2,), ("Joel",))),
    ("lent_deuteronomy", "Lent Fridays, Deuteronomy", {"Great Lent"},
     _lent((4,), ("Deuteronomy",))),
    ("lent_job", "Lent Fridays, Job", {"Great Lent"}, _lent((4,), ("Job",))),
    ("lent_isaiah", "Lent Fridays, Isaiah 40-47", {"Great Lent"},
     _lent((4,), ("Isaiah",))),
    ("lent_1_samuel", "Lent week 2, 1 Samuel", {"Great Lent"},
     _lent((0, 1, 3), ("1 Samuel",), weeks=(2,))),
    ("lent_proverbs", "Lent week 2, Proverbs", {"Great Lent"},
     _lent((0, 1, 3), ("Proverbs",), weeks=(2,))),
    ("lent_jeremiah", "Lent week 2, Jeremiah", {"Great Lent"},
     _lent((0, 1, 3), ("Jeremiah",), weeks=(2,))),
    ("cyril_catecheses", "Cyril's catecheses", {"Great Lent"},
     _lent((0, 1, 3), weeks=(1, 3, 4, 5, 6), exclude=("1 Timothy 3.14-16",))),
]

# Step counts the doc gives from the print (sections 1.2-1.4, 2, 3).
EXPECTED = {
    "apostle": 119, "gospel": 119, "isaiah_sundays": 31, "eastertide_acts": 47,
    "eastertide_catholic": 45, "eastertide_luke": 42, "eastertide_john": 41,
    "eastertide_matthew": 41, "eastertide_mark": 41, "lent_exodus": 6, "lent_joel": 5,
    "lent_deuteronomy": 6, "lent_job": 6, "lent_isaiah": 6, "lent_1_samuel": 3,
    "lent_proverbs": 3, "lent_jeremiah": 3, "cyril_catecheses": 18,
}
# Series whose skipped verses are not measured: Cyril's course is not one book in order.
NO_GAPS = {"cyril_catecheses"}
# Series that read their books through: for these, the verses before the first step and
# after the last are listed too. The Lent courses read part of a book and stop.
WHOLE_BOOKS = {"apostle", "gospel", "eastertide_acts", "eastertide_catholic"}


def sweep(first, last):
    d, end = datetime.date(first, 1, 1), datetime.date(last, 12, 31)
    while d <= end:
        r = compute_armenian_lectionary(d)
        services = collections.defaultdict(set)
        for s in r["Services"]:
            for it in s["items"]:
                if it["type"] == "reading":
                    services[it["index"]].add(s["id"])
        yield {"date": d,
               "obs": [(o["id"], o["is_fast"], o["is_comm"]) for o in r["Observances"]],
               "refs": r["ReadingsRefs"], "services": services,
               "office": r.get("OfficeGospels", [])}
        d += DAY


def _usfm(ref):
    return ref["alignment"][0]["usfm"] if ref.get("alignment") else None


def verses(ranges, usfm, counts):
    """(usfm, chapter, verse) for every verse of a reading's ranges."""
    out = set()
    book = counts.get(usfm, {})
    for g in ranges:
        c, v = g["start_chapter"], g["start_verse"]
        while (c, v) <= (g["end_chapter"], g["end_verse"]):
            n = book.get(str(c))
            if n is None:
                break
            if v > n:
                c, v = c + 1, 1
                continue
            out.add((usfm, c, v))
            v += 1
    return out


def runs(vs, counts):
    """Join sorted (usfm, chapter, verse) into contiguous runs. A run crosses into the
    next chapter only from the last verse of its chapter."""
    out = []
    for key in sorted(vs):
        prev = out[-1][-1] if out else None
        if prev and prev[0] == key[0] and (
                (key[1] == prev[1] and key[2] == prev[2] + 1)
                or (key[1] == prev[1] + 1 and key[2] == 1
                    and prev[2] == counts[prev[0]][str(prev[1])])):
            out[-1].append(key)
        else:
            out.append([key])
    return out


def span_verses(vs, counts):
    """Every verse from the first to the last of a set, per book."""
    out = set()
    by_book = collections.defaultdict(list)
    for u, c, v in vs:
        by_book[u].append((c, v))
    for u, cvs in by_book.items():
        lo, hi = min(cvs), max(cvs)
        for c in range(lo[0], hi[0] + 1):
            for v in range(1, counts[u][str(c)] + 1):
                if lo <= (c, v) <= hi:
                    out.add((u, c, v))
    return out


def fmt(run, names):
    (u, c1, v1), (_, c2, v2) = run[0], run[-1]
    tail = f"{v2}" if c1 == c2 else f"{c2}.{v2}"
    return f"{names[u]} {c1}.{v1}" + (f"-{tail}" if run[0] != run[-1] else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--first", type=int, default=1924)
    ap.add_argument("--last", type=int, default=2532)
    args = ap.parse_args(argv)
    with open(os.path.join(REPO, "tests", "data", "grabar_verse_counts.json"),
              encoding="utf-8") as f:
        counts = json.load(f)

    days = list(sweep(args.first, args.last))
    names = {}
    steps = collections.defaultdict(dict)        # series -> printed -> verse set
    read = set()                                 # every verse any day reads
    fired = set()                                # (date, index) a series rule claims
    for day in days:
        for i, ref in enumerate(day["refs"]):
            u = _usfm(ref)
            if u is None:
                continue
            names[u] = ref["book"]
            vs = verses(ref["ranges"], u, counts)
            read |= vs
            for sid, _, _, rule in SERIES:
                if rule(day, ref, day["services"][i]):
                    steps[sid][ref["printed"]] = vs
                    fired.add((day["date"], i))
        for og in day["office"]:
            u = _usfm(og)
            if u is not None:
                read |= verses(og["ranges"], u, counts)

    ok = True
    print("Steps collected (doc's count from the print):")
    for sid, label, _, _ in SERIES:
        n = len(steps[sid])
        ok &= n == EXPECTED[sid]
        print(f"  {label}: {n} ({EXPECTED[sid]})" + ("" if n == EXPECTED[sid] else "  <-- differs"))

    member = {(sid, p) for sid in steps for p in steps[sid]}
    windows = {sid: w for sid, _, w, _ in SERIES}
    total = collections.Counter()
    inseries = collections.Counter()
    ndays = collections.Counter()
    stepdays = collections.Counter()
    unclaimed = 0                                # in a series, but no rule fires there
    for day in days:
        se = season(day["date"])
        ndays[se] += 1
        hits = 0
        for i, ref in enumerate(day["refs"]):
            total[se] += 1
            if any(se in windows[sid] and (sid, ref["printed"]) in member
                   for sid, _, _, _ in SERIES):
                hits += 1
                unclaimed += (day["date"], i) not in fired
        inseries[se] += hits
        stepdays[se] += hits > 0
    print(f"\nServed readings in a series, {args.first}-{args.last}:")
    print("  season | readings | in a series | share | days | days with a step | share")
    for se in SEASONS + ("all",):
        if se == "all":
            t, s, n, k = (sum(c.values()) for c in (total, inseries, ndays, stepdays))
        else:
            t, s, n, k = total[se], inseries[se], ndays[se], stepdays[se]
        print(f"  {se} | {t} | {s} | {s / t:.1%} | {n} | {k} | {k / n:.1%}")
    s = sum(inseries.values())
    print(f"  of the {s} in a series, {unclaimed} ({unclaimed / s:.1%}) are a step's citation"
          " on a day where no series rule fires")

    print("\nSkipped verses no day reads (within each series' span, per book):")
    for sid, label, _, _ in SERIES:
        if sid in NO_GAPS:
            continue
        covered = set().union(*steps[sid].values())
        span = set()
        for u in {k[0] for k in covered}:
            span |= span_verses({k for k in covered if k[0] == u}, counts)
        skipped = span - covered
        unread = skipped - read
        print(f"  {label}: {len(skipped)} verses skipped, {len(unread)} read on no day")
        for run in runs(unread, counts):
            print(f"    {fmt(run, names)}")
        outside = {(u, int(c), v) for u in {k[0] for k in covered}
                   for c, n in counts[u].items() for v in range(1, n + 1)} - span
        if sid in WHOLE_BOOKS and outside - read:
            print(f"    outside the span, read on no day: "
                  + "; ".join(fmt(r, names) for r in runs(outside - read, counts)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
