# Verification: every day of twenty printed Օրացոյցներ

Every day the engine serves in twenty official calendars was compared with the calendar's
own entry. Each disagreement was then taken back to the Տօնացոյց (Jerusalem, 1915): verse
numbers to the print's incipit and explicit, and everything else to the book's rubrics and
the Second Volume's rows. The maintainer's decisions of 2026-12-10 and 2026-12-11 are in
section 6. Two changed the engine; a third (decision 3) was withdrawn by decision 11. Each
edition's misprints are listed in [`oratsoyts-errata.md`](oratsoyts-errata.md).

Sections 2 to 6 were written for the first seven editions (issue #72). Section 8 adds
ten more (issue #117): Etchmiadzin 2013–2016, 2019 and 2022–2024, Antelias 2024 and
Constantinople 2021. Section 9 adds Etchmiadzin 2026 and 2027, and section 10 Antelias
2026. Every difference in all twenty, with its class, the print's line and
what each edition prints, is in
[`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md), generated from the class record
[`oratsoyts-classes.tsv`](oratsoyts-classes.tsv).

`calendar-checks.md` holds the targeted Օրացոյց checks behind 2.2.0's decisions and IR-2,
IR-3 and IR-7. This file covers every day of every edition.

## 1. What was compared

| Edition | Days with readings | Text |
|---|---:|---|
| Antelias 2020–2026 | 359–362 a year | Extracted from the publisher's PDFs. The fonts are ArmSCII-8, converted per span (a run of one font) |
| Etchmiadzin («Պաշտօնական Օրացոյց») 2013–2016, 2019, 2020, 2022–2027 | 118–134 a year | Extracted from the publisher's PDFs (Unicode; 2013's ArmSCII-8 բ comes out as the Greek μ, which the checker reads as բ) |
| Constantinople (the Patriarchate's Օրացոյց) 2021 | 356 | Extracted from the publisher's PDF |

Etchmiadzin prints readings on Liturgy days only. Antelias and Constantinople print them
almost every day. All three list the Liturgy's readings («Ճշ. ընթ.») and not those of the other offices, so a day
**agrees** when every printed reading is among the engine's. The engine also serves the
vigil, morning and evening readings.

The calendars' text is the publishers' and is not committed. To reproduce, run these on
the maintainer's copies:

```bash
python dev/oratsoyts_pdf.py <dir>/*.pdf          # needs PyMuPDF; writes <name>.txt
python dev/verify_oratsoyts.py <dir>/2025.txt    # --json for the full report; a .pdf also works
D=<dir>    # the maintainer's resources/oratsoyts, one folder per publisher
python dev/oratsoyts_cross_edition.py $D/Անթիլիաս/20{20,21,22,23,24,25,26}.txt \
    $D/Էջմիածին/20{13,14,15,16,19,20,22,23,24,25,26,27}.txt $D/Կոստանդնուպոլիս/2021.txt --write
```

The last writes [`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md) from exactly these
twenty editions; it leaves out, with a note, an edition that prints no readings
(Etchmiadzin 2017 and 2018), and stops with a message on a text it cannot date.

A text extracted before `oratsoyts_pdf.py` halved the landscape sheets runs a sheet's right
page before its left. The checker then finds the printed day numbers out of step with the
dates and stops, naming the fix (more than five misnumbered days; a real misprint is a day
or two a year). The maintainer's Etchmiadzin 2018 and 2019 and Constantinople 2021 texts
were such extractions, and were extracted again on 2026-12-25; the table is the same from
them as from the fresh extractions the check was first run on. (The Etchmiadzin 2013 text
also predates the halving, and gives the same results as a fresh extraction.)

`dev/verify_oratsoyts.py` parses each day's header (date, weekday, tone), collects the
`Ճշ. ընթ.` groups and maps the abbreviations to the engine's book names. (A day with no
such group has its parenthesised citation lists read instead; an edition that labels none,
such as Etchmiadzin 2013–2016, has the citations it prints after the hymns read.) Before comparing
it repairs four kinds of slip in a citation's range punctuation (`8.3.13` read as
`8.3-13`; Etchmiadzin 2027 sets a space for the chapter's point, `1 39-56`) and reports each
repair; it also, without reporting, joins a range the print
splits with a space (`4.2- 6`), restores a colon the print drops between two citations,
and strips an office label set before a citation, or the words of a rubric after one
(«… որք գտանին ի ճաշոցի»). A part with no number is a rubric («Առաւօտեանն է»): it is
reported and not compared, and a day whose list holds only rubrics (Constantinople 2021, four
days) has nothing to compare. Every day of all twenty editions parses; the only parse
problems are four weekdays the editions misprint (Etchmiadzin 2013-11-18 and 2014-11-17
«Դշ» for a Monday, 2016-08-02 «Բշ» for a Tuesday, 2016-10-27 «Գշ» for a Thursday).

## 2. Results

On the current data (3.0.0 before its release; `python dev/verify_oratsoyts.py` on each
edition, 2026-12-25; Etchmiadzin 2026 and 2027, 2026-12-26; rerun on all nineteen 2026-12-27,
after IR-19 was withdrawn; Antelias 2026, 2026-12-27; Antelias 2021 and 2022 and Constantinople
2021 rerun 2026-12-30, after Abgar's Tuesday took Theodosius's Book and Gospel):

| Edition | Tone | Printed days | Exact | Within engine | Other order | Disagree |
|---|---|---:|---:|---:|---:|---:|
| Antelias 2020 | 366/366 | 362 | 250 | 43 | 9 | 60 |
| Antelias 2021 | 365/365 | 359 | 244 | 41 | 8 | 66 |
| Antelias 2022 | 365/365 | 361 | 243 | 43 | 9 | 66 |
| Antelias 2023 | 364/365 | 360 | 248 | 45 | 7 | 60 |
| Antelias 2025 | 364/365 | 361 | 251 | 43 | 8 | 59 |
| Etchmiadzin 2020 | 366/366 | 121 | 74 | 32 | 4 | 11 |
| Etchmiadzin 2025 | 365/365 | 129 | 79 | 33 | 5 | 12 |
| **The first seven** | | **2,053** | **1,389** | **280** | **50** | **334** |
| Antelias 2024 | 364/366 | 362 | 252 | 42 | 9 | 59 |
| Etchmiadzin 2013 | 365/365 | 124 | 65 | 31 | 2 | 26 |
| Etchmiadzin 2014 | 365/365 | 134 | 68 | 36 | 3 | 27 |
| Etchmiadzin 2015 | 365/365 | 122 | 54 | 33 | 2 | 33 |
| Etchmiadzin 2016 | 366/366 | 129 | 63 | 41 | 3 | 22 |
| Etchmiadzin 2019 | 365/365 | 118 | 72 | 30 | 3 | 13 |
| Etchmiadzin 2022 | 365/365 | 124 | 74 | 32 | 4 | 14 |
| Etchmiadzin 2023 | 365/365 | 125 | 74 | 35 | 4 | 12 |
| Etchmiadzin 2024 | 366/366 | 122 | 73 | 34 | 3 | 12 |
| Constantinople 2021 | 365/365 | 356 | 210 | 77 | 7 | 62 |
| **All seventeen** | | **3,769** | **2,394** | **671** | **90** | **614** |
| Etchmiadzin 2026 | 365/365 | 128 | 77 | 35 | 4 | 12 |
| Etchmiadzin 2027 | 365/365 | 127 | 76 | 34 | 4 | 13 |
| **All nineteen** | | **4,024** | **2,547** | **740** | **98** | **639** |
| Antelias 2026 | 365/365 | 360 | 260 | 45 | 9 | 46 |
| **All twenty** | | **4,384** | **2,807** | **785** | **107** | **685** |

The first seven's counts moved slightly from those #72 recorded (338 disagreeing days), as
the checker now leaves out a rubric printed among the citations and repairs «9.10-10-6».
"Within" counts the days whose printed set is a subset of the
engine's. The calendars print the Liturgy's readings only, so a subset is usually the Midday
group. But it also takes in days where a calendar cites the feast alone at the Liturgy
against the canon's rubric, while the engine reads the feast at the morning office and the
day's own pair at Midday: a Wednesday or Friday December 9 (among them Antelias 2026-12-09) and September 8 or
November 21 on a weekday. Those days are departures. They are listed in `oratsoyts-errata.md` and in
`../sources/unresolved-conflicts.md` §7, §8 and §13, not counted as disagreements. Of the 685 disagreeing
days of all twenty (639 of the nineteen, 614 of the seventeen), 236 (219, 209) differ only because the calendar prints the Տօնացոյց's number where the engine
serves the 1895 base (above, and `numbering` in the cross-edition table).

"Other order" days have the same readings, listed in another order: Lazarus Saturday in every
edition, the Friday after Easter in every Antelias year, Easter Monday to Thursday wherever
an edition prints them with readings (since 3.0.0: the calendars print the Liturgy's Acts and
then the day's Gospel, and the engine lists that Gospel first, at the morning office where the
print first reads it), and in some editions Great Friday, Easter, the Annunciation, September 8
and November 21. Since 3.0.0 inferred rule IR-24 serves the Gordius day (Cyricus and Julitta,
or Vahan of Goghtn, with Gordius) whole: it moved from exact to within in the three Antelias
editions that read the first canon alone (2021, 2023, 2025), and from disagree to within in
Antelias 2020 and 2022, which read Gordius's Gospel after the first canon's books. Neither
Etchmiadzin edition prints the day's readings. Since 3.0.0 the tool compares each calendar
with the engine's `ranges`, which are the 1895 base, not `printed`
([`../../README.md`](../../README.md#versification-the-1895-base-the-print-and-the-alignment)),
so a calendar that prints the Տօնացոյց's number disagrees on a day whose base differs from
it.

At 2.2.1 the disagreeing days were 464 before that release's corrections (2026-12-10 and
2026-12-11, section 6) and 458 after. As counted at 2.2.1, before the corrections, they come
down to **157 distinct differences** once the same printed citation against the same engine
citation is counted once across years and editions:

| What the difference is | Distinct | Section |
|---|---:|---|
| The engine's span differs from the Տօնացոյց's; the calendar prints the Տօնացոյց's | 68 | 3 |
| The calendar departs from the Տօնացոյց; the engine follows it | 24 | 4.1 |
| A question of the book's logic (which canon, which Sunday, which readings on a feast) | 27 | 5 |
| A misprint in the calendar: wrong book, copied day, broken citation | 26 | 4.2 |
| Not a citation: six rubrics («Կարգ Ոտնլուայի», «Կարգ թաղման», «Խրատ» and others), and four citations a punctuation slip split in two («Մտ 19։13-26», «Բ.Կր 9.10-10-6»; listed in the errata) | 12 | — |

The two tone differences are Antelias misprints (4.2).

## 3. The calendar prints the Տօնացոյց's verses; the engine does not (68, counted before the corrections)

Each row was joined to the print pass (`church/docs/versification-tools/print_pass/`,
ledger §9): the print's line, and where its incipit and explicit fall in the 1895 Bible and
in the KJV. In every row the calendar cites the print's own numbers. Where the numbers and
the words disagree, the calendar keeps the numbers. Isaiah 13.1–11 cites the title verse
(13:1 is the heading; the words start at 13:2). Luke 4.43–5.11 (Etchmiadzin 2020) cites the
1895 numbering, which is the KJV's 4.42.

"Difference" is the print pass's class for the engine's citation against the print:
*numbering*, the same words numbered otherwise (1895 or KJV); *1–2 verses* or *more*, the
engine covers different words.

Two rows were settled on the line image here:

- **David and James, Ezekiel 34.23–27.** The print reads «Լգ. 23 … վ. 27. ՚ի
  ծառայեցուցչաց իւրեանց» (p548.040–042). The explicit is 34:27, so «Լգ» is a misprint for
  ԼԴ. Both calendars print 34.23–27. The engine's 34.20–27 added three verses (27 days in
  2001–2027). **Corrected 2026-12-10** (decision 1).
- **The Barekendan of the Holy Cross, Isaiah 13.1–11.** The image reads «Եսայ. ԺԳ. 1»
  (p527.055); the transcription's ԺԴ is an OCR slip. This is a numbering difference only.

| Calendar | Engine | Print line | Difference | Editions |
|---|---|---|---|---|
| Wisdom 6.2-10 | Wisdom 6.1-9 | p461.023 | numbering (KJV) | A20,A21,A22,A23,A25,E20,E25 |
| Proverbs 1.1-9 | Proverbs 1.2-9 | p474.008 | numbering (1895) | A20,A21,A22,A23,A25 |
| Song 1.1-11 | Song 1.2-11 | p486.073 | 1–2 verses | A20,A21,A22,A23,A25,E20,E25 |
| John 16.1-5 | John 16.1-4 | p464.058 | numbering | A20,A21,A22,A23,A25 |
| Hosea 14.6-8 | Hosea 14.6-7 | p535.023 | 1–2 verses | A20,A21,A22,A23,A25 |
| Nahum 2.1-7 | Nahum 2.1-6 | p541.003 | 1–2 verses | A20,A21,A22,A23,A25 |
| 1 Thess 4.12-17 | 1 Thess 4.13-18 | p471.012 | numbering (KJV) | A20,A21,A22,A23,A25,E20,E25 |
| Isaiah 56.1-57.21 | Isaiah 56.1-57.20 | p469.022 | 1–2 verses | A20,A21,A22,A23,A25,E20,E25 |
| Song 1.1-2.3 | Song 1.2-2.3 | p471.086 | 1–2 verses | A20,A21,A22,A23,A25,E20,E25 |
| 1 John 2.28-3.1 | 1 John 2.28-3.6 | p493.086 | more | A20,A21,A22,A23,A25,E20,E25 |
| Mark 8.27-9.12 | Mark 8.27-9.13 | p515.029 | numbering | A20,A21,A22,A23,A25,E20,E25 |
| Acts 28.17-32 | Acts 28.17-31 | p500.021 | numbering (KJV) | A20,A21,A22,A23,A25,E20,E25 |
| Proverbs 15.27-32 | Proverbs 15.28-32 | p538.078 | 1–2 verses | A20,A21,A22,A23,A25 |
| 1 Cor 12.5-11 | 1 Cor 12.4-11 | p537.057 | numbering | A20,A21,A22,A23,A25,E20 |
| Ezekiel 34.23-27 | Ezekiel 34.20-27 (**corrected**, 34.23-27 from 2.2.1) | p548.040 | 3 verses | A20,A21,A22,A23,A25,E25 |
| Malachi 4.5-7 | Malachi 4.4-6 | p460.066 | numbering | A20,A21,A22,A23,A25 |
| Rom 13.11-14.25 | Rom 13.11-14.26 | p466.064 | numbering (1895) | A20,A22,A23,A25,E20 |
| Proverbs 1.1-33 | Proverbs 1.2-33 | p467.078 | numbering (1895) | A20,A21,A22,A23,A25 |
| 1 Samuel 3.21-4.18 | 1 Samuel 4.1-18 | p468.012 | 1–2 verses | A20,A21,A22,A23,A25 |
| Isaiah 45.16-26 | Isaiah 45.17-25 | p468.077 | numbering (1895) | A20,A21,A22,A23,A25 |
| Job 38.1-39.36 | Job 38.2-40.5 | p469.036 | numbering (chapter division) | A20,A21,A22,A23,A25 |
| Isaiah 8.5-10 | Isaiah 7.10-8.10 (**kept**: the print's «Ը. 5» is a misprint for «Է. 10», 2026-12-30; 3.0.0 served 8.5-10) | p469.091 | more | A20,A21,A22,A23,A25 |
| Joel 3.9-21 | Joel 3.9-22 | p470.004 | numbering (1895) | A20,A21,A22,A23,A25 |
| John 6.39-72 | John 6.39-71 | p460.037 | more | A20,A21,A22,A23,A25 |
| Matthew 17.14-20 | Matthew 17.14-21 | p494.044 | numbering (KJV) | A20,A21,A22,A23,A25 |
| Mark 9.13-28 | Mark 9.15-29 | p494.047 | more | A20,A21,A22,A23,A25 |
| Matthew 17.21-18.9 | Matthew 17.22-18.9 | p494.061 | numbering (KJV) | A20,A21,A22,A23,A25 |
| Mark 9.29-49 | Mark 9.30-50 | p494.065 | 1–2 verses | A20,A21,A22,A23,A25 |
| Mark 10.33-45 | Mark 10.32-45 | p498.049 | more | A20,A21,A22,A23,A25 |
| 3 John 1.1-15 | 3 John 1.1-14 | p499.032 | numbering (KJV) | A20,A21,A22,A23,A25 |
| Proverbs 1.20-23 | Proverbs 1.20-22 | p507.026 | numbering (1895) | A20,A21,A22,A23,A25 |
| Isaiah 22.20-25 | Isaiah 22.20-24 | p507.076 | 1–2 verses | A20,A21,A22,A23,A25 |
| Song 8.14-24 | Song 8.14 | p509.024 | the Armenian appendix after 8:14 (5.6) | A20,A21,A22,A23,A25 |
| Genesis 4.1-50.26 | Genesis 4.1-8, Genesis 5.3-11, Genesis 5.23-24 … | p518.008 | more (stays as served) | A20,A21,A22,A23,A25 |
| Numbers 20.23-30 | Numbers 20.23-29 | p518.011 | numbering (1895) | A20,A21,A22,A23,A25 |
| 1 Samuel 15.34-16.13 | 1 Samuel 15.34-35 | p518.016 | more (stays as served) | A20,A21,A22,A23,A25 |
| Hosea 10.11-12 | Hosea 10.12 | p518.084 | numbering | A20,A21,A22,A23,A25 |
| Obadiah 1.20-21 | Obadiah 1.21 | p518.091 | numbering (1895) | A20,A21,A22,A23,A25 |
| Habakkuk 1.1-3 | Habakkuk 1.2-3 | p519.004 | numbering (1895) | A20,A21,A22,A23,A25 |
| Haggai 2.7-10 | Haggai 2.10 | p519.007 | more | A20,A21,A22,A23,A25 |
| Malachi 1.4-6 | Malachi 1.6 | p519.011 | more | A20,A21,A22,A23,A25 |
| Hosea 14.6-9 | Hosea 14.6-7 | p519.029 | 1–2 verses | A20,A21,A22,A23,A25 |
| Judith 15.8-16.4 | Judith 15.7-16.3 | p525.021 | numbering (KJV) | A20,A21,A22,A23,A25 |
| Job 42.12-16 | Job 42.12-17 | p526.049 | numbering (1895) | A20,A21,A22,A23,A25 |
| Mark 9.13-26 | Mark 9.14-27 | p528.030 | 1–2 verses | A20,A21,A22,A23,A25 |
| Mark 9.37-49 | Mark 9.38-50 | p528.036 | 1–2 verses | A20,A21,A22,A23,A25 |
| Zephaniah 3.14-18 | Zephaniah 3.14-17 | p534.011 | 1–2 verses | A20,A21,A22,A23,A25 |
| Luke 4.31-40 | Luke 4.31-41 | p539.011 | numbering | A20,A21,A22,A23,A25 |
| Isaiah 22.15-25 | Isaiah 22.15-24 | p540.067 | 1–2 verses | A20,A21,A22,A23,A25 |
| Wisdom 6.22-26 | Wisdom 6.21-24 | p541.024 | numbering (KJV) | A20,A21,A22,A23,A25 |
| Isaiah 24.1-13 | Isaiah 24.1-12 | p541.076 | 1–2 verses | A20,A21,A22,A23,A25 |
| Luke 8.49-57 | Luke 8.49-56 | p490.043 | 1–2 verses | A20,A21,A22,A23,A25 |
| Luke 9.37-44 | Luke 9.37-43 | p542.039 | 1–2 verses | A20,A21,A22,A23,A25 |
| Col 3.15-4.4 | Col 3.16-4.4 | p543.077 | 1–2 verses | A20,A21,A22,A23,A25 |
| Proverbs 21.15-25 | Proverbs 21.15-24 | p545.046 | 1–2 verses | A20,A21,A22,A23,A25 |
| Wisdom 5.16-18 | Wisdom 5.15-17 | p548.002 | numbering (KJV) | A20,A21,A22,A23,A25 |
| John 6.64-72 | John 6.64-71 | p460.049 | 1–2 verses | A20,A21,A22,A25 |
| Luke 12.4-9 | Luke 12.4-8 | p542.091 | numbering | A20,A21,A23,A25 |
| Mark 10.28-33 | Mark 10.28-34 | p535.053 | numbering (1895) | A21,A22,A23,A25 |
| 2 Thess 2.1-16 | 2 Thess 2.1-17 | p546.053 | numbering (1895) | A21,A22,A23,A25 |
| John 6.48-55 | John 6.48-54 | p460.044 | numbering (KJV) | A20,A22,A25 |
| Isaiah 13.1-11 | Isaiah 13.2-11 | p527.055 | numbering | A20,E20,E25 |
| Phil 4.8-24 | Phil 4.8-23 | p543.005 | numbering (KJV) | A21,A22 |
| Mark 4.35-40 | Mark 4.35-41 | p526.001 | numbering (1895) | E20,E25 |
| Isaiah 56.3-8 | Isaiah 56.3-7 | p548.014 | 1–2 verses | A20 |
| 2 Tim 4.8-22 | 2 Tim 4.9-22 | p465.002 | numbering (1895) | A21 |
| Wisdom 5.16-23 | Wisdom 5.15-22 | p465.048 | numbering (KJV) | A23 |
| Luke 4.43-5.11 | Luke 4.42-5.11 | p467.064 | numbering | E20 |

The 3.0.0 print pass settles these rows. It serves the print's own number, the heading
verse included (Job 9.1, Isaiah 2.1) and where the Bibles divide the verses otherwise, and
renumbers only a clear misprint (a Գ/Դ slip, as in Pentecost week; Job 21 «վ. 24»):
decided 2026-12-11, revising 2026-12-10's "Option B". The Holy Forefathers' Genesis
4.1–50.26 and 1 Samuel 15.34–16.13 stay as served, as the Ճաշոց's twelve excerpts
(inferred rule IR-21, `../sources/inferred-rules.md`). The calendars confirm that the Church's
published lists cite the print's numbers. They add no new decision, except Ezekiel 34
(decision 1), a misprinted chapter, corrected from 2.2.1.

## 4. The calendar departs from the Տօնացոյց

### 4.1 Spans (24)

In each row the engine's citation is the print's (or, for the two marked ledger rows, the
recorded difference already open), and the calendar has another span. Twenty-one are
Antelias's, most recurring every year, so the editions reuse one text; where Etchmiadzin
prints the same day it has the print's span. Three are Etchmiadzin's own (Romans 8.31–10.4,
and two single-year slips). Examples: Great Thursday's 1 Kings 7.40–51
(Etchmiadzin 2020 has the print's 7.38–40), Easter's Mark 16.1–8 (the print's incipit «Եւ
ընդ առաւօտն» is 16:2), Mark 1.12–34 for 1.21–34. No change.

Nine of the 24 are slips the publisher's own other years, or the Bible, expose: 1 Cor
15.20–23 (Antelias prints 15.20–33 in 2020), Hebrews 11.32–42 (the chapter has 40 verses),
Isaiah 51.15–52, and six that one edition prints and the others do not. The rest are
the publishers' own spans, printed every year. Two of those rest on the print's numbers
rather than on a slip of the calendar: Isaiah 48.17–22 follows the 1895 division of the
print's words (48:22), where Nor Ejmiatsin, which decides, has 21 verses; and 1 Kings
7.40–51 follows the print's opening words «Եւ արար քիրամ» (7:40), not its number 7.38,
which stands: the print names the subject at the head of a reading (maintainer, 2026-12-11;
`tonatsooyts-errata.md` §4). The list, edition by edition, is in
[`oratsoyts-errata.md`](oratsoyts-errata.md).

| Calendar | Engine | Print | Editions |
|---|---|---|---|
| Isaiah 54.1-14 | Isaiah 54.1-13 | Isaiah 54.1-13 | A20,A21,A22,A23,A25 |
| Isaiah 48.17-22 | Isaiah 48.17-21 | Isaiah 48.17-21 | A20,A21,A22,A23,A25 |
| Job 16.1-17 | Job 16.1-17.16 | Job 16.1-17.16 | A20,A21,A22,A23,A25 |
| 1 Kings 7.40-51 | 1 Kings 7.38-40 | 1 Kings 7.38-40 | A20,A21,A22,A23,A25 |
| Mark 16.1-8 | Mark 16.2-8, Mark 15.42-16.1 | Mark 16.2-8 | A20,A21,A22,A23,A25 |
| Mark 1.12-34 | Mark 1.21-34 | Mark 1.21-34 | A20,A21,A22,A23,A25 |
| John 7.14-24 | John 7.14-23 | John 7.14-23 | A20,A21,A22,A23,A25 |
| 1 Cor 1.1-8 | 1 Cor 1.1-9 | 1 Cor 1.1-6, words to 1.7 or 1.8 (p516.074; served 1.1-9, `tonatsooyts-errata.md` §4) | A20,A21,A22,A23,A25 |
| Isaiah 61.9-10 | Isaiah 61.9 | Isaiah 61.9 | A20,A21,A22,A23,A25 |
| Luke 4.14-24 | Luke 4.14-23 | Luke 4.14-23 | A20,A21,A22,A23,A25 |
| Isaiah 63.7-19 | Isaiah 63.7-18 | Isaiah 63.7-18 | A20,A21,A22,A23 |
| Acts 7.46-50 | Acts 7.47-50 | Acts 7.47-50 (p463.062; chapter misprinted Ե) | A20,A22,A23,A25 |
| Jeremiah 15.16-20 | Jeremiah 15.19-20 | Jeremiah 15.19-20 | A20,A22,A23,A25 |
| 1 Cor 15.20-23 | 1 Cor 15.20-33 | 1 Cor 15.20-33; the print's «վ. 32» is a misprint (`tonatsooyts-errata.md` §1, p520.004) | A21,A22,A23,A25 |
| 1 Cor 6.15-7.11 | 1 Cor 6.18-7.11 | 1 Cor 6.18-7.11 (p518.055) | A20,A21,A23 |
| Isaiah 51.15-52 | Isaiah 51.15-52.3 | Isaiah 51.15-52.3 | A21,A22,A23 |
| Heb 11.32-42 | Heb 11.32-40 | Heb 11.32-40 | A23,A25 |
| Rom 8.31-10.4 | Rom 9.30-10.4 | Rom 9.30-10.4 | E20,E25 |
| 1 Cor 11.1-11 | 1 Cor 11.1-16 | 1 Cor 11.1-16 | A20 |
| Luke 11.12-21.19 | Luke 21.12-19 | Luke 21.12-19 | A20 |
| Isaiah 62.1-12 | Isaiah 62.1-11 | Isaiah 62.1-11 | A22 |
| Luke 14.1-14 | Luke 14.1-11 | Luke 14.1-11 | A23 |
| John 6.22-32 | John 6.22-38 | John 6.22-38 | E20 |
| Luke 13.25-14.32 | Luke 14.25-15.32 | Luke 14.25-15.32 | E25 |

### 4.2 Misprints (26) and tone (2)

Each was checked against the days before and after, the publisher's other years and the
print. None is a reading the Church changed. They are listed by edition, with the date and
what was printed, in [`oratsoyts-errata.md`](oratsoyts-errata.md):

- **Wrong book or chapter.** Antelias swaps «Ա.Տմ» and «Բ.Տմ» in the weeks after the
  Nativity: five citations, 2020–2025 (the print's Sunday series is still in 1 Timothy at
  the second Sunday, p460.016, while its Friday and Wednesday series are in 2 Timothy,
  p460.027, p460.041, p462.045, p464.030). Also «Ա.Տմ» for Titus, «Մտ» for Mark, «Մր»
  for Matthew, «Բ.Թս» for 1 Thessalonians, «Եր» for Lamentations, «Յհ» for Luke and
  «Ղկ 12» for Luke 21.
- **Punctuation.** «Գրծ 8.3.13», «Նհ 1-7-9» and the like, carried from year to year;
  `dev/verify_oratsoyts.py` repairs and reports them.
- **Another day's readings.** Five days print a neighbour's readings, among them St.
  Isaiah's day in 2021 and the Fourth day of Easter in 2025.
- **The Conception, 2020-12-09.** Antelias ends with Luke 14.12–24, the Gospel of the Third
  Sunday of Advent printed just above the canon (p545.080). The canon's Gospel is Luke
  1.39–56 (p546.011); Etchmiadzin 2020 and every other Antelias year have it.
- **Tone.** Antelias prints ԳՁ on Saturday 2023-12-02 and Saturday 2025-12-13, where the
  engine has ԳԿ. In both weeks it repeats the Friday's tone and takes up the engine's
  sequence again on the Sunday (ԴՁ). Etchmiadzin 2025 has ԳԿ on December 13. Every other
  day of the seven editions agrees: 2,555 of 2,557.

## 5. Questions of the book's logic (27)

### 5.1 Packed saints' days: whose Gospel (IR-2)

On five pairings where the Second Volume packs two canons («A, — and B»), Antelias
2020–2022, where the edition has the row, read the first canon's books and the second
canon's Gospel (2021 and 2022 not on every joined day; see below):

| Day | Antelias 2020–2022 Gospel, where the edition has the row | Engine (first canon's) |
|---|---|---|
| Anton, — and Tryphon, Barsauma, Onophrius | John 9.39–10.10 (Tryphon's, p461.069) | Matthew 10.37–42 |
| Cyricus and Julitta, — and Gordius, Polyeuctus, Grigoris | Luke 21.12–19 (Gordius's, p461.092) | Luke 9.44–48 |
| Vahan of Goghtn, — and Eugenia | Luke 12.32–40 (Eugenia's, p462.011) | Luke 9.23–27 |
| Hipparchus, — and Severianus | John 16.1–4 (Severianus's, p540.044–045) | Luke 10.21–24 |
| Gennaro and Mercurius, — and Jacoc and Themistocles | Luke 12.2–9 (Jacoc's, p545.028–029) | Luke 21.12–19 |

Antelias 2023 and 2025 read the first canon's Gospel on all five (Cyricus, Vahan and Anton
are exact; Hipparchus and Gennaro carry the misprints listed in 4.2). Etchmiadzin 2025 reads
Anton's on January 18. And in 2022 itself Antelias read the first canon's readings only on
the Atomians' day (February 15), the case IR-2 was confirmed on.

This section first concluded that the published practice changed between the 2022 and 2023
editions, and that since 2023 both publishers follow IR-2. **That is wrong (corrected
2026-12-23).** Two editions outside the seven compared here show the practice continuing:
- Antelias 2024 reads the first canon's books and the second canon's Gospel again. On
  2024-07-29 it reads Gordius's Luke 21.12–19 with Cyricus's books, and on 2024-07-30
  Eugenia's Luke 12.32–40 with Vahan's books.
- Constantinople 2021 does the same on all six joined days of its year. On two of them
  (08-02, 11-18) it notes where in the Ճաշոց the readings are found, a note it also gives on
  days that are not joined (07-31, 08-03, 11-15, among others).

Not every edition has every row of the table, and two editions are mixed. In 2021 Gordius
is kept with Vahan, and on that day (2021-08-02) Antelias reads Vahan's set alone; on Anton
with Tryphon (2021-01-18) it reads Tryphon's Gospel. In 2022 it reads the second canon's
Gospel on Anton with Tryphon (2022-01-18) and Vahan with Eugenia (2022-01-25), and the
Atomians' set alone with the Sukiasians (2022-02-15). So the calendars split by edition and
by day, not by period: Antelias 2023 and 2025 and Etchmiadzin 2025 read the first canon's
set; Antelias 2020 and 2024, and Constantinople 2021, read the second canon's Gospel; Antelias
2021 and 2022 do each on different days.

The engine keeps IR-2 (decision 5, kept on 2026-12-23). IR-2's write-up records this
counter-precedent. Gordius's own set is read beside the first canon's from 3.0.0 (IR-24,
issue #103), and whether every joined day should read the second canon's Gospel was issue #136 (decided 2026-12-25: IR-2 kept). The 2021 and 2022 editions also
depart in 5.2; the 2023 edition looks like a revised text.

### 5.2 A Barekendan Sunday reads the Barekendan's proper, whatever its number

Three times Antelias reads the numbered Sunday's readings on a Sunday that is also a
Barekendan, or the last Sunday before a fast. The engine reads that day's own proper:

| Day | Antelias reads | Engine reads | Print |
|---|---|---|---|
| 2021-09-05, 2022-09-04: Fourth Sunday after the Assumption, Barekendan of the Holy Cross fast | Fourth Sunday: Isaiah 10.12–19; 2 Cor 2.12–3.3; Mark 6.30–44 (p526.090–p527.006) | Barekendan: Isaiah 13.2–11; 2 Cor 7.4–16; Mark 7.31–37 (p527.053–061) | Rubric p526.079–089: in a three-week year "the Fourth Sunday becomes the Barekendan", and the Fourth Sunday's proper belongs to the added week of a four-week year. The Second Volume's row (p589.037) gives the day the Barekendan's hymn «Անճառելի» |
| 2022-08-07: Third Sunday after the Transfiguration, Barekendan of the Assumption fast | Third Sunday: Isaiah 5.1–10; 1 Cor 6.15–7.11; Matthew 19.3–12 (p518.050) | «Կիւրակէին՝ որ է բարեկենդան»: Isaiah 7.1–9; 1 Cor 13.11–14.5; Mark 2.1–12 (p519.065–074) | The proper is headed "the Sunday which is the Barekendan" |
| 2021-12-26, 2022-12-25: Fifth Sunday of Advent, the last before the Nativity fast | Fifth Sunday: Isaiah 40.18–31; Hebrews 3.16–5.10; Luke 18.9–14 (p547.081–089) | «Իսկ ՚ի կիւրակէին»: Isaiah 41.4–14; Hebrews 7.11–25; Luke 19.12–28 (p549.025–032), then "the fast of the Nativity" | The Second Volume's row (p588.014) gives the day that proper's hymn «Նախայաւիտեան» |

In all three Antelias's hymn is the Barekendan's (or the pre-fast Sunday's), as the Second
Volume gives it, while its readings are the numbered Sunday's. And these are the 2021 and
2022 editions only. On the same Sundays in other years Antelias reads the Barekendan's own
proper: 2020-08-09, 2021-08-08, 2023-08-06 and 2025-08-10 (Isaiah 7.1–9), 2020-09-06,
2023-09-10 and 2025-09-07 (Isaiah 13), and 2020-12-27, 2023-12-24 and 2025-12-28
(Isaiah 41.4–14). 2025-08-10 is a Third Sunday and 2020-09-06 and 2025-09-07 are Fourth
Sundays, exactly the cases above. Etchmiadzin prints the Holy Cross Barekendan's readings on
2020-09-06 and 2025-09-07. The engine follows the print and the publishers' other years. No
change.

### 5.3 The joined Saturday before Advent

On 2021-11-27, 2022-11-26, 2023-11-25 and 2025-11-22 (Gregory the Wonderworker, Nicholas
and Myron), Antelias reads St. Nicholas's canon (Ezekiel 3.16–19; 2 Timothy 3.10–15; John
10.11–16; p545.060–071). The print sets out this joined Saturday with its own readings
(Wisdom 10.9–12; Malachi 2.5–7; 1 Peter 5.1–7; John 10.11–16; p544.001–013), which the
engine serves and Etchmiadzin 2025 prints. No change. (2.2.0 already reads Nicholas's canon
on December 5, where the print names him first.)

### 5.4 A great feast on a fast weekday

| Day | Antelias | Etchmiadzin | Engine |
|---|---|---|---|
| Annunciation on a Lenten weekday (2022-04-07, 2025-04-07) | the Lenten day's two readings, then the feast's seven | the feast's seven (2025) | the feast's seven |
| Presentation on a Friday (2020-02-14) | the Friday's two, then the feast's four | the feast's four | the feast's four (with the eve and morning) |
| Presentation on a Friday (2025-02-14) | the feast's four | the feast's four | the feast's four |
| Birth of the Virgin in the Holy Cross fast (2020-09-08, 2021, 2022, 2025) | the fast day's two, then the feast's four | the feast's four (2020, 2025); in 2020 after the canon's rubric, which Etchmiadzin reads as naming the feast's own readings (`../sources/unresolved-conflicts.md` §10) | the feast's four, then the fast day's two |
| Presentation of the Virgin in Advent (2022, 2023, 2025-11-21) | the fast day's two, then the feast's seven | the feast's readings in the morning, the fast day's at Midday (2025) | the feast's seven, then the fast day's two |
| **Conception of the Virgin on an Advent Wednesday or Friday (2020-12-09, 2022-12-09)** | the feast's four | the feast's four (2020) | the feast's four, then the day's pair (the print's rubric; on the Wednesday IR-19 read the feast alone from 2026-12-23 until it was withdrawn on 2026-12-27) |
| **Birth of the Virgin on a Friday after the Assumption (2023-09-08)** | the feast's four | — | the feast's four, then the day's pair (the print's rubric) |

The Annunciation canon puts the feast's readings at Midday («Սաղմոս եւ Գիրք եւ Աւետարան՝
առաւօտեանն է», p487.005–006); the Presentation's has no sentence for a weekday. The engine
agrees with Etchmiadzin on the first two. On the Birth of the Virgin it agrees with
Antelias's readings; Etchmiadzin reads the Birth alone (2020, 2025). On the Presentation of
the Virgin it agrees with Antelias and with Etchmiadzin 2025, which reads the feast at the
morning office and the day's pair at Midday.

The engine lists the feast's readings first and the day's after, as the offices run: the
morning, then Midday. Antelias lists the day's pair first; the readings are the same.

The print has a rubric for this. Both the Birth of the Virgin's canon and the Conception's
set the feast's four in the morning office (p527.071–080; p546.004–012) and close the
Midday hour with «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book"
(p527.084–086; p546.015–017), «աւուր» being the print's word for the day's own readings as
against a feast's (p487.022–023, p487.029–030, p463.004–005).

The rubric reaches every weekday the feast can fall on. In the Holy Cross fast, which
follows the Birth canon with its own pair for each weekday (p528.006–037), Antelias prints
the pair with the feast (2020–2022, 2025). Etchmiadzin 2020 prints the rubric on 2020-09-08,
naming the Book and the Gospel, and then cites the feast's four: it reads "the day's Book"
as the feast's own (`../sources/unresolved-conflicts.md` §10). On the Presentation of the
Virgin, in Advent's first week, Antelias reads the pair too, and so does Etchmiadzin 2025. The running Wednesday and Friday of Advent and after the
Assumption (keyed `AdvFer` and `AsFer`) are set out in the print the same way, inside
numbered weeks, each with its own Midday set in the same form as the Holy Cross fast's
weekdays (the Friday after the Assumption, p527.042–047, beside the Holy Cross fast's
Friday, p528.032–037). St. James of Nisibis's fast, introduced as a named fast «… բայց
տօնք լինին» (p546.022–023), falls in that sequence: every Wednesday December 9 is its third
day, and its pair is p546.051–056; the Advent Friday's is p545.054–059. Nothing in the
print carries a displaced Wednesday or Friday set forward.

**The calendars depart from the print** on the running Wednesday and Friday. They read the
feast's four alone, with no rubric for the day's readings, on every such day they print:
the Conception on 2020-12-09 (Wednesday; Antelias and Etchmiadzin) and 2022-12-09
(Friday; Antelias), and the Birth of the Virgin on 2023-09-08 (Friday; Antelias).
Etchmiadzin 2020 prints the rubric in the Holy Cross fast and not on 2020-12-09.
Etchmiadzin 2025 also lists the feast's four alone on 2025-09-08, in the Holy Cross fast.
These are recorded as calendar practice (`oratsoyts-errata.md`), and the engine serves the
print: the feast's four, then the day's pair, on every Monday to Friday, except December 9
on a Monday or Tuesday (saints' days of St. James of Nisibis's fast, p546.022–023) or on a
Thursday (outside the fast, the Thursday after the Second Sunday of Advent, the Fathers of
Egypt's day, p545.036)
(`validated-composite`, as in 2.2.0). On those days and on a Saturday (December 9
on a Monday, Tuesday, Thursday or Saturday; September 8 and November 21 on a Saturday; 521
days in 1924–2532) the engine serves the feast alone. The rubrics are unconditional
(p527.086, p546.017; the Presentation of the Virgin's «Սաղմոս, գիրք եւ աւետարան, ըստ
աւուր պատշաճին», p543.038–041); the Second Volume's December 9 rows drop the saints' names
(p563.076, p561.060), and IR-12's scope excludes these days. It is registered as inferred
rule IR-18 (adopted 2026-12-22; `../sources/inferred-rules.md`); on those days the Midday
reads the feast's readings again, by inferred rule IR-26 (adopted 2026-12-27), which changes
no reading. The Conception on a Wednesday was served alone from 2026-12-23 by inferred rule
IR-19, after both 2020 calendars, Etchmiadzin 2015, the Companion and the Ճաշոց; IR-19 was
withdrawn on 2026-12-27 (decision 13), and the Wednesday again reads the feast's four, then
the Wednesday's pair. On a Sunday the Sunday's three follow the feast's four: December 9 on the Third
Sunday of Advent (2001, 2007, 2012, 2018) and September 8 on the Barekendan of the Holy
Cross fast (2002, 2013, 2019, 2024). Inferred rule IR-8, which followed the calendars on
the running Wednesday and Friday (11 days in 2001–2027, 227 in 2001–2532), was adopted on
2026-12-10 and withdrawn on 2026-12-11 (decision 11).

**Later checks (2026-12-21 to 2026-12-23).** The comparison above covers the seven
editions. For the questions of this section the maintainer's other editions were read as
well: Antelias 2024, Etchmiadzin 2013–2019 and 2022–2024, and Constantinople 2021, and Antelias 1967
(which cites no readings on the pages read, so its four test days are recorded as uncited in
`../sources/calendar-checks.md`). The results, by day type,
are in `../sources/unresolved-conflicts.md` §13; Etchmiadzin's reading of the rubric is in
§10 there, and the Saturdays and saints' days are in IR-18. They bear out this section:
- Etchmiadzin reads the feast alone on every fast weekday where the print is silent (5
  cited days, 3 uncited). Where a canon keeps the day's readings it reads the feast alone
  on 17 of 19 cited days. The two exceptions are November 21 in 2024 and 2025: the feast's
  readings at the morning office, the day's pair at the Liturgy.
- Antelias 2024 keeps the day's pair beside the feast on 2024-02-14 (a Wednesday of Lent,
  where the print is silent) and 2024-11-21, the day's first.
- Etchmiadzin 2016-12-09 and 2022-12-09 (Fridays) and 2015-12-09 (a Wednesday) print the
  feast's four alone. 2023-09-08 (a Friday) prints the rubric, then the feast's four.
- Constantinople 2021-09-08 (a weekday of the Holy Cross fast) reads the feast at the
  morning office and, after the rubric, the day's pair at Midday, as the engine does; so
  does its 2021-11-21 (a Sunday), with the Sunday's three. Its 2021-12-09 (a Thursday)
  prints the rubric uncited, against IR-18 (reviewed 2026-12-23, IR-18 kept). Details in
  `../sources/unresolved-conflicts.md`, the note under the departures table.

### 5.5 The Apostles James and Simon on September 2

2023-09-02: Antelias reads Wisdom 1.1–7; Jeremiah 16.16–21; Acts 1.12–14; Mark 6.7–13,
under a rubric naming the Tuesday of St. James's fast. The Second Volume says so on every
September 2 that keeps the two apostles apart from Thomas: «Զգիրք և զաւետարանն սուրբ
Յակոբայ պահոց երեքշաբաթի աւուրն կարդա», "read the Book and the Gospel of the Tuesday of
St. James's fast" (p567.068–071; the same at p583.018–021, p598.023–026, p613.042–045,
p631.043–046). The Tuesday of the Nisibis fast is Cornelius the Centurion and Simeon the
Relative of Christ (p546.037), whose readings the engine serves on that Tuesday (Wisdom 1.1–7; Jeremiah 16.16–21; Acts 1.12–14; Mark 6.6–13).

The engine instead reads the canon the two share with Thomas (Wisdom 9.13–10.3; Micah
7.18–20; 1 Corinthians 12.28–13.3; John 20.24–31; p525.053–065), as the reference site
does. **The engine was wrong here, against an explicit rubric.** Three days in 2001–2027
(2006, 2017, 2023). **Corrected 2026-12-10** (decision 2):
`dev/source_corrections.apply_james_and_simon_readings`. The same holds on every later
September 2 the table serves for the two apostles.

### 5.6 The Assumption's compiled Song of Songs

The print's reading is compiled («Քաղուածոյ է», p523.019–022): Song 4.9–15 and then «Ը. 14.
Տէր արար զքեզ … անտխեղծ», read on the image. That second piece is not the verse the KJV
numbers 8:14. It is in the appendix the Armenian Bible carries after 8:14: the 1895 text on
arak29 numbers it as a second "8:6", after 8:14 «Փախիր». Antelias (all five years, on the
feast and its fourth and seventh days) and Etchmiadzin 2020 (on the seventh day) print «Երգ
4.9–15, 8.14». Etchmiadzin prints 4.9–15 alone on the feast itself in 2020 and 2025, as the
engine does on all of these days.

The engine's reading is short of the print's. It cannot be written as "Song of Solomon
8.14" without pointing an English reader to the wrong verse. The same appendix explains
Antelias's «Երգ 8.14–24» on the virgins' days (the print's «Ը. 14 … վ. 24. անտխեղծ»,
p544.027–028), against the engine's 8.14.

The witnesses:

- **The 1895 Grabar text (arak29)** prints six verses after 8:14, numbered a second 8:1–6.
  «Տէր արար զքեզ … անտխեղծ» is the sixth.
- **Nor Ejmiatsin** ends the chapter at 8:14 «Փախի՛ր» and has no addition. **The KJV** has
  none either.
- **The print** cites the addition as part of chapter 8. On the Assumption, «Ը. 14» opens on
  the sixth verse of the addition. On the virgins' days, «Ը. 14 … վ. 24» runs from 8:14
  through the end of the addition. Its "24" implies a numbering that continues the chapter
  past 14, which none of our Bibles shows (8:14 and six verses would end at 20).

Decided 2026-12-10: recorded now, and served in 3.0.0 under its own name, with the 1895
numbering and no KJV alignment (decisions 4 and 7) (served as the Song's chapter 9
instead; maintainer 2026-12-21, decision 7).

## 6. Decisions (2026-12-10; decisions 10 and 11, 2026-12-11; 12, 2026-12-23; 13, 2026-12-27)

1. **Ezekiel 34.20–27 → 34.23–27 for David and James.** The print gives «ԼԳ. 23» with the
   explicit of 34:27; «Այսպէս ասէ տէր» is the print's opening formula for a prophet, not
   the words of 34:20 or 34:23 (at the printed number the verse lacks it 28 times in 38),
   so the numeral 23 decides. 34:23 is "my servant David", on David's feast. **Corrected**:
   `CITATION_CORRECTIONS`; 27 days in 2001–2027, in every year from 1924 onward.
2. **James and Simon on September 2 read the Tuesday of St. James's fast**, as the Second
   Volume says. **Corrected**: `apply_james_and_simon_readings`; 2006, 2017, 2023 in
   2001–2027, in every year from 1924 onward that the table serves.
3. ~~The Conception on an Advent Wednesday or Friday: the feast's four alone~~, adopted as
   inferred rule IR-8. **Superseded by decision 11.**
4. **The Song of Songs addition.** Recorded (5.6); handled in 3.0.0 (decision 7).
5. **IR-2.** Kept. Antelias 2020–2022's practice (where the edition has the row; 2021 and
   2022 not on every joined day) is recorded in its write-up as a counter-precedent. It was first described as dropped by the publisher; that was corrected
   on 2026-12-23, since Antelias 2024 and Constantinople 2021 read the second canon's Gospel
   (5.1).
6. ~~The Birth of the Virgin on a Friday after the Assumption: the feast's four alone~~,
   IR-8 extended to September 8. **Superseded by decision 11.**
7. **How 3.0.0 cites the addition.** Decided: as the engine already serves the Song of
   Azariah ("Daniel 3.1-23, Azariah. 1-68"), the one other passage with no KJV
   counterpart. "Song of Solomon, Armenian addition 6" on the Assumption and its fourth
   and seventh days; "Song of Solomon 8.14" with "Song of Solomon, Armenian addition 1-6"
   on the virgins' days. The verses are numbered as the 1895 text numbers them, the only
   witness that has them; the reference has no KJV alignment, and a note says: "after
   8:14 in the Grabar Bible; printed as Ը. 14; not in the KJV or Nor Ejmiatsin". Nothing
   changes before 3.0.0. Served from 3.0.0 (`docs/sources/print-serve.tsv`, issue #79) as
   the Song's chapter 9, not under a name of its own (maintainer, 2026-12-21): "Song of
   Solomon 4.9-15, Song of Solomon 9.6" on the Assumption days, and "Song of Solomon 8.14,
   Song of Solomon 9.1-6" on the virgins' days of p509.024 (Nune and Mane) and p537.013
   (Thecla, Barbara and Pelagia, whose «վ. 14» closes on the addition's last words) as
   well as p544.027. The Ճաշոց (read 2026-12-22) reads the same on the Assumption days and
   for Thecla and for Juliana and Basilla; for Nune and Mane it reads otherwise, and the
   print's clear citation is served (`chashots.md` §1a).
8. **The Conception on a Sunday** (2001, 2007, 2012, 2018) keeps the Third Sunday of
   Advent's three readings after the feast's, until a calendar for one of those years
   says otherwise.
9. **James and Simon, Mark 6.6 or 6.7.** Antelias 2023 begins the Gospel at 6.7, the
   engine at 6.6, the Tuesday's own citation and the print's number («Մարկ. Զ. 6»,
   p546.049). The 3.0.0 print pass serves the print's number, so 6.6 stands.
10. **The Birth of the Virgin in the Holy Cross fast** keeps the fast day's pair after the
    feast's four, as the engine serves it (decided 2026-12-11), on the canon's Midday
    rubric (p527.084–086). Etchmiadzin 2020 quotes the rubric and Antelias prints the pair;
    Etchmiadzin 2025's feast-alone listing is calendar practice (5.4).
11. **IR-8 withdrawn** (2026-12-11), under the principle that the package interprets and
    serves the 1915 Տօնացոյց and other sources clarify it only where it is unclear or
    mistyped, never contradict it. The canons' Midday rubric (p527.084–086, p546.015–017)
    is clear and reaches the running Wednesday and Friday, so the Conception and the Birth
    of the Virgin read the feast's four and then the day's pair on every Monday to Friday,
    except December 9 on a Monday or Tuesday (saints' days of St. James of Nisibis's fast,
    p546.022–023) or on a Thursday (outside the fast, the Thursday after the Second Sunday
    of Advent, the Fathers of Egypt's day, p545.036),
    as 2.2.0 did. (On those days and on a Saturday the engine serves the feast
    alone: inferred rule IR-18, adopted 2026-12-22.) The four calendar entries that print the feast alone are recorded as practice
    that departs from the print (`oratsoyts-errata.md`). The classical Ճաշոց's Conception
    rubric (printed p. 344) excepts Wednesday; the maintainer ruled on 2026-12-13 that it
    does not override the Տօնացոյց, so the pair is kept on a Wednesday December 9, and the
    disagreement is recorded as an open question (`docs/sources/unresolved-conflicts.md`;
    `docs/sources/inferred-rules.md`, IR-8).
12. **IR-19 adopted** (2026-12-23): the Conception on a Wednesday is read alone, reversing
    decision 11 for that day only. The Տօնացոյց does not name the Wednesday, and the
    calendars (Antelias and Etchmiadzin 2020, Etchmiadzin 2015), the Companion and the
    Ճաշոց's rubric all read the feast alone; the maintainer judged that agreement to speak
    louder than the print's silence. The Friday keeps the pair (`unresolved-conflicts.md`
    §8). **Withdrawn by decision 13.**
13. **IR-19 withdrawn** (2026-12-27), restoring decision 11 on the Wednesday. The
    maintainer follows the print's unconditional rubric «Եւ ապա զաւուր գիրքն կարդա»
    (p546.015–017) and the Mother See's latest edition, Etchmiadzin 2026, which prints the
    Wednesday's pair at the Liturgy on 2026-12-09 (9.4). The day keeps its readings, and the
    Wednesday reads as the Friday does (`unresolved-conflicts.md` §8). Etchmiadzin 2015 and
    2020, Antelias 2020 and 2026, the Companion and the Ճաշոց's list read the feast alone
    (Antelias 2026-12-09, read after the decision, is the day Etchmiadzin 2026 reads the
    pair: the two 2026 calendars split, section 10.3); that disagreement is recorded against
    the served reading (`unresolved-conflicts.md` §7,
    `oratsoyts-errata.md`). The engine serves the feast's four, then 2 Thessalonians 2.1–16
    and Luke 14.25–27 (p546.051–056), `validated-composite`, as 2.2.1 did (88 days in
    1924–2532).

The rest needs no change: the calendars' departures and misprints (section 4 and
`oratsoyts-errata.md`), the Barekendan Sundays, the joined Saturday before Advent, and the
Annunciation and the Presentation on weekdays.

## 7. What this check cannot see

- **Readings the engine adds.** The calendars list the Liturgy only and the engine serves
  every office, so an extra engine reading is not a disagreement by itself. The question
  behind decisions 3 and 11 was found by reading the feast-in-a-fast days one by one, and
  decision 6 only because the same day also differed on a span. Every day whose engine `Source` is a composite has since been
  read against both calendars. `Services` now says which office each reading belongs to,
  so the Midday ones can be compared with the calendars (next bullet).
- **Years and year types.** Twenty calendars, thirteen years (2013–2016, 2019–2027). The
  year types they do not cover are still checked against the print only. Of the
  maintainer's other editions, Etchmiadzin 2017 and 2018 cite no readings (all 365 days
  of each parse, with tones, and none has a citation), Antelias 1967 cites none on the
  pages read, and Constantinople 1829 and 1836 are not compared.
- **Readings the engine serves at Midday that no calendar prints.** There are 198 groups
  of them across the seventeen editions, and they are not classed. A sample was followed,
  and every group in it is already decided: by IR-5, the keep-readings rule (the virgins
  Nune and Mane's Song of Songs 3.1-4, kept beside the chapter-9 addition, decision 7),
  IR-24, the Barekendan pattern (5.2, 8.5), or Great Week, whose days have no Midday
  Liturgy to print. Most groups printed in one edition only (single fast days of the
  Holy Cross and Advent fasts, for example) were not followed. Etchmiadzin 2026 and 2027
  add three groups the seventeen do not have, each decided by the print: the Annunciation's
  day in the Fifty Days (2027-04-07, the Resurrection's Midday, p487.037–038), the Birth of
  the Virgin on a Wednesday of the Holy Cross fast (2027-09-08, the day's pair, decision 10)
  and the Presentation of the Virgin on a Sunday (2027-11-21, the Sunday's three, the
  canon's «ըստ աւուր պատշաճին», p543.038–041) (section 9.3). Antelias 2026 adds three
  more, none of them a new question: Gordius's set on 2026-01-22 (IR-24), and two that are
  the other side of a calendar's slip, Titus 1.1-11 on 2026-02-08 (printed «Ա.Տմ») and
  Hosea 14.6-8 on 2026-11-23 (printed with the print's misprint «ԺԳ», section 10.1).
- **Etchmiadzin's weekdays.** It prints no readings on days without a Liturgy, so Antelias
  is the only calendar for most weekdays.

## 8. The ten further editions (#117)

Etchmiadzin 2013, 2014, 2015, 2016, 2019, 2022, 2023 and 2024, Antelias 2024 and
Constantinople 2021 were compared as the first seven were (section 1), and every difference
was taken back to the print. Each is classed, with the first seven's, in
[`oratsoyts-classes.tsv`](oratsoyts-classes.tsv), one row per difference;
`dev/oratsoyts_cross_edition.py` applies it to every edition and writes
[`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md), which gives for each difference
the print's line, the engine's reading, and what each edition prints. The
tool exits 1 on a difference with no row, so the record covers every item. Each edition's
list is in [`oratsoyts-errata.md`](oratsoyts-errata.md).

The classes: the engine's error; a Տօնացոյց misprint the calendar copies (the engine serves
the registered correction); a misprint in the calendar; the publisher's own reading (a span
it prints every year, or a departure from the print's rubric); a question the print does
not settle; and, not a disagreement, the same reading in another numbering.

**No difference is the engine's.** In every row the print decides for the engine's reading,
or does not decide (8.5, 8.7), or the engine follows a decision already recorded. Nothing
here changes what is served.

### 8.1 By edition

Days, each counted once for every class its citations show (a day can show two), from
the generated table's "Days by edition and class":

| Edition | Calendar misprint | Copies a Տօնացոյց misprint | Publisher's reading | Question | Another numbering | Disagreeing days |
|---|---:|---:|---:|---:|---:|---:|
| Etchmiadzin 2013 | 12 | 1 | 5 | 0 | 9 | 26 |
| Etchmiadzin 2014 | 13 | 1 | 4 | 0 | 11 | 27 |
| Etchmiadzin 2015 | 16 | 1 | 9 | 1 | 8 | 33 |
| Etchmiadzin 2016 | 4 | 2 | 7 | 0 | 9 | 22 |
| Etchmiadzin 2019 | 3 | 1 | 4 | 0 | 5 | 13 |
| Etchmiadzin 2022 | 2 | 0 | 6 | 0 | 6 | 14 |
| Etchmiadzin 2023 | 1 | 0 | 6 | 0 | 5 | 12 |
| Etchmiadzin 2024 | 2 | 0 | 5 | 0 | 5 | 12 |
| Antelias 2024 | 7 | 5 | 16 | 2 | 33 | 59 |
| Constantinople 2021 | 12 | 17 | 2 | 5 | 29 | 61 |

Constantinople 2021 also prints one rubric among its citations («Սղմ. 87 լման ասել», Psalm
87 said whole). Tones agree on every day but two of Antelias 2024: 2024-05-01, ԳԿ for ԴԿ
(the Monday's tone again; Etchmiadzin 2024 has ԴԿ), and Saturday 2024-11-23, ԳՁ for ԳԿ, the
Friday's tone repeated as in Antelias 2023 and 2025 (4.2).

### 8.2 Which editions share a text

- **Etchmiadzin 2013–2015 are one text.** The same slips recur in all three: Colossians
  «2.8-3.7» for 3.17, Luke «1.26-28» for 1.38, Luke «11.20-32» for 11.29, Matthew
  «16.3-19» for 16.13, Isaiah «19.8-19» for 9.8-19 (p525.085), «Ա. Կր. 11.25-30» for 1
  Cor 1.25-30 (p517.043), and Antelias's Isaiah 54.1-14. Etchmiadzin 2014 and 2015 print 2013's
  Annunciation readings on New Sunday (2014-04-27, 2015-04-12): 2013's New Sunday was April 7.
- **Etchmiadzin 2016 was revised**, and 2019–2027 continue it (2026 and 2027: 9.2): the slips above are gone,
  and new spans appear that every later edition keeps (Isaiah 22.15-24 and 22.20-24 for the
  print's «վ. 25», p540.067, p507.076; Luke 8.49-56; Romans 8.31-10.4). Romans
  13.11-14.26 (Nor Ejmiatsin's numbering of the print's verses: in the 1895 Bible 14:25
  ends «…ամէն», the print's «վ. 25», p466.064) and Luke 13.25-14.32 come in with 2022.
- **Antelias 2024 is the 2020–2025 text**: the same spans and the same misprints, year by
  year (`oratsoyts-errata.md`). Antelias 2026 is that text revised: 31 of its citations are
  printed in no earlier Antelias edition (section 10.2).
- **Constantinople 2021 cites the print's own numbers**, its misprints included (8.3).
- Isaiah 1.2-15, for the print's «Ա. 1» (p509.080), is printed by every edition that has the
  day, all three publishers: the calendars begin at the incipit's words; the engine keeps
  the print's number, heading verse and all (decided 2026-12-11).
- 1 Cor 12.5-11, the print's misprint «ԺԲ. 5» (p537.057), is copied by every Antelias
  edition to 2025, Etchmiadzin 2013–2020 and Constantinople 2021; Etchmiadzin 2022–2027 and
  Antelias 2026 print 12.4-11, as the engine serves.

### 8.3 Constantinople 2021 copies the Տօնացոյց's misprints

Seventeen of Constantinople 2021's citations are the print's numbers where
`tonatsooyts-errata.md` registers a misprint and the engine serves the correction:
Hebrews 12.17-27 (p459.015), 1 Thess 4.12-18 (p459.026), Job 6.13-7.13 (p467.036),
2 Cor 6.1-18 (p468.054), Job 38.1-39.36 (p469.036), Isaiah 8.5-10 (p469.091), Job 21.1-24 (p470.084), Matthew
20.29-21.47 (p472.001), 2 Tim 3.10-16 (p511.010), 1 Cor 1.1-6 (p516.074), «1 Cor 13.18-25» for 14.18 (p519.082), 1 Cor 15.20-32 (p520.004),
2 Cor 1.1-12 (p525.088), Romans 8.10-26 (p536.050), 1 Cor 12.5-11 (p537.057), Luke 8.40-47
(p541.036) and Wisdom 9.12-10.2 (p542.045). Its 1 Sam 15.34-16.13 (p518.016) is the
print's own citation too, but no misprint: the engine serves it as the Ճաշոց's two
excerpts, 15.34-35 and 25.1 (inferred rule IR-21), and it is classed `numbering`, as the
Genesis beside it is (2026-12-30). The edition was set from the 1915 book, or from
a calendar that was. It is no evidence against the corrections: each of the seventeen was made because the
print's own words, or the Bible, contradict its number. The last registered is Luke
8.40-47 (#150: the words close 8:48, and the Ճաշոց reads to 8:48); Constantinople's «47»
repeats the print's numeral and adds nothing against it.

Antelias copies five of the print's misprints in 2020–2025 (1 Cor 12.5-11, Job
38.1-39.36, Isaiah 8.5-10, p469.091, Mark 10.28-33, p535.053, and «Ա. Պտ 2.9-15» for 2 Peter, p461.066, in 2024);
Etchmiadzin two (1 Cor 12.5-11 to 2020; Luke 10.21-23, p537.090, in 2016). Every Antelias
edition also prints the print's 1 Sam 15.34-16.13, classed `numbering` (IR-21, above).
Antelias 2026 copies three it did not copy in 2020–2025, 2 Tim 3.10-16 (p511.010), Luke 4.14-23 (p516.093) and Hosea 13.6-8 for
14.6-8 (p544.029). It no longer copies 1 Cor 12.5-11, Job 38.1-39.36, Isaiah 8.5-10 or Mark 10.28-33
(section 10.2).

### 8.4 The Sundays after the Transfiguration (Etchmiadzin 2013, 2015, 2016)

After the Third Sunday after the Transfiguration (p518.050), the print gives the later
Sundays the Sundays after the Nativity octave, by how many the year has (p519.041–049):
with four, the fourth reads the Second Sunday after the octave (p460.012); with five, the
fourth and fifth read the Second and Third (p460.031); with six, the fourth, fifth and
sixth read the First (p459.077–090), Second and Third. Etchmiadzin 2013 (07-28, 08-04),
2015 (08-02) and 2016 (07-24, 07-31) read the six-Sunday arrangement in years of four or
five: Isaiah 54.1-13, 1 Tim 1.1-11, John 2.1-11, then Isaiah 58.13-59.7, 1 Tim 4.12-5.10,
John 3.13-21. Etchmiadzin 2014 and 2019–2027, every Antelias edition and Constantinople
2021 follow the print where they print these Sundays (Antelias and Etchmiadzin 2024 on
07-28 and 08-04, Constantinople on 08-01, Etchmiadzin and Antelias 2026 on 08-02, and
Etchmiadzin 2027 on 07-25 and 08-01), as the engine does. A departure from a clear
rubric, given up after 2016; no change. (Etchmiadzin 2015's 08-02 also has «Յհ. 1.1-11» for
John 2.1-11.)

### 8.5 Barekendan Sundays (section 5.2, in Etchmiadzin too)

Section 5.2's pattern, a numbered Sunday's readings on a Barekendan with the Barekendan's
hymns, is Etchmiadzin's as well, in some editions:
- the Holy Cross fast: the Fourth Sunday's readings (p526.090–p527.006) in Etchmiadzin 2014
  (09-07) and 2015 (09-06); Etchmiadzin 2016, 2020, 2022, 2023 and 2025 read the
  Barekendan's (5.2), and so does Constantinople 2021 (09-05);
- the Nativity fast: the Fifth Sunday of Advent's (p547.081–089) in Etchmiadzin 2022
  (12-25) and 2023 (12-24);
- the Catechumens' fast: Etchmiadzin 2015 reads the Second Sunday after the Nativity's
  (p460.012) on its Barekendan, 01-25, not the Barekendan's own proper (p462.038–049:
  Isaiah 61.10-62.9; 2 Tim 2.15-26; John 6.15-21), and the next two Sundays run on (02-01
  the Third Sunday's, 02-08 the Sunday after St. Sargis's, p464.026).

Two more are slips, not the pattern: Etchmiadzin 2014 prints on its Barekendan (02-09) the
following Sunday's readings, printed again on that Sunday (02-16); Antelias 2024 prints the
pre-fast proper (p549.025–032) on the Fifth Sunday of Advent (12-22) as well as on its own
day (12-29). The engine follows the print, as before; no change.

### 8.6 Joined saints' days (IR-2, issue #136)

Every day in the ten editions whose name joins two canons, «A, — and B», and that prints
readings:

| Day | Edition | Readings printed | Engine |
|---|---|---|---|
| Anton, — and Tryphon, Barsauma, Onophrius (01-18) | Etchmiadzin 2014 | Anton's four (Proverbs 21.15-24; Isaiah 19.19-21; Hebrews 11.32-40; Matthew 10.37-42) | the same |
| | Constantinople 2021 | Anton's books, Tryphon's Gospel John 9.39-10.10 (p461.069) | Anton's four |
| Athanasius and Cyril, — and Gregory the Theologian (08-01) | Etchmiadzin 2015 | the first canon's four (Proverbs 11.2-11; Isaiah 61.3-7; Hebrews 13.7-9; John 16.33-17.8) | the same |
| Nicholas, — and Gregory the Wonderworker, Nicholas and Myron (12-05, a Saturday) | Etchmiadzin 2015 | the second canon's whole set (Wisdom 10.9-12; Malachi 2.5-7; 1 Peter 5.1-7; John 10.11-16; p544.001–013) | Nicholas's three (Ezekiel 3.16-19; 2 Tim 3.10-15; John 10.11-16; p545.060–071) |
| Cyricus and Julitta, — and Gordius (07-29) | Antelias 2024 | Cyricus's books, Gordius's Gospel Luke 21.12-19 (p461.092) | both sets (IR-24) |
| Vahan of Goghtn, — and Eugenia (07-30) | Antelias 2024 | Vahan's books, Eugenia's Gospel Luke 12.32-40 (p462.011) | Vahan's four |
| Vahan of Goghtn, — and Gordius (08-02) | Constantinople 2021 | Vahan's books, Gordius's Gospel Luke 21.12-19 | both sets (IR-24) |
| Hipparchus, — and Severianus (10-29) | Antelias 2024 | Hipparchus's four, his Gospel cited «Յհ 10.21-24» for Luke | Hipparchus's four |
| Abraham and Khoren, — and Cosmas and Damian, and Astvatsatur (11-18) | Constantinople 2021 | the first canon's books, Astvatsatur's Gospel Matthew 10.16-22 (p548.018) | the first canon's four |
| Juliana and Basilla, — and Abraham and Khoren, and Cosmas and Damian (11-25) | Antelias 2024 | Juliana's four (Song 8.14 with the addition; Hosea 14.6-8; 2 Cor 6.16-7.1; Luke 8.1-3) | the same |
| Juliana and Basilla, — and Indes and Domna (11-29) | Constantinople 2021 | Juliana's books, Indes's Gospel John 15.17-25 (p547.057) | Juliana's four |
| Gennaro and Mercurius, — and Jacoc and Themistocles (12-02, 12-06) | Antelias 2024 | Gennaro's books, «Ղկ 12.12-19» (Gennaro's Luke 21.12-19 misprinted, as in 2023 and 2025; or Jacoc's Luke 12.2-9) | Gennaro's three |
| | Constantinople 2021 | Gennaro's books, Jacoc's Gospel Luke 12.2-9 (p545.028) | Gennaro's three |
| Ignatius, Addai and Maruthas, — and Theopemptus (12-20) | Constantinople 2021 | the first canon's books, Theopemptus's Gospel Matthew 10.26-33 (p547.037) | the first canon's four |

So, for #136:
- **Constantinople 2021 reads the last-named canon's Gospel with the first canon's books
  on every joined day of its year** (six), with no exception.
- **Antelias 2024 does so on two of five** (Cyricus, Vahan), reads the first canon's set on
  two (Hipparchus, Juliana), and is ambiguous on the fifth (Gennaro).
- **Etchmiadzin never reads the second canon's Gospel.** On January 18 it reads Anton's
  set (2014, as 2020 and 2025, 5.1), on August 1, 2015 the first canon's. Its one departure
  is the other way: on December 5, 2015 it reads the second canon's whole set, the joined
  Saturday's, where its 2020 edition (and its 2026 one, IR-2's write-up) reads Nicholas's,
  as the engine does. The print names Nicholas first in every section with a December 5
  Saturday but Ս (p559.070, p575.024, p590.016, p605.021). A question the print does not
  settle (which canon a joined day reads); Etchmiadzin's own editions disagree.

Antelias 2026 (section 10.4) reads the first-named canon's set on every joined day it
prints: Anton's four on 01-19, Cyricus's five on 01-22 (without Gordius's Gospel), the
first canon's four on 08-01, Eugenia's four on 08-03, Hipparchus's four on 10-27 (his
Gospel again cited «Յհ» for Luke) and Nicholas's three on Saturday 12-05.

IR-2 is kept as adopted. This was the evidence for #136, decided 2026-12-25: IR-2 is
kept, following the Mother See (IR-2's write-up in `../sources/inferred-rules.md`).

### 8.7 The first days of the Nativity fast

The print gives the fast its first, second, third and fourth days' readings and the
Friday's (p549.033–064). The engine counts the days from the first weekday of the fast, after
the last Sunday of Advent and any saints' day the Second Volume keeps there (Monday,
December 29, 2014 was James and John's; Monday and Tuesday, December 28 and 29, 2015, Peter
and Paul's and James and John's). Where January 1
falls in the fast, Etchmiadzin prints its Liturgy:

| January 1 | The fast's day | Engine | Etchmiadzin | Antelias, Constantinople |
|---|---|---|---|---|
| 2013, a Tuesday | second | second | 2013: second | — |
| 2014, 2020, 2025, a Wednesday | third | third | third | Antelias 2020, 2025: third |
| 2015, 2026, a Thursday | third | third | 2015, 2026: third | Antelias 2026: third |
| 2016, 2027, a Friday | the Friday | Friday's | 2016, 2027: the third day's | Antelias 2021, Constantinople 2021 (a Friday too): Friday's |
| 2019, a Tuesday | second | second | 2019: the first day's | — |
| 2024, a Monday | first | first | (no readings) | Antelias 2024: first, then second, third, fourth |

Etchmiadzin 2013 and 2019 disagree with each other in the same week (2019 is classed as the
calendar's misprint), and 2016 reads the third day's on the Friday the print gives its own.
Etchmiadzin 2027 does the same in the same week (section 9.2), so 2016's entry is no slip:
since 2026-12-26 both are classed as the publisher's own reading. No change.

### 8.8 Days the print predates or leaves to the calendar

- **The Genocide martyrs, April 24** (canonized 2015). Etchmiadzin 2015 prints Acts 4.13-31,
  James 1.13-27 and Matthew 5.1-12: the Fifth day of Easter's readings (p485.062–075),
  which fell on April 24 in 2014, and which the 2013–2015 text carried to 2015's April 24
  (8.2). No other edition reads them for the martyrs. Antelias 2025's April 24 is itself
  the Fifth day of Easter, and Antelias 2020, 2024 and 2026 and Etchmiadzin 2019 print the
  day's Eastertide readings, as the engine serves. Classed as the calendar's misprint (another
  day's readings); no change.
- **The Annunciation in the Fifty Days.** The print reads the resurrection's books and
  Gospels at Midday and in the evening (p487.037–038), and the engine serves the feast's
  readings and the day's. The editions print one or the other or both, and each is within
  the engine's: Etchmiadzin 2013 (New Sunday), 2015 (Easter Tuesday) and 2016 (the twelfth
  day) the feast's, Etchmiadzin 2024 (New Sunday) the day's, Antelias 2024 both. Not a
  disagreement.
- **The Presentation on a Lenten Wednesday** (Antelias 2024-02-14): the day's pair with the
  feast's four, already recorded (`../sources/unresolved-conflicts.md` §4).
- **Constantinople 2021's four rubric-only days** (07-12, 07-13, 09-26, 10-24), which say
  the day's book and Gospel are the morning's: nothing to compare.
- **IR-16.** No new edition is precedent for it (in 2023, April 7 is Great Friday).

### 8.9 Decisions

None. No difference is the engine's error, and no print misprint the engine follows turned
up. The questions this check leaves open are recorded in
[`unresolved-conflicts.md`](../sources/unresolved-conflicts.md) (UC below):
- which canon a joined saints' day reads (8.6): decided 2026-12-25, IR-2 kept (issue #136;
  IR-2's write-up in `../sources/inferred-rules.md`, and UC row 15);
- how the first days of the Nativity fast are counted (8.7; Etchmiadzin 2016 and 2019, and
  2027, 9.2):
  UC §15;
- the Genocide martyrs' readings on April 24 (8.8): UC §16;
- the Annunciation in the Fifty Days (8.8; the editions split between the feast's
  readings, the day's and both): UC §17;
- Etchmiadzin 2013–2016's Sundays after the Transfiguration (8.4): UC §18;
- the Barekendan Sundays (8.5, 5.2), practice that departs from the print's rubric: UC §19;
- Constantinople 2021's rubric-only days (8.8): UC §20. It cites the morning readings the
  engine serves, and at Midday the print's rubric to read them again.

Issue #117's other items: Exodus 15.22 is settled by the Ճաշոց; Obadiah 1.20 (p518.091) is
settled (the print's number, read as the 1895 base 1:21); issue #103 is closed by IR-24.

## 9. Etchmiadzin 2026 and 2027

The Mother See's Օրացոյց for 2026 and for 2027 were compared as the others were (section
1), on 2026-12-26, and every difference was taken back to the print. For 2027 the edition
is the only witness to hand: sacredtradition.am publishes nothing for that year, and no
other calendar for it is in hand. Each difference is classed in
[`oratsoyts-classes.tsv`](oratsoyts-classes.tsv), laid out with the other seventeen
editions in [`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md) (columns E26 and
E27), and listed by edition in [`oratsoyts-errata.md`](oratsoyts-errata.md).

**No difference is the engine's error by the print.** One day came closest: on 2026-12-09
the edition reads what the print's rubric reads, and the engine, by inferred rule IR-19,
did not (9.4). The maintainer withdrew IR-19 on 2026-12-27 (decision 13), and the day now
agrees with the engine.

### 9.1 By edition

Days, each counted once for every class its citations show, from the generated table's
"Days by edition and class":

| Edition | Calendar misprint | Copies a Տօնացոյց misprint | Publisher's reading | Question | Another numbering | Disagreeing days |
|---|---:|---:|---:|---:|---:|---:|
| Etchmiadzin 2026 | 1 | 0 | 5 | 0 | 6 | 12 |
| Etchmiadzin 2027 | 1 | 0 | 6 | 0 | 6 | 13 |

Tones agree on every day of both years, and every day parses. 2027 sets a space for the
chapter's point in the seven citations of 2027-11-21 («Ղուկ. 1 39-56»); the checker now
repairs and reports that slip (`tests/test_verify_oratsoyts.py`), and the day is within the
engine's readings. Each edition prints one rubric among Great Thursday's citations (the
«Խրատ» of St. John), and 2027-08-22 sets a line for the Catholicos's birthday before its
Gospel, which the checker drops as a label.

In 2027 the edition agrees with the engine, exactly or within its readings, on 114 of its
127 days with readings. Each of the other 13 is a span Etchmiadzin prints every year (9.2),
the same reading in another numbering, its Luke 13.25-14.32 of every year since 2022, or
January 1 (9.2).

### 9.2 One text with 2016–2025

- **The same spans.** Every span Etchmiadzin's text has printed since its 2016 revision
  recurs: Isaiah 22.20-24 and 22.15-24 for the print's «վ. 25» (p507.076, p540.067), Luke
  8.49-56, Romans 8.31-10.4, Isaiah 1.2-15, and from 2022 Romans 13.11-14.26 and the slip
  Luke 13.25-14.32 (for 14.25-15.32, p494.007). The six numbering rows are the six its
  2022–2025 editions show (Isaiah 41.1-3, Song 1.1-2.3, 1 Samuel 6.18-7.2, Isaiah 61.9,
  Isaiah 28.16-19, Romans 13.11-14.26). 1 Corinthians 12.4-11 is printed as the engine
  serves it, as from 2022 (8.2).
- **January 1, 2027, a Friday: the third day's set.** In 2026 Monday and Tuesday after the
  last Sunday of Advent are the saints' days of Peter and Paul and of the Sons of Thunder
  (December 28 and 29), so the fast's first day is Wednesday and January 1 its third. The
  edition names the day the third, heads it with the Friday's hymn («Հրց. Հնգ.», the
  print's «Հարց հանգըստեան», p549.059), and cites the third day's set (Hebrews 12.5-17,
  Luke 20.41-21.4; p549.047–052). The print gives the Friday its own set (p549.059–064),
  which the engine serves (IR-22). Etchmiadzin 2016-01-01 is the same week and the same
  reading, so it is no slip: both are classed as the publisher's own reading since
  2026-12-26 (8.7; it was classed as a misprint). Antelias 2021 and Constantinople 2021,
  in the same week, read the Friday's set. `../sources/unresolved-conflicts.md` §15.
- **January 1, 2026, a Thursday**, reads the third set, as the engine and every other
  Etchmiadzin Thursday or Wednesday January 1.

### 9.3 Days within the engine's readings that bear on open questions

The calendars print the Liturgy only, so these days count as agreeing. On each the engine
serves more than the edition cites, by the print or by an inferred rule:

- **2027-02-14, the Presentation on the Second Sunday of Lent (IR-10, provisional).** At
  the night office the burial portion of the Myrrhbearers' Gospel, uncited; at the morning
  office the eve's Book and Gospel (p463.051–053), as the engine; at Midday the feast's
  four alone, none of the Sunday's three. That is what Etchmiadzin 2016-02-14 does, and it
  is against IR-10's Midday half.
- **2027-01-17, the First Sunday after the octave on the Barekendan of the Catechumens
  (IR-23).** Headed as the First Sunday after the Nativity, with the Barekendan's three
  alone at Midday and the Barekendan named after them: the layout of Etchmiadzin 2016-01-17
  (2013-01-20 read the First Sunday's three). The engine reads both.
- **The Annunciation in the Fifty Days** (2026-04-07, Easter Tuesday; 2027-04-07, the
  Eleventh day). Both read the Annunciation's Book and Gospel and then the day's Gospel at
  the morning office, as the print (p487.028–031), and cite the feast's seven at the
  Liturgy, where the print gives the Resurrection's readings (p487.037–038). As Etchmiadzin
  2013, 2015 and 2016. `../sources/unresolved-conflicts.md` §17.
- **September 8 in the Holy Cross fast** (2026, a Tuesday; 2027, a Wednesday). The feast's
  four alone at the Liturgy, with no rubric, as Etchmiadzin 2022 and 2025. The engine reads
  the day's pair after them (decision 10).
- **2027-11-21, the Presentation of the Virgin on a Sunday.** The feast's seven alone at the
  Liturgy. The canon's Midday gives "the Psalm, Book and Gospel according to the day"
  (p543.038–041), and the engine reads the Sunday's three there, as Constantinople
  2021-11-21 does. No other Etchmiadzin edition to hand has November 21 on a Sunday.
- **IR-18.** 2026-11-21 (a Saturday) and 2027-12-09 (a Thursday): the feast alone, as the
  engine.
- **2027-11-27, the joined Saturday before Advent** (Gregory the Wonderworker, Nicholas and
  Myron): the print's own set (p544.001–013), as the engine and Etchmiadzin 2025 (5.3).

### 9.4 December 9, 2026: the Wednesday's pair at the Liturgy (IR-19, withdrawn)

The Conception on a Wednesday, the third day of St. James of Nisibis's fast. The edition
marks the day «Պահք», reads the morning office's Book and Gospel uncited (the feast's,
p546.004–012), sings the print's Midday hymn «Ծառ կենաց» (p546.016), and cites at the
Liturgy the Wednesday's pair alone: 2 Thessalonians 2.1-16 and Luke 14.25-27 (p546.051–056).
That is the print's layout to the line: the feast in the morning, and at Midday «Եւ ապա
զաւուր գիրքն կարդա», "and then read the day's Book" (p546.015–017). It is the layout of
Etchmiadzin 2024-11-21 and 2025-11-21 as well (5.4).

From 2026-12-23 the engine served the feast's four alone, by inferred rule IR-19, and did
not read the pair. Before that, and again since IR-19 was withdrawn on 2026-12-27 (decision
13), it serves the feast's four in the morning and the pair at Midday, so the day is within
the engine's readings. IR-19 named this as what would overturn it: "an Օրացոյց that prints
the Wednesday's pair beside the feast on December 9".
Etchmiadzin's own editions now disagree on the day: 2015-12-09 and 2020-12-09 cite the
feast's four alone; 2026-12-09 cites the pair. Antelias 2020, the Companion (2020, 2026)
and the Ճաշոց's Conception canon read the feast alone; sacredtradition.am serves both. The
Companion's entry for 2026-12-09 links this page of the edition (its p. 182, IR-25) and
lists the feast alone, so it does not follow the page here.

It was classed `question` while IR-19 stood. The maintainer took the Mother See's 2026
reading with the print's rubric over the 2015 and 2020 editions and withdrew IR-19, so the
pair is served again on 88 days in 1924–2532, 4 in 2001–2027 (2009, 2015, 2020, 2026), and
the day has no class. The editions that print the feast alone on a Wednesday December 9
(Etchmiadzin 2015 and 2020, Antelias 2020 and 2026) now depart from the served reading.
Etchmiadzin 2015 and 2020 and Antelias 2026 print a subset of the engine's readings, so they
count as within and the cross-edition table has no row for them. Antelias 2020 prints the feast's three with
the Third Sunday of Advent's Gospel, Luke 14.12-24, for the feast's, and is listed under that
misprint's row. All four are recorded as practice in `oratsoyts-errata.md` and in
`../sources/unresolved-conflicts.md` §7. Antelias 2026-12-09 is the same Wednesday as this
page (section 10.3), so the two 2026 calendars split on the day: Etchmiadzin the pair, as
served, Antelias the feast alone.

### 9.5 The open questions, against Etchmiadzin's other editions

| Question | Etchmiadzin 2013–2025 | 2026 | 2027 | Engine | 2026–2027 against the earlier editions |
|---|---|---|---|---|---|
| Joined saints' days, IR-2 (8.6) | the first-named canon's set on every cited joined day but 2015-12-05 | 08-01: Athanasius and Cyril's four, with the Theologian; 12-05: Nicholas's three, the Saturday joined to the Wonderworker | 07-31: Athanasius and Cyril's four | the first-named canon's set | consistent; never the second canon's Gospel |
| The weekly fast, IR-25 | marked on Easter+45 and +47, and on September 8 and December 9 inside their fasts; not in the Assumption or Nativity octave, nor on the Exaltation's Wednesday and Friday | marked 05-20, 05-22, 09-08, 12-09; not 01-07, 01-09, 08-19, 08-21, 09-16, 09-18 | marked 05-12, 05-14, 09-08; not 01-08, 01-13, 08-18, 08-20, 09-15, 09-17 | the same on every day | consistent. Neither year has a great feast on an ordinary Wednesday or Friday but the Exaltation's |
| Barekendan Sundays (8.5, §19) | the numbered Sunday's readings in 2014, 2015 (Holy Cross) and 2022, 2023 (the Fifth Sunday of Advent); the Barekendan's proper otherwise | the Barekendan's proper on 01-25, 08-09 and 09-06 (the Fourth Sunday after the Assumption), and the pre-fast proper (p549.025–032) on 12-27 | the same on 01-17, 08-08 and 09-05 (the Fourth Sunday), and the pre-fast proper on 12-26, a Fifth Sunday of Advent | the Barekendan's proper | consistent with 2016, 2020 and 2025; on the Fifth Sunday of Advent it departs from 2022 and 2023 and agrees with the print |
| The Nativity fast's numbered days (8.7, §15) | as the engine in 2013–2015, 2020, 2025; 2016 (a Friday) the third set; 2019 the first | 01-01 (a Thursday): the third set, as the engine | 01-01 (a Friday): the third set, as 2016 | the Friday's set (IR-22) | 2027 consistent with 2016, against the engine and against Antelias and Constantinople 2021 |
| April 24 (8.8, §16) | the day's own readings in every edition but 2015 (a misprint) | the Twentieth day of Eastertide's Midday three | the Twenty-eighth day's six | the day's own | consistent; no proper for the martyrs |
| December 9 on a Wednesday (§7; IR-19 withdrawn) | the feast's four alone (2015, 2020) | the Wednesday's pair at the Liturgy, the feast in the morning | (a Thursday: the feast alone, IR-18) | the feast's four, then the Wednesday's pair | **not consistent**: 2026 against 2015 and 2020, and with the print's rubric and the engine (9.4) |
| The Presentation on the Second Sunday of Lent, IR-10 | the feast's four alone at Midday (2016) | — | the same | the feast's four, then the Sunday's three | consistent with 2016, against IR-10 |
| The First Sunday after the octave on the Barekendan, IR-23 | 2013 the First Sunday's three; 2016 the Barekendan's | — | the Barekendan's | both | consistent with 2016 |
| The Annunciation in the Fifty Days (§17) | the feast at Midday (2013, 2015, 2016); the day's (2024) | the feast's seven at Midday | the same | the print: the Resurrection's at Midday | consistent with 2013–2016, against the print |

So, for a reader who would have the engine follow Etchmiadzin:
- **Consistent with Etchmiadzin's other years:** joined saints' days, the weekly fast, the
  April 24 martyrs, the Fifty Days, the Presentation on the Second Sunday of Lent and the
  First Sunday on the Barekendan (both as 2016), and January 1 on a Friday (as 2016). On the
  first three the engine agrees as well; on the last four it does not, by the print (the
  Fifty Days, the Friday's set) or by an inferred rule (IR-10, IR-23).
- **Not consistent:** December 9 on a Wednesday (2026 against 2015 and 2020), where 2026
  agrees with the print's rubric and, since IR-19 was withdrawn, with the engine; and the Barekendan
  Sundays, where the earlier editions themselves split (2014, 2015, 2022 and 2023 read a
  numbered Sunday's readings on some of them) and 2026 and 2027 read the Barekendan's own
  proper, as the print heads it, as 2016, 2020 and 2025, and as the engine.
- Where the Mother See's editions differ from one another, "follow Etchmiadzin" does not by
  itself name one reading.

### 9.6 Decisions

One, after the comparison: IR-19 withdrawn (2026-12-27, decision 13), so December 9 on a
Wednesday reads the pair as the 2026 edition does. The other questions are recorded in
[`unresolved-conflicts.md`](../sources/unresolved-conflicts.md): the Wednesday's
disagreement with the editions that read the feast alone (§7), the Nativity fast's Friday
(§15), the Fifty Days (§17) and the Barekendan Sundays (§19); and in the inferred rules'
write-ups (IR-10, IR-18, IR-22, IR-23, IR-25, and IR-19's, kept as withdrawn).

## 10. Antelias 2026

The Catholicosate of Cilicia's Օրացոյց for 2026 was compared as the others were (section
1), on 2026-12-27, and every difference was taken back to the print. The PDF is the
publisher's, from the public repository frgarabed/calendar on GitHub; its text is not
committed, and only citations, classes and line ids are. Each difference is classed in
[`oratsoyts-classes.tsv`](oratsoyts-classes.tsv), laid out with the other nineteen editions
in [`oratsoyts-cross-edition.md`](oratsoyts-cross-edition.md) (column A26), and listed in
[`oratsoyts-errata.md`](oratsoyts-errata.md).

**No difference is the engine's error by the print.** Every one is either settled by the
print for the engine or follows a recorded decision. The two closest are the edition's own
slips: 2026-11-21, where it prints the Advent fast's Tuesday pair before the feast on a
Saturday, and 2026-02-01, where it prints the Third Sunday after the octave's readings
under the Sunday after St. Sargis's own hymn (10.1). Nothing here changes what is served.

### 10.1 By edition

Days, each counted once for every class its citations show, from the generated table's
"Days by edition and class":

| Edition | Calendar misprint | Copies a Տօնացոյց misprint | Publisher's reading | Question | Another numbering | Disagreeing days |
|---|---:|---:|---:|---:|---:|---:|
| Antelias 2026 | 10 | 3 | 9 | 0 | 26 | 46 |

Of the 46, 17 differ only because the calendar prints the Տօնացոյց's number where the
engine serves the 1895 base. Every day parses, and the tone agrees on all 365. The checker
repairs and reports six slips of punctuation (04-15 «Գրծ 8.3.13», 05-15 «Յհ 11.47.54»,
08-01 «Առ 11.2.11», 09-10 «Բ.Կր 9.10-10-6», 09-16 «Եբր 9-11-15», 10-14 «Մր 13.14.23»)
and notes three rubrics among Great Thursday's and Great Friday's citations (the washing of
the feet, and the burial service). Neither the extractor nor the checker needed a change.

The differences that are not numbering:
- **Calendar misprints** (10 days): the explicit's verse dropped (01-04 «Ես 51.15-52»);
  «Ա.Տմ» for Titus (02-08, as 2025); a broken citation «Ես 7.10։ 8.10», a colon for the dash, for
  Isaiah 7.10-8.10, the reading as served (03-17); 1 Cor 15.20-23 for 15.20-33 (08-12, as 2024); 2 Thess 1.1-13, a verse the
  chapter lacks (10-15); «Յհ» for Hipparchus's Luke 10.21-24 (10-27, as 2024); «Եր» for
  Lamentations and Luke 12.2-8 for the print's «վ. 9», which Antelias 2020–2022 print
  (12-01); «Բ.Թս» for 1 Thessalonians
  (12-02, as 2024); and the Advent fast's Tuesday pair, Colossians 1.12-23 and Luke
  11.27-32 (p543.061–067), printed already on 11-17, before the feast's seven on Saturday
  November 21, which has no pair of its own. Antelias 2023-11-21, the fast's Tuesday,
  prints the same list; Antelias 2020-11-21, a Saturday, the feast alone (IR-18). And
  another day's readings on **2026-02-01**: the edition heads the day with the Sunday after
  St. Sargis's own hymn, «Անսկիզբն Բանդ» (p464.026), and cites the Third Sunday after the
  octave's readings (Isaiah 62.1-11, 2 Timothy 2.15-19, John 6.39-47; p460.031–038), not
  that Sunday's own (p464.026–034). Antelias 2021-01-31 and 2024-01-28, with the same hymn,
  read the Sunday's own proper (Isaiah 63.7-18, 2 Timothy 3.1-12, John 6.22-38).
- **Copies a Տօնացոյց misprint** (3 days): three it did not copy in 2020–2025, 2 Tim
  3.10-16 (06-22, p511.010), Luke 4.14-23 (07-16, p516.093) and Hosea 13.6-8 for 14.6-8
  (11-23, the print's «ԺԳ. 6», p544.029). Its 1 Sam 15.34-16.13 (07-23), as every Antelias
  edition's, is the print's own citation for IR-21's excerpts, classed `numbering`.
- **The publisher's own reading** (9 days). Spans Antelias prints every year: Isaiah
  54.1-14 (01-18), Mark 1.12-34 (04-14), 1 Kings 7.40-51 (04-02). Spans that begin at the
  incipit, after the heading verse the engine keeps: Isaiah 1.2-15 (06-14), Luke 8.49-57
  (11-08), and two new this year, Job 38.2-39.35 (03-10) and Job 16.2-17.16 (03-13). On the
  Twelve Prophets' day (07-28) Hosea 10.12, as the Ճաշոց heads it, Haggai 2.9 and Zechariah
  7.9-10, each cut short of the print's span; and Nahum 2.2-7 (11-03), where the Ճաշոց
  heads it.

### 10.2 A revised text

Antelias 2020–2025 are one text (section 8.2). 2026 is that text revised: 31 of its
printed citations (28 distinct) are printed in no earlier Antelias edition. Fifteen of the
31 are the engine's base exactly, nine of those the print's number as well; others begin at
the incipit or where the Ճաշոց heads the reading (Job 38.2-39.35, Job 16.2-17.16, Nahum
2.2-7).
- **Gone**: yearly spans and slips of 2020–2025, each now printed as the engine serves it
  or nearer to it: 1 Cor 12.5-11 (now 12.4-11), Job 38.1-39.36, Mark 16.1-8 (now 16.2-8),
  Acts 7.46-50, John 7.14-24, Luke 4.14-24, 1 Cor 1.1-8, Jeremiah 15.16-20, 1 Cor
  6.15-7.11, Mark 4.35-41 (now 4.35-40), 1 Thess 4.13-18 (now 4.12-17), Mark 10.28-33, Isaiah 8.5-10
  (now «Ես 7.10։ 8.10», the 7.10-8.10 the engine serves since 2026-12-30).
- **New**: Romans 13.11-14.26 (Nor Ejmiatsin's numbering, as Etchmiadzin prints it from
  2022; classed `numbering`), Song 8.14-9.6 for the Assumption's compiled Song of Songs
  (the chapter 9 the engine serves, section 5.6; earlier editions print «8.14-24»), and the
  print's own misprints 2 Tim 3.10-16, Luke 4.14-23 and Hosea 13.6-8, where 2020–2025
  printed the correction.
- **Kept**: Isaiah 54.1-14, 1 Kings 7.40-51, Mark 1.12-34, the slips 1 Cor 15.20-23,
  «Յհ 10.21-24» and «Բ.Թս 5.1-11» (as 2024), «Ա.Տմ» for Titus (as 2025), 1 Sam
  15.34-16.13, and «Եր» for Lamentations (as 2020).

The revision is not sacredtradition.am's text. The share of the edition's citations the
site's cache gives on the same day is 0.922 in 2026, a small rise over 0.908–0.919 in
2020–2025; of the 28 distinct new citations, the site gives 11 on the same day and not the
other 17.

### 10.3 Days within the engine's readings that bear on open questions

The calendars print the Liturgy only, so these days count as agreeing:
- **2026-12-09, the Conception on a Wednesday (§7).** Marked «Պահք»; the feast's four
  alone, as Antelias 2020-12-09. Since IR-19 was withdrawn (decision 13) the engine reads the
  feast's four, then the Wednesday's pair (p546.051–056), as the canon's rubric and
  Etchmiadzin 2026-12-09 do (9.4). So the day is within the engine's readings, and departs
  from the served reading: the publisher's practice (`oratsoyts-errata.md`). The two 2026
  calendars split on the day.
- **2026-09-08, the Birth of the Virgin on the Tuesday of the Holy Cross fast.** The day's
  pair (2 Corinthians 8.16-24, Mark 8.10-21), then the feast's four, as Antelias 2020–2022
  and 2025; the engine reads the same six, the feast's first (decision 10). Counted as
  another order.
- **2026-04-07, the Annunciation on Easter Tuesday (§17).** The day's Acts 2.42-3.21 and
  Luke 24.13-35, then the feast's seven, as Antelias 2021 and 2024.
- **2026-04-24 (§16).** The Twentieth day of Eastertide's own six, with the martyrs named.
- **2026-02-15, the Bun Barekendan.** «Իւղաբերից Աւետարան զԹաղմանն միայն կարդա», the
  burial only of the Myrrhbearers' Gospel at the night office, uncited, as 2021-02-14. The
  engine serves Matthew 27.57-61 at the morning office (`unresolved-conflicts.md` row 14).
- **January 1 and the Nativity fast (IR-22, §15).** 2026-01-01, a Thursday, the third set;
  01-02, a Friday named the fourth day, the Friday's set; 12-23, a Wednesday, the "among
  the feasts" Wednesday pair, as 2020-12-23; 12-30 and 12-31 the first and second sets.
  All as the engine.
- **The Sundays after the Transfiguration (§18).** 08-02, the Fourth Sunday, reads the
  Second Sunday after the octave's, as the print's rubric and the engine.

### 10.4 The open questions, against Antelias's other editions

| Question | Antelias 2020–2025 | 2026 | Engine | 2026 against the earlier editions |
|---|---|---|---|---|
| Joined saints' days, IR-2 (8.6, #136) | split: the second canon's Gospel in 2020 and 2024, and in 2021 and 2022 on some days; the first canon's set in 2023, 2025 and on other days of 2021 and 2022 | the first-named canon's set on every joined day: 01-19 Anton's four, 01-22 Cyricus's five, 08-01 Athanasius and Cyril's four, 08-03 Eugenia's four, 10-27 Hipparchus's four (his Gospel cited «Յհ»), and Saturday 12-05 Nicholas's three | the first-named canon's set | consistent with 2023 and 2025; against 2020 and 2024. Never the second canon's Gospel |
| Gordius's Gospel, IR-24 | Luke 21.12-19 after the first canon's books in 2020, 2022, 2024; the first canon's set in 2021, 2023, 2025 | 01-22: Cyricus's five alone | the first canon's set, then Gordius's four | consistent with 2021, 2023, 2025 |
| A Marian feast on a Saturday, IR-18 | the feast alone (2020-11-21) | 11-21: the feast's seven after the Advent fast's Tuesday pair, a misprint (10.1) | the feast alone | not counted either way; IR-18's tally stays at 15 |
| December 9 on a Wednesday (§7; IR-19 withdrawn) | the feast's four alone (2020) | the feast's four alone, marked «Պահք» | the feast's four, then the Wednesday's pair | consistent with 2020; departs from the served reading, and from Etchmiadzin 2026 |
| A great feast on a fast weekday (§13) | the day's pair listed first on every weekday of the Holy Cross fast and of Advent's first week (8 of 8, 2020–2025) | 09-08: the day's pair, then the feast's four | the feast's four, then the pair | consistent (9 of 9) |
| The weekly fast, IR-25 | marked on Easter+45 and +47, on the Exaltation's Wednesday and Friday (but 2021-09-15), and from 2022 on the Assumption octave's; not in the Nativity octave | «Պահք» on 05-20, 05-22, 08-19, 08-21, 09-16, 09-18 and 12-09; 09-08 named the fast's second day; not 01-07 or 01-09 | marked on 05-20, 05-22, 09-08, 12-09; not the octaves or the Exaltation's days (tiers 2 and 3) | consistent with 2022–2025 |
| The Nativity fast's numbered days, IR-22 (§15) | as the engine on every day checked | as the engine on every day (10.3) | the same | consistent |
| Barekendan Sundays (8.5, §19) | the numbered Sunday's readings in 2021 and 2022 on some; the Barekendan's proper in 2020, 2023, 2025 | the Barekendan's own proper on 01-25, 02-15, 06-14, 07-05, 08-09, 09-06 (the Fourth Sunday after the Assumption), 09-20, 11-15 and 12-06, and the pre-fast proper on 12-27 | the Barekendan's proper | consistent with 2020, 2023 and 2025; not with 2021 and 2022 |
| The Sundays after the Nativity (5.2) | the Sunday after St. Sargis's own proper (2021, 2024) | 02-01: the Sunday's own hymn, with the Third Sunday after the octave's readings, a misprint (10.1) | the Sunday's own proper | **not consistent** in its readings, a slip; its hymn is the Sunday's own, as 2021 and 2024 |
| April 24 (§16) | the day's own readings | the Twentieth day's own six | the day's own | consistent |
| The Annunciation in the Fifty Days (§17) | the day's three, then the feast's seven, at the Liturgy (2021, 2024) | the same | the print: the feast at the morning office, the Resurrection's at Midday | consistent with 2021 and 2024 |

So:
- **Consistent with Antelias's other years:** December 9 on a Wednesday (the feast alone,
  as 2020, which departs from the served reading since IR-19 was withdrawn), September 8 in
  the Holy Cross fast, the weekly fast's marks (as 2022–2025), the Nativity fast's
  numbered days, April 24, the Fifty Days, and the Sundays after the Transfiguration. On
  joined days, Gordius and the Barekendan Sundays the earlier editions split, and 2026
  takes the side the engine takes (IR-2, the Barekendan's proper) or the side of 2021,
  2023 and 2025 (Gordius, against IR-24's addition).
- **Not consistent:** 2026-02-01, the Sunday after St. Sargis's, whose readings are
  another Sunday's, a slip (its hymn is the day's own, as 2021 and 2024); and the spans of 10.2, where it departs from its own
  text of 2020–2025, mostly toward the print.

### 10.5 Decisions

None. The edition adds evidence to questions already recorded in
[`unresolved-conflicts.md`](../sources/unresolved-conflicts.md) (§7, §13, §14, §15, §19
and rows 11, 13, 14, 15, 18) and in the inferred rules' write-ups (IR-2, IR-18, IR-19's withdrawal,
IR-22, IR-24, IR-25). On December 9, a Wednesday, it reads the feast alone, as Antelias
2020 and as the withdrawn IR-19 did; that is recorded against the served reading
(decision 13), and Etchmiadzin 2026 reads the pair.

## 11. The Etchmiadzin 2020 Տօնացանկ

Etchmiadzin also published, for 2020, a list of every day's readings «ըստ Հայ Եկեղեցու
Ճաշոցի» (frgarabed/calendar), weekdays included: the weekdays this check cannot see
(section 7). It was compared with the engine and with the 2020 Օրացոյց on 2026-12-29, in
[`tonatsank-etchmiadzin-2020.md`](tonatsank-etchmiadzin-2020.md), with the classes used
here; its citations, pages and classes are in
[`tonatsank-etchmiadzin-2020.tsv`](tonatsank-etchmiadzin-2020.tsv). It lists the same
readings as the Օրացոյց on all 121 days the Օրացոյց prints, and adds 241 weekdays. It is not
one of the twenty editions above, and it changes none of their counts. Since 3.1.0 it serves
those 241 days under `see=etchmiadzin`, as a supplement of the 2020 Օրացոյց
([`tonatsank-etchmiadzin-2020.md`](tonatsank-etchmiadzin-2020.md) section 6).
