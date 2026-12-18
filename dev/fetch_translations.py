"""DEV-ONLY: build the two translation tables -- the Armenian (``hy``) names of every
feast and Bible book the engine can emit -- from the cached sacredtradition.am pages.

NOT imported by the app at runtime. The runtime stays offline. Of the two maps this
writes, only ``book_names_hy.json`` is loaded by the engine at import, to answer
``language="hy"`` requests; ``observance_names_hy.json`` is dev-tooling input only (see
its own PATH comment below) and lives under ``dev/``, not in the shipped package.

How it works
------------
The English ground truth already lives in ``dev/reference_data/`` (one JSON per day,
2001-2027, scraped at ``iL=2``). The same source pages render in Classical Armenian at
``iL=0`` with the readings in the *same order*, so for a given day English reading *i*
and Armenian reading *i* are the same citation with only the book name translated
(the ``chapter.verse`` tail is identical across languages). We exploit that to:

  1. pick one representative date per distinct English feast string, and per book head;
  2. read each representative date's ``iL=0`` page from ``dev/reference_data_hy/``;
  3. pair English<->Armenian by matching the numeric tail, voting the book-head and
     feast-name translations; and
  4. write ``dev/observance_names_hy.json`` and ``armenian_lectionary/data/book_names_hy.json``.

Offline: this script makes no network request. If a representative date's page is
missing from ``dev/reference_data_hy/``, it lists the missing pages (with the source URL
they came from) and stops before writing anything; obtain those pages another way.

A day that a registered rewrite (``source_corrections.DAY_REWRITES``) changed is not paired
with the source's page where the rewrite changed it: that page still carries what was
replaced. So a day is never the representative of a name its rewrite changed, nor of a
book head in readings its rewrite changed: a later day that states the same thing
unrewritten is picked instead. A day with both rewritten is never picked, so its page is
not required. A name or head that only rewritten days state gets no vote. Each is printed.
Nothing is invented for a skipped name: the engine serves that day's Armenian from
``dev/observance_name_review.tsv``'s ``approved_hy`` for each of its observances.

Usage:
    python dev/fetch_translations.py            # build both maps from the hy cache
"""

import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# The engine serves some validated-composite feasts under a canonicalized English name
# (e.g. the source's "Fiest of ..." typo repaired to "Feast of ..."); apply the same
# reconciliation to the map keys so those labels resolve. Optional: degrade to identity
# if the dev module is unavailable.
try:
    from dev.source_corrections import canonical_commem, apply_source_corrections
except Exception:  # pragma: no cover - dev-only convenience
    def canonical_commem(c):
        return c

    def apply_source_corrections(day, rewrites=None):
        return day

HERE = os.path.dirname(__file__)
REF_DIR = os.path.join(HERE, "reference_data")
HY_CACHE_DIR = os.path.join(HERE, "reference_data_hy")
DATA_DIR = os.path.join(os.path.dirname(HERE), "armenian_lectionary", "data")
# dev-tooling input only (never read at runtime -- see engine.py's OBSERVANCE_CATALOG_PATH
# comment), so it lives under dev/ and is not bundled into the shipped wheel, unlike
# BOOK_MAP_PATH below.
OBSERVANCE_MAP_PATH = os.path.join(HERE, "observance_names_hy.json")
BOOK_MAP_PATH = os.path.join(DATA_DIR, "book_names_hy.json")

# Where each cached hy page came from. Never requested here: printed only, to name a page
# the cache lacks. iL=0 -> Classical Armenian (iL=2 is English, iL=1 Russian). Everything
# else in the query string mirrors dev/fetch_reference.py (the identical calendar page).
URL = ("https://www.sacredtradition.am/Calendar/nter.php"
       "?NM=0&iM=1103&iA=0&iL=0&ymd={ymd}")

# Must match the engine's join convention (armenian_lectionary.engine._OBSERVANCE_SEP) and
# dev/fetch_reference.py so feast components split/rejoin identically across languages.
OBSERVANCE_SEP = " — "

# A citation is "<book head> <chapter.verse tail>"; the tail is language-independent.
_REF_RE = re.compile(r"^(.*?)(\d+\.\d.*)$")


def _strip(s: str) -> str:
    """Collapse the source's <br>-delimited components onto OBSERVANCE_SEP (mirrors
    dev/fetch_reference.py so the Armenian feast splits into the same components)."""
    import html as _html
    s = re.sub(r"\s*<br\s*/?>\s*", "\x00", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = _html.unescape(s)
    parts = [p.strip() for p in s.split("\x00") if p.strip()]
    return OBSERVANCE_SEP.join(parts)


# --------------------------------------------------------------------------- #
# Orthography: reformed ("Soviet"/Abeghyan) -> traditional (Mashtots)
# --------------------------------------------------------------------------- #
# sacredtradition.am enters the feast titles in traditional orthography but the
# *reading* (book) names in Modern-Eastern reformed orthography. The Armenian Church
# uses the Mashtots orthography, so we reverse the reform on the book names only,
# preserving the source's words/morphology (orthography-only, per the maintainer).

# Systematic, context-free reversals (safe as plain substring swaps on this data set).
_MASHTOTS_SYSTEMATIC = (
    ("ություն", "ութիւն"),   # the -ություն abstract suffix
    ("Ավ", "Աւ"),            # /aw/ word-initial capital (Ավետարան -> Աւետարան)
    ("ավ", "աւ"),            # the /aw/ diphthong: Թագավոր, Նավե, Նավում…
    ("և", "եւ"),             # the ligature -> classical digraph
    ("առաքյալ", "առաքեալ"),  # "apostle": յա -> եա
    ("մարգարե", "մարգարէ"),  # "prophet": final ե -> է
    ("Թվեր", "Թիւեր"),       # Numbers: reformed drops classical իւ (թիւ) -> վ
    ("օրենք", "օրէնք"),      # "law(s)": ե -> է (Deuteronomy "Երկրորդ օրենք")
)

# Specific whole-word reversals: ե->է in stressed syllables; reformed initial հ->
# classical յ- for the Greek Io-/I- names (John/Joel/Jonah); Hosea's եե->էէ; and the one
# /aw/ diphthong that must be word-scoped ("հավատ", below). Unlike _MASHTOTS_SYSTEMATIC
# these are exact words, so they are safe to apply to BOTH the book names (after the
# systematic pass, via to_mashtots) and the feast titles (on their own, via
# to_mashtots_names) — the systematic /aw/ swap can't touch feasts without corrupting the
# genuine consonant վ in "Վարդավառ"/"զօրավար"/"նախավկայ", but these specific words can.
# Each search side is written to match both the raw source and the post-systematic form.
_MASHTOTS_PROPER = (
    ("Հովհաննես", "Յովհաննէս"),   # John (Gospel genitive + the three epistles)
    ("Մատթեոս", "Մատթէոս"),       # Matthew
    ("Դանիել", "Դանիէլ"),
    ("Եզեկիել", "Եզեկիէլ"),
    ("Հովել", "Յովէլ"),           # Joel
    ("Հովնան", "Յովնան"),         # Jonah
    ("Հակոբ", "Յակոբ"),           # James
    ("Հուդ", "Յուդ"),             # Jude (Հուդա) + Judith (Հուդիթ)
    ("Հոբ", "Յոբ"),               # Job
    ("Հեսու", "Յեսու"),           # Joshua (son of Nun)
    ("Նավե", "Նաւէ"),             # Nun (post-systematic: already Նաւե -> Նաւէ)
    ("Նաւե", "Նաւէ"),
    ("Անգե", "Անգէ"),             # Haggai
    ("Օսեե", "Օսէէ"),             # Hosea
    ("Տիմոթեոս", "Տիմոթէոս"),      # Timothy
    ("հավատ", "հաւատ"),           # "believer" (Abgar feast): word-scoped /aw/ ավ -> աւ
)


def _apply(table, s: str) -> str:
    for a, b in table:
        s = s.replace(a, b)
    return s


def to_mashtots(s: str) -> str:
    """Convert a reformed-orthography *book* name to traditional (Mashtots) orthography,
    preserving the source's words. Only the reform is reversed (see the tables above)."""
    return _apply(_MASHTOTS_PROPER, _apply(_MASHTOTS_SYSTEMATIC, s))


def to_mashtots_names(s: str) -> str:
    """Reverse the reform in a *feast* title. Feast titles are entered in traditional
    orthography at the source, so only the specific-word reversals apply — the systematic
    /aw/ swap would corrupt the genuine consonant վ in "Վարդավառ"/"զօրավար"/"նախավկայ"."""
    return _apply(_MASHTOTS_PROPER, s)


def _split_ref(ref: str):
    """('St. Paul's Epistle to the Hebrews', '12.18-27') or None if not a citation."""
    m = _REF_RE.match(ref.strip())
    if not m:
        return None
    return m.group(1).strip(), m.group(2).strip()


def hy_cache_path(date: str) -> str:
    return os.path.join(HY_CACHE_DIR, date + ".json")


def parse_hy_page(date: str, raw: str) -> dict:
    """The cache record ({date, feast, readings:[refs]}) for one day's iL=0 page HTML.
    Pure: use it to turn a page obtained some other way into ``<date>.json`` in the
    cache (``json.dump(..., ensure_ascii=False, indent=2)``)."""
    dname = re.search(r"<div class=dname>(.*?)</div>", raw, re.S)
    refs = [_strip(m) for m in re.findall(r"<b>(.*?)</b>", raw, re.S)]
    refs = [r for r in refs if re.search(r"\d+\.\d", r)]
    return {
        "date": date,
        "feast": _strip(dname.group(1)) if dname else "",
        "readings": refs,
    }


def load_hy(date: str) -> dict:
    """Return the cached {date, feast, readings:[refs]} for a day at iL=0."""
    with open(hy_cache_path(date), encoding="utf-8") as f:
        return json.load(f)


def missing_hy(dates) -> list:
    """The dates whose iL=0 page is not in ``dev/reference_data_hy/``."""
    return [d for d in dates if not os.path.exists(hy_cache_path(d))]


def _representative_dates():
    """Pick the minimal date set that surfaces every distinct English feast and book
    head, never from a field a DAY_REWRITES entry changed on that day. Returns (dates,
    feast_date, en_by_date, rewritten, unpaired):
      * en_by_date[date] is the cached English record, so we can pair it with the
        Armenian page without re-reading;
      * rewritten[date] is ``{rewrite name: [fields]}`` for a picked date whose other
        field a rewrite changed (that field is not paired);
      * unpaired[(field, key)] is ``[(date, rewrite names)]`` for a feast or book head
        that only rewritten days state, so nothing can vote for it."""
    feast_date = {}       # english feast string -> earliest unrewritten date stating it
    book_date = {}        # english book head    -> earliest unrewritten date citing it
    en_by_date = {}
    rewritten = {}
    seen_rewritten = collections.defaultdict(list)   # (field, key) -> [(date, names)]
    for f in sorted(glob.glob(os.path.join(REF_DIR, "*.json"))):
        with open(f, encoding="utf-8") as fh:
            rec = json.load(fh)
        # Apply the same on-read source corrections as every other cache reader (folds the
        # Cyrillic homoglyphs in the English feast text) so the keys below are already clean.
        rewrites = {}
        apply_source_corrections(rec, rewrites)
        date = rec["date"]
        fields = _rewritten_fields(rewrites)
        names = sorted(rewrites)
        keep = False
        feast = rec.get("feast", "")
        if feast and "feast" in fields:
            seen_rewritten[("feast", feast)].append((date, names))
        elif feast and feast not in feast_date:
            feast_date[feast] = date
            keep = True
        for r in rec.get("readings", []):
            sp = _split_ref(r)
            if not sp:
                continue
            if "readings" in fields:
                seen_rewritten[("readings", sp[0])].append((date, names))
            elif sp[0] not in book_date:
                book_date[sp[0]] = date
                keep = True
        if keep:
            en_by_date[date] = rec
            if rewrites:
                rewritten[date] = rewrites
    dates = sorted(set(feast_date.values()) | set(book_date.values()))
    unpaired = {k: v for k, v in seen_rewritten.items()
                if k[1] not in (feast_date if k[0] == "feast" else book_date)}
    return dates, feast_date, en_by_date, rewritten, unpaired


def _rewritten_fields(rewrites) -> set:
    return {field for fields in rewrites.values() for field in fields}


def build():
    dates, feast_date, en_by_date, rewritten, unpaired = _representative_dates()
    print(f"{len(feast_date)} distinct feasts, "
          f"{len(dates)} representative dates to read")

    # A registered rewrite replaced part of these days; the source's page still carries
    # the replaced part, so that part is not paired (see the module docstring).
    for date in dates:
        if date in rewritten:
            print(f"  {date}: {' and '.join(sorted(_rewritten_fields(rewritten[date])))} "
                  f"not paired; rewritten by {', '.join(sorted(rewritten[date]))}")
    for (field, key), seen in sorted(unpaired.items()):
        where = "; ".join(f"{d} by {', '.join(n)}" for d, n in seen)
        print(f"  no {'name' if field == 'feast' else 'book'} vote for {key!r}: "
              f"stated only where a rewrite changed it ({where})")

    missing = missing_hy(dates)
    if missing:
        lines = [f"{len(missing)} representative date(s) have no page in {HY_CACHE_DIR}/; "
                 "nothing written. This script does not fetch. Each page needs the day's "
                 "feast title (<div class=dname>) and its reading citations (<b>...</b>); "
                 "parse_hy_page turns a page's HTML into the cache record:"]
        for date in missing:
            lines.append(f"    {date}  {URL.format(ymd=date.replace('-', ''))}")
            lines.append(f"        English: {en_by_date[date].get('feast', '')!r}")
        sys.exit("\n".join(lines))

    feast_votes = collections.defaultdict(collections.Counter)   # en feast -> hy votes
    book_votes = collections.defaultdict(collections.Counter)    # en head  -> hy votes
    misaligned = []
    for date in dates:
        hy = load_hy(date)
        en = en_by_date[date]
        fields = _rewritten_fields(rewritten.get(date, {}))

        # en records arrive already source-corrected (Cyrillic homoglyphs folded) via
        # _representative_dates, so the English keys match the engine's cleaned output.
        if en.get("feast") and hy.get("feast") and "feast" not in fields:
            feast_votes[en["feast"]][hy["feast"]] += 1
            # Also vote per component. The engine composes some labels itself
            # (Annunciation collisions, the Genocide-Remembrance note, ...) by joining
            # OBSERVANCE_SEP components, so a per-component map lets those translate even
            # when the exact composite was never scraped as one string. Only pair when
            # both sides split into the same number of components (same structure).
            en_parts = en["feast"].split(OBSERVANCE_SEP)
            hy_parts = hy["feast"].split(OBSERVANCE_SEP)
            if len(en_parts) == len(hy_parts) > 1:
                for ep, hp in zip(en_parts, hy_parts):
                    feast_votes[ep][hp] += 1

        # Pair readings by matching numeric tail (order is normally identical; the tail
        # is language-independent, so it both aligns and confirms the pairing). A few
        # citations differ by a versification convention between the source's English and
        # Armenian (e.g. 3 John "1.1-14" vs "1.1-15", Judith "15.7" vs "15.8"), so their
        # tails won't match; fall back to positional pairing when both lists have equal
        # length (a strong same-order signal). Voting absorbs any residual noise.
        if "readings" in fields:
            continue
        en_split = [(_split_ref(r), r) for r in en["readings"]]
        hy_split = [_split_ref(r) for r in hy["readings"]]
        hy_by_tail = {}
        for sp in hy_split:
            if sp:
                hy_by_tail.setdefault(sp[1], sp[0])
        equal_len = len(en_split) == len(hy_split)
        for i, (sp, raw) in enumerate(en_split):
            if not sp:
                continue
            head_en, tail = sp
            head_hy = hy_by_tail.get(tail)
            if head_hy is None and equal_len and hy_split[i]:
                head_hy = hy_split[i][0]      # positional fallback (versification skew)
            if head_hy is None:
                misaligned.append((date, raw))
                continue
            book_votes[head_en][head_hy] += 1

    feast_map = {en: to_mashtots_names(votes.most_common(1)[0][0])
                 for en, votes in feast_votes.items()}
    # Book names arrive in reformed orthography; the Church uses Mashtots. Reverse the
    # reform (orthography only). Feast titles are already traditional bar isolated proper-
    # noun slips (Դանիել, Եզեկիել, Անգե, հավատ), so they get the specific-word pass only.
    book_map = {en: to_mashtots(votes.most_common(1)[0][0])
                for en, votes in book_votes.items()}

    # Add canonicalized-name aliases (the engine emits some validated-composite feasts
    # under a repaired English label). Only add where the canonical form isn't already a
    # scraped key, so genuine scraped names always win.
    for en, hy in list(feast_map.items()):
        canon = canonical_commem(en)
        if canon != en:
            feast_map.setdefault(canon, hy)

    # Report any English key that never resolved to an Armenian name.
    missing_feasts = sorted(set(feast_date) - set(feast_map))
    if missing_feasts:
        print(f"\nWARNING: {len(missing_feasts)} feasts had no Armenian name:")
        for f in missing_feasts[:20]:
            print(f"    {f!r}")
    if misaligned:
        print(f"\nNote: {len(misaligned)} readings had no tail-matched Armenian "
              f"pair (first 10):")
        for date, r in misaligned[:10]:
            print(f"    {date}: {r}")

    # Gate: no map key or value may carry a contaminant (Cyrillic/Greek homoglyph, curly
    # quote, ...). Fold known ones in normalize_confusables; anything else fails here so
    # the maintainer decides fold-vs-allow rather than silently shipping it.
    from dev.source_corrections import unexpected_chars
    dirty = []
    for name, m in (("observance_names_hy", feast_map), ("book_names_hy", book_map)):
        for k, v in m.items():
            for label, s in (("key", k), ("value", v)):
                bad = unexpected_chars(s)
                if bad:
                    dirty.append(f"{name} {label} {s!r}: unexpected {bad}")
    if dirty:
        raise ValueError("hy map contains unexpected characters:\n  "
                         + "\n  ".join(dirty[:20]))

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(OBSERVANCE_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(feast_map, f, ensure_ascii=False, indent=2, sort_keys=True)
    with open(BOOK_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(book_map, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(f"\nWrote {len(feast_map)} feast names -> {OBSERVANCE_MAP_PATH}")
    print(f"Wrote {len(book_map)} book names  -> {BOOK_MAP_PATH}")


if __name__ == "__main__":
    build()
