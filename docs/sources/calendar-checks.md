# Checks against published calendars

Two records, kept together: the official Օրացոյց entries the maintainer supplied, and a
second digitization of the printed books with the dated sources it led to. Both are cited
from `inferred-rules.md`. The full-year comparison of twenty editions, every day against the
engine, is in [`../verification/oratsoyts.md`](../verification/oratsoyts.md).

## Checks against the printed Օրացոյց

Entries supplied by the maintainer on 2026-12-09 from the Antelias Օրացոյց (2020, 2021,
2022, 2023, 2025; pasted in ArmSCII-8 and decoded here) and the Etchmiadzin Օրացոյց (2020,
2025). Only the reading lists («Ճշ. ընթ.») and the rubric phrases an argument needs are
recorded. "Site" is sacredtradition.am; "print" is the Տօնացոյց (Jerusalem, 1915).

| Date | Source | Readings listed | Bears on | Result |
|---|---|---|---|---|
| 2020-02-01 | Antelias; Etchmiadzin | Առ 8.33–36; Ովս 10.12; Ամս 5.10–14; **Գրծ 20.25–32**; Յհ 10.11–16 | Decision 10, Theologian | Acts 20, as the print. Site and engine have 2.25–32 |
| 2021-07-31, 2022-01-29, 2023-01-28 | Antelias | same, Գրծ 20.25–32 | Decision 10 | same |
| 2025-02-01 | Antelias; Etchmiadzin | same, Գրծ 20.25–32 | Decision 10 | same |
| 2020-04-18, 2021-04-10, 2022-04-23, 2023-04-15, 2025-04-26 | Antelias (all five); Etchmiadzin (2020, 2025) | Գրծ 5.12–33; **Յկ 2.14–26**; Յհ 21.15–25 | Decisions 8, 9, Saturday of Easter week | James to verse 26, as the print. John 21.1–14 is not in the list; see note 1 (served from 3.0.0) |
| 2021-04-07 | Antelias | **Գրծ 3.22–4.12; Յկ 1.1–12**; Ղկ 24.36–40; «Գիրք եւ Աւետարան աւետման» Երգ 1.1–11; Առ 11.30–12.4; Ես 52.7–10; Զք 2.10–13; Մղ 3.1–2; Բ Կր 6.16–7.1; Ղկ 1.26–38 | Decision 7, Annunciation in Eastertide | The day's Acts and James are read, as the print. Site and engine omit them |
| 2021-08-06 | Antelias | **Բ Տմ 3.1–7; Յհ 6.64–72** | Decision 6, IR-3 | The Third (next unread), as the site and the engine |
| 2022-02-15 | Antelias | Իմստ 6.12–21; Ես 18.7–19.7; Բ Կր 4.10–5.5; Յհ 16.1–5. Named «Սրբոց Ատովմեանց զօրավարացն: Եւ սրբոց Սուքիասեանց վկայիցն» | Decision 5, IR-2 | The first-named canon's readings only |
| 2023-02-06 | Antelias | same four readings. Named Atomians «Եւ սրբոցն՝ Մարկոսի եպիսկոպոսին…» | Decision 5, IR-2 | The first-named canon's readings only |
| 2023-02-13 | Antelias | Իմստ 5.16–23; Ես 35.1–2, 61.6–7; Ա Պտ 1.3–9; Ղկ 12.4–10; «Նախատօնակի Աւետարան» **Ղկ 2.22–40**. Rubric: «Ապա նախատօնակ արա … Ապա գիրք, Ալէ., Աւետ.» | Decision 4, Presentation eve | See note 2 |
| 2020-04-07 | Antelias | Մր 12.13–44; Ծն 6.9–9.17; Առ 9.1–10.6; Ես 40.9–17; Մտ 24.1–26.2; «Գիրք եւ Աւետարան աւետման» Երգ 1.1–11 … Ղկ 1.26–38 | Great Tuesday with the Annunciation (order) | See note 3 |
| 2020-04-07 | Etchmiadzin | «Ճշ. ընթ.» has the Annunciation's seven only (Երգ 1.1–11 … Ղկ 1.26–38). Morning: «զաւուր Աւետարանն կարդա». Evening: «Զաւուր գիրք» | same | See note 3 |
| 2021-02-14 | Antelias | Morning office: «Գիրքն եւ զԱւետարանն երեկոյինն են» (the evening's Book and Gospel; no Մտ 6.22–7.27). Midday: Ես 24.21–25.8; Գրծ 7.47–50; Գղ 4.1–7; Ղկ 2.41–52; «Գիրք եւ Աւետարան Բարեկենդանի» **Ես 58.1–14; Հռ 13.11–14.25; Մտ 6.1–21** | Analogy for IR-4 and IR-5; a new difference; IR-7 | See note 4 |

### Notes

1. **John 21.1–14.** Neither Օրացոյց cites it. Both list John 21.15–25 as the Midday
   Gospel. The Etchmiadzin rubric for the evening has two Gospels without citations
   («Աւտրն.» after the first psalm and again after the dismissal psalm), which fits the
   print's two evening Gospels but does not name them. Not settled by these entries; the
   print is explicit (p486.041–046), and from 3.0.0 the engine serves John 21.1–14 in the
   evening of every Saturday of Easter week, before the dismissal's John 21.15–25
   (`dev/source_corrections.apply_easter_saturday_evening`). Both
   Օրացոյց also list none of the Forerunner's readings (Proverbs 8.4–11 to Mark 6.14–29),
   which the site and the engine serve on this day.
2. **Presentation eve, 2023-02-13.** Antelias gives the eve a Gospel, Luke 2.22–40, and its
   rubric has books before it («Ապա գիրք»), without citing them. The site's version (after
   the Ghevondians, Leviticus 12.6–8 and nothing else, no Gospel) is contradicted. The
   print's six-reading eve ends with Luke 2.22–40 and is consistent with the entry; the five
   books are not listed, so the entry does not prove them one by one.
3. **Great Tuesday with the Annunciation, 2020-04-07.** Etchmiadzin sets out the order the
   print gives: the day's Gospel in the morning, the Annunciation's readings at Midday, the
   day's books in the evening. Antelias prints one list, the day's five and then the
   Annunciation's seven, which is the order the site and the engine have. The readings are
   the same; the two calendars differ only in how they list them.
4. **The Presentation on the Bun Barekendan Sunday, 2021-02-14.** At the morning office
   Antelias reads the Myrrhbearers' Gospel of the burial only, then «Գիրքն եւ զԱւետարանն
   երեկոյինն են», the evening's Book and Gospel, as the canon has it (p463.051–053); it
   has no Matthew 6.22–7.27. At Midday it reads the feast's four and then the Sunday's
   three. The site has no Barekendan reading on this day (it has the four morning
   Gospels, the six eve readings and the feast's four); the engine has served the
   Sunday's three since 2.2.0 (IR-7). This was a difference on a served day that the
   verification had not listed. It is also the nearest precedent for a dominical feast
   meeting a Barekendan Sunday: both sets are read, the feast's first.

### Versification, confirmed in passing

The Antelias lists use the print's numbering where the site differs: Song 1.1–11 (site
1.2–11), Wisdom 5.16–23 (site 5.15–22), Wisdom 6.12–21 (site 6.11–20), John 16.1–5 (site
16.1–4), John 6.64–72 (site 6.64–71), Romans 13.11–14.25 (site 14.26). Acts 7.47–50 on
2021-02-14 confirms that the print's «Ե.47» (p463.062) is a typo for Է.

### Agreement between the two calendars

On the days both were supplied (2020-02-01, 2020-04-18, 2025-02-01, 2025-04-26) the reading
lists are identical. On 2020-04-07 they differ in layout only (note 3).

### Other things seen

- The engine's name on 2022-02-15 has three parts (Atomians, Mark the Bishop and his
  companions, Sukiasians); Antelias and the site name the Atomians and the Sukiasians only.

### Follow-up against the print (2026-12-09)

- **Saturday of Easter week.** The print puts the Forerunner's five readings in the morning
  office (p486.018–029), Acts 5.12–33, James 2.14–26 and John 21.15–25 at Midday
  (p486.030–040), and John 21.1–14 then John 21.15–25 in the evening (p486.041–052). Both
  Օրացոյց list the Midday only, and agree with it. The site had no John 21.1–14 but on
  2018-04-07; from 3.0.0 the engine serves it on every Saturday of Easter week. Nothing is wrong with the engine serving
  the morning readings; they are not Midday readings.
- **The Presentation on the Bun Barekendan Sunday.** The print has no sentence on the
  Sunday's Midday (p586.064–066, p463.045–047). Adopted as inferred rule IR-7 on the
  Antelias entry; re-examined against the print and kept, 2026-12-13
  (inferred-rules.md).

### Read later (2026-12-21 to 2026-12-23)

The maintainer's other editions were read for the open questions: Antelias 2024, and
Etchmiadzin 2013–2019 and 2022–2024 (Etchmiadzin 2021 is not to hand); and on 2026-12-23
Constantinople 2021, for the same days. What they showed:

| Date | Source | What it prints | Bears on |
|---|---|---|---|
| 2016-07-16 to 2016-08-06 | Etchmiadzin | the saints the engine serves on every day: Athanasius and Cyril on July 23, the Theologian alone on July 30, no repeat of St. Peter | IR-1 (a), confirmed |
| 2024-01-18, 2024-08-01 | Antelias; Etchmiadzin | Anton alone on January 18; Tryphon on August 1 | IR-1 (b), confirmed |
| 2016-02-14 | Etchmiadzin | the eve's Book and Gospel at the morning office; the feast's four alone at Midday; at the night office a Gospel it calls the Temple's | IR-10, against; `unresolved-conflicts.md` §1, §12 |
| 2019-04-07 | Etchmiadzin | the Sunday's Gospel at the night office, uncited (the print's Luke 21.5–38, p470.044–047); the Annunciation's Book and Gospel at the morning office; the feast's seven alone at Midday | IR-5, against its Midday half |
| 2024-02-14 | Antelias | the Lenten Wednesday's Exodus 1.1–2.10 and Joel 1.14–20, then the feast's four | `unresolved-conflicts.md` §4 |
| 2013-02-14, 2024-02-14 | Etchmiadzin | the feast's four alone (2018-02-14 uncited) | §4, IR-12 |
| September 8, November 21, December 9 in every edition | Etchmiadzin | `unresolved-conflicts.md` §13 (by day type) and §10 (its reading of the rubric) | IR-12, IR-18 |
| 2021-02-14 | Constantinople | the feast's four Gospels and the burial portion of the Myrrhbearers' Gospel at the night office; the previous evening's Book and Gospel at the morning office; the feast's four alone at Midday | IR-7, against its Midday (reviewed 2026-12-23: kept as served (keep-by-default; the 2021 calendars split, Antelias for, Constantinople against)); §12, agrees |
| 2021-04-07 | Constantinople | the Annunciation on the Wednesday of Easter week: what the engine serves, by the canon's Fifty Days clause | agrees |
| 2021-09-08 | Constantinople | the feast at the morning office; after the canon's rubric, the day's pair at Midday (2 Corinthians 9.1–9, Mark 8.22–26) | agrees; §9, §10, §13 |
| 2021-11-21 | Constantinople | the feast at the morning office; after the canon's rubric, the Sunday's three at Midday | agrees; §9 |
| 2021-12-09 | Constantinople | the feast's Book and Gospel at the morning office; the canon's Midday rubric, uncited; the day marked a fast | IR-18, against (reviewed 2026-12-23: an uncited contrary entry, kept because IR-18 rests on the print's structure and Antelias reads the feast alone that day) |
| 1967-02-14 (Tuesday of Lent) | Antelias 1967 | the previous evening's Book and Gospel at the morning office; hymns only at Midday. On the pages read (February, September, November, December) the edition cites no readings, and it names none for the Lenten weekdays around this day | IR-12, §4: says nothing either way (uncited, not counted) |
| 1967-09-08 (Friday) | Antelias 1967 | after the Midday hymn, the canon's rubric «Զաւուրն գիրքն եւ զԱւետարանն կարդա», uncited | §8: leans to the pair, uncited, not counted |
| 1967-11-21 (Tuesday of Advent's first week) | Antelias 1967 | hymns only at Midday, no rubric (the print's canon has none either) | §13: says nothing either way (uncited, not counted) |
| 1967-12-09 (Saturday) | Antelias 1967 | after the Midday hymn, the canon's rubric «Ապա զաւուր Գիրքն կարդա», uncited. The day is misprinted «Ուր.» (Friday); the 10th is «Կիր.», so the 9th is the Saturday | IR-18: the same uncited rubric as Constantinople 2021-12-09, from a See whose cited entries (2020–2025) read the feast alone on these days, so the rubric looks copied from the canon rather than read; not counted |

### Etchmiadzin 2026 and 2027 (read 2026-12-26)

The Mother See's editions for 2026 and 2027, added by the maintainer on 2026-12-26 and
compared day by day (`../verification/oratsoyts.md` §9). The days that bear on the open
questions:

| Date | What it prints | Bears on |
|---|---|---|
| 2026-12-09 (Wed) | «Պահք»; the morning office's Book and Gospel, uncited; at the Liturgy the Wednesday's pair alone, 2 Thessalonians 2.1–16 and Luke 14.25–27 (p546.051–056) | the print's rubric, and the engine (`unresolved-conflicts.md` §7). It was against inferred rule IR-19, which the maintainer withdrew on 2026-12-27 on this edition's evidence |
| 2027-01-01 (Fri) | named the fast's third day, with the Friday's hymn; the third day's set, Hebrews 12.5–17 and Luke 20.41–21.4 (p549.047–052) | IR-22, against; as Etchmiadzin 2016 (`unresolved-conflicts.md` §15) |
| 2027-01-17 (Sun) | headed the First Sunday after the Nativity; the Barekendan's three alone at Midday | IR-23, against its First-Sunday half; as Etchmiadzin 2016 |
| 2027-02-14 (Sun) | the burial portion of the Myrrhbearers' Gospel at the night office, uncited; the eve's Book and Gospel at the morning office; the feast's four alone at Midday | IR-10, against its Midday half (as Etchmiadzin 2016); `unresolved-conflicts.md` §12, agrees |
| 2026-04-07, 2027-04-07 | the Annunciation's Book and Gospel, then the day's Gospel, at the morning office; the feast's seven at the Liturgy | `unresolved-conflicts.md` §17: the feast at Midday, as Etchmiadzin 2013, 2015, 2016 |
| 2026-09-08 (Tue), 2027-09-08 (Wed) | the feast's four alone at the Liturgy, no rubric | `unresolved-conflicts.md` §10, §13 |
| 2026-11-21 (Sat), 2027-12-09 (Thu) | the feast alone | IR-18, agrees; IR-26, agrees (the feast's readings cited as the Liturgy's, the Midday's) |
| 2027-11-21 (Sun) | the Presentation of the Virgin's seven alone at the Liturgy, none of the Sunday's three | the canon's «ըստ աւուր պատշաճին» (p543.038–041), which the engine reads as the Sunday's three, as Constantinople 2021-11-21 |
| 2026-08-01 (Sat), 2027-07-31 (Sat); 2026-12-05 (Sat) | the first-named canon's four (Athanasius and Cyril, with the Theologian); Nicholas's three | IR-2, agrees |
| 2026-01-25, 08-09, 09-06, 12-27; 2027-01-17, 08-08, 09-05, 12-26 | the Barekendan's own proper (or the pre-fast proper) on every Barekendan Sunday | `unresolved-conflicts.md` §19, agrees |
| 2026-04-24, 2027-04-24 | the day's own Eastertide readings, no proper | `unresolved-conflicts.md` §16, agrees |
| Wednesdays and Fridays of both years | the weekly fast marked on Easter+45 and +47 and inside the named fasts; not in the Nativity or Assumption octave, nor on the Exaltation's Wednesday and Friday | IR-25, agrees |

### Antelias 2026 (read 2026-12-27)

The Catholicosate of Cilicia's edition for 2026, from the public repository
frgarabed/calendar on GitHub, compared day by day (`../verification/oratsoyts.md` §10).
The days that bear on the open questions:

| Date | What it prints | Bears on |
|---|---|---|
| 2026-12-09 (Wed) | «Պահք»; the feast's four alone | against the served reading, the feast's four then the Wednesday's pair (IR-19, which read the feast alone, withdrawn 2026-12-27); as Antelias 2020, while Etchmiadzin 2026 reads the pair: the two 2026 calendars split (`unresolved-conflicts.md` §7) |
| 2026-11-21 (Sat) | the Advent fast's Tuesday pair (p543.061–067), printed already on 11-17, then the feast's seven | IR-18; classed as the calendar's misprint, not counted (Antelias 2020-11-21, a Saturday: the feast alone) |
| 2026-09-08 (Tue) | named the Holy Cross fast's second day; the day's pair, then the feast's four | `unresolved-conflicts.md` §13, row 13: the pair, as Antelias 2020–2022 and 2025 |
| 2026-01-19, 01-22, 08-01, 08-03, 10-27; 12-05 (Sat) | the first-named canon's set on every joined day (Cyricus's five on 01-22, without Gordius's Gospel); Nicholas's three | IR-2, agrees (as 2023 and 2025); IR-24, the first canon's alone (as 2021, 2023, 2025) |
| 2026-01-01 (Thu), 01-02 (Fri), 12-23 (Wed), 12-30, 12-31 | the third set; the Friday's set; the "among the feasts" Wednesday pair; the first and second sets | IR-22, agrees (`unresolved-conflicts.md` §15) |
| 2026-04-07 (Easter Tuesday) | the day's Acts 2.42–3.21 and Luke 24.13–35, then the feast's seven | `unresolved-conflicts.md` §17: as Antelias 2021 and 2024 |
| 2026-02-15 (Bun Barekendan) | "the burial only" of the Myrrhbearers' Gospel at the night office, uncited | `unresolved-conflicts.md` row 14: as 2021-02-14 |
| 2026-01-25, 02-15, 06-14, 07-05, 08-09, 09-06, 09-20, 11-15, 12-06; 12-27 | the Barekendan's own proper on every Barekendan Sunday; the pre-fast proper on 12-27 | `unresolved-conflicts.md` §19, agrees |
| 2026-02-01 (Sun) | headed with the Sunday after St. Sargis's own hymn, «Անսկիզբն Բանդ» (p464.026), but the Third Sunday after the octave's readings (p460.031–038), not that Sunday's own (p464.026–034) | the calendar's misprint, another day's readings; Antelias 2021-01-31 and 2024-01-28, with the same hymn, read the Sunday's own proper |
| 2026-04-24 | the Twentieth day of Eastertide's own six | `unresolved-conflicts.md` §16, agrees |
| Wednesdays and Fridays | «Պահք» on Easter+45 and +47, the Assumption octave's Wednesday and Friday, the Exaltation's Wednesday and Friday, and 12-09; not in the Nativity octave | IR-25: as Antelias 2022–2025; against the engine on the octave and the Exaltation's days (tiers 2 and 3) |

### On hand, not yet read

Scans only; none has been read.

| Edition | Days it would test |
|---|---|
| Constantinople 1829 and 1836 (`resources/oratsoyts/Կոստանդնուպոլիս/`) | Constantinople's reading of the canons' Midday rubric (IR-18) |

### Calendars still wanted

| Year | Dates | Confirms |
|---|---|---|
| 2008 | Jan 13 | IR-4, octave on the Barekendan Sunday (the only year since 1924) |
| 1996 | Jan 27; Aug 3 | IR-1, pair ՂՁ (no other year before 2080) |
| Etchmiadzin 2021, 2010 or 1999; Constantinople 1926, 1988, 1999 or 2010 | Feb 14 on the Bun Barekendan (1926, 1988, 1999, 2010 and 2021 in 1924–2082; next 2083) | IR-7, kept as served with the 2021 calendars split |
| 2027 (Antelias) | Feb 14 | IR-10, provisional (`unresolved-conflicts.md` §1); Etchmiadzin 2027 is read: the feast alone at Midday |
| 2001 | Apr 7 | IR-11 (`unresolved-conflicts.md` §5) |
| 2028 (Sep 8), 2033 (Dec 9) | Fridays | the Friday pair, kept and open (`unresolved-conflicts.md` §8) |
| 2021 (Etchmiadzin) | the dates above | the Antelias results, from the Mother See |

### A second reading of the print

The Armenian Liturgical Companion was compared with every entry above on 2026-12-09; see
the section below. It is not a calendar and does not remove any row from the table of
calendars still wanted.

## Checks against the Armenian Liturgical Companion

Read on 2026-12-09 from https://companion.achrct.org (calendar view, one day at a time, in
the browser; the site computes each day on the client). Its author has revised the site since,
first in answer to our notes of 2026-12-18; the days that changed are marked "as read on
2026-12-19" or "as read on 2026-12-21" (when every day of §1 and §2 but 2021-08-06 was read
again). It is an independent digitization of the Շարակնոց, Տօնացոյց and Ճաշոց, with a
lectionary derived from them.

**What kind of witness it is.** It is a second, independent *reading of the printed books*.
It is not an official calendar. Where the print speaks, its agreement shows that two
separate digitizations read the print the same way. Where the print is silent, its answer
is its author's inference, as ours is, and does not replace an Օրացոյց.

"Engine" is `armenian_lectionary`; "site" is sacredtradition.am; "print" is the Տօնացոյց
(Jerusalem, 1915).

### 1. Against the 17 Օրացոյց entries

| Date | Companion | Against the Օրացոյց |
|---|---|---|
| 2020-02-01, 2021-07-31, 2022-01-29, 2023-01-28, 2025-02-01 | Prov 8.33–36; Hos 10.12; Amos 5.10–14; **Acts 20.25–32**; John 10.11–16. Acts 2.25–32 shown apart as "also appointed" | Same |
| 2020-04-18, 2021-04-10, 2022-04-23, 2023-04-15, 2025-04-26 | Midday: Acts 5.12–33; **James 2.14–26**; John 21.15–25. Morning: the Forerunner's five. Evening: **John 21.1–14** (John 21.15–25 "also appointed") | Same Midday list |
| 2020-04-07 | Midday: the Annunciation's seven. Morning: Mark 12.13–44. Evening: Gen 6.9–9.17; Prov 9.1–10.6; Isa 40.9–17; Matt 24.1–26.2 | Same, in the Etchmiadzin layout |
| 2021-02-14 | Isa 24.21–25.8; Acts 7.47–50; Gal 4.1–7; Luke 2.41–52; then Isa 58.1–14; Rom 13.11–14.25; Matt 6.1–21. As read on 2026-12-21 the English Romans is "13:11–14:23; 16:25-27", beside «ԺԳ. 11 - ԺԴ. 25» | Same, same order |
| 2021-04-07 | The Annunciation's seven, then Acts 3.22–4.12; James 1.1–12; Luke 24.36–40 | Same readings. **Order differs**: Antelias lists the day's three first |
| 2021-08-06 | 2 Tim 3.1–7; John 6.63–71 in English, «Յովհ. Զ. 64-72» in Armenian (as read on 2026-12-19). On 2026-12-09 it had 2 Tim 2.3–14; John 5.31–47 | Same since the author's correction of 2026-12-18. Before it, **differed** |
| 2022-02-15 | Wis 6.12–21; Isa 18.7–19.7; 2 Cor 4.10–5.5; John 16.1–5. Named Atomians and Sukiasians. As read on 2026-12-21 the English Wisdom is "6:11-20", beside «Զ. 12-21» | Same, names too |
| 2023-02-06 | Same four (Wisdom in English "6:11-20" as read on 2026-12-21, as 2022-02-15). Named Atomians and Mark the Bishop with companions | Same, names too |
| 2023-02-13 | Midday: Wis 5.16–23 (in English "5:15-22" as read on 2026-12-21, beside «Ե. 16-23»); Isa 35.1–2; Isa 61.6–7; 1 Pet 1.3–9; Luke 12.4–10. Evening: Lev 12.6–8; Prov 8.22–24; Ezek 44.1–2; Mal 3.1–4; Gal 3.24–29; Luke 2.22–40 | Same Midday; the eve's Gospel agrees, and the books Antelias leaves uncited are the print's five |

**Result (2026-12-09): 15 of 17 the same in content and order, 1 the same in content with
the order reversed (2021-04-07), 1 different (2021-08-06).** It was not an exact match.

The one difference was the borrowed summer week (IR-3). On the neighbouring days the
Companion and the engine agree (2021-07-28 1 Cor 7.25–35, Matt 19.13–26; 2021-07-30 1 Cor
11.1–16, Mark 1.35–45; 2021-08-04 1 Tim 5.17–6.5, John 3.22–36); only the Friday differed,
and there the Antelias Օրացոյց supports the engine. The author corrected the Friday on our
report (2026-12-18), and as read on 2026-12-19 all four days agree. The Companion's Friday
is therefore a correction, not an independent witness for the summer Wednesday and Friday
continuation. The other 16 entries were read again on 2026-12-21: the readings, their order
and the names are unchanged; only the English verse numbers of Song, Wisdom and Romans differ
(next paragraph).

Its Armenian citation lines keep the print's verse numbering (Song 1.1–11, Wis 5.16–23, Wis
6.12–21, John 16.1–5, Rom 13.11–14.25), as the Antelias lists do. Its English did too when
read on 2026-12-09. As read on 2026-12-21 the English follows another numbering in several
readings: "Song of Songs 1:2-12", "Wisdom 5:15-22", "Wisdom 6:11-20" and "Romans 13:11–14:23;
16:25-27"; John 16.1–5 keeps the print's. On 2021-08-06, as read on 2026-12-19, the English
has John 6.63–71 (its Armenian 6.64–72).

### 2. The days still without an Օրացոյց

| Date | Companion | Bears on | Reading |
|---|---|---|---|
| 2008-01-13 | Midday: Col 2.8–15; Luke 2.21; then Isa 61.10–62.9; 2 Tim 2.15–26; John 6.15–21. Morning: Luke 2.8–20. "Also appointed": Luke 3.1–13 | IR-4 | Both sets, the octave's first. This is candidate (iii), and the engine's present content |
| 2019-04-07 | Midday: the Annunciation's seven, then Isa 66.1–24; Col 2.8–3.17; Matt 22.34–23.39. Morning: Luke 21.5–38 | IR-5 | Both sets, the feast's first. The engine has the same readings with the Sunday's first |
| 2016-01-16 | St. Peter the Patriarch, Blaise, Absalom | IR-1, pair ԷԶ | As the print |
| 2016-07-23 | Athanasius and Cyril; Proverbs 11.2–11 … (as read on 2026-12-19). On 2026-12-09: **St. Peter the Patriarch, Blaise, Absalom again** | IR-1 | Now as IR-1, the site and Vemkar. Before: section Զ as printed |
| 2016-07-25, 26, 28 | Anton; Theodosius and the Children; Cyricus with Gordius | IR-1 | Section Զ as printed |
| 2016-07-30 | Gregory the Theologian alone (as read on 2026-12-19). On 2026-12-09: **Athanasius and Cyril with Gregory the Theologian** | IR-1 | Now as IR-1, the site and Vemkar. Before: section Զ as printed |
| 2016-08-01, 02, 04 | Vahan with Eugenia; Tryphon; Eugenius | IR-1 | Section Զ as printed |
| 2024-01-18 | Anton **with Tryphon, Barsauma, Onophrius** | IR-1, pair ԻԺ | As the print; Tryphon kept twice |
| 2024-08-01 | Tryphon, Barsauma, Onophrius | IR-1 | As the print |
| 1996-01-27 | Athanasius and Cyril **with Gregory the Theologian** | IR-1, pair ՂՁ | As the print; the Theologian kept twice |
| 1996-08-03 | Gregory the Theologian | IR-1 | As the print |
| 2022-04-07, 2025-04-07 | The Annunciation's seven only ("fast lifted") | Annunciation on a Lenten weekday | As the engine (the feast alone) |
| 2001-04-07 | Morning: the Saturday's three; then the Annunciation's seven; then Prov 14.27–35; John 11.55–12.11. As read on 2026-12-21 the page groups them by service (Liturgy first, then Morning) and adds a night Gospel, John 5.19–30 | Annunciation on Lazarus Saturday | IR-11: the engine serves the same readings, the Saturday's morning three first; the page's Liturgy-first grouping is a display order, and its Liturgy, like the engine, has Prov 14.27–35 and John 11.55–12.11 after the seven. The engine does not serve John 5.19–30: the print gives Lazarus Saturday no night Gospel, and the night after it is Palm Sunday's vigil (p471.026–042) |
| 2027-02-14 | Morning: Luke 4.42–5.11 (in English "Luke 4:41–5:11" as read on 2026-12-21, beside «Դ. 42 - Ե. 11»). Liturgy: the feast's four, then Isa 33.2–22; Rom 12.1–13.10; Matt 5.17–48 | Presentation on the Second Sunday of Lent | IR-10: the engine serves the feast's readings and the Sunday's three, but not Luke 4.42–5.11 (the feast's morning office has its own Book and Gospel, p463.051–053) |
| 2021-02-14 | Morning service: Matt 6.22–7.27; also the burial Gospel Matt 27.57–61 | Presentation on the Bun Barekendan | IR-7: the engine does not serve Matt 6.22–7.27 (it gives way to the feast's morning Book and Gospel, p463.051–053, as Antelias 2021 reads). From 3.0.0 it serves Matt 27.57–61, after the feast's night Gospels, at the morning office by IR-13: the canon's Sunday clause (p463.045–047) and the Bun Barekendan's citation (p466.045–047), read together (our reading of the two rubrics) |
| 2023-04-07 | The Annunciation's seven at Midday, with Great Friday's offices | Annunciation on Great Friday | — |
| 2020-02-13, 2022-02-13, 2025-02-13 | Evening: the same six readings as 2023-02-13 | Presentation eve | As the print, on a Thursday, a Sunday and a Thursday |

What this shows:

- **IR-1 (no saint kept twice in a leap year).** On 2026-12-09 the Companion did not apply
  it: in all three leap pairs looked up it laid down the second letter's section exactly as
  printed, so St. Peter (2016), Tryphon (2024) and the Theologian (1996) were each kept
  twice. That confirmed our transcription of sections Զ, Ժ and Ձ. As read on 2026-12-19,
  after its author's revision of 2026-12-18 ("matching the printed calendars"), 2016 follows
  IR-1: no repeat of St. Peter, the Theologian alone on July 30. 2024 and 1996 are unchanged:
  Tryphon (named with Anton on 2024-01-18) and the Theologian (named with Athanasius and
  Cyril on 1996-01-27) are still kept twice. The author has no Օրացոյց for 2016 (maintainer,
  2026-12-19), and the change answered our notes, so it is no evidence for the rule. **The
  2016 (or 1932), 2024 and 1996 Օրացոյց are still the only thing that can settle it.**
- **IR-4 and IR-5 (a feast on a Barekendan or Lenten Sunday).** The Companion reads both
  sets in both cases, the feast's first. That is the shape of Antelias 2021-02-14. It is
  support for candidate (iii) of IR-4 and for keeping the Sunday's three readings in IR-5,
  from a reader of the print, not from a calendar. On order the Companion is not evidence:
  it always puts the feast first, and Antelias puts the day's readings first on 2021-04-07.
- **John 21.1–14.** The Companion has it as the evening Gospel of the Saturday of Easter
  week in all five years, as the print does (p486.041–046).
- **Presentation eve.** The print's six readings on every weekday tried.

### 3. Not looked up

December 5 as a saint's day before 2026 (2025-12-05 is a plain Friday fast, so the Nicholas
order could not be read there; 2026-12-05 is read below). The 2048 and 2488 year types:
outside the range the Companion's author verified.

### 4. Second pass: the sources behind the Companion (2026-12-09)

The maintainer pointed to the Companion's own evidence views (Jashots scan, Oratsooyts scan,
"About this day"). What they hold, and what was read through them:

- **Scans.** The Jashots (Jerusalem 1967), two Gospel books, the Sharagnots, and **one
  Օրացոյց: Etchmiadzin 2026**. Days of other years have no Oratsooyts button. The "About
  this day" notes say the author also used printed yearly calendars for 2013–2026 (but has
  none for 2016: maintainer, 2026-12-19); their day entries are not on the site.
- **"About this day"** for 2008-01-13 and 2019-04-07 explains the fast status only. It gives
  no ground for how the two sets of readings are combined, so the Companion's order there
  stays its own inference.
- **Not independent of our engine.** Its collision file cites this engine (2002–2027) as
  evidence. Where the Companion and the engine agree, that is not always two witnesses.
- **Vemkar.** Its data files cite the Eastern Diocese's Vemkar Daily Lectionary
  (armenianscripture.wordpress.com), dated posts made on the day. Fourteen day pages were
  read there, 10 s apart. It has no 2008. The posts for 2016-02-14 and 2021-02-14 were
  supplied by the maintainer, and the 2019-04-07 post read in full (2026-12-17).

### Read from the Etchmiadzin Օրացոյց 2026 (scan pages 41–42, 180)

Read from scans before the whole edition was in hand; it was compared day by day on
2026-12-26 (above, and `../verification/oratsoyts.md` §9).

| Date | Entry | Bears on |
|---|---|---|
| 2026-02-13 (Fri) | Evening: «Նախատօնակ … իւր սարօքն: Գիրք, Աւտրն., Անդաստան» | Presentation eve: books and a Gospel, as Antelias 2023 and the print. Now confirmed from the Mother See |
| 2026-12-05 (Sat) | «Սրբոյն Նիկողայոսի եւ Գրիգորի Սքանչելագործ հայրապետացն, եւ միւս Նիկողայոսի հայրապետին եւ Միւռոնայ եպիսկոպոսին». «Ճշ. ընթ. (Եզեկ. 3.16–19; Բ Տիմ. 3.10–15; Յովհ. 10.11–16)» | Nicholas is named first, as in the print (p575.024, p559.070), and the readings are his. The site names Gregory the Wonderworker first and serves Wisdom 10.9–12, Malachi 2.5–7, 1 Peter 5.1–7, John 10.11–16 (2020 and 2026); the engine has served Nicholas's readings since 2026-12-09 (IR-2). The Companion's file says the 2020 printed calendar has the same three readings as 2026 |

### Read from Vemkar

| Date | Vemkar | Bears on |
|---|---|---|
| 2016-01-16 | Wisdom 5.1–8 … (Peter) | IR-1 ԷԶ |
| 2016-07-23 | Proverbs 11.2–11 … (**Athanasius and Cyril**, not Peter) | IR-1 (a) |
| 2016-07-25, 26, 28 | Proverbs 21.15–24 (Anton); Wisdom 6.2–10 (Theodosius); Proverbs 14.1–6 (Cyricus) | IR-1 (a) |
| 2016-07-30 | Proverbs 8.33–36 … (**the Theologian alone**) | IR-1 (a) |
| 2016-08-01, 02, 04 | Proverbs 7.1–7 (Vahan); Isaiah 41.15–20 (Tryphon); Zephaniah 3.19–20 (Eugenius) | IR-1 (a) |
| 2024-01-18 | Named Anton, **Tryphon, Barsauma, Onophrius**; Anton's four readings | IR-1 (b) |
| 2024-08-01 | Tryphon, Barsauma, Onophrius; their three readings | IR-1 (b) |
| 2021-08-06 | 2 Timothy 3.1–7; John 6.64–71 | IR-3 |
| 2019-04-07 | No service headings: the Annunciation's seven; Luke 21.5–38; Isaiah 66.1–24; Colossians 2.8–3.17; Matthew 22.34–23.39 | IR-5 |
| 2008-01-13 | no post | IR-4 |
| 2016-02-14 | The feast alone, under night office, morning office and Liturgy; none of the Second Sunday of Lent's readings | IR-10, §12 |
| 2021-02-14 | No service headings: the feast's fourteen; Matthew 6.22–7.27; Isaiah 58.1–14; Romans 13.11–14.25; Matthew 6.1–21 | IR-7, §12 |

Vemkar's citations use the same verse numbering as sacredtradition.am (Song of Solomon
1.2–11), so the two probably go back to one calendar. They are two publications of the
Church's practice, not two derivations.

### What is now resolved, and what is not

| Question | Verdict | Ground |
|---|---|---|
| 2021-08-06, IR-3 | **Resolved**: 2 Timothy 3.1–7, John 6.64–72. The Companion agrees since its correction of 2026-12-18 | Antelias 2021, Vemkar 2021, sacredtradition.am pattern |
| IR-1 (a), 2016 | **Resolved**: no repeat of Peter; all eight days from July 23 to August 4 as the rule lays them. The Companion agrees since its revision of 2026-12-18 (as read on 2026-12-19), which answered our notes and is not evidence | Etchmiadzin 2016, sacredtradition.am 2016 and Vemkar 2016. The print as printed repeats |
| IR-1 (b), 2024-01-18 name | **Resolved**: Anton alone, as sacredtradition.am names him; Vemkar and the Companion name Tryphon too. Readings are the same either way | Etchmiadzin 2024 and Antelias 2024 |
| IR-1, 1996 / 2080 type, 2048, 2488 | Rest on the rule | 1996 Օրացոյց would show the first |
| IR-5, 2019-04-07 content | **Kept as served** (2026-12-13, again 2026-12-22): morning Gospel and the Sunday's three readings beside the Annunciation's seven | Vemkar 2019 and the Companion keep all four; sacredtradition.am 2019 keeps the morning Gospel and drops the Midday three; Etchmiadzin 2019 reads the Gospel at the night office and drops the Midday three; Antelias 2021-02-14 by analogy |
| IR-5 order | Settled as the order of the offices, the feast first at Midday (2026-12-22): Vemkar and the Companion put the feast first; the site puts the Sunday first; Etchmiadzin 2019 reads the Sunday's Gospel first, at the night office | `unresolved-conflicts.md`, "Order" |
| IR-4, 2008-01-13 | Both sets in every witness (site, Companion); none is a dated calendar | needs the 2008 Օրացոյց |
| John 21.1–14 | **Resolved**: served in the evening of every Saturday of Easter week from 3.0.0. Print, Companion, Etchmiadzin rubric shape agree | — |
| Presentation eve | **Resolved** from both Sees | Antelias 2023, Etchmiadzin 2026 |
| December 5 on a Saturday | **Resolved** (IR-2, built 2026-12-09): the Օրացոյց and the print's name order give Nicholas's readings, and the engine serves them (`dev/source_corrections.apply_nicholas_joined_saturday`). The Companion agrees since its correction of 2026-12-18 (2026-12-05: Nicholas first; Ezekiel 3.16–19, 2 Timothy 3.10–15, John 10.11–16; as read on 2026-12-19), which holds the same Etchmiadzin scan | Etchmiadzin 2026 scan; 2020 by report |

The Companion's notes say its author used the printed calendars for 2013–2026, though the
author has none for 2016. The Etchmiadzin entries for 2019-04-07 and the 2024 entries for
January 18 are now read (above).
