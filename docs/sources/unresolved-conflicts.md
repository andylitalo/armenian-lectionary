# Unresolved conflicts

Questions the Տօնացոյց (Jerusalem, 1915) does not settle by itself and on which the other
sources disagree. Each entry gives the print's text, what each source does (including the
order it lists the readings in), what the engine serves, and what evidence would settle it.
The engine interprets and serves the 1915 Տօնացոյց; the other sources only clarify where the
print is unclear or mistyped.

The governing stance (maintainer, 2026-12-13):

> "I'd rather err on the side of keeping readings than omitting them if it's not clear, and
> note these as future work needing more research."

So where a fixed feast falls on a Sunday, or the Annunciation on Lazarus Saturday, and the
print does not explicitly drop the day's readings, the engine keeps them beside the feast's
under an inferred rule ([`inferred-rules.md`](inferred-rules.md): IR-4, IR-5, IR-7 and
IR-11 adopted, IR-10 provisional), and the question is recorded here. Two joined days are
read whole the same way since 2026-12-23: the First Sunday after the octave on the
Barekendan of the Catechumens (IR-23), and Sts. Gordius, Polyeuctus and Grigoris beside the
canon named before them (IR-24). The maintainer
reviewed these rules again on 2026-12-21 and 2026-12-22 and kept all of them as served:
IR-10 stays provisional (§1), and IR-11 is kept by default (§5). The Sunday's morning
Gospel beside the Presentation is not read (§12, decided 2026-12-22). On a fast weekday,
Monday to Friday, a great feast is read alone unless its canon says to read the day's
readings too (IR-12, adopted 2026-12-16); Antelias's practice, which keeps the day's, is
recorded here. On a Saturday, and on a saints' day of December 9, a feast of the Mother of
God is read alone (IR-18, adopted 2026-12-22), and its Midday reads the feast's readings
again (IR-26, adopted 2026-12-27). The Conception on a Wednesday was read alone from
2026-12-23 by IR-19, withdrawn on 2026-12-27; it reads the feast, then the Wednesday's pair,
by the canon's rubric (§7). A Saturday is not a fast weekday in the print's structure (§13).

The two stances pull against each other, and the maintainer recorded this as a real
conflict of interpretation (2026-12-22). Keep-by-default applies to the Sundays and
Lazarus Saturday only: there the print is silent and the day's readings are kept. IR-12
governs the fast weekdays: there the print is just as silent and the day's readings are not
kept. No sentence of the print separates the two cases, and the canons' wording does not
either. What separates them is the outside precedent and the Second Volume's move of
Jonah off February 14 (p622.060–062; §13, and IR-12 in `inferred-rules.md`).

**Order.** The readings are listed in the order of the offices. Since 3.0.0 the response
gives each reading its service (`Services`). So where the feast's readings and the day's are
read at different offices, the print settles the order. On September 8, November 21 and
December 9 the feast's readings belong to the morning office and the day's pair to the
Midday (p527.071–086, p543.014–041, p546.004–017). With the Annunciation, the day's morning
Book and Gospel come first on Lazarus Saturday and Great Monday to Wednesday, and the feast
first on Palm Sunday and the great days (p487.009–036). Where both sets are read at one
office, as at the Midday of IR-4, IR-5, IR-7, IR-10 and IR-11, the engine's convention is
the feast's readings first and the day's after. That is the order of the Antelias Օրացոյց
on 2021-02-14 (decided 2026-12-22). Antelias prints both sets in its Liturgy list, the day's
first, on every weekday where it prints both (13 of 13, §13). Where the print puts the
feast's readings in the morning office, that is a difference about the service, not about
which readings are read. sacredtradition.am lists the feast first on September 8, November
21 and December 9 (45 of 45 cached weekdays in fasts), and the movable day first in Holy
Week and on Lazarus Saturday.

**Sources.** Line ids (`p463.045`) are the grabar-ocr book-wide run's. Their page is the
scan page of the 1915 Jerusalem printing, not the printed page number
([`scan-pages.md`](scan-pages.md)). Calendars are cited
by edition and date (`resources/oratsoyts/`): Antelias 2020–2026, Etchmiadzin 2013–2020
and 2022–2027, and Constantinople 2021 (read for these questions 2026-12-23, Etchmiadzin 2026
and 2027 on 2026-12-26, Antelias 2026 on 2026-12-27; the notes below the table). Their text is not quoted. An Etchmiadzin entry marked "uncited" names the
offices' hymns and rubrics but no citations: the 2017 and 2018 editions print none, and
some days of other editions none at Midday. The Ճաշոց is cited by page, as evidence of
practice. It is not a source of truth where it differs from the Տօնացոյց (maintainer,
2026-12-13). Lines read in its machine draft are cited "Ճաշոց PDF p62.058", meaning the
Ճաշոց's PDF page and line, never a Տօնացոյց id (`../verification/chashots.md`). Its pages
for these questions were all read by 2026-12-22:
- the Presentation canon, PDF pp.59–64;
- the Annunciation canon's rubric, PDF p.302 (printed 296);
- the end of the Birth of the Virgin's canon, PDF p.655 (printed 229);
- the Conception's Midday rubric, PDF p.770 (printed 344).

## Where the engine departs from each source

One row per case where what the engine serves differs from a source: a reading the engine
adds that a source lacks, or one a source has that the engine omits. ✓: the source serves
what the engine serves; ✗: it differs (how); —: no dated evidence. Dates in parentheses.
The counts are days in 1924–2532, then the years in 2001–2027. "See" is the section below
or the inferred rule that holds the evidence.

| # | Case | Engine serves | sacredtradition.am | Antelias | Etchmiadzin | Companion | See |
|--:|---|---|---|---|---|---|---|
| | **A. The engine adds the day's own readings beside a feast (inferred rules)** | | | | | | |
| 1 | Annunciation on the Sixth Sunday of Lent, IR-5 (23; 2019) | the Sunday's morning Gospel Luke 21.5–38, the feast's seven, the Sunday's Midday three | ✗ drops the Sunday's Midday three | — | ✗ (2019) drops the Sunday's Midday three; reads the Sunday's Gospel at the night office (uncited; the print's Luke 21.5–38, p470.044–047) | ✓ | IR-5 |
| 2 | Presentation on the Bun Barekendan, IR-7 (24; 2010, 2021) | the feast, the Sunday's Midday three | ✗ the feast alone | ✓ (2021) | — | ✗ (2021) adds Matt 6.22–7.27 at the morning service | §12, IR-7 |
| 3 | Presentation on the Barekendan of the Catechumens, IR-7 (6; none) | the feast, the Sunday's Midday three | — | — | — | — | IR-7 |
| 4 | Presentation on the Second Sunday of Lent, IR-10 (17; 2016, 2027) | the feast, the Sunday's Midday three | ✗ the feast alone (2016) | — | ✗ (2016, 2027) the feast alone at Midday | ✗ (2016, 2027) adds Luke 4.42–5.11 at the morning service | §1, §12, IR-10 |
| 5 | Presentation on a Sunday after the Nativity, IR-10 (41; none) | the feast, the Sunday's three | — | — | — | — | §2, IR-10 |
| 6 | Annunciation on Lazarus Saturday, IR-11 (24; 2001) | the morning set, the feast, Prov 14.27–35 and John 11.55–12.11 | ✗ drops Prov 14.27–35 and John 11.55–12.11 | — | — | ✓ | §5, IR-11 |
| 7 | Nativity octave on the Barekendan of the Catechumens, IR-4 (11: January 13 in type Գ, 7, 2008; January 11 in type Ա, 4, none, since 2026-12-23; January 12 in type Բ, 0, none, since 2026-12-30) | January 13: the octave's three Gospels, Col 2.8–15, Luke 2.21, the Sunday's three. January 11: the sixth day's three (John 1.29–34, 1 Thess 4.12–17, John 11.1–46), the Sunday's three. January 12: the seventh day's three (John 1.35–51, Rom 1.1–7, Luke 2.1–7), the Sunday's three | ✗ lacks Col 2.8–15 and Luke 2.21 (2008) | — | — | ✓ (2008) | IR-4 |
| 7a | The First Sunday after the octave on the Barekendan of the Catechumens, IR-23 (126; 2002, 2005, 2013, 2016, 2027; since 2026-12-23). The print gives two propers and no rule (p459.077–090, p462.038–049) | the First Sunday's morning Gospel Luke 4.14–30, its Midday three (Isa 54.1–13, 1 Tim 1.1–11, John 2.1–11), then the Barekendan's three | ✗ drops the First Sunday's Midday three (2002, 2005, 2013, 2016) | — | split: ✗ (2016, 2027) the Barekendan's three at Midday; ✗ (2013) the First Sunday's three, the Barekendan named after | — | IR-23 |
| | **B. A great feast on a fast weekday** | | | | | | |
| 8 | Presentation on a Wednesday or Friday before Lent (78; 2001, 2007, 2020) | the feast alone | ✓ | ✗ (2020) adds the day's pair, listed first | ✓ (2020) | ✓ "fast lifted" | §3, IR-12 |
| 9 | Presentation on a weekday of Lent (151; 6 years) | the feast alone | ✓ | ✗ (2024) adds the day's two, listed first | ✓ (2013, 2024; 2018 uncited) | ✓ | §4, IR-12 |
| 10 | Annunciation on a weekday of Lent, Monday to Friday before Holy Week (127; 7 years) | the feast alone | ✓ | ✗ (2022, 2025) adds the day's two, listed first | ✓ (2014, 2025; 2017, 2022 uncited) | ✓ | §6, IR-12 |
| 11 | December 9 on a Wednesday (88; 2009, 2015, 2020, 2026) | the feast's four, then the Wednesday's pair, by the rubric «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" (IR-19, which read the feast alone from 2026-12-23, withdrawn 2026-12-27) | ✓ (2009, 2015, 2020, 2026) | ✗ (2020, 2026) the feast alone | ✗ (2015, 2020) the feast alone; ✓ (2026) the Wednesday's pair at the Liturgy, after a Book and Gospel at the morning office, uncited (by the print the feast's): the print's rubric | ✗ (2020, 2026) the feast alone | §7 |
| 12 | September 8 or December 9 on a Friday (85 and 88; Sep 8: 2006, 2017, 2023; Dec 9: 2005, 2011, 2016, 2022) | the feast, then the day's pair, by the same rubric (kept and open, decided 2026-12-22) | ✓ (all seven) | ✗ the feast alone (2022-12-09, 2023-09-08) | ✗ the feast alone (2016-12-09, 2022-12-09; 2023-09-08 after the canon's rubric, §10); 2017-09-08 the rubric, uncited | mixed: ✓ (2023-09-08) lists the pair as "also appointed"; ✗ (2022-12-09) the feast alone, "fast lifted" | §8 |
| 13 | September 8 on another weekday of the Holy Cross fast (350; 16 years) | the feast, then the day's pair, by the same rubric | ✓ (all 15 cached years) | ✓ (2020–2022, 2025, 2026), the day's pair listed first | ✗ the feast alone (2014, 2015, 2016, 2020, 2022, 2025, 2026, 2027); in 2014–2016 and 2020 the canon's rubric introduces the feast's four (§10) | not checked | §10 |
| 13a | November 21 on a weekday of Advent's first week (435; 19 years) | the feast, then the day's pair, by the canon's «ըստ աւուր պատշաճին» (p543.038–041) | ✓ (all 19) | ✓ (2022–2025), the day's pair listed first | ✗ the feast alone (2013, 2014, 2016, 2019, 2022, 2023; 2017 and 2018 uncited); ✓ (2024, 2025) the feast's readings at the morning office, the day's at Midday | not checked | §13 |
| | **C. Other departures** | | | | | | |
| 14 | The Myrrhbearers' Gospel when a feast falls on a Sunday (the print adds it: p457.028–029, p463.045–047, p550.019–021; cited as Matt 27.57–61 on the Bun Barekendan, p466.045–047, and "the burial only" on the Sundays of Lent, p466.047–048) | where the print cites it: at Easter (John 20.1–18, p483.010–012, `morning`, and read again at the evening office), and from 3.0.0 on the Bun Barekendan, Matthew 27.57–61 (p466.045–047, `morning` by IR-13; 609; every year), after the feast's night Gospels when the Presentation falls on it (24; 2010, 2021); and, since #85, on every other Sunday as an `office_gospel` item, never a reading: one by the tone (IR-29), the burial part in Lent (Matthew's by IR-30) and the resurrection part in the Fifty Days (Pentecost by IR-31; `tonatsooyts-reading-services.md`, "The Sunday office Gospels"). Decided 2026-12-16 that it should be served where the print adds it, and 2026-12-27 how | — outside Easter, Matthew 27.57–61 on the Bun Barekendan included: the hours' non-festal readings are out of its scope (§11); ✓ at Easter lists John 20.1–18 | ✓ (2021-02-14, 2026-02-15, "the burial only", uncited) | ✓ names it on a Sunday January 5 (2020, 2025), uncited; the burial only on Palm Sunday 2025; burial and resurrection together from the first Sunday after Pentecost (2013, 2023, 2027) | ✓ the same Evangelist on the 7 Sundays it shows (2026-12-13 to 2027-01-31); lists Matt 27.57–61 on 2021-02-14 under "also appointed". ✗ two spans: Matthew 27.57–28.20 for 28.1–20, and the Luke Healing Gospel 9.38–44 for 9.37–44 | §11 |
| 15 | Joined day "A, — and B": the first-named canon's readings, IR-2. Reading the second canon's Gospel instead (#136's option (b)) would change 2,989 days, 130 in 2001–2027, over 18 combinations of canons. **Decided 2026-12-25: IR-2 kept, with the Mother See** | the first-named canon | ✓ (about 120 days) | ✗ 2020 and 2024 read the second canon's Gospel (2024 on 2 of its 5 joined days), and 2021 and 2022 on some days (corrected 2026-12-23: the practice was not dropped); ✓ 2023, 2025, 2026, and 2022-02-15 | ✓ (2014-01-18, 2015-08-01, 2020-01-18, 2020-12-05 with Nicholas's set, 2025-01-18, 2026-08-01, 2026-12-05 with Nicholas's set, 2027-07-31); ✗ 2015-12-05, the second canon's whole set (the December 5 case of IR-2) | ✓ (2026-01-22, a three-canon day: Cyricus's five readings only, read for #103; IR-24) | IR-2, #136 |
| 16 | A Sunday's morning Gospel beside the Presentation: the Bun Barekendan's Matt 6.22–7.27 (IR-7; 24; 2010, 2021) and the Second Sunday of Lent's Luke 4.42–5.11 (IR-10; 17; 2016, 2027). **Decided 2026-12-22: not read.** Vemkar splits: it keeps the Gospel in 2021 (one unlabelled list) and has the feast alone in 2016 | not read: the canon's morning office reads the evening's Book and Gospel in that slot (p463.051–053), and so does the Ճաշոց's (Ճաշոց PDF p62.062) | ✓ omits it (the feast alone; 2010, 2016, 2021) | ✓ (2021) the morning office reads the eve's Book and Gospel | ✓ (2016) the same | ✗ keeps it at the morning service (2021, 2016, 2027) | §12, IR-7, IR-10 |
| 17 | September 8 on a Sunday, the Fourth Sunday after the Assumption (86; 2002, 2013, 2019, 2024) | the feast's four, then the Sunday's three, by the rubric | ✓ (all four) | ✓ (2024), the Sunday's three listed first | ✗ the feast alone after the rubric (2013, 2019); ✓ (2024), the feast's readings at the morning office and the Sunday's three after the rubric | not checked | §10 |
| 18 | Sts. Gordius, Polyeuctus and Grigoris, always named after another canon (Cyricus and Julitta, or Vahan of Goghtn), IR-24 (609; every year; since 2026-12-23). Their canon (p461.084–093) has the one citation the print gives that nothing else reads, Isaiah 16.9–12 (p461.088–089) | the first-named canon's readings, then theirs whole at Midday: Wisdom 2.23–3.8, Isaiah 16.9–12, 2 Cor 5.1–5, Luke 21.12–19. On the days that name Vahan as well, Vahan's set is not added | ✗ the first-named canon's set (Cyricus with Gordius, 23 days; Vahan with Gordius, 3) | ✗ 2020, 2022, 2024: the first canon's books and Luke 21.12–19, Gordius's Gospel; 2021, 2023, 2025, 2026: the first canon's set | — | ✗ (2026) the first canon's set | IR-24, IR-2 |
| 19 | Abgar on a Tuesday in the 14 Second Volume sections whose row adds «Գիրք և աւետարան Թէոդոսինն են», "the Book and Gospel are Theodosius's" (p612.009 and 13 more; 244; 2001, 2004, 2006, 2007, 2010, 2011, 2012, 2017, 2021, 2022; since 2026-12-30). Printed, no inferred rule. The six sections that move him without the rubric, and his Saturdays, read his own | Theodosius's Book and Gospel (p461.017–031), which differ from Abgar's (p547.065–078) only in Isaiah: 45.1–2 (p461.026) for 45.1–3 (p547.074); Abgar's psalm (p547.070), which the rubric does not name. The 1967 Ճաշոց's Theodosius also ends at 45:2 (Ճաշոց PDF p48.034) | ✗ Abgar's Isaiah 45.1–3 (all ten) | ✗ (2021-12-21, 2022-12-06) Isaiah 45.1–3, under «(Գիրք եւ Աւետարան Թէոդոսինն է)», which Antelias 2020–2026 prints on every Abgar day, his Saturdays included | — (2017-12-05, 2022-12-06 printed without readings; under `see=etchmiadzin` the default is served) | ✗ (2021-12-21) Isaiah 45:1–3 under "St. Abgar", following 3.0.0 | `sacredtradition-discrepancies.md` §1, `oratsoyts-cross-edition.md` (practice) |

**Constantinople 2021**, the one Constantinople edition read for these questions
(2026-12-23), by row:
- Row 18: ✗. It reads the first canon's books and Gordius's Gospel, Luke 21.12–19, as
  Antelias 2020, 2022 and 2024 do (IR-24).
- Row 2: ✗. On 2021-02-14 it cites the feast's four alone at Midday, with none of the
  Sunday's three. Reviewed 2026-12-23: kept as served (keep-by-default; the 2021 calendars split, Antelias for, Constantinople against) (IR-7).
- Row 13: ✓. On 2021-09-08 it reads the feast at the morning office and, after the canon's
  rubric, the day's pair at Midday (2 Corinthians 9.1–9, Mark 8.22–26).
- Row 14: ✓ on the reading, ✗ on the office (night; the engine has morning by IR-13). It
  names the burial portion of the Myrrhbearers' Gospel on 2021-02-14, uncited, at the night
  office; the engine serves Matthew 27.57–61 there, at the morning office. It also says to
  read the uncited Gospel of the Crucifixion at the night office on every Sunday until Palm
  Sunday (§11).
- Row 15: ✗. On all six joined days of 2021 it reads the first canon's books and the second
  canon's Gospel (IR-2; issue #136). On two of them, 08-02 (after the Octave) and 11-18 (on
  the day before the great feasts), it notes where in the Ճաշոց the readings are found; the
  other four (01-18, 11-29, 12-06, 12-20) have no note. The same note stands on days that
  are not joined (07-31, 08-03 and 11-15, among others), so it is a locator, not a rubric
  for joined days.
- Row 16: ✓. Its morning office on 2021-02-14 reads the previous evening's Book and Gospel.
- Row 19: ✗. On 2021-12-21 it cites Abgar's Isaiah 45.1–3, with no note on the Book and
  Gospel.
- Not a row: on 2021-11-21, a Sunday, it reads the feast at the morning office and, after
  the canon's rubric, the Sunday's three at Midday (Isaiah 29.11–20, Philippians 4.8–24,
  Luke 11.1–13), as the engine does. On 2021-04-07, the Wednesday of Easter week, it
  serves what the engine serves, by the canon's Fifty Days clause (p487.037–038).
- IR-18: on 2021-12-09, a Thursday, it reads the feast's Book and Gospel at the morning
  office and prints the canon's Midday rubric with no citation, marking the day a fast. It
  is the one entry to hand taken as not reading the feast alone on such a day: its cited
  2021-09-08 shows it means the day's pair by the rubric. Etchmiadzin 2018-09-08 has the
  same Midday rubric, uncited, but on every cited September 8 but the Sunday 2024-09-08
  Etchmiadzin reads the rubric as the feast's own (§10). Reviewed 2026-12-23: IR-18 is kept as adopted (IR-18 in `inferred-rules.md`).

**Etchmiadzin 2026 and 2027**, read 2026-12-26 (`../verification/oratsoyts.md` §9), by row:
- Row 4: ✗. On 2027-02-14 the feast's four alone at Midday, as 2016 (IR-10).
- Row 7a: ✗ on the First Sunday's half. On 2027-01-17 the Barekendan's three alone at
  Midday, as 2016 (IR-23).
- Row 11: ✓. On 2026-12-09 the Wednesday's pair at the Liturgy, after the feast at the
  morning office, as the print lays it out (§7). Etchmiadzin's own 2015 and 2020 read the
  feast alone. It was ✗ against IR-19, which was withdrawn on 2026-12-27 on this evidence.
- Row 13: ✗. On 2026-09-08 and 2027-09-08 the feast's four alone, with no rubric.
- Row 15: ✓. The first-named canon's set on 2026-08-01 and 2027-07-31, Nicholas's on
  2026-12-05.
- Row 16: ✓. Its morning office on 2027-02-14 reads the eve's Book and Gospel.
- Not a row: on 2027-11-21, a Sunday, it cites the Presentation of the Virgin's seven alone
  at the Liturgy, where the engine reads the Sunday's three after them by the canon's «ըստ
  աւուր պատշաճին» (p543.038–041), as Constantinople 2021-11-21 does. And on 2027-01-01, a
  Friday, it reads the Nativity fast's third set (§15).

**Antelias 2026**, read 2026-12-27 (`../verification/oratsoyts.md` §10), by row:
- Row 11: ✗. On 2026-12-09 the feast's four alone, the day marked «Պահք», as Antelias
  2020-12-09: against the served reading since IR-19 was withdrawn. The two 2026
  calendars split on the day (§7).
- Row 13: ✓. On 2026-09-08 the day's pair, listed first, and the feast's four, as Antelias
  2020–2022 and 2025.
- Row 14: ✓. On the Bun Barekendan, 2026-02-15, "the burial only" of the Myrrhbearers'
  Gospel at the night office, uncited, as 2021-02-14.
- Row 15: ✓. The first-named canon's set on every joined day (01-19, 01-22, 08-01, 08-03,
  10-27), and Nicholas's on Saturday 12-05, as Antelias 2023 and 2025; never the second
  canon's Gospel.
- Row 18: ✗. On 2026-01-22 Cyricus's five alone, as Antelias 2021, 2023 and 2025.
- Not a row: on Saturday 2026-11-21 it prints the Advent fast's Tuesday pair (p543.061–067),
  already printed on 11-17, before the feast's seven; classed as the calendar's misprint, so
  not counted for IR-18 (Antelias 2020-11-21, a Saturday, has the feast alone). On
  2026-02-01, under the Sunday after St. Sargis's own hymn «Անսկիզբն Բանդ», it cites the
  Third Sunday after the octave's readings where the print gives that Sunday its own
  (p464.026–034); Antelias 2021 and 2024, with the same hymn, read the Sunday's own. Classed
  as the calendar's misprint (another day's readings).

The open question that is not a row: the survey of every great feast on a fast weekday
behind IR-12 (§13). What «զաւուր գիրքն» covers (§9) is settled: the Book and the Gospel
(2026-12-22). §15–§20 hold the questions that comparing the engine with twenty
Օրացոյց editions left open (`../verification/oratsoyts.md` §8.9, issue #117). None of
them changes what is served.

---

## 1. The Presentation on the Second Sunday of Lent

February 14 at Easter−42; 17 days in 1924–2532, 2 in 2001–2027 (2016, 2027).

- **Print.** The canon's only Sunday clause adds the Myrrhbearers' Gospel after «Հարց», at
  the morning office by IR-13 (Constantinople 2021 reads it at night): «Եւ եթէ ՚ի կիւրակէի
  հանդիպի, Իւղաբերից աւետարան կարդա» (p463.045–047); on a
  Lenten Sunday that is the burial Gospel alone (p466.045–048), which the engine does not
  serve (§11). It gives the Midday to the feast (p463.056–068) and is silent on the
  Sunday's own morning-office and Midday readings. The Second Volume names both on the
  day (p571.022–024). The Second Sunday's order: the morning-office Gospel Luke 4.42–5.11,
  then the Midday three (p467.061–074).
- **Sources.** The Armenian Liturgical Companion, 2027-02-14: the feast's four, then the
  Sunday's three at the Liturgy; Luke 4.42–5.11 at the morning service. For 2016-02-14 it
  also keeps the Sunday's readings (cross-source check of 2026-12-14). It lists the
  Liturgy first and the morning service after, a display order, not an order of the
  offices. sacredtradition.am, 2016-02-14: the feast alone. Vemkar, 2016-02-14: the
  feast alone (night office, morning office, Liturgy).
- **Etchmiadzin 2016-02-14, against IR-10.** At the night office it sings the Second
  Sunday's hymn and reads a Gospel it calls the Temple's, not Luke 4.42–5.11, which the
  print reads after that hymn (p467.061–066). At the morning office it reads the eve's Book
  and Gospel, as the canon gives (p463.051–053). At Midday it cites the feast's four alone,
  with none of the Sunday's three.
- **The Ճաշոց** (Presentation canon, PDF pp.59–64, read 2026-12-22) is as silent as the
  print. Its one Sunday clause adds the Myrrhbearers' Gospel (Ճաշոց PDF p62.058–059). Its
  morning office reads the evening's Book and Gospel (p62.062). Its Midday is the feast's
  four, then it passes to the evening (p64.003–006). It says nothing of the Sunday's Midday,
  and its Lenten Sundays do not mention the Presentation.
- **Engine.** The feast's readings; Isaiah 33.2–22, Romans 12.1–13.10, Matthew 5.17–48
  (IR-10). Luke 4.42–5.11 is not read: the feast's morning office reads «զերեկոյեան գիրքն
  եւ զաւետարանն» (p463.051–053) where the Sunday's morning Gospel would stand
  (maintainer, 2026-12-16; §12). The two Middays are read at one office, the feast's
  first (the engine's convention, "Order" above).
- **Decided 2026-12-22.** IR-10 stays provisional and is served as now, with Etchmiadzin
  2016 recorded against it.
- **Would settle it.** The Antelias Օրացոյց for 2027 (2027-02-14); Vemkar 2027.

## 2. The Presentation on a Sunday after the Nativity

February 14 at Easter−63 or −56; 41 days in 1924–2532, none in 2001–2027.

- **Print.** As §1. The Second Volume's rows print only «14. Կիր. Տեառնընդառաջ», with
  no Sunday number (p617.051, Easter−63; p602.001, Easter−56), unlike the Second Sunday of
  Lent (p571.022) and the Barekendan of the Catechumens (p636.017). These Sundays print a
  Midday set only (Easter−63: p464.026–034; Easter−56: p465.021–029).
- **Sources.** None to hand for any year of the type.
- **Engine.** The feast's fourteen, then the Sunday's three (IR-10).
- **Would settle it.** Any Օրացոյց for a year of the type (1954, 1960, 1965, 1971, 1982,
  1993; next 2044). The Ճաշոց's Presentation canon was read on 2026-12-22 and is silent on
  a Sunday's Midday (§1).

## 3. The Presentation on a Wednesday or Friday before Lent

February 14 at Easter−60, −58, −53, −51; 78 days in 1924–2532, 3 in 2001–2027 (2001,
2007, 2020). **Served: the feast alone.**

- **Print.** The Midday is the feast's four (p463.056–068). The canon's clause that keeps
  the day's Book is for February 13 only (p463.001–009). The day is kept as a Sunday
  (p551.007–013), and in a fast those who wish may eat fruit after the dismissal
  (p463.073–075). For a plain Friday the Second Volume prints the feast alone (p575.076,
  p591.009, p606.023). None of these says in so many words that the day's pair is
  dropped.
- **Sources.** The Armenian Liturgical Companion serves the feast alone on 2001-02-14,
  2007-02-14 and 2020-02-14 and marks the day "fast lifted". sacredtradition.am serves the
  feast alone on all three. 2020-02-14 (Friday): Etchmiadzin prints the feast's four
  alone; **Antelias prints the Friday's 2 Timothy 4.9–22 and John 7.14–23
  (p464.093–p465.006) before the feast's four.** See `docs/verification/oratsoyts.md` §5.4
  (PR #72). Antelias 2025-02-14, the Friday of the Fast of the Catechumens, prints the feast
  alone. It is not counted here, because the Second Volume moves that Friday's Jonah to
  February 13 (p622.060–062; §13).
- **Engine.** The feast's fourteen alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Whether Antelias's practice (the day's pair, first) reflects a reading of the
  print the others do not share. Inferred rule IR-12 (adopted 2026-12-16) states the feast
  alone as a rule; the survey behind it is §13.
- **Would settle it.** More Antelias and Etchmiadzin years with February 14 on a Wednesday
  or Friday before Lent (next 2031); Vemkar 2020. The Ճաշոց's Presentation canon, read
  2026-12-22, keeps the day's Book on February 13 only, as the print does (Ճաշոց PDF
  p61.018–022), and is silent on February 14 on a weekday.

## 4. The Presentation on a weekday of Lent

February 14 at Easter−48 … −38, Monday to Friday; 151 days in 1924–2532, 6 in 2001–2027
(2002, 2005, 2008, 2013, 2018, 2024). **Served: the feast alone.**

- **Print.** As §3. The Lenten weekday's readings are its Midday ones (p466.081–p467.027).
- **Sources.** The Armenian Liturgical Companion serves the feast alone on all six and
  marks the day "fast lifted"; sacredtradition.am serves the feast alone on all six.
  Etchmiadzin cites the feast's four alone on 2013-02-14 and 2024-02-14; on 2018-02-14 it
  gives the feast's office, uncited, with nothing of the day's. **Antelias 2024-02-14
  (Wednesday): the Lenten day's Exodus 1.1–2.10 and Joel 1.14–20, then the feast's four.**
- **Engine.** The feast's fourteen alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Antelias's practice, as §3: it keeps the Lenten weekday's readings here too.
  IR-12 (adopted 2026-12-16), §13.
- **Would settle it.** More Antelias years with the Presentation on a weekday of Lent (next
  2029). Antelias 1967 (1967-02-14, a Tuesday of Lent, read 2026-12-23) cites no
  readings on the pages read and settles nothing.
  The Ճաշոց's Presentation canon is silent on it (§3).

## 5. The Annunciation on Lazarus Saturday

April 7 at Easter−8; 24 days in 1924–2532, 1 in 2001–2027 (2001). **Served: the morning
readings, the feast, the Saturday's Midday (IR-11, kept by default 2026-12-22).**

- **Print.** The canon keeps the Saturday's morning hymn, Book and Gospel (Wisdom 10.9–20,
  John 11.1–54; p471.008–015), and then "begin to keep the feast … in order, and the
  rest" (p487.017–028, paraphrased). The Saturday's Midday is Proverbs 14.27–35, 1 Thessalonians
  4.12–17 and John 11.55–12.11 (p471.021–027); the epistle repeats the morning's (4.13–18 as the engine numbers it), so the
  engine serves it once, in the morning. The canon gives the Midday to the feast (p487.005–006) and
  says nothing of the Saturday's.
- **The literal reading, against IR-11.** Read literally, the canon names only the day's
  morning readings and hands the rest of the day to the feast, whose Midday readings "are
  the morning's" (p487.005–006). Where the canon means the day's Midday to stand, it says
  so: in the Fifty Days the Midday and evening readings "are of the resurrection"
  (p487.037–038). Grouping Lazarus Saturday with Great Monday to Wednesday does not carry
  its Midday either: their Books stand in the evening office (p474.004–019), which the
  feast does not take over.
- **For keeping the Midday.** The keep-by-default stance (maintainer, 2026-12-13). The
  Second Volume prints the day in the joined form "Lazarus's resurrection, — and the
  Annunciation" (p610.059–060), as it prints the Holy Week rows (p602.005, p604.005,
  p606.028), while St. Gregory's Saturday it moves (p628.021–025). And Lazarus Saturday
  stands outside the Forty Days: it resumes the Hangstean sharakan (p470.090–p471.002),
  which Lent omits (p466.042–043), and no Օրացոյց numbers it as a day of Lent. The engine
  serves it without a Lenten day number, as "Remembrance of the Raising of Lazarus" (issue
  #82).
- **Sources.** The Armenian Liturgical Companion, 2001-04-07: the Saturday's morning
  readings, the Annunciation's seven, then Proverbs 14.27–35 and John 11.55–12.11.
  sacredtradition.am, 2001-04-07: the morning readings and the seven only. No Օրացոյց to
  hand.
- **Engine.** Wisdom 10.9–20, 1 Thessalonians 4.13–18, John 11.1–54; the seven; Proverbs
  14.27–35, John 11.55–12.11 (IR-11). The print puts the day's Book and Gospel *before* the
  feast; whether the Midday pair belongs before or after the seven is open.
- **The Ճաշոց.** Its Annunciation canon (rubric at PDF p302.024–046, read 2026-12-22)
  repeats the print's word for word, the Lazarus Saturday clause and the Fifty Days clause
  included. It does not settle the question.
- **Decided 2026-12-22.** No calendar for the day is likely to come to hand, so the default
  holds: where in doubt, the engine serves more readings, not fewer. IR-11 is adopted,
  kept by default.
- **Would settle it.** The Օրացոյց for 2001 (the next such day is in 2063).

## 6. The Annunciation on a weekday of Lent

April 7 at Easter−18 … −16, −13 … −9; 127 days in 1924–2532, 7 in 2001–2027 (2003, 2006,
2011, 2014, 2017, 2022, 2025). **Served: the feast alone.**

- **Print.** «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» (p487.005–006): at the Midday,
  "the Psalm, Book and Gospel are the morning's", that is, the feast's. A Lenten weekday's
  readings are all Midday ones. The canon does not say in so many words that they are
  dropped.
- **Sources.** The Armenian Liturgical Companion serves the feast alone on all seven and
  marks the day "fast lifted". Etchmiadzin cites the feast's seven alone on 2014-04-07 and
  2025-04-07; on 2017-04-07 and 2022-04-07 it gives the feast's office, uncited, with none
  of the day's readings (it sings the Lenten weekday's penitential hymn in place of the rest
  hymn). sacredtradition.am: the feast alone on every cached year.
  **Antelias 2022-04-07 and 2025-04-07: the day's two readings, then the feast's seven.**
- **Engine.** The seven alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Antelias's practice, as §3. IR-12 (adopted 2026-12-16), §13.
- **Would settle it.** More Antelias years (next 2028); Vemkar. The Ճաշոց's Annunciation
  canon, read 2026-12-22, gives the Midday to the feast as the print does (Ճաշոց PDF
  p302.024–027) and is silent on the Lenten weekday.

## 7. December 9 on a Wednesday

The Conception of the Virgin on a Wednesday of Advent (St. James of Nisibis's fast). 88
days in 1924–2532; 2009, 2015, 2020 and 2026, next 2037. **Served: the feast's four, then
the Wednesday's pair, by the canon's rubric (decided 2026-12-27, withdrawing IR-19). The
calendars and books that read the feast alone are recorded here against it.**

- **Print.** The Conception's canon closes the Midday with «Եւ ապա զաւուր գիրքն կարդա»
  (p546.015–017), "and then read the day's Book". It names no weekday. The Wednesday has
  its own pair, set out after the canon in the fast's first week: 2 Thessalonians 2.1–16 and
  Luke 14.25–27 (p546.051–056).
- **Sources.** 2020-12-09: Antelias and Etchmiadzin both print the feast's four alone.
  Etchmiadzin 2015-12-09: the feast's four alone. **Antelias 2026-12-09** (read
  2026-12-27): the day marked «Պահք», the feast's four alone, as its 2020 edition
  (`../verification/oratsoyts.md` §10.3). **Etchmiadzin 2026-12-09** (read
  2026-12-26): the day marked «Պահք», the morning office's Book and Gospel uncited, the
  print's Midday hymn «Ծառ կենաց» (p546.016), and at the Liturgy the Wednesday's pair alone,
  2 Thessalonians 2.1–16 and Luke 14.25–27 (p546.051–056): the print's layout, the feast in
  the morning and the day's Book at Midday, as Etchmiadzin reads November 21 in 2024 and
  2025 (§13). The Companion's entry for the day, which links this page of the edition
  (§14), lists the feast alone. The Armenian Liturgical Companion: the feast alone (2020,
  2026). The Ճաշոց's Conception canon names four days on which the morning's Book and
  Gospel are read in place of the day's, among them Wednesday (Ճաշոց PDF p770.049–051); its
  first letter is read as Thursday, an open question (`../verification/chashots.md` §1b).
  sacredtradition.am: the feast's four, then the Wednesday's pair, on all four cached years
  (2009, 2015, 2020, 2026). See `docs/verification/oratsoyts.md` §5.4 and §9.4.
- **History.** Until 2026-12-23 the engine read the rubric's default, the pair. On
  2026-12-23 the maintainer adopted inferred rule IR-19, the feast alone on a Wednesday,
  judging that the agreement of the calendars, the Companion and the Ճաշոց spoke louder than
  the print's silence on the case. Etchmiadzin 2026, read on 2026-12-26, printed the pair.
- **Decided** (maintainer, 2026-12-27). IR-19 is withdrawn (`inferred-rules.md`, IR-19).
  The maintainer follows the print's unconditional rubric and the Mother See's latest
  edition, which prints the Wednesday's pair at the Liturgy on 2026-12-09. This keeps the
  day's readings, and it makes the Wednesday consistent with the Friday (§8), which keeps
  the pair by the same rubric.
- **Engine.** The feast's four in the morning, then the Wednesday's pair at Midday,
  `validated-composite`, as in 2.2.1 and PR #72.
- **Against the served reading** (recorded, not followed): Etchmiadzin 2015 and 2020 and
  Antelias 2020 and 2026, which print the feast alone (the publisher's practice,
  `../verification/oratsoyts-errata.md`); the Companion (2020, 2026); and the Ճաշոց's list.
  On 2026-12-09 the two 2026 calendars split: Etchmiadzin the pair, as served, and Antelias
  the feast alone.
- **Would reopen it.** Etchmiadzin editions after 2026 that print the feast alone on a
  Wednesday December 9 (the next is 2037), or a reading of the Ճաշոց's list that the
  maintainer takes to govern the Տօնացոյց's rubric.

## 8. September 8 or December 9 on a Friday

85 days for September 8 and 88 for December 9 in 1924–2532; September 8 in 2006, 2017 and
2023, December 9 in 2005, 2011, 2016 and 2022. **Served: the feast's four, then the
Friday's pair (kept and open, decided 2026-12-22).**

- **Print.** The Birth of the Virgin's canon closes the Midday with the same rubric
  (p527.084–086); the Conception's as §7.
- **Sources.** Antelias 2022-12-09 (Friday) and 2023-09-08 (Friday): the feast's four
  alone. Etchmiadzin cites the feast's four alone on 2016-12-09 and 2022-12-09. On
  2023-09-08 it prints the canon's rubric and then cites the feast's four, which is its
  reading of the rubric (§10). On 2017-09-08 it prints the rubric, uncited. The Ճաշոց's
  two canons keep the day's readings on a Friday: neither excepts it (Birth, PDF p.655;
  Conception, PDF p.770; `../verification/chashots.md`). The Armenian Liturgical Companion, read on
  2026-12-15: on 2022-12-09, Song 6.4–9, Malachi 3.1–2, Galatians 3.24–29 and Luke
  1.39–56 only, the day marked "fast lifted"; on 2023-09-08, Proverbs 31.29–31, Isaiah
  61.9, Galatians 3.24–29 and Matthew 1.1–17, then under "also appointed today" the
  Friday's 2 Corinthians 1.23–2.11 and Mark 6.1–6, the day also marked "fast lifted". So
  the Companion keeps the pair on one Friday and not on the other, and its "fast lifted"
  does not by itself mean the day's readings are dropped. sacredtradition.am: the feast's
  four, then the Friday's pair, on all seven cached Fridays (September 8: 2006, 2017, 2023;
  December 9: 2005, 2011, 2016, 2022).
- **Engine.** The feast's four, then the day's pair, as PR #72 has it.
- **The case each way.** For the pair: the Տօնացոյց's rubric, both Ճաշոց canons,
  sacredtradition.am (7 of 7) and the Companion on 2023-09-08. For the feast alone: Antelias
  (2022-12-09, 2023-09-08) and Etchmiadzin (2016-12-09, 2017-09-08, 2022-12-09,
  2023-09-08).
- **Decided 2026-12-22.** The pair is kept, because it serves more readings, and the
  question stays open. It is hard to call either way.
- **Would settle it.** The calendars for the next such days: September 8, 2028, and
  December 9, 2033. Antelias 1967 (1967-09-08, a Friday, read 2026-12-23) prints the
  canon's rubric «Զաւուրն գիրքն եւ զԱւետարանն կարդա» after the Midday hymn but cites
  nothing, so it is not counted.

## 9. What «զաւուր գիրքն» covers

**Settled 2026-12-22: the Book and the Gospel**, as the engine serves them (September 8 and
December 9, as PR #72 has them).

The rubric «Եւ ապա զաւուր գիրքն կարդա» (p527.084–086, p546.015–017) says "the day's
Book". The evidence that it means the Book and the Gospel:
- The third of the Mother of God's feasts, the Presentation of the Virgin, gives its
  Midday as «Սաղմոս, գիրք եւ աւետարան, ըստ աւուր պատշաճին» (p543.040–041), the day's
  Psalm, Book and Gospel.
- The canon of the Annunciation uses «աւուր» for the day's readings as a whole
  (p487.022–023, p487.029–030).
- Wherever Etchmiadzin prints the rubric, it names both the Book and the Gospel
  (2013–2020, 2023, 2024; §10).
- Constantinople 2021 names both on 2021-09-08 and cites the day's Epistle and Gospel
  (2 Corinthians 9.1–9, Mark 8.22–26); on 2021-11-21 it cites the Sunday's three under the
  Presentation of the Virgin's rubric.
- The Ճաշոց's Birth canon sets the day's Book against the morning's Book and Gospel, which
  is read instead on a Saturday (Ճաշոց PDF p655.071–072). Its Conception canon does the
  same for the days it lists (p770.049–051).

## 10. Etchmiadzin's reading of the rubric on September 8

The Birth of the Virgin in the Holy Cross fast, and on other days. **Served: the feast's
four, then the fast day's pair, as the print's rubric gives (PR #72; kept 2026-12-22).**
Antelias (2020–2022, 2025) prints the pair with the feast, the day's first.

Etchmiadzin reads the rubric differently, and consistently. It prints the canon's rubric,
naming the day's Book and Gospel, in every edition from 2013 to 2020 and in 2023 and 2024.
In seven of them it then cites the feast's own four as the Midday's readings: 2014, 2015,
2016 and 2020 (weekdays of the Holy Cross fast), 2023 (a Friday) and 2013 and 2019 (Sundays).
So for Etchmiadzin "the day's Book" is the feast's. In 2022 and 2025 it cites the feast's
four with no rubric. In 2017 (a Friday) and 2018 (a Saturday) it prints the rubric
uncited. The one exception is 2024-09-08, a Sunday: there the rubric introduces the
Sunday's three (Isaiah 13.1–11, 2 Corinthians 7.4–16, Mark 7.31–37), and the feast's
readings belong to the morning office.

The engine and Antelias read the rubric as the weekday's own readings, and so does
Constantinople 2021: on 2021-09-08 its rubric introduces the day's pair, 2 Corinthians
9.1–9 and Mark 8.22–26. The Ճաշոց supports that reading: its Birth canon sets "the day's Book" against the morning's Book and Gospel,
which it reads instead on a Saturday (Ճաշոց PDF p655.071–072). The maintainer recorded
Etchmiadzin's reading as a difference of interpretation (2026-12-22). One calendar against
the print's rubric, the Ճաշոց, Antelias and Constantinople does not change what is served.

## 11. The Myrrhbearers' Gospel on a Sunday feast

> This section holds no conflict between sources (maintainer, 2026-12-29). It records the
> evidence for two uncited Gospels of the print, and no `Basis` conflict entry cites it.

**Decided 2026-12-16: the engine should serve it where the print adds it**, as the
Տօնացոյց, the Antelias Օրացոյց and the Armenian Liturgical Companion do. The engine serves
it where the print cites it:

- at Easter, John 20.1–18, "the last section" (p483.010–012), first in `ReadingsList`, in
  `Services`' `morning` with basis `office_items` (the evening office reads it, index 0, again,
  basis `rubric`);
- from 3.0.0, on the Bun Barekendan, Matthew 27.57–61 (p466.045–047), #85's first step. It
  is first in `ReadingsList`, before the morning Gospel Matthew 6.22–7.27, in `morning` with
  basis `office_items` (IR-13: it follows the Blessing, «Ահ. դկ.», p466.044). The site lacks it on
  all 26 cached Bun Barekendans, which is outside its scope (see Sources); on the 24 that are not the Presentation it is added when
  the cache is read (`dev/source_corrections.apply_bun_barekendan_myrrhbearers`). When the Presentation falls
  on the Bun Barekendan (IR-7; 24 days in 1924–2532, 2010 and 2021 in the cache), it is read
  after the feast's four night Gospels and «Հարց», at the morning office by IR-13: the
  canon's own Sunday clause adds a Myrrhbearers' Gospel there (p463.044–047), and Matthew
  27.57–61 is the one the print cites for this Sunday; that the clause means it is our
  reading of the two rubrics. Constantinople 2021 reads it at the night office. The Companion cites Matthew 27.57–61 on 2021-02-14, and Antelias and
  Constantinople name the burial portion, uncited.

**Served since #85 (decided 2026-12-27).** On every other Sunday, the Sunday feasts, the
Sundays of Lent, Palm Sunday, the Sundays of the Fifty Days and the ordinary Sundays, it is
served from the Ժամագիրք, which prints all four (p278.001–283.013), as an item of type
`office_gospel` into a top-level `OfficeGospels`, never in `ReadingsList` or
`ReadingsRefs`: one a Sunday by the tone, `Mode.Number % 4` 1 John, 2 Luke, 3 Mark, 0
Matthew ([IR-29](inferred-rules.md#ir-29)); the burial part in Lent, Matthew's being the
Bun Barekendan's 27.57–61 ([IR-30](inferred-rules.md#ir-30)); the
resurrection part in the Fifty Days, Pentecost included ([IR-31](inferred-rules.md#ir-31)).
The Healing Gospel the Ժամագիրք reads after Psalm 112 (p304.010–012) is served the same way,
where the day has no morning Gospel of the Տօնացոյց's and is not a dominical or Cross feast
(#128). Shape, placement and counts: [`tonatsooyts-reading-services.md`](tonatsooyts-reading-services.md#the-sunday-office-gospels).

- **Print.** The Myrrhbearers' Gospel is added, with no citation, when the Nativity
  (p457.028–029), the Presentation (p463.045–047) or the Eve of the Theophany
  (p550.019–021) falls on a Sunday. On the Bun Barekendan it is cited as Matthew 27.57–61
  (p466.045–047), and on the Sundays of Lent the print reads «զթաղմանն միայն», the burial
  only (p466.047–048); Palm Sunday reads the burial only, "as on the past Sundays"
  (p471.047–049). At Easter it is John 20.1–18, "the last section", and on the Sundays of
  the Fifty Days the last section of three Gospels is read, and Matthew's in full
  (p483.010–015). So the print treats the Myrrhbearers' Gospel as the evangelists' burial
  and resurrection accounts, read in sections in a Sunday order it does not print in the
  propers (pp.453–631).
- **Sources.** The Antelias Օրացոյց names it without a citation: the burial only on
  2021-02-14 (the Presentation on the Bun Barekendan), on the Bun Barekendan and Palm
  Sunday in 2020, 2021 and 2025, and in its general notes; its Easter entries repeat the
  Fifty Days' rubric. Etchmiadzin names it, uncited, on 2020-01-05 and 2025-01-05 (the
  Eve of the Theophany on a Sunday); on 2025-04-13 (Palm Sunday) the burial only; on
  2025-06-15 (a Sunday) the burial and resurrection accounts read together. The Armenian
  Liturgical Companion cites Matthew 27.57–61 on 2021-02-14, under "also appointed".
  Constantinople 2021 names the burial portion on 2021-02-14, uncited.
  sacredtradition.am has it only at Easter, its place in the Easter Liturgy: its days list
  John 20.1–18 (in the local cache: on all 26 Easters of 2001–2026, first on 25 of them).
  - Its silence on the other Sundays is not a disagreement. The site covers the Liturgy
    and special services, and the hours' non-festal readings are out of its scope
    (maintainer, 2026-12-29). Antelias and Etchmiadzin agree with the print, so nothing
    here is in conflict, and no `Basis` conflict entry is served for it.
- **Settled 2026-12-27.** The Ժամագիրք prints the four Gospels but no Sunday order; the
  maintainer adopted the tone key (IR-29), supported by Easter (ԱՁ, John) and the Bun
  Barekendan (ԴԿ, Matthew). The burial section on the other Sundays of Lent is the
  Evangelist's burial part: Mark's, Luke's and John's are the Ժամագիրք's first paragraphs
  (Mark's ends at 16.1, p280.027, as the Տօնացոյց divides it, p483.043–045), and Matthew's
  is 27.57–61 by inference (IR-30).
- **A departure, not a question.** The 2016 Etchmiadzin Ժամագիրք divides Mark 15.42–47 |
  16.1–8, against both 1915 books; the 1915 division is served.

**The Bun Barekendan's night-office Gospel of the Crucifixion (#85; recorded 2026-12-23, not
served).** A second uncited Gospel on the same day, apart from the Myrrhbearers'. It is a
reading the print names without a citation, not a disagreement: no source cites the
passage, and none contradicts the print (maintainer, 2026-12-29). Serving it, by the tone,
comes after 3.1.0 (#85). Its psalm «Նշանեցաւ» (p466.040) waits with it: `psalm-cues.tsv`
declines it until the Gospel is served (maintainer, 2026-12-29).
- **Print.** After the Kanonaglukh, the night office reads «Այսօր անճառ», the psalm
  «Նշանեցաւ» and «Աւետարան Խաչելութեան», "the Gospel of the Crucifixion", then a song and
  the Hogwots. The «զի» clause after them gives the reason for the song and the Hogwots: in
  the great fast the Hangstean hymn and «Աստուած անեղ» are not said (p466.039–043). It
  does not say that the Gospel replaces anything. No citation is given. The word occurs in
  the print only here and in the Great Friday rubric (p478.039).
- **Scope: an inference beyond the Bun Barekendan.** The print names it on the Bun
  Barekendan alone, and no rubric of the later Sundays restates it. It may belong to every
  Sunday of Lent, through «Ի մեծ պահոց կիւրակէսն» (p466.047) and «Պահոց կիւրակէից կարգն այս
  է», "this is the order of the Sundays of the fast" (p466.059). That is an inference.
- **The Ճաշոց** was checked and gives no passage. Its night office for the day refers back to
  the Տօնացոյց (Ճաշոց PDF p83.078–088).
- **The Օրացոյցներ** (summarised).
  - Antelias 2020–2026 and Etchmiadzin 2013, 2023 and 2025 name the Gospel at this place on
    the Bun Barekendan, uncited. Antelias 2021 is the Presentation on the Bun Barekendan.
  - Etchmiadzin 2023 also names it, uncited, on the Second to Sixth Sundays of Lent.
  - Constantinople 2021 says to read it, uncited, on every Sunday until Palm Sunday.
  - None cites a passage.
- **sacredtradition.am** lacks it on all 26 cached Bun Barekendans (2001–2026: 24 plain,
  and 2010 and 2021, when the Presentation falls on the day). The hours' non-festal readings
  are out of its scope (see the Myrrhbearers' Sources above).
- **Served.** Nothing, because no source to hand cites the passage. That is 609 Bun
  Barekendans in 1924–2532 (27 in 2001–2027), and the Second to Sixth Sundays of Lent if the
  inference holds.
- **Would let it be served.** The Ժամագիրք (the Book of Hours), the likely source of the
  passage, which is not to hand; or any Օրացոյց or service book that cites it.

## 12. A Sunday's morning Gospel beside the Presentation

**Decided 2026-12-22: not read.** The engine keeps the rule decided 2026-12-16 (reversing
2026-12-15). Etchmiadzin 2016-02-14 and the Ճաշոց agree with the print's morning office,
as Antelias 2021 does (below). The question was whether a Sunday's morning-office
Gospel is read beside the Presentation: the Bun Barekendan's, Matthew 6.22–7.27 (IR-7),
and the Second Sunday of Lent's, Luke 4.42–5.11 (IR-10). The canon's Sunday clause adds
the Myrrhbearers' Gospel after «Հարց», at the morning office by IR-13 (p463.045–047;
Constantinople 2021 reads it at night), and names no Sunday Gospel,
and its morning office has a Book and Gospel of its own: «Եւ ընթեռնուցուն զերեկոյեան
գիրքն եւ զաւետարանն», "and they read the evening's Book and Gospel" (p463.051–053). The
Antelias Օրացոյց for 2021-02-14 follows that: at the morning office it reads the
evening's Book and Gospel, with no Matthew 6.22–7.27, and at Midday the feast's four and
the Sunday's three. The Armenian Liturgical Companion keeps Matthew 6.22–7.27 at the
morning service on 2021-02-14 (with the burial Gospel, Matthew 27.57–61, which the engine
serves from 3.0.0, §11), and Luke 4.42–5.11 on 2016-02-14 and 2027-02-14. Vemkar's post for
2021-02-14 lists, without service headings, the feast's fourteen readings, then Matthew
6.22–7.27, then the Sunday's three; its post for 2016-02-14 has the feast alone, under
night office, morning office and Liturgy, with none of the Second Sunday's readings. So
on the morning Gospel the sources split: Antelias, sacredtradition.am and Vemkar 2016 leave
it out, the Companion and Vemkar 2021 keep it. The maintainer
dropped both: the engine serves the feast's readings, then the Sunday's Midday three. Vemkar
contradicts itself across the two years, and its 2021 list has no service headings, so it
does not say where Matthew 6.22–7.27 is read. The
Barekendan of the Catechumens (Easter−70) prints a Midday set only (p462.038–049).

Etchmiadzin 2016-02-14, the Second Sunday of Lent, reads the eve's Book and Gospel at the
morning office. It does not read Luke 4.42–5.11, which the print reads after the Sunday's
hymn (p467.061–066): at the night office, where it sings that hymn, it reads a Gospel it
calls the Temple's (§1). The
Ճաշոց's Presentation canon has the same morning office as the print: the evening's Book and
Gospel (Ճաշոց PDF p62.062). Constantinople 2021-02-14 reads the previous evening's Book and
Gospel at the morning office too. With Antelias 2021, all the dated calendars to hand leave the
Sunday's morning Gospel out. Decided by the maintainer, 2026-12-22.

## 13. A great feast on a fast weekday: every source, by day type

The evidence behind inferred rule IR-12, adopted 2026-12-16 ([`inferred-rules.md`](inferred-rules.md)).
A fast weekday is a Monday to Friday whose own Midday is a fast day's set: a Wednesday or
Friday outside the fast-free seasons, or a weekday of Lent, of the Holy Cross fast or of
Advent's first week. A Saturday never has one in the print: its own readings are a saint's or a feast's, with a
Liturgy, even inside a fast (p467.041–059, p470.024–026; the week after Pentecost is "five
days" of fast, p504.040–043). A feast on a Saturday meets a saint, not a fast day, and the Second
Volume moves the saint (p557.038–044; p628.021–025). Lazarus Saturday and Great Saturday
are governed by the Annunciation's canon (p487.009–028), with IR-11 for Lazarus Saturday's Midday. This rests on the structure of the
services, not on the fasting: the print speaks of "the Saturdays of this fast"
(p467.042–046), and all seven Օրացոյց editions number the Saturdays of Lent as days of
Lent.
The Friday of the Fast of the Catechumens is surveyed in a row of its own. Only that Friday
of the fast has a reading, Jonah 1.1–4.11 (p463.086–p464.002), and when February 14 is
that Friday (27 days in 1924–2532) the Second Volume moves Jonah to the 13th: «13. Եշ. …
Յիշատակ Յովնանու մարգարէին» (p622.060–061), then «14. Ուր. … Պահոց. Տեառնընդառաջ»
(p622.062). The print moves the fast reading off the day rather than reading it with the
feast. So the print settles that day itself, and it is the nearest printed case IR-12
rests on. Keep-by-default applies to the Sundays and Lazarus Saturday only (IR-5, IR-7,
IR-10, IR-11); it does not reach any day in this section.
Outside the survey are three kinds of day. First, the Monday to Thursday of the Fast of
the Catechumens, which have no reading. Second, the
Monday, Tuesday and Thursday of St. James of Nisibis's fast, which are saints' days («…
բայց տօնք լինին», p546.022–023; Monday p546.024–036, Tuesday p546.037–050, Thursday
p546.057–067; 2025-12-09, a Tuesday: both calendars print the feast alone; IR-18). Third,
Sundays. The feasts with full readings that can fall on
such a day are the Presentation of the Lord (February 14), the Annunciation (April 7), the
Birth of the Virgin (September 8), the Presentation of the Virgin (November 21) and her
Conception (December 9). All five are among the days the print keeps as a Sunday
(p551.007–022).

**What the print says.**

| Feast | Where its canon puts the feast's readings | What it says of the day's own | Line ids |
|---|---|---|---|
| Presentation of the Lord | morning (vigil and eve) and Midday | nothing; its only clause that keeps the day's Book is for February 13 | p463.001–009, p463.056–068 |
| Annunciation | morning, and "the Psalm, Book and Gospel are the morning's" at Midday | nothing for a weekday of Lent; the day's Book and Gospel before the feast on Lazarus Saturday and Great Monday to Wednesday, the feast first and then the day's order on Great Thursday and Friday | p487.005–006, p487.009–028 |
| Birth of the Virgin | morning | «Եւ ապա զաւուր գիրքն կարդա» at Midday | p527.071–080, p527.084–086 |
| Presentation of the Virgin | morning | "Psalm, Book and Gospel according to the day" at Midday | p543.014–033, p543.038–041 |
| Conception | morning | «Եւ ապա զաւուր գիրքն կարդա» at Midday | p546.004–012, p546.015–017 |

The print also keeps a feast's services in a fast whose fasting stays (the Nativity
octave's days in the Fast of the Catechumens, p464.003–008; the week after Pentecost,
p504.040–043), so in the print the fasting and the readings are separate questions.

**The Օրացոյցներ** (Antelias 2020–2026; Etchmiadzin 2013–2020 and 2022–2025, read for this
table on 2026-12-21 and 2026-12-22, Etchmiadzin 2026 and 2027 on 2026-12-26, and Antelias 2026
on 2026-12-27; Etchmiadzin 2021 is
not to hand). "Pair": the day's
readings and the feast's. "Uncited": the entry gives the offices' hymns but no readings,
and is not counted.

| Day type | Antelias | Etchmiadzin |
|---|---|---|
| Presentation on the Friday of the Fast of the Catechumens (Jonah moved to the 13th, p622.060–062) | feast alone: 2025 | feast alone: 2014, 2025 |
| Presentation on a Wednesday or Friday before Lent | pair, the day's first: 2020 | feast alone: 2020 |
| Presentation on a weekday of Lent | pair, the day's first: 2024 | feast alone: 2013, 2024; uncited: 2018 |
| Annunciation on a weekday of Lent | pair, the day's first: 2022, 2025 | feast alone: 2014, 2025; uncited: 2017, 2022 |
| Birth of the Virgin on a weekday of the Holy Cross fast | pair, the day's first: 2020, 2021, 2022, 2025, 2026 | feast alone: 2014, 2015, 2016, 2020 (each after the canon's rubric, §10), 2022, 2025, 2026, 2027 |
| Birth of the Virgin on a Friday after the Assumption | feast alone: 2023 | feast alone: 2023 (after the rubric); uncited: 2017 |
| Presentation of the Virgin on a weekday of Advent's first week | pair, the day's first: 2022, 2023, 2024, 2025 | feast alone: 2013, 2014, 2016, 2019, 2022, 2023; pair: 2024, 2025 (the feast's readings in the morning office, the day's at the Liturgy); uncited: 2017, 2018 |
| Conception on a Wednesday of St. James's fast | feast alone: 2020, 2026 | feast alone: 2015, 2020; pair: 2026 (the feast's readings in the morning office, the day's at the Liturgy) |
| Conception on a Friday of Advent | feast alone: 2022 | feast alone: 2016, 2022 |
| **Where the print is silent, or moves the day's reading** (first four rows) | **pair 4, feast alone 1** | **pair 0, feast alone 7** (10 with the uncited) |
| **Where the print keeps the day's** (the other rows) | **pair 9, feast alone 4** | **pair 3, feast alone 19** |

Constantinople 2021, the one edition of that See read (2026-12-23), has one day of this
table: 2021-09-08, the Birth of the Virgin on a weekday of the Holy Cross fast, where it
reads the pair, the feast at the morning office and the day's pair at Midday.

The Friday of the Fast of the Catechumens is in the tally: Antelias 2025-02-14 and
Etchmiadzin 2014-02-14 and 2025-02-14 print the feast's four alone, and each prints Jonah
on the 13th (Antelias cites it, Jonah 1.1–4.11; Etchmiadzin names the Book of Jonah,
uncited). So Antelias's tally on the first four rows is pair 4 (the print silent),
feast alone 1 (the Second Volume moving Jonah).

Antelias keeps the pair on every weekday of the Holy Cross fast and of Advent's first week
(9 of 9), and on every day where the print is silent (4 of 4); where the Second Volume
moves Jonah off the feast's day it reads the feast alone (1 of 1). It prints the feast alone on
a Wednesday of St. James's fast (2020-12-09, 2026-12-09) and on the running Fridays (2022-12-09,
2023-09-08). Etchmiadzin prints the feast alone on every day of these types where it cites
readings, except November 21 in 2024 and 2025 and December 9, 2026 (which the engine now
follows, IR-19 being withdrawn, §7). On those three days it
reads the feast's readings at the morning office and the day's pair at the Liturgy, as the
print lays them out. On September 8 it reads the canon's rubric as naming the feast's own readings (§10).
The Annunciation in Holy Week, which the canon settles, is outside the count: on
2020-04-07 (Great Tuesday) both calendars keep the day's readings with the feast's.

**sacredtradition.am (cache, 2001–2026).**

| Day type | Feast alone | Pair, the feast first |
|---|--:|--:|
| Presentation on a Wednesday or Friday before Lent | 3 | 0 |
| Presentation on a weekday of Lent | 6 | 0 |
| Annunciation on a weekday of Lent | 7 | 0 |
| Birth of the Virgin on a weekday of the Holy Cross fast | 0 | 15 |
| Birth of the Virgin on a Friday after the Assumption | 0 | 3 |
| Presentation of the Virgin on a weekday of Advent's first week | 0 | 19 |
| Conception on a Wednesday of St. James's fast | 0 | 4 |
| Conception on a Friday of Advent | 0 | 4 |
| **Total** | **16** | **45** |

In Holy Week (2004, 2009, 2020, 2023) the site serves the day's readings with the feast's,
as the canon gives.

**The Armenian Liturgical Companion (as already recorded).** The feast alone, marked "fast
lifted", on every date of the first two rows in 2001–2027 (3 + 6 + 7 = 16, §3, §4, §6). The
Conception alone on 2020-12-09, 2026-12-09 (Wednesdays) and 2022-12-09 (Friday). The Birth
of the Virgin's pair on 2023-09-08 (Friday), also marked "fast lifted" (§8). The Holy Cross
fast and November 21 not checked.

**The Ճաշոց** (read 2026-12-22; `../verification/chashots.md`). The Birth canon's Midday
rubric excepts only Saturday, when the morning's Book and Gospel are read instead (Ճաշոց PDF
p655.071–072). So on every fast weekday it keeps the day's readings, as the Տօնացոյց does.
The Conception canon's rubric excepts four days (p770.049–051). The first is printed «Է»
on the scan, most likely a misprint for «Ե», Thursday (maintainer, 2026-12-22). The others
are Saturday, Monday and Wednesday: the last letter is «Դ», with no cross-stroke, not «Գ».
So the Ճաշոց reads the Conception alone on a Wednesday and keeps the day's readings on a
Tuesday and a Friday. Whether the first letter is Thursday is an open question
(`../verification/chashots.md` §1b): read as Tuesday, the list would leave out Thursday
instead. Its Presentation canon (PDF pp.59–64) and Annunciation canon (PDF
p302.024–046) are as silent on a fast weekday as the print.

**What the engine serves now** (every day in 1924–2532). The feast alone on the 356 days
where the print is silent: the Presentation on a Wednesday or Friday before Lent (78) or a
weekday of Lent (151), the Annunciation on a weekday of Lent (127). The feast and the day's
readings wherever a canon says so: September 8 (435), November 21 on a weekday of Advent's
first week (435), December 9 on a Wednesday or Friday (88 and 88), and the Annunciation in Holy Week (103). On no fast weekday does the engine keep a fast day's readings beside a feast
without a printed rubric. On a Saturday it serves the feast alone: February 14 on a
Saturday of Lent (25 days) and April 7 at Easter−15 (16 days; the Second Volume moves St.
Gregory's Saturday to March 24, p628.021–025). Under IR-18 it also serves the feast alone
on September 8, November 21 and December 9 on a Saturday (88, 88 and 85 days), and on
December 9 on a Monday, Tuesday or Thursday (86, 88 and 86): 521 days; on those days the
Midday reads the feast's readings again (IR-26). From 2026-12-23 to 2026-12-27 IR-19 also
served the Conception alone on a Wednesday (88 days); it was withdrawn, and the Wednesday
keeps the day's pair.

## 14. Which days are marked a fast (IR-25)

How a fast is marked is decided by inferred rule IR-25, adopted 2026-12-24
([`inferred-rules.md`](inferred-rules.md#ir-25), with the table of every class and source).
It changes names and `is_fast` marks, no reading. Three disagreements are recorded there and
summarised here.

- **A feast on an ordinary Wednesday or Friday** (tier 3: February 14, September 8,
  December 9, and the Exaltation's Wednesday and Friday). The print provides no decision.
  **Served: the weekly fast lifted, as Etchmiadzin prints it** (every edition read) and as
  the Companion marks it. Antelias (but for 2021-09-15; 2026 marks the Exaltation's
  Wednesday and Friday), Constantinople 2021 and
  sacredtradition.am keep the fast.
- **The Assumption octave's Wednesday and Friday** (tier 2). **Served: no fast**, by the
  print's festal layout (p524.087–089, p525.028, p525.047), with Etchmiadzin and the
  Companion (2025-08-20, 08-22). Antelias marks the fast from 2022 (not in 2020 or 2021; 2026 marks it too),
  Constantinople in 2021, and sacredtradition.am every year.
- **A feast inside a named fast or Lent** (tier 1). The print keeps the fast
  («անլուծանելի», p464.003–008, p504.040–043; p463.073–075), and so does every calendar
  read. **Served: the fast stands.** The Companion lifts it on its "Feast of the Lord" days
  even here (2025-02-14, 04-07, 09-08, 11-21, 12-09, and 2026-12-09, where the row it cites
  and the Օրացոյց 2026 the Companion links both print «Պահք»; that page, its scan viewer's
  "Oratsooyts 2026, p. 182", was shown by the maintainer in a screenshot on 2026-12-24, and
  the edition is in hand since 2026-12-26). Etchmiadzin 2026 and 2027 mark every class as
  the engine does (`../verification/oratsoyts.md` §9.5). Not followed: the print is clear.

**Would settle it.** For tier 3, a rubric or ruling on a great feast on an ordinary
Wednesday or Friday, or Etchmiadzin editions that keep the fast on one; for tier 2, an
Etchmiadzin edition marking the Assumption octave's Wednesday or Friday.

One record pulls against tier 3 and is left as it is: on a Friday September 8 or December
9 the engine reads the feast and then the Friday's pair (§8, kept and open, 2026-12-22),
the readings of a fast day on a day it no longer marks a fast. Etchmiadzin, which lifts the
fast, reads the feast alone there.

## 15. The Nativity fast's numbered days on January 1

The Fast of the Nativity and Theophany (December 30 to January 4). The four numbered sets
are read on 2,088 days in 1924–2532, 94 in 2001–2027. **Served: the sets in order on the
fast's days that are not a Friday, Saturday or Sunday, by inferred rule IR-22 (adopted
2026-12-23).**

- **Print.** After "and no feasts occur" (p549.033–034) come four days headed by ordinal
  only, «Յառաջնում աւուր», "on the first day", to the fourth (p549.035–058), then the
  Friday's own set (p549.059–064). The print does not say on which dates the numbered days
  fall (IR-22).
- **Sources.** Of the numbered days, Etchmiadzin cites only January 1's, and its editions
  do not agree with each other (`../verification/oratsoyts.md` §8.7):
  - as the engine: 2013 (a Tuesday, the second set), 2014, 2020 and 2025 (Wednesdays, the
    third), 2015 and 2026 (Thursdays, the third);
  - 2016 and 2027 (Fridays): the third day's set (p549.047–052), where the print gives the
    Friday its own (p549.059–064). In both years Peter and Paul and the Sons of Thunder take
    the Monday and Tuesday, so the Friday is the fast's third day; both editions name it
    so and head it with the Friday's hymn («Հրց. Հնգ.», p549.059), and cite the third set;
  - 2019 (a Tuesday): the first day's set (p549.035–041), where 2013, with the same
    weekdays, has the second.
  Antelias 2020–2026 place the sets as the engine does on every day checked (IR-22; 2026:
  the third set on Thursday January 1, the Friday's set on January 2); on
  Friday 2021-01-01 Antelias and Constantinople 2021 read the Friday's set, and Antelias
  2024 reads the first to fourth sets on January 1–4. sacredtradition.am serves the same
  on every cached year.
- **Engine.** 2016-01-01 and 2027-01-01: Hebrews 13.10–16, Luke 21.34–38 (the Friday's).
  2019-01-01: Hebrews 10.1–18, Luke 20.9–18 (the second set).
- **Open.** In 2016 and 2027 the fast's first day is December 30 by either mapping, so
  January 1 is its third, and both editions name it so; but they then read the third set on
  a Friday that has its own. Two editions eleven years apart, in the
  same week, are a practice, not a slip: since 2026-12-26 they are classed as the
  publisher's own reading (`../verification/oratsoyts-classes.tsv`; until then 2016 was
  classed as a misprint). 2019 fits neither mapping and stays a misprint. Antelias and
  Constantinople 2021, in the same week, read the Friday's set, as the engine.
- **Would settle it.** An Etchmiadzin edition that cites every day of the fast; a rubric
  outside pp.453–551 that dates the numbered days.

## 16. The Genocide martyrs on April 24

The Holy Martyrs of the Armenian Genocide (canonized April 23, 2015), named on April 24
from 2015: 518 days in 2015–2532, 13 in 2015–2027. Before 2015 April 24 names no such
observance (91 days in 1924–2014, 14 in 2001–2014; the maintainer's decision, 2026-12-27,
`../observance-name-corrections.md` §9). April 24 always falls on Great Saturday, Easter or
a day of the Fifty Days. **Served: the day's own readings, with the martyrs named from
2015.**

- **Print.** The 1915 book predates the canonization and gives the martyrs no proper. The
  day reads what its place in Eastertide gives it: when April 24 is the Fifth day of
  Easter, for example, that day's set (p485.062–075).
- **Sources** (summarised; checked 2026-12-25 with `dev/verify_oratsoyts.py`). Every edition
  that cites readings on April 24 cites the day's own, in whole or in part, except
  Etchmiadzin 2015: Antelias 2020–2026, Etchmiadzin 2013, 2014, 2016, 2019 and 2022–2027,
  and Constantinople 2021. Etchmiadzin 2020 cites none. Etchmiadzin 2015-04-24, the
  Twentieth day of Eastertide, cites Acts 4.13–31, James 1.13–27 and Matthew 5.1–12: the
  Fifth day of Easter's set (p485.062–075), which fell on April 24 in 2014. The 2013–2015
  text carries other days' readings from year to year as well (`../verification/oratsoyts.md`
  §8.2, §8.8). It is classed as the calendar's misprint, not a proper for the martyrs.
- **Engine.** The day's readings: on 2015-04-24 the Twentieth day of Eastertide's six; on
  2025-04-24, the Fifth day of Easter, the set Etchmiadzin 2015 cites.
- **Open.** Whether the martyrs have readings of their own. The print cannot say, and no
  calendar to hand cites a proper for them.
- **Would settle it.** A Mother See calendar or rubric that sets out a proper for April 24.

## 17. The Annunciation in the Fifty Days

April 7 at Easter+1 … +16; 267 days in 1924–2532, 12 in 2001–2027 (2002, 2005, 2008,
2010, 2013, 2015, 2016, 2018, 2021, 2024, 2026, 2027). **Served, by the print: the
feast's seven at the morning office with the day's morning Gospel, then the day's Midday
and evening readings.**

- **Print.** «Իսկ ՚ի ճաշուն եւ յերեկոյին՝ սաղմոսք եւ գիրք եւ աւետարանք յարութեան են»
  (p487.037–038): at Midday and in the evening "the psalms, Books and Gospels are the
  Resurrection's". The feast's readings stay in the morning office, and the day's Gospel
  is read after them (p487.028–031). This is printed, not an inferred rule: the feast's
  Midday re-reading of the morning (p487.005–006) is not served on these days
  (`dev/print_pass/services.py`, `FIFTY_DAYS`).
- **Sources** (`../verification/oratsoyts.md` §8.8; issue #117). Each edition's readings
  are within the engine's; they differ on where the feast's readings are read.
  - Etchmiadzin 2013 (2013-04-07, New Sunday) cites the feast's Epistle and Gospel at
    Midday. Etchmiadzin 2015 (the Third day of Easter) and 2016 (the Twelfth day of
    Eastertide) cite the feast's seven at Midday.
  - Antelias 2021 (the Fourth day of Easter), 2024 (New Sunday) and 2026 (the Third day of
    Easter) cite the day's readings and then the feast's seven at the Liturgy.
  - Etchmiadzin 2024 (New Sunday) cites the day's readings, as the print gives them.
  - Etchmiadzin 2026 (the Third day of Easter) and 2027 (the Eleventh day of Eastertide)
    read the Annunciation's Book and Gospel and then the day's Gospel at the morning office,
    and cite the feast's seven at Midday, as 2013, 2015 and 2016.
  - Constantinople 2021 (2021-04-07) reads the feast's seven at the morning office and the
    day's at Midday, as the engine does.
  - The Ճաշոց's Annunciation canon repeats the Fifty Days clause word for word (§5).
- **Engine.** 2021-04-07: the feast's seven and Luke 24.36–40 at the morning office; Acts
  3.22–4.12, James 1.1–12 and Luke 24.36–40 again at Midday; Luke 24.13–35 in the evening,
  and Luke 24.36–40 read again at the evening dismissal.
- **Open.** The office, not the readings. Etchmiadzin 2013, 2015, 2016, 2026 and 2027 read
  the feast's at Midday, which the print gives to the Resurrection. Antelias reads both sets there.
  The print is clear, and the engine follows it.
- **Would settle it.** A rubric of the Mother See placing the feast at Midday. Its 2026 and
  2027 editions (read 2026-12-26) keep the practice of 2013–2016.

## 18. The Sundays after the Transfiguration in a year of four or five

**Served: the print's rubric.**

- **Print.** After the Third Sunday after the Transfiguration (p518.050), the rubric
  (p519.041–049) gives the later Sundays the Sundays after the Nativity octave, by how many
  the year has. With four Sundays, the fourth reads the Second Sunday after the octave
  (p460.012). With five, the fourth and fifth read the Second and Third (p460.031). With
  six, the fourth to sixth read the First (p459.077–090), Second and Third.
- **Sources** (`../verification/oratsoyts.md` §8.4). Etchmiadzin 2013 (07-28, 08-04), 2015
  (08-02) and 2016 (07-24, 07-31) read the six-Sunday arrangement in years of four or five:
  on the fourth, the First Sunday after the Nativity octave's Isaiah 54.1–13, 1 Timothy
  1.1–11, John 2.1–11 (p459.077–090), then the Second's. Etchmiadzin 2014 and 2019–2025,
  every Antelias edition and Constantinople 2021 follow the print where they print these
  Sundays (Antelias and Etchmiadzin 2024 on 07-28 and 08-04, Constantinople on 08-01).
- **Engine.** 2013-07-28: Isaiah 58.13–59.7, 1 Timothy 4.12–5.10, John 3.13–21 (the Second
  Sunday after the octave's, p460.012). 2013-08-04: Isaiah 62.1–11, 2 Timothy 2.15–19, John
  6.39–47 (the Third's, p460.031).
- **Open.** Only as a record. The rubric is clear, and the engine serves it. Etchmiadzin's
  2013–2016 text departs from it; its editions from 2019 do not (2017 and 2018 cite no
  readings). Classed as the publisher's own reading.
- **Would reopen it.** A later edition, or a rubric of the Mother See, that reads the
  six-Sunday arrangement in a shorter year.

## 19. Etchmiadzin's Barekendan Sundays

A Sunday that is both a numbered Sunday and the Barekendan of a fast, or the last Sunday
before the Nativity fast. **Served: the Barekendan's own proper, as the print heads it.**

- **Print.** In a three-week year "the Fourth Sunday becomes the Barekendan" of the Holy
  Cross fast (p526.079–089), and the Barekendan has its own proper (p527.053–061); the
  Fourth Sunday's proper (p526.090–p527.006) belongs to the added week of a four-week year.
  Before the Nativity fast, a Sunday among the great feasts reads its own proper, «Իսկ ՚ի
  կիւրակէին» (p549.025–032), and the Second Volume's row gives the Fifth Sunday of Advent
  that proper's hymn «Նախայաւիտեան» (p588.014–015). The Fifth Sunday's own proper is
  p547.081–089. The Barekendan of the Catechumens has its own proper (p462.038–049).
- **Sources** (`../verification/oratsoyts.md` §5.2, §8.5). Some editions read the numbered
  Sunday's readings with the Barekendan's hymns:
  - the Holy Cross fast: the Fourth Sunday's in Etchmiadzin 2014 (09-07) and 2015 (09-06),
    and in Antelias 2021 (09-05) and 2022 (09-04). Etchmiadzin 2016, 2020, 2022 (09-04),
    2023, 2025, 2026 (09-06) and 2027 (09-05), Antelias 2020, 2023, 2025 and 2026 (09-06), and Constantinople 2021 (09-05, with
    «Եսյ. 14.1-11» for Isaiah 13.1–11) read the Barekendan's;
  - the Nativity fast: the Fifth Sunday of Advent's in Etchmiadzin 2022 (12-25) and 2023
    (12-24), and in Antelias 2021 (12-26) and 2022 (12-25). Antelias 2020, 2023, 2025 and 2026 (12-27),
    Constantinople 2021 (12-26) and Etchmiadzin's other editions that cite the day read the
    pre-fast proper, among them 2027-12-26, a Fifth Sunday of Advent as in 2022 and 2023;
  - the Fast of the Catechumens: Etchmiadzin 2015 reads the Second Sunday after the
    Nativity's (p460.012) on its Barekendan, 01-25, and the next two Sundays run on (02-01
    the Third Sunday's, 02-08 the Sunday after St. Sargis's, p464.026);
  - the Assumption fast: Antelias 2022 reads the Third Sunday after the Transfiguration's
    (p518.050) on its Barekendan, 08-07 (§5.2).
  Two more entries are slips, not this pattern: Etchmiadzin 2014-02-09 and Antelias
  2024-12-22 (§8.5).
- **Engine.** 2014-09-07: Isaiah 13.1–11, 2 Corinthians 7.4–16, Mark 7.31–37. 2022-12-25:
  Isaiah 41.4–14, Hebrews 7.11–25, Luke 19.12–28. 2015-01-25: Isaiah 61.10–62.9, 2 Timothy
  2.15–26, John 6.15–21.
- **Open.** Whether these editions read the print's rubric otherwise, or only set the
  Sunday's readings without it. Each publisher reads the Barekendan's proper in its other
  years, and the print heads the proper by the Barekendan. Classed as the publisher's own
  reading; no change.
- **Would settle it.** A rubric that gives a numbered Sunday's readings to a Barekendan;
  later editions. Etchmiadzin 2026 and 2027 read the Barekendan's own proper on every
  Barekendan Sunday (01-25, 08-09, 09-06, 12-27; 01-17, 08-08, 09-05, 12-26), and so does
  Antelias 2026 (01-25, 02-15, 06-14, 07-05, 08-09, 09-06, 09-20, 11-15, 12-06; the pre-fast
  proper on 12-27).

## 20. Constantinople 2021's rubric-only Middays

2021-07-12 and 07-13 (the second and third days of the Transfiguration), 2021-09-26 (the
Holy Cross of Varag) and 2021-10-24 (the Discovery of the Cross). **Served: the morning
office's readings, read again at Midday as the print's rubrics give (on 07-12 and 07-13 the
morning placement is inferred rule IR-13).**

- **Print.** Each canon says the Midday's Book and Gospel are the morning's: «Գիրք եւ
  Աւետարան առաւօտեանն է» (p516.040–041), and the same at p516.065–066, p536.005–006 and
  p539.077–078. The register has these as `reread` rows (`reading-services.tsv`). The
  Midday re-read is printed on all four days. On 09-26 and 10-24 the print also names
  the morning office before the readings («Առաւօտու երգ», p535.078, p539.062). On 07-12 and
  07-13 it does not: the morning placement rests on inferred rule IR-13 (register rows
  p516.028–035 and p516.054–060, "inferred rule IR-13: the service").
- **Constantinople 2021** (checked 2026-12-25). On each day it cites the four readings, the
  same as the engine's, at the morning office, as the engine places them, and at Midday it
  prints the same rubric with no citation. `dev/verify_oratsoyts.py` compares a day's
  Liturgy citations only, so it reported these as rubric-only days and compared nothing
  (`../verification/oratsoyts.md` §8.8).
- **Engine.** The same four readings at the morning office and at Midday: for example,
  2021-09-26, Proverbs 3.18–26, Isaiah 65.22–25, Galatians 6.14–18, Matthew 24.30–36.
- **Open.** Nothing about the readings: the edition, the print and the engine agree. The
  entry is kept because the cross-edition count shows these four days as uncompared.
- **Would settle it.** A checker that reads the morning office's citations would count
  them.
