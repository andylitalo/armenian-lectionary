# Armenian Lectionary

A self-contained, **offline** engine that returns the Armenian Church
(Տօնացոյց / Ճաշոց) scripture readings for any day. Use it two ways:

- **`pip install armenian-lectionary`** — import the engine into any Python app
  and generate readings offline (see [Use the engine offline](#use-the-engine-offline-python-package)).
- **Hosted API** — HTTP endpoints on Google Cloud Run for network-tolerant or
  non-Python callers.

No network is used at runtime. The readings are produced by a calendar
**algorithm** combined with an embedded, cross-year-validated **data table**.

**Live:** the service is hosted on Google Cloud Run at
**https://lectionary.andylitalo.com** — try it:

```bash
curl "https://lectionary.andylitalo.com/readings"                 # today
curl "https://lectionary.andylitalo.com/readings?date=2026-04-05" # any date from 1924 on
```

## How it works

The Armenian lectionary is one of the oldest in Christendom, and most of its
sanctoral is **movable** — commemorations are anchored to feasts, not civil
dates (e.g. Sts. Hripsime always falls on Easter + 57, so it drifts year to
year). The engine therefore works in two steps:

1. **Calendar framework** (`armenian_lectionary/engine.py`) computes each date's
   *liturgical coordinates* from the feast chain:
   - **Easter** (Meeus/Jones/Butcher, Gregorian as the Armenian Church uses
     since 1 January 1924) anchors Pre-Lent → Lent → Holy Week → Eastertide → Pentecost →
     post-Pentecost → Transfiguration (Easter + 98).
   - **Solar feasts** — Assumption (Sun closest to Aug 15), Exaltation of the
     Cross (Sun closest to Sep 14), Heesnak/Advent (Sun closest to Nov 18).
   - **Fixed feasts** — Theophany/Nativity (Jan 6), Presentation (Feb 14),
     Annunciation (Apr 7), etc.
2. **Embedded table** (`lectionary_data.json`) maps each coordinate to the
   actual readings. It was distilled and **cross-year validated** from 13 years
   (2014–2026) of the authoritative Tonatsooyts: an entry is kept only if every
   year that hit that coordinate agreed on the readings.

### Accuracy

Checked day by day against the published calendar for **2001–2026** (9,496 days;
sacredtradition.am, the reference used in development). 2027 was held out.

| Metric | Result |
|--------|--------|
| Coverage (any readings shipped) | **100.00%** (9,496 / 9,496) |
| Exact reading match | **99.15%** (9,415 / 9,496) |
| Wrong (validated tier hit but mismatched) | **0** |
| Blank (no readings available) | **0 days** |

The hard invariant holds: a **validated** entry (`Source` `validated-table` /
`validated-composite`) is never wrong against the reference. The 81 days that are not
byte-exact are deliberate: a verse-numbering convention on the same pericope, or a reading
where the printed Տօնացոյց and an official Օրացոյց correct the reference (each registered
in [`dev/source_corrections.py`](dev/source_corrections.py)). Regenerate these figures with
`python dev/compare_app.py`.

### Coverage: 1924 onward

The engine serves any date from **1924**, when the Armenian Church adopted the Gregorian
calendar (encyclical of Catholicos Gevorg V, November 1923, in force 1 January 1924; the
Patriarchate of Jerusalem kept the Julian calendar and is not modeled). There is no upper
limit. A day's readings depend on the **year type** — the date of Easter and whether the
year is leap — and each year type was verified against the printed Տօնացոյց, not only the
years the reference calendar covers. Of the 194,309 days of 2001–2532, none is served
without a stated basis: 225 rest on an inferred rule (below) and say so in `Confidence`.
One year type lies outside what was verified: a **leap year with Easter on April 25**,
which does not occur between 1924 and 2532.

### How the readings are derived

Every served day traces to one of these, in order of authority. The per-question records,
with page and line references into the print, are in [`docs/sources/`](docs/sources/).

| Source | What it settles |
|---|---|
| **Տօնացոյց**, 4th ed., St. James Press, Jerusalem, 1915 | The rubric. Volume I gives each feast's canon and readings; Volume II lays out the movable saints for each of the 36 year types. Read from a line-by-line transcription checked against the page images ([grabar-ocr](https://github.com/andylitalo/grabar-ocr)) |
| **Official Օրացոյց** (Etchmiadzin 2020, 2025, 2026; Antelias 2020–2023, 2025) | The Church's published practice where the print is silent or the reference differs: [`calendar-checks.md`](docs/sources/calendar-checks.md) |
| **sacredtradition.am**, 2001–2026 | The day-by-day reference the table was built and tested against. Never contacted at runtime |
| **Vemkar Daily Lectionary** (Eastern Diocese) and the **Armenian Liturgical Companion** | Second witnesses, consulted on open questions only |

Where the print does not state a case, the engine follows an **inferred rule**: an answer
drawn from the book's own logic and from published precedent, adopted by the maintainer and
written up in [`docs/sources/inferred-rules.md`](docs/sources/inferred-rules.md) with its
basis and what would confirm or overturn it. A day served by one carries
`Confidence: "inferred-rule"` and a `Note` naming the rule.

| Rule | In brief | Outside support |
|---|---|---|
| IR-0, IR-6 | The Paschal table continues by its 532-year pattern; two misprinted cells corrected | The table's own pattern |
| IR-1 | In a leap year no movable saint is kept twice or left out | sacredtradition.am 2016; Vemkar 2016 |
| IR-2 | On a day printed "A, — and B" the first-named saint's readings are read | Antelias 2022, 2023; Etchmiadzin 2026 |
| IR-3 | A borrowed summer week reads the next unread Wednesday or Friday | Antelias 2021; Vemkar 2021 |
| IR-4 | The Nativity octave on the Barekendan Sunday of the Catechumens: both sets, the octave's first | sacredtradition.am 2008 (no Օրացոյց yet) |
| IR-5 | The Annunciation on the Sixth Sunday of Lent keeps the Sunday's readings | sacredtradition.am and Vemkar 2019 |
| IR-7 | The Presentation on a Barekendan Sunday: the feast's readings, then the Sunday's | Antelias 2021 |

### Feast-name accuracy

Every result also carries the **feast/fast name of the day** in the `"Liturgical Day"`
field. As of **1.1.0** this name is locked against the same authoritative ground truth:
the engine's commemoration matches the source on **all 9,495 days of 2001–2026 (100%)**,
with no exceptions and no allowlist (`tests/test_observance.py`). The engine always serves a
concrete, source-matched name — never a placeholder. As of **1.1.1** the name's
components (calendar-position label, commemoration, eve/status note) are joined with a
` — ` separator that mirrors the source's own `<br>` structure — e.g. `Twentieth day of
Eastertide — Remembrance of the Armenian Genocide (1915)` — instead of running together.

The match is checked on the **commemoration component** — the saint/feast identity. The
source string also prepends a *year-varying* calendar-position label ("Nth day of
&lt;Season&gt;", "Nth Sunday after &lt;Anchor&gt;") that a static engine cannot
byte-reproduce, so that positional prefix is normalized out on **both** sides before
comparison (`dev/observance_names.py`); a small set of reviewed companion-enumeration and
transliteration variants are reconciled symmetrically (`dev/source_corrections.canonical_commem`).
Naming nuances may still be refined as experts review. Audit with `python dev/observance_audit.py`.

### Eight-mode cycle

Every result includes a structured `"Mode"` object. Its `"Tone"` is the canonical
Armenian abbreviation for the day's eight-mode (ութ ձայն) assignment—`ԱՁ`, `ԱԿ`,
`ԲՁ`, `ԲԿ`, `ԳՁ`, `ԳԿ`, `ԴՁ`, or `ԴԿ`—and its integer `"Number"` is the corresponding
stable value from 1 through 8. Both values are liturgical identifiers and are unchanged
by `language`. The cycle is re-anchored at Great Barekendan (`ԴԿ`, 8), advances daily
from there, and places Easter Sunday at `ԱՁ`, 1; earlier dates continue from the preceding
Easter instead of restarting on January 1. The calculation is date-only and constant-time.
Tests exercise all 9,495 dates from 2001–2026, with SacredTradition fixtures spanning
every year and the annual reset; `calculate_liturgical_mode(date)` returns the same
`{"Tone": tone, "Number": number}` record without resolving the readings.

### Source fidelity & known typos

The engine treats the printed Տօնացոյց (Tōnatsooyts) as the **primary source** and
sacredtradition.am as a **test oracle** (see `dev/source_corrections.py`). Systematic
versification-convention differences are corrected on the source-derived tiers; confirmed
**typographical errors** in the printed source are catalogued in the digitization repo,
next to the source, at
[`grabar-ocr` `corpus/TYPOS.md`](https://github.com/andylitalo/grabar-ocr/blob/main/corpus/TYPOS.md),
and where a source typo would yield a wrong reading the engine ships the corrected value.

For example, the **eve of the Presentation of the Lord (Feb 13)** Proverbs reading is
printed in the Tōnatsooyts (First Volume p. 462) as `Առակ. Ը. 22 … վ. 24`
("Proverbs 8:22-24"), but its quoted endpoint «որ զճանապարհս իմ պահիցէ» is verbatim the
close of **Proverbs 8:34** (the singular «պահիցէ» distinguishes it from the near-identical
8:32) — a transposed digit, `24` for `34`. The engine ships the corrected
`Proverbs 8.22-34`, which sacredtradition renders unanimously (23/23 Feb-13 eve years,
26/26 Feb-14 feast years). See
[`grabar-ocr` `corpus/TYPOS.md`](https://github.com/andylitalo/grabar-ocr/blob/main/corpus/TYPOS.md)
for the full analysis.

## Setup & run

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt   # web layer (Flask, gunicorn)
pip install -e .                  # the lectionary engine package
python app.py                     # serves http://127.0.0.1:5001
```

## Endpoint

### `GET /readings?date=YYYY-MM-DD&language=en`

`date` is optional (defaults to today). Supported range is **1924 onward**
(env-overridable via `LECTIONARY_MIN_YEAR` / `LECTIONARY_MAX_YEAR`); an earlier date
returns HTTP 400 with a message explaining the range.
`language` is optional — `en` (default) or `hy` for Classical Armenian (alias
`lang`); an unsupported value returns HTTP 400. In `hy` the feast name and the
scripture book names come back in Armenian (`?date=2026-04-05&language=hy` →
`"ՅԱՐՈՒԹԻՒՆ ՏԵԱՌՆ ՄԵՐՈՅ ՅԻՍՈՒՍԻ ՔՐԻՍՏՈՍԻ (Զատիկ)"`, `"Աւետարան ըստ Յովհաննէսի
20.1-18"`); provenance fields stay English. Example:

```bash
curl "https://lectionary.andylitalo.com/readings?date=2026-06-01"
```

```json
{
  "Date": "2026-06-01",
  "Liturgical Day": "Sts. Hripsime and Her Companions",
  "Mode": {
    "Tone": "ԱԿ",
    "Number": 2
  },
  "Readings": {
    "Old Testament": ["Proverbs 31.29-31", "Isaiah 61.10-62.3"],
    "Epistle": ["St. Paul's Epistle to the Romans 15.30-16.2"],
    "Gospel": ["Matthew 10.26-33"]
  },
  "ReadingsList": ["Proverbs 31.29-31", "Isaiah 61.10-62.3",
                   "St. Paul's Epistle to the Romans 15.30-16.2",
                   "Matthew 10.26-33"],
  "ReadingsRefs": [
    {"book": "Proverbs", "start_chapter": 31, "start_verse": 29,
     "end_chapter": 31, "end_verse": 31, "citation": "Proverbs 31.29-31"},
    {"book": "Isaiah", "start_chapter": 61, "start_verse": 10,
     "end_chapter": 62, "end_verse": 3, "citation": "Isaiah 61.10-62.3"}
  ],
  "Observances": [
    {"id": "hripsime_and_her_companions", "name": "Sts. Hripsime and Her Companions",
     "is_fast": false, "is_comm": true}
  ],
  "ObservanceIds": ["hripsime_and_her_companions"],
  "Source": "validated-table"
}
```

`ReadingsRefs` gives the same readings as structured
`{book, start_chapter, start_verse, end_chapter, end_verse, citation}` dicts, one per
sub-reference, so a consumer does not have to parse citation strings like
`"Mark 15.42-16.1"` back apart itself. `book` is always the canonical English head,
independent of `language`. A composite citation — currently only the Daniel/Azariah
reading, `"Daniel 3.1-23, Azariah. 1-68"` — expands to two dicts sharing that
`citation` string, the back-pointer to their shared `ReadingsList` entry.

### Observances: the day as a list, with its marks

`"Liturgical Day"` is corrected data, not a stable key — a spelling fix or a source
correction can change the string a given day serves. `"Observances"` gives that day as the
ordered list it already is internally, one entry per component:

```python
>>> r = compute_armenian_lectionary(datetime.date(2004, 11, 21))
>>> r["Liturgical Day"]
'Eleventh Sunday of the Holy Cross — Presentation of the Holy Mother of God to the Temple — Eve of the Fast of Advent'
>>> r["Observances"]
[{'id': 'eleventh_sunday_of_the_holy_cross', 'name': 'Eleventh Sunday of the Holy Cross',
  'is_fast': False, 'is_comm': False},
 {'id': 'presentation_of_the_holy_mother', 'name': 'Presentation of the Holy Mother of God to the Temple',
  'is_fast': False, 'is_comm': True},
 {'id': 'eve_of_fast_of_advent', 'name': 'Eve of the Fast of Advent',
  'is_fast': False, 'is_comm': True}]
```

- **`id`** is the stable catalog key, independent of `language` — what a consumer should
  persist instead of the display string. Once published, an id keeps meaning the same
  observance forever.
- **`name`** is that component's served text in the requested `language`, so
  `" — ".join(o["name"] for o in r["Observances"])` reproduces `"Liturgical Day"`. A
  consumer never has to split the display string.
- **`is_fast` / `is_comm`** are per-observance marks (below). A future attribute is a new
  **key** here, not a new top-level field.

`"ObservanceIds"` is the id projection of the same list, kept as its own field:

```python
>>> r["ObservanceIds"]
['eleventh_sunday_of_the_holy_cross', 'presentation_of_the_holy_mother', 'eve_of_fast_of_advent']
```

A day is identified by the whole ordered list, not any single id — some days name two to
four observances at once (a calendar position, a commemoration, an eve note). Resolution is
all or nothing: a day whose components cannot all be resolved (a thin install with no
catalog data, for instance) gets `[]` rather than a list with a hole in it, since a partial
list would silently identify a different day than the one actually served. **So an empty
list means "this day did not resolve" and nothing else — check it before reading the
marks.**

### The two marks, and why they are independent

`is_fast` says the observance is a fast. `is_comm` says it commemorates a person or an
event, as opposed to only locating the day in the calendar. **Neither is the other's
negation** — all four combinations occur:

| | `is_comm` | not `is_comm` |
|---|---|---|
| **`is_fast`** | `third_sunday_of_great_lent` — Sunday of the Prodigal Son | `wednesday_fast`, `great_friday` |
| **not `is_fast`** | `appearance_of_the_holy_cross` | `third_day_of_nativity` |

So a consumer rendering the day's saints and feasts filters on `is_comm`. Filtering on
`not is_fast` instead would put `Fifth day of Eastertide` on the same footing as the
Ascension — of the 390 ids served in range, 284 are not fasts but only 183 are
commemorations; the other 101 are bare position labels, carried on 2,534 days.

```python
>>> r = compute_armenian_lectionary(datetime.date(2026, 5, 3))
>>> r["Liturgical Day"]
'Fifth Sunday of Eastertide — Appearance of the Holy Cross'
>>> [o["name"] for o in r["Observances"] if o["is_comm"]]
['Appearance of the Holy Cross']
```

Both marks are **per-observance, not per-date**. `is_fast` does not answer "is this date a
fast day": the two differ on the 727 days in range that name both a fast and a
commemoration, and deciding the date needs feast/fast precedence rules this engine does not
implement. Likewise **5,070 of the 9,861 days in range carry no `is_comm` component at
all** — the weekly Wed/Fri fast alone is 1,334 — because those days commemorate nobody, so
an empty result there is a normal answer, not an error. A Holy Week day-name is a fast and
not a commemoration for the same reason: what the day commemorates is a separate component
beside it (`Great Friday — Remembrance of the Passion, …`).

One known gap: the deprecated `fast_day` id is never served, so on Dec 9 in 2005, 2011,
2016 and 2022 — the four days in range whose position label is the bare fast marker with
nothing more specific — no component is marked `is_fast` on a day the engine's own tables
call a fast. See CLAUDE.md, "A day's observances, and the marks on them".

### `GET /psalms?date=YYYY-MM-DD`

The psalm sung at the Midday service (Ճաշու ժամ) on that day, as the Տօնացոյց prints it.
It is a separate layer from the readings: the psalm follows the day (its observances and
weekday) and the hour, not the readings. `date` and its range work as in `/readings`.

```bash
curl "https://lectionary.andylitalo.com/psalms?date=2026-12-26"
```

```json
{
  "Date": "2026-12-26",
  "Psalms": [
    {"hour": "jashoo", "kind": "psalm",
     "refs": [{"book": "Psalms", "start_chapter": 5, "start_verse": 12,
               "end_chapter": 5, "end_verse": 12, "citation": "Psalms 5.12"}],
     "hy_refs": [{"book": "Psalms", "start_chapter": 5, "start_verse": 13,
                  "end_chapter": 5, "end_verse": 13, "citation": "Psalms 5.13"}],
     "cue": "Սաղ. Ե. կց. Տէր որպէս զինու. փոխ. Բանից իմոց",
     "line": "p458.072", "basis": "printed"}
  ]
}
```

- `Psalms` is a list with one item per sung psalm; today that is at most one, the Midday
  psalm. **It is empty** wherever nothing is served yet:
  - the Lenten Մեսեդի;
  - Holy Week and the great feasts;
  - Eastertide's cues that name three psalms;
  - a combination of observances never seen in 2001–2027.
- `refs` uses KJV numbering, and `hy_refs` the Armenian (Septuagint) numbering of the
  1895 Bible. The verse is the one the cue's `կց.` names, or the one its incipit begins.
- `cue` is the printed cue, and `line` the grabar-ocr line id it is printed on.
- `basis` is `"printed"`, or `"inferred rule IR-9"` on Nativity-fast weekdays, which the
  print leaves to "the psalm proper to the day" (`line` is then `null`;
  `docs/sources/inferred-rules.md`).

How the psalm is found, and where we differ from companion.achrct.org:
`docs/sources/tonatsooyts-psalm-of-the-day.md`.

An unparseable date returns HTTP 400. `GET /` returns usage JSON, and
`GET /health` returns `{"status": "ok"}` for liveness checks.

Requests are rate-limited per client IP (default **60/min, 600/hour**);
exceeding a limit returns HTTP 429. Limits are configurable via
`LECTIONARY_RATE_LIMITS`.

## Use the engine offline (Python package)

Don't want to depend on the hosted API — e.g. for a fully offline app? Install
the engine as a package. It has **no third-party dependencies** (Python 3.9+
standard library only), and all the readings data (the validated table plus the
source-derived saint & continua data) ships **inside the wheel**, so nothing is
fetched at runtime:

```bash
pip install armenian-lectionary
```

```python
import datetime
import armenian_lectionary

reading = armenian_lectionary.compute_armenian_lectionary(datetime.date(2026, 4, 5))
print(reading["Liturgical Day"])   # RESURRECTION OF OUR LORD JESUS CHRIST (Easter Sunday)
print(reading["Mode"])             # {'Tone': 'ԱՁ', 'Number': 1}
print(reading["ReadingsList"])     # ['John 20.1-18', 'Acts of the Apostles 1.1-8', ...]
print(reading["ReadingsRefs"][0])  # {'book': 'John', 'start_chapter': 20, 'start_verse': 1,
                                    #  'end_chapter': 20, 'end_verse': 18, 'citation': 'John 20.1-18'}
print(reading["ObservanceIds"])    # ['resurrection_of_our_lord'] -- stable across renames

# Armenian names: pass language="hy" (default "en"). ReadingsRefs' "book" stays English.
hy = armenian_lectionary.compute_armenian_lectionary(datetime.date(2026, 4, 5), language="hy")
print(hy["Liturgical Day"])        # ՅԱՐՈՒԹԻՒՆ ՏԵԱՌՆ ՄԵՐՈՅ ՅԻՍՈՒՍԻ ՔՐԻՍՏՈՍԻ (Զատիկ)
print(hy["ReadingsList"][0])       # Աւետարան ըստ Յովհաննէսի 20.1-18

# The Midday psalm: a list, empty when none is served (see GET /psalms).
psalm = armenian_lectionary.psalms_of_the_day(datetime.date(2026, 12, 2))
print(psalm[0]["refs"][0]["citation"])  # Psalms 86.2
```

The distribution name is **`armenian-lectionary`**; the import name is
**`armenian_lectionary`**. The public API is intentionally small —
`compute_armenian_lectionary(date, language="en")` and
`calculate_gregorian_easter(year)`, `psalms_of_the_day(date)`, plus the date-only
`calculate_liturgical_mode(date)` helper, which returns a `Mode`-shaped record with the
canonical Armenian `Tone` and integer `Number`, and the `MIN_YEAR` / `MAX_YEAR` bounds of
the supported range.
(Internal calendar helpers and constants remain importable from
`armenian_lectionary.engine` if you need them.)

### Command line

The package installs an `armenian-lectionary` console script that prints the
readings as JSON in native Armenian script:

```bash
armenian-lectionary                # today
armenian-lectionary 2026-04-05     # any date
python -m armenian_lectionary.cli 2026-04-05   # equivalent
```

### Gating on `Source` / `Confidence`

`compute_armenian_lectionary(date)` returns a `dict` and never makes a network call. It
raises `ValueError` for an unsupported `language`, or for a date before **1924**
(`MIN_YEAR`; both ends are exported and overridable via `LECTIONARY_MIN_YEAR` /
`LECTIONARY_MAX_YEAR`, and `REFERENCE_MIN_YEAR`–`REFERENCE_MAX_YEAR`, 2001–2027, name the
years checked day by day).
`calculate_liturgical_mode(date)` is unrestricted: it is pure arithmetic on the paschal
cycle and correct for any date.

Because the output blends tiers of differing certainty, **gate on the `Source` field** (and
`Confidence` where present) rather than assuming every result is authoritative:

- `validated-table` / `validated-composite` — the table distilled from the reference
  calendar, kept only where every year agreed; never wrong across the 9,496 checked days.
- `second-volume-cycle` — the row the Տօնացոյց Second Volume prints for the date in this
  year type (movable saints, transfers and joined days).
- `first-volume-cohort`, `first-volume-canon`, `first-volume-composite`,
  `first-volume-continua` — a First Volume canon or rubric applied to the day: the pre-Lent
  saints, the Annunciation, the eve of the Presentation, the weeks borrowed from the
  pattern after the Theophany octave.
- `generative-composite` — two observances on one day, combined by an inferred rule.
- `algorithmic-estimate` — no readings; not served on any day from 1924 to 2532.

`Confidence`, where present, is `"source-derived"` (the print states it for this year
type), `"inferred-rule"` (see [How the readings are derived](#how-the-readings-are-derived);
the `Note` names the rule) or `"validated"`. `"best-guess"` is no longer served on any day
from 1924 to 2532.


### License & data provenance

The package ships `LICENSE` (Apache-2.0) and `NOTICE` in its distribution
metadata. The bundled readings are traditional works of the Armenian Church and
are not claimed as original authorship — see
[Data provenance & attribution](#data-provenance--attribution) below.

## Deploy (Google Cloud Run)

The app is containerized (`Dockerfile`) and runs under gunicorn. Deploy from
source (Cloud Build builds the image):

```bash
gcloud run deploy lectionary --source . --region us-central1 \
  --allow-unauthenticated --memory 512Mi --min-instances 0 --max-instances 3
```

Scales to zero (~$0/month at < 1000 req/day). A custom domain is attached via
`gcloud run domain-mappings create`.

## Project layout

| Path | Purpose |
|------|---------|
| `pyproject.toml` | Package metadata + build config (hatchling); defines the `armenian-lectionary` distribution and console script. |
| `armenian_lectionary/` | The installable Python package. |
| `armenian_lectionary/engine.py` | Offline engine: calendar coordinates + table lookup. Public entry: `compute_armenian_lectionary`. |
| `armenian_lectionary/cli.py` | `armenian-lectionary` console entry point. |
| `armenian_lectionary/data/lectionary_data.json` | Embedded, validated readings table (shipped in the wheel). |
| `armenian_lectionary/data/{second_volume_cycles,saint_readings,saint_schedule}.json` | Shipped source-derived saint data (Tōnats'oyts Second Volume laydown) feeding the `second-volume-cycle` and `generative-saint` tiers. |
| `armenian_lectionary/psalms.py`, `armenian_lectionary/data/psalms.json` | The psalm of the day: `psalms_of_the_day`, and the table it reads (observances → printed cue → verse). |
| `app.py` | Flask app (`/readings`, `/psalms`); imports the package. |
| `Dockerfile` | Container image for Cloud Run (`pip install .` + gunicorn). |
| `dev/` | **Dev-only** tooling: ground-truth fetcher, analysis, table builder, comparison harness. Not used at runtime; not shipped in the package. |

### Rebuilding / extending the table (dev)

```bash
python dev/bulk_fetch.py 2014-01-01 2027-12-31   # cache ground truth (network)
python dev/build_table.py                        # rebuild & validate -> armenian_lectionary/data/lectionary_data.json
python dev/compare_app.py                        # runtime accuracy report
python dev/build_psalms.py                       # psalms.json + dev/psalm_cue_review.tsv
```

`sacredtradition.am` is used **only** as the development ground-truth source;
the shipped app never contacts it.

## Data provenance & attribution

The readings in `lectionary_data.json` are **distilled and cross-year validated**
against the authoritative Տօնացոյց (Tōnatsooyts) and Ճաշոց of the Armenian Church.

The sources, and how each is used, are set out under
[How the readings are derived](#how-the-readings-are-derived).

**Discrepancy policy.** Where sacredtradition.am and the printed Տօնացոյց differ, the
engine follows the print, and an official Օրացոյց where one was checked. Each such reading
is registered in [`dev/source_corrections.py`](dev/source_corrections.py). Verse-numbering
differences on the same pericope are recorded and left as they are.

The distilled table is provided for reference and study — for liturgical use, verify
against authoritative published sources.

## License

Code and configuration in this repository are licensed under the
**Apache License 2.0** — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The
underlying liturgical calendar and scripture readings are traditional works of the
Armenian Church and are not claimed as original authorship here; see *Data
provenance & attribution* above.

The source records in [`docs/sources/`](docs/sources/) are licensed separately, under
**CC BY-NC 4.0** (see [`docs/sources/LICENSE`](docs/sources/LICENSE)), because they quote
the digitized Տօնացոյց from the grabar-ocr corpus, whose OCR was produced with Calfa's
CC BY-NC models. That directory is not part of the published package.
