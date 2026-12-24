"""``_RETIRED_IDS``' "renamed to X" / "merged into X" reasons are prose with one parsed
prefix: ``build_observance_catalog.redirects()`` reads the id after it, and the build ships
the result. Nothing checks the id itself, so a typo'd or stale redirect would ship as
written unless these tests catch it. A redirect that names the WRONG id (real, but not the
one the observance actually became) raises nothing anywhere; it is only ever caught by
reading the table.

The redirects are also SHIPPED, as ``armenian_lectionary/data/renamed_ids.json``, the
old -> new map a consumer that stored ids migrates with; the second class below holds it
to ``_RETIRED_IDS``.

Needs no ground-truth cache; runs in CI.
"""

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev import build_observance_catalog as build                          # noqa: E402

_REDIRECT = re.compile(r"^(?:renamed to|merged into) ([a-z0-9_]+)\b")
_RENAMED_IDS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "armenian_lectionary", "data", "renamed_ids.json")


class TestRetiredIdRedirectsResolve(unittest.TestCase):
    """Every declared "renamed to"/"merged into" redirect must land on a live catalog id --
    the audit trail is only as good as the id it points to."""

    @classmethod
    def setUpClass(cls):
        with open(build.CATALOG_PATH, encoding="utf-8") as fh:
            cls.catalog = json.load(fh)
        cls.redirects = {
            old: m.group(1)
            for old, reason in build._RETIRED_IDS.items()
            if (m := _REDIRECT.match(reason))
        }

    def test_there_are_redirects_to_check(self):
        """A parsing regression that matched nothing would make every test below vacuous."""
        self.assertGreater(len(self.redirects), 0)

    def test_every_redirect_target_is_a_live_id(self):
        dangling = {old: new for old, new in self.redirects.items()
                    if new not in self.catalog}
        self.assertEqual(dangling, {}, f"redirect(s) point to a nonexistent id: {dangling}")

    def test_a_redirect_does_not_target_itself(self):
        selfies = [old for old, new in self.redirects.items() if old == new]
        self.assertEqual(selfies, [])

    def test_a_redirect_does_not_target_another_retired_id(self):
        """A redirect should land on the live id directly, not on a second retired id --
        otherwise following it to the actual observance takes two hops instead of one."""
        chained = {old: new for old, new in self.redirects.items()
                   if new in build._RETIRED_IDS}
        self.assertEqual(chained, {},
                         f"redirect(s) chain through another retired id: {chained}")


class TestTheShippedMapIsTheRedirects(unittest.TestCase):
    """``renamed_ids.json`` is what a consumer migrates stored ids with, so it must say
    exactly what ``_RETIRED_IDS`` says, and every value must be an id the catalog serves."""

    @classmethod
    def setUpClass(cls):
        with open(_RENAMED_IDS_PATH, encoding="utf-8") as fh:
            cls.shipped = json.load(fh)
        with open(build.CATALOG_PATH, encoding="utf-8") as fh:
            cls.catalog = json.load(fh)

    def test_it_is_the_projection_of_the_redirects(self):
        """Rebuild with dev/build_observance_catalog.py if this fails."""
        expected = {old: m.group(1) for old, reason in build._RETIRED_IDS.items()
                    if (m := _REDIRECT.match(reason))}
        self.assertEqual(self.shipped, expected)
        self.assertEqual(self.shipped, build.redirects())

    def test_no_target_is_retired(self):
        retired = {old: new for old, new in self.shipped.items()
                   if new in build._RETIRED_IDS}
        self.assertEqual(retired, {})

    def test_every_target_is_a_live_id_and_no_key_is(self):
        self.assertEqual({o: n for o, n in self.shipped.items() if n not in self.catalog}, {})
        self.assertEqual(sorted(o for o in self.shipped if o in self.catalog), [])

    def test_the_3_0_0_renames_are_in_it(self):
        """The release's own renames, and the 2.0.0 redirects they would otherwise chain
        through, resolved to the current id in one lookup."""
        for old, new in {
            "feast_of_dedication_of_etchmiadzin": "feast_of_shoghagat_of_etchmiadzin",
            "feast_of_dedication_of": "feast_of_shoghagat_of_etchmiadzin",
            "feast_of_holy_church_for_dedication_of_holy_cross":
                "feast_of_holy_church_and_forefeast_of_holy_cross",
            "feast_of_holy_church": "feast_of_holy_church_and_forefeast_of_holy_cross",
            "theodore_the_tyron": "theodore_the_general",
            "jacoc_and_themistocles": "hakovik_and_themistocles",
            "gennaro_the_bishop_and_mercurius_with_jacoc_and_themistocles":
                "gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles",
            "mamas_philomenos_and_simeon": "mamas_philectimon_and_simeon",
            "demetrios_the_martyr_and_basil": "demetrius_the_martyr_and_basiliscus",
            "demetrios_the_martyr_and": "demetrius_the_martyr_and_basiliscus",
            "theodoron_the_martyr": "asdvadzadour_the_martyr",
            "abraham_and_khoren_moneyless_and_theodoron":
                "abraham_and_khoren_moneyless_with_asdvadzadour",
            **{f"{w}_day_of_advent": f"advent_fast_day_{n}" for n, w in enumerate(
                ("first", "second", "third", "fourth", "fifth"), start=1)},
        }.items():
            with self.subTest(old=old):
                self.assertEqual(self.shipped.get(old), new)

    def test_theodore_the_general_is_live_again(self):
        """Retired in 2.0.0 as a one-off spelling, given back in 3.0.0 to the observance it
        named in 1.3.0. Reviving an id fails the build unless it leaves _RETIRED_IDS."""
        self.assertNotIn("theodore_the_general", build._RETIRED_IDS)
        self.assertEqual(self.catalog["theodore_the_general"]["en"], "St. Theodore the General")


class TestTheBuildRefusesARetiredIdComingBack(unittest.TestCase):
    """The revival guard in ``audit()``: a retired id back in the catalog points a
    consumer's stored key at whatever took its place. ``theodore_the_tyron`` was retired in
    3.0.0, so restoring it beside ``theodore_the_general`` must be refused."""

    def test_restoring_theodore_the_tyron_is_a_finding(self):
        with open(build.CATALOG_PATH, encoding="utf-8") as fh:
            catalog = json.load(fh)
        catalog["theodore_the_tyron"] = dict(catalog["theodore_the_general"])
        findings = build.audit(catalog, build.load_ground_truth())
        revived = [f for f in findings if "retired id(s) are in use again" in f]
        self.assertEqual(len(revived), 1, findings)
        self.assertIn("theodore_the_tyron", revived[0])

    def test_the_built_catalog_has_no_finding(self):
        with open(build.CATALOG_PATH, encoding="utf-8") as fh:
            catalog = json.load(fh)
        self.assertEqual(build.audit(catalog, build.load_ground_truth()), [])


if __name__ == "__main__":
    unittest.main()
