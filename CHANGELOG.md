# Changelog

All notable changes to **armenian-lectionary** are documented here. The format is
based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [3.1.0] — 2027-01-01

The engine serves the psalms the Տօնացոյց cues in each service (#88): each is an item of
type `psalm` in its `Services` group, at its printed place, pointing into a new top-level
`Psalms`. It serves the Sunday office Gospels (#85, #128), and it says what each reading
rests on (#81): every `Services` item carries `status`, `rules` and `lines`, every entry
with `printed` a `correction`, and the day a top-level `Basis`. On request it serves a
see's calendar, `see="etchmiadzin"` (#171); with no `see` nothing of it runs.

Without `see`, nothing else in the response changes in 1924–2532 but:

- two readings, Easter−19's Isaiah and Abgar's Isaiah on the Tuesdays the Second Volume
  gives him Theodosius's Book and Gospel, on 853 days (37) (Changed, below);
- the Second Volume row's `Note`, on 727 days (none in 2001–2027; Fixed, below);
- `Source`, on 12 of those days, which now serve the row (none in 2001–2027; Changed,
  below).

On every other day, in both languages, dropping `Psalms`, `OfficeGospels`, `Basis`, their
items and the new keys gives 3.0.0's response. A day-by-day comparison of 3.0.0 with this
release found exactly these differences, and `tests/test_basis.py` holds the last step to a
recorded sweep. Past 2532 a few more days change (Changed and Fixed, below). Counts are for
1924–2532, with 2001–2027 in parentheses, and are per language: `en` and `hy` serve the
same items.

### Upgrading from 3.0

3.1.0 removes and renames nothing: no key, no `type` value, no observance id. A client
written to the README's forward-compatibility rules keeps working. Check these:

- **Skip a `Services` item whose `type` you do not know.** The new types are `psalm`
  (into `Psalms`) and `office_gospel` (into `OfficeGospels`). A Sunday with no `morning` group
  gains one for its office Gospels, ahead of the others (15,459 Sundays, 686), so find a
  group by its `id`, not by its position.
- **New keys.** The top-level `Psalms`, `OfficeGospels` and `Basis`; `status`, `rules` and
  `lines` on every `Services` item; `correction` on every `ReadingsRefs`, `Psalms` and
  `OfficeGospels` entry. `See` is served only on a `see` request. A client that rejects
  unknown keys must accept them.
- **Two readings change their span** on 853 days (37): re-sync a stored reading for those
  days (For bahk, below).
- **Don't key on a `Note`'s text.** It changes on 727 days (none in 2001–2027).
- **A `Basis` entry's `text` is English under `language="hy"` too** (`text_language: "en"`).

### For bahk

bahk main still pins `armenian-lectionary>=2.1.0,<2.2.0`, so it takes 2.2.0 to 3.1.0 at
once: the 3.0.0 section's For bahk applies first. On top of it:

- **Skip a `Services` item whose `type` you do not know.** A client that loops over
  `items` and assumes every item is a `reading` or a `non_scripture_reading` breaks: most
  days now have `psalm` items, 475,270 in all (21,070).
- **`Psalms` is a new top-level list**, `[]` on a day that sings none. Its entries have
  `ReadingsRefs`' keys, with `kind` `psalm` or `mesedi`, plus `extent` and `cue`. They are
  not readings: do not persist them as `Reading` rows.
- **Only a rubric's reread shares an index.** Where a rubric reads another service's
  psalm again, the item has that psalm's `index` and `basis: "reread"`, as a repeated
  reading does: 5,123 items (228). A psalm the print cues again is a new entry: Ps 46:6 is
  three entries on 2026-05-15, and Ps 41 two in the Absolution of 2026-04-02.
- **`alignment` follows `language`** here too: KJV ranges under `en`, Nor Ejmiatsin's
  under `hy`.
- **Psalm 151 is in no English Bible.** Under `en` its range is in the 1895's own
  numbering (`numbering: "grabar"`, `PSA 151:1-7`, fit `exact`), as the Song of Songs'
  chapter 9 is: do not fetch it from the KJV.
- **Under `hy`, `alignment` is `null` for Psalm 113:11** (the Hebrew 115:3; 3,654 items,
  162). The copy of Nor Ejmiatsin the alignment is made from (bahk's `bible_hy`) lost the
  verses where its source starts the count again inside a chapter: the Septuagint's
  9:22–39, 113:9–16 and 151:2–6, which the edition itself has. What is left of them is
  9:21 and 113:8, each holding the first restarted verse in its text, and 113:9–18, which
  hold the Hebrew 115:9–18. So the whole Psalms 9, 113 and 151 get the nearest ranges, fit
  `approximate`.
- **Two psalms rest on an inferred rule**, with `basis: "inferred"`:
  [IR-9](docs/sources/inferred-rules.md#ir-9), the Nativity fast's Monday to Friday Midday
  psalm, on 2,612 days (118), and [IR-28](docs/sources/inferred-rules.md#ir-28), Great
  Thursday's Absolution opening with Ps 50:3, on 609 days (27).
- **New keys, all additive** (#81): `status`, `rules` and `lines` on every `Services`
  item; `correction` on every `ReadingsRefs`, `Psalms` and `OfficeGospels` entry, right
  after `printed`; the top-level `Basis`. `readings_from_refs` copies the span keys by
  name, so nothing bahk persists changes. `Source`, `Confidence` and `Note` keep their
  3.0.0 meaning and, except the Second Volume row's `Note` (Fixed, below), their text.
- **Two of 3.0.0's reserved names are now served.** The item key reserved as `rule` is
  served as `rules`, a list, since one item can rest on two rules (an Andastan reading at a
  morning office rests on IR-13 and IR-15), and `lines` as reserved. `Psalms`, reserved
  too, is the top-level list above. `Calendar` stays reserved.
- **Two readings' spans change.** On the Tuesday of Lent's fifth week (Easter−19, 609 days,
  27) Isaiah 8.5-10 is now Isaiah 7.10-8.10, and on Abgar's Tuesday in 14 Second Volume
  sections (244 days, 10) Isaiah 45.1-3 is now Isaiah 45.1-2 (Changed, below): a `Reading`
  stored for those days under the old span, and a passage cached for it, are stale. The
  day's name, ids and `Source` (`validated-table`) do not change.
- **`OfficeGospels` is a new top-level list** (#85, #128), `[]` on every day but a Sunday,
  and its items, of type `office_gospel`, are in the `morning` group: 46,017 items (2,040).
  A Sunday with no `morning` group gains one, ahead of the others: 15,406 Sundays (684)
  that had only `midday`, and 53 (2) that had `midday` and `evening`. Like `Psalms`, they are
  not readings: do not persist them as `Reading` rows. Their text is cited by line only.
- **`Basis[].text` is English under `language="hy"` as well**, with
  `"text_language": "en"`: no case has its Armenian text yet. Show it as English, or not
  at all, in an Armenian view.
- **`Note` and `Source` change past the reference years.** The Second Volume row's `Note`
  is reworded on 727 days (none in 2001–2027), and 12 of them now serve the row (`Source`
  `second-volume-cycle`, once `first-volume-cohort`; none in 2001–2027). A
  `Feast` or cache keyed on either is stale there.
- **Past 2532 some readings, ids and `Source`s change** (Changed and Fixed, below), which a
  `MIN_YEAR`–`MAX_YEAR` sweep (to 9998) sees: February 4 and 6 of an Easter April 25 leap
  year (24 days) and January 12 on the Barekendan of the Catechumens in type Բ (56 days)
  read other readings, and February 5 of an Easter April 25 leap year drops
  `abraham_and_khoren_moneyless` from its `ObservanceIds` (12 days).
- **`see` is opt-in.** bahk passes none, so nothing of it is served and no response has a
  `See` key.

### Added

- `docs/sources/reading-cycles.md`, the reading cycles (#147, #166), and inferred rule IR-27 (proposed 2026-12-27; adopted 2026-12-30, below); nothing served changes.
- `dev/reading_cycle_coverage.py`, and in `reading-cycles.md` the coverage it measures (the share of served readings in a series per season, and the skipped passages no day reads) and each interval's length as the Second Volume prints it per year letter (#147, #173); nothing served changes.
- `Psalms` and the `psalm` item (#88, #167; README, "`Psalms`: the psalms sung in each service").
  Psalm items per service: Midday 319,449 (14,163), evening 75,516 (3,348), morning
  42,547 (1,885), the absolution of penitents 12,180 (540), night 9,744 (432), the
  lamplighting 5,481 (243), the Crucifixion 4,872 (216), the Burial 1,827 (81), the
  washing of feet 1,218 (54), the elevation of the Cross 1,218 (54), the blessings of water
  and of grapes 609 (27) each.
- `docs/sources/psalm-cues.tsv`, the register of the print's psalm and Մեսեդի cues (896
  rows), and its projection `armenian_lectionary/data/psalm_cues.json` (`python -m
  dev.print_pass.psalms`, `--check`): 792 entries, of which 757 are sung on some day. 31
  are placed nowhere, 29 Մեսեդի and 2 psalms of printed days whose own service reads
  nothing there; 4 are placed only on printed days no kind of day is paired with. 9 are
  served with `check` `review`: 6 at Ps 37:22, whose Nor Ejmiatsin start no neighbour
  confirms, and 3 whole psalms of a course (9, 113, 150). The evening psalm «Վասն
  այսորիկ» (p505.035–036) is decided as 44:8, mid-verse (KJV 45:7, Nor Ejmiatsin 44:8),
  on 609 days (27): the cue's words are in 44:3 and 44:8, the day's Alleluia reads «Վասն
  այսորիկ էօծ» (p505.024–025), and the Ճաշոց prints the evening's first psalm as 44:8
  (PDF p502.038–041) and the Alleluia as 44:8 (PDF p501.028–031; #169).
- Psalm rows in `docs/sources/reading-services.tsv` (`item` `psalm`, and `at`, the reading
  each is sung before or after) and `psalms` in `reading_services.json`.
- Inferred rules IR-9 and IR-28 in `docs/sources/inferred-rules.md`. IR-28 (adopted
  2026-12-27): the Absolution's «Սաղ. թիւ, Ողորմեա ինձ աստուած» (p474.093), which prints
  no number («թիւ» is a rubric word, as at p475.068), is Ps 50, which the same rite sings
  with that refrain at p475.050.
- `tests/test_psalms.py`, and `tests/data/psalm_verse_counts.json` for its bounds
  (`python -m dev.print_pass.psalms --verse-counts`).
- `OfficeGospels` (#85, #128, #168): the Sunday morning office's Myrrhbearers' and Healing
  Gospels, from the Ժամագիրք, as a top-level list and items of type `office_gospel` in the
  `morning` group (the Myrrhbearers' first, the Healing last). One of each a Sunday, by the
  tone (`Mode.Number % 4`: 1 John, 2 Luke, 3 Mark, 0 Matthew); the Myrrhbearers' Gospel's
  burial part in Lent and resurrection part from Easter through Pentecost. The Healing
  Gospel gives way on the dominical feasts (printed) and, by inferred rule IR-32, to any
  morning Gospel the Տօնացոյց prints for the day and on the feasts of the Cross. Each entry
  has `ReadingsRefs`' keys and alignment, then `id`, `extent`, `source` (the book the
  passage is printed in, `zhamagirk` or `tonatsooyts`) and `text_lines`; citations only,
  never text. 1924–2532: 30,558 Sundays read a Myrrhbearers' Gospel (Easter and the Bun
  Barekendan, 1,218, cite it as a reading already) and 15,459 a Healing Gospel. Inferred
  rules IR-29 (the tone key), IR-30 (Matthew's Lenten burial part is 27.57–61), IR-31
  (Pentecost keeps the Fifty Days' form) and IR-32, adopted 2026-12-27. `ReadingsList` and
  `ReadingsRefs` do not change on any day; a Sunday with no `morning` group gains one,
  ahead of the others (15,459 Sundays, 686). Register `docs/sources/office-gospels.tsv`, projected to
  `armenian_lectionary/data/office_gospels.json` by `python -m dev.print_pass.office_gospels`.
- **The basis of each reading** (#81, #174; README, "`Basis`: what each reading rests on";
  design `docs/sources/basis-design.md`). Every `Services` item, of every type, carries
  `lines` (the print's lines it rests on: its own, its rubrics, its day's heading, and the
  Second Volume row on a day the Second Volume lays down), `rules` (the inferred rules it
  rests on, in any facet) and `status` (`printed` 1,332,298 items (59,070), `inferred`
  163,326 (7,239), `provisional` 249 (10)). `correction` gives the print's number where a
  misprint or a decision is served otherwise: misprints on 70,081 reading entries (3,107)
  and 7,308 psalm entries (324), all `printed`, and decided numbers (`how: "decided"`) on
  3,045 (135) `printed` and 1,218 (54) `inferred`, where another book settles the number;
  an inferred correction makes the item `inferred`. `Basis` lists the day's cases from
  `docs/sources/basis-cases.tsv`: 62,360 days (2,755) have one, a `rule` entry on 58,990
  (2,615), a `print` entry on 4,282 (192) and a `conflict` entry on 4,995 (212); the
  other 160,074 days (7,106) are served from the print alone, `"Basis": []`. Every
  adopted inferred rule that bears on a served day is now named on it (but IR-0 and IR-6,
  on which no served day rests), including the ten the response never named: IR-2
  (3,184 days), IR-12 (356), IR-15 (7,917), IR-18 (521), IR-20 and IR-21 (609 each), IR-22
  (2,433), IR-25 (12,340, every tier but its printed first, which is a `print` entry on
  1,626, and including tier 4, the weekly fast a Barekendan keeps, on 171), IR-27 (348)
  and IR-34 (266).
- **The `Basis` texts are English only in 3.1.0.** No case has its Armenian text yet:
  under `language="hy"` every `Basis` entry serves the English `text`, with
  `"text_language": "en"`. Nothing is machine-translated. Every other key of the entry is
  the same in both languages.
- `docs/sources/basis-cases.tsv`, the register of the cases a `Basis` entry names (#174; 71:
  6 `print`, 48 `rule`, 17 `conflict`), each with its lines, its days in 1924–2532 and its
  explanation (English only: its `hy` column is empty in 3.1.0), projected to `armenian_lectionary/data/basis_cases.json` by
  `python -m dev.print_pass.basis` (`--check`, `--counts`, `--days`).
- **The `see` parameter** (#171, #175; README, "`see`: a see's calendar"; design
  `docs/sources/traditions-design.md`). `see="etchmiadzin"` (engine) and
  `/readings?see=etchmiadzin` (API) serve the Etchmiadzin Օրացոյց's Liturgy readings and
  fast marks in its twelve editions with readings (2013–2016, 2019–2020, 2022–2027) and
  2017–2018 (fast marks only), and in the 131 other years of 1924–2532 whose year type
  (Easter's date and leap year) a held edition has, read from the nearest such edition:
  143 years with the see's readings in all (145 with 2017–2018's fast marks). Only the calendar's Liturgy list is read (not a rite's or the
  evening's readings); a list that is the whole day's readings of several offices in
  their order (Eastertide, Great Thursday) is read for its Midday part only, the other
  offices staying the print's; elsewhere a listed reading the default reads at a later
  office moves to Midday. For 2020 the see's **Տօնացանկ**, its list of every day's
  readings (#184), serves the 241 days the 2020 Օրացոյց prints none on, in 2020 and the six
  years projected from it (edition `etchmiadzin-2020-tonatsank`, lines `T2020:p…`; the
  Օրացոյց keeps its own days and the fast marks; its questions decided by the
  maintainer on 2026-12-30: `docs/verification/tonatsank-etchmiadzin-2020.md` §7). Over 1924–2532 it changes the readings on 1,327 days (123 in the held years; 84 and
  12 of them the Տօնացանկ's) and a fast mark on 165 (15: Lazarus Saturday and
  2013-02-14), and drops 1,458 readings (136). Observance names do not change. The response gains `See`, a `Basis` entry of `kind` `calendar` on every day,
  items with `basis` and `status` `calendar`, `Source` `oratsoyts` with a `Note` on a day
  whose readings changed, and `correction.how` `calendar-misprint` on a reading the
  calendar misprints in its own year. `antelias`, its alias `cilicia`, and
  `constantinople` are refused (a `ValueError` in the engine; HTTP 400 from the API, whose body
  lists the served sees under `supported_sees`) until their data ships. The package exports
  `SUPPORTED_SEES`, the sees it serves (`("etchmiadzin",)`). **With no `see` every
  response is unchanged**, byte for byte, on every day of 1924–2532 (en) and 2001–2027
  (hy).
- `docs/sources/oratsoyts-serve.tsv`, the see register (#175, #184; 1,727 rows: per edition its PDF's
  SHA-256, printed days and pages, 1,656 citation rows (219 of them the Տօնացանկ's, `T20`),
  11 rubric rows and 15 fast rows;
  citations, classes and the class record's notes, brief quotes among them, never the
  publisher's text), drafted by `python
  dev/oratsoyts_serve.py --draft DIR --tonatsank T20` from the maintainer's copies
  (`--check-draft DIR`; the Տօնացանկ read by `dev/tonatsank.py`; a citation that is the
  print's outer bounds of a set of excerpts stands for all of them, so the Holy
  Forefathers drop nothing)
  and projected to `armenian_lectionary/data/see_overrides.json` (`--check`; `--counts`
  prints the counts above). `dev/oratsoyts_pdf.py --pages` marks each PDF page, and
  `dev/verify_oratsoyts.py` gives each parsed day its `page`.
- Alignment rows for the seventeen spans only the see serves (#175; `print-alignment.tsv`, line
  empty; `dev/print_pass/align.see_spans`), so no see reading serves `alignment: null`.
- `tests/test_sees.py` (#175).
- `docs/sources/second_volume_feast_rows.tsv`: the Second Volume's printed row for
  February 14, April 7, September 8, November 21, December 9, 23 and 29 in each year type
  (237 rows), the rows `Basis` cites that no laydown row holds (#174).
- `tests/test_basis.py`, and `tests/data/basis_prebuild_digests.json`, the per-year
  digests of the responses before #81 that it holds the stripped responses to (#174).
- **Inferred rule IR-33**, the keep-readings rule (maintainer, 2026-12-22; #180): a reading the
  source serves on a day whose print does not give it is kept, unless the print drops it
  or reads it inside another of the day's readings. It keeps the virgins Nune and Mane's
  Song of Solomon 3.1-4 (609 days, 27), whose item is now `inferred` with `rules:
  ["IR-33"]` and cites only the Midday's rubric and the day's heading (p509.022,
  p509.019), not p509.024-025, which prints 8.14 and the Armenian addition; the day's
  `Basis` has the case `IR-33.nune-and-mane-song`.
- **Inferred rule IR-27 adopted** (maintainer, 2026-12-30, option (a); #189): in the week an
  eight-week Holy Cross interval adds, the Wednesday and Friday read the Assumption's
  fourth-week pair (p527.030–036, p527.042–047). No reading changes: its 174 Wednesdays and
  174 Fridays (16 days in 2001–2027) keep their `Source` and `Confidence`, as IR-12's do;
  their `Basis` has the case `IR-27.added-holy-cross-week`, and the pair's items name
  IR-27 in `rules` (`engine._find_ir27`).
- **Inferred rule IR-34** (maintainer, 2026-12-30; #189): in a winter longer than the print's own
  weeks after the Nativity octave, a Wednesday or Friday reads the pair of the week its
  Second Volume section borrows from after Vardavar only once the three numbered pairs
  after the octave are spent. In 1924–2532 it changes no reading: its 266 days (12) keep their
  `Source` and `Confidence`, their `Basis` has the case `IR-34.borrowed-week`, and the
  pair's items name IR-34 in `rules` (`engine._find_ir34`). Past 2532 it changes 24 days
  (Changed, below).
- **Docs.** Design notes for the psalms (`docs/sources/psalms-design.md`, #152), the basis
  of each reading (`basis-design.md`, #165) and a see's calendar (`traditions-design.md`,
  #161). The Etchmiadzin 2020 Տօնացանկ compared with the engine day by day
  (`docs/verification/tonatsank-etchmiadzin-2020.md`, its register and
  `tonatsank-classes.tsv`, read by `dev/tonatsank.py`; #178): none of its classed citations
  is the engine's error by the print. A draft register from the Etchmiadzin calendars'
  headings to observance ids (`docs/verification/see-observance-names.tsv`, drafted by
  `dev/see_observance_names.py`; #183), for review: nothing is served from it, and a `see`
  still changes no observance name.

### Changed

- **February 4 and 6 of an Easter April 25 leap year read the Cyprian week's pair** (IR-34,
  adopted 2026-12-30; #189). Section Ք borrows the First Volume's weeks after Vardavar «Ի Թադէոս
  առաքելոյս սկսեալ» (p638.054–059); the three numbered pairs after the octave are read by January
  30, so the fourth Wednesday and Friday read the Cyprian week's: 1 Corinthians 2.12-3.10
  and Matthew 18.15-22 (p517.077–083) on February 4, 1 Corinthians 5.9-6.10 and Matthew
  18.23-35 (p518.023–028) on February 6. They served the Maccabees week's pair, the
  validated table's keys for Easter−74 and −72 replayed, which the days read again on
  February 11 and 13 (p519.017, p519.035). Now `Source` `first-volume-continua`,
  `Confidence` `inferred-rule`, with IR-34's `Note` and `Basis` case
  `IR-34.borrowed-week`, served by `_tier_second_volume_row` (`_borrowed_weekday`). 24
  days in 12 years, 3784 to 9880; none in 1924–2532.
- **January 12 on the Barekendan Sunday of the Catechumens reads both sets** (IR-4,
  widened; maintainer, 2026-12-30; #182). In type Բ (Easter−70 on January 12) section Բ names the
  Barekendan and the seventh day of the octave on the Sunday and gives no order of readings
  (p560.026–028), as Ա does on January 11 and Գ on January 13. The day served the seventh
  day's three alone; it now serves them (John 1.35–51, Romans 1.1–7, Luke 2.1–7), then the
  Barekendan's Isaiah 61.10–62.9, 2 Timothy 2.15–26 and John 6.15–21 at Midday, `Source`
  `generative-composite`, `Confidence` `inferred-rule`, with IR-4's `Note` and `Basis`
  case `IR-4.seventh-day-on-barekendan`. 56 days, the first 2600-01-12; none in 1924–2532.
- **Nine more printed pre-Lent cohort rows are in the Second Volume laydown**
  (maintainer, 2026-12-30; #185): Sargis joined to the Atomians on their Monday in sections Ա,
  Բ and Գ (p557.026–029, p560.038–041, p562.015–018), the Atomians with Mark in Ճ and Մ
  (p597.046–048, p599.042–043), the Ghevondians on Mark's Monday in Ճ (p597.049), the
  Atomians with the Sukiasians in Պ and Ջ (p613.004, p615.033–035), and Sahak on January 31
  in Ն (p603.064–066). The engine already served each of these days as printed, so no
  reading, name or id changes on any day to 9998. The rows' line ids are now in the day's
  `Basis` and its `Services` items' `lines` (on the row's own canons' items, below), on 139 days of 1924–2532 (10 of 2001–2027);
  `Source` becomes `second-volume-cycle`, with its `Note`, on five dates:
  - January 19 with Easter March 22, and January 21 with Easter March 24 (6 days of
    1924–2532);
  - February 15 in a leap year with Easter April 16 (6; the first 2028-02-15);
  - past 2532, January 20 with Easter March 22 in a leap year, or with Easter March 23 in
    a common one.

  These year types have no cached year. The cohort's own label for these dates also
  names Mark, and a later overlay drops him, so the Second Volume's tier serves the
  row. In the other uncached cells the day keeps its `Source`, because the tier below
  already serves the row's name and readings: the cohort on Մ's February 7, and the
  validated table on Պ's February 13 in a leap year with Easter April 15 (the row tier
  leaves every February 13 to the tiers below). `engine._SECOND_VOLUME_FEAST_CANONS`
  gains `ghevond` (p465.042–057).
- **116 more printed Second Volume rows are in the laydown** (maintainer, 2026-12-30; #188): the
  saints the First Volume's grid and rubrics do not place. In five sections Thomas is
  alone on August 26, James and Simon on September 2 (reading the Tuesday of St. James's
  fast, by the rubric) and the Council of Nicaea on September 9. In the Advent weeks:
  - the joined Mondays: Gennaro with Hakovik, Juliana with Abraham and Khoren or with
    Indes, Ignatius with Theopemptus, and Abraham and Khoren with Asdvadzadour on
    December 22;
  - the Tuesdays after them: Cornelius, Menas, the Fathers of Egypt, Abgar;
  - Gregory and Nicholas on November 25, Nicholas and Gregory on December 5, and Basil on
    December 22.

  Also John the Forerunner on the Saturday after the Fast of the Catechumens in sections
  Բ and Գ (p560.034–035, p562.011–012). The engine already served each of these days as
  printed, so no reading, name, id, `Source` or `Confidence` changes on any day to 9998 in
  English, or of 2001–2027 in Armenian.
  The rows' line ids are now in the `Services` items' `lines` on 1,967 days of 1924–2532
  (87 of 2001–2027), and in IR-2's `Basis` entry on 1,010 of them (46).
  `engine._SECOND_VOLUME_FEAST_CANONS` gains the 14 canons that head the new rows.
- `docs/sources/reading-services.tsv`'s `rule` column, which holds the served basis, is
  `basis` (#174), as in the other registers, and the register gains `rules` (the inferred rules a
  row rests on, which its `note` names; a psalm row's add IR-13 or IR-14 as its basis
  says) and `correction` (`how status` where the row's served number is not the print's).
  `non-scripture-readings.tsv` gains `rules`. `reading_services.json`,
  `non_scripture_readings.json`, `office_gospels.json` and `psalm_cues.json` carry each
  item's `rules`, `lines` and correction.
- The Bun Barekendan no longer sings Ps 4:7-8 «Նշանեցաւ» (p466.040) at the head of its
  Midday (609 days, 27; #176). The print gives it before the uncited Gospel of the Crucifixion
  (p466.039–043), which is not served, and names no service there; the night office is
  inferred from the Kanonaglukh before it (p466.020) and the Blessing «Ահ.» after it
  (p466.044). With no night reading to be sung with, it had fallen to the Midday by
  IR-14's default. `psalm-cues.tsv` declines it
  (`psalms.DECLINED_CUES`) until that Gospel is served with it, after 3.1.0 (#85). IR-14
  is now on 7,051 items (315) on 2,612 days (117).
- **The Holy Forefathers' 1 Samuel is IR-21's excerpts, not a misprint** (maintainer,
  2026-12-29; #180). The print gives one run, «ԺԵ. 34 … վ. ԺԶ. 13. յարիմաթեմ» (p518.016–017), with
  no excerpt note; its line is taken to refer to the Ճաշոց's excerpted reading, 15.34-35 and
  25.1, and 25.1 is inferred from the Ճաշոց, not printed. On its 609 days (27):
  `1 Samuel 15.34-35`'s `correction` is `null` (it was an inferred misprint), and the
  `1 Samuel 25.1` item cites p518.016-017, its rubric and the day's heading (it cited no
  line, or only the Second Volume row). Nothing else served changes. The errata's §1 drops
  the row, so the print had 116 misprinted citations (117 with Isaiah 8.5-10, below); `text.MISPRINTS` and
  `INFERRED_MISPRINTS` lose it (the latter is gone: every misprint's correction is
  `printed`), `serve.EXCERPT` gains the line (a `print-serve.tsv` row, rule `excerpt`), and
  `print-citations.tsv` matches 15.34-35 to it as `same start`.
- `docs/verification/oratsoyts-classes.tsv` classes the calendars' 1 Samuel 15.34-16.13
  `numbering`, as the Genesis beside it (the print's own citation for IR-21's excerpts;
  maintainer, 2026-12-30; #180), not `tonatsooyts-misprint`. In `oratsoyts-cross-edition.md` the
  twenty editions then copied 44 Տօնացոյց misprints (16 in Constantinople 2021; 51 and 17
  with Isaiah 8.5-10, below) and print 380 citations in another numbering.
- **Lent's fifth Tuesday (Easter−19) reads Isaiah 7.10-8.10** (maintainer, 2026-12-30; #187;
  ST-23, reversing the decision of 2026-12-19 behind 3.0.0's Isaiah 8.5-10). The print's
  «Ը. 5 … վ. 10» (p469.091–092) is a misprint for «Է. 10»: its incipit «Եւ յաւել տէր» is
  7:10's words, as the print gives 7:10 at p523.022 and p550.050, its explicit closes 8:10,
  and the 1967 Ճաշոց reads 7:10-8:10 on the same Tuesday, under the same Mesedi. On its 609
  days (27) `ReadingsList` and the entry's `citation`, `printed`, `start_chapter`,
  `start_verse`, `ranges` and `alignment` are Isaiah 7.10-8.10 (KJV and Nor Ejmiatsin
  ISA 7:10-8:10, `exact`), and its `correction` is a `misprint` (`status` `printed`, `as_printed` Isaiah 8.5-10, p469.091-092); the
  `Services` item and its psalm are unchanged. Nothing else changes, under `see` too. The
  errata's §1 has 117 misprints (`text.MISPRINTS`); `print-serve.tsv` loses the row, so
  `print_citations.json` has 86 substitutions. The Օրացոյցներ that print 8.5-10 (Antelias
  2020–2025, Constantinople 2021) now copy a Տօնացոյց misprint: the twenty editions
  disagree on 682 of their 4,384 printed days, and 51 of their 847 classed citations are
  copied misprints (17 in Constantinople 2021). The Etchmiadzin 2020 Տօնացանկ's 7.10-8.10
  (03-24) is served as listed, no longer a `question`.
- **Abgar's moved Tuesday reads Theodosius's Book and Gospel** (maintainer, 2026-12-30; #190;
  printed, no inferred rule). Where the Second Volume moves Abgar from his Saturday to a
  Tuesday, 14 of the 20 sections add «Գիրք և աւետարան Թէոդոսինն են», "the Book and Gospel
  are Theodosius's" (Լ p583.078, Խ p586.013–014, Ծ p588.011, Ղ p596.082, Մ p601.009,
  Յ p603.009, Չ p612.009, Պ p614.018–019, Ջ p616.071, Ռ p618.081, Ր p629.055,
  Ց p632.017, Ւ p634.083, Փ p637.051). Theodosius's canon (p461.017–031) differs from
  Abgar's (p547.065–078) only in Isaiah: 45.1–2 (p461.026) for 45.1–3 (p547.074). On those
  244 days (10: 2001, 2004, 2006, 2007, 2010, 2011, 2012, 2017, 2021, 2022), December 4,
  5, 6 or 21, `ReadingsList` and the Isaiah entry's `citation`, `printed`, `end_verse`,
  `ranges` and `alignment` are Isaiah 45.1-2, and the reading items' `lines` are
  Theodosius's (p461.017–031) beside the row's. The psalm stays Abgar's (Ps 20.2,
  p547.070): the rubric names the Book and the Gospel only. The day's name, ids, `Source`,
  `Basis` and the items' `status` are unchanged. The six sections that move him without
  the rubric (Դ, Ե, Զ, Է, Ի, Ճ) and his Saturdays keep his own. The laydown gains a
  `reads` column (the record's fifth element in `second_volume_cycles.json`), served by a
  post-pass in every year type. sacredtradition.am has Abgar's canon on the 10 cached
  days (`dev/source_corrections.SECOND_VOLUME_READS_DAYS`, the register's 15th reading
  correction). No calendar serves 45.1-2 on his day: Antelias 2020–2026 prints
  «(Գիրք եւ Աւետարան Թէոդոսինն է)» on every Abgar day yet cites 45.1-3, as Constantinople
  2021 and the Companion (2021-12-21) do; the 1967 Ճաշոց's Theodosius ends at 45:2
  (Ճաշոց PDF p48.034). The twenty Օրացոյցներ now disagree on 685 of their 4,384 printed
  days, and 215 of their 850 classed citations are the publisher's practice. Under
  `see=etchmiadzin` the same Isaiah 45.1-2 is served: the held 2017 and 2022 print no
  readings on the day (`status` `silent`, in 2022 and the 14 years projected from it), and
  the other days fall in year types with no held edition that prints readings
  (`not-held`); the see's counts do not change.
- **The README has a newcomer's path** (#196): a "Start here" table and contents, the
  Armenian lectionary in brief with a glossary of its terms, what this project adds, where
  the errata, decisions and checks are kept, tables of the parameters and the response keys,
  and a checklist for using the engine in another project.

### Removed

- **Dev tools of the sacredtradition.am era that nothing runs any more** (#191). The project is
  moving fully off that site, and these are either fetchers or one-off investigations
  against its cache that no build, test, CI step or documented procedure runs. Nothing
  served changes. They stay in git history.
  - `dev/fetch_reference.py` and `dev/bulk_fetch.py`, which fetched the English cache
    `dev/reference_data/` from sacredtradition.am. The cache is never re-fetched.
    `dev/fetch_translations.py` stays: it rebuilds the Armenian maps offline from
    `dev/reference_data_hy/` and fetches nothing.
  - `dev/residue_classifier.py`, which tallied the engine against the cache. It repeated
    `dev/compare_app.py` and `tests/test_full_dataset.py`, and no longer ran on the raw cache.
    The reports that cited it now point to those two.
  - `dev/composite_probe.py`, `dev/continua_probe.py` and `dev/embedded_diag.py`, probes
    from the 2026-06 winter-hinge work, and `dev/WINTER_HINGE_PROGRESS.md`, that work's
    handoff note.
  - `dev/second_volume_resolve.py`, a one-off measurement of the Second Volume against
    the cache, superseded by `docs/sources/second_volume_laydown.tsv`.
  - `dev/observance_name_review_atomic.py`, a one-saint-per-row view of
    `dev/observance_name_review.tsv` built from the cache. A glued row is reviewed through
    its canons' own rows: most (12) name their halves in `component_ids`, and six
    merged-day rows, among them those recomposed by hand, have none.
- **The Second Volume tools of the English-translation era** (#192). The Second Volume is now read
  from `docs/sources/second_volume_laydown.tsv`, built by `dev/build_cycles_from_laydown.py`;
  these read grabar-ocr's old English translation instead. Nothing served changes. They stay
  in git history.
  - `dev/build_second_volume_cycles.py`, the superseded generator of
    `second_volume_cycles.json`, which would have overwritten the laydown's artifact if
    run, and `tests/test_parser.py`, which tested only its English-name matching. The
    release workflow's cache-free tests run `tests.test_second_volume_cycles` in its place.
  - `dev/second_volume_index.py`, which built and checked
    `docs/sources/second_volume_index.csv` against the translation. The CSV is complete
    and stays; `docs/sources/second_volume_index.md` keeps the preface's rules, the CSV and
    the durable findings, without the earlier derivation's coverage, resolution and build.

### Fixed

- **A Second Volume row's lines are on its own canons' items only** (#186, #193; basis-design
  decision 11: an item's `lines` say why it is read today). February 13 also reads the eve
  of the Presentation (p462.050–083) beside the saint the row names, and the row's line ids
  were on the eve's items too. Now they are on the saint's items only, and the eve's keep
  their own lines: the Ghevondians in Ճ (p597.049; Easter April 9, and April 8 in a leap
  year), the Atomians and Sukiasians in Պ (p613.004; Easter April 16, and April 15 in a
  leap year) and Thaddeus and Sandoukht in Փ (p636.015–016; Easter April 25). 51 days of
  1924–2532 (4 of 2001–2027: 2006, 2012, 2017 and 2023) lose the row's lines on their 8
  eve items. A row that joins two canons both read (Cyricus with Gordius), or whose
  rubric reads another canon's Book and Gospel (Abgar's moved Tuesday), still cites the
  row on all the day's items. Nothing else changes.
- **The Second Volume row's `Note` no longer names the validated table** (#186, #193). It said
  "No year of this type is in the reference calendar, so the printed line is served in
  place of the validated table's entry for the day"; on 121 of its 727 days in 1924–2532
  the tier below is the pre-Lent cohort, and on 16 (April 7 with Easter April 22) the
  Annunciation composite. It now says "No year of this type was checked against the
  reference calendar, so the printed line is served in place of what the engine would
  otherwise serve for the day." The `Note` changes on those 727 days (none in
  2001–2027); nothing else does.
- **February 5 in a leap year with Easter April 25 keeps the Holy Forefathers alone** (#179), as
  section Ք prints it (p639.001–009). The Աբրահամու in the Forefathers' list is the
  patriarch, and the laydown row had added Sts. Abraham and Khoren with Cosmas and Damian,
  who are kept on November 18 that year. Only the name, `ObservanceIds` and `Observances`
  change; the readings do not. 12 days, the first 3784-02-05; none in 1924–2532.
- **Four propers cite their own printed lines** (#181). Each of these prints the same readings as
  another day, and their `Services` items cited that other day's lines:
  - St. Stephen cited the second day of the Nativity (p458.063); his own is p548.048.
  - St. Jeremiah cited the seventh day of Pentecost (p506.012); his own is p525.034.
  - The Twelve Doctors cited Athanasius and Cyril (p461.071); theirs is p539.034.
  - Gregory the Wonderworker cited Barlaam, Anthimus and Irenaeus (p535.036); his own is
    p544.001. This includes his joined day with Nicholas.

  `services.OWN_DAYS` now pairs each with its own rows. The readings, services and `Basis`
  are unchanged.
  - Only the items' `lines` change, on 2,371 days (104).
  - Each psalm item now has the cue its proper prints. Stephen's is «Սաղ. Ե. Տէր որպէս
    զինու», not «… կց. … փոխ. Բանից իմոց». Jeremiah's is «Սաղ. ԼԹ. Եհան զիս», not «… փոխ,
    Համբերելով». Gregory's is «սաղ. ՃԼԱ. Քահանայք քո», after «Ճաշու».
  - On the 108 days (3) of `gregory_and_nicholas_wonderworkers`, the items carry IR-2 and
    `status: "inferred"`, as that day's `IR-2.first-canon` entry already says.

## [3.0.0] — 2026-12-27

The engine serves the printed Տօնացոյց (Jerusalem, 1915): its citations, each reading's
service, and the readings, names and fast marks that a full sweep of Volume I against the
print corrected. Each citation is served at the range of the 1895 Grabar Bible that the
print's words give, and `ReadingsRefs[].alignment` gives the ranges to fetch the text by,
in the KJV's numbering (`en`) or Nor Ejmiatsin's (`hy`). English book heads follow the NKJV.
Nine observance ids are renamed and five merged, and the package ships the map.

Day counts are for 1924–2532, with 2001–2027 in parentheses, from a day-by-day comparison of
2.2.1 with this release in both languages.

### Upgrading from 2.x

Every item here can break a consumer. What to do:

- **`Readings` is removed.** Use `ReadingsRefs[i]["kind"]` (`old_testament`, `acts`,
  `epistle`, `gospel`) with `ReadingsList[i]`. Acts has its own `kind`; it was in the old
  "Epistle" group. There is no "Other". `kind` is English in both languages.
- **English book heads are the NKJV's**: `Acts`, `Romans`, `1 Corinthians` … `Jude`, 21 heads
  (`armenian_lectionary/book_names.py`). They change in `ReadingsList` and in
  `ReadingsRefs[].book` and `citation`, and `ReadingsRefs` carries them under `language="hy"`
  too; the Armenian `ReadingsList` is unchanged. 205,922 days (9,128) served a long head in
  2.2.1. Re-key anything matched or stored by book string, or map both forms.
- **Citations are the print's, at their 1895 base.** Beyond the book rename, the
  `ReadingsList` strings and `ReadingsRefs[].citation` change on 49,660 days (2,201), or on
  49,069 (2,175) without Great Friday's double spaces made single (see Fixed). The Armenian
  `ReadingsList` changes on 49,069 (2,175). The `ReadingsRefs` spans and `ranges` change with
  them. They are in the 1895 Bible's numbering, not the KJV's: some run past a KJV
  chapter end (John 6.39-72, Luke 8.22-57, Joel 3.9-22, Daniel 3.1-90). **Fetch text by
  `ReadingsRefs[].alignment`, not by the span.** `ReadingsRefs[].printed` keeps the print's
  own citation.
- **`ReadingsRefs` has one entry per `ReadingsList` entry.** The Daniel/Azariah composite of
  January 5 and Great Saturday (1,218 days (54)) is now one reading, `Daniel 3.1-90`, one
  range; no reading has an `Azariah` head. Its English alignment is `DAN 3:1-23` plus
  `S3Y 1:1-68`.
- **A citation may name several ranges** (`Malachi 4.5-6, Malachi 4.4`, the Lamentations and
  Song centos): they are in `ranges`, and the entry's top-level span is `ranges[0]` only.
  8,535 days (378) have such an entry. `ranges` lists the pieces in the 1895's numbering;
  fetch text by `alignment` (the KJV's ranges from an `en` response, Nor Ejmiatsin's from
  `hy`), skipping entries whose `numbering` is `"grabar"`.
- **The Song of Songs has a chapter 9**, the Armenian addition after 8:14, which neither an
  English Bible nor Nor Ejmiatsin has: 3,654 days (162). Its alignment ranges say
  `numbering: "grabar"`. Do not fetch them from any of these sources.
- **Readings are added, dropped and reordered on some days**, so positions shift. A client
  that persists readings by position must re-sync those days. In 2001–2027, 112 days serve
  more readings, 27 fewer, and 104 the same readings in another order (2,546, 609 and 2,346
  in 1924–2532). See Changed and Fixed below.
- **Nine observance ids are renamed and five merged** (table below). Migrate stored ids with
  the shipped map, `armenian_lectionary/data/renamed_ids.json`:

  ```python
  import importlib.resources, json
  renamed = json.loads(importlib.resources.files("armenian_lectionary")
                       .joinpath("data/renamed_ids.json").read_text(encoding="utf-8"))
  current_id = renamed.get(stored_id, stored_id)
  ```

  4,619 days (204) served one of the old ids.
- **`forty_first_day_of_great_lent` is retired, with no successor**, and is not in
  `renamed_ids.json`: Lazarus Saturday is served as `["lazarus", …]`, 609 days (27). Drop a
  stored copy; `lazarus` is already beside it (2.2.1 served both on every one of those days),
  so mapping it to `lazarus` would give `lazarus` twice.
- **Fast marks moved.** `lazarus` is now `is_fast` as well as `is_comm`. The weekly fast is
  no longer served on 1,381 days (60) and is served on 1,218 more (54) (inferred rule IR-25,
  below). On 8 days (0) the Fast of the Catechumens is named on a Nativity octave day. A
  client that cached which days are fasts must recompute.
- **Ids change on days with no rename**: the Sundays after the Nativity are renumbered on
  177 days (0); 11 days (1) put the eve of the Fast of the Catechumens first; 7 days (0) name
  Juliana and Basilla alone; 91 days (14), the April 24s before 2015, drop
  `remembrance_of_the_armenian_genocide` (below). Key on the day's `ObservanceIds` as
  served, never on a cached list.
- **Display names change.** 76 catalog entries change their English name and 18 their
  Armenian name. `Liturgical Day` changes on 42,662 days (1,886) in English and 13,776 (601)
  in Armenian. Key on ids, not names.
- **`Source`, `Confidence` and `Note`** change on 746, 746 and 800 days (32, 32, 35), and
  `Season` on 799 (51). The days that IR-23, IR-24 and IR-4 (January 11) now serve say
  `Source: "generative-composite"`, `Confidence: "inferred-rule"`: 126 + 609 + 4 = 739 days
  (5 + 27 + 0 = 32), each with a `Note` naming its rule.
- **New keys** (`Services`, `NonScriptureReadings`, `Version`, and `ReadingsRefs`' `kind`,
  `ranges`, `printed`, `mid_verse`, `alignment`). A client that rejects unknown keys must
  accept them. The forward-compatibility rules are in the README: skip keys you do not
  know, expect enum values to grow, find a `Services` group by its `id`, not its position,
  and skip an item of `Services[].items` whose `type` you do not know (later types, such as
  `psalm` in 3.1.0, come as new `type` values there, with their content in a new top-level
  list). The names `Psalms` (top level), `rule` and `lines` (on an item) and `Calendar`
  (top level) are reserved for later 3.x additions.
- **To read by service**, a 2.x client loops over `Services[].items`: an item of type
  `reading` indexes `ReadingsRefs`, one of type `non_scripture_reading` indexes
  `NonScriptureReadings`, and an item of an unknown type is skipped.

### For bahk

bahk pins `armenian-lectionary>=2.1.0,<2.2.0`, so it takes 2.2.0, 2.2.1 and 3.0.0 at once.

- **Observance ids:** the nine renames need a data migration in the same deploy as the pin
  bump, [surp-hovhannes/bahk#631](https://github.com/surp-hovhannes/bahk/issues/631).
  The five merged Advent ids are `is_fast` only, so no `Feast` row holds them.
- **`Reading` rows are keyed on `(day, book, span)`, and that key changes on 208,914 days
  (9,261)**: the NKJV heads on most of them, and new spans on 43,678 days (1,936).
  `persist_readings` gets or creates, so the old rows of a re-synced day stay unless removed.
- **Fetch text by `alignment`, in the language of the text.** `alignment` follows the
  response's `language`: `en` gives KJV ranges, `hy` gives Nor Ejmiatsin ranges
  (`numbering: "ne"`). bahk persists spans from an `en` call, and its Armenian text,
  `fetch_armenian` (`hub/services/reading_text_service.py:176`), reads the NE corpus by that
  span. So Armenian text needs the `hy` response's `alignment`, and English text the `en`
  one's.
  - Daniel 3.1-90 (Jan 5, Great Saturday) runs past the KJV's Daniel 3:30. Its English
    alignment is `DAN 3:1-23` + `S3Y 1:1-68`; in NE it is `DAN 3:1-90`.
  - The Song's chapter 9 is `numbering: "grabar"` in both languages. It is in no English
    Bible and not in NE either, so neither API.Bible nor the NE corpus has it.
  - `hub/constants.py` maps `Azariah` to `S3Y`; that head is no longer served.
- **`readings_from_refs`** gets one entry per reading now. To keep storing a cento or
  Malachi 4.5-6 + 4.4 as several rows, iterate `ref["alignment"]`, not `ref["ranges"]`:
  the KJV's ranges from an `en` response, Nor Ejmiatsin's from an `hy` one. Skip an entry
  whose `numbering` is `"grabar"` (the Song's chapter 9). bahk fetches text by the stored
  row, and `ranges` is in the 1895's numbering: rows made from it would fetch the wrong
  verses (Song 1.1-4 is the KJV's 1:2-5) and add Song of Songs 9 rows that neither
  API.Bible nor the NE corpus has.
- **`Readings`** is gone: anything that reads it moves to `ReadingsRefs[].kind`.
- **`lazarus` is now a fast too**, so `is_commemoration_and_not_a_fast("lazarus")` turns
  False.
- **April 24 names the Genocide martyrs only from 2015**, the year of their canonization
  (April 23, 2015; the maintainer's decision, 2026-12-27; #164). On April 24 before 2015,
  `Observances`, `ObservanceIds` and `Liturgical Day` drop
  `remembrance_of_the_armenian_genocide`: 91 days in 1924–2532, 14 in 2001–2027 (the April
  24s of 1924–2014). On 73 of them (12) it was the day's only commemoration, so no
  observance there is `is_comm` any more; the other 18 (2) keep the day's own (in
  2001–2027, Easter in 2011 and the Appearance of the Holy Cross in 2005). Readings are
  unchanged. A `Feast` row bahk made for one of those dates under that id is no longer
  served there; from 2015 nothing changes.
- **Tests that use the retired `theodore_the_tyron`** (now `theodore_the_general`, #631):
  `hub/tests/test_fast_designation_repair.py:35` and `:81`, and
  `hub/tests/test_feast_admin_observance_id.py:60`. The assertion at line 35,
  `is_commemoration_and_not_a_fast("theodore_the_tyron")`, turns False on upgrade, because
  the id is no longer in the catalog.
- **`MIN_YEAR` / `MAX_YEAR` are 1924 / 9998 since 2.2.0** (were 2001 / 2027), so every
  `MIN_YEAR`–`MAX_YEAR` loop now runs over 2,949,334 days (1924-01-01 to 9998-12-31),
  about 2.95 million. The known ones on bahk main (11d3c04):
  - `hub/services/feast_service._dates_by_name`;
  - `hub/services/feast_rename.py` (two sweeps);
  - `hub/management/commands/audit_feast_duplicates.py`;
  - `hub/management/commands/warm_passage_texts.py:68-69`. It defaults to
    `LECTIONARY_MIN_YEAR` / `LECTIONARY_MAX_YEAR`, and `settings.LECTIONARY_MAX_YEAR` is not
    defined, so the engine's `MAX_YEAR` is used;
  - `scripts/build_feast_name_map.py:89-90`;
  - `icons/management/commands/evaluate_icon_taxonomy.py:18`;
  - `hub/tests/test_lectionary_service.py:76-77`, which would sweep all of those days in CI.

  Use `REFERENCE_MIN_YEAR` / `REFERENCE_MAX_YEAR` (2001–2027), or set `LECTIONARY_MAX_YEAR`
  as an **environment variable** of the process. The engine reads it from `os.environ` once,
  at import, so it must be set before `armenian_lectionary` is first imported. A Django
  setting of that name does not reach the engine: set only in settings, it bounds
  `hub/services/lectionary_service.LECTIONARY_MAX_YEAR` (and so `warm_passage_texts`), and
  every other loop above, which reads the engine's `MAX_YEAR`, stays unbounded.
- `hub/data/feast_name_map.json` is to be regenerated with the pin bump
  (`hub/services/feast_rename.py` says so); 76 English and 18 Armenian catalog names change.

### Added
- **`Services`: what is read in each service of the day**, from the print's rubrics
  (#80, #83, #112, #113, #135): `[{id, name, hour, items: [{type, index, part, basis}]}]`,
  one group per service in the day's order, its `items` in printed order. `type` says which
  list `index` points into: `reading`, `ReadingsList` and `ReadingsRefs` (a reading read
  again is its index again), or `non_scripture_reading`, `NonScriptureReadings` (below). `part` is `{id, name}` or `null`; `basis` is
  `rubric`, `reread`, `office_items`, `default` or `inferred`. Names follow `language`; ids are
  append-only (`service_catalog.json`). No reading of 1924–2532 is in the last, unassigned
  group. The labels the print does not state are inferred rules IR-13 to IR-17: IR-16 reads
  the Annunciation's readings once, at the start of the first office, on Palm Sunday and
  Great Thursday to Easter; IR-17 reads Palm Sunday's John 12.44-50 at the Opening of the
  Doors (#119). The Varag and Discovery Sundays read the morning's readings again at
  Midday (#130). On the days inferred rule IR-18 reads a feast of the Mother of God alone
  (the Birth of the Virgin, the Presentation of the Virgin or the Conception on a Saturday,
  the Conception on a Monday, Tuesday or Thursday), the Midday reads the feast's readings
  again, by new inferred rule IR-26 (#162): 521 days (23), 2,348 items (104) with
  `basis: "inferred"`, so these days have a `morning` and a `midday` group where they had a
  `morning` group only; `ReadingsList` and `ReadingsRefs` are unchanged. This answers the
  outside review's "27 feast days of the Mother of God without a Midday group". The
  Assumption's fourth and seventh days follow its nine-day rubric
  (p524.087–093; #137).
- **`NonScriptureReadings`, and items of type `non_scripture_reading` in `Services`** (#135):
  the seven readings the print appoints that are not scripture, by reference only, never
  their text. They are the «Կտակ» of Great Friday (identified by position with the
  Ճաշոց's homily of Jacob of Serug), the Letter of St. Cyril of Jerusalem (Easter+28),
  the Deaths of Zechariah (Easter+86) and Isaiah (Easter+102) from the Յայսմաւուրք, "From Hosea"
  (Easter+90) and "From Jeremiah" (Easter+97), which the print says are not in the Bible,
  and the repose of St. John (the Sons of Thunder). Each falls on 609 days (27). An entry is
  `{id, name, source: {work, date}}`: `name` follows `language`, the Armenian being the
  print's own words; `work` is `haysmavurk` or `chashots`, `date` the Յայսմաւուրք's day
  (`MM-DD`) or `null`. Each is read where its item stands in its service's `items`,
  `{type: "non_scripture_reading", index, part, basis}`, `index` pointing into
  `NonScriptureReadings`, which is `[]` on most days. The Sons of Thunder's morning is a
  group whose only item is the repose of St. John, the only group with no scripture
  reading.
- **`ReadingsRefs[]`: `kind`, `ranges`, `printed`, `mid_verse` and `alignment`** (#113,
  #123). `mid_verse` lists `start`, `end` or `inner` where a reading starts or ends inside a
  verse. `alignment` is a list of `{usfm, start_chapter, start_verse, end_chapter,
  end_verse, numbering, fit}`; `numbering` is `kjv` (`en`), `ne` (`hy`) or `grabar`, and
  `fit` is `exact`, `partial` (the target lacks some of the words the print reads) or
  `approximate`. `alignment` is the only `ReadingsRefs` key that depends on `language`.
- **`Version`** in every response (library, CLI and API): the package version that served
  it (#127).
- **`armenian_lectionary/data/renamed_ids.json`**, the old → current map of every renamed or
  merged id (131 entries, from 2.0.0 and 3.0.0) (#142).
- **The id promise.** An id keeps meaning the same observance between major releases; only a
  major release renames or merges one, and that release ships the map.
- `import armenian_lectionary` works on Python 3.9 again, as `requires-python = ">=3.9"`
  says; CI tests 3.9 and 3.13 (#127).

### Changed (BREAKING)
- **`Readings` is removed** (#113). See Upgrading.
- **English book heads follow the NKJV** (#77, #99): 21 heads, in `ReadingsList` and
  `ReadingsRefs` (in both languages for `ReadingsRefs`). Wisdom, Baruch, Judith and
  2 Maccabees keep their names. Shipped data keeps the source's heads; the rename is applied
  at output.
- **Citations are the printed Տօնացոյց's** (#78; #98, #105, #109, #121–#124). Where the print
  numbers a reading otherwise than sacredtradition.am, its citation is served: 87
  substitutions (`docs/sources/print-serve.tsv`). A number is changed only for a clear
  misprint (`docs/verification/tonatsooyts-errata.md` §1). Each citation is then served at
  its 1895 Grabar base, where the print's words lie in that Bible: 30 citations change, on
  19,995 days (886), among them John 16.1-5 → 16.1-4, Romans 16.17-27 → 16.17-26, Matthew
  27.36-50 → 27.35-50 and Isaiah 45.16-26 → 45.17-25 (all 30 in `print-alignment.tsv`).
  `printed` keeps the print's citation.
- **January 5 and Great Saturday read Daniel 3.1-90**, as the print cites it in rubric prose
  (p550.065-068, p480.058-066), for `Daniel 3.1-23, Azariah. 1-68` (#124).
- **The Song of Songs is served as printed** (#79, #111): the Armenian addition after 8:14 as
  chapter 9 (`Song of Solomon 4.9-15, Song of Solomon 9.6` on the Assumption and its fourth
  and seventh days; `Song of Solomon 8.14, Song of Solomon 9.1-6` on the days of the virgins);
  Palm Sunday's two centos at their printed bounds, served as their 1895 pieces, without the
  separate 4.16 and 6.9-11, which the morning cento holds (609 days (27) serve two fewer
  readings). Palm Sunday's excerpts are inferred rule IR-20.
- **Lazarus Saturday is "Remembrance of the Raising of Lazarus"** (#82, #102), without "Forty
  First day of Great Lent": the print ends the Forty Days on the Friday before. The id
  `forty_first_day_of_great_lent` is retired, and `lazarus` is marked `is_fast`. 609 days
  (27).
- **Where the weekly fast is marked: inferred rule IR-25** (#140). Inside Lent, Holy Week or a
  named fast week the fast stands. The festal seasons lift the weekly fast, and it returns
  on the Wednesday and Friday after the Ascension ("Forty Sixth day of Eastertide —
  Wednesday Fast", "Forty Eighth day of Eastertide — Friday Fast"; 1,218 days (54) gain
  `wednesday_fast` / `friday_fast`). On an ordinary Wednesday or Friday the Exaltation's
  Feast of the Holy Church and Feast of the Holy Cross (1,218 (54)), the Presentation on
  February 14 (78 (3)) and the Birth of the Mother of God on a Friday September 8 (85 (3))
  lift it, as Etchmiadzin prints; the print gives no decision. A Friday December 9 was
  already unmarked. No reading changes.
- **The Sundays after the Nativity are counted as the print counts them** (#140), from the
  first Sunday after January 13: the Barekendan of the Catechumens is the Second Sunday in
  sections Հ and Ձ and the Third in Ո, and the two Sundays after it follow. 177 days (0):
  `third_` → `second_sunday_after_nativity` 37, `fourth_` → `third_` 59, `fifth_` →
  `fourth_` 59, `sixth_` → `fifth_` 22. Readings unchanged.
- **Nine observance ids are renamed and five are merged** (#142). Each kept a word the 3.0.0
  name review had rejected from its own name (a "Dedication" the print does not have, the
  Tyron the print calls the General, a saint the Armenian does not name), so it read as a
  different observance. Only `ObservanceIds` and `Observances[].id` change, plus the English
  name on the 435 merged days. The maintainer's decision, 2026-12-24.

#### Renamed ids

| Old id | New id | Days, 1924–2532 (2001–2027) | Why |
|---|---|--:|---|
| `feast_of_dedication_of_etchmiadzin` | `feast_of_shoghagat_of_etchmiadzin` | 609 (27) | nothing is dedicated (p520.023–025); also read as `feast_of_holy_etchmiadzin` |
| `feast_of_holy_church_for_dedication_of_holy_cross` | `feast_of_holy_church_and_forefeast_of_holy_cross` | 609 (27) | Նաւակատիք is the forefeast, not a dedication (p528.038–039) |
| `theodore_the_tyron` | `theodore_the_general` | 609 (27) | the print and the Armenian say the General (p467.041); `theodore_the_general` meant this observance in 1.3.0, was retired in 2.0.0 and is live again |
| `jacoc_and_themistocles` | `hakovik_and_themistocles` | 88 (4) | "Jacoc" is not a name (Յակովիկ) |
| `gennaro_the_bishop_and_mercurius_with_jacoc_and_themistocles` | `gennaro_the_bishop_and_mercurius_with_hakovik_and_themistocles` | 521 (23) | the same |
| `mamas_philomenos_and_simeon` | `mamas_philectimon_and_simeon` | 609 (27) | Փիլիկտիմոնի: another saint |
| `demetrios_the_martyr_and_basil` | `demetrius_the_martyr_and_basiliscus` | 609 (27) | Բասիլիսկոսի (p542.005): another saint |
| `theodoron_the_martyr` | `asdvadzadour_the_martyr` | 88 (4) | the print and the Armenian name him Աստուածատուր only (p548.010) |
| `abraham_and_khoren_moneyless_and_theodoron` | `abraham_and_khoren_moneyless_with_asdvadzadour` | 442 (19) | the same, with the `_with_` of the other packed days |
| `first_day_of_advent` … `fifth_day_of_advent` | merged into `advent_fast_day_1` … `_5` | 88, 85, 88, 86, 88 = 435 (19) | the same observance: the source's Nov 21 wording of the fast's day, over the same Armenian |

On the 435 merged days (Nov 21, the Presentation of the Holy Mother of God, in the Advent
fast's first five days) the English reads "First day of the Fast of Advent" … "Fifth day
of the Fast of Advent", as on the fast's other days; the Armenian is unchanged. The 2.0.0
redirects onto three of these ids now point at the new ids, so `demetrios_the_martyr_and`,
`feast_of_dedication_of` and `feast_of_holy_church` resolve in one lookup too.

### Changed
- **Saint and feast names** (English, #71): the ACHRCT Armenian Liturgical Companion's
  wording is served where it is clearer or more correct, as far as the Armenian and the
  print support it, for example "Sts. Atom the General and His Soldiers" and "Sts. James the
  Apostle and John the Evangelist, the Sons of Thunder". April 24 is "Remembrance of the
  Holy Martyrs of the Armenian Genocide", with the official Օրացոյցներ's Armenian name,
  from 2015, the year of the canonization; before 2015 it is not served (91 days (14); see
  For bahk).
  Also: "… Fast of the Catechumens (Arachavorats)" on the fast's eve and five days (#126);
  "Sts. Arethas (Aret) and His Companions, …" (#126, #132), "… and the Voluntary Poor John
  and Alexis", "The Twelve Holy Doctors of the Church: …" and "Holy Virgins Juliana and
  Basilla". The mapping is the `approved_en` column of `dev/observance_name_review.tsv`; the
  rules are in `docs/observance-name-corrections.md` §0.
- **Armenian names follow the print** (#100, #101, #107): Lucian, Eugraphus, Adrian, Pelagia,
  Theodita, the patriarchs with John of Jerusalem, the Twelve Doctors, the 318 Fathers, the
  Conception, the Beheading, the Presentation, Matthias and Silvanus; Shoghagat, the Holy
  Church's Saturday, the Old Ark and the Nativity eve no longer end in «; Նաւակատիք». The
  name of `gregory_and_nicholas_wonderworkers` names Gregory first (p568.018–021,
  p621.024–027; 108 days (3)) (#145). Ids are unchanged. See
  `docs/observance-name-corrections.md` §11.
- **The Fast of the Catechumens is named on the Nativity octave days it reaches** (#86,
  #126): January 12 and 13 with Easter on March 22 in a common year, as the Second Volume
  prints both (p557.011–014). 8 days (0), the first 2285-01-12. Readings unchanged.
- **The eve of that fast leads on a Nativity octave day** (#126), as the Second Volume
  prints it (p557.008–010, p562.006–008): "Eve of the Fast of the Catechumens (Arachavorats)
  — Sixth day of Nativity". 11 days (1, 2008-01-13); elsewhere the eve stays last.
- **Joined days are read whole** (#141). January 11 on the Barekendan Sunday of the
  Catechumens serves the sixth day's readings, then the Barekendan's (IR-4, widened; 4 days
  (0)). The First Sunday after the octave on that Barekendan serves both Middays, the First
  Sunday's first (new IR-23; 126 days (5)). Sts. Gordius, Polyeuctus and Grigoris are read
  after the first-named canon, with their own four, Isaiah 16.9-12 among them (new IR-24;
  609 days (27)).
- **Easter Monday to Thursday list the day's morning Gospel first**, in the order of the
  offices (p484.083–p485.084; #141). On 2,346 days (104) only the order changes. On the other
  90 (4), April 7 falls on that day (e.g. 1926-04-07), and the Annunciation's Song of Songs
  reading also takes the print's numbers, 1.2-11 → 1.1-11.
- **November 25 in pair ՂՁ names Juliana and Basilla alone** (IR-1; #140): 7 days (0), 1996,
  2080, …, 2520.
- The `Note` of the Annunciation on Lazarus Saturday says inferred rule IR-11 is kept by
  default, no longer "provisional".
- **Docs.** New inferred rules IR-13 to IR-26 in `docs/sources/inferred-rules.md` (IR-22 and
  IR-21 change nothing served). IR-19, the Conception alone on a Wednesday, was adopted
  (#126) and withdrawn before the release, on 2026-12-27 (#162), following the canon's
  rubric and Etchmiadzin 2026; the Wednesday reads the feast's four, then the Wednesday's pair, as in
  2.2.1 (`unresolved-conflicts.md` §7); the services schema and print evidence
  (`docs/sources/tonatsooyts-reading-services.md`); the Տօնացոյց errata register's citation
  misprints; a sources-agreement table, a corrections path and issue template; the Companion
  named as a source; sacredtradition.am's gaps (`docs/verification/sacredtradition-discrepancies.md`
  §7); Constantinople 2021, Etchmiadzin 2013–2019 and Antelias 1967 read (#104–#106, #110,
  #114–#116, #120, #125, #131, #133, #138, #159).
- **Twenty official Օրացոյցներ compared with the engine, day by day** (#117, #158, #163):
  Antelias 2020–2026, Etchmiadzin 2013–2016, 2019, 2020 and 2022–2027, Constantinople 2021. Each
  difference is classed in `docs/verification/oratsoyts-classes.tsv` and laid out edition by
  edition in `oratsoyts-cross-edition.md`. Of the 840 disagreeing citations none is the
  engine's error by the print: 52 copy a Տօնացոյց misprint, 177 are calendar misprints, 212
  the publisher's own reading, 26 questions the print does not settle, 372 the same reading
  in another numbering, 1 a rubric. Etchmiadzin 2026-12-09, which reads the Wednesday's
  pair, agrees with the engine since IR-19 was withdrawn; Antelias 2026-12-09 reads the feast
  alone, against the served reading. The open questions are `unresolved-conflicts.md` §7
  and §15–§20.
- **Joined saints' days keep IR-2**, the first canon's readings, following the Mother See
  (#136). Reading the second canon's Gospel instead would change 2,989 days (130); if it is
  ever adopted it is a change of readings, not of the response's shape.
- IR-12's basis is restated (outside precedent and the Second Volume's move of Jonah off
  February 14, p622.060–062, not a printed sentence), and the Antelias tally corrected
  (#91). `docs/sources/scan-pages.md` records that a line id's page is the scan page, four
  ahead of the printed number, but for two leaves bound out of order (#89).
- Luke 8.40-47 (p541.036) is recorded as a misprint for 8.40-48, on the Ճաշոց's evidence;
  the served reading was already 8.40-48 (#150).

### Fixed
- **Great Saturday reads its pre-feast Gospel, Matthew 28.16–20** (p480.084–093), last, in a
  new `prefeast` service (#134). 609 days (27).
- **The Saturday of Easter week reads John 21.1-14** in the evening, before the dismissal's
  John 21.15-25 (p486.041–053), every year; it was served on April 7 only (#139). 589 days
  (26) gain it.
- **The Bun Barekendan reads the Myrrhbearers' Gospel, Matthew 27.57-61, first**, at the
  morning office (p466.044–047), and after the feast's night Gospels when the Presentation
  falls on it (p463.045–047) (#139). 609 days (27). The other Myrrhbearers' Gospels are
  #85.
- **The feast of Holy Etchmiadzin reads Matthew 24.27-35** at the evening office, as the
  print (p508.073-081) and the Ճաշոց have it, for Matthew 14.27-36 (#118). 609 days (27).
- **Section Լ years (Easter April 2, or April 1 in a leap year): Friday January 20 reads the
  First Friday after the octave**, 1 Timothy 4.1-12 and John 2.23-3.12 (p460.005-011), not the
  Second (#140). 16 days (0).
- **`Season`** (#140): Pre-Lent begins at the Barekendan of the Catechumens (Easter−70), so
  the days before it are "Season after Nativity" (633 days (33)); April 6 takes the movable
  day's Season, not "Annunciation" (166 (18)).
- Great Friday's `Hebrews 9.11-28` and `1 Peter 3.17-20` are served with single spaces (#109).

### Added — tooling & tests
- `dev/print_pass/`: the print pass. It extracts every citation of the printed Տօնացոյց
  (`docs/sources/print-citations.tsv`), drafts the serve register (`print-serve.tsv`), the
  services register (`reading-services.tsv`) and the alignment register
  (`print-alignment.tsv`), and projects them into the shipped JSON. Each has a `--check`.
  `dev/print_pass/non_scripture.py` projects the reviewed catalog
  `docs/sources/non-scripture-readings.tsv` into `non_scripture_readings.json` (#135).
- Guards that every printed reading is served on each of its own kinds of day, and that a
  printed day replaced whole on some of its dates is listed with its reason (#143, #144).
- `dev/verify_oratsoyts.py` reads every edition, accepts a PDF and stops on a text extracted
  out of order; `dev/oratsoyts_pdf.py` extracts one; `dev/oratsoyts_cross_edition.py`
  writes the cross-edition table (#116, #117).
- The release workflow refuses a tag that is not `v` + `__version__`, so a mistyped tag
  publishes nothing (#149).
- `tests/test_observance_year_tables.py` regenerates the 2026 and 2027 name tables (#108);
  `dev/fetch_translations.py` runs offline (#93); `dev/audit_shadowed_tiers.py` probes to
  2532 (#87).

## [2.2.1] — 2026-12-18

Every day of seven official Օրացոյցներ (Antelias 2020–2023, 2025; Etchmiadzin 2020, 2025)
was compared with the engine, and each disagreement taken back to the Տօնացոյց:
`docs/verification/`.

### Changed
- **The Presentation (Feb 14) on a Sunday keeps the Sunday's Midday readings.** On the
  Second Sunday of Lent: the feast's readings, then Isaiah 33.2–22, Romans 12.1–13.10,
  Matthew 5.17–48 (2016, 2027). On a Sunday after the Nativity, the Sunday's three after
  the feast's. The feast's morning office reads its evening Book and Gospel
  (p463.051–053), and by this rule the Sunday's morning Gospel is not read. Inferred
  rule IR-10, provisional (`Source: generative-composite`,
  `Confidence: inferred-rule`); 58 days in 1924–2532. Were the feast's readings alone.
- The Presentation on a Barekendan Sunday (IR-7) serves the same readings as in 2.2.0;
  its `Note` now says the Sunday's morning Gospel gives way to the feast's. Whether that
  Gospel is read is recorded as open, flagged for review: the sources split
  (`docs/sources/unresolved-conflicts.md` §12).
- **The Annunciation (Apr 7) on Lazarus Saturday adds the Saturday's Midday readings**,
  Proverbs 14.27–35 and John 11.55–12.11, after the feast's seven (inferred rule IR-11,
  provisional; `Source: generative-composite`, `Confidence: inferred-rule`; 2001; 24 days
  in 1924–2532). Were the Saturday's morning readings and the feast's seven.
- The open questions, with each source's practice and what would settle them, are in
  `docs/sources/unresolved-conflicts.md`.
- **Each source's role is stated.** The README, NOTICE, docs and package description name
  the Տօնացոյց (Jerusalem, 1915) as the one source of truth. The official Օրացոյցներ
  (Antelias 2020–2023, 2025; Etchmiadzin 2020, 2025) verify the engine, the Ճաշոց
  (Jerusalem, 1967) is a second opinion on how to read the print, and sacredtradition.am is
  where the table started, not a source of truth. A new README table, "Where the engine
  differs from each source", gives the differences with each source and the reason for
  each, from the print. The Ճաշոց has its own register, `docs/verification/chashots.md`.
- **The engine's departures from each source are tabulated case by case**, in
  `docs/sources/unresolved-conflicts.md` ("Where the engine departs from each source").
  The Myrrhbearers' Gospel on a Sunday feast is to be served where the print adds it
  (decided; a later engine change). Inferred rule IR-12, "a great feast on a fast weekday
  is read alone, unless the print says to read the day's Book too", is adopted for Monday to
  Friday. It changes no reading: the engine already serves the feast alone wherever the
  print is silent, and keeps the day's readings where a canon says to. Its 356 days in
  1924–2532 are not yet labelled `inferred-rule`, and 80 of them, out of the 127 days of
  the Annunciation on a Lenten weekday, still say `Confidence: source-derived` with a `Note` that the readings
  are "derived from the printed rubric"; issue #81 redefines those fields.
- **Five statements in the docs are corrected** after an independent review of the
  inferred rules. The Antelias Օրացոյց for 2021-02-14 reads the feast's evening Book and
  Gospel at the morning office, not "the Midday only". The Mother of God's feasts read the
  day's pair on every Monday to Friday except December 9's saints' days, and alone on a
  Saturday, not "on every weekday" without exception. The Fast of the
  Catechumens' Friday has a reading, Jonah. IR-5's sources differ in what they keep, not
  only in order. And the Second Volume names only the feast on a Sunday after the
  Nativity. Later review items are in issue #91.

### Fixed
- **API responses declare `charset=utf-8`.** The `Content-Type` was a bare
  `application/json`, so clients that fall back to Latin-1 garbled the Armenian text,
  including `Mode.Tone` in English responses.
- **Wednesday of Pentecost week reads Galatians 4.1–7, Saturday Luke 4.14–22** (were
  chapter 3): the print misprints Գ for Դ (p505.022-024, p506.023-025) and
  sacredtradition.am copies it; the printed words are chapter 4's.
- **Sts. David and James read Ezekiel 34.23–27**, not 34.20–27: the print's span
  (p548.040-042, chapter misprinted ԼԳ), as both Օրացոյցներ print it.
- **The Apostles James and Simon on September 2 read the Tuesday of St. James's fast**
  (Wisdom 1.1–7; Jeremiah 16.16–21; Acts 1.12–14; Mark 6.6–13), as the Second Volume's
  rubric says (p567.068-071), not Thomas's canon.

## [2.2.0] — 2026-12-10

The engine was verified against the printed Տօնացոյց (Jerusalem, 1915) for every year type,
and against official Օրացոյց where the print is silent. How each day is derived, and the
inferred rules, are in the README and `docs/sources/`.

### Added
- **Any date from 1924 is served.** `MIN_YEAR` is 1924, the year the Armenian Church
  adopted the Gregorian calendar; there is no upper limit (`MAX_YEAR` is the last year the
  date type can compute). `REFERENCE_MIN_YEAR` / `REFERENCE_MAX_YEAR` (2001–2027) name the
  years checked day by day. The API's `supported_range.max_year` is `null`.
- **`Confidence: "inferred-rule"`**, with a `Note` naming the rule, on days the print does
  not state and an adopted rule of `docs/sources/inferred-rules.md` decides (225 days in
  2001–2532). `"best-guess"` is no longer served on any day from 1924 to 2532.
- **New `Source` values** `first-volume-composite`, `first-volume-canon`; consumers that
  switch on `Source` should add them. `generative-continua` is retired.

### Changed
- **In year types with no year in the 2001–2026 reference calendar, the engine serves the
  row the Տօնացոյց Second Volume prints for the date**, not the validated table's replayed
  coordinate (new first tier; `Source: second-volume-cycle`). 618 days in 2032–2532 change,
  none in 2001–2027: 347 movable-saint days take the printed saint and readings, and 152
  take printed transfers and joined days (e.g. Easter April 22: the Descent into the Pit on
  March 24, the Annunciation alone on April 7). No saint is kept twice in one liturgical
  year (was 199 such days).
- **Annunciation on the Sixth Sunday of Lent** (e.g. 2019): the Sunday's Gospel, the
  feast's seven, then the Sunday's three Midday readings (IR-5).
- **Annunciation on Great Monday to Wednesday** (2004, 2009, 2020) lists its readings in the
  order of the offices: the day's morning Gospel, the feast's seven, then the day's evening
  Books and Gospel. Same readings, new order.
- **November 25, when Gregory the Wonderworker and Nicholas share a Saturday** (2006,
  2017, 2023), lists Gregory's canon with the Gospel last, as the print has it (Wisdom,
  Malachi, 1 Peter, John). Same readings, new order.
- Packed saint-days name the companion the year's Second Volume row names (e.g.
  2026-01-22 adds Vahan of Goghtn). Names only.
- **February 13 (eve of the Presentation) is source-derived, and never withheld.** The
  canon of the Presentation (Tōnatsooyts First Volume p. 462–463) states the day's shape —
  the day's own readings at the Midday hour, then the six readings of the eve — so the 369
  days of 2001–2532 formerly served as `generative-composite` / `best-guess` are now
  `Source: "first-volume-composite"`, `Confidence: "source-derived"`, with the same
  readings. The 5 years with Easter on April 25 (2038, 2190, 2258, 2326, 2410), formerly
  `algorithmic-estimate` with no readings, are served: Sts. Thaddeus and Sandukht (Second
  Volume, year type Փ) followed by the eve. **A new `Source` value** — consumers that
  switch on `Source` should add it.
- **The weeks between the Transfiguration and the Fast of the Assumption follow the First
  Volume's rubric (p.519) instead of a modal table.** The Fourth to Sixth Sundays and their
  Wednesdays and Fridays are read from the pattern printed after the Theophany octave
  (pp.459-460). 164 Wednesdays and Fridays of 2001-2532 that were served without readings
  now have them. The `generative-continua` source is retired: those days are
  `first-volume-continua`, `source-derived` where read as the rubric names them and
  `inferred-rule` (IR-3) where the reading moves on because January already read it. No served
  reading in 2001-2027 changes. `continua_sequence.json` and `dev/build_continua.py` are
  removed. See `docs/sources/verification-verify-summer.md`.

- The package's author name is corrected to Andy Ylitalo. `docs/sources/`, which quotes
  the Տօնացոյց corpus, is licensed CC BY-NC 4.0; the code stays Apache-2.0, and the wheel
  ships no part of `docs/`.

### Fixed
- **St. Gregory the Theologian reads Acts 20.25–32** (was 2.25–32), as the print and seven
  official calendars have it.
- **Saturday of Easter week reads James 2.14–26** (was 2.14–20).
- **The Annunciation in Easter week and the week after** (Easter+2, +3, +11) reads the
  day's own Acts, James and Gospel with the feast's seven; `Source` is `first-volume-canon`.
- **The Presentation (February 14) on a Barekendan Sunday** adds that Sunday's three Midday
  readings (IR-7; e.g. 2010, 2021, and 2038 for the Barekendan of the Catechumens).
- **December 5, when St. Nicholas and St. Gregory the Wonderworker share a Saturday**
  (2009, 2015, 2020, 2026): Nicholas is named first and his readings are read (Ezekiel
  3.16–19, 2 Timothy 3.10–15, John 10.11–16), as the print and the Etchmiadzin Օրացոյց have
  it. In years with Easter on April 19 (1981, 1987, 1992, 2071, …; 23 in 1924–2532)
  the print names Gregory first (p621.024), so those years keep Gregory's name and
  readings, as on November 25.
- **Easter April 25 (1943, 2038):** the Sunday of February 28 was served as
  "(commemoration)"; it is the Seventh Sunday after Nativity.
- **January 13 is the Eighth day of the Nativity in every year type but one.** On a Friday
  before the Barekendan of the Catechumens (Easter−72, 15 years in 2001–2532, first 2062)
  the engine served a ferial "Friday Fast"; on the second day of the Fast of the
  Catechumens (Easter−68, 4 years, first 2285) it served a day with no readings. The
  Tōnatsooyts keeps the octave day on both. Only the Barekendan Sunday itself (Easter−70,
  e.g. 2008) reads both sets, the octave's first (inferred rule IR-4).
- **The Nativity of John the Forerunner, moved to the Saturday after the Fast of the
  Catechumens,** is served in the two earliest year types as it already was in the third
  (2285-01-17 and three more years served "Sts. Peter the Patriarch, Blaise and Absalom").
- **The eve of the Presentation on the Ghevondians' Monday (Easter−55, 19 years incl. 2012
  and 2023)** carried only the first of its six readings — a truncated record in the test
  oracle, learned into the validated table. Completed from the canon, on read
  (`dev/source_corrections.py`).
- Years outside the reference range only: Easter April 14 (and leap April 13) no longer
  begins the Fast of the Assumption a week early; Easter March 22 keeps Thaddeus and the
  Sons and Grandsons on their Saturdays; Easter March 22 and 24 serve Eugenius, not the
  Hermits, on the Monday of the sixth week.

## [2.1.0] — 2026-09-05

### Added
- **`Observances`: the day as a list, with per-observance marks.** Every result now carries
  `"Observances"`, one dict per component of `"Liturgical Day"`, in served order:

  ```python
  >>> compute_armenian_lectionary(datetime.date(2026, 4, 3))["Observances"]
  [{'id': 'great_friday', 'name': 'Great Friday', 'is_fast': True, 'is_comm': False},
   {'id': 'passion_crucifixion_burial', 'name': 'Remembrance of the Passion, …',
    'is_fast': False, 'is_comm': True}]
  ```

  `id` is the stable catalog key (unchanged from `ObservanceIds`, and independent of
  `language`); `name` is that component's served text in the requested language, so
  `" — ".join(o["name"] for o in Observances)` reproduces `"Liturgical Day"` and a consumer
  never has to split the display string. Additive and non-breaking — `"ObservanceIds"` is
  retained as the id projection of the same list, and no existing field changes. Flows
  through `/readings` automatically.

  **The marks are per-observance, human-reviewed, and independent of one another:**

  | | `is_comm` | not `is_comm` |
  |---|---|---|
  | **`is_fast`** | `third_sunday_of_great_lent` — 6 ids | `wednesday_fast`, `great_friday` — 101 ids |
  | **not `is_fast`** | `appearance_of_the_holy_cross` — 183 ids | `third_day_of_nativity` — 101 ids |

  `is_fast` says the observance is a fast; `is_comm` says it commemorates a person or an
  event rather than only locating the day in the calendar. Neither is the other's negation,
  so neither may be computed from the other. Of the 391 catalogued ids, 107 are fasts, 189
  are commemorations, 6 are both and 101 are neither. A consumer rendering the day's saints
  and feasts filters on `is_comm`; filtering on `not is_fast` would put `Fifth day of
  Eastertide` on the same footing as the Ascension — 101 ids over 2,534 days in range.

  **A new observance attribute will be a new key in the entry, not a new top-level field.**
  That is why this is one array of dicts rather than one array of ids per attribute: the
  latter is the same table stored transposed, so every consumer had to re-join the arrays by
  membership to ask "what is true of *this* observance", and every attribute cost a schema
  change. It also gave `[]` two meanings — "this day did not resolve" and "no fast" — which
  a thin install could not tell apart. Date-level facts (weekday, "is this date a fast day")
  are deliberately **not** here; they belong to a per-date object, not to an observance.

  Like `ObservanceIds`, both marks are **stated** human decisions, not computations from the
  text — two columns (`is_fast`, `is_comm`) beside `id` in
  `dev/observance_name_review.tsv`, projected into `observance_catalog.json` as booleans and
  indexed by `ObservanceCatalog.fast_ids` / `.commemoration_ids` at construction. Shape
  cannot substitute: `Sixth Sunday of Great Lent: Sunday of the Advent` and `Sixth day of
  Nativity` have the same shape and opposite answers, and a rename is free to move the
  punctuation a shape rule would key on.

  Of the 107 fast marks, 55 name the fast in their own text; the other 52 are a reviewer's
  reading of the season (Great Lent's 41 day/Sunday ids, Holy Week's 6, the 5 `Nth day of
  Advent` labels). Of the 189 commemoration marks, 167 restate the observance's own name;
  the other 22 are reviewer judgments — the 13 `Eve of …` notes, the 5 named Lenten Sundays,
  Mijink, Red Sunday, Green Sunday and Second Palm Sunday. Holy Week's `great_*` ids are
  fasts and NOT commemorations: what those days commemorate is a separate component beside
  the day-name. CLAUDE.md, "A day's observances, and the marks on them", records the
  warrant for each.

  Three limits worth knowing before you key on it:

  - **Resolution is all or nothing**, as `ObservanceIds` has been since 2.0.0: `[]` if any
    component has no catalog entry. On a thin install (no `observance_catalog.json`) *every*
    day is `[]`, so check the list is non-empty before reading the marks.
  - **Neither mark is a claim about the date.** `is_fast` does not answer "is this date a
    fast day" — the two differ on the 727 days in range naming both a fast and a
    commemoration — and 5,070 of the 9,861 days carry no `is_comm` component at all, because
    those days commemorate nobody (Great Monday and Great Wednesday among them).
  - **`fast_day` is deprecated and never served**, so on Dec 9 in 2005, 2011, 2016 and 2022
    — the four days in range whose position label is the bare marker and nothing more
    specific — no component is marked `is_fast` on a day the engine's own tables call a
    fast. Those four are the only such days in range.

  Locked by `tests/test_observances.py`, `tests/test_observance_catalog.py` and
  `tests/test_api.py`.

## [2.0.0] — 2026-09-02

### Added
- **`ObservanceIds`: a key that survives a name correction.** Every result now carries
  `"ObservanceIds"`, the stable catalog id of each `"Liturgical Day"` component, in the
  same order, independent of `language`. A day is identified by the whole ordered list —
  some days name two to four observances at once (a calendar position, a commemoration,
  an eve note) — and no separator is imposed, so a consumer joins them however it likes.

  This is the field the weekly-fast-split entry below already assumes: `Liturgical Day`
  is corrected data, not a stable interface, and 1.3.0 demonstrated the cost of treating it
  as one — 158 of 429 of bahk's stored feast names went unreachable when the engine got
  more right. An id, once published, keeps meaning the same observance forever (see
  "Observance ids are stated, not derived" in CLAUDE.md); `ObservanceIds` is what makes
  that guarantee something a consumer can actually key on instead of reimplementing.

  Resolved from the served English label, before `language="hy"` translation, so the ids
  are independent of `language` by construction. All or nothing: an unresolvable component
  yields `[]` rather than a list with a hole in it, since a partial list would silently
  identify a different day than the one served. Additive and non-breaking — no existing
  field changes. Locked by `tests/test_observance_ids.py`, including a corpus-wide sweep
  asserting every day 2001–2027 resolves completely and round-trips back to its own name,
  and an HTTP/JSON boundary test in both languages.

### Changed (BREAKING — warrants a major bump at release)
- **The ordinary-time weekly fast says which weekday it is**
  ([docs §6c](docs/observance-name-corrections.md)). `Fast day` / `Պահք` becomes
  `Wednesday Fast` / `Չորեքշաբթիի պահք` on 703 days and `Friday Fast` / `Ուրբաթի պահք` on
  698.

  **This is the weakest-evidenced change in the project and the only one with no source
  witness of any kind.** Every other correction rests on something sacredtradition.am
  itself says somewhere — the other language, another year, an eve, a companion feast.
  Here there is nothing: the source prints the same two words on both weekdays in both
  languages on all 1,401 days. The warrant is the calendar alone, and it is declared as
  such rather than presented as a reading of the source.

  Scope is the whole risk, so it is drawn narrowly. The split claims only the terminal
  Wed/Fri fallthrough. It does **not** touch Holy Week (marked on every one of its days,
  so the weekday is not the reason — Great Wednesday and Great Friday keep the bare marker
  via an explicit entry), any named fast (already claimed by its own day-count family), or
  the 437 days where the source prints the marker *alongside* its own day count
  (`Second day of the Fast of Prophet Elijah — Fast day`, where the second component is not
  redundant with the first). `tests/test_language.py::TestWeeklyFastWeekdaySplit` pins each
  exclusion.

  **108 of those 437 are a declared loose end, not a settled exclusion** — the Assumption
  octave's Wednesday and Friday and post-Ascension Eastertide's are the weekly fast by the
  same argument, but reached through stored table text this change does not rewrite. See
  docs §6c.

  **Consumers should migrate to `ObservanceIds` first.** A consumer keying rows on the
  display string loses all 1,401, which is what 1.3.0 did to bahk (158 of 429 stored names
  stranded). The ids `wednesday_fast` / `friday_fast` are stable across this change.

- **The bare `Fast day` / `Պահք` marker is no longer served**
  ([docs §6e](docs/observance-name-corrections.md)). 437 days lose a component the source
  prints — `Great Thursday — Fast day — Remembrance of the Last Supper` becomes
  `Great Thursday — Remembrance of the Last Supper`, `Դ օր Վերափոխման — Պահք` becomes
  `Դ օր Վերափոխման`.

  The marker is an attribute of the day wearing a name's clothes: on every day that has
  another name it only restates what the rest already establishes, and whether a day is a
  fast is a function of the date this engine already computes. The Assumption octave is the
  proof it is not identity — day 3 (no marker) and day 6 (marker) have **identical**
  readings, as do day 4 (marker) and day 7 (no marker).

  Where the fast *is* the observance it is still named: the 1,388 days whose whole name was
  the marker get `Wednesday Fast` / `Friday Fast` from the split above. No day is left
  nameless — checked across 2001–2027.

  Declared in `observance_ids._DECLINED_FAST_MARKERS_EN` / `_HY`. English ratchets are
  unchanged (`0 contradictions, 5 omissions, 9491/9496 exact`); `HY_DECLINED_DAYS` moves
  2 → 20 as an equality pin; `HY_EXACT_FLOOR` is now `exact + DECLINED` and is unmoved at
  414. `test_no_position_label_is_ever_dropped` still asserts zero and still passes.

### Fixed
- **`Season` is no longer served over HTTP.** It was never a liturgical fact about the
  date — it's an internal label for which tier/keyspace resolved the day, set ad hoc per
  tier with no dedicated test or cross-tier consistency guarantee (e.g. the generative
  continua tier hardcoded `"Fast of the Assumption"` for its Wed/Fri tail days regardless
  of whether the date actually fell inside that fast). No consumer was found to depend on
  it. `app.py`'s `/readings` endpoint now drops the key before returning JSON;
  `compute_armenian_lectionary()`'s return value is unchanged, so this is not a package
  (PyPI) breaking change — only the Cloud Run HTTP response shape.

- **A companion saint is no longer commemorated twice in one year**
  ([docs §7b](docs/observance-name-corrections.md),
  [source record](docs/sources/tonatsooyts-packed-saint-pools.md)). The Second Volume packs
  several First Volume canons onto one line when the taregir leaves the saint pool few days,
  and its preface (Sixth) tells the reader to celebrate the companions it abbreviated away.
  The engine did that unconditionally. But the same sentence ends "and commemorate their
  names *by that canon* as they are set down in the First Volume" — and the First Volume
  sets each canon down **once**, so the licence covers only what the year had no room to lay
  down separately. On 16 days across 2001–2027 the engine served a companion that already
  held a day of its own, naming the same canon twice, seven months apart in some years.

  `engine._drop_owned_companions` now asks the book's own question — does this canon head a
  day of its own in this liturgical year? — against `_canons_with_own_day(ly)`, the year's
  actual laydown. It is a per-date overlay because the packing is stored against a
  liturgical coordinate that civil years disagree about, so no artifact edit is right in
  every year sharing the key. It also subsumes the hand-rolled version of the same test the
  pre-Lent cohort carried for the Mark/Pionius canon, which is retired here — the cohort
  packs that canon unconditionally again and the overlay removes it, day for day as before.

  **No reading moves.** The head canon keeps the day, its id and its propers; only a name is
  dropped. Fidelity improves in both languages: 12 days go from `EXPANSION` to matching the
  source exactly (2005-07-28 and 2016-07-28 now reproduce its fuller line byte for byte),
  no day gains an omission or contradiction, and Armenian days matching exactly go 396 → 397
  with `EXPANSION` 2 → 1. Duplicate commemorations 20 → 4; the four that remain are two
  different problems, both written up.

- **The Fast of the Holy Cross of Varag is named, and stops being served as the weekly
  fast** ([docs §6d](docs/observance-name-corrections.md)). The source names this fast on
  its own eve (`Eve of Fast of the Holy Cross of Varag` / `Բարեկենդան Վարագայ ս. խաչի`) and
  then heads all five days that eve opens with a bare `Fast day` / `Պահք`. It was the only
  one of the ten fast eves in `engine._EVE_FAMILIES` whose days the engine left unnamed.

  Two of those five days are a Wednesday and a Friday, so they fell through to the weekly
  split above and were served as `Wednesday Fast` / `Friday Fast` — days *of a named fast*
  labelled as the ordinary weekly one. Naming the fast removes 54 days from the split
  (1,455 → 1,401) and names 81 more that were bare, including the three September
  commemorations (`Fast day — Sts. Mamas, Philomenos and Simeon the Stylite` and its
  siblings). The position generator's residue drops from 208 days to 130, all now Holy Week.

  Same §6b disambiguation as Nisibis and Prophet Elijah: the wording is the source's own,
  carried from the eve onto the days it announces. Ids `cross_varag_day_1`…`_5`.
- **`_generative_continua` no longer names a calendar-derived component in its own words.**
  The Fast-of-the-Assumption Wed/Fri continua tier returned a frozen `"Fast day"` instead of
  asking `engine._position_label` — the defect `build_table.unanimous_feast` prevents for
  the table, reached from a readings tier where nothing was checking. Harmless while the
  rule printed the same literal; with the weekday split it made 16 summer Wed/Fri days
  disagree with the rule *and* suppressed the split on them (the marker matches
  `_POSITION_COMPONENT_RE`, so it was taken for an already-resolved position).
  `tests/test_coordinate_index.py`'s table-vs-rule sweep now covers those days.

- **Pentecost+7 and Pentecost+14 no longer share one id.** Both had been served as `Second
  Sunday of Pentecost` under a single id — the source's own Armenian numbers these Sundays
  Ա/Բ/Գ… without ever repeating, confirmed stable across all 26 cached years. Pentecost+7
  now gets its own id, `first_sunday_after_pentecost`, and renders `First Sunday after
  Pentecost` / `Ա կիւրակէ...` in both languages; Pentecost+14 keeps
  `second_sunday_after_pentecost`.

- **The Fast of the Prophet Elijah is Monday–Friday, not Monday–Saturday.** It had been
  served Mon–Sat, but the source only marks Mon–Fri as the fast and states nothing for the
  Saturday (`Seventh day of Pentecost`, bare, in every sampled year). Narrowed accordingly
  and the two affected ratchets adjusted; day labels now keep the source's own `Nth day of
  Pentecost` count alongside the fast name rather than discarding it (`Second day of
  Pentecost (Fast of the Prophet Elijah)`).

- **A round of naming/punctuation consistency fixes**
  ([docs §5, §10](docs/observance-name-corrections.md)): the Sixth Sunday of Great Lent's
  punctuation before "Sunday of the Advent"; St. John the Forerunner's `(the Baptist)` →
  `(Baptist)`, matching every other component naming him; the Fifth Sunday of Eastertide's
  missing "of Eastertide"; the Assumption family's missing "the," now stating its full name
  ("Assumption of the Holy Mother of God") consistently across the fast, octave, and Sunday
  forms in both languages; St. James the Bishop of Nisibis's capitalization; the restored
  article in "and the Other Nicholas"; St. Gregory the Illuminator's two Pit feasts recased
  consistently; the Transfiguration family's Armenian brought in line with the main feast's
  own heading; and the Discovery of the Relics of St. Grigoris's dropped closing clause
  ("who reposed at the Monastery of Innaknya"), previously missing from the English
  entirely. `docs/observance-names-2026.tsv` / `-2027.tsv` regenerated and verified against
  every fix.

- **8 observance-catalog ids corrected from `after` to `of`**
  (`second_sunday_after_transfiguration` … `seventh_sunday_after_transfiguration`,
  `third_sunday_after_assumption`, `fourth_sunday_after_assumption`) — minted before the
  Transfiguration/Assumption Sunday families' own served text was confirmed to read `of`,
  not `after` ([docs §5](docs/observance-name-corrections.md#observance-ids-renamed-pre-release)).
  Renamed to match their sibling Holy Cross family (`second_sunday_of_the_holy_cross`, …),
  which was minted correctly the first time.

- **109 more observance-catalog ids renamed for consistency with the text they name** (e.g.
  `sargis` → `sarkis`, `feast_of_all_sts` → `feast_of_all_saints`; full mapping and
  rationale for each in `dev/build_observance_catalog.py`'s `_RETIRED_IDS`), and
  `cornelius_the_centurion_simeon_no_title` merged into `cornelius_the_centurion_simeon`
  (same observance; the source just omits Simeon's title on one spelling). 97 of the 109
  were already present in the v1.3.0-shipped catalog — that file ships inside the wheel
  (`artifacts = ["armenian_lectionary/data/*.json"]` in `pyproject.toml`) but was never
  part of the documented public interface (absent from `__init__.py`'s `__all__`, the
  README, and the 1.3.0 changelog), so this is a correction rather than a break of anything
  ever promised; each old id is recorded in `_RETIRED_IDS` regardless, in case anyone has
  already read one directly out of the bundled JSON. No reading or display text changed
  except the Cornelius merge. New `tests/test_retired_ids.py` checks every declared
  redirect resolves to a live id, never targets itself, and never chains through another
  retired id instead of landing on the current one.

## [1.3.0] — 2026-08-12

### Added
- **`ReadingsRefs`: structured citations** ([#1](https://github.com/andylitalo/armenian-lectionary/issues/1)).
  Every result now carries `"ReadingsRefs"`, the same readings as `"ReadingsList"` but as
  `{"book", "start_chapter", "start_verse", "end_chapter", "end_verse", "citation"}` dicts,
  one per sub-reference, so a consumer no longer has to parse a citation string like
  `"Mark 15.42-16.1"` back apart itself. `book` is always the canonical English head,
  independent of `language`. The one scripture composite in the corpus, the
  Daniel/Azariah reading (`"Daniel 3.1-23, Azariah. 1-68"`), expands to two dicts sharing
  that `citation` string as a back-pointer to their shared `ReadingsList` entry; Azariah's
  bare, chapter-less tail (`"1-68"`) defaults to chapter 1, since it is a single-chapter
  book. Additive and non-breaking: `ReadingsList`/`Readings` are unchanged, `ReadingsRefs`
  is `[]` wherever they are. Locked by `tests/test_readings_refs.py`, including a
  corpus-wide parse over every citation served 2001–2027, and an HTTP/JSON boundary test.
- Add the Armenian Church eight-mode assignment to every result as a structured `"Mode"`
  object with a canonical Armenian `"Tone"` and matching integer `"Number"` from 1–8,
  and expose the same record through `calculate_liturgical_mode(date)` for date-only use.
  Both values are language-independent; tests exercise all 9,495 dates from 2001–2026,
  include SacredTradition source fixtures across that range, and cover the HTTP/JSON
  boundary.

### Fixed
- **Calendar-position labels were frozen from the wrong year.** The validated table is keyed
  by liturgical *coordinate*, and many civil years share a key. The commemoration is
  invariant across them, but the position label the source packs into the same string
  ("Fourth Sunday after Nativity", "Third day of Advent") counts from an anchor whose
  distance to that coordinate changes year to year. `dev/build_table.modal_feast` stored
  the **modal** year's ordinal and the engine served it for every year, so the shipped
  `"Liturgical Day"` contradicted the source on **41 days** across 2001–2026 — e.g.
  2011-02-20 read `Fifth Sunday after Nativity` where the source says `Sixth`, and 17 days
  read `Third Sunday after Transfiguration` for the 4th/5th/6th/7th. Six further days
  shipped a bare placeholder (`(movable ordinary-time reading)` on 2011-02-04/06/09/11 and
  2022-02-04) or an invented eve (`Eve of the Presentation of the Lord` on 2011-02-13,
  where the source says `Fifth Sunday after Nativity — Eve of Fast of Catechumens`).

  Fixed in two halves. `dev/build_table.unanimous_feast` now drops a calendar-derived
  component unless every year sharing the key states it identically, so the table stops
  asserting what it cannot reproduce; commemorations are exempt, since the source varies a
  saint's companion list and dropping on disagreement would leave those days nameless.
  `engine._position_label` then regenerates the label per date, from families whose
  counting rules were derived from the ground truth and verified against **every**
  occurrence in it (`dev/verify_position_labels.py`: 6068 matched, 0 mismatched, 0
  spurious). Season-heading feasts are suppressed — the Assumption Sunday is
  `ASSUMPTION OF THE HOLY MOTHER OF GOD`, not `Fourth Sunday after Transfiguration` — and
  any family without an exact rule emits nothing, since an omitted label is incomplete but
  a wrong one is wrong.

  Net over the ground truth: contradictions 41 → **0**, days with no Armenian name 6 → **0**,
  omissions 63 → 15, exact 9373 → **9481** of 9496. **Readings are unchanged** — the
  0-wrong contract holds with every coverage floor untouched.
- **Eve notes were dropped where a fast opened on a fixed-date feast.** The same defect one
  step out: an eve sits at a fixed offset from a *movable* anchor, so when it lands on a
  fixed civil date the table key is that feast's date and the years sharing it disagree —
  `unanimous_feast` dropped the eve and the day lost its fast marker. 15 days across
  2001–2026, every one of them the opening of a fast: `Eve of Fast of Advent` on
  2004/2010/2021-11-21 (the Presentation of the Theotokos), `Eve of Great Lent` on
  2010/2021-02-14 (the Presentation of the Lord), `Eve of Fast of Saint James the bishop of
  Nisibis` on four Dec 9ths, `Eve of Fast of Exaltation of Holy Cross` on four Sep 8ths, and
  `Eve of Fast of Catechumens` on 2008-01-13 and 2011-02-13.

  `engine._eve_label` regenerates the eve per date and `_apply_eve_label` appends it where
  the name does not already carry one — the source prints the eve last, so this appends
  where the position label prepends. All twelve movable families plus the two solar ones
  (Dec 29, Jan 5) are exact offsets, verified on every occurrence in the ground truth
  (`dev/verify_eve_labels.py`: 338 matched, 0 mismatched, 0 missing, 0 spurious). The
  Advent eve is reproduced in both of the source's wordings — it keeps the article in the
  19 years Heesnak falls nine weeks after Exaltation and drops it in the seven where it
  falls ten.

  With this the ground-truth match is complete: omissions 15 → **0** and exact 9481 →
  **9496 of 9496**. The engine now reproduces sacredtradition.am's feast-name string on
  every day it publishes. Readings again unchanged.
- **Eighteen errors in the source's own feast text**, registered in
  `dev/source_corrections._FEAST_TEXT_FIXES` and found by the new
  `dev/audit_source_anomalies.py`. This became worth doing precisely because the engine now
  matches the source everywhere: from here on, each of the source's typos is a name the
  engine serves. Every fix is the source contradicting itself, never an editorial
  preference:
  - **factual**, caught by comparing a feast's English name with its own Armenian one —
    the Council of Ephesus is dated `AD 341` in English and `431 թ.` in Armenian, and
    Pentecost reads `Fifteenth day of Eastertide` where the Armenian says
    `յիսներորդ` (fiftieth), which is also what the day is (Easter+49, the day after the
    source's own `Forty Ninth day of Eastertide`);
  - **grammatical**, where the Armenian settles the sense — `the poor mans` → `poor men`,
    `many faithfuls` → `many faithful`, `Gregory of Theologian` → `Gregory the
    Theologian`, `Saint Patriarchs`/`Saint Virgins` → `Saints …` (both Armenian forms are
    plural), `Clement the Bishop Rome` → `Bishop of Rome`;
  - **mechanical** — `Saints Saints Jacoc`, `Saints St. Aret`, a trailing period on
    `Discovery of the Holy Cross.`, `Begining` → `Beginning`, `Antiosh` → `Antioch`, and
    `Fast day, Remembrance of the Ten Virgins`, whose fast marker was comma-joined into
    the commemoration where the source's own Armenian separates it;
  - **one saint, two spellings** — the Apostle `Phillip`/`Philip`, St. `Nicolas`/`Nicholas`
    of Myra, `Gregoris`/`Grigoris` of Aghvank, each folded to the source's dominant form.

  Left alone, and listed by the audit script instead, are the strings where nothing
  established the intended form: `Jacoc`, `Theodoron`, `coming out of Pit`, `Twelve Holy
  Doctors of Church`, and the source's lowercase `Saints martyrs` / `Saints virgins`.
- **Seven source self-contradictions registered** in `dev/source_corrections.POSITION_LABEL_FIXES`
  (a stray trailing period on `the Fast of Nativity.`, two comma-for-period variants of
  `Great Lent. Sunday of …`, and one wrong ordinal word on 2008-04-07 that its own
  neighbours pin), plus a case fold for the Theotokos' Presentation, which the source
  shouts in 19 of 26 years and title-cases in the other 7.
- **`language="hy"` regressed on ~118 days when display text moved onto the catalog, and
  nothing caught it.** The old `feast_names_hy.json` keyed **whole composite English
  strings** to Armenian; the catalog keys **single components**. Wherever the source's
  Armenian segments differently from its English, the component-wise rejoin dropped the
  richer Armenian form. English had a 9,496-day accuracy contract and Armenian had none, so
  the entire suite stayed green. Fixed, and the gap that hid it closed:
  - **The Fast of St. Gregory the Illuminator lost its name on 135 days.** The source heads
    the fast's five weekdays (Pentecost+22..+26) `Ա/Բ/Գ/Դ/Ե օր Լուսաւորչի պահոց` in Armenian
    and writes only `Fast day` in English — the same two words it uses on 2,139 ordinary
    fast days. One English string, six observances, so reverse text lookup cannot tell them
    apart and all five collapsed to a bare `Պահք`. English is unchanged (`Fast day` is what
    the source publishes on every one of these days); the id is resolved from the **date**
    instead, via `engine._date_scoped_observance_id`, the same shape as the existing
    `POSITION_LABEL_FIXES_BY_DATE`.
  - **The Presentation of the Theotokos served a malformed spelling on every Nov 21.**
    `dev/fetch_translations.py` pairs each English name with the Armenian of one
    representative day, so a name the source spells three ways ships whichever day was
    sampled — here `ս.Աստուածածնի`, lowercase and missing the space after the abbreviation
    dot, the 1-of-7 form. New `dev/audit_hy_variants.py` makes that checkable, and the
    accuracy test now asserts it: no entry may serve a minority spelling.
  - **`hy` had one more component than `en` on 131 days.** Six catalog entries embedded the
    component separator in their own text, because the source's Armenian glues a trailing
    note (`— Նաւակատիք`, the vigil; `— Կաղանդ. տարեմուտ`, the New Year) onto names whose
    English has no such piece. A consumer splitting on the separator saw a different shape
    per language. Internal breaks now use an ASCII `"; "`, and three new invariants hold the
    line — no entry contains the separator, component counts match across languages, and
    English is unique across all non-date-scoped ids.
- **A nineteenth error in the source's own text: `Feast day` on Dec 9 means `Fast day`.**
  Three independent witnesses — the string appears on no other date in the 9,861-day corpus;
  it appears Mon/Tue/Wed/Fri and never Thu/Sat, which is the Advent-fast weekday set and
  cannot be describing a feast that falls on the same date every year; and the source's own
  Armenian reads `Պահք`. Consolidating display text is what surfaced it, by putting
  `Feast day → Պահք` and `Fast day → Պահք` side by side in one file. English changes on 16
  days; Armenian was right all along.
- **`dev.source_corrections.apply_ground_truth` could fire a short fix inside a longer
  reviewed name.** The ground truth is keyed by *component* but was applied as a substring
  replace over the whole feast string; its longest-first ordering protects a short key only
  when both are *changing* rows, and no-op rows (approved == source) are dropped from the
  list entirely. So a component a human had reviewed as already correct had no protection.
  Registering the Dec 9 fix turned that latent hole into a live one — `Feast day` rewrote
  `Feast day of the Discovery of the Belt of the Holy Mother of God`, a different feast on
  26 days, into `Fast day of the Discovery …`. Components are now matched exactly first,
  with the substring chain kept as a fallback for the composites that still need it.

### Added — tooling & tests
- **`tests/test_feast_name_hy_raw.py` + `dev/hy_discrepancy.py`** — the Armenian
  counterpart of the raw-name lock below, and the answer to "why did nobody notice". It
  classifies every difference between the served Armenian and the source's own
  (`CONTRADICTION` / `OMISSION` / `ORDER`, plus `DOMINANT_FORM` and `INTERNAL_DELIMITER` for
  the two classes that are deliberate), and ratchets each. Unlike English these are not
  zero, because the residue is not all engine defect — 7 of the 12 contradictions are
  companion-list differences of the class `canonical_commem` folds away on the English side,
  and one is a deliberate correction of a wrong ordinal in the source's own Armenian. The
  contract is "no NEW divergence". Coverage caveat, stated in the module: the Armenian cache
  is 433 days, one representative date per distinct English feast string, so it covers the
  distinct **names** well and per-year calendar behaviour thinly.
- **`dev/audit_hy_variants.py`** — counts every Armenian witness in the cache and reports
  any catalog entry not serving the source's most frequent spelling. Asserted by the test
  above, so it covers every entry rather than pinning individual strings.
- **`tests/test_feast_name_raw.py`** — locks the **raw** `"Liturgical Day"` string
  component-wise, the value downstream actually stores. Contradictions must be 0; omissions
  and exact matches are ratchets. `tests/test_feast.py` compares only the *commemoration
  component*, which strips the position and eve components from both sides and so compared
  `"" == ""` on over half the corpus — that blind spot is what hid all of the above.
- **`tests/test_feast_contract.py`** — source-independent invariants (no placeholder, no
  empty name, `hy` differs from `en`, no repeated or runaway component, no contaminant
  characters) across the whole supported 2001–2027 window. Needs no ground-truth cache, so
  it also covers **2027**, for which sacredtradition.am publishes nothing and no oracle
  test can exist. It asserts no storage limit: the engine serves whatever name the source
  states — the longest is 289 characters, a feast enumerating twelve saints — and how to
  store that belongs to the consumer.
- **`dev/feast_name_review.tsv` — our own ground truth for the English names.** One row
  per distinct feast-name component (392), with the approved English spelling, the source's
  own Armenian beside it as an independent witness, how many days carry it, and the first
  such date. `dev/reference_data/` answers "does the engine match sacredtradition.am?";
  this answers "is the name right?", which no cache of that source can. Reviewing it needs
  no programming: edit the `approved` column in a spreadsheet (GitHub renders the file as a
  table too) and `tests/test_feast_name_review.py` fails until the decision is applied.
  14 rows are marked `review` with an open question — `Jacoc`, `Theodoron`, `coming out of
  Pit`, `Herbivorous Hermits`, `Aret`/Arethas, and others where nothing available
  established the intended English.
- **`tests/test_feast_name_review.py`** — holds the engine to those approved names across
  2001–2027, and requires every component the source publishes to have a review row so a
  re-fetch cannot add a name that escapes review. Needs no cache for the first check.
- **`docs/feast-name-corrections.md`** — every correction below, written up with its
  evidence, and the open questions.
- **`tests/test_source_text.py`** — locks the quality of the SOURCE's feast text rather
  than the engine's fidelity to it. Without it, a re-fetch could pull a new typo from the
  live site into the cache, rebuild it into the shipped artifacts, pass every oracle test
  (the engine would match the source perfectly) and reach the client. A failure means a
  string no human has judged yet; judging it either way — a fix in `source_corrections`, or
  a named clearance in the audit script — makes it quiet again.
- **`dev/audit_source_anomalies.py`** — nine detectors over the source's own text, the
  two strongest cross-checking a feast's English name against its Armenian one.
- **`dev/refresh_artifact_names.py`** — pushes registered text fixes into
  `saint_schedule.json`'s served labels, text only: ids, ordering and every reading stay
  byte-identical, so a name fix cannot smuggle in a readings change.
- **`dev/feast_discrepancy_report.py`** — a classified inventory of every remaining
  feast-name difference, each shown with the two days either side of ground truth for
  context. It now reports no contradiction, no omission and no casing variant on any of
  the 9,496 days with ground truth, so the report itself is no longer committed.

### Changed
- **English feast names now abbreviate the honorific: `Saints …` → `Sts. …`,
  `Saint …` → `St. …`.** This is the largest user-visible change in the release —
  **2,260 days**, roughly a quarter of the corpus — so it is called out on its own rather
  than left inside the ground-truth work below. It is a **style decision**, not a source
  correction: unlike the eighteen text fixes, nothing in the source contradicts itself here.
  The source simply writes the honorific out, and the review approved the abbreviated form
  for all 106 components that carry one. Consumers that match on stored feast strings
  (rather than re-fetching them) will see these change. Registry:
  `dev/feast_name_ground_truth.json`; the reasoning is in `dev/source_corrections`'
  ground-truth section and `docs/feast-name-corrections.md`.
- **`compute_armenian_lectionary` now raises `ValueError` outside 2001–2027.** It used to
  answer for any date, and outside the validated range it fell through to internal
  absence-markers and returned them as names — `2038-02-28` came back as
  `"(commemoration)"`, `2038-02-13` as `"Feast (day not yet in validated table)"`. Those are
  the very strings `tests/test_feast_contract.py` forbids *inside* the range, on the grounds
  that an internal marker is not a name and a consumer can only discard it.
  `MIN_YEAR`/`MAX_YEAR` are now public, read `LECTIONARY_MIN_YEAR`/`LECTIONARY_MAX_YEAR`,
  and `app.py` imports them instead of keeping a second copy of the bound; the endpoint
  still answers out-of-range requests with its own HTTP 400 rather than letting the
  exception surface as a 500. `calculate_liturgical_mode` is exempt — pure arithmetic on the
  paschal cycle, correct for any date. **This is the one behaviour change in the release
  that can break a caller**: code relying on a `dict` for an out-of-range date now sees an
  exception. The previous return value was not usable output.
- **Display-text resolution consolidated into one id-keyed catalog.** Verbose feast/fast
  text used to be produced and stored in four independent places — the table's raw
  `"feast"` strings, `saint_schedule.json`'s labels, five hardcoded string-literal
  families in `engine.py` (position/eve labels), and a flat English→Armenian text map —
  so a single wording change needed edits in all four. `armenian_lectionary/data/
  observance_catalog.json` now holds one canonical `id -> {en, hy}` entry (both
  languages **required**, no nulls) for every distinct commemoration/position/eve
  component (390 entries), and every storage tier carries an ordered `observance_ids`
  list alongside its existing text. Resolution moves to one place,
  `engine._resolve_observance_names`, called once at the `language=` boundary; internal
  computation is otherwise unchanged and the resolved **English** text is byte-identical
  to before across the full 2001–2027 corpus (`dev/verify_observance_catalog.py`: 0
  orphans, 0 missing-`hy` entries).

  Consolidating onto one canonical mapping surfaced four pre-existing bugs that the old
  scattered/composite-scrape translations had been masking (the last two are written up
  under **Fixed** above, since both were user-visible):
  - `saint_schedule.json`'s shipped labels had drifted stale relative to the approved
    ground truth (a prior spelling fix had never actually been pushed into this
    artifact) — invisible to `test_feast.py` because its comparison corrected the
    engine's output before comparing, not the artifact itself.
  - `language="hy"` served **"Ա" (First) Sunday after Pentecost"** for what should always
    read **"Բ" (Second)** — English never has a "First Sunday after Pentecost" (the count
    floors at two), but one scraped composite translation had carried the wrong ordinal
    into the old flat text map. The catalog resolves this to one correct Armenian string
    everywhere; locked by a new regression test
    (`test_language.test_second_sunday_after_pentecost_ordinal`).
  - the Presentation of the Theotokos was serving a 1-of-7 malformed Armenian spelling on
    every Nov 21, because two ground-truth rows for the same name (the source shouts it in
    19 years, title-cases it in 7) minted two catalog entries and the surviving one carried
    the worse Armenian.
  - `Feast day` and `Fast day` resolved to the identical Armenian `Պահք`, which is what
    exposed the source's Dec 9 typo.

  `armenian_lectionary/data/feast_names_hy.json` is no longer read at runtime (kept only
  as a dev-time input to `dev/build_observance_catalog.py`). No public result-dict field
  changed — `"Liturgical Day"` still resolves via the existing `language=` kwarg.

## [1.2.3] — 2026-07-23

### Fixed
- **Reformed ("Soviet") orthography in the `hy` name maps.** The `language="hy"` maps carried
  reformed-orthography spellings the traditional (Mashtots) contract should have caught.
  Two **book** names slipped through `dev/fetch_translations.to_mashtots` because its reversal
  tables had no rule that fired on them — `Numbers` shipped as `Թվեր` (want `Թիւեր`) and
  `Deuteronomy` as `Երկրորդ օրենք` (want `Երկրորդ օրէնք`, `ե→է`). Five **feast** titles carried
  proper-noun reform slips the source typed into otherwise-traditional text: `Դանիել→Դանիէլ`
  (Daniel, three feasts), `Եզեկիել→Եզեկիէլ` (Ezekiel), `Անգե→Անգէ` (Haggai), and the Abgar
  commemoration's `հավատ→հաւատ` (`ավ→աւ`). Feast titles previously bypassed the reversal
  entirely; they now run through the specific-word (proper-noun) pass via a shared
  `to_mashtots_names`, which is safe on feasts — the blanket systematic `/aw/` swap is *not*
  applied there because it would corrupt the genuine consonant `վ` in `Վարդավառ`, `զօրավար`,
  `նախավկայ`. The shipped `book_names_hy.json`/`feast_names_hy.json` carry the corrected forms,
  the dev reversal tables reproduce them on a re-scrape, and two contract tests
  (`tests/test_language.py`) lock it: the book guard gains an `օրենք` marker plus a general vew
  (`վ`) check, and a new feast guard asserts the shipped feast map is a fixed point of
  `to_mashtots_names`. English keys, dates, and reading content are unchanged.

## [1.2.2] — 2026-07-22

### Fixed
- **Malachi book-name typo.** The source truncated the book name on the Presentation-eve
  (Feb 13) block, shipping `Malach 3.1-4` where Malachi 3:1-4 (Մաղաքիա) is meant — the same
  book the source and this engine spell `Malachi` on every other day it appears. The engine
  now serves the canonical `Malachi 3.1-4` everywhere: the hardcoded generative block
  (`engine._PRESENTATION_EVE_BLOCK`) and the shipped `lectionary_data.json` carry the fixed
  spelling directly, and the stale `Malach` key was dropped from the `hy` book-name map (its
  `Malachi` twin already mapped to the same Armenian name, so `language="hy"` still localizes
  the reading). The fold is registered as `dev/source_corrections.apply_book_name_fixes` and
  applied by every `reference_data` reader (`apply_source_corrections`), so the built table
  and `hy` map rebuild with `Malachi` and the ground-truth oracle scores the corrected output
  as a hit (0-wrong contract preserved). No date, reading-content, or feast wording changes.
- **English feast-name misspellings.** The source shipped a family of plain misspellings in the
  English feast text, uniformly its modal spelling and thus surfaced verbatim in the
  `"Liturgical Day"` output: `Staint`→`Saint`, `Theordore`→`Theodore`,
  `Transifiguration`→`Transfiguration`, `Grogoris`→`Grigoris`, `Marcarius`→`Macarius`,
  `Hermongenes`→`Hermogenes`, and in the Eugenios cluster `Alerius`→`Valerius`,
  `Canditus`→`Candidus`, `Eugraphius`→`Eugraphus` (the last three confirmed by the engine's own
  saint id and Armenian rendering). They are folded by the new
  `dev/source_corrections.normalize_feast_spelling`, applied in `apply_source_corrections` (so the
  shipped `lectionary_data.json`, `saint_schedule.json`, and `feast_names_hy.json` rebuild with the
  corrected names) and in `canonical_commem` (so the feast-name test compares like-for-like); the
  three shipped artifacts carry the corrected spelling directly. Also dropped now-redundant
  duplicate keys from the `hy` feast map (the stale `Fiest of …` typo twins of `Feast of …`, and a
  `Hermongenes/Eugraphius` twin). Deliberate name-*variants* (`Phillip`, `Nicolas`, `Zachariah`,
  `Eugenios`, `Simeon`, `Sargius`) are left untouched. No date or reading changes.

## [1.2.1] — 2026-07-22

### Fixed
- **Confusable characters in English feast names.** The source typed a few English feast
  strings with wrong-code-point look-alikes: Cyrillic letters (Cyrillic `Е` in `Eighth day
  of Nativity`, Cyrillic `о` in `…Tatoul…`, from a Cyrillic keyboard) and a curly apostrophe
  (`’`, U+2019) in two possessives (`…St. Mary’s Box`, `…Illuminator’s Commitment…`) where
  every other name uses the ASCII `'`. These had propagated into the shipped English table
  (`lectionary_data.json`) and thus into the `"Liturgical Day"` output, so the text looked
  correct but carried the wrong code points. They are now folded to their canonical twins by
  `dev/source_corrections.normalize_confusables()`, applied at scrape ingestion
  (`dev/fetch_reference.py`) and symmetrically inside `canonical_commem`; the shipped `hy`
  feast-map keys are cleaned in lockstep so those feasts still translate (this also restores
  the map to sorted/reproducible order). No reading, date, or feast wording changes.
- **Build-time guard against future contaminants.** The fold above is a narrow, observed-only
  *fixer*. Backing it is a positive *detector*, `dev/source_corrections.unexpected_chars()`,
  which validates feast/book text against the legitimate character set (ASCII ∪ Armenian
  block ∪ Armenian ligatures ∪ the em-dash `FEAST_SEP`). It is asserted at both build steps
  (`dev/build_table.export_table` for `lectionary_data.json`; `dev/fetch_translations.build`
  for the `hy` maps, keys **and** values) and over the shipped artifacts in the tests — so a
  new look-alike fails the build loudly (and gets added to the fold map) instead of shipping.

### Changed
- **Read-time source corrections consolidated.** The on-read corrections (Easter reading-order
  fix + confusable fold) now live in one helper, `dev/source_corrections.apply_source_corrections()`,
  used by every `reference_data` reader (`dev/analyze.load_all`, `dev/fetch_translations`),
  replacing several ad-hoc call sites. Also fixed a `dev/fetch_reference.py` import
  inconsistency (now uses the same `sys.path` bootstrap + `dev.source_corrections` import as
  its sibling tools) and a file-handle leak in the feast tests.

## [1.2.0] — 2026-07-22

### Added
- **Armenian (`hy`) output.** `compute_armenian_lectionary(date, language="hy")` (and
  `GET /readings?date=…&language=hy`, and `armenian-lectionary --language hy`) now returns
  the feast (`"Liturgical Day"`) and the scripture book names in Classical Armenian.
  `language` defaults to `"en"`; an unsupported value raises `ValueError` (HTTP 400 in the
  API). Provenance fields (`Season`, `Source`, `Confidence`, `Note`) stay in English — they
  are engine annotations, not scraped source data. Every result now carries a
  `"Language"` key (`"en"` or `"hy"`) naming the language of its names. Any feast
  component or book with no known Armenian form is left in English rather than dropped.
- The names ship as two static maps under `armenian_lectionary/data/`
  (`feast_names_hy.json`, `book_names_hy.json`), so the runtime stays fully offline. They are
  scraped once from sacredtradition.am (`iL=0`, Classical Armenian) by the new dev tool
  `dev/fetch_translations.py`, which pairs each English reading with its Armenian counterpart
  by matching the language-independent `chapter.verse` tail and votes the most common
  rendering per feast/book (including per-`FEAST_SEP`-component feast votes so
  engine-composed labels translate too).
- **Traditional (Mashtots) orthography.** The source enters feast titles in Mashtots
  orthography but the book/reading names in Modern-Eastern reformed ("Soviet"/Abeghyan)
  orthography; `dev/fetch_translations.py` reverses the reform on the book names
  (orthography only, preserving the source's words) — e.g. `Ավետարան ըստ Հովհաննեսի` →
  `Աւետարան ըստ Յովհաննէսի`, `…մարգարեությունը` → `…մարգարէութիւնը`. A data-contract test
  guards that both shipped maps are pure Armenian script (no Cyrillic/Latin lookalikes) and
  that the book names carry no reformed markers.

## [1.1.1] — 2026-07-22

### Fixed
- **Feast names no longer run their components together.** The source packs a day's
  calendar-position label, commemoration, and any eve/status note into one field separated
  by `<br>`; the reference fetcher (`dev/fetch_reference.py`) was stripping every tag —
  including `<br>` — to the empty string, mashing them (e.g.
  `Twentieth day of EastertideRemembrance of the Armenian Genocide (1915)`). The fetcher now
  preserves the `<br>` boundary as a ` — ` separator, so the whole pipeline — the ground-truth
  cache, the shipped tables, and the `"Liturgical Day"` output — carries the components
  already split. Example: `Twentieth day of Eastertide — Remembrance of the Armenian Genocide
  (1915)`.

### Changed
- The engine now serves these authoritatively-delimited names directly and composes the
  April-24 Genocide Remembrance note and the Annunciation-collision names on the real
  separator. The previous approach re-derived the component boundary at runtime from a
  position-label vocabulary; that reverse-engineering is **removed** (the boundary comes
  from the source now, not a regex).

Readings are unaffected (one Easter-Sunday reading-order outlier in the source, 2011-04-24,
is normalized to the cross-year consensus so the shipped tables rebuild identically). The
0-wrong readings contract and the 100%-match feast-name contract both still hold.

## [1.1.0] — 2026-07-19

### Added
- **Feast-name accuracy contract.** The `"Liturgical Day"` feast/fast name — returned
  by `compute_armenian_lectionary(...)` and the web `/readings` endpoint — is now a
  supported, source-matched output. The new `tests/test_feast.py` suite locks the
  engine's commemoration against the authoritative ground truth on **all 9,495 days of
  2001–2026 (100% match, no allowlist, no exceptions)**. See the README "Feast-name
  accuracy" section; audit with `python dev/feast_audit.py`.

### Fixed
- Aligned engine feast names to the source wording: the pre-Lent martyr cohort labels
  (Sargis / Atom / Sukias / Voskian / Ghevond) and the embedded Marian / Forerunner /
  Naming / Annunciation composites.
- **Remembrance of the Armenian Genocide (1915)** re-anchored to its fixed civil date
  (April 24); the Easter-keyed table had let the note float onto the wrong day.
- **Fixed/movable collision days** (Feb-13 Presentation-eve, Apr-7 Annunciation) are now
  named by the movable commemoration the source headlines, with the fixed feast composed
  alongside in the source's rank order — instead of the fixed-feast label alone.

Readings are unaffected: these are **name-only** corrections. The readings 0-wrong
contract (`test_full_dataset`) and all coverage/accuracy figures are unchanged.

## [1.0.1]

Prior release. See the git history for details.
