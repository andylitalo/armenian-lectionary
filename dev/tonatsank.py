"""Read the Etchmiadzin 2020 Տօնացանկ and compare it with the engine and the 2020 Օրացոյց.

    python dev/tonatsank.py PDF --oratsoyts E20            # the counts and every difference
    python dev/tonatsank.py PDF --oratsoyts E20 --write    # (re)write the TSV
    python dev/tonatsank.py PDF --oratsoyts E20 --check    # exit 1 if the TSV is not current
    python dev/tonatsank.py --verify-register              # the TSV alone, no PDF needed

``PDF`` is «Ցանկ Աստուածաշնչեան ամենօրեայ ընթերցումների տեղիների 2020» (Mother See of
Holy Etchmiadzin, 2020; frgarabed/calendar's ``օրացոյց/Էջմիածին/2020 Տօնացանկ.pdf``), or
the text this module's ``extract`` writes for it (``--extract``). ``E20`` is the
maintainer's Etchmiadzin 2020 Օրացոյց (``resources/oratsoyts/Էջմիածին/2020.txt`` or
``.pdf``). Neither file is committed, nor their text: the PDF has no licence, and the
register holds facts only (``docs/sources/traditions-design.md`` section 7): citations as
read, the engine's citation they meet, the Օրացոյց's status on the day, the class, the
page and the PDF's SHA-256.

The Տօնացանկ lists, day by day, the readings «ըստ Հայ Եկեղեցու Ճաշոցի (Վաղարշապատ, 1872
թ.)», weekdays included: one entry per day, its header as an Օրացոյց's («14 Գշ. ԳՁ.»), then
the day's name and its citations, all separated by colons, with no «Ճշ. ընթ.» label. The
day headers, the abbreviations and the citation grammar are the Օրացոյց checker's
(``dev/verify_oratsoyts.py``, imported read-only); this module adds the layout's page
furniture (the running head in title case, «Յունուար»), a citation run that crosses a page
(«Բ» at a page's foot, «Մնաց.» at the next one's head), the abbreviations the Օրացոյցներ do
not use («Օսէէ», «Ամոս», «Բ Մակ.», «Բ օր.»), and a check that every colon-separated part
that looks like a citation is read as one, so none is dropped silently.

The register, ``docs/verification/tonatsank-etchmiadzin-2020.tsv``, has one row per
citation, in the list's order, on every day that lists any; a day with no citation has
one row with ``cited`` empty. The class of a citation the engine does not serve comes
from ``docs/verification/tonatsank-classes.tsv``, reviewed by hand (rows as
``oratsoyts-classes.tsv``'s, ``days`` as ``T20:MM-DD``), else from
``oratsoyts-classes.tsv`` where a row there names no edition; a citation with neither is
unclassified, and ``--write`` stops. So does a parse fault (``faults``): a part read as no
citation, a garbled book, a day out of sequence, or a repair not in ``REPAIRS``.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import csv
import datetime
import hashlib
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dev"))

import oratsoyts_cross_edition as cross  # noqa: E402
import verify_oratsoyts as v  # noqa: E402
from armenian_lectionary import compute_armenian_lectionary  # noqa: E402
from armenian_lectionary.book_names import served_head  # noqa: E402

YEAR = 2020
CODE = "T20"                     # the register's name for this source
SHA256 = "1c51b286f8300e7503650bd4326b75794194652dbb8179cedb69fc92d8f6c1c9"
REGISTER = ROOT / "docs" / "verification" / "tonatsank-etchmiadzin-2020.tsv"
CLASSES_TSV = ROOT / "docs" / "verification" / "tonatsank-classes.tsv"
COLUMNS = ("date", "page", "cited", "engine", "service", "oratsoyts", "class", "note")

# The line that opens each PDF page in a text from ``extract`` (``dev/oratsoyts_pdf.py
# --pages`` writes the same mark).
PAGE_MARK = "\f\n"

# Abbreviations the Տօնացանկ uses and the Օրացոյց checker's table does not, keyed as
# ``verify_oratsoyts.book_of`` keys its own (periods, spaces and «՝» left out).
_EXTRA_BOOKS = {"Օսէէ": "Hosea", "Ամոս": "Amos", "ԲՄակ": "2 Maccabees", "Բօր": "Deuteronomy"}
EXTRA_BOOKS = {abbr: served_head(book) for abbr, book in _EXTRA_BOOKS.items()}

_MONTHS_TITLE = ["Յունուար", "Փետրուար", "Մարտ", "Ապրիլ", "Մայիս", "Յունիս", "Յուլիս",
                 "Օգոստոս", "Սեպտեմբեր", "Հոկտեմբեր", "Նոյեմբեր", "Դեկտեմբեր"]
# The running head in title case, and the month's day count under its heading («(31 օր)»).
_FURNITURE = re.compile(r"^[ \t]*(?:%s|\(\s*\d+\s+օր\s*\))[ \t]*$" % "|".join(_MONTHS_TITLE),
                        re.M)
# A colon-separated part that is a citation: an optional ordinal and one abbreviation
# before chapter.verse, or chapter.verse alone (continuing the previous part's book).
_CITATION = re.compile(r"^(?:[ԱԲԳԴ]\.?\s?)?(?:[^\W\d_]+\.?\s*)?\d+\s*\.\s*\d+"
                       r"(?:\s*-\s*\d+(?:\s*\.\s*\d+)?)?\.?$")
# A comma printed for the abbreviation's period: «Յովն, 4.2» (2020-08-04).
_COMMA = re.compile(r"([^\W\d_]+),\s*(?=\d+\s*\.\s*\d)")
_HAS_VERSE = re.compile(r"\d\s*\.\s*\d")


# ------------------------------------------------------------------ the text

def extract(pdf: Path) -> str:
    """The PDF's text, each page opened by ``PAGE_MARK``. Needs PyMuPDF. The PDF page is
    the printed page here (page 7 is the PDF's seventh)."""
    import fitz  # PyMuPDF  # noqa: E402
    from oratsoyts_pdf import convert_line  # noqa: E402
    out = []
    for page in fitz.open(pdf):
        out.append(PAGE_MARK)
        lines = [[s["text"] for s in line["spans"]]
                 for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]
        for spans in lines:
            out.append(convert_line(spans, False).removesuffix("\n") + "\n")
    return "".join(out)


def read_source(path: Path) -> str:
    """The Տօնացանկ's text with page marks: a PDF is extracted, a text taken as it is."""
    return extract(path) if path.suffix.lower() == ".pdf" else path.read_text(encoding="utf-8")


def clean_page(text: str) -> str:
    """One page's text without its furniture: the Օրացոյց checker's cleaning (page numbers,
    the year, capitals' running heads, the signature «2 - Ճաշու - 2020», soft hyphens),
    then the title-case running head and the month's day count."""
    return _FURNITURE.sub("", v.clean(text))


# ------------------------------------------------------------------ the parse

def book_of(abbr: str) -> str | None:
    key = re.sub(r"[.\s՝]", "", abbr)
    return v.BOOKS.get(key) or EXTRA_BOOKS.get(key)


def citations(body: str) -> tuple[list[dict], list[str], list[str], list[str]]:
    """A day's body -> (readings, words, unread, repaired). ``readings`` are the colon-separated
    parts that are citations, read by ``verify_oratsoyts.parse_citations`` (a part with
    no book continues the previous one's); ``words`` the other parts (the day's name, a
    note); ``unread`` a part that holds a chapter.verse and is not a citation;
    ``repaired`` each comma printed for an abbreviation's period («Յովն, 4.2»), read as
    the period."""
    body = re.sub(r"\s+", " ", body).strip()
    repaired = [m.group(1) + "," for m in _COMMA.finditer(body)]
    body = _COMMA.sub(r"\1. ", body)
    cits, words, unread = [], [], []
    for part in (p.strip() for p in re.split(r"[:։]", body)):
        if not part:
            continue
        if _CITATION.match(part):
            cits.append(part)
        elif _HAS_VERSE.search(part):
            unread.append(part)
        else:
            words.append(part)
    readings = v.parse_citations(": ".join(cits)) if cits else []
    for r in readings:
        if r.get("book", "").startswith("?"):
            r["book"] = book_of(r["book"][1:]) or r["book"]
    return readings, words, unread, repaired


def parse(text: str, year: int = YEAR) -> list[dict]:
    """One dict per day of ``year``: ``date``, ``page`` (the page its header is on; None
    for a text without page marks), ``tone``, ``great``, ``name``, ``readings`` (None
    where the day lists no citation), ``words``, ``unread`` and ``problems``."""
    pages = text.split(PAGE_MARK) if PAGE_MARK in text else [text]
    paged = PAGE_MARK in text
    if paged and pages[0].strip() == "":
        pages = pages[1:]
    chunks, starts, pos = [], [], 0
    for p in pages:
        c = clean_page(p).rstrip("\n") + "\n"
        starts.append(pos)
        chunks.append(c)
        pos += len(c)
    joined = "".join(chunks)

    def page_at(i: int) -> int | None:
        return bisect.bisect_right(starts, i) if paged else None

    heads = list(v._DAY.finditer(joined))
    heads = heads[v._year_start(heads, year):]
    days, date = [], datetime.date(year, 1, 1)
    for i, m in enumerate(heads):
        if date.year != year:
            break
        end = heads[i + 1].start() if i + 1 < len(heads) else len(joined)
        body = joined[m.end(): end]
        num, _, _, t1, t2 = m.groups()
        wd = v._weekday(m)
        problems = []
        if v.WEEKDAYS[date.weekday()] != wd:
            problems.append(f"weekday {wd} != {v.WEEKDAYS[date.weekday()]}")
        if num and int(num) != date.day:
            problems.append(f"printed day {num}")
        readings, words, unread, repaired = citations(body)
        days.append({"date": date, "page": page_at(m.start()), "tone": t1 + t2,
                     "great": bool(m.group(2)), "name": words[0] if words else "",
                     "readings": readings or None, "words": words, "unread": unread,
                     "repaired": repaired, "problems": problems})
        date += datetime.timedelta(days=1)
    return days


def whole_year(days: list[dict], year: int = YEAR) -> bool:
    """Whether ``days`` runs from January 1 to December 31 of ``year``."""
    return bool(days) and days[0]["date"] == datetime.date(year, 1, 1) \
        and days[-1]["date"] == datetime.date(year, 12, 31)


# ------------------------------------------------------------------ the comparison

def _ranges(ref: dict) -> list[tuple]:
    return [(x["book"], x["start_chapter"], x["start_verse"], x["end_chapter"], x["end_verse"])
            for x in ref["ranges"]]


def _services(e: dict) -> list[str]:
    """The offices that read each of the engine's readings, by index, in the day's order
    and space-separated («morning midday evening» for a reading read three times)."""
    out: list[list[str]] = [[] for _ in e["ReadingsRefs"]]
    for s in e.get("Services") or []:
        for it in s["items"]:
            if it["type"] == "reading" and s["id"] not in out[it["index"]]:
                out[it["index"]].append(s["id"] or "")
    return [" ".join(x) for x in out]


def midday(e: dict) -> list[int]:
    """The indexes of the engine's Midday readings."""
    return [it["index"] for s in e.get("Services") or [] if s["id"] == "midday"
            for it in s["items"] if it["type"] == "reading"]


def status(listed: list, served: list) -> str:
    """How one list of citation keys stands to another: ``exact``, ``within`` (a subset in
    the same order), ``order`` (a subset in another order) or ``disagree``."""
    if listed == served:
        return "exact"
    if all(k in served for k in listed):
        idx = [served.index(k) for k in listed]
        return "within" if idx == sorted(idx) else "order"
    return "disagree"


def match(r: dict, e: dict) -> tuple[str, str, str]:
    """One listed citation against the engine's day: (the engine's citation it is or
    meets, the engine service of that reading, how: ``same``, ``base`` (the print's number
    where the engine serves its 1895 base), ``overlap`` or ``none``)."""
    refs, svc = e["ReadingsRefs"], _services(e)
    if "book" not in r:
        return "", "", "none"
    k = v.key(r)
    for i, ref in enumerate(refs):
        if k in _ranges(ref):
            return ref["printed"], svc[i], "same"
    for i, ref in enumerate(refs):
        if k in cross.keys_of(ref["printed"]):
            return ref["printed"], svc[i], "base"
    for i, ref in enumerate(refs):
        if any(v._overlaps(k, kk) for kk in cross.keys_of(ref["printed"])):
            return ref["printed"], svc[i], "overlap"
    if k[:3] == ("Song of Solomon", 8, 14):
        # The Song of Songs' Armenian addition cited by its place after 8:14: the reading
        # that serves it as chapter 9 («Song of Solomon 4.9-15, Song of Solomon 9.6»).
        for i, ref in enumerate(refs):
            if any(x[0] == "Song of Solomon" and x[1] == 9 for x in _ranges(ref)):
                return ref["printed"], svc[i], "overlap"
    return "", "", "none"


def oratsoyts_days(text: str, year: int = YEAR) -> dict:
    """The Օրացոյց's readings by date (None on a day it prints none)."""
    return {d["date"]: d["readings"] for d in v.parse(text, year)}


def _keys(readings: list | None) -> list:
    return [v.key(r) if "book" in r else r["raw"] for r in readings or []]


def oratsoyts_status(mine: list | None, theirs: list | None) -> str:
    """The Տօնացանկ's list against the Օրացոյց's on one day: ``silent`` (the Օրացոյց
    prints none), ``none`` (the Տօնացանկ lists none), ``exact``, ``more`` (the Օրացոյց's
    list within the Տօնացանկ's, in order), ``fewer`` (the Տօնացանկ's within the
    Օրացոյց's), ``order`` or ``disagree``."""
    if theirs is None:
        return "silent"
    if mine is None:
        return "none"
    a, b = _keys(mine), _keys(theirs)
    if a == b:
        return "exact"
    for name, x, y in (("more", b, a), ("fewer", a, b)):
        s = status(x, y)
        if s == "within":
            return name
    return "order" if sorted(map(str, a)) == sorted(map(str, b)) else "disagree"


def load_register(path: Path = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if not r["date"].startswith("#")]


# The repairs the text needs, each seen on the page image: (date, the part as printed).
REPAIRS = {("2020-08-04", "Յովն,")}


def faults(days: list[dict]) -> list[str]:
    """What the parse left unread or unexplained: a part with a chapter and verse read as
    no citation, a garbled book, a day out of sequence, a repair not in ``REPAIRS``."""
    out = []
    for d in days:
        date = d["date"].isoformat()
        out += [f"{date} PARSE {p}" for p in d["problems"]]
        out += [f"{date} UNREAD {u!r}" for u in d["unread"]]
        out += [f"{date} REPAIRED {u!r}" for u in d["repaired"] if (date, u) not in REPAIRS]
        out += [f"{date} BOOK? {r['raw']!r}" for r in d["readings"] or []
                if "book" not in r or r["book"].startswith("?")]
    return out


def load_classes(path: Path = CLASSES_TSV) -> list[dict]:
    """This source's own class rows, then ``oratsoyts-classes.tsv``'s rows that name no
    edition (a row naming days wins over one that does not, as ``cross.classify`` sorts)."""
    own = cross.load_classes(path)
    return own + [r for r in cross.load_classes() if r["days"] is None]


def draft(days: list[dict], e20: dict,
          classes: list[dict] | None = None) -> tuple[list[list[str]], list[str]]:
    """The register's rows, and the unclassified citations."""
    classes = load_classes() if classes is None else classes
    rows, unclassified = [], []
    for d in days:
        e = compute_armenian_lectionary(d["date"])
        date = d["date"].isoformat()
        theirs = e20.get(d["date"])
        their_keys = _keys(theirs)
        if d["readings"] is None:
            rows.append([date, str(d["page"] or ""), "", "", "",
                         "silent" if theirs is None else "lists", "", ""])
            continue
        for r in d["readings"]:
            cited = cross.fmt(v.key(r)) if "book" in r and not r["book"].startswith("?") \
                else r["raw"]
            eng, svc, how = match(r, e)
            if theirs is None:
                cal = "silent"
            elif ("book" in r and v.key(r) in their_keys) or r["raw"] in their_keys:
                cal = "="
            else:
                cal = "-"
            klass, note = "", ""
            if how == "base":
                klass, note = "numbering", "the print's number; the engine serves its 1895 base"
            elif how in ("overlap", "none"):
                row = cross.classify({"cal": cited, "engine": eng or None},
                                     f"{CODE}:{d['date']:%m-%d}", classes)
                hit = (row["class"], row["note"]) if row else None
                if hit is None:
                    unclassified.append(f"{date} {cited!r} (engine {eng!r})")
                    hit = ("", "")
                klass, note = hit
            rows.append([date, str(d["page"] or ""), cited, eng, svc, cal, klass, note])
    return rows, unclassified


def render(rows: list[list[str]], sha: str = SHA256) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    w.writerow(COLUMNS)
    w.writerow([f"# The Etchmiadzin 2020 Տօնացանկ (PDF sha256:{sha}), against the engine and "
                "the Etchmiadzin 2020 Օրացոյց; written by dev/tonatsank.py --write. cited = the "
                "citation as read (NKJV heads); engine = the engine's citation it is or meets, "
                "empty if none; service = that reading's office; oratsoyts = '=' the Օրացոյց "
                "lists it that day, '-' it lists the day otherwise, 'silent' it lists none, "
                "'lists' (on a row with no citation) it lists readings; class = empty where "
                "the engine serves the citation itself", "", "", "", "", "", "", ""])
    w.writerows(rows)
    return buf.getvalue()


# ------------------------------------------------------------------ the summary

def summary(days: list[dict], e20: dict) -> dict:
    """The days by how the Տօնացանկ's list stands to the engine's readings (``engine
    …``), to its Midday group (``midday …``) and to the Օրացոյց's list (``oratsoyts
    …``), and the days whose tone differs from the engine's."""
    out = collections.defaultdict(list)
    for d in days:
        e = compute_armenian_lectionary(d["date"])
        if d["readings"] is None:
            out["no citation"].append(d)
            continue
        mine = _keys(d["readings"])
        refs = e["ReadingsRefs"]
        eng = [k for ref in refs for k in _ranges(ref)]
        out["engine " + status(mine, eng)].append(d)
        mid = [k for i in midday(e) for k in _ranges(refs[i])]
        out["midday " + status(mine, mid)].append(d)
        out["oratsoyts " + oratsoyts_status(d["readings"], e20.get(d["date"]))].append(d)
    for d in days:
        if compute_armenian_lectionary(d["date"])["Mode"]["Tone"] != d["tone"]:
            out["tone differs"].append(d)
    return out


def report(days: list[dict], e20: dict) -> None:
    s = summary(days, e20)
    n = sum(1 for d in days if d["readings"] is not None)
    print(f"{len(days)} days; {n} list citations, "
          f"{sum(len(d['readings'] or []) for d in days)} citations")
    for k in sorted(s):
        print(f"  {k:22} {len(s[k])}")
    for d in days:
        for p in d["problems"]:
            print("  PARSE", d["date"], p)
        for u in d["repaired"]:
            print("  REPAIRED", d["date"], repr(u), "read as a period")
        for u in d["unread"]:
            print("  UNREAD", d["date"], repr(u))
        for r in d["readings"] or []:
            if "book" not in r or r["book"].startswith("?"):
                print("  BOOK?", d["date"], repr(r["raw"]))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source", nargs="?", type=Path, help="the Տօնացանկ's PDF, or its text")
    ap.add_argument("--oratsoyts", type=Path, help="the Etchmiadzin 2020 Օրացոյց (.txt or .pdf)")
    ap.add_argument("--extract", type=Path, metavar="TXT",
                    help="write the PDF's text, with page marks, here")
    ap.add_argument("--write", action="store_true", help=f"write {REGISTER.relative_to(ROOT)}")
    ap.add_argument("--check", action="store_true", help="exit 1 if the register is not current")
    ap.add_argument("--verify-register", action="store_true",
                    help="check the committed register alone (no PDF)")
    args = ap.parse_args(argv)
    if args.verify_register:
        problems = verify_register(load_register())
        for p in problems:
            print(p)
        print("register ok" if not problems else f"{len(problems)} problems")
        return 1 if problems else 0
    if args.source is None:
        ap.error("the Տօնացանկ's PDF or text is needed")
    text = read_source(args.source)
    if args.extract:
        args.extract.write_text(text, encoding="utf-8")
    sha = (hashlib.sha256(args.source.read_bytes()).hexdigest()
           if args.source.suffix.lower() == ".pdf" else SHA256)
    if sha != SHA256:
        print(f"note: the PDF's SHA-256 is {sha}, not the one the register was read from")
    days = parse(text)
    if not whole_year(days):
        sys.exit(f"{args.source.name}: {len(days)} days parsed for {YEAR}, not the whole year")
    problems = faults(days)
    if args.oratsoyts is None:
        ap.error("--oratsoyts is needed")
    e20 = oratsoyts_days(v.read_edition(args.oratsoyts))
    if not (args.write or args.check):
        report(days, e20)
        return 0
    for p in problems:
        print("FAULT", p, file=sys.stderr)
    rows, unclassified = draft(days, e20)
    for u in unclassified:
        print("UNCLASSIFIED", u, file=sys.stderr)
    out = render(rows, sha)
    if args.check:
        same = REGISTER.exists() and REGISTER.read_text(encoding="utf-8") == out
        if not same:
            print(f"{REGISTER.name} differs from a redraft")
        elif unclassified or problems:
            print(f"{REGISTER.name} matches a redraft, but the text has faults or "
                  "unclassified citations (above)")
        else:
            print("register is current")
        return 0 if same and not unclassified and not problems else 1
    if unclassified or problems:
        return 1
    REGISTER.write_text(out, encoding="utf-8")
    print(f"wrote {REGISTER.relative_to(ROOT)}")
    return 0


# ------------------------------------------------------------------ the register alone

def verify_register(rows: list[dict]) -> list[str]:
    """What the committed register must hold without the PDF: every date of the year once
    or more, in order; a page on every row; a class (a known one) on every citation the
    engine does not serve as listed; and none on one it does."""
    problems = []
    dates = sorted({r["date"] for r in rows})
    want = [(datetime.date(YEAR, 1, 1) + datetime.timedelta(days=i)).isoformat()
            for i in range((datetime.date(YEAR + 1, 1, 1) - datetime.date(YEAR, 1, 1)).days)]
    if dates != want:
        problems.append(f"dates: {len(dates)} of {len(want)}")
    if [r["date"] for r in rows] != sorted(r["date"] for r in rows):
        problems.append("rows out of date order")
    for r in rows:
        where = f"{r['date']} {r['cited']!r}"
        if not r["page"].isdigit():
            problems.append(f"{where}: no page")
        if r["oratsoyts"] not in ("=", "-", "silent", "lists"):
            problems.append(f"{where}: oratsoyts {r['oratsoyts']!r}")
        if r["class"] and r["class"] not in cross.CLASSES:
            problems.append(f"{where}: unknown class {r['class']!r}")
        if r["cited"] and not r["engine"] and not r["class"]:
            problems.append(f"{where}: no engine citation and no class")
    return problems


if __name__ == "__main__":
    sys.exit(main())
