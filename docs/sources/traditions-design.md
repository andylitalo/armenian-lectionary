# Design: choosing a see's calendar and the source books

Status: **design, decided** (section 9: the maintainer's decisions of 2026-12-27 and
2026-12-28; one item deferred). Built for 3.1.0 as `see=etchmiadzin` (#171); where the
build departs from this design is at the end, "As built for 3.1.0". The counts of sections 2, 3 and 7
are from the engine at `release/3.0.0` (fb7d8cd, after IR-19's withdrawal and IR-26),
swept over 1924–2532, and from `dev/verify_oratsoyts.py` on the twenty editions of
[`../verification/oratsoyts.md`](../verification/oratsoyts.md) (Antelias 2026 is §10). The
class counts of section 3 are `oratsoyts-cross-edition.md`'s. The item and marked-day counts
of section 5, and the readings and psalm of the examples in section 4, are from `main`
a16ceaf (3.0.0 with #167's psalms). They come from dev scripts, not from a register, and
are estimates. The provenance
keys are those of [`basis-design.md`](basis-design.md) (#81).

## 1. The problem

The package serves the 1915 Jerusalem Տօնացոյց, read with the inferred rules the maintainer
has adopted ([`inferred-rules.md`](inferred-rules.md)). A parish does not read the Տօնացոյց
directly. It reads its see's yearly Օրացոյց, and the sees differ from the print and from one
another. The twenty editions differ from the engine on 682 of their 4,384 printed days
(`oratsoyts.md` §2), and Etchmiadzin differs from itself on December 9 on a Wednesday
(2015 and 2020 against 2026, `oratsoyts.md` §9.5). The aim, after the Armenian Liturgical
Companion, is to publish what each authority prints as faithfully as we can, add as little
of our own as we can, and say less where the authority is silent. So a caller names a see
and gets, in every year whose Օրացոյց we hold, what that Օրացոյց lists for the day, with
what it changed marked; and, in a year we do not hold, what the see's held edition of the
same year type lists. A caller may later also choose which printing of the books the base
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
| Cilicia (Antelias) | yearly; readings almost every day (359–362) | 2020–2026 (2026 is the comparison's twentieth edition, `oratsoyts.md` §10); 1967 cites none on the pages read |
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

### A second axis: `books` (decided: reserved)

Which printing the base reads: `tonatsooyts-1915` today (the repository's spelling, as in
#168's `source: "tonatsooyts"`); later another printing, or
`chashots-1967` (the Ճաշոց governs the Liturgy where the two books conflict). Decided:
documented and reserved, accepted only once a second value is digitized (section 6). The two
compose: the base is computed from `books`, and in a year the see's Օրացոյց is held the
see's listing replaces the base's where it speaks. For that to hold, the see register stores
what the see lists, not its difference from today's base; the difference is computed at
build time. `language` is orthogonal.

Two related axes are separate and out of scope: **versification** (which Bible text and
numbering a reading is served in: the 1895 base, KJV and Nor Ejmiatsin today, other Grabar
and modern Armenian texts later) and **calendar reckoning** (the Julian dates a Jerusalem
value would need).

### A year with no Օրացոյց we hold: projection by year type (decided)

A year we do not hold is served from the see's held edition of **the same year type**, on
the ground that two years of one type have the same calendar. The day's `Basis` entry has
status `projected`, naming the source year and edition. `not-held` remains only for a year
whose type no held edition of that see covers; there the default is served.

**The key is the year type in the see's own calendar**, not the taregir. The taregir is the
Julian Easter code of the Great Paschal table (p.637; [`great_paschal_cycle_index.md`](great_paschal_cycle_index.md)).
Etchmiadzin, Antelias and Constantinople keep the Gregorian calendar, and two years of one
taregir often have different Gregorian Easters. For them the key is the engine's
`_year_type(year)`, (Gregorian Easter MM-DD, leap year), which already decides which Second
Volume rows a year reads. For a Julian see (Jerusalem, reserved) it would be the year type
of its own calendar, the taregir with leap parity. The key holds for the engine: across every
year of each held type in 1924–2532 the engine serves the same readings and fast marks on
every MM-DD as the held year, and the same observance ids except January 1 (the Blessing of
the Pomegranates, below).

**The source edition.** Where several held editions share a type, the one whose year is
**nearest** the requested year serves, and the response says which. A tie (two editions
equally near) goes to the more recent (decided, section 9); none occurs with what we hold,
since each shared pair is eleven years apart. Two Etchmiadzin pairs share a type: type 04-20
is served from 2014 for 1930, 2003 and 2014, and from 2025 for 2025 and the 15 later years;
type 04-05 from 2015 for 1931, 1942, 1953 and 2015, and from 2026 for 2026 and the 17 later
years. The pairs drift (compared day by day, by MM-DD; readings as cited, fast marks by the
detector of section 3):

| Pair (type) | Days printed in either | Same readings | Spans or numbers | Other readings | One prints more | Printed in one only | Fast marks differ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014 / 2025 (04-20) | 135 | 97 | 15 | 8 | 8 | 7 | 0 |
| 2015 / 2026 (04-05) | 129 | 78 | 12 | 18 | 13 | 8 | 0 |

So 38 of 135 and 51 of 129 days printed in either edition differ (of the days printed in
both, 128 and 121, 31 and 43), and no fast mark does. Much of it is the 2016
revision of Etchmiadzin's text (`oratsoyts.md` §8.2): the 2013–2015 text's spans and slips
(Luke 1.26-28 for 1.26-38, Colossians 2.8-3.7 for 3.17, Isaiah 54.1-14 for 54.1-13, and the
like) are the "spans or numbers" column, and among the "other readings" are that text's
misprints (Isaiah «19.8» for 9.8, 1 Cor «11.25» for 1.25) and the Annunciation's readings
on New Sunday (2014-04-27, 2015-04-12). Among the rest is practice: in the second pair,
Sundays and Saturdays of January and February, April 24 (the Genocide martyrs, §8.8) and December 9
on a Wednesday (the feast alone in 2015, the Wednesday's pair in 2026); 2026 prints the
Eastertide weekday Gospels on 11 days 2015 leaves bare, and 2014 and 2015 add the Song of
Songs 8:14 on the Assumption's fourth and seventh days. Of the 15 days printed in one edition
only, 5 are in Holy Week. So one year type
gives one calendar, but not one practice, and the nearest edition is the better witness to
the practice of a year near it.

**Projection's limits.**

- **Dated observances stay the engine's.** An observance the engine dates by its first year
  keeps the engine's rule in a projected year. Today that is the Blessing of the Pomegranates
  on January 1, from 2015 (`engine._FIXED_DATE_OBSERVANCES`): it is not served before 2015
  even where the source edition names it, and is served from 2015 where the source edition,
  Etchmiadzin 2013, predates it. Projected years before 2015: 19 for Etchmiadzin, 15 for
  Antelias, 3 for Constantinople. The engine dates nothing else; the Genocide martyrs'
  canonization (2015) is not a first-year rule in the engine (`oratsoyts.md` §8.8).
- **A calendar misprint is never projected.** In the held year the reading meant is served,
  with a `calendar-misprint` correction on it (decision 9; section 4). A projected year gets
  the reading meant and no correction: the misprint is the held year's print, not its own.
- A projected year is never presented as the see's print for that year: `projected` names the
  year the readings were printed for.

**Coverage, 1924–2532 (609 years):**

| See | Held editions | Year types | Years covered | Projected | Projected before 2015 | Covered in 2001–2027 | Years `not-held` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Etchmiadzin | 12 | 10 | 143 | 131 | 19 | 14 | 466 |
| Antelias | 7 (2020–2026) | 7 | 105 | 98 | 15 | 11 | 504 |
| Constantinople | 1 (2021) | 1 | 19 | 18 | 3 | 2 | 590 |

Etchmiadzin's sources, by type: 03-27 leap 2016, 03-28 2027, 03-31 2013, 03-31 leap 2024,
04-05 2015 or 2026, 04-09 2023, 04-12 leap 2020, 04-17 2022, 04-20 2014 or 2025, 04-21
2019. Type 03-31 has only the 2013–2015 text. Etchmiadzin 2017 and 2018 cite no readings, so their types (04-16,
04-01) are `not-held` for readings. A held edition that prints nothing for a day
(Etchmiadzin's non-Liturgy days) is `silent` there, in its own year and in every projected
one, and the default is served.

### No see (decided)

With no `see`, the response is our convention: the 1915 Տօնացոյց with the adopted inferred
rules, marked as today. There is no printed-only mode (section 5).

## 3. What a see changes (decided)

Under `see`, in a held or projected year, **the day follows everything the see's Օրացոյց
lists for it**:
its Liturgy readings, its fast mark, and its observances where they differ in substance.
Where the calendar is silent, the default stands.

### Readings

An Օրացոյց prints the Liturgy's readings («Ճշ. ընթ.») and nothing else, so it governs the
`midday` group. Every other office (night, morning, evening, the rites) stays the print's.

| Case | Count (items: the twenty editions' classes, `oratsoyts-cross-edition.md`; drops and days: all twenty) | Serve |
|---|---:|---|
| `practice`: the see's own reading | 212 items | the see's reading. Example: Etchmiadzin 2027-01-01 (section 4) |
| `question`: the print does not settle it | 26 items | the see's reading. Example: the second canon's Gospel on the joined days of Antelias 2020 and 2024 (IR-2, #136) |
| `numbering`: the same words under another number | 380 items | the engine's citation; not an override |
| `oratsoyts-misprint`, `tonatsooyts-misprint` | 177 and 51 items | what is meant, with a `calendar-misprint` correction on the reading (decision 9; section 4) |
| A reading the see's list leaves out | 311 readings, clear (below) | dropped, by the rule below |
| A reading the see lists at the Liturgy that the default reads in another office, or the see's other order (mostly Eastertide, where the calendar lists the morning's Gospel among the Liturgy's) | 514 days | the see's list and order, repeating an index already read in an earlier office (decided, section 9) |
| An uncited rubric, alone or beside the citations | — | never turned into a citation or an item, and it drops nothing (decided, section 9) |

**The drop rule.** A reading the default serves at Midday is dropped where it is clear that
that see's Օրացոյց for that year drops it: the day cites its readings, and the reading is not
among them. Where the day is silent, or prints only an uncited rubric, nothing is dropped.
The rule is applied as built; there is no review of each drop. A reading also read in another
office stays there. In the sweep, a day is not clear where a rubric is printed beside the
citations, or where a citation is a misprint with no counterpart among the default's (it may
stand for the reading in question):

Held editions:

| See | Readings dropped, clear (days) | Not clear: misprint day (days) | Not clear: rubric beside (days) |
|---|---:|---:|---:|
| Etchmiadzin (12 editions) | 141 (64) | 48 (23) | 24 (6) |
| Antelias 2020–2025 | 134 (40) | 46 (38) | 0 |
| Antelias 2026 | 17 (4) | 8 (6) | 0 |
| Constantinople 2021 | 19 (8) | 9 (6) | 5 (2) |
| **All twenty** | **311 (116)** | **111 (73)** | **29 (8)** |

A misprint is served as the reading meant (section 9), so the build resolves each misprint
to that reading and then applies the drop rule; the 111 are not counted as drops until
then. The 29 beside a rubric are not dropped. The default reads the Wednesday's pair on
December 9 (IR-19 is withdrawn), so Etchmiadzin
2015-12-09 and 2020-12-09, which read the feast alone, are clear drops, and Etchmiadzin
2026-12-09 agrees with the default. Over the held and projected years the clear drops are 1,521 for
Etchmiadzin, 2,285 for Antelias and 361 for Constantinople (the size table below).

**Psalms** (decided, maintainer, 2026-12-28). The Օրացոյց prints no psalms, so a see
changes none. The default's psalm items stay in their places relative to the reading slots
the see's readings fill: a psalm the default sings before or after the reading at a slot is
sung before or after the see's reading there, and IR-9's Nativity-fast psalm still heads the
Midday (section 4). The drop rule applies to readings only, so no psalm item is dropped.
The overlay runs after psalm placement (section 7).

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

**Deferred: a see's fast with no fast observance.** Where the see marks a fast and none of
the day's observances is one (the "see marks a fast" column), the mark is not served until
the date-level `Calendar.is_fast_day` (PR #16) exists to carry it. `is_fast` stays a mark on
an observance, and the day's first observance is not marked in its place (maintainer,
2026-12-27). Where the default marks a fast the see does not, the see's reading of the day
governs as above.

So `see=etchmiadzin` changes a fast mark on about one day a year. Antelias and
Constantinople change 8 to 14 a year, where their marks differ from IR-25's tiers 2 and 3
(IR-25 follows Etchmiadzin). Over the covered years, held and projected: 163 days for
Etchmiadzin (its twelve editions with readings as sources), 1,104 for Antelias, 171 for
Constantinople.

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
   a catalog row (decided, section 9). The Genocide martyrs of April 24 are the known case where
   the print predates the feast (`oratsoyts.md` §8.8).

The count of days whose observances differ comes with the matcher; it was not swept for this
doc.
The matcher's draft register, for review, and its count: [`../verification/see-observance-names.md`](../verification/see-observance-names.md).

### Size

Estimated per printed day (misprints taken as meant, numbering equated, drops by the rule
above). The estimate counts Antelias 2026 without its classes (column A26 of
`oratsoyts-cross-edition.md`), so its additions may be undercounted; the build's draft
recounts them.

Held years:

| See | Printed days | Unchanged | Readings change | Services only | Misprint day, default served | Fast marks change |
|---|---:|---:|---:|---:|---:|---:|
| Etchmiadzin (12) | 1,503 | 1,178 | 115 | 171 | 39 | 13 |
| Antelias (7) | 2,525 | 1,995 | 132 | 331 | 67 | 73 |
| Constantinople (1) | 356 | 324 | 11 | 12 | 9 | 9 |
| **All twenty** | **4,384** | **3,497** | **258** | **514** | **115** | **95** |

Held and projected years together, each year served from its type's nearest held edition:

| See | Years | Printed days | Unchanged | Readings change | Services only | Misprint day, default served | Clear drops | Fast marks change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Etchmiadzin | 143 | 17,835 | 13,991 | 1,277 | 2,215 | 352 | 1,521 | 163 |
| Antelias | 105 | 37,841 | 29,951 | 1,886 | 4,968 | 1,036 | 2,285 | 1,104 |
| Constantinople | 19 | 6,764 | 6,156 | 209 | 228 | 171 | 361 | 171 |

About 9 days a year change readings under `see=etchmiadzin`, 18 under `antelias` and 11
under `constantinople`. The register stays the held editions' rows: a projected year reads
them through its type, so projection adds no rows.

## 4. Provenance in the response

Fit the existing fields and #81's keys ([`basis-design.md`](basis-design.md)). Add one
top-level echo, one `basis` value, one item `status`, one `Source` value, one `correction`
kind and one kind of `Basis` entry. The shape is decided (section 9) and lands with #81.

- **`See`**: the parameter, or null.
- **`Services[].items[].basis: "calendar"`** and **`status: "calendar"`**: the see's
  Օրացոյց sets this reading at the Liturgy. Its `rules` is `[]`. `basis` values may grow,
  and clients keep a default branch (README, Services). #81's item key `lines` carries the
  citation in grabar-ocr Phase 13's source-prefixed ids (`J1915:p458.003`; a bare
  `p458.003` stays the 1915 print's). This repository extends them to calendar pages
  (`E2027:p22`), so one key cites print lines, Ճաշոց lines (`ch`) and calendar pages.
- **One edition, three spellings.** Etchmiadzin 2027 is `E27` in the register and in the
  columns of `oratsoyts-cross-edition.md`, `etchmiadzin-2027` as the served `edition`, and
  `E2027` as the line-id prefix.
- **`Basis`** (#81, for 3.1.0, an addition) gets one entry of `kind: "calendar"` on every
  day under `see`: `{kind, see, edition, page, status, changes, classes, omitted}`.
  `status` is `overrides`, `agrees`, `silent`, `projected` or `not-held`; `changes` lists
  what the see changed (`readings`, `services`, `fast`, `observances`); `classes` the
  register classes behind it; `omitted` the default's citations the see drops. `edition` and
  `page` always name the edition the day was read from: on a `projected` day that is the
  held edition of the year's type, and the entry adds `year`, the full date that edition
  printed. So 2100-01-01, a Friday whose type is 2027's (Easter 03-28, not a leap year),
  carries `"status": "projected"`, `"edition": "etchmiadzin-2027"`, `"year": "2027-01-01"`,
  and `changes` as on the held day; the default serves it Hebrews 13.10-16 and Luke
  21.34-38, as on 2027-01-01. (1937, 2179 and 2247 are of the same type; 2038's is 04-25,
  which no held Etchmiadzin edition has, so 2038 is `not-held`.)
- **A calendar misprint** (decision 9) is a `correction` on the reading, the key #81 puts
  on every entry that carries `printed`: `{how: "calendar-misprint", status: "printed",
  as_printed, lines, ref}`, with `as_printed` the calendar's citation as the checker reads
  it and `lines` the calendar page. The day's calendar entry names the class in `classes`
  (`oratsoyts-misprint`, or `tonatsooyts-misprint` where the calendar copies a misprint of
  the print's). Etchmiadzin 2015-08-30 prints Isaiah «19.8-19» for 9.8-19 (the print,
  p525.085), so its Isaiah entry carries `{"how": "calendar-misprint", "status": "printed",
  "as_printed": "Isaiah 19.8-19", "lines": ["E2015:p…"], "ref":
  "docs/verification/oratsoyts-errata.md#etchmiadzin-2015"}`; the page waits for the page
  markers of section 7. A projected year has no such correction (section 2).
- **`Source` / `Note`**: on a day whose readings the see changed, `Source: "oratsoyts"` and
  a `Note` naming the edition and page, so the day does not claim a tier that no longer
  served it.

Example, `see=etchmiadzin`, 2027-01-01, a Friday and the third day of the Nativity fast.
The default serves the Friday's set, Hebrews 13.10-16 and Luke 21.34-38 (p549.059–064, at
Midday by IR-14), after the Friday's psalm of IR-9 (Psalms 97.3, p543.082-083).
Etchmiadzin 2027 cites the third day's set (p549.047–052), as Etchmiadzin 2016-01-01 does:
`practice` in `oratsoyts-classes.tsv`, cross-edition column E27 (`oratsoyts.md` §9.2). Both
mark the day a fast. The psalm stays at the head of the Midday (section 3, Psalms), so its
IR-9 entry stays in `Basis`; IR-14's goes with the readings it placed.

```json
"See": "etchmiadzin",
"ReadingsList": ["Hebrews 12.5-17", "Luke 20.41-21.4"],
"Services": [
  {"id": "midday", "items": [
    {"type": "psalm", "index": 0, "part": null, "basis": "inferred",
     "status": "inferred", "rules": ["IR-9"],
     "lines": ["p543.082-083", "p549.037", "p549.059"]},
    {"type": "reading", "index": 0, "part": null, "basis": "calendar",
     "status": "calendar", "rules": [], "lines": ["E2027:p22"]},
    {"type": "reading", "index": 1, "part": null, "basis": "calendar",
     "status": "calendar", "rules": [], "lines": ["E2027:p22"]}]}],
"Source": "oratsoyts",
"Basis": [{"kind": "rule", "rule": "IR-9", "case": "IR-9.nativity-fast-psalm",
           "status": "inferred", "about": "readings", "lines": ["p549.035-037"],
           "text": "…"},
          {"kind": "calendar", "see": "etchmiadzin", "edition": "etchmiadzin-2027",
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
governs, and its item key `rules` (a list, in place of the reserved `rule`;
[`basis-design.md`](basis-design.md)) does the same on `Services` items. Today 1,085 days in
1924–2532 carry `Confidence: "inferred-rule"` (45 in 2001–2027). Of the reading and
non-scripture items, `Services` marks 33,478 `office_items` (IR-13), 6,442 `default` (IR-14)
and 3,426 `inferred` (IR-16, IR-17, IR-26); of the psalm items (#167), 12,772
`office_items`, 609 `default` and 3,221 `inferred` (IR-9, IR-28). 18,011 of 222,434 days
(8.1%) carry some mark (16,272 before the psalms). Several rules carry none yet: IR-2 (the
joined days), IR-12 (356 days), IR-15 (the Andastan's bounds), IR-18 (521),
IR-20 and IR-21 (609 each), IR-22 (2,433) and IR-25 (fast marks). #81 closes that gap.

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
  (five differences from the print; IR-17, IR-20, IR-21 and IR-33 rest partly on it). No other Ճաշոց
  edition is held.

**What it would take.** Another Տօնացոյց printing is grabar-ocr's pipeline again (scan,
Phase 9 layout review, Phases 11–12 OCR and review, Phase 13 collation by unit with
source-prefixed line ids), then the print pass per printing (citations, serve, alignment,
services). `books=chashots-1967` needs the Ճաշոց's human-reviewed text and a full collation
of its Liturgy readings against `print-citations.tsv`. Like a calendar it would govern the
Midday group, with the Տօնացոյց still setting the calendar and the other offices. Both
default books are Jerusalem printings: the 1967 Ճաշոց was printed by order of Patriarch
Yeghishe. Decided: reserve `books`, and ship a value only once its source is digitized and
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
- **New to us.** **Antelias 2026**: 360 printed days, 260 exact, 45 within, 9 in another
  order, 46 disagreeing; it is the comparison's twentieth edition (`oratsoyts.md` §10),
  which classes those 46. **The Etchmiadzin 2020 Տօնացանկ**: about 1,150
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
  overlay is a post-pass after `_services` and `_serve_psalms` (so psalm items are placed
  first and keep their places, section 3) and before `_serve_print_alignment` for readings,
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
  now. Not legal advice; decided in section 9, item 15.
- **Projection by year type.** The register holds the held editions only. The build maps
  each see's held editions to `engine._year_type(year)` and ships that map (type → held
  editions) beside the overrides; at request time a year not held is read from the nearest
  held edition of its type (a tie to the more recent), its dates re-dated by MM-DD. So
  projection adds no rows. A misprint row is served as decision 9 decides: the reading meant
  in every year that reads it, with its `calendar-misprint` correction in the held year only.
  An observance the engine dates
  (`_FIXED_DATE_OBSERVANCES`) is left to the engine's first-year rule.
- **Size, estimated.** About 2,000 register rows (258 changed-reading days, 514
  services-only days and 95 fast-mark days in the twenty editions, before names), a
  projection on the order of 100 KB.
- **Tests.**
  - With `see` omitted, every day is unchanged (the existing suite, and a full sweep against
    the same build without `see_overrides.json`).
  - Under `see`, the psalm items and their order among the group's items equal the
    default's, slot for slot; no psalm item is dropped.
  - For every held edition and printed day, the Midday group equals the see's list under the
    class mapping and the drop rule; from the committed register in CI, and re-drafted byte for
    byte where the texts are present, as `test_print_pass` does.
  - A dropped reading is only ever one the see's cited list leaves out on that day; a silent
    or rubric-only day drops nothing.
  - Fast marks and observance ids under `see` equal the register's; a spelling variant
    resolves to the default's id.
  - A projected year equals its type's source edition on every MM-DD, but for the engine's
    dated observances (2086-01-01 keeps the Pomegranates, though Etchmiadzin 2013 predates
    them); `projected` names the source; a type no held edition covers is `not-held`.
  - `not-held` and `silent` days serve the default; every override row has a class and a
    page; the projection is current; `language` changes nothing but names; `ReadingsRefs`
    keeps one entry per `ReadingsList` entry and every `Services` index is valid; HTTP 400 on
    an unknown see, alias `cilicia` accepted.

## 8. Phasing (decided)

- **3.1.0, with #81's `Basis`:** `see=etchmiadzin`, for its twelve editions with readings
  (and 2017–2018 for fast marks), held years and the years projected from them (143 of
  1924–2532). Bahk (Fast & Pray) wants it: its reviewer
  follows Etchmiadzin, and 2026 and 2027 are held.
- **Then, from the same build:** `antelias` (2020–2026, with 2026 from the 3.0.0 comparison)
  and `constantinople` (2021).
- **Then, in 3.1.0:** the Etchmiadzin 2020 Տօնացանկ for the weekdays the 2020 Օրացոյց
  leaves without readings (section 9, As built, item 14).
- **Later:** `books` values as sources are digitized; `see=jerusalem` once a Jerusalem calendar and Julian reckoning exist.

## 9. Decisions

### Decided (maintainer, 2026-12-27; 8–17 later the same day)

1. **Name:** `see`, with seat values `etchmiadzin`, `antelias` (alias `cilicia`),
   `constantinople`; `jerusalem` reserved.
2. **What a see changes:** everything its Օրացոյց lists for the day, fast marks included.
   Names change only where the calendar's observance differs in substance (another
   observance or saint), compared through our ids; our names are kept, and a spelling or
   wording variant is no difference.
3. **Readings a see omits:** dropped, with no per-drop review, only where that see's
   Օրացոյց for that year clearly drops them: the day cites its readings and the reading is not
   among them. A silent day, or one with only an uncited rubric, drops nothing.
4. **Years not held: projection by year type.** A year we do not hold is served from the
   see's held edition of the same year type, marked `projected` with the source year and
   edition; `not-held` (and the default) only where no held edition has the year's type. The
   key is the year type in the see's own calendar: for Etchmiadzin, Antelias and
   Constantinople, `engine._year_type(year)` (Gregorian Easter MM-DD and leap year), **not
   the taregir**, which is the Julian Easter code; for a Julian see (Jerusalem, reserved),
   the taregir with leap parity. Where several held editions share a type, the edition
   whose year is nearest the requested year serves: for type 04-20, a year before 2014
   takes Etchmiadzin 2014 rather than 2025, and a year after 2025 takes 2025. The engine's
   first-year rules govern dated observances, and a calendar misprint is never projected.
5. **No printed-only mode.** With no `see`, the default is our convention and its inferred
   rules.
6. **Phasing:** `see=etchmiadzin` in 3.1.0 with #81, then Antelias and Constantinople from
   the same build.
7. **Antelias 2026** is added to the 3.0.0 comparison as the twentieth edition. Done in
   3.0.0 (#146; `oratsoyts.md` §10).
8. **`books`:** reserved now, accepted only once a second value is digitized and collated.
9. **Misprints:** the see's own slips and the Տօնացոյց misprints it copies are served as what
   is meant, flagged `calendar-misprint`: a `correction` on the reading, with the class in
   the calendar entry's `classes` (section 4; item 19). A projected year never carries the
   misprint over (decision 4); it gets what is meant.
10. **The Midday group's order and placement:** the see's list and order, repeating an index
    already read in an earlier office.
11. **A rubric beside the citations:** nothing is dropped, and the rubric is not turned into
    an item.
12. **A calendar observance with no catalog id:** a catalog row is added before it is served.
13. **`Source` on an overridden day:** `oratsoyts`, with a `Note` naming the edition and page.
14. **The provenance shape:** the `See` echo, `basis: "calendar"`, `lines` with
    source-prefixed ids, and the `Basis` entry with `changes`, landing with #81.
15. **What to commit and ship:** facts only, for changed days, plus printed-date lists.
16. **The Etchmiadzin 2020 Տօնացանկ** (frgarabed/calendar): its weekday readings are taken in as
    citations once checked, without redistributing it.
17. **A tie in projection:** the more recent edition serves. None occurs with the editions
    held today.

### Decided (maintainer, 2026-12-28)

18. **Psalm items under `see`:** the Օրացոյց prints no psalms. The default's psalm items stay
    in their places, relative to the reading slots the see's readings fill; the drop rule
    applies to readings only; the overlay runs after psalm placement (section 3, Psalms).
19. **Where a calendar misprint lives:** `correction: {how: "calendar-misprint", status:
    "printed", as_printed, lines: ["E2015:p…"], ref}` on the reading, with the class
    (`oratsoyts-misprint` or `tonatsooyts-misprint`) in the calendar `Basis` entry's
    `classes` (section 4; `basis-design.md` §2).

### Deferred

1. **A see's fast mark on a day with no fast observance** (the 56 "see marks a fast" days in
   the twenty editions): not served until PR #16's `Calendar.is_fast_day` lands (section 3,
   Fast marks).

### As built for 3.1.0 (#171): where the build departs

1. **`See` is absent with no `see`,** not null (section 4), so a response without `see` stays
   byte-identical to the build before it (the brief of #171). Under `see` it follows
   `Language`.
2. **The register's `default`, not `index_of`** (section 7): a `reading` row names the
   default's citation it is or replaces, as the print cites it, not an index. A citation
   reads the same in every year projected from the edition, where an index depends on the
   day's other offices. Rows are written for every printed day whose Liturgy list is not
   the default's Midday or holds a non-exact class, and `what` adds `edition` (the
   SHA-256), `printed`, `pages` and `rubric` (no text). The `note` column carries the class
   record's note, brief quotes among them.
3. **Only the Liturgy's list is read.** A calendar day can print the readings of several
   offices. The draft (`dev/oratsoyts_serve.blocks`) keeps the Liturgy's block and cuts:
   - a rite's group («Կարգ Խաչելութեան», «Կարգ Թաղման», «Կարգ Ոտնլուայի»: Great Friday
     and Great Thursday in the labelled editions, 2019–2020 and 2022–2027);
   - an inline run after «Յերեկոյին» (Great Monday to Wednesday 2013 and 2014), unless
     what it reads is the default's Midday (the cue is a hymn's there: 2015-04-25,
     2016-05-01);
   - a citation that is, or replaces, a reading the default reads only in a rite (the 2015
     inline list prints the washing of feet's readings after the Liturgy, and the
     absolution's with it).
   The engine makes no Midday of readings the day reads elsewhere (January 5 and Holy
   Saturday: the list is the lamplighting Liturgy's own readings, read there).
4. **A whole day's list governs only its Midday** (option B, the maintainer, 2026-12-30).
   Some lists are the day's readings of several offices in their order under one heading:
   Eastertide's morning Gospel, the Liturgy's readings and the evening's Gospel pair;
   Great Thursday's morning Gospel and Liturgy; the morning Gospel and the
   Liturgy on some Sundays. `engine._see_whole_day` reads such a list as the whole day.
   The test: the list's citations split into three consecutive runs, (1) readings the
   default reads at offices before the Midday, the offices in the day's order, (2) the
   Midday part, non-empty, of readings the default reads at Midday or does not read at
   all, (3) readings the default reads at offices after the Midday, in the day's order,
   with at least one citation outside the Midday part, and run (1) ending with its last
   office's last reading: a whole day lists the earlier office's tail. Each citation is
   placed by the default's reading it is or replaces, and every group of `Services` is an
   office, a rite's too. Only the Midday part is read (replace, drop and add as usual); the
   other offices stay the print's, with no repeat at Midday and no move. A see span for
   another office's reading in such a run is not served and is listed in the calendar
   entry's `unserved` (none in the held editions; one in the Տօնացանկ, item 14). The
   order within an office is not checked, and the Midday part alone gives the corrections
   and classes.

   130 held Օրացոյց days are whole-day lists (1,696 held and projected; `--counts`, before
   the Տօնացանկ's 29 and 203 of item 14), by the day's first observance id:
   - 114 Eastertide days of the morning's last reading, the Liturgy's three and two
     evening readings. 71 list the evening's two readings: the Fourteenth, Twenty First,
     Twenty Eighth, Thirty Fifth, Forty Second and Forty Ninth days of Eastertide (10
     each), `third_sunday_of_eastertide` «Կանաչ կիւրակէ», Green Sunday (10; 2019-05-05,
     2020-04-26 and 2022-05-01 list all five of the morning's readings), and the Twenty
     Fifth day (2013-04-24). 43 list the evening's pair without its Passion Gospel:
     `fourth_sunday_red_sunday` 10, `seventh_sunday_of_eastertide` «Երկրորդ ծաղկազարդ»,
     Second Palm Sunday, 10, `sixth_sunday_of_eastertide` 9, `fifth_sunday_of_eastertide`
     9, `octave_of_easter_new` 5;
   - 10 `fortieth_day_of_eastertide`: the morning's last reading, the Liturgy's two and
     the evening's last two of its seven;
   - 3 `great_thursday` (2015, 2019, 2020): the morning's one reading and the Liturgy's
     six (the draft cuts the rites' readings);
   - 3 of the morning's last reading and the Liturgy's: `second_sunday_of_great_lent`
     2019 and 2020, and `seventh_sunday_of_eastertide` 2015-05-17 (so 11 Second Palm
     Sundays in all).

   The later offices' run may start anywhere in its office (the Fortieth day lists the
   evening's last two of seven), so it has no such condition. Lazarus Saturday 2013 to
   2015 is not a whole day: its list «Իմս. 10.9-20։ Ա. Թս. 4.12-17։ Յհ. 11.55-12.11»
   is the Liturgy's shape (Old Testament, Epistle, Gospel), and Wisdom 10.9-20 is the
   morning's first reading, not its last (the calendar names the morning only «Գիրք,
   Աւետարան»). So its Midday is Wisdom 10.9-20 (read again, as the morning's), 1
   Thessalonians 4.12-17 and John 11.55-12.11, and Proverbs 14.27-35 drops; so on 24
   projected days too.

   Outside a whole day, a listed reading the default reads only at a later office
   (`evening`, `prefeast`) moves to Midday and leaves that office (the maintainer,
   2026-12-29), and one an earlier office reads is read again (decision 10). After B no
   held day moves a reading, and 30 repeat an earlier office's (348 held and projected;
   `--counts`): September 8 (11 days), November 21 (7), April 7 (4) and December 9 (4),
   whose list is the feast's readings alone, which the default reads at the morning
   office (decision 4), 2013-04-07, whose list is the Annunciation's 2 Corinthians
   6.16-7.1 and Luke 1.26-38, and Lazarus Saturday 2013 to 2015 (above). None is a whole
   day.
5. **A reading in place of the default's takes its place** in `ReadingsList`, after it
   where the default's is still read; only a new reading is appended (2027-06-06: Isaiah
   1.2-15, Romans 6.12-23, Matthew 12.1-8).
6. **The Midday's Book named without a citation** («Ի Ճաշուն … Գիրք», Great Thursday) is
   read as a rubric beside the list (decision 11): nothing is dropped.
7. **Names are not built** (section 3, Observance names; decision 2). Matching the
   calendars' headings to catalog ids exactly reaches few of them: most differ in the
   calendars' own wording, and no reviewed register from that wording to ids exists. So
   `changes` never holds `observances` in 3.1.0, and `Observances` changes only by its fast
   marks. A heading-to-id register is drafted for review in a follow-up PR.
8. **A misprint with no meant reading.** Where the class record gives a misprinted citation
   no reading it stands for, the whole day is served as the default (section 3, "misprint
   day, default served"), its fast mark still applied, with `status` `agrees` and the class
   in `classes`. In the held year the misprint's `correction` goes on the default's reading
   of the same book where exactly one is left unlisted (Isaiah 19.8-19 for 9.8-19, decision
   19), on a day served as the default too (2023-05-14: Luke 13.25-14.32 for
   14.25-15.32). In a projected year no correction is served and the misprint's class is
   not listed in `classes`: the misprint belongs to the held edition's printing.
9. **2017 and 2018 are not projected.** They print no readings, so the types list only the
   twelve editions with readings (143 years, section 8); their fast marks serve in their own
   years.
10. **The size, measured** (section 3, Size; `python dev/oratsoyts_serve.py --counts`), for
   the Օրացոյց editions (`--counts` adds the Տօնացանկ's days, item 14, to its totals and
   gives them apart under `supplements`). Held
   years: 1,503 printed days, 111 change readings and none only services (estimated 115
   and 171, which counted the rite and evening lists and the repeats B leaves to the
   print); 60 are printed days whose list holds a misprint, served as the default; 1,332
   unchanged; 131 clear drops; 130 whole days, with no span unserved; 30 days repeating an
   earlier office's reading; no reading moved; 15 fast marks with 2017–2018. Held and
   projected: 1,243 readings, 578 misprint days, 16,014 unchanged, 1,423 clear drops,
   1,696 whole days, 348 repeating days, 165 fast marks (163 and the two fast-only
   years).
11. **`cilicia` is refused** with `antelias`, which is not served yet (section 7's test asks
   for the alias to be accepted once Antelias ships).
12. **The see-only spans have alignment rows** (section 7, Work first): Isaiah 1.2-15,
   22.15-24, 22.20-24, 54.1-14, 63.7-9, Luke 8.49-56, 8.49-57 and Romans 8.31-10.4, line
   empty in `print-alignment.tsv` (printed nowhere in the Տօնացոյց), mapped by their
   numbers and `confirmed`; `dev/print_pass/align.see_spans` calls for them. Luke 8.49-56
   is `decided` (the maintainer, 2026-12-30) and served as Luke 8.49-57: Etchmiadzin prints
   8.49-57 to 2015 and 8.49-56 from 2016, the same passage to the chapter's end. The change
   of number is perhaps because the compiler then followed another Bible's numbering
   (modern, Nor Ejmiatsin, where Luke 8 has 56 verses); that is a likely explanation, not a
   fact. 1895 8:54-55 is KJV 8:54, so 1895 8:49-57 is KJV and NE 8:49-56. No see reading
   serves `alignment: null`.
13. **The CLI is unchanged**: the design names only the engine and the API.
14. **The Etchmiadzin 2020 Տօնացանկ is a supplement of the 2020 Օրացոյց** (decision 16;
   [`tonatsank-etchmiadzin-2020.md`](../verification/tonatsank-etchmiadzin-2020.md) sections
   6 and 7). It is its own edition, `etchmiadzin-2020-tonatsank` (register code `T20`, line
   prefix `T2020`, its own SHA-256, printed days and pages), with `of: etchmiadzin-2020`,
   and is in no year type: `SeeCalendars.read` takes a day from it where the Օրացոյց prints
   no readings and the Տօնացանկ lists some (`fills: silent`, question 2), in 2020 and in
   the six years projected from 2020 (`projects`, question 6: 1936, 2172, 2240, 2308,
   2392, 2476), but for its `skip` days (none); the fast marks stay the Օրացոյց's, which
   prints every day's heading, and the `Note` names the Տօնացանկ. The drafter reads it with
   `dev/tonatsank.py` (`--tonatsank` or `$TONATSANK_SOURCE`), its classes from
   `tonatsank-classes.tsv` then `oratsoyts-classes.tsv`, as one Liturgy block (it prints
   no «Կարգ» or «Յերեկոյին» on the days it serves), and skips a day whose default has no
   Midday (Great Monday and Great Wednesday) once it has checked the list is that day's
   readings. A calendar citation that is the print's own
   outer bounds of a set of excerpts (`oratsoyts_serve.excerpts`: a printed line whose
   `print-serve.tsv` rows are all the rule `excerpt`, read as several readings) stands for all of them,
   so the Holy Forefathers' Genesis 4.1-50.26 and 1 Samuel 15.34-16.13 (IR-21) drop
   nothing; no Օրացոյց row changes. Measured (`--counts`, `supplements`): 241 held days,
   12 change readings, 3 misprint days served as the default (09-25 and 12-30 copy a
   Տօնացոյց misprint; 10-26's 2 Timothy 2.3-14 is read as the list's slip for 2.3-10,
   question 3), 226 unchanged, 5 clear drops (01-21's Gordius, 06-16's Song of Solomon
   3.1-4, question 5), 29 whole days and 1 span unserved (05-25's Mark 11.12-25); held and
   projected, 1,687 days, 84 changing readings, 35 drops, 203 whole days, 7 spans unserved.
   No fast mark changes. Nine new see spans have alignment rows (item 12). The
   questions were decided on 2026-12-30: 2, 3, 5 (both drops kept, as deliberate Midday
   omissions) and 6 as built; question 4 for the default (ST-23), so 03-24 agrees.
