"""dev/fetch_translations.py builds the hy maps from the cache alone: no network path, and
a page the cache lacks stops the build before anything is written. Needs no cache."""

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


class FetchTranslationsOfflineTest(unittest.TestCase):

    def test_source_has_no_network_call(self):
        with open(ft.__file__, encoding="utf-8") as fh:
            src = fh.read()
        # "import requests", not "requests": the docstring says "requests" in prose.
        for needle in ("urllib", "urlopen", "socket", "http.client", "import requests",
                       "from requests"):
            self.assertFalse(needle in src, f"{needle!r} in dev/fetch_translations.py")

    def test_missing_page_stops_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref, hy = os.path.join(tmp, "en"), os.path.join(tmp, "hy")
            os.makedirs(ref)
            os.makedirs(hy)
            with open(os.path.join(ref, "2020-01-02.json"), "w", encoding="utf-8") as fh:
                json.dump({"date": "2020-01-02", "feast": "A Feast",
                           "readings": ["Isaiah 1.1-2"]}, fh)
            obs, book = os.path.join(tmp, "obs.json"), os.path.join(tmp, "book.json")

            def no_network(*a, **k):
                raise AssertionError("network request attempted")

            # Block every route out, not only urlopen: an opener or a raw socket connects
            # through these too.
            with mock.patch.multiple(ft, REF_DIR=ref, HY_CACHE_DIR=hy,
                                     OBSERVANCE_MAP_PATH=obs, BOOK_MAP_PATH=book), \
                    mock.patch.object(urllib.request, "urlopen", no_network), \
                    mock.patch.object(socket.socket, "connect", no_network), \
                    mock.patch.object(socket.socket, "connect_ex", no_network), \
                    mock.patch.object(socket, "create_connection", no_network), \
                    mock.patch.object(socket, "getaddrinfo", no_network), \
                    mock.patch("builtins.print"):
                with self.assertRaises(SystemExit) as cm:
                    ft.build()
            self.assertIn("2020-01-02", str(cm.exception.code))
            self.assertIn("iL=0&ymd=20200102", str(cm.exception.code))
            self.assertFalse(os.path.exists(obs) or os.path.exists(book))

    def test_parse_hy_page(self):
        raw = ("<div class=dname>Տօն<br>Պահք</div>"
               "<b>Եսայի 1.1-2</b><b>not a citation</b>")
        self.assertEqual(ft.parse_hy_page("2020-01-02", raw),
                         {"date": "2020-01-02", "feast": "Տօն — Պահք",
                          "readings": ["Եսայի 1.1-2"]})


if __name__ == "__main__":
    unittest.main()
