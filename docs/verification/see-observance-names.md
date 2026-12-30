# A see's observance names: the heading-to-id register (draft for review)

Under `see`, names change only where the calendar's observance differs in substance, compared
through our ids ([`traditions-design.md`](../sources/traditions-design.md) section 3,
"Observance names", and decision 2). 3.1.0 changes no names, because no reviewed register from
the calendars' wording to our ids existed ("As built" item 7). This is that register, drafted
for the maintainer's review: [`see-observance-names.tsv`](see-observance-names.tsv), written by
`dev/see_observance_names.py`, with its review rows grouped for deciding in
[`see-observance-names-review.md`](see-observance-names-review.md). **Nothing is served from it.** A later PR serves from the
reviewed register (section 5 below).

It covers the fourteen Etchmiadzin editions held (2013–2016, 2017 and 2018, which print no
readings but name every day, 2019, 2020, 2022–2027): 5,113 days.

## 1. Method

**A day's components.** The day's heading, from its date line to its first rubric, split at
its colons: «Ե օր Ս. Ծննդեան պահոց: Սրբոցն Բարսղի հայրապետին …: Օրհ. …» gives two
components. The heading ends at an office's abbreviation (with or without its period: «Օրհ.»,
«Օրհ գձ.»), a hymn's tone («աձ.»), or a cue word («Ի տեղի», «Աւտրն.», «Երգ», «Յերեկոյին» …),
whether the text prints it letter-spaced or not. A position label that runs on into a feast
(«Ե կիր. Տօն Երեւման Ս. Խաչի») is two components. The 2013 text gives «եւ» as « — »
(ArmSCII-8's ligature), read as «եւ». Page furniture (a running head or a picture's caption
opening with a month) is left out.

**The notes after the rubrics.** Etchmiadzin names some observances after the day's rubrics
rather than in its heading, and these are components too, their rows' notes saying "after the
rubrics":

- the Remembrance of the Dead, in capitals after the Liturgy («ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ», 70 days);
- a Barekendan, last in the day («Բարեկենդան Յիսնակաց պահոց»; its rubric «…, բայց տօնք
  լինին» is not kept);
- a part that opens as a day's observance does: «Տօն …», «Յիշատակ …», «Ոգեկոչումն …», an
  ordinal anniversary («Քսաներեքերորդ տարեդարձ օծման …»), or the Genocide's anniversary as
  2013–2015 print it («98-րդ տարելից Մեծի Եղեռնի …»). A running head glued to its start
  («ՄԱ ՅԻՍ») is dropped, and it is cut where a symbol (the moon's phase), the evening's cue,
  an office's abbreviation or a reading's citation follows without a colon. Only the last
  two fire in these editions, cutting the Catholicos's birthdays in 2026 and 2027; the first
  two are a defensive guard.

Swept over the fourteen editions, these are:

- the Remembrance of the Dead on Vartanants Thursday («Յիշատակ մեռելոց եւ տօն ազգային», 14
  days);
- the Genocide's anniversary on April 24, 2013–2015 («98-րդ / 99-րդ / 100րդ տարելից Մեծի
  Եղեռնի բիւրաւոր նահատակացն մերոց …», 3; the later editions name the martyrs in the heading);
- the national, civil and local days:
  - «Տօն ազգային» (Ascension, the Holy Translators; 28 days, 42 with the Vartanants note);
  - «Տօն ազգային եւ եկեղեցական` ի յիշատակ գիւտի նշանագրացն …» (the October Translators, 14);
  - the Catholicos's name day («Տօն անուանակոչութեան Նորին Վեհափառութեան …», on Vartanants
    Thursday, 14, in three wordings);
  - the anniversary of his consecration («… տարեդարձ օծման …», one November Sunday a year,
    14, one row each since the ordinal changes);
  - his birthday (2026-08-19, 2027-08-22);
  - the transfer and the re-establishment of the Holy See at Etchmiadzin in 1441 (Ascension;
    8 days to 2020, then 6);
  - the soldiers of the Great Patriotic and Second World Wars and of Artsakh (May 9; 13, in
    two wordings);
  - Sardarapat (May 22, 14);
  - the proclamation of the Republic of 1918 («Ոգեկոչումն հռչակման Հայաստանի Հանրապետութեան
    1918 թ», May 28, 14);
  - Independence (September 21, 14).

A note that names no catalog observance is `none` with "suggest: decided, no id": the
maintainer decides (section 3). The Genocide's anniversary is proposed as
`remembrance_of_the_armenian_genocide`: no catalog form is near its words, but it shares
«բիւրաւոր նահատակացն» with the id's `source_hy` («Յիշատակ Հայոց ցեղասպանութեան (1915)
բիւրաւոր նահատակացն»), and the drafter proposes it by name (`NOTE_PROPOSALS`).

What follows the rubrics is otherwise not read, deliberately:

- the day's services and cues («Զկնի Սրբոյ Պատարագի կատարի …», «Կատարի հոգեհանգիստ …»);
- the moon's phases;
- local church festivals («Եկեղեցական հանդէս ի վանս …», «Հանդէս ի Ս. Էջմիածին»);
- the pictures' captions, such as the anniversaries of past Catholicoi or of foundations
  («… տարելից», «… ամեակ»).

None of these is an observance of the day.

**The fold.** Case folded, «և» as «եւ», a Latin «O» set for «Օ» (2013's «ՏOՆ») as «Օ», and only
letters kept: spaces (the extracted text breaks a word wherever the print wraps a line,
«Յովհան նու»), punctuation and digits do not count. It is the Armenian counterpart of
`dev/hy_discrepancy.normalized` (space and case), with punctuation. The folds of
`dev/observance_names.py` are the English position and eve strippers; the Armenian forms need
none, since positions are marked instead (below).

**The catalog's forms.** Every Armenian form `dev/observance_name_review.tsv` gives an id: each
row's `approved_hy` and `source_hy`, and, for a joined row, each half of its `approved_hy`
beside its `component_ids` and the whole `source_hy` for the halves together. A `source_hy`
the engine declines (`dev/observance_ids._DECLINED_SOURCE_HY`: «Կաղանդ. տարեմուտ», the civil
New Year, which is the Pomegranates' row's) is not a form; a component that reaches it is
`none` and says so. An id-less row's form is named in the note where a component reaches it.

**Resolution**, in order, one row per distinct component (by its fold):

| `match` | How | `check` |
|---|---|---|
| `exact` | a catalog form, as printed (in one of the component's printed variants) | `auto` |
| `fold` | a catalog form under the fold | `auto` |
| `position` | a position label: an Armenian numeral, then «օր» or «կիր.»/«կիւրակէ» («Գ օր Ս. Ծննդեան պահոց», «Ա կիր. զկնի Ս. Ծննդեան»); `id` filled where it resolves exactly or under the fold, for reference | `auto` |
| `fast` | a fast word: «Պահք», «Սկիզբն պահոց» | `auto` |
| `proposed` | a near form, from five proposals tried in turn: a catalog form that begins with the component; the folds' `difflib` ratio (at least 0.80); the catalog form whose words the component holds, in any order and with a letter changed (at least 0.90 of its letters); the component split at its commas and «եւ» into two to four catalog names; the longest catalog form the component begins with, where fewer letters are left over than the form has. Where the ratio and the words disagree, `id` is empty and `note` names both | `review` |
| `none` | nothing near enough: a candidate new observance (decision 12), or a component that names none | `review` |

No register row comes from the split proposal: in these editions a component that a split
would resolve is reached by an earlier proposal first. The last proposal resolves one row,
the Vartanants note («Յիշատակ մեռելոց» and twelve letters more).

A row the maintainer sets to `decided` keeps its `id`, `match` and `note` on a redraft
(`--draft` / `--check-draft`, as the other registers); a decided row with an empty `id` is a
component that names no served observance. `--decide-kind KIND` decides a whole kind of review
row as proposed (section 3).

**The comparison** (`--counts`). For each day, the commemorated (`is_comm`) ids its components
resolve to through the register, against the default's `Observances` (no `see`). A `decided`
row resolves to its `id` whatever its `match`; otherwise `exact` and `fold` resolve, and
`position` and `fast` are skipped. Position ids (`engine._POSITION_IDS`, 197 ids) are left out
on both sides, the nine of them marked `is_comm` included (the named Lenten Sundays, Mijink,
Green, Red and Second Palm Sunday): they follow the readings (design section 3, step 2). The two
observances the engine dates by the year they were instituted (the Pomegranates and the
Genocide martyrs, both from 2015: `engine._FIXED_DATE_OBSERVANCES`,
`_GENOCIDE_REMEMBRANCE_FIRST_YEAR`) are counted apart in the years before that, where the
engine's first-year rule governs them (design section 7); from it on they are compared like any
other. A day differs by an id the see adds, an id it drops, or a component left unresolved (a
day with one is not counted as dropping anything). It is counted twice: as drafted, and with
the proposals taken (a proposal's id, and no id where a row suggests none).

## 2. Counts

**The register**: 446 distinct components over 6,123 component-days (`--counts` prints these
tables from the register; `tests/test_see_observance_names.py` holds that this doc shows them).

| match | check | rows | days |
|---|---|---:|---:|
| exact | auto | 42 | 576 |
| fold | auto | 64 | 794 |
| proposed | review | 107 | 1,062 |
| none | review | 31 | 168 |
| position | auto | 200 | 2,422 |
| fast | auto | 2 | 1,101 |

Nine rows name several canons (`a — b`): four `auto` (three under the fold, one exact) and five
proposed.

**The days** (14 editions, 5,113 days):

| | As drafted (`exact`, `fold`, `decided`) | Proposals taken |
|---|---:|---:|
| Same set as the default | 3,963 | 5,053 |
| Differ | 1,150 | 60 |
| an id added | 2 | 17 |
| an id dropped | 4 | 5 |
| a component unresolved | 1,146 | 41 |
| Dated observance, before its first year | 0 | 2 |

As drafted, almost every difference is a component awaiting review (76 to 83 days an edition).
With the proposals taken, 60 days differ:

- **The Remembrance of the Dead on Vartanants Thursday** (14 of the 17 days with an id added,
  one in every edition). Etchmiadzin names «Յիշատակ մեռելոց եւ տօն ազգային» after the day's rubrics;
  the engine serves only `vartan_the_general`. So **Etchmiadzin names one commemoration the
  default leaves out**, if the maintainer decides the note as `remembrance_of_the_dead`.
- **The joined Saturday of December 5** (2015, 2020, 2026; added and dropped, three days): the
  calendar's «Սրբոյն Նիկողայոսի եւ Գրիգորի Սքանչելագործ հայրապետացն, …» resolves to
  `gregory_and_nicholas_wonderworkers`, a catalog row naming both saints, where on December 5
  the engine serves `nicholas_wonderworker_the_bishop` and `gregory_the_wonderworker`. The same
  saints under two catalog shapes, not another observance. A register keyed by text cannot
  settle it: 2020-12-05 prints the words of 2023-11-25, where the engine serves
  `gregory_and_nicholas_wonderworkers` and the calendar agrees. So either the serving PR treats
  that id as the same as the two (a stated equivalence, not in the catalog today), or the
  engine's December 5 packing is a question of its own.
- **The Pomegranates, which no edition names** (two days dropped, from their first year):
  2017-01-01 (a Sunday, «Զ կիր. Յիսնակի» only) and 2018-01-01 (a Monday, «Գ օր Ս. Ծննդեան
  պահոց» only).
- **The Genocide martyrs** agree on every April 24. 2015's heading is only «Ի օր Յինանց»
  (the edition was printed before the canonization, `oratsoyts.md` §8.8), but after the
  rubrics it names «100րդ տարելից Մեծի Եղեռնի …», proposed as the id. The later editions name
  the martyrs in the heading.
- **41 days unresolved**: «Կաղանդ, Տարեմուտ» (12 days; the declined form, below),
  «Տօն գիւտի տփոյ Սրբուհւոյ Աստուածածնի» (14, the proposals disagree), «Սկիզբն Յարութեան
  Կիւրակէից» (14) and Etchmiadzin 2018-06-03's caption fragment (1). If «Կաղանդ, Տարեմուտ» is
  decided with no id, its ten days from 2015 on become days the see drops the Pomegranates.
- The national, civil and local notes change no day once decided with no id, as suggested.
- **Two days are counted apart as dated**: 2013-04-24 and 2014-04-24, whose anniversary
  notes («98-րդ», «99-րդ …») name the Genocide martyrs before the engine serves them (2015).
  The engine's first-year rule governs them. 2013-01-01 and 2014-01-01 print «Կաղանդ,
  Տարեմուտ», which is no longer read as the Pomegranates.

## 3. The review queue

138 rows (107 `proposed`, 31 `none`), 1,230 component-days, proposing 90 ids (split on
« — »). [`see-observance-names-review.md`](see-observance-names-review.md) lists them by kind
and then by the id proposed, each beside the id's `approved_hy` and `approved_en`, so one
decision covers every variant; `python dev/see_observance_names.py --decide-kind KIND` marks a
whole kind decided as proposed, for the maintainer to run after a look. It refuses `noid`,
whose rows propose nothing: those are decided one by one in the register.

| kind | | rows | days |
|---|---|---:|---:|
| `near95` | near 0.95 or more, with the words agreeing or silent | 73 | 691 |
| `near80` | near 0.80 to 0.94 | 27 | 310 |
| `begins` | a catalog form begins with it | 3 | 29 |
| `reordered` | the catalog form's words, reordered | 1 | 1 |
| `noid` | no id: ambiguous, id-less or declined | 4 | 41 |
| `notes` | after the rubrics: the new notes | 30 | 158 |

The `near95` kind differs from a catalog form by an ending, a comma or a joined word («Սրբոյն
Անտօնի ճգնաւորին» → `hermit_st_anton`, ratio 0.95, its words 1.00), and is the natural first
batch to decide. 20 proposals name a runner-up in `note` (`also …`): mostly a joined row
beside one of its halves, where the component's own extent decides.

Representative rows:

| Component (days) | Proposed | Note |
|---|---|---|
| «Աւետումն Ս. Աստուածածնի» (14) | `annunciation_to_the_virgin` | ratio 0.83: the catalog's form has «սրբուհւոյ» |
| «Կրկնազատիկ (Նոր Կիւրակէ)» (14) | `octave_of_easter_new` | ratio 0.83 |
| «ՏԵԱՌՆԸՆԴԱՌԱՋ» (14) | `presentation_of_our_lord` | the catalog's form begins with it; the day's next component, «Տօն քառասնօրեայ գալստեանն Քրիստոսի ի Տաճարն», is proposed for the same id (ratio 0.86) |
| «Սրբոց թարգմանչաց վարդապետացն մերոց` Մեսրովբայ, Եղիշէի …» (14) | `translators_mesrop_yeghishe_moses` | the catalog's form begins with it; the national note after the rubrics, «Տօն ազգային եւ եկեղեցական …», is a row of its own |
| «Սրբոցն Յակովբայ եւ Շմաւօնի առաքելոցն» (2023-09-02) | `apostles_james_and_simon` | the same words in another order |
| «Սրբոցն Կիրակոսի եւ մօրն Յուղիտայի, եւ սրբոյն Վահանայ Գողթնացւոյն եւ սրբոց վկայիցն …» (2) | `cyricus_and_his_mother — vahan_of_goghtn — gordius_polyeuctus_and_grigoris` | ratio 0.98; two other joined rows as runners-up |
| «Բարեկենդան Յիսնակաց պահոց» (13) | `eve_of_fast_of_advent` | ratio 0.91; the Nisibis and Elijah eves as runners-up |
| «Յիշատակ մեռելոց եւ տօն ազգային» (14) | `remembrance_of_the_dead` | after the rubrics on Vartanants Thursday; it begins with the catalog's form |
| «98-րդ տարելից Մեծի Եղեռնի բիւրաւոր նահատակացն մերոց …» (3) | `remembrance_of_the_armenian_genocide` | after the rubrics, April 24, 2013–2015; proposed by name (section 1) |
| «Տօն Անկախութեան» (14) and 27 other national, civil or local notes | none | after the rubrics; suggest: decided, no id |
| «Տօն գիւտի տփոյ Սրբուհւոյ Աստուածածնի» (14) | none | the ratio says `discovery_of_the_belt` (0.94), its words `feast_of_the_discovery_of_st_mary_box`: the box (տուփ), not the belt (գօտի), so the ratio alone would be wrong here |
| «Սկիզբն Յարութեան Կիւրակէից» (14) | none | the first Sunday after Pentecost: "the beginning of the Resurrection Sundays", a note rather than an observance; probably `decided` with no id |
| «Կաղանդ, Տարեմուտ» (12) | none | the catalog's `source_hy` for the Pomegranates («Կաղանդ. տարեմուտ», sacredtradition.am's Armenian for the day), which the engine declines: the words are the civil New Year's. Etchmiadzin prints them in 2013 and 2014 too, before the engine serves the Pomegranates (2015), and never prints the Pomegranates. Whether they name the Pomegranates is the maintainer's call |
| «Տօն Կաթուղիկէ Ս. Էջ Մայրավանք, 1805 թ. միածնի» (2018-06-03) | none | a picture's caption read into the heading; the feast of Holy Etchmiadzin (`feast_of_holy_etchmiadzin`, proposed in the other editions), left for the decision |

## 4. The Remembrance of the Dead on the second days

Recorded for the maintainer; nothing served changes. The engine serves
`remembrance_of_the_dead` (from sacredtradition.am) on five second days: the Nativity's
(January 7), Easter Monday, and the Mondays after the Transfiguration, the Assumption and the
Exaltation. The Տօնացոյց names it only on Easter Monday («Երկուշաբաթի մեռելոց է»,
p484.083; its other «մեռելոց» are «՚ի մեռելոց», "from the dead"). The calendars name it on
all five, in every edition read:

| Day | Etchmiadzin 2013–2020, 2022–2027 (14) | Antelias 2020–2026 (7) | Constantinople 2021 | Տօնացանկ 2020 | Engine | Տօնացոյց |
|---|---|---|---|---|---|---|
| Nativity, second day (Jan 7) | named, after the readings | named, heading | named, heading | named, heading | served | not named |
| Easter Monday | named, after the readings | named, heading | named, heading | named, heading | served | p484.083 |
| Monday after the Transfiguration | named, after the readings | named, heading | named, heading | named, heading | served | not named |
| Monday after the Assumption | named, after the readings | named, heading | named, heading | named, heading | served | not named |
| Monday after the Exaltation | named, after the readings | named, heading | named, heading | named, heading | served | not named |

Where each prints it:

- **Etchmiadzin** never prints it in the heading. It comes after the readings: a bold centred
  note «Զկնի Սրբոյ Պատարագի կատարի հոգեհանգիստ վասն համօրէն ննջեցելոց», then a bold centred
  capital line «ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ», before the evening office. Its old-calendar appendix puts
  it in the heading («Բ օր Ս. Ծննդեան: ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ:»).
- **Antelias** prints it in the heading, after the day's name: «Բ. օր Զատկի։ ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ։».
- **Constantinople 2021** prints it in the heading: «Բ. օր Ծննդեան։ Յիշատակ Մեռելոց։». Its
  list of days without weddings names «Հինգ Տաղաւարներու մեռելոցի օրերը».
- **The 2020 Տօնացանկ** prints it in the heading, before the citations: «Բ օր Ս. Զատկի:
  Յիշատակ մեռելոց:».

Not read: Antelias 1967 and Constantinople 1829 and 1836, whose PDFs are images with no text
layer.

**This register's rows agree.** «ՅԻՇԱՏԱԿ ՄԵՌԵԼՈՑ» is one `fold` row resolving to
`remembrance_of_the_dead`: 70 days, the five days in each of the 14 editions, every one
after the rubrics (none in a heading). On all 70 the engine serves the id, so these days
match the default and count as "same" in section 2. Etchmiadzin names the Remembrance on one
more day: Vartanants Thursday, as «Յիշատակ մեռելոց եւ տօն ազգային», in every edition (14
days). The engine names only `vartan_the_general` there. That row is under review, proposed as
`remembrance_of_the_dead` (sections 2 and 3).

## 5. What the serving PR would do

1. Read the reviewed register: rows `exact`, `fold` and `decided` (a `review` row is never
   served).
2. For each held edition and printed day, project the resolved `is_comm` ids into
   `see_overrides.json` beside the readings (design section 7's `observance` rows), only on
   days whose set differs from the default's, positions left out and the dated observances
   left to the engine before their first year.
3. Under `see`, on such a day, add the see's ids and drop the default's it does not keep,
   under our names: `Observances`, `ObservanceIds` and `Liturgical Day` together (design
   section 3, step 3), with `changes` naming `observances` in the calendar `Basis` entry. A day with an
   unresolved component keeps the default's names (decision 12).
4. A projected year reads its type's held edition, as the readings do.

With the register decided as proposed, that is the Remembrance of the Dead added on
Vartanants Thursday, the December 5 day if it is not decided as the engine's two ids, and the
Pomegranates on the January 1 days the calendar does not name them (2017 and 2018, and the
other ten from 2015 on if «Կաղանդ, Տարեմուտ» is decided as no id). Whether a see's silence
drops a dated observance in its own years is the maintainer's call. The Genocide martyrs
agree on every April 24 from 2015 on.

## 6. Limits

- Etchmiadzin only. Antelias and Constantinople set their headings otherwise (ArmSCII-8 text,
  other abbreviations) and are left to the PR that serves them.
- A heading cue the list above does not know would carry a rubric into a component; the
  rows were read for this, and `tests/test_see_observance_names.py` holds that no row
  opens a rubric. After the rubrics only the notes section 1 lists are read; an observance
  printed there in other words would be missed. The fourteen editions were swept for this.
- The register keeps each component's text, which is a name (decision 15 allows names and
  brief quotes); nothing else of a day is kept.

## 7. Reproduce

```bash
D=<the maintainer's resources/oratsoyts/Էջմիածին>
python dev/see_observance_names.py --draft $D          # the register and its review view
python dev/see_observance_names.py --check-draft $D    # exit 1 if a redraft differs
python dev/see_observance_names.py --counts $D         # section 2's and 3's tables
python dev/see_observance_names.py --counts $D --json  # both measurements, with examples
python dev/see_observance_names.py --decide-kind near95  # after a look at the view
ORATSOYTS_ETCHMIADZIN=$D python -m unittest tests.test_see_observance_names
```
