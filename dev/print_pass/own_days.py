"""Every register row on each of its own printed day's kinds of day.

``services.served_days`` gives the kinds of day the engine serves (the distinct printed
readings and ``ObservanceIds``), and ``services.Register.pair_day`` pairs each with the
printed days that hold its readings. A row is served on its own day only if every kind of
day that is its printed day's own reads it. Any other date that reads it does not count:
John 21.1-14 (p486.045) was read on the 20 Easter+6 days that fall on April 7 and on none
of the other 589, and a check over all served days together could not see it.

- The pairing is ``services.paired_days``'s: ``pair_day`` with ``owners``, then
  ``services.after_pairing`` (``ir16``, ``fifty_days``, ``nine_days``, ``ir17`` and
  ``ir26``; ``pairings``).
- A kind of day *governs* each printed day one of its readings is paired with.
- ``pair_day`` can also pair a kind of day with a printed day whose readings it only
  borrows (the Assumption's fourth and seventh days with its first, p523.001). So a printed
  day's *own* kinds are those that share an observance id with the kinds that read most of
  its rows; the rest borrow from it (``own_kinds``). A proper printed with another day's
  readings is paired with its own rows by ``services.OWN_DAYS`` (St. Stephen's second
  feast, p548.048, not January 7's, p458.063).
- A row is served on one of its own kinds when that kind pairs a reading with it, or
  ``pair_day`` places it as an extra (a re-read, or a line printed twice) that no rule
  then drops. A row ``pair_day`` places but a rule drops is ``dropped``; one it never
  places is ``not served`` (``unserved``).
- A printed day no kind governs is checked through its *twin*: a governed printed day
  whose rows stand for the same citations in the same services and parts, row by row (two
  rows at least), and which some kind reads in full (``twins``). A borrowing kind of day
  reads a twin of its own printed day in full, or is one of the days
  ``services.nine_days`` reads by the print. Since ``services.OWN_DAYS`` there is no
  twin of either kind in 1924-2532.

This checks rows on the dates their printed day is paired with. It does not see a whole
printed day replaced by another's on some of its dates (the precedence rules: IR-2, IR-12,
the Barekendan Sundays), since no kind of day on those dates pairs with it. ``displaced``
does, through each printed day's *anchor*:

- A printed day's anchor is the observance id every one of its own kinds of day carries
  that is on the fewest dates of all such ids (several where they tie: St. Theodore's
  Saturday, p467.041, is always the sixth day of Lent). An id that is the anchor of two
  printed days anchors neither: the numbered Wednesday and Friday fasts, and the Holy
  Cross's and the Holy Church's octave days, are not checked this way (``anchors``).
- A joined id, one id for canons the First Volume gives apart (Hipparchus's with
  Severianus's, read as Hipparchus's by IR-2), carries the ids of each of its canons
  (``components``), read from the ``canons`` column of
  ``docs/sources/print-observance-names.tsv`` (``names.canons``): the ids its canon's own
  kinds of day share when they carry no joined id.
- Every date that carries a printed day's anchor and is not one of its own kinds' dates is
  a date on which another day's proper replaces it whole. ``displaced`` names, for each
  such printed day, what is read there instead and on how many dates.
- The anchor follows the census of the full sweep (step 5, 2026-12-23). A day whose own
  kinds share no id (the numbered Sundays, the Nativity-fast days, saints read in several
  joined forms), or whose anchor another day shares, is not covered (``uncovered``), a
  limit accepted for 3.0.0. Their partial misses are covered, by ``unserved``; a whole
  replacement of one of them is not.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from . import names, services


def row_key(row: services.Row) -> str:
    """A register row's name: its line, and for a re-read row the line it reads again."""
    return f"{row.line} of {row.repeat_of}" if row.reread else row.line


def pairings(days, register: services.Register) -> dict:
    """``{(readings, ids): (raw, raw_extras, paired, extras)}``: ``pair_day``'s pairing of
    each kind of day, and the same after the rules ``services.paired_days`` applies."""
    own = services.owners(days, register)
    out = {}
    for (readings, ids) in days:
        raw, raw_extras = register.pair_day(readings, ids, own)
        paired, extras = services.after_pairing(ids, readings, raw, raw_extras, register)
        out[(readings, ids)] = (raw, raw_extras, paired, extras)
    return out


def _placed(p) -> tuple[set, set]:
    """The row indexes a pairing places before the rules, and after them."""
    raw, raw_extras, paired, extras = p
    before = {r.index for r in raw if r} | {r.index for r, _, _ in raw_extras}
    after = {r.index for r in paired if r} | {r.index for r, _, _ in extras}
    return before, after


def own_kinds(pairs: dict, register: services.Register) -> tuple[dict, dict]:
    """``({printed day: own kinds}, {printed day: borrowing kinds})`` over the printed days
    some kind of day governs."""
    governs: dict[str, list] = defaultdict(list)
    for key, (raw, _, _, _) in pairs.items():
        for day in {r.day for r in raw if r}:
            governs[day].append(key)
    own, borrowers = {}, {}
    for day, keys in governs.items():
        rows = {r.index for r in register.blocks[day]}
        cover = {k: len(_placed(pairs[k])[0] & rows) for k in keys}
        best = max(cover.values())
        ids = set().union(*(set(k[1]) for k in keys if cover[k] == best))
        own[day] = [k for k in keys if set(k[1]) & ids]
        borrowers[day] = [k for k in keys if not set(k[1]) & ids]
    return own, borrowers


def _shape(rows) -> list:
    return [(frozenset(s), r.service, r.part) for r, s in rows]


def twins(pairs: dict, register: services.Register, governed) -> dict[str, tuple]:
    """``{printed day: (its twin, the twin's rows it matches)}`` for each printed day no
    kind of day governs and that has a twin: a governed printed day with the same rows
    (the citations each stands for, its service and part, in order) as a run of its own,
    which some kind of day reads in full. A day of one row has none: one citation printed
    again in the same service elsewhere is no evidence that the day's own kind reads it (a
    Lenten weekday that lost its only reading would pass through any day that prints it)."""
    def shape(day):
        return _shape((r, register.stands[r.index]) for r in register.blocks[day])

    out = {}
    for day in sorted(set(register.blocks) - set(governed), key=services._ordinal):
        mine = shape(day)
        if len(mine) < 2:
            continue
        for other in sorted(governed, key=services._ordinal):
            theirs = shape(other)
            starts = [i for i in range(len(theirs) - len(mine) + 1)
                      if theirs[i:i + len(mine)] == mine]
            if not starts:
                continue
            run = {register.blocks[other][starts[0] + j].index for j in range(len(mine))}
            if any(run <= _placed(pairs[k])[1] for k in governed[other]):
                out[day] = (other, frozenset(run))
                break
    return out


def unserved(days, register: services.Register | None = None) -> dict:
    """What the check finds: ``{"rows": {...}, "ungoverned": {...}, "borrowers": {...}}``.

    ``days`` is ``services.served_days``'s ``{(readings, ids): [dates, first date]}``.
    ``rows``: ``{row key: (dates, how, first)}`` for each register row not served on some
    of its own kinds of day: the dates those kinds cover, ``how`` it misses them (``not
    served``, or ``dropped`` by a rule) and the first such date. ``ungoverned``: ``{printed
    day: how}`` for each printed day no kind of day governs, ``how`` being ``twin <its
    twin>`` or ``not served``. ``borrowers``: ``{printed day: how}`` for each printed day
    some kind of day only borrows from, ``how`` being, for each borrowing kind, ``twin <its
    own printed day>`` where it reads its own day's twin there, ``nine days`` where
    ``services.nine_days`` covers it, or ``not served`` (joined by ``/``)."""
    register = register or services.Register()
    pairs = pairings(days, register)
    own, borrowers = own_kinds(pairs, register)
    governed = {day: own[day] + borrowers[day] for day in own}
    twin = twins(pairs, register, governed)

    rows: dict[str, list] = defaultdict(lambda: [0, set(), "9999"])
    for day, keys in own.items():
        for key in keys:
            before, after = _placed(pairs[key])
            for r in register.blocks[day]:
                if r.index in after:
                    continue
                e = rows[row_key(r)]
                e[0] += days[key][0]
                e[1].add("dropped" if r.index in before else "not served")
                e[2] = min(e[2], days[key][1])

    runs = defaultdict(list)                # a governed day's runs that twin another day
    for day, (other, run) in twin.items():
        runs[other].append((day, run))
    borrowed: dict[str, set] = defaultdict(set)
    for day, keys in borrowers.items():
        for key in keys:
            if set(key[1]) & services.NINE_DAYS:
                borrowed[day].add("nine days")
                continue
            after = _placed(pairs[key])[1]
            mine = sorted(d for d, run in runs[day] if run <= after)
            borrowed[day].add(f"twin {mine[0]}" if mine else "not served")
    order = services._ordinal
    return {"rows": {k: (n, "/".join(sorted(how)), first)
                     for k, (n, how, first) in rows.items()},
            "ungoverned": {day: f"twin {twin[day][0]}" if day in twin else "not served"
                           for day in sorted(set(register.blocks) - set(governed), key=order)},
            "borrowers": {day: "/".join(sorted(borrowed[day]))
                          for day in sorted(borrowed, key=order)}}


def components(own: dict, canons: dict | None = None) -> dict[str, set]:
    """``{joined id: the ids it carries for its canons}``. A canon's ids are those all its
    printed day's own kinds of day share that carry no joined id (none, where every such
    kind carries one, or the canon's day has no kind of its own)."""
    canons = names.canons() if canons is None else canons
    out: dict[str, set] = defaultdict(set)
    for joined, days in canons.items():
        for day in days:
            out[joined] |= canon_ids(own, day, canons)
    return dict(out)


def canon_ids(own: dict, day: str, canons: dict) -> set:
    """The ids a canon's printed day gives a joined id: those all its own kinds of day share
    that carry no joined id (``canons``' keys)."""
    plain = [set(k[1]) for k in own.get(day, []) if not set(k[1]) & set(canons)]
    return set.intersection(*plain) if plain else set()


def _carried(ids, comp: dict) -> set:
    """A kind of day's ids, with those its joined ids carry."""
    return set(ids).union(*(comp.get(i, ()) for i in ids))


def _common(own: dict, comp: dict) -> dict[str, set]:
    return {day: set.intersection(*(_carried(k[1], comp) for k in keys))
            for day, keys in own.items()}


def anchors(own: dict, days, comp: dict | None = None) -> dict[str, set]:
    """``{printed day: its anchor ids}``, for each printed day some id anchors: the ids
    every one of its own kinds of day carries (``comp``: with those its joined ids carry,
    ``components``) that are on the fewest dates, less any id that is also another printed
    day's anchor."""
    comp = components(own) if comp is None else comp
    count: Counter = Counter()
    for (_, ids), (n, _) in days.items():
        for i in _carried(ids, comp):
            count[i] += n
    least = {}
    for day, common in _common(own, comp).items():
        if common:
            low = min(count[i] for i in common)
            least[day] = {i for i in common if count[i] == low}
    held = Counter(i for ids in least.values() for i in ids)
    out = {day: {i for i in ids if held[i] == 1} for day, ids in least.items()}
    return {day: ids for day, ids in out.items() if ids}


def uncovered(own: dict, days, comp: dict | None = None) -> dict[str, list]:
    """The printed days ``anchors`` leaves out: ``{"no common id": [...], "shared": [...]}``,
    those whose own kinds of day carry no id in common, and those whose anchor is another
    printed day's too."""
    comp = components(own) if comp is None else comp
    anchored = anchors(own, days, comp)
    none = [day for day, common in _common(own, comp).items() if not common]
    shared = [day for day in own if day not in anchored and day not in none]
    order = services._ordinal
    return {"no common id": sorted(none, key=order), "shared": sorted(shared, key=order)}


def displaced(days, register: services.Register | None = None) -> dict:
    """The printed days replaced whole on some of their own dates: ``{printed day:
    {"anchors": [...], "instead": {what is read: dates}, "first": first date, "own":
    dates its own kinds cover}}``.

    ``days`` is ``services.served_days``'s. A printed day is replaced on a kind of day that
    carries one of its anchors, itself or through a joined id, and is not one of its own
    kinds. What is read there is the
    printed days that kind's readings are paired with, after ``pairings``'s rules, joined
    by ``+`` (``nothing`` if none). A kind that still places one of the day's rows is
    marked ``partly``: the day is then neither read whole nor replaced whole."""
    register = register or services.Register()
    pairs = pairings(days, register)
    own, _ = own_kinds(pairs, register)
    comp = components(own)
    out = {}
    for day, ids in sorted(anchors(own, days, comp).items(),
                           key=lambda x: services._ordinal(x[0])):
        mine = set(own[day])
        rows = {r.index for r in register.blocks[day]}
        instead: Counter = Counter()
        first = "9999"
        for key, (n, iso) in days.items():
            if key in mine or not ids & _carried(key[1], comp):
                continue
            after = _placed(pairs[key])[1]
            read = sorted({register.rows[i].day for i in after}, key=services._ordinal)
            what = "+".join(read) or "nothing"
            instead[what + (" (partly)" if after & rows else "")] += n
            first = min(first, iso)
        if instead:
            out[day] = {"anchors": sorted(ids), "instead": dict(instead), "first": first,
                        "own": sum(days[k][0] for k in mine)}
    return out
