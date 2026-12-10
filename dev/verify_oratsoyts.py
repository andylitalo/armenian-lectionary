"""Compare the engine's output for one year against a printed Օրացոյց (annual
liturgical calendar), given as the plain text copied out of the publication.

Dev-only. The publication's text is NOT committed (it is the publisher's
copyright); pass the path of your local copy:

    python dev/verify_oratsoyts.py ~/church/resources/antelias_oratsoyts_2025.txt

What a printed Օրացոյց lets us check, per new-calendar day:

* weekday  -- the parse's own sanity check (dates are assigned by sequence);
* tone     -- the day's ձայն (e.g. ԳՁ), against ``Mode.Tone``;
* readings -- the Liturgy readings (``Ճշ. ընթ. (...)``), printed only on days
              with a Divine Liturgy, against ``ReadingsRefs``. The engine also
              serves vigil/Nocturn readings on great feasts, so the printed
              set must be a SUBSET of the engine's, in the engine's order;
* name     -- the day's heading, printed against the engine's ``hy``
              ``Liturgical Day``, reported for reading (wording differs
              legitimately; not scored).

Only the new-calendar (Gregorian) section is read; the old-calendar section
that some editions append (``ՆԱՀԱՆՋ ... Ըստ հին տոմարի``) is skipped.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from armenian_lectionary import compute_armenian_lectionary  # noqa: E402

WEEKDAYS = ["Բշ", "Գշ", "Դշ", "Եշ", "Ուր", "Շբ", "Կիր"]  # Monday=0, as date.weekday()
MONTHS = ["ՅՈՒՆՈՒԱՐ", "ՓԵՏՐՈՒԱՐ", "ՄԱՐՏ", "ԱՊՐԻԼ", "ՄԱՅԻՍ", "ՅՈՒՆԻՍ",
          "ՅՈՒԼԻՍ", "ՕԳՈՍՏՈՍ", "ՍԵՊՏԵՄԲԵՐ", "ՀՈԿՏԵՄԲԵՐ", "ՆՈՅԵՄԲԵՐ", "ԴԵԿՏԵՄԲԵՐ"]

# Printed abbreviation -> the engine's canonical English book head.
BOOKS = {
    "Ծննդ": "Genesis", "Ելք": "Exodus", "Ղեւտ": "Leviticus", "Թուոց": "Numbers",
    "Բ Օրին": "Deuteronomy", "Յս": "Joshua", "Յեսու": "Joshua",
    "Ա Թագ": "1 Samuel", "Բ Թագ": "2 Samuel", "Գ Թագ": "1 Kings", "Դ Թագ": "2 Kings",
    "Բ Մնաց": "2 Chronicles", "Յոբ": "Job", "Առակ": "Proverbs", "Ժող": "Ecclesiastes",
    "Երգ": "Song of Solomon", "Իմաստ": "Wisdom", "Ես": "Isaiah", "Երեմ": "Jeremiah",
    "Բարուք": "Baruch", "Ողբ": "Lamentations", "Եզեկ": "Ezekiel", "Դան": "Daniel",
    "Ովսէ": "Hosea", "Յովէլ": "Joel", "Ամովս": "Amos", "Աբդ": "Obadiah",
    "Յովն": "Jonah", "Միք": "Micah", "Նաւում": "Nahum", "Ամբակ": "Habakkuk",
    "Սոփ": "Zephaniah", "Անգ": "Haggai", "Զաք": "Zechariah", "Մաղաք": "Malachi",
    "Մատթ": "Matthew", "Մարկ": "Mark", "Ղուկ": "Luke", "Ղկ": "Luke", "Յովհ": "John",
    "Գործ": "Acts of the Apostles", "Յակ": "St. James General Epistle",
    "Ա Պետր": "St. Peter's First Epistle General", "Բ Պետր": "St. Peter's Second Epistle General",
    "Բ Պետ": "St. Peter's Second Epistle General",
    "Ա Յովհ": "St. John's First Epistle General", "Բ Յովհ": "St. John's Second Epistle General",
    "Գ Յովհ": "St. John's Third Epistle", "Յուդա": "St. Jude's General Epistle",
    "Հռոմ": "St. Paul's Epistle to the Romans",
    "Ա Կորնթ": "St. Paul's First Epistle to the Corinthians",
    "Բ Կորնթ": "St. Paul's Second Epistle to the Corinthians",
    "Գաղ": "St. Paul's Epistle to the Galatians", "Եփես": "St. Paul's Epistle to the Ephesians",
    "Փիլ": "St. Paul's Epistle to the Philippians", "Կող": "St. Paul's Epistle to the Colossians",
    "Ա Թեսաղ": "St. Paul's First Epistle to the Thessalonians",
    "Ա Թես": "St. Paul's First Epistle to the Thessalonians",
    "Բ Թեսաղ": "St. Paul's Second Epistle to the Thessalonians",
    "Ա Տիմ": "St. Paul's First Epistle to Timothy", "Բ Տիմ": "St. Paul's Second Epistle to Timothy",
    "Տիտ": "St. Paul's Epistle to Titus", "Եբր": "St. Paul's Epistle to the Hebrews",
}

# Page furniture interleaved with the day entries.
_JUNK = re.compile(
    r"^(?:\d+|(?:Օ Լ ?)?(?:(?:%s) \d+|\d+ (?:%s))?|\d+ - Պաշտօնական Օրացոյց \d{4})\s*$"
    % ("|".join(MONTHS), "|".join(MONTHS)), re.M)
_DAY = re.compile(r"(\d{1,2})?\s*(†)?\s*(%s)\.\s*([ԱԲԳԴ])\s?([ՁԿ])\." % "|".join(WEEKDAYS))
_READ = re.compile(r"Ճշ\.\s*ընթ\.\s*\((.*?)\)", re.S)
_CIT = re.compile(r"^(?:((?:[ԱԲԳԴ] )?[^\d\s.]+)\.?\s+)?(\d+)\.(\d+)(?:-(?:(\d+)\.)?(\d+))?$")
_BOOK_AHEAD = r"(?:[ԱԲԳԴ] )?[^\W\d_]+\.?\s+\d"
# Where the day's heading ends and its rubrics begin.
_RUBRIC = re.compile(r"\b(?:Պահք|Օրհ|Հետ|Զկնի|Ի գիշերին|Հրց|Ժմտ|Ճշ|Մնկ|Ընթ)\b|Պահք:")


def clean(text: str) -> str:
    text = re.sub("\u00ad ?", "", text)          # soft hyphens (+ the space the copy adds)
    text = text.split("ՆԱՀԱՆՋ ԹՈՒԱԿԱՆԻՆ")[0]   # new-calendar section only
    start = re.search(r"\nՅՈՒՆՈՒԱՐ\n\(?31 ՕՐ\)?\n", text)
    text = text[start.start():]
    return _JUNK.sub("", text)


def parse_citations(group: str) -> list[dict]:
    """``Առակ. 11.2-11: Ես. 4.2-6: 61.6-7`` -> one dict per reading. A part with
    no book continues the previous one's; a part that does not parse is kept
    with ``error`` set, so it surfaces as a disagreement rather than vanishing."""
    group = re.sub(r"\s+", " ", group)
    group = re.sub(r"(?<=\d)\s*([-.])\s*(?=\d)", r"\1", group)   # "4.2- 6" -> "4.2-6"
    group = re.sub(r"(?<=\d) (?=%s)" % _BOOK_AHEAD, ":", group)     # a colon the print dropped
    out, book = [], None
    for part in (p.strip() for p in re.split(r"[:։]", group)):
        if not part:
            continue
        c = _CIT.match(part)
        if not c:
            out.append({"raw": part, "error": "unparsed"})
            continue
        abbr, sc, sv, ec, ev = c.groups()
        if abbr:
            book = BOOKS.get(abbr, f"?{abbr}")
        out.append({"raw": part, "book": book, "sc": int(sc), "sv": int(sv),
                    "ec": int(ec or sc), "ev": int(ev or sv)})
    return out


def parse(text: str, year: int) -> list[dict]:
    text = clean(text)
    heads = list(_DAY.finditer(text))
    days, date = [], datetime.date(year, 1, 1)
    for i, m in enumerate(heads):
        body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        num, _, wd, t1, t2 = m.groups()
        problems = []
        if WEEKDAYS[date.weekday()] != wd:
            problems.append(f"weekday {wd} != {WEEKDAYS[date.weekday()]}")
        if num and int(num) != date.day:
            problems.append(f"printed day {num}")
        r = _READ.search(body)
        readings = parse_citations(r.group(1)) if r else None
        head = re.sub(r"\s+", " ", body)
        cut = _RUBRIC.search(head)
        days.append({"date": date, "tone": t1 + t2, "great": bool(m.group(2)),
                     "name": head[: cut.start() if cut else 200].strip(" :"),
                     "readings": readings, "problems": problems})
        date += datetime.timedelta(days=1)
    return days


def key(ref: dict) -> tuple:
    return (ref["book"], ref["sc"], ref["sv"], ref["ec"], ref["ev"])


def _overlaps(a: tuple, b: tuple) -> bool:
    """Same book and the two ranges share at least one verse."""
    return a[0] == b[0] and (a[1], a[2]) <= (b[3], b[4]) and (b[1], b[2]) <= (a[3], a[4])


def compare(days: list[dict]) -> dict:
    out = {"days": len(days), "parse_problems": [], "tone_mismatch": [],
           "readings_checked": 0, "readings_exact": [], "readings_subset": [],
           "readings_reordered": [],
           "readings_mismatch": [], "names": []}
    for d in days:
        e = compute_armenian_lectionary(d["date"], language="hy")
        if d["problems"]:
            out["parse_problems"].append((str(d["date"]), d["problems"]))
        if e["Mode"]["Tone"] != d["tone"]:
            out["tone_mismatch"].append((str(d["date"]), d["tone"], e["Mode"]["Tone"]))
        out["names"].append((str(d["date"]), d["name"], e["Liturgical Day"]))
        if d["readings"] is None:
            continue
        out["readings_checked"] += 1
        eng = [(x["book"], x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"])
               for x in e["ReadingsRefs"]]
        printed = [key(r) if "book" in r else r["raw"] for r in d["readings"]]
        row = (str(d["date"]), d["name"][:60], [r["raw"] for r in d["readings"]], e["ReadingsList"],
               e["Source"])
        if printed == eng:
            out["readings_exact"].append(row)
        elif all(p in eng for p in printed):
            idx = [eng.index(p) for p in printed]
            out["readings_subset" if idx == sorted(idx) else "readings_reordered"].append(row)
        else:
            missing = []
            for r, p in zip(d["readings"], printed):
                if p in eng:
                    continue
                near = [x for x in eng if isinstance(p, tuple) and _overlaps(p, x)]
                missing.append((r["raw"], "boundary" if near else "no counterpart"))
            out["readings_mismatch"].append(row + (missing,))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("text", type=Path)
    ap.add_argument("--year", type=int, default=None,
                    help="calendar year (default: the first 4-digit year in the file)")
    ap.add_argument("--json", type=Path, help="write the full comparison here")
    args = ap.parse_args()
    raw = args.text.read_text(encoding="utf-8")
    year = args.year or int(re.search(r"\b(19|20)\d\d\b", raw).group())
    days = parse(raw, year)
    res = compare(days)
    n = res["readings_checked"]
    print(f"{args.text.name}: {res['days']} days parsed for {year}")
    print(f"  parse problems : {len(res['parse_problems'])}")
    print(f"  tone           : {res['days'] - len(res['tone_mismatch'])}/{res['days']} agree")
    print(f"  readings       : {n} printed days; {len(res['readings_exact'])} exact, "
          f"{len(res['readings_subset'])} printed set within engine's, "
          f"{len(res['readings_reordered'])} within it in another order, "
          f"{len(res['readings_mismatch'])} disagree")
    kinds = [k for row in res["readings_mismatch"] for _, k in row[5]]
    print(f"    disagreeing readings: {kinds.count('boundary')} same passage with a different "
          f"first/last verse, {kinds.count('no counterpart')} with no counterpart in the engine")
    for p in res["parse_problems"]:
        print("  PARSE", *p)
    for t in res["tone_mismatch"]:
        print("  TONE ", *t)
    for row in res["readings_reordered"]:
        print(f"  ORDER {row[0]} printed: {row[2]}\n        engine : {row[3]}")
    for row in res["readings_mismatch"]:
        date, name, printed, engine, source, missing = row
        print(f"  READ  {date} [{source}] {name}\n        printed: {printed}\n"
              f"        engine : {engine}\n        not in engine: {missing}")
    if args.json:
        args.json.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
