"""Short pluses: words of the 1895 inside a reading's range that the target has no counterpart
for, found word by word.

    python -m dev.print_pass.align --pluses PATH   # the candidates, with the texts to read
                                                   # (witness text: keep it out of the repository)

#121 found the Septuagint and Armenian pluses with a verse-length ratio scan, which cannot
see a plus of a few words. This scan links words instead. Each book is aligned verse by verse
to each target (``align_map.align``). In each verse group, every content word of the 1895 is
linked to at most one content word of the group's target verses, the strongest links first
(competitive linking). Two words link:

- directly: by arak29's English gloss of the Grabar word against the KJV word's stem, or, for
  Nor Ejmiatsin, by a shared word prefix (the Grabar and the modern word often share a root);
- by translation: a word-translation table learned from the texts themselves (IBM model 1,
  both directions, over every book's 1:1 verse groups). It is cross-fitted: the table that
  links a verse's words was learned from the other half of the verses (by ``fold``), so a
  word cannot vouch for itself.

A word left unlinked may still link to a word the neighbouring target verses left over (the
book-wide alignment can be a verse off). A group's ``segment`` is its stretch of content
words where unlinked words most outnumber linked ones (each unlinked word +1, each linked
one -``PENALTY``), less ``FREE`` for each content word of its target verses left unlinked: a
rewording leaves words over on both sides, a plus on one. The group is a candidate where that
is ``RUN`` or more, inside an entry whose fit for that target is ``exact``: content the
target may lack. The scan only finds candidates. Each is read by hand: a fit is ``partial``
where the target lacks content the print reads, whatever its syntax (``align``'s docstring).
A plus of one or two words seldom reaches ``RUN``, so the scan finds few of those.
"""
from __future__ import annotations

from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from typing import NamedTuple

from . import align_map as am
from . import align_witness as wit

LANGUAGES = (am.KJV, am.NE)
RUN = 2.5
PENALTY = 0.5
FREE = 0.5
LINK_FLOOR = 0.15
ITERATIONS = 5
PRUNE = 0.01


# --------------------------------------------------------------------------- words

def arm_key(w: str) -> str:
    """A Grabar or NE word's key: without the prefixed prepositions (զ, յ, ց), cut to four
    letters (the stem, before the case ending)."""
    while len(w) > 4 and w[0] in "զյց":
        w = w[1:]
    return w[:4]


def eng_key(w: str) -> str:
    """A KJV word's (or gloss word's) key: its stem, cut to four letters."""
    return am._IRREG.get(w, w)[:4]


def is_eng_content(w: str) -> bool:
    return len(w) > 2 and w not in FUNCTION_WORDS


# English function words: in the KJV, and in a gloss, where one marks a Grabar function word
# (``ընդ`` "during, for, with", ``ոմն`` "a, certain, someone", ``քում`` "sg, your").
FUNCTION_WORDS = wit.STOP | set(
    "sg pl during here now before after until never ever again very certain someone "
    "something thus way possible whether yet still how why where whence whither while "
    "though although nor neither either because about against toward towards among "
    "without within over under through behind beside therefore wherefore lest every each "
    "any some own self myself himself herself themselves yourselves ourselves other "
    "another same such only both".split())
# Nor Ejmiatsin's (modern) function words, normalized as ``hnorm``.
NE_FUNCTION_WORDS = {w for x in (
    "նա նրա նրան նրանց նրանք նրանից ես ինձ իմ դու քեզ քո մենք մեզ մեր դուք ձեզ ձեր իր "
    "իրենց իրեն այն այս այդ որ ով ինչ ինչպէս երբ որտեղ բայց եւ ու կամ թէ եթէ որովհետեւ "
    "քանի որպէսզի որպէս համար մէջ վրայ տակ մօտ հետ առաջ յետոյ դէպի չէ չէր չեն չի չեմ է "
    "էր են էին եմ էք լինել պիտի կը արդ ահա դեռ արդէն նաեւ էլ միայն բոլոր ամէն ամբողջ "
    "այնտեղ այստեղ այնպէս այսպէս ոչ մի ոչինչ").split() for w in wit.hnorm(x)} | am._ARM_STOP


def is_arm_content(v: wit.Verse, i: int) -> bool:
    """A 1895 word is a content word if its arak29 gloss names no function word (``my``,
    ``which``, ``say``, ``be``, ``for``: pronouns, relatives, auxiliaries, prepositions)
    and some content word; a word with no gloss, if it is at least three letters and not a
    function word."""
    g = v.gloss[i] if v.gloss else ()
    if g:
        return not (g & FUNCTION_WORDS) and any(is_eng_content(x) for x in g)
    w = v.words[i]
    return len(w) >= 3 and w not in am._ARM_STOP


class Token(NamedTuple):
    verse: tuple[int, int]
    index: int            # the word's place in its verse
    keys: tuple           # the translation table's keys: the word's, and its gloss's
    direct: frozenset     # keys that link without the table


def subscription(v: wit.Verse) -> int:
    """Where an epistle's subscription (``առ Կորնթացիս առաջին թուղթ գրեցաւ յԵփեսոսէ``,
    not read) starts in its last verse: the ``առ`` before ``գրեցաւ``; else the verse's
    length."""
    if "գրեցաւ" in v.words:
        w = v.words.index("գրեցաւ")
        starts = [i for i in range(w) if v.words[i] == "առ"]
        if starts:
            return starts[-1]
    return len(v.words)


def a_tokens(verse: tuple[int, int], v: wit.Verse, lang: str) -> list[Token]:
    """A 1895 verse's content words. Direct keys: the gloss (KJV), the prefixes (NE)."""
    out = []
    for i, w in enumerate(v.words[:subscription(v)]):
        if not is_arm_content(v, i):
            continue
        gloss = tuple(sorted({eng_key(x) for x in (v.gloss[i] if v.gloss else ())
                              if is_eng_content(x)}))
        if lang == am.KJV:
            direct = frozenset(gloss)
        else:
            direct = frozenset({arm_key(w)})
        out.append(Token(verse, i, (arm_key(w),) + tuple("=" + g for g in gloss), direct))
    return out


def t_tokens(verse: tuple[int, int], v: wit.Verse, lang: str) -> list[Token]:
    """A target verse's content words."""
    if lang == am.KJV:
        return [Token(verse, i, (eng_key(w),), frozenset({eng_key(w)}))
                for i, w in enumerate(v.words) if is_eng_content(w)]
    return [Token(verse, i, (arm_key(w),), frozenset({arm_key(w)}))
            for i, w in enumerate(v.words) if len(w) >= 3 and w not in NE_FUNCTION_WORDS]


def fold(verse: tuple[int, int]) -> int:
    return (verse[0] + verse[1]) % 2


# --------------------------------------------------------------------------- translation

def groups(book: str, lang: str) -> list[tuple[tuple, tuple]]:
    """The book's verse groups in reading order: (1895 verses, target verses)."""
    W = am.align(book, lang) or {}
    out, seen = [], set()
    for As, Ts in W.values():
        As, Ts = tuple(As), tuple(Ts)
        if As not in seen:
            seen.add(As)
            out.append((As, Ts))
    order = {k: i for i, k in enumerate(wit.ordered(wit.arak(book)))}
    return sorted(out, key=lambda g: order[g[0][0]])


def _book_pairs(args) -> list[tuple[int, list[str], list[str]]]:
    """A book's 1:1 verse groups: (fold, 1895 keys, target keys)."""
    book, lang = args
    A, T = wit.arak(book), am._target(book, lang)
    out = []
    for As, Ts in groups(book, lang):
        if len(As) == 1 and len(Ts) == 1:
            a = [k for t in a_tokens(As[0], A[As[0]], lang) for k in t.keys]
            e = [t.keys[0] for t in t_tokens(Ts[0], T[Ts[0]], lang)]
            if a and e:
                out.append((fold(As[0]), a, e))
    return out


def ibm1(pairs: list[tuple[list[str], list[str]]], iterations: int = ITERATIONS) -> dict:
    """``{(source key, target key): P(target | source)}`` by IBM model 1, with a null source
    word (None); entries under ``PRUNE`` dropped."""
    t: dict = defaultdict(lambda: 1.0)
    for _ in range(iterations):
        count: dict = defaultdict(float)
        total: dict = defaultdict(float)
        for src, tgt in pairs:
            src = src + [None]
            for e in tgt:
                z = sum(t[(a, e)] for a in src)
                for a in src:
                    c = t[(a, e)] / z
                    count[(a, e)] += c
                    total[a] += c
        t = defaultdict(float, {k: c / total[k[0]] for k, c in count.items()})
    return {k: p for k, p in t.items() if p >= PRUNE and k[0] is not None}


def _train(args) -> tuple:
    lang, f, direction, pairs = args
    use = [(a, e) if direction == "a2t" else (e, a) for g, a, e in pairs if g != f]
    return lang, f, direction, ibm1(use)


class Tables(NamedTuple):
    """Per fold: P(target | 1895) and P(1895 | target), each learned from the other fold."""
    a2t: dict
    t2a: dict

    def score(self, f: int, x: "Token", y: "Token") -> float:
        t = y.keys[0]
        return max((max(self.a2t[f].get((a, t), 0.0), self.t2a[f].get((t, a), 0.0))
                    for a in x.keys), default=0.0)


def tables(lang: str, books=None) -> Tables:
    """The cross-fitted tables, learned from ``books`` (every book of ``wit.BOOKS``)."""
    with ProcessPoolExecutor() as ex:
        pairs = [p for ps in ex.map(_book_pairs, [(b, lang) for b in books or wit.BOOKS])
                 for p in ps]
        out = {"a2t": {}, "t2a": {}}
        jobs = [(lang, f, d, pairs) for f in (0, 1) for d in out]
        for _, f, d, t in ex.map(_train, jobs):
            out[d][f] = t
    return Tables(out["a2t"], out["t2a"])


# --------------------------------------------------------------------------- linking

def direct(x: Token, y: Token, lang: str) -> bool:
    """A link without the table: a shared key (the gloss's, for the KJV), or for NE, a
    shared stem: the first three letters of the four-letter keys."""
    if x.direct & y.direct:
        return True
    if lang == am.NE:
        a, b = x.keys[0], y.keys[0]
        n = next((k for k, (p, q) in enumerate(zip(a, b)) if p != q), min(len(a), len(b)))
        return n >= 3
    return False


def link(a: list[Token], t: list[Token], lang: str, tab: Tables | None, f: int,
         used: set) -> set[int]:
    """Competitive linking: the indexes into ``a`` linked to a token of ``t`` whose index is
    not in ``used`` (updated). Strongest first, a direct key counting 1.0; ties go to the
    nearer place in the two sequences."""
    pairs = []
    for i, x in enumerate(a):
        for j, y in enumerate(t):
            if j in used:
                continue
            s = 1.0 if direct(x, y, lang) else (tab.score(f, x, y) if tab else 0.0)
            if s >= LINK_FLOOR:
                pairs.append((-s, abs(i / max(1, len(a)) - j / max(1, len(t))), i, j))
    pairs.sort()
    done = set()
    for _, _, i, j in pairs:
        if i not in done and j not in used:
            done.add(i)
            used.add(j)
    return done


def segment(linked: list[bool], penalty: float = PENALTY) -> tuple[float, int, int]:
    """(score, first, last): the stretch where unlinked words most outnumber linked ones,
    each unlinked +1 and each linked -``penalty``; (0, -1, -1) if every word is linked."""
    best, cur, start = (0.0, -1, -1), 0.0, 0
    for n, ok in enumerate(linked):
        if cur <= 0:
            cur, start = 0.0, n
        cur += -penalty if ok else 1.0
        if cur > best[0]:
            best = (cur, start, n)
    return best


@dataclass
class GroupScan:
    """One verse group, linked: ``scan_book`` fills ``linked`` in two passes, then ``free``."""
    verses: tuple             # the 1895 verses of the group
    targets: tuple            # its target verses
    tokens: list[Token]       # the 1895 content words, in order
    linked: list[bool]
    free: list[Token] = field(default_factory=list)  # target content words left unlinked

    def segment(self) -> tuple[float, int, int]:
        return segment(self.linked)

    def segment_verses(self) -> list[tuple[int, int]]:
        sc, i, j = self.segment()
        return list(dict.fromkeys(x.verse for x in self.tokens[i:j + 1])) if sc else []


def scan_book(book: str, lang: str, tab: Tables | None) -> list[GroupScan]:
    """Every verse group of one book against one target, its words linked."""
    A, T = wit.arak(book), am._target(book, lang)
    if not A or not T:
        return []
    gs = groups(book, lang)
    tkeys = wit.ordered(T)
    tpos = {k: i for i, k in enumerate(tkeys)}
    ttok = {k: t_tokens(k, T[k], lang) for k in tkeys}
    tused = {k: set() for k in tkeys}
    out = []
    for As, Ts in gs:
        a = [x for v in As for x in a_tokens(v, A[v], lang)]
        flat = [(k, j) for k in Ts for j in range(len(ttok[k]))]
        used: set = set()
        done = link(a, [ttok[k][j] for k, j in flat], lang, tab, fold(As[0]), used)
        for n in used:
            k, j = flat[n]
            tused[k].add(j)
        out.append(GroupScan(As, Ts, a, [i in done for i in range(len(a))]))
    # A word left over may link to what a neighbouring target verse left.
    for gi, g in enumerate(out):
        if g.targets:
            near = [tpos[g.targets[0]] - 1, tpos[g.targets[-1]] + 1]
        else:
            prev = next((h.targets[-1] for h in reversed(out[:gi]) if h.targets), None)
            nxt = next((h.targets[0] for h in out[gi + 1:] if h.targets), None)
            near = [tpos[k] for k in (prev, nxt) if k is not None]
        for k in (tkeys[i] for i in near if 0 <= i < len(tkeys)):
            left = [n for n, ok in enumerate(g.linked) if not ok]
            if not left:
                break
            free = [j for j in range(len(ttok[k])) if j not in tused[k]]
            used = set()
            done = link([g.tokens[n] for n in left], [ttok[k][j] for j in free], lang, tab,
                        fold(g.verses[0]), used)
            for n in used:
                tused[k].add(free[n])
            for n in done:
                g.linked[left[n]] = True
    for g in out:
        g.free.extend(ttok[k][j] for k in g.targets for j in range(len(ttok[k]))
                      if j not in tused[k])
    return out


# --------------------------------------------------------------------------- the candidates

_TABLES: dict = {}


def _init(tabs: dict) -> None:
    _TABLES.update(tabs)


def _scan(args) -> tuple[str, str, list[GroupScan]]:
    book, lang = args
    return book, lang, scan_book(book, lang, _TABLES.get(lang))


def scan(books, langs=LANGUAGES, tabs: dict | None = None) -> dict:
    """``{(book, lang): [GroupScan]}``; the tables are learned from every book unless given."""
    tabs = tabs if tabs is not None else {lang: tables(lang) for lang in langs}
    with ProcessPoolExecutor(initializer=_init, initargs=(tabs,)) as ex:
        return {(b, lang): gs for b, lang, gs in ex.map(_scan, [(b, lang) for b in books
                                                              for lang in langs])}


def score(g: GroupScan) -> float:
    """The group's segment, less ``FREE`` for each target word left unlinked: words the
    1895 has and the target lacks, not words each has the other lacks (a rewording)."""
    return g.segment()[0] - FREE * len(g.free)


def range_verses(book: str, spans) -> set:
    """The 1895 verses ``spans`` (``align.Span``) hold, in the 1895's own numbering."""
    A = wit.arak(book)
    return {k for s in spans for k in A
            if (s.c1, s.v1) <= k <= (s.c2, s.v2) and k[1] < wit.DUPLICATE}


def candidates(rows: list[dict], scans: dict, run: float = RUN) -> list[dict]:
    """Each verse group scoring ``run`` or more whose segment lies in the range of an entry
    that fits ``exact`` in that target: ``{lang, book, group, score, verses, entries}``,
    ``verses`` being the segment's verses in range and ``entries`` the served
    sub-references whose range holds them."""
    from . import align
    by_book: dict = {}
    for r in align.entries(rows).values():
        for lang in LANGUAGES:
            if r[f"{lang}_fit"] != "exact":
                continue
            if any(s.armenian for s in align.parse_cell(r[lang]) or []):
                continue          # text the target has no verses for: decided
            spans = [s for s in align.parse_cell(r["grabar"]) or [] if not s.armenian]
            for book in {align.HEADS[s.code] for s in spans}:
                inside = range_verses(book, [s for s in spans if align.HEADS[s.code] == book])
                by_book.setdefault((book, lang), []).append((r, inside))
    out = []
    for (book, lang), ents in sorted(by_book.items()):
        for g in scans.get((book, lang), []):
            sc = score(g)
            if sc < run:
                continue
            seg = g.segment_verses()
            hit = [(r, [v for v in seg if v in inside]) for r, inside in ents]
            hit = [(r, vs) for r, vs in hit if vs]
            if hit:
                out.append({"lang": lang, "book": book, "group": g, "score": sc,
                            "verses": sorted({v for _, vs in hit for v in vs}),
                            "entries": [(r["served"], r["ids"]) for r, _ in hit]})
    return out


# --------------------------------------------------------------------------- the sheet

def _clip(text: str, n: int, end: bool) -> str:
    return text if len(text) <= n else ("… " + text[-n:] if end else text[:n] + " …")


def sheet_lines(c: dict) -> list[str]:
    """One candidate as the reviewer reads it: the 1895 verses with the segment's words in
    ⟦ ⟧ (glossed), the target verses, and the neighbouring target verses' facing ends."""
    g, book, lang = c["group"], c["book"], c["lang"]
    A, T = wit.arak(book), am._target(book, lang)
    sc, i, j = g.segment()
    seg = {(x.verse, x.index): ok for x, ok in zip(g.tokens[i:j + 1], g.linked[i:j + 1])}
    out = [f"## {book} {' '.join(f'{c}:{v}' for c, v in g.verses)} -> {lang} "
           f"{' '.join(f'{c}:{v}' for c, v in g.targets) or '(none)'}  score {sc:g}-"
           f"{FREE:g}x{len(g.free)}={c['score']:g}",
           "   entries: " + "; ".join(s + (f" [{ids}]" if ids else "") for s, ids in c["entries"])]
    for v in g.verses:
        words = []
        for k, w in enumerate(A[v].words):
            if (v, k) in seg:
                gl = ",".join(sorted(A[v].gloss[k]))[:24] if A[v].gloss else ""
                words.append(f"⟦{w}⟧" if seg[(v, k)] else f"⟦{w}/{gl}⟧")
            else:
                words.append(w)
        out.append(f"   1895 {v[0]}:{v[1]}  " + " ".join(words))
    tk = wit.ordered(T)
    if g.targets:
        a, b = tk.index(g.targets[0]), tk.index(g.targets[-1])
        if a > 0:
            out.append(f"   {lang} {tk[a - 1][0]}:{tk[a - 1][1]} (before)  "
                       + _clip(T[tk[a - 1]].text, 120, True))
        for t in g.targets:
            out.append(f"   {lang} {t[0]}:{t[1]}  {T[t].text}")
        if b + 1 < len(tk):
            out.append(f"   {lang} {tk[b + 1][0]}:{tk[b + 1][1]} (after)  "
                       + _clip(T[tk[b + 1]].text, 120, False))
    out.append("   free: " + " ".join(T[x.verse].words[x.index] for x in g.free))
    return out


def write_sheet(rows: list[dict], path: str, run: float = RUN) -> int:
    """Scan the register's books and write every candidate to ``path``; the count."""
    from . import align
    books = sorted({align.HEADS[s.code] for r in rows for s in align.parse_cell(r["grabar"])
                    or [] if not s.armenian})
    cs = candidates(rows, scan(books), run)
    with open(path, "w", encoding="utf-8") as f:
        for n, c in enumerate(cs, 1):
            f.write(f"#{n} " + "\n".join(sheet_lines(c)) + "\n\n")
    return len(cs)
