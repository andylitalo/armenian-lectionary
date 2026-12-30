"""Which service each reading is read in, from the printed Տօնացոյց's rubrics (#80).

``docs/sources/reading-services.tsv`` is the register: one row per printed reading with its
service, part and hour, and the rubric line that says so. ``docs/sources/service-catalog.tsv``
names the ids. ``armenian_lectionary/data/reading_services.json`` and
``service_catalog.json`` are their projections (``python -m dev.print_pass.services``), and
``armenian_lectionary.reading_services`` reads them for the engine's ``Services``.

``TestTheRegister`` needs nothing. ``TestTheRegisterIsTheDraft`` needs grabar-ocr's
``book.bookwide.txt`` and skips without it. ``TestEveryServedReading`` sweeps the engine over
1924-2532 once (about 60 s of CPU, spread over the machine's cores) and checks every printed
reading on each of its own printed day's kinds of day (``dev/print_pass/own_days.py``), and
each printed day on every date that carries its anchor id (a day replaced whole by another
day's proper is listed in ``WHOLE_DAY_REPLACED`` with its rule), and
``TestTheServicesShape`` reuses that sweep. ``TestTheEngineServesThem`` checks ``Services``
on single days.
"""
import csv
import datetime
import functools
import json
import os
import re
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.reading_services import (  # noqa: E402
    READING_SERVICES_PATH, SERVICE_CATALOG_PATH, ReadingServices, load_catalog)
from dev.print_pass import __main__ as cli  # noqa: E402
from dev.print_pass import names, own_days, services, text  # noqa: E402

# Readings a day serves with no service: services.DECLINED's and nothing else, on at most
# this many days of 1924-2532: none since IR-17 reads Palm Sunday's John 12.44-50 at the
# Opening of the Doors. The last, null group stays in the schema (forward compatibility).
NULL_DAYS_CAP = 0
INFERRED_RULES = os.path.join(cli.REPO, "docs", "sources", "inferred-rules.md")
# The readings of an open part IR-15 keeps that part's, not the Andastan's: before the last
# psalm before the signing of the fields (Palm Sunday's evening and Easter morning
# processions, Easter evening's requiem, which no «Հոգւոց» closes), or with no psalm after
# the procession opens (the evenings of Pentecost and the Transfiguration). Easter evening's
# procession Gospel, p484.062-063, is not one: the requiem (p484.065) ends it by the print.
IR15_PARTS = {
    "p484.066-067",
    "p472.018-019", "p472.022", "p472.025-026", "p472.029",
    "p483.028", "p483.030", "p483.036-037", "p483.040-041", "p483.043-044", "p483.047-048",
    "p504.016-017", "p504.019-020", "p504.022",
    "p515.058-059", "p515.061",
}
# Register rows not served on some of their own kinds of day (TestEveryServedReading,
# dev/print_pass/own_days.py): row (its line; a re-read row, "<rubric line> of <line read
# again>") -> (dates in 1924-2532 on which it is not served, how: "not served", or
# "dropped" where pair_day places it and a rule then drops it, status, why). Each kind of
# day is checked against every row of the printed days it reads; another date that reads
# the row does not count. John 21.1-14 (p486.045) was served on the 20 Easter+6 days that
# fall on April 7 and on none of the other 589, and a guard over all days together passed
# it. A printed day no kind of day pairs with (it prints the same rows as another day) is
# checked through its twin. A status is DECIDED (an inferred rule or a print rubric) or
# KNOWN_OPEN (with its issue). A new gap goes here only on a decision, never to make the
# build pass.
DECIDED, KNOWN_OPEN = "decided", "known, open"
_IR16_REREAD = ("the Annunciation's seven read again at Midday («Սաղմոս եւ Գիրք եւ Աւետարան՝ "
                "առաւօտեանն է», p487.006), not read where Apr 7 falls on Palm Sunday, Great "
                "Thursday to Saturday or Easter (91 dates; inferred rule IR-16, "
                "services.IR16_MIDDAY_DROPPED) or in the Fifty Days (267 dates; the print, "
                "«Իսկ ՚ի ճաշուն եւ յերեկոյին ... յարութեան են», p487.037-038, "
                "services.FIFTY_DAYS)")
NOT_SERVED_ON_ITS_DAY = {
    "p466.054-055": (24, "not served", DECIDED,
                     "Matthew 6.22-7.27, the Bun Barekendan's morning Gospel, not read when "
                     "the Presentation falls on it: the canon's morning office reads the "
                     "evening's Book and Gospel (p463.051-053). Inferred rule IR-7; "
                     "unresolved-conflicts.md section 12, decided 2026-12-22"),
    "p467.064-065": (17, "not served", DECIDED,
                     "Luke 4.42-5.11, the Second Sunday of Lent's morning Gospel, not read "
                     "when the Presentation falls on it, as p466.054-055. Inferred rule "
                     "IR-10; unresolved-conflicts.md sections 1 and 12, decided 2026-12-22"),
    "p475.027": (609, "not served", DECIDED,
                 "Jonah 2.3-10, the Prayer of Jonah said in the Great Thursday penitents' "
                 "order: a canticle, not a reading the engine serves (serve.UNREGISTERED; "
                 "docs/sources/tonatsooyts-reading-services.md#forward-compatibility)"),
}
NOT_SERVED_ON_ITS_DAY.update({
    f"p487.006 of {line}": (358, "dropped", DECIDED, _IR16_REREAD)
    for line in ("p486.073-074", "p486.075-076", "p486.077-078", "p486.079",
                 "p486.080-081", "p486.082-083", "p486.085")})

# Printed days replaced whole on some of their own dates (TestEveryServedReading,
# own_days.displaced): printed day -> (dates in 1924-2532 that carry its anchor and read
# none of its rows, {what is read there instead: its printed days joined by "+", dates},
# status, why). A day's anchor is the observance id all its own kinds of day carry that
# is on the fewest dates (own_days.anchors), so no id is written here, and why names the
# precedence rule that replaces the day and where it is documented. Andrew the General and
# his companions (p527.007) were replaced on 26 Mondays by Eugenius's set (IR-2), and the
# guard of each row on its own kinds of day could not see it: no kind on those dates pairs
# with his printed day. A new entry or a changed count goes here only on a decision, never
# to make the build pass.
_IR2 = "inferred rule IR-2 (docs/sources/inferred-rules.md#ir-2)"
_IR12_PRESENTATION = ("the Presentation on a weekday of Lent is read alone (p463.010): "
                      "inferred rule IR-12 (docs/sources/inferred-rules.md#ir-12); "
                      "unresolved-conflicts.md section 4")
_IR12_ANNUNCIATION = ("the Annunciation on a weekday of Lent is read alone (p486.055): "
                      "inferred rule IR-12 (docs/sources/inferred-rules.md#ir-12); "
                      "unresolved-conflicts.md section 6")
_BAREKENDAN = ("a Barekendan Sunday, or the last Sunday before a fast, reads that day's own "
               "proper, whatever its number (docs/verification/oratsoyts.md section 5.2)")
WHOLE_DAY_REPLACED = {
    "p461.048": (22, {"p461.032+p461.084": 22}, DECIDED,
                 "Vahan of Goghtn, named after Cyricus and Julitta on the three-canon day "
                 "(p588.039-042): Cyricus's set, then Gordius's (inferred rule IR-24, the "
                 "three-canon days: Vahan's set not added, maintainer 2026-12-23), by "
                 + _IR2),
    "p461.060": (396, {"p461.003": 396}, DECIDED,
                 "Tryphon, Barsauma and Onophrius, named after Anthony: " + _IR2),
    "p462.001": (489, {"p461.048": 489}, DECIDED,
                 "Eugenia and her family, named after Vahan of Goghtn: " + _IR2),
    "p462.014": (189, {"p461.071": 189}, DECIDED,
                 "Gregory the Theologian, named after Athanasius and Cyril: " + _IR2),
    "p462.028": (26, {"p462.001": 26}, DECIDED,
                 "Eugenius, Macarius, Valerius and Candidus, named after Eugenia: " + _IR2),
    "p464.011": (21, {"p464.046": 21}, DECIDED,
                 "Sargis, named after the Atomians: " + _IR2),
    "p464.046": (25, {"p464.011": 25}, DECIDED,
                 "The Atomians, named after Sargis: " + _IR2),
    "p464.060": (44, {"p464.046": 21, "p462.050+p464.046": 23}, DECIDED,
                 "The Sukiasians, named after the Atomians: " + _IR2 + "; on 23 of them, "
                 "February 13, the Presentation's eve is read too (p462.050)"),
    "p464.081": (22, {"p464.060": 22}, DECIDED,
                 "The Voskians, named after the Sukiasians: " + _IR2),
    "p465.030": (61, {"p464.046": 61}, DECIDED,
                 "Mark the Bishop and Pionius, named after the Atomians: " + _IR2),
    "p466.081": (22, {"p463.010": 22}, DECIDED, "First day of Lent: " + _IR12_PRESENTATION),
    "p467.004": (16, {"p463.010": 16}, DECIDED, "Second day of Lent: " + _IR12_PRESENTATION),
    "p467.009": (18, {"p463.010": 18}, DECIDED, "Third day of Lent: " + _IR12_PRESENTATION),
    "p467.028": (22, {"p463.010": 22}, DECIDED, "Fourth day of Lent: " + _IR12_PRESENTATION),
    "p467.032": (23, {"p463.010": 23}, DECIDED, "Fifth day of Lent: " + _IR12_PRESENTATION),
    "p467.041": (42, {"p463.010": 21, "p464.046": 21}, DECIDED,
                 "St. Theodore the General's Saturday, the sixth day of Lent. In section Ը "
                 "(Easter March 29) the Presentation takes it (p573.054) and is read alone "
                 "(inferred rule IR-12, its Scope, docs/sources/inferred-rules.md#ir-12); "
                 "the Second Volume lays Theodore on the Atomians' Monday, named second "
                 "(p573.049-050, printed «28» for the 26th; second_volume_laydown.tsv row "
                 "Ը 01-26), where the Atomians' set is read, by " + _IR2 + ". 21 dates "
                 "each"),
    "p467.075": (11, {"p463.010": 11}, DECIDED, "Eighth day of Lent: " + _IR12_PRESENTATION),
    "p467.084": (18, {"p463.010": 18}, DECIDED, "Ninth day of Lent: " + _IR12_PRESENTATION),
    "p468.001": (14, {"p463.010": 14}, DECIDED, "Tenth day of Lent: " + _IR12_PRESENTATION),
    "p468.010": (7, {"p463.010": 7}, DECIDED, "Eleventh day of Lent: " + _IR12_PRESENTATION),
    "p468.091": (36, {"p468.030": 20, "p470.020": 16}, DECIDED,
                 "St. John the Patriarch of Jerusalem's Saturday, the twentieth day of "
                 "Lent. In section Ր (Easter April 22) the Annunciation takes Gregory the "
                 "Illuminator's Saturday (p628.024-025), the Second Volume lays Gregory's "
                 "descent into the pit on John's (p628.021-022, read there, p470.020) and "
                 "joins John to Cyril of Jerusalem the week before, named second "
                 "(p628.017-020, printed «7» for the 17th): 16 dates. In section Ա (Easter "
                 "March 22) the Presentation takes Cyril's Saturday (p557.038) and the "
                 "Second Volume joins John to Cyril on John's, named second (p557.039-044): "
                 "4 dates. On those 20 Cyril's set is read (p468.030), by " + _IR2),
    "p470.001": (6, {"p486.055": 6}, DECIDED, "31st day of Lent: " + _IR12_ANNUNCIATION),
    "p470.006": (7, {"p486.055": 7}, DECIDED, "32nd day of Lent: " + _IR12_ANNUNCIATION),
    "p470.012": (4, {"p486.055": 4}, DECIDED, "33rd day of Lent: " + _IR12_ANNUNCIATION),
    "p470.057": (20, {"p486.055": 20}, DECIDED, "36th day of Lent: " + _IR12_ANNUNCIATION),
    "p470.062": (23, {"p486.055": 23}, DECIDED, "37th day of Lent: " + _IR12_ANNUNCIATION),
    "p470.066": (18, {"p486.055": 18}, DECIDED, "38th day of Lent: " + _IR12_ANNUNCIATION),
    "p470.073": (22, {"p486.055": 22}, DECIDED, "39th day of Lent: " + _IR12_ANNUNCIATION),
    "p470.079": (27, {"p486.055": 27}, DECIDED, "40th day of Lent: " + _IR12_ANNUNCIATION),
    "p518.050": (157, {"p519.065": 157}, DECIDED,
                 "The Third Sunday after the Transfiguration, when it is the Barekendan of "
                 "the Assumption fast: «Կիւրակէին՝ որ է բարեկենդան» (p519.065); "
                 + _BAREKENDAN),
    "p526.090": (436, {"p527.053": 350, "p527.053+p527.062": 86}, DECIDED,
                 "The Fourth Sunday after the Assumption, when it is the Barekendan of the "
                 "Holy Cross fast (rubric p526.079-089: the Barekendan's proper, p527.053; "
                 "with the Birth of the Virgin, p527.062, on 86); " + _BAREKENDAN),
    "p527.007": (26, {"p462.028": 26}, DECIDED,
                 "Andrew the General and his companions, named after Eugenius and his "
                 "companions: " + _IR2),
    "p547.081": (259, {"p549.025": 259}, DECIDED,
                 "The Fifth Sunday of Advent, when it is the last Sunday before the "
                 "Nativity fast: «Իսկ ՚ի կիւրակէին» (p549.025); " + _BAREKENDAN),
    # Days replaced under a joined id that names them after another canon (the canons
    # column of docs/sources/print-observance-names.tsv). sacredtradition-discrepancies.md
    # ST-08 records five of them, the site reading the first-named canon's set as we do;
    # ST-21 the December 5 rows that name Nicholas first, where his own set is read. The
    # Juliana-with-Abraham row (p563.055-059) is in neither.
    "p540.034": (435, {"p540.016": 435}, DECIDED,
                 "Severianus of Sebastia and Babylas, named after Hipparchus and his "
                 "companions on the Second Volume's joined row «Հիպերիքեանց, - և "
                 "Սեւերիանոսի» (p559.036-037 and its fellows): " + _IR2),
    "p545.019": (521, {"p545.007": 521}, DECIDED,
                 "Hakovik and Themistocles, named after Gennaro and Mercurius («Գենարիոսի "
                 "... - և Յակովկայ», p568.035-037 and its fellows): " + _IR2),
    "p545.060": (108, {"p535.036": 108}, DECIDED,
                 "St. Nicholas of Myra, named after Gregory the Wonderworker on November 25 "
                 "and on December 5 in section Ս («Գրիգորի եւ Նիկողայոսի», p568.018-021, "
                 "p621.024-027): Gregory's set (p544.001), read through its twin p535.036, "
                 "by " + _IR2 + " and its note «IR-2 applied to December 5»"),
    "p547.026": (86, {"p547.010": 86}, DECIDED,
                 "Theopemptus, Theonas and the four soldiers, named after Ignatius, Addai and "
                 "Maruthas («- և Թէոպոմպայ», p637.044-049): " + _IR2),
    "p547.045": (86, {"p544.023": 86}, DECIDED,
                 "Indes, Domna and Clericus, named after Juliana and Basilla («Յուլիանեայ "
                 "եւ Վասիլուհւոյ. - և Ինդոսի», p572.076-078): " + _IR2),
    "p547.090": (79, {"p544.023": 79}, DECIDED,
                 "Abraham and Khoren with Cosmas and Damian, named after Juliana and Basilla "
                 "on the three-canon row «Յուլիանեայ ... - և Աբրահամու ... - և "
                 "Աստուածատրոյ» (p563.055-059): " + _IR2),
    "p548.010": (521, {"p547.090": 442, "p544.023": 79}, DECIDED,
                 "St. Asdvadzadour (Theodore) the Martyr, named after Abraham and Khoren "
                 "(«- և Աստուածատրոյ», p565.044-046 and its fellows: 442) and third on the "
                 "row after Juliana and Basilla (p563.055-059: 79): " + _IR2),
}
# Printed days the whole-day check does not cover (own_days.uncovered), a limit accepted
# for 3.0.0: 78 of the 368 governed days in 1924-2532. The row check still covers their
# partial misses; a whole replacement of one of them is not seen. A change to either list
# means the check covers other days than it did: say why. (Merging the first week of
# Advent's duplicate ids, #142, anchored its five days, p543.053-081; the joined ids'
# canons anchored the five read alone and joined, p540.016, p544.023, p545.007, p547.010
# and p547.090.)
# Their own kinds of day share no id (numbered Sundays, the Nativity-fast days, days read
# under several saints' or fasts' ids): 22.
NO_COMMON_ID = (
    "p459.077", "p460.012", "p460.031", "p461.071", "p462.050", "p464.026", "p465.021",
    "p517.037", "p524.030", "p524.060", "p525.053", "p527.042", "p535.036", "p545.054",
    "p546.037", "p549.025", "p549.035", "p549.042", "p549.047", "p549.053", "p549.059",
    "p549.080")
# Their anchor is another printed day's anchor too (the numbered Wednesday and Friday
# fasts, the Holy Cross's and the Holy Church's octave days): 56.
SHARED_ANCHOR = (
    "p459.091", "p460.005", "p460.020", "p460.026", "p460.040", "p460.046", "p464.074",
    "p464.093", "p465.058", "p465.081", "p507.047", "p507.094", "p509.031", "p509.055",
    "p511.029", "p511.047", "p512.027", "p512.047", "p516.072", "p517.001", "p517.077",
    "p518.023", "p519.017", "p519.035", "p525.028", "p525.047", "p526.036", "p526.059",
    "p527.030", "p533.051", "p533.071", "p534.001", "p534.021", "p534.041", "p534.060",
    "p536.037", "p536.055", "p537.021", "p537.040", "p538.014", "p538.033", "p539.007",
    "p539.028", "p540.028", "p540.046", "p541.010", "p541.032", "p542.015", "p542.035",
    "p544.049", "p544.069", "p545.030", "p547.039", "p547.059", "p549.013", "p549.019")
# Printed days no kind of day governs (own_days.unserved "ungoverned"): printed day ->
# (how it is served, status, why). "twin <day>" is a governed day printing the same rows in
# the same services and parts, read in full by its own kind of day (own_days.twins);
# "not served" is a day nothing reads.
UNGOVERNED = {
    "p525.034": ("twin p506.012", DECIDED,
                 "St. Jeremiah's Thursday prints the seventh day of Pentecost's four "
                 "Midday readings (p506.012)"),
    "p539.034": ("twin p461.071", DECIDED,
                 "The Twelve Doctors' Saturday prints the four of Athanasius and Cyril "
                 "(p461.071)"),
    "p544.001": ("twin p535.036", DECIDED,
                 "Gregory the Wonderworker's Saturday prints the four of the Thursday of "
                 "the hierarchs Barlaam, Anthimus and Irenaeus (p535.036)"),
    "p548.048": ("twin p458.063", DECIDED,
                 "St. Stephen's second feast prints the Midday pair of January 7 "
                 "(p458.063)"),
}
# Printed days some kind of day only borrows from (own_days.unserved "borrowers"):
# printed day -> (how each borrowing kind is served, status, why). "twin <day>": it reads
# its own printed day's twin there; "nine days": services.nine_days reads it by the print;
# "not served": neither.
BORROWERS = {
    "p458.063": ("twin p548.048", DECIDED,
                 "St. Stephen's day reads January 7's Liturgy pair, which is his own second "
                 "feast's (p548.048)"),
    "p506.012": ("twin p525.034", DECIDED,
                 "St. Jeremiah's day reads the seventh day of Pentecost's Midday, which is "
                 "his own Thursday's (p525.034)"),
    "p523.001": ("nine days", DECIDED,
                 "The Assumption's fourth and seventh days read its first day's by the "
                 "rubric p524.087-093 (services.nine_days; docs/verification/chashots.md, "
                 "the Assumption row)"),
}


def _printed_lines() -> set[str]:
    with open(cli.TABLE, encoding="utf-8", newline="") as f:
        return {r["line"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                if r["line"]}


class TestTheRegister(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # The reading rows; the psalm rows (``item`` ``psalm``) are tests/test_psalms.py's.
        cls.rows = [r for r in services.read() if not r["item"]]
        cls.catalog = services.read_catalog()

    def test_columns(self):
        with open(services.REGISTER, encoding="utf-8") as f:
            self.assertEqual(tuple(f.readline().rstrip("\n").split("\t")), services.COLUMNS)
        with open(services.CATALOG, encoding="utf-8") as f:
            self.assertEqual(tuple(f.readline().rstrip("\n").split("\t")),
                             services.CATALOG_COLUMNS)

    def test_the_catalog(self):
        ids = [r["id"] for r in self.catalog]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(Counter(r["kind"] for r in self.catalog),
                         {"service": 13, "part": 5})
        for r in self.catalog:
            self.assertRegex(r["id"], r"^[a-z_]+$")
            self.assertTrue(r["en"] and r["hy"] and r["book"], r)
            self.assertNotEqual(r["en"], r["hy"], r)

    def test_every_row_names_catalog_ids(self):
        kinds = {r["id"]: r["kind"] for r in self.catalog}
        for r in self.rows:
            self.assertEqual(kinds.get(r["service"]), "service", r)
            self.assertIn(r["part"], {""} | {k for k, v in kinds.items() if v == "part"}, r)
            self.assertRegex(r["hour"], r"^(|[1-9]|1[0-2])$", r)
            self.assertIn(r["basis"], {"rubric", "office_items", "default", "decided", "reread"}, r)
            self.assertEqual(bool(r["rubric"]), r["basis"] != "default", r)
            self.assertEqual(bool(r["part_rubric"]), bool(r["part"]), r)

    def test_the_rules_counts(self):
        # The register's basis for each service, as the schema doc states it.
        self.assertEqual(Counter(r["basis"] for r in self.rows),
                         {"rubric": 1472, "office_items": 54, "reread": 50, "default": 12})

    def test_every_row_resting_on_an_inferred_rule_names_it(self):
        # A row whose service or part rests on an inferred rule says so in its note,
        # «inferred rule IR-n: …», and names nothing else: IR-13 (rule office_items), IR-14
        # (default), IR-15 (an Andastan the print does not place, and the procession
        # requiem readings before it, IR15_PARTS), IR-16 (the
        # Annunciation's seven and their Midday re-read), IR-17 (Palm Sunday's door
        # Gospel, after which John 12.44-50 is read), IR-20 (Palm Sunday's two Song
        # centos, served as the Ճաշոց's excerpts: the reading, not the service), IR-21
        # (the Holy Forefathers' Genesis and 1 Samuel, served as the Ճաշոց's excerpts) and
        # IR-26 (the three feasts of the Mother of God's readings, read again at Midday on
        # IR-18's days).
        named = Counter()
        for r in self.rows:
            want = ((["IR-13"] if r["basis"] == "office_items" else [])
                    + (["IR-14"] if r["basis"] == "default" else [])
                    + (["IR-15"] if r["part"] == "blessing_of_the_fields"
                       and r["line"] not in services.ANDASTAN_PRINTED
                       or r["part"] in {"procession", "requiem"} and r["line"] in IR15_PARTS
                       else [])
                    + (["IR-16"] if r["day"] == services.IR16_FEAST_DAY else [])
                    + (["IR-17"] if r["line"] == services.IR17_DOOR_GOSPEL
                       and r["basis"] != "reread" else [])
                    + (["IR-26"] if r["day"] in {d for d, _, _ in
                                                 services.IR26_FEASTS.values()}
                       and r["basis"] != "reread" else [])
                    + (["IR-20"] if r["line"] in services.IR20_CENTOS
                       and r["basis"] != "reread" else [])
                    + (["IR-21"] if r["line"] in services.IR21_EXCERPTS
                       and r["basis"] != "reread" else []))
            self.assertEqual(re.findall(r"inferred rule (IR-\d+): ", r["note"]), want, r)
            self.assertEqual(len(re.findall(r"IR-\d+", r["note"])), len(want), r)
            named.update(want)
        self.assertEqual(named, {"IR-13": 54, "IR-14": 12, "IR-15": 72, "IR-16": 14,
                                 "IR-17": 1, "IR-20": 2, "IR-21": 2, "IR-26": 15})
        # The five Andastan rows the print places are rows of the register.
        self.assertLessEqual(services.ANDASTAN_PRINTED,
                             {r["line"] for r in self.rows
                              if r["part"] == "blessing_of_the_fields"})

    def test_the_ir_16_notes_name_the_rules_days(self):
        # The night days the seven's note names are IR16_FIRST_OFFICE's night offices, and
        # the re-read rows' note names every day of IR16_FIRST_OFFICE.
        names = services.IR16_DAY_NAMES
        self.assertEqual(set(names), set(services.IR16_FIRST_OFFICE))
        self.assertEqual(services.IR16_MIDDAY_DROPPED, set(services.IR16_FIRST_OFFICE))
        night = {d for d, o in services.IR16_FIRST_OFFICE.items() if o == "night"}

        def days(note):
            said = note.split("inferred rule IR-16: ")[1].split(" when Apr 7 is ")[1]
            return {d for d, n in names.items() if re.search(rf"\b{n}\b", said)}
        rows = [r for r in self.rows if r["day"] == services.IR16_FEAST_DAY]
        self.assertEqual(len(rows), 14)
        for r in rows:
            want = set(services.IR16_FIRST_OFFICE) if r["basis"] == "reread" else night
            self.assertEqual(days(r["note"]), want, r)

    def test_every_rule_a_note_names_is_registered_and_adopted(self):
        with open(INFERRED_RULES, encoding="utf-8") as f:
            doc = f.read()
        named = {ir for r in self.rows for ir in re.findall(r"IR-(\d+)", r["note"])}
        self.assertEqual(named, {"13", "14", "15", "16", "17", "20", "21", "26"})
        for n in named:
            anchor = f'<a id="ir-{n}"></a>'
            self.assertEqual(doc.count(anchor), 1, n)
            entry = doc.split(anchor)[1].split('<a id="ir-')[0]
            self.assertRegex(entry, rf"\n### IR-{n}\. ", n)
            self.assertRegex(entry, r"\*\*Status\.\*\* Adopted", n)

    def test_a_kept_citation_is_read_on_an_alias_and_its_rule_is_adopted(self):
        # services.KEPT strips the alias's own line from the item, so a KEPT citation must
        # be paired by ALIASES, and its rule must be registered and adopted.
        self.assertLessEqual(set(services.KEPT), set(services.ALIASES))
        with open(INFERRED_RULES, encoding="utf-8") as f:
            doc = f.read()
        for citation, rule in services.KEPT.items():
            anchor = f'<a id="ir-{rule.removeprefix("IR-")}"></a>'
            self.assertEqual(doc.count(anchor), 1, citation)
            entry = doc.split(anchor)[1].split('<a id="ir-')[0]
            self.assertRegex(entry, r"\*\*Status\.\*\* Adopted", citation)

    def test_a_row_an_inferred_rule_moves_or_drops_names_it(self):
        # Tied to the code that applies the rules: every row ``ir16`` gives basis
        # "inferred" or drops, and the row ``ir17`` lists John 12.44-50 under, names it.
        register = services.Register(self.rows)
        note = {row.index: r["note"] for row, r in zip(register.rows, self.rows)}
        printed = [row for row in register.rows if not row.reread]
        rereads = [(row, row.citation, -1) for row in register.rows if row.reread]
        moved, dropped = set(), set()
        for day in services.IR16_FIRST_OFFICE:
            paired, extras = services.ir16({services.IR16_FEAST, day}, printed, rereads)
            moved |= {row.index for row in paired if row.basis == "inferred"}
            dropped |= {x[0].index for x in rereads} - {x[0].index for x in extras}
        self.assertEqual((len(moved), len(dropped)), (7, 7))
        for i in moved | dropped:
            self.assertIn("inferred rule IR-16: ", note[i])
        [door] = services.ir17({services.IR17_DAY}, (services.IR17_READING,), [None],
                               register)
        self.assertEqual(door.basis, "inferred")
        self.assertIn("inferred rule IR-17: ", note[door.index])

    def test_every_printed_reading_has_one_row(self):
        printed = Counter(r["line"] for r in self.rows if r["basis"] != "reread")
        self.assertEqual([line for line, n in printed.items() if n > 1], [])
        want = _printed_lines() - set(services.NOT_READINGS)
        self.assertEqual(set(printed), want)

    def test_a_reread_points_at_a_printed_row(self):
        printed = {r["line"]: r for r in self.rows if r["basis"] != "reread"}
        rereads = [r for r in self.rows if r["basis"] == "reread"]
        self.assertEqual(len(rereads), sum(len(x[1]) for x in services.REREADS))
        for r in rereads:
            self.assertIn(r["repeat_of"], printed, r)
            self.assertEqual(r["citation"], printed[r["repeat_of"]]["citation"], r)

    def test_a_repeat_points_back_within_its_day(self):
        printed = {r["line"]: r for r in self.rows if r["basis"] != "reread"}
        for r in self.rows:
            if r["repeat_of"] and r["basis"] != "reread":
                first = printed[r["repeat_of"]]
                self.assertEqual((first["day"], first["citation"]), (r["day"], r["citation"]))

    def test_the_catalog_projection_is_current(self):
        with open(SERVICE_CATALOG_PATH, encoding="utf-8") as f:
            shipped = json.load(f)
        self.assertEqual(shipped, json.loads(services.render_json(
            services.catalog_projection(self.catalog), shipped["meta"]["source"])))
        self.assertEqual(set(load_catalog()["services"]) | set(load_catalog()["parts"]),
                         {r["id"] for r in self.catalog})

    def test_the_shipped_services_name_catalog_ids(self):
        catalog = load_catalog()
        data = ReadingServices.load()
        values = {"service", "part", "hour", "basis"}
        conditions = {"any", "all", "none", "nth"}
        for c, rules in data.rules.items():
            # Every rule is a value under conditions, and the last one has none: the default.
            self.assertFalse(rules[-1].keys() & conditions, c)
            for rule in rules:
                self.assertLessEqual(rule.keys(),
                                     values | conditions | {"rules", "lines", "correction"}, c)
                self.assertEqual(rule.keys() & values, values, c)
                if rule["service"] is None:
                    self.assertEqual((rule["part"], rule["hour"], rule["basis"]),
                                     (None, None, None), c)
                    continue
                self.assertIn(rule["service"], catalog["services"], c)
                self.assertIn(rule["part"], {None} | set(catalog["parts"]), c)
                self.assertIn(rule["basis"], BASES, c)
        # The only extras read by inference are IR-26's Midday repeats, at the canons'
        # Midday rubric (services.IR26_FEASTS).
        ir26_lines = {line for _, line, _ in services.IR26_FEASTS.values()}
        for x in data.extras:
            self.assertIn(x["service"], catalog["services"], x)
            if x["basis"] == "inferred":
                self.assertIn(x["line"], ir26_lines, x)
                self.assertEqual(x["service"], "midday", x)
                continue
            self.assertIn(x["basis"], {"rubric", "office_items", "default", "reread"}, x)


@unittest.skipUnless(os.path.exists(text.bookwide_path()),
                     "grabar-ocr's book.bookwide.txt is not here (set $GRABAR_BOOKWIDE)")
class TestTheRegisterIsTheDraft(unittest.TestCase):
    """The register is what ``python -m dev.print_pass.services --draft`` writes from the
    book text by the rules and decisions in ``dev/print_pass/services.py``. A decision is an
    edit there, then a redraft and a review of the diff."""

    def test_the_draft_reproduces_the_register(self):
        self.assertEqual(services.render(services.draft()), services.render(services.read()))


@functools.lru_cache(maxsize=None)
def _days():
    return services.served_days()


@functools.lru_cache(maxsize=None)
def _paired():
    return services.paired_days(_days())


# A pairing's service keys; the others (#81: ``rules``, ``lines``, ``correction``) are the
# basis, tested in tests/test_basis.py.
SERVICE_KEYS = ("service", "part", "hour", "basis")


def _service(v):
    return v and {k: v[k] for k in SERVICE_KEYS}


class TestEveryServedReading(unittest.TestCase):

    def test_the_projection_is_current(self):
        with open(READING_SERVICES_PATH, encoding="utf-8") as f:
            shipped = f.read()
        self.assertEqual(shipped, services.outputs(_days())[services.SERVICES_JSON],
                         "run python -m dev.print_pass.services")

    def test_the_shipped_rules_give_each_day_its_pairing(self):
        data = ReadingServices.load()
        wrong = []
        for (readings, ids), want in _paired().items():
            got = [(None if e.again else e.index, e.citation, e.assignment and
                    {"service": e.assignment.service, "part": e.assignment.part,
                     "hour": e.assignment.hour, "basis": e.assignment.basis,
                     "rules": list(e.assignment.rules), "lines": list(e.assignment.lines),
                     "correction": e.assignment.correction})
                   for e in data.entries(readings, ids)]
            want = [(i, c, v and {**_service(v), "rules": v["rules"], "lines": v["lines"],
                                  "correction": v.get("correction")})
                    for i, c, v in want]
            if got != want:
                wrong.append(ids)
        self.assertEqual(wrong, [])

    def test_a_reading_listed_again_has_one_place_to_point_at(self):
        # An entry listed again points at the first place its citation has in the day's
        # list (ReadingServices.entries). No day lists such a citation twice, so the
        # choice never matters; a day that did would need a rule for which copy it is.
        data = ReadingServices.load()
        twice = [(ids, e.citation) for (readings, ids) in _days()
                 for e in data.entries(readings, ids)
                 if e.again and readings.count(e.citation) > 1]
        self.assertEqual(twice, [])

    def test_every_served_reading_has_a_service(self):
        unexplained, declined, days = [], set(), 0
        for (readings, ids), entries in _paired().items():
            for i, c, v in entries:
                if v is not None:
                    continue
                days += _days()[(readings, ids)][0]
                why = {(sid, c) for sid in ids} & set(services.DECLINED)
                if why:
                    declined |= why
                else:
                    unexplained.append((ids, c))
        self.assertEqual(unexplained, [])
        self.assertEqual(declined, set(services.DECLINED))
        self.assertLessEqual(days, NULL_DAYS_CAP)

    def test_every_printed_reading_is_served_on_each_of_its_own_kinds_of_day(self):
        # Every row on every kind of day that is its printed day's own (own_days.unserved).
        # A printed day no kind pairs with must have a twin read in full, and a kind that
        # only borrows a printed day's Liturgy must read its own day's twin there.
        found = own_days.unserved(_days())
        got = {k: (n, how) for k, (n, how, _) in found["rows"].items()}
        want = {k: v[:2] for k, v in NOT_SERVED_ON_ITS_DAY.items()}
        detail = "\n".join(
            f"  {k}: found {found['rows'].get(k)} (dates, how, first date); listed "
            f"{want.get(k)}" for k in sorted(set(got) | set(want)) if got.get(k) != want.get(k))
        self.assertEqual(got, want, "rows not served on some of their own kinds of day:\n"
                         + detail)
        self.assertEqual(found["ungoverned"], {k: v[0] for k, v in UNGOVERNED.items()})
        self.assertEqual(found["borrowers"], {k: v[0] for k, v in BORROWERS.items()})

    def test_no_printed_day_is_replaced_whole_but_those_listed(self):
        # Each printed day on every date that carries its anchor (own_days.displaced): a
        # date that reads none of its rows must be listed, with its rule, and nothing else.
        found = own_days.displaced(_days())
        got = {k: (sum(v["instead"].values()), v["instead"]) for k, v in found.items()}
        want = {k: v[:2] for k, v in WHOLE_DAY_REPLACED.items()}
        names = engine._OBSERVANCE_CATALOG

        def said(k):
            v = found.get(k)
            if v is None:
                return "not replaced"
            anchors = ", ".join(f"{i} ({names.get(i, {}).get('en')})" for i in v["anchors"])
            return (f"{sum(v['instead'].values())} of {sum(v['instead'].values()) + v['own']} "
                    f"dates carrying {anchors}, first {v['first']}, read instead "
                    f"{v['instead']}")
        detail = "\n".join(f"  {k}: found {said(k)}; listed {want.get(k)}"
                           for k in sorted(set(got) | set(want), key=services._ordinal)
                           if got.get(k) != want.get(k))
        self.assertEqual(got, want, "printed days replaced whole on some of their own "
                         "dates:\n" + detail)

    def test_the_whole_day_check_leaves_out_only_the_days_listed(self):
        register = services.Register()
        own, _ = own_days.own_kinds(own_days.pairings(_days(), register), register)
        left = own_days.uncovered(own, _days())
        self.assertEqual(left["no common id"], list(NO_COMMON_ID))
        self.assertEqual(left["shared"], list(SHARED_ANCHOR))

    def test_a_joined_id_lists_its_canons_first_named_first(self):
        # names.canons: each canon a printed day of the register, two at least, and the
        # first the one the joined id's own kinds of day read (IR-2: the first-named
        # canon's readings), itself or through its twin; no other canon is read there.
        register = services.Register()
        pairs = own_days.pairings(_days(), register)
        twin = {d: how.split()[1] for d, how in own_days.unserved(_days())["ungoverned"].items()
                if how.startswith("twin ")}
        canons = names.canons()
        own, _ = own_days.own_kinds(pairs, register)
        self.assertEqual(len(canons), 7)
        for joined, days in canons.items():
            with self.subTest(joined):
                self.assertGreaterEqual(len(days), 2)
                # Every canon after the first gives the joined id an id to carry, so the
                # guard sees it replaced (the first is read: Gregory's, p544.001, has no
                # kind of day of its own and gives none).
                for day in days[1:]:
                    self.assertTrue(own_days.canon_ids(own, day, canons), day)
                self.assertLessEqual(set(days), set(register.blocks))
                read = {register.rows[i].day for key, p in pairs.items() if joined in key[1]
                        for i in own_days._placed(p)[1]}
                self.assertIn(twin.get(days[0], days[0]), read)
                self.assertFalse(read & set(days[1:]))

    def test_the_listed_rows_say_why(self):
        for k, (n, how, status, why) in NOT_SERVED_ON_ITS_DAY.items():
            self.assertIn(status, (DECIDED, KNOWN_OPEN), k)
            self.assertIn(how, ("not served", "dropped"), k)
            self.assertTrue(why, k)
            if status == KNOWN_OPEN:
                self.assertRegex(why, r"#\d+", f"{k}: an open gap names its issue")

    def test_the_listed_days_say_why(self):
        listed = [(k, status, why) for k, (_, _, status, why) in WHOLE_DAY_REPLACED.items()]
        listed += [(k, status, why) for table in (UNGOVERNED, BORROWERS)
                   for k, (_, status, why) in table.items()]
        for k, status, why in listed:
            self.assertRegex(k, r"^p\d{3}\.\d{3}$", k)
            self.assertIn(status, (DECIDED, KNOWN_OPEN), k)
            self.assertTrue(why, k)
            if status == KNOWN_OPEN:
                self.assertRegex(why, r"#\d+", f"{k}: an open gap names its issue")
        for k, (n, instead, _, _) in WHOLE_DAY_REPLACED.items():
            self.assertEqual(n, sum(instead.values()), k)
        for k, (how, _, _) in list(UNGOVERNED.items()) + list(BORROWERS.items()):
            self.assertRegex(how, r"^((twin p\d{3}\.\d{3}|nine days|not served)(/|$))+$", k)

    def test_the_guard_pairs_each_day_as_the_projection_does(self):
        # own_days.pairings applies services.paired_days's rules itself, to see each row
        # before and after them. A rule added there and not here fails this.
        register = services.Register()
        pairs = own_days.pairings(_days(), register)
        wrong = [ids for (readings, ids), (_, _, paired, extras) in pairs.items()
                 if services._entries(readings, paired, extras) != _paired()[(readings, ids)]]
        self.assertEqual(wrong, [])

    def test_a_days_services_are_contiguous(self):
        # Where all of a day's readings come from one printed day, each service's readings
        # are together and in the book's order. A day that reads two printed days (a fixed
        # feast on a movable one) lists each day's readings in turn, so is exempt.
        register = services.Register()
        broken = []
        for (readings, ids), entries in _paired().items():
            paired, _ = register.pair_day(readings, ids)
            if len({r.day for r in paired if r}) > 1:
                continue
            seq = [v["service"] for _, _, v in entries if v]
            runs = [s for i, s in enumerate(seq) if i == 0 or seq[i - 1] != s]
            if len(runs) != len(set(runs)):
                broken.append((ids, runs))
        self.assertEqual(broken, [])

    def test_a_reading_read_again_is_listed_again(self):
        # Annunciation's Liturgy reads the morning's readings (p487.006): listed again.
        entries = [e for (readings, ids), es in _paired().items()
                   if "annunciation_to_the_virgin" in ids for e in es]
        again = [(c, v["service"]) for i, c, v in entries if i is None]
        self.assertIn(("Luke 1.26-38", "midday"), again)

    def test_some_days(self):
        def day(*ids):
            for (readings, key_ids), entries in _paired().items():
                if key_ids == ids:
                    return {(c, i is None): _service(v) for i, c, v in entries}
            raise KeyError(ids)
        palm = day("palm_sunday")
        self.assertEqual(palm[("Mark 10.46-11.11", False)],
                         {"service": "morning", "part": "blessing_of_the_fields",
                          "hour": None, "basis": "rubric"})
        self.assertEqual(palm[("John 11.1-46", False)]["part"], "requiem")
        self.assertEqual(palm[("Luke 19.29-48", False)],
                         {"service": "evening", "part": None, "hour": 9, "basis": "rubric"})
        self.assertEqual(palm[("John 12.44-50", False)],
                         {"service": "evening", "part": "opening_of_the_doors", "hour": 9,
                          "basis": "inferred"})
        thursday = day("great_thursday", "last_supper")
        self.assertEqual(thursday[("Luke 7.36-50", False)]["service"],
                         "absolution_of_penitents")
        self.assertEqual(thursday[("John 13.1-11", False)]["service"], "washing_of_feet")
        jan5 = day("eve_of_the_nativity")
        self.assertEqual(jan5[("Daniel 3.1-90", False)]["service"],
                         "lamplighting")
        self.assertEqual(jan5[("Luke 2.8-14", False)]["service"], "prefeast")
        # Great Saturday's pre-feast office after the Ճրագալոյց Liturgy (p480.084-093),
        # alone and with the Annunciation.
        for ids in (("great_saturday", "eve_of_the_resurrection"),
                    ("great_saturday", "eve_of_the_resurrection",
                     "annunciation_to_the_virgin")):
            gsat = day(*ids)
            self.assertEqual(gsat[("Matthew 28.1-20", False)]["service"], "lamplighting")
            self.assertEqual(gsat[("Matthew 28.16-20", False)],
                             {"service": "prefeast", "part": None, "hour": None,
                              "basis": "rubric"})
        # The Saturday of Easter week's evening: John 21.1-14, then the dismissal's John
        # 21.15-25, the Midday's again (p486.041-053).
        esat = day("seventh_day_of_easter", "beheading_of_st_john")
        self.assertEqual(esat[("John 21.15-25", False)]["service"], "midday")
        self.assertEqual(esat[("John 21.1-14", False)],
                         {"service": "evening", "part": None, "hour": None,
                          "basis": "rubric"})
        self.assertEqual(esat[("John 21.15-25", True)]["part"], "dismissal")
        # The Bun Barekendan's Myrrhbearers' Gospel, after the Blessing (p466.044-047;
        # IR-13), alone and with the Presentation (IR-7).
        for ids in (("eve_of_great_lent",), ("presentation_of_our_lord", "eve_of_great_lent")):
            self.assertEqual(day(*ids)[("Matthew 27.57-61", False)],
                             {"service": "morning", "part": None, "hour": None,
                              "basis": "office_items"})
        # Easter's evening requiem (p484.065).
        easter = day("resurrection_of_our_lord")
        self.assertEqual(easter[("John 5.24-30", False)],
                         {"service": "evening", "part": "requiem", "hour": 10,
                          "basis": "rubric"})

    def test_a_lone_reading_from_another_observances_day_has_no_service(self):
        # Palm Sunday serves John 12.44-50, which only the Wednesday after Second Palm
        # Sunday prints (p499.056): the pairing gives it no service from that Wednesday.
        # IR-17 then gives it one (TestInferredRule17).
        register = services.Register()
        own = services.owners(_days(), register)
        n = 0
        for (readings, ids) in _days():
            if "palm_sunday" in ids:
                n += 1
                paired, _ = register.pair_day(readings, ids, own)
                got = dict(zip(readings, paired))
                self.assertIsNone(got["John 12.44-50"], ids)
                self.assertEqual(got["Luke 19.29-48"].service, "evening", ids)
        self.assertEqual(n, 2)

    def test_etchmiadzins_evening_gospel_is_printed_at_the_evening(self):
        # «Յերեկոյին ՚ի տասն ժամուն … Աւետարան Մատթ. ԻԴ. 27 … վ. 36. բանք իմ մի
        # անցցեն» (p508.073-081; 36 a misprint for 35): Matthew 24.27-35, inside the
        # evening's Andastan, which «տեառնագրեսցեն զանդաստանն» closes.
        n = 0
        for (readings, ids), entries in _paired().items():
            if "feast_of_holy_etchmiadzin" in ids:
                n += 1
                got = {c: _service(v) for i, c, v in entries if i is not None}
                self.assertNotIn("Matthew 14.27-36", got)
                self.assertEqual(got["Matthew 24.27-35"],
                                 {"service": "evening", "part": "blessing_of_the_fields",
                                  "hour": 10, "basis": "rubric"})
                self.assertEqual(got["John 10.22-30"]["service"], "morning")
        self.assertEqual(n, 1)

    def test_another_days_liturgy_keeps_its_service(self):
        # On Nov 21 the Advent weekday's Epistle and Gospel are read too, though
        # ObservanceIds name the weekday only by its position label: two readings from
        # that printed day are its Liturgy, not a stray citation.
        for (readings, ids), entries in _paired().items():
            if ids == ("advent_fast_day_5", "presentation_of_the_holy_mother"):
                got = {c: v for i, c, v in entries if i is not None}
                self.assertEqual(got["Colossians 4.5-18"]["service"], "midday")
                self.assertEqual(got["Luke 12.1-12"]["service"], "midday")

    def test_declined_must_state_what_the_pairing_declines(self):
        saved, day = dict(services.DECLINED), services.IR17_DAY
        try:
            # Without IR-17, Palm Sunday's John 12.44-50 is left with no service, and
            # DECLINED must say so.
            services.IR17_DAY = "no_such_observance"
            with self.assertRaisesRegex(ValueError, "John 12.44-50"):
                services.paired_days(_days())
            services.IR17_DAY = day
            services.DECLINED[("palm_sunday", "Luke 2.1-7")] = "declines nothing"
            with self.assertRaisesRegex(ValueError, "declining nothing"):
                services.paired_days(_days())
        finally:
            services.IR17_DAY = day
            services.DECLINED.clear()
            services.DECLINED.update(saved)


# The 18 service and part ids. Ids are append-only: adding one is allowed, removing or
# renaming one is a breaking change for every consumer that maps them.
FROZEN_IDS = {
    "services": {"night", "morning", "midday", "evening", "lamplighting", "prefeast",
                 "absolution_of_penitents", "washing_of_feet", "crucifixion", "burial",
                 "elevation_of_the_cross", "blessing_of_water", "blessing_of_grapes"},
    "parts": {"procession", "blessing_of_the_fields", "requiem", "dismissal",
              "opening_of_the_doors"},
}
# "inferred": a reading an inferred rule moves out of the service its own row gives it
# (IR-16, services.ir16), gives a service no printed row gives it (IR-17, services.ir17), or
# reads again at Midday (IR-26, services.ir26).
BASES = {"rubric", "office_items", "default", "reread", "inferred"}
SPAN = ("book", "start_chapter", "start_verse", "end_chapter", "end_verse")
# The citations that name two ranges (ReadingsRefs' "ranges"): the Song of Songs with its
# chapter 9 (#79). The source's Daniel/Azariah composite is served as Daniel 3.1-90.
COMPOSITES = {"Song of Solomon 4.9-15, Song of Solomon 9.6",
              "Song of Solomon 8.14, Song of Solomon 9.1-6"}

# Kinds of day in 1924-2532 (by ObservanceIds) where one service's readings come back
# after another service's, so the group merges into the service's first: none. The
# Annunciation's Midday re-read rows (p487.006) made the Fifty Days merge until the print
# (p487.037-038) and IR-16 dropped them on every day it joins to a movable day after Lent.
MERGED = set()
# Merged services whose entries state an hour in one place and none in another (the group
# takes the stated one). None since IR-16 drops the Annunciation's Midday, which states no
# hour, from Great Thursday's Midday at the sixth hour (p475.086).
MIXED_HOURS = set()

# The dates of 2001-2027 that merge: none.
MERGED_DATES = set()

# Kinds of day whose Services meet a reading (its first place in Services) before a reading
# ReadingsList lists earlier: the recorded re-reads. A reading the source serves once and
# the book reads in an earlier service as well is placed at the earlier service: the
# Ascension's Acts 1.1-14 at the morning office (Easter+39). Every other day lists its
# readings in the order they are first read (TestReadingsListIsInTheOfficesOrder): since
# 3.0.0 Easter Monday to Thursday list the morning Gospel first
# (dev/source_corrections.apply_easter_week_order), and the Assumption's 4th and 7th days
# follow the nine-day rubric (p524.087-093, services.nine_days).
OUT_OF_LIST_ORDER = {
    ("fortieth_day_of_eastertide", "ascension_of_our_lord"),
}

# Kinds of day where a service's readings leave a part and come back to it (F7 of the schema
# review): the Transfiguration's evening, and with the Annunciation the Sunday of the World
# Church's morning (the feast's readings, the Andastan, then the day's Gospel,
# p487.031-036). Palm Sunday's evening (unparted readings, the procession, the Andastan)
# ends in the Opening of the Doors, so it no longer comes back to no part.
RECURRING_PARTS = {
    (("transfiguration_of_our_lord",), "evening", None),
    (("third_sunday_of_eastertide", "annunciation_to_the_virgin"), "morning", None),
}

# Register repeats in 1924-2532: Services readings beyond one per reading, summed over days
# (1,943 in 2001-2027). The Annunciation's Midday (7 re-reads) is not among them on the 91
# days of IR-16 nor on the 267 Fifty Days days (p487.037-038), and the Assumption's 4th and
# 7th days read none (1,218 days, p524.087-093). Varag's and the Discovery's Midday (4
# re-reads each, p536.006, p539.078) are 4,872 of them: 609 days each. Inferred rule IR-26
# reads the feast's readings again at Midday on IR-18's 521 days: 2,348 of them.
REPEATS = 43690
# Days in 1924-2532 with a reading whose basis is our reading of the book, not a rubric:
# ratchets, which may only go down (484 and 117 days in 2001-2027). The one rise: 3.0.0
# serves the Bun Barekendan's Matthew 27.57-61 (p466.045-046), an IR-13 row (+609 days).
ITEMS_DAYS_CAP = 10945
DEFAULT_DAYS_CAP = 2612


# The Canon of the Annunciation (First Volume p486.055-p487.041) on a movable day, by the
# day's Easter offset: where the feast's readings go in the day's morning office.
ANN_FEAST_FIRST = {-7, -3, -2, -1, 0}       # p487.009-017: before the day's Blessing
# On those five days the feast is read once, at the start of the day's first office, and its
# Midday repeat is dropped (inferred rule IR-16): the night on Palm Sunday (p471.041), Great
# Friday (p477.004), Great Saturday (p479.078) and Easter (p483.003), the morning on Great
# Thursday (p474.076-077).
ANN_FIRST_OFFICE = {-7: "night", -3: "morning", -2: "night", -1: "night", 0: "night"}
ANN_DAY_FIRST = {-8, -6, -5, -4}            # p487.017-028: after the day's Book and Gospel
ANN_WORLD_CHURCH_SUNDAY = 14                # p487.031-036: the Andastan's, then the day's
#   Gospel; offsets 1-49 otherwise are the Fifty Days (p487.028-031): the day's Gospel
#   after the feast's Book and Gospel. -14 is the Sixth Sunday of Lent, by inferred rule
#   IR-5 (the Sunday's morning Gospel first); before -8 a Lenten weekday reads the proper
#   alone.


@functools.lru_cache(maxsize=None)
def _served_services():
    """``{(readings, ids): Services}`` for each kind of day in 1924-2532, in English."""
    return {key: engine._services(list(key[0]), list(key[1]), "en")[0] for key in _days()}


def readings_of(group):
    """A ``Services`` group's scripture readings, in order: its items of type ``reading``."""
    return [x for x in group["items"] if x["type"] == "reading"]


def _readings(services_):
    return [r for g in services_ for r in readings_of(g)]


class TestTheServicesShape(unittest.TestCase):
    """``Services`` over every kind of day in 1924-2532."""

    def test_readings_refs_is_one_entry_per_reading(self):
        for (readings, ids) in _days():
            refs = engine._readings_refs(list(readings))
            self.assertEqual([ref["citation"] for ref in refs], list(readings), ids)
            for ref in refs:
                self.assertEqual(list(ref), [*SPAN, "citation", "printed", "correction", "kind",
                                             "ranges", "mid_verse", "alignment"], ids)
                self.assertEqual({k: ref[k] for k in SPAN}, ref["ranges"][0], ids)
                self.assertEqual(len(ref["ranges"]), 2 if ref["citation"] in COMPOSITES else 1,
                                 ids)

    def test_every_reading_is_covered_and_every_index_is_in_range(self):
        for (readings, ids), sv in _served_services().items():
            for g in sv:
                self.assertEqual(list(g), ["id", "name", "hour", "items"], ids)
                for x in g["items"]:
                    self.assertEqual(list(x), ["type", "index", "part", "basis", "status",
                                               "rules", "lines"], ids)
                    self.assertIn(x["type"], {"reading", "non_scripture_reading"}, ids)
            indexes = [r["index"] for r in _readings(sv)]
            self.assertTrue(all(0 <= i < len(readings) for i in indexes), ids)
            self.assertEqual(set(indexes), set(range(len(readings))), ids)

    def test_the_last_group_holds_the_declined_readings(self):
        held, days = set(), 0
        for (readings, ids), sv in _served_services().items():
            for g in sv[:-1]:
                self.assertIsNotNone(g["id"], ids)
            if sv and sv[-1]["id"] is None:
                g = sv[-1]
                self.assertEqual((g["name"], g["hour"]), (None, None), ids)
                for r in readings_of(g):
                    self.assertEqual((r["part"], r["basis"]), (None, None), ids)
                    held |= {(sid, readings[r["index"]]) for sid in ids}
                days += _days()[(readings, ids)][0]
        self.assertEqual(held & set(services.DECLINED), set(services.DECLINED))
        self.assertEqual({c for _, c in held}, {c for _, c in services.DECLINED})
        self.assertLessEqual(days, NULL_DAYS_CAP)

    def test_repeats_are_the_registers(self):
        data = ReadingServices.load()
        total = 0
        for (readings, ids), sv in _served_services().items():
            again = sum(e.again for e in data.entries(readings, ids))
            self.assertEqual(len(_readings(sv)) - len(readings), again, ids)
            total += again * _days()[(readings, ids)][0]
        self.assertEqual(total, REPEATS)

    def test_one_group_per_service_and_one_hour_per_service(self):
        data = ReadingServices.load()
        merged, mixed = set(), set()
        for (readings, ids), sv in _served_services().items():
            served = data.entries(readings, ids)
            sids = [g["id"] for g in sv]
            self.assertEqual(len(sids), len(set(sids)), ids)
            # A service's hour is the same wherever the day states one; a merge may join
            # a stated hour to none (MIXED_HOURS), and the group takes the stated one.
            hours = {}
            for e in served:
                if e.assignment:
                    hours.setdefault(e.assignment.service, set()).add(e.assignment.hour)
            for g in sv:
                # A group only a reading that is not scripture opens (the Sons of Thunder's
                # morning, #135) has no readings, no register entry and no hour.
                if g["id"] and not readings_of(g):
                    self.assertNotIn(g["id"], hours, ids)
                    self.assertEqual(g["hour"], None, ids)
                elif g["id"]:
                    stated = hours[g["id"]] - {None}
                    self.assertLessEqual(len(stated), 1, (ids, g["id"]))
                    self.assertEqual(g["hour"], min(stated) if stated else None, ids)
                    if len(hours[g["id"]]) > 1:
                        mixed.add((ids, g["id"]))
            seq = [e.assignment.service for e in served if e.assignment]
            runs = [s for k, s in enumerate(seq) if k == 0 or seq[k - 1] != s]
            if len(runs) != len(set(runs)):
                merged.add(ids)
        self.assertEqual(merged, MERGED)
        self.assertEqual(mixed, MIXED_HOURS)

    def test_order(self):
        out_of_order, recurring = set(), set()
        for (readings, ids), sv in _served_services().items():
            first = list(dict.fromkeys(r["index"] for r in _readings(sv)))
            if first != sorted(first):
                out_of_order.add(ids)
            for g in sv:
                parts = [r["part"] and r["part"]["id"] for r in readings_of(g)]
                runs = [p for k, p in enumerate(parts) if k == 0 or parts[k - 1] != p]
                for p in set(runs):
                    if runs.count(p) > 1:
                        recurring.add((ids, g["id"], p))
        self.assertEqual(out_of_order, OUT_OF_LIST_ORDER)
        self.assertEqual(recurring, RECURRING_PARTS)

    def test_basis(self):
        items_days = default_days = 0
        for (readings, ids), sv in _served_services().items():
            bases = {r["basis"] for g in sv if g["id"] for r in readings_of(g)}
            self.assertLessEqual(bases, BASES, ids)
            n = _days()[(readings, ids)][0]
            items_days += n * ("office_items" in bases)
            default_days += n * ("default" in bases)
        self.assertLessEqual(items_days, ITEMS_DAYS_CAP)
        self.assertLessEqual(default_days, DEFAULT_DAYS_CAP)

    def test_every_served_id_is_in_the_catalog(self):
        catalog = load_catalog()
        for kind in FROZEN_IDS:
            self.assertLessEqual(FROZEN_IDS[kind], set(catalog[kind]), kind)
        for (readings, ids), sv in _served_services().items():
            for g in sv:
                if g["id"]:
                    self.assertIn(g["id"], catalog["services"], ids)
                for r in g["items"]:
                    if r["part"]:
                        self.assertIn(r["part"]["id"], catalog["parts"], ids)


# Inferred rule IR-16 (docs/sources/inferred-rules.md#ir-16; services.ir16) in 1924-2532:
# the days the Annunciation falls on one of the five days of p487.009-017, by day; the
# feast's Midday re-read entries (p487.006) it drops, 7 a day; and the feast's readings it
# moves into the night, basis "inferred" (67 days, 469 entries). In 2001-2027: IR16_DATES,
# 21 dropped, 21 moved.
IR16_DAYS = {"palm_sunday": 17, "great_thursday": 24, "great_friday": 18,
             "great_saturday": 15, "resurrection_of_our_lord": 17}
IR16_DROPPED = 637
IR16_MOVED = {"palm_sunday": 119, "great_friday": 126, "great_saturday": 105,
              "resurrection_of_our_lord": 119}
IR16_DATES = {datetime.date(2007, 4, 7), datetime.date(2012, 4, 7),
              datetime.date(2023, 4, 7)}


class TestInferredRule16(unittest.TestCase):
    """IR-16 holds in the register's projection (``reading_services.json``), not only in
    ``Services``: the pairing without the rule, the pairing with it, and the shipped data."""

    def test_the_counts_in_1924_to_2532(self):
        register, data = services.Register(), ReadingServices.load()
        feast = engine._ANNUNCIATION_PROPER_SERVED
        days, moved, dropped, moved_days = Counter(), Counter(), 0, 0
        for (readings, ids), (n, _) in _days().items():
            if services.IR16_FEAST not in ids:
                continue
            raw = register.pair_day(readings, ids)
            paired, extras = services.fifty_days(ids, *services.ir16(ids, *raw))
            midday = [x for x in raw[1] if x[0].line == services.IR16_MIDDAY_RUBRIC]
            kept = [x for x in extras if x[0].line == services.IR16_MIDDAY_RUBRIC]
            shipped = [e for e in data.entries(readings, ids)
                       if e.again and e.citation in feast
                       and e.assignment.service == "midday"]
            self.assertEqual(len(shipped), len(kept), ids)
            inferred = [e for e in data.entries(readings, ids)
                        if e.assignment and e.assignment.basis == "inferred"
                        and e.citation != services.IR17_READING]
            self.assertEqual(len(inferred),
                             sum(r is not None and r.basis == "inferred" for r in paired), ids)
            day = set(ids) & set(services.IR16_FIRST_OFFICE)
            if not day:
                fifty = bool(set(ids) & services.FIFTY_DAYS)
                self.assertEqual((len(midday), len(kept), inferred),
                                 (7, 0 if fifty else 7, []), ids)
                continue
            (d,) = day
            days[d] += n
            self.assertEqual((len(midday), kept), (7, []), ids)
            dropped += n * len(midday)
            self.assertTrue(all(e.citation in feast for e in inferred), ids)
            if inferred:
                moved[d] += n * len(inferred)
                moved_days += n
        self.assertEqual(dict(days), IR16_DAYS)
        self.assertEqual(dropped, IR16_DROPPED)
        self.assertEqual(dict(moved), IR16_MOVED)
        self.assertEqual((moved_days, sum(moved.values())), (67, 469))

    def test_the_days_in_2001_to_2027(self):
        data = ReadingServices.load()
        found, dropped, moved = set(), 0, 0
        for year in range(2001, 2028):
            day = datetime.date(year, 4, 7)
            r = engine.compute_armenian_lectionary(day)
            ids = set(r["ObservanceIds"])
            if not ids & set(services.IR16_FIRST_OFFICE):
                continue
            found.add(day)
            entries = data.entries(r["ReadingsList"], r["ObservanceIds"])
            self.assertFalse(any(e.again and e.assignment.service == "midday"
                                 for e in entries
                                 if e.citation in engine._ANNUNCIATION_PROPER_SERVED), day)
            dropped += 7
            moved += sum(x["basis"] == "inferred" for g in r["Services"]
                         for x in readings_of(g))
        self.assertEqual(found, IR16_DATES)
        self.assertEqual((dropped, moved), (21, 21))


class TestReadingsListIsInTheOfficesOrder(unittest.TestCase):
    """``ReadingsList`` lists a day's readings in the order of the offices (inferred-rules.md,
    "Reading order"): the order ``Services`` first reads them in. Stated here for the days
    whose readings all come from one printed day, and for Easter Monday to Thursday, whose
    morning Gospel the source lists after the Midday's Acts (p484.083-p485.084)."""

    def test_a_single_printed_days_readings_are_listed_as_they_are_read(self):
        register = services.Register()
        wrong = set()
        for (readings, ids), sv in _served_services().items():
            paired, _ = register.pair_day(readings, ids)
            if len({r.day for r in paired if r}) != 1 or ids in OUT_OF_LIST_ORDER:
                continue
            first = list(dict.fromkeys(r["index"] for r in _readings(sv)))
            if first != list(range(len(readings))):
                wrong.add(ids)
        self.assertEqual(wrong, set())

    def test_easter_monday_to_thursday_list_the_morning_gospel_first(self):
        gospels = {1: "Luke 24.1-12", 2: "Luke 24.13-35", 3: "Luke 24.36-40",
                   4: "Matthew 5.1-12"}
        days = 0
        for year in range(services.FIRST_YEAR, services.LAST_YEAR + 1):
            easter = engine.calculate_gregorian_easter(year)
            for offset, gospel in gospels.items():
                res = engine.compute_armenian_lectionary(
                    easter + datetime.timedelta(days=offset))
                readings, sv = res["ReadingsList"], res["Services"]
                morning = readings_of([g for g in sv if g["id"] == "morning"][0])
                # The morning office's last reading is the day's Gospel (after the
                # Annunciation's seven, when the feast falls on the day), and it is listed
                # before the Midday's first reading, the Acts.
                self.assertEqual(readings[morning[-1]["index"]], gospel, res["Date"])
                self.assertTrue(readings[morning[-1]["index"] + 1].startswith("Acts "),
                                res["Date"])
                first = list(dict.fromkeys(r["index"] for r in _readings(sv)))
                self.assertEqual(first, list(range(len(readings))), res["Date"])
                days += 1
        self.assertEqual(days, 2436)


# Inferred rule IR-17 (docs/sources/inferred-rules.md#ir-17; services.ir17) in 1924-2532:
# Palm Sunday's John 12.44-50 at the Opening of the Doors, one entry a day, on every Palm
# Sunday (592 alone, 17 with the Annunciation); 27 in 2001-2027.
IR17_DAYS = {("palm_sunday",): 592, ("palm_sunday", "annunciation_to_the_virgin"): 17}
IR17_DATES_2001_2027 = 27


class TestInferredRule17(unittest.TestCase):
    """IR-17: the Ճաշոց reads John 12.44-50 at the Opening of the Doors (Ճաշոց PDF
    p177.045-070); the print reads John 12.12-23 again there (p473.072-074), and keeps it."""

    def test_the_counts_in_1924_to_2532(self):
        register, data = services.Register(), ReadingServices.load()
        own = services.owners(_days(), register)
        days = Counter()
        for (readings, ids), (n, _) in _days().items():
            raw, _ = register.pair_day(readings, ids, own)
            paired = services.ir17(ids, readings, raw, register)
            added = [c for c, a, b in zip(readings, raw, paired) if a != b]
            if services.IR17_DAY not in ids:
                self.assertEqual(added, [], ids)
                continue
            self.assertEqual(added, [services.IR17_READING], ids)
            days[ids] += n
            got = [e for e in data.entries(readings, ids)
                   if e.citation == services.IR17_READING]
            self.assertEqual(len(got), 1, ids)
            a = got[0].assignment
            self.assertEqual((a.service, a.part, a.hour, a.basis),
                             ("evening", "opening_of_the_doors", 9, "inferred"), ids)
            # The print's door Gospel is still read, in the same part, before it.
            door = [e for e in data.entries(readings, ids)
                    if e.again and e.citation == "John 12.12-23"]
            self.assertEqual([(e.assignment.part, e.assignment.basis) for e in door],
                             [("opening_of_the_doors", "rubric")], ids)
        self.assertEqual(dict(days), IR17_DAYS)

    def test_the_days_in_2001_to_2027(self):
        n = 0
        for year in range(2001, 2028):
            day = engine.calculate_gregorian_easter(year) - datetime.timedelta(days=7)
            r = engine.compute_armenian_lectionary(day)
            self.assertIn(services.IR17_DAY, r["ObservanceIds"], day)
            k = r["ReadingsList"].index(services.IR17_READING)
            where = [(g["id"], x["part"]["id"], x["basis"]) for g in r["Services"]
                     for x in readings_of(g) if x["index"] == k]
            self.assertEqual(where, [("evening", "opening_of_the_doors", "inferred")], day)
            n += 1
        self.assertEqual(n, IR17_DATES_2001_2027)


# The Annunciation in the Fifty Days (printed, p487.037-038; services.fifty_days): its
# Midday re-read rows dropped, 7 a day. 267 days in 1924-2532, 12 in 2001-2027.
FIFTY_DAYS_DAYS, FIFTY_DAYS_DROPPED = 267, 1869
FIFTY_DAYS_DATES_2001_2027 = 12


class TestTheFiftyDaysMiddayIsTheResurrections(unittest.TestCase):
    """p487.037-038: «Իսկ ՚ի ճաշուն եւ յերեկոյին՝ սաղմոսք եւ գիրք եւ աւետարանք յարութեան
    են». In the Fifty Days the Annunciation's Midday repeat is not read; the feast's seven
    stay in the morning."""

    def test_the_counts_in_1924_to_2532(self):
        register, data = services.Register(), ReadingServices.load()
        feast = engine._ANNUNCIATION_PROPER_SERVED
        days = dropped = 0
        for (readings, ids), (n, first) in _days().items():
            if services.IR16_FEAST not in ids:
                continue
            first = datetime.date.fromisoformat(first)
            offset = (first - engine.calculate_gregorian_easter(first.year)).days
            fifty = bool(set(ids) & services.FIFTY_DAYS)
            self.assertEqual(fifty, 1 <= offset <= 49, ids)
            if not fifty:
                continue
            raw = register.pair_day(readings, ids)
            midday = [x for x in raw[1] if x[0].line == services.IR16_MIDDAY_RUBRIC]
            self.assertEqual(len(midday), 7, ids)
            entries = data.entries(readings, ids)
            self.assertFalse(any(e.again and e.citation in feast for e in entries), ids)
            self.assertEqual({e.assignment.service for e in entries
                              if e.citation in feast and e.assignment}, {"morning"}, ids)
            days += n
            dropped += n * len(midday)
        self.assertEqual((days, dropped), (FIFTY_DAYS_DAYS, FIFTY_DAYS_DROPPED))

    def test_the_days_in_2001_to_2027(self):
        found = 0
        for year in range(2001, 2028):
            r = engine.compute_armenian_lectionary(datetime.date(year, 4, 7))
            if not set(r["ObservanceIds"]) & services.FIFTY_DAYS:
                continue
            found += 1
            midday = next((g for g in r["Services"] if g["id"] == "midday"), None)
            self.assertNotIn("reread", {x["basis"] for x in readings_of(midday)}, year)
        self.assertEqual(found, FIFTY_DAYS_DATES_2001_2027)


# The Assumption's fourth and seventh days (printed, p524.087-093; services.nine_days): 609
# of each in 1924-2532, so 1,218 days, 54 in 2001-2027. Each serves five readings: the
# feast's morning Gospel, then its Midday's Book (the morning's three, p523.044) and Gospel.
NINE_DAYS_DAYS = 1218
NINE_DAYS_SHAPE = [("morning", None, [(0, None, "rubric")]),
                   ("midday", None, [(k, None, "rubric") for k in range(1, 5)])]
NINE_DAYS_READINGS = ["Luke 1.26-38", "Song of Solomon 4.9-15, Song of Solomon 9.6",
                      "Isaiah 7.10-16", "Galatians 3.29-4.7", "Luke 2.1-7"]


class TestTheAssumptionsNineDays(unittest.TestCase):
    """p524.087-093: «Առաւօտու երգ, սաղմոս, աւետարան, ճաշու ժամամուտ, շարական, գիրք եւ
    աւետարան այնք են, որք ՚ի վերոյ դրեցան». The fourth and seventh days repeat the feast's
    morning Gospel and its Midday's Book and Gospel, once each; not its Andastan, nor its
    evening at the tenth hour (p524.007-018), and the evenings have hymns only
    (p525.001-006)."""

    @staticmethod
    def shape(services_):
        return [(g["id"], g["hour"],
                 [(r["index"], r["part"] and r["part"]["id"], r["basis"])
                  for r in readings_of(g)]) for g in services_]

    def test_the_counts_in_1924_to_2532(self):
        register, days = services.Register(), 0
        for (readings, ids), (n, _) in _days().items():
            if not set(ids) & services.NINE_DAYS:
                continue
            self.assertEqual(len(ids), 1, ids)
            # Without the rubric the pairing gives them the feast's printed day, with its
            # morning Andastan and its evening re-read as extras.
            paired, extras = register.pair_day(readings, ids)
            self.assertEqual({r.day for r in paired}, {services.NINE_DAYS_FEAST_DAY}, ids)
            self.assertEqual(len(extras), 6, ids)
            self.assertEqual(self.shape(_served_services()[(readings, ids)]),
                             NINE_DAYS_SHAPE, ids)
            days += n
        self.assertEqual(days, NINE_DAYS_DAYS)

    def test_the_days_in_2026_and_2027(self):
        for day, sid in ((datetime.date(2026, 8, 19), "fourth_day_of_assumption"),
                         (datetime.date(2026, 8, 22), "seventh_day_of_assumption"),
                         (datetime.date(2027, 8, 18), "fourth_day_of_assumption"),
                         (datetime.date(2027, 8, 21), "seventh_day_of_assumption")):
            for language in ("en", "hy"):
                with self.subTest(day=day, language=language):
                    r = engine.compute_armenian_lectionary(day, language=language)
                    self.assertEqual(r["ObservanceIds"], [sid])
                    if language == "en":
                        self.assertEqual(r["ReadingsList"], NINE_DAYS_READINGS)
                    self.assertEqual(self.shape(r["Services"]), NINE_DAYS_SHAPE)

    def test_the_feast_keeps_its_services(self):
        r = engine.compute_armenian_lectionary(datetime.date(2026, 8, 16))
        self.assertEqual(r["ObservanceIds"], ["assumption_of_the_holy"])
        self.assertEqual([g["id"] for g in r["Services"]],
                         ["morning", "midday", "blessing_of_grapes", "evening"])
        self.assertEqual(sum(x["basis"] == "reread" for g in r["Services"]
                             for x in readings_of(g)), 6)


# Inferred rule IR-26 (docs/sources/inferred-rules.md#ir-26; services.ir26) in 1924-2532: on
# the days inferred rule IR-18 reads a feast of the Mother of God alone, the Midday reads the
# feast's readings again, all of them. (month, day, weekday) -> days: 521 days, 2,348 repeats.
IR26_DAYS = {(9, 8, 5): 88, (11, 21, 5): 88, (12, 9, 0): 86, (12, 9, 1): 88, (12, 9, 3): 86,
             (12, 9, 5): 85}
IR26_REPEATS = 2348
CONCEPTION_SERVED = ["Song of Solomon 6.3-8", "Malachi 3.1-2", "Galatians 3.24-29",
                     "Luke 1.39-56"]
# One day of each of the six kinds: its ObservanceIds, its readings (ReadingsList, unchanged
# by the rule) and its morning basis.
IR26_EXAMPLES = {
    datetime.date(2018, 9, 8): (  # the Birth of the Virgin on a Saturday
        ["feast_of_the_birth_of_st_mary"],
        ["Proverbs 31.29-31", "Isaiah 61.9-10", "Galatians 3.24-29", "Matthew 1.1-17"],
        "office_items"),
    datetime.date(2026, 11, 21): (  # the Presentation of the Virgin on a Saturday
        ["presentation_of_the_holy_mother"],
        ["Song of Solomon 1.1-11", "Proverbs 11.30-12.4", "Isaiah 52.7-10",
         "Zechariah 2.10-13", "Malachi 3.1-2", "2 Corinthians 6.16-7.1", "Luke 1.39-56"],
        "rubric"),
    datetime.date(2023, 12, 9): (  # the Conception on a Saturday
        ["feast_of_the_conception_of_st_mary"], CONCEPTION_SERVED, "rubric"),
    datetime.date(2024, 12, 9): (  # a Monday
        ["james_nisibis_fast_day_1", "feast_of_the_conception_of_st_mary"],
        CONCEPTION_SERVED, "rubric"),
    datetime.date(2025, 12, 9): (  # a Tuesday
        ["james_nisibis_fast_day_2", "feast_of_the_conception_of_st_mary"],
        CONCEPTION_SERVED, "rubric"),
    datetime.date(2021, 12, 9): (  # a Thursday
        ["feast_of_the_conception_of_st_mary"], CONCEPTION_SERVED, "rubric"),
}


def _ir26_midday(services_):
    """A day's IR-26 repeats: its Midday items with basis ``inferred``."""
    return [x for g in services_ if g["id"] == "midday" for x in readings_of(g)
            if x["basis"] == "inferred"]


class TestInferredRule26(unittest.TestCase):
    """IR-26: on IR-18's days the canon's Midday rubric, "the day's Book" (p527.086,
    p543.040-041, p546.017), has no day's readings to read, and the Midday reads the
    feast's again, as the Ճաշոց states for the Birth and the Presentation on a Saturday and
    the Conception on the days its list names (Ճաշոց PDF p655.071-072, p746.082-083,
    p770.049-051). A repeat is the morning reading's index again: ReadingsList and
    ReadingsRefs do not change."""

    @staticmethod
    def shape(services_):
        return TestTheEngineServesThem.shape(services_)

    def test_one_day_of_each_kind(self):
        for day, (ids, readings, basis) in IR26_EXAMPLES.items():
            for language in ("en", "hy"):
                with self.subTest(day=day, language=language):
                    r = engine.compute_armenian_lectionary(day, language=language)
                    self.assertEqual(r["ObservanceIds"], ids)
                    n = len(readings)
                    if language == "en":
                        self.assertEqual(r["ReadingsList"], readings)
                    self.assertEqual(len(r["ReadingsList"]), n)
                    self.assertEqual(len(r["ReadingsRefs"]), n)
                    self.assertEqual(self.shape(r["Services"]), [
                        ("morning", None, [(k, None, basis) for k in range(n)]),
                        ("midday", None, [(k, None, "inferred") for k in range(n)])])

    def test_the_lists_are_the_feasts_alone(self):
        # The repeats point at the readings the day already serves, and add nothing to
        # ReadingsList or ReadingsRefs: one entry per reading, each the morning's.
        for day, (_, readings, _) in IR26_EXAMPLES.items():
            r = engine.compute_armenian_lectionary(day)
            self.assertEqual([ref["citation"] for ref in r["ReadingsRefs"]], readings, day)
            morning = [x["index"] for x in readings_of(r["Services"][0])]
            self.assertEqual([x["index"] for x in _ir26_midday(r["Services"])], morning, day)

    def test_the_days_in_1924_to_2532(self):
        found, repeats = Counter(), 0
        for year in range(1924, 2533):
            for month, dom in ((9, 8), (11, 21), (12, 9)):
                day = datetime.date(year, month, dom)
                r = engine.compute_armenian_lectionary(day)
                again = _ir26_midday(r["Services"])
                if not again:
                    continue
                found[(month, dom, day.weekday())] += 1
                repeats += len(again)
                self.assertEqual([x["index"] for x in again],
                                 list(range(len(r["ReadingsList"]))), day)
        self.assertEqual(dict(found), IR26_DAYS)
        self.assertEqual(repeats, IR26_REPEATS)

    def test_no_other_kind_of_day_reads_a_midday_by_inference(self):
        days = 0
        for key, sv in _served_services().items():
            again = _ir26_midday(sv)
            if again:
                self.assertTrue(set(key[1]) & set(services.IR26_FEASTS), key[1])
                days += _days()[key][0]
        self.assertEqual(days, sum(IR26_DAYS.values()))

    def test_the_days_that_read_more_keep_their_midday(self):
        # The Friday (the day's pair at Midday, unresolved-conflicts.md section 8) and the
        # Wednesday of December 9 (the Wednesday's pair, IR-19 withdrawn 2026-12-27) have the
        # same ObservanceIds as an IR-26 day, or read the feast's four and then more: the
        # repeats are marked "last" and are not read there.
        for day in (datetime.date(2023, 9, 8), datetime.date(2022, 12, 9),
                    datetime.date(2026, 12, 9)):
            r = engine.compute_armenian_lectionary(day)
            self.assertEqual(_ir26_midday(r["Services"]), [], day)
            midday = [x for g in r["Services"] if g["id"] == "midday" for x in readings_of(g)]
            self.assertEqual([(x["index"], x["basis"]) for x in midday],
                             [(4, "rubric"), (5, "rubric")], day)

    def test_the_rule_applies_where_the_feast_is_read_alone(self):
        register = services.Register()
        own = services.owners(_days(), register)
        for (readings, ids), (n, first) in _days().items():
            feast = set(ids) & set(services.IR26_FEASTS)
            if not feast:
                continue
            paired, extras = register.pair_day(readings, ids, own)
            _, again = services.ir26(ids, readings, paired, extras)
            alone = all(r is not None and r.day == services.IR26_FEASTS[min(feast)][0]
                        for r in paired)
            self.assertEqual(len(again) - len(extras), len(readings) if alone else 0, ids)


class TestTheAnnunciationFollowsItsCanon(unittest.TestCase):
    """Every kind of day in 1924-2532 the Annunciation joins to a movable day: its readings
    take the place in the day's office that p487.009-036 gives them (IR-16 on the five days
    of p487.009-017), and the services are the day's, in the day's order
    (``engine._annunciation_service_order``)."""

    @classmethod
    def setUpClass(cls):
        feast = engine._ANNUNCIATION_PROPER_SERVED
        cls.days = []
        for (readings, ids), sv in _served_services().items():
            if "annunciation_to_the_virgin" not in ids:
                continue
            first = datetime.date.fromisoformat(_days()[(readings, ids)][1])
            offset = (first - engine.calculate_gregorian_easter(first.year)).days
            groups_ = {g["id"]: [("A" if readings[r["index"]] in feast else "D",
                                  r["part"] and r["part"]["id"],
                                  engine._readings_refs([readings[r["index"]]])[0]["kind"],
                                  r["basis"])
                                 for r in readings_of(g)] for g in sv}
            cls.days.append((offset, ids, [g["id"] for g in sv], groups_))

    @staticmethod
    def runs(rows):
        tags = [t for t, *_ in rows]
        return "".join(t for k, t in enumerate(tags) if k == 0 or tags[k - 1] != t)

    def test_every_offset_is_covered(self):
        offsets = {o for o, _, _, _ in self.days}
        self.assertTrue(ANN_FEAST_FIRST | ANN_DAY_FIRST | {ANN_WORLD_CHURCH_SUNDAY, -14}
                        <= offsets)
        # Apr 7 falls at most 16 days after Easter (Easter on Mar 22).
        self.assertTrue(set(range(1, 17)) <= offsets)

    def test_the_feast_before_the_day_on_palm_sunday_and_the_great_days(self):
        # p487.009-017: «յառաջ քան զօրհնութիւնն … եւ ապա զգիրքն եւ զաւետարանն կարդա … Եւ
        # ապա սկսեա՛ զաւուր պատշաճն». IR-16: once, at the start of the day's first office;
        # where that is the night vigil, which their own rows do not give them, the basis
        # is "inferred".
        found = set()
        for offset, ids, order, groups_ in self.days:
            if offset not in ANN_FEAST_FIRST:
                continue
            found.add(offset)
            first = ANN_FIRST_OFFICE[offset]
            self.assertEqual(order[0], first, ids)
            rows = groups_[first]
            self.assertEqual([t for t, *_ in rows[:7]], ["A"] * 7, ids)
            self.assertEqual({b for *_, b in rows[:7]},
                             {"inferred" if first == "night" else "rubric"}, ids)
            # The night holds the feast alone where the day's night serves no reading.
            self.assertEqual(self.runs(rows), "AD" if offset in (-3, -2) else "A", ids)
            # Read once: no other group reads a feast reading.
            for sid, rows_ in groups_.items():
                if sid != first:
                    self.assertNotIn("A", self.runs(rows_), (ids, sid))
        self.assertEqual(found, ANN_FEAST_FIRST)

    def test_only_ir_16_and_ir_17_read_inferred(self):
        # IR-17 adds the day's own John 12.44-50 on Palm Sunday (-7).
        for offset, ids, _, groups_ in self.days:
            moved = [t for rows in groups_.values() for t, *_, b in rows if b == "inferred"]
            self.assertEqual(moved, (["A"] * 7 if ANN_FIRST_OFFICE.get(offset) == "night"
                                     else []) + (["D"] if offset == -7 else []), ids)

    def test_the_day_before_the_feast_on_lazarus_saturday_and_great_mon_to_wed(self):
        # p487.017-028: the day's Blessing, Book and Gospel, «Եւ ապա սկսեա՛ զտօն Աւետեացն».
        # The Sixth Sunday of Lent (-14) reads its morning Gospel first too (IR-5).
        for offset, ids, _, groups_ in self.days:
            if offset in ANN_DAY_FIRST | {-14}:
                self.assertEqual(self.runs(groups_["morning"]), "DA", ids)

    def test_the_fifty_days_read_the_days_gospel_after_the_feasts(self):
        # p487.028-031: «զաւուր աւետարանն յետ Աւետեաց գրքոյն եւ աւետարանին կարդա». Only
        # Books of the day come before the feast (the Saturday of Easter week, p486.018-026).
        for offset, ids, _, groups_ in self.days:
            if offset < 1 or offset == ANN_WORLD_CHURCH_SUNDAY:
                continue
            morning = groups_["morning"]
            self.assertIn(self.runs(morning), {"AD", "DAD"}, ids)
            before = [k for t, _, k, _ in morning[:[t for t, *_ in morning].index("A")]]
            self.assertNotIn("gospel", before, ids)
            self.assertEqual(morning[-1][2], "gospel", ids)

    def test_the_sunday_of_the_world_church(self):
        # p487.031-036: after the feast's Gospel, the Andastan's Book and Gospel, then the
        # Andastan, then the day's Gospel.
        found = False
        for offset, ids, _, groups_ in self.days:
            if offset != ANN_WORLD_CHURCH_SUNDAY:
                continue
            found = True
            morning = groups_["morning"]
            self.assertEqual(self.runs(morning), "AD", ids)
            day = [(p, k) for t, p, k, _ in morning if t == "D"]
            self.assertEqual(day[-1], (None, "gospel"), ids)
            self.assertTrue(all(p == "blessing_of_the_fields" for p, _ in day[:-1]), ids)
            self.assertIn("gospel", [k for _, k in day[:-1]], ids)
        self.assertTrue(found)

    def test_a_lenten_weekday_reads_the_feast_alone(self):
        for offset, ids, _, groups_ in self.days:
            if offset < -8 and offset != -14:
                self.assertEqual({g: self.runs(rows) for g, rows in groups_.items()},
                                 {"morning": "A", "midday": "A"}, ids)

    def test_the_services_are_the_days_in_the_days_order(self):
        orders = {o: order for o, _, order, _ in self.days}
        # Great Friday's night vigil (p477.004) before the morning, and no Midday: IR-16
        # drops the feast's, and the Crucifixion is the day's (p478.037).
        self.assertEqual(orders[-2], ["night", "morning", "crucifixion", "burial"])
        # Great Thursday's Absolution at the third hour (p474.087) before the Midday at the
        # sixth (p475.086).
        self.assertEqual(orders[-3],
                         ["morning", "absolution_of_penitents", "midday", "washing_of_feet"])
        # Great Saturday: the Ճրագալոյց, then the pre-feast office after its Liturgy
        # (p480.084-093).
        self.assertEqual(orders[-1], ["night", "morning", "lamplighting", "prefeast"])
        # Palm Sunday's night vigil (p471.041) holds the feast alone (IR-16).
        self.assertEqual(orders[-7], ["night", "morning", "midday", "evening"])
        # Easter's vigil (p483.003) holds the feast; its own readings are the register's
        # morning (p483.008).
        self.assertEqual(orders[0], ["night", "morning", "midday", "evening"])
        for offset in (-6, -5, -4):
            self.assertEqual(orders[offset], ["morning", "midday", "evening"], offset)


class TestTheEngineServesThem(unittest.TestCase):
    """``Services`` on single days, through ``compute_armenian_lectionary``."""

    @staticmethod
    def result(day, language="en"):
        return engine.compute_armenian_lectionary(day, language=language)

    @staticmethod
    def shape(services_):
        """``[(id, hour, [(index, part id, basis)])]``."""
        return [(g["id"], g["hour"],
                 [(r["index"], r["part"] and r["part"]["id"], r["basis"])
                  for r in readings_of(g)]) for g in services_]

    def test_a_simple_day(self):
        r = self.result(datetime.date(2026, 6, 1))
        self.assertEqual(r["Services"], [
            {"id": "midday", "name": "Midday Office", "hour": None,
             "items": [{"type": "psalm", "index": 0, "part": None, "basis": "rubric",
                        "status": "printed", "rules": [],
                        "lines": ["p507.002-003", "p507.001", "p506.072"]}]
             + [{"type": "reading", "index": k, "part": None, "basis": "rubric",
                 "status": "printed", "rules": [], "lines": [line, "p507.001", "p506.072"]}
                for k, line in enumerate(("p507.003-004", "p507.005-006", "p507.007-008",
                                          "p507.009-010"))]}])

    def test_varag_and_the_discovery_read_the_mornings_at_midday(self):
        # After «Ճաշու ժամամուտ» (p536.003, p539.075) the print reads the morning's psalm,
        # book and gospel again: «Սաղ. գիրք եւ աւետարան առաւօտեանքն են» (p536.005-006,
        # Varag) and «Սաղմոս, գիրք, եւ աւետարան առաւօտեանքն են» (p539.077-078, the
        # Discovery of the Cross). The repeats add nothing to ReadingsList.
        for day, feast in ((datetime.date(2027, 9, 26), "feast_of_the_holy_cross_of_varag"),
                           (datetime.date(2027, 10, 24), "discovery_of_the_holy_cross")):
            for language in ("en", "hy"):
                with self.subTest(day=day, language=language):
                    r = self.result(day, language)
                    self.assertIn(feast, r["ObservanceIds"])
                    self.assertEqual(len(r["ReadingsList"]), 4)
                    self.assertEqual(self.shape(r["Services"]), [
                        ("morning", None, [(k, None, "rubric") for k in range(4)]),
                        ("midday", None, [(k, None, "reread") for k in range(4)])])

    def test_the_client_loop(self):
        r = self.result(datetime.date(2026, 4, 5))
        got = [(s["id"], ref["citation"]) for s in r["Services"] for x in readings_of(s)
               for ref in [r["ReadingsRefs"][x["index"]]]]
        self.assertEqual(got[0], ("morning", "John 20.1-18"))
        self.assertEqual(got[-1], ("evening", "John 20.19-25"))

    def test_easter(self):
        r = self.result(datetime.date(2026, 4, 5))
        self.assertEqual(len(r["ReadingsRefs"]), len(r["ReadingsList"]))
        self.assertEqual(r["ReadingsRefs"][0]["kind"], "gospel")
        P, B, R, D = "procession", "blessing_of_the_fields", "requiem", "dismissal"
        self.assertEqual(self.shape(r["Services"]), [
            ("morning", None, [(0, None, "office_items")]
             + [(k, P, "office_items") for k in range(1, 7)]
             + [(7, B, "office_items"), (8, R, "office_items")]),
            ("midday", None, [(9, None, "rubric"), (2, None, "rubric")]),
            ("evening", 10, [(1, None, "rubric"), (10, None, "rubric"), (0, P, "rubric"),
                             (11, R, "rubric"), (12, B, "rubric"), (13, D, "rubric")]),
        ])

    def test_great_friday(self):
        # The source serves Jeremiah 11.18-12.8 and Isaiah 52.13-53.12 twice: two readings
        # each, one in the Crucifixion service and one in the Burial.
        r = self.result(datetime.date(2026, 4, 3))
        shape = self.shape(r["Services"])
        self.assertEqual([(s, h) for s, h, _ in shape],
                         [("night", None), ("morning", None), ("crucifixion", 6),
                          ("burial", 10)])
        self.assertEqual(sum(len(rs) for _, _, rs in shape), len(r["ReadingsList"]))
        crucifixion = [r["ReadingsList"][k] for k, _, _ in shape[2][2]]
        burial = [r["ReadingsList"][k] for k, _, _ in shape[3][2]]
        for c in ("Jeremiah 11.18-12.8", "Isaiah 52.13-53.12"):
            self.assertIn(c, crucifixion)
            self.assertIn(c, burial)

    def test_the_annunciation_on_great_friday(self):
        # p487.009-017 and IR-16: the feast's readings once, at the opening of the day's
        # first office, the night vigil (p477.004), then the vigil's own; the morning
        # (p477.089) reads the day's; no Midday.
        r = self.result(datetime.date(2023, 4, 7))
        shape = self.shape(r["Services"])
        self.assertEqual([s for s, _, _ in shape],
                         ["night", "morning", "crucifixion", "burial"])
        self.assertEqual(shape[0][2], [(k, None, "inferred") for k in range(7)]
                         + [(k, None, "rubric") for k in range(7, 13)])
        self.assertEqual(shape[1][2], [(13, None, "rubric")])
        self.assertEqual(r["ReadingsList"][13], "John 18.28-19.16")
        self.assertEqual(sum(len(rs) for _, _, rs in shape), len(r["ReadingsList"]))

    def test_the_annunciation_on_great_thursday(self):
        # Great Thursday, Easter 2039-04-10: the day's Midday at the sixth hour (p475.086);
        # the feast's Midday repeat is dropped (IR-16).
        r = self.result(datetime.date(2039, 4, 7))
        self.assertIn("great_thursday", r["ObservanceIds"])
        self.assertEqual([(s, h) for s, h, _ in self.shape(r["Services"])],
                         [("morning", None), ("absolution_of_penitents", 3), ("midday", 6),
                          ("washing_of_feet", 10)])

    def test_merge_days(self):
        # A service the day comes back to merges into its first group, and only on these
        # days in 2001-2027 (MERGED_DATES: none today).
        data = ReadingServices.load()
        for year in range(2001, 2028):
            day = datetime.date(year, 4, 7)
            r = self.result(day)
            seq = [e.assignment.service
                   for e in data.entries(r["ReadingsList"], r["ObservanceIds"])
                   if e.assignment]
            runs = [s for k, s in enumerate(seq) if k == 0 or seq[k - 1] != s]
            self.assertEqual(len(runs) != len(set(runs)), day in MERGED_DATES, day)
        r = self.result(datetime.date(2002, 4, 7))
        self.assertEqual([s for s, _, _ in self.shape(r["Services"])],
                         ["morning", "midday", "evening"])

    def test_a_reading_read_twice_in_one_service(self):
        # Palm Sunday's evening reads John 12.12-23 at the door and again after the
        # Andastan (p472.029, p473.072): its index appears twice in one group.
        r = self.result(datetime.date(2026, 3, 29))
        evening = next(g for g in r["Services"] if g["id"] == "evening")
        indexes = [x["index"] for x in readings_of(evening)]
        twice = [k for k in set(indexes) if indexes.count(k) > 1]
        self.assertEqual([r["ReadingsList"][k] for k in twice], ["John 12.12-23"])

    def test_no_reading_is_left_with_no_service(self):
        # The two readings that had none: Palm Sunday's John 12.44-50 (IR-17) and
        # Etchmiadzin's evening Gospel, now Matthew 24.27-35 as printed.
        for day in (datetime.date(2026, 3, 29), datetime.date(2026, 6, 7)):
            r = self.result(day)
            self.assertNotIn(None, [g["id"] for g in r["Services"]], day)

    def test_palm_sundays_doors(self):
        # After the Andastan, the Opening of the Doors (p472.036-p473.076): the print's
        # John 12.12-23 again at the bema (p473.072-074, a rubric), then John 12.44-50,
        # the Ճաշոց's door Gospel (IR-17, inferred).
        for language, doors in (("en", "Opening of the Doors"), ("hy", "Դռնբացէք")):
            r = self.result(datetime.date(2026, 3, 29), language)
            evening = next(g for g in r["Services"] if g["id"] == "evening")
            self.assertEqual(evening["hour"], 9)
            tail = [(r["ReadingsRefs"][x["index"]]["citation"],
                     x["part"] and x["part"]["id"], x["basis"])
                    for x in readings_of(evening)[-3:]]
            self.assertEqual(tail, [
                ("Matthew 24.27-35", "blessing_of_the_fields", "rubric"),
                ("John 12.12-23", "opening_of_the_doors", "rubric"),
                ("John 12.44-50", "opening_of_the_doors", "inferred")])
            self.assertEqual(readings_of(evening)[-1]["part"]["name"], doors)

    def test_daniel_is_one_reading_as_printed(self):
        # The print reads Daniel 3:1-90 as one reading at the lamplighting of the eve of the
        # Theophany (p550.066-067) and of Great Saturday (p480.060-065), in place of the
        # source's composite "Daniel 3.1-23, Azariah. 1-68" (maintainer, 2026-12-22).
        for day in (datetime.date(2026, 1, 5), datetime.date(2026, 4, 4)):
            for lang in ("en", "hy"):
                r = self.result(day, lang)
                (k,) = [i for i, ref in enumerate(r["ReadingsRefs"])
                        if ref["book"] == "Daniel"]
                ref = r["ReadingsRefs"][k]
                self.assertEqual(ref["citation"], "Daniel 3.1-90", (day, lang))
                self.assertEqual((ref["start_chapter"], ref["start_verse"],
                                  ref["end_chapter"], ref["end_verse"], ref["kind"]),
                                 (3, 1, 3, 90, "old_testament"))
                self.assertEqual(ref["ranges"], [
                    {"book": "Daniel", "start_chapter": 3, "start_verse": 1,
                     "end_chapter": 3, "end_verse": 90}])
                self.assertNotIn("Azariah", " ".join(r["ReadingsList"]))
                (group,) = [g for g in r["Services"] if k in
                            [x["index"] for x in readings_of(g)]]
                self.assertEqual((group["id"], group["hour"]), ("lamplighting", 9))

    def test_great_saturdays_pre_feast_gospel(self):
        # After the Ճրագալոյց Liturgy's Matthew 28.1-20 the print opens the pre-feast office
        # and reads Matthew 28.16-20, its only reading (p480.084-093): the day's last
        # reading, in a last group of its own. The source lacks it; it is added on read
        # (dev/source_corrections.apply_great_saturday_prefeast). 2007-04-07 is the
        # Annunciation on Great Saturday, whose seven come first (IR-16).
        for day, n in ((datetime.date(2026, 4, 4), 16), (datetime.date(2007, 4, 7), 23)):
            for lang in ("en", "hy"):
                with self.subTest(day=day, language=lang):
                    r = self.result(day, lang)
                    self.assertEqual(r["Source"], "validated-table")
                    self.assertEqual(len(r["ReadingsList"]), n)
                    refs = r["ReadingsRefs"]
                    self.assertEqual([x["citation"] for x in refs[-2:]],
                                     ["Matthew 28.1-20", "Matthew 28.16-20"])
                    self.assertEqual(refs[-1]["kind"], "gospel")
                    self.assertEqual(refs[-1]["printed"], "Matthew 28.16-20")
                    # The register's day-independent entry (p480.092-093): the KJV lacks
                    # a plus the 1895 has in 28:18, Nor Ejmiatsin has it.
                    self.assertEqual([(a["numbering"], a["fit"]) for a in refs[-1]["alignment"]],
                                     [("kjv", "partial")] if lang == "en" else [("ne", "exact")])
                    self.assertEqual(
                        r["ReadingsList"][-1],
                        "Matthew 28.16-20" if lang == "en"
                        else "Աւետարան ըստ Մատթէոսի 28.16-20")
                    shape = self.shape(r["Services"])
                    self.assertEqual([s for s, _, _ in shape][-2:],
                                     ["lamplighting", "prefeast"])
                    self.assertEqual(shape[-1], ("prefeast", None, [(n - 1, None, "rubric")]))
                    self.assertIn(n - 2, [k for k, _, _ in shape[-2][2]])

    def test_the_saturday_of_easter_weeks_evening_gospel(self):
        # The evening reads John 21.1-14 after its first psalm, then at the dismissal the
        # Midday's John 21.15-25 again (p486.041-053). The source lacks the first; it is
        # added on read (dev/source_corrections.apply_easter_saturday_evening). 2018-04-07
        # is the Annunciation on that Saturday, whose seven come after the Beheading's
        # four Books (p487.028-031).
        for day, n in ((datetime.date(2026, 4, 11), 9), (datetime.date(2027, 4, 3), 9),
                       (datetime.date(2018, 4, 7), 16)):
            for lang in ("en", "hy"):
                with self.subTest(day=day, language=lang):
                    r = self.result(day, lang)
                    self.assertEqual(len(r["ReadingsList"]), n)
                    refs = r["ReadingsRefs"]
                    self.assertEqual([x["citation"] for x in refs[-2:]],
                                     ["John 21.15-25", "John 21.1-14"])
                    self.assertEqual(refs[-1]["printed"], "John 21.1-14")
                    self.assertEqual(
                        r["ReadingsList"][-1],
                        "John 21.1-14" if lang == "en"
                        else "Աւետարան ըստ Յովհաննէսի 21.1-14")
                    shape = self.shape(r["Services"])
                    self.assertEqual([s for s, _, _ in shape][-2:], ["midday", "evening"])
                    self.assertEqual(shape[-1], ("evening", None, [
                        (n - 1, None, "rubric"), (n - 2, "dismissal", "rubric")]))
                    self.assertEqual(shape[-2][2][-1], (n - 2, None, "rubric"))

    def test_the_bun_barekendans_myrrhbearers_gospel(self):
        # After the Blessing the print cites the Myrrhbearers' Gospel, Matthew 27.57-61
        # (p466.044-047), then the morning Gospel (p466.054-056): both at the morning
        # office, the first by IR-13. The source lacks it; it is put first on read
        # (dev/source_corrections.apply_bun_barekendan_myrrhbearers). On the Presentation
        # (IR-7, 2021-02-14) it follows the feast's four night Gospels, where the canon's
        # Sunday clause reads one (p463.045-047).
        for day, at, n in ((datetime.date(2026, 2, 15), 0, 5),
                           (datetime.date(2027, 2, 7), 0, 5),
                           (datetime.date(2021, 2, 14), 4, 18)):
            for lang in ("en", "hy"):
                with self.subTest(day=day, language=lang):
                    r = self.result(day, lang)
                    self.assertEqual(len(r["ReadingsList"]), n)
                    refs = r["ReadingsRefs"]
                    self.assertEqual(refs[at]["citation"], "Matthew 27.57-61")
                    self.assertEqual(refs[at]["kind"], "gospel")
                    self.assertEqual(
                        r["ReadingsList"][at],
                        "Matthew 27.57-61" if lang == "en"
                        else "Աւետարան ըստ Մատթէոսի 27.57-61")
                    shape = self.shape(r["Services"])
                    morning = [g for g in shape if g[0] == "morning"]
                    self.assertEqual(len(morning), 1)
                    self.assertEqual(morning[0][2][0], (at, None, "office_items"))
                    if at == 0:
                        self.assertEqual(shape[0], ("morning", None, [
                            (0, None, "office_items"), (1, None, "rubric")]))
                        self.assertEqual(refs[1]["citation"], "Matthew 6.22-7.27")
                    else:
                        self.assertEqual(shape[0][0], "night")
                        self.assertNotIn("Matthew 6.22-7.27",
                                         [x["citation"] for x in refs])

    def test_names_are_in_the_language_and_nothing_else_is(self):
        def unnamed(services_):
            return [{**g, "name": None,
                     "items": [{**x, "part": x["part"] and x["part"]["id"]}
                               for x in g["items"]]} for g in services_]
        day = datetime.date(2026, 4, 5)
        en, hy = self.result(day), self.result(day, "hy")
        self.assertEqual((hy["Services"][0]["id"], hy["Services"][0]["name"]),
                         ("morning", "Առաւօտեան ժամ"))
        self.assertEqual(unnamed(en["Services"]), unnamed(hy["Services"]))
        self.assertNotEqual(en["Services"], hy["Services"])
        # ReadingsRefs' ``alignment`` alone follows the language (KJV / Nor Ejmiatsin).
        self.assertEqual([{k: v for k, v in x.items() if k != "alignment"}
                          for x in en["ReadingsRefs"]],
                         [{k: v for k, v in x.items() if k != "alignment"}
                          for x in hy["ReadingsRefs"]])

    def test_without_the_data_every_reading_is_in_one_last_group(self):
        saved = engine._READING_SERVICES
        engine._READING_SERVICES = ReadingServices()
        try:
            r = self.result(datetime.date(2026, 4, 5))
            self.assertEqual(r["Services"], [
                {"id": None, "name": None, "hour": None,
                 "items": [{"type": "reading", "index": k, "part": None, "basis": None,
                            "status": None, "rules": None, "lines": None}
                           for k in range(len(r["ReadingsList"]))]}])
        finally:
            engine._READING_SERVICES = saved

    def test_the_reserved_names_are_served_nowhere(self):
        # Reserved (README, forward compatibility; tonatsooyts-reading-services.md):
        # ``Calendar`` at the top level for facts about the date. From 3.1.0 (#81) ``lines``
        # is served on items, in a ``correction`` and in ``Basis`` entries; ``rule`` only as
        # a ``Basis`` entry's key; ``rules`` on items. No response may use one of them
        # anywhere else. ``Psalms``, reserved in 3.0.0, is served at the top level only.
        def keys(value, where=()):
            if isinstance(value, dict):
                for k, v in value.items():
                    yield k, where
                    yield from keys(v, (*where, k))
            elif isinstance(value, list):
                for v in value:
                    yield from keys(v, where)

        def allowed(key, where):
            if key == "Psalms":
                return where == ()
            if key == "Calendar":
                return False
            if key == "lines":
                return where in (("Services", "items"), ("Basis",)) or where[-1:] == (
                    "correction",)
            if key == "rule":
                return where == ("Basis",)
            if key == "rules":
                return where == ("Services", "items")
            return True
        for year in (2026, 2027):
            day = datetime.date(year, 1, 1)
            while day.year == year:
                for language in ("en", "hy"):
                    r = self.result(day, language)
                    self.assertIn("Psalms", r)
                    used = {(k, w) for k, w in keys(r) if not allowed(k, w)}
                    self.assertEqual(used, set(), (day, language))
                day += datetime.timedelta(days=1)

    def test_a_day_with_no_readings_has_no_services(self):
        for year in range(2026, 2028):
            day = datetime.date(year, 1, 1)
            while day.year == year:
                r = self.result(day)
                if not r["ReadingsList"]:
                    self.assertEqual(r["Services"], [], day)
                    return
                day += datetime.timedelta(days=1)
        self.fail("no day without readings in 2026-2027")


if __name__ == "__main__":
    unittest.main()
