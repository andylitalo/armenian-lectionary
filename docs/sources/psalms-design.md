# Serving the psalms (3.1.0, issue #88): design

> **Source / provenance:** Տօնացոյց (*Tōnats'oyts'*, 1915), Volume I, pp. 457–551, quoted
> from the grabar-ocr Phase 11 book-wide text (`book.bookwide.txt`); **p484.023** is page 484,
> line 23 of that text. The Ճաշոց (Jerusalem, 1967) is cited by **Ճաշոց PDF pNNN.LLL**, the
> page and line of its unchecked machine draft. Lines marked "(image)" were read on the page
> image. The Ճաշոց is private: this file names its lines and quotes at most a few words.
> Verse numbers are the 1895 Grabar Bible's (arak29), mapped by the words.
>
> **Status:** the API shape is decided. 3.0.0 serves `Services` as one ordered list of items
> per service (#155, merged into `release/3.0.0` as 9cdcc28), and psalms join that list in
> 3.1.0 as items of `type: "psalm"`. What is left for 3.1.0 is the content of a `Psalms`
> entry and how the build finds the psalms; this note states both as the defaults the build
> will follow. Nothing here is built yet.

Issue #88 records what is decided: IR-9 is adopted; psalms are a layer of their own, keyed by
the day and the hour; one list item per sung psalm; a new hour or a Մեսեդի is a new item, not
a new field. The 1915 Տօնացոյց governs; the Ճաշոց only clarifies where the print is silent
or unclear (#88 decision 1).

## The API shape (decided)

3.0.0 serves each `Services` group as `{id, name, hour, items}`. `items` is the service's
items in printed order, each `{type, index, part, basis}`. `type` is `reading`, whose `index`
points into `ReadingsRefs` (and `ReadingsList`), or `non_scripture_reading`, whose `index`
points into the top-level `NonScriptureReadings`. A client skips an item whose `type` it does
not know. 3.1.0 adds `type: "psalm"`, whose `index` points into a top-level `Psalms`. `Psalms`
is reserved for it in 3.0.0, beside `rule` and `lines` on an item and the top-level
`Calendar`.

### Why one ordered list

- **Order is intrinsic.** The list is the service's sequence. No second key states it, and
  no guard is needed to keep two keys equal.
- **A psalm that ends a service is the last item.** The Lenten Wednesday's Ps 50 after the
  readings needs no special case.
- **Kinds interleave freely.** On Easter+28 the print gives Ps 96, then the Letter of St.
  Cyril, then Galatians 6.14 (p492.039–042), and the morning's items are just those three in
  that order.

**Why in 3.0.0:** reshaping `Services` changes what a 3.0.0 client reads, so after 3.0.0 it
would need 4.0.0. The release was the last free moment.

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
a psalm sung again (`basis: "reread"`).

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
  `Calendar`, which will carry fasting.
- The seven non-scripture readings sit inside services, because the print places them there.

We adapt that layout to the Armenian order and do not copy the Coptic one. An Armenian
service puts its psalm where the Տօնացոյց does: usually before the Old Testament or the
Apostle, not before the Gospel (the Alleluia, which 3.1.0 does not serve, stands there).

### The sample days in 3.1.0

| Day | Print | Sung and read, in printed order |
|---|---|---|
| An ordinary Sunday: 2026-10-18, the Sixth Sunday of the Holy Cross | p538.057–066 | Midday: Ps 64:2, Isaiah, Galatians, the Alleluia, Luke |
| Eastertide: 2026-04-19, the Third Sunday of Eastertide | p489.043–059 | Midday: Ps 43, 44 and 45 whole, Acts, Ps 64:2, 1 Peter, the Alleluia, John. Evening: Matthew, the Մեսեդի 79:18, a hymn, Mark (the dismissal) |
| A Lenten weekday: 2026-02-18, the Wednesday of the first week | p467.016–023 | Midday: the Մեսեդի 37:22, Exodus, Joel, Ps 50 whole |
| Great Friday: 2026-04-03 | p477.013–p479.059 | The night: three psalms before each of its first five Gospels and Ps 117 up to v. 19 before the sixth (p477.013–071). The morning: Ps 108 whole before John, then the Testament (p477.092–p478.030). The Crucifixion: eight psalms said whole, each before its readings. The Burial: the Մեսեդի 68:22, Jeremiah, Isaiah, Ps 21 whole, hymns, Ps 15:10, Wisdom, Zechariah, 1 Peter, the Alleluia, Matthew (p479.031–058) |
| Easter+28: 2026-05-03, the Appearance of the Holy Cross | p492.031–059 | Morning: Ps 96, the Letter of St. Cyril, Galatians, the Alleluia, Matthew, then Luke. Midday: Ps 85, 86 and 87 whole, Acts, Ps 64:2, 1 John, the Alleluia, John |

Great Friday has 28 psalm items: the night's 16, the morning's Ps 108, the Crucifixion's 8
and the Burial's 3. The Alleluia and the hymns are not served in 3.1.0.

The psalm entries, one list per day in the day's printed order:

| Day | `Psalms` index | `citation` | `printed` | `kind` | `extent` | `cue` |
|---|---:|---|---|---|---|---|
| Sunday | 0 | Psalms 64.2 | Psalms 64.2 | psalm | verse | Ճաշու սաղ. ԿԴ. Քեզ վայել է |
| Eastertide | 0 | Psalms 43.1-27 | Psalms 43.2 | psalm | whole | Ճաշու սաղ. ԽԴ. Աստուած ականջօք. Բղխեաց սիրտ իմ. Աստուած մեր ապաւէն |
| | 1 | Psalms 44.1-18 | Psalms 44.2 | psalm | whole | the same |
| | 2 | Psalms 45.1-12 | Psalms 45.2 | psalm | whole | the same |
| | 3 | Psalms 64.2 | Psalms 64.2 | psalm | verse | Սաղ. ԿԴ. Քեզ վայել է |
| | 4 | Psalms 79.18 | Psalms 79.18 | mesedi | verse | Մեսե. Եղիցի ձեռն քո. Որ հովուեսդ |
| Lenten weekday | 0 | Psalms 37.22 | Psalms 37.22 | mesedi | verse | Ճաշու Մեսե. ԼԷ. Մի՛ թողուր զիս տէր աստուած իմ |
| | 1 | Psalms 50.1-21 | Psalms 50.3 | psalm | whole | Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա |
| Great Friday | 0–24 | the night's 16 (0–15, the last `extent: "part"`), the morning's Ps 108 (16), the Crucifixion's eight (17–24; the seventh, 23, is Psalms 101.1-29, `printed` 101.7) | | | | |
| | 25 | Psalms 68.22 | Psalms 68.22 | mesedi | verse | Մեսեդի՝ Ետուն ՚ի կերակուր. փոխ, Եղիցին սեղանք նոցա |
| | 26 | Psalms 21.1-32 | Psalms 21.19 | psalm | whole | Սաղ. ԻԱ. լման ասա. Բաժանեցին. փոխ, Աստուած աստուած իմ |
| | 27 | Psalms 15.10 | Psalms 15.10 | psalm | verse | Սաղ. ԺԵ. կց. Զի ոչ թողցես զանձն իմ ՚ի դժոխս. փոխ, Պահեա զիս աստուած իմ |
| Easter+28 | 0 | Psalms 96.6 | Psalms 96.6 | psalm | verse | Սաղ. ՂԶ. Պատմեսցեն. փոխ, Տէր թագաւորեաց |
| | 1–3 | Psalms 85, 86 and 87, whole | 85.1, 86.2, 87.2 | psalm | whole | Ճաշու սաղ. ՁԵ. Խոնարհեցո տէր. Հիմունք նորա. Տէր աստուած |
| | 4 | Psalms 64.2 | Psalms 64.2 | psalm | verse | Սաղ. ԿԴ. Քեզ վայել է |

The groups, with the psalm items added to 3.0.0's items. Every other item is 3.0.0's as
served today; `name` and `hour` are left out, and `"…"` marks items trimmed.

```json
{
 "2026-10-18 midday": [
  {"type": "psalm", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 0, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 1, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 2, "part": null, "basis": "rubric"}],
 "2026-04-19 midday": [
  {"type": "psalm", "index": 0, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 1, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 2, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 5, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 3, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 6, "part": null, "basis": "rubric"},
  {"type": "reading", "index": 7, "part": null, "basis": "rubric"}],
 "2026-04-19 evening": [
  {"type": "reading", "index": 8, "part": null, "basis": "rubric"},
  {"type": "psalm", "index": 4, "part": null, "basis": "rubric"},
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
  {"type": "reading", "index": 5, "part": null, "basis": "rubric"}]
}
```

- The Eastertide evening's Մեսեդի sits between Matthew and the dismissal Gospel, though a
  hymn comes between it and Mark (p489.055–057). The list says only what comes next.
- The Burial's Ps 21 and Ps 15:10 are adjacent items, though hymns and prayers come between
  them in the print (p479.040–050). They will be separated once hymns are served.
- **Re-reads.** On Easter Monday 2026-04-06, Luke 24.1-12 (`ReadingsRefs[0]`) is read in the
  morning, at the Midday after Acts, and as the evening's dismissal Gospel. Each occurrence is
  an item in its own service's list, so each has what comes before it there. At the evening
  that is the Մեսեդի «Աթոռ քո աստուած» and the dismissal psalm «Արձակման սաղ. ՃԽԷ. Գովեա
  երուսաղէմ» (p485.013–018); at the Midday it is the Alleluia only (p485.008). A psalm sung
  again is an item with the same `Psalms` index and `basis: "reread"`. The Discovery of the
  Cross's Midday sings the morning's psalm again («Սաղմոս, գիրք, եւ աւետարան առաւօտեանքն
  են», p539.077–078), so its Midday will begin with the morning's psalm item, `reread`, then
  the four reread readings.

## What was sampled

**The print** (`book.bookwide.txt`): the Lenten Midday cues (p466.081–p470.080), the Easter
Sunday and Easter week cues (p484.019–p485.090), every Eastertide Midday cue
(p485.004–p494.070), Easter+28 (p492.036–046), Great Friday's night, morning, Crucifixion and
Burial (p477.004–096, p478.030–093, p479.001–062), Holy Monday (p473.077–p474.012),
Theophany's Blessing of Water (p458.001–012), the Sixth and Seventh Sundays of the Holy Cross
(p538.055–066, p539.058–082), the Sons of Thunder (p548.080–090) and the Nativity fast
(p549.030–045). The line images of p489.044 and p489.047 were read.

**The Ճաշոց:**

| What | Ճաշոց PDF lines |
|---|---|
| Lenten Midday Մեսեդի | p88.019–024 (image), p88.048–050, p88.074–077, p90.025–027, p98.077–079, p109.005–007, p142.065–067 |
| Lenten Sunday Մեսեդի before the Apostle | p96.049–051, p140.048–050 |
| Lenten psalm after the readings | p90.022, p93.051–053, p109.003 |
| Eastertide Midday course | p277.069–075 (image), p282.010–014, p310.050–053, p329.072–076 (image), p330.014–016, p362.053–056, p420.031–033 |
| Eastertide evening Մեսեդի and dismissal | p281.020–024, p283.055, p291.062, p305.088, p322.040 |
| Ordinary Midday psalm | p43.040–042, p50.013–016, p53.061–064, p55.073–076, p57.008–010, p66.014–016, p69.002–005, p93.056–058, p559.025–026 |
| Great feasts | Nativity and Theophany p10.060, p11.017–020, p11.073–076 (Blessing of Water), p20.032–033; Easter p273.014–017, p278.024 |
| Holy Week | the Crucifixion p240.018–023, p241.023, p245.034, p250.077 |
| Nativity fast | p804.039–042 |

**A prototype count:** a throwaway script (not committed) found every psalm and Մեսեդի cue in
the print and gave it the service of the next reading in its printed day. It then paired each
kind of day 3.0.0 serves in 2001–2027 with the register, as `services.Register.pair_day`
does. Its numbers are estimates, marked as such below; the build must produce the real table.

## Findings that change the plan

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
   same Դ as «ԿԴ» on p489.047, so ԽԴ is a misprint for ԽԳ: a new P11. The old register's C4
   ("ԽԴ is the middle one, so not a misprint") falls. P10 (p487.092, ԻԷ for ԻԵ, Ps 25–27) is
   the same kind of misprint.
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
   and Friday psalm after the readings (p467.021–023, p467.039–040), Holy Thursday's psalms
   (p475.005) and Easter's psalms by tone (p484.031). The prototype found «լման» right after 33
   psalm cues of Volume I.
6. **The Eastertide evening Մեսեդի name one psalm, not several.** «Աթոռ քո Աստուած. Բղխեաց սիրտ
   իմ» is 44:7 with its refrain 44:2 (Ճաշոց PDF p283.055). «Եկայք եւ տեսէք. Աստուած մեր ապա.»
   is 45:9 with 45:2 (p322.040), and «Տէր կարող. Տեառն է երկիր» is 23:8 with 23:1 (p281.022).
   The Ճաշոց labels the second incipit «փոխ» where it spells it out (p305.088).
7. **A service can have more than one psalm before its readings.** The Eastertide Midday has
   the three psalms of the course before Acts, then «Սաղ. ԿԴ. Քեզ վայել է» before the Catholic
   Epistle (p489.044–047). The Lenten Sundays have Ps 64 before the Prophet, then the Մեսեդի
   Ps 75 «Ուխտս դիք» before the Apostle (p470.048–052). The prototype found 58 such later
   Midday cues. The old branch served only the first psalm before the first reading.

## 1. A `Psalms` entry

The keys are `ReadingsRefs`' keys, with the same meaning and the same language rules, plus
three new ones:

| Key | Value |
|---|---|
| `book`, spans, `citation`, `ranges` | The served extent ([§2](#2-the-extent-of-a-sung-psalm)), in the 1895's numbering, which for the psalms is the Septuagint's. A Psalms title counts as a verse, as in arak29: Ps 64:2 is the KJV's 65:1. |
| `printed` | The verse the print's incipit begins, read by the words, with a misprinted number read as meant (P1–P11). For the Eastertide course, the opening verse of each psalm. |
| `mid_verse` | As in `ReadingsRefs`: `start`, `end` or `inner` where the sung text starts or ends inside a verse (115:15-16 is `end`). |
| `alignment` | As in `ReadingsRefs`: the KJV's ranges under `en`, Nor Ejmiatsin's under `hy`, each with its own `fit`. A psalm the Septuagint splits or joins (LXX 9, 113, 114–115, 146–147) gets two ranges. |
| `kind` | `psalm` or `mesedi`. Values may grow (`alleluia` later). |
| `extent` | `verse`, `part` or `whole` ([§2](#2-the-extent-of-a-sung-psalm)). Values may grow. |
| `cue` | The print's cue as printed, in Armenian in both languages: number, incipits, `կց.` and `փոխ.`. The three psalms of one Eastertide cue share it. |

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
- **A title arak29 numbers 0** (Ps 85, Ps 142): a whole psalm's range starts at verse 0, so
  it covers what arak29 holds, and the alignment maps it.

The Third Sunday of Eastertide's first and fourth entries, trimmed:

```json
"Psalms": [
  {"book": "Psalms", "start_chapter": 43, "start_verse": 1, "end_chapter": 43, "end_verse": 27,
   "citation": "Psalms 43.1-27", "printed": "Psalms 43.2", "kind": "psalm", "extent": "whole",
   "ranges": ["…"], "mid_verse": [],
   "alignment": [{"usfm": "PSA", "start_chapter": 44, "start_verse": 1, "end_chapter": 44,
                  "end_verse": 26, "numbering": "kjv", "fit": "…"}],
   "cue": "Ճաշու սաղ. ԽԴ. Աստուած ականջօք. Բղխեաց սիրտ իմ. Աստուած մեր ապաւէն"},
  {"…": "Psalms 44.1-18, the same cue"}, {"…": "Psalms 45.1-12, the same cue"},
  {"book": "Psalms", "start_chapter": 64, "start_verse": 2, "end_chapter": 64, "end_verse": 2,
   "citation": "Psalms 64.2", "printed": "Psalms 64.2", "kind": "psalm", "extent": "verse",
   "…": "…", "cue": "Սաղ. ԿԴ. Քեզ վայել է"}]
```

## 2. The extent of a sung psalm

**Default:** serve what is sung.

1. **A psalm the print says is said whole** («լման ասա»), and **the Eastertide course**
   (p484.023–026): the whole psalm, `extent: "whole"`. The psalm's whole verse range is the
   1895's, title included.
2. **Any other cue:** the liturgical verse, `extent: "verse"`. Its bounds come from the Ճաշոց's
   printed text for that cue (at that day, or at the same cue elsewhere in the Ճաշոց), mapped
   to 1895 verses with `mid_verse` flags: «Պատուական է» is 115:15-16, `end`; «Տէր որպէս
   զինու» is 5:13, `start`.
3. **A psalm the print bounds** («մինչեւ ցայն տեղին թէ՝ Բացէք ինձ զդրունս», Great Friday
   night's Ps 117 up to v. 19, p477.068–070): that span, `extent: "part"`.
4. **Where the Ճաշոց prints no text for the cue, or prints another psalm** (Dec 10: the print
   has Ps 5, the Ճաշոց Ps 149, #88's J1): the verse the incipit begins, #88's decision 3.
   Decision 1 keeps the print's psalm, so the Ճաշոց cannot give its extent.

The print gives only the incipit, so the Ճաշոց is not contradicting it here: it clarifies
where the print is silent, the role decision 1 gives it. This is the role the Ճաշոց already
plays in IR-20 and IR-21. Those two were registered as inferred rules because there the
Ճաշոց's excerpts depart from a span the print states. Here the print states no span, so this
is a sourcing convention, recorded in this doc and in the register's `note`. It is not an
inferred rule. About 90 distinct cues need their extent read from the Ճաշոց, with the image
where the draft is unclear: a reviewer's afternoon, not a project.

The alternatives were the cue verse only (2.2.0's rule, which drops half of «Պատուական է»'s
sung text) and the whole psalm everywhere (which would serve 27 verses where one is sung).

## 3. Cues naming several psalms

**Default:** each psalm is its own `Psalms` entry and its own `psalm` item, in the cue's
order, just before Acts. Each has `extent: "whole"`. No group key is needed: the shared `cue`
and their adjacency in the items show they are one cue.

What is sung is set by the print (finding 1): three whole psalms, the psalter in course from
Easter's Midday to Pentecost. The Ճաշոց prints only the first psalm's opening verse and the
other two by incipit (Ճաշոց PDF p282.010–014, p329.073–076, p362.053–056), so it gives no
other extent.

- **Numbers.** The cue's number is its first psalm's. Where a printed number disagrees with the
  incipits, the words win, as for P1–P10, and the course confirms it: P10 (p487.092, ԻԷ for
  ԻԵ) and P11 (p489.044, ԽԴ for ԽԳ).
- **The guard.** Each printed day's course should continue where the previous printed day's
  ended. `tests/test_psalms.py` checks it (`TestTheEastertideCourse`): in the book's order,
  from Easter Monday (p484.027) to Pentecost (p497.045), the course runs from Ps 1 to Ps 151
  with no break. The Ascension is part of it: «ՃԺԸ. Երանեալ են. Բաժին իմ. Արարի իրաւ. Ի
  նեղութեան. Համբարձի» (p503.041–042) names Ps 118 by its sections, then 119 and 120,
  between the Wednesday's 115–117 (p494.070–071) and the Friday's 121–123 (p498.013–015).
  A cue's number is its first psalm where the incipits loosely open the next psalms or name
  later sections of the same one.
- The Great Friday night's «երեք փոխ սաղմոս» (p477.013–016, Ps 2–4, with a sung verse) takes
  the same shape. Its sung verse «Իշխանք ժողովրդոց» stays in `cue`, like a refrain.

## 4. The Lenten Մեսեդի

**Default:** `kind: "mesedi"`, `extent: "verse"`, the Midday's first item, before its
readings. «Դարձո զիս տէր» (p466.084 and p468.060, p469.030, p469.086,
p470.058) resolves to **50:11** (finding 3), set by hand in the register: the words decide,
and the note gives the Ճաշոց lines. The refrain, 50:3, is in `cue`.

What the Ճաշոց prints there: «Ճաշու մեսեդի. Ծ.» and then the Մեսեդի's verse in full, with
«Փոխ, Ողորմեա ինձ Աստուած» (Ճաշոց PDF p88.020–024, image). The other weekdays' Մեսեդի also
print one verse each (§ Findings 3). On the Second Monday the Ճաշոց heads its Մեսեդի «Ծ» but
prints 70:9 (Ճաշոց PDF p98.077–079). The draft line has not been checked against the image.
The print governs either way, and on its Mondays it reads «Ծ. Դարձո զիս».

The Lenten psalm **after** the readings («Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա»,
p467.021–023, and «Սաղ. Խ. … զփոխս լման ասա», p467.039–040; #88's decision 8) is
`kind: "psalm"`, `extent: "whole"`, the Midday's last item.
"Say the psalm through" reads «փոխ» as in the course rubric (finding 1). The Ճաշոց prints the
same rubric with the psalm's opening verse (Ճաշոց PDF p90.022, p93.051–053).

## 5. The other services: scope for 3.1.0 and later

**Default for 3.1.0:** every printed psalm and Մեսեդի cue that sits inside a service
the register already gives that day, in every service. That covers the Midday, morning,
evening with its dismissal, the night, the Lamplighting and the Pre-feast Office, the Holy
Week rites and the great feasts' rites. It also covers IR-9 and the reread rubrics. The
prototype counts about 700 cue lines in Volume I (378 psalm cues before a Midday reading, 67
before a morning one, 54 before an evening one, 37 Midday Մեսեդի, 62 evening Մեսեդի before a
reading, and about 40 in the Holy Week and feast rites). One parser and one register serve
them all. The cost is in reviewing their extents, not in code.

- **Holy Week and the great feasts are in.** #88's decision 6 ("serve nothing on the great
  feasts") was about which of several psalms is "the psalm of the day". Per-service items make
  that question go away. The Crucifixion's eight psalms (said whole, each with its verse and
  refrain, p478.044–p479.040, Ճաշոց PDF p240.018–023) and the Blessing of Water's Ps 28
  (p458.003–005) need nothing new.
- **Later (3.2 or after):**
  - the Alleluia verses (about 370 lines, many with no Bible reference: «Ալէ. պահոց ՚ի ձայնէն»);
  - items in a service with no readings that day, which would add groups with no reading
    item (3.0.0 already serves one, the Sons of Thunder's morning, with only its
    non-scripture reading). Examples are the evening Մեսեդի on days whose evening has no reading (32
    cues), Holy Monday to Wednesday's Midday, and the offices printed without readings
    (Արեւագալ, Խաղաղական, Հանգստեան). The forward-compatibility rules allow this, but
    keeping 3.1.0 to the existing groups means no client meets a new group yet;
  - the Մեսեդի set by tone («Մեսե. Մարտիրոսաց ՚ի ձայնէն», p507.011), resolved through `Mode`;
  - the Մեսեդի with alternatives («Մեսեդի երեք են, յաւուրն զմին ասա», p458.052; Ճաշոց PDF
    p20.032–033);
  - the Magnificat and the other canticle Մեսեդի («Մեծացուսցէ», p463.069);
  - the refrain as its own key, and hymns.
- **The carry-forward rubrics are in.** «Մինչեւ ցՀամբարձումն շաբաթ երեկոյեան սաղմոսքն սոքա
  են» (p486.043–044) sets the Saturday evening psalms until Ascension. It is a printed
  rubric, entered like a `reread` row.

## 6. Build and test plan

### Rewrite, don't rebase

`feat/psalm-of-the-day` (4547df2, built on 2.2.0) is a standalone script with its own bridge:
the readings, through an out-of-repo `table.json`, then anchor heuristics and a walker that
tracks the hours. 3.0.0 already does each of those steps better: `dev/print_pass` loads the
book text, its `events` already find psalm cues (for the Andastan), the register places each
printed line in a service, and `pair_day` pairs every kind of day with its printed days. So:

- **Keep from the branch:** the cue parser and resolver (`parse_cue`, `norm`, `numeral`,
  `confusable_variants`, the arak29 reader); the reviewed decisions of
  `dev/psalm_cue_review.tsv` (overrides B1 and B2, P1–P10); the IR-9 entry; and the
  doc's discrepancy register (P, B, J, C). These move into the new files.
- **Replace:** the bridge and the hour walker (by the register), the `ObservanceIds`-and-weekday
  unanimity keying (by the 3.0.0 projection's key), the KJV mapping from arak29's English
  column (by `align_witness`'s witnesses and `align`'s cell format), `armenian_lectionary/psalms.py`
  and `GET /psalms` (by `Psalms` and the `psalm` items in the one response), and `hour: "jashoo"` (by
  the service ids).
- **The branch stays as it is** until 3.1.0's build merges, for reference. Its worktree is
  kept, as instructed. Whether to delete the branch afterwards is the maintainer's call.

### Registers and projections

| File | What |
|---|---|
| `docs/sources/psalm-cues.tsv` (new) | One row per (printed cue line, psalm): the cue as printed, kind, printed number, incipit, the verse by the words, extent, the Ճաշոց line its sung text comes from, the refrain's verse, the served range, and `kjv` / `kjv_fit` / `ne` / `ne_fit` in `print-alignment.tsv`'s cell format, plus `check` and `note`. Written by `python -m dev.print_pass.psalms --draft`; reviewed by hand; `check` confirmed or decided is kept on a redraft. |
| `docs/sources/reading-services.tsv` | Gains psalm rows by printed line, beside the reading rows, so a psalm's service, part, hour and rubric come from the same rules (#88's comment). Two new columns: `item` (`psalm`; empty for a reading) keeps them apart, and `at` gives the reading row of the psalm's day and service it is sung by: `before LINE` (the first reading after the cue) or `after LINE` (none follows: the last before it), `LINE` a reading row's line or `RUBRIC of LINE` for a reading a rubric reads again. `pair_day` pairs readings only, then takes the psalm rows of the printed days it chose. |
| `armenian_lectionary/data/reading_services.json` | Gains a top-level `psalms` list beside the reading rules, in printed order: `{psalm, service, part, basis, at: [citation, nth], where}`, `psalm` an entry id of `psalm_cues.json`, `at` the served citation of the entry it is sung by and its occurrence among the day's entries, `where` `before` or `after` it, and the conditions (`any`, `all`, `none` on `ObservanceIds`) that pick out the kinds of day that sing it. The reading rules' key is unchanged (served citations and `ObservanceIds`). |
| `armenian_lectionary/data/psalm_cues.json` (new) | The cue rows the runtime serves: ranges, `printed`, `mid_verse`, alignment per language, kind, extent and cue. |

#88's decision 4 still holds: the psalm comes from the paired printed day and its own printed
line, not from the readings. The readings only pick the printed day, as they already do for
`Services`. So a printed day no kind of day is paired with (another printing of its proper
is) sings nothing, as its readings are not served from it: its psalm rows are in the
register and on no day.

### IR-9

IR-9 was adopted 2026-12-11. Its entry existed only on the old branch; the build PR adds it
to `inferred-rules.md`, restated on 3.0.0's ids: `nativity_fast_day_N` is unchanged by #142, and
IR-22's numbered sets do not change the weekday. It is applied at runtime, by
`engine._serve_psalms`, from the date's weekday: on a Nativity-fast Monday to Friday whose
Midday has no psalm once the printed ones are placed, the weekday's psalm heads the Midday,
with `basis: "inferred"`. Not in the pairing, like `ir16` and `ir17`: a kind of day of the
Nativity fast (its readings and ids) is not one weekday (6 of the 32 in 1924–2532 fall on
more than one). The Ճաշոց prints the same «սաղմոս ըստ աւուր
պատշաճին» (Ճաշոց PDF p804.041–042 = p549.035–037), so it settles nothing, and IR-9 stays
inferred.

### Guards and tests

- **Reproduce.** `--check-draft` (with the book text) and `--check` (the projections, without
  it), as for the other registers. The reading register's own tests
  (`tests/test_reading_services.py`, `TestTheRegister`) take its reading rows only (`item`
  empty); the psalm rows are checked by `tests/test_psalms.py`.
- **Every printed cue is accounted for.** Each psalm or Մեսեդի cue in a service with readings
  is a register row with a service, or is listed in a `DECLINED` with its reason (an
  Alleluia, a tone-set Մեսեդի, a service with no readings that day).
- **The own-day guard, for psalm rows.** `own_days` checks that every psalm row is served on
  every kind of day its printed day owns, the check that caught John 21.1-14 on 20 of 609
  days. The `displaced` check covers psalm rows too.
- **The shape.** On every day of 1924–2532, in both languages:
  - dropping the `psalm` items from every group gives 3.0.0's `items` exactly: psalms are
    only inserted;
  - each `psalm` item's `index` is valid, and every `Psalms` entry is reached from some item;
  - `Psalms` holds no reading, and `ReadingsRefs` no psalm;
  - the `cue` is the same in both languages, and the `alignment` numbering follows the
    language.
- **Structure checks**, each a cheap catch for a wrong hour:
  - an ordinary Sunday's Midday psalm is 64:2, and each exception is a feast with its own;
  - the Eastertide course runs on without a gap or a repeat;
  - the Lenten weekdays' Մեսեդի are Ծ, ՃԻԷ, ԼԷ, Հ, ՃԺԸ (p466.084–p467.034);
  - IR-9's days carry the weekday's psalm, and no other day does.
- **Pins.** The branch's December and August 2026 days, carried over as pins of our own output.
  They were checked once against the Companion and are not fetched again.
- **Alignment.** The Septuagint's split and joined psalms get two ranges, and verse bounds are
  checked against `tests/data/*_verse_counts.json`.

### What would be served (2001–2027, 9,861 days)

From the 2.2.0 build (measured), and the prototype on 3.0.0's pairing (estimated):

| Midday | 2.2.0 build | 3.1.0 |
|---|---:|---:|
| A printed Midday psalm | 7,368 | served, with the sung verse's extent |
| The Nativity fast (IR-9) | 118 | served |
| An Eastertide course cue (three psalms) | 1,097 | served: three whole psalms, plus Ps 64 before the Epistle |
| A Lenten Midday Մեսեդի | 739 | served |
| Great feasts and Holy Week | 351 | served where the print gives a Midday psalm; Holy Monday to Saturday print none |
| A cue naming no psalm verse (Luke 1.76; «Դարձո զիս») | 54 | served: Luke 1:76 as a `Psalms` entry of the book Luke, which the doc's rules allow ("whatever its book"), and 50:11 |
| The entry not found (Juliana and Basilla; the 23rd day of Lent) | 54 | expected served: `pair_day` replaces the bridge (to be measured) |
| Observances disagree (Feb 13 in Lent) | 4 | expected served: the pairing's key includes the readings |
| No readings | 76 | nothing (3.0.0 counts 102 days with no readings) |

| Days with a psalm item, by service (prototype estimate) | Days | Of which |
|---|---:|---|
| `midday` | 9,310 | 986 with a Մեսեդի; 27 with a psalm said whole |
| `evening` | 1,782 | 1,674 with a Մեսեդի before a reading |
| `morning` | 1,656 | 135 with a psalm said whole |
| `lamplighting` | 54 | |
| Holy Week rites (`absolution_of_penitents`, `washing_of_feet`, `crucifixion`, `burial`, `night`) | 27 each | the Crucifixion's 8 psalms said whole |
| `blessing_of_water`, `blessing_of_grapes`, `elevation_of_the_cross` | 27 each | |
| Days with readings and no Midday item | 449 | the Nativity fast (IR-9 fills it), Holy Week, Jan 5, and the days whose Midday re-reads the morning's psalm («Սաղմոս, Գիրք եւ Աւետարան առաւօտեանն է»), which the prototype left out and 3.1.0 serves |
| Days with readings and no psalm item at all | 90 | |

The prototype counts cues, not psalms. It places a cue by the next reading's service, not by
the rubric state machine, and it does not apply IR-9 or the rereads. The build prints the real
table, and the build PR reports it.

### Order of work

1. This note.
2. The register and build PR: `dev/print_pass/psalms.py`, `psalm-cues.tsv`, the psalm rows in
   `reading-services.tsv`, IR-9's entry, the guards. No served change.
3. The serving PR: `Psalms` and the `psalm` items in `compute_armenian_lectionary`, the README, the
   CHANGELOG, the services doc's "Not served yet" table, and the reserved-names test, which
   then allows `Psalms` at the top level only (still not as a key of a group or an item).
4. The 3.1.0 release, on the maintainer's explicit OK.

## Defaults the build will follow

The shape is settled. What 3.1.0 still has to fix is the content of a `Psalms` entry and how
the build finds the psalms. Neither is a decision for the maintainer: each item below is a
default the build follows unless told otherwise.

- **A `Psalms` entry (§1):** `ReadingsRefs`' keys plus `kind` (`psalm`, `mesedi`), `extent`
  (`verse`, `part`, `whole`) and `cue`. `printed` is the verse the incipit begins. One entry
  per printed item, and a reread points at the same entry. The refrain stays in `cue`. No
  `source` key. `Psalms` is served on every day, `[]` where there is none.
- **How the build finds psalms (§6):** the cue parser carried over from the old branch, run
  on `dev/print_pass`'s events. Each psalm or Մեսեդի cue becomes a row of `psalm-cues.tsv`
  and a psalm row of `reading-services.tsv`, placed in its service by the same rubric rules
  as the readings. `pair_day` takes the psalm rows of the printed days it pairs with each
  kind of day, and IR-9 is applied at runtime, by the date's weekday.
- **Scope (§5):** every printed psalm and Մեսեդի cue inside a service the register already
  gives that day, in every service (Holy Week and the great feasts' rites included), plus
  IR-9, the reread rubrics and the carry-forward rubric (p486.043–044). Later: the Alleluia,
  items in services without readings that day, tone-set, alternative and canticle Մեսեդի,
  refrains and hymns.
- **Extent (§2):** whole where the print says «լման ասա», and for the Eastertide course; the
  printed span where the print bounds a psalm; otherwise the Ճաշոց's printed sung verse,
  mapped to 1895 verses with `mid_verse`; failing that, the verse the incipit begins.
  Recorded as a sourcing convention, not an inferred rule.
- **Eastertide (§3):** three whole psalms, three items, just before Acts, by the course
  rubric (p484.023–027). P10 and the new P11 (p489.044, ԽԴ for ԽԳ) are read by the words and
  the course, and C4 is closed.
- **The Lenten Մեսեդի (§4):** «Դարձո զիս տէր» = Ps 50:11 (set by hand, from Ճաշոց PDF
  p88.021–024), `kind: "mesedi"`, `extent: "verse"`. The Lenten Wednesday and Friday psalm
  after the readings is `whole`, the Midday's last item.
- **Luke 1.76** («Սաղ. Դու մանուկ մարգարէ», p460.063): a `Psalms` entry of the book Luke,
  `kind: "psalm"`, since the Ճաշոց prints Luke 1:76 there (Ճաշոց PDF p43.040–042).
- **The build (§6):** a rewrite on `dev/print_pass`, carrying over the cue parser and the
  reviewed decisions; `psalm-cues.tsv` with alignment columns; psalm rows in
  `reading-services.tsv` with an `item` column; psalm entries in the `reading_services.json`
  projection; `psalm_cues.json`. `psalms.py` and `GET /psalms` are dropped, and the old
  branch stays unchanged until the build merges.
- **IR-9:** carried over as adopted, its entry added in the build PR restated on 3.0.0's ids,
  and applied at runtime by the date's weekday with `basis: "inferred"`.
- **Guards (§6):** reproduce, every cue accounted for, the own-day guard and `displaced` for
  psalm rows, the shape invariants (psalms only inserted into 3.0.0's items), the structure checks
  (Sundays, the course, the Lenten cycle, IR-9), the pins, and the alignment bounds.
