"""Every response names the package version that served it (``Version``).

Self-contained: no reference cache, no book text.
"""
import datetime
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import armenian_lectionary  # noqa: E402
from armenian_lectionary import SUPPORTED_LANGUAGES, compute_armenian_lectionary  # noqa: E402

# MAJOR.MINOR.PATCH, with an optional pre-release or build suffix.
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


class TestTheLibraryServesItsVersion(unittest.TestCase):

    def test_every_day_of_two_years_in_every_language(self):
        day, end = datetime.date(2026, 1, 1), datetime.date(2027, 12, 31)
        while day <= end:
            for language in SUPPORTED_LANGUAGES:
                r = compute_armenian_lectionary(day, language=language)
                self.assertEqual(r["Version"], armenian_lectionary.__version__,
                                 (day, language))
            day += datetime.timedelta(days=1)

    def test_it_is_the_last_key(self):
        r = compute_armenian_lectionary(datetime.date(2026, 4, 5))
        self.assertEqual(list(r)[-1], "Version")

    def test_the_version_is_semver(self):
        self.assertRegex(armenian_lectionary.__version__, SEMVER)


class TestTheHostedServiceServesItsVersion(unittest.TestCase):

    def setUp(self):
        try:
            from app import app
        except ModuleNotFoundError as exc:
            if exc.name in {"flask", "flask_limiter"}:
                self.skipTest("Flask web dependencies are not installed")
            raise
        app.config.update(TESTING=True, RATELIMIT_ENABLED=False)
        self.client = app.test_client()

    def test_readings_carry_the_version_in_every_language(self):
        for date in ("2026-01-05", "2026-04-05", "2026-06-01"):
            for language in SUPPORTED_LANGUAGES:
                with self.subTest(date=date, language=language):
                    response = self.client.get(
                        f"/readings?date={date}&language={language}")
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.get_json()["Version"],
                                     armenian_lectionary.__version__)


if __name__ == "__main__":
    unittest.main()
