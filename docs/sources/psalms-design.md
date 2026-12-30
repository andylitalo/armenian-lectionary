# Serving the psalms (3.1.0, issue #88): design

> **Source / provenance:** Տօնացոյց (*Tōnats'oyts'*, 1915), Volume I, pp. 457–551, quoted
> from the grabar-ocr Phase 11 book-wide text (`book.bookwide.txt`); **p484.023** is page 484,
> line 23 of that text. The Ճաշոց (Jerusalem, 1967) is cited by **Ճաշոց PDF pNNN.LLL**, the
> page and line of its unchecked machine draft. Lines marked "(image)" were read on the page
> image. The Ճաշոց is private: this file names its lines and quotes at most a few words.
> Verse numbers are the 1895 Grabar Bible's (arak29), mapped by the words.
>
> **Status:** 3.1.0 (unreleased) serves what this note describes; it is built in #167 and #169. The
> note records what is served and what was decided, with the reasons. 3.0.0 serves
> `Services` as one ordered list of items per service; 3.1.0 adds items of `type: "psalm"` to
> those lists and a top-level `Psalms` they point into. Counts are for 2001–2027 unless they
> say otherwise; the CHANGELOG gives them for 1924–2532 too.

Issue #88 records what is decided: IR-9 is adopted; psalms are a layer of their own, keyed by
the day and the hour; one list item per sung psalm; a new hour or a Մեսեդի is a new item, not
a new field. The 1915 Տօնացոյց governs; the Ճաշոց only clarifies where the print is silent
or unclear (#88 decision 1).

## The API shape (decided)

3.0.0 serves each `Services` group as `{id, name, hour, items}`. `items` is the service's
items in printed order, each `{type, index, part, basis}`. `type` is `reading`, whose `index`
points into `ReadingsRefs` (and `ReadingsList`), or `non_scripture_reading`, whose `index`
points into the top-level `NonScriptureReadings`. A client skips an item whose `type` it does
not know. 3.1.0 adds `type: "psalm"`, whose `index` points into the top-level `Psalms`,
which 3.0.0 reserved for it beside `rule` and `lines` on an item and the top-level
`Calendar`.

A psalm item's `basis` takes the values a reading's does: `rubric` (a printed rubric, and the
psalms a rubric carries to other days), `office_items` (the morning office's items,
[IR-13](inferred-rules.md#ir-13)), `default` ([IR-14](inferred-rules.md#ir-14)), `reread` (a
rubric that has a service sing another's psalm again) and `inferred` (an inferred rule names
the psalm: [IR-9](inferred-rules.md#ir-9) and [IR-28](inferred-rules.md#ir-28)). In 2001–2027
the 21,070 psalm items are 20,105 `rubric`, 565 `office_items`, 228 `reread`, 145 `inferred`
(118 IR-9, 27 IR-28) and 27 `default`.

### Why one ordered list

- **Order is intrinsic.** The list is the service's sequence. No second key states it, and
  no guard is needed to keep two keys equal.
- **A psalm that ends a service is the last item.** The Lenten Wednesday's Ps 50 after the
  readings needs no special case.
- **Kinds interleave freely.** On Easter+28 the print gives Ps 96, then the Letter of St.
  Cyril, then Galatians 6.14 (p492.039–042), and the morning's items are just those three in
  that order.

**Why the shape is 3.0.0's:** reshaping `Services` after 3.0.0 would change what a 3.0.0
client reads, a 4.0.0 change. So 3.0.0 serves the ordered list and reserves `Psalms`, and
3.1.0 only adds a `type`.

**Set aside:**

- **A**, a top-level `Psalms` with an `order` per group beside `readings`. Every client needed
  two ways to walk a service, and its `for` rested on items 3.1.0 does not serve.
- **B**, `psalms` on each reading item. It knew only what comes before a reading, could not
  order a psalm against a non-scripture reading before the same reading (Easter+28), and
  needed one more reserved name.
- **C**, psalms inside `ReadingsList` and `ReadingsRefs`. It broke 3.0.0's promise that those
  lists hold readings only, and bahk's one `Reading` row per `ReadingsRefs` entry.
- **D**, a list per kind on each group, with `order` and a `before` anchor. Three structures
  said one sequence, and guards had to keep them equal. The ordered list is that sequence.

### What `index` points into

**Each item's `index` points into the list its `type` names, and the indexes of different
types are unrelated.** `reading` counts in `ReadingsRefs`, `non_scripture_reading` in
`NonScriptureReadings`, and `psalm` in `Psalms`, each from 0 in the day's printed order. On
Easter+28 (2026-05-03) the morning begins with three items that are all `index: 0`:

- Ps 96, the day's first psalm (`Psalms[0]`);
- the Letter of St. Cyril, its only non-scripture reading (`NonScriptureReadings[0]`);
- Galatians 6.14-18, which is `index: 0` because it is the first entry of `ReadingsRefs`.

A reading read again in another service has the same `index` there, as in 3.0.0, and so does
a psalm a rubric has sung again (`basis: "reread"`). A cue the print gives again is a new
entry: Ps 108 is `Psalms[12]` in Great Friday's night and `Psalms[16]` in its morning.

```python
lists = {"reading": r["ReadingsRefs"], "psalm": r.get("Psalms", []),
         "non_scripture_reading": r["NonScriptureReadings"]}
for s in r["Services"]:
    for it in s["items"]:
        if it["type"] not in lists:
            continue                      # a type this client does not know
        entry = lists[it["type"]][it["index"]]
```

### A client: one tab per service

The model client is the one the maintainer pointed to, catenabible.com/readings. It shows one
tab per service (Vespers, Matins, Divine Liturgy). Each tab lists labelled items in order
(PAULINE EPISTLE, CATHOLIC EPISTLE, ACTS, PSALM, GOSPEL), and each item is a citation.
Psalms are items of their own, often a verse or two, just before the Gospel. Below the
services sit day-level sections: the Synaxarium as expandable commemoration titles, and
Fasting.

In this API:

- The tabs are `Services`, and each tab's list is its `items`.
- An item's label comes from its `type` and its entry: `ReadingsRefs[].kind` and `book` for a
  reading (an epistle's book tells Pauline from Catholic), `Psalms[].kind` (`psalm` or
  `mesedi`) for a psalm, and the entry's `name` for a non-scripture reading.
- The day level is `Observances`, the Յայսմաւուրք's commemorations, and the reserved
  `Calendar`, for fasting.
- The seven non-scripture readings sit inside services, because the print places them there.

We adapt that layout to the Armenian order and do not copy the Coptic one. An Armenian
service puts its psalm where the Տօնացոյց does: usually before the Old Testament or the
Apostle, not before the Gospel (the Alleluia, which 3.1.0 does not serve, stands there).

### The sample days in 3.1.0

| Day | Print | Sung and read, in printed order |
|---|---|---|
| An ordinary Sunday: 2026-10-18, the Sixth Sunday of the Holy Cross | p538.057–066 | Midday: Ps 64:2, Isaiah, Galatians, the Alleluia, Luke |
| Eastertide: 2026-04-19, the Third Sunday of Eastertide | p489.022–059 | Morning: Ps 67:27, Proverbs, Isaiah, 1 Timothy, the Alleluia, Matthew (the Blessing of the Fields), then Luke. Midday: Ps 43, 44 and 45 whole, Acts, Ps 64:2, 1 Peter, the Alleluia, John. Evening: Matthew, the Մեսեդի 79:18, a hymn, Mark (the dismissal) |
| A Lenten weekday: 2026-02-18, the Wednesday of the first week | p467.016–023 | Midday: the Մեսեդի 37:22, Exodus, Joel, Ps 50 whole |
| Great Friday: 2026-04-03 | p477.013–p479.059 | The night: three psalms before each of its first five Gospels and Ps 117 up to v. 19 before the sixth (p477.013–071). The morning: Ps 108 whole before John, then the Testament (p477.092–p478.030). The Crucifixion: eight psalms said whole, each before its readings. The Burial: the Մեսեդի 68:22, Jeremiah, Isaiah, Ps 21 whole, hymns, Ps 15:10, Wisdom, Zechariah, 1 Peter, the Alleluia, Matthew (p479.031–058) |
| Easter+28: 2026-05-03, the Appearance of the Holy Cross | p492.031–075 | Morning: Ps 96, the Letter of St. Cyril, Galatians, the Alleluia, Matthew (the Blessing of the Fields), then Luke. Midday: Ps 85, 86 and 87 whole, Acts, Ps 64:2, 1 John, the Alleluia, John. Evening: Matthew, then Ps 4:7-8 and John (the Blessing of the Fields), the Մեսեդի 45:9, a hymn, Mark (the dismissal) |

The Eastertide morning's Blessing of the Fields has no service word before it, so its items
are `office_items` (IR-13), and the Blessing's bounds are IR-15's for its psalm as for its
readings. Great Friday has 28 psalm items: the night's 16, the morning's Ps 108, the
Crucifixion's 8 and the Burial's 3. The Alleluia and the hymns are not served in 3.1.0.

The psalm entries, one list per day in the day's printed order. The `cue` is the print's,
from the psalm word on:

| Day | `Psalms` index | `citation` | `printed` | `kind` | `extent` | `cue` |
|---|---:|---|---|---|---|---|
| Sunday | 0 | Psalms 64.2 | Psalms 64.2 | psalm | verse | սաղ. ԿԴ. Քեզ վայել է |
| Eastertide | 0 | Psalms 67.27 | Psalms 67.27 | psalm | verse | սաղ. ԿԷ. Յեկեղեցիս օրհ. փոխ, Յարիցէ աստուած |
| | 1 | Psalms 43.1-27 | Psalms 43.2 | psalm | whole | սաղ. ԽԴ. Աստուած ականջօք. Բղխեաց սիրտ իմ. Աստուած մեր ապաւէն |
| | 2 | Psalms 44.1-18 | Psalms 44.2 | psalm | whole | the same |
| | 3 | Psalms 45.1-12 | Psalms 45.2 | psalm | whole | the same |
| | 4 | Psalms 64.2 | Psalms 64.2 | psalm | verse | Սաղ. ԿԴ. Քեզ վայել է |
| | 5 | Psalms 79.18 | Psalms 79.18 | mesedi | verse | Մեսե. Եղիցի ձեռն քո. Որ հովուեսդ |
| Lenten weekday | 0 | Psalms 37.22 | Psalms 37.22 | mesedi | verse | Մեսե. ԼԷ. Մի՛ թողուր զիս տէր աստուած իմ |
| | 1 | Psalms 50.1-21 | Psalms 50.3 | psalm | whole | Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա |
| Great Friday | 0–24 | the night's 16 (0–15, the last `extent: "part"`), the morning's Ps 108 (16), the Crucifixion's eight (17–24; the seventh, 23, is Psalms 101.1-29, `printed` 101.7) | | | | |
| | 25 | Psalms 68.22 | Psalms 68.22 | mesedi | verse | Մեսեդի՝ Ետուն ՚ի կերակուր. փոխ, Եղիցին սեղանք նոցա |
| | 26 | Psalms 21.1-32 | Psalms 21.19 | psalm | whole | Սաղ. ԻԱ. լման ասա. Բաժանեցին. փոխ, Աստուած աստուած իմ |
| | 27 | Psalms 15.10 | Psalms 15.10 | psalm | verse | Սաղ. ԺԵ. կց. Զի ոչ թողցես զանձն իմ ՚ի դժոխս. փոխ, Պահեա զիս աստուած իմ |
| Easter+28 | 0 | Psalms 96.6 | Psalms 96.6 | psalm | verse | Սաղ. ՂԶ. Պատմեսցեն. փոխ, Տէր թագաւորեաց |
| | 1–3 | Psalms 85.0-17, 86.1-7, 87.1-19 | 85.1, 86.2, 87.2 | psalm | whole | սաղ. ՁԵ. Խոնարհեցո տէր. Հիմունք նորա. Տէր աստուած |
| | 4 | Psalms 64.2 | Psalms 64.2 | psalm | verse | Սաղ. ԿԴ. Քեզ վայել է |
| | 5 | Psalms 4.7-8 | Psalms 4.7 | psalm | verse (`mid_verse` start, end) | Սաղ. Դ. Նշանեցաւ. փոխ, Ի կարդալ |
| | 6 | Psalms 45.9 | Psalms 45.9 | mesedi | verse | Մեսե. Եկայք եւ տեսէք. Աստուած մեր ապա |

The groups, with the psalm items among 3.0.0's items. Every other item is 3.0.0's; `name`
and `hour` are left out, and `"…"` marks items trimmed.

```json
{
 "2026-10-18 midday": [
  {"type": "psalm", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 2, "part": null, "basis": "rubric"}],
 "2026-04-19 morning": [
  {"type": "psalm", "index": 0, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "office_items"},
  "… readings 0-3, the same part and basis …",
  {"type": "reading", "index": 4, "part": null, "basis": "rubric"}],
 "2026-04-19 midday": [
  {"type": "psalm", "index": 1, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 2, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 3, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 5, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 4, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 6, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 7, "part": null, "basis": "rubric"}],
 "2026-04-19 evening": [
  {"type": "reading", "index": 8, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 5, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 9, "part": {"id": "dismissal", "name": "Dismissal"}, "basis": "rubric"}],
 "2026-02-18 midday": [
  {"type": "psalm", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 1, "part": null, "basis": "rubric"}],
 "2026-04-03 morning": [
  {"type": "psalm", "index": 16, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 6, "part": null, "basis": "rubric"},
  {"type": "non_scripture_reading", "index": 0, "part": null, "basis": "rubric"}],
 "2026-04-03 crucifixion": [
  "… the first six psalms, each before its readings (7-20) …",
  {"type": "psalm", "index": 23, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 21, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 22, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 23, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 24, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 24, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 25, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 26, "part": null, "basis": "rubric"}],
 "2026-04-03 burial": [
  {"type": "psalm", "index": 25, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 27, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 28, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 26, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 27, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 29, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 30, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 31, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 32, "part": null, "basis": "rubric"}],
 "2026-05-03 morning": [
  {"type": "psalm", "index": 0, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "non_scripture_reading", "index": 0, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "reading", "index": 0, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "reading", "index": 1, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "reading", "index": 2, "part": null, "basis": "rubric"}],
 "2026-05-03 midday": [
  {"type": "psalm", "index": 1, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 2, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 3, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 3, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 4, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 4, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 5, "part": null, "basis": "rubric"}],
 "2026-05-03 evening": [
  {"type": "reading", "index": 6, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 5, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "reading", "index": 7, "part": {"id": "blessing_of_the_fields", "name": "Blessing of the Fields"}, "basis": "rubric"},
  {"type": "psalm", "index": 6, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 8, "part": {"id": "dismissal", "name": "Dismissal"}, "basis": "rubric"}]
}
```

- The Eastertide evening's Մեսեդի sits between Matthew and the dismissal Gospel, though a
  hymn comes between it and Mark (p489.055–057). The list says only what comes next.
- The Burial's Ps 21 and Ps 15:10 are adjacent items, though hymns and prayers come between
  them in the print (p479.040–050). 3.1.0 serves no hymns, so nothing stands between them.
- **Re-reads.** On Easter Monday 2026-04-06, Luke 24.1-12 (`ReadingsRefs[0]`) is read in the
  morning, at the Midday after Acts, and as the evening's dismissal Gospel. Each occurrence is
  an item in its own service's list, so each has what comes before it there. At the evening
  that is the Մեսեդի «Աթոռ քո աստուած» and the dismissal psalm «Արձակման սաղ. ՃԽԷ. Գովեա
  երուսաղէմ» (p485.013–018); at the Midday it is the Alleluia only (p485.008). A psalm a
  rubric sings again is an item with the same `Psalms` index and `basis: "reread"`. The
  Discovery of the Cross's Midday sings the morning's psalm again («Սաղմոս, գիրք, եւ
  աւետարան առաւօտեանքն են», p539.077–078), so on 2026-10-25 its Midday opens with the
  morning's Ps 4:7-8 (`index` 0, `reread`), then the four readings read again.

## What was read

**The print** (`book.bookwide.txt`): the Lenten Midday cues (p466.081–p470.080), the Easter
Sunday and Easter week cues (p484.019–p485.090), every Eastertide Midday cue
(p485.004–p494.070), Easter+28 (p492.031–075), Great Friday's night, morning, Crucifixion and
Burial (p477.004–096, p478.030–093, p479.001–062), Holy Monday (p473.077–p474.012),
Theophany's Blessing of Water (p458.001–012), the Sixth and Seventh Sundays of the Holy Cross
(p538.055–066, p539.058–082), the Sons of Thunder (p548.080–090) and the Nativity fast
(p549.030–045). The line images of p489.044 and p489.047 were read. The register
(`psalm-cues.tsv`) reads every cue of Volume I from the book text.

**The Ճաշոց:**

| What | Ճաշոց PDF lines |
|---|---|
| Lenten Midday Մեսեդի | p88.019–024 (image), p88.048–050, p88.074–077, p90.025–027, p98.077–079, p109.005–007, p142.065–067 |
| Lenten Sunday Մեսեդի before the Apostle | p96.049–051, p140.048–050 |
| Lenten psalm after the readings | p90.022, p93.051–053, p109.003 |
| Eastertide Midday course | p277.069–075 (image), p282.010–014, p310.050–053, p329.072–076 (image), p330.014–016, p362.053–056, p420.031–033 |
| Eastertide evening Մեսեդի and dismissal | p281.020–024, p283.055, p291.062, p305.088, p322.040, p345.026 |
| Ordinary Midday psalm | p43.040–042, p50.013–016, p53.061–064, p55.073–076, p57.008–010, p66.014–016, p69.002–005, p93.056–058, p559.025–026 |
| Great feasts | Nativity and Theophany p10.060, p11.017–020, p11.073–076 (Blessing of Water), p20.032–033; Easter p273.014–017, p278.024 |
| Holy Week | the Crucifixion p240.018–023, p241.023, p245.034, p250.077 |
| Nativity fast | p804.039–042 |
| The Wednesday after Pentecost, evening | p501.028–031, p502.038–041 |

The register's `chashots` column names, for each verse it bounds from the Ճաշոց, the PDF line
the bounds are read from (by line id and verse only).

## What the print shows

1. **The Eastertide cues are not a schema puzzle. The print says what is sung.** At Easter's
   Midday the print states the rule: «Այսօր սկիզբն արա Սաղմոսին յԵրանեալէն, եւ յամէն օր
   երեք երեք փոխ ասա, որ մինչեւ ՚ի Հոգւոյ գալուստն ութ կանոն վճարեսցի. բաց ՚ի յութ գոբղայից
   օրհնութեանց՝ որք ոչ են Դաւթի։» (p484.023–026), "Today begin the Psalter from 'Blessed is'
   and each day say three psalms, so that the eight canons are finished by Pentecost, apart from
   the eight canticles, which are not David's". Then comes «Ճաշու Սաղ. առաջին փոխ, Երանեալ է.
   Ընդէ՞ր խռովեցան. Տէր զի բազում» (p484.027–028), Ps 1–3. So the Eastertide Midday reads the
   psalter in course, three **whole** psalms a day. Each later cue names its day's three psalms
   by their incipits: Monday Ps 4–6 (p485.004), the Third Sunday Ps 43–45 (p489.044), and so on.
   «Փոխ» here is a psalm, the unit of the psalter's canons. The Crucifixion uses the word the
   same way, «զութ փոխ Սաղմոսսն» (p478.040). The Ճաշոց prints the same rubric (Ճաշոց PDF
   p277.071–074, image).
2. **A cue's number is its first psalm's.** The Ճաշոց heads the p489.044 day «Ճաշու սաղմոս ԽԳ»
   (Ճաշոց PDF p329.073, image) and prints Ps 43's opening verse. The days on either side are
   Ps 40–42 (p489.007) and Ps 46–48 (p489.063). The print's line image reads ԽԴ, with the
   same Դ as «ԿԴ» on p489.047, so ԽԴ is a misprint for ԽԳ (P11, `psalms.RENUMBERED`). P10
   (p487.092, ԻԷ for ԻԵ, Ps 25–27) is the same kind of misprint. The book-wide OCR reads ԽԳ
   on p489.044; the served cue has the printed ԽԴ (`psalms.NUMBER_MISREAD`, which also gives
   p498.028 the printed ԻԳ where the OCR reads ԻԴ).
3. **The Lenten Մեսեդի «Դարձո զիս տէր» is Ps 50:11 in the liturgical wording.** The Ճաշոց
   prints it in full, with the refrain «Ողորմեա ինձ Աստուած» (Ճաշոց PDF p88.021–024, image;
   again at p142.065–067). From its fourth word on it is 50:11 word for word. Only its opening
   differs: «Դարձո զիս Տէր» where the 1895 has «Դարձո զերեսս քո». The refrain is 50:3. The
   other weekday Մեսեդի are ordinary verses, which the Ճաշոց also prints in full: Tue 127:1,
   Wed 37:22, Thu 70:9, Fri 118:169 (Ճաշոց PDF p88.048–050, p88.074–077, p90.025–027,
   p109.005–007).
4. **The Ճաշոց prints the sung text of an ordinary cue, and it is one liturgical verse.** The
   Midday cues sampled print one verse in full, and that verse is usually one Bible verse:
   3:4, 131:9, 43:12, 5:8 and Luke 1:76. Sometimes it joins two verses or starts mid-verse.
   «Պատուական է» is 115:15 plus 115:16 up to «աղախնոյ քո» (Ճաշոց PDF p53.062–064,
   p57.008–010, p93.056–058). «Տէր որպէս զինու» starts inside 5:13 (Ճաշոց PDF p66.014–016).
   The refrain comes after it by its incipit only. A great feast's rite prints the same way: the
   Blessing of Water prints 28:3 with the refrain 28:1 (Ճաշոց PDF p11.074–076).
5. **"Said whole" is printed.** Where a psalm is sung whole, the print itself says «լման ասա».
   It does so for the Crucifixion's eight psalms (p478.044 to p479.040), the Lenten Wednesday
   and Friday psalm after the readings (p467.021–023, p467.039–040) and the first section of
   Great Thursday's Absolution (p475.005); Easter's Midday Alleluia carries it too (p484.031,
   not served). 31 of the register's served cues print it.
6. **The Eastertide evening Մեսեդի name one psalm, not several.** «Աթոռ քո Աստուած. Բղխեաց սիրտ
   իմ» is 44:7 with its refrain 44:2 (Ճաշոց PDF p283.055). «Եկայք եւ տեսէք. Աստուած մեր ապա.»
   is 45:9 with 45:2 (p322.040), and «Տէր կարող. Տեառն է երկիր» is 23:8 with 23:1 (p281.022).
   The Ճաշոց labels the second incipit «փոխ» where it spells it out (p305.088). The two the
   maintainer decided (2026-12-27; `psalms.DECIDED_CUES`): «Տէր թագաւորեաց» is 96:1 with the
   refrain 96:4, at its seven printings (p485.034 to p516.002; Ճաշոց PDF p345.026), and
   «Աստուած մեր յերկինս» is 113:11 with the refrain 113:1, at its seven (p486.009 to
   p510.086).
7. **A service can have more than one psalm before its readings.** The Eastertide Midday has
   the three psalms of the course before Acts, then «Սաղ. ԿԴ. Քեզ վայել է» before the Catholic
   Epistle (p489.044–047). The Lenten Sundays have Ps 64 before the Prophet, then the Մեսեդի
   Ps 75 «Ուխտս դիք» before the Apostle (p470.048–052). Every psalm cue in a service is an
   item, wherever it stands among the readings.

## 1. A `Psalms` entry

The keys are `ReadingsRefs`' keys, with the same meaning and the same language rules, plus
three: `kind`, `extent` and `cue`. In order: `book`, `start_chapter`, `start_verse`,
`end_chapter`, `end_verse`, `citation`, `printed`, `kind`, `ranges`, `mid_verse`,
`alignment`, `extent`, `cue`.

| Key | Value |
|---|---|
| `book`, spans, `citation`, `ranges` | The served extent ([§2](#2-the-extent-of-a-sung-psalm)), in the 1895's numbering, which for the psalms is the Septuagint's. A Psalms title counts as a verse, as in arak29: Ps 64:2 is the KJV's 65:1. |
| `printed` | The verse the print's incipit begins, read by the words, with a misprinted number read as meant (P1–P12, `psalms.RENUMBERED`). For the Eastertide course, the opening verse of each psalm. For IR-28's psalm, `Psalms 50.3` is the rule's number: the print gives none. |
| `mid_verse` | As in `ReadingsRefs`: `start`, `end` or `inner` where the sung text starts or ends inside a verse (115:15-16 is `end`; 4:7-8 is `start` and `end`). |
| `alignment` | As in `ReadingsRefs`: the KJV's ranges under `en`, Nor Ejmiatsin's under `hy`, each with its own `fit`. A whole psalm the Septuagint joins (LXX 9 = KJV 9–10, LXX 113 = KJV 114–115) gets two KJV ranges; one it splits (LXX 114 and 115 = KJV 116, LXX 146 and 147 = KJV 147) gets one, inside one KJV psalm. Ps 151, which no English Bible has, is served under `en` in the 1895's own numbering (`numbering: "grabar"`, `PSA 151:1-7`, fit `exact`), as the Song of Songs' chapter 9 is (the maintainer, 2026-12-27). Under `hy`, 113:11's alignment is `null`, and the whole Ps 9, 113 and 151 are `approximate`: the copy of Nor Ejmiatsin the alignment is made from lost the verses where its source starts the count again inside a chapter. |
| `kind` | `psalm` or `mesedi`. Values may grow (`alleluia` later). |
| `extent` | `verse`, `part` or `whole` ([§2](#2-the-extent-of-a-sung-psalm)). Values may grow. |
| `cue` | The print's cue as printed, from the psalm word on (not the service word before it: `սաղ. ԿԴ. Քեզ վայել է`, not «Ճաշու սաղ. …»), in Armenian in both languages: the number, the incipits and the rubric words (`կց.`, `փոխ`, `լման ասա`). The psalms of one Eastertide cue share it. |

- **One entry per printed psalm item, not per citation.** As with `ReadingsRefs`, the index is
  the identity. A rubric that has a service sing another's psalm again («Սաղմոս եւ Գիրք եւ
  Աւետարան՝ առաւօտեանն է», p487.005) points at the same entry, as a `reread` reading does. Two
  printed cues with the same verse in one day stay two entries.
- **The refrain is not served as its own reference in 3.1.0.** It is in `cue`, and the
  register records its verse. A `refrain` key can be added later without breaking anything,
  if a client asks for it.
- **No `source` key.** Where an extent comes from the Ճաշոց is recorded in the register, row
  by row. A per-item provenance key belongs to #81's work on provenance, and adding a field
  ahead of it would be speculative.
- `Psalms` holds no reading, and `ReadingsList`, `ReadingsRefs` and the items of type
  `reading` hold no psalm (the 3.0.0 promise).
- **`Psalms` is served on every day**, `[]` on a day with no psalm item, as
  `NonScriptureReadings` is.
- **A title arak29 numbers 0** (Ps 2, 42, 85, 142 and others): a whole psalm's range starts
  at verse 0, so it covers what arak29 holds, and the alignment maps it.
- **A canticle is a `Psalms` entry of its own book.** «Սաղ. Դու մանուկ մարգարէ» (p460.063,
  the Midday of the Birth of St. John the Forerunner) is Luke 1:76, which the Ճաշոց prints
  there (Ճաշոց PDF p43.040–042): a `Psalms` entry of the book Luke, `kind: "psalm"`,
  served on 2026-01-15.

The Third Sunday of Eastertide's second and fifth entries, under `en`:

```json
"Psalms": [
  {"…": "Psalms 67.27, the morning's"},
  {"book": "Psalms", "start_chapter": 43, "start_verse": 1, "end_chapter": 43, "end_verse": 27,
   "citation": "Psalms 43.1-27", "printed": "Psalms 43.2", "kind": "psalm",
   "ranges": [{"book": "Psalms", "start_chapter": 43, "start_verse": 1, "end_chapter": 43,
               "end_verse": 27}],
   "mid_verse": [],
   "alignment": [{"usfm": "PSA", "start_chapter": 44, "start_verse": 1, "end_chapter": 44,
                  "end_verse": 26, "numbering": "kjv", "fit": "exact"}],
   "extent": "whole",
   "cue": "սաղ. ԽԴ. Աստուած ականջօք. Բղխեաց սիրտ իմ. Աստուած մեր ապաւէն"},
  {"…": "Psalms 44.1-18, the same cue"}, {"…": "Psalms 45.1-12, the same cue"},
  {"book": "Psalms", "start_chapter": 64, "start_verse": 2, "end_chapter": 64, "end_verse": 2,
   "citation": "Psalms 64.2", "printed": "Psalms 64.2", "kind": "psalm", "…": "…",
   "alignment": [{"usfm": "PSA", "start_chapter": 65, "start_verse": 1, "end_chapter": 65,
                  "end_verse": 1, "numbering": "kjv", "fit": "exact"}],
   "extent": "verse", "cue": "Սաղ. ԿԴ. Քեզ վայել է"},
  {"…": "Psalms 79.18, the evening's Մեսեդի"}]
```

## 2. The extent of a sung psalm

**Decided:** serve what is sung.

1. **A psalm the print says is said whole** («լման ասա»), **a psalm its rite's rubric says
   is read whole** (the fourth of the six sections of the psalter Great Thursday's
   Absolution reads, «սաղմոսարանին թիւ՝ գոբղայս վեց», p475.004, at p475.018:
   `psalms.WHOLE_BY_RUBRIC`), and **the Eastertide course** (p484.023–026): the whole psalm,
   `extent: "whole"`. The psalm's whole verse range is the 1895's, title included.
2. **Any other cue:** the liturgical verse, `extent: "verse"`. Its bounds come from the Ճաշոց's
   printed text for that cue (at that day, or at the same cue elsewhere in the Ճաշոց), mapped
   to 1895 verses with `mid_verse` flags: «Պատուական է» is 115:15-16, `end`; «Տէր որպէս
   զինու» is 5:13, `start`.
3. **A psalm the print bounds** («մինչեւ ցայն տեղին թէ՝ Բացէք ինձ զդրունս», Great Friday
   night's Ps 117 up to v. 19, p477.068–070): that span, `extent: "part"`.
4. **Where the Ճաշոց prints no text for the cue, or prints another psalm** (Dec 10: the print
   has Ps 5, the Ճաշոց Ps 149, #88's J1): the verse the incipit begins, #88's decision 3.
   Decision 1 keeps the print's psalm, so the Ճաշոց cannot give its extent.

How the Ճաշոց's text is read (`dev/print_pass/psalms.py`: `chashots_extent`, `_reading`,
`_sung_end`): where it prints the cue more than once, its most common reading wins. A printing
whose words do not settle the verses counts only where no printing does, and then the row is
served at the incipit's verse with `check` `review`. The sung text ends at «մինչեւ» (and at
«և մինչեւ», "and so on"), at a rubric word, or where the verse's next word is cut off before
a rubric (Ճաշոց PDF p639.013's «ա.»); a first run of under four words is the incipit
only, with a refrain or rubric after it.

The print gives only the incipit, so the Ճաշոց is not contradicting it here: it clarifies
where the print is silent, the role decision 1 gives it. This is the role the Ճաշոց already
plays in IR-20 and IR-21. Those two were registered as inferred rules because there the
Ճաշոց's excerpts depart from a span the print states. Here the print states no span, so this
is a sourcing convention, recorded in this doc and in the register's `note`. It is not an
inferred rule. Of the 579 entries served at a verse, 457 take their bounds from a Ճաշոց
printing (82 distinct citations), and 154 start or end inside a verse.

**p505.035 «Վասն այսորիկ»**, the evening's first psalm on the Wednesday after Pentecost
(p505.014), is **Ps 44:8**, decided by the maintainer (2026-12-28), served from 3.1.0
(#169), with `mid_verse` `start` (2026-05-27 sings it). The words open no verse of Ps 44: the 1895 has them first inside 44:3 («… վասն այսորիկ աւրհնեաց զքեզ») and
again inside 44:8 («… վասն այսորիկ աւծ զքեզ»). The day's own Alleluia sings «Վասն այսորիկ
էօծ» (p505.024–025), the words of 44:8, and the Ճաշոց prints the evening's first psalm as 44:8 (Ճաշոց PDF
p502.038–041) and the Alleluia as 44:8 (p501.028–031).

Set aside: the cue verse only (2.2.0's rule, which drops half of «Պատուական է»'s sung text)
and the whole psalm everywhere (which would serve 27 verses where one is sung).

## 3. Cues naming several psalms

**Decided:** each psalm is its own `Psalms` entry and its own `psalm` item, in the cue's
order, just before Acts. Each has `extent: "whole"`. No group key is needed: the shared `cue`
and their adjacency in the items show they are one cue.

What is sung is set by the print (finding 1): three whole psalms, the psalter in course from
Easter's Midday to Pentecost. The Ճաշոց prints only the first psalm's opening verse and the
other two by incipit (Ճաշոց PDF p282.010–014, p329.073–076, p362.053–056), so it gives no
other extent.

- **Numbers.** The cue's number is its first psalm's. Where a printed number disagrees with the
  incipits, the words win, as for P1–P12, and the course confirms it: P10 (p487.092, ԻԷ for
  ԻԵ) and P11 (p489.044, ԽԴ for ԽԳ).
- **The guard.** Each printed day's course continues where the previous printed day's ended.
  `tests/test_psalms.py` checks it (`TestTheEastertideCourse`): in the book's order, from
  Easter Sunday's Midday (p484.027) to Pentecost (p497.045), the course runs from Ps 1 to
  Ps 151 with no break. The Ascension is part of it: «ՃԺԸ. Երանեալ են. Բաժին իմ. Արարի իրաւ.
  Ի նեղութեան. Համբարձի» (p503.041–042) names Ps 118 by its sections, then 119 and 120,
  between the Wednesday's 115–117 (p494.070–071) and the Friday's 121–123 (p498.013–015).
  A cue's number is its first psalm where the incipits loosely open the next psalms or name
  later sections of the same one.
- The Great Friday night's «երեք փոխ սաղմոս» (p477.013–016, Ps 2–4, with a sung verse) takes
  the same shape. Its sung verse «Իշխանք ժողովրդոց» stays in `cue`, like a refrain
  (`psalms.CUE_RUNS_ON`).
- Great Thursday's Absolution reads the psalter in six sections («սաղմոսարանին թիւ՝ գոբղայս
  վեց», p475.004), each said whole; its first names Ps 24, 25 and 26 in course
  (p475.005–008, `TestTheAbsolution`).

## 4. The Lenten Մեսեդի

**Decided:** `kind: "mesedi"`, `extent: "verse"`, the Midday's first item, before its
readings. «Դարձո զիս տէր» (p466.084 and p468.060, p469.030, p469.086,
p470.058) resolves to **50:11** (finding 3), set by hand in the register (`psalms.OVERRIDES`):
the words decide, and the note gives the Ճաշոց lines. The refrain, 50:3, is in `cue`.

What the Ճաշոց prints there: «Ճաշու մեսեդի. Ծ.» and then the Մեսեդի's verse in full, with
«Փոխ, Ողորմեա ինձ Աստուած» (Ճաշոց PDF p88.020–024, image). The other weekdays' Մեսեդի also
print one verse each (finding 3). On the Second Monday the Ճաշոց heads its Մեսեդի «Ծ» but
prints 70:9 (Ճաշոց PDF p98.077–079). The draft line has not been checked against the image.
The print governs either way, and on its Mondays it reads «Ծ. Դարձո զիս».

The Lenten psalm **after** the readings («Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա»,
p467.021–023, and «Սաղ. Խ. … զփոխս լման ասա», p467.039–040; #88's decision 8) is
`kind: "psalm"`, `extent: "whole"`, the Midday's last item.
"Say the psalm through" reads «փոխ» as in the course rubric (finding 1). The Ճաշոց prints the
same rubric with the psalm's opening verse (Ճաշոց PDF p90.022, p93.051–053).

## 5. What 3.1.0 serves, and what is left for later

**Served:** every printed psalm and Մեսեդի cue that sits inside a service the register gives
that day a reading in. The psalm rows of `reading-services.tsv` place them in the Midday, the
morning, the evening (with its dismissal), the night, the Lamplighting, the Absolution of
penitents, the Washing of Feet, the Crucifixion, the Burial, the Elevation of the Cross and
the Blessings of Water and of Grapes. No psalm row falls in the Pre-feast Office.

- **Holy Week and the great feasts are in.** #88's decision 6 ("serve nothing on the great
  feasts") was about which of several psalms is "the psalm of the day". Per-service items make
  that question go away. The Crucifixion's eight psalms (said whole, each with its verse and
  refrain, p478.044–p479.040, Ճաշոց PDF p240.018–023) and the Blessing of Water's Ps 28
  (p458.003–005) need nothing new.
- **The rubrics that sing another service's psalm again** («Սաղմոս եւ Գիրք … առաւօտեանն է»,
  seven of them: `services.PSALM_REREADS`) are rows of rule `reread`, served with
  `basis: "reread"` and the psalm's own index.
- **The carry-forward rubric.** «Մինչեւ ցՀամբարձումն շաբաթ երեկոյեան սաղմոսքն սոքա են»
  (p486.043–044) sets the Saturday evening psalms until the Ascension: the first evening psalm
  and the dismissal psalm of p486.041–051 (`services.CARRIED_PSALMS`). It is a printed rubric,
  entered as rows of rule `carried` on the four Saturdays it reaches that print no evening
  psalm of their own (`services.CARRIED_DAYS`), and served with `basis: "rubric"`.
- **The Assumption's fourth and seventh days** sing the feast's morning psalm, 131:8, at the
  morning and again at Midday (`reread`), by the nine days' rubric (p524.087–093) and the
  feast's Midday clause «Սաղմոս եւ գիրք առաւօտեանն է» (p523.043–044;
  `services.NINE_DAYS_PSALMS`).
- **The Blessing of the Fields.** Its psalm rows, 22 of them, take the part by IR-15, as its
  readings do, and their notes in `reading-services.tsv` say so.
- **The Annunciation on IR-16's days.** Its morning psalm (67:12, p486.071–073) is not served
  on the four days with a night: it is placed by the feast's morning readings, which these
  days read in the night, and the print says nothing of a psalm there. On Great Thursday, where
  the feast's readings stay first in the morning, it is sung before them. This is the
  maintainer's decision (2026-12-27), and no inferred rule adds it
  ([the services doc](tonatsooyts-reading-services.md)).
- **IR-9 and IR-28** give the two psalms an inferred rule names ([§6](#ir-9-and-ir-28)).
- **Later (3.2 or after):**
  - the Alleluia verses (many with no Bible reference: «Ալէ. պահոց ՚ի ձայնէն»);
  - items in a service with no readings that day, which would add groups with no reading
    item (3.0.0 already serves one, the Sons of Thunder's morning, with only its
    non-scripture reading). They are the 31 served cues no psalm row places, 29 Մեսեդի and
    2 psalms (`UNPLACED` in `tests/test_psalms.py`), Holy Monday to Wednesday's Midday, and
    the offices printed without readings (Արեւագալ, Խաղաղական, Հանգստեան). The
    forward-compatibility rules allow such groups, but keeping 3.1.0 to the existing groups
    means no client meets a new group yet;
  - the Մեսեդի set by tone («Մեսե. Մարտիրոսաց ՚ի ձայնէն», p507.011), resolved through `Mode`;
  - the Մեսեդի with alternatives («Մեսեդի երեք են, յաւուրն զմին ասա», p458.052; Ճաշոց PDF
    p20.032–033);
  - the Magnificat and the other canticle Մեսեդի («Մեծացուսցէ», p463.069);
  - the refrain as its own key, and hymns.

**In 2001–2027** (9,861 days, 9,759 with readings), every day with readings has a psalm
item. The CHANGELOG gives the items per service, for 1924–2532 and 2001–2027.

| Service | Days with a psalm item | Of which |
|---|---:|---|
| `midday` | 9,549 | 959 with a Մեսեդի; 1,668 with a psalm said whole |
| `evening` | 1,728 | 1,701 with a Մեսեդի; 54 with a psalm said whole |
| `morning` | 1,656 | 108 with a psalm said whole |
| `lamplighting` | 54 | 27 with a Մեսեդի; 27 with a psalm said whole |
| `absolution_of_penitents`, `washing_of_feet`, `night`, `crucifixion`, `burial` | 27 each | |
| `blessing_of_water`, `blessing_of_grapes`, `elevation_of_the_cross` | 27 each | |

210 days with readings sing no Midday psalm. 160 of them have no Midday: Jan 5, Great Monday
to Saturday but Thursday, and one day of the Fast of the Catechumens. 50 have a Midday with no
psalm: the Second day of Pentecost (27), whose Midday has no psalm cue in the print
(p504.059–063), and 23 of IR-26's days, whose Midday reads the feast's readings again by that
rule, which adds no psalm.

## 6. How it is built

| File | What |
|---|---|
| `dev/print_pass/psalm_text.py` | Finds every psalm and Մեսեդի marker in the book text and parses it into a cue (number, incipits, «կց.», «փոխ», «լման ասա», «մինչեւ ցայն տեղին»), or says why it opens none (an Alleluia, a reread rubric, the psalm "proper to the day", the word in a hymn). Needs no witness. |
| `dev/print_pass/psalms.py` | The register: which psalm and verse each cue's words name in arak29, the extent (§2), the KJV and NE ranges, and the decisions (`RENUMBERED`, `NUMBER_MISREAD`, `OVERRIDES`, `DECIDED_CUES`, `WHOLE_BY_RUBRIC`, `INFERRED_PSALMS`, `CANTICLES`, `CUE_RUNS_ON`, `DECLINED_CUES`). `--draft` writes `psalm-cues.tsv` (keeping `decided` rows), `--check-draft` re-builds it, `--counts` prints its counts, and with no flag it writes `psalm_cues.json` (`--check`: exit 1 if stale). |
| `dev/print_pass/services.py` | The psalm rows of `reading-services.tsv` (`psalm_rows`): each served cue placed in its service by the same rubric rules as the readings, with the reread, carried and nine-day rows (`PSALM_REREADS`, `CARRIED_*`, `NINE_DAYS_PSALMS`) and IR-28's (`INFERRED_PSALM_ROWS`). `pair_day` pairs readings only, then takes the psalm rows of the printed days it chose. |
| `armenian_lectionary/psalm_cues.py`, `engine._serve_psalms` | At runtime: `PsalmCues` serves an entry by id in the response's language, `ReadingServices.psalms_for` gives the day's placements, and `_serve_psalms` inserts each item before or after its reading, then IR-9's, and indexes `Psalms` by first appearance. |

### Registers and projections

| File | What |
|---|---|
| `docs/sources/psalm-cues.tsv` | One row per (printed cue, psalm), and one per marker that is no cue (`check` `declined`, with the reason). Columns: [`docs/README.md`, Register columns](../README.md#register-columns). 896 rows: 644 `auto`, 139 `decided`, 9 `review`, 104 `declined`, none `doubtful`. The 792 served are 579 `verse`, 2 `part` and 211 `whole`; 661 psalms and 131 Մեսեդի. |
| `docs/sources/reading-services.tsv` | Its psalm rows (`item` `psalm`), beside the reading rows, so a psalm's service, part, hour and rubric come from the same rules (#88's comment). `at` gives the reading row of the psalm's day and service it is sung by: `before LINE` (the first reading after the cue) or `after LINE` (none follows: the last before it), `LINE` a reading row's line or `RUBRIC of LINE` for a reading a rubric reads again. 776 rows: 738 `rubric`, 21 `office_items`, 8 `carried`, 7 `reread`, 1 `default`, 1 `inferred`. 761 of the 792 served cues are placed; the other 31 are `UNPLACED` (§5). |
| `armenian_lectionary/data/psalm_cues.json` | The served entries by id (`psalms`: ranges, `printed`, `mid_verse`, alignment per language, kind, extent and cue) and IR-9's weekday psalms (`ir9`: the day-id prefix and the Advent fast's row for each weekday). |
| `armenian_lectionary/data/reading_services.json` | `psalms`, beside the reading rules, in printed order: `{psalm, service, part, basis, at: [citation, nth], where}`, `psalm` an entry id of `psalm_cues.json`, `at` the served citation of the entry it is sung by and its occurrence among the day's entries, `where` `before` or `after` it, and the conditions (`any`, `all`, `none` on `ObservanceIds`) that pick out the kinds of day that sing it. 804 placements of 757 entries: a cue placed only on printed days no kind of day is paired with is sung on no day. |

#88's decision 4 holds: the psalm comes from the paired printed day and its own printed
line, not from the readings. The readings only pick the printed day, as they do for
`Services`. So a printed day no kind of day is paired with (another printing of its proper
is) sings nothing, as its readings are not served from it: its psalm rows are in the
register and on no day.

### IR-9 and IR-28

[IR-9](inferred-rules.md#ir-9) (adopted 2026-12-11), restated on 3.0.0's ids:
`nativity_fast_day_N` is unchanged by #142, and IR-22's numbered sets do not change the
weekday. It is applied at runtime, by `engine._serve_psalms`, from the date's weekday: on a
Nativity-fast Monday to Friday whose Midday has no psalm once the printed ones are placed,
the weekday's psalm heads the Midday, with `basis: "inferred"` (118 days). It is not in the
pairing, where IR-16 and IR-17 are applied: a kind of day of the Nativity fast (its readings and ids)
is not one weekday (6 of the 32 in 1924–2532 fall on more than one). The Ճաշոց prints the
same «սաղմոս ըստ աւուր պատշաճին» (Ճաշոց PDF p804.041–042 = p549.035–037), so it settles
nothing, and IR-9 stays inferred.

[IR-28](inferred-rules.md#ir-28) (adopted 2026-12-27): Great Thursday's Absolution opens
with «Սաղ. թիւ, Ողորմեա ինձ աստուած» (p474.093–p475.001), which prints no number («թիւ» is a
rubric word, as at p475.068). It is Ps 50:3, which the same rite sings with that refrain
(p475.050–052). It is placed in the pairing: its register row is `decided`
(`psalms.INFERRED_PSALMS`), its psalm row has rule `inferred`, and the item heads the
Absolution with `basis: "inferred"` on every Great Thursday (27 days). Its `printed` is the
rule's number, not the print's.

### What the tests check

- **Reproduce.** `python -m dev.print_pass.psalms --check-draft` (with the book text) and
  `--check` (the projection, without it), as for the other registers. The reading
  register's own tests (`tests/test_reading_services.py`) take its reading rows only (`item`
  empty); the psalm rows are checked by `tests/test_psalms.py`.
- **`TestTheRegister`:** the columns, every `check` known and no `doubtful` row (`DOUBTFUL`
  is empty), unique ids, no Ճաշոց text in the register, every served row with a citation and
  its alignments, the projection current, and (with the book text) the draft reproducing it.
  A cue that is no psalm the service sings, or a cue held back until the reading it is
  sung with is served (`DECLINED_CUES`), is a `declined` row with its reason.
- **`TestWhereTheyAreSung`:** every psalm row is a served cue and names `before` or `after`,
  every placement names an entry, the 31 unplaced cues are exactly `UNPLACED`, and every
  psalm row of a paired printed day is sung.
- **`TestTheShape`**, on every kind of day of 1924–2532: dropping the `psalm` items gives
  3.0.0's `Services` exactly; each `index` is valid, every entry is reached and indexes follow
  first appearance; every placement finds its service; `Psalms` holds no reading, and the
  readings no psalm.
- **`TestTheResponse`:** `Psalms` is served on every day, an entry's keys in order, the `cue`
  the same in both languages and the `alignment` numbering following the language, and no
  psalm without `psalm_cues.json`.
- **`TestTheAlignment`:** verse bounds against `tests/data/psalm_verse_counts.json`, and the
  Septuagint's joined (9, 113) and split (114, 115, 146, 147) psalms, and Ps 151.
- **Structure:** `TestTheEastertideCourse` (Ps 1 to 151 without a break, and the cues naming
  three are courses); `TestTheAbsolution` (its first and fourth sections); `TestStructure` (the Lenten
  weekdays' Մեսեդի are Ծ, ՃԻԷ, ԼԷ, Հ, ՃԺԸ, p466.084–p467.034, and 64:2 on two ordinary
  Sundays of 2026, 2026-10-04 and 2026-10-18).
- **The sample days** above (`TestTheSampleDays`), the rereads, the carried psalms and the
  Assumption's nine days (`TestRereadsAndTheCarriedPsalms`), the decided cues
  (`TestReviewFixes`: the Nativity octave's morning psalm, the printed number in the served
  cue, where the Ճաշոց's text stops), and the two inferred rules (`TestInferredRule9`: 2,612
  days in 1924–2532, 118 in 2001–2027, no other day; `TestInferredRule28`: only Great
  Thursday).
