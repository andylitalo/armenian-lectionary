"""The psalm of the day (``armenian_lectionary.psalms``).

What is pinned, and against what:

* ``TestAgainstTheCompanion``: every day of December and August 2026, read from
  companion.achrct.org on 2026-12-10. Where we differ, the difference is registered here
  with its reason (docs/sources/tonatsooyts-psalm-of-the-day.md, "Discrepancy register").
* ``TestInferredRuleIR9``: the Nativity-fast weekdays (docs/sources/inferred-rules.md).
* ``TestEmptyByDesign``: the days decided to serve nothing yet.
* ``TestContract``: shape and sanity of every item served in 2001–2027, and a coverage
  ratchet.
* ``TestBuildReproduces``: the shipped artifact is what ``dev/build_psalms.py`` builds;
  needs the build's outside inputs, so it skips without them.

Needs no reference cache.
"""
import datetime
import json
import os
import subprocess
import sys
import unittest

from armenian_lectionary import compute_armenian_lectionary
from armenian_lectionary.psalms import PSALMS_PATH, psalms_for_observances, psalms_of_the_day

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = datetime.date


def verse(day: datetime.date):
    """-> (Armenian 'c:v', KJV 'c:v', basis) of the day's Midday psalm, or None."""
    ps = psalms_of_the_day(day)
    if not ps:
        return None
    h, k = ps[0]["hy_refs"][0], ps[0]["refs"][0]
    return (f"{h['start_chapter']}:{h['start_verse']}",
            f"{k['start_chapter']}:{k['start_verse']}", ps[0]["basis"])


# companion.achrct.org, read 2026-12-10: date -> (KJV, Armenian), None where it shows none.
COMPANION = {
    "2026-12-01": ("103:1", "102:1"), "2026-12-02": ("86:2", "85:2"),
    "2026-12-03": ("124:1", "123:1"), "2026-12-04": ("98:3", "97:3"),
    "2026-12-05": ("132:9", "131:9"), "2026-12-06": ("65:1", "64:2"),
    "2026-12-07": ("116:16", "115:16"), "2026-12-08": ("19:4", "18:5"),
    "2026-12-09": ("68:11", "67:12"), "2026-12-10": ("149:5", "149:5"),
    "2026-12-11": ("98:3", "97:3"), "2026-12-12": ("132:9", "131:9"),
    "2026-12-13": ("65:1", "64:2"), "2026-12-14": ("132:9", "131:9"),
    "2026-12-15": ("132:9", "131:9"), "2026-12-16": ("86:2", "85:2"),
    "2026-12-17": ("66:12", "65:12"), "2026-12-18": ("98:3", "97:3"),
    "2026-12-19": ("21:1", "20:2"), "2026-12-20": ("65:1", "64:2"),
    "2026-12-21": ("116:16", "115:16"), "2026-12-22": ("116:16", "115:16"),
    "2026-12-23": ("86:2", "85:2"), "2026-12-24": ("132:1", "131:1"),
    "2026-12-25": ("98:3", "97:3"), "2026-12-26": ("5:12", "5:13"),
    "2026-12-27": ("65:1", "64:2"), "2026-12-28": ("19:4", "18:5"),
    "2026-12-29": ("96:2", "95:2"), "2026-12-30": ("86:2", "85:2"),
    "2026-12-31": ("99:5", "98:5"),
    "2026-08-01": ("132:9", "131:9"), "2026-08-02": ("65:1", "64:2"),
    "2026-08-03": ("45:14", "44:15"), "2026-08-04": ("5:12", "5:13"),
    "2026-08-05": ("86:2", "85:2"), "2026-08-06": ("116:16", "115:16"),
    "2026-08-07": ("98:3", "97:3"), "2026-08-08": ("132:9", "131:9"),
    "2026-08-09": ("65:1", "64:2"), "2026-08-10": ("145:13", "144:13"),
    "2026-08-11": ("5:7", "5:8"), "2026-08-12": ("86:2", "85:2"),
    "2026-08-13": ("99:5", "98:5"), "2026-08-14": ("98:3", "97:3"),
    "2026-08-15": None, "2026-08-16": ("132:8", "131:8"),
    "2026-08-17": ("72:6", "71:6"), "2026-08-18": ("48:11", "47:12"),
    "2026-08-19": ("132:8", "131:8"), "2026-08-20": ("72:6", "71:6"),
    "2026-08-21": ("48:11", "47:12"), "2026-08-22": ("132:8", "131:8"),
    "2026-08-23": ("72:6", "71:6"), "2026-08-24": ("48:11", "47:12"),
    "2026-08-25": ("96:2", "95:2"), "2026-08-26": ("86:2", "85:2"),
    "2026-08-27": ("40:2", "39:3"), "2026-08-28": ("98:3", "97:3"),
    "2026-08-29": ("19:4", "18:5"), "2026-08-30": ("111:3", "110:3"),
    "2026-08-31": ("116:16", "115:16"),
}

# Where we serve something else, and why (the psalm doc's discrepancy register).
PATUAKAN = (("115:15", "116:15"), "C2: «Պատուական է» is Arm. 115:15 = KJV 116:15")
REGISTERED = {
    "2026-12-07": PATUAKAN, "2026-12-21": PATUAKAN, "2026-12-22": PATUAKAN,
    "2026-08-06": PATUAKAN, "2026-08-31": PATUAKAN,
    "2026-12-10": (("5:12", "5:11"), "J1: the Tōnats'oyts prints Ps 5; the companion follows "
                                       "the Jashots (decision 1)"),
    "2026-08-15": (("47:9", "48:8"), "the engine keeps the Dedication of Etchmiadzin here; "
                                     "the companion shows nothing"),
    "2026-08-16": (None, "the Assumption: a great feast, empty (decision 6)"),
    "2026-08-30": (("64:2", "65:1"), "C3: the companion serves the morning psalm (Ps 109, "
                                     "p525.078); the Midday psalm is ԿԴ (p525.084)"),
}


class TestAgainstTheCompanion(unittest.TestCase):
    def test_every_day_agrees_or_is_registered(self):
        for day, site in COMPANION.items():
            with self.subTest(day=day):
                got = verse(D.fromisoformat(day))
                got = got[:2] if got else None
                if day in REGISTERED:
                    self.assertEqual(got, REGISTERED[day][0], REGISTERED[day][1])
                    continue
                self.assertIsNotNone(site)
                self.assertEqual(got, (site[1], site[0]))

    def test_the_register_names_only_real_differences(self):
        for day, (ours, _) in REGISTERED.items():
            site = COMPANION[day]
            self.assertNotEqual(ours, site and (site[1], site[0]), day)


class TestInferredRuleIR9(unittest.TestCase):
    # Nativity-fast weekdays the companion was read on, 2026-12-10; all agree.
    DAYS = {"2025-12-30": "5:8", "2025-12-31": "85:2", "2026-01-01": "98:5",
            "2026-01-02": "97:3", "2026-12-30": "85:2", "2026-12-31": "98:5",
            "2027-01-01": "97:3", "2027-01-04": "144:13", "2027-12-30": "98:5",
            "2027-12-31": "97:3", "2025-01-02": "98:5"}

    def test_the_weekday_psalm_of_the_fast_weeks(self):
        for day, hy in self.DAYS.items():
            with self.subTest(day=day):
                self.assertEqual(verse(D.fromisoformat(day))[::2],
                                 (hy, "inferred rule IR-9"))

    def test_it_fires_only_on_nativity_fast_weekdays(self):
        d = D(2001, 1, 1)
        while d <= D(2027, 12, 31):
            ps = psalms_of_the_day(d)
            if ps and ps[0]["basis"] == "inferred rule IR-9":
                ids = compute_armenian_lectionary(d)["ObservanceIds"]
                self.assertTrue(any(i.startswith("nativity_fast_day_") for i in ids), d)
                self.assertLess(d.weekday(), 5, d)
            d += datetime.timedelta(1)


class TestEmptyByDesign(unittest.TestCase):
    def test_decision_days(self):
        cases = {
            "2026-12-26": ("5:13", "5:12", "printed"),     # decision 4: St Stephen, Ps 5
            "2026-12-10": ("5:12", "5:11", "printed"),     # decision 1
        }
        for day, want in cases.items():
            self.assertEqual(verse(D.fromisoformat(day)), want, day)

    def test_great_feasts_holy_week_and_lent_are_empty(self):
        days = {
            "2026-01-06": "Nativity and Theophany", "2026-04-05": "Easter",
            "2026-03-29": "Palm Sunday", "2026-03-30": "Great Monday",
            "2026-04-02": "Great Thursday", "2026-04-03": "Great Friday",
            "2026-07-12": "Transfiguration", "2026-08-16": "Assumption",
            "2026-09-13": "Exaltation of the Cross",
            "2026-02-17": "a Lenten Tuesday (Մեսեդի, next release)",
            "2026-02-18": "a Lenten Wednesday (Մեսեդի, next release)",
        }
        for day, why in days.items():
            with self.subTest(day=day, why=why):
                self.assertEqual(psalms_of_the_day(D.fromisoformat(day)), [])

    def test_multi_psalm_cue_is_empty(self):
        # Eastertide's three-psalm cues (decision 12); 2026-04-22 reads Ps 22–24.
        self.assertEqual(psalms_of_the_day(D(2026, 4, 22)), [])

    def test_unseen_or_unresolved_observances_serve_nothing(self):
        self.assertEqual(psalms_for_observances(["no_such_observance"], 0), [])
        self.assertEqual(psalms_for_observances([], 0), [])


class TestContract(unittest.TestCase):
    SERVED_2001_2027 = 7486   # a ratchet: raise it when coverage grows, never lower it

    @classmethod
    def setUpClass(cls):
        cls.days = {}
        d = D(2001, 1, 1)
        while d <= D(2027, 12, 31):
            cls.days[d] = psalms_of_the_day(d)
            d += datetime.timedelta(1)

    def test_item_shape(self):
        for d, ps in self.days.items():
            for it in ps:
                self.assertEqual(set(it), {"hour", "kind", "refs", "hy_refs", "cue", "line",
                                           "basis"}, d)
                self.assertEqual((it["hour"], it["kind"]), ("jashoo", "psalm"))
                self.assertIn(it["basis"], ("printed", "inferred rule IR-9"))
                self.assertEqual(it["line"] is None, it["basis"] != "printed", d)
                for ref in it["refs"] + it["hy_refs"]:
                    self.assertEqual(ref["book"], "Psalms")
                    self.assertTrue(1 <= ref["start_chapter"] <= 151, d)
                    self.assertEqual(ref["citation"],
                                     f"Psalms {ref['start_chapter']}.{ref['start_verse']}")

    def test_kjv_numbering_is_hebrew(self):
        # LXX 10–112 and 116–145 are one behind the Hebrew; 1–8 and 148–150 agree.
        for d, ps in self.days.items():
            for it in ps:
                hy, kjv = it["hy_refs"][0]["start_chapter"], it["refs"][0]["start_chapter"]
                self.assertIn(kjv - hy, (0, 1), (d, hy, kjv))

    def test_coverage_ratchet(self):
        served = sum(1 for ps in self.days.values() if ps)
        self.assertGreaterEqual(served, self.SERVED_2001_2027)

    def test_artifact_is_consistent(self):
        with open(PSALMS_PATH, encoding="utf-8") as f:
            data = json.load(f)
        for key, entry in data["by_observances"].items():
            targets = entry["by_weekday"].values() if "by_weekday" in entry else [entry]
            for t in targets:
                self.assertIn(t["cue"], data["cues"], key)
        self.assertEqual(set(data["ir9"]), {"Mon", "Tue", "Wed", "Thu", "Fri"})


BUILD_INPUTS = [os.path.expanduser(p) for p in (
    "~/church/docs/lectionary-verification/book.bookwide.txt",
    "~/church/docs/versification-tools/print_pass/table.json",
    "~/church/docs/versification-tools/arak29_raw",
    "~/church/hye_pray/pipeline/cache/scripture/eng-kjv_usfm.zip")]


@unittest.skipUnless(all(os.path.exists(p) for p in BUILD_INPUTS),
                     "the psalm build's outside inputs are not on this machine")
class TestBuildReproduces(unittest.TestCase):
    def test_check_passes(self):
        r = subprocess.run([sys.executable, os.path.join(REPO, "dev", "build_psalms.py"),
                            "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
