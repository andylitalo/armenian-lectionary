"""The psalm register: every psalm and Մեսեդի cue of the printed Տօնացոյց, the psalm and verses
it names, and what 3.1.0 serves for it (#88; the design is docs/sources/psalms-design.md).

    python -m dev.print_pass.psalms --draft PATH   # a fresh draft of the register
    python -m dev.print_pass.psalms --check-draft  # exit 1 if the register is not the draft
    python -m dev.print_pass.psalms                # psalm_cues.json from the register
    python -m dev.print_pass.psalms --check        # exit 1 if psalm_cues.json is not current
    python -m dev.print_pass.psalms --verse-counts # rewrite tests/data/psalm_verse_counts.json

``docs/sources/psalm-cues.tsv`` has one row per (printed cue, psalm), and one per marker that
is no cue (``check`` ``declined``, the note saying why: an Alleluia verse, a rubric that has
a service sing another's psalm again, which ``services.PSALM_REREADS`` enters, a Մեսեդի set
by its alternatives, the word «սաղմոս» in a hymn). Its columns:

- ``id``: the cue's line span and its psalm's place in the cue, ``p489.044-045#2``;
- ``line``, ``cue``: the cue's line span and its text, as printed (``psalm_text.scan``);
- ``kind``: ``psalm`` or ``mesedi``;
- ``number``: the printed number, as printed;
- ``incipit``: the incipit this row's psalm is cued by (for the Eastertide course, each
  psalm's own);
- ``printed``: the verse the incipit begins, read by the words (``Psalms 64.2``), a
  misprinted number read as meant (P1-P12, ``RENUMBERED``) or a verse arak29 words otherwise
  read by hand (``OVERRIDES``);
- ``extent``: ``whole`` (the print says «լման ասա», and the Eastertide course and its
  shape on Great Friday night: every psalm of a cue naming several), ``part`` (the print
  bounds it: «մինչեւ ցայն տեղին թէ՝ …») or ``verse`` (the liturgical verse);
- ``chashots``: for a ``verse``, the Ճաշոց PDF line its sung text is read from (``p53.062``)
  and the words it ends on in the 1895 (``ends 115:16``). The Ճաշոց text is never copied here;
- ``refrain``: the verse the refrain («փոխ») begins, where the cue gives one;
- ``citation``: the served range in the 1895's (Septuagint) numbering, a heading counted as a
  verse as arak29 counts it (``Psalms 64.2``; whole: ``Psalms 85.0-17``);
- ``mid_verse``: ``start`` / ``end`` where the sung text starts or ends inside a verse;
- ``kjv`` / ``kjv_fit`` / ``ne`` / ``ne_fit``: the ranges in the KJV's and Nor Ejmiatsin's
  numbering, in ``print-alignment.tsv``'s cell format (``PSA 65:1``);
- ``check``: ``auto`` (the machine's reading, every rule met), ``decided`` (a reviewed
  decision in this module, the note naming it), ``review`` (served, the machine unsure: the
  note says why), ``doubtful`` (not served: the line is listed for the maintainer),
  ``declined`` (no cue);
- ``note``: why, where a row needs it.

The extent of a ``verse`` (design §2): the Ճաշոց's printed text for the same cue (the same
psalm and incipit after a «սաղմոս» or «մեսեդի» heading), mapped to the 1895's verses, the
most common reading where it prints the cue more than once; where it prints none, the verse
the incipit begins (#88's decision 3). That is a sourcing convention, not an inferred rule.
A Ճաշոց text whose words the 1895 does not hold well enough is not used: the row is served
at the incipit's verse with ``check`` ``review``.

``armenian_lectionary/data/psalm_cues.json`` is the projection: each served row's ``Psalms``
entry, per language (``alignment`` in the language's numbering), and IR-9's weekday psalms
(docs/sources/inferred-rules.md#ir-9). Built by this module from the register alone.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache

from . import __main__ as cli
from . import align as al
from . import align_witness as wit
from . import psalm_text as T

REGISTER = os.path.join(cli.REPO, "docs", "sources", "psalm-cues.tsv")
PSALM_CUES_JSON = os.path.join(cli.REPO, "armenian_lectionary", "data", "psalm_cues.json")
COLUMNS = ("id", "line", "cue", "kind", "number", "incipit", "printed", "extent", "chashots",
           "refrain", "citation", "mid_verse", "kjv", "kjv_fit", "ne", "ne_fit", "check",
           "note")
CHECKS = ("auto", "decided", "review", "doubtful", "declined")
KEPT = ("decided",)
BOOK, CODE = "Psalms", "PSA"
CHASHOTS_ENV = "CHASHOTS_DRAFT"
CHASHOTS_DEFAULT = os.path.join(os.path.dirname(cli.REPO), "grabar-chashots", "draft")

# A misprinted number, read as meant (the words win: #88's register P1-P12). Keyed by the
# cue's first line; the psalm its words name.
# Cues whose psalm an inferred rule gives (docs/sources/inferred-rules.md): the cue's first
# line -> (psalm, note). Decided; the reading-services row's rule is ``inferred``
# (services.INFERRED_PSALM_ROWS).
INFERRED_PSALMS = {
    "p474.093": (50, "no number printed («թիւ» is a rubric word, as at p475.068): inferred "
                     "rule IR-28, Ps 50, which the same rite sings with the refrain «Ողորմեա "
                     "ինձ» at p475.050-052"),
}

RENUMBERED = {
    "p459.037": (95, "P1: ՂԷ printed; «Աւետարանեցէք» is 95:2"),
    "p493.024": (94, "P2: ՂԳ printed; «Եկայք ցնծասցուք» opens Ps 94, the course"),
    "p510.042": (115, "P3: ՃԺԷ printed; «Պատուական է» is 115:15"),
    "p512.048": (97, "P4: ՂԸ printed; «Տեսին ամենայն» is 97:3"),
    "p512.087": (144, "P5: ՃԽԳ printed; «Արքայութիւն քո» is 144:13"),
    "p534.030": (86, "P6: ՁԸ printed for ՁԶ; «Հիմունք նորա» is 86:2"),
    "p534.068": (96, "P7: ՂԸ printed; the incipit is in Ps 96"),
    "p535.006": (123, "P8: ՃԽԳ printed; the incipit is 123:8"),
    "p545.045": (123, "P9: ՃԻԴ printed; the incipit is 123:1"),
    "p487.092": (25, "P10: ԻԷ printed for ԻԵ; the course is Ps 25-27"),
    "p489.044": (43, "P11: ԽԴ printed for ԽԳ; the course is Ps 43-45 (Ճաշոց PDF p329.073 "
                     "heads the day «ԽԳ»)"),
    "p532.012": (98, "P12: ՂԷ printed for ՂԸ, a misprint (the maintainer read the page, "
                     "2026-12-27); «Բարձր արարէք» is 98:5, served by the words"),
}

# The maintainer's decisions on cues the register left for review (2026-12-27): the cue's
# first line -> the note. The row is ``decided``; its Ճաշոց cell is cleared where the
# Ճաշոց line it cited is not this cue's.
_PS96 = ("Ps 96:1 with the refrain 96:4: the same evening Մեսեդի is printed seven times "
         "(p485.035, p488.053, p490.037, p492.008, p498.094, p504.071, p516.003), «Երեւեցան» "
         "but at p488.054, whose «Երեւեցաւ» is the print's slip; the Companion (2026-04-15 "
         "evening) serves «Տէր թագաւորեաց, ցնծասցէ երկիր», 96:1, and Ճաշոց PDF p345.026 "
         "gives the same Մեսեդի, 96:1 with 96:4 (the maintainer, 2026-12-27)")
_PS113 = ("113:11 (KJV 115:3) with the refrain 113:1: the Companion (2026-04-10 evening) "
          "serves «Աստուած մեր յերկինս եւ յերկրի», 113:11 (the maintainer, 2026-12-27); no "
          "Nor Ejmiatsin verse: the copy held lost Ps 113's restarted verses")
DECIDED_CUES = {
    "p498.028": ("ԻԳ printed (the book-wide OCR reads ԻԴ; the maintainer read the page, "
                 "2026-12-27): «Համբարձէք» is 23:7"),
    **{line: _PS96 for line in ("p485.034", "p488.053", "p490.036", "p492.008", "p498.093",
                                     "p504.070", "p516.002")},
    **{line: _PS113 for line in ("p486.009", "p491.008", "p492.090", "p494.062", "p499.060",
                                 "p505.070", "p510.086")},
}

# Cues not served: declined, with the reason. The cue's lines -> why. A cue a rubric gives
# for several days, each of which prints its own; a cue sung with a reading the engine does
# not serve (the maintainer, 2026-12-29), which would otherwise fall to IR-14's Midday.
DECLINED_CUES = {
    "p458.048-049": "the Nativity octave's rubric («Յայս ութ օրս», p458.045-049) names the "
                    "morning psalm of the eight days; each octave day prints its own cue",
    "p466.040": "the Bun Barekendan's night-office psalm (Ps 4:7-8), sung before the "
                "uncited Gospel of the Crucifixion («Աւետարան Խաչելութեան», p466.039-043), "
                "which is not served; served with it after 3.1.0 (#85)",
}

# Cues whose sung verse the print gives after the cue's full stop: the cue's lines -> the
# line the cue runs on to. Great Friday night's three psalms are sung with «Իշխանք
# ժողովրդոց» (Ps 2:2) as the verse («Եւ այլքն եղանակեսցեն ձայնիւ. …», p477.016-018),
# which stays in `cue`, like a refrain (design §3).
CUE_RUNS_ON = {"p477.014-016": "p477.018"}

# A number the book-wide OCR misreads, as the scan prints it: the cue's first line -> (read,
# printed). The scan of p489.044 shows ԽԴ (P11), which the OCR reads ԽԳ; p498.028 prints ԻԳ
# (the maintainer, 2026-12-27), which it reads ԻԴ. Only `number`
# changes: `cue` keeps the OCR's words, by which the cue is found on its line.
NUMBER_MISREAD = {"p489.044": ("ԽԳ", "ԽԴ"), "p498.028": ("ԻԴ", "ԻԳ")}

# Verses whose 1895 words differ from the liturgical psalter's: (psalm, the incipit's
# opening, normalized) -> (verse, note). #88's B1, B2 and the reviewed cues.
OVERRIDES = {
    (131, "քահանայք"): ((131, 9), "B1: arak29 131:9 reads «Երիցունք քո»; the liturgical "
                                  "psalter's «Քահանայք քո» is the same verse"),
    (85, "կեցո"): ((85, 2), "B2: arak29 85:2 reads «… փրկեա զծառայս քո»; «Կեցո զծառայս» is "
                            "the same verse"),
    (87, "եդին զիս"): ((87, 7), "arak29 87:7 reads «Եդիր զիս»; «եդին զիս» inside 87:9 is "
                                "not the cue"),
    (142, "հոգի քո սուրբ"): ((142, 10), "arak29 142:10 reads «Հոգի քո բարի»; the liturgical "
                                        "psalter reads «Հոգի քո սուրբ եւ բարի»"),
    (47, "աստուած զհիմունս"): ((47, 9), "47:9's close in the liturgical wording; arak29 "
                                        "reads «Աստուած հաստատեաց զնա»"),
    (23, "տէր կարող"): ((23, 8), "arak29 23:8 reads «Տէր հզաւր»; the Ճաշոց sings the "
                                 "Մեսեդի as 23:8 with the refrain 23:1 (PDF p281.022)"),
    (12, "նայեաց եւ լուր"): ((12, 4), "arak29 12:4 reads «Նայեա եւ լուր»"),
    (66, "աստուած ողորմեաց"): ((66, 2), "arak29 66:2 reads «Աստուած ողորմեա մեզ»"),
    (117, "աւրհնեալ եկեալ"): ((117, 26), "arak29 117:26 reads «Աւրհնեալ որ գալոցդ ես»; "
                                         "the refrain «Տէր աստուած մեր» is 117:27"),
    (99, "երգեցէք"): ((99, 3), "«Երգեցէք Տեառն. Մտէք առաջի» for 99:2's «Ծառայեցէք Տեառն "
                              "ուրախութեամբ, մտէք առաջի նորա» (arak29 99:3, the heading "
                              "counted): «մտէք առաջի» is in no other psalm; the Ճաշոց prints "
                              "the same incipit and no number (PDF p289.011, p319.021)"),
    (50, "դարձո զիս"): ((50, 11), "the Lenten Մեսեդի: 50:11 in the liturgical wording, "
                                  "«Դարձո զիս Տէր» for «Դարձո զերեսս քո» (Ճաշոց PDF "
                                  "p88.021-024, p142.065-067); design §4"),
    (44, "վասն այսորիկ"): ((44, 8), "the cue «Վասն այսորիկ» fits 44:3 and 44:8; the "
                                     "evening psalm is 44:8: the day's Alleluia reads «Վասն "
                                     "այսորիկ էօծ» (p505.024-025), and the Ճաշոց prints the "
                                     "evening's first psalm as 44:8 (PDF p502.038-041) and "
                                     "the Alleluia as 44:8 (PDF p501.028-031)"),
}
# A cue naming a canticle, not a psalm: its book, verse and note.
CANTICLES = {
    "դու մանուկ մարգարէ": ("Luke", (1, 76), "Luke 1:76, the Song of Zechariah (Ճաշոց PDF "
                                           "p43.040-042); a Psalms entry of the book Luke"),
}
LUKE_CODE = "LUK"

# Cues the print's own rubric says are said whole though the cue does not: the Absolution's
# six sections of the psalter on Great Thursday, «Եւ ասա ՚ի վերայ սաղմոսարանին թիւ՝
# գոբղայս վեց» (p475.004), whose other five name two or three psalms in course or «լման».
WHOLE_BY_RUBRIC = {
    "p475.018": "the fourth of the six sections of the psalter the rubric reads "
                "(«սաղմոսարանին թիւ՝ գոբղայս վեց», p475.004): said whole",
}

# Inferred rule IR-9 (docs/sources/inferred-rules.md#ir-9): the Nativity fast's weekday
# Midday psalm is the one every other week-long fast prints for the weekday, the Advent
# fast's lines.
IR9_LINES = {0: "p543.055", 1: "p543.062", 2: "p543.070", 3: "p543.076", 4: "p543.082"}
IR9_DAY_PREFIX = "nativity_fast_day_"
# The Nativity fast's rubric IR-9 reads, «սաղմոս ըստ աւուր պատշաճին» (the register's
# declined row p549.037#0): served in the IR-9 psalm's ``lines`` (#81), after the cue's.
IR9_RUBRIC = "p549.037"


# --------------------------------------------------------------------------- the 1895 psalter

class Psalter:
    """arak29's Psalms, keyed as ``align_witness.arak`` keys them: a heading is a verse (0 or
    1), and a run arak29 numbers again (Ps 9's Hebrew 10, Ps 113's Hebrew 115, Ps 151 after
    150) has keys from ``wit.DUPLICATE``."""

    def __init__(self):
        self.A = wit.arak(BOOK)
        self.order = wit.ordered(self.A)
        self.place = {k: i for i, k in enumerate(self.order)}
        self.of: dict[int, list] = defaultdict(list)
        for k in self.order:
            self.of[k[0]].append(k)
        # Ps 151 is a run of Ps 150 in arak29: (150, 1001-1006) and (150, 7)
        ps151 = [k for k in self.of[150] if k[1] >= wit.DUPLICATE or k == (150, 7)]
        self.of[150] = [k for k in self.of[150] if k not in ps151]
        self.of[151] = ps151
        self.norm = {k: T.norm(self.A[k].text) for k in self.order}

    def lxx(self, k) -> tuple[int, int]:
        """A key as the Septuagint numbers it: a renumbered run follows its psalm's first
        run (9:1001 is 9:22), Ps 151 is its own."""
        c, v = k
        if c == 150 and (v >= wit.DUPLICATE or v == 7):
            return 151, (v - wit.DUPLICATE if v >= wit.DUPLICATE else v)
        if v < wit.DUPLICATE:
            if c == 113 and v >= 9:
                return c, v + 8
            return c, v
        first = max(x[1] for x in self.of[c] if x[1] < wit.DUPLICATE and
                    self.place[x] < self.place[k])
        return c, first + v - wit.DUPLICATE

    def runs(self, keys: list) -> list[list]:
        """``keys`` (in order) split where the numbering restarts."""
        out: list[list] = []
        for k in keys:
            if out and (k[1] >= wit.DUPLICATE) == (out[-1][-1][1] >= wit.DUPLICATE):
                out[-1].append(k)
            else:
                out.append([k])
        return out

    def _texts(self, k) -> tuple[str, ...]:
        """A verse's normalized text, and without a leading «ի» («ի յելանելն»)."""
        t = self.norm[k]
        return (t, t[2:]) if t.startswith("ի ") else (t,)

    def _starts(self, k, inc: str, boundary: bool) -> bool:
        for t in self._texts(k):
            if boundary and (t == inc or t.startswith(inc + " ")):
                return True
            if not boundary and (t.startswith(inc) or
                                 t.replace(" ", "").startswith(inc.replace(" ", ""))):
                return True
        return False

    def find(self, p: int, incipit: str, short: bool = True):
        """``(verse key, how)`` for an incipit of psalm ``p``: the first verse that starts
        with it (at a word's end, then inside a word: an incipit may stop mid-word, «Տարցին
        թա»), else the first that holds it, else its first words (two or more), else the
        closest (>= 0.8)."""
        inc = T.norm(incipit)
        if not inc:
            return None
        ks = self.of.get(p, ())
        for boundary in (True, False):
            for k in ks:
                if self._starts(k, inc, boundary):
                    return k, "starts"
        for k in ks:
            if f" {inc} " in f" {self.norm[k]} " or f" {inc}" in f" {self.norm[k]}":
                return k, "inside"
        for k in ks:
            if len(inc) >= 8 and inc.replace(" ", "") in self.norm[k].replace(" ", ""):
                return k, "inside"
        w = inc.split()
        if short and len(w) > 2:
            for n in range(len(w) - 1, 1, -1):
                hit = self.find(p, " ".join(w[:n]), short=False)
                if hit and hit[1] == "starts":
                    return hit[0], "first words"
        best = None
        for k in ks:
            t = self.norm[k].split()
            for i in range(max(1, len(t) - len(w) + 1)):
                r = wit.wsim(inc, " ".join(t[i:i + len(w)]))
                if r >= 0.8 and (best is None or r > best[0] + 1e-9):
                    best = (r, k)
        return (best[1], "fuzzy") if best else None

    def starts(self, incipit: str) -> list[int]:
        """The psalms with a verse starting with the incipit (at a word's end if any does)."""
        inc = T.norm(incipit)
        if not inc:
            return []
        for boundary in (True, False):
            out = sorted({p for p, ks in self.of.items() for k in ks
                          if self._starts(k, inc, boundary)})
            if out:
                return out
        return []

    def opens(self, incipit: str) -> set[int]:
        """The psalms whose first verses (a heading and the first two) start with it."""
        inc = T.norm(incipit)
        if not inc or len(inc) < 4:
            return set()
        return {p for p, ks in self.of.items()
                if any(self._starts(k, inc, False) or self._close_start(k, inc)
                       for k in ks[:3])}

    def _close_start(self, k, inc: str) -> bool:
        """True if the verse starts with words each close to the incipit's («Որպէս
        փափաքի» for «որպէս փափաքէ», «Բղխեաց սիրտ իմ» for «բղխեսցէ սիրտ իմ»); two words
        at least."""
        w = inc.split()
        if len(w) < 2:
            return False
        for t in self._texts(k):
            v = t.split()
            if len(v) >= len(w) and all(wit.wsim(a, b) >= 0.7 or
                                        (n == len(w) - 1 and b.startswith(a))
                                        for n, (a, b) in enumerate(zip(w, v))):
                return True
        return False

    def whole(self, p: int) -> list:
        return list(self.of[p])


@lru_cache(None)
def psalter() -> Psalter:
    return Psalter()


# --------------------------------------------------------------------------- the Ճաշոց

_CH_LINE = re.compile(r"^(?:⚑\s*)?`(p\d+\.\d+)`\s?(.*?)\s*$")
_CH_MARK = re.compile(r"(?<![ա-ֆԱ-Ֆ])(?:[Սս]աղմոս(?:ն|ք)?|[Մմ]եսեդի(?:ք)?|[Մմ]եսե[՟.]|[Սս]աղ\.)"
                      r"[\s՝.,։:]*(?P<num>[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃ]{1,4})?[\s.,։:՝]*")


def chashots_dir() -> str:
    return os.environ.get(CHASHOTS_ENV) or CHASHOTS_DEFAULT


@lru_cache(None)
def chashots() -> tuple[str, list[int], list[str]]:
    """The Ճաշոց draft as one string, with each line's start and id. Private text: read
    for line ids and verse bounds only, never copied into the repository."""
    parts, starts, ids, pos = [], [], [], 0
    files = sorted(glob.glob(os.path.join(chashots_dir(), "page_*.md")))
    for f in files:
        with open(f, encoding="utf-8") as fh:
            for raw in fh:
                m = _CH_LINE.match(raw.rstrip("\n"))
                if not m:
                    continue
                t = m.group(2).replace("⚑", "").strip()
                if parts and parts[-1].endswith("-"):
                    parts[-1] = parts[-1][:-1]
                    pos -= 1
                    sep = ""
                else:
                    sep = " " if parts else ""
                starts.append(pos + len(sep))
                ids.append(m.group(1))
                parts.append(sep + t)
                pos += len(sep) + len(t)
    return "".join(parts), starts, ids


def _ch_line(off: int) -> str:
    import bisect
    _, starts, ids = chashots()
    return ids[max(0, bisect.bisect_right(starts, off) - 1)]


@lru_cache(None)
def _ch_marks() -> list[tuple[int, int | None, int]]:
    """Every psalm or Մեսեդի heading of the Ճաշոց: (heading offset, number, text offset)."""
    text = chashots()[0]
    return [(m.start(), T.numeral(m.group("num")) if m.group("num") else None, m.end())
            for m in _CH_MARK.finditer(text)]


def _sung_text(at: int) -> str:
    """The sung text from ``at``: to the first full stop, or to the refrain («Փոխ»)."""
    text = chashots()[0]
    s = text[at:at + 700]
    m = re.search(r"[։:]|(?<![ա-ֆ])[Փփ]ոխ(?![ա-ֆ])", s)
    return s[:m.start()] if m else s[:300]


MAX_SKIP = 3
# Where the Ճաշոց's words leave the psalm, a jump is its abbreviation («մինչեւ», "up to")
# or its text running on into a rubric; anything else is not the sung end.
# Both in ``wit.hnorm``'s spelling (օ is աւ).
_UNTIL = "մինչ"
_RUBRIC_HEADS = tuple(wit.hnorm(h)[0] for h in (
    "ընթերց", "աւետար", "շարակ", "ալէլու", "սրբոյ", "պօղոս", "առաքել", "գործք", "հարց",
    "ճաշու", "մեսեդ", "սաղմոս", "փոխ", "քարոզ", "աղօթք", "զկնի", "յեսայ", "եզեկի", "երեմի",
    "դանիէ"))


def _sung_end(words: list, a: int, sw: list, b: int) -> str | None:
    """Where the Ճաշոց's words leave the psalm at ``words[a]`` (the 1895's ``sw[b]`` next),
    whether they say the sung text ends: ``"verse"`` (with the verse of the last word read)
    at its «մինչեւ», "and so on" (the Ps 18:5 printings' «և մինչեւ»), or at the verse's next
    word cut off before a rubric (Ճաշոց PDF p639.013's «ա.»); ``"here"`` (at the last word
    read) at a rubric word (p613.033 sings 144:13 to «յազգ»); None if neither."""
    after = words[a:a + 2]      # the next word, or the one after a cut-off word
    if not after:
        return None
    if any(w.startswith(_UNTIL) for w in after):
        return "verse"
    if after[0].startswith(_RUBRIC_HEADS):
        return "here"
    if (len(after) == 2 and after[1].startswith(_RUBRIC_HEADS) and b < len(sw)
            and sw[b].startswith(after[0])):
        return "verse"
    return None


def _reading(p: int, key, at: int) -> dict:
    """One Ճաշոց printing's sung text at ``at`` read against psalm ``p`` from ``key`` (word
    by word, a word matching a nearby 1895 word closely enough counted as it):
    ``{"start", "start_w", "end", "end_w", "line"}``; ``{"incipit": True}`` where it prints
    only the incipit (its text runs on into a rubric); ``{"doubtful": why}``."""
    from difflib import Match, SequenceMatcher
    ps = psalter()
    words = wit.hnorm(_sung_text(at))
    line = _ch_line(at)
    keys = ps.of[p]
    i = keys.index(key)
    st = [(w, k, n) for k in keys[i:i + 5] for n, w in enumerate(ps.A[k].words)]
    if len(words) < 2 or not st:
        return {"incipit": True, "line": line}
    sw = [x[0] for x in st]
    canon = []
    for w in words:
        best = max(sw, key=lambda x: wit.wsim(w, x))
        canon.append(best if wit.wsim(w, best) >= 0.75 else w + "#")
    blocks = [b for b in SequenceMatcher(None, canon, sw, autojunk=False).get_matching_blocks()
              if b.size]
    # The sung text runs on through the psalm's words. Where a block skips more than
    # MAX_SKIP of them, the words left after the blocks before it are read again against
    # the verse's next words (a later verse may repeat them: Ps 150:1-2); failing that,
    # the skip is the sung end only where the Ճաշոց says so (``_sung_end``). A first run
    # of under four words is the incipit (and a refrain or rubric after it). Any other
    # skip is not read as an end: Ճաշոց PDF p120.002 prints Ps 50:13 under «Հ.», and only
    # its first four words are 70:9's.
    kept = blocks[:1]
    for bl in blocks[1:]:
        if bl.b - (kept[-1].b + kept[-1].size) > MAX_SKIP:
            break
        kept.append(bl)
    jumped = bounded = False
    if len(kept) < len(blocks):
        a_end, b_end = kept[-1].a + kept[-1].size, kept[-1].b + kept[-1].size
        rest = canon[a_end:]
        verse_end = b_end
        while verse_end < len(st) and st[verse_end][1] == st[b_end - 1][1]:
            verse_end += 1
        near = [b for b in SequenceMatcher(None, rest, sw[b_end:verse_end],
                                           autojunk=False).get_matching_blocks() if b.size]
        if len(rest) <= MAX_SKIP + 1 and near and sum(b.size for b in near) >= len(rest) - 1:
            kept += [Match(a_end + b.a, b_end + b.b, b.size) for b in near]
        elif sum(b.size for b in kept) < 4:
            return {"incipit": True, "line": line}
        else:
            end = _sung_end(words, a_end, sw, b_end)
            if end is None:
                return {"doubtful": "the Ճաշոց's words leave the psalm with no «մինչեւ» and "
                                    "no rubric", "line": line}
            jumped, bounded = end == "verse", end == "here"
    blocks = kept
    if not blocks:
        return {"doubtful": "the Ճաշոց's words are not in the 1895", "line": line}
    a0, b0 = blocks[0].a, blocks[0].b
    a1, b1 = blocks[-1].a + blocks[-1].size - 1, blocks[-1].b + blocks[-1].size - 1
    matched = sum(b.size for b in blocks)
    if a0 > 3 or st[b0][1] != key:
        return {"doubtful": "the Ճաշոց's text does not start at the incipit's verse",
                "line": line}
    if len(words) - (a1 + 1) > 2 and not (jumped or bounded):
        # Words run on after the last block: the same end tests, or the incipit and then
        # a rubric.
        end = _sung_end(words, a1 + 1, sw, b1 + 1) if matched >= 4 else None
        if end is None:
            return {"incipit": True, "line": line}
        jumped, bounded = end == "verse", end == "here"
    if matched < 4 and not jumped:
        return {"incipit": True, "line": line}
    if matched < 4 or matched < 0.6 * (a1 - a0 + 1):
        return {"doubtful": "the Ճաշոց's words are not read well enough to bound the verse",
                "line": line}
    end, end_w = st[b1][1], st[b1][2]
    if jumped:
        end_w = len(ps.A[end].words) - 1
    return {"start": st[b0][1], "start_w": st[b0][2] if a0 == 0 else 0, "end": end,
            "end_w": end_w, "line": line}


def chashots_extent(p: int, key, incipit: str):
    """The Ճաշոց's sung verse for a cue of psalm ``p`` whose incipit begins at ``key``: its
    most common reading, ``{"start", "start_w", "end", "end_w", "line", "n", "of"}``;
    ``None`` where the Ճաշոց prints no text for the cue (or only its incipit); ``{"doubtful":
    why, "line"}`` where it prints the text and its words do not settle the verses."""
    if not os.path.isdir(chashots_dir()):
        return None
    text = chashots()[0]
    inc = wit.hnorm(incipit)[:4]
    if not inc:
        return None
    readings = []
    for off, num, at in _ch_marks():
        head = wit.hnorm(text[at:at + 120])
        if len(head) < len(inc):
            continue
        if num is not None and num != p and abs(num - p) > 1:
            continue
        sc = sum(wit.wsim(a, b) * len(a) for a, b in zip(inc, head)) / sum(map(len, inc))
        if sc >= 0.8:
            readings.append(_reading(p, key, at))
    good = [r for r in readings if "start" in r]
    if not good:
        bad = [r for r in readings if "doubtful" in r]
        return bad[0] if bad else None
    votes = Counter((r["start"], r["start_w"] > 0, r["end"], _ends_inside(r)) for r in good)
    top, n = votes.most_common(1)[0]
    best = next(r for r in good
                if (r["start"], r["start_w"] > 0, r["end"], _ends_inside(r)) == top)
    return {**best, "n": n, "of": len(good)}


def _ends_inside(r: dict) -> bool:
    """True if the Ճաշոց's sung text stops more than a word before its verse's close."""
    return r["end_w"] < len(psalter().A[r["end"]].words) - 2


# --------------------------------------------------------------------------- resolution

def _vref(k) -> str:
    c, v = psalter().lxx(k)
    return f"{c}:{v}"


def _citation(keys: list) -> str:
    """``Psalms 64.2``, ``Psalms 85.0-17``, ``Psalms 9.1-39``: a span in the Septuagint's
    numbering, one range per run that numbering keeps apart (none today)."""
    ps = psalter()
    a, b = ps.lxx(keys[0]), ps.lxx(keys[-1])
    if a == b:
        return f"{BOOK} {a[0]}.{a[1]}"
    if a[0] == b[0]:
        return f"{BOOK} {a[0]}.{a[1]}-{b[1]}"
    return f"{BOOK} {a[0]}.{a[1]}-{b[0]}.{b[1]}"


def _span_keys(a, b) -> list:
    ps = psalter()
    i, j = ps.place[a], ps.place[b]
    return ps.order[i:j + 1]


def _bound(keys: list, w: int, where: str, target: str, whole: bool):
    """The target verse a run's start (or end) maps to. A whole psalm's heading has no
    verse of its own in the KJV: where the first (or last) key maps to another chapter than
    its neighbour, the neighbour's map is taken."""
    from . import align_map as am
    k = keys[0] if where == "start" else keys[-1]
    t = am.map_pos(BOOK, target, k, w, where)[0]
    if whole and len(keys) > 1:
        k2 = keys[1] if where == "start" else keys[-2]
        t2 = am.map_pos(BOOK, target, k2, 0 if where == "start" else
                        max(0, len(psalter().A[k2].words) - 1), where)[0]
        if t2 and (t is None or t[0] != t2[0]):
            return t2, False
    return t, True


def _map(keys: list, s_w: int, e_w: int | None, whole: bool = False) -> dict:
    """``{lang: (cell, fit, why)}``: the 1895 keys mapped to each target, a range per run
    arak29 numbers apart (Ps 9 and 113 are two psalms in the Hebrew numbering), joined
    where they meet."""
    from . import align_map as am
    ps = psalter()
    out = {}
    runs = ps.runs(keys)
    for lang, target in (("kjv", am.KJV), ("ne", am.NE)):
        bounds = wit.verse_counts(wit.kjv(BOOK) if lang == "kjv" else wit.ne(BOOK))
        spans, why = [], []
        for n, run in enumerate(runs):
            sw = s_w if n == 0 else 0
            ew = e_w if n == len(runs) - 1 and e_w is not None else \
                max(0, len(ps.A[run[-1]].words) - 1)
            a, ca = _bound(run, sw, "start", target, whole)
            b, cb = _bound(run, ew, "end", target, whole)
            if a is None or b is None or b < a and lang == "ne" and run[0][1] > 1000:
                why.append(f"the {lang} has no verse for it" if a is not None
                           else f"no {lang} map")
                continue
            if b < a:
                why.append(f"{lang} range not forward")
                continue
            if any(c not in bounds or v > bounds[c] for c, v in (a, b)):
                why.append(f"{lang} range out of bounds")
            if not whole:
                for where, v, t in (("start", run[0], a), ("end", run[-1], b)):
                    if not am.local_check(BOOK, target, v, t):
                        why.append(f"{lang} {where} unconfirmed by its neighbours")
            if spans and spans[-1][1][0] == a[0] and spans[-1][1][1] + 1 >= a[1] >= \
                    spans[-1][0][1]:
                spans[-1] = (spans[-1][0], max(b, spans[-1][1]))
            else:
                spans.append((a, b))
        cell = al.JOIN.join(al.fmt_range(CODE, *a, *b) for a, b in spans)
        fit = "exact" if cell and not why else ("approximate" if cell else "")
        out[lang] = (cell, fit, why)
    return out


# Whole psalms whose verse map strays at an edge (a title or a subscription the map puts in
# the neighbouring chapter, a witness with verses missing): (psalm, target) -> (cell, fit,
# why). Read from the chapters' words.
WHOLE_FIXES = {
    (9, "ne"): ("PSA 9:1-21", "approximate",
                "Nor Ejmiatsin, as read here, has no verses for the 1895's 9:22-39"),
    (10, "ne"): ("PSA 10:1-8", "exact", "Nor Ejmiatsin's 10:1 opens Ps 10 (the map gives "
                                        "it to Ps 9)"),
    (115, "kjv"): ("PSA 116:10-19", "exact", "the KJV's 116:1-9 is the 1895's Ps 114"),
    (115, "ne"): ("PSA 115:10-19", "exact", "Nor Ejmiatsin numbers Ps 115 from verse 10"),
    (147, "kjv"): ("PSA 147:12-20", "exact", "the KJV's 147:11 ends the 1895's Ps 146"),
    (147, "ne"): ("PSA 147:12-20", "exact", "Nor Ejmiatsin numbers Ps 147 from verse 12"),
    (150, "kjv"): ("PSA 150:1-6", "exact", "the KJV's 150:6 is the 1895's 150:6 without "
                                           "its subscription"),
    (150, "ne"): ("PSA 150:1-6", "approximate", "Nor Ejmiatsin's 150:6 ends Ps 150 and opens "
                                                "Ps 151"),
}


def _map_whole(p: int) -> dict:
    """``{lang: (cell, fit, why)}`` for psalm ``p`` said whole: every target chapter its
    verses map to, whole, but where a neighbouring psalm's verses map into the same chapter
    (the Septuagint's 114 and 115 are the KJV's 116, its 146 and 147 the KJV's 147): there
    the verses up to (or from) the neighbour's. A psalm's first and last verse (a title, a
    subscription) choose no chapter."""
    from . import align_map as am
    ps = psalter()
    out = {}
    for lang, target in (("kjv", am.KJV), ("ne", am.NE)):
        vc = wit.verse_counts(wit.kjv(BOOK) if lang == "kjv" else wit.ne(BOOK))

        def tgt(k, where):
            w = 0 if where == "start" else max(0, len(ps.A[k].words) - 1)
            return am.map_pos(BOOK, target, k, w, where)[0]

        def middle(q):
            ks = ps.of.get(q, [])
            return ks[1:-1] if len(ks) > 2 else ks

        def chapters_of(q):
            """The chapters two or more of ``q``'s middle verses map to (one stray verse,
            a title or a verse a witness numbers apart, chooses none), else all."""
            c = Counter(t[0] for k in middle(q) if (t := tgt(k, "start")))
            two = [ch for ch in c if c[ch] >= 2]
            return two or list(c)

        others = {t for q in (p - 1, p + 1) for k in middle(q) for where in ("start", "end")
                  if (t := tgt(k, where)) and t[0] in chapters_of(q)}
        mine_all = [t for k in ps.of[p] for where in ("start", "end") if (t := tgt(k, where))]
        chapters = chapters_of(p)
        spans, why = [], []
        for ch in chapters:
            lo, hi = 1, vc.get(ch, 0)
            taken = sorted(v for c, v in others if c == ch)
            if taken:
                mine = sorted(v for c, v in mine_all if c == ch and (c, v) not in others)
                if not mine:
                    continue
                if taken[0] < mine[0]:
                    lo = max(v for v in taken if v < mine[0]) + 1
                if taken[-1] > mine[-1]:
                    hi = min(v for v in taken if v > mine[-1]) - 1
            spans.append(((ch, lo), (ch, hi)))
        cell = al.JOIN.join(al.fmt_range(CODE, *a, *b) for a, b in spans)
        if not cell:
            why.append(f"no {lang} map")
        if lang == "ne" and any(k[1] >= wit.DUPLICATE for k in ps.of[p]):
            why.append("Nor Ejmiatsin, as read here, has no verses for the 1895's second "
                       f"numbering of Ps {ps.of[p][0][0]}")
        out[lang] = (cell, ("approximate" if why else "exact") if cell else "", why)
        if (p, lang) in WHOLE_FIXES:
            cell, fit, note = WHOLE_FIXES[(p, lang)]
            out[lang] = (cell, fit, [note] if fit != "exact" else [])
    return out


def _psalm_of(cue: T.Cue, incipit: str, ps: Psalter) -> tuple:
    """``(psalm, verse key, how, note, check)`` for one incipit of ``cue``."""
    n = T.numeral(cue.number) if cue.number else None
    start = cue.lines.split("-")[0]
    inc = T.norm(incipit)
    if start in INFERRED_PSALMS:
        p, why = INFERRED_PSALMS[start]
        hit = ps.find(p, incipit)
        if hit:
            return p, hit[0], hit[1], why, "decided"
    if start in RENUMBERED:
        p, why = RENUMBERED[start]
        hit = _override(p, inc) or ps.find(p, incipit)
        if hit:
            return p, hit[0], hit[1], why, "decided"
    if n is not None:
        hit = _override(n, inc) or ps.find(n, incipit)
        if hit:
            return n, hit[0], hit[1], "", ""
        for alt in T.confusable_variants(cue.number):
            hit = _override(alt, inc) or ps.find(alt, incipit)
            if hit and hit[1] != "fuzzy":
                return alt, hit[0], hit[1], (f"{cue.number} printed; the words are in Ps "
                                             f"{alt}, a confusable number"), "review"
    cands = sorted(set(ps.starts(incipit)) | {q for (q, head) in OVERRIDES
                                              if inc.startswith(head)})
    if not cands and n is None:
        w = inc.split()
        for k in range(len(w) - 1, 2, -1):
            cands = ps.starts(" ".join(w[:k]))
            if cands:
                break
    if not cands and n is None:
        cands = sorted({p for p in ps.of if (h := ps.find(p, incipit, short=False))
                        and h[1] == "inside"})
    how_found = ""
    if cue.refrains and len(cands) > 1:
        for strict in (True, False):
            kept = [p for p in cands if any((h := ps.find(p, r, short=False)) and
                                            (h[1] == "starts" or not strict)
                                            for r in cue.refrains)]
            if kept:
                cands, how_found = kept, "the refrain is in it"
                break
    if len(cands) > 1 and n is None:
        votes = Counter()
        for k, c in _ELSEWHERE.items():
            if k == inc or k.startswith(inc + " ") or inc.startswith(k + " "):
                votes.update({p: v for p, v in c.items() if p in cands})
        if len(votes) == 1:
            cands, how_found = list(votes), "the print numbers it so elsewhere"
    if len(cands) > 1 and n is None:
        heads = _chashots_numbers(incipit, cands)
        if len(heads) == 1:
            p, line = next(iter(heads.items()))
            cands, how_found = [p], f"the Ճաշոց numbers it so (PDF {line})"
    if len(cands) == 1:
        p = cands[0]
        hit = _override(p, inc) or ps.find(p, incipit)
        note = "" if n is None else f"{cue.number} printed; the words open Ps {p}"
        if n is None and how_found and how_found != "the refrain is in it":
            note = f"no number printed: {how_found}"
        return p, hit[0], hit[1], note, ("" if n is None else "review")
    return None, None, "", (f"the words are in {len(cands)} psalms ({', '.join(map(str, cands))})"
                            if cands else "the words are in no psalm"), "doubtful"


# norm incipit -> Counter(psalm), from the numbered cues the words confirm (``draft``).
_ELSEWHERE: dict[str, Counter] = defaultdict(Counter)


def _number_elsewhere(cues: list) -> None:
    ps = psalter()
    _ELSEWHERE.clear()
    for c in cues:
        n = T.numeral(c.number) if c.number else None
        inc = c.sung or (c.incipits[0] if c.incipits else "")
        if n is not None and inc:
            h = ps.find(n, inc)
            if h and h[1] in ("starts", "override"):
                _ELSEWHERE[T.norm(inc)][n] += 1


def _chashots_numbers(incipit: str, cands: list[int]) -> dict[int, str]:
    """``{psalm: Ճաշոց line}`` for each of ``cands`` the Ճաշոց heads with these words."""
    if not os.path.isdir(chashots_dir()):
        return {}
    text = chashots()[0]
    inc = wit.hnorm(incipit)[:4]
    out = {}
    for off, num, at in _ch_marks():
        if num not in cands or num in out:
            continue
        head = wit.hnorm(text[at:at + 120])
        if len(head) >= len(inc) and sum(wit.wsim(a, b) * len(a) for a, b in zip(inc, head)) \
                / sum(map(len, inc)) >= 0.85:
            out[num] = _ch_line(at)
    return out


def _ovkey(p: int, inc: str) -> str | None:
    for (q, head) in OVERRIDES:
        if q == p and inc.startswith(head):
            return head
    return None


def _override(p: int, inc: str):
    head = _ovkey(p, inc)
    return (OVERRIDES[(p, head)][0], "override") if head else None


def _opens_loosely(ps: Psalter, p: int, inc: str) -> bool:
    """True if the incipit is in one of psalm ``p``'s first verses (a heading and the first
    two), however ``Psalter.find`` finds it: inside a heading («Իմաստութիւն Ասափայ. Ընդէր
    մերժեցեր»), after an «Ալէլուիա» («Ալէլուիա. Խոստովան եղերուք»), or closely
    («Օրհնէցէք», «Ո՞ յուսայ» for «Որ յուսայ»)."""
    if p in ps.opens(inc):
        return True
    inc = T.norm(inc)
    w = inc.split()
    for k in ps.of.get(p, [])[:3]:
        t = ps.norm[k]
        if f" {inc}" in f" {t}":
            return True
        v = t.split()
        if any(wit.wsim(inc, " ".join(v[i:i + len(w)])) >= 0.8
               for i in range(max(1, len(v) - len(w) + 1))):
            return True
    return False


def _is_course(cue: T.Cue, ps: Psalter) -> list[tuple[int, str]] | None:
    """The psalms of a cue naming several in course (the Eastertide Midday's three, Great
    Friday night's, the Absolution's sections of the psalter), as ``[(psalm, its first
    incipit)]``, or None. A printed number is the first psalm where each incipit after the
    first either loosely opens the next psalm (``_opens_loosely``) or names a later section
    of the same one (the Ascension's «ՃԺԸ. Երանեալ են. Բաժին իմ. Արարի իրաւ. Ի
    նեղութեան. Համբարձի», Ps 118 by its sections, then 119 and 120, p503.041-042); with
    no number, each incipit opens the next psalm."""
    if cue.kind != "psalm" or len(cue.incipits) < 2 or cue.bound:
        return None
    n = T.numeral(cue.number) if cue.number else None
    start = cue.lines.split("-")[0]
    first = RENUMBERED[start][0] if start in RENUMBERED else n
    if first is None:
        opens = [ps.opens(i) for i in cue.incipits]
        for p0 in sorted(opens[0]):
            if all(p0 + i in o for i, o in enumerate(opens)):
                return [(p0 + i, inc) for i, inc in enumerate(cue.incipits)]
        return None
    cands = [first] + [x for x in T.confusable_variants(cue.number or "") if x != first]
    for p0 in cands:
        if not _opens_loosely(ps, p0, cue.incipits[0]):
            continue
        out, at = [(p0, cue.incipits[0])], ps.place[ps.of[p0][0]] if ps.of.get(p0) else -1
        for inc in cue.incipits[1:]:
            p = out[-1][0]
            hit = ps.find(p, inc)
            if _opens_loosely(ps, p + 1, inc):
                out.append((p + 1, inc))
                at = -1
            elif hit and hit[1] != "fuzzy" and ps.place[hit[0]] > at:
                at = ps.place[hit[0]]          # a later section of the same psalm
            else:
                break
        else:
            if len(out) >= 2:
                return out
    return None


def _sections(cue: T.Cue, ps: Psalter) -> int | None:
    """A psalm named by its sections (Ps 118's: «Երանեալ են. Բաժին իմ. …»): the psalm, if
    every incipit is in it, in order, and the first opens it."""
    n = T.numeral(cue.number) if cue.number else None
    if cue.kind != "psalm" or len(cue.incipits) < 3 or n is None:
        return None
    hits = [ps.find(n, i) for i in cue.incipits]
    if not all(h and h[1] != "fuzzy" for h in hits) or n not in ps.opens(cue.incipits[0]):
        return None
    places = [ps.place[h[0]] for h in hits]
    return n if places == sorted(places) else None


def _course_key(ps: Psalter, p: int, incipit: str):
    """The verse a course's incipit names: one of the psalm's first verses where it holds
    the words (arak29 puts a title inside the first verse: «Ընդէ՞ր» opens 73:1 after its
    heading, and recurs at 73:11), else ``find``'s."""
    inc = T.norm(incipit)
    for k in ps.of.get(p, ())[:3]:
        if f" {inc}" in f" {ps.norm[k]}":
            return k
    return ps.find(p, incipit)[0]


def resolve(cue: T.Cue) -> list[dict]:
    """The register rows of one cue: one per psalm it names, with the maintainer's
    decisions (``DECIDED_CUES``)."""
    rows = _resolve(cue)
    start = cue.lines.split("-")[0]
    if start in DECIDED_CUES:
        for r in rows:
            if r["citation"]:
                r.update(check="decided", chashots="", note=DECIDED_CUES[start])
    return rows


def _resolve(cue: T.Cue) -> list[dict]:
    ps = psalter()
    start = cue.lines.split("-")[0]
    if start in NUMBER_MISREAD and cue.number == NUMBER_MISREAD[start][0]:
        read, printed = NUMBER_MISREAD[start]
        cue = T.Cue(**{**cue.__dict__, "number": printed})
    base = {"line": cue.lines, "cue": cue.text, "kind": cue.kind, "number": cue.number}
    rows = []
    course = _is_course(cue, ps)
    sections = None if course else _sections(cue, ps)
    if course or sections:
        named = course or [(sections, cue.incipits[0])]
        start = cue.lines.split("-")[0]
        for i, (p, inc) in enumerate(named):
            k = _course_key(ps, p, inc) if course else ps.find(p, inc)[0]
            note = (RENUMBERED[start][1] if i == 0 and start in RENUMBERED else
                    ("the psalm named by its sections" if sections else
                     "a cue naming psalms in course: each psalm whole (design §3)"))
            rows.append(_row(base, i + 1, inc, p, k, "whole", ps.whole(p), 0, None, "", "",
                             "decided" if i == 0 and start in RENUMBERED else "", note))
        return rows
    inc = cue.sung or cue.incipits[0] if cue.incipits else ""
    refrains = list(cue.refrains)
    if cue.kind == "mesedi" and not refrains and len(cue.incipits) == 2:
        refrains = [cue.incipits[1]]      # «Աթոռ քո. Բղխեաց սիրտ իմ»: the verse, the refrain
    elif len(cue.incipits) >= 2 and not cue.sung:
        refrains = refrains or cue.incipits[1:]
    nc = T.norm(inc)
    for head, (book, verse, note) in CANTICLES.items():
        if nc.startswith(head):
            r = _canticle_row(base, inc, book, verse, note)
            return [r]
    if not inc and cue.whole:
        p = T.numeral(cue.number) if cue.number else None
        if p is None:
            return [_doubtful(base, "", "a whole psalm with no number and no incipit")]
        return [_row(base, 1, "", p, ps.whole(p)[0], "whole", ps.whole(p), 0, None, "", "",
                     "", "")]
    p, k, how, note, check = _psalm_of(T.Cue(**{**cue.__dict__, "refrains": refrains}), inc, ps)
    if p is None:
        return [_doubtful(base, inc, note)]
    if how == "override":
        note = "; ".join(x for x in (note, OVERRIDES[(p, _ovkey(p, nc))][1]) if x)
        check = check or "decided"
    elif how == "fuzzy":
        note = "; ".join(x for x in (note, "the incipit matches its verse only closely")
                         if x)
    refrain = ""
    for r in refrains:
        hit = ps.find(p, r)
        if hit:
            refrain = _vref(hit[0])
            break
    if start in INFERRED_PSALMS:          # the rule gives the verse the words begin
        return [_row(base, 1, inc, p, k, "verse", [k], 0, None, refrain, "", check, note)]
    if cue.whole or cue.lines in WHOLE_BY_RUBRIC:
        note = "; ".join(x for x in (note, WHOLE_BY_RUBRIC.get(cue.lines, "")) if x)
        return [_row(base, 1, inc, p, k, "whole", ps.whole(p), 0, None, refrain, "", check,
                     note)]
    if cue.bound:
        b = ps.find(p, cue.bound)
        if b is None or ps.place[b[0]] < ps.place[ps.whole(p)[0]]:
            return [_doubtful(base, inc, f"the bound «{cue.bound}» is not in Ps {p}")]
        keys = _span_keys(ps.whole(p)[0], b[0])
        return [_row(base, 1, inc, p, k, "part", keys, 0, None, refrain, "", check,
                     "; ".join(x for x in (note, f"sung to «{cue.bound}», {_vref(b[0])}")
                               if x))]
    ext = chashots_extent(p, k, inc)
    if ext and "doubtful" not in ext:
        keys = _span_keys(ext["start"], ext["end"])
        mid = (["start"] if ext["start_w"] > 0 else []) + (["end"] if _ends_inside(ext) else [])
        ch = f"{ext['line']}; ends {_vref(ext['end'])}"
        votes = f"; {ext['n']} of {ext['of']} printings" if ext.get("of", 1) > 1 else ""
        return [_row(base, 1, inc, p, k, "verse", keys, ext["start_w"], ext["end_w"], refrain,
                     ch + votes, check, note, mid)]
    if ext and "doubtful" in ext:
        return [_row(base, 1, inc, p, k, "verse", [k], 0, None, refrain, ext["line"],
                     "review", "; ".join(x for x in (note, ext["doubtful"]
                                                     + ": served at the incipit's verse") if x))]
    return [_row(base, 1, inc, p, k, "verse", [k], 0, None, refrain, "", check,
                 "; ".join(x for x in (note, "the Ճաշոց prints no text for the cue: the "
                                             "incipit's verse") if x))]


PS151_NOTE = ("Psalm 151, which no English Bible has: the en alignment is the 1895's own "
              "numbering (grabar), as for the Song's chapter 9 (the maintainer, 2026-12-27); "
              "Nor Ejmiatsin as held here (bahk's copy) keeps 151:1 and 151:7 inside 150:6-7 "
              "and has lost 151:2-6")


def _row(base, n, inc, p, k, extent, keys, s_w, e_w, refrain, chashots_cell, check, note,
         mid=()) -> dict:
    m = _map_whole(p) if extent == "whole" else _map(keys, s_w, e_w, whole=extent == "part")
    if p == 151:
        # Psalm 151, which the Septuagint adds and no English Bible has: served in the 1895's
        # own numbering (``grabar``), as the Song's chapter 9 is. Nor Ejmiatsin as held here
        # (bahk's copy) keeps its verses 1 and 7 inside 150:6-7 and has lost 2-6.
        a, b = psalter().lxx(keys[0]), psalter().lxx(keys[-1])
        m = {"kjv": (al.fmt_range("PSA", *a, *b, grabar=True), "exact", []),
             "ne": (m["ne"][0], "approximate" if m["ne"][0] else "", [])}
        check = "decided"
        note = "; ".join(x for x in (note, PS151_NOTE) if x)
    why = [w for lang in ("kjv", "ne") for w in m[lang][2]]
    if why and check in ("", "auto"):
        check = "review"
    note = "; ".join(x for x in (note, *dict.fromkeys(why)) if x)
    return {**base, "id": f"{base['line']}#{n}", "incipit": inc,
            "printed": f"{BOOK} {psalter().lxx(k)[0]}.{psalter().lxx(k)[1]}",
            "extent": extent, "chashots": chashots_cell, "refrain": refrain,
            "citation": _citation(keys), "mid_verse": ",".join(mid),
            "kjv": m["kjv"][0], "kjv_fit": m["kjv"][1], "ne": m["ne"][0], "ne_fit": m["ne"][1],
            "check": check or "auto", "note": note}


def _canticle_row(base, inc, book, verse, note) -> dict:
    c, v = verse
    cell = al.fmt_range(LUKE_CODE, c, v, c, v)
    return {**base, "id": f"{base['line']}#1", "incipit": inc, "printed": f"{book} {c}.{v}",
            "extent": "verse", "chashots": "p43.040", "refrain": "",
            "citation": f"{book} {c}.{v}", "mid_verse": "", "kjv": cell, "kjv_fit": "exact",
            "ne": cell, "ne_fit": "exact", "check": "decided", "note": note}


def _doubtful(base, inc, why) -> dict:
    return {**{c: "" for c in COLUMNS}, **base, "id": f"{base['line']}#1", "incipit": inc,
            "check": "doubtful", "note": why}


def _declined(d: T.Declined) -> dict:
    return {**{c: "" for c in COLUMNS}, "id": f"{d.line}#0", "line": d.line, "cue": d.text,
            "check": "declined", "note": d.why}


# --------------------------------------------------------------------------- the draft

def _place(line: str) -> tuple[int, int]:
    from .services import _place as place
    return place(line.split("-")[0].split("#")[0])


def scan(pt=None):
    from .services import load
    pt = pt or load()
    ps = psalter()
    return pt, *T.scan(pt, opens=lambda inc: bool(ps.opens(inc)))


def draft(pt=None, keep: list[dict] | None = None) -> list[dict]:
    """The register: the machine's rows, with a reviewed row (``decided``) of the current
    register kept as it is."""
    pt, cues, declined = scan(pt)
    declined = list(declined) + [T.Declined(c.offset, c.lines, c.text, DECLINED_CUES[c.lines])
                                 for c in cues if c.lines in DECLINED_CUES]
    cues = [c for c in cues if c.lines not in DECLINED_CUES]
    for i, c in enumerate(cues):
        if c.lines in CUE_RUNS_ON:
            last = pt.line_ids.index(CUE_RUNS_ON[c.lines])
            text = " ".join(pt.text[c.offset:pt.starts[last + 1]].split()).rstrip(" .։")
            cues[i] = T.Cue(**{**c.__dict__, "text": text})
    _number_elsewhere(cues)
    rows = [r for c in cues for r in resolve(c)] + [_declined(d) for d in declined]
    kept = {r["id"]: r for r in (keep or []) if r["check"] in KEPT}
    rows = [kept.get(r["id"], r) if r["check"] not in KEPT else r for r in rows]
    return sorted(rows, key=lambda r: (_place(r["line"]), r["id"]))


def read(path: str = REGISTER) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def render(rows: list[dict]) -> str:
    return "".join("\t".join(r[c] for c in COLUMNS) + "\n"
                   for r in [dict(zip(COLUMNS, COLUMNS))] + rows)


def served_rows(rows: list[dict] | None = None) -> list[dict]:
    """The rows 3.1.0 can serve: a citation, not doubtful or declined."""
    rows = read() if rows is None else rows
    return [r for r in rows if r["citation"] and r["check"] not in ("doubtful", "declined")]


# --------------------------------------------------------------------------- the projection

def _ranges(cell: str, numbering: str, fit_cell: str) -> list[dict] | None:
    spans = al.parse_cell(cell)
    if not spans:
        return None
    fits = al.range_fits(fit_cell, len(spans))
    return [{"usfm": s.code, "start_chapter": s.c1, "start_verse": s.v1, "end_chapter": s.c2,
             "end_verse": s.v2, "numbering": "grabar" if s.grabar else numbering, "fit": f}
            for s, f in zip(spans, fits)]


def served_cue(row: dict) -> str:
    """The cue as served: the register's OCR text (which services' ``_cue_offset`` finds
    in the book), with the number the scan prints where the OCR misread it
    (``NUMBER_MISREAD``)."""
    fix = NUMBER_MISREAD.get(row["line"].split("-")[0])
    if not fix or row["number"] != fix[1]:
        return row["cue"]
    return re.sub(rf"(?<![ա-ֆԱ-Ֆ]){fix[0]}(?![ա-ֆԱ-Ֆ])", fix[1], row["cue"], count=1)


def _spans(citation: str) -> dict:
    m = re.match(r"^(?P<book>[A-Za-z ]+?) (?P<c1>\d+)\.(?P<v1>\d+)"
                 r"(?:-(?:(?P<c2>\d+)\.)?(?P<v2>\d+))?$", citation)
    c1, v1 = int(m["c1"]), int(m["v1"])
    c2 = int(m["c2"]) if m["c2"] else c1
    v2 = int(m["v2"]) if m["v2"] else v1
    return {"book": m["book"], "start_chapter": c1, "start_verse": v1, "end_chapter": c2,
            "end_verse": v2}


# The served correction of a renumbered cue (#81, ``Psalms[i].correction``): ``how``
# ``misprint``, ``status`` ``printed`` for every one of P1-P12, since the cue's own words
# (or, for P2, P10 and P11, the print's own course of psalms) settle the number; the
# register's row is the evidence.
RENUMBERED_STATUS = "printed"
CUES_REF = "docs/sources/psalm-cues.tsv"


def correction(row: dict) -> dict | None:
    """The ``correction`` of a row's entry: on the first psalm of a cue whose number the
    print gives wrongly (``RENUMBERED``), the number as printed read as a psalm; else
    None."""
    if row["line"].split("-")[0] not in RENUMBERED or not row["id"].endswith("#1"):
        return None
    return {"how": "misprint", "status": RENUMBERED_STATUS,
            "as_printed": f"Psalms {T.numeral(row['number'])}", "lines": [row["line"]],
            "ref": CUES_REF}


def entry(row: dict) -> dict:
    """A row's ``Psalms`` entry, with ``alignment`` per language (``{"en", "hy"}``)."""
    span = _spans(row["citation"])
    return {**span, "citation": row["citation"], "printed": row["printed"],
            "correction": correction(row), "ranges": [span], "mid_verse": [f for f in ("start", "end", "inner")
                                            if f in row["mid_verse"].split(",")],
            "alignment": {"en": _ranges(row["kjv"], "kjv", row["kjv_fit"]),
                          "hy": _ranges(row["ne"], "ne", row["ne_fit"])},
            "kind": row["kind"], "extent": row["extent"], "cue": served_cue(row)}


def ir9(rows: list[dict]) -> dict:
    """IR-9's weekday psalms: ``{weekday (0 = Monday): psalm id}``, the Advent fast's."""
    by_line = {r["line"].split("-")[0]: r["id"] for r in served_rows(rows)}
    return {str(d): by_line[line] for d, line in sorted(IR9_LINES.items())}


def projection(rows: list[dict] | None = None) -> dict:
    rows = read() if rows is None else rows
    return {"psalms": {r["id"]: entry(r) for r in served_rows(rows)},
            "ir9": {"days": IR9_DAY_PREFIX, "weekdays": ir9(rows), "rubric": IR9_RUBRIC}}


def render_json(data: dict) -> str:
    out = ['{"meta": {"source": "docs/sources/psalm-cues.tsv (python -m dev.print_pass.psalms)"'
           f', "entries": {len(data["psalms"])}}},', '"psalms": {']
    items = list(data["psalms"].items())
    for i, (k, v) in enumerate(items):
        out.append(json.dumps(k, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False)
                   + ("," if i < len(items) - 1 else ""))
    out.append("},")
    out.append('"ir9": ' + json.dumps(data["ir9"], ensure_ascii=False))
    out.append("}")
    return "\n".join(out) + "\n"


VERSE_COUNTS = os.path.join(cli.REPO, "tests", "data", "psalm_verse_counts.json")


def verse_counts() -> str:
    """``psalm_verse_counts.json``: the last verse of each psalm in the 1895 (``grabar``,
    the Septuagint's numbering the citations use, Ps 151 apart) and in the two targets, so
    the tests check bounds with no witness text. Needs the witnesses."""
    ps = psalter()
    grabar: dict[int, int] = {}
    for p, ks in ps.of.items():
        for k in ks:
            c, v = ps.lxx(k)
            grabar[c] = max(grabar.get(c, 0), v)
    cols = {"grabar": grabar, "kjv": wit.verse_counts(wit.kjv(BOOK)),
            "ne": wit.verse_counts(wit.ne(BOOK))}
    return "{\n" + ",\n".join(
        f'"{col}": {{' + ", ".join(f'"{c}": {v}' for c, v in sorted(vc.items())) + "}"
        for col, vc in cols.items()) + "\n}\n"


def counts(rows: list[dict]) -> str:
    c = Counter(r["check"] for r in rows)
    e = Counter(r["extent"] for r in served_rows(rows))
    return (f"{len(rows)} rows: " + ", ".join(f"{k} {c[k]}" for k in CHECKS if c[k])
            + "; served extents: " + ", ".join(f"{k} {v}" for k, v in sorted(e.items())))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--draft", metavar="PATH", help="write a draft register to PATH")
    ap.add_argument("--check-draft", action="store_true",
                    help="exit 1 if the register is not the draft (needs the book text, the "
                         "witnesses and the Ճաշոց draft)")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if psalm_cues.json is not the register's projection")
    ap.add_argument("--counts", action="store_true", help="the register's counts")
    ap.add_argument("--verse-counts", action="store_true",
                    help="rewrite tests/data/psalm_verse_counts.json (needs the witnesses)")
    args = ap.parse_args(argv)
    if args.verse_counts:
        with open(VERSE_COUNTS, "w", encoding="utf-8") as f:
            f.write(verse_counts())
        print(f"wrote {VERSE_COUNTS}")
        return 0
    if args.draft:
        keep = read() if os.path.exists(REGISTER) else []
        rows = draft(keep=keep)
        with open(args.draft, "w", encoding="utf-8", newline="") as f:
            f.write(render(rows))
        print(f"wrote {len(rows)} rows to {args.draft}: {counts(rows)}")
        return 0
    if args.check_draft:
        same = render(draft(keep=read())) == render(read())
        print("the register is the draft" if same else
              f"{REGISTER} differs from the draft: run --draft and review the diff")
        return 0 if same else 1
    if args.counts:
        print(counts(read()))
        return 0
    text = render_json(projection())
    if args.check:
        with open(PSALM_CUES_JSON, encoding="utf-8") as f:
            ok = f.read() == text
        print("psalm_cues.json is current" if ok else
              f"{PSALM_CUES_JSON} is out of date: run python -m dev.print_pass.psalms")
        return 0 if ok else 1
    with open(PSALM_CUES_JSON, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {PSALM_CUES_JSON}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
