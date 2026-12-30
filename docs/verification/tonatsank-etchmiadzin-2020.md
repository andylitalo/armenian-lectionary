# Verification: the Etchmiadzin 2020 Տօնացանկ

Etchmiadzin's Օրացոյց prints readings on Liturgy days only, so it says nothing about most
weekdays ([`oratsoyts.md`](oratsoyts.md) §7). The Mother See also published, for 2020, a
list of every day's readings, weekdays included. It was compared on 2026-12-29 with the
engine's response for each day of 2020 and with the Etchmiadzin 2020 Օրացոյց, with the
classes and conventions of `oratsoyts.md` and [`oratsoyts-classes.tsv`](oratsoyts-classes.tsv).
It is the source named in [`traditions-design.md`](../sources/traditions-design.md) §6
("frgarabed/calendar") and decision 16: its weekday readings are taken in as citations once
checked, without redistributing it. This file is that check. Nothing here is served yet
(section 6).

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

The list is the Ճաշոց's for the day, not the Liturgy's alone. In Holy Week and the Fifty
Days it lists the morning and evening Gospels as well, in the engine's order of the offices
(Easter+8, 2020-04-20: Luke 4.31-41, then Acts 6.8-7.29, James 3.13-4.6, John 1.18-28, then
Matthew 4.12-25 and Mark 1.14-20); on Great Monday it lists the morning's Gospel and the
evening's four, as the engine serves them, the day having no Midday. Elsewhere, the Nativity
octave included, it lists what an Օրացոյց lists, the Liturgy's readings.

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
text it extracts is the earlier extraction's, line for line. A citation's class is the
register's own (section 4) or, where it names no edition, `oratsoyts-classes.tsv`'s.

`tests/test_tonatsank.py` checks the layout on synthetic pages, the comparisons, and the
committed register against the engine (every row's engine citation still served, in its
office); with `TONATSANK_SOURCE` and `ORATSOYTS_E20` set to the maintainer's copies it
redrafts the register byte for byte.

## 3. Results

| | Days | Citations |
|---|---:|---:|
| The year | 366 | |
| List citations | 362 | 1,274 |
| List none (February 3–6) | 4 | |

**Against the engine** (all its readings, as `oratsoyts.md` §2 counts a calendar):

| Exact | Within the engine's | Other order | Disagree |
|---:|---:|---:|---:|
| 262 | 48 | 8 | 44 |

Against the engine's Midday group alone, 269 days are exact, 4 within and 89 differ; 36 of
the 89 are exact against the whole day, the Holy Week and Fifty Days lists of section 1.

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
Տօնացանկ is the only Etchmiadzin witness. The fast marks agree too: run on both texts, PR
#175's fast detector (`fast_mark`) gives the same mark on 365 days, and on February 2 it
reads the note on the Catechumens' fast (section 1) as a mark; the day's heading has none.

**Citations by class**, as `oratsoyts-cross-edition.md` classes an Օրացոյց's (44 days show
a class):

| Class | Citations | Distinct | Of them, on days the Օրացոյց is silent |
|---|---:|---:|---:|
| served by the engine as listed | 1,226 | | |
| `numbering` | 25 | 19 | 20 |
| `practice` | 17 | 16 | 13 |
| `question` | 1 | 1 | 1 |
| `tonatsooyts-misprint` | 4 | 4 | 3 |
| `oratsoyts-misprint` (a slip of the list) | 1 | 1 | 0 |

No difference is shown to be the engine's error by the print, and none changes what is
served. One, Isaiah 7.10-8.10, reopens a question of the print itself (4.3); every other is
settled by the print for the engine, follows a recorded decision, or is the Տօնացանկ's own
reading.

## 4. The differences

Lines `pNNN.NNN` are the Տօնացոյց's (grabar-ocr's line ids). "The 1967 Ճաշոց" is the
Jerusalem Ճաշոց, by its machine draft's PDF line ids ([`chashots.md`](chashots.md)); the
Տօնացանկ follows the Vagharshapat Ճաշոց of 1872, which we do not hold, so the 1967
edition is a witness to the Ճաշոց's tradition, not to the list's own source.

### 4.1 Another numbering (19 distinct, 25 citations)

The same words as the engine's reading, under another number. Fourteen print the
Տօնացոյց's number where the engine serves the 1895 base, as the Օրացոյցներ do
(`oratsoyts.md` §3): Isaiah 48.17-21 (01-28), Lamentations 3.22-56 (six saints' days),
Isaiah 41.1-3 (02-08, 07-06), Song of Solomon 1.1-2.3 (04-05), Luke 4.31-41 (04-20), Luke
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
- **Genesis 4.1-50.26** (07-30, the Holy Forefathers): the print's outer bounds, «Դ. 1
  … Ծ. 26» (p518.008-009), which the engine serves as the Ճաշոց's twelve excerpts (IR-21).

### 4.2 The Տօնացանկ's own spans (`practice`, 16 distinct)

Already classed for the Օրացոյցներ, four of them Etchmiadzin's every year: Isaiah 1.2-15
(06-21) and Job 38.2-39.35 (03-17), at the incipit after the heading verse; Isaiah 22.20-24
(06-11) and Isaiah 22.15-24 (11-01); Romans 8.31-10.4 (07-05); Luke 8.49-56 (11-08).

New, all on days the Օրացոյց is silent:

| Day | Listed | The engine (the print) | What it is |
|---|---|---|---|
| 05-19 | 1 John 3.11-20 | 3.10-20 (p494.056-057) | begins at the first whole verse; the print's words begin inside 3:10; the 1967 Ճաշոց heads 3.10 (PDF p417.018) |
| 07-06, 12-10 | Proverbs 1.2-9 | 1.1-9 (p512.005-006, p546.061-062) | begins at the incipit's words, as the 1967 Ճաշոց reads (PDF p182.055); the engine keeps the print's number with its heading verse (decided 2026-12-11), as for Isaiah 1.2-15 |
| 09-16 | Zephaniah 3.14-17 | 3.14-18 (p534.011-012) | ends at the last whole verse; the print's words and the 1967 Ճաշոց (PDF p671.057-074) end inside 3:18 |
| 11-03 | Nahum 2.2-6 | 2.1-7 (p541.003-004) | the whole verses of the print's span, which begins inside 2:1 and ends inside 2:7; the 1967 Ճաշոց reads 2.2-6 (PDF p726.063-085) |
| 12-10 | Nahum 2.1-6 | 2.1-7 (p546.063-064) | ends at 2:6 as above, begins at the print's number; the 1967 Ճաշոց heads 2.2 (PDF p774.019-042) |
| 11-19 | Colossians 3.16-4.4 | 3.15-4.4 (p543.077-078) | the print begins with 3:15's last clause; the 1967 Ճաշոց reads 3.16-4.4 (PDF p749.064). Etchmiadzin 2024 prints 3.15-4.4 on 11-21 |
| 05-25, 10-02 | Mark 11.12-25, Mark 11.15-25 | 11.12-26, 11.15-26 (p499.022-023, p536.059-060) | end at 11:25, as the 1967 Ճաշոց reads both (PDF p449.053-p450.010, p689.026-065). 11:25 and 11:26 end in the same words as the print's explicit «վ. 26. զյանցանս ձեր», and Nor Ejmiatsin has no 11:26. On 05-25 the reading is the evening's (the Fifty Days' list, section 1) |
| 12-03 | Proverbs 21.15-24 | 21.15-25 (p545.046-047) | the January canon's span (01-18, where the day lists the same four readings); here the print and the 1967 Ճաշոց (PDF p764.072-p765.009) read to 21:25 |
| 10-26 | 2 Timothy 2.3-14 | 2.3-10 (p540.004-005) | a span the print and the 1967 Ճաշոց (PDF p718.008-028) do not read here: both end at 2:10. 2.3-14 is the print's span on another day (p460.027-028, January 24 in 2020). Perhaps a slip; question 3 |

The first six rows apply a convention the calendars already show (Nahum 2.2-7 in Antelias
2026, Job 38.2 and Isaiah 1.2 in every edition): a span is cut to the whole verses the
print's words cover. The Տօնացանկ applies it at both ends.

### 4.3 A question of the print (1)

**Isaiah 7.10-8.10** (03-24, the Tuesday of Lent's fifth week). The print reads «Մարգարէ
Եսայ. Ը. 5. Եւ յաւել տէր. վ. 10. տէր աստուած է» (p469.091-092), and 3.0.0 serves Isaiah
8.5-10, its number (ST-23 in [`sacredtradition-discrepancies.md`](sacredtradition-discrepancies.md),
the maintainer, 2026-12-19). But the incipit is 7:10's words, not 8:5's: in the 1895 7:10
opens «Եւ յաւել Տէր խօսել ընդ Աքազու», 8:5 «Եւ յաւել եւս խօսել ընդ իս Տէր». The 1967
Ճաշոց heads the day's reading at chapter 7, verse 10, and reads it to 8:10 (PDF
p143.025-p144.036, under the Tuesday's heading and the same Midday Մեսեդի as the print), sacredtradition.am
served 7.10-8.10, and the Տօնացանկ lists 7.10-8.10. Antelias 2020–2025 and Constantinople
2021 print 8.5-10; Antelias 2026's «Ես 7.10։ 8.10», classed as a broken citation for 8.5-10,
may be 7.10-8.10. So «Ը. 5» may be the print's misprint for «Է. 10»; the explicit fits
either reading. Classed `question` (the print does not settle it), and open question 4.

### 4.4 Misprints (5)

- **The Տօնացոյց's, copied** (`tonatsooyts-misprint`), each corrected by the engine: 1
  Corinthians 12.5-11 (10-10, the print's «ԺԲ. 5»), 1 Samuel 15.34-16.13 (07-30, «ԺԶ. 13»),
  Mark 10.28-33 (09-25, «վ. 33») and Hebrews 7.20-8.13 (12-30, «Է. 20»), all in
  [`tonatsooyts-errata.md`](tonatsooyts-errata.md) §1.
- **The list's own**: John 6.22-32 for 6.22-38 (02-09), shared with the Օրացոյց; and the
  comma of 08-04 (section 2), read as meant.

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
  addition (`oratsoyts.md` decision 7). No calendar prints 3.1-4 on the day.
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
- **The weekdays.** Of the 241 days only it covers, 223 change nothing the default serves,
  read as the day's readings (section 1), and 18 do: 13 by its own spans or the question
  (4.2, 4.3), 3 by a Տօնացոյց misprint it copies (served as meant, decision 9, so only the
  `calendar-misprint` correction changes) and 2 by a clear drop (4.5: 01-21, 06-16). One
  of the misprint days, the Holy Forefathers' (07-30), also cites Genesis by the print's
  outer bounds, which stand for the excerpts the engine serves.
- **The conventions hold.** The weekday spans are the ones the Օրացոյցներ print on Liturgy
  days: the whole verses of the print's span, the incipit after the heading verse, the
  print's own number against the 1895 base. Etchmiadzin's yearly spans (Isaiah 22.20-24,
  Luke 8.49-56, Romans 8.31-10.4) recur. Of the 48 classed citations, 19 are the print's
  number against the base (no row needed), 15 are classed by rows of `oratsoyts-classes.tsv`,
  and 14 by the register's own classes (13 distinct).
- **Fast marks.** The Տօնացանկ changes no fast mark: its marks are the Օրացոյց's, which
  #175 already serves.

## 6. What the follow-up would add (after #175 merges)

Nothing is wired into the served API here. The follow-up, on #175's `oratsoyts-serve.tsv`:

1. **An edition entry** for the Տօնացանկ with its own code (proposed `T20`; #175's register
   reads a code as see letter plus two-digit year, so `T` would be registered for
   Etchmiadzin): `edition` `sha256:1c51b286…c1c9`,
   `printed` the 241 dates of section 3 (the days the Օրացոյց is silent), and `pages`.
2. **Reading rows on 18 days** (65 rows, every citation of each day in the list's order, as
   #175 writes a changed day); the other 223 days need none:

   | Day | Page | What changes | Class |
   |---|---:|---|---|
   | 01-21 | 8 | drops Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5, Luke 21.12-19 | (drop) |
   | 03-17 | 14 | Job 38.2-39.35 for 38.1-39.35 | `practice` |
   | 03-24 | 14 | Isaiah 7.10-8.10 for 8.5-10 | `question` |
   | 05-19 | 22 | 1 John 3.11-20 for 3.10-20 | `practice` |
   | 05-25 | 22 | Mark 11.12-25 for 11.12-26 (the evening's) | `practice` |
   | 06-11 | 24 | Isaiah 22.20-24 for 22.20-25 | `practice` |
   | 06-16 | 25 | drops Song of Solomon 3.1-4 | (drop) |
   | 07-06 | 27 | Proverbs 1.2-9 for 1.1-9 | `practice` |
   | 07-30 | 29 | 1 Samuel 15.34-16.13, served as meant | `tonatsooyts-misprint` |
   | 09-16 | 34 | Zephaniah 3.14-17 for 3.14-18 | `practice` |
   | 09-25 | 35 | Mark 10.28-33, served as meant | `tonatsooyts-misprint` |
   | 10-02 | 36 | Mark 11.15-25 for 11.15-26 | `practice` |
   | 10-26 | 38 | 2 Timothy 2.3-14 for 2.3-10 | `practice` (question 3) |
   | 11-03 | 40 | Nahum 2.2-6 for 2.1-7 | `practice` |
   | 11-19 | 42 | Colossians 3.16-4.4 for 3.15-4.4 | `practice` |
   | 12-03 | 44 | Proverbs 21.15-24 for 21.15-25 | `practice` |
   | 12-10 | 45 | Proverbs 1.2-9 for 1.1-9; Nahum 2.1-6 for 2.1-7 | `practice` |
   | 12-30 | 47 | Hebrews 7.20-8.13, served as meant | `tonatsooyts-misprint` |

3. **The drafter**: read the list with `dev/tonatsank.py`; compare it with the default's
   whole day, not its Midday (question 1); take Genesis 4.1-50.26 on 07-30 for IR-21's
   excerpts, not for Genesis 4.1-8 alone (#175's resolver maps a `numbering` row to the one
   citation it overlaps, and would drop the other eleven); and take this register's classes
   with `oratsoyts-classes.tsv`'s.
4. **Projection**: the rows project with Etchmiadzin 2020 to the other years of its type
   (Easter April 12, leap), unless the maintainer limits them to 2020 (question 6).

## 7. Open questions for the maintainer

1. **Is the list the day's readings or the Midday's?** It is the Ճաշոց's whole day (section
   1). Read as a Midday list, as #175 reads an Օրացոյց, 31 days of Holy Week and the Fifty
   Days would move the morning and evening Gospels into Midday (47 changed days, 237 rows,
   instead of 18 and 65). *Recommendation:* the whole day: a listed reading the default
   serves in any office stays there, and only a Midday reading the list leaves out is
   dropped. Where a listed span differs from an evening reading (05-25), the see's span is
   served there.
2. **Which source wins where both list a day?** In 2020 the two never differ. *Recommendation:*
   keep the Օրացոյց's rows (#175) on its 121 days and take the Տօնացանկ on the 241 others only.
3. **2 Timothy 2.3-14 on 10-26**: the Տօնացանկ's reading, or a slip for 2.3-10? The print
   and the 1967 Ճաշոց end at 2:10, and 2.3-14 is the print's span on another day.
   *Recommendation:* class it `oratsoyts-misprint` (serve 2.3-10) unless the 1872 Ճաշոց is
   found to read 2:14.
4. **Isaiah 7.10-8.10 on Lent's fifth Tuesday** (4.3): the print's incipit and the 1967
   Ճաշոց support 7:10, its number 8:5. *Recommendation:* serve the Տօնացանկ's 7.10-8.10
   under the see (class `question`), and reopen ST-23 for the default in its own change
   (a row in `tonatsooyts-errata.md` and `unresolved-conflicts.md`), with the line image
   read first.
5. **The two drops** (01-21, Gordius's four under IR-24; 06-16, Song of Solomon 3.1-4 by
   decision 7): the drop rule applies them without review (decision 3). *Recommendation:*
   apply them as built; both join what other calendars print.
6. **Code and projection**: a separate code `T20` (recommended, as its pages are another
   PDF's), and projection with Etchmiadzin 2020 to the year type's other years
   (recommended, as decision 4 projects a held edition).
7. **Record only**: the 1967 Ճաշոց ends both Mark 11 readings at 11:25 (4.2). The print's
   «վ. 26» stands, and nothing is asked here; it is noted for the print pass.

Licensed CC BY-NC 4.0, like the rest of `docs/verification/`; see [`LICENSE`](LICENSE).
