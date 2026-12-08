"""The Great Paschal Cycle index CSV agrees with the closed form, every letter of it.

``docs/sources/great_paschal_cycle_index.csv`` is a hand transcription of the Tonatsoyts'
perpetual year-letter table; ``dev/paschal_index.py`` computes the same cells from the
Julian Easter date. The validator once compared only the second letter of a leap-year
pair, so 1956 and 2040, transcribed ``ԻՑ`` for ``ՒՑ``, passed it. This pins the whole
cell. Needs no ground truth: source-independent.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev.paschal_index import (                                         # noqa: E402
    ALPHA, CSV_PATH, taregir_for, taregir_pair_for, validate_csv,
)


class TestPaschalIndex(unittest.TestCase):

    def test_the_committed_csv_validates(self):
        self.assertEqual([], validate_csv())

    def test_a_wrong_first_letter_of_a_leap_pair_is_caught(self):
        """The 1956/2040 error: right Easter-date code (Ց), wrong first letter (Ի)."""
        with open(CSV_PATH, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("\n1956,ՒՑ,", text)
        with tempfile.TemporaryDirectory() as tmp:
            bad = os.path.join(tmp, "index.csv")
            with open(bad, "w", encoding="utf-8") as f:
                f.write(text.replace("\n1956,ՒՑ,", "\n1956,ԻՑ,"))
            self.assertEqual([(1956, "ԻՑ", "ՒՑ")], validate_csv(bad))

    def test_a_leap_pair_is_the_next_letter_then_the_code(self):
        self.assertEqual("ԵԴ", taregir_pair_for(1912))
        self.assertEqual("ՒՑ", taregir_pair_for(1956))
        self.assertEqual("ԻԺ", taregir_pair_for(2064))
        self.assertEqual("Ց", taregir_for(1956))
        self.assertEqual("Մ", taregir_pair_for(1911))      # a common year: one letter

    def test_q_follows_p_in_a_leap_pair(self):
        """Ք is never an Easter-date code, only Փ's leap-year twin: Julian Easter Apr 25
        in a leap year (none in 1909-2079; 2268 is one) prints ՔՓ."""
        self.assertNotIn("Ք", ALPHA)
        self.assertEqual("Փ", taregir_for(2268))
        self.assertEqual("ՔՓ", taregir_pair_for(2268))


if __name__ == "__main__":
    unittest.main()
