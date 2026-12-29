"""The basis of each reading (#81, 3.1.0; ``docs/sources/basis-design.md``).

Every ``Services`` item carries ``status``, ``rules`` and ``lines``; every entry that
carries ``printed`` (``ReadingsRefs``, ``Psalms``, ``OfficeGospels``) carries
``correction``; the day's top-level ``Basis`` lists what no item can carry. Its cases and
their explanations are ``docs/sources/basis-cases.tsv``, projected to
``armenian_lectionary/data/basis_cases.json`` (``python -m dev.print_pass.basis``).

``TestTheRegister`` needs nothing and sweeps nothing: the register against
``inferred-rules.md``'s table and every ``rules`` column, and its projection.
``TestEveryDay`` sweeps every day of 1924-2532 (English) and 2001-2027 (Armenian) once, in
parallel: the shape, the status rule, one case per rule, every inferred-rule day and every
rule of an item named in ``Basis``, the Healing Gospel's IR-32, each case's ``days``, and
that dropping ``Basis`` and the new keys gives the responses ``main`` served before the
build (``tests/data/basis_prebuild_digests.json``). ``TestThinInstalls`` and
``TestTheDays`` pin the degraded installs and the design's five days.

The pre-build digests are a record of 3.1.0's other changes too: a change that alters what
is served must re-record them, with ``python -m tests.test_basis --record``, after checking
that the change is the only difference.
"""
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import unittest
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from armenian_lectionary import engine  # noqa: E402
from armenian_lectionary.basis import BasisCases  # noqa: E402
from armenian_lectionary.reading_services import ReadingServices  # noqa: E402
from dev.print_pass import basis as register  # noqa: E402

FIRST, LAST = 1924, 2532
HY_FIRST, HY_LAST = 2001, 2027
DIGESTS = os.path.join(REPO, "tests", "data", "basis_prebuild_digests.json")
SOURCES = os.path.join(REPO, "docs", "sources")
ITEM_KEYS = ("status", "rules", "lines")
STATUSES = ("printed", "inferred", "provisional")
ENTRY_KEYS = {
    "print": ["kind", "case", "status", "about", "ref", "observances", "lines", "text"],
    "rule": ["kind", "rule", "case", "status", "about", "observances", "lines", "omitted",
             "text"],
    "conflict": ["kind", "case", "about", "ref", "lines", "text"],
}
CORRECTION_KEYS = ["how", "status", "as_printed", "lines", "ref"]
# The items whose basis names a rule (README, Services): they must name it in ``rules``.
RULE_BASES = ("office_items", "default", "inferred")


def stripped(r: dict) -> dict:
    """The response without ``Version`` and what #81 adds."""
    r = {k: v for k, v in r.items() if k not in ("Version", "Basis")}
    for key in ("ReadingsRefs", "Psalms", "OfficeGospels"):
        r[key] = [{k: v for k, v in e.items() if k != "correction"} for e in r.get(key, [])]
    r["Services"] = [{**g, "items": [{k: v for k, v in it.items() if k not in ITEM_KEYS}
                                     for it in g["items"]]} for g in r.get("Services", [])]
    return r


def day_digest(r: dict) -> str:
    return hashlib.sha256(json.dumps(stripped(r), ensure_ascii=False).encode()).hexdigest()[:20]


def expected_status(rules, correction, cases: BasisCases):
    if rules is None:
        return None
    if any(cases.rule_status(x) == "provisional" for x in rules):
        return "provisional"
    if rules or (correction and correction["status"] == "inferred"):
        return "inferred"
    return "printed"


def check_day(d: datetime.date, r: dict, cases: BasisCases, language: str) -> list:
    """What is wrong with ``r``'s basis: [] if nothing."""
    out = []
    basis = r["Basis"]
    if not isinstance(basis, list):
        return [f"{d}: Basis {basis!r}"]
    for key in ("ReadingsRefs", "Psalms", "OfficeGospels"):
        for e in r[key]:
            keys = list(e)
            if "correction" not in keys or keys.index("correction") != keys.index("printed") + 1:
                out.append(f"{d}: {key} entry without correction after printed")
            elif e["correction"] is not None and list(e["correction"]) != CORRECTION_KEYS:
                out.append(f"{d}: {key} correction keys {list(e['correction'])}")
    # Basis: keys per kind, order, one case per rule.
    by_rule = Counter(e["rule"] for e in basis if e["kind"] == "rule")
    if any(n > 1 for n in by_rule.values()):
        out.append(f"{d}: two cases of one rule {by_rule}")
    if [cases.sort_key(e) for e in basis] != sorted(cases.sort_key(e) for e in basis):
        out.append(f"{d}: Basis out of order")
    for e in basis:
        want = [k for k in ENTRY_KEYS[e["kind"]]
                if k not in ("observances", "omitted") or k in e]
        want += ["text_language"] if "text_language" in e else []
        if list(e) != want:
            out.append(f"{d}: {e['case']} keys {list(e)}")
        c = cases.cases[e["case"]]
        if e["text"] != (c.get(language) or c["en"]) or (
                ("text_language" in e) != (not c.get(language))):
            out.append(f"{d}: {e['case']} text")
        if not all(isinstance(x, str) and x for x in e["lines"]):
            out.append(f"{d}: {e['case']} lines")
        for key in ("observances", "omitted"):
            if key in e and not e[key]:
                out.append(f"{d}: {e['case']} empty {key}")
    # Items: the keys, the status rule, each rule named in Basis.
    for g in r["Services"]:
        for it in g["items"]:
            if list(it)[-3:] != list(ITEM_KEYS):
                out.append(f"{d}: item keys {list(it)}")
                continue
            if it["status"] not in STATUSES or not isinstance(it["rules"], list):
                out.append(f"{d}: item {it}")
                continue
            if not it["lines"] and not it["rules"]:
                out.append(f"{d}: an item with no lines and no rule: {it}")
            if it["basis"] in RULE_BASES and not it["rules"]:
                out.append(f"{d}: unlabelled {it['basis']} item {it}")
            corr = (r["ReadingsRefs"][it["index"]]["correction"]
                    if it["type"] == "reading" else None)
            if it["status"] != expected_status(it["rules"], corr, cases):
                out.append(f"{d}: status {it}")
            for x in it["rules"]:
                if x not in by_rule:
                    out.append(f"{d}: {x} on an item, not in Basis")
            if it["type"] == "office_gospel":
                kind = r["OfficeGospels"][it["index"]]["kind"]
                if kind == "healing" and (it["status"], it["rules"]) != ("printed", []):
                    out.append(f"{d}: a served Healing Gospel {it}")
    # Every inferred-rule day names its Note's rule.
    if r.get("Confidence") == "inferred-rule":
        rule = re.search(r"IR-\d+", r["Note"]).group(0)
        if rule not in by_rule:
            out.append(f"{d}: {rule} (Note) not in Basis")
    # IR-32: every Sunday where the Healing Gospel gives way, but to a dominical feast.
    og = engine._OFFICE_GOSPELS
    kinds = [e["kind"] for e in r["OfficeGospels"]]
    ir32 = [e for e in basis if e["kind"] == "rule" and e["rule"] == "IR-32"]
    withheld = (d.weekday() == 6 and "healing" not in kinds
                and not any(g["id"] is None for g in r["Services"])
                and not set(r["ObservanceIds"]) & (og.yields_to - og.yields_by_ir32))
    if withheld:
        want = [og.entries[og.healing[r["Mode"]["Number"] % 4]]["printed"]]
        if len(ir32) != 1 or ir32[0].get("omitted") != want:
            out.append(f"{d}: the Healing Gospel withheld, IR-32 {ir32}")
    elif ir32:
        out.append(f"{d}: IR-32 where the Healing Gospel is not withheld")
    return out


def sweep_year(args):
    year, language = args
    cases = engine._BASIS
    days, problems, lines = Counter(), [], []
    d = datetime.date(year, 1, 1)
    while d.year == year:
        r = engine.compute_armenian_lectionary(d, language=language)
        problems += check_day(d, r, cases, language)
        days.update(e["case"] for e in r["Basis"] or ())
        lines.append(f"{d.isoformat()}\t{day_digest(r)}\n")
        d += datetime.timedelta(days=1)
    digest = hashlib.sha256("".join(lines).encode()).hexdigest()[:32]
    return year, days, problems[:20], digest


def sweep(first: int, last: int, language: str) -> dict:
    with ProcessPoolExecutor() as pool:
        return {y: rest for y, *rest in pool.map(
            sweep_year, [(y, language) for y in range(first, last + 1)], chunksize=4)}


def read_tsv(name: str) -> list[dict]:
    with open(os.path.join(SOURCES, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def rules_table() -> dict:
    """``inferred-rules.md``'s table: ``{IR-n: status cell}``."""
    out = {}
    with open(os.path.join(SOURCES, "inferred-rules.md"), encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\| (IR-\d+) \| .* \| (.*) \|$", line.rstrip("\n"))
            if m:
                out[m.group(1)] = m.group(2)
    return out


def anchor(heading: str) -> str:
    """GitHub's anchor for a markdown heading."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


class TestTheRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = register.read()
        cls.by_rule = {}
        for r in cls.rows:
            if r["rule"]:
                cls.by_rule.setdefault(r["rule"], []).append(r)

    def test_the_register_is_well_formed(self):
        self.assertEqual(register.check(self.rows), [])

    def test_the_projection_is_current(self):
        with open(register.JSON, encoding="utf-8") as f:
            self.assertEqual(f.read(), register.render_json(register.projection(self.rows)),
                             "run python -m dev.print_pass.basis")

    def test_every_adopted_rule_has_a_case_and_its_status(self):
        table = rules_table()
        self.assertEqual(len(table), 33)
        for rule, status in table.items():
            cases = self.by_rule.get(rule, [])
            if (rule in ("IR-0", "IR-6") or not status.startswith("adopted")
                    or "**withdrawn**" in status):
                # No served day rests on IR-0 or IR-6; a withdrawn (IR-8, IR-19) or
                # proposed (IR-27) rule ships nothing.
                self.assertEqual(cases, [], rule)
                continue
            self.assertTrue(cases, rule)
            want = "provisional" if "**provisional**" in status else "inferred"
            self.assertEqual({c["status"] for c in cases}, {want}, rule)

    def test_every_rule_a_register_names_has_a_case(self):
        named = {"IR-9"}       # psalm_cues.json's ir9: no row holds its weekday psalm
        for name, column in (("reading-services.tsv", "rules"),
                             ("non-scripture-readings.tsv", "rules"),
                             ("office-gospels.tsv", "rules")):
            for r in read_tsv(name):
                named |= set(r[column].split())
        self.assertEqual(named - set(self.by_rule), set())

    def test_the_reading_rows_rules_are_their_notes(self):
        # A reading row's rules are the rules its note names; a psalm row's add IR-13 or
        # IR-14 as its basis says.
        for r in read_tsv("reading-services.tsv"):
            note = re.findall(r"inferred rule (IR-\d+):", r["note"])
            implied = {"office_items": ["IR-13"], "default": ["IR-14"]}.get(r["basis"], [])
            if r["item"] == "psalm" and r["basis"] != "reread":
                self.assertEqual(set(r["rules"].split()), set(note) | set(implied), r)
            elif r["item"] != "psalm":
                self.assertEqual(r["rules"].split(), list(dict.fromkeys(note)), r)

    def test_a_conflict_cites_a_section_of_unresolved_conflicts(self):
        with open(os.path.join(SOURCES, "unresolved-conflicts.md"), encoding="utf-8") as f:
            anchors = {anchor(line.lstrip("#")) for line in f if line.startswith("## ")}
        for r in self.rows:
            if r["kind"] == "conflict":
                self.assertIn(r["ref"].split("#", 1)[1], anchors, r["case"])

    def test_a_print_case_ref_is_an_adopted_rule(self):
        table = rules_table()
        for r in self.rows:
            if r["kind"] == "print" and r["ref"]:
                self.assertTrue(table[r["ref"]].startswith("adopted"), r["case"])


class TestEveryDay(unittest.TestCase):
    """One sweep of 1924-2532 in English and of 2001-2027 in Armenian."""

    @classmethod
    def setUpClass(cls):
        cls.en = sweep(FIRST, LAST, "en")
        cls.hy = sweep(HY_FIRST, HY_LAST, "hy")
        with open(DIGESTS, encoding="utf-8") as f:
            cls.digests = json.load(f)

    def test_every_day_holds_the_shape_and_the_rules(self):
        for found in (self.en, self.hy):
            problems = [p for _, ps, _ in found.values() for p in ps]
            self.assertEqual(problems[:20], [])

    def test_each_case_serves_its_days(self):
        days = Counter()
        for counts, _, _ in self.en.values():
            days.update(counts)
        want = {r["case"]: int(r["days"]) for r in register.read()}
        self.assertEqual({c: days.get(c, 0) for c in want}, want,
                         "run python -m dev.print_pass.basis --days")
        self.assertLessEqual(set(days), set(want))

    def test_without_the_basis_every_response_is_as_before(self):
        for language, found in (("en", self.en), ("hy", self.hy)):
            got = {str(y): digest for y, (_, _, digest) in found.items()}
            self.assertEqual(got, self.digests[language], language)


class TestThinInstalls(unittest.TestCase):
    DAY = datetime.date(2026, 12, 9)

    def test_without_the_cases_basis_is_null(self):
        saved = engine._BASIS
        try:
            engine._BASIS = BasisCases()
            r = engine.compute_armenian_lectionary(self.DAY)
            self.assertIsNone(r["Basis"])
            self.assertTrue(all(it["status"] in STATUSES for g in r["Services"]
                                for it in g["items"]))
        finally:
            engine._BASIS = saved

    def test_without_the_services_the_item_keys_are_null(self):
        saved = engine._READING_SERVICES
        try:
            engine._READING_SERVICES = ReadingServices()
            r = engine.compute_armenian_lectionary(self.DAY)
            items = [it for g in r["Services"] for it in g["items"]]
            self.assertTrue(items)
            for it in items:
                self.assertEqual((it["status"], it["rules"], it["lines"]), (None, None, None))
            self.assertTrue(all(e["correction"] is None for e in r["ReadingsRefs"]))
        finally:
            engine._READING_SERVICES = saved

    def test_a_day_from_the_print_alone_has_an_empty_basis(self):
        self.assertEqual(engine.compute_armenian_lectionary(
            datetime.date(2026, 12, 19))["Basis"], [])


class TestTheDays(unittest.TestCase):
    """The design's five days (section 4)."""

    def r(self, *ymd, language="en"):
        return engine.compute_armenian_lectionary(datetime.date(*ymd), language=language)

    @staticmethod
    def cases(r):
        return [e["case"] for e in r["Basis"]]

    def test_an_ordinary_sunday(self):
        r = self.r(2026, 11, 1)
        midday = next(g for g in r["Services"] if g["id"] == "midday")
        self.assertEqual([(it["status"], it["rules"], it["lines"]) for it in midday["items"]], [
            ("printed", [], ["p540.066", "p540.065", "p540.063"]),
            ("printed", [], ["p540.067-068", "p540.065", "p540.063"]),
            ("printed", [], ["p540.069-070", "p540.065", "p540.063"]),
            ("printed", [], ["p540.071-072", "p540.065", "p540.063"])])
        # The Myrrhbearers' Gospel is the morning's: IR-29 (the design's day 1 shows the
        # Midday only).
        self.assertEqual(self.cases(r), ["IR-29.myrrhbearers-by-tone"])
        self.assertIsNone(r["Psalms"][-1]["correction"])

    def test_ir18_and_ir26(self):
        r = self.r(2027, 12, 9)
        morning, midday = r["Services"]
        self.assertEqual(morning["items"][1]["lines"], ["p546.005", "p545.088", "p545.082"])
        self.assertEqual([(it["status"], it["rules"], it["lines"]) for it in midday["items"]][0],
                         ("inferred", ["IR-26"], ["p546.005", "p546.017", "p545.082"]))
        self.assertEqual(self.cases(r), ["IR-18.dec9-saints-day", "IR-26.midday-again"])
        self.assertEqual(r["Basis"][0]["lines"], ["p546.015-017", "p545.036", "p573.003-004"])

    def test_an_ir25_fast_mark(self):
        r = self.r(2027, 9, 17)
        self.assertEqual(r["Basis"][0]["case"], "IR-25.tier-3")
        self.assertEqual(r["Basis"][0]["observances"], ["friday_fast"])

    def test_a_wednesday_december_9(self):
        r = self.r(2026, 12, 9)
        self.assertEqual(self.cases(r), ["print.canon-keeps-day",
                                         "print.fast-stands-through-feast",
                                         "conflict.dec9-wednesday",
                                         "conflict.day-book-and-gospel"])
        self.assertTrue(all(it["status"] == "printed" for g in r["Services"]
                            for it in g["items"]))
        self.assertEqual(r["Basis"][1]["observances"], ["james_nisibis_fast_day_3"])
        self.assertIn("p590.026-027", r["Basis"][1]["lines"])

    def test_a_misprint_corrected(self):
        r = self.r(2026, 5, 10)
        ref = next(e for e in r["ReadingsRefs"] if e["printed"] == "Mark 8.27-9.12")
        self.assertEqual(ref["correction"], {
            "how": "misprint", "status": "printed", "as_printed": "Mark 8.27-9.13",
            "lines": ["p494.029-030"],
            "ref": "docs/verification/tonatsooyts-errata.md#11-margin-number-slips"})
        items = {it["index"]: it for g in r["Services"] if g["id"] == "evening"
                 for it in g["items"] if it["type"] == "reading"}
        self.assertEqual((items[5]["status"], items[5]["rules"]), ("inferred", ["IR-15"]))
        self.assertEqual(items[6]["lines"], ["p494.029-030", "p494.016", "p494.028", "p494.004"])
        self.assertIn("IR-15.andastan-bounds", self.cases(r))

    def test_a_psalm_renumbered(self):
        r = self.r(2026, 9, 13)
        p = next(e for e in r["Psalms"] if e["correction"])
        self.assertEqual(p["correction"], {
            "how": "misprint", "status": "printed", "as_printed": "Psalms 97",
            "lines": ["p532.012-013"], "ref": "docs/sources/psalm-cues.tsv"})

    def test_an_inferred_correction_makes_its_item_inferred(self):
        # The Holy Forefathers' 1 Samuel 15.34-35 (errata section 1, "inferred, not seen").
        d = datetime.date(2026, 12, 1)
        while "forefathers_adam_abel_seth" not in self.r(d.year, d.month, d.day)["ObservanceIds"]:
            d += datetime.timedelta(days=1)
        r = self.r(d.year, d.month, d.day)
        k = next(i for i, e in enumerate(r["ReadingsRefs"]) if e["printed"].startswith(
            "1 Samuel 15.34"))
        self.assertEqual(r["ReadingsRefs"][k]["correction"]["status"], "inferred")
        item = next(it for g in r["Services"] for it in g["items"]
                    if it["type"] == "reading" and it["index"] == k)
        self.assertEqual(item["status"], "inferred")
        # 1 Samuel 25.1 is printed nowhere: no lines, and IR-21.
        k = next(i for i, e in enumerate(r["ReadingsRefs"]) if e["printed"] == "1 Samuel 25.1")
        item = next(it for g in r["Services"] for it in g["items"]
                    if it["type"] == "reading" and it["index"] == k)
        self.assertEqual((item["lines"], item["rules"]), ([], ["IR-21"]))

    def test_the_office_gospels(self):
        r = self.r(2026, 5, 24)            # Pentecost: IR-31 by date
        myrrh = next(it for g in r["Services"] for it in g["items"]
                     if it["type"] == "office_gospel")
        self.assertEqual(myrrh["rules"], ["IR-29", "IR-31"])
        self.assertEqual(myrrh["lines"][-1], "p278.001")
        r = self.r(2026, 4, 26)            # Easter+21, the same form: no IR-31
        myrrh = next(it for g in r["Services"] for it in g["items"]
                     if it["type"] == "office_gospel")
        self.assertEqual(myrrh["rules"], ["IR-29"])

    def test_armenian_serves_the_english_text_where_hy_is_empty(self):
        r = self.r(2026, 12, 9, language="hy")
        for e in r["Basis"]:
            c = engine._BASIS.cases[e["case"]]
            if not c["hy"]:
                self.assertEqual((e["text"], e["text_language"]), (c["en"], "en"))


def record() -> None:
    """Re-record the pre-build digests from the engine as it is."""
    out = {"meta": json.load(open(DIGESTS, encoding="utf-8"))["meta"]}
    for language, first, last in (("en", FIRST, LAST), ("hy", HY_FIRST, HY_LAST)):
        out[language] = {str(y): digest for y, (_, _, digest)
                         in sorted(sweep(first, last, language).items())}
    with open(DIGESTS, "w", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=0) + "\n")
    print(f"wrote {DIGESTS}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--record"]:
        record()
    else:
        unittest.main()
