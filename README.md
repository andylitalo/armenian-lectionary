# Armenian Lectionary

A self-contained, **offline** engine that returns the Armenian Church's scripture
readings for any day, as the Տօնացոյց (Jerusalem, 1915) appoints them. Use it two ways:

- **`pip install armenian-lectionary`** — import the engine into any Python app
  and generate readings offline (see [Use the engine offline](#use-the-engine-offline-python-package)).
- **Hosted API** — one HTTP endpoint on Google Cloud Run for network-tolerant or
  non-Python callers.

No network is used at runtime. The readings are produced by a calendar
**algorithm** combined with an embedded, cross-year-validated **data table**.

The data may still contain errors, and places where it departs from the print. The
discrepancies already known are recorded chiefly in
[`docs/sources/unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md), the
[inferred-rules register](docs/sources/inferred-rules.md) (how a fast day is marked:
[IR-25](docs/sources/inferred-rules.md#ir-25)),
[`docs/sources/print-serve.tsv`](docs/sources/print-serve.tsv) and
[`docs/verification/`](docs/verification/README.md). If you find another, or read the
print otherwise, see
[Reporting a correction or another reading](#reporting-a-correction-or-another-reading).

**Live:** the service is hosted on Google Cloud Run at
**https://lectionary.andylitalo.com** — try it:

```bash
curl "https://lectionary.andylitalo.com/readings"                 # today
curl "https://lectionary.andylitalo.com/readings?date=2026-04-05" # any date from 1924 on
```

## Start here

| If you want to… | Read |
|---|---|
| get a day's readings over HTTP | [Endpoint](#endpoint): the parameters and the response at a glance, then the sample |
| use the engine in your own app | [Use it in your project](#use-it-in-your-project), then [the Python package](#use-the-engine-offline-python-package) |
| know why an Armenian lectionary is hard, and the words used here | [The Armenian lectionary in brief](#the-armenian-lectionary-in-brief) |
| know how far a reading can be trusted | [Gating on `Source` / `Confidence`](#gating-on-source--confidence) and [`Basis`](#basis-what-each-reading-rests-on) |
| check a reading against the print or another source, or find a known misprint | [Where to find the errata, decisions and checks](#where-to-find-the-errata-decisions-and-checks) |
| report an error, or another reading of the print | [Reporting a correction or another reading](#reporting-a-correction-or-another-reading) |
| contribute | [Contributing](#contributing), [Project layout](#project-layout) and [`CLAUDE.md`](CLAUDE.md) |

## Contents

- [The Armenian lectionary in brief](#the-armenian-lectionary-in-brief): the terms, and [what this project adds](#what-this-project-adds)
- [Where to find the errata, decisions and checks](#where-to-find-the-errata-decisions-and-checks)
- [How it works](#how-it-works): [accuracy](#accuracy), [coverage](#coverage-1924-onward),
  [the sources, in order of authority](#how-the-readings-are-derived),
  [how far they agree](#how-far-the-sources-agree),
  [where the engine differs from each](#where-the-engine-differs-from-each-source),
  [feast names](#feast-name-accuracy), [the eight modes](#eight-mode-cycle),
  [source fidelity](#source-fidelity--known-typos)
- [Setup & run](#setup--run)
- [Endpoint](#endpoint): [`Services`](#services-what-is-read-in-each-service)
  ([forward compatibility](#forward-compatibility)),
  [`NonScriptureReadings`](#nonscripturereadings-the-readings-that-are-not-scripture),
  [`OfficeGospels`](#officegospels-the-sunday-office-gospels),
  [`Psalms`](#psalms-the-psalms-sung-in-each-service),
  [Versification](#versification-the-1895-base-the-print-and-the-alignment),
  [`Basis`](#basis-what-each-reading-rests-on), [`see`](#see-a-sees-calendar),
  [`Observances`](#observances-the-day-as-a-list-with-its-marks) and
  [their marks](#the-two-marks-and-why-they-are-independent)
- [Use it in your project](#use-it-in-your-project)
- [Use the engine offline (Python package)](#use-the-engine-offline-python-package):
  [command line](#command-line), [gating on `Source` / `Confidence`](#gating-on-source--confidence)
- [Deploy](#deploy-google-cloud-run), [Project layout](#project-layout),
  [Rebuilding the shipped data](#rebuilding-the-shipped-data-dev)
- [Reporting a correction](#reporting-a-correction-or-another-reading),
  [Contributing](#contributing), [Data provenance](#data-provenance--attribution),
  [License](#license)

## The Armenian lectionary in brief

Which scripture is read on a day depends on much more than the date. The book that appoints
it, the Տօնացոյց, is a 1915 print in Classical Armenian, in two volumes. Most of its year
is counted from Easter, which falls on any of 35 dates, from two feasts kept on the Sunday
nearest a date, and from the Sunday nearest November 18, which opens Advent. Other feasts
keep a fixed date, and where one lands on a movable day the print's canons say how the two
are read together, where they say. A day has several
services, each with its own readings. And each see of the Church publishes a yearly
calendar that does not always agree with the print, or with the other sees. The engine
serves the print; where the print is silent it follows an inferred rule and says so; and
every difference from the other sources is recorded.

| Term | What it means here | Detail |
|---|---|---|
| **Տօնացոյց** (Tōnatsooyts) | The book of the feasts and their readings. The engine serves the 4th edition (St. James Press, Jerusalem, 1915), read from a line-by-line transcription checked against the page images. The one source of truth | [How the readings are derived](#how-the-readings-are-derived) |
| **First Volume** | The canons: for each feast, and each day of the movable cycle, its readings and the rubrics that give each reading its service | [`scan-pages.md`](docs/sources/scan-pages.md) |
| **Canon** | The print's set of propers for one feast or saint. A printed line may join several canons, each its own observance id; a day's other observances are calendar positions ("Third day of Nativity", "Wednesday Fast"), with `is_comm` false | [Observances](#observances-the-day-as-a-list-with-its-marks) |
| **Second Volume** | One calendar per year letter (36 sections), setting the movable saints, the transfers and the joined days onto the dates of that year. It prints no readings: those are the First Volume's | [`second_volume_index.md`](docs/sources/second_volume_index.md), [`second_volume_laydown.tsv`](docs/sources/second_volume_laydown.tsv) |
| **Taregir** (year letter) | The letter the print's 532-year table gives each year. It codes the Julian Easter date, one letter for each of the 35 dates, with Ք, a leap-only 36th | [`great_paschal_cycle_index.md`](docs/sources/great_paschal_cycle_index.md) |
| **Year type** | What fixes which Second Volume rows a year reads: the date of Easter and whether the year is leap. The print is Julian, and the Armenian Church has kept Easter by the Gregorian calendar since 1924, so the engine reads the section whose Easter date is the year's Gregorian Easter, not the letter the table names (a leap year reads January and February from the next section) | [Coverage](#coverage-1924-onward) |
| **Movable and fixed** | The movable cycle runs from Easter (Pre-Lent to the Transfiguration, Easter + 98), from the Assumption and the Exaltation of the Cross (the Sundays nearest August 15 and September 14), and from Heesnak, the Sunday nearest November 18, which opens Advent. Other feasts keep their dates, among them Theophany (January 6), the Presentation (February 14), the Annunciation (April 7), and the Birth, Presentation and Conception of the Mother of God (September 8, November 21, December 9) | [How it works](#how-it-works) |
| **Services and hours** | A day's readings are read in its services: the night and morning offices, the Midday (Ճաշու ժամ: the third, sixth and ninth hours, then the Liturgy's readings on a day with a Liturgy), the evening, and rites such as the Washing of Feet | [`Services`](#services-what-is-read-in-each-service) |
| **Ճաշոց** (Chashots) | The lectionary, Jerusalem, 1967. A second opinion on how to read the Տօնացոյց where it is unclear, not a source of readings. Where the print is unclear or mistyped its reading is served, each case registered: inferred rules [IR-20](docs/sources/inferred-rules.md#ir-20) and [IR-21](docs/sources/inferred-rules.md#ir-21), and three readings in [errata §4](docs/verification/tonatsooyts-errata.md#4-a-printed-number-its-own-words-disagree-with) | [`chashots.md`](docs/verification/chashots.md) |
| **Օրացոյց** (Oratsooyts) | A see's calendar for one year; most editions cite each day's Liturgy readings. Twenty editions are compared with the engine day by day | [`oratsoyts.md`](docs/verification/oratsoyts.md) |
| **See** | A seat of the Church with its own calendar: Etchmiadzin (the Mother See), Antelias (Cilicia), Constantinople, Jerusalem. The default response is the print's; `see=etchmiadzin` serves Etchmiadzin's calendar | [`see`](#see-a-sees-calendar) |
| **Versification** | The print numbers verses as the Armenian Bible of its day. A reading is served at the range of the 1895 Grabar Bible that holds the print's words (`citation`), with the print's own number (`printed`) and the KJV's or Nor Ejmiatsin's ranges to fetch the text by (`alignment`) | [Versification](#versification-the-1895-base-the-print-and-the-alignment) |
| **Inferred rule** (IR-n) | An answer the engine follows where the print does not state the case, drawn from the book's own logic and published precedent and adopted by the maintainer. Never presented as printed | [`inferred-rules.md`](docs/sources/inferred-rules.md) |
| **Line id** | A place in the print: `p518.016` is line 16 of page 518 of the scanned 1915 PDF (printed page 514) | [`scan-pages.md`](docs/sources/scan-pages.md) |
| **Mode** (tone) | The eight-mode cycle, one mode a day | [Eight-mode cycle](#eight-mode-cycle) |

### What this project adds

Besides the engine, the repository holds the print, tabulated and checked, as registers that
anyone can read:

- **The print as tables, with line ids**: every citation it prints
  ([`print-citations.tsv`](docs/sources/print-citations.tsv)), every day the Second Volume
  lays down ([`second_volume_laydown.tsv`](docs/sources/second_volume_laydown.tsv)), the
  service and part of every printed reading
  ([`reading-services.tsv`](docs/sources/reading-services.tsv)), its psalm cues
  ([`psalm-cues.tsv`](docs/sources/psalm-cues.tsv)), the Sunday office Gospels
  ([`office-gospels.tsv`](docs/sources/office-gospels.tsv)) and the readings that are not
  scripture ([`non-scripture-readings.tsv`](docs/sources/non-scripture-readings.tsv)). The
  transcription itself is [grabar-ocr](https://github.com/andylitalo/grabar-ocr)'s.
- **The alignment**: where each served reading's words sit in the 1895 Grabar Bible, and
  its ranges in the KJV and Nor Ejmiatsin, each with a fit
  ([`print-alignment.tsv`](docs/sources/print-alignment.tsv)).
- **`Basis`**: for each thing served, the print's lines or the inferred rule it rests on
  ([`Basis`](#basis-what-each-reading-rests-on), [`basis-cases.tsv`](docs/sources/basis-cases.tsv)).
- **Stable observance ids**, with English and Armenian names and fast and commemoration
  marks ([Observances](#observances-the-day-as-a-list-with-its-marks)), and every name
  correction behind them ([`observance-name-corrections.md`](docs/observance-name-corrections.md)).
- **The record of the sources**: the print's misprints, the calendars' misprints, the
  inferred rules, the open conflicts, and a day-by-day check against twenty Օրացոյց
  editions (next section).

## Where to find the errata, decisions and checks

| Looking for | Where |
|---|---|
| A misprint in the Տօնացոյց, and what is served for it | [`tonatsooyts-errata.md`](docs/verification/tonatsooyts-errata.md) (§1 the misprints in citations, §2 in the calendar; §4 the printed numbers the print's own words contradict; §5 where the transcription, not the print, is wrong). grabar-ocr keeps the same misprints in [`corpus/TYPOS.md`](https://github.com/andylitalo/grabar-ocr/blob/main/corpus/TYPOS.md) |
| Where the print's citation is served in place of sacredtradition.am's | [`print-serve.tsv`](docs/sources/print-serve.tsv) |
| A rule the print does not state | [`inferred-rules.md`](docs/sources/inferred-rules.md), summarized under [How the readings are derived](#how-the-readings-are-derived) |
| A question the sources answer differently, and where the engine departs from each source | [`unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md), and its [table of departures](docs/sources/unresolved-conflicts.md#where-the-engine-departs-from-each-source) |
| A misprint or a departure in an Օրացոյց | [`oratsoyts-errata.md`](docs/verification/oratsoyts-errata.md); every difference classed in [`oratsoyts-classes.tsv`](docs/verification/oratsoyts-classes.tsv) and [`oratsoyts-cross-edition.md`](docs/verification/oratsoyts-cross-edition.md) |
| The day-by-day check of the Օրացոյց editions | [`oratsoyts.md`](docs/verification/oratsoyts.md); the Etchmiadzin 2020 Տօնացանկ, a list of every day's readings, weekdays included, which `see` reads where the 2020 Օրացոյց prints none, in [`tonatsank-etchmiadzin-2020.md`](docs/verification/tonatsank-etchmiadzin-2020.md); the targeted checks in [`calendar-checks.md`](docs/sources/calendar-checks.md) |
| Where the Ճաշոց differs from the print | [`chashots.md`](docs/verification/chashots.md) |
| Where sacredtradition.am differs from the print | [`sacredtradition-discrepancies.md`](docs/verification/sacredtradition-discrepancies.md); each reading the engine serves otherwise is registered in [`dev/source_corrections.py`](dev/source_corrections.py) |
| A feast name served otherwise than the source | [`observance-name-corrections.md`](docs/observance-name-corrections.md), with the approved names in [`dev/observance_name_review.tsv`](dev/observance_name_review.tsv); what each day of 2026 and 2027 is called in [`observance-names-2026.tsv`](docs/observance-names-2026.tsv) and [`observance-names-2027.tsv`](docs/observance-names-2027.tsv) |
| The print checked section by section | [`verification-verify-annunciation.md`](docs/sources/verification-verify-annunciation.md), [`-prelent`](docs/sources/verification-verify-prelent.md), [`-presentation-eve`](docs/sources/verification-verify-presentation-eve.md), [`-summer`](docs/sources/verification-verify-summer.md), [`-second-volume`](docs/sources/verification-verify-second-volume.md), [`-decisions`](docs/sources/verification-verify-decisions.md) |
| The counts, source by source | [How far the sources agree](#how-far-the-sources-agree) and [Where the engine differs from each source](#where-the-engine-differs-from-each-source) |
| Every register and record | [`docs/verification/README.md`](docs/verification/README.md) and the docs index, [`docs/README.md`](docs/README.md) |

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
   (2014–2026) of sacredtradition.am's day-by-day calendar: an entry is kept only if
   every year that hit that coordinate agreed on the readings. Each year type was then
   checked against the printed Տօնացոյց. Where the site's reading differs from the print,
   the engine serves the print's (each registered in `dev/source_corrections.py`). Where
   the print numbers a reading otherwise, the engine serves the print's citation as
   `printed`, and in `ReadingsList` and `citation` the range of the 1895 Grabar Bible that
   holds the print's words, at output
   ([`docs/sources/print-serve.tsv`](docs/sources/print-serve.tsv);
   [Versification](#versification-the-1895-base-the-print-and-the-alignment); [Where the
   engine differs from each source](#where-the-engine-differs-from-each-source)).

### Accuracy

Checked day by day against sacredtradition.am for **2001–2026** (9,496 days), the
reference the table was built from. 2027 was held out. The site is a test oracle, not a
source of truth: the differences from it are summarized under
[Where the engine differs from each source](#where-the-engine-differs-from-each-source).

The check compares **which readings a day serves, not how they are numbered**. Before the
comparison, each of the site's citations is put in the form the engine serves
(`armenian_lectionary.print_citations.served_readings`): the print's citation where the
print numbers the reading otherwise, then the 1895 base that holds the print's words, with
the NKJV's book heads. How the numbers differ is under
[Versification](#versification-the-1895-base-the-print-and-the-alignment).

| Metric | Result |
|--------|--------|
| Coverage (any readings shipped) | **100.00%** (9,496 / 9,496) |
| Exact reading match | **99.29%** (9,429 / 9,496) |
| Wrong (validated tier hit but mismatched) | **0** |
| Blank (no readings available) | **0 days** |

The hard invariant holds: a **validated** entry (`Source` `validated-table` /
`validated-composite`) is never wrong against the reference (9,238 days). The 67 days that
differ are deliberate, each registered in
[`dev/source_corrections.py`](dev/source_corrections.py): the pre-Lent cohort's Luke
12.4-8, which the site reads to 12:9 (23 days); the day's readings the Canon of the
Annunciation keeps beside the feast in the Fifty Days (8); and days an inferred rule serves
(36: IR-4, IR-5, IR-7, IR-10, IR-11, IR-23, IR-24). Regenerate these figures with
`python dev/compare_app.py` (needs the reference cache).

### Coverage: 1924 onward

The engine serves any date from **1924**, when the Armenian Church adopted the Gregorian
calendar (encyclical of Catholicos Gevorg V, November 1923, in force 1 January 1924; the
Patriarchate of Jerusalem kept the Julian calendar and is not modeled). There is no upper
limit. A day's readings depend on the **year type** — the date of Easter and whether the
year is leap — and each year type was verified against the printed Տօնացոյց, not only the
years the reference calendar covers. Of the 194,309 days of 2001–2532, none is served
without a stated basis: 949 say in `Confidence` that they rest on an inferred rule (below,
with the rules that are not labelled there).
One year type lies outside what was verified: a **leap year with Easter on April 25**,
which does not occur between 1924 and 2532.

### How the readings are derived

The sources, in order of authority. Only the Տօնացոյց is a source of truth; the others
check it or clarify it where it is unclear or mistyped, and never override it where it is
clear. The per-question records, with page and line references into the print, are in
[`docs/sources/`](docs/sources/).

| Source | What it settles |
|---|---|
| **Տօնացոյց**, 4th ed., St. James Press, Jerusalem, 1915 | The rubric. Volume I gives each feast's canon and readings; Volume II lays out the movable saints for each of the 36 year letters (taregir). Read from a line-by-line transcription checked against the page images ([grabar-ocr](https://github.com/andylitalo/grabar-ocr)) |
| **Official Օրացոյց** (Antelias 2020–2026; Etchmiadzin 2013–2016, 2019, 2020, 2022–2027; Constantinople 2021) | Verification. The Church's published practice, which clarifies the print where it is unclear or mistyped and never overrides it where it is clear: [`calendar-checks.md`](docs/sources/calendar-checks.md). Every day of these twenty editions compared with the engine: [`docs/verification/oratsoyts.md`](docs/verification/oratsoyts.md), every difference by edition in [`oratsoyts-cross-edition.md`](docs/verification/oratsoyts-cross-edition.md). Etchmiadzin 2017 and 2018 (neither cites readings) and Antelias 1967 (which cites none on the pages read) were read for the open questions only: [`inferred-rules.md`](docs/sources/inferred-rules.md), [`unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md) (§13 by day type) and [`calendar-checks.md`](docs/sources/calendar-checks.md). Misprints and discrepancies: [`docs/verification/`](docs/verification/) |
| **Ճաշոց**, Jerusalem, 1967 | A second opinion on how to read the Տօնացոյց where its rubric is unclear. Not a source of readings, and not followed where it differs from a clear print (maintainer, 2026-12-13), with two registered exceptions, plain printed spans served as the Ճաշոց's excerpts: Palm Sunday's Midday Song of Songs reading ([IR-20](docs/sources/inferred-rules.md#ir-20)) and the Holy Forefathers' 1 Samuel, printed as one run, 15.34-16.13, whose second excerpt, 25.1, is inferred from the Ճաշոց, not printed ([IR-21](docs/sources/inferred-rules.md#ir-21)). The Conception on a Wednesday, which the Ճաշոց reads alone, was a third ([IR-19](docs/sources/inferred-rules.md#ir-19)) until the maintainer withdrew it on 2026-12-27. Where the print is unclear or mistyped, the Ճաշոց's reading is served: the excerpts of the readings the print marks as excerpted (Palm Sunday's morning Song, IR-20; the Holy Forefathers' Genesis, [IR-21](docs/sources/inferred-rules.md#ir-21)), and three readings whose printed number the print's own words contradict (Exodus 15.22-27, 1 Corinthians 1.1-9, Obadiah 1.21: [errata §4](docs/verification/tonatsooyts-errata.md#4-a-printed-number-its-own-words-disagree-with)). See [`docs/verification/chashots.md`](docs/verification/chashots.md) |
| **sacredtradition.am**, 2001–2026 | Where the engine started: the day-by-day reference the table was distilled from and is tested against. Not a source of truth. Never contacted at runtime |
| **Vemkar Daily Lectionary** (Eastern Diocese) | A second witness, consulted on open questions only |
| **Armenian Liturgical Companion** (ACHRCT, [companion.achrct.org](https://companion.achrct.org)) | A second witness for the readings, consulted on open questions only: it is one of the precedents for several inferred rules (below), and it is compared with the Օրացոյց in [`calendar-checks.md`](docs/sources/calendar-checks.md). Some Ճաշոց pages ([`chashots.md`](docs/verification/chashots.md)) and the Etchmiadzin Օրացոյց 2026 were read in its page scans. It decides between its own sources by their consensus, and many of its English commemoration names come from the diocese's past calendars (its author, 2026-12-18). Its English wording of commemorations is served where it is clearer or more correct than ours, the Armenian supports it, and anything it adds to the Armenian has an Armenian Church source ([`observance-name-corrections.md`](docs/observance-name-corrections.md) §0) |

#### How far the sources agree

Each number below is printed by the command beside it, on the current data. The book text,
the Bible witnesses, the calendars and the reference cache stay outside the repository; the
command says which it needs.

| Source | What is compared | Result | Command |
|---|---|---|---|
| **Տօնացոյց** | Every citation it prints, against the citations served (`printed`) | 1,539 printed citations. Of the 1,124 citations served, 1,029 match a printed one exactly, 94 nearly (a misprint read as meant, a verse more or fewer, a piece of a printed span such as the Holy Forefathers' Genesis and 1 Samuel 15.34-35), and 1, `1 Samuel 25.1`, is printed nowhere: the Ճաշոց supplies it ([IR-21](docs/sources/inferred-rules.md#ir-21)). Every printed citation is served on some day; the last, Isaiah 16.9-12, since 3.0.0 by [IR-24](docs/sources/inferred-rules.md#ir-24) | `python -m dev.print_pass --check` (needs the book text); [`print-citations.tsv`](docs/sources/print-citations.tsv) |
| **Bible witnesses**: the 1895 Grabar (arak29 transcription), the KJV, Nor Ejmiatsin, shavigh.am's Grabar | Where each served reading's words sit, and the ranges `alignment` serves | 1,127 entries. The 1895: for 30 citations the words sit in another range than the print's numbers, served at that base on 886 days of 2001–2027. KJV ranges: 1,061 exact, 85 partial ranges (83 entries; the KJV lacks some of the words, chiefly Septuagint pluses), 1 approximate (the Song of the Three Children in Daniel 3.1-90). Nor Ejmiatsin ranges: 1,128 exact, 8 partial. shavigh.am's Grabar, which covers only some books, supports the review (it explains three printed numbers: [errata §4](docs/verification/tonatsooyts-errata.md#4-a-printed-number-its-own-words-disagree-with)); no count | `python -m dev.print_pass.align --counts` and `--changes`; [`print-alignment.tsv`](docs/sources/print-alignment.tsv) |
| **Official Օրացոյց**, twenty editions | Every day with printed readings, against the engine's `ranges` (the 1895 base) | 4,384 printed days: 2,807 exact, 785 with the printed set within the engine's (the calendars print the Liturgy's readings only; this includes days a calendar reads the feast alone against the canon's rubric, departures listed in the errata and in `unresolved-conflicts.md` §7, §8 and §13), 107 the same readings in another order, **685 disagree** (236 of them only by printing the Տօնացոյց's number where the engine serves the 1895 base). **None is the engine's error by the print**. Etchmiadzin 2026-12-09 reads the day's pair that inferred rule IR-19 dropped; IR-19 was withdrawn on 2026-12-27, and the day agrees ([`oratsoyts.md`](docs/verification/oratsoyts.md) §9.4). Antelias 2026-12-09 reads the feast alone, as Antelias 2020 and Etchmiadzin 2015 and 2020: a departure from the served reading, within the engine's readings (§10) | `python dev/verify_oratsoyts.py <edition>.txt` on each edition (the publishers' texts, not committed), then `python dev/oratsoyts_cross_edition.py <editions> --write`; [`oratsoyts.md`](docs/verification/oratsoyts.md) §2 and §8 to §10 |
| **Ճաշոց** | Canon by canon, on the questions the print leaves open | 4 differences recorded (below) | [`chashots.md`](docs/verification/chashots.md) |
| **sacredtradition.am** | Every day of 2001–2026, after its citations are put in the served form (Accuracy, above) | 9,429 of 9,496 days exact, **67 differ**; the validated tier 9,238 exact, 0 wrong | `python dev/compare_app.py` (needs the reference cache) |
| **Vemkar**, the **Companion** | Consulted on open questions only | No count: neither is compared day by day | — |

Where the print does not state a case, the engine follows an **inferred rule**: an answer
drawn from the book's own logic and from published precedent, adopted by the maintainer and
written up in [`docs/sources/inferred-rules.md`](docs/sources/inferred-rules.md) with its
basis and what would confirm or overturn it. A day served by IR-3, IR-4, IR-5, IR-7, IR-10,
IR-11, IR-23 or IR-24 carries `Confidence: "inferred-rule"` and a `Note` naming the rule, and so
does a day of IR-1 served from the Second Volume's printed row (24 days in 1924–2532; its
other days keep their tier's label), and a day of IR-34 whose readings it changes (24 days
past 2532, in Easter April 25 leap years). The other rules are not named in `Confidence`:
IR-2's days are served `source-derived` (for example 2022-02-15 and 2023-02-06), and the
rules that change no reading (IR-12, IR-18, IR-22, IR-25, IR-27, IR-34 in 1924–2532 and the
service rules) keep their days' `Source` and `Confidence`. Since 3.1.0 every rule but IR-0 and IR-6 is named where it
applies: in the `rules` of the `Services` items it decides, and in the day's
[`Basis`](#basis-what-each-reading-rests-on), whose entry explains it. IR-0 and IR-6 correct
the Paschal table, which the engine does not read, so no served day rests on them.

| Rule | In brief | Outside support |
|---|---|---|
| IR-0, IR-6 | The Paschal table continues by its 532-year pattern; two misprinted cells corrected | The table's own pattern |
| IR-1 | In a leap year no movable saint is kept twice or left out | Etchmiadzin 2016; Etchmiadzin and Antelias 2024; sacredtradition.am 2016; Vemkar 2016 |
| IR-2 | On a day printed "A, — and B" the first-named saint's readings are read | Antelias 2022-02-15, 2023, 2025 and 2026; Etchmiadzin 2014, 2015-08-01, 2020, 2025, 2026. Against: Antelias 2020 and 2024, Antelias 2021 and 2022 on some days, and Constantinople 2021 read the first canon's books with the second canon's Gospel; Etchmiadzin 2015-12-05 reads the second canon's whole set. Kept 2026-12-25, following the Mother See (issue #136) |
| IR-3 | A borrowed summer week reads the next unread Wednesday or Friday | Antelias 2021; Vemkar 2021 |
| IR-4 | The Nativity octave on the Barekendan Sunday of the Catechumens: both sets, the octave day's first (January 13 in type Գ; since 3.0.0 also January 11 in type Ա, the sixth day; since 2026-12-30 January 12 in type Բ, the seventh, which no year of 1924–2532 has) | the Companion 2008; sacredtradition.am 2008 has both sets but lacks Colossians 2.8–15 and Luke 2.21 (no Օրացոյց yet) |
| IR-5 | The Annunciation on the Sixth Sunday of Lent keeps the Sunday's readings | the Companion and Vemkar 2019; sacredtradition.am 2019 and Etchmiadzin 2019 keep the Sunday's Gospel but not its Midday three |
| IR-7 | The Presentation on a Barekendan Sunday: the feast's readings with the Sunday's | Antelias 2021; the Companion 2021. Against: Constantinople 2021 reads the feast alone at Midday (reviewed 2026-12-23, kept as served) |
| IR-10 | The Presentation on a Sunday after the Nativity or the Second Sunday of Lent: the feast's readings, then the Sunday's Midday (provisional) | the Companion 2016, 2027 (which also keeps the Sunday's morning Gospel); Antelias 2021 for the Bun Barekendan, by analogy. Against: Etchmiadzin 2016 and 2027, sacredtradition.am and Vemkar 2016 read the feast alone |
| IR-11 | The Annunciation on Lazarus Saturday: the Saturday's morning readings, the feast's, then its Midday (kept by default, 2026-12-22) | the Companion 2001 |
| IR-12 | A great feast on a fast weekday, Monday to Friday, is read alone unless its canon says to read the day's readings too. Changes no reading; named in `Basis` | sacredtradition.am, the Companion, Etchmiadzin on the 5 cited days in 2013–2025 (2021 not to hand; 3 uncited days not counted). Antelias keeps the day's |
| IR-13 to IR-17 | Which service a reading is listed under where the print names none: after the morning office's items (IR-13), a Liturgy's readings with no service word (IR-14), the Andastan's bounds (IR-15), the Annunciation once on the great days (IR-16), Palm Sunday's John 12.44-50 at the Opening of the Doors (IR-17). Change no reading; named in the items' `rules` (and IR-13, IR-14 and IR-16 to IR-17 in `basis`) | The book's own practice; the Ճաշոց for IR-17 |
| IR-18 | A feast of the Mother of God on a Saturday, or December 9 on a Monday, Tuesday or Thursday, is read alone. Changes no reading | every cited Antelias and Etchmiadzin entry (15; Antelias 2026-11-21, which prints the Advent fast's Tuesday pair, already printed on 11-17, before the feast, is classed as a misprint and not counted); sacredtradition.am. Against: Constantinople 2021-12-09 prints the canon's Midday rubric, uncited, and its cited 2021-09-08 shows it means the day's pair by it (reviewed 2026-12-23, kept as adopted). Etchmiadzin 2018-09-08 has the same Midday rubric, uncited, but on every cited September 8 but the Sunday 2024-09-08 Etchmiadzin reads the rubric as the feast's own (§10) |
| IR-19 | Withdrawn 2026-12-27: the Conception (December 9) on a Wednesday was read alone, without the Wednesday's pair. It reads the pair again, by the canon's rubric | Etchmiadzin 2026-12-09 reads the pair, as sacredtradition.am serves it. Against: the Ճաշոց's Conception rubric; Antelias 2020 and 2026, Etchmiadzin 2015 and 2020; the Companion 2020, 2026 (`unresolved-conflicts.md` §7) |
| IR-20 | Palm Sunday's two Song of Songs readings are served as the Ճաշոց's excerpts, not the printed spans (Song 2.8-6.11, which the print marks as gathered; Song 1.1-2.3, a plain printed span). `printed` keeps the print's span | The Ճաշոց alone |
| IR-21 | The Holy Forefathers' Genesis (4.1-50.26, which the print marks as excerpted) and 1 Samuel (15.34-16.13, one run with no such note) are served as the Ճաշոց's twelve excerpts, one entry each, with `printed` the excerpt; 1 Samuel 25.1 is the Ճաշոց's, inferred, not printed. Changes nothing served | The Ճաշոց; sacredtradition.am serves the same twelve, and Vemkar (2019) reads the same 1 Samuel. Against: the Antelias calendars (2020–2023, 2025) and the Companion print 1 Samuel 15.34-16.13, the print's bounds |
| IR-22 | The Nativity fast's four numbered days fall, in order, on its days that are not a Friday, Saturday or Sunday (the name keeps the calendar's count); a Wednesday December 23 before the first great feast, and a Wednesday, Friday or Sunday December 29 after the last, read the "among the great feasts" sets. Changes no reading | Antelias 2020–2026 (the numbered days; 2020-12-23, 2026-12-23; 2021-12-29, 2023-12-29, 2024-12-29); sacredtradition.am. Etchmiadzin prints no readings on these days |
| IR-23 | The First Sunday after the octave on the Barekendan of the Catechumens: the First Sunday's morning Gospel and Midday, then the Barekendan's Midday (126 days in 1924–2532) | Etchmiadzin 2013 reads the First Sunday's Midday. Against: Etchmiadzin 2016 and 2027 and sacredtradition.am read the Barekendan's |
| IR-24 | Sts. Gordius, Polyeuctus and Grigoris, always named after another canon: the first-named canon's readings, then theirs, at Midday (609 days). For them only; IR-2 stays for the other joined days | none reads both sets. Antelias 2020, 2022, 2024 and Constantinople 2021 read their Gospel after the first canon's books; sacredtradition.am, Antelias 2021, 2023, 2025, 2026 and the Companion the first canon's alone |
| IR-25 | Where the weekly fast is marked (`is_fast`): a named fast or Lent stands through any feast, as printed; the festal seasons lift the weekly fast, which returns on Easter+45 and +47; on an ordinary Wednesday or Friday the Presentation, the Birth and Conception of the Mother of God and the Exaltation's Wednesday and Friday lift it. The print gives no decision on those five, so Etchmiadzin is followed. Changes names and marks, no reading | Etchmiadzin 2013–2027; the Companion outside the named fasts. Against: Antelias, Constantinople 2021 and sacredtradition.am keep the weekly fast on the five feasts; Antelias 2022–2026, Constantinople 2021 and sacredtradition.am mark the Assumption octave's Wednesday and Friday |
| IR-26 | On IR-18's days the Midday reads the feast's readings again (521 days; `Services` only). Changes no reading | the Ճաշոց's Birth, Presentation and Conception canons (on a Saturday, and on the days the Conception's list names); the Օրացոյցներ cite the feast's readings at the Liturgy on these days. Tuesday rests on IR-18 and the calendars, not the Ճաշոց |
| IR-27 | In the week an eight-week Holy Cross interval adds, the Wednesday and Friday read the Assumption's fourth-week pair (348 days). Changes no reading; named in `Basis` | sacredtradition.am (14 cached days); Antelias 2021 and 2022; Constantinople 2021, which names the Ճաշոց's week |
| IR-29 | One Myrrhbearers' Gospel each Sunday, chosen by the tone (`Mode.Number % 4`: 1 John, 2 Luke, 3 Mark, 0 Matthew); an `office_gospel` item, never a reading (30,558 Sundays) | the 2016 Etchmiadzin Ժամագիրք; the Companion on the 7 Sundays it shows one (2026-12-13 to 2027-01-31) |
| IR-30 | Matthew's burial part on the Sundays of Lent is 27.57–61, the Bun Barekendan's (609 Sundays) | The book's own Bun Barekendan |
| IR-31 | Pentecost keeps the Fifty Days' form, the resurrection part (609 Sundays) | Etchmiadzin 2013, 2023, 2027 start the whole form on the Sunday after Pentecost |
| IR-32 | The Healing Gospel gives way to any morning Gospel the Տօնացոյց prints, and on the feasts of the Cross; on the dominical feasts it is printed (13,792 Sundays rest on the inference: 11,356 where a morning Gospel is printed, 2,436 on a feast of the Cross) | none found. Against: the Companion 2027-01-17 |
| IR-33 | A reading the source serves on a day whose print does not give it is kept, unless the print drops it or reads it inside another of the day's readings: the virgins Nune and Mane's Song of Solomon 3.1-4, after the print's Song reading (609 days) | sacredtradition.am; the Ճաշոց reads 3:1-4 on the day, inside its one Song reading. Against: no Օրացոյց compared prints it |
| IR-34 | A winter's borrowed after-Vardavar week reads its Wednesday and Friday only once the three numbered pairs after the octave are spent (266 days in 1924–2532, which keep their readings; named in `Basis`). In an Easter April 25 leap year (first 3784) February 4 and 6 read the Cyprian week's pair, not the next week's, which is read again on February 11 and 13 (24 days through 9998) | sacredtradition.am: its 166 cached January days read the pattern's n-th in order (`verification-verify-decisions.md` Q3b), where a borrowed week holds an unread pattern day it is read first (2011-02-02, 2022-02-02), and once the pattern is spent the borrowed pair follows (2003-02-05) |

Questions the print leaves open and the sources answer differently are listed, with what
would settle each, in
[`docs/sources/unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md).

### Where the engine differs from each source

The engine follows the Տօնացոյց. Where another source gives a different reading, the
difference is taken back to the print and either corrected or recorded, with line ids.
Each source has a full register in [`docs/verification/`](docs/verification/README.md).
Case by case, with each source's practice on the days the print leaves open or the sources
read differently, the engine's departures are tabulated in
[Where the engine departs from each source](docs/sources/unresolved-conflicts.md#where-the-engine-departs-from-each-source).

| Source | Where the engine differs | Why, from the Տօնացոյց | Register |
|---|---|---|---|
| **Տօնացոյց** (its own misprints) | 117 citations are misprinted (four are slips of a margin verse number), and 12 lines of the Second Volume's calendar and the Paschal table (one of them uncertain). For a citation, the engine serves the reading the print's own words give, except where the row's last column says otherwise; the calendar misprints change nothing served | The incipit and explicit settle the number. Proverbs 8.22 «… վ. 24» on the eve of the Presentation ends «որ զճանապարհս իմ պահիցէ», which is 8:34 (p462.073), so the engine reads Proverbs 8.22-34 | [`tonatsooyts-errata.md`](docs/verification/tonatsooyts-errata.md) |
| **Օրացոյց** (twenty editions) | On the current data the twenty editions disagree with the engine on 685 of their 4,384 printed days ([`oratsoyts.md`](docs/verification/oratsoyts.md) §2). Each of the 850 citations behind them is classed ([`oratsoyts-cross-edition.md`](docs/verification/oratsoyts-cross-edition.md)): none the engine's error, 51 Տօնացոյց misprints the calendar copies (17 in Constantinople 2021 alone), 177 calendar misprints, 215 the publisher's own reading (among them Abgar's Isaiah 45.1-3 on the Tuesdays the Second Volume gives Theodosius's Book and Gospel), 26 questions the print does not settle (most of them the joined saints' days of issue #136), 380 the same reading in another numbering, and 1 rubric. For the first seven editions, as counted at 2.2.1, before that release's corrections, the differences came down to 157 distinct ones: 68 spans where the calendar prints the Տօնացոյց's verses and the engine does not, 24 spans where the calendar departs from the Տօնացոյց, 27 questions of the book's logic, 26 calendar misprints and 12 entries that are not citations | The engine's spans in the 68 come from the site: about half are the same words numbered otherwise, and the rest read a verse or more more or fewer. Since 3.0.0 the engine serves the print's numbers (all but the Holy Forefathers' Genesis and 1 Samuel: [`print-serve.tsv`](docs/sources/print-serve.tsv)). Where a calendar departs from a clear rubric, the engine keeps the rubric. For example, the canons of the Birth of the Virgin (September 8) and the Conception (December 9) close the Midday with «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" (p527.084–086, p546.015–017). So when either feast falls on a weekday the engine reads the feast's four and then the day's pair, except on December 9's saints' days (a Monday, Tuesday or Thursday) and on a Saturday (inferred rule IR-18), where it serves the feast alone and reads its readings again at Midday (IR-26). On December 9 on a Wednesday it reads the pair too: inferred rule IR-19, which read the feast alone there as the 2015 and 2020 calendars, Antelias 2026 and the Ճաշոց do, was withdrawn on 2026-12-27, following the rubric and Etchmiadzin 2026. Calendar entries on a Wednesday or Friday, and Etchmiadzin 2020-09-08 (after the rubric) and 2025-09-08 in the Holy Cross fast, print the feast alone. "The day's Book" is read as the Book and the Gospel (settled 2026-12-22). Two readings were corrected after the check: Ezekiel 34.23-27 for David and James (p548.040–042) and the Apostles James and Simon on September 2 (p567.068–071) | [`oratsoyts.md`](docs/verification/oratsoyts.md), [`oratsoyts-errata.md`](docs/verification/oratsoyts-errata.md) |
| **Ճաշոց** (Jerusalem, 1967) | Five differences so far. The Conception canon's Midday rubric says that on Thursday, Saturday, Monday and Wednesday the morning's Book and Gospel are read (printed p.344, in the maintainer's reading; whether its first letter is Thursday is open), so on a Wednesday December 9 the Ճաշոց would read the feast alone. For the virgins Nune and Mane the Ճաշոց reads one Song reading, 8:14, 3:1-4 and the Armenian addition's verses 3-6 (Ճաշոց PDF p524.024-054). And at Palm Sunday's Opening of the Doors it reads John 12.44-50 in place of the print's John 12.12-23, saying the Տօնացոյց is mistaken there (Ճաշոց PDF p177.045-070). And Palm Sunday's Midday Song reading, which the print gives as the plain span 1.1-2.3 (p471.085–087), the Ճաշոց reads as a cento that leaves out verses of that span and adds a phrase of 5:10 (Ճաշոց PDF p170.024-055). And the Holy Forefathers' 1 Samuel, which the print gives as one run, 15.34-16.13 (p518.016–017), the Ճաշոց reads as two excerpts, 15:34-35 and 25:1, stopping on the print's last word inside 25:1 (printed pp.170–171) | The Տօնացոյց's rubric names no exception (p546.015–017), and a Wednesday in St. James of Nisibis's fast has its own pair (p546.051–056), so the engine reads both. From 2026-12-23 to 2026-12-27 it read the feast alone on the Wednesday, as the Ճաշոց does, by IR-19, now withdrawn; on a saint's day or a Saturday it serves the feast alone by IR-18, and reads the feast's readings again at Midday, where the Ճաշոց reads the morning's (IR-26). For Nune and Mane the print's «Ը. 14 … վ. 24. անտխեղծ» (p509.024–025) is clear, so the engine serves 8.14 with the whole addition (9.1-6), and keeps the source's separate 3.1-4. At the Doors the print's John 12.12-23 is kept (p473.072–074), and John 12.44-50, which the source serves on the day, is read after it by IR-17. For Palm Sunday the Ճաշոց's pieces are served for both Song readings, the Midday's included, by IR-20, with `printed` the print's span: the incipit and explicit are the print's. For the Holy Forefathers the Ճաշոց's two 1 Samuel excerpts are served by IR-21: the print's line is taken to refer to them, and 25.1 is inferred from the Ճաշոց, not printed | [`chashots.md`](docs/verification/chashots.md) |
| **sacredtradition.am** | 15 corrections to readings, 4 kinds of day reordered, and the days a rule of the engine serves instead (a canon of the print, or an inferred rule where the print is silent). Also 230 of 412 English feast names, 16 Armenian commemoration names the print words otherwise (§11 of the register), the Genocide remembrance the site prints on the 14 April 24s of 2001–2014, before the martyrs' canonization in 2015 (not served, §9 of the register), and 84 printed citations the print numbers otherwise (a verse more or fewer, a heading verse, or the Armenian Bible's own division; the rows of `print-serve.tsv` whose `to` differs from `from`, the 2 `piece` rows aside), served in the print's numbers (since 3.0.0 at their 1895 base where the print's words give another range: see Versification): 74 as printed, 6 as a misprint's meaning (errata section 1), and 4 with the Song of Songs' Armenian addition, which the site leaves out (served as the Song's chapter 9). Two of the site's readings are not served: Palm Sunday's Song 4.16 and 6.9-11, which the print reads inside the morning cento 2.8-6.11. The sweep of the whole print of 2026-12-23 lists 45 kinds of difference, ST-01 to ST-45 (§7 of the register): 35 corrected, 2 partly corrected, 5 kept on purpose or agreed, and 3 readings of the hours outside the site's scope, which covers the Liturgy and special services: the Bun Barekendan's Myrrhbearers' Gospel, Matthew 27.57-61, served from 3.0.0; the uncited Myrrhbearers' Gospels on other Sundays, served from 3.1.0 as `OfficeGospels` (#168); and the Bun Barekendan's uncited night-office Gospel of the Crucifixion, not served (#85). The seven readings the print appoints that are not scripture, which the site lacks, are served by reference since 3.0.0 (`NonScriptureReadings`, #135) | For a reading, the print's words settle it. The site's Acts 2.25-32 for St. Gregory the Theologian is the print's «Ի. 25», chapter 20 (p462.023–025). Three are misprints the site copies from the print, such as Galatians 3.1-7 on Wednesday of Pentecost week, whose words are 4:1-7 (p505.022–024). The site's Matthew 14.27-36 on the feast of Holy Etchmiadzin is read by neither the print nor the Ճաշոց, whose evening Gospel is Matthew 24.27-35 (p508.073–081). The order is the order of the offices in the canon. Where the print is silent, the inferred rule says so in the response. For names, the site's English contradicts its own Armenian in places, misspells saints and leaves fasts unnamed; its Armenian keeps spellings the print's colophon corrected (p642.024–027) | [`sacredtradition-discrepancies.md`](docs/verification/sacredtradition-discrepancies.md), [`observance-name-corrections.md`](docs/observance-name-corrections.md), [`print-serve.tsv`](docs/sources/print-serve.tsv) |

### Feast-name accuracy

Every result also carries the **feast/fast name of the day** in the `"Liturgical Day"`
field. As of **1.1.0** the commemoration is checked against sacredtradition.am: the saint
or feast it names matches the site's on **all 9,495 days of 2001–2026 (100%)**, with no
allowlist (`tests/test_observance.py`). The one declared exception is the Genocide
remembrance the site prints on every April 24, which the engine serves from the martyrs'
canonization in 2015: on the 14 April 24s of 2001–2014 it is declined, and the test compares
the rest of the day ([§9](docs/observance-name-corrections.md#the-genocide-martyrs-from-2015)). That is a match of identity, not
of wording: the English the engine serves departs from the site's in 230 of 412 rows of
`dev/observance_name_review.tsv`, each with its evidence in
[`docs/observance-name-corrections.md`](docs/observance-name-corrections.md). The engine
always serves a concrete name — never a placeholder. As of **1.1.1** the name's
components (calendar-position label, commemoration, eve/status note) are joined with a
` — ` separator that mirrors the source's own `<br>` structure — e.g. `Twentieth day of
Eastertide — Remembrance of the Holy Martyrs of the Armenian Genocide` — instead of running together.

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
**typographical errors** in the printed source are catalogued in
[`docs/verification/tonatsooyts-errata.md`](docs/verification/tonatsooyts-errata.md) and in
the digitization repo, next to the source, at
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

| Parameter | Values | Default |
|---|---|---|
| `date` | `YYYY-MM-DD`, from **1924** on (env-overridable via `LECTIONARY_MIN_YEAR` / `LECTIONARY_MAX_YEAR`). An earlier date returns HTTP 400 with a message explaining the range; an unparseable one, HTTP 400 | today |
| `language` (alias `lang`) | `en`, or `hy` for Classical Armenian; any other value returns HTTP 400 | `en` |
| `see` (since 3.1.0) | `etchmiadzin`: the Etchmiadzin Օրացոյց's Liturgy readings and fast marks ([`see`](#see-a-sees-calendar)); any other value returns HTTP 400 with `supported_sees` | none: the Տօնացոյց as served |

In `hy` the feast name and the
scripture book names come back in Armenian (`?date=2026-04-05&language=hy` →
`"ՅԱՐՈՒԹԻՒՆ ՏԵԱՌՆ ՄԵՐՈՅ ՅԻՍՈՒՍԻ ՔՐԻՍՏՈՍԻ (Զատիկ)"`, `"Աւետարան ըստ Յովհաննէսի
20.1-18"`); provenance fields stay English: every id, `kind`, `case`, `rule`, `status`,
`about`, `ref`, `lines`, `basis` and `omitted` (whose citations keep the English NKJV heads,
as `printed` does). `Basis[].text` (since 3.1.0) follows `language` where the case has a
text in it; in 3.1.0 no case has its Armenian text yet, so under `hy` it is the English,
with `"text_language": "en"` ([`Basis`](#basis-what-each-reading-rests-on)).

`GET /` returns usage JSON, and `GET /health` returns `{"status": "ok"}` for liveness
checks. Requests are rate-limited per client IP (default **60/min, 600/hour**);
exceeding a limit returns HTTP 429. Limits are configurable via
`LECTIONARY_RATE_LIMITS`.

#### The response at a glance

| Key | What it is | Detail |
|---|---|---|
| `Date` | The date served | |
| `Liturgical Day` | The day's name in `language`: its observances joined by ` — `. Display text, corrected from release to release: not a key to store | [Feast-name accuracy](#feast-name-accuracy) |
| `Observances`, `ObservanceIds` | The day's observances in order, each with its stable `id`, `name` and `is_fast` / `is_comm` marks; and their ids alone | [Observances](#observances-the-day-as-a-list-with-its-marks) |
| `Mode` | The day's mode, `{Tone, Number}` | [Eight-mode cycle](#eight-mode-cycle) |
| `ReadingsList` | The day's lectionary readings, as citations in `language` | below |
| `ReadingsRefs` | The same readings, one structured entry each: the span, `citation`, `printed`, `correction`, `kind`, `ranges`, `mid_verse` and `alignment` (the ranges to fetch the text by) | below, and [Versification](#versification-the-1895-base-the-print-and-the-alignment) |
| `Services` | The day's services in order, each listing what is read in it by index into the lists here | [`Services`](#services-what-is-read-in-each-service) |
| `Psalms`, `OfficeGospels`, `NonScriptureReadings` | What the services read besides the lectionary readings: the psalm cues, the Sunday office Gospels, the readings that are not scripture | [`Psalms`](#psalms-the-psalms-sung-in-each-service), [`OfficeGospels`](#officegospels-the-sunday-office-gospels), [`NonScriptureReadings`](#nonscripturereadings-the-readings-that-are-not-scripture) |
| `Basis` | What the day rests on that no item carries: the inferred rules applied, readings not read, fast marks, the sources' conflicts (since 3.1.0) | [`Basis`](#basis-what-each-reading-rests-on) |
| `Source`, `Confidence`, `Note` | Which of the engine's mechanisms served the readings, how sure it is, and a note; `Confidence` and `Note` only where the mechanism gives them | [Gating](#gating-on-source--confidence) |
| `Language`, `See`, `Version` | The language of the names; the `see` asked for (only when one is); the release that served the response | below |

Example:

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
  "ReadingsList": ["Proverbs 31.29-31", "Isaiah 61.10-62.3",
                   "Romans 15.30-16.2", "Matthew 10.26-33"],
  "ReadingsRefs": [
    …,
    {"book": "Romans", "start_chapter": 15, "start_verse": 30,
     "end_chapter": 16, "end_verse": 2, "citation": "Romans 15.30-16.2",
     "printed": "Romans 15.30-16.2", "correction": null, "kind": "epistle",
     "ranges": [{"book": "Romans", "start_chapter": 15, "start_verse": 30,
                 "end_chapter": 16, "end_verse": 2}],
     "mid_verse": [],
     "alignment": [{"usfm": "ROM", "start_chapter": 15, "start_verse": 30,
                    "end_chapter": 16, "end_verse": 2, "numbering": "kjv",
                    "fit": "exact"}]},
    {"book": "Matthew", "start_chapter": 10, "start_verse": 26,
     "end_chapter": 10, "end_verse": 33, "citation": "Matthew 10.26-33",
     "printed": "Matthew 10.26-33", "correction": null, "kind": "gospel",
     "ranges": [{"book": "Matthew", "start_chapter": 10, "start_verse": 26,
                 "end_chapter": 10, "end_verse": 33}],
     "mid_verse": ["start"],
     "alignment": [{"usfm": "MAT", "start_chapter": 10, "start_verse": 26,
                    "end_chapter": 10, "end_verse": 33, "numbering": "kjv",
                    "fit": "exact"}]}
  ],
  "Services": [
    {"id": "midday", "name": "Midday Office", "hour": null,
     "items": [
       {"type": "psalm", "index": 0, "part": null, "basis": "rubric",
        "status": "printed", "rules": [], "lines": ["p507.002-003", "p507.001", "p506.072"]},
       {"type": "reading", "index": 0, "part": null, "basis": "rubric",
        "status": "printed", "rules": [], "lines": ["p507.003-004", "p507.001", "p506.072"]},
       …,
       {"type": "reading", "index": 3, "part": null, "basis": "rubric",
        "status": "printed", "rules": [], "lines": ["p507.009-010", "p507.001", "p506.072"]}]}
  ],
  "NonScriptureReadings": [],
  "Psalms": […],
  "OfficeGospels": [],
  "Basis": [],
  "Observances": [
    {"id": "hripsime_and_her_companions", "name": "Sts. Hripsime and Her Companions",
     "is_fast": false, "is_comm": true}
  ],
  "ObservanceIds": ["hripsime_and_her_companions"],
  "Source": "validated-table",
  "Language": "en",
  "Version": "3.1.0"
}
```

`Language` names the language of the names (`en` or `hy`), and `Version` (since 3.0.0) the
release of the package that served the response, the same as `armenian_lectionary.__version__`.
The sample shows the keys in reading order. The hosted API sends them in alphabetical order,
and in the Python dict `Version` is the last key.
The Python package also returns `Season`, which the hosted API leaves out: it labels which of
the engine's tiers served the day, not the liturgical season, and is not yet derived the same
way by every tier. `Confidence` and `Note` appear where the tier gives them (see
[Gating on `Source` / `Confidence`](#gating-on-source--confidence)).

`ReadingsRefs` gives the same readings as structured
`{book, start_chapter, start_verse, end_chapter, end_verse, citation, printed, correction,
kind, ranges, mid_verse, alignment}` dicts, so a consumer does not have to parse citation strings like
`"Mark 15.42-16.1"` back apart itself. It is **one entry per `ReadingsList` entry, in the
same order**. `book` is always the English head and `kind` (`old_testament`, `acts`,
`epistle` or `gospel`) is English too, whatever the `language`. `ranges` (since 3.0.0) lists
every range the citation names, each with the five span keys, and the entry's own span is
the first of them. Most citations name one range. A reading the 1895 Grabar Bible does not
hold as one range names several, one per piece (see [Versification](#versification-the-1895-base-the-print-and-the-alignment)
below): a Song of Songs reading with its chapter 9 (below), such as `"Song of Solomon
8.14, Song of Solomon 9.1-6"`, and the centos, such as Lamentations' `"Lamentations
3.22-34, Lamentations 4.20, Lamentations 3.55-56"`. The source's Daniel/Azariah composite
(`"Daniel 3.1-23, Azariah. 1-68"`, Jan 5 and Great Saturday) is served as the print cites
it, one reading, `"Daniel 3.1-90"`. `printed`, `mid_verse` and `alignment` (since 3.0.0) are described under
Versification. Read `alignment` to fetch the text.

The Song of Songs' Armenian addition (since 3.0.0) is the six verses the Grabar Bible
carries after 8:14. The 1895 text numbers them a second 8:1–6; the engine serves them as
**chapter 9**, to keep the numbers unique. The KJV and Nor Ejmiatsin do not have them, so
**no English Bible has a Song of Songs chapter 9**: a consumer must not fetch it from an
English text service. The print cites them within «Ը. 14». It reads them on the
Assumption and its fourth and seventh days (`"Song of Solomon 4.9-15, Song of Solomon
9.6"`) and on three virgins' days (`"Song of Solomon 8.14, Song of Solomon 9.1-6"`).
Under `language="hy"` each piece takes the Armenian head (`"Երգ երգոց 8.14, Երգ երգոց
9.1-6"`).

Palm Sunday's morning Song reading is a cento, "gathered from here and there" (p471.060–061),
printed at its outer bounds, 2.8-6.11, without its pieces. The Midday's is printed as a plain
span, 1.1-2.3 (p471.085–087). The Ճաշոց reads both as excerpts under one heading, and the
engine serves its excerpts, by inferred rule [IR-20](docs/sources/inferred-rules.md#ir-20)
(the maintainer's decision, 2026-12-22; for the Midday reading it rests on the Ճաշոց alone):
`"Song of Solomon 2.8-16, Song of Solomon 4.16, Song of Solomon 6.8-11"` and `"Song of
Solomon 1.1-4, Song of Solomon 1.6, Song of Solomon 1.9-11, Song of Solomon 1.2, Song of
Solomon 5.10, Song of Solomon 2.3"`, with `printed` the print's span. The source's separate
4.16 and 6.9-11 lie inside the printed span 2.8-6.11, so they are not served apart (they
would be read twice).

#### `Services`: what is read in each service

`Services` (since 3.0.0) lists the day's services, from the printed Տօնացոյց's rubrics,
and in each one what is read in it, in printed order: one list per service, `items`. An
item points into a top-level list by index, and its `type` says which list; it does not
copy the reading:

```python
for s in reading["Services"]:
    for it in s["items"]:
        if it["type"] == "reading":
            ref = reading["ReadingsRefs"][it["index"]]
        elif it["type"] == "non_scripture_reading":
            item = reading["NonScriptureReadings"][it["index"]]
        elif it["type"] == "psalm":                  # since 3.1.0
            psalm = reading["Psalms"][it["index"]]
        elif it["type"] == "office_gospel":
            gospel = reading["OfficeGospels"][it["index"]]
        # any other type: skip it (forward compatibility, below)
```

`items` holds only what the print says is read in that service. What belongs to the day
as a whole is elsewhere: its observances in `Observances`, and later facts about the date
in `Calendar`.

| Key | Value |
|---|---|
| `id`, `name` | the service: `night`, `morning`, `midday` (Ճաշու ժամ, the third, sixth and ninth hours said together, then the day's readings: the Liturgy's on a day with a Liturgy, the Book alone on the Lenten fast weekdays and the Friday of the Catechumens fast, none on that fast's Monday to Thursday (p463.081); not the Sixth Hour alone, [one id](docs/sources/tonatsooyts-reading-services.md#is-midday-the-sixth-hour)), `evening`, `lamplighting` (Ճրագալոյց), `prefeast`, or one of seven rites (`absolution_of_penitents`, `washing_of_feet`, `crucifixion`, `burial`, `elevation_of_the_cross`, `blessing_of_water`, `blessing_of_grapes`); `null` in the last group (below) |
| `hour` | the hour the book gathers the service at (counted from sunrise: 9 is about 3 pm), or `null` where it prints none |
| `items` | what the service reads, in printed order, `{type, index, part, basis, status, rules, lines}` |
| `items[].type` | which list `index` points into: `reading` (`ReadingsList` and `ReadingsRefs`), `non_scripture_reading` (`NonScriptureReadings`, [below](#nonscripturereadings-the-readings-that-are-not-scripture)) `psalm` (`Psalms`, [below](#psalms-the-psalms-sung-in-each-service); since 3.1.0) or `office_gospel` (`OfficeGospels`, [below](#officegospels-the-sunday-office-gospels)); types may grow, so skip an item whose `type` you do not know |
| `items[].index` | the item's place in that list |
| `items[].part` | `{id, name}` or `null`: `procession`, `blessing_of_the_fields` (Անդաստան), `requiem`, `dismissal` or `opening_of_the_doors` (Դռնբացէք, Palm Sunday's evening), where the book prints readings inside one |
| `items[].basis` | what sets the service: `rubric` (a service word or a stated gathering in the print), `reread` (a rubric that reads another service's readings again), or `office_items` and `default`, which are **our reading of the book, not a printed rubric** ([IR-13](docs/sources/inferred-rules.md#ir-13), [IR-14](docs/sources/inferred-rules.md#ir-14)): `office_items` where morning-office items, and no service word, come before a day's first readings (`morning`), `default` where a Liturgy's readings follow them with no rubric (`midday`); `inferred` where an inferred rule moves a reading out of the service its own row gives it ([IR-16](docs/sources/inferred-rules.md#ir-16), below) or gives a service to a reading no printed row gives the day ([IR-17](docs/sources/inferred-rules.md#ir-17), [IR-26](docs/sources/inferred-rules.md#ir-26), below), and on the Myrrhbearers' Gospel's `office_gospel` item ([IR-29](docs/sources/inferred-rules.md#ir-29) to [IR-31](docs/sources/inferred-rules.md#ir-31)). The Healing Gospel's item is `rubric`; where it gives way is [IR-32](docs/sources/inferred-rules.md#ir-32). `null` in the last group |
| `items[].status`, `items[].rules`, `items[].lines` | since 3.1.0: what the item rests on, the print's lines and the inferred rules ([below](#basis-what-each-reading-rests-on)); `null` in the last group |

- **One group per service, in the order the day first reaches it.** A service the day
  comes back to would be merged into its first group (no day does today). Where the
  Annunciation (Apr 7) falls on a movable day, the print orders the day: the day's offices,
  in the day's order, with the feast's readings in the day's morning office where the
  Canon of the Annunciation puts them (before the day's own on Palm Sunday and the great
  days, after them on Lazarus Saturday and Great Monday to Wednesday, before the day's
  Gospel in the Fifty Days; p487.009–036).
- **The Annunciation on Palm Sunday, Great Thursday, Great Friday, Great Saturday or
  Easter** ([IR-16](docs/sources/inferred-rules.md#ir-16), an inferred rule): the feast's
  readings are read once, at the start of the day's first office, and the feast's Midday
  repeat is dropped. The first office is the night on Palm Sunday (p471.041), Great
  Friday (p477.004), Great Saturday (p479.078) and Easter (p483.003), where the feast's
  readings carry `basis: "inferred"` and come before the night's own, and the morning on
  Great Thursday (p474.076–077). So Great Friday 2023-04-07 is night (the feast's seven, then
  the vigil's), morning, Crucifixion, Burial, with no Midday. `ReadingsList` and
  `ReadingsRefs` are unchanged.
- **The Annunciation in the Fifty Days**, the Sunday of the World Church included: the
  print gives Midday and evening to the Resurrection (p487.037–038), so the feast's Midday
  repeat is not read; its seven stay in the morning, before the day's Gospel.
- **A repeat is an index appearing again**, in another group or in the same one. The book
  has a service read another's readings again («Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն
  է», "psalm, book and gospel are the morning's"), or prints a reading twice where the
  source serves it once; `ReadingsList` and `ReadingsRefs` still list it once. Palm
  Sunday's evening reads John 12.12-23 twice: in the procession, and again at the Opening of
  the Doors. Where the source itself serves a citation twice (Great Friday's Jeremiah
  11.18-12.8 and Isaiah 52.13-53.12), those are two readings with two indexes.
- **Palm Sunday's John 12.44-50** ([IR-17](docs/sources/inferred-rules.md#ir-17), an
  inferred rule): the print gives the day no such reading (it prints it on the Wednesday
  after Second Palm Sunday, p499.056). The Ճաշոց reads it at the Opening of the Doors, at
  the end of the evening, where the print reads John 12.12-23 again (p473.072-074). The
  engine keeps the print's repeat and lists John 12.44-50 after it, in the same part, with
  `basis: "inferred"`.
- **Every reading is in `Services` at least once.** Readings no rubric gives a service go
  in a last group whose `id`, `name` and `hour` are `null`: none in 1924–2532 today. Today a
  day with no readings has `"Services": []` (a fact about today, not a promise: see forward
  compatibility below), and an install without
  `reading_services.json` serves every reading in that last group.
- `basis` says what sets the **service** only, and is a string whose values may grow:
  keep a default branch. Where a reading sits inside a part (the Andastan above all) is
  our reading of where the print's part begins and ends
  ([IR-15](docs/sources/inferred-rules.md#ir-15)). Since 3.1.0 its siblings `rules` and
  `lines` say which rules and which print lines the item rests on, in every facet, not
  only its service ([`Basis`](#basis-what-each-reading-rests-on)).
- **Language.** `name` (of groups and parts) is in `language`, as are `ReadingsList`,
  `Liturgical Day`, `Observances[].name`, `NonScriptureReadings[].name` and
  `ReadingsRefs[].alignment` (KJV/NKJV
  numbering under `en`, Nor Ejmiatsin's under `hy`). Ids, the item `type`, `index`, `hour`, `basis` and
  every other key of `ReadingsRefs` (spans, `citation`, `printed`, `correction`, `kind`,
  `mid_verse`) are the same in both languages, and so are the items' `status`, `rules`
  and `lines`.
  The ids are [`docs/sources/service-catalog.tsv`](docs/sources/service-catalog.tsv)'s.
- **Dates.** A reading is served on the date the Տօնացոյց gives its service, vigils
  included. A client that lists an eve's office under the feast it leads into (Catena's
  convention) moves only the eves to the next day: February 13's `evening`, which the print
  dates as the Presentation's eve (p462.056), and the `lamplighting` and `prefeast` groups
  (January 5 and Great Saturday). Every other `evening` is the day's own (Easter's,
  Pentecost's, …) and stays on its date. The mapping is in
  [`tonatsooyts-reading-services.md`](docs/sources/tonatsooyts-reading-services.md#mapping-to-clients).

##### Forward compatibility

3.x only adds. A client written against 3.0.0 keeps working if it follows these:

- `ReadingsList`, `ReadingsRefs` and the `Services` items of type `reading` hold **only
  lectionary readings**, each of one `ReadingsRefs[].kind`. Today's kinds are `old_testament`
  (the Book: Law, prophets, wisdom), `acts`, `epistle` and `gospel`; `ReadingsRefs[].kind`
  may grow (below), so skip a `ReadingsRefs[].kind` you do not know. A psalm, a Մեսեդի,
  an Alleluia verse, a canticle or prayer from scripture, or a hymn is never an entry, even when it is said whole or cited by chapter and verse: the
  Prayer of Jonah in the Great Thursday penitents' order (Jonah 2.3-10 in the print's
  numbers, p475.026–028) and the Magnificat («Մեծացուսցէ», Luke 1.46-55), one of the
  print's evening Մեսեդի (p458.053–054, p528.002), are not entries. Every item of type
  `reading` has an `index` into `ReadingsRefs`.
- **New types of item** (psalms, canticles, hymns, prayers, rubrics) come as **new `type`
  values in `Services[].items`**, in their printed place, with their content in a **new
  top-level list** the item's `index` points into. Never inside `ReadingsList` or
  `ReadingsRefs`. **Skip a `Services` item whose `type` you do not know.** The first is
  `non_scripture_reading`, into
  `NonScriptureReadings` ([below](#nonscripturereadings-the-readings-that-are-not-scripture)).
  The second, since 3.1.0, is `psalm`, into the top-level `Psalms`
  ([below](#psalms-the-psalms-sung-in-each-service)), and the third `office_gospel`, into
  `OfficeGospels` ([below](#officegospels-the-sunday-office-gospels)). An entry of a new list may have no
  Bible reference (a refrain, a hymn text that is not scripture). No response uses a
  reserved name today (`tests/test_reading_services.py`).
- **Facts about the date come in `Calendar`** (top level, reserved): whether the day is a
  fast day and which fast, and more later, as an object with snake_case keys (`null` when
  the day's observances are not identified). A fact about one observance comes as a new
  key in its `Observances` entry, never in `Calendar`.
- **A group may have no item of type `reading`, and new groups may appear** on a day,
  between today's. One does today: the Sons of Thunder's morning, which reads only a
  reading that is not scripture (below). Find a group by its `id`, never by its position, and do not read an
  empty `Services` as "no services".
- **Ids and enum values only grow** (service and part ids, `Services[].items[].type`,
  `ReadingsRefs[].kind`, `basis`, the items' `status`, `Basis[].kind`, `case`, `about`
  and `correction.how`, and
  `ReadingsRefs`' `mid_verse`, `alignment[].numbering` and `alignment[].fit`): treat an
  unknown one as unknown, not as an error.
- **Skip keys you do not know**, at every level.
- **`Version` follows semver**: a 3.x release only adds, and a change that breaks one of
  these promises is a new major version.

A multi-service day, Easter (2026-04-05; `ReadingsList` 0 is John 20.1-18, 1 Acts 1.1-8,
2 Mark 16.2-8, 9 Acts 1.15-26, 10 Luke 24.13-35; the psalms and the items' `status`, `rules`
and `lines` left out):

```json
"Services": [
  {"id": "morning", "name": "Morning Office", "hour": null,
   "items": [
     {"type": "reading", "index": 0, "part": null, "basis": "office_items"},
     {"type": "reading", "index": 1, "part": {"id": "procession", "name": "Procession"},
      "basis": "office_items"},
     …,
     {"type": "reading", "index": 8, "part": {"id": "requiem", "name": "Requiem"},
      "basis": "office_items"}]},
  {"id": "midday", "name": "Midday Office", "hour": null,
   "items": [
     {"type": "reading", "index": 9, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 2, "part": null, "basis": "rubric"}]},
  {"id": "evening", "name": "Evening Office", "hour": 10,
   "items": [
     {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 10, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 0, "part": {"id": "procession", "name": "Procession"},
      "basis": "rubric"},
     …,
     {"type": "reading", "index": 13, "part": {"id": "dismissal", "name": "Dismissal"},
      "basis": "rubric"}]}
]
```

Easter's morning is `basis: "office_items"`: the print does not say "morning" there. The register
behind `Services`, with the printed line of every rubric, is
[`docs/sources/reading-services.tsv`](docs/sources/reading-services.tsv); the schema, its
evidence and a mapping to clients' service names are in
[`docs/sources/tonatsooyts-reading-services.md`](docs/sources/tonatsooyts-reading-services.md).

#### `NonScriptureReadings`: the readings that are not scripture

The print appoints seven readings that are not scripture (#135): the «Կտակ» of Great
Friday, probably a homily; the Letter of St. Cyril of Jerusalem on the Appearance of the
Holy Cross; the Deaths of Zechariah and of Isaiah from the Յայսմաւուրք; two prophet readings the print
says are not in the Bible, "from Hosea" and "from Jeremiah"; and the repose of St. John on
the Sons of Thunder. They are never entries of `ReadingsList` or `ReadingsRefs`. The engine
serves each by reference only, never its text: the day's `NonScriptureReadings` lists
them, and an item of type `non_scripture_reading` in a `Services` group's `items`, at the place
the print reads it, points into it. `NonScriptureReadings` is `[]` on most days; each
reading falls on one day a year (609 days in 1924–2532, 27 in 2001–2027).

```json
"Services": [
  {"id": "midday", "name": "Midday Office", "hour": null,
   "items": [
     {"type": "reading", "index": 0, "part": null, "basis": "rubric"},
     {"type": "non_scripture_reading", "index": 0, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 1, "part": null, "basis": "rubric"}, …]}
],
"NonScriptureReadings": [
  {"id": "death_of_zechariah", "name": "Death of the Prophet Zechariah",
   "source": {"work": "haysmavurk", "date": "05-15"}}
]
```

| Key | Value |
|---|---|
| `NonScriptureReadings[].id` | `testament_of_great_friday`, `letter_of_cyril_to_constantius`, `death_of_zechariah`, `hosea_oak_of_shiloh`, `jeremiah_hides_the_ark`, `death_of_isaiah` or `repose_of_john_the_evangelist`; ids never change |
| `NonScriptureReadings[].name` | in `language`. Under `hy`, the print's own words (`Մահ Զաքարեայ`). Under `en`, their English, with "St." for a saint and "the Prophet X" for a prophet (`Death of the Prophet Zechariah`, `Letter of St. Cyril of Jerusalem`); the two prophet readings keep the print's labels, `From Hosea` and `From Jeremiah`. The print gives the repose of St. John only by its first words, so its English says what it is, `Repose of St. John the Evangelist` |
| `NonScriptureReadings[].source` | `{work, date}`: `work` is `haysmavurk` (the Յայսմաւուրք) or `chashots` (the Ճաշոց) and may grow; `date` is the Յայսմաւուրք's day (`"05-15"`), `null` for the Ճաշոց. The print names the work only for the Deaths and the two prophet readings; for the «Կտակ», the Letter of St. Cyril of Jerusalem and the repose of St. John, `chashots` says the Ճաշոց prints the text at that point (for the «Կտակ», an identification by position only) |

The item is `{type: "non_scripture_reading", index, part, basis}`: `index` its place in
`NonScriptureReadings`, `part` and `basis` as on a reading (the loop is under
[`Services`](#services-what-is-read-in-each-service)).

- **Its place in `items` is its place in the service.** Zechariah's Death is read after
  the Midday's first reading (Zechariah 3.7-4.9, p512.017–022), so it is the second item.
  The order of `items` is the printed order for every type, so a later type takes its
  place among them: on Easter+28 the print gives Psalm 96, then the Letter of St. Cyril of
  Jerusalem, then Galatians 6.14 (p492.039–042). Since 3.1.0 Psalm 96 is the first item, of
  type `psalm`, then the Letter, then Galatians.
- **The Sons of Thunder's `Services` is `morning`, then `midday`.** The morning holds one
  item, the repose of St. John: the day prints no morning scripture reading. It is the only
  group in 1924–2532 with no item of type `reading`, so find groups by `id`, and do not
  assume a group has one.
- Where each is read, the print's lines, and which identifications are inferences (the
  «Կտակ» as the Ճաշոց's homily, by position) are in
  [`tonatsooyts-reading-services.md`](docs/sources/tonatsooyts-reading-services.md#readings-the-print-appoints-that-are-not-scripture);
  the catalog is [`docs/sources/non-scripture-readings.tsv`](docs/sources/non-scripture-readings.tsv).

#### `OfficeGospels`: the Sunday office Gospels

Since 3.1.0 (#85, #128). The Sunday morning office reads two Gospels that are not the day's
lectionary readings, both printed in the Ժամագիրք (the Book of Hours, Jerusalem, 1915): the
**Myrrhbearers' Gospel**, the burial and resurrection of one of the four Evangelists, and
the **Healing Gospel**, after Psalm 112. They are never entries of `ReadingsList` or
`ReadingsRefs`. The day's `OfficeGospels` lists them, and items of type `office_gospel` in
the `morning` group point into it: the Myrrhbearers' Gospel first, the Healing Gospel last.
`OfficeGospels` is `[]` on every day but a Sunday.

```json
"Services": [
  {"id": "morning", "name": "Morning Office", "hour": null,
   "items": [
     {"type": "office_gospel", "index": 0, "part": null, "basis": "inferred"},
     {"type": "office_gospel", "index": 1, "part": null, "basis": "rubric"}]},
  {"id": "midday", …}
],
"OfficeGospels": [
  {"book": "Luke", "start_chapter": 23, "start_verse": 50, "end_chapter": 24,
   "end_verse": 12, "citation": "Luke 23.50-24.12", "printed": "Luke 23.50-24.12",
   "kind": "myrrhbearers", "ranges": […], "mid_verse": [], "alignment": […],
   "id": "myrrhbearers_luke", "extent": "whole", "source": "zhamagirk",
   "text_lines": ["p280.056-p281.053"]},
  {"book": "Luke", …, "citation": "Luke 9.37-44", "kind": "healing",
   "mid_verse": ["end"], "alignment": [{"usfm": "LUK", "start_chapter": 9,
   "start_verse": 37, "end_chapter": 9, "end_verse": 43, "numbering": "kjv",
   "fit": "exact"}], "id": "healing_luke", "extent": "whole", "source": "zhamagirk",
   "text_lines": ["p305.012-043"]}
]
```

| Key | Value |
|---|---|
| `book` … `alignment` | as in `ReadingsRefs`: the 1895's numbering, `ranges`, `mid_verse`, and `alignment` in the language's Bible (the KJV's under `en`, Nor Ejmiatsin's under `hy`). Read `alignment` to fetch the text |
| `kind` | `myrrhbearers` or `healing`; more later (the night office's Gospels). Not a `ReadingsRefs` kind |
| `id` | one of 15 (`myrrhbearers_john`, `myrrhbearers_mark_burial`, `healing_luke`, …); ids never change |
| `extent` | `whole`, `burial` (Lent) or `resurrection` (Easter to Pentecost) |
| `source` | the book the passage is printed in: `zhamagirk` (the Ժամագիրք), or `tonatsooyts` for the Bun Barekendan's Matthew 27.57-61, which only the Տօնացոյց prints |
| `text_lines` | where the 1915 PDF prints the passage, by line id (`p305.012-043`). The Ժամագիրք's ids come from a research OCR without a reviewed layout and may move by a line or two. The text is never served |

- **Which one.** One of each a Sunday, by the tone: `Mode.Number % 4` gives 1 John, 2 Luke,
  3 Mark, 0 Matthew. The Healing Gospels' tones are printed; the Myrrhbearers' Gospel's are
  inferred rule [IR-29](docs/sources/inferred-rules.md#ir-29), so its item is `basis:
  "inferred"`.
- **Its form.** In Lent, from the Bun Barekendan through Palm Sunday, the burial part only;
  from Easter through Pentecost, the resurrection part (Matthew's in full); otherwise the
  whole. The forms are printed, except Matthew's burial part
  ([IR-30](docs/sources/inferred-rules.md#ir-30)) and Pentecost's form
  ([IR-31](docs/sources/inferred-rules.md#ir-31)).
  Where the Տօնացոյց cites it, at Easter and on the Bun Barekendan, it is a reading already,
  and no `office_gospel` is added.
- **The Healing Gospel gives way** on the dominical feasts, as printed, and, by inferred rule
  [IR-32](docs/sources/inferred-rules.md#ir-32), to any morning Gospel the Տօնացոյց prints
  for the day and on the feasts of the Cross. Its item stays `basis: "rubric"`.
- 1924–2532: of 31,776 Sundays, 15,459 read both, 15,099 the Myrrhbearers' Gospel only, and
  1,218 (Easter and the Bun Barekendan) neither. Details, evidence and the Companion's
  different spans: [`tonatsooyts-reading-services.md`](docs/sources/tonatsooyts-reading-services.md#the-sunday-office-gospels);
  the register is [`docs/sources/office-gospels.tsv`](docs/sources/office-gospels.tsv).

**For bahk.** Nothing it persists changes: `ReadingsList` and `ReadingsRefs` are the same
on every day. A client that skips unknown item types sees no difference. To show the
Gospels, read `OfficeGospels` by the items' `index`, fetch the text by `alignment`, and do
not store them as `Reading` rows: they are the morning office's, not the day's lectionary
readings.

English book heads are the NKJV's (since 3.0.0): `Acts`, `Romans`, `1 Corinthians`,
`2 Corinthians`, `Galatians`, `Ephesians`, `Philippians`, `Colossians`,
`1 Thessalonians`, `2 Thessalonians`, `1 Timothy`, `2 Timothy`, `Titus`, `Hebrews`,
`James`, `1 Peter`, `2 Peter`, `1 John`, `2 John`, `3 John` and `Jude` replace the
source's longer heads (`Acts of the Apostles`, `St. Paul's Epistle to the Romans`,
`St. John's First Epistle General`, …). Every other head except `Wisdom`, `Baruch`,
`Judith`, `2 Maccabees` and `Azariah`, which the NKJV lacks and which keep their names,
already matched it. No reading is served with an `Azariah` head any more: the source's
Daniel/Azariah composite is the print's `"Daniel 3.1-90"` (above).
The rename covers `ReadingsList` and `ReadingsRefs`' `book`, `citation` and `printed`; the
table is `armenian_lectionary/book_names.py`.

#### `Psalms`: the psalms sung in each service

Since 3.1.0 the engine serves the psalms the Տօնացոյց cues in each service (issue #88): a
psalm verse (the Midday's «Քեզ վայել է», Psalm 64:2), a Մեսեդի, or a psalm sung whole (the
Eastertide Midday's three). Each is an item `{type: "psalm", index, part, basis}` in its
`Services` group, at the place the print sings it among the readings, and `index` points
into the top-level `Psalms`. `Psalms` is served on every day, `[]` when the day sings none.
Psalms are never entries of `ReadingsList` or `ReadingsRefs`, so a client that skips item
types it does not know serves 3.0.0's `Services` unchanged.

```json
"Services": [
  {"id": "midday", "name": "Midday Office", "hour": null,
   "items": [
     {"type": "psalm", "index": 0, "part": null, "basis": "rubric"},
     {"type": "reading", "index": 0, "part": null, "basis": "rubric"}, …]}
],
"Psalms": [
  {"book": "Psalms", "start_chapter": 64, "start_verse": 2, "end_chapter": 64,
   "end_verse": 2, "citation": "Psalms 64.2", "printed": "Psalms 64.2", "kind": "psalm",
   "ranges": [{"book": "Psalms", "start_chapter": 64, "start_verse": 2,
               "end_chapter": 64, "end_verse": 2}],
   "mid_verse": [],
   "alignment": [{"usfm": "PSA", "start_chapter": 65, "start_verse": 1, "end_chapter": 65,
                  "end_verse": 1, "numbering": "kjv", "fit": "exact"}],
   "extent": "verse", "cue": "սաղ. ԿԴ. Քեզ վայել է"}
]
```

| Key | Value |
|---|---|
| `book` … `mid_verse`, `alignment` | as in `ReadingsRefs` ([Versification](#versification-the-1895-base-the-print-and-the-alignment)): the spans in the 1895's numbering (the Septuagint's, a psalm's title counted as its first verse where the 1895 numbers it, so 64:2 is the KJV's 65:1), `printed` the verse the print cues, and `alignment` the ranges in the language's Bible: the KJV's under `en`, Nor Ejmiatsin's under `hy`. **Psalm 151 is in no English Bible**: under `en` its range is in the 1895's own numbering (`numbering: "grabar"`, `PSA 151:1-7`, fit `exact`), as the Song of Songs' chapter 9 is, so a client must not fetch it from the KJV. Under `hy`, Psalm 113:11 has no verse (`null`) in the copy of Nor Ejmiatsin the alignment is made from (bahk's): where its source starts the count again inside a chapter, the copy lost the restarted verses, the Septuagint's 9:22–39, 113:9–16 and 151:2–6, which the edition has. So the whole Psalms 9, 113 and 151 get its nearest ranges, with fit `approximate`. Where the Septuagint joins two psalms (9, 113) the KJV has two ranges |
| `kind` | `psalm` or `mesedi` (a Մեսեդի, the psalm verse sung before a reading or a Gospel); may grow. It replaces `ReadingsRefs`' book kind |
| `extent` | `verse` (one verse, or a verse and its pair, as cued), `part` (a stretch the print bounds) or `whole` (the psalm said whole) |
| `cue` | the print's cue, in Armenian in both languages: its number and first words. Not a translation, and not the psalm's text |

- **One entry per psalm cue; only a rubric's reread shares an index.** A rubric that reads
  another service's psalm again («Սաղմոս եւ գիրք առաւօտեանն է», "the psalm and Book are
  the morning's", p523.043–044) gives the Midday an item with the morning's `index` and
  `basis: "reread"`. A psalm the print cues again is a new entry: Ps 46:6 is three entries
  on 2026-05-15, and Ps 41 two in the Absolution of 2026-04-02.
- **Indexes follow the day's order**: the first psalm sung is 0, the next new one 1.
- `basis` is as on a reading: `rubric`, `reread`, `office_items` (IR-13), `default`
  (IR-14), and `inferred` where an inferred rule gives the psalm. Two do: in the
  Nativity fast the Midday's psalm on a Monday to Friday is the one the book prints for
  that weekday in the other week-long fasts ([IR-9](docs/sources/inferred-rules.md#ir-9)),
  and Great Thursday's Absolution opens with Ps 50:3, whose cue prints no number
  ([IR-28](docs/sources/inferred-rules.md#ir-28)): that entry's `printed`, `Psalms 50.3`,
  is the rule's number, not the print's.
- **Where a psalm is sung follows its cue**: before the reading the print gives after it,
  or after the service's last reading where none follows. A cue in a service that reads
  nothing that day is not served yet: there is no reading to place it by. 31 cues are so,
  29 Մեսեդի and 2 psalms; their ids are pinned in `tests/test_psalms.py` (`UNPLACED`).
- The register is [`docs/sources/psalm-cues.tsv`](docs/sources/psalm-cues.tsv) (one row
  per printed psalm, with the verse, the extent and how sure the reading of the OCR is),
  and where each is sung is in
  [`docs/sources/reading-services.tsv`](docs/sources/reading-services.tsv)'s psalm rows.
  The Ճաշոց (Jerusalem, 1967) settles an extent or a number only where the print is
  unclear, and is cited by line id only.

#### Versification: the 1895 base, the print and the alignment

Three numberings meet in a reading, and since 3.0.0 each entry of `ReadingsRefs` carries all
three.

**`citation` (and `ReadingsList`): the 1895 base.** A reading is served at the range of the
1895 Grabar Bible (the arak29 transcription) that holds the printed Տօնացոյց's words, in
every field and both languages. On most readings that is the print's own citation. Where
the print's incipit and explicit sit in other verses, the base is where they sit: the print's
John 16.1-5 is served as John 16.1-4, its 2 Timothy 4.8-22 as 4.9-22, and its Matthew
27.36-50 (the Sixth Sunday of Eastertide), whose incipit «Եւ հանեալ» opens 27:35, as
27.35-50. Where the words are
not one range of the 1895 (a cento, or a reading out of the 1895's order), the base is a
list, served as a citation of several pieces, one range each in `ranges`: Lamentations
3.22-56 is `"Lamentations 3.22-34, Lamentations 4.20, Lamentations 3.55-56"`, Malachi 4.5-7
and 4.4-6 are `"Malachi 4.5-6, Malachi 4.4"`. In 2001–2027 the base differs from the
print's citation for 30 citations on 886 days. The register, with the evidence for every row, is
[`docs/sources/print-alignment.tsv`](docs/sources/print-alignment.tsv) (`grabar` column).

**`citation`, `ranges` and the span are in the 1895's numbering, not the KJV's: fetch text
by `alignment`.** Fetched from a KJV-numbered Bible by `ranges`, Daniel 3.1-90 runs past
the KJV's Daniel 3:30 (the 1895's 3:24-90 is the KJV's Song of the Three Children), and
John 6.39-72, Luke 8.22-57 and Joel 3.9-22 run past the KJV's chapter end. For a citation of several pieces the top-level span is `ranges[0]` only
(Lamentations 3.22-34 for the Lamentations cento). A client that stores a reading as one
row per range should store the `alignment` ranges, not `ranges`: the KJV's from an `en`
response, Nor Ejmiatsin's from an `hy` one, skipping those whose `numbering` is `grabar`.
Rows made from `ranges` would fetch the 1895's verses from a modern Bible (Palm Sunday's
Song 1.1-4 is the KJV's 1:2-5) and include the Song's chapter 9, which neither Bible has.

**`printed`: the print's citation**, in the same form as `citation` (English NKJV heads, in
both languages): the citation the printed Տօնացոյց gives the reading on the day's proper.
Its misprints are read as meant, and where its number and its own words disagree, the
reading is the one decided in
[errata §4](docs/verification/tonatsooyts-errata.md#4-a-printed-number-its-own-words-disagree-with).
84 printed citations differ from sacredtradition.am's; they are listed with their printed
lines in [`docs/sources/print-serve.tsv`](docs/sources/print-serve.tsv). Where the print
does not cite the reading, it is the source's citation. One case departs from this: the
Holy Forefathers, where the print cites one Genesis reading at its outer bounds
(4.1-50.26, marked as excerpted) and one 1 Samuel reading (15.34-16.13, one run with no
such note). There the engine serves the Ճաշոց's excerpts
as twelve entries, and `printed` is each excerpt (`Genesis 4.1-8`, …, `1 Samuel 25.1`), not
the print's span (inferred rule [IR-21](docs/sources/inferred-rules.md#ir-21)); 1 Samuel
25.1 is the Ճաշոց's, inferred, not printed. The print
follows the Armenian Bible of its day, which is not the KJV's numbering and not any one
modern edition's.

**`mid_verse`: verses the reading starts or ends inside.** A citation names whole verses,
so a reading that starts or ends mid-verse is flagged instead: `"start"` (it begins inside
the first verse), `"end"` (it stops inside the last), `"inner"` (a piece of a list begins
or ends inside a verse). `[]` where none. 1 Samuel 3.21-4.18 starts with the last
sentence of 3:21, «Եւ հեղի ծերացեալ էր յոյժ»: `["start"]`. (`mid_verse` is about the
reading's own verses; `fit`, below, is about how a Bible's ranges hold them.)

**`alignment`: the ranges to fetch the text by**, in the numbering of the `language`'s
Bible: under `en` the KJV's (the NKJV has the same verse numbers; the Apocrypha as the KJV
with Apocrypha files them), under `hy` Nor Ejmiatsin's. It is a list, in reading order,
because a reading may need several ranges, even in different books:

| Key | Value |
|---|---|
| `usfm` | the range's book, as a USFM code (`MRK`, `WIS`; `ESG` for Greek Esther, `S3Y` for the Song of the Three Children). Every Bible API is addressed by these. |
| `start_chapter` … `end_verse` | the range |
| `numbering` | `kjv` (under `en`) or `ne` (under `hy`); `grabar` for verses that Bible does not have, kept in the 1895's numbers: the Song's chapter 9 (above). Fetch no text for a `grabar` range from that Bible. |
| `fit` | this range's own fit, relative to its `numbering`, and measured over **the words the print reads**, not the whole served base: Job 38.1-39.35's base counts the heading verse 38:1, but its fit is judged on the words from 38:2 on. `exact`: the range holds those words verse for verse (a mid-verse start or end fetches the whole verse); `partial`: that Bible lacks some of them, such as a Septuagint plus the KJV does not have; `approximate`: the closest range, not verse for verse. A `grabar` range (the Song's chapter 9) is `exact` against the 1895 Grabar; the KJV and Nor Ejmiatsin lack that text. The ranges of one reading may differ in fit (Daniel 3.1-90's two, below). |

```json
{"citation": "Daniel 3.1-90", "printed": "Daniel 3.1-90", "mid_verse": [],
 "alignment": [
   {"usfm": "DAN", "start_chapter": 3, "start_verse": 1, "end_chapter": 3, "end_verse": 23,
    "numbering": "kjv", "fit": "exact"},
   {"usfm": "S3Y", "start_chapter": 1, "start_verse": 1, "end_chapter": 1, "end_verse": 68,
    "numbering": "kjv", "fit": "approximate"}]}
```

Under `hy` the same entry aligns to one range, Nor Ejmiatsin's `DAN 3:1-90`, `exact`. Other examples: Wisdom 6.2-10 is KJV `WIS 6:1-9`; Mark 8.27-9.12 is KJV
`MRK 8:27-9:13`; Romans 13.11-14.25 is KJV `ROM 13:11-14:23` and `ROM 16:25-27` (the
doxology). `mid_verse` and `alignment` are `null` only on an install without
`data/print_alignment.json`; with it, every reading from 1924 to 2532 has both. The note
behind each row is kept in the register, not in the response.

#### `Basis`: what each reading rests on

Since 3.1.0 the response says, for each thing it serves, whether the printed Տօնացոյց says
so or the rest is ours: where the print's lines settle it, which inferred rule
([`inferred-rules.md`](docs/sources/inferred-rules.md)) it rests on where they do not, and
where the sources disagree. The facts live where they apply:

- **On each `Services` item**, of every `type`: `status`, `rules` and `lines`.
- **On each entry that carries `printed`** (`ReadingsRefs[i]`, `Psalms[i]`,
  `OfficeGospels[i]`): `correction`, right after `printed`, always present, `null` where the
  print's number is served as printed.
- **On the day**: the top-level `Basis` list, for what no item can carry: readings that are
  *not* read, fast marks, a printed statement with no item, a recorded conflict of the
  sources, and one entry for each inferred rule applied to the day, with its explanation.

| Item key | Value |
|---|---|
| `lines` | the print's lines the item rests on, as the registers write them (`p546.053-054`): its own line, the rubric that sets its service, its part's rubric, the heading of its day, and on a day the Second Volume lays down, its row, on the items of the canons the row names (February 13's eve of the Presentation, p462.050, which no row names, keeps its own lines). A repeat cites the line it reads again. An office Gospel cites its Ժամագիրք passage (`text_lines`), then the rubric or heading that sets its slot. A reading the print gives nowhere cites the line of the printed reading it is taken from (1 Samuel 25.1 for the Holy Forefathers cites p518.016-017, by [IR-21](docs/sources/inferred-rules.md#ir-21)); a reading kept on a day whose print does not give it cites its rubric and the day's heading only (Song of Solomon 3.1-4 for Nune and Mane, by [IR-33](docs/sources/inferred-rules.md#ir-33)) |
| `rules` | the inferred rules the item rests on, in any facet: that it is read today, its verses or number, its service or part. `[]` if none |
| `status` | `printed` (no rule), `inferred` (some rule, or a correction another book settles), `provisional` (a rule the register calls provisional, IR-10 today); the strongest claim of ours wins: `provisional`, then `inferred`, then `printed`. Under `see` (below), `calendar`: the see's Օրացոյց sets the reading, with `basis` `calendar`, `rules` `[]` and `lines` its page (`E2027:p22`) |

`correction` is `{how, status, as_printed, lines, ref}`: `how` is `misprint` (the print's
number is a slip, [errata](docs/verification/tonatsooyts-errata.md) §1, and the psalm
numbers P1–P12 of [`psalm-cues.tsv`](docs/sources/psalm-cues.tsv)) or `decided` (a number
its own words disagree with, errata §4); `as_printed` is the citation as printed;
`status` is `printed` where the print's own words settle the served number and `inferred`
where another book does (the Ճաշոց: printed Exodus 15.22-26, served 15.22-27, p458.010-011;
printed 1 Corinthians 1.1-6, served 1.1-9, p516.074-075), and then the item is
`inferred` too; `ref` is the repository path, with its anchor, that states it.

Each `Basis` entry names a **case**, a row of
[`docs/sources/basis-cases.tsv`](docs/sources/basis-cases.tsv), and its keys follow its
`kind`, which a client reads first:

| `kind` | What it is | Keys |
|---|---|---|
| `print` | a printed statement no item holds: a canon's «Եւ ապա զաւուր գիրքն կարդա» keeping the day's readings, an aliturgical day, the printed tier of a rule | `case`, `status` (`printed`), `about`, `ref` (the rule whose printed tier it is, or `null`), `observances`, `lines`, `text` |
| `rule` | a case of an inferred rule | `rule`, `case`, `status` (`inferred` or `provisional`), `about`, `observances`, `lines`, `omitted`, `text` |
| `conflict` | a section of [`unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md) that touches the day: an open question, or a decided one the sources split on | `case`, `about`, `ref` (the section), `lines`, `text`; no `status` |

- `about` says what the case decides: `readings`, `citation`, `services`, `fast` or
  `observances`.
- `observances` (the ids the entry concerns; on a fast mark, the fast the case marks or
  leaves unmarked, whether or not the day serves it) and `omitted` (citations a rule leaves
  unread on the day, such as IR-2's later canons, IR-12's weekday pair, the Healing Gospel IR-32
  withholds) appear only where they have something to say.
- `lines` start from the case's own and add the day's, such as the Second Volume row of
  the year's type.
- `text` is in `language` where the case has a text in it. **In 3.1.0 no case has its
  Armenian text yet**: under `hy` every entry serves the English `text` and adds
  `"text_language": "en"`. It never serves a machine translation. When a case gains its
  Armenian, its `hy` entries drop `text_language`.
- At most one case of a rule a day, so an item's `rules` join to `Basis` by `rule`.
  Entries come in a fixed order: `print`, `rule` by rule number, `conflict`.
- A day served from the print alone has `"Basis": []`: its items cite their lines. An
  install without `basis_cases.json` serves `"Basis": null`, and one without
  `reading_services.json` serves `null` item keys, so `[]` keeps its one meaning.
- IR-0 and IR-6 never appear: they extend and correct the Great Paschal table, which the
  engine does not read, so no served day rests on them.

Four pairs are easy to confuse:

- **`Basis` and an item's `basis`.** The day's `Basis` is this list; an item's `basis` is
  what sets its service (`rubric`, `office_items`, …), as before.
- **`Basis[].observances` and the day's `Observances`.** The entry's are the ids it
  concerns, and may name one the day does not serve (a fast the day leaves unmarked).
- **`Source` and an entry's `source`.** `Source` is the mechanism that served the list
  (below); `OfficeGospels[i].source` is the book that prints the passage.
- **`kind`** means four things: `Basis[].kind` (this table), `ReadingsRefs[].kind` (the
  reading's kind: `gospel`, …), `Psalms[].kind` (`psalm` or `mesedi`) and
  `OfficeGospels[].kind` (`myrrhbearers` or `healing`).

The Conception on a Thursday (2027-12-09): the feast is read alone (IR-18), and its Midday
reads the morning's four again (IR-26):

```json
"Services": [
  {"id": "morning", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.005", "p545.088", "p545.082"]}, …]},
  {"id": "midday", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "inferred", "status": "inferred",
     "rules": ["IR-26"], "lines": ["p546.005", "p546.017", "p545.082"]}, …]}],
"Basis": [
  {"kind": "rule", "rule": "IR-18", "case": "IR-18.dec9-saints-day", "status": "inferred",
   "about": "readings", "lines": ["p546.015-017", "p545.036", "p573.003-004"],
   "text": "December 9 falls on a saints' day, whose saint the Second Volume moves, so the canon's «the day's Book» adds no reading: the feast is read alone. Not printed: inferred rule IR-18."},
  {"kind": "rule", "rule": "IR-26", "case": "IR-26.midday-again", "status": "inferred",
   "about": "services", "lines": ["p487.005-006"],
   "text": "With no day's readings to give the Midday, the Midday reads the feast's morning readings again, as the Annunciation's canon does. Not printed: inferred rule IR-26."}]
```

`Source`, `Confidence` and `Note` keep their 3.0.0 meaning: they say which of the engine's
mechanisms served the list ([Gating](#gating-on-source--confidence)), and `Basis` says what
the list rests on. Their text is 3.0.0's but for the changes the 3.1.0
[CHANGELOG](CHANGELOG.md) lists. The design, its decisions and the alternatives are in
[`docs/sources/basis-design.md`](docs/sources/basis-design.md).

#### `see`: a see's calendar

A parish reads its see's yearly Օրացոյց, not the Տօնացոյց directly. With `see=etchmiadzin`
(since 3.1.0; `compute_armenian_lectionary(date, see="etchmiadzin")`) the day follows what
the Etchmiadzin Օրացոյց lists for it, where we hold an edition: its Liturgy readings, at
Midday, and its fast mark. Nothing else changes; observance names are not changed in
3.1.0. With no `see` the response is the default, byte for byte, and has no `See` key.

- **Which years.** The twelve editions with readings (2013–2016, 2019–2020, 2022–2027) are
  held; 2017 and 2018 are held for their fast marks only. For 2020 the see also published
  a **Տօնացանկ**, a list of every day's readings, weekdays included: it serves the 241 days
  the 2020 Օրացոյց prints no readings on (edition `etchmiadzin-2020-tonatsank`, lines
  `T2020:p14`), in 2020 and in the years projected from 2020; the Օրացոյց keeps its own 121
  days and every day's fast mark
  ([`tonatsank-etchmiadzin-2020.md`](docs/verification/tonatsank-etchmiadzin-2020.md)). Any other year is read from the
  held edition of its **year type** (Easter's date and leap year), the nearest one by year,
  a tie to the more recent: 131 more years of 1924–2532, so 143 years carry the see's
  readings. The other 464 years' types are in no held edition, and the day is served as
  the default with a `not-held` entry. The type, not the taregir, because the Օրացոյց
  follows the Gregorian calendar and the taregir the Julian.
- **Readings.** Only the calendar's Liturgy list is read: not a rite's readings (Great
  Thursday's and Great Friday's), nor the evening's, which some editions print in the same
  run. The see's list replaces the default's Midday readings, in its order; a psalm keeps
  its place by the reading slot it is sung at, and none is dropped. A reading the default
  reads at Midday and the see does not list is dropped (in `omitted`), unless the calendar
  prints a rubric beside its citations, which keeps it. Where the list is the whole day's
  readings of several offices in their order, the earlier offices' run ending with that
  office's last reading (Eastertide's morning Gospel, Liturgy and evening Gospels; Great
  Thursday's morning Gospel and Liturgy), only its Midday part is read, and the other
  offices stay the print's; a see's span for another office's reading there is not served
  (`unserved`). Otherwise a listed reading the default reads at a later office moves to
  Midday and leaves that office, and one an earlier office reads is read again (the same
  `index`, as a repeat: September 8's list of the feast's morning readings). No Midday is
  made of readings the day reads elsewhere (January 5, Holy Saturday). A reading no
  service reads any more leaves `ReadingsList` and `ReadingsRefs`; a reading the see reads
  in place of one of the default's takes that one's place in the list, and only a new one
  joins their end.
- **Misprints.** A citation the calendar misprints is served as the reading it means. In
  the held year it carries `correction` `{how: "calendar-misprint", status: "printed",
  as_printed, lines, ref}` (`as_printed` the calendar's citation, `lines` its page, `ref`
  the edition's section of [`oratsoyts-errata.md`](docs/verification/oratsoyts-errata.md),
  or for the Տօնացանկ its own file);
  a projected year has none, and does not list the misprint's class. Where the class
  record gives a misprint no meant reading, the day is served as the default (with the
  correction on its other misprints in the held year).
- **Fast marks.** Where the default marks a fast and the see does not (Lazarus Saturday in
  every edition, and 2013-02-14), the observance's `is_fast` is `false`. A fast the see
  marks where no observance of the day is one is not served (it waits for
  `Calendar.is_fast_day`).
- **`See`**, right after `Language`, echoes the parameter.
- **`Basis`** ends with one entry of `kind` `calendar` on every day under `see`: `{kind,
  see, edition, [year], page, status, changes, classes, [omitted], [unserved]}`. `edition`
  (`etchmiadzin-2027`) and `page` (the PDF page of the edition) name where the day was
  read; on a projected day `year` is the full date that edition printed. `status` is
  `overrides` (a held edition changed something), `projected` (read from another year's
  edition, changed or not), `agrees` (printed, nothing changed), `silent` (the edition
  prints no readings that day, and its fast mark changed nothing) or `not-held`. `changes`
  lists what changed: `readings` (the list), `services` (only where they are read: the
  see moves a later office's reading to Midday, or reads an earlier office's again),
  `fast`. `classes` names the register classes behind it (`practice`, `question`,
  `oratsoyts-misprint`, `tonatsooyts-misprint`); `omitted` the default's citations the see
  drops; `unserved` the see's spans for another office's readings in a whole day's list,
  left to the print. Where the see changed the readings, the rule cases that placed the dropped
  readings (IR-14, say) go with them; a psalm's (IR-9) stays.
- **`Source`** is `oratsoyts` on a day whose readings the see changed, with a `Note`
  naming the edition (the Օրացոյց, or the Տօնացանկ) and page and no `Confidence`.

`see=etchmiadzin`, 2027-01-01: the edition reads the Nativity fast's third day's set on its
Friday (`practice`), so the Midday serves Hebrews 12.5-17 and Luke 20.41-21.4 after
IR-9's psalm, and the calendar entry is `{"kind": "calendar", "see": "etchmiadzin",
"edition": "etchmiadzin-2027", "page": 22, "status": "overrides", "changes": ["readings"],
"classes": ["practice"], "omitted": ["Hebrews 13.10-16", "Luke 21.34-38"]}`. 2100-01-01,
of 2027's type, serves the same with `"status": "projected"` and `"year": "2027-01-01"`.

Over 1924–2532, `see=etchmiadzin` changes the readings on 1,327 days (123 in the held
years) and a fast mark on 165 (15), and drops 1,458 readings (136); 1,899 days' lists
(159) are whole days, read for their Midday part, with 7 spans unserved (1). Of these the
Տօնացանկ's days give 84 changed days (12), 35 drops (5), 203 whole days (29) and the 7
unserved spans (1). What it serves is the register
[`docs/sources/oratsoyts-serve.tsv`](docs/sources/oratsoyts-serve.tsv) (citations,
classes, fast marks, PDF pages and the class record's notes, brief quotes among them;
never the publisher's text). The design and its
decisions are in [`docs/sources/traditions-design.md`](docs/sources/traditions-design.md).
`antelias` (alias `cilicia`) and `constantinople` are refused until their data ships.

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
  persist instead of the display string. An id keeps meaning the same observance between
  major releases. Only a major release renames or merges one, and that release ships the
  old → new map, `armenian_lectionary/data/renamed_ids.json`: every redirect in
  `dev/build_observance_catalog._RETIRED_IDS`, each resolved to the current id (the
  CHANGELOG lists the 3.0.0 ones; ids that existed only in 1.3.0 are not covered, since
  1.3.0 served no ids):

  ```python
  import json
  from importlib.resources import files

  renamed = json.loads(files("armenian_lectionary").joinpath("data/renamed_ids.json").read_text())
  current = renamed.get(stored_id, stored_id)
  ```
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
Ascension — of the 384 ids served in 2001–2027 (the same 384 in 1924–2532), 283 are not
fasts but only 182 are commemorations; the other 101 are bare position labels, carried on
2,534 of the 9,861 days of 2001–2027 (57,179 of 222,434 in 1924–2532).

```python
>>> r = compute_armenian_lectionary(datetime.date(2026, 5, 3))
>>> r["Liturgical Day"]
'Fifth Sunday of Eastertide — Appearance of the Holy Cross'
>>> [o["name"] for o in r["Observances"] if o["is_comm"]]
['Appearance of the Holy Cross']
```

Both marks are **per-observance, not per-date**. `is_fast` does not answer "is this date a
fast day": the two differ on the 695 days of 2001–2027 where some of the day's observances
are fasts and some are not (on 614 of them one of the others is a commemoration), and
deciding the date needs feast/fast precedence rules this engine does not
implement. Likewise **5,082 of the 9,861 days of 2001–2027 carry no `is_comm` component at
all** — the weekly Wed/Fri fast alone is 1,334 — because those days commemorate nobody, so
an empty result there is a normal answer, not an error. A Holy Week day-name is a fast and
not a commemoration for the same reason: what the day commemorates is a separate component
beside it (`Great Friday — Remembrance of the Passion, …`).

Which days are marked a fast follows inferred rule
[IR-25](docs/sources/inferred-rules.md#ir-25): a named fast or Lent stands through any feast;
the festal seasons lift the weekly fast (it returns on the Wednesday and Friday after the
Ascension, `Forty Sixth day of Eastertide — Wednesday Fast`); and five feasts lift it on an
ordinary Wednesday or Friday (the Presentation, the Birth and Conception of the Mother of God,
the Exaltation's Wednesday and Friday). The deprecated `fast_day` id is never served.

## Use it in your project

The shortest safe path, with where each point is detailed:

1. **Pick the hosted API or the package.** The API serves any client over HTTPS and is
   rate-limited ([Endpoint](#endpoint)). The package, `pip install armenian-lectionary`,
   runs offline with no third-party dependencies
   ([Python package](#use-the-engine-offline-python-package)). Both give the same
   response, but for the package's `Season` key and the order of the keys.
2. **Pin the package's release**; the hosted API serves the latest. `Version` says which
   release served the response, and a 3.x release only adds
   ([forward compatibility](#forward-compatibility)).
3. **Show the readings by service**: loop over `Services` and its `items`, and skip an item
   `type` you do not know ([`Services`](#services-what-is-read-in-each-service)). For a flat
   list, `ReadingsList` and `ReadingsRefs` are the lectionary readings in order.
4. **Fetch the text by `alignment`**, not by `citation` or `ranges`, which are in the 1895
   Grabar Bible's numbering: the KJV's ranges under `en`, Nor Ejmiatsin's under `hy`. Skip a
   range whose `numbering` is `grabar`: that Bible does not have those verses
   ([Versification](#versification-the-1895-base-the-print-and-the-alignment)).
5. **Store `ObservanceIds`, not `Liturgical Day`.** Ids change only at a major release,
   whose package ships `data/renamed_ids.json` to map the old ones
   ([Observances](#observances-the-day-as-a-list-with-its-marks)).
6. **Gate on `Source` and `Confidence`**, and read the items' `status` and the day's
   `Basis` for what a reading rests on: the print, or an inferred rule
   ([Gating](#gating-on-source--confidence), [`Basis`](#basis-what-each-reading-rests-on)).
7. **`is_fast` marks an observance, not the date**: `any(o["is_fast"] for o in
   Observances)` is not "today is a fast day"
   ([the two marks](#the-two-marks-and-why-they-are-independent)).
8. **Skip keys and enum values you do not know**, at every level.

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
print(reading["ReadingsList"])     # ['John 20.1-18', 'Acts 1.1-8', ...]
print(reading["ReadingsRefs"][0])  # {'book': 'John', 'start_chapter': 20, 'start_verse': 1,
                                    #  'end_chapter': 20, 'end_verse': 18, 'citation': 'John 20.1-18',
                                    #  'printed': 'John 20.1-18', 'kind': 'gospel',
                                    #  'ranges': [{'book': 'John', ...}], 'mid_verse': [],
                                    #  'alignment': [{'usfm': 'JHN', ..., 'numbering': 'kjv',
                                    #                 'fit': 'exact'}]}
for s in reading["Services"]:      # morning, midday, evening
    for it in s["items"]:
        if it["type"] == "reading":    # skip a type you do not know
            ref = reading["ReadingsRefs"][it["index"]]
            print(s["name"], it["part"] and it["part"]["name"], ref["citation"])
print(reading["ObservanceIds"])    # ['resurrection_of_our_lord'] -- stable across renames
print(reading["Version"])          # '3.1.0', the same as armenian_lectionary.__version__

# Armenian: pass language="hy" (default "en"). ReadingsList and the names are in Armenian;
# in ReadingsRefs only `alignment` changes (Nor Ejmiatsin's numbering), and in Services only
# the service and part names change.
hy = armenian_lectionary.compute_armenian_lectionary(datetime.date(2026, 4, 5), language="hy")
print(hy["Liturgical Day"])        # ՅԱՐՈՒԹԻՒՆ ՏԵԱՌՆ ՄԵՐՈՅ ՅԻՍՈՒՍԻ ՔՐԻՍՏՈՍԻ (Զատիկ)
print(hy["ReadingsList"][0])       # Աւետարան ըստ Յովհաննէսի 20.1-18
```

The distribution name is **`armenian-lectionary`**; the import name is
**`armenian_lectionary`**. The public API is intentionally small —
`compute_armenian_lectionary(date, language="en", see=None)` and
`calculate_gregorian_easter(year)`, plus the date-only
`calculate_liturgical_mode(date)` helper, which returns a `Mode`-shaped record with the
canonical Armenian `Tone` and integer `Number`, the `MIN_YEAR` / `MAX_YEAR` bounds of
the supported range, and the accepted values of `language` and `see`, `SUPPORTED_LANGUAGES`
and `SUPPORTED_SEES`.
(Internal calendar helpers and constants remain importable from
`armenian_lectionary.engine` if you need them.)

### Command line

The package installs an `armenian-lectionary` console script that prints the
readings as JSON in native Armenian script:

```bash
armenian-lectionary                # today
armenian-lectionary 2026-04-05     # any date
armenian-lectionary 2026-04-05 --language hy   # names in Armenian (-l, --lang)
python -m armenian_lectionary.cli 2026-04-05   # equivalent
```

It has no `see` option: call `compute_armenian_lectionary(date, see="etchmiadzin")` for a
see's calendar.

### Gating on `Source` / `Confidence`

`compute_armenian_lectionary(date)` returns a `dict` and never makes a network call. It
raises `ValueError` for an unsupported `language` or `see`, or for a date before **1924**
(`MIN_YEAR`; both ends are exported and overridable via `LECTIONARY_MIN_YEAR` /
`LECTIONARY_MAX_YEAR`, and `REFERENCE_MIN_YEAR`–`REFERENCE_MAX_YEAR`, 2001–2027, name the
years checked day by day).
`calculate_liturgical_mode(date)` is unrestricted: it is pure arithmetic on the paschal
cycle and correct for any date.

Because the output blends tiers of differing certainty, **gate on the `Source` field** (and
`Confidence` where present) rather than assuming every result is authoritative. `Source`
names the mechanism that served the list, not the evidence for it: for what each reading
rests on, read [`Basis`](#basis-what-each-reading-rests-on) (since 3.1.0).

- `validated-table` / `validated-composite` — the table distilled from sacredtradition.am,
  kept only where every year agreed; it matches the site on every one of the 9,496 checked
  days except the registered corrections to the print.
- `second-volume-cycle` — the row the Տօնացոյց Second Volume prints for the date in this
  year type (movable saints, transfers and joined days).
- `first-volume-cohort`, `first-volume-canon`, `first-volume-composite`,
  `first-volume-continua` — a First Volume canon or rubric applied to the day: the pre-Lent
  saints, the Annunciation, the eve of the Presentation, the weeks borrowed from the
  pattern after the Theophany octave.
- `generative-composite` — two observances on one day, combined by an inferred rule.
- `algorithmic-estimate` — no readings; not served on any day from 1924 to 2532.
- `oratsoyts` — a see's Օրացոյց set the day's readings; only under the opt-in `see`
  parameter (since 3.1.0, [`see`](#see-a-sees-calendar)), so no client that does not ask
  for a see meets it. Its `Note` names the edition and page, and it has no `Confidence`.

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
| `armenian_lectionary/engine.py` | Offline engine: calendar coordinates, the tier ladder and table lookup, and the response. Public entry: `compute_armenian_lectionary`. |
| `armenian_lectionary/cli.py` | `armenian-lectionary` console entry point. |
| `armenian_lectionary/observance_catalog.py`, `observance_name.py` | The observance catalog (ids, names, marks) and a day's name as an ordered list of observances. |
| `armenian_lectionary/print_citations.py` | The print's citations served in place of the source's (`printed`). |
| `armenian_lectionary/alignment.py` | The 1895 bases served in `ReadingsList` and `citation`, `mid_verse`, and the KJV and Nor Ejmiatsin ranges in `alignment`. |
| `armenian_lectionary/reading_services.py` | Which service and part each reading is read in (`Services`). |
| `armenian_lectionary/non_scripture_readings.py` | The readings the print appoints that are not scripture, and where they are read (`NonScriptureReadings`, and their items in `Services[].items`). |
| `armenian_lectionary/psalm_cues.py` | The psalms the print cues in each service (`Psalms`, and their items in `Services[].items`). |
| `armenian_lectionary/office_gospels.py` | The Sunday morning office's Myrrhbearers' and Healing Gospels (`OfficeGospels`). |
| `armenian_lectionary/basis.py` | The cases `Basis` can name, and the Second Volume rows it cites. |
| `armenian_lectionary/book_names.py` | The NKJV's English book heads, applied at output. |
| `armenian_lectionary/sees.py` | The `see` parameter: which held Օրացոյց edition a date is read from, and what it lists (`data/see_overrides.json`). |
| `armenian_lectionary/data/` | The shipped data, all in the wheel: `lectionary_data.json` (the validated table), `second_volume_cycles.json`, `saint_readings.json` and `saint_schedule.json` (the Second Volume's saints), `observance_catalog.json` and `observance_readings_index.json`, `renamed_ids.json` (the old → new id map), `book_names_hy.json`, and the projections of the registers in `docs/sources/`: `print_citations.json`, `print_alignment.json`, `reading_services.json`, `service_catalog.json`, `non_scripture_readings.json`, `psalm_cues.json`, `office_gospels.json`, `basis_cases.json`, `see_overrides.json` (the see register `oratsoyts-serve.tsv`). |
| `app.py` | Flask app (`/readings`, `/health`, `/`); imports the package. |
| `Dockerfile` | Container image for Cloud Run (`pip install .` + gunicorn). |
| `dev/` | **Dev-only** tooling: table and catalog builds, audits, the source-correction registries. Not used at runtime; not shipped in the package. |
| `dev/print_pass/` | **Dev-only** tooling for the print pass: reads the Տօնացոյց's transcription (kept outside the repository) and writes and checks the registers `print-citations.tsv`, `print-serve.tsv`, `print-alignment.tsv`, `reading-services.tsv` and `psalm-cues.tsv`, and their JSON projections, and projects `non-scripture-readings.tsv`, `office-gospels.tsv` and `basis-cases.tsv`. |
| `docs/sources/` | The registers and the records behind them, with line ids into the print: inferred rules, unresolved conflicts, the print-pass TSVs. |
| `docs/verification/` | Every discrepancy found between the sources, source by source ([its index](docs/verification/README.md)). |
| `docs/README.md` | The index of the docs: every record and register, with its columns. |
| `docs/observance-names-<year>.tsv` | What every day of 2026 and 2027 is called, in English and Armenian, and by which ids. |
| `reports/` | Working reports from building the table from the 2001–2026 reference cache. |
| `tests/` | The `unittest` suite; `tests/data/` holds the verse counts it checks the alignment against without the witnesses, and the response digests `test_basis` holds. |
| `.github/` | CI, the PyPI release on a `v*` tag, and the correction issue template. |

### Rebuilding the shipped data (dev)

The shipped data is rebuilt from the committed registers, never from the network. The
sacredtradition.am cache in `dev/reference_data/` is the maintainer's, git-ignored and not
rebuilt: do not fetch the site. Without the cache, the tests that need it skip.

```bash
python dev/build_table.py                        # rebuild & validate -> armenian_lectionary/data/lectionary_data.json (needs the cache)
python dev/compare_app.py                        # runtime accuracy report (needs the cache)
```

The order of a full rebuild, and of each register's redraft, is in [`CLAUDE.md`](CLAUDE.md).

## Reporting a correction or another reading

Open an issue with the
[correction template](https://github.com/andylitalo/armenian-lectionary/issues/new?template=correction.md).
A different reading of the print is as welcome as an error: where the sources or readers
disagree, the question is recorded in
[`unresolved-conflicts.md`](docs/sources/unresolved-conflicts.md) even when what is served
does not change. Say what the engine serves (the date, and the reading or name) and what
you think it should serve. The evidence that helps, the strongest first:

- **the Տօնացոյց's page and line**, as the line ids used here (`p518.016`: page 518, line
  16), or the printed page and the words. A line id's page is the scanned PDF's page of
  the Jerusalem 1915 printing, not the number printed on the page (printed = scan − 4
  there, but for two leaves bound out of order), and other printings from the same plates
  number pages differently (#89; [`scan-pages.md`](docs/sources/scan-pages.md));
- **an Օրացոյց**: its publisher (Etchmiadzin, Antelias, Constantinople, …), its year and the
  day's entry;
- a **Ճաշոց** page, another service book, or a link to a source.

Name the register row you question, if there is one (`print-serve.tsv`,
`print-alignment.tsv`, `reading-services.tsv`, or an inferred rule's number).

## Contributing

- **The 1915 Տօնացոյց governs.** Other sources clarify it only where it is unclear or
  mistyped, and never contradict it. The recorded exception, where another source is
  followed against a clear print, is [IR-20](docs/sources/inferred-rules.md#ir-20),
  Palm Sunday's Midday Song reading served as the Ճաշոց's excerpts ([IR-19](docs/sources/inferred-rules.md#ir-19),
  the Conception read alone on a Wednesday, was withdrawn on 2026-12-27). Where the print is
  unclear or mistyped, the Ճաշոց's reading is served by IR-20 and
  [IR-21](docs/sources/inferred-rules.md#ir-21) and for three readings in
  [errata §4](docs/verification/tonatsooyts-errata.md#4-a-printed-number-its-own-words-disagree-with).
  A rule the print does not state is an inferred rule,
  registered in [`docs/sources/inferred-rules.md`](docs/sources/inferred-rules.md) before
  anything is built on it, and never presented as printed.
- **The registers are the edit points**, in `docs/sources/`: `print-serve.tsv` (which
  citation is served), `print-alignment.tsv` (the 1895 base and the alignment),
  `reading-services.tsv` and `service-catalog.tsv` (the services),
  `second_volume_laydown.tsv` (the Second Volume's saints), `inferred-rules.md` and
  `unresolved-conflicts.md`; feast names in `dev/observance_name_review.tsv`. The JSON in
  `armenian_lectionary/data/` is their projection: regenerate it, never edit it by hand.
- **Tests:** `python -m unittest discover -s tests -t .`. The suite runs without the
  reference cache, the book text and the Bible witnesses; the tests that need them skip.
  Point `GRABAR_BOOKWIDE` at grabar-ocr's `book.bookwide.txt`, and `NE_BIBLE_DIR` and the
  other variables in `dev/print_pass/align_witness.py` at the witnesses, to run them too.
- **Checks:** each register has a `--check` that fails if it or its projection is stale:

  ```bash
  python -m dev.print_pass --check              # print-citations.tsv (needs the book text)
  python -m dev.print_pass.serve --check        # print_citations.json
  python -m dev.print_pass.services --check     # reading_services.json, service_catalog.json
  python -m dev.print_pass.services --check-draft   # reading-services.tsv (needs the book text)
  python -m dev.print_pass.align --check        # print-alignment.tsv (needs the witnesses)
  python -m dev.print_pass.align_project --check    # print_alignment.json
  ```
- [`CLAUDE.md`](CLAUDE.md) holds the working rules: the layout in detail, the tier ladder,
  the observance ids, the rebuild orders.

## Data provenance & attribution

The readings in `lectionary_data.json` were **distilled and cross-year validated** from
sacredtradition.am and checked against the printed Տօնացոյց (Tōnatsooyts; Jerusalem, 1915),
the authoritative source.

The sources, and how each is used, are set out under
[How the readings are derived](#how-the-readings-are-derived).

**Discrepancy policy.** Where any source differs from the printed Տօնացոյց, the engine
follows the print, its citations included: the print's citation is served as `printed`, and
`ReadingsList` and `citation` give the range of the 1895 Grabar Bible that holds the print's
words ([`docs/sources/print-serve.tsv`](docs/sources/print-serve.tsv);
[Versification](#versification-the-1895-base-the-print-and-the-alignment)). An official Օրացոյց or the Ճաշոց clarifies the print only where it is
unclear or mistyped. Each reading that differs from sacredtradition.am is registered in
[`dev/source_corrections.py`](dev/source_corrections.py); every difference, source by
source, is summarized under
[Where the engine differs from each source](#where-the-engine-differs-from-each-source).
Verse-numbering differences on the same pericope are recorded and left as they are.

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
