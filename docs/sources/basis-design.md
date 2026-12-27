# Design: the basis of each reading (#81)

Status: **design, for 3.1.0**. Nothing here is built, and nothing served changes. The
counts come from a sweep of the engine at `main` a365d09 (3.0.0) over 1924–2532 (222,434
days) and 2001–2027 (9,861 days). It answers #81, and the two open items of the `see`
design ([`traditions-design.md`](traditions-design.md), draft PR #161) that it left to #81:
the provenance shape (its item 8) and `Source: "oratsoyts"` (its item 7).

The principle (maintainer, 2026-12-27): publish what the authorities practise as faithfully
as we can, and add as little of our own convention as we can. Where the books are silent or
a rule is not certain, say less, and say which. Like the Companion's "Why this" lines, each
item gets a status and a reason.

## 1. What the response carries today

| Field | Values, 1924–2532 | 2001–2027 | What it means now that the print is the authority |
|---|---|---|---|
| `Source` | `validated-table` 213,182; `first-volume-cohort` 2,716; `second-volume-cycle` 2,430; `validated-composite` 1,838; `generative-composite` 881; `first-volume-continua` 515; `first-volume-canon` 440; `first-volume-composite` 432 | 9,504; 124; 65; 82; 39; 24; 13; 10 | The **mechanism** that produced the list, not the evidence for it. `validated-*` (96.7%) says sacredtradition.am's table agreed in every cached year. It does not say whether the print supports the list: the print pass checks that line by line (`print-citations.tsv`). The other values name a part of the print (a Second Volume row, a First Volume canon) or a joined day. |
| `Confidence` | absent 212,711; `source-derived` 6,329; `validated` 2,309; `inferred-rule` 1,085 | 9,484; 230; 102; 45 | Coarse, and absent on 95.6% of days. `validated` is set only on the aliturgical days, the Fast of the Catechumens' Monday to Thursday. `inferred-rule` covers IR-1, 3, 4, 5, 7, 10, 11, 23 and 24 only. |
| `Note` | on 9,734 days; 1,085 name a rule (IR-24 609, IR-3 180, IR-23 126, IR-10 58, IR-7 30, IR-11 24, IR-1 24, IR-5 23, IR-4 11); the rest describe the tier (pre-Lent cohort 2,716, aliturgical 2,309, Second Volume saint 1,691 and row 715, and five more) | 378; 45 name a rule | Free prose, one text per tier, often still in the old model ("not cross-year validated against sacredtradition.am"). It is not structured and has no line ids. |
| `Services[].items[].basis` | `rubric` 903,296; `office_items` 33,478 (IR-13); `reread` 27,944; `default` 6,442 (IR-14); `inferred` 3,426 (IR-16, IR-17, IR-26); of 974,586 items | 40,041; 1,483; 1,245; 288; 152; of 43,209 | Already per item and already tied to the print, but **only for the service**. It does not say which line or which rule, or why the reading is read on this day. |

16,272 days (7.3%) carry some mark (`inferred-rule`, or an item whose basis is not `rubric`
or `reread`); 718 do in 2001–2027. Several adopted rules carry no mark at all: IR-2 (the
joined days), IR-12 (356 days), IR-15 (the Andastan's bounds), IR-18 (521), IR-20 and IR-21
(609 each), IR-22 (2,433), IR-25 (fast marks), and IR-0 and IR-6 (the Paschal table that
every day rests on). The 117 misprints the print pass corrects (`print-citations.tsv`, `how`
`misprint`) are marked nowhere in the response.

## 2. The shape

A fact is marked where it lives, using one vocabulary:

- **Per item.** Whatever makes an item what it is: why it is read today, and its service.
  `Services[].items[]` gains `status`, `rules` and `lines`.
- **Per reading.** A correction to its citation goes on `ReadingsRefs[i]`, beside `printed`,
  as `correction`.
- **Per day.** What no item can carry goes in a new top-level `Basis` list: readings that
  are *not* read (IR-12, IR-18), fast marks (IR-25), a printed statement with no item (an
  aliturgical day), an open question, and a see's calendar (#161). Each rule applied
  to the day also gets one entry here, with its explanation.

```json
"Services": [{"id": "midday", "items": [
  {"type": "reading", "index": 0, "part": null, "basis": "inferred",
   "status": "inferred", "rules": ["IR-26"], "lines": ["p546.005", "p546.017"]}]}],
"ReadingsRefs": [{"…": "…", "printed": "Mark 8.27-9.12",
  "correction": {"how": "misprint", "as_printed": "Mark 8.27-9.13",
                 "lines": ["p494.029-030"], "ref": "tonatsooyts-errata.md §1.1"}}],
"Basis": [{"kind": "rule", "rule": "IR-26", "case": "IR-26.midday-again",
           "status": "inferred", "about": "service", "lines": ["p487.005-006"],
           "text": "…"}]
```

**Item keys.**

- `lines`: the print lines the item rests on, as the registers write them (`p546.053-054`).
  First the reading's own printed line, then the rubric that sets its service, then the
  part's rubric, where these are separate lines (the `line`, `rubric` and `part_rubric`
  columns of `reading-services.tsv`). For a repeat, the reading's line and the rubric that
  reads it again. Empty only where an inferred rule supplies the reading and the print
  gives none for the day (IR-17).
- `rules`: the inferred rules the item rests on, in any facet: that it is read today
  (IR-1, IR-2, IR-3, IR-4, IR-5, IR-7, IR-10, IR-11, IR-22, IR-23, IR-24), its verses
  (IR-20, IR-21), its service or part (IR-13 to IR-17, IR-26). `[]` if none.
- `status`: `printed` (no rule), `inferred` (some rule), `provisional` (a rule the register
  calls provisional, IR-10 today), `calendar` (a see's Օրացոյց sets it, #161). A corrected
  misprint stays `printed`: the correction rests on the print's own words, and
  `ReadingsRefs[i].correction` says so.

**`Basis` entries.** These are `{kind, case, status, about, lines, text}` (no `status` on
an `open` entry), plus `rule` where the case belongs to one and `observances` where it is
about them:

- `kind`: `rule` (a case of an inferred rule), `print` (a printed statement no item holds,
  such as «Եւ ապա զաւուր գիրքն կարդա» keeping the day's pair, or an aliturgical day), `open`
  (a question in `unresolved-conflicts.md` that touches the day, with `ref`), `calendar`
  (#161 §4, unchanged).
- `about`: `readings`, `citation`, `service`, `fast`.
- `case`: a stable id, such as `IR-12.presentation-fast-weekday` or `IR-25.3`. It keys the
  explanation and its status. A rule's cases can differ in status: IR-25's tier 1 is
  printed, its tier 3 inferred.
- `text`: the explanation, in `language` (section 3).

Rules: at most one case of a rule per day, so an item's `rules` joins to `Basis` by rule id.
A day served from the print alone has `Basis: []`: its items cite their lines. IR-0 and IR-6
are not listed on every day (Decision 7).

**Alternatives considered.**
- **Per day only.** This is the issue's first sketch and the shape of `Note`. It cannot say
  that a joined day's first canon is printed and its second inferred (IR-24), or that the
  same reading is printed in the morning and inferred at Midday (IR-26).
- **Everything in `Basis`, with entries pointing at items.** A reading read twice has one
  `ReadingsList` index and two bases, so the pointers would need group and item positions.
  Clients then rebuild per item what the item could have said itself.
- **Overloading `basis` into an object.** That breaks every client that reads it as a string.

## 3. The questions of #81

**Print line ids.** Each line id is the register cell verbatim, so a client can join it to
`reading-services.tsv`, `print-citations.tsv` and `second_volume_laydown.tsv`. A bare id is
the 1915 print. Other books take #161's source prefixes (Ճաշոց lines; calendar pages
`E2027:p22`). The prefixes themselves are defined by grabar-ocr Phase 13. Alternative:
expand each range into single lines. That is longer and joins nothing better.

**Rule ids.** Use `IR-n` exactly as in `inferred-rules.md`. Numbers are never reused
(IR-8, IR-19). A case id is `IR-n.<slug>`, or `print.<slug>` for kind `print`. Alternative:
rule ids only. But then one rule cannot give two explanations or two statuses, and IR-25
and IR-12 need both.

**Explanations and where they live.** Use a new register, `docs/sources/basis-cases.tsv`,
with one row per case: `case`, `rule`, `kind`, `status`, `about`, `lines` (the rule's own
printed basis), `en`, `hy`, `note`. It is projected to
`armenian_lectionary/data/basis_cases.json`, with `--check` for staleness, like every other
register here. Text is fixed per case and not templated per day: the response already shows
the day's weekday and observances. Drift is tested, not avoided by generation:
- each adopted rule in the table of `inferred-rules.md` has at least one case, and its
  status column agrees (adopted or provisional);
- a withdrawn rule (IR-8, IR-19) has none;
- every IR id in the `rules` column of `reading-services.tsv` (section 5) has a case;
- each rule's served day count matches its "Applies to" count in the register.

Alternative: generate the text from structured blocks in `inferred-rules.md`. That keeps one
file, but means parsing prose markdown, and that register is the maintainer's argument, not
the response's sentence.

**en and hy.** Both columns are stated by hand and reviewed, like `approved_en` and
`approved_hy`. If an `hy` cell is empty, the response under `hy` serves the `en` text and
adds `"text_language": "en"` to the entry. It never serves a machine translation. The
alternative, `text: null` under `hy`, says less, but leaves an Armenian reader with no
reason at all.

**A `see` override and a `projected` year.** This adopts #161 §4 as it stands:
- an item the see's calendar sets has `basis: "calendar"`, `status: "calendar"`,
  `rules: []` and `lines: ["E2027:p22"]`;
- `Basis` gains #161's `kind: "calendar"` entry (`see`, `edition`, `page`, `status` of
  `overrides`, `agrees`, `silent`, `projected` or `not-held`, `changes`, `classes`,
  `omitted`, and `year` when projected);
- default entries whose items the see replaced are dropped. On Etchmiadzin 2027-01-01, for
  example, IR-22 and IR-14 go, and the replaced citations are in `omitted`.

A projected year cites the held edition's page, and its `year` says which printing. So
2038-01-01 cites `E2027:p22` and never claims a 2038 print.

**`Source` and `Confidence`.**
- **Decided** (2026-12-25): they stay, with their 3.0.0 meaning, through 3.x. Retiring them
  is a decision for a later major release. Under this design the README calls them "the
  mechanism that served the list" and points readers to `Basis` for provenance.
- **`Note`**: freeze its 3.0.0 text too (Decision 6).
- **IR-12's days** keep their `Source` and `Confidence`. #81 adds `Basis`; it does not
  redefine those fields, so CLAUDE.md's "until issue #81 redefines those fields" will need
  rewording.
- **Under `see`** (#161 item 7): `Source: "oratsoyts"`, no `Confidence`, and a `Note`
  naming the edition and page, on a day whose readings the see changed. That fits the 3.0.0
  meaning: the calendar overlay is then the mechanism that served the list, and `see` is
  opt-in.
- **Whether `validated` stays a tier** (#81). Under `Source` it is a mechanism, so it stays.
  As evidence it is agreement with one outside source. That evidence belongs with the other
  outside witnesses (Decision 8), not with the print.

**bahk.** The issue says bahk gates on `Source`. It does not, in any checkout or remote
branch read on 2026-12-27 (`origin/main` 26f8627, worktrees, `bahk_react_native`). It reads
only these fields:
- `Liturgical Day`: `hub/services/feast_rename.py:131`, `:164`;
- `Observances`: `feast_rename.py:134`, `:309`, and `hub/services/feast_service.py:102`,
  `:116`, `:159`;
- `ReadingsRefs`: `hub/services/lectionary_service.py:86`, and
  `hub/management/commands/warm_passage_texts.py:91`.

It pins `armenian-lectionary>=2.1.0,<2.2.0` (`requirements.txt:56`). Nothing it reads
changes. A new key on `ReadingsRefs` (`correction`) only matters if `readings_from_refs`
rejects unknown keys, so check that when bahk upgrades. The README's advice to gate on
`Source` is the only known gating, and it stays true.

**Minor or major.** This fits a minor release, **3.1.0**: it adds keys to the items, one key
to `ReadingsRefs`, and the new `Basis` field, and no key or value is removed or changes
meaning. The item key the README reserved as `rule` becomes `rules`, a list, because one
item can rest on two rules. IR-14 or IR-24 with IR-15 is an example. That reservation was
never served. 4.0 is needed only to remove or redefine `Source`, `Confidence` or `Note`.

## 4. Five days

Abbreviated. Keys not shown are as in 3.0.0; `ReadingsRefs` is shown only for a correction.
The `text` values are drafts of `basis-cases.tsv` rows.

**1. An ordinary day: 2026-11-01, the Eighth Sunday of the Holy Cross.** The print's row
(p540.063) and its Midday rubric (p540.065) settle the day. Everything is `printed`.

```json
"Source": "validated-table",
"Services": [{"id": "midday", "items": [
  {"type": "reading", "index": 0, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.067-068", "p540.065"]},
  {"type": "reading", "index": 1, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.069-070", "p540.065"]},
  {"type": "reading", "index": 2, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.071-072", "p540.065"]}]}],
"Basis": []
```

**2. IR-18 and IR-26: 2027-12-09, the Conception on a Thursday.** The feast's four readings
are printed for the morning. IR-18 decides that the canon's «the day's Book» adds nothing,
and IR-26 that the Midday reads the four again.

```json
"Source": "validated-composite",
"Services": [
  {"id": "morning", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.005", "p545.088"]},
    "… indexes 1 to 3 likewise: p546.006-007, p546.008-009, p546.011-012"]},
  {"id": "midday", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "inferred", "status": "inferred",
     "rules": ["IR-26"], "lines": ["p546.005", "p546.017"]},
    "… indexes 1 to 3 likewise"]}],
"Basis": [
  {"kind": "rule", "rule": "IR-18", "case": "IR-18.dec9-saints-day", "status": "inferred",
   "about": "readings", "lines": ["p546.015-017", "p545.036"],
   "text": "December 9 falls on a saints' day, whose saint the Second Volume moves, so the canon's «the day's Book» adds no reading: the feast is read alone. Not printed: inferred rule IR-18."},
  {"kind": "rule", "rule": "IR-26", "case": "IR-26.midday-again", "status": "inferred",
   "about": "service", "lines": ["p487.005-006"],
   "text": "With no day's readings to give the Midday, the Midday reads the feast's morning readings again, as the Annunciation's canon does. Not printed: inferred rule IR-26."}]
```

**3. An IR-25 fast mark: 2027-09-17, the Feast of the Holy Cross on a Friday.** The readings
are printed (p534.050–055). The Friday's weekly fast is not marked: the print gives no
decision, and the engine follows Etchmiadzin. This day also corrects a misprint (John
«ԺԹ. 10» for 19.16, p534.054), shown as in day 5.

```json
"Source": "validated-table",
"Observances": [{"id": "feast_of_the_holy_cross", "is_fast": false, "is_comm": true, "…": "…"}],
"Basis": [
  {"kind": "rule", "rule": "IR-25", "case": "IR-25.3", "status": "inferred", "about": "fast",
   "observances": ["friday_fast"], "lines": [],
   "text": "On an ordinary Wednesday or Friday this feast lifts the weekly fast. The print gives no decision here; the engine follows the Etchmiadzin Օրացոյց, which lifts it on every such day it prints. Antelias and Constantinople keep the fast. Inferred rule IR-25."}]
```

`observances` names the weekly fast that the case leaves unmarked. Where a see marks it,
#161's `calendar` entry with `changes: ["fast"]` takes over.

**4. A Wednesday December 9: 2026-12-09.** Everything served is printed:
- the feast's four readings in the morning;
- the canon's «Եւ ապա զաւուր գիրքն կարդա» (p546.015–017), which keeps the Wednesday's pair
  at Midday (IR-12's printed exception; IR-19 is withdrawn);
- the fast, which stands inside the Fast of St. James of Nisibis (IR-25 tier 1, printed).

The sources still split on the day, so an `open` entry says which. No item is `inferred`.

```json
"Source": "validated-composite",
"Observances": [{"id": "james_nisibis_fast_day_3", "is_fast": true, "…": "…"},
                {"id": "feast_of_the_conception_of_st_mary", "is_fast": false, "…": "…"}],
"Services": [
  {"id": "morning", "items": ["… indexes 0 to 3 as on day 2, status printed"]},
  {"id": "midday", "items": [
    {"type": "reading", "index": 4, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.053-054", "p546.052"]},
    {"type": "reading", "index": 5, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.055-056", "p546.052"]}]}],
"Basis": [
  {"kind": "print", "case": "print.canon-keeps-day", "status": "printed", "about": "readings",
   "lines": ["p546.015-017"],
   "text": "The feast's canon reads the day's Book at Midday, after the feast's readings: «Եւ ապա զաւուր գիրքն կարդա»."},
  {"kind": "rule", "rule": "IR-25", "case": "IR-25.1", "status": "printed", "about": "fast",
   "observances": ["james_nisibis_fast_day_3"], "lines": ["p464.003-008", "p504.040-043"],
   "text": "The day falls inside a named fast, and the print keeps a fast through a feast that falls in it."},
  {"kind": "open", "case": "open.dec9-wednesday", "about": "readings",
   "ref": "unresolved-conflicts.md §7", "lines": [],
   "text": "The calendars differ on December 9 on a Wednesday: Etchmiadzin 2026 reads the Wednesday's pair, as the canon says; Antelias 2020 and 2026 and Etchmiadzin 2015 and 2020 read the feast alone."}]
```

**5. A misprint corrected: 2026-05-10, the Sixth Sunday of Eastertide.** The evening's
Gospel is printed «Մարկ. Ը. 27 … վ. Թ. 13» (p494.029–030). Its words close Armenian 9:12,
so 9.12 is served. This day also shows two things that are not corrections:
- the Andastan's reading, printed Matthew 27.36-50 and served on its 1895 base 27.35-50, is
  the alignment, which `citation` and `printed` already show;
- that reading's part rests on IR-15.

```json
"Source": "validated-table",
"ReadingsRefs": [
  "… indexes 0 to 5 have no correction (null) …",
  {"citation": "Mark 8.27-9.12", "printed": "Mark 8.27-9.12", "…": "…",
   "correction": {"how": "misprint", "as_printed": "Mark 8.27-9.13",
                  "lines": ["p494.029-030"], "ref": "tonatsooyts-errata.md §1.1"}}],
"Services": [{"id": "evening", "items": [
  {"type": "reading", "index": 4, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p494.017", "p494.016"]},
  {"type": "reading", "index": 5, "part": {"id": "blessing_of_the_fields", "…": "…"},
   "basis": "rubric", "status": "inferred", "rules": ["IR-15"],
   "lines": ["p494.022", "p494.016", "p494.023"]},
  {"type": "reading", "index": 6, "part": {"id": "dismissal", "…": "…"}, "basis": "rubric",
   "status": "printed", "rules": [], "lines": ["p494.029-030", "p494.016", "p494.028"]}]}],
"Basis": [
  {"kind": "rule", "rule": "IR-15", "case": "IR-15.andastan-bounds", "status": "inferred",
   "about": "service", "lines": [],
   "text": "Where the Blessing of the Fields begins and ends is our reading of the print. Inferred rule IR-15."}]
```

`correction.how` is `misprint` (errata §1) or `decided` (a number its own words disagree
with, errata §4). IR-20 and IR-21 excerpts are rule cases with `about: "citation"`, not
corrections.

## 5. Build, in brief

- **`reading-services.tsv`**: move the IR ids its `note` names into a `rules` column. Its
  projection, `reading_services.json`, gains each rule's `lines` and `rules`, so `Services`
  items are filled where they are built today. Add a `rules` column to
  `second_volume_laydown.tsv` for IR-1's rows.
- **Corrections**: project from `print-citations.tsv` (`how` `misprint`) and `print-serve.tsv`
  (`misprint`, `decided`). Key them on the printed citation and the day's ids, as
  `print_citations.json` is keyed.
- **Rules that select readings** are named where they are applied:
  - `_TierResult` gains `cases`;
  - `_serve_joined_days` adds its own case;
  - the position overlay reports its IR-25 tier;
  - the rules that change no reading (IR-2, IR-12, IR-18, IR-22) are named by a post-pass
    of predicates over the date and `ObservanceIds`, each pinned to the register's
    "Applies to" count (IR-12 356, IR-18 521, IR-22 2,433).
  - The tier ladder does not move.
- **Tests**, beyond those in section 3:
  - every item has `lines` or a rule;
  - `status` follows from `rules`;
  - one case per rule per day;
  - the unlabelled-rule days of section 1 go to 0 and are ratcheted;
  - with `Basis` and the new keys removed, every response equals 3.0.x's.

## 6. Decisions

### Decided

1. **3.1.0, additive** (maintainer, 2026-12-25). `Source` and `Confidence` stay, with their
   3.0.0 meaning. Retiring them is a later major release's decision.
2. **The principle** (maintainer, 2026-12-27). The response publishes the authorities'
   practice, adds as little of our own as it can, and says which parts are ours and where
   the books are silent.
3. **From #161** (2026-12-27): there is no printed-only mode; a see's calendar is a `Basis`
   entry; a year we do not hold is projected by year type, never presented as that year's
   print.
4. **Inferred rule numbers are never reused** (IR-8, IR-19).

### Open, each with a recommendation

1. **Placement.** Items carry `status`, `rules` and `lines`, `ReadingsRefs[i]` carries
   `correction`, and day facts go in `Basis`. *Recommended.* The alternative is everything
   in `Basis`, with entries pointing at items.
2. **`rules` (a list) in place of the reserved `rule`.** *Recommended*: one item can rest on
   two rules.
3. **Item `status`**: `printed`, `inferred`, `provisional` or `calendar`, with a corrected
   misprint staying `printed`. *Recommended.* The alternative is a fifth value,
   `corrected`.
4. **Explanations**: in `docs/sources/basis-cases.tsv`, projected to
   `basis_cases.json`, fixed text per case, tied to `inferred-rules.md` by tests.
   *Recommended.* The alternative is to parse the markdown register.
5. **Armenian text**: hand-reviewed `hy`. Where a cell is empty, serve the `en` text with
   `text_language: "en"`. *Recommended.* The alternative is `null`.
6. **`Note`**: freeze its 3.0.0 text, as `Source` and `Confidence` are frozen; new prose
   goes only into `Basis`. *Recommended.*
7. **IR-0 and IR-6** (the Paschal table under every day). List an IR-6 case on the days of
   1956 and 2040, and an IR-0 case on days whose Paschal row is `generated` and was not
   checked on the image. Otherwise do not list them. *Recommended.* The alternative is to
   list them on no day and document them only.
8. **Outside agreement** (#81 goal 4). In 3.1.0 it is limited to `open` entries (questions
   already in `unresolved-conflicts.md`) and `see`. Per-day agreement with the site and the
   calendars waits for a later release. *Recommended.* The alternative is an `outside`
   entry on every day we can compare.
9. **`Source` under `see`** (#161 item 7): `oratsoyts`, with no `Confidence` and a `Note`
   naming the edition and page, on days whose readings the see changed. *Recommended.* The
   alternative leaves `Source` unchanged and shows the see in `Basis` only.
10. **Printed cases of a rule** (IR-25 tier 1, IR-12's printed exception). List them as
    `printed` entries, so the day says why its fast or its pair stands. *Recommended.* The
    alternative lists only inferred cases.
