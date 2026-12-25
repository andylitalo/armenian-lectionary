# Serving the psalms (3.1.0, issue #88): design

> **Source / provenance:** Տօնացոյց (*Tōnats'oyts'*, 1915), Volume I, pp. 457–551, quoted
> from the grabar-ocr Phase 11 book-wide text (`book.bookwide.txt`); **p484.023** is page 484,
> line 23 of that text. The Ճաշոց (Jerusalem, 1967) is cited by **Ճաշոց PDF pNNN.LLL**, the
> page and line of its unchecked machine draft. Lines marked "(image)" were read on the page
> image. The Ճաշոց is private: this file names its lines and quotes at most a few words.
> Verse numbers are the 1895 Grabar Bible's (arak29), mapped by the words.
>
> **Status:** proposed 2026-12-25, for the maintainer to approve before any code. Nothing
> here is built. It builds on issue #88's decisions and on its comment of 2026-12-22 (a
> top-level `Psalms` list, an ordered key per service, psalm rows in
> `reading-services.tsv`).

Issue #88 records what is decided: IR-9 is adopted; psalms are a layer of their own, keyed by
the day and the hour; one list item per sung psalm; a new hour or a Մեսեդի is a new item, not
a new field. The 1915 Տօնացոյց governs; the Ճաշոց only clarifies where the print is silent
or unclear (#88 decision 1). This note settles what #88 left open, with a recommendation for
each, and ends with numbered decisions.

## What was sampled

**The print** (`book.bookwide.txt`): the Lenten Midday cues (p466.081–p470.080), the Easter
Sunday and Easter week Midday cues (p484.019–p485.090), every Eastertide Midday cue
(p485.004–p494.070), the Great Friday night and Crucifixion (p477.005–040, p478.030–093),
Holy Monday (p473.077–p474.012), Theophany's Blessing of Water (p458.001–012) and the
Nativity fast (p549.030–045). The line images of p489.044 and p489.047 were read.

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

## 1. The item shape

### 1a. Where psalms go: a top-level `Psalms` list and a per-service `order`

**Recommendation:** what #88's comment chose. A top-level `Psalms` list holds one entry per
psalm item of the day, shaped like `ReadingsRefs`. Each `Services` group gains `order`, the
service's sequence of readings and psalms. `Services[].psalms` is not used; it stays
reserved.

- `Psalms` beside `ReadingsRefs`: an entry says what is sung, as a `ReadingsRefs` entry says
  what is read. Like `ReadingsRefs`, it does not say where.
- `order` beside `readings`: it says where. It is the key that the forward-compatibility rules
  reserve for "a service's full order"
  ([services doc](tonatsooyts-reading-services.md#forward-compatibility)). Hymns, the
  Alleluia and rubrics later join it as new item kinds. The psalm items arrive first.
- **Not `Services[].psalms`.** A `psalms` list with a `before` position (proposed in the
  3.0.0 release review) cannot place an item that precedes no reading. Two examples
  are the Eastertide evening Մեսեդի between the first Gospel and the dismissal
  (p489.053–059) and the Lenten psalm after the readings. `order` places both. Serving both
  keys would be two mechanisms for one fact.
- **`readings` is unchanged.** The client loop over `s["readings"]` stays right, and a client
  that wants no psalms never reads `order`.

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
   "…": "…", "cue": "Սաղ. ԿԴ. Քեզ վայել է"}],
"Services": [
  {"id": "midday", "name": "Midday Office", "hour": null,
   "readings": ["…unchanged: Acts 9.23-31, 1 Peter 2.1-10, John 2.23-3.12…"],
   "order": [{"psalm": 0, "part": null, "basis": "rubric", "for": [0]},
             {"psalm": 1, "part": null, "basis": "rubric", "for": [0]},
             {"psalm": 2, "part": null, "basis": "rubric", "for": [0]},
             {"reading": 0},
             {"psalm": 3, "part": null, "basis": "rubric", "for": [1]},
             {"reading": 1},
             {"reading": 2}]}]
```

(The Third Sunday of Eastertide, 2026-04-19, p489.043–052, trimmed. The Gospel has no psalm:
the Alleluia before it, p489.049–050, is not served in 3.1.0, but it still ends the second
psalm's `for`. Easter is 2026-04-05, and the course starts at Easter's Midday, so the 14th
day after it starts at Ps 3·14+1 = 43.)

### 1b. The `order` items

| Item | Keys | Meaning |
|---|---|---|
| a reading | `reading` | Its position in this group's `readings`, not an index into `ReadingsRefs`, since one index can occur twice in a group (Palm Sunday evening's John 12.12-23). |
| a psalm | `psalm`, `part`, `basis`, `for` | `psalm` is an index into `Psalms`. `part` and `basis` mean what they mean on a reading: the named section, and what sets the service (`rubric`, `items`, `default`, `reread`, `inferred`). `for` lists the positions in `readings` the psalm goes with. |

**Every position of `readings` appears in `order` exactly once, in `readings`' order.** An
`order` item has exactly one of `reading` or `psalm`. Later kinds come as a new key on an item
(`hymn`, `alleluia`, `rubric`), and a client skips an item whose kind it does not know.
`order` is present on every group that has a psalm. On a group without one it is left out,
so a group with no psalm item is served exactly as in 3.0.0.

**Recommendation:** name the key `order`, which is reserved already (and tested as served
nowhere). A group that has psalms always has `order`; one that has none leaves it out, so
reading `readings` alone stays complete.

### 1c. Which readings a psalm is `for`

**Recommendation:** a psalm is `for` the readings after it, in its service, up to the next
psalm, Մեսեդի or Alleluia the print gives in that service, or up to the service's end. Three
cases follow:

- An ordinary Midday: the psalm is `for` the Old Testament readings and the Apostle. It is not
  for the Gospel, which has the Alleluia.
- Eastertide: each of the three course psalms is `for` Acts, and Ps 64 is `for` the Catholic
  Epistle (p489.044–050). The evening dismissal psalm is `for` the dismissal Gospel.
- A psalm with no reading after it before the next boundary has `for: []`. Examples are the
  Lenten Wednesday and Friday psalm after the readings, and a Մեսեդի followed by a hymn.

The Alleluia is not served in 3.1.0, but the build still reads it as a boundary, so `for`
stays right when the Alleluia is served later. The rule is the print's own sequence, so it is
not an inferred rule.

### 1d. A `Psalms` entry

The keys are `ReadingsRefs`' keys, with the same meaning and the same language rules, plus
three new ones:

| Key | Value |
|---|---|
| `book`, spans, `citation`, `ranges` | The served extent ([§2](#2-the-extent-of-a-sung-psalm)), in the 1895's numbering, which for the psalms is the Septuagint's. A Psalms title counts as a verse, as in arak29: Ps 64:2 is the KJV's 65:1. |
| `printed` | The verse the print's incipit begins, read by the words, with a misprinted number read as meant (P1–P11). For the Eastertide course, the opening verse of each psalm. |
| `mid_verse` | As in `ReadingsRefs`: `start`, `end` or `inner` where the sung text starts or ends inside a verse (115:15-16 is `end`). |
| `alignment` | As in `ReadingsRefs`: the KJV's ranges under `en`, Nor Ejmiatsin's under `hy`, each with its own `fit`. A psalm the Septuagint splits or joins (LXX 9, 113, 114–115, 146–147) gets two ranges. |
| `kind` | `psalm` or `mesedi`. Values may grow (`alleluia` later). |
| `extent` | `verse` or `whole`. Values may grow. |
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
- `Psalms` holds no reading, and `ReadingsList`, `ReadingsRefs` and `readings` hold no psalm
  (the 3.0.0 promise).

## 2. The extent of a sung psalm

**Recommendation:** serve what is sung.

1. **A psalm the print says is said whole** («լման ասա»), and **the Eastertide course**
   (p484.023–026): the whole psalm, `extent: "whole"`. The psalm's whole verse range is the
   1895's, title included.
2. **Any other cue:** the liturgical verse, `extent: "verse"`. Its bounds come from the Ճաշոց's
   printed text for that cue (at that day, or at the same cue elsewhere in the Ճաշոց), mapped
   to 1895 verses with `mid_verse` flags: «Պատուական է» is 115:15-16, `end`; «Տէր որպէս
   զինու» is 5:13, `start`.
3. **Where the Ճաշոց prints no text for the cue, or prints another psalm** (Dec 10: the print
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

**Recommendation:** each psalm is its own `Psalms` entry and its own `order` item, in the
cue's order. Each has `extent: "whole"` and the same `for` (Acts). No group key is needed:
the shared `cue` and their adjacency in `order` show they are one cue.

What is sung is set by the print (finding 1): three whole psalms, the psalter in course from
Easter's Midday to Pentecost. The Ճաշոց prints only the first psalm's opening verse and the
other two by incipit (Ճաշոց PDF p282.010–014, p329.073–076, p362.053–056), so it gives no
other extent.

- **Numbers.** The cue's number is its first psalm's. Where a printed number disagrees with the
  incipits, the words win, as for P1–P10, and the course confirms it: P10 (p487.092, ԻԷ for
  ԻԵ) and P11 (p489.044, ԽԴ for ԽԳ).
- **The guard.** Each printed day's course should continue where the previous printed day's
  ended. The build checks this and reports any break for review. A break would be a printed
  day that interrupts the course, or the Ascension's.
- The Great Friday night's «երեք փոխ սաղմոս» (p477.013–016, Ps 2–4, with a sung verse) takes
  the same shape. Its sung verse «Իշխանք ժողովրդոց» stays in `cue`, like a refrain.

## 4. The Lenten Մեսեդի

**Recommendation:** `kind: "mesedi"`, `extent: "verse"`, an `order` item before the Midday
readings, `for` them. «Դարձո զիս տէր» (p466.084 and p468.060, p469.030, p469.086,
p470.058) resolves to **50:11** (finding 3), set by hand in the register: the words decide,
and the note gives the Ճաշոց lines. The refrain, 50:3, is in `cue`.

What the Ճաշոց prints there: «Ճաշու մեսեդի. Ծ.» and then the Մեսեդի's verse in full, with
«Փոխ, Ողորմեա ինձ Աստուած» (Ճաշոց PDF p88.020–024, image). The other weekdays' Մեսեդի also
print one verse each (§ Findings 3). On the Second Monday the Ճաշոց heads its Մեսեդի «Ծ» but
prints 70:9 (Ճաշոց PDF p98.077–079). The draft line has not been checked against the image.
The print governs either way, and on its Mondays it reads «Ծ. Դարձո զիս».

The Lenten psalm **after** the readings («Սաղ. Ծ. Ողորմեա ինձ աստուած. զփոխն լման ասա»,
p467.021–023, and «Սաղ. Խ. … զփոխս լման ասա», p467.039–040; #88's decision 8) is
`kind: "psalm"`, `extent: "whole"`, with `for: []`, the last item of the Midday's `order`.
"Say the psalm through" reads «փոխ» as in the course rubric (finding 1). The Ճաշոց prints the
same rubric with the psalm's opening verse (Ճաշոց PDF p90.022, p93.051–053).

## 5. The other services: scope for 3.1.0 and later

**Recommendation for 3.1.0:** every printed psalm and Մեսեդի cue that sits inside a service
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
  - items in a service with no readings that day, which would add groups with empty
    `readings`. Examples are the evening Մեսեդի on days whose evening has no reading (32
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
  and `GET /psalms` (by `Psalms` and `order` in the one response), and `hour: "jashoo"` (by
  the service ids).
- **The branch stays as it is** until 3.1.0's build merges, for reference. Its worktree is
  kept, as instructed. Whether to delete the branch afterwards is the maintainer's call.

### Registers and projections

| File | What |
|---|---|
| `docs/sources/psalm-cues.tsv` (new) | One row per (printed cue line, psalm): the cue as printed, kind, printed number, incipit, the verse by the words, extent, the Ճաշոց line its sung text comes from, the refrain's verse, the served range, and `kjv` / `kjv_fit` / `ne` / `ne_fit` in `print-alignment.tsv`'s cell format, plus `check` and `note`. Written by `python -m dev.print_pass.psalms --draft`; reviewed by hand; `check` confirmed or decided is kept on a redraft. |
| `docs/sources/reading-services.tsv` | Gains psalm rows by printed line, beside the reading rows, so a psalm's service, part, hour and rubric come from the same rules (#88's comment). A new `item` column (`psalm`; empty for a reading) keeps them apart: `pair_day` pairs readings only, then takes the psalm rows of the printed days it chose. |
| `armenian_lectionary/data/reading_services.json` | The projection's entries gain psalm entries in book order: the cue row, service, part, basis and `for`. The key is unchanged (served citations and `ObservanceIds`). |
| `armenian_lectionary/data/psalm_cues.json` (new) | The cue rows the runtime serves: ranges, `printed`, `mid_verse`, alignment per language, kind, extent and cue. |

#88's decision 4 still holds: the psalm comes from the paired printed day and its own printed
line, not from the readings. The readings only pick the printed day, as they already do for
`Services`.

### IR-9

IR-9 was adopted 2026-12-11, and main holds its number («IR-9 is held by the psalm-of-the-day
work», `inferred-rules.md`). Its entry exists only on the branch. The build PR adds it to
`inferred-rules.md`, restated on 3.0.0's ids: `nativity_fast_day_N` is unchanged by #142, and
IR-22's numbered sets do not change the weekday. It is applied as a post-pairing pass, like
`ir16` and `ir17`, which adds the weekday's Midday psalm to a Nativity-fast kind of day whose
Midday has none, with `basis: "inferred"`. The Ճաշոց prints the same «սաղմոս ըստ աւուր
պատշաճին» (Ճաշոց PDF p804.041–042 = p549.035–037), so it settles nothing, and IR-9 stays
inferred.

### Guards and tests

- **Reproduce.** `--check-draft` (with the book text) and `--check` (the projections, without
  it), as for the other registers.
- **Every printed cue is accounted for.** Each psalm or Մեսեդի cue in a service with readings
  is a register row with a service, or is listed in a `DECLINED` with its reason (an
  Alleluia, a tone-set Մեսեդի, a service with no readings that day).
- **The own-day guard, for psalm rows.** `own_days` checks that every psalm row is served on
  every kind of day its printed day owns, the check that caught John 21.1-14 on 20 of 609
  days. The `displaced` check covers psalm rows too.
- **The shape.** On every day of 1924–2532, in both languages:
  - `order` lists each position of `readings` exactly once and in order;
  - each `psalm` index is valid;
  - each `for` names positions after the psalm in that group;
  - `Psalms` holds no reading;
  - every `Psalms` entry is reached from some `order`;
  - `psalms` stays served nowhere;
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

1. This note: approval of the decisions below.
2. The register and build PR: `dev/print_pass/psalms.py`, `psalm-cues.tsv`, the psalm rows in
   `reading-services.tsv`, IR-9's entry, the guards. No served change.
3. The serving PR: `Psalms` and `order` in `compute_armenian_lectionary`, the README, the
   CHANGELOG, the services doc's "Not served yet" table, and the reserved-names test.
4. The 3.1.0 release, on the maintainer's explicit OK.

## Decisions for the maintainer

1. **Where psalms go.** (a) A top-level `Psalms` list plus an `order` key per service; (b) a
   `psalms` list per service with a `before` position; (c) both. **Recommend (a)**, as #88's
   comment chose: only `order` can place an item that precedes no reading.
2. **The key's name.** (a) `order`; (b) `sequence`. **Recommend (a)**: it is already reserved
   and tested as served nowhere. It is present only on groups that have a psalm.
3. **`for`.** A psalm is for the readings after it, in its service, up to the next psalm,
   Մեսեդի or Alleluia printed there (`[]` if none). **Recommend yes.**
4. **A `Psalms` entry.** `ReadingsRefs`' keys plus `kind` (`psalm`, `mesedi`), `extent`
   (`verse`, `whole`) and `cue`. `printed` is the verse the incipit begins. One entry per
   printed item, and a reread points at the same entry. The refrain stays in `cue`. No
   `source` key. **Recommend yes.**
5. **Extent.** Whole where the print says «լման ասա», and for the Eastertide course. Otherwise
   the Ճաշոց's printed sung verse, mapped to 1895 verses with `mid_verse`; failing that, the
   verse the incipit begins. Recorded as a sourcing convention, not an inferred rule.
   **Recommend yes.**
6. **Eastertide.** Three whole psalms, three items, each for Acts, by the course rubric
   (p484.023–027). P10 and the new P11 (p489.044, ԽԴ for ԽԳ) are read by the words and the
   course, and C4 is closed. **Recommend yes.**
7. **The Lenten Մեսեդի.** «Դարձո զիս տէր» = Ps 50:11 (set by hand, from Ճաշոց PDF
   p88.021–024), `kind: "mesedi"`, `extent: "verse"`. The Lenten Wednesday and Friday psalm
   after the readings is `whole`, with `for: []`. **Recommend yes.**
8. **Luke 1.76** («Սաղ. Դու մանուկ մարգարէ», p460.063): a `Psalms` entry of the book Luke,
   `kind: "psalm"`, since the Ճաշոց prints Luke 1:76 there (Ճաշոց PDF p43.040–042).
   **Recommend yes.**
9. **Scope.** 3.1.0 serves every psalm and Մեսեդի cue inside a service the register already
   gives that day, in every service (Holy Week and the great feasts' rites included), plus IR-9,
   the reread rubrics and the carry-forward rubric (p486.043–044). The Alleluia, items in
   services without readings that day, tone-set and alternative Մեսեդի, canticle Մեսեդի,
   refrains and hymns come later. Option (b) is the Midday only for 3.1.0. **Recommend the
   full scope**: it is one parser and one register, and the cost is in review.
10. **The build.** Rewrite on `dev/print_pass`, carrying over the cue parser and the reviewed
    decisions. Use `psalm-cues.tsv` with alignment columns, psalm rows in
    `reading-services.tsv` with an `item` column, psalm entries in the `reading_services.json`
    projection, and `psalm_cues.json`. Drop `psalms.py` and `GET /psalms`. Keep the old branch
    unchanged until the build merges. **Recommend yes.**
11. **IR-9.** Carry it over as adopted, add its entry in the build PR restated on 3.0.0's ids,
    and apply it as a post-pairing pass with `basis: "inferred"`. **Recommend yes.**
12. **Guards.** The ones in § Guards and tests: reproduce, every cue accounted for, the
    own-day guard and `displaced` for psalm rows, the shape invariants, the structure checks
    (Sundays, the course, the Lenten cycle, IR-9), the pins, and the alignment bounds.
    **Recommend yes.**
