# Verification: the Etchmiadzin 2020 Տօնացանկ

Etchmiadzin's Օրացոյց prints readings on Liturgy days only, so it says nothing about most
weekdays ([`oratsoyts.md`](oratsoyts.md) §7). The Mother See also published, for 2020, a
list of every day's readings, weekdays included. It was compared on 2026-12-29 with the
engine's response for each day of 2020 and with the Etchmiadzin 2020 Օրացոյց, with the
classes and conventions of `oratsoyts.md` and [`oratsoyts-classes.tsv`](oratsoyts-classes.tsv).
It is the source named in [`traditions-design.md`](../sources/traditions-design.md) §6
("frgarabed/calendar") and decision 16: its weekday readings are taken in as citations once
checked, without redistributing it. This file is that check. Since 3.1.0 the list serves,
under `see=etchmiadzin`, the 241 days the 2020 Օրացոյց prints no readings on (section 6).

Every citation, with its page, the engine's citation it meets, the Օրացոյց's status on the
day and its class, is in [`tonatsank-etchmiadzin-2020.tsv`](tonatsank-etchmiadzin-2020.tsv).

## 1. The source

| | |
|---|---|
| Title | «Ցանկ Աստուածաշնչեան ամենօրեայ ընթերցումների տեղիների 2020 հասարակ թուականին Քրիստոսի (Ըստ նոր տոմարի)», compiled by Deacon Artur Hakobyan (Mother See of Holy Etchmiadzin, 2020) |
| Basis, as its last page states | «Կազմուած ըստ Հայ Եկեղեցու Ճաշոցի (Վաղարշապատ, 1872 թ.)»: the Vagharshapat Ճաշոց of 1872, an edition we do not hold |
| File | frgarabed/calendar at a294893, `օրացոյց/Էջմիածին/2020 Տօնացանկ.pdf`; 49 PDF pages |
| SHA-256 | `1c51b286f8300e7503650bd4326b75794194652dbb8179cedb69fc92d8f6c1c9` |
| Pages | The PDF page is the printed page. p1 title; p3 the Lord's Prayer; pp4–6 the year's feasts and their dates; **pp7–47 the days**, January 1 on p7 and December 31 on p47; p48 the colophon |
| Licence | None. The PDF and its text are not committed; the register holds citations, classes, pages and the SHA-256 (design §7, decision 15) |

Each day is one entry: the day's number, the great-feast dagger, the weekday, the tone,
the day's name (with «Պահք» on a fast day), then its citations, all separated by colons.
There is no «Ճշ. ընթ.» label and no psalm. On February 2 a note says that the Ճաշոց is not
read on the four days of the Fast of the Catechumens («… Ճաշու գիրք չի կարդացւում»), and
February 3–6 list no citation, as the engine serves none.

In Holy Week and the Fifty Days the list holds the morning and evening Gospels as well as
the Liturgy's readings, in the engine's order of the offices (Easter+8, 2020-04-20: Luke
4.31-41, then Acts 6.8-7.29, James 3.13-4.6, John 1.18-28, then Matthew 4.12-25 and Mark
1.14-20). On Great Monday and Great Wednesday, which have no Midday in the engine, it lists
the morning's Gospel and the evening's four. Elsewhere, the Nativity octave included, it
lists the Liturgy's readings only. The Օրացոյց does the same: on the Eastertide Saturdays
and Sundays it prints, its «Ճշ. ընթ.» parenthesis holds the same run, morning Luke to
evening Mark (2020-04-25, 04-26).

The list marks no office. The only marks within a day are «Կարգ Ոտնլուայի» on Great
Thursday and «Կարգ Թաղման» on Great Friday, before the rites' readings, where the Օրացոյց
has the same rites after «Յերեկոյին». The Տօնացանկ never prints «Յերեկոյին». On January 5
and Great Saturday the Օրացոյց's only «Ճշ. ընթ.» comes after «Յերեկոյին» (the Ճրագալոյց);
the Տօնացանկ lists the same readings with no mark. All four days are days the Օրացոյց
prints.

The Antelias 2021 Տօնացանկ and the Venice 1793 calendar in the same repository cite no
readings. Their text layers were confirmed on rendered pages: Antelias 2021 (PDF pages 11
and 26; its text layer holds no chapter and verse on any page) prints each day's header,
name and fast mark and nothing else; Venice 1793 (PDF
pages 11 and 31; its text layer is an unusable OCR) prints the day's saints, tone, both
calendars' dates and the moon's phases.

## 2. How it was read

`dev/tonatsank.py` reads the PDF (with PyMuPDF) or a text extracted from it, and writes and
checks the register:

```bash
python dev/tonatsank.py "<dir>/2020 Տօնացանկ.pdf" --oratsoyts <resources>/oratsoyts/Էջմիածին/2020.txt
python dev/tonatsank.py ... --extract T20.txt   # the text, each page opened by a form feed
python dev/tonatsank.py ... --write             # (re)write the register; --check exits 1 if stale
python dev/tonatsank.py --verify-register       # the committed register alone
```

The day headers, the abbreviations and the citation grammar are the Օրացոյց checker's
(`dev/verify_oratsoyts.py`, imported, unchanged). The module adds the layout's own page
furniture (the running head in title case, «Յունուար»; the month's «(31 օր)»), joins a
citation that crosses a page («Բ» at the foot of p16, «Մնաց. 4.2-6» at the head of p17,
Great Thursday), reads four abbreviations the Օրացոյցներ do not use («Օսէէ», «Ամոս»,
«Բ Մակ.», «Բ օր.»), and reports every colon-separated part that holds a chapter and verse
but is not a citation, so that nothing is dropped silently. There is none. One comma
printed for an abbreviation's period is repaired and reported: 2020-08-04 «Յովն, 4.2»
(Jonah 4.2), seen on the page image. Every day of 2020 parses, every printed day number
and weekday is the date's, and the tone agrees with the engine's on all 366 days. The
text it extracts is the earlier extraction's, line for line.

The classes the register's own citations need, with their evidence, are reviewed by hand in
[`tonatsank-classes.tsv`](tonatsank-classes.tsv) (14 rows, in `oratsoyts-classes.tsv`'s
columns), which the drafter reads before `oratsoyts-classes.tsv`. The register's `service`
column names every office that reads the engine's reading («morning midday evening» on
Eastertide's Luke 24.13-35, 2020-04-14). `--write` and `--check` refuse a text with a parse
fault: an unread part, a garbled book, a day out of sequence, or a repair not listed.

`tests/test_tonatsank.py` checks the layout on synthetic pages, the comparisons, and the
committed register against the engine (every row's engine citation still served, in its
offices; every hand-made class used where it says); with `TONATSANK_SOURCE` and
`ORATSOYTS_E20` set to the maintainer's copies it redrafts the register byte for byte.

## 3. Results

| | Days | Citations |
|---|---:|---:|
| The year | 366 | |
| List citations | 362 | 1,274 |
| List none (February 3–6) | 4 | |

**Against the engine** (all its readings, as `oratsoyts.md` §2 counts a calendar):

| Exact | Within the engine's | Other order | Disagree |
|---:|---:|---:|---:|
| 263 | 48 | 8 | 43 |

Against the engine's Midday group alone, 270 days are exact, 4 within and 88 differ; 36 of
the 88 are exact against the whole day, the Holy Week and Fifty Days lists of section 1.

**Against the Etchmiadzin 2020 Օրացոյց**, which prints readings on 121 days (52 Saturdays,
52 Sundays and 17 other days):

| The Օրացոյց prints the day | Same list, same order | Otherwise |
|---:|---:|---:|
| 121 | 121 | 0 |

The two are one text wherever both print: the Տօնացանկ shares even the Օրացոյց's slip
(02-09 «Յովհ. 6.22-32», for 6.22-38), its yearly span (07-05 Romans 8.31-10.4) and its
reading of December 9, a Wednesday, the Conception's four alone (`oratsoyts-errata.md`,
Etchmiadzin 2020). On the other **241 days**, every Monday to Friday the Օրացոյց leaves
without readings (45 Mondays, 47 Tuesdays, 50 Wednesdays, 49 Thursdays, 50 Fridays), the
Տօնացանկ is the only Etchmiadzin witness. The fast marks agree too: run on both texts, the
see's fast detector (`dev/oratsoyts_serve.py`'s `fast_mark`) gives the same mark on 365
days, and on February 2 it reads the note on the Catechumens' fast (section 1) as a mark;
the day's heading has none.

**Citations by class**, as `oratsoyts-cross-edition.md` classes an Օրացոյց's (43 days show
a class):

| Class | Citations | Distinct | Of them, on days the Օրացոյց is silent |
|---|---:|---:|---:|
| served by the engine as listed | 1,227 | | |
| `numbering` | 26 | 20 | 21 |
| `practice` | 16 | 15 | 12 |
| `tonatsooyts-misprint` | 3 | 3 | 2 |
| `oratsoyts-misprint` (a slip of the list) | 2 | 2 | 1 |

No difference is shown to be the engine's error by the print, and none changes what the
default serves. Every one is
settled by the print for the engine, follows a recorded decision, or is the Տօնացանկ's own
reading.

## 4. The differences

Lines `pNNN.NNN` are the Տօնացոյց's (grabar-ocr's line ids). "The 1967 Ճաշոց" is the
Jerusalem Ճաշոց, by its machine draft's PDF line ids ([`chashots.md`](chashots.md)); the
Տօնացանկ follows the Vagharshapat Ճաշոց of 1872, which we do not hold, so the 1967
edition is a witness to the Ճաշոց's tradition, not to the list's own source.

### 4.1 Another numbering (20 distinct, 26 citations)

The same words as the engine's reading, under another number. Fourteen print the
Տօնացոյց's number where the engine serves the 1895 base, as the Օրացոյցներ do
(`oratsoyts.md` §3): Isaiah 48.17-21 (01-28), Lamentations 3.22-56 (six saints' days),
Isaiah 41.1-3 (02-08), Song of Solomon 1.1-2.3 (04-05), Luke 4.31-41 (04-20), Luke
8.22-56 (05-01), Isaiah 61.6-9 (07-02), Romans 16.17-27 (07-17), 1 Samuel 6.18-7.2 (07-18),
Numbers 20.23-30 (07-30), Haggai 2.7-10 (08-04), Hosea 14.6-9 (08-06), Isaiah 61.9 (09-08)
and Isaiah 28.16-19 (12-28). Besides them:

- **Obadiah 1.20-21** (08-04, the Twelve Prophets): the print's number; the 1895 base is
  1:21 (`oratsoyts-classes.tsv`).

- **Malachi 4.4-6** (01-14, the Birth of the Forerunner): Nor Ejmiatsin's numbering of the
  print's Malachi 4.5-7, whose words are the 1895's 4:5-6 then 4:4 (`print-alignment.tsv`,
  p460.066-067). The 1967 Ճաշոց heads 4.5 (PDF p43.066-067); Etchmiadzin 2023 prints 4.5-6.
- **The Song of Songs' Armenian addition** cited by its place after 8:14: «Երգ. 8.14» on the
  Assumption's fourth and seventh days (08-19, 08-22), and «8.14-24» on 11-23, as the
  calendars cite it (`oratsoyts.md` §5.6). On the virgins' days 06-16 and 10-06 «Երգ. 8.14»
  is the first range of the engine's reading (8.14 with the addition as chapter 9) and
  counts as served.
- **Genesis 4.1-50.26 and 1 Samuel 15.34-16.13** (07-30, the Holy Forefathers): the print's
  own citations, «Դ. 1 … Ծ. 26» (p518.008-009) and «ԺԵ. 34 … ԺԶ. 13» (p518.016-017), for the
  excerpts the engine serves one by one under IR-21: ten from Genesis, and 1 Samuel 15.34-35
  and 25.1 (the 1 Samuel class decided 2026-12-30, #180).

### 4.2 The Տօնացանկ's own spans (`practice`, 15 distinct)

Already classed for the Օրացոյցներ, four of them Etchmiadzin's every year: Isaiah 1.2-15
(06-21) and Job 38.2-39.35 (03-17), at the incipit after the heading verse; Isaiah 22.20-24
(06-11) and Isaiah 22.15-24 (11-01); Romans 8.31-10.4 (07-05); Luke 8.49-56 (11-08). Luke
8.49-56 is served as Luke 8.49-57 (the maintainer, 2026-12-30): the same passage to
the chapter's end, whose number the compiler perhaps took from another Bible's numbering.

New, all on days the Օրացոյց is silent:

| Day | Listed | The engine (the print) | What it is |
|---|---|---|---|
| 05-19 | 1 John 3.11-20 | 3.10-20 (p494.056-057) | begins at the first whole verse; the print's words begin inside 3:10, and so do the 1967 Ճաշոց's, which heads 3.10 (PDF p417.017-018) |
| 07-06, 12-10 | Proverbs 1.2-9 | 1.1-9 (p512.005-006, p546.061-062) | begins at the incipit's words, 1:2's; the 1967 Ճաշոց heads 1.1, the engine's number, and its words, like the print's, begin at 1:2 (PDF p182.055-056, p773.083-084). The engine keeps the print's number with its heading verse (decided 2026-12-11), as for Isaiah 1.2-15 |
| 09-16 | Zephaniah 3.14-17 | 3.14-18 (p534.011-012) | ends at the last whole verse; the print's words and the 1967 Ճաշոց (PDF p671.057-074) end inside 3:18 |
| 11-03 | Nahum 2.2-6 | 2.1-7 (p541.003-004) | the whole verses of the print's span, which begins inside 2:1 and ends inside 2:7; the 1967 Ճաշոց heads 2.2, and its words, like the print's, end inside 2:7 (PDF p726.063-085) |
| 12-10 | Nahum 2.1-6 | 2.1-7 (p546.063-064) | ends at 2:6 as above, begins at the print's number; the 1967 Ճաշոց heads 2.2, and its words end inside 2:7 (PDF p774.019-042) |
| 11-19 | Colossians 3.16-4.4 | 3.15-4.4 (p543.077-078) | the print begins with 3:15's last clause, and so does the 1967 Ճաշոց, which heads 3.16 (PDF p749.063-065). Etchmiadzin 2024 prints 3.15-4.4 on 11-21 |
| 05-25, 10-02 | Mark 11.12-25, Mark 11.15-25 | 11.12-26, 11.15-26 (p499.022-023, p536.059-060) | end at 11:25; the 1967 Ճաշոց's words end with 11:25 in both (PDF p449.053-p450.010, p689.026-065). 11:25 and 11:26 end in the same words as the print's explicit «վ. 26. զյանցանս ձեր», and Nor Ejmiatsin has no 11:26. On 05-25 the reading is the evening's (the Fifty Days' list, section 1) |
| 12-03 | Proverbs 21.15-24 | 21.15-25 (p545.046-047) | the January canon's span (01-18, where the day lists the same four readings); here the print and the 1967 Ճաշոց (PDF p764.072-p765.009) read to 21:25 |

2 Timothy 2.3-14 (10-26), a span the print does not read on the day, is read as the
list's slip (4.4, question 3).

The first six rows apply a convention the calendars already show (Nahum 2.2-7 in Antelias
2026, Job 38.2 and Isaiah 1.2 in every edition): a span is cut to the whole verses the
print's words cover. The Տօնացանկ applies it at both ends.

### 4.3 A question of the print, settled (0)

**Isaiah 7.10-8.10** (03-24, the Tuesday of Lent's fifth week) now agrees. The print reads
«Մարգարէ Եսայ. Ը. 5. Եւ յաւել տէր. վ. 10. տէր աստուած է» (p469.091-092), and 3.0.0 served
Isaiah 8.5-10, its number. But the incipit is 7:10's words, not 8:5's: in the 1895 7:10
opens «Եւ յաւել Տէր խօսել ընդ Աքազու», 8:5 «Եւ յաւել եւս խօսել ընդ իս Տէր». The 1967
Ճաշոց heads the day's reading 7.10, and its words run to 8:10 (PDF p143.025-p144.036, under the Tuesday's heading and the same Midday Մեսեդի as the print), sacredtradition.am
served 7.10-8.10, and the Տօնացանկ lists 7.10-8.10. The maintainer decided on 2026-12-30
that «Ը. 5» is the print's misprint for «Է. 10» ([`tonatsooyts-errata.md`](tonatsooyts-errata.md)
§1; ST-23 in [`sacredtradition-discrepancies.md`](sacredtradition-discrepancies.md), now
kept), so the default serves 7.10-8.10 and the list's citation is served as listed.
Antelias 2020–2025 and Constantinople 2021, which print 8.5-10, copy the misprint.

### 4.4 Misprints

- **The Տօնացոյց's, copied** (`tonatsooyts-misprint`), each corrected by the engine: 1
  Corinthians 12.5-11 (10-10, the print's «ԺԲ. 5»), Mark 10.28-33 (09-25, «վ. 33») and
  Hebrews 7.20-8.13 (12-30, «Է. 20»), all in [`tonatsooyts-errata.md`](tonatsooyts-errata.md)
  §1.
- **The list's own**: John 6.22-32 for 6.22-38 (02-09), shared with the Օրացոյց; the
  comma of 08-04 (section 2), read as meant; and **2 Timothy 2.3-14 for 2.3-10** (10-26,
  p38), `oratsoyts-misprint` in `tonatsank-classes.tsv`: the print (p540.004-005) and the
  1967 Ճաշոց (PDF p718.008-028) end at 2:10 here, and 2.3-14 is the print's span on
  another day (p460.027-028, January 24 in 2020), so the list perhaps copied the wrong
  day's number. Served as 2.3-10, with the `calendar-misprint` correction in 2020
  (question 3, decided 2026-12-30).

### 4.5 Days within the engine's readings that bear on the see

The 48 days the Տօնացանկ lists within the engine's readings are mostly the whole-day
difference of section 1 (feasts and Sundays whose vigil, morning or evening readings it
does not list). Four days leave out Midday readings the engine serves, two of them on days
the Օրացոյց lists the same:

- **01-21**, Cyricus and Julitta with Gordius: the first canon's five readings, without
  Gordius's four, which IR-24 adds. Antelias 2021, 2023 and 2025 read the first canon alone
  too (`oratsoyts.md` §2).
- **06-16**, the virgins Nune and Mane: the Song of Songs' addition, Isaiah 27.11-13, 1 Peter
  5.8-11 and John 12.24-26, without Song of Solomon 3.1-4, which the engine keeps beside the
  addition (`oratsoyts.md` decision 7, IR-33). No calendar prints 3.1-4 on the day.
- **09-08**, a Tuesday of the Holy Cross fast: the Birth of the Virgin's four (the engine's
  morning readings), without the day's pair, 2 Corinthians 8.16-24 and Mark 8.10-21, which
  the engine reads at Midday on the canon's rubric (p527.084-086; `oratsoyts.md` decision 10).
  The Օրացոյց lists the same four and quotes the rubric; the Տօնացանկ gives no rubric.
- **12-09**, a Wednesday: the Conception's four alone, without 2 Thessalonians 2.1-16 and
  Luke 14.25-27, as the Օրացոյց (`oratsoyts.md` §9.4).

## 5. How it supports the see design

- **One text.** On the 121 days both print, the Տօնացանկ and the 2020 Օրացոյց give the same
  list in the same order, slip included. For `see=etchmiadzin` in 2020 there is nothing to
  choose between them: the Տօնացանկ extends the Օրացոյց to the weekdays and contradicts it
  nowhere.
- **The weekdays.** Served by the see code as it reads the Օրացոյց (section 6), 226 of the
  241 days it alone covers serve the default's readings and 12 change them: 9 by its own
  spans (4.2), 05-19 by its own span in a whole-day list's Midday part, and 2 by a drop
  (4.5). On 3 days a misprint is read as meant: 2 copy a Տօնացոյց misprint the engine
  already corrects (09-25, 12-30), and 10-26 is the list's own slip (4.4). Its 29 Fifty
  Days lists are whole days; 05-25's own span is in the evening, which stays the print's.
- **The conventions hold.** The weekday spans are the ones the Օրացոյցներ print on Liturgy
  days: the whole verses of the print's span, the incipit after the heading verse, the
  print's own number against the 1895 base. Etchmiadzin's yearly spans (Isaiah 22.20-24,
  Luke 8.49-56, Romans 8.31-10.4) recur. Of the 47 classed citations, 19 are the print's
  number against the base (no row needed), 13 are classed by rows of `oratsoyts-classes.tsv`,
  and 15 by the 14 rows of `tonatsank-classes.tsv`.
- **Fast marks.** The Տօնացանկ changes no fast mark: its marks are the Օրացոյց's, which
  the see code already serves.

## 6. What is served

Since 3.1.0 the see code (`armenian_lectionary/sees.py`, the engine's `see`,
`dev/oratsoyts_serve.py`) serves the Տօնացանկ's days as it serves the Օրացոյց's, since on
the 121 days both print the two are one text (section 3):

- only the Liturgy block of a day is read, cut at «Կարգ …» and «Յերեկոյին»; on the 241
  days only the Տօնացանկ covers it prints neither (section 1), so each day's list is one
  block (the drafter refuses a «Կարգ» on a day it would draft);
- the block governs the `midday` group (design §3), in the see's order (decision 10), and
  makes no Midday on a day the default has none;
- a list that is the default's offices' readings in office order is read as the whole day
  (`engine._see_whole_day`): only its Midday part governs, and the morning and evening stay
  the print's, with no repeat and no move (the maintainer, 2026-12-30);
- in any other list, a reading the default reads at a later office moves to Midday and
  leaves that office, and one it reads at an earlier office stays there and is read again
  at Midday (decision 10);
- a Midday reading the list leaves out is dropped, but only where the day clearly cites its
  readings without it; nothing is dropped beside an uncited rubric (the drop rule, decisions
  3 and 11).

**How it is built** (the five needs this section listed before the build):

1. **An edition per code, and two sources for one year.** The Տօնացանկ is its own edition,
   `etchmiadzin-2020-tonatsank` (register code `T20`, line prefix `T2020`, its SHA-256,
   its 362 printed days and its pages), a **supplement** of `etchmiadzin-2020` (`of`), in
   no year type. `SeeCalendars.read` takes a date's readings from it where the Օրացոյց
   prints none and it lists some (`fills: silent`), with the Օրացոյց's fast marks; its
   `Basis` entry names the Տօնացանկ's edition and page, and its `Note` the Տօնացանկ. The
   Օրացոյց's own rows, SHA-256, printed days and pages are unchanged, and no response
   without `see`, nor any other edition's, changes.
2. **05-25.** As a whole day, its Mark 11.12-25 is recorded with its class and not served:
   the calendar entry lists it in `unserved`, and the evening keeps the print's 11.12-26.
3. **The Holy Forefathers (07-30).** A calendar citation that is the print's own outer
   bounds of a set of excerpts stands for all of them (`oratsoyts_serve.excerpts`: a line
   whose printed citation it is, whose `print-serve.tsv` rows are all the rule `excerpt`,
   and which the day reads as several readings; a line read as several readings for
   another reason does not count). So Genesis 4.1-50.26 stands for the ten Genesis
   excerpts and 1 Samuel 15.34-16.13 for both 1 Samuel readings, 15.34-35 and 25.1 (IR-21),
   and 07-30 drops nothing. The rule is the resolver's, for every edition; no Օրացոյց row
   changes.
4. **The drafter** reads the list with `dev/tonatsank.py` (`python dev/oratsoyts_serve.py
   --draft DIR --tonatsank T20`, or `$TONATSANK_SOURCE`), its classes from
   `tonatsank-classes.tsv`, then `oratsoyts-classes.tsv`, and skips a day whose default has
   no Midday (04-06, 04-08), where the engine makes none, once it has checked the list is
   the day's readings as read (else it stops). It writes no fast row for it.
5. **Projection**: in the years projected from 2020 (Easter April 12, leap: 1936, 2172,
   2240, 2308, 2392 and 2476), the Տօնացանկ serves the same days (`projects`), with no
   misprint correction.

**Counts** (`python dev/oratsoyts_serve.py --counts`, its `supplements`; the rows are the
register's `T20` rows):

| Days | Rows | What the see serves |
|---:|---:|---|
| 198 | 0 | the default: the list is the default's Midday (195); the print's excerpts by their outer bounds (07-30, item 3); no Midday (04-06, 04-08, item 4) |
| 28 | 168 | the default, from a whole day's list whose Midday part is the default's (the Fifty Days' weekdays 04-20 to 05-29 but 05-19). One of them, 05-25, lists its own Mark 11.12-25 for the evening's 11.12-26: the span is unserved (item 2) |
| 3 | 8 | the default, a misprint read as meant: 09-25 and 12-30 copy a Տօնացոյց misprint the engine already corrects; 10-26's 2 Timothy 2.3-14 is the list's slip for 2.3-10 (4.4), with the `calendar-misprint` correction in 2020 |
| 12 | 43 | other readings: the table below, and 05-19 (1 John 3.11-20 for 3.10-20 in a whole day's Midday part; 6 rows) |

That is 43 days and 219 rows, and 5 clear drops (01-21's four and 06-16's one). No reading
moves between offices and no fast mark changes. Over the held and projected years
(2020 and six others) the Տօնացանկ's days are 1,687: 84 change readings, 21 are misprint
days, 35 readings drop, 203 are whole days, and 7 spans are unserved.

| Day | Page | What changes | Class |
|---|---:|---|---|
| 01-21 | 8 | drops Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5, Luke 21.12-19 | (drop) |
| 03-17 | 14 | Job 38.2-39.35 for 38.1-39.35 | `practice` |
| 06-11 | 24 | Isaiah 22.20-24 for 22.20-25 | `practice` |
| 06-16 | 25 | drops Song of Solomon 3.1-4 | (drop) |
| 07-06 | 27 | Proverbs 1.2-9 for 1.1-9 | `practice` |
| 09-16 | 34 | Zephaniah 3.14-17 for 3.14-18 | `practice` |
| 10-02 | 36 | Mark 11.15-25 for 11.15-26 | `practice` |
| 11-03 | 40 | Nahum 2.2-6 for 2.1-7 | `practice` |
| 11-19 | 42 | Colossians 3.16-4.4 for 3.15-4.4 | `practice` |
| 12-03 | 44 | Proverbs 21.15-24 for 21.15-25 | `practice` |
| 12-10 | 45 | Proverbs 1.2-9 for 1.1-9; Nahum 2.1-6 for 2.1-7 | `practice` |

The nine spans new to the see (Job 38.2-39.35, 1 John 3.11-20, Proverbs
1.2-9, Zephaniah 3.14-17, Mark 11.12-25, Mark 11.15-25, Nahum 2.2-6, Nahum 2.1-6,
Colossians 3.16-4.4) have alignment rows in `print-alignment.tsv`, mapped by their numbers
and `confirmed` (design §9, As built, item 12).

**Not built: every list across the offices.** Reading every list as the day's readings
across the offices, and not only the lists that print the day's offices in order, would
reopen design §3 (an Օրացոյց governs the Midday group only) and decision 10 for the
Օրացոյց as well. It changes nothing on the Տօնացանկ's days beyond what the whole-day
reading does.

## 7. The questions, decided

The maintainer decided every question on 2026-12-30, questions 2, 3, 5 and 6 as built
(question 4 for the default, ST-23). Each built answer is one value, so a later change is a
flip, then `python dev/oratsoyts_serve.py --draft DIR --tonatsank T20` and
`python dev/oratsoyts_serve.py`:

1. **The Holy Week and Fifty Days lists** (decided, 2026-12-30). A list that is the
   default's offices' readings in office order is read as the whole day: only its Midday part
   governs, for the Օրացոյց and the Տօնացանկ alike (`engine._see_whole_day`).
2. **Which source wins where both list a day?** (decided, 2026-12-30: as built). In 2020
   the two never differ. *Built:* keep the Օրացոյց's rows on its 121 days and take the Տօնացանկ
   on the 241 others only (`SUPPLEMENTS["T20"]["fills"]` `"silent"`). *Served effect:*
   none today, since the lists agree. The other value, `"all"`, would read the Տօնացանկ on
   every day it lists; the drafter would first need its rites cut on Great Thursday and
   Great Friday, and refuses until then.
3. **2 Timothy 2.3-14 on 10-26**: the Տօնացանկ's reading, or a slip for 2.3-10?
   (decided, 2026-12-30: as built). The print and the 1967 Ճաշոց end at 2:10, and 2.3-14
   is the print's span on another day. No 1872 Ճաշոց is to hand: the Companion's Ճաշոց is
   the 1967 edition (its p718 is our p718.008, 2 Timothy 2.3). *Built:* classed
   `oratsoyts-misprint` (served 2.3-10). *Served effect:* 10-26 reads the default's 2 Timothy
   2.3-10, with `correction` `{how: "calendar-misprint", as_printed: "2 Timothy 2.3-14",
   lines: ["T2020:p38"]}` in 2020 (none in projected years) and `classes`
   `["oratsoyts-misprint"]`. To flip: its class in `tonatsank-classes.tsv` back to
   `practice`, then `python dev/tonatsank.py … --write`; 10-26 would then serve 2.3-14 (and
   its 6 projected days).
4. **Isaiah 7.10-8.10 on Lent's fifth Tuesday** (4.3; decided, 2026-12-30): «Ը. 5» is a
   misprint for «Է. 10» (`tonatsooyts-errata.md` §1), so the default serves 7.10-8.10 and
   the list agrees.
5. **The drops** (01-21, Gordius's four under IR-24; 06-16, Song of Solomon 3.1-4 by
   decision 7, IR-33) (decided, 2026-12-30: keep both, deliberate omissions). The drop
   rule applies them without review (decision 3). The check behind the decision:
   - *Not a question of scope.* The default reads all five at Midday on every day they
     fall (2013-2027), the Liturgy the lists give; Gordius's canon is a Midday of its own
     in the print (p461.084-093), and the Ճաշոց and sacredtradition.am read 3.1-4 at the
     Liturgy.
   - *Every list that has the day leaves them out.* The Տօնացանկ reads Cyricus's five on
     01-21 (p.8) and the print's «Երգ. 8.14» with its three on 06-16 (p.25). Antelias
     2020-2026 gives hymns for the other offices but readings only at «Ճշ. ընթ.»: on a
     Gordius day Cyricus's or Vahan's set, or their books with Gordius's Gospel (2020,
     2022, 2024), never his whole set; on Nune and Mane «Երգ 8.14-24» (8.14-9.6 in 2026)
     with no 3.1-4, all seven years. Constantinople 2021 the same, with a note that points
     to the Ճաշոց.
   - *One set per joined day is the calendars' practice.* No calendar to hand lists two
     whole sets at a joined day's Liturgy (`oratsoyts.md` §5.1, §8.6, §9.5): Etchmiadzin
     reads one canon's set on every joined day it cites, as on the IR-10 and IR-23 days
     (2016, 2013).
   - *Caveat.* The Etchmiadzin Օրացոյց prints no readings on these weekdays in any year,
     so its support is that one-set-per-joined-day practice, not the same day.
   07-30's are not drops the list means (section 6, item 3). *Served effect:* 01-21 drops
   Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5 and Luke 21.12-19; 06-16 drops Song
   of Solomon 3.1-4 (in `omitted`; 7 days each with the projected years). To flip one: add
   its MM-DD to `skip` (the default is served).
6. **Editions and projection**: an edition per code, merged per day with the Օրացոյց's for
   2020 (section 6), and projection with Etchmiadzin 2020 to the year type's other years.
   (decided, 2026-12-30: project.) *Built:* projected, as decision 4 projects a held edition. *Served
   effect:* 1,446 days of 1936, 2172, 2240, 2308, 2392 and 2476 read the Տօնացանկ (72 of
   them change readings). To flip: `SUPPLEMENTS["T20"]["projects"]` `False`; those days
   are then the Օրացոյց's silent days, the default.
7. **Record only**: the 1967 Ճաշոց ends both Mark 11 readings at 11:25 (4.2). The print's
   «վ. 26» stands, and nothing is asked here; it is noted for the print pass.

Licensed CC BY-NC 4.0, like the rest of `docs/verification/`; see [`LICENSE`](LICENSE).
