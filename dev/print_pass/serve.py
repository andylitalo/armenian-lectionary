"""The register of printed lines the engine serves otherwise, and the substitutions it ships.

    python -m dev.print_pass.serve            # print_citations.json from the register
    python -m dev.print_pass.serve --check    # exit 1 if the JSON is not the projection
    python -m dev.print_pass.serve --draft PATH

``docs/sources/print-serve.tsv`` has one row per printed citation line whose own day
serves a citation other than the one printed there (as read, ``print-citations.tsv``),
with what the engine serves for it from 3.0.0 and why. It is reviewed and edited by hand.
``--draft`` writes a fresh draft for the reviewer, from a day-first pairing of the engine's
days with the print and the decisions below. It never touches the register itself.

A row's ``rule``:

- ``print``: the print's citation, in its own numbering. The default.
- ``misprint``: errata section 1 (``text.MISPRINTS``); the citation as meant.
- ``decided``: a maintainer's decision other than the print's number (``DECIDED``).
- ``hold``: waits for a source the maintainer is reading; the source's citation is kept (no
  line does now).
- ``excerpt``: the Holy Forefathers' Genesis and 1 Samuel, served as the Ճաշոց's excerpts
  (inferred rule IR-21).
- ``no-end``: the print gives the first verse only (no line does now: every printed citation
  has its end).
- ``piece``: a reading the source serves apart that the print reads inside another of the
  day's readings, as an excerpt of a cento (``PIECES``); not served (``to`` is empty).

Every rule but ``print``, ``misprint``, ``decided`` and ``piece`` serves the source's
citation (``to == from``). ``from`` and ``to`` are in the source's book heads, which the engine
substitutes in; ``ids`` are the observance ids that pick out the line's own proper.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

from armenian_lectionary.book_names import NKJV_BOOK_NAMES, served_citation
from armenian_lectionary.print_citations import PRINT_CITATIONS_PATH

from . import __main__ as cli
from .citations import parse
from .match import near_kind
from .served import printed
from .text import MISPRINTS

REGISTER = os.path.join(cli.REPO, "docs", "sources", "print-serve.tsv")
COLUMNS = ("line", "ids", "date", "from", "to", "rule", "partial", "note")
RULES = ("print", "misprint", "decided", "hold", "excerpt", "no-end", "piece")
CHANGING = ("print", "misprint", "decided", "piece")

_ADDITION_NOTE = ("the 1895 Grabar numbers this a second 8:1-6 after 8:14; served as chapter 9 "
                  "to keep the numbers unique; the print cites it within «Ը. 14»; not in the "
                  "KJV or Nor Ejmiatsin (decision 7, oratsoyts.md section 6; maintainer, "
                  "2026-12-21)")

# The maintainer's holds: the source's citation stays until the question is settled. Keyed
# on the line, or on (line, the source's citation) where only one of a line's readings waits.
HOLDS: dict[str | tuple[str, str], str] = {}

# Decisions other than the print's number: line -> (citation served, why).
DECIDED = {
    "p458.010-011": ("Exodus 15.22-27",
                     "printed «վ. 26. եւ փորձեաց զնա», whose words end 15:25; the Ճաշոց reads "
                     "15:22 to 15:27 (Ճաշոց PDF p12.027-053) (maintainer, 2026-12-22; errata "
                     "section 4)"),
    "p518.091-092": ("Obadiah 1.21",
                     "printed «Ա. 20. Այսպէս ասէ տէր եւ ելցեն»: after the formula the words "
                     "are 1:21; the Ճաշոց heads them 1:21 and reads 1:21 only (Ճաշոց PDF "
                     "p606.061-065) (maintainer, 2026-12-22; errata section 4)"),
    "p516.074-075": ("St. Paul's First Epistle to the Corinthians 1.1-9",
                     "printed «վ. 6. յիսուսի քրիստոսի»; the Ճաշոց reads through 1:9, the "
                     "explicit may abbreviate 1:9's ending, and nothing in the print drops "
                     "1:7-9 (maintainer, 2026-12-21; errata section 4)"),
    # The Song of Songs' Armenian addition (#79): the six verses the Grabar Bible carries
    # after 8:14, served as the Song's chapter 9, a second piece of the reading.
    "p523.019-020": ("Song of Solomon 4.9-15, Song of Solomon 9.6",
                     "compiled («Քաղուածոյ է», p523.022): 4:9-15, then «Ը. 14. Տէր արար "
                     "զքեզ … վ. Ը. 14. անտխեղծ» (p523.020-021), the addition's sixth verse; "
                     + _ADDITION_NOTE + ". The Ճաշոց reads the same, 4:9-15 then the "
                     "addition's sixth verse (Ճաշոց PDF p621.008-034), and its canon repeats "
                     "the three days' readings three times, so days 4 and 7 read day 1's "
                     "(Ճաշոց PDF p631.043)"),
    "p509.024-025": ("Song of Solomon 8.14, Song of Solomon 9.1-6",
                     "«Ը. 14 … վ. 24. անտխեղծ»: 8:14 and the whole addition, which ends "
                     "«մարմին անտխեղծ»; " + _ADDITION_NOTE + ". The Ճաշոց reads otherwise "
                     "here: one reading, 8:14, 3:1-4, then the addition's 3-6 (Ճաշոց PDF "
                     "p524.024-054); the print's citation is clear and governs, and the "
                     "source's separate 3.1-4 is kept (chashots.md; maintainer, 2026-12-22)"),
    "p537.013-014": ("Song of Solomon 8.14, Song of Solomon 9.1-6",
                     "«Ը. 14 … վ. 14. մարմին անտխեղծ»: the words close the addition's sixth "
                     "verse, as at p509.024 and p544.027 («վ. 24»), not 8:14 «խնկաբերաց»; "
                     + _ADDITION_NOTE + ". The Ճաշոց reads the same, 8:14 then the addition "
                     "(9:1 from its second clause; Ճաշոց PDF p693.057-076)"),
    "p544.027-028": ("Song of Solomon 8.14, Song of Solomon 9.1-6",
                     "«Ը. 14 … վ. 24. անտխեղծ»: 8:14 and the whole addition, which ends "
                     "«մարմին անտխեղծ»; " + _ADDITION_NOTE + ". The Ճաշոց reads the same, "
                     "8:14 then the addition (9:1 from its second clause; Ճաշոց PDF "
                     "p754.025-044)"),
}

# The status of each decision's correction (#81, ``ReadingsRefs[i].correction``, ``how``
# ``decided``): ``printed`` where the print's own words settle the number (Obadiah, the Song
# of Songs' addition), ``inferred`` where another book settles it: line -> why.
INFERRED_DECISIONS = {
    "p458.010-011": "the Ճաշոց settles the end, 15:27; the print's words end 15:25",
    "p516.074-075": "the Ճաշոց settles the end, 1:9; the print's words end at 1:7 or 1:8",
}

# Readings the source serves apart that the print reads inside another of the day's, as
# excerpts of a cento: (line, the source's citation) -> why. Not served, so each is read once.
_MORNING_CENTO = ("the morning cento «Բ. 8 … վ. Զ. 11» (p471.058-061), which the day cites "
                  "as 2.8-6.11")
PIECES = {
    ("p471.058-059", "Song of Solomon 4.16"):
        "a piece of " + _MORNING_CENTO + ": the Ճաշոց reads 4:16b inside it (Ճաշոց PDF "
        "p167.041-043); not served apart, so it is read once (maintainer, 2026-12-22)",
    ("p471.058-059", "Song of Solomon 6.9-11"):
        "a piece of " + _MORNING_CENTO + ": the Ճաշոց reads 6:8b-11a inside it, closing it "
        "(Ճաշոց PDF p167.044-053); not served apart, so it is read once (maintainer, "
        "2026-12-22)",
}

EXCERPT = {
    "p518.008-009": "Holy Forefathers: the outer bounds of the Ճաշոց's ten excerpts, served "
                    "as excerpts, one entry each (inferred rule IR-21; decided 2026-12-18)",
    "p518.016-017": "Holy Forefathers: the run «ԺԵ. 34 … վ. ԺԶ. 13. յարիմաթեմ», with no "
                    "excerpt note, read as the Ճաշոց's two excerpts, one entry each (inferred "
                    "rule IR-21; decided 2026-12-18 and 2026-12-29): this row serves 15:34-35; "
                    "25:1, which no line prints, is served through services.ALIASES",
}

# Where the print starts or ends inside a verse: the whole verse is served. Keyed on the
# line, or on (line, the source's citation) where the line's other readings are not its own.
PARTIAL = {
    "p468.012-013": "start: of 3:21 only its last sentence, «Եւ հեղի ծերացեալ էր յոյժ» "
                    "(a Septuagint plus the KJV lacks)",
    "p507.076-077": "end: of 22:25 only its first words, «յաւուր յայնմիկ»",
    "p540.067-068": "end: of 22:25 only its first words, «յաւուր յայնմիկ»",
    "p548.014-015": "end: of 56:8 only its opening, «ասէ տէր»",
    "p538.078": "start: of 15:27 only its second half, «Ողորմութեամբ եւ հաւատովք»",
    "p540.038-039": "start: of 15:27 only its second half (as p538.078)",
    "p543.077-078": "start: of 3:15 only its last clause, «եւ գոհացողք լինիջիք»",
    "p541.003-004": "end: of 2:7 only its opening clause",
    "p546.063-064": "end: of 2:7 only its opening clause",
    "p541.076-077": "end: of 24:13 only its opening clause",
    "p519.029-030": "end: of 14:9 only its first word, «Եփրեմայ»",
    # Half-verse starts, served with the print's number (maintainer, 2026-12-21): the
    # alignment supplies the whole first verse in the fetch range.
    "p492.011-012": "start: «Եւ շրջէր շուրջ» is the second half of 6:6 in every witness "
                    "(1895, Nor Ejmiatsin, shavigh.am, KJV); the print numbers it 6:7",
    "p498.049-050": "start: «Եւ առեալ» is the second half of 10:32 in every witness "
                    "(1895, Nor Ejmiatsin, shavigh.am, KJV); the print numbers it 10:33",
    ("p471.058-059", "Song of Solomon 2.8-6.12"): "end: of 6:11 only its opening, «Անդ տաց "
                                                  "զստինս իմ քեզ»",
    "p486.073-074": "end: of 1:11 only its first clause, to «ընկալցի զքեզ»",
    "p543.020-021": "end: of 1:11 only its first clause, to «ընկալցի զքեզ»",
}

_DANIEL_NOTE = ("one reading, «Գ. 1 … վ. 90», the Prayer of Azariah and the Song of the Three "
                "Children inside it: served as one reading, as printed, in place of the "
                "source's composite (maintainer, 2026-12-22)")

NOTES = {
    "p541.080-081": "the print's start is kept, so the woman healed of bleeding (8:48 in 1895, "
                    "«Քաջալերեաց, դուստր») is read with the Jairus episode; its incipit «նա "
                    "խօսէր» is 8:49, and the Ճաշոց heads the reading «Ը. 49» "
                    "(maintainer, 2026-12-21)",
    "p469.091-092": "the engine's 7.10-8.4 is dropped (maintainer, 2026-12-19)",
    "p507.026": "a Zohrab-type division: the reading ends inside its 1:23 (errata section 4)",
    "p468.077-078": "a Zohrab-type division (errata section 4); the Ճաշոց heads it «ԽԵ. 17»",
    "p465.002-003": "a Zohrab-type division: «Փութասջիր գալ» closes its 4:8 (errata section 4)",
    "p480.046-047": "the Ճաշոց reads one verse more, to 38:30",
    "p480.060-065": _DANIEL_NOTE,
    "p550.066-067": _DANIEL_NOTE,
    "p471.058-059": "a cento («Այս ՚ի յԵրգ երգոցէն աստուստ և անտուստ է ժողովեալ», "
                    "p471.060-061), cited at the print's outer bounds and served as the "
                    "Ճաշոց's excerpts (inferred rule IR-20, print-alignment.tsv). The Ճաշոց "
                    "reads it under one heading, with no inner numbers (Ճաշոց PDF "
                    "p167.013-054): 2:8; 2:9a; 2:10b-13a; 2:13b-14a; 2:14b; 2:15; 2:16; 4:16b; "
                    "6:8b; 6:9; 6:10; 6:11a. It ends inside 6:11, after 6:10's words, not at "
                    "7:12. The source's 4.16 and 6.9-11 are pieces of it, not served apart",
    "p471.086-087": "a cento: the Ճաշոց reads it under one heading, with no inner numbers "
                    "(Ճաշոց PDF p170.024-055): 1:1-4; a phrase from the middle of 1:6; 1:9; "
                    "1:10 and 1:11's first clause; an echo of 1:2b; 5:10a, its words "
                    "reversed, outside the print's bounds; 2:3. Cited at the print's outer "
                    "bounds and served as the Ճաշոց's excerpts (inferred rule IR-20, "
                    "print-alignment.tsv)",
    "p486.073-074": "the Ճաշոց reads 1:1-11, ending at 1:11's first clause (Ճաշոց PDF "
                    "p300.037-076)",
    "p543.020-021": "the Ճաշոց reads 1:1-11, ending at 1:11's first clause (Ճաշոց PDF "
                    "p745.008-047)",
}

# Day-first pairings that cross days: (line, served citation). The reading belongs to another
# proper, printed elsewhere, which the day also serves.
NOT_OWN_DAY = {
    # The Holy Cross fast's day on the Birth of the Virgin: the fast day's own 2 Corinthians
    # is p528.028 (a misprint whose words fit 9.10-10.6, without any region support).
    ("p462.033-034", "2 Corinthians 9.10-10.6"),
    # Second Palm Sunday repeats Palm Sunday's readings; its own Mark 10.46-11.11 is p499.003.
    ("p472.022", "Mark 10.46-11.11"),
    # The Presentation on the Second Sunday of Lent reads the Sunday's Matthew 5.17-48
    # (p467.073); p463.024 is the feast's own 5.17-20.
    ("p463.024-025", "Matthew 5.17-48"),
    # The Annunciation on Palm Sunday reads its own Song 1.2-11 (p486.073), not Palm
    # Sunday's 1.1-2.3; served as the print numbers it, 1.1-11.
    ("p471.086-087", "Song of Solomon 1.2-11"),
    ("p471.086-087", "Song of Solomon 1.1-11"),
}

_SOURCE_HEAD = {v: k for k, v in NKJV_BOOK_NAMES.items()}
_REGION = 45            # lines within which a day's readings count as one proper's

# Pairings the readings cannot decide, stated: (line, served citation) -> the ids of the
# line's own proper. The Fathers of Egypt and Anthony the Hermit serve one list, printed
# twice (p545.046-050 and p461.007-012); only the Fathers' Proverbs runs to 21:25.
OWN_DAY = {
    ("p545.046-047", "Proverbs 21.15-24"): ("fathers_of_egypt_paul",),
    # The sixth Tuesday of Lent serves one reading, so no other reading places the day.
    ("p469.091-092", "Isaiah 7.10-8.10"): ("thirtieth_day_of_great_lent",),
    ("p469.036-037", "Job 38.2-40.5"): ("twenty_third_day_of_great_lent",),
    # A half-verse start the source serves as printed (Mark 6.7-13), registered for its
    # partial verse.
    ("p492.011-012", "Mark 6.7-13"): ("twenty_seventh_day_of_eastertide",),
    # John 16.1-5 for Adrian and Natalia and for Theodotus: the Princes print the source's
    # 16.1-4 (p536.053), which a day of theirs would otherwise be taken to read.
    ("p527.028-029", "John 16.1-4"): ("adrian_and_his_wife",),
    ("p510.046-047", "John 16.1-4"): ("theodotus_of_galatia",),
    # The Sixth Sunday of Eastertide; the Transfiguration prints the same reading (p515.029).
    ("p494.029-030", "Mark 8.27-9.13"): ("sixth_sunday_of_eastertide",),
    # Lazarus Saturday, and its composite with the Annunciation, whose readings pull the
    # pairing towards the Nativity's sixth day (p459.026, the same reading).
    ("p471.012", "1 Thessalonians 4.13-18"): ("lazarus",),
    # The same reading printed exactly on another proper the day shares readings with:
    # p486.023 (the Beheading), p494.029 (Sixth Sunday of Eastertide), p462.020 (Gregory the
    # Theologian).
    ("p460.066-067", "Malachi 4.4-6"): ("feast_of_the_birth_of_st_john_the_forerunner",),
    ("p515.029", "Mark 8.27-9.13"): ("transfiguration_of_our_lord",),
    ("p515.058-059", "Mark 9.1-13"): ("transfiguration_of_our_lord",),
    ("p518.084", "Hosea 10.12"): ("twelve_prophets_hosea_amos",),
    # The Atom generals' day where the table serves the source's own readings (packed with
    # the Sukiasians and the Presentation): its Wisdom is p464.051, not the Princes' p536.047.
    ("p464.051-052", "Wisdom 6.11-20"): ("atom",),
    # Sunday propers whose day always carries a second observance; the print heads the Sunday.
    ("p509.080", "Isaiah 1.2-15"): ("third_sunday_after_pentecost",),
    ("p526.001", "Mark 4.35-41"): ("third_sunday_of_the_assumption",),
    # The Song of Songs' Armenian addition (DECIDED): the proper's own Song reading, printed
    # exactly or paired with another line by the readings, carries the addition.
    ("p523.019-020", "Song of Solomon 4.9-15"): ("assumption_of_the_holy",
                                                 "fourth_day_of_assumption",
                                                 "seventh_day_of_assumption"),
    ("p509.024-025", "Song of Solomon 8.14"): ("virgins_nune_and_mane",),
    ("p537.013-014", "Song of Solomon 8.14"): ("virgins_thecla_barbara_and_pelagia",),
    ("p544.027-028", "Song of Solomon 8.14"): (
        "virgins_juliana_and_basilla", "virgins_juliana_and_basilla_with_abraham_and_khoren",
        "virgins_juliana_and_basilla_with_indes_domna_and_clericus"),
    # Palm Sunday's morning cento; the readings pair the source's 6.9-11 with the Second Palm
    # Sunday's 6.9-8.13 (p498.060), which its own day serves as printed.
    ("p471.058-059", "Song of Solomon 6.9-11"): ("palm_sunday",),
    # The source's Daniel/Azariah composite, which no printed range is near: the print reads
    # Daniel 3.1-90 at the lamplighting of Great Saturday and of the eve of the Theophany.
    ("p480.060-065", "Daniel 3.1-23, Azariah. 1-68"): ("great_saturday",),
    ("p550.066-067", "Daniel 3.1-23, Azariah. 1-68"): ("eve_of_the_nativity",),
}

# Lines with no exact reading that need no row: nothing served is to change for them.
UNREGISTERED = {
    "p486.036-037": "James 2.14-26, served so: the print's second digit is damaged and its "
                    "incipit «Զինչ օգուտ իցէ» is 2:14 (errata section 5)",
    "p461.088-089": "Sts. Gordius, Polyeuctus and Grigoris: #103 is closed, settled by "
                    "inferred rule IR-24, which reads their proper beside the canon named "
                    "before them",
    "p471.024": "the same reading as p471.012, read again at the day's other service",
    "p475.027": "the Prayer of Jonah as a canticle of the Great Thursday penitents' order; "
                "not a reading the engine serves",
}
FIRST_YEAR, LAST_YEAR = 1924, 2532


def source_citation(served: str) -> str:
    """A served (NKJV-headed) citation in the source's heads."""
    head, _, tail = served.rpartition(" ")
    return f"{_SOURCE_HEAD.get(head, head)} {tail}"


# --------------------------------------------------------------------------- register

def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(COLUMNS) + "\n")
        for r in rows:
            f.write("\t".join(r[c] for c in COLUMNS) + "\n")


def projection(rows: list[dict]) -> dict:
    """The shipped substitutions: the register's rows that change what is served."""
    subs = [{"line": r["line"], "ids": r["ids"].split("|"), "from": r["from"], "to": r["to"]}
            for r in rows if r["from"] != r["to"]]
    return {"meta": {"source": "docs/sources/print-serve.tsv (python -m dev.print_pass.serve)",
                     "substitutions": len(subs)},
            "substitutions": subs}


def render_json(rows: list[dict]) -> str:
    return json.dumps(projection(rows), ensure_ascii=False, indent=1) + "\n"


# --------------------------------------------------------------------------- the draft

def _one_year(year: int) -> dict:
    from armenian_lectionary import engine
    from armenian_lectionary.print_citations import PrintCitations
    engine._PRINT_CITATIONS = PrintCitations()          # the source's citations
    out: dict = {}
    d = datetime.date(year, 1, 1)
    while d.year == year:
        r = engine.compute_armenian_lectionary(d)
        e = out.setdefault((tuple(printed(r)), tuple(r["ObservanceIds"])),
                           [0, d.isoformat()])
        e[0] += 1
        d += datetime.timedelta(days=1)
    return out


def source_days(first: int = FIRST_YEAR, last: int = LAST_YEAR) -> dict:
    """``{(served readings, observance ids): [days, first date]}``, with no substitution."""
    agg: dict = {}
    with ProcessPoolExecutor() as pool:
        for res in pool.map(_one_year, range(first, last + 1), chunksize=8):
            for k, (n, iso) in res.items():
                e = agg.setdefault(k, [0, iso])
                e[0] += n
                e[1] = min(e[1], iso)
    return agg


def _ordinal(line: str) -> int:
    return int(line[1:4]) * 100 + int(line[5:8])      # a page has fewer than 100 lines


def _span(cell: str) -> tuple[str, str]:
    a, _, b = cell.partition("-")
    return (a, a) if not b else (a, b if b.startswith("p") else a[:5] + b)


def _keyed(table: dict, cell: str, frm: str, default=None):
    """``table``'s entry for (line, the source's citation), else for the line."""
    return table.get((cell, frm), table.get(cell, default))


def partial(cell: str, frm: str) -> str:
    """The ``partial`` column of the row for ``cell`` and the source's citation ``frm``."""
    return _keyed(PARTIAL, cell, frm, "")


def target(cell: str, printed: dict, frm: str = "") -> tuple[str, str, str]:
    """(rule, citation served or "" for the source's, note) for a printed line and the
    source's citation ``frm`` paired with it. A ``piece`` serves nothing."""
    r = printed[cell]
    hold = _keyed(HOLDS, cell, frm)
    if hold:
        return "hold", "", hold
    if (cell, frm) in PIECES:
        return "piece", "", PIECES[(cell, frm)]
    if cell in DECIDED:
        return "decided", DECIDED[cell][0], DECIDED[cell][1]
    if cell in EXCERPT:
        return "excerpt", "", EXCERPT[cell]
    start = _span(cell)[0]
    if start in MISPRINTS:
        return "misprint", MISPRINTS[start][1], "errata section 1"
    if not r["to_printed"]:
        return "no-end", "", "the print gives the first verse only"
    return "print", r["citation"], NOTES.get(cell, "")


def _separating_ids(keys: list, other_ids: set, days: dict) -> list[str]:
    """The fewest ids that name every day of ``keys`` and no other day serving the reading.

    Greedy: the id on the most of the days still unnamed, then on the most days in all.
    An id that merely shares a day (the Genocide remembrance, the Annunciation in a
    composite) is never the one picked while the proper's own id names more days."""
    left = list(keys)
    chosen: list[str] = []
    while left:
        weight = defaultdict(lambda: [0, 0])
        for k in left:
            for i in set(k[1]) - other_ids:
                weight[i][0] += 1
                weight[i][1] += days[k][0]
        if not weight:
            raise ValueError(f"no id separates {left[0]}")
        best = max(sorted(weight), key=lambda i: weight[i])
        chosen.append(best)
        left = [k for k in left if best not in k[1]]
    return sorted(chosen)


def _printed_as_served() -> dict[str, str]:
    """``{printed line: the citation it serves}``: a misprinted line serves its meaning."""
    printed: dict[str, str] = {}
    for r in csv.DictReader(open(cli.TABLE, encoding="utf-8"), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        if r["line"] and r["line"] not in printed:
            start = _span(r["line"])[0]
            printed[r["line"]] = served_citation(
                MISPRINTS[start][1] if start in MISPRINTS else r["citation"])
    return printed


def day_gaps(days: dict, table, near: int = 12) -> list[tuple]:
    """Readings a day serves otherwise than its own printed proper does, after ``table``'s
    substitutions: ``[(first date, days, ids, reading, [(line, printed), ...])]``.

    Day first: the day's proper is the window of ``_REGION`` lines that prints the most of
    its served readings exactly. A served reading not printed in that window, with a
    printed line close to it (``near_kind``) within ``near`` lines of the window's anchor,
    is a gap. A copy printed exactly on another day's page does not excuse it: that is
    what kept Adrian's and Theodotus's John 16.1-5 behind the Princes' 16.1-4."""
    printed = _printed_as_served()
    by_citation = defaultdict(list)
    for line, c in printed.items():
        by_citation[c].append(line)
    ranges = {line: parse(c) for line, c in printed.items()}
    gaps = []
    for (readings, ids), (n, first) in days.items():
        # The days hold served (NKJV) heads; the table substitutes in the source's.
        served = [served_citation(c) for c in
                  table.apply([source_citation(r) for r in readings], ids)]
        hits = [(i, _ordinal(line)) for i, r in enumerate(served)
                for line in by_citation.get(r, [])]
        best = None
        for _, o in hits:
            covered = {i for i, o2 in hits if abs(o2 - o) <= _REGION}
            if best is None or len(covered) > len(best[0]):
                best = (covered, o)
        if best is None:
            continue
        covered, anchor = best
        for i, r in enumerate(served):
            rng = parse(r)
            if i in covered or rng is None:
                continue
            cands = [(line, c) for line, c in printed.items()
                     if abs(_ordinal(line) - anchor) <= near and ranges[line]
                     and near_kind(rng, ranges[line])]
            if cands:
                gaps.append((first, n, ids, r, cands))
    return sorted(gaps)


def draft(days: dict | None = None) -> list[dict]:
    """The register as the day-first pairing and the decisions give it."""
    days = days or source_days()
    printed: dict[str, dict] = {}
    for r in csv.DictReader(open(cli.TABLE, encoding="utf-8"), delimiter="\t",
                            quoting=csv.QUOTE_NONE):
        if r["line"]:
            printed.setdefault(r["line"], r)
    # A misprinted line counts as printing what it means.
    as_served = {c: served_citation(MISPRINTS[_span(c)[0]][1] if _span(c)[0] in MISPRINTS
                                    else r["citation"])
                 for c, r in printed.items()}
    ranges = {c: parse(as_served[c]) for c in printed}
    by_citation = defaultdict(list)
    for c, s in as_served.items():
        by_citation[s].append(c)

    # For each day, each reading printed nowhere in the day's own region is paired with
    # the closest near printed line inside it.
    found: dict[tuple[str, str], list] = defaultdict(list)     # (line, from) -> day keys
    for key in days:
        readings, _ids = key
        exact = [c for r in readings for c in by_citation.get(r, [])]

        def support(c):
            return sum(1 for e in exact
                       if e != c and abs(_ordinal(e) - _ordinal(c)) <= _REGION)
        for s in readings:
            if any(support(c) for c in by_citation.get(s, [])):
                continue
            rng = parse(s)
            best = None
            for c in printed:
                if rng is None or ranges[c] is None or not support(c):
                    continue
                k = near_kind(rng, ranges[c])
                if k and (best is None or (k[0], -support(c), c) < best[0]):
                    best = ((k[0], -support(c), c), c)
            if best and (best[1], s) not in NOT_OWN_DAY:
                found[(best[1], s)].append(key)
    for (cell, s), own in OWN_DAY.items():
        mine = [k for k in days if s in k[0] and set(own) & set(k[1])]
        for pair, keys in found.items():
            if pair[1] == s:
                keys[:] = [k for k in keys if k not in mine]
        found[(cell, s)] = mine

    rows = []
    for (cell, s), keys in found.items():
        if not keys or cell in UNREGISTERED:
            continue
        others = [k for k in days if s in k[0] and k not in keys]
        other_ids = set().union(*(k[1] for k in others)) if others else set()
        ids = OWN_DAY.get((cell, s)) or _separating_ids(keys, other_ids, days)
        if set(ids) & other_ids:
            raise ValueError(f"{cell}: {ids} also name a day {s} is not printed for")
        frm = source_citation(s)
        rule, to, note = target(cell, printed, frm)
        to = to if rule == "piece" else to or frm
        if to == frm and rule in ("print", "misprint") and not partial(cell, frm):
            continue
        rows.append({"line": cell, "ids": "|".join(ids),
                     "date": min(days[k][1] for k in keys), "from": frm, "to": to,
                     "rule": rule, "partial": partial(cell, frm), "note": note})
    return sorted(rows, key=lambda r: (_ordinal(r["line"]), r["from"]))


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if print_citations.json is not the register's projection")
    ap.add_argument("--draft", metavar="PATH", help="write a draft register to PATH")
    args = ap.parse_args(argv)
    if args.draft:
        rows = draft()
        write(rows, args.draft)
        print(f"wrote {len(rows)} rows to {args.draft}")
        return 0
    text = render_json(read())
    if args.check:
        with open(PRINT_CITATIONS_PATH, encoding="utf-8") as f:
            same = f.read() == text
        print("print_citations.json is current" if same else
              f"{PRINT_CITATIONS_PATH} is out of date: run python -m dev.print_pass.serve")
        return 0 if same else 1
    with open(PRINT_CITATIONS_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {PRINT_CITATIONS_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
