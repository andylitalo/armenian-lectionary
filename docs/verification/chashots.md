# The Ճաշոց: where it differs from the Տօնացոյց

The Ճաշոց (*Chashots'*, the Lectionary) printed in Jerusalem in 1967 (the "classical
Ճաշոց" of `../sources/inferred-rules.md` and `oratsoyts.md`; the Companion's scan of it is
labelled "Jashots (Jerusalem 1967)", `../sources/calendar-checks.md` §4) is a second opinion
on how to read the Տօնացոյց (Jerusalem, 1915). It is not a source of readings. Where it
differs from a clear Տօնացոյց, the engine follows the Տօնացոյց (maintainer, 2026-12-13),
with two registered exceptions, plain printed spans served as the Ճաշոց's excerpts: Palm
Sunday's Midday Song of Songs reading (inferred rule IR-20) and the Holy Forefathers' 1
Samuel (IR-21). It is read as evidence of practice, where the print's rubric is unclear or
does not reach a case.

Pages are cited as `unresolved-conflicts.md` cites them: the page of the scanned PDF, with
the book's printed page where it was noted. Line ids (`p546.015`) are the Տօնացոյց's, from
the grabar-ocr book-wide run. Lines read in the machine draft of the Ճաշոց (its own
grabar-ocr run, 2026-12-22, not checked by a person) are cited as "Ճաշոց PDF p522.077": PDF
page and line of the Ճաշոց, never a Տօնացոյց id. That run is private until the edition's
licensing is settled, so its text is not quoted here: only its line ids and verse numbers.

## 1. Read so far (2026-12-11 to 2026-12-30)

| Canon | Ճաշոց | The Տօնացոյց | Agrees? | The engine |
|---|---|---|---|---|
| The Birth of the Virgin (Sep 8) | The canon's Midday rubric adds that on a Saturday the morning's Book and Gospel are read (PDF p.655, printed 229) | The Midday closes with «Եւ ապա զաւուր գիրքն կարդա», "and then read the day's Book" (p527.084–086) | Yes, on every weekday | The feast's four, then the day's pair |
| The Conception of the Virgin (Dec 9) | The canon's Midday rubric (PDF p.769, the rubric on the following page) names Thursday, Saturday, Monday and Wednesday (printed p.344), in the maintainer's reading. On a Wednesday the feast would be read alone | The same rubric, with no weekday excepted (p546.015–017); a Wednesday in St. James of Nisibis's fast has its own Midday pair (p546.051–056) | **No**, on a Wednesday | On a Wednesday the feast's four, then the Wednesday's pair, by the Տօնացոյց's rubric (`../sources/unresolved-conflicts.md` §7). Inferred rule IR-19 read the feast alone there, as the Ճաշոց does, from 2026-12-23 until it was withdrawn on 2026-12-27. On a Monday, Tuesday, Thursday or Saturday the feast alone (IR-18), its readings read again at Midday (IR-26) |
| The Holy Forefathers | One Genesis heading «Ընթերցուածս ՚ի Ծննդոց։ Գլ. Դ. 1։» over ten excerpts: 4.1-8, 5.3-11, 5.23-24, 5.32, 9.28-29, 14.14-20, 25.7-11, 35.27-29, 49.32-50.13 (the 1895 numbering) and 50.24-26. Then Numbers 20.23 to «…տունն Իսրայէլի», Deuteronomy 34.5-12 and Joshua 24.29-33. Then 1 Samuel «Գլ. ԺԵ. 34»: 15.34, 15.35 to «…ի վերայ Սաւուղայ», and 25.1 to «…յԱրիմաթեմ». PDF p.594 for the Genesis heading, as the Companion cites it; printed pp.168–171, read from the maintainer's copy | Genesis «Դ. 1 – Ծ. 26», marked «Քաղուածոյ է ընթերցուածս», "this reading is excerpted" (p518.008–010). 1 Samuel «ԺԵ. 34. Եւ գնաց սամուէլ. վ. ԺԶ. 13. յարիմաթեմ» (p518.016–017): one run to the anointing of David, whose last verse, 16:13, ends «…գնաց յԱրիմաթեմ» | Genesis: yes. The print gives the excerpts' outer verses and says the reading is excerpted. 1 Samuel: **no**, as for Palm Sunday's Midday (§1a). The opening and the last word are the same, but the print gives one run to 16:13 and marks no excerpt; its line is taken to refer to the Ճաշոց's excerpted reading, so 25.1 is inferred from the Ճաշոց, not printed (maintainer, 2026-12-29) | The readings sacredtradition.am serves, which are the Ճաշոց's (decided 2026-12-11; 1 Samuel 2026-12-18 and 2026-12-29), one entry per excerpt: inferred rule IR-21 (`../sources/inferred-rules.md`) |
| Wednesday of Pentecost week | «Պօղոսի առաքելոյն ՚ի Գաղատացւոց թղթոյն է ընթերցուածս. Գլ. Դ. 1», from «Զայս ասեմ. ցորքան ժամանակս ժառանգն տղայ է» to «…եւ ժառանգ Աստուծոյ»: Galatians 4.1-7. PDF p.501, printed 75 | «Գաղ. Գ. 1. Զայս ասեմ. վ. 7. ժառանգ աստուծոյ» (p505.022–024): chapter Գ (3), with chapter 4's opening and closing words | Yes, once the print's Գ is read as the misprint for Դ (`tonatsooyts-errata.md` §1) | Galatians 4.1-7 (`dev/source_corrections.CITATION_CORRECTIONS`) |
| Saturday of Pentecost week | «ըստ Ղուկասու. Գլ. Դ. 14», from «Եւ դարձաւ Յիսուս զօրութեամբ Հոգւոյն ՚ի Գալիլեա» to «…՚ի բերանոյ նորա»: Luke 4.14-22. PDF pp.508–509, printed 82–83 | «Ղուկ. Գ. 14. Եւ դարձաւ յիսուս. վ. 22. ՚ի բերանոյ նորա» (p506.023–025): chapter Գ (3), with chapter 4's words | Yes, as for Galatians | Luke 4.14-22 (`dev/source_corrections.CITATION_CORRECTIONS`) |
| Great Thursday, the Absolution of Penitents | Headed «Գլ. Ժ. 19», from «Ունիմք այսուհետեւ, եղբարք, համարձակութիւն» to «Ահ մեծ է անկանել ՚ի ձեռս Աստուծոյ կենդանւոյ»: Hebrews 10.19-31, then Luke 7.36. PDF p.198, printed 192 | «Եբր. Ժ. 19. Ունիմք այսուհետեւ. վ. 21. աստուծոյ կենդանւոյ» (p475.056–058): verse 21, with verse 31's closing words; the print has the same reading as «… վ. 31» at p479.006–007 | Yes, once the print's «վ. 21» is read as the misprint for 31 (`tonatsooyts-errata.md` §1) | Hebrews 10.19-31, as sacredtradition.am serves it |
| The feast of Holy Etchmiadzin, the evening | At the evening, at the tenth hour, the morning's Book read again, then Matthew 24.27-35 (Ճաշոց PDF p522.077-p523.025, printed 96–97) | «Յերեկոյին ՚ի տասն ժամուն … Աւետարան Մատթ. ԻԴ. 27. Զի որպէս փայլակն. վ. 36. բանք իմ մի անցցեն» (p508.073-081): «36» is a misprint for 35 (`tonatsooyts-errata.md` §1) | Yes | Matthew 24.27-35 at the evening, in place of sacredtradition.am's Matthew 14.27-36, which neither book reads on the feast (`dev/source_corrections.CITATION_CORRECTIONS`, 2026-12-22) |
| Tuesday of the Twelve Prophets, Obadiah | Headed 1:21, then the formula and the words of 1:21 only (Ճաշոց PDF p606.061-065, printed 180; image) | «Ա. 20. Այսպէս ասէ տէր եւ ելցեն … վ. 21» (p518.091-092): the formula, then 1:21 | Yes, on the words; the print numbers the formula 20 (`tonatsooyts-errata.md` §4) | Obadiah 1.21, as served (`print-serve.tsv`, decided 2026-12-22) |
| Theophany, Exodus | Exodus 15.22-27, to the end of 15:27 (Ճաշոց PDF p12.027-053, printed 6) | «ԺԵ. 22 … վ. 26. եւ փորձեաց զնա» (p458.010-011): the words end 15:25, the number says 26 | The print's end is unclear twice over; the Ճաշոց settles it at 27 (`tonatsooyts-errata.md` §4) | Exodus 15.22-27, as served (`print-serve.tsv`, decided 2026-12-22) |
| The Friday before the Ninth Sunday of the Holy Cross, the Gospel | Headed 8:40, read to the end of 8:48 (Ճաշոց PDF p730.002-036, printed 304; image) | «Ղուկ. Ը. 40. Եւ իբրեւ դարձաւ. վ. 47. ՚ի խաղաղութիւն» (p541.036-037): the words end 8:48, the number says 47 | Yes, on the words; «47» is a misprint for 48 (`tonatsooyts-errata.md` §1) | Luke 8.40-48, as served |
| Theodosius and the Children, Isaiah (read on Abgar's Tuesday in 14 Second Volume sections) | Isaiah 45, ending at 45:2 (Ճաշոց PDF p48.034) | «Եսայ. ԽԵ. 1 … վ. 2» (p461.025–026), against Abgar's own Isaiah, to verse 3 (p547.073–074); the Second Volume's «Գիրք և աւետարան Թէոդոսինն են» (p612.009 and 13 more) gives Abgar's Tuesday Theodosius's Book and Gospel | Yes | Isaiah 45.1-2 on Theodosius's day and, from 3.1.0, on those Tuesdays (`dev/source_corrections.SECOND_VOLUME_READS_DAYS`) |
| Palm Sunday, the Opening of the Doors | After the same door dialogue and hymn, John 12.44-50 at the bema; the rubric adds that the Տօնացոյցs put another Gospel there by mistake (Ճաշոց PDF p176.079-p177.070) | «Աւետարան Յովհ. ԺԲ. 12. Ի վաղիւ անդր. վ. 23 … Զայս աւետարանս ՚ի բեմն կարդա» (p473.070-074): John 12.12-23, the procession's Gospel, read again | **No**: another Gospel at the same place | Both: the print's John 12.12-23 again, then John 12.44-50, which sacredtradition.am serves on the day, at the Opening of the Doors (`../sources/inferred-rules.md`, IR-17, adopted 2026-12-22) |

The Wednesday difference was the only one found to 2026-12-18; §1a adds a second and a
third (Nune and Mane's Song, and Palm Sunday's Midday, a plain span the Ճաշոց reads as a
cento), Palm Sunday's door Gospel (the last row) a fourth, and the Holy Forefathers' 1 Samuel
(below) a fifth, a plain span the Ճաշոց reads as excerpts. On the Wednesday, both 2020 calendars also read
the feast alone on 2020-12-09 (`oratsoyts.md` §5.4, decision 11), and so does the Armenian
Liturgical Companion (`../sources/inferred-rules.md`, IR-8; `../sources/unresolved-conflicts.md`
§7). The engine follows the Տօնացոյց's rubric there, because the rubric names no exception.
From 2026-12-23 the maintainer had it read the feast alone, by inferred rule IR-19, since
the print does not speak to the Wednesday and the Ճաշոց and the calendars agree. IR-19 was
withdrawn on 2026-12-27: the maintainer follows the print's rubric and Etchmiadzin 2026,
which reads the Wednesday's pair (`oratsoyts.md` §9.4), so the Ճաշոց's Wednesday is recorded
here as a difference, not served.

In the Galatians, Luke and Great Thursday rows the Ճաշոց agrees with the print once a
misprinted number is corrected. Galatians, Luke and Hebrews were read in the Companion's
scan (2026-12-18), so their PDF pages are the scan's. The book numbers its pages twice:
Great Thursday is printed p.192 (PDF p.198), and Pentecost week, later in the book, printed
pp.75–83 (PDF pp.501–509).

The Etchmiadzin, Obadiah and Exodus rows were read in the machine draft of the whole Ճաշոց
(2026-12-22), so their PDF pages are that run's; Obadiah's heading was checked on the page
image. None of them is a difference. In each the Ճաշոց settles what the engine serves
where the print or the source is in doubt: Etchmiadzin's evening Gospel, which
sacredtradition.am gives as Matthew 14.27-36, and the two readings `print-serve.tsv` held
until then (decided by the maintainer, 2026-12-22). The Luke 8.40 row was read in the
maintainer's scan (2026-12-21), then in the same draft and on its page image (2026-12-25).

The Palm Sunday row was read in the same run. There the print's rubric is clear, so the
engine keeps John 12.12-23 at the door. John 12.44-50, which the print gives the day nowhere
and sacredtradition.am serves on it, is read after it, at the Ճաշոց's place for it: inferred
rule IR-17 (maintainer, 2026-12-22).

The Holy Forefathers' 1 Samuel is read as the Ճաշոց reads it. The print gives one run, 15:34
to «ԺԶ. 13. յարիմաթեմ», with no excerpt note; the Ճաշոց reads 15:34-35 and 25:1, stopping on
the same word inside 25:1. The print's line is taken to refer to that excerpted reading:
- the feast names Samuel, not David, and reads each named forefather's death;
- the print reads «Մահ Դաւթի» on David's day;
- the closing word is the Ճաշոց's.
So 25:1 is inferred from the Ճաշոց, not printed: inferred rule IR-21
(`../sources/inferred-rules.md`, which gives the full case; maintainer, 2026-12-18 and
2026-12-29). The engine serves 15.34-35 and 25.1, as sacredtradition.am does. The Antelias Օրացոյց prints 15.34–16.13
in all seven editions compared (2020–2026), and the Companion lists it, both after the Տօնացոյց's number. So 1 Samuel
is a difference, as Palm Sunday's Midday is: a plain printed span the Ճաշոց excerpts, served
as the Ճաշոց's excerpts by an inferred rule. The Genesis excerpts are no difference: the
print marks its single span as excerpted, and the Ճաշոց prints the excerpts. Of the other readings, Numbers runs to the chapter's last verse. That is
20:29 in the 1895 text and 20:30 in Nor Ejmiatsin, which is how the print numbers it
(`tonatsooyts-errata.md` §4). Joshua runs past 24:32 to «…՚ի լերինն Եփրեմայ» in 24:33, which confirms the misprint
«վ. 23» (§1 there).

Neither rubric names Friday, so on a Friday September 8 or December 9 the Ճաշոց does not
depart from the Տօնացոյց (`../sources/unresolved-conflicts.md` §8).

## 1a. The Song of Songs (read 2026-12-22)

Read in the machine draft of the Ճաշոց (grabar-ocr's book-wide OCR, not yet checked by a
person), with the page image where a verdict needed it. Its line ids are the **Ճաշոց's**,
cited "Ճաշոց PDF p524.024" (PDF page and line), not the Տօնացոյց's. Verses are the 1895
Grabar Bible's, mapped by the words; the Armenian addition after 8:14 is numbered as the
engine serves it, chapter 9.

| Canon | Ճաշոց | The Տօնացոյց | Agrees? | The engine |
|---|---|---|---|---|
| The virgins Nune and Mane | One reading, headed 8:14: 8:14, then 3:1-4, then the addition's verses 3-6 (9.3-6); the addition's 1-2 are not read. Ճաշոց PDF p524.024-054, printed p.98, read from the image; the column break falls between 3:4 and 9:3 on the same page, so nothing is missing | «Ը. 14 … վ. 24. անտխեղծ» (p509.024–025): 8:14 and the whole addition, the same citation as Juliana and Basilla's (p544.027–028) | **No.** The Ճաշոց reads 3:1-4 inside the reading and leaves out the addition's 1-2; under the same heading it reads Juliana and Basilla's text otherwise | The Տօնացոյց, whose citation is clear: Song of Solomon 8.14, Song of Solomon 9.1-6, and the source's separate Song of Solomon 3.1-4, kept under the keep-readings rule (maintainer, 2026-12-22; inferred rule IR-33) |
| The Assumption and its fourth and seventh days | 4:9-15, then the addition's sixth verse (Ճաշոց PDF p621.008-034). The canon gives three days in turn and repeats them three times (Ճաշոց PDF p631.043), so days 4 and 7 read day 1's | 4:9-15, then «Ը. 14. Տէր արար զքեզ … անտխեղծ» (p523.019–022) | Yes | Song of Solomon 4.9-15, Song of Solomon 9.6 |
| The virgins Thecla, Barbara and Pelagia; Juliana and Basilla | 8:14, then the addition 1-6, its first verse from the second clause (Ճաշոց PDF p693.057-076; p754.025-044) | «Ը. 14 … վ. 14. մարմին անտխեղծ» (p537.013–014); «… վ. 24. անտխեղծ» (p544.027–028) | Yes | Song of Solomon 8.14, Song of Solomon 9.1-6 |
| The Annunciation; the Presentation | 1:1-11, continuous, ending at 1:11's first clause (Ճաշոց PDF p300.037-076; p745.008-047) | «Ա 1 … վ. 11» (p486.073–074), «Ա. 1 … վ. 11» (p543.020–021) | Yes | Song of Solomon 1.1-11 |
| Palm Sunday, Midday | A cento under one heading, with no inner numbers: 1:1-4; a phrase from the middle of 1:6; 1:9; 1:10 and 1:11's first clause; an echo of 1:2b; 5:10a, its words reversed; 2:3. All on one page (Ճաշոց PDF p170.024-055, printed p.164, image) | «Ա. 1 … վ. Բ. 3» (p471.086–087) | Yes, but for the 5:10 phrase, outside the print's bounds, and for the verses the print's plain span holds and the Ճաշոց leaves out | The Ճաշոց's pieces, by inferred rule IR-20 (maintainer, 2026-12-22): Song of Solomon 1.1-4, 1.6, 1.9-11, 1.2, 5.10, 2.3, with `printed` the print's Song of Solomon 1.1-2.3 |
| Palm Sunday, morning | A cento under one heading, with no inner numbers, closed by the same note as the print's: 2:8; 2:9a; 2:10b-13a; 2:13b-14a; 2:14b; 2:15; 2:16; 4:16b; 6:8b; 6:9; 6:10; 6:11a. It ends inside 6:11, after 6:10's words, not at 7:12 (Ճաշոց PDF p167.013-054, printed p.161, image) | «Բ. 8 … վ. Զ. 11», marked as gathered «աստուստ եւ անտուստ» (p471.058–061) | Yes | The Ճաշոց's pieces, by inferred rule IR-20 (maintainer, 2026-12-22): Song of Solomon 2.8-16, 4.16, 6.8-11, with `printed` the print's Song of Solomon 2.8-6.11. The source's separate 4.16 and 6.9-11 lie inside the printed span and are not served, so they are read once (maintainer, 2026-12-22) |

The excerpts of the two Palm Sunday centos are served as their 1895 bases, from
`../sources/print-alignment.tsv` (rows p471.058-059 and p471.086-087). This rests on the
Ճաշոց, not on the print, and is registered as inferred rule IR-20
(`../sources/inferred-rules.md`): for the morning reading the print marks the cento but
names no pieces, and for the Midday reading it prints a plain span. Elsewhere the Տօնացոյց
governs where it is clear; for Nune and Mane it is, so the Ճաշոց's text is recorded here
and not served.

## 1b. The canons behind the inferred rules (read 2026-12-22; the Presentation of the Virgin, 2026-12-27)

Read in the machine draft, and for the Conception's rubric on the page image of the full
scan. Line ids are the Ճաշոց's. Where the Տօնացոյց is silent, the Ճաշոց is too. The two
Midday rubrics of the Mother of God's three feasts add weekday exceptions the Տօնացոյց does
not print: on those days the morning's Book and Gospel are read at Midday in place of the
day's. The Birth's Saturday, the Presentation of the Virgin's Saturday and the Conception's
Thursday (as read), Saturday and Monday agree with what the engine serves: the feast alone
(IR-18), and its readings again at Midday (IR-26). The Conception's Wednesday, the
difference in §1, is not served (IR-19, withdrawn 2026-12-27).

| Canon | Ճաշոց | The Տօնացոյց | Bears on |
|---|---|---|---|
| The Presentation of the Lord, PDF pp.59–64 (printed 53–58) | The February 13 clause: in the Fast of the Catechumens or in Lent, the day's Book is read at the Midday of the 13th (Ճաշոց PDF p61.018–022). The one Sunday clause adds the Myrrhbearers' Gospel at the night office (p62.058–059). The morning office reads the evening's Book and Gospel (p62.062). The Midday is the feast's four, then the evening (p64.003–006). Nothing on a Sunday's Midday or on a weekday's readings; the Lenten Sundays do not mention the Presentation | The same: p463.001–009, p463.045–047, p463.051–053, p463.056–068 | Silent, like the print: IR-7, IR-10, IR-12 (`../sources/unresolved-conflicts.md` §1–4, §12) |
| The Annunciation, rubric at PDF p302.024–046 (printed 296) | The Midday is the morning's Psalm, Book and Gospel. Then the clauses for Palm Sunday and the great days, for Lazarus Saturday and Great Monday to Wednesday, for the Fifty Days and for the Sunday of the World Church | Word for word p487.005–041 | Silent, like the print: IR-5, IR-11, IR-12 (§5–6) |
| The Birth of the Virgin, PDF p.655 (printed 229) | The Midday rubric, "then read the day's Book", and on a Saturday the morning's Book and Gospel instead (Ճաշոց PDF p655.071–072) | The rubric with no exception (p527.084–086) | The Saturday: IR-18, and the morning's readings again at Midday, IR-26. "The day's Book" set against "the morning's Book and Gospel": the Book and the Gospel (§9, settled 2026-12-22) |
| The Presentation of the Virgin, PDF p.746 | The Midday rubric, the Psalm, Book and Gospel "according to the day", and on a Saturday the morning's Book and Gospel instead (Ճաշոց PDF p746.082–083) | The rubric with no exception (p543.038–041) | The Saturday: IR-18 and IR-26 |
| The Conception, PDF p.770 (printed 344) | The same rubric, and on four days the morning's Book and Gospel instead (Ճաշոց PDF p770.049–051). The scan reads the first day «Է», not «Ե»: the letter lacks Ե's large bowl. The last is «Դ», Wednesday: it has no cross-stroke, so it is not «Գ». The others are Saturday and Monday | The rubric with no exception (p546.015–017) | «Է» is most likely a misprint for «Ե», Thursday, since a seventh day of the week would be Saturday, which the list names next (maintainer, 2026-12-22). So the list is Thursday, Saturday, Monday and Wednesday: IR-18 and IR-26 for Thursday, Saturday and Monday; Wednesday is §7. It leaves out Tuesday, which IR-18 reads as the feast alone. Whether the letter is Thursday is open (below) |

The machine draft reads the Conception's first letter as «Է» too. The full-resolution scan
confirms it, so the letter is the print's, not an OCR error. The crops checked are kept
outside the repository.

**Open question: which day the «Է» names** (recorded 2026-12-27). The list at p770.050 is
read as Thursday («Ե»), the letter closest to «Է» in shape; the scan's letter looks like
«Է». A list of Tuesday («Գ»), Saturday, Monday and Wednesday would also make sense: Saturday
and the Monday, Tuesday and Wednesday of St. James of Nisibis's fast. Then Thursday is the
day left out. That fits the Տօնացոյց, where December 9 on a Thursday falls
before the fast, on the Fathers of Egypt's day (p545.036). Neither reading changes what is
served: IR-18 reads the feast alone on a Tuesday and a Thursday alike, and IR-26 reads its
readings again at Midday on both (`../sources/inferred-rules.md`). Read as Tuesday, the
Ճաշոց would support IR-26 on a Tuesday, which now rests on IR-18 and the calendars, and not
on a Thursday. Read as «Ե», the list runs forward through the week from Thursday
(Thursday, Saturday, Monday, Wednesday); read as «Գ», it does not (Tuesday, Saturday,
Monday, Wednesday). A second copy of the
Ճաշոց, or another edition, would settle the letter.

## 2. Not yet read

These pages could settle open questions. None of them would override a clear rubric of the
Տօնացոյց. The Presentation and Annunciation canons, and the days the rubric «զաւուր գիրքն»
covers, were read on 2026-12-22 (§1b).

| Pages | The question | Where it is open |
|---|---|---|
| The Sundays after the Nativity (Easter−63 and −56), for a cross-reference to the Presentation | The Presentation on a Sunday after the Nativity (IR-10, provisional) | `../sources/unresolved-conflicts.md` §2 |
| The Nativity octave (January 13) and the Barekendan of the Catechumens | The octave on that Sunday (IR-4) | `../sources/inferred-rules.md` IR-4 |
| The Myrrhbearers' Gospels and the Sunday order they are read in | Which Myrrhbearers' Gospel a Sunday feast reads outside Lent and the Fifty Days | `../sources/unresolved-conflicts.md` §11 |
