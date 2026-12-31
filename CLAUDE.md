# CLAUDE.md

Guidance for working in this repo. The core is a self-contained, **offline**
engine that returns the Armenian Church's scripture readings for a date, as the
Տօնացոյց (Jerusalem, 1915) appoints them. It is packaged for PyPI as **`armenian-lectionary`** (import name
`armenian_lectionary`) and also served by a thin Flask API on Cloud Run. No
network is used at runtime — readings come from a calendar algorithm
(`armenian_lectionary/engine.py`) plus an embedded validated table
(`armenian_lectionary/data/lectionary_data.json`).

The layout is **flat** (package at repo root), so the dev/test
`sys.path.insert(repo_root)` bootstrap resolves `import armenian_lectionary.engine`
with no install step.

## Layout

| Path | Purpose |
|------|---------|
| `pyproject.toml` | Hatchling build config + metadata; `armenian-lectionary` dist, dynamic version from `armenian_lectionary/__init__.py`, `armenian-lectionary` console script. |
| `armenian_lectionary/__init__.py` | Package init: re-exports the public API and `__version__`. |
| `armenian_lectionary/engine.py` | Offline engine. Public entry: `compute_armenian_lectionary(datetime.date) -> dict`. Internal helpers/constants importable from here. |
| `armenian_lectionary/cli.py` | `armenian-lectionary` console entry point (`main()`). |
| `armenian_lectionary/observance_catalog.py` | `ObservanceCatalog` — `id -> {en, hy, is_fast}` plus the reverse indexes (`id_of`, `names_for`, `text_of`) and the `fast_ids` set, all built in its constructor so they cannot go stale, and `own_day_cache`, the engine's per-liturgical-year own-day scan held per instance. `engine._OBSERVANCE_CATALOG` is one of these. Reads dict-like (`[]`, `.get`, `.items()`, `in`); never written in place. |
| `armenian_lectionary/observance_name.py` | `ObservanceName` — the ordered components of a day's name, and the **only** place the ` — ` component separator is spelled at runtime. Owns the encoding (split/join, drop sets, placement, immutability); holds no domain opinion, so predicates like `engine._is_position_component` are passed in. See "A day's name is a list, not a string" below. |
| `armenian_lectionary/data/lectionary_data.json` | Embedded, cross-year-validated readings table (shipped; loaded once at import). |
| `armenian_lectionary/data/{second_volume_cycles,saint_readings,saint_schedule,continua_sequence}.json` | Shipped source-derived saint & continua data feeding the `second-volume-cycle` and `generative-continua` tiers (Tōnats'oyts Second Volume laydown + Fast-of-Assumption continua). Loaded at import; each degrades to `{}` if absent. |
| `armenian_lectionary/data/renamed_ids.json` | `{old id: current id}` for every id a release renamed or merged: the `"renamed to"` / `"merged into"` redirects of `dev/build_observance_catalog._RETIRED_IDS`, written by that build, each resolving in one lookup. Shipped for consumers migrating stored ids; nothing at runtime reads it. |
| `armenian_lectionary/data/observance_catalog.json` | Shipped `id -> {en, hy, is_fast, is_comm}` catalog for every liturgical-observance display-text component (commemoration/position/eve). The runtime resolution point for `language="hy"` feast/fast text (`engine._resolve_observance_names`), and the public `"Observances"` field (`engine._observances`) — each entry's `id`, `name` and marks, with `"ObservanceIds"` its id projection. A **projection** of the `id`, `is_fast` and `is_comm` columns of `dev/observance_name_review.tsv` — see "Observance ids are stated, not derived" and "A day's observances, and the marks on them" below. Loaded at import; degrades to `{}` if absent (→ English fallback). |
| `armenian_lectionary/data/observance_readings_index.json` | Shipped `readings-hash -> id` index, for the subset of the catalog whose observance is fully determined by its offset from a movable anchor (a dedicated fast weekday, an eve — never a day sharing its table key with a rotating saint). Lets English position/eve text resolve through the catalog too, the same way Armenian already does — see "A rename is a TSV edit, not an `engine.py` edit" below. Built by `dev/build_observance_catalog.py`; loaded at import, degrades to `{}` if absent (→ literal template text). |
| `armenian_lectionary/data/book_names_hy.json` | Shipped English→Armenian map for Bible book heads, for `language="hy"` readings. Scraped once from sacredtradition.am; now rebuilt offline from the git-ignored `dev/reference_data_hy/` cache by `dev/fetch_translations.py`; loaded at import, degrades to `{}` if absent (→ English fallback). |
| `armenian_lectionary/book_names.py` | `NKJV_BOOK_NAMES`, the 21 renames from the source's English book heads to the NKJV's (`St. Paul's Epistle to the Romans` → `Romans`, `Acts of the Apostles` → `Acts`), and `served_citation`. Applied once, as the last step of `compute_armenian_lectionary`, to `ReadingsList`, and before `ReadingsRefs` is built, to its `book`/`citation`/`printed` (in both languages for `ReadingsRefs`); `source_citation` is its inverse, which the alignment uses to hand a moved citation to the Armenian translation. **Rename at output only; shipped data and `book_names_hy.json` keep the source's heads.** Everything before that step (readings-hash lookups, the Armenian translation) reads the source's heads, and a test or dev script comparing served output with the cache passes the cache through `served_citation`. |
| `armenian_lectionary/print_citations.py` | `PrintCitations`: where the printed Տօնացոյց numbers a reading otherwise than the source, its citation replaces the source's, on a day that serves the source's citation under one of the printed proper's observance ids. Applied by `engine._serve_print_citations` in `compute_armenian_lectionary`, after the labels and `ObservanceIds` (both read the source's readings) and before `Services`, the alignment, `ReadingsRefs`, the Armenian translation and the NKJV rename; the result is what `ReadingsRefs[i]["printed"]` serves. Keyed on ids because neither the citation alone (Hosea 14.6-7 is printed three ways) nor the day's other readings (the Fathers of Egypt and Anthony the Hermit serve one list) pick out the proper. `served_readings(readings, ids)` is the source's list as `ReadingsList` serves it (the print's citations, then the 1895 bases): **a test or dev script comparing served output with the cache passes the cache through it**, with the day's `ObservanceIds`; `printed_readings(readings, ids)` stops at the print's citations, the form `printed` and every print-pass register is keyed on. A substitution may add a second piece of the same book: the Song of Songs' Armenian addition after 8:14, served as **chapter 9** (`Song of Solomon 8.14, Song of Solomon 9.1-6`; #79), a chapter no English Bible has. |
| `armenian_lectionary/data/print_citations.json` | The substitutions, a **projection** of `docs/sources/print-serve.tsv` (rows whose `to` differs from `from`; an empty `to`, rule `piece`, drops a reading the print reads inside another of the day's, as Palm Sunday's Song 4.16 and 6.9-11 inside the morning cento 2.8-6.11), written by `python -m dev.print_pass.serve`. Loaded at import; degrades to none if absent (the source's citations). |
| `armenian_lectionary/reading_services.py` | `ReadingServices`: the `service`, `part`, `hour` and `basis` of each reading a day serves, keyed by served citation and the day's `ObservanceIds`, and the readings the book reads again in the day (`entries(readings, ids)`, each entry with the `index` of its reading and `again` for a repeat); `groups(entries)` gathers them one group per service id, in order of first appearance, with the unassigned readings in a last `None` group. `engine._services` builds the public `Services` field from it (`[{id, name, hour, items: [{type, index, part, basis}]}]`, one ordered list per service in printed order; `type` `reading` indexes `ReadingsList`/`ReadingsRefs`, `non_scripture_reading` indexes `NonScriptureReadings`, `psalm` (3.1.0) indexes the top-level `Psalms`, `office_gospel` indexes `OfficeGospels` (`office_gospels.py` below), and later types come as new `type` values with their own top-level list; `ReadingsRefs[].kind` is a different key) and, with `engine._place_non_scripture`, `NonScriptureReadings` (see `non_scripture_readings.py` below), after `_serve_print_citations` (its keys are the served English citations, NKJV heads and the print's numbers, whatever the `language`) and with the day's `ObservanceIds`; it names services and parts in the response's `language` from `service_catalog.json`. On a day the Annunciation joins to a movable day, `engine._annunciation_service_order` puts the services in the day's order (Canon of the Annunciation, p487.009–036). Inferred rule IR-16 (Palm Sunday and the great days, p487.009–017) is applied in the pairing, so it holds in `reading_services.json` itself: `dev/print_pass/services.ir16` reads the feast's readings once, at the start of the day's first office (`IR16_FIRST_OFFICE`; a reading moved out of its own row's service gets `basis: "inferred"`), and drops its Midday re-read rows (`IR16_MIDDAY_DROPPED`); `services.fifty_days` drops the same rows in the Fifty Days by the print (p487.037–038, `FIFTY_DAYS`: not an inferred rule, kept apart from IR-16). `services.nine_days` places the Assumption's fourth and seventh days by their rubric (p524.087–093), a post-pairing pass like the two above, not an inferred rule ([the services doc](docs/sources/tonatsooyts-reading-services.md#the-assumptions-nine-days)). `tests/test_reading_services.py` pins the three (`TestInferredRule16`, `TestTheFiftyDaysMiddayIsTheResurrections`, `TestTheAssumptionsNineDays`). Inferred rule IR-17 (`services.ir17`) reads Palm Sunday's John 12.44-50, which no printed row gives the day, at the Opening of the Doors after the print's John 12.12-23 (`basis: "inferred"`; `TestInferredRule17`), so `services.DECLINED` is empty and no reading in 1924–2532 is in the last, null group. Inferred rule IR-26 (`services.ir26`) reads the feast's readings again at Midday on IR-18's days (a feast of the Mother of God on a Saturday, or December 9 on a Monday, Tuesday or Thursday; `basis: "inferred"`; `TestInferredRule26`); its extras carry `"last": true` where the kind's ids cannot tell it from a Friday that reads the day's pair after the feast, so they apply only where the reading they follow is the day's last. The post-pairing passes run in `services.after_pairing`, which `dev/print_pass/own_days.py` shares. **`Services` points at readings by `index`; a repeat never adds an entry to `ReadingsList` or `ReadingsRefs`**, which bahk persists entry by entry, keyed by span, with order from position. `items` holds only what the print reads in that service (day-level facts go in `Observances`, later `Calendar`). `ReadingsRefs` is always one entry per `ReadingsList` entry; a citation naming several ranges (a Song of Songs reading with its chapter 9, and a reading whose 1895 base is a list, such as a cento) keeps them in the entry's `ranges`; the source's Daniel/Azariah composite is served as the print cites it, `Daniel 3.1-90`. `Services` is keyed on the print's citations (`printed`), not on the bases `ReadingsList` serves. Client loop: `for s in Services: for it in s["items"]: if it["type"] == "reading": ref = ReadingsRefs[it["index"]]`, skipping a `type` it does not know. `basis` values: `rubric`, `office_items` (IR-13), `default` (IR-14), `reread`, `inferred` (IR-16, IR-17, IR-26; on an `office_gospel` item IR-29 to IR-31). Since 3.1.0 (#81) every item also carries `status`, `rules` and `lines` (`basis.py` below), from each row's `rules`, `rubric`, `part_rubric`, `day` and `correction` in `reading_services.json` (`Assignment.rules`, `.lines`, `.correction`). |
| `armenian_lectionary/non_scripture_readings.py` | `NonScriptureReadings` (#135): the seven readings the print appoints that are not scripture (`readings`: `id -> {en, hy, source}`) and their `placements`, each picked out by the day's `ObservanceIds` (`any`) and naming its `service`, `part`, `basis` and `after`, the printed citation of the service's reading it follows (`None`: first). `engine._services` calls `engine._place_non_scripture` after the groups are built and ordered: it inserts an item `{type: "non_scripture_reading", index, part, basis}` (`index` into `NonScriptureReadings`) into the group's `items` right after the first `reading` item whose printed citation is the placement's `after` (or first, past any non-scripture item already there); `after` is never served, the item's place is the order. It returns the top-level `NonScriptureReadings` (`[{id, name, source: {work, date}}]`, named in English; `_localize` names them by id in `language`). A day with no group for the service gets one holding only that item, in `engine._DAY_ORDER` (only the Sons of Thunder's morning, IR-13). **Served by reference only, never the text; nothing moves in `Services`' readings or in any other list** (`tests/test_non_scripture_readings.py`: counts 609 each in 1924–2532 and 27 in 2001–2027, positions, en/hy, and that dropping `NonScriptureReadings`, the `non_scripture_reading` items and the opened group gives the old `Services` on every kind of day). Ճաշոց text is private: the catalog cites it by line id only. |
| `armenian_lectionary/office_gospels.py` | `OfficeGospels` (#85, #128): the Sunday morning office's Myrrhbearers' and Healing Gospels, which the Ժամագիրք prints (scans 179–452 of the same 1915 PDF). `for_sunday(date, easter, mode_number, ids, morning)` picks one of each by the tone (`Mode.Number % 4`: 1 John, 2 Luke, 3 Mark, 0 Matthew; IR-29 for the Myrrhbearers'), the Myrrhbearers' form by the distance from Easter (`form`: `burial` Easter−49…−7, `resurrection` 0…+49, else `whole`; IR-30, IR-31), leaves the Myrrhbearers' out where the morning already reads its citation (Easter, the Bun Barekendan), and the Healing Gospel where the morning reads another Gospel (IR-32) or the day is in `yields_to` (the dominical feasts, printed, and the Cross feasts, IR-32). `engine._serve_office_gospels`, right after `_serve_psalms`, inserts `{type: "office_gospel", index, part: None, basis}` items into the `morning` group (the Myrrhbearers' first, ahead of the psalms, or after `myrrhbearers_after`'s reading on January 5, 6 and 13; the Healing last), opening a `morning` group where there is none, and returns the top-level `OfficeGospels` (`ReadingsRefs`' keys and alignment by `language`, then `id`, `extent`, `source` (`zhamagirk`, or `tonatsooyts` for the one passage only the Տօնացոյց prints), `text_lines`; `kind` is `myrrhbearers`/`healing`). **Never in `ReadingsList` or `ReadingsRefs`; nothing else moves** (`tests/test_office_gospels.py` sweeps every Sunday of 1924–2532 and every day of 2001–2027 against the engine without the data). |
| `armenian_lectionary/alignment.py` | `PrintAlignment` (#78): per served sub-reference (and, where printings differ, per proper's `ids`), its 1895 base (`to`), its mid-verse flags (`mid_verse`) and its target ranges (each with its own `fit`) in the KJV's and Nor Ejmiatsin's numbering. Applied by `engine._serve_print_alignment` in `compute_armenian_lectionary`, **after `Services`** (keyed on the print's citations, as every register before it) and before `ReadingsRefs`, `_localize` and the NKJV rename: `ReadingsList` and `ReadingsRefs`' `citation`/`ranges` serve the base in both languages, `printed` keeps the print's citation, `mid_verse` the register's `partial-*` flags, and `alignment` the ranges of the response's `language` (`LANGUAGE_COLUMNS`: `en` → `kjv`, `hy` → `ne`). A reading's place never moves, so `Services`' indexes are unchanged. **Dev tooling that sweeps the engine to key a register reads `ReadingsRefs[i]["printed"]` (`dev.print_pass.served.printed`), never `ReadingsList`.** All or nothing per citation: a piece with no entry leaves the citation as printed, with `mid_verse` and `alignment` `None`. `tests/test_alignment.py` pins it. |
| `armenian_lectionary/data/print_alignment.json` | The alignment, a **projection** of `docs/sources/print-alignment.tsv` (one entry per register entry, one per line for review), written by `python -m dev.print_pass.align_project`; `--check` exits 1 if it is stale (also `tests/test_alignment.py`). **Never hand-merge it: regenerate it.** Loaded at import; degrades to none if absent (the print's citations, `mid_verse`/`alignment` `None`). A fit cell is one fit for every range of its cell, or one per range joined by ` + ` (`dev/print_pass/align.range_fits`). |
| `armenian_lectionary/psalm_cues.py` | `PsalmCues` (#88, 3.1.0): the served psalm entries by id (`item(id, language)`: `ReadingsRefs`' keys, `kind` `psalm`/`mesedi`, `extent`, `cue`, with `alignment` in the language's numbering) and IR-9's weekday psalm (`ir9_psalm`). Where each is sung is `reading_services.json`'s `psalms` (`ReadingServices.psalms_for(entries, ids)`: each placement's `at`, a citation and its occurrence among the day's entries, and `where`, before or after it). `engine._serve_psalms` runs after `_services`: it inserts each placement's item `{type: "psalm", index, part, basis}` into its group (skipping one whose anchor is in another service that day), then IR-9 at the head of a Nativity-fast Monday-to-Friday Midday with no psalm (`basis: "inferred"`), and returns the top-level `Psalms`, indexed by first appearance; a rubric's reread shares the psalm's index; a cue the print gives again is a new entry. **Dropping the `psalm` items gives `_services`' `Services`** (`tests/test_psalms.py`, every kind of day in 1924–2532). Degrades to none if `psalm_cues.json` is absent. |
| `armenian_lectionary/data/psalm_cues.json` | Projection of `docs/sources/psalm-cues.tsv` (served rows only, and IR-9's weekdays), written by `python -m dev.print_pass.psalms` (`--check` exits 1 if stale). Psalm entries are built here, not by `engine._parse_citation_ref`, which cannot parse a psalm. |
| `docs/sources/psalm-cues.tsv` | The register of the print's psalm and Մեսեդի cues, one row per printed psalm item: the verse (the 1895's numbering), extent, kind, the KJV and NE ranges, and `check` (`auto`, `decided`, `review`, `doubtful`, `declined`). Written by `python -m dev.print_pass.psalms --draft` from the book text, the witnesses and the Ճաշոց draft (outside the repository; its `chashots` column holds line ids only, never text), keeping `decided` rows; decisions are `OVERRIDES` and `WHOLE_FIXES` in `dev/print_pass/psalms.py`. `--check-draft` re-builds it; `--counts` prints its counts. Where each is sung is `reading-services.tsv`'s psalm rows (`item` `psalm`, `at` the reading it is sung before or after; rereads from `services.PSALM_REREADS`, the Eastertide Saturdays from `CARRIED_*`, the Assumption's nine days from `NINE_DAYS_PSALMS`). |
| `armenian_lectionary/data/non_scripture_readings.json` | Projection of `docs/sources/non-scripture-readings.tsv`, written by `python -m dev.print_pass.non_scripture` (`--check` exits 1 if stale; also `tests/test_non_scripture_readings.py`). No book text or engine sweep needed. Degrades to empty if absent (no day serves one). |
| `armenian_lectionary/data/office_gospels.json` | Projection of `docs/sources/office-gospels.tsv`, written by `python -m dev.print_pass.office_gospels` (`--check` exits 1 if stale; `--sweep FIRST LAST` prints the counts by form). Needs no witness: each row's alignment is checked against `print_alignment.json`. Degrades to empty if absent (no day serves one). |
| `armenian_lectionary/basis.py` | `BasisCases` (#81, 3.1.0): the cases a `Basis` entry can name, by id, from `basis_cases.json` (`entry(case, language, lines, observances, omitted)` builds an entry with its keys per `kind`; `sort_key` is `Basis`' order: `print`, `rule` by number, `conflict`), plus the Second Volume rows the engine cites (`second_volume_rows`, the laydown's; `second_volume_feast_rows`) and IR-2's `canon_days` and `day_readings`. `engine._serve_basis`, after `_serve_office_gospels`, finds the day's cases: the rules an item was built with (its `rules`; a single-case rule names its case) and the `_BASIS_FINDERS`, predicates over the date, the ids and the response for the rules that change nothing the engine serves (IR-2, IR-12, IR-18, IR-22, IR-25 and their printed tiers, IR-27, and IR-34 in 1924-2532), the days a tier serves by a rule (IR-1, IR-3 to IR-5, IR-7, IR-10, IR-11, IR-23, IR-24, IR-34's past 2532; not threaded through `_TierResult`, so a laydown row resting on IR-1 is named whichever tier serves it) and the `unresolved-conflicts.md` sections. A finder's `items` adds its rule to the items it concerns (`_headed`: the items printed under a day line); then each item's `status` is set (`provisional`, `inferred`, `printed`; a correction whose `status` is `inferred` makes it `inferred`) and `Basis` is sorted. **Nothing here changes a served reading, name or service**: `tests/test_basis.py` holds every response of 1924-2532 (en) and 2001-2027 (hy), stripped of `Basis` and the new keys, to `tests/data/basis_prebuild_digests.json` (re-record with `python -m tests.test_basis --record` only after checking a change is the only difference). `Basis` is `None` without `basis_cases.json`; the item keys are `None` without `reading_services.json`. `ReadingsRefs[i].correction` is the reading's printed row's (`Assignment.correction`, from `dev/print_pass/corrections.py`: errata §1 misprints and `print-serve.tsv`'s `decided` rows). |
| `armenian_lectionary/data/basis_cases.json` | Projection of `docs/sources/basis-cases.tsv`, `docs/sources/second_volume_laydown.tsv`'s and `second_volume_feast_rows.tsv`'s line ids, and IR-2's canon days (`dev/print_pass/basis.CANON_DAYS`, `print-observance-names.tsv`'s `canons`, `reading-services.tsv`'s rows), written by `python -m dev.print_pass.basis` (`--check` exits 1 if stale). `--counts` prints each case's served days in 1924-2532 and `--days` writes them to the register's `days`, which `tests/test_basis.py` holds. |
| `docs/sources/basis-cases.tsv` | The register of the cases of `Basis` (#81), reviewed by hand: `case` (`IR-n.<slug>`, `print.<slug>`, `conflict.<slug>`), `rule`, `kind`, `status`, `about`, `ref`, `lines` (the case's own; a day adds its own), `days`, `en`, `hy` (empty: the response serves `en` with `text_language: "en"`) and `note` (not served). Tied to `inferred-rules.md`'s table by `tests/test_basis.py` (every adopted rule but IR-0 and IR-6 has a case, with its status; none for a withdrawn or proposed rule; every IR in a `rules` column has one). Which days take a case is the engine's (`engine._BASIS_FINDERS`). **A new inferred rule needs its case here before anything serves it.** |
| `armenian_lectionary/sees.py` | The `see` parameter (#171, 3.1.0; design `docs/sources/traditions-design.md`). `SeeCalendars` reads `data/see_overrides.json`: `edition_for(see, year, year_type)` is `held` (the year's own edition), `projected` (the nearest held edition with readings of the same year type, `engine._year_type`, a tie to the more recent; **not** the taregir, which is Julian) or `not-held`; `read(see, date, year_type)` gives the edition, its page and the day's `Day` (`items` `(cited, serve, default, klass)`, `rubric`, `unmark`). An edition may have a **supplement** (`of` names it; in no year type): the Etchmiadzin 2020 Տօնացանկ, `etchmiadzin-2020-tonatsank` (code `T20`, prefix `T2020`), whose day `read` takes where the edition prints no readings (`supplement_for`: `fills` `silent`/`all`, `projects`, `skip`), with the edition's fast marks (`docs/verification/tonatsank-etchmiadzin-2020.md` §6). `canonical_see` refuses a see not served (`antelias`, alias `cilicia`, `constantinople`, `jerusalem`). `engine._serve_see` applies a day after `_serve_office_gospels` and before `_serve_basis`: un-marks the fasts in `unmark`, rebuilds the `midday` group (`_see_midday`: the listed readings fill the default's slots by identity, then by the span they replace, then in order; free slots are dropped on a clear day, their psalms carried to the next slot; beside a rubric nothing drops), reads a whole day's list (`_see_whole_day`: the default's readings of several offices in their order, the earlier offices' run ending with its office's last reading, so Lazarus Saturday's list is the Liturgy's) for its Midday part only, leaving the other offices the print's and listing a see span for one of their readings in the entry's `unserved`, elsewhere moves a listed reading the default reads only at a later office (`_SEE_LATER_OFFICES`: `evening`, `prefeast`) to Midday, makes no Midday of readings the day reads elsewhere, drops from `ReadingsList`/`ReadingsRefs` a reading no service reads any more, puts a reading in place of the default's at that one's position and appends only a new one, and gives a calendar misprint its `correction` (held year only; a projected year names no misprint class). A day whose list holds a misprint with no meant reading (`Day.unresolved`) is served as the default. `_serve_basis` then skips `calendar` items (`_rests_on`, statuses, `_day_heading`), drops a finder case all of whose items the calendar replaced, and appends `_see_entry`; `_see_source` sets `Source: "oratsoyts"` and the `Note`, `_with_see` the `See` key. **With no `see` nothing runs**: every response is byte-identical to the build without it. Observance names are not changed (no reviewed alias register from the calendars' wording to ids yet). |
| `armenian_lectionary/data/see_overrides.json` | Projection of `docs/sources/oratsoyts-serve.tsv` by `python dev/oratsoyts_serve.py` (`--check` exits 1 if stale; `--counts` prints the design's size table from the engine): per see, its editions (year, codes `E27`/`etchmiadzin-2027`/`E2027`, the PDF's SHA-256, printed days, page runs, changed days; a supplement's `of`, `book`, `errata`, `fills`, `projects`, `skip` from `oratsoyts_serve.SUPPLEMENTS`) and the year types its editions with readings hold (supplements excluded). |
| `docs/sources/oratsoyts-serve.tsv` | The see register: one row per fact, columns `edition date page what cited serve default class note`, `what` one of `edition` (SHA-256), `printed` (the MM-DD list), `pages` (`MM-DD:page` runs), `reading` (each citation of a day whose list is not the default's Midday, or holds a non-exact class: `serve` what is served for it, `default` the default's citation it is or replaces, `class` from `docs/verification/oratsoyts-classes.tsv`), `rubric` (no text kept) and `fast`; `note` is the class record's. Only the calendar's Liturgy block is read (`oratsoyts_serve.blocks`: a rite's group and an evening run are cut). **Drafted, not hand-edited**: `python dev/oratsoyts_serve.py --draft DIR --tonatsank T20` (DIR the maintainer's `Էջմիածին` folder of `<year>.pdf`, with `<year>.pages.txt` from `dev/oratsoyts_pdf.py --pages` or PyMuPDF; T20 the Տօնացանկ's PDF or `dev/tonatsank.py --extract` text, else `$TONATSANK_SOURCE`, read by `dev/tonatsank.py` for the `T20` rows; `--check-draft DIR`). A calendar citation that is the print's outer bounds of a set of excerpts stands for all of them (`oratsoyts_serve.excerpts`: only on a line whose `print-serve.tsv` rows are all the rule `excerpt`; the Holy Forefathers, IR-21). A reviewed change goes into the class record, then redraft. **Never commit Օրացոյց text**: citations, classes, pages and brief quotes only. |
| `docs/sources/second_volume_feast_rows.tsv` | The Second Volume's printed row (line ids only) for February 14, April 7, September 8, November 21, December 9, 23 and 29 in each year type, the rows `Basis` cites that `second_volume_laydown.tsv` does not hold; keyed as the laydown (`taregir`, `easter_md`, `parity`, `date`, `weekday`). |
| `armenian_lectionary/data/{reading_services,service_catalog}.json` | Projections of `docs/sources/reading-services.tsv` (paired with every kind of day the engine serves in 1924–2532) and `docs/sources/service-catalog.tsv`, written by `python -m dev.print_pass.services`. Degrade to empty if absent. |
| `app.py` | Flask web app: `/readings`, `/health`, `/` doc. Imports the package. Range guard + rate limiting live here. |
| `Dockerfile` / `.dockerignore` | Container image for Cloud Run (`pip install .` + gunicorn on `0.0.0.0:$PORT`). |
| `dev/` | **Dev-only** tooling (ground-truth fetch, table build, analysis). Not used at runtime; excluded from the image and package. Writes the shipped JSON via the engine's PATH constants. |
| `dev/observance_names_hy.json` | Dev-only Armenian feast/fast map, scraped once from sacredtradition.am and now rebuilt offline from `dev/reference_data_hy/` by `dev/fetch_translations.py` (`OBSERVANCE_MAP_PATH`). Never read at runtime and not bundled into the wheel — unlike its book-name counterpart below, superseded here by `observance_catalog.json`. Feeds the `source_hy` column in `dev/observance_name_review.tsv`, `dev/audit_source_anomalies.py`'s cross-language contradiction detectors, and `tests/test_language.py`'s orthography guards. |
| `tests/` | `unittest` suite. |
| `docs/sources/print-citations.tsv` | Every citation the printed Տօնացոյց gives, matched to the served ones (exact / near / none; "served" here is `ReadingsRefs[i]["printed"]`, the print's citation before the 1895 base; columns: [`docs/README.md`, Register columns](docs/README.md#register-columns)). Written by `python -m dev.print_pass` from grabar-ocr's `book.bookwide.txt`, which is kept outside the repository; **regenerate it after any change to the served citations.** `tests/test_print_pass.py` checks its served citations against the engine in CI (no book text needed) and, where the text is present, re-builds it byte for byte. Nothing at runtime reads it. |
| `docs/sources/print-serve.tsv` | The register of printed lines whose own day serves another citation: the source's citation (`from`), the one served from 3.0.0 (`to`) and the `rule` that decides it (columns: [`docs/README.md`, Register columns](docs/README.md#register-columns)). Written by `python -m dev.print_pass.serve --draft` from a day-first pairing of the engine's days with `print-citations.tsv` and the decisions stated in `dev/print_pass/serve.py` (holds, decisions, pairings the readings cannot decide); **a decision is an edit there, then a redraft and review of the diff.** `tests/test_print_serve.py` checks the draft reproduces it (one sweep, 1924-2532), each row on its date, the projection, and that every printed line without an exact reading is accounted for. Regenerate `print-citations.tsv` after it changes. |
| `docs/sources/reading-services.tsv` | The register of printed readings and the service, part and hour the Տօնացոյց's rubrics give each, and of the rubrics that read another service's readings again. Its `note` names each inferred rule a row's service or part rests on (IR-13 to IR-17, and IR-26 on the feast rows it reads again at Midday), and IR-20 and IR-21, which decide the verses of Palm Sunday's two Song readings and of the Holy Forefathers' Genesis and 1 Samuel (`services.inferred_rules`); its `rules` column lists them (a psalm row's add IR-13 or IR-14 by its `basis`), served on the items but for the rules the after-pairing passes place (IR-16, IR-17, IR-26: only on the items they move or add; an item a pass moves or reads again in another service drops the row's IR-13, IR-14 and IR-15, `services._moved`). `basis` is the served basis, and `correction` (`how status`) marks a row whose served number is not the print's (`dev/print_pass/corrections.py`). A served citation read on another reading's row (`services.ALIASES`) takes that row's service; one `services.KEPT` keeps there (Nune and Mane's Song of Solomon 3.1-4, IR-33) adds its rule and cites the rubric and the day's heading, not the row's line. Columns: [`docs/README.md`, Register columns](docs/README.md#register-columns). Written by `python -m dev.print_pass.services --draft` from the book text and the rules and decisions in `dev/print_pass/services.py`; **a decision is an edit there, then a redraft and review of the diff, then `python -m dev.print_pass.services`.** `tests/test_reading_services.py` checks the draft reproduces it (with the book text), the projection (one sweep, 1924-2532) and that every served reading has a service but those in `services.DECLINED`. Regenerate the JSON after `print-serve.tsv` changes what is served. |
| `docs/sources/non-scripture-readings.tsv` | The catalog of the seven readings the Տօնացոյց appoints that are not scripture (#135), reviewed by hand: `id`, `en`/`hy` names (the print's own words, with "St." for a saint; g's English says what the reading is, since the print gives only its first words), `work`/`date` (the served `source`), the observance `ids` that pick out the day, `service`, `part`, `basis`, `after` (the printed citation it follows; empty: first), and, not served, `lines` (Տօնացոյց), `rubric`, `chashots` (Ճաշոց PDF line ids only), `kind` and `note`. Evidence and decisions: [the services doc](docs/sources/tonatsooyts-reading-services.md#readings-the-print-appoints-that-are-not-scripture). **An edit here, then `python -m dev.print_pass.non_scripture`.** |
| `docs/sources/office-gospels.tsv` | The register of the Sunday office Gospels, reviewed by hand: one row per Gospel (15), with `kind`, `evangelist`, `extent`, `tones`, the served `citation` and its alignment (as `print-alignment.tsv`), `source` (the book that prints the passage; served), `lines` (the Ժամագիրք's, by the research OCR's line ids, `grabar-ocr/runs/zhamagirk_survey/root`, or the Տօնացոյց's; served as `text_lines`), and, not served, `tonatsooyts`, `days`, `basis`, `rules` and `note`. The days the Healing Gospel gives way to and the January placements are stated in `dev/print_pass/office_gospels.py` (`DOMINICAL`, `CROSS`, `MYRRHBEARERS_AFTER`, with line evidence). **An edit here, then `python -m dev.print_pass.office_gospels`.** Citations and line ids only, never text. |
| `docs/sources/print-alignment.tsv` | The alignment register (#78): one row per (printed line, served sub-reference) of `print-citations.tsv`, plus one per sub-reference printed nowhere (and one per span only a see's calendar serves, `align.see_spans`), with where the print's words sit in the 1895 Grabar Bible, the 1895 base 3.0.0 serves, and the ranges in the KJV's and Nor Ejmiatsin's numbering, each with a fit (columns: [`docs/README.md`, Register columns](docs/README.md#register-columns)). Written by `python -m dev.print_pass.align --draft` from the witnesses (arak29, NE, eng-kjv; never committed, see `dev/print_pass/align_witness.PATHS`) and reviewed by hand (`check` confirmed/decided, kept on a redraft); `--check` re-builds it byte for byte, `--changes` lists what serving the bases changes in 2001-2027. `tests/test_print_alignment.py` checks it without the witnesses (bounds from `tests/data/*_verse_counts.json`, written by `--verse-counts`). Served through its projection, `data/print_alignment.json` (`python -m dev.print_pass.align_project`): **regenerate the JSON after any change to the register.** |
| `docs/observance-names-<year>.tsv` | What every day of 2026 and 2027 is called, in English and Armenian, and by which catalog ids. Written by `python dev/observance_year_table.py 2026 2027 --write`; **regenerate it in every names rebuild.** `tests/test_observance_year_tables.py` regenerates both in-process and fails on any difference. Nothing at runtime reads it. |
| `.github/workflows/release.yml` | Builds and publishes to PyPI (Trusted Publishing) on a `v*` tag. |

## Local development

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt     # web layer
pip install -e .                    # engine package (editable)
python app.py                       # http://127.0.0.1:5001
curl "http://127.0.0.1:5001/readings?date=2026-04-05"
```

Run the container entrypoint locally (mirrors production):
```bash
PORT=8090 gunicorn --bind "0.0.0.0:$PORT" --workers 2 --threads 4 --timeout 60 app:app
```

### Tests
```bash
# self-contained, no cache needed:
python -m unittest tests.test_calendar tests.test_parser tests.test_language \
                   tests.test_observance_contract tests.test_build_registration \
                   tests.test_tier_ladder
python -m unittest discover -s tests -t .                  # everything
```
`test_build_registration` is the only test that drives the shipped-artifact **build**
(`dev/build_observance_catalog.py`) rather than the serving path — it rebuilds the catalog and
the readings index from the tracked ground truth over a simulated TSV rename, so it needs no
cache. See "The build asks for the declaration" below for what it exists to catch.
The full-dataset regression tests (`test_regression`, `test_full_dataset`,
`test_table_build`, `test_observance`, `test_observance_name_raw`) need the git-ignored
`dev/reference_data/` ground-truth cache; they SKIP without it (`@requires_reference_cache`).
The cache is the maintainer's and is never re-fetched: the sacredtradition.am fetchers were
retired, and nothing may fetch that site. Rebuilds start from the committed artifacts.

The feast/fast NAME (`"Liturgical Day"`) — the value bahk persists into `Feast.name` — is
locked by **six** tests at different strengths. Keep all six; each covers what the
others structurally cannot:

| Test | Compares | Needs cache? |
|------|----------|--------------|
| `test_observance_name_raw` | the **raw string**, component-wise on ` — `. Contradictions (engine emits a component the source lacks) must be **0**; omissions and exact matches are ratchets, both now at their limits (0 omissions, 9,496/9,496 exact). | yes (2001–2026) |
| `test_observance_contract` | source-**independent** invariants — no placeholder, no empty name, `hy` differs from `en`, no repeated or runaway component, clean characters. Deliberately asserts **no storage limit**: how to store a name is the consumer's problem. | **no** (2001–2027) |
| `test_observance` | only the *commemoration component*. Narrowest: it strips the position/eve components from both sides, so >50% of days compare `"" == ""`. | yes (2001–2026) |
| `test_source_text` | the **source's own** text quality, not the engine's fidelity to it — see below. | yes (2001–2026) |
| `test_observance_name_review` | the engine against **our own** approved names (`dev/observance_name_review.tsv`) — the only one that can fail because a name is *wrong*. | mostly **no** |
| `test_label_rules` | the position/eve **rule** against the source, not the served name — `engine._position_label` / `_eve_label` directly. The only one that can see a rule regression the validated table masks. MISMATCH, EXTRA and END-TO-END LOST are hard 0s; it imports `collect()` from the two verifier scripts so report and test cannot drift. | yes (2001–2026) |

That last stripping is why `test_observance` alone was not enough — the engine shipped a name
the source contradicted on 41 days, and six more as bare placeholders, entirely invisible
to it. `test_observance_contract` needs no ground truth, so it is the only cover for **2027**:
sacredtradition.am publishes nothing for that year, so the cache's 365 days for it are
empty and no oracle test can assert anything about them.

The governing rule for any new difference from the source: it must be either counted by a
ratchet or registered in `dev/source_corrections`. Nothing passes silently.

### The tier ladder is data, so its order is asserted

`_compute_lectionary` resolves a date by walking `engine._TIERS`, an ordered tuple of
thirteen `_tier_*` adapters, each returning a `_TierResult` or `None`. Precedence **is**
that order — it used to be the physical order of thirteen `if`/`return` paragraphs, where
moving one was a conspicuous edit.

It is now a one-token change that reads like tidying, and nothing in CI was watching.
Swapping the first two (`_tier_prelent_cohort` above `_tier_validated_table` — the
precedence that adapter's own comment argues for) changes what **117 days** serve, under a
different `Source`, and the whole suite stayed green: it is caught by one
`test_regression` test, and the cache that test needs is git-ignored, so CI skips it.
`_tier_presentation_eve` above `_tier_first_volume_winter_continua` was a second such gap.
The tuple also looks more forgiving than it is — 8 of its 12 adjacent swaps change no
output at all, because those tiers never claim the same date.

`tests/test_tier_ladder.py` states the ladder instead: every adapter is on it **once, in
definition order** (so the file still reads top-to-bottom as the precedence it
implements), `_tier_fallback` is last and unconditional, and each of the **21 real
precedence relations** is pinned to a date where *both* tiers apply. Needs no cache, so it
runs on every push; it fails on all 12 adjacent swaps and on a dropped, duplicated or
non-`_TierResult`-returning adapter.

Working rules:

- **Reordering `_TIERS` means moving the adapter's definition too.** That is deliberate
  friction: it is what makes a precedence change look like one again.
- **A tier's `Note` lives in a module-level `_NOTE_*` constant**, not inline in the
  adapter. Twelve of them, hoisted above the ladder so it reads as thirteen short
  decisions rather than thirteen paragraphs of prose. The text is served verbatim, so
  reflowing one changes the API response — verify against the reference dump, not by eye.
- **The ladder ends in a `for`/`else` that raises.** Unreachable while `_tier_fallback` is
  last and unconditional, and stated so that a bad reorder fails naming the date and the
  ladder rather than as an `AttributeError` on `None` three lines later.
- **`_tier_second_volume_row` is first, and fires only outside the reference cache.** It
  serves the Second Volume's printed row (`second_volume_laydown.tsv`) in a year type --
  Easter month-day and leap parity -- with no year in 2001-2026
  (`_REFERENCE_CACHE_YEAR_TYPES`, fixed, not `MIN_YEAR`/`MAX_YEAR`), where the table only
  replays a coordinate. It returns `None` in every cached year type, and wherever the
  ladder below already serves the row, so its pins lie past `MAX_YEAR`. A row resting on
  an inferred rule is served as `Confidence: "inferred-rule"` with a Note naming the rule.
  On a winter Wednesday or Friday the section has no laydown row for, it serves the week the
  section borrows from after Vardavar by inferred rule IR-34 (`_borrowed_weekday`: the
  pair of `_FV_WINTER_CONTINUA`, `Source: "first-volume-continua"`, `inferred-rule`), where
  the ladder below serves the plain weekly fast without that pair: only February 4 and 6
  of an Easter April 25 leap year (24 days, first 3784).
  A row headed by a canon outside the saint pools needs an entry in
  `_SECOND_VOLUME_FEAST_CANONS`, or the build refuses it; so does a canon a row's rubric
  reads (the laydown's `reads`, the record's fifth element), which
  `_serve_second_volume_reads` serves after the ladder in every year type, cached or not. Stated per year type and per
  row in `tests/test_second_volume_row.py`; `dev/audit_shadowed_tiers.py` holds each of
  its win days to the laydown (verdicts `printed` / `inferred-rule`), not to the table; plan and counts in
  `docs/sources/verification-verify-second-volume.md` section 6.4.
- **A new tier needs a pin.** `test_the_pins_cover_every_contended_adjacency` fails if a
  new adapter makes a fifth adjacency contended and nothing pins it. Find the date by
  scanning the range for days where more than one tier returns non-`None`.
- **A pin's `loser` must genuinely apply on that date**, or it asserts coverage rather
  than precedence; `test_every_pin_actually_contends` enforces it.
- `_tier_generative_saint` and `_tier_fallback` **win on no date** in 2001–2027 — the
  first is shadowed by `_tier_validated_table` and `_tier_cycle_saint` (it applies on
  1,904 days), the second because every day in range is claimed earlier. Neither is dead
  code: the range is env-overridable and `_compute_lectionary` has no range guard.
  `tests/test_shadowed_tiers.py` is what exercises the two bodies. Neither wins on any day
  to `PROBE_TO` any more, so it asserts why: every saint-zone weekday without a table entry
  has a printed Second Volume row, and `_tier_generative_saint`'s body is reached by
  withholding `_CYCLE_SAINTS` on one date. Should either tier win again, it asserts that
  `_tier_generative_saint`'s readings are attested by the validated table (a twin at the
  same zone-saint coordinate, or the identity's dominant validated reading set) and that
  `_tier_fallback` serves none at all. The
  **shadowing itself is not pinned**: it is a fact about the current data, and one more
  validated coordinate would change it.
- **`_tier_generative_saint` is not leftover scaffolding, despite winning nothing.** Its
  original job — filling in-range blanks — went to `_tier_cycle_saint`. What is left is
  the complement of two deliberate conservatism rules: `build_table`'s
  `_consistent(items, 2)` drops any coordinate seen in only one year, and `_CYCLE_SAINTS`
  carries only the days each year-type's Second Volume page prints. Since 2.2.0 the
  Second Volume's printed rows cover every day that used to fall in both holes (0 days to
  3200). Its low agreement with
  `_tier_cycle_saint` measures the floating-saint days it is never allowed to serve, not
  the days it does.
- **Audit the shadowed tiers past `PROBE_TO` after a change to the ladder or its data:**

  ```bash
  python dev/audit_shadowed_tiers.py --to 3200   # exit 0 iff no win day is unverified
  ```

  `PROBE_TO` (2532) bounds what CI checks, not what is served: `LECTIONARY_MAX_YEAR` has
  no upper limit by default (9998). To 2532 there are 0 unverified win days, and neither
  `_tier_generative_saint` nor `_tier_fallback` wins on any day; `--to 3200` reports the
  same. The three 2152 days that used to stop it (`2152-02-01`, `-02-03`, `-02-12`, where
  the PN zone runs out of saint coordinates) are served by the Second Volume's printed
  rows since 2.2.0.

### The source is not automatically right

The engine now matches the source on every day it publishes, which means each of the
source's own typos is a name the engine serves. `dev/audit_source_anomalies.py` looks for
those, and `test_source_text` keeps its detectors silent. The strongest of them compare a
feast's English name against **its own Armenian name** — the source stating the same fact
twice, so it can be caught contradicting itself. That is how the Council of Ephesus was
found dated `AD 341` in English and `431` in Armenian, and Pentecost called the
`Fifteenth day of Eastertide` where the Armenian says fiftieth.

Registered repairs live in the `approved_en` column of `dev/observance_name_review.tsv`, each
justified by the source contradicting itself rather than by editorial preference (with one
declared exception — see the doc). `apply_ground_truth` resolves a component by **looking
it up whole**: `source_en` is a key into that table and a record for the reviewer, never an
ingredient in the answer, which is always `approved_en` verbatim. When one lands, the
shipped artifacts must be rebuilt with it — including `saint_schedule.json`, whose feast
labels are served directly (`dev/refresh_artifact_names.py`). Every correction is written
up, with its evidence, in [`docs/observance-name-corrections.md`](docs/observance-name-corrections.md).

### Our own ground truth: `dev/observance_name_review.tsv`

`dev/reference_data/` is *sacredtradition.am's* ground truth. **`dev/observance_name_review.tsv`
is ours** — one row per distinct name component with the English a human approved, the
source's own Armenian beside it, and the questions still open. It is the only name test
that can fail because a name is *wrong* rather than because it differs from the source.

The columns are symmetric across the two languages, which is the whole shape of the file:

| | English | Armenian |
|---|---|---|
| what sacredtradition.am published, never edited | `source_en` | `source_hy` |
| what the engine must serve — the decision | `approved_en` | `approved_hy` |

On a **composite** row (a packed day whose approved name splits into several canons) the
two `approved_*` cells are not a decision but a projection of the halves' rows — see
`component_ids` under "Observance ids are stated, not derived".

`source_en` is also the stable key everything downstream joins on. `approved_hy` is stated
on **every** row, not only where it differs from the scrape (394 of 397 are equal), for the
same reason `approved_en` is: it is a decision about what we serve, not a patch on someone
else's text. Keeping `source_hy` separate is what lets the Armenian remain the independent
witness that justifies most of the English corrections — an edit to `approved_hy` cannot
quietly erase the evidence for one.

The review loop, and why it is safe to hand to a non-programmer:

1. open the TSV (a spreadsheet, or GitHub, which renders it as a table);
2. edit `approved_en` (or `approved_hy`) where the text should read differently, and say
   why in `note`. Leave the `source_*` columns alone — they are the record of what was
   published. `id` (below) is preserved the same way;
3. `tests/test_observance_name_review.py` now fails, naming the row;
4. rebuild (order below), and it passes. The row **is** the registration — there is no
   second place to state a name. `build_ground_truth.py` freezes it and
   `apply_ground_truth` looks it up.

`python dev/observance_name_review.py` refreshes the file and **never discards human edits**;
`--check` reports rows whose approved name the engine does not yet serve. Rows come from
two places: every distinct component the source published (from the cache, keyed by its raw
text) and every position/eve label the engine *composes*, which the source may print less
specifically — `status = generated` marks the latter.

### Observance ids are stated, not derived

`observance_catalog.json` is the `id -> {en, hy}` table the engine resolves Armenian
through, and its keys are meant to be what a consumer stores instead of display text.
That only works if an id does not move under them. bahk keyed `Feast` on the name, and 1.3.0's
corrections made 158 of its 429 stored names unreachable, stranding curated icons and
generated contexts behind them with nothing raised; an id that shifted when its text was
corrected would reproduce that exactly, only harder to notice.

So the id lives in the **`id` column of `dev/observance_name_review.tsv`**, beside the human
decision about what the observance is called, and the catalog is a straight projection:

```
{row.id: {"en": row.approved_en, "hy": row.approved_hy, "is_fast": row.is_fast == "x"}}
```

Correcting a name edits `approved_en`; the id stays put because nothing recomputes it. There
is no reuse-by-text lookup and no registry of superseded spellings — both existed only to
paper over ids being derived from the text they were supposed to outlive.

Working rules:

- **Never change an id outside a major release.** Renaming one is a breaking change for
  every consumer that persisted it, with no way for them to detect it. A major release may
  rename or merge ids the maintainer approves (3.0.0 did 14, CHANGELOG "Renamed ids"): edit
  the TSV's `id` cell (never the JSON), declare the old id in `_RETIRED_IDS` as
  `"renamed to X"` / `"merged into X"`, repoint every redirect that targeted the old id so
  none chains, update the hand-kept inputs that name it (grep the tree), and rebuild. The
  build writes the redirects to `armenian_lectionary/data/renamed_ids.json`, the map the
  release ships (`tests/test_retired_ids.py` holds it to `_RETIRED_IDS`), and
  `dev/refresh_artifact_names.py --write` follows a redirect once to move the ids
  `saint_schedule.json` stores, which is never regenerated.
- **A genuinely new observance needs an id**, and `build_observance_catalog.py --mint`
  assigns one, writing it back to the TSV. The build refuses to write until every served
  component has one.
- **A composite row states its halves in `component_ids`**, and its `approved_en` /
  `approved_hy` are a **projection** of them — `build_ground_truth._compose` rejoins the
  halves' current text every rebuild, so the stored text is a record, not a source. Edit
  the HALF's row to rename a canon; the twelve composites follow on their own. The link is
  frozen once (by `observance_name_review._component_ids_for`, while the halves still
  resolve by text) and is immutable thereafter, exactly as `id` is — because text is what a
  rename moves. Three rows pack the Atomian generals, and while they quoted that canon by
  text, renaming it left all three quoting the old name and the catalog build refused.
  Pinned by `tests/test_rename_reaches_the_served_name.py`.
- **Leave `id` empty** for a row that is not one served observance: a whole day (the
  comma-joined "Fast day, Remembrance of the Ten Virgins", whose halves have their own
  ids), or a minority source spelling nothing reaches. Text the table *stores* keeps its id
  even where a higher-precedence tier shadows it at runtime — the artifacts still resolve.
  **Say why in `note`**, via `observance_name_review.NO_ID_REASONS` so it survives a rebuild:
  `test_every_id_less_row_says_why` fails on a bare empty id, because an id missing on
  purpose and an id missing by accident are otherwise indistinguishable, and the accident
  leaves a served observance unaddressable.
- **Retiring an id is declared**, in `_RETIRED_IDS` with the reason, or the build fails
  naming it. Reviving one fails too, unless it leaves `_RETIRED_IDS` because the same
  observance comes back (`theodore_the_general` in 3.0.0).
- **One observance is one CANON, not one printed line.** The Tōnats'oyts sets each saint's
  feast out as its own canon (First Volume pp.460–462, 464–465) and the Second Volume packs
  several onto one line when the taregir leaves few days for them, naming only the first
  "for the sake of brevity" (preface, Sixth, p.556). So a line like `Sts. Vahan of Goghtn,
  Gordius, Polyeuctus and Grigoris` is a **day**. Its `approved_en`/`approved_hy` split it
  on `_OBSERVANCE_SEP`, each canon keeps its own id, and the row itself gets none — the same
  shape as the comma-joined `Fast day, Remembrance of the Ten Virgins`. Group or split only
  on First Volume evidence, never on how similar two strings look.
  - A canon the source never publishes alone still needs a row and an id;
    `observance_name_review.py` emits one (`status = split`) from the halves of a split approved
    name, and its Armenian is stated by hand because there is no standalone scrape of it.
  - `engine._PACKED_POOLS` enumerates the two pools **by id** (`engine.packed_pool(sid)`;
    `dev/observance_ids.pool_of_text` is the text-keyed wrapper the reports use). It is what
    lets the discrepancy reports call a day where the engine serves more canons than the
    source printed an `EXPANSION` rather than a contradiction — the book's own instruction,
    kept visible and ratcheted. It lives in the engine because the runtime needs it too:
    see the next bullet.
  - **The preface-Sixth warrant is conditional, and the condition is enforced per date.**
    A companion is packed only where the taregir left it no day of its own;
    `engine._drop_owned_companions` asks that against `engine._canons_with_own_day(ly)`,
    the liturgical year's own laydown. It is a **per-date overlay**, in the
    `_apply_position_label` family and for the same reason: the packing is stored against a
    liturgical coordinate that civil years disagree about. A head canon is never dropped, so
    this only ever removes a name. Warrant and pages:
    `docs/sources/tonatsooyts-packed-saint-pools.md`; results and residual: docs §7b and
    `dev/audit_duplicate_commemorations.py`.
  - The engine serves **one packing per liturgical coordinate**; which canons the source
    names varies by year-type. That is the residual 5 English / 4 Armenian omissions, and
    closing it is a readings-provenance change (docs §7).

Invariants the build enforces, each of which was violable before: ids unique, English
unique (no two observances under one display string), no component carrying `_OBSERVANCE_SEP` in
its own text, every served component covered, nothing shipped silently dropped.

Dev tooling:
```bash
python dev/audit_source_anomalies.py     # errors in the SOURCE's own feast text
python dev/observance_name_review.py          # refresh dev/observance_name_review.tsv (our own GT)
python dev/refresh_artifact_names.py     # push registered fixes into saint_schedule.json
python dev/observance_discrepancy_report.py   # engine vs. source, classified (now: 0 findings)
python dev/verify_position_labels.py     # engine._position_label vs. every cached label
python dev/verify_eve_labels.py          # engine._eve_label vs. every cached eve note
                                         #   (both ratcheted by tests/test_label_rules.py)
python dev/observance_audit.py                # residual commemoration mismatches
python dev/audit_duplicate_commemorations.py  # a canon kept twice in one liturgical year
python dev/observance_year_table.py 2026 2027 --write   # docs/observance-names-<year>.tsv
```

The last two are **cross-day** checks, and that is the point: every other name check above
compares one day to the source, so a canon the engine keeps twice a year is invisible to
all of them (the packed day is a declared `EXPANSION`, the canon's own day is exact —
neither is wrong alone). `audit_duplicate_commemorations.py` needs no ground truth, which
is also what lets it cover **2027**; its ratchet is `tests/test_duplicate_commemorations.py`
and the by-design recurrences are declared in `observance_ids._RECURRING_OBSERVANCES`. See
docs §7b. `observance_year_table.py` writes the reviewing artifact that surfaced it —
a year per page, each day's ids positionally aligned with the words they stand for. Its
output **is checked in** (`docs/observance-names-2026.tsv`, `-2027.tsv`), and
`tests/test_observance_year_tables.py` regenerates both in-process (no cache, so in CI too)
and fails on any difference, printing the command that rewrites them. Rewrite them in every
names rebuild (last step below).

**After any change to `dev/source_corrections`**, rebuild in this order and re-run the
suite — the table and the `hy` map are keyed on the corrected English, so a partial
rebuild leaves days with no Armenian name:
```bash
python dev/fetch_translations.py               # feast/book *_names_hy.json (offline
                                               #   from dev/reference_data_hy/; never fetches)
python dev/observance_name_review.py                # refresh the TSV (never discards edits)
python dev/build_ground_truth.py               # freeze observance_name_review.tsv edits
python dev/build_observance_catalog.py         # observance_catalog.json + observance_readings_index.json
python dev/build_table.py                      # lectionary_data.json
python dev/refresh_artifact_names.py --write   # saint_schedule labels
python dev/observance_year_table.py 2026 2027 --write   # docs/observance-names-<year>.tsv
```
Step 1 never fetches: if a representative date's page is missing from
`dev/reference_data_hy/`, it lists the page's URL and stops before writing anything. A day
that a `source_corrections.DAY_REWRITES` entry changed is not paired with the source's page
where it was changed, since the page still carries what was replaced. A day is never picked
to represent a name or book head its rewrite changed; a later day stating it unrewritten is
picked instead, and one only rewritten days state gets no vote. A day with both rewritten is
never picked, so it needs no page. It prints each case. Today: 2006-09-02 (September 2,
readings not paired) and the December 5 joined name, which only the rewritten Dec 5
Saturdays state, so 2009-12-05's page is not needed. No Armenian is invented for that name:
the engine serves 2009-12-05 from `approved_hy` of its two observances,
`nicholas_wonderworker_the_bishop` and `gregory_the_wonderworker`. A new day rewrite goes in
`DAY_REWRITES`, or this step pairs the corrected English with the source's original page.
The catalog comes **before** the table, not after: `dev/build_table.py` stamps an
`observance_ids` list onto every entry and fails loudly on a component the catalog does not
cover. And `observance_name_review.py` comes first, because a correction that introduces new
served text needs a row (and an id) before anything downstream can resolve it.
### An inferred rule is registered, not buried

The package interprets and serves the 1915 Տօնացոյց. Other sources (an official Օրացոյց,
the Ճաշոց of 1967, sacredtradition.am, the Companion) improve the interpretation only where the print is
unclear or mistyped, and never contradict it: where the print is clear, it is served even
when a calendar prints otherwise (IR-8 was withdrawn for this, 2026-12-11).

Some days cannot be settled from the print: the Տօնացոյց is silent, or its nearest sentence
does not reach the case. Where the logic of the book and precedent (sacredtradition.am, and
an official Օրացոյց when one is to hand) point to an answer, that answer is an **inferred
rule**, and it is written up in [`docs/sources/inferred-rules.md`](docs/sources/inferred-rules.md)
before anything is built on it: the rule, why it is not printed, the printed precedents
with line ids, the outside precedent, every place it is applied, and what would confirm or
overturn it. A rule is `adopted` only on the maintainer's decision; a `proposed` one ships
nothing. Data that rests on one says so where it lives: a laydown row without line ids has
a `basis` that starts `not printed: inferred rule IR-n`, and `test_second_volume_cycles`
fails if the register has no such entry. Never present an inferred rule as a printed rubric,
in a docstring, a `Source` value or a report.

A day the engine serves by an adopted inferred rule says so in the response:
`Confidence: "inferred-rule"`, with a `Note` that names the rule id and
`docs/sources/inferred-rules.md` (IR-3, IR-4, IR-5, IR-7, IR-10, IR-11, IR-23, IR-24;
counted by `tests/test_print_corrections.py`; IR-34's 24 days, all past 2532, by
`tests/test_second_volume_row.py`). Most are set by a tier of the ladder. A joined
day whose second proper a rule adds (IR-4 on January 11 and 12, IR-23, IR-24) is set after it, by
`engine._serve_joined_days`, a post-pass in `compute_armenian_lectionary` keyed on the day's
`ObservanceIds` (after the overlays, before `_serve_print_citations`): so
`_compute_lectionary` does not show those days as `inferred-rule`, and a test or dev script
that rebuilds the served list from it runs the post-pass too. The same holds for
`engine._serve_second_volume_reads`, run right after it on printed rows (Abgar's Tuesday
reads Theodosius's Book and Gospel, `SECOND_VOLUME_READS_DAYS` above): it returns the ids
the registers behind `Services` (the print's citations, the reading services, the
alignment) are keyed on, `engine._proper_ids(d, ObservanceIds)`, and a dev sweep that keys
one of those registers on a response uses `_proper_ids` too. The psalm and the office
Gospels stay keyed on `ObservanceIds`. IR-12 is the stated exception (and IR-27, and IR-34 in 1924-2532, adopted so, 2026-12-30): it changes no reading,
and its days keep their `Source` and `Confidence`; since 3.1.0 its `Basis` entry names it
(#81 added `Basis` and redefined nothing). Where such a rule adds readings to a day the source
publishes, the addition is listed in `dev/source_corrections.INFERRED_RULE_ADDITIONS` (what
is read before the source's list and what after), and the oracle tests apply it through
`apply_inferred_rule_additions`. A question the print leaves open and the
sources answer differently is recorded in `docs/sources/unresolved-conflicts.md`.

### Departing from the source's readings

Four registries in `dev/source_corrections.py`, each read by the table build or by the
oracle tests, so a reading that differs from sacredtradition.am is always stated:

- `CITATION_CORRECTIONS`, `apply_nicholas_joined_saturday` and
  `apply_james_and_simon_readings`: the source's day is corrected when the cache is read,
  so the table is built from the print's reading and the day stays `validated-table`. The
  last two (and any later day rewrite) are listed in `DAY_REWRITES`, which
  `dev/fetch_translations.py` reads to keep a rewritten day from pairing with the source's
  Armenian page.
- `WITHHELD_TABLE_KEYS`: a key the source states consistently is kept out of the table,
  so a rule of the engine serves the day under its own `Source`.
- `INFERRED_RULE_ADDITIONS`: readings an inferred rule adds; not applied on read.
- `SECOND_VOLUME_READS_DAYS`: the cached days where a Second Volume row's rubric reads
  another canon's Book and Gospel (Abgar's Tuesday in 14 sections reads Theodosius's; the
  laydown's `reads` column). Not applied on read, because the day's table key is shared
  with sections that print no rubric; the engine serves it by the post-pass
  `engine._serve_second_volume_reads`, and the oracle tests apply it through
  `apply_second_volume_reads`. A test pins the dates to the cached days the post-pass reaches.

Every discrepancy found between our sources (the print, the official Օրացոյցներ, the
Ճաշոց, sacredtradition.am) is written up under `docs/verification/`, and the README's
"Where the engine differs from each source" table summarizes each register: keep its counts
in step when a register changes.

After a change that alters a day's readings, run `build_table.py`, then
`build_observance_catalog.py`, then `build_table.py` again: the readings index is keyed
on the served readings, and the table stamps ids through it. Stop when neither changes.
Then run `python dev/observance_year_table.py 2026 2027 --write`: the year tables carry each
day's `Source` and season as well as its names.

`second_volume_cycles.json` is built by `dev/build_cycles_from_laydown.py` from
`docs/sources/second_volume_laydown.tsv` (one row per printed Second Volume day, with line
ids); `tests/test_second_volume_cycles.py` keeps the two in step. To change what the cycle
tier serves, edit the laydown row and rebuild. `dev/build_second_volume_cycles.py` is the
superseded generator (it parsed the old OCR's English translation) and must not be run: it
would overwrite the artifact. It read the grabar-ocr translation rather than anything in
this repo. It refuses to run without `dev/reference_data/`: the cache-consistency filter
is the only thing keeping the tier honest, and it used to skip silently and ship ~269
entries ground truth contradicts.

`dev/saint_schedule.py` **is** still excluded, and measurably so: regenerating it changes 155
days' tier or name and 72 days' readings. That drift predates this work and needs its own
reviewed change.

**The id is served, not just internal.** `compute_armenian_lectionary` carries it as
`"ObservanceIds"` — the stable id of each component of `"Liturgical Day"`, in order,
independent of `language` — so a consumer can key on it directly instead of reimplementing
this resolution against the display string (`engine._observance_ids`, a plain reverse
lookup through `_OBSERVANCE_CATALOG.id_of` over the already-served, post-overlay label; see
`tests/test_observance_ids.py`). All-or-nothing, like every other id lookup here: `[]` if
any component has no catalog entry.

### A day's observances, and the marks on them

`"Observances"` is `"Liturgical Day"` served as the ordered list it already is internally —
one dict per component, in served order:

```python
>>> compute_armenian_lectionary(datetime.date(2026, 4, 3))["Observances"]
[{'id': 'great_friday', 'name': 'Great Friday', 'is_fast': True, 'is_comm': False},
 {'id': 'passion_crucifixion_burial', 'name': 'Remembrance of the Passion, …',
  'is_fast': False, 'is_comm': True}]
```

`engine._observances` builds it, and it is the **one** resolution of a day's name into
observances: `"ObservanceIds"` is its id projection (`engine._ids_of`), not a second pass,
so the two cannot disagree. `name` is the served component verbatim, and `_localize`
rewrites it *by id* through the same catalog entry `_resolve_observance_names` uses for the
joined string — so `" — ".join(o["name"] for o in Observances)` reproduces
`"Liturgical Day"` in either language, and no consumer splits the display string.

**Why one array of dicts and not one array per attribute.** The first cut served `FastIds`
and `CommemorationIds` beside `ObservanceIds`: the same table stored transposed. A consumer
asking "what is true of *this* observance" had to re-join the arrays by membership, every
array restated ids already present, and each new attribute cost a new top-level field — a
schema change, a CHANGELOG entry, a consumer update. Here an attribute is a **key**, so
adding one changes no field. It also gave `[]` two meanings: `ObservanceIds == []` says
"this day did not resolve", while `FastIds == []` said "no fast", and on a thin checkout
(no `observance_catalog.json`, which the loader degrades to an empty catalog by design)
*every* day is `[]` — so Great Lent reported as having no fast rather than as unresolvable.
One array has one meaning.

Working rules:

- **A new observance attribute is a new key in the entry, never a new top-level field.**
  If it answers a question about one canon, it goes here; if it is a fact about the *date*,
  it belongs in the reserved top-level `Calendar` object instead (`weekday`, `is_sunday`,
  `is_fast_day`, `fast_context`). The test is whether the fact would change if you deleted
  one of the day's observances.
- **Never collapse independent marks into one `kind` enum.** `is_fast` and `is_comm`
  overlap on 7 ids; an enum would re-impose the false exclusivity that made "the
  complement of `FastIds`" wrong in the first place.
- **Always emit every attribute the engine knows, as a real bool.** `_observances` coerces
  with `bool(entry.get(...))` so a thin or older catalog entry serves `False`, not `None` —
  the API promises a boolean and the degrade-to-empty convention must not leak a third
  value. A key *missing* from an entry therefore means an older engine, not a liturgical
  claim.
- **Resolution stays all-or-nothing**, as `ObservanceIds` has been since 2.0.0: `[]` if any
  component has no catalog entry, since a partial list would silently identify a different
  day. **Check `Observances` is non-empty before reading the attributes.** The intended fix
  is to stop serving the blank list at all — with the shipped catalog every day in range
  resolves, so an empty list is a broken install or a broken build, and raising says so
  where `[]` does not. That changes `ObservanceIds`' published 2.0.0 contract, so it is its
  own change.

The two marks below are per-*observance* human decisions, each a column in
`dev/observance_name_review.tsv` beside `id`, reviewed and frozen exactly like every other
column there: `dev/build_ground_truth.py` carries each into
`observance_name_ground_truth.json` untouched, `dev/build_observance_catalog.py` stamps
each into `observance_catalog.json` as a boolean alongside `en`/`hy`, and
`ObservanceCatalog` indexes each in `__init__` from the entries the instance was
constructed with — the same "cannot go stale" pattern as its two text indexes. There is no
composition and no inference: a row with no `id` names no observance, so a mark on one is
ignored.

### Fasts are marked per observance id

`is_fast` is `"x"` if the observance is a fast, blank otherwise, indexed as
`ObservanceCatalog.fast_ids`.

#### What is marked, and on whose authority

102 ids. The artifact is the authority — `python3 -c "import json; c =
json.load(open('armenian_lectionary/data/observance_catalog.json')); print(sorted(k for k, v
in c.items() if v['is_fast']))"` — but the shape of it, and the warrant, is this:

| | n | the mark rests on |
|---|--:|---|
| the nine week-long named fasts, per day (`nativity_fast_day_1` … `transfiguration_fast_day_5`) | 46 | **the observance's own name.** "First day of the Fast of Nativity" says it. |
| the weekly split (`wednesday_fast`, `friday_fast`) | 2 | same |
| the Fast of the Prophet Elijah (`second_` … `sixth_day_of_pentecost`) | 5 | same, *after* a registered correction — the source prints a bare "Second day of Pentecost"; `approved_en` adds "(Fast of the Prophet Elijah)" (docs §6b) |
| `beginning_of_the_fast` | 1 | same — "Beginning of the Weekly Fasts", the 41st day of Eastertide, always a Friday, the day the weekly fasts resume |
| `fast_day` | 1 | same, but **never served** — see "The `fast_day` hole (closed in 3.0.0)" below |
| Great Lent, per day and per Sunday | 40 | **a reading of the season.** Neither the name nor the source carries a fast word. |
| Holy Week (`great_monday` … `great_saturday`) | 6 | same |
| Lazarus Saturday (`lazarus`) | 1 | **the maintainer's decision** (2026-12-18): the day belongs to Holy Week's fast. Also `is_comm`. |

That split is the thing to keep in view, and it is checkable rather than editorial: **55 of
the 102 ids have the word "Fast" in their own `approved_en`; the other 47 do not.** The
first 55 are mechanical — the observance names itself a fast, and marking it restates the
name. The other 47 are the reviewer's inference from the season the observance sits in, and
the source's own English states no fast marker on any of those days (one, `lazarus`, is the
maintainer's). They are the ones to
re-examine if the marking is ever disputed:

- **Great Lent's day ids, to the Fortieth day, and five Sunday ids are all marked.** The reading is that
  the Armenian Lenten fast runs continuously and its Sundays do not interrupt it — they
  carry their own Lenten propers and names (Expulsion, Prodigal Son, Steward, Judge,
  Advent) rather than suspending the count. This is a **liturgical-practice judgment**, not
  a source reading: the Tōnats'oyts prints no fast marker on any day of Great Lent. The day
  count stops at the Fortieth day (Easter−9): Lazarus Saturday has no position label
  (issue #82), so its fast mark is on `lazarus` itself (next bullet).
- **Holy Week is marked; Palm Sunday is not.** `great_monday` … `great_saturday` are the
  Lenten fast's continuation into the Great Week. Palm Sunday is left unmarked as a feast
  of the Lord.
- **Lazarus Saturday is marked, on `lazarus`, which is also `is_comm`.** The maintainer's
  decision (2026-12-18): the day is part of Holy Week, which is a fast, so it is marked
  like those days. Since #82 the day has no position label to carry the mark, and
  `lazarus` is served on Easter−8 only (the table's `-8` keys), so marking the observance
  marks exactly that day. The Etchmiadzin Օրացոյց prints «Պահք» on every Holy Week day and
  not on Lazarus Saturday; that is recorded (docs §5) and not followed.
- **The `Nth day of Advent` labels are no longer a call to make.** Until 3.0.0 they were
  five marked ids (`first_day_of_advent` … `fifth_day_of_advent`) whose mark rested on the
  season alone, and was not guaranteed outside the supported range. They were the source's
  Nov 21 wording of the Advent fast's first five days, over the same Armenian, so 3.0.0
  merged them into `advent_fast_day_1` … `_5`, whose names say "Fast". The source's
  wording folds into those rows through the five id-less "Nth day of Advent" rows of the TSV.
- **The ten `eve_of_fast_of_*` ids and `eve_of_great_lent` are deliberately unmarked.** A
  *Barekendan* is the feast evening before a fast begins, not itself a fast day.

The TSV's `note` column carries name corrections, not fast decisions, so the warrant for
each of the 47 is recorded here rather than beside the row.

#### What `is_fast` answers, and what it does not

It is a *per-observance* tag, not a per-date one. It answers **"is this named observance a
fast"**, and nothing more. It does not answer "is this date a fast day". Those are different
questions whenever some of a day's observances are fasts and some are not, which is so on
695 of the 9,861 days of 2001–2027 (on 614 of them one of the others is a commemoration):
`Wednesday Fast — Eve of Fast of Nativity`, `Sixth day of Great Lent — St. Theodore the
Tyron`, `Great Thursday — Remembrance of the Last Supper`. On those days a fast
and a commemoration are both true, of different components.

So `any(o["is_fast"] for o in Observances)` is not "today is a fast". Deciding whether the
*date* is a fast needs the precedence rules for a feast and a fast colliding on one day,
which this engine does not implement — consumers that need it (bahk does) have their own,
and the reserved top-level `Calendar` object is where such a date-level fact would belong.
Split over 2001–2027: 3,351 days where every observance is a fast, 695 where some are, 5,815
where none is (75,423, 15,803 and 131,208 of the 222,434 days of 1924–2532).

**And `not is_fast` is not "a commemoration"** — that was the design error this field's
shape now prevents. Of the 384 ids served in 2001–2027 (the same 384 in 1924–2532), 283
are not fasts, but only 182 are commemorations; the other 101 are bare calendar-position
labels (`Third day of Nativity`, `Fifth day of Eastertide`), carried on 2,534 of the 9,861
days of 2001–2027 (57,179 in 1924–2532). Read `is_comm`.

#### The `fast_day` hole (closed in 3.0.0)

`fast_day` is **deprecated and structurally unreachable**. It is in `engine._BARE_FAST_MARKERS`
and `_POSITION_OVERLAY_DROPS`, so `_apply_position_label` returns before it can reach the
served name; it never enters `Observances`, so its mark can never reach a caller. Its row is
marked `is_fast`, and the mark goes nowhere. The table still stores the source's marker on
some keys (Holy Week's Wed/Fri, the Exaltation's Wednesday and Friday), stamped `fast_day`,
and it is dropped at serving.

It used to leave a hole: days the source marks "Fast day" where no served component was
`is_fast`, with no rule saying why. Since 3.0.0 every such day is decided by inferred rule
**IR-25 (inferred-rules.md)**, which orders how a fast is marked:

1. inside Great Lent, Holy Week or a named fast week the fast stands, even for a feast
   (printed: p464.003–008, p504.040–043, p463.073–075) -- the order of
   `_POSITION_FAMILIES`, where every named fast precedes the weekly split;
2. the festal seasons lift the weekly fast -- the Fifty Days to the Friday after the
   Ascension, the Nativity octave, the Assumption octave -- and it returns on Easter+45 and
   +47, served after the day count (`engine._WEEKLY_FAST_BESIDE`: `Forty Sixth day of
   Eastertide — Wednesday Fast`; p498.005);
3. on an ordinary Wednesday or Friday the Presentation (Feb 14), the Birth (Sept 8) and
   Conception (Dec 9) of the Mother of God, and the Exaltation's Feast of the Holy Church
   (its Wednesday) and Feast of the Holy Cross (its Friday) lift it
   (`engine._weekly_fast_lifted`, asked where the weekly split would fire). **The print
   provides no decision here; the engine follows Etchmiadzin**, which lifts it on every
   such day it prints; Antelias, Constantinople 2021 and sacredtradition.am keep it;
4. nothing else lifts it: a saint's day, a Barekendan.

`source_corrections.weekly_fast_label` folds the source's bare marker to the weekly fast
only where the engine serves it (it asks `engine.weekly_fast_label`), so on a tier-2 or
tier-3 day the source's marker is a declared decline (docs §6e). `tests/test_calendar_positions.py`
holds the tiers (`TestInferredRule25TheWeeklyFast`) and that no cached day the source marks
falls between the rules (`TestNoMarkedFastDayGoesUnaccounted`: in 2001–2026 every one serves
a fast, or is a tier-3 feast (62), an Assumption octave day (52) or Palm Sunday (26)).
`fast_day` itself stays unserved, and `tests/test_observances.py` pins it so; retiring the
id is a change of its own.

### Commemorations are marked per observance id

`is_comm` is `"x"` if the observance commemorates a person or an event, blank if it only
locates the day in the calendar, indexed as `ObservanceCatalog.commemoration_ids`.
Structurally it is `is_fast`'s twin in every respect described above.

**Why it is its own column and not the complement of `is_fast`.** The two questions are
orthogonal, and all four quadrants are populated:

| | `is_comm` | not `is_comm` |
|---|---|---|
| **`is_fast`** | `third_sunday_of_great_lent` (Sunday of the Prodigal Son), `twenty_fourth_day_of_great_lent` (Mijink), `lazarus` — 7 ids | `wednesday_fast`, `great_friday`, `nativity_fast_day_1` — 95 ids |
| **not `is_fast`** | `appearance_of_the_holy_cross`, `eve_of_the_nativity` — 182 ids | `third_day_of_nativity`, `fifth_day_of_eastertide` — 101 ids |

The counts are the catalog's 385 ids: 189 are marked, 102 are fasts, 7 are both, 101 are
neither. All but `fast_day` (a fast, never served) are served, so 384 are served in 2001–2027
and in 1924–2532, 94 of them fasts only. So neither set is the
other's complement and neither may be computed from the other —
`tests/test_observances.py` pins one date per quadrant plus the two set relations,
and `tests/test_observance_catalog.py` pins that `replacing` one flag leaves the other.

Shape cannot be substituted for the mark either, which is the second reason this is stated
rather than derived. `Sixth Sunday of Great Lent: Sunday of the Advent` and `Sixth day of
Nativity` are the same shape with opposite answers; so are `Great Friday` (a commemoration
that is also a fast) and `Beginning of the Weekly Fasts` (neither — it announces that the
weekly fast resumes). A shape rule also breaks on exactly the edit the id layer exists to
survive: a rename is free to add or remove the colon, the parenthetical or the `Eve of`
prefix it would key on.

#### What is marked, and on whose authority

189 ids, every one of which is served at least once in 2001–2027 (no `fast_day`-style
unreachable mark — `tests/test_observances.py` asserts it, with no exemption list).
The artifact is the authority — `python3 -c "import json; c =
json.load(open('armenian_lectionary/data/observance_catalog.json')); print(sorted(k for k, v
in c.items() if v['is_comm']))"` — and the shape of it is:

| | n | the mark rests on |
|---|--:|---|
| named commemorations — saints, martyrs, translators, councils, dominical and Marian feasts | 167 | **the observance's own name.** It names who or what is kept. |
| the 13 `Eve of …` notes | 13 | **a reading of the observance.** A *Barekendan* / vigil is kept in its own right |
| the 5 named Lenten Sundays (Expulsion, Prodigal Son, Steward, Judge, Advent) | 5 | the label names a commemoration as well as a calendar slot |
| `twenty_fourth_day_of_great_lent` (Mijink, the Median day) | 1 | same |
| `third_sunday_of_eastertide` (Green Sunday), `fourth_sunday_red_sunday`, `seventh_sunday_of_eastertide` (Second Palm Sunday) | 3 | same |

The first 167 are mechanical: the observance names a person or an event, and marking it
restates the name. The other 22 are reviewer judgments, and these are the ones to
re-examine if the marking is disputed:

- **All 13 eves are marked, including the ten `eve_of_fast_of_*` Barekendans.** A
  *Barekendan* is a celebrated day, not merely a boundary. Two of the thirteen make this
  more than a preference: on **Jan 5** (`eve_of_the_nativity`, Chragaluyts) and on **Poon
  Barekendan** (`eve_of_great_lent`) the eve is the day's *only* component, so leaving eves
  unmarked would give the Nativity vigil and the eve of Great Lent no commemoration at all.
  Pinned by `test_the_only_component_may_be_an_eve`.
- **Nine position-shaped labels are marked** — the five named Lenten Sundays, Mijink, Red
  Sunday, Green Sunday and Second Palm Sunday. Each renders one string that is both a
  calendar slot and a commemoration; the engine has no way to serve half of it, so the
  whole component is marked.
- **`beginning_of_the_fast` is marked `is_fast` and NOT `is_comm`.** It is the Friday after
  Ascension, and what it names is the resumption of the weekly fast — a calendar fact with
  no person or event in it.
- **Holy Week's `great_monday` … `great_saturday` are marked `is_fast` and NOT `is_comm`.**
  A Holy Week day-name locates the day inside the Great Week; what the day commemorates is
  a separate component beside it, and those already carry the mark — the Ten Virgins
  (Tuesday), the Last Supper (Thursday), the Passion (Friday), the Eve of the Resurrection
  (Saturday). **Great Monday and Great Wednesday carry none**, and that is the deliberate
  consequence: across 2001–2027 they serve their day-name alone on 27 of 27 and 26 of 27
  occurrences (the exception is 2004-04-07, when the Annunciation, a fixed civil date,
  lands on Great Wednesday). The corpus names no commemoration for those two days, so the
  engine states none rather than inventing one; they are 53 of the ratchet below. Pinned by
  `tests/test_observances.py`'s `TestHolyWeekIsFastOnly`.
- **The five `Nth day of Pentecost (Fast of the Prophet Elijah)` labels are left blank.**
  The parenthetical names the fast window the day sits in, not something commemorated on
  it; they are marked `is_fast` and nothing else.

Like `is_fast`, the TSV's `note` column carries name corrections rather than these
decisions, so the warrant for the 22 is recorded here.

#### What `is_comm` answers, and what it does not

It answers **"does this named observance commemorate something"** — the mark a consumer
rendering per-observance devotional content filters on. It does not answer "does this date
have a commemoration to show" any more than `is_fast` answers "is this date a fast":
**5,082 of the 9,861 days of 2001–2027 have no `is_comm` component at all**, overwhelmingly the
weekly Wed/Fri fast (1,334 days) and the ordinal-day labels inside Nativity, Eastertide and
the named fasts. Those days genuinely commemorate nobody, and a consumer is right to show
nothing on them — but it must handle that as a normal case, not an error. Distribution:
4,590 days carry one commemoration, 187 carry two, and 2 carry three (2015-01-22 and
2026-01-22, by IR-24).

That 5,082 is ratcheted by `tests/test_observances.py`, not pinned as an equality: marking a
further observance lowers it, and a *new* blank day means an observance lost its mark. Lower
the ratchet when you mark one, never raise it. It was raised once, 5,070 → 5,082, by the
maintainer's decision to serve the Genocide martyrs only from 2015 (2026-12-27): 12 April 24s
of 2001–2014 had them as their only commemoration.

### A day's name is a list, not a string

`"Liturgical Day"` is an ordered list of observances — a calendar-position label at the
head, one or more commemorations, an `Eve of ...` note at the tail — each of which is one
canon with its own id (see "One observance is one CANON" above). It is *written* as a
` — `-joined string, and the engine composes it in stages: a tier states the
commemorations, then the per-date overlays below add what a shared table key cannot hold.

**`armenian_lectionary/observance_name.ObservanceName` owns that encoding.** Every stage
used to re-derive it — split, drop the placeholders, find the component matching a
predicate, replace or insert, join, remember a served name is never empty — 21 times in
`engine.py` alone, with four different ideas of which components to drop and three
spellings of the empty-name fallback. `engine.py` now has **zero**; the overlays read as
what they liturgically are:

```python
ObservanceName.parse(label, drop=_PLACEHOLDER_LABELS).with_tail(eve).render()
ObservanceName.parse(label).without(drop).render()
name.insert_after_head(fixed, _is_position_component)
```

Working rules:

- **Never split or join a name in `engine.py`.** `tests/test_observance_name.py`'s
  `TestTheEngineDoesNotReDeriveTheEncoding` fails if you do. `_OBSERVANCE_SEP` stays in
  `engine.py` as a re-export because dev tooling imports it from there.
- **The module holds no domain opinion.** What counts as a position component, which
  strings are placeholders, which observance outranks which — all of that stays in
  `engine.py` and reaches the module as predicates and explicit `drop` sets. That is what
  keeps it importable without a cycle, and what keeps a new position family a one-file
  change.
- **`drop` is stated at every call site**, never defaulted: the sites genuinely disagree
  (the position overlay drops the bare fast markers too; `_anchor_genocide_remembrance`
  drops nothing, because it runs *before* the overlays that consume placeholders).
- **The "a served name is never empty" contract is the caller's.** `render()` returns `""`
  for an empty name; each site states its own fallback (`or label`). The module will not
  invent a name.
- Instances are immutable — every operation returns a new name. The overlays chain, so a
  mutating operation would corrupt the stage before it.

`dev/` still spells the separator out in several files; adopting the module there is a
follow-up. `dev/fetch_translations.py` keeps its own copy on purpose — it collapses the
source's `<br>`-delimited HTML onto it before this package sees the text, as the retired
fetcher did when it wrote `dev/reference_data/`.

### A generated label's id is declared, not recovered from its text

`_EVE_FAMILIES` and `_EVE_CIVIL` carry `(anchor, offset, **id**, literal)` — the same shape
`_FIXED_DATE_OBSERVANCES` has always had. The id is stated beside the rule that fires it,
not recovered by looking the literal up in the catalog.

Why: an eve is exactly one observance, so it has exactly one id, and the id is the only
thing about it a rename cannot move. Recovering it from text worked only while the engine's
literal happened to equal the row's `approved_en`. The Nativity fast's eve shows what
happens when a correction parts them — `_EVE_CIVIL` reads `"Eve of the Fast of Nativity"`
against a `source_en` of `"Eve of Fast of Nativity"`, so the row was **pinned**: renaming
`approved_en` left the literal matching neither column, the build reported a served
observance as unregistered, and forcing past that served the eve twice, once under each
name.

Rules:

- **A new eve declares its id** in the family table, and a new position family in
  `_POSITION_IDS`. `build_observance_catalog` reads both through one accessor,
  `engine.generated_observance_id(d, kind)`, so the label stays registered and keeps its
  readings-index entry through any rename.
- **A declared id outranks both inferences.** `_resolve_generated_id` takes it before the
  readings hash and the coordinate: those infer through an index built from display text,
  and some labels have no entry in it at all. The Advent eve is one — Heesnak itself, whose
  readings vary and whose coordinate is one of two — so a rename of it used to reach
  nothing. Pinned by `tests/test_rename_reaches_the_served_name.py`, which sweeps all 13.
- **The literal stays** as the thin-checkout fallback and as what
  `dev/verify_eve_labels.py` compares against the source. `_eve_label` still returns it.
- **A position family declares its ids in `engine._POSITION_IDS`**, not in its tuple: one
  family renders one observance *per ordinal* ("First day of Great Lent", "Second day of
  …", each its own catalog row), so the id belongs to the `(template, ordinal)` pair. 202
  entries over 39 templates. Keyed on the **template**, which belongs to `engine.py` and
  does not move on a TSV rename — unlike the served text, which is exactly what a rename
  moves. **Editing a template is a change to which observance the family names, so update
  this table with it**; `tests/test_rename_reaches_the_served_name.py` fails naming the
  uncovered label rather than letting the edit silently strand a rename.
- **The declared id is withheld under the coordinate guard**, like the coordinate itself.
  The guard is not about how strong the rule's evidence is; it is about the table and the
  rule naming *different observances* for a day, and there the stored, cross-year-validated
  value wins whatever the rule knows about itself.

Stored components are located by **id** too (`engine._stored_generated_component`).
`_is_position_component` / `_is_eve_component` recognise a component by its SHAPE
("Nth day of …", "Eve of …"), which is exactly what a rename may change; when it did, the
overlay could not see the stored component and appended the regenerated one beside it.

#### The build asks for the declaration; only the serving path infers

`generated_observance_id(d, kind)` returns the **declared** id and nothing else. That is the
whole of what the build may use, and the split matters:

| | asks | why |
|---|---|---|
| build (`dev/build_observance_catalog.py`) | `generated_observance_id` — declared only | the inferences read `_OBSERVANCE_ID_BY_READINGS`, which **is the previous build's own output**; a build resolving through it derives the new catalog from the old one |
| serving (`_apply_position_label` / `_apply_eve_label`) | `_resolve_generated_id` — declared → readings → coordinate | there the index is per-occurrence evidence produced independently of the rule, worth having on top of the declaration |

Both `declared_label_ids` (which `registration()` uses) and `build_readings_index`'s
`declared_ids` ask for both kinds. Asking for eves only is what shipped broken: 52 of the 216
labels are **pinned** — the engine literal equals neither `approved_en` nor `source_en` — so a
rename left them with no text route, and a pinned *position* label then silently lost its
index entry on rebuild while the build still reported success (registration was reading the
previous index). The next rebuild failed on what that one wrote. Pinned by
`tests/test_build_registration.py`, which drives the real build over a renamed ground truth —
`tests/test_rename_reaches_the_served_name.py` substitutes a catalog in-process and re-runs
the *serving* path, so it structurally cannot see a build defect.

Do **not** route the serving path through `generated_observance_id`: `_apply_position_label`
withholds `declared` *and* `coordinate` under the coordinate guard, and collapsing the two
calls would delete that guard.

### The catalog is held, not swapped underneath

`engine._OBSERVANCE_CATALOG` is an `ObservanceCatalog`, not a dict. The reverse indexes
(text → id, text → `{en, hy}`) are built in its constructor from the entries it holds, so
**they cannot disagree with it**. That deletes, rather than relocates, the four globals and
two accessors that used to keep them in step — `_TEXT_TO_OBSERVANCE_NAMES`,
`_TEXT_TO_OBSERVANCE_ID`, `_OBSERVANCE_INDEX_FOR`, `_observance_indexes`,
`_observance_names`, `_observance_ids` — and the identity check they ran on every lookup.

Working rules:

- **Substituting a catalog is constructing one**: `engine._OBSERVANCE_CATALOG =
  ObservanceCatalog({...})`, or `.replacing(sid, en=...)` for the common case of renaming
  one observance to see whether it propagates. There is no second thing to patch.
- **`own_day_cache` lives on the instance.** `_canons_with_own_day` memoizes a liturgical
  year's laydown *resolved through the catalog*, so a different catalog must not answer
  from the previous one's scan. It is a plain dict on the catalog rather than an
  `lru_cache` on the function, which is why nothing has to call `cache_clear()` any more.
  Pinned by `tests/test_observance_catalog.py`.
- **Reads are dict-like on purpose** (`catalog[sid]`, `.get`, `.items()`, `in`,
  truthiness): dev tooling and tests legitimately read entries by id. Writes are not — an
  instance is built complete or not at all.
- `_catalog_text(sid, default, lang)` stays a module function over `text_of`, because its
  eight callers want whatever `_OBSERVANCE_CATALOG` is bound to *now*.

Two kinds of name component are **not** stored in the table, because a table key is a
liturgical coordinate shared by civil years that disagree about them. `build_table.
unanimous_feast` drops any calendar-derived component the years sharing a key do not state
identically, and the engine regenerates it per date as an overlay in
`compute_armenian_lectionary`:

| Component | Regenerated by | Position | Verify with |
|---|---|---|---|
| calendar position — "Fourth Sunday after Nativity", "Sixth day of the Fast of Nativity", "Third day of the Fast of St. Gregory the Illuminator", "Second day of the Fast of Prophet Elijah", "First day of the Fast of St. James the bishop of Nisibis", "Wednesday Fast"/"Friday Fast", "Fast day" | `engine._position_label` | head | `dev/verify_position_labels.py` |
| eve note — "Eve of Fast of Advent", "Eve of Great Lent" | `engine._eve_label` | tail (head on a Nativity octave day, as the Second Volume prints it) | `dev/verify_eve_labels.py` |

### A rename is a TSV edit, not an `engine.py` edit

For Armenian, a position/eve label never comes from `engine.py` directly: `engine.
_resolve_observance_names` looks the served English text up in `observance_catalog.json`
and substitutes that id's `hy`, so correcting `approved_hy` and rebuilding is enough —
`engine.py` never mentions the Armenian words at all. English used to be the exception:
`_position_label`/`_eve_label`'s literal template text was *always* what got served, so
correcting an English position/eve label meant editing the template in `engine.py`, not
just `dev/observance_name_review.tsv`'s `approved_en`.

`engine._apply_position_label`/`_apply_eve_label` close that gap the same way, for the
subset of labels it is safe to: those genuinely determined by their offset alone (a
dedicated fast weekday, an eve), never a label sharing its table key with a rotating
saint. The key that makes it safe is not the display text (which is exactly what a rename
changes) but the day's own **readings** — canonical, never corrected, so a hash of them
(`engine._observance_id_from_readings`) is a stable lookup key forever, with nothing to
freeze or snapshot.

`dev/build_observance_catalog.py`'s `build_readings_index` writes
`observance_readings_index.json`, a `readings-hash -> id` index, checked in both
directions per label: the same text must always carry the same readings, AND those
readings must never recur under a different text. Both checks run **within each label's
own dominant `Source` tier**, not across all of its occurrences pooled together — that
distinction is what lets the index cover every day of the Fast of St. James the bishop of
Nisibis despite Dec 9 (the Conception of the Holy Virgin, a fixed civil date) falling
inside that fast's window in 12 of 27 supported years: on those years Dec 9 outranks the
fast day and replaces its readings wholesale (`Source` flips `validated-table` ->
`validated-composite`), so those years are simply excluded from the label's readings
signature rather than treated as instability — the label is still fully, uniquely
identified by its readings on its other, undisplaced occurrences. The
Sunday-after-Nativity/Transfiguration/Assumption families are a different problem this
does NOT rescue: their instability is *within* one tier (`validated-table` every time —
the reading a lectio-continua slot carries stays put, but the Sunday-count the source
prints for it can drift across years of different length, per `_position_label`'s own
docstring), so they still fail the one-to-one readings check. Most of them are picked up
by the coordinate pass below instead; the Sunday-after-Nativity six and "Second Sunday
after Pentecost" are not, because a drifting count is not a stable coordinate either, and
they fall back to their literal template text.

Three more collisions, each real and each handled:

- **A position label and an eve note can share a day's readings by construction.**
  Pentecost+21 is a Sunday every year (21 is a multiple of 7), so "Third Sunday after
  Pentecost" and "Eve of Fast of St. Gregory the Illuminator" carry identical readings on
  *every* occurrence of either, forever. `_observance_id_from_readings` folds a `kind`
  ("position"/"eve") into the hash, so the two are keyed in separate namespaces and
  resolve independently despite the shared readings.
- **A day's readings are not always its own to be keyed by.** Some days have no readings
  at all: the ferial track of the Fast of the Catechumens (Առաջավորաց պահք) carries no
  scripture — a validated, intentional aliturgical day, not missing data. Far more often,
  a fixed civil feast outranks the day and takes its readings, leaving the label served
  but its signature unrecognizable. Both are handled by a second key, the calendar
  **coordinate** (`engine._position_coordinate` / `engine._eve_coordinate`: the family's
  own anchor key and day-offset, refactored out of `_position_label`/`_eve_label` so text
  and coordinate share one matching loop), hashed by
  `engine._observance_id_from_coordinate` in a namespace that cannot collide with a
  readings-based hash. `build_readings_index` gives an entry to every label with one
  stable coordinate no other label shares, and `_resolve_generated_text` tries it whenever
  the readings lookup finds nothing — for empty readings *and* after a miss.
  `kind` is folded into the coordinate hash for the same reason it is folded into the
  readings hash, and here the collision is not hypothetical: Pentecost+21 is the
  coordinate of both "Third Sunday after Pentecost" and "Eve of Fast of St. Gregory the
  Illuminator".

  The two keys are **not equally strong**, and the code does not pretend otherwise. A
  readings hit is per-occurrence evidence — readings come from the validated table,
  produced independently of the rule that emitted the label. A coordinate hit only
  restates that the rule fired here; its backing is rule-level
  (`dev/verify_position_labels.py`, 6,294 matched / 0 MISMATCH / 0 EXTRA, and
  `dev/verify_eve_labels.py`, 338/338) — and that backing is **asserted**, by
  `tests/test_label_rules.py`, rather than read off a script's output. Three things keep
  the weaker key honest, each covering a moment the others do not:

  | Guard | Where | Fires when |
  |---|---|---|
  | `_assert_routes_agree` | `build_readings_index` | a rebuild would write an index whose two routes name different observances — the build fails and writes nothing |
  | `tests/test_coordinate_index.py` | CI | a change parts the table from the rule, or leaves a covered label-day unresolvable, anywhere in `MIN_YEAR`–`MAX_YEAR` |
  | the coordinate guard | `_apply_position_label` / `_apply_eve_label` | at request time, a stored position/eve component disagrees with the rule — the stored value wins and no rename is applied, unless it is the rule's own family with another ordinal: then the count wins (`engine._counted_otherwise`; the Barekendan of the Catechumens in sections Հ, Ձ, Ո, 177 days in 1924–2532, none in 2001–2027) |

  The third exists because the first two are bounded by the supported range and the range
  is **env-overridable by design**: the deploy runbook below widens it with a one-line
  `gcloud run services update`, and the engine's own `ValueError` tells a library consumer
  to do the same. Neither a build assertion nor a CI sweep is in the path then. In range
  the guard never fires — the table and the rule agree on all 6,312 days that have both.
- **A dominant `Source` tier is not always enough.** "Eve of Great Lent" disagrees on 2
  of 27 years (2010, 2021) — the Presentation of the Lord, a *fixed civil date* (Feb 14),
  happens to land on Great Lent's own eve and outranks it — but `Source` stays
  `validated-table` both ways, so tier-filtering alone can't see it (unlike Nisibis/Dec 9,
  where `Source` flips to `validated-composite`). `build_readings_index` attributes a
  disagreeing occurrence to the competing observance only when that's independently
  *provable*: the date's pre-overlay commemoration
  (`_compute_lectionary(d)["Liturgical Day"]`, before any eve/position text is added) must
  have exactly one reading set across *every* one of its own occurrences globally, **and**
  occur on at least one date that does not also carry this label — the second condition
  rules out a self-referential trap where a civil-year-unanimous table entry already bakes
  this very label's own text into its stored `"feast"` field. A label's remaining,
  unexplained occurrences must still agree *exactly*. Collision detection runs across
  every tier a label was *ever* served under, not just its dominant one, since a
  minority-tier occurrence (a best-guess continuum filling in for an unvalidated date) can
  still reuse another label's reading pool.

`engine._resolve_generated_text` does the lookup at request time;
`_apply_position_label`/`_apply_eve_label` only let it override a stored, validated table
value when it actually resolves to something *different* from the literal default — that
default is otherwise trusted over a fresh recomputation, for the same reason the table
overlay exists in the first place.

Practically: to rename an English position/eve label the index covers — which is now all
but the 8 listed under *Index coverage*, `illuminator_fast_day_*` and `james_nisibis_day_*`
among them — edit
`approved_en` in `dev/observance_name_review.tsv` and rebuild (`build_ground_truth.py`
then `build_observance_catalog.py`) — `engine.py` does not change. `dev/
source_corrections.named_fast_label` calls `engine._position_label` directly rather
than keeping its own copy of the window and template, for the same duplication reason;
`dev/observance_names._SEASONS` derives the Illuminator, Nisibis, and Prophet Elijah
fasts' bare names from the live catalog rather than a hardcoded literal, so none of them
goes stale the day a rename ships.

Introducing a genuinely NEW label this mechanism does not yet cover -- as opposed to
renaming one it does -- is a different operation: it still needs the `_POSITION_FAMILIES`
edit (and, if the source's bare text is ambiguous on those days, a
`source_corrections.named_fast_label`/`named_fast_label_hy` fold), same as before the
readings index existed. Only after that rebuild does the new label join the index and
become rename-by-TSV like the others. Naming the Fast of St. James the bishop of Nisibis
and the Fast of Prophet Elijah (docs/observance-name-corrections.md section 6b) is the
worked example: Nisibis needed both halves (no label existed at all); Elijah needed only
the `_POSITION_FAMILIES` template edit, since its position label was already served, just
under a less specific name.

#### Coverage is per-label; resolution is per-occurrence

Coverage is a property of a **label**; whether a rename actually reaches a given day is a
property of that **occurrence**. The two came apart under the readings-only index: an
indexed label resolved on the occurrences whose readings were its own, but on an
occurrence where something else supplied the day's readings the hash missed and
`_resolve_generated_text` returned the literal template text — so a TSV rename reached
every other day of the same label and not that one. Serving was unaffected (the literal
text is the correct text, which is what `verify_position_labels.py`'s 0 MISMATCH means);
only renameability was.

That was **93 of ~4,300** served position/eve label-days, over **31 labels** and **11
civil dates** — `Source` split 44 `validated-composite`, 13 `generative-composite`, 36
`validated-table`; concentrated on Sep 8 (24 days), Dec 9 (20), Feb 14 (12), Nov 20 (8),
Apr 7 (7), Feb 13 (5). The dominant cause was displacement by a fixed civil feast, seen
from the occurrence side rather than the label side.

The coordinate pass closes all 93: every covered label-day in range now resolves, pinned
by `tests/test_coordinate_index.py`. The Dec-9/Nisibis case that motivated it is now
ordinary — Dec 9 falls inside that fast's window in 12 of 27 years, and a rename reaches
those days like any other.

**This no longer constrains test-year choice**, which it used to. `tests/test_language.py`'s
`TestNisibisAndElijahRenamesResolveThroughTheCatalog` still uses 2017, where Dec 9 (a
Saturday, Heesnak+20) falls outside the window, so all five days are `validated-table` —
but that is now belt-and-braces rather than a requirement, and a composite year would pass
too.

#### Index coverage

"Index coverage" is a **separate axis from accuracy**, not a measure of it:
`tests/test_observance_name_raw.py`/`test_observance_name_hy_raw.py` already guarantee served text
matches sacredtradition.am on every day, covered label or not (0 contradictions, hard
requirement). Coverage instead measures how many of the position/eve labels the engine
can currently produce would pick up a *future* TSV rename with no `engine.py` edit.
Currently **200 of 210** (run `python3 -c "import json; print(len(json.load(open(
'armenian_lectionary/data/observance_readings_index.json'))))"` for the live entry count,
which is larger — a label can hold both a readings entry and a coordinate entry).

The remaining **10** have neither a stable reading nor a stable coordinate to key on. The
day-count families the readings index used to miss (Great Lent, the Nativity, Catechumens
and Assumption fasts, Eastertide) are all covered now: their ordinal is arithmetic in the
offset, so one label sits on exactly one coordinate. What is left is the labels where that
is not true either:

- `"Fast day"` — not one observance to begin with; it labels ~1,513 unrelated days, and so
  sits on as many coordinates.
- `Wednesday Fast` and `Friday Fast` — the same shape: each is one label on every weekly
  fast day of the year, hundreds of coordinates.
- `First`–`Sixth Sunday after Nativity` — `_position_label`'s own docstring flags their
  counting rule as "not exact on every occurrence": the season's length depends on the
  movable Easter date, so the same ordinal falls at different offsets in different years.
  Neither the same ordinal mapping to the same reading, nor one ordinal to one coordinate.
- `Eve of the Fast of Advent` — it falls on Exaltation+63 or +70 (the eve is the Sunday
  before Heesnak, which moves against the Exaltation), so it has two coordinates, and its
  readings are three different sets in 2001–2027.

These are not rescuable by refining either key: the text is not a stable function of the
readings *or* of the calendar coordinate, so there is no signal left to hash. **They no
longer need to be.** `engine._POSITION_IDS` and the eve families' declared ids are exactly
the hand-maintained table this note used to scope, and a declared id outranks both
inferences (`_resolve_generated_id`), so every position and eve label is renameable through
the TSV whether or not the index covers it, these ten included.

Index coverage still matters for what it measures: the index is per-*occurrence* evidence
produced independently of the rule, which is why it is consulted first for anything a
declared id does not name.

A third overlay is not a table problem but a **translation gap**: `engine._FIXED_DATE_OBSERVANCES`
adds an observance on a fixed civil date that the source's *English* names on no day at all —
currently Jan 1's `Blessing of the Pomegranates`. There is no printed English to correct, so
it cannot go through `apply_ground_truth`; it is declared in the engine, listed in
`dev/observance_ids._ADDED_OBSERVANCES`, and pinned by `OBSERVANCE_ADDITION_DAYS` as an
**equality**, because an addition is excluded from the contradiction count by construction
and nothing else would notice it firing on the wrong days. Each entry carries the **first
year it applies** (2015 for the Pomegranates, the year the rite was instituted) — with the
Genocide martyrs below, the only places the engine is a function of history rather than of
the calendar, because the institution of a feast is a datable event and serving a rite before
it existed is a claim about a year, not a rounding error.

**Both dated observances start in 2015.** The other is April 24's
`remembrance_of_the_armenian_genocide`, the Holy Martyrs of the Armenian Genocide, served
from their canonization (April 23, 2015): `engine._GENOCIDE_REMEMBRANCE_FIRST_YEAR`, stated
beside `_GENOCIDE_REMEMBRANCE_ID`. `_anchor_genocide_remembrance` strips the note wherever
the Easter-keyed table baked it, in every year, and appends it on April 24 only from 2015;
before that the day names nothing beyond its own observances (91 April 24s in 1924–2014).
The maintainer's decision, 2026-12-27.

Its mirror is `dev/observance_ids._DECLINED_SOURCE_HY`: source text the engine deliberately
does **not** serve (the civil New Year, which sacredtradition.am prints and the 1915
Tōnats'oyts does not carry at all). Same reasoning — omitting what the source states needs
declaring, or the omission ratchet stops meaning "unexplained" — and the same equality
pinning, `HY_DECLINED_DAYS`. The date-scoped half is `observance_ids.is_declined_on`, keyed
by id with the first year read from the engine: sacredtradition.am prints the Genocide
remembrance on every April 24, so its 2001–2014 days are declines, pinned as equalities on
the days themselves (`DECLINED_BEFORE_FIRST_YEAR_DAYS` in `test_observance_name_raw`, the
14; `HY_DECLINED_BEFORE_FIRST_YEAR_DAYS` in `test_observance_name_hy_raw`, the 11 the
Armenian cache samples), and `test_observance` drops them from the source side. Adding to
any of these requires a write-up in docs §9.

Storing them asserted the modal year's count for every year — the defect that shipped
41 wrong names. If you add a family to either, run its verifier: MISMATCH and EXTRA must
stay 0, and so must the END-TO-END LOST count, which is the number that actually matters
downstream (a fasting calendar is built from exactly these components). All three are
asserted by `tests/test_label_rules.py`, so a regression fails the suite rather than
waiting for someone to read the report — but run the script anyway when you add a family:
it groups the residue by family, which the test does not.

## Configuration (env vars)

| Var | Default | Effect |
|-----|---------|--------|
| `LECTIONARY_MIN_YEAR` / `LECTIONARY_MAX_YEAR` | `1924` / none (`9998`) | Served date range, read by the engine (`ValueError` outside it) and imported by `app.py`, which turns it into HTTP 400. Not the reference range: tests and build tools sweep `engine.REFERENCE_MIN_YEAR`–`REFERENCE_MAX_YEAR` (2001–2027, fixed). `calculate_liturgical_mode` is exempt — pure arithmetic. |
| `LECTIONARY_RATE_LIMITS` | `60 per minute;600 per hour` | Per-client-IP limits (semicolon-separated). |
| `LECTIONARY_RATELIMIT_STORAGE_URI` | `memory://` | Rate-limit counter store. Set to a shared backend (e.g. `redis://…`) for exact global limits across instances. |
| `PORT` | `8080` (container) | Bind port; set by Cloud Run. |

## Deploy / redeploy to Cloud Run

Hosted on **Google Cloud Run**. Deployment facts:

- **Project:** `armenian-lectionary` · **Region:** `us-central1` · **Service:** `lectionary`
- **URLs:** https://lectionary.andylitalo.com/readings (custom domain) and the
  `*.run.app` URL. Public (`allUsers` invoker).

A redeploy is a single command from the repo root — domain mapping, TLS, IAM, and
env config all persist across revisions:

```bash
gcloud config set project armenian-lectionary        # once per shell
gcloud run deploy lectionary \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --min-instances 0 --max-instances 3
```

To change an env var without a code change (creates a new revision):
```bash
gcloud run services update lectionary --region us-central1 \
  --update-env-vars LECTIONARY_MAX_YEAR=2028
```

Verify after deploy:
```bash
curl -s -o /dev/null -w "%{http_code}\n" https://lectionary.andylitalo.com/readings   # 200
curl -s "https://lectionary.andylitalo.com/readings?date=1923-12-31"                  # 400 + range note
```

### One-time setup (already done; for reference / disaster recovery)

These were needed once on the fresh project and persist:
- Enable APIs: `run.googleapis.com`, `cloudbuild.googleapis.com`, `artifactregistry.googleapis.com`.
- Grant the build service account read access to source:
  `roles/cloudbuild.builds.builder` on `<PROJECT_NUMBER>-compute@developer.gserviceaccount.com`.
- Public access under a Workspace org required relaxing Domain Restricted Sharing:
  org policy `iam.allowedPolicyMemberDomains` set to `allowAll: true` **scoped to
  this project**, then `allUsers` granted `roles/run.invoker` on the service.
- Custom domain: `gcloud beta run domain-mappings create --service=lectionary
  --domain=lectionary.andylitalo.com --region=us-central1`, then add the returned
  A/AAAA records at the DNS host (Squarespace). Google issues managed TLS once DNS resolves.

## Packaging & release (PyPI)

The engine ships as the `armenian-lectionary` wheel (stdlib-only, all JSON data
bundled under `armenian_lectionary/data/`). Build and check locally:

```bash
pip install build twine
python -m build                       # -> dist/*.whl, dist/*.tar.gz
python -m zipfile -l dist/*.whl       # confirm every data/*.json is bundled (sixteen)
twine check dist/*
```

Releases are automated: pushing a `v*` tag runs `.github/workflows/release.yml`,
which builds and publishes via **PyPI Trusted Publishing (OIDC)** — no stored
tokens. `__version__` in `armenian_lectionary/__init__.py` is the single source of
truth for the version; bump it and tag to match (e.g. `v1.0.0`). The build job
refuses a tag that is not `v` + `__version__`, so a mistyped tag publishes nothing.
One-time setup: register this repo as a Trusted Publisher on PyPI for the
`armenian-lectionary` project.

## Conventions

- Keep the runtime offline — never add a network call to the request path.
- `app.json.ensure_ascii = False` keeps Armenian script native in responses; preserve it.
- Engine changes must keep the test suite's **0-wrong** contract (validated tiers never
  return a wrong reading); see `tests/test_full_dataset.py`.
