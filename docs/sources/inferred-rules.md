# Inferred rules

Rules the engine follows that the Տօնացոյց (Jerusalem, 1915) does **not** print. Each is
inferred from the logic of the book and from precedent, and is recorded here so that nobody
mistakes it for a printed rubric and so that it can be checked against an official
Օրացոյց when one is to hand.

A rule belongs here when all three hold:

1. the print has no sentence that states it, or the nearest sentence does not reach the case;
2. the book's own practice elsewhere points to it (printed notes, parallel sections, the
   stated reason for a printed exception);
3. it has precedent outside the book: what sacredtradition.am serves, and, when available,
   the Mother See's Օրացոյց for a year of the type.

Every entry states: the rule, why it is not printed, the printed precedents with line ids,
the precedent outside the book, every place it is applied, what would confirm or overturn
it, and its status. Data that rests on an inferred rule says so where it lives (a laydown
row's `basis` starts `not printed: inferred rule IR-n`). A rule is `adopted` only on the
maintainer's decision; until then it is `proposed` and nothing is built on it.

Line ids (`p569.032`) are those of the grabar-ocr book-wide run; page numbers are the
book's own.

| Id | Rule | Status |
|---|---|---|
| IR-0 | The Great Paschal table continues by its 532-year pattern | adopted 2026-12-07 |
| IR-1 | In a leap year no pooled saint is kept twice and none is omitted | adopted 2026-12-09 |
| IR-2 | On a day printed "A, — and B" the first-named canon's readings are read | adopted 2026-12-09, confirmed by the Antelias Օրացոյց |
| IR-3 | In the borrowed summer week, a Wednesday or Friday already read in January gives way to the next unread one | adopted 2026-12-09 |
| IR-4 | The Nativity octave day on the Barekendan Sunday of the Catechumens | adopted 2026-12-09; the 2008 Օրացոյց is still wanted |
| IR-5 | The Annunciation on the Sixth Sunday of Lent keeps the Sunday's morning Gospel | adopted 2026-12-09; amended 2026-12-11 (the Sunday's Midday readings withdrawn: the print gives the Midday to the feast); the 2019 Օրացոյց is still wanted |
| IR-6 | The Great Paschal table's two cells for 1956 and 2040 are corrected by its pattern | adopted 2026-12-09 |
| IR-7 | The Presentation on a Barekendan Sunday reads the feast's Midday and then the Sunday's | adopted 2026-12-09, on the Antelias Օրացոյց; **withdrawn 2026-12-11**: the canon gives the Midday to the feast (p463.045–068) |


## Reading order: the order of the offices

Not an inferred rule, but a listing convention, recorded here because the sources list
the same readings in different orders. Where one day joins a feast's readings to the
movable day's, the engine lists them **in the order of the offices** (morning, Midday,
evening), as the print lays the day out. It never changes which readings are read.

- The Canon of the Annunciation (First Volume p487.017–041) sets the order. On Lazarus
  Saturday and Great Monday to Wednesday the day's morning Book and Gospel are read, "and
  then begin to keep the feast". In the Fifty Days the proper comes first and "the day's
  Gospel after the Annunciation's Book and Gospel". On Palm Sunday and the great days the
  proper comes first, "and then begin the day's own order".
- Great Monday to Wednesday have one morning Gospel and no Liturgy (p473.086–094). Their
  Books and second Gospel are printed under "But in the evening" (p474.004–073). So with
  the Annunciation the day is listed as: morning Gospel, the feast's seven, the evening
  Books and Gospel. That is 38 days in 2001–2532, served in 2004, 2009 and 2020. The
  Etchmiadzin Օրացոյց for 2020-04-07 lays the day out the same way. sacredtradition.am
  lists all of the day's readings first; the difference is registered in
  `dev/source_corrections.READING_ORDER_FIXES` (verification-verify-decisions.md Q4c).
- The same convention gives IR-5's order (the Sunday's morning Gospel, then the feast).
  It also gives the Presentation eve's order (the day's Midday, then the eve's six) and the
  Saturday of Easter week's (morning Books, the proper, the day's Gospels).
- The Antelias Օրացոյց groups a joined day by observance, the primary heading first. That
  is a layout, not a different order of service. sacredtradition.am mostly lists the
  movable day first.

---

## IR-0. The Great Paschal table continues by its pattern

**Rule.** Rows of the Paschal table that were not transcribed by hand (2080–2440) are
generated from the table's own 532-year pattern.

**Why it is not printed.** The rows are printed (p.637 of the book, p.641 of the PDF); they
were not all transcribed. The inference is that the untranscribed rows follow the pattern
the transcribed ones show.

**Basis.** 152 generated cells and the 2268 row were checked on the page image and agree;
209 were not checked.

**Applied.** `docs/sources/great_paschal_cycle_index.csv`, column `Origin` (`generated`),
branch `data/paschal-table-full`.

**Would confirm.** Reading the remaining 209 cells on the image.

**Status.** Adopted by the maintainer, 2026-12-07.

---

## IR-1. In a leap year no pooled saint is kept twice and none is omitted

**Rule.** A leap year reads January and February from its first letter's section and the
rest of the year from its second's. Where the two sections as printed would keep a saint
of the post-Nativity pool twice, or not at all, and no printed leap note covers the pair:

- (a) **A saint kept on his own day in January is not kept again in the summer.** The
  vacated day is filled by un-joining the nearest joined day of the same kind, so that no
  pool day is left empty.
- (b) **A saint who is only a companion in January and has his own day later keeps the
  later day.** The January row drops the companion's name and stands for its first-named
  canon alone.
- (c) **A saint neither section would keep is joined to the canon he is joined to in the
  first letter's own section.**

**Why it is not printed.** The book has nine leap notes, in sections Ը, Թ, Ի, Խ, Ձ, Ն, Չ,
Ս and Ր, each for one named pair. The preface says each is kept only in its own pair and
that "in the other years, whether leap or not, keep them without doubt just as they are set
in each of the letters" (p555.057–073). Read to the letter, a pair with no note is kept as
printed, repeat and all. The maintainer's reading (2026-12-09) is that this sentence warns
against applying a note in the wrong year; it does not order a repeat the compilers did not
notice.

**Basis in the book.**

- Every note that drops a saint gives the same reason: he was already kept. "Do not keep
  Anton, for he was kept under the first letter Թ after the Nativity" (ԹԸ, p574.004–015);
  likewise ԺԹ (p576.019–029), ԼԻ (p580.039–050), ՂՁ (p593.044–056).
- (a) is the ԺԹ note: Theodosius was kept in January, so on his summer Saturday
  "keep Cyril and Athanasius, leaving the Theologian to the next Saturday".
- (b) is what the ՉՈ and ՐՏ notes do in January: the joined rows "Vahan, — and Eugenia" and
  "Athanasius and Cyril, — and the Theologian" are un-joined, the second-named saint going
  to a day of his own later (p610.034–051, p627.034–054).
- (c) follows the ԼԻ note read backwards: there the Theologian stands alone because
  Athanasius and Cyril were kept in January; where they were not, they stand with him, as
  section Կ itself prints (p589.010–012).
- Without the rule the letter of the book loses a feast: in pair ԿԾ Athanasius and Cyril
  would not be kept at all (Կ keeps the Council of Constantinople on their January
  Saturday, p588.043–045, and Ծ's summer has the Theologian alone, p587.015–016).

**Precedent outside the book.** sacredtradition.am avoids the repeat in both cached years:
2016 (Athanasius and Cyril on July 23, the Theologian alone on July 30) and 2024 (Anton
alone on January 18, Tryphon on August 1; in the common year 2018 the same January row
names both).

**Applied.** All 35 leap pairs were laid against each other from
`second_volume_laydown.tsv` (January and February of the first letter against March
onward of the second, with the printed notes applied). Five pairs break the rule; one of
them has a printed note that does not cover the saint in question. The rows are in the
laydown with `parity = leap`.

| Pair | Easter | Years 2001–2532 | As printed | By the rule | Part |
|---|---|---|---|---|---|
| ԷԶ | March 27 | 2016, 2168, 2236, … (6) | Peter on Jan 16 (p571.010–012) and again Jul 23 (p569.032–034) | Jul 23 Athanasius and Cyril; Jul 30 the Theologian alone | (a) |
| ԻԺ | March 31 | 2024, 2176, 2244, … (6) | Tryphon with Anton on Jan 18 (p580.013–015) and again Aug 1 (p578.039–040) | Jan 18 Anton alone | (b) |
| ՂՁ | April 7 | 2080, 2148, 2216, … (6) | the Theologian with Athanasius and Cyril on Jan 27 (p595.024–026) and again Aug 3 (p593.041); the ՂՁ note covers Eugenius only | Jan 27 Athanasius and Cyril alone | (b) |
| ՀԿ | April 5 | 2048, 2268, 2336, 2420 (4) | Eugenia with Vahan on Jan 23 (p591.001–002) and again Aug 3 (p589.016–018); Athanasius and Cyril on Jan 25 (p591.003–004) and again Aug 1 (p589.010–012) | Jan 23 Vahan alone; Aug 1 the Theologian alone | (b), (a) |
| ԿԾ | April 4 | 2488 (1) | Vahan and Gordius with Cyricus on Jan 22 (p588.039–042) and again Aug 2 (p587.022–024); Athanasius and Cyril not kept | Jan 22 Cyricus alone; Jul 31 Athanasius and Cyril with the Theologian | (b), (c) |

Pair ՔՓ (Easter April 25 in a leap year) would keep Abraham and Khoren twice. No such year
falls in 2001–2532, so no row was written.

The rows quoted in the table were read on the line images on 2026-12-09. The comparison of
all 35 pairs was made from the laydown, whose rows the verification branch read from the
transcription and, in part, the images.

**Served.** The rows are in `second_volume_cycles.json`, each record carrying the rule's
id. In the pairs with no cached year (ՂՁ, ՀԿ, ԿԾ) the Second Volume tier that sits above
the validated table serves them (`verification-verify-second-volume.md`, section 6.4), as
`Confidence: inferred-rule` with a Note that names this rule. In the two pairs with a
cached year (ԷԶ, ԻԺ) that tier is not consulted: 2016 and 2024 already match the rule in
their readings, July 23 and 30 of the ԷԶ years come from the cycle tier and are still
labelled `source-derived`, and January 18 of the ԻԺ years comes from the table and still
names Tryphon. What changed when the tier was built:

- readings: August 1 in 2048, 2268, 2336 and 2420 (the Theologian's proper in
  place of Athanasius and Cyril's), and July 31, 2488 (Athanasius and Cyril's in place of
  the Theologian's);
- names only: January 18 in the ԻԺ years (the engine names Tryphon on 2024-01-18; the site
  does not), January 27 in the ՂՁ years, January 23 in the ՀԿ years, January 22, 2488.

**An alternative the Օրացոյց could decide.** In four printed notes (ԹԸ, ԺԹ, ԼԻ, ԾԽ) the
leap summer comes out identical, day for day, to the *first* letter's own summer. By that
pattern 2016 would read section Է's order on Զ's dates: July 23 Anton, 25 Theodosius, 26
Cyricus, 28 Vahan and Gordius, 30 Athanasius and Cyril with the Theologian, August 1
Eugenia, 2 Tryphon, 4 Eugenius. sacredtradition.am does not do this in 2016: it makes the
smaller change in (a), and the rule follows it. The saints kept are the same either way;
six days differ in which saint falls on which day.

**Would confirm or overturn.** An Օրացոյց for 1996, January 27 and August 3 (pair ՂՁ, the
only past year of that pair), and for 1932 (pair ԷԶ). The Mother See's Օրացոյց for 2016, July 23 to August 4
(decides between (a) and the alternative), and for 2024, January 18 and August 1 (decides
(b)). No calendar yet printed can show ՂՁ, ՀԿ or ԿԾ; the first is 2048.

**A second reading of the print (2026-12-09).** The Armenian Liturgical Companion
(companion.achrct.org), an independent digitization of the Տօնացոյց, does not apply this
rule: on 2016-07-23 it keeps St. Peter again, on 2024-01-18 and 2024-08-01 Tryphon twice,
on 1996-01-27 and 1996-08-03 the Theologian twice. It lays the second letter's section down
as printed, which confirms the transcription and is no evidence of what the Church
published. The rule still rests on sacredtradition.am for 2016 alone; the Օրացոյց for 2016
(or 1932), 2024 and 1996 would settle it either way.

**A second publication (2026-12-09).** The Eastern Diocese's Vemkar Daily Lectionary,
posted day by day in 2016, has Athanasius and Cyril's readings on July 23, the
Theologian's on July 30, and the other six days to August 4 as (a) lays them. On
2024-01-18 it names Tryphon with Anton, and again on August 1, against (b) and against
sacredtradition.am; the readings do not differ. Part (b) changes names only and still
wants the 2024 Օրացոյց.

**Status.** Adopted by the maintainer, 2026-12-09. Fill convention (a) follows
sacredtradition.am pending the Օրացոյց.

---

## Proposed and lately decided

IR-2 to IR-6 are adopted and built (IR-5 amended 2026-12-11); IR-7 was withdrawn on
2026-12-11. A day the engine serves by IR-3, IR-4 or IR-5 carries
`Confidence: "inferred-rule"` and a `Note` that names the rule and this file
(`tests/test_print_corrections.py` counts them: 156, 7 and 20 days in 2001–2532).
Each is an open question from the verification of
2026-12; the write-ups and line images are in the review report
(`church/docs/lectionary-verification/report/`).

### IR-2. On a day printed "A, — and B" the first-named canon's readings are read

**Not printed.** The book keeps both commemorations on a joined day (settled from the
print) and never says whose Midday readings are read.
**Basis in the book.** None either way; hymn rubrics on joined days point both ways
(p615.034 against p564.030).
**Precedent.** sacredtradition.am reads the first-named canon's on about 120 cached days,
with none against.
**Changed.** 18 days in type Ս (first 2060), where the print names the Atomians
before Sargis and the engine read Sargis's; the printed row is now served, with the
Atomians' readings. 165 days rest on it.
**Would confirm.** Any Օրացոյց entry with readings for a joined day: 2022-02-15 and
2023-02-06 (both to hand).
**Checked 2026-12-09.** The Antelias Օրացոյց lists only the first-named canon's readings on
both days (Wisdom 6.12–21; Isaiah 18.7–19.7; 2 Corinthians 4.10–5.5; John 16.1–5). The rule
is confirmed on the days checked.
**Status.** Adopted by the maintainer, 2026-12-09. An Etchmiadzin Օրացոյց for either day
would back it from the Mother See as well.
IR-1 (b) leans on this rule: dropping a companion's name changes no reading only if the
first-named canon's are the ones read.

### IR-3. The borrowed summer week: the next unread Wednesday or Friday

**Not printed.** The Sunday rubric says which week is borrowed after Theophany; it is
silent on a Wednesday or Friday that January already read.
**Basis in the book.** The pool of saints works this way ("keep these feasts set below,
which are after the octave of the Nativity", p569.025–031): what January used is not used
again. The same logic as IR-1.
**Precedent.** sacredtradition.am reads the Third on 6 cached days, none against.
**Would change.** Nothing; `verify/summer` already serves it as a best guess. 156 days.
**Would confirm.** The Օրացոյց for 2021-08-06 (to hand), 2015-08-05 or 2026-08-07.
**Status.** Adopted by the maintainer, 2026-12-09. **Confirmed** the same day by the Antelias
Օրացոյց for 2021-08-06 (2 Timothy 3.1–7; John 6.64–72).
**Applied.** `engine._first_volume_summer_continua`; the 156 days are labelled
`inferred-rule` (they were `best-guess`).

### IR-4. The Nativity octave day on the Barekendan Sunday of the Catechumens

**Not printed.** Section Գ names both on January 13 (p562.006–008) and gives no order of
readings.
**Two candidates.** (i) By analogy with a dominical day on another Sunday, the octave
day's five readings alone. (ii) What sacredtradition.am serves on 2008-01-13: the octave's
three Gospels and the Barekendan's three readings.
**Precedent.** One cached day, 2008-01-13, for (ii). The logic of the book and the
precedent disagree here, so this one needs the Օրացոյց more than the others.
**Would change.** 11 days; 2008-01-13 under (i).
**Neighbouring precedent (2026-12-09).** On 2021-02-14 the Presentation fell on the Bun
Barekendan Sunday; the Antelias Օրացոյց reads the feast's four readings and then the
Sunday's three. That is a third candidate, and the best attested: (iii) both sets whole,
the feast's first, which is what the engine serves now as a best guess. (IR-7 was
withdrawn on 2026-12-11 because the Presentation's canon gives its Midday to the feast. The
octave day's canon has no Sunday clause and the Catechumens' Barekendan none for a feast
(p459.044–070, p462.038–049), so the print stays silent here and IR-4 stands.)
**A second reading of the print (2026-12-09).** The Armenian Liturgical Companion reads
(iii) on 2008-01-13: Colossians 2.8–15, Luke 2.21, then Isaiah 61.10–62.9, 2 Timothy
2.15–26, John 6.15–21. Its author's inference, not a calendar.
**Would confirm.** The Օրացոյց for 2008-01-13.
**Status.** Adopted by the maintainer, 2026-12-09, as candidate (iii): both sets whole, the
octave's first. No dated calendar yet stands behind it; the 2008 Օրացոյց is still wanted.
**Applied.** `engine._nativity_octave_composite`: Luke 2.8–14, Luke 2.15–20, Luke 3.1–4.13,
Colossians 2.8–15, Luke 2.21, then Isaiah 61.10–62.9, 2 Timothy 2.15–26, John 6.15–21.
Seven days in 2001–2532 (January 13 at Easter−70), labelled `inferred-rule`.

### IR-5. The Annunciation on the Sixth Sunday of Lent keeps the Sunday's morning Gospel

**Not printed.** The canon has no sentence on the Sunday's morning Gospel, Luke 21.5–38
(p470.046–048).
**Two candidates.** (i) The Gospel is read before the proper, as sacredtradition.am does on
2019-04-07 and as `verify/annunciation` built. (ii) The proper alone, by analogy with the
canon's weekday cases.
**Precedent.** One cached day, 2019-04-07, for (i).
**Would change.** 20 days; 2019-04-07 under (ii).
**A second reading of the print (2026-12-09).** The Armenian Liturgical Companion on
2019-04-07 has Luke 21.5–38 in the morning, and at Midday the Annunciation's seven
readings followed by the Sunday's three (Isaiah 66.1–24, Colossians 2.8–3.17, Matthew
22.34–23.39). So it keeps the morning Gospel, as (i), and also the Sunday's Midday, as the
Antelias Օրացոյց does for the Presentation on 2021-02-14. Its author's inference, not a
calendar.
**A second publication (2026-12-09).** Vemkar's post of 2019-04-07 lists the
Annunciation's seven, then Luke 21.5–38, Isaiah 66.1–24, Colossians 2.8–3.17.
**Would confirm.** The Օրացոյց for 2019-04-07.
**Status.** Adopted by the maintainer, 2026-12-09: the Sunday's morning Gospel and its
three Midday readings were kept beside the Annunciation's seven. **Amended 2026-12-11: the
Sunday's Midday readings are withdrawn**, because the print settles them (below). The
morning Gospel stays an inferred rule.
**Applied.** `engine._annunciation_composite` (`_ANN_DAY_MORNING_LEN`): Luke 21.5–38, then
the Annunciation's seven. Twenty days in 2001–2532 (23 in 1924–2532: 1935, 1946, 1957,
2019, 2030, …), labelled `inferred-rule`. sacredtradition.am serves exactly these eight
readings on 2019-04-07; nothing is registered in `INFERRED_RULE_ADDITIONS`.

**Why the Sunday's Midday was withdrawn (2026-12-11).** The package serves the print where
the print is clear, and here it is:

- The canon names this Sunday. «Եւ եթէ ՚ի պահոց կիւրակէն հանդիպիցի, զՆորաստեղծեալի երկու
  տունն ասա» (p486.088–089), "and if it falls on the Sunday of the fast, say the two
  stanzas of 'Newly created'". April 7 can meet only one Sunday of Lent, the Sixth (Easter
  April 21; the Fifth would need Easter April 28). The one change the canon makes for it
  is a hymn.
- The Midday is the feast's: «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» (p487.005–006),
  "the Psalm, Book and Gospel are the morning's", i.e. the seven proper readings again.
- Where the canon keeps the day's own readings it says so, day by day: the day's order
  after the proper on Palm Sunday, Great Thursday to Saturday and Easter («Եւ ապա սկսեա՛
  զաւուր պատշաճն», p487.016–017); the day's Book and Gospel first on Lazarus Saturday and
  Great Monday to Wednesday («զաւուր գիրք եւ զաւետարանն կարդա … Եւ ապա սկսեա՛ զտօն
  Աւետեացն», p487.017–028); the day's Gospel after the feast's in the Fifty Days («զաւուր
  աւետարանն յետ Աւետեաց գրքոյն եւ աւետարանին կարդա», p487.028–031); and the Midday of the
  Resurrection only in the Fifty Days («Իսկ ՚ի ճաշուն եւ յերեկոյին՝ սաղմոսք եւ գիրք եւ
  աւետարանք յարութեան են», p487.037–038). No clause keeps a Lenten Sunday's Midday.
- The Second Volume names both on the day and adds nothing: «7. Կիր. ԲՁ. Վեցերորդ։ Տօն
  Աւետեաց սրբոյ Կուսին։» (p625.016–017).

So the Sixth Sunday's Midday (Isaiah 66.1–24; Colossians 2.8–3.17; Matthew 22.34–23.39,
p470.048–056) is not read when the Annunciation falls on it. This departs from the
Companion and Vemkar (2019-04-07), which keep the three after the feast's seven; neither
is a calendar of the Church. No Օրացոյց for an Easter-April-21 year is to hand.

The morning Gospel is different: the canon neither keeps nor drops it. Its Lenten-Sunday
clause gives the hymn that ends a Lenten Sunday's morning after its Gospel (p466.054–058),
which can be read as the feast's Gospel standing in the Sunday's place, or as the Sunday's
morning running on with its own Gospel. On the other Sundays the canon handles it says
what becomes of the day's readings: on Palm Sunday and Easter "then begin the day's order"
(p487.009–017), and on the Sunday of the World Church it names the day's Gospel
(p487.031–036). That contrast leans to (ii); it is an argument from silence, not a sentence, so the cached day and the
other publications (all keep the Gospel) decide it until an Օրացոյց or the Ճաշոց does.
The engine's order (the Sunday's Gospel, then the feast) is the order of the offices;
Vemkar puts the feast first.

**IR-2 applied to December 5 (2026-12-09).** When St. Nicholas and Gregory the
Wonderworker are joined on a Saturday, the print names Nicholas first (p575.024, p559.070),
so his readings are the day's: Ezekiel 3.16–19, 2 Timothy 3.10–15, John 10.11–16. The
Etchmiadzin Օրացոյց for 2026-12-05 prints exactly this. sacredtradition.am and the engine
name Gregory first and serve the other canon on 2020-12-05 and 2026-12-05. The maintainer
decided to follow the print and the Օրացոյց.

Built 2026-12-09 as a correction of the source on read
(`dev/source_corrections.apply_nicholas_joined_saturday`): on a December 5 that is a
Saturday the day is named by its two canons, Nicholas of Myra (First Volume p545.060–071)
and then Gregory the Wonderworker (p544.001–013), and reads Nicholas's three. Served years:
2009, 2015, 2020, 2026. The November 25 joined day (Advent beginning November 19; 2006,
2017, 2023) names Gregory first in all five sections that have it (p568.018, p583.058,
p598.065, p613.084, p631.085) and keeps his readings.

Five sections have the December 5 Saturday. Four name Nicholas first: Ա (p559.070), Ը
(p575.024), Կ (p590.016), Ն (p605.021). The fifth, Ս (Easter April 19), prints "5. Sat.
Gregory and Nicholas" (p621.024, read on the line image), the wording of November 25
(p568.018). No printing contradicts it, so section Ս is served as printed (maintainer,
2026-12-10): the joined canon `gregory_and_nicholas_wonderworkers`, named and read as on
November 25, from the laydown row Ս 12-05 through the Second Volume row tier
(`Source: second-volume-cycle`). That is every Easter-April-19 year, 23 in 1924–2532
(1981, 1987, 1992, 2071, …); none falls in 2001–2027. An Օրացոյց for 1981, 1987 or 1992
would show whether the Church followed that row's order.

### IR-6. Two cells of the Great Paschal table corrected by its pattern

**Not printed as such.** The hand transcription has ԻՑ for 1956 and 2040; the table's
pattern and the page image suggest ՒՑ.
**Basis.** The leap pairs of the table are always consecutive letters in reverse; ԻՑ is
not such a pair and ՒՑ is.
**Would change.** Two cells of `great_paschal_cycle_index.csv`; no served reading (the
engine chooses the section by the Gregorian Easter date).
**Status.** Adopted by the maintainer, 2026-12-09; both cells corrected to ՒՑ on branch
`data/paschal-table-full` (`Origin` = `corrected`). The 2040 cell was not re-read on the image.

### IR-7. The Presentation on a Barekendan Sunday reads both Middays (withdrawn)

**Rule, as adopted 2026-12-09.** When February 14 is the Bun Barekendan Sunday (Easter
April 4 in a common year, April 3 in a leap year), the Midday has the Presentation's four
readings and then the Sunday's three (Isaiah 58.1–14; Romans 13.11–14.25; Matthew
6.1–21). Extended the same day, by analogy, to the Barekendan of the Fast of the
Catechumens (Easter April 25: Isaiah 61.10–62.9, 2 Timothy 2.15–26, John 6.15–21).

**Status.** **Withdrawn by the maintainer, 2026-12-11**, because the print settles the
case. On February 14 the engine serves the feast's readings alone on every Sunday,
Barekendan or not, as it does on every other day.

**What the print says.**

- The Presentation canon names the Sunday case: «Եւ եթէ ՚ի կիւրակէի հանդիպի, Իւղաբերից
  աւետարան կարդա» (p463.045–047), "and if it falls on a Sunday, read the Myrrhbearers'
  Gospel". The one change it makes for a Sunday is to the morning office.
- The Midday is the feast's: Isaiah 24.21–25.8, Acts 7.47–50, Galatians 4.1–7, Luke
  2.41–52 (p463.056–068), with no sentence keeping the day's readings.
- The canon's only clause that keeps the day's Book is for **February 13** in the Fast of
  the Catechumens or in Lent: «զաւուր Գիրքն ընթեռնուցուն» (p463.001–009). Nothing like it
  is said of the 14th.
- The Bun Barekendan's own order (p466.016–074) has no clause for a feast. The Second
  Volume names both on the day and sends the reader to the First Volume: «14. Կիր. ԴԿ. Բուն
  բարեկենդան։ - Տեառընընդառաջ։ Տես ըստ կարգին յԱռաջին հատորն» (p586.064–066). Section
  Փ names the Fifth Sunday, the Presentation and the Barekendan of the Catechumens
  (p636.017–019). Neither adds an order of readings.
- The engine already serves the feast alone when February 14 is any other Sunday
  (Easter−42, −56, −63), and the canon draws no line between a Barekendan Sunday and those.

So the canon reaches the case and gives the Midday to the feast. The rule rested on one
calendar, the Antelias Օրացոյց for 2021-02-14, which lists the feast's four and then,
under «Գիրք եւ Աւետարան Բարեկենդանի», the Sunday's three. A calendar does not override a
clear print (CLAUDE.md, "An inferred rule is registered, not buried"). **That entry departs
from the print**, as calendar practice, and the engine does not follow it.
sacredtradition.am has the feast alone on 2010-02-14 and 2021-02-14, which the engine now
matches.

**Changed by the withdrawal.** 26 days in 2001–2532 (21 at Easter−49, 5 at Easter−70),
30 in 1924–2532; in 2001–2027, 2010-02-14 and 2021-02-14. The days return to
`validated-table`, and `dev/source_corrections.INFERRED_RULE_ADDITIONS` no longer lists
them.
