"""DEV-ONLY: classify every difference between the served Armenian feast name and
sacredtradition.am's own Armenian.

The Armenian counterpart of ``dev/observance_discrepancy_report.py``, and it exists for the
same reason: so the accuracy test and the human-readable numbers can never drift apart.
It was written after a refactor regressed ``language="hy"`` on ~118 days with nothing to
catch it -- English had a 9,496-day contract and Armenian had none.

Four normalizations are applied to the SOURCE before comparing, each matching a
deliberate, already-registered decision rather than papering over a defect:

  * ``dev/fetch_translations.to_mashtots_names`` -- the source types a handful of proper
    nouns in reformed ("Soviet") orthography inside otherwise-traditional text
    (``Դանիել`` for ``Դանիէլ``). v1.2.3 reversed those in the shipped maps on purpose, so
    comparing against the raw scrape would re-report a fix as a defect.
  * ``source_corrections.ground_truth_hy_fixes`` -- the reviewed Armenian corrections, the
    counterpart of what ``canonical_commem`` does for English. Without it a correction a
    human signed and a regression nobody noticed are the same finding. A row folds its
    ``source_hy``'s case- and spacing-only variants too, and a ``source_hy`` that spans
    components (a name with a glued «— Նաւակատիք») folds as one run.
  * ``source_corrections.normalize_position_label_hy`` -- the Armenian half of the
    named-fast repair, and the only one of the four that is DATE-scoped. The Fast of
    St. James the bishop of Nisibis reads a bare ``Պահք`` on all five of its days, so one
    source string resolves to five different components and no text->text map can express
    it. Same shape as ``normalize_position_label`` on the English side.
  * component splitting on ``_OBSERVANCE_SEP``, so a day is compared as a set of observances
    rather than one string -- the same projection the English test uses.

Findings are classified, strongest first:

  * ``CONTRADICTION`` -- the engine emits an Armenian component the source does not have.
  * ``OMISSION`` -- the source states a component the engine drops.
  * ``DECLINED`` -- the source states a component the engine deliberately does not serve
    (``observance_ids._DECLINED_SOURCE_HY`` and the other declared sets). Not a defect and
    not an oversight: the civil New Year, which sacredtradition.am prints on Jan 1 and the
    1915 Tonatsoyts does not carry at all, and, date-scoped
    (``observance_ids.is_declined_on``), the Genocide martyrs on an April 24 before their
    canonization in 2015.
  * ``EXPANSION`` -- the source named one canon of a packed pool and the engine serves
    others from the same pool. Not a defect: the Second Volume prints only the first saints
    "for the sake of brevity" and its preface (Sixth) says to celebrate the companions the
    First Volume sets down. Enumerated rather than inferred -- only ids a reviewer placed in
    ``engine._PACKED_POOLS`` can match this way.
  * ``ORDER`` -- the same components in a different order.
  * ``DOMINANT_FORM`` -- the source spells one name several ways and the engine serves the
    one it uses most often. Not a defect: it is the same policy the English side applies to
    ``Phillip``/``Philip`` (docs/observance-name-corrections.md section 4), and the day the cache
    happens to sample decides nothing. Separated out so the counts above mean
    "unexplained", not "everything that differs".
  * ``INTERNAL_DELIMITER`` -- identical to the source once the catalog's internal delimiter
    is read back as the component separator. Also not a defect, and a deliberate trade: the
    source's Armenian cuts a name in two where its English has one piece (today only the
    Octave of Easter, «Ը օր Զատկի; Կրկնազատիկ (Նոր կիւրակէ)»; the trailing «— Նաւակատիք»
    notes it once glued on are no longer served, docs section 11a), so reproducing its
    punctuation exactly cost ``hy`` an extra component that ``en`` did not have. The text
    is identical; only the delimiter differs. See
    ``dev/build_observance_catalog._INTERNAL_SEP``.

Unlike the English side, none of these is zero yet, and the residue is not all engine
defect. Of the 5 contradictions at the time of writing: 2 are days where the source glues
a second commemoration onto the first in one run and the shipped table serves only the
first (Sargis + Atom, Eugenius + Andrew) -- a real content difference, and the only
genuine defects in the set; 2 are word-form variants (``Առաջաւորի``/``Առաջաւորաց``,
``Ծննդեան``/``Ս. Ծննդեան``) where the engine serves the source's dominant form, but which
``normalized`` is too crude to group -- it compares spacing and case, not morphology, on
purpose; and 1 is a segmentation difference, where the source's Armenian cuts the day into
components at a different place than its English does. Callers should treat the counts as
ratchets, not as a defect list: what matters is that no NEW divergence appears.

Coverage caveat: ``dev/reference_data_hy/`` holds 433 days, one representative date per
distinct English feast string (``dev/fetch_translations.py`` builds it that way), not the
full 9,861-day range. So this covers the distinct NAMES well and per-year calendar
behaviour thinly -- a wrong ordinal in a year the cache does not sample is invisible here.
A regression detector, not a completeness proof.

Usage:
    python dev/hy_discrepancy.py            # summary
    python dev/hy_discrepancy.py --list     # every finding, with both strings
"""

import collections
import datetime
import functools
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary.engine import (                                # noqa: E402
    _OBSERVANCE_SEP, compute_armenian_lectionary, packed_pool,
)
from dev.build_observance_catalog import CATALOG_PATH, _INTERNAL_SEP   # noqa: E402
from dev.observance_ids import is_declined_hy, is_declined_on          # noqa: E402
from dev.fetch_translations import to_mashtots_names                    # noqa: E402
from dev.source_corrections import (                                    # noqa: E402
    ground_truth_hy_fixes, normalize_position_label_hy,
)

REF_DIR_HY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference_data_hy")


def components(feast_str):
    """The feast string's ``_OBSERVANCE_SEP``-joined components, stripped and de-blanked."""
    return [c.strip() for c in (feast_str or "").split(_OBSERVANCE_SEP) if c.strip()]


def source_days():
    """``{iso: armenian feast string}`` for every cached day that carries one."""
    days = {}
    for path in sorted(glob.glob(os.path.join(REF_DIR_HY, "*.json"))):
        with open(path, encoding="utf-8") as fh:
            day = json.load(fh)
        feast = (day.get("feast") or "").strip()
        if feast:
            days[day["date"]] = feast
    return days


def source_feast(raw, date_iso=""):
    """The source's Armenian for a day, as we have decided to read it.

    All three normalizations are registered decisions, not fuzz: the orthography reversal
    v1.2.3 applied to the shipped maps, the reviewed Armenian corrections from
    ``approved_hy``, and the date-scoped named-fast fold. Comparing against the unfolded
    scrape re-reports each of those as a defect -- which is precisely what it did before
    this existed, since a deliberate Armenian correction and a regression both read as
    "the engine emits a component the source does not have".

    The date-scoped fold needs ``date_iso``; without it the Nisibis fast's bare ``Պահք``
    reads as five contradictions a year rather than as the repair it is registered as.
    """
    fixes = ground_truth_hy_fixes()
    by_shape = {normalized(k): v for k, v in fixes.items() if _OBSERVANCE_SEP not in k}
    # A row holds one source_hy, sampled from one day; a case- or spacing-only variant the
    # source prints on another day is the same name (as DOMINANT_FORM reads it), so the
    # row's decision folds it too.
    comps = [fixes.get(c) or by_shape.get(normalized(c), c)
             for c in to_mashtots_names(raw).split(_OBSERVANCE_SEP)]
    # Then a reviewed row whose source_hy spans components (a name with the trailing note
    # the source glues on, «… — Նաւակատիք») folds the run, whole. After the per-component
    # pass, so a component's own decision is not overridden by a row that merely contains it
    # (Jan 1's «Կաղանդ. տարեմուտ» keeps its own fold and stays DECLINED).
    for source_hy, approved_hy in fixes.items():
        if _OBSERVANCE_SEP in source_hy:
            comps = _replace_run(comps, source_hy.split(_OBSERVANCE_SEP), approved_hy)
    return normalize_position_label_hy(_OBSERVANCE_SEP.join(comps), date_iso)


def _replace_run(comps, run, replacement):
    """``comps`` with every occurrence of the consecutive components ``run`` replaced."""
    out, i = [], 0
    while i < len(comps):
        if comps[i:i + len(run)] == run:
            out.append(replacement)
            i += len(run)
        else:
            out.append(comps[i])
            i += 1
    return out


def normalized(text):
    """Collapse whitespace and case, so spellings of one name group together.

    Deliberately crude: it must group ``Ս. Աստուածածնի`` with ``ս.Աստուածածնի`` (a case
    change AND a lost space) without merging two genuinely different names. Armenian names
    differing only in spacing and case are the same name.
    """
    return "".join(text.split()).casefold()


def component_witnesses():
    """``{armenian component: times the source publishes it}`` over the whole cache."""
    seen = collections.Counter()
    for iso, raw in source_days().items():
        for component in components(source_feast(raw, iso)):
            seen[component] += 1
    return seen


def _dominant_forms(witnesses):
    """``{normalized name: the spelling the source uses most often}``."""
    by_shape = collections.defaultdict(collections.Counter)
    for component, count in witnesses.items():
        by_shape[normalized(component)][component] += count
    return {shape: variants.most_common(1)[0][0] for shape, variants in by_shape.items()}


@functools.lru_cache(maxsize=1)
def _hy_pool():
    """``{Armenian spelling -> the packed pool its observance belongs to}``.

    The Armenian side of ``engine._PACKED_POOLS``: the First Volume canons the
    Second Volume packs onto one day, naming only the first for brevity. Only spellings the
    catalog declares, which is what keeps this from being the fuzzy match the module
    otherwise refuses.
    """
    with open(CATALOG_PATH, encoding="utf-8") as fh:
        catalog = json.load(fh)
    pools = {}
    for sid, entry in catalog.items():
        pool = packed_pool(sid)
        if pool is not None:
            pools[entry["hy"]] = pool
    return pools


def diff_components(src_comps, eng_comps):
    """``(contradictions, omissions, expansions)``: what the engine asserts that the source
    lacks, what the source states that the engine drops, and the components the engine adds
    by expanding the Second Volume's brevity into the First Volume's canons.

    Matching is exact and greedy in component order, so a component is never counted twice.
    Exact text first; then, for what is left, the declared packed pool -- if the source
    named one canon of a pool and the engine serves others from the same pool, that is the
    Tonats'oyts' own instruction (preface, Sixth), not an invention. Enumerated, never
    inferred: only ids a reviewer put in a pool can match this way.
    """
    unmatched_src = list(src_comps)
    contradictions, matched = [], []
    for eng in eng_comps:
        if eng in unmatched_src:
            unmatched_src.remove(eng)
            matched.append(eng)
        else:
            contradictions.append(eng)

    by_hy = _hy_pool()
    pools = [p for p in (by_hy.get(m) for m in matched) if p]
    still_wrong, expansions = [], []
    for eng in contradictions:
        pool = by_hy.get(eng)
        (expansions if pool is not None and pool in pools else still_wrong).append(eng)
    return still_wrong, unmatched_src, expansions


def _is_dominant_form(contradictions, omissions, dominant):
    """True when the day's whole difference is spelling, and we serve the source's own
    most-frequent spelling of each name."""
    if not contradictions or len(contradictions) != len(omissions):
        return False
    dropped = {normalized(o): o for o in omissions}
    for served in contradictions:
        shape = normalized(served)
        if shape not in dropped or dominant.get(shape) != served:
            return False
    return True


def collect():
    """Walk the Armenian cache once; return per-day findings and the totals."""
    findings = []
    compared = exact = 0
    dominant = _dominant_forms(component_witnesses())

    for iso, raw in sorted(source_days().items()):
        src = source_feast(raw, iso)
        date = datetime.date.fromisoformat(iso)
        eng = compute_armenian_lectionary(date, language="hy")["Liturgical Day"]
        compared += 1
        if eng == src:
            exact += 1
            continue

        src_comps, eng_comps = components(src), components(eng)
        contradictions, omissions, expansions = diff_components(src_comps, eng_comps)
        if eng.replace(_INTERNAL_SEP, _OBSERVANCE_SEP) == src:
            kind = "INTERNAL_DELIMITER"
        elif _is_dominant_form(contradictions, omissions, dominant):
            kind = "DOMINANT_FORM"
        elif contradictions:
            kind = "CONTRADICTION"
        elif omissions and all(is_declined_hy(o) or is_declined_on(o, date, "hy")
                               for o in omissions):
            kind = "DECLINED"
        elif omissions:
            kind = "OMISSION"
        elif expansions:
            kind = "EXPANSION"
        else:
            kind = "ORDER"
        findings.append({
            "iso": iso, "kind": kind, "src": src, "eng": eng,
            "contradictions": contradictions, "omissions": omissions,
            "expansions": expansions,
        })

    return {"compared": compared, "exact": exact, "findings": findings}


KINDS = ("CONTRADICTION", "OMISSION", "ORDER", "EXPANSION", "DECLINED", "DOMINANT_FORM",
         "INTERNAL_DELIMITER")


def counts(data):
    """``{kind: n}`` over the findings, for the ratchets."""
    tally = {kind: 0 for kind in KINDS}
    for finding in data["findings"]:
        tally[finding["kind"]] += 1
    return tally


def main():
    data = collect()
    tally = counts(data)
    print(f"compared {data['compared']}   exact {data['exact']}")
    for kind in KINDS:
        print(f"  {kind:<14} {tally[kind]}")

    if "--list" in sys.argv:
        for finding in data["findings"]:
            print(f"\n--- {finding['iso']}  {finding['kind']}")
            print(f"  src: {finding['src']}")
            print(f"  eng: {finding['eng']}")
            for component in finding["contradictions"]:
                print(f"    + {component}")
            for component in finding["omissions"]:
                print(f"    - {component}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
