# Design: choosing a see's calendar and the source books (draft)

Status: **draft for the maintainer's decisions** (section 9), 2026-12-27. Nothing here is
built. The counts are from the engine at `release/3.0.0` (a7b292f), swept over 1924–2532,
and from `dev/verify_oratsoyts.py` on the nineteen editions of
[`../verification/oratsoyts.md`](../verification/oratsoyts.md).

## 1. The problem

The package serves the 1915 Jerusalem Տօնացոյց, read with the inferred rules the maintainer
has adopted ([`inferred-rules.md`](inferred-rules.md)). A parish does not read the Տօնացոյց
directly. It reads its see's yearly Օրացոյց, and the sees differ from the print and from one
another. Nineteen editions differ from the engine on 630 of their 4,024 printed days
(`oratsoyts.md` §2), and Etchmiadzin differs from itself on December 9 on a Wednesday
(`oratsoyts.md` §9.5). The aim, after the Armenian Liturgical Companion, is to publish what
each authority prints as faithfully as we can, add as little of our own as we can, and say
less where the authority is silent. So a caller should be able to name a see and get, in
every year whose Օրացոյց we hold, exactly that Օրացոյց's Liturgy readings, with the
overridden days marked. A caller should also be able, later, to choose which printing of
the books the base follows. The default stays as it is.

## 2. The parameters

### The name: `see`

The four hierarchical sees of the Armenian Apostolic Church are two catholicosates, Holy
Etchmiadzin (the Catholicosate of All Armenians) and the Great House of Cilicia (seated at
Antelias), and two patriarchates, Jerusalem (St. James) and Constantinople (Istanbul). The
two patriarchates are under Etchmiadzin's spiritual authority. This is general knowledge,
not checked against a source in this repository.

| See | Publishes an Օրացոյց | What we hold with readings |
|---|---|---|
| Etchmiadzin | yearly, «Պաշտօնական Օրացոյց»; Liturgy days only (118–134 a year) | 2013–2016, 2019, 2020, 2022–2027 (2017 and 2018 cite no readings; 2021 not found) |
| Cilicia (Antelias) | yearly; almost every day (359–362) | 2020–2025; 2026 is in frgarabed/calendar (section 6); 1967 cites none on the pages read |
| Constantinople | yearly; almost every day (356) | 2021; 1829 and 1836 held, not compared |
| Jerusalem | not known to us | none. Jerusalem keeps the Julian calendar (general knowledge), so its dates are not the engine's |

Recommended: **`see`**, with values named by the seat: `etchmiadzin`, `antelias` (alias
`cilicia`), `constantinople`; `jerusalem` reserved.

- It is the exact word for both catholicosates and both patriarchates. `catholicosate` and
  `patriarchate` each name only half of them.
- `jurisdiction` covers dioceses too, which follow their see's calendar, and it reads as a
  legal term.
- `tradition` suggests a separate rite or a body of teaching. The four sees share one rite and
  one Տօնացոյց, and differ in their calendars' editorial practice. It would also blur the
  difference between a see and a book (below).
- The value names who published the calendar, and that is what the response cites.

The seat names match the repository's usage (Antelias, not Cilicia, throughout
`oratsoyts.md`). Do not name the default `jerusalem`. It follows a Jerusalem printing, but not
the Jerusalem see's calendar.

### Two axes

| Axis | Parameter | Values | Default | Ships |
|---|---|---|---|---|
| Whose calendar overrides the Liturgy | `see` | `etchmiadzin`, `antelias`, `constantinople` | none: the print | 3.1.0 (section 8) |
| Which books the base reads | `books` | `tonatsoyts-1915` today; later another printing, or `chashots-1967` (the Ճաշոց governs the Liturgy where the two books conflict) | `tonatsoyts-1915` | reserved: documented, not accepted until a second value exists |

The two compose. The base is computed from `books`. Then, in a year the see's Օրացոյց is
held, the see's Liturgy list replaces the base's Midday readings. `language` is orthogonal.
The calendar's readings are named and aligned like any other reading. For the composition to
hold, the see register stores the see's Liturgy list itself, not its difference from today's
base. The difference is computed at build time against whichever base is served.

Engine: `compute_armenian_lectionary(date, language="en", see=None)`. API:
`/readings?date=2026-12-09&see=etchmiadzin`. An unknown value returns HTTP 400, as `language`
does. The response echoes the parameter as `See` (null by default), as it echoes `Language`.

Two other axes are related and separate, and out of scope here. One is **versification**:
which Bible text and numbering a reading is served in (the 1895 base, KJV, Nor Ejmiatsin
today; other Grabar and modern Armenian texts later). The other is **calendar reckoning**:
Julian dates, which a Jerusalem value would need.

### A year with no Օրացոյց we hold

| Option | What it serves | Fidelity |
|---|---|---|
| (a) the default, and say so | the print; the day is marked `not-held` | faithful: claims nothing the see did not print |
| (b) the see's consistent practice | `practice` rows that recur in every held edition of the see's current text (Etchmiadzin 2016–2027, Antelias 2020–2026), marked `projected` | a prediction, not the see's print |
| (c) refuse | HTTP 400 | faithful but unusable |

Recommended: **(a) now.** Option (b) needs its own decision later. If adopted, it would cover
only stable `practice` rows, never `question` rows or misprints, and never present the result
as printed. Two cases show why: December 9 on a Wednesday (Etchmiadzin 2015 and 2020 against
2026) and the Barekendan Sundays both fail "consistent" (`oratsoyts.md` §9.5). An edition
that is held but prints no readings for the day is `silent`, served as (a). That covers
Etchmiadzin's non-Liturgy days, and all of 2017 and 2018.

## 3. What "match exactly" means

An Օրացոյց prints the Liturgy's readings («Ճշ. ընթ.») and nothing else, so it can only
govern the `midday` group. On a printed day under `see`, the Midday group is the see's
list, in the see's order. Every other service is the print's.

| Case | Count (19 editions) | Serve | Mark |
|---|---:|---|---|
| `practice`: the see's own reading | 201 items | the see's reading | `calendar` |
| `question`: the print does not settle it | 28 items | the see's reading. Example: Etchmiadzin 2026-12-09 reads the Wednesday's pair, where the default has IR-19 | `calendar` |
| `oratsoyts-misprint`: wrong book or chapter, broken punctuation, another day's readings | 162 items | what the see means, where its other years or the words show it; otherwise the default for the day. Never the slip. This is how the print's own misprints are treated (`tonatsooyts-errata.md`) | `calendar-misprint`, with the printed citation |
| `tonatsooyts-misprint`: the see copies the print's misprint | 48 items (17 in Constantinople 2021) | the correction the engine serves | `calendar-misprint` |
| `numbering`: the same words under another number | 345 items | the engine's citation; not an override | the see's form is recorded, nothing changes |
| An uncited rubric (Constantinople 2021's four rubric-only Middays, Etchmiadzin's uncited morning Book and Gospel, the uncited Myrrhbearers' Gospel) | 1 classed, plus uncited mentions | never turned into a citation. Where it points to readings the day already serves («the morning's»), that reading is `reread` at Midday; otherwise the default | the rubric is recorded by reference |
| The calendar's Liturgy leaves out a reading the default serves at Midday (Etchmiadzin's September 8 in the Holy Cross fast: the feast's four alone) | estimated 323 readings on the days below | not served. Listed as `omitted` | `calendar` |
| The calendar lists at the Liturgy a reading the default serves in another office, or lists them in another order (most are Eastertide days, where the calendar lists the morning's Gospel among the Liturgy's) | estimated 476 days | the reading's index is repeated in the Midday group. A repeat never adds a `ReadingsList` entry (the `Services` rule) | `calendar` |
| Readings of the other offices (night, morning, evening, the rites) | every day | the print's, unchanged: the calendar is silent | unchanged |
| Observance names, `is_fast`, `is_comm`, PR #16's `Calendar` | — | unchanged in 3.1.0. IR-25 already follows Etchmiadzin's fast marks, and #16 defines `Calendar` from Etchmiadzin's Օրացոյց. A per-see name register is later work | — |

Estimated size, from the engine and the checker (a dev sweep, not a register; misprints
corrected, numbering equated, as recommended above):

| Editions | Printed days | Unchanged | Services only | Readings change | Misprint day, default served |
|---|---:|---:|---:|---:|---:|
| Etchmiadzin (12) | 1,503 | 1,167 | 178 | 120 | 38 |
| Antelias 2020–2025 | 2,165 | 1,698 | 287 | 127 | 53 |
| Constantinople 2021 | 356 | 325 | 11 | 13 | 7 |
| **All nineteen** | **4,024** | **3,190** | **476** | **260** | **98** |

Every dropped reading is a decision, because a calendar can leave a reading out by slip.
So each drop needs a row in the register (section 7). Section 7 of `oratsoyts.md` calls the
Midday groups that no calendar prints "not classed" (198 groups across seventeen editions).
Classing them is the main data work.

## 4. Provenance in the response

Fit the existing fields. Add one top-level echo, one `basis` value and one kind of `Basis`
entry.

- **`See`**: the parameter, or null.
- **`Services[].items[].basis: "calendar"`**: the see's Օրացոյց sets this reading at the
  Liturgy. `basis` values may grow, and clients keep a default branch (README, Services).
  Items of the other offices keep their basis (`rubric`, `office_items`, and so on). The
  reserved item key `lines` (#81) carries the citation. Use the source-prefixed ids of
  grabar-ocr Phase 13 (`J1915:p458.003`; a bare `p458.003` stays the 1915 print's), extended
  to calendar pages, for example `E2026:p182`. One key then cites print lines, Ճաշոց lines
  (`ch` prefix) and calendar pages.
- **`Basis`** (#81, planned for 3.1.0 as an addition) gets one entry of `kind: "calendar"` on
  every day under `see`:
  `{kind, see, edition, page, status, classes, omitted}`. `status` is `overrides`, `agrees`,
  `silent` or `not-held`. `classes` lists the register classes behind an override.
  `omitted` lists the default's citations the see does not read. This is the Companion's "Why
  this …", per item and per day.
- **`Source` / `Confidence` / `Note`**: on an `overrides` day, `Source: "oratsoyts"` and a
  `Note` naming the edition and page. Otherwise unchanged. Leaving `Source:
  "generative-composite"` and `Confidence: "inferred-rule"` (IR-19) on a day whose readings
  now come from Etchmiadzin 2026 would be false provenance. That is the rule against
  presenting an inferred rule as printed, applied the other way.

Example, `see=etchmiadzin`, 2026-12-09. Today the engine serves the feast's four at the
morning office by IR-19. Etchmiadzin 2026 reads the feast in the morning (uncited) and cites
the Wednesday's pair at the Liturgy (`oratsoyts.md` §9.4):

```json
"See": "etchmiadzin",
"ReadingsList": ["Song of Solomon 6.3-8", "Malachi 3.1-2", "Galatians 3.24-29",
                 "Luke 1.39-56", "2 Thessalonians 2.1-16", "Luke 14.25-27"],
"Services": [
  {"id": "morning", "items": [{"type": "reading", "index": 0, "basis": "rubric"}, "… 1-3"]},
  {"id": "midday", "items": [
    {"type": "reading", "index": 4, "basis": "calendar", "lines": ["E2026:p182"]},
    {"type": "reading", "index": 5, "basis": "calendar", "lines": ["E2026:p182"]}]}],
"Source": "oratsoyts",
"Basis": [{"kind": "calendar", "see": "etchmiadzin", "edition": "etchmiadzin-2026",
           "page": 182, "status": "overrides", "classes": ["question"], "omitted": []}]
```

The page is the one `oratsoyts.md` §9.4 cites. The register would fix whether pages are
printed or PDF pages.

## 5. The default, and saying less

Today a day that rests on an adopted inferred rule says so in two places. One is
`Confidence: "inferred-rule"`, with the rule in `Note`: 1,173 days in 1924–2532, 49 in
2001–2027. The other is a `Services` basis that is our reading of the book: `office_items`
(IR-13), 33,478 items on 11,554 days; `default` (IR-14), 6,442 items on 2,612 days;
`inferred` (IR-16, IR-17), 1,078 items on 659 days. Together, 15,927 of 222,434 days (7.2%)
carry a mark, and 703 of 9,861 days in 2001–2027. Several rules carry no mark at all: IR-2
(the joined days; option (b) alone would change 2,989), IR-12 (356 days), IR-18 (521),
IR-20 and IR-21 (609 each), IR-22 (2,433) and IR-25 (fast marks).

A "printed only" mode is not well defined, for these reasons:

- **The additive rules could be dropped.** IR-4 (11 days), IR-5 (23), IR-7 (30), IR-10 (58),
  IR-11 (24), IR-23 (126) and IR-24 (609) are 881 days. Withdrawing IR-19 would restore the
  print's rubric, the Wednesday's pair, on 88 days.
- **The choice rules leave nothing behind.** IR-0, IR-1 (24 flagged days), IR-2, IR-3 (180)
  and IR-22 each choose between printed sets. The print does not say which set, and dropping
  the rule serves no reading at all. That is not "less".
- **The service rules** (IR-13 to IR-17) place readings. Without them, a reading has no
  service.

Recommended: **no print-only mode in 3.1.0.** Instead, mark per item. #81's `Basis` names
the rule on every day it governs, including the days with no mark today, and the reserved
`rule` key does the same on `Services` items. A client can then show or hide inferred items
itself, as the Companion does. If a mode is wanted later, `rules=printed` would drop only
the additive rules and IR-19, and keep the choice and service rules with their marks.

## 6. Other source books

**What we hold.**

- The Տօնացոյց: only the fourth Jerusalem printing, 1915, of Simeon of Yerevan's arrangement
  (grabar-ocr `docs/backlog/edition_date.md`). Known other printings: Etchmiadzin 1774–75 (the
  first), Constantinople 1785, St Petersburg 1786 (not verified), and Jerusalem 1868 (a scan
  is on the Internet Archive). The 1915 colophon counts four Jerusalem printings, which are
  not all identified. We hold none of them.
- The Ճաշոց: only Jerusalem 1967 (`resources/Ճաշոց Գիրք.pdf`; grabar-ocr book `chashots`,
  live in the labeler). Its machine draft is private and cited by line id only. It has been
  read by hand only on the pages in [`../verification/chashots.md`](../verification/chashots.md),
  which found four differences from the print. IR-17, IR-19, IR-20 and IR-21 already rest
  partly on it. No other Ճաշոց edition is held.

**What it would take.**

- Another Տօնացոյց printing goes through grabar-ocr's pipeline once more: a scan, Phase 9's
  layout review, OCR and review (Phases 11–12), and Phase 13's collation by unit
  (source-prefixed line ids). Then the print pass per printing: citations, serve, alignment
  and services. That is the 3.0.0 print pass again, for each printing.
- `books=chashots-1967` needs the Ճաշոց's human-reviewed text and a full collation of its
  Liturgy readings against `print-citations.tsv`. The Ճաշոց covers the Liturgy and a few
  evenings. Like a calendar, it would govern the Midday group, and the Տօնացոյց would still
  set the calendar and the other offices. Both default books are Jerusalem printings: the
  1967 Ճաշոց was printed by order of Patriarch Yeghishe.

Recommended: **reserve `books` now, and ship a value only once its source is digitized and
collated.** The likely first value is `chashots-1967`, after the labeler's review.

**frgarabed/calendar** (read 2026-12-27; created 2026-12-24, last pushed 2026-12-26).

- **What it is.** A collection of PDFs with an Org-mode index and a contributing guide. It
  holds no structured data: no per-day citations, no text, no parser. It has **no licence
  file**, so its contents carry no grant. The PDFs are the publishers' in any case. Its stated
  purpose is back-testing models of the Church's books. It names this project, and it lists
  Jerusalem and Athens as wanted because "each … operate on slightly different calendars".
- **What it holds.** Etchmiadzin 2013–2027 except 2021. Antelias 2020–2026. Constantinople
  1829, 1836 and 2021. Antelias 1967. Venice 1793, which is the Mekhitarists of San Lazzaro, an
  Armenian Catholic congregation and not a see of this Church. And two feast lists
  («Տօնացանկ»): Etchmiadzin 2020 and Antelias 2021.
- **Overlap with our holdings.** By SHA-256, 21 of its PDFs are byte-identical to the
  maintainer's copies. Antelias 2023 and 2025 differ as files, but extract to identical
  text. Its Constantinople 1836 is another scan (76 pages against our 79).
- **What is new to us:**
  - **Antelias 2026.** It extracts and parses cleanly: 360 printed days, 261 exact, 44 within,
    9 in another order, and 46 that disagree, not yet classed.
  - **The Etchmiadzin 2020 Տօնացանկ.** It cites readings in about 1,150 places, weekdays
    included. It could fill the weekdays the Օրացոյց leaves out (`oratsoyts.md` §7). It is
    laid out differently, and the checker does not parse it yet.
  - The Antelias 2021 Տօնացանկ and Venice 1793 cite no readings in their text layers.
- **What it does not add.** No Jerusalem calendar, no Etchmiadzin 2021, and no year before
  2013 with readings.

## 7. Data and build

- **Register.** `docs/sources/oratsoyts-serve.tsv`, beside `print-serve.tsv`. One row per
  (edition, date, Liturgy item) on every day that changes the response: `edition` (`E26`),
  `date`, `page`, `cited` (the see's citation as read: book, chapter, verse), `serve` (the
  served citation), `index_of` (when the see lists a reading the default already serves),
  `class`, `note`. Plus a list of the dates each edition prints, from which `agrees` and
  `silent` are derived.
- **Build.** The register is drafted by `dev/oratsoyts_serve.py --draft` from the maintainer's
  texts and `oratsoyts-classes.tsv`, which stays the record of decisions. It is reviewed by
  diff and projected to `armenian_lectionary/data/see_overrides.json`, with `--check` to catch
  a stale projection. The overlay is a post-pass after `_services` and before
  `_serve_print_alignment`. It is not a tier, so the tier ladder is untouched. It is keyed on
  date and on the print's citations, as the other registers are.
- **Work first.**
  - Class every drop (the 198 Midday groups).
  - Have `dev/oratsoyts_pdf.py` emit page markers, which it does not today.
  - Add alignment rows for the see-only spans (about 70 distinct). Without them those
    readings serve with `alignment: null`.
- **Licensing.** Ship only facts: per (edition, date), the cited references, the class,
  edition id, page and the PDF's SHA-256 (as PR #16 locks its witnesses). Ship them only for
  days that change the response, plus the printed-date lists. Never ship the PDFs or their
  text, the calendars' day names, hymn names, rubric wording or notes, and do not
  redistribute frgarabed/calendar's copies. The documentation keeps quoting no more than a
  brief citation, as it does now. A full year's transcribed citations would be a compilation,
  and is not needed to serve. This is not legal advice: the maintainer decides.
- **Size, estimated.** Fewer than 2,000 register rows (260 changed-reading days and 476
  services-only days in the nineteen editions), and a projection on the order of 100 KB.
- **Tests.**
  - With `see` omitted, every day is unchanged: the existing suite, and a full sweep against
    3.0.x.
  - For every held edition and printed day, the Midday group equals the see's list after the
    class mapping. CI checks this from the committed register. Where the texts are present,
    the register is re-drafted byte for byte, as `test_print_pass` does.
  - A year not held serves the default, with `not-held`. A day the edition does not print is
    `silent`.
  - Every override row has a class and a page.
  - The projection is current (`--check`).
  - `language` changes nothing but names.
  - `ReadingsRefs` keeps one entry per `ReadingsList` entry, and every `Services` index is
    valid.
  - The API returns 400 on an unknown see and accepts the alias `cilicia`.

## 8. Phasing

- **3.1.0, with #81's `Basis`:** `see=etchmiadzin` for its twelve editions with readings,
  Liturgy only, held years only. Bahk (Fast & Pray) wants this: its reviewer follows
  Etchmiadzin, and 2026 and 2027 are held. `antelias` and `constantinople` follow from the
  same build. They ship in 3.1.0 if their drops are reviewed in time, otherwise in 3.1.x.
- **3.1.x:** Antelias 2026 (classing its 46 days), and the Etchmiadzin 2020 Տօնացանկ for
  weekdays (a parser).
- **Later:** projected practice for years not held, if decided (section 2). Per-see names and
  fast marks. `books` values as sources are digitized. `see=jerusalem` waits for a Jerusalem
  calendar and for Julian reckoning.

## 9. Decisions for the maintainer

1. **The parameter's name.** `tradition`, `see`, `patriarchate`, `catholicosate` or
   `jurisdiction`. Recommended: `see`, with seat values `etchmiadzin`, `antelias` (alias
   `cilicia`), `constantinople`, and `jerusalem` reserved.
2. **One axis or two.** (a) One `tradition` with composite values. (b) `see` (whose calendar)
   and `books` (which printing; reserved). Recommended: (b), with `books` documented but not
   accepted until a second value exists.
3. **Years with no held Օրացոյց.** (a) The default, marked `not-held`. (b) The see's stable
   practice, marked `projected`. (c) HTTP 400. Recommended: (a) now, and decide (b)
   separately later.
4. **Misprints.** For the see's own slips and for copied Տօնացոյց misprints: (a) serve what
   is meant, flagged `calendar-misprint`; (b) serve as printed. Recommended: (a).
5. **Readings the see does not print at the Liturgy.** (a) Drop them from Midday and list
   them in `omitted` ("match exactly"). (b) Keep them beside the see's. Recommended: (a). Each
   drop is reviewed in the register.
6. **Order and placement at Midday.** (a) Follow the see's list and order, repeating an index
   already read in an earlier office. (b) Change readings only. Recommended: (a).
7. **Uncited rubrics.** Never turn one into a citation. Serve it as `reread` only where it
   names readings the day already serves. Recommended: as stated.
8. **Names, fast marks and `Calendar` under `see`.** (a) Unchanged in 3.1.0. (b) Per-see now.
   Recommended: (a).
9. **`Source` on an overridden day.** (a) A new value, `oratsoyts`, with a `Note` naming
   edition and page. (b) Unchanged, with `Basis` only. Recommended: (a).
10. **The provenance shape.** A `See` echo, `basis: "calendar"`, the reserved `lines` key with
    source-prefixed ids (`E2026:p182`), and a `Basis` entry of `kind: "calendar"`.
    Recommended: as stated, landing with #81.
11. **Saying less.** (a) No print-only mode; mark every inferred item per item through #81.
    (b) Add `rules=printed`, which drops the additive rules (881 days) and IR-19 (88 days).
    Recommended: (a) now.
12. **What 3.1.0 ships.** (a) `etchmiadzin` only. (b) All three sees. Recommended: build for
    all three, and ship `etchmiadzin` first if reviewing the drops is the bottleneck.
13. **What to commit and ship.** Citations, classes, pages and hashes, for changed days only,
    plus printed-date lists. No text. Recommended: as stated.
14. **The new frgarabed/calendar editions.** Take in Antelias 2026 and the Etchmiadzin 2020
    Տօնացանկ: check and class them, cite where the copy came from, and do not redistribute
    them. Recommended: yes, in 3.1.x.
