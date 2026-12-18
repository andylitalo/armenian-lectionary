"""The printed Տօնացոյց's scripture citations, matched to the ones the engine serves.

Dev-only; writes ``docs/sources/print-citations.tsv`` (``python -m dev.print_pass``).
``text`` joins grabar-ocr's book-wide transcription (kept outside this repository),
``citations`` reads every citation in it, ``served`` sweeps the engine's ``ReadingsList``,
and ``match`` pairs the two.
"""
