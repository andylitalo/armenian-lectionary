"""The book heads the engine serves in English: the NKJV's names, not the source's.

The shipped tables (``data/*.json``) keep sacredtradition.am's wording -- "St. Paul's
Epistle to the Romans", "Acts of the Apostles" -- so ``tests/test_regression.py`` still
compares them against the cached ground truth unchanged, and ``book_names_hy.json`` stays
keyed on the heads it was scraped under. The rename happens once, where the result is
assembled (``engine.compute_armenian_lectionary``), after every step that reads a
source head:

* the readings-hash lookups behind the position/eve labels and the observance ids,
* ``engine._localize``, which translates a SOURCE head to Armenian. Armenian heads are
  not keys here, so the rename passes over a translated citation untouched.

Wisdom, Baruch, Judith, 2 Maccabees and Azariah are not in the NKJV and keep their
names; every other served head already matches it.
"""
import re


# Source head -> served (NKJV) head. Issue #77.
NKJV_BOOK_NAMES = {
    "Acts of the Apostles": "Acts",
    "St. Paul's Epistle to the Romans": "Romans",
    "St. Paul's First Epistle to the Corinthians": "1 Corinthians",
    "St. Paul's Second Epistle to the Corinthians": "2 Corinthians",
    "St. Paul's Epistle to the Galatians": "Galatians",
    "St. Paul's Epistle to the Ephesians": "Ephesians",
    "St. Paul's Epistle to the Philippians": "Philippians",
    "St. Paul's Epistle to the Colossians": "Colossians",
    "St. Paul's First Epistle to the Thessalonians": "1 Thessalonians",
    "St. Paul's Second Epistle to the Thessalonians": "2 Thessalonians",
    "St. Paul's First Epistle to Timothy": "1 Timothy",
    "St. Paul's Second Epistle to Timothy": "2 Timothy",
    "St. Paul's Epistle to Titus": "Titus",
    "St. Paul's Epistle to the Hebrews": "Hebrews",
    "St. James General Epistle": "James",
    "St. Peter's First Epistle General": "1 Peter",
    "St. Peter's Second Epistle General": "2 Peter",
    "St. John's First Epistle General": "1 John",
    "St. John's Second Epistle General": "2 John",
    "St. John's Third Epistle": "3 John",
    "St. Jude's General Epistle": "Jude",
}

# A composite citation ("Daniel 3.1-23, Azariah. 1-68") joins its pieces with this.
_PIECE_SEP = ", "


def served_head(head: str) -> str:
    """The head the engine serves for the source's ``head`` (itself if not renamed)."""
    return NKJV_BOOK_NAMES.get(head, head)


def _served_piece(piece: str) -> str:
    for source, served in NKJV_BOOK_NAMES.items():
        if piece.startswith(source + " "):
            return served + piece[len(source):]
    return piece


_SOURCE_HEADS = {served: source for source, served in NKJV_BOOK_NAMES.items()}


def source_citation(citation: str) -> str:
    """``served_citation``'s inverse: a served (NKJV-headed) citation in the source's heads,
    piece by piece (``"Romans 16.17-26"`` -> ``"St. Paul's Epistle to the Romans
    16.17-26"``). What the engine's Armenian translation, keyed on the source's heads, reads."""
    def piece(p: str) -> str:
        for served, source in _SOURCE_HEADS.items():
            if p.startswith(served + " "):
                return source + p[len(served):]
        return p
    return _PIECE_SEP.join(piece(p.strip()) for p in citation.split(_PIECE_SEP))


def served_citation(citation: str) -> str:
    """``citation`` with each piece's source book head replaced by its served head, and
    each run of spaces made one.

    Only the head moves; the chapter.verse tail is copied unchanged. A piece whose head is
    not a source head -- an already-short head, an Armenian one -- keeps it. The spaces are
    the source's: it types Great Friday's ``Hebrews  9.11-28`` and ``1 Peter  3.17-20``
    with two, and the shipped table keeps its text.
    """
    return _PIECE_SEP.join(_served_piece(re.sub(r"\s+", " ", p.strip()))
                           for p in citation.split(_PIECE_SEP))
