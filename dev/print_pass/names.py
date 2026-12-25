"""The Armenian observance names, checked against the printed Տօնացոյց (issue #100).

``docs/sources/print-observance-names.tsv`` holds one row per commemoration id of
``dev/observance_name_review.tsv``: the Armenian name we serve (``approved_hy``), the print's
wording of the same observance (``print_hy``) and the lines it stands on, a class saying how
the two differ, and, on a row this check corrected because sacredtradition.am slipped and the
print governs, the name served before (``was_hy``). On a joined id, one id for canons the First
Volume gives apart, each with readings of its own (most often a Second Volume row's «A, - և B»;
November 25's «Գրիգորի եւ Նիկողայոսի», p568.018, joins them with «եւ»), ``canons`` lists the
First Volume printed day of each canon (the register's ``day``, its heading line), in the
print's order, joined by ``; ``; it is empty on every other id. Every row that marks a join
must list them (``needs_canons``). ``dev/print_pass/own_days.py`` reads it, so
that a date carrying a joined id counts for each of its canons. The table is curated by hand;
this module checks it.

    python -m dev.print_pass.names [--bookwide PATH] [--check]

The report lists the exceptions (every row outside classes S, O and H) and the lines whose
OCR readings disagree inside the print's wording, which want a look at the page image.
``--check`` exits 1 if the table disagrees with the review TSV, with the book text, or with
its own classes. Without the book text (``text.bookwide_path``) the book checks are skipped.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import os
import re
import sys
from dataclasses import dataclass

from . import text

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = os.path.join(REPO, "docs", "sources", "print-observance-names.tsv")
REVIEW = os.path.join(REPO, "dev", "observance_name_review.tsv")
COLUMNS = ("id", "class", "approved_hy", "print_hy", "lines", "was_hy", "note", "canons")

# How the served name differs from the print's wording. S, O and H are computed by
# ``classify``; the rest are a reviewer's reading and cannot be computed.
CLASSES = {
    "S": "same, but for punctuation, case and the conjunction եւ",
    # The fuzzy match (``_spelled_alike``) also passes real slips (Թէոդորիտեայ/Թէոդիտեայ,
    # Անդրիանոսի/Ադրիանոսի, Գրափոսի/Եւգրափոսի): O says the spelling is close, and a
    # reviewer confirms by hand that it is not a slip. The class cannot catch one.
    "O": "close spelling, confirmed by hand: ո/օ, ե/է, the print's ը, an inflection, "
         "a transliteration",
    "H": "differs only by conventions: the print's «Սրբոցն», «Տօն է», «եւ այլն», or our "
         "dating «(325 թ.)»",
    "D1": "our name adds words the print does not have",
    "D2": "our name changes the print's words, numbers or order, or lacks some",
    "C": "an engine composite: two canons the print gives separately",
    "A": "not in the print (a modern commemoration, or one the print does not keep)",
    "N": "should be in the print, not found",
}
COMPUTED = ("S", "O", "H")
WITHOUT_PRINT = ("A", "N")
# A ``print_hy`` taken from more than one place (a heading and the sentence that names the
# day, or the two canons of a composite) joins the pieces with this. Each piece must stand
# on the row's lines, in order.
GAP = " … "

_PUNCT = re.compile(r"[.,։՝`՛՚'\"()\[\]:;—–‘’«»*·…]|\s-\s|^-|-$")
# The honorifics and formulas the print adds or drops by convention: its Second Volume rows
# leave out «Սրբոցն», its First Volume headings say «Տօն է» and «Յիշատակ է».
_HONORIFIC = frozenset({
    "սուրբ", "սրբոյ", "սրբոյն", "սրբոց", "սրբոցն", "սրբուհւոյ", "սրբուհի",
    "տօն", "է", "յիշատակ", "կանոն", "մերոյ", "մերոց",
})
_ETC = "եւայլն"
# Armenian numerals standing alone, as in «Բ կիւրակէ», read as the ordinal the print spells.
_ORDINALS = {"Ա": "առաջին", "Բ": "երկրորդ", "Գ": "երրորդ", "Դ": "չորրորդ", "Ե": "հինգերորդ",
             "Զ": "վեցերորդ", "Է": "եօթներորդ", "Ը": "ութերորդ", "Թ": "իններորդ",
             "Ժ": "տասներորդ"}


_YEAR = re.compile(r"\(\d+ թ\.\)")


def tokens(name: str) -> list[str]:
    """The words of a name, lower-cased, without punctuation, the conjunction եւ, our dating
    «(325 թ.)», the ը the print inserts inside a word at a syllable break (վըկայ, բժըշկ),
    or its «՚ի» before a word in յ- («՚ի յԱննայէ»). «Ս.» reads as «սուրբ»."""
    s = _YEAR.sub(" ", name.replace("և", "եւ").replace("ՙ", "՚"))
    words = []
    for w in _PUNCT.sub(" ", s).split():
        w = _ORDINALS.get(w, w).lower()
        w = w[0] + w[1:].replace("ը", "") if len(w) > 2 else w
        words.append("սուրբ" if w == "ս" else w)
    out: list[str] = []
    for i, w in enumerate(words):
        if w == "այլն" and out and out[-1] == "եւ":
            out[-1] = _ETC
        elif not (w == "ի" and i + 1 < len(words) and words[i + 1].startswith("յ")):
            out.append(w)
    return [w for w in out if w != "եւ"]


def _fold(word: str) -> str:
    return word.replace("օ", "ո").replace("է", "ե").replace("իւ", "ու")


def _spelled_alike(a: str, b: str) -> bool:
    a, b = _fold(a), _fold(b)
    if a == b:
        return True
    if min(len(a), len(b)) >= 4 and (a.startswith(b) or b.startswith(a)):
        return True                                    # an inflection: Յովհաննու/Յովհաննուն
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.65


def _alike(served: list[str], printed: list[str]) -> bool:
    return len(served) == len(printed) and all(map(_spelled_alike, served, printed))


def classify(served: str, printed: str) -> str | None:
    """S, O or H, or None where the difference is more than ``CLASSES`` lets a machine say.

    The whole served name is compared: no commemoration id carries a second component any
    more (the trailing «— Նաւակատիք» notes, which the print does not have, were dropped
    with issue #100, docs section 11a), so one that grows a note reads as a difference."""
    a, p = tokens(served), tokens(printed)
    if a == p:
        return "S"
    if _alike(a, p):
        return "O"
    a2 = [w for w in a if w not in _HONORIFIC]
    p2 = [w for w in p if w not in _HONORIFIC]
    if _ETC in p2:                       # our longer form only expands the print's «եւ այլն»
        p2 = p2[:p2.index(_ETC)]
        a2 = a2[:len(p2)]
    return "H" if _alike(a2, p2) else None


# ---- the book text


def line_ids(spec: str) -> list[str]:
    """``p544.035-038``, ``p468.091-p469.002`` or several such joined by ``; ``, in order.
    Ranges are of line numbers, so they are expanded against the book (``spans``)."""
    return [part.strip() for part in spec.split(";") if part.strip()]


_SPAN = re.compile(r"^(p\d{3})\.(\d{3})(?:-(?:(p\d{3})\.)?(\d{3}))?$")


@dataclass
class Book:
    """The book-wide text: each line's first column, and its other readings if any."""
    first: dict[str, str]
    others: dict[str, str]
    order: list[str]

    def span(self, part: str) -> list[str]:
        m = _SPAN.match(part)
        if not m:
            raise ValueError(f"not a line span: {part!r}")
        start = f"{m.group(1)}.{m.group(2)}"
        end = f"{m.group(3) or m.group(1)}.{m.group(4)}" if m.group(4) else start
        i, j = self.order.index(start), self.order.index(end)
        if j < i:
            raise ValueError(f"span ends before it starts: {part!r}")
        return self.order[i:j + 1]

    def joined(self, part: str) -> str:
        """A span's first-column text, line-final hyphens joined, other breaks a space."""
        out = ""
        for lid in self.span(part):
            s = self.first[lid].strip()
            out = out[:-1] + s if out.endswith("-") else (out + " " + s).strip()
        return out


_BOOK_LINE = re.compile(r"^(p\d{3}\.\d{3})\t([^\t]*)(?:\t(.*))?$")


def load_book(path: str | None = None) -> Book:
    first, others, order = {}, {}, []
    with open(text.bookwide_path(path), encoding="utf-8") as f:
        for raw in f:
            m = _BOOK_LINE.match(raw.rstrip("\n"))
            if m:
                first[m.group(1)] = m.group(2).replace("'", "՚")
                order.append(m.group(1))
                if m.group(3):
                    others[m.group(1)] = m.group(3)
    return Book(first, others, order)


def found_in_print(book: Book, row: dict) -> bool:
    """Whether ``print_hy`` stands, piece by piece and in order, on its lines."""
    hay = " ".join(book.joined(p) for p in line_ids(row["lines"]))
    hay = re.sub(r"\s+", " ", hay)
    at = 0
    for piece in row["print_hy"].split(GAP):
        at = hay.find(piece.strip(), at)
        if at < 0:
            return False
        at += len(piece.strip())
    return True


_READING = re.compile(r"⟪(\w+): (.*?)\s*⟫")


def disputed_lines(book: Book, row: dict) -> list[str]:
    """Lines of the row whose other OCR readings differ from the first column in a word of
    the print's wording."""
    words = set(tokens(row["print_hy"]))
    out = []
    for part in line_ids(row["lines"]):
        for lid in book.span(part):
            first = set(tokens(book.first[lid]))
            for _, reading in _READING.findall(book.others.get(lid, "")):
                if (first ^ set(tokens(reading))) & words:
                    out.append(lid)
                    break
    return out


# ---- the table and its checks


def read_table(path: str = TABLE) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


_CANON = re.compile(r"^p\d{3}\.\d{3}$")
# The print's mark of a join, in the Second Volume's rows: «A, - և B».
_JOIN = re.compile(r"-\s*[եէ]?և|-\s*եւ")
# Joined ids whose class (S) and wording do not say so: the First Volume heading names
# Asdvadzadour with Abraham and Khoren in one sentence (p527.037-040), though each has his
# own readings (p547.090, p548.010); November 25 joins Gregory and Nicholas with «եւ»
# (p568.018), each with his own (p544.001, p545.060).
JOINED_WITHOUT_A_MARK = frozenset({"abraham_and_khoren_moneyless_with_asdvadzadour",
                                   "gregory_and_nicholas_wonderworkers"})


def needs_canons(row: dict) -> bool:
    """A row whose id is joined: a composite (class C), one whose print wording carries the
    print's «- և», or one of ``JOINED_WITHOUT_A_MARK``."""
    return (row["class"] == "C" or bool(_JOIN.search(row["print_hy"]))
            or row["id"] in JOINED_WITHOUT_A_MARK)


def canons(rows: list[dict] | None = None) -> dict[str, list[str]]:
    """``{joined id: [the First Volume printed day of each canon it packs, in order]}``."""
    rows = read_table() if rows is None else rows
    return {r["id"]: line_ids(r["canons"]) for r in rows if r.get("canons")}


def render(rows: list[dict]) -> str:
    lines = ["\t".join(COLUMNS)]
    lines += ["\t".join(r.get(c, "") for c in COLUMNS) for r in rows]
    return "\n".join(lines) + "\n"


def served_names(path: str = REVIEW) -> dict[str, str]:
    """id -> approved_hy for every commemoration id (``is_comm``) the review TSV states."""
    with open(path, encoding="utf-8", newline="") as f:
        return {r["id"]: r["approved_hy"] for r in csv.DictReader(f, delimiter="\t")
                if r["id"] and r["is_comm"] == "x" and r["status"] != "generated"}


def problems(rows: list[dict], served: dict[str, str], book: Book | None = None) -> list[str]:
    """Everything wrong with the table, one line each. Empty when it is consistent."""
    out = []
    ids = [r["id"] for r in rows]
    out += [f"{i}: listed twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    out += [f"{i}: a commemoration id missing from the table" for i in sorted(set(served) - set(ids))]
    for r in rows:
        i, cls = r["id"], r["class"]
        if i not in served:
            out.append(f"{i}: not a commemoration id of the review TSV")
        elif served[i] != r["approved_hy"]:
            out.append(f"{i}: approved_hy differs from the review TSV's {served[i]!r}")
        if cls not in CLASSES:
            out.append(f"{i}: unknown class {cls!r}")
            continue
        if cls in WITHOUT_PRINT:
            if r["print_hy"] or r["lines"]:
                out.append(f"{i}: class {cls} has no print wording")
            continue
        if not (r["print_hy"] and r["lines"]):
            out.append(f"{i}: class {cls} needs the print's wording and its lines")
            continue
        got = classify(r["approved_hy"], r["print_hy"])
        if cls in COMPUTED and got != cls:
            out.append(f"{i}: stated {cls}, computed {got}")
        if cls not in COMPUTED and got == "S":
            out.append(f"{i}: stated {cls}, but the names are the same")
        if r["was_hy"] and r["was_hy"] == r["approved_hy"]:
            out.append(f"{i}: was_hy repeats approved_hy")
        packed = line_ids(r.get("canons", ""))
        if packed and (len(packed) < 2 or len(set(packed)) < len(packed)
                       or not all(_CANON.match(c) for c in packed)):
            out.append(f"{i}: canons must name two printed days at least, once each")
        if needs_canons(r) and not packed:
            out.append(f"{i}: a joined id lists its canons")
        if packed and not needs_canons(r):
            out.append(f"{i}: canons on an id that is not joined")
        if book is not None:
            try:
                if not found_in_print(book, r):
                    out.append(f"{i}: print_hy is not on {r['lines']}")
            except ValueError as e:
                out.append(f"{i}: {e}")
    return out


def corrected(rows: list[dict]) -> list[dict]:
    """Rows whose name this check changed to follow the print."""
    return [r for r in rows if r["was_hy"]]


def exceptions(rows: list[dict]) -> list[dict]:
    """Rows where the served name differs from the print beyond classes S, O and H."""
    return [r for r in rows if r["class"] not in COMPUTED]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--bookwide", help=f"book.bookwide.txt (default ${text.ENV_VAR}, "
                                       f"else {text.DEFAULT_PATH})")
    ap.add_argument("--check", action="store_true", help="exit 1 on any problem")
    args = ap.parse_args(argv)
    rows = read_table()
    path = text.bookwide_path(args.bookwide)
    book = load_book(path) if os.path.exists(path) else None
    found = problems(rows, served_names(), book)

    counts = {c: sum(r["class"] == c for r in rows) for c in CLASSES}
    print(f"{len(rows)} ids: " + ", ".join(f"{c} {n}" for c, n in counts.items() if n))
    fixed = corrected(rows)
    print(f"\n{len(fixed)} names corrected to the print:")
    for r in fixed:
        print(f"  {r['id']}: {r['was_hy']} -> {r['approved_hy']} ({r['lines']})")
    print(f"\n{len(exceptions(rows))} exceptions:")
    for r in exceptions(rows):
        print(f"  {r['class']:2} {r['id']}{' (corrected)' if r['was_hy'] else ''}")
    if book is None:
        print(f"\nno book text at {path}; the book checks were skipped", file=sys.stderr)
    else:
        disputed = [(r["id"], lid) for r in rows if r["lines"] for lid in disputed_lines(book, r)]
        print(f"\n{len(disputed)} lines to check on the page image:")
        for i, lid in disputed:
            print(f"  {lid} ({i})")
    print(f"\n{len(found)} problems" + (":" if found else ""))
    for p in found:
        print("  " + p)
    return 1 if (args.check and found) else 0


if __name__ == "__main__":
    sys.exit(main())
