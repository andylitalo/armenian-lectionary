"""Gather every Օրացոյց disagreement across editions and class it.

    python dev/oratsoyts_cross_edition.py <dir>/Անթիլիաս/2020.txt ... [--write]

Each argument is one edition's text (or PDF), in a folder named for its publisher
(Անթիլիաս, Էջմիածին, Կոստանդնուպոլիս), as the maintainer keeps them. Every edition is
compared with the engine by `dev/verify_oratsoyts.py`, and every printed citation that is
not among the engine's readings that day becomes an item. An item is keyed by the
calendar's citation and the engine citation it overlaps, if any, so one difference printed
in several years and editions is one row.

Each row's class comes from `docs/verification/oratsoyts-classes.tsv`, the record of the
check (one row per difference, with the print's line where it decides). A citation the
calendar prints as the print does, where the engine serves its 1895 base, is classed
`numbering` without a row. Any other item with no row is listed as unclassified, and the
tool exits 1. With --write the table goes to `docs/verification/oratsoyts-cross-edition.md`.

The calendars' text is the publishers' and is not committed; the table quotes only the
citations.
"""
from __future__ import annotations

import argparse
import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dev"))

import verify_oratsoyts as v  # noqa: E402
from armenian_lectionary import compute_armenian_lectionary  # noqa: E402
from armenian_lectionary.book_names import served_citation  # noqa: E402

CLASSES_TSV = ROOT / "docs" / "verification" / "oratsoyts-classes.tsv"
PRINT_TSV = ROOT / "docs" / "sources" / "print-citations.tsv"
OUT_MD = ROOT / "docs" / "verification" / "oratsoyts-cross-edition.md"

PUBLISHERS = {"Անթիլիաս": ("A", "Antelias"), "Էջմիածին": ("E", "Etchmiadzin"),
              "Կոստանդնուպոլիս": ("C", "Constantinople")}
# The order of the classes in the tables, and what each means.
CLASSES = {
    "our-error": "the engine is wrong; the print and the calendar agree",
    "tonatsooyts-misprint": "the calendar copies a Տօնացոյց misprint the engine corrects "
                            "(registered in `tonatsooyts-errata.md`)",
    "oratsoyts-misprint": "a slip in the calendar: wrong book or chapter, broken citation, "
                          "another day's readings",
    "practice": "the publisher's own reading: a span it prints every year, or a departure "
                "from the print's rubric",
    "question": "the print does not settle it",
    "numbering": "the same reading under another numbering (the print's, the KJV's or the "
                 "1895 base's); not a disagreement",
    "rubric": "not a reading: a rubric the parser took for a citation",
}
_CIT = re.compile(r"^(.+?) (\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?$")


def fmt(k: tuple) -> str:
    """("Isaiah", 1, 2, 1, 15) -> "Isaiah 1.2-15"."""
    b, sc, sv, ec, ev = k
    if (sc, sv) == (ec, ev):
        return f"{b} {sc}.{sv}"
    return f"{b} {sc}.{sv}-{ev}" if sc == ec else f"{b} {sc}.{sv}-{ec}.{ev}"


def keys_of(citation: str) -> list[tuple]:
    """The ranges of an engine citation such as "Song of Solomon 8.14, Song of Solomon 9.1-6"."""
    out = []
    for part in citation.split(", "):
        m = _CIT.match(part.strip())
        if m:
            b, sc, sv, ec, ev = m.groups()
            out.append((b, int(sc), int(sv), int(ec or sc), int(ev or sv)))
    return out


def edition_of(path: Path) -> tuple[str, str]:
    """(code, label) for <publisher>/<year>.txt: ("A20", "Antelias 2020")."""
    code, name = PUBLISHERS.get(path.parent.name, ("?", path.parent.name))
    return f"{code}{path.stem[2:4]}", f"{name} {path.stem}"


def load_print_lines(path: Path = PRINT_TSV) -> dict[str, list[str]]:
    """Citation (as printed, or as served) -> the print's line ids, under the served book
    heads, as the checker names the calendar's citations."""
    lines = collections.defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            for c in {r["served"] or served_citation(r["citation"]), served_citation(r["citation"])}:
                if r["line"] not in lines[c]:
                    lines[c].append(r["line"])
    return lines


def load_classes(path: Path = CLASSES_TSV) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if not r["calendar"].startswith("#")]
    for r in rows:
        if r["class"] not in CLASSES:
            raise ValueError(f"{path.name}: unknown class {r['class']!r} for {r['calendar']!r}")
        r["days"] = set(r["days"].split()) if r["days"] else None
    return rows


def classify(item: dict, ed_day: str, classes: list[dict]) -> dict | None:
    """The row of `classes` for an item printed on ed_day ("A20:06-21"); a row naming days
    wins over one that does not."""
    hits = [r for r in classes if r["calendar"] == item["cal"]
            and (r["engine"] or None) == item["engine"]
            and (r["days"] is None or ed_day in r["days"])]
    hits.sort(key=lambda r: r["days"] is None)
    return hits[0] if hits else None


def items_of(day: dict, e: dict) -> list[dict]:
    """The calendar's citations on one day that are not among the engine's readings."""
    refs = e["ReadingsRefs"]
    eng = [(x["book"], x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"])
           for ref in refs for x in ref["ranges"]]
    printed = [(k, ref["printed"]) for ref in refs for k in keys_of(ref["printed"])]
    out = []
    for r in day["readings"]:
        if "book" not in r:
            out.append({"cal": r["raw"], "engine": None, "base": False})
            continue
        k = v.key(r)
        if k in eng:
            continue
        same = [p for kk, p in printed if kk == k]
        near = same or [p for kk, p in printed if v._overlaps(k, kk)]
        out.append({"cal": fmt(k), "engine": near[0] if near else None, "base": bool(same)})
    return out


def gather(paths: list[Path]) -> tuple[list[str], dict, dict]:
    """(edition codes, groups, per-edition day status by observance id). An edition that
    prints no readings (Etchmiadzin 2017 and 2018) is left out, with a note on stderr."""
    codes, groups, status = [], {}, {}
    for path in paths:
        code, _ = edition_of(path)
        year = int(re.search(r"\b(19|20)\d\d\b", path.stem).group())
        try:
            days = v.parse(v.read_edition(path), year)
        except v.NeedsPyMuPDF as e:
            sys.exit(str(e))
        except ValueError as e:      # no Jan 1 found, or the days out of order
            sys.exit(f"{path}: {e}")
        if all(d["readings"] is None for d in days):
            print(f"{path}: no day prints readings; left out", file=sys.stderr)
            continue
        codes.append(code)
        st = status.setdefault(code, collections.defaultdict(list))
        for day in days:
            if day["readings"] is None:
                continue
            e = compute_armenian_lectionary(day["date"])
            items = items_of(day, e)
            ed_day = f"{code}:{day['date']:%m-%d}"
            oid = e["ObservanceIds"][0] if e["ObservanceIds"] else e["Liturgical Day"]
            st[oid].append((ed_day, {i["cal"] for i in items}))
            for i in items:
                g = groups.setdefault((i["cal"], i["engine"]), {
                    "cal": i["cal"], "engine": i["engine"], "base": i["base"], "days": [],
                    "oids": set(), "ours": {}})
                g["days"].append(ed_day)
                g["oids"].add(oid)
                g["ours"][ed_day] = midday(e)
    return codes, groups, status


def midday(e: dict) -> str:
    """The engine's Midday readings for a day (all its readings if no service is given)."""
    mid = [s for s in e.get("Services") or [] if s["id"] == "midday"]
    idx = [x["index"] for s in mid for x in s["items"]
           if x["type"] == "reading"] or range(len(e["ReadingsRefs"]))
    return "; ".join(e["ReadingsRefs"][j]["printed"] for j in idx)


def cell(g: dict, code: str, status: dict) -> str:
    """What one edition prints on the group's days: their dates where it prints the
    calendar's citation, "=" where it prints the day and agrees with the engine there,
    "·" where it has no readings for the day."""
    mine = [d.split(":")[1] for d in g["days"] if d.startswith(code + ":")]
    if mine:
        return " ".join(mine)
    seen = [cal for oid in g["oids"] for _, cal in status.get(code, {}).get(oid, [])]
    if not seen:
        return "·"
    return "=" if any(not c for c in seen) else "≠"


def build(paths: list[Path]) -> tuple[str, list[str]]:
    classes = load_classes()
    lines = load_print_lines()
    codes, groups, status = gather(paths)
    rows, unclassified = [], []
    tally = collections.defaultdict(collections.Counter)
    day_tally = collections.defaultdict(lambda: collections.defaultdict(set))
    for g in groups.values():
        # One table row per (group, class row), so a citation classed by day splits cleanly.
        by_class = collections.defaultdict(list)
        for d in g["days"]:
            r = None if g["base"] else classify(g, d, classes)
            c = "numbering" if g["base"] else (r["class"] if r else None)
            if not g["base"] and r is None:
                unclassified.append(f"{d} {g['cal']!r} (engine {g['engine']!r})")
            tally[d.split(":")[0]][c or "unclassified"] += 1
            day_tally[d.split(":")[0]][c or "unclassified"].add(d)
            by_class[(c, r["note"] if r else "", r["lines"] if r else "",
                      r["ref"] if r else "")].append(d)
        for (c, note, extra, ref), days in by_class.items():
            sub = dict(g, days=days)
            pl = extra or ", ".join(lines.get(g["cal"]) or lines.get(g["engine"] or "", []))
            rows.append((c or "unclassified", g, sub, pl, note, ref))
    order = list(CLASSES) + ["unclassified"]
    rows.sort(key=lambda r: (order.index(r[0]), -len(r[2]["days"]), r[1]["cal"]))

    out = [
        "# Every Օրացոյց disagreement, edition by edition",
        "",
        "Generated by `dev/oratsoyts_cross_edition.py` from the class record",
        "[`oratsoyts-classes.tsv`](oratsoyts-classes.tsv); do not edit by hand. The method and",
        "the findings are in [`oratsoyts.md`](oratsoyts.md), and each edition's misprints in",
        "[`oratsoyts-errata.md`](oratsoyts-errata.md).",
        "",
        "A row is one citation a calendar prints that is not among the engine's readings that",
        "day, counted once across years and editions. **Print** is the Տօնացոյց's line for the",
        "reading (`docs/sources/print-citations.tsv`), **Ours** what the engine serves: the",
        "overlapping citation, or the day's Midday readings where none overlaps (on the row's",
        "first day). Each edition's column gives the dates (MM-DD) it prints the row's",
        "citation; `=` that it prints the same day (by its first observance) and agrees with",
        "the engine there; `≠` that it prints the day otherwise; `·` that it prints no readings",
        "for it. Editions: " + ", ".join(codes) + " (A Antelias, E Etchmiadzin, C Constantinople;",
        "the number is the year).",
        "",
        "Classes:",
        "",
    ]
    out += [f"- `{c}`: {d}." for c, d in CLASSES.items()]
    out += ["", "## Items by edition and class", "",
            "| Edition | " + " | ".join(CLASSES) + " | Items |",
            "|---|" + "---:|" * (len(CLASSES) + 1)]
    for code in codes:
        t = tally[code]
        out.append(f"| {code} | " + " | ".join(str(t[c] or "") for c in CLASSES)
                   + f" | {sum(t.values())} |")
    tot = collections.Counter()
    for t in tally.values():
        tot.update(t)
    out.append("| **All** | " + " | ".join(f"**{tot[c]}**" for c in CLASSES)
               + f" | **{sum(tot.values())}** |")
    out += ["", "## Days by edition and class", "",
            "A day counts once in each class its citations show (a day can show two).", "",
            "| Edition | " + " | ".join(CLASSES) + " | Disagreeing days |",
            "|---|" + "---:|" * (len(CLASSES) + 1)]
    for code in codes:
        t = day_tally[code]
        out.append(f"| {code} | " + " | ".join(str(len(t[c])) if t[c] else "" for c in CLASSES)
                   + f" | {len(set().union(*t.values())) if t else 0} |")
    for c in order:
        part = [r for r in rows if r[0] == c]
        if not part:
            continue
        out += ["", f"## {c} ({len(part)})", "",
                "| Calendar | Print | Ours | Note | " + " | ".join(codes) + " |",
                "|---|---|---|---|" + "---|" * len(codes)]
        for _, g, sub, pl, note, ref in part:
            ours = g["engine"] or f"the day's: {g['ours'][sub['days'][0]]}"
            note = note + (f" ({ref})" if ref else "")
            out.append(f"| {g['cal']} | {pl} | {ours} | {note} | "
                       + " | ".join(cell(sub, code, status) for code in codes) + " |")
    return "\n".join(out) + "\n", unclassified


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("editions", nargs="+", type=Path,
                    help="<publisher>/<year>.txt (or .pdf) for each edition")
    ap.add_argument("--write", action="store_true", help=f"write {OUT_MD.relative_to(ROOT)}")
    args = ap.parse_args()
    md, unclassified = build(args.editions)
    if args.write:
        OUT_MD.write_text(md, encoding="utf-8")
        print(f"wrote {OUT_MD.relative_to(ROOT)}")
    else:
        print(md)
    for u in unclassified:
        print("UNCLASSIFIED", u, file=sys.stderr)
    sys.exit(1 if unclassified else 0)


if __name__ == "__main__":
    main()
