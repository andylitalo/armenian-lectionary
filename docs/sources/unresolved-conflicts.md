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
under an inferred rule ([`inferred-rules.md`](inferred-rules.md): IR-4, IR-5 and IR-7
adopted, IR-10 and IR-11 provisional), and the question is recorded here. These rules are
acceptable for now and will be reviewed again later (maintainer, 2026-12-16); IR-11 is
flagged for that review (§5), and so is the Sunday's morning Gospel beside the
Presentation (§12, row 16). On a fast weekday, Monday to Friday, a great feast is read
alone unless its canon says to read the day's readings too (IR-12, adopted 2026-12-16);
Antelias's practice, which keeps the day's, is recorded here. A Saturday is not a fast
weekday in the print's structure (§13).

**Order.** Where both sets are read, the engine lists the feast's readings first and the
day's after, as it does on
September 8, November 21, December 9, IR-5 and IR-7, and as the Armenian Liturgical
Companion does. sacredtradition.am lists the feast first on September 8, November 21 and
December 9 (45 of 45 cached weekdays in fasts) and the movable day first in Holy Week and
on Lazarus Saturday. The Antelias Օրացոյց prints the day's first on every weekday where it
prints both (10 of 10, §13), and the feast's first on 2021-02-14. Every such order is open.

**Sources.** Line ids (`p463.045`) are the grabar-ocr book-wide run's. Calendars are cited
by edition and date (`resources/oratsoyts/`). The Ճաշոց is cited by page only, as evidence
of practice; it is not a source of truth where it differs from the Տօնացոյց (maintainer,
2026-12-13). Its pages for these questions: the Presentation canon PDF pp.59–63, as the
Companion cites it (the Feb 13 eve and vigil rubric on p.61); the Annunciation canon PDF
pp.300–301 (its rubric in small print on printed p.296); the end of the Birth of the Virgin's canon PDF p.655
(printed 229); the Conception's canon PDF p.769, with its Midday rubric on the following
page (printed 344).

## Where the engine departs from each source

One row per case where what the engine serves differs from a source: a reading the engine
adds that a source lacks, or one a source has that the engine omits. ✓: the source serves
what the engine serves; ✗: it differs (how); —: no dated evidence. Dates in parentheses.
The counts are days in 1924–2532, then the years in 2001–2027. "See" is the section below
or the inferred rule that holds the evidence.

| # | Case | Engine serves | sacredtradition.am | Antelias | Etchmiadzin | Companion | See |
|--:|---|---|---|---|---|---|---|
| | **A. The engine adds the day's own readings beside a feast (inferred rules)** | | | | | | |
| 1 | Annunciation on the Sixth Sunday of Lent, IR-5 (23; 2019) | the Sunday's morning Gospel Luke 21.5–38, the feast's seven, the Sunday's Midday three | ✗ drops the Sunday's Midday three | — | — | ✓ | IR-5 |
| 2 | Presentation on the Bun Barekendan, IR-7 (24; 2010, 2021) | the feast, the Sunday's Midday three | ✗ the feast alone | ✓ (2021) | — | ✗ (2021) adds Matt 6.22–7.27 at the morning service | §12, IR-7 |
| 3 | Presentation on the Barekendan of the Catechumens, IR-7 (6; none) | the feast, the Sunday's Midday three | — | — | — | — | IR-7 |
| 4 | Presentation on the Second Sunday of Lent, IR-10 (17; 2016, 2027) | the feast, the Sunday's Midday three | ✗ the feast alone (2016) | — | — | ✗ (2016, 2027) adds Luke 4.42–5.11 at the morning service | §1, §12, IR-10 |
| 5 | Presentation on a Sunday after the Nativity, IR-10 (41; none) | the feast, the Sunday's three | — | — | — | — | §2, IR-10 |
| 6 | Annunciation on Lazarus Saturday, IR-11 (24; 2001) | the morning set, the feast, Prov 14.27–35 and John 11.55–12.11 | ✗ drops Prov 14.27–35 and John 11.55–12.11 | — | — | ✓ | §5, IR-11 |
| 7 | Nativity octave on the Barekendan of the Catechumens, IR-4 (7; 2008) | the octave's three Gospels, Col 2.8–15, Luke 2.21, the Sunday's three | ✗ lacks Col 2.8–15 and Luke 2.21 | — | — | ✓ | IR-4 |
| | **B. A great feast on a fast weekday** | | | | | | |
| 8 | Presentation on a Wednesday or Friday before Lent (78; 2001, 2007, 2020) | the feast alone | ✓ | ✗ (2020) adds the day's pair, listed first | ✓ (2020) | ✓ "fast lifted" | §3, IR-12 |
| 9 | Presentation on a weekday of Lent (151; 6 years) | the feast alone | ✓ | — | — | ✓ | §4, IR-12 |
| 10 | Annunciation on a weekday of Lent, Monday to Friday before Holy Week (127; 7 years) | the feast alone | ✓ | ✗ (2022, 2025) adds the day's two, listed first | ✓ (2025) | ✓ | §6, IR-12 |
| 11 | December 9 on a Wednesday (88; 2009, 2015, 2020, 2026) | the feast, then the day's pair, by the print's rubric «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" | ✓ (2009, 2015, 2020, 2026) | ✗ the feast alone (2020) | ✗ the feast alone (2020) | ✗ the feast alone (2020, 2026) | §7 |
| 12 | September 8 or December 9 on a Friday (85 and 88; Sep 8: 2006, 2017, 2023; Dec 9: 2005, 2011, 2016, 2022) | the feast, then the day's pair, by the same rubric | ✓ (all seven) | ✗ the feast alone (2022-12-09, 2023-09-08) | — | mixed: ✓ (2023-09-08) lists the pair as "also appointed"; ✗ (2022-12-09) the feast alone, "fast lifted" | §8 |
| 13 | September 8 on another weekday of the Holy Cross fast (350; 16 years) | the feast, then the day's pair, by the same rubric | ✓ (all 15 cached years) | ✓ (2020–2022, 2025), the day's pair listed first | ✓ (2020, the rubric, naming the day's Book and Gospel); ✗ the feast alone (2025) | not checked | §10 |
| | **C. Other departures** | | | | | | |
| 14 | The Myrrhbearers' Gospel when a feast falls on a Sunday (the print adds it: p457.028–029, p463.045–047, p550.019–021; cited as Matt 27.57–61 on the Bun Barekendan, p466.045–047, and "the burial only" on the Sundays of Lent, p466.047–048) | not yet: decided 2026-12-16 that it should be served where the print adds it; the engine change is a later PR | ✓ omits it | ✗ has it (2021-02-14, "the burial only") | ✗ names it on a Sunday January 5 (2020, 2025), uncited | ✗ lists it (2021-02-14, Matt 27.57–61, under "also appointed") | §11 |
| 15 | Joined day "A, — and B": the first-named canon's readings, IR-2 (5 crowded days) | the first-named canon | ✓ (about 120 days) | ✗ 2020–2022 read the second canon's Gospel; ✓ 2023, 2025 | ✓ (2025) | — | IR-2 |
| 16 | A Sunday's morning Gospel beside the Presentation: the Bun Barekendan's Matt 6.22–7.27 (IR-7; 24; 2010, 2021) and the Second Sunday of Lent's Luke 4.42–5.11 (IR-10; 17; 2016, 2027). **Open; flagged for review.** Vemkar splits: it keeps the Gospel in 2021 (one unlabelled list) and has the feast alone in 2016 | not read: inferred from the canon's morning office, which reads the evening's Book and Gospel in that slot (p463.051–053); the print never says the Sunday's Gospel is dropped | ✓ omits it (the feast alone; 2010, 2016, 2021) | ✓ (2021) the morning office reads the eve's «Գիրքն եւ զԱւետարանն» | — | ✗ keeps it at the morning service (2021, 2016, 2027) | §12, IR-7, IR-10 |

The open questions that are not a row: what «զաւուր գիրքն» covers (§9), and the survey of
every great feast on a fast weekday behind IR-12 (§13).

---

## 1. The Presentation on the Second Sunday of Lent

February 14 at Easter−42; 17 days in 1924–2532, 2 in 2001–2027 (2016, 2027).

- **Print.** The canon's only Sunday clause adds the Myrrhbearers' Gospel at the night
  office: «Եւ եթէ ՚ի կիւրակէի հանդիպի, Իւղաբերից աւետարան կարդա» (p463.045–047); on a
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
  feast alone (night office, morning office, Liturgy). No Օրացոյց to hand.
- **Engine.** The feast's readings; Isaiah 33.2–22, Romans 12.1–13.10, Matthew 5.17–48
  (IR-10). Luke 4.42–5.11 is not read: the feast's morning office reads «զերեկոյեան գիրքն
  եւ զաւետարանն» (p463.051–053) where the Sunday's morning Gospel would stand
  (maintainer, 2026-12-16; §12). The order of the two Middays is open.
- **Would settle it.** An Օրացոյց for 2016 or 2027; the Ճաշոց's Presentation canon;
  Vemkar 2027.

## 2. The Presentation on a Sunday after the Nativity

February 14 at Easter−63 or −56; 41 days in 1924–2532, none in 2001–2027.

- **Print.** As §1. The Second Volume's rows print only «14. Կիր. Տեառնընդառաջ», with
  no Sunday number (p617.051, Easter−63; p602.001, Easter−56), unlike the Second Sunday of
  Lent (p571.022) and the Barekendan of the Catechumens (p636.017). These Sundays print a
  Midday set only (Easter−63: p464.026–034; Easter−56: p465.021–029).
- **Sources.** None to hand for any year of the type.
- **Engine.** The feast's fourteen, then the Sunday's three (IR-10).
- **Would settle it.** Any Օրացոյց for a year of the type (1954, 1960, 1965, 1971, 1982,
  1993; next 2044); the Ճաշոց's Presentation canon.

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
  (PR #72).
- **Engine.** The feast's fourteen alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Whether Antelias's practice (the day's pair, first) reflects a reading of the
  print the others do not share. Inferred rule IR-12 (adopted 2026-12-16) states the feast
  alone as a rule; the survey behind it is §13.
- **Would settle it.** More Antelias and Etchmiadzin years with February 14 on a Wednesday
  or Friday; the Ճաշոց's Presentation canon; Vemkar 2020.

## 4. The Presentation on a weekday of Lent

February 14 at Easter−48 … −38, Monday to Friday; 151 days in 1924–2532, 6 in 2001–2027
(2002, 2005, 2008, 2013, 2018, 2024). **Served: the feast alone.**

- **Print.** As §3. The Lenten weekday's readings are its Midday ones (p466.081–p467.027).
- **Sources.** The Armenian Liturgical Companion serves the feast alone on all six and
  marks the day "fast lifted"; sacredtradition.am serves the feast alone on all six. No
  Օրացոյց to hand.
- **Engine.** The feast's fourteen alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Whether Antelias, which keeps a weekday's readings in §3 and §6, would keep a
  Lenten weekday's here. IR-12 (adopted 2026-12-16), §13.
- **Would settle it.** An Օրացոյց for 2024, 2018 or 2013 (Antelias and Etchmiadzin); the
  Ճաշոց's Presentation canon.

## 5. The Annunciation on Lazarus Saturday

April 7 at Easter−8; 24 days in 1924–2532, 1 in 2001–2027 (2001). **Served: the morning
readings, the feast, the Saturday's Midday (IR-11, kept 2026-12-16; to be reviewed again by
the maintainer).**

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
- **Would settle it.** The Օրացոյց for 2001; the Ճաշոց's Annunciation canon and its
  rubric; the maintainer's review of IR-11.

## 6. The Annunciation on a weekday of Lent

April 7 at Easter−18 … −16, −13 … −9; 127 days in 1924–2532, 7 in 2001–2027 (2003, 2006,
2011, 2014, 2017, 2022, 2025). **Served: the feast alone.**

- **Print.** «Սաղմոս եւ Գիրք եւ Աւետարան՝ առաւօտեանն է» (p487.005–006): at the Midday,
  "the Psalm, Book and Gospel are the morning's", that is, the feast's. A Lenten weekday's
  readings are all Midday ones. The canon does not say in so many words that they are
  dropped.
- **Sources.** The Armenian Liturgical Companion serves the feast alone on all seven and
  marks the day "fast lifted". Etchmiadzin 2025-04-07: the feast's seven alone.
  sacredtradition.am: the feast alone on every cached year. **Antelias 2022-04-07 and
  2025-04-07: the day's two readings, then the feast's seven.**
- **Engine.** The seven alone, as 2.2.0 (maintainer, 2026-12-15).
- **Open.** Antelias's practice, as §3. IR-12 (adopted 2026-12-16), §13.
- **Would settle it.** More Etchmiadzin and Antelias years (2003, 2006, 2011, 2014, 2017);
  the Ճաշոց's Annunciation canon and its rubric; Vemkar.

## 7. December 9 on a Wednesday

The Conception of the Virgin on a Wednesday of Advent (St. James of Nisibis's fast).

- **Print.** The Conception's canon closes the Midday with «Եւ ապա զաւուր գիրքն կարդա»
  (p546.015–017), "and then read the day's Book"; the Wednesday's pair is p546.051–056.
- **Sources.** 2020-12-09: Antelias and Etchmiadzin both print the feast's four alone. The
  Armenian Liturgical Companion: the feast alone (2020, 2026). sacredtradition.am: the
  feast's four, then the Wednesday's pair, on all four cached years (2009, 2015, 2020,
  2026). The classical Ճաշոց's Conception canon (PDF p.769, its Midday rubric on the
  following page) names Thursday, Saturday, Monday and Wednesday (printed p.344), in the
  maintainer's reading, so Wednesday is among them. The Ճաշոց is not a source of truth
  where it differs from the Տօնացոյց (maintainer, 2026-12-13). See
  `docs/verification/oratsoyts.md` §5.4 (PR #72).
- **Engine.** The feast's four, then the day's pair (`validated-composite`, as in 2.2.0 and
  PR #72), as the Տօնացոյց's rubric gives.
- **Would settle it.** More Օրացոյց years with December 9 on a Wednesday; a second witness
  to the Ճաշոց's practice.

## 8. September 8 or December 9 on a Friday

- **Print.** The Birth of the Virgin's canon closes the Midday with the same rubric
  (p527.084–086); the Conception's as §7.
- **Sources.** Antelias 2022-12-09 (Friday) and 2023-09-08 (Friday): the feast's four
  alone. No Etchmiadzin year to hand. The Armenian Liturgical Companion, read on
  2026-12-15: on 2022-12-09, Song 6.4–9, Malachi 3.1–2, Galatians 3.24–29 and Luke
  1.39–56 only, the day marked "fast lifted"; on 2023-09-08, Proverbs 31.29–31, Isaiah
  61.9, Galatians 3.24–29 and Matthew 1.1–17, then under "also appointed today" the
  Friday's 2 Corinthians 1.23–2.11 and Mark 6.1–6, the day also marked "fast lifted". So
  the Companion keeps the pair on one Friday and not on the other, and its "fast lifted"
  does not by itself mean the day's readings are dropped. sacredtradition.am: the feast's
  four, then the Friday's pair, on all seven cached Fridays (September 8: 2006, 2017, 2023;
  December 9: 2005, 2011, 2016, 2022).
- **Engine.** The feast's four, then the day's pair, as PR #72 has it.
- **Would settle it.** Etchmiadzin for 2022 or 2023; the Ճաշոց's Birth canon (end, PDF
  p.655, printed 229) and Conception canon.

## 9. What «զաւուր գիրքն» covers

The rubric «Եւ ապա զաւուր գիրքն կարդա» (p527.084–086, p546.015–017) says "the day's
Book". Whether that means the Book alone or the Book and Gospel is open. Etchmiadzin
2020-09-08 quotes the rubric and names both the Book and the Gospel. The third of the
Mother of God's feasts, the Presentation of the Virgin, gives its Midday as «Սաղմոս, գիրք
եւ աւետարան, ըստ աւուր պատշաճին» (p543.040–041), the day's Psalm, Book and Gospel. The
engine reads both (Sep 8 and Dec 9, as PR #72 has them). The canon of the Annunciation uses «աւուր» for the
day's readings as a whole (p487.022–023, p487.029–030). Would settle it: the Ճաշոց for a
day the rubric covers; more Օրացոյց years in the Holy Cross fast.

## 10. Etchmiadzin 2025-09-08

The Birth of the Virgin in the Holy Cross fast. Etchmiadzin 2025 lists the feast's four
alone, while Etchmiadzin 2020 quotes the rubric, naming the fast day's Book and Gospel
without citing them, and
Antelias (2020–2022, 2025) prints the pair with the feast. The engine serves the feast's
four, then the fast day's pair, as the print's rubric gives (PR #72). Would settle it:
whether the Mother See changed its practice between 2020 and 2025 (the 2021–2024
Etchmiadzin calendars).

## 11. The Myrrhbearers' Gospel on a Sunday feast

**Decided 2026-12-16: the engine should serve it where the print adds it**, as the
Տօնացոյց, the Antelias Օրացոյց and the Armenian Liturgical Companion do. The engine change
is a later PR; until then the engine does not serve it, on any Sunday.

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
  sacredtradition.am never has it.
- **Open.** Which Myrrhbearers' Gospel the print means on a Sunday feast outside Lent and
  the Fifty Days (the Nativity, the Eve of the Theophany, the Presentation on a Sunday
  after the Nativity).
- **Would settle it.** The Sunday order of the Myrrhbearers' Gospels (the Ժամագիրք, or the
  Տօնացոյց's general rubrics outside pp.453–631, not transcribed); the Companion's
  citation for a Sunday January 5 (2020, 2025) or January 6 (2019).

## 12. A Sunday's morning Gospel beside the Presentation

**Open; flagged for review** (maintainer, 2026-12-18). The engine keeps the rule decided
2026-12-16 (reversing 2026-12-15), but the sources split, so the question stays open until
it is reviewed with the other inferred rules. Whether a Sunday's morning-office
Gospel is read beside the Presentation: the Bun Barekendan's, Matthew 6.22–7.27 (IR-7),
and the Second Sunday of Lent's, Luke 4.42–5.11 (IR-10). The canon's Sunday clause adds
the Myrrhbearers' Gospel at the night office (p463.045–047) and names no Sunday Gospel,
and its morning office has a Book and Gospel of its own: «Եւ ընթեռնուցուն զերեկոյեան
գիրքն եւ զաւետարանն», "and they read the evening's Book and Gospel" (p463.051–053). The
Antelias Օրացոյց for 2021-02-14 follows that: at the morning office it reads the
evening's Book and Gospel, with no Matthew 6.22–7.27, and at Midday the feast's four and
the Sunday's three. The Armenian Liturgical Companion keeps Matthew 6.22–7.27 at the
morning service on 2021-02-14 (with the burial Gospel, Matthew 27.57–61, which the engine
does not serve, §11), and Luke 4.42–5.11 on 2016-02-14 and 2027-02-14. Vemkar's post for
2021-02-14 lists, without service headings, the feast's fourteen readings, then Matthew
6.22–7.27, then the Sunday's three; its post for 2016-02-14 has the feast alone, under
night office, morning office and Liturgy, with none of the Second Sunday's readings. So
on the morning Gospel the sources split: Antelias, sacredtradition.am and Vemkar 2016 leave
it out, the Companion and Vemkar 2021 keep it. The maintainer
dropped both: the engine serves the feast's readings, then the Sunday's Midday three. Vemkar
contradicts itself across the two years, and its 2021 list has no service headings, so it
does not say where Matthew 6.22–7.27 is read. The
Barekendan of the Catechumens (Easter−70) prints a Midday set only (p462.038–049). Still
open: Etchmiadzin's practice (an Etchmiadzin Օրացոյց for 2021, 2010 or 1999 would show
it).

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
Also outside the survey are three kinds of day. First, the weekdays of the Fast of the
Catechumens. Only the Friday has a reading, Jonah 1.1–4.11 (p463.086–p464.002), and when
February 14 is that Friday the Second Volume moves Jonah to the 13th: «13. Եշ. …
Յիշատակ Յովնանու մարգարէին», then «14. Ուր. … Պահոց. Տեառնընդառաջ» (p622.060–062). The
print moves the fast reading off the day rather than reading it with the feast
(2025-02-14: both calendars print the feast alone, and Jonah on the 13th). Second, the
Monday, Tuesday and Thursday of St. James of Nisibis's fast, which are saints' days («…
բայց տօնք լինին», p546.022–023; Monday p546.024–036, Tuesday p546.037–050, Thursday
p546.057–067; 2025-12-09, a Tuesday: both calendars print the feast alone). Third,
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

**The Օրացոյցներ (all seven editions).** "Pair": the day's readings and the feast's.

| Day type | Antelias (2020–2023, 2025) | Etchmiadzin (2020, 2025) |
|---|---|---|
| Presentation on a Wednesday or Friday before Lent | pair, the day's first: 2020 | feast alone: 2020 |
| Annunciation on a weekday of Lent | pair, the day's first: 2022, 2025 | feast alone: 2025 |
| Birth of the Virgin on a weekday of the Holy Cross fast | pair, the day's first: 2020, 2021, 2022, 2025 | pair: 2020 (the feast's four and the rubric for the day's Book and Gospel); feast alone: 2025 |
| Birth of the Virgin on a Friday after the Assumption | feast alone: 2023 | — |
| Presentation of the Virgin on a weekday of Advent's first week | pair, the day's first: 2022, 2023, 2025 | pair: 2025 (the feast's readings in the morning office, the day's at the Liturgy) |
| Conception on a Wednesday of St. James's fast | feast alone: 2020 | feast alone: 2020 |
| Conception on a Friday of Advent | feast alone: 2022 | — |
| **Where the print is silent** (first two rows) | **pair 3, feast alone 0** | **pair 0, feast alone 2** |
| **Where the print keeps the day's** (the other rows) | **pair 7, feast alone 3** | **pair 2, feast alone 2** |

Antelias keeps the pair on every weekday of the Holy Cross fast and of Advent's first week
(7 of 7) and on the Friday before Lent. It prints the feast alone on a Wednesday of St.
James's fast (2020-12-09) and on the running Fridays (2022-12-09, 2023-09-08). The Annunciation in
Holy Week, which the canon settles, is outside the count: on 2020-04-07 (Great Tuesday)
both calendars keep the day's readings with the feast's.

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

**The Ճաշոց.** The Birth canon's Midday rubric excepts only Saturday (PDF p.655, printed
229), so on a fast weekday it keeps the day's readings, as the Տօնացոյց does. The
Conception canon's excepts Thursday, Saturday, Monday and Wednesday in the maintainer's
reading (printed p.344, the page after PDF p.769), so it reads the feast alone on a
Wednesday and not on a Friday. Its Presentation and Annunciation canons (PDF pp.59–63,
pp.300–301) have not been read for this question.

**What the engine serves now** (every day in 1924–2532). The feast alone on the 356 days
where the print is silent: the Presentation on a Wednesday or Friday before Lent (78) or a
weekday of Lent (151), the Annunciation on a weekday of Lent (127). The feast and the day's
readings wherever a canon says so: September 8 (435), November 21 on a weekday of Advent's
first week (435), December 9 on a Wednesday or Friday (176), and the Annunciation in Holy
Week (103). On no fast weekday does the engine keep a fast day's readings beside a feast
without a printed rubric. On a Saturday it serves the feast alone: February 14 on a
Saturday of Lent (25 days), April 7 at Easter−15 (16 days; the Second Volume moves St.
Gregory's Saturday to March 24, p628.021–025) and November 21 on a Saturday (88 days).
