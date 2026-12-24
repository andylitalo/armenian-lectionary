# Where sacredtradition.am differs from the print

sacredtradition.am is the day-by-day reference the validated table was built from and is
tested against (`dev/reference_data/`, 2001–2026). It is not always right. This file lists
every kind of difference found between it and the Տօնացոյց or the official Օրացոյցներ, and
where each one is registered. The governing rule (CLAUDE.md): a difference from the source
is either counted by a ratchet or registered in `dev/source_corrections.py`. Nothing passes
silently.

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
| February 13 on the Ghevondians' day (2007, 2012, 2023) | the eve's first reading only | all six of the eve's readings | the canon of the Presentation (p462.056-082) | `apply_presentation_eve_completion` |
| Great Saturday (all 26 cached, 2001-2026) | ends at the Liturgy's Matthew 28.1-20 | Matthew 28.16-20 as well, last, in the pre-feast office (from 3.0.0) | after the Ճրագալոյց Liturgy the print opens the pre-feast office, «սկսանիցին նախատօնակ առնել անպատճառ», and reads «Աւետարան Մատթ. ԻԸ. 16 … վ. 20» (p480.084-093), its only reading; the Ճաշոց reads the same Gospel in the same office (Ճաշոց PDF p272.062-086). Both Gospels are kept, as printed | `apply_great_saturday_prefeast`, 2026-12-23 |
| Saturday of Easter week, evening (25 plain cached, 2001-2026 but 2018) | ends at the Midday's John 21.15-25 | John 21.1-14 as well, last, in the evening office (from 3.0.0); the dismissal then reads John 21.15-25 again | after the evening's first psalm the print reads «Աւետարան Յովհ. ԻԱ. 1. Յետ այսորիկ. վ. 14» (p486.041-046), then at the dismissal John 21.15-25 (p486.050-053). The site has it on its one Annunciation Saturday (2018-04-07) | `apply_easter_saturday_evening`, 2026-12-23 |
| The Bun Barekendan, morning (24 cached, 2001-2026 but the Presentation's 2010 and 2021) | starts at the morning Gospel Matthew 6.22-7.27 | Matthew 27.57-61 first, at the morning office (from 3.0.0) | after the Blessing the print cites «Իւղաբերից աւետարան Մատթ. ԻԷ. 57 … վ. 61» (p466.044-047), the one Myrrhbearers' Gospel it cites outside Easter (#85); its service is the morning's by inferred rule IR-13. On the Presentation's two days it is read after the feast's night Gospels, where the canon's Sunday clause reads a Myrrhbearers' Gospel (p463.045-047); that the clause means this one is our reading of the two rubrics | `apply_bun_barekendan_myrrhbearers`, 2026-12-23 |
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
| The Conception on a Wednesday (2009, 2015, 2020, 2026) | the engine reads the feast's four alone, without the Wednesday's 2 Thessalonians 2.1-17 (the site's numbering; the print's is 2.1–16) and Luke 14.25-27, by IR-19 | `INFERRED_RULE_REMOVALS` |

IR-10 also covers the Presentation on a Sunday after the Nativity, which does not fall in
2001–2026. The inferred rules are written up in `docs/sources/inferred-rules.md`, and the
questions they leave open in `docs/sources/unresolved-conflicts.md`.

## 4. Names

The site's English feast names contradict its own Armenian in places, misspell saints and
leave fasts unnamed. 219 of the 412 rows of `dev/observance_name_review.tsv` serve an
approved English name other than the site's, and 94 an approved Armenian one. Each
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
the print reads one Genesis span, 4.1–50.26, then Numbers 20.23–30, Joshua 24.29–33 and
1 Samuel 15.34–16.13 (p518.008–017); the site serves ten Genesis pieces, Numbers 20.23–29,
Deuteronomy 34.5–12, Joshua 24.29–33, 1 Samuel 15.34–35 and 1 Samuel 25.1. The print reads
Daniel 3.1–90 as one reading, with the Song of Azariah and of the Three
(p480.060–065, p550.066–068); the site splits it in two. That one is changed: from 3.0.0
the engine serves Daniel 3.1-90, as printed (`docs/sources/print-serve.tsv`; maintainer,
2026-12-22). The Twelve Prophets' canon has five start verses
one off (p518.083–p519.012).

They are also collected in a working ledger outside the repository,
`church/docs/versification-discrepancies.md` §7 and §9, which is not under version control.
Its §9 and the print pass come into the repository with 3.0.0.
