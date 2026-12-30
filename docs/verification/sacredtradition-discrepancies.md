# Where sacredtradition.am differs from the print

sacredtradition.am is the day-by-day reference the validated table was built from and is
tested against (`dev/reference_data/`, 2001–2026). It is not always right. This file lists
every kind of difference found between it and the Տօնացոյց or the official Օրացոյցներ, and
where each one is registered. §7 is the full list from the sweep of the print of
2026-12-23, ST-01 to ST-45, each marked corrected, partly corrected, kept or out of the site's scope. The governing rule
(CLAUDE.md): a difference from the source is either counted by a ratchet or registered in
`dev/source_corrections.py`. Nothing passes silently.

## 1. Readings the engine corrects

| Day | The site has | The engine serves | Evidence | Registered |
|---|---|---|---|---|
| St. Gregory the Theologian | Acts 2.25-32 | Acts 20.25-32 | the print's «Ի. 25» is 20, and the words are 20:25-32 (p462.023-025); both Օրացոյցներ | `CITATION_CORRECTIONS`, 2026-12-09 |
| Saturday of Easter week | James 2.14-20 | James 2.14-26 | the explicit «վ. 26 մեռեալ են» (p486.036-037); both Օրացոյցներ | `CITATION_CORRECTIONS`, 2026-12-09 |
| Sts. David and James | Ezekiel 34.20-27 | Ezekiel 34.23-27 (from 2.2.1) | p548.040-042, chapter misprinted ԼԳ; both Օրացոյցներ | `CITATION_CORRECTIONS`, 2026-12-10 |
| Wednesday of Pentecost week | Galatians 3.1-7 | Galatians 4.1-7 (from 2.2.1) | the print misprints the chapter Գ for Դ; its words are 4:1-7 (p505.022-024); the Ճաշոց prints chapter 4 (`chashots.md`) | `CITATION_CORRECTIONS`, 2026-12-11 |
| Saturday of Pentecost week | Luke 3.14-22 | Luke 4.14-22 (from 2.2.1) | the print misprints the chapter Գ for Դ; its words are 4:14-22 (p506.023-025); the Ճաշոց prints chapter 4 (`chashots.md`) | `CITATION_CORRECTIONS`, 2026-12-11 |
| The feast of Holy Etchmiadzin, evening | Matthew 14.27-36 | Matthew 24.27-35 (from 3.0.0), in the evening office | the print's evening Gospel is «Մատթ. ԻԴ. 27 … վ. 36. բանք իմ մի անցցեն», 24:27-35 (p508.073-081; «36» a misprint, `tonatsooyts-errata.md` §1); the Ճաշոց reads the same Gospel at the same office (Ճաշոց PDF p522.077-p523.025, `chashots.md`). Neither book reads Matthew 14 on the feast; the site probably read «ԻԴ» (24) as «ԺԴ» (14) | `CITATION_CORRECTIONS`, 2026-12-22 |
| December 5, Nicholas joined with Gregory | Gregory's canon | Nicholas's canon, Nicholas named first | the Second Volume names Nicholas first (p559.070 and others); IR-2; Etchmiadzin 2026 | `apply_nicholas_joined_saturday`, 2026-12-09 |
| September 2, the Apostles James and Simon | Thomas's canon | the Tuesday of St. James's fast (from 2.2.1) | the Second Volume's rubric (p567.068-071 and four more); Antelias 2023 | `apply_james_and_simon_readings`, 2026-12-10 |
| Abgar on a Tuesday, in the 14 Second Volume sections whose row adds that the Book and Gospel are Theodosius's (2001-12-04, 2004-12-21, 2006-12-05, 2007-12-04, 2010-12-21, 2011-12-06, 2012-12-04, 2017-12-05, 2021-12-21, 2022-12-06) | Abgar's canon: Isaiah 45.1-3 | Theodosius's canon: Isaiah 45.1-2, the other three readings and the psalm unchanged (from 3.1.0) | «Գիրք և աւետարան Թէոդոսինն են» (p612.009, p588.011, p616.071 and eleven more); Theodosius's Isaiah ends at verse 2 (p461.026), Abgar's at 3 (p547.074); the Ճաշոց's Theodosius ends at 45:2 (Ճաշոց PDF p48.034). No calendar serves it: Antelias 2021 and 2022 and Constantinople 2021 cite 45.1-3 (`oratsoyts-cross-edition.md`, practice) | `SECOND_VOLUME_READS_DAYS` (the laydown's `reads`), 2026-12-30 |
| February 13 on the Ghevondians' day (2007, 2012, 2023) | the eve's first reading only | all six of the eve's readings | the canon of the Presentation (p462.056-082) | `apply_presentation_eve_completion` |
| Great Saturday (all 26 cached, 2001-2026) | ends at the Liturgy's Matthew 28.1-20 | Matthew 28.16-20 as well, last, in the pre-feast office (from 3.0.0) | after the Ճրագալոյց Liturgy the print opens the pre-feast office, «սկսանիցին նախատօնակ առնել անպատճառ», and reads «Աւետարան Մատթ. ԻԸ. 16 … վ. 20» (p480.084-093), its only reading; the Ճաշոց reads the same Gospel in the same office (Ճաշոց PDF p272.062-086). Both Gospels are kept, as printed | `apply_great_saturday_prefeast`, 2026-12-23 |
| Saturday of Easter week, evening (25 plain cached, 2001-2026 but 2018) | ends at the Midday's John 21.15-25 | John 21.1-14 as well, last, in the evening office (from 3.0.0); the dismissal then reads John 21.15-25 again | after the evening's first psalm the print reads «Աւետարան Յովհ. ԻԱ. 1. Յետ այսորիկ. վ. 14» (p486.041-046), then at the dismissal John 21.15-25 (p486.050-053). The site has it on its one Annunciation Saturday (2018-04-07) | `apply_easter_saturday_evening`, 2026-12-23 |
| The Bun Barekendan, morning (24 cached, 2001-2026 but the Presentation's 2010 and 2021) | starts at the morning Gospel Matthew 6.22-7.27 | Matthew 27.57-61 first, at the morning office (from 3.0.0) | after the Blessing the print cites «Իւղաբերից աւետարան Մատթ. ԻԷ. 57 … վ. 61» (p466.044-047), the one Myrrhbearers' Gospel it cites outside Easter (#85); its service is the morning's by inferred rule IR-13. On the Presentation's two days it is read after the feast's night Gospels, where the canon's Sunday clause reads a Myrrhbearers' Gospel (p463.045-047); that the clause means this one is our reading of the two rubrics | `apply_bun_barekendan_myrrhbearers`, 2026-12-23; a reading of the hours, outside the site's scope (§7, ST-03): added on read so the oracle tests compare like with like |
| The pre-Lent cohort (Atom, Sukias, Ghevond) | four spans one verse off | the print's spans | First Volume pp. 464-465 | `COHORT_CORRECTIONS` |
| "Malach" | a misspelt book name | Malachi | | `BOOK_NAME_FIXES` |

## 2. The same readings in another order

Easter 2011 (the Resurrection Gospel moved from first to eleventh), the Annunciation on
Great Monday to Wednesday (2004, 2009, 2020, listed in the order of the offices as the
canon lays the day out, p487.017-028), and Gregory's canon on November 25 (the Gospel last,
as the canon prints it, p544.006-013). Registered in `READING_ORDER_FIXES`.

Easter Monday to Thursday (all 104 cached, 2001-2026; from 3.0.0): the site lists the
Midday's Acts (and James) first and the day's morning Gospel after them. The print opens
each day with that Gospel at the morning office and reads it again at Midday after the Acts
(p484.083-p485.084), so the engine lists it first, or after the Annunciation's seven when the
feast falls on the day. Registered as a rule, not by date: `apply_easter_week_order`.

## 3. Days a rule of the engine serves instead of the site

| Days | What differs | Registered |
|---|---|---|
| The Annunciation in Eastertide (Easter+2, +3, +11) | the site lacks the day's Acts and Catholic epistle; the canon reads them (p487.037-038) | `WITHHELD_TABLE_KEYS` |
| The Presentation on the Bun Barekendan Sunday (2010, 2021) | the engine adds the Sunday's three Midday readings after the feast's, by IR-7 | `INFERRED_RULE_ADDITIONS` |
| The Presentation on the Second Sunday of Lent (2016) | the engine adds the Sunday's three Midday readings after the feast's, by IR-10 (provisional) | `INFERRED_RULE_ADDITIONS` |
| The Annunciation on the Sixth Sunday of Lent (2019) | the engine adds the Sunday's readings, by IR-5 | `INFERRED_RULE_ADDITIONS` |
| The Annunciation on Lazarus Saturday (2001) | the engine adds the Saturday's Midday, Proverbs 14.27-35 and John 11.55-12.11, after the feast's seven, by IR-11 (adopted, kept by default 2026-12-22) | `INFERRED_RULE_ADDITIONS` |
| The First Sunday after the octave on the Barekendan of the Catechumens (2002, 2005, 2013, 2016) | the site reads the First Sunday's morning Gospel and the Barekendan's Midday; the engine adds the First Sunday's Midday, Isaiah 54.1-13, 1 Timothy 1.1-11 and John 2.1-11, before the Barekendan's, by IR-23 (from 3.0.0) | `INFERRED_RULE_ADDITIONS` |
| Sts. Gordius, Polyeuctus and Grigoris, named after Cyricus and Julitta or Vahan of Goghtn (all 26 cached, 2001-2026) | the site reads the first-named canon's set; the engine adds their four, Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5 and Luke 21.12-19 (p461.084-093), after it, by IR-24 (from 3.0.0) | `INFERRED_RULE_ADDITIONS` |

IR-10 also covers the Presentation on a Sunday after the Nativity, which does not fall in
2001–2026. The inferred rules are written up in `docs/sources/inferred-rules.md`, and the
questions they leave open in `docs/sources/unresolved-conflicts.md`.

## 4. Names

The site's English feast names contradict its own Armenian in places, misspell saints and
leave fasts unnamed. 230 of the 412 rows of `dev/observance_name_review.tsv` serve an
approved English name other than the site's, and 110 an approved Armenian one. Each
correction and its evidence: `docs/observance-name-corrections.md`.

## 5. Verse numbers

The site numbers some citations by the Armenian Bible and some by the KJV. Where the
numbers differ from the print's own words, the official Օրացոյց prints the print's span
(`oratsoyts.md` §3, 68 differences). The print pass for 3.0.0 compares the 152 served
citations that differ from the print. It serves the print's own number, the heading verse
included (Job 9.1, Isaiah 2.1) and where the Bibles divide the verses otherwise, and
renumbers only a clear misprint (a Գ/Դ slip; Job 21 «վ. 24»): decided 2026-12-11, revising
2026-12-10's "Option B". The Holy Forefathers' Genesis 4.1–50.26 and 1 Samuel 15.34–16.13
stay as served, as the site's twelve excerpts (inferred rule IR-21). Three misprints the site copies are corrected from 2.2.1 (§1): Galatians
4.1-7 and Luke 4.14-22 in Pentecost week, and Ezekiel 34.23-27. The print pass is outside
the repository until 3.0.0 (`church/docs/versification-tools/print_pass/`).

## 6. Readings recorded, not changed

Each verification write-up has a section of differences between the site and the print
that were recorded and not changed, case by case with their line ids:
`docs/sources/verification-verify-*.md` §7 (versification and selection) and their
`review-cases-verify-*.json`. The largest are compiled readings. For the Holy Forefathers
the print reads one Genesis span, 4.1–50.26, then Numbers 20.23–30, Deuteronomy 34.5–12,
Joshua 24.29–33 and 1 Samuel 15.34–16.13 (p518.008–017); the site serves ten Genesis pieces, Numbers 20.23–29,
Deuteronomy 34.5–12, Joshua 24.29–33, 1 Samuel 15.34–35 and 1 Samuel 25.1. The print reads
Daniel 3.1–90 as one reading, with the Song of Azariah and of the Three
(p480.060–065, p550.066–068); the site splits it in two. That one is changed: from 3.0.0
the engine serves Daniel 3.1-90, as printed (`docs/sources/print-serve.tsv`; maintainer,
2026-12-22). The Twelve Prophets' canon has five start verses
one off (p518.083–p519.012).

They are also collected in a working ledger outside the repository,
`church/docs/versification-discrepancies.md` §7 and §9, which is not under version control.
Its §9 and the print pass come into the repository with 3.0.0.

## 7. The full sweep: every gap, ST-01 to ST-45

On 2026-12-23 every printed reading of Volume I (pp. 457–551) was compared with what the
engine serves on every date of 1924–2532 and with the site's cached days (2001–2026). This
section lists every way the site was found to differ from the print, one row per kind of
difference, with the print's line ids. Several rows repeat a row of §1–§6 and point to it.

The engine column says what the engine does about each:
- **corrected**: the engine serves the print, or the print as an inferred rule reads it;
  **corrected in 3.0.0** where the change comes with 3.0.0;
- **partly corrected**: a row that groups both, some of it corrected and some kept;
- **kept**: the site's reading is kept on purpose, or the site and the engine agree;
- **out of scope**: a reading of the hours outside the feasts, which the site does not cover (it
  lists the Liturgy's readings and those of special services), so the site's silence is not a
  difference from the print; the row says what the engine serves.

Each row is classed by what 3.0.0 serves, but ST-23, reversed after it (2026-12-30). 45
rows: 35 corrected, 2 partly corrected (ST-28, ST-40), 5 kept, 3 out of scope (ST-03 to
ST-05). Grouped rows expand to about 120 day-level differences.

### 7.1 Readings the site lacks or does not cover

| Id | Day(s) | The site has | The print reads | The engine | Registered |
|---|---|---|---|---|---|
| ST-01 | Saturday of Easter week (Easter+6), every year but those with April 7 there (25 cached) | the evening ends at the dismissal, John 21.15-25 | John 21.1-14 at the evening office, then the dismissal John 21.15-25 (p486.041-046, p486.050-052) | **corrected in 3.0.0** (#139): John 21.1-14 is read at the evening office, before the dismissal. Before 3.0.0 it was served only when April 7 fell there | `apply_easter_saturday_evening`; §1 |
| ST-02 | Great Saturday (26 cached) | ends at the Liturgy's Matthew 28.1-20 | Matthew 28.16-20 in the pre-feast office after the Liturgy (p480.084-093) | **corrected in 3.0.0** (#134) | `apply_great_saturday_prefeast`; §1 |
| ST-03 | The Bun Barekendan | no Myrrhbearers' Gospel | Matthew 27.57-61, the Myrrhbearers' Gospel (p466.045-047) | **out of scope**; served from 3.0.0 (#139), where the print gives it, at the morning office by IR-13 (#85's first step) | `apply_bun_barekendan_myrrhbearers`; §1; `unresolved-conflicts.md` §11 and row 14 |
| ST-04 | The Bun Barekendan, night office | no Gospel of the Crucifixion | an uncited «Աւետարան Խաչելութեան» (p466.039-043); on the later Sundays of Lent, an inference | **out of scope**; not served: no source to hand cites the passage, the Ճաշոց included; serving it by the tone comes after 3.1.0 | `unresolved-conflicts.md` §11 (#85) |
| ST-05 | Uncited Myrrhbearers' Gospels on a Sunday: the Theophany (2002, 2008, 2013, 2019); the Presentation; the Second to Sixth Sundays of Lent and Palm Sunday (156 cached days); the Sundays of the Fifty Days; January 5 (2003, 2014, 2020, 2025) | none | an uncited Myrrhbearers' Gospel (p457.028-029, p463.045-047, p466.047-048, p471.047-049, p483.013-015, p550.019-021) | **out of scope**; served from 3.1.0 as `OfficeGospels` (#168), one a Sunday by the tone, from the Ժամագիրք (inferred rules IR-29 to IR-31) | #85, #128; `unresolved-conflicts.md` §11 and row 14 |
| ST-06 | The seven readings that are not scripture | none | named readings: a «Կտակ» (probably a homily), a letter, two Deaths from the Յայսմաւուրք, two prophet readings "not in the Bible", the repose of St. John (p478.028-030, p492.040-041, p512.020-022, p512.064-065, p513.047-049, p516.086-089, p548.084-086) | **corrected in 3.0.0** (#135): served by reference, in `NonScriptureReadings` and as items of type `non_scripture_reading` in `Services`, at the place the print reads each; never in `ReadingsList` or `ReadingsRefs`, which hold scripture only, and their text is not served | `tonatsooyts-reading-services.md`, "Readings the print appoints that are not scripture"; #135 |
| ST-07 | Gordius, Polyeuctus and Grigoris | never their proper | Wisdom 2.23-3.8, Isaiah 16.9-12, 2 Corinthians 5.1-5, Luke 21.12-19 (p461.084-093) | **corrected in 3.0.0** (#141), by inferred rule IR-24 | #103; `inferred-rules.md`; `INFERRED_RULE_ADDITIONS` |
| ST-08 | Joined days: Tryphon, the Hyperiqeans and Severianus, Jacoc, Theodoron, Theopemptus, Indes | the first-named canon's set only | each canon its own proper (p461.060-070, p540.011-045, p545.019-029, p548.010-019, p547.026-058) | **kept**: the first-named canon's set, by IR-2 | IR-2; #136 |
| ST-09 | 2008-01-13 | lacks Colossians 2.8-15 and Luke 2.21 | the octave's five and the Barekendan's three (p459.044-070) | **corrected**, by IR-4 | §3 |
| ST-10 | The First Sunday after the octave on the Barekendan of the Catechumens (2002, 2005, 2013, 2016) | Luke 4.14-30 and the Barekendan's three | two propers and no rule (p459.077-090, p462.038-049) | **corrected in 3.0.0** (#141): both Middays, the First Sunday's first, by inferred rule IR-23 | `inferred-rules.md`; `INFERRED_RULE_ADDITIONS` |
| ST-11 | February 13 on the Ghevondians' day | the eve's first reading only | all six (p462.056-082) | **corrected** | `apply_presentation_eve_completion`; §1 |
| ST-12 | The Annunciation at Easter+2, +3 and +11 | lacks the day's Acts and Catholic epistle | both (p485.026-027, p485.046-050, p488.062-065; the canon, p487.037-038) | **corrected**: served by the canon | `WITHHELD_TABLE_KEYS`; §3 |
| ST-13 | The Annunciation at Easter+6 (2018-04-07) | lacks Acts 5.12-33 and James 2.14-26 | both (p486.033-037) | **corrected**: served by the canon (`engine._annunciation_composite`, `Source: first-volume-canon`) | — |
| ST-14 | The Annunciation at Easter+15 (2008-04-07) | lacks 1 Peter 2.11-17 and John 3.13-21; names the day "Thirteenth day" | both (p489.067-070); the sixteenth day (p489.060) | **corrected**: served by the canon; the name corrected | `POSITION_LABEL_FIXES_BY_DATE` |
| ST-15 | The Presentation on the Bun Barekendan or the Second Sunday of Lent; the Annunciation on the Sixth Sunday of Lent or Lazarus Saturday | the feast alone | not printed: the inferred rules add the day's Midday | **corrected**, by IR-7, IR-10, IR-5 and IR-11 | `INFERRED_RULE_ADDITIONS`; §3 |

### 7.2 Readings the site misstates

| Id | Day(s) | The site has | The print reads | The engine | Registered |
|---|---|---|---|---|---|
| ST-16 | St. Gregory the Theologian | Acts 2.25-32 | Acts 20.25-32 (p462.023-025) | **corrected** | §1 |
| ST-17 | Saturday of Easter week | James 2.14-20 | James «Բ. 11» to «վ. 26» (p486.036-037), its second digit damaged; the incipit is 2.14, so James 2.14-26 | **corrected** | §1 |
| ST-18 | Sts. David and James | Ezekiel 34.20-27 | Ezekiel «ԼԳ. 23» to «վ. 27» (p548.040-042), a misprint for 34.23-27 | **corrected** | §1 |
| ST-19 | Wednesday and Saturday of Pentecost week | Galatians 3.1-7, Luke 3.14-22 | Galatians «Գ. 1» and Luke «Գ. 14» (p505.022-024, p506.023-025), misprints for Galatians 4.1-7 and Luke 4.14-22 | **corrected** | §1 |
| ST-20 | Holy Etchmiadzin, evening | Matthew 14.27-36 | Matthew 24.27 to «վ. 36» (p508.073-081), a misprint for 24.27-35 | **corrected in 3.0.0** | §1 |
| ST-21 | December 5, Nicholas named first | the joined canon | Nicholas's own (p545.060-071) | **corrected** | §1 |
| ST-22 | September 2, James and Simon apart | Thomas's canon | the Tuesday of St. James's fast (p567.068-071) | **corrected** | §1 |
| ST-23 | Tuesday of the fifth week of Lent (Easter−19) | Isaiah 7.10-8.10 | Isaiah «Ը. 5 … վ. 10» (p469.089-092), a misprint for 7.10-8.10: its incipit «Եւ յաւել տէր» is 7:10's | **kept** (agrees; maintainer, 2026-12-30): served 7.10-8.10, the misprint read as meant, with its `correction`. 3.0.0 served 8.5-10, the print's number (decided 2026-12-19, reversed) | `tonatsooyts-errata.md` §1 (`text.MISPRINTS`) |
| ST-24 | Thursday of the second week of Lent (Easter−38) | 1 Samuel 4.1-18 | 1 Samuel 3.21-4.18 (p468.010-019) | **corrected in 3.0.0** | `print-serve.tsv` |
| ST-25 | Easter+34 | 1 John 2.28-3.6 | 1 John 2.28-3.1 (p493.086-087) | **corrected in 3.0.0** | `print-serve.tsv` |
| ST-26 | Easter+36 | Mark 9.15-29, which lacks the KJV's 9:14 | Mark 9.13-28, the KJV's 9.14-29 (p494.046-048) | **corrected in 3.0.0** | `print-serve.tsv`, `print-alignment.tsv` |
| ST-27 | Palm Sunday, the Song of Songs | 2.8-6.12, with 4.16 and 6.9-11 apart; 1.2-2.3 | the gathered 2.8-6.11; 1.1-2.3 (p471.058-061, p471.085-087) | **corrected in 3.0.0**: served as the Ճաշոց's excerpts, by IR-20; 4.16 and 6.9-11 not served apart | `print-serve.tsv` (`piece`), `print-alignment.tsv`; IR-20 |
| ST-28 | Palm Sunday, the Opening of the Doors | John 12.44-50; John 12.12-23 once | John 12.12-23, read again at the Doors (p472.028-030, p473.072-074) | **partly corrected**: John 12.12-23 is read again at the Doors (corrected in 3.0.0), and the site's John 12.44-50 is kept, read after it by IR-17 | `reading-services.tsv`; IR-17 |
| ST-29 | Great Saturday; January 5 | Daniel 3.1-23 and the Song of Azariah apart | Daniel 3.1-90, one reading (p480.058-066, p550.066-068) | **corrected in 3.0.0** | `print-serve.tsv`; §6 |
| ST-30 | The Holy Forefathers | ten Genesis pieces; Numbers 20.23-29 | Genesis 4.1-50.26, marked as excerpted; Numbers 20.23-30 (p518.008-017) | **kept**: the ten pieces, as the Ճաշոց's excerpts (IR-21); Numbers served at its 1895 base, 20.23-29, with `printed` 20.23-30 | `print-serve.tsv` (`excerpt`), `print-alignment.tsv`; IR-21; §6 |
| ST-31 | The Song of Songs' Armenian addition: Nune and Mane (Easter+65), the virgins Thecla, Barbara and Pelagia (23 days after the Exaltation), Juliana and Basilla; the Assumption and its third and sixth days (78 cached days) | 8.14 alone (4.9-15 at the Assumption), and on Easter+65 an unprinted 3.1-4 | the reading with the addition (p509.024-025, p537.013-014, p544.027-030, p523.019-022) | **corrected in 3.0.0**: the addition served as chapter 9 (`oratsoyts.md` decision 7). The site's 3.1-4 on Easter+65 is kept | `print-serve.tsv` (`decided`); `chashots.md` §1a |
| ST-32 | Lamentations 3.22-56 (p526.051-052, p527.023-024, p548.004) | the plain outer span | a compiled reading | **corrected** (decided), served at its 1895 bases | `print-alignment.tsv` |
| ST-33 | The Twelve Prophets | five start verses one off | the print's (p518.083-p519.012) | **corrected in 3.0.0** | `print-serve.tsv`; §6 |
| ST-34 | The heading verse missing (list below) | from verse 2 | from verse 1 (p474.008-009, p512.005-006, p546.061-062, p550.055-056, p467.075-083, p509.080, p527.055-056, p486.073-074, p543.020, p469.034-037) | **corrected in 3.0.0** (ruling of 2026-12-11) | `print-serve.tsv`; §5 |
| ST-35 | Great Saturday, Job | Job 38.2-29 | Job 38.1-«28», read as 38.1-29 (p480.046-047) | **corrected in 3.0.0**, a misprint read as meant | `print-serve.tsv` (`misprint`); `tonatsooyts-errata.md` §1 |
| ST-36 | Verse numbering one off (list below) | as listed | as listed (p461.023-024, p511.061, p547.071-072, p505.075-p506.011, p541.024, p548.002, p459.026-027, p470.089-p471.038, p460.065-067, p525.021-022) | **corrected in 3.0.0**: the print's numbers in `printed` | `print-serve.tsv`, `print-alignment.tsv`; §5 |
| ST-37 | The end verse one off (list below) | as listed | one verse longer or shorter (p460.044-050, p469.016-028, p470.001-005, p499.032-033, p500.021-022, p507.063-081, p540.067, p541.076-080, p542.039, p543.005, p543.077, p534.011-012, p519.029-030, p535.023, p544.027-030, p538.078, p540.038, p539.011, p541.003, p546.063-064, p545.046-047, p546.053-054, p548.014-015, p526.001, p526.049-050) | **corrected in 3.0.0** | `print-serve.tsv`; §5 |
| ST-38 | The KJV's verse numbers for the same words (list below) | the KJV's numbers | the print's (p494.028-066, p515.029, p515.053-059, p528.030-037) | **corrected in 3.0.0**: the print's numbers in `printed`, the KJV's ranges in `alignment` | `print-serve.tsv`, `print-alignment.tsv`; §5 |
| ST-39 | The site's span kept (list below) | as listed | as listed (p464.051-059, p507.026, p507.032, p510.046-047, p527.028-029, p468.075-080, p465.002, p498.049) | **kept**: the site's span is the 1895 base and is served; `printed` has the print's number | `print-alignment.tsv` |
| ST-40 | Decided, or a misprint read as meant, where the site and the engine agree (list below) | as listed | as listed (p458.010-011, p516.074-075, p541.036-037, p511.041-042) | **partly corrected**: three decided, or read as meant, as the site has them (kept); Easter+81's Isaiah is corrected, served 61.6-10 | `print-serve.tsv` (`decided`); `tonatsooyts-errata.md` §1, §4 |

ST-34, the heading verse missing:
- Proverbs 1.2-9: Great Monday, Easter+85, Eustratius, January 5;
- Proverbs 1.2-33: Monday of the second week of Lent (Easter−41);
- Isaiah 1.2-15: Easter+70;
- Isaiah 13.2-11: the Barekendan of the Holy Cross fast;
- Song of Songs 1.2-11: the Annunciation every year, and the Presentation of the Virgin;
- Job 38.2-40.5 (the KJV's numbers) for the print's 38.1-39.35: Easter−26.

ST-36, verse numbering one off (the site's span, then the print's):
- Wisdom 6.1-9 for 6.2-10: Theodosius, Trdat, Abgar;
- Wisdom 6.10-16 for 6.11-17: Easter+54;
- Wisdom 6.21-24 for 6.22-26: Metrophanes;
- Wisdom 5.15-17 for 5.16-18: Abraham and Khoren;
- 1 Thessalonians 4.13-18 for 4.12-18 and 4.12-17: January 11, and Lazarus Saturday, where
  the site lists it once for two readings;
- Malachi 4.4-6 for 4.5-7: the Birth of the Forerunner;
- Judith 15.7-16.3 for 15.8-16.4: Joachim and Anna.

ST-37, the end verse one off (the site's spans; the print's is one verse longer or shorter):
- John 6.48-54 and 6.64-71: the third Wednesday and Friday after the octave;
- Isaiah 56.1-57.20: Easter−28; Joel 3.9-22: Easter−18;
- 3 John 1.1-14: Easter+44; Acts 28.17-31: Easter+48;
- Isaiah 22.20-24: Easter+60; Isaiah 22.15-24: the eighth Sunday after the Exaltation;
- Isaiah 24.1-12 and Luke 8.49-56: the ninth Sunday; Luke 9.37-43: Friday of the ninth week;
- Philippians 4.8-23: the eleventh Sunday; Colossians 3.16-4.4: Thursday of the Advent fast;
- Zephaniah 3.14-17: the third day after the Exaltation;
- Hosea 14.6-7: Sophia (served 14.6-8), Febronia, Juliana;
- Proverbs 15.28-32: Longinus, Severianus; Luke 4.31-41: Wednesday of the sixth week;
- Nahum 2.1-6: Akepsimas, Eustratius; Proverbs 21.15-24: the Fathers of Egypt;
- 2 Thessalonians 2.1-17: Wednesday of St. James's fast; Isaiah 56.3-7: Astvatsatur;
- Mark 4.35-41: the third Sunday after the Assumption; Job 42.12-17: the Forerunner and Job.

ST-38, the KJV's verse numbers for the same words:
- Matthew 17.14-21, 17.22-18.9 and Mark 9.30-50: Easter+36, +37;
- Mark 8.27-9.13: Easter+35 (copying the print's own misprint) and the Transfiguration;
- Matthew 17.14-21 and Mark 9.1-13: the Transfiguration;
- Mark 9.14-27 and 9.38-50: Thursday and Friday of the Holy Cross fast.

ST-39, the site's span kept, with the print's number in `printed`:
- John 16.1-4 for «16.1-5»: the Atomians, Gayane, Theodotus, Adrian and Anatolia. The words
  end at 16:4, and the print's 5 fits no witness;
- Proverbs 1.20-22 for 1.20-23: Gayane;
- Isaiah 45.17-25 for 45.16-26: Easter−31;
- 2 Timothy 4.9-22 for «Դ. 8»: Easter−58, a Zohrab division;
- Mark 10.32-45 for 10.33-45: Easter+41; the site is right by the witnesses.

ST-40, decided or read as meant where the site and the engine agree, and one corrected:
- Exodus 15.22-27 for «26»: the Theophany, Blessing of Water (decided);
- 1 Corinthians 1.1-9 for «6»: Wednesday after Vardavar (decided);
- Luke 8.40-48 for «47»: Friday of the eighth week (a misprint for 48, errata §1);
- Easter+81: the site's Isaiah 61.6-9 stops before the first clause of 61:10, where the
  print's words end; the engine serves 61.6-10.

### 7.3 Order, structure and names

| Id | Day(s) | What differs | The print | The engine | Registered |
|---|---|---|---|---|---|
| ST-41 | Easter 2011; the Annunciation on Great Monday to Wednesday; November 25, Gregory | another order | the order of the offices (p483–p484, p487.017-028, p544.006-013) | **corrected** | `READING_ORDER_FIXES`; §2 |
| ST-42 | Easter Monday to Thursday (Easter+1 to +4) | the Acts listed before the morning Gospel | the morning Gospel, then the Midday Acts (p484.083-p485.084) | **corrected in 3.0.0** (#141): `ReadingsList` in the order of the offices, as `Services` already was | `apply_easter_week_order` |
| ST-43 | Every day | no services, parts, hours or re-reads | each reading's office, and the re-reads (for example p532.013-061, p536.005-006) | **corrected in 3.0.0**: `Services`, from the print | `reading-services.tsv` |
| ST-44 | Easter+45 and +47 | "Fast day" | the fasts begin on the Friday after the Ascension (p498.005); that they reach +45 and +47 is an inference | **kept**: here the site is right, and from 3.0.0 (#140) the engine agrees, marking the weekly fast on these days by IR-25's tier 2. Elsewhere IR-25 lifts a weekly fast the site marks: the Assumption octave's Wednesday and Friday (tier 2), and the Exaltation's Wednesday and Friday and February 14, September 8 and December 9 on an ordinary Wednesday or Friday (tier 3). A Friday December 9 is named for the feast alone, with no fast mark (its readings keep the Friday's pair, `unresolved-conflicts.md` §8) | `observance-name-corrections.md` §6e (the declined markers); IR-25 |
| ST-45 | Names: Theodore "the Tyron"; Pentecost "Fifteenth day"; +40 "Begining"; +42; +56; +50 to +54 without the fast word; 2008-04-07 | misnamed | p467.041, p497.004, p498.005, p498.051, p506.051, p504.040-043, p489.060 | **corrected** | §4; `observance-name-corrections.md` |
