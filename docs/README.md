# Lectionary documentation

Primary-source rubrics and liturgical rules behind the Armenian lectionary engine.

The engine (`armenian_lectionary/engine.py`) reproduces the Armenian Church's readings by *algorithm*,
but the algorithm encodes rules that originate in the **Տօնացոյց** (*Tōnats'oyts'*, the
Calendar/Typikon; Jerusalem, 1915), the authoritative source. The **Ճաշոց** (*Chashots*,
the Lectionary; Jerusalem, 1967) is consulted as a second opinion on how to read it, never
over it. This directory preserves the relevant primary-source
passages, with provenance, so each modeling decision can be traced back to the rubric
that governs it.

## Contents

| File | Source | What it governs |
|------|--------|-----------------|
| [`sources/tonatsooyts-annunciation-canon.md`](sources/tonatsooyts-annunciation-canon.md) | Տօնացոյց, pp. 486–488 | The Annunciation (Apr 7) + its eve (Apr 6): the deterministic collision rule by which the feast's readings combine with the movable Lent / Holy Week / Eastertide day it lands on. |
| [`sources/tonatsooyts-fast-suppression.md`](sources/tonatsooyts-fast-suppression.md) | Տօնացոյց, pp. 512, 519, 549 | "No feasts are held" during the Fasts of the Transfiguration, the Assumption, and the Nativity/Theophany — justifies cutting the summer/autumn saint zones at the fast boundary. |
| [`sources/tonatsooyts-nativity-octave.md`](sources/tonatsooyts-nativity-octave.md) | Տօնացոյց, p. 464 | The Nativity octave (Jan 6→13) and its 1–2-day encroachment on the following fast by Dominical letter — the principle behind the Jan-13 / Eve-of-Fast collision (`PnOct`). |
| [`sources/tonatsooyts-low-sunday-antasdan.md`](sources/tonatsooyts-low-sunday-antasdan.md) | Տօնացոյց, pp. 487, 462–463 | Low Sunday (Easter+7) and its Antasdan (Blessing of the Fields) four-corners Gospels — source for the validated `E` reading-block. |
| [`sources/tonatsooyts-eastertide-gospels.md`](sources/tonatsooyts-eastertide-gospels.md) | Տօնացոյց, p. 488 | The Eastertide four-Gospel continua (Luke·John·Matthew·Mark, Easter+8→Pentecost) — confirms the validated `E`/`EB` Eastertide output. |
| [`sources/tonatsooyts-prelent-cohort.md`](sources/tonatsooyts-prelent-cohort.md) | Տօնացոյց, pp. 464–465 | The pre-Lent martyr cohort (Sargis · Atom · Sukias · Voskian · Ghevond) and its propers, plus the Mark/Pionius canon a week later — source for the `first-volume-cohort` tier and for when that canon is packed onto the Generals' day. |
| [`sources/tonatsooyts-packed-saint-pools.md`](sources/tonatsooyts-packed-saint-pools.md) | Տօնացոյց, pp. 461–462, 526, 556, 574 | When one printed line carries several canons **and when it must not**: preface Sixth's abbreviation warrant and the clause that conditions it, the variable gap that causes packing (p. 526, stated of the autumn interval), and the book unpacking a pair by hand (p. 574). The rule behind `engine._drop_owned_companions`. |
| [`sources/great_paschal_cycle_index.md`](sources/great_paschal_cycle_index.md) | Տօնացոյց, p. 637 (printed page number; p. 641 of the scanned PDF) | The 532-year year-letter table: Taregir decoded as a **Julian** Easter-date code (closed form in `dev/paschal_index.py`, validated 171/171). Why it is not a Gregorian year-key, and how a Julian source transfers to the Gregorian engine via Easter-offset. |
| [`sources/scan-pages.md`](sources/scan-pages.md) | Տօնացոյց, scan pp. 453–643 (page images) | Where a line id's page, the scanned PDF's, and the number printed on the page diverge in the 1915 Jerusalem printing: printed = scan − 4 on every numbered page, the 27 pages that print no number, and the two leaves scanned out of order. Other printings number pages differently (#89). |
| [`sources/inferred-rules.md`](sources/inferred-rules.md) | Տօնացոյց, where it states no rule | Every rule the engine follows that the print does not print (IR-0 to IR-32; IR-8 and IR-19 withdrawn, IR-27 proposed): the rule, why it is not printed, its basis in the book and outside it, where it is applied, what would overturn it, and its status. |
| [`sources/unresolved-conflicts.md`](sources/unresolved-conflicts.md) | Տօնացոյց, the Օրացոյցներ, the Ճաշոց, the Companion, sacredtradition.am | The questions the print leaves open and the sources answer differently, each with the print's text, every source's practice, what is served and what would settle it; and the engine's departures from each source, case by case. |
| [`sources/basis-design.md`](sources/basis-design.md) | Տօնացոյց, its registers and the inferred rules | Design (#81, 3.1.0; built): the `status`, `rules` and `lines` of each `Services` item, `correction` beside `printed`, and the day's `Basis`. |
| [`sources/calendar-checks.md`](sources/calendar-checks.md) | the official Օրացոյցներ | The targeted calendar checks behind 2.2.0's decisions and several inferred rules. |
| [`sources/traditions-design.md`](sources/traditions-design.md) | the official Օրացոյցներ; the Տօնացոյց and Ճաշոց printings | Design (3.1.0; nothing built): the `see` parameter, a see's calendar served over the default, projection by year type, and the reserved `books`. |
| [`sources/tonatsooyts-reading-services.md`](sources/tonatsooyts-reading-services.md) | Տօնացոյց, Vol. I, pp. 457–551 (Phase 11 OCR, with line ids) | Which service each reading belongs to (3.0.0, issue #80): the `service`, `part` and `hour` fields, the test that separates a service from a part, the vocabulary and its English names, readings the book says are "the morning's" (and what "Book" covers there), the seven readings the print appoints that are not scripture (served by reference in `NonScriptureReadings` and as `Services` items; #135), and the mapping to clients. |
| [`sources/reading-cycles.md`](sources/reading-cycles.md) | Տօնացոյց, Vol. I, pp. 457–551, and the Second Volume where it places a floating week | The reading cycles (#147): the year-long Apostle, Gospel and Isaiah series, Eastertide's Acts, Catholic Epistles and four Gospels, Lent's weekday courses and Cyril's catecheses. For each: the lines that establish it, its days and services, its order and length, the floating weeks (with each interval's length as every year letter prints it), and how the engine serves it. The coverage: the share of served readings in a series per season, and the skipped passages no day reads (`dev/reading_cycle_coverage.py`). Ends with what a `Series` field (#148) needs. Nothing served. |
| [`observance-name-corrections.md`](observance-name-corrections.md) | sacredtradition.am (English vs. its own Armenian) | Every place the engine deliberately departs from the source's feast text, with the evidence for each — plus the questions still open. Companion to [`dev/observance_name_review.tsv`](../dev/observance_name_review.tsv), the approved-name ground truth. |
| [`verification/`](verification/README.md) | Տօնացոյց, the official Օրացոյցներ, the Ճաշոց, sacredtradition.am | Every discrepancy found between the sources, and what was decided: the Տօնացոյց's misprints, each Օրացոյց's misprints, the site's departures from the print, and the day-by-day check of seven Օրացոյցներ. |
| [`sources/print-citations.tsv`](sources/print-citations.tsv) | Տօնացոյց, every citation it prints (line ids of the grabar-ocr book-wide run) | Each printed citation as printed (book, chapter and verses) and as read, matched to the citations the engine serves: `exact`, `near` (with `how`: shift, same start, chapter, contains, or a misprint registered in [`verification/tonatsooyts-errata.md`](verification/tonatsooyts-errata.md)) or `none`. A served citation printed nowhere is a row of its own. Written by `python -m dev.print_pass` from grabar-ocr's `book.bookwide.txt`, which stays outside the repository; `tests/test_print_pass.py` re-builds it byte for byte where that text is present. The basis for serving the print's citations in 3.0.0 (#78); nothing at runtime reads it. |
| [`sources/print-serve.tsv`](sources/print-serve.tsv) | Տօնացոյց, every printed line whose own day the source serves with another citation | The print's citation served in place of the source's (`from` → `to`), with the rule and the evidence (columns below). Written by `python -m dev.print_pass.serve --draft` from the decisions in `dev/print_pass/serve.py`; `python -m dev.print_pass.serve` projects it into `armenian_lectionary/data/print_citations.json`, which `ReadingsRefs[].printed` serves. `tests/test_print_serve.py` checks it. (#78) |
| [`sources/print-alignment.tsv`](sources/print-alignment.tsv) | Տօնացոյց, each served reading's words in the 1895 Grabar Bible, the KJV and Nor Ejmiatsin | Each printed reading's 1895 base (served in `ReadingsList` and `ReadingsRefs[].citation`), its mid-verse flags and its ranges in the KJV's and Nor Ejmiatsin's numbering, each with a fit. Drafted by `python -m dev.print_pass.align --draft` and reviewed by hand; `python -m dev.print_pass.align_project` projects it into `armenian_lectionary/data/print_alignment.json`. `tests/test_print_alignment.py` and `tests/test_alignment.py` check it. (#78) |
| [`sources/reading-services.tsv`](sources/reading-services.tsv), [`sources/service-catalog.tsv`](sources/service-catalog.tsv) | Տօնացոյց, Vol. I, pp. 457–551 (line ids of the grabar-ocr book-wide run) | Every printed reading with the `service`, `part` and `hour` its rubrics give it, the rubric line, its printed day, and the readings a rubric reads again; and the service and part ids with their English and Armenian names. Written by `python -m dev.print_pass.services --draft` from the book text and the decisions in `dev/print_pass/services.py`; `python -m dev.print_pass.services` projects them into `armenian_lectionary/data/reading_services.json` and `service_catalog.json`. `tests/test_reading_services.py` re-drafts the register where the book text is present, and sweeps 1924–2532 for a service on every served reading. (#80) |
| [`sources/psalms-design.md`](sources/psalms-design.md) | Տօնացոյց, Vol. I, pp. 457–551 (Phase 11 OCR, with line ids); the Ճաշոց (Jerusalem, 1967) by PDF line id only | What 3.1.0 serves for the psalms (issue #88) and why: the `psalm` item in `Services` and the top-level `Psalms`, the sample days, the extent of a sung psalm (§2), cues naming several psalms and the Eastertide course (§3), the Lenten Մեսեդի (§4), the scope, how it is built and what the tests check. |
| [`sources/psalm-cues.tsv`](sources/psalm-cues.tsv) | Տօնացոյց, Vol. I, pp. 457–551 (line ids of the grabar-ocr book-wide run); the Ճաշոց (Jerusalem, 1967) by PDF line id only | Every psalm and Մեսեդի cue the print gives, with its verse, extent and ranges (3.1.0, issue #88). Written by `python -m dev.print_pass.psalms --draft`; `python -m dev.print_pass.psalms` projects it into `armenian_lectionary/data/psalm_cues.json`. Where each is sung is `reading-services.tsv`'s psalm rows. `tests/test_psalms.py`. |
| [`sources/non-scripture-readings.tsv`](sources/non-scripture-readings.tsv) | Տօնացոյց, the seven readings it appoints that are not scripture (line ids of the grabar-ocr book-wide run; the Ճաշոց by line id only) | Each reading's id, names and source, the day and the place in `Services` it is read (`NonScriptureReadings`, and an item of type `non_scripture_reading` in the service's `items`; #135), with the evidence. Projected to `armenian_lectionary/data/non_scripture_readings.json` by `python -m dev.print_pass.non_scripture` |
| [`sources/office-gospels.tsv`](sources/office-gospels.tsv) | Ժամագիրք (Book of Hours, the same 1915 PDF, scans 179–452; line ids of the research OCR `grabar-ocr/runs/zhamagirk_survey/root`) and the Տօնացոյց where it prints the same span | The Sunday morning office's Myrrhbearers' and Healing Gospels (#85, #128): each Gospel's tones, citation, alignment and lines, the days it is read and the evidence. Served as `OfficeGospels`, and items of type `office_gospel` in the `morning` group. Projected to `armenian_lectionary/data/office_gospels.json` by `python -m dev.print_pass.office_gospels` (`--check`; `--sweep FIRST LAST` for the counts); `tests/test_office_gospels.py` checks it. |
| [`sources/second_volume_index.md`](sources/second_volume_index.md) | Տօնացոյց Second Volume, pp. ~555–643 | Per-year-type "Roman cycle" calendars: saint groups (preface §6), the floating-feast list (§7), leap-year rules. Coverage: **42/50** non-validated days (and **22/22** floating saints) are named in the Second Volume. Plus the section→calendar-letter index (`second_volume_index.csv`) and how to verify/label it. |

### Register columns

The four print-pass registers in `sources/` (and the two catalogs after them), column by column. Each is written by its tool
(the table above), and the tool's `--check` fails if the register or its projection is
stale. A line id (`p518.016`) is the page and line of the grabar-ocr book-wide run of the
Տօնացոյց; `p518.008-009` spans two lines. The page is the scanned PDF's page of the 1915
Jerusalem printing, not the number printed on the page (printed = scan − 4, but for two
leaves bound out of order), and other printings from the same plates number pages
differently (#89): the table is in [`sources/scan-pages.md`](sources/scan-pages.md).

**[`print-citations.tsv`](sources/print-citations.tsv)**: one row per printed citation and
the served citation matched to it, and one per served citation printed nowhere.

| Column | Meaning |
|---|---|
| `line` | the printed line or lines; empty for a served citation printed nowhere |
| `book_printed`, `from_printed`, `to_printed` | the citation as printed: book, first and last verse |
| `citation` | the printed citation as read, in the source's English book heads |
| `note` | a misprint (registered in `verification/tonatsooyts-errata.md`), an end before the start, or another reading note |
| `served` | the served citation matched to it (`ReadingsRefs[].printed`, NKJV heads); empty for a printed citation never served |
| `first_served` | the first date in 1924–2532 that serves it |
| `match` | `exact` (same book, chapters and verses), `near` (close: see `how`) or `none` |
| `how` | for `near`: `misprint` (a registered misprint, meant as served), `shift` (both ends within 3 verses), `same start` (the same first verse), `chapter` (the same verses a chapter or two off), `contains` (one range inside the other) |

**[`print-serve.tsv`](sources/print-serve.tsv)**: one row per printed line whose own day
serves a citation other than the one printed there.

| Column | Meaning |
|---|---|
| `line` | the printed line |
| `ids` | the observance ids that pick out the line's own proper, `\|`-joined |
| `date` | the first date in 1924–2532 that serves it |
| `from` | the source's citation, in the source's book heads |
| `to` | what is served from 3.0.0 as `printed`; empty for a `piece` |
| `rule` | `print` (the print's citation, the default), `misprint` (errata §1: the citation as meant), `decided` (a maintainer's decision), `excerpt` (the print gives the outer bounds of excerpts, the Holy Forefathers: IR-21), `piece` (a reading the source serves apart that the print reads inside another of the day's; not served). `hold` (the source's citation, kept while a source is read) and `no-end` (the print gives the first verse only) are defined, and no row has either now |
| `partial` | where the print starts or ends inside a verse (the whole verse is served) |
| `note` | the evidence and the decision |

**[`print-alignment.tsv`](sources/print-alignment.tsv)**: one row per (printed line, served
sub-reference), and one per sub-reference printed nowhere.

| Column | Meaning |
|---|---|
| `line`, `served` | the key: the printed line, and one range of a served reading (a composite's pieces are rows of their own) |
| `ids` | empty, unless printings of one citation have different bases; then the ids of the line's own proper |
| `words` | where the print's incipit and explicit sit in the 1895 Grabar Bible (arak29); empty where the base is not found from the words, the note saying why |
| `grabar` | the 1895 range or ranges served as the reading's citation (the base); several, ` + `-joined, for a cento |
| `to` | the citation `grabar` serves (`ReadingsList`'s form), where it differs from `served` |
| `flags` | `heading` (the base includes the heading verse), `partial-start`, `partial-end`, `partial-inner` (served as `mid_verse`) |
| `kjv`, `ne` | the ranges in the KJV's and Nor Ejmiatsin's numbering, `USFM c:v-c:v`, ` + `-joined (served as `alignment` under `en` and `hy`) |
| `kjv_fit`, `ne_fit` | `exact`, `partial` (that Bible lacks some of the words the print reads) or `approximate`; one per range where they differ, ` + `-joined |
| `check` | `auto` (found and checked by the machine), `confirmed` (read by a reviewer), `decided` (a maintainer's ruling, named in the note). Reviewed rows are kept on a redraft |
| `note` | the evidence, and the inferred rule a row rests on; required unless `auto` |

**[`reading-services.tsv`](sources/reading-services.tsv)**: one row per printed reading,
and one per reading a rubric reads again; since 3.1.0, one per psalm sung (`item`
`psalm`).

| Column | Meaning |
|---|---|
| `line`, `citation` | the printed reading: its line, and its citation as `printed` serves it |
| `day` | the line that opens its printed day |
| `service`, `part`, `hour` | the service id, the part id (empty if none) and the hour, from [`service-catalog.tsv`](sources/service-catalog.tsv) |
| `rubric`, `part_rubric` | the line that sets the service and hour, and the line that sets the part |
| `basis` | what sets the service, served as `basis`: `rubric` (a service word or a stated gathering), `office_items` (morning-office items, no service word: IR-13), `default` (a Liturgy's readings with no rubric: IR-14), `reread` (a rubric that reads another service's readings again), `carried` (a psalm row only: a psalm a rubric carries to other days, served as `rubric`), `inferred` (a psalm row only: an inferred rule names the psalm, IR-28) |
| `repeat_of` | for a `reread` row, or a reading printed twice in a day: the line of the reading read again |
| `rules` | the inferred rules the row rests on, space-separated (`services.inferred_rules`, from the note; a psalm row adds IR-13 or IR-14 by its `basis`); served on the items' `rules`, but IR-16, IR-17 and IR-26 only on the items their passes move or add (#81) |
| `correction` | `how status` where the row's served number is not the print's: `misprint printed`, `decided printed`, `decided inferred` or `misprint inferred` (`dev/print_pass/corrections.py`); served as `ReadingsRefs[i].correction` (#81) |
| `note` | why, where a row needs it, and «inferred rule IR-n: …» for each inferred rule the row rests on; not served |
| `item` | empty for a reading; `psalm` for a psalm row, whose `line` and `citation` are its [`psalm-cues.tsv`](sources/psalm-cues.tsv) row's (a `reread` or `carried` row: the rubric's line, and `repeat_of` the cue's) |
| `at` | for a psalm row: `before LINE` or `after LINE`, the reading row of its day and service it is sung before (the first after the cue) or after (none after it: the last before it). `LINE` is a reading row's `line`, or `RUBRIC of LINE` for a reading a rubric reads again |

**[`psalm-cues.tsv`](sources/psalm-cues.tsv)**: one row per psalm item the print cues (a
psalm verse, a Մեսեդի, a psalm said whole; a course of psalms is one row per psalm).

| Column | Meaning |
|---|---|
| `id` | the cue's line and its place among the line's psalms (`p475.011-013#2`) |
| `line`, `cue`, `kind` | the print's line and cue (number and first words), and `psalm` or `mesedi` |
| `number`, `incipit`, `printed` | the number the print gives (empty if none), the words it cues, and the verse they are (the 1895's numbering) |
| `extent`, `citation` | `verse`, `part` or `whole`, and the citation served |
| `chashots` | where the Ճաշոց prints the same cue and ends it, by PDF line id and verse only; never its text |
| `refrain` | the verse of the «փոխ» (refrain) the print gives, where it helps pick the psalm; not served |
| `mid_verse`, `kjv`, `kjv_fit`, `ne`, `ne_fit` | as in `print-alignment.tsv` |
| `check` | `auto`, `decided` (a ruling in `dev/print_pass/psalms.py`, kept on a redraft), `review` (served, at the incipit's verse or a range the witnesses do not settle), `doubtful` (not served: listed for the maintainer) or `declined` (not a psalm the service sings, or a cue held back until the reading it is sung with is served, `DECLINED_CUES`; with the reason) |
| `note` | the evidence; required unless `auto` |

[`service-catalog.tsv`](sources/service-catalog.tsv) has one row per id: `id`, `kind`
(`service` or `part`), `hy` and `en` (the names served), `book` (the print's word) and
`note`.

[`non-scripture-readings.tsv`](sources/non-scripture-readings.tsv), a catalog reviewed by
hand rather than a register drafted from the text, has one row per reading that is not
scripture:

| Column | Meaning |
|---|---|
| `id`, `en`, `hy` | the id and the names served (`hy`: the print's own words) |
| `work`, `date` | the served `source`: `haysmavurk` or `chashots`, and the Յայսմաւուրք's day (`MM-DD`), empty for the Ճաշոց |
| `ids` | the observance ids that pick out its day, `\|`-joined |
| `service`, `part`, `basis` | where it is read, as on a `Services` item |
| `rules` | the inferred rules the placement rests on (IR-13 for the Sons of Thunder's morning, IR-15 for Cyril's letter in the Andastan), served on the item's `rules` (#81) |
| `after` | the printed citation of the service's reading it follows; empty for first. Not served: it sets the item's place in the group's `items` |
| `lines`, `rubric` | the print's lines, and the line that sets the service; served on the item's `lines` (#81) |
| `chashots` | the Ճաշոց PDF's lines, by id only; not served |
| `kind`, `note` | `homily`, `letter`, `life` or `prophecy`, and the evidence; not served |

[`office-gospels.tsv`](sources/office-gospels.tsv), reviewed by hand, has one row per Gospel
the Sunday morning office can read:

| Column | Meaning |
|---|---|
| `id` | the entry's id, served; never changes |
| `kind`, `evangelist`, `extent` | `myrrhbearers` or `healing`; the Evangelist; `whole`, `burial` or `resurrection` |
| `tones` | the tones it is read in (the key is `Mode.Number % 4`); printed for the Healing Gospels, IR-29 for the Myrrhbearers' |
| `citation`, `flags` | the citation served (the 1895's numbering) and its mid-verse flags, as in `print-alignment.tsv` |
| `kjv`, `kjv_fit`, `ne`, `ne_fit` | its ranges and fits in the KJV's and Nor Ejmiatsin's numbering, as in `print-alignment.tsv`; checked against that register's entries |
| `source` | the book that prints the passage: `zhamagirk`, or `tonatsooyts` where the Ժամագիրք prints none; served |
| `lines` | where that book prints the passage, in the 1915 PDF's line ids (the Ժամագիրք's from the research OCR; a range across pages names both, `p279.061-p280.055`); served as `text_lines` |
| `tonatsooyts` | where the Տօնացոյց prints the same span; not served |
| `days` | the Sundays it is read on; not served |
| `basis`, `rules` | the `basis` of its items (`inferred` or `rubric`) and the inferred rules any of its days rest on (the Healing rows name IR-32, where it gives way); `rules` is served on the items but IR-31 (added on Pentecost by date) and IR-32 (a day-level `Basis` entry only; `office_gospels.NOT_ON_ITEMS`) (#81) |
| `note` | the evidence, and where the Companion differs; not served |

[`basis-cases.tsv`](sources/basis-cases.tsv) (#81), reviewed by hand, has one row per case
a `Basis` entry can name:

| Column | Meaning |
|---|---|
| `case` | the served id: `IR-n.<slug>`, `print.<slug>` or `conflict.<slug>`; never changes |
| `rule`, `kind`, `status`, `about` | the rule (`IR-n`, empty for `print` and `conflict`), `print`, `rule` or `conflict`, the served `status` (`printed`, `inferred` or `provisional`; empty for `conflict`) and what the case decides (`readings`, `citation`, `services`, `fast`, `observances`) |
| `ref` | for `print`: the rule whose printed tier it is (empty: none); for `conflict`: the `unresolved-conflicts.md` section; for `rule`: empty |
| `lines` | the case's own print lines, space-separated (a day adds its own; may be empty, where every line is the day's) |
| `days` | the days it is served on in 1924–2532 (`python -m dev.print_pass.basis --days`); not served, held by `tests/test_basis.py` |
| `en`, `hy` | the served `text`; `hy` is empty today, and the response serves `en` with `text_language: "en"` |
| `note` | why, and the evidence; not served |

[`second_volume_feast_rows.tsv`](sources/second_volume_feast_rows.tsv) (#81) has one row per
Second Volume row of February 14, April 7, September 8, November 21, December 9, 23 and 29 in
each year type: `taregir`, `easter_md`, `parity`, `date`, `weekday` (keyed as
`second_volume_laydown.tsv`), `line_ids` (the row's lines in the 1915 PDF) and `note`. Line ids
only; `Basis` cites them.

### Per-year observance tables

[`dev/observance_year_table.py`](../dev/observance_year_table.py) writes
`docs/observance-names-<year>.tsv`: what every day of a year is called, and by which
catalog id — the ids of a day in order, positionally aligned with the English and Armenian
they stand for. It is a reviewing artifact for the id contract, ahead of exposing those ids
downstream; nothing at runtime reads it.

```bash
python dev/observance_year_table.py 2026 2027 --write
```

Both years are checked in: [`observance-names-2026.tsv`](observance-names-2026.tsv) and
[`observance-names-2027.tsv`](observance-names-2027.tsv). Reading the generated 2027 table
is what surfaced the duplicate-commemoration defect
([`observance-name-corrections.md` §7b](observance-name-corrections.md)).
`tests/test_observance_year_tables.py` regenerates both and fails on any difference, so
rerun the command above in every names rebuild and after any readings change.

> **Reading the id columns.** A numeric suffix minted by `--mint` is a **collision counter
> over a truncated slug, not an ordinal**: two different observances whose first four slug
> words agree (e.g. *Third day of the Fast of Nativity* and *Third day of the Fast of
> Advent*, both truncating to `third_day_of_the`) get `_2`, `_3`, … appended in the order
> they were minted, saying only which claimant got there first. The ids that shipped this
> way (`third_day_of_the_4`, `third_day_of_the_2`, …) have since been hand-renamed to
> descriptive ones (`nativity_fast_day_3`, `advent_fast_day_3`, …), but a fresh collision
> mints the same unhelpful way — read the `en` column beside an unfamiliar id, never the
> slug, and rename it by hand in `dev/observance_name_review.tsv` before it ships further.

> **Citation convention.** Each canon quotes the English (`gemini-flash` translation,
> `translated.md`) immediately followed by the page-aligned grabar (classical Armenian)
> from `grabar-ocr/.../merged.md`, so a reviewer can check the translation against the
> source. Page numbers refer to the Տօնացոյց and are shared by both texts.
>
> **Scope of the 2026 Տօնացոյց-resolution pass.** The four canons above were the
> "low-hanging fruit" — ambiguities for which the *available* partial translation
> contains **all** the needed rules. Ambiguities still blocked on untranslated pages
> are logged as deferred in [`../reports/residual_estimate_tail.md`](../reports/residual_estimate_tail.md)
> (§ "Deferred — pending Տօնացոյց translation"). Three of the four turned out
> *confirmatory* (the engine already encoded the rule); their value is the
> primary-source justification for defending the algorithm to Church authorities.

## Why these matter to the engine

A passage is recorded here when it explains an otherwise-opaque modeling rule —
especially the "embedded irregular feasts" whose readings *looked* unpredictable to a
cross-year statistical build but are in fact prescribed by a rubric. The Annunciation
canon is the first such case: it turns the single largest residual block of
`algorithmic-estimate` days (Apr 7 + Apr 6, ~55 days in the 2001–2026 cache) into a
computable **composite** — see `armenian_lectionary/engine.py` (`_annunciation_composite`) and the
audit in `reports/certainty_2027.md`.
