"""Extract the text of a printed Օրացոյց PDF as Unicode, ready for
``dev/verify_oratsoyts.py``.

Dev-only, and needs PyMuPDF (``pip install pymupdf``), which nothing else in the
repo uses. Pages typeset in ArmSCII-8 fonts (the Antelias editions) come out as
Latin-1 look-alikes and are converted with ``dev/armscii8.py``; pages already in
Unicode (the Etchmiadzin editions) pass through. The choice is made per page.

    python dev/oratsoyts_pdf.py ~/church/resources/oratsoyts/Անթիլիաս/*.pdf

writes ``<name>.txt`` beside each PDF. The PDFs and their text are the
publishers' and are never committed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fitz  # PyMuPDF

sys.path.insert(0, str(Path(__file__).resolve().parent))
from armscii8 import to_unicode  # noqa: E402


def _is_armscii(text: str) -> bool:
    armenian = sum(0x531 <= ord(c) <= 0x58F for c in text)
    lookalike = sum(0xB2 <= ord(c) <= 0xFD for c in text)
    return lookalike > armenian


def extract(pdf: Path) -> str:
    pages = []
    for page in fitz.open(pdf):
        text = page.get_text()
        pages.append(to_unicode(text) if _is_armscii(text) else text)
    return "".join(pages)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pdfs", type=Path, nargs="+")
    for pdf in ap.parse_args().pdfs:
        out = pdf.with_suffix(".txt")
        out.write_text(extract(pdf), encoding="utf-8")
        print(f"{pdf} -> {out}")


if __name__ == "__main__":
    main()
