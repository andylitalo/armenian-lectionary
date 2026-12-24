"""Every register row on each of its own printed day's kinds of day.

``services.served_days`` gives the kinds of day the engine serves (the distinct printed
readings and ``ObservanceIds``), and ``services.Register.pair_day`` pairs each with the
printed days that hold its readings. A row is served on its own day only if every kind of
day that is its printed day's own reads it. Any other date that reads it does not count:
John 21.1-14 (p486.045) was read on the 20 Easter+6 days that fall on April 7 and on none
of the other 589, and a check over all served days together could not see it.

- The pairing is ``services.paired_days``'s: ``pair_day`` with ``owners``, then
  ``ir16``, ``fifty_days``, ``nine_days`` and ``ir17`` (``pairings``).
- A kind of day *governs* each printed day one of its readings is paired with.
- ``pair_day`` also pairs a kind of day with a printed day whose readings it only borrows
  (St. Stephen's with January 7's, p458.063; St. Jeremiah's with the seventh day of
  Pentecost's, p506.012). So a printed day's *own* kinds are those that share an
  observance id with the kinds that read most of its rows; the rest borrow from it
  (``own_kinds``).
- A row is served on one of its own kinds when that kind pairs a reading with it, or
  ``pair_day`` places it as an extra (a re-read, or a line printed twice) that no rule
  then drops. A row ``pair_day`` places but a rule drops is ``dropped``; one it never
  places is ``not served`` (``unserved``).
- A printed day no kind governs is checked through its *twin*: a governed printed day
  whose rows stand for the same citations in the same services and parts, row by row (two
  rows at least), and which some kind reads in full (``twins``). A borrowing kind of day
  reads a twin of its own printed day in full (January 7's Stephen readings are his
  second feast's, p548.048), or is one of the days ``services.nine_days`` reads by the
  print.

This checks rows on the dates their printed day is paired with. It does not see a whole
printed day replaced by another's on some of its dates (the precedence rules: IR-2, IR-12,
the Barekendan Sundays), since no kind of day on those dates pairs with it.
"""
from __future__ import annotations

from collections import defaultdict

from . import services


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
        paired, extras = services.nine_days(ids, *services.fifty_days(
            ids, *services.ir16(ids, raw, raw_extras)))
        paired = services.ir17(ids, readings, paired, register)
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
    """What the check finds: ``{"rows": {...}, "ungoverned": [...], "borrowers": [...]}``.

    ``days`` is ``services.served_days``'s ``{(readings, ids): [dates, first date]}``.
    ``rows``: ``{row key: (dates, how, first)}`` for each register row not served on some
    of its own kinds of day: the dates those kinds cover, ``how`` it misses them (``not
    served``, or ``dropped`` by a rule) and the first such date. ``ungoverned``: the
    printed days no kind of day governs and that have no twin. ``borrowers``: the
    ``(printed day, ids)`` of each borrowing kind of day that reads no twin of its own
    printed day, and that ``services.nine_days`` does not cover."""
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
    for other, run in twin.values():
        runs[other].append(run)
    loose = []
    for day, keys in borrowers.items():
        for key in keys:
            if set(key[1]) & services.NINE_DAYS:
                continue
            after = _placed(pairs[key])[1]
            if not any(run <= after for run in runs[day]):
                loose.append((day, key[1]))
    return {"rows": {k: (n, "/".join(sorted(how)), first)
                     for k, (n, how, first) in rows.items()},
            "ungoverned": sorted(set(register.blocks) - set(governed) - set(twin),
                                 key=services._ordinal),
            "borrowers": sorted(loose)}
