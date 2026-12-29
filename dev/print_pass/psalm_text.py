"""The psalm and Մեսեդի cues of the printed Տօնացոյց, read from the book text alone.

A cue is the print's marker «Սաղ.» / «Սաղմոս» («Մեսե.», «Մեսեդի» for a Մեսեդի), an optional
number, and what follows up to the service's next item: incipits, «կց.» before the sung
verse, «փոխ.» before the refrain, «լման ասա» (said whole) and «մինչեւ ցայն տեղին» (sung up
to a place). ``scan`` finds every marker and either parses it into a ``Cue`` or says why
it opens none (``Declined``): an Alleluia verse («Ալէ. սաղ.»), a rubric that reads another
service's psalm again («Սաղմոս եւ Գիրք … առաւօտեանն է»), the psalm "proper to the day",
the word «սաղմոս» inside a hymn's text. This module needs no witness text: which psalm and
verse an incipit names is ``psalms``'s.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .text import PrintText

_W = r"Ա-Ֆա-ֆև"
LETTER = {"Ա": 1, "Բ": 2, "Գ": 3, "Դ": 4, "Ե": 5, "Զ": 6, "Է": 7, "Ը": 8, "Թ": 9,
          "Ժ": 10, "Ի": 20, "Լ": 30, "Խ": 40, "Ծ": 50, "Կ": 60, "Հ": 70, "Ձ": 80, "Ղ": 90,
          "Ճ": 100}
# Letters the print (and the OCR) confuse: a number whose psalm has no verse with the
# incipit is retried with one of these swapped (the words win: P1-P11).
CONFUSABLE = [set("ԳԴ"), set("ԵԶԷԸ"), set("ԻԽ")]


def numeral(s: str) -> int | None:
    """An Armenian numeral, one letter per decimal place, largest first; else None."""
    s = (s or "").upper()
    if not s or any(c not in LETTER for c in s):
        return None
    v = [LETTER[c] for c in s]
    places = [len(str(x)) for x in v]
    if places != sorted(places, reverse=True) or len(set(places)) != len(places):
        return None
    return sum(v)


def confusable_variants(s: str) -> list[int]:
    """The numbers ``s`` reads as with one confusable letter swapped."""
    out, s = [], (s or "").upper()
    for i, c in enumerate(s):
        for group in CONFUSABLE:
            if c in group:
                for alt in sorted(group - {c}):
                    n = numeral(s[:i] + alt + s[i + 1:])
                    if n is not None and n not in out:
                        out.append(n)
    return out


_CONS = "բգդզթժլխծկհձղճմյնշչպջռսվտրցփքֆ"


def norm(s: str) -> str:
    """Words for matching: lower case, ՚ and punctuation dropped, և as եւ, օ as աւ, and the
    print's spellings of one word folded (an epenthetic ը, «քոյ» for «քո», «վայել է»)."""
    s = s.lower().replace("վայել է", "վայելէ").replace("և", "եւ").replace("օ", "աւ")
    s = re.sub(r"[՚`'’՛՜՞]", "", s)
    s = re.sub(r"\s+", " ", re.sub(r"[^ա-ֆ ]", " ", s)).strip()
    s = re.sub(r"(?<![ա-ֆ])քոյ(?![ա-ֆ])", "քո", s)
    return re.sub(rf"(?:(?<![ա-ֆ])|(?<=[{_CONS}]))ը(?=[{_CONS}])", "", s)


MARKER = re.compile(rf"(?<![{_W}])(?P<m>[Սս]աղ(?:մոս)?|Մեսե(?:դի|ղի|դ)?)(?![ա-ֆ])")
_NUM = r"[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃ]{1,4}"
# A performance note, not an incipit: the tone or the manner, «թիւ», the psalter's unit.
_NOTE_WORDS = (r"(?:ձայնիւ|ողբաձայն|ստողոգի(?:\s+մահու)?|թիւ|առաջին\s+փոխ"
               r"|յաջակողմեան\s+դասէն)")
_NUMBER = re.compile(
    rf"^\s*[.,՝։]?\s*(?:(?:կց|կցորդ)\s*[.,՝]\s*)?(?P<num>{_NUM})"
    rf"(?:\s*[.,․՝]|\s+(?=[Ա-Ֆ])|\s+(?={_NOTE_WORDS}|կց))")
# What ends a cue: the service's next item. A reading, a hymn, a prayer, another cue.
_ITEM = re.compile(
    rf"^(?:Մարգարէ|Մարգագարէ|Առաքեալ|Գործք|Աւետարան(?!եց)|Կաթ|Առակ|Գիրք|Ընթերց|Ալէ|Քարոզ"
    rf"|Աղօթք|Հմբ|Համբ\.|Շարական|Մեծ\.|Հարց|Սրբասաց|Մեսե|Ճաշու|Յերեկոյ|Արձակման\s+աւետ"
    rf"|Լոյս\s+զուարթ|Հայր\s+մեր|Տէրունական|Խաղաղական|Արեւագալ|Եւ\s+(?:ապա|զկնի|յասելն|ընթեռն"
    rf"|մտեալ|յաւարտ|՚ի\s+յաւարտ|արձակման)|Զկնի|Մինչեւ\s+ց|Մինչեւ\s+՚ի)"
    rf"|^(?:Սաղ|Սաղմոս|Իսկ|Ապա|Տօն|Մկք|Երգ|Փառք|Այժմ|Կիւրակէ|Երկուշաբաթ|Երեքշաբաթ|Չորեքշաբաթ"
    rf"|Հինգշաբաթ|Ուրբաթ|Շաբաթ|Աւագ|Հինգերորդ|Չորրորդ|Երրորդ|Երկրորդ|Վեցերորդ|Առաջին"
    rf"|Եօթներորդ|Ութերորդ|Դարձեալ|Սուրբ\s+աստուած)(?![ա-ֆ])"
    rf"|^(?:ահ|աձ|բկ|բձ|գկ|գձ|դկ|դձ|ակ|այ|մկ)[.,]|^(?:զկնի|ապա)(?![ա-ֆ])|^եւ\s+արձակման")
# A reading inside a segment, with no stop before it («Մի՛ ընկենուր Գիրք ա. Թագ.»).
_EMBEDDED = re.compile(r"\s(?:Գիրք|Առաքեալն?|Մարգարէ|Աւետարան|Գործք|Կաթ|Առակ)(?=[\s.,՝]|$)")
_REFRAIN = re.compile(r"^(?:փոխ|Փոխ)(?![ա-ֆ])\s*[.,՝]?\s*(?P<rest>.*)$", re.S)
_KC = re.compile(r"^(?:կցորդ|կց)(?![ա-ֆ])\s*[.,՝]?\s*(?P<rest>.*)$", re.S)
_TRAILING_REFRAIN = re.compile(r"\s*,\s*(?:փոխ|Փոխ)$")
_MID_REFRAIN = re.compile(r"\s*,\s*(?:փոխ|Փոխ)(?![ա-ֆ])\s*[,.՝]\s*")
_WHOLE = re.compile(r"(?:զփոխն?\s*|զփոխս\s*)?(?:թիւ\s*)?լման\s+աս[ատ]")
_NOTE = re.compile(rf"^(?:{_NOTE_WORDS}\s*[.,]?\s*)+")
_TRAILING_NOTE = re.compile(rf"(?:\s*[,.]\s*{_NOTE_WORDS})+$")
_BOUND = re.compile(r"մինչեւ\s+ցայն\s+տեղին\s+(?:թէ|յորում\s+ասէ)\s*[՝,.]?\s*(?P<to>.*)$")


@dataclass
class Cue:
    offset: int                 # the marker's place in the text
    end: int                    # where the cue ends
    lines: str                  # its line span, as print-citations.tsv writes one
    kind: str                   # "psalm" or "mesedi"
    number: str                 # the printed number, as printed ("" for none)
    text: str                   # the cue as printed, on one line
    incipits: list[str] = field(default_factory=list)   # the incipits, in order
    sung: str = ""              # the incipit «կց.» marks as the sung verse
    refrains: list[str] = field(default_factory=list)   # the incipits after «փոխ»
    whole: bool = False         # «լման ասա»
    bound: str = ""             # «մինչեւ ցայն տեղին թէ՝ …»: the words it is sung up to
    prefix: str = ""            # the word before the marker («Ճաշու», «Արձակման», …)


@dataclass
class Declined:
    offset: int
    line: str
    text: str
    why: str


def span(pt: PrintText, a: int, b: int) -> str:
    """The line span of text ``a``..``b``: ``p489.044`` or ``p489.044-045``."""
    l1, l2 = pt.line_at(a), pt.line_at(max(a, b - 1))
    if l1 == l2:
        return l1
    return f"{l1}-{l2[5:]}" if l1[:4] == l2[:4] else f"{l1}-{l2}"


def _segments(s: str) -> list[tuple[str, int, str]]:
    """``s`` split at its stops: (segment, end, the stop after it)."""
    out, start = [], 0
    for m in re.finditer(r"[.․։:]", s):
        out.append((s[start:m.start()], m.start(), m.group()))
        start = m.end()
    out.append((s[start:], len(s), ""))
    return out


# A marker that opens no cue, by what follows it: why.
_NOT_A_CUE = (
    (re.compile(r"^\s*[.,]?\s*(?:եւ\s+)?զ?[Գգ]իրք|^\s*եւ\s+զգիրք"),
     "a rubric that reads another service's psalm again"),
    (re.compile(r"^\s*ըստ\s+աւուր\s+պատշաճին"), "the psalm proper to the day"),
    (re.compile(r"^\s*[.,]?\s*Մեծացուսցէ"), "the Magnificat, a canticle Մեսեդի (later)"),
)
_FEAST_NAMED = r"(?:[Գգ]ալը?ստեան|Ծննդեան|Յարութեան|Խաչի)"
_MESEDI_DECLINED = (
    (re.compile(r"^\s*երեք\s+են"), "a Մեսեդի with alternatives, one said on the day (later)"),
    (re.compile(r"^[^։:]{0,30}(?:՚ի\s+ձայնէն|ըստ\s+ձայնին)|^\s*[.,]?\s*եւ\s+Հմբ"),
     "a Մեսեդի set by the tone (later)"),
    (re.compile(r"^\s*[.,]?\s*Մեծացուսցէ"), "the Magnificat, a canticle Մեսեդի (later)"),
    (re.compile(rf"^\s*[.,]?\s*{_FEAST_NAMED}\s*(?:[։:]|$)"),
     "a Մեսեդի named by the feast, not cued"),
)


def scan(pt: PrintText, opens=None) -> tuple[list[Cue], list[Declined]]:
    """Every marker of the text, as a cue or a declined marker, in the text's order.
    ``opens(incipit)`` says whether an incipit opens a psalm: after a full stop, a segment
    that does continues the cue (the Eastertide course, «սաղ. ԺԳ. Ասաց անզգամն։ Տէր ո՞վ
    կացցէ։ Պահեա զիս։», p485.067)."""
    cues, declined = [], []
    text = pt.text
    last_end = -1
    for m in MARKER.finditer(text):
        at = m.start()
        if at < last_end:
            continue            # «Սաղ. Սաղմոս ասացէք»: the incipit's own word
        line = pt.line_at(at)
        before = text[max(0, at - 30):at]
        tail = text[m.end():m.end() + 400]
        snippet = re.sub(r"\s+", " ", text[at:at + 80])

        def decline(why):
            declined.append(Declined(at, line, snippet, why))
        if re.search(r"Ալէ\s*[.,]?\s*$", before):
            decline("an Alleluia verse")
            continue
        if m.group("m").startswith("Մեսե") and re.match(r"^\s*[.,]?\s*[Սս]աղ", tail):
            decline("the Մեսեդի marker of the cue that follows")
            continue
        if m.group("m") == "սաղմոս" and re.match(r"^\s*,?\s*[ա-ֆ]", tail) and not re.match(
                rf"^\s*,?\s*(?:կց|ըստ|{_NOTE_WORDS})", tail):
            decline("the word «սաղմոս» in a hymn's or a verse's text")
            continue
        why = next((w for pat, w in _NOT_A_CUE if pat.search(tail[:40])), None)
        if why is None and m.group("m").startswith("Մեսե"):
            why = next((w for pat, w in _MESEDI_DECLINED if pat.search(tail[:40])), None)
        if why:
            decline(why)
            continue
        cue = _parse(pt, m, opens)
        if isinstance(cue, Declined):
            declined.append(cue)
        else:
            cues.append(cue)
            last_end = cue.end
    return cues, declined


def _parse(pt: PrintText, m: re.Match, opens=None) -> Cue | Declined:
    text = pt.text
    at = m.start()
    pre = re.findall(rf"([{_W}]+)[.,՝]?\s*$", text[max(0, at - 20):at])
    # «Մեսեդ. Սաղ. Ծ.»: a Մեսեդի cued by its psalm marker
    mesedi = m.group("m").startswith("Մեսե") or bool(pre and pre[-1].startswith("Մեսե"))
    kind = "mesedi" if mesedi else "psalm"
    rest = text[m.end():m.end() + 400]
    nm = _NUMBER.match(rest)
    number = ""
    if nm and numeral(nm.group("num")) is not None:
        number, pos = nm.group("num"), nm.end()
    else:
        pos = re.match(r"^\s*[.,՝։]?", rest).end()
    body = rest[pos:]
    incipits, refrains, sung = [], [], ""
    whole, bound = False, ""
    refrain_next = kc_next = False
    end = 0
    for seg, s1, stop in _segments(body):
        piece = seg.strip(" ,՝")
        full = stop in "։:" and stop != ""
        if piece:
            if (incipits or whole) and not refrain_next and not kc_next and _ITEM.match(piece):
                break
            if not incipits and not whole and _ITEM.match(piece) and not re.match(
                    r"^(?:Առաջին|Երկրորդ)\s+փոխ|^Սաղմոս\s+ասաց", piece):
                break
            emb = _EMBEDDED.search(piece)
            cut = bool(emb)
            if emb:
                piece = piece[:emb.start()].strip(" ,՝")
            r = _REFRAIN.match(piece)
            if r:
                refrain_next, piece = True, r.group("rest").strip(" ,՝")
            k = _KC.match(piece)
            if k:
                kc_next, piece = True, k.group("rest").strip(" ,՝")
            piece = re.sub(rf"^{_FEAST_NAMED}\s*[,՝]?\s*", "", piece)
            piece = _NOTE.sub("", piece).strip(" ,՝")
            k2 = _KC.match(piece)
            if k2 and not kc_next:
                kc_next, piece = True, k2.group("rest").strip(" ,՝")
            piece = _TRAILING_NOTE.sub("", piece).strip(" ,՝")
            mid = _MID_REFRAIN.search(piece)
            if mid and piece[:mid.start()].strip():
                split_refrain = piece[mid.end():].strip(" ,՝")
                piece = piece[:mid.start()].strip(" ,՝")
            else:
                split_refrain = ""
            if _WHOLE.search(piece):
                whole = True
                piece = _WHOLE.sub("", piece).strip(" ,՝")
                piece = _NOTE.sub("", piece).strip(" ,՝")
            b = _BOUND.search(piece)
            if b:
                bound = b.group("to").strip(" ,՝")
                piece = piece[:b.start()].strip(" ,՝")
                if not bound:
                    nxt = re.match(r"^[^.։:]*", body[s1 + 1:]).group().strip(" ,՝")
                    bound = nxt
            trailing = bool(_TRAILING_REFRAIN.search(piece))
            piece = _TRAILING_REFRAIN.sub("", piece).strip(" ,՝")
            if piece and not re.fullmatch(_NOTE_WORDS, piece):
                if refrain_next:
                    refrains.append(piece)
                    refrain_next = False
                elif kc_next:
                    sung = piece
                    incipits.append(piece)
                    kc_next = False
                elif bound and piece == bound:
                    pass
                else:
                    incipits.append(piece)
            if split_refrain:
                refrains.append(split_refrain)
            if trailing:
                refrain_next = True
            end = s1
            if cut:
                break
        if full:
            if not (incipits or whole):
                continue
            nxt = body[s1 + 1:s1 + 60].strip()
            if re.match(r"^(?:փոխ|Փոխ|կց)(?![ա-ֆ])", nxt):
                continue
            if not incipits and whole:
                continue            # «Սաղ. ԻԴ. լման ասա։ Առ քեզ տէր համբարձի։»
            if bound and not refrains and re.match(r"^(?:փոխ|Փոխ)", nxt):
                continue
            if opens is not None and _next_opens(nxt, opens):
                continue
            break
    if not incipits and not whole:
        return Declined(at, pt.line_at(at), re.sub(r"\s+", " ", text[at:at + 80]),
                        "no incipit")
    stop_at = m.end() + pos + end
    printed = re.sub(r"\s+", " ", text[at:stop_at]).strip(" .,")
    return Cue(at, stop_at, span(pt, at, stop_at), kind, number, printed, incipits, sung,
               refrains, whole, bound, pre[-1] if pre else "")


def _next_opens(nxt: str, opens) -> bool:
    seg = re.split(r"[.․։:]", nxt, maxsplit=1)[0].strip()
    return bool(seg) and not _ITEM.match(seg) and opens(seg)
