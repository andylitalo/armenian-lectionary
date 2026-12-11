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
| IR-5 | The Annunciation on the Sixth Sunday of Lent keeps the Sunday's morning Gospel and its Midday readings | adopted 2026-12-09; the 2019 Օրացոյց is still wanted |
| IR-6 | The Great Paschal table's two cells for 1956 and 2040 are corrected by its pattern | adopted 2026-12-09 |
| IR-7 | The Presentation on a Barekendan Sunday reads the feast's Midday and then the Sunday's | adopted 2026-12-09, on the Antelias Օրացոյց; extended the same day to the Barekendan of the Catechumens |
| IR-8 | The Conception and the Birth of the Virgin on a Wednesday or Friday of the running Advent or after-Assumption sequence are read without the sequence's pair | adopted 2026-12-10, on the Antelias and Etchmiadzin Օրացոյցներ, against a literal reading of the canons' Midday rubric |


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
- The same convention gives IR-5's order (morning Gospel, the feast, the Sunday's Midday).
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

IR-2 to IR-8 are adopted and built. A day the engine serves by IR-3, IR-4, IR-5, IR-7 or
IR-8 carries `Confidence: "inferred-rule"` and a `Note` that names the rule and this file
(`tests/test_print_corrections.py` counts them: 156, 7, 20, 26 and 227 days in 2001–2532).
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
**Counter-precedent (2026-12-10).** On five packed days Antelias 2020–2022 read the first
canon's books and the *second* canon's Gospel: Anton with Tryphon, Barsauma and
Onophrius; Cyricus and Julitta with Gordius, Polyeuctus and Grigoris; Vahan of Goghtn with
Eugenia; Hipparchus with Severianus; Gennaro and Mercurius with Jacoc and Themistocles
(`docs/verification/oratsoyts.md` §5.1). Antelias 2023 and 2025 read the first canon's
Gospel on the same days, and so does Etchmiadzin 2025 (Anton). The publisher has dropped the earlier practice, so it does not weigh against the
rule; it is recorded so that nobody rediscovers it as new evidence.
**Status.** Adopted by the maintainer, 2026-12-09; kept 2026-12-10 after the
counter-precedent above. An Etchmiadzin Օրացոյց for either day would back it from the
Mother See as well.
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
the feast's first, which is what the engine serves now as a best guess.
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

**Not printed.** The canon drops the Sunday's Midday for the proper (p487.005–006) and has
no sentence on the morning Gospel, Luke 21.5–38.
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
Annunciation's seven, then Luke 21.5–38, Isaiah 66.1–24, Colossians 2.8–3.17. The Sunday's
readings are kept in every source; they differ only in order.
**Would confirm.** The Օրացոյց for 2019-04-07.
**Status.** Adopted by the maintainer, 2026-12-09: the Sunday's morning Gospel and its
three Midday readings are kept beside the Annunciation's seven.
**Applied.** `engine._annunciation_composite` (`_ANN_DAY_MIDDAY_KEPT`): Luke 21.5–38, the
Annunciation's seven, then Isaiah 66.1–24, Colossians 2.8–3.17, Matthew 22.34–23.39. Twenty
days in 2001–2532, labelled `inferred-rule`. The order (morning Gospel, feast, the Sunday's
Midday) is the order of the offices; the sources differ on it and the 2019 Օրացոյց would
settle it. sacredtradition.am has the first eight readings on 2019-04-07; the three added
are registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`.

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
58.1–14; Romans 13.11–14.25; Matthew 6.1–21).

**Not printed.** The Second Volume names both on the day and sends the reader to the
First ("14. Sunday. Bun Barekendan. — Presentation. See in order in the First Volume",
p586.064–066). The Presentation canon's only sentence for a Sunday concerns the morning:
"and if it falls on a Sunday, read the Gospel of the Myrrhbearers" (p463.045–047). Neither
canon says what becomes of the Sunday's Midday (p466.059–069).

**Precedent.** The Antelias Օրացոյց for 2021-02-14 lists the feast's four and then, under
«Գիրք եւ Աւետարան Բարեկենդանի», the Sunday's three. sacredtradition.am has no Barekendan
reading on that day, and neither has the engine (validated entry).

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
validated table (`_tier_presentation_on_barekendan`), by Easter offset: −49 (21 days in
2001–2532, including leap years with Easter April 3) and −70 (5 days). The Sunday's own
morning Gospel is not read; the feast's morning takes its place (p463.045–047). The two
cached days leave the validated tier, and what the engine adds to the source on them is
registered in `dev/source_corrections.INFERRED_RULE_ADDITIONS`. Citations are the
engine's own for those Sundays (Romans 13.11–14.26 in its numbering).

**Would confirm.** The Etchmiadzin Օրացոյց for 2021, 2010 or 1999, February 14.

**Status.** Adopted by the maintainer, 2026-12-09, on the Antelias entry. It is also the
nearest precedent for IR-4.

### IR-8. A feast of the Mother of God on a Wednesday or Friday of a running sequence

**Rule.** When the Conception (December 9) or the Birth of the Virgin (September 8) falls on
a Wednesday or Friday whose fast readings are the running Advent or after-Assumption
sequence, the feast's four readings are read alone and the sequence's pair gives way. St.
James of Nisibis's fast is included: every Wednesday December 9 is that fast's third day,
and its readings are the sequence's. The pair not read: for the Conception
1 Thessalonians 5.12–28 and Luke 14.1–11 (Friday) or 2 Thessalonians 2.1–17 and
Luke 14.25–27 (Wednesday), for the Birth of the Virgin the Friday after the Assumption
(2 Corinthians 1.23–2.11 and Mark 6.1–6). A fast week whose days have a pair of their own
(the Holy Cross fast, Advent's first week) keeps it: the feast's four, then the day's pair.
The feasts' four: Song of Songs 6.3–8, Malachi 3.1–2, Galatians 3.24–29, Luke 1.39–56 (the
Conception); Proverbs 31.29–31, Isaiah 61.9, Galatians 3.24–29, Matthew 1.1–17 (the Birth of
the Virgin).

**What the print says, and why this is still a rule.** The print points the other way. Both
canons (the Birth of the Virgin, First Volume p527.062–p528.005; the Conception,
p545.082–p546.021) set the feast's four in the morning office (p527.071–080;
p546.004–012) and close the Midday hour with «Եւ ապա զաւուր գիրքն կարդա», "and then read
the day's Book" (p527.084–086; p546.015–017). The print uses «աւուր» for the day's own
readings as against a feast's (p487.022–023, p487.029–030, p463.004–005). Read literally,
the rubric keeps the day's pair on every weekday, the running sequence's Wednesday and
Friday included, which IR-8 drops. The canons do not distinguish the two kinds of weekday.
IR-8 rests on the official Օրացոյց, the maintainer's ultimate authority, which does: on every
Wednesday and Friday of the running sequence it prints, it prints the feast's four alone and
no rubric (Precedent).

**Where the rubric is followed.** In the Holy Cross fast, which follows the Birth canon
(«Եւ ապա պահք սրբոյ Խաչին, յորս տօնք ոչ գոն», p528.006) with its own pair for each weekday
(p528.007–037), the engine keeps the pair, as the rubric says. The Second Volume marks
September 8 there as a fast day as well as the feast (p561.016, p572.019, p576.075), with
no reading rubric. Antelias prints the pair with the feast (2020–2022 and 2025, the pair
listed first); Etchmiadzin 2020 prints the feast's four and the canon's rubric, with the
Gospel added (2020-09-08). Advent's first week is the same: on the Presentation of the
Virgin both calendars read the fast day's pair with the feast.

**Precedent.** The Antelias Օրացոյց for 2020-12-09 (Wednesday), 2022-12-09 (Friday) and
2023-09-08 (Friday), and the Etchmiadzin Օրացոյց for 2020-12-09, print the feast's four
alone, with no rubric for the day's Book (Antelias 2020 misprints the Conception's Gospel;
`docs/verification/oratsoyts-errata.md`). 2020-12-09, the key precedent, is a Wednesday of
St. James of Nisibis's fast. Etchmiadzin 2020 draws the line itself: it prints the rubric
on 2020-09-08, in the Holy Cross fast, and omits it on 2020-12-09. sacredtradition.am adds
the sequence's pair on all eleven cached days.

**Counter-precedent.** Etchmiadzin 2025 lists the Birth of the Virgin on 2025-09-08, the
first day of the Holy Cross fast, with the feast's four alone and no rubric, a shortened
listing against its own 2020 entry. If that is the practice, the Holy Cross fast's pair
gives way as well. Weighed and not followed: the maintainer decided on 2026-12-11 that the
Holy Cross fast keeps its pair with the feast's four, as the print's rubric says.

**Applied.** `engine._feast_displaces_weekly_fast`, in `_tier_embedded_composite`, where the
day carries an `AdvFer` or `AsFer` coordinate; served as `generative-composite`,
`inferred-rule`. 227 days in 2001–2532: 153 Decembers 9th and 74 Septembers 8th (always a
Friday). In 2001–2027: December 9 in 2005, 2009, 2011, 2015, 2016, 2020, 2022 and 2026;
September 8 in 2006, 2017 and 2023. What the engine takes from the source on the cached
days is registered in `dev/source_corrections.INFERRED_RULE_OMISSIONS`. The Presentation of
the Virgin (November 21) never meets the running sequence: it falls in Advent's first week.

**Not applied.** On a Sunday the feast keeps the Sunday's three readings after its own, as
IR-7 does for the Presentation of the Lord: December 9 on the Third Sunday of Advent (2001,
2007, 2012, 2018), and September 8 on the Barekendan of the Holy Cross fast (2002, 2013,
2019, 2024; Isaiah 13.2–11, 2 Corinthians 7.4–16, Mark 7.31–37). No calendar for those
years is to hand. Decided 2026-12-10 for December 9.

**Would confirm.** An Etchmiadzin Օրացոյց for December 9 on a Friday (2005, 2011, 2016,
2022) or for September 8 on a Friday (2006, 2017, 2023). Every Wednesday December 9 in range
is shaped exactly like 2020, so another such year would add nothing new.

**Would overturn.** The canons' own Midday rubric, «Եւ ապա զաւուր գիրքն կարդա»
(p527.084–086, p546.015–017), read literally keeps the sequence's pair; an Օրացոյց that
prints that rubric, or the pair, on a December 9 or September 8 of the running sequence
would overturn the rule. In part: more Etchmiadzin years like 2025 reading the Birth of the
Virgin alone in the Holy Cross fast (see Counter-precedent).

**Status.** Adopted by the maintainer, 2026-12-10: for December 9, and extended the same day
to September 8. The Holy Cross fast's line confirmed 2026-12-11.
