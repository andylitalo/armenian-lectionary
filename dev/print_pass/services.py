"""Which service each printed reading is read in, from the Տօնացոյց's rubrics (#80).

    python -m dev.print_pass.services --draft PATH   # a fresh draft of the register
    python -m dev.print_pass.services --check-draft  # exit 1 if the register is not the draft
    python -m dev.print_pass.services                # the two JSON files from the registers
    python -m dev.print_pass.services --check        # exit 1 if either JSON is not current
    python -m dev.print_pass.services --report PATH  # each kind of day, paired, for review

``docs/sources/reading-services.tsv`` is the register: one row per printed reading, with the
``service`` it is read in, the ``part`` of that service where the book names one with
readings of its own, the ``hour`` the book says the service starts, and the ``rubric`` line
that sets its service and hour (``part_rubric``: its part). ``basis`` says what sets the
service: ``rubric``, ``office_items``, ``default`` or ``reread``.
``day`` is the line that opens the printed day the reading belongs to. ``note`` says why
where a row needs it, and names each inferred rule the row's service or part rests on,
«inferred rule IR-n: …» (``inferred_rules``; ``docs/sources/inferred-rules.md``), and
``rules`` lists them (#81). ``correction`` (``how status``) marks a row whose served number
is not the print's (``dev/print_pass/corrections.py``). It is
reviewed by hand; the schema and the evidence for each decision are in
``docs/sources/tonatsooyts-reading-services.md``.

Since 3.1.0 it also has a psalm row (``item`` ``psalm``) for each served cue of
``docs/sources/psalm-cues.tsv`` (``psalm_rows``): the service, part and day the same rules
give the cue's place, and ``at``, the reading of its day and service it is sung before or
after. A rubric that sings another service's psalm again (``PSALM_REREADS``) and the
Eastertide Saturdays' carried evening psalms (``CARRIED_*``) are rows too. The pairing
pairs the reading rows; ``psalm_projection`` then gives each kind of day the psalm rows of
the printed days it is paired with, as ``reading_services.json``'s ``psalms``.

``--draft`` writes it from the book text
(``text.load``) by the rules below and the decisions stated in this module. It never
touches the register itself.

The rules, in the order the text is read (the book's order: ``BOOK_PLACE``):

- a service word sets the service of the readings after it, until the next one: «Ճաշու»
  (``midday``), «Առաւօտու», «առաւօ.», «առա.» (``morning``), «Յերեկոյին» (``evening``),
  «՚ի գիշերին» (``night``). ``STARTS`` adds the gatherings the book times or names
  («՚ի վեցերորդ ժամուն ժողովեսցին», «զկնի պատարագին՝ երթիցեն ՚ի ջուրն»), each with its
  service and the ``hour`` it prints, and covering its line. Inside a ``lamplighting``
  service, «Ճաշու ժամամուտ» opens its Liturgy and starts nothing. ``NOT_RUBRICS`` are
  service words that start nothing (a reading's opening words, a note on the season);
- a day's heading (a weekday, an ordinal day or a canon's title at the start of a line, and
  ``DAY_STARTS``) clears the service. A reading after a heading and before any service word
  is ``morning`` if a morning-office item comes first («ահ.», «Հարց», «Մեծ.», «Մկք.»,
  «Իւղաբերից աւետարան»; rule ``office_items``), else ``midday`` (rule ``default``). Such an item
  after the night or the evening starts the morning. But where the day then prints a Liturgy's Apostle or Alleluia and no
  «Ճաշու» or «Առաւօտու» follows, those readings are ``midday`` (rule ``default``);
- parts: «՚ի թափօր» opens the ``procession``; Psalm 129 («ՃԻԹ») opens the ``requiem``,
  which «Հոգւոց» closes; «Արձակման» opens the ``dismissal``. The readings after the last
  psalm before «տեառնագրեսցեն զանդաստանն» are the ``blessing_of_the_fields``, unless a
  part starts after that psalm. «փակեալ ունելով զդուռն» opens Palm Sunday's
  ``opening_of_the_doors``. A part lasts until the next part, service word or heading.

A reading is placed where its printed book name stands (``_offset``), so a rubric earlier
on its own line governs it.

``DECIDED`` overrides any of that for a line, saying why. A ``reread`` row (``REREADS``) is
not a printed citation: it is a rubric that has a service read again what another prints,
such as «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» ("psalm, book and gospel are the
morning's"), one row per reading, ``repeat_of`` naming the line read again.

``armenian_lectionary/data/reading_services.json`` is the projection
(``armenian_lectionary.reading_services`` reads it), built from the register, ``print-citations.tsv``, ``print-serve.tsv`` and an engine
sweep over 1924-2532 (no book text). Each kind of day is paired with the printed days that
hold its readings (``pair_day``): every reading the day serves takes the service of its
printed line, and a line of that day the day does not serve on its own (a reading printed
twice, or read again) becomes an extra entry after the reading printed before it. A
reading in ``DECLINED`` gets no service. Inferred rule IR-16 (``ir16``) then reads the
Annunciation once on the five days of p487.009-017: its Midday re-read rows dropped, and its
readings in the day's first office (basis ``inferred`` where that moves them); and, by the
print (``fifty_days``, p487.037-038), drops the Annunciation's Midday re-read rows in the
Fifty Days. By the print, too (``nine_days``, p524.087-093), the Assumption's fourth and
seventh days read the feast's morning Gospel at the morning office and its Midday's Book and
Gospel at the Midday, once each, with none of the feast's other services. Inferred rule
IR-17 (``ir17``) puts Palm Sunday's John 12.44-50, which the
print does not give the day, at the Opening of the Doors (basis ``inferred``). Inferred
rule IR-26 (``ir26``) reads a feast of the Mother of God's readings again at the Midday on
the days inferred rule IR-18 reads it alone (basis ``inferred``), after the day's last
reading; where no observance id tells such a day from one that reads more after the feast,
the projection marks the extra ``last``. ``after_pairing`` applies these rules, for this
module and for ``own_days``.
``service_catalog.json`` is the projection of ``docs/sources/service-catalog.tsv``.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace

from armenian_lectionary.book_names import served_citation

from . import __main__ as cli
from . import corrections, serve
from .text import MISPRINTS, PrintText, bookwide_path, from_lines

REGISTER = os.path.join(cli.REPO, "docs", "sources", "reading-services.tsv")
CATALOG = os.path.join(cli.REPO, "docs", "sources", "service-catalog.tsv")
CATALOG_JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "service_catalog.json")
SERVICES_JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "reading_services.json")
COLUMNS = ("line", "citation", "day", "service", "part", "hour", "rubric", "part_rubric",
           "basis", "rules", "correction", "repeat_of", "note", "item", "at")
CATALOG_COLUMNS = ("id", "kind", "hy", "en", "book", "note")
FIRST_YEAR, LAST_YEAR = 1924, 2532

# --------------------------------------------------------------------------- the book

# The scans put two leaves out of the book's order: Ascension's (scan pages 502-503) comes
# before the week after it (498-500), and Pentecost's (496-497) after it. The text runs on
# from p503.064 «Համբար-» to p498.001 «ձէք» and from p497.064 «Աղօթք հանդերձ» to
# p504.001 «ծունր». scan page -> the place it has in the book.
BOOK_PLACE = {496: 502, 497: 503, 502: 496, 503: 497}


def _place(line: str) -> tuple[int, int]:
    page = int(line[1:4])
    return BOOK_PLACE.get(page, page), int(line[5:8])


def load(path: str | None = None) -> PrintText:
    """The book text in the book's order."""
    with open(bookwide_path(path), encoding="utf-8") as f:
        lines = [raw for raw in f if re.match(r"p\d{3}\.\d{3}\t", raw)]
    return from_lines(sorted(lines, key=lambda raw: _place(raw[:8])))


# --------------------------------------------------------------------------- the rules

_W = r"Ա-Ֆա-ֆև"
_SERVICE_WORDS = (
    ("midday", rf"(?<![{_W}])[Ճճ]աշու(?:ն)?(?![{_W}])"),
    ("morning", rf"(?<![{_W}])[Յյ]?[Աա]ռաւօտ(?:ու|ուն|եան)?(?![{_W}])(?!ն?\s*է)(?!\s+սուրբ)"
                rf"|(?<![{_W}])[Աա]ռաւօ\.|(?<!Գործք )(?<![{_W}])առա\."),
    ("evening", rf"(?<![{_W}])[Յյ]?[Եե]րեկոյ(?:ին|ի|սն)(?![{_W}])"),
    ("night", rf"(?<![{_W}])(?:գիշերին|ԳԻՇԵՐԻՆ)(?![{_W}])"),
)
_MORNING_ITEMS = rf"(?<![{_W}])(?:[Աա]հ[.,]|Հարց|Մեծ\.|Մկք\.|Իւղաբերից\s+աւետ)"
_PARTS = (
    ("procession", rf"(?<![{_W}])թափօր(?![{_W}])"),
    ("requiem", rf"(?<![{_W}])ՃԻԹ(?![{_W}])"),
    ("dismissal", rf"(?<![{_W}])[Աա]րձակման\s+(?:[Սս]աղ|[Աա]ւետ)"),
    # Palm Sunday's Opening of the Doors: «եկեսցեն ՚ի գաւիթն՝ փակեալ ունելով զդուռն
    # եկեղեցւոյն» (p472.036-038), after the evening's Andastan; it holds the door Gospel
    # «՚ի բեմն կարդա» (p473.072-074).
    ("opening_of_the_doors", rf"(?<![{_W}])փակեալ\s+ունելով\s+զդուռն"),
)
_REQUIEM_END = rf"(?<![{_W}])[Հհ]ոգւոց"
# The Liturgy's Apostle and Alleluia. A day that prints them after morning-office items
# and no «Ճաշու» or «Առաւօտու» after them, outside a procession or Andastan, reads them at
# the Liturgy (p525.053, p549.042); where «Ճաշու»
# follows, they are the morning's (p516.021, whose Liturgy reads «Գիրք եւ Աւետարան
# առաւօտեանն է»).
_LITURGY = rf"(?<![{_W}])(?:Առաքեալն|Ալէ\.)"
_ANDASTAN = r"տեառնագը?րեսցեն\s+զանդաստան"
# A psalm, but not the Alleluia's («Ալէ. սաղ.») or the Mesedi's («Մեսեդի, Սաղ.»).
_PSALM = (rf"(?<!Ալէ\. )(?<!Ալէ )(?<!Մեսեդի, )(?<!Մեսեղի, )(?<![{_W}])[Սս]աղ(?:մոս)?"
          rf"(?![{_W}])")
_DAY = (r"(?:Կիւրակէ|կիւրակէ|Երկուշաբաթ|երկուշաբաթ|Երեքշաբաթ|երեքշաբաթ|Չորեքշաբաթ"
        r"|չորեքշաբաթ|Հինգշաբաթ|հինգշաբաթ|Ուրբաթ|ուրբաթ|Շաբաթ|շաբաթ)")
_ORDINAL = r"(?:Առաջին|[Ա-Ֆ][ա-ֆ]*որդ)"
_DAY_HEAD = r"(?:Կիւրակէ|Երկուշաբաթ|Երեքշաբաթ|Չորեքշաբաթ|Հինգշաբաթ|Ուրբաթ|Շաբաթ)"
# A heading: a capitalized weekday (or its «-ի» form, «Երկուշաբաթի.»), a canon's title or
# an ordinal day, at the start of a line. Not «Կանոնագլուխ», and not a weekday in a list
# («Ուրբաթին, կամ ՚ի Շաբաթին»).
_HEADING = re.compile(rf"\*?(?:Աւագ\s+|Նոր\s+)?(?:{_DAY_HEAD}ի?(?![{_W}])"
                      rf"|(?:Կանոն|ԿԱՆՈՆ)(?![{_W}])"
                      rf"|{_ORDINAL}\s+(?:աւուրն?|օրն?|տօն|{_DAY}ի?)(?![{_W}])"
                      rf"|[ՅԻ][ա-ֆ]*(?:որդ|առաջն)ում\s+աւուր"
                      rf"|Ապա\s+(?:սրբ|տօն)|Նախ՝\s+Տօն|Զկնի\s+ութօրէից)")

# Gatherings the book times or names: line -> (service, hour). The event is at the start
# of the line, and holds until the next service word.
STARTS: dict[str, tuple[str, int | None]] = {
    "p458.001": ("blessing_of_water", None),         # «զկնի պատարագին՝ երթիցեն ՚ի ջուրն»
    "p472.004": ("evening", 9),                      # Palm Sunday (decided 2026-12-16)
    "p474.087": ("absolution_of_penitents", 3),
    "p475.086": ("midday", 6),                       # Great Thursday's Midday, sixth hour
    "p476.040": ("washing_of_feet", 10),
    "p478.037": ("crucifixion", 6),
    "p479.031": ("burial", 10),
    "p480.012": ("lamplighting", 9),
    "p480.084": ("prefeast", None),                  # «զկնի արձակման պատարագին ... նախատօնակ»
    "p484.052": ("evening", 10),
    "p504.007": ("evening", 10),
    "p508.073": ("evening", 10),
    "p515.049": ("evening", 10),
    "p523.050": ("blessing_of_grapes", None),        # «զկնի պատարագին ... օրհնութեան խաղողոյ»
    "p524.007": ("evening", 10),
    "p531.051": ("elevation_of_the_cross", 9),       # «յառաջ քան զերեկոյին ժամն», p531.057
    "p550.022": ("lamplighting", 9),
    "p550.084": ("prefeast", None),
}

# Lines that open a printed day although no heading word starts them, and heading-shaped
# lines that open none: line -> what it opens.
DAY_STARTS: dict[str, str] = {
    "p462.038": "«Իսկ յԱռաջաւորի բարեկենդանի կիւրակէին»",
    "p463.010": "the night of Feb 14 («Եւ ՚ի գիշերին՝ որ է ՚ի փետրուարի 14»)",
    "p466.016": "«Ի Բուն բարեկենդանի կիւրակէին»",
    "p494.004": "«Վեցերրորդ Կիւրակէ» (sic)",
    "p519.050": "«Իսկ ՚ի բարեկենդանի շաբաթ օրն»",
    "p519.065": "«1 Կիւրակէին՝ որ է բարեկենդան»",
    "p527.053": "«Իսկ ՚ի բարեկենդանի կիւրակէին»",
    "p539.060": "«Ե օթներորդ Կիւրակէ» (the OCR's space)",
    "p543.010": "«Իսկ Տօն Ընծայման»",
    "p545.082": "«Իսկ տօն Յղութեան»",
    "p549.025": "«Իսկ ՚ի կիւրակէին»",
    "p549.059": "«Իսկ ՚ի յՈւրբաթի աւուրն»",
    "p549.065": "«Ի պահոց Շաբաթ օրն»",
    "p549.080": "«Ի Կիւրակէն, որ ՚ի մէջ Յայտնութեան պահոցն»",
}
NOT_DAY_STARTS: dict[str, str] = {}

# Service words that start no service, being in a note about the season: line -> why.
NOT_RUBRICS: dict[str, str] = {
    "p480.037": "the incipit of Exodus 13.24, «Եւ եղեւ յառաւօտու»",
    "p550.052": "the incipit of Exodus 14.24, «Եւ եղեւ յառաւօտու»",
    "p498.009": "«առաւօտեան և երեկոյին առաջին սաղմոսն այս է»: which psalm, until Pentecost",
}

# Printed citations that are no reading: line -> why.
NOT_READINGS = {
    "p642.023": "the preface's example of how citations are shortened",
}

# Served citations read on a printed line under another reading: citation -> lines.
ALIASES: dict[str, tuple[str, ...]] = {
    "Song of Solomon 3.1-4": ("p509.024-025",),      # Nune and Mane, kept beside the print's
    "1 Samuel 25.1": ("p518.016-017",),              # IR-21: the run's second excerpt
}

# Served citations the print does not give on their day, kept there by an inferred rule and
# read beside an alias's line (ALIASES): citation -> the rule. Their items cite the rubric and
# the day's heading, not the alias's line, which prints another reading (#81).
KEPT = {
    # Inferred rule IR-33: the source's Song of Solomon 3.1-4 for the virgins Nune and Mane,
    # whose print reads only «Ը. 14 … վ. 24» (p509.024-025); the keep-readings rule.
    "Song of Solomon 3.1-4": "IR-33",
}

# Rubrics that have a service read again what is printed elsewhere: (rubric line, lines read
# again, service, part, hour, what the rubric says).
REREADS: list[tuple[str, tuple[str, ...], str, str, int | None, str]] = [
    ("p463.051", ("p462.071-072", "p462.073", "p462.075", "p462.076-077", "p462.078-079",
                  "p462.081-082"), "morning", "", None,
     "«ընթեռնուցուն զերեկոյեան գիրքն եւ զաւետարանն»: the evening's Book and Gospel"),
    ("p487.006", ("p486.073-074", "p486.075-076", "p486.077-078", "p486.079", "p486.080-081",
                  "p486.082-083", "p486.085"), "midday", "", None,
     "«Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է»"),
    ("p503.053", ("p503.020-021", "p503.022-023", "p503.024", "p503.026-027", "p503.030-031"),
     "evening", "blessing_of_the_fields", None,
     "«Ընթեռնուցուն զառաւօտեան գիրքն եւ զաւետարանսն, եւ տեառնագրեսցեն զանդաստանն»: "
     "the morning's Andastan readings"),
    ("p508.071", ("p508.050-051", "p508.052-053", "p508.053-054", "p508.056"), "midday", "",
     None, "«Սաղ. եւ Գիրք եւ Աւետարանն առաւօտեանն է»"),
    ("p508.078", ("p508.050-051", "p508.052-053", "p508.053-054"), "evening",
     "blessing_of_the_fields", 10, "«Ընթեռնուցուն զառաւօտեան գիրքն»"),
    ("p515.050", ("p515.022-023", "p515.024-025", "p515.026-027"), "evening", "", 10,
     "«սկսանիցին կարգաւ զառաւօտեան սաղմոս եւ զգիրքն ընթեռնուլ»"),
    ("p516.041", ("p516.028-029", "p516.030-031", "p516.032-033", "p516.034-035"), "midday",
     "", None, "«Գիրք եւ Աւետարան առաւօտեանն է»"),
    ("p516.066", ("p516.054", "p516.055-056", "p516.057-058", "p516.060"), "midday", "", None,
     "«Սաղմոս, Գիրք եւ Աւետարան առաւօտեանն է»"),
    ("p523.044", ("p523.019-020", "p523.022-023", "p523.024-025"), "midday", "", None,
     "«Սաղմոս եւ գիրք առաւօտեանն է»"),
    ("p524.010", ("p523.019-020", "p523.022-023", "p523.024-025"), "evening", "", 10,
     "«Գիրք առաւօտեանն է»"),
    ("p536.006", ("p535.081", "p535.082-083", "p535.084-085", "p535.086-087"), "midday", "",
     None, "«Սաղ. գիրք եւ աւետարան առաւօտեանքն են»"),
    ("p539.078", ("p539.065-066", "p539.067-068", "p539.068-069", "p539.071-072"), "midday",
     "", None, "«Սաղմոս, գիրք, եւ աւետարան առաւօտեանքն են»"),
]

# Decisions for single lines: line -> {column: value}, with "note" saying why.
DECIDED: dict[str, dict] = {}

# Printed days that print another day's readings for their own observance: day line -> the
# observance ids it is printed for. ``pair_day`` pairs such a day only with a kind of day
# carrying one of its ids, and prefers it to one holding as many of the day's readings (its
# twin) for that kind, so each proper cites its own rows. Without this the twin printed
# first in the book took both.
OWN_DAYS: dict[str, frozenset[str]] = {
    # «Երկրորդ տօն՝ Սրբոյն Ստեփանոսի նախավկային» (p548.048-049): the Midday pair of the
    # Nativity's second day, p458.071-077
    "p548.048": frozenset({"stephen_the_proto_deacon"}),
    # «Հինգշաբաթ. Սրբոյն Երեմիայի մարգարէին» (p525.034-035): the seventh day of
    # Pentecost's Midday, p506.026-036
    "p525.034": frozenset({"jeremiah_the_prophet"}),
    # «Շաբաթ. Սրբոց երկոտասան վարդապետացն» (p539.034-043): Athanasius and Cyril's,
    # p461.074-082
    "p539.034": frozenset({"twelve_holy_doctors_of_church"}),
    # «Շաբաթ. Սրբոցն՝ Գրիգորի սքանչելագործին, Նիկողայոսի հայրապետին, եւ Միւռոնայ
    # եպիսկոպոսին» (p544.001-003): the hierarchs Barlaam, Anthimus and Irenaeus',
    # p535.039-047
    "p544.001": frozenset({"gregory_the_wonderworker", "gregory_and_nicholas_wonderworkers"}),
}

# The rubrics of REREADS that name the psalm too («Սաղմոս եւ Գիրք եւ Աւետարան՝
# առաւօտեանն է»): rubric line -> the service whose psalm is sung again. The psalm is the
# psalm (not a Մեսեդի) that service sings before the first reading the rubric reads again.
PSALM_REREADS: dict[str, str] = {
    "p487.006": "morning",      # «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» (p487.005-006)
    "p508.071": "morning",      # «Սաղ. եւ Գիրք եւ Աւետարանն առաւօտեանն է» (p508.070-071)
    "p515.050": "morning",      # «զառաւօտեան սաղմոս եւ զգիրքն ընթեռնուլ» (p515.050-051)
    "p516.066": "morning",      # «Սաղմոս, Գիրք եւ Աւետարան առաւօտեանն է» (p516.065-066)
    "p523.044": "morning",      # «Սաղմոս եւ գիրք առաւօտեանն է» (p523.043-044)
    "p536.006": "morning",      # «Սաղ. գիրք եւ աւետարան առաւօտեանքն են» (p536.005-006)
    "p539.078": "morning",      # «Սաղմոս, գիրք, եւ աւետարան առաւօտեանքն են» (p539.077-078)
}

# «Մինչեւ ցՀամբարձումն շաբաթ երեկոյեան սաղմոսքն սոքա են» (p486.043-044): until the
# Ascension, a Saturday's evening psalms are those of the Saturday of p486.014, its first
# psalm (p486.041-042) before the evening's first reading and the dismissal's (p486.050-051)
# before its last. The Saturdays to the Ascension print no evening psalm of their own.
CARRIED_RUBRIC = "p486.043-044"
CARRIED_PSALMS = (("p486.041-042", "first"), ("p486.050-051", "last"))
CARRIED_DAYS = ("p489.003", "p490.059", "p492.013", "p493.079")

# Inferred rule IR-16 (docs/sources/inferred-rules.md#ir-16): when the Annunciation (its
# printed day IR16_FEAST_DAY) falls on one of the five days of p487.009-017, its readings are
# read ONCE, at the start of the day's first office. The print reads them "before the
# Blessing ... and then begin the day's own" (p487.012-017) and says nothing of the feast's
# Midday, which on its own day reads the morning's readings again (the p487.006 re-read
# rows); both 2023 Օրացոյցs read the seven in Great Friday's night office (Etchmiadzin at its
# opening, Antelias after the canon head) and give its Midday to the Crucifixion alone. The first office is the night office where the
# print opens the day with one, the morning otherwise:
#   Palm Sunday      night    «Ի գիշերին հսկումն է» (p471.041-042), its Blessing in the
#                             vigil (p471.045-046); the morning at p471.053
#   Great Thursday   morning  no night office printed: the day opens on its morning
#                             (p474.076-077)
#   Great Friday     night    «՚ի գիշերին հսկումն է» (p477.004); the morning at p477.089
#   Great Saturday   night    «Ի գիշերին» (p479.078), its Blessing in the night
#                             («յառաջ քան զՕրհնութիւնն», p479.080-081); the morning at p479.085
#   Easter           night    «Ի ԳԻՇԵՐԻՆ հսկումն է» (p483.003-004). This register serves
#                             the vigil's own readings as the morning (p483.008), so the
#                             night holds the feast alone.
# In the night the feast's readings come before the night's own (they are listed first). A
# reading the rule moves out of the service its own row gives it has basis "inferred".
IR16_FEAST_DAY = "p486.055"
IR16_FEAST = "annunciation_to_the_virgin"
IR16_FIRST_OFFICE = {
    "palm_sunday": "night",
    "great_thursday": "morning",
    "great_friday": "night",
    "great_saturday": "night",
    "resurrection_of_our_lord": "night",
}
# The days whose kind of day drops the feast's Midday re-read rows (p487.006) by IR-16: the
# five above. The Fifty Days drop them by the print (FIFTY_DAYS, below), not by this rule.
IR16_MIDDAY_DROPPED = frozenset(IR16_FIRST_OFFICE)
IR16_MIDDAY_RUBRIC = "p487.006"


def ir16(ids, paired: list, extras: list) -> tuple[list, list]:
    """``(paired, extras)`` of ``Register.pair_day`` with IR-16 applied to a kind of day
    with ``ids``; unchanged on any other."""
    ids = set(ids)
    if IR16_FEAST not in ids:
        return paired, extras
    if ids & IR16_MIDDAY_DROPPED:
        extras = [x for x in extras
                  if not (x[0].reread and x[0].line == IR16_MIDDAY_RUBRIC)]
    first = next((IR16_FIRST_OFFICE[i] for i in sorted(ids) if i in IR16_FIRST_OFFICE),
                 None)
    if first is not None:
        paired = [replace(r, service=first, part="", hour=None, basis="inferred",
                          rubric="", part_rubric="", rules=_moved(r.rules, "IR-16"))
                  if r is not None and r.day == IR16_FEAST_DAY and r.service != first
                  else r for r in paired]
    return paired, extras


# Printed, not an inferred rule: when the Annunciation falls in the Fifty Days, «Իսկ ՚ի
# ճաշուն եւ յերեկոյին՝ սաղմոսք եւ գիրք եւ աւետարանք յարութեան են» (p487.037-038), "at
# Midday and in the evening the psalms, Books and Gospels are the Resurrection's". So the
# feast's Midday, which on its own day reads the morning's readings again (the p487.006
# re-read rows), is not read; the day's Midday is. The feast's seven stay in the morning,
# before the day's Gospel (p487.028-031), and on the Sunday of the World Church before the
# Andastan's Book and Gospel (p487.031-036). The ids: every day of the Fifty Days the
# Annunciation (Apr 7) can fall on, Easter+1 to Easter+16 (the World Church Sunday is +14).
FIFTY_DAYS = frozenset({
    "second_day_of_easter", "third_day_of_easter", "fourth_day_of_easter",
    "fifth_day_of_easter", "sixth_day_of_easter", "seventh_day_of_easter",
    "octave_of_easter_new", "ninth_day_of_eastertide", "tenth_day_of_eastertide",
    "eleventh_day_of_eastertide", "twelfth_day_of_eastertide",
    "thirteenth_day_of_eastertide", "fourteenth_day_of_eastertide",
    "third_sunday_of_eastertide", "sixteenth_day_of_eastertide",
    "seventeenth_day_of_eastertide",
})
FIFTY_DAYS_RUBRIC = "p487.037-038"


def fifty_days(ids, paired: list, extras: list) -> tuple[list, list]:
    """``(paired, extras)`` with the Annunciation's Midday re-read rows dropped where it falls
    in the Fifty Days (p487.037-038); unchanged on any other day."""
    ids = set(ids)
    if IR16_FEAST in ids and ids & FIFTY_DAYS:
        extras = [x for x in extras
                  if not (x[0].reread and x[0].line == IR16_MIDDAY_RUBRIC)]
    return paired, extras


# Printed, not an inferred rule: the Assumption's nine days repeat its first three days'
# patterns three times, «Եւ այսպէս երիցս անգամ կրկնեա զերիս պատկերս՝ որ լինի ինն օր»
# (p524.087-089), and say which of their items are "the ones set above": «Առաւօտու երգ,
# սաղմոս, աւետարան, ճաշու ժամամուտ, շարական, գիրք եւ աւետարան այնք են, որք ՚ի վերոյ
# դրեցան» (p524.090-093), "the morning song, psalm and Gospel, the Midday's entrance, hymn,
# Book and Gospel". The evenings have hymns only (p525.001-006). So the fourth and seventh
# days, which repeat the feast's day (p523.001), read its morning Gospel, Luke 1.26-38, at the
# morning office with no part, and its Midday's Book (the morning's three, p523.044) and
# Gospel, Luke 2.1-7, at the Midday, once. The rubric's morning names no Book and no
# Andastan, so the feast's morning Book and blessing of the fields (p523.019-029) are not
# read, nor its requiem, its blessing of grapes or its evening at the tenth hour
# (p524.007-018, whose Book is the morning's again, p524.010). That the list is complete
# (no Book in the morning) is how we read it: days 2 and 3 print no morning Book either
# (docs/sources/tonatsooyts-reading-services.md#the-assumptions-nine-days). The pairing
# gives these days the feast's printed day, so this drops its extras and places the
# readings by the rubric.
# Days 5 and 8, and 6 and 9, pair with the second and third days (p524.030, p524.060), which
# print only a morning Gospel and a Midday, so they need nothing here.
NINE_DAYS = frozenset({"fourth_day_of_assumption", "seventh_day_of_assumption"})
NINE_DAYS_FEAST_DAY = "p523.001"
NINE_DAYS_RUBRIC = "p524.087-093"
# The feast's printed lines these days read, by the rubric's service: the morning Gospel,
# and the Midday's Book (read as the morning's, p523.044) and Gospel.
NINE_DAYS_SERVICE = {"p523.026-027": "morning",
                     "p523.019-020": "midday", "p523.022-023": "midday",
                     "p523.024-025": "midday", "p523.045-047": "midday"}


# The rubric's "psalm" is the morning's, sung before the morning Gospel; the Midday's psalm
# is the morning's too, as the feast's Midday prints it («Սաղմոս եւ գիրք առաւօտեանն է»,
# p523.043-044), the reading NINE_DAYS_SERVICE gives its Book. The feast's psalm cue line ->
# [(service, at)]; its other psalms (the requiem's, the blessing of grapes') are not sung.
NINE_DAYS_PSALMS = {"p523.017-019": [("morning", "before p523.026-027"),
                                     ("midday", "before p523.019-020")]}


def nine_days_psalms(rows: list[dict]) -> list[dict]:
    """The Assumption's psalm rows as its fourth and seventh days sing them
    (``NINE_DAYS_PSALMS``)."""
    out = []
    for r in rows:
        if r["basis"] in ("reread", "carried") or r["line"] not in NINE_DAYS_PSALMS:
            continue
        # The morning sings the cue; the Midday sings it again by the feast's clause
        # «Սաղմոս եւ գիրք առաւօտեանն է» (p523.043-044): a reread of the morning's.
        out += [{**r, "service": svc, "part": "", "hour": "", "at": at,
                 "rubric": NINE_DAYS_RUBRIC, "part_rubric": "",
                 # in no part, so not on IR-15's bounds
                 "rules": " ".join(x for x in r["rules"].split() if x != "IR-15"),
                 **({"basis": "reread", "repeat_of": r["line"]} if svc == "midday" else {})}
                for svc, at in NINE_DAYS_PSALMS[r["line"]]]
    return out


def nine_days(ids, paired: list, extras: list) -> tuple[list, list]:
    """``(paired, extras)`` with the nine-day rubric (p524.087-093) applied to the
    Assumption's fourth and seventh days: the feast's morning Gospel at the morning office
    and its Midday's Book and Gospel at the Midday, each read once, with no part; unchanged
    on any other day."""
    if not set(ids) & NINE_DAYS:
        return paired, extras
    extras = [x for x in extras if x[0].day != NINE_DAYS_FEAST_DAY]
    out = []
    for r in paired:
        if r is not None and r.day == NINE_DAYS_FEAST_DAY:
            line = r.repeat_of if r.reread else r.line
            if line not in NINE_DAYS_SERVICE:
                raise ValueError(f"the nine-day rubric ({NINE_DAYS_RUBRIC}) does not repeat "
                                 f"{line} on {sorted(ids)}")
            r = replace(r, line=line, service=NINE_DAYS_SERVICE[line], part="", hour=None,
                        reread=False, repeat_of="", basis="rubric", rubric=NINE_DAYS_RUBRIC,
                        part_rubric="", rules=_moved(r.rules))
        out.append(r)
    return out, extras

# Inferred rule IR-17 (docs/sources/inferred-rules.md#ir-17): Palm Sunday serves John
# 12.44-50, which the print reads only on the Wednesday after Second Palm Sunday (p499.056).
# The Ճաշոց (Jerusalem, 1967) reads it at the Opening of the Doors, at the bema, where the
# print reads John 12.12-23 again (p473.072-074), and says the Տօնացոյցs put another Gospel
# there by mistake (Ճաշոց PDF p177.045-070). The print's rubric is kept: John 12.12-23 is
# read at the door, and John 12.44-50 after it, in the same service and part as the print's
# door Gospel, with basis "inferred".
IR17_DAY = "palm_sunday"
IR17_READING = "John 12.44-50"
IR17_DOOR_GOSPEL = "p473.072-073"


def ir17(ids, readings, paired: list, register: Register) -> list:
    """``paired`` with IR-17 applied to a kind of day with ``ids``; unchanged on any
    other."""
    if IR17_DAY not in ids or IR17_READING not in readings:
        return paired
    door = next(r for r in register.rows if r.line == IR17_DOOR_GOSPEL and not r.reread)
    # The reading still cites its own line, where the print gives it (p499.056).
    own = next(r.line for r in register.rows if r.citation == IR17_READING and not r.reread)
    return [replace(door, citation=c, repeat_of="", basis="inferred", correction="",
                    rules=tuple(dict.fromkeys((*door.rules, "IR-17"))), own=own)
            if c == IR17_READING and r is None else r for c, r in zip(readings, paired)]


# Inferred rule IR-26 (docs/sources/inferred-rules.md#ir-26): on the days inferred rule IR-18
# reads a feast of the Mother of God alone (the Birth of the Virgin, the Presentation of the
# Virgin or the Conception on a Saturday; the Conception on a Monday, Tuesday or Thursday),
# the Midday reads the feast's readings again, all of them ("Book" includes the Epistle:
# docs/sources/tonatsooyts-reading-services.md). The canons' Midday rubric reads "the day's
# Book" («Եւ ապա զաւուր գիրքն կարդա», p527.086, p546.017; «Սաղմոս, գիրք եւ աւետարան, ըստ
# աւուր պատշաճին», p543.040-041), and IR-18 decides there is none on these days; the
# Ճաշոց reads the morning's Book and Gospel there (Ճաշոց PDF p655.071-072, p746.082-083,
# p770.049-051), and the Օրացոյցներ cite the feast's readings at the Liturgy. A day is one
# of IR-18's where every reading it serves is paired with the feast's printed day. The
# repeats are extras after the day's last reading: ``line`` the canon's Midday rubric,
# ``of`` the reading's own row, basis "inferred". The feast's rows name the rule in their
# note. observance id -> (the feast's printed day, its canon's Midday rubric line, IR-18's
# days for it, as the note names them).
IR26_FEASTS = {
    "feast_of_the_birth_of_st_mary": ("p527.062", "p527.086", "Sep 8 is a Saturday"),
    "presentation_of_the_holy_mother": ("p543.010", "p543.040", "Nov 21 is a Saturday"),
    "feast_of_the_conception_of_st_mary": (
        "p545.082", "p546.017", "Dec 9 is a Monday, Tuesday, Thursday or Saturday"),
}


def ir26(ids, readings, paired: list, extras: list) -> tuple[list, list]:
    """``(paired, extras)`` with IR-26 applied to a kind of day with ``ids`` that reads
    ``readings``: where one of ``IR26_FEASTS`` is read alone, its readings read again at the
    Midday; unchanged on any other day."""
    feast = [f for f in IR26_FEASTS if f in ids]
    if not feast:
        return paired, extras
    day, rubric, _ = IR26_FEASTS[feast[0]]
    if not paired or any(r is None or r.day != day for r in paired):
        return paired, extras                  # the feast is not read alone
    if any(r.service != "morning" for r in paired):
        raise ValueError(f"IR-26: the feast {feast[0]} is not read at the morning office on "
                         f"{sorted(ids)}")
    last = len(readings) - 1
    again = [(replace(r, line=rubric, service="midday", part="", hour=None, reread=True,
                      repeat_of=r.line, basis="inferred", rubric=rubric, part_rubric="",
                      rules=_moved(r.rules, "IR-26"), correction=""), c, last)
             for c, r in zip(readings, paired)]
    return paired, extras + again


def after_pairing(ids, readings, paired: list, extras: list,
                  register: Register) -> tuple[list, list]:
    """``Register.pair_day``'s ``(paired, extras)`` for a kind of day with ``ids`` that reads
    ``readings``, with the rules applied after the pairing: ``ir16``, ``fifty_days``,
    ``nine_days``, ``ir17`` and ``ir26``."""
    paired, extras = nine_days(ids, *fifty_days(ids, *ir16(ids, paired, extras)))
    paired = ir17(ids, readings, paired, register)
    return ir26(ids, readings, paired, extras)


# Inferred rule IR-20 (docs/sources/inferred-rules.md#ir-20): Palm Sunday's two Song of
# Songs readings are served as the Ճաշոց's excerpts (print-alignment.tsv), not as the
# printed spans: the morning's «Բ. 8 … վ. Զ. 11», which the print marks as gathered
# «աստուստ և անտուստ» without naming the pieces (p471.058-061, Ճաշոց PDF p167.013-054),
# and the Midday's «Ա. 1 … վ. Բ. 3», a plain span (p471.085-087, Ճաշոց PDF p170.024-055).
# It decides the reading, not its service; the rows' notes name it.
IR20_CENTOS = frozenset({"p471.058-059", "p471.086-087"})

# Inferred rule IR-21 (docs/sources/inferred-rules.md#ir-21): the Holy Forefathers' Genesis
# «Դ. 1 … վ. Ծ. 26», which the print marks as excerpted without naming the pieces
# (p518.008-010), and 1 Samuel «ԺԵ. 34 … վ. ԺԶ. 13», which the print gives as one run with no
# such note (p518.016-017), are served as the Ճաշոց's excerpts, one entry each: 1 Samuel's
# are 15:34-35 and 25:1, which no line prints. It decides the reading, not its service; the
# rows' notes name it.
IR21_EXCERPTS = frozenset({"p518.008-009", "p518.016-017"})


# The Andastan rows whose part the print itself places, so IR-15 decides nothing there: the
# New Sunday evening's «ելցեն խաչիւ եւ աւետարանաւ յանդաստան», then Psalm 4 and the
# Gospel (p487.072-077), and the Sunday of the World Church, whose Andastan readings the
# Annunciation's canon names, «զգիրք եւ զաւետարանն անդաստանին կարդա» (p487.033-035), after
# the procession's psalm (p489.025-037).
ANDASTAN_PRINTED = frozenset({"p487.076-077", "p489.029-030", "p489.031-032",
                              "p489.033-034", "p489.036-037"})


# The days of IR-16, as its notes name them.
IR16_DAY_NAMES = {"palm_sunday": "Palm Sunday", "great_thursday": "Great Thursday",
                  "great_friday": "Great Friday", "great_saturday": "Great Saturday",
                  "resurrection_of_our_lord": "Easter"}


# The rules a row's note names that only some of its days rest on: the passes above give
# them to the entries they move or add (``ir16``, ``ir17``, ``ir26``), not the row itself.
PASS_RULES = frozenset({"IR-16", "IR-17", "IR-26"})


def served_rules(cell: str) -> tuple[str, ...]:
    """The inferred rules every item of a register row rests on: its ``rules`` cell but
    ``PASS_RULES``."""
    return tuple(r for r in cell.split() if r not in PASS_RULES)


# The rules that decide only a row's service or part: IR-13 (the morning, by its items),
# IR-14 (the Midday, by default) and IR-15 (the Andastan's bounds).
SERVICE_RULES = frozenset({"IR-13", "IR-14", "IR-15"})


def _moved(rules: tuple[str, ...], *added: str) -> tuple[str, ...]:
    """A row's ``rules`` once a pass gives it another service, or reads it again in
    another, with no part, with ``added``. The row's own service and part are not the
    item's, so the rules that set them are not its: ``ir16``'s first office, ``nine_days``'
    rubric and ``ir26``'s Midday set the service (IR-26 reads all the feast's readings
    again, whatever service the row gives them)."""
    return tuple(dict.fromkeys((*(r for r in rules if r not in SERVICE_RULES), *added)))


def item_lines(own: str, rubric: str, part_rubric: str, part: str, day: str) -> list[str]:
    """An item's ``lines`` (#81): the line that prints the reading, the rubric that sets
    its service (or reads it again) and its part's, and the heading of its printed day, in
    that order, each once."""
    return list(dict.fromkeys(c for c in (own, rubric, part_rubric if part else "", day)
                              if c))


def row_lines(row: Row, citation: str | None = None) -> list[str]:
    """``item_lines`` of a register row as paired: a repeat cites the line it reads again.
    A citation ``KEPT`` on the row of its alias (``citation`` the served one) cites the
    rubric and the day's heading only: the row's line prints another reading."""
    own = row.repeat_of if row.reread else (row.own or row.line)
    if not row.reread and (citation or row.citation) in KEPT:
        own = ""
    return item_lines(own, row.rubric, row.part_rubric, row.part, row.day)


def row_rules(row: Row, citation: str | None = None) -> list[str]:
    """A register row's ``rules`` as paired: a citation ``KEPT`` on it adds its rule."""
    kept = KEPT.get(citation or row.citation) if not row.reread else None
    return list(dict.fromkeys((*row.rules, *((kept,) if kept else ()))))


def _either(names: list[str]) -> str:
    return ", ".join(names[:-1]) + " or " + names[-1]


def inferred_rules(row: dict, part_by_ir15: bool = False) -> list[tuple[str, str]]:
    """The inferred rules (``docs/sources/inferred-rules.md``) a register row's service or
    part rests on, each with what it decides for the row (IR-26: that it is read again,
    at Midday), and IR-20 and IR-21, which decide the reading itself (its excerpts), not
    its service. The row's note names them.
    ``part_by_ir15``: the row is a reading of a part (a procession, a requiem) that the
    draft's ``andastan`` event leaves in that part (``Assigned.part_by_ir15``)."""
    out = []
    reread = row["basis"] == "reread"
    if row["basis"] == "office_items":
        out.append(("IR-13", "the service"))
    elif row["basis"] == "default":
        out.append(("IR-14", "the service"))
    if row["part"] == "blessing_of_the_fields" and row["line"] not in ANDASTAN_PRINTED:
        out.append(("IR-15", "the part"))
    elif part_by_ir15:
        out.append(("IR-15", f"the part (the {row['part'].replace('_', ' ')}'s, not the "
                             "Andastan's)"))
    if row["day"] == IR16_FEAST_DAY and not reread:
        night = [IR16_DAY_NAMES[d] for d, o in IR16_FIRST_OFFICE.items() if o == "night"]
        out.append(("IR-16", f"the service is night when Apr 7 is {_either(night)}"))
    elif row["day"] == IR16_FEAST_DAY and row["line"] == IR16_MIDDAY_RUBRIC:
        days = [IR16_DAY_NAMES[d] for d in IR16_FIRST_OFFICE if d in IR16_MIDDAY_DROPPED]
        out.append(("IR-16", f"not read when Apr 7 is {_either(days)}"))
    if row["line"] == IR17_DOOR_GOSPEL and not reread:
        out.append(("IR-17", "Palm Sunday's John 12.44-50 is read after it, in its service "
                             "and part"))
    ir26 = {day: when for day, _, when in IR26_FEASTS.values()}
    if row["day"] in ir26 and not reread:
        out.append(("IR-26", f"read again at Midday when {ir26[row['day']]}"))
    if row["line"] in IR20_CENTOS and not reread:
        out.append(("IR-20", "the reading, served as the Ճաշոց's excerpts, not the service"))
    if row["line"] in IR21_EXCERPTS and not reread:
        out.append(("IR-21", "the reading, served as the Ճաշոց's excerpts, one entry each, not "
                             "the service"))
    return out


# Readings a day serves that its printed days do not hold, left with no service:
# (observance id, served citation) -> why. The pairing finds them (a lone reading paired
# with another observance's printed day, ``Register.pair_day``); ``paired_days`` raises
# unless this states exactly those.
# None in 1924-2532 since IR-17.
DECLINED: dict[tuple[str, str], str] = {}


@dataclass(frozen=True)
class Event:
    offset: int
    kind: str           # service, part, andastan, psalm, requiem_end, items or heading
    value: str          # the service or part id, else ""
    line: str
    hour: int | None = None


def events(pt: PrintText) -> list[Event]:
    """The rubric events of the text, in order."""
    out = []

    def find(kind, pattern, value=""):
        out.extend(Event(m.start(), kind, value, pt.line_at(m.start()))
                   for m in re.finditer(pattern, pt.text))
    for svc, pat in _SERVICE_WORDS:
        find("service", pat, svc)
    # A stated start covers its line: «Իսկ յերեկոյին ՚ի տասներորդ ժամուն … Ոտնալուային».
    out = [e for e in out if e.line not in NOT_RUBRICS and e.line not in STARTS]
    for part, pat in _PARTS:
        find("part", pat, part)
    find("items", _MORNING_ITEMS)
    find("andastan", _ANDASTAN)
    find("liturgy", _LITURGY)
    find("psalm", _PSALM)
    find("requiem_end", _REQUIEM_END)
    for i, lid in enumerate(pt.line_ids):
        s = pt.starts[i]
        if lid in STARTS:
            svc, hour = STARTS[lid]
            out.append(Event(s, "service", svc, lid, hour))
        if (_HEADING.match(pt.text, s) and lid not in NOT_DAY_STARTS) or lid in DAY_STARTS:
            out.append(Event(s, "heading", "", lid))
    # At one offset: a heading first, then a stated start, then the rest.
    return sorted(out, key=lambda e: (e.offset, e.kind != "heading",
                                      not (e.kind == "service" and e.line in STARTS)))


@dataclass
class Assigned:
    service: str
    part: str
    hour: int | None
    rubric: str         # the line that sets the service and hour ("" for a default)
    day: str
    basis: str          # rubric, office_items or default: what sets the service
    part_rubric: str = ""   # the line that sets the part
    # A reading of an open part (a procession, a requiem) printed before the last psalm
    # before the signing of the fields, or with no psalm after the part opens: IR-15 keeps
    # it that part's, not the Andastan's.
    part_by_ir15: bool = False


class _State:
    def __init__(self):
        self.day = ""
        self.clear()

    def clear(self, day_ends: bool = False):
        if day_ends and getattr(self, "liturgy", False):
            for a in self.by_items:
                if not a.part:
                    a.service, a.rubric, a.basis = "midday", "", "default"
        self.service = self.rubric = self.items = ""
        self.hour = None
        self.liturgy, self.by_items = False, []
        self.clear_part()

    def clear_part(self):
        self.part = self.part_line = ""
        self.psalm_at = None
        self.since_psalm: list[Assigned] = []
        self.in_part: list[Assigned] = []

    def reading(self) -> Assigned:
        if self.service:
            a = Assigned(self.service, self.part, self.hour, self.rubric, self.day, "rubric",
                         self.part_line)
        elif self.items:
            a = Assigned("morning", self.part, None, self.items, self.day, "office_items",
                         self.part_line)
            self.by_items.append(a)
        else:
            a = Assigned("midday", self.part, None, "", self.day, "default", self.part_line)
        if self.psalm_at is not None:
            self.since_psalm.append(a)
        if self.part:
            self.in_part.append(a)
        return a

    def event(self, e: Event) -> None:
        k = e.kind
        if k == "heading":
            self.clear(day_ends=True)
            self.day = e.line
        elif k == "service":
            if self.service == "lamplighting" and e.value == "midday":
                return
            self.clear(day_ends=e.value not in ("midday", "morning"))
            self.service, self.rubric, self.hour = e.value, e.line, e.hour
        elif k == "items":
            if self.service in ("evening", "night"):
                self.clear()
            self.items = self.items or e.line
        elif k == "part":
            self.clear_part()
            self.part, self.part_line = e.value, e.line
        elif k == "requiem_end":
            if self.part == "requiem":
                self.clear_part()
        elif k == "psalm":
            self.psalm_at, self.since_psalm = e.offset, []
        elif k == "liturgy":
            self.liturgy = not self.service
        elif k == "end":
            self.clear(day_ends=True)
        elif k == "andastan":
            andastan = {id(a) for a in self.since_psalm}
            for a in self.in_part:
                if id(a) not in andastan:
                    a.part_by_ir15 = True
            for a in self.since_psalm:
                a.part, a.part_rubric = "blessing_of_the_fields", e.line
            self.clear_part()


def assign(evs: list[Event], offsets: list[int]) -> list[Assigned]:
    """The service, part, hour, rubric and day the rules give a reading at each offset."""
    order = sorted(range(len(offsets)), key=lambda i: offsets[i])
    out: dict[int, Assigned] = {}
    state, qi = _State(), 0
    for e in evs + [Event(10 ** 12, "end", "", "")]:
        while qi < len(order) and offsets[order[qi]] < e.offset:
            out[order[qi]] = state.reading()
            qi += 1
        state.event(e)
    return [out[i] for i in range(len(offsets))]


# --------------------------------------------------------------------------- the draft

def _ordinal(line: str) -> int:
    """A line's place in the book."""
    page, n = _place(line)
    return page * 100 + n


def _start(cell: str) -> str:
    return serve._span(cell)[0]


def printed_rows() -> dict[str, dict]:
    """``print-citations.tsv``'s rows with a printed line, the first row per line."""
    rows: dict[str, dict] = {}
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["line"] and r["line"] not in NOT_READINGS:
                rows.setdefault(r["line"], r)
    return rows


def as_read(cell: str, row: dict) -> str:
    """A printed line's reading, served-headed, a misprint read as meant."""
    start = _start(cell)
    return served_citation(MISPRINTS[start][1] if start in MISPRINTS else row["citation"])


def _hour(h: int | None) -> str:
    return "" if h is None else str(h)


def _offset(pt: PrintText, cell: str, row: dict | None) -> int:
    """Where a printed reading starts in the text: its printed book name, on its line or
    the line before («Յերեկոյին առաջին աւետարան Մատթ.» / «Դ. 12.»), so that a rubric
    earlier on its own line («Արձակման աւետարան Մարկ. Ա. 14») governs it. The line's
    start where the name is not found."""
    i = pt.line_ids.index(_start(cell))
    start = pt.starts[i]
    book = (row or {}).get("book_printed", "").rstrip(".")
    chapter = re.match(r"[Ա-Ֆ]*", (row or {}).get("from_printed", "")).group()
    if not book or not chapter:
        return start
    end = pt.starts[i + 1] if i + 1 < len(pt.starts) else len(pt.text)
    # The book's name, then (perhaps across the line break) the reading's chapter, which
    # stands on the reading's own line.
    pattern = re.compile(rf"{re.escape(book)}\.*[\s-]*{re.escape(chapter)}(?![{_W}])")
    found = [m for m in pattern.finditer(pt.text, pt.starts[i - 1] if i else 0, end)
             if m.end() > start]
    return found[-1].start() if found else start


def draft(pt: PrintText | None = None) -> list[dict]:
    """The register as the rules and the decisions give it."""
    pt = pt or load()
    printed = printed_rows()
    cells = list(printed)
    citation = {c: as_read(c, printed[c]) for c in printed}
    rereads = [(rubric, line, svc, part, hour, note)
               for rubric, lines, svc, part, hour, note in REREADS for line in lines]
    evs = events(pt)
    got = assign(evs, [_offset(pt, c, printed.get(c)) for c in cells]
                 + [pt.start_of(r[0]) for r in rereads])
    rows = []
    kept = {c for c, a in zip(cells, got) if a.part_by_ir15}
    for c, a in zip(cells, got):
        rows.append({"line": c, "citation": citation[c], "day": a.day, "service": a.service,
                     "part": a.part, "hour": _hour(a.hour), "rubric": a.rubric,
                     "part_rubric": a.part_rubric if a.part else "", "basis": a.basis,
                     "repeat_of": "", "note": ""})
    by_line = {r["line"]: r for r in rows}
    for line, d in DECIDED.items():
        by_line[line].update(d)
        by_line[line]["basis"] = "decided"
    # A reading printed twice in one day: the second is a repeat of the first.
    seen: dict[tuple[str, str], str] = {}
    for r in sorted(rows, key=lambda r: _ordinal(_start(r["line"]))):
        key = (r["day"], r["citation"])
        if key in seen:
            r["repeat_of"] = seen[key]
        else:
            seen[key] = r["line"]
    for (rubric, line, svc, part, hour, note), a in zip(rereads, got[len(cells):]):
        rows.append({"line": rubric, "citation": by_line[line]["citation"], "day": a.day,
                     "service": svc, "part": part, "hour": _hour(hour), "rubric": rubric,
                     "part_rubric": rubric if part else "", "basis": "reread",
                     "repeat_of": line, "note": note})
    fixed = corrections.corrections()
    for r in rows:
        irs = inferred_rules(r, r["line"] in kept)
        r["note"] = "; ".join(([r["note"]] if r["note"] else [])
                              + [f"inferred rule {ir}: {what}" for ir, what in irs])
        r["rules"] = " ".join(dict.fromkeys(ir for ir, _ in irs))
        r["correction"] = ("" if r["basis"] == "reread"
                           else corrections.cell(fixed, r["line"], r["citation"]))
        r["item"] = r["at"] = ""
    offsets = {c: _offset(pt, c, printed.get(c)) for c in cells}
    rows += psalm_rows(pt, evs, rows, offsets)
    return sorted(rows, key=lambda r: (_ordinal(_start(r["line"])), r["basis"] in
                                       ("reread", "carried"),
                                       _ordinal(_start(r["repeat_of"])) if r["repeat_of"]
                                       else 0, r["item"] == "psalm"))


def _cue_offset(pt: PrintText, line: str, cue: str) -> int:
    """Where a psalm cue of ``psalm-cues.tsv`` starts in the text: its printed words, on
    its first line."""
    first = _start(line)
    at = pt.text.find(cue[:12], pt.start_of(first))
    if at < 0 or pt.line_at(at) != first:
        raise ValueError(f"the cue of {line} is not on its line: {cue!r}")
    return at


# Rows no day serves as an entry, so no psalm is placed by them: the Prayer of Jonah, a
# canticle the print cites by chapter and verse (README, forward compatibility).
NO_ENTRY = {"p475.027"}

# Psalm rows whose psalm an inferred rule gives (psalms.INFERRED_PSALMS): the cue's lines ->
# (rule, what it decides). Their rule is ``inferred``, served as ``basis``.
INFERRED_PSALM_ROWS = {
    "p474.093-p475.001": ("IR-28", "the psalm: Ps 50, which the rite sings with this "
                                   "refrain at p475.050-052"),
}


def psalm_rows(pt: PrintText, evs: list[Event], rows: list[dict],
               offsets: dict[str, int]) -> list[dict]:
    """The psalm rows (``item`` ``psalm``): each served row of ``psalm-cues.tsv`` with the
    service, part, hour, rubric and day the rules give its cue's place, and ``at``, the
    reading of its printed day and service it is sung before («before LINE»: the first
    after it) or after («after LINE»: none after it, the last before it). A cue whose
    printed day reads nothing in its service is not a row (``psalm_unplaced``). Then a
    row for each psalm a rubric sings again (``PSALM_REREADS``: rule ``reread``, before the
    first reading the rubric reads again) and for each Saturday the Eastertide rubric
    carries the evening psalms to (``CARRIED_*``: rule ``carried``)."""
    from . import psalms as P
    cues = P.served_rows()
    got = assign(evs, [_cue_offset(pt, r["line"], r["cue"]) for r in cues])
    by_day: dict[tuple[str, str], list[tuple[int, int, dict]]] = defaultdict(list)
    for r in rows:
        if r["line"] in NO_ENTRY:
            continue
        if r["basis"] == "reread":     # read again at its rubric, in the order of its lines
            o, n = pt.start_of(_start(r["line"])), _ordinal(_start(r["repeat_of"]))
        else:
            o, n = offsets[r["line"]], 0
        by_day[(r["day"], r["service"])].append((o, n, r))
    for k, v in by_day.items():
        v.sort(key=lambda x: (x[0], x[1]))
        by_day[k] = [(o, r) for o, _, r in v]
    out, placed = [], []
    psalm_unplaced.clear()
    for r, a in zip(cues, got):
        at = _cue_offset(pt, r["line"], r["cue"])
        here = by_day.get((a.day, a.service), [])
        after = [x for o, x in here if o > at]
        before = [x for o, x in here if o < at]
        if not here:
            psalm_unplaced.append(r["id"])
            continue
        anchor = (f"before {anchor_name(after[0])}" if after
                  else f"after {anchor_name(before[-1])}")
        row = {"line": r["line"], "citation": r["citation"], "day": a.day,
               "service": a.service, "part": a.part, "hour": _hour(a.hour),
               "rubric": a.rubric, "part_rubric": a.part_rubric if a.part else "",
               "basis": a.basis, "rules": "", "correction": "", "repeat_of": "", "note": "",
               "item": "psalm", "at": anchor}
        # The Andastan's bounds are IR-15's for a psalm as for a reading, but where the
        # print places the reading it is sung with (``ANDASTAN_PRINTED``); its service rests
        # on IR-13 or IR-14 as its basis says (the note names IR-15 only).
        printed_part = (after[0] if after else before[-1])["line"] in ANDASTAN_PRINTED
        served = [(ir, what) for ir, what in inferred_rules(row)
                  if ir in ("IR-13", "IR-14", "IR-15")
                  and not (ir == "IR-15" and printed_part)]
        rules = [(ir, what) for ir, what in served if ir == "IR-15"]
        if r["line"] in INFERRED_PSALM_ROWS:
            row["basis"] = "inferred"
            rules.append(INFERRED_PSALM_ROWS[r["line"]])
            served = [x for x in served if x[0] == "IR-15"]
        row["note"] = "; ".join(f"inferred rule {ir}: {what}" for ir, what in rules)
        row["rules"] = " ".join(sorted(dict.fromkeys(ir for ir, _ in served + rules),
                                       key=lambda ir: int(ir[3:])))
        out.append(row)
        placed.append((at, r, row))
    rereads = {r["line"]: r for r in sorted(
        (r for r in rows if r["basis"] == "reread"),
        key=lambda r: -_ordinal(_start(r["repeat_of"])))}
    for rubric, svc in PSALM_REREADS.items():
        first = rereads[rubric]
        at = pt.start_of(rubric)
        sung = [(o, r, row) for o, r, row in placed if row["day"] == first["day"]
                and row["service"] == svc and r["kind"] == "psalm" and o < at]
        if not sung:
            raise ValueError(f"{rubric}: no {svc} psalm on its day {first['day']}")
        # The psalm sung before the first reading the rubric reads again.
        named = [x for x in sung if x[2]["at"] == f"before {first['repeat_of']}"]
        if not named:
            raise ValueError(f"{rubric}: no {svc} psalm before {first['repeat_of']}")
        cue = named[0][1]["line"]
        for o, r, row in sung:
            if r["line"] != cue:
                continue
            out.append({"line": rubric, "citation": r["citation"], "day": first["day"],
                        "service": first["service"], "part": first["part"],
                        "hour": first["hour"], "rubric": rubric,
                        "part_rubric": first["part_rubric"], "basis": "reread",
                        "rules": first["rules"], "correction": "",
                        "repeat_of": cue, "note": first["note"], "item": "psalm",
                        "at": f"before {rubric} of {first['repeat_of']}"})
    for day in CARRIED_DAYS:
        evening = [x for _, x in by_day.get((day, "evening"), []) if x["basis"] != "reread"]
        own = [row for _, r, row in placed if row["day"] == day
               and row["service"] == "evening" and r["kind"] == "psalm"]
        if not evening or own:
            raise ValueError(f"{CARRIED_RUBRIC}: {day} has no evening or its own psalm")
        for line, which in CARRIED_PSALMS:
            anchor = evening[0] if which == "first" else evening[-1]
            for _, r, row in placed:
                if r["line"] != line:
                    continue
                out.append({"line": CARRIED_RUBRIC, "citation": r["citation"], "day": day,
                            "service": "evening", "part": anchor["part"],
                            "hour": anchor["hour"], "rubric": CARRIED_RUBRIC,
                            "part_rubric": anchor["part_rubric"], "basis": "carried",
                            "rules": "", "correction": "", "repeat_of": line,
                            "note": "«Մինչեւ ցՀամբարձումն շաբաթ երեկոյեան սաղմոսքն սոքա են»",
                            "item": "psalm", "at": f"before {anchor_name(anchor)}"})
    return out


def anchor_name(row) -> str:
    """How a psalm row's ``at`` names a reading row: its line, and for a row reading
    another again, «RUBRIC of LINE»."""
    if isinstance(row, dict):
        line, rule, of = row["line"], row["basis"], row["repeat_of"]
    else:
        line, rule, of = row.line, row.basis, row.repeat_of
    return f"{line} of {of}" if rule == "reread" else line


# The served psalm cues the draft found no reading for in their service and day.
psalm_unplaced: list[str] = []


def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def render(rows: list[dict]) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n"
                   for r in [dict(zip(COLUMNS, COLUMNS))] + rows)


def write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(render(rows))


# --------------------------------------------------------------------------- the pairing

def _one_year(year: int) -> dict:
    from armenian_lectionary.engine import _proper_ids, compute_armenian_lectionary
    from .served import printed
    out: dict = {}
    d = datetime.date(year, 1, 1)
    while d.year == year:
        r = compute_armenian_lectionary(d)
        # Keyed on the ids the engine keys its registers on: Theodosius's on Abgar's
        # Tuesday where the Second Volume's rubric reads his Book and Gospel.
        e = out.setdefault((tuple(printed(r)), tuple(_proper_ids(d, r["ObservanceIds"]))),
                           [0, d.isoformat()])
        e[0] += 1
        d += datetime.timedelta(days=1)
    return out


def served_days(first: int = FIRST_YEAR, last: int = LAST_YEAR) -> dict:
    """``{(readings as printed, ObservanceIds): [days, first date]}``, as served in English
    (``served.printed``: the citations ``Services`` is keyed on)."""
    agg: dict = {}
    with ProcessPoolExecutor() as pool:
        for res in pool.map(_one_year, range(first, last + 1), chunksize=8):
            for k, (n, iso) in res.items():
                e = agg.setdefault(k, [0, iso])
                e[0] += n
                e[1] = min(e[1], iso)
    return agg


@dataclass(frozen=True)
class Row:
    index: int
    line: str
    citation: str
    day: str
    service: str
    part: str
    hour: int | None
    reread: bool
    ordinal: int
    repeat_of: str
    basis: str
    rubric: str = ""
    part_rubric: str = ""
    rules: tuple[str, ...] = ()     # the inferred rules its items rest on (served)
    correction: str = ""            # the register's ``correction`` cell: "how status"
    own: str = ""                   # the line that prints it, where that is not ``line``


class Register:
    """The register's rows, each with the served citations it can stand for."""

    def __init__(self, rows: list[dict] | None = None):
        rows = read() if rows is None else rows
        self.psalm_rows = [r for r in rows if r.get("item") == "psalm"]
        rows = [r for r in rows if not r.get("item")]
        self.rows = [Row(i, r["line"], r["citation"], r["day"], r["service"], r["part"],
                         int(r["hour"]) if r["hour"] else None, r["basis"] == "reread",
                         _ordinal(_start(r["line"])), r["repeat_of"], r["basis"],
                         r["rubric"], r["part_rubric"], served_rules(r["rules"]),
                         r["correction"])
                     for i, r in enumerate(rows)]
        stands: dict[str, set[str]] = defaultdict(set)
        with open(cli.TABLE, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if r["line"] and r["served"]:
                    stands[r["line"]].add(r["served"])
        for r in serve.read():
            if r["to"]:                     # a ``piece`` row serves nothing
                stands[r["line"]].add(served_citation(r["to"]))
        for citation, lines in ALIASES.items():
            for line in lines:
                stands[line].add(citation)
        source = {(r["line"], r["repeat_of"] if r["basis"] == "reread" else ""): r
                  for r in rows}
        self.by_citation: dict[str, list[Row]] = defaultdict(list)
        self.stands: dict[int, set[str]] = {}
        for row, r in zip(self.rows, rows):
            line = r["repeat_of"] if row.reread else row.line
            self.stands[row.index] = {row.citation} | stands[line]
            for c in self.stands[row.index]:
                self.by_citation[c].append(row)
        self.blocks: dict[str, list[Row]] = defaultdict(list)
        for row in self.rows:
            self.blocks[row.day].append(row)

    def pair_day(self, readings: tuple[str, ...], ids: tuple[str, ...] = (),
                 owners: dict[str, set[str]] | None = None):
        """``(rows, extras)``: the row each reading is paired with (None if none), and the
        rows of the paired days the day does not serve on its own, each with the served
        citation it stands for and the index of the reading it follows (-1: before them
        all), in the order they go in.

        The printed days are taken in turn, the one holding most of the day's readings
        first; in each, the readings are paired in the book's order with its rows, a
        printed row before a re-read one. A day of ``OWN_DAYS`` is taken only for a kind
        of day carrying one of its ids, and before another holding as many of its
        readings. Given ``owners`` (:func:`owners`), a reading that is the only one
        paired with a printed day none of ``ids`` owns is left
        unpaired: the citation is printed there for another observance, and that service
        says nothing about this one. (Two or more readings from one printed day are its
        Liturgy read on this day too: the Advent weekday's on Nov 21, the Nisibis
        Friday's on Dec 9, which ``ObservanceIds`` do not name.)"""
        paired: list[Row | None] = [None] * len(readings)
        used: set[tuple[int, str]] = set()     # a line may stand for several excerpts
        chosen: list[str] = []
        left = set(range(len(readings)))
        while left:
            score: dict[str, list[int]] = defaultdict(lambda: [0, 0])
            for i in left:
                seen = set()
                for row in self.by_citation.get(readings[i], ()):
                    if row.day in seen or row.day in chosen:
                        continue
                    seen.add(row.day)
                    score[row.day][0] += 1
                for row in self.by_citation.get(readings[i], ()):
                    if not row.reread and row.day not in chosen:
                        score[row.day][1] += 1
                        break
            for d in [d for d in score if d in OWN_DAYS and not OWN_DAYS[d] & set(ids)]:
                del score[d]
            if not score:
                break
            day = max(sorted(score), key=lambda d: (score[d][0], d in OWN_DAYS, score[d][1]))
            chosen.append(day)
            last = -1
            for i in sorted(left):
                cands = sorted((r for r in self.by_citation.get(readings[i], ())
                                if r.day == day and (r.index, readings[i]) not in used),
                               key=lambda r: (r.ordinal, r.reread))
                if not cands:
                    continue
                after = [r for r in cands if r.ordinal >= last]
                row = (after or cands)[0]
                paired[i] = row
                used.add((row.index, readings[i]))
                last = row.ordinal
                left.discard(i)
        if owners is not None:
            count = Counter(r.day for r in paired if r)
            for i, row in enumerate(paired):
                if (row is not None and count[row.day] == 1
                        and not owners.get(row.day, set()) & set(ids)):
                    paired[i] = None
            chosen = [d for d in chosen if any(r and r.day == d for r in paired)]
        served = set(readings)
        used_rows = {i for i, _ in used}
        extras = []
        for day in chosen:
            mine = [(paired[i].ordinal, i) for i in range(len(readings))
                    if paired[i] and paired[i].day == day]
            for row in self.blocks[day]:
                if row.index in used_rows:
                    continue
                stands = sorted(self.stands[row.index] & served)
                if not stands:
                    continue
                citation = row.citation if row.citation in stands else stands[0]
                before = [(o, i) for o, i in mine if o <= row.ordinal]
                anchor = max(before)[1] if before else min(i for _, i in mine) - 1
                extras.append((row, citation, anchor))
        extras.sort(key=lambda e: (e[2], e[0].ordinal, e[0].reread))
        return paired, extras


# --------------------------------------------------------------------------- the projection

def owners(days, register: Register) -> dict[str, set[str]]:
    """``{printed day: observance ids}``: the ids of every kind of day that takes more of
    its readings from that printed day than from any other."""
    out: dict[str, set[str]] = defaultdict(set)
    for (readings, ids) in days:
        paired, _ = register.pair_day(readings, ids)
        count = Counter(r.day for r in paired if r)
        if count:
            top = max(count.values())
            for day, n in count.items():
                if n == top:
                    out[day].update(ids)
    return out


def declined(paired: dict, days) -> set[tuple[str, str]]:
    """The ``(id, citation)`` pairs ``DECLINED`` must state: each reading a day serves
    with no service, under each of the day's ids."""
    return {(sid, c) for (readings, ids) in days for i, c, v in paired[(readings, ids)]
            if v is None for sid in ids}


def paired_days(days: dict, register: Register | None = None, rows: dict | None = None) -> dict:
    """``{(readings, ids): entries}``: each kind of day as served, paired with the register,
    as the list ``ReadingServices.entries`` must give (index or None, citation, assignment
    dict or None). Given ``rows`` (a dict), it also gets each kind of day's entries with
    the register row of each (``_row_entries``), for ``psalm_projection``.

    A lone reading paired with another observance's printed day has no service, and each
    such reading must be stated in ``DECLINED``: this raises if one is not, or if an entry
    there declines nothing."""
    register = register or Register()
    own = owners(days, register)
    out = {}
    for (readings, ids) in days:
        paired, extras = after_pairing(ids, readings, *register.pair_day(readings, ids, own),
                                       register)
        out[(readings, ids)] = _entries(readings, paired, extras)
        if rows is not None:
            rows[(readings, ids)] = _row_entries(readings, paired, extras)
    found = declined(out, days)
    unstated = {(ids, c) for (readings, ids) in days for i, c, v in out[(readings, ids)]
                if v is None and not {(sid, c) for sid in ids} & set(DECLINED)}
    unused = {k for k in DECLINED if k not in found}
    if unstated or unused:
        raise ValueError(f"DECLINED is out of step with the pairing: not stated {sorted(unstated)}"
                         f"; declining nothing {sorted(unused)}")
    return out


def _value(row: Row | None, citation: str | None = None) -> dict | None:
    """A row's assignment as ``reading_services.json`` serves it on an entry reading
    ``citation``: with ``correction`` where the row corrects the print's number of it."""
    if row is None:
        return None
    out = {"service": row.service, "part": row.part or None, "hour": row.hour,
           "basis": row.basis, "rules": row_rules(row, citation),
           "lines": row_lines(row, citation)}
    if row.correction and not row.reread and citation is not None:
        found = _correction(row, citation)
        if found:
            out["correction"] = found
    return out


def _correction(row: Row, citation: str) -> dict | None:
    """The served ``correction`` of ``citation`` read on a row (``corrections.py``): the
    register cell says the row has one, and it must agree with the registers it is drawn
    from. A citation the row stands for that is not the corrected one has none."""
    if corrections.cell(_CORRECTIONS, row.line, row.citation) != row.correction:
        raise ValueError(f"{row.line}: the register's correction {row.correction!r} is not "
                         "the registers'; redraft reading-services.tsv")
    return _CORRECTIONS.get((row.line, citation))


class _Corrections(dict):
    """``corrections.corrections()``, read once, when first asked."""
    def _load(self):
        if not self:
            self.update(corrections.corrections())

    def get(self, key, default=None):
        self._load()
        return super().get(key, default)

    def items(self):
        self._load()
        return super().items()


_CORRECTIONS = _Corrections()


def _entries(readings, paired, extras) -> list:
    after: dict[int, list] = defaultdict(list)
    for row, citation, anchor in extras:
        where = {"line": row.line, **({"of": row.repeat_of} if row.reread else {})}
        after[anchor].append((None, citation, {**_value(row), **where}))
    out = list(after[-1])
    for i, (c, row) in enumerate(zip(readings, paired)):
        out.append((i, c, _value(row, c)))
        out.extend(after[i])
    return out


def _row_entries(readings, paired, extras) -> list:
    """``_entries`` with the register row of each: (index or None, citation, assignment
    dict or None, row or None)."""
    after: dict[int, list] = defaultdict(list)
    for row, citation, anchor in extras:
        after[anchor].append((None, citation, _value(row), row))
    out = list(after[-1])
    for i, (c, row) in enumerate(zip(readings, paired)):
        out.append((i, c, _value(row, c), row))
        out.extend(after[i])
    return out


def _psalm_ids() -> dict[tuple[str, str], str]:
    """``{(cue line, citation): psalm id}`` for the served rows of ``psalm-cues.tsv``."""
    from . import psalms as P
    out: dict[tuple[str, str], str] = {}
    for r in P.served_rows():
        key = (r["line"], r["citation"])
        if key in out:
            raise ValueError(f"two psalm entries of {r['line']} are {r['citation']}")
        out[key] = r["id"]
    return out


def psalm_projection(rows: dict, register: Register) -> list[dict]:
    """``reading_services.json``'s ``psalms``: where each psalm row is sung, on the kinds of
    day ``rows`` (``paired_days(..., rows=)``) gives. A psalm row of a printed day a kind of
    day is paired with is sung there if its ``at`` reading is one of the day's entries and in
    its service: ``{"psalm", "service", "part", "basis", "at": [citation, nth],
    "where"}``, ``at`` the entry's citation and its occurrence among the day's entries
    (``ReadingServices.entries``), ``where`` ``before`` or ``after`` it, and the conditions
    (``any``, ``all``, ``none``) that pick out the kinds of day that sing it from those that
    hold the same entry and do not, in whatever service. In printed order."""
    ids_of = _psalm_ids()
    by_day: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for n, r in enumerate(register.psalm_rows):
        by_day[r["day"]].append((n, r))
    occ: dict[str, list] = defaultdict(list)
    order: dict[str, tuple] = {}
    held: dict[tuple, set] = {}            # kind -> {(citation, nth)}
    placed: dict[tuple, set] = {}          # kind -> keys
    for kind, entries in rows.items():
        seen: Counter = Counter()
        keyed: dict[str, tuple[str, int, str | None]] = {}
        held[kind] = set()
        for index, c, value, row in entries:
            svc = value and value["service"]
            if row is not None:
                keyed.setdefault(anchor_name(row), (c, seen[c], svc))
            held[kind].add((c, seen[c]))
            seen[c] += 1
        mine = set()
        for day in dict.fromkeys(row.day for *_, row in entries if row is not None):
            sung = by_day.get(day, ())
            if day == NINE_DAYS_FEAST_DAY and set(kind[1]) & NINE_DAYS:
                sung = [(n, x) for n, r in sung for x in nine_days_psalms([r])]
            for n, r in sung:
                where, name = r["at"].split(" ", 1)
                if name not in keyed:
                    continue
                c, nth, svc = keyed[name]
                if svc != r["service"]:
                    continue
                line = r["repeat_of"] if r["basis"] in ("reread", "carried") else r["line"]
                key = json.dumps({"psalm": ids_of[(line, r["citation"])],
                                  "service": r["service"], "part": r["part"] or None,
                                  "basis": "rubric" if r["basis"] == "carried" else r["basis"],
                                  "rules": list(served_rules(r["rules"])),
                                  "lines": item_lines(line, r["rubric"], r["part_rubric"],
                                                      r["part"], r["day"]),
                                  "at": [c, nth], "where": where}, ensure_ascii=False,
                                 sort_keys=True)
                occ[key].append(frozenset(kind[1]))
                # A carried psalm is sung after the day's own before the same reading
                # (the Saturday's Մեսեդի, then the dismissal's psalm).
                order.setdefault(key, (r["basis"] == "carried", n))
                mine.add(key)
        placed[kind] = mine
    out = []
    for key in sorted(occ, key=lambda k: (order[k], k)):
        x = json.loads(key)
        at = tuple(x["at"])
        others = [frozenset(kind[1]) for kind in rows
                  if key not in placed[kind] and at in held[kind]]
        for cond in _separate(occ[key], others):
            out.append({**cond, **x})
    return out


def _separate(mine: list[frozenset], others: list[frozenset]) -> list[dict]:
    """Conditions that hold for each id set of ``mine`` and for none of ``others``: one
    ``any`` of ids no other set has, as far as that covers them, and an ``all`` per set
    that is left, with the ``none`` that keeps it off the wider sets of ``others``."""
    banned = set().union(*others) if others else set()
    usable = sorted(set().union(*mine) - banned)
    left = list(mine)
    pick: list[str] = []
    while left:
        best = max(usable, key=lambda sid: (sum(sid in m for m in left), sid), default=None)
        if best is None or not any(best in m for m in left):
            break
        pick.append(best)
        left = [m for m in left if best not in m]
    conds = [{"any": sorted(pick)}] if pick else []
    for m in sorted(set(left), key=lambda m: (len(m), sorted(m))):
        if any(_holds(c, m) for c in conds):
            continue
        wider = [o for o in others if m <= o]
        if m in wider:
            raise ValueError(f"no observance ids tell {sorted(m)} apart")
        cond = {"all": sorted(m)}
        if wider:
            cond["none"] = sorted(set().union(*wider) - m)
        conds.append(cond)
    return conds


def projection(paired: dict) -> dict:
    """``reading_services.json`` from ``paired_days``: rules by citation and the extras."""
    occ: dict[str, dict] = defaultdict(lambda: defaultdict(list))   # c -> (value, nth) -> ids
    for (readings, ids), entries in paired.items():
        seen: Counter = Counter()
        for index, c, value in entries:
            if index is None:
                continue
            key = json.dumps(value, sort_keys=True)
            occ[c][(key, seen[c])].append(frozenset(ids))
            seen[c] += 1
    rules = {}
    for c in sorted(occ):
        by_value: dict[str, list] = defaultdict(list)
        for (key, nth), idss in occ[c].items():
            by_value[key].extend((nth, s) for s in idss)
        # The default needs no condition, so a day of OWN_DAYS, which is paired only under
        # its ids, is never it where another value can be.
        candidates = [k for k in by_value if not _on_own_day(k)] or list(by_value)
        for default in sorted(candidates, key=lambda k: (-len(by_value[k]), k)):
            try:
                out = _rules_for(by_value, default)
                break
            except ValueError:
                continue
        else:
            raise ValueError(f"no observance ids tell the services of {c} apart")
        rules[c] = out
    extras_occ: dict[str, list] = defaultdict(list)   # key -> (ids, after is last)
    for (readings, ids), entries in paired.items():
        seen = Counter()
        prev = None
        for index, c, value in entries:
            if index is None:
                key = json.dumps({"citation": c, "after": prev, **value}, sort_keys=True)
                extras_occ[key].append((frozenset(ids), _is_last(readings, prev)))
            else:
                prev = [c, seen[c]]
                seen[c] += 1
    extras = []
    for key in sorted(extras_occ):
        x = json.loads(key)
        mine = [ids for ids, _ in extras_occ[key]]
        others, others_last = [], []
        for (readings, ids), entries in paired.items():
            if key in _extra_keys(entries):
                continue
            if x["citation"] in readings and (x["after"] is None
                                              or x["after"][0] in readings):
                others.append(frozenset(ids))
                if _is_last(readings, x["after"]):
                    others_last.append(frozenset(ids))
        try:
            conds = _separate(mine, others)
        except ValueError:
            # No observance ids tell these days from days that read the same readings and
            # more (IR-26: the Conception on a Thursday or Saturday, read alone, from the
            # Friday, which reads the day's pair after it): the extra is read only where its
            # ``after`` is the day's last reading.
            if not all(last for _, last in extras_occ[key]):
                raise
            conds = [{**cond, "last": True} for cond in _separate(mine, others_last)]
        for cond in conds:
            extras.append({**cond, **x})
    extras.sort(key=lambda x: (_ordinal(_start(x["line"])),
                               _ordinal(_start(x["of"])) if "of" in x else 0))
    return {"rules": rules, "extras": extras}


def _on_own_day(key: str) -> bool:
    """True if the assignment ``key`` (``projection``'s JSON) cites a day of ``OWN_DAYS``."""
    value = json.loads(key)
    return bool(value) and any(line in OWN_DAYS for line in value.get("lines") or ())


def _is_last(readings, after) -> bool:
    """True if ``after`` (citation, occurrence) is the last of ``readings``."""
    if after is None:
        return False
    places = [i for i, c in enumerate(readings) if c == after[0]]
    return len(places) > after[1] and places[after[1]] == len(readings) - 1


def _rules_for(by_value: dict, default: str) -> list[dict]:
    """A citation's rules with ``default`` as the one that needs no condition."""
    out = []
    for key in sorted(by_value):
        if key == default:
            continue
        mine = by_value[key]
        others = [(n, s) for k, v in by_value.items() if k != key for n, s in v]
        if any(s in {o for _, o in others} for _, s in mine):
            # the same day reads it twice in different services: tell them by nth
            for n in sorted({n for n, _ in mine}):
                m = [s for k_n, s in mine if k_n == n]
                o = [s for k_n, s in others if k_n == n]
                for cond in _separate(m, o) if o else [{}]:
                    out.append({**cond, "nth": n, **_loads(key)})
        else:
            for cond in _separate([s for _, s in mine], [s for _, s in others]):
                out.append({**cond, **_loads(key)})
    out.append(_loads(default))
    return out


def _holds(cond: dict, ids: frozenset) -> bool:
    """``reading_services._applies``, for the build."""
    return ((not cond.get("any") or bool(ids & set(cond["any"])))
            and ids >= set(cond.get("all", ()))
            and not ids & set(cond.get("none", ())))


def _loads(key: str) -> dict:
    return json.loads(key) or {"service": None, "part": None, "hour": None, "basis": None}


def _extra_keys(entries) -> set:
    keys, seen, prev = set(), Counter(), None
    for index, c, value in entries:
        if index is None:
            keys.add(json.dumps({"citation": c, "after": prev, **value}, sort_keys=True))
        else:
            prev = [c, seen[c]]
            seen[c] += 1
    return keys


def read_catalog(path: str = CATALOG) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def catalog_projection(rows: list[dict]) -> dict:
    """``service_catalog.json``: each service and part id's names."""
    out: dict = {"services": {}, "parts": {}}
    for r in rows:
        out["services" if r["kind"] == "service" else "parts"][r["id"]] = {
            "en": r["en"], "hy": r["hy"]}
    return out


def render_json(data: dict, source: str) -> str:
    return json.dumps({"meta": {"source": source}, **data}, ensure_ascii=False,
                      indent=1) + "\n"


def outputs(days: dict | None = None) -> dict[str, str]:
    """The two shipped files' text, from the registers (and a sweep of 1924-2532)."""
    register = Register()
    rows: dict = {}
    paired = paired_days(served_days() if days is None else days, register, rows)
    return {
        SERVICES_JSON: render_json({**projection(paired),
                                    "psalms": psalm_projection(rows, register)},
                                   "docs/sources/reading-services.tsv "
                                   "(python -m dev.print_pass.services)"),
        CATALOG_JSON: render_json(catalog_projection(read_catalog()),
                                  "docs/sources/service-catalog.tsv "
                                  "(python -m dev.print_pass.services)"),
    }


def report(days: dict) -> str:
    """Each kind of day, its readings and their services, for review."""
    paired = paired_days(days)
    lines = []
    for key in sorted(paired, key=lambda k: (days[k][1][5:], days[k][1])):
        n, first = days[key]
        lines.append(f"== {first} x{n} {'|'.join(key[1])}")
        for index, c, value in paired[key]:
            mark = "  " if index is not None else " +"
            v = value or {}
            lines.append(f"{mark} {c:40} {v.get('service') or '-':24} {v.get('part') or '':24}"
                         f" {v.get('hour') or ''}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--draft", metavar="PATH", help="write a draft register to PATH")
    ap.add_argument("--check-draft", action="store_true",
                    help="exit 1 if the register is not the draft (needs the book text)")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if either JSON is not the registers' projection")
    ap.add_argument("--report", metavar="PATH", help="write each kind of day, paired")
    args = ap.parse_args(argv)
    if args.draft:
        rows = draft()
        write(rows, args.draft)
        print(f"wrote {len(rows)} rows to {args.draft}")
        return 0
    if args.check_draft:
        same = render(draft()) == render(read())
        print("the register is the draft" if same else
              f"{REGISTER} differs from the draft: run --draft and review the diff")
        return 0 if same else 1
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(report(served_days()))
        print(f"wrote {args.report}")
        return 0
    stale = []
    for path, text in outputs().items():
        if args.check:
            with open(path, encoding="utf-8") as f:
                if f.read() != text:
                    stale.append(path)
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"wrote {path}")
    if args.check:
        print("\n".join(f"{p} is out of date: run python -m dev.print_pass.services"
                        for p in stale) or "reading_services.json and service_catalog.json "
                                           "are current")
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
