"""Armenian Church lectionary engine (Տօնացոյց / Ճաշոց).

Self-contained and OFFLINE. Public API:

    >>> import datetime, armenian_lectionary
    >>> armenian_lectionary.compute_armenian_lectionary(datetime.date(2026, 4, 5))
    >>> armenian_lectionary.calculate_liturgical_mode(datetime.date(2026, 4, 5))
    {'Tone': 'ԱՁ', 'Number': 1}
    >>> armenian_lectionary.psalms_of_the_day(datetime.date(2026, 12, 2))[0]["refs"][0]["citation"]
    'Psalms 86.2'

``compute_armenian_lectionary`` serves any date from ``MIN_YEAR`` (1924, when the Armenian
Church adopted the Gregorian calendar) and raises ``ValueError`` before it; ``calculate_liturgical_mode`` is pure arithmetic and takes any
date.

Internal helpers and constants remain importable from
``armenian_lectionary.engine``; the public surface is kept deliberately small.
"""

from .engine import (
    compute_armenian_lectionary,
    calculate_gregorian_easter,
    calculate_liturgical_mode,
    LITURGICAL_MODES,
    MAX_YEAR,
    MIN_YEAR,
    REFERENCE_MAX_YEAR,
    REFERENCE_MIN_YEAR,
    SUPPORTED_LANGUAGES,
)
from .psalms import psalms_of_the_day

__version__ = "2.2.0"
__all__ = [
    "compute_armenian_lectionary",
    "psalms_of_the_day",
    "calculate_gregorian_easter",
    "calculate_liturgical_mode",
    "LITURGICAL_MODES",
    "MIN_YEAR",
    "MAX_YEAR",
    "REFERENCE_MIN_YEAR",
    "REFERENCE_MAX_YEAR",
    "SUPPORTED_LANGUAGES",
    "__version__",
]
