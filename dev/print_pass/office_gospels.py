"""The Gospels the offices read outside the lectionary: the Sunday morning office's
Myrrhbearers' and Healing Gospels (#85, #128), the Rest hour's Gospel and the Liturgy's Last
Gospel.

    python -m dev.print_pass.office_gospels            # the JSON from the register
    python -m dev.print_pass.office_gospels --check    # exit 1 if the JSON is not current
    python -m dev.print_pass.office_gospels --sweep 1924 2532   # the counts, by form
    python -m dev.print_pass.office_gospels --sweep-days 1924 2532   # every day's

``docs/sources/office-gospels.tsv`` is the register, reviewed by hand: one row per Gospel
an office can read, with its ``kind`` (``myrrhbearers``, ``healing``, ``rest_hour``,
``last_gospel``), ``evangelist``,
``extent`` (``whole``, ``burial``, ``resurrection``), the ``tones`` the Ժամագիրք (or, for
the Myrrhbearers', inferred rule IR-29) gives it (none for the Rest hour's and the Last
Gospel, which are read whatever the tone), the ``citation`` served (the 1895's
numbering), its mid-verse ``flags`` and its ranges in the KJV's and Nor Ejmiatsin's numbering
(as ``print-alignment.tsv``), the ``source`` (the book that prints the passage:
``zhamagirk``, ``tonatsooyts`` where the Ժամագիրք prints none, or ``pataragamatoyts``, the
Liturgy book, which the 1915 PDF does not hold), ``lines`` (where it prints it: the 1915
PDF's line ids, the Ժամագիրք's scans 179-452 or the Տօնացոյց's; for the Liturgy book an
edition of ``EDITIONS`` and its pages, ``B1960:p52-53``, the source-prefixed form of the
#81 design; served as ``text_lines``),
``tonatsooyts`` (where the Տօնացոյց prints the same span), the ``days`` it is read on, the
``basis`` of its items and its ``rules``, the inferred rules any of its days rest on. ``tonatsooyts``, ``days``,
``rules`` and ``note`` are evidence and are not served.

The Ժամագիրք line ids (``p304.010``) are those of the research OCR,
``grabar-ocr/runs/zhamagirk_survey/root/data/verified_lines``: two engines, no reviewed
layout. The page is the scan page of the same 1915 Jerusalem PDF as the Տօնացոյց's ids,
whose own pages (453-631) the Ժամագիրք's (179-452) do not overlap.

The rules that choose a row on a Sunday are ``armenian_lectionary.office_gospels``'s; the
days the Healing Gospel gives way to are stated here (``DOMINICAL``, ``CROSS``): the
Ժամագիրք's own list of the dominical feasts (p232.064-070), on which its rubric reads the
day's readings instead (p304.010-012), and, by inferred rule IR-32, the Cross feasts its
night rubric names beside them (p216.010). The Last Gospel's withheld days are stated here
(``LAST_GOSPEL_WITHHELD``), and which days have a Liturgy is
``armenian_lectionary.office_gospels.LITURGY_SERVICES`` (inferred rule IR-33, proposed). The
alignment needs no witness: every range is either
the alignment register's own entry for the same citation, or lies inside its entries that
number the verses alike in all three Bibles, and is then numbered alike itself.

``armenian_lectionary/data/office_gospels.json`` is the projection. Evidence and decisions:
``docs/sources/inferred-rules.md`` (IR-29 to IR-33) and
``docs/sources/tonatsooyts-reading-services.md``, "The Sunday office Gospels" and "The Rest
hour's Gospel and the Last Gospel".
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import re
import sys
from collections import Counter

from armenian_lectionary import engine
from armenian_lectionary import office_gospels as og
from . import __main__ as cli
from . import align as al
from . import align_witness

REGISTER = os.path.join(cli.REPO, "docs", "sources", "office-gospels.tsv")
JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "office_gospels.json")
ALIGNMENT = os.path.join(cli.REPO, "armenian_lectionary", "data", "print_alignment.json")
COLUMNS = ("id", "kind", "evangelist", "extent", "tones", "citation", "flags", "kjv",
           "kjv_fit", "ne", "ne_fit", "source", "lines", "tonatsooyts", "days", "basis",
           "rules", "note")
SOURCES = ("zhamagirk", "tonatsooyts", "pataragamatoyts")
KINDS = ("myrrhbearers", "healing", "rest_hour", "last_gospel")
# The kinds read whatever the weekday and the tone: one row each, served by its own key.
EVERY_DAY = ("rest_hour", "last_gospel")
EXTENTS = ("whole", "burial", "resurrection")
# The editions of the Liturgy book (Պատարագամատոյց) a ``pataragamatoyts`` row cites, by the
# prefix its ``lines`` give them: the place and the year, as grabar-ocr's ``J1915`` and the
# calendars' ``E2027`` (the #81 design, docs/sources/basis-design.md). The 1915 PDF has no
# Liturgy book, so the Last Gospel is cited from these, by edition and page, never by line.
EDITIONS = {
    # Missakian, Divine Liturgy or Missal of the Apostolic Church of Armenia (Boston,
    # 1960; Grabar and English facing; (c) 1960, cited only; archive.org
    # PataragGrabarEnglish, PDF pp. 54-55). Its rubric, p. 52: «… որ ըստ Յովհաննու
    # (Յվ. Ա.–1–14)», "the first fourteen verses of the First Chapter of the Gospel
    # according to St. John"; the text, p. 53, ends «… լի շնորհօք եւ ճշմարտութեամբ».
    "B1960": "Missakian, Divine Liturgy or Missal of the Apostolic Church of Armenia, Boston 1960",
    # The Divine Liturgy of the Holy Apostolic Church of Armenia (London: Cope and Fenwick,
    # 1908; public domain; archive.org divineliturgyho00churgoog, PDF p. 112). Its rubric
    # is misprinted «Chap. v., 1-18»; it prints 1:1-14, to "full of grace and truth".
    "L1908": "The Divine Liturgy of the Holy Apostolic Church of Armenia, London 1908",
    # Catergian (Gatʻrčʻean), Սրբազան պատարագամատոյցք հայոց (Vienna, 1897; public domain;
    # archive.org GatrcheanPatarag, PDF p. 741), p. 719, l. 1285, the common text's
    # bracketed close: «… որ ըստ Յովհաննու … Ի սկզբանէ էր Բանն, եւն։ Իսկ ի Յինանսն. Եւ
    # իբրեւ ճաշեցին, եւն», the first words only, and in the Fifty Days another Gospel,
    # John 21.15's «Եւ իբրեւ ճաշեցին». Not in a row's ``lines``: it prints no passage.
    "V1897": "Catergian, Srbazan pataragamatoycʻkʻ hayocʻ, Vienna 1897",
}
# The days from Easter the Last Gospel is not served: the Fifty Days, Easter to Pentecost,
# as office_gospels.FIFTY_DAYS. Catergian reads another Gospel then, «Իսկ ի Յինանսն. Եւ
# իբրեւ ճաշեցին, եւն» (V1897 p. 719), named by its first words only (John 21.15, to an end
# no book here gives); Missakian and London print no exception. Withheld, not guessed:
# an open question for the maintainer (tonatsooyts-reading-services.md).
LAST_GOSPEL_WITHHELD = (0, 49)
# The key, Mode.Number % 4, by Evangelist: the tone pairs the Ժամագիրք prints beside the
# Healing Gospels (p304-305) and the Rest and Crucifixion Gospels (p213-224).
TONE_CLASS = {"john": 1, "luke": 2, "mark": 3, "matthew": 0}
MID_VERSE_FLAGS = {"partial-start": "start", "partial-end": "end", "partial-inner": "inner"}

# The dominical feasts, as the Ժամագիրք lists them for the Մաղթանք of the dominical feasts
# (p232.064-069): «թէ Յայտնութեան, թէ Գալստեան, թէ Տնօրէնութեան, թէ Մատնութեան, թէ
# Խաչելութեան, թէ Թաղման, թէ Յարութեան, թէ Համբարձման, թէ Գալստեան Հոգւոյն Սրբոյ, և թէ
# Պայծառակերպութեան». «Գալստեան» is read as Palm Sunday's Coming: the list names the
# Մաղթանք's forms, and the Տօնացոյց sets the Մաղթանք in its «գալստեանն» form for Palm
# Sunday's week, «Զմաղթանքն եւս գալստեանն աստ մինչեւ ՚ի յուրբաթ օրն» (p473.091-092),
# under the canon «Կանոն Գալստեան Քրիստոսի» (p471.039). The Presentation is
# «Տեառնընդառաջ» (p466.078), or the «Քառասնօրեայ» Coming, qualified (p462.050, p462.052;
# the Ժամագիրք p250.045, p372.053, p383.067). «Տնօրէնութեան», between it and the Betrayal,
# is read as Great Thursday. Neither reading changes a served day (tests/test_office_gospels.py): every
# Sunday Presentation has a morning Gospel of its own.
DOMINICAL = {
    "nativity_and_theophany": "Յայտնութեան (p232.065)",
    "palm_sunday": "Գալստեան (p232.066)",
    "great_thursday": "Տնօրէնութեան, Մատնութեան (p232.066-067)",
    "great_friday": "Խաչելութեան, Թաղման (p232.067)",
    "resurrection_of_our_lord": "Յարութեան (p232.068)",
    "ascension_of_our_lord": "Համբարձման (p232.068)",
    "pentecost": "Գալստեան Հոգւոյն Սրբոյ (p232.068-069)",
    "transfiguration_of_our_lord": "Պայծառակերպութեան (p232.069)",
}
# The feasts of the Cross, by inferred rule IR-32: the night rubric names them beside the
# dominical feasts, «Ի հանդիսի տէրունիս կամ ի տօնս խաչի» (p216.010; p204.042), and the
# list gives them a Մաղթանք of their own, «իսկ ի տօնս սրբոյ Խաչի» (p232.070). The Church's
# feasts, named with them at p232.070, are not in the night rubric and are not here.
CROSS = {
    "exaltation_of_the_holy_cross": "p216.010",
    "feast_of_the_holy_cross_of_varag": "p216.010",
    "discovery_of_the_holy_cross": "p216.010",
    "appearance_of_the_holy_cross": "p216.010",
}


# Where the print reads the Myrrhbearers' Gospel after one of the day's morning readings,
# not at the head of the morning: {observance id: the printed citation it follows}. Each
# day's canon says, «Իսկ թէ ՚ի կիւրակէի հանդիպի, Իւղաբերից աւետարանն կարդասցեն», "if it
# falls on a Sunday, they read the Myrrhbearers' Gospel", after the morning song and its
# refrain «Ի վայելչութիւն» that follow Luke 2.15-20 on January 6 (p457.022-029), and after
# Luke 1.26-38 on January 5 (p550.015-021). The eighth day, January 13, prints no Sunday
# rubric, but its morning runs in January 6's order: Luke 2.8-14, the Gloria split, Luke
# 2.15-20, the morning song (p459.046-058). It follows January 6. The refrain on January 6
# is the morning song's; the psalm item Ps 109.3 «Սաղմոս ՃԹ. կցորդ՝ Ի վայելչութիւն» comes
# later there (p457.045-046), and right after the morning song on January 13 (p459.058-059):
# on both days the Myrrhbearers' item, inserted right after the reading, precedes it.
MYRRHBEARERS_AFTER = {
    "eve_of_the_nativity": "Luke 1.26-38",
    "nativity_and_theophany": "Luke 2.15-20",
    "eighth_day_of_nativity": "Luke 2.15-20",
}


def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    for r in rows:
        if tuple(r) != COLUMNS:
            raise ValueError(f"{path}: columns {tuple(r)} are not {COLUMNS}")
    return rows


def _alignment_entries() -> dict:
    with open(ALIGNMENT, encoding="utf-8") as f:
        return {e["served"]: e for e in json.load(f)["entries"] if not e["ids"]}


def _ranges(cell: str, fit_cell: str, numbering: str) -> list[dict]:
    spans = al.parse_cell(cell)
    if not spans:
        raise ValueError(f"no range in {cell!r}")
    fits = al.range_fits(fit_cell, len(spans))
    return [{"usfm": s.code, "start_chapter": s.c1, "start_verse": s.v1, "end_chapter": s.c2,
             "end_verse": s.v2, "numbering": numbering, "fit": f}
            for s, f in zip(spans, fits)]


def _identity(e: dict) -> bool:
    """An alignment entry that numbers its verses alike in all three Bibles."""
    if e["to"] or e["mid_verse"]:
        return False
    ref = engine._parse_citation_ref(e["served"])[0]
    want = (ref["start_chapter"], ref["start_verse"], ref["end_chapter"], ref["end_verse"])
    return all(len(e[c]) == 1 and e[c][0]["fit"] == "exact"
               and (e[c][0]["start_chapter"], e[c][0]["start_verse"],
                    e[c][0]["end_chapter"], e[c][0]["end_verse"]) == want
               for c in ("kjv", "ne"))


def check_alignment(rows: list[dict]) -> list[str]:
    """Each row's flags and ranges against the alignment register: its entry for the same
    citation, or, where it has none, the row lies inside identity entries of the same book
    and is an identity itself."""
    entries = _alignment_entries()
    problems = []
    for r in rows:
        proj = {"mid_verse": [MID_VERSE_FLAGS[f] for f in r["flags"].split(",") if f],
                "kjv": _ranges(r["kjv"], r["kjv_fit"], "kjv"),
                "ne": _ranges(r["ne"], r["ne_fit"], "ne")}
        e = entries.get(r["citation"])
        if e is not None:
            if e["to"] or {k: e[k] for k in proj} != proj:
                problems.append(f"{r['id']}: differs from print_alignment.json's "
                                f"{r['citation']}")
            continue
        ref = engine._parse_citation_ref(r["citation"])[0]
        verses = _verses(ref)
        covered = set()
        for served, x in entries.items():
            xr = engine._parse_citation_ref(served)[0]
            if xr["book"] == ref["book"] and _identity(x):
                covered |= _verses(xr)
        ident = {"served": r["citation"], "to": None, **proj}
        if not verses <= covered or not _identity(ident):
            problems.append(f"{r['id']}: {r['citation']} is not inside identity entries, "
                            "or is not numbered alike")
    return problems


def _verses(ref: dict) -> set:
    """The (chapter, verse) pairs of a range, by the 1895's verse counts."""
    counts = _grabar_counts().get(align_witness.usfm(ref["book"]), {})
    out, c, v = set(), ref["start_chapter"], ref["start_verse"]
    while (c, v) <= (ref["end_chapter"], ref["end_verse"]):
        out.add((c, v))
        v += 1
        if v > counts.get(str(c), 10**6):
            c, v = c + 1, 1
    return out


def _grabar_counts() -> dict:
    """``{USFM: {chapter: last verse}}`` of the 1895 (``tests/data``: no witness needed)."""
    with open(os.path.join(cli.REPO, "tests", "data", "grabar_verse_counts.json"),
              encoding="utf-8") as f:
        return json.load(f)


def check(rows: list[dict]) -> list[str]:
    """The register's own consistency: kinds, extents, the tone key, one row per choice,
    the catalog ids of the days the Healing Gospel gives way to, and the alignment."""
    problems = []
    seen = Counter()
    for r in rows:
        if r["kind"] not in KINDS or r["extent"] not in EXTENTS:
            problems.append(f"{r['id']}: kind {r['kind']!r} or extent {r['extent']!r}")
        if r["evangelist"] not in TONE_CLASS:
            problems.append(f"{r['id']}: evangelist {r['evangelist']!r}")
            continue
        tones = r["tones"].split()
        if r["kind"] in EVERY_DAY:
            if tones or r["extent"] != "whole":
                problems.append(f"{r['id']}: a {r['kind']} Gospel is whole, of no tone")
        elif {(engine.LITURGICAL_MODES.index(t) + 1) % 4 for t in tones} != {
                TONE_CLASS[r["evangelist"]]} or len(tones) != 2:
            problems.append(f"{r['id']}: tones {r['tones']!r} are not {r['evangelist']}'s")
        if r["kind"] == "healing" and (r["extent"] != "whole" or r["basis"] != "rubric"):
            problems.append(f"{r['id']}: a Healing Gospel is whole, basis rubric")
        if r["kind"] == "myrrhbearers" and (r["basis"] != "inferred"
                                            or "IR-29" not in r["rules"].split()):
            problems.append(f"{r['id']}: a Myrrhbearers' Gospel rests on IR-29")
        if r["kind"] == "healing" and r["rules"].split() != ["IR-32"]:
            problems.append(f"{r['id']}: a Healing Gospel gives way by IR-32")
        if r["kind"] == "rest_hour" and (r["basis"], r["rules"], r["source"]) != (
                "rubric", "", "zhamagirk"):
            problems.append(f"{r['id']}: the Rest hour's Gospel is the Ժամագիրք's, by its "
                            "order")
        if r["kind"] == "last_gospel" and (r["basis"], r["rules"], r["source"]) != (
                "inferred", "IR-33", "pataragamatoyts"):
            problems.append(f"{r['id']}: the Last Gospel is the Liturgy book's, on IR-33's "
                            "days")
        if not r["lines"] or not r["citation"]:
            problems.append(f"{r['id']}: no lines or citation")
            continue
        problems += _check_lines(r)
        seen[(r["kind"], r["extent"], r["evangelist"])] += 1
    for k, n in seen.items():
        if n > 1:
            problems.append(f"{k}: {n} rows")
    for ev in TONE_CLASS:
        for kind, extents in (("healing", ("whole",)),
                              ("myrrhbearers", ("whole", "burial"))):
            for x in extents:
                if (kind, x, ev) not in seen:
                    problems.append(f"no {kind} {x} row for {ev}")
        if ev != "matthew" and ("myrrhbearers", "resurrection", ev) not in seen:
            problems.append(f"no myrrhbearers resurrection row for {ev}")
    for kind in EVERY_DAY:
        if sum(n for k, n in seen.items() if k[0] == kind) != 1:
            problems.append(f"not one {kind} row")
    catalog = engine._OBSERVANCE_CATALOG
    for i in (*DOMINICAL, *CROSS, *MYRRHBEARERS_AFTER):
        if i not in catalog:
            problems.append(f"{i}: not an observance id")
    return problems + check_alignment(rows)


def _check_lines(r: dict) -> list[str]:
    """A row's ``lines`` name its ``source``: bare 1915 PDF ids, the Ժամագիրք's on its
    scans 179-452, or, for the Liturgy book, ``EDITIONS`` prefixes with pages."""
    pieces = r["lines"].split("; ")
    if r["source"] == "pataragamatoyts":
        ok = all(re.fullmatch(r"([A-Z]\d{4}):p\d+(-\d+)?", x)
                 and x.split(":")[0] in EDITIONS for x in pieces)
    elif r["source"] in SOURCES:
        ok = all(re.fullmatch(r"p\d{3}\.\d{3}-(\d{3}\.)?\d{3}", x) for x in pieces) and all(
            (r["source"] == "zhamagirk") == (179 <= int(x[1:4]) <= 452) for x in pieces)
    else:
        ok = False
    return [] if ok else [f"{r['id']}: source {r['source']!r} for lines {r['lines']}"]


def entry(r: dict) -> dict:
    ref = engine._parse_citation_ref(r["citation"])
    spans = {k: ref[0][k] for k in engine._SPAN_KEYS}
    return {**spans, "citation": r["citation"], "printed": r["citation"], "kind": r["kind"],
            "ranges": [{k: x[k] for k in engine._SPAN_KEYS} for x in ref],
            "mid_verse": [MID_VERSE_FLAGS[f] for f in r["flags"].split(",") if f],
            "alignment": {"en": _ranges(r["kjv"], r["kjv_fit"], "kjv"),
                          "hy": _ranges(r["ne"], r["ne_fit"], "ne")},
            "extent": r["extent"], "source": r["source"],
            "text_lines": r["lines"].split("; ")}


def projection(rows: list[dict] | None = None) -> dict:
    """``{"gospels": {id: entry}, "myrrhbearers": {form: {tone class: id}}, "healing":
    {tone class: id}, "healing_yields_to": [observance ids], "myrrhbearers_after":
    {observance id: printed citation}, "rest_hour": {"id", "basis"}, "last_gospel": {"id",
    "basis", "withheld": [first, last]}}``. In the Fifty Days,
    Matthew's is read in full: its ``resurrection`` is its ``whole`` row."""
    rows = read() if rows is None else rows
    by = {(r["kind"], r["extent"], r["evangelist"]): r["id"] for r in rows}
    every = {r["kind"]: {"id": r["id"], "basis": r["basis"]} for r in rows
             if r["kind"] in EVERY_DAY}
    myrrh = {x: {} for x in EXTENTS}
    for ev, k in TONE_CLASS.items():
        for x in EXTENTS:
            gid = by.get(("myrrhbearers", x, ev))
            if gid is None and (x, ev) == ("resurrection", "matthew"):
                gid = by[("myrrhbearers", "whole", ev)]
            myrrh[x][str(k)] = gid
    return {"gospels": {r["id"]: entry(r) for r in rows},
            "myrrhbearers": myrrh,
            "healing": {str(k): by[("healing", "whole", ev)] for ev, k in TONE_CLASS.items()},
            "healing_yields_to": sorted((*DOMINICAL, *CROSS)),
            "myrrhbearers_after": MYRRHBEARERS_AFTER,
            "rest_hour": every["rest_hour"],
            "last_gospel": {**every["last_gospel"], "withheld": list(LAST_GOSPEL_WITHHELD)}}


def render_json(data: dict) -> str:
    out = ['{"meta": {"source": "docs/sources/office-gospels.tsv '
           '(python -m dev.print_pass.office_gospels)"' f', "entries": {len(data["gospels"])}}},',
           '"gospels": {']
    items = list(data["gospels"].items())
    for i, (k, v) in enumerate(items):
        out.append(json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
                   + ("," if i < len(items) - 1 else ""))
    out.append("},")
    for key in ("myrrhbearers", "healing"):
        out.append(json.dumps(key) + ": " + json.dumps(data[key], ensure_ascii=False) + ",")
    out.append('"healing_yields_to": ' + json.dumps(data["healing_yields_to"]) + ",")
    out.append('"myrrhbearers_after": ' + json.dumps(data["myrrhbearers_after"]) + ",")
    out.append('"rest_hour": ' + json.dumps(data["rest_hour"]) + ",")
    out.append('"last_gospel": ' + json.dumps(data["last_gospel"]))
    out.append("}")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- the sweep

def sweep(first: int, last: int) -> dict:
    """Each Sunday of ``first``-``last``, served in English: ``{"forms": Counter((kind,
    season, extent, evangelist)), "days": Counter(what the Sunday reads), "none": {kind of
    Sunday: [days, first date]}}``. ``season`` is the Myrrhbearers' form the Sunday's
    distance from Easter gives (``office_gospels.form``; ``sunday`` for the Healing Gospel),
    and ``none`` gathers the Sundays with no office Gospel, by their first observance id."""
    forms, days, none = Counter(), Counter(), {}
    d = datetime.date(first, 1, 1)
    d += datetime.timedelta(days=(6 - d.weekday()) % 7)
    while d.year <= last:
        r = engine.compute_armenian_lectionary(d)
        got = [r["OfficeGospels"][it["index"]] for g in r["Services"]
               for it in g["items"] if it["type"] == "office_gospel"
               and r["OfficeGospels"][it["index"]]["kind"] not in EVERY_DAY]
        season = og.form((d - engine.calculate_gregorian_easter(d.year)).days)
        for g in got:
            forms[(g["kind"], season if g["kind"] == "myrrhbearers" else "sunday",
                   g["extent"], g["id"].split("_")[1])] += 1
        days[tuple(sorted(g["kind"] for g in got))] += 1
        if not got:
            key = (r["ObservanceIds"] or [r["Liturgical Day"]])[0]
            e = none.setdefault(key, [0, d.isoformat()])
            e[0] += 1
        d += datetime.timedelta(days=7)
    return {"forms": forms, "days": days, "none": none}


def sweep_days(first: int, last: int) -> dict:
    """Every day of ``first``-``last``, served in English: ``{"served": Counter((kind,
    group id)), "withheld": Counter(Liturgy days the Last Gospel is withheld on, by
    group), "days": Counter(the Liturgy's group, or the reason a day has none)}``. A day has
    no Liturgy where no group of ``LITURGY_SERVICES`` reads a Gospel: ``midday`` without
    one, or ``none`` (no Midday)."""
    served, withheld, days = Counter(), Counter(), Counter()
    d = datetime.date(first, 1, 1)
    while d.year <= last:
        r = engine.compute_armenian_lectionary(d)
        refs = r["ReadingsRefs"]
        groups = {g["id"]: g for g in r["Services"]}
        liturgy = next((sid for sid in og.LITURGY_SERVICES if sid in groups and any(
            it["type"] == "reading" and refs[it["index"]]["kind"] == "gospel"
            for it in groups[sid]["items"])), None)
        days[liturgy or ("midday-without-a-gospel" if "midday" in groups else "none")] += 1
        for g in r["Services"]:
            for it in g["items"]:
                if it["type"] == "office_gospel":
                    x = r["OfficeGospels"][it["index"]]
                    if x["kind"] in EVERY_DAY:
                        served[(x["kind"], g["id"])] += 1
        offset = (d - engine.calculate_gregorian_easter(d.year)).days
        if liturgy and LAST_GOSPEL_WITHHELD[0] <= offset <= LAST_GOSPEL_WITHHELD[1]:
            withheld[liturgy] += 1
        d += datetime.timedelta(days=1)
    return {"served": served, "withheld": withheld, "days": days}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if the register is inconsistent or the JSON not current")
    ap.add_argument("--sweep", nargs=2, type=int, metavar=("FIRST", "LAST"),
                    help="count the Sundays' office Gospels, by form and Evangelist")
    ap.add_argument("--sweep-days", nargs=2, type=int, metavar=("FIRST", "LAST"),
                    help="count every day's Rest hour and Last Gospels, and the Liturgy days")
    args = ap.parse_args(argv)
    rows = read()
    if args.sweep_days:
        s = sweep_days(*args.sweep_days)
        for key in ("served", "withheld", "days"):
            for k, n in sorted(s[key].items(), key=str):
                print(key, *(k if isinstance(k, tuple) else (k,)), n, sep="\t")
        return 0
    if args.sweep:
        s = sweep(*args.sweep)
        for k, n in sorted(s["forms"].items()):
            print("\t".join(k), n, sep="\t")
        for k, n in sorted(s["days"].items()):
            print("reads", "+".join(k) or "nothing", n, sep="\t")
        for k, (n, iso) in sorted(s["none"].items()):
            print("none", k, n, iso, sep="\t")
        return 0
    problems = check(rows)
    for p in problems:
        print(p, file=sys.stderr)
    text = render_json(projection(rows))
    if args.check:
        with open(JSON, encoding="utf-8") as f:
            same = f.read() == text
        print("office_gospels.json is current" if same else
              f"{JSON} is out of date: run python -m dev.print_pass.office_gospels")
        return 0 if same and not problems else 1
    if problems:
        return 1
    with open(JSON, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
