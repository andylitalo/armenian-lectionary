# Design: the basis of each reading (#81)

Status: **design for 3.1.0, decided** (section 6), and **built** (#81): the register is
[`basis-cases.tsv`](basis-cases.tsv), the engine's pass `engine._serve_basis`, the tests
`tests/test_basis.py`; the README's "`Basis`" section is the served contract. The section 1
counts come from a sweep of the engine at `main` a16ceaf (3.0.0 with #167's psalms) over
1924–2532 (222,434 days) and 2001–2027 (9,861 days); `Source`, `Confidence` and `Note` are
as at a365d09 (3.0.0), which the psalms did not change. It answers #81. It also fills in the
provenance shape that the `see` design ([`traditions-design.md`](traditions-design.md), PR
#161) decided in its §9, items 13, 14 and 19, and covers the Sunday office Gospels of PR
#168 (`OfficeGospels`, IR-29 to IR-32).

The principle (maintainer, 2026-12-27): publish what the authorities practise as faithfully
as we can, and add as little of our own convention as we can. Where the books are silent or
a rule is not certain, say less, and say which. Like the Companion's "Why this" lines, each
item gets a status and a reason.

## 1. What the response carries today

| Field | Values, 1924–2532 | 2001–2027 | What it means, the print being the authority |
|---|---|---|---|
| `Source` | `validated-table` 213,182; `first-volume-cohort` 2,716; `second-volume-cycle` 2,430; `validated-composite` 1,838; `generative-composite` 881; `first-volume-continua` 515; `first-volume-canon` 440; `first-volume-composite` 432 | 9,504; 124; 65; 82; 39; 24; 13; 10 | The **mechanism** that produced the list, not the evidence for it. `validated-*` (96.7%) says sacredtradition.am's table agreed in every cached year. It does not say whether the print supports the list: the print pass checks that line by line (`print-citations.tsv`). The other values name a part of the print (a Second Volume row, a First Volume canon) or a joined day. |
| `Confidence` | absent 212,711; `source-derived` 6,329; `validated` 2,309; `inferred-rule` 1,085 | 9,484; 230; 102; 45 | Coarse, and absent on 95.6% of days. `validated` is set only on the aliturgical days, the Fast of the Catechumens' Monday to Thursday. `inferred-rule` covers IR-1, 3, 4, 5, 7, 10, 11, 23 and 24 only. |
| `Note` | on 9,734 days; 1,085 name a rule (IR-24 609, IR-3 180, IR-23 126, IR-10 58, IR-7 30, IR-11 24, IR-1 24, IR-5 23, IR-4 11); the rest describe the tier (pre-Lent cohort 2,716, aliturgical 2,309, Second Volume saint 1,691 and row 715, and five more) | 378; 45 name a rule | Free prose, one text per tier, often still in the old model ("not cross-year validated against sacredtradition.am"). It is not structured and has no line ids. |
| `Services[].items[].basis` | `rubric` 1,356,841; `office_items` 46,250 (IR-13); `reread` 33,067; `default` 7,051 (IR-14); `inferred` 6,647 (IR-9, IR-16, IR-17, IR-26, IR-28); of 1,449,856 items, 475,270 of them psalms (before #167: 903,296; 33,478; 27,944; 6,442; 3,426; of 974,586) | 60,146; 2,048; 1,473; 315; 297; of 64,279 (43,209 before #167) | Already per item and already tied to the print, but **only for the service**. It does not say which line or which rule, or why the reading is read on this day. |

18,011 days (8.1%) carry some mark (`inferred-rule`, or an item whose basis is not `rubric`
or `reread`); 796 do in 2001–2027 (16,272 and 718 before #167's psalms, whose `inferred`
items are IR-9's, 2,612, and IR-28's, 609). Eight adopted rules that bear on served days
carry no mark at all: IR-2 (the joined days), IR-12 (356 days), IR-15 (the Andastan's
bounds), IR-18 (521), IR-20 and IR-21 (609 each), IR-22 (2,433) and IR-25 (fast marks). The
117 misprints the print pass corrects (`print-citations.tsv`, `how` `misprint`) and the 12
psalm numbers it reads as meant (`psalm-cues.tsv`, P1–P12) are marked nowhere in the
response. #168 adds IR-29 to IR-32: IR-29 to IR-31 show as `basis: "inferred"` on the
Myrrhbearers' Gospel's `office_gospel` item, and IR-32 only as the Healing Gospel's absence.

IR-0 and IR-6 extend and correct the Great Paschal table (`great_paschal_cycle_index.csv`),
which the engine does not read. It chooses the Second Volume's section by the Gregorian
Easter date (`engine._cycle_saint`; IR-6, "no served reading"), so no served day rests on
them.

## 2. The shape

A fact is marked where it lives, using one vocabulary:

- **Per item.** Whatever makes an item what it is: why it is read today, and its service.
  Every item of `Services[].items[]` gains `status`, `rules` and `lines`, whatever its
  `type`: `reading`, `non_scripture_reading` (from `non-scripture-readings.tsv`'s `lines`),
  `psalm` (#167) and `office_gospel` (#168).
- **Per entry.** A correction to a citation goes beside `printed`, as `correction`, on every
  entry that carries `printed`: `ReadingsRefs[i]`, `Psalms[i]` and `OfficeGospels[i]`. The
  key is always present, `null` where there is none, as `mid_verse` is.
- **Per day.** What no item can carry goes in a new top-level `Basis` list: readings that
  are *not* read (IR-12, IR-18), fast marks (IR-25), a printed statement with no item (an
  aliturgical day), a recorded conflict of sources, and a see's calendar (#161). Each rule
  applied to the day also gets one entry here, with its explanation.

```json
"Services": [{"id": "midday", "items": [
  {"type": "reading", "index": 0, "part": null, "basis": "inferred",
   "status": "inferred", "rules": ["IR-26"], "lines": ["p546.005", "p546.017", "p545.082"]}]}],
"ReadingsRefs": [{"…": "…", "printed": "Mark 8.27-9.12",
  "correction": {"how": "misprint", "status": "printed", "as_printed": "Mark 8.27-9.13",
                 "lines": ["p494.029-030"],
                 "ref": "docs/verification/tonatsooyts-errata.md#11-margin-number-slips"}}],
"Basis": [{"kind": "rule", "rule": "IR-26", "case": "IR-26.midday-again",
           "status": "inferred", "about": "services", "lines": ["p487.005-006"],
           "text": "…"}]
```

**Item keys.**

- `lines`: the print lines the item rests on, as the registers write them (`p546.053-054`).
  In order, where these are separate lines:
  - the reading's own printed line;
  - the rubric that sets its service, and the part's rubric;
  - the printed heading of its day (the `line`, `rubric`, `part_rubric` and `day` columns
    of `reading-services.tsv`);
  - on a day the Second Volume lays down, its row (`second_volume_laydown.tsv` `line_ids`),
    on the items of the canons the row names (#186): not on February 13's eve of the
    Presentation (p462.050–083), which the day reads beside the row's saint and no row
    names. A row that joins two canons both read, or whose rubric reads another canon's
    Book and Gospel, is on every item but an office Gospel (`engine._of_the_row`).

  For a repeat: the reading's line, the rubric that reads it again, and the day's heading. A
  reading an inferred rule places on a day that does not print it still cites its own line:
  Palm Sunday's John 12.44-50 cites p499.056, where the print gives it, with IR-17 in
  `rules`; IR-9's Nativity-fast psalm cites the cue where the print gives it (Friday's
  p543.082-083), the rubric «ըստ աւուր պատշաճին» (p549.037, the register's cell) and the
  day's heading (p549.059 on Friday 2027-01-01). A reading the print gives nowhere cites
  the line of the printed reading it is taken from: the Holy Forefathers' 1 Samuel 25.1,
  which the Ճաշոց supplies by IR-21, cites p518.016-017, the run it excerpts. A reading
  kept on a day whose print does not give it cites only its rubric and the day's heading:
  Nune and Mane's Song of Solomon 3.1-4 (IR-33) cites p509.022 and p509.019, not
  p509.024-025, which prints another reading. No item's `lines` is empty.

  For an `office_gospel` (decided, 2026-12-28): the entry's `text_lines` first (the passage
  as printed), then the Ժամագիրք rubric or heading line that sets the slot. For the Healing
  Gospel that is the rubric «Յաւուրս կիւրակէից աստ ընթերցեալ լինի աւետարան բժշկութեան»
  (p304.010-012), so `healing_luke` has `["p305.012-043", "p304.010-012"]`. No rubric reads
  the Myrrhbearers' Gospel each Sunday (IR-29), so its item cites the heading of the hymn
  that opens its order, «Երգ իւղաբերից աւետարանին» (p278.001). The Ժամագիրք's ids come from
  a research OCR without a reviewed layout and may move by a line or two; they are bare ids,
  since the Ժամագիրք is in the same PDF as the Տօնացոյց (scans 179–452, #168).
- `rules`: the inferred rules the item rests on, in any facet: that it is read today
  (IR-1, IR-2, IR-3, IR-4, IR-5, IR-7, IR-9, IR-10, IR-11, IR-22, IR-23, IR-24, IR-27, IR-29,
  IR-33, IR-34), its
  verses or number (IR-20, IR-21, IR-28, IR-30, IR-31), its service or part (IR-13 to IR-17,
  IR-26). `[]` if none. IR-32 is never on an item: it decides where the Healing Gospel is
  not read, so it is a day's `Basis` entry (below).
- `status`: `printed` (no rule), `inferred` (some rule), `provisional` (a rule the register
  calls provisional, IR-10 today), `calendar` (a see's Օրացոյց sets it, #161). `inferred`
  means that at least one facet rests on a rule, and the day's `Basis` entry for that rule
  says which facet (`about`). Where several apply, the strongest claim of ours wins:
  `calendar`, then `provisional`, then `inferred`, then `printed`. A corrected misprint
  stays `printed` where the print's own words settle the number. A correction whose
  `status` is `inferred` makes its item `inferred` (below).
- **An item's `status` follows its own presence** (decided, 2026-12-28). A served Healing
  Gospel is `printed`, its `basis` `rubric` and its `rules` `[]`: its rubric reads it and
  nothing takes its slot. IR-32 appears only as a day-level `rule` entry, on the Sundays
  where it removes the Healing Gospel, with the withheld Gospel in `omitted`. IR-29 to IR-31
  make the Myrrhbearers' item `inferred` (IR-29 on every one, IR-30 or IR-31 beside it on
  the Sundays they decide). IR-31 decides a day, Pentecost, not a form: the build adds it
  on Pentecost only, by date, and does not take it from the `rules` cell of #168's
  `myrrhbearers_luke_resurrection` row, which also serves Easter+21.

**`correction`** (on `ReadingsRefs[i]`, `Psalms[i]` and `OfficeGospels[i]`; decided,
2026-12-28). `{how, status, as_printed, lines, ref}`:

- `how`: `misprint` (errata §1, and the psalm numbers P1–P12), `decided` (a number its own
  words disagree with, errata §4), or `calendar-misprint` (a see's calendar misprint, #161
  decision 9, below).
- `as_printed`: the citation as printed. For a reading that is `print-citations.tsv`'s
  `citation` column, not `print-serve.tsv`'s `from`, which is sacredtradition.am's. For a
  psalm it comes from `psalm-cues.tsv`: the cue's printed number (`number`), read as a
  psalm. On the Exaltation (2026-09-13) the cue «սաղ. ՂԷ. Բարձր արարէք» (p532.012-013, P12)
  prints ՂԷ for ՂԸ, and its words are 98:5, so `Psalms[i]` serves `Psalms 98.5` with
  `{"how": "misprint", "status": "printed", "as_printed": "Psalms 97", "lines":
  ["p532.012-013"], "ref": "docs/sources/psalm-cues.tsv"}`.
- `status`: `printed` where the print's own words settle the number, as for P1–P12 (the
  cue's words, or, for P2, P10 and P11, the print's own course of psalms). `inferred` where
  another book settles it: Exodus 15.22-27 and 1 Corinthians 1.1-9, settled by the Ճաշոց.
  Every misprint's is `printed`.
- `ref`: a repository path with its anchor; for a psalm, the register, whose row the line
  id in `lines` names.
- **A see's calendar misprint** (#161 decision 9; decided, 2026-12-28): `{how:
  "calendar-misprint", status: "printed", as_printed, lines: ["E2015:p…"], ref}` on the
  reading, `as_printed` the calendar's citation and `lines` its page, with the class
  (`oratsoyts-misprint` or `tonatsooyts-misprint`) in the calendar `Basis` entry's `classes`.
  Etchmiadzin 2015-08-30's Isaiah «19.8-19» for 9.8-19 is one (#161 §4). A projected year
  carries none.
- `OfficeGospels[i].correction` is `null` on every Sunday today: no office Gospel's number
  is corrected.

IR-20 and IR-21 excerpts are rule cases with `about: "citation"`, not corrections (the Holy
Forefathers' 1 Samuel 15.34-35 has `correction: null`, as each Genesis excerpt has). So is
IR-28: its cue prints no number, so `Psalms[i].printed`, `Psalms 50.3`, is the rule's number,
and the entry's `correction` is `null`; the item has `rules: ["IR-28"]`.

**`Basis` entries.** Their keys depend on `kind`, which a client reads first:

| `kind` | What it is | Keys |
|---|---|---|
| `print` | a printed statement no item holds: «Եւ ապա զաւուր գիրքն կարդա» keeping the day's pair, an aliturgical day, the printed tier of a rule (IR-25 tier 1, IR-12's exception) | `case`, `status` (`printed`), `about`, `lines`, `text`; `ref` (the rule whose printed tier it is); `observances` |
| `rule` | a case of an inferred rule | `rule`, `case`, `status` (`inferred` or `provisional`), `about`, `lines`, `text`; `observances`; `omitted` (also the Healing Gospel IR-32 withholds) |
| `conflict` | an entry of `unresolved-conflicts.md` that touches the day: an open question, or a decided one the sources split on | `case`, `about`, `ref`, `lines`, `text` (no `status`) |
| `calendar` | a see's calendar, #161 §4 unchanged | `see`, `edition`, `page`, `status` (#161's: `overrides`, `agrees`, `silent`, `projected`, `not-held`), `changes`, `classes`, `omitted`, and `year` (the full date the held edition printed) when projected |

- `about`: `readings`, `citation`, `services`, `fast`, `observances`. These are #161's
  `changes` values, plus `citation`. IR-1 and IR-25 change names and marks, so
  `observances` is among them.
- `case`: a stable id, such as `IR-12.presentation-fast-weekday` or
  `print.fast-stands-through-feast`. It keys the explanation.
- `lines`: built per day. They start from the case's lines in `basis-cases.tsv` and add the
  day's own, such as the Second Volume row for the year's type.
- `observances`: the ids the entry concerns. On IR-25 it is the fast observance the case
  marks or leaves unmarked, whether or not the day serves it.
- `omitted`: where a rule leaves printed readings of the day unread (IR-2's second canon,
  IR-12's weekday pair, the Healing Gospel IR-32 withholds), their citations, as on #161's
  calendar entry.
- `text`: the explanation, in `language` (section 3).
- A rule's printed tier is a `print` entry, so `kind: "rule"` always means an inferred
  rule. IR-25's tier 1 gets one only on the classes its register lists in tier 1: a feast
  of the Lord or of the Mother of God inside a fast (February 14, April 7, September 8,
  November 21 and December 9). Ordinary fast days do not get one.

Rules:
- At most one case of a rule per day, so an item's `rules` joins to `Basis` by rule id.
- Entries come in a fixed order: `print`, `rule` by rule number, `conflict`, `calendar`.
- A day served from the print alone has `Basis: []`: its items cite their lines.
- On an install without `basis_cases.json`, `Basis` is `null`, so `[]` keeps its one
  meaning.
- Without `reading_services.json`, every reading is in the last group (README, Services),
  and the item keys are `null`.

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
the 1915 PDF: the Տօնացոյց, and the Ժամագիրք in scans 179–452 of the same PDF (#168). Other
sources take prefixes. grabar-ocr Phase 13 defines the source prefix (`J1915:`); a book's
prefix comes from grabar-ocr's book table (`docs/backlog/second_book.md`: `ch:` for the
Ճաշոց); and the calendar pages' (`E2027:p22`, #161 §4) are this repository's extension.
Alternative: expand each range into single lines. That is longer and joins nothing better.

**Rule ids.** Use `IR-n` exactly as in `inferred-rules.md`. Numbers are never reused
(IR-8, IR-19). A case id is `IR-n.<slug>`, or `print.<slug>` / `conflict.<slug>`.
Alternative: rule ids only. But then one rule cannot give two explanations or two statuses,
and IR-25 and IR-12 need both.

**Explanations and where they live.** Use a new register, `docs/sources/basis-cases.tsv`,
with one row per case. Its columns are `case`, `rule`, `kind`, `status`, `about`, `lines`
(the case's own printed basis), `days` (the days in 1924–2532 it is served on), `en`, `hy`
and `note`. It is projected to `armenian_lectionary/data/basis_cases.json`, with `--check`
for staleness, like every other register here. Text is fixed per case and not templated per
day: the response already shows the day's weekday and observances. Drift is tested, not
avoided by generation, and no test parses prose:
- each adopted rule in the table of `inferred-rules.md` has at least one case, and its
  status column agrees (adopted or provisional). IR-0 and IR-6 are the exception: no day
  rests on them;
- a withdrawn rule (IR-8, IR-19) has none;
- every IR id in a `rules` column has a case: `reading-services.tsv`'s (section 5), its
  psalm rows included, and `office-gospels.tsv`'s; so does IR-9, whose weekday psalm no row
  holds (`psalm_cues.json`'s `ir9`);
- each case's served day count equals its `days` cell. The register's prose counts are kept
  in step by hand, as the README's are.

Alternative: generate the text from structured blocks in `inferred-rules.md`. That keeps one
file, but means parsing prose markdown, and that register is the maintainer's argument, not
the response's sentence.

**en and hy.**
- Both columns are stated by hand and reviewed, like `approved_en` and `approved_hy`.
- If an `hy` cell is empty, the response under `hy` serves the `en` text and adds
  `"text_language": "en"` to the entry. It never serves a machine translation.
- The alternative, `text: null` under `hy`, says less, but leaves an Armenian reader with
  no reason at all.
- The README's "provenance fields stay English" (`GET /readings`) then needs a qualifier:
  `Basis[].text` follows `language`, while every id, `kind`, `case`, `status` and `about`
  stays English.

**A `see` override and a `projected` year.** This adopts #161 §4 and its decision 19:
- an item the see's calendar sets has `basis: "calendar"`, `status: "calendar"`,
  `rules: []` and `lines: ["E2027:p22"]`;
- `Basis` gains #161's `kind: "calendar"` entry (`see`, `edition`, `page`, `status` of
  `overrides`, `agrees`, `silent`, `projected` or `not-held`, `changes`, `classes`,
  `omitted`, and `year` when projected);
- default entries whose items the see replaced are dropped. On Etchmiadzin 2027-01-01, for
  example, IR-14 goes, and the replaced citations are in `omitted`; IR-9's psalm
  stays where it was, and so does its entry (#161 §3, Psalms);
- a calendar misprint is a `correction` with `how: "calendar-misprint"` (section 2).

A projected year cites the held edition's page, and its `year` says which printing. So
2100-01-01, of 2027's type (03-28, not a leap year), cites `E2027:p22` and never claims a
2100 print.

**`Source`, `Confidence` and `Note`.**
- **Decided** (2026-12-25): they stay, with their 3.0.0 meaning, through 3.x. Retiring them
  is a decision for a later major release. Under this design the README calls them "the
  mechanism that served the list" and points readers to `Basis` for provenance.
- **`Note`**: freeze its 3.0.0 text too (decision 22), except under `see`.
- **IR-12's days** keep their `Source` and `Confidence`. #81 adds `Basis`; it does not
  redefine those fields. CLAUDE.md's "until issue #81 redefines those fields" will need
  rewording, and so will IR-12's "What it changes" paragraph in `inferred-rules.md`
  ("issue #81, which redefines those fields").
- **Under `see`** (decided in #161 §9, item 13): `Source: "oratsoyts"` and a `Note` naming
  the edition and page, on a day whose readings the see changed. The calendar overlay is
  then the mechanism that served the list, and `see` is opt-in. `Confidence` is absent
  there (decision 23).
  - `Source` is not in the README's list of values that only grow. `oratsoyts` appears only
    under the opt-in `see`, so no 3.0 client meets it. The README should still list it.
- **Whether `validated` stays a tier** (#81). Under `Source` it is a mechanism, so it stays.
  As evidence it is agreement with one outside source. That evidence belongs with the other
  outside witnesses (decision 24), not with the print.

**bahk.** The issue says bahk gates on `Source`. It does not, in any checkout or remote
branch read on 2026-12-27 (`origin/main` 26f8627, worktrees, `bahk_react_native`). It reads
only these fields:
- `Liturgical Day`: `hub/services/feast_rename.py:131`, `:164`;
- `Observances`: `feast_rename.py:134`, `:309`, and `hub/services/feast_service.py:102`,
  `:116`, `:159`;
- `ReadingsRefs`: `hub/services/lectionary_service.py:86`, and
  `hub/management/commands/warm_passage_texts.py:91`.

It pins `armenian-lectionary>=2.1.0,<2.2.0` (`requirements.txt:56`). Nothing it reads
changes. `readings_from_refs` copies `book` and the four span keys by name and ignores the
rest, so the new `correction` key is safe. The README's advice to gate on `Source` is the
only known gating, and it stays true.

**Minor or major.** This fits a minor release, **3.1.0**. It adds keys to the items, one
key, `correction`, to each entry that carries `printed`, and the new `Basis` field, and no
key or value is removed or changes meaning. The item key the README reserved as `rule`
becomes `rules`, a list, because one item can rest on two rules. An Andastan reading at a
morning office rests on IR-13 and IR-15: 14,616 reading items and 3,045 psalm items, on
3,045 days in 1924–2532 (648 and 135, on 135 days, in 2001–2027), Easter 2026-04-05 among
them. That reservation was never served. The
reserved-names test (`tests/test_reading_services.py`,
`test_the_reserved_names_are_served_nowhere`, which forbids `rule` and `lines` at any level)
changes with it: `lines` is allowed on items, in a `correction` and in `Basis` entries;
`rule` only as a `Basis` entry's key, and `rules` on items. 4.0 is needed only to remove or
redefine `Source`, `Confidence` or `Note`.

## 4. Five days

Abbreviated. Psalm items are shown on day 1 only; keys not shown are as on `main`;
`ReadingsRefs` is shown only for a correction. The `text` values are drafts of
`basis-cases.tsv` rows.

**1. An ordinary day: 2026-11-01, the Eighth Sunday of the Holy Cross.** The print's row
(p540.063) and its Midday rubric (p540.065) settle the day's readings, and they are
`printed`. The Sunday's morning office reads the Ժամագիրք's two Gospels: the Healing
Gospel is printed for the tone (p304.010-012), and the Myrrhbearers' Gospel's place in the
Sunday order is ours, by IR-29, so that item is `inferred` and the day has IR-29's entry.

```json
"Source": "validated-table",
"Services": [
  {"id": "morning", "items": [
    {"type": "office_gospel", "index": 0, "part": null, "basis": "inferred",
     "status": "inferred", "rules": ["IR-29"], "lines": ["p279.061-p280.055", "p278.001"]},
    {"type": "office_gospel", "index": 1, "part": null, "basis": "rubric",
     "status": "printed", "rules": [], "lines": ["p304.048-p305.011", "p304.010-012"]}]},
  {"id": "midday", "items": [
  {"type": "psalm", "index": 0, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.066", "p540.065", "p540.063"]},
  {"type": "reading", "index": 0, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.067-068", "p540.065", "p540.063"]},
  {"type": "reading", "index": 1, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.069-070", "p540.065", "p540.063"]},
  {"type": "reading", "index": 2, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p540.071-072", "p540.065", "p540.063"]}]}],
"Psalms": [{"citation": "Psalms 64.2", "printed": "Psalms 64.2", "…": "…", "correction": null}],
"OfficeGospels": [{"id": "myrrhbearers_mark", "citation": "Mark 15.42-16.8", "…": "…"},
                  {"id": "healing_mark", "citation": "Mark 7.31-37", "…": "…"}],
"Basis": [
  {"kind": "rule", "rule": "IR-29", "case": "IR-29.myrrhbearers-by-tone", "status": "inferred",
   "about": "readings",
   "lines": ["p483.010-012", "p466.016-017", "p466.045-046", "p304.013-p306.013"],
   "text": "…"}]
```

A weekday served from the print alone, such as 2026-06-01, has `"Basis": []`.

**2. IR-18 and IR-26: 2027-12-09, the Conception on a Thursday.** The feast's four readings
are printed for the morning. IR-18 decides that the canon's «the day's Book» adds nothing,
and IR-26 that the Midday reads the four again. The Second Volume's row for 2027's type
prints the feast alone, «9. Եշ. ԱՁ. Տօն Յղութեան» (p573.003–004).

```json
"Source": "validated-composite",
"Services": [
  {"id": "morning", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.005", "p545.088", "p545.082"]},
    "… indexes 1 to 3 likewise: p546.006-007, p546.008-009, p546.011-012"]},
  {"id": "midday", "items": [
    {"type": "reading", "index": 0, "part": null, "basis": "inferred", "status": "inferred",
     "rules": ["IR-26"], "lines": ["p546.005", "p546.017", "p545.082"]},
    "… indexes 1 to 3 likewise"]}],
"Basis": [
  {"kind": "rule", "rule": "IR-18", "case": "IR-18.dec9-saints-day", "status": "inferred",
   "about": "readings", "lines": ["p546.015-017", "p545.036", "p573.003-004"],
   "text": "December 9 falls on a saints' day, whose saint the Second Volume moves, so the canon's «the day's Book» adds no reading: the feast is read alone. Not printed: inferred rule IR-18."},
  {"kind": "rule", "rule": "IR-26", "case": "IR-26.midday-again", "status": "inferred",
   "about": "services", "lines": ["p487.005-006"],
   "text": "With no day's readings to give the Midday, the Midday reads the feast's morning readings again, as the Annunciation's canon does. Not printed: inferred rule IR-26."}]
```

**3. An IR-25 fast mark: 2027-09-17, the Feast of the Holy Cross on a Friday.** The readings
are printed (p534.050–055). The Friday's weekly fast is not marked: the print gives no
decision, and the engine follows Etchmiadzin. This day also corrects a misprint (John
«ԺԹ. 10» for 19.16, p534.054-055), shown as in day 5.

```json
"Source": "validated-table",
"Observances": [{"id": "feast_of_the_holy_cross", "is_fast": false, "is_comm": true, "…": "…"}],
"Basis": [
  {"kind": "rule", "rule": "IR-25", "case": "IR-25.tier-3", "status": "inferred", "about": "fast",
   "observances": ["friday_fast"], "lines": [],
   "text": "On an ordinary Wednesday or Friday this feast lifts the weekly fast. The print gives no decision here; the engine follows the Etchmiadzin Օրացոյց, which lifts it on every such day it prints. Antelias and Constantinople keep the fast. Not printed: inferred rule IR-25."}]
```

`observances` names the weekly fast that the case leaves unmarked. A see that marks the fast
here (Antelias, Constantinople) changes nothing served yet. #161 §3 defers a see's fast on a
day with no fast observance until the date-level `Calendar.is_fast_day` (PR #16) exists.

**4. A Wednesday December 9: 2026-12-09.** Everything served is printed:
- the feast's four readings in the morning;
- the canon's «Եւ ապա զաւուր գիրքն կարդա» (p546.015–017), which keeps the Wednesday's pair
  at Midday (IR-12's printed exception; IR-19 is withdrawn);
- the fast, which stands inside the Fast of St. James of Nisibis (IR-25 tier 1, printed).
  The Second Volume's row for 2026's type marks the day «Պահք» beside the feast (p590.026–027).

The sources still split on the day, so a `conflict` entry says which. The Midday's Gospel
rests on what «զաւուր գիրքն», "the day's Book", covers: the Book and the Gospel, the
maintainer's reading of the print (settled 2026-12-22, `unresolved-conflicts.md` §9), so a
second `conflict` entry names it. No item is `inferred`.

```json
"Source": "validated-composite",
"Observances": [{"id": "james_nisibis_fast_day_3", "is_fast": true, "…": "…"},
                {"id": "feast_of_the_conception_of_st_mary", "is_fast": false, "…": "…"}],
"Services": [
  {"id": "morning", "items": ["… indexes 0 to 3 as on day 2, status printed"]},
  {"id": "midday", "items": [
    {"type": "psalm", "index": 1, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.052", "p546.051"]},
    {"type": "reading", "index": 4, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.053-054", "p546.052", "p546.051"]},
    {"type": "reading", "index": 5, "part": null, "basis": "rubric", "status": "printed",
     "rules": [], "lines": ["p546.055-056", "p546.052", "p546.051"]}]}],
"Basis": [
  {"kind": "print", "case": "print.canon-keeps-day", "status": "printed", "about": "readings",
   "ref": "IR-12", "lines": ["p546.015-017"],
   "text": "The feast's canon reads the day's Book at Midday, after the feast's readings: «Եւ ապա զաւուր գիրքն կարդա»."},
  {"kind": "print", "case": "print.fast-stands-through-feast", "status": "printed",
   "about": "fast", "ref": "IR-25", "observances": ["james_nisibis_fast_day_3"],
   "lines": ["p464.003-008", "p504.040-043", "p463.073-075", "p590.026-027"],
   "text": "The day falls inside a named fast, and the print keeps a fast through a feast that falls in it."},
  {"kind": "conflict", "case": "conflict.dec9-wednesday", "about": "readings",
   "ref": "docs/sources/unresolved-conflicts.md#7-december-9-on-a-wednesday", "lines": [],
   "text": "The calendars differ on December 9 on a Wednesday: Etchmiadzin 2026 reads the Wednesday's pair, as the canon says; Antelias 2020 and 2026 and Etchmiadzin 2015 and 2020 read the feast alone."},
  {"kind": "conflict", "case": "conflict.day-book-and-gospel", "about": "readings",
   "ref": "docs/sources/unresolved-conflicts.md#9-what-զաւուր-գիրքն-covers", "lines": [],
   "text": "«Եւ ապա զաւուր գիրքն կարդա» says \"the day's Book\". It is read as all the day's own readings (on a weekday its Book and Gospel, on a Sunday its three), as the Presentation of the Virgin's canon names them, «Սաղմոս, գիրք եւ աւետարան» (p543.040-041), and as Etchmiadzin prints wherever it gives the rubric."}]
```

**5. A misprint corrected: 2026-05-10, the Sixth Sunday of Eastertide.** The dismissal's
Gospel (p494.028) is printed «Մարկ. Ը. 27 … վ. Թ. 13» (p494.029–030). Its words close
Armenian 9:12, so 9.12 is served. This day also shows two things that are not corrections:
- the Andastan's reading, printed Matthew 27.36-50 and served on its 1895 base 27.35-50, is
  the alignment, which `citation` and `printed` already show;
- that reading's part rests on IR-15.

```json
"Source": "validated-table",
"ReadingsRefs": [
  "… indexes 0 to 5 have \"correction\": null …",
  {"citation": "Mark 8.27-9.12", "printed": "Mark 8.27-9.12", "…": "…",
   "correction": {"how": "misprint", "status": "printed", "as_printed": "Mark 8.27-9.13",
                  "lines": ["p494.029-030"],
                  "ref": "docs/verification/tonatsooyts-errata.md#11-margin-number-slips"}}],
"Services": [{"id": "evening", "items": [
  {"type": "reading", "index": 4, "part": null, "basis": "rubric", "status": "printed",
   "rules": [], "lines": ["p494.017", "p494.016", "p494.004"]},
  {"type": "reading", "index": 5, "part": {"id": "blessing_of_the_fields", "…": "…"},
   "basis": "rubric", "status": "inferred", "rules": ["IR-15"],
   "lines": ["p494.022", "p494.016", "p494.023", "p494.004"]},
  {"type": "reading", "index": 6, "part": {"id": "dismissal", "…": "…"}, "basis": "rubric",
   "status": "printed", "rules": [],
   "lines": ["p494.029-030", "p494.016", "p494.028", "p494.004"]}]}],
"Basis": [
  {"kind": "rule", "rule": "IR-15", "case": "IR-15.andastan-bounds", "status": "inferred",
   "about": "services", "lines": ["p487.033-035", "p487.072-077"],
   "text": "The print names the Blessing of the Fields only at its end, «տեառնագրեսցեն զանդաստանն». Its readings are taken to be those after the last psalm before that rubric, and those before the psalm the procession's. Not printed: inferred rule IR-15."},
  {"kind": "rule", "rule": "IR-29", "case": "IR-29.myrrhbearers-by-tone", "…": "…"},
  {"kind": "rule", "rule": "IR-32", "case": "IR-32.morning-gospel", "…": "…",
   "omitted": ["Matthew 15.21-28"]}]
```

The Sunday's morning office also reads the Myrrhbearers' Gospel (IR-29), and the
Տօնացոյց's morning Gospel takes the Healing Gospel's place (IR-32), as on day 1.

## 5. Build, in brief

- **`reading-services.tsv`**: move the IR ids its `note` names into a `rules` column, and
  in the same change rename its `rule` column, which holds the served basis, to `basis`, as
  `office-gospels.tsv` and `non-scripture-readings.tsv` name it (decided, 2026-12-28). Its
  projection, `reading_services.json`, gains each row's `lines` (with the `day` heading) and
  `rules`, so `Services` items are filled where they are built today. IR-1's laydown rows
  already say so in `basis` (`not printed: inferred rule IR-1`, 9 rows, held by
  `test_second_volume_cycles`). The build reads that prefix and adds no column.
- **`non-scripture-readings.tsv`**: its `lines` column is served on its items.
- **`office-gospels.tsv`** (#168): its `basis` and `rules` columns, with `lines` built from
  `text_lines` and the slot's rubric or heading (section 2). The Healing rows' `rules` cell,
  IR-32, is served as the day's `Basis` entry where IR-32 withholds the Gospel, never on the
  item. IR-31 is added on Pentecost only, by date, not from the row's cell (section 2).
- **Psalms**: an item's `rules` from its row (IR-28's is `inferred`) and IR-9's weekday
  psalm; a psalm's `correction` from `psalm-cues.tsv` (the `RENUMBERED` cues P1–P12 of
  `dev/print_pass/psalms.py`).
- **Corrections**: `as_printed` and `how: misprint` come from `print-citations.tsv` (and,
  for psalms, `psalm-cues.tsv`), `how: decided` from `print-serve.tsv` (`decided`), and
  `how: calendar-misprint` from #161's see register. Key them on the printed citation and
  the day's ids, as `print_citations.json` is keyed. Each correction's `status` is stated
  with its decision in `dev/print_pass` and written to the registers.
- **Second Volume rows** that no register holds yet, such as December 9's (p590.026-027 in
  2026's type, p573.003-004 in 2027's), go into a register before a `Basis` entry cites them.
- **Rules that select readings** are named by one post-pass, `engine._serve_basis`
  (decided 2026-12-29, as built):
  - a rule applied where an item is built (the registers' `rules`) names its case on the
    item, and the day's entry is that rule's only case;
  - every other case is found by a predicate over the date, the `ObservanceIds`, the
    Second Volume row and the response so far (`engine._BASIS_FINDERS`): the rules that
    change no reading the engine serves (IR-2, IR-12, IR-18, IR-22, IR-25's tiers, IR-27,
    and IR-34 in 1924-2532), the days a tier or `_serve_joined_days` serves by a rule (IR-1,
    IR-3 to IR-5, IR-7, IR-10, IR-11, IR-23, IR-24, and IR-34's past 2532), and the
    conflicts. `_TierResult` is not changed;
  - `tests/test_basis.py` holds each found case to its register `days` (IR-12 356, IR-18
    521, IR-22 2,433), holds that it is served on its finder's days only, and that every
    day whose `Note` names a rule has that rule's entry.
  - The tier ladder does not move.
- **Tests**, beyond those in section 3:
  - every item has `lines` or a rule;
  - `status` follows from `rules` and `correction`, in the order of section 2;
  - one case per rule per day;
  - every day with `Confidence: "inferred-rule"` has a `rule` entry for the IR its `Note`
    names;
  - the unlabelled-rule days of section 1 go to 0 and are ratcheted;
  - with `Basis` and the new keys removed, every response equals a sweep of `main` recorded
    before the #81 build, 1924–2532;
  - the reserved-names test allows `lines` on items, in `correction` and in `Basis`, `rule`
    only in `Basis`, and `rules` on items (section 3);
  - every entry with `printed` (`ReadingsRefs`, `Psalms`, `OfficeGospels`) has `correction`;
  - a served Healing Gospel is `printed` with `rules: []`, and every Sunday where IR-32
    withholds it has an IR-32 entry naming it in `omitted`.
- **README.** Its `Basis` section says plainly what readers will confuse: the day's `Basis`
  and an item's `basis` (its service); `Basis[].observances` and the day's `Observances`;
  `Source` (the mechanism) and an entry's `source` (the book, #168); and `kind`'s four
  meanings (`Basis[].kind`, `ReadingsRefs[].kind`, `Psalms[].kind`,
  `OfficeGospels[].kind`).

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
5. **`Source` under `see`, and the see's provenance** (#161 §9, items 13 and 14,
   2026-12-27):
   - on a day whose readings the see changed, `Source: "oratsoyts"` with a `Note` naming
     the edition and page;
   - the `See` echo, `basis: "calendar"`, `lines` with source-prefixed ids, and the `Basis`
     entry with `changes`.

### Decided on this design (maintainer, 2026-12-27)

The alternatives are kept for the record.

6. **Placement.** Items carry `status`, `rules` and `lines`, `ReadingsRefs[i]` carries
   `correction` (as does every entry with `printed`, decision 28), and day facts go in
   `Basis`. Alternative: everything in
   `Basis`, pointing at items.
7. **`rules`, a list, in place of the reserved `rule`.** One item can rest on
   two rules (IR-13 and IR-15 on 17,661 items, 14,616 readings and 3,045 psalms).
   Alternative: one rule per item.
8. **Item `status` values**: `printed`, `inferred`, `provisional`, `calendar`. `inferred`
   means some facet rests on a rule, and `Basis[].about` says which.
   Alternative: a status per facet.
9. **Status when several apply**: `calendar`, then `provisional`, then `inferred`, then
   `printed`. Alternative: list every status.
10. **Every item type carries the keys** (`reading`, `non_scripture_reading`, `psalm`, and
    #168's `office_gospel`). Alternative: readings only.
11. **Item `lines` include the day's printed heading and its Second Volume row**, so they say
    why the reading is read today. The row is on its own canons' items only, so another
    proper sharing the day keeps its own lines (#186). Alternative: only the reading's line and
    rubrics.
12. **A correction states its own `status`.** `printed` where the print's words settle the
    number. `inferred` where the Ճաշոց settles it (Exodus 15.22-27, 1 Corinthians 1.1-9),
    and then the item is `inferred` too. Alternative: every correction `printed`. The Holy
    Forefathers' 1 Samuel, first counted here as an inferred misprint, is IR-21's excerpts
    and carries no correction (maintainer, 2026-12-29).
13. **`Basis` keys are stated per `kind`.** A calendar entry keeps #161's `status` values,
    since #161 is decided, and the other kinds use `printed`/`inferred`/`provisional`.
    Alternative: rename one of the two `status` keys.
14. **`about` uses #161's `changes` words** (`readings`, `services`, `fast`, `observances`)
    plus `citation`. Alternative: a vocabulary of its own.
15. **`Basis[].lines` are built per day**: the case's lines plus the day's own, such as the
    Second Volume row. Alternative: fixed per case, with cases split by
    weekday.
16. **Printed tiers of a rule are `print` entries** with `ref` to the rule (IR-25 tier 1,
    IR-12's exception). IR-25's goes only on a feast of the Lord or of the Mother of God
    inside a fast. The same canon rubric on a Sunday (September 8, December 9) is a `print`
    entry too, `print.canon-keeps-day-sunday`, with `ref` null, since IR-12 is a fast
    weekday's (maintainer, 2026-12-29). IR-25's tier 4, the weekly fast a Barekendan keeps,
    is a `rule` entry, `IR-25.barekendan-keeps-fast` (171 days; maintainer, 2026-12-29). Alternatives: `kind: "rule"` with `status: "printed"`;
    an entry on every fast day; or listing only inferred cases.
17. **`conflict` entries** cite `unresolved-conflicts.md` on days it covers, whether its
    question is open or decided against some sources (as `unresolved-conflicts.md` §7,
    December 9 on a Wednesday). Alternative: open
    questions only, as `kind: "open"`.
18. **`Basis` order**: `print`, `rule` by number, `conflict`, `calendar`.
    Alternative: the order the engine applies them in.
19. **A thin install serves `Basis: null`** (and `null` item keys), so `[]` always means
    "print alone". Alternative: `[]`.
20. **Explanations** live in `docs/sources/basis-cases.tsv`, with a `days` count per case,
    projected to `basis_cases.json` and tied to `inferred-rules.md` by tests that parse no
    prose. Alternative: parse the markdown register.
21. **Armenian text** is reviewed by hand. Where an `hy` cell is empty, the `en` text is
    served with `text_language: "en"`. Alternative: `null`. 3.1.0 ships every `hy` cell
    empty (maintainer, 2026-12-29).
22. **`Note` is frozen at its 3.0.0 text**, except under `see`, where #161 item 13 names the
    edition and page. New prose goes only into `Basis`.
23. **`Confidence` under `see`**: absent on a day whose readings the see changed, since the
    tier that set it did not serve the list. Alternative: keep the default
    day's `Confidence`.
24. **Outside agreement** (#81 goal 4) is limited to `conflict` entries and `see` in 3.1.0.
    Per-day agreement with the site and the calendars waits. Alternative: an
    `outside` entry on every day we can compare.
25. **IR-0 and IR-6** have no `Basis` case, since no served day rests on them. One sentence
    in the README's `Basis` section says why they never appear. Alternative:
    mention them nowhere.

### Decided (maintainer, 2026-12-28)

26. **The Healing Gospel's status** follows its own presence: a served Healing Gospel is
    `printed` (`basis: "rubric"`, `rules: []`), and IR-32 appears only as a day-level `rule`
    entry where it removes the Gospel. IR-29 to IR-31 make the Myrrhbearers' item
    `inferred` (section 2).
27. **An `office_gospel` item's `lines`:** the entry's `text_lines` (the passage as
    printed), then the Ժամագիրք rubric or heading line that sets the slot. The Ժամագիրք's
    ids come from the research OCR and may move by a line or two (section 2).
28. **`correction` on every entry that carries `printed`** (`ReadingsRefs[i]`, `Psalms[i]`,
    `OfficeGospels[i]`): always present, `null` where there is none. A psalm's `as_printed`
    comes from `psalm-cues.tsv`. P1–P12 are `misprint` corrections; IR-28's number is a rule
    case, not a correction (section 2).
29. **A see's calendar misprint** is `correction: {how: "calendar-misprint", status:
    "printed", as_printed, lines: ["E2015:p…"], ref}` on the reading, with the class in the
    calendar `Basis` entry's `classes` (#161 decision 19).
30. **`reading-services.tsv`'s `rule` column is renamed `basis`** in the same change that
    adds `rules` (section 5), as a build step of #81.

#161's decision 18 (psalm items under `see` keep their places; the drop rule applies to
readings only) is the same day's, and changes nothing here.
