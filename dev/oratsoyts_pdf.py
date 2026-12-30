"""Extract the text of a printed Օրացոյց PDF as Unicode, ready for
``dev/verify_oratsoyts.py``.

Dev-only, and needs PyMuPDF (``pip install pymupdf``), which nothing else in the
repo uses. Text set in ArmSCII-8 fonts (the Antelias editions, Etchmiadzin 2013,
the running heads of Constantinople 2021) comes out as Latin-1 look-alikes and
is converted with ``dev/armscii8.py``; text already in Unicode passes through.
The choice is made per span (a run of one font), since one page, even one line,
can mix the two. A landscape sheet holding two pages side by side (Etchmiadzin
2018 and 2019, Constantinople 2021) is read as its left page, then its right.

    python dev/oratsoyts_pdf.py ~/church/resources/oratsoyts/Անթիլիաս/*.pdf

writes ``<name>.txt`` beside each PDF (``-o DIR`` writes ``DIR/<name>.txt``
instead). With ``--pages`` each PDF page begins with a line holding only a form feed
(``PAGE_MARK``), which ``dev/verify_oratsoyts.py`` counts to give each day the PDF page
it is printed on (a landscape sheet is one page). The PDFs and their text are the
publishers' and are never committed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fitz  # PyMuPDF

sys.path.insert(0, str(Path(__file__).resolve().parent))
from armscii8 import to_unicode  # noqa: E402


def _letters(text: str) -> tuple[int, int]:
    """(Unicode Armenian letters, ArmSCII-8 look-alike letters) in ``text``. The
    closing guillemet is not counted as a look-alike (of ``ե``): Unicode text
    quotes with it, often as a span of its own."""
    return (sum(0x531 <= ord(c) <= 0x58F for c in text),
            sum(0xB2 <= ord(c) <= 0xFD and c != "»" for c in text))


def _is_armscii(text: str) -> bool:
    armenian, lookalike = _letters(text)
    return lookalike > armenian


def convert_line(spans: list[str], page_is_armscii: bool) -> str:
    """One line's text, its ArmSCII-8 spans converted. A span with letters is
    judged by them; one without (digits, punctuation) goes with the nearest span
    on its line that has letters, else with the page as a whole. Etchmiadzin
    2013's fonts map byte 0xB5 (``բ``) to the Greek mu, not the micro sign."""
    judged = [_is_armscii(s) if any(_letters(s)) else None for s in spans]
    out = []
    for i, span in enumerate(spans):
        armscii = judged[i]
        if armscii is None:
            near = [j for j in range(len(spans)) if judged[j] is not None]
            armscii = judged[min(near, key=lambda j: abs(j - i))] if near else page_is_armscii
        out.append(to_unicode(span.replace("\u03bc", "\u00b5")) if armscii else span)
    return "".join(out)


def _halves(page: fitz.Page) -> list[fitz.Rect | None]:
    """The clip rectangles to read a page by: a landscape sheet is two pages."""
    r = page.rect
    if r.width <= r.height:
        return [None]
    mid = (r.x0 + r.x1) / 2
    return [fitz.Rect(r.x0, r.y0, mid, r.y1), fitz.Rect(mid, r.y0, r.x1, r.y1)]


# The line that opens each PDF page in a text extracted with ``pages=True``.
PAGE_MARK = "\f\n"


def extract(pdf: Path, pages: bool = False) -> str:
    out = []
    for page in fitz.open(pdf):
        if pages:
            out.append(PAGE_MARK)
        for clip in _halves(page):
            lines = [[s["text"] for s in line["spans"]]
                     for block in page.get_text("dict", clip=clip)["blocks"]
                     for line in block.get("lines", [])]
            page_is_armscii = _is_armscii("".join(t for spans in lines for t in spans))
            for spans in lines:   # a span may carry its line's newline itself
                out.append(convert_line(spans, page_is_armscii).removesuffix("\n") + "\n")
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pdfs", type=Path, nargs="+")
    ap.add_argument("-o", "--out-dir", type=Path,
                    help="write the text here instead of beside each PDF")
    ap.add_argument("--pages", action="store_true",
                    help="open each PDF page with a form-feed line (for dev/oratsoyts_serve.py)")
    args = ap.parse_args()
    for pdf in args.pdfs:
        out = (args.out_dir / pdf.name if args.out_dir else pdf).with_suffix(".txt")
        out.write_text(extract(pdf, pages=args.pages), encoding="utf-8")
        print(f"{pdf} -> {out}")


if __name__ == "__main__":
    main()
