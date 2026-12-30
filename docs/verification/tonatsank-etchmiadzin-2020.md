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
[`tonatsank-classes.tsv`](tonatsank-classes.tsv) (15 rows, in `oratsoyts-classes.tsv`'s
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
- **Genesis 4.1-50.26** (07-30, the Holy Forefathers): the print's outer bounds, «Դ. 1
  … Ծ. 26» (p518.008-009), which the engine serves as the Ճաշոց's ten Genesis excerpts
  (IR-21, whose twelve entries include 1 Samuel's two).

### 4.2 The Տօնացանկ's own spans (`practice`, 16 distinct)

Already classed for the Օրացոյցներ, four of them Etchmiadzin's every year: Isaiah 1.2-15
(06-21) and Job 38.2-39.35 (03-17), at the incipit after the heading verse; Isaiah 22.20-24
(06-11) and Isaiah 22.15-24 (11-01); Romans 8.31-10.4 (07-05); Luke 8.49-56 (11-08).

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
Ճաշոց heads the day's reading 7.10, and its words run to 8:10 (PDF p143.025-p144.036, under the Tuesday's heading and the same Midday Մեսեդի as the print), sacredtradition.am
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
- **The weekdays.** Read by #175's rules, as the Օրացոյց is read (section 6), 196 of the
  241 days it alone covers change nothing the default serves. 43 change it, and 2 more carry
  only a class. 29 of the 43 are in the Fifty Days, where the readings are placed as the same
  rules place them on the Օրացոյց's own Eastertide days: on 27 that is all that changes,
  and 05-19 and 05-25 also read a span of the Տօնացանկ's own. The other 14 change what is
  read: 11 by its own spans or the question (4.2, 4.3) and 3 by a clear drop (4.5: 01-21,
  06-16; and 07-30, where the Holy Forefathers' excerpts are dropped, section 6). The 2
  class-only days copy a Տօնացոյց misprint the engine already corrects (09-25, 12-30). These
  counts are provisional (section 6).
- **The conventions hold.** The weekday spans are the ones the Օրացոյցներ print on Liturgy
  days: the whole verses of the print's span, the incipit after the heading verse, the
  print's own number against the 1895 base. Etchmiadzin's yearly spans (Isaiah 22.20-24,
  Luke 8.49-56, Romans 8.31-10.4) recur. Of the 48 classed citations, 19 are the print's
  number against the base (no row needed), 13 are classed by rows of `oratsoyts-classes.tsv`,
  and 16 by the 15 rows of `tonatsank-classes.tsv`.
- **Fast marks.** The Տօնացանկ changes no fast mark: its marks are the Օրացոյց's, which
  #175 already serves.

## 6. What the follow-up would add (after #175 merges)

Nothing is wired into the served API here. The follow-up applies #175's rules for an
Օրացոյց to the Տօնացանկ's days unchanged, since on the 121 days both print the two are
one text (section 3). The rules are those the maintainer has decided for #175, whose second
round is in progress:

- only the Liturgy block of a day is read, cut at «Կարգ …» and «Յերեկոյին»;
- the block governs the `midday` group (design §3), in the see's order (decision 10), and
  makes no Midday on a day the default has none;
- a listed reading the default reads at a later office moves to Midday and leaves that
  office;
- a listed reading the default reads at an earlier office stays there and is read again at
  Midday (decision 10);
- a Midday reading the list leaves out is dropped, but only where the day clearly cites its
  readings without it; nothing is dropped beside an uncited rubric (the drop rule, decisions
  3 and 11).

**The Տօնացանկ's blocks.** On the 241 days only the Տօնացանկ covers, it prints neither
«Կարգ» nor «Յերեկոյին» (section 1), so each day's list is one block. Its Holy Week and Fifty
Days lists hold the morning and evening Gospels in that block, as the Օրացոյց's «Ճշ. ընթ.»
does on the same season's Saturdays and Sundays.

**Counts under those rules.** These come from a sweep of the 241 days through #175's head
(dff808c): its resolver and drafter rule, and its engine serving them under
`see=etchmiadzin`. **They are provisional.** The maintainer is deciding whether an
Eastertide list that prints the default's morning, Midday and evening readings in order is
read as the whole day, with only its Midday part governing, rather than moved. They are to
be recomputed after #175 merges.

| Days | Rows | As #175 reads the list now |
|---:|---:|---|
| 196 | 0 | nothing changes. On Great Monday and Great Wednesday (04-06, 04-08) the default has no Midday and none is made; the drafter as it stands would still write their 10 rows |
| 27 | 162 | placement only, the Fifty Days' weekdays 04-20 to 05-29: Matthew and Mark (54 evening readings) move to Midday and leave the evening, and the morning Gospel is read again at Midday |
| 2 | 12 | placement and a span of its own: 05-19 (two evening readings moved; 1 John 3.11-20 for 3.10-20) and 05-25 (Matthew 21.18-32 moved; Mark 11.12-25 for 11.12-26, below) |
| 14 | 49 | what is read (the table below) |
| 2 | 4 | a class only: 09-25 and 12-30 copy a Տօնացոյց misprint whose correction the engine already serves; the calendar entry `agrees` with no change |

That is 45 days with rows (227 rows) and 57 evening readings moved. A row is every citation
of such a day, in the list's order, as #175 writes one. On the Օրացոյց's own 121 days the
same code moves 24 evening readings on 12 Eastertide days (11 Saturdays and Sundays and the
Ascension); the 29 weekdays are their counterpart. If the Eastertide lists are instead read
as the whole day, the 27 change nothing, 05-19 changes only its Midday span, and 05-25's
span falls in the evening, which that reading leaves alone. That leaves 18 days (65 rows,
if each day's whole list is written), and none of the 12 Օրացոյց days moves.

| Day | Page | What changes | Class |
|---|---:|---|---|
| 01-21 | 8 | drops Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5, Luke 21.12-19 | (drop) |
| 03-17 | 14 | Job 38.2-39.35 for 38.1-39.35 | `practice` |
| 03-24 | 14 | Isaiah 7.10-8.10 for 8.5-10 | `question` |
| 06-11 | 24 | Isaiah 22.20-24 for 22.20-25 | `practice` |
| 06-16 | 25 | drops Song of Solomon 3.1-4 | (drop) |
| 07-06 | 27 | Proverbs 1.2-9 for 1.1-9 | `practice` |
| 07-30 | 29 | drops nine Genesis excerpts and 1 Samuel 25.1, keeping Genesis 4.1-8 and 1 Samuel 15.34-35 (below) | `tonatsooyts-misprint` (pending, below) |
| 09-16 | 34 | Zephaniah 3.14-17 for 3.14-18 | `practice` |
| 10-02 | 36 | Mark 11.15-25 for 11.15-26 | `practice` |
| 10-26 | 38 | 2 Timothy 2.3-14 for 2.3-10 | `practice` (question 3) |
| 11-03 | 40 | Nahum 2.2-6 for 2.1-7 | `practice` |
| 11-19 | 42 | Colossians 3.16-4.4 for 3.15-4.4 | `practice` |
| 12-03 | 44 | Proverbs 21.15-24 for 21.15-25 | `practice` |
| 12-10 | 45 | Proverbs 1.2-9 for 1.1-9; Nahum 2.1-6 for 2.1-7 | `practice` |

**What the follow-up needs beyond rows.**

1. **An edition per code, and two sources for one year.** #175 keys an edition by see and
   year (`edition_id`: `etchmiadzin-2020`). Its `projection` takes a row's edition dict with
   `setdefault` on that id, and `edition_for` returns one edition per year. So rows coded
   `T20` would land on the Օրացոյց's edition: its `edition`, `printed` and `pages` rows would
   overwrite the Օրացոյց's SHA-256, printed dates and pages, and its 121 days would read as
   silent. The follow-up needs editions keyed by code (for example `etchmiadzin-2020` and
   `etchmiadzin-2020-tonatsank`), each with its own SHA-256, printed dates, pages and line
   prefix. It also needs a per-day merge of two sources for one year, in `edition_for` and
   `read`: the Օրացոյց on the days it prints, the Տօնացանկ on its other 241, and the same
   merge when the year is projected. The new code, `T`, also needs a letter in #175's
   `LETTERS`, which maps one letter per see.
2. **A see's span in place of a later office's reading.** #175 moves a listed reading the
   default reads later only when it is that reading itself. A span that replaces it gets a
   new index, and the later office keeps the default's reading. So on 05-25 the Midday would
   read Mark 11.12-25 and the evening Mark 11.12-26. The follow-up has to decide whether a
   replacing span also leaves the later office (and so whether 05-25 moves it), or leave it
   to the whole-day decision above.
3. **The Holy Forefathers (07-30).** The list cites Genesis by the print's outer bounds
   (4.1-50.26) and 1 Samuel 15.34-16.13. #175's resolver maps each to the one reading it
   overlaps (Genesis 4.1-8; 1 Samuel 15.34-35, the 1 Samuel misprint resolving to 15.34-35
   only). So the calendar entry's `omitted` lists the other nine Genesis excerpts and 1
   Samuel 25.1, which IR-21 serves with 15.34-35. The drafter needs an excerpt rule: the
   outer bounds stand for all ten Genesis excerpts, and 15.34-16.13 for both 1 Samuel
   readings. PR #180 (in review) makes 1 Samuel IR-21 rather than a misprint, so the
   calendars' class for 15.34-16.13 awaits the maintainer.
4. **The drafter**: read the list with `dev/tonatsank.py`, taking its classes from
   `tonatsank-classes.tsv`, then `oratsoyts-classes.tsv`, and skip a day whose default has
   no Midday (04-06, 04-08), where the engine makes none.
5. **Projection**: the rows project with Etchmiadzin 2020 to the other years of its type
   (Easter April 12, leap), unless the maintainer limits them to 2020 (question 6).

**Another reading, not proposed.** Read as the day's readings across the offices, every
listed reading staying in the office the default reads it in, the list would change the
same 18 days as the whole-day reading above. Applied to every day, not just the Eastertide
lists that print the whole day in order, that would reopen design §3 (an Օրացոյց governs
the Midday group only) and decision 10. Because the Տօնացանկ is the Օրացոյց's own text, it
would have to be reopened for the Օրացոյց too, not for the Տօնացանկ alone.

## 7. Open questions for the maintainer

1. **The 29 Fifty Days weekdays.** As #175 reads the list now, these weekdays move the
   evening Gospels to Midday and read the morning Gospel again there, as #175 does on the
   Օրացոյց's 12 Eastertide days. *Recommendation:* read the Տօնացանկ exactly as #175's final
   rules read the Օրացոյց, so the two sources of one see and year are read alike. The
   maintainer's pending decision on whole-day Eastertide lists then settles both (section 6).
2. **Which source wins where both list a day?** In 2020 the two never differ.
   *Recommendation:* keep the Օրացոյց's rows (#175) on its 121 days and take the Տօնացանկ
   on the 241 others only.
3. **2 Timothy 2.3-14 on 10-26**: the Տօնացանկ's reading, or a slip for 2.3-10? The print
   and the 1967 Ճաշոց end at 2:10, and 2.3-14 is the print's span on another day.
   *Recommendation:* class it `oratsoyts-misprint` (serve 2.3-10) unless the 1872 Ճաշոց is
   found to read 2:14.
4. **Isaiah 7.10-8.10 on Lent's fifth Tuesday** (4.3): the print's incipit and the 1967
   Ճաշոց support 7:10, its number 8:5. *Recommendation:* serve the Տօնացանկ's 7.10-8.10
   under the see (class `question`), and reopen ST-23 for the default in its own change
   (a row in `tonatsooyts-errata.md` and `unresolved-conflicts.md`), with the line image
   read first.
5. **The drops** (01-21, Gordius's four under IR-24; 06-16, Song of Solomon 3.1-4 by
   decision 7): the drop rule applies them without review (decision 3). *Recommendation:*
   apply them as built; both agree with what other calendars print. 07-30's are not drops
   the list means (section 6, item 3).
6. **Editions and projection**: an edition per code, merged per day with the Օրացոյց's for
   2020 (section 6), and projection with Etchmiadzin 2020 to the year type's other years
   (recommended, as decision 4 projects a held edition).
7. **Record only**: the 1967 Ճաշոց ends both Mark 11 readings at 11:25 (4.2). The print's
   «վ. 26» stands, and nothing is asked here; it is noted for the print pass.

Licensed CC BY-NC 4.0, like the rest of `docs/verification/`; see [`LICENSE`](LICENSE).
