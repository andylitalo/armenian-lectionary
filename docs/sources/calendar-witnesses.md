# The sources behind `Calendar`: where each came from and how it was checked

For the `Calendar` facts, not the readings. Collected and checked on 2026-12-24. The books and
calendars are not committed; the SHA-256 of every calendar is in
[`dev/oratsouyts/source_manifest.json`](../../dev/oratsouyts/source_manifest.json).

## 1. The thirteen Etchmiadzin Օրացոյցներ

**What they are.** The Mother See's yearly «Պաշտօնական Օրացոյց». Title pages name Catholicos
Karekin II (Garegin II) and the Mother Cathedral of Holy Etchmiadzin.

| Year | The file's own evidence of its publisher | Same file on ter-hambardzum.net |
|---|---|---|
| 2013 | Title pages; no publisher's imprint in this copy | byte for byte |
| 2014, 2015, 2016 | Title pages; imprint of the Mother See, with its publishing director | byte for byte |
| 2017, 2018, 2020 | the same, with ISBN | byte for byte |
| 2019 | **No title page or imprint: the copy starts at printed p. 20.** Its sheets are signed «Պաշտօնական Օրացոյց 2019» | byte for byte |
| 2022 | Title pages; sheets signed «Պաշտօնական Օրացոյց 2022»; no imprint in this copy | byte for byte |
| 2023, 2024, 2025 | Title pages; imprint, ISBN and copyright of the Mother See | byte for byte |
| 2026 | Title pages; imprint, ISBN 978-9939-59-353-1 and copyright | **no public copy found** |

[ter-hambardzum.net](https://ter-hambardzum.net/) is an Armenian priest's site, not the
publisher's. The match shows that our copies are the ones in public circulation, not that they are
the publisher's original files: by their metadata, 2014–2017 were re-saved in July 2017 and 2020 in
March 2020. The project's own copies came in a zip shared privately. No copy on a site of the
Mother See was found, so the identification rests on the books themselves.

**2026.** The private zip is this file's only known origin. That site's separate web calendar for
2026 dates 77 feasts; each was read against the PDF, and all 77 agree.

**2021 is missing.** No PDF was found. The site's web calendar for 2021 gives 77 dates; the
engine agrees with 76. The other is December 11, where it has Menas, Hermogenes and Grabos and
the engine has Nicholas of Smyrna (Menas on the 13th). That page is not an official edition,
so this settles nothing: it is a day to look up when the 2021 edition is found.

## 2. How they were processed, and how that was checked

1. **Extraction.** `python -m dev.oratsouyts.pipeline` refuses any file whose hash is not in the
   manifest, reads each with Poppler in two orders, and accepts a year only if every civil date
   is there once: 4,748 of 4,748.
2. **A second, independent extraction.** `dev/oratsoyts_pdf.py` and the parser of
   `dev/verify_oratsoyts.py` use another PDF library (MuPDF) and share no code with the pipeline.
   They also find 4,748 days, with the same dates, and agree on every day about whether «Պահք»
   is printed. The day's title agrees on 4,597 as extracted; the other 151 have the
   same words, and differ by a «և» sign one font loses, a Latin O for «Օ», or a page heading
   caught in one of the two texts where a title crosses a page.
3. **By eye.** One date chosen at random from each edition, compared with the page image: date,
   weekday, tone, title and facts right on 13 of 13.

**Limits.** The comparison with the engine is one-sided: it fails if an edition states what the
engine denies, not if the engine states what the edition omits. The pipeline's text of a title
can contain a page heading, so do not quote it without the page. The thirteen editions are one
See's practice.

## 3. The Ժամագիրք: which days are dominical, and what depends on class

*Ժամագիրք Հայաստանեայց Ս. Եկեղեցւոյ*, third revised edition, Mother See of Holy Etchmiadzin,
2016, 504 pp.; by its own notice a reissue of the Vagharshapat edition of 1903
([PDF](https://ter-hambardzum.net/wp-content/uploads/2016/03/Jamagirq-ter-hambardzum.net.pdf)).
Page numbers are the printed ones, the same as the PDF's.

**The three kinds of day (pp. 5–6, the modern introduction).** To keep the hours one must first
know whether the day is dominical (տէրունի), of the saints (սրբոց) or a fast (պահոց).

| Kind | Days named |
|---|---|
| Dominical | Every Sunday; the Nativity; the Naming; the Presentation; Palm Sunday; the Last Supper; the Betrayal; the Crucifixion; the Burial; the Resurrection; the Ascension; Pentecost; the Transfiguration; the feasts of the Holy Cross, of the Church and of the Mother of God |
| Saints | John the Baptist, Joachim and Anna, Stephen, the apostles, prophets, hierarchs and other saints |
| Fasts | The Catechumens, Great Lent and Elijah's; the five days before the feasts of St. Gregory, the Transfiguration, the Assumption, the Exaltation, Varag, Յիսնակ, St. James and the Nativity; Wednesdays and Fridays |

**Against the engine:**

- **The Last Supper (Great Thursday)** is dominical in the book and `is_dominical: false` in the
  engine. *Not changed: awaiting a decision.*
- **Monday to Friday after Pentecost** are `is_dominical: true` in the engine. The book names
  Pentecost, and counts Elijah's fast, which is those five days, among the fasts.
- **Not named either way:** the weekdays of Eastertide, the octave of the Nativity and its eve,
  the days after the Transfiguration. The engine makes them dominical. Eastertide and the
  Nativity octave are neither fasts nor saints' days, so of the three kinds dominical is what is
  left; that is an inference, not something the book states.

**What changes with the class of saint.**

| Text | Rubric | Page |
|---|---|---|
| Proclamation Աստուած մեծ | the Hripsimeants, the apostles and the prophets. (The heading names St. Gregory as its *author*) | 206 |
| Proclamation Առաջնորդք | hierarchs and vartapets | 208 |
| Proclamation Զճգնութիւն | martyrs and hermits | 209 |
| Prayer Որ ընտրեցեր | apostles, prophets, hierarchs and vartapets | 232 |
| Prayer Պսակիչ սրբոց | martyrs, hermits and virgins | 234 |

The Trisagion (pp. 213–214) does **not** change with class: every feast of the saints takes «որ
խաչեցար», as do the Cross, the Church and fast days.

**The classes it prints together (pp. 359–361, the Midday Alleluias).** Archangels; John the
Forerunner, and his beheading; all the prophets; all the apostles; David and James; the
forefathers (Նախահարցն); Gregory the Illuminator; hierarchs and vartapets, as one; hermits;
virgins; kings; and martyrs.

## 4. The Շարակնոց: canons by class

*Շարական*, Press of St. James, Jerusalem, 1936, read from page images
([record](https://arar.sci.am/dlibra/publication/293644/edition/269584),
[PDF](https://arar.sci.am/Content/269584/sharakan.pdf)). Page numbers are the PDF's; the printed
number is lower (PDF 204 is p. 134, PDF 619 is p. 554).

| Canon, as titled | PDF page |
|---|---:|
| All the Apostles (Համօրէն առաքելոց); the Seventy-Two Disciples | 204; 213 |
| St. Gregory's coming out of the pit | 619 |
| The sons and grandsons of St. Gregory, a canon of its own | 626 |
| The Hripsimeants | 638 |
| The Prophets | 747 |
| The Holy Translators | 757 |
| The Archangels and all the heavenly hosts | 773 |
| The Holy Hierarchs (Սրբոց հայրապետացն). The title is general; its text praises the Fathers assembled in council, and an English translation titles it for the first three councils | 779 |
| The Ghevondians | 824 |
| All the Martyrs (Համօրէն մարտիրոսաց) | 866 |
| All the departed | 925 |

No canon was found titled for hermits, virgins or kings as a class. The headings were found by
text recognition of all 1,065 pages, and those at 204, 619, 626, 638, 747, 773, 779 and 866 were
confirmed by eye, so a heading the recognition garbled could still be missing.

## 5. Other sources online

| Source | Where | Use |
|---|---|---|
| Ճաշոց, Vagharshapat 1872 | [scan](http://greenstone.flib.sci.am/gsdl/collect/haygirq/book/chashoc_girq_1872.pdf) | Etchmiadzin's own printed lectionary; title page checked |
| Ճաշոց, Jerusalem 1873, two volumes | [I](http://greenstone.flib.sci.am/gsdl/collect/haygirq/book/Chashoc_girq_hator_arajin_1873.pdf), [II](http://greenstone.flib.sci.am/gsdl/collect/haygirq/book/Chashoc_gir_hator_erkrord_1873.pdf) | the Jerusalem lectionary; title page of II checked |
| Ձայնագրեալ Շարական, Vagharshapat 1875 | [British Library EAP180/1/3/170](https://eap.bl.uk/archive-file/EAP180-1-3-170) | the notated hymnal of Etchmiadzin |

Not found by web search: the 1914 Jerusalem Շարակնոց, the 1915 Տօնացոյց, the 1967 Ճաշոց. The
catalogues of the Pan-Armenian Digital Library (arar.sci.am) and the National Library of Armenia
refused automated searches, so they still need to be searched by hand.
