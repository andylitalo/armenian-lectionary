"""DEV-ONLY: build and refresh ``dev/observance_name_review.tsv`` -- our OWN ground truth
for the English feast names.

Why a second ground truth. ``dev/reference_data/`` is sacredtradition.am's, and the engine
now reproduces it on 9496/9496 days -- which means it reproduces its typos too. That cache
answers "does the engine match the source?"; it cannot answer "is the name right?". This
file answers the second question: one row per distinct feast-name component, with the
approved English spelling a human has signed off on. ``tests/test_observance_name_review.py``
holds the engine to it.

Columns:

  status     ok        served text equals the source's, and has been read and accepted
             fixed     a registered correction changed it (see dev/source_corrections)
             review    an open question -- the ``note`` says what is uncertain
  days       how many days in 2001-2026 carry this component
  last       latest date carrying it, for looking it up on sacredtradition.am
  source_en  EXACTLY what the source publishes in English, before any correction
  is_fast    "x" if this OBSERVANCE is a fast, blank otherwise -- not a claim about the
             day, which may name a fast and a commemoration at once. A human decision,
             independent of any name correction; a row with no ``id`` names no observance,
             so a mark on one is ignored. See ``ObservanceCatalog.fast_ids``, the served
             ``FastIds`` field, and "Fasts are marked per observance id" in CLAUDE.md.
  is_comm    "x" if this OBSERVANCE commemorates a person or an event, blank if it only
             locates the day in the calendar. INDEPENDENT of ``is_fast`` in both
             directions: Great Friday is both, "Fifth day of Eastertide" is neither. See
             ``ObservanceCatalog.commemoration_ids``, the served ``CommemorationIds``
             field, and "Commemorations are marked per observance id" in CLAUDE.md.
  approved_en the English the engine must serve. THIS COLUMN IS THE GROUND TRUTH.
  source_hy  the source's own Armenian for the same component, as an independent witness
  approved_hy the Armenian the engine must serve -- the Armenian counterpart of
             ``approved_en``, and stated on every row for the same reason it is: a
             decision, not an override. It equals ``source_hy`` wherever the scrape is
             right, which is 394 rows of 397.
  note       why it was changed, or what is being asked

The two languages are deliberately symmetric: ``source_*`` is what sacredtradition.am
published and is never edited, ``approved_*`` is what we serve. Keeping ``source_hy``
separate is what lets the Armenian stay the independent witness that justifies most of the
English fixes -- an edit to ``approved_hy`` cannot quietly erase the evidence for one.

To review: open the file in a spreadsheet (tabs are the separator; GitHub also renders it
as a table), edit ``approved_en`` (or ``approved_hy``) where the text should read
differently, and say why in ``note``. Nothing else needs touching -- leave the ``source_*``
columns alone, they are the record of what was published.

A changed ``approved_en`` makes ``tests/test_observance_name_review.py`` fail with the row that
disagrees; rebuilding (see CLAUDE.md) makes it pass again. For a whole component the row
IS the registration -- ``dev/build_ground_truth.py`` freezes it and ``apply_ground_truth``
serves it, with no second entry anywhere. That failure is deliberate: it is what stops a
reviewed decision from being quietly lost the next time the artifacts are rebuilt.

A PACKED DAY gets no id. The Tonats'oyts sets each saint's feast out as its own canon
(First Volume pp.460-462, 464-465) and the Second Volume packs several onto one line when
the taregir leaves few days for them, naming only the first "for the sake of brevity"
(preface, Sixth). The approved name splits that line back into its canons on the component
separator; each canon keeps its own id and the join gets none, exactly as with the
comma-joined "Fast day, Remembrance of the Ten Virgins".

``id`` is the observance's frozen catalog id -- the key a consumer stores instead of the
display text, which moves. It is STATED here, never derived from the text, which is what
lets a name be corrected without the identity moving with it. Assign one only for a
component the engine actually serves as a single observance; leave it empty for a row that
is a whole day rather than one component, or whose text the engine never emits. Never
change an id that has shipped.

``source_hy`` is refreshed from the scrape every run. ``approved_hy`` is not: like
``approved_en`` it is carried over, and defaults to ``source_hy`` only on a row that has
never had one.

Refreshing this file NEVER discards human edits: ``id``, ``is_fast``, ``is_comm``,
``approved_en``, ``approved_hy`` and ``note`` are carried over by ``source_en`` key, and a
row whose approved text no longer matches what the engine serves is reported rather than
overwritten.

Usage:
    python dev/observance_name_review.py             # refresh (preserving edits)
    python dev/observance_name_review.py --check     # report drift, write nothing
"""

import collections
import csv
import datetime
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev.analyze import REF_DIR                                        # noqa: E402
from dev.fetch_translations import OBSERVANCE_MAP_PATH                 # noqa: E402
from dev.hy_discrepancy import REF_DIR_HY                             # noqa: E402
from dev.source_corrections import (                                   # noqa: E402
    apply_ground_truth, normalize_confusables, normalize_position_label,
)
from armenian_lectionary.engine import (                                # noqa: E402
    _OBSERVANCE_SEP, REFERENCE_MAX_YEAR as MAX_YEAR, REFERENCE_MIN_YEAR as MIN_YEAR, _eve_label, _position_label,
    fixed_date_label,
)

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEW_PATH = os.path.join(HERE, "observance_name_review.tsv")
FIELDS = ("status", "days", "last", "source_en", "id", "is_fast", "is_comm",
          "component_ids", "approved_en", "source_hy", "approved_hy", "note")

# Open questions -- keyed by the SOURCE spelling, so they survive a correction landing.
# Each is a name that reads oddly but that nothing available settles: the Armenian is
# itself a transliteration, or the awkwardness is the source's English style rather than
# an error. They are deliberately NOT corrected; this is the list to review.
OPEN_QUESTIONS = {
    "Saints Jacoc and Themistocles":
        "'Jacoc' is not an English name. hy 'Յակովկայ' is the genitive of Յակովիկ "
        "(a diminutive of Jacob/James), so this is plausibly 'Jacob' -- but 'Jacovk' or "
        "'Hakovik' would transliterate the Armenian more closely. Which?",
    "Saint Theodoron the Martyr":
        "hy 'Աստուածատրոյ' is Astvatsatur, 'God-given' -- the Armenian name usually "
        "rendered Theodore. 'Theodoron' looks like a half-declined Greek form. Should "
        "this be 'Theodore the Martyr', or is Theodoron the intended distinct form?",
    "Staint Gregory the Illuminator's coming out of Pit":
        "Missing article, and lowercase 'coming' where the companion feast reads "
        "'Commitment to the Pit'. 'Coming out of the Pit'? Left alone as the source's "
        "own wording rather than silently rewritten.",
    "The Twelve Holy Doctors of Church: Hierotheus of Athens, Dionysius the Areopagite, "
    "Sylvester of Rome, Athanasius of Alexandria, Cyril of Jerusalem, Ephraim the Syrian, "
    "Basil the Great, Gregory of Nyssa, Gregory the Theologian, Epiphanius of Cyprus, "
    "John Chrysostom, and Cyril of Alexandria":
        "'of Church' is missing an article -- 'of the Church'. Also the longest name "
        "served, at 289 characters.",
    "Saints martyrs Antoninus, Theophilus, Anicetus and Potinus":
        "Lowercase 'martyrs' where 'Saints Virgins' and 'Saints Princes' are capitalised. "
        "Capitalise for consistency, or leave as published?",
    "Saints virgins Indes and Domna, and Clericus the Priest along with the 20,000 "
    "Martyrs of Nicomedia":
        "Lowercase 'virgins' -- same question as the row above.",
    "Saint Nicolas Wonderworker the Bishop of Myra":
        "Reads 'Nicholas Wonderworker' after the spelling fold; the other two components "
        "naming him say 'the Wonderworker'. Add the article?",
    "Saints Gregory and Nicholas the Wonderworkers, and other Nicholas the Bishop and "
    "Myron the Bishop":
        "'and other Nicholas' -- hy 'միւս Նիկողայոսի' is 'the other Nicholas'. Add the "
        "article?",
    "Saints Joachim and Anna, parents of the Holy Mother of God, and of Myrophores":
        "'and of Myrophores' is hard to parse; the Myrophores are the myrrh-bearing "
        "women. 'and of the Myrophores'?",
    "Saints Vardan the General and His Companions - the 1036 Martyrs who died in the "
    "Great Battle":
        "Uses a hyphen where the source's own component separator is an em-dash. Left as "
        "published because it sits INSIDE a component, but it may be meant as a break.",
    "Commemoration of 318 Fathers of the Holy Council of Nicea (AD 325)":
        "'Nicea' -- the usual English is Nicaea (or Nicea). Accepted as a variant, not "
        "folded. Confirm the preferred form.",
    "Discovery of Relics of St. Gregoris the Catholicos of Aghvank, and the Holy Fathers "
    "Tatоul, Varus and Thomas, Anton and Cronides, and the Seven Herbivorous Hermits":
        "'Herbivorous Hermits' renders hy 'խոտաճարակացն' literally (grass-eating). The "
        "usual English is 'the Seven Grass-eating Hermits'. Preferred form?",
    "Saints Menas, Hermogenes, Eugraphus and the poor mans John and Alexis":
        "Corrected to 'the poor men'. But hy 'կամաւոր աղքատացն' is the VOLUNTARY poor -- "
        "'the voluntary poor John and Alexis' may be the intended sense. Confirm.",
    "Saints St. Aret and His Companions, the martyrs Artemius and Christopher and the "
    "Women Callinice and Aquilina":
        "The doubled title was dropped. 'Aret' renders hy 'Խարիթեանցն'; the saint is "
        "usually Arethas of Najran in English. 'Saints Arethas and His Companions'?",

    # Found during the atomic-unit / Wikipedia-verification review pass.
    "Saint Virgins Juliana and Basilla":
        "possible duplicate: the same two saints are also named 'The Holy Virgins Juliana "
        "and Basilla' elsewhere in the corpus (a different phrasing, never published "
        "alone). Same commemoration worded inconsistently across years, or two different "
        "occasions?",
    "Saints Cornelius the Centurion, Simeon the Relative of Christ, martyred in "
    "Jerusalem, Polycarp the Bishop of Smyrna, and the Martyrs that perished in the East":
        "possible duplicate: the companion row drops 'the Relative of Christ' from "
        "Simeon's name. Same group worded inconsistently across years, or intentional?",
    "Saints Cornelius the Centurion, Simeon, martyred in Jerusalem, Polycarp the Bishop "
    "of Smyrna, and the Martyrs that perished in the East":
        "possible duplicate: the companion row includes 'the Relative of Christ' after "
        "Simeon's name. Same group worded inconsistently across years, or intentional?",
    "Saints Gregory the Wonderworker, Nicholas the Bishop and Myron the Bishop":
        "possible duplicate: the companion row names a second, 'other' Nicholas "
        "('Saints Gregory and Nicholas the Wonderworkers, and other Nicholas the Bishop "
        "and Myron the Bishop'). Same group worded inconsistently across years, or a "
        "genuinely different day?",
    "Saint Gregory the Illuminator's Sons and Grandsons: Saints Aristakes, Vrtanes, "
    "Housik, Grogoris and Daniel":
        "Wikipedia's own article (St. Vrtanes I) spells these 'Aristaces' and 'Husik', "
        "not 'Aristakes'/'Housik' -- but Armenian Church diocese sites are inconsistent "
        "on this convention generally (cf. Ghevond vs Ghevont). Wikipedia form or "
        "church-website form?",
    "Saints Eustachius, his wife Theopista and their two sons, and the Holy Virgins "
    "Hermione and Catherine":
        "'Catherine' is suspect: the Armenian is 'Նեքտարինեայ', which starts with Ն "
        "(N), not Կ (K) as 'Catherine' would. Eustace's own known family are his sons "
        "Agapius and Theopistus, not daughters -- this may be an unrelated commemoration "
        "glued onto his day. Could not identify the intended English name.",
    "Saints Eugenios, Makarios, Valerian, Candidus and Aquila":
        "folded to match the registered spelling of the same group elsewhere (Eugenius, "
        "Macarius, Valerius, Candidus, Aquila) for consistency, but the standard Orthodox "
        "'Eugene/Candidus/Valerian/Aquila of Trebizond' is a group of FOUR -- no Macarius "
        "at all. Armenian tradition may add a fifth companion, or this may be an "
        "inherited error further upstream. Worth a closer look.",
    "Second Sunday of Great Lent, Sunday of the Expulsion":
        "the served form (period, not comma) is a hardcoded template in "
        "engine._POSITION_FAMILIES, already a deliberate fix. A different 'approved_en' here "
        "has no effect on what is served.",
    "Sixth Sunday of Great Lent, Sunday of the Advent":
        "the served form (period, 'the Advent') is a hardcoded template in "
        "engine._POSITION_FAMILIES, already reviewed. 'Sunday of the Second Coming' would "
        "be a real theological content change, not a mechanical fix -- needs explicit "
        "sign-off before it could go anywhere, and even then requires an engine.py edit "
        "since a text correction here has no effect on what is served.",
    "Fast day":
        "TWO open questions, both deferred as their own change. (a) Is a fast marker a "
        "NAME at all? It is arguably an attribute of the day -- served in its own field, "
        "the way is-a-fast already is -- rather than a component of what the observance "
        "is called. (b) If it stays a name, the ordinary-time instances should say which "
        "fast: 1,575 of the 2,108 served days are the generated Wed/Fri position label "
        "(784 Wed, 783 Fri, plus 8 Advent-fast weekdays on Dec 9), and those are the "
        "weekly fast, not a generic one. The remaining 533 are stored table text inside "
        "Holy Week and the week-long fasts, where Wed/Fri is not the reason -- so the two "
        "groups need different answers and cannot be folded together. Not corrected here "
        "because either answer rewrites Liturgical Day on >2,000 days, needs an "
        "engine._POSITION_FAMILIES change plus a table rebuild, and would move the "
        "omission ratchet in test_observance_name_raw off 0. 'Beginning of the Weekly Fasts' "
        "(the Friday after Ascension) is already named on the assumption this lands: once "
        "Wed/Fri carry their own labels that day reads '... -- Friday Fast -- Beginning "
        "of the Weekly Fasts' and needs no further change.",
}

# Why a row has no ``id`` -- keyed by the SOURCE spelling, like OPEN_QUESTIONS, so the
# explanation survives a rebuild. An empty id is a deliberate statement ("this row is not
# one served observance"), and without a reason beside it the only way to tell that from an
# oversight is to re-derive the whole argument. Two shapes, both the source's doing:
#
#   * a WHOLE DAY the source published as one string, whose halves are separately served
#     and separately identified;
#   * a GLUED or ONE-OFF variant the table's unanimity rule overrides -- no date emits it
#     and no table entry stores it, so an id here could never be matched by a consumer.
#
# Three of these carried an id in 1.3.0 and are retired by name in
# build_observance_catalog._RETIRED_IDS. The reason is stated in both places on purpose: a
# reviewer reading the TSV never opens that file.
# Why a row carries no id. A packed day is the common case: the Tonats'oyts sets each
# saint's feast out as its own canon (First Volume pp.460-462, 464-465) and the Second
# Volume packs several onto one line when the taregir leaves few days for them, naming only
# the first "for the sake of brevity" (preface, Sixth). The approved name splits the line
# back into its canons on _OBSERVANCE_SEP; each canon keeps its own id and the join gets none.
_PACKED_DAY = (
    "no id: a whole DAY, not one observance -- the Tonats'oyts packs several First Volume "
    "canons onto this line. The approved name splits them on the component separator and "
    "each canon keeps its own id, so the day resolves component-wise. See docs section 7.")

NO_ID_REASONS = {
    "Fast day, Remembrance of the Ten Virgins":
        "no id: a whole DAY, not one observance -- the source comma-joined the day's fast "
        "marker to its commemoration, and a registered correction splits them. Both halves "
        "are their own rows with their own ids (fast_day, remembrance_of_the_ten), so the "
        "day resolves component-wise to the pair.",
    "Saint Theodore the General":
        "no id (retired theodore_the_general): this English was published on exactly one "
        "day out of 9,861 (2016-02-13). Its Armenian (Սրբոյն Թէոդորոսի զօրավարին) and "
        "coordinate are those of theodore_the_tyron, which the table serves every year and "
        "whose approved_en is also St. Theodore the General (print p467.041). One "
        "observance, not two.",
}
NO_ID_REASONS.update({src: _PACKED_DAY for src in (
    "Saint Sargis the Warrior and his son Martiros and his Fourteen Soldiers, and Saints "
    "Atom and his soldiers",
    "Saints Eugenius, Marcarius, Alerius, Canditus and Aquila, and Saints Andrew the "
    "General and his army, and Callinicus and Diomedes the Martyrs",
    "Saints Atom and his soldiers, and Saints Mark the Bishop, Pionius the Priest, Cyril "
    "and Benjamin the Deacons, and Martyrs Abdelmseh, Ormistan and Sayen",
    "Saints Atom and his soldiers, and Saints Sukiasians the Martyrs",
    "Saints Cyricus and His Mother Julitta, and Saints Gordius, Polyeuctus and Grigoris",
    "Saints Cyricus and His Mother Julitta, and Saints Vahan of Goghtn, Gordius, "
    "Polyeuctus and Grigoris",
    "Saints Eugenia the Virgin, Her Father Phillip and her mother Claudia, Her Brothers "
    "Sergius and Apitonius, and the Two Eunuchs, and Saints Eugenius, Marcarius, Alerius, "
    "Canditus and Aquila",
    "Saints Vahan of Goghtn, Eugenia the Virgin, Her Father Phillip and her mother "
    "Claudia, Her Brothers Sergius and Apitonius, and the Two Eunuchs",
    "Saints Vahan of Goghtn, Gordius, Polyeuctus and Grigoris",
    "The Hermits Saints Anton, Triphon, Barsauma and Onouphrius",
    "Holy Fathers Saints Athanasius and Cyril of Alexandria and Gregory of Theologian",
)})


def corrected(text):
    """The served English for a raw source component.

    The full ``apply_source_corrections`` chain minus its date-scoped part: one entry in
    ``POSITION_LABEL_FIXES_BY_DATE`` fixes a wrong ordinal on a single date, which is a
    property of that day rather than of the component.
    """
    return normalize_position_label(
        normalize_confusables(apply_ground_truth(text)))


def source_armenian_map():
    """``{raw English component -> the Armenian the source printed beside it}``.

    The primary source of the ``source_hy`` column, and keyed the way that column is
    defined: on the row's OWN source text. ``observance_names_hy.json`` is keyed on the
    CORRECTED English instead -- which is what makes the rebuild order work, and what makes
    it the wrong key here. Deriving the witness from the approved name destroyed it three
    separate times: correcting a name emptied the column, approving one name for several
    source strings duplicated it across them, and splitting a packed line into its canons
    synthesised it by joining the halves (so ``source_hy`` equalled ``approved_hy`` and
    registered no fold at all).

    It also records the scrape more faithfully. The seven rows that moved when this became
    primary are the ones where v1.2.3 reversed the source's reformed orthography
    (``Դանիել`` -> ``Դանիէլ``) or where the source spells a name several ways: the raw form
    now sits in ``source_hy`` and the reversal reads as the decision it is, in
    ``approved_hy``. Exact matches went 413 -> 414 and DOMINANT_FORM 5 -> 4.
    """
    votes = collections.defaultdict(collections.Counter)
    for path in sorted(glob.glob(os.path.join(REF_DIR_HY, "*.json"))):
        with open(path, encoding="utf-8") as fh:
            hy_rec = json.load(fh)
        en_path = os.path.join(REF_DIR, hy_rec["date"] + ".json")
        if not os.path.exists(en_path):
            continue
        with open(en_path, encoding="utf-8") as fh:
            en_rec = json.load(fh)
        en_text = (en_rec.get("feast") or "").strip()
        hy_text = (hy_rec.get("feast") or "").strip()
        if not en_text or not hy_text:
            continue
        votes[en_text][hy_text] += 1
        en_parts = [c.strip() for c in en_text.split(_OBSERVANCE_SEP)]
        hy_parts = [c.strip() for c in hy_text.split(_OBSERVANCE_SEP)]
        if len(en_parts) == len(hy_parts) > 1:
            for en_part, hy_part in zip(en_parts, hy_parts):
                votes[en_part][hy_part] += 1
    return {en: forms.most_common(1)[0][0] for en, forms in votes.items()}


# The source's own Armenian for a composed label its ENGLISH never prints. There is no
# English key to pair on, so the scrape-derived maps cannot answer and the witness has to be
# stated -- but it IS the source's text, quoted from the day it appears on, not an
# invention. Keeping it in source_hy is what lets approved_hy register a fold, so the
# Armenian side scores the day as exact rather than as a contradiction.
COMPOSED_SOURCE_HY = {
    # Jan 1, from dev/reference_data_hy/{2001,2002,2005}-01-01.json.
    "Blessing of the Pomegranates": "Կաղանդ. տարեմուտ",
}


def armenian_for(approved, hy):
    """The source's Armenian for ``approved``, per component. The FALLBACK, not the default.

    Reached by 11 rows, and only for text the source never published in the form we serve,
    where there is no raw English to pair on:

      * the five Illuminator and five Nisibis fast weekdays, whose English the engine
        composes because the source prints a bare "Fast day" there (see
        source_corrections.named_fast_label). ``observance_names_hy.json`` is keyed on the
        CORRECTED English, which is exactly why ``dev/fetch_translations.py`` runs first in
        the rebuild order -- so the approved name is the only key that can answer. For
        Illuminator that answer is already the specific Armenian (the source is specific
        there); for Nisibis, where the source is a bare "Պահք" in EITHER language, this
        fallback still only recovers the source's OWN (ambiguous) text as ``source_hy`` --
        correct for that column, but ``approved_hy`` for those five rows is a human
        decision stated directly, the same date-scoped repair
        ``source_corrections.normalize_position_label_hy`` applies at comparison time;
      * "Fast day, Remembrance of the Ten Virgins", where a correction splits one component
        in two, so the joined form was never scraped as a single string even though both
        halves were. That is what the per-component join below is for.

    Everything else takes ``source_armenian_map``.
    """
    if approved in hy:
        return hy[approved]
    parts = [p.strip() for p in approved.split(_OBSERVANCE_SEP) if p.strip()]
    if len(parts) > 1 and all(p in hy for p in parts):
        return _OBSERVANCE_SEP.join(hy[p] for p in parts)
    return ""


def generated_components():
    """{component -> (days, last date)} for labels the ENGINE composes, over the full range.

    Position labels, eve notes, and the fixed civil-date observances the source's English
    omits entirely (engine._FIXED_DATE_OBSERVANCES).

    The cache cannot enumerate these. A position label the source prints less specifically
    than its own Armenian is corrected on read (source_corrections.named_fast_label),
    so the served component exists on no cached day under that spelling -- yet it is a
    component the engine serves and therefore needs a reviewed name and an id like any
    other. Enumerated by calling the generators, so no ordinal or season combination is
    missed.
    """
    days = collections.Counter()
    last = {}
    d = datetime.date(MIN_YEAR, 1, 1)
    end = datetime.date(MAX_YEAR, 12, 31)
    while d <= end:
        iso = d.isoformat()
        for label in (_position_label(d), _eve_label(d), fixed_date_label(d)):
            if label:
                days[label] += 1
                if label not in last or iso > last[label]:
                    last[label] = iso
        d += datetime.timedelta(days=1)
    return days, last


def source_components():
    """{raw component -> (days, last date)} straight from the cache, uncorrected."""
    days = collections.Counter()
    last = {}
    for path in sorted(glob.glob(os.path.join(REF_DIR, "*.json"))):
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
        iso = rec["date"]
        for comp in [c.strip() for c in (rec.get("feast") or "").split(_OBSERVANCE_SEP)
                     if c.strip()]:
            days[comp] += 1
            if comp not in last or iso > last[comp]:
                last[comp] = iso
    return days, last


def armenian_map():
    if not os.path.exists(OBSERVANCE_MAP_PATH):
        return {}
    with open(OBSERVANCE_MAP_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("feasts", data) if isinstance(data, dict) else {}


def read_existing():
    """{source_en -> row} of what a human has already entered."""
    if not os.path.exists(REVIEW_PATH):
        return {}
    with open(REVIEW_PATH, encoding="utf-8", newline="") as fh:
        return {r["source_en"]: r for r in csv.DictReader(fh, delimiter="\t")}


def build_rows():
    days, last = source_components()
    gen_days, gen_last = generated_components()
    hy = armenian_map()
    raw_hy = source_armenian_map()
    existing = read_existing()
    rows, drift = [], []

    # A generated label the source also publishes is already a cache row; only the ones it
    # does not get added, keyed by their own text (there is no rawer form of them to key on).
    # Compared against the CORRECTED cache text: the raw spelling of a row whose name was
    # folded ("Saint" -> "St.") never equals the generated label, and treating those as new
    # would duplicate rows that already exist under their raw key.
    #
    # ...and a rename this file registers but build_ground_truth.py has not frozen yet. The
    # review file is refreshed BEFORE the ground truth (CLAUDE.md's rebuild order), so on
    # the pass that introduces a rename ``corrected`` still returns the OLD text while the
    # engine already generates the new one. Without this, that pass adds a SECOND row for
    # the renamed observance and mints a second id for it -- the id split that keeps one
    # observance addressable under two keys, which is the thing ids exist to prevent.
    # Keyed on source_en != approved_en so a genuine generated row, whose approved name IS
    # its own text, still round-trips instead of being dropped as already-known.
    already = {corrected(src) for src in days}
    already |= {r["approved_en"] for src, r in existing.items()
                if r.get("approved_en") and r["approved_en"] != src}
    generated_only = set(gen_days) - already
    for label in generated_only:
        days[label] = gen_days[label]
        last[label] = gen_last[label]

    # Halves of a SPLIT approved name. The Tonats'oyts packs several First Volume canons
    # onto one line when the taregir leaves few days for them (preface, Sixth), so a
    # correction may resolve one source string into several observances joined on
    # _OBSERVANCE_SEP. Each half is then a served component and needs its own row and id -- even
    # where the source never publishes it alone, as with Gordius/Polyeuctus/Grigoris, whom
    # it always prints behind Cyricus or Vahan. Keyed by their own text: there is no rawer
    # form, exactly as with a generated label.
    approved_of = {src: (existing.get(src) or {}).get("approved_en")
                   or (src if src in generated_only else corrected(src))
                   for src in list(days)}
    known = set(approved_of.values())
    split_only = collections.Counter()
    split_last = {}
    for src, approved in approved_of.items():
        parts = [p.strip() for p in approved.split(_OBSERVANCE_SEP) if p.strip()]
        if len(parts) < 2:
            continue
        for part in parts:
            if part in known or part in days:
                continue
            split_only[part] += days[src]
            if part not in split_last or last[src] > split_last[part]:
                split_last[part] = last[src]
    for part, n in split_only.items():
        days[part] = n
        last[part] = split_last[part]
    composed_only = generated_only | set(split_only)


    # approved_en -> id, over the rows that already exist, for _component_ids_for below.
    approved_ids = {row["approved_en"]: row["id"]
                    for row in existing.values()
                    if row.get("approved_en") and row.get("id")}

    for src in sorted(days):
        served = src if src in composed_only else corrected(src)
        prior = existing.get(src)
        approved = (prior or {}).get("approved_en") or served
        note = (prior or {}).get("note") or ""

        if approved != served:
            # A human asked for a different name and the engine does not serve it yet.
            drift.append((src, served, approved))

        if src in OPEN_QUESTIONS and not note:
            note = OPEN_QUESTIONS[src]
        # Stated ahead of the generic "registered correction" note below: these rows ARE
        # registered corrections, but that is not the interesting fact about them.
        if src in NO_ID_REASONS and not note:
            note = NO_ID_REASONS[src]
        status = "review" if src in OPEN_QUESTIONS else (
            "split" if src in split_only else
            "generated" if src in generated_only else
            "fixed" if served != src else "ok")
        if not note and status == "fixed":
            note = ("reviewed correction: this row IS the registration -- "
                    "build_ground_truth.py freezes approved_en and apply_ground_truth serves it")
        if not note and status == "split":
            note = ("one half of a packed day; the source never publishes this canon alone, "
                    "but the engine serves it as its own component -- see docs section 7")
        if not note and status == "generated":
            note = ("engine-composed label; the source prints a less specific English "
                    "text here -- see dev/source_corrections")

        # A PACKED day: the approved name splits the line into its canons, so the
        # approved-keyed Armenian map cannot answer for it -- it is keyed on whole
        # corrected English names, and this row's is a join of several. Falling through to
        # armenian_for would synthesise source_hy by joining the halves' Armenian, making
        # it equal approved_hy and quietly erasing the glued form the source published.
        # That form is the evidence for the split AND the key ground_truth_hy_fixes needs
        # to fold the source before comparing, so it must come from the raw pairing.
        # The raw pairing first: source_hy means "what the source printed for THIS row's
        # source text", so the map keyed on that text is the one that answers it.
        source_hy = raw_hy.get(src) or armenian_for(approved, hy) \
            or COMPOSED_SOURCE_HY.get(src, "")
        # A composite row's halves, by id. Derived once from the halves' current text and
        # preserved thereafter, exactly as ``id`` is -- and for the same reason: text is
        # what a rename moves, so a link recorded as text goes stale the moment the canon
        # it points at is renamed. Three rows pack the Atomian generals, and renaming that
        # canon used to leave all three quoting the old name, which the catalog build then
        # reported as a served observance with no id.
        #
        # Derived only while every half still resolves. After a rename one of them will
        # not, and an empty value there is honest: the link was never frozen and cannot be
        # recovered from the text any more.
        component_ids = (prior or {}).get("component_ids") or ""
        if not component_ids:
            component_ids = _component_ids_for(approved, approved_ids)
        rows.append({
            "status": status,
            "days": days[src],
            "last": last[src],
            "source_en": src,
            "id": (prior or {}).get("id") or "",
            # Human decisions, carried over exactly like id/approved_hy: there is no
            # scrape to refresh either from, so a row that has never been reviewed stays
            # blank rather than guessing.
            "is_fast": (prior or {}).get("is_fast") or "",
            "is_comm": (prior or {}).get("is_comm") or "",
            "component_ids": component_ids,
            "approved_en": approved,
            "source_hy": source_hy,
            # Defaults to the scrape only on a row that has never carried a decision;
            # once stated it is preserved, exactly as approved_en is.
            "approved_hy": (prior or {}).get("approved_hy") or source_hy,
            "note": note,
        })
    return rows, drift


def _component_ids_for(approved, approved_ids):
    """``_OBSERVANCE_SEP``-joined ids of ``approved``'s halves, or "" .

    Empty for a single-component name (it has an ``id`` of its own and needs no second
    link) and empty when any half is unresolvable, which is what keeps this from freezing
    a guess.
    """
    parts = [p.strip() for p in approved.split(_OBSERVANCE_SEP) if p.strip()]
    if len(parts) < 2:
        return ""
    ids = [approved_ids.get(part) for part in parts]
    return _OBSERVANCE_SEP.join(ids) if all(ids) else ""


def write(rows):
    with open(REVIEW_PATH, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, delimiter="\t",
                           lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)


def main():
    rows, drift = build_rows()
    by_status = collections.Counter(r["status"] for r in rows)
    no_hy = [r for r in rows if not r["approved_hy"]]
    hy_fixed = [r for r in rows if r["approved_hy"] != r["source_hy"]]

    if "--check" not in sys.argv:
        write(rows)
        print(f"wrote {REVIEW_PATH}")
    print(f"{len(rows)} components: " +
          ", ".join(f"{n} {s}" for s, n in sorted(by_status.items())))
    print(f"{len(hy_fixed)} row(s) where approved_hy differs from the scraped source_hy")
    if no_hy:
        print(f"{len(no_hy)} with no approved Armenian (the source publishes none for "
              "these -- fill approved_hy, with a note): "
              + ", ".join(r["source_en"][:40] for r in no_hy[:6]))
    if drift:
        print(f"\n{len(drift)} row(s) where the approved name is NOT what the engine "
              "serves -- rebuild so the row takes effect (CLAUDE.md gives the order), and "
              "rebuild:")
        for src, served, approved in drift:
            print(f"  source   {src}")
            print(f"  served   {served}")
            print(f"  approved {approved}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
