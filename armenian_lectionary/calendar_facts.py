"""The date-level facts of a day, read from its observance ids: the tables behind
``Calendar``.

Each table is keyed on the stable id of an observance (``observance_catalog.json``), never
on its name. A name is corrected data: between 1.3.0 and 3.0.0 most of them changed
("Saints" became "Sts.", "Vardan" became "Vartan"), and a rule that matched their words
lost facts without an error. An id moves only in a major release, which ships its map
(``renamed_ids.json``), and a test fails on a stale one here.

The tables state facts, not precedence: one day can be Marian, dominical and a memorial at
once, and which of them governs a service is the caller's decision. The definition of each
fact, its authority and what is still open are in ``docs/calendar-characteristics.md``.

The date arithmetic (the weekday, the fast windows, Easter's fifty days) is in
``engine.py``, which owns the anchors.
"""
from __future__ import annotations

import datetime
from typing import Iterable

# Broad classes of saint, in the order they are served.
SAINT_CLASS_ORDER = (
    "archangel", "apostle", "prophet", "forefather", "martyr", "hierarch", "vartapet",
    "monastic", "virgin", "king", "illuminator", "hripsimian",
)

# Every observance that makes its day a saints' day, with the classes its canon carries.
# ``()`` says no class is established: a caller uses its general saints' branch.
#
# PROVISIONAL. The classes restate what the observance's English title says, as this table
# was seeded from title patterns; they are not yet a liturgical review of each canon.
# ``archangel``, ``forefather`` and ``king`` follow the Ժամագիրք (Etchmiadzin, 2016), which
# gives each its own Midday Alleluia (pp. 359-361). The kings are the four its litany names
# (p. 491): Abgar, Constantine, Tiridates and Theodosius. David has a proper of his own there,
# with James, and is not one of them.
SAINT_CLASSES = {
    "150_fathers_constantinople": (),
    "200_fathers_ephesus": (),
    "318_fathers_nicea": (),
    "abgar_the_witness_and_king": ("martyr", "king"),
    "abraham_and_khoren_moneyless": (),
    "abraham_and_khoren_moneyless_with_asdvadzadour": ("martyr",),
    "adrian_and_his_wife": ("martyr",),
    "akepsimas_the_bishop_joseph": ("martyr", "hierarch"),
    "anastasius_the_priest_varus": ("martyr",),
    "andrew_the_general_and_martyrs": ("martyr",),
    "apostle_thomas": ("apostle",),
    "apostles_ananias_matthias_barnabas": ("apostle",),
    "apostles_andrew_and_philip": ("apostle",),
    "apostles_james_and_simon": ("apostle",),
    "apostles_thaddeus_and_bartholomew": ("apostle",),
    "apostles_thomas_james_simon": ("apostle",),
    "archangels_gabriel_and_michael": ("archangel",),
    "aret_and_his_companions": ("martyr",),
    "asdvadzadour_the_martyr": ("martyr",),
    "athenogenes_the_bishop_disciples_martyrs": ("apostle", "martyr", "hierarch"),
    "atom": ("martyr",),
    "basil_gregory_sylvester_ephrem": ("hierarch",),
    "beheading_of_st_john": (),
    "callistratus_and_his_companions": ("martyr",),
    "children_of_bethlehem": ("martyr",),
    "clement_and_pancratius": ("hierarch",),
    "constantine_and_helen": ("king",),
    "cornelius_the_centurion_simeon": ("martyr", "hierarch"),
    "cyprian_martyrs_and_virgins": ("martyr", "hierarch", "virgin"),
    "cyricus_and_his_mother": ("martyr",),
    "cyril_of_jerusalem_cyril_and_anna": ("hierarch",),
    "david_of_dvin_and_martyrs": ("martyr",),
    "david_the_prophet_king": ("apostle", "prophet"),
    "demetrius_the_martyr_and_basiliscus": ("martyr",),
    "dionysius_the_areopagite_and_apostles": ("apostle",),
    "discovery_of_relics_of_st_grigoris": ("hierarch", "monastic"),
    "elisha_the_prophet": ("prophet",),
    "epiphanius_bishop_of_cyprus": ("apostle", "hierarch"),
    "eugenia_the_virgin_and_family": ("virgin",),
    "eugenius_macarius_valerius_candidus": ("martyr",),
    "eustachius_his_wife_theopista": ("virgin",),
    "eustratius_auxentius_eugenius_orestes": ("martyr",),
    "evangelists_matthew_mark_luke": ("apostle",),
    "fathers_athanasius_and_cyril": ("hierarch",),
    "fathers_of_egypt_paul": ("monastic",),
    "feast_of_all_saints": (),
    "feast_of_st_gregory_relics": (),
    "feast_of_the_birth_of_st_john_the_forerunner": (),
    "forefathers_adam_abel_seth": ("forefather",),
    "forty_martyrs_of_sebastia": ("martyr",),
    "gayane_and_her_companions": ("virgin",),
    "gennaro_the_bishop_and_mercurius": ("hierarch",),
    "gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles": ("hierarch",),
    "george_the_warrior_adauctus": (),
    "ghevond": ("martyr",),
    "gordius_polyeuctus_and_grigoris": (),
    "gregory_and_nicholas_wonderworkers": ("hierarch",),
    "gregory_the_illuminator_coming_out_of_pit": ("illuminator",),
    "gregory_the_illuminator_descent": ("illuminator",),
    # His sons and grandsons, not Gregory himself. Whether ``illuminator`` extends to his
    # family is undecided, so no class is claimed.
    "gregory_the_illuminator_sons_and_grandsons": (),
    "gregory_the_theologian": ("vartapet",),
    "gregory_the_wonderworker": ("hierarch",),
    "gurias_samonas_and_habibus": ("martyr", "monastic"),
    "hakovik_and_themistocles": (),
    "hermit_st_anton": ("monastic",),
    "hermit_sts_tryphon_barsauma": ("monastic",),
    "hipparchus_and_companions_with_severianus_and_babylas": ("apostle", "martyr"),
    "hipparchus_and_his_companions": ("martyr",),
    "hripsime_and_her_companions": ("martyr", "virgin", "hripsimian"),
    "isaiah_the_prophet": ("prophet",),
    "james_and_john": ("apostle",),
    "james_of_nisibis_marouke": ("hierarch", "monastic"),
    "jeremiah_the_prophet": ("prophet",),
    "joachim_and_anna_parents": (),
    "john_chrysostom": ("hierarch",),
    "john_the_forerunner_baptist": ("hierarch",),
    "john_the_forerunner_baptist_and_job_the_righteous": (),
    "john_the_patriarch_of_jerusalem": ("hierarch", "vartapet"),
    "longinus_the_centurion_joseph": (),
    "lucian_the_priest_tarachus": ("apostle",),
    "maccabees_eleazar_the_priest": (),
    "mamas_philectimon_and_simeon": (),
    "mark_the_bishop_pionius": ("martyr", "hierarch"),
    "martyrs_antoninus_theophilus_anicetus": ("martyr",),
    "meletius_bishop_of_antioch": ("martyr", "hierarch"),
    "menas_hermogenes_eugraphus_and_poor_men": (),
    "metrophanes_alexander_and_paul": ("martyr", "hierarch"),
    "nerses_the_great_patriarch": ("hierarch",),
    "nicholas_wonderworker_the_bishop": ("hierarch",),
    "pantaleimon_the_physician_hermolaus": ("virgin",),
    "patriarchs_barlaam_anthimus_irenaeus": ("hierarch",),
    "patriarchs_ignatius_the_bishop": ("hierarch",),
    "patriarchs_ignatius_the_bishop_and_companions": ("martyr", "hierarch"),
    "peter_and_paul_apostles": ("apostle",),
    "peter_the_patriarch_blaise": ("hierarch",),
    "phocas_and_irenaeus": ("apostle", "hierarch"),
    "princes_sahak_and_joseph": ("martyr",),
    "prophet_daniel_and_companions": ("prophet",),
    "prophets_ezekiel_ezra_zachariah": ("prophet",),
    "remembrance_of_prophet_elijah": ("prophet",),
    "remembrance_of_the_prophet_jonah": ("prophet",),
    "sahak_i_the_parthian": ("hierarch",),
    "saintly_princes_sahak_and_hamazasp": ("martyr",),
    "sarkis": ("martyr",),
    "seventy_two_holy_disciples": ("apostle",),
    "severianus_of_sebastia_babylas_disciples": ("apostle",),
    "sophia_and_her_three_daughters": (),
    "stephen_bishop_of_rome": ("hierarch",),
    "stephen_of_oulnia_and_martyrs": ("martyr",),
    "stephen_the_proto_deacon": ("martyr",),
    "sukiasian": ("martyr",),
    "thaddeus_and_sandoukht": ("apostle", "virgin"),
    "theodore_the_general": (),
    "theodoret_the_priest_of_antioch": ("martyr",),
    "theodosius_and_the_children": ("king",),
    "theodotus_of_galatia": ("martyr", "virgin"),
    "theopemptus_the_bishop_of_nicomedia": ("martyr", "hierarch"),
    "tiridates_trdat_the_king": ("king",),
    "translators_mesrop_yeghishe_moses": ("vartapet",),
    "translators_sahak_and_mesrop": ("vartapet",),
    "twelve_apostles_and_paul": ("apostle",),
    "twelve_holy_doctors_of_church": ("hierarch", "vartapet"),
    "twelve_prophets_hosea_amos": ("prophet",),
    "vahan_of_goghtn": (),
    "vartan_the_general": ("martyr",),
    "virgins_febronia_mariana_and_shoushan": ("virgin",),
    "virgins_indes_and_domna": ("martyr", "virgin"),
    "virgins_juliana_and_basilla": ("virgin",),
    "virgins_juliana_and_basilla_with_abraham_and_khoren": ("martyr", "virgin"),
    "virgins_juliana_and_basilla_with_indes_domna_and_clericus": ("martyr", "virgin"),
    "virgins_nune_and_mane": ("virgin",),
    "virgins_thecla_barbara_and_pelagia": ("virgin",),
    "voskian": ("martyr",),
    "zechariah_the_prophet": ("prophet",),
}

CROSS_FEASTS = frozenset((
    "appearance_of_the_holy_cross",
    "discovery_of_the_holy_cross",
    "exaltation_of_the_holy_cross",
    "feast_of_the_holy_cross",
    "feast_of_the_holy_cross_of_varag",
))

# The feasts of the Mother of God, with the Assumption's nine days and its second Sunday.
# A Sunday only counted from the Assumption, or a fast named for it, is not one.
MARIAN_FEASTS = frozenset((
    "annunciation_to_the_virgin",
    "assumption_of_the_holy",
    "discovery_of_the_belt",
    "feast_of_the_birth_of_st_mary",
    "feast_of_the_conception_of_st_mary",
    "feast_of_the_discovery_of_st_mary_box",
    "fifth_day_of_assumption",
    "fourth_day_of_assumption",
    "ninth_day_of_assumption",
    "presentation_of_the_holy_mother",
    "second_day_of_assumption",
    "second_sunday_of_the_assumption",
    "seventh_day_of_assumption",
    "sixth_day_of_assumption",
    "third_day_of_assumption",
))

# Vardanants is here because the Օրացոյց prints «Յիշատակ մեռելոց եւ տօն ազգային» on it.
MEMORIALS = frozenset((
    "remembrance_of_the_dead",
    "vartan_the_general",
))

# Dominical days that are neither a Sunday, a feast above, nor one of Easter's fifty days.
# The feasts are those the Mother See's Ժամագիրք (Etchmiadzin, 2016, pp. 5-6) names as
# տէրունի. Monday to Friday after Pentecost are left out: it counts them as the Fast of
# Elijah. PROVISIONAL for the days it does not name: the octave and eve of the Nativity, the
# Saturday after Pentecost, the days after the Transfiguration, and Eastertide's weekdays
# (docs/sources/calendar-witnesses.md, section 3).
DOMINICAL_OBSERVANCES = frozenset((
    "ascension_of_our_lord",
    "eighth_day_of_nativity",
    "eve_of_the_nativity",
    "eve_of_the_resurrection",
    "feast_of_holy_church_and_forefeast_of_holy_cross",
    "feast_of_naming_of_our_lord",
    "feast_of_shoghagat_of_etchmiadzin",
    "feast_of_the_holy_church",
    "fifth_day_of_nativity",
    "fourth_day_of_nativity",
    "last_supper",
    "nativity_and_theophany",
    "passion_crucifixion_burial",
    "pentecost",
    "presentation_of_our_lord",
    "remembrance_of_the_old_ark",
    "resurrection_of_our_lord",
    "second_day_of_nativity",
    "second_day_of_transfiguration",
    "seventh_day_of_nativity",
    "seventh_day_of_pentecost",
    "sixth_day_of_nativity",
    "third_day_of_nativity",
    "third_day_of_transfiguration",
    "transfiguration_of_our_lord",
))

# The weekly fast, and the Friday after the Ascension on which it resumes. The engine
# serves these ids only where the fast stands (inferred rule IR-25).
WEEKLY_FASTS = frozenset(("wednesday_fast", "friday_fast", "beginning_of_the_fast"))

# April 24 is a feast of martyrs from 2016, the first Etchmiadzin Օրացոյց after the
# canonization to print «Յիշատակ սրբոց նահատակաց մերոց»; the 2013-2015 editions print a
# remembrance only. The id is the same in both.
GENOCIDE_REMEMBRANCE = "remembrance_of_the_armenian_genocide"
GENOCIDE_MARTYRS_FROM_YEAR = 2016


def saint_classes(ids: Iterable[str], target_date: datetime.date):
    """The saint classes of a day, or ``None`` if none of ``ids`` is a saints' observance.

    ``[]`` and ``None`` differ: ``[]`` is a saints' day with no class established.
    """
    found = [SAINT_CLASSES[i] for i in ids if i in SAINT_CLASSES]
    if (GENOCIDE_REMEMBRANCE in ids
            and target_date.year >= GENOCIDE_MARTYRS_FROM_YEAR):
        found.append(("martyr",))
    if not found:
        return None
    return [name for name in SAINT_CLASS_ORDER if any(name in f for f in found)]
