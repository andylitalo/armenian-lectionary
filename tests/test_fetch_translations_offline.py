"""dev/fetch_translations.py builds the hy maps from the cache alone: no network path, and
a page the cache lacks stops the build before anything is written. A day a registered
rewrite (source_corrections.DAY_REWRITES) changed is not paired where it was changed, and
a day rewritten whole needs no page. Needs no cache."""

import json
import os
import socket
import sys
import tempfile
import unittest
import urllib.request
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dev import fetch_translations as ft  # noqa: E402
from dev import source_corrections as sc  # noqa: E402
from armenian_lectionary.engine import _catalog_text  # noqa: E402


def _no_network(*a, **k):
    raise AssertionError("network request attempted")


def _offline():
    """Block every route out, not only urlopen: an opener or a raw socket connects
    through these too."""
    return [mock.patch.object(urllib.request, "urlopen", _no_network),
            mock.patch.object(socket.socket, "connect", _no_network),
            mock.patch.object(socket.socket, "connect_ex", _no_network),
            mock.patch.object(socket, "create_connection", _no_network),
            mock.patch.object(socket, "getaddrinfo", _no_network)]


class FetchTranslationsOfflineTest(unittest.TestCase):

    def test_source_has_no_network_call(self):
        with open(ft.__file__, encoding="utf-8") as fh:
            src = fh.read()
        # "import requests", not "requests": the docstring says "requests" in prose.
        for needle in ("urllib", "urlopen", "socket", "http.client", "import requests",
                       "from requests"):
            self.assertFalse(needle in src, f"{needle!r} in dev/fetch_translations.py")

    def _build(self, en_days, hy_days):
        """Run build() over temp caches holding ``en_days`` and ``hy_days`` with the
        network blocked. Returns (SystemExit or None, obs map or None, book map or None,
        printed lines)."""
        with tempfile.TemporaryDirectory() as tmp:
            ref, hy = os.path.join(tmp, "en"), os.path.join(tmp, "hy")
            os.makedirs(ref)
            os.makedirs(hy)
            for folder, days in ((ref, en_days), (hy, hy_days)):
                for day in days:
                    with open(os.path.join(folder, day["date"] + ".json"), "w",
                              encoding="utf-8") as fh:
                        json.dump(day, fh, ensure_ascii=False)
            obs, book = os.path.join(tmp, "obs.json"), os.path.join(tmp, "book.json")
            patches = [mock.patch.multiple(ft, REF_DIR=ref, HY_CACHE_DIR=hy,
                                           OBSERVANCE_MAP_PATH=obs, BOOK_MAP_PATH=book),
                       mock.patch("builtins.print")] + _offline()
            started = [p.start() for p in patches]
            printed = started[1]
            try:
                exit_ = None
                try:
                    ft.build()
                except SystemExit as e:
                    exit_ = e
            finally:
                for p in reversed(patches):
                    p.stop()
            lines = [" ".join(map(str, c.args)) for c in printed.call_args_list]
            maps = []
            for path in (obs, book):
                if os.path.exists(path):
                    with open(path, encoding="utf-8") as fh:
                        maps.append(json.load(fh))
                else:
                    maps.append(None)
            return exit_, maps[0], maps[1], lines

    def test_missing_page_stops_before_writing(self):
        exit_, obs, book, _ = self._build(
            [{"date": "2020-01-02", "feast": "A Feast", "readings": ["Isaiah 1.1-2"]}], [])
        self.assertIsNotNone(exit_)
        self.assertIn("2020-01-02", str(exit_.code))
        self.assertIn("iL=0&ymd=20200102", str(exit_.code))
        self.assertIsNone(obs)
        self.assertIsNone(book)

    def test_a_day_rewritten_whole_is_skipped_not_required(self):
        # 2009-12-05, a Saturday: the source's joined Gregory-first day with Gregory's
        # readings, which apply_nicholas_joined_saturday rewrites (name and readings).
        dec5 = {"date": "2009-12-05",
                "feast": _catalog_text("gregory_and_nicholas_wonderworkers", ""),
                "readings": list(sc.GREGORY_THE_WONDERWORKER_READINGS)}
        rewrites = {}
        rewritten = sc.apply_source_corrections(json.loads(json.dumps(dec5)), rewrites)
        self.assertEqual(rewrites, {"apply_nicholas_joined_saturday": ["feast", "readings"]})
        plain_en = {"date": "2020-01-02", "feast": "A Feast", "readings": ["Isaiah 1.1-2"]}
        plain_hy = {"date": "2020-01-02", "feast": "Տօն", "readings": ["Եսայի 1.1-2"]}

        exit_, obs, book, lines = self._build([dec5, plain_en], [plain_hy])

        self.assertIsNone(exit_, "a rewritten day's missing page was required")
        self.assertNotIn(rewritten["feast"], obs)   # nothing invented for it
        self.assertEqual(obs, {"A Feast": "Տօն"})
        self.assertEqual(book, {"Isaiah": "Եսայի"})
        self.assertTrue(any("2009-12-05" in l and "apply_nicholas_joined_saturday" in l
                            for l in lines), lines)
        self.assertFalse(any("WARNING" in l for l in lines), lines)

    def test_rewritten_readings_cast_no_book_vote(self):
        # September 2 with the two apostles' name and Thomas's canon: the source's day,
        # whose readings apply_james_and_simon_readings replaces. Its name is the source's
        # own and still pairs; its readings must not pair against the page's.
        name = _catalog_text("apostles_james_and_simon", "")
        sep2_en = {"date": "2006-09-02", "feast": name,
                   "readings": list(sc.THOMAS_JAMES_AND_SIMON_READINGS)}
        sep2_hy = {"date": "2006-09-02", "feast": "Առաքելոցն",
                   "readings": ["Իմաստութիւն 9.13-10.3", "Միքիա 7.18-20",
                                "Ա Կորնթացիս 12.28-13.3", "Յովհաննէս 20.24-31"]}

        exit_, obs, book, lines = self._build([sep2_en], [sep2_hy])

        self.assertIsNone(exit_)
        self.assertEqual(obs, {name: "Առաքելոցն"})
        self.assertEqual(book, {})   # not Jeremiah -> Micah by position
        self.assertTrue(any("2006-09-02" in l and "readings not paired" in l
                            for l in lines), lines)

    def test_a_rewritten_name_is_voted_from_a_later_unrewritten_day(self):
        # A feast-only rewrite on the earliest day stating "B Feast". The page for that
        # day still carries the replaced name, so it must cast no name vote (the
        # feast-only guard), and the later day stating "B Feast" unrewritten must be
        # picked to supply it, though that day is new for nothing else.
        def rewrite_jan2_feast(day):
            if day.get("date") == "2020-01-02":
                day["feast"] = "B Feast"
            return day

        en = [{"date": "2020-01-02", "feast": "Raw Feast", "readings": ["Isaiah 1.1-2"]},
              {"date": "2021-01-02", "feast": "B Feast", "readings": ["Isaiah 3.1-4"]}]
        hy = [{"date": "2020-01-02", "feast": "Հին", "readings": ["Եսայի 1.1-2"]},
              {"date": "2021-01-02", "feast": "Նոր", "readings": ["Եսայի 3.1-4"]}]
        with mock.patch.object(sc, "DAY_REWRITES", (rewrite_jan2_feast,)):
            exit_, obs, book, lines = self._build(en, hy)

        self.assertIsNone(exit_)
        self.assertEqual(obs, {"B Feast": "Նոր"})    # not the replaced page's "Հին"
        self.assertEqual(book, {"Isaiah": "Եսայի"})  # the day's readings still pair
        self.assertTrue(any("2020-01-02" in l and "feast not paired" in l
                            and "rewrite_jan2_feast" in l for l in lines), lines)

    def test_a_rewritten_book_head_is_voted_from_a_later_unrewritten_day(self):
        # A readings-only rewrite on the earliest day citing Isaiah. The later day is new
        # for nothing but Isaiah, so it is picked only if the rewritten readings are left
        # out when picking.
        def rewrite_jan2_readings(day):
            if day.get("date") == "2020-01-02":
                day["readings"] = ["Isaiah 1.1-2"]
            return day

        en = [{"date": "2020-01-02", "feast": "A Feast", "readings": ["Micah 1.1-2"]},
              {"date": "2021-01-02", "feast": "A Feast", "readings": ["Isaiah 2.1-3"]}]
        hy = [{"date": "2020-01-02", "feast": "Ա", "readings": ["Միքիա 1.1-2"]},
              {"date": "2021-01-02", "feast": "Ա", "readings": ["Եսայի 2.1-3"]}]
        with mock.patch.object(sc, "DAY_REWRITES", (rewrite_jan2_readings,)):
            exit_, obs, book, lines = self._build(en, hy)

        self.assertIsNone(exit_)
        self.assertEqual(obs, {"A Feast": "Ա"})
        self.assertEqual(book, {"Isaiah": "Եսայի"})  # not Isaiah -> Միքիա by tail

    def test_parse_hy_page(self):
        raw = ("<div class=dname>Տօն<br>Պահք</div>"
               "<b>Եսայի 1.1-2</b><b>not a citation</b>")
        self.assertEqual(ft.parse_hy_page("2020-01-02", raw),
                         {"date": "2020-01-02", "feast": "Տօն — Պահք",
                          "readings": ["Եսայի 1.1-2"]})


if __name__ == "__main__":
    unittest.main()
