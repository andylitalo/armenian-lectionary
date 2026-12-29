"""The cases of the day's ``Basis`` (#81, 3.1.0).

    python -m dev.print_pass.basis            # basis_cases.json from the register
    python -m dev.print_pass.basis --check    # exit 1 if the JSON is not current
    python -m dev.print_pass.basis --counts   # the days each case is served on, 1924-2532
    python -m dev.print_pass.basis --days     # write those counts to the register's days

``docs/sources/basis-cases.tsv`` is the register, reviewed by hand: one row per case a
``Basis`` entry can name (``docs/sources/basis-design.md``, section 3). Its columns:

- ``case``: the stable id, ``IR-n.<slug>``, ``print.<slug>`` or ``conflict.<slug>``;
- ``rule``: the inferred rule of a ``rule`` case (``IR-n``, as in ``inferred-rules.md``);
  empty for the others;
- ``kind``: ``print`` (a printed statement no item holds, or a rule's printed tier),
  ``rule`` (a case of an inferred rule) or ``conflict`` (an entry of
  ``unresolved-conflicts.md`` that touches the day);
- ``status``: ``printed`` (``print``), ``inferred`` or ``provisional`` (``rule``, as the
  rule's status in ``inferred-rules.md``), empty for a ``conflict``;
- ``about``: what the case decides: ``readings``, ``citation``, ``services``, ``fast`` or
  ``observances`` (the ``see`` design's ``changes`` words, plus ``citation``);
- ``ref``: the rule whose printed tier a ``print`` case is (``IR-12``), or the section of
  ``unresolved-conflicts.md`` a ``conflict`` cites (a repository path with its anchor);
  empty for a ``rule`` case;
- ``lines``: the case's own printed basis, line ids as the registers write them,
  space-separated; a day adds its own (``engine._serve_basis``);
- ``days``: the days in 1924-2532 that serve the case (``--counts``; the tests hold it);
- ``en``, ``hy``: the explanation, stated by hand. Where ``hy`` is empty the response under
  ``hy`` serves the English with ``text_language: "en"``, never a machine translation;
- ``note``: why, for the reviewer; not served.

``armenian_lectionary/data/basis_cases.json`` is the projection: the cases, and the line ids
of each Second Volume row the engine cites on a day it lays down
(``second_volume_laydown.tsv``'s ``line_ids``, keyed as ``second_volume_cycles.json``).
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
from concurrent.futures import ProcessPoolExecutor

from armenian_lectionary.basis import LINE_ID

from . import __main__ as cli

REGISTER = os.path.join(cli.REPO, "docs", "sources", "basis-cases.tsv")
JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "basis_cases.json")
LAYDOWN = os.path.join(cli.REPO, "docs", "sources", "second_volume_laydown.tsv")
FEAST_ROWS = os.path.join(cli.REPO, "docs", "sources", "second_volume_feast_rows.tsv")
SERVICES = os.path.join(cli.REPO, "docs", "sources", "reading-services.tsv")
OBSERVANCE_NAMES = os.path.join(cli.REPO, "docs", "sources", "print-observance-names.tsv")

# IR-2: the First Volume day line each canon's proper is printed under, for the canons a
# joined day names with their own ids (the joined ids' are print-observance-names.tsv's
# ``canons`` column). A joined day's later canons' readings are those rows'.
CANON_DAYS = {
    "hermit_st_anton": ("p461.003",), "hermit_sts_tryphon_barsauma": ("p461.060",),
    "cyricus_and_his_mother": ("p461.032",), "vahan_of_goghtn": ("p461.048",),
    "eugenia_the_virgin_and_family": ("p462.001",),
    "fathers_athanasius_and_cyril": ("p461.071",), "gregory_the_theologian": ("p462.014",),
    "eugenius_macarius_valerius_candidus": ("p462.028",),
    "andrew_the_general_and_martyrs": ("p527.007",), "sarkis": ("p464.011",),
    "atom": ("p464.046",), "sukiasian": ("p464.060",), "voskian": ("p464.081",),
    "mark_the_bishop_pionius": ("p465.030",), "theodore_the_general": ("p467.041",),
    "cyril_of_jerusalem_cyril_and_anna": ("p468.030",),
    "john_the_patriarch_of_jerusalem": ("p468.091",),
    "nicholas_wonderworker_the_bishop": ("p545.060",),
    "gregory_the_wonderworker": ("p544.001",),
    "gordius_polyeuctus_and_grigoris": ("p461.084",),
}
COLUMNS = ("case", "rule", "kind", "status", "about", "ref", "lines", "days", "en", "hy",
           "note")
KINDS = ("print", "rule", "conflict")
STATUSES = {"print": ("printed",), "rule": ("inferred", "provisional"), "conflict": ("",)}
ABOUT = ("readings", "citation", "services", "fast", "observances")
CONFLICTS = "docs/sources/unresolved-conflicts.md#"
LEAP_ONLY = "04-26"     # section Ք: no Easter of its own, the first letter of ՔՓ
FIRST_YEAR, LAST_YEAR = 1924, 2532


def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def render(rows: list[dict]) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n"
                   for r in [dict(zip(COLUMNS, COLUMNS))] + rows)


def check(rows: list[dict]) -> list[str]:
    """What is wrong with the register's rows: an empty list if nothing."""
    problems = []
    seen = set()
    for r in rows:
        cid, kind = r["case"], r["kind"]
        if list(r) != list(COLUMNS):
            problems.append(f"{cid}: columns {list(r)}")
            continue
        if cid in seen:
            problems.append(f"{cid}: twice")
        seen.add(cid)
        if kind not in KINDS:
            problems.append(f"{cid}: kind {kind!r}")
            continue
        prefix = {"rule": f"{r['rule']}.", "print": "print.", "conflict": "conflict."}[kind]
        if not cid.startswith(prefix) or not re.fullmatch(r"[a-z0-9-]+", cid[len(prefix):]):
            problems.append(f"{cid}: a {kind} case's id is {prefix}<slug>")
        if (kind == "rule") != bool(re.fullmatch(r"IR-\d+", r["rule"])):
            problems.append(f"{cid}: rule {r['rule']!r}")
        if r["status"] not in STATUSES[kind]:
            problems.append(f"{cid}: status {r['status']!r} for a {kind} case")
        if r["about"] not in ABOUT:
            problems.append(f"{cid}: about {r['about']!r}")
        want_ref = {"print": r"(IR-\d+)?", "conflict": re.escape(CONFLICTS) + r"\S+",
                    "rule": ""}[kind]
        if not re.fullmatch(want_ref, r["ref"]):
            problems.append(f"{cid}: ref {r['ref']!r}")
        if any(not re.fullmatch(LINE_ID, x)
               for x in r["lines"].split()):
            problems.append(f"{cid}: lines {r['lines']!r}")
        if not r["days"].isdigit():
            problems.append(f"{cid}: days {r['days']!r}")
        if not r["en"]:
            problems.append(f"{cid}: no en text")
    return problems


def _next_md(md: str) -> str:
    d = datetime.date(2023, int(md[:2]), int(md[3:])) + datetime.timedelta(days=1)
    return f"{d.month:02d}-{d.day:02d}"


def second_volume_rows(path: str = LAYDOWN) -> dict:
    """``{easter md: {date: line ids, or {"common": ..., "leap": ...}}}``: each row's
    ``line_ids`` of a Second Volume register (the laydown's, empty for a row an inferred
    rule sets, or ``second_volume_feast_rows.tsv``'s), keyed as
    ``dev/build_cycles_from_laydown.py`` keys ``second_volume_cycles.json``: a common year
    reads its own section, a leap year January and February from the next one's."""
    sections: dict = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            sec = sections.setdefault(row["easter_md"] or LEAP_ONLY, {"both": {}, "leap": {}})
            sec[row["parity"]][row["date"]] = row["line_ids"].split()
    out = {}
    for md in sorted(k for k in sections if k != LEAP_ONLY):
        own, first = sections[md], sections[_next_md(md)]
        common = dict(own["both"])
        leap = {d: c for d, c in {**first["both"], **first["leap"]}.items() if d < "03"}
        leap.update({d: c for d, c in {**own["both"], **own["leap"]}.items() if d >= "03"})
        cyc = {}
        for date in sorted(set(common) | set(leap)):
            c, lp = common.get(date), leap.get(date)
            cyc[date] = c if c == lp else {"common": c, "leap": lp}
        out[md] = cyc
    return out


def projection(rows: list[dict] | None = None) -> dict:
    rows = read() if rows is None else rows
    problems = check(rows)
    if problems:
        raise ValueError("basis-cases.tsv: " + "; ".join(problems))
    cases = {r["case"]: {"kind": r["kind"], "rule": r["rule"] or None,
                         "status": r["status"] or None, "about": r["about"],
                         "ref": r["ref"] or None, "lines": r["lines"].split(),
                         "en": r["en"], "hy": r["hy"]}
             for r in rows}
    return {"cases": cases, "second_volume_rows": second_volume_rows(),
            "second_volume_feast_rows": second_volume_rows(FEAST_ROWS),
            **joined_canons()}


def joined_canons() -> dict:
    """IR-2's data: ``canon_days`` (canon id -> the day lines its proper is printed
    under, a joined id's in its canons' order) and ``day_readings`` (each of those day
    lines -> the citations its rows print, psalms and repeats left out)."""
    canon_days = {k: list(v) for k, v in CANON_DAYS.items()}
    with open(OBSERVANCE_NAMES, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["canons"]:
                canon_days[r["id"]] = [x.strip() for x in r["canons"].split(";")]
    days = {x for v in canon_days.values() for x in v}
    readings: dict = {}
    with open(SERVICES, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["day"] in days and r["item"] != "psalm" and not r["repeat_of"]:
                readings.setdefault(r["day"], []).append(r["citation"])
    missing = days - set(readings)
    if missing:
        raise ValueError(f"no rows under the canon days {sorted(missing)}")
    return {"canon_days": dict(sorted(canon_days.items())),
            "day_readings": dict(sorted(readings.items()))}


def render_json(data: dict) -> str:
    out = ['{"meta": {"source": "docs/sources/basis-cases.tsv (python -m dev.print_pass.basis)"'
           f', "cases": {len(data["cases"])}}},', '"cases": {']
    items = list(data["cases"].items())
    for i, (k, v) in enumerate(items):
        out.append(json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
                   + ("," if i < len(items) - 1 else ""))
    out.append("},")
    keys = [k for k in data if k != "cases"]
    for n, key in enumerate(keys):
        out.append(json.dumps(key) + ": {")
        rows = list(data[key].items())
        for i, (k, v) in enumerate(rows):
            out.append(json.dumps(k, ensure_ascii=False) + ": "
                       + json.dumps(v, ensure_ascii=False)
                       + ("," if i < len(rows) - 1 else ""))
        out.append("}," if n < len(keys) - 1 else "}")
    out.append("}")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- the counts

def _one_year(year: int) -> Counter:
    from armenian_lectionary.engine import compute_armenian_lectionary
    out: Counter = Counter()
    d = datetime.date(year, 1, 1)
    while d.year == year:
        for e in compute_armenian_lectionary(d)["Basis"] or ():
            if "case" in e:
                out[e["case"]] += 1
        d += datetime.timedelta(days=1)
    return out


def counts(first: int = FIRST_YEAR, last: int = LAST_YEAR) -> Counter:
    """``{case: days}``: the days in ``first``-``last`` whose ``Basis`` names each case."""
    total: Counter = Counter()
    with ProcessPoolExecutor() as pool:
        for c in pool.map(_one_year, range(first, last + 1), chunksize=8):
            total.update(c)
    return total


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if the JSON is not the register's projection")
    ap.add_argument("--counts", action="store_true",
                    help="print the days each case is served on, 1924-2532, beside the "
                         "register's; exit 1 if any differs")
    ap.add_argument("--days", action="store_true",
                    help="write the days each case is served on to the register")
    args = ap.parse_args(argv)
    rows = read()
    if args.counts or args.days:
        found = counts()
        for r in rows:
            print(f"{r['case']}\t{r['days']}\t{found.get(r['case'], 0)}")
        unknown = set(found) - {r["case"] for r in rows}
        if unknown:
            print(f"served but not in the register: {sorted(unknown)}")
            return 1
        if args.days:
            for r in rows:
                r["days"] = str(found.get(r["case"], 0))
            with open(REGISTER, "w", encoding="utf-8", newline="") as f:
                f.write(render(rows))
            print(f"wrote {REGISTER}")
            return 0
        differ = [r["case"] for r in rows if r["days"] != str(found.get(r["case"], 0))]
        if differ:
            print(f"{len(differ)} cases differ from the register's days: {differ}; "
                  "run python -m dev.print_pass.basis --days")
            return 1
        return 0
    text = render_json(projection(rows))
    if args.check:
        with open(JSON, encoding="utf-8") as f:
            same = f.read() == text
        print("basis_cases.json is current" if same else
              f"{JSON} is out of date: run python -m dev.print_pass.basis")
        return 0 if same else 1
    with open(JSON, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
