# Design: choosing a see's calendar and the source books

Status: **design, decided in part** (section 9): the maintainer's decisions of 2026-12-27
are stated as decided; the questions left open are listed apart. Nothing here is built.
The counts are from the engine at `release/3.0.0` (a7b292f), swept over 1924–2532, and from
`dev/verify_oratsoyts.py` on the nineteen editions of
[`../verification/oratsoyts.md`](../verification/oratsoyts.md), with Antelias 2026 given
apart. They were taken before inferred rule IR-19 is withdrawn in 3.0.0 (another PR,
`feat/ir19-withdraw-midday-repeat`); where that changes a count, the text says so.

## 1. The problem

The package serves the 1915 Jerusalem Տօնացոյց, read with the inferred rules the maintainer
has adopted ([`inferred-rules.md`](inferred-rules.md)). A parish does not read the Տօնացոյց
directly. It reads its see's yearly Օրացոյց, and the sees differ from the print and from one
another. Nineteen editions differ from the engine on 630 of their 4,024 printed days
(`oratsoyts.md` §2), and Etchmiadzin differs from itself on December 9 on a Wednesday
(2015 and 2020 against 2026, `oratsoyts.md` §9.5). The aim, after the Armenian Liturgical
Companion, is to publish what each authority prints as faithfully as we can, add as little
of our own as we can, and say less where the authority is silent. So a caller names a see
and gets, in every year whose Օրացոյց we hold, what that Օրացոյց lists for the day, with
what it changed marked. A caller may later also choose which printing of the books the base
follows. With no see, the response is our convention, as today.

## 2. The parameters

### The name: `see` (decided)

The four hierarchical sees of the Armenian Apostolic Church are two catholicosates, Holy
Etchmiadzin (the Catholicosate of All Armenians) and the Great House of Cilicia (seated at
Antelias), and two patriarchates, Jerusalem (St. James) and Constantinople (Istanbul). The
two patriarchates are under Etchmiadzin's spiritual authority. This is general knowledge,
not checked against a source in this repository.

| See | Publishes an Օրացոյց | What we hold with readings |
|---|---|---|
| Etchmiadzin | yearly, «Պաշտօնական Օրացոյց»; readings on Liturgy days only (118–134 a year) | 2013–2016, 2019, 2020, 2022–2027 (2017 and 2018 cite no readings; 2021 not found) |
| Cilicia (Antelias) | yearly; readings almost every day (359–362) | 2020–2025, and 2026, which is being added to the 3.0.0 comparison as the twentieth edition in another PR (section 6); 1967 cites none on the pages read |
| Constantinople | yearly; almost every day (356) | 2021; 1829 and 1836 held, not compared |
| Jerusalem | not known to us | none. Jerusalem keeps the Julian calendar (general knowledge), so its dates are not the engine's |

The parameter is **`see`**, with values named by the seat: `etchmiadzin`, `antelias` (alias
`cilicia`), `constantinople`; `jerusalem` reserved. It is the one word for both
catholicosates and both patriarchates; `jurisdiction` would take in dioceses, which follow
their see's calendar, and `tradition` suggests a separate rite, where the four sees share
one rite and one Տօնացոյց. The value names who published the calendar, which is what the
response cites. The default is not called `jerusalem`: it follows a Jerusalem printing, not
the Jerusalem see's calendar.

Engine: `compute_armenian_lectionary(date, language="en", see=None)`. API:
`/readings?date=2027-01-01&see=etchmiadzin`. An unknown value returns HTTP 400, as `language`
does. The response echoes the parameter as `See` (null by default), as it echoes `Language`.

### A second axis: `books` (open)

Which printing the base reads: `tonatsoyts-1915` today; later another printing, or
`chashots-1967` (the Ճաշոց governs the Liturgy where the two books conflict). Proposed:
documented and reserved, accepted only once a second value is digitized (section 6). The two
compose: the base is computed from `books`, and in a year the see's Օրացոյց is held the
see's listing replaces the base's where it speaks. For that to hold, the see register stores
what the see lists, not its difference from today's base; the difference is computed at
build time. `language` is orthogonal.

Two related axes are separate and out of scope: **versification** (which Bible text and
numbering a reading is served in: the 1895 base, KJV and Nor Ejmiatsin today, other Grabar
and modern Armenian texts later) and **calendar reckoning** (the Julian dates a Jerusalem
value would need).

### A year with no Օրացոյց we hold (decided)

The default is served, and the response tells the client so: the day's `Basis` entry has
status `not-held` (section 4). A held edition that prints nothing for the day (Etchmiadzin's
non-Liturgy days, and all of 2017 and 2018 for readings) is `silent` for what it does not
print, and the default is served there. No see's practice is projected into a year we do not
hold.

### No see (decided)

With no `see`, the response is our convention: the 1915 Տօնացոյց with the adopted inferred
rules, marked as today. There is no printed-only mode (section 5).

## 3. What a see changes (decided)

Under `see`, in a held year, **the day follows everything the see's Օրացոյց lists for it**:
its Liturgy readings, its fast mark, and its observances where they differ in substance.
Where the calendar is silent, the default stands.

### Readings

An Օրացոյց prints the Liturgy's readings («Ճշ. ընթ.») and nothing else, so it governs the
`midday` group. Every other office (night, morning, evening, the rites) stays the print's.

| Case | Count (19 editions) | Serve |
|---|---:|---|
| `practice`: the see's own reading | 201 items | the see's reading. Example: Etchmiadzin 2027-01-01 (section 4) |
| `question`: the print does not settle it | 28 items | the see's reading. Example: the second canon's Gospel on the joined days of Antelias 2020 and 2024 (IR-2, #136) |
| `numbering`: the same words under another number | 345 items | the engine's citation; not an override |
| `oratsoyts-misprint`, `tonatsooyts-misprint` | 162 and 48 items | open (section 9): proposed, what is meant, flagged |
| A reading the see's list leaves out | 290 readings, clear (below) | dropped, by the rule below |
| A reading the see lists at the Liturgy that the default reads in another office, or the see's other order (mostly Eastertide, where the calendar lists the morning's Gospel among the Liturgy's) | 483 days | the see's list; how the Midday group shows it is open (section 9) |
| An uncited rubric | — | never turned into a citation, and it drops nothing |

**The drop rule.** A reading the default serves at Midday is dropped where it is clear that
that see's Օրացոյց for that year drops it: the day cites its readings, and the reading is not
among them. Where the day is silent, or prints only an uncited rubric, nothing is dropped.
The rule is applied as built; there is no review of each drop. A reading also read in another
office stays there. In the sweep, a day is not clear where a rubric is printed beside the
citations, or where a citation is a misprint with no counterpart among the default's (it may
stand for the reading in question):

| See | Readings dropped, clear (days) | Not clear: misprint day (days) | Not clear: rubric beside (days) |
|---|---:|---:|---:|
| Etchmiadzin (12 editions) | 137 (62) | 48 (23) | 24 (6) |
| Antelias 2020–2025 | 134 (40) | 44 (37) | 0 |
| Constantinople 2021 | 19 (8) | 9 (6) | 5 (2) |
| **All nineteen** | **290 (110)** | **101 (66)** | **29 (8)** |
| Antelias 2026 | 15 (3) | 8 (6) | 0 |

Of the about 323 drops the first draft estimated on days without an unresolved misprint,
290 are clear and 29 sit beside a rubric (the rest of the difference is counting). The 101 on
misprint days are not dropped unless the misprint is resolved (section 9). The withdrawal of
IR-19 adds three clear days (Etchmiadzin 2015-12-09 and 2020-12-09 and Antelias 2020-12-09,
which read the feast alone: two readings each) and removes Etchmiadzin 2026-12-09, which then
agrees with the default.

### Fast marks

The see's «Պահք» (or a fast named in the day's heading, «… պահոց», not a Barekendan)
governs `is_fast` on that date. Counted over every day of each edition, not only the days
with readings. A dev detector reads the day's heading; the dates below were read by
class, not one by one, so the build checks each:

| See | Days | See marks a fast, default does not | Default marks a fast, see does not |
|---|---:|---:|---:|
| Etchmiadzin (14 editions, 2013–2020, 2022–2027) | 5,113 | 0 | 15: Lazarus Saturday in every edition (the maintainer's mark, recorded against Etchmiadzin in `CLAUDE.md`), and 2013-02-14 |
| Antelias 2020–2025 | 2,192 | 41: the Assumption octave's Wednesday and Friday (2022–2025), the Exaltation's Wednesday and Friday, some Saturdays (the Seventh day of Pentecost, St. Sargis, the apostles at the end of August), the Sundays of Advent around January 1, and February 14, 2020 | 22: Lazarus Saturday, Great Saturday, saints' days in the Varag fast week (2020–2023), 2025-12-08 |
| Constantinople 2021 | 365 | 7: as Antelias, and Palm Sunday and 2021-12-09 | 2: the Sixth Sunday of Lent, 2021-12-14 |
| Antelias 2026 | 365 | 8 | 2 |

So `see=etchmiadzin` changes a fast mark on about one day a year. Antelias and
Constantinople change 8 to 14 a year, where their marks differ from IR-25's tiers 2 and 3
(IR-25 follows Etchmiadzin).

### Observance names

Names change only where the calendar's name differs **in substance**: a different
observance or saint. Our selected names for saints and feasts are kept, and a spelling or
wording variant is not a difference. The comparison goes through our ids, not text:

1. Resolve the calendar's heading to catalog ids. Match each component against every
   Armenian form the catalog knows for an id (`approved_hy`, `source_hy`, and the folds in
   `dev/observance_names.py`), so a variant reaches the same id.
2. Compare the set of commemorated ids the see keeps that day (`is_comm`) with the
   default's. Position labels («Ե. օր …», the Sunday counts) follow the readings and are not
   compared.
3. Where the sets differ, serve the see's observances under our names: an id the see keeps
   and we do not is added, and one we keep and it does not is dropped. `Observances`,
   `ObservanceIds` and `Liturgical Day` change together, since one is the projection of
   another.
4. A component that resolves to no id is a candidate new observance, not served until it has
   a catalog row (open, section 9). The Genocide martyrs of April 24 are the known case where
   the print predates the feast (`oratsoyts.md` §8.8).

The count of days whose observances differ comes with the matcher; it was not swept for this
doc.

### Size

Estimated per printed day (misprints taken as meant, numbering equated, drops by the rule
above):

| Editions | Printed days | Unchanged | Readings change | Services only | Misprint day, default served |
|---|---:|---:|---:|---:|---:|
| Etchmiadzin (12) | 1,503 | 1,167 | 114 | 184 | 38 |
| Antelias 2020–2025 | 2,165 | 1,698 | 127 | 287 | 53 |
| Constantinople 2021 | 356 | 325 | 12 | 12 | 7 |
| **All nineteen** | **4,024** | **3,190** | **253** | **483** | **98** |
| Antelias 2026 (its practice not yet classed) | 360 | 292 | 7 | 50 | 11 |

Fast marks (above) add their days, mostly outside these printed days for Etchmiadzin.

## 4. Provenance in the response

Fit the existing fields. Add one top-level echo, one `basis` value and one kind of `Basis`
entry. The shape is proposed and open (section 9).

- **`See`**: the parameter, or null.
- **`Services[].items[].basis: "calendar"`**: the see's Օրացոյց sets this reading at the
  Liturgy. `basis` values may grow, and clients keep a default branch (README, Services).
  The reserved item key `lines` (#81) carries the citation in grabar-ocr Phase 13's
  source-prefixed ids (`J1915:p458.003`; a bare `p458.003` stays the 1915 print's), extended
  to calendar pages (`E2027:p22`), so one key cites print lines, Ճաշոց lines (`ch`) and
  calendar pages.
- **`Basis`** (#81, planned for 3.1.0 as an addition) gets one entry of `kind: "calendar"` on
  every day under `see`: `{kind, see, edition, page, status, changes, classes, omitted}`.
  `status` is `overrides`, `agrees`, `silent` or `not-held`; `changes` lists what the see
  changed (`readings`, `services`, `fast`, `observances`); `classes` the register classes
  behind it; `omitted` the default's citations the see drops.
- **`Source` / `Note`**: on a day whose readings the see changed, `Source: "oratsoyts"` and
  a `Note` naming the edition and page, so the day does not claim a tier that no longer
  served it.

Example, `see=etchmiadzin`, 2027-01-01, a Friday and the third day of the Nativity fast.
The default serves the Friday's set, Hebrews 13.10-16 and Luke 21.34-38 (p549.059–064,
IR-22, at Midday by IR-14). Etchmiadzin 2027 cites the third day's set (p549.047–052), as
Etchmiadzin 2016-01-01 does: `practice` in `oratsoyts-classes.tsv`, cross-edition column
E27 (`oratsoyts.md` §9.2). Both mark the day a fast.

```json
"See": "etchmiadzin",
"ReadingsList": ["Hebrews 12.5-17", "Luke 20.41-21.4"],
"Services": [
  {"id": "midday", "items": [
    {"type": "reading", "index": 0, "basis": "calendar", "lines": ["E2027:p22"]},
    {"type": "reading", "index": 1, "basis": "calendar", "lines": ["E2027:p22"]}]}],
"Source": "oratsoyts",
"Basis": [{"kind": "calendar", "see": "etchmiadzin", "edition": "etchmiadzin-2027",
           "page": 22, "status": "overrides", "changes": ["readings"],
           "classes": ["practice"], "omitted": ["Hebrews 13.10-16", "Luke 21.34-38"]}]
```

The page is the PDF page of the maintainer's copy (22 of 272). Without `see` the day is
unchanged.

## 5. The default, and saying less (decided: no printed-only mode)

With no `see`, the response is our convention and its inferred rules. There is no mode
that serves only what is printed. The reasons stand: the choice rules (IR-0, IR-1, IR-2,
IR-3, IR-22) pick between printed sets the print does not choose between, so dropping them
leaves no reading at all, and the service rules (IR-13 to IR-17) place readings that would
otherwise have no service.

Saying less is done by marking, per item. #81's `Basis` names the rule on every day it
governs, and the reserved `rule` key does the same on `Services` items. Today, before IR-19's
withdrawal, 1,173 days in 1924–2532 carry `Confidence: "inferred-rule"` (49 in 2001–2027;
IR-19's 88 leave with it), and `Services` marks 33,478 items `office_items` (IR-13), 6,442
`default` (IR-14) and 1,078 `inferred` (IR-16, IR-17): 15,927 of 222,434 days (7.2%) carry
some mark. Several rules carry none yet: IR-2 (the joined days), IR-12 (356 days), IR-18
(521), IR-20 and IR-21 (609 each), IR-22 (2,433) and IR-25 (fast marks). #81 closes that gap.

## 6. Other source books

**What we hold.**

- The Տօնացոյց: only the fourth Jerusalem printing, 1915, of Simeon of Yerevan's arrangement
  (grabar-ocr `docs/backlog/edition_date.md`). Known other printings: Etchmiadzin 1774–75 (the
  first), Constantinople 1785, St Petersburg 1786 (not verified), Jerusalem 1868 (a scan is on
  the Internet Archive), and the other Jerusalem printings the 1915 colophon counts, not all
  identified. We hold none of them.
- The Ճաշոց: only Jerusalem 1967 (`resources/Ճաշոց Գիրք.pdf`; grabar-ocr book `chashots`,
  live in the labeler). Its machine draft is private and cited by line id only. It has been
  read by hand only on the pages in [`../verification/chashots.md`](../verification/chashots.md)
  (four differences from the print; IR-17, IR-20 and IR-21 rest partly on it). No other Ճաշոց
  edition is held.

**What it would take.** Another Տօնացոյց printing is grabar-ocr's pipeline again (scan,
Phase 9 layout review, Phases 11–12 OCR and review, Phase 13 collation by unit with
source-prefixed line ids), then the print pass per printing (citations, serve, alignment,
services). `books=chashots-1967` needs the Ճաշոց's human-reviewed text and a full collation
of its Liturgy readings against `print-citations.tsv`. Like a calendar it would govern the
Midday group, with the Տօնացոյց still setting the calendar and the other offices. Both
default books are Jerusalem printings: the 1967 Ճաշոց was printed by order of Patriarch
Yeghishe. Proposed: reserve `books`, and ship a value only once its source is digitized and
collated.

**frgarabed/calendar** (read 2026-12-27; created 2026-12-24, last pushed 2026-12-26).

- **What it is.** PDFs with an Org-mode index and a contributing guide. No structured data:
  no per-day citations, no text, no parser. **No licence file**, so its contents carry no
  grant, and the PDFs are the publishers' in any case. Its stated purpose is back-testing
  models of the Church's books. It names this project, and lists Jerusalem and Athens as
  wanted because "each … operate on slightly different calendars".
- **What it holds.** Etchmiadzin 2013–2027 except 2021; Antelias 2020–2026; Constantinople
  1829, 1836 and 2021; Antelias 1967; Venice 1793 (the Mekhitarists of San Lazzaro, an
  Armenian Catholic congregation, not a see of this Church); and two feast lists
  («Տօնացանկ»), Etchmiadzin 2020 and Antelias 2021.
- **Against our copies.** 21 PDFs are byte-identical to the maintainer's (SHA-256). Antelias
  2023 and 2025 differ as files but extract to identical text. Its Constantinople 1836 is
  another scan (76 pages against our 79).
- **New to us.** **Antelias 2026**: 360 printed days, 261 exact, 44 within, 9 in another
  order, 46 disagreeing; it is being added to the 3.0.0 comparison as the twentieth edition in
  another PR, which classes those 46. **The Etchmiadzin 2020 Տօնացանկ**: about 1,150
  citations, weekdays included; it could fill the weekdays the Օրացոյց leaves out
  (`oratsoyts.md` §7), in a layout the checker does not parse yet. The Antelias 2021 Տօնացանկ
  and Venice 1793 cite no readings in their text layers.
- **What it does not add.** No Jerusalem calendar, no Etchmiadzin 2021, no year before 2013
  with readings.

## 7. Data and build

- **Register.** `docs/sources/oratsoyts-serve.tsv`, beside `print-serve.tsv`: one row per
  (edition, date, item) on every day the see changes: `edition` (`E27`), `date`, `page`,
  `what` (`reading`, `fast`, `observance`), `cited` (the see's citation as read, or its mark,
  or the resolved id), `serve`, `index_of` (a reading the default already serves), `class`,
  `note`; plus each edition's printed dates, from which `agrees` and `silent` follow.
- **Build.** Drafted by `dev/oratsoyts_serve.py --draft` from the maintainer's texts and
  `oratsoyts-classes.tsv` (the record of decisions); drops are applied by the rule of
  section 3 without a row-by-row review; the diff of a redraft is reviewed as a whole.
  Projected to `armenian_lectionary/data/see_overrides.json`, `--check` for staleness. The
  overlay is a post-pass after `_services` and before `_serve_print_alignment` for readings,
  and after `_observances` for names and fast marks; it is not a tier, so the tier ladder is
  untouched.
- **Work first.**
  - The name matcher (section 3) and the fast detector, as dev tools with tests.
  - Page markers from `dev/oratsoyts_pdf.py`, which has none today.
  - Alignment rows for the see-only spans (about 70 distinct), or those readings serve with
    `alignment: null`.
- **Licensing.** Ship only facts: per (edition, date), the cited references, fast marks,
  resolved ids, class, edition id, page and the PDF's SHA-256 (as PR #16 locks its
  witnesses), for changed days only, plus the printed-date lists. Never the PDFs or their
  text, the calendars' wording of names, hymn names, rubrics or notes, and do not
  redistribute frgarabed/calendar's copies. The documentation keeps to brief citations, as
  now. Not legal advice; open in section 9.
- **Size, estimated.** About 2,000 register rows (253 changed-reading days, 483
  services-only days and about 90 fast-mark days in the nineteen editions, before names), a
  projection on the order of 100 KB.
- **Tests.**
  - With `see` omitted, every day is unchanged (the existing suite, and a full sweep against
    3.0.x).
  - For every held edition and printed day, the Midday group equals the see's list under the
    class mapping and the drop rule; from the committed register in CI, and re-drafted byte for
    byte where the texts are present, as `test_print_pass` does.
  - A dropped reading is only ever one the see's cited list leaves out on that day; a silent
    or rubric-only day drops nothing.
  - Fast marks and observance ids under `see` equal the register's; a spelling variant
    resolves to the default's id.
  - `not-held` and `silent` days serve the default; every override row has a class and a
    page; the projection is current; `language` changes nothing but names; `ReadingsRefs`
    keeps one entry per `ReadingsList` entry and every `Services` index is valid; HTTP 400 on
    an unknown see, alias `cilicia` accepted.

## 8. Phasing (decided)

- **3.1.0, with #81's `Basis`:** `see=etchmiadzin`, for its twelve editions with readings
  (and 2017–2018 for fast marks), held years only. Bahk (Fast & Pray) wants it: its reviewer
  follows Etchmiadzin, and 2026 and 2027 are held.
- **Then, from the same build:** `antelias` (2020–2026, with 2026 from the 3.0.0 comparison)
  and `constantinople` (2021).
- **Later:** `books` values as sources are digitized; the Etchmiadzin 2020 Տօնացանկ for
  weekdays, if taken in; `see=jerusalem` once a Jerusalem calendar and Julian reckoning exist.

## 9. Decisions

### Decided (maintainer, 2026-12-27)

1. **Name:** `see`, with seat values `etchmiadzin`, `antelias` (alias `cilicia`),
   `constantinople`; `jerusalem` reserved.
2. **What a see changes:** everything its Օրացոյց lists for the day, fast marks included.
   Names change only where the calendar's observance differs in substance (another
   observance or saint), compared through our ids; our names are kept, and a spelling or
   wording variant is no difference.
3. **Readings a see omits:** dropped, with no per-drop review, only where that see's
   Օրացոյց for that year clearly drops them: the day cites its readings and the reading is not
   among them. A silent day, or one with only an uncited rubric, drops nothing.
4. **Years not held:** the default, with `not-held` in the response.
5. **No printed-only mode.** With no `see`, the default is our convention and its inferred
   rules.
6. **Phasing:** `see=etchmiadzin` in 3.1.0 with #81, then Antelias and Constantinople from
   the same build.
7. **Antelias 2026** is added to the 3.0.0 comparison as the twentieth edition, in another
   PR.

### Still open

1. **`books`:** reserve it now and accept it only with a second value (proposed), or leave it
   out of the design until a source is digitized.
2. **Misprints:** for the see's own slips and copied Տօնացոյց misprints, serve what is meant,
   flagged `calendar-misprint` (proposed), or as printed. This also decides the 101 drops on
   misprint days.
3. **The Midday group's order and placement** on the 483 services-only days: follow the
   see's list and order, repeating an index already read in an earlier office (proposed), or
   change readings only.
4. **A rubric beside the citations** (29 drops on 8 days): nothing dropped (as counted), or
   read the rubric case by case. And whether a rubric naming the day's served readings («the
   morning's») becomes a `reread` item.
5. **Where a see's fast mark goes when none of the day's observances is a fast** (the 48
   "see marks a fast" days): on the day's first observance, or on PR #16's
   `Calendar.is_fast_day` once it lands.
6. **A calendar observance with no catalog id:** add a catalog row before it is served
   (proposed), or serve nothing for it.
7. **`Source` on an overridden day:** `oratsoyts` with a `Note` (proposed), or unchanged with
   `Basis` only.
8. **The provenance shape:** the `See` echo, `basis: "calendar"`, `lines` with
   source-prefixed ids, and the `Basis` entry with `changes` (proposed), landing with #81.
9. **What to commit and ship:** facts only, for changed days, plus printed-date lists
   (proposed).
10. **The Etchmiadzin 2020 Տօնացանկ** from frgarabed/calendar: check it and take its weekday
    readings in, without redistributing it.
