# The reading cycles: the running series, Lent's courses and Cyril's catecheses

> **Source / provenance:** Տօնացոյց (*Tōnats'oyts'*, Jerusalem, 1915), Volume I, pp. 457–551,
> and the Second Volume where it places a floating week. Grabar is quoted from the grabar-ocr
> book-wide text (`book.bookwide.txt`). A line id such as **p519.041** is page 519, line 41 of
> that text: the scan page of the 1915 printing, not always the number printed on the page
> ([`scan-pages.md`](scan-pages.md)). The English renderings are ours, close to word for word.
>
> **Engine:** `armenian-lectionary` 3.0.0 (main at `a365d09`), run on every day of 1924–2532.
> Day and year counts are over that range unless a range is given. Citations are as served in
> `ReadingsRefs[].printed`: the print's numbers, with its misprints read as meant
> ([`../verification/tonatsooyts-errata.md`](../verification/tonatsooyts-errata.md)).
>
> **Status:** issue #147, milestone 3.1.0. Documentation only: nothing here changes what is
> served. It is the groundwork for #148 (a `Series` field and a `/series` catalog). §8
> measures how much of what is served falls in a series, and which skipped passages no day
> reads (`dev/reading_cycle_coverage.py`).

The Տօնացոյց does not print a list of series. It prints the days in order, and on the
days that carry a series it prints the next passage of a book. This note records which runs
of days do that, where the print shows it, and how the engine serves them today.

Each claim is labelled by its basis:

- **Printed**: a rubric says it, quoted with its line id.
- **Print order**: the print's own days give the passages in sequence. No rubric names the
  series.
- **Inferred**: the print does not say it. Inferred rules the engine follows are registered in
  [`inferred-rules.md`](inferred-rules.md); this note cites them by number.
- **Scholarship**: from outside the book. A scholarly identification is not a rubric.

The research note this file starts from (`church/docs/lectionary-reading-cycles.md`,
2026-12-21, outside the repository) was built from the engine's output. Where it goes beyond
the print, this file says so, or leaves the claim out (§7).

The engine holds no series data today. `continua_sequence.json` and `dev/build_continua.py`
were removed in 2.2.0 (#70). `second_volume_cycles.json` holds the Second Volume's saints by
Easter date, not readings. A series is served only as the readings of its days. Most come
from the validated table (`Source` `validated-table`, which serves 213,182 of the 222,434
days of 1924–2532). Some of the floating weeks come from the First Volume's rules
(`first-volume-continua`, 515 days; §1.5).

---

## 1. The year-long series: Pentecost to the Eve of Lent

### 1.1 Days and services

**Print order.** From the Monday after Pentecost to the Friday before the Bun Barekendan,
three series run together:

- an **Apostle** series: Paul's letters, Romans to Titus;
- a **Gospel** series: Matthew, then Mark, then Luke, then John;
- an **Isaiah** series, on Sundays only.

They are read at the **Midday** office (`Services` id `midday`). Each day of a series reads
the next passage:

- **Sunday**: Isaiah, the Apostle and the Gospel. Exceptions: these Sundays have propers of
  their own:
  - the First and Second Sundays after Pentecost (Elijah, p506.051; Holy Etchmiadzin,
    p508.037);
  - Vardavar (p515.001). Its Midday Gospel, Matthew 16.13-17.13 (p515.046), is the passage
    between the series' 15.39-16.12 (p513.027) and 17.21-18.4 (p516.077), so the feast fills
    the series' gap;
  - the Assumption (p523.001) and the Second Sunday of the Assumption, which reads the
    octave's second day (p524.030; its Apostle, 2 Corinthians 6.16-7.1, p524.048, lies in the
    series' gap between 5.6-18 and 7.4-16, §4);
  - the Exaltation, the Third Sunday of the Holy Cross (Varak, p535.075) and the Seventh
    (the Discovery of the Cross, p539.060).
- **Wednesday and Friday**: the Apostle and the Gospel.
- **Every weekday, Monday to Friday**, in six fast weeks: Pentecost week (p504.044–p505.093),
  the fasts of the Transfiguration (p512.086–p513.025), the Assumption (p519.077–p520.017) and
  the Holy Cross (p528.007–035), the first week of Advent (p543.053–084), and the Nativity
  fast's numbered days (p549.035–061).

The other weekday fasts carry the series only on Wednesday and Friday: St Gregory's (p510),
Varak's (p535) and St James of Nisibis's (p546). Their Monday, Tuesday and Thursday are
saints' days. Saturdays, and Monday, Tuesday and Thursday outside the fasts, read the saints.

**Engine.** 2026-06-14 (Third Sunday after Pentecost): Isaiah 1.1-15, Romans 6.12-23,
Matthew 12.1-8, all `midday`. 2026-06-17 and 06-19 (St Gregory's fast, Wednesday and
Friday): Romans 7.1-11 with Matthew 12.9-15, then Romans 7.12-25 with Matthew 12.15-21.
2026-07-06 to 07-10 (the Transfiguration fast): Romans 11.25-36 to 16.17-27 with Matthew
14.22-36 to 15.39-16.12, one pair a day.

### 1.2 The Apostle series

**Print order.** One step is one printed passage. Steps are counted on the days listed in §1.1.

| Book | First step | Last step | Steps | Where |
|---|---|---|---|---|
| Romans | 1.1-17 (p504.062) | 16.17-27 (p513.024) | 24 | Pentecost week to the Transfiguration fast |
| 1 Corinthians | 1.1-9 (p516.074) | 16.12-24 (p525.049) | 16 | after Vardavar to the first week after the Assumption |
| 2 Corinthians | 1.1-11 (p525.088) | 13.5-13 (p536.084) | 18 | the Assumption weeks to the Fourth Sunday of the Holy Cross |
| Galatians | 1.1-10 (p537.023) | 6.1-13 (p540.048) | 10 | Holy Cross weeks 4–7 |
| Ephesians | 1.1-14 (p540.069) | 6.13-24 (p542.037) | 6 | Holy Cross weeks 8–9 |
| Philippians | 1.1-11 (p542.060) | 4.8-24 (p543.005) | 2 | the Tenth and Eleventh Sundays of the Holy Cross |
| Colossians | 1.1-11 (p543.056) | 4.5-18 (p543.083) | 5 | the Advent fast, daily |
| 1 Thessalonians | 1.1-10 (p544.018) | 5.12-28 (p545.056) | 6 | Advent weeks 1–2 |
| 2 Thessalonians | 1.1-12 (p545.077) | 3.1-18 (p546.070) | 3 | Advent week 3 |
| Hebrews | 1.1-14 (p547.005) | 13.18-25 (p549.085) | 13 | Advent week 4 to the Sunday in the Nativity fast |
| 1 Timothy | 1.1-11 (p459.086) | 5.17-6.5 (p460.022) | 5 | after the Nativity octave |
| 2 Timothy | 2.3-14 (p460.027) | 4.8-22 (p465.002) | 8 | after the octave to the weeks before Lent |
| Titus | 1.1-11 (p465.026) | 3.1-15 (p465.083) | 3 | the last week before the Bun Barekendan |

- **Hebrews before the Pastorals.** The print reads Hebrews in Advent and 1–2 Timothy and
  Titus after the Nativity (print order). That this is the order of the Armenian Bible
  (Hebrews after the Pauline letters to churches) is **scholarship** (Leylegian), not
  checked here.
- **Philemon** is neither printed nor served.
- **Not every chapter is read.** Philippians has two steps (1.1-11; 4.8-24, read only in an
  eight-week Holy Cross interval, §1.5). Colossians skips 2.8-3.14. 1 Thessalonians skips
  most of chapter 3. The passages between steps that no day reads are listed in §8.2.

### 1.3 The Gospel series

**Print order.**

| Book | First step | Last step | Steps | Where |
|---|---|---|---|---|
| Matthew | 7.28-8.4 (p504.065) | 19.13-26 (p519.022) | 31 | Pentecost week to the Wednesday of the third week after Vardavar |
| Mark | 1.35-45 (p519.039) | 13.24-37 (p538.037) | 32 | that week's Friday to Holy Cross week 5 |
| Luke | 4.14-23 (p538.065) | 22.24-30 (p549.087) | 40 | the Sixth Sunday of the Holy Cross to the Sunday in the Nativity fast |
| John | 2.1-11 (p459.089) | 8.21-30 (p465.085) | 16 | after the Nativity octave to the last Friday before Lent |

The octave of the Nativity reads John 1.1-51 at the **morning** office in four steps (1.1-17,
1.18-28, 1.29-34, 1.35-51; p458.092–p459.035), and the winter series then begins at John 2.1.
That the two make one John series is **print order** only.

### 1.4 The Sunday Isaiah series

**Print order.** 31 steps, all at Midday on Sundays:

- after Pentecost (Sundays 3–6): 1.1-15 · 1.21-31 · 2.5-11 · 3.1-11;
- after Vardavar: 3.16-4.1 · 5.1-10 · 7.1-9 (the Barekendan, p519.065);
- after the Assumption: 9.8-19 · 10.12-19 (four-week years only, §1.5) · 13.1-11 (the
  Barekendan, p527.053);
- after the Holy Cross: 14.3-17 · 17.7-14 · 19.1-11 · 20.2-21.6 · 22.15-25 · 24.1-13 ·
  25.9-26.7 · 29.11-20 (eight-week years only);
- Advent: 36.1-9 · 36.22-37.11 · 37.14-38 · 38.1-8 · 40.18-31 · 41.4-14 (the Sunday among the
  great feasts, p549.025) · 51.15-52.3 (the Sunday in the fast, p549.080);
- after the Nativity: 54.1-13 · 58.13-59.7 · 62.1-11 · 61.10-62.9 (the Barekendan of the
  Catechumens, p462.038) · 63.7-18 · 63.18-64.12.

The order is canonical except in winter, where the Barekendan of the Catechumens' 61.10-62.9
follows the Third Sunday after the octave's 62.1-11 (§1.6).

### 1.5 The floating weeks

The year's length between the movable and the fixed feasts changes with Easter. The print
absorbs the change with weeks that are read in one interval or another, as the year-letter
(the Second Volume) shows. **This rule is printed.** The year-letter gives each interval's
length (below); the First Volume's rubrics name the weeks that fill it:

- **After the Nativity octave** (p459.071–076), printed: «Աստի մինչեւ ՚ի յԱռաջաւորի
  բարեկենդանն՝ միշտ ՚ի տարեգիրն տեսցես զմիջոցիդ որքանութիւնն … Նոյնպէս զկիւրակէսն,
  զչորեքշաբաթս և զուրբաթսն դոցա հանդերձ Հարցիւքն իւրեանց՝ գիր տարւոյն ցուցանէ քեզ.
  զպատճէնն աստ տեսցես։» "From here to the Barekendan of the Catechumens, always see in
  the year-letter how long this interval is … Likewise their Sundays, Wednesdays and Fridays,
  with their Harts: the letter of the year shows you; the pattern you will see here."
- **A fourth winter Sunday** (p460.052–054), printed: «Եթէ աստ ըստ ցուցանելոյ տարեգրոյն
  Չորրորդ կիւրակէ հարկաւորեսցի, տես զկնի Վարդավառի երկրորդ կիւրակէն» "If here, as the
  year-letter shows, a Fourth Sunday is needed, see the Second Sunday after Vardavar".
- **After Vardavar** (p519.041–049), printed: a fourth Sunday reads the Second Sunday after
  the octave, a fifth the Third; if a sixth is needed, the First, Second and Third Sundays
  after the octave take the places of the fourth, fifth and sixth.
- **After the Assumption** (p526.079–089), printed: «… ուտիք միջոցիս եթէ երեք շաբաթ իցէ …
  Չորրորդ կիւրակէն լինի բարեկենդան սուրբ Խաչի պահոցն. յայնժամ եւ ՚ի ներքոյ եդեալ տօնքդ
  յայլում տեղւոջ տօնին։ Իսկ եթէ չորս շաբաթ լինիցի ուտիքն, աստ յաւելու շաբաթ մի …» "If
  the meat-eating weeks of this interval are three … the Fourth Sunday becomes the Barekendan
  of the fast of the Holy Cross; then the feasts set below are kept in another place. But if
  the meat-eating weeks are four, a week is added here …"
- **After the Holy Cross** (p542.065–072), printed: «… եթէ միջոցիս ուտիքն եօթն շաբաթ իցէ,
  այս տասներորդ կիւրակէս լինի բարեկենդան Յիսնակաց պահոցն միշտ։ Իսկ եթէ ութն շաբաթ իցէ,
  աստ յաւելու շաբաթ մի տօնիւք հանդերձ, որոյ շաբաթի օրն կատարի Տօն ամենայն սրբոցն …» "If
  the meat-eating weeks of this interval are seven, this Tenth Sunday is always the
  Barekendan of the Advent fast. But if eight, a week with its feasts is added here, on whose
  Saturday the feast of All Saints is kept, and the Sunday below is called the Eleventh …"
- **Advent** (p543.046–050), printed: "the interval after St James grows and shrinks.
  Therefore keep the year-letter as your rule …"

**The length of each interval, per year letter.** Printed. Each section of the Second
Volume states four lengths, on the line of the feast that opens the interval: the days
after the Nativity («Միջոց ուտիքն վեց օր է» "the meat-eating interval is six days",
p557.007), and the meat-eating weeks after Vardavar, after the Assumption and after the
Holy Cross (that one on the line of the feast of Varak). The Easter date fixes each:

- after the Nativity: the days from January 6 to the Barekendan of the Catechumens
  (Easter−70), both counted;
- after Vardavar: the weeks from Vardavar (Easter+98) to the Assumption (the Sunday
  nearest August 15), less the Assumption's fast;
- after the Assumption: the weeks to the Exaltation (the Sunday nearest September 14),
  less the Holy Cross's fast;
- after the Holy Cross: the weeks from the feast of Varak (the Third Sunday of the Holy
  Cross) to the Sunday nearest November 18.

The sections print 127 such statements, and all but one give the length computed from the
section's Easter date:

- two agree only as read on the image: at p597.020 and p605.063 the image has «քսան»
  ("twenty"), 24 and 28 days. In grabar-ocr's book-wide run Gemini read «տասն» ("ten") and
  GPT 6.2 and Opus 5.5 «քասն» (the corrector outputs, `runs/correct/corr-*/20261204T*/`);
  the draft takes the majority «քասն», and the copy this repository reads
  (`GRABAR_BOOKWIDE`) has Gemini's «տասն» in its first column and «քասն» in both
  correctors' readings. grabar-ocr corrected both lines to «քսան» on 2026-12-29 (its
  ERRATA E7, merged in andylitalo/grabar-ocr #217, 5326fca, and in the live labeler);
- one is a misprint. Section Դ (Easter March 25) prints «երեք» "three" weeks after the
  Assumption (p565.030–031). Its own Sundays make four: a Fourth Sunday on September 2 that
  is not the Barekendan (p565.036) and a Fifth, the Barekendan of the Holy Cross fast, on
  September 9 (p565.050). It is registered in
  [`../verification/tonatsooyts-errata.md`](../verification/tonatsooyts-errata.md) §2.

Where a section states no length, the column gives the computed one. Section Ք covers
January and February of a leap year with Easter April 25 only.

| Letter | Easter (Julian) | After the Nativity (days) | After Vardavar (weeks) | After the Assumption (weeks) | After the Holy Cross (weeks) |
|---|---|---|---|---|---|
| Ա | 3/22 | 6 (p557.007) | 6 (p558.010–011) | 3 (p558.092) | 7 (p559.024–025) |
| Բ | 3/23 | 7 (p560.025) | 6 (p561.002–003) | 3 (p561.009–010) | not stated (7) |
| Գ | 3/24 | 8 (p562.004–005) | 6 (p562.049–050) | 3 (p562.064–065) | 7 (p563.019–020) |
| Դ | 3/25 | 9 (p564.016) | 5 (p564.054–055) | **3** (p565.030–031; 4 by the dates) | 7 (p565.067) |
| Ե | 3/26 | 10 (p566.057) | 5 (p567.016–017) | 4 (p567.059–060) | not stated (7) |
| Զ | 3/27 | 11 (p568.072–073) | 5 (p569.025–026) | 3 (p569.069–070) | 8 (p570.009–010) |
| Է | 3/28 | 12 (p571.005–006) | 5 (p571.041–042) | 3 (p572.010–011) | 8 (p572.032–033) |
| Ը | 3/29 | 13 (p573.039–040) | 5 (p573.069–070) | 3 (p574.050–051) | 7 (p574.073) |
| Թ | 3/30 | 14 (p575.063–064) | 5 (p576.014–015) | 3 (p576.067–068) | not stated (7) |
| Ժ | 3/31 | 15 (p577.057–058) | 5 (p578.021–022) | 3 (p578.060–061) | 7 (p578.078) |
| Ի | 4/1 | 16 (p580.004–005) | 4 (p580.039–040) | 4 (p581.002–003) | 7 (p581.036–037) |
| Լ | 4/2 | 17 (p582.020–021) | 4 (p582.051–052) | 4 (p583.012–013) | not stated (7) |
| Խ | 4/3 | 18 (p584.020–021) | 4 (p584.055–056) | 3 (p585.021–022) | 8 (p585.044–045) |
| Ծ | 4/4 | 19 (p586.045–046) | 4 (p587.009–010) | 3 (p587.038–039) | not stated (8) |
| Կ | 4/5 | 20 (p588.028–029) | 4 (p589.002–003) | 3 (p589.033–034) | 7 (p589.057–058) |
| Հ | 4/6 | 21 (p590.059–060) | 4 (p591.028–029) | 3 (p591.055–056) | not stated (7) |
| Ձ | 4/7 | 22 (p592.056–057) | 4 (p593.030–031) | 3 (p593.070–071) | 7 (p594.006–007) |
| Ղ | 4/8 | 23 (p595.004–005) | 3 (p595.050–051) | 4 (p595.062–063) | 7 (p596.036–037) |
| Ճ | 4/9 | 24 (p597.019–020) | 3 (p597.068–p598.001) | 4 (p598.014–015) | not stated (7) |
| Մ | 4/10 | 25 (p599.029–030) | 3 (p599.065–066) | 3 (p600.016–017) | 8 (p600.037) |
| Յ | 4/11 | 26 (p601.041–042) | 3 (p602.019–020) | 3 (p602.034–035) | not stated (8) |
| Ն | 4/12 | 27 (p603.028–029) | 3 (p604.019–020) | 3 (p604.040–041) | 7 (p604.064–065) |
| Շ | 4/13 | 28 (p605.062–063) | 3 (p606.043–044) | 3 (p606.062–063) | not stated (7) |
| Ո | 4/14 | 29 (p607.060–061) | 3 (p608.043–044) | 3 (p608.061–062) | 7 (p608.081–082) |
| Չ | 4/15 | 30 (p610.004–005) | 2 (p611.002–003) | 4 (p611.017–018) | 7 (p611.053–054) |
| Պ | 4/16 | 31 (p612.037–038) | 2 (p613.023–024) | 4 (p613.036–037) | not stated (7) |
| Ջ | 4/17 | 32 (p614.052–053) | 2 (p615.060–061) | 3 (p615.078–079) | 8 (p616.017) |
| Ռ | 4/18 | 33 (p617.014–015) | 2 (p618.009–010) | 3 (p618.025–026) | not stated (8) |
| Ս | 4/19 | 34 (p619.011–012) | 2 (p620.019–020) | 3 (p620.039–040) | 7 (p620.063–064) |
| Վ | 4/20 | 35 (p622.005) | 2 (p623.014–015) | 3 (p623.032–033) | not stated (7) |
| Տ | 4/21 | 36 (p624.026–027) | 2 (p625.040–041) | 3 (p625.057–058) | 7 (p625.078) |
| Ր | 4/22 | 37 (p627.004–005) | 1 (p628.044–045) | 4 (p628.057–058) | 7 (p629.010) |
| Ց | 4/23 | 38 (p630.004–005) | 1 (p631.020–021) | 4 (p631.034–035) | not stated (7) |
| Ւ | 4/24 | 39 (p632.049–050) | 1 (p633.073–074) | 3 (p633.084–085) | 8 (p634.024) |
| Փ | 4/25 | 40 (p635.023–024) | 1 (p636.053–054) | 3 (p636.063–064) | not stated (8) |
| Ք | 4/25, leap | 41 (p638.005–006) | – | – | – |

**Engine.** The engine computes the same lengths from the Gregorian Easter date and the
fixed feasts (`engine.anchors`), so a year whose Easter falls on the month-day of a
section has that section's lengths; in a leap year the winter interval is one day longer,
the next section's. In each of the 609 years of 1924–2532 the floating weeks follow these
lengths:

- the Sundays after Vardavar read the octave's borrowed Sundays (Isaiah 54.1-13,
  58.13-59.7, 62.1-11) in exactly the years whose interval is longer than three weeks, one
  for each week over three;
- the Assumption's Fourth Sunday (Isaiah 10.12-19) is read in exactly the four-week years;
- the Eleventh Sunday of the Holy Cross (Isaiah 29.11-20) is read in exactly the
  eight-week years;
- before the Barekendan of the Catechumens a winter has 0 to 4 Sundays after the octave
  (137, 140, 139, 157 and 36 years). The first three read the octave's First to Third
  Sundays; a Fourth reads the Second Sunday after Vardavar (Isaiah 3.16-4.1), as p460.052–054
  says.

The weeks that move, and where the engine reads them. Days are the days in 1924–2532 that
read the row's Sunday, or, on a row of weekdays, its Wednesday and its Friday:

| Week (printed at) | Sunday · Wednesday · Friday | Read as | Days |
|---|---|---|---|
| Second after the octave (p460.012–030) | Isaiah 58.13-59.7, 1 Timothy 4.12-5.10, John 3.13-21 · 1 Timothy 5.17-6.5, John 3.22-36 · 2 Timothy 2.3-14, John 5.31-47 | Second Sunday after the Nativity | 332 |
| | | Fourth Sunday of the Transfiguration; the Fifth in the six-Sunday case | 272; 12 |
| Third after the octave (p460.031–051) | Isaiah 62.1-11, 2 Timothy 2.15-19, John 6.39-47 · 2 Timothy 2.20-26, John 6.48-55 · 2 Timothy 3.1-7, John 6.64-72 | Third Sunday after the Nativity | 193 |
| | | Fifth Sunday of the Transfiguration; the Sixth in the six-Sunday case | 131; 12 |
| First after the octave (p459.077–p460.011) | Isaiah 54.1-13, 1 Timothy 1.1-11, John 2.1-11 · … | Fourth Sunday of the Transfiguration (the six-Sunday case) | 12 |
| Second after Vardavar (p517.037–p518.028) | Isaiah 3.16-4.1, 1 Corinthians 1.25-30, Matthew 18.10-14 · 1 Corinthians 2.12-3.10, Matthew 18.15-22 · 1 Corinthians 5.9-6.10, Matthew 18.23-35 | Second Sunday of the Transfiguration | 576 |
| | | Fourth Sunday after the Nativity | 36 |
| | Friday only | the Friday before the Fourth Sunday after the Nativity, in five-Sunday winters | 16 |
| Third after Vardavar, its Wednesday and Friday (p519.017–040) | 1 Corinthians 7.25-35, Matthew 19.13-26 · 1 Corinthians 11.1-16, Mark 1.35-45 | in summer, its own week | 419 · 419 |
| | | the week before the Barekendan of the Catechumens: after the Third Sunday after the Nativity in four-Sunday winters, after the Fourth in five-Sunday winters | 105 (69 + 36) · 145 (109 + 36) |
| Fourth after the Assumption (p526.090–p527.047) | Isaiah 10.12-19, 2 Corinthians 2.12-3.3, Mark 6.30-44 · 2 Corinthians 1.12-22, Mark 5.35-43 · 2 Corinthians 1.23-2.11, Mark 6.1-6 | a four-week Assumption interval | 173 |
| | Wednesday and Friday only | the added week of an eight-week Holy Cross interval (inferred, below) | 174 |
| Eleventh after the Holy Cross (p543.001–009) | Isaiah 29.11-20, Philippians 4.8-24, Luke 11.1-13 (no Wednesday or Friday printed) | an eight-week Holy Cross interval | 174 |

**The after-Vardavar weekdays in winter.** The Second Volume sends them there. In the
five-Sunday winters it prints, after the Third Sunday, «Զ՚ի ներքոյ եդեալսդ զկնի Վարդավառին
տես. բայց զհարցսն և զձայնսն աստ տեսցես» "those set below, see after Vardavar; but see the
Harts and the tones here" (p627.036–038; also p633.009–012), and lists the saints of the
First Volume's two weeks after the Second and Third Sundays after Vardavar. In the
four-Sunday winters it lists only the second of those weeks' saints (the Maccabees, the
Twelve Prophets, Sophia) in the week before the Barekendan, with no such sentence (for
example Ջ, p615.015–024); that its Wednesday and Friday read that week's pair is the
validated table's. A winter Wednesday or Friday reads the borrowed week's only after the
three of pp.459–460 are spent: the headings count the weekdays ("Third Wednesday"), not the
weeks. That is decided in
[`verification-verify-decisions.md`](verification-verify-decisions.md), Q3b, which marks the
count as inferred, not printed in a sentence, and registered as
[IR-34](inferred-rules.md#ir-34) (adopted 2026-12-30). Past 2532 the same rule reads the
Cyprian week's Wednesday too: in an Easter April 25 leap year (first 3784) February 4 and 6
read 1 Corinthians 2.12-3.10 and 5.9-6.10 (p517.077–083, p518.023–028). So in 40 four-Sunday winters the Wednesday
before the Barekendan reads the Third Wednesday (2 Timothy 2.20-26, John 6.48-55), not
1 Corinthians 7.25-35. In 20 five-Sunday winters the Friday before the Fourth Sunday reads the
Third Friday (2 Timothy 3.1-7, John 6.64-72), not 1 Corinthians 5.9-6.10. In winter,
1 Corinthians 7.25-35 is read on 105 days, 11.1-16 on 145 and 5.9-6.10 on 16. None of the
three is read twice in a year.

**Engine.** Most of these days are in the validated table. The rest are served by the First
Volume's rules: `_first_volume_summer_continua` for the summer weeks (p519.041–049), and
`_first_volume_continua` for the borrowed winter weeks (p460.052–054, with the Second
Volume's latest year types, e.g. p627.036–038). Samples: 2026-08-02, the Fourth Sunday of the
Transfiguration, reads the Second Sunday after the octave. 2038-02-05, 07, 10 and 12, a
five-Sunday winter, read the Cyprian week's Friday (1 Corinthians 5.9-6.10), the Second Sunday
after Vardavar, and the Third week's Wednesday and Friday (1 Corinthians 7.25-35,
11.1-16). 1924-02-06 and 08, a four-Sunday winter, read the Third week's pair after the Third
Sunday after the Nativity. 2028-09-03, the Fourth Sunday after the Assumption, reads Isaiah
10.12-19.

Three more placements are **inferred**:

- **A borrowed Wednesday or Friday that January already read** is replaced by the next unread
  one: [IR-3](inferred-rules.md#ir-3-the-borrowed-summer-week-the-next-unread-wednesday-or-friday).
  For example, 2026-08-05 and 08-07 read the Third Wednesday and Friday after the octave,
  where the rubric names the Second's week.
- **The Nativity fast's numbered days**: on which dates «Յառաջնում աւուր» ("on the first
  day") to the fourth fall is
  [IR-22](inferred-rules.md#ir-22).
- **The added Holy Cross week's Wednesday and Friday.** The print gives that week no
  Wednesday or Friday readings (p542.065–p543.009). The Second Volume lists its Wednesday,
  with a Hart and no readings (p570.036, p572.060). The engine's table (from the source) reads
  the Assumption's fourth-week pair: 2027-11-17, 2 Corinthians 1.12-22 and Mark 5.35-43;
  2027-11-19, 2 Corinthians 1.23-2.11 and Mark 6.1-6. This fits the print without being
  printed. In the First Volume, the Assumption rubric sends that week's feasts "to another
  place" in a three-week year (p526.082–083). The Second Volume keeps those saints (Andrew the
  General, Adrian, Abraham and Khoren; First Volume p527.007–047) in the added Holy Cross
  week (p570.031–039, p572.056–065). Three calendars read the same pair there:
  - Antelias 2021, on 11-17 and 11-19;
  - Antelias 2022, on 11-16 and 11-18;
  - Constantinople 2021, on 11-17 and 11-19. It notes that the pair is the Ճաշոց's for the
    Wednesday and Friday after the Fourth Sunday after the Assumption: «որք գտանին ի ճաշոցի
    զկնի վերափոխման Դ. Կիրակիի ԴՇ. յաւուր».

  It is registered as [IR-27](inferred-rules.md#ir-27), adopted by the maintainer
  2026-12-30 (§6, item 1): the days keep their `Source` and `Confidence`, and `Basis`
  names the rule.

**What it means for a series.** A date-ordered series jumps in many years. In summer, a 1–2
Timothy and John week can sit between 1 Corinthians and Mark. In winter, the after-Vardavar
weekdays can sit between 2 Timothy and John and the Barekendan of the Catechumens: in a
four-Sunday winter one or two days (1 Corinthians 7.25-35 and 11.1-16, with Matthew 19 and
Mark 1), in a five-Sunday winter up to eight days (the Friday before the Fourth Sunday
after the Nativity to the Friday after it, 1 Corinthians 5.9-6.10 to 11.1-16). In an
eight-week Holy Cross interval, a 2 Corinthians and Mark pair sits between Philippians 1
and 4. A series in canonical order does not jump.

### 1.6 Steps the print orders out of canon, and steps that overlap

**Print order.** Two places where the print's own order is not canonical:

- **The Assumption's fourth week.** The Third Sunday's week reads 2 Corinthians 3.4-17 and
  5.6-18 (Mark 6.45-56, 7.24-30). The fourth week, printed after it, reads 2 Corinthians
  1.12-3.3 (Mark 5.35-6.44). In a four-week year the series goes back. The engine reads it so:
  2028-08-30 2 Corinthians 3.4-17; 09-01 5.6-18; 09-03 2.12-3.3; 09-06 1.12-22; 09-08 1.23-2.11.
- **The winter Barekendan of the Catechumens.** The Third week after the octave reads
  2 Timothy 2.15-19, 2.20-26, 3.1-7 (John 6.39-47, 6.48-55, 6.64-72). The Barekendan
  (p462.038–049) reads 2 Timothy 2.15-26 (John 6.15-21), and the next Sunday (p464.026–034)
  2 Timothy 3.1-12 (John 6.22-38). These overlap the Third week. The steps read on smoothly from
  the Second week when the Third is not read in winter (416 of 609 years). Reading the Third
  week and the Barekendan as alternatives is **inferred**; the print does not say it.
  Example: in 2027 the First Sunday after the octave is the Barekendan
  ([IR-23](inferred-rules.md#ir-23)),
  and the next Sunday, 2027-01-24, reads 2 Timothy 3.1-12.

### 1.7 Steps not read every year

Besides the floating weeks (§1.5), a step is dropped in a year whose interval is too short
to reach it. These steps of §1.2–1.4 are read on fewer than 609 days in 1924–2532. Outside
the Nativity fast, which spans two civil years, a step is read at most once a year:

| Interval | Step (the day's heading) | Days |
|---|---|---|
| after the octave | 1 Timothy 2.8-3.13 · 4.1-12 (the First Wednesday and Friday, p459.091, p460.005) | 550 · 578 |
| after the octave | 2 Timothy 2.20-26 · 3.1-7 (the Third Wednesday and Friday, p460.040, p460.046; also read in summer by IR-3) | 459 · 549 |
| before Lent | 2 Timothy 3.16-4.8 · 4.8-22 · Titus 1.12-2.10 · 3.1-15 (p464.074 → p465.081) | 584 · 593 · 592 · 589 |
| after Vardavar | 1 Corinthians 2.12-3.10 · 5.9-6.10 · 7.25-35 · 11.1-16 (p517.077 → p519.035); the last three also read in winter (§1.5: 16 · 105 · 145 of these days) | 576 · 592 · 524 · 564 |
| after Vardavar | the Third Sunday, Isaiah 5.1-10 (p518.050) | 419 |
| Advent | Hebrews 3.12-4.10 (p547.059) · the Fifth Sunday (p547.081) · Hebrews 6.9-7.10 (p549.019) | 523 · 350 · 521 |
| Advent | the Sunday among the great feasts (p549.025) · the Sunday in the fast (p549.080) | 521 · 522 |
| the Nativity fast | the fourth numbered day (p549.053) · the fast's Friday (p549.059) | 260 · 524 |

Every other step of §1.2–1.4 is read every year.

---

## 2. Eastertide: Acts, the Catholic Epistles and the four Gospels, daily

**Printed** (p488.008–013, the Monday after Low Sunday): «Այսօր սկիզբն արա ընթեռնուլ զչորս
գլուխ աւետարանսն կարգաւ. զՂուկասուն յառաւօտուն. եւ զՅովհաննուն ՚ի ճաշուն. զՄատթէոսին
յերեկոյին առաջին. եւ զՄարկոսին յարձակմանն, որ մինչեւ ՚ի Հոգեգալուստն վերջացուցես
զչորեսին աւետարանսն մինչեւ ՚ի չարչարանաց ճառսն։» "Today begin to read the four Gospels in
order: Luke in the morning, John at midday, Matthew at the first evening [office], and Mark
at the dismissal, so that by Pentecost you complete the four Gospels up to the discourses on
the Passion." The Saturday before Pentecost (p500.013–014) is headed «Լրումն է կարգի
տնօրինականացն Յարութեան եւ աւետարանացն» "the completion of the order of the
dispensations of the Resurrection and of the Gospels". See also
[`tonatsooyts-eastertide-gospels.md`](tonatsooyts-eastertide-gospels.md).

**Printed** for the Catholic Epistles (p485.048–049, the Wednesday of Easter week, after
its Acts): «Յայսմ վայրի սկսանիցին ընթեռնուլ զկաթուղիկեայսն» "Here let them begin to read
the Catholic Epistles". No rubric starts Acts, which the days read from Easter Monday on.

| Series | Service | Steps | Span | Basis |
|---|---|---|---|---|
| Acts | midday | 47 | 2.22-41 (Easter Monday, p485.006) → 28.17-32 (p500.021) | print order |
| Catholic Epistles | midday | 45 | James 1.1-12 (Wednesday of Easter week, p485.049) → Jude 1.17-25 (p500.023) | printed (p485.048) |
| Luke | morning | 42 | 4.14-30 (Low Sunday, p487.052) → 22.1-30 (p500.016) | printed (p488.008) |
| John | midday | 41 | 1.1-17 (Low Sunday, p487.066) → 13.31-14.13 (p500.026) | printed |
| Matthew | evening | 41 | 4.12-25 (p488.014) → 24.1-26.2 (p500.029) | printed |
| Mark | evening, dismissal | 41 | 1.14-20 (p488.018) → 14.1-26 (p500.038) | printed |

- **The Catholic Epistles in order:** James (9 steps), 1 Peter (10), 2 Peter (6), 1 John
  (14), 2 John (1), 3 John (1), Jude (4). Jude 1.16 is served
  as one verse: the print's «1.16-19» (p500.001–002) is a registered misprint.
- **Ascension Thursday** reads no Acts or Catholic Epistle step; it reads Acts 1.1-14 as
  its own. Its morning Gospel Luke 18.1-14 and its evening Matthew 19.1-15 and Mark 10.13-27
  are the four-Gospel course's next steps (p503.035, p503.059, p498.002). The
  Ascension canon's leaf is bound out of order ([`scan-pages.md`](scan-pages.md)).
- **Easter week** (Monday to Saturday, p484.083–p486.052) reads Luke 24, Matthew 5.1-12
  and John 21 at its offices, and Mark 16.2-8 at Easter Monday's evening (p485.012). The
  Saturday's morning Mark 6.14-29 (p486.027) is the proper of the Beheading of John the
  Baptist, the day's remembrance (p486.014). Easter Day reads John 20.1-18 and 20.19-25
  (p483.011, p484.062, p484.080), and Low Sunday John 20.26-31 (p487.086). These are not a
  continuous series.
- **The Sundays' evening** adds a Passion Gospel: Matthew 27.50-61 on Low Sunday (p487.076),
  then Luke 23.32-46, John 19.25-30, Matthew 27.36-50 and Mark 15.20-37 on the Fourth to
  Seventh Sundays (p491.004, p492.066, p494.022, p498.089). This is print order only.
- **Lent to Pentecost is fixed by Easter** (p466.075–080): "from here to the first Sunday of
  the Coming of the Holy Spirit, all things set down here, feasts, Harts, intervals and
  tones, are always immovable, except the Presentation and the Annunciation". Every
  Eastertide step is read in all 609 years.

**Engine.** 2026-04-13: Luke 4.31-41 `morning`; Acts 6.8-7.29, James 3.13-4.6, John 1.18-28
`midday`; Matthew 4.12-25 `evening`; Mark 1.14-20 `evening`, part `dismissal`. 2026-05-23:
Luke 22.1-30, Acts 28.17-32, Jude 1.17-25, John 13.31-14.13, Matthew 24.1-26.2, Mark 14.1-26.

---

## 3. Great Lent: the weekday courses

**Print order.** Lent's weekdays read single Old Testament or Apostle readings at Midday,
with no Gospel (p466.081–p470.086). Saturdays are saints' days. The Sundays are their own
(§4). Holy Week is outside this note.

### 3.1 Wednesday and Friday

| Day | Course | Steps (week 1 → week 6) |
|---|---|---|
| Wednesday | Exodus | 1.1-2.10 · 2.11-22 · 2.23-3.15 · 3.16-22 · 4.1-21 · 4.21-5.3 (p467.018 → p470.068) |
| Wednesday | Joel | 1.14-20 · 2.1-11 · 2.21-32 · 3.1-8 · 3.9-21 (weeks 1–5; p467.020 → p470.004) |
| Wednesday | others | Micah 4.1-7 (week 2, p468.006); Zechariah 9.9-16 (week 6, p470.070) |
| Friday | Deuteronomy | 6.4-7.10 · 7.11-8.1 · 8.11-9.10 · 9.11-23 · 10.1-15 · 11.10-25 (p467.034 → p470.082) |
| Friday | Job | 6.2-7.13 · 9.1-10.2 · 12.1-13.6 · 16.1-17.16 · 19.1-29 · 21.1-34 (p467.036 → p470.084) |
| Friday | Isaiah | 40.1-8 · 40.9-17 · 42.1-8 · 43.22-44.8 · 45.1-13 · 46.3-47.4 (p467.038 → p470.085) |

Holy Monday and Tuesday read Isaiah 40.1-8 and 40.9-17 again (p474.010, p474.035).

### 3.2 Monday, Tuesday and Thursday of week 2

| Course | Steps (Monday · Tuesday · Thursday) |
|---|---|
| 1 Samuel | 1.1-23 · 1.23-2.26 · 3.21-4.18 (p467.077, p467.086, p468.012) |
| Proverbs | 1.1-33 · 2.1-3.10 · 3.11-4.14 (p467.078, p467.088, p468.014) |
| Jeremiah | 1.1-10 · 1.11-2.3 · 2.31-3.16 (p467.080, p467.090, p468.016) |

### 3.3 Monday, Tuesday and Thursday of weeks 1, 3, 4, 5 and 6: Cyril's catecheses

**Print order** for the readings. **Scholarship** for the identification: the print does not
name Cyril or the catechumens here. The readings are, in order, the texts that head Cyril of
Jerusalem's 18 Catechetical Lectures. The headings were checked on 2026-12-27 against
Edwin Hamilton Gifford's translation (*Nicene and Post-Nicene Fathers*, Second Series,
vol. 7), as New Advent gives it: <https://www.newadvent.org/fathers/3101.htm>.

| Day | Line | Served | Cyril's lecture and its heading |
|---|---|---|---|
| wk 1 Mon | p466.086 | Isaiah 1.16-20 | 1, introductory: Isaiah 1.16 |
| wk 1 Tue | p467.006 | Ezekiel 18.20-23 | 2, repentance: Ezekiel 18.20-23 |
| wk 1 Thu | p467.030 | Romans 6.3-14 | 3, baptism: Romans 6.3-4 |
| wk 3 Mon | p468.061 | Colossians 2.8-3.4 | 4, the ten points of doctrine: Colossians 2.8 |
| wk 3 Tue | p468.065 | Hebrews 11.1-31 | 5, faith: Hebrews 11.1-2 |
| wk 3 Thu | p468.077, p468.079 | Isaiah 45.16-26; Ephesians 3.14-4.13 | 6, one God: Isaiah 45.16-17; 7, the Father: Ephesians 3.14-15 |
| wk 4 Mon | p469.031 | Jeremiah 32.19-44 | 8, Almighty: Jeremiah 39.18-19 in the Septuagint's numbering (32.18-19 in the KJV's) |
| wk 4 Tue | p469.036 | Job 38.1-39.35 | 9, maker of heaven and earth: Job 38.2-3 |
| wk 4 Thu | p469.047 | 1 Corinthians 8.5-9.23 | 10, one Lord Jesus Christ: 1 Corinthians 8.5-6 |
| wk 5 Mon | p469.087 | Hebrews 1.1-14 | 11, the only-begotten Son: Hebrews 1.1 |
| wk 5 Tue | p469.091 | Isaiah 7.10-8.10 | 12, incarnate and made man: Isaiah 7.10-14 |
| wk 5 Thu | p470.008, p470.010 | Isaiah 53.1-54.5; 1 Corinthians 15.1-28 | 13, crucified and buried: Isaiah 53.1, 7; 14, rose again: 1 Corinthians 15.1-4 |
| wk 6 Mon | p470.059, p470.060 | Daniel 7.2-27; 1 Corinthians 12.1-7 | 15, coming in judgement: Daniel 7.9-14; 16, the Holy Spirit: 1 Corinthians 12.1, 4 |
| wk 6 Tue | p470.064 | 1 Corinthians 12.8-27 | 17, the Holy Spirit, continued: 1 Corinthians 12.8 |
| wk 6 Thu | p470.075, p470.077 | Ezekiel 37.1-14; 1 Timothy 3.14-16 | 18, the Church and the resurrection of the flesh: Ezekiel 37.1 |

- All 18 are present, in Cyril's order, on 15 days. Three days carry two lectures.
- **Lecture 12** agrees too. The print numbers its reading «Ը. 5 … վ. 10» (p469.091–092), a
  misprint for «Է. 10»: its incipit «Եւ յաւել տէր» is 7:10's words, so the reading is 7.10-8.10
  and opens with Cyril's heading, Isaiah 7.10-14 (`tonatsooyts-errata.md` §1; maintainer,
  2026-12-30). Served as 7.10-8.10 since then; 3.0.0 served 8.5-10.
- **1 Timothy 3.14-16** on the sixth Thursday matches no lecture heading. Whether it is a
  19th lesson of the Armenian Jerusalem lectionary (Jerusalem 121) is not settled (§9).
  What is known:
  - **Print.** It is printed as the day's Apostle, after Ezekiel 37.1-14 (p470.077–078),
    with nothing that names a catechesis. The print reads it on two other days, both feasts
    of the Church: the Third Sunday of Eastertide, «որ ասի Աշխարհամատրան» "which is called
    of the World Church" (p489.022–023; read at the morning office by
    [IR-13](inferred-rules.md#ir-13), p489.033–034), and the Feast of the Holy Church
    «՚ի Նաւակատիս սրբոյ Խաչին» "at the Dedication of the Holy Cross" (Midday, p528.038–039,
    p528.053–054).
  - **Scholarship.** Lecture 18 is on the Church as well as the resurrection, and quotes
    1 Timothy 3.15 in its part on the Church (§25 in Gifford's translation,
    <https://www.newadvent.org/fathers/310118.htm>). The Oxford page on the Armenian
    Jerusalem Lectionary says Jerusalem 121 has "19 catechumenal lectures"
    (<https://users.ox.ac.uk/~mikef/durham/armlect.html>), and its translation of the
    Encaenia, the dedication feast of September 13, gives 1 Timothy 3.14-16 as that day's
    Apostle in Jerusalem 121 and Paris 44 (<https://users.ox.ac.uk/~mikef/durham/armen.html>).
    Neither page lists the 19 lessons. Cyril's own course is also 19 pieces, the
    Procatechesis and the 18 lectures, so the count alone does not point to this reading.
  - **What would settle it:** the list of catechetical lessons in Renoux's edition of
    Jerusalem 121 (*Patrologia Orientalis* 35.1 and 36.2) or in Conybeare's translation
    of Paris 44 (*Rituale Armenorum*, 1905). The same list would show which Isaiah
    passage the Jerusalem lectionary gives Lecture 12.

### 3.4 How the engine serves Lent's courses

Every course reading is served on its own day at `midday`. 2026-02-16 to 2026-03-27 reads all
the steps above in order (e.g. 2026-03-17, Isaiah 7.10-8.10; 2026-03-26, Ezekiel 37.1-14 and
1 Timothy 3.14-16).

A step is dropped in some years when a great feast takes the weekday. The Presentation
(February 14) or the Annunciation (April 7) is then read alone, by
[IR-12](inferred-rules.md#ir-12-a-great-feast-on-a-fast-weekday-is-read-alone-unless-the-print-says-to-read-the-days-book-too).
For example, 1972-02-14 drops Isaiah 1.16-20, and 1981-04-07 drops 1 Corinthians 12.8-27.
Each Lent weekday step is read in 582 to 609 of the 609 years.

---

## 4. The Lenten Sundays read what the year's Apostle series leaves out

**Print order.** Each Lenten Sunday's Apostle is a passage the year-long series skips.
No rubric says so.

| Sunday | Apostle (line) | The year's series around the gap |
|---|---|---|
| Bun Barekendan | Romans 13.11-14.25 (p466.064) | Romans 11.25-36 → 15.1-13 (p512.088, p513.003) |
| Second | Romans 12.1-13.10 (p467.070) | the same gap |
| Third | 2 Corinthians 6.1-7.1 (p468.054) | 2 Corinthians 5.6-18 → 7.4-16 (p526.061, p527.057) |
| Fourth | Ephesians 4.17-5.14 (p469.024) | Ephesians 2.4-22 → 5.15-33 (p541.034, p541.078); 3.14-4.13 is Cyril's 7th (§3.3) |
| Fifth | Philippians 3.1-4.9 (p469.081) | Philippians 1.1-11 → 4.8-24 (p542.060, p543.005) |
| Sixth | Colossians 2.8-3.17 (p470.052) | Colossians 1.24-2.7 → 3.15-4.4 (p543.071, p543.077); 2.8-3.4 is Cyril's 4th |

Outside Lent, the Second Sunday of the Assumption reads 2 Corinthians 6.16-7.1 (p524.048),
in the same gap as the Third Lenten Sunday's 6.1-7.1 (§1.1).

The Lenten Sundays' Isaiah (58.1-14, 33.2-22, 54.11-55.13, 56.1-57.21, 65.8-25, 66.1-24;
p466.061 → p470.049) is not in canonical order, so it is not counted as a series here.

---

## 5. Not covered here

Holy Week, the octaves, Pentecost week's morning propers, the Assumption octave's rotation and
the saints' commons are themed propers, not series. The research note describes them, but
they are not checked here. Psalms are #88.

---

## 6. Where the print and the engine differ

**Citations.** None. Every step in §1–4 is served on its own day, at the service the print
gives it.

**Where the print is silent**, the engine serves a placement the print does not state:

1. **The added Holy Cross week's Wednesday and Friday** (§1.5): the Assumption's fourth-week
   pair, from the engine's table, in 174 weeks (348 days). Antelias 2021 and 2022 and
   Constantinople 2021 read it too. Registered as [IR-27](inferred-rules.md#ir-27),
   adopted 2026-12-30.
2. **A borrowed Wednesday or Friday already read in January**: the next unread one (IR-3,
   registered and confirmed by Antelias 2021).
3. **Which winter Wednesday and Friday read the borrowed after-Vardavar week** (§1.5): only
   those after the three of pp.459–460, counted by weekday. This was decided in
   `verification-verify-decisions.md` Q3b, which records the count as inferred, not printed
   in a sentence. It is registered as [IR-34](inferred-rules.md#ir-34), adopted
   2026-12-30.
4. **The Nativity fast's numbered days** (IR-22, registered).
5. **Lent course steps on the Presentation or the Annunciation** are dropped (IR-12,
   registered).

---

## 7. Where the research note goes beyond the print

- **The floating weeks.** The note says the rule is "observed from the engine, not read from
  the rubric". The First Volume prints it (§1.5). Only the number of weeks comes from the
  year-letter, and each section prints it (§1.5).
- **Unread passages.** The note asks whether the passages no series reads are cuts that
  long years restore. The sweep of §8 covers every year type, and no year reads them
  (§8.2).
- **Days counted from the engine.** The note's counts (for example 8/17 and 9/17) are counts
  of the engine's output for 2024–2040. §1.5 gives counts for 1924–2532.
- **Cyril** (§3.3) and **Hebrews before the Pastorals** (§1.2) are scholarship, not the print.
- **Easter week's Gospels.** The note gives Luke 24 and John 20–21. That is partly right
  for the octave: John 20 is read on Easter Day and Low Sunday. The weekdays read Luke 24,
  Mark 16.2-8, Matthew 5.1-12 and John 21 (p484.083–p486.052; §2).
- **The midday Lenten psalms**, the Assumption octave's three Marian sets and the saints'
  commons are left out (§5). The note's addendum shows that the print does not choose
  readings by a saint's class.

---

## 8. Coverage

Measured by [`dev/reading_cycle_coverage.py`](../../dev/reading_cycle_coverage.py) on main
at `bf1e13d`, every day of 1924–2532. It runs in about 90 seconds and exits 1 if a
series' step count differs from the counts above.

**Method.**

- **Steps.** A series is a rule: its books, its service and the days that carry it, as
  §1–3 give them. The year-long series are read at Midday on a Sunday, Wednesday or
  Friday, or a weekday of the six daily fast weeks (§1.1), between Pentecost and the Bun
  Barekendan, outside the Nativity and Assumption octaves, on a day with no commemoration
  but an eve (on a Sunday, also the Belt and the Box of the Mother of God, which sit on a
  series Sunday). The Eastertide series are read on the days and at the services of §2.
  The Lent courses are read at Midday on the weekdays of §3. The Presentation (February 14)
  and the Annunciation (April 7) are left out. Three exclusions are typed in by hand:
  seven Eastertide Gospels that are not steps (`EASTERTIDE_NOT_STEPS`: the Sundays' five
  evening Passion Gospels and the Ascension's own Luke 24.41-53 and Mark 16.9-20), the
  Ascension's own Acts 1.1-14, and 1 Timothy 3.14-16, kept out of Cyril's course (§3.3).
  Every other citation served under a rule is a step. The counts match §1.2–1.4, §2 and §3: 119 Apostle steps, 119 Gospel, 31 Isaiah, 47
  Acts, 45 Catholic Epistles, 42 Luke, 41 each of John, Matthew and Mark, Cyril's 18
  lectures, and 38 in the other Lent courses.
- **Seasons.** By date: the Nativity octave (January 6–13); after the octave, to the
  Saturday before the Bun Barekendan; Great Lent, the Bun Barekendan to Lazarus Saturday;
  Holy Week; Eastertide, Easter to Pentecost; after Pentecost, to Vardavar; after
  Vardavar, to the Assumption; after the Assumption, to the Exaltation; after the Holy
  Cross, to the Sunday nearest November 18; and Advent, from that Sunday to January 5.
- **In a series.** A served reading (a `ReadingsRefs` entry) is in a series if its
  `printed` citation is a step of a series whose season it is served in. So a step read on
  a feast that keeps the series counts (the 85 Fridays of "For #148", decision 7), and so
  does a step read again in its season (John 11.1-46 on Easter Day); a step read outside
  its season (Isaiah 40.1-8 on Holy Monday) does not. Of the 352,324 readings in a
  series, 12,074 (3.4%) are a step's citation read on a day where no series rule fires:
  feast propers, such as the Exaltation's John 3.13-21.
- **Verses.** On the 1895 base the engine serves (`ranges`), against
  `tests/data/grabar_verse_counts.json`. A reading that starts or ends inside a verse
  counts the whole verse. "Read on no day" means that no reading of any day of 1924–2532,
  at any service, and no Sunday office Gospel includes the verse. The range holds every
  year type, so a passage no day reads is read in no year.

### 8.1 The share of served readings in a series

| Season | Readings | In a series | Share | Days | Days with a step | Share |
|---|---:|---:|---:|---:|---:|---:|
| Nativity octave | 23,784 | 0 | 0.0% | 4,872 | 0 | 0.0% |
| After the octave | 74,489 | 19,517 | 26.2% | 21,779 | 8,294 | 38.1% |
| Great Lent | 71,734 | 33,581 | 46.8% | 25,578 | 17,992 | 70.3% |
| Holy Week | 63,063 | 0 | 0.0% | 4,263 | 0 | 0.0% |
| Eastertide | 195,650 | 157,731 | 80.6% | 30,450 | 29,841 | 98.0% |
| After Pentecost | 110,229 | 32,277 | 29.3% | 29,232 | 15,225 | 52.1% |
| After Vardavar | 75,850 | 21,000 | 27.7% | 18,564 | 9,783 | 52.7% |
| After the Assumption | 72,880 | 15,827 | 21.7% | 18,263 | 7,218 | 39.5% |
| After the Holy Cross | 134,154 | 35,931 | 26.8% | 39,585 | 18,183 | 45.9% |
| Advent | 104,800 | 36,460 | 34.8% | 29,848 | 16,011 | 53.6% |
| **All** | **926,633** | **352,324** | **38.0%** | **222,434** | **122,547** | **55.1%** |

- **Eastertide** is almost all series: every day but Pentecost reads a step.
- **Great Lent's** weekdays read a course; its Saturdays (saints) and Sundays (§4) do not.
- **Between Pentecost and Lent** about half the days read a step, but only a quarter to a
  third of the readings are steps: a day with a step serves 2.9 readings on average, a day
  without one 4.3. The Assumption interval is lowest; its octave reads the Marian sets.
- **The octaves and Holy Week** read no step (§5).

### 8.2 The passages each series skips that no day reads

A skipped verse lies between a series' first and last step in a book, and no step reads
it. For the series that read their books through (the Apostle, the Gospel, Acts and the
Catholic Epistles) the verses before the first step and after the last are listed too.

| Series | Verses skipped | Read on no day |
|---|---:|---:|
| Apostle, Romans to Titus | 819 | 217 |
| Gospel, Matthew to John | 910 | 0 |
| Sunday Isaiah | 897 | 525 |
| Eastertide: Acts, Catholic Epistles, Luke, John, Mark | 0 | 0 |
| Eastertide: Matthew | 2 | 0 |
| Lent: Exodus, Proverbs | 0 | 0 |
| Lent: Joel | 9 | 7 |
| Lent: Deuteronomy | 31 | 31 |
| Lent: Job | 199 | 199 |
| Lent: Isaiah 40–47 | 115 | 60 |
| Lent: 1 Samuel | 30 | 30 |
| Lent: Jeremiah | 27 | 27 |

Read on no day:

- **Apostle.**
  - Romans 1.26-2.1, 3.10-18, 4.23-25, 6.1-2, 9.28-29, 10.18-21; after the last step,
    16.27, the grace (the last step ends with the doxology, 1895 16.24-26).
  - 1 Corinthians 2.1-5, 2.11, 3.11-4.8, 4.17-5.8, 6.11-17, 7.12-24, 7.36-8.4, 9.24-27,
    10.5-33, 11.17-22, 11.33-34, 14.6-17.
  - 2 Corinthians 5.19-21, 7.2-3; Galatians 3.23; Ephesians 3.11-13, 4.14-16;
    Philippians 1.22-26, 2.12-30; 1 Thessalonians 2.20-3.13; Hebrews 3.7-11, 10.37-39.
  - 1 Timothy 1.18-20, 5.11-16; after the last step, 6.6-12 and 6.17-21.
  - 2 Timothy, before the first step: 1.1-5 and 1.15-2.2.
  - Colossians, 2 Thessalonians and Titus: none. Philemon is served on no day (§1.2).
- **The Gospels, Acts and the Catholic Epistles.** None: every verse of the four Gospels,
  Acts and the seven letters is read on some day.
- **Sunday Isaiah.** 2.12-22, 5.11-30, 6.11-13, 7.18-8.4, 8.11-9.4, 9.20-10.11, 10.20-34,
  11.10-16, 13.12-14.2, 14.18-16.8, 16.13-17.6, 18.1-6, 19.12-18, 19.22-20.1, 21.7-22.14,
  23.1-18, 24.13-20, 26.8-27.10, 28.1-15, 28.21-29.10, 29.21-33.1, 34.2-17, 35.9-10,
  36.10-21, 37.12-13, 38.9-39.8, 41.21-29, 42.9-25, 43.4-15, 44.9-23, 44.27-28, 45.14-16,
  46.1-2, 47.5-48.15, 49.7, 49.12, 49.24-50.3, 50.10-51.3, 51.12-14, 52.4-6, 52.11-12,
  59.8-21, 60.14-19.
- **Lent's Isaiah 40–47.** 41.21-29, 42.9-25, 43.4-15, 44.9-23, 44.27-28, 45.14-16,
  46.1-2 (all in the Sunday list).
- **Lent's other courses.** Joel 2.14-20; Deuteronomy 8.2-10, 9.24-29, 10.16-11.9; Job
  7.14-8.22, 10.3-11.20, 13.7-15.35, 18.1-21, 20.1-29; 1 Samuel 2.27-3.20; Jeremiah
  2.4-30. These courses read chosen passages of their books, not the whole.

---

## 9. What is not settled

1. **Section Դ's Assumption interval** (§1.5). The print says three weeks (p565.030–031);
   the section's own Sundays and the dates make four, and the engine reads four. The
   misprint is registered in
   [`../verification/tonatsooyts-errata.md`](../verification/tonatsooyts-errata.md) §2
   (2026-12-29).
2. **The book-wide text at p597.020 and p605.063.** The image has «քսան». The copy this
   repository reads (`GRABAR_BOOKWIDE`) has Gemini's «տասն» in its first column and «քասն»
   in both correctors' readings (GPT 6.2 and Opus 5.5), and grabar-ocr's current draft
   reads the majority «քասն». grabar-ocr corrected both lines on 2026-12-29: its ERRATA E7
   (andylitalo/grabar-ocr #217, 5326fca) and the live labeler.
3. **1 Timothy 3.14-16 and a 19th lesson** (§3.3). The print and the engine do not settle
   it; the catechetical lessons in Renoux's edition, or in Conybeare's Paris 44, would.

---

## For #148

A `Series` entry in `/readings` points at readings by index, like `Services`. #148 gives its
shape. From this note it needs:

- **A stable series id**: one per book within a stream (`apostle_romans`, `gospel_mark`,
  `isaiah_sundays`, `eastertide_acts`, `eastertide_luke`, `lent_exodus`, `cyril_catecheses`),
  with `part_of` naming the stream (`apostle_pentecost_to_lent`, `eastertide_four_gospels`).
- **The position in the series**: the step, numbered in canonical order. The date order
  changes with the floating weeks (§1.5) and the print's own order (§1.6).
- **Which `ReadingsRefs` items belong to it**: one or more indexes on the day. Three Lent days
  carry two Cyril lectures (§3.3). A reading can be a step of one series and fill another's
  gap: Romans 6.3-14 is Cyril's 3rd and a passage the Romans series skips, so the link is
  many-to-many, as #148 has it.

**Decisions** (recommendation after each):

1. **The Holy Cross added week's Wednesday and Friday** (§6, item 1). A series test that
   checks each step on its served day would encode this placement, which the print does not
   state. It is now proposed as [IR-27](inferred-rules.md#ir-27). Its basis is the First
   Volume's Assumption rubric (p526.082–083) and the Second Volume's placing of that week's
   saints (p570.031–039, p572.056–065), with Antelias 2021, 2022 and Constantinople 2021
   reading the pair.
   *Recommend:* adopt IR-27 before #148 is built. Nothing served changes.
   *Decided* 2026-12-30: adopted, option (a), the days keep their labels.
2. **Eastertide's Gospels: their own series, or the year's?** Luke 4.14 to 22.30 is read in
   both, in different steps, services and seasons.
   *Recommend:* separate series (`eastertide_luke` beside `gospel_luke`). Join them under
   `part_of` only if a "whole Gospel" plan needs it.
3. **Overlapping steps**, for example 2 Timothy 2.15-19 and 2.15-26, or Isaiah 62.1-11 and
   61.10-62.9 (§1.6).
   *Recommend:* keep both as steps, ordered by first verse and then last verse. Have
   `/series/<id>` list the overlaps beside the gaps. Do not drop a step the print reads.
   #148's planned test that "each series' steps are contiguous" then cannot hold, since the
   series have gaps and overlaps. Make it an ordering check instead: the steps, in step
   order, never go backwards by (first verse, last verse).
4. **Cyril's course.**
   *Recommend:* serve it as a `course` with `basis` `scholarship` and 18 steps, one per
   lecture. Every step agrees with its lecture's heading, step 12 too (Isaiah 7.10-8.10, the
   print's «Ը. 5» a misprint). Leave 1 Timothy 3.14-16 out of
   the course, as a proper of the day, until Renoux settles a 19th lesson.
5. **`basis` for the series.** Only Eastertide's four Gospels (p488.008–013) and its
   Catholic Epistles (p485.048–049) have a rubric. The others are print order.
   *Recommend:* `rubric` for the four Eastertide Gospels and the Catholic Epistles.
   `print_order` for the rest, defined in the catalog as "the print's own order of days; no
   rubric names the series", so the label is not read as a rubric. (Not `table`, which would
   read as the `validated-table` `Source`.)
6. **The Lenten Sundays** (§4).
   *Recommend:* no series in 3.1.0. Their Apostle passages are listed as where the year's
   Apostle gaps are read. Their Isaiah is not in order.
7. **Keying the stated rows.** #148 keys rows on (observance id, citation). On most
   Wednesdays and Fridays the observance id is the generic `wednesday_fast` or
   `friday_fast`, so the citation alone tells the steps apart. A step is not always served
   under one id, though (1924–2532):
   - **A feast's id alone.** 85 Fridays serve 2 Corinthians 1.23-2.11 and Mark 6.1-6 under
     `feast_of_the_birth_of_st_mary` only. 88 serve 1 Thessalonians 5.12-28 and Luke 14.1-11
     under `feast_of_the_conception_of_st_mary` only. On those days the feast lifts the weekly
     fast (IR-25), so `friday_fast` is not among the day's ids.
   - **A floating Sunday.** One step is served under the id of each Sunday it is read on.
     Isaiah 58.13-59.7 is served under 3 ids (`second_sunday_after_nativity`,
     `fourth_sunday_of_the_transfiguration`, `fifth_sunday_of_the_transfiguration`). The
     Barekendan's 2 Timothy 2.15-26 is served under 8 id sets: the First to Fifth Sundays
     after the Nativity with `eve_of_fast_of_catechumens`, and three days a feast joins
     (the octave's sixth and eighth days, IR-4; the Presentation, IR-7).
   - **The Nativity fast's numbered days** (IR-22). Each set is served under 3 or 4
     `nativity_fast_day_N` ids.
   - **A fast weekday** has the fast's own id, not `wednesday_fast`: for example
     `illuminator_fast_day_3`.

   *Recommend:* keep the key. The stated TSV needs one row for each (id set, citation) a
   step is served under, not one row per step. Keep the test that no (observance id,
   citation) pair belongs to two steps of one series.
