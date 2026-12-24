"""Verse alignment of the 1895 Grabar Bible to the KJV and to Nor Ejmiatsin.

A banded dynamic programme over the whole book pairs groups of verses (1:1, 1:2, 2:1, 1:3,
3:1, 1:0, 0:1). The similarity of two groups is, for the KJV, arak29's English glosses of each
Grabar word against the KJV verse's word stems; for Nor Ejmiatsin, shared Armenian word
prefixes. Where one 1895 verse maps to several target verses, a word inside it is placed by the
best split of the verse's words. Ported from the 2026-12-21 versification test.
"""
from __future__ import annotations

import itertools
from functools import lru_cache

from . import align_witness as wit

KJV, NE = "kjv", "ne"

_ARM_STOP = set("եւ ի զի որ ոչ է են էր այս այն նա նոքա իւր իմ քո մեր ձեր ընդ առ ըստ զնա ցնա "
                "նորա նոցա թէ եթէ իբրեւ որպէս այլ իսկ մի եւս ամենայն".split())

_IRREG = dict(
    came="come", sat="sit", fled="flee", spake="speak", went="go", gone="go", saw="see",
    seen="see", took="take", taken="take", gave="give", given="give", began="begin",
    brought="bring", knew="know", known="know", ate="eat", rose="rise", arose="arise",
    stood="stand", wrote="write", written="write", found="find", heard="hear", told="tell",
    sent="send", taught="teach", sought="seek", thought="think", made="make", left="leave",
    kept="keep", led="lead", fell="fall", fallen="fall", slew="slay", slain="slay",
    bare="bear", born="bear", chose="choose", chosen="choose", drank="drink", ran="run",
    held="hold", men="man", women="woman", children="child", brethren="brother",
    feet="foot", spoken="speak", done="do", dead="die", died="die", death="die",
    parents="parent", astonished="amaze", amazed="amaze", marvelled="marvel",
    commanded="order", charged="order", devils="demon", devil="demon", spirit="soul",
    answered="answer", unto="to", thee="you", thou="you", ye="you", saith="say")

# Transpositions a monotone alignment cannot express: (book, 1895 verse) -> (target verse
# for a start, target verse for an end). The Romans doxology is 14:24-26 in 1895 (Armenian
# order) and 16:25-27 in the KJV; Malachi 4:4-6 is in the Septuagint's order in Nor
# Ejmiatsin.
OVERRIDE = {
    KJV: {
        ("Romans", (14, 24)): ((16, 25), (16, 25)), ("Romans", (14, 25)): ((16, 26), (16, 27)),
        ("Romans", (16, 24)): ((16, 25), (16, 25)), ("Romans", (16, 25)): ((16, 26), (16, 26)),
        ("Romans", (16, 26)): ((16, 27), (16, 27)), ("Romans", (16, 27)): ((16, 24), (16, 24)),
    },
    NE: {
        ("Malachi", (4, 4)): ((4, 6), (4, 6)), ("Malachi", (4, 5)): ((4, 4), (4, 4)),
        ("Malachi", (4, 6)): ((4, 5), (4, 5)),
    },
}


def _target(book: str, target: str) -> dict:
    return wit.kjv(book) if target == KJV else wit.ne(book)


def _a_feats_kjv(v):
    out = []
    for g in v.gloss:
        s = {x[:4] for x in g if x not in wit.STOP and len(x) > 2}
        if s:
            out.append(s)
    return out


def _t_feats_kjv(v):
    return {_IRREG.get(x, x)[:4] for x in v.words if x not in wit.STOP and len(x) > 2}


def _a_feats_ne(v):
    out = []
    for w in v.words:
        if w in _ARM_STOP or len(w) < 3:
            continue
        w2 = w[1:] if w[0] in "զյ" and len(w) > 4 else w
        out.append({w2[:4], w[:4]})
    return out


def _t_feats_ne(v):
    s = set()
    for w in v.words:
        if w in _ARM_STOP or len(w) < 3:
            continue
        s.add(w[:4])
        if w[0] in "զյ" and len(w) > 4:
            s.add(w[1:5])
    return s


_FEATS = {KJV: (_a_feats_kjv, _t_feats_kjv), NE: (_a_feats_ne, _t_feats_ne)}


def _sim(afe, tfe) -> float:
    """F1 of the Grabar content words matched in the target and the target's matched."""
    if not afe or not tfe:
        return 0.0
    p = sum(1 for s in afe if s & tfe) / len(afe)
    r = len(tfe & set().union(*afe)) / len(tfe)
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


_MOVES = [(1, 1, 0.0), (1, 2, 0.05), (2, 1, 0.05), (1, 3, 0.1), (3, 1, 0.1), (1, 0, 0.12),
          (0, 1, 0.12)]


@lru_cache(None)
def align(book: str, target: str) -> dict | None:
    """``{1895 verse: (1895 verses, target verses)}``, the group each 1895 verse is in."""
    A, T = wit.arak(book), _target(book, target)
    if not A or not T:
        return None
    ak, tk = wit.ordered(A), wit.ordered(T)
    fa, ft = _FEATS[target]
    AF, TF = [fa(A[k]) for k in ak], [ft(T[k]) for k in tk]
    n, m = len(ak), len(tk)
    band = max(40, abs(n - m) + 25)
    neg = -1e9
    D = {(0, 0): (0.0, None)}
    for i in range(n + 1):
        jc = round(i * m / max(1, n))
        for j in range(max(0, jc - band), min(m, jc + band) + 1):
            if i == 0 and j == 0:
                continue
            best = (neg, None)
            for di, dj, pen in _MOVES:
                pi, pj = i - di, j - dj
                if pi < 0 or pj < 0:
                    continue
                base = D.get((pi, pj), (neg, None))[0]
                if base <= neg / 2:
                    continue
                if di and dj:
                    sc = _sim([s for x in AF[pi:i] for s in x], set().union(*TF[pj:j])) - pen
                else:
                    sc = -pen
                if base + sc > best[0]:
                    best = (base + sc, (pi, pj))
            D[(i, j)] = best
    if (n, m) not in D:
        return None
    groups, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj = D[(i, j)][1]
        groups.append((ak[pi:i], tk[pj:j]))
        i, j = pi, pj
    return {a: g for g in groups for a in g[0]}


def map_pos(book: str, target: str, verse: tuple[int, int], widx: int, where: str
            ) -> tuple[tuple[int, int] | None, str]:
    """The target verse holding word ``widx`` of 1895 ``verse`` (an incipit's first word,
    ``where="start"``, or an explicit's last, ``"end"``), and a note on how it was found."""
    ov = OVERRIDE[target].get((wit.served_head(book), verse))
    if ov:
        return ov[0 if where == "start" else 1], "override"
    W = align(book, target)
    if not W or verse not in W:
        return None, "unaligned"
    As, Ts = W[verse]
    if not Ts:
        # No counterpart: the neighbouring group's verse, inward.
        A0 = wit.arak(book)
        ak = wit.ordered({k: A0[k] for k in W})
        i = ak.index(verse)
        rng = range(i + 1, len(ak)) if where == "start" else range(i - 1, -1, -1)
        for j in rng:
            g = W[ak[j]]
            if g[1]:
                return (g[1][0] if where == "start" else g[1][-1]), "no counterpart"
        return None, "no counterpart"
    if len(Ts) == 1:
        return Ts[0], "" if len(As) == 1 else f"{len(As)}:1"
    # One 1895 verse over several target verses. A reading that starts at the verse's
    # opening or ends at its close takes the group's first or last target verse; a word
    # inside the verse is placed by the best split of its words.
    A, T = wit.arak(book), _target(book, target)
    n_words = len(A[verse].words)
    if where == "start" and widx <= 1:
        return Ts[0], f"1:{len(Ts)} opening"
    if where == "end" and widx >= n_words - 2:
        return Ts[-1], f"1:{len(Ts)} close"
    fa, ft = _FEATS[target]
    v = A[verse]
    wf = []
    for i in range(len(v.words)):
        f = fa(wit.Verse("", v.words[i:i + 1], v.gloss[i:i + 1] if v.gloss else None))
        wf.append(f[0] if f else None)
    tfs = [ft(T[t]) for t in Ts]
    L, K = len(wf), len(Ts)
    best = (-1, None)
    for cuts in itertools.combinations_with_replacement(range(0, L + 1), K - 1):
        b = (0,) + cuts + (L,)
        sc = sum(1 for s in range(K) for i in range(b[s], b[s + 1]) if wf[i] and wf[i] & tfs[s])
        if sc > best[0]:
            best = (sc, b)
        if L > 60 and K > 2:
            break
    b = best[1]

    def seg(i):
        return next(s for s in range(K) if b[s] <= i < b[s + 1] or (s == K - 1 and i >= b[s]))
    order = range(widx, L) if where == "start" else range(widx, -1, -1)
    for i in order:
        if wf[i] and wf[i] & tfs[seg(i)]:
            return Ts[seg(i)], f"1:{K} split"
    return Ts[seg(min(widx, L - 1))], f"1:{K} split (no anchor)"


def verse_map(book: str, target: str, verse: tuple[int, int], where: str
              ) -> tuple[int, int] | None:
    """The target verse a whole 1895 verse starts (or ends) in."""
    A = wit.arak(book)
    if verse not in A:
        return None
    widx = 0 if where == "start" else max(0, len(A[verse].words) - 1)
    return map_pos(book, target, verse, widx, where)[0]


def local_check(book: str, target: str, verse: tuple[int, int], tverse: tuple[int, int],
                margin: float = 0.15) -> bool:
    """A check of one mapped end independent of the book-wide alignment: no target verse
    beside ``tverse`` is clearly more like the 1895 verse (by more than ``margin``). Short
    verses share few content words, so a closer margin flags sound ends."""
    A, T = wit.arak(book), _target(book, target)
    if verse not in A or tverse not in T:
        return False
    fa, ft = _FEATS[target]
    afe = fa(A[verse])
    own = _sim(afe, ft(T[tverse]))
    keys = sorted(T)
    i = keys.index(tverse)
    return all(own >= _sim(afe, ft(T[k])) - margin for k in keys[max(0, i - 1):i + 2] if k != tverse)
