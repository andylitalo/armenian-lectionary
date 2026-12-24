"""Offline lock for all source-positive calendar facts in the reviewed corpus."""

import copy
import datetime
import hashlib
import json
import os
import sys
import unittest


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from armenian_lectionary import compute_armenian_lectionary  # noqa: E402
from dev.oratsouyts.pipeline import (  # noqa: E402
    load_runtime_reconciliation_allowlist,
)


FIXTURE_PATH = os.path.join(
    ROOT, "tests", "fixtures", "oratsouyts_calendar_expectations.json"
)
MANIFEST_PATH = os.path.join(
    ROOT, "dev", "oratsouyts", "source_manifest.json"
)
RECONCILIATION_ALLOWLIST_PATH = os.path.join(
    ROOT, "dev", "oratsouyts", "runtime_reconciliation_allowlist.json"
)
MISMATCH_KEYS = ("date", "field", "source_value", "runtime_value")


def reviewed_reconciliations():
    """The differences a reviewer accepted, read from the allowlist itself."""
    return [
        {key: row[key] for key in MISMATCH_KEYS}
        for row in load_runtime_reconciliation_allowlist()
    ]


def runtime_mismatches(fixture):
    mismatches = []
    for case in fixture["cases"]:
        date = datetime.date.fromisoformat(case["date"])
        runtime = compute_armenian_lectionary(date)["Calendar"]
        for field, source_value in case["expected"].items():
            runtime_value = runtime[field]
            if field == "saint_classes":
                agrees = set(source_value) <= set(runtime_value)
            else:
                agrees = runtime_value == source_value
            if not agrees:
                mismatches.append(dict(zip(
                    MISMATCH_KEYS,
                    (case["date"], field, source_value, runtime_value))))
    return sorted(mismatches, key=lambda item: (item["date"], item["field"]))


class TestOratsouytsCalendarExpectations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(FIXTURE_PATH, encoding="utf-8") as source:
            cls.fixture = json.load(source)

    def assert_fixture_holds(self, fixture):
        """Both lists are held to the allowlist, never to each other: a fixture that
        accepts a difference of its own must not pass."""
        reviewed = reviewed_reconciliations()
        self.assertEqual(fixture["accepted_reconciliation"], reviewed)
        self.assertEqual(runtime_mismatches(fixture), reviewed)

    def test_fixture_is_tied_to_exact_source_manifest(self):
        with open(MANIFEST_PATH, "rb") as source:
            manifest_hash = hashlib.sha256(source.read()).hexdigest()

        self.assertEqual(self.fixture["schema_version"], 1)
        self.assertEqual(
            self.fixture["source_manifest_sha256"], manifest_hash
        )
        with open(RECONCILIATION_ALLOWLIST_PATH, "rb") as source:
            allowlist_hash = hashlib.sha256(source.read()).hexdigest()
        self.assertEqual(
            self.fixture["reconciliation_allowlist_sha256"], allowlist_hash
        )
        dates = [case["date"] for case in self.fixture["cases"]]
        self.assertEqual(len(dates), len(set(dates)))

    def test_every_source_positive_fact_or_known_reconciliation(self):
        self.assert_fixture_holds(self.fixture)

    def test_a_fixture_cannot_accept_its_own_discrepancy(self):
        """A wrong expectation with a matching ``accepted_reconciliation`` row is
        consistent within the fixture, and still fails: no reviewer accepted it."""
        tampered = copy.deepcopy(self.fixture)
        case = next(c for c in tampered["cases"] if "is_memorial" in c["expected"])
        case["expected"]["is_memorial"] = False
        tampered["accepted_reconciliation"] = runtime_mismatches(tampered)
        self.assertEqual(len(tampered["accepted_reconciliation"]), 1)
        with self.assertRaises(AssertionError):
            self.assert_fixture_holds(tampered)


if __name__ == "__main__":
    unittest.main()
