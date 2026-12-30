# A see's observance names: the heading-to-id register (draft for review)

Under `see`, names change only where the calendar's observance differs in substance, compared
through our ids ([`traditions-design.md`](../sources/traditions-design.md) section 3,
"Observance names", and decision 2). 3.1.0 changes no names, because no reviewed register from
the calendars' wording to our ids existed ("As built" item 7). This is that register, drafted
for the maintainer's review: [`see-observance-names.tsv`](see-observance-names.tsv), written by
`dev/see_observance_names.py`. **Nothing is served from it.** A later PR serves from the
reviewed register (section 4 below).

It covers the fourteen Etchmiadzin editions held (2013–2016, 2017 and 2018, which print no
readings but name every day, 2019, 2020, 2022–2027): 5,113 days.

## 1. Method

**A day's components.** The day's heading, from its date line to its first rubric, split at
its colons: «Ե օր Ս. Ծննդեան պահոց: Սրբոցն Բարսղի հայրապետին …: Օրհ. …» gives two
components. The heading ends at an office's abbreviation (with or without its period: «Օրհ.»,
«Օրհ գձ.»), a hymn's tone («աձ.»), or a cue word («Ի տեղի», «Աւտրն.», «Երգ», «Յերեկոյին» …),
whether the text prints it letter-spaced or not. Etchmiadzin also names two observances after
the day's rubrics rather than in its heading, and these are read too: the Remembrance of the
Dead, in capitals after the Liturgy («ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ», 70 days), and a Barekendan, last in the
day («Բարեկենդան Յիսնակաց պահոց»; its rubric «…, բայց տօնք լինին» is not kept). A position
label that runs on into a feast («Ե կիր. Տօն Երեւման Ս. Խաչի») is two components. The 2013
text gives «եւ» as « — » (ArmSCII-8's ligature), read as «եւ». Page furniture (a running head
or a picture's caption opening with a month) is left out.

**The fold.** Case folded, «և» as «եւ», and only letters kept: spaces (the extracted text
breaks a word wherever the print wraps a line, «Յովհան նու»), punctuation and digits do not
count. It is the Armenian counterpart of `dev/hy_discrepancy.normalized` (space and case),
with punctuation. The folds of `dev/observance_names.py` are the English position and eve
strippers; the Armenian forms need none, since positions are marked instead (below).

**The catalog's forms.** Every Armenian form `dev/observance_name_review.tsv` gives an id: each
row's `approved_hy` and `source_hy`, and, for a joined row, each half of its `approved_hy`
beside its `component_ids` and the whole `source_hy` for the halves together. An id-less row's
form is named in the note where a component reaches it.

**Resolution**, in order, one row per distinct component (by its fold):

| `match` | How | `check` |
|---|---|---|
| `exact` | a catalog form, as printed (in one of the component's printed variants) | `auto` |
| `fold` | a catalog form under the fold | `auto` |
| `position` | a position label: an Armenian numeral, then «օր» or «կիր.»/«կիւրակէ» («Գ օր Ս. Ծննդեան պահոց», «Ա կիր. զկնի Ս. Ծննդեան»); `id` filled where it resolves exactly or under the fold, for reference | `auto` |
| `fast` | a fast word: «Պահք», «Սկիզբն պահոց» | `auto` |
| `proposed` | a near form, from four proposals: a catalog form that begins with the component; the folds' `difflib` ratio (at least 0.80); the catalog form whose words the component holds, in any order and with a letter changed (at least 0.90 of its letters); the component split at its commas and «եւ» into two to four catalog names. Where the ratio and the words disagree, `id` is empty and `note` names both | `review` |
| `none` | nothing near enough: a candidate new observance (decision 12), or a component that names none | `review` |

A row the maintainer sets to `decided` keeps its `id`, `match` and `note` on a redraft
(`--draft` / `--check-draft`, as the other registers); a decided row with an empty `id` is a
component that names no served observance.

**The comparison** (`--counts`). For each day, the commemorated (`is_comm`) ids its components
resolve to through the register (`exact`, `fold`, `decided`), against the default's
`Observances` (no `see`). Position ids (`engine._POSITION_IDS`, 197 ids) are left out on both
sides, the nine of them marked `is_comm` included (the named Lenten Sundays, Mijink, Green,
Red and Second Palm Sunday): they follow the readings (section 3, step 2). The two observances
the engine dates by the year they were instituted (the Pomegranates, the Genocide martyrs) are
counted apart, since the engine's first-year rule governs them (section 7). A day differs by
an id the see adds, an id it drops, or a component left unresolved (a day with one is not
counted as dropping anything).

## 2. Counts

**The register**: 417 distinct components over 5,965 component-days.

| `match` | Rows | Days |
|---|---:|---:|
| `exact` | 42 | 576 |
| `fold` | 65 | 806 |
| `proposed` | 106 | 1,045 |
| `none` | 2 | 15 |
| `position` | 200 | 2,422 |
| `fast` | 2 | 1,101 |
| **All** | **417** | **5,965** |

Nine rows name several canons (`a — b`): two exact or under the fold, the rest proposed.

**The days** (14 editions, 5,113 days):

| | As drafted (`exact`, `fold`) | Every proposal with an id taken as drafted |
|---|---:|---:|
| Same set as the default | 4,070 | 5,081 |
| Differ | 1,043 | 32 |
| an id added | 2 | 3 |
| an id dropped | 2 | 3 |
| a component unresolved | 1,041 | 29 |
| Dated observance, left to the engine | 5 | 5 |

So as drafted, almost every difference is a component awaiting review (72 to 78 days an
edition). If the proposals are right as they stand, **no edition names a commemoration the
default leaves out, or leaves one out, in substance**. What remains:

- **The joined Saturday of December 5** (2015, 2020, 2026; the "added" and "dropped"
  rows, one day each): the calendar's «Սրբոյն Նիկողայոսի եւ Գրիգորի Սքանչելագործ
  հայրապետացն, …» resolves to `gregory_and_nicholas_wonderworkers`, a catalog row naming both
  saints, where on December 5 the engine serves `nicholas_wonderworker_the_bishop` and
  `gregory_the_wonderworker`. The same saints under two catalog shapes, not another
  observance. A register keyed by text cannot settle it: 2020-12-05 prints the words of
  2023-11-25, where the engine serves `gregory_and_nicholas_wonderworkers` and the calendar
  agrees. So either the serving PR treats that id as the same as the two (a stated
  equivalence, not in the catalog today), or the engine's December 5 packing is a question
  of its own.
- **29 days unresolved**: «Տօն գիւտի տփոյ Սրբուհւոյ Աստուածածնի» (14 days, the proposals
  disagree, below), «Սկիզբն Յարութեան Կիւրակէից» (14) and Etchmiadzin 2018-06-03 (1).
- **The dated observances** (5 days): 2013-01-01 and 2014-01-01 print «Կաղանդ, Տարեմուտ»,
  which the catalog's `source_hy` for the Pomegranates is, before the engine serves them
  (2015); 2017-01-01 and 2018-01-01 are Sundays whose heading names only the Sunday; 2015-04-24
  was printed before the Genocide martyrs' canonization (`oratsoyts.md` §8.8). The engine's
  first-year rule stands.

## 3. The review queue

108 rows (106 `proposed`, 2 `none`), 1,060 component-days, naming 90 distinct ids:

| Kind | Rows | Days |
|---|---:|---:|
| Ratio at least 0.95, the words agreeing where they reach | 73 | 690 |
| Ratio 0.83 to 0.94 | 28 | 311 |
| A catalog form begins with it | 3 | 29 |
| The same words in another order only | 1 | 1 |
| No id (proposals disagree, or nothing near) | 3 | 29 |

The first kind differs from a catalog form by an ending, a comma or a joined word («Սրբոյն
Անտօնի ճգնաւորին» → `hermit_st_anton`, ratio 0.95, its words 1.00), and is the natural first
batch to decide. 21 proposals name a runner-up in `note` (`also …`): mostly a joined row
beside one of its halves, where the component's own extent decides.

Representative rows:

| Component (days) | Proposed | Note |
|---|---|---|
| «Աւետումն Ս. Աստուածածնի» (14) | `annunciation_to_the_virgin` | ratio 0.83: the catalog's form has «սրբուհւոյ» |
| «Կրկնազատիկ (Նոր Կիւրակէ)» (14) | `octave_of_easter_new` | ratio 0.83 |
| «ՏԵԱՌՆԸՆԴԱՌԱՋ» (14) | `presentation_of_our_lord` | the catalog's form begins with it; the day's next component, «Տօն քառասնօրեայ գալստեանն Քրիստոսի ի Տաճարն», is proposed for the same id (ratio 0.86) |
| «Սրբոց թարգմանչաց վարդապետացն մերոց` Մեսրովբայ, Եղիշէի …» (14) | `translators_mesrop_yeghishe_moses` | the catalog's form begins with it (it goes on past a colon, «Տօն ազգային …») |
| «Սրբոցն Յակովբայ եւ Շմաւօնի առաքելոցն» (2023-09-02) | `apostles_james_and_simon` | the same words in another order |
| «Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի, եւ սրբոյն Վահանայ Գողթնացւոյն եւ սրբոց վկայիցն …» (2) | `cyricus_and_his_mother — vahan_of_goghtn — gordius_polyeuctus_and_grigoris` | ratio 0.98; two other joined rows as runners-up |
| «Բարեկենդան Յիսնակաց պահոց» (13) | `eve_of_fast_of_advent` | ratio 0.91; the Nisibis and Elijah eves as runners-up |
| «Տօն գիւտի տփոյ Սրբուհւոյ Աստուածածնի» (14) | none | the ratio says `discovery_of_the_belt` (0.94), its words `feast_of_the_discovery_of_st_mary_box`: the box (տուփ), not the belt (գօտի), so the ratio alone would be wrong here |
| «Սկիզբն Յարութեան Կիւրակէից» (14) | none | the first Sunday after Pentecost: "the beginning of the Resurrection Sundays", a note rather than an observance; probably `decided` with no id |
| «Տօն Կաթուղիկէ Ս. Էջ Մայրավանք, 1805 թ. միածնի» (2018-06-03) | none | a picture's caption read into the heading; the feast of Holy Etchmiadzin (`feast_of_holy_etchmiadzin`, proposed in the other editions) |

One auto row deserves a look as well, though it resolves under the fold:

- «Կաղանդ, Տարեմուտ» → `blessing_of_the_pomegranates`, through the catalog's `source_hy`
  («Կաղանդ. տարեմուտ», sacredtradition.am's Armenian for the day). The words are the New Year's;
  the engine serves the Pomegranates from 2015 and declines the civil New Year
  (`engine._FIXED_DATE_OBSERVANCES`). Whether the calendar's words name the Pomegranates is the
  maintainer's call; the first-year rule governs either way.

## 4. What the serving PR would do

1. Read the reviewed register: rows `exact`, `fold` and `decided` (a `review` row is never
   served).
2. For each held edition and printed day, project the resolved `is_comm` ids into
   `see_overrides.json` beside the readings (design section 7's `observance` rows), only on
   days whose set differs from the default's, positions left out and the dated observances
   left to the engine.
3. Under `see`, on such a day, add the see's ids and drop the default's it does not keep,
   under our names: `Observances`, `ObservanceIds` and `Liturgical Day` together (section 3,
   step 3), with `changes` naming `observances` in the calendar `Basis` entry. A day with an
   unresolved component keeps the default's names (decision 12).
4. A projected year reads its type's held edition, as the readings do.

With the register as it stands after the proposals are decided, that is the December 5 day if
it is not decided as the engine's two ids, and nothing else in the held years.

## 5. Limits

- Etchmiadzin only. Antelias and Constantinople set their headings otherwise (ArmSCII-8 text,
  other abbreviations) and are left to the PR that serves them.
- A heading cue the list above does not know would carry a rubric into a component; the
  rows were read for this, and `tests/test_see_observance_names.py` holds that no row
  opens a rubric.
- The register keeps each component's text, which is a name (decision 15 allows names and
  brief quotes); nothing else of a day is kept.

## 6. Reproduce

```bash
D=<the maintainer's resources/oratsoyts/Էջմիածին>
python dev/see_observance_names.py --draft $D          # docs/verification/see-observance-names.tsv
python dev/see_observance_names.py --check-draft $D    # exit 1 if the redraft differs
python dev/see_observance_names.py --counts $D         # section 2 (JSON, with examples)
python dev/see_observance_names.py --counts $D --accept-proposed
ORATSOYTS_ETCHMIADZIN=$D python -m unittest tests.test_see_observance_names
```
