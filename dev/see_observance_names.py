"""Draft the heading -> id register for a see's observance names (design section 3, "As built"
item 7). Nothing is served from it yet: it is the register a later PR serves from, once
reviewed.

    python dev/see_observance_names.py --draft DIR        # redraft the register from DIR
    python dev/see_observance_names.py --check-draft DIR  # exit 1 if the redraft differs
    python dev/see_observance_names.py --counts DIR       # the measurement (JSON)

``DIR`` is the maintainer's folder of one see's editions, named for its publisher
(``Էջմիածին``): ``<year>.txt`` (``dev/oratsoyts_pdf.py``'s text) or ``<year>.pdf``. The
texts are the publishers' and never committed; the register keeps each heading component,
which is a name, and nothing else of the day (no rubric, hymn or note).

``docs/sources/traditions-design.md`` section 3, "Observance names", steps 1-4: each
component of a calendar day's heading is resolved to catalog ids by every Armenian form
the catalog knows (``approved_hy`` and ``source_hy`` of ``dev/observance_name_review.tsv``,
a joined row's ``approved_hy`` split beside its ``component_ids``), exactly after the fold
below; the days' ``is_comm`` sets are then compared with the default's. Position labels and
fast words are marked and not compared.

A day's components (``day_components``) are its heading's, which ends at the first rubric
(``heading``), and two observances Etchmiadzin names after the rubrics instead (``notes``):
the Remembrance of the Dead and a Barekendan.

``docs/verification/see-observance-names.tsv``, one row per distinct component (by its
fold, not per day), columns ``text editions days first id match check note``:

- ``text``: the component as the editions print it most often (whitespace collapsed; the
  extracted text breaks words where the print wraps a line, «Յովհան նու», and the fold
  joins them again); ``editions``, ``days``: how many editions and days print it;
  ``first``: the first date that does;
- ``id``: the catalog id the component resolves to, ``a — b`` for a component naming
  several canons, empty where none is found;
- ``match``: ``exact`` (a catalog form, as printed), ``fold`` (a catalog form under
  ``fold``), ``proposed`` (a near form: the folds' ``difflib`` ratio, the catalog form whose
  words it holds in any order, a catalog form it begins, or the component split into
  several catalog names; never served until decided; where two of these disagree the
  ``id`` is left empty and the ``note`` names both), ``none`` (no
  form near enough: a candidate new observance, design decision 12), or an excluded kind:
  ``position`` (a position label, «Գ օր Ս. Ծննդեան պահոց», «Ա կիր. զկնի …», which follows
  the readings) and ``fast`` (a fast word, «Պահք», «Սկիզբն պահոց»); an excluded row's
  ``id`` is filled only where it resolves exactly or under the fold, for reference;
- ``check``: ``auto`` (exact, fold, and the excluded kinds), ``review`` (proposed, none),
  ``decided`` (the maintainer's: kept as it stands on a redraft, ``id``, ``match`` and
  ``note`` included; a decided row with an empty ``id`` is a component that names no
  served observance);
- ``note``: how a proposed match was found, and its candidates.

``--counts`` compares, day by day over the held editions, the ``is_comm`` ids the register
resolves (``exact``, ``fold``, ``decided``; with ``--accept-proposed`` a proposal with an id
too) with the default's ``Observances`` (no ``see``): days whose sets differ by an id the
see adds, an id it drops, or a component left unresolved. Position ids
(``engine._POSITION_IDS``, ``is_comm`` or not) are left out on both sides, and the two
observances the engine dates (``dated_ids``) are counted apart. A measurement only:
nothing is served.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import csv
import difflib
import io
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dev"))

import verify_oratsoyts as v  # noqa: E402

REGISTER = ROOT / "docs" / "verification" / "see-observance-names.tsv"
REVIEW_TSV = ROOT / "dev" / "observance_name_review.tsv"
COLUMNS = ("text", "editions", "days", "first", "id", "match", "check", "note")
SEP = " — "
SERVED = ("exact", "fold")          # the matches the register resolves without review
EXCLUDED = ("position", "fast")     # not compared (design section 3, step 2)

# A proposal's thresholds, on ``difflib`` ratios of the folded forms: a whole component, and
# each part of a component split into several names.
NEAR = 0.80
NEAR_PART = 0.85
# A word proposal (``_reordered``): the share of a catalog form's letters whose words the
# component holds, and the least ratio of the form's length to the component's.
WORDS = 0.90
LENGTH = 0.75


# ------------------------------------------------------------------ the fold

def fold(text: str) -> str:
    """The comparison form: case folded, «և» spelled «եւ», and only letters kept, so spaces
    (the extracted text's line breaks), punctuation («՝», «`», «.», «,») and digits do not
    count. The Armenian counterpart of ``dev/hy_discrepancy.normalized`` (space and case),
    with punctuation: ``dev/observance_names.py``'s folds are the English position and eve
    strippers, which the Armenian forms do not need (positions are marked here instead)."""
    t = text.casefold().replace("և", "եւ")
    return "".join(ch for ch in t if ch.isalpha())


def _collapse(text: str) -> str:
    return " ".join(text.split())


# ------------------------------------------------------------------ the heading

# A component that opens a rubric: an office's abbreviation (with or without its period,
# «Օրհ. …», «Օրհ գձ. …»), a hymn's tone («աձ. Երգեսցուք»), or an office's or hymn's cue
# word. The heading ends there; everything after it is the day's order of service.
_RUBRIC_ABBR = re.compile(r"^(?:(?:Օրհ|Հրց|Մնկ|Ժմտ|Ճշ|Հմբ|Քրզ|Աղթ|Շրկ|Սրբ|Ընթ|Սղմ|Ապշ|Հնգ)(?:[.\s]|$)"
                          r"|Մեծ\.|[աբգդ]\s?[ձկ]\.)")
# Cue words, compared with the component's fold so a letter-spaced cue («Ի տե ղի») is caught.
_RUBRIC_WORDS = ("աւտրն", "երգ", "իտեղի", "իգիշերին", "նախատօնակ", "յերեկոյին", "զկնի",
                 "առաւօտու", "թափօր", "գիրք", "արձակման", "կանոնագլուխ", "յառաջքան",
                 "այսօրսկսեա", "սաղմ", "հետ")
# The same abbreviations inside a component the print does not close with a colon.
_RUBRIC_INSIDE = re.compile(r"\s(?:Օրհ|Հրց|Մնկ|Ժմտ|Ճշ|Հմբ|Քրզ|Աղթ|Շրկ|Սրբ|Աւտրն)\.")
# A running head or a picture's caption read into the heading: it opens with a month.
_MONTHS = tuple(fold(m) for m in v.MONTHS)
# A position label: an Armenian numeral, then «օր» (day) or «կիր.»/«կիւրակէ» (Sunday).
_POSITION = re.compile(r"^[ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌՍՎՏՐՑՒՓՔ]{1,3}\.?(?:օր|[Կկ]իր|[Կկ]իւրակէ)")
_FASTS = ("պահք", "սկիզբնպահոց")


def _opens_rubric(s: str) -> bool:
    f = fold(s)
    return bool(_RUBRIC_ABBR.match(s)) or f.startswith(_RUBRIC_WORDS)


def heading(text: str) -> list[str]:
    """The components of a day's heading, in order: its text up to the first rubric, split
    on the colons, whitespace collapsed, and a part with no letter left out. Etchmiadzin
    2013's text gives «եւ» (ArmSCII-8's ligature) as « — », which no other edition prints
    in a heading: it is read as «եւ»."""
    out = []
    for part in re.split(r"[:։]", text.replace(" — ", " եւ ")):
        s = _collapse(part).strip(" ,.")
        if not s or fold(s).startswith(_MONTHS):
            continue
        if _opens_rubric(s):
            break
        m = _RUBRIC_INSIDE.search(" " + s)
        if m:
            s = s[:max(m.start() - 1, 0)].strip(" ,.")
        # A position label that runs on into a feast («Ե կիր. Տօն Երեւման Ս. Խաչի»).
        label = _POSITION.match("".join(s.split())) and re.search(r"\sՏօն\s", s)
        if label:
            out += [s[:label.start()].strip(" ,."), s[label.start():].strip()]
        elif any(ch.isalpha() for ch in s):
            out.append(s)
        if m:
            break
    return out


# Two observances Etchmiadzin names after the day's rubrics, not in its heading: the
# Remembrance of the Dead, in capitals after the Liturgy's («ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ»), and a
# Barekendan, last in the day («Բարեկենդան Յիսնակաց պահոց»), whose rubric after a comma
# («…, բայց տօնք լինին») is not kept.
_DEAD = re.compile(r"Յ\s?Ի\s?Շ\s?Ա\s?Տ\s?Ա\s?Կ\s+Մ\s?Ե\s?Ռ\s?Ե\s?Լ\s?Ո\s?Ց")


def notes(text: str) -> list[str]:
    """The observances a day's text names after its rubrics (``_DEAD``, a Barekendan)."""
    out = ["ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ"] if _DEAD.search(text) else []
    for part in re.split(r"[:։]", text.replace(" — ", " եւ ")):
        s = _collapse(part).strip(" ,.")
        if fold(s).startswith("բարեկենդան"):
            out.append(s.split(",")[0].strip())
    return out


def day_components(text: str) -> list[str]:
    """The heading's components, then the ``notes`` it does not already hold."""
    head = heading(text)
    seen = {fold(c) for c in head}
    return head + [c for c in notes(text) if fold(c) not in seen]


def kind_of(component: str) -> str | None:
    """``position`` or ``fast`` for a component that is not compared, else ``None``."""
    if fold(component) in _FASTS:
        return "fast"
    if _POSITION.match("".join(component.split())):
        return "position"
    return None


# ------------------------------------------------------------------ the catalog's forms

class Forms:
    """Every Armenian form the catalog knows, by fold: ``index`` maps a fold to the id
    tuples it names, with the forms as printed in ``exact``; ``idless`` maps the fold of an
    id-less review row's form to its ``source_en``; ``is_comm`` is the commemorated ids."""

    def __init__(self, rows: list[dict]):
        self.index: dict[str, set] = collections.defaultdict(set)
        self.exact: dict[str, set] = collections.defaultdict(set)
        self.idless: dict[str, str] = {}
        self.is_comm = {r["id"] for r in rows if r["id"] and r.get("is_comm") == "x"}
        for r in rows:
            if r["id"]:
                for form in (r["approved_hy"], r["source_hy"]):
                    self._add(form, (r["id"],))
            elif r.get("component_ids"):
                ids = tuple(r["component_ids"].split(SEP))
                parts = r["approved_hy"].split(SEP)
                if len(parts) == len(ids):
                    for form, i in zip(parts, ids):
                        self._add(form, (i,))
                self._add(r["source_hy"], ids)
                self._add(r["approved_hy"].replace(SEP, " "), ids)
        for r in rows:
            if not r["id"] and not r.get("component_ids"):
                for form in (r["approved_hy"], r["source_hy"]):
                    if fold(form) and fold(form) not in self.index:
                        self.idless[fold(form)] = r["source_en"]
        self.words: dict[tuple, set] = collections.defaultdict(set)
        for form_text, tuples in self.exact.items():
            words = tuple(fold(w) for w in form_text.split() if fold(w))
            self.words[words] |= tuples
        self._by_length = sorted(self.index, key=len)
        self._lengths = [len(f) for f in self._by_length]

    def _add(self, form: str, ids: tuple) -> None:
        if fold(form):
            self.index[fold(form)].add(ids)
            self.exact[_collapse(form)].add(ids)

    @classmethod
    def load(cls, path: Path = REVIEW_TSV) -> "Forms":
        with open(path, encoding="utf-8", newline="") as f:
            return cls(list(csv.DictReader(f, delimiter="\t")))

    def near(self, folded: str, threshold: float) -> list[tuple[float, str]]:
        """The folds within ``threshold`` of ``folded`` (``difflib`` ratio), best first."""
        n = len(folded)
        lo, hi = n * threshold / (2 - threshold), n * (2 - threshold) / threshold
        a, b = bisect.bisect_left(self._lengths, lo), bisect.bisect_right(self._lengths, hi)
        sm = difflib.SequenceMatcher(autojunk=False)
        sm.set_seq2(folded)
        out = []
        for form in self._by_length[a:b]:
            sm.set_seq1(form)
            if sm.real_quick_ratio() >= threshold and sm.quick_ratio() >= threshold:
                r = sm.ratio()
                if r >= threshold:
                    out.append((round(r, 2), form))
        return sorted(out, key=lambda x: (-x[0], x[1]))


def _ids(tuples: set) -> str:
    return " | ".join(sorted(SEP.join(t) for t in tuples))


# A component is split, for a proposal, at its commas and at «եւ» between words.
_SPLIT = re.compile(r",\s*|\s+եւ\s+|\s+ԵՒ\s+")


def resolve(text: str, variants, forms: Forms) -> tuple[str, str, str]:
    """``(id, match, note)`` for one component: ``text`` as the register shows it, and
    every variant it is printed in (``exact`` if any of them is a catalog form as it
    stands)."""
    folded = fold(text)
    kind = kind_of(text)
    hit = forms.index.get(folded)
    if kind:
        if hit and len(hit) == 1:
            how = "exact" if any(v in forms.exact for v in variants) else "fold"
            return _ids(hit), kind, f"resolves ({how})"
        return "", kind, ""
    if hit:
        how = "exact" if any(v in forms.exact for v in variants) else "fold"
        if len(hit) == 1:
            return _ids(hit), how, ""
        return "", "proposed", f"{how}, ambiguous: {_ids(hit)}"
    if folded in forms.idless:
        return "", "none", f"the id-less review row «{forms.idless[folded]}»"
    begun = {t for f, ts in forms.index.items() if len(folded) >= 10
             and f.startswith(folded) for t in ts}
    if len(begun) == 1:
        return SEP.join(begun.pop()), "proposed", "a catalog form begins with it"
    # Two independent proposals: the folded strings' similarity, and the catalog form whose
    # words the component holds. They name the same id, or the row says both.
    near, words = forms.near(folded, NEAR), _reordered(folded, forms)
    by_near, note = None, ""
    if near:
        best = near[0][0]
        cands = {SEP.join(t) for r, f in near if r == best for t in forms.index[f]}
        others = sorted({SEP.join(t) for r, f in near[1:] if r < best
                         for t in forms.index[f]} - cands)[:2]
        note = f"near {best:.2f}" + (f"; also {', '.join(others)}" if others else "")
        if len(cands) != 1:
            return "", "proposed", note + f"; ambiguous: {' | '.join(sorted(cands))}"
        by_near = cands.pop()
    if words and words[0] != by_near:
        w = f"its words {words[1]:.2f}"
        if by_near:
            return "", "proposed", f"{note}; {w}; ambiguous: {by_near} | {words[0]}"
        return words[0], "proposed", w
    if by_near:
        return by_near, "proposed", note + (f"; its words {words[1]:.2f}" if words else "")
    split = _split(text, forms)
    if split:
        ids, worst = split
        return ids, "proposed", f"split into {ids.count(SEP) + 1} names, worst part {worst:.2f}"
    return "", "none", ""


def _near_in(token: str, folded: str) -> bool:
    """Whether ``token`` occurs in ``folded``, or with one letter changed."""
    if token in folded:
        return True
    n = len(token)
    return any(sum(a != b for a, b in zip(token, folded[i:i + n])) <= 1
               for i in range(len(folded) - n + 1))


def _reordered(folded: str, forms: Forms, threshold: float = WORDS) -> tuple[str, float] | None:
    """The one catalog form whose words all occur in ``folded`` (each word as it stands
    or with one letter changed, in any order), covering ``threshold`` of its letters and
    of the component's: ``(ids, coverage)``, or ``None``. The extracted text's line breaks
    split words, so the component is searched as its fold, not word by word."""
    found = {}
    for form, tuples in forms.words.items():
        letters = sum(len(w) for w in form)
        if len(tuples) != 1 or letters < 8 or not (
                LENGTH <= letters / len(folded) <= 1 / LENGTH):
            continue
        covered = sum(len(w) for w in form if len(w) < 3 or _near_in(w, folded))
        score = covered / letters
        if score >= threshold:
            found[next(iter(tuples))] = max(found.get(next(iter(tuples)), 0), score)
    if len(found) != 1:
        return None
    (ids, score), = found.items()
    return SEP.join(ids), score


def _split(text: str, forms: Forms) -> tuple[str, float] | None:
    """The best reading of ``text`` as two to four consecutive catalog names, cut at its
    commas and «եւ»: ``(ids, the worst part's ratio)``, or ``None``."""
    pieces = [p for p in _SPLIT.split(text) if fold(p)]
    if len(pieces) < 2 or len(pieces) > 12:
        return None
    cache: dict[str, tuple[float, str] | None] = {}

    def part(i: int, j: int):
        key = " ".join(pieces[i:j])
        if key not in cache:
            f = fold(key)
            hit = forms.index.get(f)
            if hit and len(hit) == 1:
                cache[key] = (1.0, next(iter(hit)))
            else:
                near = forms.near(f, NEAR_PART) if len(f) >= 8 else []
                best = [x for x in near if x[0] == near[0][0]] if near else []
                tuples = {t for _, fm in best for t in forms.index[fm]}
                cache[key] = (best[0][0], next(iter(tuples))) if len(tuples) == 1 else None
        return cache[key]

    best = None
    n = len(pieces)
    for k in range(2, min(4, n) + 1):
        for cuts in itertools.combinations(range(1, n), k - 1):
            bounds = (0,) + cuts + (n,)
            parts = [part(a, b) for a, b in zip(bounds, bounds[1:])]
            if all(parts):
                ids = tuple(i for _, t in parts for i in t)
                if len(set(ids)) != len(ids):
                    continue
                worst = min(r for r, _ in parts)
                if best is None or worst > best[1] or (worst == best[1] and k < best[2]):
                    best = (SEP.join(ids), worst, k)
    return (best[0], best[1]) if best else None


# ------------------------------------------------------------------ the editions

def editions(path_dir: Path) -> dict[int, list[dict]]:
    """``{year: days}`` for each edition in ``path_dir`` (``<year>.txt``, else ``.pdf``)."""
    years = sorted({int(p.stem) for p in path_dir.iterdir()
                    if p.stem.isdigit() and p.suffix.lower() in (".txt", ".pdf")})
    out = {}
    for y in years:
        p = path_dir / f"{y}.txt"
        if not p.exists():
            p = path_dir / f"{y}.pdf"
        out[y] = v.parse(v.read_edition(p), y)
    return out


def components(eds: dict[int, list[dict]]) -> dict[str, dict]:
    """``{fold: {variants, editions, days, first}}`` over every heading component."""
    seen: dict[str, dict] = {}
    for y, days in eds.items():
        for d in days:
            for c in day_components(d["text"]):
                e = seen.setdefault(fold(c), {"variants": collections.Counter(),
                                              "editions": set(), "days": 0, "first": d["date"]})
                e["variants"][c] += 1
                e["editions"].add(y)
                e["days"] += 1
                e["first"] = min(e["first"], d["date"])
    return seen


# ------------------------------------------------------------------ the register

def read(path: Path = REGISTER) -> list[dict]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def _most_common(variants: collections.Counter) -> str:
    """The variant printed most often, ties to the one with the fewest spaces, then by
    text, so a redraft is stable."""
    return min(variants, key=lambda t: (-variants[t], t.count(" "), t))


def draft_rows(seen: dict[str, dict], forms: Forms, previous: list[dict]) -> list[dict]:
    decided = {fold(r["text"]): r for r in previous if r["check"] == "decided"}
    rows = []
    for key, e in seen.items():
        text = _most_common(e["variants"])
        if key in decided:
            d = decided.pop(key)
            ident, match, check, note = d["id"], d["match"], "decided", d["note"]
        else:
            ident, match, note = resolve(text, e["variants"], forms)
            check = "review" if match in ("proposed", "none") else "auto"
        rows.append({"text": text, "editions": str(len(e["editions"])), "days": str(e["days"]),
                     "first": e["first"].isoformat(), "id": ident, "match": match,
                     "check": check, "note": note})
    for d in decided.values():              # a decision is kept though no edition prints it
        rows.append({**d, "editions": "0", "days": "0"})
    rows.sort(key=lambda r: (r["first"][5:], r["first"], fold(r["text"])))
    return rows


def render(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def draft(path_dir: Path, forms: Forms | None = None,
          previous: list[dict] | None = None) -> str:
    forms = forms or Forms.load()
    previous = read() if previous is None else previous
    return render(draft_rows(components(editions(path_dir)), forms, previous))


# ------------------------------------------------------------------ the measurement

def see_ids(heads: list[str], register: dict[str, dict], forms: Forms,
            accept_proposed: bool = False) -> tuple[list[str], list[str]]:
    """The commemorated ids a day's heading resolves to through the register, and its
    unresolved components. With ``accept_proposed``, a proposal with an id counts as
    resolved (the register as drafted, before review)."""
    ids, unresolved = [], []
    for c in heads:
        r = register.get(fold(c))
        if r is None:
            unresolved.append(c)
            continue
        if r["match"] in EXCLUDED:
            continue
        ok = r["check"] == "decided" or r["match"] in SERVED or (
            accept_proposed and r["match"] == "proposed" and r["id"] and "|" not in r["id"])
        if not ok:
            unresolved.append(c)
            continue
        ids += [i for i in r["id"].split(SEP) if i and i in forms.is_comm]
    return ids, unresolved


def position_ids() -> frozenset:
    """The ids of the engine's position families (``engine._POSITION_IDS``): they follow the
    readings and are not compared (design section 3, step 2), the nine of them marked
    ``is_comm`` (the named Lenten Sundays, Mijink, Green, Red and Second Palm Sunday)
    included."""
    from armenian_lectionary import engine
    return frozenset(i for d in engine._POSITION_IDS.values() for i in d.values())


def dated_ids() -> frozenset:
    """The observances the engine dates by the year they were instituted (the Pomegranates,
    the Genocide martyrs): the engine's first-year rule governs them, not the calendar
    (design section 7, "Projection by year type")."""
    from armenian_lectionary import engine
    return frozenset([sid for sid, _, _ in engine._FIXED_DATE_OBSERVANCES.values()]
                     + [engine._GENOCIDE_REMEMBRANCE_ID])


def measure(eds: dict[int, list[dict]], rows: list[dict], forms: Forms,
            accept_proposed: bool = False, examples: int = 6) -> dict:
    from armenian_lectionary import engine
    register = {fold(r["text"]): r for r in rows}
    positions, dated = position_ids(), dated_ids()
    out = {"days": 0, "same": 0, "differ": 0, "added": 0, "dropped": 0, "unresolved": 0,
           "dropped_heading_names_none": 0, "dated": 0, "by_edition": {}, "examples": {}}
    ex = collections.defaultdict(list)
    for y, days in eds.items():
        per = collections.Counter()
        for d in days:
            out["days"] += 1
            heads = day_components(d["text"])
            names = [c for c in heads if kind_of(c) is None
                     and register.get(fold(c), {}).get("match") not in EXCLUDED]
            e = engine.compute_armenian_lectionary(d["date"])
            default = [o["id"] for o in e["Observances"]
                       if o["is_comm"] and o["id"] not in positions]
            see, unresolved = see_ids(heads, register, forms, accept_proposed)
            see = list(dict.fromkeys(i for i in see if i not in positions))
            added = [i for i in see if i not in default]
            dropped = [i for i in default if i not in see] if not unresolved else []
            if any(i in dated for i in added + dropped):
                out["dated"] += 1
                ex["dated"].append({"date": d["date"].isoformat(), "default": default,
                                    "see": see})
                added = [i for i in added if i not in dated]
                dropped = [i for i in dropped if i not in dated]
            if not (added or dropped or unresolved):
                out["same"] += 1
                continue
            out["differ"] += 1
            per["differ"] += 1
            case = {"date": d["date"].isoformat(), "default": default, "see": see}
            if unresolved:
                out["unresolved"] += 1
                per["unresolved"] += 1
                ex["unresolved"].append({**case, "unresolved": unresolved})
            if added:
                out["added"] += 1
                per["added"] += 1
                ex["added"].append({**case, "added": added})
            if dropped:
                out["dropped"] += 1
                per["dropped"] += 1
                if not names:
                    out["dropped_heading_names_none"] += 1
                ex["dropped" if names else "dropped_heading_names_none"].append(
                    {**case, "dropped": dropped})
        out["by_edition"][str(y)] = dict(per)
    out["examples"] = {k: xs[:examples] for k, xs in ex.items()}
    return out


# ------------------------------------------------------------------ the CLI

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--draft", type=Path, metavar="DIR", help="redraft the register from DIR")
    ap.add_argument("--check-draft", type=Path, metavar="DIR",
                    help="exit 1 if a redraft from DIR differs from the register")
    ap.add_argument("--counts", type=Path, metavar="DIR",
                    help="compare the days' is_comm ids with the default's (JSON)")
    ap.add_argument("--accept-proposed", action="store_true",
                    help="with --counts: count a proposal with one id as resolved")
    args = ap.parse_args(argv)
    if args.draft or args.check_draft:
        text = draft(args.draft or args.check_draft)
        if args.check_draft:
            same = REGISTER.exists() and REGISTER.read_text(encoding="utf-8") == text
            print("see-observance-names.tsv is current" if same else
                  f"{REGISTER} differs from a redraft: run --draft and review the diff")
            return 0 if same else 1
        REGISTER.write_text(text, encoding="utf-8")
        print(f"wrote {REGISTER.relative_to(ROOT)}")
        return 0
    if args.counts:
        print(json.dumps(measure(editions(args.counts), read(), Forms.load(),
                                 args.accept_proposed), ensure_ascii=False, indent=1))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
