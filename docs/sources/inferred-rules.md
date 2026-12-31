# Inferred rules

Rules the engine follows that the Տօնացոյց (Jerusalem, 1915) does **not** print. Each is
inferred from the logic of the book and from precedent, and is recorded here so that nobody
mistakes it for a printed rubric and so that it can be checked against an official
Օրացոյց when one is to hand.

The package interprets and serves the print. Other sources improve its interpretation only
where it is unclear or mistyped, never contradict it; a rule that the print, read clearly,
contradicts is withdrawn (IR-8).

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

Line ids (`p569.032`) are those of the grabar-ocr book-wide run. Their page is the scan
page of the 1915 Jerusalem printing, four more than the number printed on the page except
on two leaves bound out of order ([`scan-pages.md`](scan-pages.md)).

| Id | Rule | Status |
|---|---|---|
| IR-0 | The Great Paschal table continues by its 532-year pattern | adopted 2026-12-07 |
| IR-1 | In a leap year no pooled saint is kept twice and none is omitted | adopted 2026-12-09; kept 2026-12-19; confirmed by Etchmiadzin 2016 (a) and by Etchmiadzin and Antelias 2024 (b), 2026-12-22 |
| IR-2 | On a day printed "A, — and B" the first-named canon's readings are read | adopted 2026-12-09, confirmed by the Antelias Օրացոյց; the counter-precedent (the second canon's Gospel) corrected 2026-12-23: not dropped, Antelias 2024 and Constantinople 2021 read it, and Antelias 2021 and 2022 on some days only; kept 2026-12-25 with the Mother See (issue #136); Antelias 2026 reads the first canon's set on every joined day |
| IR-3 | In the borrowed summer week, a Wednesday or Friday already read in January gives way to the next unread one | adopted 2026-12-09 |
| IR-4 | The Nativity octave day on the Barekendan Sunday of the Catechumens | adopted 2026-12-09; the 2008 Օրացոյց is still wanted; reviewed again and kept 2026-12-22; widened 2026-12-23 to the sixth day, January 11 in type Ա (4 days; verify-decisions Q2b's plan (c) superseded); widened 2026-12-30 to the seventh day, January 12 in type Բ (no day in 1924–2532) |
| IR-5 | The Annunciation on the Sixth Sunday of Lent keeps the Sunday's morning Gospel and its Midday readings | adopted 2026-12-09; re-examined against the print and kept 2026-12-13; kept 2026-12-22, though Etchmiadzin 2019 drops the Sunday's Midday three |
| IR-6 | The Great Paschal table's two cells for 1956 and 2040 are corrected by its pattern | adopted 2026-12-09 |
| IR-7 | The Presentation on a Barekendan Sunday reads the feast's Midday and then the Sunday's | adopted 2026-12-09, on the Antelias Օրացոյց; extended the same day to the Barekendan of the Catechumens; re-examined against the print and kept 2026-12-13; the Bun Barekendan's morning Gospel kept 2026-12-15 and dropped 2026-12-16, decided not read 2026-12-22 (`unresolved-conflicts.md` §12); the Bun Barekendan case kept 2026-12-22, Antelias 2021 printing what the engine serves; the extension unchanged; Constantinople 2021 reads the feast alone at Midday, reviewed 2026-12-23: kept as served (keep-by-default; the 2021 calendars split, Antelias for, Constantinople against) |
| IR-8 | The Conception and the Birth of the Virgin on a Wednesday or Friday of the running Advent or after-Assumption sequence are read without the sequence's pair | **withdrawn** 2026-12-11: the canons' Midday rubric keeps the pair; never reuse the number |
| IR-9 | In the Nativity fast, "the psalm proper to the day" is the weekday's Midday psalm of the week-long fasts | adopted 2026-12-11; served from 3.1.0 in `Services` and `Psalms` (`basis: "inferred"`; 2,612 days in 1924–2532, 118 in 2001–2027) |
| IR-10 | The Presentation on a Sunday after the Nativity or the Second Sunday of Lent keeps the Sunday's readings | adopted 2026-12-13, **provisional**; limited to the Sundays 2026-12-15; the Sunday's morning Gospel dropped 2026-12-16; kept provisional for both Sundays 2026-12-22, with Etchmiadzin 2016 against it (and Etchmiadzin 2027, read 2026-12-26); open in `unresolved-conflicts.md` §1–§2 |
| IR-11 | The Annunciation on Lazarus Saturday keeps the Saturday's Midday readings after the feast's | adopted 2026-12-13; limited to Lazarus Saturday 2026-12-15; kept by default 2026-12-22; open in `unresolved-conflicts.md` §5 |
| IR-12 | A great feast on a fast weekday is read alone, unless the print says to read the day's Book too | adopted 2026-12-16, Monday to Friday (a Saturday is never a fast weekday in the print's structure); changes no reading; named in the response's `Basis` from 3.1.0 (#81); kept 2026-12-22, its basis restated; basis restated again 2026-12-25 (#91): outside precedent and the Second Volume's move of Jonah (p622.060–062), not the canons' wording; evidence in `unresolved-conflicts.md` §13 |
| IR-13 | A reading after the morning office's items, with no service word before it, is read at the morning office | adopted 2026-12-21 (all 54 rows, `basis` `office_items`); changes no reading; served in `Services` since #113 (`basis: "office_items"`) |
| IR-14 | A Liturgy's readings after the morning office's items, with no «Ճաշու» or «Առաւօտու» after them, are read at the Midday office | adopted 2026-12-21; changes no reading; in the data since #112, served in `Services` since #113 (`basis: "default"`) |
| IR-15 | The Andastan holds the readings between the last psalm and «տեառնագրեսցեն զանդաստանն» | adopted 2026-12-21; changes no reading; in the data since #112, where the part has no `basis` of its own |
| IR-16 | On Palm Sunday, Great Thursday to Saturday and Easter, the Annunciation is read once, at the start of the day's first office, and its Midday is not kept | adopted 2026-12-22; changes no reading, only the service; the feast's place before the day's order is printed (p487.009–036); its office is inferred |
| IR-17 | Palm Sunday's John 12.44–50 is read at the Opening of the Doors, after the print's John 12.12–23 is read again there | adopted 2026-12-22; changes no reading, only the service; from the Ճաշոց; no calendar checked |
| IR-18 | A feast of the Mother of God on a Saturday, or December 9 on a Monday, Tuesday or Thursday, is read alone | adopted 2026-12-22; changes no reading (521 days in 1924–2532); Constantinople 2021-12-09 reviewed 2026-12-23: an uncited contrary entry, kept because IR-18 rests on the print's structure and Antelias reads the feast alone that day; Antelias 2026-11-21 prints another day's pair before the feast, classed as a misprint |
| IR-19 | The Conception (December 9) on a Wednesday is read alone, without the Wednesday's pair | adopted 2026-12-23; **withdrawn** 2026-12-27: the maintainer follows the canon's unconditional rubric and Etchmiadzin 2026, which reads the pair; the 88 Wednesdays in 1924–2532 read the pair again, as in 2.2.1; never reuse the number |
| IR-20 | Palm Sunday's two Song of Songs readings are served as the Ճաշոց's excerpts, not as the printed spans | adopted 2026-12-22; changes the served pieces, not which readings are read (Song 1.1-2.3 and 2.8-6.11 stay `printed`); from the Ճաշոց alone; for the Midday reading against a plain printed span |
| IR-21 | The Holy Forefathers' Genesis and 1 Samuel readings are served as the Ճաշոց's excerpts, one entry each | adopted 2026-12-23, registering the decisions of 2026-12-11 (Genesis) and 2026-12-18 (1 Samuel); twelve entries, each with `printed` its excerpt, not the print's span; changes nothing served; 1 Samuel restated 2026-12-29: 25.1 is inferred from the Ճաշոց, not a misprint |
| IR-22 | The Nativity fast's four numbered days are read, in order, on its days that are not a Friday, Saturday or Sunday; a Wednesday December 23 before the first great feast, and a Wednesday, Friday or Sunday December 29 after the last, read the "among the great feasts" sets | adopted 2026-12-23; changes no reading (2,433 days in 1924–2532); Antelias 2020–2026 place the sets the same way |
| IR-23 | When the First Sunday after the octave falls on the Barekendan of the Catechumens, both Middays are read, the First Sunday's first | adopted 2026-12-23; adds the First Sunday's Midday three (126 days in 1924–2532); served from 3.0.0 as `inferred-rule` |
| IR-24 | On a day that names Sts. Gordius, Polyeuctus and Grigoris after another canon, both sets are read whole at Midday, the first-named canon's first | adopted 2026-12-23; adds their four (609 days in 1924–2532); for Gordius only, IR-2 stays for the other joined days; served from 3.0.0 as `inferred-rule` |
| IR-25 | Where the weekly fast is marked: a named fast or Lent stands through any feast (printed); the festal seasons lift the weekly fast (marked again from Easter+45); on an ordinary Wednesday or Friday the Presentation, the Birth and Conception of the Mother of God and the Exaltation's Wednesday and Friday lift it; nothing else does | adopted 2026-12-24 (option a′); the print gives no decision on a feast on an ordinary Wed/Fri, and Etchmiadzin is followed; changes names and `is_fast` marks, no reading |
| IR-26 | On IR-18's days (a feast of the Mother of God on a Saturday, or December 9 on a Monday, Tuesday or Thursday) the Midday reads the feast's morning readings again | adopted 2026-12-27; changes no reading, only `Services` (521 days in 1924–2532; 2,348 readings read again) |
| IR-27 | In the week an eight-week Holy Cross interval adds, the Wednesday and Friday read the Assumption's fourth-week pair | adopted 2026-12-30, option (a) (proposed 2026-12-27): changes no reading, its days keep their `Source` and `Confidence` and `Basis` names it (348 days in 1924–2532, all `validated-table`); Antelias 2021 and 2022 and Constantinople 2021 read it |
| IR-28 | Great Thursday's Absolution opens with Ps 50: the unnumbered «Սաղ. թիւ, Ողորմեա ինձ աստուած» (p474.093) is 50:3 | adopted 2026-12-27; a psalm, no reading (609 days in 1924–2532, 27 in 2001–2027), `basis: "inferred"` |
| IR-29 | The Sunday morning office reads one Myrrhbearers' Gospel, by the tone: `Mode.Number % 4` 1 John, 2 Luke, 3 Mark, 0 Matthew | adopted 2026-12-27; an `office_gospel` item, never a reading; 30,558 Sundays in 1924–2532, the other 1,218 (Easter, the Bun Barekendan) cite it as a reading |
| IR-30 | On the Sundays of Lent, Matthew's burial part is 27.57–61, the Bun Barekendan's (the Ժամագիրք prints no Matthew burial) | adopted 2026-12-27; 609 Sundays in 1924–2532 (Easter−21) |
| IR-31 | Pentecost keeps the Fifty Days' form of the Myrrhbearers' Gospel, the resurrection part | adopted 2026-12-27; 609 Sundays in 1924–2532 (Luke 24.1–12) |
| IR-32 | The Healing Gospel gives way to any morning Gospel the Տօնացոյց prints for the day, and on the feasts of the Cross (not the Church's); on the dominical feasts it is printed | adopted 2026-12-27 (#128); 13,792 Sundays in 1924–2532 rest on it (610 in 2001–2027): 11,356 (502) on the morning Gospel alone and 2,436 (108) on a feast of the Cross; the item keeps `basis: "rubric"` |
| IR-33 | A reading the source serves on a day whose print does not give it is kept, unless the print drops it or reads it inside another of the day's readings: the virgins Nune and Mane's Song of Solomon 3.1-4 | adopted 2026-12-22 (the keep-readings rule, `../verification/chashots.md` §1a); registered 2026-12-29; keeps one reading (609 days in 1924–2532, 27 in 2001–2027), served `inferred` from 3.1.0 |
| IR-34 | A winter's borrowed week reads its Wednesday and Friday only once the winter's own are spent | adopted 2026-12-30; changes no reading in 1924–2532 (266 days, which keep their `Source` and `Confidence`; `Basis` names it); in an Easter April 25 leap year (first 3784) February 4 and 6 read the borrowed week's pair, `inferred-rule` (24 days through 9998) |

Questions the print does not settle and the
sources answer differently are listed in [`unresolved-conflicts.md`](unresolved-conflicts.md).
IR-13 to IR-17 concern which service a reading is listed under, not which readings are read
(see [Service labels](#service-labels-80)), and so does [IR-26](#ir-26). [IR-20](#ir-20) and [IR-21](#ir-21) decide which
verses of a printed reading are served, and not its service. [IR-22](#ir-22) decides which
date reads which of the Nativity fast's numbered sets, and changes no reading. [IR-25](#ir-25)
decides where the weekly fast is marked, and changes no reading. [IR-9](#ir-9) decides
which psalm the Midday sings, and [IR-28](#ir-28) which psalm opens the Absolution; neither
changes a reading. [IR-27](#ir-27) records a placement the validated table already serves,
and changes no reading. [IR-34](#ir-34) places the winter's borrowed Wednesdays and Fridays;
it changes no reading in 1924–2532. [IR-29](#ir-29) to
[IR-31](#ir-31) choose the Sunday morning office's Myrrhbearers' Gospel, and
[IR-32](#ir-32) where the Healing Gospel gives way; both are served as `office_gospel`
items, never as readings, and change no reading. [IR-33](#ir-33) keeps a reading of the
source's that the print does not give its day.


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
  Books and Gospel. That is 53 days in 2001–2532 (15 Mondays, 15 Tuesdays and 23
  Wednesdays; 61 in 1924–2532), served in 2004, 2009 and 2020. The
  Etchmiadzin Օրացոյց for 2020-04-07 lays the day out the same way. sacredtradition.am
  lists all of the day's readings first; the difference is registered in
  `dev/source_corrections.READING_ORDER_FIXES` (verification-verify-decisions.md Q4c).
- The same convention gives IR-5's order (morning Gospel, the feast, the Sunday's Midday).
  It also gives the Presentation eve's order (the day's Midday, then the eve's six) and the
  Saturday of Easter week's (morning Books, the proper, the day's Gospels).
- It holds on single days too. Easter Monday to Thursday each open with a morning Gospel and
  read it again at Midday after the day's Acts (and, from the Wednesday, James), then the
  evening Gospel (p484.083–p485.084). sacredtradition.am lists the Acts first; since 3.0.0
  the engine lists the morning Gospel first, on all 2,436 such days in 1924–2532 (108 in
  2001–2027), with the Annunciation's seven before it when the feast falls on one of them
  (p487.028–041). Same readings, reordered on read
  (`dev/source_corrections.apply_easter_week_order`). On every day whose readings come from
  one printed day, `ReadingsList` is now in the order the readings are first read in
  `Services`, except the Ascension (Easter+39), where the print reads one of the day's
  readings again in an earlier office (`tests/test_reading_services.py`,
  `TestReadingsListIsInTheOfficesOrder`).
- The Antelias Օրացոյց groups a joined day by observance, the primary heading first. That
  is a layout, not a different order of service. sacredtradition.am lists the movable day
  first in Holy Week and on Lazarus Saturday, and the feast first on September 8, November
  21 and December 9.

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
notice. The rule is therefore a departure from the letter of the preface (p555.068–071), and
both Sees' calendars make the same departure (below).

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

**The Օրացոյց (read 2026-12-22).** Both Sees make the departure the rule describes:
- (a) Etchmiadzin 2016 names, from July 16 to August 6, the saints the engine serves on
  every day: Athanasius and Cyril on July 23, Anton on July 25, Theodosius on July 26,
  Cyricus with Gordius on July 28, the Theologian alone on July 30, Vahan with Eugenia on
  August 1, Tryphon on August 2, Eugenius on August 4. St. Peter is not kept again.
- (b) Etchmiadzin 2024 and Antelias 2024 both name Anton alone on January 18 and keep
  Tryphon on August 1.
- (c) cannot be tested: its only year in 2001–2532 is 2488. It rests on the principle.

**Applied.** All 35 leap pairs were laid against each other from
`second_volume_laydown.tsv` (January and February of the first letter against March
onward of the second, with the printed notes applied). Five pairs break the rule; one of
them has a printed note that does not cover the saint in question. The rows are in the
laydown with `parity = leap`.

The ՂՁ note itself leaves one repeat. It keeps Abraham, Khoren and Astvatsatur on August 5,
«որք ՚ի ստորև եդեալ են ընդ Յուլիանեայ կուսին» ("who are set below with Juliana the virgin",
p593.053–054), but the November 25 row it points to still names them with Juliana
(p594.041–044). The note moves them; it does not say to keep them twice. So from 3.0.0 the
November row stands for Juliana alone, as (b) drops a companion that has its own day (full
sweep, 2026-12-23; maintainer's decision D6). It was found after the comparison of the 35
pairs, which read January and February against the summer only.

| Pair | Easter | Years 2001–2532 | As printed | By the rule | Part |
|---|---|---|---|---|---|
| ԷԶ | March 27 | 2016, 2168, 2236, … (6) | Peter on Jan 16 (p571.010–012) and again Jul 23 (p569.032–034) | Jul 23 Athanasius and Cyril; Jul 30 the Theologian alone | (a) |
| ԻԺ | March 31 | 2024, 2176, 2244, … (6) | Tryphon with Anton on Jan 18 (p580.013–015) and again Aug 1 (p578.039–040) | Jan 18 Anton alone | (b) |
| ՂՁ | April 7 | 2080, 2148, 2216, … (6) | the Theologian with Athanasius and Cyril on Jan 27 (p595.024–026) and again Aug 3 (p593.041); the ՂՁ note covers Eugenius only | Jan 27 Athanasius and Cyril alone | (b) |
| ՂՁ | April 7 | 2080, 2148, 2216, … (6) | Abraham, Khoren and Astvatsatur on Aug 5, where the ՂՁ note puts them (p593.046–056), and again with Juliana on Nov 25 (p594.041–044) | Nov 25 Juliana and Basilla alone | (b), on the November row |
| ՀԿ | April 5 | 2048, 2268, 2336, 2420 (4) | Eugenia with Vahan on Jan 23 (p591.001–002) and again Aug 3 (p589.016–018); Athanasius and Cyril on Jan 25 (p591.003–004) and again Aug 1 (p589.010–012) | Jan 23 Vahan alone; Aug 1 the Theologian alone | (b), (a) |
| ԿԾ | April 4 | 2488 (1) | Vahan and Gordius with Cyricus on Jan 22 (p588.039–042) and again Aug 2 (p587.022–024); Athanasius and Cyril not kept | Jan 22 Cyricus alone; Jul 31 Athanasius and Cyril with the Theologian | (b), (c) |

Pair ՔՓ (Easter April 25 in a leap year; none in 2001–2532, the first is 3784) keeps no
saint twice and omits none, so it needs no row. Section Ք's January and February keep every
pooled saint Փ keeps in those months, once each (the Theologian joined to Athanasius and
Cyril on January 24, p638.029–031, where Փ keeps him alone). Փ's own days from March keep
the 200 Fathers of Ephesus (August 7, p636.055–056), and Andrew, Adrian, and Abraham and
Khoren with Astvatsatur (November 15, 16 and 18), and Ք names none of them. Its February 5 row keeps the Forefathers alone (p639.001–009). The Աբրահամու in
their list is the patriarch, not Abraham of Abraham and Khoren.

The rows quoted in the table were read on the line images on 2026-12-09. The comparison of
all 35 pairs was made from the laydown, whose rows the verification branch read from the
transcription and, in part, the images.

**Served.** The rows are in `second_volume_cycles.json`, each record carrying the rule's
id. In the pairs with no cached year (ՂՁ, ՀԿ, ԿԾ) the Second Volume tier that sits above
the validated table serves them (`verification-verify-second-volume.md`, section 6.4), as
`Confidence: inferred-rule` with a Note that names this rule. In the two pairs with a
cached year (ԷԶ, ԻԺ) that tier is not consulted: 2016 and 2024 already match the rule in
their readings, July 23 and 30 of the ԷԶ years come from the cycle tier and are still
labelled `source-derived`, and January 18 of the ԻԺ years comes from the table, which names
Anton alone, as the rule and both Sees' calendars do (2024, 2176 and 2244 checked
2026-12-23). What changed when the tier was built:

- readings: August 1 in 2048, 2268, 2336 and 2420 (the Theologian's proper in
  place of Athanasius and Cyril's), and July 31, 2488 (Athanasius and Cyril's in place of
  the Theologian's);
- names only: January 27 in the ՂՁ years, January 23 in the ՀԿ years, January 22, 2488;
  and, from 3.0.0, November 25 in the ՂՁ years (1996, 2080, 2148, 2216, 2368, 2452, 2520;
  `virgins_juliana_and_basilla` in place of `virgins_juliana_and_basilla_with_abraham_and_khoren`).
  The readings were already Juliana's; the day is now served from the laydown row, as
  `second-volume-cycle` with `Confidence: inferred-rule`, where it was `validated-table`.

**An alternative the Օրացոյց could decide.** In four printed notes (ԹԸ, ԺԹ, ԼԻ, ԾԽ) the
leap summer comes out identical, day for day, to the *first* letter's own summer. By that
pattern 2016 would read section Է's order on Զ's dates: July 23 Anton, 25 Theodosius, 26
Cyricus, 28 Vahan and Gordius, 30 Athanasius and Cyril with the Theologian, August 1
Eugenia, 2 Tryphon, 4 Eugenius. sacredtradition.am does not do this in 2016: it makes the
smaller change in (a), and the rule follows it. The saints kept are the same either way;
six days differ in which saint falls on which day.

**Would confirm or overturn.** An Օրացոյց for 1996, January 27, August 3, August 5 and
November 25 (pair ՂՁ, the only past year of that pair). No calendar yet printed can show ՀԿ or ԿԾ; the first is
2048.

**A second reading of the print (2026-12-09).** The Armenian Liturgical Companion
(companion.achrct.org), an independent digitization of the Տօնացոյց, did not apply this
rule when read on 2026-12-09: on 2016-07-23 it kept St. Peter again, on 2024-01-18 and
2024-08-01 Tryphon twice, on 1996-01-27 and 1996-08-03 the Theologian twice. It laid the
second letter's section down as printed, which confirms the transcription and is no
evidence of what the Church published. At the time the rule rested on sacredtradition.am
and Vemkar for 2016 (below), which probably go back to one calendar (`calendar-checks.md`,
"Read from Vemkar"). The Օրացոյց for 2016 and 2024, read on 2026-12-22, have since
confirmed it (above); only 1996 is unread.

**A second publication (2026-12-09).** The Eastern Diocese's Vemkar Daily Lectionary,
posted day by day in 2016, has Athanasius and Cyril's readings on July 23, the
Theologian's on July 30, and the other six days to August 4 as (a) lays them. On
2024-01-18 it names Tryphon with Anton, and again on August 1, against (b) and against
sacredtradition.am; the readings do not differ. Part (b) changes names only; the 2024
Օրացոյց of both Sees name Anton alone (above).

**The Companion's revision (2026-12-19).** In answer to our notes, the Companion's author
wrote on 2026-12-18 that the sequence now continues in order, "matching the printed
calendars". As read on 2026-12-19, 2016 no longer repeats St. Peter (Athanasius and Cyril on
July 23, the Theologian alone on July 30), but 2024 still repeats Tryphon and 1996 the
Theologian. The author has no Օրացոյց for 2016 (maintainer, 2026-12-19), so the change is
no new evidence.

**Status.** Adopted by the maintainer, 2026-12-09, and kept on 2026-12-19 after the
Companion's change. Confirmed by Etchmiadzin 2016 for (a) and by Etchmiadzin and Antelias
2024 for (b); kept whole (maintainer, 2026-12-22). The Companion's 2024 still repeats
Tryphon. A note to its author is held until the author answers the follow-up of
2026-12-21.

---

## Lately decided

IR-2 to IR-7, IR-10, IR-11, IR-23 and IR-24 are adopted and built (IR-10 provisionally);
IR-8 and IR-19 were withdrawn; IR-12 is adopted and changes no reading (its days keep their
`Source` and `Confidence`, and since 3.1.0 their `Basis` names it: #81). So do IR-27 and, in
1924–2532, IR-34 (adopted 2026-12-30); IR-34's days past 2532 that it changes carry
`Confidence: "inferred-rule"`. The rules that read a day's own readings beside a feast (IR-4,
IR-5, IR-7, IR-10, IR-11) were reviewed again by the maintainer on 2026-12-21 and
2026-12-22, and all are kept as served: IR-10 provisionally, IR-11 by default. A day the engine serves by IR-3, IR-4, IR-5, IR-7, IR-10, IR-11,
IR-23 or IR-24 carries `Confidence: "inferred-rule"` and a `Note` that names the rule
and this file (`tests/test_print_corrections.py` counts them: 156, 11, 20, 26, 50, 22,
110 and 532 days in 2001–2532).
Each is an open question from the verification of
2026-12; the write-ups and line images are in the review report
(`church/docs/lectionary-verification/report/`).

<a id="ir-2"></a>

### IR-2. On a day printed "A, — and B" the first-named canon's readings are read

**Not printed.** The book keeps both commemorations on a joined day (settled from the
print) and never says whose Midday readings are read.
**Basis in the book.** None either way; hymn rubrics on joined days point both ways
(p615.034 against p564.030).
**Precedent.** sacredtradition.am reads the first-named canon's on about 120 cached days,
with none against.
**Changed.** 18 days in type Ս (first 2060), where the print names the Atomians
before Sargis and the engine read Sargis's; the printed row is now served, with the
Atomians' readings. 3,184 days in 1924–2532 rest on it: the joined days where a later
canon's readings go unread (`Basis` `IR-2.first-canon`, with them in `omitted`).
**Would confirm.** Any Օրացոյց entry with readings for a joined day: 2022-02-15 and
2023-02-06 (both to hand).
**Checked 2026-12-09.** The Antelias Օրացոյց lists only the first-named canon's readings on
both days (Wisdom 6.12–21; Isaiah 18.7–19.7; 2 Corinthians 4.10–5.5; John 16.1–5). The rule
is confirmed on the days checked.
**Counter-precedent (2026-12-10).** On five pairings of packed canons Antelias 2020–2022,
where the edition has the row, read the first canon's books and the *second* canon's
Gospel: Anton with Tryphon, Barsauma and Onophrius; Cyricus and Julitta with Gordius, Polyeuctus and Grigoris; Vahan of Goghtn with
Eugenia; Hipparchus with Severianus; Gennaro and Mercurius with Jacoc and Themistocles
(`docs/verification/oratsoyts.md` §5.1). Antelias 2023 and 2025 read the first canon's
Gospel on the same days, and so does Etchmiadzin 2025 (Anton).
**Corrected 2026-12-23: the practice was not dropped.** This entry said the publisher had
dropped the earlier practice, so that it did not weigh against the rule. That is wrong:
- Antelias 2024 reads the second canon's Gospel again: on 2024-07-29 Cyricus's books and
  Gordius's Luke 21.12–19, and on 2024-07-30 Vahan's books and Eugenia's Luke 12.32–40.
- Constantinople 2021 reads the first canon's books and the second canon's Gospel on all six
  joined days of its year. On two of them it notes where in the Ճաշոց the readings are
  found: 08-02 (after the Octave) and 11-18 (on the day before the great feasts). The other
  four (01-18, 11-29, 12-06, 12-20) have no such note.
- Antelias 2021 is mixed. On Anton with Tryphon (2021-01-18) it reads Tryphon's Gospel. On
  Vahan with Gordius (2021-08-02) it reads Vahan's set only.
- Antelias 2022 is mixed too. On Anton with Tryphon (2022-01-18) and Vahan with Eugenia
  (2022-01-25) it reads the second canon's Gospel. On the Atomians with the Sukiasians
  (2022-02-15) it reads the Atomians' set only, John 16.1–5 (the check of 2026-12-09
  above).

So the calendars split by edition and by day, not by period. For the second canon's
Gospel: Antelias 2020 and 2024, Antelias 2021 and 2022 on some days, and Constantinople
2021. For the first canon's set only: Antelias 2023, 2025 and 2026 (all six of 2026's
joined days: 01-19, 01-22, 08-01, 08-03, 10-27, and Saturday 12-05 with Nicholas's set;
read 2026-12-27, `../verification/oratsoyts.md` §10.4), Antelias 2021 and 2022 on
other days, Etchmiadzin 2025, sacredtradition.am and the Armenian Liturgical Companion. The
counter-precedent stands as evidence against the rule. The rule is kept, on the
maintainer's decision of 2026-12-23. Gordius's own set, which the rule left unread in every
year, is read beside the first canon's from 3.0.0 by [IR-24](#ir-24) (issue #103). Whether every
other joined day should read the second canon's Gospel was issue #136, decided below.

**Decided 2026-12-25 (issue #136): IR-2 is kept, following the Mother See.** The question
was whether a joined day should read the first canon's books and the second canon's Gospel
in place of the first's (#136's option (b)). The maintainer kept the first-named canon's set
(option (a)), as Etchmiadzin reads it. The evidence weighed:
- **Scope.** Option (b) would change 2,989 days in 1924–2532, 130 in 2001–2027, over 18
  combinations of canons. Counted with the engine on 2026-12-25: the saints' days that name
  two canons or more (a joined id counted by its canons, `dev/print_pass/names.canons`), where
  the engine reads the first canon's set and the second canon's Gospel differs from it.
  Gordius's days (IR-24) are left out, and so are the 173 days of Gregory the Wonderworker
  with Nicholas, whose two canons share John 10.11–16. The count replaces #136's first
  estimate (about 3,670 days, 161 in 2001–2027, 22 combinations).
- **Sources.** The print states no rule either way (above). The Ճաշոց prints each canon as
  an entry of its own and gives no rule for a joined day ([IR-24](#ir-24)). Before the
  great Barekendan it sends the reader to «զտարեգիրն և զտօնացուցի խրատն», the Taregir and
  the Տօնացոյց's instruction (Ճաշոց PDF p66.009–010). Constantinople 2021 notes where in
  the Ճաշոց the readings are found on 2 of its 6 joined days (08-02, 11-18), and the same
  note stands on days that are not joined (07-31, 08-03 and 11-15, among others). So it is
  a locator, not a rubric for joined days.
- **Precedent.** Etchmiadzin reads the first-named canon's set on every joined day it cites
  with readings but one: 2014-01-18, 2020-01-18 and 2025-01-18 (Anton, with Tryphon) and 2015-08-01,
  2026-08-01 and 2027-07-31 (Athanasius and Cyril, with Gregory the Theologian;
  `../verification/oratsoyts.md` §8.6, §9.5).
  Its 2020-12-05 and 2026-12-05 read Nicholas's set, as IR-2 gives ("IR-2 applied to December 5", under
  IR-5). Against it, Constantinople 2021 reads the last-named canon's Gospel on 6 of its 6
  joined days (2021-01-18, 08-02, 11-18, 11-29, 12-06, 12-20), and Antelias 2024 on 2 of
  its 5 (2024-07-29, 07-30; it reads the first canon's set on 10-29 and 11-25, and 12-02 is
  ambiguous). Etchmiadzin's one
  departure is 2015-12-05, which reads the second canon's whole set. That is the December 5
  case under IR-5: 2015's section is not Ս, so the print names Nicholas first and IR-2 holds.
- **Print.** The hymn rubrics #136 cites are the ones above (p615.034, p564.030). The
  second canons' Gospels the calendars read are printed in their own canons: Tryphon's
  (p461.069), Eugenia's (p462.011), Severianus's (p540.044–045), Jacoc's (p545.028–029),
  Astvatsatur's (p548.018), Indes's (p547.057) and Theopemptus's (p547.037). The print does
  not say that any of them is read on a joined day.
- **Later.** Option (b) stays possible. It would change readings, not the response's shape,
  so it would ship in a minor release (the maintainer's decision, 2026-12-25).
None of this is printed: IR-2 stays an inferred rule. Recorded in
[`unresolved-conflicts.md`](unresolved-conflicts.md), row 15.

**Status.** Adopted by the maintainer, 2026-12-09; kept 2026-12-10 after the
counter-precedent above, again 2026-12-23 after its correction, and on 2026-12-25 for every
joined day (issue #136), following the Mother See.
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

**Not printed.** Section Գ names both on January 13 (p562.006–008), and section Ա names
both on January 11, the sixth day of the octave: «11. Կիր. ԱՁ. Բարեկենդան Առաջաւորի
պահոցն։ Վեցերորդ օր Ծննդեան Քրիստոսի։» (p557.008–010), and section Բ both on January 12, the
seventh day: «12. Կիր. ԱՁ. Բարեկենդան Առաջաւորի պահոցն։ - Է. օր ծննդեան Քրիստոսի։»
(p560.026–028). None gives an order of readings.
**Two candidates.** (i) By analogy with a dominical day on another Sunday, the octave
day's five readings alone. (ii) What sacredtradition.am serves on 2008-01-13: the octave's
three Gospels and the Barekendan's three readings.
**Precedent.** One cached day, 2008-01-13, for (ii). The logic of the book and the
precedent disagree here, so this one needs the Օրացոյց more than the others.
**Would change.** Seven days in 2001–2532; 2008-01-13 under (i).
**Neighbouring precedent (2026-12-09).** On 2021-02-14 the Presentation fell on the Bun
Barekendan Sunday; the Antelias Օրացոյց reads the feast's four readings and then the
Sunday's three. That is a third candidate, and the best attested: (iii) both sets whole,
the feast's first, which is what the engine serves now as a best guess.
**A second reading of the print (2026-12-09).** The Armenian Liturgical Companion reads
(iii) on 2008-01-13: Colossians 2.8–15, Luke 2.21, then Isaiah 61.10–62.9, 2 Timothy
2.15–26, John 6.15–21. Its author's inference, not a calendar.
**Would confirm.** The Օրացոյց for 2008-01-13.
**Widened to January 11 in type Ա (2026-12-23).** Until 3.0.0 the rule was built for
January 13 only, and January 11 in type Ա served the sixth day's three alone (John 1.29–34,
1 Thessalonians 4.12–17, John 11.1–46), from the validated table, which stores the sixth day
of every year. So the two sections the print sets out alike were served differently: on
those four days the Barekendan's Isaiah 61.10–62.9 and 2 Timothy 2.15–26 were read on no
day of the year. The maintainer decided to read both sets there too, the sixth day's first.
This supersedes the plan (c) of `verification-verify-decisions.md` Q2b (the octave day's
readings alone, "as the engine already serves January 11 in type Ա"). That plan was never
built for January 13, and January 11 now follows the adopted rule too. The calendars have
no year of type Ա to hand (the next is 2285).
**Widened to January 12 in type Բ (2026-12-30).** Section Բ sets out January 12 as Ա sets
out January 11 and Գ January 13: the Barekendan Sunday of the Catechumens, then the seventh
day of the octave, with no order of readings (p560.026–028). Until this widening the day
served the seventh day's three alone (John 1.35–51, Romans 1.1–7, Luke 2.1–7;
p459.032–043), from the validated table, which stores the seventh day of every year, and
the Barekendan's Isaiah 61.10–62.9 and 2 Timothy 2.15–26 were read on no day of the year.
The maintainer decided to read both sets there too in the default (no `see`), as on the
other two days, the seventh day's first; a see overrides it only where its calendar says
otherwise. Type Բ at Easter−70 is Easter on March 22 in a leap year or March 23 in a
common year: no year of 1924–2532 (the first is 2600), so no calendar of the type is to
hand.
**Status.** Adopted by the maintainer, 2026-12-09, as candidate (iii): both sets whole, the
octave's first. No dated calendar yet stands behind it; the 2008 Օրացոյց is still wanted.
Reviewed again and kept unchanged by the maintainer, 2026-12-22. Widened to January 11 in
type Ա by the maintainer, 2026-12-23, and to January 12 in type Բ, 2026-12-30.
**Applied.** January 13 (type Գ, Easter−70): `engine._nativity_octave_composite`: Luke
2.8–14, Luke 2.15–20, Luke 3.1–4.13, Colossians 2.8–15, Luke 2.21, then Isaiah 61.10–62.9,
2 Timothy 2.15–26, John 6.15–21; seven days in 2001–2532. January 11 (type Ա, Easter−70):
`engine._sixth_day_on_barekendan`, a post-pass of `engine._serve_joined_days`: John
1.29–34, 1 Thessalonians 4.12–17, John 11.1–46, then the Barekendan's three; four days in
1924–2532 (2285, 2353, 2437, 2505), none in 2001–2027. All eleven are served
`generative-composite`, labelled `inferred-rule`. January 12 (type Բ, Easter−70):
`engine._seventh_day_on_barekendan`, the same post-pass: John 1.35–51, Romans 1.1–7, Luke
2.1–7, then the Barekendan's three, served the same way; no day in 1924–2532 (0 days), the
first 2600-01-12 and 2972-01-12 (56 days in 1924–9998).

### IR-5. The Annunciation on the Sixth Sunday of Lent keeps the Sunday's morning Gospel

**Not printed.** The canon names the Sunday only for a hymn (p486.088–089) and states the
feast's Midday (p487.005–006) without a word on the Sunday's readings: neither the morning
Gospel, Luke 21.5–38, nor the Midday three.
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
Annunciation's seven, then Luke 21.5–38, Isaiah 66.1–24, Colossians 2.8–3.17 and Matthew
22.34–23.39, without service headings (read in full 2026-12-17). Vemkar and the Companion
keep all four of the Sunday's readings; sacredtradition.am keeps the morning Gospel and
drops the Midday three.
**The Etchmiadzin Օրացոյց for 2019-04-07 (read 2026-12-22), against the Midday half.**
At the night office it sings the Sixth Sunday's hymn
and reads the day's Gospel, which it names as the Advent's, citing no verses. The print reads Luke 21.5–38
after that hymn (p470.044–047), so that is the Gospel meant. At the morning office it reads the Annunciation's
Book and Gospel. At Midday it cites the feast's seven alone, with none of the Sunday's
three. So it keeps the Sunday's Gospel, though at another office, and drops its Midday.
The Ճաշոց's Annunciation canon repeats the print's rubric word for word (Ճաշոց PDF
p302.024–046) and says nothing more of the Sunday's readings, so it does not settle the
question.
**Status.** Adopted by the maintainer, 2026-12-09: the Sunday's morning Gospel and its
three Midday readings are kept beside the Annunciation's seven. Kept as served on
2026-12-22, with Etchmiadzin 2019 recorded against its Midday half. Dropping the Midday
three would drop Matthew 22.34–23.39, the Gospel that names the Sixth Sunday, against the
decision of 2026-12-13 (below). That Etchmiadzin reads the Sunday's Gospel at the night
office and not the morning office is noted for the service labels (issue #80).
**Applied.** `engine._annunciation_composite` (`_ANN_DAY_MIDDAY_KEPT`): Luke 21.5–38, the
Annunciation's seven, then Isaiah 66.1–24, Colossians 2.8–3.17, Matthew 22.34–23.39. Twenty
days in 2001–2532, labelled `inferred-rule`. The order (morning Gospel, feast, the Sunday's
Midday) is the order of the offices; at Midday the feast's are listed first, the engine's
convention for one office (`unresolved-conflicts.md`, "Order"). Etchmiadzin 2019 also reads
the Sunday's Gospel before the feast's readings. sacredtradition.am has the first eight readings on 2019-04-07; the three added
are registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`.

**Re-examined against the print and kept (2026-12-13).** The question was whether the
canon is clear enough to drop the Sunday's readings. The evidence, both ways:

- *For dropping the Sunday's Midday.* The canon names this Sunday: «Եւ եթէ ՚ի պահոց
  կիւրակէն հանդիպիցի, զՆորաստեղծեալի երկու տունն ասա» (p486.088–089), "if it falls on the
  Sunday of the fast, say the two stanzas of 'Newly created'"; April 7 can meet only the
  Sixth Sunday. It gives the Midday to the feast: «Սաղմոս եւ Գիրք եւ Աւետարան՝
  առաւօտեանն է» (p487.005–006), "the Psalm, Book and Gospel are the morning's". Where it
  keeps a day's own readings it says so, day by day (p487.009–041: Palm Sunday, Great
  Thursday to Saturday and Easter; Lazarus Saturday and Great Monday to Wednesday; the
  Fifty Days; the Sunday of the World Church), and it says nothing of the kind for the
  Lenten Sunday.
- *For keeping them.* The canon never mentions the Sunday's readings at all; it drops them
  only by silence. The clause that names the Sunday is about a hymn, and p487.005–006
  states the feast's Midday without saying the Sunday's gives way. The Lenten Sundays carry
  a sequence of Gospels of their own, and the Sunday's Midday Gospel, Matthew 22.34–23.39
  (p470.054–056), is the one that gives the Sixth Sunday its name. sacredtradition.am
  (2019, the morning Gospel), Vemkar (2019) and the Companion all keep the Sunday's
  readings.

**Decision.** A day's own readings, above all a Sunday's Gospel, are not dropped on the
print's silence alone; decided by the maintainer, 2026-12-13. IR-5 stands as adopted, and
the engine serves what 2.2.0 served.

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

### IR-7. The Presentation on the Bun Barekendan Sunday reads both Middays

**Rule.** When February 14 is the Bun Barekendan Sunday (Easter April 4 in a common year),
the Midday has the Presentation's four readings and then the Sunday's three (Isaiah
58.1–14; Romans 13.11–14.25; Matthew 6.1–21). The Sunday's morning-office Gospel,
Matthew 6.22–7.27, is not read: the feast's own morning office has a Book and Gospel,
the evening's (p463.051–053), and the Antelias Օրացոյց for 2021-02-14 reads those, not
the Sunday's (maintainer, 2026-12-16).

**Not printed.** The Second Volume names both on the day and sends the reader to the
First ("14. Sunday. Bun Barekendan. — Presentation. See in order in the First Volume",
p586.064–066). The Presentation canon's only sentence for a Sunday adds a Gospel after
«Հարց», at the morning office by IR-13: "and if it falls on a Sunday, read the Gospel of
the Myrrhbearers" (p463.045–047; Constantinople 2021 reads it at night). Neither canon says what becomes of the Sunday's Midday (p466.059–069).

**Precedent.** The Antelias Օրացոյց for 2021-02-14 lists the feast's four and then, under
«Գիրք եւ Աւետարան Բարեկենդանի», the Sunday's three. At the morning office it reads
«Գիրքն եւ զԱւետարանն երեկոյինն են», the evening's Book and Gospel, and no Matthew
6.22–7.27 (`calendar-checks.md` note 4). sacredtradition.am has the feast alone on that
day. Vemkar's post lists, without service headings, the feast's fourteen readings, then
Matthew 6.22–7.27, then the Sunday's three: it keeps the morning Gospel, as the Companion
does.

**Would change.** Three readings added on 1999-, 2010- and 2021-02-14 and every later
year of the type.

**Extended to the Barekendan of the Catechumens (2026-12-09).** When Easter is April 25,
February 14 is the Fifth Sunday and the Barekendan of the Fast of the Catechumens (1943,
2038, 2190, 2258, 2326, 2410). Section Փ names all of them on the day (p636.017–019) and
gives no order of readings. By analogy with the Antelias entry for 2021-02-14 and with
IR-4, the feast's readings are read as on any February 14 and then that Sunday's three:
Isaiah 61.10–62.9, 2 Timothy 2.15–26, John 6.15–21. No calendar stands behind this case;
the Օրացոյց for 1943 would confirm it.

**Applied.** `engine._presentation_on_barekendan`, served by its own tier above the
validated table (`_tier_presentation_with_day`, which also serves IR-10), by Easter
offset: −49 (21 days in 2001–2532, including leap years with Easter April 3) and −70 (5
days). The Bun Barekendan's own morning-office Gospel (Matthew 6.22–7.27) is not read
(maintainer, 2026-12-16, reversing 2026-12-15): the canon's morning office, after the Psalm 97 of the feast, reads «զերեկոյեան գիրքն եւ զաւետարանն», "the evening's Book and Gospel" (p463.051–053), which is the slot
the Sunday's morning Gospel would fill. The Antelias Օրացոյց for 2021-02-14 reads the
evening's Book and Gospel there and has no Matthew 6.22–7.27; the Armenian Liturgical
Companion keeps it at the morning service, its author's inference. The Barekendan of the
Catechumens prints a Midday set only (p462.038–049). The Bun Barekendan's Myrrhbearers'
Gospel, Matthew 27.57–61 (p466.045–047), is read from 3.0.0, after the feast's four night
Gospels and «Հարց», at the morning office by IR-13 (Constantinople 2021 reads it at
night). Both rubrics are printed: the canon's Sunday clause adds a Myrrhbearers' Gospel
after «Հարց» (p463.044–047), and the Bun Barekendan cites this one, after «Ահ.»
(p466.044–047). That the clause means the
Sunday's cited Gospel is our reading of the two together, and the Companion cites Matthew
27.57–61 on 2021-02-14 (`unresolved-conflicts.md` §11). The two
cached days leave the validated tier, and what the engine adds to the source on them is
registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`. Citations are the
engine's own for those Sundays (Romans 13.11–14.26 in its numbering).

**Would confirm.** The Etchmiadzin Օրացոյց for 2021, 2010 or 1999, February 14, or any
other Constantinople year with February 14 on the Bun Barekendan (1926, 1988, 1999, 2010;
the next is 2083).

**Status.** Adopted by the maintainer, 2026-12-09, on the Antelias entry. It is also the
nearest precedent for IR-4. Reviewed again on 2026-12-22. The Bun Barekendan case is kept,
because the Antelias Օրացոյց for 2021-02-14 prints exactly what the engine serves: the
evening's Book and Gospel at the morning office, and at Midday the feast's four, then the
Sunday's three. The extension to the Barekendan of the Catechumens is unchanged and rests on
analogy alone.

**Against it: Constantinople 2021-02-14** (read 2026-12-23, after that review). At the night
office it reads the feast's four Gospels and the burial portion of the Myrrhbearers'
Gospel. At the morning office it reads the previous evening's Book and Gospel, with no
Matthew 6.22–7.27, as Antelias does. At Midday it cites the feast's four alone (Isaiah
24.21–25.8, Acts 7.47–50, Galatians 4.1–7, Luke 2.41–52), with none of the Sunday's three.
So on the Midday the two calendars of 2021 split, Antelias for the rule and Constantinople
against it, as sacredtradition.am is. Reviewed by the maintainer 2026-12-23: kept as served,
under keep-by-default, with Constantinople 2021 recorded as contrary evidence for future
reference.

**Re-examined against the print and kept (2026-12-13).** The question was whether the
canon is clear enough to drop the Sunday's readings. The evidence, both ways:

- *For dropping them.* The canon names the Sunday case: «Եւ եթէ ՚ի կիւրակէի հանդիպի,
  Իւղաբերից աւետարան կարդա» (p463.045–047), "and if it falls on a Sunday, read the
  Myrrhbearers' Gospel". It gives the Midday to the feast: Isaiah 24.21–25.8, Acts
  7.47–50, Galatians 4.1–7, Luke 2.41–52 (p463.056–068). Its only clause that keeps the
  day's Book is for February 13 (p463.001–009). Until 2026-12-13 the engine served the
  feast alone when February 14 is any other Sunday (Easter−42, −56, −63); IR-10 now keeps
  those Sundays' readings too.
- *For keeping them.* The canon is silent on the Sunday's own Midday readings: the
  Sunday clause adds the Myrrhbearers' Gospel after «Հարց» (at the morning office by
  IR-13), and the Midday it
  prints never says the
  Sunday's give way. The Bun Barekendan's order (p466.016–074) and the Second Volume
  (p586.064–066, p636.017–019) name both and say nothing either way. The only calendar to
  hand that prints such a day, the Antelias Օրացոյց for 2021-02-14, keeps them.

**Decision.** A day's own readings, above all a Sunday's Gospel, are not dropped on the
print's silence alone. IR-7 is kept on the basis of the Antelias entry for 2021-02-14
(maintainer, 2026-12-13), and the engine served what 2.2.0 served. On 2026-12-15 the
Bun Barekendan's morning Gospel was added; on 2026-12-16 it was dropped again, because the
canon fills that slot with the feast's evening Book and Gospel (see **Applied**). The
engine serves the readings 2.2.0 served.

### IR-8. A feast of the Mother of God on a Wednesday or Friday of a running sequence (withdrawn)

**Status.** **Withdrawn** by the maintainer, 2026-12-11, under the governing principle that
the package interprets and serves the 1915 Տօնացոյց, and that other sources (the official
Օրացոյց, sacredtradition.am, the Companion) improve its interpretation only where the
print is unclear or mistyped, never contradict it. Adopted 2026-12-10 for December 9 and
extended the same day to September 8; nothing is built on it now. The number is not reused.

**The rule as proposed.** When the Conception (December 9) or the Birth of the Virgin
(September 8) falls on a Wednesday or Friday whose fast readings are the running Advent or
after-Assumption sequence (the engine's `AdvFer` / `AsFer`, St. James of Nisibis's fast
included), the feast's four readings are read alone and the day's pair gives way. It would
have served 227 days in 2001–2532 (153 Decembers 9th, 74 Septembers 8th), 11 in 2001–2027:
December 9 in 2005, 2009, 2011, 2015, 2016, 2020, 2022 and 2026; September 8 in 2006, 2017
and 2023.

**Why it was proposed.** The Antelias Օրացոյց for 2020-12-09 (Wednesday), 2022-12-09
(Friday) and 2023-09-08 (Friday), and the Etchmiadzin Օրացոյց for 2020-12-09, print the
feast's four alone, with no rubric for the day's readings. Etchmiadzin 2020 prints the
rubric on 2020-09-08, in the Holy Cross fast, and not on 2020-12-09.

**Why it was withdrawn: the print is clear.** Both canons set the feast's four in the
morning office (the Birth of the Virgin, First Volume p527.071–080; the Conception,
p546.004–012) and close the Midday hour with «Եւ ապա զաւուր գիրքն կարդա», "and then read
the day's Book" (p527.084–086; p546.015–017). «աւուր» is the print's word for the day's own
readings as against a feast's (p487.022–023, p487.029–030, p463.004–005), and «գիրքն» is
read as the day's whole Midday set, as in the Holy Cross fast. The rubric reaches the running
Wednesday and Friday: the print sets them out inside numbered weeks, each with its own Midday
set in the same form as the Holy Cross fast's weekdays (the Friday after the Assumption,
p527.042–047, beside the Holy Cross fast's Friday, p528.032–037). St. James of Nisibis's
fast is introduced as a named fast, «Եւ ապա պահք սրբոյն Յակոբայ Մծբնայ հայրապետին, բայց
տօնք լինին» (p546.022–023), parallel to the Holy Cross fast's «… յորս տօնք ոչ գոն»
(p528.006); its Wednesday pair is p546.051–056, and the Advent Friday's p545.054–059. The
Second Volume marks December 9 on a Wednesday as a fast day as well as the feast in four
rows of five (p559.078, p590.026, p605.030, p621.034; the feast alone at p575.034); its rows
mark named fast weeks, not readings, so December 9 and September 8 on a Friday show the
feast alone. Nothing in the print carries a displaced Wednesday or Friday set forward. With
the print clear, the Օրացոյց entries are recorded as calendar practice that departs from it
(`docs/verification/oratsoyts.md` §5.4), and the engine serves the print: the feast's four,
then the day's pair (`validated-composite`, as in 2.2.0).

**The Ճաշոց.** The classical Ճաշոց was read on 2026-12-13. The Birth canon's Midday rubric
adds that on a Saturday the morning's Book and Gospel are read (printed p. 229), which
matches the engine on every weekday. The Conception canon's adds the same for Thursday,
Saturday, Monday and Wednesday (printed p. 344). The Wednesday exception disagrees with the
Տօնացոյց, whose rubric (p546.015–017) has none and whose Wednesday is a fast day with its
own Midday set (p546.051–056). The maintainer ruled the same day that the Ճաշոց is not a
source of truth where it differs from the Տօնացոյց: the pair is kept on a Wednesday
December 9. The disagreement, with both 2020 calendars and companion.achrct.org, which
serve the feast alone that day, is recorded as an open question
(`docs/sources/unresolved-conflicts.md`). On 2026-12-23 the maintainer adopted IR-19 for
the Wednesday alone: the Conception on a Wednesday is read without the pair. IR-19 was
withdrawn on 2026-12-27, so the Wednesday, like the Friday and the Birth of the Virgin on
any weekday, keeps the pair as this withdrawal left it.

### IR-10. The Presentation on a Sunday after the Nativity or the Second Sunday of Lent keeps the Sunday's readings

**Rule.** When February 14 falls on a Sunday other than a Barekendan Sunday (IR-7), the
feast's readings are read, then the Sunday's Midday readings. The Sunday's morning-office
Gospel is not read: the canon's morning office, after the Psalm 97 of the feast, reads «զերեկոյեան գիրքն եւ զաւետարանն», "the evening's Book and Gospel" (p463.051–053) (maintainer, 2026-12-16, as for IR-7). IR-5, which keeps the Sixth Sunday of Lent's
morning Gospel beside the Annunciation, is a different case: the Annunciation's canon
names the day's Book and Gospel on several days (p487.009–035), though not on that
Sunday, and IR-5 is reviewed apart. The cases, by Easter offset
(days in 1924–2532 / 2001–2027):

| Case | Offset | The Sunday's readings | Days | Years in 2001–2027 |
|---|---|---|--:|---|
| Second Sunday of Lent | −42 | Isaiah 33.2–22, Romans 12.1–13.10, Matthew 5.17–48, after (p467.066–074); its morning Gospel, Luke 4.42–5.11, is not read | 17 / 2 | 2016, 2027 |
| A Sunday after the Nativity | −63, −56 | the Sunday's three, after (p464.026–034, p465.021–029; Midday only) | 41 / 0 | — |

**Not covered: the weekdays (decided 2026-12-15).** On a weekday with readings of its own
(the Wednesday and Friday before Lent, the weekdays of Lent) the feast is read alone, as
on every other weekday. The sources agree on that except Antelias: the Armenian
Liturgical Companion serves the feast alone on every such date in 2001–2027 and marks the
day "fast lifted"; sacredtradition.am serves the feast alone on every cached one; the
Etchmiadzin Օրացոյց for 2020-02-14 prints the feast's four alone. The Antelias Օրացոյց
for 2020-02-14 prints the Friday's pair (2 Timothy 4.9–22, John 7.14–23,
p464.093–p465.006) before the feast's four; that practice is an open question
(`unresolved-conflicts.md` §3–4). The saints' days (the Saturdays and the
pre-Lent Mondays, Tuesdays and Thursdays) are the feast alone because the Second Volume
moves their saints to other days.

**Not printed.** The canon gives the Midday to the feast (p463.056–068). Its only clause
that keeps the day's Book is for February 13 (p463.001–009). On a Sunday it adds the
Myrrhbearers' Gospel after «Հարց», at the morning office by IR-13 (p463.045–047;
Constantinople 2021 reads it at night). On a Sunday of Lent that is the burial section only.
The print cites it as Matthew 27.57–61 on the Bun Barekendan (p466.045–047), and on the
later Sundays of Lent says only «զթաղմանն միայն», "the burial only" (p466.047–048),
uncited: that it is Matthew 27.57–61 there too is an inference. The engine serves it only
on the Bun Barekendan, where the print cites it (from 3.0.0; `unresolved-conflicts.md` §11).
The canon says nothing of the Sunday's own morning-office or Midday readings. For the
Second Sunday of Lent the Second Volume names both on the day (p571.022–024).

**Precedent.** The Armenian Liturgical Companion for 2027-02-14 serves the feast's four
and then the Sunday's three at the Liturgy, and Luke 4.42–5.11 at the morning service;
for 2016-02-14 it also keeps the Second Sunday of Lent's readings (cross-source check of
2026-12-14).
sacredtradition.am and Vemkar's post serve the feast alone on 2016-02-14. No calendar to
hand covers a Sunday after the Nativity.

**Stance.** The maintainer, 2026-12-13: "I'd rather err on the side of keeping readings
than omitting them if it's not clear, and note these as future work needing more
research."

**Applied.** `engine._presentation_with_day`, served by the tier that also serves IR-7
(`_tier_presentation_with_day`, above the validated table), under
`Source: "generative-composite"`, `Confidence: "inferred-rule"`. 58 days in 1924–2532, 50
in 2001–2532, 2 in 2001–2027. The one cached day, 2016-02-14, leaves the validated tier;
what the engine adds to the source on it is registered in
`dev/source_corrections.INFERRED_RULE_ADDITIONS`. The Second Sunday's morning-office
Gospel (Luke 4.42–5.11, p467.062–066) is not read (maintainer, 2026-12-16); the Companion
keeps it at the morning service.

**Against it: the Etchmiadzin Օրացոյց for 2016-02-14** (read 2026-12-21). At the night
office it sings the Second Sunday's hymn and reads a Gospel it calls the Temple's, not the
Sunday's Luke 4.42–5.11. At the morning office it reads the eve's Book and Gospel, as the
canon gives (p463.051–053). At Midday it cites the feast's four alone, with none of the
Sunday's three. With sacredtradition.am and Vemkar for the same day, that is three sources
for the feast alone and one, the Companion, for the Sunday's readings.

**The Ճաշոց** (Presentation canon, PDF pp.59–64, read 2026-12-22) is silent. Its one Sunday
clause adds the Myrrhbearers' Gospel (Ճաշոց PDF p62.058–059). Its morning office reads the
evening's Book and Gospel (p62.062), and its Midday is the feast's four (to p64.003). It
says nothing of the Sunday's Midday, and its Lenten Sundays do not mention the
Presentation.

**Also against it: the Etchmiadzin Օրացոյց for 2027-02-14** (read 2026-12-26), the same
layout as 2016: the burial portion of the Myrrhbearers' Gospel at the night office,
uncited; the eve's Book and Gospel at the morning office; the feast's four alone at
Midday.

**Would confirm or overturn.** The Antelias Օրացոյց for 2027 (2027-02-14); any Օրացոյց for a year with February 14 on a Sunday after the Nativity (1954, 1960,
1965, 1971, 1982, 1993; next 2044); Vemkar's posts for 2027 and for those Sundays after the
Nativity (the 2016 post is in hand: the feast alone, `calendar-checks.md`).

**Status.** Adopted by the maintainer, 2026-12-13, **provisional**; limited to the
Sundays 2026-12-15; the Sunday's morning Gospel dropped 2026-12-16. Kept provisional for
both Sundays and served as now (maintainer, 2026-12-22), with Etchmiadzin 2016 recorded
against it; to be checked against Antelias 2027.

<a id="ir-11"></a>

### IR-11. The Annunciation on Lazarus Saturday keeps the Saturday's Midday

**Rule.** When April 7 falls on Lazarus Saturday (Easter−8), the Saturday's morning
readings come first, as the canon orders, then the Annunciation's seven, then the
Saturday's Midday Proverbs 14.27–35 and John 11.55–12.11. 24 days in 1924–2532, 22 in
2001–2532, 1 in 2001–2027 (2001).

**Not covered: the Lenten weekdays (decided 2026-12-15).** On a weekday of Lent
(Easter−18 … −16, −13 … −9) the Annunciation's seven are read alone, as in 2.2.0 (IR-12). The Armenian Liturgical Companion serves the feast alone on every such date in
2001–2027 and marks the day "fast lifted"; the Etchmiadzin Օրացոյց for 2025-04-07 and
sacredtradition.am (every cached year) read the feast alone. The Antelias Օրացոյց for
2022-04-07 and 2025-04-07 prints the day's two readings before the feast's seven; that
practice is an open question (`unresolved-conflicts.md` §6).

**What the print says.** The canon keeps Lazarus Saturday's morning hymn, Book and Gospel
(Wisdom 10.9–20, John 11.1–54; p471.008–015), then "begin to keep the feast … in order,
and the rest" (p487.017–028). Read literally, that gives the Midday to the feast, whose
readings «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» (p487.005–006), "the Psalm, Book and
Gospel are the morning's".

**What it is silent on.** The Saturday's Midday, Proverbs 14.27–35, 1 Thessalonians
4.12–17 and John 11.55–12.11 (p471.021–027); the epistle repeats the morning's (4.13–18 as the engine numbers it), so the
engine serves it once, in the morning. The canon's clause for the Fifty Days, by contrast, keeps the day's Midday
and evening explicitly (p487.037–038). Grouping Lazarus Saturday with Great Monday to
Wednesday does not carry the Midday: their Books stand in the evening office
(p474.004–019), which the feast does not take over.

**Why the Midday is kept anyway.**

- The keep-by-default stance (maintainer, 2026-12-13): a day's own readings are not
  dropped on the print's silence alone.
- The Armenian Liturgical Companion for 2001-04-07 serves the Saturday's morning readings,
  the seven and then the Saturday's Midday, the order served here. sacredtradition.am has
  the morning readings and the seven only.
- The Second Volume prints the day in the joined form "Lazarus's resurrection, — and the
  Annunciation" (p610.059–060), as it prints the Holy Week rows (p602.005, p604.005,
  p606.028), unlike St. Gregory's Saturday, which it moves (p628.021–025).
- Lazarus Saturday stands outside the Forty Days: it resumes the Hangstean sharakan
  (p470.090–p471.002), which Lent omits (p466.042–043), and no Օրացոյց numbers it as a day
  of Lent. The engine serves it without a Lenten day number, as "Remembrance of the
  Raising of Lazarus" (issue #82).

**The main argument against.** The literal reading above: the canon names the day's
morning readings and hands the rest of the day to the feast. It is recorded, with what
would settle it, in `unresolved-conflicts.md` §5.

**Applied.** `engine._annunciation_composite` (`_ANN_DAY_MIDDAY_AFTER_PROPER`), labelled
`inferred-rule` by `_tier_annunciation`. The addition on the one cached day, 2001-04-07,
is registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`.

**The Ճաշոց** (read 2026-12-22). Its Annunciation canon repeats the print's rubric word for
word, the Lazarus Saturday clause and the Fifty Days clause included (Ճաշոց PDF
p302.024–046). It does not settle the question.

**Would confirm or overturn.** The Օրացոյց for 2001-04-07; Vemkar. The next such day is in
2063.

**Status.** Adopted by the maintainer, 2026-12-13; limited to Lazarus Saturday 2026-12-15;
kept 2026-12-16. Reviewed again on 2026-12-22 and kept by default, no longer provisional:
the Ճաշոց does not settle it, no calendar for the day is likely to come to hand, and where
in doubt the engine serves more readings, not fewer.

### IR-12. A great feast on a fast weekday is read alone, unless the print says to read the day's Book too

**Status.** Adopted by the maintainer, 2026-12-16, in his wording, for Monday to Friday.
Kept as served on 2026-12-22. Its basis restated on 2026-12-25 (issue #91, item 1): outside
precedent and the Second Volume's move of Jonah off February 14 (p622.060–062). It
rests on no printed sentence, and not on the canons' wording.

**Rule.** When a feast with full readings of its own falls on a fast weekday, the feast's
readings are read and the day's are not, unless the feast's canon says to read the day's
readings too; then the canon is followed and both are read.

**Scope.** A fast weekday is a Monday to Friday whose own Midday is a fast day's set: a
Wednesday or Friday outside the fast-free seasons, or a weekday of Lent (Holy Week
included), of the Holy Cross fast or of Advent's first week. A Saturday never has one in the print: its own readings are a saint's or a feast's, with a
Liturgy, even inside a fast (p467.041–059, p470.024–026; the week after Pentecost is "five
days" of fast, p504.040–043). A feast on a Saturday meets a saint, not a fast day, and the Second
Volume moves the saint (p557.038–044; p628.021–025). When the Presentation takes St. Theodore the General's Saturday (p467.041), the Second Volume lays him on the Atomians' Monday, named second (p573.049–054); when it takes Cyril of Jerusalem's, or the Annunciation takes Gregory the Illuminator's, the Second Volume joins St. John the Patriarch of Jerusalem (p468.091) to Cyril, named second (p557.038–044, p628.017–025). By IR-2 neither saint's readings are read there (`WHOLE_DAY_REPLACED` in `tests/test_reading_services.py`). Lazarus Saturday and Great Saturday
are governed by the Annunciation's canon (p487.009–028), with IR-11 for Lazarus Saturday's Midday. This rests on the structure of the
services, not on the fasting: the print speaks of "the Saturdays of this fast"
(p467.042–046), and all seven Օրացոյց editions number the Saturdays of Lent as days of
Lent. On a
Saturday the engine already serves the feast alone (February 14 on a Saturday of Lent, 25
days in 1924–2532; April 7 at Easter−15, 16; November 21, 88). The rule does not reach the
weekdays of the Fast of the Catechumens (only its Friday has a reading, Jonah, p463.086–p464.002,
and when February 14 is that Friday the Second Volume moves Jonah to the 13th, p622.060–062: the print settles that day itself, and it is the nearest case the rule rests on), the Monday,
Tuesday and Thursday of St. James of Nisibis's fast (saints' days, p546.022–023; IR-18), or
Sundays (IR-5, IR-7, IR-10 and the canons govern those). Five feasts with full readings can fall on a fast weekday:

| Feast on a fast weekday | The canon | Under IR-12 |
|---|---|---|
| The Presentation of the Lord, on a Wednesday or Friday before Lent or a weekday of Lent | sets out the feast's Midday readings (p463.056–068) and says nothing of the day's; its only clause that keeps the day's Book is for February 13 (p463.001–009) | the rule: the feast alone |
| The Annunciation, on a weekday of Lent before Holy Week | sets out the feast's Midday, "the Psalm, Book and Gospel are the morning's" (p487.005–006), and says nothing of the day's | the rule: the feast alone |
| The Annunciation, Great Monday to Great Friday | keeps the day's readings (p487.009–028) | the exception: the canon |
| The Birth of the Virgin, any weekday | «Եւ ապա զաւուր գիրքն կարդա» at Midday (p527.084–086) | the exception: the feast, then the day's pair |
| The Presentation of the Virgin, a weekday of Advent's first week | the day's Psalm, Book and Gospel at Midday (p543.038–041) | the exception: the feast, then the day's pair |
| The Conception, a Wednesday or Friday | «Եւ ապա զաւուր գիրքն կարդա» at Midday (p546.015–017) | the exception: the feast, then the day's pair (IR-19, which read the Wednesday alone, withdrawn 2026-12-27) |

The exception covers every canon that keeps the day's readings: the Birth of the Virgin
(September 8, p527.084–086), the Presentation of the Virgin (November 21, p543.038–041),
the Conception (December 9, p546.015–017; on a Wednesday or Friday) and the Annunciation in Holy Week (p487.009–028).

**Not printed.** No sentence of the print states the rule. The two canons it governs set
out the feast's readings at the Midday, the hour at which a fast weekday's readings are read
(Lent: p466.081–p467.027), and say nothing of the day's readings. Those sentences do not
give the Midday to the feast alone. IR-5, IR-7 and IR-10 read the same kind of sentence,
a canon setting out the feast's Midday (p487.005–006, p463.056–068), as never saying that
a Sunday's readings give way, and keep the Sunday's. Read by themselves, the canons decide
neither case. The three canons of the Mother of God's feasts put the feast's readings in
the morning office and give the Midday to the day.

**What it rests on** (restated 2026-12-25, issue #91). Two things, neither of them a rubric:
- the outside precedent below. Three of the four sources beside the print read the feast
  alone on these weekdays: sacredtradition.am, the Companion and Etchmiadzin. Antelias
  reads the day's pair with it;
- the print's own nearest case. When February 14 is the Friday of the Fast of the
  Catechumens, the Second Volume moves that Friday's one reading, Jonah, to Thursday the
  13th: «13. Եշ. ԴԿ. Յիշատակ Յովնանու մարգարէին» (p622.060–061), then «14. Ուր. ԱՁ. Պահոց.
  Տեառնընդառաջ» (p622.062). The print moves the fast day's reading off the feast's day
  rather than read it with the feast. It is one day type (27 days in 1924–2532, among them
  2014 and 2025), so it shows which way the print leans, not a rule it states for every
  fast weekday.

The canons' wording is not part of the basis: on a fast weekday they are as silent about
the day's readings as they are on the Sundays that IR-5, IR-7 and IR-10 keep.

**A conflict of interpretation** (maintainer, 2026-12-22). The keep-by-default stance of
2026-12-13 points the other way: the day's readings are not dropped on the print's silence
alone. The two are kept apart by kind of day. Keep-by-default applies to the Sundays and
Lazarus Saturday only (IR-5, IR-7, IR-10, IR-11); it does not reach a fast weekday. IR-12
governs the fast weekdays, where the outside precedent and the Second Volume's move of Jonah
(p622.060–062) point to the feast alone.

**Precedent for it** (every source, by day type: `unresolved-conflicts.md` §13).

- The Second Volume's move of Jonah off February 14, above (p622.060–062). On that
  Friday the calendars print the feast's four alone: Antelias 2025-02-14, and Etchmiadzin
  2014-02-14 and 2025-02-14. Each prints Jonah on the 13th (Antelias cites it; Etchmiadzin
  names the Book of Jonah, uncited).
- sacredtradition.am serves the feast alone on all 16 cached days the rule governs.
- The Armenian Liturgical Companion serves the feast alone, marking the day "fast lifted",
  on all 16 such dates in 2001–2027.
- Etchmiadzin cites the feast's readings alone on the 5 cited such days in its calendars
  for 2013–2025: 2013-02-14, 2014-04-07, 2020-02-14, 2024-02-14 and 2025-04-07. Its 2021 is
  not to hand. On 2017-04-07, 2018-02-14 and 2022-04-07 it gives the feast's office
  uncited, with none of the day's readings; those 3 are not counted.
- The maintainer's decision of 2026-12-15: the feast alone on these weekdays.

**Precedent against it.**

- Antelias prints the day's pair, listed first, on all four dated days (2020-02-14,
  2022-04-07, 2024-02-14, 2025-04-07), and on every weekday of the Holy Cross fast and of
  Advent's first week it prints (9 of 9, with 2026-09-08, read 2026-12-27). Its one entry for the Friday of the Fast of the
  Catechumens, 2025-02-14, prints the feast alone, with Jonah on the 13th, as the Second
  Volume lays the days out (p622.060–062). Counted with the four, Antelias stands
  at pair 4, feast alone 1 (`unresolved-conflicts.md` §13).
- In the print, lifting the fast is not a rule about readings. All five feasts are among the
  days kept as a Sunday (p551.007–022), and three of them still keep the day's readings; and
  the print keeps a feast's services while the fasting stands (p464.003–008,
  p504.040–043). The Companion marks 2023-09-08 "fast lifted" and lists the day's pair.
- Where the Annunciation's canon names a weekday, it keeps the day's readings
  (p487.009–028), and the Presentation's keeps the day's Book on February 13 in a fast
  (p463.001–009). The silence on a weekday of Lent may be a case not foreseen rather than
  a drop.
- The keep-by-default stance (maintainer, 2026-12-13).

**Where the pattern breaks.** As a rule for every great feast on a fast weekday, without the
exception, no source holds it. sacredtradition.am keeps the pair on every day of the Mother
of God's feasts (45 of 45), Antelias on every weekday of the Holy Cross fast and of
Advent's first week (9 of 9, with Antelias 2026-09-08), Etchmiadzin on 2024-11-21 and 2025-11-21 (the feast in the
morning office, the day's at the Liturgy), and Constantinople on 2021-09-08 (the feast at
the morning office and, after the canon's rubric, the day's pair at Midday: 2 Corinthians
9.1–9, Mark 8.22–26). Constantinople 2021, read 2026-12-23, has no day the rule itself
governs. The entries that read those feasts alone depart
from a clear rubric, and under the governing principle they cannot override it: Antelias
2020-12-09, 2022-12-09 and 2023-09-08, and Etchmiadzin on 17 days from 2013 to 2025
(`unresolved-conflicts.md` §13), where on September 8 it reads the rubric as naming the
feast's own readings (§10 there). On the days the rule governs, the two Օրացոյց publishers
split (Antelias the pair 4 times, Etchmiadzin the feast alone on 5 cited days),
so the Օրացոյց does not settle the question. On the Friday whose Jonah the Second Volume
moves, both read the feast alone (Antelias 2025, Etchmiadzin 2014 and 2025).

**Conclusion.** The feast-alone pattern holds only where the print is silent, and there
three of the four sources beside the print agree on it against Antelias. That is enough
for the rule with its exception. It is no evidence for the feast alone where a canon
keeps the day's readings.

**What it changes.** No reading. The engine already serves the feast alone on every day
the rule governs: 356 days in 1924–2532 (the Presentation on a Wednesday or Friday before
Lent, 78, or on a weekday of Lent, 151; the Annunciation on a weekday of Lent, 127), 16 in
2001–2027. On a fast weekday it keeps the day's readings beside a feast only where a canon
says so: September 8 (435 days), November 21 (435), December 9 (176) and the Annunciation
in Holy Week (103). The 356 days keep their `Source` and `Confidence`; since 3.1.0 each
day's `Basis` names the rule (`IR-12.presentation-fast-weekday`,
`IR-12.annunciation-lent-weekday`, with the day's unread readings in `omitted`), and the
canons that keep the day's readings are `print` entries (#81, which adds `Basis` and
redefines nothing). Antelias's entries for these
days are recorded as calendar practice (`unresolved-conflicts.md` §3, §6).

**Would confirm or overturn.** Antelias calendars for more years of the type (the next
are 2028-04-07, the Annunciation on a weekday of Lent; 2029-02-14, the Presentation on a
weekday of Lent; 2031-02-14, the Presentation on a Wednesday or Friday before Lent). The
Ճաշոց's Presentation canon (PDF pp.59–64) and Annunciation canon (PDF p302.024–046), read
2026-12-22, are as silent on a fast weekday as the print.

**Applied.** The engine's existing service of the 356 days; named in `Basis` since 3.1.0 (#81).

---

## Service labels (#80)

The register [`reading-services.tsv`](reading-services.tsv) gives each printed reading the
`service` it is read in, and the `part` of that service where the book names one with
readings of its own (`tonatsooyts-reading-services.md`). Most rows rest on a service word
or a stated gathering in the print (`rule` `rubric`, 1,472 rows) or on a rubric that reads
a service's readings again (`reread`, 50). IR-13 and IR-14 are the other two values of
`rule`. IR-15 and IR-16 are readings of the book that no other column marks. IR-17 gives a
service to a reading that no printed row gives the day. None of the five changes which
readings a day serves. Every register row whose service or part rests on one of the five
names it in its `note`, «inferred rule IR-n: …», with what the rule decides for the row
(`services.inferred_rules`): 54 rows IR-13, 12 IR-14, 72 IR-15, 14 IR-16 and 1 IR-17.
IR-17's `inferred` entry has no register row of its own; its note is on the door row.
[IR-26](#ir-26), adopted later and written up at the end of this file, also gives a
service to readings no printed row gives the day: on IR-18's days it reads the feast's
readings again at Midday. Its 15 notes are on the feast's morning rows.
The two Palm Sunday Song of Songs rows (p471.058-059, p471.086-087) also name IR-20
(`services.IR20_CENTOS`), and the Holy Forefathers' Genesis and 1 Samuel rows (p518.008-009,
p518.016-017) IR-21 (`services.IR21_EXCERPTS`); each decides the reading's verses and not its
service.
`tests/test_reading_services.py` checks each row names its rules and no others, and that
each rule named has an entry here and is adopted. The note is not served.

`basis` in `reading_services.json` is the register's `rule`, and it covers the **service**
only. A reading's `part` has no basis of its own: an Andastan reading under a printed
service word is `basis: "rubric"` although its part rests on IR-15.

Each entry gives the register rows it governs, and the days and reading entries the
pairing in `dev/print_pass/services.py` gives them over 1924–2532 and 2001–2027 (one entry
for each place a reading is read, re-readings included). The engine serves the data as
`Services` (since #113), where `basis` is `office_items` for IR-13, `default` for IR-14, and
`inferred` where IR-16 moves a reading and for IR-17's and IR-26's readings; IR-15 has
no `basis` of its own (above).

<a id="ir-13"></a>

### IR-13. A reading after the morning office's items is read at the morning office

**Rule.** Where no service word comes before a printed day's first readings, but items of
the morning office do (the Blessing, which the book shortens to «ահ.»; «Հարց»; «Մեծ.»;
«Մկք.»; «Իւղաբերից աւետարան»), those readings are `morning`, parts included, until the
next service word or heading. The same holds after a night vigil («Ի գիշերին հսկումն է») when such
items follow it: they start the morning.

**Not printed.** «Առաւօտու», "in the morning", is not printed before these readings. The
items are.

**Basis in the book.**

- The book calls the Blessing the morning's: «Եւ առաւօտու օրհնութիւն» (p457.006, the
  Nativity), whose Gospels follow it (p457.016–023). «ահ.» is that Blessing: the
  Annunciation's «ահ. ակ. Խորհուրդն անճառ» (p486.067–068) is «օրհնութիւն, Խորհուրդն
  անճառ» at p487.026–027, and the Transfiguration spells it out, «սկսանիցին օրհնութիւն»
  (p515.011).
- Where the book prints the morning word, it follows these same items: «ահ. … Առաւօտու
  երգ» (p486.067–069, p492.032–035, p523.009–011, p531.009–011).
- Five days say, when another service reads them again, that the readings printed after
  the items are the morning's: Ascension (p503.053–054, «զառաւօտեան գիրքն եւ
  զաւետարանսն»), Etchmiadzin (p508.070–071, p508.077–078), the Transfiguration
  (p515.050–051) and its second and third days (p516.040–041, p516.065–066). That is 20 of the
  54 rows.
- The octave of the Nativity (p459.044–056) is laid out "as in the night of the Nativity"
  (p459.051), whose Gospels follow the morning Blessing.

**Where a night word comes first.** The vigils of Easter (p483.003–008), the Ascension
(p503.005–008) and the Transfiguration (p515.005–014), the night of the Birth of the Virgin
(p527.068) and the night of the Theophany's Ճրագալոյց (p550.004–006) are followed by
morning items, so their readings are `morning` (24 rows). Great Friday's vigil
(p477.004) prints no morning item before its night Gospels, so they stay `night`, by
rubric, until «Առաւօտու երգ» (p477.089).

**Precedent outside the book.** The Ճաշոց heads the Lenten Sundays' first Gospel
«Առաւօտեան Աւետարան», "Morning Gospel", as the Armenian Liturgical Companion shows
(`tonatsooyts-reading-services.md`). That is a cross-check only.

**Applied.** `dev/print_pass/services.py` (`_MORNING_ITEMS`, `_State.reading`): 54
register rows with `rule` `office_items` and `rubric` naming the items' line, each with the note
«inferred rule IR-13: the service». By printed day:

| Day | Rows |
|---|--:|
| The octave of the Nativity (p459.044) | 2 |
| The Bun Barekendan (p466.016) | 1 |
| The Second to Sixth Sundays of Lent (p467.061, p468.045, p469.016, p469.072, p470.044), the morning Gospel | 5 |
| Easter (p483.001): its first Gospel, the procession, the Andastan and the requiem | 9 |
| The Wednesday of Easter week (p485.040) | 1 |
| The Sunday of the World Church (p489.022) | 4 |
| Second Palm Sunday (p498.051) | 4 |
| The Ascension (p503.001) | 6 |
| Etchmiadzin (p508.037) | 5 |
| The Transfiguration (p515.001) and its second and third days (p516.021, p516.047) | 12 |
| The Birth of the Virgin (p527.062) | 4 |
| The Theophany's Ճրագալոյց (p550.001) | 1 |

All 54 rows are served (the Bun Barekendan's Matthew 27.57–61, p466.045–046, from 3.0.0):
10,945 days and 32,869 entries in 1924–2532; 484 days and 1,456 entries in 2001–2027.

PR #155 (for 3.0.0: the print's readings that are not scripture) applies the rule once
more, to a reading that is not a register row: on the Sons of Thunder the repose of St.
John the Evangelist, «Էր ընդ եղբարսն երանելին» (p548.084–086), follows the morning items
«ահ.», «Մեծ.» and «Մկք.» (p548.075–077) with no service word, so it is `morning`, with
`basis: "office_items"`. The day prints no morning scripture reading, so it opens a morning
group of its own, whose only item it is.

**Would confirm or overturn.** A reading of «ահ.» or «Հարց» as the night office's rather
than the morning's would make the rows after a vigil `night`. The Ճաշոց's headings, once
it is read, as a cross-check.

**Against it: Constantinople 2021-02-14** (the Presentation on the Bun Barekendan). It
reads the burial portion of the Myrrhbearers' Gospel, uncited, at the night office, with
the feast's four Gospels: a reading of «Հարց» (p463.044–047) and «Ահ.» (p466.044–047) as
the night office's, which would make the Bun Barekendan's Matthew 27.57–61 (p466.045–046)
`night`. Recorded as contrary evidence; the row stays `morning` (review of #139,
2026-12-24).

**Status.** Adopted by the maintainer, 2026-12-21: the rule's scope, all 54 rows. It is in
`reading_services.json` since #112, as `basis: "office_items"`; the API serves it from #113.

<a id="ir-14"></a>

### IR-14. A Liturgy's readings after morning items, with no «Ճաշու» after them, are the Midday's

**Rule.** Where a day prints the morning office's items and then a Liturgy's readings (an
Apostle, «Առաքեալն», and an Alleluia, «Ալէ.», before the Gospel), with no «Ճաշու» or
«Առաւօտու» after them before the day ends, those readings are read at the Midday office
(`midday`), not the morning. Readings inside a part (a procession, the Andastan) are left
to IR-13.

**Not printed.** «Ճաշու» is not printed on these days.

**Basis in the book.**

- The Fast of the Nativity and Theophany (p549.033–064). Its first day prints «Հարց
  ապաշխարութեան։ Ճաշու ժամամուտ … Առաքեալն … Ալէ. … Աւետարան» (p549.035–041), and the
  Wednesday and Friday before the fast the same with «Ճաշու սաղ.» (p549.013–024). Its
  second, third and fourth days and its Friday print the same order with «Ճաշու» left out
  (p549.042–046, p549.047–052, p549.053–058, p549.059–064).
- The Saturday of the Apostles Thomas, James and Simon (p525.053–065) has a like order to the
  Thursday of Jeremiah two days before, «ահ. … Հարց … Մեծ. Ճաշու ժամամուտ … Սաղ. … Մարգարէ
  … Կաթ. … Ալէ. … Աւետարան» (p525.034–046), without «Ճաշու ժամամուտ». The Saturday has no
  «Հարց», adds «Մկք.», and has «Առաքեալն» where the Thursday has «Կաթ.».
- Read as the morning's, the readings would leave these days without Midday readings.

**Against it.** An Apostle and an Alleluia after morning items do not by themselves mark
the Liturgy. The Transfiguration's second and third days print them there and then say
the Liturgy reads them again as "the morning's" (p516.021–041, p516.047–066). So the rule
applies only where no «Ճաշու» follows. The morning Andastan has an Apostle and an Alleluia
too (p489.033–035, p523.024–025, p531.020–022), so parts are left out.

**What `default` also covers.** A reading with neither a service word nor morning items
before it would also be `midday` (`rule` `default`). No row is labelled that way today.

**Precedent outside the book.** None. The maintainer adopted it on 2026-12-21 without one.

**Applied.** `dev/print_pass/services.py` (`_LITURGY`, `_State.clear`): 12 register rows
with `rule` `default`, no `rubric` and the note «inferred rule IR-14: the service»: p525.058–065 (4) and p549.043–063 (8). 2,612 days and
6,442 entries in 1924–2532; 117 days and 288 entries in 2001–2027. A psalm row takes its
service from its day the same way: one, p525.057–058, sung before that day's readings (609
items, 27), so IR-14 is on 7,051 items (315), on the same 2,612 days (117). The Bun
Barekendan's psalm «Նշանեցաւ» (p466.040) is printed before the uncited Gospel of the
Crucifixion (p466.039–043), with no service named; it is the night office's by inference,
after the Kanonaglukh (p466.020) and before the Blessing «Ահ.» (p466.044). With no night
reading served, it fell to the Midday by this default. It is declined until that Gospel is served, after 3.1.0 (#85; the
maintainer, 2026-12-29).

**Would confirm or overturn.** The Ճաշոց for these days, once it is read; an Օրացոյց that
heads the services of a day of the Fast of the Nativity and Theophany.

**Status.** Adopted by the maintainer, 2026-12-21. It is in `reading_services.json` since
#112, as `basis: "default"`.

<a id="ir-15"></a>

### IR-15. The Andastan holds the readings between the last psalm and the signing of the fields

**Rule.** In a service that signs the fields, the Andastan (part `blessing_of_the_fields`)
holds the readings printed after the last psalm before «տեառնագրեսցեն զանդաստանն», "let
them sign the fields", unless another part (a procession, a requiem) starts after that
psalm. The part ends at that rubric: a reading printed after it is not the Andastan's.

**Not printed.** The book names the Andastan only at its end: «Եւ տեառնագրեսցեն
զանդաստանն» follows its readings (p471.066–069, p472.032–035, p483.053–056, and 19
more). The procession that goes out to it, «ելցեն … ՚ի թափօր», is printed before them,
most often with a psalm between. Where the procession's part ends and the Andastan's
begins is not printed.

**Basis in the book.**

- Two places call readings the Andastan's (p487.033–035; p487.072–077); both follow the
  psalm; neither has readings between the procession's start and the psalm, so neither
  tests the boundary. The New Sunday evening has «Եւ ապա ելցեն խաչիւ եւ աւետարանաւ յանդաստան», "and then let
  them go out with cross and Gospel to the Andastan", then Psalm 4 and Matthew 27.50–61
  (p487.072–077). The Annunciation's canon, for the Sunday of the World Church, has «զգիրք
  եւ զաւետարանն անդաստանին կարդա, եւ անդաստան արա», "read the Andastan's Book and Gospel
  and do the Andastan" (p487.033–035): the readings after the procession's Psalm 67 on
  that Sunday (p489.025–037).
- The psalm before the Andastan's readings is Psalm 4, «Նշանեցաւ … Ի կարդալ», in ten of
  the 22 places (p472.031, p483.052, p484.069, p487.075, p491.003, p492.065, p494.020,
  p498.088, p524.015, p531.016). Elsewhere it is the feast's own psalm.
- What follows the signing is the service's again: «Առաւօտու աւետարան» after the World
  Church Sunday's Andastan (p489.040), Luke 18.1–14 after the Ascension's (p503.034–036).

**What the rule decides.**

- In a procession, the readings before its last psalm are the procession's and those after
  it the Andastan's. Palm Sunday's evening has four procession Gospels, then Psalm 4 and
  the Andastan's Matthew 24.27–35 (p472.014–034). Easter morning's four Gospels "toward the
  four sides of the world" (p483.032–049) are the procession's; its Andastan has John
  19.16–22, after the return to the chancel and Psalm 4 (p483.050–056).
- Where a part starts after the psalm, the Andastan has no readings. Pentecost's evening
  procession reads three Gospels before the signing with no psalm after it opens
  (p504.012–024), and they are the procession's.
- Read otherwise, the Andastan would be the signing alone and the procession would keep
  every reading before it, or Easter morning's four-sides Gospels would be the Andastan's.

**Precedent outside the book.** None. The maintainer adopted it on 2026-12-21 without one.

**Applied.** `dev/print_pass/services.py` (`_ANDASTAN`, `_PSALM`, the `andastan` event),
and the part that `REREADS` gives the evening re-readings at p503.053 and p508.078. 61
register rows have the part: 53 printed (`rule` 31 `rubric`, 22 `office_items`) and 8 re-read,
in 22 places in the book. All 61 are served (Etchmiadzin's evening Matthew 24.27–35,
p508.079–080, since the source's Matthew 14.27–36 was corrected to it, 2026-12-22):
10,353 days and 43,239 entries in 1924–2532; 459 days and 1,917 entries in 2001–2027.
Leaving out the five rows the print places (p487.076–077, p489.029–037;
`services.ANDASTAN_PRINTED`, and the psalms sung with them), the rule is named on 7,917
days in 1924–2532 and 351 in 2001–2027 (the days whose `Basis` names IR-15). The other 56
rows have the note «inferred rule IR-15: the part». The 15 procession rows the rule keeps
the procession's have the note «inferred rule IR-15: the part (the procession's, not the
Andastan's)»: Palm Sunday's evening (p472.018–029, 4) and Easter morning (p483.028–048, 6),
before the last psalm, and the evenings of Pentecost (p504.016–022, 3) and the
Transfiguration (p515.058–061, 2), with no psalm after the procession opens. Easter
evening's requiem Gospel (p484.066–067) has «inferred rule IR-15: the part (the requiem's,
not the Andastan's)»: no «Հոգւոց» closes that requiem before the signing, so the rule's
psalm (p484.069) is what ends it. The draft marks these 16 rows where it meets the signing:
each reading of the open part not after the last psalm (`Assigned.part_by_ir15`). Easter
evening's procession Gospel (p484.062–063) is not one: the requiem opens at p484.065 and
ends the procession by the print.

PR #155 (for 3.0.0: the print's readings that are not scripture) gives the part to one
reading that is not a register row: on Easter+28 the Letter of St. Cyril of Jerusalem,
«Թուղթ Կիւրղի» (p492.040–041), printed after Psalm 96 (p492.039–040), the last psalm before
the signing of the fields (p492.046), and before Galatians 6.14–18 (p492.042), takes
`blessing_of_the_fields` in the morning office («Առաւօտու երգ», p492.035).

**Would confirm or overturn.** The Ճաշոց's headings for the Andastan, once it is read; a
service book that prints the Andastan rite in full.

**Status.** Adopted by the maintainer, 2026-12-21. It is in `reading_services.json` since
#112, where the part is served with the service's `basis`; the register's `note` names the
rule.

<a id="ir-16"></a>

### IR-16. On the great days the Annunciation is read once, at the day's first office

**Rule.** When April 7 is Palm Sunday, Great Thursday, Great Friday, Great Saturday or
Easter, the Annunciation's seven readings (p486.073–086) are read once, at the start of the
day's first office. The feast's Midday, which reads them again («Սաղմոս եւ Գիրք եւ
Աւետարան՝ առաւօտեանն է», p487.005–006), is not kept on these days. Where the day prints a
night portion before the Blessing, the feast falls in it, so the seven are `night`. That is
four of the five days:

- Great Friday: «Աւագ Ուրբաթ. ՚ի գիշերին հսկումն է» (p477.004).
- Palm Sunday: «Ծաղկազարդի Կիւրակէ։ Ի գիշերին հսկումն է» (p471.041–042). The day's
  Blessing, «Օրհնութիւն աձ. Որ վերօրհնիս» (p471.045–046), and the Myrrhbearers' Gospel
  (p471.047–048) come before «Առաւօտու երգ» (p471.053).
- Great Saturday prints no vigil but a night portion: «Աւագ Շաբաթ. Ի գիշերին վառեսցեն
  լոյս յաւագ խորանն միայն։ Կանոնագլուխ ըստ ձայնին։ Իսկ յառաջ քան զՕրհնութիւնն՝ զմահու
  Դատեան յատեանն ասա» (p479.078–082). The canon head and «զմահու Դատեան» come before the
  Blessing «ահ.» (p479.082), and «Առաւօտու երգ» follows (p479.085–086).
- Easter: «ԶԱՏԿԻ ԿԻՒՐԱԿԷ. Ի ԳԻՇԵՐԻՆ հսկումն է» (p483.003–004), with the Blessing «ահ.»
  (p483.008) and the Myrrhbearers' Gospel (p483.010–012).

Great Thursday prints no night portion: it opens with the Blessing and «Առաւօտու երգ» (p474.076–077),
so there the seven stay `morning`. The rule changes no reading, only the service a reading
is listed under, and it drops the Midday's re-read entries.

**How this fits IR-13.** IR-13 counts the Blessing as the morning office's first item, and
lists the readings after it as `morning`. The canon puts the feast "before the Blessing"
(p487.012), so the feast falls in the night portion, ahead of the Blessing and of every
reading IR-13 lists as `morning`; on Great Friday both calendars read it in the night office,
before the vigil's hymn and Gospels (Etchmiadzin at the opening, Antelias after the canon).

**What the print says.** For these five days the canon reads «յառաջ քան զօրհնութիւնն՝
զԽորհուրդն անճառն քաղեա իւր սարօքն. եւ ապա զգիրքն եւ զաւետարանն կարդա … Եւ ապա սկսեա՛
զաւուր պատշաճն» (p487.009–017): "before the Blessing, gather 'Ineffable mystery' with its
set, and then read the Book and the Gospel … and then begin the day's own order". The
feast's readings come first, and the day's order follows them. For Lazarus Saturday and
Great Monday to Wednesday the day's Blessing, Book and Gospel come first and then the whole
feast (p487.017–028), so those days keep the feast's Midday. The canon goes on to the Fifty
Days and the Sunday of the World Church (p487.028–036).

**Not printed.** The clause gives the feast a place at the start of the day and says
nothing of its Midday (p487.009–017). On Great Friday the day's own order prints no
«Ճաշու» (p477.004–p480.011). Whether the feast is read in the night portion or at the morning
office, and whether its Midday is kept, are inferred.

**Precedent outside the book.** For Great Friday, both Օրացոյցներ of 2023 (the maintainer's
corpus, `Էջմիածին/2023.txt` and `Անթիլիաս/2023.txt`; line numbers of the extracted text):

- Etchmiadzin, 2023-04-07, reads the feast at the opening of the night office, after
  «Զքէն Գոհանամք» («Զկնի Զքէն Գոհանամքին՝ Աւետման օրհ.», l. 2091–2092) and before the
  vigil's canon «Կանոնագլուխ դձ. Օրհնեա անձն իմ» (l. 2099).
- Antelias, 2023-04-07, reads it after that canon («Կանոնագլուխ դձ. «Օրհնեա անձն իմ
  զՏէր»։ Օրհ. ակ. «Խորհուրդն անճառ»», l. 2043–2045) and before the vigil's hymn «Այսօր ի
  կատարումն» (l. 2050–2051).
- Both give the Midday hour to the Crucifixion alone: «Ի Ճաշու ժամուն կատարեսցեն զկարգ
  Խաչելութեանն» (Etchmiadzin, l. 2131–2132), «Ի ճաշու ժամուն կատարեսցեն զԿարգ
  Խաչելութեանն» (Antelias, l. 2103–2104).

No calendar to hand covers the other four days: Palm Sunday, Great Thursday, Great
Saturday or Easter. The rule extends to them because the print gives all five in one clause
(p487.009–017).

**Applies to.** 91 days in 1924–2532: Palm Sunday 17, Great Thursday 24, Great Friday 18,
Great Saturday 15, Easter 17. Three in 2001–2027: 2007-04-07 and 2012-04-07 (Great
Saturday) and 2023-04-07 (Great Friday). On every one, seven Midday re-read entries go
(637 in 1924–2532, 21 in 2001–2027). On the four days with a printed night portion before the
Blessing the seven readings also move from `morning` to `night`: 67 days and 469 entries in 1924–2532, 3 days and 21 entries in
2001–2027. On the 24 Great Thursdays they stay `morning`. No day's readings change.

**Applied.** In #113, which states it in `reading_services.json` (`basis: "inferred"`): the
seven under `night` on the four days with a night portion, and no Midday re-read. On `main`
before #113 the file pairs these days with the p487.006 re-read rows and lists the seven
under `morning`. The 14 register rows it governs name it in their note: the seven
(p486.073–086), «inferred rule IR-16: the service is night when …», and their Midday re-read
rows (p487.006), «inferred rule IR-16: not read when …».

**Would confirm or overturn.** An Օրացոյց for a year with the Annunciation on Palm
Sunday, Great Thursday, Great Saturday (2007, 2012) or Easter; the Ճաշոց's Annunciation
canon (PDF pp.300–301, its rubric on printed p.296).

**Status.** Adopted by the maintainer, 2026-12-22, superseding the decision of 2026-12-21
to keep the feast's Midday on Great Friday.

<a id="ir-17"></a>

### IR-17. Palm Sunday's John 12.44–50 is read at the Opening of the Doors

**Rule.** On Palm Sunday, John 12.44–50 is read at the Opening of the Doors
(`opening_of_the_doors`, Դռնբացէք), at the end of the evening office, after the print's
John 12.12–23 is read there again at the bema. It is listed under the evening (hour 9), in
the part the print's door Gospel is in, with `basis: "inferred"`.

**Why it is not printed.** The Տօնացոյց does not give Palm Sunday John 12.44–50 at all. It
prints the reading once, as the Midday Gospel of the Wednesday after Second Palm Sunday
(«Աւետարան Յովհ. ԺԲ. 44 Եւ յիսուս աղաղակէր. վ. 50. այնպէս խօսիմ», p499.055–057). The
engine serves it on Palm Sunday because the source does: sacredtradition.am lists it last
on all 26 cached Palm Sundays (2001–2026). Until this rule it was served in `Services`' last,
null group.

**What the print says.** After the evening's Andastan (p472.034–035) the clergy go out to
the narthex «փակեալ ունելով զդուռն եկեղեցւոյն», "keeping the church's door shut"
(p472.036–038), and sing the evening hour's psalmody there (p472.038–080). The dialogue
at the door follows from p472.081: «Բացէք ինձ զդրունս արդարութեան» (p472.086, and again
p473.064), then «Եւ բացցեն զդուռն» (p473.067). Then: «Եւ սկսանիցին Շարական դկ. Զողորմութեան
քո զդուռն բաց։ Եւ ապա՝ Որթիւ։ Աւետարան Յովհ. ԺԲ. 12. Ի վաղիւ անդր. վ. 23 … Զայս
աւետարանս ՚ի բեմն կարդա» (p473.070–074): John 12.12–23, the procession's Gospel
(p472.029), read again at the bema. The day ends there (p473.075–077). The print's part
for the door rite (`opening_of_the_doors`, from «փակեալ ունելով զդուռն», p472.037) is a
reading of the print, and holds only that repeat.

**The Ճաշոց.** At the same point, after the same door dialogue and hymn (Ճաշոց PDF
p176.079–p177.044), the Ճաշոց reads a different Gospel, John 12.44–50 (Ճաշոց PDF
p177.045–068), at the bema. Its rubric then says, in a parenthesis, that the Տօնացոյցs put
another Gospel in its place by mistake (Ճաշոց PDF p177.069–070). The word "by mistake" is on
p177.069, which the machine draft does not flag. The draft flags p177.070, where the two OCR
engines differ from each other and from the draft (one engine on two words, the other on four); on the clause's key words
("another Gospel is put") both engines read as the draft does, and so does the page image
(checked 2026-12-22 by the worker who wrote this entry, not by a person reviewing the run).
Nothing else in the Ճաշոց's
Palm Sunday reads John 12.44–50. The Ճաշոց is cited here by line id only: its OCR is private
until the edition's licensing is settled.

**Against the register's criterion 2.** The book's own practice points the other way: the
print puts John 12.12–23 at the door, and nowhere puts John 12.44–50 on Palm Sunday. So the
rule rests on the Ճաշոց alone, with sacredtradition.am's serving of the reading on the day
(criterion 3); it is adopted because it decides only where that reading is listed.

**What the rule decides.** The Տօնացոյց governs, so its rubric is kept: John 12.12–23 is
still read again at the door. The Ճաշոց's Gospel is read too, after it, in the same part.
The rule settles where to list a reading the engine already serves. It changes no reading,
and it does not follow the Ճաշոց where the Ճաշոց differs from the print (it does not drop
the repeat).

**Precedent outside the book.** The Ճաշոց (Jerusalem, 1967), above. sacredtradition.am
serves the reading on the day, last, but not under any service. No Օրացոյց or other
calendar was checked.

**Applies to.** Every Palm Sunday: 609 days and 609 entries in 1924–2532 (592 Palm Sundays
alone, 17 with the Annunciation, where IR-16 also applies); 27 days and 27 entries in
2001–2027. The print's door repeat of John 12.12–23 takes the part on the same days (a
printed row, `basis: "rubric"`). With these, no reading the engine serves in 1924–2532 is
left with no service (`services.DECLINED` is empty).

**Applied.** `dev/print_pass/services.py`: `ir17`, which puts the reading in the register
row of the print's door Gospel (p473.072–073) with basis `inferred`, and the
`opening_of_the_doors` part in `_PARTS`. That row's note names the rule («inferred rule
IR-17: Palm Sunday's John 12.44-50 is read after it, in its service and part»). Pinned by
`tests/test_reading_services.py` (`TestInferredRule17`, `test_palm_sundays_doors`).

**Would confirm or overturn.** An Օրացոյց or another service book that prints Palm Sunday's
evening with its Gospels; a later Տօնացոյց that prints John 12.44–50 at the door, or keeps
John 12.12–23 there; a reading of the Ճաշոց's page image that changes Ճաշոց PDF p177.069–070.

**Status.** Adopted by the maintainer, 2026-12-22.

---

## Readings decided 2026-12-22

<a id="ir-18"></a>
### IR-18. A feast of the Mother of God on a Saturday, or December 9 on a saints' day, is read alone

**Rule.** When the Birth of the Virgin (September 8), the Presentation of the Virgin
(November 21) or the Conception (December 9) falls on a Saturday, or December 9 falls on a
Monday, Tuesday or Thursday, the feast's readings are read and nothing more. The canon's
Midday rubric, «Եւ ապա զաւուր գիրքն կարդա» (p527.084–086, p546.015–017) or «ըստ աւուր
պատշաճին» (p543.038–041), adds no reading of the day.

**Why it is not printed.** The rubrics are unconditional. No sentence says that the day's
readings are not read on these days.

**Basis in the book.**
- These days have no fast day's readings to add. A Saturday's own readings are a saint's or
  a feast's, even inside a fast (p467.041–059, p470.020–022; `unresolved-conflicts.md` §13).
  The Monday and Tuesday of St. James of Nisibis's fast are saints' days: «Եւ ապա պահք
  սրբոյն Յակոբայ Մծբնայ հայրապետին, բայց տօնք լինին» (p546.022–023; Monday
  p546.024–036, Tuesday p546.037–050). December 9 on a Thursday falls outside the fast, on
  the Thursday after the Second Sunday of Advent, the Fathers of Egypt's day (p545.036).
- On these days the Second Volume prints the feast alone and names no saint beside it. The
  saint the day would otherwise keep is moved. Saturdays: «8. Շբ. ԴԿ. Տօն Ծննդեանն սուրբ
  Աստուածածնի» (p565.048), «21. Շբ. ԳՁ. Տօն Ընծայման» (p559.056), «9. Շբ. ԲՁ. Տօն
  Յղութեան» (p568.041). A Monday: «9. Բշ. ԳՁ. Պահք։ Տօն Յղութեան» (p563.076). A Tuesday:
  «9. Գշ. ԳԿ. պահոց. Տօն Յղութեան» (p561.060).
- So "the day's Book" on these days would be the moved saint's, which the Second Volume has
  put on another day.

**Precedent outside the book.**
- Every cited Antelias and Etchmiadzin entry prints the feast alone on such a day.
  Antelias: 2020-11-21, 2021-12-09, 2023-12-09, 2024-12-09, 2025-12-09. Etchmiadzin:
  2013-12-09, 2014-12-09, 2015-11-21, 2019-12-09, 2020-11-21, 2023-12-09, 2024-12-09,
  2025-12-09, 2026-11-21, 2027-12-09. That is 15 cited entries.
- **Not counted: Antelias 2026-11-21** (a Saturday; read 2026-12-27). It prints the Advent
  fast's Tuesday pair, Colossians 1.12–23 and Luke 11.27–32 (p543.061–067), before the
  feast's seven. The pair is the Tuesday's, which the edition has printed already on
  2026-11-17, and the Saturday has no pair of its own; Antelias 2023-11-21, the fast's
  Tuesday, prints the same list. So it is classed as the calendar's misprint, a list copied
  from another year, not as a reading of the day's Book (`../verification/oratsoyts.md`
  §10.1). Antelias 2020-11-21, a Saturday, has the feast alone.
- Two Etchmiadzin entries are uncited and not counted. 2017-12-09 gives the feast's
  office with no readings and no rubric. 2018-09-08, a Saturday, gives the feast's Book and
  Gospel at the morning office and at Midday the canon's rubric, both uncited. Its Midday
  rubric, uncited, is the same as Constantinople 2021-12-09's (next bullet), whose morning
  office is cited. The two Sees mean different things by the rubric. On every cited
  September 8 but the Sunday 2024-09-08, Etchmiadzin cites the feast's own four under it
  (`unresolved-conflicts.md` §10), so its uncited rubric most likely means the feast
  alone. Constantinople's one cited entry under the rubric, 2021-09-08, cites the
  day's pair, so its uncited rubric most likely means the day's readings.
- **Against it: Constantinople 2021-12-09** (a Thursday; read 2026-12-23, after the rule was
  adopted). At the morning office it reads the feast's Book and Gospel. At Midday it prints
  the canon's rubric to read the day's Book, with no citation, and it marks the day a fast.
  It does not say which readings it means: its Fathers of Egypt are on December 7, as the
  engine's are, and its Wednesday and Friday of that week carry their own pairs. But it
  does not read the feast alone, as Antelias does on the same day. Reviewed by the
  maintainer 2026-12-23: an uncited contrary entry, recorded for future reference. IR-18 is
  kept as adopted, because it rests on the print's structure and Antelias reads the feast
  alone that day. Constantinople 1829 and 1836 are on hand as scans (`resources/oratsoyts/Կոստանդնուպոլիս/`), not yet read; they would show
  whether Constantinople reads the day's Book on such a day.
- sacredtradition.am serves the feast alone on all 22 cached days (2001–2026).
- The Ճաշոց's Birth canon names Saturday as the day on which the morning's Book and Gospel
  are read in place of the day's (Ճաշոց PDF p655.071–072). Its Conception canon names four
  days (p770.049–051). The first is printed «Է» on the scan, most likely a misprint for
  «Ե», Thursday (maintainer, 2026-12-22). The others are Saturday, Monday and Wednesday.
- **Where the Ճաշոց differs.** Its Conception canon does not list Tuesday, so on a Tuesday it
  keeps the day's Book. The calendars read the feast alone on a Tuesday (Etchmiadzin
  2014-12-09; both 2025-12-09), and the Տօնացոյց's Tuesday of the fast is a saints' day
  (p546.037–050). The rule follows the print's structure and the calendars. (The
  Ճաշոց's Wednesday was IR-19's, withdrawn 2026-12-27: `unresolved-conflicts.md` §7. Whether
  its first letter is Thursday is open: `../verification/chashots.md` §1b.)

**Applied.** The engine's existing service, unchanged: 521 days in 1924–2532. They are
September 8, November 21 and December 9 on a Saturday (88, 88 and 85 days), and December 9
on a Monday, Tuesday or Thursday (86, 88 and 86). 22 of them fall in 2001–2026, all
`validated-composite`. Like IR-12, the rule is named in `Basis` since 3.1.0 (#81). Before
2026-12-22 this service was described in `../verification/oratsoyts.md` §5.4 and listed
for review in issue #91, but not registered. Which service reads the feast's readings on
these days is [IR-26](#ir-26): the morning office, then the Midday again.

**What is left to the rubric.** December 9 on a Friday, and September 8 and November 21 on
a weekday (`unresolved-conflicts.md` §8, §10, §13), and December 9 on a Wednesday (§7;
IR-19, which read it alone, was withdrawn on 2026-12-27).

**Would confirm or overturn.** A calendar that prints the day's readings beside the feast
on one of these days. None of the 15 cited Antelias and Etchmiadzin entries does;
Constantinople 2021-12-09 prints the rubric but cites nothing. Constantinople 1829 and 1836 are on hand as scans (`resources/oratsoyts/Կոստանդնուպոլիս/`), not yet read. Antelias 1967 (read 2026-12-23) cites no readings on any page read; on 1967-12-09, a Saturday, it
prints the canon's Midday rubric «Ապա զաւուր Գիրքն կարդա», uncited. Antelias's cited
entries for 2020–2025 read the feast alone on these days, so the rubric looks copied from
the canon rather than read, and an uncited rubric is not counted either way.

**Status.** Adopted by the maintainer, 2026-12-22. Kept as adopted on 2026-12-23, with
Constantinople 2021-12-09 recorded against it.

<a id="ir-19"></a>

### IR-19. The Conception on a Wednesday is read alone (withdrawn)

**Rule.** When the Conception of the Holy Mother of God (December 9) falls on a Wednesday,
the feast's four readings are read (Song of Songs 6.3–8, Malachi 3.1–2, Galatians 3.24–29,
Luke 1.39–56; p546.004–012), and the Wednesday's own pair is not: the canon's Midday rubric
«Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" (p546.015–017), does not reach
a Wednesday.

**Why it is not printed.** The rubric names no weekday. The Wednesday is a fast weekday
with readings of its own: every December 9 on a Wednesday is the third day of St. James of
Nisibis's fast (p546.022–023), whose Wednesday reads 2 Thessalonians 2.1–16 and Luke
14.25–27 at Midday (p546.051–056). Read by itself the rubric adds that pair, and until
2026-12-23 the engine served it (IR-8, which dropped it, was withdrawn on 2026-12-11).

**Basis in the book.** None stronger than its silence. The print sets the Wednesday's pair
out in the same week as the Monday and Tuesday it calls saints' days (p546.022–050), and
its rubric is the same as the Birth of the Virgin's (p527.084–086), which IR-12's table
keeps on every weekday. The rule rests on the sources below.

**Precedent outside the book.**
- The Ճաշոց's Conception canon names four days on which the morning's Book and Gospel are
  read in place of the day's: Thursday (printed «Է», most likely a misprint for «Ե»),
  Saturday, Monday and Wednesday (Ճաշոց PDF p770.049–051; `../verification/chashots.md`
  §1b). Wednesday is among them; Friday is not.
- The Օրացոյցներ: Antelias and Etchmiadzin on 2020-12-09, Etchmiadzin on 2015-12-09, and
  Antelias on 2026-12-09 (read 2026-12-27, marked «Պահք»), print the feast's four alone.
- The Armenian Liturgical Companion: the feast alone on 2020-12-09 and 2026-12-09.
- **Against:** sacredtradition.am serves the feast's four, then the Wednesday's pair, on all
  four cached Wednesdays (2009, 2015, 2020, 2026).
- **Against: Etchmiadzin 2026-12-09** (read 2026-12-26, after the rule was adopted). It
  marks the day «Պահք», reads the morning office's Book and Gospel uncited, and cites at
  the Liturgy the Wednesday's pair alone (p546.051–056), after the print's Midday hymn: the
  print's layout, the feast in the morning and the day's Book at Midday (p546.004–017), as
  Etchmiadzin reads November 21 in 2024 and 2025. So the Mother See's editions split on the
  day (2015 and 2020 against 2026), and the case this rule names as overturning it has
  occurred (`unresolved-conflicts.md` §7; `../verification/oratsoyts.md` §9.4). The
  Companion's 2026-12-09, which links this page, lists the feast alone, and so does
  Antelias 2026: the two 2026 calendars split.

**Why it is adopted though the rubric is unconditional.** The maintainer, 2026-12-23: the
Տօնացոյց does not call out this exception, so the engine had assumed the default, "but
there is strong support in Օրացոյց and Ճաշոց that to me speaks louder than the silence of
the Տօնացոյց". The Ճաշոց and the calendars agree on the Wednesday, and the Ճաշոց states it
as a rubric. On a Friday they do not agree (the Ճաշոց keeps the pair), and the pair is kept
(`unresolved-conflicts.md` §8).

**Applies to.** December 9 on a Wednesday: 88 days in 1924–2532, 4 in 2001–2027 (2009,
2015, 2020, 2026), the next 2037.

**Applied.** `armenian_lectionary/engine.py`: `_EMBEDDED_ALONE_ON_WEEKDAY` and
`_embedded_inferred_rule`, read by `_embedded_composite` and `_tier_embedded_composite`.
The day is served `Source: generative-composite`, `Confidence: inferred-rule`, with a `Note`
naming the rule (`_NOTE_CONCEPTION_ON_WEDNESDAY`). The source's pair on the four cached
Wednesdays is registered in `dev/source_corrections.INFERRED_RULE_REMOVALS`. Pinned by
`tests/test_print_corrections.py` (`TestTheConceptionOnAWednesdayIsReadAlone`,
`TestInferredRuleDaysSayWhichRule`).

**Would confirm or overturn.** An Օրացոյց that prints the Wednesday's pair beside the feast
on December 9: Etchmiadzin 2026 does (above), and the next such day is 2037; a second
witness to the Ճաշոց's practice; a reading of the Ճաշոց's page image that changes
p770.049–051.

**Applied, until its withdrawal.** The **Applied** paragraph above describes the code as it stood from
2026-12-23 to 2026-12-27; all of it was removed with the rule, and the Wednesday's pair is
served again.

**Status.** Withdrawn by the maintainer, 2026-12-27 (adopted 2026-12-23). Never reuse the
number.

**Why it was withdrawn.**
- The maintainer follows the print's rubric, which is unconditional: «Եւ ապա զաւուր գիրքն
  կարդա» (p546.015–017) names no weekday. The Mother See's latest edition, Etchmiadzin
  2026, prints the Wednesday's pair at the Liturgy on 2026-12-09, after the feast at the
  morning office, as the print lays the day out (`../verification/oratsoyts.md` §9.4).
- It keeps the day's readings: the Wednesday's 2 Thessalonians 2.1–16 and Luke 14.25–27
  (p546.051–056), which the print sets out for the day, are read.
- It makes the Wednesday consistent with the Friday, which keeps the pair by the same
  rubric (`unresolved-conflicts.md` §8).
- Etchmiadzin 2015 and 2020, Antelias 2020 and 2026, the Companion and the Ճաշոց's list
  read the feast alone (Antelias 2026-12-09, read 2026-12-27, the same day as Etchmiadzin
  2026's pair: the two 2026 calendars split). That disagreement is now recorded against the
  served reading
  (`unresolved-conflicts.md` §7; `../verification/oratsoyts-errata.md`), not followed.

The engine serves the feast's four, then the pair, `validated-composite`, as it did until
2026-12-23 and as 2.2.1 does: 88 days in 1924–2532, 4 in 2001–2027 (2009, 2015, 2020,
2026).

---

## Readings served as the Ճաշոց's excerpts

<a id="ir-20"></a>

### IR-20. Palm Sunday's two Song of Songs readings are served as the Ճաշոց's excerpts

**Rule.** On Palm Sunday the two Song of Songs readings are served as the pieces the Ճաշոց
(Jerusalem, 1967) reads, not as the spans the Տօնացոյց prints:

| Office | The print | Served (`ReadingsList`, `citation`, `ranges`) |
|---|---|---|
| morning (Andastan) | «Երգ երգոց. Բ. 8. Ձայն եղբօրորդւոյ իմոյ. վ. Զ. 11. անդ տաց զստինս իմ քեզ», then «Այս ՚ի յԵրգ երգոցէն աստուստ և անտուստ է ժողովեալ», "this is gathered from here and there in the Song of Songs" (p471.058–061) | `Song of Solomon 2.8-16, Song of Solomon 4.16, Song of Solomon 6.8-11` |
| Midday | «Երգ երգոց. Ա. 1. Համբուրեսցէ զիս. վ. Բ. 3. ՚ի կոկորդի իմում» (p471.085–087), with no such note | `Song of Solomon 1.1-4, Song of Solomon 1.6, Song of Solomon 1.9-11, Song of Solomon 1.2, Song of Solomon 5.10, Song of Solomon 2.3` |

`printed` keeps the print's span on both (`Song of Solomon 2.8-6.11`, `Song of Solomon
1.1-2.3`), and `mid_verse` flags the pieces that start or end inside a verse.

**Why it is not printed.** The print names no pieces. For the morning reading it says the
reading is gathered, and gives only its first and last words. For the Midday reading it
gives a plain span, incipit and explicit, with no mark that anything inside it is left out.

**What the Ճաշոց gives.** Each reading is printed whole under one heading, with no inner
numbers: the morning's on Ճաշոց PDF p167.013-054 (printed p.161), closed by the same note
as the print's; the Midday's on Ճաշոց PDF p170.024-055 (printed p.164). Both were checked on
the page image. The pieces, mapped by their words onto the 1895 Grabar Bible, are in
[`../verification/chashots.md`](../verification/chashots.md) §1a; the bases served are in
[`print-alignment.tsv`](print-alignment.tsv) (rows p471.058-059 and p471.086-087, `check`
`decided`). The Ճաշոց is cited here by line id only.

**Basis.** The Ճաշոց's cento, approved by the maintainer on 2026-12-22. Against the
register's three conditions:

1. Neither reading's pieces are printed (above).
2. For the morning reading the book's own note points to a selection, and the Ճաշոց's
   pieces lie inside the printed bounds and end on the print's explicit. For the Midday
   reading the book points the other way: it prints a span with no note, and the Ճաշոց's
   reading leaves out what the span covers of 1:5, 1:6 (all but a phrase), 1:7–8, 1:11b and
   1:12–2:2, echoes 1:2b out of order, and reads a phrase of 5:10, which lies outside the
   printed bounds.
3. The only outside precedent is the Ճաշոց. sacredtradition.am serves both as continuous
   spans (`Song of Solomon 1.2-2.3`; `2.8-6.12`, with 4.16 and 6.9-11 apart). The seven
   Օրացոյց editions compared print the Midday reading as `Song 1.1-2.3`
   ([`../verification/oratsoyts.md`](../verification/oratsoyts.md)). A calendar cites a
   reading by its bounds, so it neither confirms nor overturns the pieces.

So the morning reading's excerpts clarify a print that says it is excerpted, and the
Midday reading rests on the Ճաշոց alone. This is one of two places where the engine serves
the Ճաշոց's verses where the print states a plain span; the other is the Holy Forefathers'
1 Samuel ([IR-21](#ir-21)). It is adopted because the incipit and explicit are the print's,
so the reading the print names is still the one read.

**What the rule decides.** The verses served inside each printed reading. It does not add
or drop a reading, and it does not change a reading's service (both are `basis:
"rubric"`). The source's separate Song 4.16 and 6.9-11 are not served on Palm Sunday, but
that rests on the print: the printed span 2.8-6.11 holds both, so serving them apart would
read them twice (`print-serve.tsv`, rule `piece`, maintainer, 2026-12-22).

**Applies to.** Every Palm Sunday: 609 days in 1924–2532 and 27 in 2001–2027, two readings
each. No other day serves either printed span.

**Applied.** [`print-alignment.tsv`](print-alignment.tsv), rows p471.058-059 (`Song of
Solomon 2.8-6.11`) and p471.086-087 (`Song of Solomon 1.1-2.3`), whose `grabar` lists are
the pieces and whose notes name this rule; projected into `data/print_alignment.json` by
`python -m dev.print_pass.align_project`. The [`reading-services.tsv`](reading-services.tsv)
rows for the two readings name it in their note and `rules` (`services.IR20_CENTOS`), and
since 3.1.0 their items' `rules` and the day's `Basis` name it (#81).

**Would confirm or overturn.** A Ճաշոց or Տօնացոյց of another edition that prints the Midday
reading with inner numbers or a "gathered" note, or as a continuous reading; an Օրացոյց or
service book that prints the pieces; a reading of the Ճաշոց's page images that changes
Ճաշոց PDF p167.013-054 or p170.024-055.

**Status.** Adopted by the maintainer, 2026-12-22.

<a id="ir-21"></a>

### IR-21. The Holy Forefathers' Genesis and 1 Samuel readings are served as the Ճաշոց's excerpts

**Rule.** On the feast of the Holy Forefathers (`forefathers_adam_abel_seth`) the Midday's
Genesis reading and its 1 Samuel reading are served as the excerpts the Ճաշոց (Jerusalem,
1967) reads, each excerpt an entry of its own, with `printed` the excerpt:

| The print | Served (`ReadingsList`, `citation`, `printed`) |
|---|---|
| «Գիրք Ծննդոց. Դ. 1. Եմուտ ադամ առ եւա. վ. Ծ. 26 ՚ի տապանի յեգիպտոս», then «Քաղուածոյ է ընթերցուածս», "this reading is excerpted" (p518.008–010) | ten entries: `Genesis 4.1-8`, `Genesis 5.3-11`, `Genesis 5.23-24`, `Genesis 5.32`, `Genesis 9.28-29`, `Genesis 14.14-20`, `Genesis 25.7-11`, `Genesis 35.27-29`, `Genesis 49.32-50.13`, `Genesis 50.24-26` |
| «Գիրք ա. Թագ. ԺԵ. 34. Եւ գնաց սամուէլ. վ. ԺԶ. 13. յարիմաթեմ» (p518.016–017), with no such note | two entries: `1 Samuel 15.34-35`, `1 Samuel 25.1` |

The shape differs from IR-20's, where each cento is one entry with several `ranges` and
`printed` keeps the print's span. Here the print's spans, Genesis 4.1-50.26 and 1 Samuel
15.34-16.13, are served nowhere, and `printed` is not the print's citation.

**What is printed.** Both readings, in the Midday (p518.005–008), each with its first and
last words. For Genesis the print gives the outer verses, 4:1 and 50:26, and says that the
reading is excerpted, but names no excerpt. For 1 Samuel it gives one run, 15:34 to «ԺԶ. 13.
յարիմաթեմ», with no note.

**What is inferred, and why.**
- The ten Genesis pieces. The print names none. They are the Ճաշոց's, under one heading
  (printed pp. 168–171; [`../verification/chashots.md`](../verification/chashots.md) §1).
- The 1 Samuel pieces. The line image reads «ԺԶ. 13» clearly, and 16:13, the close of the
  anointing of David, does end on the print's last word, «յարիմաթեմ». The print marks no
  excerpt here, as it does for Genesis on the same page. The Ճաշոց's 1 Samuel (printed
  pp. 170–171; [`../verification/chashots.md`](../verification/chashots.md) §1) is an
  excerpt: it opens «Եւ գնաց Սամուէլ» (15:34) and reads 15:34-35 and then 25:1, Samuel's
  death, stopping on «յԱրիմաթեմ» inside 25:1, cut before "and David arose". It opens and
  closes on the print's words, and the print's line is taken to refer to that excerpted
  reading. So 25:1 is inferred from the Ճաշոց, not printed: `1 Samuel 25.1` is the one served
  citation the print gives nowhere ([`print-citations.tsv`](print-citations.tsv), match
  `none`), and its item cites the line of the run it is taken from, p518.016-017
  (maintainer, 2026-12-29).
- The shape: one entry per excerpt, as sacredtradition.am serves them, kept when 3.0.0 began
  serving the print's citations.

**Basis.** Against the register's three conditions:

1. Neither reading's pieces are printed (above).
2. For Genesis the book's own note says the reading is excerpted, and the Ճաշոց's pieces lie
   inside the printed bounds: they open on the print's incipit (4:1) and close on its
   explicit (50:26). For 1 Samuel the book's evidence is the feast's own:
   - it names Samuel, not David, among the forefathers (p517.084–091). Its readings follow
     the list in order, and each gives the death of those it names: Abel, Adam, Seth, Enos,
     Noah, Abraham, Isaac, Jacob, Joseph, Aaron, Moses, Joshua and Eleazar. Only Enoch and
     Melchizedek have another scene, and Scripture records no death for either. Samuel's
     death is 25:1; 16:1-13 is the anointing of David, whom the feast does not name;
   - its Epistle and Gospel are about those deaths: Hebrews 11.1-31 says "These all died in
     faith" (11:13), and Luke 20.34-40 answers that "all live unto him";
   - on other Old Testament saints' days the print reads the saint's death: David's day
     «Մահ Դաւթի», 1 Kings 2.1-11 (p548.038–039), and Elisha's his last illness and death,
     2 Kings 13.14-21 (p512.041–042). It reads David's anointing as king from 2 Samuel 5 on
     his own day (p548.037), and 1 Samuel 16 nowhere else but 16.12-14 in Pentecost week
     (p505.019);
   - every other reading that day closes on the Ճաշոց's last words, some of them inside a
     verse.
3. The Ճաշոց prints the pieces; sacredtradition.am serves the same twelve, and Vemkar
   (2019-08-08) reads the same 1 Samuel. **Against:** the Antelias Օրացոյց (2020–2026)
   prints the print's bounds, Genesis 4.1-50.26 and 1 Samuel 15.34-16.13
   ([`../verification/oratsoyts.md`](../verification/oratsoyts.md) §3,
   [`../verification/oratsoyts-cross-edition.md`](../verification/oratsoyts-cross-edition.md)),
   and the Companion prints 1 Samuel 15.34-16.13 ([`../verification/chashots.md`](../verification/chashots.md)
   §1). A calendar cites a reading by its bounds, so for
   Genesis it neither confirms nor overturns the pieces; for 1 Samuel both keep the print's
   «ԺԶ. 13».

So the Genesis pieces clarify a print that says the reading is excerpted, as IR-20's
morning reading does, and the 1 Samuel pieces take the print's run for the Ճաշոց's excerpted
reading, which the print does not mark. The incipit and the last word are the print's in
both; 25:1 is the Ճաշոց's, not the print's.

**What the rule decides.** Which verses of the two printed readings are served, and that each
excerpt is its own entry. It does not add or drop a reading, and it does not change a
reading's service (all twelve are `midday`, `basis: "rubric"`). Nothing served changes with
the rule: the engine served these twelve before 3.0.0, from the source.

**Applies to.** Every feast of the Holy Forefathers: 609 days in 1924–2532 and 27 in
2001–2027, twelve entries each.

**Applied.** [`print-serve.tsv`](print-serve.tsv): the ten Genesis rows, rule `excerpt`
(`serve.EXCERPT`), and the 1 Samuel row (p518.016-017, `1 Samuel 15.34-35`); 25.1, which no
line prints, is an alias of that line (`services.ALIASES`), so its item cites it. [`print-alignment.tsv`](print-alignment.tsv): the ten
Genesis rows (p518.008-009), the 1 Samuel row (p518.016-017) and the `1 Samuel 25.1` row,
`check` `decided`, whose notes name this rule. The [`reading-services.tsv`](reading-services.tsv)
rows for the two readings name it in their note and `rules` (`services.IR21_EXCERPTS`), and
since 3.1.0 their items' `rules` and the day's `Basis` name it (#81).

**Would confirm or overturn.** A Տօնացոյց or Ճաշոց of another edition that numbers the
pieces, or prints 1 Samuel as 15:34-16:13 with no break; an Օրացոյց or service book that
prints the pieces; a reading of the Ճաշոց's page images that changes printed pp. 168–171. A
decision to serve each reading as one entry with several `ranges` and `printed` the print's
span, as IR-20 does, would change the shape and not the verses.

**Status.** Adopted by the maintainer, 2026-12-23, registering the serving decided on
2026-12-11 (Genesis) and 2026-12-18 (1 Samuel). 1 Samuel restated 2026-12-29: the print's
line refers to the Ճաշոց's excerpted reading, and 25:1 is inferred from the Ճաշոց; neither
end is read as a misprint, and the 25.1 item cites p518.016-017.

---

## Days the print numbers but does not date

<a id="ir-22"></a>

### IR-22. The Nativity fast's numbered days, and the days just outside the great feasts

**Rule.** Three placements, around the Fast of the Nativity and Theophany (December 30 to
January 4):

- **(a) The numbered days.** The print's four numbered sets, "the first day" to "the fourth
  day" (p549.035–058), are read in order on the fast's days that are not a Friday, a
  Saturday or a Sunday. The Friday, the Saturday and the Sunday read their own sets. The
  fourth set is read only when the fast has four such days, that is when January 5 is a
  Friday, a Saturday or a Sunday.
- **(b) A Wednesday December 23.** When December 23 is a Wednesday, before the first great
  feast (David and James, on Thursday December 24), it reads the Wednesday "among the great
  feasts" pair, Hebrews 5.11–6.8 and Luke 18.18–27 (p549.013–018).
- **(c) December 29.** When the last great feast, the Sons of Thunder, falls on December 28
  and December 29 is a Wednesday, a Friday or a Sunday, December 29 reads that weekday's set
  "among the great feasts" (p549.013–032).

**What is printed.**
- p548.020–023: before the Theophany fast, four days are counted for the great feasts,
  "without Wednesday and Friday and Sunday", as the Taregir shows.
- p549.010–032: «Ի մէջ աւագ տօնից պատահեալ չորեքշաբաթ և ուրբաթ և կիւրակէ՝ յառաջ քան
  զՅայտնութեան պահքն», "a Wednesday, Friday and Sunday that fall among the great feasts,
  before the Theophany fast". Then a set for each.
- p549.033–034: then the fast, "and no feasts occur".
- p549.035–058: four days headed by ordinal only, «Յառաջնում աւուր» ("on the first day") to
  the fourth, each with a Hebrews and a Luke reading.
- The fast's own Friday (p549.059–064), its Saturday, Basil and his companions
  (p549.065–079), and the Sunday in the fast (p549.080–088).

The print does not say on which dates the four numbered days fall. Nor does it say whether
a Wednesday before the first feast, or a day between the last feast and the fast, is "among"
the feasts.

**What is inferred.**
- (a) The mapping. "The first day" could be read as the fast's first calendar day. It is
  read instead as the first day without a set of its own. The day's name keeps the
  calendar's count. For example, 2023-01-02, the fast's fourth day, is named "Fourth day of
  the Fast of Nativity" and reads the first set (Hebrews 7.26–8.13, Luke 20.1–8). So the
  name's number and the set's number differ on 1,219 days.
- (b) and (c): that the rubric's "among the great feasts" reaches these days.
  - For (b): the Advent week the Wednesday falls in prints no Wednesday of its own, and the
    Second Volume's row gives the day only a hymn (p559.090).
  - For (c): the Second Volume names the day the fast's Barekendan, with no proper
    (p563.086–087, p568.054, p573.023–025).

**Basis in the book.**
- The arithmetic fits only (a). The six days of the fast always include at least two of
  Friday, Saturday and Sunday, so they never hold more than four other days. The print gives
  four numbered sets.
- The print counts the great feasts the same way: four days, leaving out the weekdays that
  have sets of their own (p548.020–023).
- (b): the Second Volume's row gives the day a penitential hymn (p559.090), as the
  "among the feasts" Wednesday has («Հարց ապաշխարութեան», p549.013). That is weak support.
- (c): the day lies before the fast, inside the rubric's "before the Theophany fast"
  (p549.011–012). That is better ground than (b)'s.

**Precedent outside the book.**
- **Antelias 2020–2026** (the Օրացոյց, summarised).
  - (a): it prints the Midday readings on the fast's days. On every day checked it places
    the four sets the same way. It names each day by its calendar count, as the engine does.
    Examples: 2020-01-01 and 2020-01-02 (the third and fourth sets), 2023-01-02 (the fourth
    day, with the first set), 2024-01-01 to 2024-01-04 (the fourth set on January 4), and
    2026-01-01 (a Thursday, the third set) and 2026-01-02 (a Friday named the fourth day,
    with the Friday's set).
  - (b): on 2020-12-23 and 2026-12-23, Wednesdays, it prints the "among the feasts"
    Wednesday pair, with David on December 24.
  - (c): it prints the weekday's "among the feasts" set on 2021-12-29 (a Wednesday),
    2023-12-29 (a Friday) and 2024-12-29 (a Sunday).
- **sacredtradition.am** serves the same on every cached year (2001–2026). The engine
  serves these days from its validated table.
- **Etchmiadzin** cites, of the numbered days, only January 1's. Six editions place the set
  as the engine does (2013–2015, 2020, 2025, 2026). 2016 and 2027, both Fridays, read the
  third set where the print gives the Friday its own; two editions in the same week, so
  classed as the publisher's own reading. 2019 reads the first set on the second day and
  is classed as a misprint ([`unresolved-conflicts.md`](unresolved-conflicts.md) §15).
- **The Ճաշոց** heads the four sets by the same bare ordinals (Ճաշոց PDF p805.054, p806.058,
  p807.048), so it does not settle the mapping.

**What the rule decides.** Which date reads which printed set. No reading changes: the
engine served these sets on these days before the rule was written, and still does.

**Applies to** (days in 1924–2532 / 2001–2027):

| Case | Days |
|---|--:|
| (a) a numbered set is read | 2,088 / 94 |
| (a) of which the fourth set | 260 / 12 |
| (a) of which the name's number differs from the set's | 1,219 / 54 |
| (b) Wednesday December 23 (2009, 2015, 2020, 2026) | 88 / 4 |
| (c) December 29: 86 Wednesdays, 85 Fridays, 86 Sundays (in 2001–2027: 2002, 2004, 2006, 2010, 2013, 2017, 2019, 2021, 2023, 2024, 2027) | 257 / 11 |

**Applied.** The engine's existing service, unchanged. All 2,433 days are served by the
validated table (`Source: validated-table`). The readings are `midday`: the first day by its
«Ճաշու» (p549.036), and the other three by IR-14. Like IR-12 and IR-18, the rule is named
in `Basis` since 3.1.0 (#81), and on the readings it dates.

**Would confirm or overturn.**
- A calendar that places the numbered sets by calendar day, or reads a Wednesday December 23
  or a December 29 otherwise.
- A rubric outside pp.453–551 that dates the numbered days.

**Status.** Adopted by the maintainer, 2026-12-23. It records the service the engine already
gave and changes no reading.

## Joined days read whole, decided 2026-12-23

Two kinds of day name two printed propers, and until 3.0.0 the engine served the source's
choice of one. Both are now read whole, under the keep-by-default stance of IR-4, IR-5,
IR-7, IR-10 and IR-11 (`unresolved-conflicts.md`, the opening note). Both are applied by
`engine._serve_joined_days`, a post-pass that runs after the day's `ObservanceIds` are
settled and before the print's citations are served, so the rule reaches the day whichever
tier served it. The days are served `Source: generative-composite`, `Confidence:
inferred-rule`, with a `Note` naming the rule. Where the source has the day, what the rule
adds is registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`.

<a id="ir-23"></a>
### IR-23. The First Sunday after the octave on the Barekendan of the Catechumens reads both Middays

**Rule.** When the First Sunday after the octave of the Nativity falls on the Barekendan
Sunday of the Fast of the Catechumens, the day reads the First Sunday's proper (its morning
Gospel and its Midday) and then the Barekendan's Midday: Luke 4.14–30 at the morning office;
at Midday Isaiah 54.1–13, 1 Timothy 1.1–11, John 2.1–11, then Isaiah 61.10–62.9,
2 Timothy 2.15–26, John 6.15–21.

**What is printed.**
- The First Sunday after the octave (p459.077–090): the Harts «Ծագումն միածնի»; at morning
  Luke 4.14–30; at Midday Isaiah 54.1–13, 1 Timothy 1.1–11, John 2.1–11.
- The Barekendan Sunday of the Catechumens (p462.038–049): its own Harts «Փառաւորելով» and
  a Midday only, Isaiah 61.10–62.9, 2 Timothy 2.15–26, John 6.15–21.
- In types Դ to Ժ the Second Volume names this Sunday the Barekendan and gives it the First
  Sunday's Harts, «Ծագումն միածնի» (p564.019–020, p566.061–062, p568.077–078,
  p571.013–015, p573.045–046, p575.068–069, p577.065–066). p464.035–045 says that in types
  Ա to Ժ these Sundays' Harts are not fixed.
- No sentence says which Midday is read, or whether the First Sunday's morning office keeps
  its Gospel. The Ճաշոց repeats the Barekendan's rubric with no such clause (Ճաշոց PDF
  p57.080).

**What is inferred.** That both Middays are read, and the First Sunday's first. The Second
Volume's Harts make the morning office the First Sunday's, Gospel included, and the day
keeps its readings where the print does not drop them. The First Sunday's set comes first
because its office opens the day, as the octave day's does under IR-4. Until 3.0.0 the
engine served the source's mix, the First Sunday's morning Gospel and the Barekendan's
Midday, so the First Sunday's Midday was read on no day of the year in 125 of the 126
years (in 1940 it is read on July 21, Easter+119, where the summer borrows the Sundays after
the octave, p519.044–049; it is now read on January 14 as well).

**Precedent outside the book.** The sources split:
- **For the First Sunday's Midday:** Etchmiadzin 2013-01-20 heads the day as the First
  Sunday after the Nativity, reads that Sunday's Midday three (Isaiah 54 to verse 14), and
  names the Barekendan after the Midday.
- **For the Barekendan's Midday:** Etchmiadzin 2016-01-17 has the same layout with the
  Barekendan's three at Midday, and sacredtradition.am serves the First Sunday's morning
  Gospel and the Barekendan's three on all four cached days (2002, 2005, 2013, 2016).
- No source to hand reads both. So the split is between two halves of one day, and the
  rule keeps both (maintainer, 2026-12-23).

**Applies to.** 126 days in 1924–2532, in types Դ to Ժ; 110 in 2001–2532; 5 in 2001–2027:
2002-01-20, 2005-01-16, 2013-01-20, 2016-01-17 and 2027-01-17. Not to the 11 days in types
Ա and Գ where the First Sunday after the octave is Easter−63 (2008-01-20 the only one in
2001–2027): they read that Sunday's own Midday, and the First Sunday's proper is read at
Easter+119 ([`tonatsooyts-prelent-cohort.md`](tonatsooyts-prelent-cohort.md#when-the-sunday-after-the-fast-is-the-first-sunday-after-the-octave-p-464)).

**Applied.** `engine._first_sunday_on_barekendan`, in `engine._serve_joined_days`, on a day
whose `ObservanceIds` hold `first_sunday_after_nativity` and `eve_of_fast_of_catechumens`;
the First Sunday's set is the table's (`PnSun` key `1`). The three readings the source
lacks on the four cached days are registered in
`dev/source_corrections.INFERRED_RULE_ADDITIONS`. Pinned by
`tests/test_print_corrections.py` (`TestTheFirstSundayOnTheBarekendanReadsBothMiddays`,
`TestInferredRuleDaysSayWhichRule`). Recorded in `unresolved-conflicts.md` (departures,
row 7a).

- **Etchmiadzin 2027-01-17** (read 2026-12-26) has 2016's layout: the Barekendan's three
  alone at Midday.

**Would confirm or overturn.** An Օրացոյց for 2002 or 2005, or an Antelias one for
2027-01-17; another Etchmiadzin or Antelias year of types Դ to Ժ; a Ճաշոց or typikon clause
for the day.

**Status.** Adopted by the maintainer, 2026-12-23.

<a id="ir-24"></a>
### IR-24. Sts. Gordius, Polyeuctus and Grigoris are read beside the canon named before them

**Rule.** On a day that names Sts. Gordius, Polyeuctus and Grigoris after another canon,
both sets are read whole at Midday: the first-named canon's readings, then theirs, Wisdom
2.23–3.8, Isaiah 16.9–12, 2 Corinthians 5.1–5, Luke 21.12–19.

**What is printed.**
- Their canon, «Ապա սրբոց վկայիցն՝ Գորդիոսի, Պօղիքտոսի, եւ Գրիգորիսի», is a Midday
  alone, with no hymns of its own: Psalm 115, then Wisdom 2.23–3.8 (p461.086–087), Isaiah
  16.9–12 (p461.088–089), 2 Corinthians 5.1–5 (p461.090–091), Luke 21.12–19
  (p461.092–093). Isaiah 16.9–12 is printed nowhere else in the book.
- The Second Volume names them in 33 rows (p558.057–p638.025), always second, after «- և»: after Cyricus and
  Julitta, or after Vahan of Goghtn. One row names three canons, Cyricus and Julitta, Vahan
  of Goghtn, and Gordius (p588.039–042), and the ԾԽ leap note keeps Gordius with Vahan
  (p584.064–065). They never head a day.
- The print never says whose readings a joined day takes. IR-2, the first-named canon's,
  is itself inferred.

**What is inferred.** That their readings are read, after the first-named canon's. Under
IR-2 alone their proper is read on no day of any year: until 3.0.0 it was the one printed
proper the engine never served (`tests/test_reading_services.py`,
`NOT_SERVED_ON_ITS_DAY`), and Isaiah 16.9–12 the one printed citation served on no day. The
maintainer said that their readings must be served somewhere (2026-12-19), and chose, of
three options, (c) both sets whole, over (a) the first canon's alone and (b) the second canon's
Gospel in place of the first's (2026-12-23).

**Two Gospels at Midday are not new.** Before this rule, 751 day-instances in 1924–2532
already read two Gospels at Midday: Great Thursday on every year, as printed (609, the
Annunciation's 24 among them), and the days IR-4, IR-5, IR-7, IR-10 and IR-11 join (142).
The rule adds 609, and IR-23 and IR-4's January 11 add 130 more.

**Precedent outside the book.** No source to hand reads both sets.
- **The second canon's Gospel:** the Antelias Օրացոյց for 2020, 2022 and 2024 and
  Constantinople 2021 read the first canon's books and Gordius's Gospel, Luke 21.12–19.
  That is option (b), the fallback had (c) proved awkward.
- **The first canon's alone (IR-2):** sacredtradition.am on all 26 cached days (2001–2026),
  the Antelias Օրացոյց for 2021, 2023, 2025 and 2026 (2026-01-22, Cyricus's five), and the
  Companion (2026-01-22).
- The Ճաշոց prints their proper as an entry of its own, with no rubric on whose readings a
  joined day takes (printed p.47, PDF p.53).
- So the calendars that read anything of theirs read their Gospel, and the rule keeps the
  rest of the set too, as the book prints it.

**Why Gordius only.** Every other canon named second on a joined day is read on a day it
heads, in some years (the own-day guard in `tests/test_reading_services.py`, `test_every_printed_reading_is_served_on_each_of_its_own_kinds_of_day`, through its `ungoverned` list, finds no
other printed proper unserved); Gordius's heads no day in any year. IR-2 stays as adopted
for the other joined days. Whether the second canon's Gospel belongs on
all of them (Antelias 2020, 2022, 2024 and Constantinople 2021 read it) was issue #136,
decided 2026-12-25: IR-2 is kept ([IR-2](#ir-2)).

**The three-canon days.** On the 22 days that name Vahan of Goghtn between them (the row
p588.039–042, and the cached years whose source names him), Vahan's set is not added
(maintainer, 2026-12-23): the day reads Cyricus's five, then Gordius's four.

**Applies to.** Every day that names them: 609 days in 1924–2532, 532 in 2001–2532, 27 in
2001–2027. On 556 days they follow Cyricus and Julitta (the day reads 9 readings, not 5),
and on 53 Vahan of Goghtn (8, not 4).

**Applied.** `engine._gordius_after_the_first_canon`, in `engine._serve_joined_days`, on a
day whose `ObservanceIds` hold `gordius_polyeuctus_and_grigoris` after the first; their four
are `engine._GORDIUS_CANON` (no table holds them, since the source never serves them). The
four the source lacks on the 26 cached days are registered in
`dev/source_corrections.INFERRED_RULE_ADDITIONS`. `Services` gives all nine (or eight) to
the Midday, by the print's rubric; Isaiah 16.9–12 has its row in `print-alignment.tsv`
(p461.088–089). Pinned by `tests/test_print_corrections.py` (`TestGordiusIsReadAfterTheFirstCanon`,
`TestInferredRuleDaysSayWhichRule`). Recorded in `unresolved-conflicts.md` (departures, row
18).

On 135 of the 609 days the post-pass changes what the tier served: those days were served
by the Second Volume cycle, `Source: second-volume-cycle` with `Confidence: source-derived`
(IR-2's label), and they now carry IR-24's `generative-composite`, `inferred-rule` and Note.
The other 474 came from the validated table.

**Would confirm or overturn.** An Օրացոյց or service book that prints both sets on such a
day; Etchmiadzin's practice on one; a Ճաշոց or typikon rubric for joined days; a later
decision on the wider IR-2 question.

**Status.** Adopted by the maintainer, 2026-12-23.

---

## Fast marks decided 2026-12-24

<a id="ir-25"></a>

### IR-25. Where the weekly fast is marked, and where a feast lifts it

**Status.** Adopted by the maintainer, 2026-12-24 (option a′). Served from 3.0.0. It changes
a day's name and the `is_fast` marks of its `Observances`, never its readings or its
`Services`.

**Rule.** The weekly Wednesday and Friday fast, and every other fast, is marked by this
order, the first tier that applies deciding:

1. **Inside Great Lent, Holy Week or a named fast week the fast stands**, even for a feast
   of the Lord or of the Mother of God that falls in it.
2. **The festal seasons lift the weekly fast**: the Fifty Days, up to the Friday after the
   Ascension, where the fasts begin again (so the weekly fast is marked on Easter+45 and
   +47); the Nativity octave; the Assumption octave.
3. **On an ordinary Wednesday or Friday, five feasts lift it**: the Presentation of the
   Lord (February 14), the Birth of the Holy Mother of God (September 8), her Conception
   (December 9), and the Exaltation's Feast of the Holy Church (its Wednesday) and Feast of
   the Holy Cross (its Friday). The day's readings do not change.
4. **Nothing else lifts it.** A saint's day never lifts a fast, nor does a Barekendan.

**Why it is not printed.** Tier 1 is printed; the rest is not. The print says the fasts
stand through a feast that falls in them: the Nativity octave days that fall in the Fast
of the Catechumens are kept with the feast's worship, «բայց պահք են անլուծանելի», "but the
fasts are indissoluble" (p464.003–008); so are the five days of the Fast of Elijah after
Pentecost, though Nerses the Gracious made them a feast of the Holy Spirit (p504.040–043);
and when the Presentation falls in a fast, those who would make merry are to be content
with fruit (p463.073–075). It gives the seasons their shape: the fasts begin on the Friday
after the Ascension, «Ուրբաթ. սկիզբն պահոց» (p498.005), the Wednesday and Friday after it
headed by their weekdays alone (p499.045, p499.086); the Assumption's nine days are three
festal patterns repeated (p524.087–089), with the penitential Wednesday and Friday only after
them (p525.028, p525.047). But **the print provides no decision** on a great feast on an
ordinary Wednesday or Friday, and the calendars split on it. **We follow Etchmiadzin**,
whose Օրացոյց lifts the weekly fast on every such day it prints, 2013–2027.

**The hierarchy.**

| Tier | What it decides | Basis | Sources |
|---|---|---|---|
| 1 | Inside Great Lent, Holy Week or a named fast week the fast stands, even for a dominical or Marian feast | printed: p464.003–008, p504.040–043, p463.073–075 | Etchmiadzin, Antelias, Constantinople 2021 and sacredtradition.am all mark these days. The Companion lifts the fast on its "Feast of the Lord" days even here; not followed |
| 2 | The festal seasons lift the weekly fast: the Fifty Days to the Friday after the Ascension, the Nativity octave, the Assumption octave | the print's shape of the seasons (p498.005; p524.087–089, p525.028, p525.047); inferred | Etchmiadzin and the Companion throughout. Against, for the Assumption octave: Antelias 2022–2026, Constantinople 2021 and sacredtradition.am mark its Wednesday and Friday |
| 3 | On an ordinary Wednesday or Friday, the Presentation, the Birth and the Conception of the Mother of God, and the Exaltation's Wednesday and Friday lift it | no decision in the print; Etchmiadzin followed | Etchmiadzin and the Companion lift it. Against: Antelias (but for 2021-09-15), Constantinople 2021 and sacredtradition.am keep it |
| 4 | Nothing else lifts it: a saint's day, a Barekendan | inferred; the Second Volume lays no saint on an ordinary Wednesday or Friday (none in 1924–2532), so a saint meets a fast only inside a fast week, where tier 1 holds | every calendar read; the Companion keeps the fast on a saint's day in St. James's week (2025-12-11); Antelias marks the Eve of the Fast of Nativity on a Friday (2023-12-29) |

**The classes, source by source.** ✓ the weekly or named fast is marked; ✗ it is not; —
not read, or the day does not occur in the editions to hand (Etchmiadzin 2013–2020 and
2022–2027, Antelias 2020–2026, Constantinople 2021; sacredtradition.am's cache, 2001–2026).
Dates are the days read.

| Class (days in 1924–2532) | Print | Etchmiadzin | Antelias | Constantinople 2021 | sacredtradition.am | Companion | Engine (3.0.0) |
|---|---|---|---|---|---|---|---|
| Easter+45, +47 (1,218) | the fasts begin at +40 (p498.005) | ✓ 2014–2020, 2022–2027 | ✓ 2020–2026 | ✓ | ✓ every cached year | — | ✓ tier 2 |
| Assumption octave, days 4 and 6 on a Wed/Fri | no fast (p524.087–089) | ✗ 2014–2020, 2022–2027 | ✗ 2020, 2021; ✓ 2022–2026 | ✓ (08-18, 08-20) | ✓ every cached year | ✗ 2025-08-20, 08-22 | ✗ tier 2 |
| Nativity octave Wed/Fri, and January 5 on a Wed/Fri | the feast's octave | ✗ | ✗ | ✗ | ✗ (no marker) | ✗ 2024-01-05, 01-10, 01-12 | ✗ tier 2 |
| The Exaltation's Wednesday and Friday (1,218) | no decision | ✗ 2013–2020, 2022–2027 | ✓ 2020–2026, but ✗ 2021-09-15 | ✓ | ✓ every cached year | ✗ 2025-09-17, 09-19 | ✗ tier 3 |
| February 14 on an ordinary Wed/Fri (78) | no decision | ✗ 2020 | ✓ 2020 | — | ✓ 2001, 2007, 2020 | ✗ 2020 | ✗ tier 3 |
| September 8 on a Friday (85) | no decision | ✗ 2017, 2023 | ✓ 2023 | — | ✓ 2006, 2017, 2023 | ✗ 2023 ("fast lifted", read 2026-12-15) | ✗ tier 3 |
| December 9 on a Friday (88) | no decision | ✗ 2016, 2022 | ✓ 2022 | — | ✓ 2005, 2011, 2016, 2022 | ✗ 2022 ("Feast of the Lord · Fast lifted", pasted by the maintainer 2026-12-24) | ✗ tier 3 |
| February 14 on a Wed/Fri of the Fast of the Catechumens or Lent (93) | the fast stands (p463.073–075) | ✓ 2014, 2018, 2024, 2025 | ✓ 2024, 2025 | — | ✓ | ✗ 2025-02-14 | ✓ tier 1 |
| April 7 in Lent | the fast stands | ✓ 2014, 2017, 2022, 2025 | ✓ 2022, 2025 | — | ✓ | ✗ 2025-04-07 | ✓ tier 1 |
| September 8 in the Holy Cross fast (86 on a Wed/Fri) | the fast stands | ✓ 2014–2016, 2020, 2022, 2025–2027 | ✓ 2020–2022, 2025, 2026 (named the fast's second day) | ✓ (09-08) | ✓ | ✗ 2025-09-08 | ✓ tier 1 |
| November 21 in Advent's first week | the fast stands | ✓ 2014, 2016, 2017, 2022–2025 | ✓ 2022–2025 | — | ✓ | ✗ 2025-11-21 | ✓ tier 1 |
| December 9 in St. James's fast (88 on a Wed) | the fast stands | ✓ 2014, 2015, 2019, 2020, 2024–2026 | ✓ 2020, 2024–2026 | — | ✓ | ✗ 2025-12-09, 2026-12-09 | ✓ tier 1 |
| A saint's day in a fast week | the saint does not lift it | — | — | — | — | ✓ 2025-12-11 | ✓ tier 4 |
| The Eve of the Fast of Nativity on a Wed/Fri (171; `Basis` `IR-25.barekendan-keeps-fast`) | a Barekendan | — | ✓ 2023-12-29 | — | ✓ | — | ✓ tier 4 |

**The Companion.** Read one page at a time on 2026-12-24 (each page carries a "Feast of
the Lord" tag, a "Fast lifted" tag, and a fortnight strip with a dot under each fast day):
2020-02-14; 2024-01-05, 01-10, 01-12; 2025-02-14, 04-07, 08-20, 08-22, 09-08, 09-17, 09-19,
11-21, 12-09, 12-11; 2026-12-09. Two more pages: 2022-12-09 ("Feast of the Lord · Fast
lifted"), pasted by the maintainer on 2026-12-24, and 2023-09-08 ("fast lifted"), read on
2026-12-15 ([`unresolved-conflicts.md`](unresolved-conflicts.md) §8).
It lifts the fast on every "Feast of the Lord" day read, a class in which it counts the
three Marian feasts: outside the named fasts that agrees with Etchmiadzin (tiers 2 and 3)
and its saint's day keeps the dot (tier 4); inside a named fast or Lent it lifts the fast
too (2025-02-14, 04-07, 09-08, 11-21, 12-09 and 2026-12-09), against the rows it cites
(2025-02-14's own row reads «Պահոց. Տեառնընդառաջ», and 2026-12-09's «Դշ. ԱՁ. Պահք»), against
the print's «անլուծանելի», and against the Օրացոյց 2026 the Companion links, which prints
«Պահք» on 2026-12-09 (its scan viewer, "Oratsooyts 2026, p. 182", shown by the maintainer in
a screenshot on 2026-12-24; the edition is in hand since 2026-12-26). There the
engine follows the print and the Etchmiadzin editions in hand, which keep the fast inside
the named fasts. On 2025-09-17 it shows the "Feast of the Lord"
tag without "Fast lifted", but no fast dot.

<!-- Companion evidence beyond the pages above: add here, by class and date. -->

**Applied.** `engine._WEEKLY_FAST_BESIDE` (tier 2: the weekly fast after the day count on
Easter+45 and +47) and `engine._weekly_fast_lifted` (tier 3: asked where the weekly split
would fire, so only outside every season and named fast). Tier 1 is the order of
`engine._POSITION_FAMILIES`, where every named fast precedes the weekly split; tier 2's
octaves are position families of their own, with no fast. `dev/source_corrections.
weekly_fast_label` folds the source's bare marker to the weekly fast only where the engine
serves it, so the source's marker on a tier-2 or tier-3 day is a declared decline
([`../observance-name-corrections.md`](../observance-name-corrections.md) §6e). Pinned by
`tests/test_calendar_positions.py` (`TestInferredRule25TheWeeklyFast`, and
`TestNoMarkedFastDayGoesUnaccounted` over the reference cache).

**Days.** Against main before this PR (3927d72), in 1924–2532: the weekly fast added beside the day count on
Easter+45 and +47, 1,218 days (54 in 2001–2027); lifted on the Exaltation's Wednesday and
Friday, 1,218 (54), on February 14, 78 (3: 2001, 2007, 2020), and on a Friday September 8,
85 (3: 2006, 2017, 2023); a Friday December 9 (88; 4: 2005, 2011, 2016, 2022) stays
unmarked, by tier 3, as it was. No reading and no service changes.

**Would confirm or overturn.** A Տօնացոյց rubric, or a Mother See ruling, on a great feast
on an ordinary Wednesday or Friday; Etchmiadzin editions keeping the weekly fast on such a
day; for tier 2's Assumption octave, Etchmiadzin marking its Wednesday or Friday, as Antelias
has since 2022 (2022–2026).

---

## The Midday on IR-18's days, decided 2026-12-27

<a id="ir-26"></a>

### IR-26. On IR-18's days the Midday reads the feast's readings again

**Rule.** On the days [IR-18](#ir-18) reads a feast of the Mother of God alone, the Midday
reads the morning's readings again: all of the feast's readings, in the order the morning
office reads them. The days are the Birth of the Virgin (September 8), the Presentation of
the Virgin (November 21) and the Conception (December 9) on a Saturday, and the Conception
on a Monday, Tuesday or Thursday. The readings are those the canon sets in the morning
office: the Birth's four (p527.071–080), the Presentation's seven (p543.018–033), the
Conception's four (p546.004–012). "Book" is read as including the Epistle, as the services
doc reads it (`tonatsooyts-reading-services.md`), so the Epistle is read again too.

**Why it is not printed.** The canons' Midday rubric reads "the day's Book": «Եւ ապա
զաւուր գիրքն կարդա» (the Birth, p527.084–086; the Conception, p546.015–017), and «Սաղմոս,
գիրք եւ աւետարան, ըստ աւուր պատշաճին» (the Presentation, p543.038–041). IR-18 decides that
on these days there is no day's Book: the feast is read alone. The print does not say what
the Midday reads then, and before this rule the response gave these days a `morning` group
only.

**Basis in the book.** Where a canon has no day's readings of its own to give the Midday,
the print reads the morning's again: the Annunciation's Midday is «Սաղմոս եւ Գիրք եւ
Աւետարան՝ առաւօտեանն է», "the Psalm, Book and Gospel are the morning's" (p487.005–006), and the Varag and Discovery Sundays read the
morning's readings again at Midday (`reread` rows, #130). The Midday is the Liturgy's hour,
and the Liturgy has readings.

**Precedent outside the book.**
- The Ճաշոց states the repeat in the same canons, as the exception to "the day's Book": on
  a Saturday for the Birth of the Virgin (Ճաշոց PDF p655.071–072) and for the Presentation
  of the Virgin (p746.082–083), and for the Conception on the days its list names
  (p770.049–051; read as Thursday, Saturday, Monday and Wednesday, `../verification/chashots.md`
  §1b, where the first letter is an open question). On those days it reads the morning's
  Book and Gospel at Midday. Its Wednesday is not followed: the engine reads the Wednesday's
  pair at Midday (IR-19 withdrawn, `unresolved-conflicts.md` §7).
- The Օրացոյցներ cite the feast's readings as the Liturgy's, that is the Midday's, on these
  days: every one of IR-18's 15 cited Antelias and Etchmiadzin entries (IR-18, Precedent),
  among them Etchmiadzin 2026-11-21 and 2027-12-09 (`calendar-checks.md`).
- **Tuesday rests on IR-18 and the calendars, not on the Ճաշոց.** The Ճաշոց's Tuesday of St.
  James of Nisibis's fast has its own proper: Cornelius, Simeon the kinsman of Christ,
  Polycarp and the martyrs of the East, with Wisdom 1.1, Jeremiah 16.16, Acts 1.12 and
  Mark 6.6 (Ճաշոց PDF p771.064 onward). It is the same as the Տօնացոյց's (p546.037–050). So
  by its default rubric the Ճաշոց would read those saints at Midday on a Tuesday. IR-18
  already declines that, because the Second Volume moves the saints on that day
  (p561.060). Monday has the same standing in both books, a saints' day with a full proper
  (p546.024–036; Ճաշոց PDF p770.055 onward), and the Ճաշոց lists it. The text gives no
  reason for treating Tuesday differently, so the rule treats it as the Monday.

**Applies to.** IR-18's 521 days in 1924–2532: September 8 and November 21 on a Saturday
(88 and 88), December 9 on a Saturday (85), and December 9 on a Monday, Tuesday or
Thursday (86, 88 and 86). 2,348 readings are read again. In 2001–2027, 23 days and 104
readings: September 8 in 2001, 2007, 2012, 2018; November 21 in 2009, 2015, 2020, 2026;
December 9 in 2006, 2017, 2023 (Saturdays), 2002, 2013, 2019, 2024 (Mondays), 2003, 2008,
2014, 2025 (Tuesdays) and 2004, 2010, 2021, 2027 (Thursdays).

**Applied.** `dev/print_pass/services.py`: `IR26_FEASTS` and `ir26`, run by
`after_pairing` (with `ir16`, `fifty_days`, `nine_days` and `ir17`, which
`dev/print_pass/own_days.py` shares). A kind of day is one of IR-18's when every reading it
serves is paired with the feast's printed day. The repeats are `Services` items
`{type: "reading", index: <the morning item's index>, basis: "inferred"}` in a `midday`
group, so these days go from a `morning` group only to `morning` and `midday`.
`ReadingsList` and `ReadingsRefs` do not change. In `reading_services.json` they are
`extras` whose `line` is the canon's Midday rubric (p527.086, p543.040, p546.017) and whose
`of` is the morning row. The Birth and the Conception share their observance ids with the
Friday, which reads the day's pair after the feast, so their extras carry `"last": true`:
they apply only where the reading they follow is the day's last
(`armenian_lectionary/reading_services.py`). The feast's 15 morning rows in
`reading-services.tsv` name the rule in their note. Pinned by
`tests/test_reading_services.py` (`TestInferredRule26`: one day of each of the six kinds,
the day counts, `ReadingsList` and `ReadingsRefs` unchanged, and no other kind of day
gaining a Midday by inference).

**Would confirm or overturn.** A calendar that cites the feast's readings at the morning
office and something else at the Liturgy on one of these days; a Տօնացոյց or Ճաշոց rubric
for the Midday on a Tuesday December 9; a reading of the Ճաշոց's p770.050 that settles its
first letter.

**Status.** Adopted by the maintainer, 2026-12-27. It answers the outside review's "27
feast days of the Mother of God without a Midday group".


## Psalms (3.1.0)

<a id="ir-9"></a>

### IR-9. In the Nativity fast, "the psalm proper to the day" is the fast-week weekday psalm

**Rule.** On a weekday (Monday to Friday) of the Nativity fast, a day with a
`nativity_fast_day_N` id, whose Midday sings no psalm of its own, the Midday psalm is the
one the book prints for that weekday in every other week-long fast:

| Weekday | Cue | Verse (1895 = KJV) |
|---|---|---|
| Monday | `ՃԽԴ. Արքայութիւն քո` | 144:13 = 145:13 |
| Tuesday | `Ե. Երկիրպագից ՚ի տաճար` | 5:8 = 5:7 |
| Wednesday | `ՁԵ. Կեցո զծառայս` | 85:2 = 86:2 |
| Thursday | `ՂԸ. Բարձր արարէք` | 98:5 = 99:5 |
| Friday | `ՂԷ. Տեսին ամենայն` | 97:3 = 98:3 |

A Saturday or Sunday in the fast prints its own cue (a saint's day or the Sunday's), so the
rule does not reach it. #142's ids leave `nativity_fast_day_N` unchanged, and IR-22's
numbered sets do not change the weekday.

**Not printed.** The fast's first day reads «Ճաշու ժամամուտ, շարական եւ սաղմոս ըստ աւուր
պատշաճին» (p549.035–037): the Midday hymn and psalm "proper to the day". Nothing says which
psalm that is. The days after it print only their readings (p549.042 onward). The Ճաշոց
prints the same words (Ճաշոց PDF p804.041–042), so it settles nothing.

**Basis in the book.** All four other week-long fasts print the same Monday–Friday set:

| Fast | Lines, Monday to Friday |
|---|---|
| Transfiguration | p512.087, p513.002, p513.010, p513.016, p513.023 |
| Assumption | p519.081, p519.087, p520.002, p520.010, p520.016 |
| Holy Cross | p528.008, p528.015, p528.021, p528.027, p528.033 |
| Advent | p543.055, p543.062, p543.070, p543.076, p543.082 |

The Monday and Friday numbers on p512.087 and p512.048 are misprinted (ՃԽԳ, ՂԸ); the
incipits settle them. The only fast week with other psalms is the Prophet Elijah's
(pp.504–505), which falls inside Pentecost's octave.

**Precedent.**

- The Etchmiadzin Օրացոյց prints the *hymn* half of the same rubric, and it follows the
  fast-week weekdays. For 2020: Wednesday 01-01 «Փառաբանութիւն», Thursday 01-02 «Քրիստոս
  Աստուած», Friday 01-03 «Որ յանէից». 2025 is the same by weekday, and gives Tuesday 12-30
  «Քրիստոս Աստուած». Wednesday and Friday are p.543's own (p543.069, p543.082). For Tuesday
  and Thursday, which p.543 leaves without a hymn, it takes the Monday hymn (p543.054).
  No Օրացոյց prints the Midday psalm.
- The Antelias Օրացոյց prints the readings only.
- companion.achrct.org (read 2026-12-10) serves this psalm on all 11 Nativity-fast weekdays
  checked in 2025–2027, covering every weekday Monday to Friday.

**Applied.** From 3.1.0, by `engine._serve_psalms`: on such a day whose `midday` group has
no `psalm` item once the printed psalms are placed, an item `{type: "psalm", basis:
"inferred"}` heads the group's `items`, and its `Psalms` entry is the Advent fast's row of
`docs/sources/psalm-cues.tsv` for the weekday (`psalm_cues.json`'s `ir9`). It is applied in
the engine by the date's weekday, not in the pairing: a kind of day of the Nativity fast
(its readings and ids) is not one weekday (6 of the 32 in 1924–2532 fall on more than one).
2,612 days in 1924–2532, 118 in 2001–2027. Pinned by `tests/test_psalms.py`
(`TestInferredRule9`).

**Would confirm.** A Ճաշոց or a Midday-psalm calendar for the Nativity fast that names the
psalm.

**Status.** Adopted by the maintainer, 2026-12-11. Restated on 3.0.0's ids for 3.1.0.

<a id="ir-28"></a>

### IR-28. The Absolution's unnumbered «Ողորմեա ինձ աստուած» is Psalm 50

**Rule.** The cue that opens Great Thursday's Absolution of penitents, «Սաղ. թիւ, Ողորմեա
ինձ աստուած» (p474.093–p475.001), is Psalm 50, sung at the verse its words begin: 50:3 in
the 1895's numbering (KJV 51:1).

**Not printed.** The cue prints no number. «թիւ» is a rubric word here, as in «Սաղ. ՃԺԷ.
թիւ, Բացէք ինձ» (p475.068) and «սաղմոսարանին թիւ՝ գոբղայս վեց» (p475.004), not a
numeral. The words «Ողորմեա ինձ աստուած» open three psalms of the 1895 (50, 55 and 56), so
the words alone do not decide it.

**Basis in the book.** The same rite sings Psalm 50 with the same words as its refrain:
«Եւ ապա Սաղ. Ծ. ողբաձայն. Ցողեա յիս. փոխ, Ողորմեա ինձ» (p475.050–052). Psalm 50 is the
penitential psalm, and the rite is the absolution of penitents.

**Precedent outside the book.** None to hand; no Օրացոյց prints the Absolution's psalms.

**Applied.** From 3.1.0: the cue's row of `docs/sources/psalm-cues.tsv` is `decided`, Ps
50:3 at the incipit's verse (`psalms.INFERRED_PSALMS`), and its psalm row in
`docs/sources/reading-services.tsv` has rule `inferred` (`services.INFERRED_PSALM_ROWS`), so
the item heads the Absolution's `items` with `basis: "inferred"`; its entry's `printed`,
`Psalms 50.3`, is the rule's number, not the print's. 609 days in 1924–2532, 27
in 2001–2027 (every Great Thursday). Pinned by `tests/test_psalms.py`
(`TestInferredRule28`).

**Would confirm or overturn.** A Ճաշոց, a Մաշտոց or a calendar that numbers the psalm of
the Absolution's opening.

**Status.** Adopted by the maintainer, 2026-12-27.

## Adopted with the reading cycles (#147), 2026-12-30

<a id="ir-27"></a>

### IR-27. The added Holy Cross week's Wednesday and Friday read the Assumption's fourth-week pair

**Rule.** In a year whose interval after the Holy Cross has eight meat-eating weeks, the
print adds a week before the Eleventh Sunday. Its Wednesday reads 2 Corinthians 1.12–22 and
Mark 5.35–43 at Midday, and its Friday 2 Corinthians 1.23–2.11 and Mark 6.1–6. These are
the Wednesday and Friday of the fourth week after the Assumption (First Volume
p527.030–036, p527.042–047), the week that a three-week Assumption interval does not read.

**Why it is not printed.** The Holy Cross rubric adds the week "with its feasts" and gives
it All Saints on the Saturday (p542.065–072): «Իսկ եթէ ութն շաբաթ իցէ, աստ յաւելու շաբաթ մի
տօնիւք հանդերձ, որոյ շաբաթի օրն կատարի Տօն ամենայն սրբոցն». It prints no Wednesday or
Friday readings for that week: after the rubric come the Saturday (p542.073) and the
Eleventh Sunday (p543.001–009). The Second Volume lists the week's Wednesday with a Hart
and no readings, «16. Դշ. ԲՁ. Հարց դձ. Օրհնեալ ես յա։» (p570.036; also p572.060), and does
not list its Friday.

**Basis in the book.**
- The First Volume's Assumption rubric says that in a three-week year the fourth week's
  feasts «յայլում տեղւոջ տօնին» "are kept in another place" (p526.079–083).
- The Second Volume keeps those feasts in the added Holy Cross week: Andrew the General on
  the Monday, Adrian on the Tuesday, and Abraham and Khoren with Cosmas and Damian on the
  Thursday (p570.031–040, p572.056–065). These are the First Volume's fourth week after the
  Assumption (p527.007, p527.019, p527.037).
- The rule reads the week's Wednesday and Friday from the same week that its saints come
  from. Whether "in another place" carries that week's Wednesday and Friday too is not
  printed.
- The two intervals trade the week. In 1924–2532 no year reads the pair twice: 173 years
  read it in September, in a four-week Assumption interval, and 174 in November, in the
  added Holy Cross week.

**Precedent outside the book.**
- sacredtradition.am reads the pair on every cached day of the kind: 14 days, in 2004,
  2005, 2010, 2011, 2016, 2021 and 2022. Those days put it in the validated table.
- The Antelias Օրացոյց for 2021 reads it on 11-17 and 11-19, «Բ Կր 1.12-22։ Մր 5.35-43» and
  «Բ.Կր 1.23-2.11։ Մր 6.1-6».
- The Antelias Օրացոյց for 2022 reads it on 11-16 and 11-18, before All Saints on the
  Saturday.
- The Constantinople Օրացոյց for 2021 reads it on 11-17 and 11-19, and says where the pair
  comes from: the Ճաշոց's Wednesday and Friday after the Fourth Sunday after the Assumption,
  «որք գտանին ի ճաշոցի զկնի վերափոխման Դ. Կիրակիի ԴՇ. յաւուր».
- Etchmiadzin 2016, 2022 and 2027 print the days as fasts with no readings. That is its
  usual practice on a plain fast Wednesday or Friday: it gives readings on 16 of the 110 in
  2022.

**Applies to.** 174 Wednesdays and 174 Fridays in 1924–2532, all `validated-table`. In
2001–2027 these are the weeks of 2004, 2005, 2010, 2011, 2016, 2021, 2022 and 2027. The
first was 1926-11-17 and 19.

**Applied.** The readings are the validated table's, built from the source, and the days
keep their `Source` and `Confidence`, as IR-12's do (the maintainer's option (a),
2026-12-30). Adopting it changes no reading. Their `Basis` names the case
`IR-27.added-holy-cross-week` (`basis-cases.tsv`), and the pair's items, under p527.030 and
p527.042, carry IR-27 in `rules`: `engine._find_ir27`, on a day after the Exaltation whose
items stand under those lines (in September they are the Assumption's own fourth week,
printed). See [`reading-cycles.md`](reading-cycles.md) §1.5.

**Would confirm or overturn.**
- Would confirm: a Ճաշոց or Տօնացոյց rubric for the added week's Wednesday and Friday, or
  a Mother See calendar that cites readings for them.
- Would overturn: a calendar of an eight-week year that reads anything else there, for
  example the Eleventh Sunday's week or a repeat of the Tenth's.

**Status.** Proposed 2026-12-27. Adopted by the maintainer, 2026-12-30, option (a): the days
keep `Source` and `Confidence`, and `Basis` names the rule.

## The Sunday office Gospels (#85, #128), decided 2026-12-27

The Ժամագիրք (the Book of Hours, Jerusalem, 1915) is cited here by the scan page and line
of the same PDF as the Տօնացոյց (scans 179–452), `pNNN.LLL`. Its line numbers are those of
the research OCR (`grabar-ocr/runs/zhamagirk_survey/root/data/verified_lines`: two engines,
no reviewed layout), so a line id may move by a line or two if that layout is reviewed. The
register is [`office-gospels.tsv`](office-gospels.tsv); the shape served is in
[`tonatsooyts-reading-services.md`](tonatsooyts-reading-services.md#the-sunday-office-gospels).

<a id="ir-29"></a>

### IR-29. The Sunday morning office reads one Myrrhbearers' Gospel, chosen by the tone

**Rule.** Every Sunday, the morning office reads one of the four Myrrhbearers' Gospels the
Ժամագիրք prints (p278.001–283.013), after its «Հարց». It is chosen by `Mode.Number % 4`:
1 John (ԱՁ, ԳՁ), 2 Luke (ԱԿ, ԳԿ), 3 Mark (ԲՁ, ԴՁ), 0 Matthew (ԲԿ, ԴԿ).

**Why it is not printed.** The Ժամագիրք prints the four one after another: Matthew
(p278.038–279.060), Mark (p279.061–280.055), Luke (p280.056–281.053) and John
(p281.054–283.013). It does not say which one is read on a Sunday, nor that all four are.
The Տօնացոյց names one Gospel on only two days, in their canons.

**Basis in the book.**
- Easter is always ԱՁ, and its canon reads John: «Իւղաբերից աւետարան Յովհ. յետին փոխն է.
  Ի. 1 … վ. 18» (p483.010–012).
- The Bun Barekendan is set to ԴԿ: «փոխեա զձայնն ՚ի վերջ. դկ.» (p466.016–017), and its
  Blessing is «Ահ. դկ.» (p466.044). Its canon reads Matthew: «Իւղաբերից աւետարան Մատթ. ԻԷ.
  57 … վ. 61» (p466.045–046).
- The Ժամագիրք labels the Healing Gospels with the same tone pairs, in the same order:
  Matthew ԲԿ ԴԿ, Mark ԲՁ ԴՁ, Luke ԱԿ ԳԿ, John ԱՁ ԳՁ (p304.013–306.013). It labels the
  night office's Rest and Crucifixion Gospels the same way (p213–224).
- The Easter procession reads the four burial Gospels under the tones of its hymns: John
  under ԱՁ, Luke under ԱԿ, Mark under ԲՁ, Matthew under ԲԿ (p483.034–047).
- Easter and the Bun Barekendan each read one Gospel, not four, and each reads the one its
  tone gives.
- Three canons say the Gospel is read when their feast falls on a Sunday: «Իսկ թէ ՚ի
  կիւրակէի հանդիպի, Իւղաբերից աւետարանն կարդասցեն» (Theophany, p457.028–029; the
  Presentation, p463.045–047; January 5, p550.019–021). Each says the Myrrhbearers' Gospel is read, without naming the Evangelist.

**Precedent outside the book.**
- The 2016 Etchmiadzin Ժամագիրք (PDF p.174 onward) states the rule by tone.
- The Companion shows these Gospels only for the Sundays of 2026-12-13 to 2027-01-31:
  - It gives the same Evangelist on all 7 Sundays where it serves one.
  - It serves none on 2027-01-10, the Theophany octave's fifth day, where the rule reads
    John.
  - It reads Matthew as 27.57–28.20; the print's Matthew is 28.1–20
    (`tonatsooyts-reading-services.md`).

**Applies to.** Every Sunday: 31,776 in 1924–2532 and 1,408 in 2001–2027.
- 30,558 serve one as an `office_gospel` (1,354 in 2001–2027): John 6,924, Luke 7,961,
  Mark 8,141, Matthew 7,532 (2001–2027: 306, 353, 361, 334).
- The other 1,218 (54) are Easter and the Bun Barekendan. There the canon cites the
  Gospel, and it is served as a reading already. 24 of those Bun Barekendans are also the
  Presentation (IR-7).
- By form: whole 22,641, burial 3,654, resurrection 4,263 (2001–2027: 1,003, 162, 189).

**Applied.** `armenian_lectionary/office_gospels.py` (`OfficeGospels.for_sunday`) reads
`office_gospels.json`'s `myrrhbearers` map, which `dev/print_pass/office_gospels.py` writes
from the register.
- Each item is `{type: "office_gospel", index, part: null, basis: "inferred"}`.
- It is the first item of the day's `morning` group, with two exceptions:
  - On January 5 and 6 the print reads it after the day's first morning Gospel
    (p550.015–021, p457.022–029).
  - January 13 prints no Sunday rubric, but its morning runs in January 6's order
    (p459.046–058), so it follows January 6.
  - Against the psalms (`Psalms`): on January 6 the refrain the Sunday clause follows,
    «Ի վայելչութիւն սրբոց» (p457.026–027), is the morning song's; the psalm Ps 109.3 is
    sung later, before Matthew 1.1–17 (p457.045–046). On January 13 Ps 109.3 follows the
    morning song directly (p459.058–059). On both days the item comes before Ps 109.3's.
- `ReadingsList` and `ReadingsRefs` do not change.
- Pinned by `tests/test_office_gospels.py` (`test_the_tone_chooses_the_evangelist`,
  `test_the_counts`).

**Would confirm or overturn.**
- A rubric of the 1915 Ժամագիրք or Տօնացոյց that names the Sunday's Myrrhbearers' Gospel
  otherwise, or says all four are read.
- A Mother See calendar or Ժամագիրք that reads another Evangelist on an ordinary Sunday.

**Status.** Adopted by the maintainer, 2026-12-27 (#85).

<a id="ir-30"></a>

### IR-30. Matthew's burial part on the Sundays of Lent is 27.57–61

**Rule.** On the Sundays of Lent the office reads only the burial part of the Myrrhbearers'
Gospel (printed, below). Matthew's burial part is 27.57–61, the Bun Barekendan's
(p466.045–046), on every Sunday of Lent that reads Matthew. In the Fifty Days Matthew is
read in full, 28.1–20.

**What is printed.**
- The burial-only form: «Ի մեծ պահոց կիւրակէսն՝ Իւղաբերից աւետարան՝ զթաղմանն միայն
  կարդա» (p466.047–048). On Palm Sunday: «Իւղաբերից աւետարան՝ զթաղմանն միայն, որպէս ՚ի
  յանցեալ կիւրակէս» (p471.047–049).
- The resurrection part in the Fifty Days: «Յայս յինանց կիւրակէս Իւղաբերից աւետարան՝ երեք
  գլխոց յետին փոխն կարդա, և զՄատթէոսինն՝ լման» (p483.013–015).
- Mark's, Luke's and John's two parts are each two paragraphs in the Ժամագիրք. The burial
  paragraph ends on a centred, paragraph-final line, and the resurrection opens flush left
  with a large initial:
  - Mark: 16.1 «եկեսցեն եւ օծցեն զնա։» (p280.027), then «Եւ ընդ առաւօտս» (p280.028).
  - Luke: p281.014, then «Բայց ի միաշաբաթուն» (p281.015).
  - John: p282.012, then «Եւ ի միաշաբաթոջն» (p282.013).
- The Տօնացոյց divides Mark the same way. Its Easter procession reads Mark 15.42–16.1 among
  the burial Gospels (p483.043–045), and its resurrection reading is Mark 16.2–8
  (p483.029–031, p484.033–034, p485.012–013).

**Why it is not printed.** The Ժամագիրք's Matthew is the resurrection only, headed «Վասն
յարութեան» (p278.046–047). It prints no Matthew burial. Only the Bun Barekendan's canon
gives one.

**Basis in the book.** The Bun Barekendan's 27.57–61 is the only burial part the print gives
for Matthew. It is read on the first Sunday of the season that «Ի մեծ պահոց կիւրակէսն»
opens.

**Precedent outside the book.**
- Matthew: the Easter procession's Matthew is 27.57–66 (p483.047–048), a longer burial
  reading. It is not followed.
- Mark, not part of this rule: the 2016 Etchmiadzin Ժամագիրք divides Mark 15.42–47 |
  16.1–8. That departs from both 1915 books, and the 1915 division is served.

**Applies to.** The Fifth Sunday of Lent (Easter−21): 609 Sundays in 1924–2532, 27 in
2001–2027.

**Applied.** The register's row `myrrhbearers_matthew_burial`, whose `source` is
`tonatsooyts`. Pinned by `tests/test_office_gospels.py` (`test_the_spans_follow_the_1915_book`,
`test_the_sundays_of_lent_read_the_burial`).

**Would confirm or overturn.** A print that reads the Easter procession's 27.57–66, or
another Matthew passage, on a Lenten Sunday.

**Status.** Adopted by the maintainer, 2026-12-27.

<a id="ir-31"></a>

### IR-31. Pentecost keeps the Fifty Days' form

**Rule.** Pentecost (Easter+49) reads the resurrection part of the Myrrhbearers' Gospel, as
the Sundays of the Fifty Days do. Pentecost is ԱԿ, so it reads Luke 24.1–12.

**Why it is not printed.** The form is given at Easter, «Յայս յինանց կիւրակէս», "on these
Sundays of the Fifty" (p483.013). The print does not say whether Pentecost, the fiftieth
day, is one of them, and Pentecost's canon names no Myrrhbearers' Gospel.

**Basis in the book.** The Bun Barekendan's general rubric keeps the movable cycle until the
first Sunday after Pentecost: «Այլեւ աստի մինչեւ ՚ի Հոգւոյ Գալստեան առաջին կիւրակէն՝
ամենայն եդեալքդ, այսինքն տօնք, հարցք, միջոցք, եւ ձայնք, են միշտ անշարժք» (p466.075–077).
Pentecost falls inside that span, and so does the Fifty Days' form.

**Precedent outside the book.** The Etchmiadzin Օրացոյց starts the whole form on the first
Sunday after Pentecost: «(Յօրէս ցԲուն Բարեկենդան զԻւղաբերից Աւետարանն զԹաղմանն եւ
զՅարութեանն միասին ընթեռնուլ)», "from today until the Bun Barekendan, read the burial and
the resurrection together". It prints this on 2013-05-26, 2023-06-04 and 2027-05-23. So
Pentecost, the Sunday before, is not yet in the whole form.

**Applies to.** 609 Sundays in 1924–2532, 27 in 2001–2027.

**Applied.** `office_gospels.FIFTY_DAYS = (0, 49)`. Pinned by `tests/test_office_gospels.py`
(`test_pentecost_keeps_the_fifty_days_form`).

**Would confirm or overturn.** A Pentecost rubric naming the whole Gospel or the burial
part; a Mother See Ժամագիրք or calendar that starts the whole form on Pentecost.

**Status.** Adopted by the maintainer, 2026-12-27.

<a id="ir-32"></a>

### IR-32. The Healing Gospel gives way to the day's morning Gospel and on the feasts of the Cross

**Rule.** The Healing Gospel is read on a Sunday after Psalm 112, chosen by the tone, as the
Ժամագիրք prints. It is not read where:
- the Տօնացոյց prints a morning Gospel for the day; that Gospel is read in its slot;
- the day is a dominical feast;
- the day is a feast of the Cross.

The feasts of the Church are not among these.

**What is printed.**
- «Յաւուրս կիւրակէից աստ ընթերցեալ լինի աւետարան բժշկութեան։ Եւ ի տօնս տէրունականս
  սաղմոսք և գիրք և աւետարանք ըստ ցուցակին» (Ժամ. p304.010–012): on Sundays the Healing
  Gospel is read here, and on the dominical feasts the psalms, readings and Gospels of the
  index are read instead.
- The dominical feasts are the Ժամագիրք's list (p232.064–070).
- The night office names the feasts of the Cross beside them: «Ի հանդիսի տէրունիս կամ ի
  տօնս խաչի» (p216.010; p204.042).

**What is inferred.**
- That a morning Gospel the Տօնացոյց prints for any day (an octave day, a Lenten Sunday's
  Psalm 112 and Gospel, a saint's Sunday) takes the same slot. The rubric says only "on
  the dominical feasts".
- That the feasts of the Cross count with the dominical feasts here, as they do in the night
  office, while the Church's feasts, which the list's Մաղթանք names with the Cross's
  (p232.070), do not.

**Basis in the book.**
- Psalm 112 is sung «յառաջընթաց աւետարանին», "before the Gospel" (p303.052–053), so the
  office has one Gospel slot after it.
- Where the Տօնացոյց gives the morning a psalm and a Gospel, as on the Sundays of Lent
  («Սաղ. ՃԺԲ. … Աւետարան Ղուկ. Դ. 42», p467.062–065), that is the slot's Gospel.

**Precedent outside the book.** None found that states it. The Companion differs:
- On 2027-01-17 it reads Matthew's Healing Gospel beside the Տօնացոյց's morning Gospel
  (Luke 4.14–30).
- On 2027-01-10, which has a morning Gospel (John 1.18–28), it shows no office Gospel at
  all.

**Applies to.** In 1924–2532, 16,317 Sundays have no Healing Gospel:
- 4,961 are dominical or Cross feasts. Every one of them also has a morning Gospel, so the
  feast lists alone withhold nothing.
- The other 11,356 rest on the morning Gospel alone: Lent 3,654, the Fifty Days 3,045,
  others 4,657.

In 2001–2027: 722 Sundays, 220 of them feasts, and 502 others (162, 135, 205). So IR-32
decides 13,792 Sundays (610): those 11,356 (502) and the 2,436 (108) feasts of the Cross,
where both of its clauses withhold the Healing Gospel; the dominical feasts' is printed.

**Applied.** `OfficeGospels.for_sunday`: no Healing Gospel where the morning group has an
item of type `reading` whose `ReadingsRefs[].kind` is `gospel` (other than the day's
Myrrhbearers' citation), or where the day's ids meet `healing_yields_to`
(`dev/print_pass/office_gospels.DOMINICAL`, `CROSS`).
- The item, where served, keeps `basis: "rubric"`: it is served only where the printed
  rubric reads it and nothing takes its slot.
- The register's Healing rows name IR-32 in `rules`.
- Pinned by `tests/test_office_gospels.py` (`test_the_healing_gospel_gives_way`, with the
  yield above).

**Would confirm or overturn.**
- A rubric that reads the Healing Gospel beside a printed morning Gospel.
- A calendar of a Mother See that does so on a Sunday with its own morning Gospel.
- A rubric that names the Church's feasts, or leaves out the Cross's, for the Healing
  Gospel.

**Status.** Adopted by the maintainer, 2026-12-27 (#128).

## A reading kept beside the print, decided 2026-12-22

<a id="ir-33"></a>

### IR-33. A day's reading the print does not give is kept unless the print drops it

**Rule.** Where the source (sacredtradition.am's validated table, which the engine serves
before the print pass) reads on a day a reading that the day's print does not give, the
reading is kept, unless the print drops it or, by the maintainer's Palm Sunday decision
(2026-12-22, below), reads it inside another of the day's readings. It applies the
keep-by-default stance (maintainer, 2026-12-13; [IR-11](#ir-11)): a day's own readings are not
dropped on the print's silence alone. IR-33 places one such reading: the virgins Nune and
Mane's (`virgins_nune_and_mane`) Song of Solomon 3.1-4, read at the Midday after the print's
Song of Solomon 8.14 and the Armenian addition (served as 9.1-6). Palm Sunday's John
12.44-50, the other source reading the day's print does not give, is kept
and placed by its own rule, [IR-17](#ir-17).

**Why it is not printed.** The day's heading «Երեքշաբաթ. ակ. Սրբոց կուսանացն՝ Նունեայ եւ
Մանեայ» (p509.019–020) and its Midday («Ճաշու ժամամուտ», p509.022) give one Song of Songs
reading, «Երգ երգոց Ը. 14. Փախիր եղբօրորդի. վ. 24 …» (p509.024–025): 8:14 and the
whole addition after it. No line of the day gives 3:1-4, and no rubric drops it. So the
item cites only the Midday's rubric and the day's heading (p509.022, p509.019), not
p509.024-025, which prints another reading.

**Precedent: the Palm Sunday decision.** The maintainer's decision of 2026-12-22 drops a
source's reading that the print reads already: Palm Sunday's Song 4.16 and 6.9-11 lie inside
the printed cento 2.8-6.11 (p471.058–061) and are not served apart, so they are read once
(`print-serve.tsv`, rule `piece`; `../verification/chashots.md` §1a). 3:1-4 lies inside no
reading the print gives on Nune and Mane's day.

**Precedent outside the book.**
- sacredtradition.am serves 3.1-4 on the day beside 8.14 ([`../verification/sacredtradition-discrepancies.md`](../verification/sacredtradition-discrepancies.md)
  ST-31).
- The Ճաշոց reads 3:1-4 on the day, inside its one Song reading: 8:14, then 3:1-4, then the
  addition's verses 3-6 (Ճաշոց PDF p524.024-054; `../verification/chashots.md` §1a).
- **Against:** no Օրացոյց compared prints it
  (`../verification/oratsoyts.md`, "Readings the engine serves at Midday that no calendar
  prints").

**What the rule decides.** That 3.1-4 is read, at the Midday after the print's reading. It is
the source's reading, kept; the print's citation governs the Song reading it prints
(`print-serve.tsv`, p509.024-025, `decided`).

**Applies to.** Every Nune and Mane: 609 days in 1924–2532 and 27 in 2001–2027, one
reading each.

**Applied.** `dev/print_pass/services.py`: `ALIASES` pairs 3.1-4 with the row of
p509.024-025, so it takes that row's service, and `KEPT` gives its item IR-33 and only the
rubric and the day's heading as `lines`. The item is `inferred`, and the day's `Basis` has
the case `IR-33.nune-and-mane-song` (`basis-cases.tsv`).

**Would confirm or overturn.** An Օրացոյց of a Mother See that prints 3.1-4 for the day, or
prints the day's Song reading without it; a Տօնացոյց of another edition that cites 3:1-4 on
the day.

**Status.** Adopted by the maintainer, 2026-12-22, as the keep-readings rule
(`../verification/chashots.md` §1a: "the source's separate Song of Solomon 3.1-4, kept under
the keep-readings rule"); registered as IR-33 on 2026-12-29.

## The winter's borrowed weeks, decided 2026-12-30

<a id="ir-34"></a>

### IR-34. A winter's borrowed week reads its Wednesday and Friday only once the winter's own are spent

**Rule.** In a winter longer than the print's own weeks after the Nativity octave, the weeks
are borrowed from the First Volume's weeks after Vardavar. In such a winter:
- the three numbered Wednesdays and Fridays after the octave are read first, by their
  numbers, «Առաջին չորեքշաբաթ» to «Երրորդ ուրբաթ» (p459.091–p460.051: 1 and 2 Timothy,
  with John);
- once all three pairs are read, a Wednesday or Friday reads the borrowed week's own pair.
  That is the week whose saints the Second Volume lays on the same days.

**What is printed.**
- p460.052–054, after the third Friday: «Եթէ աստ ըստ ցուցանելոյ տարեգրոյն Չորրորդ կիւրակէ
  հարկաւորեսցի, տես զկնի Վարդավառի երկրորդ կիւրակէն. բայց զՀարցն ՚ի տարեգիրն տես».
  "If here, as the taregir shows, a Fourth Sunday is needed, see the Second Sunday after
  Vardavar; but see the hymns in the taregir."
- The Second Volume's sections say the same for their weekdays, for example section Ք on
  January 31 (p638.054–059): «Ի Թադէոս առաքելոյս սկսեալ՝ զի ներքոյ եդեալդ յԱռաջին հատորն
  զկնի Վարդավառին տես. բայց զհարցսն եւ զձայնսն աստ տեսցես». "From the Apostle Thaddeus on,
  see the days set below in the First Volume after Vardavar; but see the hymns and tones here."
  The section then lays that week's saints (Cyprian, Athenogenes, the Forefathers, the
  Illuminator's sons; p638.065–p639.013). Other sections say it too: p627.034–038,
  p630.033–038, p633.007–012, p635.054–059; the four-Sunday sections borrow one week, «Զի
  ներքոյ եդեալ մի շաբաթդ» (p612.060–063, p617.037–040, p619.049–052, p622.041–045).
- The First Volume's week after the Second Sunday after Vardavar prints a Wednesday and a
  Friday (p517.077–083, p518.023–028), and the next week does too (p519.017–023,
  p519.035–040).

The print does not say whether "see the Second Sunday after Vardavar" reaches that week's
Wednesday and Friday. If it does, it does not say whether they come before the octave's
numbered ones or after them. The sections give no readings for a Wednesday or Friday in
those weeks: their Wednesday rows give only hymns (for example p630.046, p633.019,
p639.027), and they lay no Friday.
[`verification-verify-decisions.md`](verification-verify-decisions.md) Q3b read the count
from the headings' ordinals and recorded it as inferred, not printed in a sentence.

**What is inferred.** The numbered pairs after the octave keep their numbers and are read
first. A borrowed week's pair is read only on a Wednesday or Friday the pattern has none left
for.

**Basis in the book.**
- The numbered pairs are the winter's own, and they are numbered for reading in order. Read
  "pattern first", none of them is skipped in any year.
- The rubric's reference sits after the third Friday, so it begins where the pattern ends.
- The borrowed weeks include their fast days: section Ց (p630.033–038) keeps "the hymns of
  the Sundays and of the fasts, and the tones" for itself, «բայց զհարցս կիւրակէից և պահոց,
  և զձայնսն աստ տես», so the borrowed week's Wednesdays and Fridays are read, with the
  section's hymns.
- The sections borrow the week's saints «զի ներքոյ եդեալդ»: what the First Volume sets in
  that week. Its Wednesday and Friday are set there too, so a day the pattern leaves free
  takes that week's pair, as [IR-27](#ir-27) reads the Assumption's fourth week with its
  saints.

**Precedent outside the book.** What 3.0.0 serves on these days comes from the validated
table, built from sacredtradition.am, and from the First Volume's continua where the table
holds no key. sacredtradition.am's 166 cached January days read the pattern's n-th in order
(Q3b). Where a borrowed week holds an unread pattern day it is read first (2011-02-02,
2022-02-02), and once the pattern is spent the borrowed pair follows (2003-02-05):
- in 2011 (Easter April 24), February 2, the third Wednesday, reads the pattern's Third
  Wednesday (p460.040), and February 4, the fourth Friday, the borrowed week's (p518.023);
- in 2022 (Easter April 17), February 2 reads the Third Wednesday, and February 4 the
  borrowed week's Friday (p519.035);
- in 2003 (Easter April 20), the three are read, so February 5 reads the borrowed week's
  Wednesday (p519.017).

**Applies to.** In 1924–2532, 266 days read a borrowed week's pair (12 in 2001–2027):

| Day (from Easter) | Days | Proper |
|---|--:|---|
| Easter−74, Wednesday | 105 | p519.017 |
| Easter−72, Friday | 145 | p519.035 |
| Easter−79, Friday | 16 | p518.023 |
| Easter−81, Wednesday | 0 | p517.077 |

- Easter−81 first reads in 3784 (Easter April 25 in a leap year, February 4).
- Every other winter Wednesday and Friday reads the pattern.

**Applied.**
- No reading changes in 1924–2532, and those days keep `Source` and `Confidence`. Their
  `Basis` names the case `IR-34.borrowed-week` (`basis-cases.tsv`), and the pair's items
  carry IR-34 in `rules`: `engine._find_ir34`, on a day before the Barekendan of the
  Catechumens whose items stand under p517.077, p518.023, p519.017 or p519.035 (in the
  summer those are the weeks' own, printed).
- `engine._FV_WINTER_CONTINUA` holds the four pairs by Easter offset, and
  `_first_volume_continua` serves a weekday only when it is at least the fourth of its kind
  after the octave.
- In an Easter April 25 leap year no year of the type is in the reference calendar, and the
  validated table replays on February 4 and 6 the keys it learned at Easter−74 and −72,
  1 Corinthians 7.25-35 with Matthew 19.13-26 and 1 Corinthians 11.1-16 with Mark 1.35-45
  (p519.017, p519.035), which are read again on February 11 and 13. There
  `_tier_second_volume_row` serves the borrowed week's pair instead (`_borrowed_weekday`):
  February 4 reads 1 Corinthians 2.12-3.10 and Matthew 18.15-22 (p517.077–083), February 6
  reads 1 Corinthians 5.9-6.10 and Matthew 18.23-35 (p518.023–028), as `Source:
  "first-volume-continua"`, `Confidence: "inferred-rule"`, with a `Note` naming this rule.
  That is 24 days through 9998 (3784, 4088, 4156, 4224, 4376, 4528, 4680, 4748, 5120, 9288,
  9660, 9880). Pinned by `tests/test_second_volume_row.py`
  (`TestTheBorrowedWinterWeekday`).

**Would confirm or overturn.**
- Would confirm: a Ճաշոց or Օրացոյց of a five-Sunday winter that reads the after-Vardavar
  pair on the days the pattern leaves free.
- Would overturn: one that reads the borrowed week's pair before the pattern's third, or
  the pattern's pairs again.

**Status.** Adopted by the maintainer, 2026-12-30.
