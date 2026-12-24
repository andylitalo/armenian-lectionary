"""DEV-ONLY: project dev/observance_name_ground_truth.json into the shipped id -> {en, hy}
observance catalog.

"Observance" (not "feast") because the corpus is not all feasts -- fasts ("First day of
the Fast of the Assumption"), calendar positions ("Fourth Sunday after Nativity") and eve
notes ("Eve of Great Lent") are named components too.

This is a PROJECTION, not a derivation. Every id is STATED, in the ``id`` column of
dev/observance_name_review.tsv, next to the human decision about what the observance should be
called::

    {row.id: {"en": row.approved_en, "hy": row.approved_hy,
              "is_fast": row.is_fast == "x", "is_comm": row.is_comm == "x"}}

``is_fast`` and ``is_comm`` are two further, independent human decisions on the same row --
whether this observance is a fast day, and whether it commemorates a person or an event
rather than only locating the day in the calendar -- each carried straight through rather
than derived from the text. Deriving either from the text is exactly what this build
refuses to do, and for the same reason it refuses to derive the id: "Sixth Sunday of Great
Lent: Sunday of the Advent" and "Sixth day of Nativity" have the same shape and opposite
answers, and a correction to either name must not move either bit.

That is the whole build. It matters that ids are stated rather than computed from text:
an id derived from display text moves when the text is corrected, and a consumer keying
stored data on it would be no better off than one keying on names -- only the breakage
would be silent. bahk lost 158 of 429 stored feast names that way when 1.3.0 folded
"Saint(s)" to "St(s)."; an id must not be able to repeat it.

So there is no minting here for text that already has an id, no reuse-by-text lookup, and
no registry of superseded spellings. Correcting a name edits ``approved_en`` and the id stays
put. Only a genuinely new observance needs an id, and ``--mint`` assigns one, writing it
back to the TSV so it is recorded in the same place as every other.

Rows with an empty ``id`` are deliberately not observances:
  * "Fast day - Remembrance of the Ten Virgins" -- a whole DAY. A registered correction
    split the source's comma-joined text into two components; both halves are their own
    rows with their own ids, and the day resolves component-wise to the pair.
  * minority source spellings the table's unanimity rule overrides, which nothing
    reaches: no date serves them and no table entry stores them. An id nothing can produce
    is one no consumer can ever match. (Text the table stores DOES keep an id even where a
    higher-precedence tier shadows it at runtime -- the artifacts still have to resolve.)
  * a second spelling of an observance that has a row of its own, whose approved_en
    folds it into that row: "Saint Theodore the General" (one day, 2016-02-13), and the
    five "Nth day of Advent" the source writes on Nov 21 for the Advent fast's days.

Deliberately excluded: _PLACEHOLDER_LABELS ("(commemoration)", "(movable ordinary-time
reading)") and the "{season} (day not yet in validated table)" fallback -- internal
absence-markers, not observances, with nothing to translate. They never reach the TSV.

Also writes armenian_lectionary/data/observance_readings_index.json, a SEPARATE
readings-hash -> id index (see build_readings_index) letting engine._resolve_generated_text
find an already-stated id from a date's own (immutable) readings instead of from its
(renameable) display text. Unlike the catalog above, this index is safe to fully
regenerate on every run: readings, unlike text, are never corrected, so recomputing it
always reproduces the same keys.

Usage:
    python dev/build_observance_catalog.py            # project and verify
    python dev/build_observance_catalog.py --mint     # also assign ids to new observances
"""

import csv
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary.engine import (                              # noqa: E402
    _OBSERVANCE_SEP, _ORDINAL_WORDS, _compute_lectionary, _eve_label,
    _eve_coordinate, _observance_id_from_coordinate, _observance_id_from_readings,
    _position_coordinate, generated_observance_id,
    _position_label, compute_armenian_lectionary, REFERENCE_MAX_YEAR as MAX_YEAR, REFERENCE_MIN_YEAR as MIN_YEAR, fixed_date_label,
)

DEV_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(DEV_DIR)
GROUND_TRUTH_PATH = os.path.join(DEV_DIR, "observance_name_ground_truth.json")
REVIEW_PATH = os.path.join(DEV_DIR, "observance_name_review.tsv")
CATALOG_PATH = os.path.join(REPO_ROOT, "armenian_lectionary", "data",
                            "observance_catalog.json")
READINGS_INDEX_PATH = os.path.join(REPO_ROOT, "armenian_lectionary", "data",
                                   "observance_readings_index.json")
RENAMED_IDS_PATH = os.path.join(REPO_ROOT, "armenian_lectionary", "data", "renamed_ids.json")

# _OBSERVANCE_SEP is the ENGINE's component join, and a catalog entry is ONE component. Any
# entry whose own text contains it is a category error, and it shows: the source's Armenian
# for a few days carries a trailing note its English drops ("- Նաւակատիք", the vigil), and
# the scrape kept that inside the single component it was paired with. The engine then
# joined the day's components with the same separator, so `hy` came out with one component
# more than `en` on 131 days -- a consumer splitting on " - " to render or measure them saw
# a different shape per language.
#
# The content is real and the source publishes it, so it stays; only the delimiter changes.
# ASCII on purpose: source_corrections._is_expected_char allows ASCII, the Armenian block
# and the em-dash, so a semicolon needs no widening of that allow-list.
_INTERNAL_SEP = "; "

_STRIP_PREFIX = re.compile(r"^(the\s+|sts?\.?\s+|saints?\s+|holy\s+)+", re.IGNORECASE)
_NON_WORD = re.compile(r"[^a-z0-9]+")

# Ids that were in the catalog file but are deliberately gone, each with the reason. An id
# may only be retired by being named here; otherwise its disappearance is a build failure.
#
# A reason that reads "renamed to X" or "merged into X" is a REDIRECT, and the build ships
# every redirect as armenian_lectionary/data/renamed_ids.json (redirects(), below), the
# old -> new map a consumer that stored ids migrates with. X must be a live id: a redirect
# never chains through another retired id (tests/test_retired_ids.py), so when a target is
# renamed in its turn, the redirects onto it are repointed at the new id.
#
# These two were minted for approved source text that reaches NOTHING -- not a served
# name, and not a stored one either. The catalog was built by sweeping every reviewed
# source string, which includes the minority spellings the table's unanimity rule overrides
# in favour of the form the other years agree on, so an id could be minted for a variant
# with no consumer at all.
#
# Note the line: text the table STORES keeps its id even where no date serves it, because a
# higher-precedence tier shadows the entry at runtime (the pre-Lent cohort does exactly this
# to two Atom/Cyricus variants). The artifacts have to resolve, so the id has to exist.
#
# Retiring was only available because the catalog's keys had never been served as ids at
# this point -- ObservanceIds did not exist yet. Since then an id keeps meaning the same
# observance between major releases; only a major release renames or retires one, here,
# and ships the map.
#
# A third, theodore_the_general, was retired here from 2.0.0 to 2.2.1 ("published once, on
# 2016-02-13; every other year at that coordinate says Theodore the TYRON, which is what the
# table serves -- a source one-off, not an observance"). 3.0.0 gives it back: it is the SAME
# observance (St. Theodore the General, Սրբոյն Թէոդորոսի զօրավարին, in the v1.3.0 catalog
# as now), and theodore_the_tyron, the id that carried it in 2.x, redirects to it below.
_RETIRED_IDS = {
    "eugenius_macarius_valerius_candidus_2":
        "a glued variant no date emits and the table does not store",
    "sargis_the_warrior_and":
        "a glued variant no date emits and the table does not store",
    # Ids minted for a PACKED DAY, not an observance. The Tonats'oyts squeezes the
    # post-Theophany saint pool into a gap whose length varies with the taregir, so one
    # line can carry several First Volume canons; the old build minted an id per distinct
    # line. Each canon keeps its own id and the join gets none, exactly as with the
    # comma-joined "Fast day, Remembrance of the Ten Virgins".
    "cyricus_and_his_mother_2": "a packed day; Cyricus and the Gordius canon each keep an id",
    "cyricus_and_his_mother_3": "a packed day; Cyricus, Vahan and Gordius each keep an id",
    "vahan_of_goghtn_eugenia": "a packed day; Vahan and the Eugenia canon each keep an id",
    "vahan_of_goghtn_gordius": "a packed day; Vahan and the Gordius canon each keep an id",
    "fathers_sts_athanasius_and_2":
        "a packed day; Athanasius/Cyril and Gregory the Theologian each keep an id",
    "hermits_sts_anton_tryphon":
        "a packed day; Anton and the Tryphon canon each keep an id",
    "atom_and_his_soldiers": "a packed day; Atom and the Mark canon each keep an id",
    "eugenia_the_virgin_her_2":
        "a packed day; the Eugenia and Eugenius canons each keep an id",
    "atom_and_his_soldiers_2": "a packed day; Atom and the Sukiasians each keep an id",
    # Renamed pre-release, before any tagged version shipped these ids to PyPI (CLAUDE.md's
    # own carve-out: "Retiring was only available because the catalog's keys had never been
    # served as ids at this point"). The Transfiguration/Assumption Sunday families start
    # counting at "Second" (see docs/observance-name-corrections.md's zkni write-up), so the
    # served English has always read "... of the Transfiguration"/"... of the Assumption" --
    # these ids were minted with "after_" before that was noticed, drifting from the text
    # they name. Renamed to "of_the_..." to match the served text and the sibling Holy Cross
    # family, which was minted correctly the first time (second_sunday_of_the_holy_cross).
    "second_sunday_after_transfiguration": "renamed to second_sunday_of_the_transfiguration",
    "third_sunday_after_transfiguration": "renamed to third_sunday_of_the_transfiguration",
    "fourth_sunday_after_transfiguration": "renamed to fourth_sunday_of_the_transfiguration",
    "fifth_sunday_after_transfiguration": "renamed to fifth_sunday_of_the_transfiguration",
    "sixth_sunday_after_transfiguration": "renamed to sixth_sunday_of_the_transfiguration",
    "seventh_sunday_after_transfiguration": "renamed to seventh_sunday_of_the_transfiguration",
    # Assumption's 2nd and 5th Sundays were minted "of_the_assumption" after the article was
    # normalized; the 3rd and 4th were minted earlier, before that pass, and kept "after_"
    # even once their own served text became "... of the Assumption" too. Same rename, same
    # reason as the Transfiguration ids above -- brought in line with their own siblings.
    "third_sunday_after_assumption": "renamed to third_sunday_of_the_assumption",
    "fourth_sunday_after_assumption": "renamed to fourth_sunday_of_the_assumption",
    # Renamed pre-release, same carve-out as above -- verified absent from the
    # `observance_catalog.json` shipped in the v1.3.0 PyPI release (`git show
    # v1.3.0:armenian_lectionary/data/observance_catalog.json`), so no consumer can have
    # persisted them. All eleven were minted after v1.3.0 shipped, on main or an unmerged
    # branch, and never reached a tagged release.
    "james_nisibis_day_1": "renamed to james_nisibis_fast_day_1, matching the sibling "
        "cross_varag_fast_day_* / illuminator_fast_day_* naming",
    "james_nisibis_day_2": "renamed to james_nisibis_fast_day_2",
    "james_nisibis_day_3": "renamed to james_nisibis_fast_day_3",
    "james_nisibis_day_4": "renamed to james_nisibis_fast_day_4",
    "james_nisibis_day_5": "renamed to james_nisibis_fast_day_5",
    "cross_varag_day_1": "renamed to cross_varag_fast_day_1, matching the sibling "
        "james_nisibis_fast_day_* / illuminator_fast_day_* naming",
    "cross_varag_day_2": "renamed to cross_varag_fast_day_2",
    "cross_varag_day_3": "renamed to cross_varag_fast_day_3",
    "cross_varag_day_4": "renamed to cross_varag_fast_day_4",
    "cross_varag_day_5": "renamed to cross_varag_fast_day_5",
    "discovery_of_the_belt_of_the_holy_mother_of_god": "renamed to discovery_of_the_belt, "
        "dropping the redundant repetition of the observance's own subject from its id",
    # Renamed for naming-consistency cleanup (id/text drifted from the observance -- a
    # missing/incomplete "of", a truncated saint list, a wrong season on a day-count
    # label, etc). All 97 were present in the v1.3.0 catalog, so by the letter of the
    # rule above they'd need deprecation rather than renaming -- but the maintainer
    # confirmed these ids have not actually been served to/persisted by any real client
    # yet, so a straight rename (not a deprecate-and-remint) is safe here. Declared
    # anyway, for the same audit-trail reason as every other entry in this table.
    "abgar_the_witness_and": "renamed to abgar_the_witness_and_king",
    "andrew_the_general_and": "renamed to andrew_the_general_and_martyrs",
    "apostles_thomas_james_and": "renamed to apostles_thomas_james_simon",
    "appearance_of_the_holy": "renamed to appearance_of_the_holy_cross",
    "athenogenes_the_bishop_and": "renamed to athenogenes_the_bishop_disciples_martyrs",
    "basil_the_great_and": "renamed to basil_gregory_sylvester_ephrem",
    "children_of_bethlehem_sts": "renamed to children_of_bethlehem",
    "clement_the_bishop_of": "renamed to clement_and_pancratius",
    "commemoration_of_150_fathers": "renamed to 150_fathers_constantinople",
    "commemoration_of_200_fathers": "renamed to 200_fathers_ephesus",
    "commemoration_of_318_fathers": "renamed to 318_fathers_nicea",
    "constantine_the_emperor_and": "renamed to constantine_and_helen",
    "cyprian_the_bishop_the": "renamed to cyprian_martyrs_and_virgins",
    "cyril_of_jerusalem_cyril": "renamed to cyril_of_jerusalem_cyril_and_anna",
    "david_of_dvin_and": "renamed to david_of_dvin_and_martyrs",
    "demetrios_the_martyr_and": "renamed to demetrius_the_martyr_and_basiliscus",
    "dionysius_the_areopagite_and": "renamed to dionysius_the_areopagite_and_apostles",
    "discovery_of_relics_of": "renamed to discovery_of_relics_of_st_grigoris",
    "discovery_of_the_holy": "renamed to discovery_of_the_holy_cross",
    "eugenia_the_virgin_her": "renamed to eugenia_the_virgin_and_family",
    "exaltation_of_the_holy": "renamed to exaltation_of_the_holy_cross",
    "fathers_sts_athanasius_and": "renamed to fathers_athanasius_and_cyril",
    "feast_of_all_sts": "renamed to feast_of_all_saints",
    "feast_of_dedication_of": "renamed to feast_of_shoghagat_of_etchmiadzin",
    "feast_of_discovery_of": "renamed to feast_of_st_gregory_relics",
    "feast_of_holy_church": "renamed to feast_of_holy_church_and_forefeast_of_holy_cross",
    "feast_of_naming_of": "renamed to feast_of_naming_of_our_lord",
    "feast_of_the_birth": "renamed to feast_of_the_birth_of_st_mary",
    "feast_of_the_conception": "renamed to feast_of_the_conception_of_st_mary",
    "feast_of_the_discovery": "renamed to feast_of_the_discovery_of_st_mary_box",
    "feast_of_the_holy": "renamed to feast_of_the_holy_church",
    "fifth_sunday": "renamed to fifth_sunday_of_eastertide",
    "forty_eighth_day_of": "renamed to forty_eighth_day_of_eastertide",
    "forty_fifth_day_of": "renamed to forty_fifth_day_of_eastertide",
    "forty_first_day_of": "renamed to forty_first_day_of_eastertide",
    "forty_fourth_day_of": "renamed to forty_fourth_day_of_eastertide",
    "forty_ninth_day_of": "renamed to forty_ninth_day_of_eastertide",
    "forty_second_day_of": "renamed to forty_second_day_of_eastertide",
    "forty_seventh_day_of": "renamed to forty_seventh_day_of_eastertide",
    "forty_sixth_day_of": "renamed to forty_sixth_day_of_eastertide",
    "gennaro_the_bishop_and": "renamed to gennaro_the_bishop_and_mercurius",
    "gregory_and_nicholas_the": "renamed to gregory_and_nicholas_wonderworkers",
    "gregory_the_illuminator_s": "renamed to gregory_the_illuminator_descent",
    "gregory_the_wonderworker_nicholas": "renamed to gregory_the_wonderworker",
    "james_the_apostle_and": "renamed to james_and_john",
    "john_the_patriarch_of": "renamed to john_the_patriarch_of_jerusalem",
    "menas_hermogenes_eugraphus_and": "renamed to menas_hermogenes_eugraphus_and_poor_men",
    "nativity_and_theophany_of": "renamed to nativity_and_theophany",
    "patriarchs_barlaam_anthimus_and": "renamed to patriarchs_barlaam_anthimus_irenaeus",
    "pentecost_fiftieth_day_of": "renamed to pentecost",
    "peter_and_paul_the": "renamed to peter_and_paul_apostles",
    "phocas_the_patriarch_and": "renamed to phocas_and_irenaeus",
    "presentation_of_the_holy": "renamed to presentation_of_the_holy_mother",
    "prophet_daniel_and_his": "renamed to prophet_daniel_and_companions",
    "prophets_ezekiel_ezra_and": "renamed to prophets_ezekiel_ezra_zachariah",
    "remembrance_of_the_armenian": "renamed to remembrance_of_the_armenian_genocide",
    "remembrance_of_the_last": "renamed to last_supper",
    "remembrance_of_the_old": "renamed to remembrance_of_the_old_ark",
    "remembrance_of_the_passion": "renamed to passion_crucifixion_burial",
    "remembrance_of_the_prophet": "renamed to remembrance_of_the_prophet_jonah",
    "remembrance_of_the_raising": "renamed to lazarus",
    "remembrance_of_the_ten": "renamed to ten_virgins",
    "saintly_princes_sahak_and": "renamed to saintly_princes_sahak_and_hamazasp",
    "sargis": "renamed to sarkis",
    "severianus_of_sebastia_and": "renamed to severianus_of_sebastia_babylas_disciples",
    "sophia_and_her_three": "renamed to sophia_and_her_three_daughters",
    "stephen_of_oulnia_and": "renamed to stephen_of_oulnia_and_martyrs",
    "sukias": "renamed to sukiasian",
    "thaddeus_apostle_of_armenia": "renamed to thaddeus_and_sandoukht",
    "theodoret_the_priest_of": "renamed to theodoret_the_priest_of_antioch",
    "theodotus_of_galatia_and": "renamed to theodotus_of_galatia",
    "theopemptus_the_bishop_of": "renamed to theopemptus_the_bishop_of_nicomedia",
    "third_sunday_sunday_of": "renamed to third_sunday_of_eastertide",
    "thirty_eighth_day_of": "renamed to thirty_eighth_day_of_eastertide",
    "thirty_fifth_day_of": "renamed to thirty_fifth_day_of_eastertide",
    "thirty_first_day_of": "renamed to thirty_first_day_of_eastertide",
    "thirty_fourth_day_of": "renamed to thirty_fourth_day_of_eastertide",
    "thirty_ninth_day_of": "renamed to thirty_ninth_day_of_eastertide",
    "thirty_second_day_of": "renamed to thirty_second_day_of_eastertide",
    "thirty_seventh_day_of": "renamed to thirty_seventh_day_of_eastertide",
    "thirty_sixth_day_of": "renamed to thirty_sixth_day_of_great_lent",
    "thirty_third_day_of": "renamed to thirty_third_day_of_eastertide",
    "translators_sts_sahak_and": "renamed to translators_sahak_and_mesrop",
    "twelve_holy_apostles_of": "renamed to twelve_apostles_and_paul",
    "twelve_holy_doctors_of": "renamed to twelve_holy_doctors_of_church",
    "twenty_eighth_day_of": "renamed to twenty_eighth_day_of_eastertide",
    "twenty_fifth_day_of": "renamed to twenty_fifth_day_of_eastertide",
    "twenty_first_day_of": "renamed to twenty_first_day_of_eastertide",
    "twenty_fourth_day_of": "renamed to twenty_fourth_day_of_eastertide",
    "twenty_ninth_day_of": "renamed to twenty_ninth_day_of_great_lent",
    "twenty_second_day_of": "renamed to twenty_second_day_of_great_lent",
    "twenty_seventh_day_of": "renamed to twenty_seventh_day_of_eastertide",
    "twenty_sixth_day_of": "renamed to twenty_sixth_day_of_eastertide",
    "twenty_third_day_of": "renamed to twenty_third_day_of_eastertide",
    "vardan_the_general_and": "renamed to vartan_the_general",
    "virgins_febronia_mariana_and": "renamed to virgins_febronia_mariana_and_shoushan",
    "virgins_thecla_barbara_and": "renamed to virgins_thecla_barbara_and_pelagia",
    "cornelius_the_centurion_simeon_no_title": "merged into cornelius_the_centurion_simeon -- same observance, the source just omitted Simeon's 'Relative of Christ' title on this spelling; approved_hy was already identical",
    # Retired in 3.0.0, and SHIPPED before that (2.x served it in ObservanceIds on every
    # Lazarus Saturday), so this is a breaking change for a consumer that stored it -- named
    # in the CHANGELOG. Not a rename: no observance takes its place. The day is served as
    # "lazarus" with any coinciding feast after it. Issue #82 (maintainer, 2026-12-16).
    "forty_first_day_of_great_lent":
        "no longer served: the 1915 Tonats'oyts ends the Forty Days at Easter-9 and does not "
        "number Lazarus Saturday (p470.090-p471.002, p610.059); see "
        "engine._UNSERVED_POSITION_LABELS and docs/observance-name-corrections.md section 5",
    # Renamed in 3.0.0, and SHIPPED before it (all are in the v2.0.0-v2.2.1 catalogs), so
    # each is a breaking change for a consumer that stored it: the CHANGELOG's "Renamed ids"
    # table, and renamed_ids.json. Each id kept words the 3.0.0 name review had rejected
    # from its name (a "Dedication" the print does not have, a Tyron the print calls the
    # General, a saint the Armenian does not name), so it read as another observance than
    # the one it serves. The maintainer's decision, 2026-12-24.
    "feast_of_dedication_of_etchmiadzin": "renamed to feast_of_shoghagat_of_etchmiadzin",
    "feast_of_holy_church_for_dedication_of_holy_cross":
        "renamed to feast_of_holy_church_and_forefeast_of_holy_cross",
    "theodore_the_tyron": "renamed to theodore_the_general",
    "jacoc_and_themistocles": "renamed to hakovik_and_themistocles",
    "gennaro_the_bishop_and_mercurius_with_jacoc_and_themistocles":
        "renamed to gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles",
    "mamas_philomenos_and_simeon": "renamed to mamas_philectimon_and_simeon",
    "demetrios_the_martyr_and_basil": "renamed to demetrius_the_martyr_and_basiliscus",
    "theodoron_the_martyr": "renamed to asdvadzadour_the_martyr",
    "abraham_and_khoren_moneyless_and_theodoron":
        "renamed to abraham_and_khoren_moneyless_with_asdvadzadour",
    # Merged in 3.0.0, same release, same decision. The source writes "Nth day of Advent"
    # for "Nth day of the Fast of Advent" on Nov 21 only, and its Armenian for the two is
    # one string, so the two ids named one observance. The days are served under the fast's
    # ids, and the source's Nov 21 wording folds into them (the five "Nth day of Advent"
    # rows of observance_name_review.tsv).
    "first_day_of_advent": "merged into advent_fast_day_1",
    "second_day_of_advent": "merged into advent_fast_day_2",
    "third_day_of_advent": "merged into advent_fast_day_3",
    "fourth_day_of_advent": "merged into advent_fast_day_4",
    "fifth_day_of_advent": "merged into advent_fast_day_5",
}


# The redirect grammar of a _RETIRED_IDS reason: "renamed to X" or "merged into X", the id
# first. Anything else is a retirement with no successor.
_REDIRECT = re.compile(r"^(?:renamed to|merged into) ([a-z0-9_]+)\b")


def redirects():
    """``{retired id: the live id it became}``, from every redirect in ``_RETIRED_IDS``.

    This is what the build writes to ``renamed_ids.json``. It is already resolved: a
    redirect never chains (tests/test_retired_ids.py), so one lookup reaches the current id.
    """
    return {old: m.group(1) for old, reason in sorted(_RETIRED_IDS.items())
            if (m := _REDIRECT.match(reason))}


# A "{ord} day of ..." label's first 4 words are almost always the same four filler
# words ("first/second/... day of") shared by a dozen unrelated fasts -- _STRIP_PREFIX
# does nothing for them since they don't start with an article/honorific. Slugging THAT
# span produced ids like "first_day_of_the_7", where the "_7" is only load-bearing
# because six other, unrelated fasts got there first; nothing in the id names which fast
# it actually is. Detected and handled specially: slug the FAST'S OWN name instead (a
# stopword filter, not a fixed word count, since "the bishop of" is exactly as
# uninformative here as "day of the" is above) and encode the ordinal as a number, the
# same shape "illuminator_fast_day_1" already uses by hand.
_ORD_DAY_OF_RE = re.compile(
    r"^(?P<ord>[A-Za-z]+) day of (?:the )?(?:Fast of )?(?P<rest>.+)$")
_ORDINAL_TO_N = {word: i + 1 for i, word in enumerate(_ORDINAL_WORDS)}
_SLUG_STOPWORDS = frozenset(
    "of the a an fast day bishop saint st sts holy".split())


def _slug(text, used):
    """A short id for an observance that has none yet. Only reached under ``--mint``.

    Collisions are resolved with a numeric suffix, which is exactly why this must never run
    for text that already has an id: the suffix depends on iteration order, so re-deriving
    the whole catalog would renumber every colliding entry the moment a new one sorted
    ahead of it. Stated ids are what make that impossible.
    """
    m = _ORD_DAY_OF_RE.match(text)
    n = _ORDINAL_TO_N.get(m.group("ord")) if m else None
    if m and n:
        rest = _NON_WORD.sub(" ", m.group("rest").lower()).split()
        words = [w for w in rest if w not in _SLUG_STOPWORDS]
        base = "_".join(words[:2] or ["observance"]) + f"_day_{n}"
    else:
        s = _STRIP_PREFIX.sub("", text.replace(_OBSERVANCE_SEP, " ").lower())
        base = "_".join(_NON_WORD.sub("_", s).strip("_").split("_")[:4]) or "observance"
    sid, k = base, 2
    while sid in used:
        sid, k = f"{base}_{k}", k + 1
    used.add(sid)
    return sid


def load_ground_truth():
    with open(GROUND_TRUTH_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def served_components(ground_truth):
    """Every distinct component the engine can emit as a single observance.

    Two origins, both enumerated rather than transcribed: the position/eve labels the
    engine composes per date (which the source may print less specifically -- see
    source_corrections.named_fast_label), and the COMPONENTS of every approved name.

    Components, not whole approved names: a correction may resolve one source string into
    several observances joined on _OBSERVANCE_SEP, because the Tonats'oyts packs several First
    Volume canons onto one line when the taregir leaves few days for them. Each half is a
    served observance and needs an id, including the halves the source never publishes
    alone -- which is precisely the case that reading only whole approved names misses.
    """
    texts = set()
    d, end = datetime.date(MIN_YEAR, 1, 1), datetime.date(MAX_YEAR, 12, 31)
    while d <= end:
        texts.update(label for label in (_position_label(d), _eve_label(d),
                                         fixed_date_label(d)) if label)
        d += datetime.timedelta(days=1)
    whole = {row["approved_en"] for row in ground_truth.values() if row.get("approved_en")}
    for approved in whole:
        parts = [p.strip() for p in approved.split(_OBSERVANCE_SEP) if p.strip()]
        if len(parts) > 1:
            # Only the halves a split PRODUCED. A whole approved name is already a row, and
            # that row states its id or states why it has none -- sweeping those back in
            # would remint ids for text that reaches nothing, which is what _RETIRED_IDS
            # exists to keep out.
            texts.update(part for part in parts if part not in whole)
    return texts


def declared_label_ids():
    """``{(kind, literal label text) -> the observance id DECLARED for it}``, for every
    position and eve label the engine composes in range.

    The third route by which a served component is registered, and the only one that
    survives a rename of a label whose engine literal has drifted from its ``source_en``.
    The first two match TEXT -- ``approved_en``, then the immutable ``source_en`` -- and a
    label composed in ``engine.py`` matches whichever of those its literal happens to
    equal. That is fine until a correction moves the literal (the Nativity fast's eve is
    ``"Eve of the Fast of Nativity"`` in ``_EVE_CIVIL`` and ``"Eve of Fast of Nativity"``
    in the source), because the row is then pinned: renaming ``approved_en`` leaves the
    literal matching neither, and the build reports a served, catalogued observance as
    unregistered. 52 of the 216 labels are pinned that way.

    Asks ``engine.generated_observance_id``, which states the id beside the rule that fires
    it. It does NOT infer through the readings index, as this used to: that index is the
    previous build's own output, so inferring through it resolved the new catalog against
    the old one -- a rename that dropped a label from the index dropped it again on every
    later rebuild, each build inheriting the last one's blind spot. See that function's
    docstring. Nothing here reads ``_compute_lectionary`` any more either, which is why
    this no longer needs the readings at all.

    Keyed by ``(kind, text)``, not by text alone: position labels and eve notes are
    separate namespaces everywhere else in this file (``occurrences_by_key``,
    ``id_for_literal_text``, both observance hashes), and collapsing them here let one kind
    silently win a text the other also uses.
    """
    out = {}
    d, end = datetime.date(MIN_YEAR, 1, 1), datetime.date(MAX_YEAR, 12, 31)
    while d <= end:
        for kind, label in (("position", _position_label(d)), ("eve", _eve_label(d))):
            if label and (kind, label) not in out:
                sid = generated_observance_id(d, kind)
                if sid:
                    out[(kind, label)] = sid
        d += datetime.timedelta(days=1)
    return out


def registration(ground_truth):
    """``text -> the id registering it``, or ``None`` -- the one place that question is asked.

    Both callers below (the coverage audit, which refuses to write, and ``--mint``, which
    hands out new ids) must agree exactly: a text the audit thinks is unregistered and mint
    thinks is registered blocks the build forever, and the reverse mints a duplicate id for
    an observance that already has one. They used to spell the predicate out separately.
    """
    approved_ids = {row["approved_en"]: row.get("id")
                    for row in ground_truth.values() if row.get("approved_en")}
    ids_by_source = {source: row.get("id")
                     for source, row in ground_truth.items() if row.get("id")}
    known = ({sid for sid in approved_ids.values() if sid}
             | {sid for sid in ids_by_source.values() if sid})

    # Flattened to text, because a served component arrives here as text alone -- the
    # caller has a name to register, not a date or a kind. Two kinds naming ONE text with
    # two different ids would make that flattening a coin toss, so it is refused rather
    # than resolved: an observance the build cannot name unambiguously must not be
    # registered by guess.
    generated_ids = {}
    for (kind, text), sid in declared_label_ids().items():
        if generated_ids.setdefault(text, sid) != sid:
            raise SystemExit(
                f"the position and eve rules both render {text!r} but declare different "
                f"observances ({generated_ids[text]} vs {sid}); one of the two declared "
                "ids is wrong -- the catalog was NOT written")

    def registered(text):
        # approved_en, then the immutable source_en, then the id the engine DECLARES for
        # this literal -- accepted only if some row states it, so a declared id whose row
        # the TSV has dropped refuses the build instead of registering an observance
        # nothing can reach.
        sid = approved_ids.get(text) or ids_by_source.get(text)
        if sid:
            return sid
        sid = generated_ids.get(text)
        return sid if sid in known else None

    return registered


def build_readings_index(ground_truth):
    """readings-hash -> catalog id, for every position/eve label whose readings uniquely
    identify it -- plus coordinate-hash -> catalog id for every label a stable calendar
    coordinate uniquely identifies (see the coordinate pass below).

    The readings half: the same text always carries the same readings, and those readings
    never recur under a different text. Checked within each label's DOMINANT ``Source`` tier,
    with two further refinements needed to make the correspondence hold in practice:

    - **Displacement by a fixed civil date.** A day inside the Fast of St. James the
      bishop of Nisibis can coincide with the Conception of the Holy Virgin (12 of 27
      years), which outranks it and replaces its readings wholesale (``Source`` flips
      ``validated-table`` -> ``validated-composite``); those years are excluded from the
      label's signature. This alone doesn't cover a coincidence that does NOT change
      ``Source`` -- e.g. "Eve of Great Lent" disagrees on 2 of 27 years because the
      Presentation of the Lord (a fixed civil date) happens to fall on it, but both stay
      ``validated-table``. A disagreeing occurrence is excluded there only when it is
      independently provable to belong elsewhere: its pre-overlay commemoration
      (``_compute_lectionary(d)["Liturgical Day"]``) must have exactly one reading set
      across ALL its own occurrences in that ``Source`` tier, on at least one date that does not also
      carry this label -- the second condition rules out a SELF-referential
      "commemoration" (a civil-year-unanimous table entry that already bakes this
      label's own text into its stored ``"feast"`` field, which would otherwise look
      tautologically stable). Neither mechanism lowers the bar: a label's remaining,
      unexplained occurrences must still agree exactly, which is why the
      Sunday-after-Nativity/Transfiguration/Assumption families stay excluded -- their
      own ``_position_label`` docstring admits their count is "not exact on every
      occurrence," and their disagreement has no competing observance to attribute it to.
    - **Cross-tier collisions.** Detected across every tier a label was ever served
      under, not just its dominant one -- a minority tier (a best-guess continuum filling
      in for an unvalidated date) can still reuse another label's reading pool.

    A second pass then indexes by calendar COORDINATE (``engine._position_coordinate`` /
    ``engine._eve_coordinate``: the family's own anchor key and day-offset, hashed by
    ``engine._observance_id_from_coordinate`` in a namespace that cannot collide with a
    readings-based hash). Every label with one stable coordinate that no other label
    shares gets an entry, whether or not the readings pass already covered it.

    That pass used to be reserved for labels with no readings to hash at all (the ferial
    days of the Fast of the Catechumens, a validated aliturgical day). Reserving it left
    93 label-days across 31 labels unresolvable -- days where a fixed civil feast outranks
    the day and takes its readings, so the readings hash misses while the engine goes on
    serving the label. The exclusions above keep those days from corrupting a label's
    readings SIGNATURE, which is right; what they cannot do is give the day an identity,
    and the coordinate can.

    The two routes are not interchangeable and ``engine._resolve_generated_text`` does not
    treat them as such -- readings are evidence, a coordinate is the labelling rule
    restating itself. ``_assert_routes_agree`` is what keeps the weaker one honest: where
    both resolve, they must name the same observance, or the build fails and writes
    nothing.

    ``kind`` ("position"/"eve") is folded into every hash, readings and coordinate alike,
    because the two can share a day by construction: Pentecost+21 is a Sunday every year,
    so "Third Sunday after Pentecost" and "Eve of Fast of St. Gregory the Illuminator"
    always carry identical readings AND sit on the identical coordinate.

    Loads ``_position_label``/``_eve_label`` with no ``readings`` argument (the literal
    calendar-rule text, matching how the catalog's ids were originally minted), then
    separately fetches each date's readings, ``Source``, and pre-overlay commemoration via
    ``_compute_lectionary``/``compute_armenian_lectionary``, since readings are resolved
    before any position/eve label is applied.
    """
    approved_ids = {row["approved_en"]: row.get("id")
                    for row in ground_truth.values() if row.get("approved_en")}
    # See audit()'s matching comment: falls back to the row's immutable source_en so an
    # already-renamed row still gets its id indexed here.
    ids_by_source = {source: row.get("id")
                     for source, row in ground_truth.items() if row.get("id")}

    # (kind, literal text) -> the id the ENGINE declares for it. BOTH kinds declare one --
    # an eve inside its family tuple, a position family in engine._POSITION_IDS -- and this
    # is the only route that survives a rename: the two text routes below both compare the
    # literal against a column a rename is free to move, and when they miss, the label
    # loses its index entry, so the runtime stops resolving it and serves the literal
    # beside the renamed stored component -- the same observance twice.
    #
    # This was eve-only, and positions paid for it: renaming a pinned position label left
    # the build SUCCEEDING while silently dropping that label from the rebuilt index (both
    # its readings and its coordinate entry), because registration() was still finding it
    # in the previous build's index. The next rebuild, reading the index this one wrote,
    # then failed outright. Symmetric here, so neither kind can lose its entry that way.
    #
    # Deliberately the DECLARED id, not engine._resolve_generated_id's full precedence:
    # this function BUILDS the readings index, so inferring through the shipped one would
    # key the new index off the old.
    declared_ids = {}

    def id_for_literal_text(text, kind=None):
        return (declared_ids.get((kind, text))
                or approved_ids.get(text) or ids_by_source.get(text))

    # (kind, text) -> {Source tier: [(readings, pre-overlay commemoration), ...]}, so the
    # dominant tier can be picked per label before the stability checks run. See the
    # docstring for why "kind" is part of the key.
    #
    # commemoration_readings is built from EVERY date, not just labeled ones: it is what
    # lets a disagreeing occurrence be checked against an independently, globally stable
    # competing commemoration.
    occurrences_by_key = {}
    coordinates_by_key = {}                  # (kind, text) -> {coordinate, ...}
    keys_by_coordinate = {}                  # (kind, coordinate) -> {(kind, text), ...}
    occurrence_coordinate = {}               # (kind, text, date) -> coordinate
    commemoration_readings = {}
    commemoration_dates = {}
    d, end = datetime.date(MIN_YEAR, 1, 1), datetime.date(MAX_YEAR, 12, 31)
    while d <= end:
        base = _compute_lectionary(d)
        readings = tuple(base["ReadingsList"])         # unaffected by any overlay
        commem = base["Liturgical Day"]
        # Per Source tier, like the label's own occurrences below: the Presentation of
        # the Lord has one reading set wherever the validated table serves it, and a
        # longer one on the Barekendan Sundays an inferred rule serves (engine IR-7).
        commemoration_readings.setdefault((commem, base["Source"]), set()).add(readings)
        commemoration_dates.setdefault((commem, base["Source"]), set()).add(d)
        for kind, label, coordinate in (
                ("position", _position_label(d), _position_coordinate(d)),
                ("eve", _eve_label(d), _eve_coordinate(d))):
            if label:
                declared = generated_observance_id(d, kind)
                if declared:
                    declared_ids[(kind, label)] = declared
            if label and id_for_literal_text(label, kind):
                by_tier = occurrences_by_key.setdefault((kind, label), {})
                by_tier.setdefault(base["Source"], []).append((readings, commem, d))
                coordinates_by_key.setdefault((kind, label), set()).add(coordinate)
                keys_by_coordinate.setdefault((kind, coordinate), set()).add((kind, label))
                occurrence_coordinate[(kind, label, d)] = coordinate
        d += datetime.timedelta(days=1)

    # Every tier, not just each key's dominant one -- see the docstring's cross-tier note.
    keys_by_readings = {}
    for key, by_tier in occurrences_by_key.items():
        kind, _text = key
        for occurrences in by_tier.values():
            for r, _commem, _d in occurrences:
                keys_by_readings.setdefault((kind, r), set()).add(key)

    readings_by_key = {}
    for key, by_tier in occurrences_by_key.items():
        dominant_tier = max(by_tier, key=lambda tier: len(by_tier[tier]))
        occurrences = by_tier[dominant_tier]
        readings_set = {r for r, _commem, _d in occurrences}
        if len(readings_set) != 1:
            # Explain away a disagreeing occurrence only per the docstring's two
            # conditions: independently stable, and attested outside this label's own
            # dates (which also rules out a self-referential "commemoration").
            these_dates = {d for _r, _commem, d in occurrences}
            unexplained = {
                r for r, commem, _d in occurrences
                if commemoration_readings.get((commem, dominant_tier)) != {r}
                or not (commemoration_dates.get((commem, dominant_tier), set())
                        - these_dates)
            }
            if unexplained:
                readings_set = unexplained
        readings_by_key[key] = readings_set

    index = {}
    for (kind, text), readings_set in readings_by_key.items():
        if len(readings_set) != 1:
            continue                              # not offset-determined; leave unresolvable
        (readings,) = readings_set
        if not readings:
            continue                              # aliturgical: the coordinate pass has it
        if len(keys_by_readings[(kind, readings)]) != 1:
            continue                              # those readings also carry another text
        index[_observance_id_from_readings(list(readings), kind)] = id_for_literal_text(
            text, kind)

    # Coordinate pass. Every label with one stable coordinate that no other label shares
    # gets an entry, not only the aliturgical ones -- see the docstring.
    coordinate_ids = {}
    for key, coords in coordinates_by_key.items():
        kind, text = key
        if len(coords) != 1 or None in coords:
            continue                          # not a single stable calendar coordinate
        (coordinate,) = coords
        if len(keys_by_coordinate[(kind, coordinate)]) != 1:
            continue                          # another label sits on the same coordinate
        akey, offset = coordinate
        coordinate_ids[_observance_id_from_coordinate(akey, offset, kind)] = (
            id_for_literal_text(text, kind))

    _assert_routes_agree(index, coordinate_ids, occurrences_by_key, occurrence_coordinate,
                         id_for_literal_text)
    index.update(coordinate_ids)
    return index


def _assert_routes_agree(readings_ids, coordinate_ids, occurrences_by_key,
                         occurrence_coordinate, id_for_literal_text):
    """Fail the build if any two routes would name different observances.

    THREE routes answer "which observance is this label", and each is a different kind of
    authority: ``expected`` is what the label is DECLARED to be (engine._POSITION_IDS, the
    eve family tuples) or, failing that, what its text says; the readings route is
    per-occurrence evidence produced independently of the labelling rule; the coordinate
    route is that rule restated (see ``engine._resolve_generated_text``). Wherever two of
    them resolve, they are independent authorities answering one question and must answer
    it the same way. They do, on every one of the ~4,300 label-days in range.

    All three are compared, not just the two inferences. A declaration that contradicts the
    evidence is exactly the case nothing downstream can catch: the index would be written
    keyed to one observance while the runtime -- which takes the declared id first -- serves
    another, and both are plausible names with neither marked. That is worth stopping the
    build for, so it does.

    Bounded by MIN_YEAR/MAX_YEAR, since that is what the sweep above walked.
    """
    conflicts = []
    for (kind, text), by_tier in occurrences_by_key.items():
        expected = id_for_literal_text(text, kind)
        for occurrences in by_tier.values():
            for readings, _commem, d in occurrences:
                coordinate = occurrence_coordinate.get((kind, text, d))
                if coordinate is None:
                    continue
                akey, offset = coordinate
                via_coordinate = coordinate_ids.get(
                    _observance_id_from_coordinate(akey, offset, kind))
                via_readings = readings_ids.get(
                    _observance_id_from_readings(list(readings), kind)) if readings else None
                if via_coordinate and via_readings and via_coordinate != via_readings:
                    conflicts.append(
                        f"{d} {kind} {text!r}: readings -> {via_readings}, "
                        f"coordinate -> {via_coordinate} (expected {expected})")
                for route, got in (("readings", via_readings),
                                   ("coordinate", via_coordinate)):
                    if expected and got and got != expected:
                        conflicts.append(
                            f"{d} {kind} {text!r}: {route} -> {got}, but the label is "
                            f"registered as {expected}")
    if conflicts:
        raise SystemExit(
            f"the routes naming an observance disagree on {len(conflicts)} occurrence(s); "
            "the index was NOT written:\n  "
            + "\n  ".join(conflicts[:20]))


def build_catalog(ground_truth):
    """``(catalog, problems)`` -- the projection, and every invariant it violates.

    One entry per OBSERVANCE, not per display string. A commemoration the source spells
    several ways is one entry per CANON: the Tonats'oyts packs several First Volume canons
    onto one line when the taregir leaves few days for them, and the row approves the
    _OBSERVANCE_SEP-joined split, so each canon resolves to its own id and the join gets none.
    """
    catalog, problems = {}, []
    by_id, by_en = {}, {}

    def names_of(row):
        en, hy = row.get("approved_en"), row.get("approved_hy")
        return en, hy

    # Primaries first: a variant cannot be attached before its observance exists.
    for source, row in sorted(ground_truth.items()):
        sid = row.get("id")
        if not sid:
            continue
        en, hy = names_of(row)
        if not en:
            problems.append(f"{sid}: has an id but no approved English")
            continue
        if not hy:
            problems.append(f"{sid}: no Armenian for {en!r} -- fill approved_hy "
                            f"in {os.path.basename(REVIEW_PATH)}, with a note")
            continue
        if sid in by_id:
            # Several raw source spellings can correct to one approved name ("Hermogenes"
            # / "Hermongenes"), and they are the same observance, so they share its id.
            # Sharing an id under DIFFERENT names is the real error: it means the id no
            # longer picks out one observance.
            if catalog[sid]["en"] != en:
                problems.append(
                    f"{sid}: assigned to two different observances "
                    f"({catalog[sid]['en']!r} and {en!r})")
            continue
        if en in by_en:
            problems.append(
                f"{sid} and {by_en[en]} share the English {en!r}; one display string "
                "cannot identify two observances")
            continue
        if _OBSERVANCE_SEP in en:
            problems.append(f"{sid}: {en!r} is a whole day, not one component -- an id "
                            "belongs on each half, not on the join")
            continue
        by_id[sid], by_en[en] = source, sid
        catalog[sid] = {
            "en": en, "hy": hy.replace(_OBSERVANCE_SEP, _INTERNAL_SEP),
            "is_fast": row.get("is_fast", "").strip().lower() == "x",
            "is_comm": row.get("is_comm", "").strip().lower() == "x",
        }

    return catalog, problems


def audit(catalog, ground_truth):
    """Coverage against what the engine actually serves, and against what has shipped."""
    findings = []
    registered = registration(ground_truth)
    served = served_components(ground_truth)

    unregistered = sorted(t for t in served if not registered(t))
    if unregistered:
        findings.append(
            f"{len(unregistered)} component(s) the engine serves have no id: "
            + ", ".join(repr(t) for t in unregistered[:5])
            + "\n  Add the row to observance_name_review.tsv (dev/observance_name_review.py) and "
              "rerun with --mint.")

    if os.path.exists(CATALOG_PATH):
        with open(CATALOG_PATH, encoding="utf-8") as fh:
            dropped = sorted(set(json.load(fh)) - set(catalog) - set(_RETIRED_IDS))
        if dropped:
            findings.append(
                f"{len(dropped)} published id(s) would be dropped: "
                + ", ".join(dropped[:5])
                + "\n  A shipped id keeps meaning the same observance until a major "
                  "release retires it; a consumer keying stored data on it cannot notice "
                  "it vanished. Restore the row's id, or retire it explicitly in "
                  "_RETIRED_IDS with the reason (\"renamed to X\" puts it in the shipped "
                  "renamed_ids.json).")
        revived = sorted(set(catalog) & set(_RETIRED_IDS))
        if revived:
            findings.append(
                f"{len(revived)} retired id(s) are in use again: " + ", ".join(revived)
                + "\n  Reusing a retired id points a consumer's stored key at whatever "
                  "took its place. Drop it from _RETIRED_IDS only if it is the SAME "
                  "observance coming back.")
    return findings


def mint(ground_truth):
    """Assign ids to served components that have none, writing them back to the TSV.

    Every minted id must land on a row. ``new`` is keyed by the text the ENGINE serves,
    while a row is found by ``approved_en`` or by the immutable ``source_en``; where a
    served text matches neither, there is no row to carry the id and minting cannot finish
    the job. That used to pass silently -- the write-back matched on ``approved_en`` alone,
    so a served literal that no row spelled that way was reported as minted and written
    while the file was left untouched, and re-running only repeated the no-op. It raises
    now: the missing row is the actual next step, and dev/observance_name_review.py is what
    creates it (CLAUDE.md's rebuild order puts it first for exactly this reason).
    """
    approved_ids = {row["approved_en"]: row.get("id")
                    for row in ground_truth.values() if row.get("approved_en")}
    # The SAME predicate audit() refuses on -- see registration(). A renamed
    # engine-composed label must not be minted a second id here: it already has one, and
    # audit() can see that it does.
    registered = registration(ground_truth)
    # Every id _slug must not collide with: the ones rows state (under EITHER column -- a
    # row with no approved_en still owns its id) and the ones that have been retired. A
    # retired id is the dangerous half: reusing it points a consumer's stored key at a
    # different observance, and audit() only notices on the NEXT run, once this function
    # has already written it to the TSV.
    used = ({sid for sid in approved_ids.values() if sid}
            | {row["id"] for row in ground_truth.values() if row.get("id")}
            | set(_RETIRED_IDS))
    new = {text: _slug(text, used)
           for text in sorted(served_components(ground_truth))
           if not registered(text)}
    if not new:
        return {}

    with open(REVIEW_PATH, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        fields, rows = reader.fieldnames, list(reader)
    placed = set()
    for row in rows:
        if row["id"]:
            continue
        # approved_en first, then the immutable source_en -- the same two text routes
        # registration() reads, so mint writes an id exactly where audit() will look for it.
        text = next((t for t in (row["approved_en"], row["source_en"]) if t in new), None)
        if text is not None:
            row["id"] = new[text]
            placed.add(text)

    homeless = sorted(set(new) - placed)
    if homeless:
        raise SystemExit(
            f"{len(homeless)} served component(s) have no row to carry an id: "
            + ", ".join(repr(t) for t in homeless[:5])
            + "\n  Nothing was written. Run dev/observance_name_review.py first -- it adds the "
              "row (and its approved_en) that this id belongs on, which is why CLAUDE.md's "
              "rebuild order puts it ahead of this script.")

    with open(REVIEW_PATH, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, delimiter="\t",
                           lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)
    return new


def main():
    ground_truth = load_ground_truth()

    if "--mint" in sys.argv:
        minted = mint(ground_truth)
        for text, sid in sorted(minted.items()):
            print(f"minted {sid} for {text!r}")
        if minted:
            print(f"{len(minted)} id(s) written to {REVIEW_PATH}; "
                  "rerun dev/build_ground_truth.py to carry them through.")
            return 1

    catalog, problems = build_catalog(ground_truth)
    findings = problems + audit(catalog, ground_truth)
    if findings:
        print("catalog NOT written:")
        for f in findings:
            print(f"  - {f}")
        return 1

    with open(CATALOG_PATH, "w", encoding="utf-8") as fh:
        json.dump(catalog, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {len(catalog)} observances to {CATALOG_PATH}")

    renamed = redirects()
    with open(RENAMED_IDS_PATH, "w", encoding="utf-8") as fh:
        json.dump(renamed, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {len(renamed)} old -> new id(s) to {RENAMED_IDS_PATH}")

    readings_index = build_readings_index(ground_truth)
    with open(READINGS_INDEX_PATH, "w", encoding="utf-8") as fh:
        json.dump(readings_index, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    # "resolvable", not "readings-keyed": the file holds readings hashes and coordinate
    # hashes in one namespace-prefixed keyspace (see build_readings_index).
    print(f"wrote {len(readings_index)} resolvable id(s) to {READINGS_INDEX_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
