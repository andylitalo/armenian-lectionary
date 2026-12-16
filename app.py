"""Armenian Lectionary web app.

A single-endpoint Flask service that returns the Armenian Church lectionary
readings for a given day, computed by
``armenian_lectionary.compute_armenian_lectionary``.
"""

import datetime
import os

from flask import Flask, jsonify, request
from flask_limiter import Limiter

from armenian_lectionary import (
    compute_armenian_lectionary, psalms_of_the_day, MAX_YEAR, MIN_YEAR, SUPPORTED_LANGUAGES,
)

# Supported date range: 1924 (the Armenian Church's adoption of the Gregorian calendar)
# onward, with no upper limit unless LECTIONARY_MAX_YEAR sets one. Both ends are
# env-overridable (LECTIONARY_MIN_YEAR / LECTIONARY_MAX_YEAR). Imported from the engine rather than redefined here: the engine enforces
# the same bound and would raise, so a second copy could only ever drift into a 500.
# What this endpoint adds is the HTTP shape -- a 400 with the range spelled out.
# max_year is null when there is no upper limit.
_SUPPORTED_RANGE = {
    "min_year": MIN_YEAR,
    "max_year": None if MAX_YEAR >= datetime.MAXYEAR - 1 else MAX_YEAR,
}

# Per-client rate limits (abuse protection). Semicolon-separated, env-overridable.
RATE_LIMITS = [
    part.strip()
    for part in os.environ.get(
        "LECTIONARY_RATE_LIMITS", "60 per minute;600 per hour"
    ).split(";")
    if part.strip()
]
# Storage for the limiter's counters. Defaults to per-process memory, which keeps
# hosting cost at ~$0. Counters are NOT shared across gunicorn workers or Cloud Run
# instances, so effective limits scale with (workers x instances) -- acceptable for
# basic abuse protection at low volume. For exact global limits, set this to a shared
# backend, e.g. LECTIONARY_RATELIMIT_STORAGE_URI=redis://<memorystore-host>:6379.
RATE_LIMIT_STORAGE_URI = os.environ.get("LECTIONARY_RATELIMIT_STORAGE_URI", "memory://")

app = Flask(__name__)
# Emit Armenian script natively instead of \uXXXX escapes.
app.json.ensure_ascii = False


def _client_ip():
    """Real client IP. Cloud Run / proxies put it first in X-Forwarded-For."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "127.0.0.1"


limiter = Limiter(
    key_func=_client_ip,
    default_limits=RATE_LIMITS,
    storage_uri=RATE_LIMIT_STORAGE_URI,
    app=app,
)


@app.errorhandler(429)
def ratelimit_exceeded(exc):
    """Return the rate-limit rejection as JSON, consistent with other errors."""
    return jsonify({
        "error": "Rate limit exceeded.",
        "detail": str(getattr(exc, "description", exc)),
    }), 429


@app.route("/")
def index():
    """Self-documenting root describing how to use the API."""
    return jsonify({
        "service": "Armenian Lectionary API",
        "endpoints": {
            "/readings": {
                "query_params": {
                    "date": "YYYY-MM-DD (optional; defaults to today)",
                    "language": "en (default) or hy for Armenian (optional; alias: lang)",
                },
                "example": "/readings?date=2026-04-05&language=hy",
            },
            "/psalms": {
                "query_params": {"date": "YYYY-MM-DD (optional; defaults to today)"},
                "example": "/psalms?date=2026-12-02",
            },
        },
        "supported_range": _SUPPORTED_RANGE,
    })


@app.route("/health")
@limiter.exempt
def health():
    """Liveness/readiness check."""
    return jsonify({"status": "ok"})


def _requested_date():
    """``(date, None)`` for ``?date=YYYY-MM-DD`` (default today), or ``(None, error
    response)`` when it does not parse or is outside the supported range."""
    date_str = request.args.get("date")
    if date_str:
        try:
            target_date = datetime.date.fromisoformat(date_str)
        except ValueError:
            return None, (jsonify({
                "error": f"Could not parse date {date_str!r}.",
                "expected_format": "YYYY-MM-DD"
            }), 400)
    else:
        target_date = datetime.date.today()

    if not (MIN_YEAR <= target_date.year <= MAX_YEAR):
        return None, (jsonify({
            "error": f"Date {target_date.isoformat()} is outside the supported range.",
            "supported_range": _SUPPORTED_RANGE,
            "note": ("The Armenian Church adopted the Gregorian calendar on "
                     "1 January 1924; earlier dates are not served.")
        }), 400)
    return target_date, None


@app.route("/readings")
def readings():
    """Return the lectionary readings for ``?date=YYYY-MM-DD`` (defaults to today)."""
    target_date, error = _requested_date()
    if error:
        return error

    language = request.args.get("language", request.args.get("lang", "en"))
    if language not in SUPPORTED_LANGUAGES:
        return jsonify({
            "error": f"Unsupported language {language!r}.",
            "supported_languages": list(SUPPORTED_LANGUAGES),
        }), 400

    result = compute_armenian_lectionary(target_date, language=language)
    # Season is an internal tier-provenance label ("which resolution mechanism served
    # this day"), not a liturgical fact about the date, and it isn't derived consistently
    # across tiers yet -- so it stays in the package-level dict for internal/dev use but
    # is not served over HTTP. A future effort should investigate deriving a genuinely
    # date-based, tier-independent season before this could be served again.
    result.pop("Season", None)
    return jsonify(result)


@app.route("/psalms")
def psalms():
    """Return the psalms of the day for ``?date=YYYY-MM-DD`` (defaults to today): a list,
    one item per sung psalm, empty when the day's psalm is not served (see
    ``armenian_lectionary.psalms``)."""
    target_date, error = _requested_date()
    if error:
        return error
    return jsonify({"Date": target_date.isoformat(),
                    "Psalms": psalms_of_the_day(target_date)})


if __name__ == "__main__":
    # Port 5001 avoids macOS AirPlay Receiver, which listens on :5000.
    app.run(host="127.0.0.1", port=5001, debug=True)
