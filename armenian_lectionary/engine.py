"""Armenian Church lectionary engine, serving the Տօնացոյց (Jerusalem, 1915).

Self-contained and OFFLINE. Computes the liturgical day and its scripture
readings for any date by:

  1. computing the date's *liturgical coordinates* (Easter-offset, solar-anchor
     offsets, civil date) from the movable/fixed feast framework, and
  2. looking those coordinates up, by precedence, in an embedded data table
     (lectionary_data.json) that was distilled and cross-year-validated from
     13 years of sacredtradition.am and checked against the printed Տօնացոյց
     (see dev/ tooling and docs/verification/).

No network access is used at runtime. For the small set of days not yet in the
validated table (chiefly the winter "hinge": Advent -> Theophany -> pre-Lent,
whose ferial saint/fast tracks need a slot engine), the engine returns a
best-effort algorithmic classification flagged as an estimate.

The calendar math (anchors, coordinates, windows, precedence) lives here so the
runtime owns it; the dev table-builder imports these helpers.
"""

import calendar
import datetime
import functools
import hashlib
import json
import os
import re
from dataclasses import dataclass, replace as _replace
from typing import Optional

from . import alignment as _alignment
from .basis import BasisCases, rule_number
from .book_names import served_citation, served_head, source_citation
from .observance_catalog import ObservanceCatalog
from .observance_name import OBSERVANCE_SEP, ObservanceName
from . import print_citations as _print_citations
from .non_scripture_readings import NonScriptureReadings
from .office_gospels import OfficeGospels
from .psalm_cues import PsalmCues
from .reading_services import ReadingServices, groups, load_catalog
from . import sees as _sees
from .sees import SUPPORTED_SEES, SeeCalendars

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "data", "lectionary_data.json")

# Armenian ("hy") name map for Bible book heads, scraped from sacredtradition.am by
# dev/fetch_translations.py. Degrades to {} if absent; language="hy" then falls back to
# the English name. Its feast/fast counterpart (the map dev/fetch_translations.py calls
# OBSERVANCE_MAP_PATH) is dev-tooling input only -- #18 moved name resolution onto the id
# catalog (see OBSERVANCE_CATALOG_PATH below) -- so it lives under dev/, not here: nothing
# at runtime ever reads it, unlike this one.
BOOK_NAMES_HY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "data", "book_names_hy.json")

# id -> {"en": ..., "hy": ...} for every liturgical-observance display-text component
# (commemoration, calendar position, eve note). Built by dev/build_observance_catalog.py;
# see its docstring for sources. Degrades to {} if absent, matching every other optional
# data file here -- then _resolve_observance_names leaves every component in English.
OBSERVANCE_CATALOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       "data", "observance_catalog.json")

# readings-hash -> catalog id, for the subset of the catalog whose observance is fully
# determined by its offset from a movable anchor (a dedicated fast weekday or an eve, never
# a day sharing its table key with a rotating saint). Lets _position_label/_eve_label find
# a served observance's id from its own (immutable, never-renamed) readings instead of from
# its (renameable) display text -- see dev/build_observance_catalog.py. Degrades to {} if
# absent, matching every other optional data file here -- then position/eve resolution
# always falls back to the literal template text.
OBSERVANCE_READINGS_INDEX_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "observance_readings_index.json")

SUPPORTED_LANGUAGES = ("en", "hy")

# Supported date range. The validated table, the saint schedule and the ground truth all
# stop here, and outside it the engine has nothing to say: it falls through to internal
# absence-markers and would serve "(commemoration)" or "Feast (day not yet in validated
# table)" as if those were names. tests/test_observance_contract.py forbids exactly those strings
# INSIDE the range, so returning them outside it was the same defect with no test looking.
#
# Env-overridable under the names app.py already used, so the range can widen without a code
# change; app.py now imports these rather than defining its own copy. Read once at import,
# like every other configuration here.
# The served range. The Armenian Church has kept the Gregorian calendar since 1 January
# 1924 (encyclical of Catholicos Gevorg V, November 1923; the Patriarchate of Jerusalem
# stayed on the Julian calendar and is not modeled). There is no upper limit: the day's
# readings depend on the year type (the date of Easter and whether the year is leap), and
# every year type is served. Both ends stay env-overridable for a deployment that wants a
# narrower window.
MIN_YEAR = int(os.environ.get("LECTIONARY_MIN_YEAR", "1924"))
# "No upper limit" is the last year the date type can serve: a day's coordinates look one
# year ahead, so the final representable year (9999) cannot be computed.
LAST_SERVABLE_YEAR = datetime.MAXYEAR - 1
MAX_YEAR = int(os.environ.get("LECTIONARY_MAX_YEAR", str(LAST_SERVABLE_YEAR)))
# The reference range: the years compared day by day with the published calendar
# (sacredtradition.am; 2027 held out). Not overridable -- it is a fact about the evidence,
# and the tests and build tools that sweep "every checked day" walk it.
REFERENCE_MIN_YEAR = 2001
REFERENCE_MAX_YEAR = 2027


def _supported_range_text():
    """The served range in words: "1924 onward", or "A-B" when an upper limit is set."""
    if MAX_YEAR >= LAST_SERVABLE_YEAR:
        return f"{MIN_YEAR} onward"
    return f"{MIN_YEAR}-{MAX_YEAR}"

# Canonical order of the Armenian Church's eight-mode (ութ ձայն) cycle.  Immutable
# strings preserve the public API; public results are fresh dictionaries.
# The Armenian tones are identifiers rather than localized display names, so callers
# receive the same values for both supported output languages.
LITURGICAL_MODES = (
    "ԱՁ", "ԱԿ", "ԲՁ", "ԲԿ", "ԳՁ", "ԳԿ", "ԴՁ", "ԴԿ",
)


# --------------------------------------------------------------------------- #
# Calendar framework
# --------------------------------------------------------------------------- #

def calculate_gregorian_easter(year: int) -> datetime.date:
    """Easter Sunday via Meeus/Jones/Butcher (Gregorian; Armenian since 1923)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    L = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * L) // 451
    month = (h + L - 7 * m + 114) // 31
    day = ((h + L - 7 * m + 114) % 31) + 1
    return datetime.date(year, month, day)


def calculate_liturgical_mode(target_date: datetime.date) -> dict:
    """Return the Armenian Church's eight-mode record for ``target_date``.

    Between annual anchors, the mode advances one position per civil day.  The cycle
    is re-anchored at Great Barekendan (Easter - 49 days) as ``ԴԿ``; its following
    Monday and Easter Sunday are therefore both ``ԱՁ``.  Earlier dates continue the
    cycle counted from the preceding Easter rather than resetting on January 1.
    """
    easter = calculate_gregorian_easter(target_date.year)
    great_barekendan = easter - datetime.timedelta(days=49)
    if target_date < great_barekendan:
        easter = calculate_gregorian_easter(target_date.year - 1)
    mode_index = (target_date - easter).days % len(LITURGICAL_MODES)
    return {"Tone": LITURGICAL_MODES[mode_index], "Number": mode_index + 1}


def sunday_closest_to(year: int, month: int, day: int) -> datetime.date:
    """The Sunday closest to a fixed civil target (solar feast rule)."""
    target = datetime.date(year, month, day)
    for i in range(4):
        if (target + datetime.timedelta(days=i)).weekday() == 6:
            return target + datetime.timedelta(days=i)
        if (target - datetime.timedelta(days=i)).weekday() == 6:
            return target - datetime.timedelta(days=i)
    return target


def _pn_len(year: int) -> int:
    """Length (days) of the post-Nativity window Jan 14 -> eve of the Fast of
    Catechumens (Easter-70). This is the *leap-correct* paschal-run-up scalar: it
    moves with the date of Easter but also picks up the Feb-29 shift in the
    Jan 14 -> Easter span, which a raw Easter date misses (cf. the Mar-31 years
    2002/2013 vs 2024). Used to band the pre-Lent / boundary Easter-core days."""
    e = calculate_gregorian_easter(year)
    return ((e - datetime.timedelta(days=70)) - datetime.date(year, 1, 14)).days


# Bin width (days of pn_len) for the Easter-band sub-key. Wider = more support per
# band but coarser; narrower = isolates extreme-Easter outlier years more sharply.
_EB_BIN = 4


def _easter_band(year: int) -> int:
    """Ordinal pn_len band for a civil year (extreme-Easter years fall in their
    own bands, isolating the single-outlier readings the plain Easter-offset key
    cannot separate)."""
    p = _pn_len(year)
    return p // _EB_BIN if p >= 0 else -1   # earliest-Easter (pn_len<0) is its own band


def _adv_len(year: int) -> int:
    """Length (days) of Advent: this year's Heesnak Sunday -> next year's Theophany
    (Jan 6). Heesnak = Sunday closest to Nov 18, so this swings ~46-52 days. Used
    to band the Heesnak-anchored Advent keyspaces: the same Heesnak offset carries
    different readings across Advent-length classes (the Hebrews/Luke continua
    fast-forwards in short Advents), so banding by length separates them. The span
    is Nov->Jan with no Feb-29 inside, so it needs no leap correction."""
    he = sunday_closest_to(year, 11, 18)
    return (datetime.date(year + 1, 1, 6) - he).days


def anchors(year: int) -> dict:
    """The chain of governing feasts for a civil year."""
    e = calculate_gregorian_easter(year)
    return {
        "E": e,                                       # Easter
        "TR": e + datetime.timedelta(days=98),        # Transfiguration (Vardavar)
        "AS": sunday_closest_to(year, 8, 15),         # Assumption
        "EX": sunday_closest_to(year, 9, 14),         # Exaltation of the Cross
        "HE": sunday_closest_to(year, 11, 18),        # Heesnak (Advent start)
        "TH": datetime.date(year, 1, 6),              # Theophany / Nativity
    }


# --------------------------------------------------------------------------- #
# Winter-hinge scheduler (Advent -> Nativity/Theophany -> pre-Lent)
#
# The winter ferial zone resisted the plain day-offset keying because saints are
# laid onto the free Mon/Tue/Thu/Sat weekdays in a fixed order and a single
# merge/drop shifts every downstream day. The fix is to give each winter day a
# *stable grid coordinate* (window, week-relative-to-a-governing-feast, weekday)
# plus forward/backward fast-track and numbered-Sunday coordinates. The same
# saint then lands on the same key every year; the dev build/validate pipeline
# strictly keeps only coordinates whose readings agree across all years.
# --------------------------------------------------------------------------- #

_WD = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_SAINT_WD = (0, 1, 3, 5)   # Mon, Tue, Thu, Sat carry saints; Wed/Fri/Sun do not

# Fixed-date feasts (and feast-eves) whose PROPER readings float across the
# movable ferial slots: in whichever year a feast lands on a given Easter /
# Assumption / Exaltation / Advent offset it injects its proper readings there,
# breaking the otherwise-unanimous ferial consensus so the whole bucket drops.
# They are therefore excluded from every anchored learning bucket (coords_for
# emits no anchored coordinate for them) and resolve only through the dedicated
# top-precedence CF keyspace -- either as a validated composite or, failing that,
# as a flagged estimate. They are also kept off the winter saint/fast grid.
EMBEDDED_FIXED = {
    (4, 7),    # Annunciation to the Holy Theotokos
    (2, 13),   # Eve of the Presentation of the Lord to the Temple
    (9, 8),    # Nativity of the Holy Theotokos
    (11, 21),  # Presentation of the Holy Mother of God to the Temple
    (12, 9),   # Conception of the Holy Theotokos by Anna
}

# The Annunciation (Apr 7) and its eve (Apr 6) are fixed-date feasts whose
# readings are reordered by their collision with the movable Lent / Holy Week /
# Eastertide cycle. The reorder is fully DETERMINISTIC in the Easter offset: for
# each (civil-date, Easter-offset) bucket the reading-set is cross-year identical
# (verified over 2001-2026). So they get a dedicated Easter-offset keyspace
# (AnnE), learned by the strict pipeline -- they ship VALIDATED, not best-guess.
# The feast (Apr 7) is also in EMBEDDED_FIXED (it must not contaminate the E
# ferial buckets); the eve (Apr 6) is left on the normal path and merely gains an
# extra AnnE coordinate, so its single-sample extreme-Easter years still fall
# through to E exactly as before (no coverage regression).
_ANNUNCIATION_MD = {(4, 7), (4, 6)}

# The eve of the Presentation of the Lord (Feb 13) is the exact analog of the
# Annunciation eve (Apr 6): a fixed-date eve whose reading-set is reordered by its
# collision with the movable pre-Lent / Lent cycle, DETERMINISTIC in the Easter
# offset. It gets its own dedicated Easter-offset keyspace (PrLE), learned by the
# strict pipeline and shipped VALIDATED -- keeping it out of the generic ferial
# buckets (no pollution). Single-sample extreme-Easter offsets stay honest blanks.
_PRESENTATION_EVE_MD = {(2, 13)}


def _next_saint_weekday(d):
    """First day on/after d whose weekday carries saints (Mon/Tue/Thu/Sat)."""
    while d.weekday() not in _SAINT_WD:
        d += datetime.timedelta(days=1)
    return d


def winter_window(year: int) -> dict:
    """The two winter ferial windows (start, end inclusive) for a civil year.

    - Advent:        day after this year's Heesnak Sunday (late Nov) .. Jan 5 of
                     the *next* year (the eve of Theophany).
    - Post-Nativity: Jan 14 (day after the octave) .. the Sunday that is the eve
                     of the Fast of Catechumens (= Easter - 70 days).
    """
    he = sunday_closest_to(year, 11, 18)
    return {
        "ADV": (he + datetime.timedelta(days=1), datetime.date(year + 1, 1, 5)),
        "PN": (datetime.date(year, 1, 14),
               calculate_gregorian_easter(year) - datetime.timedelta(days=70)),
    }


def _count_wf(after: datetime.date, upto: datetime.date) -> int:
    """Number of Wed/Fri days in (after, upto] (ordinal in the ferial track)."""
    n = 0
    d = after + datetime.timedelta(days=1)
    while d <= upto:
        if d.weekday() in (2, 4):
            n += 1
        d += datetime.timedelta(days=1)
    return n


def _count_sun(after: datetime.date, upto: datetime.date) -> int:
    """Number of Sundays in [after, upto) -- i.e. strictly before upto."""
    n = 0
    d = after
    while d < upto:
        if d.weekday() == 6:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def _advent_slot(d, he, out):
    """Stable winter coordinates for an Advent day (he < d <= Jan 5).

    The Advent length (Heesnak -> Theophany) varies by ~a week, and the Hebrews/
    Luke lectio-continua fast-forwards in short years, so the same forward ordinal
    carries different readings across length classes. We therefore emit, besides
    the plain forward keys, length-classed variants (prefixed by the Advent length
    in days) and a backward index (counted from Theophany) so a coordinate that is
    only stable within a length class, or only from the tail, can still ship."""
    wd = d.weekday()
    days_from_he = (d - he).days          # >= 1
    week = days_from_he // 7              # week 0 == the opening Fast-of-Advent week
    nat = datetime.date(he.year + 1, 1, 6)
    adv_len = (nat - he).days             # Advent length class (days)
    if wd == 6:                           # numbered Sunday of Advent
        sun = days_from_he // 7
        out["AdvSunL"] = f"{adv_len}:{sun}"               # length-classed forward
        out["AdvSunB"] = str(_count_sun(d, nat))          # backward (1 = last)
        out["AdvSun"] = str(sun)                          # plain forward ordinal
        return
    if week == 0 and wd in (0, 1, 2, 3, 4):   # opening Fast of Advent (Mon-Fri)
        out["AoF"] = str(days_from_he)
        return
    if wd in (2, 4):                      # ferial Wed/Fri fast (lectio continua)
        s1 = he + datetime.timedelta(days=7)   # 1st Sunday of Advent
        fer = _count_wf(s1, d)
        out["AdvFerL"] = f"{adv_len}:{fer}"               # length-classed forward
        out["AdvFerB"] = str(_count_wf(d, nat))           # backward Wed/Fri index
        out["AdvFer"] = str(fer)                          # plain forward
        return
    # saint weekday (Mon/Tue/Thu/Sat): forward + backward, plain + length-classed.
    back_week = (nat - d).days // 7
    out["AdvSatL"] = f"{adv_len}:{week}:{_WD[wd]}"
    out["AdvSatBL"] = f"{adv_len}:{back_week}:{_WD[wd]}"
    out["AdvSat"] = f"{week}:{_WD[wd]}"
    out["AdvSatB"] = f"{back_week}:{_WD[wd]}"


def _civil_fixed_md():
    """(month, day) pairs the immovable-feast civil keyspace claims, so the saint
    replay drops them exactly as the build/mining layer does (keeping the laydown
    aligned with ground truth)."""
    return {tuple(int(x) for x in k.split("-")) for k in _TABLES.get("C", {})}


def _postnat_slot(d, start, end, out):
    """Stable winter coordinates for a post-Nativity day (Jan 14 .. eve of Fast).

    The post-Nativity window length swings widely (Easter governs its end), so the
    same forward ordinal carries different readings across length classes. As in
    Advent we emit plain forward keys plus length-classed and backward variants and
    let the strict filter keep whichever is cross-year consistent."""
    wd = d.weekday()
    nsun = sum(1 for k in range((d - start).days + 1)
               if (start + datetime.timedelta(days=k)).weekday() == 6)
    pn_len = (end - start).days           # post-Nativity length class (days)
    back_week = (end - d).days // 7
    # John the Forerunner: Jan 14, transferred to the next saint weekday when
    # Jan 14 is penitential (Wed/Fri) or a Sunday.
    john = _next_saint_weekday(datetime.date(d.year, 1, 14))
    if d == john:
        out["PnJohn"] = "John"
        return
    if wd == 6:
        if d == end:
            # Eve of the Fast of Catechumens (Easter-70). It is simultaneously a
            # numbered Sunday-after-Nativity, and its readings follow that Sunday
            # number (First Sunday carries an extra Luke 4.14-30 the later Sundays
            # drop), which the Easter-band+offset EB key conflates. Band the eve by
            # the Sunday count so First vs Second separate; the extreme-Easter
            # singletons (nsun 0/5: Jan-13 octave collision, Presentation overlap)
            # fall to their own unsupported keys and stay estimate.
            out["PnEveN"] = str(nsun)
            out["PnEve"] = "0"            # eve of Fast of Catechumens (backward)
        else:
            out["PnSunL"] = f"{pn_len}:{nsun}"
            out["PnSunB"] = str(_count_sun(d, end))     # backward (1 = last before eve)
            out["PnSun"] = str(nsun)      # numbered Sunday after Nativity
        return
    if wd in (2, 4):                      # ferial Wed/Fri
        # Forward Wed/Fri continua index from the window start: the post-Nativity
        # Wed/Fri fast is a sequential Epistle+Gospel march (Hebrews/Luke) that
        # advances per FAST-DAY, not per Sunday, so the count of preceding Wed/Fri
        # days is the stable coordinate (mirrors AdvFer). Keying it by Sunday count
        # (PnFer) instead splits the same continua reading across years.
        out["PnFerF"] = f"{_count_wf(start - datetime.timedelta(days=1), d)}:{_WD[wd]}"
        out["PnFerL"] = f"{pn_len}:{nsun}:{_WD[wd]}"
        out["PnFerB"] = f"{back_week}:{_WD[wd]}"
        out["PnFer"] = f"{nsun}:{_WD[wd]}"
        return
    # saint weekday: senior-saint identity (most specific) + forward/backward grid.
    sid = _zone_saint_replay("PN", d.year).get(d)
    if sid:
        out["PnSaintMD"] = f"{sid}:{d.month:02d}-{d.day:02d}"  # identity x civil date
        out["PnSaintB"] = f"{_easter_band(d.year)}:{sid}"   # Easter-banded variant
        out["PnSaint"] = sid
    out["PnSatL"] = f"{pn_len}:{nsun}:{_WD[wd]}"
    out["PnSatBL"] = f"{pn_len}:{back_week}:{_WD[wd]}"
    out["PnSat"] = f"{nsun}:{_WD[wd]}"
    out["PnSatB"] = f"{back_week}:{_WD[wd]}"


def _winter_coords_raw(d: datetime.date) -> dict:
    """Winter-zone slot coordinates for a date, ignoring the embedded-fixed guard
    (used both by winter_coords and by the embedded-feast slot resolver)."""
    out = {}
    # Advent: a January 1-5 date belongs to the *previous* civil year's Advent.
    for y in (d.year, d.year - 1):
        adv_start, adv_end = winter_window(y)["ADV"]
        if adv_start <= d <= adv_end:
            _advent_slot(d, adv_start - datetime.timedelta(days=1), out)
            break
    # Post-Nativity (Jan 14 .. eve of Fast of Catechumens).
    start, end = winter_window(d.year)["PN"]
    if start <= d <= end:
        _postnat_slot(d, start, end, out)
    return out


def winter_coords(d: datetime.date) -> dict:
    """Winter-zone slot coordinates for a date (empty if outside both windows)."""
    if (d.month, d.day) in EMBEDDED_FIXED:
        return {}                         # don't let floating feasts pollute the grid
    return _winter_coords_raw(d)


# Winter keyspaces, most specific first (forward grids before backward grids).
WINTER_KS = ["PnOct", "PnJohn", "PnEveN", "PnEve",
             "AdvSunL", "AdvSunB", "AdvSun",
             "PnSunL", "PnSunB", "PnSun", "AoF",
             "AdvFerL", "AdvFerB", "AdvFer",
             "PnFerF", "PnFerL", "PnFerB", "PnFer",
             "AdvSatL", "AdvSatBL", "AdvSat", "AdvSatB",
             "PnSaintMD", "PnSaintB", "PnSaint",
             "PnSatL", "PnSatBL", "PnSat", "PnSatB"]


# --------------------------------------------------------------------------- #
# Summer & autumn hinge schedulers
#
# Two more variable-gap zones with the same drift as winter:
#   * Summer  (Transfiguration -> Assumption): Transfiguration is Easter-anchored
#     (Easter+98) while the Fast of Assumption is solar-anchored (before the
#     Sunday closest to Aug 15), so the saints/Sundays/Wed-Fri fasts laid in the
#     gap drift in Easter-offset and plain offset keys are dropped.
#   * Autumn  (Assumption -> Exaltation): both anchors are "Sunday closest to"
#     solar dates, but the count of Sundays / the Fast-of-Holy-Cross position
#     between them still varies year to year.
# Each day gets a stable grid coordinate (numbered Sunday, forward/backward fast
# index, (week, weekday) saint grid) so the same saint lands on the same key.
# --------------------------------------------------------------------------- #


def _hinge_anchors(year: int) -> dict:
    """The summer/autumn/post-Exaltation anchor dates and ferial-window edges for a
    civil year. Shared by the grid-coordinate builder (`_hinge_coords_raw`) and the
    saint-replay window helpers so the two can never drift out of step."""
    e = calculate_gregorian_easter(year)
    tr = e + datetime.timedelta(days=98)              # Transfiguration (Vardavar)
    asun = sunday_closest_to(year, 8, 15)             # Assumption
    ex = sunday_closest_to(year, 9, 14)               # Exaltation
    he = sunday_closest_to(year, 11, 18)              # Heesnak (Advent start)
    as_fast_mon = asun - datetime.timedelta(days=6)   # Mon of Fast of Assumption
    ex_fast_mon = ex - datetime.timedelta(days=6)     # Mon of Fast of Holy Cross
    return {
        "TR": tr, "AS": asun, "EX": ex, "HE": he,
        "AS_FAST_MON": as_fast_mon, "EX_FAST_MON": ex_fast_mon,
        "SUMMER_EVE": as_fast_mon - datetime.timedelta(days=1),
        "AUTUMN_EVE": ex_fast_mon - datetime.timedelta(days=1),
    }


# --------------------------------------------------------------------------- #
# Table-collision guard for a year-type absent from ground truth
#
# _zone_saint_replay's generic mining lays a saint identity onto a free slot by
# STRUCTURAL POSITION within an _easter_band() -- it has no notion of which Second-Volume
# year-type (taregir) it is actually replaying, only of the length class of that year's
# post-Nativity window (_easter_band, banded on _pn_len). Two DIFFERENT year-types can
# share a band while their OWN canons lay a different saint into the same structural slot:
# 2005/2016 (Gregorian Easter 03-27) and 2027 (03-28) share _easter_band() == 0, and the
# mining -- built and validated only against 2005/2016's true march -- places
# "cyricus_and_his" at the slot right after the Athanasius pin Saturday for BOTH
# year-types. That is correct for 2005/2016 (ground truth: Mon 07-25 = Anthony; the
# VALIDATED table entry TrSaintB["0:cyricus_and_his"] really does hold Anton's readings).
# It is wrong for 2027: p.571 (dev/build_second_volume_cycles.py's _SUMMER_E; docs section
# 7e) gives that Monday (07-26) to Theodosius, and puts Anton on the PRECEDING Saturday
# (07-24) instead -- a slot the mining separately (and harmlessly) mislabels
# "fathers_saints_athanasius".
#
# 2027 is the only supported year of Easter "03-28" (build_table.py's cache loop is
# range(2001, 2027), so it never observes this Easter date), so nothing in the strict
# cross-year build can see or drop the resulting alias.
#
# The fix is scoped to the ONE (Easter-md, civil-date) pair this produces a real collision
# on -- not a wholesale replay of _SUMMER_E onto every 2027 summer slot, which would reopen
# the same class of bug one day later: 07-27 (Tuesday) is UNASSIGNED by the generic mining
# today (so it already falls through harmlessly to the correct second-volume-cycle tier),
# but _SUMMER_E's own 07-27 identity is ALSO "cyricus_and_his" -- replaying it there would
# collide with the very same table entry this override exists to avoid. See docs section
# 7e for the full account and the verification that this changes exactly one date's output
# over 2001-2027.
# --------------------------------------------------------------------------- #

_TR_SAINT_ID_OVERRIDES = {
    # p.571: "26. Monday. King Theodosius, and the Children of Ephesus." -- not
    # the mined "cyricus_and_his" (docs section 7e).
    ("03-28", "07-26"): "theodosius_and_the",
}

def _tr_saint_identity(d: datetime.date):
    """The TrSaint* identity for a summer saint-weekday: _TR_SAINT_ID_OVERRIDES if this
    (Easter-md, civil-date) pair is a known table-collision (see above), else the generic
    mined replay."""
    e = calculate_gregorian_easter(d.year)
    key = (f"{e.month:02d}-{e.day:02d}", f"{d.month:02d}-{d.day:02d}")
    override = _TR_SAINT_ID_OVERRIDES.get(key)
    if override is not None:
        return override
    return _zone_saint_replay("Tr", d.year).get(d)


def _summer_slot(d, tr, fast_mon, eve, out):
    """Grid coordinates for a Transfiguration->Assumption day (tr < d <= eve).

    Transfiguration is Easter-anchored, the Fast of Assumption solar, so the gap
    (and the saint grid laid in it) varies; we emit plain + length-classed +
    backward keys exactly as in the winter Advent grid."""
    wd = d.weekday()
    days_from_tr = (d - tr).days          # >= 1
    week = days_from_tr // 7
    span = (eve - tr).days                # summer length class (days)
    back_week = (fast_mon - d).days // 7
    if wd == 6:
        if d == eve:                      # eve of the Fast of Assumption (backward)
            out["TrEve"] = "0"
        else:
            out["TrSunL"] = f"{span}:{days_from_tr // 7}"
            out["TrSun"] = str(days_from_tr // 7)
        return
    if wd in (2, 4):                      # Wed/Fri fast (forward continua index)
        fer = _count_wf(tr, d)
        out["TrFerL"] = f"{span}:{fer}"
        out["TrFer"] = str(fer)
        return
    # saint weekday: senior-saint identity (most specific) + forward/backward grid.
    sid = _tr_saint_identity(d)
    if sid:
        out["TrSaintMD"] = f"{sid}:{d.month:02d}-{d.day:02d}"  # identity x civil date
        out["TrSaintB"] = f"{_easter_band(d.year)}:{sid}"   # Easter-banded variant
        out["TrSaint"] = sid
    out["TrSatL"] = f"{span}:{week}:{_WD[wd]}"
    out["TrSatBL"] = f"{span}:{back_week}:{_WD[wd]}"
    out["TrSat"] = f"{week}:{_WD[wd]}"
    out["TrSatB"] = f"{back_week}:{_WD[wd]}"


def _autumn_slot(d, asun, exfast_mon, out):
    """Grid coordinates for an Assumption->Exaltation day (asun < d <= eve)."""
    wd = d.weekday()
    days_from_as = (d - asun).days        # >= 1
    week = days_from_as // 7
    eve = exfast_mon - datetime.timedelta(days=1)
    span = (eve - asun).days              # autumn length class (days)
    back_week = (exfast_mon - d).days // 7
    if wd == 6:
        if d == eve:                      # eve of Fast of Cross
            out["AsEve"] = "0"
        else:
            out["AsSunL"] = f"{span}:{days_from_as // 7}"
            out["AsSun"] = str(days_from_as // 7)
        return
    if wd in (2, 4):
        fer = _count_wf(asun, d)
        out["AsFerL"] = f"{span}:{fer}"
        out["AsFer"] = str(fer)
        return
    sid = _zone_saint_replay("As", d.year).get(d)
    if sid:
        out["AsSaintMD"] = f"{sid}:{d.month:02d}-{d.day:02d}"  # identity x civil date
        out["AsSaintB"] = f"{_easter_band(d.year)}:{sid}"   # Easter-banded variant
        out["AsSaint"] = sid
    # Weekday x civil-date saint-grid key (solar-anchored zone; see ExSatMD).
    out["AsSatMD"] = f"{_WD[wd]}:{d.month:02d}-{d.day:02d}"
    out["AsSatL"] = f"{span}:{week}:{_WD[wd]}"
    out["AsSatBL"] = f"{span}:{back_week}:{_WD[wd]}"
    out["AsSat"] = f"{week}:{_WD[wd]}"
    out["AsSatB"] = f"{back_week}:{_WD[wd]}"


def _postex_slot(d, ex, he, out):
    """Grid coordinates for a post-Exaltation day (ex < d < Advent start)."""
    wd = d.weekday()
    days_from_ex = (d - ex).days          # >= 1
    week = days_from_ex // 7
    span = (he - datetime.timedelta(days=1) - ex).days   # post-Ex length class
    back_week = (he - d).days // 7
    if wd == 6:
        out["ExSunL"] = f"{span}:{days_from_ex // 7}"
        out["ExSun"] = str(days_from_ex // 7)
        return
    if wd in (2, 4):
        fer = _count_wf(ex, d)
        out["ExFerL"] = f"{span}:{fer}"
        out["ExFer"] = str(fer)
        return
    sid = _zone_saint_replay("Ex", d.year).get(d)
    if sid:
        out["ExSaintMD"] = f"{sid}:{d.month:02d}-{d.day:02d}"  # identity x civil date
        out["ExSaintB"] = f"{_easter_band(d.year)}:{sid}"   # Easter-banded variant
        out["ExSaint"] = sid
    # Weekday x civil-date saint-grid key: the post-Exaltation zone is doubly
    # solar-anchored (Exaltation = Sunday nearest Sep 14), so its saint-weekday
    # slots sit on near-fixed civil dates. A single phase-shift year (the saint
    # laid one weekday earlier) drops the otherwise-unanimous span:week grid for
    # all years; keying the bare slot by (weekday, civil-date) clusters the
    # consistent years and isolates the shifted one. Solar zones only (not Tr).
    out["ExSatMD"] = f"{_WD[wd]}:{d.month:02d}-{d.day:02d}"
    out["ExSatL"] = f"{span}:{week}:{_WD[wd]}"
    out["ExSatBL"] = f"{span}:{back_week}:{_WD[wd]}"
    out["ExSat"] = f"{week}:{_WD[wd]}"
    out["ExSatB"] = f"{back_week}:{_WD[wd]}"


def _hinge_coords_raw(d: datetime.date) -> dict:
    """Summer/autumn grid coordinates (no embedded-fixed guard)."""
    out = {}
    a = _hinge_anchors(d.year)
    # Summer: strictly after Transfiguration, up to the eve of Fast of Assumption.
    if a["TR"] < d <= a["SUMMER_EVE"]:
        _summer_slot(d, a["TR"], a["AS_FAST_MON"], a["SUMMER_EVE"], out)
    # Autumn: strictly after Assumption, up to the eve of Fast of Holy Cross.
    if a["AS"] < d <= a["AUTUMN_EVE"]:
        _autumn_slot(d, a["AS"], a["EX_FAST_MON"], out)
    # Post-Exaltation: after Exaltation up to the start of Advent (Heesnak).
    if a["EX"] < d < a["HE"]:
        _postex_slot(d, a["EX"], a["HE"], out)
    return out


def hinge_coords(d: datetime.date) -> dict:
    """Summer/autumn grid coordinates (empty for embedded floating feasts)."""
    if (d.month, d.day) in EMBEDDED_FIXED:
        return {}
    return _hinge_coords_raw(d)


# Summer/autumn keyspaces, most specific first (forward grids before backward).
# Each {Zone}Saint identity coordinate sits immediately above its zone's grid
# saint keys, mirroring how PnSaint outranks PnSat* in WINTER_KS.
HINGE_KS = ["TrEve", "AsEve",
            "TrSunL", "AsSunL", "ExSunL", "TrSun", "AsSun", "ExSun",
            "TrFerL", "AsFerL", "ExFerL", "TrFer", "AsFer", "ExFer",
            "TrSaintMD", "TrSaintB", "TrSaint", "TrSatL", "TrSatBL",
            "AsSaintMD", "AsSaintB", "AsSaint", "AsSatMD", "AsSatL", "AsSatBL",
            "ExSaintMD", "ExSaintB", "ExSaint", "ExSatMD", "ExSatL", "ExSatBL",
            "TrSat", "AsSat", "ExSat", "TrSatB", "AsSatB", "ExSatB"]


# --------------------------------------------------------------------------- #
# Saint-identity replay (winter post-Nativity + summer / autumn / post-Exaltation)
#
# In every variable-gap zone the saints are laid in a CANONICAL ORDER onto the
# free Mon/Tue/Thu/Sat slots, so a single merge/drop shifts every downstream saint
# onto a different grid key and the strict cross-year filter drops it. The fix is
# to key each physical day by the SENIOR SAINT'S IDENTITY ({Zone}Saint) rather than
# its drifting grid position. The mined schedule (dev/saint_schedule.json) carries
# ordering / pins / weekday-locks ONLY -- never readings -- so an imperfect replay
# can only lower coverage (a mis-keyed day makes its bucket cross-year-inconsistent
# and is dropped), never ship a wrong reading. Readings stay in the validated table
# under the {Zone}Saint keyspace, learned by the existing strict pipeline.
# --------------------------------------------------------------------------- #


def _summer_saint_window(year: int):
    """(start, end) free-slot window of the summer (Transfiguration->Assumption)
    saint zone: the day after Transfiguration .. eve of the Fast of Assumption."""
    a = _hinge_anchors(year)
    return (a["TR"] + datetime.timedelta(days=1), a["SUMMER_EVE"])


def _autumn_saint_window(year: int):
    """(start, end) free-slot window of the autumn (Assumption->Exaltation) saint
    zone: the day after Assumption .. eve of the Fast of the Holy Cross."""
    a = _hinge_anchors(year)
    return (a["AS"] + datetime.timedelta(days=1), a["AUTUMN_EVE"])


def _postex_saint_window(year: int):
    """(start, end) free-slot window of the post-Exaltation saint zone: the day
    after Exaltation .. the eve of Advent (Heesnak)."""
    a = _hinge_anchors(year)
    return (a["EX"] + datetime.timedelta(days=1), a["HE"] - datetime.timedelta(days=1))


SAINT_SCHEDULE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "data", "saint_schedule.json")


def _load_saint_schedule():
    """The mined per-zone saint schedules (ordering / pins / weekday locks only --
    never readings), keyed by zone ("PN"/"Tr"/"As"/"Ex"). Absent in a thin checkout
    -> {}; then no {Zone}Saint coordinate is emitted and the grid keys behave
    exactly as before."""
    try:
        with open(SAINT_SCHEDULE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


_SAINT_SCHEDULE = _load_saint_schedule()

SAINT_READINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "data", "saint_readings.json")


def _load_saint_readings():
    """The intrinsic reading-set per saint identity ({zone: {sid: [readings]}}),
    mined alongside the schedule. Consumed ONLY by the labeled generative
    best-guess tier; absent in a thin checkout -> {} -> no generative saint
    readings (days stay estimate, exactly as before)."""
    try:
        with open(SAINT_READINGS_PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


_SAINT_READINGS = _load_saint_readings()

SECOND_VOLUME_CYCLES_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "second_volume_cycles.json")


def _load_cycle_saints():
    """Per-year-type saint placements distilled from the Tonatsoyts Second Volume,
    keyed by Julian Easter date -> {"MM-DD": [zone, saint_id, [canon ids]]} (see
    dev/build_cycles_from_laydown.py and docs/sources/second_volume_laydown.tsv). A record
    whose zone is _SECOND_VOLUME_FEAST_ZONE names a canon outside the saint pools, a
    fourth element names the inferred rule a row rests on (null on a printed row that has a
    fifth), and a fifth names the canon whose proper the row's rubric reads
    (_second_volume_reads). A Gregorian year is matched to the cycle whose
    Julian Easter equals its Gregorian Easter date -- valid because Easter (a Sunday)
    fixes the year's weekday grid for post-Feb-29 dates. Absent in a thin checkout ->
    {} -> the cycle tier is inert and the engine behaves exactly as before."""
    try:
        with open(SECOND_VOLUME_CYCLES_PATH, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


_CYCLE_SAINTS = _load_cycle_saints()

# id -> human label per zone, for the generative tier's feast name.
_SAINT_LABEL = {
    zone: {e["id"]: e.get("label", e["id"])
           for e in sec.get("sequence", [])}
    for zone, sec in _SAINT_SCHEDULE.items()
}

# Per-zone replay descriptor: the identity coordinate emitted, the free-slot
# window, and whether the John-the-Forerunner Jan-14 slot is skipped (PN only).
_SAINT_ZONES = {
    "PN": {"coord": "PnSaint", "window": lambda y: winter_window(y)["PN"],
           "skip_john": True},
    "Tr": {"coord": "TrSaint", "window": _summer_saint_window, "skip_john": False},
    "As": {"coord": "AsSaint", "window": _autumn_saint_window, "skip_john": False},
    "Ex": {"coord": "ExSaint", "window": _postex_saint_window, "skip_john": False},
}


# --------------------------------------------------------------------------- #
# Pinned-Saturday windows taken from the source instead of the mined schedule
#
# A pin's window in saint_schedule.json is the earliest and latest civil date the
# reference years happened to put that Saturday on. They never reach the earliest Easter
# (March 22), so the mined floor is one day late for both summer Saturdays the First
# Volume prints after Vardavar: the replay could not place Thaddeus on July 4, moved him a
# week on, and slid every saint behind him one slot down.
#
# The First Volume sets both Saturdays by the week, not the date: Thaddeus and Sandukht on
# the Saturday of Vardavar week (p517.016-017) and the Sons and Grandsons of the
# Illuminator on the Saturday after the Second Sunday (p518.029-032). Its note at
# p517.010-015 says these Saturdays do sometimes move, «որպէս տեսանես ՚ի Չ տարեգրոյն
# մինչեւ ՚ի Ք» ("as you see from the letter Չ to Ք"; the letter is hard to tell from Զ in
# the print, but Չ, Easter April 15, is where the Second Volume first moves one), which is
# why they are pins with a window and not fixed offsets. The window is therefore the span
# of dates those Saturdays can fall on:
#   * earliest, Easter March 22 (letter Ա): Vardavar June 28, so July 4 and July 11 --
#     and p558.030 prints «11. Շբ. ... Որդւոց եւ Թոռանց սրբոյն Գրիգորի Լուսաւորչին»;
#   * latest: Thaddeus keeps his Saturday while the interval is two weeks or more (Easter
#     April 21, August 3); the Sons and Grandsons keep theirs while it is three weeks or
#     more (Easter April 14, August 3) -- under a two-week interval the Second Volume
#     sends the reader to itself on that Saturday for the Council of Ephesus (e.g.
#     p611.002-008).
# --------------------------------------------------------------------------- #

_PIN_WINDOWS_FROM_SOURCE = {
    ("Tr", "thaddeus_apostle_of"): ("07-04", "08-03"),
    ("Tr", "gregory_the_illuminator"): ("07-11", "08-03"),
}


@functools.lru_cache(maxsize=None)
def _zone_saint_replay(zone, year, full=False):
    """Lay a zone's canonical saint schedule onto `year`'s actual free
    saint-weekdays and return {date: saint_id}.

    Pure calendar function -- emits identities ({Zone}Saint coordinates) only,
    never readings, so an imperfect replay can only lower coverage, never ship a
    wrong reading. Three anchor classes (see dev/saint_schedule.py):
      * pin:Sat -- a high-rank Father locked to the Saturday in its solar window;
      * head    -- the opening flow block, laid FORWARD from the window start
                   (stable: optional minor saints only ever appear after it);
      * tail    -- the closing block, each locked to one weekday and laid
                   BACKWARD (last free <weekday>), since its forward ordinal
                   drifts with the count of optional middle saints.

    `full=False` (the validated default used by `coords_for`) leaves middle /
    low-support saints UNASSIGNED -- they fall through to the grid keys or to
    estimate, and the strict cross-year filter governs shipping. `full=True` adds
    a fourth middle-fill pass that places every remaining free slot from the
    canonical order; it is consumed ONLY by the labeled generative best-guess
    tier (`_generative_saint`), never by `coords_for`, so the validated build is
    byte-identical regardless."""
    z = _SAINT_ZONES[zone]
    seq = _SAINT_SCHEDULE.get(zone, {}).get("sequence")
    if not seq:
        return {}
    start, end = z["window"](year)
    john = (_next_saint_weekday(datetime.date(year, 1, 14))
            if z["skip_john"] else None)
    civil = _civil_fixed_md()
    slots = []
    d = start
    while d <= end:
        md = (d.month, d.day)
        if (d.weekday() in _SAINT_WD and d != john
                and md not in EMBEDDED_FIXED and md not in civil):
            slots.append(d)
        d += datetime.timedelta(days=1)

    assigned, used = {}, set()

    # Pass A -- pinned Saturdays claim the Saturday in their solar window.
    pins = [e for e in seq if e["anchor"] == "pin:Sat"]
    placed_pins = set()
    for e in pins:
        date_lo, date_hi = _PIN_WINDOWS_FROM_SOURCE.get(
            (zone, e["id"]), (e["date_lo"], e["date_hi"]))
        lo = tuple(int(x) for x in date_lo.split("-"))
        hi = tuple(int(x) for x in date_hi.split("-"))
        for dd in slots:
            if (dd.weekday() == 5 and dd not in used
                    and lo <= (dd.month, dd.day) <= hi):
                assigned[dd] = e["id"]
                used.add(dd)
                placed_pins.add(e["id"])
                break

    # Pass B -- the head flow block fills the earliest free non-pinned slots.
    free = [dd for dd in slots if dd not in used]
    heads = [e for e in seq if e["anchor"] == "head"]
    for e, dd in zip(heads, free):
        assigned[dd] = e["id"]
        used.add(dd)

    # Pass C -- the closing block is laid backward (each tail saint takes the LAST
    # still-free slot of its weekday), but ONLY in long windows: the tail block
    # co-occurs exactly with the last pinned Saturday, so gate on it to avoid
    # grabbing a middle saint's leftover weekday slot in a short year.
    if pins and pins[-1]["id"] in placed_pins:
        for e in seq:
            if e["anchor"] != "tail":
                continue
            w = _WD.index(e["weekday"])
            cands = [dd for dd in slots if dd.weekday() == w and dd not in used]
            if cands:
                assigned[cands[-1]] = e["id"]
                used.add(cands[-1])

    # Pass D (generative best-guess only) -- fill every still-free slot from the
    # canonical order. `seq` is order-sorted, so zipping the remaining entries
    # onto the remaining slots in calendar order lays the middle/minor saints
    # deterministically. Unvalidated by construction (these are the single-sample
    # / floating days), so it is gated behind `full` and never feeds coords_for.
    if full:
        placed = set(assigned.values())
        free_slots = sorted(dd for dd in slots if dd not in used)
        remaining = [e for e in seq if e["id"] not in placed]
        for e, dd in zip(remaining, free_slots):
            assigned[dd] = e["id"]
            used.add(dd)
    return assigned


# --------------------------------------------------------------------------- #
# Second Volume sections that are printed as a cross-reference to another section
#
# Preface, Second (p555.041-056): to keep the book short, where a movable interval comes
# out the same under several year-letters it is printed in full under one of them and the
# others say "see that letter". For the Vardavar -> Assumption interval the book does this
# for its first three sections, which all have a six-week interval:
#
#   Բ (Easter 03-23), p561.003-006: «Զամենայն որպէսն միջոցիս՝ մինչեւ ՚ի սուրբ Խաչն, տես ՚ի
#     Ա տարեգիրն, միայն զամսաթիւն միով թուով աւելի կալ» -- "for everything about this
#     interval, up to the Holy Cross, see the letter Ա, only take the day of the month one
#     higher";
#   Գ (Easter 03-24), p562.050-053: «... տես ՚ի Ա տարեգիրն մինչեւ ՚ի յԱստուածածնի
#     բարեկենդանն, միայն զամսաթիւսն երկու թուով աւելի կալ» -- the same, two higher.
#
# So the three sections are one calendar on three sets of dates. The engine's cycle data
# holds it under 03-23, the only one of the three the reference years reach (2008), where
# every saint-weekday is checked against that year. Reading 03-22 and 03-24 from it, one
# day later and one day earlier, is the book's own instruction. It is used here only for a
# saint-weekday that neither the validated table nor the cycle tier covers: the generic
# laydown below it does not know this march and put the Hermits where p558.071 has
# Eugenius, Macarius and their companions.
# --------------------------------------------------------------------------- #

_SUMMER_SECTION_CROSS_REFERENCES = {
    # this year's Easter md -> (Easter md the calendar is held under, days to add to d)
    "03-22": ("03-23", 1),
    "03-24": ("03-23", -1),
}


def _cross_referenced_summer_saint(d: datetime.date):
    """The saint id the Second Volume gives a summer saint-weekday of a year whose section
    is the same calendar as another section's on shifted dates
    (_SUMMER_SECTION_CROSS_REFERENCES), or None."""
    e = calculate_gregorian_easter(d.year)
    ref = _SUMMER_SECTION_CROSS_REFERENCES.get(f"{e.month:02d}-{e.day:02d}")
    if ref is None:
        return None
    emd, shift = ref
    other = d + datetime.timedelta(days=shift)
    rec = _CYCLE_SAINTS.get(emd, {}).get(f"{other.month:02d}-{other.day:02d}")
    if isinstance(rec, dict):
        # The three sections carry no leap-year note for this interval, so either parity
        # of the held calendar is the same march.
        rec = rec.get("common") or rec.get("leap")
    return rec[1] if rec else None


def _generative_saint(d: datetime.date):
    """Labeled best-guess for a saint-weekday the validated table can't cover:
    run the FULL laydown for d's zone and ship the placed saint's intrinsic
    readings (from dev/saint_readings.json). Returns (zone, sid, label, readings)
    or None. Unvalidated by construction -- the caller tags it generative-saint."""
    if d.weekday() not in _SAINT_WD or not _SAINT_READINGS:
        return None
    for zone in ("PN", "Tr", "As", "Ex"):
        start, end = _SAINT_ZONES[zone]["window"](d.year)
        if not (start <= d <= end):
            continue
        sid = (_cross_referenced_summer_saint(d) if zone == "Tr" else None) \
            or _zone_saint_replay(zone, d.year, full=True).get(d)
        if not sid:
            return None
        refs = _SAINT_READINGS.get(zone, {}).get(sid)
        if not refs:
            return None
        label = _SAINT_LABEL.get(zone, {}).get(sid, sid)
        return zone, sid, label, list(refs)
    return None


def _cycle_label(canons):
    """The day's name as the Second Volume line states it: each named canon's catalog
    text, in printed order. None on a thin checkout (no catalog) or an older artifact
    without the canon list, where the caller falls back to the mined schedule label."""
    if not canons:
        return None
    texts = [_OBSERVANCE_CATALOG.get(cid, {}).get("en") for cid in canons]
    if not all(texts):
        return None
    name = ObservanceName.parse(texts[0])
    for text in texts[1:]:
        name = name.with_tail(text)
    return name.render()


def _cycle_record(d: datetime.date):
    """The laydown record for ``d`` in the Second Volume section of its year type --
    ``[zone, saint_id, [canon ids]]``, with the inferred rule's id as a fourth element
    where the row rests on one, and the canon whose proper its rubric reads as a fifth
    (the fourth then ``None`` on a printed row) -- or None where that section has no row
    for the date."""
    e = calculate_gregorian_easter(d.year)
    cyc = _CYCLE_SAINTS.get(f"{e.month:02d}-{e.day:02d}")
    if not cyc:
        return None
    rec = cyc.get(f"{d.month:02d}-{d.day:02d}")
    if isinstance(rec, dict):
        # Leap-conditional placement: a leap year advances the summer Saturday chain, so
        # the same Easter date ships a distinct leap-parity saint (build-time keyed).
        rec = rec.get("leap" if calendar.isleap(d.year) else "common")
    return rec or None


def _cycle_saint(d: datetime.date, on_presentation_eve: bool = False):
    """Authoritative saint for a saint-weekday from the Tonatsoyts Second Volume cycle
    matched to this year's Easter. Returns (zone, sid, label, readings) or None.

    Unlike `_generative_saint` (a fixed-order laydown that is systematically wrong on
    the floating-saint days), this reads the per-year-type calendar directly: the year's
    Gregorian Easter date selects the cycle, and the cycle gives the saint identity for
    d's civil date. Identity -> readings reuses dev/saint_readings.json. Validated
    against ground truth by a one-off script, since retired.

    Deliberately Gregorian, not the year's true (Julian-computed) Taregir letter --
    dev/paschal_index.taregir_for answers a different question and disagrees with the
    section actually served in every supported year. See
    dev/build_cycles_from_laydown.py's module docstring for why, and
    docs/observance-name-corrections.md section 7d for the ground-truth proof."""
    if d.weekday() not in _SAINT_WD or not _CYCLE_SAINTS or not _SAINT_READINGS:
        return None
    if (d.month, d.day) == (2, 13) and not on_presentation_eve:
        # February 13 also carries the eve of the Presentation (First Volume p462.052-056),
        # so the saint's canon alone is not the day. The printed identity (Easter April 25:
        # Thaddeus and Sandoukht, p636.015) is the BASE _presentation_eve_composite adds
        # the eve's block to; only that caller asks for it.
        return None
    rec = _cycle_record(d)
    if not rec:
        return None
    stored_zone, sid = rec[0], rec[1]
    # The canons the printed line names, in order (observance ids). The head supplies the
    # readings; the rest are the companions the Second Volume joins to it on that day.
    canons = rec[2] if len(rec) > 2 else None
    # Fire only inside an actual saint zone (PN/Tr/As/Ex), where d's saint readings live.
    runtime_zone = next((z for z, zd in _SAINT_ZONES.items()
                         if zd["window"](d.year)[0] <= d <= zd["window"](d.year)[1]),
                        None)
    if runtime_zone is None:
        return None
    for z in (runtime_zone, stored_zone):
        refs = _SAINT_READINGS.get(z, {}).get(sid)
        if refs:
            label = _cycle_label(canons) or _SAINT_LABEL.get(z, {}).get(sid) or \
                _SAINT_LABEL.get(stored_zone, {}).get(sid, sid)
            return z, sid, label, list(refs)
    return None


# --------------------------------------------------------------------------- #
# The Second Volume's printed row, in a year type the reference calendar never saw
#
# The validated table is keyed by liturgical coordinate and learned from the reference
# years 2001-2026. A year type -- an Easter month-day and a leap parity -- with no year in
# that range was never compared with it: there the table only replays a coordinate, and on
# the movable saint days it replays a saint the year type's own Second Volume section does
# not put on that date (docs/sources/verification-verify-second-volume.md, sections 6.2 and
# 6.3). In those year types the printed row is served instead (_tier_second_volume_row).
# The book says as much of itself (preface, First, p555.026-033): what the Second Volume
# names is what changes in that year; what it does not name follows the First Volume.
#
# The rows are the laydown's (docs/sources/second_volume_laydown.tsv, built into
# second_volume_cycles.json): the pool saints of every section, and the printed rows that
# move or join a feast outside the pools. A row that moves a feast onto a date is the
# print's; so is the row on the date the feast left (section Ր: the Descent into the Pit
# on March 24, and the Annunciation alone on April 7), so the feast is not kept twice.
# --------------------------------------------------------------------------- #

# The years of the sacredtradition.am reference cache (dev/reference_data). Fixed: it is a
# fact about what the validated table was compared with, not the supported range, which is
# env-overridable.
_REFERENCE_CACHE_YEARS = range(2001, 2027)


def _year_type(year: int):
    """(Easter "MM-DD", is leap): what fixes which Second Volume rows a civil year reads.
    A leap year reads January and February from the next section (its first letter) and
    the rest from its own, so the two parities of one Easter date are different years."""
    e = calculate_gregorian_easter(year)
    return f"{e.month:02d}-{e.day:02d}", calendar.isleap(year)


_REFERENCE_CACHE_YEAR_TYPES = frozenset(_year_type(y) for y in _REFERENCE_CACHE_YEARS)

# Zone marker of a laydown record whose first-named canon is not a pool saint: its
# readings are a First Volume canon held elsewhere in the engine, named below.
_SECOND_VOLUME_FEAST_ZONE = "FV"

# Canon id -> where the engine holds that canon's readings. Every canon that heads a
# non-pool laydown row is here, and every canon a row's rubric reads (the laydown's
# `reads`; dev/build_cycles_from_laydown.py refuses a row otherwise):
#   ("table", keyspace, key)  the validated table's entry at the canon's usual coordinate
#   ("cohort",)               the pre-Lent cohort's First Volume proper (_PRELENT_COHORT)
#   ("annunciation",)         the Canon of the Annunciation for the day April 7 falls on
# The First Volume lines of each canon, against which the held readings were compared:
_SECOND_VOLUME_FEAST_CANONS = {
    "feast_of_the_birth_of_st_john_the_forerunner": ("table", "PnJohn", "John"),  # p460.056-074
    "sarkis": ("cohort",),                                          # p464.011-025
    "atom": ("cohort",),                                            # p464.046-059
    "sukiasian": ("cohort",),                                       # p464.060-073
    "ghevond": ("cohort",),                                         # p465.042-057
    "vartan_the_general": ("table", "E", -52),                      # p465.065-080
    "cyril_of_jerusalem_cyril_and_anna": ("table", "E", -36),       # p468.030-043
    "gregory_the_illuminator_descent": ("table", "E", -15),         # p470.020-042
    "annunciation_to_the_virgin": ("annunciation",),                # p486.055-p487.041
    # Thomas alone reads the canon of Thomas, James and Simon.
    "apostle_thomas": ("table", "AsSaintMD", "apostles_thomas_james:08-26"),  # p525.053-072
    "318_fathers_nicea": ("table", "AsSaintMD", "318_fathers_of:09-07"),  # p526.065-078
    "gregory_and_nicholas_wonderworkers": ("table", "AdvSatL", "48:0:Sat"),  # p544.001-013
    # Juliana alone, on November 25 in pair ՂՁ (inferred rule IR-1): her companions are
    # kept on August 5 by the ՂՁ note (p593.046-056). Her own readings, as on her day alone.
    "virgins_juliana_and_basilla": ("table", "AdvSat", "1:Mon"),           # p544.023-034
    # The joined ids below read their first-named canon's readings.
    "virgins_juliana_and_basilla_with_abraham_and_khoren":
        ("table", "AdvSatL", "50:1:Mon"),                                  # p544.023-034
    "virgins_juliana_and_basilla_with_indes_domna_and_clericus":
        ("table", "AdvSatL", "46:1:Mon"),                                  # p544.023-034
    "gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles":
        ("table", "AdvSatL", "48:2:Mon"),                                  # p545.007-018
    "fathers_of_egypt_paul": ("table", "AdvSatL", "48:2:Thu"),             # p545.036-053
    "nicholas_wonderworker_the_bishop": ("table", "AdvSatL", "47:2:Sat"),  # p545.060-071
    "menas_hermogenes_eugraphus_and_poor_men": ("table", "AdvSatL", "48:3:Mon"),  # p546.024-036
    "cornelius_the_centurion_simeon": ("table", "AdvSatL", "48:3:Tue"),    # p546.037-050
    # James and Simon kept apart from Thomas read the Tuesday of St. James's fast (Cornelius's
    # proper, p546.037-050), as the Second Volume's rubric says (p567.068-071, p583.018-021,
    # p598.023-026, p613.042-045, p631.043-046).
    "apostles_james_and_simon": ("table", "AsSaintMD", "318_fathers_of:09-02"),
    "patriarchs_ignatius_the_bishop_and_companions":
        ("table", "AdvSatL", "46:4:Mon"),                                  # p547.010-025
    "abgar_the_witness_and_king": ("table", "AdvSatL", "50:4:Sat"),        # p547.065-080
    "abraham_and_khoren_moneyless_with_asdvadzadour":
        ("table", "AdvSatL", "51:5:Mon"),                                  # p547.090-p548.009
    "basil_gregory_sylvester_ephrem": ("table", "AdvSatL", "49:4:Sat"),    # p549.065-079
    # Read by a row's rubric, heading none: Abgar's Tuesday in 14 sections, «Գիրք և
    # աւետարան Թէոդոսինն են» (p612.009 and its variants; _second_volume_reads).
    "theodosius_and_the_children": ("table", "PnSaint", "theodosius_and_the"),  # p461.017-031
}


def _second_volume_feast_readings(canon: str, d: datetime.date):
    """The readings of a canon outside the saint pools that a Second Volume row puts on
    ``d``, or None if the engine cannot produce them (then the row is not served)."""
    held = _SECOND_VOLUME_FEAST_CANONS.get(canon)
    if held is None:
        return None
    if held[0] == "table":
        entry = _TABLES.get(held[1], {}).get(held[2])
        # The entry must be that canon's: a rebuilt table that moved it must not lend
        # another observance's readings to this name.
        if not entry or canon not in entry.get("observance_ids", ()):
            return None
        return list(entry["readings"])
    if held[0] == "cohort":
        return next((list(reads) for sid, _off, _shift, _label, reads in _PRELENT_COHORT
                     if sid == canon), None)
    return _annunciation_composite(d)


# --------------------------------------------------------------------------- #
# A Second Volume row that reads another canon's Book and Gospel
#
# Where the Second Volume moves Abgar from his Saturday (p547.065) to a Tuesday, 14 of the
# 20 sections that do so print after his name that the Book and the Gospel are
# Theodosius's: «Գիրք և աւետարան Թէոդոսինն են» (p612.009), and its variants at p583.078,
# p586.013-014, p588.011, p596.082, p601.009, p603.009, p614.018-019, p616.071, p618.081,
# p629.055, p632.017, p634.083, p637.051. Theodosius's canon (p461.017-031) and Abgar's
# (p547.065-078) print the same Wisdom 6.2-10, 1 Timothy 2.1-7 and Luke 7.1-10, and differ
# in Isaiah 45: v. 1-2 (p461.026) against v. 1-3 (p547.074). The rubric names the Book and
# the Gospel only, so the psalm (Ps 20 in both) stays Abgar's. Decided by the maintainer,
# 2026-12-30: printed, no inferred rule. The six sections that move him without the
# rubric (Դ, Ե, Զ, Է, Ի, Ճ) and his own Saturdays read his own canon.
#
# The validated table cannot hold it: each Tuesday's key (AdvSatL 46:4:Tue to 49:2:Tue) is
# shared by sections with the rubric and without, and the reference cache has Abgar's
# canon on the 10 cached days (dev/source_corrections.SECOND_VOLUME_READS_DAYS). Nor can the
# row tier, which never fires in a cached year type. So the laydown row states it (its
# `reads` column, the fifth element of the record), and a post-pass serves it in every year
# type: _serve_second_volume_reads, after the tiers and the joined days. The day keeps its
# name, ids and Source; the registers behind Services (the print's citations, the reading
# services, the alignment) are keyed on the ids of the proper read (_proper_ids), so the
# day is, to them, Theodosius's day. Dev tooling that keys a register on a response does
# the same.
# --------------------------------------------------------------------------- #

def _second_volume_reads(d: datetime.date):
    """``(the row's canon ids, the canon whose proper it reads)`` where the Second Volume
    row of ``d``'s year type reads another canon's Book and Gospel (the laydown's
    ``reads``); None elsewhere. Every year type, cached or not."""
    rec = _cycle_record(d)
    if not rec or rec[0] != _SECOND_VOLUME_FEAST_ZONE or len(rec) < 5 or not rec[4]:
        return None
    return list(rec[2]), rec[4]


def _proper_ids(d: datetime.date, ids) -> list:
    """The observance ids the registers behind ``Services`` are keyed on for a day that
    serves ``ids`` on ``d``: ``ids`` themselves, except on a day whose Second Volume row
    reads another canon's proper (:func:`_second_volume_reads`) and which serves exactly
    the row's canons, where they are the canon read. Takes only the date and the ids, so a
    dev sweep keys a register on a response with ``_proper_ids(d, r["ObservanceIds"])``."""
    reads = _second_volume_reads(d)
    if reads is None or list(ids) != reads[0]:
        return list(ids)
    return [reads[1]]


def _serve_second_volume_reads(result: dict, d: datetime.date) -> list:
    """Serve, in place, the readings of the canon a Second Volume row's rubric reads, on a
    day :func:`_proper_ids` names it (Abgar's Tuesday in 14 sections: Theodosius's); return
    the ids the registers behind ``Services`` are keyed on. ``Source``, ``Confidence``,
    ``Note``, the name and the ids are the day's own."""
    ids = result.get("ObservanceIds") or []
    proper = _proper_ids(d, ids)
    if proper == list(ids):
        return proper
    refs = _second_volume_feast_readings(proper[0], d)
    if not refs:
        return list(ids)
    result["ReadingsList"] = refs
    return proper


def _second_volume_row(d: datetime.date):
    """What the Second Volume section of ``d``'s year type prints for the date, if no year
    of that type is in the reference cache: ``(label, readings, season, rule)`` or None.

    ``season`` is None for a canon outside the saint pools (the caller keeps the day's
    own). ``rule`` is the id of the inferred rule the row rests on ("IR-1"), None for a
    printed row. February 13 is left to the Presentation-eve composite, which takes the
    printed saint as its base."""
    if not _CYCLE_SAINTS or (d.month, d.day) == (2, 13):
        return None
    if _year_type(d.year) in _REFERENCE_CACHE_YEAR_TYPES:
        return None
    rec = _cycle_record(d)
    if not rec:
        return None
    rule = rec[3] if len(rec) > 3 else None
    if rec[0] == _SECOND_VOLUME_FEAST_ZONE:
        label = _cycle_label(rec[2])
        refs = _second_volume_feast_readings(rec[1], d)
        if not label or not refs:
            return None
        return label, refs, None, rule
    cy = _cycle_saint(d)
    if cy is None:
        return None
    zone, sid, label, refs = cy
    return label, refs, season_for(zone + "Saint", sid), rule


def coords_for(d: datetime.date) -> dict:
    """All candidate (keyspace -> key) liturgical coordinates for a date."""
    md = (d.month, d.day)
    if md in EMBEDDED_FIXED:
        # Floating fixed-feast: resolve ONLY via civil date -> CF, never through
        # an anchored cycle whose cleaned ferial bucket it would otherwise grab.
        out = {"C": md, "CF": f"{d.month:02d}-{d.day:02d}"}
        if md in _ANNUNCIATION_MD:
            # ...except the Annunciation, whose Holy-Week reorder IS computable:
            # key it by (civil-date, Easter-offset) so the strict build learns
            # each reorder bucket and ships it validated.
            e_off = (d - anchors(d.year)["E"]).days
            out["AnnE"] = f"{d.month:02d}-{d.day:02d}:{e_off}"
        if md in _PRESENTATION_EVE_MD:
            # ...and the Presentation eve, whose pre-Lent reorder is likewise
            # computable: key it by (civil-date, Easter-offset) so the strict
            # build learns each reorder bucket and ships it validated. (PrLE is a
            # distinct keyspace from the winter-grid PnEve = eve of the Fast of
            # Catechumens; do not conflate them.)
            e_off = (d - anchors(d.year)["E"]).days
            out["PrLE"] = f"{d.month:02d}-{d.day:02d}:{e_off}"
        return out
    y = d.year
    a = anchors(y)
    a_prev = anchors(y - 1)
    e_off = (d - a["E"]).days
    cs = {
        "C": (d.month, d.day),                  # civil date (immovable feasts)
        "E": e_off,                             # Easter-anchored core
        "AS": (d - a["AS"]).days,               # Assumption period
        "EX": (d - a["EX"]).days,               # Exaltation period
        "HE": (d - a["HE"]).days,               # Advent (this year)
        "HEp": (d - a_prev["HE"]).days,         # Advent tail into early January
        "TH": (d - a["TH"]).days,               # weeks after Nativity
        "THp": (d - a_prev["TH"]).days,
    }
    # Easter-band sub-key: same Easter offset, prefixed by the year's pn_len band,
    # so single-outlier extreme-Easter years separate from the cross-year consensus
    # (emitted only inside the Easter-core window; string-keyed, self-guarded).
    if WINDOWS["E"][0] <= e_off <= WINDOWS["E"][1]:
        cs["EB"] = f"{_easter_band(y)}:{e_off}"
    # Advent-length-band sub-keys for the Heesnak offset cycles (this year + the
    # tail into early January), so the Heesnak Sunday and the Advent continua
    # separate by Advent-length class the same way the winter grid keys do. Placed
    # at low precedence (just above HE/HEp), so the winter grid still wins where it
    # ships; these only catch days the grid leaves (chiefly Heesnak Sunday itself).
    if WINDOWS["HE"][0] <= cs["HE"] <= WINDOWS["HE"][1]:
        cs["HEB"] = f"{_adv_len(y)}:{cs['HE']}"
    if WINDOWS["HEp"][0] <= cs["HEp"] <= WINDOWS["HEp"][1]:
        cs["HEpB"] = f"{_adv_len(y - 1)}:{cs['HEp']}"
    # Naming octave (Jan 13, the eighth day of Nativity): a fixed-date feast with
    # cross-year-invariant proper readings that the civil pass cannot claim because
    # in the rare extreme-Easter year where Jan 13 coincides with the eve of the
    # Fast of Catechumens (Easter-70) the movable eve displaces the octave. Emit a
    # dedicated constant key for every year EXCEPT that collision, so the octave
    # ships and the eve year falls through to its Easter-anchored slot / estimate.
    #
    # On every other Jan 13 the octave day is the day's office, whatever movable day
    # it meets, so the Easter-anchored keys are withheld (they outrank the winter
    # grid in PRECEDENCE and would otherwise claim it):
    #   * Easter-72 / -71 (the Friday / Saturday before the Barekendan of the
    #     Catechumens): the Second Volume prints "13. Ուր. Ութերորդ օր Ծննդեան, եւ
    #     Թլփատութիւն Քրիստոսի" (taregir Ե, p566.058) and "13. Շբ. ... Ը. օր Ծննդեան"
    #     (Դ, p564.017), not a ferial Friday;
    #   * Easter-69 / -68 (the first two days of the Fast of the Catechumens, year
    #     letters Բ and Ա): "the octave of the Nativity of Christ takes two days from
    #     this fast [Ա] ... one day [Բ] ... on which, although they keep the feast of
    #     the Nativity with office and Liturgies, the fast is not to be broken"
    #     (First Volume p464.003-008; Second Volume p557.013 "13. Գշ. ԲՁ. պահոց։
    #     Ութերորդ օր Ծննդեան Քրիստոսի", p560.029-031). The four fast days have no
    #     readings of their own (p463.083), so the day's readings are the octave's.
    # See docs/sources/verification-verify-presentation-eve.md.
    if md == (1, 13) and e_off != -70:
        cs["PnOct"] = "01-13"
        cs.pop("E", None)
        cs.pop("EB", None)
    # Annunciation eve (Apr 6): an extra Easter-offset coordinate so its Holy-Week
    # reorder buckets ship validated, while leaving its normal E coordinate intact
    # (single-sample extreme years fall through to E exactly as before).
    if md in _ANNUNCIATION_MD:
        cs["AnnE"] = f"{d.month:02d}-{d.day:02d}:{e_off}"
    cs.update(winter_coords(d))                 # winter grid slots (string keys)
    cs.update(hinge_coords(d))                  # summer/autumn grid slots
    if _john_forerunner_displaced_by_fast(d):
        # The Nativity of John the Forerunner, moved out of the Fast of the Catechumens
        # to the Saturday after it (year letters Ա, Բ, Գ: Second Volume p557.021-022
        # "17. Շբ. ԴՁ. Տօն ծննդեան սրբոյն Յովհաննու Կարապետին", p560.034-035, p562.011-012).
        # The post-Nativity window is empty in these years, so the winter grid emits no
        # PnJohn slot and the generic Advent-tail count (HEpB/HEp/TH) would otherwise
        # claim the Saturday for whichever saint sits at that count in a normal year.
        # Withhold every anchored key; _tier_john_forerunner serves the day.
        return {"C": cs["C"]}
    return cs


def _movable_coords(d: datetime.date) -> dict:
    """The anchored + winter coordinates a date WOULD have if it were not an
    embedded fixed-feast -- i.e. the movable ferial/Sunday slot it lands on.

    Used only to resolve the underlying slot for an embedded feast's composite;
    excludes the civil ("C") keyspace (which would just be the feast itself)."""
    y = d.year
    a = anchors(y)
    a_prev = anchors(y - 1)
    cs = {
        "E": (d - a["E"]).days,
        "AS": (d - a["AS"]).days,
        "EX": (d - a["EX"]).days,
        "HE": (d - a["HE"]).days,
        "HEp": (d - a_prev["HE"]).days,
        "TH": (d - a["TH"]).days,
        "THp": (d - a_prev["TH"]).days,
    }
    # Advent-length-band sub-keys (mirroring coords_for): the movable slot that a
    # Heesnak-Sunday-collision embedded feast lands on lives in the HEB band, which
    # _movable_slot_readings can only reach if we emit it here the same way.
    if WINDOWS["HE"][0] <= cs["HE"] <= WINDOWS["HE"][1]:
        band = _adv_len(d.year)
        # The band-46 Advent (Heesnak) Sunday is ALWAYS Nov 21 -- the Presentation
        # of the Theotokos -- so its own slot is never learnable (it is only ever an
        # embedded feast). But the Tonats'oyts (p. 543, which lays the Nov-21 canon
        # directly after it) assigns Nov 21 the "Eleventh Sunday after the Holy Cross,"
        # which is exactly band 47's Advent Sunday (both bands share that numbered
        # Sunday; confirmed over the band-47 years 2005/2011/2016/2022 and the band-46
        # years 2004/2010/2021). So resolve the offset-0 slot of
        # the shortest Advent through band 47's validated reading-set. See
        # docs/sources/tonatsooyts-presentation-theotokos.md.
        if band == 46 and cs["HE"] == 0:
            band = 47
        cs["HEB"] = f"{band}:{cs['HE']}"
    if WINDOWS["HEp"][0] <= cs["HEp"] <= WINDOWS["HEp"][1]:
        cs["HEpB"] = f"{_adv_len(d.year - 1)}:{cs['HEp']}"
    cs.update(_winter_coords_raw(d))
    cs.update(_hinge_coords_raw(d))
    return cs


# --------------------------------------------------------------------------- #
# Embedded fixed-feast composites
#
# A floating feast combines with the movable slot it lands on by liturgical
# rank: it DISPLACES a dedicated saint-weekday slot (its own proper only) but
# CO-CELEBRATES with a Sunday / ferial-fast / post-feast continua slot (proper
# readings ++ that slot's readings). Saturday (a saint/vigil day) is always
# displaced. The proper blocks below are the cross-year-invariant prefix mined
# from ground truth (by a one-off probe, since retired). Only feasts whose composite
# is deterministic under this rule are listed; the Annunciation (Apr 7) and the eve
# of the Presentation (Feb 13) follow their own canons and have their own resolvers
# (_annunciation_composite, _presentation_eve_composite).
# --------------------------------------------------------------------------- #

EMBEDDED_PROPER = {
    (9, 8): ("Proverbs 31.29-31", "Isaiah 61.9",
             "St. Paul's Epistle to the Galatians 3.24-29", "Matthew 1.1-17"),
    (11, 21): ("Song of Solomon 1.2-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
               "Zechariah 2.10-13", "Malachi 3.1-2",
               "St. Paul's Second Epistle to the Corinthians 6.16-7.1",
               "Luke 1.39-56"),
    (12, 9): ("Song of Solomon 6.3-8", "Malachi 3.1-2",
              "St. Paul's Epistle to the Galatians 3.24-29", "Luke 1.39-56"),
}

# (catalog id, fallback text). Served through ``_catalog_text`` so a reviewed rename in
# dev/observance_name_review.tsv reaches these days with no edit here; the literal is only
# the thin-install default and is kept equal to the current approved_en.
_EMBEDDED_FEAST = {
    (9, 8): ("feast_of_the_birth_of_st_mary",
             "Feast of the Birth of Holy Virgin Mary from Anna"),
    (11, 21): ("presentation_of_the_holy_mother",
               "Presentation of the Holy Mother of God to the Temple"),
    (12, 9): ("feast_of_the_conception_of_st_mary",
              "Feast of the Conception of the Holy Mother of God by Anna"),
}

# Dedicated saint-weekday slots a floating feast displaces (proper only).
_REPLACE_KS = {"AdvSat", "AdvSatB", "PnSat", "PnJohn", "PnEve"}

def _embedded_composite(d, tables):
    """Readings for an embedded fixed-feast via the displace/co-celebrate rule,
    or None if its slot is not (yet) resolvable. Returns a list of refs."""
    proper = EMBEDDED_PROPER.get((d.month, d.day))
    if proper is None:
        return None
    cs = _movable_coords(d)
    # Saturday, or any dedicated winter saint-weekday slot -> feast displaces it.
    if d.weekday() == 5 or any(ks in cs for ks in _REPLACE_KS):
        return list(proper)
    # Otherwise co-celebrate: proper ++ the resolved movable slot's readings.
    slot = _movable_slot_readings(d, tables, with_band=False)
    if slot is not None:
        return list(proper) + slot
    return None


# --------------------------------------------------------------------------- #
# Annunciation (Apr 7) collision composite
#
# The Annunciation is a fixed-date feast (Apr 7) whose readings the Tonatsooyts
# prescribes by COMBINING a fixed proper with the movable Lent / Holy Week /
# Eastertide day it lands on. Source: the "Canon of the Annunciation", Tonatsooyts
# First Volume p.486 line 55 - p.487 line 41 (line ids p486.055-p487.041), checked
# line by line against the print; full record, with the rubric quoted clause by
# clause, in docs/sources/verification-verify-annunciation.md.
#
# The strict pipeline learns the cross-year-consistent buckets via the AnnE keyspace
# (civil date + Easter offset) and ships them VALIDATED for every offset observed in
# >=2 agreeing years. This composite serves every other offset, from the canon itself:
#
#   * The feast's own office (p486.065-p487.008): the seven proper readings are read
#     at the night office, and "at the Midday office the Psalm, Book and Gospel are the
#     morning's" (p487.005-006). So wherever the canon names no exception, the movable
#     day's MIDDAY readings give way to the proper.
#   * Palm Sunday, Great Thursday, Great Friday, Great Saturday, Easter (p487.009-017):
#     the proper is read first, "and then begin the day's own order" -- proper, then
#     the whole day.
#   * Lazarus Saturday, Great Monday/Tuesday/Wednesday (p487.017-028): "read the day's
#     Book and Gospel ... and then begin to keep the feast of the Annunciation ... and
#     the rest" -- the day's MORNING readings, then the proper; the day's Midday
#     readings are replaced (only Lazarus Saturday has any), its evening readings stand,
#     and are listed after the proper because the evening office follows the Midday.
#   * The Fifty Days (p487.028-041): "do likewise", but "read the day's Gospel after the
#     Annunciation's Book and Gospel", and "at Midday and in the evening the psalms,
#     Books and Gospels are of the Resurrection" -- the proper, then the whole day.
#
# Which readings of a movable day are its morning, Midday and evening ones is printed in
# the First Volume under the day itself; the flat E/EB slots do not record it, so the few
# boundaries the rule needs are stated below, each with its lines.
# --------------------------------------------------------------------------- #

_ANNUNCIATION_PROPER = (
    "Song of Solomon 1.2-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
    "Zechariah 2.10-13", "Malachi 3.1-2",
    "St. Paul's Second Epistle to the Corinthians 6.16-7.1", "Luke 1.26-38",
)

# Easter offset of Apr 7 -> combination order (canon lines as cited above):
#   day -> proper -> day : Lazarus Saturday (-8): the morning readings, the proper, then
#                   the Saturday's Midday readings by inferred rule IR-11.
#   morning -> proper -> evening : Great Mon/Tue/Wed (-6/-5/-4).
#   proper -> day : Palm Sunday (-7), Great Thu/Fri (-3/-2), Great Sat (-1), Easter (0),
#                   and all of the Fifty Days (offset >= +1).
#   proper alone  : Lenten weekdays before Lazarus Saturday (offset <= -9), whose only
#                   readings are Midday ones.
#   Sunday, proper, Sunday : the Sixth Sunday of Great Lent (-14), by inferred rule IR-5
#                   (docs/sources/inferred-rules.md): the Sunday's morning Gospel, the
#                   proper, then the Sunday's three Midday readings.
_ANN_DAY_FIRST = frozenset({-8, -6, -5, -4})
_ANN_PROPER_FIRST = frozenset({-7, -3, -2, -1, 0})

# How many readings at the head of the movable day's slot are read BEFORE its Midday
# office (the rest of the slot being its Midday readings, which the proper replaces):
#   -14  Sixth Sunday of Great Lent: the Sunday morning Gospel (p470.046-048); its
#        Midday Prophet, Apostle and Gospel follow (p470.048-056).
#    -8  Lazarus Saturday: morning Book, Apostle and Gospel (p471.007-015); its Midday
#        Book and Gospel follow (p471.021-028; the Apostle there repeats the morning's),
#        after the proper by inferred rule IR-11.
#    -6, -5, -4  Great Monday, Tuesday, Wednesday: the morning Gospel alone (p473.086-088,
#        p474.024-026, p474.054-055); "on these three days there is no ... Liturgy"
#        (p473.093-094), and the Books and second Gospel are printed under "But in the
#        evening" (p474.004-018, p474.029-046, p474.059-073).
_ANN_DAY_MORNING_LEN = {-14: 1, -8: 3, -6: 1, -5: 1, -4: 1}

# Offsets whose readings after the morning ones are EVENING readings, which stand and are
# listed after the proper -- readings are listed in the order of the offices (morning,
# Midday, evening). Lazarus Saturday's are Midday readings, kept after the proper by IR-11.
_ANN_DAY_EVENING_KEPT = frozenset({-6, -5, -4})

# How many readings at the head of the movable day's slot are morning BOOKS, read before
# the proper under "do likewise" (p487.028), the day's Gospel alone moving after it
# (p487.029-031). Only the Saturday of Easter week has any: the Beheading of the
# Forerunner's three Books and Acts (p486.018-026).
_ANN_DAY_MORNING_BOOKS = {6: 4}

# Offsets where the movable day's Midday readings are read AFTER the proper instead of
# giving way to it. Not printed: the canon has no sentence for a Lenten Sunday's readings
# (it gives the Sunday a hymn, p486.088-089). Inferred rule IR-5, adopted 2026-12-09.
_ANN_DAY_MIDDAY_KEPT = frozenset({-14})

# Offsets where the movable day's Midday readings are read AFTER the proper, by inferred
# rule IR-11 (docs/sources/inferred-rules.md; adopted, kept by default 2026-12-22): Lazarus Saturday
# (-8). The canon reads the day's Book and Gospel there (p487.017-028) and gives the
# Midday to the feast (p487.005-006), but never says the Saturday's Midday readings are
# dropped. The Lenten weekdays are the proper alone (maintainer, 2026-12-15: the Companion
# marks them "fast lifted", Etchmiadzin 2025 and sacredtradition.am read the feast alone;
# Antelias keeps the day's readings, an open question).
_ANN_DAY_MIDDAY_AFTER_PROPER = frozenset({-8})

# Offsets the canon does not fully settle (see _annunciation_is_canon_settled): -15 stays
# best-guess; -14 is served by inferred rule IR-5, Lazarus Saturday (-8) by IR-11.
_ANN_UNSETTLED = frozenset({-15, -14}) | _ANN_DAY_MIDDAY_AFTER_PROPER
_ANN_INFERRED_RULE = frozenset({-14})


def _movable_slot_entry(d, tables=None, with_band=True):
    """The validated table entry (dict with "feast"/"readings") of the movable
    ferial/Sunday slot a fixed-date feast lands on, or None. Excludes the civil/
    Annunciation keyspaces and the dedicated saint-weekday slots a feast displaces. When
    ``with_band`` is set, the leap-corrected Easter-band sub-key (EB) is tried first,
    matching the runtime precedence for the underlying paschal day."""
    if tables is None:
        tables = _TABLES
    cs = dict(_movable_coords(d))
    if with_band:
        e_off = cs.get("E")
        if e_off is not None and WINDOWS["E"][0] <= e_off <= WINDOWS["E"][1]:
            cs["EB"] = f"{_easter_band(d.year)}:{e_off}"
    for ks in _precedence_for(cs):
        if (ks in ("C", "CF", "AnnE") or ks in _REPLACE_KS or ks not in cs
                or not _easter_keys_apply(ks, d)):
            continue
        key = cs[ks]
        win = WINDOWS[ks]
        if win is not None and not (win[0] <= key <= win[1]):
            continue
        entry = tables.get(ks, {}).get(key)
        if entry:
            return entry
    return None


def _movable_slot_readings(d, tables=None, with_band=True):
    """Readings of the movable slot a fixed-date feast lands on, or None."""
    entry = _movable_slot_entry(d, tables, with_band)
    return list(entry["readings"]) if entry is not None else None


def _collision_base_observance(d, tables=None):
    """The NAME of the movable/base commemoration a fixed-date feast co-celebrates on
    ``d``: the pre-Lent cohort martyr keyed to this Easter offset, else the movable
    slot's feast string, else None. The source calendar headlines a fixed/movable
    collision day by this movable day (adding the fixed feast alongside), so the engine
    names it the same way instead of by the fixed feast alone."""
    e_off = (d - calculate_gregorian_easter(d.year)).days
    for sid, off, _may_shift, label, _reads in _PRELENT_COHORT:
        if off == e_off:
            return _catalog_text(sid, label)
    entry = _movable_slot_entry(d, tables)
    if entry is not None:
        return entry["feast"]
    if (d.month, d.day) == (2, 13):
        cycle = _cycle_saint(d, on_presentation_eve=True)
        if cycle is not None:
            return cycle[2]
    return None


# Separator between the components the source packs into one feast name (calendar-position
# label, commemoration, eve/status note). The source delimits them with <br>; the retired
# fetcher wrote that boundary into dev/reference_data/ as this string (as
# dev/fetch_translations._strip still does for the Armenian pages), so the shipped table and
# every served label carry the components already split -- the engine never has to
# re-derive the boundary. Keep in sync with dev/fetch_translations.OBSERVANCE_SEP.
#
# Defined by armenian_lectionary.observance_name, which owns the encoding; re-exported
# under the engine's own name because dev tooling and tests import it from here.
_OBSERVANCE_SEP = OBSERVANCE_SEP


# --------------------------------------------------------------------------- #
# Packed pools -- the First Volume canons the Second Volume prints several to a line
#
# The Tonats'oyts sets these out as SEPARATE canons, each with its own tone, psalm and
# propers (First Volume pp.461-462 and pp.464-465). The Second Volume then packs them onto
# however many saint weekdays the taregir leaves in the runs that carry them -- the January
# one after the Theophany octave, and the summer one after Vardavar, which draw on each
# other's overflow. That count varies by year, so packing is a property of the year, never
# of the saints.
#
# Membership is by id and enumerated from the First Volume, never inferred from text.
# Full source record: docs/sources/tonatsooyts-packed-saint-pools.md.
# --------------------------------------------------------------------------- #

_PACKED_POOLS = (
    # First Volume pp.461-462 -- inserted after the Theophany octave.
    frozenset({
        "hermit_st_anton", "hermit_sts_tryphon_barsauma", "theodosius_and_the_children",
        "cyricus_and_his_mother", "vahan_of_goghtn", "fathers_athanasius_and_cyril",
        "gregory_the_theologian", "gordius_polyeuctus_and_grigoris",
        "eugenia_the_virgin_and_family", "eugenius_macarius_valerius_candidus",
        # Andrew's own canon is at p.527, in the Assumption cycle -- but the Second
        # Volume's preface (Seventh, p.556) names him among the feasts that "frequently
        # shift and are celebrated in various and different intervals", and the source
        # does pack him into the January run (2009-01-27). Declared here on that warrant,
        # not on a First Volume page.
        "andrew_the_general_and_martyrs",
    }),
    # First Volume pp.464-465 -- the pre-Lent martyr cohort.
    frozenset({"sarkis", "atom", "mark_the_bishop_pionius", "sukiasian", "voskian",
               "ghevond"}),
)


_POOL_OF_ID = {sid: pool for pool in _PACKED_POOLS for sid in pool}


# --------------------------------------------------------------------------- #
# Packings a year-type states for itself
#
# preface Sixth licenses serving the companions a line abbreviates away, and
# _drop_owned_companions withdraws that licence where the year gave a companion its own
# day. Neither reaches a canon that never HEADS a day: it has no "own day" to detect, and
# no readings of its own to tell its occurrences apart.
#
# gordius_polyeuctus_and_grigoris is the one such canon, and the book packs it in BOTH
# directions depending on the year-type -- with Vahan on p.558 (taregir Ա) and p.587
# (Ծ), with Cyricus on pp.574 (Ը), 582 (Լ), 592 (Ձ) and 597 (Ճ). So which head absorbs it
# is stated data, not a rule, and it is stated here rather than derived.
#
# Ծ is the section whose printed Easter is April 4, so its civil dates carry the same
# weekday grid as a Gregorian April-4 year -- 2010 and 2021, the only two in range:
#
#   p.586, January:  "21. Thursday. Of Cyriacus and Julitta."          <- no Gordius
#   p.587, August:   "2. Monday. Vahan of Goghtn, Gordius, Polyeuctus, and Grigoris."
#
# sacredtradition.am prints exactly that on all four days. The January run is cut at
# "24. Sunday ... Barekendan of the Catechumens" after four canons, and p.587 resumes the
# rest after Vardavar -- "celebrate the feasts written below, which are after the Octave
# of the Theophany" -- which is where this canon goes in those years.
#
# Keyed by Gregorian Easter (the year-type) and the HEAD canon's id, so it withdraws a
# packing from one head without touching the same canon under another. See docs 7b.
# --------------------------------------------------------------------------- #

_PACKING_OVERRIDES = {
    ("04-04", "cyricus_and_his_mother"): frozenset({"gordius_polyeuctus_and_grigoris"}),
    # Ē (p.571): "27. Tuesday. Cyriacus and Julitta." -- no Gordius -- and separately
    # "29. Thursday. Vahan of Goghtn, and Gordius, Polyeuctus, and Gregory." The stored
    # cyricus_and_his_mother label (built modally across coordinates) packs Gordius with
    # Cyricus by default; this year-type's own page says it belongs with Vahan instead.
    # Vahan's own stored label has no way to gain Gordius without a schema change to the
    # second-volume-cycle tier (one id per date; docs 7), so withdrawing it here leaves an
    # omission of the same documented, already-accepted shape as 2008-07-28 (docs 7) --
    # not a wrong attribution, which is what shipped before this override.
    ("03-28", "cyricus_and_his_mother"): frozenset({"gordius_polyeuctus_and_grigoris"}),
}


def packed_pool(sid):
    """The First Volume pool ``sid`` belongs to, or ``None`` (including for ``None``).

    Public because dev/observance_ids resolves the same membership from TEXT for the
    discrepancy reports, and a second copy of the pools would drift from this one.
    """
    return _POOL_OF_ID.get(sid)


# --------------------------------------------------------------------------- #
# Calendar-POSITION labels
#
# The source heads most days with a position label -- "Fourth Sunday after Nativity",
# "Third day of Advent", "Twelfth day of Great Lent" -- counted from a governing feast.
# The count depends on the CIVIL YEAR, so it cannot be stored in the validated table,
# whose keys are liturgical coordinates shared by many years: doing so asserted the modal
# year's ordinal for every year and shipped a wrong label on 34 days across 2001-2026
# (dev/build_table.unanimous_feast now drops those; see
# dev/observance_discrepancy_report.py). The label is regenerated here instead, per date,
# where the year is known.
#
# Each family's counting rule was derived from the ground-truth cache and verified against
# every occurrence in it (dev/verify_position_labels.py). Families whose rule is not exact
# on every occurrence are deliberately ABSENT: an omitted label is incomplete, a wrong one
# is wrong, and only the latter reaches bahk as bad data.
# --------------------------------------------------------------------------- #

_ORDINAL_WORDS = (
    "First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth",
    "Tenth", "Eleventh", "Twelfth", "Thirteenth", "Fourteenth", "Fifteenth", "Sixteenth",
    "Seventeenth", "Eighteenth", "Nineteenth", "Twentieth", "Twenty First", "Twenty Second",
    "Twenty Third", "Twenty Fourth", "Twenty Fifth", "Twenty Sixth", "Twenty Seventh",
    "Twenty Eighth", "Twenty Ninth", "Thirtieth", "Thirty First", "Thirty Second",
    "Thirty Third", "Thirty Fourth", "Thirty Fifth", "Thirty Sixth", "Thirty Seventh",
    "Thirty Eighth", "Thirty Ninth", "Fortieth", "Forty First", "Forty Second",
    "Forty Third", "Forty Fourth", "Forty Fifth", "Forty Sixth", "Forty Seventh",
    "Forty Eighth", "Forty Ninth", "Fiftieth",
)

_MON_TO_FRI = (0, 1, 2, 3, 4)
_MON_TO_SAT = (0, 1, 2, 3, 4, 5)
_SUN = (6,)
_ANY = None          # unbounded end of a family's offset window

# Recognizes a component as a calendar-position label, so a stored one is not duplicated
# by the regenerated one. Mirrors dev/observance_names.is_position (dev tooling cannot be
# imported at runtime); the ordinal words are this module's own _ORDINAL_WORDS.
_POSITION_COMPONENT_RE = re.compile(
    r"^(?:" + "|".join(_ORDINAL_WORDS) + r")\s+(?:day of|Sunday)\b"
    r"|^(?:Fast|Feast) day$|^(?:Wednesday|Friday) Fast$", re.IGNORECASE)


def _theophany_closing(d: datetime.date) -> datetime.date:
    """The Theophany (Jan 6) that CLOSES the Advent/Fast-of-Nativity arc containing ``d``.

    Advent runs Nov -> Jan 6, so a January day belongs to the arc that began the previous
    civil year and a December day to the one closing next January.
    """
    return datetime.date(d.year if d.month < 6 else d.year + 1, 1, 6)


def _heesnak_governing(d: datetime.date) -> datetime.date:
    """The Heesnak Sunday (Advent start) governing ``d`` -- this year's if ``d`` is past
    it, else last year's, so Jan 1-5 counts from the Advent it is still inside."""
    he = sunday_closest_to(d.year, 11, 18)
    return he if d > he else sunday_closest_to(d.year - 1, 11, 18)


def _count_sundays_after(anchor: datetime.date, d: datetime.date) -> int:
    """Number of Sundays in (anchor, d]."""
    return sum(1 for k in range(1, (d - anchor).days + 1)
               if (anchor + datetime.timedelta(days=k)).weekday() == 6)


# Anchor accessors, by the key used in _POSITION_FAMILIES.
# ``{position template: {ordinal: observance id}}`` -- the position half of "ids are
# stated, not derived" (CLAUDE.md).
#
# An eve declares its id inside its family tuple, because an eve is one observance. A
# position family is not: it renders one observance PER ORDINAL ("First day of Great Lent",
# "Second day of ...", each its own catalog row), so the id belongs to the (family, ordinal)
# pair and is stated here instead.
#
# Keyed on the TEMPLATE rather than on the rendered text. The two pick out the same
# observance -- template plus ordinal IS the rendered text, and no two observances share an
# English text (build_observance_catalog enforces it) -- but the template belongs to
# engine.py and a rename does not move it, while the served text is exactly what a rename
# moves. That is the whole difference: a served-text key stops matching the moment someone
# edits dev/observance_name_review.tsv, which is the defect this table exists to close.
#
# Three templates are shared by two families each ("{ord} Sunday of the Assumption",
# "{ord} Sunday after Pentecost", "Fast day"); they render identical text, so they name the
# same observance and one entry serves both.
#
# Editing a template IS a change to which observance the family names, so it must be made
# here too. tests/test_rename_reaches_the_served_name.py fails, naming the uncovered label,
# rather than letting a template edit silently strand a rename.
_POSITION_IDS = {
    '{ord} Sunday of Great Lent: Sunday of the Expulsion': {2: 'second_sunday_of_great_lent'},
    '{ord} Sunday of Great Lent: Sunday of the Prodigal Son': {3: 'third_sunday_of_great_lent'},
    '{ord} Sunday of Great Lent: Sunday of the Steward': {4: 'fourth_sunday_of_great_lent'},
    '{ord} day of Great Lent (Median day)': {24: 'twenty_fourth_day_of_great_lent'},
    '{ord} Sunday of Great Lent: Sunday of the Judge': {5: 'fifth_sunday_of_great_lent'},
    '{ord} Sunday of Great Lent: Sunday of the Advent': {6: 'sixth_sunday_of_great_lent'},
    '{ord} day of Great Lent': {
        1: 'first_day_of_great_lent', 2: 'second_day_of_great_lent',
        3: 'third_day_of_great_lent', 4: 'fourth_day_of_great_lent',
        5: 'fifth_day_of_great_lent', 6: 'sixth_day_of_great_lent',
        8: 'eighth_day_of_great_lent', 9: 'ninth_day_of_great_lent',
        10: 'tenth_day_of_great_lent', 11: 'eleventh_day_of_great_lent',
        12: 'twelfth_day_of_great_lent', 13: 'thirteenth_day_of_great_lent',
        15: 'fifteenth_day_of_great_lent', 16: 'sixteenth_day_of_great_lent',
        17: 'seventeenth_day_of_great_lent', 18: 'eighteenth_day_of_great_lent',
        19: 'nineteenth_day_of_great_lent', 20: 'twentieth_day_of_great_lent',
        22: 'twenty_second_day_of_great_lent', 23: 'twenty_third_day_of_great_lent',
        25: 'twenty_fifth_day_of_great_lent', 26: 'twenty_sixth_day_of_great_lent',
        27: 'twenty_seventh_day_of_great_lent', 29: 'twenty_ninth_day_of_great_lent',
        30: 'thirtieth_day_of_great_lent', 31: 'thirty_first_day_of_great_lent',
        32: 'thirty_second_day_of_great_lent', 33: 'thirty_third_day_of_great_lent',
        34: 'thirty_fourth_day_of_great_lent', 36: 'thirty_sixth_day_of_great_lent',
        37: 'thirty_seventh_day_of_great_lent', 38: 'thirty_eighth_day_of_great_lent',
        39: 'thirty_ninth_day_of_great_lent', 40: 'fortieth_day_of_great_lent',
    },
    '{ord} day of the Fast of the Catechumens (Arachavorats)': {
        1: 'catechumens_fast_day_1', 2: 'catechumens_fast_day_2', 3: 'catechumens_fast_day_3',
        4: 'catechumens_fast_day_4', 5: 'catechumens_fast_day_5',
    },
    '{ord} day of Easter': {
        2: 'second_day_of_easter', 3: 'third_day_of_easter', 4: 'fourth_day_of_easter',
        5: 'fifth_day_of_easter', 6: 'sixth_day_of_easter', 7: 'seventh_day_of_easter',
    },
    '{ord} Sunday of Eastertide: Sunday of the World Church (Green Sunday)': {
        3: 'third_sunday_of_eastertide',
    },
    '{ord} Sunday of Eastertide (Red Sunday)': {4: 'fourth_sunday_red_sunday'},
    '{ord} Sunday of Eastertide': {5: 'fifth_sunday_of_eastertide', 6: 'sixth_sunday_of_eastertide'},
    '{ord} Sunday of Eastertide (Second Palm Sunday)': {7: 'seventh_sunday_of_eastertide'},
    '{ord} day of Eastertide': {
        9: 'ninth_day_of_eastertide', 10: 'tenth_day_of_eastertide',
        11: 'eleventh_day_of_eastertide', 12: 'twelfth_day_of_eastertide',
        13: 'thirteenth_day_of_eastertide', 14: 'fourteenth_day_of_eastertide',
        16: 'sixteenth_day_of_eastertide', 17: 'seventeenth_day_of_eastertide',
        18: 'eighteenth_day_of_eastertide', 19: 'nineteenth_day_of_eastertide',
        20: 'twentieth_day_of_eastertide', 21: 'twenty_first_day_of_eastertide',
        23: 'twenty_third_day_of_eastertide', 24: 'twenty_fourth_day_of_eastertide', 25: 'twenty_fifth_day_of_eastertide',
        26: 'twenty_sixth_day_of_eastertide', 27: 'twenty_seventh_day_of_eastertide', 28: 'twenty_eighth_day_of_eastertide',
        30: 'thirtieth_day_of_eastertide', 31: 'thirty_first_day_of_eastertide',
        32: 'thirty_second_day_of_eastertide', 33: 'thirty_third_day_of_eastertide', 34: 'thirty_fourth_day_of_eastertide',
        35: 'thirty_fifth_day_of_eastertide', 37: 'thirty_seventh_day_of_eastertide', 38: 'thirty_eighth_day_of_eastertide',
        39: 'thirty_ninth_day_of_eastertide', 40: 'fortieth_day_of_eastertide', 41: 'forty_first_day_of_eastertide',
        42: 'forty_second_day_of_eastertide', 44: 'forty_fourth_day_of_eastertide', 45: 'forty_fifth_day_of_eastertide',
        46: 'forty_sixth_day_of_eastertide', 47: 'forty_seventh_day_of_eastertide', 48: 'forty_eighth_day_of_eastertide',
        49: 'forty_ninth_day_of_eastertide',
    },
    '{ord} day of Pentecost (Fast of the Prophet Elijah)': {
        2: 'second_day_of_pentecost', 3: 'third_day_of_pentecost',
        4: 'fourth_day_of_pentecost', 5: 'fifth_day_of_pentecost', 6: 'sixth_day_of_pentecost',
    },
    '{ord} day of the Fast of Nativity': {
        1: 'nativity_fast_day_1', 2: 'nativity_fast_day_2', 3: 'nativity_fast_day_3',
        4: 'nativity_fast_day_4', 5: 'nativity_fast_day_5', 6: 'nativity_fast_day_6',
    },
    '{ord} day of Nativity': {
        2: 'second_day_of_nativity', 3: 'third_day_of_nativity', 4: 'fourth_day_of_nativity',
        5: 'fifth_day_of_nativity', 6: 'sixth_day_of_nativity', 7: 'seventh_day_of_nativity',
        8: 'eighth_day_of_nativity',
    },
    '{ord} Sunday after Nativity': {
        1: 'first_sunday_after_nativity', 2: 'second_sunday_after_nativity',
        3: 'third_sunday_after_nativity', 4: 'fourth_sunday_after_nativity',
        5: 'fifth_sunday_after_nativity', 6: 'sixth_sunday_after_nativity',
        7: 'seventh_sunday_after_nativity',
    },
    '{ord} day of the Fast of Advent': {
        1: 'advent_fast_day_1', 2: 'advent_fast_day_2', 3: 'advent_fast_day_3',
        4: 'advent_fast_day_4', 5: 'advent_fast_day_5',
    },
    '{ord} Sunday of Advent': {
        1: 'first_sunday_of_advent', 2: 'second_sunday_of_advent', 3: 'third_sunday_of_advent',
        4: 'fourth_sunday_of_advent', 5: 'fifth_sunday_of_advent', 6: 'sixth_sunday_of_advent',
        7: 'seventh_sunday_of_advent',
    },
    '{ord} day of the Fast of the Holy Cross': {
        1: 'holy_cross_fast_day_1', 2: 'holy_cross_fast_day_2', 3: 'holy_cross_fast_day_3',
        4: 'holy_cross_fast_day_4', 5: 'holy_cross_fast_day_5',
    },
    '{ord} day of the Fast of the Holy Cross of Varag': {
        1: 'cross_varag_fast_day_1', 2: 'cross_varag_fast_day_2', 3: 'cross_varag_fast_day_3',
        4: 'cross_varag_fast_day_4', 5: 'cross_varag_fast_day_5',
    },
    '{ord} Sunday of the Holy Cross': {
        2: 'second_sunday_of_the_holy_cross', 3: 'third_sunday_of_the_holy_cross',
        4: 'fourth_sunday_of_the_holy_cross', 5: 'fifth_sunday_of_the_holy_cross',
        6: 'sixth_sunday_of_the_holy_cross', 7: 'seventh_sunday_of_the_holy_cross',
        8: 'eighth_sunday_of_the_holy_cross', 9: 'ninth_sunday_of_the_holy_cross',
        10: 'tenth_sunday_of_the_holy_cross', 11: 'eleventh_sunday_of_the_holy_cross',
    },
    '{ord} day of the Fast of the Assumption of the Holy Mother of God': {
        1: 'assumption_fast_day_1', 2: 'assumption_fast_day_2', 3: 'assumption_fast_day_3',
        4: 'assumption_fast_day_4', 5: 'assumption_fast_day_5',
    },
    '{ord} day of the Assumption of the Holy Mother of God': {
        2: 'second_day_of_assumption', 3: 'third_day_of_assumption',
        4: 'fourth_day_of_assumption', 5: 'fifth_day_of_assumption',
        6: 'sixth_day_of_assumption', 7: 'seventh_day_of_assumption',
        9: 'ninth_day_of_assumption',
    },
    '{ord} Sunday of the Assumption of the Holy Mother of God': {
        2: 'second_sunday_of_the_assumption', 3: 'third_sunday_of_the_assumption',
        4: 'fourth_sunday_of_the_assumption', 5: 'fifth_sunday_of_the_assumption',
    },
    '{ord} day of the Fast of the Transfiguration': {
        1: 'transfiguration_fast_day_1', 2: 'transfiguration_fast_day_2',
        3: 'transfiguration_fast_day_3', 4: 'transfiguration_fast_day_4',
        5: 'transfiguration_fast_day_5',
    },
    '{ord} day of the Transfiguration': {
        2: 'second_day_of_transfiguration', 3: 'third_day_of_transfiguration',
    },
    '{ord} Sunday of the Transfiguration': {
        2: 'second_sunday_of_the_transfiguration', 3: 'third_sunday_of_the_transfiguration',
        4: 'fourth_sunday_of_the_transfiguration', 5: 'fifth_sunday_of_the_transfiguration',
        6: 'sixth_sunday_of_the_transfiguration', 7: 'seventh_sunday_of_the_transfiguration',
    },
    '{ord} Sunday after Pentecost': {
        1: 'first_sunday_after_pentecost', 2: 'second_sunday_after_pentecost',
        3: 'third_sunday_after_pentecost', 4: 'fourth_sunday_after_pentecost',
        5: 'fifth_sunday_after_pentecost', 6: 'sixth_sunday_after_pentecost',
    },
    '{ord} day of the Fast of St. Gregory the Illuminator': {
        1: 'illuminator_fast_day_1', 2: 'illuminator_fast_day_2', 3: 'illuminator_fast_day_3',
        4: 'illuminator_fast_day_4', 5: 'illuminator_fast_day_5',
    },
    '{ord} day of the Fast of St. James the Bishop of Nisibis': {
        1: 'james_nisibis_fast_day_1', 2: 'james_nisibis_fast_day_2', 3: 'james_nisibis_fast_day_3',
        4: 'james_nisibis_fast_day_4', 5: 'james_nisibis_fast_day_5',
    },
    'Fast day': {None: 'fast_day'},
    'Wednesday Fast': {None: 'wednesday_fast'},
    'Friday Fast': {None: 'friday_fast'},
}


_POSITION_ANCHORS = {
    "E":   lambda d: calculate_gregorian_easter(d.year),
    "PE":  lambda d: calculate_gregorian_easter(d.year) + datetime.timedelta(days=49),
    "TR":  lambda d: calculate_gregorian_easter(d.year) + datetime.timedelta(days=98),
    "AS":  lambda d: sunday_closest_to(d.year, 8, 15),
    "EX":  lambda d: sunday_closest_to(d.year, 9, 14),
    "TH":  lambda d: datetime.date(d.year, 1, 6),
    "THn": _theophany_closing,
    "HE":  _heesnak_governing,
}

# (anchor, day-offset window inclusive, allowed weekdays, what to count, ordinal
#  adjustment, label template[, (month, day) civil-date guard]). "days" counts days since
# the anchor, "sundays" counts Sundays since it; the adjustment maps that raw count onto
# the ordinal the source prints. The optional civil-date guard restricts a family to one
# calendar date, for the handful the source words differently there.
#
# Ordered: the first family whose window and weekday match wins, so the more specific
# entries (the named Lenten/Eastertide Sundays, the octaves) precede the broad seasonal
# ones, and the later anchors precede the earlier ones where their tails overlap -- a
# Sunday in September is "after the Holy Cross", not still "after Transfiguration".
_POSITION_FAMILIES = (
    # -- Great Lent: the named Sundays outrank the plain day count --------------
    ("E", (-42, -42), _SUN, "sundays", 2, "{ord} Sunday of Great Lent: Sunday of the Expulsion"),
    ("E", (-35, -35), _SUN, "sundays", 3, "{ord} Sunday of Great Lent: Sunday of the Prodigal Son"),
    ("E", (-28, -28), _SUN, "sundays", 4, "{ord} Sunday of Great Lent: Sunday of the Steward"),
    ("E", (-25, -25), (2,), "days", 49, "{ord} day of Great Lent (Median day)"),
    ("E", (-21, -21), _SUN, "sundays", 5, "{ord} Sunday of Great Lent: Sunday of the Judge"),
    ("E", (-14, -14), _SUN, "sundays", 6, "{ord} Sunday of Great Lent: Sunday of the Advent"),
    # The day count stops at the Fortieth day, the Friday at Easter-9. Lazarus Saturday
    # (-8) is outside the Forty Days in the 1915 Tonats'oyts: it resumes the Hangstean
    # sharakan the fast omits (p470.090-p471.002, against p466.042-043), and the Second
    # Volume names it "Lazarus's resurrection" (p610.059), not by a day number. The source
    # prints "Forty First day of Great Lent" there; the engine does not serve it, from this
    # rule or from the table (_UNSERVED_POSITION_LABELS). Issue #82, docs section 5.
    ("E", (-48, -9), None, "days", 49, "{ord} day of Great Lent"),
    ("E", (-69, -65), _MON_TO_FRI, "days", 70,
     "{ord} day of the Fast of the Catechumens (Arachavorats)"),
    # -- Easter and Eastertide -------------------------------------------------
    ("E", (1, 6), _MON_TO_SAT, "days", 1, "{ord} day of Easter"),
    ("E", (14, 14), _SUN, "sundays", 1,
     "{ord} Sunday of Eastertide: Sunday of the World Church (Green Sunday)"),
    ("E", (21, 21), _SUN, "sundays", 1, "{ord} Sunday of Eastertide (Red Sunday)"),
    ("E", (28, 28), _SUN, "sundays", 1, "{ord} Sunday of Eastertide"),
    ("E", (35, 35), _SUN, "sundays", 1, "{ord} Sunday of Eastertide"),
    ("E", (42, 42), _SUN, "sundays", 1, "{ord} Sunday of Eastertide (Second Palm Sunday)"),
    ("E", (8, 48), _MON_TO_SAT, "days", 1, "{ord} day of Eastertide"),
    # The five weekdays after Pentecost are the Fast of Prophet Elijah -- marked "-- Fast
    # day" on all five in the source, and NOT on the Saturday that follows ("Seventh day of
    # Pentecost", bare, every sampled year), so the fast is Mon-Fri only. The source counts
    # the five "Nth day of Pentecost" in both languages -- true, but it does not say which
    # fast the reader is in, while the source's OWN eve on Pentecost itself does ("Eve of
    # Fast of Prophet Elijah", _EVE_FAMILIES below). Unlike the Illuminator and Nisibis
    # fasts (whose own day-by-day text is a bare, generic "Fast day"/"Պահք" with nothing to
    # preserve), Elijah's source states a real count -- so the rename keeps it rather than
    # replacing it, parenthesizing the more specific name instead: "Second day of Pentecost
    # (Fast of the Prophet Elijah)". Same ordinal as before; the catalog ids are unchanged,
    # since this is the same observance under a more specific name. See
    # docs/observance-name-corrections.md section 6b.
    ("PE", (1, 5), _MON_TO_FRI, "days", 1,
     "{ord} day of Pentecost (Fast of the Prophet Elijah)"),
    # -- Winter first: the Nativity arc outranks the autumn anchors it overlaps.
    # Jan 6-13 is the Nativity octave, not the tail of Advent; and once Heesnak has
    # passed, a Sunday is "of Advent", not still "after the Holy Cross".
    # A Sunday inside the Fast of Nativity (Dec 30 - Jan 5) keeps its Advent Sunday
    # number; only the weekdays are counted as days of the fast.
    ("THn", (-7, -2), _MON_TO_SAT, "days", 8, "{ord} day of the Fast of Nativity"),
    ("TH", (1, 7), None, "days", 1, "{ord} day of Nativity"),
    # Upper bound 54: the Sunday at Easter-56 is February 28 when Easter is April 25
    # (TH 53; 1943, 2038) and February 29 in a leap year of that type (TH 54). The
    # Second Volume counts it with the rest (section Փ, p636.024, the "middle" Sunday).
    ("TH", (8, 54), _SUN, "sundays", -1, "{ord} Sunday after Nativity"),
    # On the Presentation of the Theotokos (Nov 21) the source drops "the Fast of" and
    # writes plainly "Nth day of Advent" -- the same count, a different wording, on that
    # civil date only (19 occurrences, no counter-example), over the same Armenian. It is
    # served as the fast's day like every other: the source's wording folds into the
    # fast's own rows (dev/observance_name_review.tsv), and the ids first_day_of_advent ...
    # fifth_day_of_advent it had until 3.0.0 are merged into advent_fast_day_1 ... _5.
    ("HE", (1, 5), _MON_TO_FRI, "days", 0, "{ord} day of the Fast of Advent"),
    ("HE", (7, 49), _SUN, "sundays", 0, "{ord} Sunday of Advent"),
    # -- Transfiguration / Assumption / Exaltation (latest anchor first) --------
    ("EX", (-6, -2), _MON_TO_FRI, "days", 7, "{ord} day of the Fast of the Holy Cross"),
    # The five weekdays after the Sunday at EX+7 are the Fast of the Holy Cross of Varag.
    # The source names that fast on its OWN eve -- _EVE_FAMILIES' ("EX", 7, "Eve of Fast of
    # the Holy Cross of Varag") -- and then heads all five days it opens with a bare "Fast
    # day" (and a bare "Պահք"), the only fast eve in the file whose days it leaves unnamed.
    # Named to agree with that eve, the same §6b disambiguation applied to Nisibis and the
    # Fast of Prophet Elijah. Two of these five are a Wed and a Fri, so without this family
    # they fall through to the weekly split below and are served as the ORDINARY weekly
    # fast -- a day of a named fast, labelled as the thing it is not.
    ("EX", (8, 12), _MON_TO_FRI, "days", -7,
     "{ord} day of the Fast of the Holy Cross of Varag"),
    ("EX", (7, 70), _SUN, "sundays", 1, "{ord} Sunday of the Holy Cross"),
    ("AS", (-6, -2), _MON_TO_FRI, "days", 7,
     "{ord} day of the Fast of the Assumption of the Holy Mother of God"),
    ("AS", (1, 6), _MON_TO_SAT, "days", 1, "{ord} day of the Assumption of the Holy Mother of God"),
    ("AS", (8, 8), (0,), "days", 1, "{ord} day of the Assumption of the Holy Mother of God"),
    # The source keeps the article on the 1st and 4th Sundays of the Assumption and drops
    # it on the 2nd and 3rd. Normalized to keep it everywhere, for consistency with the
    # rest of the family (the Fast of the Assumption, Nth day of the Assumption).
    ("AS", (7, 7), _SUN, "sundays", 1, "{ord} Sunday of the Assumption of the Holy Mother of God"),
    ("AS", (14, 21), _SUN, "sundays", 1,
     "{ord} Sunday of the Assumption of the Holy Mother of God"),
    ("AS", (28, 28), _SUN, "sundays", 1,
     "{ord} Sunday of the Assumption of the Holy Mother of God"),
    ("TR", (-6, -2), _MON_TO_FRI, "days", 7, "{ord} day of the Fast of the Transfiguration"),
    ("TR", (1, 2), (0, 1), "days", 1, "{ord} day of the Transfiguration"),
    ("TR", (7, 42), _SUN, "sundays", 1, "{ord} Sunday of the Transfiguration"),
    # The ENGLISH source has no "First Sunday after Pentecost" -- Pentecost+7 reads "Second
    # Sunday after Pentecost", identical to Pentecost+14's own text -- but the Armenian
    # numbers them Ա/Բ/Գ... (First/Second/Third), never repeating a number: the source
    # states the same fact twice and disagrees with itself, the section-1 pattern applied
    # to a position label (docs/observance-name-corrections.md). Floors at 1, not 2;
    # tables 2001-2026 confirm English's own count is Second/Second/Third/Fourth/Fifth/
    # Sixth for weeks 1-6, i.e. exact once week 1 is corrected to First -- not the
    # year-to-year drift this family used to be described as having.
    ("PE", (7, 7), _SUN, "sundays", 0, "{ord} Sunday after Pentecost"),
    ("PE", (14, 42), _SUN, "sundays", 0, "{ord} Sunday after Pentecost"),
    # The Fast of St. Gregory the Illuminator, opening the day after its Sunday eve
    # (Pentecost+21) and closing before the Discovery of the Relics on the Saturday. The
    # source prints only "Fast day" here in English while naming the ordinal in Armenian;
    # source_corrections.named_fast_label registers the repair, and this family
    # regenerates the same label so the stored and overlaid values agree.
    ("PE", (22, 26), _MON_TO_FRI, "days", -21,
     "{ord} day of the Fast of St. Gregory the Illuminator"),
    # The Fast of St. James the bishop of Nisibis: five weekdays in the middle of Advent,
    # opening the day after its Sunday eve (Heesnak+21) and closing before the saint's own
    # commemoration on the Saturday (+27) -- the same shape as the Illuminator fast above.
    # The source prints only "Fast day" here in EITHER language (unlike the Illuminator,
    # where Armenian already counted the days); source_corrections.named_fast_label /
    # named_fast_label_hy register the repair from the source's own eve. Placed here,
    # before the Dec-9 civil-date entry below: Dec 9 falls inside this window in 12 of the
    # 27 supported years, and letting the Dec-9 marker win there would punch a hole in the
    # fast's ordinal ("First, Second, --, Fourth, Fifth"). See
    # docs/observance-name-corrections.md section 6b.
    ("HE", (22, 26), _MON_TO_FRI, "days", -21,
     "{ord} day of the Fast of St. James the Bishop of Nisibis"),
    # -- Ordinary-time fast days (terminal fallthrough) -------------------------
    # A Wed/Fri no season above has claimed is simply a fast day. Verified exact on every
    # such day in the ground truth (1553/1553). Counter ``None`` = a fixed label, no ordinal.
    #
    # The Conception of the Theotokos (Dec 9) carries the source's marker on Mon/Tue/Wed/Fri
    # and none on Thu/Sat (16 of 16 either way; Sunday is an Advent Sunday, claimed above).
    # The source prints it "Feast day", its own typo for "Fast day" (folded in
    # source_corrections.POSITION_LABEL_FIXES; docs/observance-name-corrections.md section
    # 1). A Monday, Tuesday or Wednesday Dec 9 always falls inside the Fast of St. James the
    # bishop of Nisibis (Heesnak+22..+24), claimed above. A Friday Dec 9 (Heesnak+19) reaches
    # the weekly split below, and the feast lifts the weekly fast there (IR-25,
    # :func:`_weekly_fast_lifted`).
    # Holy Week's own Wed/Fri keep the bare marker rather than the weekday split below.
    # Great Wednesday and Great Friday are not the weekly fast -- they are inside Holy
    # Week, which the source marks on every one of its days, Sunday through Saturday. The
    # split says "this is the weekly Wednesday fast", which would be false here.
    ("E", (-6, -1), (2, 4), None, 0, "Fast day"),
    # A Wed/Fri no season above has claimed IS the weekly fast, and now says which day of
    # it. The source draws no distinction -- one string, both weekdays, in both languages --
    # so unlike every other label in this file the wording comes from the calendar alone
    # rather than from something the source says elsewhere. Registered as a section 6
    # disambiguation in source_corrections.weekly_fast_label / weekly_fast_label_hy; see
    # docs/observance-name-corrections.md.
    ("E", (_ANY, _ANY), (2,), None, 0, "Wednesday Fast"),
    ("E", (_ANY, _ANY), (4,), None, 0, "Friday Fast"),
)


def _position_anchor_days(year: int) -> set:
    """Days that head their own season and therefore carry NO position label.

    The source never counts a governing feast as a position within some other season: the
    Assumption Sunday is "ASSUMPTION OF THE HOLY MOTHER OF GOD", not "Fourth Sunday after
    Transfiguration", even though it sits inside that count. Same for Exaltation inside the
    after-Assumption count, and Theophany and its eve inside Advent.

    Two season-opening days are deliberately NOT here, because the source does keep
    counting them in the season they close (verified 26/26 years each):
    Heesnak is "Tenth Sunday after the Holy Cross", and the eve of the Fast of Catechumens
    (Easter-70) is an "Nth Sunday after Nativity".
    """
    e = calculate_gregorian_easter(year)
    return {
        e,                                        # Easter
        e + datetime.timedelta(days=49),          # Pentecost
        e + datetime.timedelta(days=98),          # Transfiguration (Vardavar)
        e - datetime.timedelta(days=49),          # Eve of Great Lent
        sunday_closest_to(year, 8, 15),           # Assumption
        sunday_closest_to(year, 9, 14),           # Exaltation of the Cross
        datetime.date(year, 1, 6),                # Theophany / Nativity
        datetime.date(year, 1, 5),                # Eve of the Nativity and Theophany
    }


def _position_id_label_and_coordinate(d: datetime.date):
    """``(observance id, text, (akey, offset))`` for ``d``'s calendar-position label, or
    ``(None, None, None)`` where no verified rule applies. Shared by
    :func:`_position_label` (text only), :func:`_position_coordinate` (the coordinate) and
    :func:`_position_observance_id` (the id), so the family-matching loop exists in exactly
    one place.

    The id comes from :data:`_POSITION_IDS`, keyed on the family's template and the ordinal
    just computed -- stated data, not a lookup of the text this returns.

    ``(akey, offset)`` is the position family's own anchor key and day-offset -- a second,
    calendar-only identity for the SAME observance that ``text`` names, useful when there
    is no readings-based one available (see :func:`_position_coordinate`'s docstring).
    """
    if d in _position_anchor_days(d.year):
        return None, None, None
    for family in _POSITION_FAMILIES:
        akey, (lo, hi), weekdays, counter, adjust, template = family[:6]
        civil = family[6] if len(family) > 6 else None    # optional (month, day) guard
        if civil is not None and (d.month, d.day) != civil:
            continue
        if weekdays is not None and d.weekday() not in weekdays:
            continue
        anchor = _POSITION_ANCHORS[akey](d)
        offset = (d - anchor).days
        if (lo is not None and offset < lo) or (hi is not None and offset > hi):
            continue
        by_ordinal = _POSITION_IDS.get(template, {})
        if template in _WEEKLY_FAST_TEMPLATES and _weekly_fast_lifted(d):
            return None, None, None
        if counter is None:                  # fixed label, no ordinal to compute
            return by_ordinal.get(None), template, (akey, offset)
        raw = offset if counter == "days" else _count_sundays_after(anchor, d)
        n = raw + adjust
        if not 1 <= n <= len(_ORDINAL_WORDS):
            return None, None, None
        return (by_ordinal.get(n), template.format(ord=_ORDINAL_WORDS[n - 1]),
                (akey, offset))
    return None, None, None


# The weekly fast lifted by a feast (inferred rule IR-25, docs/sources/inferred-rules.md)
#
# The print gives no decision on a great feast that falls on an ordinary Wednesday or
# Friday, outside Great Lent, Holy Week and the named fast weeks (where the fast stands, even
# for a feast of the Lord: «պահք են անլուծանելի», p464.003-008, p504.040-043; p463.073-075).
# The engine follows Etchmiadzin, whose Օրացոյց lifts the weekly fast on every such day it
# prints (2013-2025), as the Companion does: the Presentation of the Lord (Feb 14), the Birth
# of the Holy Mother of God (Sept 8), her Conception (Dec 9), and the Exaltation's Feast of
# the Holy Church (its Wednesday) and Feast of the Holy Cross (its Friday). Antelias,
# Constantinople 2021 and sacredtradition.am keep the fast. The day's readings do not change;
# only the weekly fast is not served. A saint's day never lifts a fast.
_WEEKLY_FAST_TEMPLATES = ("Wednesday Fast", "Friday Fast")
_WEEKLY_FAST_LIFTING_DATES = ((2, 14), (9, 8), (12, 9))
_WEEKLY_FAST_LIFTING_EXALTATION_DAYS = (3, 5)     # its Wednesday and Friday


def _weekly_fast_lifted(d: datetime.date) -> bool:
    """True on a weekly-fast Wednesday or Friday that a feast lifts (IR-25). Asked only
    where the weekly split would fire, so only outside every season and named fast."""
    if (d.month, d.day) in _WEEKLY_FAST_LIFTING_DATES:
        return True
    return ((d - sunday_closest_to(d.year, 9, 14)).days
            in _WEEKLY_FAST_LIFTING_EXALTATION_DAYS)


def _position_label(d: datetime.date):
    """The source's calendar-position label for ``d``, or ``None`` where no verified rule
    applies (an ordinary-time saint weekday, a season-heading feast, or a family whose
    counting rule is not exact on every occurrence in the ground truth).

    ``None`` is a normal, safe answer: the day is then named by its commemoration alone.

    Always the literal, un-overridden template text -- a caller that wants a catalogued
    rename applied resolves it separately via :func:`_resolve_generated_text`, passing
    ``d``'s ``ReadingsList``. Keeping this function pure and readings-independent is what
    lets :func:`_apply_position_label` tell "no override exists" apart from "the override
    happens to equal the default", which matters because a stored, validated table entry
    is trusted verbatim in the first case and must not be, in the second.
    """
    return _position_id_label_and_coordinate(d)[1]


def _position_coordinate(d: datetime.date):
    """``(akey, offset)`` for ``d``'s calendar-position label, or ``None``.

    A fallback identity for observances :func:`_resolve_generated_text` cannot key by
    readings at all: some days in the ferial track of the Fast of the Catechumens carry NO
    scripture (an aliturgical day, validated as intentional -- see
    ``_FIXED_DATE_OBSERVANCES``'s sibling note in ``_compute_lectionary``), so there is no
    reading content whatsoever to hash, and two DIFFERENT such days (different offsets)
    would otherwise collide on the same empty signature. ``(akey, offset)`` is unique to
    the family and day-offset the same way readings are unique to the observance, and is
    just as stable -- the calendar coordinate a position family fires on never changes,
    only the wording chosen for it might.
    """
    return _position_id_label_and_coordinate(d)[2]


def _position_observance_id(d: datetime.date):
    """The observance ``d``'s calendar-position label names, or ``None`` -- declared, not
    recovered. The position twin of :func:`_eve_observance_id`; see :data:`_POSITION_IDS`.
    """
    return _position_id_label_and_coordinate(d)[0]


# ---------------------------------------------------------------------------
# Eve labels ("Eve of Fast of Advent"). Same problem as the position label, one
# step further out: an eve is a fixed offset from a MOVABLE anchor, so when it lands on a
# fixed-date feast the table key is that feast's civil date and the eve component is not
# unanimous across the years sharing it -- ``build_table.unanimous_feast`` drops it, and
# the day loses its fast marker. Regenerating the eve per date closes that.
#
# (anchor key, day offset from the anchor, label). Every family is an exact offset -- no
# counting, no ordinals -- and each fires once a year.
# ``(anchor key, day offset, observance id, literal text)``.
#
# The id is declared HERE, beside the rule that fires, rather than recovered by looking the
# literal up in the catalog. An eve is exactly one observance, so it has exactly one id, and
# the id is the only thing about it that cannot be renamed -- which makes it the only sound
# key. Recovering it from the text worked just as long as the literal happened to equal the
# row's ``approved_en``; the moment a correction moved one of the two (``_EVE_CIVIL``'s
# Nativity eve reads "Eve of the Fast of Nativity" against a ``source_en`` of "Eve of Fast
# of Nativity"), the row was pinned -- renaming it left the literal matching neither column,
# the build reported a served observance as unregistered, and forcing past that served the
# same eve twice, once under each name. Same shape as _FIXED_DATE_OBSERVANCES, which has
# declared its id from the start.
#
# The literal stays: it is the fallback for a thin checkout, and it is what
# dev/verify_eve_labels.py compares against the source (the calendar rule's own text, not
# whatever rename is currently being served).
_EVE_FAMILIES = (
    ("E",  -70, "eve_of_fast_of_catechumens",
     "Eve of the Fast of the Catechumens (Arachavorats)"),
    ("E",  -49, "eve_of_great_lent", "Eve of Great Lent"),
    ("E",   -1, "eve_of_the_resurrection", "Eve of the Resurrection of Our Lord Jesus Christ"),
    ("PE",   0, "eve_of_fast_of_prophet_elijah", "Eve of the Fast of the Prophet Elijah"),
    ("PE",  21, "eve_of_fast_of_illuminator", "Eve of the Fast of St. Gregory the Illuminator"),
    ("TR",  -7, "eve_of_fast_of_transfiguration", "Eve of the Fast of the Transfiguration"),
    ("AS",  -7, "eve_of_fast_of_assumption",
     "Eve of the Fast of the Assumption of the Holy Mother of God"),
    ("EX",  -7, "eve_of_fast_of_exaltation",
     "Eve of the Fast of the Exaltation of the Holy Cross"),
    ("EX",   7, "eve_of_fast_of_holy_cross_of_varag",
     "Eve of the Fast of the Holy Cross of Varag"),
    ("HE",  21, "eve_of_fast_of_nisibis",
     "Eve of the Fast of St. James the Bishop of Nisibis"),
)

# The two solar eves, by civil date.
_EVE_CIVIL = {
    (12, 29): ("eve_of_fast_of_nativity", "Eve of the Fast of Nativity"),
    (1, 5): ("eve_of_the_nativity",
             "Eve of the Nativity and Theophany of Our Lord Jesus Christ"),
}

# Heesnak's own eve, which is not in _EVE_FAMILIES (see _advent_eve_label).
_ADVENT_EVE_ID = "eve_of_fast_of_advent"


def _advent_eve_label(heesnak: datetime.date) -> str:
    """The Advent eve is Heesnak itself (the fast opens the next morning).

    The source writes it two ways -- keeping the article in the 19 years Heesnak falls 9
    weeks after Exaltation and dropping it in the 7 where it falls 10 -- an inconsistency,
    like the Sundays of (the) Assumption, but deterministic in the offset. Normalized to
    one approved spelling (dev/observance_name_review.tsv id ``eve_of_fast_of_advent``)
    rather than reproduced both ways; ``heesnak`` is kept as a parameter for the call
    shape even though the label itself no longer depends on it.
    """
    return "Eve of the Fast of Advent"


def _eve_id_label_and_coordinate(d: datetime.date):
    """``(observance id, text, (akey, offset))`` for ``d``'s eve note, or ``(None, None, None)``.

    The eve twin of :func:`_position_id_label_and_coordinate`, and for the same reason: an
    eve is already declared as an exact ``(anchor key, day offset)`` pair, so it carries a
    second, calendar-only identity for free. Shared by :func:`_eve_label` (text only) and
    :func:`_eve_coordinate` (the coordinate only), so the matching loop exists once.

    The two solar eves have no movable anchor and use ``("civil", month * 100 + day)``,
    a namespace the anchor keys cannot collide with. The Advent eve is not in
    ``_EVE_FAMILIES`` -- it is Heesnak itself, and :func:`_advent_eve_label` picks between
    two wordings by how far Heesnak falls after Exaltation -- so its coordinate is that
    same distance (``("EX", 63)`` or ``("EX", 70)``), which is exactly what separates the
    two wordings.
    """
    if (d.month, d.day) in _EVE_CIVIL:
        sid, label = _EVE_CIVIL[(d.month, d.day)]
        return sid, label, ("civil", d.month * 100 + d.day)
    if d.weekday() not in (5, 6):   # every remaining eve is a Sunday, bar Holy Saturday
        return None, None, None
    for year in (d.year - 1, d.year, d.year + 1):
        easter = calculate_gregorian_easter(year)
        anchor = {
            "E": easter,
            "PE": easter + datetime.timedelta(days=49),
            "TR": easter + datetime.timedelta(days=98),
            "AS": sunday_closest_to(year, 8, 15),
            "EX": sunday_closest_to(year, 9, 14),
            "HE": sunday_closest_to(year, 11, 18),
        }
        for akey, offset, sid, label in _EVE_FAMILIES:
            if d == anchor[akey] + datetime.timedelta(days=offset):
                return sid, label, (akey, offset)
        if d == anchor["HE"]:
            return (_ADVENT_EVE_ID, _advent_eve_label(anchor["HE"]),
                    ("EX", (anchor["HE"] - anchor["EX"]).days))
    return None, None, None


def _eve_label(d: datetime.date):
    """The source's ``Eve of ...`` component for ``d``, or None.

    Exact on every occurrence in the ground truth: 338/338 across 2001-2026, with no
    mismatch and no day labelled an eve that the source does not (see
    ``dev/verify_eve_labels.py``).

    Always the literal, un-overridden text -- see :func:`_position_label`'s docstring for
    why a caller wanting a catalogued rename resolves it separately.
    """
    return _eve_id_label_and_coordinate(d)[1]


def _eve_coordinate(d: datetime.date):
    """``(akey, offset)`` for ``d``'s eve note, or ``None``.

    See :func:`_position_coordinate` for what a coordinate is for; an eve needs one for a
    narrower reason than an aliturgical day does. An eve is always a Sunday (bar Holy
    Saturday), so it shares the day with whatever feast that Sunday carries, and when a
    fixed civil date outranks it the day's readings become that feast's -- leaving the eve
    text served but its readings signature unrecognizable.
    """
    return _eve_id_label_and_coordinate(d)[2]


def _eve_observance_id(d: datetime.date):
    """The observance ``d``'s eve note names, or ``None`` -- declared, not recovered.

    The eve half of the "ids are stated, not derived" rule (CLAUDE.md). Every other route
    to this id goes through display text, which a rename is free to change; this one is
    read straight off ``_EVE_FAMILIES``/``_EVE_CIVIL`` and cannot move. The build asks it,
    so a renamed eve stays registered and keeps its entry in the readings index.
    """
    return _eve_id_label_and_coordinate(d)[0]


def _annunciation_is_canon_settled(d):
    """Whether the Canon of the Annunciation (First Volume p486.055-p487.041) by itself
    fixes Apr 7's readings at this year's Easter offset. These offsets are left out:

      -15  the Saturday of St. Gregory's Descent into the Pit. The canon is silent; the
           Second Volume (p628.017-025, Easter Apr 22) keeps the Annunciation alone on
           Apr 7 and moves St. Gregory to the third Saturday, a transfer the engine does
           not yet make -- so the day's NAME still carries St. Gregory.
      -14  the Sixth Sunday of Great Lent. The canon gives a Lenten Sunday its own hymn
           (p486.088-089) and no reading. That the Sunday's morning Gospel and its three
           Midday readings are read beside the proper is inferred rule IR-5
           (docs/sources/inferred-rules.md), not a rubric.
       -8  Lazarus Saturday. The canon reads the day's Book and Gospel first
           (p487.017-028) and gives the Midday to the feast (p487.005-006), without
           saying the Saturday's own Midday readings are dropped; that they are read
           after the proper is inferred rule IR-11, kept by default."""
    e_off = (d - calculate_gregorian_easter(d.year)).days
    return e_off not in _ANN_UNSETTLED


def _annunciation_composite(d, tables=None):
    """Annunciation (Apr 7) readings by the Canon of the Annunciation (Tonatsooyts First
    Volume p486.055-p487.041), for the Easter offsets the validated AnnE keyspace does
    not cover. Returns a list of refs, or None if the date is not Apr 7.

    The clauses, the lines they stand on and the service boundaries are set out above
    _ANNUNCIATION_PROPER; docs/sources/verification-verify-annunciation.md has the
    rubric quoted and each offset's verdict."""
    if (d.month, d.day) != (4, 7):
        return None
    proper = list(_ANNUNCIATION_PROPER)
    e_off = (d - calculate_gregorian_easter(d.year)).days
    day = _movable_slot_readings(d, tables) or []
    if e_off <= -9:
        # Before Lazarus Saturday the canon names no exception but the Lenten Sunday's
        # hymn, so the feast's own order stands: the proper at the night office and again
        # at Midday (p487.005-006), in place of the day's Midday readings -- which are all
        # a Lenten weekday has. A Sunday keeps the morning Gospel of its own office, and
        # by inferred rule IR-5 its Midday readings too, after the proper.
        morning = _ANN_DAY_MORNING_LEN.get(e_off, 0)
        midday = day[morning:] if e_off in _ANN_DAY_MIDDAY_KEPT else []
        return day[:morning] + proper + midday
    if e_off in _ANN_DAY_FIRST:
        # "Read the day's Book and Gospel ... and then begin to keep the feast of the
        # Annunciation ... and the rest" (p487.017-028): the day's morning readings, then
        # the proper, which also takes the Midday office. Great Monday-Wednesday have no
        # Midday readings (p473.093-p474.003), and their evening ones stand, after the
        # proper: the morning Gospel, the proper, then the evening Books and Gospel.
        keep = _ANN_DAY_MORNING_LEN.get(e_off, len(day))
        kept_after = _ANN_DAY_EVENING_KEPT | _ANN_DAY_MIDDAY_AFTER_PROPER
        # Lazarus Saturday's Midday readings follow the proper by inferred rule IR-11.
        after = day[keep:] if e_off in kept_after else []
        return day[:keep] + proper + after        # day's morning -> proper -> the rest
    if e_off >= 1:
        # The Fifty Days (p487.028-041): "do likewise. But read the day's Gospel after
        # the Annunciation's Book and Gospel", and "at Midday and in the evening the
        # psalms, Books and Gospels are of the Resurrection" -- the day keeps all of its
        # own readings, after the proper. On the Sunday of the World Church the Book and
        # Gospel of the andastan come "after the Annunciation's Gospel", then the day's
        # Gospel (p487.031-036), which is the order the slot already has. Nothing is taken
        # from Apr 6: the eve is hymns, a proclamation and a prayer (p486.059-064).
        books = _ANN_DAY_MORNING_BOOKS.get(e_off, 0)
        return day[:books] + proper + day[books:]
    # Palm Sunday, Great Thursday/Friday/Saturday, Easter (p487.009-017): the proper
    # "before the Blessing", "and then begin the day's own order".
    return proper + day                                 # proper -> day


# --------------------------------------------------------------------------- #
# Eve of the Presentation of the Lord (Feb 13)
#
# Feb 14 is the Presentation of the Lord (Tearnendaraj), "always kept on February 14"
# (Tōnats'oyts First Volume p462.052-056), and its canon opens on "the 13th day of
# February, in the evening" with six readings (p462.071-082): Leviticus 12.6-8,
# Proverbs 8.22-34 (the print's "վ. 24" is a typo -- the explicit it quotes, "որ
# զճանապարհս իմ պահիցէ", is not at verse 24; grabar-ocr corpus/TYPOS.md), Ezekiel 44.1-2,
# Malachi 3.1-4, Galatians 3.24-29, Luke 2.22-40. That eve office is unconditional. The
# day's own readings are untouched by it: they belong to the Midday hour, the eve to the
# evening -- and where the day is a fast day the canon says so in as many words
# (p463.001-009): "if it falls in the Fast of the Catechumens, or in the Great Fast, on
# February 13 at the Midday hour let them say the three 'Have mercy' in the order of the
# day and read the day's Books ... then in the evening ... the rest as instructed
# above". So Feb 13 = the day's own readings, in their own order, THEN the six eve
# readings; nothing of either is dropped, and nothing else is added.
#
# What "the day's own" is, is the First Volume's order for the movable day, EXCEPT where
# the Second Volume's calendar for the year type names something else on Feb 13 (its
# preface, First, p555.021-033: a feast the Second Volume names is one that moves in that
# year; what it does not name follows the First Volume). It does so four times in the 36
# calendars (_PRESENTATION_EVE_SECOND_VOLUME below). The Sukiasians it adds beside the
# Atomian Generals at Easter-62 (Պ, p613.004) bring no readings of their own.
#
# The strict pipeline learns the cross-year-consistent buckets via the PrLE keyspace
# (civil date + Easter offset) and ships them as validated-table; this rule serves the
# offsets the 2001-2026 cache never saw twice. tests/test_presentation_eve.py holds the
# two to each other. See docs/sources/verification-verify-presentation-eve.md.
# --------------------------------------------------------------------------- #

_PRESENTATION_EVE_BLOCK = (
    "Leviticus 12.6-8", "Proverbs 8.22-34", "Ezekiel 44.1-2", "Malachi 3.1-4",
    "St. Paul's Epistle to the Galatians 3.24-29", "Luke 2.22-40",
)

# Easter offset of Feb 13 -> what the Second Volume names on Feb 13 in that year type,
# in place of the First Volume's movable day. ("next-day", None): the observance of the
# movable day Feb 14 falls on, moved back a day because the Presentation takes its own.
# ("saint", id): a saint of the post-Nativity laydown (saint_readings.json, zone PN).
_PRESENTATION_EVE_SECOND_VOLUME = {
    # Ճ (Easter Apr 9) p597.049-050: "13. Բշ. Ղեւոնդեանց։ / 14. Գշ. Տեառնընդառաջ։" --
    # the Ghevondian priests, whose Tuesday (Easter-54) is the Presentation.
    -55: ("next-day", None),
    # Վ (Apr 20) p622.060-062: "13. Եշ. ԴԿ. Յիշատակ Յովնանու մարգարէին։ / 14. Ուր. ԱՁ.
    # Պահոց. Տեառնընդառաջ։" -- the Friday memorial of Jonah (p463.086), kept on Thursday.
    -66: ("next-day", None),
    # Փ (Apr 25) p636.015-019: "13. Շբ. ԲՁ. Թադէոսի առաքելոյն եւ Սանդխտոյ կուսին։ / 14.
    # Կիր. ԲԿ. Հինգերորդ։ Տեառնընդառաջ։ Բարեկենդան Առաջաւորաց պահոցն։" Proper: First Volume
    # p517.016-034 (Wisdom 1.1-7, Jeremiah 16.16-21, 1 Corinthians 12.28-13.10, Luke 9.1-6).
    -71: ("saint", "thaddeus_apostle_of"),
}


def _presentation_eve_base(d, tables=None):
    """The day's OWN observance on a Feb 13 -- ``(label, readings)`` -- before the eve of
    the Presentation is added, or None if it cannot be resolved. ``label`` may be None
    (a day named only by its position label, which the overlays add)."""
    if tables is None:
        tables = _TABLES
    e_off = (d - calculate_gregorian_easter(d.year)).days
    kind, sid = _PRESENTATION_EVE_SECOND_VOLUME.get(e_off, (None, None))
    if kind == "saint":
        refs = _SAINT_READINGS.get("PN", {}).get(sid)
        if not refs:
            return None
        return _SAINT_LABEL.get("PN", {}).get(sid), list(refs)
    if kind == "next-day":
        nxt = d + datetime.timedelta(days=1)
        refs = _movable_slot_readings(nxt, tables)
        if refs is None:
            return None
        return _collision_base_observance(nxt, tables), refs
    base = _movable_slot_readings(d, tables)
    if base is None:
        # A pre-Lent cohort martyr (Sargis/Atom/Sukias/Voskian/Ghevond) whose movable
        # slot the table does not carry at this offset: its First Volume proper
        # (pp.464-465), in the source versification.
        for _sid, off, _ms, _label, reads in _PRELENT_COHORT:
            if off == e_off:
                base = list(reads)
                break
    if base is None:
        # A movable saint the Second Volume lays on February 13 (Easter April 25, p636.015:
        # Thaddeus and Sandoukht), which the table never saw: its First Volume canon.
        cycle = _cycle_saint(d, on_presentation_eve=True)
        if cycle is not None:
            base = list(cycle[3])
    if base is None:
        # The Aṙajawor Barekendan (Feb 13 = Easter-70): its Sunday proper is the
        # First-Volume movable continua base (p462.038-049).
        base = _first_volume_continua(d)
    if base is None:
        return None
    return _collision_base_observance(d, tables), base


def _presentation_eve_composite(d, tables=None):
    """Feb 13 readings by the canon of the Presentation (First Volume p462.056-p463.009):
    the day's own readings, then the six readings of the eve. Returns a list of refs, or
    None (the date is not Feb 13, or the day's own observance cannot be resolved)."""
    if (d.month, d.day) != (2, 13):
        return None
    base = _presentation_eve_base(d, tables)
    if base is None:
        return None
    own = base[1]
    # The day's own, then the eve -- without repeating a reading the day already has.
    return list(own) + [r for r in _PRESENTATION_EVE_BLOCK if r not in own]


# --------------------------------------------------------------------------- #
# First-Volume movable ordinary-time continua (winter arc)
#
# After the octave of the Nativity the First Volume prints three Sundays, three
# Wednesdays and three Fridays of its own (1-2 Timothy + John, p459.077-p460.051) and
# then stops: "If here, as the year letter shows, a Fourth Sunday is needed, see the
# Second Sunday after Vardavar; but see the Harts' in the year letter" (p460.052-054).
# The Second Volume's calendars for the latest year types (Ր, Ց, Ւ, Փ: Easter-70 on
# Feb 11-14) count a Third, a Fourth and a Fifth Sunday before the Fast of the
# Catechumens and hand the weeks between them to the same place: "See what is set below
# in the First Volume after Vardavar; but see the Harts' and the tones here" (p627.036-038,
# p630.035-038, p633.009-012, p635.056-059), followed by Cyprian, Athenogenes, the
# Forefathers and the Sons and Grandsons in the week after the Third Sunday (the First
# Volume's week after the Second Sunday after Vardavar, p517.052-p518.049) and by the
# Maccabees, the Twelve Prophets and Sophia in the week before the Barekendan (its week
# after the Third Sunday after Vardavar, p518.061-p519.040). The year types with four
# Sundays (Չ ... Տ) borrow that second week only (e.g. Ջ, p615.013-024).
#
# So, once the three Wednesdays and three Fridays of pp.459-460 are spent:
#   Easter-81  Wednesday of the Cyprian week     p517.077-083  (five-Sunday winters)
#   Easter-79  Friday of the Cyprian week        p518.023-028  (five-Sunday winters)
#   Easter-77  the Fourth Sunday                 p517.037-047  (five-Sunday winters)
#   Easter-74  Wednesday of the Maccabees week   p519.017-023  (four or five Sundays)
#   Easter-72  Friday of the Maccabees week      p519.035-040  (four or five Sundays)
#   Easter-70  Barekendan of the Catechumens     p462.038-049  (its own proper, always)
# The table is keyed by Easter offset because the Barekendan is Easter-70, and each row
# carries the two conditions that make the offset the position named: how many Sundays
# the winter has, and that the weekday is at least the fourth of its kind since the
# octave. The weekdays are not printed: the rubric names the Sunday, not its Wednesday
# and Friday, and does not say whether a borrowed week's Wednesday or Friday comes before
# or after a still-unread "Third Wednesday/Friday" of p.460. Inferred rule IR-34
# (docs/sources/inferred-rules.md) reads the borrowed week's pair, and only once the
# three are spent, as sacredtradition.am does; the second condition is that rule. Easter-81
# is reached only in an Easter April 25 leap year (first 3784), where the validated table
# replays another coordinate, so it is served by _tier_second_volume_row (see
# _borrowed_weekday). These days are reached only in the latest-Easter winters, so the
# cache saw each at most twice; the readings are the print's, checked on the line images.
# See docs/sources/verification-verify-prelent.md.
# --------------------------------------------------------------------------- #

_FV_WINTER_CONTINUA = {
    # Easter offset -> (fewest Sundays the winter must count up to and including the
    #                   Barekendan of the Catechumens, First-Volume readings in GT format)
    -81: (5, ["St. Paul's First Epistle to the Corinthians 2.12-3.10",    # p517.077-083
              "Matthew 18.15-22"]),
    -79: (5, ["St. Paul's First Epistle to the Corinthians 5.9-6.10",    # p518.023-028
              "Matthew 18.23-35"]),
    -77: (5, ["Isaiah 3.16-4.1",                                         # p517.037-047
              "St. Paul's First Epistle to the Corinthians 1.25-30",
              "Matthew 18.10-14"]),
    -74: (4, ["St. Paul's First Epistle to the Corinthians 7.25-35",     # p519.017-023
              "Matthew 19.13-26"]),
    -72: (4, ["St. Paul's First Epistle to the Corinthians 11.1-16",     # p519.035-040
              "Mark 1.35-45"]),
    -70: (1, ["Isaiah 61.10-62.9",                                       # p462.038-049
              "St. Paul's Second Epistle to Timothy 2.15-26",
              "John 6.15-21"]),
}


def _winter_sundays(year):
    """How many Sundays the winter counts from the first one after the octave of the
    Nativity (Jan 14 or later) up to and including the Barekendan of the Catechumens
    (Easter-70) -- the ordinal the Second Volume prints against that Sunday ("Չորրորդ։
    Բարեկենդան Առաջաւորաց", "Հինգերորդ։ ... Բարեկենդան Առաջաւորաց")."""
    first = datetime.date(year, 1, 14)
    first += datetime.timedelta(days=(6 - first.weekday()) % 7)
    eve = _fast_of_catechumens_eve(year)
    return (eve - first).days // 7 + 1 if eve >= first else 0


def _first_volume_continua(d):
    """Source-derived readings for a First-Volume movable ordinary-time day in the
    after-Theophany winter interval that the strict table leaves single-sample: the
    Fourth Sunday, the Wednesday/Friday of a week borrowed from after Vardavar, or the
    Barekendan of the Catechumens (see the block comment above for the rubrics). Returns
    a list of refs or None. Never validated against the cache -- so it can never break
    the 0-wrong contract."""
    # Only after the Nativity octave: in the earliest-Easter years the same offsets fall on
    # early-January feasts (e.g. offset -70 = Jan 13, the octave, when Easter is Mar 23),
    # which have their own resolvers -- the winter continua proper begins after the octave.
    octave = datetime.date(d.year, 1, 13)
    if d <= octave:
        return None
    e_off = (d - calculate_gregorian_easter(d.year)).days
    entry = _FV_WINTER_CONTINUA.get(e_off)
    if entry is None:
        return None
    min_sundays, refs = entry
    if _winter_sundays(d.year) < min_sundays:
        return None
    # A Wednesday/Friday is a borrowed one only after the three of pp.459-460 (IR-34).
    if d.weekday() != 6 and (d - octave - datetime.timedelta(days=1)).days // 7 + 1 < 4:
        return None
    return list(refs)


# --------------------------------------------------------------------------- #
# The after-Vardavar weeks that are read from the after-octave pattern
#
# The First Volume prints three weeks of ordinary readings after Vardavar (pp.516-519: the
# Second and Third Sundays and their Wednesdays and Fridays, reading 1 Corinthians with
# Matthew), then the eve of the Fast of the Assumption. An early Easter leaves more weeks
# than that before the fast. The rubric that closes the printed weeks says what is read in
# them (p519.041-049):
#
#   «Եթէ աստ ըստ ցուցանելոյ տարեգրոյն չորրորդ կիւրակէ հարկաւորեսցի՝ տես զկնի ութօրէից
#   երկրորդ կիւրակէն. եթէ հինգերորդ եւս հարկաւորեսցի՝ տես զկնի ութօրէից երրորդ կիւրակէն։
#   Իսկ եթէ վեցերորդ եւս հարկաւորեսցի՝ յայնժամ զկնի ութօրէից զառաջին կիւրակէն դիր աստ ՚ի
#   տեղի չորրորդին. զերկրորդ կիւրակէն դիր աստ ՚ի տեղի հինգերորդին, եւ զերրորդ կիւրակէն
#   դիր աստ ՚ի տեղի վեցերորդին. բայց զհարցսն ՚ի տարեգիրն տես։»
#
#   "If, as the year-letter shows, a fourth Sunday is needed here, see the second Sunday
#   after the Octave; if a fifth is needed too, see the third Sunday after the Octave. But
#   if a sixth is needed too, then put the first Sunday after the Octave here in the place
#   of the fourth, the second in the place of the fifth and the third in the place of the
#   sixth; but see the Harts' in the year-letter."
#
# "After the Octave" is the pattern printed after the Theophany octave (p459.077-p460.051):
# three Sundays, each followed by its Wednesday and its Friday, reading 1-2 Timothy with
# John. The Second Volume confirms the six-week case in its own words: under Ա the Fourth,
# Fifth and Sixth Sundays are marked «Ապայից առաջին / երկրորդ / երրորդ կիրակէ» (p558.045,
# p558.055, p558.069-070), "first / second / third Sunday of the Apa's" -- its name for the
# after-octave pattern, whose feasts are each introduced by «Ապա» (preface, Seventh,
# p556.034: «Զկնի Ծննդեան ապայիւ գրեալ տօնքն»). How many Sundays a year needs is the
# interval the Second Volume states on its Vardavar line («Միջոց ուտիքն ... շաբաթ է»): it
# is the number of weeks from Vardavar to the Assumption, less one for the fast.
#
# The weekdays. The pattern prints its Wednesdays and Fridays in the same run and numbers
# them like the Sundays («Առաջին չորեքշաբաթ», «Երկրորդ ուրբաթ», ...), and p459.074-076 says
# they go where the year-letter puts the Sundays: «Նոյնպէս զկիւրակէսն, զչորեքշաբաթս և
# զուրբաթսն դոցա ... գիր տարւոյն ցուցանէ քեզ. զպատճէնն աստ տեսցես» ("likewise their
# Sundays, Wednesdays and Fridays ... the letter of the year shows you; the pattern you will
# see here"). So the Wednesday and Friday after a borrowed Sunday are the pattern's
# Wednesday and Friday of the same number. Every reference year agrees wherever those two
# have not been read already that year.
#
# One thing the book does not say. In January the same pattern is read by number from the
# end of the octave, and when Easter falls on April 1-7 the January interval is long enough
# to reach the Second Wednesday or the Second Friday before the Fast of the Catechumens
# begins. The one week borrowed after Vardavar in those years is the second, so by the
# letter of the rubric that reading would come round twice in the year. The reference
# calendar never repeats it: it reads the next one not yet read (2010 and 2021 read the
# Third Friday; 2015 and 2026 the Third Wednesday and the Third Friday; 2018, whose January
# reached neither, reads the Second of each). The book states the same principle for the
# saints of this pattern, in each of its leap-year notes (e.g. p574.006-009: «զԱնտոնն մի՛
# տօնիցես, զի տօնեցաւ յառաջին գիրն Թ յետ ծննդեանն», "do not keep Anton, for he was kept
# under the first letter after the Nativity"), but not for the readings. The engine follows
# the reference calendar and marks these days best-guess; a day read exactly as the rubric
# has it is source-derived. See docs/sources/verification-verify-summer.md.
#
# The validated table already holds most of these days (every year-type the reference
# years reach, except the weekdays above and the whole of the six-week case); it outranks
# this tier, and tests/test_summer_continua.py checks that the rule reproduces every
# reference year.
# --------------------------------------------------------------------------- #

# The after-octave pattern, by number (verbatim, GT-format citations).
_APA_SUNDAYS = {
    1: ["Luke 4.14-30", "Isaiah 54.1-13",                       # p459.077-090
        "St. Paul's First Epistle to Timothy 1.1-11", "John 2.1-11"],
    2: ["Isaiah 58.13-59.7",                                     # p460.012-019
        "St. Paul's First Epistle to Timothy 4.12-5.10", "John 3.13-21"],
    3: ["Isaiah 62.1-11",                                        # p460.031-039
        "St. Paul's Second Epistle to Timothy 2.15-19", "John 6.39-47"],
}
_APA_WEDNESDAYS = {
    1: ["St. Paul's First Epistle to Timothy 2.8-3.13", "John 2.12-22"],     # p459.091-p460.004
    2: ["St. Paul's First Epistle to Timothy 5.17-6.5", "John 3.22-36"],     # p460.020-025
    3: ["St. Paul's Second Epistle to Timothy 2.20-26", "John 6.48-54"],     # p460.040-045
}
_APA_FRIDAYS = {
    1: ["St. Paul's First Epistle to Timothy 4.1-12", "John 2.23-3.12"],     # p460.005-011
    2: ["St. Paul's Second Epistle to Timothy 2.3-14", "John 5.31-47"],      # p460.026-030
    3: ["St. Paul's Second Epistle to Timothy 3.1-7", "John 6.64-71"],       # p460.046-051
}

# p519.041-049, as a table: the number of the last Sunday the year needs before the eve of
# the fast -> {Sunday after Vardavar -> Sunday of the after-octave pattern}.
_APA_SUNDAY_FOR = {
    4: {4: 2},
    5: {4: 2, 5: 3},
    6: {4: 1, 5: 2, 6: 3},
}

_TRANSFIGURATION_SUNDAYS = {
    4: ("fourth_sunday_of_the_transfiguration", "Fourth Sunday of the Transfiguration"),
    5: ("fifth_sunday_of_the_transfiguration", "Fifth Sunday of the Transfiguration"),
    6: ("sixth_sunday_of_the_transfiguration", "Sixth Sunday of the Transfiguration"),
}


def _apa_weekdays_read_after_theophany(year: int) -> dict:
    """How many Wednesdays and Fridays of the after-octave pattern January reads: the
    Wednesdays and Fridays after the Theophany octave (January 13) and before the eve of
    the Fast of the Catechumens. Returns {weekday: count} for weekdays 2 and 4."""
    read = {2: 0, 4: 0}
    d = datetime.date(year, 1, 14)
    eve = _fast_of_catechumens_eve(year)
    while d < eve:
        if d.weekday() in read:
            read[d.weekday()] += 1
        d += datetime.timedelta(days=1)
    return read


def _first_volume_summer_continua(d):
    """Readings for a Sunday, Wednesday or Friday of the after-Vardavar weeks that the
    First Volume reads from the after-octave pattern (p519.041-049; see the note above).

    Returns ``(label, refs, as_printed)`` or None. ``as_printed`` is False for a Wednesday
    or Friday that takes a later reading of the pattern than the rubric names, because
    January already read that one."""
    wd = d.weekday()
    if wd not in (2, 4, 6):
        return None
    a = _hinge_anchors(d.year)
    if not (a["TR"] < d < a["SUMMER_EVE"]):
        return None
    last_sunday = (a["AS"] - a["TR"]).days // 7 - 1
    days = (d - a["TR"]).days
    sunday = days // 7 + 1                       # the Sunday whose week d falls in
    apa = _APA_SUNDAY_FOR.get(last_sunday, {}).get(sunday)
    if apa is None:
        return None
    if wd == 6:
        sid, name = _TRANSFIGURATION_SUNDAYS[sunday]
        return (_catalog_text(sid, name), list(_APA_SUNDAYS[apa]), True)
    number = max(apa, _apa_weekdays_read_after_theophany(d.year)[wd] + 1)
    refs = (_APA_WEDNESDAYS if wd == 2 else _APA_FRIDAYS).get(number)
    if refs is None:
        return None
    return (_position_label(d) or "Fast day", list(refs), number == apa)


# --------------------------------------------------------------------------- #
# The Presentation of the Lord (Feb 14) on a Barekendan Sunday -- inferred rule IR-7
#
# February 14 can fall on two Barekendan Sundays:
#
#   Easter-49  the Bun Barekendan, eve of Great Lent (Easter April 4, or April 3 in a
#              leap year). Second Volume: "14. Sunday. Bun Barekendan. - Presentation. See
#              in order in the First Volume" (p586.064-066).
#   Easter-70  the Barekendan of the Fast of the Catechumens (Easter April 25). Second
#              Volume, section Փ: the Fifth Sunday, the Presentation and the Barekendan
#              are all named on the day (p636.017-019).
#
# The Presentation's canon has one sentence for a Sunday, and it adds a Gospel after
# «Հարց», at the morning office by inferred rule IR-13: "if it falls on a Sunday, read the
# Gospel of the Myrrhbearers" (p463.045-047; Constantinople 2021 reads it at night). Neither canon says what becomes of the Sunday's own readings. NOT
# PRINTED: by inferred rule IR-7 (docs/sources/inferred-rules.md; adopted 2026-12-09 on
# the Antelias Օրացոյց for 2021-02-14, and extended to the Barekendan of the Catechumens
# by analogy with it and with IR-4) the feast's readings are read as on any February 14
# and then the Sunday's three Midday readings. The Bun Barekendan's morning-office Gospel
# (Matthew 6.22-7.27) is NOT read: the canon's morning office reads the feast's own --
# "and they read the evening's Book and Gospel" (p463.051-053) -- and by this rule the
# Sunday's gives way; the Antelias Օրացոյց for 2021-02-14 reads the same (maintainer,
# 2026-12-16, reversing 2026-12-15). The Barekendan of the Catechumens prints a Midday set
# only (p462.038-049).
# --------------------------------------------------------------------------- #

# The Bun Barekendan Sunday's slot opens with its morning office: the Myrrhbearers'
# Gospel (Matthew 27.57-61, after «Ահ.», p466.044-047; morning by IR-13) and the morning
# Gospel (Matthew 6.22-7.27, p466.054-056), which the feast displaces; its Midday Prophet,
# Apostle and Gospel follow. The Myrrhbearers' Gospel stays: the Presentation's canon itself
# reads one on a Sunday, "if it falls on a Sunday, read the Gospel of the Myrrhbearers"
# (p463.045-047), after «Հարց» (morning by IR-13; Constantinople 2021 reads it at night)
# and before its morning office reads the evening's Book and Gospel (p463.049-053). The
# Bun Barekendan cites its own; that the clause means that one is our reading of the two
# rubrics together (the Companion cites it on 2021-02-14). So it is read after the feast's
# four night Gospels (p463.024-041). dev/source_corrections puts it in the slot
# (BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL; tests hold the two names equal).
_BUN_BAREKENDAN_MYRRHBEARERS = "Matthew 27.57-61"
_BUN_BAREKENDAN_MORNING_LEN = 2
_PRESENTATION_NIGHT_LEN = 4


def _presentation_composite(feast_readings, day, myrrhbearers=()):
    """The feast's readings, then ``day``, the day's Midday readings (the callers leave
    out a morning Gospel: the feast's morning office reads its own evening Book and Gospel,
    p463.051-053). ``myrrhbearers``, the Sunday's Myrrhbearers' Gospel, is read after the
    feast's night Gospels (p463.045-047). A day's reading that repeats one of the feast's is
    read once, as the feast's (no covered day has one today)."""
    own = list(feast_readings)
    own[_PRESENTATION_NIGHT_LEN:_PRESENTATION_NIGHT_LEN] = [
        r for r in myrrhbearers if r not in own]
    return own + [r for r in day if r not in own]


def _presentation_on_barekendan(d, tables=None):
    """``(label, readings)`` for a Feb 14 that is a Barekendan Sunday, by inferred rule
    IR-7: the Presentation's readings, then the Sunday's three Midday readings (its
    morning Gospel gives way to the feast's). None on
    any other day, or where either set cannot be resolved."""
    if (d.month, d.day) != (2, 14):
        return None
    if tables is None:
        tables = _TABLES
    e_off = (d - calculate_gregorian_easter(d.year)).days
    myrrhbearers = []
    if e_off == -49:
        slot = _movable_slot_readings(d, tables) or []
        if slot and slot[0] != _BUN_BAREKENDAN_MYRRHBEARERS:
            raise ValueError(
                f"{d}: the Bun Barekendan's slot does not open with its Myrrhbearers' "
                f"Gospel {_BUN_BAREKENDAN_MYRRHBEARERS!r} (dev/source_corrections."
                f"apply_bun_barekendan_myrrhbearers): {slot!r}")
        myrrhbearers = slot[:1]
        sunday = slot[_BUN_BAREKENDAN_MORNING_LEN:]
    elif e_off == -70:
        sunday = _eve_of_fast_readings(tables)
    else:
        return None
    feast = tables.get("C", {}).get("02-14")
    if not feast or len(sunday) != 3:
        return None
    return feast["feast"], _presentation_composite(feast["readings"], sunday, myrrhbearers)


# The Presentation of the Lord (Feb 14) on another Sunday with readings of its own --
# inferred rule IR-10 (docs/sources/inferred-rules.md; provisional, adopted 2026-12-13)
#
# The canon gives the feast its full office and the Midday its four readings
# (p463.056-068); its only sentence that keeps the day's Book is for February 13
# (p463.001-009), and on a Sunday it adds the Myrrhbearers' Gospel after «Հարց», at the
# morning office by IR-13 (p463.045-047; on a Lenten Sunday the burial Gospel,
# p466.045-048), which the engine serves only on the Bun Barekendan, where the print
# cites it. It never says the day's own readings are dropped, and the
# maintainer keeps them where the print does not explicitly drop them: the feast's
# readings, then the day's Midday. A Sunday's morning-office Gospel (the Second Sunday of
# Lent's, Luke 4.42-5.11, p467.062-066) is NOT read: the canon's morning office reads the
# feast's evening Book and Gospel (p463.051-053), and by this rule the Sunday's gives way
# (maintainer, 2026-12-16, as for IR-7).
# Covered: the Sundays after the Nativity (Easter-63, -56) and the Second Sunday of Lent
# (-42).
# Not covered: the Barekendan Sundays (IR-7 above); the weekdays, where the feast is read
# alone (maintainer, 2026-12-15: the Companion marks those days "fast lifted",
# sacredtradition.am and Etchmiadzin 2020 read the feast alone; Antelias 2020 keeps the
# Friday's pair, an open question); and the saints' days, whose saints the Second Volume
# moves to other days.
# --------------------------------------------------------------------------- #

# Morning-office readings at the head of a Sunday's slot, displaced by the feast's.
_PRESENTATION_DAY_MORNING_LEN = {-42: 1}


def _presentation_with_day(d, tables=None):
    """``(label, readings)`` for a Feb 14 that IR-10 covers (a Sunday after the Nativity
    or the Second Sunday of Lent): the Presentation's readings, then the Sunday's Midday
    readings (its morning Gospel gives way to the feast's). None on any other day, or
    where either set cannot be resolved."""
    if (d.month, d.day) != (2, 14):
        return None
    if tables is None:
        tables = _TABLES
    e_off = (d - calculate_gregorian_easter(d.year)).days
    if d.weekday() != 6 or e_off in (-49, -70):
        return None
    feast = tables.get("C", {}).get("02-14")
    day = _movable_slot_readings(d, tables)
    if not feast or not day:
        return None
    morning = _PRESENTATION_DAY_MORNING_LEN.get(e_off, 0)
    return feast["feast"], _presentation_composite(feast["readings"], day[morning:])


def _fast_of_catechumens_eve(year: int) -> datetime.date:
    """Eve of the Fast of Catechumens (Aṙaǰawor) -- the Sunday at Easter-70 that opens
    the aliturgical fast week (Mon-Fri, Easter-69..-65) before Great Lent's Sunday."""
    return anchors(year)["E"] - datetime.timedelta(days=70)


def _john_forerunner_date(year: int) -> datetime.date:
    """Civil date the Nativity of John the Forerunner (nominal Jan 14) is actually
    celebrated. Besides the ordinary transfer off penitential weekdays (Wed/Fri/Sun),
    in an extreme-early-Easter year the Fast of Catechumens (Easter-70 eve) reaches
    back to Jan 14; the fast is aliturgical, so a Liturgy feast falling inside it is
    displaced to the first saint-weekday after the fast week (Tonats'oyts p. 464: the
    octave/fast boundary tracks Easter, so the fast can encroach on mid-January)."""
    jan14 = datetime.date(year, 1, 14)
    eve = _fast_of_catechumens_eve(year)
    fast_end = eve + datetime.timedelta(days=5)          # Friday of the fast week
    start = fast_end + datetime.timedelta(days=1) if eve < jan14 <= fast_end else jan14
    return _next_saint_weekday(start)


def _john_forerunner_displaced_by_fast(d: datetime.date) -> bool:
    """True on the one day a year the Nativity of John the Forerunner is kept after
    being moved out of the Fast of the Catechumens (Jan 14 inside the fast week), i.e.
    only in the three earliest year types (Easter-70 on Jan 11, 12 or 13)."""
    if d.month != 1 or not 15 <= d.day <= 31:
        return False
    jan14 = datetime.date(d.year, 1, 14)
    eve = _fast_of_catechumens_eve(d.year)
    fast_end = eve + datetime.timedelta(days=5)
    return eve < jan14 <= fast_end and d == _john_forerunner_date(d.year)


def _john_forerunner_composite(d, tables=None):
    """Nativity of John the Forerunner readings when its feast is transferred INTO an
    extreme-early-Easter January by the Fast of Catechumens encroachment (the winter
    grid's post-Nativity window is empty in that year, so its PnJohn slot never fires).
    Byte-exact: it ships the same cross-year-validated PnJohn proper on the transferred
    date. Returns the reading list or None."""
    if tables is None:
        tables = _TABLES
    # Only fires in the encroachment year, where Jan 14 lands inside the aliturgical
    # fast week so the feast is displaced out of it; a normal year's Jan 14 is handled
    # by the winter grid and must be left untouched.
    if _john_forerunner_displaced_by_fast(d):
        entry = tables.get("PnJohn", {}).get("John")
        if entry:
            return list(entry["readings"])
    return None


def _nativity_octave_readings(tables) -> list:
    """The eighth-day Nativity octave (Naming, Jan 13) proper (PnOct '01-13')."""
    entry = tables.get("PnOct", {}).get("01-13")
    return list(entry["readings"]) if entry else []


def _eve_of_fast_readings(tables) -> list:
    """The cross-year-validated Liturgy of the eve of the Fast of Catechumens, taken as
    the modal PnEveN reading-set (identical across the 2nd/3rd/4th-Sunday keys; the
    1st-Sunday key merely prepends an extra Luke 4.14-30, which we do not assume)."""
    from collections import Counter
    sets = [tuple(v["readings"]) for v in tables.get("PnEveN", {}).values()]
    if not sets:
        return []
    return list(Counter(sets).most_common(1)[0][0])


def _nativity_octave_composite(d, tables=None):
    """Jan-13 readings for the extreme-early-Easter year where the octave day of the
    Nativity (Naming, Jan 13) falls on the Barekendan Sunday of the Fast of Catechumens
    (Easter-70). The print names both on the day (section Գ, p562.006-008) and gives no
    order of readings. NOT PRINTED: by inferred rule IR-4 (docs/sources/inferred-rules.md)
    both sets are read whole, the octave day's first and then the Barekendan's three.
    Returns the reading list or None (None unless Jan 13 at Easter-70)."""
    if tables is None:
        tables = _TABLES
    if (d.month, d.day) != (1, 13):
        return None
    if (d - anchors(d.year)["E"]).days != -70:
        return None
    octave = _nativity_octave_readings(tables)
    eve = _eve_of_fast_readings(tables)
    return octave + [r for r in eve if r not in octave]


# --------------------------------------------------------------------------- #
# Pre-Lent martyr cohort (Sargis / Atom / Sukias / Voskian / Ghevond)
#
# Five fixed martyr feasts laid in the pre-Lent gap between the Fast of Catechumens
# and the Great Barekendan. Their propers are recorded in the Tōnats'oyts FIRST VOLUME
# (pp.464-465, right after the Nativity-octave rubric); the per-taregir Second Volume
# only names the feast + hymn tone and cross-refers "see the First Volume up to Vardavar,
# keeping the order of this place." So these readings are source-derived, not cache-fit.
# The verse ranges follow the source; the sacredtradition cache uses a slightly different
# Wisdom-of-Solomon numbering / Gospel endpoint convention on four of them, reconciled by
# dev/source_corrections.py (reviewed). See docs/sources/tonatsooyts-prelent-cohort.md.
#
# The feasts sit at fixed Easter offsets (all determined by Easter, which fixes their
# weekday too): Sargis -64 (Sat), Atom -62 (Mon), Sukias -61 (Tue), Voskian -59 (Thu),
# Ghevond -54 (Tue). When a higher feast occupies a slot -- the transferred John the
# Forerunner on Sargis's Saturday (extreme-early Easter), or the Presentation of the Lord
# (Feb 14) on a cohort weekday -- the senior "Generals" (Sargis, Atom) shift forward onto
# the next cohort slot and win the merge; the junior martyrs/priests are absorbed. On the
# embedded Presentation-eve (Feb 13) the feast co-celebrates via the embedded composite, so
# the cohort abstains there. This layout is drop-guard-validated 0-wrong over 2001-2026.
# --------------------------------------------------------------------------- #

_PRELENT_COHORT = (
    # (id, easter_offset, may_shift, label, source readings)
    ("sarkis", -64, True,
     "St. Sarkis the Warrior and His Son Mardiros and His Fourteen Soldiers",
     ["Proverbs 3.13-17", "Isaiah 41.1-3",
      "St. Paul's Epistle to the Ephesians 6.10-17", "Luke 21.10-19"]),
    ("atom", -62, True,
     # One First Volume canon (pp.464-465). The Mark/Pionius canon that the Second Volume
     # sometimes prints beside it ("the Atomian Generals, and Bishop Mark, Pion, and the
     # others") is its own canon with its own day -- see _MARK_CANON below.
     "Sts. Atom the General and His Soldiers",
     ["Wisdom 6.12-21", "Isaiah 18.7-19.7",
      "St. Paul's Second Epistle to the Corinthians 4.10-5.5", "John 16.1-5"]),
    ("sukiasian", -61, False,
     "Sts. Sukias and His Companion Martyrs",
     ["Proverbs 22.1-12", "Isaiah 56.6-7",
      "St. Paul's Epistle to the Hebrews 11.32-40", "Luke 12.4-8"]),
    ("voskian", -59, False,
     "Sts. Voski and the Voskian Priests",
     ["Proverbs 24.1-12", "Jeremiah 30.18-22",
      "St. Paul's Second Epistle to Timothy 3.10-12", "Matthew 5.1-12"]),
    ("ghevond", -54, False,
     "Sts. Ghevond and the Ghevondian Priests",
     ["Wisdom 5.16-23", "Isaiah 35.1-2", "Isaiah 61.6-7",
      "St. Peter's First Epistle General 1.3-9", "Luke 12.4-10"]),
)
_PRELENT_OFFSETS = frozenset(off for _, off, _, _, _ in _PRELENT_COHORT)

# The Mark/Pionius canon has its OWN day, one week after the Atomian Generals'.
#
# First Volume p.465 sets it out as a canon in its own right -- «Երկուշաբաթ. սրբոցն՝
# Մարկոսի եպիսկոպոսին, Պիոնի քահանային, Կիւրղի եւ Բենիամինի սարկաւագացն, եւ վկայիցն
# Աբդլմսեհի, Որմզդանայ եւ Սայենի» -- on its own MONDAY, with its own complete propers
# (Zech 8.1-3, Rom 8.28-39, John 15.17-21), a full week after the Generals' Monday on p.464
# (Isaac Parthev's Saturday and a Sunday fall between). The validated table serves that day
# at Easter-55 with those three readings verse for verse.
#
# It is deliberately NOT a cohort member here: the table already covers it, and the cohort
# outranks the table, so adding it would move 24 days off a validated reading to restate the
# same feast. What it needs from the cohort is only the case where its own day is taken --
# then the Second Volume packs it back onto the Generals, per its preface (Sixth).
#
# The book attests that packing directly, in 3 of the 36 year-type calendars, and in each
# one Easter-55 is occupied:
#
#   taregir Ձ (p.593, Julian Easter Apr 7)  Generals Feb 4   -55 = Feb 11, Vardanank
#   taregir Ճ (p.597, Julian Easter Apr 9)  Generals Feb 6   -55 = Feb 13, Ghevondians
#   taregir Մ (p.599, Julian Easter Apr 10) Generals Feb 7   -55 = Feb 14, the Presentation
#
# The other year-types that name a companion beside the Generals name a different one
# (Theodore p.573, the Sukiasians pp.613/615) and do not mention this canon at all.
#
# So the cohort packs it onto the Generals unconditionally and _drop_owned_companions takes
# it back off wherever the year served its own day -- the general form of the same rule, so
# the cohort does not carry a second copy of the condition. Over 2001-2027 the packing
# survives in 2012 and 2023, the two years a fixed civil date (Feb 13) takes Easter-55, and
# those are exactly the two years sacredtradition.am prints both names on the Generals' day.
# See dev/audit_duplicate_commemorations.py, docs section 7b, and
# docs/sources/tonatsooyts-prelent-cohort.md.
_MARK_CANON = ("Sts. Mark the Bishop of Arethusa, Pionius the Priest of Smyrna, Cyril and "
               "Benjamin the Deacons, and Martyrs Abd al-Masih, Ormistan and Sayen")


@functools.lru_cache(maxsize=None)
def _prelent_cohort_layout(year):
    """Map {date: (id, label, readings)} for the pre-Lent cohort in ``year``.

    Feasts are laid at their fixed Easter offsets. A feast whose slot is taken by a
    higher feast (the transferred John the Forerunner, or the Feb-14 Presentation) is
    handled per rank: the senior Generals (Sargis/Atom) shift to the next cohort slot and
    win the merge (senior placed first via setdefault); the juniors abstain. The embedded
    Presentation-eve (Feb 13) is left to the embedded composite.

    The Mark/Pionius canon is packed onto the Atomian Generals' day; where the year gives
    it its own day, :func:`_drop_owned_companions` takes it back off -- see the note there.
    """
    e = calculate_gregorian_easter(year)
    blocked = {_john_forerunner_date(year), datetime.date(year, 2, 14)}
    layout = {}
    for sid, off, may_shift, label, reads in _PRELENT_COHORT:
        label = _catalog_text(sid, label)
        if sid == "atom":
            label = ObservanceName.parse(label).with_tail(
                _catalog_text("mark_the_bishop_pionius", _MARK_CANON)).render()
        d = e + datetime.timedelta(days=off)
        if (d.month, d.day) in EMBEDDED_FIXED:
            continue                                    # co-celebrates via embedded composite
        if d in blocked:
            if not may_shift:
                continue                                # junior feast: absorbed, abstain
            d2 = d + datetime.timedelta(days=1)
            while (d2.weekday() not in _SAINT_WD or d2 in blocked
                   or (d2.month, d2.day) in EMBEDDED_FIXED):
                d2 += datetime.timedelta(days=1)
            if (d2 - e).days not in _PRELENT_OFFSETS:
                continue                                # shifted off the cohort entirely
            d = d2
        if d in layout:
            # Two canons land on one day. The source prints both -- "Saint Sargis ... and
            # Saints Atom and his soldiers" -- so serve both as separate components so
            # each resolves to its own observance id. The senior keeps the day's id and
            # its readings; only the name grows, so a merge cannot move a reading.
            senior_id, senior_label, senior_reads = layout[d]
            merged = ObservanceName.parse(senior_label).with_tail(label).render()
            layout[d] = (senior_id, merged, senior_reads)
            continue
        layout[d] = (sid, label, reads)                 # senior is placed first
    return layout


def _prelent_cohort(d):
    """Source-derived pre-Lent cohort feast for ``d``: (id, label, readings) or None."""
    return _prelent_cohort_layout(d.year).get(d)


def _prelent_cohort_confidence(d):
    """``Confidence`` of a pre-Lent cohort day.

    ``source-derived``: the canon's readings are the First Volume's (pp.464-465, every
    chapter numeral and verse number checked on the line images) and its day is the one
    the First Volume's order gives, which the Second Volume's calendar for the year type
    either leaves alone or moves the way the layout does.

    ``best-guess`` on the few days where that calendar sets the day out differently from
    the layout. The layout does not model them; the Second Volume's own rows do, and
    _tier_second_volume_row serves those above this tier, so this answer is reached only
    where second_volume_cycles.json is absent (see
    docs/sources/verification-verify-prelent.md):

      * Դ (Easter-70 = Jan 14): the Nativity of John the Forerunner takes Sarkis's
        Saturday and Sarkis joins the Atomians on Monday (p564.023-030); the layout
        still keeps Sarkis on the Saturday.
      * Ս (Feb 14 = Easter-64): the joint Monday is printed "of the Atomian Generals,
        and of Sarkis" (p619.064-065), Atomians first; the layout reads Sarkis's proper.
      * Ը (Feb 14 = Easter-43): St. Theodore joins the Atomians (p573.049-050).
      * Ձ (Feb 14 = Easter-52): Mark/Pionius join the Atomians (p593.010-012).
      * Ո (Feb 14 = Easter-59): the Voskians join the Sukiasians (p608.018-019).

    On the last three the readings served are those of the first-named canon, which is
    what sacredtradition.am reads on every joint day it publishes; what is unsettled is
    the second canon's name and whether anything of its proper is read."""
    e = calculate_gregorian_easter(d.year)
    off = (d - e).days
    feb14 = (datetime.date(d.year, 2, 14) - e).days
    unmodelled = {-64: (-62,), -43: (-62,), -52: (-62,), -59: (-61,)}.get(feb14, ())
    if _fast_of_catechumens_eve(d.year) == datetime.date(d.year, 1, 14):
        unmodelled = (-64, -62)
    return "best-guess" if off in unmodelled else "source-derived"


# Date windows (days relative to anchor) where each keyspace may apply, to keep
# far-away dates from matching an anchor by coincidence. Winter keyspaces use
# string grid keys and are self-guarded (only emitted inside their window), so
# they carry no numeric guard (None).
WINDOWS = {
    "C": None,
    "CF": None,
    "AnnE": None,
    "PrLE": None,
    "EB": None,
    "E": (-72, 116),
    "AS": (-14, 27),
    "EX": (-9, 60),
    "HEB": None,
    "HEpB": None,
    "HE": (0, 60),
    "HEp": (40, 75),
    "TH": (-46, 40),
    "THp": (320, 380),
}
WINDOWS.update({ks: None for ks in WINTER_KS})
WINDOWS.update({ks: None for ks in HINGE_KS})

# Resolution precedence (first match wins): immovable feasts, then the
# solar/Easter anchored cycles, then the winter grid slots, then the generic
# Theophany/Heesnak season counts.
PRECEDENCE = (["C", "CF", "AnnE", "PrLE", "EB", "E"] + WINTER_KS + HINGE_KS
              + ["AS", "EX", "HEB", "HE", "HEpB", "HEp", "TH", "THp"])

# Keyspaces whose keys are integers (day-offsets); all others are string keys.
INT_KEYSPACES = {"E", "AS", "EX", "HE", "HEp", "TH", "THp"}

# Human-readable season label per keyspace, refined by offset for the Easter core.
_KS_SEASON = {
    "C": "Immovable Feast",
    "CF": "Feast",
    "AnnE": "Annunciation",
    "PrLE": "Eve of the Presentation of the Lord",
    "AS": "Assumption Cycle",
    "EX": "Exaltation of the Cross Cycle",
    "HE": "Advent (Heesnak)",
    "HEp": "Advent (Heesnak)",
    "TH": "Season after Nativity",
    "THp": "Advent / Nativity Fast",
    # Winter grid slots:
    "AdvSun": "Advent (Heesnak)",
    "AdvSunL": "Advent (Heesnak)",
    "AdvSunB": "Advent (Heesnak)",
    "AoF": "Fast of Advent",
    "AdvFer": "Advent (Heesnak)",
    "AdvFerL": "Advent (Heesnak)",
    "AdvFerB": "Advent (Heesnak)",
    "AdvSat": "Advent (Heesnak)",
    "AdvSatB": "Advent (Heesnak)",
    "AdvSatL": "Advent (Heesnak)",
    "AdvSatBL": "Advent (Heesnak)",
    "PnOct": "Feast of the Naming of the Lord",
    "PnJohn": "Season after Nativity",
    "PnSaint": "Season after Nativity",
    "PnSaintB": "Season after Nativity",
    "PnSaintMD": "Season after Nativity",
    "PnEveN": "Eve of the Fast of Catechumens",
    "PnEve": "Eve of the Fast of Catechumens",
    "PnSun": "Season after Nativity",
    "PnSunL": "Season after Nativity",
    "PnSunB": "Season after Nativity",
    "PnFer": "Season after Nativity",
    "PnFerF": "Season after Nativity",
    "PnFerL": "Season after Nativity",
    "PnFerB": "Season after Nativity",
    "PnSat": "Season after Nativity",
    "PnSatL": "Season after Nativity",
    "PnSatBL": "Season after Nativity",
    "PnSatB": "Season after Nativity",
    # Summer/autumn hinge slots:
    "TrEve": "Eve of the Fast of the Assumption",
    "AsEve": "Eve of the Fast of the Holy Cross",
}
_KS_SEASON.update({ks: "After Transfiguration"
                   for ks in ("TrSun", "TrSunL", "TrFer", "TrFerL", "TrSaintMD",
                              "TrSaintB", "TrSaint", "TrSat", "TrSatL", "TrSatB",
                              "TrSatBL")})
_KS_SEASON.update({ks: "After the Assumption"
                   for ks in ("AsSun", "AsSunL", "AsFer", "AsFerL", "AsSaintMD",
                              "AsSaintB", "AsSaint", "AsSatMD", "AsSat", "AsSatL",
                              "AsSatB", "AsSatBL")})
_KS_SEASON.update({ks: "After the Exaltation of the Cross"
                   for ks in ("ExSun", "ExSunL", "ExFer", "ExFerL", "ExSaintMD",
                              "ExSaintB", "ExSaint", "ExSatMD", "ExSat", "ExSatL",
                              "ExSatB", "ExSatBL")})


def _easter_season(offset: int) -> str:
    # Before the Barekendan of the Catechumens (Easter-70) the winter days are still
    # counted after the Nativity: the print numbers the Sundays from the first after
    # January 13 (p459.077) up to that Barekendan (p591.005, p593.005, p608.016), and
    # Pre-Lent begins with it. An Easter key below -70 only ever lands after the octave
    # (January 19 to February 9 in 1924-2532), where the winter grid says the same.
    if offset < -70:
        return "Season after Nativity"
    if offset <= -64:
        return "Pre-Lent"
    if -63 <= offset <= -50:
        return "Pre-Lenten Fast"
    if -49 <= offset <= -8:
        return "Great Lent"
    if -7 <= offset <= -1:
        return "Holy Week"
    if offset == 0:
        return "Easter"
    if 1 <= offset <= 49:
        return "Eastertide (Hinank)"
    if 50 <= offset <= 97:
        return "After Pentecost"
    return "After Transfiguration"


def season_for(keyspace: str, key) -> str:
    if keyspace == "E":
        return _easter_season(key)
    if keyspace == "EB":                        # "band:offset" -> Easter season
        return _easter_season(int(str(key).split(":")[1]))
    if keyspace == "AnnE" and str(key).startswith("04-06:"):
        # The eve (April 6) has an AnnE coordinate only so its readings can ship validated;
        # the day is the movable day's, with a նախատօնակ and no reading in its evening, "on
        # whatever day it falls" (p486.057-064). Its season is the movable day's.
        return _easter_season(int(str(key).split(":")[1]))
    if keyspace in ("HEB", "HEpB"):
        return "Advent (Heesnak)"
    return _KS_SEASON.get(keyspace, "Ordinary Time")


# --------------------------------------------------------------------------- #
# Embedded validated table
# --------------------------------------------------------------------------- #

def _load_table():
    try:
        with open(DATA_PATH, encoding="utf-8") as f:
            raw = json.load(f)
    except FileNotFoundError:
        return {}
    tables = raw.get("tables", {})
    # JSON object keys are strings; integer-keyed keyspaces need int keys, while
    # civil-date and winter-grid keyspaces stay string-keyed.
    out = {}
    for ks, entries in tables.items():
        if ks in INT_KEYSPACES:
            out[ks] = {int(k): v for k, v in entries.items()}
        else:
            out[ks] = entries
    return out


_TABLES = _load_table()


# Easter-offset keys (E, EB) and the weeks after the Transfiguration
#
# Those weeks are counted to the Assumption as much as from Easter -- the First Volume
# prints three of them and its rubric adds or drops weeks "as the year-letter shows"
# (p519.041-049) -- so the same Easter offset is a different day in years whose interval
# differs. The E window runs to +116 and the table carries EB keys that far. A pn_len
# band of the EB sub-key usually holds a single interval, but not always: Easter April 14
# (and leap April 13) shares band 5 with April 15-17, whose fast begins a week sooner, so
# those years were being served the Council of Ephesus, the eve and four days of the Fast
# of the Assumption a week early. Their section, Ո, has a three-week interval read from
# the First Volume, the Third Sunday on August 4, the eve of the fast on August 11 and the
# fast from August 12 (p608.043-059).
#
# So an Easter-offset key is not consulted for an ordinary day of these weeks -- one after
# the Transfiguration and before the Saturday that precedes the eve of the fast. The hinge
# keyspaces (Tr*), which carry the interval, hold those days, and over 2001-2532 they give
# the same name and readings on every one of them except the days above. From that
# Saturday on, the keys are left as they were: there they agree with the hinge keys in
# every year and carry the reference calendar's fuller name for the eve.
def _easter_keys_apply(keyspace, d) -> bool:
    if keyspace not in ("E", "EB"):
        return True
    a = _hinge_anchors(d.year)
    return not (a["TR"] < d < a["SUMMER_EVE"] - datetime.timedelta(days=1))


# A Wednesday or Friday after the Nativity octave is read by its own ordinal
#
# The after-octave pattern counts its Wednesdays and Fridays by their own ordinal: «Առաջին
# ուրբաթ», «Երկրորդ ուրբաթ» (p460.005, p460.026), the n-th Friday after the octave reading
# the n-th Friday's set. The forward Wednesday/Friday key (PnFerF, emitted only on a
# Wednesday or Friday from January 14 to the eve of the Fast of the Catechumens) carries
# that ordinal. The Easter-band key (EB) does not: it is shared by year types whose
# windows open on different weekdays. In section Լ (Easter April 2, or April 1 in a leap
# year) the octave ends on a Friday, so Friday January 20 is the FIRST Friday (section Լ,
# p582.017-036), while in the other years of its band Easter-72 is the second; EB 2:-72
# served the Second Friday's set there, and the First Friday was read on no day. So on
# these days the ordinal key is consulted first. It changes 16 days in 1924-2532 and none
# in the reference cache's years.
_PRECEDENCE_AFTER_OCTAVE_WEEKDAY = (
    [ks for ks in PRECEDENCE[:PRECEDENCE.index("EB")]] + ["PnFerF"]
    + [ks for ks in PRECEDENCE[PRECEDENCE.index("EB"):] if ks != "PnFerF"])


def _precedence_for(cs) -> list:
    """The keyspace order for a date with coordinates ``cs``: :data:`PRECEDENCE`, with the
    after-octave Wednesday/Friday ordinal ahead of the Easter keys where it applies."""
    return _PRECEDENCE_AFTER_OCTAVE_WEEKDAY if "PnFerF" in cs else PRECEDENCE


def _lookup(d: datetime.date, tables=None):
    if tables is None:
        tables = _TABLES
    cs = coords_for(d)
    for ks in _precedence_for(cs):
        if ks not in tables:
            continue
        if ks == "C":
            m, dd = cs["C"]
            key = f"{m:02d}-{dd:02d}"
        else:
            if ks not in cs:           # winter keyspace not applicable to this date
                continue
            if not _easter_keys_apply(ks, d):
                continue
            key = cs[ks]
            win = WINDOWS[ks]
            if win is not None and not (win[0] <= key <= win[1]):
                continue
        entry = tables[ks].get(key)
        if entry:
            return ks, key, entry
    return None, None, None


# --------------------------------------------------------------------------- #
# Reading kind (ReadingsRefs' "kind")
# --------------------------------------------------------------------------- #

# Each SERVED (NKJV) head's kind of book. Stated per head, not matched on a prefix: "1 John"
# is an epistle, "John" a gospel. Every other head the parser knows is an Old Testament
# book (the deuterocanonical Wisdom, Baruch, Judith, 2 Maccabees and Azariah among them).
_GOSPEL_BOOKS = frozenset({"Matthew", "Mark", "Luke", "John"})
_EPISTLE_BOOKS = frozenset({
    "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians", "Philippians",
    "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus",
    "Philemon", "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John",
    "Jude"})


def _reading_kind(book: str) -> str:
    """``gospel``, ``acts``, ``epistle`` or ``old_testament``, for a served book head."""
    if book in _GOSPEL_BOOKS:
        return "gospel"
    if book == "Acts":
        return "acts"
    if book in _EPISTLE_BOOKS:
        return "epistle"
    # Revelation is neither: the Տօնացոյց reads none of it, so no served head is Revelation.
    return "old_testament"


# --------------------------------------------------------------------------- #
# Localization (English -> Armenian names)
# --------------------------------------------------------------------------- #

def _load_json_map(path):
    """Load a shipped JSON data map, degrading to {} if the file is absent.

    Absent is a supported state for every optional data file here (a thin checkout, a wheel
    built without one): the caller then falls back to English. A file that exists but is
    malformed is NOT swallowed -- that is a build error, and failing at import beats serving
    half a corpus.
    """
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


_BOOK_NAMES_HY = _load_json_map(BOOK_NAMES_HY_PATH)


_OBSERVANCE_CATALOG = ObservanceCatalog.load(OBSERVANCE_CATALOG_PATH)

_OBSERVANCE_ID_BY_READINGS = _load_json_map(OBSERVANCE_READINGS_INDEX_PATH)


def _catalog_text(sid, default, lang="en"):
    """The catalog's current text for ``sid``, or ``default`` if the catalog (or this id)
    is absent -- the same degrade-to-literal convention every other data file already
    uses. Lets a hand-written literal stay a correct fallback for a thin install while a
    full checkout always serves the live, renamed text: a TSV rename of one of these
    literal-served observances (the pre-Lent cohort, a fixed civil date, an extreme-early-
    Easter composite) reaches this call with no engine.py edit.

    Kept as a module function over :meth:`ObservanceCatalog.text_of` because it reads the
    CURRENT catalog: eight call sites want whatever ``_OBSERVANCE_CATALOG`` is bound to
    now, not whatever it was bound to when they were defined."""
    return _OBSERVANCE_CATALOG.text_of(sid, default, lang)


def _observance_id_from_readings(readings, kind):
    """A stable key for an offset-determined observance, derived from its own (immutable)
    readings rather than its (renameable) display text -- never needs freezing or
    snapshotting, since recomputing it from the same readings always reproduces the same
    value.

    ``kind`` ("position" or "eve") is folded into the hash because the two can share a
    day's readings by CONSTRUCTION, not coincidence: Pentecost+21 is a Sunday every year
    (21 is a multiple of 7), so "Third Sunday after Pentecost" and "Eve of Fast of St.
    Gregory the Illuminator" always carry identical readings. Without ``kind`` the two
    would permanently collide; with it, each resolves independently in its own namespace.
    """
    return hashlib.sha1((kind + "|" + "|".join(readings)).encode()).hexdigest()[:12]


def _observance_id_from_coordinate(akey, offset, kind):
    """A stable key for an observance identified by its calendar COORDINATE rather than
    its readings -- an aliturgical day with nothing to hash (see
    :func:`_position_coordinate`), or a day whose readings a fixed civil feast has taken
    over (see :func:`_eve_coordinate`).

    Namespaced away from :func:`_observance_id_from_readings` by the ``"coord|"`` prefix,
    so the two hash spaces cannot collide with each other by construction, not just by
    luck. ``kind`` is folded in for the same reason it is there -- and here the collision
    is not hypothetical: Pentecost+21 is the coordinate of BOTH "Third Sunday after
    Pentecost" and "Eve of Fast of St. Gregory the Illuminator", the same pair the
    readings hash already has to separate, and for the same underlying reason (21 is a
    multiple of 7, so the eve is always that Sunday).
    """
    return hashlib.sha1(f"coord|{kind}|{akey}|{offset}".encode()).hexdigest()[:12]


def _resolve_generated_text(default_text, readings, kind, coordinate=None, declared=None):
    """``default_text`` (a position/eve label's literal template output), or the catalog's
    current text for it if ``readings`` (or, failing that, ``coordinate``) identifies a
    served, catalogued observance.

    ``readings`` is ``None`` for every caller that wants the literal calendar-rule text
    (the dev verification scripts, which check the rule itself against source evidence, not
    whatever override is currently being served) -- resolution only happens for the real
    serving path, ``compute_armenian_lectionary``. ``kind`` is "position" or "eve"; see
    :func:`_observance_id_from_readings`.

    ``coordinate`` -- ``d``'s ``(akey, offset)``, from :func:`_position_coordinate` or
    :func:`_eve_coordinate` -- is tried when the readings lookup finds nothing, either
    because there were no readings to hash (an aliturgical day) or because the hash
    missed. A miss used to be treated as "not one of the observances this mechanism
    covers", and the coordinate was withheld; but the far commoner cause is a fixed civil
    feast outranking the day and replacing its readings wholesale, which says nothing
    about whether the label is that observance -- it plainly still is, and the engine is
    still serving its text. What that reading DOES mean is that the day's readings are no
    longer evidence, so the coordinate is asked instead.

    The two keys are not equally strong and are not treated as though they were. A
    readings hit is per-occurrence evidence: readings come from the validated table,
    independent of the rule that emitted the label. A coordinate hit only restates that
    the rule fired here. Its backing is rule-level -- ``dev/verify_position_labels.py``
    (6,216 matched, 0 MISMATCH, 0 EXTRA) and ``dev/verify_eve_labels.py`` (338/338) --
    so the caller applies it under a guard rather than unconditionally; see
    :func:`_apply_position_label`.
    """
    sid = _resolve_generated_id(readings, kind, coordinate, declared)
    return _OBSERVANCE_CATALOG.text_of(sid, default_text) if sid else default_text


def _resolve_generated_id(readings, kind, coordinate=None, declared=None):
    """The observance a generated position/eve label names, by readings then coordinate.

    The id half of :func:`_resolve_generated_text`, split out because the BUILD needs it
    and the text is no use there. A build asking "does this label have a row" by matching
    its literal template text against the TSV gets the wrong answer the moment the label is
    renamed -- the literal stops matching any approved name, and the build reports a served
    observance as unregistered. The id does not move (ids are stated, not derived --
    CLAUDE.md), so the build asks for that instead. See dev/build_observance_catalog.
    """
    # A DECLARED id outranks both inferences. The family table states it (an eve carries
    # its own -- engine._EVE_FAMILIES/_EVE_CIVIL), where readings and coordinate only ever
    # infer it, and the index they infer through is itself built from display text. That
    # matters where neither inference can reach: the Advent eve is Heesnak itself, whose
    # readings vary and whose coordinate is one of two ((EX, 63) or (EX, 70)), so it has
    # no index entry at all and a rename of it used to reach nothing.
    if declared:
        return declared
    sid = None
    if readings:
        sid = _OBSERVANCE_ID_BY_READINGS.get(_observance_id_from_readings(readings, kind))
    if sid is None and coordinate:
        sid = _OBSERVANCE_ID_BY_READINGS.get(
            _observance_id_from_coordinate(*coordinate, kind=kind))
    return sid


def generated_observance_id(d: datetime.date, kind: str):
    """The DECLARED observance id of ``d``'s generated position or eve label, or ``None``.
    ``kind`` is "position" or "eve".

    The one entry point a BUILD asks. Not the serving path's full precedence: that is
    :func:`_resolve_generated_id` (declared, then a readings hash, then a calendar
    coordinate), and only its first term is sound at build time.

    Why the build takes the declared term alone. Both inferences read
    ``_OBSERVANCE_ID_BY_READINGS``, which is *itself an artifact of the previous build* and
    is keyed, ultimately, off display text. A build that leaned on it would be resolving the
    new catalog through the old one -- so a rename that dropped a label from the index would
    quietly drop it again on the next rebuild, each build inheriting the last one's blind
    spot. The declared id is stated beside the rule that fires (:data:`_POSITION_IDS`,
    :data:`_EVE_FAMILIES`/:data:`_EVE_CIVIL`) and is the only thing about a label a rename
    cannot move, so it is what the build must key on. Every generated label in range has
    one; ``tests/test_build_registration.py`` asserts that, because this function returning
    ``None`` is what would silently strand a rename.

    The serving path keeps both inferences: there the index is per-occurrence evidence
    produced independently of the rule, which is worth having on top of the declaration.
    """
    if kind == "eve":
        return _eve_observance_id(d)
    if kind != "position":
        raise ValueError(f"kind must be 'position' or 'eve', not {kind!r}")
    return _position_observance_id(d)


# Reverse lookup: a served English component -> its stable id. Built once at import time.
#
# One entry per component, because the catalog holds no two observances under the same
# English text -- an invariant dev/build_observance_catalog.py enforces and
# tests/test_language.py pins. It has not always held: the source heads the five weekdays
# of the Fast of St. Gregory the Illuminator with their ordinal in Armenian but printed a
# bare "Fast day" in English, one string standing for six observances, and the id had to be
# recovered from the DATE. That is registered as a repair now
# (source_corrections.named_fast_label), which is what lets this be a plain dict.
# Display text -> its own {en, hy}, and display text -> the OBSERVANCE it names. One key
# set, because one observance is one CANON: where the source prints a longer or shorter
# companion list for the same liturgical day, that is the Tonats'oyts packing several First
# Volume canons onto one line, not one observance under two names. The packed line is a
# _OBSERVANCE_SEP join whose components each resolve here on their own
# (docs/observance-name-corrections.md section 7).
#
# The reverse indexes this comment used to introduce live in ObservanceCatalog now, built
# in its constructor from the entries it holds. There is no separate index to keep in step
# with the catalog, so the identity-check-and-rebuild accessors that used to stand here --
# and their coupling into _canons_with_own_day's cache -- are gone rather than relocated.

# Split a reading citation into (book head, "chapter.verse" tail). The tail is
# language-independent, so translating a reading is just swapping the head.
_READING_SPLIT_RE = re.compile(r"^(.*?)(\d+[.:]\d.*)$")


def _translate_reading(ref: str, book_map: dict) -> str:
    """Return ``ref`` with each piece's book name in the target language (a piece is
    unchanged if its head is not in ``book_map`` or it carries no chapter.verse tail).
    A composite's pieces ("Song of Solomon 8.14, Song of Solomon 9.1-6") each carry
    their own head; Azariah's "Azariah. 1-68" has no chapter.verse tail and stays."""
    def piece(p: str) -> str:
        m = _READING_SPLIT_RE.match(p.strip())
        if not m:
            return p
        head, tail = m.group(1).strip(), m.group(2).strip()
        hy = book_map.get(head)
        return f"{hy} {tail}" if hy else p
    return ", ".join(piece(p) for p in ref.split(", "))


# Book vocabulary for structured citation parsing (ReadingsRefs), in SERVED heads (the
# NKJV names of book_names.py): ReadingsRefs is parsed from the served citations, so a
# source head that escaped the rename fails to parse rather than being served. Every
# source head that appears in a served reading is a key of _BOOK_NAMES_HY, except
# Azariah -- the sole apocryphal fragment with no book-level Armenian rendering of its
# own (it is composed from Daniel 3:24-90 in the Armenian corpus). Longest names first,
# so a prefix match picks the more specific book.
_CITATION_BOOKS = sorted({served_head(h) for h in _BOOK_NAMES_HY} | {"Azariah"},
                         key=len, reverse=True)

# The numeric tail of a citation, e.g. "9.1-10.2", "3.1-23", "1.1", or (Azariah's
# single-chapter book) "1-68". A missing chapter defaults to 1; a missing end defaults
# to the start (single verse); an end verse with no chapter of its own shares the start
# chapter (same-chapter range).
_CITATION_TAIL_RE = re.compile(
    r"^(?:(?P<start_chapter>\d+)\.)?(?P<start_verse>\d+)"
    r"(?:-(?:(?P<end_chapter>\d+)\.)?(?P<end_verse>\d+))?$")


def _parse_citation_ref(citation: str) -> list:
    """Parse an English reading citation into one structured dict per sub-reference.

    A composite citation -- "Daniel 3.1-23, Azariah. 1-68", and a Song of Songs reading
    with the Armenian addition after 8:14, served as chapter 9 ("Song of Solomon 8.14, Song
    of Solomon 9.1-6") -- splits on ", " into multiple dicts that all
    carry the original, unsplit ``citation`` string, the back-pointer that keeps them
    aligned to their shared entry in ``ReadingsList``.
    """
    refs = []
    for piece in citation.split(", "):
        piece = piece.strip()
        book = next((b for b in _CITATION_BOOKS if piece.startswith(b)), None)
        if book is None:
            raise ValueError(f"unrecognized book in citation {citation!r}")
        tail = piece[len(book):].lstrip(". ").strip()
        m = _CITATION_TAIL_RE.match(tail)
        if not m:
            raise ValueError(f"unparseable verse range in citation {citation!r}: {tail!r}")
        start_chapter = int(m.group("start_chapter") or 1)
        start_verse = int(m.group("start_verse"))
        if m.group("end_verse") is None:
            end_chapter, end_verse = start_chapter, start_verse
        else:
            end_chapter = int(m.group("end_chapter") or start_chapter)
            end_verse = int(m.group("end_verse"))
        refs.append({
            "book": book,
            "start_chapter": start_chapter,
            "start_verse": start_verse,
            "end_chapter": end_chapter,
            "end_verse": end_verse,
            "citation": citation,
        })
    return refs


_SPAN_KEYS = ("book", "start_chapter", "start_verse", "end_chapter", "end_verse")


def _build_readings_refs(readings_list: list) -> list:
    """One structured entry per citation of ``readings_list`` (English citation strings as
    served in ``ReadingsList``, i.e. with NKJV heads), in its order; ``[]`` in, ``[]`` out.

    Each entry is ``{"book", "start_chapter", "start_verse", "end_chapter", "end_verse",
    "citation", "ranges"}``. ``ranges`` lists every range the citation names, as
    :func:`_parse_citation_ref` splits it, each with the five span keys; the top-level span
    is ``ranges[0]``. A citation of several pieces (``"Song of Solomon 8.14, Song of Solomon
    9.1-6"``, ``"Malachi 4.5-6, Malachi 4.4"``) names one range per piece.
    :func:`_readings_refs` adds ``kind`` and the alignment's keys."""
    refs = []
    for citation in readings_list:
        ranges = [{k: r[k] for k in _SPAN_KEYS} for r in _parse_citation_ref(citation)]
        refs.append({**ranges[0], "citation": citation, "ranges": ranges})
    return refs


def _readings_refs(readings_list: list, printed: Optional[list] = None,
                   aligned: Optional[list] = None, language: str = "en",
                   corrections: Optional[list] = None) -> list:
    """``ReadingsRefs``: :func:`_build_readings_refs` with each entry's ``kind``, the kind of
    its first range's book. One entry per ``ReadingsList`` entry, in its order.

    ``readings_list`` is the served list, at the 1895 bases. ``printed`` is the print's
    citation of each (served as ``printed``; ``readings_list`` itself if not given), and
    ``aligned`` each one's :class:`alignment.Aligned` (or ``None``), which gives
    ``mid_verse`` and, in ``language``'s column, ``alignment``; both are ``None`` where it
    is ``None``."""
    printed = readings_list if printed is None else printed
    aligned = [None] * len(readings_list) if aligned is None else aligned
    corrections = [None] * len(readings_list) if corrections is None else corrections
    col = _alignment.LANGUAGE_COLUMNS[language]
    return [{**{k: ref[k] for k in (*_SPAN_KEYS, "citation")},
             "printed": p, "correction": c,
             "kind": _reading_kind(ref["book"]), "ranges": ref["ranges"],
             "mid_verse": a.mid_verse if a else None,
             "alignment": a.targets[col] if a else None}
            for ref, p, a, c in zip(_build_readings_refs(readings_list), printed, aligned,
                                    corrections)]


# Which service each reading is read in, from the printed Տօնացոյց's rubrics (#80); see
# reading_services.py. Both degrade to empty: every reading then has no service.
_READING_SERVICES = ReadingServices.load()
_SERVICE_CATALOG = load_catalog()
# The readings the print appoints that are not scripture, and where (#135); see
# non_scripture_readings.py. Degrades to empty: no day then serves one.
_NON_SCRIPTURE_READINGS = NonScriptureReadings.load()
# The psalms the print has sung in a service (3.1.0, #88); see psalm_cues.py, and
# reading_services.json's ``psalms`` for where. Degrades to empty: no day then sings one.
_PSALM_CUES = PsalmCues.load()
# The Sunday morning office's Myrrhbearers' and Healing Gospels (#85, #128); see
# office_gospels.py. Degrades to empty: no day then serves one.
_OFFICE_GOSPELS = OfficeGospels.load()
# The day's offices in the order the book reads them, for placing a group only a reading
# that is not scripture opens (the Sons of Thunder's morning, before its Midday).
_DAY_ORDER = ("night", "morning", "midday", "evening")


def _annunciation_service_order(entries) -> Optional[list]:
    """The order of the services on a day the Annunciation joins to a movable day, or
    ``None`` on any other day (the services then come in the order the day first reaches
    them).

    The day's own order of offices governs, and the feast's readings join it. The Canon of
    the Annunciation reads the feast's Book and Gospel inside the day's morning office: on
    Palm Sunday, Great Thursday, Great Friday, Great Saturday and Easter "before the
    Blessing ... and then begin the day's own order" (p487.009-017; by inferred rule IR-16
    once, at the start of the day's first office, as the register pairs those days); on
    Lazarus Saturday and Great Monday to Wednesday after the day's Blessing, Book and
    Gospel (p487.017-028); in
    the Fifty Days with the day's Gospel after the feast's Book and Gospel (p487.028-031),
    and on the Sunday of the World Church with the Andastan's Book and Gospel between them
    (p487.031-036). ``ReadingsList`` (:func:`_annunciation_composite`) already lists the
    readings in that order, so within a service the entries keep theirs. What the order of
    the entries does not give is the order of the services: the day's offices that come
    before its morning, as Great Friday's night vigil (p477.004, before its morning office
    at p477.089), and Great Thursday's Absolution at the third hour (p474.087) before the
    Midday at the sixth (p475.086). So the services are the day's, in the day's order, and a
    service only the feast has (under IR-16, the night of Palm Sunday, Great Saturday and
    Easter, which serves no reading of the day's own) comes after the feast's service
    before it, or first."""
    def order_of(es):
        return list(dict.fromkeys(e.assignment.service for e in es if e.assignment))
    feast = [e for e in entries if e.citation in _ANNUNCIATION_PROPER_SERVED]
    day = [e for e in entries if e.citation not in _ANNUNCIATION_PROPER_SERVED]
    if not feast or not day:
        return None
    order = order_of(day)
    before = None
    for sid in order_of(feast):
        if sid not in order:
            order.insert(order.index(before) + 1 if before is not None else 0, sid)
        before = sid
    return order


def _named(kind: str, sid, language: str):
    """``{"id", "name"}`` for a service or part id, named in ``language``; ``None`` for
    none. A catalog without the id (a thin checkout) names it by its id."""
    if sid is None:
        return None
    entry = _SERVICE_CATALOG.get(kind, {}).get(sid, {})
    return {"id": sid, "name": entry.get(language) or entry.get("en") or sid}


def _item(kind: str, index, part, basis, rules=None, lines=None) -> dict:
    """A ``Services`` item: ``{"type", "index", "part", "basis", "status", "rules",
    "lines"}``. ``rules`` and ``lines`` (3.1.0, #81) are lists, ``None`` where the data have
    none (a reading no rule gives a service, a thin install); ``status`` is set last, by
    :func:`_serve_basis`, from ``rules`` and the entry's ``correction``."""
    return {"type": kind, "index": index, "part": part, "basis": basis, "status": None,
            "rules": None if rules is None else list(rules),
            "lines": None if lines is None else list(lines)}


def _services(readings_list: list, observance_ids: list, language: str,
              entries: Optional[list] = None) -> tuple:
    """``(Services, NonScriptureReadings)``. ``Services`` is the day's services as the
    printed Տօնացոյց's rubrics give them, ``[{"id", "name", "hour", "items"}]``, each
    service's ``items`` what is read in it, in printed order; ``NonScriptureReadings`` the
    readings it appoints that are not scripture, ``[{"id", "name", "source"}]``, ``name``
    in English (:func:`_localize` names them in ``language``).

    ``readings_list`` is the served English list (NKJV heads, the print's numbers) whatever
    the response's ``language`` -- the citations ``ReadingsRefs`` carries -- and
    ``observance_ids`` the day's ``ObservanceIds``, which pick the rule where one citation
    is read in different services on different days.

    One group per service id, ``name`` in ``language``, in the order the day first reaches
    it (:func:`reading_services.groups`), or on a day the Annunciation joins, the day's own
    order (:func:`_annunciation_service_order`); then one group with ``id``, ``name`` and
    ``hour`` ``None`` holding the readings no rule covers. ``hour`` is the hour the book
    gathers the service at, or ``None``. Each item is ``{"type", "index", "part",
    "basis"}``. ``type`` says which list ``index`` points into: ``"reading"``, a place in
    ``ReadingsList`` and ``ReadingsRefs``, or ``"non_scripture_reading"``, a place in
    ``NonScriptureReadings`` (:func:`_place_non_scripture`). A reading the book reads
    again, in another service or in the same one, is its index appearing again. ``part``
    (``{"id", "name"}`` or ``None``) is the named section of the service, ``basis`` what
    sets the service (``rubric``, ``office_items``, ``default``, ``reread``, or
    ``inferred`` where inferred rule IR-16 moves the reading or IR-17 gives it a service;
    ``None`` in the last group). A service only a reading that is not scripture opens is a group whose
    ``items`` hold only that reading. ``entries``, the day's
    :meth:`reading_services.ReadingServices.entries`, is computed when not given."""
    if entries is None:
        entries = _READING_SERVICES.entries(readings_list, observance_ids)
    found = groups(entries)
    if "annunciation_to_the_virgin" in observance_ids:
        order = _annunciation_service_order(entries)
        if order is not None:
            found.sort(key=lambda g: order.index(g.service) if g.service else len(order))
    out = []
    for g in found:
        named = _named("services", g.service, language) or {"id": None, "name": None}
        out.append({
            **named,
            "hour": g.hour,
            "items": [_item("reading", e.index,
                            _named("parts", e.assignment and e.assignment.part, language),
                            e.assignment and e.assignment.basis,
                            e.assignment and e.assignment.rules,
                            e.assignment and e.assignment.lines)
                      for e in g.entries],
        })
    return out, _place_non_scripture(out, readings_list, observance_ids, language)


def _place_non_scripture(services: list, readings_list: list, observance_ids: list,
                         language: str) -> list:
    """Put the day's readings that are not scripture into ``services``' ``items``, in
    place, and return ``NonScriptureReadings``: each reading, ``{"id", "name",
    "source"}``, in the order they are placed (the catalog's), ``name`` in English.

    A placement (:class:`non_scripture_readings.Placement`) goes into its service's group:
    right after the first ``reading`` item whose printed citation is its ``after``, or at
    the head of ``items``, past any reading that is not scripture already placed there. A
    day with no group for the service gets one, holding only it, in the day's order of
    offices (``_DAY_ORDER``). One whose ``after`` reading the group does not hold is not
    placed and not listed: none in 1924-2532 (``tests/test_non_scripture_readings.py``)."""
    listed = []
    for p in _NON_SCRIPTURE_READINGS.for_day(observance_ids):
        group = next((g for g in services if g["id"] == p.service), None)
        items = group["items"] if group else []
        at = 0
        if p.after is not None:
            anchor = next((k for k, it in enumerate(items) if it["type"] == "reading"
                           and readings_list[it["index"]] == p.after), None)
            if anchor is None:
                continue
            at = anchor + 1
        while at < len(items) and items[at]["type"] == "non_scripture_reading":
            at += 1
        if group is None:
            group = {**_named("services", p.service, language), "hour": None, "items": items}
            services.insert(_new_group_place(services, p.service), group)
        items.insert(at, _item("non_scripture_reading", len(listed),
                               _named("parts", p.part, language), p.basis, p.rules, p.lines))
        listed.append(_NON_SCRIPTURE_READINGS.item(p.id, "en"))
    return listed


def _serve_psalms(services: list, readings_list: list, observance_ids: list,
                  weekday: int, language: str, entries: Optional[list] = None) -> list:
    """Put the day's psalms into ``services``' ``items``, in place, and return ``Psalms``:
    each psalm sung, ``psalm_cues.PsalmCues.item``, in the order the items reach them.

    A placement (:meth:`reading_services.ReadingServices.psalms_for`) is sung before or
    after one of the day's entries, in its service. ``before``: right before that entry's
    item, or, where only readings that are not scripture stand between it and the head of
    the group (and psalms already placed there), before those (Easter+28: Ps 96, then the
    Letter of St. Cyril, then Galatians, p492.039-042). ``after``: right after it, past the
    psalms already placed after it. A placement whose entry is not in its service's group
    is not sung: none in 1924-2532 (``tests/test_psalms.py``). A psalm a rubric has sung
    again (``basis`` ``reread``) is the same entry, so its item has the same ``index``.

    Then inferred rule IR-9 (``docs/sources/inferred-rules.md``): on a weekday of the
    Nativity fast whose Midday sings no psalm, the weekday's psalm of the other week-long
    fasts heads the Midday's items, with ``basis`` ``inferred``. Applied here, by the date's
    weekday, because a kind of day of the Nativity fast (its readings and ids) is not one
    weekday. Only ``psalm`` items are added: dropping them gives the ``items`` of 3.0.0.
    ``entries`` are the ones ``services`` was built from (:func:`_services`), computed when
    not given."""
    if entries is None:
        entries = _READING_SERVICES.entries(readings_list, observance_ids)
    # Each entry's item: a service's reading items are its entries, in order.
    by_service: dict = {}
    for j, e in enumerate(entries):
        by_service.setdefault(e.assignment.service if e.assignment else None, []).append(j)
    item_of, group_of = {}, {}
    for g in services:
        readings = [it for it in g["items"] if it["type"] == "reading"]
        for j, it in zip(by_service.get(g["id"], ()), readings):
            item_of[j], group_of[j] = it, g
    after_placed: set = set()
    sung: list = []     # (item, psalm id)

    def psalm_item(psalm_id, part, basis, rules, lines):
        it = _item("psalm", None, _named("parts", part, language), basis, rules, lines)
        sung.append((it, psalm_id))
        return it

    for p in _READING_SERVICES.psalms_for(entries, observance_ids):
        group = group_of.get(p.entry)
        if group is None or group["id"] != p.service or p.psalm not in _PSALM_CUES:
            continue
        items = group["items"]
        at = next(k for k, it in enumerate(items) if it is item_of[p.entry])
        if p.where == "before":
            b = at
            while b > 0 and items[b - 1]["type"] == "non_scripture_reading":
                b -= 1
            if b < at and all(it["type"] == "psalm" for it in items[:b]):
                at = b
        else:
            at += 1
            while at < len(items) and id(items[at]) in after_placed:
                at += 1
        it = psalm_item(p.psalm, p.part, p.basis, p.rules, p.lines)
        if p.where == "after":
            after_placed.add(id(it))
        items.insert(at, it)
    ir9 = _PSALM_CUES.ir9_psalm(observance_ids, weekday)
    midday = next((g for g in services if g["id"] == "midday"), None)
    if ir9 and midday and not any(it["type"] == "psalm" for it in midday["items"]):
        # Its lines (#81): the cue where the print gives it, the rubric IR-9 reads, and the
        # heading of the day its Midday's readings are printed under.
        first = next((it for it in midday["items"] if it["type"] == "reading"), None)
        day = first["lines"][-1:] if first and first["lines"] else []
        lines = (None if first is None or first["lines"] is None else
                 [ir9.split("#")[0], *([_PSALM_CUES.ir9_rubric] if _PSALM_CUES.ir9_rubric
                                       else []), *day])
        midday["items"].insert(0, psalm_item(ir9, None, "inferred", ("IR-9",), lines))
    # Index by first appearance in the day's order, one per psalm entry (cue): a rubric's
    # reread of another service's psalm keeps its index; a cue printed again is its own.
    index: dict = {}
    placed = {id(it): pid for it, pid in sung}
    for g in services:
        for it in g["items"]:
            if id(it) in placed:
                it["index"] = index.setdefault(placed[id(it)], len(index))
    return [_PSALM_CUES.item(pid, language) for pid in index]


def _serve_office_gospels(services: list, readings_list: list, observance_ids: list,
                          date: datetime.date, mode_number: int, language: str) -> list:
    """Put a Sunday's office Gospels into ``services``' ``morning`` group, in place, and
    return ``OfficeGospels`` (:mod:`office_gospels`): ``[]`` on any other day.

    The Myrrhbearers' Gospel heads the morning's ``items``: the office reads it after its
    «Հարց», before any reading, psalm or other item the print gives the morning (Palm
    Sunday, p471.046-053; Easter, p483.009-016; the Presentation, p463.044-051). On
    January 5 and 6 the print reads it after the day's first morning Gospel, and January
    13, whose morning runs in January 6's order, follows January 6: there it follows that
    reading (``OfficeGospels.myrrhbearers_after``). The Healing Gospel ends
    them: it is read after Psalm 112, in the place of a morning Gospel, and is served only
    where the day has none. A Sunday with no ``morning`` group gets one (:func:`_new_group_place`). Items are
    ``{type: "office_gospel", index, part: None, basis}``; nothing else moves, and
    ``ReadingsList`` and ``ReadingsRefs`` are untouched. ``readings_list`` holds the
    print's citations (NKJV heads)."""
    if any(g["id"] is None for g in services):
        return []           # readings with no service: there is no morning to read them in
    group = next((g for g in services if g["id"] == "morning"), None)
    morning = [(readings_list[it["index"]],
                _reading_kind(_parse_citation_ref(readings_list[it["index"]])[0]["book"]))
               for it in (group["items"] if group else ()) if it["type"] == "reading"]
    found = _OFFICE_GOSPELS.for_sunday(date, calculate_gregorian_easter(date.year),
                                       mode_number, observance_ids, morning)
    if not found:
        return []
    if group is None:
        group = {**_named("services", "morning", language), "hour": None, "items": []}
        services.insert(_new_group_place(services, "morning"), group)
    listed = []
    for p in found:
        it = _item("office_gospel", len(listed), None, p.basis, p.rules, p.lines)
        if p.where == "last":
            place = len(group["items"])
        elif p.after is None:
            place = 0
        else:
            place = 1 + next(k for k, x in enumerate(group["items"]) if x["type"] == "reading"
                             and readings_list[x["index"]] == p.after)
        group["items"].insert(place, it)
        listed.append(_OFFICE_GOSPELS.item(p.id, language))
    return listed


def _new_group_place(services: list, sid: str) -> int:
    """Where a new group for service ``sid`` goes: before the first group of an office
    the day reads later (``_DAY_ORDER``), else before the last, null group, else last."""
    rank = _DAY_ORDER.index(sid) if sid in _DAY_ORDER else len(_DAY_ORDER)
    for k, g in enumerate(services):
        if g["id"] is None or (g["id"] in _DAY_ORDER and _DAY_ORDER.index(g["id"]) > rank):
            return k
    return len(services)


def _resolve_observance_names(label: str, language: str) -> str:
    """Return ``label`` (a possibly OBSERVANCE_SEP-composite observance name) resolved to
    ``language`` via the id-based observance catalog: each component's already-served
    English text is mapped to its stable id, then to that id's text in ``language``.

    This is the late, single resolution point the observance-catalog id refactor exists
    to create -- everywhere upstream (the table, the saint schedule, the position/eve
    generators) still computes English text exactly as before; only here does that text
    become an id and get translated. A component with no catalog entry (a placeholder
    sentinel like "(commemoration)", or the catalog absent in a thin checkout) is left in
    English rather than dropped.
    """
    if not label:
        return label
    catalog = _OBSERVANCE_CATALOG

    def in_language(part):
        entry = catalog.names_for(part)
        return entry.get(language, part) if entry else part

    return ObservanceName.parse(label).map(in_language).render()


def _observances(label: str) -> list:
    """Each component of ``label`` as a record of its id, served name and attributes, in
    served order -- or ``[]`` if any component does not resolve.

    This is the ONE resolution of a day's name into observances; ``ObservanceIds`` is a
    projection of it (:func:`_ids_of`) rather than a second pass, so the two cannot
    disagree. The alternative was a parallel array per attribute -- ``FastIds``,
    ``CommemorationIds``, one more each time -- which is this table stored transposed:
    every consumer asking "what is true of THIS observance" had to re-join the arrays by
    membership, and every new attribute was a new top-level field. Here an attribute is a
    key, and adding one changes no field.

    All or nothing, exactly as ``ObservanceIds`` has been since 2.0.0: a partial list is
    not a key, and a list with a hole in it would silently identify a different day than
    the one served. It follows that ``[]`` has ONE meaning -- "this day did not resolve"
    -- rather than a different one per field; a `[]` that also had to mean "no fast" is
    what made the two id arrays unreadable on a thin checkout.

    Operates on ``label`` post-overlay -- :func:`_apply_position_label` /
    :func:`_apply_eve_label` have already decided which text is served (stored value or a
    catalogued rename), so this asks the catalog nothing about the calendar, only what id
    that already-resolved text names -- the same reverse lookup
    :func:`_resolve_observance_names` uses for language. ``name`` is therefore the served
    component verbatim, and :func:`_localize` rewrites it by id for ``language="hy"``, so
    joining the names always reproduces ``Liturgical Day`` in either language.
    """
    catalog = _OBSERVANCE_CATALOG
    observances = []
    for part in ObservanceName.parse(label):
        sid = catalog.id_of(part)
        if not sid:
            return []
        entry = catalog[sid]
        observances.append({
            "id": sid,
            "name": part,
            # Stated per id in dev/observance_name_review.tsv and INDEPENDENT of each
            # other -- an observance may be both (Great Friday) or neither ("Fifth day of
            # Eastertide"), so neither may ever be computed from the other. Coerced to
            # bool so a thin/older catalog entry with the key absent serves False rather
            # than None: the API promises a boolean, and the catalog's degrade-to-empty
            # convention must not leak a third value into it.
            "is_fast": bool(entry.get("is_fast")),
            "is_comm": bool(entry.get("is_comm")),
        })
    return observances


def _ids_of(observances: list) -> list:
    """The ``ObservanceIds`` projection of an ``Observances`` list.

    Its own function so that the field and the array it summarizes are derived in one
    place; nothing computes the ids independently, so there is no moment at which they can
    disagree with ``Observances`` -- the same reasoning as ``ObservanceCatalog``'s indexes.
    """
    return [o["id"] for o in observances]


def _observance_ids(label: str) -> list:
    """``label``'s stable catalog ids -- :func:`_observances` projected by :func:`_ids_of`.

    Kept as its own entry point because ``ObservanceIds`` is a published 2.0.0 field and
    dev tooling and tests ask for it by name; it states no rule of its own.
    """
    return _ids_of(_observances(label))


def _localize(result: dict, language: str) -> dict:
    """Translate the human-readable feast and reading names of ``result`` in place.

    Only the *scraped* values are localized -- the feast (``Liturgical Day``) and the
    book names inside ``ReadingsList``. Provenance/metadata fields
    (``Season``, ``Source``, ``Confidence``, ``Note``) stay in English; they are engine
    annotations, not source data, and have no scraped Armenian form. ``ReadingsRefs``
    is structured data -- its ``book``, ``citation``, ``printed`` and ``kind`` stay English
    regardless of ``language``; only its ``alignment`` (built with the response's
    ``language`` by :func:`_readings_refs`) varies. In ``Services`` only the service and part
    ``name`` are in ``language``, and :func:`_services` sets those. In
    ``NonScriptureReadings`` only ``name`` is, set here by id (the print's own words under
    ``hy``). The result always carries a ``Language`` key naming the language its names
    are in.

    Runs on the SOURCE's book heads, which ``book_names_hy.json`` is keyed on; the NKJV
    rename (:func:`_serve_book_names`) comes after it.
    """
    result["Language"] = language
    if language == "en":
        return result
    result["Liturgical Day"] = _resolve_observance_names(
        result.get("Liturgical Day", ""), language)
    # Each observance's own name, resolved by ID through the same catalog entry
    # _resolve_observance_names just used for the joined string -- so the two cannot part,
    # and joining these names still reproduces "Liturgical Day". Only ``name`` moves: the
    # id and the attributes are language-independent by construction.
    result["Observances"] = [
        {**o, "name": _catalog_text(o["id"], o["name"], language)}
        for o in result.get("Observances", ())]
    result["ReadingsList"] = [
        _translate_reading(r, _BOOK_NAMES_HY) for r in result.get("ReadingsList", [])]
    # Named by id, like the observances: ``id`` and ``source`` do not vary by language.
    result["NonScriptureReadings"] = [
        _NON_SCRIPTURE_READINGS.item(x["id"], language)
        for x in result.get("NonScriptureReadings", ())]
    return result


# The print's own citations where the source numbers a reading otherwise (#78); see
# print_citations.py. Loaded at import; empty in a thin checkout.
_PRINT_CITATIONS = _print_citations.load()

# The 1895 base of each printed reading, and the ranges to fetch its text by (#78); see
# alignment.py. Loaded at import; empty in a thin checkout (the print's citations are served).
_PRINT_ALIGNMENT = _alignment.load()

# The Annunciation's readings on a day it joins (Apr 7 on a movable day), served heads, in
# the source's numbers and in the print's (its Song is printed 1.1-11, p486.073), so the
# set holds whichever ``_PRINT_CITATIONS`` is in force.
_ANNUNCIATION_PROPER_SERVED = frozenset(
    served_citation(r) for r in (*_ANNUNCIATION_PROPER,
                                 *_PRINT_CITATIONS.apply(_ANNUNCIATION_PROPER,
                                                         ["annunciation_to_the_virgin"])))


def _serve_print_citations(result: dict, ids=None) -> dict:
    """Replace, in ``ReadingsList`` and in place, each citation the printed Տօնացոյց
    numbers otherwise on this day's proper (``_PRINT_CITATIONS``, keyed on ``ids``, by
    default ``ObservanceIds``; :func:`_proper_ids`). Runs on the source's book heads, after
    every step that reads the source's citations and before ``ReadingsRefs``,
    ``_localize`` and the NKJV rename.
    A substitution may add a second piece of the same book (the Song of Songs' chapter 9),
    or drop a reading the print reads inside another of the day's (an empty citation)."""
    if "ReadingsList" in result:
        result["ReadingsList"] = _PRINT_CITATIONS.apply(
            result["ReadingsList"], result.get("ObservanceIds", []) if ids is None else ids)
    return result


def _serve_print_alignment(result: dict, printed: list, ids=None) -> list:
    """Serve each reading of ``ReadingsList`` at its 1895 base, in place, and return each
    one's :class:`alignment.Aligned` (``None`` where the register has no entry for it).

    ``printed`` is ``ReadingsList`` as the print cites it, in NKJV heads. Runs after
    ``Services`` (keyed on the print's citations, as every register before it is) and
    before ``ReadingsRefs``, ``_localize`` and the NKJV rename, so both languages and every
    field carry the base. A citation whose base is its own is left as it is; one that moves
    is written in the source's heads, which ``_localize`` translates. A reading's place in
    the list never moves, so ``Services``' indexes still point at it. ``ids`` are the ids
    the register is keyed on (by default ``ObservanceIds``; :func:`_proper_ids`)."""
    if ids is None:
        ids = result.get("ObservanceIds", [])
    aligned = [_PRINT_ALIGNMENT.align(p, ids) for p in printed]
    if "ReadingsList" in result:
        result["ReadingsList"] = [
            source_citation(a.citation) if a and a.citation != p else r
            for r, p, a in zip(result["ReadingsList"], printed, aligned)]
    return aligned


def _serve_book_names(result: dict) -> dict:
    """Rename the source's book heads to the served NKJV heads (``book_names.py``) in
    the citation strings of ``ReadingsList``, in place.

    The last step of :func:`compute_armenian_lectionary`, because everything before it
    reads the source's heads: the readings-hash lookups and the Armenian translation. A
    translated (Armenian) head is not a source head, so under ``language="hy"`` this
    changes only a head that had no Armenian form. ``ReadingsRefs`` is built on the
    served heads already.
    """
    if "ReadingsList" in result:
        result["ReadingsList"] = [served_citation(r) for r in result["ReadingsList"]]
    return result


# --------------------------------------------------------------------------- #
# A see's calendar (3.1.0, #171; docs/sources/traditions-design.md)
#
# Under ``see``, in a year whose Օրացոյց is held or projected (sees.py), the day follows
# what that calendar lists: its Liturgy readings set the ``midday`` group, and its fast
# mark governs ``is_fast``. Everything else stays the print's. The overlay is a post-pass,
# not a tier: it runs after the psalms and office Gospels are placed (so their items keep
# their places, decision 18) and before ``Basis``, the alignment and ``ReadingsRefs``.
# With no ``see`` nothing here runs, and the response is the default's byte for byte
# (tests/test_sees.py).
# --------------------------------------------------------------------------- #

_SEES = SeeCalendars.load()
# A see's name as the Note spells it.
_SEE_NAMES = {"etchmiadzin": "Etchmiadzin", "antelias": "Antelias",
              "constantinople": "Constantinople"}
# Where a calendar misprint is written up, per edition (oratsoyts-errata.md's anchors).
_ERRATA = "docs/verification/oratsoyts-errata.md"


@dataclass
class _SeeDay:
    """What the overlay did to a day, for its ``Basis`` entry and its ``Source``."""
    read: object                     # sees.Reading
    changes: list
    classes: list
    omitted: list
    unserved: list = None            # the see's spans for another office's readings

def _see_whole_day(items: tuple, services: list, printed: list) -> Optional[tuple]:
    """Where a calendar's list is the whole day's readings (option B, the maintainer,
    2026-12-30), ``(a, b)``: ``items[a:b]`` is its Midday part, and the items before and
    after it are the earlier and the later offices' readings, left to the print. Else None.

    The list is a whole day when its items with a ``serve`` split into three consecutive
    runs: first, each a reading the default reads at an office before the Midday, the
    offices in the day's order (non-decreasing); then the Midday part, non-empty, each a
    reading the default reads at Midday or one it does not read at all; then, each a reading
    the default reads at an office after the Midday, again in the day's order; and at least
    one item outside the Midday part, and the earlier offices' run ends with its last
    office's last reading: a whole day lists the earlier office's tail, so a list that
    starts with a morning office's first reading (Lazarus Saturday's Wisdom 10.9-20) is the
    Liturgy's own. The later offices' run need not start with its office's first reading
    (the Fortieth day of Eastertide lists the evening's last two). Every group of
    ``Services`` is an office here, a rite's too (Great Thursday's list runs morning,
    Liturgy; the draft cuts a rite's own readings). An item is placed by its ``default``
    (the default's citation it is or replaces), so a see span for another office's reading
    belongs to that office. A list that names a later office's reading among the Liturgy's
    own is not a whole day (the reading moves)."""
    ids = [g["id"] for g in services]
    if "midday" not in ids:
        return None
    m = ids.index("midday")
    where: dict = {}
    for n, g in enumerate(services):
        for it in g["items"]:
            if it["type"] == "reading":
                where.setdefault(printed[it["index"]], set()).add(n)
    pos = [k for k, it in enumerate(items) if it.serve]
    cands = [where.get(items[k].default) or {m} for k in pos]
    n, a, cur = len(cands), 0, -1
    while a < n and m not in cands[a]:
        nxt = [x for x in cands[a] if cur <= x < m]
        if not nxt:
            return None
        cur, a = min(nxt), a + 1
    b = a
    while b < n and m in cands[b]:
        b += 1
    if b == a or (a == 0 and b == n):
        return None
    if a and items[pos[a - 1]].default != _see_last(services[cur], printed):
        return None
    cur = m
    for k in range(b, n):
        nxt = [x for x in cands[k] if x > m and x >= cur]
        if not nxt:
            return None
        cur = min(nxt)
    # Back to positions in ``items``: a piece with no ``serve`` goes with what follows it.
    return (pos[a] if a < n else len(items)), (pos[b] if b < n else len(items))


def _see_last(group: dict, printed: list) -> Optional[str]:
    """The last reading of a ``Services`` group."""
    cites = [printed[it["index"]] for it in group["items"] if it["type"] == "reading"]
    return cites[-1] if cites else None


# The offices a reading the calendar lists at the Liturgy is moved from, where the default
# reads it later in the day; never a rite's own readings (the draft does not list them).
_SEE_LATER_OFFICES = ("evening", "prefeast")


def _see_reading(see: str, d: datetime.date):
    """Where ``d`` is read from under ``see`` (sees.Reading)."""
    return _SEES.read(see, d, _year_type(d.year))


def _misprint_correction(read, cited: str) -> dict:
    """A calendar misprint's ``correction`` (design section 4, decision 19): the calendar's
    citation, its page and its edition's errata section (a supplement names its own, the
    Տօնացանկ's verification file). Only in the held year: a projected year gets what is
    meant, with no correction (decision 4)."""
    name = _SEE_NAMES.get(read.see, read.see).lower()
    return {"how": "calendar-misprint", "status": "printed", "as_printed": cited,
            "lines": [read.line] if read.line else [],
            "ref": read.errata or f"{_ERRATA}#{name}-{read.date.year}"}


def _midday_slots(items: list) -> tuple:
    """The default Midday's reading items as slots, each with the items sung before and
    after it (a psalm, a reading that is not scripture), and the items of a group that
    holds no reading. A non-reading item belongs to the reading that follows it, or, at
    the end, to the one before it."""
    slots, pending = [], []
    for it in items:
        if it["type"] == "reading":
            slots.append({"item": it, "before": pending, "after": []})
            pending = []
        else:
            pending.append(it)
    if slots:
        slots[-1]["after"] = pending
        return slots, []
    return slots, pending


def _calendar_item(index: int, read) -> dict:
    return {"type": "reading", "index": index, "part": None, "basis": "calendar",
            "status": "calendar", "rules": [], "lines": [read.line] if read.line else []}


def _see_midday(services: list, printed: list, day, read) -> Optional[tuple]:
    """The Midday the calendar lists: ``(items, new citations)``, or None where the day's
    list is the default's. Each listed citation is a reading the day already serves (its
    index, repeated where an earlier office reads it, decision 10) or a new one, indexed
    after the day's. The default's psalm items keep their places relative to the reading
    slots the calendar's readings fill (decision 18): a reading fills the slot of the
    same reading, else of the one it replaces (a span), else the next free slot. A slot
    left free is dropped where the drop is clear (no rubric beside the citations, decision
    11), its psalms joining the next slot; beside a rubric it keeps its reading."""
    group = next((g for g in services if g["id"] == "midday"), None)
    slots, lead = _midday_slots(group["items"] if group else [])
    first = {}
    for k, c in enumerate(printed):
        first.setdefault(c, k)
    listed, new = [], []
    for it in day.items:
        if it.serve is None:
            continue
        index = first.get(it.serve)
        if index is None:
            if it.serve not in new:
                new.append(it.serve)
            index = len(printed) + new.index(it.serve)
        replaces = first.get(it.default) if it.default and it.default != it.serve else None
        listed.append((index, replaces))
    free = list(range(len(slots)))
    fill = {}
    for p, (index, _) in enumerate(listed):
        s = next((s for s in free if slots[s]["item"]["index"] == index), None)
        if s is not None:
            fill[p] = s
            free.remove(s)
    for p, (_, replaces) in enumerate(listed):
        if p in fill or replaces is None:
            continue
        s = next((s for s in free if slots[s]["item"]["index"] == replaces), None)
        if s is not None:
            fill[p] = s
            free.remove(s)
    clear = not day.rubric
    if clear:
        for p in range(len(listed)):
            if p not in fill and free:
                fill[p] = free.pop(0)
        carry = []
        for s, slot in enumerate(slots):
            if s in free:
                carry += slot["before"] + slot["after"]
            else:
                slot["before"] = carry + slot["before"]
                carry = []
        if carry:
            kept = [s for s in range(len(slots)) if s not in free]
            if kept:
                slots[kept[-1]]["after"] = slots[kept[-1]]["after"] + carry
            else:
                lead = lead + carry
    # The filled slots take the listed readings in the calendar's order.
    assign = dict(zip(sorted(fill.values()), sorted(fill)))
    tokens = []                       # (listed position or None, slot or None)
    for s in range(len(slots)):
        if s in assign:
            tokens.append((assign[s], s))
        elif not clear:
            tokens.append((None, s))
    for p in range(len(listed)):
        if p in fill:
            continue
        at = next((k + 1 for k in range(len(tokens) - 1, -1, -1)
                   if tokens[k][0] is not None and tokens[k][0] < p), None)
        if at is None:
            at = next((k for k, t in enumerate(tokens) if t[0] is not None and t[0] > p),
                      len(tokens))
        tokens.insert(at, (p, None))
    items = list(lead)
    for p, s in tokens:
        slot = slots[s] if s is not None else {"before": [], "after": []}
        reading = (_calendar_item(listed[p][0], read) if p is not None else slot["item"])
        items += slot["before"] + [reading] + slot["after"]
    old = [it["index"] for it in (group["items"] if group else []) if it["type"] == "reading"]
    now = [it["index"] for it in items if it["type"] == "reading"]
    if old == now and not new:
        return None
    if group is None and not new:
        # The calendar lists readings the day reads in its other offices: no Midday is
        # made of them. On January 5 and Holy Saturday the list is the lamplighting
        # Liturgy's own readings, read there (the group also holds the vigil's).
        return None
    return items, new


def _serve_see(result: dict, read, printed: list, corrections: list,
               language: str) -> tuple:
    """Apply the calendar's day to ``result``, in place: its fast mark to ``Observances``,
    its Liturgy list to the ``midday`` group and to ``ReadingsList``. Where the list is the
    whole day's (``_see_whole_day``), only its Midday part is read, the other offices stay
    the print's, and a see span for one of their readings is ``unserved``. A listed reading
    the default reads only at a later office moves to Midday. A reading only the default's
    Midday read and the calendar drops leaves the list; one read in place of the default's
    takes its position, and a new one joins the end. Returns ``(printed, corrections,
    _SeeDay)``, the print-form citations and the corrections of the readings now served. On
    a day the calendar's list holds a misprint the record gives no meant reading for, the
    default is served."""
    day = read.day
    out = _SeeDay(read, [], [], [], [])
    if day is None:
        return printed, corrections, out
    held = read.status == "held"
    if day.items and not day.unresolved:
        whole = _see_whole_day(day.items, result["Services"], printed)
        if whole is not None:
            a, b = whole
            out.unserved = [i.serve for i in day.items[:a] + day.items[b:]
                            if i.serve and i.serve != i.default]
            day = _replace(day, items=day.items[a:b])
    # A misprint is the held edition's printing: a projected year serves what is meant and
    # names no misprint class (decision 4).
    out.classes = list(dict.fromkeys(
        i.klass for i in day.items if i.klass in _sees.CHANGE_CLASSES
        and (held or i.klass not in _sees.MISPRINT_CLASSES)))
    if day.unmark:
        obs = result.get("Observances") or []
        if any(o["id"] in day.unmark and o["is_fast"] for o in obs):
            result["Observances"] = [dict(o, is_fast=False) if o["id"] in day.unmark else o
                                     for o in obs]
            out.changes.append("fast")
    corrections = list(corrections)
    first = {}
    for k, c in enumerate(printed):
        first.setdefault(c, k)
    if not day.items:                 # only its fast mark changes anything
        return printed, corrections, out
    if held:
        # A misprint served as the reading meant carries the calendar's citation; on a day
        # served as the default, so does the default's reading a misprint stands for.
        for it in day.items:
            if it.klass not in _sees.MISPRINT_CLASSES or it.cited == it.serve:
                continue
            k = (first.get(it.serve) if it.serve and it.serve == it.default
                 else first.get(it.default) if it.serve is None and day.unresolved else None)
            if k is not None and not corrections[k]:
                corrections[k] = _misprint_correction(read, it.cited)
    if day.unresolved:
        return printed, corrections, out
    services = result["Services"]
    built = _see_midday(services, printed, day, read)
    if built is None:
        return printed, corrections, out
    items, new = built
    group = next((g for g in services if g["id"] == "midday"), None)
    before = [it["index"] for it in (group["items"] if group else []) if it["type"] == "reading"]
    if group is None:
        group = {**_named("services", "midday", language), "hour": None, "items": items}
        services.insert(_new_group_place(services, "midday"), group)
    else:
        group["items"] = items
    after = {it["index"] for it in items if it["type"] == "reading"}
    # A reading the calendar lists at the Liturgy that the default reads only at a later
    # office of the day is moved, not repeated (maintainer, 2026-12-29); one an earlier
    # office reads is read again (decision 10).
    at = services.index(group)
    earlier = {it["index"] for g in services[:at] for it in g["items"] if it["type"] == "reading"}
    for g in services[at + 1:]:
        if g["id"] not in _SEE_LATER_OFFICES:
            continue
        moved = [it for it in g["items"] if it["type"] == "reading"
                 and it["index"] in after and it["index"] not in earlier]
        if moved:
            g["items"] = [it for it in g["items"] if not any(it is m for m in moved)]
    # A default reading the calendar reads otherwise (its span) is replaced, not dropped.
    replaced = {it.default for it in day.items if it.serve and it.default != it.serve}
    out.omitted = list(dict.fromkeys(printed[k] for k in before
                                     if k not in after and printed[k] not in replaced))
    # A reading the calendar reads in place of one of the default's takes that one's place
    # in the list (after it, where the default's is still read); only a new one goes last.
    listed = printed + new
    anchored, tail = {}, []
    for j, c in enumerate(new):
        k = next((first[i.default] for i in day.items
                  if i.serve == c and i.default in first and i.default != c), None)
        (anchored.setdefault(k, []).append(j) if k is not None else tail.append(j))
    order = [x for k in range(len(printed))
             for x in [k] + [len(printed) + j for j in anchored.get(k, ())]]
    order += [len(printed) + j for j in tail]
    read_now = {it["index"] for g in services for it in g["items"] if it["type"] == "reading"}
    keep = [k for k in order if k in read_now]
    remap = {k: n for n, k in enumerate(keep)}
    for g in services:
        for it in g["items"]:
            if it["type"] == "reading":
                it["index"] = remap[it["index"]]
    readings = list(result.get("ReadingsList", [])) + [source_citation(c) for c in new]
    result["ReadingsList"] = [readings[k] for k in keep]
    corrections = corrections + [None] * len(new)
    out.changes.insert(0, "readings" if new or len(keep) < len(listed) else "services")
    return [listed[k] for k in keep], [corrections[k] for k in keep], out


def _see_entry(see_day) -> dict:
    """The day's ``Basis`` entry of ``kind`` ``calendar`` (design section 4)."""
    read = see_day.read
    if read.status == "not-held":
        status = "not-held"
    elif see_day.changes:
        status = "projected" if read.status == "projected" else "overrides"
    elif not read.printed:
        status = "silent"
    else:
        status = "projected" if read.status == "projected" else "agrees"
    entry = {"kind": "calendar", "see": read.see, "edition": read.edition}
    if read.status == "projected":
        entry["year"] = read.date.isoformat()
    entry.update({"page": read.page, "status": status, "changes": list(see_day.changes),
                  "classes": list(see_day.classes)})
    if see_day.omitted:
        entry["omitted"] = list(see_day.omitted)
    if see_day.unserved:
        entry["unserved"] = list(see_day.unserved)
    return entry


def _see_source(result: dict, see_day) -> dict:
    """On a day whose readings the see changed, ``Source`` ``oratsoyts`` and a ``Note``
    naming the edition and page, with no ``Confidence`` (#161 decision 13, #81 decision
    23): the tier no longer served the list. Other days keep the tier's."""
    if "readings" not in see_day.changes:
        return result
    read = see_day.read
    note = (f"The Liturgy's readings are those of the {_SEE_NAMES.get(read.see, read.see)} "
            f"{read.book} for {read.date.year} (PDF page {read.page})")
    if read.status != "projected":
        note += "."
    elif read.of:
        note += (", which supplements the held Օրացոյց of this year's type (Easter date and "
                 "leap year).")
    else:
        note += ", the held edition of this year's type (Easter date and leap year)."
    ordered = {}
    for key, value in result.items():
        if key in ("Confidence", "Note"):
            continue
        ordered[key] = "oratsoyts" if key == "Source" else value
        if key == "Source":
            ordered["Note"] = note
    return ordered


def _with_see(result: dict, see: str) -> dict:
    """``result`` with ``See`` echoed right after ``Language``."""
    ordered = {}
    for key, value in result.items():
        ordered[key] = value
        if key == "Language":
            ordered["See"] = see
    return ordered


# --------------------------------------------------------------------------- #
# The basis of each reading (3.1.0, #81; docs/sources/basis-design.md)
#
# Each Services item says what it rests on: ``rules`` (the inferred rules of any of its
# facets: that it is read today, its verses, its service or part), ``lines`` (the print's
# lines: its own, its service's rubric and its part's, its day's heading, and on a day the
# Second Volume lays down, the row) and ``status``, the strongest claim of ours among them:
# ``provisional`` (a provisional rule), then ``inferred`` (any rule, or a correction a book
# other than the print settles), then ``printed``. What no item can carry is the day's
# ``Basis``: a printed statement no item holds, each case of an inferred rule applied to
# the day (one per rule, so an item's ``rules`` join it by rule id), each recorded conflict
# of the sources that touches the day. Its cases and their explanations are the register
# ``docs/sources/basis-cases.tsv`` (basis.py); which a day has is decided here, by the
# rules where they are applied (an item's ``rules``, the tier's Note) and, for the rules
# that change nothing the engine serves, by predicates over the date and the ids
# (_BASIS_FINDERS). Nothing here changes a served reading, name or service: dropping
# ``Basis``, the items' ``status``, ``rules`` and ``lines`` and the entries' ``correction``
# gives the 3.0 response (tests/test_basis.py).
# --------------------------------------------------------------------------- #

_BASIS = BasisCases.load()
# ``_Found.items``: every reading, psalm and non-scripture item of the day, or every
# reading; else a predicate on an item and its service id (_headed).
_EVERY_ITEM = "every"
_READINGS = "readings"


@dataclass(frozen=True)
class _Found:
    """A case a day rests on, and what of the day rests on it."""
    case: str
    items: object = None        # None, _EVERY_ITEM, _READINGS or a predicate (_headed)
    lines: tuple = ()           # the day's own lines, after the case's
    observances: tuple = ()
    omitted: tuple = ()


@dataclass(frozen=True)
class _Day:
    """What a finder reads of a day: the date, its ids, the readings as the print cites
    them (NKJV heads, the registers' key), the response so far and its entries."""
    date: datetime.date
    ids: tuple
    readings: tuple
    result: dict
    entries: tuple

    @property
    def offset(self) -> int:
        """Days from the year's Easter."""
        return (self.date - calculate_gregorian_easter(self.date.year)).days


def _entry_corrections(entries, n: int) -> list:
    """Each reading's ``correction`` (``ReadingsRefs[i].correction``): its own printed
    row's, from its first entry that is not a repeat; None where it has none."""
    out = [None] * n
    done = set()
    for e in entries:
        if e.again or e.index in done:
            continue
        done.add(e.index)
        out[e.index] = e.assignment.correction if e.assignment else None
    return out


def _second_volume_lines(d: datetime.date, ids) -> tuple:
    """The line ids of the Second Volume row that lays down ``d`` in its year type, where
    the day serves the row's first-named canon; () elsewhere, and for a row an inferred
    rule sets, which no line prints (IR-1)."""
    rec = _cycle_record(d)
    if not rec or len(rec) < 3 or not rec[2] or rec[2][0] not in ids:
        return ()
    e = calculate_gregorian_easter(d.year)
    row = _BASIS.second_volume_rows.get(f"{e.month:02d}-{e.day:02d}", {}).get(
        f"{d.month:02d}-{d.day:02d}")
    if isinstance(row, dict):
        row = row.get("leap" if calendar.isleap(d.year) else "common")
    return tuple(row or ())


# The Presentation's printed day in the First Volume (p462.050), which heads the eve's
# office and its Blessing of the Fields (p462.057-083). February 13 reads that eve beside
# the day it keeps (_presentation_eve_composite); no Second Volume row for February 13
# names it (p597.049, p613.004, p636.015-016 print the saint alone).
_PRESENTATION_EVE_DAY = "p462.050"


def _of_the_row(it: dict) -> bool:
    """Whether item ``it`` is of the canons its day's Second Volume row names, so the row's
    lines say why it is read today (basis-design.md decision 11): every item but those of
    the Presentation's eve (``_PRESENTATION_EVE_DAY``), the one proper a row's day reads
    beside the row's canons (in 1924-3200; ``tests/test_basis.py`` holds it). A row that
    joins two canons both read (Cyricus's with Gordius's, p461.032 and p461.084), or whose
    rubric reads another canon's Book and Gospel (Abgar's moved Tuesday, Theodosius's
    p461.017), is the row's on all of them."""
    return not (it["lines"] and it["lines"][-1] == _PRESENTATION_EVE_DAY)


def _items(services: list):
    """Every item of the day, in order."""
    for g in services:
        yield from g["items"]


def _rests_on(it: dict, group: Optional[str], items, calendar: bool = False) -> bool:
    """Whether item ``it``, of the service ``group``, is among ``_Found.items``. An
    office Gospel never is: its rules are its own (IR-29 to IR-31). Nor is an item a see's
    calendar set (``basis`` ``calendar``), unless ``calendar``: no rule of ours reaches it."""
    if items is None or it["type"] == "office_gospel":
        return False
    if it.get("basis") == "calendar" and not calendar:
        return False
    if items == _EVERY_ITEM:
        return True
    if items == _READINGS:
        return it["type"] == "reading"
    return items(it, group)


def _status(rules, correction) -> Optional[str]:
    """An item's ``status``: the strongest claim of ours among its rules and its entry's
    correction (design section 2)."""
    if rules is None:
        return None
    statuses = {_BASIS.rule_status(r) or "inferred" for r in rules}
    if "provisional" in statuses:
        return "provisional"
    if rules or (correction and correction.get("status") == "inferred"):
        return "inferred"
    return "printed"


def _entry_correction(result: dict, corrections: list, it: dict) -> Optional[dict]:
    """The ``correction`` of the entry an item points at: a reading's from ``corrections``
    (``ReadingsRefs`` is built after this pass), a psalm's or an office Gospel's from its
    entry; ``None`` for a type with no ``printed``."""
    if it["type"] == "reading":
        return corrections[it["index"]]
    lst = {"psalm": "Psalms", "office_gospel": "OfficeGospels"}.get(it["type"])
    return result[lst][it["index"]].get("correction") if lst else None


def _serve_basis(result: dict, d: datetime.date, printed: list, entries: list,
                 corrections: list, language: str, see_day=None) -> Optional[list]:
    """Set each ``Services`` item's ``status`` (and the day's rules on the items they
    concern) and return the day's ``Basis``: ``None`` on an install without
    ``basis_cases.json``, ``[]`` on a day served from the print alone.

    Under ``see`` (``see_day``, from :func:`_serve_see`), an item the calendar set keeps
    ``status`` ``calendar`` and ``rules`` ``[]``; a case found for items, all of which the
    calendar set, is dropped with them; and the calendar's entry comes last."""
    day = _Day(d, tuple(result.get("ObservanceIds") or ()), tuple(printed), result,
               tuple(entries))
    found = [f for finder in _BASIS_FINDERS for f in finder(day)] if _BASIS else []
    services = result["Services"]
    if see_day is not None:
        # A case whose items the calendar replaced goes with them (basis-design.md §3).
        found = [f for f in found if f.items is None
                 or any(_rests_on(it, g["id"], f.items) for g in services for it in g["items"])
                 or not any(_rests_on(it, g["id"], f.items, calendar=True)
                            for g in services for it in g["items"])]
    # The rules a finder names reach the items they concern.
    for f in found:
        rule = _BASIS.cases[f.case]["rule"]
        if rule is None or f.items is None:
            continue
        for g in services:
            for it in g["items"]:
                if (it["rules"] is not None and rule not in it["rules"]
                        and _rests_on(it, g["id"], f.items)):
                    it["rules"].append(rule)
    sv_lines = _second_volume_lines(d, day.ids) if _BASIS else ()
    named = {_BASIS.cases[f.case]["rule"] for f in found}
    for it in _items(services):
        if it["rules"] is None or it.get("basis") == "calendar":
            continue
        it["rules"].sort(key=rule_number)
        if sv_lines and it["type"] != "office_gospel" and _of_the_row(it):
            it["lines"] = list(dict.fromkeys((*it["lines"], *sv_lines)))
        it["status"] = _status(it["rules"], _entry_correction(result, corrections, it))
        for rule in it["rules"]:
            # A rule applied where the item is built names its only case; a rule of
            # several cases is named by its finder (tests/test_basis.py holds that).
            if rule not in named and _BASIS and len(_BASIS.by_rule.get(rule, ())) == 1:
                found.append(_Found(_BASIS.only_case(rule)))
                named.add(rule)
    if not _BASIS:
        return None
    out = [_BASIS.entry(f.case, language, f.lines, f.observances, f.omitted) for f in found]
    out.sort(key=_BASIS.sort_key)
    if see_day is not None:
        out.append(_see_entry(see_day))
    return out


# The finders: each takes a _Day and yields the _Found cases it decides. The rules applied
# where an item is built (IR-9, IR-13 to IR-17, IR-20, IR-21, IR-26, IR-28 to IR-31) need
# none: an item's ``rules`` name their case (the rule's only one).

def _md(d: datetime.date) -> tuple:
    return d.month, d.day


def _day_heading(day: _Day) -> tuple:
    """The printed heading of the day the first reading item's row stands under: the last
    of its ``lines`` (() where it has none)."""
    for it in _items(day.result["Services"]):
        if it["type"] == "reading" and it["lines"] and it.get("basis") != "calendar":
            return tuple(it["lines"][-1:])
    return ()


def _feast_rows(day: _Day) -> tuple:
    """The Second Volume's printed row for the day's date in its year type, where the
    register of those rows holds one (``second_volume_feast_rows.tsv``); ()."""
    e = calculate_gregorian_easter(day.date.year)
    row = _BASIS.second_volume_feast_rows.get(f"{e.month:02d}-{e.day:02d}", {}).get(
        f"{day.date.month:02d}-{day.date.day:02d}")
    if isinstance(row, dict):
        row = row.get("leap" if calendar.isleap(day.date.year) else "common")
    return tuple(row or ())


# IR-16 (p487.009-017): the Annunciation on Palm Sunday, Great Friday, Great Saturday or
# Easter is read in the night office, whose heading each day prints; on Great Thursday at
# the morning office that opens the day. Days from Easter -> the night office's heading.
_IR16_NIGHT = {-7: "p471.041-042", -2: "p477.004", -1: "p479.078-082", 0: "p483.003-004"}
_IR16_GREAT_THURSDAY = -3


def _find_ir16(day: _Day):
    if "annunciation_to_the_virgin" not in day.ids:
        return
    if day.offset in _IR16_NIGHT:
        yield _Found("IR-16.night", lines=(_IR16_NIGHT[day.offset],))
    elif day.offset == _IR16_GREAT_THURSDAY:
        yield _Found("IR-16.no-midday")


# IR-18: the feasts of the Mother of God whose canon reads «զաւուր գիրքն» at Midday, and
# that canon's rubric; December 9's saints' days (the Second Volume moves their saint) by
# weekday, and the lines that print them.
_IR18_FEASTS = {(9, 8): "p527.084-086", (11, 21): "p543.038-041", (12, 9): "p546.015-017"}
_IR18_SAINTS_DAYS = {0: ("p546.022-023", "p546.024-036"), 1: ("p546.022-023", "p546.037-050"),
                     3: ("p545.036",)}


def _find_ir18(day: _Day):
    md, wd = _md(day.date), day.date.weekday()
    if md in _IR18_FEASTS and wd == 5:
        yield _Found("IR-18.saturday", lines=(_IR18_FEASTS[md], *_feast_rows(day)))
    elif md == (12, 9) and wd in _IR18_SAINTS_DAYS:
        yield _Found("IR-18.dec9-saints-day",
                     lines=(*_IR18_SAINTS_DAYS[wd], *_feast_rows(day)))


def _find_ir22(day: _Day):
    md, wd = _md(day.date), day.date.weekday()
    if wd <= 3 and any(i.startswith("nativity_fast_day_") for i in day.ids):
        yield _Found("IR-22.numbered-days", items=_READINGS, lines=_day_heading(day))
    elif md == (12, 23) and wd == 2:
        yield _Found("IR-22.dec23-wednesday", items=_EVERY_ITEM, lines=_feast_rows(day))
    elif md == (12, 29) and wd in (2, 4, 6):
        yield _Found("IR-22.dec29", items=_EVERY_ITEM,
                     lines=(*_day_heading(day), *_feast_rows(day)))


# IR-25 (docs/sources/inferred-rules.md): the feasts of the Lord and of the Mother of God
# its first, printed, tier names inside a fast, and the weekly fast's ids.
_IR25_TIER_1 = frozenset({(2, 14), (4, 7), (9, 8), (11, 21), (12, 9)})
_WEEKLY_FAST_IDS = {2: "wednesday_fast", 4: "friday_fast"}


def _find_ir25(day: _Day):
    d, off, wd = day.date, day.offset, day.date.weekday()
    fasts = tuple(o["id"] for o in day.result.get("Observances") or () if o["is_fast"])
    weekly = (_WEEKLY_FAST_IDS[wd],) if wd in _WEEKLY_FAST_IDS else ()
    if _md(d) in _IR25_TIER_1 and fasts:
        yield _Found("print.fast-stands-through-feast", observances=fasts,
                     lines=_feast_rows(day))
    elif off in (45, 47):
        yield _Found("IR-25.fasts-resume", observances=weekly)
    elif weekly and weekly[0] in day.ids and any(i.startswith("eve_of_") for i in day.ids):
        # Tier 4: nothing else lifts it, a Barekendan included (a saint's day never meets
        # an ordinary Wednesday or Friday in 1924-2532).
        yield _Found("IR-25.barekendan-keeps-fast", observances=weekly)
    elif not weekly or fasts:
        return
    elif 0 <= off <= 39:
        yield _Found("IR-25.fifty-days", observances=weekly)
    elif d.month == 1 and 5 <= d.day <= 13:
        yield _Found("IR-25.nativity-octave", observances=weekly)
    elif 1 <= (d - sunday_closest_to(d.year, 8, 15)).days <= 8:
        yield _Found("IR-25.assumption-octave", observances=weekly)
    elif _weekly_fast_lifted(d):
        yield _Found("IR-25.tier-3", observances=weekly)


def _find_ir32(day: _Day):
    """The Healing Gospel IR-32 withholds, in ``omitted``; none where a dominical feast
    takes its place, which is printed (p304.010-012)."""
    services = day.result["Services"]
    if any(g["id"] is None for g in services):
        return
    group = next((g for g in services if g["id"] == "morning"), None)
    morning = [(day.readings[it["index"]],
                _reading_kind(_parse_citation_ref(day.readings[it["index"]])[0]["book"]))
               for it in (group["items"] if group else ()) if it["type"] == "reading"]
    found = _OFFICE_GOSPELS.withheld_by_ir32(day.date, calculate_gregorian_easter(
        day.date.year), day.result["Mode"]["Number"], day.ids, morning)
    if found:
        gid, why = found
        yield _Found("IR-32.cross-feast" if why == "cross" else "IR-32.morning-gospel",
                     omitted=(_OFFICE_GOSPELS.entries[gid]["printed"],))


# The entries of docs/sources/unresolved-conflicts.md that touch a day: case -> predicate.
_CONFLICT_NUMBERED_SUNDAYS = frozenset({
    "second_sunday_after_nativity", "third_sunday_after_nativity",
    "fourth_sunday_after_nativity", "fifth_sunday_after_nativity"})


def _transfiguration_short_year(day: _Day) -> bool:
    if day.date.weekday() != 6 or "eve_of_fast_of_assumption" in day.ids:
        return False
    gap = (sunday_closest_to(day.date.year, 8, 15) - datetime.timedelta(days=7)
           - day.date).days
    if "fourth_sunday_of_the_transfiguration" in day.ids:
        return gap in (7, 14)
    return "fifth_sunday_of_the_transfiguration" in day.ids and gap == 7


def _barekendan_numbered_sunday(day: _Day) -> bool:
    ids = set(day.ids)
    return (("eve_of_fast_of_exaltation" in ids and "fourth_sunday_of_the_assumption" in ids)
            or ("eve_of_fast_of_catechumens" in ids and bool(ids & _CONFLICT_NUMBERED_SUNDAYS))
            or "eve_of_fast_of_assumption" in ids
            or ("fifth_sunday_of_advent" in ids and day.date.month == 12
                and day.date.day >= 24))


_CONFLICTS = (
    ("conflict.presentation-second-sunday-of-lent",
     lambda day: _md(day.date) == (2, 14) and day.offset == -42),
    ("conflict.presentation-sunday-after-nativity",
     lambda day: _md(day.date) == (2, 14) and day.offset in (-63, -56)),
    ("conflict.presentation-fast-weekday-before-lent",
     lambda day: _md(day.date) == (2, 14) and day.offset in (-60, -58, -53, -51)),
    ("conflict.presentation-lenten-weekday",
     lambda day: _md(day.date) == (2, 14) and -48 <= day.offset <= -37
     and day.date.weekday() < 5),
    ("conflict.annunciation-lazarus-saturday",
     lambda day: _md(day.date) == (4, 7) and day.offset == -8),
    ("conflict.annunciation-lenten-weekday",
     lambda day: _md(day.date) == (4, 7) and -18 <= day.offset <= -9
     and day.date.weekday() < 5),
    ("conflict.dec9-wednesday",
     lambda day: _md(day.date) == (12, 9) and day.date.weekday() == 2),
    ("conflict.sep8-dec9-friday",
     lambda day: _md(day.date) in ((9, 8), (12, 9)) and day.date.weekday() == 4),
    ("conflict.day-book-and-gospel",
     lambda day: (_md(day.date) == (9, 8) and day.date.weekday() != 5)
     or (_md(day.date) == (12, 9) and day.date.weekday() in (2, 4, 6))),
    ("conflict.etchmiadzin-sep8-rubric",
     lambda day: _md(day.date) == (9, 8) and day.date.weekday() != 5),
    ("conflict.presentation-sunday-morning-gospel",
     lambda day: _md(day.date) == (2, 14) and day.offset in (-49, -42)),
    ("conflict.nov21-fast-weekday",
     lambda day: _md(day.date) == (11, 21) and day.date.weekday() < 5),
    ("conflict.nativity-fast-jan1",
     lambda day: _md(day.date) == (1, 1) and day.date.weekday() < 5),
    ("conflict.genocide-martyrs-readings",
     lambda day: _GENOCIDE_REMEMBRANCE_ID in day.ids),
    ("conflict.annunciation-fifty-days",
     lambda day: _md(day.date) == (4, 7) and 1 <= day.offset <= 16),
    ("conflict.transfiguration-sundays-short-year", _transfiguration_short_year),
    ("conflict.barekendan-numbered-sunday", _barekendan_numbered_sunday),
)


def _find_conflicts(day: _Day):
    for case, touches in _CONFLICTS:
        if touches(day):
            yield _Found(case)


def _headed(*days, service=None, unlike=False):
    """``_Found.items``: the items printed under one of the day lines ``days`` (the last
    of their ``lines``), or with ``unlike`` under none of them; in ``service`` only, if
    given."""
    days = frozenset(days)

    def rests(it, group):
        if service is not None and group != service:
            return False
        return bool(it["lines"]) and ((it["lines"][-1] in days) != unlike)
    return rests


def _omitted(day: _Day, readings) -> tuple:
    """The citations of ``readings`` (the source's) as the print cites them and the day
    does not serve."""
    if not readings:
        return ()
    served = set(day.readings)
    return tuple(dict.fromkeys(c for c in _print_citations.printed_readings(readings, day.ids)
                               if c not in served))


def _find_ir1(day: _Day):
    rec = _cycle_record(day.date)
    if not (rec and len(rec) > 3 and rec[3] == "IR-1"):
        return
    lines = _second_volume_lines(day.date, day.ids)
    if _md(day.date) in ((1, 18), (1, 22), (1, 23), (1, 27), (11, 25)):
        yield _Found("IR-1.companion-keeps-own-day", lines=lines, observances=day.ids)
    elif len(rec[2]) > 1:
        yield _Found("IR-1.joined-as-first-letter", items=_EVERY_ITEM, lines=lines)
    else:
        yield _Found("IR-1.kept-once", items=_EVERY_ITEM, lines=lines)


def _find_ir2(day: _Day):
    canons = [(i, x) for i in day.ids for x in _BASIS.canon_days.get(i, ())]
    if len(canons) < 2:
        return
    first = canons[0][1]
    served = set(day.readings)
    unread = tuple(dict.fromkeys(c for _, x in canons[1:] for c in _BASIS.day_readings.get(x, ())
                                 if c not in served))
    if unread:
        # The canons' printed days, then the Second Volume row that joins them.
        yield _Found("IR-2.first-canon", items=_headed(first),
                     lines=tuple(dict.fromkeys((*(x for _, x in canons),
                                                *_second_volume_lines(day.date, day.ids)))),
                     observances=tuple(dict.fromkeys(i for i, _ in canons)), omitted=unread)


def _find_ir3(day: _Day):
    found = _first_volume_summer_continua(day.date)
    if found is None or found[2]:
        return
    a = _hinge_anchors(day.date.year)
    named = _APA_SUNDAY_FOR[(a["AS"] - a["TR"]).days // 7 - 1][(day.date - a["TR"]).days // 7 + 1]
    refs = (_APA_WEDNESDAYS if day.date.weekday() == 2 else _APA_FRIDAYS).get(named)
    yield _Found("IR-3.next-unread", items=_EVERY_ITEM, omitted=_omitted(day, refs))


# The Barekendan Sunday of the Catechumens' Midday (p462.038-049), which IR-4, IR-7 and
# IR-23 add to another proper; the First Sunday after the octave (p459.077).
_CATECHUMENS_BAREKENDAN_DAY = "p462.038"
_FIRST_SUNDAY_AFTER_OCTAVE_DAY = "p459.077"
_PRESENTATION_DAY = "p463.010"
_LAZARUS_SATURDAY_DAY = "p470.089"
_SIXTH_SUNDAY_OF_LENT_DAY = "p470.044"


def _find_ir4(day: _Day):
    if day.offset != -70:
        return
    if _md(day.date) == (1, 13):
        yield _Found("IR-4.octave-day-on-barekendan", items=_headed(_CATECHUMENS_BAREKENDAN_DAY))
    elif _md(day.date) == (1, 11):
        yield _Found("IR-4.sixth-day-on-barekendan", items=_headed(_CATECHUMENS_BAREKENDAN_DAY))
    elif _md(day.date) == (1, 12):
        yield _Found("IR-4.seventh-day-on-barekendan",
                     items=_headed(_CATECHUMENS_BAREKENDAN_DAY))


def _find_ir5(day: _Day):
    if _md(day.date) == (4, 7) and day.offset == -14:
        yield _Found("IR-5.sixth-sunday-of-lent", items=_headed(_SIXTH_SUNDAY_OF_LENT_DAY))


def _find_ir7_ir10(day: _Day):
    """The Presentation on a Sunday: the Sunday's items are read beside the feast's."""
    if _md(day.date) != (2, 14):
        return
    sunday = _headed(_PRESENTATION_DAY, unlike=True)
    slot = _movable_slot_readings(day.date) or []
    if day.offset == -49:
        yield _Found("IR-7.bun-barekendan", items=sunday, omitted=_omitted(day, slot[1:2]))
    elif day.offset == -70:
        yield _Found("IR-7.catechumens-barekendan", items=sunday)
    elif day.offset == -42:
        yield _Found("IR-10.second-sunday-of-lent", items=sunday,
                     omitted=_omitted(day, slot[:1]))
    elif day.offset in (-63, -56):
        yield _Found("IR-10.sunday-after-nativity", items=sunday)


def _find_ir11(day: _Day):
    if _md(day.date) == (4, 7) and day.offset == -8:
        yield _Found("IR-11.lazarus-saturday",
                     items=_headed(_LAZARUS_SATURDAY_DAY, service="midday"))


def _find_ir12(day: _Day):
    """IR-12, and its printed exception, the canons that keep the day's readings."""
    md, off, wd = _md(day.date), day.offset, day.date.weekday()
    if wd == 6 and md in ((9, 8), (12, 9)):
        # A Sunday keeps its readings anyway; the canon says so too (not IR-12's).
        yield _Found("print.canon-keeps-day-sunday", lines=(_IR18_FEASTS[md],))
    if wd > 4:
        return
    if md == (4, 7) and -48 <= off <= -9:
        yield _Found("IR-12.annunciation-lent-weekday",
                     omitted=_omitted(day, _movable_slot_readings(day.date)))
    elif md == (2, 14) and (-48 <= off <= -9 or (wd in (2, 4) and -63 <= off <= -50)):
        yield _Found("IR-12.presentation-fast-weekday",
                     omitted=_omitted(day, _movable_slot_readings(day.date)))
    elif md == (9, 8) or (md == (12, 9) and wd in (2, 4)):
        yield _Found("print.canon-keeps-day", lines=(_IR18_FEASTS[md],))
    elif md == (11, 21):
        yield _Found("print.canon-keeps-day-proper")
    elif md == (4, 7) and -6 <= off <= -2:
        yield _Found("print.annunciation-keeps-day")


def _find_ir23_ir24(day: _Day):
    if "first_sunday_after_nativity" in day.ids and "eve_of_fast_of_catechumens" in day.ids:
        yield _Found("IR-23.first-sunday-on-barekendan",
                     items=_headed(_FIRST_SUNDAY_AFTER_OCTAVE_DAY, service="midday"))
    if "gordius_polyeuctus_and_grigoris" in day.ids[1:]:
        yield _Found("IR-24.gordius-after-first-canon",
                     items=_headed(*_BASIS.canon_days.get("gordius_polyeuctus_and_grigoris", ())),
                     lines=_second_volume_lines(day.date, day.ids))


def _headed_day(day: _Day, headings) -> bool:
    """Whether any item of the day stands under one of the printed day lines ``headings``
    (the last of its ``lines``), as ``_headed`` reads them."""
    return any(it["lines"] and it["lines"][-1] in headings and it.get("basis") != "calendar"
               for it in _items(day.result["Services"]))


# IR-27: the Assumption's fourth-week Wednesday and Friday (p527.030, p527.042), read after
# the Exaltation in the week an eight-week Holy Cross interval adds; in September they are
# the Assumption's own week, printed.
_IR27_DAYS = ("p527.030", "p527.042")


def _find_ir27(day: _Day):
    if (day.date > sunday_closest_to(day.date.year, 9, 14)
            and _headed_day(day, _IR27_DAYS)):
        yield _Found("IR-27.added-holy-cross-week", items=_headed(*_IR27_DAYS))


# IR-34: the after-Vardavar Wednesdays and Fridays a winter borrows (the Cyprian week's,
# p517.077 and p518.023; the Maccabees week's, p519.017 and p519.035), read once the
# numbered ones after the octave are spent; in the summer they are the weeks' own, printed.
_IR34_DAYS = ("p517.077", "p518.023", "p519.017", "p519.035")


def _find_ir34(day: _Day):
    if day.date.month <= 2 and day.offset < -70 and _headed_day(day, _IR34_DAYS):
        yield _Found("IR-34.borrowed-week", items=_headed(*_IR34_DAYS))


def _find_aliturgical(day: _Day):
    if -69 <= day.offset <= -66 and not day.readings:
        yield _Found("print.aliturgical-day")


_BASIS_FINDERS = (_find_aliturgical, _find_ir1, _find_ir2, _find_ir3, _find_ir4, _find_ir5,
                  _find_ir7_ir10, _find_ir11, _find_ir12, _find_ir16, _find_ir18, _find_ir22,
                  _find_ir23_ir24, _find_ir25, _find_ir27, _find_ir32, _find_ir34,
                  _find_conflicts)


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

# The Remembrance of the Holy Martyrs of the Armenian Genocide is a fixed CIVIL-date
# commemoration kept on April 24. The cross-year-validated table keys days by their
# *liturgical* (Easter-offset) coordinate, so a genocide note baked into one key's
# label floats onto whatever civil date that coordinate hits in another year. Re-anchor
# it to April 24: strip it wherever it was baked, and append it iff the date is Apr 24 of
# _GENOCIDE_REMEMBRANCE_FIRST_YEAR or later.
# Resolved through the catalog by id (``_genocide_remembrance``), like _EMBEDDED_FEAST: the
# literal is the thin-install fallback, kept equal to the current approved_en.
#
# The first year is 2015, for the same reason _FIXED_DATE_OBSERVANCES carries one: the
# martyrs of 1915 were canonized on April 23, 2015, and the observance is their feast as
# saints. Serving it on an earlier April 24 claims a commemoration of saints in a year the
# Church had none. Before 2015 the note is still stripped wherever the table baked it and is
# not appended, though sacredtradition.am prints "Remembrance of the Armenian Genocide
# (1915)" on every April 24 it publishes, 2001-2014 included -- a declared decline
# (dev/observance_ids._FIRST_YEAR_DECLINES; docs/observance-name-corrections.md
# section 9). Readings are unchanged: the martyrs have no proper (docs/sources/
# unresolved-conflicts.md section 16).
_GENOCIDE_REMEMBRANCE_ID = "remembrance_of_the_armenian_genocide"
_GENOCIDE_REMEMBRANCE = "Remembrance of the Holy Martyrs of the Armenian Genocide"
_GENOCIDE_REMEMBRANCE_FIRST_YEAR = 2015


def _genocide_remembrance():
    return _catalog_text(_GENOCIDE_REMEMBRANCE_ID, _GENOCIDE_REMEMBRANCE)


def _anchor_genocide_remembrance(label: str, d: datetime.date) -> str:
    """Return ``label`` with the Genocide Remembrance note anchored to April 24.

    The note is a distinct component; drop it wherever the Easter-keyed table baked it (it
    floats off April 24 in other years) and re-append it only on April 24, from
    ``_GENOCIDE_REMEMBRANCE_FIRST_YEAR``. Placeholders are deliberately NOT dropped here --
    this runs before the overlays that consume them."""
    remembrance = _genocide_remembrance()
    name = ObservanceName.parse(label).without({remembrance})
    if (d.month, d.day) == (4, 24) and d.year >= _GENOCIDE_REMEMBRANCE_FIRST_YEAR:
        name = name.with_tail(remembrance)
    return name.render()


_PLACEHOLDER_LABELS = ("(commemoration)", "(movable ordinary-time reading)")

# The undifferentiated fast marker, which is NOT served -- from the table or from the
# position families -- on any day that has a name besides it.
#
# It is an attribute of the day wearing a name's clothes. Where the day is the weekly fast
# and nothing else, the split labels above say so specifically. Everywhere else the marker
# only restates what the rest of the name already establishes: "Great Thursday" is inside
# Holy Week, "Third day of the Fast of Prophet Elijah" is a day of a fast, and neither
# needs a second component to say "and it is a fast". Nothing is lost that the calendar
# does not already determine -- whether a day is a fast is a function of the date, which
# this engine computes, not a fact only the source knew.
#
# The family that emits it is kept rather than deleted: it claims Holy Week's own
# Wed/Fri so those days do NOT fall through to the weekly split below, which would label
# them the ordinary weekly fast. It claims and emits nothing, which is exactly what it is
# for.
#
# Declared in dev/source_corrections.DECLINED_SOURCE_EN / _HY; see docs section 6e.
_BARE_FAST_MARKERS = ("Fast day", "Feast day")

# Source position labels the engine does not serve at all, from the rule or from the
# table. Unlike the bare markers above, these are not attributes restating another name:
# the 1915 Tonats'oyts does not support them. "Forty First day of Great Lent" is what the
# source prints on Lazarus Saturday (Easter-8), but the print ends the Forty Days on the
# Friday before (see the Great Lent family in _POSITION_FAMILIES, which stops at -9).
# dev/build_table.unanimous_feast reads this set so the table neither stores the label nor
# stamps its retired id. Declared for the reports in dev/observance_ids'
# _DECLINED_POSITION_LABELS_EN / _HY; docs/observance-name-corrections.md section 5.
_UNSERVED_POSITION_LABELS = frozenset({"Forty First day of Great Lent"})

# What the position overlay drops before it places anything: the placeholders (not
# observances) and the bare markers (attributes wearing a name's clothes). Hoisted
# because it is a fact about that overlay, not something to rebuild per request.
_POSITION_OVERLAY_DROPS = frozenset(_PLACEHOLDER_LABELS) | frozenset(_BARE_FAST_MARKERS)


# --------------------------------------------------------------------------- #
# Preface Sixth, the half that was missing: a companion is packed only when the year
# left it no day of its own.
#
# The Second Volume's preface (Sixth, p.556) licenses serving the companions its lines
# abbreviate away, and the engine honoured that clause alone. The sentence ends "and
# commemorate their names BY THAT CANON as they are set down in the First Volume" -- and
# the First Volume sets each canon down ONCE. So the licence covers only what the taregir
# had no room to lay down separately; where it gave the companion a day of its own,
# packing it commemorates the same canon twice in one year, which the book never does.
# It performs this very repair by hand at Second Volume p.574.
#
# Packing unconditionally is what shipped before, and it kept 16 canon-years twice --
# invisible to every per-day check, which classified the packed day an EXPANSION (this
# warrant) and found the companion's own day exact. Neither day was wrong; the pair was.
# Passages, pages and grabar: docs/sources/tonatsooyts-packed-saint-pools.md. Results and
# the residual: docs section 7b and dev/audit_duplicate_commemorations.py.
# --------------------------------------------------------------------------- #


def _pool_components(label):
    """``[(component, id)]`` for the parts of ``label`` that are packed-pool canons.

    In served order, which is head-first: the source keys a packed day's propers to its
    head canon and every stored packing is written that way round. A component the
    catalog does not resolve is simply not a pool member -- unlike dev/observance_ids,
    which raises, this is the serving path and must never fail on a name.
    """
    catalog = _OBSERVANCE_CATALOG
    out = []
    for part in ObservanceName.parse(label):
        sid = catalog.id_of(part)
        if packed_pool(sid) is not None:
            out.append((part, sid))
    return out


def _liturgical_year(d: datetime.date) -> int:
    """The liturgical year ``d`` falls in: ``y`` such that HE(y) <= d < HE(y+1).

    Heesnak (the Sunday closest to Nov 18) starts the Fast of Advent and so the Armenian
    church year. The same cut dev/audit_duplicate_commemorations.py measures duplicates by.
    """
    return d.year if d >= anchors(d.year)["HE"] else d.year - 1


def _canons_with_own_day(ly: int) -> frozenset:
    """Packed-pool canons that HEAD a day of their own in liturgical year ``ly``.

    This is the year's actual laydown, read off the engine's own output rather than
    re-derived: a canon heads a day when it is the first pool component that day carries.

    Reads the PRE-overlay commemoration, so it cannot recurse into
    :func:`_drop_owned_companions`, which consumes it -- and it does not need to, because
    that overlay never drops a head. The head set is the same before and after.

    Scanning a liturgical year costs ~20ms, paid once per year and then cached, and only
    ever paid on a day that is actually packed -- :func:`_drop_owned_companions` returns
    before asking otherwise, so an ordinary day never triggers a scan at all.

    The cache lives on the CATALOG (``ObservanceCatalog.own_day_cache``), not on this
    function, because the scan resolves components through it: a different catalog must
    not answer from a scan the previous one produced. Holding it there makes that true by
    construction -- swapping the catalog swaps the cache with it -- where an ``lru_cache``
    here needed a ``cache_clear()`` wired into the index accessor to notice.

    The window overshoots the supported range at both ends -- down to the November before
    ``MIN_YEAR`` (a January date sits in the previous liturgical year) and, for
    ``ly = MAX_YEAR``, up to the November after it. Deliberate: ``_compute_lectionary``
    carries no range guard -- that lives in the public wrapper -- the same way
    ``_prelent_cohort_layout`` is called for any year, and clamping instead would make a
    day's name depend on ``LECTIONARY_MIN_YEAR``, which is env-overridable. The top
    overshoot reads a year the engine does not validate, but no packed day falls between
    ``HE(MAX_YEAR)`` and the end of ``MAX_YEAR``, so nothing consults it.
    """
    cache = _OBSERVANCE_CATALOG.own_day_cache
    if ly in cache:
        return cache[ly]
    start, end = anchors(ly)["HE"], anchors(ly + 1)["HE"]
    heads = set()
    d = start
    while d < end:
        pool = _pool_components(_compute_lectionary(d)["Liturgical Day"])
        if pool:
            heads.add(pool[0][1])
        d += datetime.timedelta(days=1)
    cache[ly] = frozenset(heads)
    return cache[ly]


def _drop_owned_companions(label: str, d: datetime.date) -> str:
    """Drop packed companions of ``label`` that hold a day of their own in ``d``'s year.

    The head canon is never dropped -- it owns the day, its id, and its readings, so this
    is a name change and nothing more, and a dropped companion is still commemorated
    once: on the day it heads. A companion is dropped only when it sits in the SAME First
    Volume pool as the head (preface Sixth speaks of companions within one run) and that
    year laid it down on a day of its own.

    A companion the year-type states outright is dropped too (:data:`_PACKING_OVERRIDES`),
    for the canon that never heads a day and so has no own-day to detect.
    """
    pool = _pool_components(label)
    if len(pool) < 2:
        return label
    head_pool = packed_pool(pool[0][1])
    easter = calculate_gregorian_easter(d.year)
    stated = _PACKING_OVERRIDES.get(
        (f"{easter.month:02d}-{easter.day:02d}", pool[0][1]), frozenset())
    companions = [(text, sid) for text, sid in pool[1:]
                  if sid in stated or packed_pool(sid) is head_pool]
    if not companions:
        return label
    owned = (_canons_with_own_day(_liturgical_year(d))
             if any(sid not in stated for _, sid in companions) else frozenset())
    drop = {text for text, sid in companions if sid in stated or sid in owned}
    if not drop:
        return label
    # The head is never in ``drop``, so what is kept is never empty.
    return ObservanceName.parse(label).without(drop).render()


# --------------------------------------------------------------------------- #
# A packed day is named as the year's own Second Volume row names it
#
# Which pool canons share a day varies by year-type (see _PACKED_POOLS), and a table key
# is a coordinate shared by several year-types, so the entry stores the name most of its
# years print. Where the Second Volume row for THIS year's type is laid down
# (second_volume_laydown.tsv -> _CYCLE_SAINTS) and keeps the same head canon with the same
# readings, the row is the better witness for the companions: it is the printed line for
# the year, e.g. "Cyricus and Julitta, Vahan of Goghtn, Gordius ..." on January 22 of
# section Կ (p588.039-042), where the stored name lacks Vahan. On every cached day that
# has such a row (282 days, 2001-2026) the row's canons are the ones sacredtradition.am
# names. The readings are untouched: they are the head canon's either way.
#
# The row only ever ADDS a companion here. Where it names fewer canons than the stored
# name, the companion it leaves out has a day of its own in the row's year-type, and
# withdrawing it is _drop_owned_companions' decision: that overlay checks that the engine
# really does lay the canon down elsewhere in the year, which for a year-type the cache
# never saw it may not yet do.
# --------------------------------------------------------------------------- #


def _named_by_second_volume_row(label: str, d: datetime.date, readings) -> str:
    """``label`` named as this year's Second Volume row names the day, when that row has
    the same head canon and the same readings and names every canon ``label`` has plus at
    least one more. Returns ``label`` unchanged in every other case (no row, another
    head, a row with fewer canons, a label that carries anything besides pool canons, or
    a row the catalog cannot resolve)."""
    stored = _pool_components(label)
    if not stored or len(stored) != len(ObservanceName.parse(label)):
        return label
    row = _cycle_saint(d)
    if row is None or row[3] != list(readings) or not row[2]:
        return label
    printed = _pool_components(row[2])
    if (len(printed) != len(ObservanceName.parse(row[2]))
            or printed[0][1] != stored[0][1]):
        return label
    if not {sid for _text, sid in stored} < {sid for _text, sid in printed}:
        return label
    return row[2]


def _stored_generated_component(name, sid, has_shape):
    """The component of ``name`` that IS the observance ``sid``, else the first whose text
    has the right shape.

    ``_is_position_component`` and ``_is_eve_component`` recognise a component by its SHAPE
    ("Nth day of ...", "Eve of ..."), which is exactly what a rename is free to change. When
    it does, the stored component becomes invisible to the overlay, which then appends the
    regenerated one beside it and serves the same observance twice under two names. Asking
    by id first fixes that: the id is what does not move.

    The shape predicate stays as the fallback -- for a day whose readings and coordinate
    identify nothing (an uncovered family), a thin catalog, or a stored component that has
    no id at all.
    """
    if sid:
        by_id = name.find(lambda p: _OBSERVANCE_CATALOG.id_of(p) == sid)
        if by_id is not None:
            return by_id
    return name.find(has_shape)


# The Nativity octave reaching into the Fast of the Catechumens (issue #86). "When the year's
# letter is Ա the Nativity octave takes two days into the fast, and when it is Բ one day"
# (p464.003-006): with Easter on March 22 in a common year the fast opens on January 12,
# and January 12 and 13 are both octave days; with Easter on March 23 in a common year, or
# March 22 in a leap year, it opens on January 13, the octave's last day. The octave is
# kept there "with office and Liturgies" (p464.006-007), so the table's stored octave day
# stays, readings and name; but the Second Volume names the fast as well, first:
# «12. Բշ. ԱԿ. պահոց։ Եօթներորդ օր Ծննդեան» and «13. Գշ. ԲՁ. պահոց։ Ութերորդ օր Ծննդեան»
# (p557.011-014). So there the fast's day is served ahead of the octave's, the one place two
# position components stand in one name. 8 days in 1924-2532 (January 12 and 13 of the
# four common years with Easter on March 22), the first 2285-01-12; the one-day case falls
# in no year of the range.
_FAST_OVER_OCTAVE = (
    frozenset(_POSITION_IDS["{ord} day of the Fast of the Catechumens (Arachavorats)"].values()),
    frozenset(_POSITION_IDS["{ord} day of Nativity"].values()),
)
_OCTAVE_DAY_TEXTS = frozenset(
    f"{_ORDINAL_WORDS[n - 1]} day of Nativity" for n in _POSITION_IDS["{ord} day of Nativity"])


def _fast_over_octave(stored, d) -> bool:
    """True where ``d``'s position rule names a day of the Fast of the Catechumens and the
    stored position component ``stored`` is a day of the Nativity octave: the two are both
    served, the fast first (see _FAST_OVER_OCTAVE)."""
    fast_ids, octave_ids = _FAST_OVER_OCTAVE
    return (_position_observance_id(d) in fast_ids
            and (stored in _OCTAVE_DAY_TEXTS
                 or _OBSERVANCE_CATALOG.id_of(stored) in octave_ids))


def _counted_otherwise(stored, position) -> bool:
    """True where the stored position component ``stored`` and the label the rule
    regenerates for the date, ``position``, are the same family -- one template -- with
    different ordinals.

    An ordinal is a count over the civil year (the n-th Sunday after the octave, the n-th
    day of a fast), and a stored component is a value every cached year sharing a table key
    agreed on. Where the two name the same family and differ only in the number, the key is
    shared by year types whose counts differ, and the count is what the print numbers.
    The case today: the Barekendan of the Catechumens (Easter-70) and the two Sundays after
    it, keyed on an Easter band that holds years whose first Sunday after the octave falls
    a week apart. The print numbers that Sunday Second in sections Հ (p591.005) and Ձ
    (p593.005) and Third in Ո (p608.016), counting from the first Sunday after January 13
    (p459.077); the bands' cached years stored Third and Fourth. 177 days in 1924-2532,
    none in 2001-2027.
    """
    if stored == position:
        return False
    for template in _POSITION_IDS:
        if "{ord}" not in template:
            continue
        forms = {template.format(ord=w) for w in _ORDINAL_WORDS}
        if position in forms:
            return stored in forms
    return False


def _apply_position_label(label: str, d: datetime.date, readings=None) -> str:
    """Head ``label`` with ``d``'s regenerated calendar-position label (see
    :func:`_apply_position_head`), and after it the weekly fast on a day whose position
    family is another (see :data:`_WEEKLY_FAST_BESIDE`)."""
    named = _apply_position_head(label, d, readings)
    beside = _weekly_fast_beside(d)
    if beside is None:
        return named
    name = ObservanceName.parse(named, drop=())
    if beside in name.parts:
        return name.render()
    return name.insert_after_head(beside, _is_position_component).render()


# The weekly fast beside another position label (IR-25 tier 2, docs/sources/inferred-rules.md)
#
# The weekly Wednesday and Friday fasts begin again on the Friday after the Ascension:
# «Ուրբաթ. սկիզբն պահոց» (p498.005). The Wednesday and Friday after it (Easter+45 and +47)
# are therefore weekly fasts as well as the 46th and 48th days of Eastertide. The print
# heads them with their weekdays only (p499.045, p499.086), so that they keep the weekly
# fast is read from p498.005, not printed on the day. sacredtradition.am marks both "Fast
# day" in every cached year, and so do the Օրացոյցներ read (Etchmiadzin 2014-2020 and
# 2022-2025, Antelias 2020-2025, Constantinople 2021). The Eastertide day count claims the
# position slot, so the fast is served after it, as the Օրացոյց prints it: "Forty Sixth day
# of Eastertide -- Wednesday Fast". It is the same observance as every other weekly fast
# (``wednesday_fast``, ``friday_fast``), not a new one.
#
# Not on the Assumption's octave, whose fourth and sixth days can be a Wednesday and a
# Friday: the print lays the nine days out as one festal cycle of three, repeated, with no
# fast (p524.087-089), and the penitential Wednesday and Friday return only after them
# (p525.028, p525.047). Etchmiadzin and the Companion mark no fast there; Antelias (from
# 2022), Constantinople 2021 and sacredtradition.am do, and are not followed.
_WEEKLY_FAST_BESIDE = {45: "Wednesday Fast", 47: "Friday Fast"}


def _weekly_fast_beside(d: datetime.date):
    """The weekly-fast label ``d`` carries beside its own position label, or ``None``."""
    literal = _WEEKLY_FAST_BESIDE.get((d - calculate_gregorian_easter(d.year)).days)
    if literal is None:
        return None
    return _catalog_text(_POSITION_IDS[literal][None], literal)


def weekly_fast_label(d: datetime.date):
    """``d``'s weekly-fast label ("Wednesday Fast" / "Friday Fast", as the template has
    it), or ``None``: its position label where that is the weekly split, else the one
    :func:`_weekly_fast_beside` adds. Public because ``dev/source_corrections`` folds the
    source's bare "Fast day" to it on exactly these days, and a second copy of the rule
    would drift."""
    position = _position_label(d)
    if position in _WEEKLY_FAST_BESIDE.values():
        return position
    return _WEEKLY_FAST_BESIDE.get((d - calculate_gregorian_easter(d.year)).days)


def _apply_position_head(label: str, d: datetime.date, readings=None) -> str:
    """Head ``label`` with ``d``'s regenerated calendar-position label.

    The table stores only the components that are invariant for a liturgical coordinate
    (``dev/build_table.unanimous_feast``), so the position label -- which depends on the
    civil year -- is added here instead. A stored label that already carries its own
    position component keeps it: those are the coordinates where every year agreed, so the
    stored value and the regenerated one are the same string.

    Where the stored label is empty or a placeholder, the position label becomes the whole
    name. That is the point: a day whose entire source name was its position ("Fourth
    Sunday after Nativity") previously fell through to "(commemoration)" or "(movable
    ordinary-time reading)", which bahk had to discard as "no feast".

    A stored position component is kept verbatim rather than replaced by a fresh
    recomputation: some families are not exact on every occurrence (see
    :func:`_position_label`), so the validated STORED value is trusted over regeneration.
    The one exception is a catalogued rename (found via ``readings`` or, on a day with no
    readings, ``d``'s calendar coordinate) -- a human decision current as of the last
    catalog rebuild, which overrides even a stored value.

    ``readings=None`` (the default) skips resolution entirely, distinct from
    ``readings=[]``: the former means the caller never asked for it (every dev
    verification script); the latter is a real, aliturgical day from the actual serving
    path, which still needs :func:`_position_coordinate`'s fallback attempted.

    **The coordinate guard.** A coordinate lookup is only ever offered when the stored
    label either carries no position component or carries one the rule agrees with. A
    coordinate hit restates the rule rather than corroborating it (see
    :func:`_resolve_generated_text`), so on the one occasion the two authorities visibly
    disagree -- a stored, cross-year-validated component that is not what the rule would
    print -- the stored value wins and no rename is applied, which is exactly the
    behaviour before the coordinate route existed. The one exception is a stored component
    of the rule's own family with another ordinal (:func:`_counted_otherwise`): there the
    two name the same series, and the count is the civil year's.

    It never fires in the supported range: the table and the rule agree on all 6,312 days
    that have both (``tests/test_coordinate_index.py``). It is here for the moment that
    range moves. ``LECTIONARY_MAX_YEAR`` is env-overridable by design -- the deploy
    runbook widens it with a one-line ``gcloud run services update``, and the engine's own
    ``ValueError`` tells a library consumer to do the same -- so a build-time assertion
    and a CI sweep, both bounded by ``MIN_YEAR``/``MAX_YEAR``, are not in the path when
    someone widens the range against an already-shipped index. This guard is.
    """
    name = ObservanceName.parse(label, drop=_POSITION_OVERLAY_DROPS)
    position = _position_label(d)
    if position is None or position in _BARE_FAST_MARKERS:
        # The bare marker is not served, from either source -- see _BARE_FAST_MARKERS.
        # ``or label`` is unreachable in the supported range (no day's name is the marker
        # and nothing else) and exists so this can never return an empty name.
        return name.render() or label
    if readings is None:
        stored, resolved = name.find(_is_position_component), position
    else:
        coordinate = _position_coordinate(d)
        declared = _position_observance_id(d)
        sid = _resolve_generated_id(readings, "position", coordinate, declared)
        stored = _stored_generated_component(name, sid, _is_position_component)
        # The coordinate guard, asked by identity rather than by text: a stored component
        # this rule already names (same id) is a RENAME and agrees, where comparing the two
        # strings would read it as a disagreement and withhold the coordinate from the very
        # rename it is carrying. A genuinely different observance still blocks it.
        agrees = (stored is None or stored == position
                  or (sid is not None and _OBSERVANCE_CATALOG.id_of(stored) == sid))
        # The declared id is stated data, not an inference -- but it is withheld under
        # the same guard, because the guard is not about how strong the rule's evidence
        # is. It is about the table and the rule naming DIFFERENT observances for the day,
        # and there the stored, cross-year-validated value wins whatever the rule knows
        # about itself.
        resolved = _resolve_generated_text(
            position, readings, "position", coordinate if agrees else None,
            declared if agrees else None)
    if stored is not None and _fast_over_octave(stored, d):
        # Not a disagreement but two observances of the day: the fast's day is served
        # ahead of the stored octave day, as the Second Volume prints them (#86).
        fast = position if readings is None else _resolve_generated_text(
            position, readings, "position", coordinate, declared)
        return name.with_head(fast).render()
    if stored is not None and _counted_otherwise(stored, position):
        # The same observance family with another number: the count is the civil year's,
        # the stored ordinal a value shared with years that count otherwise (see
        # _counted_otherwise). The rule's label, and its declared id, replace it.
        recount = position if readings is None else _resolve_generated_text(
            position, readings, "position", coordinate, declared)
        return name.replace(lambda p: p == stored, recount).render()
    if stored is not None:
        # Only a catalogued RENAME (resolution produced something other than the rule's
        # own literal) may touch a stored component. Comparing against ``stored`` instead
        # would let the literal overwrite a stored, validated value that the rule simply
        # disagrees with -- the case the coordinate guard exists to lose.
        if resolved != position:
            name = name.replace(lambda p: p == stored, resolved)
        return name.render() or label
    return name.with_head(resolved).render()


# Observances fixed to a civil date that the source's ENGLISH never names, though its
# Armenian does. Unlike a position or eve label these are not computed from the calendar
# and not abbreviated from a longer printed form -- they are days the source's English
# simply omits, so they are declared here, one entry per date, and counted by their own
# ratchet (dev/observance_ids._ADDED_OBSERVANCES, OBSERVANCE_ADDITION_DAYS).
#
# Each entry carries the first year it applies. That is unusual -- the rest of the engine
# is a function of the liturgical calendar, not of history -- and it is here because the
# introduction of a new feast is a real, datable event, rare enough to be worth spelling
# out rather than smoothing over. Serving a rite before it was instituted is not a rounding
# error; it is a claim about what the Church did in a year it did not do it.
#
# Jan 1: the Prayer of Thanks and Pomegranate Blessing, instituted by Karekin II and served
# at the turn of the year in every Armenian church SINCE 2015. Before that the engine names
# nothing on Jan 1 beyond the day's position. sacredtradition.am prints "Կաղանդ. տարեմուտ"
# there in Armenian (and nothing in English), but the 1915 Tonatsoyts itself carries no such
# entry -- grabar-ocr/corpus has no occurrence of Կաղանդ on any of its 189 pages -- so the
# civil New Year is the scrape's addition, not the book's, and it is not served. See
# docs/observance-name-corrections.md section 9.
_FIXED_DATE_OBSERVANCES = {
    (1, 1): ("blessing_of_the_pomegranates", "Blessing of the Pomegranates", 2015),
}


def fixed_date_label(d: datetime.date):
    """``d``'s fixed civil-date observance, or ``None`` before the year it was instituted.

    Public because the review document, the catalog build and the verifiers all have to
    enumerate exactly what the engine can emit, and a second copy of this mapping would
    drift.
    """
    entry = _FIXED_DATE_OBSERVANCES.get((d.month, d.day))
    if entry is None:
        return None
    sid, name, first_year = entry
    return _catalog_text(sid, name) if d.year >= first_year else None


def _apply_fixed_date_label(label: str, d: datetime.date) -> str:
    """Insert ``d``'s fixed civil-date observance ahead of the commemoration.

    Position first, then this, then the commemoration -- the order the source's own
    Armenian uses on Jan 1 ("Գ օր Ս. Ծննդեան պահոց — Կաղանդ. տարեմուտ ..."). Runs after
    :func:`_apply_position_label` so the position component is already at the head.
    """
    fixed = fixed_date_label(d)
    if fixed is None:
        return label
    name = ObservanceName.parse(label, drop=_PLACEHOLDER_LABELS)
    if fixed in name.parts:
        return name.render()
    return name.insert_after_head(fixed, _is_position_component).render()


def _is_eve_component(component: str) -> bool:
    """True if a stored component is already an ``Eve of ...`` note.

    The sibling of :func:`_is_position_component`. Both are here so that "which component
    is this one" is asked in one place per kind: ``ObservanceName`` deliberately holds no
    opinion about what the engine's components mean, and a bare ``startswith`` repeated at
    each site is how the position overlay's own predicate came to be spelled two ways.
    """
    return component.startswith("Eve of ")


def _is_position_component(component: str) -> bool:
    """True if a stored component is already a calendar-position label."""
    return bool(_POSITION_COMPONENT_RE.match(component))


def _apply_eve_label(label: str, d: datetime.date, readings=None) -> str:
    """Add ``d``'s regenerated ``Eve of ...`` component to ``label``, last or first.

    The source prints the eve last, after the commemoration, so this appends where
    :func:`_apply_position_label` prepends -- except on a day of the Nativity octave, where
    the Second Volume prints the eve first: «11. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոցն։
    Վեցերորդ օր Ծննդեան» (p557.008-010), «13. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոց։ Ը. օր
    Ծննդեան եւ Թըլփատութիւն» (p562.006-008); also p560.026-028. There the eve is put at
    the head.

    A name that already carries an eve keeps its wording -- either the table kept it (every
    year sharing the key agreed) or a composite named the day, and in both cases the stored
    wording is normally the validated one, trusted over a fresh recomputation for the same
    reason :func:`_apply_position_label` trusts a stored position component. The one
    exception is a catalogued rename (``readings`` lets :func:`_resolve_generated_text`
    find one), which replaces even a stored eve component. Its place is not kept: on a
    Nativity octave day a stored eve is moved to the head as well (no day in 1924-2532 has
    one stored there; ``tests/test_fast_over_octave.py`` calls this with one).

    ``readings`` behaves exactly as it does for :func:`_apply_position_label`, and the
    coordinate guard documented there applies here too, against the stored eve component.
    """
    eve = _eve_label(d)
    if eve is None:
        return label
    name = ObservanceName.parse(label, drop=_PLACEHOLDER_LABELS)
    if readings:
        coordinate = _eve_coordinate(d)
        declared = _eve_observance_id(d)
        sid = _resolve_generated_id(readings, "eve", coordinate, declared)
        stored = _stored_generated_component(name, sid, _is_eve_component)
        agrees = (stored is None or stored == eve
                  or (sid is not None and _OBSERVANCE_CATALOG.id_of(stored) == sid))
        resolved = _resolve_generated_text(
            eve, readings, "eve", coordinate if agrees else None,
            declared if agrees else None)   # see _apply_position_label's note
    else:
        stored, resolved = name.find(_is_eve_component), eve
    first = name.has(_is_octave_day_component)
    if stored is not None:
        if resolved != eve:                       # see _apply_position_label
            name = name.replace(lambda p: p == stored, resolved)
            stored = resolved
        if first:
            name = name.without((stored,)).with_head(stored)
        return name.render() or label
    return (name.with_head(resolved) if first else name.with_tail(resolved)).render()


def _is_octave_day_component(part) -> bool:
    """True if ``part`` is a day of the Nativity octave ("Sixth day of Nativity"), by its
    English or its catalogued id (see _FAST_OVER_OCTAVE)."""
    return (part in _OCTAVE_DAY_TEXTS
            or _OBSERVANCE_CATALOG.id_of(part) in _FAST_OVER_OCTAVE[1])


# --------------------------------------------------------------------------- #
# Joined days whose second proper an inferred rule adds
#
# Three kinds of day name two printed propers, and the tier that serves the day stores one.
# The print names both and gives no order of readings, so whether the second is read is an
# inferred rule, and each of these reads it (docs/sources/inferred-rules.md):
#
#   IR-4 (iii)  the sixth day of the Nativity octave (Jan 11) on the Barekendan Sunday of
#               the Catechumens, type Ա (section Ա, p557.008-010), and the seventh day
#               (Jan 12) on it, type Բ (section Բ, p560.026-028): the octave day's three,
#               then the Barekendan's three (p462.038-049). January 13 in type Գ, the same
#               rule, is served by _tier_nativity_octave.
#   IR-23       the First Sunday after the octave on that Barekendan (types Դ to Ժ): the
#               First Sunday's morning Gospel and Midday (p459.077-090), then the
#               Barekendan's Midday.
#   IR-24       Sts. Gordius, Polyeuctus and Grigoris, always named after another canon
#               («- և», never first): the first-named canon's readings, then their canon's
#               four (p461.084-093).
#
# A post-pass, not a tier: each rule picks its day by its ObservanceIds, which are settled
# only after the overlays (_drop_owned_companions, the Second Volume row), so it reaches
# the day whichever tier served it. It runs after ObservanceIds and before
# _serve_print_citations, so every register after it (print citations, Services, the
# alignment) sees the whole list. It only adds readings: each rule returns None on a day
# that already has them. The day is served Source "generative-composite", Confidence
# "inferred-rule", with a Note naming the rule.
# --------------------------------------------------------------------------- #

_BAREKENDAN_OF_CATECHUMENS = "eve_of_fast_of_catechumens"
_GORDIUS = "gordius_polyeuctus_and_grigoris"

# Their canon, Midday only (First Volume p461.084-093), in the source's book heads as the
# tables hold them. No table holds it: the source never serves it.
_GORDIUS_CANON = (
    "Wisdom 2.23-3.8", "Isaiah 16.9-12",
    "St. Paul's Second Epistle to the Corinthians 5.1-5", "Luke 21.12-19",
)


def _first_sunday_after_octave_readings(tables) -> list:
    """The First Sunday after the Nativity octave's proper (PnSun '1'): its morning
    Gospel, Luke 4.14-30, then its Midday three (p459.077-090)."""
    entry = tables.get("PnSun", {}).get("1")
    return list(entry["readings"]) if entry else []


def _joined_with(first: list, then) -> list:
    """``first``, then the readings of ``then`` it lacks, in their order."""
    return list(first) + [r for r in then if r not in first]


def _octave_day_on_barekendan(octave_day, ids, readings, tables):
    """IR-4 (iii) where ``octave_day`` falls on the Barekendan Sunday of the Catechumens:
    the octave day's three, then the Barekendan's three. None on any other day, or where
    the Barekendan's are already read."""
    if set(ids) != {_BAREKENDAN_OF_CATECHUMENS, octave_day}:
        return None
    eve = _eve_of_fast_readings(tables)
    if not eve or set(eve) <= set(readings):
        return None
    return _joined_with(readings, eve)


def _sixth_day_on_barekendan(ids, readings, tables):
    """IR-4 (iii) on January 11 in type Ա: the sixth day's three, then the Barekendan's
    three."""
    return _octave_day_on_barekendan("sixth_day_of_nativity", ids, readings, tables)


def _seventh_day_on_barekendan(ids, readings, tables):
    """IR-4 (iii) on January 12 in type Բ (widened 2026-12-30): the seventh day's three,
    then the Barekendan's three. No day in 1924-2532; the first is 2600-01-12."""
    return _octave_day_on_barekendan("seventh_day_of_nativity", ids, readings, tables)


def _first_sunday_on_barekendan(ids, readings, tables):
    """IR-23: the First Sunday's proper (its morning Gospel and Midday), then the
    Barekendan's Midday. None on any other day, or where the First Sunday's are read."""
    if not {"first_sunday_after_nativity", _BAREKENDAN_OF_CATECHUMENS} <= set(ids):
        return None
    first = _first_sunday_after_octave_readings(tables)
    if not first or set(first) <= set(readings):
        return None
    return _joined_with(first, readings)


def _gordius_after_the_first_canon(ids, readings, tables):
    """IR-24: the first-named canon's readings, then Gordius's four. None where Gordius is
    not named, or named first (no day in 1924-2532), or where his four are read."""
    if _GORDIUS not in ids[1:] or set(_GORDIUS_CANON) <= set(readings):
        return None
    return _joined_with(readings, _GORDIUS_CANON)


def _serve_joined_days(result: dict, tables=None) -> dict:
    """Add, in place, the second proper an inferred rule reads on a joined day (IR-4 on
    January 11 and 12, IR-23, IR-24; see the section note). The day is then served
    ``generative-composite`` and ``inferred-rule``, with the rule's Note."""
    if tables is None:
        tables = _TABLES
    ids = result.get("ObservanceIds") or []
    readings = result.get("ReadingsList") or []
    for rule, note in _JOINED_DAY_RULES:
        joined = rule(ids, readings, tables)
        if joined is not None:
            served = {"ReadingsList": joined, "Source": "generative-composite",
                      "Confidence": "inferred-rule", "Note": note}
            # Confidence and Note in their usual place, after Source, as the tiers set them.
            ordered = {}
            for key, value in result.items():
                if key in ("Confidence", "Note"):
                    continue
                ordered[key] = served.get(key, value)
                if key == "Source":
                    ordered["Confidence"], ordered["Note"] = served["Confidence"], note
            result.clear()
            result.update(ordered)
            break
    return result


def compute_armenian_lectionary(target_date: datetime.date,
                                language: str = "en", see: Optional[str] = None) -> dict:
    """Return the liturgical day and readings for ``target_date``.

    Thin wrapper over :func:`_compute_lectionary` that re-anchors fixed civil-date
    commemorations (Genocide Remembrance -> April 24, from 2015) which the Easter-keyed
    table would otherwise misplace, and re-adds the components a table key shared by several
    civil years cannot hold: the calendar-position label at the head
    (:func:`_apply_position_label`) and the ``Eve of ...`` note at the tail
    (:func:`_apply_eve_label`).

    It also drops a packed companion canon the year gave a day of its own
    (:func:`_drop_owned_companions`) -- the other direction of the same problem, and for
    the same reason: which canons a day carries varies by year-type, so a coordinate-keyed
    table cannot state it and it has to be decided per date.

    ``language`` selects the language of the human-readable names: ``"en"`` (default)
    or ``"hy"`` for Classical Armenian. In ``"hy"`` the feast (``Liturgical Day``) and
    the book names in ``ReadingsList`` come from sacredtradition.am
    (scraped offline into ``data/{feast,book}_names_hy.json``); any name with no known
    Armenian form is left in English. Provenance fields stay English (see
    :func:`_localize`).

    ``ReadingsRefs`` gives every reading in ``ReadingsList`` as a structured
    ``{"book", "start_chapter", "start_verse", "end_chapter", "end_verse", "citation",
    "printed", "kind", "ranges", "mid_verse", "alignment"}`` dict instead of an English
    citation string, so a consumer does not have to parse "Mark 15.42-16.1" back apart
    itself. It is one dict per ``ReadingsList`` entry, in the same order. ``ranges`` lists
    every range the citation names (each with the five span keys), and the top-level span is
    the first of them; a citation of several pieces names one each: a Song of Songs
    reading with the Armenian addition after 8:14, served as chapter 9 (``"Song of Solomon
    8.14, Song of Solomon 9.1-6"``), and a reading whose 1895 base is a list (a cento). The
    source's Daniel/Azariah composite is served as the print cites it, one range,
    ``"Daniel 3.1-90"``. ``book`` is always the
    served English head, independent of ``language``. ``kind`` is ``old_testament``,
    ``acts``, ``epistle`` or ``gospel``.

    ``ReadingsList`` and ``ReadingsRefs`` serve each reading at its 1895 Grabar base
    (``alignment.py``, from ``docs/sources/print-alignment.tsv``). ``printed`` is the
    printed Տօնացոյց's citation, ``mid_verse`` the verses the reading starts or ends inside
    (``"start"``, ``"end"``, ``"inner"``), and ``alignment`` the ranges to fetch its text by,
    ``[{"usfm", "start_chapter", "start_verse", "end_chapter", "end_verse", "numbering",
    "fit"}]``, in the KJV's numbering under ``"en"`` and Nor Ejmiatsin's under ``"hy"``:
    the one key of ``ReadingsRefs`` that varies with ``language``.

    ``Services`` says what is read in each service of the day, from the printed
    Տօնացոյց's rubrics: one group per service, ``{"id", "name", "hour", "items":
    [{"type", "index", "part", "basis"}]}``, ``items`` in printed order. An item of
    ``type`` ``"reading"`` has ``index`` a place in ``ReadingsList`` and ``ReadingsRefs``; a
    reading the book reads again («… առաւօտեանն է», "… is the morning's") is its index
    appearing again, and ``ReadingsList`` and ``ReadingsRefs`` list it once. An item of
    ``type`` ``"non_scripture_reading"`` has ``index`` a place in ``NonScriptureReadings``,
    the readings the print appoints that are not scripture (#135), by reference only,
    ``[{"id", "name", "source": {"work", "date"}}]``, ``[]`` on most days. See
    :func:`_services`, :func:`_place_non_scripture` and
    ``docs/sources/tonatsooyts-reading-services.md``.

    English book heads are the NKJV's ("Romans", "1 John", "Acts"), not the source's
    ("St. Paul's Epistle to the Romans"); see ``book_names.py``. The rename is applied
    to the served strings only -- the shipped tables keep the source's wording.

    ``Observances`` is ``Liturgical Day`` as the ordered list it already is internally --
    one dict per component, in served order::

        {"id": "great_friday", "name": "Great Friday", "is_fast": True, "is_comm": False}

    ``id`` is the stable catalog key a consumer should persist instead of display text
    (see "Observance ids are stated, not derived" in CLAUDE.md); ``name`` is that
    component's served text, in ``language``, so ``" -- ".join(o["name"] for o in
    Observances)`` reproduces ``Liturgical Day`` and no consumer has to split the string.

    The attributes are per-*observance* human-reviewed marks, each stated in a column of
    ``dev/observance_name_review.tsv`` and INDEPENDENT of one another:

      ``is_fast``  the observance is a fast (see "Fasts are marked per observance id")
      ``is_comm``  it commemorates a person or an event, rather than only locating the day
                   in the calendar (see "Commemorations are marked per observance id")

    Neither is the other's negation: they are both true on a named Lenten Sunday and both
    false on an ordinal-day label. Nor are they claims about the DATE -- ``is_fast`` says nothing
    about whether today is a fast day, which needs the feast/fast precedence rules this
    engine does not implement, and which 701 days in range answer differently from any
    single component. **A new observance attribute is a new key here, never a new field.**

    ``ObservanceIds`` is the id projection of ``Observances`` -- the same ids, in the same
    order, kept as its own field because it is the published 2.0.0 key.

    Both are all or nothing: ``[]`` if any component has no catalog entry, since a partial
    list would silently identify a different day than the one served. So an empty list
    means "this day did not resolve" and nothing else -- check it before reading the
    attributes, as on a thin checkout (no ``observance_catalog.json``) every day is ``[]``.

    ``Language`` names the language of the names (``"en"`` or ``"hy"``), and ``Version``
    the package version that served the response (``armenian_lectionary.__version__``,
    semver), the last key.

    Raises ``ValueError`` for a date outside ``MIN_YEAR``-``MAX_YEAR``: by default, before
    1924, the year the Armenian Church adopted the Gregorian calendar. There is no upper
    limit by default. :func:`calculate_liturgical_mode` is NOT restricted this way; it is
    pure arithmetic on the paschal cycle and correct for any date.
    """
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(
            f"unsupported language {language!r}; expected one of "
            f"{', '.join(SUPPORTED_LANGUAGES)}")
    see = _sees.canonical_see(see)
    if not MIN_YEAR <= target_date.year <= MAX_YEAR:
        raise ValueError(
            f"date {target_date.isoformat()} is outside the supported range "
            f"({_supported_range_text()}); the Armenian Church adopted the Gregorian "
            f"calendar on 1 January 1924 "
            f"(override with LECTIONARY_MIN_YEAR / LECTIONARY_MAX_YEAR)")
    result = _compute_lectionary(target_date)
    readings = result.get("ReadingsList", [])
    result["Liturgical Day"] = _apply_eve_label(
        _apply_fixed_date_label(
            _apply_position_label(
                _anchor_genocide_remembrance(
                    _drop_owned_companions(result["Liturgical Day"], target_date),
                    target_date),
                target_date, readings),
            target_date),
        target_date, readings)
    result["Mode"] = calculate_liturgical_mode(target_date)
    # Keyed here to keep the response's key order; built below, from the print's citations.
    result["ReadingsRefs"] = []
    result["Services"] = []
    result["NonScriptureReadings"] = []
    result["Psalms"] = []
    result["OfficeGospels"] = []
    result["Basis"] = None
    # Resolved from the ENGLISH label, before _localize rewrites it for language="hy" --
    # the catalog's reverse index is keyed on English, and the ids must not vary by
    # language (see tests.test_observance_ids.TestObservanceIdsAreLanguageIndependent).
    result["Observances"] = _observances(result["Liturgical Day"])
    result["ObservanceIds"] = _ids_of(result["Observances"])
    # A joined day's second proper, by an inferred rule (IR-4, IR-23, IR-24): keyed on the
    # ids, and read by every register after it.
    _serve_joined_days(result)
    # A Second Volume row that reads another canon's Book and Gospel (Abgar's Tuesday in 14
    # sections): its readings, and the ids of the proper read, which the registers behind
    # Services are keyed on. The psalm, which the rubric does not name, stays the day's.
    proper = _serve_second_volume_reads(result, target_date)
    _serve_print_citations(result, proper)
    # The print's citations (NKJV heads): what every register behind Services is keyed on.
    printed = [served_citation(r) for r in result.get("ReadingsList", [])]
    entries = _READING_SERVICES.entries(printed, proper)
    result["Services"], result["NonScriptureReadings"] = _services(
        printed, proper, language, entries)
    result["Psalms"] = _serve_psalms(result["Services"], printed, result["ObservanceIds"],
                                     target_date.weekday(), language, entries)
    result["OfficeGospels"] = _serve_office_gospels(
        result["Services"], printed, result["ObservanceIds"], target_date,
        result["Mode"]["Number"], language)
    corrections = _entry_corrections(entries, len(printed))
    see_day = None
    if see is not None:
        # The see's calendar (#171): after the psalms and office Gospels, before Basis.
        printed, corrections, see_day = _serve_see(
            result, _see_reading(see, target_date), printed, corrections, language)
    result["Basis"] = _serve_basis(result, target_date, printed, entries, corrections,
                                   language, see_day)
    aligned = _serve_print_alignment(result, printed, proper)
    result["ReadingsRefs"] = _readings_refs(
        [a.citation if a else p for p, a in zip(printed, aligned)], printed, aligned,
        language, corrections)
    result = _serve_book_names(_localize(result, language))
    if see_day is not None:
        result = _with_see(_see_source(result, see_day), see)
    # The package version, on every response, so a client of the hosted API can tell which
    # release served it. Imported here, not at module level: the package's __init__
    # imports this module before it sets __version__.
    from armenian_lectionary import __version__
    result["Version"] = __version__
    return result


@dataclass(frozen=True)
class _TierResult:
    """One tier's answer for a date: everything ``_compute_lectionary`` needs to
    build the result dict, and nothing about how the tier reached it.

    Compares by value but is NOT hashable: ``frozen=True`` generates a ``__hash__``
    over the fields, and ``readings`` is a list, so hashing one raises. Equality is
    the useful half for a test; nothing needs these in a set or a dict key.
    """
    label: str
    season: str
    readings: list[str]       # English citation strings, as served in ReadingsList
    source: str
    confidence: Optional[str] = None
    note: Optional[str] = None


# --------------------------------------------------------------------------- #
# The tier ladder
#
# Each adapter below wraps one precedence-tier resolver (unchanged -- several are
# called directly by dev/ tooling and tests, so their own signatures and return
# shapes stay exactly as they are) and repackages its answer as a _TierResult, or
# returns None if the tier does not apply to this date. _TIERS is the ladder
# itself: precedence is which adapter fires first, stated as an ordered tuple
# instead of the physical order of a branch chain.
#
# Reordering _TIERS is a change to what the engine serves. It is asserted, not
# merely laid out -- see tests/test_tier_ladder.py, which pins every contended
# pair and requires _TIERS to match the order the adapters are DEFINED in, so a
# precedence change stays as conspicuous as it was when this was a branch chain.
#
# A tier's Note is the prose it hands the consumer to explain the provenance and
# the confidence of what it served. They are hoisted here so the ladder itself
# reads as twelve short decisions rather than twelve paragraphs of text.
# --------------------------------------------------------------------------- #

_NOTE_SECOND_VOLUME_ROW = (
    "Day set by the Tonatsoyts Second Volume calendar for this year type (matched by this "
    "year's Easter date; a leap year reads January and February from the next section, as "
    "the book directs): the observance the printed line names, with its own proper "
    "readings -- on a line that joins two, those of the first named. No year of this type "
    "is in the reference calendar, so the printed line is served in place of what the "
    "engine would otherwise serve for the day, which no year of this type was compared on. "
    "Source-derived, not cross-year cache-validated.")

_NOTE_SECOND_VOLUME_IR_1 = (
    "Day set by inferred rule IR-1 (docs/sources/inferred-rules.md), not by a printed "
    "line. A leap year reads the Tonatsoyts Second Volume from two sections; where the two "
    "as printed would keep a saint of the post-Nativity pool twice, or not at all, the "
    "saint is kept once, as the book's own leap-year notes do for the pairs they name. The "
    "readings are the proper of the first saint named. Not printed and not cross-year "
    "cache-validated; filter on Source/Confidence if you need only printed or validated "
    "days.")

# Inferred rule id (the fourth element of a laydown record) -> the Note that names it.
_NOTE_SECOND_VOLUME_INFERRED_RULES = {"IR-1": _NOTE_SECOND_VOLUME_IR_1}

_NOTE_BORROWED_WEEKDAY = (
    "Readings by inferred rule IR-34 (docs/sources/inferred-rules.md). This winter has "
    "more weeks after the Nativity octave than the Tōnats'oyts First Volume prints, and "
    "this year type's Second Volume section reads them from the First Volume's weeks after "
    "Vardavar. The three numbered Wednesdays and Fridays after the octave (pp.459-460) are "
    "read first; once they are spent, a Wednesday or Friday reads its borrowed week's own "
    "pair (pp.517-519). The Tōnats'oyts does not state this. No year of this type is in the "
    "reference calendar, so the rule is served in place of the validated table's entry. "
    "Not printed and not cross-year cache-validated; filter on Source/Confidence if you "
    "need only printed or validated days.")

_NOTE_PRELENT_COHORT = (
    "Readings from the Tōnats'oyts First Volume (pp.464-465); the Second Volume "
    "names this feast per year-type and defers its readings there. Verse ranges "
    "follow the source (a few differ from sacredtradition.am by a versification "
    "convention; see dev/source_corrections.py).")

_NOTE_ALITURGICAL = (
    "No scripture readings are appointed for this day; it is kept as a penitential "
    "fast without a Divine Liturgy (an aliturgical day -- the ferial days of the "
    "Fast of the Catechumens). The empty reading set is intentional and validated "
    "against the Tōnats'oyts, not missing data.")

_NOTE_CYCLE_SAINT = (
    "Saint resolved from the Tonatsoyts Second Volume per-year-type calendar "
    "(matched by this year's Easter date); readings are that saint's proper. "
    "Source-derived, not cross-year cache-validated.")

_NOTE_GENERATIVE_SAINT = (
    "Best-guess readings from the canonical saint laydown; not cross-year validated "
    "(this saint-weekday is under-sampled in the reference data). Filter on "
    "Source/Confidence if you need only provably-validated readings.")

_NOTE_ANNUNCIATION = (
    "Best-guess readings from the Annunciation collision rule (Tonatsooyts "
    "pp. 486-488): the fixed Annunciation proper combined with the movable "
    "Lent/Holy-Week/Eastertide day it falls on, ordered by that day's rank. The "
    "reading order is rubric-deterministic but the day-portion may be liturgically "
    "reduced, so this is not cross-year validated. Filter on Source/Confidence if "
    "you need only validated readings.")

_NOTE_ANNUNCIATION_CANON = (
    "Readings by the Canon of the Annunciation (Tonatsooyts First Volume "
    "pp.486-487): the feast's seven proper readings, combined with the readings of "
    "the Lent, Holy Week or Eastertide day April 7 falls on as the canon directs "
    "for that day. Derived from the printed rubric, not cross-year validated "
    "against sacredtradition.am.")

_NOTE_ANNUNCIATION_SIXTH_SUNDAY = (
    "Readings by inferred rule IR-5 (docs/sources/inferred-rules.md). The Annunciation "
    "(Apr 7) falls on the Sixth Sunday of Great Lent. The Canon of the Annunciation "
    "(Tonatsooyts First Volume pp.486-487) has no sentence for the Sunday's readings; "
    "the Sunday's morning Gospel is read, then the feast's seven proper readings, then "
    "the Sunday's three Midday readings. Not cross-year validated. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_ANNUNCIATION_DAY_MIDDAY = (
    "Readings by inferred rule IR-11 (docs/sources/inferred-rules.md), kept by default. The "
    "Annunciation (Apr 7) falls on Lazarus Saturday. The Canon of the Annunciation "
    "(Tonatsooyts First Volume pp.486-487) reads the Saturday's morning readings first "
    "and gives the Midday to the feast, but does not say the Saturday's own Midday "
    "readings are dropped; they are kept, after the feast's seven. Open question: docs/sources/unresolved-conflicts.md. Not "
    "cross-year validated. Filter on Source/Confidence if you need only validated "
    "readings.")

_NOTE_PRESENTATION_WITH_DAY = (
    "Readings by inferred rule IR-10 (docs/sources/inferred-rules.md), provisional. The "
    "Presentation of the Lord (Feb 14) falls on a Sunday with readings of its own. The "
    "canon of the Presentation (Tonats'oyts First Volume pp.462-463) gives the Midday to "
    "the feast but does not say the Sunday's own Midday readings are dropped; they are "
    "kept, after the feast's. The canon's morning office reads the feast's evening Book "
    "and Gospel (p463.051-053); by this rule a Sunday's morning Gospel, where it has one, "
    "is not read. Open question: "
    "docs/sources/unresolved-conflicts.md. Not cross-year validated. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_PRESENTATION_ON_BAREKENDAN = (
    "Readings by inferred rule IR-7 (docs/sources/inferred-rules.md). The Presentation "
    "of the Lord (Feb 14) falls on a Barekendan Sunday. The Tōnats'oyts names both on "
    "the day and does not say what becomes of the Sunday's Midday readings; the feast's "
    "readings are read, then the Barekendan Sunday's three Midday readings. The canon's "
    "morning office reads the feast's evening Book and Gospel (p463.051-053); by this "
    "rule the Sunday's morning Gospel, where it has one, is not read. On the Bun "
    "Barekendan the Sunday's Myrrhbearers' Gospel, Matthew 27.57-61, is read after the "
    "feast's night Gospels (p463.045-047, p466.045-047; our reading of the two "
    "rubrics). Not cross-year validated. Filter on Source/Confidence if you need only "
    "validated readings.")

_NOTE_PRESENTATION_EVE = (
    "Readings for February 13 by the canon of the Presentation of the Lord (Tonats'oyts "
    "First Volume pp.462-463): the day's own readings, read at the Midday hour, followed "
    "by the six readings of the eve of the Presentation, read in the evening. The day's "
    "own observance follows the First Volume, or the Second Volume's calendar for the "
    "year type where it names one for February 13. Source-derived: this year's Easter "
    "offset is not cross-year validated against sacredtradition.am.")

_NOTE_FIRST_VOLUME_WINTER_CONTINUA = (
    "Source-derived readings from the Tōnats'oyts First-Volume movable ordinary-time "
    "continua (after-Theophany winter arc, pp.458-460, with the p.460 bridge into the "
    "after-Vardavar continua pp.517-519). This position is reached only in the "
    "latest-Easter winters, so it is single-sample in the cache and not cross-year "
    "validated; the readings are taken from the source directly. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_FIRST_VOLUME_SUMMER_CONTINUA = (
    "Readings from the Tōnats'oyts First Volume. This year has more weeks between the "
    "Transfiguration and the Fast of the Assumption than the First Volume prints, and "
    "its rubric (p.519) fills them from the pattern printed after the Theophany octave "
    "(pp.459-460, 1-2 Timothy with John): this day is read as that rubric names it. "
    "Source-derived, not cross-year validated against the reference calendar.")

_NOTE_FIRST_VOLUME_SUMMER_CONTINUA_NEXT_UNREAD = (
    "Readings by inferred rule IR-3 (docs/sources/inferred-rules.md). This year has more "
    "weeks between the Transfiguration and the Fast of the Assumption than the "
    "Tōnats'oyts First Volume prints, and its rubric (p.519) fills them from the pattern "
    "printed after the Theophany octave (pp.459-460, 1-2 Timothy with John). The reading "
    "the rubric names for this day was already read in January this year, so the next "
    "unread reading of the pattern is given instead. The Tōnats'oyts does not state "
    "this; it follows the published calendars in every year checked. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_JOHN_FORERUNNER = (
    "Nativity of John the Forerunner (nominal Jan 14) transferred to this "
    "saint-weekday because the Fast of Catechumens (Easter-70) reaches Jan 14 in this "
    "extreme-early-Easter year; readings are the cross-year-validated PnJohn proper "
    "(Tonats'oyts p. 464).")

_NOTE_NATIVITY_OCTAVE = (
    "Readings by inferred rule IR-4 (docs/sources/inferred-rules.md). In this "
    "extreme-early-Easter year the octave day of the Nativity (Jan 13) falls on the "
    "Barekendan Sunday of the Fast of the Catechumens (Easter-70). The Tōnats'oyts names "
    "both on the day and gives no order of readings; both sets are read whole, the "
    "octave day's first and then the Barekendan's. Not cross-year validated. Filter on "
    "Source/Confidence if you need only validated readings.")

# The joined days of _serve_joined_days, a post-pass after the ladder, not a tier.
_NOTE_SIXTH_DAY_ON_BAREKENDAN = (
    "Readings by inferred rule IR-4 (docs/sources/inferred-rules.md). In this "
    "extreme-early-Easter year the sixth day of the Nativity octave (Jan 11) falls on the "
    "Barekendan Sunday of the Fast of the Catechumens (Easter-70). The Tōnats'oyts names "
    "both on the day and gives no order of readings; both sets are read whole, the "
    "octave day's first and then the Barekendan's. Not cross-year validated. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_SEVENTH_DAY_ON_BAREKENDAN = (
    "Readings by inferred rule IR-4 (docs/sources/inferred-rules.md). In this "
    "extreme-early-Easter year the seventh day of the Nativity octave (Jan 12) falls on the "
    "Barekendan Sunday of the Fast of the Catechumens (Easter-70). The Tōnats'oyts names "
    "both on the day and gives no order of readings; both sets are read whole, the "
    "octave day's first and then the Barekendan's. Not cross-year validated. Filter on "
    "Source/Confidence if you need only validated readings.")

_NOTE_FIRST_SUNDAY_ON_BAREKENDAN = (
    "Readings by inferred rule IR-23 (docs/sources/inferred-rules.md). The First Sunday "
    "after the octave of the Nativity falls on the Barekendan Sunday of the Fast of the "
    "Catechumens. The Tōnats'oyts prints both propers and does not say which Midday is "
    "read; both are read whole, the First Sunday's (with its morning Gospel) first and "
    "then the Barekendan's. Not cross-year validated. Filter on Source/Confidence if you "
    "need only validated readings.")

_NOTE_GORDIUS = (
    "Readings by inferred rule IR-24 (docs/sources/inferred-rules.md). Sts. Gordius, "
    "Polyeuctus and Grigoris are always kept with a canon named before them, and the "
    "Tōnats'oyts does not say whose readings such a day takes; both sets are read whole "
    "at Midday, the first-named canon's first and then theirs (First Volume "
    "p461.084-093). Not cross-year validated. Filter on Source/Confidence if you need "
    "only validated readings.")

# In order; the first that applies serves the day (no day in 1924-2532 meets two).
_JOINED_DAY_RULES = (
    (_sixth_day_on_barekendan, _NOTE_SIXTH_DAY_ON_BAREKENDAN),
    (_seventh_day_on_barekendan, _NOTE_SEVENTH_DAY_ON_BAREKENDAN),
    (_first_sunday_on_barekendan, _NOTE_FIRST_SUNDAY_ON_BAREKENDAN),
    (_gordius_after_the_first_canon, _NOTE_GORDIUS),
)

_NOTE_FALLBACK = (
    "This day falls in the winter ferial zone whose ordered saint/fast tracks are not "
    "yet modeled; readings unavailable.")


def _tier_presentation_with_day(d):
    # The Presentation of the Lord (Feb 14) on a Barekendan Sunday: the feast's readings,
    # then the Sunday's three Midday readings. Inferred rule IR-7; the print names both
    # and is silent on the Sunday's Midday. Above the validated table because the table's
    # entry for Feb 14 is the feast alone, the same in every year.
    # On another Sunday with readings of its own (inferred rule IR-10): the feast's
    # readings, then the Sunday's Midday (see _presentation_with_day).
    pb = _presentation_on_barekendan(d)
    note = _NOTE_PRESENTATION_ON_BAREKENDAN
    if pb is None:
        pb = _presentation_with_day(d)
        note = _NOTE_PRESENTATION_WITH_DAY
    if pb is None:
        return None
    label, refs = pb
    return _TierResult(
        label=label, season=season_for("C", "02-14"), readings=refs,
        source="generative-composite", confidence="inferred-rule", note=note)


def _below_second_volume_row(d):
    """What the ladder below _tier_second_volume_row serves on ``d``."""
    return next(r for r in (tier(d) for tier in _TIERS[_TIERS.index(
        _tier_second_volume_row) + 1:]) if r is not None)


def _borrowed_weekday(d):
    """Inferred rule IR-34 on a winter Wednesday or Friday of a week the year type's
    section borrows from after Vardavar, in a year type with no year in the reference
    cache, where the ladder below serves the weekly fast without that week's pair: the
    pair, by the rule. None elsewhere, and wherever the ladder below already reads the
    pair (the day keeps its provenance). Only Easter April 25 in a leap year meets it
    (Easter-81 and -79, first 3784), where the table replays the coordinates it learned
    at Easter-74 and -72."""
    if d.weekday() not in _WEEKLY_FAST_IDS or _year_type(d.year) in _REFERENCE_CACHE_YEAR_TYPES:
        return None
    refs = _first_volume_continua(d)
    if refs is None:
        return None
    below = _below_second_volume_row(d)
    if (_observance_ids(below.label) != [_WEEKLY_FAST_IDS[d.weekday()]]
            or set(refs) <= set(below.readings)):
        return None
    return _TierResult(
        label=below.label, season=below.season, readings=refs,
        source="first-volume-continua", confidence="inferred-rule",
        note=_NOTE_BORROWED_WEEKDAY)


def _tier_second_volume_row(d):
    # The Second Volume's own row for the date, in a year type (Easter month-day and leap
    # parity) with no year in the reference cache -- where the validated table below can
    # only replay a coordinate it was never compared on. First on the ladder for that
    # reason, and above the pre-Lent cohort because the rows that join or move a cohort
    # feast are the Second Volume's too. See _second_volume_row. On a winter Wednesday or
    # Friday its section has no laydown row for, in the weeks it borrows from after
    # Vardavar, the borrowed week's pair by inferred rule IR-34 (_borrowed_weekday).
    row = _second_volume_row(d)
    if row is None:
        return _borrowed_weekday(d)
    label, refs, season, rule = row
    below = _below_second_volume_row(d)
    if rule is not None:
        # A row the print does not have: never passed off as the table's or the print's.
        return _TierResult(
            label=label, season=season or below.season, readings=refs,
            source="second-volume-cycle", confidence="inferred-rule",
            note=_NOTE_SECOND_VOLUME_INFERRED_RULES[rule])
    if (below.label == label and below.readings == refs
            and below.confidence != "best-guess"):
        # The ladder below already serves the printed row, name and readings: the day
        # keeps the provenance it has (two witnesses agree; nothing is being corrected).
        return None
    return _TierResult(
        label=label, season=season or below.season, readings=refs,
        source="second-volume-cycle", confidence="source-derived",
        note=_NOTE_SECOND_VOLUME_ROW)
def _tier_prelent_cohort(d):
    # Pre-Lent martyr cohort (Sargis/Atom/Sukias/Voskian/Ghevond): readings taken
    # directly from the Tōnats'oyts First Volume pp.464-465 (source-derived, verse ranges
    # per the source), placed by the fixed-Easter-offset laydown with rank-based
    # displacement. Checked first so the source proper is served consistently -- including
    # forward years with no cache -- rather than the cache-built table entry.
    pc = _prelent_cohort(d)
    if pc is None:
        return None
    _sid, label, refs = pc
    return _TierResult(
        label=label, season="Pre-Lent", readings=refs,
        source="first-volume-cohort", confidence=_prelent_cohort_confidence(d),
        note=_NOTE_PRELENT_COHORT)


def _tier_validated_table(d):
    ks, key, entry = _lookup(d)
    if entry is None:
        return None
    refs = entry["readings"]
    label = entry["feast"] or "(commemoration)"
    season = season_for(ks, key)
    if not refs:
        # A validated *aliturgical* day: the ground truth appoints no scripture
        # readings (the ferial Mon-Thu of the Fast of the Catechumens -- kept as a
        # penitential fast without a Divine Liturgy). The empty reading set is a
        # validated fact, not an unresolved gap, so flag it explicitly: consumers
        # must not read the emptiness as missing/not-yet-modeled data.
        return _TierResult(
            label=label, season=season, readings=refs, source="validated-table",
            confidence="validated", note=_NOTE_ALITURGICAL)
    # A packed saint-day carries the companions this year's Second Volume row names.
    label = _named_by_second_volume_row(label, d, refs)
    return _TierResult(label=label, season=season, readings=refs,
                       source="validated-table")


def _tier_embedded_composite(d):
    # Embedded fixed-feast composite (proper readings combined with the movable
    # slot the feast lands on). Deterministic and validated; ships as a feast.
    if (d.month, d.day) not in EMBEDDED_PROPER:
        return None
    refs = _embedded_composite(d, _TABLES)
    if refs is None:
        return None
    entry = _EMBEDDED_FEAST.get((d.month, d.day))
    feast = _catalog_text(*entry) if entry else "Feast"
    return _TierResult(label=feast, season="Feast", readings=refs,
                       source="validated-composite")


def _tier_cycle_saint(d):
    # Second-Volume cycle tier: for a floating saint-weekday, read the authoritative
    # saint from the Tonatsoyts Second Volume calendar of this year's year-type
    # (selected by Gregorian Easter date) and ship that identity's readings. Directory-
    # derived and deterministic; it sits ABOVE the generative laydown because it is
    # correct where the laydown is systematically wrong (see docs/sources/
    # second_volume_index.md). Distinct Source so a consumer can still gate on it.
    cy = _cycle_saint(d)
    if cy is None:
        return None
    zone, sid, label, refs = cy
    return _TierResult(
        label=label or "(commemoration)", season=season_for(zone + "Saint", sid),
        readings=refs, source="second-volume-cycle", confidence="source-derived",
        note=_NOTE_CYCLE_SAINT)


def _tier_generative_saint(d):
    # Generative best-guess tier (labeled, NEVER validated): a saint-weekday the
    # strict table can't cover (single-sample extreme-Easter year / floating
    # summer saint). The full laydown places the canonical saint and we ship its
    # intrinsic readings. Deterministic and offline, but unvalidated cross-year,
    # so it is tagged distinctly and a consumer can filter it out.
    gs = _generative_saint(d)
    if gs is None:
        return None
    zone, sid, label, refs = gs
    return _TierResult(
        label=label or "(commemoration)", season=season_for(zone + "Saint", sid),
        readings=refs, source="generative-saint", confidence="best-guess",
        note=_NOTE_GENERATIVE_SAINT)


def _tier_annunciation(d):
    # Annunciation (Apr 7) collision composite: the validated AnnE keyspace had no
    # entry for this year's Easter offset (a single-sample or unseen collision). The
    # Canon of the Annunciation (First Volume p486.055-p487.041) prescribes the readings
    # by combining the fixed proper with the movable day it lands on; we ship that as
    # source-derived, except at the two offsets the canon does not settle by itself: the
    # Sixth Sunday of Lent follows inferred rule IR-5, Lazarus Saturday IR-11, and the
    # Saturday of St. Gregory's Descent stays best-guess. See
    # _annunciation_composite.
    ac = _annunciation_composite(d)
    if ac is None:
        return None
    # Name the day the way the source does: the movable Lent/Holy-Week/Eastertide day
    # it collides with, plus the Annunciation. In Lent/Holy Week the movable day
    # outranks and leads; in Eastertide the Annunciation leads.
    _annun = _catalog_text("annunciation_to_the_virgin",
                           "Feast of the Annunciation to the Holy Mother of God")
    _base = _collision_base_observance(d) or ""
    _e_off = (d - calculate_gregorian_easter(d.year)).days
    if not _base:
        _name = _annun
    elif _e_off >= 1:
        # Eastertide: the Annunciation leads the commemorations, but the calendar
        # day-count stays at the front -- position, then Annunciation, then any saint.
        _name = ObservanceName.parse(_base).insert_after_head(
            _annun, lambda _: True).render()
    else:                                         # Lent/Holy Week: the movable day leads
        _name = ObservanceName.parse(_base).with_tail(_annun).render()
    if _annunciation_is_canon_settled(d):
        return _TierResult(
            label=_name, season="Annunciation", readings=ac,
            source="first-volume-canon", confidence="source-derived",
            note=_NOTE_ANNUNCIATION_CANON)
    if _e_off in _ANN_INFERRED_RULE:
        return _TierResult(
            label=_name, season="Annunciation", readings=ac,
            source="generative-composite", confidence="inferred-rule",
            note=_NOTE_ANNUNCIATION_SIXTH_SUNDAY)
    if _e_off in _ANN_DAY_MIDDAY_AFTER_PROPER:
        return _TierResult(
            label=_name, season="Annunciation", readings=ac,
            source="generative-composite", confidence="inferred-rule",
            note=_NOTE_ANNUNCIATION_DAY_MIDDAY)
    return _TierResult(
        label=_name, season="Annunciation", readings=ac,
        source="generative-composite", confidence="best-guess",
        note=_NOTE_ANNUNCIATION)


def _tier_presentation_eve(d):
    # Eve of the Presentation of the Lord (Feb 13) at an Easter offset the validated PrLE
    # keyspace has no entry for: the day's own readings, then the six eve readings, as
    # the canon lays the day out (Tonats'oyts First Volume p462.056-p463.009). The rule
    # is the book's, so the day is source-derived rather than a guess. See
    # _presentation_eve_composite.
    if (d.month, d.day) != (2, 13):
        return None
    base = _presentation_eve_base(d)
    if base is None:
        return None
    # Name the day by its own observance (the pre-Lent cohort martyr, the saint the
    # Second Volume sets on it, or the Lenten day it falls on) the way the source does --
    # the eve of the Presentation is an evening office, not the day's headline. When the
    # day has no commemoration of its own (an extreme-Easter ferial) it is left to its
    # regenerated position label alone: the source names 2011-02-13 "Fifth Sunday after
    # Nativity — Eve of Fast of Catechumens" and never "Eve of the Presentation of the
    # Lord", so inventing that eve here shipped a name the source contradicts.
    return _TierResult(
        label=base[0] or "", season="Presentation",
        readings=_presentation_eve_composite(d),
        source="first-volume-composite", confidence="source-derived",
        note=_NOTE_PRESENTATION_EVE)


def _tier_first_volume_winter_continua(d):
    # First-Volume movable ordinary-time continua (winter arc): a single-sample
    # after-Theophany day (latest-Easter winters 2011/2022) the strict table can't cover.
    # Source-derived from the First Volume (p460.052-054 with pp.517-519, and p462.038-049)
    # at the position the Second Volume's calendar for the year type gives it; never
    # cache-validated. See _first_volume_continua.
    fv = _first_volume_continua(d)
    if fv is None:
        return None
    return _TierResult(
        label="(movable ordinary-time reading)", season="After Theophany",
        readings=fv, source="first-volume-continua", confidence="source-derived",
        note=_NOTE_FIRST_VOLUME_WINTER_CONTINUA)


def _tier_first_volume_summer_continua(d):
    # The after-Vardavar weeks the First Volume reads from the after-octave pattern
    # (p519.041-049): the Fourth to Sixth Sundays and their Wednesdays and Fridays in the
    # year-types the validated table does not hold. Source-derived where the day is read
    # as the rubric names it; by inferred rule IR-3 where it takes the next reading of the
    # pattern because January read that one. See _first_volume_summer_continua.
    sv = _first_volume_summer_continua(d)
    if sv is None:
        return None
    label, refs, as_printed = sv
    return _TierResult(
        label=label, season="After Transfiguration", readings=refs,
        source="first-volume-continua",
        confidence="source-derived" if as_printed else "inferred-rule",
        note=(_NOTE_FIRST_VOLUME_SUMMER_CONTINUA if as_printed
              else _NOTE_FIRST_VOLUME_SUMMER_CONTINUA_NEXT_UNREAD))


def _tier_john_forerunner(d):
    # John the Forerunner (Jan 14) transferred into an extreme-early-Easter January by
    # the Fast of Catechumens encroachment: the winter grid's post-Nativity window is
    # empty that year, so its PnJohn slot never fires. Ship the same validated PnJohn
    # proper on the transferred date -- byte-exact, calendar-derived. See p. 464.
    jf = _john_forerunner_composite(d)
    if jf is None:
        return None
    return _TierResult(
        label=_catalog_text("feast_of_the_birth_of_st_john_the_forerunner",
                            "Feast of the Birth of St. John the Forerunner (Baptist)"),
        season="Nativity Octave", readings=jf, source="validated-composite",
        note=_NOTE_JOHN_FORERUNNER)


def _tier_nativity_octave(d):
    # Nativity octave day (Jan 13) on the Barekendan Sunday of the Fast of Catechumens
    # in an extreme-early-Easter year (Easter-70 falls on Jan 13). Inferred rule IR-4:
    # both sets whole, the octave day's first. Never validated.
    no = _nativity_octave_composite(d)
    if no is None:
        return None
    return _TierResult(
        label=_catalog_text("feast_of_naming_of_our_lord",
                            "Feast of the Naming of Our Lord Jesus Christ"),
        season="Nativity Octave", readings=no, source="generative-composite",
        confidence="inferred-rule", note=_NOTE_NATIVITY_OCTAVE)


def _tier_fallback(d):
    # Fallback: no validated entry (chiefly the winter hinge). Name the season
    # algorithmically and flag the readings as not-yet-modeled. Unconditional --
    # never returns None -- so it must stay last in _TIERS.
    cs = coords_for(d)
    # Pick an in-window keyspace for a season label. Winter grid slots come first
    # (they carry the right Advent / after-Nativity label even when their
    # readings are withheld), then the Easter core, then the season counts.
    season = "Ordinary Time"
    for kspace in (["CF"] + WINTER_KS + HINGE_KS
                   + ["E", "AS", "EX", "TH", "HE", "HEp", "THp"]):
        if kspace not in cs:
            continue
        win = WINDOWS[kspace]
        if win is None or win[0] <= cs[kspace] <= win[1]:
            season = season_for(kspace, cs[kspace])
            break
    return _TierResult(
        label=f"{season} (day not yet in validated table)", season=season,
        readings=[], source="algorithmic-estimate", note=_NOTE_FALLBACK)


_TIERS = (
    _tier_presentation_with_day,
    _tier_second_volume_row,
    _tier_prelent_cohort, _tier_validated_table, _tier_embedded_composite,
    _tier_cycle_saint, _tier_generative_saint,
    _tier_annunciation, _tier_presentation_eve,
    _tier_first_volume_winter_continua, _tier_first_volume_summer_continua,
    _tier_john_forerunner, _tier_nativity_octave, _tier_fallback,
)


def _compute_lectionary(target_date: datetime.date) -> dict:
    """Resolve the liturgical day and readings for ``target_date`` (pre-overlay)."""
    for tier in _TIERS:
        result = tier(target_date)
        if result is not None:
            break
    else:
        # Unreachable while _tier_fallback is last and unconditional, which
        # tests/test_tier_ladder.py asserts. Stated anyway so that reordering the
        # ladder wrong fails HERE, naming the date and the ladder, rather than as an
        # AttributeError on None three lines down.
        last = _TIERS[-1].__name__ if _TIERS else "(the ladder is empty)"
        raise RuntimeError(
            f"no tier resolved {target_date.isoformat()}; the last entry in _TIERS "
            f"must be an unconditional fallback, and is {last}")
    out = {
        "Date": target_date.isoformat(),
        "Liturgical Day": result.label,
        "Season": result.season,
        "ReadingsList": result.readings,
        "Source": result.source,
    }
    if result.confidence is not None:
        out["Confidence"] = result.confidence
    if result.note is not None:
        out["Note"] = result.note
    return out


if __name__ == "__main__":
    from .cli import main
    main()
