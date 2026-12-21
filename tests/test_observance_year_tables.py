"""The committed year tables, ``docs/observance-names-<year>.tsv``, are what the engine serves.

``dev/observance_year_table.py`` writes them from the engine, and nothing at runtime reads
them, so a names rebuild that skips that step leaves them quietly wrong. This test
regenerates every committed year in-process (no reference cache, so it runs in CI) and
fails with the one command that brings the files back in line.
"""

import glob
import itertools
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev import observance_year_table as year_table                    # noqa: E402

# The years the docs publish. Globbing alone would let a deleted table pass.
EXPECTED_YEARS = {2026, 2027}

# Differing rows shown on failure; the fix command regenerates them all.
_SHOWN = 5


def _committed_years():
    pattern = os.path.join(year_table.DOCS_DIR, "observance-names-*.tsv")
    years = set()
    for path in glob.glob(pattern):
        m = re.fullmatch(r"observance-names-(\d{4})\.tsv", os.path.basename(path))
        if m:
            years.add(int(m.group(1)))
    return years


class TestYearTablesAreFresh(unittest.TestCase):

    def test_the_published_years_are_committed(self):
        self.assertLessEqual(EXPECTED_YEARS, _committed_years())

    def test_each_committed_table_equals_a_fresh_regeneration(self):
        years = sorted(_committed_years())
        fix = ("python dev/observance_year_table.py "
               + " ".join(str(y) for y in years) + " --write")
        for year in years:
            with self.subTest(year=year):
                with open(year_table.table_path(year), encoding="utf-8", newline="") as fh:
                    committed = fh.read()
                fresh = year_table.render(year_table.rows_for_year(year))
                if committed == fresh:
                    continue
                old, new = committed.splitlines(), fresh.splitlines()
                diffs = [(i, a, b) for i, (a, b) in enumerate(
                    itertools.zip_longest(old, new, fillvalue="<missing>")) if a != b]
                lines = [f"docs/observance-names-{year}.tsv is stale: "
                         f"{len(diffs)} differing row(s)"
                         + (f", {len(old)} rows committed vs {len(new)} generated"
                            if len(old) != len(new) else "")
                         + "."]
                for i, a, b in diffs[:_SHOWN]:
                    lines += [f"  line {i + 1} committed: {a}",
                              f"  line {i + 1} generated: {b}"]
                if len(diffs) > _SHOWN:
                    lines.append(f"  ... and {len(diffs) - _SHOWN} more")
                lines.append(f"Fix: {fix}")
                self.fail("\n".join(lines))


if __name__ == "__main__":
    unittest.main()
