"""Reviewed source-vs-cache reading corrections.

The governing principle is that a reading must be derivable from the Tōnats'oyts
canonical rubric, and the sacredtradition.am scrape (dev/reference_data/*.json) is a
TEST ORACLE only. Where the digitized Tōnats'oyts and the cache disagree and the source
is confidently correct (reviewed by the maintainer), the engine serves the SOURCE value
and these registries record the discrepancy so the residue tooling scores the source-
faithful output as correct rather than as a "miss" against a cache typo.

## Pre-Lent cohort (Sargis / Atom / Sukias / Voskian / Ghevond), First Vol pp.464-465

Every discrepancy here is a systematic ±1 verse-boundary / versification convention
difference (the pericope is the same); see docs/sources/tonatsooyts-prelent-cohort.md
for the grabar transcription and provenance. The cache uses a slightly different
Wisdom-of-Solomon numbering (source = cache + 1) and inclusive/exclusive endpoint
convention for a couple of Gospels.

IMPORTANT: two of these reading strings ("John 16.1-4", "Luke 12.4-9") ALSO occur on
unrelated feasts (Gayiane, the summer martyrs, All Saints) where the cache is authoritative
and the source itself uses that very range -- so these corrections are applied ONLY on the
days the engine ships from the pre-Lent cohort tier (Source == "first-volume-cohort"),
never globally.
"""

import copy
import datetime
import functools
import json
import os

from armenian_lectionary.engine import (_GORDIUS_CANON, _OBSERVANCE_SEP, _catalog_text,
                                        calculate_gregorian_easter)

# cache reading string -> source (Tōnats'oyts First Vol p.464-465) reading string.
# Applied ONLY on first-volume-cohort days (scoped by the shipping tier, not by text).
COHORT_CORRECTIONS = {
    "Wisdom 6.11-20": "Wisdom 6.12-21",     # Atom OT (Wisdom versification, source = cache+1)
    "John 16.1-4": "John 16.1-5",           # Atom Gospel (endpoint, source = cache+1)
    "Luke 12.4-9": "Luke 12.4-8",           # Sukias Gospel (endpoint, source = cache-1)
    "Wisdom 5.15-22": "Wisdom 5.16-23",     # Ghevond OT (Wisdom versification, source = cache+1)
}


def apply_cohort_corrections(readings):
    """Map a list of cache readings to their source-faithful form for a cohort day."""
    return [COHORT_CORRECTIONS.get(r, r) for r in readings]


# --------------------------------------------------------------------------- #
# Reading-ORDER normalization
#
# sacredtradition.am re-ordered a single Easter Sunday's readings (2011-04-24) at some
# point after the corpus was first cached: the SAME 14 readings, but with the Resurrection
# Gospel (John 20.1-18) demoted from first to eleventh. Every OTHER year's Easter keeps the
# Resurrection Gospel leading, and the engine serves ONE modal entry for the Easter-offset-0
# coordinate, so this lone outlier order splits that entry's cross-year support and drops
# Easter-Sunday coverage (its "RESURRECTION..." name and readings fall through to the
# estimate tier). Restore the consensus order so a freshly re-fetched cache rebuilds the
# shipped artifacts identically. Applied by dev/analyze.load_all on the SAME reading set only.
#
# The Annunciation on Great Monday, Tuesday or Wednesday (2004, 2009, 2020) is listed in
# the order of the offices, as the Canon of the Annunciation lays the day out (First
# Volume p487.017-028): the day's morning Gospel, then the feast's seven, then the day's
# evening Books and Gospel (printed under "But in the evening", p474.004-073). The source
# lists all of the day's readings first. Same set, reordered; the Etchmiadzin Օրացոյց for
# 2020-04-07 lays the day out the same way. docs/sources/verification-verify-decisions.md
# Q4c; docs/sources/inferred-rules.md ("Reading order").
#
# November 25 when Gregory the Wonderworker and Nicholas are joined (2006, 2017, 2023):
# the source lists Gregory's canon as Wisdom, John, Malachi, 1 Peter. The canon prints the
# Gospel last (First Volume p544.006-013), and the source itself lists the same four in
# that order on Gregory's other Saturdays.
# --------------------------------------------------------------------------- #
_ANNUNCIATION_PROPER_READINGS = [
    "Song of Solomon 1.2-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
    "Zechariah 2.10-13", "Malachi 3.1-2",
    "St. Paul's Second Epistle to the Corinthians 6.16-7.1", "Luke 1.26-38",
]
_GREAT_TUESDAY_ANNUNCIATION = (
    ["Mark 12.13-44"] + _ANNUNCIATION_PROPER_READINGS
    + ["Genesis 6.9-9.17", "Proverbs 9.1-10.6", "Isaiah 40.9-17", "Matthew 24.1-26.2"])
_GREGORY_THE_WONDERWORKER_CANON = [
    "Wisdom 10.9-12", "Malachi 2.5-7", "St. Peter's First Epistle General 5.1-7",
    "John 10.11-16"]
READING_ORDER_FIXES = {
    "2004-04-07": (["Mark 14.1-11"] + _ANNUNCIATION_PROPER_READINGS
                   + ["Genesis 18.1-19.30", "Proverbs 1.10-19", "Zechariah 11.11-14",
                      "Matthew 26.3-16"]),
    "2009-04-07": _GREAT_TUESDAY_ANNUNCIATION,
    "2020-04-07": _GREAT_TUESDAY_ANNUNCIATION,
    "2006-11-25": _GREGORY_THE_WONDERWORKER_CANON,
    "2017-11-25": _GREGORY_THE_WONDERWORKER_CANON,
    "2023-11-25": _GREGORY_THE_WONDERWORKER_CANON,
    "2011-04-24": [
        "John 20.1-18", "Acts of the Apostles 1.1-8", "Mark 16.2-8", "John 19.38-42",
        "Luke 23.50-56", "Mark 15.42-16.1", "Matthew 27.57-66", "John 19.16-22",
        "John 11.1-46", "Acts of the Apostles 1.15-26", "Luke 24.13-35", "John 5.24-30",
        "John 19.31-37", "John 20.19-25",
    ],
}


def apply_reading_order(date_iso, readings):
    """Return ``readings`` in the consensus order for ``date_iso`` when a fix is registered
    and it is the SAME set (a pure reorder); otherwise return ``readings`` unchanged."""
    fixed = READING_ORDER_FIXES.get(date_iso)
    if fixed is not None and sorted(fixed) == sorted(readings):
        return list(fixed)
    return readings


# --------------------------------------------------------------------------- #
# Easter Monday to Thursday, in the order of the offices
#
# Each of the four days opens with a morning Gospel, «Առաւօտու» (on the Wednesday the
# morning items, IR-13), and reads it again at Midday after the day's Acts (and, from the
# Wednesday, James), then reads the evening Gospel (First Volume p484.083-p485.084):
#
#   Easter+1  Luke 24.1-12    (p484.089-092)     Easter+3  Luke 24.36-40   (p485.042-044)
#   Easter+2  Luke 24.13-35   (p485.020-023)     Easter+4  Matthew 5.1-12  (p485.064-067)
#
# sacredtradition.am lists the Midday's Acts first and the Gospel after them, on every
# cached year. The engine lists a day's readings in the order of the offices (inferred-
# rules.md, "Reading order"), so the morning Gospel is moved to just before the day's first
# Acts reading: to the head of the day's list, or after the Annunciation's seven when the
# feast falls on one of these days (the canon's Fifty Days clause, "read the day's Gospel
# after the Annunciation's Book and Gospel", p487.028-041). The same set, reordered; applied
# on read, so the table is built in this order and the oracle tests compare against it.
# --------------------------------------------------------------------------- #
EASTER_WEEK_MORNING_GOSPELS = {
    1: "Luke 24.1-12", 2: "Luke 24.13-35", 3: "Luke 24.36-40", 4: "Matthew 5.1-12",
}
_ACTS_HEAD = "Acts of the Apostles "


def apply_easter_week_order(date_iso, readings):
    """``readings`` with Easter Monday to Thursday's morning Gospel moved to just before
    the day's first Acts reading (the morning office before the Midday's). Returns
    ``readings`` unchanged on any other day, or where the Gospel already comes first."""
    if not date_iso:
        return readings
    d = datetime.date.fromisoformat(date_iso)
    gospel = EASTER_WEEK_MORNING_GOSPELS.get((d - calculate_gregorian_easter(d.year)).days)
    if gospel is None or gospel not in readings:
        return readings
    acts = next((i for i, r in enumerate(readings) if r.startswith(_ACTS_HEAD)), None)
    if acts is None or readings.index(gospel) < acts:
        return readings
    rest = [r for r in readings if r != gospel]
    return rest[:acts] + [gospel] + rest[acts:]


# --------------------------------------------------------------------------- #
# The eve of the Presentation, cut short on the Ghevondians' day
#
# On Feb 13 sacredtradition.am appends the six readings of the eve of the Presentation
# (Leviticus 12.6-8, Proverbs 8.22-34, Ezekiel 44.1-2, Malachi 3.1-4, Galatians 3.24-29,
# Luke 2.22-40) to the day's own readings: on 23 of the 26 cached years all six. On the
# three years the day's own observance is the Ghevondian priests (2007, Easter-54; 2012 and
# 2023, Easter-55) it prints the first of the six and stops -- one record, cut short, reused.
#
# The Tōnats'oyts leaves no room for a one-reading eve. The canon of the Presentation
# (First Volume p462.056-082) sets the eve office on "the 13th day of February, in the
# evening" with all six readings, for a feast "always kept on February 14"; its only
# provision for the day it meets is that in a fast the day's Books move to the Midday hour
# (p463.001-009). The Second Volume names the Ghevondians on Feb 13 in year type Ճ
# (p597.049) and changes nothing else. A lone Leviticus 12.6-8 -- no Gospel -- is not an
# office the book describes. So the source's record is completed, on read, to the canon's
# eve. Applied only where the readings END with the block's first reading and carry none of
# the other five, so a corrected upstream record passes through untouched.
# --------------------------------------------------------------------------- #
PRESENTATION_EVE_BLOCK = (
    "Leviticus 12.6-8", "Proverbs 8.22-34", "Ezekiel 44.1-2", "Malachi 3.1-4",
    "St. Paul's Epistle to the Galatians 3.24-29", "Luke 2.22-40",
)
PRESENTATION_EVE_TRUNCATED = {"2007-02-13", "2012-02-13", "2023-02-13"}


def apply_presentation_eve_completion(date_iso, readings):
    """Complete the eve of the Presentation where the source cut it to its first reading.
    Returns ``readings`` unchanged for any other date or shape."""
    if date_iso not in PRESENTATION_EVE_TRUNCATED or not readings:
        return readings
    first, rest = PRESENTATION_EVE_BLOCK[0], PRESENTATION_EVE_BLOCK[1:]
    if readings[-1] != first or any(r in readings for r in rest):
        return readings
    return list(readings) + list(rest)


# --------------------------------------------------------------------------- #
# Great Saturday's pre-feast Gospel
#
# After the Ճրագալոյց Liturgy of Great Saturday (its Epistle 1 Corinthians 15.1-11 and its
# Gospel Matthew 28.1-20, p480.076-081) the print opens the pre-feast office: «Իսկ զկնի
# արձակման պատարագին՝ սկսանիցին նախատօնակ առնել անպատճառ», "after the dismissal of the
# Liturgy let them begin the pre-feast without fail" (First Volume p480.084-086). They go
# to the altar with the cross and the Gospel, and after «Որթիւ» read «Աւետարան Մատթ. ԻԸ.
# 16. Իսկ մետասան աշակերտքն. վ. 20. ՚ի կատարած աշխարհի» (p480.089-094): Matthew
# 28.16-20, the office's only reading. Easter's canon follows (p483.001). The Ճաշոց
# (Jerusalem, 1967) reads the same Gospel in the same office (Ճաշոց PDF p272.062-086).
#
# sacredtradition.am ends the day at the Liturgy's Matthew 28.1-20 on all 26 cached Great
# Saturdays (2001-2026, the Annunciation's two included), so the table never had the
# reading. It is appended on read, after the Liturgy's Gospel, the print's order; the two
# overlapping Gospels are both kept, as printed. Applied only where the readings END with
# the Liturgy's Epistle and Gospel and lack 28.16-20: that is Great Saturday's shape alone
# in the cache, and a corrected upstream record passes through untouched.
# --------------------------------------------------------------------------- #
GREAT_SATURDAY_LITURGY = (
    "St. Paul's First Epistle to the Corinthians 15.1-11", "Matthew 28.1-20",
)
GREAT_SATURDAY_PREFEAST_GOSPEL = "Matthew 28.16-20"


def apply_great_saturday_prefeast(readings):
    """Append Great Saturday's pre-feast Gospel (p480.092-093) where the source ends the
    day at the Ճրագալոյց Liturgy. Returns ``readings`` unchanged for any other shape."""
    if (tuple(readings[-2:]) != GREAT_SATURDAY_LITURGY
            or GREAT_SATURDAY_PREFEAST_GOSPEL in readings):
        return readings
    return list(readings) + [GREAT_SATURDAY_PREFEAST_GOSPEL]


def _easter_offset(date_iso):
    """Days from the (Gregorian) Easter of ``date_iso``'s year, or None without a date."""
    if not date_iso:
        return None
    d = datetime.date.fromisoformat(date_iso)
    return (d - calculate_gregorian_easter(d.year)).days


# --------------------------------------------------------------------------- #
# The Saturday of Easter week: its evening Gospel
#
# The Saturday of Easter week (Easter+6) reads John 21.15-25 at Midday (p486.039-040). Its
# evening then reads two Gospels: after the first psalm, «Աւետարան Յովհ. ԻԱ. 1. Յետ
# այսորիկ. վ. 14. յարուցեալ ՚ի մեռելոց» (First Volume p486.041-046), John 21.1-14; and at
# the dismissal «Արձակման սաղ. Ձ. … Աւետարան Յովհ. ԻԱ. 15. … վ. 25» (p486.050-053), the
# Midday's John 21.15-25 again.
#
# sacredtradition.am ends the day at John 21.15-25 on the 25 plain cached Saturdays
# (2001-2026 but 2018), so the table never had John 21.1-14. It is appended on read, after
# John 21.15-25: the readings are listed in the order of the offices, and the dismissal's
# John 21.15-25 is the Midday's read again, which adds no entry. Applied only at Easter+6
# where the readings END with John 21.15-25 and lack John 21.1-14. The source's one
# Annunciation Saturday (2018-04-07) already has John 21.1-14, so it passes through
# untouched, as would a corrected upstream record.
# --------------------------------------------------------------------------- #
EASTER_SATURDAY_OFFSET = 6
EASTER_SATURDAY_DISMISSAL_GOSPEL = "John 21.15-25"
EASTER_SATURDAY_EVENING_GOSPEL = "John 21.1-14"


def apply_easter_saturday_evening(date_iso, readings):
    """Append the Saturday of Easter week's evening Gospel (p486.044-046) where the source
    ends the day at John 21.15-25. Returns ``readings`` unchanged for any other date or
    shape."""
    if (_easter_offset(date_iso) != EASTER_SATURDAY_OFFSET or not readings
            or readings[-1] != EASTER_SATURDAY_DISMISSAL_GOSPEL
            or EASTER_SATURDAY_EVENING_GOSPEL in readings):
        return readings
    return list(readings) + [EASTER_SATURDAY_EVENING_GOSPEL]


# --------------------------------------------------------------------------- #
# The Bun Barekendan's Myrrhbearers' Gospel
#
# On the Bun Barekendan (Easter-49), after the night office and the Blessing «Ահ. դկ.
# Բանն որ ընդ հօր», the print cites the Myrrhbearers' Gospel: «Իւղաբերից աւետարան Մատթ.
# ԻԷ. 57. Եւ իբրեւ երեկոյ եղեւ. վ. 61. հանդէպ գերեզմանին» (First Volume p466.044-047),
# Matthew 27.57-61. The morning Gospel Matthew 6.22-7.27 follows (p466.054-056), then the
# Midday's three (p466.059-069). It is the only Myrrhbearers' Gospel the print cites
# outside Easter; on the Sundays of Lent it says only "the burial" (p466.047-048), uncited,
# and those are not served (#85). Its service is the morning's, by inferred rule IR-13
# (the readings after the morning office's items, here «ահ.»); docs/sources/
# reading-services.tsv has the row.
#
# sacredtradition.am starts the day at Matthew 6.22-7.27 on all 24 cached Bun Barekendans
# that are not February 14 (2001-2026 but 2010 and 2021, where it serves the Presentation
# alone). The Gospel is put first on read, the print's order. Applied only at Easter-49
# where the readings START with Matthew 6.22-7.27 and lack Matthew 27.57-61.
# --------------------------------------------------------------------------- #
BUN_BAREKENDAN_OFFSET = -49
BUN_BAREKENDAN_MORNING_GOSPEL = "Matthew 6.22-7.27"
BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL = "Matthew 27.57-61"


def apply_bun_barekendan_myrrhbearers(date_iso, readings):
    """Put the Bun Barekendan's Myrrhbearers' Gospel (p466.045-047) first where the source
    starts the day at the morning Gospel. Returns ``readings`` unchanged for any other date
    or shape."""
    if (_easter_offset(date_iso) != BUN_BAREKENDAN_OFFSET or not readings
            or readings[0] != BUN_BAREKENDAN_MORNING_GOSPEL
            or BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL in readings):
        return readings
    return [BUN_BAREKENDAN_MYRRHBEARERS_GOSPEL] + list(readings)


# --------------------------------------------------------------------------- #
# A citation the source prints wrongly, corrected to the print
#
# Each entry is one reading of one canon that sacredtradition.am cites differently from
# the Tōnats'oyts (Jerusalem, 1915), where the difference is in the READING ITSELF (other
# verses), not in the verse numbering. An entry is admitted where an official Օրացոյց
# agrees with the print (decided by the maintainer on 2026-12-09; the calendar entries are
# in church/docs/lectionary-verification/oratsuyts-checks.md and docs/verification/), or
# where the print's own words settle a clear misprint (decided 2026-12-11).
#
# A correction is applied only inside its own canon: the wrong citation must stand beside
# the canon's other readings ("with"), so the same string on another day is untouched.
#
#   * St. Gregory the Theologian. The canon prints «Գործք. Ի. 25. Եւ արդ ահաւասիկ. վ. 32.
#     ընդ սուրբսն ամենայն» (First Volume p462.023-025): chapter Ի is 20, and the incipit and
#     explicit are those of Acts 20.25 and 20.32. The site has chapter 2 on all 18 cached
#     days. The Antelias Օրացոյց (2020, 2021, 2022, 2023, 2025) and the Etchmiadzin
#     Օրացոյց (2020, 2025) list Acts 20.25-32.
#   * The Saturday of Easter week. The Midday reading runs from «Զինչ օգուտ իցէ» to «վ. 26
#     մեռեալ են», "are dead" (First Volume p486.036-037); the site stops at verse 20 on all 25
#     cached days. Both calendars list James 2.14-26 in every year supplied.
#   * Sts. David the Prophet-King and James the Apostle (December, the Saturday before
#     the Nativity fast's last week). The canon prints «Մարգարէ Եզեկ. ԼԳ. 23. Այսպէս ասէ
#     տէր. վ. 27. ՚ի ծառայեցուցչաց իւրեանց» (First Volume p548.040-042, read on the line
#     image). The chapter is misprinted ԼԳ for ԼԴ (34): the explicit is the close of
#     Ezekiel 34.27, and 34.23 is the verse of "my servant David". «Այսպէս ասէ տէր» is the
#     print's opening formula for a prophet, not the words of a verse, so it settles
#     nothing. The site has 34.20 on all 26 cached days; the Antelias Օրացոյց (2020-2023
#     and 2025) and the Etchmiadzin Օրացոյց (2025) list Ezekiel 34.23-27 (Etchmiadzin 2020
#     prints no readings for the day). Decided by the
#     maintainer, 2026-12-10 (docs/verification/oratsoyts.md, decision 1).
#
# Two more, decided by the maintainer on 2026-12-11, rest on the print's own words: the
# chapter numeral is misprinted Գ (3) for Դ (4), and the site copies it. Both are
# morning-office readings, which no Օրացոյց prints, and the ACHRCT Companion lists the
# numeral too. The glyph was read on the line image (closed loop, so Գ), and the words
# place the reading in chapter 4; the content fits Pentecost week where chapter 3 does not.
# The Ճաշոց (Jerusalem, 1967) prints both as chapter 4: Galatians «Գլ. Դ. 1» (PDF p.501,
# printed 75) and Luke «Գլ. Դ. 14» (PDF pp.508-509, printed 82-83), read 2026-12-18
# (docs/verification/chashots.md).
#
#   * Wednesday of Pentecost week. «Գաղ. Գ. 1. Զայս ասեմ. վ. 7. ժառանգ աստուծոյ» (First
#     Volume p505.022-024): "Now I say" opens Galatians 4.1 and "heir of God" closes 4.7,
#     which reads "God hath sent forth the Spirit of his Son into your hearts" (4.6).
#     Galatians 3.1 opens "O foolish Galatians" and 3.7 closes "children of Abraham".
#     Galatians 3.17 also opens «Բայց զայս ասեմ», but no verse of chapter 3 closes
#     «ժառանգ աստուծոյ» (3.29 closes «ըստ աւետեացն ժառանգք»), so it is the explicit with
#     «վ. 7» that rules chapter 3 out.
#   * Saturday of Pentecost week. «Ղուկ. Գ. 14. Եւ դարձաւ յիսուս. վ. 22. ՚ի բերանոյ նորա»
#     (p506.023-025): "And Jesus returned in the power of the Spirit" opens Luke 4.14, and
#     the reading ends at "out of his mouth" in 4.22. Luke 3.14 opens with the soldiers'
#     question to John the Baptist.
#
# One more, decided by the maintainer on 2026-12-22, where the print and the Ճաշոց agree
# and the source reads neither:
#
#   * The feast of Holy Etchmiadzin (the Second Sunday after Pentecost). The evening
#     office, at the tenth hour, reads the morning's Book again and then «Աւետարան Մատթ.
#     ԻԴ. 27. Զի որպէս փայլակն. վ. 36. բանք իմ մի անցցեն» (First Volume p508.073-081):
#     "For as the lightning" opens Matthew 24.27 and "my words shall not pass away" closes
#     24.35 («36» is a misprint, docs/verification/tonatsooyts-errata.md §1). The Ճաշոց
#     (Jerusalem, 1967) reads the same Gospel at the same office, Matthew 24:27-35 (Ճաշոց
#     PDF p522.077-p523.025). The site has Matthew 14.27-36 on all 26 cached days, which
#     neither book reads on the feast: probably the print's «ԻԴ» (24) read as «ԺԴ» (14).
#     That is an inference; the site's own record was not checked.
# --------------------------------------------------------------------------- #
CITATION_CORRECTIONS = (
    # (the source's citation, the corrected citation, readings that mark the canon)
    ("Acts of the Apostles 2.25-32", "Acts of the Apostles 20.25-32",
     ("Proverbs 8.33-36", "Hosea 10.12", "Amos 5.10-14", "John 10.11-16")),
    ("St. James General Epistle 2.14-20", "St. James General Epistle 2.14-26",
     ("Acts of the Apostles 5.12-33", "John 21.15-25")),
    ("Ezekiel 34.20-27", "Ezekiel 34.23-27",
     ("2 Samuel 5.1-10", "1 Kings 2.1-11", "Matthew 22.41-46")),
    ("St. Paul's Epistle to the Galatians 3.1-7", "St. Paul's Epistle to the Galatians 4.1-7",
     ("1 Samuel 16.12-14", "Zechariah 12.8-10", "Matthew 1.18-21")),
    ("Luke 3.14-22", "Luke 4.14-22",
     ("Wisdom 7.21-24", "Isaiah 11.1-4", "St. John's First Epistle General 4.1-6")),
    ("Matthew 14.27-36", "Matthew 24.27-35",
     ("Proverbs 9.1-6", "Zechariah 3.7-4.9", "St. Paul's Epistle to the Hebrews 9.1-10",
      "John 10.22-30", "Matthew 13.31-35")),
)


def apply_citation_corrections(readings):
    """Replace a citation the source prints wrongly (CITATION_CORRECTIONS) with the
    print's, where it stands in its own canon. Idempotent; any other list is returned
    unchanged."""
    out = list(readings)
    for wrong, right, canon in CITATION_CORRECTIONS:
        if wrong in out and all(r in out for r in canon):
            out = [right if r == wrong else r for r in out]
    return out


# --------------------------------------------------------------------------- #
# December 5: St. Nicholas joined with Gregory the Wonderworker
#
# The First Volume has two canons in Advent: Sts. Gregory the Wonderworker, Nicholas the
# Patriarch and Myron the Bishop on the Saturday before the First Sunday (p544.001-013:
# Wisdom 10.9-12, Malachi 2.5-7, 1 Peter 5.1-7, John 10.11-16), and St. Nicholas of Myra on
# the Saturday before the Third Sunday (p545.060-071: Ezekiel 3.16-19, 2 Timothy 3.10-15,
# John 10.11-16). The Second Volume joins them twice:
#
#   * when Advent begins on November 19, Nicholas's Saturday is December 9, the Conception
#     of the Virgin, and he is joined to Gregory's Saturday, November 25: "Gregory and
#     Nicholas the wonderworker patriarchs, and the other Nicholas the patriarch and Myron
#     the bishop" (p568.018, p583.058, p598.065, p613.084, p631.085). Gregory is named
#     first and the source gives his readings. Nothing is changed there.
#   * when Advent begins on November 15, Gregory's Saturday is November 21, the
#     Presentation of the Mother of God, and he is joined to Nicholas's Saturday,
#     December 5: "Nicholas, - and Gregory the wonderworker patriarchs, and the other
#     Nicholas ..." (p559.070, p575.024, p590.016, p605.021). Nicholas is named first.
#
# sacredtradition.am gives December 5 the same English name and the same readings as
# November 25 (2009, 2015, 2020, 2026). By inferred rule IR-2 the first-named canon's
# readings are read, and the Etchmiadzin Օրացոյց for 2026-12-05 names Nicholas first and
# lists Ezekiel 3.16-19, 2 Timothy 3.10-15, John 10.11-16. Decided by the maintainer,
# 2026-12-09 (docs/sources/inferred-rules.md, "IR-2 applied to December 5").
#
# So on a December 5 that is a Saturday the source's day is corrected on read: the name
# becomes the two canons in the print's order, each under its own observance id, and the
# readings become Nicholas's.
#
# One printed row disagrees: section Ս (Easter April 19) has "5. Sat. Gregory and
# Nicholas ..." (p621.024, read on the line image), the wording of November 25. The table
# key for this Saturday is shared by every year whose Advent begins on November 15, so the
# table carries the correction; section Ս's row is served as printed by the engine's
# Second Volume row tier (docs/sources/second_volume_laydown.tsv), which outranks the
# table in year types with no year in the reference cache. Decided by the maintainer,
# 2026-12-10: no printing contradicts p621.024. No year of section Ս falls in 2001-2027.
# --------------------------------------------------------------------------- #
_JOINED_WONDERWORKERS = ("gregory_and_nicholas_wonderworkers",
                         "Sts. Gregory and Nicholas the Wonderworkers, and the Other "
                         "Nicholas the Bishop and Myron the Bishop")
_NICHOLAS_OF_MYRA = ("nicholas_wonderworker_the_bishop",
                     "St. Nicholas the Wonderworker, Bishop of Myra")
_GREGORY_THE_WONDERWORKER = ("gregory_the_wonderworker",
                             "Sts. Gregory the Wonderworker, Nicholas the Bishop and "
                             "Myron the Bishop")
GREGORY_THE_WONDERWORKER_READINGS = (
    "Wisdom 10.9-12", "Malachi 2.5-7", "St. Peter's First Epistle General 5.1-7",
    "John 10.11-16")
NICHOLAS_OF_MYRA_READINGS = (
    "Ezekiel 3.16-19", "St. Paul's Second Epistle to Timothy 3.10-15", "John 10.11-16")


def is_nicholas_joined_saturday(date_iso):
    """True on a December 5 that is a Saturday: Nicholas's own Saturday in a year whose
    Advent begins on November 15, when Gregory the Wonderworker is joined to him."""
    try:
        d = datetime.date.fromisoformat(date_iso)
    except ValueError:
        return False
    return (d.month, d.day) == (12, 5) and d.weekday() == 5


def apply_nicholas_joined_saturday(day):
    """Correct the source's December 5 joined day, in place: Nicholas named first and
    his readings. Applied only where the source has the joined name with Gregory's
    readings, so a corrected upstream record passes through untouched. Expects the feast
    text already folded to approved names (``apply_ground_truth``)."""
    if not is_nicholas_joined_saturday(day.get("date", "")):
        return day
    joined = _catalog_text(*_JOINED_WONDERWORKERS)
    parts = (day.get("feast") or "").split(_OBSERVANCE_SEP)
    if joined not in parts:
        return day
    if sorted(day.get("readings", [])) != sorted(GREGORY_THE_WONDERWORKER_READINGS):
        return day
    i = parts.index(joined)
    parts[i:i + 1] = [_catalog_text(*_NICHOLAS_OF_MYRA),
                      _catalog_text(*_GREGORY_THE_WONDERWORKER)]
    day["feast"] = _OBSERVANCE_SEP.join(parts)
    day["readings"] = list(NICHOLAS_OF_MYRA_READINGS)
    return day


# --------------------------------------------------------------------------- #
# September 2: the Apostles James and Simon read the Tuesday of St. James's fast
#
# The First Volume keeps Thomas, James and Simon in one canon (p525.053-065: Wisdom
# 9.13-10.3, Micah 7.18-20, 1 Corinthians 12.28-13.3, John 20.24-31). Where the Second
# Volume keeps James and Simon apart from Thomas, on September 2, it says whose readings
# are read: «Առաքելոցն Յակոբայ եւ Շմաւոնի։ Զգիրք և զաւետարանն սուրբ Յակոբայ պահոց
# երեքշաբաթի աւուրն կարդա», "read the Book and the Gospel of the Tuesday of St. James's
# fast" (p567.068-071; the same at p583.018-021, p598.023-026, p613.042-045,
# p631.043-046). The Tuesday of the Nisibis fast is Sts. Cornelius the Centurion and Simeon
# the Relative of Christ (p546.037), whose readings the engine serves on that Tuesday.
#
# sacredtradition.am gives the two apostles Thomas's canon on all three cached days
# (2006, 2017, 2023). The Antelias Օրացոյց for 2023-09-02 prints the rubric and the
# Tuesday's readings. Decided by the maintainer, 2026-12-10
# (docs/verification/oratsoyts.md, decision 2).
#
# Citations are the engine's own for the Tuesday (Mark 6.6-13; Antelias prints 6.7-13 on
# September 2 and 6.6-13 on the Tuesday). Their numbering is the print pass's to settle.
# --------------------------------------------------------------------------- #
_APOSTLES_JAMES_AND_SIMON = ("apostles_james_and_simon", "Holy Apostles James and Simon")
THOMAS_JAMES_AND_SIMON_READINGS = (
    "Wisdom 9.13-10.3", "Micah 7.18-20",
    "St. Paul's First Epistle to the Corinthians 12.28-13.3", "John 20.24-31")
NISIBIS_FAST_TUESDAY_READINGS = (
    "Wisdom 1.1-7", "Jeremiah 16.16-21", "Acts of the Apostles 1.12-14", "Mark 6.6-13")


def apply_james_and_simon_readings(day):
    """Correct the source's September 2, in place: the Apostles James and Simon kept
    apart from Thomas read the Tuesday of St. James's fast. Applied only where the source
    has the two apostles' name with Thomas's canon, so a corrected upstream record passes
    through untouched. Expects the feast text already folded to approved names
    (``apply_ground_truth``)."""
    if not day.get("date", "").endswith("-09-02"):
        return day
    parts = (day.get("feast") or "").split(_OBSERVANCE_SEP)
    if _catalog_text(*_APOSTLES_JAMES_AND_SIMON) not in parts:
        return day
    if sorted(day.get("readings", [])) != sorted(THOMAS_JAMES_AND_SIMON_READINGS):
        return day
    day["readings"] = list(NISIBIS_FAST_TUESDAY_READINGS)
    return day


# --------------------------------------------------------------------------- #
# Abgar's moved Tuesday reads Theodosius's Book and Gospel
#
# In 14 of the 20 Second Volume sections that move Abgar from his Saturday (p547.065) to a
# Tuesday, his row adds «Գիրք և աւետարան Թէոդոսինն են», "the Book and Gospel are
# Theodosius's" (p612.009; p583.078, p586.013-014, p588.011, p596.082, p601.009,
# p603.009, p614.018-019, p616.071, p618.081, p629.055, p632.017, p634.083, p637.051).
# Theodosius's canon (p461.017-031) differs from Abgar's (p547.065-078) only in Isaiah 45:
# it ends at v. 2 (p461.026), Abgar's at v. 3 (p547.074). So on those days the engine
# serves Isaiah 45.1-2 (engine._serve_second_volume_reads, from the laydown's `reads`).
# Decided by the maintainer, 2026-12-30: printed, no inferred rule.
#
# sacredtradition.am has Abgar's canon on the 10 cached days. No calendar serves 45.1-2 on
# Abgar's day: Antelias prints «(Գիրք եւ Աւետարան Թէոդոսինն է)» on every Abgar day of
# 2020-2026, his Saturdays included, and cites Isaiah 45.1-3 (2021-12-21, 2022-12-06 are
# rubric days); Constantinople 2021-12-21 cites 45.1-3 with no note; the ACHRCT Companion
# serves 45:1-3 under "St. Abgar" on 2021-12-21. The Ճաշոց (Jerusalem, 1967) ends
# Theodosius's Isaiah at 45:2 (Ճաշոց PDF p48.034), as the print does.
#
# NOT applied on read: the table key of each Tuesday (AdvSatL 46:4:Tue to 49:2:Tue) is
# shared by sections with the rubric and without, so dev/build_table keeps the source's
# list there, and the engine serves the print's per year type. The oracle tests (and
# dev/compare_app) apply it to the source's day first, so the day stays validated-table
# and the difference is stated here. tests/test_print_corrections pins the dates to the
# cached days where engine._proper_ids reads Theodosius's proper.
# --------------------------------------------------------------------------- #
ABGAR_READINGS = ("Wisdom 6.1-9", "Isaiah 45.1-3",
                  "St. Paul's First Epistle to Timothy 2.1-7", "Luke 7.1-10")
THEODOSIUS_READINGS = ("Wisdom 6.1-9", "Isaiah 45.1-2",
                       "St. Paul's First Epistle to Timothy 2.1-7", "Luke 7.1-10")
# The cached days, with the section each year reads.
SECOND_VOLUME_READS_DAYS = {
    "2001-12-04": "Չ", "2004-12-21": "Յ", "2006-12-05": "Պ", "2007-12-04": "Ղ",
    "2010-12-21": "Ծ", "2011-12-06": "Ւ", "2012-12-04": "Ղ", "2017-12-05": "Պ",
    "2021-12-21": "Ծ", "2022-12-06": "Ջ",
}


def apply_second_volume_reads(date_iso, readings):
    """The source's readings for ``date_iso`` as the engine serves them where a Second
    Volume row reads another canon's Book and Gospel (SECOND_VOLUME_READS_DAYS): Abgar's
    list becomes Theodosius's. Any other day or list is returned unchanged (a copy)."""
    if date_iso in SECOND_VOLUME_READS_DAYS and sorted(readings) == sorted(ABGAR_READINGS):
        return list(THEODOSIUS_READINGS)
    return list(readings)


# --------------------------------------------------------------------------- #
# Readings an adopted inferred rule adds to the source's day
#
# Where a feast of the Lord or of the Mother of God meets a day that has readings of its
# own, the print names both and is silent on the day's readings.
# The maintainer adopted two inferred rules for this on 2026-12-09
# (docs/sources/inferred-rules.md), each resting on an official Օրացոյց or on the nearest
# one by analogy. On the cached days they reach, the engine serves the source's list and
# the readings below with it, under Confidence "inferred-rule":
#
#   IR-7  the Presentation (Feb 14) on the Bun Barekendan Sunday: the Sunday's three
#         Midday readings after the feast's. Antelias Օրացոյց 2021-02-14. Its morning
#         Gospel is not read (p463.051-053; maintainer, 2026-12-16). Its Myrrhbearers'
#         Gospel, Matthew 27.57-61, is read after the feast's night Gospels (from 3.0.0):
#         the canon's Sunday clause adds one there (p463.045-047) and the Sunday cites
#         this one (p466.045-047); reading the two rubrics together is ours. It is not
#         part of IR-7, and is listed here because the source has the feast alone on
#         both days.
#   IR-5  the Annunciation (Apr 7) on the Sixth Sunday of Great Lent: the Sunday's three
#         Midday readings after the Annunciation's seven.
#
# Two more on 2026-12-13, under the maintainer's stance that a day's own readings are kept
# where the print does not explicitly drop them:
#
#   IR-10 (provisional) the Presentation on a Sunday after the Nativity or the Second
#         Sunday of Lent: the Sunday's Midday readings after the feast's; its morning
#         Gospel is not read (p463.051-053; maintainer, 2026-12-16).
#   IR-11 (kept by default, 2026-12-22) the Annunciation on Lazarus Saturday: the
#         Saturday's Midday readings after the Annunciation's seven.
#
# These are NOT applied when the cache is read (the table is built from what the source
# has). The oracle tests that compare a non-validated day with the source apply them to
# the source's list first (``apply_inferred_rule_additions``), so the difference is
# stated here and nowhere passes silently.
# --------------------------------------------------------------------------- #
INFERRED_RULE_ADDITIONS = {
    # date: (rule, ((reading, read just before this reading of the source's), ...),
    #        read after the source's list)
    "2019-04-07": ("IR-5",
                   (),
                   ("Isaiah 66.1-24",
                    "St. Paul's Epistle to the Colossians 2.8-3.17",
                    "Matthew 22.34-23.39")),
    "2010-02-14": ("IR-7",
                   (("Matthew 27.57-61", "Leviticus 12.6-8"),),
                   ("Isaiah 58.1-14",
                    "St. Paul's Epistle to the Romans 13.11-14.26",
                    "Matthew 6.1-21")),
    "2021-02-14": ("IR-7",
                   (("Matthew 27.57-61", "Leviticus 12.6-8"),),
                   ("Isaiah 58.1-14",
                    "St. Paul's Epistle to the Romans 13.11-14.26",
                    "Matthew 6.1-21")),
    "2016-02-14": ("IR-10",
                   (),
                   ("Isaiah 33.2-22",
                    "St. Paul's Epistle to the Romans 12.1-13.10",
                    "Matthew 5.17-48")),
    "2001-04-07": ("IR-11",
                   (),
                   ("Proverbs 14.27-35",
                    "John 11.55-12.11")),
    # The Nativity octave day on the Barekendan of the Catechumens: both sets read whole,
    # the octave day's first. The source has the Barekendan's alone after the octave's
    # Gospels; the Naming's Epistle and Gospel go before its Isaiah.
    "2008-01-13": ("IR-4",
                   (("St. Paul's Epistle to the Colossians 2.8-15", "Isaiah 61.10-62.9"),
                    ("Luke 2.21", "Isaiah 61.10-62.9")),
                   ()),
    # IR-23 and IR-24 (adopted 2026-12-23) are added at the end of this dict, below.
}

# IR-23: the First Sunday after the octave on the Barekendan of the Catechumens reads both
# Middays, the First Sunday's first. The source has the First Sunday's morning Gospel and
# the Barekendan's three; the First Sunday's Midday three go before the Barekendan's Isaiah.
_FIRST_SUNDAY_MIDDAY = ("Isaiah 54.1-13", "St. Paul's First Epistle to Timothy 1.1-11",
                        "John 2.1-11")
for _iso in ("2002-01-20", "2005-01-16", "2013-01-20", "2016-01-17"):
    INFERRED_RULE_ADDITIONS[_iso] = (
        "IR-23", tuple((r, "Isaiah 61.10-62.9") for r in _FIRST_SUNDAY_MIDDAY), ())

# IR-24: Sts. Gordius, Polyeuctus and Grigoris, named after Cyricus and Julitta or Vahan of
# Goghtn, are read after that canon: their four (p461.084-093) after the source's list, on
# every cached day that names them (engine._GORDIUS_CANON).
for _iso in ("2001-01-22", "2002-07-29", "2003-01-21", "2004-01-22", "2005-07-28",
             "2006-01-23", "2007-01-22", "2008-07-28", "2009-01-22", "2010-08-02",
             "2011-01-24", "2012-01-23", "2013-07-29", "2014-01-21", "2015-01-22",
             "2016-07-28", "2017-01-23", "2018-07-30", "2019-01-21", "2020-01-21",
             "2021-08-02", "2022-01-24", "2023-01-23", "2024-07-29", "2025-01-21",
             "2026-01-22"):
    INFERRED_RULE_ADDITIONS[_iso] = ("IR-24", (), _GORDIUS_CANON)
del _iso


def apply_inferred_rule_additions(date_iso, readings):
    """The source's readings for ``date_iso`` with what an adopted inferred rule adds on
    that day (INFERRED_RULE_ADDITIONS): each inserted reading just before the source
    reading it names, then the added ones at the end; ``readings`` unchanged on any other
    day."""
    _rule, inserted, after = INFERRED_RULE_ADDITIONS.get(date_iso, (None, (), ()))
    out = list(readings)
    for reading, before in inserted:
        if reading not in out:
            out.insert(out.index(before), reading)
    return out + [r for r in after if r not in out]


# --------------------------------------------------------------------------- #
# Table keys withheld from the validated build
#
# A coordinate listed here is cross-year consistent in the source and would be learned by
# dev/build_table as a validated entry, but the source's readings for it are not the
# print's, and the engine has a rule that derives the print's. Withholding the key lets
# the day fall to that rule's tier, under that tier's own Source and Confidence, instead
# of serving the source's list as "validated". dev/build_table.build reads this registry
# and counts each key as dropped.
#
# The Annunciation in Eastertide (decided 2026-12-09). The Canon of the Annunciation says
# that in the Fifty Days "at the Midday and in the evening the psalms and Books and
# Gospels are of the Resurrection" (First Volume p487.037-038), so the day's own Acts and
# Catholic epistle are read with the Annunciation's seven readings. On three positions
# sacredtradition.am gives the seven and the day's Gospels only:
#
#   Easter+2  (2015, 2026)  lacks Acts 2.42-3.21
#   Easter+3  (2010, 2021)  lacks Acts 3.22-4.12 and James 1.1-12
#   Easter+11 (2005, 2016)  lacks Acts 8.14-25 and James 5.12-20
#
# while it keeps the day's Books on Easter+7. The Antelias Օրացոյց for 2021-04-07 lists
# Acts 3.22-4.12 and James 1.1-12 with the Annunciation's readings. With the keys withheld
# these days are served by engine._annunciation_composite (Source first-volume-canon).
# tests/test_print_corrections.py pins what the engine adds to the source on each.
# --------------------------------------------------------------------------- #
WITHHELD_TABLE_KEYS = {
    ("AnnE", "04-07:2"): "Annunciation on the Tuesday of Easter week: canon p487.037-038",
    ("AnnE", "04-07:3"): "Annunciation on the Wednesday of Easter week: canon p487.037-038",
    ("AnnE", "04-07:11"): "Annunciation on the second Thursday: canon p487.037-038",
}


# --------------------------------------------------------------------------- #
# Feast-NAME canonicalization (for tests/test_observance.py)
#
# The engine serves the feast/fast name of the day as "Liturgical Day". The test
# compares the *commemoration component* (dev/observance_names.commemoration_of) of that
# value against the sacredtradition.am scrape (the value bahk uses for AI context).
#
# A handful of fixed saint-keys are enumerated INCONSISTENTLY -- on BOTH sides. The
# scrape lists a saint's companions differently across years (Vahan of Goghtn alone vs.
# with his household; Athanasius & Cyril with or without Gregory; a cohort martyr alone
# vs. co-listed with the saints absorbed on a merge day), and the engine's own label
# varies too because the same saint is served by different tiers on its winter (Jan) and
# summer (Jul/Aug, Second-Volume cycle) occurrences. Neither side has a single canonical
# string, so an equivalence must collapse the variants SYMMETRICALLY.
#
# ``canonical_commem`` is applied to BOTH the scraped and engine commemorations. It is a
# deterministic function, so it can never make a day that already matches diverge (equal
# inputs -> equal outputs); it only reconciles the reviewed companion-enumeration variants
# below to their primary commemoration. Readings on these validated-tier days are cross-
# year validated identical -- it is the same liturgical day, named with a longer/shorter
# companion list.
# --------------------------------------------------------------------------- #

# Ordered (first match wins). Each entry: (catalog id, fallback canonical, predicate on the
# commemoration). The canonical string is resolved live from the catalog by id in
# ``canonical_commem`` -- the fallback here is only the thin-install/no-catalog default, so
# a reviewed rename of the id's approved_en (dev/observance_name_review.tsv) reaches this
# fold with no edit here. The predicates -- which raw source spellings collapse to one
# saint -- are hand judgment calls and stay literal.
_FEAST_CANON_RULES = (
    ("cyricus_and_his_mother", "Sts. Cyricus and His Mother Julitta",
     lambda c: c.startswith(("Saints Cyricus and His Mother Julitta",
                              "Sts. Cyricus and His Mother Julitta"))),
    ("fathers_athanasius_and_cyril", "Holy Fathers Sts. Athanasius and Cyril of Alexandria",
     lambda c: c.startswith(("Holy Fathers Saints Athanasius and Cyril of Alexandria",
                              "Holy Fathers Sts. Athanasius and Cyril of Alexandria"))),
    ("vahan_of_goghtn", "St. Vahan of Goghtn",
     lambda c: "Vahan of Goghtn" in c),
    ("hermit_st_anton", "St. Anthony the Hermit",
     lambda c: ("Anton" in c and "Hermit" in c) or c.startswith("St. Anthony the Hermit")),
    ("eugenius_macarius_valerius_candidus", "Sts. Eugenius, Macarius, Valerius, Candidus and Aquila",
     lambda c: c.startswith(("Saints Eugenios", "Saints Eugenius",
                              "Sts. Eugenios", "Sts. Eugenius"))),
    ("sarkis", "St. Sarkis the Warrior and His Son Mardiros and His Fourteen Soldiers",
     lambda c: c.startswith(("Saint Sargis the Warrior", "St. Sargis the Warrior",
                              "St. Sarkis the Warrior"))),
    ("atom", "Sts. Atom the General and His Soldiers",
     lambda c: c.startswith(("Saints Atom and his soldiers", "Sts. Atom and his soldiers",
                              "Sts. Atom and His Soldiers", "Sts. Atom the General"))),
    ("presentation_of_our_lord", "PRESENTATION OF OUR LORD TO THE TEMPLE",
     lambda c: "PRESENTATION OF OUR LORD TO THE TEMPLE" in c),
    # The Theotokos' Presentation (Nov 21) is typed with the first word shouted in 19 of
    # the 26 cached years and in plain title case in the other 7 -- the source disagreeing
    # with itself, with no rule to reproduce. The engine serves the title-case form (the
    # one the hy name map is keyed on); folding on case makes the two score as the same
    # commemoration, which they are.
    ("presentation_of_the_holy_mother", "Presentation of the Holy Mother of God to the Temple",
     lambda c: c.lower().startswith("presentation of the holy mother of god to the temple")),
    # St. Theodore the General, as the print names him (p467.041 «Տօն է սրբոյն Թէոդորոսի
    # զօրավարին») and as the source's Armenian does every year. The source's English says
    # "the Tyron" every year but 2016-02-13, where it says "the General": one observance.
    ("theodore_the_general", "St. Theodore the General",
     lambda c: "Theodore the Tyron" in c or "Theodore the General" in c),
)


# The scrape mixes a few wrong-code-point characters into the *English* feast text that
# read identically to their canonical ASCII form, so fold each to the twin the rest of the
# data uses. Two kinds observed:
#   * Cyrillic homoglyphs (the source was evidently typed with a Cyrillic keyboard):
#     Cyrillic Е/о in "Еighth day of Nativity" and "Tatоul";
#   * a typographic curly apostrophe U+2019 in two possessives ("St. Mary’s Box",
#     "…Illuminator’s Commitment…") where every other name uses the ASCII apostrophe.
# Only folds justified by characters actually seen in the data are listed (deliberately
# conservative); anything unlisted is left alone and caught by ``unexpected_chars`` below.
_CONFUSABLE_FOLDS = {
    "Е": "E",   # U+0415 CYRILLIC CAPITAL LETTER IE -> LATIN E
    "о": "o",   # U+043E CYRILLIC SMALL LETTER O     -> LATIN o
    "’": "'",   # U+2019 RIGHT SINGLE QUOTATION MARK -> ASCII APOSTROPHE
}


def normalize_confusables(text):
    """Fold the wrong-code-point characters the source mixes into English feast names to
    the canonical ASCII twin used elsewhere. Idempotent; leaves everything else untouched.

    This is the *fixer*: a narrow, observed-only fold. It is intentionally NOT a general
    "downgrade any confusable" pass -- we never want to silently rewrite a genuinely
    non-Latin character. The general *detector* that catches anything the fixer misses is
    ``unexpected_chars`` below, asserted at the build steps and in the shipped-artifact
    tests, so a NEW contaminant fails loudly (and gets added here) instead of shipping."""
    if not text:
        return text
    for src, dst in _CONFUSABLE_FOLDS.items():
        text = text.replace(src, dst)
    return text


# Plain-spelling typos in the source's English feast text ("Theordore", "Staint",
# "Fiest of") used to be folded here, word by word, by a ``normalize_feast_spelling``
# applied to every reader. They are review rows now, like every other correction: each typo
# occurs in one to three named components, so it belongs to the name that has it rather
# than to the word, and ``apply_ground_truth`` resolves the whole component in one lookup.
#
# Folding by word was reaching further than the evidence did. "Marcarius" -> "Macarius" was
# stated once and applied to any component containing those nine letters, including ones no
# reviewer had seen; a row applies exactly where a human looked.

# --------------------------------------------------------------------------- #
# Calendar-POSITION label normalization
#
# The engine regenerates the source's position label per date (engine._position_label),
# verified against every occurrence in the cache by dev/verify_position_labels.py. Seven
# occurrences are the source contradicting ITSELF rather than a rule the engine is missing,
# so they are folded here -- the same treatment BOOK_NAME_FIXES gives the "Malach" typo:
#
#   * a stray trailing period on "the Fast of Nativity." (4 x Jan 1; every other day in the
#     same window has no period);
#   * a comma where the source's own 25 other occurrences of each phrase use a period
#     ("Great Lent, Sunday of the Expulsion" / "... the Advent");
#   * one wrong ordinal word: 2008-04-07 reads "Thirteenth day of Eastertide" where the
#     count is 16. Its neighbours pin it -- Apr 5 is "Fourteenth" (offset 13) and Apr 8 is
#     "Seventeenth" (offset 16) -- so 13 is a typo for 16, not a different counting rule.
#
# An eighth, "Feast day" -> "Fast day" on Dec 9, is deliberately NOT here: these folds are
# substring replaces over the whole feast string, and a bare "Feast day" would also rewrite
# "Feast day of the Discovery of the Belt of the Holy Mother of God" (a different feast, 26
# other days) into a nonsense "Fast day of the Discovery ...". It is registered as a
# component-exact ground-truth row instead -- see apply_ground_truth and
# docs/observance-name-corrections.md section 1.
# --------------------------------------------------------------------------- #
POSITION_LABEL_FIXES = {
    "day of the Fast of Nativity.": "day of the Fast of Nativity",
    "Great Lent, Sunday of the Expulsion": "Great Lent. Sunday of the Expulsion",
    "Great Lent, Sunday of the Advent": "Great Lent. Sunday of the Advent",
}

# The wrong-ordinal fix must be DATE-SCOPED: "Thirteenth day of Eastertide" is the correct
# label on every other year's Easter+12, so folding it globally would corrupt 25 good days
# to fix one bad one.
POSITION_LABEL_FIXES_BY_DATE = {
    "2008-04-07": {"Thirteenth day of Eastertide": "Sixteenth day of Eastertide"},
}

# --------------------------------------------------------------------------- #
# Named fasts the source's own English does not distinguish from an ordinary "Fast day".
#
# The Fast of St. Gregory the Illuminator (Pentecost+22..+26) is more specific in Armenian
# than in English, on the same day: it heads the fast's five weekdays "Ա/Բ/Գ/Դ/Ե օր
# Լուսաւորչի պահոց" -- First..Fifth day of the Fast of the Illuminator -- while its English
# says only "Fast day", the same two words it prints on ordinary Wed/Fri fast days. One
# English string, six different observances. The source contradicting its own
# other-language statement of the same fact is the standing justification for a repair
# here (Ephesus "AD 341" vs "431", Pentecost "Fifteenth day of Eastertide" vs fiftieth);
# this is that, applied to a position label rather than to a commemoration.
#
# The Fast of St. James the bishop of Nisibis (Heesnak+22..+26) is the same repair with one
# witness fewer: its five weekdays read "Fast day" in English AND a bare "Պահք" in
# Armenian, so there is no other-language statement to appeal to. What names it instead is
# the source's own EVE on the Sunday before -- "Eve of Fast of St. James the bishop of
# Nisibis" / "Բարեկենդան Ս. Յակովբայ Մծբնայ հայրապետին պահոց" -- which states, in both languages, exactly
# which fast the five days that follow belong to. See
# docs/observance-name-corrections.md section 6b.
#
# This is not only a nicety. While the English was ambiguous, no consumer could tell the
# affected days apart by text, and the engine carried a date-scoped side channel to
# recover the distinction for its own Armenian resolution. Saying in English what the
# source already says (in Armenian, or in its own eve) retires that channel.
#
# Date-scoped, for the reason the Eastertide fix above is: "Fast day" is the correct and
# complete label on every other fast day in the corpus.
# --------------------------------------------------------------------------- #
_AMBIGUOUS_FAST_LABEL = "Fast day"

# The ambiguous marker first_sunday_after_pentecost_label resolves, post apply_ground_truth
# (a no-op on this text: the reviewed name agrees with the source, "Second Sunday after
# Pentecost" both before and after the fold).
_AMBIGUOUS_SECOND_SUNDAY_LABEL = "Second Sunday after Pentecost"

# anchor -> day-offset window (inclusive) where the source's bare "Fast day" stands for a
# more specific, named fast. Pentecost+21 / Heesnak+21 is each fast's Sunday eve; Mon-Fri
# follow.
_NAMED_FAST_WINDOWS = {
    "PE": (22, 26),   # Fast of St. Gregory the Illuminator
    "HE": (22, 26),   # Fast of St. James the Bishop of Nisibis
    "EX": (8, 12),    # Fast of the Holy Cross of Varag
}


def named_fast_label(date_iso):
    """The specific label for a weekday of the Illuminator or Nisibis fast.

    ``None`` on every other date, including each fast's own Sunday eve (which the source
    names in full already) and the Saturday that closes it.

    Delegates to ``engine._position_label`` (with no ``readings`` argument, so the literal
    calendar-rule text -- not a catalogued rename) rather than keeping its own copy of the
    window and template: those already live in ``engine._POSITION_FAMILIES``, and a second,
    hand-synced copy here is exactly the kind of duplication that drifts silently the day
    one of the two is edited and the other is not.
    """
    if not date_iso:
        return None
    from armenian_lectionary.engine import _POSITION_ANCHORS, _position_label

    d = datetime.date.fromisoformat(date_iso)
    for akey, (lo, hi) in _NAMED_FAST_WINDOWS.items():
        offset = (d - _POSITION_ANCHORS[akey](d)).days
        if lo <= offset <= hi:
            return _position_label(d)
    return None


# The source's own English for Pentecost+7 -- "Second Sunday after Pentecost" -- is
# byte-identical to Pentecost+14's, one string standing for two different weeks. The
# Armenian settles it the same way Ephesus/Pentecost's own "Fiftieth day" do (docs section
# 1): it numbers these Ա/Բ/Գ... (First/Second/Third...), never repeating a number, so the
# more specific statement -- Pentecost+7 is the FIRST Sunday, not a second "Second" --
# stands. Scoped to this one offset, the same idiom as ``named_fast_label`` above:
# ``POSITION_LABEL_FIXES``'s plain text substitution cannot express "the same source string
# means something different depending on which week it falls in".
def first_sunday_after_pentecost_label(date_iso):
    """"First Sunday after Pentecost" on Pentecost+7 specifically, else ``None``.

    Delegates to ``engine._position_label`` for the reason ``named_fast_label`` does: the
    window and template already live in ``engine._POSITION_FAMILIES``.
    """
    if not date_iso:
        return None
    from armenian_lectionary.engine import _POSITION_ANCHORS, _position_label

    d = datetime.date.fromisoformat(date_iso)
    if (d - _POSITION_ANCHORS["PE"](d)).days == 7:
        return _position_label(d)
    return None


# The Armenian half of the Nisibis and Varag repairs. The Illuminator fast needs no entry
# here: its Armenian already prints its own per-day ordinal ("Ա օր Լուսաւորչի պահոց"), so
# the unfolded scrape already reads as the specific label. Nisibis and Varag read a bare
# "Պահք" on all five days, so -- as with the English -- the fold is date-scoped and cannot
# be expressed as a text->text map in ``ground_truth_hy_fixes``: one source string resolves
# to five different components depending on the date.
#
# Each label follows the shape every other fast in the catalog already uses,
# "{ordinal} օր <fast> պահոց", over the fast's own attested Armenian name -- read live from
# the corresponding eve row's approved_hy (dev/observance_name_review.tsv), so a reviewed
# rename of the eve (e.g. adding "Մծբնայ հայրապետին" to the Nisibis eve) reaches these day
# labels with no edit here. The fallback strings below are the current catalog values,
# kept only for a thin install with no catalog.
#
# Capitalized "Ս. Խաչի" rather than the lower-case "ս. խաչի" the Varag eve/feast rows print.
# This is a FAST label, not a copy of the feast's name, and every other fast in the catalog
# capitalizes the saint or feast it is named for -- the Exaltation fast is "Ա օր Ս. Խաչի
# պահոց" over the same two words. Following the eve's casing here would make the Holy Cross
# the one saint whose name is capitalized in one fast label and not in another, on nothing
# but which row the string was lifted from. The witness is preserved where witnesses live:
# source_hy in the review TSV still records what the source printed. "պահոց" stays
# lower-case, as it is on all nine other fasts.
_AMBIGUOUS_FAST_LABEL_HY = "Պահք"
_NAMED_FAST_ORDINALS_HY = ("Ա", "Բ", "Գ", "Դ", "Ե")
_NAMED_FAST_EVE_IDS_HY = {"HE": "eve_of_fast_of_nisibis", "EX": "eve_of_fast_of_holy_cross_of_varag"}
_NAMED_FAST_EVE_HY_FALLBACK = {
    "HE": "Բարեկենդան Ս. Յակովբայ Մծբնայ հայրապետին պահոց",
    "EX": "Բարեկենդան Վարագայ ս. խաչի",
}
_EVE_HY_PREFIX = "Բարեկենդան "
_FAST_HY_SUFFIX = " պահոց"


def _bare_fast_name_hy(eve_hy):
    """Strip the eve's "Բարեկենդան " prefix and, where present, its trailing " պահոց" --
    what's left is the fast's own bare name, e.g. "Ս. Յակովբայ Մծբնայ հայրապետին" or
    "Վարագայ ս. խաչի" (the Varag eve never carries a trailing "պահոց" at all)."""
    s = eve_hy[len(_EVE_HY_PREFIX):] if eve_hy.startswith(_EVE_HY_PREFIX) else eve_hy
    return s[:-len(_FAST_HY_SUFFIX)] if s.endswith(_FAST_HY_SUFFIX) else s


def named_fast_label_hy(date_iso):
    """The specific Armenian label for a weekday of the Nisibis or Varag fast, else ``None``."""
    if not date_iso:
        return None
    from armenian_lectionary.engine import _POSITION_ANCHORS

    d = datetime.date.fromisoformat(date_iso)
    for akey, sid in _NAMED_FAST_EVE_IDS_HY.items():
        lo, hi = _NAMED_FAST_WINDOWS[akey]
        offset = (d - _POSITION_ANCHORS[akey](d)).days
        if lo <= offset <= hi:
            eve_hy = _catalog_text(sid, _NAMED_FAST_EVE_HY_FALLBACK[akey], lang="hy")
            bare = _bare_fast_name_hy(eve_hy)
            if akey == "EX":
                bare = bare.replace("ս. խաչի", "Ս. Խաչի")   # see capitalization note above
            return f"{_NAMED_FAST_ORDINALS_HY[offset - lo]} օր {bare} պահոց"
    return None


# --------------------------------------------------------------------------- #
# The weekly Wed/Fri fast: the source draws no distinction, in either language.
#
# This is the one label in the engine with NO source witness of any kind -- not an eve, not
# an other-language statement, not a differently-worded year. The source prints "Fast day"
# on 703 Wednesdays and 698 Fridays and "Պահք" on both, and nowhere says which. The warrant
# is therefore the calendar alone: the day IS the weekly Wednesday or Friday fast, that is
# established by its date, and the added word states only that. A section 6 disambiguation
# on the weakest evidence any correction in that document rests on -- see the write-up
# there, and note that the ratchets treat this as a registered fold rather than as a
# contradiction only because it is declared HERE.
#
# Scoped to the days the engine actually splits, by asking the engine rather than keeping a
# second copy of the window: the marker is correct and complete on Holy Week, the Fast of
# Prophet Elijah and Dec 9, where the weekday is not the reason for the fast and the split
# would be false.
#
# Two families are excluded for a WEAKER reason, and it is worth being honest about which:
# the Assumption octave's 4th/6th day and post-Ascension Eastertide's 46th/48th ARE the
# weekly Wed/Fri fast (the source marks only those two weekdays of each octave, leaving the
# Mon/Tue/Thu unmarked). They keep the bare marker not because the split would be false but
# because their position slot is already held by the source's own day count, which lives in
# stored table text this fold does not reach. 108 days. Declared in docs section 6c.
# --------------------------------------------------------------------------- #
_WEEKLY_FAST_LABELS = ("Wednesday Fast", "Friday Fast")
_WEEKLY_FAST_LABELS_HY = {
    "Wednesday Fast": "Պահք Չորեքշաբաթւոյ",
    "Friday Fast": "Պահք Ուրբաթու",
}


def weekly_fast_label(date_iso):
    """The weekday-specific label for a weekly fast day, else ``None``: an ordinary-time
    Wednesday or Friday, and the Wednesday and Friday after the Ascension, where the weekly
    fast is served beside the Eastertide day count.

    Asks ``engine.weekly_fast_label`` what the day is rather than re-deriving it, so the
    registry cannot drift from the behaviour it registers: if the engine ever stops
    serving the weekly fast on a day, this stops folding it on the same commit.
    """
    if not date_iso:
        return None
    from armenian_lectionary.engine import weekly_fast_label as engine_weekly_fast_label

    label = engine_weekly_fast_label(datetime.date.fromisoformat(date_iso))
    return label if label in _WEEKLY_FAST_LABELS else None


def weekly_fast_label_hy(date_iso):
    """The Armenian half of the weekday split, keyed off the English so the two agree."""
    english = weekly_fast_label(date_iso)
    return _WEEKLY_FAST_LABELS_HY.get(english) if english else None


def normalize_position_label(text, date_iso=""):
    """Fold the source's self-contradicting position labels to the form it uses elsewhere.

    Idempotent. Date-scoped fixes apply only on their own date.
    """
    if not text:
        return text
    for wrong, right in POSITION_LABEL_FIXES.items():
        text = text.replace(wrong, right)
    for wrong, right in POSITION_LABEL_FIXES_BY_DATE.get(date_iso, {}).items():
        text = text.replace(wrong, right)
    specific = (named_fast_label(date_iso) or weekly_fast_label(date_iso)
                or first_sunday_after_pentecost_label(date_iso))
    if specific:
        # Component-exact, not a substring replace: the bare label is what is ambiguous,
        # and rewriting it inside a longer component would corrupt a name that merely
        # contains the words. Only one of the two markers is ever actually present in a
        # given day's text, so checking both is safe.
        text = _OBSERVANCE_SEP.join(
            specific if part.strip() in (_AMBIGUOUS_FAST_LABEL, _AMBIGUOUS_SECOND_SUNDAY_LABEL)
            else part
            for part in text.split(_OBSERVANCE_SEP))
    return text


_FIRST_SUNDAY_AFTER_PENTECOST_HY_FALLBACK = "Ա կիւրակէ զկնի Հոգեգալստեան"


def first_sunday_after_pentecost_label_hy(date_iso):
    """The Armenian half of :func:`first_sunday_after_pentecost_label`: "Ա կիւրակէ ..."
    on Pentecost+7 specifically, else ``None``.

    Needed because ``dev/hy_discrepancy.source_feast``'s global ``ground_truth_hy_fixes``
    fold cannot express "the same raw Armenian text means something different depending on
    the date" any more than the plain English substitution could (see
    ``first_sunday_after_pentecost_label``): the ``second_sunday_after_pentecost`` review
    row is free to record a sampled Pentecost+7 occurrence as ITS ``source_hy`` (the review
    tool derives that column from whichever cached day it finds first for the shared
    English text), which would otherwise fold every genuine Pentecost+7 "Ա" occurrence to
    "Բ" globally, including this one. This override runs after that fold, the same way
    ``named_fast_label_hy`` overrides ``Պահք``, and restores it on this one offset. The
    REAL serving path is unaffected either way -- it resolves Armenian by id, not through
    this dev-only audit fold -- so this exists only to keep
    ``dev/hy_discrepancy.py``/``tests/test_observance_name_hy_raw.py`` from reporting a
    stale sampling artifact as a contradiction.
    """
    if not date_iso:
        return None
    from armenian_lectionary.engine import _POSITION_ANCHORS

    d = datetime.date.fromisoformat(date_iso)
    if (d - _POSITION_ANCHORS["PE"](d)).days == 7:
        return _catalog_text("first_sunday_after_pentecost",
                              _FIRST_SUNDAY_AFTER_PENTECOST_HY_FALLBACK, lang="hy")
    return None


def normalize_position_label_hy(text, date_iso=""):
    """Fold the source's bare Armenian fast marker to the named-fast label it stands for.

    Component-exact, for the same reason the English fold is: the bare word is what is
    ambiguous, and rewriting it inside a longer component would corrupt a name that merely
    contains it.
    """
    first_sunday = first_sunday_after_pentecost_label_hy(date_iso)
    if first_sunday and text:
        # Not component-exact like the rest: what needs replacing here is whatever the
        # global ground_truth_hy_fixes fold turned the raw "Ա..." into (see the function's
        # docstring) -- a fixed, known string, checked directly rather than matched against
        # an ambiguous marker shared by other days.
        text = _OBSERVANCE_SEP.join(
            first_sunday if part.strip() == "Բ կիւրակէ զկնի Հոգեգալստեան" else part
            for part in text.split(_OBSERVANCE_SEP))
    specific = named_fast_label_hy(date_iso) or weekly_fast_label_hy(date_iso)
    if not text or not specific:
        return text
    return _OBSERVANCE_SEP.join(
        specific if part.strip() == _AMBIGUOUS_FAST_LABEL_HY else part
        for part in text.split(_OBSERVANCE_SEP))


# --------------------------------------------------------------------------- #
# Character-set guard (the detector backing ``normalize_confusables``)
#
# Feast/book text legitimately draws from exactly these code points:
#   * ASCII        -- English words, Latin digits, and the punctuation both languages use
#                     (the Armenian feast names carry Latin digits/parens, e.g. "(381 թ.)");
#   * the Armenian block U+0530-U+058F -- letters AND Armenian punctuation;
#   * the Armenian ligatures U+FB13-U+FB17 (եւ etc.);
#   * the em-dash U+2014 -- the OBSERVANCE_SEP joining a feast's <br>-delimited components.
# Anything else (Cyrillic/Greek homoglyphs, curly quotes, zero-width joiners, ...) is a
# contaminant. Positively validating against this allow-list is more robust than chasing a
# growing blacklist of specific confusables.
# --------------------------------------------------------------------------- #
def _is_expected_char(c):
    o = ord(c)
    return (c.isascii()
            or 0x0530 <= o <= 0x058F        # Armenian block (letters + punctuation)
            or 0xFB13 <= o <= 0xFB17        # Armenian ligatures (եւ etc.)
            or c == "—")               # em-dash OBSERVANCE_SEP


def unexpected_chars(text):
    """Sorted, de-duplicated list of characters in ``text`` outside the expected
    English+Armenian character set (empty list == clean). See ``_is_expected_char``."""
    return sorted({c for c in (text or "") if not _is_expected_char(c)})


# --------------------------------------------------------------------------- #
# Book-NAME spelling normalization
#
# The source truncates one book name on the Presentation-eve (Feb 13) block: "Malach
# 3.1-4" is Malachi 3:1-4 (Մաղաքիա / Malachi) -- the same book the source (and this
# engine) spell "Malachi" on every other day it appears. It is a plain typo, not a
# distinct book, so fold the lone outlier spelling to the canonical name. Applied to
# every reference_data reader (via apply_source_corrections) so the shipped table
# (dev/build_table) and hy name map (dev/fetch_translations) rebuild with "Malachi" and
# the oracle scores the engine's "Malachi" as a hit. The runtime artifacts that carry
# this reading directly -- engine._PRESENTATION_EVE_BLOCK and the shipped
# lectionary_data.json -- already spell it "Malachi".
# --------------------------------------------------------------------------- #
BOOK_NAME_FIXES = {
    "Malach": "Malachi",
}


def apply_book_name_fixes(readings):
    """Fold source book-name typos (BOOK_NAME_FIXES) to their canonical spelling in a
    list of reading strings. Matches on the book head only, so an already-correct
    "Malachi ..." is left untouched; idempotent."""
    fixed = []
    for r in readings:
        for wrong, right in BOOK_NAME_FIXES.items():
            if r == wrong or r.startswith(wrong + " "):
                r = right + r[len(wrong):]
                break
        fixed.append(r)
    return fixed


# --------------------------------------------------------------------------- #
# Ground-truth component names, reviewed via dev/observance_name_review.tsv
#
# ``dev/observance_name_ground_truth.json`` is the frozen approved-name mapping (built by
# ``dev/build_ground_truth.py``): raw feast-name component -> the English text a human
# has signed off on. Unlike ``_FEAST_SPELLING_FIXES`` above (a small,
# individually-commented set, each justified by the source contradicting itself), this
# covers every component in the 2001-2026 corpus and folds in a style decision too
# ("Saint"/"Saints" -> "St."/"Sts."), so it is generated rather than hand-curated.
#
# Applied FIRST, before the older folds: each entry replaces the ENTIRE raw component in
# one shot (it is already the fully-corrected text), so the confusable/spelling/position
# folds that follow are a no-op on whatever it touched and only still act on components
# the ground truth left alone.
#
# NOT everything in the ground truth is reachable this way. Two families of component
# --  calendar-position labels and "Eve of ..." notes -- are excluded from the shipped
# TABLE (``dev/build_table.unanimous_feast`` drops any calendar-derived text the years
# sharing a key do not state identically) and regenerated live instead, from hardcoded
# templates in ``engine._POSITION_FAMILIES``/``engine._EVE_FAMILIES``. A ground-truth entry
# for one of those has no effect on what is actually served unless the matching engine.py
# template is edited too (see the two "St. Gregory"/"St. James" eve labels there for the
# pattern) -- and some, like the Advent eve's deliberate dual form, are correct exactly as
# the engine already reproduces them and must NOT be folded to one spelling. Rows where
# this applies are marked in the TSV's ``note`` rather than silently included here; see
# ``docs/observance-name-corrections.md``.
# --------------------------------------------------------------------------- #
_GROUND_TRUTH_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "observance_name_ground_truth.json")


@functools.lru_cache(maxsize=1)
def _ground_truth_lookup():
    """``{any known spelling of a component -> the approved English}``.

    A LOOKUP, not a transformation. The review row states what an observance is called, so
    resolving a name is a dictionary hit on the whole component -- never string surgery on
    the text, and never a substring fired inside a longer name.

    Two keys per row, both exact and whole-component:

      * ``source_en``  -- what sacredtradition.am published. This is the only thing the raw
        column is used for; it is a key into this table and a record for the reviewer, and
        it never contributes to the answer.
      * ``approved_en`` -- mapping to itself. That is what makes the fold idempotent, and
        it resolves text that has ALREADY been corrected, which is what checked-in
        artifacts carry (``saint_schedule.json`` is not rebuilt from the raw cache).

    This replaced a longest-first substring pass plus an exact-match short-circuit to
    protect it. The hazard was structural: a short row ("Feast day" -> "Fast day") fired
    inside a longer one that merely started the same way, rewriting the correctly-published
    ``Feast day of the Discovery of the Belt of the Holy Mother of God``. Whole-component
    lookup cannot do that, so the guard has nothing left to guard.
    """
    with open(_GROUND_TRUTH_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    lookup = {}
    for src, v in data.items():
        approved = v["approved_en"]
        if not approved:
            continue
        lookup[src] = approved
        lookup[approved] = approved
    return lookup


@functools.lru_cache(maxsize=1)
def ground_truth_hy_fixes():
    """``{source Armenian component -> approved Armenian}``, for the rows that differ.

    The Armenian counterpart of ``_ground_truth_fixes``, and the registry the ``hy``
    accuracy comparison needs: a deliberate Armenian correction is otherwise
    indistinguishable from a regression, because both look like "the engine emits a
    component the source does not have".

    This only became expressible when ``approved_hy`` became a stated column on every row.
    While it was an override filled on 3 rows of 397, the set of deliberate Armenian
    corrections could not be read off the data -- an empty cell meant "no correction" and a
    filled one meant "correction", but only for rows a human had happened to touch.

    Exact, whole-component, and enumerated. It is NOT the fuzzy equivalence pass
    ``dev.hy_discrepancy.diff_components`` declines to grow: every entry is one row a
    reviewer signed, so folding it hides nothing that was not already decided in the open.

    Excludes rows whose ``source_hy`` is the bare Nisibis marker
    (``_AMBIGUOUS_FAST_LABEL_HY``): its five rows all share that identical raw text but
    need five DIFFERENT ``approved_hy`` depending on the date, which a flat text->text dict
    cannot express -- keying on it here would let whichever row happens to be read last
    silently win and overwrite the other four's correction. ``normalize_position_label_hy``
    is the date-scoped mechanism for exactly this case; this registry stays out of its way.
    """
    with open(_GROUND_TRUTH_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    return {v["source_hy"]: v["approved_hy"] for v in data.values()
            if v.get("source_hy") and v.get("approved_hy")
            and v["source_hy"] != v["approved_hy"]
            and v["source_hy"] != _AMBIGUOUS_FAST_LABEL_HY}


def apply_ground_truth(text):
    """Resolve every component of ``text`` to its approved English name.

    Whole-component lookup, nothing else. Every distinct component the source publishes has
    a review row -- ``tests/test_observance_name_review`` requires it -- so for cached text the
    lookup always hits, and text it does not know is passed through untouched so that a
    newly appearing name shows up for review instead of being silently rewritten.
    """
    if not text:
        return text
    lookup = _ground_truth_lookup()
    return _OBSERVANCE_SEP.join(lookup.get(c, c) for c in text.split(_OBSERVANCE_SEP))


def apply_source_corrections(day, rewrites=None):
    """Apply the on-read source corrections to a cached reference-day dict, in place.

    Single home for the corrections every reference_data reader must apply identically:
    the Easter-Sunday reading-order fix, Easter Monday to Thursday in the order of the
    offices, the Malachi book-name typo fold, the completion of
    the eve of the Presentation where the source cut it short, Great Saturday's pre-feast
    Gospel, the Saturday of Easter week's evening Gospel, the Bun Barekendan's
    Myrrhbearers' Gospel, the citations corrected to
    the print (CITATION_CORRECTIONS), the December 5 joined day, September 2's Apostles
    James and Simon, the reviewed
    ground-truth names, and the Cyrillic-homoglyph fold on the English feast text. Returns
    ``day`` for convenience. (Caches are git-ignored/local and may predate these fixes, so
    they are applied on read, not assumed baked into the cache.)

    Pass a dict as ``rewrites`` to learn which ``DAY_REWRITES`` fired: it is updated with
    ``apply_day_rewrites``'s result."""
    day["readings"] = apply_reading_order(day.get("date", ""), day.get("readings", []))
    day["readings"] = apply_easter_week_order(day.get("date", ""), day.get("readings", []))
    day["readings"] = apply_book_name_fixes(day.get("readings", []))
    day["readings"] = apply_presentation_eve_completion(
        day.get("date", ""), day.get("readings", []))
    day["readings"] = apply_great_saturday_prefeast(day.get("readings", []))
    day["readings"] = apply_easter_saturday_evening(day.get("date", ""), day.get("readings", []))
    day["readings"] = apply_bun_barekendan_myrrhbearers(
        day.get("date", ""), day.get("readings", []))
    day["readings"] = apply_citation_corrections(day.get("readings", []))
    day["feast"] = normalize_position_label(
        normalize_confusables(apply_ground_truth(day.get("feast", ""))),
        day.get("date", ""))
    fired = apply_day_rewrites(day)
    if rewrites is not None:
        rewrites.update(fired)
    return day


# The corrections that replace what the source states for a whole day (its feast, its
# readings, or both) rather than repair its text. Applied last, in this order. A reader
# pairing a day with the source's own page in another language (dev/fetch_translations)
# asks which of these fired, because the source's page still carries what was replaced.
DAY_REWRITES = (apply_nicholas_joined_saturday, apply_james_and_simon_readings)


def apply_day_rewrites(day):
    """Apply ``DAY_REWRITES`` to ``day`` in place. Returns ``{correction name: [fields
    it changed]}`` ("feast", "readings"), empty when none fired."""
    fired = {}
    for fix in DAY_REWRITES:
        before = {k: copy.deepcopy(day.get(k)) for k in ("feast", "readings")}
        fix(day)
        changed = [k for k in ("feast", "readings") if day.get(k) != before[k]]
        if changed:
            fired[fix.__name__] = changed
    return fired


def canonical_commem(commem):
    """Collapse reviewed companion-enumeration variants to a primary commemoration.

    Applied symmetrically to the scraped and engine commemorations before comparison.
    Also repairs the "Fiest" -> "Feast" scrape typo, the Cyrillic-homoglyph
    contamination (Cyrillic Е/о) in the source's English feast text, and folds in the
    reviewed ground truth -- so the source's raw spelling and the engine's approved one
    canonicalize to the same string and register as a reviewed difference, not a
    contradiction."""
    commem = normalize_confusables(apply_ground_truth(commem))
    commem = commem.replace("Fiest of", "Feast of")     # sacredtradition.am typo
    for sid, fallback, pred in _FEAST_CANON_RULES:
        if pred(commem):
            return _catalog_text(sid, fallback)
    return commem
