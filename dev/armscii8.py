"""Convert ArmSCII-8 Armenian text to Unicode.

Dev-only. Older Armenian publications (e.g. the Antelias Օրացոյց) are typeset
in ArmSCII-8 fonts, so text copied out of their PDFs arrives as Latin-1
look-alikes -- ``Î²ÂàÔÆÎàê`` for ``ԿԱԹՈՂԻԿՈՍ``. This maps each such character
back through its byte value. It accepts either form:

* a UTF-8 file of Latin-1 look-alikes (what a PDF copy-paste gives), or
* raw ArmSCII-8 bytes (not valid UTF-8).

    python dev/armscii8.py antelias_2020.txt -o antelias_2020.unicode.txt

ASCII (digits, Latin punctuation, newlines) passes through unchanged, as does
anything already outside the 0xA0-0xFF range.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_LETTERS = "ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌՍՎՏՐՑՒՓՔՕՖ"

# ArmSCII-8 (ARMSCII-8, AST 34.002) high half -> Unicode.
TABLE: dict[int, str] = {
    0xA0: " ", 0xA2: "և", 0xA3: "։", 0xA4: ")", 0xA5: "(", 0xA6: "»", 0xA7: "«",
    0xA8: "—", 0xA9: ".", 0xAA: "՝", 0xAB: ",", 0xAC: "-", 0xAD: "֊", 0xAE: "…",
    0xAF: "՜", 0xB0: "՛", 0xB1: "՞", 0xFE: "՚",
    0xFF: "",   # unassigned; the Antelias PDFs carry it as an invisible glyph ("ÿի Բուն")
}
for _i, _upper in enumerate(_LETTERS):           # 0xB2 Ա, 0xB3 ա, ... 0xFC Ֆ, 0xFD ֆ
    TABLE[0xB2 + 2 * _i] = _upper
    TABLE[0xB3 + 2 * _i] = _upper.lower()

_TRANSLATE = {code: uni for code, uni in TABLE.items()}


def to_unicode(text: str) -> str:
    """Map Latin-1 look-alikes of ArmSCII-8 bytes to Unicode Armenian."""
    return text.translate(_TRANSLATE)


def read_any(path: Path) -> str:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8")      # copy-paste: look-alike characters
    except UnicodeDecodeError:
        return raw.decode("latin-1")    # raw ArmSCII-8 bytes: same code points


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("src", type=Path)
    ap.add_argument("-o", "--out", type=Path, help="output file (default: stdout)")
    args = ap.parse_args()
    out = to_unicode(read_any(args.src))
    if args.out:
        args.out.write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
